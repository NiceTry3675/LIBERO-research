"""Step 3b: depth candidates at EVERY replay-valid turn-start capture, plus (offline) each tracked object's
bounding-box centre in its own frame (from all four cameras' segmented points at turn 1)."""
import json, sys, math, pickle, re
from pathlib import Path
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from scene import *
from branchlab.rtscene.geometry import quat_to_matrix
from step3_replay import process as _unused  # noqa (keeps the same module layout)

HERE = Path(__file__).parent
ROOT = Path(__file__).resolve().parents[5]
eps = {(e['task'], e['episode']): e for e in json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))}
units = json.load(open(HERE / 'units.json'))
DIV = {}
for u in units:
    DIV[(u['task'], u['ep'])] = u['div']
ROBOTNAME = re.compile(r'(link\d*|wheel|castor|camera|base_link|footprint)', re.I)


def local_centres(ep, cap, names):
    """OFFLINE label: bbox centre (cm) of each tracked object in its own frame."""
    arr = np.load(ep.dir / 'captures.npz')
    objs = ep.meta['captures'][cap.idx]['state']['objects']
    out = {}
    pts_by_sid = {}
    for cam in ('top_camera', 'agent_camera', 'left_camera', 'right_camera'):
        P, valid = backproject(cap.depth(cam), cap.K(cam), cap.E(cam))
        seg = arr[f'{cam}_seg'][cap.idx]
        for sid in np.unique(seg[valid]):
            m = valid & (seg == sid)
            pts_by_sid.setdefault(int(sid), []).append(P[m])
    for role, o in objs.items():
        if role in ('wall', 'table'):
            continue
        model = o.get('model')
        sids = [s for s, n in names.items() if n == model and s in pts_by_sid]
        if not sids:
            continue
        R = quat_to_matrix(o['quat_wxyz'])
        org = np.asarray(o['position_cm'])
        def cen(s):
            Q = np.concatenate(pts_by_sid[s])
            return Q
        s = min(sids, key=lambda s: np.linalg.norm(np.median(cen(s), 0)[:2] - org[:2]))
        Q = (cen(s) - org) @ R          # local frame
        if len(Q) < 30:
            continue
        lo, hi = np.percentile(Q, 1, axis=0), np.percentile(Q, 99, axis=0)
        out[role] = ((lo + hi) / 2).tolist()
    return out


def process(key):
    task, epi = key
    e = eps[key]
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    div = DIV.get(key, 999)
    caps = [c for c in ep.captures() if c.kind == 'turn' and c.turn <= div]
    out = {}
    for cap in caps:
        hm = heightmap.build(cap, BOXES, with_rgb=False)
        B = blobs(hm)
        segmap = seg_cells(cap, ep, hm)
        cents = object_centres(cap, ep, names)
        X, Y = hm.world_xy()
        keep = []
        for b in B:
            ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
            share = {int(i): float(c / cnt.sum()) for i, c in zip(ids, cnt)}
            b['major'] = max(share, key=share.get)
            b['major_name'] = names.get(b['major'], '')
            b['purity'] = share[b['major']]
            b['members'] = {i: s for i, s in share.items() if s >= 0.15}
            b['robot'] = bool(ROBOTNAME.search(b['major_name'])) and b['major_name'] not in ('', )
            b['xs'] = X[b['iy'], b['ix']].astype(np.float32)
            b['ys'] = Y[b['iy'], b['ix']].astype(np.float32)
            del b['iy'], b['ix']
            keep.append(b)
        st = ep.meta['captures'][cap.idx]['state']
        out[cap.turn] = dict(blobs=keep, cents=cents, objects={r: o['position_cm'] for r, o in st['objects'].items()},
                             quats={r: o['quat_wxyz'] for r, o in st['objects'].items()},
                             models={r: o.get('model') for r, o in st['objects'].items()},
                             arms={a: st[a]['position_cm'] for a in ('left', 'right')}, table_z=st['table_z_cm'])
    first = [c for c in ep.captures() if c.kind == 'turn'][0]
    lc = local_centres(ep, first, names)
    return key, out, lc


if __name__ == '__main__':
    keys = [k for k, e in eps.items() if e['replay']]
    res, LC = {}, {}
    with Pool(6) as p:
        for k, out, lc in p.imap_unordered(process, keys):
            res[k] = out
            LC[k] = lc
            print(k, len(out), flush=True)
    pickle.dump(res, open(HERE / 'replay_scenes_all.pkl', 'wb'))
    json.dump({f'{k[0]}#{k[1]}': v for k, v in LC.items()}, open(HERE / 'local_centres.json', 'w'), indent=0)
