#!/usr/bin/env python3
"""truth_rules.py — 진실성 Hard Rules HR-F1~F4.

HR-F1: 검증되지 않은 사실은 강의에 사실로 진입 금지.
       모든 `research.evidence` 항목은 verified=true 이며 source_url 이 존재해야 한다.
HR-F2: 출처로 추적되지 않는 사실주장은 강의에 사실로 진입 금지(orphan claim).
       `content.factual_claims`의 각 주장은 verified 통과한 evidence(ev-ID)로 역참조돼야 한다.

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


def rule_f2_orphan_claims(sot: dict) -> dict[str, Any]:
    """content.factual_claims 각 주장이 verified evidence 로 역참조되는지 검사.

    claim 의 evidence_id 가 (a) 비어있거나 (b) verified 통과한 evidence id 집합에
    없으면 orphan 으로 잡는다. 검증 안 된 evidence 를 가리키는 claim 도 orphan 이다
    (verified 만 신뢰 — 자가검증 맹점 회피).
    """
    claims = sot.get("content", {}).get("factual_claims", []) or []
    evidence_ids = {
        e["id"]
        for e in (sot.get("research", {}).get("evidence", []) or [])
        if e.get("verified") and e.get("id")
    }
    orphans = [
        c.get("id", "?")
        for c in claims
        if not c.get("evidence_id") or c["evidence_id"] not in evidence_ids
    ]
    passed = len(orphans) == 0
    return {
        "rule": "F2",
        "name": "orphan_claims",
        "status": "pass" if passed else "fail",
        "detail": "no orphans" if passed else f"orphan/unverified-ref claims: {orphans}",
    }
