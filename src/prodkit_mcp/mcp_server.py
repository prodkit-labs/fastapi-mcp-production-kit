from __future__ import annotations

from typing import Any

from .audit import AuditRecorder
from .auth import AuthError, authenticate_local_token
from .boundaries import BoundaryError, fetch_allowed_page
from .quotas import InMemoryQuotaStore, QuotaError
from .scopes import ScopeError, list_tools, require_scope
from .settings import Settings, get_settings

DOCS_FIXTURE = [
    {
        "id": "security-model",
        "title": "Security model",
        "body": "Every tool call passes auth, scopes, quotas, and audit recording.",
    },
    {
        "id": "web-access-boundaries",
        "title": "Web access boundaries",
        "body": "The default policy denies arbitrary outbound URLs.",
    },
]

PROJECT_STATUS = {
    "project": "local MCP safety demo",
    "status": "green",
    "notes": "Synthetic fixture for local development.",
}


class LocalToolDispatcher:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        quota_store: InMemoryQuotaStore | None = None,
        audit: AuditRecorder | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.quota_store = quota_store or InMemoryQuotaStore(limit=self.settings.quota_limit)
        self.audit = audit or AuditRecorder()

    def list_tools(self) -> list[dict[str, str]]:
        return list_tools()

    def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        token: str | None,
    ) -> dict[str, Any]:
        subject_id: str | None = None
        try:
            subject = authenticate_local_token(token, secret=self.settings.demo_token)
            subject_id = subject.subject_id
        except AuthError as exc:
            self.audit.record(
                tool_name=tool_name,
                subject_id=None,
                auth_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            require_scope(subject, tool_name)
        except ScopeError as exc:
            self.audit.record(
                tool_name=tool_name,
                subject_id=subject_id,
                auth_result="allowed",
                scope_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            remaining = self.quota_store.check_and_consume(subject_id, tool_name)
        except QuotaError as exc:
            self.audit.record(
                tool_name=tool_name,
                subject_id=subject_id,
                auth_result="allowed",
                scope_result="allowed",
                quota_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        try:
            result = self._execute_tool(tool_name, arguments)
        except BoundaryError as exc:
            self.audit.record(
                tool_name=tool_name,
                subject_id=subject_id,
                auth_result="allowed",
                scope_result="allowed",
                quota_result="allowed",
                boundary_result="denied",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        self.audit.record(
            tool_name=tool_name,
            subject_id=subject_id,
            auth_result="allowed",
            scope_result="allowed",
            quota_result="allowed",
            boundary_result="allowed",
            outcome="allowed",
            reason="ok",
            metadata={"remaining_quota": str(remaining)},
        )
        return {"ok": True, "remaining_quota": remaining, "result": result}

    def _execute_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if tool_name == "read_project_status":
            return PROJECT_STATUS
        if tool_name == "search_docs_fixture":
            query = str(arguments.get("query", "")).lower()
            matches = [
                doc
                for doc in DOCS_FIXTURE
                if query in doc["body"].lower() or query in doc["title"].lower()
            ]
            return {"matches": matches}
        if tool_name == "fetch_allowed_page":
            page = fetch_allowed_page(str(arguments.get("url", "")))
            return {"url": page.url, "title": page.title, "body": page.body}
        raise ScopeError("unknown_tool")


def create_mcp_server() -> object:
    """Create an optional FastMCP server when the MCP SDK is installed.

    The local dispatcher above is the default testable path. This adapter keeps
    the repo ready for the official SDK without making the quickstart depend on
    a remote service.
    """
    try:
        from mcp.server.fastmcp import FastMCP  # type: ignore[import-not-found]
    except ModuleNotFoundError as exc:
        raise RuntimeError("Install the optional mcp extra to create a FastMCP server.") from exc

    dispatcher = LocalToolDispatcher()
    server = FastMCP("fastapi-mcp-production-kit")

    @server.tool()
    def read_project_status(token: str) -> dict[str, Any]:
        return dispatcher.call_tool("read_project_status", {}, token)

    @server.tool()
    def search_docs_fixture(query: str, token: str) -> dict[str, Any]:
        return dispatcher.call_tool("search_docs_fixture", {"query": query}, token)

    @server.tool()
    def fetch_allowed_page(url: str, token: str) -> dict[str, Any]:
        return dispatcher.call_tool("fetch_allowed_page", {"url": url}, token)

    return server
