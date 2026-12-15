"""Common interface and diagnostics for automated checks."""

import abc
from typing import Optional, Tuple

from . import bpl
from . import config
from . import diagnostics
from .diagnostics import CheckIssue
from .diagnostics import IssueSeverity


class BaseCheck(abc.ABC):
    name: str

    def __init__(self) -> None:
        object.__setattr__(self, "_log", diagnostics.CheckLog())

    @property
    def messages(self) -> Tuple[CheckIssue, ...]:
        return self._log.entries

    @property
    def issues(self) -> Tuple[CheckIssue, ...]:
        return tuple(entry for entry in self._log.entries if entry.severity != IssueSeverity.MESSAGE)

    def clear_issues(self) -> None:
        self._log.clear_issues()

    def add_message(self, message: str) -> str:
        return self._log.add(IssueSeverity.MESSAGE, message)

    def log_message(self, message: str) -> None:
        print(self.add_message(message))

    def add_warning(self, message: str) -> str:
        return self._log.add(IssueSeverity.WARNING, message)

    def add_error(self, message: str) -> str:
        return self._log.add(IssueSeverity.ERROR, message)

    def run_check(self) -> Optional[bool]:
        """Run the check and report its diagnostics and elapsed time."""
        self._log.clear()
        timer = bpl.utils.CounterTimer()
        print(f'############### Starting "{self.name}" checks ###############')
        try:
            try:
                result = self._run_check()
            except Exception as error:
                print(self.add_error(f"Check failed: {error}"))
                raise
            finally:
                print(
                    f"Summary: {self._log.count(IssueSeverity.MESSAGE)} Messages, "
                    f"{self._log.count(IssueSeverity.WARNING)} Warnings, "
                    f"{self._log.count(IssueSeverity.ERROR)} Errors | "
                    f"completed in {timer.get_str_time()}."
                )
            self._run_post_check()
            return result
        finally:
            if config.ADD_SPACE_BETWEEN_CHECKS:
                print()

    @abc.abstractmethod
    def _run_check(self) -> Optional[bool]:
        """Implement the check, preserving its optional success result."""

    def _run_post_check(self) -> None:
        """Perform optional actions after reporting the check results."""
