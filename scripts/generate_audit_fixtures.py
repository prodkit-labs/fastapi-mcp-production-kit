from __future__ import annotations

from pathlib import Path

from prodkit_mcp.auth import issue_local_token
from prodkit_mcp.mcp_server import LocalToolDispatcher
from prodkit_mcp.settings import get_settings


def main() -> None:
    settings = get_settings()
    dispatcher = LocalToolDispatcher(settings=settings)
    allowed = issue_local_token(
        "local-developer",
        frozenset({"project:read", "web:fetch"}),
        secret=settings.demo_token,
        ttl_seconds=settings.demo_token_ttl_seconds,
    )
    docs_only = issue_local_token(
        "docs-reader",
        frozenset({"docs:search"}),
        secret=settings.demo_token,
        ttl_seconds=settings.demo_token_ttl_seconds,
    )

    dispatcher.call_tool("read_project_status", {}, allowed)
    dispatcher.call_tool("read_project_status", {}, docs_only)
    dispatcher.call_tool("fetch_allowed_page", {"url": "https://unreviewed.example"}, allowed)
    dispatcher.call_tool("read_project_status", {}, None)
    dispatcher.audit.write_jsonl(Path("examples/fixtures/audit-events.jsonl"))


if __name__ == "__main__":
    main()
