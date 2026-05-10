from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


@dataclass(frozen=True)
class AuditEvent:
    timestamp: str
    request_id: str
    tool_name: str
    subject_id: str | None
    auth_result: str
    scope_result: str
    quota_result: str
    boundary_result: str
    outcome: str
    reason: str
    metadata: dict[str, str] = field(default_factory=dict)


class AuditRecorder:
    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def record(
        self,
        *,
        tool_name: str,
        subject_id: str | None,
        auth_result: str = "not_checked",
        scope_result: str = "not_checked",
        quota_result: str = "not_checked",
        boundary_result: str = "not_checked",
        outcome: str,
        reason: str,
        metadata: dict[str, str] | None = None,
    ) -> AuditEvent:
        event = AuditEvent(
            timestamp=datetime.now(UTC).isoformat(),
            request_id=str(uuid4()),
            tool_name=tool_name,
            subject_id=subject_id,
            auth_result=auth_result,
            scope_result=scope_result,
            quota_result=quota_result,
            boundary_result=boundary_result,
            outcome=outcome,
            reason=reason,
            metadata=metadata or {},
        )
        self.events.append(event)
        return event

    def write_jsonl(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(json.dumps(asdict(event), sort_keys=True) + "\n" for event in self.events),
            encoding="utf-8",
        )
