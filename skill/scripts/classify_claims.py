#!/usr/bin/env python3
"""classify_claims.py — content 텍스트에서 '출처 필요 사실주장'만 추출.

생성자와 분리된 별도 분류 에이전트가 수행한다 (자가검증 맹점 회피).
제외(화이트리스트): 일반상식, 비유/예시('마치~처럼'), 강사 추론·의견, 정의.
포함: 통계·고유수치·날짜·인용·검증 가능한 사실 단언.

이 모듈은 분류 결과 스키마만 보장하고, 실제 분류는 호출측 에이전트가 주입한다.
"""
from __future__ import annotations

from typing import Any

WHITELIST_HINTS = ["마치", "예를 들어", "비유하자면", "라고 생각", "정의하자면"]

REQUIRED_FIELDS = ("id", "text", "requires_source")


def validate_classification(claims: list[dict]) -> list[dict[str, Any]]:
    """분류 결과 형식 검증.

    각 항목은 {id, text, requires_source: bool, evidence_id?} 형식이어야 한다.
    필수 필드 누락 시 해당 항목을 오류 목록에 담아 반환한다(빈 목록 = 통과).
    """
    errors: list[dict[str, Any]] = []
    for c in claims:
        missing = [f for f in REQUIRED_FIELDS if f not in c]
        if missing:
            errors.append({"claim": c, "error": f"missing required field: {missing}"})
    return errors
