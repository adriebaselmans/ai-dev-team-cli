from __future__ import annotations

import json
from pathlib import Path

import pytest

from adt.skeleton import (
    AGENTS_FILE,
    METADATA_RELPATH,
    SKELETON_ROOT,
    CopyReport,
    copy_skeleton,
    is_adt_project,
    read_metadata,
    stamp_metadata,
)


def _make_fake_skeleton(root: Path) -> Path:
    skel = root / "ai-dev-team-core"
    (skel / ".ai-team" / "framework").mkdir(parents=True)
    (skel / ".ai-team" / "runtime").mkdir(parents=True)
    (skel / "phase_artifacts" / "requirements").mkdir(parents=True)
    (skel / "AGENTS.md").write_text("# AGENTS\n", encoding="utf-8")
    (skel / "init.py").write_text("print('init')\n", encoding="utf-8")
    (skel / "VERSION").write_text("3.1.0\n", encoding="utf-8")
    (skel / ".ai-team" / "framework" / "AGENTS.md").write_text("framework agents\n", encoding="utf-8")
    (skel / ".git").mkdir()
    (skel / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return skel


def test_copy_skeleton_skips_git_and_pycache(tmp_path: Path) -> None:
    skel = _make_fake_skeleton(tmp_path)
    target = tmp_path / "project"
    report = copy_skeleton(skel, target)

    assert (target / "AGENTS.md").is_file()
    assert (target / ".ai-team" / "framework" / "AGENTS.md").is_file()
    assert not (target / ".git").exists()
    assert isinstance(report, CopyReport)
    assert report.added and not report.modified and not report.unchanged


def test_copy_skeleton_dry_run_does_not_write(tmp_path: Path) -> None:
    skel = _make_fake_skeleton(tmp_path)
    target = tmp_path / "project"
    report = copy_skeleton(skel, target, dry_run=True)
    assert report.added
    assert not (target / "AGENTS.md").exists()


def test_copy_skeleton_detects_modified_and_unchanged(tmp_path: Path) -> None:
    skel = _make_fake_skeleton(tmp_path)
    target = tmp_path / "project"
    copy_skeleton(skel, target)

    # Modify one file in the project; AGENTS.md will diverge from skeleton.
    (target / "AGENTS.md").write_text("# AGENTS modified\n", encoding="utf-8")

    report = copy_skeleton(skel, target, dry_run=True)
    assert "AGENTS.md" in report.modified
    assert any(p.endswith("VERSION") for p in report.unchanged)


def test_is_adt_project_requires_skeleton_root_and_agents(tmp_path: Path) -> None:
    project = tmp_path / "p"
    project.mkdir()
    assert not is_adt_project(project)

    (project / AGENTS_FILE).write_text("# A\n", encoding="utf-8")
    assert not is_adt_project(project)

    (project / SKELETON_ROOT).mkdir()
    assert is_adt_project(project)


def test_stamp_and_read_metadata_roundtrip(tmp_path: Path) -> None:
    project = tmp_path / "p"
    (project / SKELETON_ROOT).mkdir(parents=True)

    path = stamp_metadata(
        project,
        skeleton_commit="abc123",
        skeleton_version="3.1.0",
        skeleton_ref="release/3.1",
        project_name="demo",
        target_stack="Python",
    )
    assert path == project / METADATA_RELPATH
    data = read_metadata(project)
    assert data is not None
    assert data["skeleton_commit"] == "abc123"
    assert data["skeleton_version"] == "3.1.0"
    assert data["skeleton_ref"] == "release/3.1"
    assert data["name"] == "demo"
    assert data["target_stack"] == "Python"


def test_stamp_metadata_preserves_existing_fields(tmp_path: Path) -> None:
    project = tmp_path / "p"
    meta_path = project / METADATA_RELPATH
    meta_path.parent.mkdir(parents=True)
    meta_path.write_text(json.dumps({"name": "old", "extra": "keepme"}), encoding="utf-8")

    stamp_metadata(
        project,
        skeleton_commit="def",
        skeleton_version="3.2.0",
        skeleton_ref="",
    )
    data = read_metadata(project)
    assert data["name"] == "old"
    assert data["extra"] == "keepme"
    assert data["skeleton_commit"] == "def"
