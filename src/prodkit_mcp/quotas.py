from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field


class QuotaError(Exception):
    """Raised when a subject has exhausted a local tool quota."""


@dataclass
class InMemoryQuotaStore:
    limit: int
    usage: dict[tuple[str, str], int] = field(default_factory=lambda: defaultdict(int))

    def check_and_consume(self, subject_id: str, tool_name: str) -> int:
        key = (subject_id, tool_name)
        used = self.usage[key]
        if used >= self.limit:
            raise QuotaError("quota_exceeded")
        self.usage[key] = used + 1
        return self.limit - self.usage[key]

    def remaining(self, subject_id: str, tool_name: str) -> int:
        return max(0, self.limit - self.usage[(subject_id, tool_name)])

    def reset(self, subject_id: str | None = None, tool_name: str | None = None) -> None:
        if subject_id is None and tool_name is None:
            self.usage.clear()
            return
        for key in list(self.usage):
            subject_matches = subject_id is None or key[0] == subject_id
            tool_matches = tool_name is None or key[1] == tool_name
            if subject_matches and tool_matches:
                self.usage.pop(key)
