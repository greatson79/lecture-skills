"""Tests for skill/scripts/nlm_adapter.py — nlm CLI 래퍼 (subprocess 모킹, 실제 CLI 미호출)."""
from pathlib import Path
import sys
from unittest.mock import patch

# skill/scripts 를 sys.path 에 직접 추가해 모듈을 import 한다.
REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "skill" / "scripts"))
from nlm_adapter import create_report, download_report, NlmUnavailable


def test_create_report_invokes_cli():
    with patch("nlm_adapter._run", return_value=(0, "art-1")) as m:
        art = create_report("nb-1")
        assert art == "art-1"
        m.assert_called()


def test_create_report_raises_when_cli_missing():
    with patch("nlm_adapter._run", side_effect=FileNotFoundError):
        try:
            create_report("nb-1")
            assert False, "should have raised"
        except NlmUnavailable:
            assert True


def test_create_report_raises_on_nonzero():
    with patch("nlm_adapter._run", return_value=(1, "boom")):
        try:
            create_report("nb-1")
            assert False
        except NlmUnavailable:
            assert True


def test_download_report_returns_path_on_success():
    with patch("nlm_adapter._run", return_value=(0, "saved")) as m:
        path = download_report("nb-1", "/tmp/x.md")
        assert path == "/tmp/x.md"
        m.assert_called()


def test_download_report_raises_when_cli_missing():
    with patch("nlm_adapter._run", side_effect=FileNotFoundError):
        try:
            download_report("nb-1", "/tmp/x.md")
            assert False, "should have raised"
        except NlmUnavailable:
            assert True


def test_download_report_raises_on_failure():
    with patch("nlm_adapter._run", return_value=(2, "no file")):
        try:
            download_report("nb-1", "/tmp/x.md")
            assert False
        except NlmUnavailable:
            assert True
