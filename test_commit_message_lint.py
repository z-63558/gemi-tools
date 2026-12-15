"""commit_message_lint 的测试：python3 -m pytest test_commit_message_lint.py
或 python3 -m unittest test_commit_message_lint
"""

import unittest

from commit_message_lint import lint_message


class TestLintMessage(unittest.TestCase):
    def test_simple_feat_passes(self):
        self.assertEqual(lint_message("feat: 新增文件整理工具"), [])

    def test_scope_passes(self):
        self.assertEqual(lint_message("fix(csv): 跳过空行时不再报错"), [])

    def test_breaking_change_bang_passes(self):
        self.assertEqual(lint_message("feat!: 改掉旧的命令行参数"), [])

    def test_body_with_blank_line_passes(self):
        msg = "docs: 更新自学日志\n\n补上第四课的记录。"
        self.assertEqual(lint_message(msg), [])

    def test_empty_fails(self):
        self.assertTrue(lint_message(""))
        self.assertTrue(lint_message("   \n  "))

    def test_missing_type_fails(self):
        problems = lint_message("新增文件整理工具")
        self.assertTrue(any("格式不对" in p for p in problems))

    def test_unknown_type_fails(self):
        problems = lint_message("update: 改了点东西")
        self.assertTrue(any("不在允许列表" in p for p in problems))

    def test_missing_space_after_colon_fails(self):
        self.assertTrue(lint_message("feat:新增工具"))

    def test_trailing_period_fails(self):
        problems = lint_message("fix: 修好空行报错。")
        self.assertTrue(any("句号" in p for p in problems))

    def test_too_long_fails(self):
        problems = lint_message("feat: " + "很" * 80)
        self.assertTrue(any("太长" in p for p in problems))

    def test_body_without_blank_line_fails(self):
        problems = lint_message("docs: 更新日志\n直接写正文")
        self.assertTrue(any("空一行" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
