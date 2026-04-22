#!/usr/bin/env python3
"""module_contract_check.py — validate module contracts (reads_sot / writes_sot declarations).

Usage:
    python3 scripts/validators/module_contract_check.py                  # all modules
    python3 scripts/validators/module_contract_check.py phase-b-design   # one module

Checks:
    - Every skill/modules/*/README.md has a YAML frontmatter block
    - Required keys: module_id, prerequisite_status, reads_sot, writes_sot, on_complete
    - reads_sot and writes_sot reference valid SOT sections (per schema.yml)

Exit codes:
    0 — all contracts valid
    1 — contract violation
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "skill" / "sot" / "schema.yml"
MODULES_DIR = ROOT / "skill" / "modules"

REQUIRED_KEYS = {"module_id", "prerequisite_status", "reads_sot", "writes_sot", "on_complete"}


def load_sot_sections() -> set[str]:
    if not SCHEMA_PATH.exists():
        print(f"WARNING: schema not found at {SCHEMA_PATH}", file=sys.stderr)
        return set()
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = yaml.safe_load(f)
    return set(schema.get("properties", {}).keys())


def parse_frontmatter(readme_path: Path) -> dict | None:
    text = readme_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    end = text.find("---", 3)
    if end == -1:
        return None
    return yaml.safe_load(text[3:end])


def validate_contract(fm: dict, sot_sections: set[str], readme_path: Path) -> list[str]:
    errors: list[str] = []
    module_label = readme_path.parent.name

    missing = REQUIRED_KEYS - set(fm.keys())
    if missing:
        errors.append(f"{module_label}: missing required keys: {missing}")
        return errors

    for key in ("reads_sot", "writes_sot"):
        declared = fm.get(key, [])
        if not isinstance(declared, list):
            errors.append(f"{module_label}: {key} must be a list, got {type(declared).__name__}")
            continue
        for section in declared:
            if section not in sot_sections:
                errors.append(f"{module_label}: {key} references unknown SOT section '{section}'")

    return errors


def main() -> None:
    filter_module = sys.argv[1] if len(sys.argv) > 1 else None

    sot_sections = load_sot_sections()

    if not MODULES_DIR.exists():
        print(f"No modules directory at {MODULES_DIR} — 0 modules checked, OK")
        sys.exit(0)

    readmes = sorted(MODULES_DIR.glob("*/README.md"))

    if filter_module:
        readmes = [r for r in readmes if r.parent.name == filter_module]

    if not readmes:
        print("0 modules found — OK")
        sys.exit(0)

    all_errors: list[str] = []

    for readme in readmes:
        fm = parse_frontmatter(readme)
        if fm is None:
            all_errors.append(f"{readme.parent.name}: no YAML frontmatter found")
            continue
        all_errors.extend(validate_contract(fm, sot_sections, readme))

    if all_errors:
        print(f"CONTRACT VIOLATIONS ({len(all_errors)}):", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    print(f"{len(readmes)} module(s) checked — all contracts valid")
    sys.exit(0)


if __name__ == "__main__":
    main()
