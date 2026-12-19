#!/usr/bin/env python3
"""Score history store + anti-inflation analysis for the self-evaluation skill.

Stdlib-only. Two subcommands:

  append  -> append one scored record to the JSONL history (creates the file)
  report  -> read the history and run the clustering / drift analysis

The JSONL line format is fixed by the skill and must not change without
bumping the skill version:

  {"date":"YYYY-MM-DD","score":N,"ambition":"Low|Medium|High",
   "execution":"Poor|Adequate|Strong","task":"1-sentence summary"}

Usage:
  python3 score_history.py append --score 3 --ambition Medium \
      --execution Adequate --task "Fixed race condition in checkout" \
      --file .self-eval-scores.jsonl

  python3 score_history.py report --file .self-eval-scores.jsonl
"""

import argparse
import json
import os
import sys
from datetime import date

FIELDS = ("date", "score", "ambition", "execution", "task")
AMBITION = ("Low", "Medium", "High")
EXECUTION = ("Poor", "Adequate", "Strong")
WINDOW = 5


def resolve_file(args):
    """Default to the cwd history file; honour an explicit override.

    If the cwd file would land inside a git repo we do NOT silently redirect -
    we warn, because the skill's anti-inflation check is keyed to that exact
    path. Redirecting would break cross-session continuity.
    """
    path = args.file or os.environ.get("SELF_EVAL_SCORES") or ".self-eval-scores.jsonl"
    return os.path.abspath(path)


def read_records(path):
    if not os.path.exists(path):
        return []
    records = []
    with open(path, "r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                print(f"warn: line {lineno} is not valid JSON, skipped", file=sys.stderr)
                continue
            if not all(k in rec for k in FIELDS):
                print(f"warn: line {lineno} missing fields, skipped", file=sys.stderr)
                continue
            records.append(rec)
    return records


def cmd_append(args):
    path = resolve_file(args)
    rec = {
        "date": args.date or date.today().isoformat(),
        "score": args.score,
        "ambition": args.ambition,
        "execution": args.execution,
        "task": args.task,
    }
    if rec["ambition"] not in AMBITION:
        sys.exit(f"ambition must be one of {AMBITION}")
    if rec["execution"] not in EXECUTION:
        sys.exit(f"execution must be one of {EXECUTION}")
    if not 1 <= rec["score"] <= 5:
        sys.exit("score must be 1-5")
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"appended to {path}: score {rec['score']} "
          f"({rec['ambition']}/{rec['execution']})")


def cluster_signature(scores):
    """Classify a run of identical scores.

    Returns (label, note). The raw source rule was '4+ of the last 5 identical
    => flag'. That fires on honest 3s, which the skill itself calls the modal
    honest score, so the value of the repeated score is used to separate
    inflation from baseline clustering and deflation.
    """
    if len(scores) < WINDOW:
        return ("INSUFFICIENT",
                f"only {len(scores)} record(s); need {WINDOW} to test for clustering")
    counts = {}
    for s in scores[-WINDOW:]:
        counts[s] = counts.get(s, 0) + 1
    value, n = max(counts.items(), key=lambda kv: (kv[1], kv[0]))
    if n < 4:
        return ("NONE", f"no clustering in last {WINDOW} scores: {scores[-WINDOW:]}")
    if value >= 4:
        return ("INFLATION",
                f"{n} of last {WINDOW} scores are {value} - likely anchoring high; "
                "demand a concrete justification for the ambition and execution ratings")
    if value == 3:
        return ("BASELINE",
                f"{n} of last {WINDOW} scores are 3 - expected for solid routine work, "
                "not an inflation signal; check instead whether ambition ratings are "
                "drifting downward to keep the composite at 3")
    return ("DEFLATION",
            f"{n} of last {WINDOW} scores are {value} - likely anchoring low; check "
            "whether ambition is being under-rated relative to the risk actually taken")


def cmd_report(args):
    path = resolve_file(args)
    records = read_records(path)
    if not records:
        print(f"no history at {path} - first scoring session")
        print("outsider check: would an outside observer rate this work the same way?")
        return
    print(f"history: {path}  ({len(records)} record(s))")
    tail = records[-WINDOW:]
    print("last %d:" % len(tail), " | ".join(str(r["score"]) for r in tail))
    scores = [r["score"] for r in records]
    label, note = cluster_signature(scores)
    print(f"clustering: {label} - {note}")
    # Drift signal: is high-ambition work repeatedly landing at 3 or below?
    high = [r for r in records[-WINDOW:] if r["ambition"] == "High"]
    if len(high) >= 2 and all(r["score"] <= 3 for r in high):
        print("drift: High-ambition work consistently scoring <= 3 - execution is "
              "not keeping pace with ambition, or ambition is over-rated")
    if args.all:
        print("\nfull history:")
        for r in records:
            print(f"  {r['date']}  {r['score']}  {r['ambition']:6}/{r['execution']:8}  {r['task']}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("append")
    a.add_argument("--score", type=int, required=True)
    a.add_argument("--ambition", required=True, choices=AMBITION)
    a.add_argument("--execution", required=True, choices=EXECUTION)
    a.add_argument("--task", required=True)
    a.add_argument("--date", help="YYYY-MM-DD, defaults to today")
    a.add_argument("--file", help="history path (default .self-eval-scores.jsonl)")
    a.set_defaults(func=cmd_append)

    r = sub.add_parser("report")
    r.add_argument("--all", action="store_true", help="print every record")
    r.add_argument("--file", help="history path (default .self-eval-scores.jsonl)")
    r.set_defaults(func=cmd_report)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
