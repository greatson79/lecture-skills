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
    0 — all contracts valid (or no modules found)
    1 — contract violation
"""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: pyyaml required. Run: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[2]
MODULES_DIR = ROOT / "skill" / "modules"
SCHEMA_PATH = ROOT / "skill" / "sot" / "schema.yml"

REQUIRED_KEYS = ["module_id", "prerequisite_status", "reads_sot", "writes_sot", "on_complete"]


def get_sot_sections() -> set[str]:
    if not SCHEMA_PATH.exists():
        return set()
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = yaml.safe_load(f)
    return set(schema.get("properties", {}).keys())


def parse_frontmatter(path: Path) -> dict | None:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None
    return yaml.safe_load(m.group(1))


def check_module(readme: Path, sot_sections: set[str]) -> list[str]:
    errors: list[str] = []
    fm = parse_frontmatter(readme)
    if fm is None:
        errors.append(f"{readme}: missing YAML frontmatter")
        return errors

    for key in REQUIRED_KEYS:
        if key not in fm:
            errors.append(f"{readme}: missing required key '{key}'")

    for field in ("reads_sot", "writes_sot"):
        for section in fm.get(field, []) or []:
            if sot_sections and section not in sot_sections:
                errors.append(f"{readme}: {field} references unknown SOT section '{section}'")

    return errors


def main() -> None:
    target_module = sys.argv[1] if len(sys.argv) > 1 else None
    sot_sections = get_sot_sections()

    if target_module:
        readmes = list((MODULES_DIR / target_module).glob("README.md"))
    else:
        readmes = sorted(MODULES_DIR.glob("*/README.md")) if MODULES_DIR.exists() else []

    if not readmes:
        print("OK: 0 modules checked (none found)")
        sys.exit(0)

    all_errors: list[str] = []
    for readme in readmes:
        all_errors.extend(check_module(readme, sot_sections))

    if all_errors:
        print(f"FAIL: {len(all_errors)} contract violation(s):")
        for e in all_errors:
            print(f"  {e}")
        sys.exit(1)

    print(f"OK: {len(readmes)} module(s) checked, all contracts valid")
    sys.exit(0)


if __name__ == "__main__":
    main()
