#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract one Markdown section by heading text.

Portable Python 3, standard library only. Reads and writes UTF-8.
Works on Windows and Linux.

A section starts at the matched heading and ends just before the next
heading of the same or higher level (lower or equal level number).
Child headings are included.

ATX headings (# ... ######) are supported. Setext headings (underline
with = for level 1, - for level 2) are recognized only in straightforward
cases; see --help and the notes in parse_headings().

This script does not invent official Obsidian CLI flags. It operates on
a local Markdown file the caller can already read.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

__version__ = "1.0.0"


@dataclass(frozen=True)
class Heading:
    """A heading found in a Markdown file.

    start_line / end_marker_line / section_end are 1-based inclusive
    line numbers in the source file. section_end is filled in after
    all headings are known.
    """

    level: int
    text: str
    start_line: int
    style: str  # "atx" or "setext"
    end_marker_line: int  # ATX: same as start_line; Setext: underline line
    section_end: int = 0


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8")
            except (OSError, ValueError):
                pass


def _is_frontmatter_open(line: str) -> bool:
    return line.strip() in ("---", "...")


def _frontmatter_end_index(lines: Sequence[str]) -> int:
    """Return the 0-based index after a leading YAML frontmatter block.

    If the file does not start with a closed frontmatter block, return 0.
    The closing --- / ... line is included in the skipped range.
    Unclosed opening fences are not treated as frontmatter, so a file
    that merely begins with a thematic break is left alone.
    """

    if not lines or not _is_frontmatter_open(lines[0]):
        return 0
    for i in range(1, len(lines)):
        if _is_frontmatter_open(lines[i]):
            return i + 1
    return 0


def _fence_open(line: str) -> Optional[Tuple[str, int]]:
    """If line opens a fenced code block, return (fence_char, fence_len)."""

    raw = line.rstrip("\n")
    leading = len(raw) - len(raw.lstrip(" "))
    if leading > 3:
        return None
    body = raw[leading:]
    if body.startswith("```"):
        char, rest = "`", body
    elif body.startswith("~~~"):
        char, rest = "~", body
    else:
        return None
    n = 0
    for ch in rest:
        if ch == char:
            n += 1
        else:
            break
    if n < 3:
        return None
    # A fence info string must not contain the fence character (CommonMark).
    info = rest[n:]
    if char == "`" and "`" in info:
        return None
    return char, n


def _fence_close(line: str, char: str, min_len: int) -> bool:
    raw = line.rstrip("\n")
    leading = len(raw) - len(raw.lstrip(" "))
    if leading > 3:
        return False
    body = raw[leading:]
    n = 0
    for ch in body:
        if ch == char:
            n += 1
        else:
            break
    if n < min_len:
        return False
    return body[n:].strip() == ""


def _atx_heading(line: str) -> Optional[Tuple[int, str]]:
    """Parse an ATX heading. Return (level, text) or None.

    Follows CommonMark closely enough for vault notes: 0–3 spaces of
    indent, 1–6 hashes, a space (or end of line) before the text,
    optional closing hashes.
    """

    raw = line.rstrip("\n")
    leading = len(raw) - len(raw.lstrip(" "))
    if leading > 3:
        return None
    body = raw[leading:]
    if not body.startswith("#"):
        return None
    n = 0
    for ch in body:
        if ch == "#":
            n += 1
        else:
            break
    if n < 1 or n > 6:
        return None
    rest = body[n:]
    if rest and rest[0] not in " \t":
        # "#foo" is not an ATX heading.
        return None
    text = rest.strip()
    if text:
        # Strip optional closing sequence of hashes.
        i = len(text)
        while i > 0 and text[i - 1] == "#":
            i -= 1
        if i < len(text) and i > 0 and text[i - 1] in " \t":
            text = text[:i].rstrip()
        elif i == 0:
            # The heading text was only hashes (already opened by the
            # prefix). Treat as an empty heading.
            text = ""
    return n, text


def _setext_underline(line: str) -> Optional[int]:
    """Return 1 or 2 if the line is a Setext underline, else None.

    Only a line of all '=' or all '-' (0–3 spaces indent, optional
    trailing whitespace) is accepted. Spaced dashes ("- - -") and
    other thematic-break forms are not treated as Setext. This is
    intentional: those cases are easy to misread, and this script
    does not claim to handle them.
    """

    raw = line.rstrip("\n")
    leading = len(raw) - len(raw.lstrip(" "))
    if leading > 3:
        return None
    body = raw[leading:].rstrip(" \t")
    if not body:
        return None
    if all(ch == "=" for ch in body):
        return 1
    if all(ch == "-" for ch in body):
        return 2
    return None


def _possible_setext_text(line: str) -> bool:
    """Whether a line may be the text of a Setext heading.

    Reject blank lines, ATX headings, and fenced-code openers. Other
    ambiguous cases (block quotes, list items, tables) are not claimed
    to be handled: a following '=' / '-' underline will still make a
    Setext heading, matching the common note style, but callers should
    not rely on edge-case CommonMark compatibility.
    """

    if not line.strip():
        return False
    raw = line.rstrip("\n")
    leading = len(raw) - len(raw.lstrip(" "))
    if leading > 3:
        return False
    if _atx_heading(line) is not None:
        return False
    if _fence_open(line) is not None:
        return False
    return True


def parse_headings(lines: Sequence[str]) -> List[Heading]:
    """Return headings in document order, with section_end filled in.

    Headings inside a leading YAML frontmatter block or inside a fenced
    code block are ignored as structure. Setext is only recognized when
    a candidate text line is immediately followed by a plain '=' or '-'
    underline (no blank line in between).
    """

    start = _frontmatter_end_index(lines)
    found: List[Heading] = []
    fence: Optional[Tuple[str, int]] = None
    i = start
    n = len(lines)
    while i < n:
        line = lines[i]
        if fence is not None:
            if _fence_close(line, fence[0], fence[1]):
                fence = None
            i += 1
            continue
        opened = _fence_open(line)
        if opened is not None:
            fence = opened
            i += 1
            continue
        atx = _atx_heading(line)
        if atx is not None:
            level, text = atx
            found.append(
                Heading(
                    level=level,
                    text=text,
                    start_line=i + 1,
                    style="atx",
                    end_marker_line=i + 1,
                )
            )
            i += 1
            continue
        if (
            _possible_setext_text(line)
            and i + 1 < n
            and fence is None
        ):
            # Peek at the next line, but only if it is not itself a fence.
            nxt = lines[i + 1]
            if _fence_open(nxt) is None:
                underline = _setext_underline(nxt)
                if underline is not None:
                    found.append(
                        Heading(
                            level=underline,
                            text=line.strip(),
                            start_line=i + 1,
                            style="setext",
                            end_marker_line=i + 2,
                        )
                    )
                    i += 2
                    continue
        i += 1

    total = len(lines)
    filled: List[Heading] = []
    for idx, h in enumerate(found):
        end = total
        for later in found[idx + 1 :]:
            if later.level <= h.level:
                end = later.start_line - 1
                break
        filled.append(
            Heading(
                level=h.level,
                text=h.text,
                start_line=h.start_line,
                style=h.style,
                end_marker_line=h.end_marker_line,
                section_end=end,
            )
        )
    return filled


def normalize_heading_query(query: str) -> str:
    """Strip leading ATX hashes from a user-supplied heading query."""

    text = query.strip()
    if text.startswith("#"):
        n = 0
        for ch in text:
            if ch == "#":
                n += 1
            else:
                break
        if n <= 6:
            rest = text[n:]
            if not rest or rest[0] in " \t":
                text = rest.strip()
    return text


def find_matches(
    headings: Sequence[Heading],
    query: str,
    *,
    level: Optional[int] = None,
    ignore_case: bool = False,
) -> List[Heading]:
    needle = normalize_heading_query(query)
    if ignore_case:
        needle = needle.casefold()
    out: List[Heading] = []
    for h in headings:
        if level is not None and h.level != level:
            continue
        hay = h.text.casefold() if ignore_case else h.text
        if hay == needle:
            out.append(h)
    return out


def extract_section(
    lines: Sequence[str],
    heading: Heading,
) -> str:
    # section_end is inclusive; slice is start-1 : section_end
    start = heading.start_line - 1
    end = heading.section_end
    chunk = lines[start:end]
    return "\n".join(chunk) + ("\n" if chunk else "")


def _read_lines(path: Path) -> List[str]:
    # utf-8-sig strips a BOM if present (common on Windows-created files).
    text = path.read_text(encoding="utf-8-sig")
    return text.splitlines()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="extract_section.py",
        description=(
            "从 Markdown 文件中按标题抽取一节（含子标题，直到下一同级或更高级标题之前）。"
            "用于在能直接读库文件时，补齐官方 CLI read 没有 heading= 的缺口。"
        ),
        epilog=(
            "边界与取舍（不会假装已处理）："
            " 1) 围栏代码块（``` / ~~~）内的标题不作为结构；"
            " 2) 文件开头成对的 YAML frontmatter（--- ... ---）内不解析标题，"
            "且不把 frontmatter 的结束线当成 Setext 下划线；"
            " 3) Setext 只认「上一行非空 + 紧随其后一行纯 = 或纯 -」这一种稳妥形式，"
            "不把 - - -、***、___ 等主题分隔线当成标题；"
            " 4) 引用块、列表项、表格单元格里的标题兼容性不做保证；"
            " 5) 重复标题默认抽取第一次出现，并向 stderr 发出警告；"
            "用 --nth 选择第几次，或用 --strict 在重复时失败；"
            " 6) 超长一节会原样输出，由调用方再按更小标题切分。"
            " 不确定官方 CLI 参数时，请运行 obsidian help <command>，不要假设本脚本能替代 CLI。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Markdown 文件路径",
    )
    parser.add_argument(
        "heading",
        nargs="?",
        help="标题文本（可带或不带前导 #）",
    )
    parser.add_argument(
        "--file",
        dest="file_opt",
        metavar="PATH",
        help="与位置参数 file 相同，二选一",
    )
    parser.add_argument(
        "--heading",
        dest="heading_opt",
        metavar="TEXT",
        help="与位置参数 heading 相同，二选一",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="只列出文件中的标题（层级、行号、样式、文本），不抽取",
    )
    parser.add_argument(
        "--nth",
        type=int,
        default=1,
        metavar="N",
        help="重复标题时取第 N 次出现（从 1 计，默认 1）",
    )
    parser.add_argument(
        "--level",
        type=int,
        choices=(1, 2, 3, 4, 5, 6),
        help="只匹配指定层级，用于同名不同级的标题",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="存在多个匹配时以状态码 2 失败，而不是警告后取 --nth",
    )
    parser.add_argument(
        "--ignore-case",
        action="store_true",
        help="标题匹配忽略大小写（对中文标题通常无影响）",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s " + __version__,
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    _configure_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)

    path_s = args.file_opt or args.file
    heading_q = args.heading_opt or args.heading

    if not path_s:
        parser.error("必须提供 Markdown 文件路径")
    path = Path(path_s)
    if not path.is_file():
        print(f"错误：找不到文件：{path}", file=sys.stderr)
        return 1

    try:
        lines = _read_lines(path)
    except OSError as exc:
        print(f"错误：无法读取 {path}：{exc}", file=sys.stderr)
        return 1
    except UnicodeDecodeError as exc:
        print(f"错误：文件不是合法 UTF-8：{path}：{exc}", file=sys.stderr)
        return 1

    headings = parse_headings(lines)

    if args.list:
        if not headings:
            print("（未发现标题）", file=sys.stderr)
            return 0
        for h in headings:
            print(
                f"L{h.start_line}-L{h.section_end}\t"
                f"h{h.level}\t{h.style}\t{h.text}"
            )
        return 0

    if not heading_q:
        parser.error("必须提供标题，或改用 --list")
    if args.nth < 1:
        parser.error("--nth 必须是从 1 开始的正整数")

    matches = find_matches(
        headings,
        heading_q,
        level=args.level,
        ignore_case=args.ignore_case,
    )
    needle = normalize_heading_query(heading_q)
    if not matches:
        level_hint = f" 且层级={args.level}" if args.level else ""
        print(
            f"错误：未找到标题{level_hint}：{needle}",
            file=sys.stderr,
        )
        return 1
    if len(matches) > 1:
        locs = ", ".join(
            f"L{h.start_line}(h{h.level})" for h in matches
        )
        if args.strict:
            print(
                f"错误：标题重复 {len(matches)} 次（{locs}），且指定了 --strict",
                file=sys.stderr,
            )
            return 2
        print(
            f"警告：标题重复 {len(matches)} 次（{locs}），按 --nth={args.nth} 抽取",
            file=sys.stderr,
        )
    if args.nth > len(matches):
        print(
            f"错误：--nth={args.nth} 超出匹配次数 {len(matches)}",
            file=sys.stderr,
        )
        return 1

    chosen = matches[args.nth - 1]
    print(
        f"# extract_section: {path} / {chosen.text} "
        f"(h{chosen.level} {chosen.style} L{chosen.start_line}-L{chosen.section_end})",
        file=sys.stderr,
    )
    sys.stdout.write(extract_section(lines, chosen))
    return 0


if __name__ == "__main__":
    sys.exit(main())
