"""Collects every PLE dev run into one CSV for the writeup's tables and figures.

Usage: python3 summarize_runs.py [RUNS_DIR] [OUT_CSV]
  RUNS_DIR defaults to ../../ple/runs, OUT_CSV to ../results/runs.csv (both relative to this file).

One row per (run, task): score, status, runtime, tokens, cache share, and an
estimated cost. Costs use first-party list prices per 1M tokens. In runs with caching,
uncached input is billed at the cache-write rate as an upper bound, because
results.json does not split cache writes from plain input.
"""

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "ple", "runs")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "results", "runs.csv")

# $ per 1M tokens: base input, cache write (5-minute), cache read, output
PRICES = {
    "claude-opus-5-5": (4.00, 5.00, 0.20, 20.00),
    "claude-sonnet-5-5": (2.00, 2.50, 0.10, 10.00),
    "claude-haiku-5-5": (0.10, 0.125, 0.01, 0.50),
}

# Human labels for the configurations compared in the writeup, keyed by run folder.
LABELS = {
    "plan-verify-20261202-205813": "baseline (OpenAI-compat, max effort)",
    "plan-verify-20261202-225604": "+ compaction",
    "plan-verify-20261203-000409": "native API + caching, high effort",
    "plan-verify-20261203-011255": "native API + caching, high effort",
}


def price(model):
  name = model.split("/")[-1]
  return PRICES.get(name)


def main():
  rows = []
  for run in sorted(os.listdir(RUNS)):
    path = os.path.join(RUNS, run, "results.json")
    if not os.path.exists(path):
      continue
    r = json.load(open(path))
    p = price(r.get("model", ""))
    for t in r.get("tasks", []):
      tok = t.get("tokens") or {}
      inp, cached, out = tok.get("input", 0), tok.get("cache", 0) or 0, tok.get("output", 0)
      cost = None
      if p and tok:
        # with caching on, uncached input may be cache writes: bill it at the write rate
        fresh = p[1] if cached else p[0]
        cost = ((inp - cached) * fresh + cached * p[2] + out * p[3]) / 1e6
      rows.append({
          "run": run,
          "config": LABELS.get(run, ""),
          "model": r.get("model", ""),
          "task": t["id"],
          "score": t.get("score"),
          "measured": t.get("measured"),
          "status": t.get("status"),
          "minutes": round((t.get("seconds") or 0) / 60, 1),
          "input_tokens": inp,
          "cached_tokens": cached,
          "cache_share": round(cached / inp, 3) if inp else None,
          "output_tokens": out,
          "est_cost_usd": round(cost, 2) if cost is not None else None,
      })
  os.makedirs(os.path.dirname(OUT), exist_ok=True)
  with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["run"])
    w.writeheader()
    w.writerows(rows)
  for row in rows:
    print(f"{row['run']:32} {row['task']:26} score={row['score']} cost=${row['est_cost_usd']} "
          f"cache={row['cache_share']} {row['status'][:40]}")
  print(f"\n{len(rows)} rows -> {OUT}")


if __name__ == "__main__":
  main()
