#!/usr/bin/env python3
"""Render a test report from a Playwright JSON report or a JUnit XML file.

Stdlib only - no dependencies to install. Optional accelerator for the
test-reporting skill; the same parsing can be done inline by the agent.

Usage:
  python3 render_report.py --playwright test-results.json
  python3 render_report.py --junit junit.xml --framework "pytest"
  python3 render_report.py --playwright test-results.json --trend test-reports/
  python3 render_report.py --playwright test-results.json --slack-channel '#qa'
"""

import argparse
import datetime
import html
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict


# --------------------------------------------------------------------------
# Normalized model
# --------------------------------------------------------------------------

class TestRun:
    def __init__(self):
        self.date = datetime.date.today().isoformat()
        self.framework = "playwright"
        self.source = ""
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.flaky = 0
        self.duration_ms = 0
        self.failures = []        # {name, error, file, line, project}
        self.flakies = []         # {name, retries, file, project}
        self.unexpected_passes = []  # xfail tests that unexpectedly passed
        self.by_project = defaultdict(lambda: {"passed": 0, "failed": 0, "duration_ms": 0})
        self.case_ids = {}        # test name -> [case ids]
        self.notes = []

    @property
    def total(self):
        return self.passed + self.failed + self.skipped + self.flaky

    @property
    def pass_rate(self):
        return (100.0 * self.passed / self.total) if self.total else 0.0


# --------------------------------------------------------------------------
# Playwright JSON
# --------------------------------------------------------------------------

CASE_ID_RE = re.compile(r"C(\d+)")


def _count_tests(suites):
    """Yield every (spec, test) pair from a Playwright suites tree."""
    for suite in suites or []:
        for spec in suite.get("specs", []):
            for test in spec.get("tests", []):
                yield spec, test
        yield from _count_tests(suite.get("suites", []))


def parse_playwright_json(path):
    run = TestRun()
    run.framework = "playwright"
    run.source = path
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)

    # Defensive: every field is read via .get() because Playwright adds and
    # renames keys between minor versions. Prefer walked counts; fall back to
    # the stats block when the tree walk finds nothing.
    walked = 0
    for spec, test in _count_tests(data.get("suites", [])):
        walked += 1
        status = test.get("status", "expected")
        expected_status = test.get("expectedStatus", "passed")
        project = test.get("projectId") or test.get("projectName") or "default"
        title = spec.get("title", "<untitled>")
        results = test.get("results", [])

        # TestRail / case linkage lives in annotations - collect all of them.
        case_ids = []
        for ann in test.get("annotations", []):
            if ann.get("type") == "testrail":
                case_ids.extend(CASE_ID_RE.findall(ann.get("description", "")))
        if case_ids:
            run.case_ids[title] = case_ids

        if status == "skipped":
            run.skipped += 1
        elif status == "flaky":
            run.flaky += 1
            run.flakies.append({
                "name": title,
                "retries": max(len(results) - 1, 0),
                "file": spec.get("file", ""),
                "project": project,
            })
        elif status == "unexpected":
            # A test declared expectedStatus:'failed' that passed is an XPASS,
            # not a regression. Report it separately instead of crying wolf.
            if expected_status == "failed":
                run.unexpected_passes.append({"name": title, "file": spec.get("file", "")})
                run.passed += 1
            else:
                run.failed += 1
                last = results[-1] if results else {}
                err = last.get("error") or {}
                errs = last.get("errors") or []
                message = err.get("message") or (errs[0].get("message") if errs else "")
                run.failures.append({
                    "name": title,
                    "error": (message or "").strip().splitlines()[0][:300],
                    "file": spec.get("file", ""),
                    "line": spec.get("line", 0),
                    "project": project,
                })
        else:  # 'expected'
            run.passed += 1

        dur = 0
        for r in results:
            dur += r.get("duration", 0) or 0
        bucket = run.by_project[project]
        bucket["duration_ms"] += dur
        if status == "unexpected" and expected_status != "failed":
            bucket["failed"] += 1
        else:
            bucket["passed"] += 1

    if walked == 0:
        stats = data.get("stats", {})
        run.passed = stats.get("expected", 0)
        run.failed = stats.get("unexpected", 0)
        run.flaky = stats.get("flaky", 0)
        run.skipped = stats.get("skipped", 0)
        run.notes.append(
            "Suites tree was empty or unparseable; fell back to the stats block."
        )
        if stats.get("interrupted"):
            run.notes.append("Run was interrupted (Ctrl-C or global timeout).")

    run.duration_ms = data.get("stats", {}).get("duration", 0) or run.duration_ms
    if walked == 0 and not run.failures and data.get("errors"):
        for e in data.get("errors", []):
            run.failures.append({
                "name": "<fatal>",
                "error": (e.get("message") or "")[:300],
                "file": e.get("file", ""),
                "line": 0,
                "project": "n/a",
            })
        run.notes.append("Fatal errors (e.g. unloadable test files) are not counted in stats.")
    return run


# --------------------------------------------------------------------------
# JUnit XML - the lingua franca for non-Playwright suites
# --------------------------------------------------------------------------


def parse_junit_xml(path, framework="junit"):
    run = TestRun()
    run.framework = framework
    run.source = path
    tree = ET.parse(path)
    root = tree.getroot()

    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    if not suites:
        suites = list(root.findall(".//testsuite"))

    for suite in suites:
        for tc in suite.findall("testcase"):
            name = tc.get("name", "<untitled>")
            cls = tc.get("classname", "")
            label = f"{cls} :: {name}" if cls else name
            project = tc.get("project") or suite.get("name") or "default"
            dur = int((float(tc.get("time") or 0)) * 1000)
            run.by_project[project]["duration_ms"] += dur

            failure = tc.find("failure")
            error = tc.find("error")
            skipped = tc.find("skipped")

            if skipped is not None:
                run.skipped += 1
                run.by_project[project]["passed"] += 1
            elif failure is not None or error is not None:
                node = failure if failure is not None else error
                run.failed += 1
                msg = node.get("message") or (node.text or "").strip()
                run.failures.append({
                    "name": label,
                    "error": msg.splitlines()[0][:300] if msg else "",
                    "file": cls.replace(".", "/") + ".py" if cls else "",
                    "line": 0,
                    "project": project,
                })
                run.by_project[project]["failed"] += 1
            else:
                run.passed += 1
                run.by_project[project]["passed"] += 1

    for bucket in run.by_project.values():
        run.duration_ms += bucket["duration_ms"]

    # JUnit cannot represent flakiness - say so rather than implying zero flaky.
    run.notes.append(
        "JUnit XML has no flaky concept; flaky count is necessarily 0. "
        "Use the framework's own reporter to detect retried-then-passed tests."
    )
    return run


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


def _fmt_duration(ms):
    if not ms:
        return "0s"
    seconds = ms / 1000.0
    if seconds < 60:
        return f"{seconds:.1f}s"
    return f"{int(seconds // 60)}m {seconds % 60:.1f}s"


def render_markdown(run):
    lines = []
    lines.append(f"# Test Results - {run.date}")
    lines.append("")
    lines.append(f"_Framework: {run.framework} | Source: {run.source}_")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Passed: **{run.passed}**")
    lines.append(f"- Failed: **{run.failed}**")
    lines.append(f"- Skipped: {run.skipped}")
    lines.append(f"- Flaky: {run.flaky}")
    if run.unexpected_passes:
        lines.append(f"- Unexpected passes (xfail): {len(run.unexpected_passes)}")
    lines.append(f"- Total: {run.total}")
    lines.append(f"- Duration: {_fmt_duration(run.duration_ms)}")
    lines.append("")

    if run.failures:
        lines.append("## Failed Tests")
        lines.append("| Test | Error | File |")
        lines.append("|---|---|---|")
        for f in run.failures:
            esc = (f["error"] or "").replace("|", "\\|").replace("\n", " ")
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            lines.append(f"| {f['name']} | {esc} | {loc} |")
        lines.append("")

    if run.flakies:
        lines.append("## Flaky Tests")
        lines.append("| Test | Retries | File |")
        lines.append("|---|---|---|")
        for f in run.flakies:
            lines.append(f"| {f['name']} | {f['retries']} | {f['file']} |")
        lines.append("")

    if len(run.by_project) > 1:
        lines.append("## By Project")
        lines.append("| Project | Passed | Failed | Duration |")
        lines.append("|---|---|---|---|")
        for name, b in sorted(run.by_project.items()):
            lines.append(
                f"| {name} | {b['passed']} | {b['failed']} | {_fmt_duration(b['duration_ms'])} |"
            )
        lines.append("")

    if run.case_ids:
        lines.append(f"## Case linkage ({len(run.case_ids)} tests mapped)")
        for name, ids in list(run.case_ids.items())[:20]:
            lines.append(f"- {name} -> {', '.join('C' + i for i in ids)}")
        lines.append("")

    for note in run.notes:
        lines.append(f"> Note: {note}")
    if run.notes:
        lines.append("")

    if run.failed:
        lines.append("## Next action")
        lines.append(f"Fix the {run.failed} failing test(s) above; start with the first listed.")
    elif run.flakies:
        lines.append("## Next action")
        lines.append(
            f"Suite is green but {len(run.flakies)} test(s) are flaky - quarantine or harden "
            "them before they mask a real regression."
        )
    else:
        lines.append("## Next action")
        lines.append("All green. Nothing to fix.")
    lines.append("")
    return "\n".join(lines)


def render_slack(run, max_failures=3):
    """External-sink summary. Deliberately lossy: full errors stay in the
    markdown report, not in a shared channel."""
    text = (
        f"Test Results [{run.framework}]: "
        f"pass {run.passed} | fail {run.failed} | skip {run.skipped} | "
        f"flaky {run.flaky} | {_fmt_duration(run.duration_ms)}"
    )
    if run.failures:
        text += "\n" + "\n".join(
            f"- {f['name']} ({f['file']}:{f['line']})" for f in run.failures[:max_failures]
        )
        if len(run.failures) > max_failures:
            text += f"\n(+{len(run.failures) - max_failures} more - see the full report)"
    return text


# --------------------------------------------------------------------------
# Trend
# --------------------------------------------------------------------------


def append_history(history_path, run):
    """Append one JSON line per run. The skill creates its own history - it
    never assumes some other process made test-reports/ exist."""
    os.makedirs(os.path.dirname(history_path), exist_ok=True)
    record = {
        "date": run.date,
        "framework": run.framework,
        "passed": run.passed,
        "failed": run.failed,
        "skipped": run.skipped,
        "flaky": run.flaky,
        "total": run.total,
        "duration_ms": run.duration_ms,
    }
    with open(history_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    return record


def read_history(history_path):
    if not os.path.exists(history_path):
        return []
    out = []
    with open(history_path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def render_trend(run, history):
    """Compare this run against the previous entry in the history."""
    prior = [h for h in history if h.get("date") != run.date]
    if not prior:
        return ""
    prev = prior[-1]
    lines = ["## Trend (vs previous run)", ""]

    def delta(field):
        old, new = prev.get(field, 0), getattr(run, field)
        if old == new:
            return f"{new} (no change)"
        return f"{old} -> {new} ({'+' if new > old else ''}{new - old})"

    lines.append(f"- Pass rate: {prev.get('passed', 0) / max(prev.get('total', 1), 1) * 100:.1f}% "
                 f"-> {run.pass_rate:.1f}%")
    lines.append(f"- Failed: {delta('failed')}")
    lines.append(f"- Flaky: {delta('flaky')}")
    lines.append(f"- Skipped: {delta('skipped')}")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--playwright", metavar="FILE", help="Playwright JSON report")
    src.add_argument("--junit", metavar="FILE", help="JUnit XML report")
    ap.add_argument("--framework", default=None,
                    help="framework label for --junit (pytest, jest, vitest, go test...)")
    ap.add_argument("--out", default=None, help="markdown output path")
    ap.add_argument("--trend", default=None,
                    help="test-reports/ dir; enables trend analysis and history")
    ap.add_argument("--slack-channel", default=None,
                    help="print a lossy Slack-ready summary instead of writing it")
    args = ap.parse_args(argv)

    if args.playwright:
        run = parse_playwright_json(args.playwright)
    else:
        run = parse_junit_xml(args.junit, args.framework or "junit")

    body = render_markdown(run)
    if args.trend:
        history_path = os.path.join(args.trend, "trend.jsonl")
        body = render_trend(run, read_history(history_path)) + body
        append_history(history_path, run)

    if args.slack_channel:
        print(f"To {args.slack_channel}:")
        print(render_slack(run))
        print("\n(full markdown report follows; do not paste error bodies into the channel)\n")

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(body)
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(body)

    return 1 if run.failed else 0


if __name__ == "__main__":
    sys.exit(main())
