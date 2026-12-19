#!/usr/bin/env python3
"""board_memory.py — memory tree maintenance for the board-meeting-protocol skill.

Commands:
  init [path]      Scaffold the memory/board-meetings tree with stub files.
  archive [path]   Move raw transcripts older than --days (default 90) to archive/YYYY/.
  health [path]    Append a meeting-health score row to meeting-health.md.

The 30-minute inactivity timer and the 90-day archival rule are CONVENTIONS.
Nothing runs them in the background -- both require a human or scheduler to
invoke this script. See SKILL.md "Confidence & unverified claims".
"""
from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
from pathlib import Path

STUB_DECISIONS = """# Layer 2 — Founder-Approved Decisions

Only decisions that survived the Phase 5 founder gate land here. Phase 1 of the
next board meeting loads THIS FILE ONLY -- never the raw transcripts.

Entries flagged `[DO_NOT_RESURFACE]` are closed markers ("considered and
rejected on [DATE]"), not live options.
"""

STUB_HEALTH = """# Meeting Health Log

One row per board meeting. Bands below are heuristics, not benchmarked
thresholds -- recalibrate against your own history.

| Date | Topic | Roles | Decisions | Action items | Overrides | Conflicts surfaced | Notes |
|------|-------|-------|-----------|--------------|-----------|--------------------|-------|
"""

STUB_CONTEXT = """# Company Context

Facts, constraints, and standing financial/operating realities that every
board meeting loads in Phase 1. Keep bias out of here -- a one-sided context
file quietly manufactures groupthink.
"""


def root(path: str | None) -> Path:
    return Path(path or ".").resolve()


def cmd_init(args: argparse.Namespace) -> int:
    r = root(args.path)
    meetings = r / "memory" / "board-meetings"
    (meetings / "archive").mkdir(parents=True, exist_ok=True)

    stubs = {
        meetings / "decisions.md": STUB_DECISIONS,
        meetings / "meeting-health.md": STUB_HEALTH,
        r / "memory" / "company-context.md": STUB_CONTEXT,
    }
    created = []
    for target, body in stubs.items():
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        created.append(str(target.relative_to(r)))
    print(f"tree ready at {meetings}")
    for c in created:
        print(f"  created {c}")
    if not created:
        print("  (all stubs already present)")
    return 0


def cmd_archive(args: argparse.Namespace) -> int:
    r = root(args.path)
    meetings = r / "memory" / "board-meetings"
    if not meetings.is_dir():
        print(f"no memory tree at {meetings} -- run `init` first", file=sys.stderr)
        return 1

    cutoff = dt.date.today() - dt.timedelta(days=args.days)
    moved: list[str] = []

    for f in sorted(meetings.glob("????-??-??-raw.md")):
        try:
            d = dt.date.fromisoformat(f.name[:10])
        except ValueError:
            continue
        if d > cutoff:
            continue
        dest_dir = meetings / "archive" / str(d.year)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f.name
        if dest.exists():
            print(f"  skip {f.name} (already archived)")
            continue
        shutil.move(str(f), str(dest))
        moved.append(str(dest.relative_to(r)))

    print(f"archived {len(moved)} raw transcript(s) older than {args.days} days")
    for m in moved:
        print(f"  {m}")
    return 0


def cmd_health(args: argparse.Namespace) -> int:
    r = root(args.path)
    log = r / "memory" / "board-meetings" / "meeting-health.md"
    if not log.is_file():
        print(f"no {log} -- run `init` first", file=sys.stderr)
        return 1

    date = args.date or dt.date.today().isoformat()
    row = (
        f"| {date} | {args.topic} | {args.roles} | {args.decisions} | "
        f"{args.actions} | {args.overrides} | {args.conflicts} | {args.notes} |"
    )
    with log.open("a", encoding="utf-8") as fh:
        fh.write(row + "\n")
    print(f"appended health row for {date}")

    bands = {
        "actions": (3, 7),
        "overrides": (0, 2),
        "conflicts": (1, 99),
    }
    flags = []
    if not (bands["actions"][0] <= args.actions <= bands["actions"][1]):
        flags.append(f"action items {args.actions} outside healthy 3-7 band")
    if not (bands["overrides"][0] <= args.overrides <= bands["overrides"][1]):
        flags.append(f"{args.overrides} overrides (>5 suggests context mismatch)")
    if args.conflicts < bands["conflicts"][0]:
        flags.append("0 conflicts surfaced -- Phase 2 isolation may be broken")
    if flags:
        print("flags: " + "; ".join(flags))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("init", help="scaffold the memory tree")
    i.add_argument("path", nargs="?", default=".")
    i.set_defaults(func=cmd_init)

    a = sub.add_parser("archive", help="age raw transcripts into archive/YYYY/")
    a.add_argument("path", nargs="?", default=".")
    a.add_argument("--days", type=int, default=90)
    a.set_defaults(func=cmd_archive)

    h = sub.add_parser("health", help="append a meeting-health score row")
    h.add_argument("path", nargs="?", default=".")
    h.add_argument("--date", default=None)
    h.add_argument("--topic", required=True)
    h.add_argument("--roles", type=int, required=True)
    h.add_argument("--decisions", type=int, required=True)
    h.add_argument("--actions", type=int, required=True)
    h.add_argument("--overrides", type=int, default=0)
    h.add_argument("--conflicts", type=int, default=0)
    h.add_argument("--notes", default="")
    h.set_defaults(func=cmd_health)
    return p


if __name__ == "__main__":
    args = build_parser().parse_args()
    sys.exit(args.func(args))
