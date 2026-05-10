from __future__ import annotations

from dataclasses import dataclass

from .auth import Subject


class ScopeError(Exception):
    """Raised when a subject lacks the scope required by a tool."""


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    required_scope: str
    description: str


TOOLS: dict[str, ToolDefinition] = {
    "read_project_status": ToolDefinition(
        name="read_project_status",
        required_scope="project:read",
        description="Read a synthetic project status record.",
    ),
    "search_docs_fixture": ToolDefinition(
        name="search_docs_fixture",
        required_scope="docs:search",
        description="Search a bundled documentation fixture.",
    ),
    "fetch_allowed_page": ToolDefinition(
        name="fetch_allowed_page",
        required_scope="web:fetch",
        description="Fetch a bounded local page fixture by URL.",
    ),
}


def list_tools() -> list[dict[str, str]]:
    return [
        {
            "name": tool.name,
            "required_scope": tool.required_scope,
            "description": tool.description,
        }
        for tool in TOOLS.values()
    ]


def require_scope(subject: Subject, tool_name: str) -> None:
    tool = TOOLS.get(tool_name)
    if tool is None:
        raise ScopeError("unknown_tool")
    if tool.required_scope not in subject.scopes:
        raise ScopeError("missing_scope")
