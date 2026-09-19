"""Tests for verify_hard_rules.py — each rule has pass/fail cases using fixtures."""
from pathlib import Path

import yaml

FIXTURES = Path(__file__).parent / "fixtures"

# Import rule functions directly
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from validators.verify_hard_rules import (
    rule_1_time_sum,
    rule_2_outcome_coverage,
    rule_3_bullet_count,
    rule_4_activity_5elements,
    rule_5_term_consistency,
    rule_6_activity_buffer,
    verify,
)


def load(name: str) -> dict:
    with open(FIXTURES / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


# --- Rule 1: time_sum ---

def test_rule1_pass():
    sot = load("sot_valid.yml")
    result = rule_1_time_sum(sot)
    assert result["status"] == "pass"


def test_rule1_fail():
    sot = load("sot_time_broken.yml")
    result = rule_1_time_sum(sot)
    assert result["status"] == "fail"


# --- Rule 2: outcome_coverage ---

def test_rule2_pass():
    sot = load("sot_valid.yml")
    result = rule_2_outcome_coverage(sot)
    assert result["status"] == "pass"


def test_rule2_fail_uncovered():
    sot = load("sot_outcome_uncovered.yml")
    result = rule_2_outcome_coverage(sot)
    assert result["status"] == "fail"
    assert "O2" in result["detail"]


# --- Rule 3: bullet_count ---

def test_rule3_pass():
    sot = load("sot_valid.yml")
    result = rule_3_bullet_count(sot)
    assert result["status"] == "pass"


def test_rule3_fail_over_7():
    sot = load("sot_bullets_over.yml")
    result = rule_3_bullet_count(sot)
    assert result["status"] == "fail"
    assert "S1" in result["detail"]


# --- Rule 4: activity_5elements ---

def test_rule4_pass():
    sot = load("sot_valid.yml")
    result = rule_4_activity_5elements(sot)
    assert result["status"] == "pass"


def test_rule4_fail_incomplete():
    sot = load("sot_activity_incomplete.yml")
    result = rule_4_activity_5elements(sot)
    assert result["status"] == "fail"
    assert "ACT1" in result["detail"]


# --- Rule 5: term_consistency ---

def test_rule5_skipped_no_artifacts():
    sot = load("sot_valid.yml")
    result = rule_5_term_consistency(sot)
    assert result["status"] == "skip"


def test_rule5_skipped_empty_glossary():
    sot = load("sot_time_broken.yml")
    result = rule_5_term_consistency(sot)
    assert result["status"] == "skip"


# --- Rule 6: activity_buffer ---

def test_rule6_pass():
    sot = load("sot_valid.yml")
    result = rule_6_activity_buffer(sot)
    assert result["status"] == "pass"


def test_rule6_fail_under_buffered():
    sot = load("sot_buffer_fail.yml")
    result = rule_6_activity_buffer(sot)
    assert result["status"] == "fail"
    assert "ACT1" in result["detail"]


# --- Full verify ---

def test_verify_all_pass_on_valid():
    sot = load("sot_valid.yml")
    results = verify(sot)
    failures = [r for r in results if r["status"] == "fail"]
    assert failures == []


def test_verify_example_sot():
    example = Path(__file__).resolve().parents[3] / "skill" / "sot" / "example.yml"
    with open(example, encoding="utf-8") as f:
        sot = yaml.safe_load(f)
    results = verify(sot)
    failures = [r for r in results if r["status"] == "fail"]
    assert failures == [], f"example.yml failures: {failures}"
