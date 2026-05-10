from prodkit_mcp.audit import AuditRecorder
from prodkit_mcp.auth import issue_local_token
from prodkit_mcp.mcp_server import LocalToolDispatcher
from prodkit_mcp.quotas import InMemoryQuotaStore
from prodkit_mcp.settings import Settings


def make_token(scopes: frozenset[str]) -> str:
    return issue_local_token(
        "developer",
        scopes,
        secret="test-secret",
        ttl_seconds=60,
    )


def make_dispatcher(limit: int = 5) -> LocalToolDispatcher:
    return LocalToolDispatcher(
        settings=Settings(demo_token="test-secret", demo_token_ttl_seconds=60, quota_limit=limit),
        quota_store=InMemoryQuotaStore(limit=limit),
        audit=AuditRecorder(),
    )


def test_dispatcher_allows_scoped_tool_call() -> None:
    dispatcher = make_dispatcher()
    token = make_token(frozenset({"project:read"}))

    result = dispatcher.call_tool("read_project_status", {}, token)

    assert result["ok"] is True
    assert result["result"]["status"] == "green"
    assert dispatcher.audit.events[-1].outcome == "allowed"


def test_dispatcher_denies_missing_token() -> None:
    dispatcher = make_dispatcher()

    result = dispatcher.call_tool("read_project_status", {}, None)

    assert result == {"ok": False, "error": "missing_token"}
    assert dispatcher.audit.events[-1].auth_result == "denied"


def test_dispatcher_denies_missing_scope() -> None:
    dispatcher = make_dispatcher()
    token = make_token(frozenset({"docs:search"}))

    result = dispatcher.call_tool("read_project_status", {}, token)

    assert result == {"ok": False, "error": "missing_scope"}
    assert dispatcher.audit.events[-1].scope_result == "denied"


def test_dispatcher_denies_quota_exhaustion() -> None:
    dispatcher = make_dispatcher(limit=1)
    token = make_token(frozenset({"project:read"}))

    assert dispatcher.call_tool("read_project_status", {}, token)["ok"] is True
    result = dispatcher.call_tool("read_project_status", {}, token)

    assert result == {"ok": False, "error": "quota_exceeded"}
    assert dispatcher.audit.events[-1].quota_result == "denied"


def test_dispatcher_denies_web_boundary() -> None:
    dispatcher = make_dispatcher()
    token = make_token(frozenset({"web:fetch"}))

    result = dispatcher.call_tool(
        "fetch_allowed_page",
        {"url": "https://unreviewed.example"},
        token,
    )

    assert result == {"ok": False, "error": "url_not_allowed"}
    assert dispatcher.audit.events[-1].boundary_result == "denied"
