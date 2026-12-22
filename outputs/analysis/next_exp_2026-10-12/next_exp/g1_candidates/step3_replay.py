"""Step 3: depth candidates at the turn-start capture of every replay-valid decision turn (+ turn 1 of every replay).
Blob identities come from segmentation (offline scoring only)."""
import json, sys, math, pickle
from pathlib import Path
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from scene import *

HERE = Path(__file__).parent
ROOT = Path(__file__).resolve().parents[5]
eps = {(e['task'], e['episode']): e for e in json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))}
units = json.load(open(HERE / 'units.json'))


def process(key):
    task, epi, turns = key
    e = eps[(task, epi)]
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    caps = {c.turn: c for c in ep.captures() if c.kind == 'turn'}
    out = {}
    for t in sorted(set(turns) | {1}):
        if t not in caps:
            continue
        cap = caps[t]
        hm = heightmap.build(cap, BOXES, with_rgb=False)
        B = blobs(hm)
        segmap = seg_cells(cap, ep, hm)
        cents = object_centres(cap, ep, names)
        X, Y = hm.world_xy()
        for b in B:
            ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
            share = {int(i): float(c / cnt.sum()) for i, c in zip(ids, cnt)}
            b['major'] = max(share, key=share.get)
            b['major_name'] = names.get(b['major'], '')
            b['purity'] = share[b['major']]
            b['members'] = {i: s for i, s in share.items() if s >= 0.15}
            b['xs'] = X[b['iy'], b['ix']].astype(np.float32)
            b['ys'] = Y[b['iy'], b['ix']].astype(np.float32)
            del b['iy'], b['ix']
        objs = ep.meta['captures'][cap.idx]['state']['objects']
        arms = ep.meta['captures'][cap.idx]['state']
        out[t] = dict(blobs=B, cents=cents, objects={r: o['position_cm'] for r, o in objs.items()},
                      models={r: o.get('model') for r, o in objs.items()},
                      arms={a: arms[a]['position_cm'] for a in ('left', 'right')})
    return (task, epi), out


if __name__ == '__main__':
    need = {}
    for u in units:
        if eps[(u['task'], u['ep'])]['replay']:
            need.setdefault((u['task'], u['ep']), set())
            if u['valid_replay']:
                need[(u['task'], u['ep'])].add(u['turn'])
    keys = [(t, e, sorted(v)) for (t, e), v in need.items()]
    # include replays with no decision too (turn 1 only)
    for (t, e), ee in eps.items():
        if ee['replay'] and (t, e) not in need:
            keys.append((t, e, []))
    print(len(keys), 'episodes', sum(len(k[2]) for k in keys), 'decision turns', flush=True)
    res = {}
    with Pool(6) as p:
        for k, out in p.imap_unordered(process, keys):
            res[k] = out
            print(k, len(out), flush=True)
    pickle.dump(res, open(HERE / 'replay_scenes.pkl', 'wb'))
