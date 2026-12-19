#!/usr/bin/env python3
"""Generate CI pipeline YAML from detected stack data.

Input sources:
- --input stack report JSON (produced by `stack_detector.py --format json`)
- stdin stack report JSON
- --repo path: detection is DELEGATED to stack_detector.py, which must sit in the
  same directory as this script. There is one canonical detector, no second copy.

Output:
- text/json summary
- pipeline YAML written via --output or printed to stdout

Correctness invariants this generator honours:
- Commands are routed to the job of the language they belong to (a node job never
  runs `go vet`, a node:20 image never runs `python3 -m pytest`).
- No generated step masks failure. No `|| true`: a red pipeline means red.
- Every command attributed to a language comes from the detection payload, so the
  pipeline cannot reference a command the repository does not have.
- `uses_cache` in the summary is true only when a cache stanza was actually emitted.
"""

import argparse
import json
import select
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from stack_detector import StackReport, detect as detect_stack
except ImportError as exc:  # pragma: no cover
    raise SystemExit(
        "ERROR: stack_detector.py not found next to pipeline_generator.py. Detection is "
        "delegated to it so there is exactly one stack-detection implementation; keep the "
 "two scripts in the same directory."
    ) from exc


class CLIError(Exception):
    """Raised for expected CLI failures."""


NODE_VERSION = "20"
PYTHON_VERSION = "3.12"
GO_VERSION = "1.22"

# Command prefixes emitted by stack_detector.py map 1:1 onto a language family.
# Anything unmatched is attributed to the sole detected language, or reported and skipped.
_PREFIX_LANG = (("npm ", "node"), ("python3 ", "python"), ("go ", "go"))

KINDS = ("lint", "test", "build")


@dataclass
class PipelineSummary:
    platform: str
    output: str
    stages: List[str]
    uses_cache: bool
    languages: List[str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate CI/CD pipeline YAML from detected stack.")
    parser.add_argument("--input", help="Stack report JSON file. If omitted, can read stdin JSON.")
    parser.add_argument("--repo", help="Repository path; detection is delegated to stack_detector.py.")
    parser.add_argument("--platform", choices=["github", "gitlab"], required=True, help="Target CI platform.")
    parser.add_argument("--output", help="Write YAML to this file; otherwise print to stdout.")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Summary output format.")
    return parser.parse_args()


def _stdin_json() -> Optional[Dict[str, Any]]:
    """Read a JSON payload from stdin, but never block on an empty pipe.

    A non-interactive shell often hands us a stdin that is a pipe with no sender and no
    EOF; reading it would hang the whole run. Wait briefly for readiness instead.
    """
    if sys.stdin.isatty():
        return None
    ready, _, _ = select.select([sys.stdin], [], [], 0.5)
    if not ready:
        return None
    raw = sys.stdin.read().strip()
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise CLIError(f"Invalid JSON from stdin: {exc}") from exc


def load_json_input(input_path: Optional[str]) -> Optional[Dict[str, Any]]:
    if input_path:
        try:
            return json.loads(Path(input_path).read_text(encoding="utf-8"))
        except Exception as exc:
            raise CLIError(f"Failed reading --input: {exc}") from exc
    return _stdin_json()


def language_of(command: str, languages: List[str]) -> Optional[str]:
    for prefix, lang in _PREFIX_LANG:
        if command.startswith(prefix):
            return lang
    if len(languages) == 1:
        # A single-language repo owns every command it declares, whatever its shape.
        return languages[0]
    print(f"WARNING: cannot attribute command to a language, skipping: {command}", file=sys.stderr)
    return None


def commands_by_language(stack: Dict[str, Any]) -> Dict[str, Dict[str, List[str]]]:
    """Split the flat detected command lists into per-language buckets.

    The detector emits one flat list per kind; the pipeline must run each command in the
    job that has its toolchain installed, so the lists are partitioned by language here.
    """
    languages = stack.get("languages", [])
    buckets: Dict[str, Dict[str, List[str]]] = {
        lang: {kind: [] for kind in KINDS} for lang in languages
    }
    for kind in KINDS:
        for command in stack.get(f"{kind}_commands", []) or []:
            lang = language_of(command, languages)
            if lang and lang in buckets:
                buckets[lang][kind].append(command)
    return buckets


def placeholder(kind: str) -> str:
    """Visible, honest stand-in for a command detection could not find."""
    return f"echo 'No {kind} command configured'"


def steps_or_placeholder(commands: List[str], kind: str) -> List[str]:
    return commands if commands else [placeholder(kind)]


def node_package_manager(signals: Dict[str, Any]) -> str:
    if signals.get("pnpm_lock"):
        return "pnpm"
    if signals.get("yarn_lock"):
        return "yarn"
    return "npm"


def node_install_command(signals: Dict[str, Any]) -> str:
    pm = node_package_manager(signals)
    if pm == "pnpm":
        return "pnpm install --frozen-lockfile"
    if pm == "yarn":
        return "yarn install --frozen-lockfile"
    return "npm ci"


def python_install_steps(signals: Dict[str, Any]) -> List[str]:
    if signals.get("requirements"):
        return ["python3 -m pip install -r requirements.txt"]
    if signals.get("pyproject"):
        return ["python3 -m pip install ."]
    # Python was detected, so one of the two manifests exists; stay explicit anyway.
    return ["python3 -m pip install -r requirements.txt"]


def github_yaml(stack: Dict[str, Any]) -> str:
    langs = stack.get("languages", [])
    signals = stack.get("signals", {})
    buckets = commands_by_language(stack)
    uses_cache = False

    lines: List[str] = [
        "name: CI",
        "on:",
        "  push:",
        "    branches: [main, develop]",
        "  pull_request:",
        "    branches: [main, develop]",
        "",
        "jobs:",
    ]

    if not langs:
        # A workflow with zero jobs is rejected by Actions; be explicit instead of emitting
        # an empty jobs block.
        lines.extend(
            [
                "  no-stack-detected:",
                "    runs-on: ubuntu-latest",
                "    steps:",
                "      - run: echo \"No language manifest found (package.json / pyproject.toml / requirements.txt / go.mod). Nothing to run.\"",
            ]
        )
        lines.append("")
        lines.append(f"# uses_cache: {uses_cache}")
        return "\n".join(lines) + "\n"

    if "node" in langs:
        pm = node_package_manager(signals)
        uses_cache = True
        lines.extend(
            [
                "  node-ci:",
                "    runs-on: ubuntu-latest",
                "    steps:",
                "      - uses: actions/checkout@v4",
                "      - uses: actions/setup-node@v4",
                "        with:",
                f"          node-version: '{NODE_VERSION}'",
                f"          cache: '{pm}'",
            ]
        )
        if pm in ("pnpm", "yarn"):
            # Node bundles corepack; it makes the non-npm package manager available.
            lines.append("      - run: corepack enable")
        lines.append(f"      - run: {node_install_command(signals)}")
        for kind in KINDS:
            for cmd in steps_or_placeholder(buckets["node"][kind], kind):
                lines.append(f"      - run: {cmd}")

    if "python" in langs:
        uses_cache = True
        dep_path = "requirements.txt" if signals.get("requirements") else "pyproject.toml"
        lines.extend(
            [
                "  python-ci:",
                "    runs-on: ubuntu-latest",
                "    steps:",
                "      - uses: actions/checkout@v4",
                "      - uses: actions/setup-python@v5",
                "        with:",
                f"          python-version: '{PYTHON_VERSION}'",
                "          cache: 'pip'",
                f"          cache-dependency-path: '{dep_path}'",
                "      - run: python3 -m pip install -U pip",
            ]
        )
        lines.extend(f"      - run: {cmd}" for cmd in python_install_steps(signals))
        for kind in KINDS:
            for cmd in steps_or_placeholder(buckets["python"][kind], kind):
                lines.append(f"      - run: {cmd}")

    if "go" in langs:
        # setup-go caches the module directory by default; the step is explicit so the
        # summary's uses_cache stays truthful.
        uses_cache = True
        lines.extend(
            [
                "  go-ci:",
                "    runs-on: ubuntu-latest",
                "    steps:",
                "      - uses: actions/checkout@v4",
                "      - uses: actions/setup-go@v5",
                "        with:",
                f"          go-version: '{GO_VERSION}'",
                "          cache: true",
            ]
        )
        for kind in KINDS:
            for cmd in steps_or_placeholder(buckets["go"][kind], kind):
                lines.append(f"      - run: {cmd}")

    lines.append("")
    lines.append(f"# uses_cache: {uses_cache}")
    return "\n".join(lines) + "\n"


def gitlab_yaml(stack: Dict[str, Any]) -> str:
    langs = stack.get("languages", [])
    signals = stack.get("signals", {})
    buckets = commands_by_language(stack)
    uses_cache = False

    lines: List[str] = [
        "stages:",
        "  - lint",
        "  - test",
        "  - build",
        "",
    ]

    if not langs:
        lines.extend(
            [
                "no_stack_detected:",
                "  stage: lint",
                "  script:",
                "    - echo \"No language manifest found (package.json / pyproject.toml / requirements.txt / go.mod). Nothing to run.\"",
                "",
            ]
        )
        lines.append(f"# uses_cache: {uses_cache}")
        return "\n".join(lines) + "\n"

    if "node" in langs:
        install_cmd = node_install_command(signals)
        pm = node_package_manager(signals)
        uses_cache = True
        for kind in KINDS:
            lines.extend(
                [
                    f"node_{kind}:",
                    f"  image: node:{NODE_VERSION}",
                    f"  stage: {kind}",
                    "  cache:",
                    f"    key: node-modules-$CI_COMMIT_REF_SLUG-{pm}",
                    "    paths:",
                    "      - node_modules/",
                    "  script:",
                    f"    - {install_cmd}",
                ]
            )
            if pm in ("pnpm", "yarn"):
                lines.append("    - corepack enable")
            for cmd in steps_or_placeholder(buckets["node"][kind], kind):
                lines.append(f"    - {cmd}")
            lines.append("")

    if "python" in langs:
        for kind in KINDS:
            lines.extend(
                [
                    f"python_{kind}:",
                    f"  image: python:{PYTHON_VERSION}",
                    f"  stage: {kind}",
                    "  script:",
                    "    - python3 -m pip install -U pip",
                ]
            )
            lines.extend(f"    - {cmd}" for cmd in python_install_steps(signals))
            for cmd in steps_or_placeholder(buckets["python"][kind], kind):
                lines.append(f"    - {cmd}")
            lines.append("")

    if "go" in langs:
        for kind in KINDS:
            lines.extend(
                [
                    f"go_{kind}:",
                    f"  image: golang:{GO_VERSION}",
                    f"  stage: {kind}",
                    "  script:",
                    "    - go mod download",
                ]
            )
            for cmd in steps_or_placeholder(buckets["go"][kind], kind):
                lines.append(f"    - {cmd}")
            lines.append("")

    lines.append(f"# uses_cache: {uses_cache}")
    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    stack = load_json_input(args.input)

    if stack is None:
        if not args.repo:
            raise CLIError("Provide stack input via --input/stdin or set --repo for auto-detection.")
        repo = Path(args.repo).resolve()
        if not repo.exists() or not repo.is_dir():
            raise CLIError(f"Invalid repo path: {repo}")
        stack = asdict(detect_stack(repo))

    if args.platform == "github":
        yaml_content = github_yaml(stack)
        uses_cache = "# uses_cache: True" in yaml_content
    else:
        yaml_content = gitlab_yaml(stack)
        uses_cache = "# uses_cache: True" in yaml_content

    output_path = args.output or "stdout"
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(yaml_content, encoding="utf-8")
    else:
        print(yaml_content, end="")

    summary = PipelineSummary(
        platform=args.platform,
        output=output_path,
        stages=list(KINDS),
        uses_cache=uses_cache,
        languages=list(stack.get("languages", [])),
    )

    if args.format == "json":
        print(json.dumps(asdict(summary), indent=2), file=sys.stderr if not args.output else sys.stdout)
    else:
        text = (
            "Pipeline generated\n"
            f"- platform: {summary.platform}\n"
            f"- output: {summary.output}\n"
            f"- stages: {', '.join(summary.stages)}\n"
            f"- uses_cache: {summary.uses_cache}\n"
            f"- languages: {', '.join(summary.languages) if summary.languages else 'none'}"
        )
        print(text, file=sys.stderr if not args.output else sys.stdout)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CLIError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
