#!/usr/bin/env python3
"""md_lint.py — Markdown structural lint.

Usage:
    python3 scripts/validators/md_lint.py <dir_or_file>

Checks:
    - UTF-8 encoding
    - No broken internal links (relative paths exist)
    - No empty .md files
    - Module README.md files have valid YAML frontmatter block with module_id/reads_sot/writes_sot

Exit codes:
    0 — all pass
    1 — violations found
    3 — path not found

This is a STUB.
"""
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("usage: md_lint.py <dir_or_file>", file=sys.stderr)
        sys.exit(3)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"ERROR: {target} not found", file=sys.stderr)
        sys.exit(3)

    # TODO: implement in Phase 0 Step 1
    print(f"[STUB] md_lint.py — implementation pending (Phase 0 Step 1)")
    print(f"       target: {target}")
    sys.exit(0)


if __name__ == "__main__":
    main()
