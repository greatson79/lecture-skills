"""Unit tests for module_contract_check.py."""
from pathlib import Path

import yaml

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from module_contract_check import (
    parse_frontmatter,
    validate_contract,
    check_write_conflicts,
    load_sot_sections,
    load_status_enum,
    run,
)

ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = ROOT / "skill" / "sot" / "schema.yml"

SOT_SECTIONS = load_sot_sections(SCHEMA_PATH)
STATUS_ENUM = load_status_enum(SCHEMA_PATH)


from module_contract_check import _load_contract_json_schema


def _make_module(tmp_path: Path, name: str, fm_content: str, example: str | None = "key: value") -> Path:
    mod_dir = tmp_path / name
    mod_dir.mkdir(parents=True, exist_ok=True)
    readme = mod_dir / "README.md"
    readme.write_text(fm_content, encoding="utf-8")
    if example is not None:
        ex_dir = mod_dir / "examples"
        ex_dir.mkdir()
        (ex_dir / "minimal.yml").write_text(example, encoding="utf-8")
    return readme


_JSON_SCHEMA = _load_contract_json_schema()


def _vc(fm, readme):
    """Shorthand: call validate_contract with defaults, return errors only."""
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, _JSON_SCHEMA, False)
    return errors


def test_valid_contract(tmp_path: Path):
    readme = _make_module(tmp_path, "phase-a", """---
module_id: phase-a
prerequisite_status: phase_a_ready
reads_sot: [meta, intake]
writes_sot: [design]
on_complete: phase_b_ready
---
# Phase A
""")
    fm = parse_frontmatter(readme)
    errors = _vc(fm, readme)
    assert errors == []


def test_missing_keys(tmp_path: Path):
    readme = _make_module(tmp_path, "bad", """---
module_id: bad
---
# Bad
""")
    fm = parse_frontmatter(readme)
    errors = _vc(fm, readme)
    assert any("missing required keys" in e or "required property" in e for e in errors)


def test_invalid_sot_section(tmp_path: Path):
    readme = _make_module(tmp_path, "inv", """---
module_id: inv
prerequisite_status: phase_a_ready
reads_sot: [nonexistent_section]
writes_sot: [meta]
on_complete: phase_a_complete
---
# Inv
""")
    fm = parse_frontmatter(readme)
    errors = _vc(fm, readme)
    assert any("unknown SOT section" in e for e in errors)


def test_invalid_on_complete(tmp_path: Path):
    readme = _make_module(tmp_path, "badstatus", """---
module_id: badstatus
prerequisite_status: phase_a_ready
reads_sot: [meta]
writes_sot: [design]
on_complete: totally_fake_status
---
# Bad Status
""")
    fm = parse_frontmatter(readme)
    errors = _vc(fm, readme)
    assert any("not in schema.yml meta.status enum" in e for e in errors)


def test_write_conflict():
    fms = {
        "mod-a": {"writes_sot": ["design"]},
        "mod-b": {"writes_sot": ["design", "content"]},
    }
    errors = check_write_conflicts(fms, False)
    assert any("conflict" in e for e in errors)
    assert any("design" in e for e in errors)


def test_no_conflict():
    fms = {
        "mod-a": {"writes_sot": ["design"]},
        "mod-b": {"writes_sot": ["content"]},
    }
    errors = check_write_conflicts(fms, False)
    assert errors == []


def test_run_no_modules(tmp_path: Path):
    errors, _ = run(tmp_path / "nonexistent", SCHEMA_PATH)
    assert errors == []
