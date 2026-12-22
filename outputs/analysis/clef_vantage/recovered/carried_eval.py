#!/usr/bin/env python3
"""Fixed criterion on the carried answers. Threshold on half X: lowest t with (#correct-facing events with
p >= t) <= 5% of correct-facing events in X (t = the (m+1)-th largest correct-facing score + 1e-4, m = floor(.05 n));
evaluated on the other half. 'none' events (no shoe in the gripper) are outside the criterion, reported apart."""
import collections
import json
import math
import sys
from pathlib import Path

OUT = (Path(__file__).resolve().parents[4]/"outputs/analysis/clef_vantage")
DIRS = ("left", "right", "up", "down")

items = {i["id"]: i for i in map(json.loads, open(OUT/"items.jsonl")) if i["vantage"] in ("L1", "T_L1")}
ans = {(r["id"], r["view"], r["iface"]): r for r in map(json.loads, open(OUT/"answers_carried.jsonl"))}


def pick(view, iface, source=None, halves=("A", "B"), unit="keep_event"):
    rows = []
    for i in items.values():
        if not i[unit] or i["half"] not in halves or (source and i["source"] != source):
            continue
        r = ans.get((i["id"], view, iface))
        if r is None or "error" in r:
            continue
        rows.append((i, r))
    return rows


def wrong(i):
    return i["label"] not in ("left", "none")


def choose(rows):
    c = sorted((r["p_not_left"] for i, r in rows if i["label"] == "left"), reverse=True)
    if not c:
        return None
    m = math.floor(0.05 * len(c))
    return round(c[m] + 1e-4, 4) if m < len(c) else 0.0


def apply(rows, t):
    c = [r["p_not_left"] for i, r in rows if i["label"] == "left"]
    w = [r["p_not_left"] for i, r in rows if wrong(i)]
    n = [r["p_not_left"] for i, r in rows if i["label"] == "none"]
    fa, ca = sum(p >= t for p in c), sum(p >= t for p in w)
    return dict(nc=len(c), nw=len(w), fa=fa, ca=ca, none_veto=sum(p >= t for p in n), nn=len(n))


def verdict(e):
    if e["nw"] < 8 or e["nc"] < 15:
        return "INCONCLUSIVE"
    return "PASS" if e["fa"] <= 0.05 * e["nc"] and e["ca"] >= 0.5 * e["nw"] else "FAIL"


def frac(a, b):
    return f"{a}/{b}" + (f" ({100 * a / b:.0f}%)" if b else "")


def acc4(rows):
    ok = n = 0
    for i, r in rows:
        if i["label"] == "none" or not r.get("probs"):
            continue
        p = r["probs"]
        n += 1
        ok += max(DIRS, key=lambda d: p.get(d, 0)) == i["label"]
    return (ok / n if n else -1.0), n


def auc(rows):
    c = [r["p_not_left"] for i, r in rows if i["label"] == "left"]
    w = [r["p_not_left"] for i, r in rows if wrong(i)]
    if not c or not w:
        return None
    return sum((x > y) + 0.5 * (x == y) for x in w for y in c) / (len(c) * len(w))


def arm(view, iface, source=None, label=None):
    A, B = pick(view, iface, source, ("A",)), pick(view, iface, source, ("B",))
    tA, tB = choose(A), choose(B)
    eB, eA = apply(B, tA), apply(A, tB)
    allr = A + B
    a4, n4 = acc4(allr)
    # toe visibility (replay items only; A+B pooled, at the chosen-on-A threshold)
    vis = []
    for tag, flag in (("toe-visible", True), ("toe-hidden", False)):
        rr = [(i, r) for i, r in allr if i.get("toe_visible") is flag]
        if not rr:
            continue
        e = apply(rr, tA)
        a, n = acc4(rr)
        vis.append(f"{tag}: catch {frac(e['ca'], e['nw'])}, false {frac(e['fa'], e['nc'])}"
                   + (f", acc4 {a:.2f} (n={n})" if a >= 0 else "")
                   + (f", AUC {auc(rr):.2f}" if auc(rr) is not None else ""))
    vis_s = ("replay L1 items only, halves A+B pooled, at chosen-on-A t=%s: " % tA + "; ".join(vis)) if vis \
        else "no segmentation for these items (dev traces)"
    # pilot
    P = pick(view, iface, None, ("pilot",))
    ep = apply(P, tA)
    pa, pn = acc4(P)
    pilot = (f"pilot T_L1 events (keep_event) at chosen-on-A t={tA}: false alarms {frac(ep['fa'], ep['nc'])}, "
             f"catches {frac(ep['ca'], ep['nw'])}" + (f", acc4 {pa:.2f} (n={pn})" if pa >= 0 else "")
             + (f", AUC {auc(P):.2f}" if auc(P) is not None else "")) if P else "no pilot items"
    noneA = apply(A + B, tA)
    out = dict(interface=label or f"L1-{view}/{iface}", n=len(allr), acc4=round(a4, 3),
               chosen_on_A=dict(threshold=tA, B_catch=frac(eB["ca"], eB["nw"]), B_false=frac(eB["fa"], eB["nc"]),
                                verdict=verdict(eB)),
               chosen_on_B=dict(threshold=tB, A_catch=frac(eA["ca"], eA["nw"]), A_false=frac(eA["fa"], eA["nc"]),
                                verdict=verdict(eA)),
               by_toe_visibility=vis_s, pilot_check=pilot)
    extra = dict(aucA=auc(A), aucB=auc(B), none=f"{noneA['none_veto']}/{noneA['nn']}")
    return out, extra


if __name__ == "__main__":
    res = []
    for source, tag in ((None, ""), ("replay", "[replay]"), ("dev", "[dev]")):
        for view in ("top", "top+agent"):
            for iface in ("forced4", "noul", "abstain5"):
                o, x = arm(view, iface, source, f"L1-{view}{tag}/{iface}")
                res.append(o)
                print(json.dumps(o))
                print("   ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()})
    json.dump(res, open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"), indent=1)
