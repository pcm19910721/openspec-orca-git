import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.orca_automation.__main__ import main
from tools.orca_automation.actions import cleanup_worktree, commit_and_merge
from tools.orca_automation.contract import TaskContract


class FakeClient:
    def __init__(self):
        self.git_calls = []
        self.orca_calls = []

    def git(self, args, cwd=None):
        self.git_calls.append((tuple(args), str(cwd)))
        if args[:2] == ["branch", "--show-current"]:
            return subprocess.CompletedProcess([], 0, "task-branch\n", "")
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
        self.assertIn("merge", flattened)
        self.assertNotIn("reset", flattened)
        self.assertNotIn("push", flattened)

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
