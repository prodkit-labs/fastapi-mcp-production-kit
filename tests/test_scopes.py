from prodkit_mcp.auth import Subject
from prodkit_mcp.scopes import ScopeError, list_tools, require_scope


def test_list_tools_exposes_public_tool_metadata() -> None:
    tools = list_tools()

    assert {tool["name"] for tool in tools} == {
        "read_project_status",
        "search_docs_fixture",
        "fetch_allowed_page",
    }
    assert all(tool["required_scope"] for tool in tools)


def test_scope_allows_matching_tool() -> None:
    require_scope(Subject("developer", frozenset({"docs:search"})), "search_docs_fixture")


def test_scope_denies_missing_scope() -> None:
    try:
        require_scope(Subject("developer", frozenset({"project:read"})), "search_docs_fixture")
    except ScopeError as exc:
        assert str(exc) == "missing_scope"
    else:
        raise AssertionError("missing scope was accepted")
