"""Tests for skill/scripts/md_bundle.py — SOT.content → NLM 업로드용 마크다운 추출 검증."""
from pathlib import Path
import sys

# skill/scripts 를 sys.path 에 직접 추가해 모듈을 import 한다.
# (namespace-package 취약점 회피 — repo 루트의 sibling `scripts/` 와 충돌하지 않음)
REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "skill" / "scripts"))
from md_bundle import build_bundle


def test_bundle_includes_content():
    # 스키마와 일치: body 는 불릿 string 배열(type: array, maxItems 7).
    sot = {
        "meta": {"title": "T"},
        "content": {
            "factual_claims": [{"id": "c1", "text": "검증됨", "evidence_id": "ev-001"}],
            "slides": [{"title": "S1", "body": ["불릿1", "불릿2"]}],
        },
    }
    md = build_bundle(sot)
    assert "# T" in md and "S1" in md and "불릿1" in md and "불릿2" in md


def test_bundle_body_list_does_not_crash():
    # 회귀: body 가 list 면 과거 "\n".join(lines) 가 TypeError 로 크래시했다.
    sot = {"meta": {"title": "T"}, "content": {"slides": [{"title": "S1", "body": ["a", "b", "c"]}]}}
    md = build_bundle(sot)
    assert "S1" in md and "a\nb\nc" in md


def test_bundle_body_string_backward_compat():
    # 하위호환: body 가 string 이어도 안전하게 처리한다.
    sot = {"meta": {"title": "T"}, "content": {"slides": [{"title": "S1", "body": "본문"}]}}
    md = build_bundle(sot)
    assert "S1" in md and "본문" in md


def test_bundle_body_empty_or_missing():
    # body 가 빈 list / 빈 string / 누락이어도 KeyError·TypeError 없이 동작한다.
    for body in ([], "", None):
        slide = {"title": "S1"} if body is None else {"title": "S1", "body": body}
        md = build_bundle({"meta": {"title": "T"}, "content": {"slides": [slide]}})
        assert "S1" in md


def test_bundle_defaults_title_when_missing():
    md = build_bundle({})
    assert "# 강의" in md


def test_bundle_safe_with_empty_content():
    # content 자체가 없거나 slides 가 None 이어도 KeyError 없이 동작해야 한다.
    assert "# 강의" in build_bundle({"content": {}})
    assert "# 강의" in build_bundle({"content": {"slides": None}})
    assert "# 강의" in build_bundle({"content": None})


def test_bundle_handles_partial_slides():
    # slide 에 title/body 가 누락되어도 안전해야 한다.
    sot = {"meta": {"title": "X"}, "content": {"slides": [{}, {"title": "only-title"}]}}
    md = build_bundle(sot)
    assert "# X" in md and "only-title" in md
