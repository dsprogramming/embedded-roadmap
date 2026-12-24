#!/usr/bin/env python3
"""Build the GitHub Pages site from the Markdown chapters.

The page comes from ci/build_guide.py, so the site always shows the current
chapters. The guide is made to be opened from the repository and links to files
outside docs/ that the site does not have. The build keeps in-page anchors and
diagrams local, and points every other local link to the file on GitHub. It
also adds what only the site needs: large diagrams, a link to the repository
and preview tags for messengers.

The build fails if a link points to a file that does not exist.

Usage:
  ci/build_site.py            build into _site/
  ci/build_site.py --self-test

Install the libraries first: pip install -r ci/requirements.txt
"""

from __future__ import annotations

import re
import shutil
import struct
import sys
from pathlib import Path
from urllib.parse import unquote

from build_guide import OUTPUT as GUIDE
from build_guide import build_guide
from check_links import SCHEME

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "docs" / "images"
ASSETS = [ROOT / "site" / name for name in ("site.css", "site.js", "preview.png")]
OUTPUT = ROOT / "_site"

REPOSITORY_URL = "https://github.com/dsprogramming/embedded-roadmap"
SITE_URL = "https://dsprogramming.github.io/embedded-roadmap/"
TITLE = "Embedded Roadmap — C/C++ embedded для iOS-розробника"
DESCRIPTION = "Пам'ять, залізо, інтерфейси, електроніка й пошук несправностей: 10 розділів, 29 схем, 22 приклади."

TAG = re.compile(r"<[a-zA-Z][^>]*>")
REFERENCE = re.compile(r'\b(href|src)="([^"]*)"')
DIAGRAM = re.compile(r'<img src="(images/[^"]+)"([^>]*?)\s*/?>')

HEAD = f"""<link rel="canonical" href="{SITE_URL}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🧭</text></svg>">
<meta property="og:type" content="website">
<meta property="og:locale" content="uk_UA">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:image" content="{SITE_URL}preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="site.css">
"""
REPOSITORY_LINK = f'<a class="repo-link" href="{REPOSITORY_URL}">Репозиторій на GitHub</a>'
SCRIPT = '<script src="site.js"></script>'


def site_reference(value: str, errors: list[str]) -> str:
    """Return the address a reference from the guide has on the site."""
    if not value or value.startswith(("#", "//")) or SCHEME.match(value):
        return value

    raw_path, hash_mark, anchor = value.partition("#")
    target = (GUIDE.parent / unquote(raw_path)).resolve()
    if not target.exists() or not target.is_relative_to(ROOT):
        errors.append(f"missing target {value!r}")
        return value
    if target.is_file() and target.parent == IMAGES:
        return value

    kind = "tree" if target.is_dir() else "blob"
    return f"{REPOSITORY_URL}/{kind}/main/{target.relative_to(ROOT).as_posix()}{hash_mark}{anchor}"


def rewrite_references(page: str, errors: list[str]) -> str:
    """Rewrite href and src inside tags, leaving code samples in the text alone."""

    def rewrite_tag(tag: re.Match[str]) -> str:
        return REFERENCE.sub(
            lambda match: f'{match.group(1)}="{site_reference(match.group(2), errors)}"', tag.group(0)
        )

    return TAG.sub(rewrite_tag, page)


def png_size(path: Path) -> tuple[int, int]:
    """Return the width and height from the header of a PNG file."""
    width, height = struct.unpack(">II", path.read_bytes()[16:24])
    return width, height


def enlarge_diagrams(page: str) -> str:
    """Wrap every diagram in a link that opens it full size.

    Diagrams load lazily, so each one states its size. Otherwise the page would
    shift while loading and a link to a chapter would land in the wrong place.
    """

    def wrap(match: re.Match[str]) -> str:
        source, attributes = match.groups()
        width, height = png_size(GUIDE.parent / source)
        return (
            f'<a class="diagram" href="{source}">'
            f'<img src="{source}"{attributes} width="{width}" height="{height}" loading="lazy"></a>'
        )

    return DIAGRAM.sub(wrap, page)


def insert(page: str, marker: str, addition: str, *, after: bool, errors: list[str]) -> str:
    """Insert text next to a marker that must occur exactly once."""
    if page.count(marker) != 1:
        errors.append(f"expected one {marker!r} in the guide, found {page.count(marker)}")
        return page
    return page.replace(marker, marker + addition if after else addition + marker)


def build_page(page: str, errors: list[str]) -> str:
    """Return the site version of the guide."""
    page = rewrite_references(page, errors)
    if errors:
        return page
    page = enlarge_diagrams(page)
    page = insert(page, "</head>", HEAD, after=False, errors=errors)
    page = insert(page, "<nav>", REPOSITORY_LINK, after=True, errors=errors)
    return insert(page, "</body>", SCRIPT, after=False, errors=errors)


def self_test() -> int:
    """Check the rewriting rules against known examples."""
    image = "images/01-memory-map.png"
    cases = [
        ('<a href="#glossary">', '<a href="#glossary">'),
        ('<a href="https://wokwi.com">', '<a href="https://wokwi.com">'),
        ('<a href="../LICENSE">', f'<a href="{REPOSITORY_URL}/blob/main/LICENSE">'),
        ('<a href="../code/">', f'<a href="{REPOSITORY_URL}/tree/main/code">'),
        ('<a href="ROADMAP.md#x">', f'<a href="{REPOSITORY_URL}/blob/main/docs/ROADMAP.md#x">'),
        ('<code>href="nope"</code>', '<code>href="nope"</code>'),
        (
            f'<img src="{image}" alt="A" />',
            f'<a class="diagram" href="{image}"><img src="{image}" alt="A" width="1440" height="688" loading="lazy"></a>',
        ),
    ]
    failed = 0
    for source, expected in cases:
        errors: list[str] = []
        actual = enlarge_diagrams(rewrite_references(source, errors))
        if actual != expected or errors:
            failed += 1
            print(f"FAIL {source!r}: {actual!r}, expected {expected!r}, errors {errors}")

    errors = []
    rewrite_references('<a href="../nope.md">', errors)
    if not errors:
        failed += 1
        print("FAIL a missing target is not reported")

    if failed:
        return 1
    print(f"build_site self-test: all {len(cases) + 1} cases pass")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--self-test"]:
        return self_test()

    errors: list[str] = []
    page = build_page(build_guide(), errors)
    if errors:
        for error in errors:
            print(f"site: {error}")
        return 1

    shutil.rmtree(OUTPUT, ignore_errors=True)
    shutil.copytree(IMAGES, OUTPUT / "images")
    for asset in ASSETS:
        shutil.copy(asset, OUTPUT)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    print(f"site: built {OUTPUT.relative_to(ROOT)}/ with {page.count('class="diagram"')} diagram(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
