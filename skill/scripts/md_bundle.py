#!/usr/bin/env python3
"""md_bundle.py — SOT.content를 NLM 업로드용 마크다운으로 추출 (docx 업로드 불가 대응).

NotebookLM 은 docx 업로드를 지원하지 않으므로, SOT 의 content 를
순수 마크다운으로 펼쳐 텍스트/URL 소스로 업로드할 수 있게 한다.
빈 content / 누락 slides / 부분 slide 에도 KeyError 없이 안전하게 동작한다.
"""
from __future__ import annotations


def build_bundle(sot: dict) -> str:
    """SOT dict 에서 제목 + 슬라이드 본문을 마크다운 문자열로 추출한다.

    Args:
        sot: meta.title / content.slides 를 담은 SOT dict (필드 누락 허용).

    Returns:
        업로드용 마크다운 문자열. 제목이 없으면 "강의"로 폴백.
    """
    sot = sot or {}
    title = (sot.get("meta") or {}).get("title") or "강의"
    lines = [f"# {title}", ""]

    content = sot.get("content") or {}
    for slide in (content.get("slides") or []):
        slide = slide or {}
        lines.append(f"## {slide.get('title', '')}")
        # 스키마상 body 는 불릿 string 배열(type: array). 하위호환으로 string·누락도 허용.
        body = slide.get("body") or []
        if isinstance(body, list):
            lines.append("\n".join(str(x) for x in body))
        else:
            lines.append(str(body))
        lines.append("")

    return "\n".join(lines)
