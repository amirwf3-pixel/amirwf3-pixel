#!/usr/bin/env python3
"""Validate the bilingual GitHub profile README and its local SVG assets."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
README_FILES = ("README.md", "README.fa.md")
LOCAL_LINK = re.compile(r'\]\((?!https?://|mailto:|#)([^)]+)\)|(?:src|href)="([^"]+)"')


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def main() -> int:
    for name in README_FILES:
        path = ROOT / name
        if not path.is_file():
            fail(f"missing {name}")
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            fail(f"{name} is empty")
        for match in LOCAL_LINK.finditer(content):
            target = match.group(1) or match.group(2)
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            target_path = (ROOT / target.split("#", 1)[0]).resolve()
            if not target_path.is_relative_to(ROOT) or not target_path.is_file():
                fail(f"{name} references missing or unsafe local path: {target}")

    english = (ROOT / "README.md").read_text(encoding="utf-8")
    persian = (ROOT / "README.fa.md").read_text(encoding="utf-8")
    if "README.fa.md" not in english or "README.md" not in persian:
        fail("bilingual navigation links are incomplete")

    for name in ("assets/header.svg", "assets/header-fa.svg"):
        try:
            root = ET.parse(ROOT / name).getroot()
        except (ET.ParseError, OSError) as exc:
            fail(f"{name} is not valid SVG/XML: {exc}")
        if root.tag != "{http://www.w3.org/2000/svg}svg":
            fail(f"{name} does not have an SVG root element")

    print("PASS: bilingual profile files, local links, and SVG assets are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
