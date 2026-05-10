from __future__ import annotations

from dataclasses import dataclass


class BoundaryError(Exception):
    """Raised when a web-access request violates the local allow-list."""


@dataclass(frozen=True)
class PageFixture:
    url: str
    title: str
    body: str


SAFE_PAGES: dict[str, PageFixture] = {
    "https://example.com/docs/mcp-safety": PageFixture(
        url="https://example.com/docs/mcp-safety",
        title="MCP Safety Fixture",
        body="Use auth, scopes, audit events, and quotas before exposing tools.",
    ),
    "https://example.com/docs/web-boundaries": PageFixture(
        url="https://example.com/docs/web-boundaries",
        title="Web Boundaries Fixture",
        body="Default deny outbound web access and allow only reviewed targets.",
    ),
}


def fetch_allowed_page(url: str) -> PageFixture:
    try:
        return SAFE_PAGES[url]
    except KeyError as exc:
        raise BoundaryError("url_not_allowed") from exc
