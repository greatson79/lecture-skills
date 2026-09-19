#!/usr/bin/env python3
"""md_lint.py — Markdown structural lint.

Usage:
    python3 scripts/validators/md_lint.py <dir_or_file>

Checks:
    - UTF-8 encoding
    - No empty .md files
    - YAML frontmatter (if present) parses successfully
    - Internal relative links point to existing files
    - Module README.md files have required frontmatter keys

Exit codes:
    0 — all pass
    1 — violations found
    3 — path not found
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml


MODULE_README_REQUIRED_KEYS = {"module_id", "reads_sot", "writes_sot"}


def find_md_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix == ".md" else []
    return sorted(target.rglob("*.md"))


def check_utf8(path: Path) -> str | None:
    try:
        path.read_bytes().decode("utf-8")
        return None
    except UnicodeDecodeError:
        return f"{path}: not valid UTF-8"


def check_empty(path: Path) -> str | None:
    content = path.read_text(encoding="utf-8")
    if content.strip() == "":
        return f"{path}: empty file"
    return None


def check_frontmatter(path: Path) -> str | None:
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return None
    end = content.find("---", 3)
    if end == -1:
        return f"{path}: unclosed frontmatter block"
    try:
        yaml.safe_load(content[3:end])
    except yaml.YAMLError as exc:
        return f"{path}: invalid YAML frontmatter — {exc}"
    return None


def check_internal_links(path: Path) -> list[str]:
    content = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for match in re.finditer(r'\[([^\]]*)\]\(([^)]+)\)', content):
        link = match.group(2)
        if link.startswith(("http://", "https://", "#", "mailto:")):
            continue
        link_path = link.split("#")[0].split("?")[0]
        if not link_path:
            continue
        resolved = (path.parent / link_path).resolve()
        if not resolved.exists():
            errors.append(f"{path}: broken link [{match.group(1)}]({link})")
    return errors


def check_module_readme(path: Path) -> list[str]:
    parts = path.parts
    if "modules" not in parts or path.name != "README.md":
        return []
    try:
        idx = parts.index("modules")
    except ValueError:
        return []
    if len(parts) < idx + 3:
        return []

    content = path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return [f"{path}: module README missing YAML frontmatter"]

    end = content.find("---", 3)
    if end == -1:
        return [f"{path}: module README unclosed frontmatter"]

    try:
        fm = yaml.safe_load(content[3:end])
    except yaml.YAMLError:
        return [f"{path}: module README invalid frontmatter YAML"]

    if not isinstance(fm, dict):
        return [f"{path}: module README frontmatter is not a mapping"]

    missing = MODULE_README_REQUIRED_KEYS - set(fm.keys())
    if missing:
        return [f"{path}: module README missing keys: {missing}"]
    return []


def lint(target: Path) -> list[str]:
    files = find_md_files(target)
    errors: list[str] = []
    for f in files:
        err = check_utf8(f)
        if err:
            errors.append(err)
            continue
        err = check_empty(f)
        if err:
            errors.append(err)
            continue
        err = check_frontmatter(f)
        if err:
            errors.append(err)
        errors.extend(check_internal_links(f))
        errors.extend(check_module_readme(f))
    return errors


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: md_lint.py <dir_or_file>", file=sys.stderr)
        sys.exit(3)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"ERROR: {target} not found", file=sys.stderr)
        sys.exit(3)

    errors = lint(target)
    if errors:
        print(f"MARKDOWN LINT VIOLATIONS ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    files = find_md_files(target)
    print(f"{len(files)} markdown file(s) checked — all pass")
    sys.exit(0)


if __name__ == "__main__":
    main()
