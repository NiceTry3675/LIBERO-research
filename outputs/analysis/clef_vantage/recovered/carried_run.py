#!/usr/bin/env python3
"""Carried vantage (L1 replay + T_L1 dev/pilot): ask Clef, two image sets x three interfaces.

  views   top        the top crop alone
          top+agent  top crop then agent crop (question about the first, top, picture)
  iface   forced4    release_gate 4-way toe choice (interfaces.json "<views>|held|forced4"), P(not left) = 1 - P(left)
          noul       "Is the shoe's toe pointing to the left edge of the picture?" yes/no, P(not left) = 1 - P(yes)
          abstain5   forced4 + "hidden" (interfaces.json), P(not left) = 1 - P(left) - P(hidden)
                     (reason: the pilot failure was a hidden toe read from the visible heel; 'hidden' = no veto)
Items asked: keep_event or keep_hold_last items of L1 / T_L1.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from branchlab.clef import Clef, image_uri

OUT = (Path(__file__).resolve().parents[4]/"outputs/analysis/clef_vantage")
IFACES = json.loads((OUT/"interfaces.json").read_text())["interfaces"]
VIEWS = {"top": ["top"], "top+agent": ["top", "agent"]}


def request(item, views, iface):
    key = "+".join(views) + "|held|" + ("abstain5" if iface == "abstain5" else "forced4")
    spec = IFACES[key]
    state = spec["state"]
    if iface == "noul":
        where = "picture" if len(views) == 1 else "first (top) picture"
        q = {"toe": {"type": "noul", "instructions": f"Is the shoe's toe pointing to the left edge of the {where}?"}}
    else:
        q = spec["questions"]
    images = [image_uri(OUT/"img"/item["images"][n]) for n in range(len(views))]
    return state, q, images


def score(ans, iface, goal):
    a = ans["toe"]
    if iface == "noul":
        return 1.0 - float(a["noul"]), None
    p = {k: float(v) for k, v in a["probabilities"].items()}
    pn = 1.0 - p.get(goal, 0.0) - (p.get("hidden", 0.0) if iface == "abstain5" else 0.0)
    return pn, p


def main(ifaces):
    items = [json.loads(l) for l in open(OUT/"items.jsonl")]
    items = [i for i in items if i["vantage"] in ("L1", "T_L1") and (i["keep_event"] or i["keep_hold_last"])]
    clef = Clef(cache_path=OUT/"cache_carried.jsonl", backend="workers")
    jobs = [(i, v, f) for f in ifaces for v in VIEWS for i in items]

    def one(job):
        item, v, f = job
        state, q, images = request(item, VIEWS[v], f)
        try:
            r = clef.ask(state, q, images=images, key=f"{item['id']}|{v}|{f}")
        except Exception as e:  # noqa: BLE001
            return dict(id=item["id"], view=v, iface=f, error=str(e)[:300])
        pn, probs = score(r["answers"], f, item["goal_pic"][0])
        return dict(id=item["id"], view=v, iface=f, p_not_left=round(pn, 4), probs=probs,
                    raw=r["answers"]["toe"])

    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(one, jobs))
    old = {}
    p = OUT/"answers_carried.jsonl"
    if p.exists():
        for l in open(p):
            r = json.loads(l)
            old[(r["id"], r["view"], r["iface"])] = r
    for r in rows:
        if "error" not in r or (r["id"], r["view"], r["iface"]) not in old:
            old[(r["id"], r["view"], r["iface"])] = r
    p.write_text("".join(json.dumps(r) + "\n" for r in old.values()))
    print(len(rows), "rows;", sum("error" in r for r in rows), "errors")


if __name__ == "__main__":
    main(sys.argv[1:] or ["forced4", "noul", "abstain5"])
