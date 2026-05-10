from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderResult:
    provider: str
    status: str
    error_class: str | None
    retry_allowed: bool
    fallback_to: str | None


def choose_fallback(primary: ProviderResult, fallback_provider: str) -> ProviderResult:
    if primary.status == "ok":
        return ProviderResult(
            provider=primary.provider,
            status="ok",
            error_class=None,
            retry_allowed=False,
            fallback_to=None,
        )
    return ProviderResult(
        provider=primary.provider,
        status="fallback_selected",
        error_class=primary.error_class,
        retry_allowed=primary.retry_allowed,
        fallback_to=fallback_provider,
    )
