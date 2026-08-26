import unittest

from tests.test_supervised_execution_contract import decode, execution, valid_contract_data


def contract_for(validation_type, kind="command", revision=1):
    data = valid_contract_data()
    data["revision"] = revision
    data["validationPlan"]["changeType"] = validation_type
    data["validationPlan"]["sources"][0]["kind"] = kind
    if kind == "manual":
        data["validationPlan"]["sources"][0].pop("command")
        data["validationPlan"]["sources"][0].pop("cwd")
    return decode(data)


def evidence(contract, phase, passed, sequence, *, exit_status=None):
    scenario_id = contract.acceptance_scenarios[0].scenario_id
    source_id = contract.validation_plan.sources[0].source_id
    return execution.ValidationEvidence(
        evidence_id=f"{phase.value}-{sequence}",
        scenario_id=scenario_id,
        source_id=source_id,
        contract_revision=contract.revision,
        phase=phase,
        sequence=sequence,
        passed=passed,
        exit_status=exit_status,
        summary="result",
    )


class VerificationGateTests(unittest.TestCase):
    def test_behavior_and_defect_require_ordered_red_green_evidence(self):
        for validation_type in ("behavior-addition", "defect-fix"):
            with self.subTest(validation_type=validation_type):
                contract = contract_for(validation_type)
                red = evidence(contract, execution.EvidencePhase.RED, False, 1, exit_status=1)
                green = evidence(contract, execution.EvidencePhase.GREEN, True, 2, exit_status=0)
                self.assertTrue(
                    execution.evaluate_validation_evidence(contract, (red, green)).accepted
                )
                missing = execution.evaluate_validation_evidence(contract, (green,))
                self.assertIn("missing_red_evidence", {item.code for item in missing.diagnostics})

    def test_refactor_requires_before_and_after_passing_evidence(self):
        contract = contract_for("refactor")
        before = evidence(contract, execution.EvidencePhase.BEFORE, True, 1, exit_status=0)
        after = evidence(contract, execution.EvidencePhase.AFTER, True, 2, exit_status=0)
        self.assertTrue(
            execution.evaluate_validation_evidence(contract, (before, after)).accepted
        )
        self.assertIn(
            "missing_before_evidence",
            {
                item.code
                for item in execution.evaluate_validation_evidence(contract, (after,)).diagnostics
            },
        )

    def test_non_code_accepts_strict_checker_or_manual_evidence(self):
        checker = contract_for("non-code", "checker")
        strict = evidence(checker, execution.EvidencePhase.STRICT, True, 1, exit_status=0)
        self.assertTrue(
            execution.evaluate_validation_evidence(checker, (strict,)).accepted
        )

        manual = contract_for("non-code", "manual")
        accepted = evidence(manual, execution.EvidencePhase.MANUAL, True, 1)
        self.assertTrue(
            execution.evaluate_validation_evidence(manual, (accepted,)).accepted
        )

    def test_waiver_must_bind_current_revision_scenario_and_coordinator(self):
        contract = contract_for("defect-fix", revision=2)
        scenario_id = contract.acceptance_scenarios[0].scenario_id
        invalid = execution.EvidenceWaiver(scenario_id, 1, "coordinator", "legacy migration")
        self.assertFalse(
            execution.evaluate_validation_evidence(contract, (), waivers=(invalid,)).accepted
        )
        valid = execution.EvidenceWaiver(scenario_id, 2, "coordinator", "cannot reproduce safely")
        self.assertTrue(
            execution.evaluate_validation_evidence(contract, (), waivers=(valid,)).accepted
        )


class StopPolicyTests(unittest.TestCase):
    def setUp(self):
        self.budget = execution.Budget(100, 3, 2, 5, 50)

    def usage(self, **changes):
        values = {
            "elapsed_seconds": 99,
            "attempts": 2,
            "changed_files": 5,
            "diff_lines": 50,
            "dependencies_satisfied": True,
            "repeated_failures": (),
        }
        values.update(changes)
        return execution.BudgetUsage(**values)

    def test_failure_fingerprint_normalizes_equivalent_diagnostics(self):
        first = execution.build_failure_fingerprint("tests", 1, "Assertion  FAILED\n line 4")
        second = execution.build_failure_fingerprint("tests", 1, " assertion failed line 4 ")
        self.assertEqual(first.digest, second.digest)

    def test_budget_boundaries_pause_for_time_attempt_and_repeated_failure(self):
        cases = (
            (self.usage(elapsed_seconds=100), "timeout_exhausted"),
            (self.usage(attempts=3), "attempt_limit_reached"),
            (
                self.usage(repeated_failures=(("fingerprint", 2),)),
                "repeated_failure_limit_reached",
            ),
            (self.usage(dependencies_satisfied=False), "dependency_not_satisfied"),
        )
        for usage, reason in cases:
            with self.subTest(reason=reason):
                decision = execution.evaluate_budget_stop(self.budget, usage)
                self.assertEqual(execution.TaskState.PAUSED, decision.target_state)
                self.assertEqual(reason, decision.reason_code)
                self.assertFalse(decision.retry_allowed)

    def test_modification_budget_allows_limit_and_pauses_above_limit(self):
        self.assertEqual(
            execution.StopAction.CONTINUE,
            execution.evaluate_budget_stop(self.budget, self.usage()).action,
        )
        for usage in (self.usage(changed_files=6), self.usage(diff_lines=51)):
            with self.subTest(usage=usage):
                self.assertEqual(
                    execution.TaskState.PAUSED,
                    execution.evaluate_budget_stop(self.budget, usage).target_state,
                )

    def test_every_hard_stop_escalates_without_cleanup(self):
        for reason in execution.HardStopReason:
            with self.subTest(reason=reason):
                decision = execution.evaluate_hard_stop(reason, evidence_refs=("evidence-1",))
                self.assertEqual(execution.TaskState.ESCALATED, decision.target_state)
                self.assertFalse(decision.retry_allowed)
                self.assertTrue(decision.preserve_workspace)
                self.assertEqual((), decision.cleanup_actions)


if __name__ == "__main__":
    unittest.main()
