"""Diagnostic records produced by automated checks."""

import dataclasses
import enum


class IssueSeverity(enum.Enum):
    WARNING = "warning"
    ERROR = "error"


@dataclasses.dataclass(frozen=True)
class CheckIssue:
    severity: IssueSeverity
    message: str
