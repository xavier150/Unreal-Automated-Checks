"""Diagnostic records produced by automated checks."""

import dataclasses
import enum
from typing import List, Tuple


class IssueSeverity(enum.Enum):
    MESSAGE = "message"
    WARNING = "warning"
    ERROR = "error"


@dataclasses.dataclass(frozen=True)
class CheckIssue:
    severity: IssueSeverity
    message: str


class CheckLog:
    def __init__(self) -> None:
        self._entries: List[CheckIssue] = []

    @property
    def entries(self) -> Tuple[CheckIssue, ...]:
        return tuple(self._entries)

    def clear(self) -> None:
        self._entries.clear()

    def clear_issues(self) -> None:
        self._entries[:] = [
            entry for entry in self._entries if entry.severity == IssueSeverity.MESSAGE
        ]

    def add(self, severity: IssueSeverity, message: str) -> str:
        self._entries.append(CheckIssue(severity, message))
        return message

    def count(self, severity: IssueSeverity) -> int:
        return sum(entry.severity == severity for entry in self._entries)
