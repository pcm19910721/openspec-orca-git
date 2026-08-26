import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.orca_automation.client import CommandError
from tools.orca_automation.contract import TaskContract
from tools.orca_automation.preflight import inspect_preconditions


def task(source):
    return TaskContract(
        source, 1, "implementation", "sample-task", "goal", "sample-change",
        "project-root", "codex", ("types/contract.json",), (),
        ("src/a.py",), ("types/**",), ("RED", "GREEN", "VERIFY"),
        (("python", "-V"),),
    )


class FakeClient:
    def __init__(self, head=True, clean=True, runtime=True):
        self.head, self.clean, self.runtime = head, clean, runtime
        self.orca_calls = 0

    def orca(self, args):
        self.orca_calls += 1
        return {"runtime": {"state": "ready" if self.runtime else "down", "reachable": self.runtime}}

    def git(self, args, cwd=None):
        if args[:2] == ["rev-parse", "--verify"] and not self.head:
            raise CommandError("no head", ["git"] + list(args), 128)
        output = "" if self.clean or args[:1] != ["status"] else "?? file.txt\n"
        return subprocess.CompletedProcess([], 0, output, "")


class PreflightTests(unittest.TestCase):
    def make_root(self):
        temp = tempfile.TemporaryDirectory(dir=str(Path(__file__).resolve().parents[1]))
        root = Path(temp.name)
        (root / "control").mkdir()
        (root / "types").mkdir()
        (root / "openspec/changes/sample-change").mkdir(parents=True)
        (root / "types/contract.json").write_text("{}", encoding="utf-8")
        (root / "task.md").write_text("# task", encoding="utf-8")
        (root / "control/projects.json").write_text(
            '{"workspaces":[{"id":"project-root","kind":"repository","path":"."}]}',
            encoding="utf-8",
        )
        return temp, root

    def test_accepts_ready_clean_repository(self):
        temp, root = self.make_root()
        with temp:
            report = inspect_preconditions(root, (task(root / "task.md"),), FakeClient())
            self.assertTrue(report.ok)

    def test_rejects_missing_head_before_dirty_check(self):
        temp, root = self.make_root()
        with temp:
            report = inspect_preconditions(root, (task(root / "task.md"),), FakeClient(head=False))
            self.assertIn("baseline", " ".join(report.errors).lower())

    def test_rejects_dirty_parent_and_unready_runtime(self):
        temp, root = self.make_root()
        with temp:
            report = inspect_preconditions(root, (task(root / "task.md"),), FakeClient(clean=False, runtime=False))
            self.assertFalse(report.ok)
            self.assertGreaterEqual(len(report.errors), 2)


if __name__ == "__main__":
    unittest.main()
