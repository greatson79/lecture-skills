"""Unit tests for md_lint.py."""
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from md_lint import lint


def test_valid_md(tmp_path: Path):
    f = tmp_path / "good.md"
    f.write_text("# Hello\n\nSome content.\n", encoding="utf-8")
    assert lint(f) == []


def test_empty_file(tmp_path: Path):
    f = tmp_path / "empty.md"
    f.write_text("", encoding="utf-8")
    errors = lint(f)
    assert len(errors) == 1
    assert "empty" in errors[0].lower()


def test_broken_link(tmp_path: Path):
    f = tmp_path / "links.md"
    f.write_text("See [here](nonexistent.md) for details.\n", encoding="utf-8")
    errors = lint(f)
    assert any("broken link" in e for e in errors)


def test_valid_external_link(tmp_path: Path):
    f = tmp_path / "ext.md"
    f.write_text("[Google](https://google.com)\n", encoding="utf-8")
    assert lint(f) == []


def test_bad_frontmatter(tmp_path: Path):
    f = tmp_path / "bad_fm.md"
    f.write_text("---\n: invalid yaml [\n---\nContent\n", encoding="utf-8")
    errors = lint(f)
    assert any("frontmatter" in e.lower() or "yaml" in e.lower() for e in errors)


def test_module_readme_missing_keys(tmp_path: Path):
    modules_dir = tmp_path / "skill" / "modules" / "phase-a"
    modules_dir.mkdir(parents=True)
    readme = modules_dir / "README.md"
    readme.write_text("---\nmodule_id: a\n---\n# Phase A\n", encoding="utf-8")
    errors = lint(readme)
    assert any("missing keys" in e for e in errors)


def test_module_readme_valid(tmp_path: Path):
    modules_dir = tmp_path / "skill" / "modules" / "phase-a"
    modules_dir.mkdir(parents=True)
    readme = modules_dir / "README.md"
    readme.write_text(
        "---\nmodule_id: a\nreads_sot: [meta]\nwrites_sot: [design]\n---\n# Phase A\n",
        encoding="utf-8",
    )
    errors = lint(readme)
    assert errors == []


def test_directory_scan(tmp_path: Path):
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    (tmp_path / "b.md").write_text("# B\n", encoding="utf-8")
    assert lint(tmp_path) == []
