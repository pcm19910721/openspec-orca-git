import tempfile
import unittest
from pathlib import Path

from tools.orca_automation.client import CommandError
from tools.orca_automation.contract import TaskContract
from tools.orca_automation.gate import GateReport
from tools.orca_automation.pipeline import execute_tasks


def contract(source, task_id, deps=()):
    return TaskContract(
        source, 1, "implementation", task_id, "goal " + task_id, "change",
        "project-root", "codex", ("types/c.json",), tuple(deps),
        ("src/%s.py" % task_id,), ("types/**",),
        ("RED", "GREEN", "VERIFY"), (("python", "-V"),),
    )


class FakeClient:
    def __init__(self, outcome="succeeded", run_id="run-1"):
        self.calls = []
        self.timeouts = []
        self.outcome = outcome
        self.run_id = run_id
        self.task_number = 0

    def orca(self, args, timeout=None):
        self.calls.append(tuple(args))
        self.timeouts.append((args[1], timeout))
        command = args[1]
        if command == "run-create":
            return {"run": {"id": self.run_id}}
        if command == "task-create":
            self.task_number += 1
            return {"task": {"id": "orca-task-%s" % self.task_number}}
        if command == "worker-start":
            number = self.task_number
            return {"dispatch": {"id": "dispatch-%s" % number}, "worktree": {"id": "repo::/w%s" % number, "path": "/w%s" % number}}
        if command == "check":
            if "--ack" in args:
                return {"count": 0}
            number = self.task_number
            return {"delivery": {"id": "delivery-%s" % number, "messages": [{
                "type": "worker_done", "taskId": "orca-task-%s" % number,
                "dispatchId": "dispatch-%s" % number, "outcome": self.outcome,
            }]}}
        if command == "worker-show":
            number = self.task_number
            return {"dispatch": {"id": "dispatch-%s" % number}, "worktree": {"id": "repo::/w%s" % number, "path": "/w%s" % number}}
        if command == "worker-release":
            return {"released": True}
        raise AssertionError(args)


class ReleaseRaceClient(FakeClient):
    def __init__(self):
        super().__init__()
        self.release_attempts = 0

    def orca(self, args, timeout=None):
        if args[1] == "worker-release":
            self.calls.append(tuple(args))
            self.release_attempts += 1
            if self.release_attempts == 1:
                raise CommandError("release race", ("orca",) + tuple(args), 1, "tab_not_found")
            return {"state": "retained", "reason": "identity_unproven"}
        return super().orca(args, timeout)


class PipelineTests(unittest.TestCase):
    def test_dependency_order_and_supervised_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = root / "a.md"; first.write_text("A", encoding="utf-8")
            second = root / "b.md"; second.write_text("B", encoding="utf-8")
            client = FakeClient()
            verified = []
            report = execute_tasks(
                client, (contract(second, "second", ("first",)), contract(first, "first")), root,
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                on_verified=lambda task, path, wid, gate: verified.append((task.task_id, path, wid)),
            )
            self.assertTrue(report.ok)
            self.assertEqual(["first", "second"], [item[0] for item in verified])
            starts = [call for call in client.calls if call[1] == "worker-start"]
            self.assertTrue(all("new-child" in call and "--setup" in call for call in starts))
            self.assertEqual(2, len([c for c in client.calls if c[1] == "worker-release"]))
            self.assertEqual(2, len([c for c in client.calls if c[1] == "check" and "--ack" in c]))

    def test_failed_worker_stops_and_releases_only_terminal(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = FakeClient(outcome="failed")
            report = execute_tasks(client, (contract(source, "first"),), Path(folder), max_attempts=1)
            self.assertFalse(report.ok)
            self.assertTrue(any(call[1] == "worker-release" for call in client.calls))

    def test_transient_release_race_is_replayed_once(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = ReleaseRaceClient()
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
            )
            self.assertTrue(report.ok)
            self.assertEqual(2, client.release_attempts)

    def test_worktree_name_is_unique_across_runs(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            names = []
            for run_id in ("run_11111111", "run_22222222"):
                client = FakeClient(run_id=run_id)
                report = execute_tasks(
                    client, (contract(source, "first"),), Path(folder),
                    gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                )
                self.assertTrue(report.ok)
                start = next(call for call in client.calls if call[1] == "worker-start")
                names.append(start[start.index("--name") + 1])
            self.assertNotEqual(names[0], names[1])

    def test_worker_start_has_coordinated_bounded_timeout(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = FakeClient()
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder), wait_timeout_ms=300000,
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
            )
            self.assertTrue(report.ok)
            start = next(call for call in client.calls if call[1] == "worker-start")
            self.assertEqual("300000", start[start.index("--timeout-ms") + 1])
            self.assertIn(("worker-start", 330), client.timeouts)


if __name__ == "__main__":
    unittest.main()
