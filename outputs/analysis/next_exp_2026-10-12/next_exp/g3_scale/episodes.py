"""Per-episode table for the baseline pools (no model calls).

Pools:
  B10  10-task eval 0-9 (robotwin, robotwin2 gemini_flash_flex), 100 episodes
  B8   8-task eval 0-9 (rt8b + rt8c; rt8a is a copy of rt8c's shards), 80 episodes
  D    dev 24-33 baseline on place_shoe / place_dual_shoes (rt9b relay_baseline_standard), 20 episodes

Per episode: success, turns, steps/limit, reason, calls, prompt/cached/output/reasoning tokens (from llm_calls.jsonl,
split by the turn1 tag), Gemini latency sum, wall seconds; turn types (retry/new/continuation, as
scripts/shadow_relay_audit.py:call_type), verification-only turns, repeated identical command lists.
"""
import json, glob, os, sys, collections
from pathlib import Path

COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
OUT = Path(sys.argv[1])
PRESS_TASKS = {"click_bell", "click_alarmclock", "press_stapler", "turn_switch"}
P_IN, P_CACHED, P_OUT = 0.75, 0.075, 3.75     # USD / 1M, standard tier (scripts/compare_relay.py defaults)

POOLS = {
    'B10': ['robotwin/robodawn/gemini_flash_flex', 'robotwin2/robodawn/gemini_flash_flex'],
    'B8': ['rt8b/robodawn/gemini_flash_flex', 'rt8b/robodawn/gemini_flash_standard',
           'rt8c/robodawn/gemini_flash_flex', 'rt8c/robodawn/gemini_flash_standard'],
    'D': ['rt9b/robodawn_dev/relay_baseline_standard'],
}


def call_type(rec, task):
    cmds = [c.lower() for c in rec.get("commands") or []]
    res = rec.get("results") or []
    empty = any(r.get("kind") == "gripper" and str(r.get("note", "")).startswith("fingers closed fully") for r in res)
    if not cmds or rec.get("error") or rec.get("parse_error") \
            or any(r.get("ok") is False and r.get("kind") != "done" for r in res) \
            or (empty and task not in PRESS_TASKS) or any(" home" in c for c in cmds) or rec.get("command_errors"):
        return "retry"
    if any(" gripper " in c for c in cmds):
        return "new"
    return "continuation"


def split_calls(path):
    """llm_calls.jsonl -> list of episodes (lists of calls), split where tag == turn1."""
    eps = []
    for line in open(path):
        r = json.loads(line)
        if r.get('tag') == 'turn1' or not eps:
            eps.append([])
        eps[-1].append(r)
    return eps


rows = []
seen = set()
for pool, dirs in POOLS.items():
    for d in dirs:
        for res_path in sorted((COLAB/d).glob('*/shard_*/results.json')):
            shard = res_path.parent
            res = json.loads(res_path.read_text())
            if not (shard/'llm_calls.jsonl').exists():
                alt = Path(str(shard).replace('/rt8c/', '/rt8a/'))
                if (alt/'llm_calls.jsonl').exists():
                    shard = alt
            task = res['task']
            calls_eps = split_calls(shard/'llm_calls.jsonl') if (shard/'llm_calls.jsonl').exists() else []
            # match episodes to call groups by order and by call counts
            n_calls = [e['model_calls'] for e in res['episodes']]
            groups = [g for g in calls_eps]
            # drop groups that do not belong to a finished episode (crash restarts): greedy match on length
            matched = []
            gi = 0
            for e in res['episodes']:
                while gi < len(groups) and len(groups[gi]) != e['model_calls']:
                    gi += 1
                matched.append(groups[gi] if gi < len(groups) else None)
                gi += 1
            for e, g in zip(res['episodes'], matched):
                key = (pool, task, e['episode_index'])
                if key in seen:
                    continue
                seen.add(key)
                r = dict(pool=pool, task=task, ep=e['episode_index'], tier=('flex' if 'flex' in d else 'standard'),
                         success=e['success'], turns=e['turns'], steps=e['steps_used'], step_limit=e['step_limit'],
                         reason=e['finished_reason'], calls=e['model_calls'], wall_s=e['seconds'],
                         model_s=e['model_seconds'], ptok=e['prompt_tokens'], otok=e['completion_tokens'])
                if g is not None:
                    u = [c['usage'] for c in g]
                    r['cached'] = sum((x.get('prompt_tokens_details') or {}).get('cached_tokens') or 0 for x in u)
                    r['reason_tok'] = sum((x.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0 for x in u)
                    r['ptok_calls'] = sum(x.get('prompt_tokens') or 0 for x in u)
                    r['lat'] = [c['latency_s'] for c in g]
                    r['cut'] = sum(1 for x in u if (x.get('completion_tokens') or 0) >= 7990)
                else:
                    r['cached'] = None
                # trace-based turn analysis
                tr_path = shard/f"episode_{e['episode_index']:03d}"/'trace.json'
                if tr_path.exists():
                    tr = [t for t in json.loads(tr_path.read_text()) if 'turn' in t]
                    tr.sort(key=lambda t: t['turn'])
                    kinds = collections.Counter()
                    kinds['first'] += 1
                    for a in tr[:-1]:
                        kinds[call_type(a, task)] += 1
                    r['kinds'] = dict(kinds)
                    verify = 0; repeat = 0; done_turns = 0; zero = 0; small = 0
                    prev = None
                    for t in tr:
                        cmds = [c.strip().lower() for c in (t.get('commands') or [])]
                        if not cmds:
                            zero += 1
                        motion = [c for c in cmds if not (c.endswith(' wait') or c == 'wait' or ' done' in c or c == 'done')]
                        if cmds and not motion:
                            verify += 1
                        if any(c == 'done' or c.endswith(' done') for c in cmds):
                            done_turns += 1
                        if prev is not None and cmds and cmds == prev:
                            repeat += 1
                        prev = cmds
                    r.update(verify_turns=verify, repeat_turns=repeat, done_turns=done_turns, zero_cmd_turns=zero,
                             n_trace_turns=len(tr))
                rows.append(r)

for r in rows:
    if r.get('cached') is not None:
        unc = r['ptok'] - r['cached']
        r['cost_std'] = (unc*P_IN + r['cached']*P_CACHED + r['otok']*P_OUT)/1e6
    else:
        r['cost_std'] = None
json.dump(rows, open(OUT, 'w'))
c = collections.Counter((r['pool'], r['success']) for r in rows)
print(c)
print('missing calls match', [(r['pool'], r['task'], r['ep']) for r in rows if r.get('cached') is None])
print('missing trace', [(r['pool'], r['task'], r['ep']) for r in rows if 'kinds' not in r])
print('ptok mismatch', [(r['task'], r['ep'], r['ptok'], r.get('ptok_calls')) for r in rows if r.get('ptok_calls') not in (None, r['ptok'])][:10])
