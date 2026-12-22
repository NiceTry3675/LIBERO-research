#!/usr/bin/env python3
"""Independent check of outputs/analysis/toe_armclear (does not import scripts/toe_armclear_offline.py).

Recomputes from the replay states, the raw answer files and items.json:
  items      candidate set, labels, margins, phases, event units / weights, counts (own geometry from meta.json)
  answers    Clef answer files: coverage, probabilities, cache linkage (key from the actual image bytes), image dependence
  primary    event-weighted 4-way accuracy (own bootstrap), strata, pre-registered reading
  depth      own height-map blob, own PCA rules H/W/M, own noise draws; crop re-made from the blob and compared pixelwise
  gemini     Gemini rows and logs; Gemini vs Clef on the same items
  gate       gate use: own holds, own rotations, own carrying, metrics; the design's literal event set
  probe      Clef check_images() once (2 calls)

    PYTHONPATH=src:scripts python outputs/analysis/toe_armclear/verify/verify.py [all|probe]
"""
from __future__ import annotations

import base64
import collections
import hashlib
import io
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/"outputs/analysis/toe_armclear"
VER = OUT/"verify"
G1 = ROOT/"outputs/analysis/next_exp_2026-10-12/next_exp/g1_candidates"
VANT = ROOT/"outputs/analysis/clef_vantage"
TASKS = ("place_shoe", "place_dual_shoes")
SHOE = "041_shoe"
OPTS = ("left", "right", "up", "down")
DIRS = {"right": 0.0, "up": 90.0, "left": 180.0, "down": 270.0}
DVEC = {"left": (-1.0, 0.0), "right": (1.0, 0.0), "up": (0.0, 1.0), "down": (0.0, -1.0)}

MISMATCH: list[str] = []
NOTES: list[str] = []


def mism(msg):
    MISMATCH.append(msg)
    print("  MISMATCH:", msg)


def note(msg):
    NOTES.append(msg)
    print("  note:", msg)


def close(a, b, tol=5e-4):
    return abs(a - b) <= tol


# ------------------------------------------------------------------ own geometry
def R_of(q):
    w, x, y, z = q
    n = math.sqrt(w*w + x*x + y*y + z*z)
    w, x, y, z = w/n, x/n, y/n, z/n
    return np.array([[1 - 2*(y*y + z*z), 2*(x*y - w*z), 2*(x*z + w*y)],
                     [2*(x*y + w*z), 1 - 2*(x*x + z*z), 2*(y*z - w*x)],
                     [2*(x*z - w*y), 2*(y*z + w*x), 1 - 2*(x*x + y*y)]])


Q0 = [0.5, 0.5, -0.5, -0.5]
TOE_L = R_of(Q0).T @ np.array([-1.0, 0.0, 0.0])
UP_L = R_of(Q0).T @ np.array([0.0, 0.0, 1.0])


def toe_of(q):
    return R_of(q) @ TOE_L


def upz_of(q):
    return float((R_of(q) @ UP_L)[2])


def bkt(vx, vy):
    a = math.degrees(math.atan2(vy, vx)) % 360
    best = min(DIRS, key=lambda k: abs((a - DIRS[k] + 180) % 360 - 180))
    return best, 45 - abs((a - DIRS[best] + 180) % 360 - 180)


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def holding(s):
    return s["gripper"] < 0.5 and s["gripper_real"] > 0.02


def sha(s):
    return hashlib.sha1(s.encode()).hexdigest()


def jl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


# ------------------------------------------------------------------ episodes
def episodes():
    div = {}
    for u in json.loads((G1/"units.json").read_text()):
        div.setdefault((u["task"], u["ep"]), set()).add(u["div"])
    for k, v in div.items():
        if len(v) != 1:
            note(f"units.json gives several div values for {k}: {v}")
    for e in sorted(json.loads((ROOT/"outputs/analysis/failure_ceiling/episodes.json").read_text()),
                    key=lambda e: (e["task"], e["episode"])):
        if e["task"] in TASKS and e["replay"]:
            d = div.get((e["task"], e["episode"]))
            yield e["task"], e["episode"], ROOT/e["replay"], (max(d) if d else 999)


def holds_of(meta):
    """Own proprioceptive holds: per arm, maximal runs of holding captures; grasp = that arm's last preclose before
    the run; shoe = nearest 041_shoe to the fingertips at the run's first capture, within 12 cm (3-D)."""
    caps = meta["captures"]
    runs = {"left": [], "right": []}
    for arm in ("left", "right"):
        cur = None
        for c in caps:
            if holding(c["state"][arm]):
                if cur is None:
                    cur = [c["idx"], c["idx"]]
                    runs[arm].append(cur)
                cur[1] = c["idx"]
            else:
                cur = None
    out = []
    for arm, rs in runs.items():
        for n, (first, last) in enumerate(rs, 1):
            pc = [c["idx"] for c in caps if c["kind"] == "preclose" and c["idx"] < first
                  and (c["command"] or "").split()[0] == arm]
            grasp = max(pc) if pc else first
            st = caps[first]["state"]
            f = np.asarray(st[arm]["position_cm"], float)
            best = (None, math.inf)
            for name, o in st["objects"].items():
                if o.get("model") != SHOE:
                    continue
                d = float(np.linalg.norm(np.asarray(o["position_cm"], float) - f))
                if d < best[1]:
                    best = (name, d)
            out.append(dict(arm=arm, hold=n, first=first, last=last, grasp=grasp, from_preclose=bool(pc),
                            shoe=best[0] if best[1] <= 12.0 else None))
    return sorted(out, key=lambda h: h["first"])


def phase(idx, shoe, holds):
    mine = [h for h in holds if h["shoe"] == shoe]
    if any(h["grasp"] <= idx <= h["last"] for h in mine):
        return "held"
    if not mine or idx < min(h["grasp"] for h in mine):
        return "pre"
    return "post"


# ------------------------------------------------------------------ 1. items
def check_items(items, ctrl):
    print("\n== 1. items (own selection from the replay states)")
    mine, skips = {}, collections.Counter()
    metas, holdtab = {}, {}
    for task, n, rdir, div in episodes():
        meta = json.loads((rdir/"meta.json").read_text())
        metas[meta["key"]] = (meta, rdir)
        holds = holds_of(meta)
        holdtab[meta["key"]] = holds
        for c in meta["captures"]:
            if c["kind"] != "turn":
                continue
            st = c["state"]
            tz = float(st["table_z_cm"])
            for shoe, o in st["objects"].items():
                if o.get("model") != SHOE:
                    continue
                p = np.asarray(o["position_cm"], float)
                ph = phase(c["idx"], shoe, holds)
                held_now = any(holding(st[a]) and math.dist(st[a]["position_cm"], p) < 12.0 for a in ("left", "right"))
                arm_xy = min(math.dist(st[a]["position_cm"][:2], p[:2]) for a in ("left", "right"))
                u = upz_of(o["quat_wxyz"])
                why = ("div" if c["turn"] > div else "off" if p[2] < tz - 5 else
                       "tilt" if u < math.cos(math.radians(30)) else
                       "held" if (held_now or ph == "held") else "arm" if arm_xy < 12.0 else None)
                if why:
                    skips[why] += 1
                    continue
                toe = toe_of(o["quat_wxyz"])
                lab, mar = bkt(toe[0], toe[1])
                iid = f"{meta['key']}|c{c['idx']:03d}|{shoe}"
                mine[iid] = dict(id=iid, task=task, episode=n, ep=meta["key"], unit=f"{meta['key']}|{shoe}",
                                 idx=c["idx"], turn=c["turn"], div=div, shoe=shoe, phase=ph, label=lab,
                                 margin=mar, yaw=math.degrees(math.atan2(toe[1], toe[0])),
                                 tilt=math.degrees(math.acos(max(-1, min(1, u)))), arm_xy=arm_xy)
    cover = {x["id"] for x in ctrl["cover_excluded"]}
    have = {r["id"] for r in items}
    print(f"  own candidates (before the cover rule) {len(mine)}; report's items {len(have)} + cover-excluded "
          f"{len(cover)} = {len(have | cover)}")
    if set(mine) != have | cover:
        mism(f"candidate set differs: only mine {sorted(set(mine) - have - cover)}, only report "
             f"{sorted((have | cover) - set(mine))}")
    rs = ctrl["skips"]
    pairs = {"div": "after the divergence turn", "off": "off the table", "tilt": "not upright", "held": "held",
             "arm": "arm within 12 cm"}
    for k, v in pairs.items():
        if skips[k] != rs.get(v, 0):
            mism(f"skip count {v}: mine {skips[k]} report {rs.get(v, 0)}")
    print("  own skip counts", dict(skips), "report", rs)
    # per-item fields
    bad = []
    for r in items:
        m = mine.get(r["id"])
        if m is None:
            continue
        for k in ("phase", "label", "task", "episode", "turn", "shoe"):
            if m[k] != r[k]:
                bad.append((r["id"], k, m[k], r[k]))
        if abs(m["margin"] - r["margin"]) > 0.06:
            bad.append((r["id"], "margin", round(m["margin"], 2), r["margin"]))
        if (m["margin"] >= 10.0) != r["clear"]:
            bad.append((r["id"], "clear", m["margin"], r["clear"]))
        if abs(wrap(m["yaw"] - r["toe_yaw"])) > 0.06:
            bad.append((r["id"], "yaw", round(m["yaw"], 2), r["toe_yaw"]))
        if m["tilt"] >= 30 or m["arm_xy"] < 12:
            bad.append((r["id"], "rule", m["tilt"], m["arm_xy"]))
        if m["turn"] > m["div"]:
            bad.append((r["id"], "div", m["turn"], m["div"]))
    if bad:
        mism(f"item field differences: {bad}")
    else:
        print("  phase / label / margin / clear / yaw / rule fields agree on all", len(items), "items")
    # event units, weights (own, from own yaws, on the report's post-cover set)
    units = collections.defaultdict(list)
    for iid in sorted(have, key=lambda i: mine[i]["idx"]):
        units[mine[iid]["unit"]].append(mine[iid])
    keep, weight = {}, {}
    for g in units.values():
        g.sort(key=lambda m: m["idx"])
        kept = []
        for m in g:
            if all(abs(wrap(m["yaw"] - k["yaw"])) >= 20.0 for k in kept):
                kept.append(m)
                keep[m["id"]] = True
            else:
                keep[m["id"]] = False
        for m in g:
            weight[m["id"]] = 1.0 / len(kept) if keep[m["id"]] else 0.0
    wb = [(r["id"], keep[r["id"]], r["keep"], weight[r["id"]], r["weight"]) for r in items
          if keep[r["id"]] != r["keep"] or abs(weight[r["id"]] - r["weight"]) > 1e-3]
    if wb:
        mism(f"event-unit keep/weight differences: {wb}")
    kept = [r for r in items if r["keep"]]
    clear = [r for r in kept if r["clear"]]
    cnt = dict(candidates=len(items), kept=len(kept), units=len({r["unit"] for r in kept}),
               episodes=len({r["ep"] for r in kept}), clear=len(clear), clear_units=len({r["unit"] for r in clear}),
               clear_pre=sum(r["phase"] == "pre" for r in clear), clear_post=sum(r["phase"] == "post" for r in clear),
               clear_post_units=len({r["unit"] for r in clear if r["phase"] == "post"}))
    by = collections.Counter((r["task"], r["phase"], r["clear"]) for r in kept)
    print("  counts", cnt)
    print("  kept by (task, phase, clear)", dict(by))
    print("  kept labels", dict(collections.Counter(r["label"] for r in kept)))
    exp = dict(candidates=68, kept=33, units=28, episodes=19, clear=23, clear_units=21, clear_pre=20, clear_post=3,
               clear_post_units=2)
    for k, v in exp.items():
        if cnt[k] != v:
            mism(f"count {k}: mine {cnt[k]} reported {v}")
    rep_by = {("place_shoe", "pre"): (9, 7), ("place_shoe", "post"): (3, 2), ("place_dual_shoes", "pre"): (20, 13),
              ("place_dual_shoes", "post"): (1, 1)}
    for (t, ph), (nk, nc) in rep_by.items():
        a = by[(t, ph, True)] + by[(t, ph, False)]
        if (a, by[(t, ph, True)]) != (nk, nc):
            mism(f"task/phase count {t} {ph}: mine {(a, by[(t, ph, True)])} reported {(nk, nc)}")
    if dict(collections.Counter(r["label"] for r in kept)) != {"right": 6, "up": 7, "left": 14, "down": 6}:
        mism("kept truth buckets differ from the report")
    at_div = sum(r["turn"] == r["div"] for r in kept)
    print("  kept items at the divergence turn itself:", at_div, "; candidates at it:",
          sum(r["turn"] == r["div"] for r in items))
    return mine, metas, holdtab


# ------------------------------------------------------------------ 2. Clef answers
def check_answers(items):
    print("\n== 2. Clef answers")
    import clef_vantage_offline as cv              # the shared forced4 interface (not the report code)
    from branchlab.rtscene.release_gate import TOE_OPTIONS
    from branchlab.rtscene.render import jpeg_uri
    from PIL import Image
    kept = {r["id"]: r for r in items if r["keep"]}
    rows = jl(OUT/"clef.jsonl")
    cache = {}
    for l in jl(OUT/"clef_responses.jsonl"):
        if l["key"] in cache:
            note(f"duplicate cache key {l['key']}")
        cache[l["key"]] = l["result"]
    ans = collections.defaultdict(dict)
    dup = []
    for r in rows:
        if r["variant"] in ans[r["id"]]:
            dup.append((r["id"], r["variant"]))
        ans[r["id"]][r["variant"]] = r
    print(f"  clef.jsonl rows {len(rows)}; cache rows {len(cache)}; kept items {len(kept)}; cap {2 * len(kept)}")
    if dup:
        mism(f"duplicate Clef rows {dup}")
    extra = sorted(set(ans) - set(kept))
    miss = [(i, v) for i in kept for v in ("TOP", "TOP+AGENT") if v not in ans.get(i, {})]
    if extra or miss:
        mism(f"Clef coverage: extra ids {extra}, missing {miss}")
    if len(rows) > 2 * len(kept):
        mism("Clef rows exceed the cap")
    views = {"TOP": ("top",), "TOP+AGENT": ("top", "agent")}
    probs_bad, link_bad, texts = [], [], collections.defaultdict(set)
    sums = []
    for iid, d in ans.items():
        for v, r in d.items():
            p = r.get("probs") or {}
            if set(p) != set(OPTS) or any(not isinstance(x, (int, float)) for x in p.values()):
                probs_bad.append((iid, v, "keys"))
                continue
            s = sum(p.values())
            sums.append(s)
            if abs(s - 1) > 0.01:
                probs_bad.append((iid, v, f"sum {s:.4f}"))
            am = max(p, key=p.get)
            if am != r["argmax"]:
                probs_bad.append((iid, v, f"argmax {am} vs {r['argmax']}"))
            if r["choice"] != r["argmax"]:
                probs_bad.append((iid, v, f"choice {r['choice']} vs argmax {r['argmax']}"))
            # cache linkage: the key from the image bytes actually on disk
            it = cv.interface(views[v], "centre", "forced4")
            assert it["questions"]["toe"]["criteria"] == TOE_OPTIONS
            texts[v].add(json.dumps([it["state"], it["questions"]]))
            uris = []
            for tag in views[v]:
                fn = kept[iid]["images"][tag]
                if fn != f"{sha(iid)[:12]}_{tag}.png":
                    link_bad.append((iid, v, "image file name not from the item id"))
                uris.append(jpeg_uri(Image.open(OUT/"img"/fn).convert("RGB")))
            key = sha(json.dumps(["toe_armclear", v, it["state"], it["questions"]]) + "".join(uris))
            res = cache.get(key)
            if res is None:
                link_bad.append((iid, v, "no cache row for the key of these image bytes"))
                continue
            cp = res["answers"]["toe"]["probabilities"]
            if any(abs(round(float(cp.get(o, 0.0)), 4) - p[o]) > 1e-9 for o in OPTS) or \
                    res["answers"]["toe"].get("choice") != r["choice"]:
                link_bad.append((iid, v, "cache answer differs from clef.jsonl"))
    if probs_bad:
        mism(f"Clef probability problems {probs_bad}")
    else:
        print(f"  every answer has 4 probabilities (sum {min(sums):.4f}..{max(sums):.4f}); argmax and choice agree")
    if link_bad:
        mism(f"Clef answer <-> image linkage problems {link_bad}")
    else:
        print("  every clef.jsonl answer matches the cache row keyed by the sha1 of its text + the JPEG of its own "
              "image file(s); file names = sha1(item id)[:12]")
    # image dependence: one text per variant, answers vary over items
    for v in ("TOP", "TOP+AGENT"):
        ps = [tuple(ans[i][v]["probs"][o] for o in OPTS) for i in kept if v in ans.get(i, {})]
        am = collections.Counter(ans[i][v]["argmax"] for i in kept if v in ans.get(i, {}))
        sd = np.std(np.array(ps), axis=0)
        print(f"  {v}: distinct texts {len(texts[v])}; distinct probability vectors {len(set(ps))}/{len(ps)}; "
              f"argmax counts {dict(am)}; per-option sd {np.round(sd, 3).tolist()}")
        if len(texts[v]) != 1:
            note(f"{v}: more than one question text")
        if len(set(ps)) < len(ps) * 0.9 or len(am) < 3:
            mism(f"{v}: answers barely vary across items (image dependence doubtful)")
    # image files distinct
    hs = collections.Counter(hashlib.sha1((OUT/"img"/r["images"][t]).read_bytes()).hexdigest()
                             for r in kept.values() for t in ("top", "agent"))
    if max(hs.values()) > 1:
        mism("identical crop files across items")
    sizes = {Image.open(OUT/"img"/r["images"][t]).size for r in kept.values() for t in ("top", "agent")}
    print("  crop files distinct:", max(hs.values()) == 1, "; sizes", sizes)
    if sizes != {(320, 320)}:
        mism(f"crop sizes {sizes}")
    # answer agreement with truth vs majority (image dependence through accuracy)
    return ans


# ------------------------------------------------------------------ 3. primary
def wacc(rows, ok):
    num = den = 0.0
    n = 0
    for r in rows:
        v = ok(r)
        if v is None:
            continue
        num += r["weight"] * float(v)
        den += r["weight"]
        n += 1
    return (num / den if den else float("nan")), n


def boot(rows, ok, reps=4000, seed=12345):
    units = collections.defaultdict(list)
    for r in rows:
        if ok(r) is not None:
            units[r["unit"]].append(r)
    keys = sorted(units)
    if not keys:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(reps):
        pick = rng.integers(0, len(keys), len(keys))
        a, n = wacc([r for k in pick for r in units[keys[k]]], ok)
        if n:
            vals.append(a)
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def check_primary(items, ans, ctrl):
    print("\n== 3. primary accuracy, strata, pre-registered reading")
    kept = [r for r in items if r["keep"]]
    clear = [r for r in kept if r["clear"]]
    dep = ctrl["per_capture"]
    clef = lambda v: (lambda r: ans[r["id"]][v]["argmax"] == r["label"] if v in ans.get(r["id"], {}) else None)
    maj = collections.Counter()
    for r in kept:
        maj[r["label"]] += r["weight"]
    mj = max(maj, key=maj.get)
    conds = {"Clef TOP+AGENT": clef("TOP+AGENT"), "Clef TOP": clef("TOP"),
             "depth H": lambda r: dep[r["id"]]["H"]["ok4"], "depth W": lambda r: dep[r["id"]]["W"]["ok4"],
             "depth M": lambda r: dep[r["id"]]["M"]["ok4"],
             "H noise 0.5": lambda r: dep[r["id"]]["H_noise"]["0.5"]["ok4"],
             "H noise 1.0": lambda r: dep[r["id"]]["H_noise"]["1.0"]["ok4"],
             f"majority ({mj})": lambda r: r["label"] == mj}
    strata = {"clear pooled": clear, "clear pre": [r for r in clear if r["phase"] == "pre"],
              "clear post": [r for r in clear if r["phase"] == "post"],
              "clear place_shoe": [r for r in clear if r["task"] == "place_shoe"],
              "clear place_dual_shoes": [r for r in clear if r["task"] == "place_dual_shoes"],
              "all pooled": kept, "all pre": [r for r in kept if r["phase"] == "pre"],
              "all post": [r for r in kept if r["phase"] == "post"]}
    reported = {   # point estimates as printed in report.md (clear pooled, pre, post, shoe, dual, all, all pre, all post)
        "Clef TOP+AGENT": (0.898, 0.892, 1.000, 0.860, 0.920, 0.863, 0.873, 0.700),
        "Clef TOP": (0.932, 0.946, 0.714, 0.953, 0.920, 0.887, 0.911, 0.500),
        "depth H": (0.975, 1.000, 0.571, 1.000, 0.960, 0.964, 0.981, 0.700),
        "depth W": (0.076, 0.054, 0.429, 0.140, 0.040, 0.054, 0.038, 0.300),
        "depth M": (0.975, 1.000, 0.571, 1.000, 0.960, 0.964, 0.981, 0.700),
        "H noise 0.5": (0.975, 1.000, 0.571, 1.000, 0.960, 0.964, 0.981, 0.700),
        "H noise 1.0": (0.975, 1.000, 0.571, 1.000, 0.960, 0.964, 0.981, 0.700),
        f"majority ({mj})": (0.432, 0.459, 0.000, 0.488, 0.400, 0.440, 0.449, 0.300)}
    rep_ci = {("Clef TOP+AGENT", "clear pooled"): (0.74, 1.00), ("Clef TOP", "clear pooled"): (0.81, 1.00),
              ("Clef TOP+AGENT", "clear pre"): (0.73, 1.00), ("Clef TOP+AGENT", "all pooled"): (0.72, 0.97),
              ("Clef TOP", "all pooled"): (0.77, 0.98), ("depth H", "clear pooled"): (0.92, 1.00)}
    out = {}
    for name, ok in conds.items():
        line = []
        for k, (sname, sub) in enumerate(strata.items()):
            a, n = wacc(sub, ok)
            out[(name, sname)] = a
            exp = reported.get(name, (None,) * 8)[k]
            if exp is not None and not close(round(a, 3), exp, 1.5e-3):
                mism(f"{name} / {sname}: mine {a:.4f} reported {exp:.3f}")
            line.append(f"{sname} {a:.3f}(n={n})")
        print(f"  {name:16s}", "; ".join(line))
    for (name, sname), (lo, hi) in rep_ci.items():
        mlo, mhi = boot(strata[sname], conds[name])
        flag = abs(mlo - lo) > 0.035 or abs(mhi - hi) > 0.035
        print(f"  CI {name} / {sname}: mine [{mlo:.3f}, {mhi:.3f}] reported [{lo:.2f}, {hi:.2f}]"
              + ("  <-- differs" if flag else ""))
        if flag:
            mism(f"CI {name} / {sname}: mine [{mlo:.3f}, {mhi:.3f}] reported [{lo:.2f}, {hi:.2f}]")
    a_ta = out[("Clef TOP+AGENT", "clear pooled")]
    verdict = "reads" if a_ta >= 0.85 else "does not" if a_ta <= 0.70 else "partial"
    print(f"  pre-registered reading from TOP+AGENT {a_ta:.4f}: {verdict} (report: reads the toe when visible)")
    if verdict != "reads":
        mism(f"pre-registered reading: mine {verdict}")
    lo, hi = boot(clear, conds["Clef TOP+AGENT"])
    print(f"  TOP+AGENT CI lower end {lo:.3f}: inside (0.70, 0.85) partial band: {0.70 < lo < 0.85}")
    # confusions and flips
    for v in ("TOP", "TOP+AGENT"):
        conf = collections.Counter((r["label"], ans[r["id"]][v]["argmax"]) for r in clear)
        flips = sum(n for (a, b), n in conf.items() if {a, b} in ({"left", "right"}, {"up", "down"}))
        print(f"  {v} confusion {dict(sorted(conf.items()))}; flips {flips}")
    exp_conf = {"TOP": {("down", "down"): 5, ("left", "left"): 9, ("right", "down"): 1, ("right", "left"): 1,
                        ("right", "right"): 4, ("up", "up"): 3},
                "TOP+AGENT": {("down", "down"): 5, ("left", "left"): 7, ("left", "up"): 2, ("right", "right"): 6,
                              ("up", "up"): 3}}
    for v, e in exp_conf.items():
        if dict(collections.Counter((r["label"], ans[r["id"]][v]["argmax"]) for r in clear)) != e:
            mism(f"{v} confusion differs from the report")
    # unweighted, as a sensitivity view
    for v in ("TOP", "TOP+AGENT"):
        print(f"  unweighted {v} clear: {np.mean([ans[r['id']][v]['argmax'] == r['label'] for r in clear]):.3f}")
    # sign-metric line
    for rule in "HWM":
        a, _ = wacc(clear, lambda r: dep[r["id"]][rule]["sign_ok"])
        print(f"  sign metric {rule} clear {a:.3f}")
    return out


# ------------------------------------------------------------------ 4. depth (own height map, own rules, own noise)
def _depth_episode(args):
    rdir, wanted = args
    sys.path.insert(0, str(G1))
    from scene import blobs, BOXES, seg_cells
    from branchlab.rtscene import capture, heightmap
    from branchlab.rtscene.heightmap import CELL, X_RANGE, Y_RANGE
    from branchlab.rtscene.release_gate import crop_box, projector, DROP_CM
    from branchlab.rtscene.labels import entity_names
    from PIL import Image
    ep = capture.Episode(rdir)
    caps = {c.idx: c for c in ep.captures()}
    names = entity_names(ep)
    npz = np.load(rdir/"captures.npz")
    half_res = set(ep.meta.get("half_resolution", ["top_camera", "agent_camera"]))
    res = {}
    for idx, shoes in wanted.items():
        cap = caps[idx]
        st = ep.meta["captures"][idx]["state"]
        hm = heightmap.build(cap, BOXES, with_rgb=False)
        B = blobs(hm)
        X, Y = hm.world_xy()
        segmap = None
        for shoe, (iid, img_names, want_crop) in shoes.items():
            o = st["objects"][shoe]
            p = np.asarray(o["position_cm"], float)
            ix = int(math.floor((p[0] - X_RANGE[0]) / CELL))
            iy = int(math.floor((p[1] - Y_RANGE[0]) / CELL))
            cand = []
            for b in B:
                d = float(np.min(np.hypot(b["ix"].astype(float) - ix, b["iy"].astype(float) - iy))) * CELL
                cand.append((d, b))
            if not cand or min(cand, key=lambda t: t[0])[0] > 3.0:
                res[iid] = {"blob": None}
                continue
            d, b = min(cand, key=lambda t: t[0])
            xs, ys = X[b["iy"], b["ix"]], Y[b["iy"], b["ix"]]
            hc = np.nan_to_num(hm.height[b["iy"], b["ix"]], nan=0.0)
            P = np.stack([xs - xs.mean(), ys - ys.mean()], 1)
            w, V = np.linalg.eigh(np.cov(P.T))
            ax = V[:, 1]
            s, t = P @ ax, P @ V[:, 0]
            lo, hi = np.percentile(s, 30), np.percentile(s, 70)
            A, Bm = s >= hi, s <= lo

            def H_toe_plus(hh):
                return np.percentile(hh[A], 90) < np.percentile(hh[Bm], 90)
            toe = toe_of(o["quat_wxyz"])
            lab = bkt(toe[0], toe[1])[0]
            plus_is_toe = float(np.dot(toe[:2], ax)) > 0
            r_h = H_toe_plus(hc)
            r_w = np.ptp(t[A]) < np.ptp(t[Bm])
            r_m = s[np.argmax(hc)] < 0
            row = {"blob": True, "label": lab, "cx": float(b["cx"]), "cy": float(b["cy"]), "length": float(b["length"])}
            for k, r in (("H", r_h), ("W", r_w), ("M", r_m)):
                vec = ax if r else -ax
                row[k] = {"sign_ok": bool(r == plus_is_toe), "ok4": bkt(vec[0], vec[1])[0] == lab,
                          "vec": [float(vec[0]), float(vec[1])]}
            noisy = {}
            for sigma in (0.5, 1.0):
                oks = []
                for seed in range(20):
                    rng = np.random.default_rng([777, seed, int(sigma * 10), int(sha(iid)[:6], 16)])
                    rn = H_toe_plus(hc + rng.normal(0.0, sigma, hc.shape))
                    vec = ax if rn else -ax
                    oks.append(bkt(vec[0], vec[1])[0] == lab)
                noisy[str(sigma)] = float(np.mean(oks))
            row["H_noise"] = noisy
            # whole-map noise variant (noise on every cell before the blob is cut; blob identity kept by the true xy)
            # identity check of the blob by segmentation (offline)
            if segmap is None:
                segmap = seg_cells(cap, ep, hm)
            sids = [sid for sid, nm in names.items() if nm == o.get("model")]
            ids, cnt = np.unique(segmap[b["iy"], b["ix"]], return_counts=True)
            share = dict(zip(ids.tolist(), (cnt / cnt.sum()).tolist()))
            row["blob_seg_share_shoe_model"] = float(sum(share.get(s_, 0.0) for s_ in sids))
            row["blob_off_cm"] = math.hypot(b["cx"] - p[0], b["cy"] - p[1])
            # re-make the crops from the blob only and compare with the files
            if want_crop:
                half = max(12.0, 0.65 * b["length"])
                tz = cap.table_z
                top_z = tz + max(12.0, b["h95"] + 2.0)
                diffs = {}
                for cam, tag in (("top_camera", "top"), ("agent_camera", "agent")):
                    K = npz[f"{cam}_K"][idx].copy().astype(float)
                    if cam in half_res:
                        K[:2] *= 2.0
                    proj = projector({"intrinsic_cv": K, "extrinsic_cv": npz[f"{cam}_extrinsic"][idx]})
                    centre = np.array([b["cx"], b["cy"], tz + DROP_CM])
                    box = crop_box(proj, centre, half, top_z - centre[2])
                    img = Image.open(rdir/"images"/f"c{idx:03d}_{cam}_raw.jpg").convert("RGB")
                    mine = np.asarray(img.crop(box).resize((320, 320), Image.BICUBIC), dtype=np.int16)
                    theirs = np.asarray(Image.open(OUT/"img"/img_names[tag]).convert("RGB"), dtype=np.int16)
                    diffs[tag] = int(np.abs(mine - theirs).max()) if mine.shape == theirs.shape else -1
                row["crop_maxdiff"] = diffs
            res[iid] = row
    return res


def check_depth(items, ctrl):
    print("\n== 4. depth rules (own blob / PCA / rules / noise) and crops re-made from the blob")
    allc = {r["id"]: r for r in items}
    for x in ctrl["cover_excluded"]:
        allc.setdefault(x["id"], dict(id=x["id"], images=None, keep=False))
    jobs = collections.defaultdict(lambda: collections.defaultdict(dict))
    for iid, r in allc.items():
        ep, c, shoe = iid.split("|")
        task, n = ep.split("/")[1], int(ep.split("/")[2])
        rdir = ROOT/f"outputs/robodawn_colab/rt8d/replay/eval_baseline/{task}/episode_{n:03d}"
        jobs[str(rdir)][int(c[1:])][shoe] = (iid, r.get("images"), bool(r.get("images")))
    res = {}
    with Pool(6) as pool:
        for d in pool.imap_unordered(_depth_episode, [(Path(k), dict(v)) for k, v in jobs.items()]):
            res.update(d)
    dep = ctrl["per_capture"]
    print(f"  recomputed {len(res)} captures (report per_capture {len(dep)})")
    diffs = []
    for iid, m in res.items():
        if not m.get("blob"):
            diffs.append((iid, "no blob"))
            continue
        for k in "HWM":
            if m[k]["sign_ok"] != dep[iid][k]["sign_ok"] or m[k]["ok4"] != dep[iid][k]["ok4"]:
                diffs.append((iid, k, m[k], dep[iid][k]))
    if diffs:
        mism(f"own depth rule results differ from controls.json: {diffs}")
    else:
        print("  own H/W/M (sign and 4-way) agree with controls.json on all", len(res), "captures")
    kept = [r for r in items if r["keep"]]
    clear = [r for r in kept if r["clear"]]
    for k in "HWM":
        a, _ = wacc(clear, lambda r: res[r["id"]][k]["ok4"])
        print(f"  own {k} 4-way, clear, weighted: {a:.3f}")
    for s in ("0.5", "1.0"):
        a, _ = wacc(clear, lambda r: res[r["id"]]["H_noise"][s])
        a_all, _ = wacc(kept, lambda r: res[r["id"]]["H_noise"][s])
        print(f"  own H noise {s} cm (20 seeds) clear {a:.3f}, all margins {a_all:.3f}")
        if not close(a, 0.975, 0.02):
            note(f"own noisy H ({s} cm, 20 seeds) clear = {a:.3f}, report 0.975")
    # how many captures change under noise (report's own draws and mine)
    rep_changed = [iid for iid, d in dep.items() for s in ("0.5", "1.0")
                   if d["H_noise"][s]["ok4"] != float(d["H"]["ok4"]) or d["H_noise"][s]["sign_ok"] != float(d["H"]["sign_ok"])]
    my_changed = [iid for iid, m in res.items() if m.get("blob") for s in ("0.5", "1.0")
                  if m["H_noise"][s] != float(m["H"]["ok4"])]
    keptids = {r["id"] for r in kept}
    print(f"  captures whose noisy H differs from noise-free (report draws): {sorted(set(rep_changed))} "
          f"(kept: {sorted(set(rep_changed) & keptids)}); mine (20 seeds): {sorted(set(my_changed))} "
          f"(kept: {sorted(set(my_changed) & keptids)})")
    if len(set(rep_changed)) != 1 or set(rep_changed) & keptids:
        mism(f"summary says 1 of 82 captures changes under noise, none kept; report's draws give {sorted(set(rep_changed))}")
    # H end-height gap: why noise does not matter
    gaps = [abs(dep[r["id"]]["hA"] - dep[r["id"]]["hB"]) for r in kept]
    print(f"  |hA - hB| on kept items: median {np.median(gaps):.2f} cm, min {min(gaps):.2f} cm")
    # crops and blob identity
    cd = {iid: m["crop_maxdiff"] for iid, m in res.items() if "crop_maxdiff" in m}
    worst = max((max(v.values()) for v in cd.values()), default=None)
    print(f"  crops re-made from the blob (no true pose) for {len(cd)} candidates: worst max pixel diff {worst}")
    if worst is None or worst > 2 or worst < 0:
        mism(f"re-made crops differ from the files: {[(k, v) for k, v in cd.items() if max(v.values()) > 2 or min(v.values()) < 0]}")
    shares = [res[r["id"]]["blob_seg_share_shoe_model"] for r in kept]
    offs = [res[r["id"]]["blob_off_cm"] for r in kept]
    print(f"  kept blobs: segmentation share of shoe-model cells min {min(shares):.2f} median {np.median(shares):.2f}; "
          f"centroid off the true centre max {max(offs):.1f} cm")
    if min(shares) < 0.5:
        note(f"a kept blob is < 50% shoe cells by segmentation: {[(r['id'], round(res[r['id']]['blob_seg_share_shoe_model'], 2)) for r in kept if res[r['id']]['blob_seg_share_shoe_model'] < 0.5]}")
    # toe_code comparison
    tc = {(r["task"], r["ep"], r["turn"], r["role"]): r for r in
          json.loads((G1.parent/"d_clef_share/toe_code_rows.json").read_text()) if r["found"]}
    mineK = {}
    for iid, r in allc.items():
        ep, c, shoe = iid.split("|")
        task, n = ep.split("/")[1], int(ep.split("/")[2])
        if "turn" in r:
            mineK[(task, n, r["turn"], shoe)] = iid
    for x in ctrl["cover_excluded"]:
        mineK[(x["task"], x["episode"], x["turn"], x["shoe"])] = x["id"]
    both = set(tc) & set(mineK)
    agree = {k: sum(res[mineK[key]][k]["sign_ok"] == tc[key][k] for key in both) for k in "HWM"}
    print(f"  toe_code rows {len(tc)}, matched {len(both)}, own agreement {agree}; only toe_code "
          f"{sorted(set(tc) - set(mineK))}; only here {sorted(set(mineK) - set(tc))}")
    if len(both) != 81 or len(tc) != 81 or any(v != 81 for v in agree.values()):
        mism(f"toe_code agreement: matched {len(both)} of {len(tc)}, agree {agree}")
    return res


# ------------------------------------------------------------------ 5. Gemini
def check_gemini(items, ans, deprule):
    print("\n== 5. Gemini")
    import re
    kept = {r["id"]: r for r in items if r["keep"]}
    clear = [r for r in kept.values() if r["clear"]]
    rows = jl(OUT/"gemini.jsonl")
    gem = {}
    for r in rows:
        if r["id"] in gem:
            note(f"duplicate Gemini row {r['id']}")
        if r["id"] not in gem or not r.get("error"):
            gem[r["id"]] = r
    errs = sum(bool(r.get("error")) for r in rows)
    print(f"  rows {len(rows)}, unique ids {len(gem)}, errors {errs}")
    if not set(gem) <= {r["id"] for r in clear}:
        mism(f"Gemini on non-clear or non-kept items: {sorted(set(gem) - {r['id'] for r in clear})}")
    if set(gem) != {r["id"] for r in clear}:
        mism(f"Gemini items != all 23 clear items: missing {sorted({r['id'] for r in clear} - set(gem))}")
    if len(rows) > 80:
        mism("Gemini calls exceed 80")
    parse_bad = []
    for r in gem.values():
        words = [w for w in re.findall(r"[a-z]+", (r.get("text") or "").lower()) if w in OPTS]
        if (words[-1] if words else None) != r["choice"]:
            parse_bad.append(r["id"])
    if parse_bad:
        mism(f"Gemini parse differs {parse_bad}")
    sub = [r for r in clear if r["id"] in gem]
    g = wacc(sub, lambda r: gem[r["id"]]["choice"] == r["label"])[0]
    ct = wacc(sub, lambda r: ans[r["id"]]["TOP"]["argmax"] == r["label"])[0]
    cta = wacc(sub, lambda r: ans[r["id"]]["TOP+AGENT"]["argmax"] == r["label"])[0]
    dh = wacc(sub, lambda r: deprule[r["id"]]["H"]["ok4"])[0]
    print(f"  n={len(sub)} (pre {sum(r['phase'] == 'pre' for r in sub)}, post {sum(r['phase'] == 'post' for r in sub)}); "
          f"Gemini {g:.3f}, Clef TOP {ct:.3f}, Clef TOP+AGENT {cta:.3f}, depth H {dh:.3f}")
    for name, a, e in (("Gemini", g, 1.000), ("Clef TOP", ct, 0.932), ("Clef TOP+AGENT", cta, 0.898), ("depth H", dh, 0.975)):
        if not close(round(a, 3), e, 1.5e-3):
            mism(f"Gemini subset {name}: mine {a:.4f} reported {e}")
    print("  Gemini answers:", dict(collections.Counter(r["choice"] for r in gem.values())),
          "; texts:", dict(collections.Counter(r["text"] for r in gem.values())))
    calls = jl(OUT/"gemini_calls/llm_calls.jsonl")
    trans = jl(OUT/"gemini_calls/transport.jsonl")
    models = collections.Counter(c.get("model") for c in calls)
    rmodels = collections.Counter(t.get("response_model") for t in trans)
    reasoning = [((c.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") for c in calls]
    tags = {c.get("tag") for c in calls}
    print(f"  llm_calls {len(calls)} (errors {sum(bool(c.get('error')) for c in calls)}), models {dict(models)}, "
          f"response models {dict(rmodels)}, tiers {dict(collections.Counter(t.get('tier') for t in trans))}, "
          f"finish {dict(collections.Counter(t.get('finish_reason') for t in trans))}; reasoning tokens "
          f"min {min(reasoning)} max {max(reasoning)}; reasoning fields {[t.get('reasoning_fields') for t in trans][:1]}")
    if tags != set(gem):
        mism("Gemini call log tags differ from gemini.jsonl ids")
    img_kinds = collections.Counter(p.get("type") for c in calls for m in c.get("messages", [])
                                    for p in (m.get("content") if isinstance(m.get("content"), list) else []))
    print("  message parts in the log:", dict(img_kinds))


# ------------------------------------------------------------------ 6. gate
def auc(pairs):
    pos = [s for s, y in pairs if y]
    neg = [s for s, y in pairs if not y]
    if not pos or not neg:
        return float("nan")
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def check_gate(items, ans, deprule, mine_items, metas, holdtab, ctrl):
    print("\n== 6. gate use")
    gate = json.loads((OUT/"gate_events.json").read_text())
    p0items = [i for i in jl(VANT/"items.jsonl") if i["vantage"] == "P0" and i["obj"]]
    p0ans = {r["id"]: r for r in jl(VANT/"answers_release-views.jsonl") if r["vantage"] == "P0" and r["interface"] == "forced4"}
    print(f"  P0 events with a shoe {len(p0items)}; report events {len(gate['events'])} + no reading {len(gate['no_read'])}")
    cover = {x["id"] for x in ctrl["cover_excluded"]}
    byid = {r["id"]: r for r in items}
    cands = collections.defaultdict(list)          # own arm-clear captures that passed the cover rule
    for iid, m in mine_items.items():
        if iid not in cover:
            cands[(m["ep"], m["shoe"])].append(m)
    rep = {e["event"]: e for e in gate["events"]}
    norep = {x["event"]: x for x in gate["no_read"]}
    ev = []
    for e in p0items:
        meta, _ = metas[e["ep"]]
        caps = meta["captures"]
        holds = holdtab[e["ep"]]
        hd = next((h for h in holds if h["arm"] == e["arm"] and h["hold"] == e["hold"]), None)
        if hd is None:
            mism(f"no own hold for {e['id']}")
            continue
        if hd["shoe"] != e["obj"]:
            note(f"{e['id']}: own hold shoe {hd['shoe']} vs P0 obj {e['obj']}")
        prev = [h["last"] for h in holds if h["shoe"] == e["obj"] and h["last"] < hd["grasp"]]
        after = max(prev) if prev else -1
        reads = [m for m in cands[(e["ep"], e["obj"])] if after < m["idx"] < hd["grasp"]]
        # own truth at the release
        toe_rel = toe_of(caps[e["idx"]]["state"]["objects"][e["obj"]]["quat_wxyz"])
        lab_rel = bkt(toe_rel[0], toe_rel[1])[0]
        if lab_rel != e["label"]:
            mism(f"{e['id']}: own truth at release {lab_rel} vs P0 label {e['label']}")
        pre_items_before = [r for r in items if r["keep"] and r["ep"] == e["ep"] and r["shoe"] == e["obj"]
                            and r["phase"] == "pre" and r["idx"] < e["idx"]]
        rec = dict(id=e["id"], ep=e["ep"], label=e["label"], wrong=e["label"] != "left", first_hold=not prev,
                   design_set=bool(pre_items_before))
        if not reads:
            rec["read"] = None
            if e["id"] not in norep:
                mism(f"{e['id']}: no own reading but the report has one")
            ev.append(rec)
            continue
        rd = max(reads, key=lambda m: m["idx"])
        Rg = R_of(caps[hd["grasp"]]["state"][e["arm"]]["quat_wxyz"])
        Rr = R_of(caps[e["idx"]]["state"][e["arm"]]["quat_wxyz"])
        R = Rr @ Rg.T
        Rl = Rr @ R_of(caps[rd["idx"]]["state"][e["arm"]]["quat_wxyz"]).T     # design's literal rotation
        # the Clef answer for the reading: its own kept item, else the kept item of its unit with the nearest yaw
        unit_kept = [r for r in items if r["keep"] and r["unit"] == rd["unit"] and r["idx"] <= rd["idx"]]
        rid = rd["id"] if byid[rd["id"]]["keep"] else min(unit_kept, key=lambda r: abs(wrap(r["toe_yaw"] - rd["yaw"])))["id"]
        dyaw = abs(wrap(byid[rid]["toe_yaw"] - rd["yaw"]))
        a = ans[rid].get("TOP+AGENT") or ans[rid].get("TOP")

        def carry(RR, probs, am):
            pm = {o: 0.0 for o in OPTS}
            for k, v in probs.items():
                w = RR @ np.array([*DVEC[k], 0.0])
                pm[bkt(w[0], w[1])[0]] += v
            w = RR @ np.array([*DVEC[am], 0.0])
            return 1 - pm["left"], bkt(w[0], w[1])[0]
        pn, pk = carry(R, a["probs"], a["argmax"])
        hv = np.array([*deprule[rd["id"]]["H"]["vec"], 0.0])
        hw = R @ hv
        toe_read = toe_of(caps[rd["idx"]]["state"]["objects"][e["obj"]]["quat_wxyz"])
        tp = R @ toe_read
        tpl = Rl @ toe_read
        pnl, pkl = carry(Rl, a["probs"], a["argmax"])
        hwl = Rl @ hv
        rec.update(read=rd["id"], read_phase=rd["phase"], rid=rid, dyaw=dyaw,
                   yaw_change=wrap(math.degrees(math.atan2(R[1, 0], R[0, 0]))),
                   clef_pn=pn, clef_pick=pk, depth=bkt(hw[0], hw[1])[0], truth=bkt(tp[0], tp[1])[0],
                   lit_clef_pn=pnl, lit_clef_pick=pkl, lit_depth=bkt(hwl[0], hwl[1])[0], lit_truth=bkt(tpl[0], tpl[1])[0],
                   p0_pn=p0ans[e["id"]]["p_not_left"] if e["id"] in p0ans else None,
                   p0_pick=(lambda pr: max(pr, key=pr.get))(p0ans[e["id"]]["answer"]["probabilities"]) if e["id"] in p0ans else None)
        r = rep.get(e["id"])
        if r is None:
            mism(f"{e['id']}: own reading {rd['id']} but the report has none")
        else:
            for k, mv, rv in (("read capture", rd["id"], r["read_capture"]), ("read id", rid, r["read_id"]),
                              ("phase", rd["phase"], r["read_phase"]), ("depth H carried", rec["depth"], r["depth_H_prop"]),
                              ("truth carried", rec["truth"], r["truth_prop"]), ("grasp idx", hd["grasp"], r["grasp_idx"])):
                if mv != rv:
                    mism(f"{e['id']} {k}: mine {mv} report {rv}")
            if abs(wrap(rec["yaw_change"] - r["grip_yaw_change_deg"])) > 0.15:
                mism(f"{e['id']} yaw change: mine {rec['yaw_change']:.1f} report {r['grip_yaw_change_deg']}")
        ev.append(rec)
    if len(ev) != len(p0items):
        mism("event count")

    def table(sub, title, lit=False):
        P = "lit_" if lit else ""
        print(f"  {title}: n={len(sub)}, wrong-facing {sum(e['wrong'] for e in sub)}, episodes {len({e['ep'] for e in sub})}")
        res = {}
        for name, pn, pk in (("truth carried", lambda e: float(e[P + "truth"] != "left"), lambda e: e[P + "truth"]),
                             ("Clef + rotation", lambda e: e[P + "clef_pn"], lambda e: e[P + "clef_pick"]),
                             ("depth H + rotation", lambda e: float(e[P + "depth"] != "left"), lambda e: e[P + "depth"]),
                             ("P0 Clef", lambda e: e["p0_pn"], lambda e: e["p0_pick"])):
            s = [e for e in sub if pn(e) is not None]
            a4 = np.mean([pk(e) == e["label"] for e in s])
            a2 = np.mean([(pn(e) >= 0.5) == e["wrong"] for e in s])
            au = auc([(pn(e), e["wrong"]) for e in s])
            res[name] = (round(a4, 3), round(a2, 3), round(au, 3))
            print(f"    {name:20s} n={len(s)} 4-way {a4:.3f}  left/not-left {a2:.3f}  AUC {au:.3f}")
        return res
    spec = [e for e in ev if e.get("read") and e["read_phase"] == "pre"]
    post = [e for e in ev if e.get("read") and e["read_phase"] == "post"]
    nor = [e for e in ev if not e.get("read")]
    r1 = table(spec, "report's spec set (first hold, 'pre' reading)")
    exp1 = {"truth carried": (0.938, 1.0, 1.0), "Clef + rotation": (0.812, 0.812, 1.0),
            "depth H + rotation": (0.938, 1.0, 1.0), "P0 Clef": (0.438, 0.562, 0.75)}
    r2 = table(post, "later holds ('post' reading)")
    exp2 = {"truth carried": (0.75, 0.75, 0.833), "Clef + rotation": (0.75, 0.5, 1.0),
            "depth H + rotation": (0.75, 0.75, 0.833), "P0 Clef": (0.75, 0.5, 1.0)}
    for got, exp, nm in ((r1, exp1, "spec"), (r2, exp2, "post")):
        for k, v in exp.items():
            if any(abs(a - b) > 1.5e-3 for a, b in zip(got[k], v)):
                mism(f"gate {nm} {k}: mine {got[k]} reported {v}")
    if (len(spec), sum(e["wrong"] for e in spec), len({e['ep'] for e in spec})) != (16, 4, 14):
        mism(f"spec set size {len(spec)}/{sum(e['wrong'] for e in spec)} wrong/{len({e['ep'] for e in spec})} eps")
    if (len(post), len(nor)) != (4, 6):
        mism(f"post / no-read counts {len(post)} / {len(nor)}")
    fp = [e["id"] for e in spec if not e["wrong"] and e["clef_pn"] >= 0.5]
    print(f"  Clef carried false alarms (correct-facing, P(not left) >= 0.5): {len(fp)} {fp}")
    print("  reading capture != Clef item (answer borrowed from the unit's kept item):",
          [(e["read"], e["rid"], round(e["dyaw"], 1)) for e in spec + post if e["read"] != e["rid"]])
    # design's literal event set: every P0 event whose shoe has a kept 'pre' item earlier in the episode
    dset = [e for e in ev if e["design_set"]]
    print(f"  design's literal event set (P0 event whose shoe has a kept 'pre' item earlier in the episode): "
          f"{len(dset)} events ({sum(e['wrong'] for e in dset)} wrong-facing); of them first-hold 'pre' reading "
          f"{sum(1 for e in dset if e.get('read') and e['read_phase'] == 'pre')}, later holds "
          f"{sum(1 for e in dset if not e['first_hold'])}")
    if len(dset) != 16:
        note(f"the summary calls the 16-event spec set '설계에 정한 사건 집합'; the design's wording ('P0 events whose "
             f"shoe has a pre item earlier in the episode') gives {len(dset)} events; the 9 later-hold events were "
             f"split off (4 carried from a 'post' reading, 5 without a reading). Documented in the report, not in the summary.")
    # literal rotation (reading capture -> release), spec set
    table(spec, "spec set with the design's literal rotation (reading capture -> release), for reference", lit=True)
    return ev


# ------------------------------------------------------------------ 7. probe
def probe():
    print("\n== probe: Clef check_images() once")
    from branchlab.clef import Clef
    c = Clef(cache_path=None, backend="workers")
    c.check_images()
    print("  check_images passed (solid red -> red, solid blue -> blue)")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what == "probe":
        probe()
        return
    items = json.loads((OUT/"items.json").read_text())
    ctrl = json.loads((OUT/"controls.json").read_text())
    mine, metas, holdtab = check_items(items, ctrl)
    ans = check_answers(items)
    check_primary(items, ans, ctrl)
    deprule = check_depth(items, ctrl)
    check_gemini(items, ans, deprule)
    check_gate(items, ans, deprule, mine, metas, holdtab, ctrl)
    print("\n== summary")
    print(f"  mismatches {len(MISMATCH)}")
    for m in MISMATCH:
        print("   -", m)
    print(f"  notes {len(NOTES)}")
    for m in NOTES:
        print("   -", m)
    (VER/"verify_result.json").write_text(json.dumps({"mismatches": MISMATCH, "notes": NOTES}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
