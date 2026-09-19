#!/usr/bin/env python3
"""nlm_adapter.py — nlm CLI(v0.5.27) 래퍼. 실패 시 NlmUnavailable로 폴백 신호.

NotebookLM 연동(갈래 α) 런타임. nlm CLI 를 subprocess 로 호출해
보고서를 생성/다운로드한다. CLI 미설치(FileNotFoundError) 또는 비0 종료를
모두 NlmUnavailable 로 변환해, 호출측이 ask_question 폴백으로 전환할 수 있게 한다.

실제 CLI 플래그(v0.5.27 확인):
  nlm report create NOTEBOOK_ID --format "Briefing Doc" --confirm
  nlm download report NOTEBOOK_ID --output PATH
'--confirm/-y' 는 비대화식 실행에서 확인 프롬프트로 멈추지 않게 한다.
"""
from __future__ import annotations
import subprocess


class NlmUnavailable(Exception):
    """nlm CLI 미설치 또는 명령 실패 — 호출측은 ask_question 폴백으로 전환."""


def _run(args: list[str]) -> tuple[int, str]:
    """nlm CLI 를 호출하고 (종료코드, 출력) 을 반환한다.

    Raises:
        FileNotFoundError: nlm 실행파일이 PATH 에 없을 때 (호출측이 폴백 처리).
    """
    p = subprocess.run(["nlm", *args], capture_output=True, text=True)
    return p.returncode, (p.stdout or p.stderr).strip()


def create_report(notebook_id: str, fmt: str = "Briefing Doc") -> str:
    """notebook 에서 보고서를 생성하고 CLI 출력(아티팩트 식별자 등)을 반환한다.

    Raises:
        NlmUnavailable: CLI 미설치 또는 비0 종료 시.
    """
    try:
        code, out = _run(["report", "create", notebook_id, "--format", fmt, "--confirm"])
    except FileNotFoundError as e:
        raise NlmUnavailable("nlm CLI not found") from e
    if code != 0:
        raise NlmUnavailable(f"report create failed: {out}")
    return out


def download_report(notebook_id: str, out_path: str) -> str:
    """notebook 의 보고서를 마크다운으로 out_path 에 다운로드한다.

    Raises:
        NlmUnavailable: CLI 미설치 또는 비0 종료 시.
    """
    try:
        code, out = _run(["download", "report", notebook_id, "--output", out_path])
    except FileNotFoundError as e:
        raise NlmUnavailable("nlm CLI not found") from e
    if code != 0:
        raise NlmUnavailable(f"download failed: {out}")
    return out_path
