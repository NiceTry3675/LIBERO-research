#!/usr/bin/env python3
"""Independent check of outputs/analysis/claw_marked/report.md (2026-10-13).

Reads only the raw files (items_v2.json, claw_marked/clef.jsonl, clef_responses.jsonl, gemini.jsonl, gemini_calls,
claw_retest/clef_v2.jsonl, gemini_v2.jsonl). Does not import claw_marked_offline or claw_retest_offline: binning,
step scoring, approach weighting, AUC (rank formula) and the bootstrap are written again here. Then parses the report's
tables and lists every cell whose point value differs (bootstrap brackets are compared with a tolerance, as the RNG
differs).

    python outputs/analysis/claw_marked/verify/verify.py
"""
from __future__ import annotations

import collections
import json
import math
import re
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
MK = ROOT/"outputs/analysis/claw_marked"
RT = ROOT/"outputs/analysis/claw_retest"

BINS = [("<1.5", 0.0, 1.5), ("1.5-3", 1.5, 3.0), ("3-8", 3.0, 8.0), ("8-15", 8.0, 15.01)]
DIRV = {"left": (-1.0, 0.0), "right": (1.0, 0.0), "up": (0.0, 1.0), "down": (0.0, -1.0)}
ORDER = ("good", "bad", "neutral", "stay_ok", "stall")
OPTS = ("left", "right", "up", "down", "stay")


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def binname(d: float):
    for b, lo, hi in BINS:
        if lo <= d < hi:
            return b
    return None


def outcome(it: dict, choice: str) -> str:
    vx, vy = it["grasp"][0] - it["tip"][0], it["grasp"][1] - it["tip"][1]
    d0 = math.sqrt(vx * vx + vy * vy)
    if choice == "stay":
        return "stay_ok" if d0 <= 1.5 else "stall"
    ux, uy = DIRV[choice]
    d1 = math.sqrt((vx - 2 * ux) ** 2 + (vy - 2 * uy) ** 2)
    if d1 < d0 - 0.5:
        return "good"
    if d1 > d0 + 0.5:
        return "bad"
    return "neutral"


def pick(p: dict, rule: str) -> str:
    dirs = sorted(DIRV, key=lambda k: -p[k])          # likeliest direction (ties: first in left,right,up,down)
    if rule == "p0.5" and p["stay"] >= 0.5:
        return "stay"
    return dirs[0]


def wrate(sub: list[dict], fn):
    """{outcome: share}, n approaches, n items; every approach weighs 1, split evenly over its items."""
    g = collections.defaultdict(list)
    for it in sub:
        o = fn(it)
        if o is not None:
            g[it["approach"]].append(o)
    acc = dict.fromkeys(ORDER, 0.0)
    for outs in g.values():
        for o in outs:
            acc[o] += 1.0 / len(outs)
    n = len(g)
    return ({k: v / n for k, v in acc.items()} if n else {}), n, sum(len(v) for v in g.values())


def wboot(sub, fn, key, reps=2000, seed=11):
    rng = np.random.default_rng(seed)
    g = collections.defaultdict(list)
    for it in sub:
        o = fn(it)
        if o is not None:
            g[it["approach"]].append(o)
    groups = list(g.values())
    if not groups:
        return float("nan"), float("nan")
    per = np.array([sum(1.0 / len(outs) for o in outs if o == key) for outs in groups])
    vals = []
    for _ in range(reps):
        idx = rng.integers(0, len(groups), len(groups))
        vals.append(per[idx].sum() / len(groups))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def auc_rank(pos, neg) -> float:
    """AUC by the rank-sum formula with average ranks for ties."""
    pos, neg = list(pos), list(neg)
    if not pos or not neg:
        return float("nan")
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg])
    ranks, i = {}, 0
    vals = [v for v, _ in allv]
    r = [0.0] * len(vals)
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[j + 1] == vals[i]:
            j += 1
        for k in range(i, j + 1):
            r[k] = (i + j) / 2 + 1
        i = j + 1
    rpos = sum(rk for rk, (_, lab) in zip(r, allv) if lab == 1)
    n1, n0 = len(pos), len(neg)
    return (rpos - n1 * (n1 + 1) / 2) / (n1 * n0)


def label(d: float, neg: str):
    if d <= 1.5:
        return True
    if neg == "3-8" and 3.0 <= d < 8.0:
        return False
    if neg == "1.5-3" and 1.5 < d < 3.0:
        return False
    return None


def auc_full(sub, score, neg, reps=2000, seed=5):
    rows = [(it["approach"], s, y) for it in sub if (s := score(it)) is not None and (y := label(it["dist"], neg)) is not None]
    a = auc_rank([s for _, s, y in rows if y], [s for _, s, y in rows if not y])
    g = collections.defaultdict(list)
    for ap, s, y in rows:
        g[ap].append((s, y))
    groups = list(g.values())
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(reps):
        smp = [p for k in rng.integers(0, len(groups), len(groups)) for p in groups[k]]
        v = auc_rank([s for s, y in smp if y], [s for s, y in smp if not y])
        if not math.isnan(v):
            vals.append(v)
    lo, hi = (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (float("nan"),) * 2
    return a, lo, hi, sum(1 for *_, y in rows if y), sum(1 for *_, y in rows if not y)


def cellstr(rate, nap, nit):
    if not nap:
        return "-"
    parts = [f"{o} {rate[o]:.0%}" for o in ORDER if o in ("good", "bad") or rate[o] > 0]
    return " / ".join(parts) + f" ({nap} ap, {nit} it)"


# ----------------------------------------------------------------------------- load and integrity
issues, notes = [], []
items_all = json.loads((RT/"items_v2.json").read_text())
items = [i for i in items_all if i["stratum"] != "unverifiable"]
ids = {i["id"] for i in items}
assert len(ids) == len(items), "duplicate item ids"

mk_rows = jl(MK/"clef.jsonl")
cnt = collections.Counter((r["id"], r["question"]) for r in mk_rows)
dups = {k: v for k, v in cnt.items() if v > 1}
mk = collections.defaultdict(dict)
for r in mk_rows:
    mk[r["id"]][r["question"]] = r
notes.append(f"marked clef.jsonl rows {len(mk_rows)}; questions {dict(collections.Counter(r['question'] for r in mk_rows))}; "
             f"duplicate (id, question) {len(dups)}; ids not tracked items {len(set(mk) - ids)}; tracked items missing dir "
             f"{sum('dir' not in mk[i] for i in ids)}, missing in {sum('in' not in mk[i] for i in ids)}")
bad_p = []
for r in mk_rows:
    if r["question"] == "dir":
        p = r.get("p") or {}
        if set(p) != set(OPTS) or any(not isinstance(p[k], (int, float)) or p[k] is None or p[k] < 0 for k in p) \
                or abs(sum(p.values()) - 1) > 0.01 or r.get("choice") not in OPTS:
            bad_p.append(r)
    else:
        v = r.get("p_yes")
        if not isinstance(v, (int, float)) or not 0 <= v <= 1:
            bad_p.append(r)
notes.append(f"marked answers with missing/invalid probabilities: {len(bad_p)}")
if bad_p or dups:
    issues.append(f"marked answers: {len(bad_p)} invalid, {len(dups)} duplicated")
# choice field vs argmax of p
choice_vs_argmax = sum(1 for r in mk_rows if r["question"] == "dir" and r["choice"] != max(r["p"], key=r["p"].get))
notes.append(f"marked dir rows whose 'choice' is not the argmax of p (5 options): {choice_vs_argmax}")

# cache: every row must come from a cached response, cache keys unique and new
cache = jl(MK/"clef_responses.jsonl")
ckeys = [c["key"] for c in cache]
old_keys = {c["key"] for c in jl(RT/"clef_responses.jsonl")}
dir_sigs = collections.Counter()
in_sigs = collections.Counter()
for c in cache:
    a = c["result"]["answers"]
    if "step" in a:
        dir_sigs[(a["step"].get("choice"), tuple(round(a["step"]["probabilities"].get(o, 0.0), 4) for o in OPTS))] += 1
    elif "inside" in a:
        in_sigs[round(float(a["inside"]["noul"]), 4)] += 1
row_dir = collections.Counter((r["choice"], tuple(r["p"][o] for o in OPTS)) for r in mk_rows if r["question"] == "dir")
row_in = collections.Counter(r["p_yes"] for r in mk_rows if r["question"] == "in")
notes.append(f"cache entries {len(cache)} (unique keys {len(set(ckeys))}; shared with the retest cache "
             f"{len(set(ckeys) & old_keys)}); dir/in in cache {sum(dir_sigs.values())}/{sum(in_sigs.values())}; "
             f"clef.jsonl rows matched to cache answers: dir {row_dir == dir_sigs}, in {row_in == in_sigs}")
if len(set(ckeys)) != len(ckeys) or set(ckeys) & old_keys or row_dir != dir_sigs or row_in != in_sigs:
    issues.append("clef.jsonl does not match the response cache one to one, or cache keys collide")
lat = [c["result"].get("latency") for c in cache]
tok = [c["result"].get("usage", {}).get("input_tokens") for c in cache]
notes.append(f"cache latency median {statistics.median(lat):.2f} s; input tokens {min(tok)}-{max(tok)}")

um_rows = [r for r in jl(RT/"clef_v2.jsonl") if r["interface"] == "img_table"]
cu = collections.Counter(r["id"] for r in um_rows)
um_dups = [k for k, v in cu.items() if v > 1]
um = {r["id"]: r for r in um_rows}
um_bad = [r for r in um_rows if r["id"] in ids and (set(r["p"]) != set(OPTS) or abs(sum(r["p"].values()) - 1) > 0.01)]
notes.append(f"unmarked img_table rows {len(um_rows)}; duplicates {len(um_dups)}; tracked items with an unmarked "
             f"answer {sum(i in um for i in ids)}; invalid p {len(um_bad)}")

g_m_rows = jl(MK/"gemini.jsonl")
g_u_rows = [r for r in jl(RT/"gemini_v2.jsonl") if r["interface"] == "img_table"]
gm = {r["id"]: r for r in g_m_rows}
gu = {r["id"]: r for r in g_u_rows}


def parse_word(text):
    w = [x for x in re.findall(r"[a-z]+", (text or "").lower()) if x in OPTS]
    return w[-1] if w else None


reparse = sum(1 for r in g_m_rows if parse_word(r["text"]) != r["choice"])
calls = jl(MK/"gemini_calls/llm_calls.jsonl")
trans = jl(MK/"gemini_calls/transport.jsonl")
notes.append(f"Gemini marked rows {len(g_m_rows)} (unique ids {len(gm)}), unmarked rows {len(g_u_rows)} (unique {len(gu)}); "
             f"same id set {set(gm) == set(gu)}; ids not tracked {len(set(gm) - ids)}; errors {sum(bool(r['error']) for r in g_m_rows)}; "
             f"choice None marked {sum(r['choice'] is None for r in g_m_rows)}, unmarked {sum(r['choice'] is None for r in g_u_rows)}; "
             f"choice differs from re-parsed text {reparse}; latency median {statistics.median(r['latency_s'] for r in g_m_rows):.2f} s")
notes.append(f"Gemini call log {len(calls)} rows, models {dict(collections.Counter(c['model'] for c in calls))}, errors "
             f"{sum(bool(c['error']) for c in calls)}, attempts>1 {sum(c.get('attempts', 1) > 1 for c in calls)}; transport tiers "
             f"{dict(collections.Counter(t.get('tier') for t in trans))}, status {dict(collections.Counter(t.get('status') for t in trans))}, "
             f"finish {dict(collections.Counter(t.get('finish_reason') for t in trans))}; log tags == ids {set(c['tag'] for c in calls) == set(gm)}")
texts = collections.Counter(c["messages"][0]["content"][1]["text"].split("\n\n")[1][:60] for c in calls)
notes.append(f"Gemini question text starts: {dict(texts)}")

# ----------------------------------------------------------------------------- numbers
both = [i for i in items if "dir" in mk[i["id"]] and i["id"] in um]
B = {b: [i for i in both if binname(i["dist"]) == b] for b, *_ in BINS}
notes.append(f"items {len(items)} (both conditions {len(both)}), approaches {len({i['approach'] for i in items})}; by bin "
             f"{ {b: len(v) for b, v in B.items()} }; dist == 1.5 exactly: {sum(i['dist'] == 1.5 for i in items)}; "
             f"dist >= 15.01: {sum(i['dist'] >= 15.01 for i in items)}; split {dict(collections.Counter(i['split'] for i in items))}")
# item['dist'] against grasp/tip
dd = max(abs(i["dist"] - math.hypot(i["grasp"][0] - i["tip"][0], i["grasp"][1] - i["tip"][1])) for i in items)
notes.append(f"max |item dist - |grasp - tip|_xy| = {dd:.3f} cm")

ps_m = lambda i: mk[i["id"]]["dir"]["p"]["stay"] if "dir" in mk[i["id"]] else None
ps_u = lambda i: um[i["id"]]["p"]["stay"] if i["id"] in um else None
py_m = lambda i: mk[i["id"]]["in"]["p_yes"] if "in" in mk[i["id"]] else None


def clef_fn(src, rule):
    def f(i):
        r = mk[i["id"]].get("dir") if src == "m" else um.get(i["id"])
        return outcome(i, pick(r["p"], rule)) if r else None
    return f


def gem_fn(src):
    d = gm if src == "m" else gu
    return lambda i: outcome(i, d[i["id"]]["choice"] or "stay") if i["id"] in d else None


mine = {}          # (section, row, column) -> (point string, bracket tuple or None)


def put_auc(sec, row, col, r):
    a, lo, hi, npn, nng = r
    mine[(sec, row, col)] = (f"{a:.2f} ({npn}/{nng})", (lo, hi))


for sec, sub in (("Alignment AUC, all items", both), ("Alignment AUC, test half", [i for i in both if i["split"] == "test"])):
    for row, sc in (("Clef unmarked P(stay)", ps_u), ("Clef marked P(stay) (dir)", ps_m), ("Clef marked P(yes) (in)", py_m)):
        put_auc(sec, row, "<= 1.5 vs 3-8 cm", auc_full(sub, sc, "3-8"))
        put_auc(sec, row, "<= 1.5 vs 1.5-3 cm", auc_full(sub, sc, "1.5-3"))
for row, sc in (("unmarked P(stay)", ps_u), ("marked P(stay)", ps_m), ("marked P(yes)", py_m)):
    for b, *_ in BINS:
        v = [sc(i) for i in B[b]]
        mine[("Alignment AUC, all items#means", row, b)] = (f"{np.mean(v):.2f} ({len(v)})", None)

for sec, sub in (("Direction by bin, all items", both), ("Direction by bin, test half", [i for i in both if i["split"] == "test"])):
    for rule in ("forced", "p0.5"):
        for nm, src in (("unmarked", "u"), ("marked", "m")):
            fn = clef_fn(src, rule)
            for b, *_ in BINS:
                s = [i for i in sub if binname(i["dist"]) == b]
                rate, nap, nit = wrate(s, fn)
                mine[(sec, f"Clef {nm} / {rule}", b + " cm")] = (cellstr(rate, nap, nit),
                                                                (wboot(s, fn, "good") if b == "3-8" else None))

gsub = [i for i in items if i["id"] in gm and i["id"] in gu]
sec = "Gemini 3.8 Flash, marked against unmarked (paired items)"
for row, fn in (("Gemini unmarked", gem_fn("u")), ("Gemini marked", gem_fn("m")),
                ("Clef unmarked / forced (same items)", clef_fn("u", "forced")),
                ("Clef marked / forced (same items)", clef_fn("m", "forced"))):
    for b, *_ in BINS:
        mine[(sec, row, b + " cm")] = (cellstr(*wrate([i for i in gsub if binname(i["dist"]) == b], fn)), None)

occ = {}
for nm, pred in (("clear", lambda i: i["occluded"] < 0.5), ("covered", lambda i: i["occluded"] >= 0.5)):
    sub = [i for i in both if pred(i)]
    occ[nm] = (len(sub), len({i["approach"] for i in sub}), auc_full(sub, ps_m, "3-8"), auc_full(sub, ps_u, "3-8"),
               auc_full(sub, py_m, "3-8"))
    for row, src in (("Clef unmarked / forced", "u"), ("Clef marked / forced", "m")):
        for b, *_ in BINS:
            mine[(f"#{nm}", row, b + " cm")] = (cellstr(*wrate([i for i in sub if binname(i["dist"]) == b], clef_fn(src, "forced"))), None)

# reading
dec = B["3-8"]
a_m = auc_full(both, ps_m, "3-8")
a_u = auc_full(both, ps_u, "3-8")
rm, nap, nit = wrate(dec, clef_fn("m", "forced"))
ru, _, _ = wrate(dec, clef_fn("u", "forced"))
A, C = a_m[0] >= 0.85, a_m[0] <= 0.70
Bc = rm["good"] >= 0.80 and rm["bad"] <= 0.10
D = not (rm["good"] - ru["good"] >= 0.10)
reading = ("reads the mark" if A and Bc and not (C or D) else
           "does not read the mark" if (C or D) and not (A and Bc) else "partial")
gb = wboot(dec, clef_fn("m", "forced"), "good")
bb = wboot(dec, clef_fn("m", "forced"), "bad")

# extra claims of the runner summary
pos = [ps_m(i) for i in both if i["dist"] <= 1.5]
neg = [ps_m(i) for i in both if 3 <= i["dist"] < 8]
posy = [py_m(i) for i in both if i["dist"] <= 1.5]
negy = [py_m(i) for i in both if 3 <= i["dist"] < 8]
argstay_pos = sum(mk[i["id"]]["dir"]["choice"] == "stay" for i in both if i["dist"] <= 1.5)
argstay_neg = sum(mk[i["id"]]["dir"]["choice"] == "stay" for i in both if 3 <= i["dist"] < 8)
argstay_pos5 = sum(max(mk[i["id"]]["dir"]["p"], key=mk[i["id"]]["dir"]["p"].get) == "stay" for i in both if i["dist"] <= 1.5)
clef_m_g = wrate([i for i in gsub if binname(i["dist"]) == "3-8"], clef_fn("m", "forced"))

# image evidence: within one target name (same state text), does P(stay) still track distance?
by_t = collections.defaultdict(list)
for i in both:
    by_t[i["target"]].append(i)
within = []
for t, s in by_t.items():
    p = [ps_m(i) for i in s if i["dist"] <= 1.5]
    n = [ps_m(i) for i in s if 3 <= i["dist"] < 8]
    if p and n:
        within.append((t, len(p), len(n), auc_rank(p, n)))

# ----------------------------------------------------------------------------- parse the report
rep = (MK/"report.md").read_text().splitlines()
theirs, head, hdr = {}, None, None
reading_lines = []
for ln in rep:
    if ln.startswith("## ") or ln.startswith("### "):
        head = ln.lstrip("#").strip()
        if head.startswith("clear"):
            head = "#clear"
        elif head.startswith("covered"):
            head = "#covered"
        hdr = None
        continue
    if ln.startswith("Mean P(stay)"):
        head = "Alignment AUC, all items#means"
        continue
    if ln.startswith("|"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if cells[0] in ("condition", "score", "", "---") or set(cells[0]) <= set("-"):
            if cells[0] in ("condition", "score"):
                hdr = cells
            continue
        for col, val in zip(hdr[1:], cells[1:]):
            br = None
            m = re.match(r"^(\S+) \[(\S+), (\S+)\] (\(\d+/\d+\))$", val)
            if m:
                val, br = f"{m.group(1)} {m.group(4)}", (float(m.group(2)), float(m.group(3)))
            m = re.match(r"^(.*); good \[(\d+)%, (\d+)%\] (\(.*\))$", val)
            if m:
                val, br = f"{m.group(1)} {m.group(4)}", (float(m.group(2)) / 100, float(m.group(3)) / 100)
            theirs[(head, cells[0], col)] = (val, br)
    elif head and head.startswith("Reading"):
        reading_lines.append(ln)

mism, brdiff = [], []
for k, (v, br) in mine.items():
    if k not in theirs:
        mism.append(f"missing in report: {k} (mine {v})")
        continue
    tv, tbr = theirs[k]
    if tv != v:
        mism.append(f"{k}: report '{tv}' vs mine '{v}'")
    if br and tbr and max(abs(br[0] - tbr[0]), abs(br[1] - tbr[1])) > 0.04:
        brdiff.append(f"{k}: report [{tbr[0]:.2f}, {tbr[1]:.2f}] vs mine [{br[0]:.2f}, {br[1]:.2f}]")
for k in theirs:
    if k not in mine:
        mism.append(f"report cell not recomputed: {k}")

# occlusion AUC lines and headers
txt = "\n".join(rep)
for nm in ("clear", "covered"):
    n, nap_o, am, au, ay = occ[nm]
    m = re.search(rf"### {nm} \(occluded [<>=]+ 0.5\): (\d+) items, (\d+) approaches\s+- AUC P\(stay\) <= 1.5 vs 3-8: marked "
                  rf"(\S+) \[(\S+), (\S+)\] \((\d+)/(\d+)\), unmarked (\S+) \[(\S+), (\S+)\] \((\d+)/(\d+)\); marked P\(yes\) "
                  rf"(\S+) \[(\S+), (\S+)\]", txt)
    if not m:
        mism.append(f"occlusion header for {nm} not found")
        continue
    got = (int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(6)), int(m.group(7)), m.group(8), m.group(13))
    want = (n, nap_o, f"{am[0]:.2f}", am[3], am[4], f"{au[0]:.2f}", f"{ay[0]:.2f}")
    if got != want:
        mism.append(f"occlusion {nm}: report {got} vs mine {want}")

hdr_m = re.search(r"Items (\d+) .*approaches (\d+); by bin (\{.*?\})\. Clef marked answers: dir (\d+), in (\d+); unmarked "
                  r"\(retest img_table\) (\d+); both conditions (\d+)", txt)
want_hdr = (len(items), len({i['approach'] for i in items}), {b: len(v) for b, v in B.items()},
            sum('dir' in mk[i] for i in ids), sum('in' in mk[i] for i in ids), sum(i in um for i in ids), len(both))
got_hdr = (int(hdr_m.group(1)), int(hdr_m.group(2)), eval(hdr_m.group(3)), *(int(hdr_m.group(k)) for k in range(4, 8)))
if got_hdr != want_hdr:
    mism.append(f"item header: report {got_hdr} vs mine {want_hdr}")
gm_hdr = re.search(r"(\d+) items answered in both \(of (\d+) unmarked\); no parsable word .*?: unmarked (\d+), marked (\d+); "
                   r"marked errors (\d+)", txt)
want_g = (len(gsub), len(gu), sum(gu[i['id']]['choice'] is None for i in gsub), sum(gm[i['id']]['choice'] is None for i in gsub),
          sum(bool(gm[i['id']]['error']) for i in gsub))
if tuple(int(x) for x in gm_hdr.groups()) != want_g:
    mism.append(f"Gemini header: report {gm_hdr.groups()} vs mine {want_g}")

# reading block
rb = "\n".join(reading_lines)
m1 = re.search(r"marked (\S+) \[\S+, \S+\] \((\d+)/(\d+)\), unmarked (\S+) \[\S+, \S+\] \((\d+)/(\d+)\)", rb)
m2 = re.search(r"marked good ([\d.]+)% \[(\d+)%, (\d+)%\], bad ([\d.]+)% \[(\d+)%, (\d+)%\]; unmarked good ([\d.]+)%, bad ([\d.]+)% "
               r"\((\d+) approaches, (\d+) items\)", rb)
m3 = re.search(r"A (holds|no); B (holds|no); C (holds|no); D (holds|no)", rb)
m4 = re.search(r"reading: \*\*(.*?)\*\*", rb)
want_r = (f"{a_m[0]:.2f}", a_m[3], a_m[4], f"{a_u[0]:.2f}", a_u[3], a_u[4])
got_r = (m1.group(1), int(m1.group(2)), int(m1.group(3)), m1.group(4), int(m1.group(5)), int(m1.group(6)))
if got_r != want_r:
    mism.append(f"reading AUC: report {got_r} vs mine {want_r}")
want_r2 = (f"{rm['good']*100:.1f}", f"{rm['bad']*100:.1f}", f"{ru['good']*100:.1f}", f"{ru['bad']*100:.1f}", nap, len(dec))
got_r2 = (m2.group(1), m2.group(4), m2.group(7), m2.group(8), int(m2.group(9)), int(m2.group(10)))
if got_r2 != want_r2:
    mism.append(f"reading 3-8 forced: report {got_r2} vs mine {want_r2}")
if abs(int(m2.group(2)) / 100 - gb[0]) > 0.04 or abs(int(m2.group(3)) / 100 - gb[1]) > 0.04:
    brdiff.append(f"reading good bracket: report [{m2.group(2)}%, {m2.group(3)}%] vs mine [{gb[0]:.0%}, {gb[1]:.0%}]")
if abs(int(m2.group(5)) / 100 - bb[0]) > 0.04 or abs(int(m2.group(6)) / 100 - bb[1]) > 0.04:
    brdiff.append(f"reading bad bracket: report [{m2.group(5)}%, {m2.group(6)}%] vs mine [{bb[0]:.0%}, {bb[1]:.0%}]")
want_abcd = tuple("holds" if x else "no" for x in (A, Bc, C, D))
if m3.groups() != want_abcd:
    mism.append(f"A-D: report {m3.groups()} vs mine {want_abcd}")
if m4.group(1) != reading:
    mism.append(f"reading: report {m4.group(1)} vs mine {reading}")

# ----------------------------------------------------------------------------- print
print("== integrity")
for n in notes:
    print(" ", n)
print("\n== reading (mine)")
print(f"  AUC P(stay) <=1.5 vs 3-8: marked {a_m[0]:.4f} [{a_m[1]:.2f}, {a_m[2]:.2f}] ({a_m[3]}/{a_m[4]}), unmarked {a_u[0]:.4f} "
      f"[{a_u[1]:.2f}, {a_u[2]:.2f}]")
print(f"  3-8 forced: marked good {rm['good']:.4f} [{gb[0]:.3f}, {gb[1]:.3f}] bad {rm['bad']:.4f} [{bb[0]:.3f}, {bb[1]:.3f}]; "
      f"unmarked good {ru['good']:.4f} bad {ru['bad']:.4f}; diff {rm['good'] - ru['good']:+.4f} ({nap} ap, {nit} it)")
print(f"  A {A} B {Bc} C {C} D {D} -> {reading}")
for b in ("3-8", "8-15"):
    for rule in ("forced", "p0.5"):
        for src in ("m", "u"):
            r, na, ni = wrate(B[b], clef_fn(src, rule))
            print(f"  {b:5s} {rule:6s} {'marked' if src == 'm' else 'unmarked':8s} good {r['good']:.3f} bad {r['bad']:.3f} "
                  f"neutral {r['neutral']:.3f} stall {r['stall']:.3f} ({na} ap, {ni} it)")
print("\n== runner-summary claims")
print(f"  P(stay) marked: min within 1.5 = {min(pos):.4f}, max 3-8 = {max(neg):.4f}; P(yes): min within 1.5 = {min(posy):.4f}, "
      f"max 3-8 = {max(negy):.4f}; exact AUC P(yes) {auc_rank(posy, negy):.4f}, P(stay) {auc_rank(pos, neg):.4f}")
print(f"  'choice'==stay within 1.5: {argstay_pos}/{len(pos)} (argmax of 5: {argstay_pos5}); at 3-8: {argstay_neg}/{len(neg)}")
print(f"  Clef marked forced 3-8 good on the Gemini items: {clef_m_g[0]['good']:.3f} ({clef_m_g[1]} ap, {clef_m_g[2]} it)")
print(f"  P(stay) marked AUC within one target name (same text, so only the image differs): "
      + "; ".join(f"{t} {p}/{n} {a:.2f}" for t, p, n, a in sorted(within, key=lambda x: -(x[1] + x[2]))[:6]))
print(f"\n== report cells compared: {len(mine)} (+ headers, occlusion AUC lines, reading block)")
print(f"point mismatches: {len(mism)}")
for x in mism:
    print("  MISMATCH", x)
print(f"bootstrap brackets beyond 0.04 of mine: {len(brdiff)}")
for x in brdiff:
    print("  BRACKET", x)
print(f"integrity issues: {len(issues)}")
for x in issues:
    print("  ISSUE", x)
