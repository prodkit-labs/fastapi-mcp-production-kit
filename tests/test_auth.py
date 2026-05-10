from prodkit_mcp.auth import AuthError, authenticate_local_token, issue_local_token


def test_local_token_round_trip() -> None:
    token = issue_local_token(
        "developer",
        frozenset({"project:read"}),
        secret="secret",
        ttl_seconds=60,
        now=100,
    )

    subject = authenticate_local_token(token, secret="secret", now=120)

    assert subject.subject_id == "developer"
    assert subject.scopes == frozenset({"project:read"})


def test_expired_token_is_rejected() -> None:
    token = issue_local_token(
        "developer",
        frozenset({"project:read"}),
        secret="secret",
        ttl_seconds=10,
        now=100,
    )

    try:
        authenticate_local_token(token, secret="secret", now=111)
    except AuthError as exc:
        assert str(exc) == "expired_token"
    else:
        raise AssertionError("expired token was accepted")
