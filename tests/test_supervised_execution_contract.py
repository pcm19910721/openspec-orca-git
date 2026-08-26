import copy
import json
import sys
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import supervised_execution as execution  # noqa: E402


def valid_contract_data(task_id="task-a", depends_on=None):
    scenario_id = f"{task_id}-scenario"
    return {
        "schemaVersion": 1,
        "runId": "run-1",
        "taskId": task_id,
        "revision": 1,
        "changeId": "define-supervised-execution-contract",
        "workspaceId": "project-root",
        "objective": f"完成 {task_id}",
        "nonGoals": ["不执行外部命令"],
        "dependsOn": list(depends_on or []),
        "allowedPaths": ["tools/supervised_execution"],
        "deniedPaths": [".git"],
        "allowedOperations": ["read", "write", "create"],
        "acceptanceScenarios": [
            {"id": scenario_id, "description": "合同可以被独立校验"}
        ],
        "validationPlan": {
            "changeType": "behavior-addition",
            "sources": [
                {
                    "id": f"{task_id}-tests",
                    "kind": "command",
                    "scenarioIds": [scenario_id],
                    "command": ["python", "-m", "unittest"],
                    "cwd": ".",
                }
            ],
        },
        "budget": {
            "timeoutSeconds": 300,
            "attemptLimit": 3,
            "repeatedFailureLimit": 2,
            "maxChangedFiles": 10,
            "maxDiffLines": 1000,
        },
        "completionEvidence": {
            "required": ["summary", "changed-files", "validation-results"]
        },
    }


def decode(data):
    return execution.task_contract_from_json(json.dumps(data, ensure_ascii=False))


class TaskContractModelTests(unittest.TestCase):
    def test_task_contract_json_round_trip_is_lossless_and_immutable(self):
        contract = decode(valid_contract_data())
        restored = execution.task_contract_from_json(execution.task_contract_to_json(contract))
        self.assertEqual(contract, restored)
        self.assertEqual(valid_contract_data(), restored.to_dict())
        with self.assertRaises(FrozenInstanceError):
            contract.revision = 2

    def test_audit_event_json_round_trip(self):
        event = execution.AuditEvent(
            schema_version=1,
            event_id="event-1",
            occurred_at="2026-08-24T10:00:00+08:00",
            actor="coordinator",
            run_id="run-1",
            task_id="task-a",
            contract_revision=1,
            from_state=execution.TaskState.VERIFYING,
            to_state=execution.TaskState.DONE,
            reason="验收通过",
            evidence_refs=("unit-tests",),
        )
        restored = execution.audit_event_from_json(execution.audit_event_to_json(event))
        self.assertEqual(event, restored)

    def test_unknown_missing_and_invalid_fields_have_field_diagnostics(self):
        cases = []
        unknown = valid_contract_data()
        unknown["surprise"] = True
        cases.append((unknown, "unknown_field", "$.surprise"))
        missing = valid_contract_data()
        del missing["workspaceId"]
        cases.append((missing, "missing_field", "$.workspaceId"))
        invalid = valid_contract_data()
        invalid["revision"] = "1"
        cases.append((invalid, "invalid_type", "$.revision"))

        for data, code, field in cases:
            with self.subTest(code=code), self.assertRaises(execution.ContractDecodeError) as caught:
                decode(data)
            self.assertTrue(
                any(item.code == code and item.field == field for item in caught.exception.diagnostics)
            )

    def test_nested_unknown_field_is_rejected(self):
        data = valid_contract_data()
        data["validationPlan"]["sources"][0]["shell"] = True
        with self.assertRaises(execution.ContractDecodeError) as caught:
            decode(data)
        self.assertIn(
            "$.validationPlan.sources[0].shell",
            {item.field for item in caught.exception.diagnostics},
        )


class TaskContractValidationTests(unittest.TestCase):
    def test_valid_contract_has_no_diagnostics(self):
        contract = decode(valid_contract_data())
        self.assertEqual(
            (), execution.validate_contract(contract, known_workspace_ids={"project-root"})
        )

    def test_required_boundaries_and_unknown_workspace_are_rejected(self):
        data = valid_contract_data()
        data["allowedPaths"] = []
        data["allowedOperations"] = []
        data["validationPlan"]["sources"] = []
        data["budget"]["attemptLimit"] = 0
        contract = decode(data)
        diagnostics = execution.validate_contract(contract, known_workspace_ids={"other"})
        codes = {item.code for item in diagnostics}
        self.assertIn("unknown_workspace", codes)
        self.assertIn("empty_collection", codes)
        self.assertIn("invalid_budget", codes)

    def test_duplicate_task_ids_are_rejected(self):
        first = decode(valid_contract_data("task-a"))
        second_data = valid_contract_data("task-a")
        second_data["objective"] = "另一个目标"
        second = decode(second_data)
        diagnostics = execution.validate_contract_set((first, second))
        self.assertIn("duplicate_task_id", {item.code for item in diagnostics})

    def test_dispatched_revision_is_immutable_and_revision_cannot_regress(self):
        previous = decode(valid_contract_data())

        changed_data = valid_contract_data()
        changed_data["objective"] = "静默修改"
        changed = decode(changed_data)
        immutable = execution.validate_revision(changed, previous, previous_dispatched=True)
        self.assertEqual("immutable_dispatched_revision", immutable[0].code)

        regressed_data = valid_contract_data()
        regressed_data["revision"] = 0
        regressed = decode(regressed_data)
        regression = execution.validate_revision(regressed, previous, previous_dispatched=True)
        self.assertIn("revision_regression", {item.code for item in regression})

        next_data = valid_contract_data()
        next_data["revision"] = 2
        next_data["objective"] = "显式新修订"
        self.assertEqual(
            (), execution.validate_revision(decode(next_data), previous, previous_dispatched=True)
        )

    def test_missing_dependency_is_reported(self):
        contract = decode(valid_contract_data("task-a", ["task-missing"]))
        diagnostics = execution.validate_contract_set((contract,))
        missing = [item for item in diagnostics if item.code == "missing_dependency"]
        self.assertEqual(("task-a", "task-missing"), missing[0].task_ids)

    def test_dependency_cycle_reports_the_task_chain(self):
        task_a = decode(valid_contract_data("task-a", ["task-b"]))
        task_b = decode(valid_contract_data("task-b", ["task-c"]))
        task_c = decode(valid_contract_data("task-c", ["task-a"]))
        diagnostics = execution.validate_contract_set((task_a, task_b, task_c))
        cycle = next(item for item in diagnostics if item.code == "dependency_cycle")
        self.assertEqual(cycle.task_ids[0], cycle.task_ids[-1])
        self.assertEqual({"task-a", "task-b", "task-c"}, set(cycle.task_ids))

    def test_scenario_without_evidence_and_unknown_reference_are_rejected(self):
        missing_data = valid_contract_data()
        missing_data["validationPlan"]["sources"][0]["scenarioIds"] = ["unknown"]
        diagnostics = execution.validate_contract(decode(missing_data))
        codes = {item.code for item in diagnostics}
        self.assertIn("unknown_scenario_reference", codes)
        self.assertIn("scenario_without_evidence", codes)

    def test_validation_does_not_mutate_contract_data(self):
        data = valid_contract_data()
        original = copy.deepcopy(data)
        contract = decode(data)
        execution.validate_contract_set((contract,), known_workspace_ids={"project-root"})
        self.assertEqual(original, data)
        self.assertEqual(original, contract.to_dict())


if __name__ == "__main__":
    unittest.main()
