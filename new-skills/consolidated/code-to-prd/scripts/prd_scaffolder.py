#!/usr/bin/env python3
"""Scaffold PRD directory structure from codebase_analyzer.py output.

Reads analysis JSON and creates the prd/ directory with README.md, per-page
stubs, per-endpoint stubs, and appendix files pre-populated with extracted data.

Stdlib only -- no third-party dependencies.

Usage:
    python3 codebase_analyzer.py /path/to/project -o analysis.json
    python3 prd_scaffolder.py analysis.json
    python3 prd_scaffolder.py analysis.json --output-dir ./prd --project-name "My App"
    python3 prd_scaffolder.py analysis.json --validate-only
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def slugify(text: str) -> str:
    """Convert text to a filename-safe slug."""
    text = text.strip().lower()
    text = re.sub(r"[/:{}*?\"<>|]", "-", text)
    text = re.sub(r"[^a-z0-9\-]", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")


def route_to_page_name(route: str) -> str:
    """Convert a route path to a human-readable page name."""
    if route in ("/", ""):
        return "Home"
    parts = route.strip("/").split("/")
    words: List[str] = []
    for p in parts:
        if p.startswith(":") or p.startswith("*"):
            param = p.lstrip(":*")
            if not words:
                continue
            # /users/:id -> "Users Detail"; a less generic param keeps its name
            if param.lower() in ("id", "uid", "uuid", "slug", "key", "code"):
                words.append("Detail")
            elif param:
                words.extend(w.capitalize() for w in param.replace("_", "-").split("-"))
        else:
            words.extend(w.capitalize() for w in p.replace("_", "-").split("-"))
    if not words:
        return "Home"
    return " ".join(words)


def endpoint_resource(route: str) -> str:
    """Resource name for an endpoint route: /api/users/:id -> Users."""
    path = route
    if path.startswith("/api/"):
        path = path[len("/api/"):]
    elif path == "/api":
        path = ""
    words: List[str] = []
    for p in path.split("/"):
        if not p or p.startswith(":") or p.startswith("*"):
            continue
        words.extend(w.capitalize() for w in p.replace("_", "-").split("-"))
    return " ".join(words) or "Root"


def endpoint_filename(route: str, method: str, index: int) -> str:
    """Filename for an endpoint stub: /api/users/:id + DELETE -> 07-users-by-id-delete.md"""
    path = route
    if path.startswith("/api/"):
        path = path[len("/api/"):]
    elif path == "/api":
        path = ""
    parts = []
    for p in path.split("/"):
        if not p:
            continue
        if p.startswith(":") or p.startswith("*"):
            parts.append("by-" + p.lstrip(":*"))
        else:
            parts.append(p)
    slug = "-".join(parts) if parts else "root"
    return f"{index:02d}-{slug}-{method.lower()}.md"


def generate_readme(project_name: str, frontend_pages: List[Dict],
                    backend_endpoints: List[Dict], summary: Dict, date: str) -> str:
    """Generate the PRD README.md."""
    lines = [
        f"# {project_name} — Product Requirements Document",
        "",
        f"> Generated: {date}",
        "",
        "## System Overview",
        "",
        f"<!-- TODO: Describe what {project_name} does, its business context, and its"
        " primary users. Avoid implementation details. -->",
        "",
        "## Summary",
        "",
        "| Metric | Count |",
        "|--------|-------|",
        f"| Pages | {summary.get('pages', 0)} |",
        f"| Backend endpoints | {summary.get('backend_endpoints', 0)} |",
        f"| Client API calls | {summary.get('api_endpoints', 0)} |",
        f"| Integrated APIs | {summary.get('api_integrated', 0)} |",
        f"| Mock APIs | {summary.get('api_mock', 0)} |",
        f"| Enums/Constants | {summary.get('enums', 0)} |",
        f"| Models/Entities | {summary.get('models', 0)} |",
        f"| i18n | {'Yes' if summary.get('has_i18n') else 'No'} |",
        f"| State Management | {'Yes' if summary.get('has_state_management') else 'No'} |",
        "",
        "## Module Overview",
        "",
        "| Module | Pages | Core Functionality |",
        "|--------|-------|--------------------|",
        "| <!-- TODO: Group pages into modules by business domain --> | | |",
        "",
    ]

    if frontend_pages:
        lines.extend([
            "## Page Inventory",
            "",
            "| # | Page Name | Route | Module | Doc Link |",
            "|---|-----------|-------|--------|----------|",
        ])
        for i, route in enumerate(frontend_pages, 1):
            path = route.get("path", "/")
            name = route_to_page_name(path)
            slug = slugify(name) or f"page-{i}"
            filename = f"{i:02d}-{slug}.md"
            lines.append(f"| {i} | {name} | `{path}` | <!-- TODO --> |"
                         f" [→](./pages/{filename}) |")
        lines.append("")

    if backend_endpoints:
        lines.extend([
            "## Endpoint Inventory",
            "",
            "| # | Resource | Method | Path | Doc Link |",
            "|---|----------|--------|------|----------|",
        ])
        start = len(frontend_pages)
        for i, route in enumerate(backend_endpoints, start + 1):
            path = route.get("path", "/")
            method = route.get("method", "UNKNOWN")
            resource = endpoint_resource(path)
            filename = endpoint_filename(path, method, i)
            lines.append(f"| {i} | {resource} | {method} | `{path}` |"
                         f" [→](./endpoints/{filename}) |")
        lines.append("")

    lines.extend([
        "## API Inventory (Client Calls)",
        "",
        "See [appendix/api-inventory.md](./appendix/api-inventory.md) for the full"
        " list of API calls detected in client code, split into integrated, mock,"
        " and unknown.",
        "",
        "## Global Notes",
        "",
        "### Permission Model",
        "<!-- TODO: Summarize the auth/role system if present in the code -->",
        "",
        "### Common Interaction Patterns",
        "<!-- TODO: Global rules — delete confirmations, default sort order, page"
        " size, error display, etc. -->",
        "",
    ])

    return "\n".join(lines)


def generate_page_stub(route: Dict, index: int, date: str) -> str:
    """Generate a per-page PRD stub."""
    path = route.get("path", "/")
    name = route_to_page_name(path)
    source = route.get("source", "unknown")

    return f"""# {name}

> **Route:** `{path}`
> **Module:** <!-- TODO -->
> **Source:** `{source}`
> **Generated:** {date}

## Overview
<!-- TODO: 2-3 sentences — core function and the use case that brings a user here -->

## Layout
<!-- TODO: Region breakdown — search area, table, detail panel, action bar, tabs… -->

## Fields

### Search / Filters
| Field | Type | Required | Options / Enum | Default | Notes |
|-------|------|----------|---------------|---------|-------|
| <!-- TODO --> | | | | | |

### Data Table
| Column | Format | Sortable | Filterable | Notes |
|--------|--------|----------|-----------|-------|
| <!-- TODO --> | | | | |

### Actions
| Button | Visibility Condition | Behavior |
|--------|---------------------|----------|
| <!-- TODO --> | | |

## Interactions

### Page Load
<!-- TODO: What happens on mount — default queries, preloaded data, default sort -->

### Search
- **Trigger:** <!-- TODO -->
- **Behavior:** <!-- TODO -->
- **Special rules:** <!-- TODO -->

### Create / Edit
- **Trigger:** <!-- TODO -->
- **Modal/drawer content:** <!-- TODO -->
- **Validation:** <!-- TODO -->
- **On success:** <!-- TODO -->

### Delete
- **Trigger:** <!-- TODO -->
- **Confirmation:** <!-- TODO -->
- **On success:** <!-- TODO -->

## API Dependencies

| API | Method | Path | Trigger | Integrated | Notes |
|-----|--------|------|---------|-----------|-------|
| <!-- TODO --> | | | | | |

## Page Relationships
- **From:** <!-- TODO: source pages + params passed -->
- **To:** <!-- TODO: target pages + params passed -->
- **Data coupling:** <!-- TODO: cross-page refresh triggers -->

## Business Rules
<!-- TODO: Anything that doesn't fit above -->
"""


def generate_endpoint_stub(route: Dict, index: int, date: str) -> str:
    """Generate a per-endpoint PRD stub."""
    path = route.get("path", "/")
    method = route.get("method", "UNKNOWN")
    resource = endpoint_resource(path)
    source = route.get("source", "unknown")

    return f"""# {resource} — {method}

> **Endpoint:** `{method} {path}`
> **Resource:** {resource}
> **Source:** `{source}`
> **Generated:** {date}

## Purpose
<!-- TODO: One or two sentences — what this endpoint does in business terms -->

## Request

### Path Parameters
| Name | Type | Required | Description |
|------|------|----------|-------------|
| <!-- TODO --> | | | |

### Query Parameters
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| <!-- TODO --> | | | | |

### Body
| Field | Type | Required | Validation | Description |
|-------|------|----------|------------|-------------|
| <!-- TODO --> | | | | |

## Response

### Success (2xx)
| Field | Type | Description |
|-------|------|-------------|
| <!-- TODO --> | | |

### Error Responses
| Status | When | Message |
|--------|------|---------|
| <!-- TODO --> | | |

## Behavior
<!-- TODO: Business rules, side effects, state transitions, notifications -->

## Permissions
<!-- TODO: Who may call this — role / auth requirement -->

## Notes
<!-- TODO: Anything that doesn't fit above -->
"""


def generate_enum_dictionary(enums: List[Dict]) -> str:
    """Generate the enum dictionary appendix."""
    lines = [
        "# Enum & Constant Dictionary",
        "",
        "All enums, status codes, and type mappings extracted from the codebase.",
        "Verify each value against the source file before publishing — regex"
        " extraction can miss values in unusual formats.",
        "",
    ]

    if not enums:
        lines.append("*No enums detected. Manual review recommended.*")
        return "\n".join(lines)

    for e in enums:
        lines.append(f"## {e['name']}")
        lines.append(f"**Type:** {e.get('type', 'unknown')} |"
                     f" **Source:** `{e.get('source', 'unknown').split('/')[-1]}`")
        lines.append("")
        if e.get("values"):
            lines.append("| Key | Value |")
            lines.append("|-----|-------|")
            for k, v in e["values"].items():
                lines.append(f"| `{k}` | {v} |")
            lines.append("")

    return "\n".join(lines)


def generate_api_inventory(apis: List[Dict], mock_services: List[Dict]) -> str:
    """Generate the API inventory appendix."""
    lines = [
        "# API Inventory",
        "",
        "All API calls detected in client-side code, grouped by integration status.",
        "",
    ]

    if not apis and not mock_services:
        lines.append("*No API calls detected. Manual review recommended.*")
        return "\n".join(lines)

    integrated = [a for a in apis if a.get("integrated")]
    mocked = [a for a in apis if a.get("mock_detected") and not a.get("integrated")]
    unknown = [a for a in apis if not a.get("integrated") and not a.get("mock_detected")]

    if integrated:
        lines.extend([
            "## Integrated APIs",
            "",
            "*Real HTTP calls found in the service layer.*",
            "",
            "| Method | Path | Source | Notes |",
            "|--------|------|--------|-------|",
        ])
        for a in integrated:
            src = a.get("source", "").split("/")[-1]
            lines.append(f"| {a.get('method', '?')} | `{a.get('path', '?')}` | {src} | |")
        lines.append("")

    if mocked or unknown:
        label = "## Mock / Stub APIs" if mocked else "## Unknown Status"
        lines.extend([label, ""])
        if mocked:
            lines.append("*A mock signal was found in the same file as the call.*")
        else:
            lines.append("*No mock or real-API signal could be determined for these calls.*")
        lines.append("")
        lines.extend([
            "| Method | Path | Source | Notes |",
            "|--------|------|--------|-------|",
        ])
        for a in mocked or unknown:
            src = a.get("source", "").split("/")[-1]
            lines.append(f"| {a.get('method', '?')} | `{a.get('path', '?')}` | {src} | |")
        lines.append("")

    if mock_services:
        lines.extend([
            "## Mock / Stub Services (no HTTP call found)",
            "",
            "These modules return fixture data without making a real request, so"
            " they have no URL and never appear in the tables above."
            " Reverse-engineer the missing backend spec from the data shape; do not"
            " document the mock as a real, integrated API.",
            "",
        ])
        for s in mock_services:
            src = s.get("source", "").split("/")[-1]
            exports = ", ".join(f"`{e}`" for e in s.get("exports", []))
            lines.append(f"- **{src}** — exports {exports}")
        lines.append("")

    return "\n".join(lines)


def generate_page_relationships(routes: List[Dict]) -> str:
    """Generate the page relationships appendix stub."""
    lines = [
        "# Page Relationships",
        "",
        "Navigation flow and data coupling between pages.",
        "",
        "## Navigation Map",
        "",
        "<!-- TODO: Fill in after page-by-page analysis. List each page and the"
        " pages it links to, including parameters passed. -->",
        "",
        "| Page | Links To | Params Passed |",
        "|------|----------|---------------|",
    ]

    for r in routes[:30]:
        name = route_to_page_name(r.get("path", "/"))
        lines.append(f"| {name} | <!-- TODO --> | |")

    if len(routes) > 30:
        lines.append(f"| ... ({len(routes) - 30} more pages) | | |")

    lines.extend([
        "",
        "## Cross-Page Data Dependencies",
        "",
        "| Source Page | Target Page | Trigger | Data Passed |",
        "|-----------|------------|---------|------------|",
        "| <!-- TODO --> | | | |",
        "",
    ])

    return "\n".join(lines)


def scaffold(analysis: Dict[str, Any], output_dir: Path, project_name: Optional[str] = None):
    """Create the full PRD directory structure."""
    date = datetime.now().strftime("%Y-%m-%d")
    name = project_name or analysis.get("project", {}).get("name", "Project")
    routes = analysis.get("routes", {})
    frontend_pages = routes.get("frontend_pages", routes.get("pages", []))
    backend_endpoints = routes.get("backend_endpoints", [])
    apis = analysis.get("apis", {}).get("endpoints", [])
    mock_services = analysis.get("apis", {}).get("mock_services", [])
    enums = analysis.get("enums", {}).get("definitions", [])
    summary = analysis.get("summary", {})

    # Create directories
    pages_dir = output_dir / "pages"
    endpoints_dir = output_dir / "endpoints"
    appendix_dir = output_dir / "appendix"
    pages_dir.mkdir(parents=True, exist_ok=True)
    appendix_dir.mkdir(parents=True, exist_ok=True)
    if backend_endpoints:
        endpoints_dir.mkdir(parents=True, exist_ok=True)

    # README.md
    readme = generate_readme(name, frontend_pages, backend_endpoints, summary, date)
    (output_dir / "README.md").write_text(readme)
    print("  Created: README.md")

    # Per-page stubs
    for i, route in enumerate(frontend_pages, 1):
        page_name = route_to_page_name(route.get("path", "/"))
        slug = slugify(page_name) or f"page-{i}"
        filename = f"{i:02d}-{slug}.md"
        content = generate_page_stub(route, i, date)
        (pages_dir / filename).write_text(content)
        print(f"  Created: pages/{filename}")

    # Per-endpoint stubs (numbering continues after the pages)
    start = len(frontend_pages)
    for i, route in enumerate(backend_endpoints, start + 1):
        path = route.get("path", "/")
        method = route.get("method", "UNKNOWN")
        filename = endpoint_filename(path, method, i)
        content = generate_endpoint_stub(route, i, date)
        (endpoints_dir / filename).write_text(content)
        print(f"  Created: endpoints/{filename}")

    # Appendix
    (appendix_dir / "enum-dictionary.md").write_text(generate_enum_dictionary(enums))
    print("  Created: appendix/enum-dictionary.md")

    (appendix_dir / "api-inventory.md").write_text(
        generate_api_inventory(apis, mock_services))
    print("  Created: appendix/api-inventory.md")

    (appendix_dir / "page-relationships.md").write_text(
        generate_page_relationships(frontend_pages))
    print("  Created: appendix/page-relationships.md")


def validate_analysis(analysis: Dict[str, Any]) -> List[str]:
    """Validate analysis JSON has the required structure. Returns list of errors."""
    errors = []

    if not isinstance(analysis, dict):
        return ["Analysis must be a JSON object"]

    if "error" in analysis:
        errors.append(f"Analysis contains error: {analysis['error']}")

    required_keys = ["project", "routes", "apis"]
    for key in required_keys:
        if key not in analysis:
            errors.append(f"Missing required key: '{key}'")

    if "project" in analysis:
        proj = analysis["project"]
        if not isinstance(proj, dict):
            errors.append("'project' must be an object")
        elif "framework" not in proj:
            errors.append("'project.framework' is missing")

    if "routes" in analysis:
        routes = analysis["routes"]
        if not isinstance(routes, dict):
            errors.append("'routes' must be an object")
        elif not any(k in routes for k in ("pages", "frontend_pages", "backend_endpoints")):
            errors.append("'routes' must contain 'pages', 'frontend_pages', or 'backend_endpoints'")

    if "apis" in analysis:
        apis = analysis["apis"]
        if not isinstance(apis, dict):
            errors.append("'apis' must be an object")
        elif "endpoints" not in apis:
            errors.append("'apis.endpoints' is missing")

    return errors


def plan(analysis: Dict[str, Any], output_dir: Path) -> List[Tuple[str, str]]:
    """Return the list of (relative path, kind) the scaffolder would write."""
    routes = analysis.get("routes", {})
    frontend_pages = routes.get("frontend_pages", routes.get("pages", []))
    backend_endpoints = routes.get("backend_endpoints", [])
    planned: List[Tuple[str, str]] = [("README.md", "readme")]

    for i, route in enumerate(frontend_pages, 1):
        page_name = route_to_page_name(route.get("path", "/"))
        slug = slugify(page_name) or f"page-{i}"
        planned.append((f"pages/{i:02d}-{slug}.md", "page"))

    start = len(frontend_pages)
    for i, route in enumerate(backend_endpoints, start + 1):
        path = route.get("path", "/")
        method = route.get("method", "UNKNOWN")
        planned.append((f"endpoints/{endpoint_filename(path, method, i)}", "endpoint"))

    planned.extend([
        ("appendix/enum-dictionary.md", "appendix"),
        ("appendix/api-inventory.md", "appendix"),
        ("appendix/page-relationships.md", "appendix"),
    ])
    return planned


def print_summary(output_dir: Path, analysis: Dict[str, Any]):
    """Print a structured summary of what was generated."""
    routes = analysis.get("routes", {})
    frontend_pages = routes.get("frontend_pages", routes.get("pages", []))
    backend_endpoints = routes.get("backend_endpoints", [])
    apis = analysis.get("apis", {}).get("endpoints", [])
    enums = analysis.get("enums", {}).get("definitions", [])
    models = analysis.get("models", {}).get("definitions", [])
    mock_services = analysis.get("apis", {}).get("mock_services", [])
    summary = analysis.get("summary", {})
    stack = summary.get("stack_type", "unknown")

    print(f"\nPRD scaffold complete: {output_dir}/")
    print(f"  Stack type:     {stack}")
    print(f"  Page stubs:     {len(frontend_pages)}")
    if backend_endpoints:
        print(f"  Endpoint stubs: {len(backend_endpoints)}")
    print(f"  API endpoints:  {len(apis)}")
    if mock_services:
        print(f"  Mock services:  {len(mock_services)}")
    print(f"  Enums:          {len(enums)}")
    if models:
        print(f"  Models:         {len(models)}")
    print("\n  Next: Review each stub and fill in the TODO sections.")


def main():
    parser = argparse.ArgumentParser(
        description="Scaffold PRD directory from codebase analysis"
    )
    parser.add_argument("analysis", help="Path to analysis JSON from codebase_analyzer.py")
    parser.add_argument("-o", "--output-dir", default="prd", help="Output directory (default: prd/)")
    parser.add_argument("-n", "--project-name", help="Override project name")
    parser.add_argument("--validate-only", action="store_true",
                        help="Validate analysis JSON without generating files")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be created without writing files")
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        print(f"Error: Analysis file not found: {analysis_path}")
        raise SystemExit(2)

    try:
        with open(analysis_path) as f:
            analysis = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {analysis_path}: {e}")
        raise SystemExit(2)

    # Validate
    errors = validate_analysis(analysis)
    if errors:
        print(f"Validation errors in {analysis_path}:")
        for err in errors:
            print(f"  - {err}")
        raise SystemExit(1)

    routes = analysis.get("routes", {})
    frontend_pages = routes.get("frontend_pages", routes.get("pages", []))
    backend_endpoints = routes.get("backend_endpoints", [])

    if args.validate_only:
        print(f"Analysis file is valid: {analysis_path}")
        print(f"  {len(frontend_pages)} pages, "
              f"{len(backend_endpoints)} backend endpoints, "
              f"{len(analysis.get('apis', {}).get('endpoints', []))} client API calls, "
              f"{len(analysis.get('enums', {}).get('definitions', []))} enums")
        return

    output_dir = Path(args.output_dir)

    if args.dry_run:
        print(f"Dry run — would create in {output_dir}/:\n")
        for rel, _kind in plan(analysis, output_dir):
            print(f"  {output_dir}/{rel}")
        print(f"\n  Total: {len(plan(analysis, output_dir))} files")
        return

    print(f"Scaffolding PRD in {output_dir}/...\n")
    scaffold(analysis, output_dir, args.project_name)
    print_summary(output_dir, analysis)


if __name__ == "__main__":
    main()
