"""Ask Clef on release-moment vantages P0-P3 (+ LIVE_P0) with three interfaces, then apply the fixed criterion.

    python release_views.py ask
    python release_views.py report
"""
import base64
import collections
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[4]
OUT = PROJECT / "outputs/analysis/clef_vantage"
CACHE = OUT / "cache_release-views.jsonl"
ANSWERS = OUT / "answers_release-views.jsonl"
IFACES = json.load(open(OUT / "interfaces.json"))["interfaces"]
DIRS = ("left", "right", "up", "down")
KEY = {"P0": "top|held", "P1": "agent|held", "P2": "wrist|held", "P2c": "wrist|held", "P3": "top+agent+wrist|held",
       "LIVE_P0": "top|held"}
WHERE = {"P0": "the picture", "P1": "the picture", "P2": "the picture", "P2c": "the picture",
         "P3": "the first (top) picture", "LIVE_P0": "the picture"}
CENTRE_STATE = ("A robot is moving shoes on a table. The picture is a close-up from a camera on the robot's wrist, "
                "looking past its gripper at the shoe its gripper holds. The toe is the closed, rounded front end of "
                "the shoe; the heel is the back end, next to the opening for the foot.")


def uri_file(name):
    return "data:image/jpeg;base64," + base64.b64encode((OUT / "img" / name).read_bytes()).decode()


def uri_centre(name):
    im = Image.open(OUT / "img" / name).convert("RGB")
    w, h = im.size
    im = im.crop((w // 4, h // 4, 3 * w // 4, 3 * h // 4)).resize((w, h), Image.BICUBIC)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def request(item, vant, iface):
    """(state, questions, images) for one item on vantage vant (P2c = P2 items, centre crop)."""
    base = IFACES[f"{KEY[vant]}|{'abstain5' if iface == 'abstain5' else 'forced4'}"]
    state = base["state"]
    if vant == "P2c":
        state = CENTRE_STATE
    if iface in ("forced4", "abstain5"):
        q = base["questions"]
    else:  # yesno
        goal = item["goal_pic"][0]
        edge = "the left edge" if goal == "left" else f"the {'top' if goal == 'up' else 'bottom' if goal == 'down' else 'right'} edge"
        q = {"toe": {"type": "noul", "instructions": f"Is the shoe's toe pointing to {edge} of {WHERE[vant]}?"}}
    imgs = [uri_centre(item["images"][0])] if vant == "P2c" else [uri_file(n) for n in item["images"]]
    return state, q, imgs


def p_not_left(item, iface, ans):
    goal = item["goal_pic"][0]
    if iface == "yesno":
        return 1.0 - float(ans["noul"] if "noul" in ans else ans.get("answer", ans.get("p_yes")))
    p = ans["probabilities"]
    return 1.0 - p[goal] - (p.get("hidden", 0.0) if iface == "abstain5" else 0.0)


def jobs():
    items = [json.loads(l) for l in open(OUT / "items.jsonl")]
    out = []
    for it in items:
        if it["vantage"] not in ("P0", "P1", "P2", "P3", "LIVE_P0"):
            continue
        vants = ["P2", "P2c"] if it["vantage"] == "P2" else [it["vantage"]]
        for v in vants:
            for f in ("forced4", "yesno", "abstain5"):
                out.append((it, v, f))
    return out


def ask():
    sys.path.insert(0, str(PROJECT / "src"))
    from branchlab.clef import Clef
    clef = Clef(cache_path=CACHE, backend="workers")

    def one(job):
        it, v, f = job
        state, q, imgs = request(it, v, f)
        r = clef.ask(state, q, images=imgs, key=f"{it['id']}|{v}|{f}")
        ans = r["answers"]["toe"]
        return dict(id=it["id"], vantage=v, interface=f, answer=ans, p_not_left=round(p_not_left(it, f, ans), 4))

    js = jobs()
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(one, js))
    with open(ANSWERS, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(len(rows), "answers")




def choose(rows):
    """Lowest threshold (veto at p >= t) with false alarms <= 5% of correct-facing events: just above the
    k-th largest correct p, k = floor(0.05 n)."""
    c = sorted((p for it, p in rows if it["label"] == "left"), reverse=True)
    k = int(np.floor(0.05 * len(c) + 1e-9))   # allowed false alarms
    if k >= len(c):
        return 0.0
    return round(c[k] + 1e-4, 4)


def evaluate(rows, t):
    c = [p for it, p in rows if it["label"] == "left"]
    w = [p for it, p in rows if it["label"] not in ("left", "none")]
    n = [p for it, p in rows if it["label"] == "none"]
    fa, ca = sum(p >= t for p in c), sum(p >= t for p in w)
    return dict(nc=len(c), nw=len(w), fa=fa, ca=ca, nn=len(n), nveto_none=sum(p >= t for p in n))


def verdict(e):
    if e["nw"] < 8 or e["nc"] < 15:
        tag = "INCONCLUSIVE"
    else:
        tag = "PASS" if e["fa"] <= 0.05 * e["nc"] and e["ca"] >= 0.5 * e["nw"] else "FAIL"
    would = "pass" if e["nc"] and e["fa"] <= 0.05 * e["nc"] and e["nw"] and e["ca"] >= 0.5 * e["nw"] else "fail"
    return f"{tag} (n_wrong={e['nw']}<8 or n_correct={e['nc']}<15; numbers alone would {would})" if tag == "INCONCLUSIVE" \
        else tag


def auc(rows):
    c = [p for it, p in rows if it["label"] == "left"]
    w = [p for it, p in rows if it["label"] not in ("left", "none")]
    if not c or not w:
        return None
    return round(np.mean([(pw > pc) + 0.5 * (pw == pc) for pw in w for pc in c]), 3)


def report():
    items = {i["id"]: i for i in map(json.loads, open(OUT / "items.jsonl"))}
    ans = [json.loads(l) for l in open(ANSWERS)]
    by = collections.defaultdict(list)
    for r in ans:
        by[(r["vantage"], r["interface"])].append((items[r["id"]], r["p_not_left"], r["answer"]))
    result = {}
    for v in ("P0", "P1", "P2", "P2c", "P3"):
        for f in ("forced4", "yesno", "abstain5"):
            rows = by[(v, f)]
            A = [(i, p) for i, p, _ in rows if i["half"] == "A"]
            B = [(i, p) for i, p, _ in rows if i["half"] == "B"]
            tA, tB = choose(A), choose(B)
            eAB, eBA = evaluate(B, tA), evaluate(A, tB)
            # acc4 on items with a shoe; truth = the bucket in the asked picture
            if f == "yesno":
                acc4 = None
            else:
                ok = [max(DIRS, key=lambda d: a["probabilities"][d]) == i["pic"][0] for i, _, a in rows
                      if i["label"] != "none"]
                acc4 = round(float(np.mean(ok)), 3)
            # toe visibility (top segmentation; P2 also wrist)
            vis = {}
            allrows = [(i, p) for i, p, _ in rows]
            for name, key in (("top", "toe_visible"),) + ((("wrist", "wrist_toe_visible"),) if v.startswith("P2") else ()):
                for flag in (True, False):
                    sub = [(i, p) for i, p in allrows if i["label"] != "none" and i.get(key) is flag]
                    e = evaluate(sub, tA)
                    mc = np.mean([p for i, p in sub if i["label"] == "left"]) if e["nc"] else float("nan")
                    mw = np.mean([p for i, p in sub if i["label"] != "left"]) if e["nw"] else float("nan")
                    vis[f"{name}_toe_{'visible' if flag else 'hidden'}"] = dict(
                        correct=e["nc"], fa_at_tA=e["fa"], mean_p_correct=round(float(mc), 3),
                        wrong=e["nw"], catch_at_tA=e["ca"], mean_p_wrong=round(float(mw), 3))
            pilot = None
            if v == "P0":
                lrows = by[("LIVE_P0", f)]
                pilot = dict(n=len(lrows), correct=sum(i["label"] == "left" for i, _, _ in lrows),
                             vetoes_at_tA=[(i["label"], round(p, 3)) for i, p, _ in lrows if p >= tA],
                             all=[(i["ep"][-3:], i["label"], round(p, 3), i["live_p_not_left"], i["live_vetoed"])
                                  for i, p, _ in lrows])
            result[f"{v}/{f}"] = dict(n=len(rows), acc4=acc4, auc_all=auc(allrows), auc_A=auc(A), auc_B=auc(B),
                                      tA=tA, testB=eAB, verdictB=verdict(eAB), tB=tB, testA=eBA,
                                      verdictA=verdict(eBA), vis=vis, pilot=pilot,
                                      per_item=[(i["half"], i["label"], i["pic"][0], i.get("toe_visible"), round(p, 3))
                                                for i, p, _ in sorted(rows, key=lambda r: (r[0]["half"], r[0]["label"]))])
    if len(sys.argv) > 2:
        json.dump(result, open(sys.argv[2], "w"), indent=1)
    for k, r in result.items():
        print(f"\n== {k} n={r['n']} acc4={r['acc4']} auc all/A/B={r['auc_all']}/{r['auc_A']}/{r['auc_B']}")
        print(f"  chosen on A t={r['tA']}: B {r['testB']} -> {r['verdictB']}")
        print(f"  chosen on B t={r['tB']}: A {r['testA']} -> {r['verdictA']}")
        for s, d in r["vis"].items():
            print(f"  {s}: {d}")
        if r["pilot"]:
            print("  pilot:", r["pilot"])


if __name__ == "__main__":
    {"ask": ask, "report": report}[sys.argv[1]]()
