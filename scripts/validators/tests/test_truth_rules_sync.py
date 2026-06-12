"""truth_rules 정본↔런타임 복사본 drift 가드.

정본: scripts/validators/truth_rules.py (빌드 테스트가 import)
런타임 복사본: skill/scripts/truth_rules.py (deploy_gate·verify_truth_rules가 사용)

두 파일은 헤더(주석/docstring)만 다르고 코드 본문은 동일해야 한다.
정본만 수정하고 복사본 동기화를 잊으면 배포 스킬이 구버전 진실성
로직으로 도는 silent drift가 발생하므로 이를 pytest로 강제한다.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANONICAL = ROOT / "scripts" / "validators" / "truth_rules.py"
RUNTIME = ROOT / "skill" / "scripts" / "truth_rules.py"


def _code_body(p: Path) -> str:
    """헤더(주석/docstring)를 제외한 코드 본문을 반환.

    두 파일 모두 `from __future__ import annotations`로 코드 본문이
    시작하므로 이 마커를 기준으로 본문을 추출한다. 마커가 없으면
    첫 `def ` 또는 첫 `import `로 폴백한다.
    """
    text = p.read_text(encoding="utf-8")
    marker = "from __future__"
    idx = text.find(marker)
    if idx == -1:
        # 폴백: 첫 'def ' 또는 첫 'import '
        for m in ("\ndef ", "\nimport "):
            idx = text.find(m)
            if idx != -1:
                break
    assert idx != -1, f"코드 본문 시작 마커를 찾지 못함: {p}"
    return text[idx:].strip()


def test_truth_rules_files_exist():
    assert CANONICAL.exists(), f"정본 누락: {CANONICAL}"
    assert RUNTIME.exists(), f"런타임 복사본 누락: {RUNTIME}"


def test_truth_rules_runtime_copy_matches_canonical():
    assert _code_body(CANONICAL) == _code_body(RUNTIME), (
        "skill/scripts/truth_rules.py가 정본 scripts/validators/truth_rules.py와 "
        "다릅니다. 정본 수정 후 복사본을 동기화하세요(진실성 게이트 drift 방지)."
    )
