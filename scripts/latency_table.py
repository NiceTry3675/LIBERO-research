#!/usr/bin/env python3
"""Call latency of Gemini (planner turns) and Clef, from the stored records. No model calls.

Gemini: every answered call in the runs' transport.jsonl, by task set and service tier. Flex requests wait in a
low-priority queue, so flex and standard are never pooled. Interrupted attempts are included (a call is a call).
Clef: every cached answer under outputs/analysis (Workers AI, sent in batches of 6-8 parallel requests; the network
round trip is included, retries and their waits are not). Rows written before 2026-12-22 carry no time or model.

    uv run python scripts/latency_table.py [--root outputs]
"""
from __future__ import annotations

import argparse
import collections
import json
import statistics
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
SETS = {"10-task baseline": ("robotwin", "robotwin2"), "8-task baseline": ("rt8a", "rt8b", "rt8c")}


def rows(path: Path):
    with open(path) as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def stats(values: list[float]) -> str:
    v = sorted(values)
    return (f"{len(v):6d} | {statistics.median(v):6.2f} | {statistics.fmean(v):6.2f} | "
            f"{v[min(len(v) - 1, int(0.9 * len(v)))]:6.2f}")


def gemini(root: Path) -> dict:
    out = collections.defaultdict(list)
    for name, sessions in SETS.items():
        for session in sessions:
            for path in sorted((root/"robodawn_colab"/session/"robodawn").glob("gemini_flash_*/*/shard_*/transport.jsonl")):
                for r in rows(path):
                    if r.get("status") == 200:
                        out[(name, r["tier"])].append(r["seconds"])
    return out


def clef(root: Path) -> dict:
    out = {}
    for path in sorted((root/"analysis").glob("*/*.jsonl")):
        if not (path.name.startswith("cache") or path.name == "clef_responses.jsonl"):
            continue
        v = [r["result"]["latency"] for r in rows(path) if "latency" in (r.get("result") or {})]
        if v:
            out[path.relative_to(root/"analysis").as_posix()] = v
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=PROJECT/"outputs")
    args = ap.parse_args()
    head = "| calls | median s | mean s | p90 s |\n"
    print("| Gemini 3.8 Flash, per planner turn | tier " + head + "|---|---|---:|---:|---:|---:|")
    for (name, tier), v in gemini(args.root).items():
        print(f"| {name} | {tier} | {stats(v)} |")
    files = clef(args.root)
    print("\n| Clef, per call " + head + "|---|---:|---:|---:|---:|")
    for name, v in files.items():
        print(f"| {name} | {stats(v)} |")
    if files:
        print(f"| all | {stats([x for v in files.values() for x in v])} |")


if __name__ == "__main__":
    main()
