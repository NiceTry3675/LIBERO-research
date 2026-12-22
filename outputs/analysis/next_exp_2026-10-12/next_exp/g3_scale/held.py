"""Share of Gemini calls made while an arm holds an object (lift/transport/place phase), by outcome and call type."""
import json, collections
from pathlib import Path
import importlib.util
spec = importlib.util.spec_from_file_location('ep', 'episodes.py')
COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
PRESS = {"click_bell"}
rows = json.load(open('ep_table.json'))

def call_type(rec, task):
    cmds = [c.lower() for c in rec.get("commands") or []]
    res = rec.get("results") or []
    empty = any(r.get("kind") == "gripper" and str(r.get("note", "")).startswith("fingers closed fully") for r in res)
    if not cmds or rec.get("error") or rec.get("parse_error") or any(r.get("ok") is False and r.get("kind") != "done" for r in res) \
            or (empty and task not in PRESS) or any(" home" in c for c in cmds) or rec.get("command_errors"):
        return "retry"
    if any(" gripper " in c for c in cmds):
        return "new"
    return "continuation"

def find_trace(pool, task, ep):
    pats = {'B10': ['robotwin', 'robotwin2'], 'B8': ['rt8b', 'rt8c', 'rt8a'], 'D': ['rt9b']}[pool]
    for vm in pats:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
out = collections.defaultdict(collections.Counter)
for r in rows:
    p = find_trace(r['pool'], r['task'], r['ep'])
    tr = sorted([t for t in json.loads(p.read_text()) if 'turn' in t], key=lambda t: t['turn'])
    held = {'left': False, 'right': False}
    key = (r['pool'], r['success'])
    for i, t in enumerate(tr):
        if i > 0:
            kind = call_type(tr[i-1], r['task'])
            h = any(held.values())
            out[key]['calls'] += 1
            out[key][f'held_{h}'] += 1
            out[key][f'held_{h}_{kind}'] += 1
        for c, res in zip(t.get('commands') or [], t.get('results') or []):
            if res.get('kind') != 'gripper':
                continue
            arm = 'left' if c.strip().lower().startswith('left') else 'right'
            note = str(res.get('note', ''))
            if 'between them' in note:
                held[arm] = True
            elif note.startswith('fingers closed fully') or 'opened' in note:
                held[arm] = False
for k in sorted(out):
    c = out[k]; n = c['calls']
    print(k, 'non-first calls', n, f"held {c['held_True']} ({c['held_True']/n:.0%})",
          f"held non-retry {c['held_True_new'] + c['held_True_continuation']} ({(c['held_True_new'] + c['held_True_continuation'])/n:.0%})",
          f"held continuation {c['held_True_continuation']} ({c['held_True_continuation']/n:.0%})",
          f"held retry {c['held_True_retry']}")
