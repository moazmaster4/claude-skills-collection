#!/usr/bin/env python3
"""
calendar_audit.py — CEO Calendar Audit for Founders

Categorizes a 4-week calendar export into the founder calendar-audit categories,
computes percentages against targets, and prints red flags. Operationalizes
Mode 3 of the founder-leadership-coaching skill.

Categories and targets (see references/founder-toolkit.md section 9):
    Strategy   20-25%      People     20-25%
    External   20%         Execution  15%
    Admin      < 15%       Recovery   10-15%

Usage:
    python calendar_audit.py                      # Runs with bundled sample data
    python calendar_audit.py --input cal.json     # Custom data
    python calendar_audit.py --format json        # Machine-readable output
    python calendar_audit.py --weeks 4            # Expected weeks in the data (default 4)

Input format (calendar.json) -- a list of events:
    [
      {"title": "Board prep",          "category": "strategy",
       "start": "2026-08-03T09:00:00", "end": "2026-08-03T11:00:00"},
      ...
    ]

Categories are matched case-insensitively against these keys:
    strategy, people, external, execution, admin, recovery
Unknown categories are reported as "uncategorized" and counted as execution by default
(override with --unknown <category>) so the audit never silently drops time.

Red flags (Conflict C4 applies -- these are calendar-priority flags, not energy flags):
    Admin      > 20%   coordinator, not a CEO -- fix your systems
    Execution  > 30%   still an IC -- build the team
    People     < 10%   the team is running on empty
    Recovery   absent  running on adrenaline; ends badly
    Strategy   < 10%   running the company, not leading it
"""

import argparse
import json
import sys
from datetime import datetime
from typing import Any

# ---------------------------------------------------------------------------
# Audit definition
# ---------------------------------------------------------------------------

CATEGORIES: dict[str, dict[str, Any]] = {
    "strategy":  {"target": (20, 25), "label": "Strategy",  "desc": "Thinking, planning, direction-setting"},
    "people":    {"target": (20, 25), "label": "People",    "desc": "1:1s, coaching, recruiting"},
    "external":  {"target": (20, 20), "label": "External",  "desc": "Customers, investors, partners"},
    "execution": {"target": (0, 15),  "label": "Execution", "desc": "Direct work, decisions"},
    "admin":     {"target": (0, 15),  "label": "Admin",     "desc": "Email, scheduling, overhead"},
    "recovery":  {"target": (10, 15), "label": "Recovery",  "desc": "Exercise, meals, thinking"},
}

ORDER = ["strategy", "people", "external", "execution", "admin", "recovery"]

# Only Admin has a hard "less than" cap treated as a flag; the others are ranges.
FLAG_IF_ABOVE = {"admin": 20, "execution": 30}
FLAG_IF_BELOW = {"people": 10, "strategy": 10}


def parse_dt(value: str) -> datetime:
    """Parse an ISO-8601 datetime, accepting a trailing Z."""
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def hours(start: str, end: str) -> float:
    """Hours between two ISO datetimes, clamped to non-negative."""
    delta = parse_dt(end) - parse_dt(start)
    return max(delta.total_seconds() / 3600.0, 0.0)


def categorize(event: dict[str, Any]) -> str:
    """Resolve an event's category key, normalizing synonyms."""
    raw = event.get("category") or event.get("cat") or ""
    key = str(raw).strip().lower()
    aliases = {
        "strategic": "strategy", "planning": "strategy", "thinking": "strategy",
        "1:1": "people", "1on1": "people", "one-on-one": "people", "recruiting": "people",
        "hiring": "people", "coaching": "people",
        "customer": "external", "investor": "external", "partner": "external", "sales": "external",
        "work": "execution", "ic": "execution", "build": "execution", "decision": "execution",
        "email": "admin", "slack": "admin", "scheduling": "admin", "overhead": "admin",
        "exercise": "recovery", "lunch": "recovery", "meal": "recovery", "break": "recovery",
        "gym": "recovery",
    }
    return aliases.get(key, key if key in CATEGORIES else "uncategorized")


def audit(events: list[dict[str, Any]], weeks: int = 4, unknown_as: str = "execution") -> dict[str, Any]:
    """Aggregate events into category hours, percentages, and red flags."""
    totals: dict[str, float] = {c: 0.0 for c in ORDER}
    totals["uncategorized"] = 0.0
    skipped = 0

    for event in events:
        if "start" not in event or "end" not in event:
            skipped += 1
            continue
        cat = categorize(event)
        if cat == "uncategorized":
            cat = unknown_as if unknown_as in CATEGORIES else "execution"
            totals["uncategorized"] += hours(event["start"], event["end"])
        totals[cat] += hours(event["start"], event["end"])

    total_work = sum(totals[c] for c in ORDER)
    # Denominator is the audit window, not calendar hours: a 4-week week
    # baseline of 40 h/week keeps percentages comparable across partial data.
    baseline = weeks * 40.0
    denominator = total_work if total_work > 0 else 1.0
    baseline_pct = (total_work / baseline * 100.0) if baseline > 0 else 0.0

    rows = []
    for cat in ORDER:
        h = totals[cat]
        pct = h / denominator * 100.0
        low, high = CATEGORIES[cat]["target"]
        status = "ok"
        if cat in FLAG_IF_ABOVE and pct > FLAG_IF_ABOVE[cat]:
            status = "over"
        elif cat in FLAG_IF_BELOW and pct < FLAG_IF_BELOW[cat]:
            status = "under"
        elif not (low <= pct <= high):
            status = "outside-range"
        rows.append({
            "category": cat,
            "label": CATEGORIES[cat]["label"],
            "description": CATEGORIES[cat]["desc"],
            "hours": round(h, 2),
            "percent": round(pct, 1),
            "target": f"{low}%" if low == high else f"{low}-{high}%",
            "status": status,
        })

    flags = red_flags(rows, totals, denominator)

    return {
        "weeks": weeks,
        "audited_hours": round(total_work, 2),
        "baseline_hours_40_per_week": round(baseline, 1),
        "coverage_percent_of_baseline": round(baseline_pct, 1),
        "categories": rows,
        "red_flags": flags,
        "uncategorized_hours": round(totals["uncategorized"], 2),
        "skipped_events": skipped,
    }


def red_flags(rows: list[dict[str, Any]], totals: dict[str, float], denominator: float) -> list[str]:
    flags: list[str] = []
    by_cat = {r["category"]: r for r in rows}

    if by_cat["admin"]["percent"] > 20:
        flags.append(
            f"Admin {by_cat['admin']['percent']}% (>20%): coordinator, not a CEO. Fix your systems.")
    if by_cat["execution"]["percent"] > 30:
        flags.append(
            f"Execution {by_cat['execution']['percent']}% (>30%): still an IC. Build the team.")
    if by_cat["people"]["percent"] < 10:
        flags.append(
            f"People {by_cat['people']['percent']}% (<10%): the team is running on empty. "
            "They need more of you.")
    if by_cat["strategy"]["percent"] < 10:
        flags.append(
            f"Strategy {by_cat['strategy']['percent']}% (<10%): running the company, not leading it.")
    if totals["recovery"] <= 0:
        flags.append("No recovery blocks at all: running on adrenaline. It ends badly.")

    if totals["uncategorized"] / denominator * 100.0 > 10:
        flags.append(
            f"Uncategorized time is {totals['uncategorized'] / denominator * 100.0:.0f}% of the "
            "calendar -- label the events before trusting these numbers.")
    return flags


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def render_text(result: dict[str, Any]) -> str:
    out: list[str] = []
    out.append("=" * 72)
    out.append("CEO CALENDAR AUDIT")
    out.append("=" * 72)
    out.append(f"Weeks in window:        {result['weeks']}")
    out.append(f"Audited hours:          {result['audited_hours']} h")
    out.append(f"Coverage of 40h/wk:     {result['coverage_percent_of_baseline']}%")
    out.append("")
    out.append(f"{'Category':<11}{'Hours':>8}{'%':>8}{'Target':>10}  Status")
    out.append("-" * 72)
    for row in result["categories"]:
        out.append(
            f"{row['label']:<11}{row['hours']:>8.1f}{row['percent']:>7.1f}%"
            f"{row['target']:>10}  {row['status']}"
        )
    out.append("-" * 72)
    out.append("")
    out.append("RED FLAGS")
    out.append("-" * 72)
    if not result["red_flags"]:
        out.append("None. Every category is inside its target band.")
    else:
        for i, flag in enumerate(result["red_flags"], 1):
            out.append(f"{i}. {flag}")
    out.append("")
    out.append(
        "Calendar categories measure priorities, not energy. Run the energy audit in\n"
        "references/founder-toolkit.md section 2 for the sustainability dimension.")
    out.append("=" * 72)
    return "\n".join(out)


def sample_events() -> list[dict[str, Any]]:
    """A deliberately unbalanced 4-week calendar for demonstration."""
    day = "2026-08-0{}T{:02d}:{:02d}:00"
    events: list[dict[str, Any]] = []

    def add(d: int, sh: int, sm: int, eh: int, em: int, cat: str, title: str) -> None:
        events.append({
            "title": title,
            "category": cat,
            "start": day.format(d, sh, sm),
            "end": day.format(d, eh, em),
        })

    # 4 weeks x 5 days. Strategy is starved, admin and execution bloated.
    for d in range(1, 6):
        add(d, 8, 0, 8, 30, "admin", "Inbox triage")
        add(d, 8, 30, 10, 0, "execution", "Pull the report together")
        add(d, 10, 0, 10, 30, "admin", "Scheduling ping-pong")
        add(d, 10, 30, 11, 30, "people", "1:1")
        add(d, 11, 30, 12, 0, "execution", "Unblock the ticket")
        add(d, 13, 0, 14, 0, "external", "Customer call")
        add(d, 14, 0, 15, 0, "execution", "Review the work and redo half of it")
        add(d, 15, 0, 16, 0, "admin", "Status email round-trip")
        add(d, 16, 0, 17, 0, "execution", "Do the thing the IC should have done")
        if d % 3 == 0:
            add(d, 17, 0, 17, 30, "strategy", "Quarterly thinking (only when it survives)")
    return events


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="CEO calendar audit for founders (Mode 3 of founder-leadership-coaching).")
    parser.add_argument("--input", help="Path to a calendar JSON file.")
    parser.add_argument("--format", choices=["text", "json"], default="text",
                        help="Output format (default: text).")
    parser.add_argument("--weeks", type=int, default=4,
                        help="Expected weeks of data, for the 40h/week coverage baseline.")
    parser.add_argument("--unknown", choices=list(CATEGORIES), default="execution",
                        help="Bucket to absorb uncategorized time (default: execution).")
    args = parser.parse_args(argv)

    events: list[dict[str, Any]]
    if args.input:
        try:
            with open(args.input, encoding="utf-8") as handle:
                events = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: could not read {args.input}: {exc}", file=sys.stderr)
            return 1
    else:
        events = sample_events()

    if not isinstance(events, list):
        print("error: input must be a JSON array of events", file=sys.stderr)
        return 1

    result = audit(events, weeks=args.weeks, unknown_as=args.unknown)
    if result["skipped_events"]:
        print(f"warning: {result['skipped_events']} event(s) lacked start/end and were skipped.",
              file=sys.stderr)

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        if not args.input:
            print("(sample data: one illustrative week, not a full 4-week window --\n"
                  " the coverage line below shows the gap. Pass --input for a real audit.)\n")
        print(render_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
