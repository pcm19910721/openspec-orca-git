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
        if command == "dispatch-show":
            raise CommandError("dispatch not visible", ("orca",) + tuple(args), 1)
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


class StartedButErroredClient(FakeClient):
    def __init__(self, candidate_count=1, show_fails=False):
        super().__init__()
        self.candidate_count = candidate_count
        self.show_fails = show_fails

    def orca(self, args, timeout=None):
        command = args[1]
        if command == "worker-start":
            self.calls.append(tuple(args))
            self.timeouts.append((command, timeout))
            raise CommandError("start receipt failed", ("orca",) + tuple(args), 1, "terminal_exited")
        if command == "worker-list":
            self.calls.append(tuple(args))
            return {"workers": [
                {
                    "dispatchId": "dispatch-%s" % (number + 1),
                    "taskId": "orca-task-1", "runId": self.run_id,
                    "workerState": "succeeded", "dispatchStatus": "completed",
                    "resource": {"worktreeId": "repo::/w1"},
                }
                for number in range(self.candidate_count)
            ]}
        if command == "worker-show":
            self.calls.append(tuple(args))
            if self.show_fails:
                raise CommandError("show race", ("orca",) + tuple(args), 1, "tab_not_found")
            return {
                "worker": {"state": "succeeded", "worktree_id": "repo::/w1"},
                "terminal": {"worktreeId": "repo::/w1", "worktreePath": "/w1"},
            }
        if args[:2] == ["worktree", "show"]:
            self.calls.append(tuple(args))
            return {"worktree": {"id": "repo::/w1", "path": "/w1"}}
        return super().orca(args, timeout)


class StructuredStartErrorClient(FakeClient):
    def __init__(self, state="succeeded"):
        super().__init__()
        self.state = state

    def orca(self, args, timeout=None):
        command = args[1]
        if command == "worker-start":
            self.calls.append(tuple(args))
            envelope = {
                "ok": False,
                "error": {"code": "worker_start_outcome_unknown"},
                "result": {
                    "dispatch": {"id": "dispatch-exact"},
                    "worker": {"state": self.state},
                    "worktree": {"id": "repo::/exact", "path": "/exact"},
                },
            }
            raise CommandError(
                "Orca returned worker_start_outcome_unknown",
                ("orca",) + tuple(args), 1, envelope=envelope,
            )
        if command == "worker-list":
            self.calls.append(tuple(args))
            return {"workers": []}
        return super().orca(args, timeout)


class DelayedDispatchClient(StartedButErroredClient):
    def __init__(self):
        super().__init__()
        self.list_attempts = 0

    def orca(self, args, timeout=None):
        if args[1] == "worker-list":
            self.list_attempts += 1
            self.calls.append(tuple(args))
            if self.list_attempts == 1:
                return {"workers": []}
        return super().orca(args, timeout)


class StructuredShowRaceClient(StructuredStartErrorClient):
    def orca(self, args, timeout=None):
        if args[1] == "worker-start":
            self.calls.append(tuple(args))
            envelope = {
                "ok": False, "error": {"code": "worker_start_failed"},
                "result": {"dispatch": {"id": "dispatch-exact"}},
            }
            raise CommandError("structured start failure", ("orca",) + tuple(args), 1, envelope=envelope)
        if args[1] == "worker-show":
            self.calls.append(tuple(args))
            raise CommandError("settlement race", ("orca",) + tuple(args), 1, "tab_not_found")
        if args[1] == "worker-list":
            self.calls.append(tuple(args))
            return {"workers": [{
                "dispatchId": "dispatch-exact", "taskId": "orca-task-1", "runId": self.run_id,
                "workerState": "succeeded", "resource": {"worktreeId": "repo::/exact"},
            }]}
        return super().orca(args, timeout)


class DispatchShowRecoveryClient(StartedButErroredClient):
    def orca(self, args, timeout=None):
        if args[1] == "dispatch-show":
            self.calls.append(tuple(args))
            return {"dispatch": {
                "id": "dispatch-from-task", "run_id": self.run_id, "task_id": "orca-task-1",
            }}
        if args[1] == "worker-list":
            self.calls.append(tuple(args))
            return {"workers": []}
        if args[1] == "worker-show":
            self.calls.append(tuple(args))
            return {
                "worker": {"state": "succeeded"},
                "worktree": {"id": "repo::/dispatch-show", "path": "/dispatch-show"},
            }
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

    def test_start_error_adopts_unique_settled_dispatch_without_restarting(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = StartedButErroredClient()
            verified = []
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                on_verified=lambda task, path, wid, gate: verified.append((path, wid)),
            )
            self.assertTrue(report.ok)
            self.assertEqual([("/w1", "repo::/w1")], verified)
            self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))
            self.assertFalse(any(call[1] == "check" for call in client.calls))

    def test_start_error_rejects_missing_or_ambiguous_dispatch(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            for candidate_count in (0, 2):
                with self.subTest(candidate_count=candidate_count):
                    client = StartedButErroredClient(candidate_count)
                    report = execute_tasks(client, (contract(source, "first"),), Path(folder))
                    self.assertFalse(report.ok)
                    self.assertIn("no unique Dispatch", report.errors[0])
                    self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))

    def test_reconciliation_uses_exact_worker_list_resource_without_show_race(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = StartedButErroredClient(show_fails=True)
            verified = []
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                on_verified=lambda task, path, wid, gate: verified.append((path, wid)),
            )
            self.assertTrue(report.ok)
            self.assertEqual([("/w1", "repo::/w1")], verified)
            self.assertFalse(any(call[1] == "worker-show" for call in client.calls))
            self.assertFalse(any(call[:2] == ("worktree", "show") for call in client.calls))

    def test_start_error_prefers_exact_structured_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = StructuredStartErrorClient()
            verified = []
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                on_verified=lambda task, path, wid, gate: verified.append((path, wid)),
            )
            self.assertTrue(report.ok)
            self.assertEqual([("/exact", "repo::/exact")], verified)
            self.assertFalse(any(call[1] == "worker-list" for call in client.calls))
            self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))

    def test_start_error_waits_for_delayed_unique_dispatch(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = DelayedDispatchClient()
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
            )
            self.assertTrue(report.ok)
            self.assertEqual(2, client.list_attempts)
            self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))

    def test_start_error_preserves_outcome_unknown_without_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = StructuredStartErrorClient(state="outcome_unknown")
            report = execute_tasks(client, (contract(source, "first"),), Path(folder))
            self.assertFalse(report.ok)
            self.assertIn("not actionable", report.errors[0])
            self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))
            self.assertFalse(any(call[1] == "worker-release" for call in client.calls))

    def test_structured_dispatch_falls_back_to_list_during_show_race(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = StructuredShowRaceClient()
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
            )
            self.assertTrue(report.ok)
            self.assertEqual(1, len([call for call in client.calls if call[1] == "worker-start"]))

    def test_start_error_recovers_dispatch_from_task_before_worker_list(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "a.md"; source.write_text("A", encoding="utf-8")
            client = DispatchShowRecoveryClient()
            verified = []
            report = execute_tasks(
                client, (contract(source, "first"),), Path(folder),
                gate_check=lambda _c, task, path: GateReport((task.allowed_files[0],), 1, (), ()),
                on_verified=lambda task, path, wid, gate: verified.append((path, wid)),
            )
            self.assertTrue(report.ok)
            self.assertEqual([("/dispatch-show", "repo::/dispatch-show")], verified)
            self.assertFalse(any(call[1] == "worker-list" for call in client.calls))


if __name__ == "__main__":
    unittest.main()
