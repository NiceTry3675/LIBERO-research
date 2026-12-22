"""Code control for the 'which end is the toe' anchor read (no model calls).

Run-time inputs only for the prediction: noise-free depth height map with the robot masked (rtscene.heightmap),
a depth blob, its PCA long axis, and the height / width profile along that axis.
Offline only: the shoe's blob identity (segmentation majority) and the GT toe direction (quaternion), for scoring.

Rules (fixed before looking at results):
  H  heel = the end whose outer 30% of cells has the higher 90th-percentile height
  W  toe  = the end whose outer 30% is narrower (perpendicular extent)
  M  heel = the end nearer the cell of maximum height
Items: replay-valid turn-start captures of place_shoe / place_dual_shoes (rt8d) where the shoe rests on the table
(z within 3 cm of its start, tilt < 30 deg) and both fingertips are >= 12 cm (xy) from it.
"""
import json, math, pickle, sys, collections
from pathlib import Path
from multiprocessing import Pool
import numpy as np

HERE = Path(__file__).parent
G1 = HERE.parent / 'g1_candidates'
sys.path.insert(0, str(G1))
from scene import blobs, seg_cells, BOXES  # noqa: E402
from branchlab.rtscene import heightmap, capture  # noqa: E402
from branchlab.rtscene.labels import entity_names  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
EPS = {(e['task'], e['episode']): e for e in json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))}
DIV = {(u['task'], u['ep']): u['div'] for u in json.load(open(G1 / 'units.json'))}


def rot(q):
    w, x, y, z = q
    return np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)],
                     [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)],
                     [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])


TOE_LOCAL = rot([0.5, 0.5, -0.5, -0.5]).T @ np.array([-1.0, 0.0, 0.0])
UP_LOCAL = None


def process(key):
    e = EPS[key]
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    div = DIV.get(key, 999)
    out = []
    caps = [c for c in ep.captures() if c.kind == 'turn' and c.turn <= div]
    start = {}
    for cap in caps:
        st = ep.meta['captures'][cap.idx]['state']
        shoes = {r: o for r, o in st['objects'].items() if 'shoe' in r and 'box' not in r}
        if not shoes:
            continue
        hm = None
        for role, o in shoes.items():
            p = np.asarray(o['position_cm'])
            start.setdefault(role, p)
            R = rot(o['quat_wxyz'])
            toe = R @ TOE_LOCAL
            tilt = math.degrees(math.acos(min(1, abs(toe[2]) if False else 1)))  # placeholder
            if abs(p[2] - start[role][2]) > 3 or abs(toe[2]) > 0.5:
                continue
            arms = [a['position_cm'][:2] for a in cap.arms.values()]
            if any(math.dist(a, p[:2]) < 12 for a in arms):
                continue
            if hm is None:
                hm = heightmap.build(cap, BOXES, with_rgb=False)
                B = blobs(hm)
                segmap = seg_cells(cap, ep, hm)
                X, Y = hm.world_xy()
            sids = [s for s, n in names.items() if n == o.get('model')]
            best = None
            for b in B:
                ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
                share = dict(zip(ids.tolist(), (cnt / cnt.sum()).tolist()))
                for s in sids:
                    if share.get(s, 0) > 0.5:
                        d = math.hypot(b['cx'] - p[0], b['cy'] - p[1])
                        if best is None or d < best[0]:
                            best = (d, b, share.get(s))
            if best is None or best[0] > 8:
                out.append(dict(task=key[0], ep=key[1], turn=cap.turn, role=role, found=False))
                continue
            b = best[1]
            xs, ys = X[b['iy'], b['ix']], Y[b['iy'], b['ix']]
            h = np.nan_to_num(hm.height[b['iy'], b['ix']], nan=0.0)
            P = np.stack([xs - xs.mean(), ys - ys.mean()], 1)
            ev, evec = np.linalg.eigh(np.cov(P.T))
            ax = evec[:, 1]
            s = P @ ax
            t = P @ evec[:, 0]
            lo, hi = np.percentile(s, 30), np.percentile(s, 70)
            endA, endB = s >= hi, s <= lo           # A = +axis end
            hA, hB = np.percentile(h[endA], 90), np.percentile(h[endB], 90)
            wA, wB = np.ptp(t[endA]), np.ptp(t[endB])
            smax = s[np.argmax(h)]
            truth_A_is_toe = float(np.dot(toe[:2], ax)) > 0
            pred_H = hA < hB          # A is toe if A is lower (heel higher)
            pred_W = wA < wB          # A is toe if narrower
            pred_M = smax < 0         # max height on B side -> heel at B -> A toe
            out.append(dict(task=key[0], ep=key[1], turn=cap.turn, role=role, found=True,
                            axis_cos=abs(float(np.dot(toe[:2] / (np.linalg.norm(toe[:2]) + 1e-9), ax))),
                            H=pred_H == truth_A_is_toe, W=pred_W == truth_A_is_toe, M=pred_M == truth_A_is_toe,
                            dh=float(abs(hA - hB)), dw=float(abs(wA - wB)), length=float(np.ptp(s)),
                            hA=float(hA), hB=float(hB), purity=best[2], success=e['success']))
    return out


if __name__ == '__main__':
    keys = [k for k, e in EPS.items() if e['replay'] and k[0] in ('place_shoe', 'place_dual_shoes')]
    rows = []
    with Pool(6) as pool:
        for r in pool.imap_unordered(process, keys):
            rows += r
    json.dump(rows, open(HERE / 'toe_code_rows.json', 'w'), default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    f = [r for r in rows if r['found']]
    print('items', len(rows), 'found', len(f), 'episodes', len({(r['task'], r['ep']) for r in f}),
          'shoe-episodes', len({(r['task'], r['ep'], r['role']) for r in f}))
    for rule in 'HWM':
        print(rule, f"{sum(r[rule] for r in f)}/{len(f)} = {sum(r[rule] for r in f)/max(1,len(f)):.3f}")
    # first capture per shoe only (independent-ish)
    first = {}
    for r in sorted(f, key=lambda r: r['turn']):
        first.setdefault((r['task'], r['ep'], r['role']), r)
    ff = list(first.values())
    for rule in 'HWM':
        print('first-capture', rule, f"{sum(r[rule] for r in ff)}/{len(ff)}")
    print('axis agreement (|cos| of PCA axis vs toe axis): median', np.median([r['axis_cos'] for r in f]))
    print('dh median', np.median([r['dh'] for r in f]), 'hA/hB examples', [(round(r['hA'],1), round(r['hB'],1), r['H']) for r in ff][:20])
    by = collections.defaultdict(list)
    for r in f:
        by[r['task']].append(r)
    for t, s in by.items():
        print(t, len(s), {rule: round(sum(r[rule] for r in s)/len(s), 3) for rule in 'HWM'})
