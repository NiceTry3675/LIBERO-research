"""Independent re-implementation of the rescore's POST-HOC 'carry' tracker (as its docstring describes it), scored on
sep2 / one_tb; prints the numbers to compare with the rescore's summary (0.933 / 0.961, +2.8 [-4.0, +12.5]; one_tb +4.4).

    PYTHONPATH=src:scripts python outputs/analysis/reid_tracker/verify/verify_carry.py
"""
import collections
import hashlib
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
REPLAY = ROOT/"outputs/robodawn_colab/rt8d/replay"
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"scripts")]
import clef_semantic_offline as cso   # noqa: E402

S = pickle.load(open(HERE/"scenes_v.pkl", "rb"))
items = [i for i in map(json.loads, open(ROOT/"outputs/analysis/clef_semantic/items.jsonl")) if i["probe"] == "reid"]
metas = {e: json.load(open(REPLAY/e/"meta.json")) for e in sorted({i["ep"] for i in items})}
ans = collections.defaultdict(dict)
for r in map(json.loads, open(ROOT/"outputs/analysis/clef_one_vs_many/answers_reid.jsonl")):
    if r["model"] == "clef":
        ans[r["arm"]][r["id"]] = r["probs"]


def h12(s):
    return hashlib.sha1(s.encode()).hexdigest()[:12]


def holding(g):
    grip, real = g
    return (1.0 if grip is None else grip) < 0.5 and (real or 0.0) > 0.02


def fuse(p, d):
    sc = {f"T{k + 1}": math.log(max(p.get(f"T{k + 1}", 0.0), 1e-6)) - x / 10 for k, x in enumerate(d)}
    sc["none"] = math.log(max(p.get("none", 0.0), 1e-6)) - 3.0
    b = max(sc.values())
    return next(k for k, v in sc.items() if v == b)


def tiles(p):
    t = {k: v for k, v in p.items() if k != "none"}
    s = sum(t.values())
    return {k: v / s for k, v in t.items()}


sid_of = {}
for e, turns in S.items():
    d1 = turns[1]
    for role, mdl in d1["model"].items():
        if role in ("wall", "table") or mdl is None:
            continue
        gx, gy = d1["gt"][role][:2]
        c = [(s, v) for s, v in d1["cents"].items() if v["name"] == mdl]
        if c:
            s, v = min(c, key=lambda sv: math.hypot(sv[1]["x"] - gx, sv[1]["y"] - gy))
            if math.hypot(v["x"] - gx, v["y"] - gy) <= 15:
                sid_of[(e, role)] = s


def blob_of(d, sid):
    bs = [b for b in d["blobs"] if not b["robot"] and b["major"] == sid]
    return max(bs, key=lambda b: b["area"]) if bs else None


def carry_track(e, role):
    turns = S[e]
    ev = [(c["idx"], c["kind"], c["command"].split()[0], {a: c["state"][a]["position_cm"][:2] for a in ("left", "right")})
          for c in metas[e]["captures"] if c["kind"] in ("preclose", "preopen")]
    b0 = blob_of(turns[1], sid_of[(e, role)])
    tr, carried, pre = (b0["cx"], b0["cy"]), None, {}
    ts = sorted(turns)
    for i, t in enumerate(ts[1:], 1):
        d, lo = turns[t], turns[ts[i - 1]]["idx"]
        pend = set()
        for idx, kind, arm, tips in sorted(ev):
            if not lo < idx < d["idx"]:
                continue
            if kind == "preclose" and carried is None and math.dist(tips[arm], tr) <= 8.0:
                pend.add(arm)
            elif kind == "preopen":
                pend.discard(arm)
                if carried == arm:
                    carried, tr = None, tuple(tips[arm])
        for arm in sorted(pend):
            if carried is None and holding(d["grip"][arm]):
                carried = arm
        if carried is not None:
            tr = tuple(d["tips"][carried][:2])
            pre[t] = tr
            if not holding(d["grip"][carried]):
                carried = None
            continue
        pre[t] = tr
        if any(math.dist(d["tips"][a][:2], tr) < 12 for a in ("left", "right")):
            continue
        c = [b for b in d["blobs"] if not b["robot"] and math.dist((b["cx"], b["cy"]), tr) <= 30]
        if c:
            b = min(c, key=lambda b: math.dist((b["cx"], b["cy"]), tr))
            tr = (b["cx"], b["cy"])
    return pre


TR = {(e, r): carry_track(e, r) for e, r in {(i["ep"], i["obj"]) for i in items}}
res = {}
for lay in ("sep2", "one_tb"):
    rows = []
    for it in items:
        m = metas[it["ep"]]
        idx = int(it["id"].split("|")[2][1:])
        st = next(c for c in m["captures"] if c["idx"] == idx)["state"]
        tz = st["table_z_cm"]
        cands = [k for k, o in st["objects"].items() if k not in ("wall", "table") and o["position_cm"][2] > tz - 5
                 and cso.in_view((640, 480), cso.project("top_camera", o["position_cm"], tz)[0], 30)]
        order = sorted(cands, key=lambda k: h12(f"{it['ep']}|{it['turn']}|{it['obj']}|{k}"))[:6]
        d = S[it["ep"]][it["turn"]]
        xy = []
        for k in order:
            b = blob_of(d, sid_of[(it["ep"], k)])
            xy.append((b["cx"], b["cy"]) if b else tuple(st["objects"][k]["position_cm"][:2]))
        c = TR[(it["ep"], it["obj"])][it["turn"]]
        dist = [math.dist(c, p) for p in xy]
        p = ans[lay][it["id"]]
        rows.append(dict(ep=it["ep"], only=f"T{int(np.argmin(dist)) + 1}" == it["label"],
                         fuse_tile=fuse(tiles(p), [round(x) for x in dist]) == it["label"]))
    eps = sorted({r["ep"] for r in rows})
    sa = np.array([sum(r["fuse_tile"] for r in rows if r["ep"] == e) for e in eps], float)
    sb = np.array([sum(r["only"] for r in rows if r["ep"] == e) for e in eps], float)
    n = np.array([sum(r["ep"] == e for r in rows) for e in eps], float)
    ix = np.random.default_rng(0).integers(0, len(eps), size=(10000, len(eps)))
    lo, hi = np.percentile((sa[ix].sum(1) - sb[ix].sum(1)) / n[ix].sum(1), [2.5, 97.5])
    res[lay] = dict(trk_only=round(sb.sum() / n.sum(), 4), fuse_tile=round(sa.sum() / n.sum(), 4),
                    diff=round((sa.sum() - sb.sum()) / n.sum(), 4), lo=round(float(lo), 4), hi=round(float(hi), 4))
print(json.dumps(res))
json.dump(res, open(HERE/"verify_carry.json", "w"), indent=1)
