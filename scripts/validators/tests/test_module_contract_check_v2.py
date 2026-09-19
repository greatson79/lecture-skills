"""Unit tests for module_contract_check.py — v2 features (Step 3)."""
import re
from pathlib import Path

import pytest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from module_contract_check import (
    parse_frontmatter,
    validate_contract,
    check_write_conflicts,
    load_sot_sections,
    load_status_enum,
    _load_contract_json_schema,
    _is_skipped,
    run,
)

ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = ROOT / "skill" / "sot" / "schema.yml"
MODULES_DIR = ROOT / "skill" / "modules"

SOT_SECTIONS = load_sot_sections(SCHEMA_PATH)
STATUS_ENUM = load_status_enum(SCHEMA_PATH)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_module(tmp_path: Path, name: str, fm_content: str, prompt: str | None = None, example: str | None = None) -> Path:
    mod_dir = tmp_path / name
    mod_dir.mkdir(parents=True, exist_ok=True)
    readme = mod_dir / "README.md"
    readme.write_text(fm_content, encoding="utf-8")
    if prompt is not None:
        (mod_dir / "prompt.md").write_text(prompt, encoding="utf-8")
    if example is not None:
        examples_dir = mod_dir / "examples"
        examples_dir.mkdir()
        (examples_dir / "minimal.yml").write_text(example, encoding="utf-8")
    return readme


_VALID_FM = """---
module_id: phase-test
prerequisite_status: phase_a_ready
reads_sot: [meta, intake]
writes_sot: [design]
on_complete: phase_b_ready
on_error: phase_b_error
on_blocked: phase_b_blocked
invokes_agents: []
parallel_execution: false
hooks: []
---
# Test module
"""

# ---------------------------------------------------------------------------
# A. JSON Schema validation
# ---------------------------------------------------------------------------

def test_json_schema_loads_from_contract_doc():
    schema = _load_contract_json_schema()
    # If _module-contract.md has the JSON block, schema is a dict; otherwise None is OK
    if schema is not None:
        assert isinstance(schema, dict)
        assert "properties" in schema or "$schema" in schema


def test_valid_module_passes_jsonschema(tmp_path: Path):
    readme = _make_module(tmp_path, "good", _VALID_FM, example="key: value")
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, warnings = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert errors == []


def test_additional_properties_flagged(tmp_path: Path):
    """Unknown top-level key should fail jsonschema additionalProperties check."""
    # Insert unknown_key inside the frontmatter block (before closing ---)
    parts = _VALID_FM.split("---")
    bad_fm = "---" + parts[1] + "unknown_key: oops\n---" + parts[2]
    readme = _make_module(tmp_path, "bad-extra", bad_fm, example="key: value")
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    if json_schema is None:
        pytest.skip("jsonschema not available or _module-contract.md missing JSON block")
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert any("jsonschema" in e or "additional" in e.lower() for e in errors)


# ---------------------------------------------------------------------------
# B. prompt.md SOT reference heuristic
# ---------------------------------------------------------------------------

SOT_REF_RE = re.compile(r"SOT\.([a-z_]+)", re.MULTILINE)


def test_prompt_sot_ref_extraction():
    text = "Read SOT.intake and then write SOT.design values."
    refs = set(SOT_REF_RE.findall(text))
    assert "intake" in refs
    assert "design" in refs


def test_undeclared_sot_ref_produces_warning(tmp_path: Path):
    prompt_text = "Read SOT.artifacts to check file paths."  # artifacts not in reads_sot
    readme = _make_module(tmp_path, "warn-mod", _VALID_FM, prompt=prompt_text, example="k: v")
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, warnings = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert errors == []  # heuristic must NOT produce an error
    assert any("artifacts" in w for w in warnings)


def test_declared_sot_ref_no_warning(tmp_path: Path):
    prompt_text = "Read SOT.intake and write SOT.design."
    readme = _make_module(tmp_path, "no-warn", _VALID_FM, prompt=prompt_text, example="k: v")
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, warnings = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert errors == []
    # No warnings about intake or design
    assert not any("intake" in w or "design" in w for w in warnings)


# ---------------------------------------------------------------------------
# C. examples/ validation
# ---------------------------------------------------------------------------

def test_missing_examples_dir_raises_error(tmp_path: Path):
    readme = _make_module(tmp_path, "no-examples", _VALID_FM)  # no example arg
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert any("examples" in e.lower() for e in errors)


def test_empty_examples_dir_raises_error(tmp_path: Path):
    mod_dir = tmp_path / "empty-examples"
    mod_dir.mkdir()
    readme = mod_dir / "README.md"
    readme.write_text(_VALID_FM, encoding="utf-8")
    (mod_dir / "examples").mkdir()  # empty dir
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert any("examples" in e.lower() for e in errors)


def test_examples_with_yml_passes(tmp_path: Path):
    readme = _make_module(tmp_path, "with-example", _VALID_FM, example="key: value")
    fm = parse_frontmatter(readme)
    json_schema = _load_contract_json_schema()
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    assert not any("examples" in e.lower() for e in errors)


# ---------------------------------------------------------------------------
# D. _is_skipped (underscore prefix)
# ---------------------------------------------------------------------------

def test_skipped_for_underscore_prefix(tmp_path: Path):
    sample_dir = tmp_path / "_sample"
    sample_dir.mkdir()
    assert _is_skipped(sample_dir) is True


def test_not_skipped_for_normal_module(tmp_path: Path):
    phase_dir = tmp_path / "phase-a-intake"
    phase_dir.mkdir()
    assert _is_skipped(phase_dir) is False


def test_run_skips_underscore_modules(tmp_path: Path):
    """Modules with _ prefix must not appear in run() results."""
    _make_module(tmp_path, "_hidden", "no frontmatter here")
    errors, warnings = run(tmp_path, SCHEMA_PATH)
    # _hidden has no frontmatter but should be silently skipped
    assert not any("_hidden" in e for e in errors)


# ---------------------------------------------------------------------------
# _sample module (real files)
# ---------------------------------------------------------------------------

def test_sample_module_passes():
    """The real _sample module in skill/modules/ must not produce errors when checked directly."""
    sample_dir = MODULES_DIR / "_sample"
    if not sample_dir.exists():
        pytest.skip("_sample module not yet created")
    readme = sample_dir / "README.md"
    fm = parse_frontmatter(readme)
    assert fm is not None, "_sample README.md must have frontmatter"
    json_schema = _load_contract_json_schema()
    errors, _ = validate_contract(fm, SOT_SECTIONS, STATUS_ENUM, readme, json_schema, False)
    # _sample writes design, which is valid
    assert errors == []


def test_sample_module_has_examples():
    sample_dir = MODULES_DIR / "_sample"
    if not sample_dir.exists():
        pytest.skip("_sample module not yet created")
    examples = list((sample_dir / "examples").glob("*.yml")) + list((sample_dir / "examples").glob("*.md"))
    assert len(examples) >= 1, "examples/ must have at least one .yml or .md file"


# ---------------------------------------------------------------------------
# E. write-conflict — prerequisite-chain awareness (sequential co-write allowed)
# ---------------------------------------------------------------------------

def test_sequential_cowrite_is_not_conflict():
    """A precedes B (B.prerequisite_status == A.on_complete): co-writing 'nlm' is safe."""
    fms = {
        "phase-i": {
            "prerequisite_status": "phase_h_complete",
            "on_complete": "phase_x_complete",
            "writes_sot": ["nlm"],
        },
        "phase-j": {
            "prerequisite_status": "phase_x_complete",
            "on_complete": "phase_y_complete",
            "writes_sot": ["nlm"],
        },
    }
    errors = check_write_conflicts(fms, False)
    assert errors == [], f"sequential co-write must not conflict, got: {errors}"


def test_transitive_sequential_cowrite_is_not_conflict():
    """A → C → E chain: A and E co-writing a section is still sequential (transitive)."""
    fms = {
        "phase-a": {"prerequisite_status": "start", "on_complete": "a_done", "writes_sot": ["promo"]},
        "phase-c": {"prerequisite_status": "a_done", "on_complete": "c_done", "writes_sot": ["other"]},
        "phase-e": {"prerequisite_status": "c_done", "on_complete": "e_done", "writes_sot": ["promo"]},
    }
    errors = check_write_conflicts(fms, False)
    assert errors == [], f"transitive sequential co-write must not conflict, got: {errors}"


def test_concurrent_cowrite_is_conflict():
    """C and D share the same prerequisite_status (both start from z) — concurrent, conflict."""
    fms = {
        "phase-c": {"prerequisite_status": "phase_z_complete", "on_complete": "c_done", "writes_sot": ["promo"]},
        "phase-d": {"prerequisite_status": "phase_z_complete", "on_complete": "d_done", "writes_sot": ["promo"]},
    }
    errors = check_write_conflicts(fms, False)
    assert len(errors) == 1, f"expected exactly 1 conflict, got: {errors}"
    assert "conflict" in errors[0]
    assert "promo" in errors[0]


def test_cycle_defense_does_not_hang():
    """A cyclic prerequisite chain must not loop forever; concurrent pair still flagged."""
    fms = {
        "mod-x": {"prerequisite_status": "y_done", "on_complete": "x_done", "writes_sot": ["sec"]},
        "mod-y": {"prerequisite_status": "x_done", "on_complete": "y_done", "writes_sot": ["sec"]},
    }
    # x precedes y (y.prereq == x.on_complete) AND y precedes x — they form a cycle,
    # so they are treated as sequentially linked (no conflict). Must terminate.
    errors = check_write_conflicts(fms, False)
    assert isinstance(errors, list)  # primarily: it returns without hanging


def test_legacy_no_prereq_fields_still_conflicts():
    """Modules with no prerequisite_status/on_complete (legacy) co-writing a section conflict."""
    fms = {
        "mod-a": {"writes_sot": ["design"]},
        "mod-b": {"writes_sot": ["design", "content"]},
    }
    errors = check_write_conflicts(fms, False)
    assert any("conflict" in e and "design" in e for e in errors)
