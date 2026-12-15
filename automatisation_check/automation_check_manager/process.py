"""Stream a subprocess log to a check-provided line detector."""

import subprocess
from pathlib import Path
from typing import Callable, Mapping, Sequence, TextIO, Union


def run_process(
    command: Sequence[str],
    *,
    cwd: Union[str, Path],
    env: Mapping[str, str],
    stdout: TextIO,
    on_line: Callable[[str], None],
) -> subprocess.CompletedProcess[str]:
    """Write merged output to stdout and inspect each line as it arrives."""
    with subprocess.Popen(
        command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    ) as process:
        assert process.stdout is not None
        try:
            for line in process.stdout:
                stdout.write(line)
                stdout.flush()
                on_line(line)
            returncode = process.wait()
        except BaseException:
            if process.poll() is None:
                process.terminate()
            process.wait()
            raise
    return subprocess.CompletedProcess(command, returncode)
