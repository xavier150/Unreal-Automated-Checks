"""Common interface and diagnostics for automated checks."""

import abc
from typing import List, Optional, Tuple

from .diagnostics import CheckIssue
from .diagnostics import IssueSeverity


class BaseCheck(abc.ABC):
    name: str

    def __init__(self) -> None:
        self._issues: List[CheckIssue] = []

    @property
    def issues(self) -> Tuple[CheckIssue, ...]:
        return tuple(self._issues)

    def clear_issues(self) -> None:
        self._issues.clear()

    def add_warning(self, message: str) -> str:
        self._issues.append(CheckIssue(IssueSeverity.WARNING, message))
        return message

    def add_error(self, message: str) -> str:
        self._issues.append(CheckIssue(IssueSeverity.ERROR, message))
        return message

    @abc.abstractmethod
    def run_check(self) -> Optional[bool]:
        """Run the check, preserving its optional success result."""
