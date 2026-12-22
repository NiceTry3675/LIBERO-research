"""Clef on the after-release vantages R1/R2/R3 (+ pilot LIVE_R1/LIVE_R3, LIVE_R2 = LIVE_R3's agent image).
Interfaces: forced4, noul (left-edge yes/no), abstain5 (forced4 + hidden). Writes answers jsonl."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from branchlab.clef import Clef, image_uri

OUT = (Path(__file__).resolve().parents[4]/"outputs/analysis/clef_vantage")
CACHE = OUT/"cache_after-release.jsonl"
ANS = OUT/"answers_after-release.jsonl"

TOE_DEF = ("The toe is the closed, rounded front end of the shoe; the heel is the back end, next to the opening for "
           "the foot.")
VIEW = {"top": "looks straight down at {s}; the robot stands at the bottom edge of the picture.",
        "agent": "shows {s} from a camera above and behind the robot, looking away from the robot."}
SUBJ = "the shoe resting in its centre"
TOE_OPTIONS = {"left": "the toe points toward the left edge of the picture",
               "right": "the toe points toward the right edge of the picture",
               "up": "the toe points toward the top edge of the picture",
               "down": "the toe points toward the bottom edge of the picture"}
HIDDEN = {"hidden": "the toe end of the shoe is hidden (for example under the gripper) or cannot be seen"}


def state(views):
    parts = ["A robot is moving shoes on a table."]
    for n, v in enumerate(views):
        lead = "The picture" if len(views) == 1 else f"The {('first', 'second')[n]} picture"
        parts.append(f"{lead} " + VIEW[v].format(s=SUBJ if n == 0 else "the same shoe"))
    parts.append(TOE_DEF)
    return " ".join(parts)


def questions(views, iface):
    multi = len(views) > 1
    if iface == "noul":
        ins = ("Is the toe of the shoe resting in the centre of the first (top) picture pointing to the left edge of "
               "that picture?" if multi else
               "Is the toe of the shoe resting in the centre of the picture pointing to the left edge of the picture?")
        return {"toe": {"type": "noul", "instructions": ins}}
    where = "in the first (top) picture" if multi else "in the picture"
    crit = dict(TOE_OPTIONS) | (HIDDEN if iface == "abstain5" else {})
    return {"toe": {"type": "choice", "criteria": crit,
                    "instructions": f"Which way does the toe of the shoe resting in the centre point, {where}?"}}


def main():
    items = [json.loads(l) for l in open(OUT/"items.jsonl")]
    mine = []
    for it in items:
        if it["vantage"] in ("R1", "R2", "R3", "LIVE_R1", "LIVE_R3"):
            mine.append(it)
        if it["vantage"] == "LIVE_R3":   # LIVE_R2: the agent image of the pilot release (annotated)
            j = dict(it, vantage="LIVE_R2", id=it["id"].replace("LIVE_R3", "LIVE_R2", 1), views=it["views"][1:],
                     images=it["images"][1:], goal_pic=it["goal_pic"][1:], pic=it["pic"][1:],
                     truth_uv=it["truth_uv"][1:])
            mine.append(j)
    clef = Clef(backend="workers", cache_path=CACHE)
    jobs = [(it, f) for it in mine for f in ("forced4", "noul", "abstain5")]

    def run(job):
        it, iface = job
        views = tuple(it["views"])
        key = f"after-release|{iface}|{it['id']}"
        res = clef.ask(state(views), questions(views, iface), [image_uri(OUT/"img"/f) for f in it["images"]],
                       key=key)
        a = res["answers"]["toe"]
        goal = it["goal_pic"][0]
        if iface == "noul":
            probs = {"yes": float(a["noul"])}
            p_not = 1.0 - probs["yes"]
            pred = None
        else:
            probs = {k: float(v) for k, v in a["probabilities"].items()}
            p_not = 1.0 - probs[goal] - (probs.get("hidden", 0.0) if iface == "abstain5" else 0.0)
            pred = max(TOE_OPTIONS, key=lambda k: probs.get(k, 0.0))
        return dict(id=it["id"], vantage=it["vantage"], interface=iface, half=it["half"], ep=it["ep"],
                    event=it["event"], label=it["label"], pic=it["pic"][0], goal=goal, margin=it.get("margin"),
                    toe_visible=it.get("toe_visible"), heel_visible=it.get("heel_visible"),
                    vis_frac=it.get("vis_frac"), live_vetoed=it.get("live_vetoed"),
                    p_not_left=round(p_not, 4), probs={k: round(v, 4) for k, v in probs.items()}, pred4=pred)

    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(run, jobs))
    with open(ANS, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(len(rows), "answers")


if __name__ == "__main__":
    main()
