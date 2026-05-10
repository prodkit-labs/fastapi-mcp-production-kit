from __future__ import annotations

import json

from prodkit_mcp.auth import issue_local_token
from prodkit_mcp.mcp_server import LocalToolDispatcher
from prodkit_mcp.settings import get_settings


def main() -> None:
    settings = get_settings()
    token = issue_local_token(
        "local-developer",
        frozenset({"project:read", "docs:search", "web:fetch"}),
        secret=settings.demo_token,
        ttl_seconds=settings.demo_token_ttl_seconds,
    )
    dispatcher = LocalToolDispatcher(settings=settings)
    calls = [
        ("read_project_status", {}),
        ("search_docs_fixture", {"query": "boundaries"}),
        ("fetch_allowed_page", {"url": "https://example.com/docs/mcp-safety"}),
    ]
    for tool_name, arguments in calls:
        result = dispatcher.call_tool(tool_name, arguments, token)
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
