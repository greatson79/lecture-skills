"""Smoke test — verify validators work with proper args.

These tests will be extended in each phase as validators get real implementations.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


def test_sot_validate_schema_only():
    r = run([sys.executable, "scripts/validators/sot_validate.py", "skill/sot/schema.yml", "--schema-only"])
    assert r.returncode == 0, r.stderr + r.stdout


def test_sot_validate_example():
    r = run([sys.executable, "scripts/validators/sot_validate.py", "skill/sot/example.yml"])
    assert r.returncode == 0, r.stderr + r.stdout


def test_md_lint_exits_0_with_existing_dir():
    r = run([sys.executable, "scripts/validators/md_lint.py", "docs"])
    assert r.returncode == 0, r.stderr


def test_verify_hard_rules_exits_0_with_example():
    r = run([sys.executable, "scripts/validators/verify_hard_rules.py", "skill/sot/example.yml"])
    assert r.returncode == 0, r.stderr + r.stdout


def test_module_contract_check_no_modules():
    r = run([sys.executable, "scripts/validators/module_contract_check.py"])
    assert r.returncode == 0, r.stderr + r.stdout


def test_sot_validate_nonexistent_exits_3():
    r = run([sys.executable, "scripts/validators/sot_validate.py", "/nonexistent/path.yml"])
    assert r.returncode == 3
