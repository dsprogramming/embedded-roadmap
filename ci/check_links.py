#!/usr/bin/env python3
"""Check local Markdown links, files, heading anchors and HTML references.

Every local link in every Markdown file must point to an existing file or
directory. If the target is a Markdown file and the link has an anchor, the
anchor must match a heading after GitHub's slug rules. External links are not
requested, so the check stays offline and deterministic.

The generated HTML guide is checked too: every internal #anchor must match an
element id, and every local href or src must point to an existing file.

Usage:
  ci/check_links.py
  ci/check_links.py --self-test

The script uses only the Python standard library.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
IGNORED = {".git", ".venv"}
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
INLINE_CODE = re.compile(r"`[^`\n]*`")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
TARGET = re.compile(r"\]\(")


def code_lines(text: str):
    """Yield (line number, line) for lines outside fenced code blocks."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if fence is None and stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            continue
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        yield number, line


def strip_inline_markup(text: str) -> str:
    """Remove inline Markdown that would not be part of a GitHub heading slug."""
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text.replace("`", "")


def github_slug(text: str) -> str:
    """Return the anchor GitHub generates for a heading."""
    text = strip_inline_markup(text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def headings(path: Path) -> set[str]:
    """Return all heading anchors of one Markdown file, including duplicates."""
    seen: dict[str, int] = {}
    anchors: set[str] = set()
    for _, line in code_lines(path.read_text(encoding="utf-8")):
        match = HEADING.match(line)
        if match is None:
            continue
        base = github_slug(match.group(2))
        count = seen.get(base, 0)
        anchors.add(base if count == 0 else f"{base}-{count}")
        seen[base] = count + 1
    return anchors


def link_targets(line: str):
    """Yield raw link targets on one line, ignoring inline code."""
    clean = INLINE_CODE.sub("", line)
    for match in TARGET.finditer(clean):
        start = match.end()
        end = clean.find(")", start)
        if end == -1:
            continue
        raw = clean[start:end].strip()
        if not raw:
            continue
        if raw.startswith("<"):
            close = raw.find(">")
            if close != -1:
                raw = raw[1:close]
        else:
            raw = raw.split()[0]
        yield raw


def check_file(path: Path, anchors_cache: dict[Path, set[str]], errors: list[str]) -> int:
    """Return the number of local links checked in one file."""
    checked = 0
    text = path.read_text(encoding="utf-8")
    for number, line in code_lines(text):
        for target in link_targets(line):
            if target.startswith("//") or SCHEME.match(target):
                continue

            if target.startswith("#"):
                target_path, anchor = path, target[1:]
            else:
                raw_path, _, anchor = target.partition("#")
                raw_path = raw_path.split("?", 1)[0]
                if not raw_path:
                    target_path = path
                else:
                    target_path = (path.parent / unquote(raw_path)).resolve()
                    if raw_path.startswith("/"):
                        target_path = (ROOT / raw_path.lstrip("/")).resolve()

            checked += 1
            if not target_path.exists():
                errors.append(f"{path.relative_to(ROOT)}:{number}: missing target {target!r}")
                continue

            if target_path.is_file() and target_path.suffix.lower() == ".md" and anchor:
                if target_path not in anchors_cache:
                    anchors_cache[target_path] = headings(target_path)
                decoded = unquote(anchor)
                if decoded not in anchors_cache[target_path]:
                    errors.append(
                        f"{path.relative_to(ROOT)}:{number}: missing anchor #{decoded} in "
                        f"{target_path.relative_to(ROOT)}"
                    )
    return checked


class HtmlRefs(HTMLParser):
    """Collect ids and local references from one HTML page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[tuple[str, int]] = []
        self.refs: list[tuple[str, str, int]] = []

    def handle_starttag(self, tag, attrs) -> None:
        line = self.getpos()[0]
        values = dict(attrs)
        if values.get("id") is not None:
            self.ids.append((values["id"], line))
        for attribute in ("href", "src"):
            value = values.get(attribute)
            if value:
                self.refs.append((attribute, value, line))


def check_html(path: Path, anchors_cache: dict[Path, set[str]], errors: list[str]) -> int:
    """Return the number of local references checked in one HTML file."""
    parser = HtmlRefs()
    parser.feed(path.read_text(encoding="utf-8"))

    ids: set[str] = set()
    for value, line in parser.ids:
        if value in ids:
            errors.append(f"{path.relative_to(ROOT)}:{line}: duplicate id {value!r}")
        ids.add(value)

    checked = 0
    for attribute, value, line in parser.refs:
        if value.startswith("//") or SCHEME.match(value):
            continue

        if value.startswith("#"):
            checked += 1
            anchor = unquote(value[1:])
            if anchor and anchor not in ids:
                errors.append(f"{path.relative_to(ROOT)}:{line}: missing anchor {value!r}")
            continue

        raw_path, _, anchor = value.partition("#")
        raw_path = raw_path.split("?", 1)[0]
        if not raw_path:
            continue

        target_path = (path.parent / unquote(raw_path)).resolve()
        if raw_path.startswith("/"):
            target_path = (ROOT / raw_path.lstrip("/")).resolve()
        checked += 1
        if not target_path.exists():
            errors.append(f"{path.relative_to(ROOT)}:{line}: missing target {value!r}")
            continue

        if anchor and target_path.is_file() and target_path.suffix.lower() == ".md":
            if target_path not in anchors_cache:
                anchors_cache[target_path] = headings(target_path)
            if unquote(anchor) not in anchors_cache[target_path]:
                errors.append(
                    f"{path.relative_to(ROOT)}:{line}: missing anchor #{unquote(anchor)} in "
                    f"{target_path.relative_to(ROOT)}"
                )
    return checked


def self_test() -> int:
    """Check the slug and link parsing rules against known examples."""
    slug_cases = {
        "🧭 Що це": "-що-це",
        "1. Пам'ять і вказівники": "1-память-і-вказівники",
        "Проєкт 06. Драйвер датчика за документацією": "проєкт-06-драйвер-датчика-за-документацією",
        "Розділ 1": "розділ-1",
        "ADC": "adc",
        '`extern "C"`': "extern-c",
    }
    failed = 0
    for heading, expected in slug_cases.items():
        actual = github_slug(heading)
        if actual != expected:
            failed += 1
            print(f"FAIL slug {heading!r}: {actual!r}, expected {expected!r}")

    link_cases = [
        ("[x](a.md) and `[bad](nope)`", ["a.md"]),
        ("![img](x.png)", ["x.png"]),
        ('[x](a.md "title")', ["a.md"]),
        ("[![badge](https://img.example/badge.svg)](a.md)", ["https://img.example/badge.svg", "a.md"]),
        ("[x](<a b.md>)", ["a b.md"]),
    ]
    for line, expected in link_cases:
        actual = list(link_targets(line))
        if actual != expected:
            failed += 1
            print(f"FAIL links {line!r}: {actual!r}, expected {expected!r}")

    if failed:
        return 1
    print(f"check_links self-test: all {len(slug_cases) + len(link_cases)} cases pass")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--self-test"]:
        return self_test()

    errors: list[str] = []
    anchors_cache: dict[Path, set[str]] = {}
    markdown_files = sorted(path for path in ROOT.rglob("*.md") if IGNORED.isdisjoint(path.parts))
    html_files = sorted(path for path in ROOT.rglob("*.html") if IGNORED.isdisjoint(path.parts))
    total = sum(check_file(path, anchors_cache, errors) for path in markdown_files)
    total += sum(check_html(path, anchors_cache, errors) for path in html_files)

    for error in errors:
        print(error)
    print(
        f"links: checked {total} local reference(s) in {len(markdown_files)} Markdown file(s) "
        f"and {len(html_files)} HTML file(s), {len(errors)} error(s)"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
