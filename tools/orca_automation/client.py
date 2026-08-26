"""Narrow subprocess boundary for project validation and Git commands."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Sequence


MAX_DIAGNOSTIC = 4000
Runner = Callable[[Sequence[str], Path, int], subprocess.CompletedProcess]


class CommandError(RuntimeError):
    def __init__(
        self,
        message: str,
        argv: Sequence[str],
        exit_code: int,
        stdout: str = "",
        stderr: str = "",
    ):
        self.argv = tuple(argv)
        self.exit_code = exit_code
        self.stdout = stdout[-MAX_DIAGNOSTIC:]
        self.stderr = stderr[-MAX_DIAGNOSTIC:]
        super().__init__(message)

    def as_dict(self) -> Dict[str, Any]:
        value = {
            "message": str(self), "argv": list(self.argv), "exitCode": self.exit_code,
            "stdout": self.stdout, "stderr": self.stderr,
        }
        return value


def _default_runner(argv: Sequence[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess:
    command = list(argv)
    if os.name == "nt":
        resolved = shutil.which(command[0])
        if resolved:
            command[0] = resolved
    return subprocess.run(
        command, cwd=str(cwd), timeout=timeout, shell=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, encoding="utf-8", errors="replace",
    )


class ProcessClient:
    def __init__(
        self,
        root: str = ".",
        runner: Optional[Runner] = None,
        timeout: int = 60,
    ):
        self.root = Path(root).resolve()
        self.runner = runner or _default_runner
        self.timeout = timeout

    def _invoke(self, argv: Sequence[str], cwd: Optional[str], timeout: Optional[int]) -> subprocess.CompletedProcess:
        if isinstance(argv, (str, bytes)) or not argv or not all(isinstance(arg, str) and arg for arg in argv):
            raise ValueError("command must be a non-empty argv sequence")
        working = Path(cwd).resolve() if cwd else self.root
        try:
            result = self.runner(tuple(argv), working, timeout or self.timeout)
        except subprocess.TimeoutExpired as exc:
            raise CommandError("command timed out", argv, 124, str(exc.stdout or ""), str(exc.stderr or ""))
        except OSError as exc:
            raise CommandError("command could not start: %s" % exc, argv, 127)
        return result

    def run(self, argv: Sequence[str], cwd: Optional[str] = None, timeout: Optional[int] = None) -> subprocess.CompletedProcess:
        result = self._invoke(argv, cwd, timeout)
        if result.returncode != 0:
            raise CommandError(
                "command failed with exit code %s" % result.returncode,
                argv, result.returncode, result.stdout or "", result.stderr or "",
            )
        return result

    def git(self, args: Sequence[str], cwd: Optional[str] = None) -> subprocess.CompletedProcess:
        return self.run(["git"] + list(args), cwd=cwd)
