import ast
import copy
import dataclasses
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_supervised_execution_contract import ROOT, decode, execution, valid_contract_data

from supervised_execution.adapters import FilesystemPathResolver, ManifestError, load_manifest
from supervised_execution.budget_policy import evaluate_budget_stop
from supervised_execution.contract_validation import validate_contract
from supervised_execution.dry_run import dry_run_files
from supervised_execution.scope_authorization import authorize_operation
from supervised_execution.transition_policy import transition_task


class MemoryWorkspaceResolver:
    def resolve_workspace(self, workspace_id):
        return execution.WorkspaceResolution(workspace_id, "memory-root", "memory-manifest")


class MemoryFinalPathResolver:
    def resolve_final_path(self, workspace_root_ref, requested_path):
        return execution.ResolvedPath(requested_path, requested_path, True)


class MemoryBaselineReader:
    def read_baseline(self, workspace):
        return (execution.BaselineEntry("existing.txt", "sha256:value"),)


class MemoryEvidenceStore:
    def __init__(self):
        self.items = []

    def append_evidence(self, evidence):
        self.items.append(evidence)

    def list_evidence(self, run_id, task_id):
        return tuple(self.items)


class MemoryAuditStore:
    def __init__(self):
        self.items = []

    def append_event(self, event):
        self.items.append(event)

    def list_events(self, run_id, task_id):
        return tuple(self.items)


class PortContractTests(unittest.TestCase):
    def test_memory_doubles_satisfy_all_domain_ports(self):
        self.assertIsInstance(MemoryWorkspaceResolver(), execution.WorkspaceResolver)
        self.assertIsInstance(MemoryFinalPathResolver(), execution.FinalPathResolver)
        self.assertIsInstance(MemoryBaselineReader(), execution.BaselineReader)
        self.assertIsInstance(MemoryEvidenceStore(), execution.EvidenceStore)
        self.assertIsInstance(MemoryAuditStore(), execution.AuditStore)

    def test_domain_core_has_no_execution_engine_dependencies(self):
        core_files = tuple(
            path
            for path in (ROOT / "tools" / "supervised_execution").glob("*.py")
            if path.name not in {"dry_run.py", "__init__.py"}
        )
        forbidden = {"git", "orca", "asyncio", "subprocess", "pathlib", "project_template"}
        imported = set()
        for path in core_files:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imported.add(node.module.split(".")[0])
        self.assertEqual(set(), forbidden.intersection(imported))

    def test_canonical_actions_do_not_depend_on_compatibility_facades(self):
        actions = {
            "contract_validation.py": {"validate_contract"},
            "revision_validation.py": {"validate_revision"},
            "dependency_validation.py": {"validate_contract_set", "find_dependency_cycle"},
            "scope_analysis.py": {"analyze_write_scope_overlap", "analyze_task_scopes"},
            "scope_authorization.py": {"authorize_operation"},
            "scope_expansion.py": {"authorize_scope_expansion"},
            "budget_policy.py": {"evaluate_budget_stop"},
            "hard_stop_policy.py": {"evaluate_hard_stop"},
            "recovery_policy.py": {"evaluate_recovery"},
            "transition_policy.py": {"transition_task"},
            "audit_log.py": {"append_audit_event"},
        }
        compatibility = {"models", "validation", "scope_lock", "stop_policy", "state_machine"}
        root = ROOT / "tools" / "supervised_execution"
        for filename, expected in actions.items():
            with self.subTest(action=filename):
                tree = ast.parse((root / filename).read_text(encoding="utf-8"))
                defined = {
                    node.name
                    for node in tree.body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and not node.name.startswith("_")
                }
                self.assertEqual(expected, defined)
                imported = {
                    node.module.split(".")[-1]
                    for node in ast.walk(tree)
                    if isinstance(node, ast.ImportFrom) and node.module
                }
                self.assertEqual(set(), compatibility.intersection(imported))

        self.assertIs(execution.validate_contract, validate_contract)
        self.assertIs(execution.authorize_operation, authorize_operation)
        self.assertIs(execution.evaluate_budget_stop, evaluate_budget_stop)
        self.assertIs(execution.transition_task, transition_task)


class AdapterAndDryRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_root = ROOT / ".test-supervised-execution"
        cls.temp_root.mkdir(exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        if cls.temp_root.exists():
            shutil.rmtree(cls.temp_root)

    def setUp(self):
        self.case = Path(tempfile.mkdtemp(dir=self.temp_root))

    def tearDown(self):
        if self.case.exists():
            shutil.rmtree(self.case)

    def write_manifest(self, data):
        path = self.case / "projects.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def valid_manifest(self):
        return {
            "schemaVersion": 1,
            "portfolio": {"id": "demo", "name": "Demo", "docsEntry": "docs/README.md"},
            "workspaces": [
                {
                    "id": "project-root",
                    "kind": "repository",
                    "path": ".",
                    "roles": ["coordinator", "worker"],
                    "docsEntry": "docs/README.md",
                    "validation": [
                        {
                            "name": "must-not-run",
                            "command": ["python", "-c", "raise SystemExit(99)"],
                            "cwd": ".",
                        }
                    ],
                }
            ],
        }

    def test_manifest_adapter_freezes_valid_context_without_running_commands(self):
        path = self.write_manifest(self.valid_manifest())
        with mock.patch.object(subprocess, "run", side_effect=AssertionError("command executed")) as run:
            snapshot = load_manifest(path)
        run.assert_not_called()
        self.assertEqual(frozenset({"project-root"}), snapshot.workspace_ids)
        self.assertEqual(("python", "-c", "raise SystemExit(99)"), snapshot.workspaces[0].validation[0].command)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            snapshot.schema_version = 2

    def test_manifest_adapter_rejects_invalid_paths_roles_and_commands(self):
        data = self.valid_manifest()
        data["workspaces"][0]["path"] = "../outside"
        data["workspaces"][0]["roles"] = ["unknown"]
        data["workspaces"][0]["validation"][0]["command"] = "pytest"
        with self.assertRaises(ManifestError) as caught:
            load_manifest(self.write_manifest(data))
        message = str(caught.exception)
        self.assertIn("上级跳转", message)
        self.assertIn("非法角色", message)
        self.assertIn("参数数组", message)

    def test_manifest_adapter_accepts_every_governance_role(self):
        import project_template

        for role in sorted(project_template.ALLOWED_ROLES):
            with self.subTest(role=role):
                data = self.valid_manifest()
                data["workspaces"][0]["roles"] = [role]
                snapshot = load_manifest(self.write_manifest(data))
                self.assertEqual((role,), snapshot.workspaces[0].roles)

    def test_filesystem_adapter_only_resolves_final_paths(self):
        workspace = self.case / "workspace"
        workspace.mkdir()
        resolver = FilesystemPathResolver()
        inside = resolver.resolve_final_path(str(workspace), "nested/file.txt")
        self.assertTrue(inside.within_workspace)
        self.assertEqual("nested/file.txt", inside.workspace_relative_path)
        outside = resolver.resolve_final_path(str(workspace), "../outside.txt")
        self.assertFalse(outside.within_workspace)
        self.assertFalse((workspace / "nested").exists())

    def test_dry_run_reports_cycle_and_scope_conflict_without_mutation(self):
        workspace = self.case / "workspace"
        workspace.mkdir()
        sentinel = workspace / "sentinel.txt"
        sentinel.write_text("unchanged", encoding="utf-8")
        agent_state = {"task": "READY", "workers": 0}
        before_files = {path.relative_to(workspace).as_posix(): path.read_bytes() for path in workspace.rglob("*") if path.is_file()}
        before_state = copy.deepcopy(agent_state)

        task_a = valid_contract_data("task-a", ["task-b"])
        task_b = valid_contract_data("task-b", ["task-a"])
        task_a["allowedPaths"] = ["tools"]
        task_b["allowedPaths"] = ["tools/supervised_execution"]
        contract_path = self.case / "contracts.json"
        contract_path.write_text(json.dumps([task_a, task_b], ensure_ascii=False), encoding="utf-8")
        report = dry_run_files(contract_path, self.write_manifest(self.valid_manifest()))

        after_files = {path.relative_to(workspace).as_posix(): path.read_bytes() for path in workspace.rglob("*") if path.is_file()}
        self.assertTrue(report.dependency_cycles)
        # 循环依赖明确串行化，因此不再报告并行范围冲突。
        self.assertEqual((), report.scope_conflicts)
        self.assertEqual(before_files, after_files)
        self.assertEqual(before_state, agent_state)

        task_a["dependsOn"] = []
        task_b["dependsOn"] = []
        contract_path.write_text(json.dumps([task_a, task_b], ensure_ascii=False), encoding="utf-8")
        conflict = dry_run_files(contract_path, self.write_manifest(self.valid_manifest()))
        self.assertEqual(("tools/supervised_execution",), conflict.scope_conflicts[0][2])

    def test_dry_run_reports_invalid_scope_path_as_diagnostic(self):
        contract = valid_contract_data()
        contract["allowedPaths"] = ["../outside"]
        contract_path = self.case / "invalid-contract.json"
        contract_path.write_text(json.dumps(contract, ensure_ascii=False), encoding="utf-8")
        report = dry_run_files(contract_path, self.write_manifest(self.valid_manifest()))
        self.assertIn("invalid_scope_path", {item.code for item in report.diagnostics})
        self.assertEqual((), report.scope_conflicts)


if __name__ == "__main__":
    unittest.main()
