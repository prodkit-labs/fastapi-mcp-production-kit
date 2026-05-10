from prodkit_mcp.auth import Subject
from prodkit_mcp.scopes import ScopeError, require_scope


def test_scope_allows_matching_tool() -> None:
    require_scope(Subject("developer", frozenset({"docs:search"})), "search_docs_fixture")


def test_scope_denies_missing_scope() -> None:
    try:
        require_scope(Subject("developer", frozenset({"project:read"})), "search_docs_fixture")
    except ScopeError as exc:
        assert str(exc) == "missing_scope"
    else:
        raise AssertionError("missing scope was accepted")
