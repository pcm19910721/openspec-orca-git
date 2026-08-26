import json
import tempfile
import unittest
from pathlib import Path

from tools.orca_automation.contract import ContractError, load_task_spec, load_task_specs


ROOT = Path(__file__).resolve().parents[1]


def valid_contract():
    return {
        "schemaVersion": 1,
        "kind": "implementation",
        "taskId": "sample-task",
        "objective": "implement one bounded change",
        "changeId": "add-orca-full-auto-pipeline",
        "workspaceId": "project-root",
        "agent": "codex",
        "contractRefs": ["types/orca_task_contract.schema.json"],
        "dependsOn": [],
        "allowedFiles": ["src/example.py"],
        "forbiddenFiles": ["types/**"],
        "checklist": ["RED", "GREEN", "VERIFY"],
        "validation": [["python", "-m", "unittest"]],
    }


class ContractTests(unittest.TestCase):
    def write(self, folder, name, raw):
        path = Path(folder) / name
        body = "# Task\n\n<!-- orca-contract:start -->\n```json\n%s\n```\n<!-- orca-contract:end -->\n" % json.dumps(raw)
        path.write_text(body, encoding="utf-8")
        return str(path)

    def test_repository_template_is_machine_readable(self):
        task = load_task_spec(str(ROOT / "specs/templates/task_spec.template.md"))
        self.assertEqual("example-task", task.task_id)
        self.assertEqual(5, len(task.checklist))

    def test_rejects_wildcard_allowed_path(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT)) as folder:
            raw = valid_contract()
            raw["allowedFiles"] = ["src/**"]
            with self.assertRaisesRegex(ContractError, "exact repository-relative"):
                load_task_spec(self.write(folder, "task.md", raw))

    def test_implementation_cannot_write_contract(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT)) as folder:
            raw = valid_contract()
            raw["allowedFiles"] = ["types/orca_task_contract.schema.json"]
            with self.assertRaisesRegex(ContractError, "cannot write contract"):
                load_task_spec(self.write(folder, "task.md", raw))

    def test_rejects_missing_dependency(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT)) as folder:
            raw = valid_contract()
            raw["dependsOn"] = ["absent-task"]
            path = self.write(folder, "task.md", raw)
            with self.assertRaisesRegex(ContractError, "missing dependencies"):
                load_task_specs([path])


if __name__ == "__main__":
    unittest.main()
