"""Tests for skill/scripts/classify_claims.py — 분류 결과 형식 검증."""
from pathlib import Path
import sys

# skill/scripts 를 sys.path 에 직접 추가해 모듈을 import 한다.
# (namespace-package 취약점 회피 — repo 루트의 sibling `scripts/` 와 충돌하지 않음)
REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "skill" / "scripts"))
from classify_claims import validate_classification


def test_validate_rejects_missing_fields():
    errs = validate_classification([{"id": "c1", "text": "x"}])  # requires_source 누락
    assert len(errs) == 1


def test_validate_accepts_well_formed():
    errs = validate_classification(
        [{"id": "c1", "text": "X%", "requires_source": True, "evidence_id": "ev-001"}]
    )
    assert errs == []
