#!/usr/bin/env python3
"""sot_validate.py — SOT schema + cross-reference validation.

Usage:
    python3 scripts/validators/sot_validate.py <sot_path>
    python3 scripts/validators/sot_validate.py skill/sot/schema.yml --schema-only
    python3 scripts/validators/sot_validate.py output/2026-05-ga4-workshop/lecture-sot.yml

Exit codes:
    0 — valid
    1 — schema violation
    2 — cross-reference broken
    3 — file not found / parse error
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml
from jsonschema import Draft7Validator


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "skill" / "sot" / "schema.yml"


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_schema_itself(schema: dict) -> list[str]:
    errors: list[str] = []
    try:
        Draft7Validator.check_schema(schema)
    except Exception as exc:
        errors.append(f"Invalid JSON Schema: {exc}")
    return errors


def validate_sot_against_schema(sot: dict, schema: dict) -> list[str]:
    validator = Draft7Validator(schema)
    return [e.message for e in sorted(validator.iter_errors(sot), key=lambda e: list(e.path))]


def cross_reference_check(sot: dict) -> list[str]:
    errors: list[str] = []

    design = sot.get("design", {})
    outcomes = {o["id"] for o in design.get("outcomes", [])}
    assessments = {a["id"] for a in design.get("assessments", [])}

    content = sot.get("content", {})
    activity_ids = {a["id"] for a in content.get("activities", [])}
    slide_ids = {s["id"] for s in content.get("slides", [])}

    valid_evidence_targets = assessments | activity_ids

    for o in design.get("outcomes", []):
        for ref in o.get("evidence_refs", []):
            if ref not in valid_evidence_targets:
                errors.append(
                    f"outcome {o['id']} evidence_ref '{ref}' not found in assessments or activities"
                )

    for a in design.get("assessments", []):
        for t in a.get("targets", []):
            if t not in outcomes:
                errors.append(
                    f"assessment {a['id']} target '{t}' not found in outcomes"
                )

    spine = sot.get("spine", {})
    block_ids = {b["id"] for b in spine.get("blocks", [])}

    if content.get("slides"):
        slide_nums = set()
        for s in content["slides"]:
            sid = s["id"]
            if sid.startswith("S"):
                try:
                    slide_nums.add(int(sid[1:]))
                except ValueError:
                    pass

        for b in spine.get("blocks", []):
            for slot in b.get("slide_slots", []):
                if slot not in slide_nums:
                    errors.append(
                        f"spine block {b['id']} slide_slot {slot} has no matching slide S{slot}"
                    )

    for s in content.get("slides", []):
        if s.get("block_ref") and s["block_ref"] not in block_ids:
            errors.append(
                f"slide {s['id']} block_ref '{s['block_ref']}' not found in spine blocks"
            )

    for a in content.get("activities", []):
        if a.get("block_ref") and a["block_ref"] not in block_ids:
            errors.append(
                f"activity {a['id']} block_ref '{a['block_ref']}' not found in spine blocks"
            )

    return errors


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: sot_validate.py <sot_path> [--schema-only]", file=sys.stderr)
        sys.exit(3)

    target_path = Path(sys.argv[1])
    schema_only = "--schema-only" in sys.argv

    if not target_path.exists():
        print(f"ERROR: {target_path} not found", file=sys.stderr)
        sys.exit(3)

    try:
        target = load_yaml(target_path)
    except Exception as exc:
        print(f"ERROR: YAML parse failed — {exc}", file=sys.stderr)
        sys.exit(3)

    if target is None:
        print("ERROR: YAML file is empty", file=sys.stderr)
        sys.exit(3)

    if schema_only:
        errors = validate_schema_itself(target)
        if errors:
            for e in errors:
                print(f"SCHEMA ERROR: {e}", file=sys.stderr)
            sys.exit(1)
        print("schema.yml is a valid JSON Schema (draft-07)")
        sys.exit(0)

    if not SCHEMA_PATH.exists():
        print(f"ERROR: schema not found at {SCHEMA_PATH}", file=sys.stderr)
        sys.exit(3)

    try:
        schema = load_yaml(SCHEMA_PATH)
    except Exception as exc:
        print(f"ERROR: schema parse failed — {exc}", file=sys.stderr)
        sys.exit(3)

    schema_errors = validate_sot_against_schema(target, schema)
    if schema_errors:
        print(f"SCHEMA VIOLATIONS ({len(schema_errors)}):", file=sys.stderr)
        for e in schema_errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    xref_errors = cross_reference_check(target)
    if xref_errors:
        print(f"CROSS-REFERENCE ERRORS ({len(xref_errors)}):", file=sys.stderr)
        for e in xref_errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(2)

    print(f"VALID: {target_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
