"""Markdown 目录生成器：扫描标题，生成带锚点链接的目录。

用法:
    python md_toc.py 文档.md              # 只预览目录，不改文件
    python md_toc.py 文档.md --write      # 把目录写进 <!-- toc --> 标记之间
    python md_toc.py 文档.md --min-depth 2 --max-depth 3

设计要点（自学笔记见 md_toc.md）:
- 默认只预览、--write 才真改文件（和文件整理工具同一套安全习惯）。
- 代码块（``` 或 ~~~）里的 # 不是标题，要跳过。
- 锚点按 GitHub 规则生成：小写、去标点、空格变连字符，
  中文保留；重名标题自动加 -1、-2 后缀，和 GitHub 一致。
- 标题里的链接/加粗/行内代码只取纯文字。
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_FENCE = re.compile(r"^\s*(```+|~~~+)")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_HTML_TAG = re.compile(r"<[^>]+>")

TOC_START = "<!-- toc -->"
TOC_END = "<!-- /toc -->"


@dataclass
class Heading:
    level: int
    text: str
    anchor: str


def plain_text(raw: str) -> str:
    """把标题里的 Markdown 标记剥掉，只留纯文字。"""
    text = _IMAGE.sub(r"\1", raw)
    text = _LINK.sub(r"\1", text)
    text = _HTML_TAG.sub("", text)
    text = text.replace("`", "")
    text = re.sub(r"(\*\*|__|\*|_|~~)", "", text)
    # ATX 标题结尾的 ### 是装饰，不是文字
    text = re.sub(r"\s+#+\s*$", "", text)
    return text.strip()


def slugify(text: str) -> str:
    """按 GitHub 的规则把标题文字变成锚点。"""
    slug = text.strip().lower()
    # 去掉标点：只保留字母（含中文）、数字、空格、连字符、下划线
    slug = re.sub(r"[^\w\s-]", "", slug, flags=re.UNICODE)
    slug = re.sub(r"\s+", "-", slug)
    return slug


def extract_headings(markdown: str) -> list[Heading]:
    headings: list[Heading] = []
    seen: dict[str, int] = {}
    in_fence = False
    fence_marker = ""
    for line in markdown.splitlines():
        fence = _FENCE.match(line)
        if fence:
            marker = fence.group(1)[:3]
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence = False
            continue
        if in_fence:
            continue
        match = _HEADING.match(line)
        if not match:
            continue
        text = plain_text(match.group(2))
        if not text:
            continue
        base = slugify(text)
        count = seen.get(base, 0)
        seen[base] = count + 1
        anchor = base if count == 0 else f"{base}-{count}"
        headings.append(Heading(level=len(match.group(1)), text=text, anchor=anchor))
    return headings


def build_toc(markdown: str, min_depth: int = 1, max_depth: int = 6) -> str:
    chosen = [h for h in extract_headings(markdown) if min_depth <= h.level <= max_depth]
    if not chosen:
        return ""
    base_level = min(h.level for h in chosen)
    lines = [
        f"{'  ' * (h.level - base_level)}- [{h.text}](#{h.anchor})" for h in chosen
    ]
    return "\n".join(lines)


def insert_toc(markdown: str, toc: str) -> str:
    """把目录写进 <!-- toc --> ... <!-- /toc --> 之间；没有标记就报错。"""
    start = markdown.find(TOC_START)
    end = markdown.find(TOC_END)
    if start == -1 or end == -1 or end < start:
        raise ValueError(
            f"文档里没有 {TOC_START} ... {TOC_END} 标记，"
            "先在想放目录的位置加上这两个标记再用 --write"
        )
    before = markdown[: start + len(TOC_START)]
    after = markdown[end:]
    return f"{before}\n\n{toc}\n\n{after}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="给 Markdown 文档生成目录")
    parser.add_argument("file", help="Markdown 文件路径")
    parser.add_argument("--write", action="store_true",
                        help="把目录写进文件的 toc 标记之间（默认只预览）")
    parser.add_argument("--min-depth", type=int, default=1)
    parser.add_argument("--max-depth", type=int, default=6)
    args = parser.parse_args(argv)

    path = Path(args.file)
    markdown = path.read_text(encoding="utf-8")
    toc = build_toc(markdown, args.min_depth, args.max_depth)
    if not toc:
        print("没有找到标题。", file=sys.stderr)
        return 1
    if args.write:
        try:
            path.write_text(insert_toc(markdown, toc), encoding="utf-8")
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(f"目录已写入 {path}")
    else:
        print(toc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
