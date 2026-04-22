#!/usr/bin/env python3
"""verify_hard_rules.py — Hard Rules 1-6 verification against a runtime SOT.

Usage:
    python3 scripts/validators/verify_hard_rules.py <sot_path>

Exit codes:
    0 — all rules pass (or skipped)
    1 — at least one rule failed
    3 — SOT parse error
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import yaml


def load_sot(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def rule_1_time_sum(sot: dict) -> dict[str, Any]:
    target = sot.get("meta", {}).get("duration_min", 0)
    blocks = sot.get("spine", {}).get("blocks", [])
    actual = sum(b.get("duration_min", 0) for b in blocks)
    passed = abs(actual - target) <= 5
    return {
        "rule": 1, "name": "time_sum", "status": "pass" if passed else "fail",
        "detail": f"{actual} min (target {target} ± 5)",
    }


def rule_2_outcome_coverage(sot: dict) -> dict[str, Any]:
    design = sot.get("design", {})
    outcomes = [o["id"] for o in design.get("outcomes", [])]
    assessments = design.get("assessments", [])
    content = sot.get("content") or {}
    slides = content.get("slides", [])

    if not sot.get("content"):
        return {"rule": 2, "name": "outcome_coverage", "status": "skip", "detail": "content not yet generated (pre-Phase E)"}

    uncovered: list[str] = []
    for oid in outcomes:
        has_assessment = any(
            oid in a.get("targets", []) for a in assessments
        )
        has_slide = any(
            oid in s.get("outcome_refs", []) for s in slides
        )
        if not (has_assessment and has_slide):
            uncovered.append(oid)

    passed = len(uncovered) == 0
    detail = f"{len(outcomes)} outcomes, all covered" if passed else f"uncovered: {uncovered}"
    return {"rule": 2, "name": "outcome_coverage", "status": "pass" if passed else "fail", "detail": detail}


def rule_3_bullet_count(sot: dict) -> dict[str, Any]:
    slides = sot.get("content", {}).get("slides", [])
    violations = [s["id"] for s in slides if len(s.get("body", [])) > 7]
    passed = len(violations) == 0
    max_bullets = max((len(s.get("body", [])) for s in slides), default=0)
    detail = f"max {max_bullets} bullets" if passed else f"violations: {violations}"
    return {"rule": 3, "name": "bullet_count", "status": "pass" if passed else "fail", "detail": detail}


def rule_4_activity_5elements(sot: dict) -> dict[str, Any]:
    required_keys = {"goal", "duration_min", "materials", "steps", "contingency"}
    activities = sot.get("content", {}).get("activities", [])
    violations: list[str] = []
    for act in activities:
        missing = [k for k in required_keys if not act.get(k)]
        if missing:
            violations.append(f"{act.get('id', '?')} missing {missing}")
    passed = len(violations) == 0
    detail = f"{len(activities)} activities" if passed else f"violations: {violations}"
    return {"rule": 4, "name": "activity_5elements", "status": "pass" if passed else "fail", "detail": detail}


def rule_5_term_consistency(sot: dict) -> dict[str, Any]:
    artifacts = sot.get("artifacts", {})
    file_fields = [
        "slides_pptx", "instructor_docx", "handout_docx", "worksheet_docx",
        "cuesheet_docx", "assignment_docx", "qa_guide_docx", "prep_guide_docx",
    ]
    paths = [artifacts.get(f) for f in file_fields if artifacts.get(f)]
    existing = [p for p in paths if Path(p).exists()]

    if not existing:
        return {"rule": 5, "name": "term_consistency", "status": "skip", "detail": "artifacts not generated yet"}

    glossary = sot.get("content", {}).get("glossary", [])
    if not glossary:
        return {"rule": 5, "name": "term_consistency", "status": "skip", "detail": "no glossary defined"}

    terms = [entry["term"] for entry in glossary if entry.get("term")]

    missing_per_file: dict[str, list[str]] = {}
    for fpath in existing:
        text = _extract_text(Path(fpath))
        if text is None:
            continue
        missing = [t for t in terms if t not in text]
        if missing:
            missing_per_file[Path(fpath).name] = missing

    passed = len(missing_per_file) == 0
    detail = "all terms consistent" if passed else f"missing: {missing_per_file}"
    return {"rule": 5, "name": "term_consistency", "status": "pass" if passed else "fail", "detail": detail}


def _extract_text(path: Path) -> str | None:
    suffix = path.suffix.lower()
    try:
        if suffix == ".docx":
            from docx import Document
            doc = Document(str(path))
            return "\n".join(p.text for p in doc.paragraphs)
        elif suffix == ".pptx":
            from pptx import Presentation
            prs = Presentation(str(path))
            parts: list[str] = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        parts.append(shape.text_frame.text)
            return "\n".join(parts)
    except Exception:
        return None
    return None


def rule_6_activity_buffer(sot: dict) -> dict[str, Any]:
    activities = sot.get("content", {}).get("activities", [])
    if not activities:
        return {"rule": 6, "name": "activity_buffer", "status": "skip", "detail": "no activities"}

    has_raw_min = any("raw_min" in a for a in activities)
    if not has_raw_min:
        return {"rule": 6, "name": "activity_buffer", "status": "skip", "detail": "no raw_min field"}

    violations: list[str] = []
    for act in activities:
        raw = act.get("raw_min")
        dur = act.get("duration_min")
        if raw is None or dur is None:
            continue
        minimum = raw * 1.2
        if dur < minimum:
            violations.append(f"{act['id']}: duration_min={dur} < raw_min*1.2={minimum}")

    passed = len(violations) == 0
    detail = f"{len(activities)} activities" if passed else f"violations: {violations}"
    return {"rule": 6, "name": "activity_buffer", "status": "pass" if passed else "fail", "detail": detail}


ALL_RULES = [rule_1_time_sum, rule_2_outcome_coverage, rule_3_bullet_count,
             rule_4_activity_5elements, rule_5_term_consistency, rule_6_activity_buffer]


def verify(sot: dict) -> list[dict[str, Any]]:
    return [rule(sot) for rule in ALL_RULES]


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: verify_hard_rules.py <sot_path>", file=sys.stderr)
        sys.exit(3)

    sot_path = Path(sys.argv[1])
    if not sot_path.exists():
        print(f"ERROR: {sot_path} not found", file=sys.stderr)
        sys.exit(3)

    try:
        sot = load_sot(sot_path)
    except Exception as exc:
        print(f"ERROR: YAML parse failed — {exc}", file=sys.stderr)
        sys.exit(3)

    if sot is None:
        print("ERROR: YAML file is empty", file=sys.stderr)
        sys.exit(3)

    results = verify(sot)

    print("=== Hard Rules Verification ===")
    passed = failed = skipped = 0
    for r in results:
        status_label = r["status"].upper()
        if r["status"] == "pass":
            passed += 1
        elif r["status"] == "fail":
            failed += 1
        else:
            skipped += 1
        print(f"Rule {r['rule']} ({r['name']:25s}): {status_label:4s}  {r['detail']}")

    print(f"\nRESULT: {passed} passed, {failed} failed, {skipped} skipped")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
