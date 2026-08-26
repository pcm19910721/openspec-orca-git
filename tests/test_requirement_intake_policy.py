from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RequirementIntakePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")

    def test_discussion_is_not_formalization_or_implementation_authority(self):
        self.assertIn("## 需求讨论与实施门禁", self.agents)
        self.assertIn("默认处于讨论阶段", self.agents)
        self.assertIn("不得创建或修改 OpenSpec change", self.agents)
        self.assertIn("不得创建 Task Spec、Orca 资源、Worktree 或实现修改", self.agents)

    def test_plain_language_confirmation_covers_user_decisions(self):
        for field in (
            "遇到的问题",
            "希望得到的结果",
            "范围内事项",
            "范围外事项",
            "验收方式",
            "未决事项",
        ):
            with self.subTest(field=field):
                self.assertIn(field, self.agents)
        self.assertIn("用户能够直接操作或观察", self.agents)

    def test_formalization_and_implementation_are_separate_gates(self):
        formalization = self.agents.index("需求正式化确认")
        implementation = self.agents.index("实施确认")
        self.assertLess(formalization, implementation)
        self.assertIn("只授权创建或更新 OpenSpec", self.agents)
        self.assertIn("不等于实施授权", self.agents)
        self.assertIn("明确要求开始实施", self.agents)
        self.assertIn("重新取得实施确认", self.agents)


if __name__ == "__main__":
    unittest.main()
