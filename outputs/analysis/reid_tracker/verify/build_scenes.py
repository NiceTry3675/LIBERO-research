"""Independent rebuild of the depth blobs for the re-ID verification (does not import scripts/reid_tracker_rescore.py).

Per rt8d replay episode used by the 389 re-ID items, every turn-start capture: run-time depth blobs
(g1_candidates/scene.blobs on rtscene.heightmap), each blob's majority segmentation id over its cells (offline label
only), the entities' top-surface centres (scene.object_centres, offline), true poses, fingertips, grippers.

    PYTHONPATH=src:scripts python outputs/analysis/reid_tracker/verify/build_scenes.py
Writes outputs/analysis/reid_tracker/verify/scenes_v.pkl
"""
import json
import pickle
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
G1 = ROOT/"outputs/analysis/next_exp_2026-10-12/next_exp/g1_candidates"
REPLAY = ROOT/"outputs/robodawn_colab/rt8d/replay"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT/"src"), str(G1)]
ROBOT_RE = re.compile(r"(link\d*|wheel|castor|camera|base_link|footprint)", re.I)


def one(ep_key: str):
    import scene
    from branchlab.rtscene import capture, heightmap
    ep = capture.Episode(REPLAY/ep_key)
    names = {int(k): v for k, v in ep.meta["entity_names"].items()}
    res = {}
    for cap in ep.captures():
        if cap.kind != "turn":
            continue
        hm = heightmap.build(cap, scene.BOXES, with_rgb=False)
        segmap = scene.seg_cells(cap, ep, hm)
        bl = []
        for b in scene.blobs(hm):
            ids, cnt = np.unique(segmap[b["iy"], b["ix"]], return_counts=True)
            j = int(np.argmax(cnt))
            nm = names.get(int(ids[j]), "")
            bl.append(dict(cx=b["cx"], cy=b["cy"], area=b["area"], robot_gap=b["robot_gap"], major=int(ids[j]),
                           name=nm, purity=float(cnt[j] / cnt.sum()), robot=bool(nm) and bool(ROBOT_RE.search(nm))))
        st = ep.meta["captures"][cap.idx]["state"]
        assert cap.turn not in res
        res[cap.turn] = dict(idx=cap.idx, blobs=bl, cents=scene.object_centres(cap, ep, names),
                             gt={r: o["position_cm"] for r, o in st["objects"].items()},
                             model={r: o.get("model") for r, o in st["objects"].items()},
                             tips={a: st[a]["position_cm"] for a in ("left", "right")},
                             grip={a: (st[a].get("gripper"), st[a].get("gripper_real")) for a in ("left", "right")},
                             tz=st["table_z_cm"])
    return ep_key, res


if __name__ == "__main__":
    eps = sorted({json.loads(l)["ep"] for l in open(ROOT/"outputs/analysis/clef_semantic/items.jsonl")
                  if json.loads(l)["probe"] == "reid"})
    with Pool(8) as p:
        out = dict(p.map(one, eps))
    pickle.dump(out, open(HERE/"scenes_v.pkl", "wb"))
    print(len(out), "episodes", sum(len(v) for v in out.values()), "turn captures")
