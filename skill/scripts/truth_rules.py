#!/usr/bin/env python3
"""truth_rules.py — 진실성 Hard Rules HR-F1~F4.

HR-F1: 검증되지 않은 사실은 강의에 사실로 진입 금지.
       모든 `research.evidence` 항목은 verified=true 이며 source_url 이 존재해야 한다.
HR-F2: 출처로 추적되지 않는 사실주장은 강의에 사실로 진입 금지(orphan claim).
       `content.factual_claims`의 각 주장은 verified 통과한 evidence(ev-ID)로 역참조돼야 한다.

주의: `research.evidence`(팩트체크 감사추적, ev-ID)만 대상으로 한다.
       소스 자료 풀인 `research.evidence_pack`(E-ID)은 대상이 아니다.
"""

# ⚠️ 번들 동거 복사본(런타임 자족용). 정본=scripts/validators/truth_rules.py.
#    로직 변경은 정본에서 하고 이 파일로 복사해 동기화한다(빌드 시 동기화).
from __future__ import annotations

import re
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


def _parse_date_token(token: str) -> tuple[int, int] | None:
    """'N월N일' 또는 'YYYY-MM-DD'에서 (month, day) 추출. 실패 시 None."""
    m = re.search(r"(\d{1,2})월\s?(\d{1,2})일", token)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    m = re.search(r"\d{4}-(\d{2})-(\d{2})", token)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    return None


def _date_matches(meta_date: str, promo_token: str) -> bool:
    """meta 날짜와 promo 토큰을 (month, day) 정수쌍으로 정규화해 정확히 비교."""
    meta_md = _parse_date_token(meta_date)
    promo_md = _parse_date_token(promo_token)
    if meta_md is None or promo_md is None:
        return False
    return meta_md == promo_md


def rule_f3_promo_meta_consistency(sot: dict) -> dict[str, Any]:
    """HR-F3: promo 문구 + 카드뉴스 텍스트의 날짜가 meta.event.date 와 정합한지 검사.

    promo.copy 가 비어도 카드뉴스(_card_texts)에 날짜가 있으면 스캔한다.
    (cardnews=true·sns=false 시나리오에서 카드 표지/CTA 날짜 누설 차단.)
    """
    event = sot.get("meta", {}).get("event", {}) or {}
    copy = sot.get("promo", {}).get("copy", {}) or {}
    copies = " ".join(v for v in copy.values() if v)
    card_text = " ".join(_card_texts(sot))           # 카드뉴스 텍스트도 스캔
    blob = (copies + " " + card_text).strip()
    if not blob:
        return {
            "rule": "F3",
            "name": "promo_meta_consistency",
            "status": "skip",
            "detail": "no promo copy or cardnews",
        }
    issues = []
    dates = re.findall(r"\d{1,2}월\s?\d{1,2}일|\d{4}-\d{2}-\d{2}", blob)
    if event.get("date") and dates:
        mismatched = [d for d in dates if not _date_matches(event["date"], d)]
        if mismatched:
            issues.append(f"promo/cardnews date(s) {mismatched} != meta {event['date']}")
    passed = len(issues) == 0
    return {
        "rule": "F3",
        "name": "promo_meta_consistency",
        "status": "pass" if passed else "fail",
        "detail": issues or "consistent",
    }


FABRICATION_PATTERNS = [
    r"\d+\s*%\s*(만족|성공|합격|효과)",      # 98% 만족, 100% 합격
    r"수강생\s*\d+\s*[명%]",                  # 수강생 98명/98%
    r"검증된\s*효과",                          # "검증된 효과"
    r"후기\s*\d+\s*건",                        # 후기 50건
    r"수강생\s*후기",                          # 날조 후기 맥락
    r"(합격|효과|성공)\s*보장",                # 합격 보장 (환불 보장은 제외)
    r"100\s*%\s*(성공|합격|보장)",            # 100% 성공/합격/보장
]


def _card_texts(sot: dict) -> list[str]:
    """promo.cardnews.slides 의 각 슬라이드 text 를 반환.

    카드뉴스 텍스트도 HR-F4 날조 패턴 스캔 대상이다. 카드뉴스가 없거나
    slides 가 누락이면 빈 리스트(기존 스텁 동작 보존 — None 안전).
    """
    cardnews = (sot.get("promo", {}) or {}).get("cardnews", {}) or {}
    slides = cardnews.get("slides") or []
    return [
        s["text"]
        for s in slides
        if isinstance(s, dict) and isinstance(s.get("text"), str) and s["text"]
    ]


def rule_f4_no_fabricated_proof(sot: dict) -> dict[str, Any]:
    """HR-F4: promo 전체에서 조작된 사회적 증거 금지패턴 스캔."""
    copy = sot.get("promo", {}).get("copy", {}) or {}
    copies = " ".join(v for v in copy.values() if v)
    cardnews = " ".join(_card_texts(sot))
    blob = copies + " " + cardnews
    hits = [p for p in FABRICATION_PATTERNS if re.search(p, blob)]
    passed = len(hits) == 0
    return {
        "rule": "F4",
        "name": "no_fabricated_proof",
        "status": "pass" if passed else "fail",
        "detail": "clean" if passed else f"fabrication patterns: {hits}",
    }
