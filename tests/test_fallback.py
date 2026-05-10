from prodkit_mcp.fallback import ProviderResult, choose_fallback


def test_fallback_records_decision() -> None:
    result = choose_fallback(
        ProviderResult(
            provider="local-primary",
            status="error",
            error_class="timeout",
            retry_allowed=True,
            fallback_to=None,
        ),
        "local-secondary",
    )

    assert result.status == "fallback_selected"
    assert result.fallback_to == "local-secondary"
