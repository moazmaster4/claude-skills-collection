#!/usr/bin/env python3
"""
Technology Stack Evaluation - Command Line Interface.

Thin CLI wrapper over the analyzer library. The analyzer modules
(*_analyzer.py, *_calculator.py, stack_comparator.py) are import-only
libraries with no __main__ block; this file is the single entry point that
makes every documented invocation actually run.

Usage:
  python3 scripts/evaluate.py compare    --input assets/sample_input_structured.json
  python3 scripts/evaluate.py compare    --text "Compare React vs Vue for a SaaS dashboard"
  python3 scripts/evaluate.py tco        --input assets/sample_input_tco.json [--years 5]
  python3 scripts/evaluate.py ecosystem  --input ecosystem.json
  python3 scripts/evaluate.py migration  --from "Angular.js 1.x" --to react --loc 50000 --components 200 --team 6
  python3 scripts/evaluate.py security   --input security.json --compliance SOC2,GDPR
  python3 scripts/evaluate.py report     --input report_data.json [--context desktop|cli]

Inputs may be JSON or the simplified YAML dialect understood by
FormatDetector. Natural language goes through FormatDetector first; note
that it extracts names/priorities only, so category scores default to 50
unless supplied - see SKILL.md "Score provenance".
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from stack_comparator import StackComparator          # noqa: E402
from tco_calculator import TCOCalculator              # noqa: E402
from ecosystem_analyzer import EcosystemAnalyzer      # noqa: E402
from security_assessor import SecurityAssessor        # noqa: E402
from migration_analyzer import MigrationAnalyzer      # noqa: E402
from format_detector import FormatDetector            # noqa: E402
from report_generator import ReportGenerator          # noqa: E402


def _adapt_for_report(data: dict) -> dict:
    """
    Normalize analyzer output into the schema ReportGenerator expects.

    The analyzers emit 'technologies' as a {name: metrics} dict and
    'recommendation' as a bare string with a top-level 'confidence' float;
    ReportGenerator wants 'technologies' as a list of names and
    'recommendation' as {'text', 'confidence', 'pros', 'cons'}. Without this
    adapter the two halves of the library cannot be connected.
    """
    out = dict(data)
    techs = data.get("technologies")
    if isinstance(techs, dict):
        out["technologies"] = list(techs.keys())
        rec_name = data.get("recommendation")
        if isinstance(rec_name, str) and rec_name in techs:
            winner = techs[rec_name]
            labels = {"performance": "performance", "scalability": "scalability",
                      "developer_experience": "developer experience",
                      "ecosystem": "ecosystem", "learning_curve": "learning curve",
                      "documentation": "documentation", "community_support": "community",
                      "enterprise_readiness": "enterprise readiness"}
            pros = [f"Strong {labels.get(k, k.replace('_', ' '))} ({winner['category_scores'][k]:.0f}/100)"
                    for k in winner.get("strengths", [])[:3]
                    if k in winner.get("category_scores", {})]
            cons = [f"Weak {labels.get(k, k.replace('_', ' '))} ({winner['category_scores'][k]:.0f}/100)"
                    for k in winner.get("weaknesses", [])[:3]
                    if k in winner.get("category_scores", {})]
            out["recommendation"] = {"text": rec_name,
                                     "confidence": data.get("confidence", 0),
                                     "pros": pros, "cons": cons}
    return out


def _load(path: str | None, text: str | None) -> dict:
    """Load structured data from a file, a raw string, or stdin."""
    if path == "-" or (path is None and text is None and not sys.stdin.isatty()):
        raw = sys.stdin.read()
    elif path:
        with open(path, "r", encoding="utf-8") as fh:
            raw = fh.read()
    else:
        raw = text or ""

    raw = raw.strip()
    if not raw:
        raise SystemExit("error: empty input")

    # Structured input: unwrap the top-level envelope keys used by the sample
    # assets, then hand the inner dict to the analyzer.
    detector = FormatDetector(raw)
    fmt = detector.detect_format()
    if fmt in ("json", "yaml"):
        data = detector.parse()
        for envelope in ("comparison", "tco_analysis", "ecosystem",
                         "security", "migration", "report"):
            if isinstance(data.get(envelope), dict):
                data = data[envelope]
        return data
    # Natural language: return the parsed intent (scores default to 50).
    return detector.parse()


def _write(result, output: str | None) -> None:
    payload = json.dumps(result, indent=2, default=str)
    if output:
        with open(output, "w", encoding="utf-8") as fh:
            fh.write(payload + "\n")
        print(f"wrote {output}")
    else:
        print(payload)


def cmd_compare(args) -> None:
    data = _load(args.input, args.text)
    comparator = StackComparator(data)
    techs = data.get("technologies", [])
    if isinstance(techs, dict):  # {"React": {...}} style
        techs = [{"name": k, **(v if isinstance(v, dict) else {})} for k, v in techs.items()]
    if not techs:
        raise SystemExit("error: no 'technologies' list found in input")
    _write(comparator.compare_technologies(techs), args.output)


def cmd_tco(args) -> None:
    data = _load(args.input, args.text)
    if args.years:
        data["timeline_years"] = args.years
    calc = TCOCalculator(data)
    _write({"summary": calc.generate_tco_summary(), "detail": calc.calculate_total_tco()},
           args.output)


def cmd_ecosystem(args) -> None:
    data = _load(args.input, args.text)
    analyzer = EcosystemAnalyzer(data)
    _write({"health": analyzer.calculate_health_score(),
            "viability": analyzer.assess_viability(),
            "report": analyzer.generate_ecosystem_report()}, args.output)


def cmd_migration(args) -> None:
    if args.input or args.text:
        data = _load(args.input, args.text)
    else:
        data = {}
    if args.from_tech:
        data.setdefault("source_technology", args.from_tech)
    if args.to_tech:
        data.setdefault("target_technology", args.to_tech)
    stats = data.setdefault("codebase_stats", {})
    if args.loc:
        stats.setdefault("lines_of_code", args.loc)
    if args.components:
        stats.setdefault("components", args.components)
    team = data.setdefault("team", {})
    if args.team:
        team.setdefault("size", args.team)
    if args.experienced:
        team.setdefault("target_experience", args.experienced)
    cons = data.setdefault("constraints", {})
    if args.months:
        cons.setdefault("timeline_months", args.months)

    analyzer = MigrationAnalyzer(data)
    _write({"complexity": analyzer.calculate_complexity_score(),
            "effort": analyzer.estimate_effort(),
            "risks": analyzer.assess_risks(),
            "plan": analyzer.generate_migration_plan()}, args.output)


def cmd_security(args) -> None:
    data = _load(args.input, args.text)
    assessor = SecurityAssessor(data)
    standards = [s.strip().upper() for s in args.compliance.split(",")] if args.compliance else None
    _write({"score": assessor.calculate_security_score(),
            "compliance": assessor.assess_compliance(standards),
            "vulnerabilities": assessor.identify_vulnerabilities(),
            "report": assessor.generate_security_report()}, args.output)


def cmd_report(args) -> None:
    data = _load(args.input, None)
    gen = ReportGenerator(_adapt_for_report(data), output_context=args.context)
    if args.exec_only:
        print(gen.generate_executive_summary(max_tokens=args.tokens))
    else:
        print(gen.generate_full_report())


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evaluate.py",
        description="Technology stack evaluation: comparison, TCO, ecosystem, "
                    "migration, security, and report generation.")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p, allow_text=True):
        p.add_argument("--input", help="Path to JSON/YAML input file, or - for stdin")
        if allow_text:
            p.add_argument("--text", help="Raw natural-language / YAML / JSON string")
        p.add_argument("--output", help="Write JSON result to this path instead of stdout")

    p = sub.add_parser("compare", help="Weighted comparison of 2+ technologies")
    add_common(p)
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("tco", help="Multi-year total cost of ownership")
    add_common(p)
    p.add_argument("--years", type=int, help="Override timeline_years in the input")
    p.set_defaults(func=cmd_tco)

    p = sub.add_parser("ecosystem", help="Ecosystem health and viability")
    add_common(p)
    p.set_defaults(func=cmd_ecosystem)

    p = sub.add_parser("migration", help="Migration complexity, effort, risk, plan")
    add_common(p)
    p.add_argument("--from", dest="from_tech", help="Source technology")
    p.add_argument("--to", dest="to_tech", help="Target technology")
    p.add_argument("--loc", type=int, help="Lines of code")
    p.add_argument("--components", type=int, help="Number of components/modules")
    p.add_argument("--team", type=int, help="Team size")
    p.add_argument("--experienced", type=int, help="Devs already skilled in the target")
    p.add_argument("--months", type=int, help="Deadline in months")
    p.set_defaults(func=cmd_migration)

    p = sub.add_parser("security", help="Security posture and compliance readiness")
    add_common(p)
    p.add_argument("--compliance", help="Comma-separated standards: SOC2,GDPR,HIPAA,PCI_DSS")
    p.set_defaults(func=cmd_security)

    p = sub.add_parser("report", help="Context-aware report from evaluation data")
    add_common(p, allow_text=False)
    p.add_argument("--context", choices=["desktop", "cli"], help="Output context (auto-detected)")
    p.add_argument("--exec-only", action="store_true", help="Print executive summary only")
    p.add_argument("--tokens", type=int, default=300, help="Max tokens for the executive summary")
    p.set_defaults(func=cmd_report)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
