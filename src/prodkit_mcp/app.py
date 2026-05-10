from __future__ import annotations

from typing import Any

from .auth import issue_local_token
from .mcp_server import LocalToolDispatcher
from .settings import get_settings

try:
    from fastapi import Depends, FastAPI, Header
    from pydantic import BaseModel, Field
except ModuleNotFoundError:  # pragma: no cover - import guard for core-only tests
    Depends = FastAPI = Header = BaseModel = Field = None  # type: ignore[assignment]


if BaseModel is not None:

    class TokenRequest(BaseModel):
        subject_id: str = "local-developer"
        scopes: list[str] = Field(
            default_factory=lambda: ["project:read", "docs:search", "web:fetch"]
        )

    class ToolCallRequest(BaseModel):
        arguments: dict[str, Any] = Field(default_factory=dict)


def create_app() -> Any:
    if FastAPI is None:
        raise RuntimeError("Install project dependencies to run the FastAPI app.")

    settings = get_settings()
    dispatcher = LocalToolDispatcher(settings=settings)
    app = FastAPI(
        title="FastAPI MCP Production Kit",
        version="0.1.0",
        description="Local-first MCP safety demo with auth, scopes, quotas, audit, and boundaries.",
    )

    def bearer_token(authorization: str | None = Header(default=None)) -> str | None:
        if not authorization:
            return None
        prefix = "Bearer "
        if not authorization.startswith(prefix):
            return authorization
        return authorization[len(prefix) :]

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/tools")
    def list_available_tools() -> dict[str, list[dict[str, str]]]:
        return {"tools": dispatcher.list_tools()}

    @app.post("/demo/token")
    def create_demo_token(request: TokenRequest) -> dict[str, str]:
        token = issue_local_token(
            request.subject_id,
            frozenset(request.scopes),
            secret=settings.demo_token,
            ttl_seconds=settings.demo_token_ttl_seconds,
        )
        return {"access_token": token, "token_type": "bearer"}

    @app.post("/tools/{tool_name}")
    def call_tool(
        tool_name: str,
        request: ToolCallRequest,
        token: str | None = Depends(bearer_token),
    ) -> dict[str, Any]:
        return dispatcher.call_tool(tool_name, request.arguments, token)

    return app


app = create_app() if FastAPI is not None else None
