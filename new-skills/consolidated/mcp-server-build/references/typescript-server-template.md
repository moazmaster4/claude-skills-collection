# TypeScript MCP Server Template

Minimal hand-written starting point. The generated scaffold (`openapi_to_mcp.py`) is a richer
version of this — use this when you are writing a single tool by hand.

```ts
import { FastMCP } from "fastmcp";

const server = new FastMCP({ name: "my-server" });

const API_BASE = process.env.API_BASE ?? "";
const API_TOKEN = process.env.API_TOKEN ?? "";

server.tool(
  "list_items",
  "List items from upstream service",
  async (input) => {
    const resp = await fetch(`${API_BASE}/items?${new URLSearchParams(input as Record<string, string>)}`, {
      headers: { Authorization: `Bearer ${API_TOKEN}` },
    });
    const text = await resp.text();
    if (!resp.ok) {
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            error: { code: "upstream_error", message: `List failed with HTTP ${resp.status}`, details: text },
          }),
        }],
      };
    }
    return { content: [{ type: "text", text }] };
  }
);

server.tool(
  "get_item",
  "Retrieve one item by id",
  async (input) => {
    // Interpolate path parameters and keep them OUT of the query string or body.
    const path = "/items/{id}".replace("{id}", encodeURIComponent(String(input.id)));
    const resp = await fetch(`${API_BASE}${path}`, {
      headers: { Authorization: `Bearer ${API_TOKEN}` },
    });
    const text = await resp.text();
    if (!resp.ok) {
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            error: { code: "upstream_error", message: `Get failed with HTTP ${resp.status}`, details: text },
          }),
        }],
      };
    }
    return { content: [{ type: "text", text }] };
  }
);

server.run();
```

Notes:

- Secrets come from env (`API_BASE`, `API_TOKEN`), never from the tool schema.
- Every upstream failure returns `{ error: { code, message, details } }` so an agent can recover
  programmatically instead of receiving an opaque exception.
- Path placeholders must be interpolated; sending the literal `{id}` is the most common
  hand-written bug and produces silent 404s.
