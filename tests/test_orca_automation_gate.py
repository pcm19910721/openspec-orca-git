import subprocess
import unittest
from pathlib import Path

from tools.orca_automation.client import CommandError
from tools.orca_automation.contract import TaskContract
from tools.orca_automation.gate import inspect_worktree


def task():
    return TaskContract(
        Path("task.md"), 1, "implementation", "sample-task", "goal", "change",
        "project-root", "codex", ("types/contract.json",), (),
        ("src/a.py",), ("types/**",), ("RED", "GREEN", "VERIFY"),
        (("python", "-V"),),
    )


class FakeClient:
    def __init__(
        self, status=" M src/a.py\0", numstat="2\t1\tsrc/a.py\n", verify=True,
        subject="", committed_paths="", committed_status="",
    ):
        self.status, self.numstat, self.verify = status, numstat, verify
        self.subject, self.committed_paths, self.committed_status = subject, committed_paths, committed_status
        self.commands = []

    def git(self, args, cwd=None):
        if args[0] == "status":
            output = self.status
        elif args[:3] == ["log", "-1", "--format=%s"]:
            output = self.subject
        elif args[:3] == ["diff-tree", "--no-commit-id", "--name-only"]:
            output = self.committed_paths
        elif args[:3] == ["diff-tree", "--no-commit-id", "--name-status"]:
            output = self.committed_status
        else:
            output = self.numstat
        return subprocess.CompletedProcess([], 0, output, "")

    def run(self, argv, cwd=None):
        self.commands.append(tuple(argv))
        if not self.verify:
            raise CommandError("failed", argv, 5, stderr="boom")
        return subprocess.CompletedProcess([], 0, "ok", "")


class GateTests(unittest.TestCase):
    def test_accepts_allowed_bounded_diff_and_exit_zero(self):
        client = FakeClient()
        report = inspect_worktree(client, task(), ".")
        self.assertTrue(report.ok)
        self.assertEqual(3, report.diff_lines)
        self.assertEqual([("python", "-V")], client.commands)

    def test_rejects_out_of_scope_file(self):
        report = inspect_worktree(FakeClient(status=" M docs/x.md\0"), task(), ".")
        self.assertFalse(report.ok)
        self.assertIn("docs/x.md", " ".join(report.errors))

    def test_rejects_more_than_300_lines(self):
        report = inspect_worktree(FakeClient(numstat="301\t0\tsrc/a.py\n"), task(), ".")
        self.assertIn("300", " ".join(report.errors))

    def test_rejects_nonzero_validation(self):
        report = inspect_worktree(FakeClient(verify=False), task(), ".")
        self.assertFalse(report.ok)
        self.assertEqual(5, report.validations[0]["exitCode"])

    def test_replays_gate_for_matching_clean_task_commit(self):
        client = FakeClient(
            status="", subject="task(sample-task): goal\n",
            committed_paths="src/a.py\n", committed_status="M\tsrc/a.py\n",
        )
        report = inspect_worktree(client, task(), ".")
        self.assertTrue(report.ok)
        self.assertEqual(("src/a.py",), report.changed_files)
        self.assertEqual(3, report.diff_lines)

    def test_rejects_unrelated_clean_head(self):
        client = FakeClient(status="", subject="unrelated commit\n", committed_paths="src/a.py\n")
        report = inspect_worktree(client, task(), ".")
        self.assertFalse(report.ok)
        self.assertIn("no file changes", " ".join(report.errors))


if __name__ == "__main__":
    unittest.main()
