"""test_e2e_truth_chain.py — 확장 진실성 사슬 전체 E2E.

옵션 전부 ON(nlm_report·cardnews·sns) 픽스처 2개로 진실성 배포 사슬을 통째 검증한다.
- e2e_extended_clean.yml: 모든 evidence verified, factual_claims 역참조 정상,
  promo가 meta.event 날짜 정합 + 날조 없음 → verify_truth_rules exit 0.
- e2e_extended_violation.yml: 미검증 evidence 참조 + orphan claim + 홍보 날조 심음
  → verify_truth_rules exit 1(배포 차단).

두 픽스처 모두 SOT 스키마는 VALID 여야 한다(스키마 통과하지만 진실성 규칙에서 차단되는
시나리오를 재현 — 스키마만으로는 진실성을 보장하지 못함을 입증).
"""
import subprocess
import sys
from pathlib import Path

# test file lives at scripts/validators/tests/ → repo root is parents[3]
ROOT = Path(__file__).resolve().parents[3]
FIX = "scripts/validators/tests/fixtures"


def _run_truth(fix):
    return subprocess.run(
        [sys.executable, "skill/scripts/verify_truth_rules.py", f"{FIX}/{fix}"],
        capture_output=True, text=True, cwd=ROOT)


def _run_schema(fix):
    return subprocess.run(
        [sys.executable, "scripts/validators/sot_validate.py", f"{FIX}/{fix}"],
        capture_output=True, text=True, cwd=ROOT)


def test_e2e_clean_schema_valid():
    assert _run_schema("e2e_extended_clean.yml").returncode == 0


def test_e2e_clean_passes():
    assert _run_truth("e2e_extended_clean.yml").returncode == 0


def test_e2e_violation_schema_valid():
    # 스키마는 통과해야 한다 — 진실성 규칙이 별도 게이트임을 입증.
    assert _run_schema("e2e_extended_violation.yml").returncode == 0


def test_e2e_violation_blocked():
    r = _run_truth("e2e_extended_violation.yml")
    assert r.returncode == 1
    # 심은 위반 3종(미검증 evidence/orphan claim/날조)이 실제로 잡혔는지 확인.
    out = r.stdout
    assert "[FAIL] F1" in out  # 미검증 evidence
    assert "[FAIL] F2" in out  # orphan claim
    assert "[FAIL] F4" in out  # 홍보 날조
