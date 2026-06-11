#!/usr/bin/env python3
"""verify_truth_rules.py — HR-F1~F4 진실성 규칙 일괄 검증 오케스트레이터.

Usage:
    python3 skill/scripts/verify_truth_rules.py <sot_path>

Exit codes:
    0 — 모든 규칙 통과(또는 skip)
    1 — 하나 이상의 규칙 실패
    3 — SOT 파싱 에러 / 인자 누락 / 파일 없음

핵심 결정: 런타임 스크립트가 빌드측 scripts/validators/truth_rules.py 를 sys.path 로
참조한다(단일 출처 유지, 중복 코드 방지). 배포(dist)에 scripts/validators 가
동봉되지 않는 구조라면 truth_rules.py 복사가 필요하다.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

# truth_rules.py 는 빌드측 scripts/validators/ 에 있다. 런타임에서도 동일 로직을 참조한다.
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "validators"))

from truth_rules import (  # noqa: E402
    rule_f1_evidence_verified,
    rule_f2_orphan_claims,
    rule_f3_promo_meta_consistency,
    rule_f4_no_fabricated_proof,
)

RULES = (
    rule_f1_evidence_verified,
    rule_f2_orphan_claims,
    rule_f3_promo_meta_consistency,
    rule_f4_no_fabricated_proof,
)


def main(path: str) -> int:
    sot_path = Path(path)
    if not sot_path.exists():
        print(f"[ERROR] SOT not found: {path}", file=sys.stderr)
        return 3

    try:
        sot = yaml.safe_load(sot_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[ERROR] SOT parse error: {exc}", file=sys.stderr)
        return 3

    if not isinstance(sot, dict):
        print("[ERROR] SOT root must be a mapping", file=sys.stderr)
        return 3

    results = [rule(sot) for rule in RULES]
    failed = [r for r in results if r["status"] == "fail"]

    print("=== Truth Rules Verification (HR-F1~F4) ===")
    for r in results:
        print(f"[{r['status'].upper():4s}] {r['rule']} {r['name']}: {r['detail']}")

    passed = sum(1 for r in results if r["status"] == "pass")
    skipped = sum(1 for r in results if r["status"] == "skip")
    print(f"\nRESULT: {passed} passed, {len(failed)} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: verify_truth_rules.py <sot_path>", file=sys.stderr)
        sys.exit(3)
    sys.exit(main(sys.argv[1]))
