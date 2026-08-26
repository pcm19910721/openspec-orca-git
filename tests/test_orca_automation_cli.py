import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tools.orca_automation.__main__ import _emit, main
from tools.orca_automation.actions import commit_and_merge, integrate_change
from tools.orca_automation.client import CommandError, ProcessClient
from tools.orca_automation.contract import TaskContract


class FakeClient:
    def __init__(self):
        self.git_calls = []
        self.run_calls = []

    def git(self, args, cwd=None):
        self.git_calls.append((tuple(args), str(cwd)))
        if args[:2] == ["status", "--porcelain=v1"]:
            return subprocess.CompletedProcess([], 0, " M src/a.py\0", "")
        if args[:2] == ["status", "--porcelain"] and "--" in args:
            return subprocess.CompletedProcess([], 0, " M src/a.py\n", "")
        if args[:1] == ["diff"]:
            return subprocess.CompletedProcess([], 0, "1\t0\tsrc/a.py\n", "")
        if args[:2] == ["branch", "--show-current"]:
            return subprocess.CompletedProcess([], 0, "task-branch\n", "")
        if args[:2] == ["rev-parse", "HEAD"]:
            value = "worker-head\n" if Path(cwd).name == "worker" else "parent-head\n"
            return subprocess.CompletedProcess([], 0, value, "")
        if args[:3] == ["rev-list", "--parents", "-n"]:
            return subprocess.CompletedProcess([], 0, "merge-head parent-head worker-head\n", "")
        if args[:2] == ["merge-tree", "--write-tree"]:
            return subprocess.CompletedProcess([], 0, "tree-id\n", "")
        return subprocess.CompletedProcess([], 0, "", "")

    def run(self, args, cwd=None):
        self.run_calls.append((tuple(args), str(cwd)))
        return subprocess.CompletedProcess([], 0, "", "")


def task(source=Path("task.md")):
    return TaskContract(
        source, 1, "implementation", "sample-task", "goal", "sample-change",
        "project-root", "codex", ("types/c.json",), (), ("src/a.py",),
        ("types/**",), ("RED", "GREEN", "VERIFY"), (("python", "-V"),),
    )


class ActionAndCliTests(unittest.TestCase):
    def test_json_receipt_is_safe_on_gbk_console(self):
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding="gbk", errors="strict")
        with redirect_stdout(stream):
            _emit({"diagnostic": "✓ 完成"})
        stream.flush()
        receipt = json.loads(buffer.getvalue().decode("gbk"))
        self.assertEqual("✓ 完成", receipt["diagnostic"])

    @staticmethod
    def _project(root):
        (root / "control").mkdir(); (root / "types").mkdir()
        (root / "openspec/changes/sample-change").mkdir(parents=True)
        (root / "types/c.json").write_text("{}", encoding="utf-8")
        (root / "control/projects.json").write_text(
            '{"workspaces":[{"id":"project-root","kind":"repository","path":"."}]}', encoding="utf-8"
        )
        raw = {
            "schemaVersion": 1, "kind": "implementation", "taskId": "sample-task",
            "objective": "goal", "changeId": "sample-change", "workspaceId": "project-root",
            "agent": "codex", "contractRefs": ["types/c.json"], "dependsOn": [],
            "allowedFiles": ["src/a.py"], "forbiddenFiles": ["types/**"],
            "checklist": ["RED", "GREEN", "VERIFY"], "validation": [["python", "-V"]],
        }
        spec = root / "task.md"
        spec.write_text("<!-- orca-contract:start -->\n```json\n%s\n```\n<!-- orca-contract:end -->" % json.dumps(raw), encoding="utf-8")
        return spec

    def test_cli_routes_check_gate_and_integrate_without_orca(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); spec = self._project(root)
            worker = root / "worker"; parent = root / "parent"
            worker.mkdir(); parent.mkdir()
            client = FakeClient()
            self.assertEqual(0, main(["check", str(spec), "--root", str(root)], client=client))
            self.assertEqual(0, main(["gate", str(spec), "--root", str(root), "--worktree", str(worker)], client=client))
            self.assertEqual(0, main(["integrate", str(spec), "--root", str(root), "--worktree", str(worker), "--parent", str(parent)], client=client))
            self.assertEqual("openspec", client.run_calls[-2][0][0])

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

    def test_integrate_archives_and_validates_before_merge(self):
        client = FakeClient()
        integrate_change(client, task(), "worker", "parent")
        self.assertEqual(("openspec", "archive", "sample-change", "--yes"), client.run_calls[0][0])
        self.assertEqual(("openspec", "validate", "--all", "--strict", "--no-interactive"), client.run_calls[1][0])
        flattened = [arg for call, _ in client.git_calls for arg in call]
        self.assertLess(flattened.index("archive change sample-change"), flattened.index("merge"))

    def test_integrate_resumes_from_matching_task_commit(self):
        class ResumeClient(FakeClient):
            def git(self, args, cwd=None):
                if args[:2] == ["status", "--porcelain"] and "--" in args:
                    self.git_calls.append((tuple(args), str(cwd)))
                    return subprocess.CompletedProcess([], 0, "", "")
                if args[:3] == ["log", "-1", "--format=%s"]:
                    self.git_calls.append((tuple(args), str(cwd)))
                    return subprocess.CompletedProcess([], 0, "task(sample-task): goal\n", "")
                if args[:2] == ["diff-tree", "--no-commit-id"]:
                    self.git_calls.append((tuple(args), str(cwd)))
                    return subprocess.CompletedProcess([], 0, "src/a.py\n", "")
                if args[:1] == ["commit"] and "task(sample-task): goal" in args:
                    raise AssertionError("task commit must not be repeated")
                return super().git(args, cwd)

        client = ResumeClient()
        integrate_change(client, task(), "worker", "parent")
        self.assertEqual(("openspec", "archive", "sample-change", "--yes"), client.run_calls[0][0])

    def test_integrate_rejects_unrelated_clean_head(self):
        class MismatchClient(FakeClient):
            def git(self, args, cwd=None):
                if args[:2] == ["status", "--porcelain"] and "--" in args:
                    self.git_calls.append((tuple(args), str(cwd)))
                    return subprocess.CompletedProcess([], 0, "", "")
                if args[:3] == ["log", "-1", "--format=%s"]:
                    self.git_calls.append((tuple(args), str(cwd)))
                    return subprocess.CompletedProcess([], 0, "unrelated commit\n", "")
                return super().git(args, cwd)

        with self.assertRaises(CommandError):
            integrate_change(MismatchClient(), task(), "worker", "parent")

if __name__ == "__main__":
    unittest.main()
