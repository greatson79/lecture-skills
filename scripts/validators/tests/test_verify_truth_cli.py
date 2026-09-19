"""Tests for skill/scripts/verify_truth_rules.py — HR-F1~F4 일괄 검증 CLI.

exit 0=pass, 1=fail, 3=parse error 를 픽스처별 기대 코드로 확인한다.
"""
import subprocess
import sys
from pathlib import Path

# test file lives at scripts/validators/tests/ → repo root is parents[3]
ROOT = Path(__file__).resolve().parents[3]
FIX = "scripts/validators/tests/fixtures"


def _run(fix):
    return subprocess.run(
        [sys.executable, "skill/scripts/verify_truth_rules.py", f"{FIX}/{fix}"],
        capture_output=True, text=True, cwd=ROOT)


def test_clean_exits_zero():
    assert _run("sot_extended_clean.yml").returncode == 0


def test_orphan_exits_one():
    assert _run("sot_orphan.yml").returncode == 1


def test_unverified_exits_one():
    assert _run("sot_unverified.yml").returncode == 1


def test_promo_violation_exits_one():
    assert _run("sot_promo_violation.yml").returncode == 1
