#!/usr/bin/env python3
"""truth_rules.py — 진실성 Hard Rules HR-F1~F4.

HR-F1: 검증되지 않은 사실은 강의에 사실로 진입 금지.
       모든 `research.evidence` 항목은 verified=true 이며 source_url 이 존재해야 한다.

주의: `research.evidence`(팩트체크 감사추적, ev-ID)만 대상으로 한다.
       소스 자료 풀인 `research.evidence_pack`(E-ID)은 대상이 아니다.
"""
from __future__ import annotations

from typing import Any


def rule_f1_evidence_verified(sot: dict) -> dict[str, Any]:
    """모든 research.evidence 항목에 verified=true 와 source_url 이 있는지 검사."""
    evidence = sot.get("research", {}).get("evidence", []) or []
    bad = [
        e.get("id", "?")
        for e in evidence
        if not e.get("verified") or not e.get("source_url")
    ]
    passed = len(bad) == 0
    return {
        "rule": "F1",
        "name": "evidence_verified",
        "status": "pass" if passed else "fail",
        "detail": "all verified" if passed else f"unverified/no-source: {bad}",
    }
