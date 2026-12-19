#!/usr/bin/env python3
"""
CLI shim for the AWS architecture modules.

The bundled AWS modules (architecture_designer.py, serverless_stack.py,
cost_optimizer.py) are importable classes with no `__main__` entry point, so the
documented `python scripts/architecture_designer.py --input ...` invocation silently
does nothing. This shim exposes the documented flags and delegates to the classes.

Usage:
  python scripts/run_aws.py design    --input requirements.json [--output design.json]
  python scripts/run_aws.py stack     --app-name my-app [--region us-east-1] [--format sam|cdk|terraform]
  python scripts/run_aws.py cost      --resources inventory.json --monthly-spend 2000
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aws.architecture_designer import ArchitectureDesigner
from aws.serverless_stack import ServerlessStackGenerator
from aws.cost_optimizer import CostOptimizer


def load_json(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def cmd_design(args) -> int:
    requirements = load_json(args.input)
    designer = ArchitectureDesigner(requirements)
    result = {
        "recommended_pattern": designer.recommend_architecture_pattern(),
        "service_checklist": designer.generate_service_checklist(),
    }
    _emit(result, args.output)
    return 0


def cmd_stack(args) -> int:
    requirements = load_json(args.input) if args.input else {}
    generator = ServerlessStackGenerator(args.app_name, requirements)
    if args.format == "sam":
        output = generator.generate_cloudformation_template()
    elif args.format == "cdk":
        output = generator.generate_cdk_stack()
    elif args.format == "terraform":
        output = generator.generate_terraform_configuration()
    else:
        raise SystemExit(f"unknown --format {args.format!r}")
    if args.output:
        Path(args.output).write_text(output)
        print(f"Wrote {args.output}")
    else:
        print(output)
    return 0


def cmd_cost(args) -> int:
    resources = load_json(args.resources)
    optimizer = CostOptimizer(resources, args.monthly_spend)
    result = {
        "analysis": optimizer.analyze_and_optimize(),
        "checklist": optimizer.generate_optimization_checklist(),
    }
    _emit(result, args.output)
    return 0


def _emit(payload: dict, output: str | None) -> None:
    text = json.dumps(payload, indent=2, default=str)
    if output:
        Path(output).write_text(text)
        print(f"Wrote {output}")
    else:
        print(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AWS architecture CLI shim (wraps the bundled modules)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    design = sub.add_parser("design", help="Recommend an architecture pattern")
    design.add_argument("--input", required=True, help="requirements JSON file")
    design.add_argument("--output", help="write JSON to file instead of stdout")
    design.set_defaults(func=cmd_design)

    stack = sub.add_parser("stack", help="Generate an IaC template")
    stack.add_argument("--app-name", required=True)
    stack.add_argument("--region", default="us-east-1")
    stack.add_argument(
        "--format", choices=["sam", "cdk", "terraform"], default="sam"
    )
    stack.add_argument("--input", help="optional requirements JSON")
    stack.add_argument("--output", help="write template to file instead of stdout")
    stack.set_defaults(func=cmd_stack)

    cost = sub.add_parser("cost", help="Analyze costs and recommend optimizations")
    cost.add_argument("--resources", required=True, help="resource inventory JSON")
    cost.add_argument("--monthly-spend", type=float, default=0.0)
    cost.add_argument("--output", help="write JSON to file instead of stdout")
    cost.set_defaults(func=cmd_cost)

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
