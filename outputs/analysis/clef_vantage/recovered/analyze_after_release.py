import json
import math
from collections import defaultdict

ANS = str(__import__('pathlib').Path(__file__).resolve().parents[4])+"/outputs/analysis/clef_vantage/answers_after-release.jsonl"
rows = [json.loads(l) for l in open(ANS)]
by = defaultdict(list)
for r in rows:
    by[(r["vantage"], r["interface"])].append(r)


def choose(rs):
    """Lowest threshold t (veto iff p >= t) with false alarms <= 5% of correct-facing events."""
    corr = sorted(r["p_not_left"] for r in rs if r["label"] == "left")
    n = len(corr)
    allowed = math.floor(0.05 * n)        # FA count allowed
    # vetoes among correct = #corr >= t; need <= allowed -> t just above corr[n-allowed-1]
    if n == 0:
        return 0.0
    k = n - allowed - 1
    if k < 0:
        return 0.0
    return math.nextafter(corr[k], math.inf)


def ev(rs, t):
    w = [r for r in rs if r["label"] not in ("left", "none")]
    c = [r for r in rs if r["label"] == "left"]
    nn = [r for r in rs if r["label"] == "none"]
    catch = sum(r["p_not_left"] >= t for r in w)
    fa = sum(r["p_not_left"] >= t for r in c)
    nv = sum(r["p_not_left"] >= t for r in nn)
    return catch, len(w), fa, len(c), nv, len(nn)


def verdict(catch, nw, fa, nc):
    if nw < 8 or nc < 15:
        return "INCONCLUSIVE"
    return "PASS" if fa <= 0.05 * nc and catch >= 0.5 * nw else "FAIL"


out = {}
for (v, i), rs in sorted(by.items()):
    halves = {h: [r for r in rs if r["half"] == h] for h in ("A", "B", "pilot")}
    res = {"interface": f"{v}/{i}", "n": len(rs)}
    four = [r for r in rs if r["pred4"] is not None and r["label"] != "none"]
    res["acc4"] = round(sum(r["pred4"] == r["pic"] for r in four) / len(four), 3) if four else -1
    if v.startswith("LIVE"):
        res["pilot_rows"] = [(r["label"], r["p_not_left"], r["pred4"], r["live_vetoed"]) for r in rs]
        out[(v, i)] = res
        continue
    tA = choose(halves["A"])
    cB = ev(halves["B"], tA)
    tB = choose(halves["B"])
    cA = ev(halves["A"], tB)
    res["tA"], res["evB"], res["vB"] = tA, cB, verdict(*cB[:4])
    res["tB"], res["evA"], res["vA"] = tB, cA, verdict(*cA[:4])
    # visibility split (A+B) at tA, and mean p_not_left
    vis = {}
    for name, f in (("toe-visible", True), ("toe-hidden", False)):
        sub = [r for r in rs if r["toe_visible"] is f]
        e = ev(sub, tA)
        f4 = [r for r in sub if r["pred4"] is not None]
        acc = sum(r["pred4"] == r["pic"] for r in f4) / len(f4) if f4 else None
        cm = [r["p_not_left"] for r in sub if r["label"] == "left"]
        wm = [r["p_not_left"] for r in sub if r["label"] not in ("left", "none")]
        vis[name] = dict(catch=f"{e[0]}/{e[1]}", fa=f"{e[2]}/{e[3]}",
                         acc4=None if acc is None else round(acc, 2),
                         mean_p_correct=round(sum(cm)/len(cm), 2) if cm else None,
                         mean_p_wrong=round(sum(wm)/len(wm), 2) if wm else None)
    res["vis"] = vis
    res["sorted"] = sorted(((round(r["p_not_left"], 3), r["label"], r["half"], r["toe_visible"]) for r in rs),
                           reverse=True)
    out[(v, i)] = res

for k, r in out.items():
    print(json.dumps(r, default=str))
