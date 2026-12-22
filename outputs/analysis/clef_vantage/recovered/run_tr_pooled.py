"""Pre-registered confirmatory run: frozen after-release interfaces (run_after_release.py) on the dev-trace
T_R1 (top crop) and T_R3 (top+agent) items. Pooled with R1/R3 replay by episode-hash halves. All arms reported."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from run_after_release import state, questions, TOE_OPTIONS, OUT
from branchlab.clef import Clef, image_uri
CACHE = OUT/"cache_after-release-dev.jsonl"; ANS = OUT/"answers_after-release-dev.jsonl"
items = [json.loads(l) for l in open(OUT/"items.jsonl")]
mine = [it for it in items if it["vantage"] in ("T_R1", "T_R3")]
clef = Clef(backend="workers", cache_path=CACHE)
def run(job):
    it, iface = job
    views = tuple(it["views"])
    res = clef.ask(state(views), questions(views, iface), [image_uri(OUT/"img"/f) for f in it["images"]],
                   key=f"after-release|{iface}|{it['id']}")
    a = res["answers"]["toe"]; goal = it["goal_pic"][0]
    if iface == "noul":
        probs = {"yes": float(a["noul"])}; p = 1 - probs["yes"]; pred = None
    else:
        probs = {k: float(v) for k, v in a["probabilities"].items()}
        p = 1 - probs[goal] - (probs.get("hidden", 0.0) if iface == "abstain5" else 0.0)
        pred = max(TOE_OPTIONS, key=lambda k: probs.get(k, 0.0))
    return dict(id=it["id"], vantage=it["vantage"], interface=iface, half=it["half"], ep=it["ep"], event=it["event"],
                label=it["label"], source=it["source"], p_not_left=round(p, 4),
                probs={k: round(v, 4) for k, v in probs.items()}, pred4=pred, pic=it["pic"][0], goal=goal)
jobs = [(it, f) for it in mine for f in ("forced4", "noul", "abstain5")]
with ThreadPoolExecutor(8) as ex: rows = list(ex.map(run, jobs))
with open(ANS, "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
print(len(rows))
