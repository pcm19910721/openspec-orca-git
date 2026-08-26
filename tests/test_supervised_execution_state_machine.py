import unittest

from tests.test_supervised_execution_contract import execution


class StateMachineTests(unittest.TestCase):
    def request(self, current, target, actor, **changes):
        values = {
            "event_id": f"event-{current.value}-{target.value}-{actor}",
            "occurred_at": "2026-08-24T12:00:00+08:00",
            "actor": actor,
            "run_id": "run-1",
            "task_id": "task-a",
            "contract_revision": 1,
            "current_state": current,
            "requested_state": target,
            "reason": "test transition",
            "evidence_refs": ("evidence-1",),
        }
        values.update(changes)
        return execution.TransitionRequest(**values)

    def test_legal_transition_table_and_actor_permissions(self):
        cases = (
            self.request(
                execution.TaskState.DRAFT,
                execution.TaskState.READY,
                "coordinator",
                contract_valid=True,
            ),
            self.request(
                execution.TaskState.READY,
                execution.TaskState.DISPATCHED,
                "coordinator",
            ),
            self.request(
                execution.TaskState.DISPATCHED,
                execution.TaskState.RUNNING,
                "worker",
            ),
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.VERIFYING,
                "worker",
            ),
            self.request(
                execution.TaskState.VERIFYING,
                execution.TaskState.DONE,
                "coordinator",
                acceptance_approved=True,
            ),
        )
        for request in cases:
            with self.subTest(pair=(request.current_state, request.requested_state)):
                result = execution.transition_task(request)
                self.assertTrue(result.accepted)
                self.assertEqual(request.requested_state, result.state)

    def test_worker_completion_goes_to_verifying_and_never_directly_done(self):
        verifying = execution.transition_task(
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.VERIFYING,
                "worker",
            )
        )
        self.assertTrue(verifying.accepted)
        direct_done = execution.transition_task(
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.DONE,
                "worker",
            )
        )
        self.assertFalse(direct_done.accepted)
        self.assertEqual(execution.TaskState.RUNNING, direct_done.state)

    def test_done_requires_coordinator_acceptance(self):
        missing = execution.transition_task(
            self.request(
                execution.TaskState.VERIFYING,
                execution.TaskState.DONE,
                "coordinator",
            )
        )
        self.assertEqual("coordinator_acceptance_required", missing.code)
        worker = execution.transition_task(
            self.request(
                execution.TaskState.VERIFYING,
                execution.TaskState.DONE,
                "worker",
                acceptance_approved=True,
            )
        )
        self.assertEqual("actor_not_allowed", worker.code)

    def test_aborted_is_terminal(self):
        result = execution.transition_task(
            self.request(
                execution.TaskState.ABORTED,
                execution.TaskState.READY,
                "coordinator",
                recovery=execution.RecoveryAuthorization(
                    "coordinator", decision_ref="decision-1"
                ),
            )
        )
        self.assertFalse(result.accepted)
        self.assertEqual(execution.TaskState.ABORTED, result.state)

    def test_accepted_and_rejected_events_have_complete_fields(self):
        requests = (
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.VERIFYING,
                "worker",
            ),
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.DONE,
                "worker",
            ),
        )
        for request in requests:
            with self.subTest(target=request.requested_state):
                event = execution.transition_task(request).audit_event
                self.assertTrue(event.actor)
                self.assertTrue(event.occurred_at)
                self.assertEqual("run-1", event.run_id)
                self.assertEqual("task-a", event.task_id)
                self.assertEqual(1, event.contract_revision)
                self.assertEqual(execution.TaskState.RUNNING, event.from_state)
                self.assertTrue(event.reason)
                self.assertEqual(("evidence-1",), event.evidence_refs)

    def test_append_only_events_do_not_overwrite_old_values(self):
        first = execution.transition_task(
            self.request(
                execution.TaskState.RUNNING,
                execution.TaskState.VERIFYING,
                "worker",
            )
        ).audit_event
        original = (first,)
        second_request = self.request(
            execution.TaskState.VERIFYING,
            execution.TaskState.DONE,
            "coordinator",
            acceptance_approved=True,
            event_id="event-2",
        )
        second = execution.transition_task(second_request).audit_event
        appended = execution.append_audit_event(original, second)
        self.assertEqual(original, appended[:1])
        self.assertIs(first, appended[0])
        with self.assertRaises(ValueError):
            execution.append_audit_event(appended, second)

    def test_pure_decision_does_not_persist_or_change_external_state(self):
        request = self.request(
            execution.TaskState.RUNNING,
            execution.TaskState.VERIFYING,
            "worker",
        )
        original_events = ()
        external_state = {"task": execution.TaskState.RUNNING, "retries": 1}

        result = execution.transition_task(request)

        self.assertTrue(result.accepted)
        self.assertEqual(execution.TaskState.VERIFYING, result.state)
        self.assertEqual(execution.TaskState.RUNNING, external_state["task"])
        self.assertEqual(1, external_state["retries"])
        self.assertEqual((), original_events)
        self.assertEqual(execution.TaskState.RUNNING, request.current_state)
        self.assertEqual(execution.TaskState.VERIFYING, result.audit_event.to_state)

    def test_recovery_requires_explicit_coordinator_basis(self):
        for state in (execution.TaskState.PAUSED, execution.TaskState.ESCALATED):
            with self.subTest(state=state):
                missing = execution.transition_task(
                    self.request(state, execution.TaskState.READY, "coordinator")
                )
                self.assertFalse(missing.accepted)
                self.assertEqual("coordinator_recovery_required", missing.code)

                decision = execution.transition_task(
                    self.request(
                        state,
                        execution.TaskState.READY,
                        "coordinator",
                        recovery=execution.RecoveryAuthorization(
                            "coordinator", decision_ref="decision-1"
                        ),
                    )
                )
                self.assertTrue(decision.accepted)
                self.assertIn("decision-1", decision.audit_event.evidence_refs)

    def test_higher_revision_allows_recovery(self):
        result = execution.transition_task(
            self.request(
                execution.TaskState.PAUSED,
                execution.TaskState.READY,
                "coordinator",
                recovery=execution.RecoveryAuthorization(
                    "coordinator", approved_revision=2
                ),
            )
        )
        self.assertTrue(result.accepted)
        self.assertEqual("higher_revision", result.code)
        self.assertIn("contract-revision:2", result.audit_event.evidence_refs)
        self.assertEqual(2, result.audit_event.contract_revision)


if __name__ == "__main__":
    unittest.main()
