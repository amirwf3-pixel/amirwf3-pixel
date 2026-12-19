#!/usr/bin/env python3
"""Validate the bilingual GitHub profile README and its local SVG assets."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
README_FILES = ("README.md", "README.fa.md")
SVG_FILES = ("assets/header.svg", "assets/header-fa.svg")
LOCAL_LINK = re.compile(r'\\]\\((?!https?://|mailto:|#)([^)]+)\\)|(?:src|href)="([^"]+)"')


def validate_profile(root: Path = ROOT) -> list[str]:
    """Return all profile validation errors without stopping at the first one."""
    errors: list[str] = []
    contents: dict[str, str] = {}

    for name in README_FILES:
        path = root / name
        if not path.is_file():
            errors.append(f"missing {name}")
            continue
        content = path.read_text(encoding="utf-8")
        contents[name] = content
        if not content.strip():
            errors.append(f"{name} is empty")
            continue

        for match in LOCAL_LINK.finditer(content):
            target = match.group(1) or match.group(2)
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            target_path = (root / target.split("#", 1)[0]).resolve()
            if not target_path.is_relative_to(root.resolve()) or not target_path.is_file():
                errors.append(f"{name} references missing or unsafe local path: {target}")

    english = contents.get("README.md", "")
    persian = contents.get("README.fa.md", "")
    if english and "README.fa.md" not in english:
        errors.append("English README is missing Persian navigation")
    if persian and "README.md" not in persian:
        errors.append("Persian README is missing English navigation")

    for name in SVG_FILES:
        path = root / name
        try:
            svg_root = ET.parse(path).getroot()
        except (ET.ParseError, OSError) as exc:
            errors.append(f"{name} is not valid SVG/XML: {exc}")
            continue
        if svg_root.tag != "{http://www.w3.org/2000/svg}svg":
            errors.append(f"{name} does not have an SVG root element")

    return errors


def main() -> int:
    errors = validate_profile()
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: bilingual profile files, local links, and SVG assets are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
