#!/usr/bin/env python3
"""module_contract_check.py — validate module contracts (reads_sot / writes_sot declarations).

Usage:
    python3 scripts/validators/module_contract_check.py                  # all modules
    python3 scripts/validators/module_contract_check.py phase-b-design   # one module
    python3 scripts/validators/module_contract_check.py --fix-suggestions # show fix hints

Checks:
    - Every skill/modules/*/README.md has a YAML frontmatter block
    - Required keys: module_id, prerequisite_status, reads_sot, writes_sot, on_complete
    - reads_sot and writes_sot reference valid SOT sections (per schema.yml)
    - No two modules declare the same writes_sot section (conflict detection)
    - on_complete value exists in schema.yml meta.status enum
    - Frontmatter validated against JSON Schema embedded in _module-contract.md (if jsonschema available)
    - prompt.md SOT references cross-checked with reads_sot/writes_sot (heuristic, warning only)
    - examples/ directory exists and contains at least one .md or .yml file

Exit codes:
    0 — all contracts valid
    1 — contract violation
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Optional

import yaml


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "skill" / "sot" / "schema.yml"
MODULES_DIR = ROOT / "skill" / "modules"
MODULE_CONTRACT_DOC = ROOT / "skill" / "modules" / "_module-contract.md"

REQUIRED_KEYS = {"module_id", "prerequisite_status", "reads_sot", "writes_sot", "on_complete"}

# heuristic: SOT.section_name references in prompt.md
_SOT_REF_RE = re.compile(r"SOT\.([a-z_]+)", re.MULTILINE)


# ---------------------------------------------------------------------------
# JSON Schema validation (optional, graceful degradation if jsonschema absent)
# ---------------------------------------------------------------------------

def _load_contract_json_schema() -> Optional[dict]:
    """Extract the JSON Schema block from _module-contract.md, if present."""
    if not MODULE_CONTRACT_DOC.exists():
        return None
    text = MODULE_CONTRACT_DOC.read_text(encoding="utf-8")
    # Find ```json ... ``` block
    match = re.search(r"```json\s*\n(\{.*?\})\s*\n```", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None


def _jsonschema_validate(instance: dict, schema: dict, module_label: str) -> list[str]:
    """Validate instance against schema using jsonschema library."""
    try:
        import jsonschema  # type: ignore
        validator = jsonschema.Draft7Validator(schema)
        errors = []
        for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.path)):
            path = ".".join(str(p) for p in err.path) if err.path else "(root)"
            errors.append(f"{module_label}: [jsonschema] {path}: {err.message}")
        return errors
    except ImportError:
        return []  # graceful degradation


# ---------------------------------------------------------------------------
# SOT loading
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Frontmatter parsing
# ---------------------------------------------------------------------------

def parse_frontmatter(readme_path: Path) -> Optional[dict]:
    text = readme_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    end = text.find("---", 3)
    if end == -1:
        return None
    return yaml.safe_load(text[3:end])


def extract_sot_refs_from_prompt(prompt_path: Path) -> set[str]:
    """Return set of top-level SOT section names referenced in prompt.md."""
    if not prompt_path.exists():
        return set()
    text = prompt_path.read_text(encoding="utf-8")
    return {m.group(1) for m in _SOT_REF_RE.finditer(text)}


# ---------------------------------------------------------------------------
# Per-module validation
# ---------------------------------------------------------------------------

def validate_contract(
    fm: dict,
    sot_sections: set[str],
    status_enum: set[str],
    readme_path: Path,
    json_schema: Optional[dict],
    fix_suggestions: bool,
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    module_label = readme_path.parent.name

    # A. JSON Schema validation (if available)
    if json_schema is not None:
        schema_errors = _jsonschema_validate(fm, json_schema, module_label)
        errors.extend(schema_errors)
        if fix_suggestions:
            for se in schema_errors:
                print(f"  FIX: Check _module-contract.md for the expected schema shape for: {se}")

    # Manual required-key check (always emit canonical message for test compatibility)
    missing = REQUIRED_KEYS - set(fm.keys())
    if missing:
        msg = f"{module_label}: missing required keys: {sorted(missing)}"
        errors.append(msg)
        if fix_suggestions:
            for k in sorted(missing):
                print(f"  FIX [{module_label}]: Add '{k}:' to README.md frontmatter")
        return errors, warnings

    # reads_sot / writes_sot section validity
    for key in ("reads_sot", "writes_sot"):
        declared = fm.get(key, [])
        if not isinstance(declared, list):
            msg = f"{module_label}: {key} must be a list, got {type(declared).__name__}"
            errors.append(msg)
            if fix_suggestions:
                print(f"  FIX [{module_label}]: Change '{key}' to a YAML list (use '- item' syntax)")
            continue
        for section in declared:
            if sot_sections and section not in sot_sections:
                msg = f"{module_label}: {key} references unknown SOT section '{section}'"
                errors.append(msg)
                if fix_suggestions:
                    print(f"  FIX [{module_label}]: '{section}' is not in schema.yml top-level properties. Valid sections: {sorted(sot_sections)}")

    # on_complete enum check
    on_complete = fm.get("on_complete", "")
    if status_enum and on_complete not in status_enum:
        msg = f"{module_label}: on_complete '{on_complete}' not in schema.yml meta.status enum"
        errors.append(msg)
        if fix_suggestions:
            print(f"  FIX [{module_label}]: Set on_complete to one of: {sorted(status_enum)}")

    # B. prompt.md SOT reference heuristic (warning only)
    prompt_path = readme_path.parent / "prompt.md"
    if prompt_path.exists():
        prompt_text = prompt_path.read_text(encoding="utf-8")
        referenced = set(_SOT_REF_RE.findall(prompt_text))
        declared_sections = set(fm.get("reads_sot", [])) | set(fm.get("writes_sot", []))
        undeclared = referenced - declared_sections
        if undeclared:
            for sec in sorted(undeclared):
                warnings.append(
                    f"{module_label}: prompt.md references SOT.{sec} but '{sec}' not in reads_sot/writes_sot"
                )

    # C. examples/ directory check
    examples_dir = readme_path.parent / "examples"
    if not examples_dir.exists() or not any(
        f.suffix in (".md", ".yml", ".yaml") for f in examples_dir.iterdir() if f.is_file()
    ):
        msg = f"{module_label}: examples/ must contain at least one .md or .yml file (CRITICAL: 예시 동반 원칙)"
        errors.append(msg)
        if fix_suggestions:
            print(f"  FIX [{module_label}]: Create examples/ and add at least one example file, e.g. examples/example.md")

    return errors, warnings


def _build_precedence(all_frontmatters: dict[str, dict]):
    """Return a `precedes(a, b)` predicate aware of prerequisite_status → on_complete chains.

    Module A *precedes* module B when there is a forward chain of modules
    M0=A, M1, ..., Mk=B where each Mi.on_complete == M(i+1).prerequisite_status.
    Modules linked this way run sequentially, so co-writing the same SOT section
    is safe (sequential co-write), not a concurrent-write conflict.
    """
    # produces: status value -> [modules whose prerequisite_status == that value]
    consumers: dict[str, list[str]] = {}
    for name, fm in all_frontmatters.items():
        prereq = fm.get("prerequisite_status")
        if prereq:
            consumers.setdefault(prereq, []).append(name)

    def precedes(a: str, b: str) -> bool:
        if a == b:
            return False
        visited: set[str] = set()
        # BFS forward from a's on_complete status
        frontier: list[str] = [a]
        while frontier:
            cur = frontier.pop()
            if cur in visited:
                continue
            visited.add(cur)
            cur_status = all_frontmatters.get(cur, {}).get("on_complete")
            if not cur_status:
                continue
            for nxt in consumers.get(cur_status, []):
                if nxt == b:
                    return True
                if nxt not in visited:
                    frontier.append(nxt)
        return False

    return precedes


def check_write_conflicts(all_frontmatters: dict[str, dict], fix_suggestions: bool) -> list[str]:
    section_writers: dict[str, list[str]] = {}
    for module_name, fm in all_frontmatters.items():
        for section in fm.get("writes_sot", []):
            section_writers.setdefault(section, []).append(module_name)

    precedes = _build_precedence(all_frontmatters)

    errors: list[str] = []
    for section, writers in section_writers.items():
        if len(writers) <= 1:
            continue
        # A conflict exists only for pairs that can run concurrently — i.e. neither
        # module (transitively) precedes the other. Sequential co-writes are safe.
        conflict_pairs: list[list[str]] = []
        for i in range(len(writers)):
            for j in range(i + 1, len(writers)):
                a, b = writers[i], writers[j]
                if not (precedes(a, b) or precedes(b, a)):
                    conflict_pairs.append(sorted([a, b]))
        if conflict_pairs:
            msg = (
                f"writes_sot conflict: section '{section}' concurrently claimed by "
                f"{conflict_pairs if len(conflict_pairs) > 1 else conflict_pairs[0]}"
            )
            errors.append(msg)
            if fix_suggestions:
                print(f"  FIX: Section '{section}' is written by modules with no prerequisite chain between them. "
                      f"Make them sequential (prerequisite_status → on_complete) or split responsibilities.")
    return errors


# ---------------------------------------------------------------------------
# Main runner
# ---------------------------------------------------------------------------

def _is_skipped(module_dir: Path) -> bool:
    """Skip directories whose name starts with underscore."""
    return module_dir.name.startswith("_")


def run(
    modules_dir: Path,
    schema_path: Path,
    filter_module: Optional[str] = None,
    fix_suggestions: bool = False,
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings)."""
    sot_sections = load_sot_sections(schema_path)
    status_enum = load_status_enum(schema_path)
    json_schema = _load_contract_json_schema()

    if json_schema is None:
        print("INFO: JSON Schema not loaded from _module-contract.md — using manual validation only", file=sys.stderr)

    if not modules_dir.exists():
        return [], []

    readmes = sorted(modules_dir.glob("*/README.md"))
    if filter_module:
        # Explicit filter: allow underscore-prefixed modules (e.g. _sample for testing)
        readmes = [r for r in readmes if r.parent.name == filter_module]
    else:
        # Skip underscore-prefixed module directories in bulk check
        readmes = [r for r in readmes if not _is_skipped(r.parent)]

    if not readmes:
        return [], []

    all_errors: list[str] = []
    all_warnings: list[str] = []
    all_frontmatters: dict[str, dict] = {}

    for readme in readmes:
        fm = parse_frontmatter(readme)
        if fm is None:
            all_errors.append(f"{readme.parent.name}: no YAML frontmatter found")
            if fix_suggestions:
                print(f"  FIX [{readme.parent.name}]: Add a YAML frontmatter block at the top of README.md (start with '---')")
            continue
        errors, warnings = validate_contract(fm, sot_sections, status_enum, readme, json_schema, fix_suggestions)
        all_errors.extend(errors)
        all_warnings.extend(warnings)
        all_frontmatters[readme.parent.name] = fm

    if not filter_module:
        all_errors.extend(check_write_conflicts(all_frontmatters, fix_suggestions))

    return all_errors, all_warnings


def main() -> None:
    args = sys.argv[1:]
    fix_suggestions = "--fix-suggestions" in args
    positional = [a for a in args if not a.startswith("--")]
    filter_module = positional[0] if positional else None

    if not MODULES_DIR.exists():
        print(f"No modules directory at {MODULES_DIR} — 0 modules checked, OK")
        sys.exit(0)

    readmes = sorted(MODULES_DIR.glob("*/README.md"))
    if filter_module:
        readmes = [r for r in readmes if r.parent.name == filter_module]
    else:
        readmes = [r for r in readmes if not _is_skipped(r.parent)]

    errors, warnings = run(MODULES_DIR, SCHEMA_PATH, filter_module, fix_suggestions)

    if warnings:
        print(f"WARNINGS ({len(warnings)}):", file=sys.stderr)
        for w in warnings:
            print(f"  ~ {w}", file=sys.stderr)

    if errors:
        print(f"CONTRACT VIOLATIONS ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    if not readmes:
        print("0 modules found — OK")
    else:
        count = len(readmes)
        warn_count = len(warnings)
        print(f"{count} module(s) checked — all contracts valid" + (f" ({warn_count} warning(s))" if warn_count else ""))
    sys.exit(0)


if __name__ == "__main__":
    main()
