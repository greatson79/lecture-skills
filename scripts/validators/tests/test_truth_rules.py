"""Tests for truth_rules.py — 진실성 Hard Rules HR-F1~F4 (pass/fail cases)."""
from pathlib import Path
import sys

import yaml

# Match existing import convention (test_verify_hard_rules.py):
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from validators.truth_rules import (
    rule_f1_evidence_verified,
    rule_f2_orphan_claims,
    rule_f3_promo_meta_consistency,
    rule_f4_no_fabricated_proof,
)

FIX = Path(__file__).parent / "fixtures"


def _load(name: str) -> dict:
    return yaml.safe_load((FIX / name).read_text(encoding="utf-8"))


def test_f1_passes_when_all_evidence_verified():
    sot = _load("sot_extended_clean.yml")
    r = rule_f1_evidence_verified(sot)
    assert r["status"] == "pass"


def test_f1_fails_on_unverified_evidence():
    sot = _load("sot_unverified.yml")
    r = rule_f1_evidence_verified(sot)
    assert r["status"] == "fail"
    assert "ev-002" in r["detail"]


def test_f2_passes_when_claims_have_evidence_refs():
    sot = _load("sot_extended_clean.yml")
    r = rule_f2_orphan_claims(sot)
    assert r["status"] == "pass"


def test_f2_fails_on_orphan_claim():
    sot = _load("sot_orphan.yml")
    r = rule_f2_orphan_claims(sot)
    assert r["status"] == "fail"
    assert "claim-2" in r["detail"]


def test_f3_fails_when_promo_date_mismatches_meta():
    sot = _load("sot_promo_violation.yml")
    r = rule_f3_promo_meta_consistency(sot)
    assert r["status"] == "fail"


def test_f4_fails_on_fabricated_testimonial():
    sot = _load("sot_promo_violation.yml")
    r = rule_f4_no_fabricated_proof(sot)
    assert r["status"] == "fail"


def test_f3_f4_pass_on_clean():
    sot = _load("sot_extended_clean.yml")
    assert rule_f3_promo_meta_consistency(sot)["status"] in ("pass", "skip")
    assert rule_f4_no_fabricated_proof(sot)["status"] == "pass"
