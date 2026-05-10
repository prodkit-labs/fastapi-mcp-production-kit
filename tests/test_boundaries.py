from prodkit_mcp.boundaries import BoundaryError, fetch_allowed_page


def test_allowed_page_fixture() -> None:
    page = fetch_allowed_page("https://example.com/docs/mcp-safety")

    assert page.title == "MCP Safety Fixture"


def test_unlisted_url_is_denied() -> None:
    try:
        fetch_allowed_page("https://unreviewed.example/private")
    except BoundaryError as exc:
        assert str(exc) == "url_not_allowed"
    else:
        raise AssertionError("unlisted url was accepted")
