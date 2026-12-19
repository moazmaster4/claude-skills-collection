# Python MCP Server Template

Minimal hand-written starting point. The generated scaffold (`openapi_to_mcp.py`) is a richer
version of this — use this when you are writing a single tool by hand.

```python
import os
import urllib.parse

import httpx
from fastmcp import FastMCP

mcp = FastMCP(name="my-server")
API_BASE = os.environ["API_BASE"]
API_TOKEN = os.environ["API_TOKEN"]


@mcp.tool()
def list_items(input: dict) -> dict:
    """List items with optional filtering."""
    with httpx.Client(
        base_url=API_BASE,
        timeout=float(os.environ.get("API_TIMEOUT", "30")),
        headers={"Authorization": f"Bearer {API_TOKEN}"},
    ) as client:
        resp = client.get("/items", params=input)
        if resp.status_code >= 400:
            return {"error": {"code": "upstream_error", "message": "List failed", "details": resp.text}}
        return resp.json()


@mcp.tool()
def get_item(input: dict) -> dict:
    """Retrieve one item by id."""
    # Interpolate path parameters and keep them OUT of the query string or body.
    path = "/items/{id}".replace("{id}", urllib.parse.quote(str(input["id"]), safe=""))
    with httpx.Client(
        base_url=API_BASE,
        timeout=float(os.environ.get("API_TIMEOUT", "30")),
        headers={"Authorization": f"Bearer {API_TOKEN}"},
    ) as client:
        resp = client.get(path)
        if resp.status_code >= 400:
            return {"error": {"code": "upstream_error", "message": "Get failed", "details": resp.text}}
        return resp.json()


if __name__ == "__main__":
    mcp.run()
```

Notes:

- Secrets come from env (`API_BASE`, `API_TOKEN`), never from the tool schema.
- Every upstream failure returns `{"error": {"code", "message", "details"}}` so an agent can
  recover programmatically instead of receiving an opaque exception.
- Path placeholders must be interpolated; sending the literal `{id}` is the most common
  hand-written bug and produces silent 404s.
