import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import project_template as template  # noqa: E402


class ProjectTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_root = ROOT / ".test-tmp"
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

    def test_dry_run_does_not_create_target(self):
        target = self.case / "dry-target"
        report = template.apply_templates(target, "演示项目", dry_run=True)
        self.assertTrue(report["ok"])
        self.assertFalse(target.exists())
        self.assertEqual(len(template.CANONICAL_PROJECT_PATHS), len(report["actions"]))
        self.assertTrue(all(item["action"] == "would-create" for item in report["actions"]))

    def test_existing_file_is_not_overwritten(self):
        target = self.case / "existing"
        template.apply_templates(target, "Existing")
        agents = target / "AGENTS.md"
        agents.write_text("用户内容\n", encoding="utf-8")
        report = template.apply_templates(target, "Existing")
        self.assertFalse(report["ok"])
        self.assertEqual("用户内容\n", agents.read_text(encoding="utf-8"))
        self.assertEqual(1, report["conflicts"])

    def test_repeated_run_is_idempotent(self):
        target = self.case / "repeat"
        first = template.apply_templates(target, "Repeat")
        second = template.apply_templates(target, "Repeat")
        self.assertTrue(first["ok"])
        self.assertTrue(second["ok"])
        self.assertTrue(all(item["action"] == "unchanged" for item in second["actions"]))

    def test_illegal_target_and_project_name_are_rejected(self):
        with self.assertRaises(template.TemplateError):
            template.apply_templates(ROOT, "Bad Target")
        with self.assertRaises(template.TemplateError):
            template.apply_templates(self.case / "x", "../bad")

    def test_invalid_manifest_is_rejected(self):
        manifest = {
            "schemaVersion": 1,
            "portfolio": {"id": "demo", "name": "Demo", "docsEntry": "docs/README.md"},
            "workspaces": [
                {
                    "id": "bad",
                    "kind": "repository",
                    "path": "../outside",
                    "roles": ["unknown"],
                    "docsEntry": "docs/README.md",
                    "validation": [{"name": "test", "command": "pytest", "cwd": "."}],
                }
            ],
        }
        errors = template.validate_manifest(manifest, self.case)
        self.assertGreaterEqual(len(errors), 3)

    def test_default_and_generated_manifests_are_valid(self):
        root_data = json.loads((ROOT / "control" / "projects.json").read_text(encoding="utf-8"))
        self.assertEqual([], template.validate_manifest(root_data, ROOT))

        target = self.case / "valid"
        template.apply_templates(target, "Valid Project")
        data = json.loads((target / "control" / "projects.json").read_text(encoding="utf-8"))
        self.assertEqual([], template.validate_manifest(data, target))
        self.assertEqual("Valid Project", data["portfolio"]["name"])
        self.assertEqual("valid-project", data["portfolio"]["id"])

    def test_root_agents_is_the_only_agents_source(self):
        target = self.case / "single-source"
        template.apply_templates(target, "Single Source")
        self.assertEqual(
            (ROOT / "AGENTS.md").read_bytes(),
            (target / "AGENTS.md").read_bytes(),
        )
        self.assertFalse((ROOT / "templates" / "project" / "AGENTS.md.template").exists())
        self.assertNotIn(
            "docs/architecture/supervised-execution-actions.md",
            template.CANONICAL_PROJECT_PATHS,
        )
        self.assertFalse(
            (target / "docs/architecture/supervised-execution-actions.md").exists()
        )

    def test_agents_copy_preserves_crlf_bytes_and_is_idempotent(self):
        source = self.case / "source-agents.md"
        source.write_bytes(b"# AGENTS\r\n\r\nRules\r\n")
        target = self.case / "crlf-target"
        with mock.patch.object(template, "canonical_files", return_value=(("AGENTS.md", source),)):
            first = template.apply_templates(target, "CRLF")
            second = template.apply_templates(target, "CRLF")
        self.assertTrue(first["ok"])
        self.assertEqual(source.read_bytes(), (target / "AGENTS.md").read_bytes())
        self.assertEqual("unchanged", second["actions"][0]["action"])

    def test_initialize_dry_run_and_apply(self):
        target = self.case / "initialize"
        template.apply_templates(target, "Before")
        before = {
            relative: (target / relative).read_bytes() for relative in template.IDENTITY_PATHS
        }

        preview = template.initialize_project(
            target, "初始化项目", project_identity="initialized-project", dry_run=True
        )
        self.assertTrue(preview["ok"])
        self.assertTrue(all((target / relative).read_bytes() == content for relative, content in before.items()))
        self.assertTrue(all(item["action"] == "would-update" for item in preview["actions"]))

        result = template.initialize_project(
            target, "初始化项目", project_identity="initialized-project"
        )
        self.assertTrue(result["ok"])
        self.assertEqual("# 初始化项目", (target / "README.md").read_text(encoding="utf-8").splitlines()[0])
        self.assertIn("  Project: 初始化项目", (target / "openspec" / "config.yaml").read_text(encoding="utf-8"))
        manifest = json.loads((target / "control" / "projects.json").read_text(encoding="utf-8"))
        self.assertEqual("初始化项目", manifest["portfolio"]["name"])
        self.assertEqual("initialized-project", manifest["portfolio"]["id"])


if __name__ == "__main__":
    unittest.main()
