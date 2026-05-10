# Scopes

Scopes are assigned per tool.

| Tool | Scope |
| --- | --- |
| `read_project_status` | `project:read` |
| `search_docs_fixture` | `docs:search` |
| `fetch_allowed_page` | `web:fetch` |

The local FastAPI app exposes the same mapping at `GET /tools` so callers can
discover required scopes before making tool calls.

Use narrow scopes for tools that can read private data, trigger actions, or
access network resources. Avoid a single broad server-wide permission when tool
impact differs.
