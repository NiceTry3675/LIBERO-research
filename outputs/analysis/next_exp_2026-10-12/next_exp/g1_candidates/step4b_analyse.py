"""Step 4b: nearest-candidate correctness with arm-clear depth candidates (A) and a ground-truth proxy over all
turns with bounding-box centres (B)."""
import json, sys, math, pickle, collections
from pathlib import Path
import numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
sys.path.insert(0, _REPO+'/src')
from branchlab.rtscene.geometry import quat_to_matrix

HERE = Path(__file__).parent
units = json.load(open(HERE / 'units.json'))
scenes = pickle.load(open(HERE / 'replay_scenes_all.pkl', 'rb'))
LC = json.load(open(HERE / 'local_centres.json'))
RECEPT = {'shoe_box', 'scale', 'breadbasket', 'dustbin'}
FLAT = {'target_block'}
CLEAR = 12.0

# model-average local centres for episodes without replay
avg = collections.defaultdict(list)
for k, d in LC.items():
    task = k.split('#')[0]
    for role, c in d.items():
        avg[(task, role)].append(c)
avg = {k: np.mean(v, 0) for k, v in avg.items()}


def d2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def fpd(b, p):
    return float(np.min(np.hypot(b['xs'] - p[0], b['ys'] - p[1])))


def centre(u, role, pos, quat):
    lc = LC.get(f"{u['task']}#{u['ep']}", {}).get(role)
    if lc is None:
        lc = avg.get((u['task'], role))
    if lc is None or quat is None:
        return tuple(pos[:2]), False
    c = np.asarray(pos) + quat_to_matrix(quat) @ np.asarray(lc)
    return (float(c[0]), float(c[1])), True


def tilt(q0, q1):
    R0, R1 = quat_to_matrix(q0), quat_to_matrix(q1)
    k = int(np.argmax(np.abs(R0[2])))
    u0 = R0[:, k] * np.sign(R0[2, k]); u1 = R1[:, k] * np.sign(R0[2, k])
    return float(np.degrees(np.arccos(np.clip(u0 @ u1, -1, 1))))


# trace quaternions per (task, ep, turn) for tracked roles
from tracepos import load_trace
QUAT = {}
GT_TURN = {}
eps = json.load(open(_REPO+'/outputs/analysis/failure_ceiling/episodes.json'))
for e in eps:
    for r in load_trace(e['trace']):
        QUAT[(e['task'], e['episode'], r['turn'])] = {k: o.get('quat_wxyz') for k, o in r['state']['objects'].items()}
        GT_TURN[(e['task'], e['episode'], r['turn'])] = {k: o['position_cm'] for k, o in r['state']['objects'].items()}
    QUAT[(e['task'], e['episode'], 0)] = QUAT[(e['task'], e['episode'], 1)]

rows = []
for u in units:
    if u['kind'] == 'descent' and u['height'] > 20:
        continue
    aim = u['aim'][:2]
    key = (u['task'], u['ep'])
    r = dict(task=u['task'], ep=u['ep'], success=u['success'], turn=u['turn'], arm=u['arm'], kind=u['kind'],
             outcome=u['outcome'], height=round(u['height'], 1), aim=[round(v, 1) for v in aim], plan=u['plan'][:160])
    sc = scenes.get(key, {})
    # ---------------- A: depth candidates from the latest arm-clear valid capture ----------------
    if u['valid_replay'] and sc:
        cands = [t for t in sorted(sc) if t <= u['turn'] and all(d2(sc[t]['arms'][a], aim) >= CLEAR for a in ('left', 'right'))]
        if cands:
            c = cands[-1]
            S = sc[c]
            cents = S['cents']
            B = [b for b in S['blobs'] if not b['robot']]
            # intended instances
            if u['intended_roles'] or 'other_target' in u:
                roles = list(u['intended_roles']) + ([u['other_target']] if 'other_target' in u else [])
                sid_of = {}
                for role in roles:
                    model, pos = S['models'].get(role), S['objects'].get(role)
                    cs = [s for s, v in cents.items() if v['name'] == model]
                    if cs and pos:
                        s = min(cs, key=lambda s: d2((cents[s]['x'], cents[s]['y']), pos))
                        if d2((cents[s]['x'], cents[s]['y']), pos) < 16:
                            sid_of[role] = s
                I = [sid_of[x] for x in u['intended_roles'] if x in sid_of]
                Iany = list(sid_of.values())
            else:
                basket = [b for b in S['blobs'] if b['major_name'] in ('076_breadbasket',)]
                I = []
                for s, v in cents.items():
                    if v['name'] != u['intended_model']:
                        continue
                    placed = any(fpd(b, (v['x'], v['y'])) < 1.0 or s in b['members'] for b in basket)
                    if not placed:
                        I.append(s)
                Iany = I
            r['A_cap_turn'] = c
            r['A_cap_age'] = u['turn'] - c
            gtc = GT_TURN.get((u['task'], u['ep'], c), {})
            common = [k for k in gtc if k in S['objects'] and k != 'wall']
            r['A_cap_match'] = max([math.dist(gtc[k], S['objects'][k]) for k in common] or [0])
            if not Iany:
                r['A_skip'] = 'intended not visible on the table in the candidate capture'
            else:
                ic = min(Iany, key=lambda s: d2((cents[s]['x'], cents[s]['y']), aim))
                r['A_aim_err'] = d2((cents[ic]['x'], cents[ic]['y']), aim)
                if I:
                    ia = min(I, key=lambda s: d2((cents[s]['x'], cents[s]['y']), aim))
                    r['A_aim_err_arm'] = d2((cents[ia]['x'], cents[ia]['y']), aim)
                own = [b for b in B if b['major'] in Iany]
                r['A_has_blob'] = bool(own)
                bc = min(B, key=lambda b: d2((b['cx'], b['cy']), aim))
                fl = sorted((fpd(b, aim), d2((b['cx'], b['cy']), aim), i) for i, b in enumerate(B))
                bf = B[fl[0][2]]
                r['A_c_ok'] = bc['major'] in Iany
                r['A_f_ok'] = bf['major'] in Iany
                r['A_c_ok_arm'] = bc['major'] in I if I else None
                r['A_c_name'] = bc['major_name']; r['A_f_name'] = bf['major_name']
                r['A_aim_to_blob'] = fl[0][0]
                r['A_merged'] = (any(s in Iany for s in bc['members']) and bc['major'] not in Iany)
                if own:
                    o = max(own, key=lambda b: b['area'])
                    others = [b for b in B if b['major'] not in Iany]
                    r['A_gap'] = min([d2((o['cx'], o['cy']), (b['cx'], b['cy'])) for b in others] or [99])
                # staleness of the intended object between capture and decision (tracked roles only)
                if u['intended_roles']:
                    mv = [math.dist(S['objects'][x], u['gt'][x]) for x in list(u['intended_roles']) + ([u['other_target']] if 'other_target' in u else []) if x in S['objects'] and x in u['gt']]
                    r['A_moved'] = max(mv) if mv else None
                elif u['turn'] in sc:
                    Ct = sc[u['turn']]['cents']
                    now = [(v['x'], v['y']) for v in Ct.values() if v['name'] == u['intended_model']]
                    p = (cents[ic]['x'], cents[ic]['y'])
                    r['A_moved'] = min([d2(p, q) for q in now] or [99])
                if u['named']:
                    nd = min(u['named'], key=lambda t: d2(t[1:], aim))
                    r['named_desc'] = nd[0][-50:]; r['named_to_aim'] = d2(nd[1:], aim)
                    r['A_named_err'] = d2((cents[ic]['x'], cents[ic]['y']), nd[1:])
                    bn = min(B, key=lambda b: d2((b['cx'], b['cy']), nd[1:]))
                    r['A_named_c_ok'] = bn['major'] in Iany
    # ---------------- B: GT proxy over all turns (tasks with target poses) ----------------
    if u['intended_roles']:
        q = QUAT.get((u['task'], u['ep'], u['turn']), {})
        q1 = QUAT.get((u['task'], u['ep'], 1), {})
        t1 = sc.get(1)
        cand, approx = {}, False
        for role, p in u['gt'].items():
            if role in FLAT:
                continue
            if p[2] < u['table_z'] - 10:
                continue
            if role in RECEPT and t1:
                cs = [v for v in t1['cents'].values() if v['name'] == u['models'][role]]
                if cs:
                    v = min(cs, key=lambda v: d2((v['x'], v['y']), p))
                    cand[role] = (v['x'], v['y'])
                    continue
            cand[role], ok = centre(u, role, p, q.get(role))
            if role in u['intended_roles'] and f"{u['task']}#{u['ep']}" not in LC:
                approx = True
        if t1:
            used = set()
            for role in u['gt']:
                cs = [s for s, v in t1['cents'].items() if v['name'] == u['models'][role] and s not in used]
                if cs and role in t1['objects']:
                    used.add(min(cs, key=lambda s: d2((t1['cents'][s]['x'], t1['cents'][s]['y']), t1['objects'][role])))
            for s, v in t1['cents'].items():
                if s not in used:
                    cand[f'static:{v["name"]}'] = (v['x'], v['y'])
        ir = u['intended_roles'][0]
        targets = [ir] + ([u['other_target']] if 'other_target' in u else [])
        if ir in cand:
            r['B_aim_err'] = d2(cand[ir], aim)
            near = min(cand, key=lambda k: d2(cand[k], aim))
            r['B_near'] = near
            r['B_ok_arm'] = near == ir
            r['B_ok_any'] = near in targets
            r['B_static'] = bool(t1)
            r['B_centre_approx'] = approx
            r['B_tilt'] = tilt(q1[ir], q[ir]) if q1.get(ir) and q.get(ir) else None
            r['B_gap'] = min([d2(cand[ir], v) for k, v in cand.items() if k != ir] or [99])
            r['B_second'] = sorted(d2(v, aim) for k, v in cand.items())[1] if len(cand) > 1 else 99
            if 'other_target' in u and u['other_target'] in cand:
                r['B_other_dist'] = d2(cand[u['other_target']], aim)
            if u['named']:
                nd = min(u['named'], key=lambda t: d2(t[1:], aim))
                r['B_named_to_aim'] = d2(nd[1:], aim)
                r['B_named_err'] = d2(cand[ir], nd[1:])
                nn = min(cand, key=lambda k: d2(cand[k], nd[1:]))
                r['B_named_ok_any'] = nn in targets
        else:
            r['B_skip'] = 'intended off table'
    rows.append(r)
json.dump(rows, open(HERE / 'rows_b.json', 'w'), indent=0)
print(len(rows))
