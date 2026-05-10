import json

from prodkit_mcp.audit import AuditRecorder


def test_audit_jsonl_contains_required_fields(tmp_path) -> None:
    recorder = AuditRecorder()
    recorder.record(
        tool_name="read_project_status",
        subject_id="developer",
        auth_result="allowed",
        scope_result="allowed",
        quota_result="allowed",
        boundary_result="allowed",
        outcome="allowed",
        reason="ok",
    )

    output = tmp_path / "audit.jsonl"
    recorder.write_jsonl(output)
    event = json.loads(output.read_text(encoding="utf-8"))

    assert event["tool_name"] == "read_project_status"
    assert event["subject_id"] == "developer"
    assert event["request_id"]
    assert event["timestamp"]
