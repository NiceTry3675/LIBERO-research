"""Step 4: nearest-candidate correctness for every approach decision."""
import json, sys, math, pickle, collections
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
units = json.load(open(HERE / 'units.json'))
scenes = pickle.load(open(HERE / 'replay_scenes.pkl', 'rb'))
RECEPTACLES = {'shoe_box', 'target_block', 'scale', 'breadbasket', 'dustbin'}


def d2(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def footprint_dist(b, p):
    return float(np.min(np.hypot(b['xs'] - p[0], b['ys'] - p[1])))


def intended_sids(u, cap):
    cents = cap['cents']
    if u['intended_roles']:
        out = []
        for role in u['intended_roles']:
            model = cap['models'].get(role) or u['models'].get(role)
            pos = cap['objects'].get(role) or u['gt'].get(role)
            c = [s for s, v in cents.items() if v['name'] == model]
            if c and pos:
                s = min(c, key=lambda s: d2((cents[s]['x'], cents[s]['y']), pos))
                if d2((cents[s]['x'], cents[s]['y']), pos) < 12:
                    out.append(s)
        return out
    return [s for s, v in cents.items() if v['name'] == u['intended_model']]


def lookalike_sids(u, cap, intended):
    cents = cap['cents']
    names = {cents[s]['name'] for s in intended}
    return [s for s, v in cents.items() if v['name'] in names and s not in intended]


rows = []
for u in units:
    aim = u['aim'][:2]
    r = dict(task=u['task'], ep=u['ep'], success=u['success'], turn=u['turn'], arm=u['arm'], kind=u['kind'],
             outcome=u['outcome'], height=u['height'], valid_replay=u['valid_replay'])
    # ---------- A: depth candidates on replay-valid turns ----------
    sc = scenes.get((u['task'], u['ep']), {})
    cap = sc.get(u['turn']) if u['valid_replay'] else None
    if cap is not None:
        common = [k for k in u['gt'] if k in cap['objects'] and k != 'wall']
        match = max([math.dist(u['gt'][k], cap['objects'][k]) for k in common] or [0])
        armerr = math.dist(cap['arms'][u['arm']], u['aim']) if False else None
        I = intended_sids(u, cap)
        B = cap['blobs']
        r['A_match_cm'] = match
        if I and match <= 1.5:
            cents = cap['cents']
            ic = min(I, key=lambda s: d2((cents[s]['x'], cents[s]['y']), aim))
            r['A_aim_err'] = d2((cents[ic]['x'], cents[ic]['y']), aim)
            own = [b for b in B if b['major'] in I]
            r['A_intended_has_blob'] = bool(own)
            bc = min(B, key=lambda b: d2((b['cx'], b['cy']), aim))
            fp = [(footprint_dist(b, aim), d2((b['cx'], b['cy']), aim), i) for i, b in enumerate(B)]
            bf = B[min(fp)[2]]
            r['A_nearest_centroid_ok'] = bc['major'] in I
            r['A_nearest_footprint_ok'] = bf['major'] in I
            r['A_nearest_centroid_name'] = bc['major_name']
            r['A_nearest_footprint_name'] = bf['major_name']
            r['A_aim_to_any_blob'] = min(fp)[0]
            r['A_aim_on_intended'] = min([footprint_dist(b, aim) for b in own] or [99])
            L = lookalike_sids(u, cap, I)
            r['A_nearest_lookalike'] = (bc['major'] in L) or (bf['major'] in L)
            r['A_nearest_centroid_purity'] = bc['purity']
            r['A_nearest_merged_with_intended'] = any(s in I for s in bc['members']) and bc['major'] not in I
            # gap: intended centre to nearest other candidate centroid
            if own:
                o = max(own, key=lambda b: b['area'])
                others = [b for b in B if b['major'] not in I]
                r['A_gap_cm'] = min([d2((o['cx'], o['cy']), (b['cx'], b['cy'])) for b in others] or [99])
                r['A_gap_fp_cm'] = min([float(np.min(np.hypot(b['xs'][:, None] - o['xs'][None, ::4], b['ys'][:, None] - o['ys'][None, ::4])))
                                         for b in others if d2((o['cx'], o['cy']), (b['cx'], b['cy'])) < 40] or [99])
            r['A_n_blobs'] = len(B)
            # named point (Gemini's text) nearest to the aim
            if u['named']:
                nd = min(u['named'], key=lambda t: d2(t[1:], aim))
                r['named_desc'] = nd[0]
                r['named_to_aim'] = d2(nd[1:], aim)
                r['A_named_err'] = d2((cents[ic]['x'], cents[ic]['y']), nd[1:])
                bn = min(B, key=lambda b: d2((b['cx'], b['cy']), nd[1:]))
                fpn = min([(footprint_dist(b, nd[1:]), d2((b['cx'], b['cy']), nd[1:]), i) for i, b in enumerate(B)])
                r['A_named_nearest_centroid_ok'] = bn['major'] in I
                r['A_named_nearest_footprint_ok'] = B[fpn[2]]['major'] in I
        else:
            r['A_skip'] = 'no intended object visible' if not I else f'scene differs {match:.1f} cm'
    # ---------- B: ground-truth proxy, all turns (tasks with target poses) ----------
    if u['intended_roles']:
        cand = {}
        t1 = sc.get(1)
        for role, p in u['gt'].items():
            if role in RECEPTACLES and t1:
                # receptacle origins are not their visual centres: use the turn-1 seg centre (static)
                model = u['models'][role]
                c = [v for v in t1['cents'].values() if v['name'] == model]
                if c:
                    v = min(c, key=lambda v: d2((v['x'], v['y']), p))
                    cand[role] = (v['x'], v['y'])
                    continue
            if p[2] < u['table_z'] - 10:
                continue          # fell off the table
            cand[role] = tuple(p[:2])
        if t1:
            tracked_models = collections.Counter(u['models'].values())
            used = set()
            for role, p in u['gt'].items():
                c = [s for s, v in t1['cents'].items() if v['name'] == u['models'][role] and s not in used]
                if c:
                    used.add(min(c, key=lambda s: d2((t1['cents'][s]['x'], t1['cents'][s]['y']), t1['objects'].get(role, p))))
            for s, v in t1['cents'].items():
                if s not in used:
                    cand[f'static:{v["name"]}:{s}'] = (v['x'], v['y'])
        ir = u['intended_roles'][0]
        if ir in cand:
            r['B_aim_err'] = d2(cand[ir], aim)
            near = min(cand, key=lambda k: d2(cand[k], aim))
            r['B_nearest_ok'] = near == ir
            r['B_nearest'] = near
            r['B_static_clutter'] = bool(t1)
            r['B_gap_cm'] = min([d2(cand[ir], v) for k, v in cand.items() if k != ir] or [99])
            if u['named']:
                nd = min(u['named'], key=lambda t: d2(t[1:], aim))
                r['B_named_to_aim'] = d2(nd[1:], aim)
                r['B_named_err'] = d2(cand[ir], nd[1:])
                r['B_named_nearest_ok'] = min(cand, key=lambda k: d2(cand[k], nd[1:])) == ir
            if 'other_target' in u and u['other_target'] in cand:
                r['B_other_target_dist'] = d2(cand[u['other_target']], aim)
        else:
            r['B_skip'] = 'intended off table'
    rows.append(r)
json.dump(rows, open(HERE / 'rows.json', 'w'), indent=0)
print(len(rows))
