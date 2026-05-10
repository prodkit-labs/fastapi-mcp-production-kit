from prodkit_mcp.quotas import InMemoryQuotaStore, QuotaError


def test_quota_consumes_until_exhausted() -> None:
    store = InMemoryQuotaStore(limit=2)

    assert store.check_and_consume("developer", "read_project_status") == 1
    assert store.check_and_consume("developer", "read_project_status") == 0

    try:
        store.check_and_consume("developer", "read_project_status")
    except QuotaError as exc:
        assert str(exc) == "quota_exceeded"
    else:
        raise AssertionError("exhausted quota was accepted")


def test_quota_reset() -> None:
    store = InMemoryQuotaStore(limit=1)
    store.check_and_consume("developer", "read_project_status")
    store.reset("developer", "read_project_status")

    assert store.remaining("developer", "read_project_status") == 1
