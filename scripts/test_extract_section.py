#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Basic tests for extract_section.py using the bundled fixtures."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "extract_section.py"
SAMPLE = HERE / "fixtures" / "sample.md"
EDGES = HERE / "fixtures" / "edges.md"

# Make "import extract_section" work when tests are run from any cwd.
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import extract_section as es  # noqa: E402


def _run(args, path=SAMPLE):
    cmd = [sys.executable, str(SCRIPT), *args]
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class ParseAndExtractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample_lines = es._read_lines(SAMPLE)
        cls.sample_headings = es.parse_headings(cls.sample_lines)
        cls.edge_lines = es._read_lines(EDGES)
        cls.edge_headings = es.parse_headings(cls.edge_lines)

    def _heading(self, text, *, nth=1, level=None):
        matches = es.find_matches(self.sample_headings, text, level=level)
        self.assertTrue(matches, f"expected to find heading {text!r}")
        return matches[nth - 1]

    def test_frontmatter_not_parsed_as_setext(self):
        texts = [h.text for h in self.sample_headings]
        self.assertNotIn("title: Fixture Note", texts)
        self.assertNotIn("tags:", texts)
        # First real heading should be the ATX h1.
        self.assertEqual(self.sample_headings[0].text, "总标题")
        self.assertGreaterEqual(self.sample_headings[0].start_line, 7)

    def test_code_fence_heading_ignored(self):
        texts = [h.text for h in self.sample_headings]
        self.assertNotIn("这不是真标题", texts)

    def test_atx_h2_includes_children_stops_before_next_h2(self):
        h = self._heading("2. 第一节 搜索")
        section = es.extract_section(self.sample_lines, h)
        self.assertIn("第一节正文甲。", section)
        self.assertIn("### 2.1 小节甲", section)
        self.assertIn("小节乙的内容", section)
        self.assertIn("## 这不是真标题", section)  # present as code, not structure
        self.assertNotIn("## 3. 第二节 很长", section)
        self.assertNotIn("第二节开头。", section)
        self.assertTrue(section.startswith("## 2. 第一节 搜索\n"))

    def test_atx_h3_only(self):
        h = self._heading("2.1 小节甲")
        section = es.extract_section(self.sample_lines, h)
        self.assertIn("小节甲的内容。", section)
        self.assertNotIn("小节乙的内容", section)
        self.assertTrue(section.startswith("### 2.1 小节甲\n"))

    def test_query_strips_leading_hashes(self):
        a = es.find_matches(self.sample_headings, "## 2. 第一节 搜索")
        b = es.find_matches(self.sample_headings, "2. 第一节 搜索")
        self.assertEqual(len(a), 1)
        self.assertEqual(a, b)

    def test_setext_h1_and_h2(self):
        h1s = es.find_matches(self.sample_headings, "Setext 一级")
        self.assertEqual(len(h1s), 1)
        self.assertEqual(h1s[0].style, "setext")
        self.assertEqual(h1s[0].level, 1)
        section1 = es.extract_section(self.sample_lines, h1s[0])
        self.assertIn("这是 Setext 一级标题下的正文。", section1)
        self.assertIn("Setext 二级", section1)
        self.assertIn("Setext 二级标题下的正文。", section1)
        # The following ATX h2 is lower or equal? h2 is level 2, setext h1 is
        # level 1, so the ATX h2 is a child and should be included until we
        # hit another h1. There is no later h1, but there is "## 中文与符号"
        # which is h2 — still a child of h1. So 中文与符号 would be included
        # in the h1 section. That's correct.
        self.assertIn("## 中文与符号：Bases / 元数据", section1)

        h2s = es.find_matches(self.sample_headings, "Setext 二级")
        self.assertEqual(len(h2s), 1)
        self.assertEqual(h2s[0].style, "setext")
        self.assertEqual(h2s[0].level, 2)
        section2 = es.extract_section(self.sample_lines, h2s[0])
        self.assertIn("Setext 二级标题下的正文。", section2)
        self.assertNotIn("## 中文与符号：Bases / 元数据", section2)

    def test_duplicate_headings_nth(self):
        matches = es.find_matches(self.sample_headings, "重复标题")
        self.assertEqual(len(matches), 2)
        first = es.extract_section(self.sample_lines, matches[0])
        second = es.extract_section(self.sample_lines, matches[1])
        self.assertIn("第一次出现", first)
        self.assertNotIn("第二次出现", first)
        self.assertIn("第二次出现", second)
        self.assertNotIn("第一次出现", second)

    def test_heading_with_slash_and_spaces(self):
        matches = es.find_matches(self.sample_headings, "中文与符号：Bases / 元数据")
        self.assertEqual(len(matches), 1)
        section = es.extract_section(self.sample_lines, matches[0])
        self.assertIn("包含斜杠与空格的标题正文。", section)

    def test_hashfoo_is_not_atx(self):
        texts = [h.text for h in self.edge_headings]
        self.assertNotIn("foo 这不是 ATX 标题", texts)
        self.assertIn("真正的 Setext 一级", texts)
        self.assertIn("正常二级", texts)

    def test_edges_frontmatter_closed(self):
        # Closing --- of frontmatter must not turn "status: open" into Setext.
        texts = [h.text for h in self.edge_headings]
        self.assertNotIn("status: open", texts)
        self.assertNotIn("title: Looks like underline", texts)


class CliTests(unittest.TestCase):
    def test_help_exits_zero(self):
        proc = _run(["--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("按标题抽取", proc.stdout)

    def test_extract_h2_via_cli(self):
        proc = _run([str(SAMPLE), "2. 第一节 搜索"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("第一节正文甲。", proc.stdout)
        self.assertIn("小节甲的内容。", proc.stdout)
        self.assertNotIn("第二节开头。", proc.stdout)
        self.assertIn("L", proc.stderr)

    def test_extract_with_long_options(self):
        proc = _run(["--file", str(SAMPLE), "--heading", "### 2.1 小节甲"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("小节甲的内容。", proc.stdout)
        self.assertNotIn("小节乙的内容", proc.stdout)

    def test_list_headings(self):
        proc = _run([str(SAMPLE), "--list"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("总标题", proc.stdout)
        self.assertIn("Setext 一级", proc.stdout)
        self.assertNotIn("这不是真标题", proc.stdout)

    def test_not_found(self):
        proc = _run([str(SAMPLE), "不存在的标题"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("未找到标题", proc.stderr)
        self.assertEqual(proc.stdout, "")

    def test_duplicate_warns_and_takes_first(self):
        proc = _run([str(SAMPLE), "重复标题"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("警告：标题重复", proc.stderr)
        self.assertIn("第一次出现", proc.stdout)
        self.assertNotIn("第二次出现", proc.stdout)

    def test_nth_second_duplicate(self):
        proc = _run([str(SAMPLE), "重复标题", "--nth", "2"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("第二次出现", proc.stdout)
        self.assertNotIn("第一次出现", proc.stdout)

    def test_strict_duplicate_fails(self):
        proc = _run([str(SAMPLE), "重复标题", "--strict"])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--strict", proc.stderr)
        self.assertEqual(proc.stdout, "")

    def test_missing_file(self):
        proc = _run(["/tmp/does-not-exist-extract-section.md", "总标题"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("找不到文件", proc.stderr)

    def test_setext_via_cli(self):
        proc = _run([str(SAMPLE), "Setext 二级"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Setext 二级标题下的正文。", proc.stdout)
        self.assertNotIn("包含斜杠与空格的标题正文。", proc.stdout)


if __name__ == "__main__":
    unittest.main()
