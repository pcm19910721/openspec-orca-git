import importlib
import re
import unittest
from pathlib import Path

from tests.test_supervised_execution_contract import ROOT


CHANGE = ROOT / "openspec" / "changes" / "define-supervised-execution-contract"
SPEC = CHANGE / "specs" / "supervised-execution" / "spec.md"
MATRIX = CHANGE / "test-traceability.md"
PRE_ARCHIVE = CHANGE / "pre-archive-acceptance.md"


class TraceabilityTests(unittest.TestCase):
    def parse_matrix(self):
        text = MATRIX.read_text(encoding="utf-8")
        rows = re.findall(
            r"^\| `([^`]+)` \| ([^|]+?) \| `([^`]+)` \|", text, re.MULTILINE
        )
        self.assertTrue(rows)
        return rows

    def test_every_spec_scenario_has_exactly_one_trace_entry(self):
        spec_text = SPEC.read_text(encoding="utf-8")
        expected = re.findall(r"^#### Scenario: (.+)$", spec_text, re.MULTILINE)
        rows = self.parse_matrix()
        actual = [scenario for scenario, _, _ in rows]
        self.assertEqual(len(actual), len(set(actual)), "追踪矩阵 Scenario 重复")
        self.assertEqual(set(expected), set(actual))

    def test_every_requirement_has_an_existing_automated_test(self):
        spec_text = SPEC.read_text(encoding="utf-8")
        requirements = set(
            re.findall(r"^### Requirement: (.+)$", spec_text, re.MULTILINE)
        )
        rows = self.parse_matrix()
        mapped_requirements = {requirement.strip() for _, requirement, _ in rows}
        self.assertEqual(requirements, mapped_requirements)
        for _, _, qualified_name in rows:
            with self.subTest(test=qualified_name):
                module_name, class_name, method_name = qualified_name.rsplit(".", 2)
                module = importlib.import_module(module_name)
                case = getattr(module, class_name)
                self.assertTrue(callable(getattr(case, method_name)))

    def test_document_links_and_implemented_boundaries_are_current(self):
        docs = (
            ROOT / "docs" / "architecture" / "README.md",
            ROOT / "docs" / "architecture" / "supervised-execution-actions.md",
            ROOT / "docs" / "development" / "README.md",
            ROOT / "docs" / "operations" / "README.md",
        )
        combined = ""
        for document in docs:
            text = document.read_text(encoding="utf-8")
            combined += text
            for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", text):
                if "://" not in target and not target.startswith("#"):
                    self.assertTrue((document.parent / target).resolve().exists(), target)
        for expected in (
            "contract_validation.py",
            "dependency_validation.py",
            "scope_analysis.py",
            "scope_authorization.py",
            "verification.py",
            "budget_policy.py",
            "hard_stop_policy.py",
            "transition_policy.py",
            "ports.py",
            "adapters/manifest.py",
            "supervised-execution-actions.md",
            "python -m tools.supervised_execution.dry_run",
            "不执行",
            "目标状态决策",
            "不等于外部状态已经改变",
            "不会持久化",
        ):
            self.assertIn(expected, combined)

    def test_pre_archive_record_keeps_coordinator_gate_explicit(self):
        text = PRE_ARCHIVE.read_text(encoding="utf-8")
        self.assertIn("COORDINATOR_ACCEPTANCE_PENDING", text)
        self.assertIn("不得据此宣称外部执行闭环完成", text)
        self.assertIn("未执行归档", text)


if __name__ == "__main__":
    unittest.main()
