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
import sys
from pathlib import Path

try:
    import yaml
    import jsonschema
except ImportError:
    print("ERROR: pyyaml and jsonschema required. Run: pip install pyyaml jsonschema", file=sys.stderr)
    sys.exit(3)

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "skill" / "sot" / "schema.yml"


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_schema_only(schema: dict) -> bool:
    try:
        jsonschema.Draft7Validator.check_schema(schema)
        print("OK: schema.yml is a valid JSON Schema (draft-07)")
        return True
    except jsonschema.SchemaError as e:
        print(f"FAIL: schema.yml is not valid JSON Schema: {e.message}", file=sys.stderr)
        return False


def validate_instance(sot: dict, schema: dict) -> list[str]:
    validator = jsonschema.Draft7Validator(schema)
    errors = sorted(validator.iter_errors(sot), key=lambda e: list(e.absolute_path))
    messages = []
    for err in errors:
        path = ".".join(str(p) for p in err.absolute_path) or "(root)"
        messages.append(f"  [{path}] {err.message}")
    return messages


def cross_reference_check(sot: dict) -> list[str]:
    errors: list[str] = []
    design = sot.get("design", {})
    spine = sot.get("spine", {})
    content = sot.get("content", {})

    outcome_ids = {o["id"] for o in design.get("outcomes", [])}
    assessment_ids = {a["id"] for a in design.get("assessments", [])}
    activity_ids = {a["id"] for a in content.get("activities", [])}
    block_ids = {b["id"] for b in spine.get("blocks", [])}

    all_evidence_ids = assessment_ids | activity_ids

    for o in design.get("outcomes", []):
        for ref in o.get("evidence_refs", []):
            if ref not in all_evidence_ids:
                errors.append(f"  outcome {o['id']}.evidence_refs: '{ref}' not found in assessments or activities")

    for a in design.get("assessments", []):
        for t in a.get("targets", []):
            if t not in outcome_ids:
                errors.append(f"  assessment {a['id']}.targets: '{t}' not found in outcomes")

    for s in content.get("slides", []):
        if s.get("block_ref") and s["block_ref"] not in block_ids:
            errors.append(f"  slide {s['id']}.block_ref: '{s['block_ref']}' not found in spine.blocks")

    for act in content.get("activities", []):
        if act.get("block_ref") and act["block_ref"] not in block_ids:
            errors.append(f"  activity {act['id']}.block_ref: '{act['block_ref']}' not found in spine.blocks")

    if content.get("slides"):
        slide_nums = set()
        for s in content["slides"]:
            num = "".join(c for c in s["id"] if c.isdigit())
            if num:
                slide_nums.add(int(num))
        for b in spine.get("blocks", []):
            for slot in b.get("slide_slots", []) or []:
                if slot not in slide_nums:
                    errors.append(f"  spine block {b['id']}.slide_slots: slot {slot} has no matching slide")

    return errors


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: sot_validate.py <sot_path> [--schema-only]", file=sys.stderr)
        sys.exit(3)

    sot_path = Path(sys.argv[1])
    schema_only = "--schema-only" in sys.argv

    if not sot_path.exists():
        print(f"ERROR: {sot_path} not found", file=sys.stderr)
        sys.exit(3)

    try:
        data = load_yaml(sot_path)
    except Exception as e:
        print(f"ERROR: YAML parse failed: {e}", file=sys.stderr)
        sys.exit(3)

    if schema_only:
        ok = validate_schema_only(data)
        sys.exit(0 if ok else 1)

    if not SCHEMA_PATH.exists():
        print(f"ERROR: schema not found at {SCHEMA_PATH}", file=sys.stderr)
        sys.exit(3)

    try:
        schema = load_yaml(SCHEMA_PATH)
    except Exception as e:
        print(f"ERROR: schema parse failed: {e}", file=sys.stderr)
        sys.exit(3)

    schema_errors = validate_instance(data, schema)
    if schema_errors:
        print(f"FAIL: {len(schema_errors)} schema violation(s):")
        for msg in schema_errors:
            print(msg)
        sys.exit(1)
    print("OK: schema validation passed")

    xref_errors = cross_reference_check(data)
    if xref_errors:
        print(f"FAIL: {len(xref_errors)} cross-reference error(s):")
        for msg in xref_errors:
            print(msg)
        sys.exit(2)
    print("OK: cross-reference check passed")

    sys.exit(0)


if __name__ == "__main__":
    main()
