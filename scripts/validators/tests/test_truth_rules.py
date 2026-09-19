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


def test_f3_date_normalization_rejects_substring_false_pass():
    from validators.truth_rules import _date_matches
    assert _date_matches("2026-07-01", "1월 2일") is False   # 과거 false-pass 케이스
    assert _date_matches("2026-07-01", "7월 1일") is True
    assert _date_matches("2026-07-01", "2026-07-01") is True


def test_f4_allows_legitimate_copy():
    from validators.truth_rules import rule_f4_no_fabricated_proof
    sot = {"promo": {"copy": {
        "facebook": "강의 후기를 남겨주세요. 환불 보장 정책을 운영합니다.",
        "instagram": "", "blog": ""}}}
    assert rule_f4_no_fabricated_proof(sot)["status"] == "pass"


def test_f4_blocks_fabricated_variants():
    from validators.truth_rules import rule_f4_no_fabricated_proof
    for bad in ["합격 보장", "후기 50건", "수강생 후기 폭발", "98% 만족", "검증된 효과"]:
        sot = {"promo": {"copy": {"facebook": bad, "instagram": "", "blog": ""}}}
        assert rule_f4_no_fabricated_proof(sot)["status"] == "fail", bad


def test_f4_catches_cardnews_fabrication():
    from validators.truth_rules import rule_f4_no_fabricated_proof
    sot = {"promo": {"cardnews": {"slides": [{"text": "수강생 100명 돌파!"}]}, "copy": {}}}
    assert rule_f4_no_fabricated_proof(sot)["status"] == "fail"


def test_f4_cardnews_clean_passes():
    from validators.truth_rules import rule_f4_no_fabricated_proof
    sot = {"promo": {"cardnews": {"slides": [{"text": "실무 중심 강의입니다"}]}, "copy": {}}}
    assert rule_f4_no_fabricated_proof(sot)["status"] == "pass"


def test_f4_card_texts_none_safe():
    """카드뉴스 없거나 slides 누락이면 빈 리스트(기존 스텁 동작 보존)."""
    from validators.truth_rules import _card_texts
    assert _card_texts({}) == []
    assert _card_texts({"promo": {}}) == []
    assert _card_texts({"promo": {"cardnews": {}}}) == []
    assert _card_texts({"promo": {"cardnews": {"slides": None}}}) == []


def test_f3_catches_cardnews_date_mismatch_when_copy_empty():
    from validators.truth_rules import rule_f3_promo_meta_consistency
    sot = {"meta": {"event": {"date": "2026-09-01"}},
           "promo": {"copy": {}, "cardnews": {"slides": [{"role": "cover", "text": "10월 15일 개강!"}]}}}
    assert rule_f3_promo_meta_consistency(sot)["status"] == "fail"


def test_f3_cardnews_date_consistent_passes():
    from validators.truth_rules import rule_f3_promo_meta_consistency
    sot = {"meta": {"event": {"date": "2026-09-01"}},
           "promo": {"copy": {}, "cardnews": {"slides": [{"role": "cover", "text": "9월 1일 개강!"}]}}}
    assert rule_f3_promo_meta_consistency(sot)["status"] == "pass"


def test_f3_skips_when_no_copy_or_cardnews():
    from validators.truth_rules import rule_f3_promo_meta_consistency
    sot = {"meta": {"event": {"date": "2026-09-01"}}, "promo": {"copy": {}}}
    assert rule_f3_promo_meta_consistency(sot)["status"] == "skip"


def test_f2_fails_on_unverified_evidence_reference():
    """claim이 존재하는 evidence를 가리켜도 그 evidence가 verified=false면 orphan."""
    from validators.truth_rules import rule_f2_orphan_claims
    sot = {
        "research": {"evidence": [{"id": "ev-009", "verified": False, "source_url": ""}]},
        "content": {"factual_claims": [{"id": "claim-x", "text": "...", "evidence_id": "ev-009"}]},
    }
    r = rule_f2_orphan_claims(sot)
    assert r["status"] == "fail"
    assert "claim-x" in r["detail"]
