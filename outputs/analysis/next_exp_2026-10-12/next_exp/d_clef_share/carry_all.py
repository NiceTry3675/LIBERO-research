"""Code carry of identity over ALL rt8d turn captures (replay-internal GT for labels; no model calls).

For each task-role object (bound correctly at its first capture), at each later 'askable' capture (object resting on
the table, both fingertips >= 12 cm xy from it), the code prior picks the nearest non-robot blob to an anchor:
  - the object's last confirmed position, or
  - if it was held since then: the holding arm's fingertip xy at the last held turn start (run-time: the harness's
    caught-close / open feedback tells which arm held it; GT is used here only to detect holding).
Correct if the picked blob's segmentation major is the object. Strata: moved <3 / 3-10 / >=10 cm (not carried),
carried, toppled (axis change > 45 deg). 'Ambiguous' = second-nearest within 1.5x nearest + 3 cm.
"""
import json, math, pickle, collections
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
ROOT = Path(__file__).resolve().parents[5]
R = pickle.load(open(HERE / 'all_turns.pkl', 'rb'))
EPS = {(e['task'], e['episode']): e for e in json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))}
code = json.load(open(ROOT / 'outputs/analysis/failure_ceiling/coding.json'))['post_skeptic']
DIV = {(u['task'], u['ep']): u['div'] for u in json.load(open(HERE.parent / 'g1_candidates/units.json'))}


def rot(q):
    w, x, y, z = q
    return np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)],
                     [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)],
                     [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])


def sid_for(d, role):
    model = d['models'][role]
    cand = [s for s, n in d['sid_names'].items() if n == model]
    if not cand:
        return None
    g = d['objects'][role]
    best = None
    for b in d['blobs']:
        if b['major'] in cand and not b['robot']:
            dd = math.hypot(b['cx'] - g[0], b['cy'] - g[1])
            if best is None or dd < best[0]:
                best = (dd, b['major'])
    return best[1] if best and best[0] < 12 else None


rows = []
for key, turns in R.items():
    ts = sorted(turns)
    d0 = turns[ts[0]]
    roles = [r for r, m in d0['models'].items() if r not in ('wall', 'table') and not r.startswith('clutter') and m]
    dec = code.get(f'{key[0]}#{key[1]}', {}).get('decisive_turn')
    succ = EPS[key]['success']
    div = DIV.get(key, 0)
    for role in roles:
        sid = sid_for(d0, role)
        if sid is None:
            continue
        z0 = d0['objects'][role][2]
        up0 = rot(d0['quats'][role])[:, 2]
        last = None
        held_arm_xy = None
        held_since = False
        for t in ts:
            d = turns[t]
            g = d['objects'].get(role)
            if g is None:
                continue
            arms = d['arms']
            near = {a: math.dist(p[:2], g[:2]) for a, p in arms.items()}
            lifted = g[2] - z0 > 3.0
            if lifted:
                a = min(near, key=near.get)
                if near[a] < 10:
                    held_since = True
                    held_arm_xy = arms[a][:2]
                continue
            if min(near.values()) < 12:
                continue
            tb = [b for b in d['blobs'] if b['major'] == sid and not b['robot']]
            tb = max(tb, key=lambda b: b['area']) if tb else None
            if last is None:
                if tb is not None:
                    last = (tb['cx'], tb['cy'])
                    up_last = rot(d['quats'][role])[:, 2]
                continue
            anchor = held_arm_xy if held_since and held_arm_xy is not None else last
            cands = sorted([b for b in d['blobs'] if not b['robot']],
                           key=lambda b: math.hypot(b['cx'] - anchor[0], b['cy'] - anchor[1]))
            cands = [b for b in cands if math.hypot(b['cx'] - anchor[0], b['cy'] - anchor[1]) <= 30]
            up = rot(d['quats'][role])[:, 2]
            topple = math.degrees(math.acos(np.clip(abs(float(np.dot(up, up_last))), -1, 1))) > 45
            item = dict(task=key[0], ep=key[1], role=role, turn=t, success=succ, decisive=dec, valid=t <= div,
                        carried=held_since, toppled=topple, present=tb is not None)
            if tb is None:
                item.update(outcome='missing')
            else:
                moved = math.hypot(tb['cx'] - last[0], tb['cy'] - last[1])
                pick = cands[0] if cands else None
                ok = pick is not None and pick['major'] == sid
                amb = len(cands) > 1 and (math.hypot(cands[1]['cx'] - anchor[0], cands[1]['cy'] - anchor[1])
                                          < 1.5 * math.hypot(cands[0]['cx'] - anchor[0], cands[0]['cy'] - anchor[1]) + 3)
                twin = any(b['major_name'] == d['models'][role] and b['major'] != sid for b in cands[:4])
                item.update(outcome='ok' if ok else 'wrong', moved=moved, ambiguous=amb, twin=twin,
                            k=min(len(cands), 6))
                last = (tb['cx'], tb['cy'])
                up_last = up
            held_since = False
            held_arm_xy = None
            rows.append(item)

json.dump(rows, open(HERE / 'carry_rows.json', 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
pres = [r for r in rows if r['outcome'] != 'missing']
print('askable items', len(rows), 'present', len(pres), 'missing', len(rows) - len(pres),
      'episodes', len({(r['task'], r['ep']) for r in rows}))
W = [r for r in pres if r['outcome'] == 'wrong']
print('code carry wrong', len(W), f"{len(W)/len(pres):.3f}", 'episodes', len({(r['task'], r['ep']) for r in W}))


def stratum(r):
    if r['toppled']:
        return 'toppled'
    if r['carried']:
        return 'carried'
    if r['moved'] >= 10:
        return 'moved>=10'
    if r['moved'] >= 3:
        return 'moved3-10'
    return 'static'


S = collections.defaultdict(lambda: [0, 0, 0, set()])
for r in pres:
    s = S[stratum(r)]
    s[0] += 1; s[1] += r['outcome'] == 'wrong'; s[2] += r['ambiguous']; s[3].add((r['task'], r['ep']))
for k, (n, w, a, e) in S.items():
    print(f'{k:10s} n={n:4d} wrong={w:3d} ambiguous={a:3d} episodes={len(e)}')
hard = [r for r in pres if r['outcome'] == 'wrong' or r['ambiguous'] or r['toppled'] or r['carried'] or r['moved'] >= 10]
print('hard stratum (wrong or ambiguous or toppled/carried/moved>=10):', len(hard), 'episodes', len({(r['task'], r['ep']) for r in hard}),
      'of which twin-near', sum(r['twin'] for r in hard))
print('wrong by task', collections.Counter(r['task'] for r in W))
def phase(r):
    if r['success']:
        return 'success'
    if r['decisive'] is None:
        return 'fail?'
    return 'fail_pre' if r['turn'] <= r['decisive'] else 'fail_post'
print('wrong by phase', collections.Counter(phase(r) for r in W), 'valid-prefix wrong', sum(r['valid'] for r in W))
print('all by phase', collections.Counter(phase(r) for r in pres))
print('missing by stratum', collections.Counter((r['carried'], r['toppled']) for r in rows if r['outcome'] == 'missing'))
