from __future__ import annotations

from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class Settings:
    demo_token: str = "local-demo-token"
    demo_token_ttl_seconds: int = 3600
    quota_limit: int = 5


def get_settings() -> Settings:
    return Settings(
        demo_token=getenv("MCP_DEMO_TOKEN", "local-demo-token"),
        demo_token_ttl_seconds=int(getenv("MCP_DEMO_TOKEN_TTL_SECONDS", "3600")),
        quota_limit=int(getenv("MCP_QUOTA_LIMIT", "5")),
    )
