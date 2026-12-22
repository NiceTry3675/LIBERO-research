"""Depth blobs (run-time) + offline seg identity at EVERY turn-start capture of the 66 rt8d replays (not only the
replay-valid prefix). Replay-internal GT is a valid label for capability items (audit: labels are the replay's own
poses). Output: all_turns.pkl  {(task, ep): {turn: {blobs, objects, quats, models, arms}}}"""
import json, pickle, re, sys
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
ROBOTNAME = re.compile(r'(link\d*|wheel|castor|camera|base_link|footprint)', re.I)


def process(key):
    e = EPS[key]
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    out = {}
    for cap in [c for c in ep.captures() if c.kind == 'turn']:
        hm = heightmap.build(cap, BOXES, with_rgb=False)
        B = blobs(hm)
        segmap = seg_cells(cap, ep, hm)
        keep = []
        for b in B:
            ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
            share = {int(i): float(c / cnt.sum()) for i, c in zip(ids, cnt)}
            major = max(share, key=share.get)
            nm = names.get(major, '')
            keep.append(dict(cx=b['cx'], cy=b['cy'], area=b['area'], length=b['length'], width=b['width'], h95=b['h95'],
                             major=major, major_name=nm, purity=share[major],
                             robot=bool(ROBOTNAME.search(nm)) if nm else False))
        st = ep.meta['captures'][cap.idx]['state']
        out[cap.turn] = dict(blobs=keep, objects={r: o['position_cm'] for r, o in st['objects'].items()},
                             quats={r: o['quat_wxyz'] for r, o in st['objects'].items()},
                             models={r: o.get('model') for r, o in st['objects'].items()},
                             arms={a: st[a]['position_cm'] for a in ('left', 'right')},
                             grip={a: st[a].get('gripper_real') for a in ('left', 'right')},
                             sid_names={int(s): n for s, n in names.items()})
    return key, out


if __name__ == '__main__':
    keys = [k for k, e in EPS.items() if e['replay']]
    res = {}
    with Pool(8) as p:
        for k, out in p.imap_unordered(process, keys):
            res[k] = out
            print(k, len(out), flush=True)
    pickle.dump(res, open(HERE / 'all_turns.pkl', 'wb'))
