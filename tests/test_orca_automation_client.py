import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.orca_automation.client import CommandError, ProcessClient


class FakeRunner:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, argv, cwd, timeout):
        self.calls.append((tuple(argv), str(cwd), timeout))
        return self.responses.pop(0)


def completed(code=0, stdout="", stderr=""):
    return subprocess.CompletedProcess([], code, stdout, stderr)


class ProcessClientTests(unittest.TestCase):
    def test_client_has_no_orca_lifecycle_method(self):
        self.assertFalse(hasattr(ProcessClient(), "orca"))

    def test_nonzero_command_has_bounded_diagnostic(self):
        runner = FakeRunner([completed(code=7, stderr="x" * 9000)])
        with self.assertRaises(CommandError) as raised:
            ProcessClient(runner=runner).run(["python", "-V"])
        self.assertEqual(7, raised.exception.exit_code)
        self.assertLessEqual(len(raised.exception.stderr), 4000)

    def test_runner_receives_argv_without_shell_string(self):
        runner = FakeRunner([completed(stdout="ok")])
        result = ProcessClient(runner=runner).run(["git", "status"], cwd=".")
        self.assertEqual(0, result.returncode)
        self.assertEqual(("git", "status"), runner.calls[0][0])

    @unittest.skipUnless(os.name == "nt", "Windows command shim behavior")
    def test_default_runner_resolves_cmd_shim_from_path(self):
        with tempfile.TemporaryDirectory() as folder:
            shim = Path(folder) / "project-tool.cmd"
            shim.write_text("@echo PROJECT_TOOL_OK\r\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"PATH": folder + os.pathsep + os.environ["PATH"]}):
                result = ProcessClient().run(["project-tool"])
        self.assertEqual("PROJECT_TOOL_OK", result.stdout.strip())


if __name__ == "__main__":
    unittest.main()
