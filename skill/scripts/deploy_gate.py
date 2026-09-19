#!/usr/bin/env python3
"""deploy_gate.py — Phase H(전달) 진입 전 진실성 배포 게이트.

EDGE-CASES §9 차단 케이스를 종합한다. SOT 1개를 입력받아 다음을 모두 검사하고,
하나라도 위반이면 H 진입을 차단(exit 1)한다.

게이트 항목:
  1. 진실성 규칙 HR-F1~F4 (verify_truth_rules) — 미검증 evidence / orphan claim /
     홍보-meta 불일치 / 홍보 날조.
  2. 플레이스홀더 잔존 검사 — title·script·explain_simple·analogy·fallback_phrase 등
     전체 텍스트에서 `[플레이스홀더]`·`[TBD]`·`[추후]` 류 미완 토큰 스캔.

Usage:
    python3 skill/scripts/deploy_gate.py <sot_path>

Exit codes:
    0 — 모든 게이트 통과 (H 진입 허용)
    1 — 1건 이상 위반 (H 진입 차단), 위반 목록 출력
    3 — SOT 파싱 에러 / 인자 누락 / 파일 없음
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

# verify_truth_rules 의 main 을 재사용(local-first 임포트 — 번들 자족).
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from verify_truth_rules import main as run_truth_rules  # noqa: E402

# 미완 토큰 — 잔존 시 배포 차단. SOT 텍스트 전체를 raw 스캔한다.
PLACEHOLDER_PATTERNS = [
    r"\[플레이스홀더\]",
    r"\[TBD\]",
    r"\[추후\]",
    r"\[미정\]",
    r"\[작성\s*필요\]",
]


def scan_placeholders(sot_text: str) -> list[str]:
    """SOT raw 텍스트에서 미완 토큰을 라인 단위로 찾아 (lineno: 내용) 목록 반환."""
    hits: list[str] = []
    for lineno, line in enumerate(sot_text.splitlines(), start=1):
        for pat in PLACEHOLDER_PATTERNS:
            if re.search(pat, line):
                hits.append(f"L{lineno}: {line.strip()}")
                break
    return hits


def main(path: str) -> int:
    sot_path = Path(path)
    if not sot_path.exists():
        print(f"[ERROR] SOT not found: {path}", file=sys.stderr)
        return 3

    try:
        raw = sot_path.read_text(encoding="utf-8")
        sot = yaml.safe_load(raw)
    except Exception as exc:
        print(f"[ERROR] SOT parse error: {exc}", file=sys.stderr)
        return 3

    if not isinstance(sot, dict):
        print("[ERROR] SOT root must be a mapping", file=sys.stderr)
        return 3

    print("=== Deploy Gate (EDGE-CASES §9) ===")
    violations: list[str] = []

    # 게이트 1: 진실성 규칙 HR-F1~F4
    print("\n[1] 진실성 규칙 (HR-F1~F4)")
    truth_rc = run_truth_rules(str(sot_path))
    if truth_rc == 3:
        # verify_truth_rules 내부 파싱 에러 — 여기서는 이미 파싱했으므로 도달 가능성 낮음.
        return 3
    if truth_rc != 0:
        violations.append("진실성 규칙 위반 (HR-F1~F4 중 1건 이상 fail) — 위 상세 참조")

    # 게이트 2: 플레이스홀더 잔존
    print("\n[2] 플레이스홀더 잔존 검사")
    placeholders = scan_placeholders(raw)
    if placeholders:
        for h in placeholders:
            print(f"  [FAIL] {h}")
        violations.append(f"미완 플레이스홀더 {len(placeholders)}건 잔존")
    else:
        print("  [PASS] 미완 토큰 없음")

    print("\n=== Deploy Gate 결과 ===")
    if violations:
        print(f"BLOCKED: {len(violations)}개 게이트 위반 — Phase H 진입 차단")
        for v in violations:
            print(f"  - {v}")
        return 1

    print("PASS: 모든 게이트 통과 — Phase H 진입 허용")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: deploy_gate.py <sot_path>", file=sys.stderr)
        sys.exit(3)
    sys.exit(main(sys.argv[1]))
