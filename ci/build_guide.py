#!/usr/bin/env python3
"""Build the one-page HTML guide from the Markdown chapters.

markdown-it-py turns Markdown into HTML and Pygments colors the code. This
script adds only what is specific to the guide: the order of chapters, the
menu, links between chapters inside one page, GitHub callouts and task lists.

The list of chapters is in site/guide.json and the page styles are in
site/guide.css. The menu uses the first heading of each chapter unless the
list gives another name.

A part of a chapter between <!-- site:skip --> and <!-- /site:skip --> is left
out of the page.

Usage:
  ci/build_guide.py            write docs/Embedded_Roadmap.html
  ci/build_guide.py --check    report whether that file is up to date
  ci/build_guide.py --self-test

Install the libraries first: pip install -r ci/requirements.txt
"""

from __future__ import annotations

import json
import os
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt
from markdown_it.token import Token
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.style import Style
from pygments.token import Comment, Keyword, Name, Number, Operator, Punctuation, String

from check_links import SCHEME, github_slug

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "site" / "guide.json"
STYLES = ROOT / "site" / "guide.css"
OUTPUT = ROOT / "docs" / "Embedded_Roadmap.html"

SKIP = re.compile(r"<!-- site:skip -->.*?<!-- /site:skip -->\n*", re.DOTALL)
CALLOUT = re.compile(r"\[!(\w+)\]\s*")
TASK = re.compile(r"\[([ xX])\]\s+")


class GuideStyle(Style):
    """Colors of code samples."""

    styles = {
        Comment: "italic #8f5902",
        Comment.Preproc: "italic #8f5902",
        Comment.PreprocFile: "noitalic #4e9a06",
        Keyword: "bold #204a87",
        Keyword.Type: "nobold #204a87",
        Name.Function: "bold #204a87",
        Number: "#0000cf",
        Operator: "bold #ce5c00",
        Punctuation: "bold #ce5c00",
        String: "#4e9a06",
    }


FORMATTER = HtmlFormatter(style=GuideStyle, nowrap=True)


def highlight_code(code: str, language: str, _attributes: str) -> str:
    """Return colored code, or an empty string to leave it plain."""
    if not language or language == "text":
        return ""
    return highlight(code, get_lexer_by_name(language, stripnl=False), FORMATTER)


MARKDOWN = MarkdownIt("commonmark", {"html": True, "highlight": highlight_code}).enable(["table", "strikethrough"])


class Chapter:
    """One Markdown file and the place it takes on the page."""

    def __init__(self, path: Path, menu: str | None = None) -> None:
        self.path = path
        self.id = path.stem
        # The introduction keeps plain anchors, so its own table of contents works unchanged.
        self.prefix = "" if self.id == "README" else f"{self.id}-"
        self.tokens = MARKDOWN.parse(SKIP.sub("", path.read_text(encoding="utf-8")))
        self.menu = menu or self.first_heading()

    def first_heading(self) -> str:
        for index, token in enumerate(self.tokens):
            if token.type == "heading_open":
                return plain_text(self.tokens[index + 1])
        raise ValueError(f"{self.path.name}: no heading for the menu")


def plain_text(inline) -> str:
    """Return the text of a heading without markup."""
    return "".join(child.content for child in inline.children if child.type in ("text", "code_inline"))


def page_link(value: str, chapter: Chapter, chapters: dict[Path, Chapter]) -> str:
    """Return the address of a chapter link or file inside the one-page guide."""
    if not value or value.startswith("//") or SCHEME.match(value):
        return value

    raw_path, _, anchor = value.partition("#")
    target = (chapter.path.parent / unquote(raw_path)).resolve() if raw_path else chapter.path
    if target in chapters:
        linked = chapters[target]
        return f"#{linked.prefix}{unquote(anchor)}" if anchor else f"#{linked.id}"

    relative = Path(os.path.relpath(target, OUTPUT.parent)).as_posix()
    return relative + ("/" if raw_path.endswith("/") else "") + (f"#{anchor}" if anchor else "")


def strip_marker(inline, pattern: re.Pattern[str]) -> str | None:
    """Remove a marker such as [!TIP] or [ ] from the start of a text and return its value."""
    first = inline.children[0] if inline.children else None
    match = pattern.match(first.content) if first and first.type == "text" else None
    if match is None:
        return None
    first.content = first.content[match.end() :]
    if not first.content and len(inline.children) > 1 and inline.children[1].type == "softbreak":
        del inline.children[:2]
    return match.group(1)


def render(chapter: Chapter, chapters: dict[Path, Chapter]) -> str:
    """Return the HTML of one chapter."""
    tokens = chapter.tokens
    seen: dict[str, int] = {}
    lists = []

    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            slug = github_slug(tokens[index + 1].content)
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            token.attrSet("id", chapter.prefix + (slug if count == 0 else f"{slug}-{count}"))

        elif token.type == "blockquote_open" and tokens[index + 2].type == "inline":
            kind = strip_marker(tokens[index + 2], CALLOUT)
            if kind:
                token.attrSet("class", f"callout callout-{kind.lower()}")

        elif token.type in ("bullet_list_open", "ordered_list_open"):
            lists.append(token)
        elif token.type in ("bullet_list_close", "ordered_list_close"):
            lists.pop()
        elif token.type == "list_item_open" and tokens[index + 2].type == "inline":
            inline = tokens[index + 2]
            state = strip_marker(inline, TASK)
            if state:
                lists[-1].attrSet("class", "task-list")
                checked = "" if state == " " else " checked"
                start = Token("html_inline", "", 0, content=f'<label><input type="checkbox"{checked}> ')
                inline.children = [start, *inline.children, Token("html_inline", "", 0, content="</label>")]

        if token.type == "inline":
            for child in token.children:
                for attribute in ("href", "src"):
                    value = child.attrGet(attribute)
                    if value is not None:
                        # markdown-it percent-encodes addresses, but ids on the page are plain text.
                        child.attrSet(attribute, page_link(value, chapter, chapters))

    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})


def build_guide() -> str:
    """Return the complete page."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    chapters = {}
    for entry in config["chapters"]:
        path = ROOT / entry["file"]
        chapters[path] = Chapter(path, entry.get("menu"))

    menu = "\n".join(f'<a href="#{chapter.id}">{escape(chapter.menu, quote=False)}</a>' for chapter in chapters.values())
    sections = "\n".join(
        f'<section id="{chapter.id}">\n{render(chapter, chapters)}</section>' for chapter in chapters.values()
    )
    # Colors only: the full Pygments stylesheet also changes the background and line height of code.
    code_colors = "\n".join(FORMATTER.get_token_style_defs("pre code"))
    return f"""<!DOCTYPE html>
<!-- Generated by ci/build_guide.py from the Markdown chapters. Edit those files instead of this one. -->
<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{escape(config["description"])}">
<title>{escape(config["title"], quote=False)}</title>
<style>
{STYLES.read_text(encoding="utf-8").strip()}
{code_colors}
</style></head><body>
<nav>
{menu}
</nav>
<main>
{sections}
</main></body></html>
"""


def self_test() -> int:
    """Check the rules of the guide against known examples."""
    first = ROOT / "docs" / "01-memory-pointers.md"
    second = ROOT / "docs" / "10-answers.md"
    readme = ROOT / "README.md"
    chapters = {path: Chapter(path) for path in (readme, first, second)}

    link_cases = [
        (first, "10-answers.md", "#10-answers"),
        (first, "10-answers.md#розділ-1", "#10-answers-розділ-1"),
        (first, "../README.md", "#README"),
        (first, "#терміни", "#01-memory-pointers-терміни"),
        (first, "images/02-pointer.png", "images/02-pointer.png"),
        (first, "../code/c/01_pointers.c", "../code/c/01_pointers.c"),
        (first, "https://wokwi.com", "https://wokwi.com"),
        (readme, "#-зміст", "#-зміст"),
        (readme, "docs/images/", "images/"),
        (readme, "docs/ROADMAP.md", "ROADMAP.md"),
        (readme, "LICENSE", "../LICENSE"),
    ]
    failed = 0
    for path, value, expected in link_cases:
        actual = page_link(value, chapters[path], chapters)
        if actual != expected:
            failed += 1
            print(f"FAIL link {value!r}: {actual!r}, expected {expected!r}")

    render_cases = [
        ("## A\n\n## A\n", ['id="x-a"', 'id="x-a-1"']),
        ("> [!TIP]\n> Text\n", ['<blockquote class="callout callout-tip">', "<p>Text</p>"]),
        ("- [ ] one\n- [x] two\n", ['<ul class="task-list">', '"checkbox"> one</label>', '"checkbox" checked> two</label>']),
        ("```c\nint a;\n```\n", ['<span class="kt">int</span>']),
        ("```text\na < b\n```\n", ["a &lt; b"]),
        ("a\n\n<!-- site:skip -->\nb\n<!-- /site:skip -->\n\nc\n", ["<p>a</p>\n<p>c</p>"]),
    ]
    for source, expected_parts in render_cases:
        chapter = Chapter.__new__(Chapter)
        chapter.path, chapter.id, chapter.prefix = first, "x", "x-"
        chapter.tokens = MARKDOWN.parse(SKIP.sub("", source))
        actual = render(chapter, {})
        for part in expected_parts:
            if part not in actual:
                failed += 1
                print(f"FAIL render {source!r}: no {part!r} in {actual!r}")

    if failed:
        return 1
    print(f"build_guide self-test: all {len(link_cases) + len(render_cases)} cases pass")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--self-test"]:
        return self_test()

    page = build_guide()
    if sys.argv[1:] == ["--check"]:
        if OUTPUT.exists() and OUTPUT.read_text(encoding="utf-8") == page:
            print(f"guide: {OUTPUT.relative_to(ROOT)} is up to date")
            return 0
        print(f"guide: {OUTPUT.relative_to(ROOT)} is out of date, run: python3 ci/build_guide.py")
        return 1

    OUTPUT.write_text(page, encoding="utf-8")
    print(f"guide: wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
