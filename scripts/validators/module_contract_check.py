#!/usr/bin/env python3
"""module_contract_check.py — validate module contracts (reads_sot / writes_sot declarations).

Usage:
    python3 scripts/validators/module_contract_check.py                  # all modules
    python3 scripts/validators/module_contract_check.py phase-b-design   # one module

Checks:
    - Every skill/modules/*/README.md has a YAML frontmatter block
    - Required keys: module_id, prerequisite_status, reads_sot, writes_sot, on_complete
    - reads_sot and writes_sot reference valid SOT sections (per schema.yml)
    - No two modules declare the same writes_sot section (conflict detection)
    - on_complete value exists in schema.yml meta.status enum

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


def load_sot_sections(schema_path: Path) -> set[str]:
    if not schema_path.exists():
        print(f"WARNING: schema not found at {schema_path}", file=sys.stderr)
        return set()
    with open(schema_path, encoding="utf-8") as f:
        schema = yaml.safe_load(f)
    return set(schema.get("properties", {}).keys())


def load_status_enum(schema_path: Path) -> set[str]:
    if not schema_path.exists():
        return set()
    with open(schema_path, encoding="utf-8") as f:
        schema = yaml.safe_load(f)
    meta = schema.get("properties", {}).get("meta", {})
    status_prop = meta.get("properties", {}).get("status", {})
    return set(status_prop.get("enum", []))


def parse_frontmatter(readme_path: Path) -> dict | None:
    text = readme_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    end = text.find("---", 3)
    if end == -1:
        return None
    return yaml.safe_load(text[3:end])


def validate_contract(fm: dict, sot_sections: set[str], status_enum: set[str], readme_path: Path) -> list[str]:
    errors: list[str] = []
    module_label = readme_path.parent.name

    missing = REQUIRED_KEYS - set(fm.keys())
    if missing:
        errors.append(f"{module_label}: missing required keys: {sorted(missing)}")
        return errors

    for key in ("reads_sot", "writes_sot"):
        declared = fm.get(key, [])
        if not isinstance(declared, list):
            errors.append(f"{module_label}: {key} must be a list, got {type(declared).__name__}")
            continue
        for section in declared:
            if section not in sot_sections:
                errors.append(f"{module_label}: {key} references unknown SOT section '{section}'")

    on_complete = fm.get("on_complete", "")
    if status_enum and on_complete not in status_enum:
        errors.append(f"{module_label}: on_complete '{on_complete}' not in schema.yml meta.status enum")

    return errors


def check_write_conflicts(all_frontmatters: dict[str, dict]) -> list[str]:
    section_writers: dict[str, list[str]] = {}
    for module_name, fm in all_frontmatters.items():
        for section in fm.get("writes_sot", []):
            section_writers.setdefault(section, []).append(module_name)

    errors: list[str] = []
    for section, writers in section_writers.items():
        if len(writers) > 1:
            errors.append(f"writes_sot conflict: section '{section}' claimed by {writers}")
    return errors


def run(modules_dir: Path, schema_path: Path, filter_module: str | None = None) -> list[str]:
    sot_sections = load_sot_sections(schema_path)
    status_enum = load_status_enum(schema_path)

    if not modules_dir.exists():
        return []

    readmes = sorted(modules_dir.glob("*/README.md"))
    if filter_module:
        readmes = [r for r in readmes if r.parent.name == filter_module]

    if not readmes:
        return []

    all_errors: list[str] = []
    all_frontmatters: dict[str, dict] = {}

    for readme in readmes:
        fm = parse_frontmatter(readme)
        if fm is None:
            all_errors.append(f"{readme.parent.name}: no YAML frontmatter found")
            continue
        all_errors.extend(validate_contract(fm, sot_sections, status_enum, readme))
        all_frontmatters[readme.parent.name] = fm

    if not filter_module:
        all_errors.extend(check_write_conflicts(all_frontmatters))

    return all_errors


def main() -> None:
    filter_module = sys.argv[1] if len(sys.argv) > 1 else None

    if not MODULES_DIR.exists():
        print(f"No modules directory at {MODULES_DIR} — 0 modules checked, OK")
        sys.exit(0)

    readmes = sorted(MODULES_DIR.glob("*/README.md"))
    if filter_module:
        readmes = [r for r in readmes if r.parent.name == filter_module]

    errors = run(MODULES_DIR, SCHEMA_PATH, filter_module)

    if errors:
        print(f"CONTRACT VIOLATIONS ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    if not readmes:
        print("0 modules found — OK")
    else:
        print(f"{len(readmes)} module(s) checked — all contracts valid")
    sys.exit(0)


if __name__ == "__main__":
    main()
