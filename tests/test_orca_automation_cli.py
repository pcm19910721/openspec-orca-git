import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.orca_automation.__main__ import main
from tools.orca_automation.actions import cleanup_worktree, commit_and_merge
from tools.orca_automation.client import CommandError, ProcessClient
from tools.orca_automation.contract import TaskContract


class FakeClient:
    def __init__(self):
        self.git_calls = []
        self.orca_calls = []

    def git(self, args, cwd=None):
        self.git_calls.append((tuple(args), str(cwd)))
        if args[:2] == ["branch", "--show-current"]:
            return subprocess.CompletedProcess([], 0, "task-branch\n", "")
        if args[:2] == ["rev-parse", "HEAD"]:
            value = "worker-head\n" if str(cwd) == "worker" else "parent-head\n"
            return subprocess.CompletedProcess([], 0, value, "")
        if args[:3] == ["rev-list", "--parents", "-n"]:
            return subprocess.CompletedProcess([], 0, "merge-head parent-head worker-head\n", "")
        if args[:2] == ["merge-tree", "--write-tree"]:
            return subprocess.CompletedProcess([], 0, "tree-id\n", "")
        return subprocess.CompletedProcess([], 0, "", "")

    def orca(self, args, timeout=None):
        self.orca_calls.append(tuple(args))
        return {"runtime": {"state": "ready", "reachable": True}}


def task(source=Path("task.md")):
    return TaskContract(
        source, 1, "implementation", "sample-task", "goal", "sample-change",
        "project-root", "codex", ("types/c.json",), (), ("src/a.py",),
        ("types/**",), ("RED", "GREEN", "VERIFY"), (("python", "-V"),),
    )


class ActionAndCliTests(unittest.TestCase):
    def test_commit_and_merge_never_resets_or_pushes(self):
        client = FakeClient()
        commit_and_merge(client, task(), "worker", "parent")
        flattened = [arg for call, _ in client.git_calls for arg in call]
        self.assertIn("commit", flattened)
        self.assertIn("merge-tree", flattened)
        self.assertIn("merge", flattened)
        self.assertIn("rev-list", flattened)
        self.assertNotIn("reset", flattened)
        self.assertNotIn("push", flattened)

    def test_conflict_preflight_keeps_parent_unchanged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            parent = root / "repo"; parent.mkdir()
            worker = root / "worker"
            self._git(parent, "init", "-b", "master")
            self._git(parent, "config", "user.name", "Test")
            self._git(parent, "config", "user.email", "test@example.invalid")
            (parent / "src").mkdir(); (parent / "src/a.py").write_text("base\n", encoding="utf-8")
            self._git(parent, "add", "src/a.py"); self._git(parent, "commit", "-m", "base")
            self._git(parent, "worktree", "add", "-b", "task-branch", str(worker))
            (parent / "src/a.py").write_text("parent\n", encoding="utf-8")
            self._git(parent, "commit", "-am", "parent")
            (worker / "src/a.py").write_text("worker\n", encoding="utf-8")
            before = self._git(parent, "rev-parse", "HEAD").stdout.strip()
            with self.assertRaises(CommandError):
                commit_and_merge(ProcessClient(root=str(parent)), task(), str(worker), str(parent))
            self.assertEqual(before, self._git(parent, "rev-parse", "HEAD").stdout.strip())
            self.assertEqual("", self._git(parent, "status", "--porcelain").stdout.strip())

    def test_clean_merge_has_expected_parents_and_clean_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            parent = root / "repo"; parent.mkdir()
            worker = root / "worker"
            self._git(parent, "init", "-b", "master")
            self._git(parent, "config", "user.name", "Test")
            self._git(parent, "config", "user.email", "test@example.invalid")
            (parent / "src").mkdir(); (parent / "src/a.py").write_text("base\n", encoding="utf-8")
            self._git(parent, "add", "src/a.py"); self._git(parent, "commit", "-m", "base")
            parent_head = self._git(parent, "rev-parse", "HEAD").stdout.strip()
            self._git(parent, "worktree", "add", "-b", "task-branch", str(worker))
            (worker / "src/a.py").write_text("worker\n", encoding="utf-8")
            commit_and_merge(ProcessClient(root=str(parent)), task(), str(worker), str(parent))
            worker_head = self._git(worker, "rev-parse", "HEAD").stdout.strip()
            parents = self._git(parent, "rev-list", "--parents", "-n", "1", "HEAD").stdout.split()
            self.assertEqual([parent_head, worker_head], parents[1:])
            self.assertEqual("", self._git(parent, "status", "--porcelain").stdout.strip())

    @staticmethod
    def _git(cwd, *args):
        return subprocess.run(
            ["git"] + list(args), cwd=str(cwd), check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def test_cleanup_targets_exact_orca_worktree(self):
        client = FakeClient()
        cleanup_worktree(client, "repo::E:/work")
        self.assertEqual(("worktree", "rm", "--worktree", "id:repo::E:/work", "--force"), client.orca_calls[0])

    def test_default_cli_only_runs_read_only_preflight(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "control").mkdir(); (root / "types").mkdir()
            (root / "openspec/changes/sample-change").mkdir(parents=True)
            (root / "types/c.json").write_text("{}", encoding="utf-8")
            (root / "control/projects.json").write_text(
                '{"workspaces":[{"id":"project-root","kind":"repository","path":"."}]}', encoding="utf-8"
            )
            spec = root / "task.md"
            raw = {
                "schemaVersion": 1, "kind": "implementation", "taskId": "sample-task",
                "objective": "goal", "changeId": "sample-change", "workspaceId": "project-root",
                "agent": "codex", "contractRefs": ["types/c.json"], "dependsOn": [],
                "allowedFiles": ["src/a.py"], "forbiddenFiles": ["types/**"],
                "checklist": ["RED", "GREEN", "VERIFY"], "validation": [["python", "-V"]]
            }
            spec.write_text("<!-- orca-contract:start -->\n```json\n%s\n```\n<!-- orca-contract:end -->" % json.dumps(raw), encoding="utf-8")
            client = FakeClient()
            self.assertEqual(0, main([str(spec), "--root", str(root)], client=client))
            self.assertEqual([("status",)], client.orca_calls)

    def test_cleanup_requires_merge(self):
        self.assertEqual(2, main(["task.md", "--cleanup"], client=FakeClient()))


if __name__ == "__main__":
    unittest.main()
