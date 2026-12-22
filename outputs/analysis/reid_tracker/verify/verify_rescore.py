"""Independent recomputation of the re-ID tracker rescore (no model calls; does not import
scripts/reid_tracker_rescore.py or read its rows/track/summary for scoring; those are only compared at the end).

Inputs: items (outputs/analysis/clef_semantic/items.jsonl, probe 'reid'), Clef answers (clef_one_vs_many/answers_reid.jsonl
sep2 / one_tb; clef_semantic/answers.jsonl 'top'), replay meta (true poses for tile order, turn-1 binding and the
track_ceiling hold rule), and verify/scenes_v.pkl (build_scenes.py).

Tracker (primary, track_ceiling.py's run-time tracker): turn 1 -> the target's largest non-robot blob whose majority
seg id is the target's (same-model entity whose top-surface centre is nearest the true origin, <= 15 cm). Each later
turn capture: frozen if the target is > 3 cm above its turn-1 height, or a fingertip is < 12 cm (xy) from its true
position, or a fingertip is < 12 cm (xy) from the track; else the track jumps to the nearest non-robot blob within
30 cm; none -> kept. The prior centre for an item at turn n is the track after turn n-1 (before turn n's update).
Extra trackers here: 'static' (turn-1 blob forever: no ground truth after turn 1 at all), 'naive' (no hold rule),
'post' (primary, but the prior is the track after turn n's own update).

    PYTHONPATH=src:scripts python outputs/analysis/reid_tracker/verify/verify_rescore.py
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
import clef_semantic_offline as cso          # noqa: E402  projection / in_view of the item builder
from branchlab.rtscene import monitor         # noqa: E402  only to cross-check my own fuse

LIFT, CLEAR, RADIUS, BINDR, D = 3.0, 12.0, 30.0, 15.0, 10.0


def h12(s):
    return hashlib.sha1(s.encode()).hexdigest()[:12]


def my_fuse(p, d):
    """monitor.fuse re-written: log p_k - d_k / D for tiles, log p_none - 30 / D for none, argmax (first wins)."""
    sc = {f"T{k + 1}": math.log(max(p.get(f"T{k + 1}", 0.0), 1e-6)) - dk / D for k, dk in enumerate(d)}
    sc["none"] = math.log(max(p.get("none", 0.0), 1e-6)) - 30.0 / D
    best = max(sc.values())
    return next(k for k, v in sc.items() if v == best)


def tiles(p):
    t = {k: v for k, v in p.items() if k != "none"}
    s = sum(t.values())
    return {k: v / s for k, v in t.items()}


def amax(p):
    best = max(p.values())
    return next(k for k, v in p.items() if v == best)


# ---------------------------------------------------------------- data
items = [json.loads(l) for l in open(ROOT/"outputs/analysis/clef_semantic/items.jsonl")]
items = [i for i in items if i["probe"] == "reid"]
S = pickle.load(open(HERE/"scenes_v.pkl", "rb"))
metas = {e: json.load(open(REPLAY/e/"meta.json")) for e in sorted({i["ep"] for i in items})}

ans = collections.defaultdict(dict)
for r in map(json.loads, open(ROOT/"outputs/analysis/clef_one_vs_many/answers_reid.jsonl")):
    if r["model"] == "clef":
        assert r["id"] not in ans[r["arm"]], ("duplicate answer", r["id"], r["arm"])
        ans[r["arm"]][r["id"]] = r["probs"]
top = {}
for r in map(json.loads, open(ROOT/"outputs/analysis/clef_semantic/answers.jsonl")):
    if r["arm"] == "top" and r["model"] == "clef" and r["id"].startswith("reid|"):
        top.setdefault(r["id"], []).append(r["probs"])
ids = {i["id"] for i in items}
checks = {}
checks["answers"] = {lay: (len(set(ans[lay]) & ids), len(ids)) for lay in ("sep2", "one_tb")}
checks["top_dupes"] = sum(len(v) > 1 for v in top.values())
checks["sep2_vs_top_argmax_same"] = sum(amax(ans["sep2"][i]) == amax(top[i][-1]) for i in ids)
checks["sep2_vs_top_probs_identical"] = sum(ans["sep2"][i] == top[i][-1] for i in ids)

# tile order: the builder's own rule (clef_semantic_offline.build)
for it in items:
    m = metas[it["ep"]]
    idx = int(it["id"].split("|")[2][1:])
    cap = [c for c in m["captures"] if c["idx"] == idx]
    assert len(cap) == 1 and cap[0]["kind"] == "turn" and cap[0]["turn"] == it["turn"]
    st = cap[0]["state"]
    tz = st["table_z_cm"]
    cands = [k for k, o in st["objects"].items() if k not in ("wall", "table") and o["position_cm"][2] > tz - 5
             and cso.in_view((640, 480), cso.project("top_camera", o["position_cm"], tz)[0], 30)]
    order = sorted(cands, key=lambda k: h12(f"{it['ep']}|{it['turn']}|{it['obj']}|{k}"))[:6]
    assert [st["objects"][k]["model"] for k in order] == it["objects"], it["id"]
    assert f"T{order.index(it['obj']) + 1}" == it["label"], it["id"]
    first = m["captures"][0]
    assert first["kind"] == "turn" and first["turn"] == 1
    it["order"] = order
    it["true_xy"] = [st["objects"][k]["position_cm"][:2] for k in order]
    it["p0"] = first["state"]["objects"][it["obj"]]["position_cm"][:2]
    it["twin"] = it["objects"].count(st["objects"][it["obj"]]["model"]) > 1
    it["idx"] = idx

# ---------------------------------------------------------------- binding (turn 1 only)
sid_of = {}
for e, turns in S.items():
    d1 = turns[1]
    used = {}
    for role, mdl in d1["model"].items():
        if role in ("wall", "table") or mdl is None:
            continue
        gx, gy = d1["gt"][role][:2]
        c = [(s, v) for s, v in d1["cents"].items() if v["name"] == mdl]
        if not c:
            continue
        s, v = min(c, key=lambda sv: math.hypot(sv[1]["x"] - gx, sv[1]["y"] - gy))
        if math.hypot(v["x"] - gx, v["y"] - gy) <= BINDR:
            sid_of[(e, role)] = s
            used.setdefault(s, []).append(role)
    dup = {s: r for s, r in used.items() if len(r) > 1}
    if dup:
        checks.setdefault("duplicate_sid_binding", {})[e] = dup
need = {(i["ep"], k) for i in items for k in i["order"]}
checks["unbound_tile_objects"] = sorted(map(list, need - set(sid_of)))


def blob_of(d, sid):
    bs = [b for b in d["blobs"] if not b["robot"] and b["major"] == sid]
    return max(bs, key=lambda b: b["area"]) if bs else None


# ---------------------------------------------------------------- trackers
def track(e, role, mode):
    turns = S[e]
    ts = sorted(turns)
    assert ts == list(range(1, len(ts) + 1)), (e, ts[:5])
    sid = sid_of[(e, role)]
    b0 = blob_of(turns[1], sid)
    assert b0 is not None, (e, role)
    tr = (b0["cx"], b0["cy"])
    z0 = turns[1]["gt"][role][2]
    pre, post, status = {1: tr}, {1: tr}, {1: "bind"}
    for t in ts[1:]:
        d = turns[t]
        pre[t] = tr
        if mode == "static":
            post[t], status[t] = tr, "static"
            continue
        tips = [d["tips"][a][:2] for a in ("left", "right")]
        g = d["gt"][role]
        held = (g[2] - z0) > LIFT or any(math.dist(a, g[:2]) < CLEAR for a in tips)
        near = any(math.dist(a, tr) < CLEAR for a in tips)
        if mode != "naive" and (held or near):
            st = "held" if held else "near"
        elif mode == "tc_exact" and blob_of(d, sid) is None:
            st = "missing"
        else:
            nonrobot = (lambda b: b["robot_gap"] >= 0.5 and b["area"] >= 6.0) if mode == "gap_robot" else (lambda b: not b["robot"])
            c = [b for b in d["blobs"] if nonrobot(b) and math.dist((b["cx"], b["cy"]), tr) <= RADIUS]
            if c:
                b = min(c, key=lambda b: math.dist((b["cx"], b["cy"]), tr))
                tr = (b["cx"], b["cy"])
                st = "moved" if b["major"] == sid else "moved_wrong"
            else:
                st = "nothing"
        post[t], status[t] = tr, st
    return pre, post, status


TRK = {}
for mode in ("primary", "static", "naive", "gap_robot", "tc_exact"):
    for e, role in sorted({(i["ep"], i["obj"]) for i in items}):
        TRK[(mode, e, role)] = track(e, role, mode)


# ---------------------------------------------------------------- score
def score(mode, lay, rnd=True, prior_point="pre"):
    rows = []
    for it in items:
        e, n = it["ep"], it["turn"]
        d = S[e][n]
        assert d["idx"] == it["idx"]
        pre, post, status = TRK[("primary" if mode == "post" else mode, e, it["obj"])]
        c = (post if mode == "post" else pre)[n]
        txy, flags, off = [], [], []
        for k, gxy in zip(it["order"], it["true_xy"]):
            b = blob_of(d, sid_of[(e, k)])
            if b is None:
                txy.append(tuple(gxy)); flags.append(False); off.append(None)
            else:
                txy.append((b["cx"], b["cy"])); flags.append(True); off.append(math.dist((b["cx"], b["cy"]), gxy))
        r = lambda x: round(x) if rnd else x
        dt = [math.dist(c, xy) for xy in txy]
        dg = [math.dist(it["p0"], xy) for xy in it["true_xy"]]
        p = ans[lay][it["id"]]
        pick = dict(trk_only=f"T{int(np.argmin(dt)) + 1}",
                    trk_fuse=my_fuse(p, [r(x) for x in dt]), trk_fuse_tile=my_fuse(tiles(p), [r(x) for x in dt]),
                    gt_only=f"T{int(np.argmin(dg)) + 1}",
                    gt_fuse=my_fuse(p, [r(x) for x in dg]), gt_fuse_tile=my_fuse(tiles(p), [r(x) for x in dg]),
                    clef=amax(p), clef_tile=amax(tiles(p)))
        if rnd:   # cross-check my fuse against the monitor's
            assert pick["trk_fuse"] == monitor.fuse(p, [r(x) for x in dt])[0]
            assert pick["gt_fuse_tile"] == monitor.fuse(tiles(p), [r(x) for x in dg])[0]
        ok = {m: v == it["label"] for m, v in pick.items()}
        rows.append(dict(id=it["id"], ep=e, obj=it["obj"], task=it["task"], turn=n, moved=it["moved"], twin=it["twin"],
                         status=status[n], flags=flags, off=off, ok=ok, pick=pick, label=it["label"],
                         trk_err=math.dist(c, S[e][n]["gt"][it["obj"]][:2])))
    return rows


def acc(rows, m):
    return float(np.mean([r["ok"][m] for r in rows]))


def boot(rows, a, b, seed=0, B=10000, gen="integers"):
    eps = sorted({r["ep"] for r in rows})
    sa = np.array([sum(r["ok"][a] for r in rows if r["ep"] == e) for e in eps], float)
    sb = np.array([sum(r["ok"][b] for r in rows if r["ep"] == e) for e in eps], float)
    n = np.array([sum(r["ep"] == e for r in rows) for e in eps], float)
    rng = np.random.default_rng(seed)
    if gen == "integers":
        ix = rng.integers(0, len(eps), size=(B, len(eps)))
    else:
        ix = np.stack([rng.choice(len(eps), len(eps), replace=True) for _ in range(B)])
    bd = (sa[ix].sum(1) - sb[ix].sum(1)) / n[ix].sum(1)
    lo, hi = np.percentile(bd, [2.5, 97.5])
    return (sa.sum() - sb.sum()) / n.sum(), float(lo), float(hi)


def reading(dlh):
    d, lo, hi = dlh
    if d >= 0.03 and lo > 0:
        return "Clef adds"
    if d <= -0.03 and hi < 0:
        return "Clef hurts"
    return "no detectable difference"


METHODS = ("trk_only", "trk_fuse", "trk_fuse_tile", "gt_only", "gt_fuse", "gt_fuse_tile", "clef", "clef_tile")
OUT = {"checks": checks}
R = {(mode, lay): score(mode, lay) for mode in ("primary", "static", "naive", "post", "gap_robot", "tc_exact") for lay in ("sep2", "one_tb")}
OUT["acc"] = {f"{mode}/{lay}": {m: round(acc(rows, m), 4) for m in METHODS} for (mode, lay), rows in R.items()}
OUT["acc_unrounded_primary"] = {lay: {m: round(acc(score("primary", lay, rnd=False), m), 4) for m in METHODS}
                                for lay in ("sep2", "one_tb")}
P = R[("primary", "sep2")]
prim = boot(P, "trk_fuse_tile", "trk_only")
OUT["primary"] = dict(diff=prim, reading=reading(prim),
                      alt_seed=boot(P, "trk_fuse_tile", "trk_only", seed=12345, gen="choice"),
                      discordant=(sum(r["ok"]["trk_fuse_tile"] and not r["ok"]["trk_only"] for r in P),
                                  sum(r["ok"]["trk_only"] and not r["ok"]["trk_fuse_tile"] for r in P)))
b_, c_ = OUT["primary"]["discordant"]
OUT["primary"]["mcnemar_p"] = min(1.0, 2 * sum(math.comb(b_ + c_, i) for i in range(min(b_, c_) + 1)) / 2 ** (b_ + c_))
sec = {}
for (mode, lay), rows in R.items():
    for a, b in (("trk_fuse_tile", "trk_only"), ("trk_fuse", "trk_only"), ("trk_fuse_tile", "gt_fuse_tile"),
                 ("trk_only", "gt_only"), ("gt_fuse", "gt_only"), ("gt_fuse_tile", "gt_only")):
        x = boot(rows, a, b)
        sec[f"{mode}/{lay}: {a} - {b}"] = [round(v, 4) for v in x] + [reading(x)]
OUT["contrasts"] = sec
strata = {"moved": lambda r: r["moved"], "not moved": lambda r: not r["moved"], "twin": lambda r: r["twin"],
          "no twin": lambda r: not r["twin"], "all tiles on own blob": lambda r: all(r["flags"]),
          "tracker frozen": lambda r: r["status"] in ("held", "near")}
OUT["strata_primary"] = {}
for lay in ("sep2", "one_tb"):
    for s, f in strata.items():
        sub = [r for r in R[("primary", lay)] if f(r)]
        OUT["strata_primary"][f"{lay}/{s}"] = dict(n=len(sub), eps=len({r["ep"] for r in sub}),
                                                   trk_only=round(acc(sub, "trk_only"), 4),
                                                   trk_fuse_tile=round(acc(sub, "trk_fuse_tile"), 4),
                                                   diff=[round(v, 4) for v in boot(sub, "trk_fuse_tile", "trk_only")])
# tracker diagnostics
wrong = [r for r in P if not r["ok"]["trk_only"]]
OUT["tracker"] = dict(
    wrong=len(wrong), wrong_by_target=dict(collections.Counter(f"{r['ep'].split('/', 1)[1]}|{r['obj']}" for r in wrong)),
    wrong_status=dict(collections.Counter(r["status"] for r in wrong)),
    wrong_also_gt_only=sum(not r["ok"]["gt_only"] for r in wrong),
    trk_vs_gt_only_disagree=sum(r["ok"]["trk_only"] != r["ok"]["gt_only"] for r in P),
    status_at_items=dict(collections.Counter(r["status"] for r in P)),
    status_all_turns=dict(collections.Counter(s for (m, e, ro), (_, _, st) in TRK.items() if m == "primary"
                                              for t, s in st.items() if t != 1)),
    fallback_tiles=sum(not f for r in P for f in r["flags"]), items_with_fallback=sum(not all(r["flags"]) for r in P),
    target_tile_fallback=sum(not r["flags"][int(r["label"][1:]) - 1] for r in P),
    blob_to_true_offset_cm=dict(zip(("p50", "p90", "p99", "max"),
                                    np.percentile([o for r in P for o in r["off"] if o is not None],
                                                  [50, 90, 99, 100]).round(2).tolist())),
    tiles_blob_offset_gt10=[(r["id"], i + 1, round(o, 1)) for r in P for i, o in enumerate(r["off"])
                            if o is not None and o > 10])
# Clef's effect: where fusion fixes / breaks the tracker
fix = [r for r in P if r["ok"]["trk_fuse_tile"] and not r["ok"]["trk_only"]]
brk = [r for r in P if r["ok"]["trk_only"] and not r["ok"]["trk_fuse_tile"]]
OUT["fix_targets"] = dict(collections.Counter(f"{r['ep'].split('/', 1)[1]}|{r['obj']}" for r in fix))
OUT["break_twin"] = (sum(r["twin"] for r in brk), len(brk))
per_ep = collections.Counter()
for e in {r["ep"] for r in P}:
    d = sum(r["ok"]["trk_fuse_tile"] - r["ok"]["trk_only"] for r in P if r["ep"] == e)
    per_ep["better" if d > 0 else "worse" if d < 0 else "same"] += 1
OUT["episodes_better_worse_same"] = dict(per_ep)

# compare with the rescore's own outputs (read only now, after everything above is fixed)
RS = ROOT/"outputs/analysis/reid_tracker"
theirs = [json.loads(l) for l in open(RS/"rows.jsonl")]
mism = collections.Counter()
for lay in ("sep2", "one_tb"):
    tmap = {r["id"]: r for r in theirs if r["variant"] == "primary" and r["layout"] == lay}
    for r in R[("primary", lay)]:
        t = tmap[r["id"]]
        for m in METHODS:
            mism[(lay, m)] += r["ok"][m] != t["ok"][m]
        mism[(lay, "tile_flags")] += r["flags"] != [f == "blob" for f in t["tile_flags"]]
        mism[(lay, "status")] += r["status"] != t["trk_status"] and not (r["status"] == "moved_wrong" and t["trk_status"] == "moved")
OUT["per_item_mismatch_vs_rescore"] = {f"{k[0]}/{k[1]}": v for k, v in mism.items()}
Sr = pickle.load(open(RS/"scenes.pkl", "rb"))
same = n = 0
for e, turns in S.items():
    for t, d in turns.items():
        n += 1
        a = sorted((round(b["cx"], 4), round(b["cy"], 4), b["major"], b["robot"]) for b in d["blobs"])
        b = sorted((round(x["cx"], 4), round(x["cy"], 4), x["major"], x["robot"]) for x in Sr[e][t]["blobs"])
        same += a == b
OUT["blobs_same_as_rescore_cache"] = f"{same}/{n}"
G = pickle.load(open(ROOT/"outputs/analysis/next_exp_2026-10-12/next_exp/g1_candidates/replay_scenes_all.pkl", "rb"))
same = n = 0
for e, turns in S.items():
    key = (e.split("/")[1], int(e.split("_")[-1]))
    for t, d in turns.items():
        g = G.get(key, {}).get(t)
        if g is None:
            continue
        n += 1
        a = sorted((round(b["cx"], 3), round(b["cy"], 3), b["major"], b["robot"]) for b in d["blobs"])
        b = sorted((round(x["cx"], 3), round(x["cy"], 3), x["major"], x["robot"]) for x in g["blobs"])
        same += a == b
OUT["blobs_same_as_g1"] = f"{same}/{n}"

json.dump(OUT, open(HERE/"verify_summary.json", "w"), indent=1, default=str)
for k, v in OUT.items():
    print(k, json.dumps(v, default=str)[:1500])

# ---------------------------------------------------------------- extra checks
X = {}
# (a) static vs primary: identical picks item by item?
for lay in ("sep2", "one_tb"):
    a = {r["id"]: r["pick"] for r in R[("primary", lay)]}
    for other in ("static", "post", "gap_robot", "tc_exact"):
        b = {r["id"]: r["pick"] for r in R[(other, lay)]}
        X[f"{other}_vs_primary_pick_diff/{lay}"] = {m: sum(a[i][m] != b[i][m] for i in a) for m in METHODS}
# how far the primary prior centre is from the static one at item turns
dd = []
for it in items:
    p1 = TRK[("primary", it["ep"], it["obj"])][0][it["turn"]]
    p2 = TRK[("static", it["ep"], it["obj"])][0][it["turn"]]
    dd.append(math.dist(p1, p2))
X["primary_minus_static_centre_cm"] = dict(zip(("p50", "p90", "max", "n_gt1cm"),
                                               [*np.percentile(dd, [50, 90, 100]).round(2).tolist(), int(sum(x > 1 for x in dd))]))
# (b) why frozen: reasons at item turns and all turns (primary)
def reasons(e, role):
    turns = S[e]
    pre = TRK[("primary", e, role)][0]
    z0 = turns[1]["gt"][role][2]
    out = {}
    for t in sorted(turns)[1:]:
        d = turns[t]
        tips = [d["tips"][a][:2] for a in ("left", "right")]
        g = d["gt"][role]
        out[t] = ("lift" if (g[2] - z0) > LIFT else "") + ("+tipGT" if any(math.dist(a, g[:2]) < CLEAR for a in tips) else "") \
            + ("+tipTrack" if any(math.dist(a, pre[t]) < CLEAR for a in tips) else "")
    return out
RS_ = {(e, r): reasons(e, r) for e, r in {(i["ep"], i["obj"]) for i in items}}
X["frozen_reason_at_items"] = dict(collections.Counter(it["task"] + ": " + (RS_[(it["ep"], it["obj"])][it["turn"]] or "clear") for it in items))
# lift size for the lift-frozen bottles
lifts = collections.defaultdict(list)
for it in items:
    z0 = S[it["ep"]][1]["gt"][it["obj"]][2]
    lifts[it["task"]].append(S[it["ep"]][it["turn"]]["gt"][it["obj"]][2] - z0)
X["lift_cm_at_items"] = {k: np.percentile(v, [10, 50, 90]).round(1).tolist() for k, v in lifts.items()}
# (c) tiles whose blob is far from the object's true origin: model, purity, functional-point midpoint distance
far = []
for r, it in zip(R[("primary", "sep2")], items):
    st = next(c for c in metas[it["ep"]]["captures"] if c["idx"] == it["idx"])["state"]["objects"]
    for k, o in zip(it["order"], r["off"]):
        if o is not None and o > 8:
            b = blob_of(S[it["ep"]][it["turn"]], sid_of[(it["ep"], k)])
            fp = st[k].get("functional_points_cm") or []
            mid = None
            if fp:
                mid = [(st[k]["position_cm"][0] + fp[0][0]) / 2, (st[k]["position_cm"][1] + fp[0][1]) / 2]
            far.append((st[k]["model"], round(o, 1), round(b["purity"], 2),
                        None if mid is None else round(math.dist(mid, (b["cx"], b["cy"])), 1)))
X["tiles_blob_far_from_origin_gt8cm"] = dict(n=len(far), by_model=dict(collections.Counter(f[0] for f in far)),
                                             purity_min=min(f[2] for f in far),
                                             dist_to_body_midpoint_p50_max=np.percentile([f[3] for f in far if f[3] is not None], [50, 100]).round(1).tolist())
# two tiles of one item cannot share a blob unless two roles share a seg id
X["duplicate_sid_binding"] = checks.get("duplicate_sid_binding", {})
# (d) the 19 broken items: fused pick same model as target?
brk_rows = [(r, it) for r, it in zip(P, items) if r["ok"]["trk_only"] and not r["ok"]["trk_fuse_tile"]]
X["broken_pick_same_model"] = sum(it["objects"][int(r["pick"]["trk_fuse_tile"][1:]) - 1] ==
                                  it["objects"][int(it["label"][1:]) - 1] for r, it in brk_rows)
X["broken_tasks"] = dict(collections.Counter(it["task"] for r, it in brk_rows))
# (e) frozen counts over all turns
X["frozen_all_turns"] = sum(s in ("held", "near") for (m, e, ro), (_, _, st) in TRK.items() if m == "primary"
                            for t, s in st.items() if t != 1)
X["updates_all_turns"] = sum(s.startswith("moved") for (m, e, ro), (_, _, st) in TRK.items() if m == "primary"
                             for t, s in st.items() if t != 1)
X["turns_all"] = sum(len(st) - 1 for (m, e, ro), (_, _, st) in TRK.items() if m == "primary")
OUT["extra"] = X
json.dump(OUT, open(HERE/"verify_summary.json", "w"), indent=1, default=str)
print("extra", json.dumps(X, default=str))
