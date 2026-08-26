import unittest
from pathlib import Path

from tools.orca_automation.__main__ import _parser


class NativeBoundaryTests(unittest.TestCase):
    def test_python_has_no_orca_lifecycle_state_machine(self):
        root = Path(__file__).resolve().parents[1]
        package = root / "tools/orca_automation"
        self.assertFalse((package / "pipeline.py").exists())
        self.assertFalse((root / "tools/supervised_execution").exists())
        source = "\n".join(path.read_text(encoding="utf-8") for path in package.glob("*.py"))
        forbidden = (
            ".orca(", "orchestration", "worker-start", "worker-release",
            "dispatch-show", "worker-list", "max_attempts", "wait_timeout",
            "cleanup_worktree", "orcaEnvelope",
        )
        for token in forbidden:
            self.assertNotIn(token, source, token)

    def test_current_guides_offer_no_python_lifecycle_fallback(self):
        root = Path(__file__).resolve().parents[1]
        guides = "\n".join(
            (root / path).read_text(encoding="utf-8")
            for path in (
                "docs/operations/orca-automation.md",
                "docs/operations/orca-lifecycle.md",
            )
        )
        self.assertIn("不提供旧 pipeline 回退", guides)
        self.assertIn("terminal close", guides)
        self.assertIn("release_unknown", guides)

    def test_cli_exposes_only_deterministic_commands(self):
        parser = _parser()
        subparsers = next(action for action in parser._actions if action.dest == "command")
        self.assertEqual({"check", "gate", "integrate"}, set(subparsers.choices))


if __name__ == "__main__":
    unittest.main()
