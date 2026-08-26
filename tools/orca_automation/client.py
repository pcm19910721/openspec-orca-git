"""Narrow subprocess boundary for Orca, Git, and validation commands."""

from __future__ import annotations

import json
import os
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
        envelope: Optional[Dict[str, Any]] = None,
    ):
        self.argv = tuple(argv)
        self.exit_code = exit_code
        self.stdout = stdout[-MAX_DIAGNOSTIC:]
        self.stderr = stderr[-MAX_DIAGNOSTIC:]
        self.envelope = envelope
        super().__init__(message)

    def as_dict(self) -> Dict[str, Any]:
        value = {
            "message": str(self), "argv": list(self.argv), "exitCode": self.exit_code,
            "stdout": self.stdout, "stderr": self.stderr,
        }
        if self.envelope is not None:
            value["orcaEnvelope"] = self.envelope
        return value


def _default_runner(argv: Sequence[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(argv), cwd=str(cwd), timeout=timeout, shell=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, encoding="utf-8", errors="replace",
    )


class ProcessClient:
    def __init__(
        self,
        root: str = ".",
        orca_executable: Optional[str] = None,
        runner: Optional[Runner] = None,
        timeout: int = 60,
    ):
        self.root = Path(root).resolve()
        self.orca_executable = orca_executable or os.environ.get("ORCA_CLI_COMMAND") or "orca"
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

    def orca(self, args: Sequence[str], timeout: Optional[int] = None) -> Dict[str, Any]:
        argv = [self.orca_executable] + list(args)
        if "--json" not in argv:
            argv.append("--json")
        result = self._invoke(argv, None, timeout)
        try:
            envelope = json.loads(result.stdout)
        except (TypeError, json.JSONDecodeError) as exc:
            message = "command failed with exit code %s" % result.returncode if result.returncode else "invalid Orca JSON: %s" % exc
            raise CommandError(message, argv, result.returncode or 2, result.stdout or "", result.stderr or "")
        if not isinstance(envelope, dict) or envelope.get("ok") is not True:
            error = envelope.get("error", {}) if isinstance(envelope, dict) else {}
            code = error.get("code", "orca_error") if isinstance(error, dict) else "orca_error"
            raise CommandError(
                "Orca returned %s" % code, argv, result.returncode or 1,
                result.stdout or "", result.stderr or "",
                envelope=envelope if isinstance(envelope, dict) else None,
            )
        if result.returncode != 0:
            raise CommandError(
                "command failed with exit code %s" % result.returncode,
                argv, result.returncode, result.stdout or "", result.stderr or "", envelope=envelope,
            )
        value = envelope.get("result")
        if not isinstance(value, dict):
            raise CommandError("Orca result must be an object", argv, 2, result.stdout or "", result.stderr or "")
        return value

    def git(self, args: Sequence[str], cwd: Optional[str] = None) -> subprocess.CompletedProcess:
        return self.run(["git"] + list(args), cwd=cwd)
