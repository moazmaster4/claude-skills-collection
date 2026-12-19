#!/usr/bin/env python3
"""Generate MCP scaffold files from an OpenAPI specification.

Input sources:
- --input <file>
- stdin (JSON or YAML when PyYAML is available)

Output:
- tool_manifest.json
- server.py or server.ts scaffold
- summary in text/json

The generated scaffold is deliberately a *contract stub*: it wires env-based
auth, an outbound httpx client, and the structured error contract
{"error": {"code", "message", "details"}} that the skill's quality gates
require, then delegates each tool's request to a shared _call helper. Fill in
endpoint-specific logic; do not change tool names or input schemas after
publishing.
"""

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


class CLIError(Exception):
    """Raised for expected CLI failures."""


@dataclass
class GenerationSummary:
    server_name: str
    language: str
    operations_total: int
    tools_generated: int
    output_dir: str
    manifest_path: str
    scaffold_path: str
    warnings: List[str] = field(default_factory=list)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate MCP server scaffold from OpenAPI.")
    parser.add_argument("--input", help="OpenAPI file path (JSON or YAML). If omitted, reads from stdin.")
    parser.add_argument("--server-name", required=True, help="MCP server name.")
    parser.add_argument("--language", choices=["python", "typescript"], default="python", help="Scaffold language.")
    parser.add_argument("--output-dir", default=".", help="Directory to write generated files.")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format.")
    return parser.parse_args()


def load_raw_input(input_path: Optional[str]) -> str:
    if input_path:
        try:
            return Path(input_path).read_text(encoding="utf-8")
        except Exception as exc:
            raise CLIError(f"Failed to read --input file: {exc}") from exc

    if sys.stdin.isatty():
        raise CLIError("No input provided. Use --input <spec-file> or pipe OpenAPI via stdin.")

    data = sys.stdin.read().strip()
    if not data:
        raise CLIError("Stdin was provided but empty.")
    return data


def parse_openapi(raw: str) -> Dict[str, Any]:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore

            parsed = yaml.safe_load(raw)
            if not isinstance(parsed, dict):
                raise CLIError("YAML OpenAPI did not parse into an object.")
            return parsed
        except ImportError as exc:
            raise CLIError("Input is not valid JSON and PyYAML is unavailable for YAML parsing.") from exc
        except Exception as exc:
            raise CLIError(f"Failed to parse OpenAPI input: {exc}") from exc


def _camel_to_snake(name: str) -> str:
    # listCustomers -> list_customers, getByID -> get_by_id
    step = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", step)


def sanitize_tool_name(name: str) -> str:
    cleaned = _camel_to_snake(re.sub(r"[^a-zA-Z0-9_]+", "_", name).strip("_"))
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned.lower() or "unnamed_tool"


def schema_from_parameter(param: Dict[str, Any]) -> Dict[str, Any]:
    schema = param.get("schema", {})
    if not isinstance(schema, dict):
        schema = {}
    out = {
        "type": schema.get("type", "string"),
        "description": param.get("description", ""),
    }
    if "enum" in schema:
        out["enum"] = schema["enum"]
    return out


def extract_tools(spec: Dict[str, Any]) -> tuple[List[Dict[str, Any]], List[str]]:
    paths = spec.get("paths", {})
    if not isinstance(paths, dict):
        raise CLIError("OpenAPI spec missing valid 'paths' object.")

    tools: List[Dict[str, Any]] = []
    warnings: List[str] = []
    for path, methods in paths.items():
        if not isinstance(methods, dict):
            continue
        for method, operation in methods.items():
            method_l = str(method).lower()
            if method_l not in HTTP_METHODS or not isinstance(operation, dict):
                continue

            op_id = operation.get("operationId")
            if op_id:
                name = sanitize_tool_name(str(op_id))
            else:
                name = sanitize_tool_name(f"{method_l}_{path}")

            description = str(operation.get("summary") or operation.get("description") or f"{method_l.upper()} {path}")
            properties: Dict[str, Any] = {}
            required: List[str] = []
            param_names: set = set()

            for param in operation.get("parameters", []):
                if not isinstance(param, dict):
                    continue
                pname = str(param.get("name", "")).strip()
                if not pname:
                    continue
                param_names.add(pname)
                properties[pname] = schema_from_parameter(param)
                if bool(param.get("required")):
                    required.append(pname)

            request_body = operation.get("requestBody", {})
            if isinstance(request_body, dict):
                content = request_body.get("content", {})
                if isinstance(content, dict):
                    app_json = content.get("application/json", {})
                    if isinstance(app_json, dict):
                        schema = app_json.get("schema", {})
                        if isinstance(schema, dict) and schema.get("type") == "object":
                            rb_props = schema.get("properties", {})
                            if isinstance(rb_props, dict):
                                for key, val in rb_props.items():
                                    if isinstance(val, dict):
                                        properties[key] = val
                            rb_required = schema.get("required", [])
                            if isinstance(rb_required, list):
                                required.extend([str(x) for x in rb_required])
                            for pname in sorted(set(rb_props) & param_names):
                                warnings.append(
                                    f"{name}: parameter '{pname}' collides with a request-body property of "
                                    "the same name; the parameter definition was overwritten. Rename one in "
                                    "the OpenAPI spec, or the tool will silently send the wrong value."
                                )

            tool = {
                "name": name,
                "description": description,
                "inputSchema": {
                    "type": "object",
                    "properties": properties,
                    "required": sorted(set(required)),
                },
                "x-openapi": {
                    "path": path,
                    "method": method_l,
                    "description_source": "operation" if (operation.get("summary") or operation.get("description")) else "fallback",
                },
            }
            tools.append(tool)

    return tools, warnings


def python_scaffold(server_name: str, tools: List[Dict[str, Any]]) -> str:
    handlers = []
    for tool in tools:
        fname = sanitize_tool_name(tool["name"])
        meta = tool.get("x-openapi", {})
        path = meta.get("path", "/")
        method = meta.get("method", "get")
        handlers.append(
            f"@mcp.tool()\ndef {fname}(input: dict) -> dict:\n"
            f'    """{tool["description"]}"""\n'
            f'    return _call("{method.upper()}", "{path}", input)\n'
        )

    return "\n".join(
        [
            "#!/usr/bin/env python3",
            '"""Generated MCP server scaffold.',
            "",
            "Contract stub: auth, outbound calls, and the structured error contract are wired;",
            "each tool delegates to _call. Replace placeholder logic, keep tool names and",
            "input schemas stable once published.",
            '"""',
            "",
            "import os",
            "import re",
            "import urllib.parse",
            "",
            "import httpx",
            "from fastmcp import FastMCP",
            "",
            "mcp = FastMCP(name=" + repr(server_name) + ")",
            "",
            "API_BASE = os.environ.get('API_BASE', '')",
            "API_TOKEN = os.environ.get('API_TOKEN', '')",
            "API_TIMEOUT = float(os.environ.get('API_TIMEOUT', '30'))",
            "",
            "",
            "def _require_env(name: str, value: str) -> str:",
            "    if not value:",
            "        raise RuntimeError(",
            "            f'{name} is not set. Export it before starting this server: export {name}=...'",
            "        )",
            "    return value",
            "",
            "",
            "def _call(method: str, path: str, input: dict) -> dict:",
            '    """Perform one upstream request and return a structured result or error."""',
            '    base = _require_env("API_BASE", API_BASE)',
            '    token = _require_env("API_TOKEN", API_TOKEN)',
            "    path_keys = re.findall(r\"\\{([^}]+)\\}\", path)",
            "    for key in path_keys:",
            "        if key in input:",
            '            path = path.replace("{" + key + "}", urllib.parse.quote(str(input[key]), safe=""))',
            "    payload = {k: v for k, v in input.items() if k not in path_keys}",
            "    with httpx.Client(",
            "        base_url=base,",
            "        timeout=API_TIMEOUT,",
            "        headers={'Authorization': f'Bearer {token}'},",
            "    ) as client:",
            "        params = payload if method == 'GET' else None",
            "        json_body = payload if method != 'GET' else None",
            "        resp = client.request(method, path, params=params, json=json_body)",
            "        if resp.status_code >= 400:",
            "            return {",
            "                'error': {",
            "                    'code': 'upstream_error',",
            "                    'message': f'{method} {path} failed with HTTP {resp.status_code}',",
            "                    'details': resp.text,",
            "                }",
            "            }",
            "        try:",
            "            return resp.json()",
            "        except ValueError:",
            "            return {'result': resp.text}",
            "",
            "",
            *handlers,
            "",
            "if __name__ == '__main__':",
            "    mcp.run()",
            "",
        ]
    )


def typescript_scaffold(server_name: str, tools: List[Dict[str, Any]]) -> str:
    registrations = []
    for tool in tools:
        const_name = sanitize_tool_name(tool["name"])
        meta = tool.get("x-openapi", {})
        path = meta.get("path", "/")
        method = str(meta.get("method", "get")).upper()
        registrations.append(
            "server.tool(\n"
            f"  '{tool['name']}',\n"
            f"  '{tool['description']}',\n"
            "  async (input) => call(\n"
            f"    '{method}',\n"
            f"    '{path}',\n"
            "    input,\n"
            "  ),\n"
            ");"
        )

    return "\n".join(
        [
            "// Generated MCP server scaffold",
            "//",
            "// Contract stub: auth, outbound calls, and the structured error contract are wired;",
            "// each tool delegates to `call`. Replace placeholder logic, keep tool names and",
            "// input schemas stable once published.",
            "",
            "import { FastMCP } from 'fastmcp';",
            "",
            f"const server = new FastMCP({{ name: '{server_name}' }});",
            "",
            "const API_BASE = process.env.API_BASE ?? '';",
            "const API_TOKEN = process.env.API_TOKEN ?? '';",
            "const API_TIMEOUT = Number(process.env.API_TIMEOUT ?? 30);",
            "",
            "function requireEnv(name: string, value: string): string {",
            "  if (!value) {",
            "    throw new Error(`${name} is not set. Export it before starting this server.`);",
            "  }",
            "  return value;",
            "}",
            "",
            "async function call(method: string, path: string, input: Record<string, unknown>) {",
            "  const base = requireEnv('API_BASE', API_BASE);",
            "  const token = requireEnv('API_TOKEN', API_TOKEN);",
            "  const pathKeys = [...path.matchAll(/\\{([^}]+)\\}/g)].map((m) => m[1]);",
            "  let resolvedPath = path;",
            "  const payload: Record<string, unknown> = {};",
            "  for (const [key, value] of Object.entries(input)) {",
            "    if (pathKeys.includes(key)) {",
            "      resolvedPath = resolvedPath.replace(`{${key}}`, encodeURIComponent(String(value)));",
            "    } else {",
            "      payload[key] = value;",
            "    }",
            "  }",
            "  const url = `${base}${resolvedPath}`;",
            "  const init: RequestInit = {",
            "    method,",
            "    headers: {",
            "      Authorization: `Bearer ${token}`,",
            "      'Content-Type': 'application/json',",
            "    },",
            "  };",
            "  let fetchUrl = url;",
            "  if (method === 'GET') {",
            "    const query = new URLSearchParams(payload as Record<string, string>);",
            "    fetchUrl = `${url}?${query.toString()}`;",
            "  } else {",
            "    init.body = JSON.stringify(payload);",
            "  }",
            "  let resp: Response;",
            "  try {",
            "    resp = await fetch(fetchUrl, { ...init, signal: AbortSignal.timeout(API_TIMEOUT * 1000) });",
            "  } catch (err) {",
            "    return {",
            "      content: [",
            "        {",
            "          type: 'text',",
            "          text: JSON.stringify({",
            "            error: { code: 'transport_error', message: `${method} ${path} failed`, details: String(err) },",
            "          }),",
            "        },",
            "      ],",
            "    };",
            "  }",
            "  const text = await resp.text();",
            "  if (!resp.ok) {",
            "    return {",
            "      content: [",
            "        {",
            "          type: 'text',",
            "          text: JSON.stringify({",
            "            error: {",
            "              code: 'upstream_error',",
            "              message: `${method} ${path} failed with HTTP ${resp.status}`,",
            "              details: text,",
            "            },",
            "          }),",
            "        },",
            "      ],",
            "    };",
            "  }",
            "  return { content: [{ type: 'text', text }] };",
            "}",
            "",
            *registrations,
            "",
            "server.run();",
            "",
        ]
    )


def write_outputs(
    server_name: str,
    language: str,
    output_dir: Path,
    tools: List[Dict[str, Any]],
    warnings: Optional[List[str]] = None,
) -> GenerationSummary:
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = output_dir / "tool_manifest.json"
    manifest = {"server": server_name, "tools": tools}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    if language == "python":
        scaffold_path = output_dir / "server.py"
        scaffold_path.write_text(python_scaffold(server_name, tools), encoding="utf-8")
    else:
        scaffold_path = output_dir / "server.ts"
        scaffold_path.write_text(typescript_scaffold(server_name, tools), encoding="utf-8")

    return GenerationSummary(
        server_name=server_name,
        language=language,
        operations_total=len(tools),
        tools_generated=len(tools),
        output_dir=str(output_dir.resolve()),
        manifest_path=str(manifest_path.resolve()),
        scaffold_path=str(scaffold_path.resolve()),
        warnings=list(warnings or []),
    )


def main() -> int:
    args = parse_args()
    raw = load_raw_input(args.input)
    spec = parse_openapi(raw)
    tools, warnings = extract_tools(spec)
    if not tools:
        raise CLIError("No operations discovered in OpenAPI paths.")

    summary = write_outputs(
        server_name=args.server_name,
        language=args.language,
        output_dir=Path(args.output_dir),
        tools=tools,
        warnings=warnings,
    )

    if args.format == "json":
        print(json.dumps(asdict(summary), indent=2))
    else:
        print("MCP scaffold generated")
        print(f"- server: {summary.server_name}")
        print(f"- language: {summary.language}")
        print(f"- tools: {summary.tools_generated}")
        print(f"- manifest: {summary.manifest_path}")
        print(f"- scaffold: {summary.scaffold_path}")
        for warning in summary.warnings:
            print(f"- warning: {warning}")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CLIError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
