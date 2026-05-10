from fastapi.testclient import TestClient

from prodkit_mcp.app import create_app


def test_fastapi_health_and_tool_call() -> None:
    client = TestClient(create_app())

    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/tools").json()["tools"][0]["name"] == "read_project_status"

    token_response = client.post(
        "/demo/token",
        json={
            "subject_id": "local-developer",
            "scopes": ["project:read"],
        },
    )
    assert token_response.status_code == 200
    token = token_response.json()["access_token"]

    tool_response = client.post(
        "/tools/read_project_status",
        headers={"authorization": f"Bearer {token}"},
        json={"arguments": {}},
    )

    assert tool_response.status_code == 200
    body = tool_response.json()
    assert body["ok"] is True
    assert body["result"]["status"] == "green"


def test_fastapi_denies_unscoped_tool_call() -> None:
    client = TestClient(create_app())
    token = client.post(
        "/demo/token",
        json={
            "subject_id": "docs-reader",
            "scopes": ["docs:search"],
        },
    ).json()["access_token"]

    response = client.post(
        "/tools/read_project_status",
        headers={"authorization": f"Bearer {token}"},
        json={"arguments": {}},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": False, "error": "missing_scope"}
