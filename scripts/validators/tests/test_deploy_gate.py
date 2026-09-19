"""test_deploy_gate.py — Phase H 진입 진실성 배포 게이트 검증.

clean 픽스처는 통과(exit 0), violation 픽스처는 차단(exit 1).
placeholder-only 케이스도 차단됨을 별도 확인(진실성은 clean이어도 미완 토큰이면 차단).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIX = "scripts/validators/tests/fixtures"


def _run(arg):
    return subprocess.run(
        [sys.executable, "skill/scripts/deploy_gate.py", arg],
        capture_output=True, text=True, cwd=ROOT)


def test_gate_clean_passes():
    assert _run(f"{FIX}/e2e_extended_clean.yml").returncode == 0


def test_gate_violation_blocked():
    r = _run(f"{FIX}/e2e_extended_violation.yml")
    assert r.returncode == 1
    assert "BLOCKED" in r.stdout


def test_gate_placeholder_blocked(tmp_path):
    # 진실성은 clean이지만 미완 토큰([TBD]) 잔존 → 차단되어야 한다.
    base = (ROOT / FIX / "e2e_extended_clean.yml").read_text(encoding="utf-8")
    tainted = base.replace(
        'title: "E2E 확장 강의 (옵션 전부 ON, clean)"', 'title: "[TBD]"'
    )
    ph = tmp_path / "ph.yml"
    ph.write_text(tainted, encoding="utf-8")
    r = _run(str(ph))
    assert r.returncode == 1
    assert "플레이스홀더" in r.stdout
