"""md_toc 的测试：python -m unittest test_md_toc -v"""

import unittest

from md_toc import build_toc, extract_headings, insert_toc, slugify


class TestSlugify(unittest.TestCase):
    def test_english_and_punctuation(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_chinese_kept(self):
        self.assertEqual(slugify("自学 日志"), "自学-日志")

    def test_underscore_and_hyphen_kept(self):
        self.assertEqual(slugify("a_b-c d"), "a_b-c-d")


class TestExtract(unittest.TestCase):
    def test_levels_and_text(self):
        hs = extract_headings("# 一级\n\n## 二级\n正文\n### 三级 ###\n")
        self.assertEqual([(h.level, h.text) for h in hs],
                         [(1, "一级"), (2, "二级"), (3, "三级")])

    def test_code_block_ignored(self):
        md = "# 真标题\n\n```python\n# 这是注释不是标题\n```\n\n## 也是真标题\n"
        self.assertEqual([h.text for h in extract_headings(md)],
                         ["真标题", "也是真标题"])

    def test_duplicate_headings_get_suffix(self):
        hs = extract_headings("## 总结\n## 总结\n## 总结\n")
        self.assertEqual([h.anchor for h in hs], ["总结", "总结-1", "总结-2"])

    def test_inline_formatting_stripped(self):
        hs = extract_headings("## **加粗** 和 `code` 和 [链接](https://example.com)\n")
        self.assertEqual(hs[0].text, "加粗 和 code 和 链接")


class TestBuildToc(unittest.TestCase):
    def test_indent_by_level(self):
        toc = build_toc("# 标题\n## 第一章\n### 小节\n## 第二章\n")
        self.assertEqual(
            toc,
            "- [标题](#标题)\n  - [第一章](#第一章)\n"
            "    - [小节](#小节)\n  - [第二章](#第二章)",
        )

    def test_depth_filter(self):
        toc = build_toc("# 标题\n## 第一章\n### 小节\n", min_depth=2, max_depth=2)
        self.assertEqual(toc, "- [第一章](#第一章)")

    def test_no_headings(self):
        self.assertEqual(build_toc("只有正文\n"), "")


class TestInsertToc(unittest.TestCase):
    def test_insert_between_markers(self):
        md = "# 文档\n\n<!-- toc -->\n旧目录\n<!-- /toc -->\n\n## 第一章\n"
        out = insert_toc(md, "- [第一章](#第一章)")
        self.assertIn("<!-- toc -->\n\n- [第一章](#第一章)\n\n<!-- /toc -->", out)
        self.assertNotIn("旧目录", out)

    def test_missing_markers_raises(self):
        with self.assertRaises(ValueError):
            insert_toc("# 文档\n", "- [x](#x)")


if __name__ == "__main__":
    unittest.main()
