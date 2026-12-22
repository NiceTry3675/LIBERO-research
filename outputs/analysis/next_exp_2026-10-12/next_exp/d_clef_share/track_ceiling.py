"""Ceiling count for a Clef re-ID share (no model calls).

On the rt8d replay-valid turn-start captures (g1 pickle: depth blobs + offline seg identity), simulate a run-time
position tracker for each task-role object (bound correctly at turn 1) and count, at arm-clear moments, how often
the nearest depth blob to the last tracked position is NOT the object (GT seg identity, offline only).

Two trackers:
  oracle-update: after each step the track is reset to the true blob (per-step difficulty, no cascades)
  run-time:      the track moves to its own pick (cascades included)
Arm-clear: both fingertips >= 12 cm (xy) from the last tracked position and from the object's GT position
(GT only used to skip 'held/covered' items, which the run-time system would skip by gripper feedback).
"""
import json, math, pickle, collections
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
G1 = HERE.parent / 'g1_candidates'
ROOT = Path(__file__).resolve().parents[5]
R = pickle.load(open(G1 / 'replay_scenes_all.pkl', 'rb'))
code = json.load(open(ROOT / 'outputs/analysis/failure_ceiling/coding.json'))['post_skeptic']
EPS = {(e['task'], e['episode']): e for e in json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))}
CLEAR = 12.0
RADIUS = 30.0


def role_sids(d0):
    """turn-1: role -> seg id (by model name and nearest top-surface centre to the GT origin)."""
    out = {}
    for role, model in d0['models'].items():
        if role in ('wall', 'table') or role.startswith('clutter') or model is None:
            continue
        cand = [(sid, c) for sid, c in d0['cents'].items() if c['name'] == model]
        if not cand:
            continue
        gx, gy = d0['objects'][role][:2]
        sid, c = min(cand, key=lambda sc: math.hypot(sc[1]['x'] - gx, sc[1]['y'] - gy))
        if math.hypot(c['x'] - gx, c['y'] - gy) > 15:
            continue
        out[role] = sid
    return out


def blob_of(d, sid):
    bs = [b for b in d['blobs'] if not b['robot'] and b['major'] == sid]
    return max(bs, key=lambda b: b['area']) if bs else None


rows = []
for key, turns in R.items():
    ts = sorted(turns)
    if not ts:
        continue
    d0 = turns[ts[0]]
    rs = role_sids(d0)
    succ = EPS[key]['success']
    dec = code.get(f'{key[0]}#{key[1]}', {}).get('decisive_turn')
    for role, sid in rs.items():
        b0 = blob_of(d0, sid)
        if b0 is None:
            continue
        track_o = (b0['cx'], b0['cy'])
        track_r = (b0['cx'], b0['cy'])
        z0 = d0['objects'][role][2]
        model = d0['models'][role]
        for t in ts[1:]:
            d = turns[t]
            g = d['objects'].get(role)
            if g is None:
                continue
            arms = [a[:2] for a in d['arms'].values()]
            held = (g[2] - z0) > 3.0 or any(math.dist(a, g[:2]) < CLEAR for a in arms)
            near_track = any(math.dist(a, track_o) < CLEAR for a in arms)
            tb = blob_of(d, sid)
            cands = [b for b in d['blobs'] if not b['robot'] and math.hypot(b['cx'] - track_o[0], b['cy'] - track_o[1]) <= RADIUS]
            item = dict(task=key[0], ep=key[1], role=role, turn=t, success=succ, decisive=dec, held=held,
                        near_track=near_track, present=tb is not None, n_cands=len(cands))
            if held or near_track:
                item['askable'] = False
                rows.append(item)
                continue
            item['askable'] = True
            if tb is None:
                item['outcome'] = 'missing'
                rows.append(item)
                continue
            moved = math.hypot(tb['cx'] - track_o[0], tb['cy'] - track_o[1])
            dist = sorted(cands, key=lambda b: math.hypot(b['cx'] - track_o[0], b['cy'] - track_o[1]))
            pick = dist[0] if dist else None
            ok = pick is not None and pick['major'] == sid
            others = [b for b in d['blobs'] if not b['robot'] and b['major'] != sid]
            gap = min((math.hypot(b['cx'] - tb['cx'], b['cy'] - tb['cy']) for b in others), default=99)
            twin_near = any(b['major_name'] == model for b in cands if b['major'] != sid)
            # run-time tracker
            cands_r = [b for b in d['blobs'] if not b['robot'] and math.hypot(b['cx'] - track_r[0], b['cy'] - track_r[1]) <= RADIUS]
            pr = min(cands_r, key=lambda b: math.hypot(b['cx'] - track_r[0], b['cy'] - track_r[1])) if cands_r else None
            ok_r = pr is not None and pr['major'] == sid
            if pr is not None:
                track_r = (pr['cx'], pr['cy'])
            # ambiguity: second nearest within 1.5x the nearest distance + 3 cm
            amb = len(dist) > 1 and (math.hypot(dist[1]['cx'] - track_o[0], dist[1]['cy'] - track_o[1])
                                     < 1.5 * math.hypot(dist[0]['cx'] - track_o[0], dist[0]['cy'] - track_o[1]) + 3)
            item.update(outcome='ok' if ok else 'wrong', ok_runtime=ok_r, moved=moved, gap=gap, twin_near=twin_near,
                        ambiguous=amb, purity=tb['purity'])
            rows.append(item)
            track_o = (tb['cx'], tb['cy'])

json.dump(rows, open(HERE / 'track_rows.json', 'w'))
ask = [r for r in rows if r['askable']]
pres = [r for r in ask if r['outcome'] != 'missing']
print('items total', len(rows), 'askable', len(ask), 'present', len(pres), 'missing', len(ask) - len(pres),
      'episodes', len({(r['task'], r['ep']) for r in rows}))
wrong = [r for r in pres if r['outcome'] == 'wrong']
print('oracle-update wrong', len(wrong), f"{len(wrong)/len(pres):.3f}", 'episodes', len({(r['task'], r['ep']) for r in wrong}))
print('run-time wrong', sum(not r['ok_runtime'] for r in pres), 'episodes', len({(r['task'], r['ep']) for r in pres if not r['ok_runtime']}))
for lo, hi in ((0, 3), (3, 10), (10, 999)):
    s = [r for r in pres if lo <= r['moved'] < hi]
    print(f'moved {lo}-{hi}: n={len(s)} wrong={sum(r["outcome"]=="wrong" for r in s)} amb={sum(r["ambiguous"] for r in s)}')
print('ambiguous', sum(r['ambiguous'] for r in pres), 'wrong among ambiguous', sum(r['ambiguous'] and r['outcome']=='wrong' for r in pres),
      'wrong not ambiguous', sum((not r['ambiguous']) and r['outcome']=='wrong' for r in pres))
print('twin near', sum(r['twin_near'] for r in pres), 'wrong with twin', sum(r['twin_near'] and r['outcome']=='wrong' for r in pres))
def phase(r):
    if r['success']:
        return 'success'
    if r['decisive'] is None:
        return 'fail?'
    return 'fail_pre' if r['turn'] <= r['decisive'] else 'fail_post'
print('by phase', collections.Counter((phase(r), r['outcome']) for r in pres))
print('wrong by task', collections.Counter(r['task'] for r in wrong))
for r in wrong:
    print(r['task'], r['ep'], r['role'], 't', r['turn'], 'succ', r['success'], 'dec', r['decisive'], f"moved {r['moved']:.1f} gap {r['gap']:.1f} twin {r['twin_near']} amb {r['ambiguous']} pur {r['purity']:.2f}")
