"""Code control for 'which way does the QR face' on rotate_qrcode (no model calls).

Run-time inputs: depth height map (robot masked), the sign's depth blob, and the horizontal offset between the
centroid of its highest cells (top 20% height) and its footprint centroid (the plate leans on its stand).
Offline: blob identity (segmentation) and the QR face normal from the GT quaternion (local axis that the
checker's target pose turns to -y, i.e. toward the robot).
"""
import json, math, sys, collections
from pathlib import Path
from multiprocessing import Pool
import numpy as np

HERE = Path(__file__).parent
G1 = HERE.parent / 'g1_candidates'
sys.path.insert(0, str(G1))
from scene import blobs, seg_cells, BOXES  # noqa: E402
from branchlab.rtscene import heightmap, capture  # noqa: E402
from branchlab.rtscene.labels import entity_names  # noqa: E402
from toe_code import rot, EPS, DIV, ROOT  # noqa: E402

QR_T = rot([0.707, 0.707, 0.0, 0.0])
N_LOCAL = QR_T.T @ np.array([0.0, -1.0, 0.0])
DIRS = {"right": 0.0, "up": 90.0, "left": 180.0, "down": 270.0}


def bucket(vx, vy):
    a = math.degrees(math.atan2(vy, vx)) % 360
    return min(DIRS, key=lambda k: abs((a - DIRS[k] + 180) % 360 - 180))


def process(key):
    e = EPS[key]
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    div = DIV.get(key, 999)
    out = []
    z0 = None
    for cap in [c for c in ep.captures() if c.kind == 'turn' and c.turn <= div]:
        st = ep.meta['captures'][cap.idx]['state']
        o = st['objects'].get('qrcode')
        if o is None:
            continue
        p = np.asarray(o['position_cm'])
        z0 = p[2] if z0 is None else z0
        if p[2] - z0 > 3:
            continue
        if any(math.dist(a['position_cm'][:2], p[:2]) < 12 for a in cap.arms.values()):
            continue
        n = rot(o['quat_wxyz']) @ N_LOCAL
        if np.linalg.norm(n[:2]) < 0.5:
            continue
        hm = heightmap.build(cap, BOXES, with_rgb=False)
        B = blobs(hm)
        segmap = seg_cells(cap, ep, hm)
        X, Y = hm.world_xy()
        sids = [s for s, nm in names.items() if nm == o.get('model')]
        best = None
        for b in B:
            ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
            share = dict(zip(ids.tolist(), (cnt / cnt.sum()).tolist()))
            if any(share.get(s, 0) > 0.5 for s in sids):
                d = math.hypot(b['cx'] - p[0], b['cy'] - p[1])
                if best is None or d < best[0]:
                    best = (d, b)
        if best is None or best[0] > 10:
            continue
        b = best[1]
        xs, ys = X[b['iy'], b['ix']], Y[b['iy'], b['ix']]
        h = np.nan_to_num(hm.height[b['iy'], b['ix']], nan=0.0)
        top = h >= np.percentile(h, 80)
        v = np.array([xs[top].mean() - xs.mean(), ys[top].mean() - ys.mean()])
        P = np.stack([xs - xs.mean(), ys - ys.mean()], 1)
        ev, evec = np.linalg.eigh(np.cov(P.T))
        out.append(dict(ep=key[1], turn=cap.turn, success=e['success'], truth=bucket(*n[:2]),
                        lean=bucket(*v), antilean=bucket(*(-v)), lean_len=float(np.linalg.norm(v)),
                        cos=float(np.dot(v, n[:2]) / (np.linalg.norm(v) * np.linalg.norm(n[:2]) + 1e-9)),
                        minor_axis=bucket(*evec[:, 0]), h95=float(np.percentile(h, 95))))
    return out


if __name__ == '__main__':
    keys = [k for k, e in EPS.items() if e['replay'] and k[0] == 'rotate_qrcode']
    rows = []
    with Pool(6) as pool:
        for r in pool.imap_unordered(process, keys):
            rows += r
    json.dump(rows, open(HERE / 'qr_code_rows.json', 'w'))
    print('items', len(rows), 'episodes', len({r['ep'] for r in rows}), 'truth', collections.Counter(r['truth'] for r in rows))
    print('lean == face', sum(r['lean'] == r['truth'] for r in rows), 'antilean == face', sum(r['antilean'] == r['truth'] for r in rows))
    print('cos(lean, face) values', sorted(round(r['cos'], 2) for r in rows))
    print('lean length cm', sorted(round(r['lean_len'], 1) for r in rows))
    first = {}
    for r in sorted(rows, key=lambda r: r['turn']):
        first.setdefault(r['ep'], r)
    print('first per episode: antilean==face', sum(r['antilean'] == r['truth'] for r in first.values()), '/', len(first),
          'lean==face', sum(r['lean'] == r['truth'] for r in first.values()))
