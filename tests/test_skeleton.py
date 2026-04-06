from __future__ import annotations

from pathlib import Path

from adt.skeleton import cleanup_legacy_framework_layout, copy_skeleton


def test_copy_skeleton_uses_bootstrap_manifest_only(tmp_path: Path) -> None:
    skeleton_dir = tmp_path / "skeleton"
    target_dir = tmp_path / "project"

    (skeleton_dir / ".ai-team" / "framework" / "runtime").mkdir(parents=True, exist_ok=True)
    (skeleton_dir / ".ai-team" / "framework" / "runtime" / "bootstrap-manifest.yaml").write_text(
        "\n".join(
            [
                "version: 1",
                "include_paths:",
                "  - AGENTS.md",
                "  - .github/agents/",
                "  - .ai-team/framework/",
                "  - doc_templates/",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (skeleton_dir / "AGENTS.md").write_text("entry", encoding="utf-8")
    (skeleton_dir / ".github" / "agents").mkdir(parents=True, exist_ok=True)
    (skeleton_dir / ".github" / "agents" / "coordinator.agent.md").write_text("profile", encoding="utf-8")
    (skeleton_dir / ".ai-team" / "framework" / "AGENTS.md").parent.mkdir(parents=True, exist_ok=True)
    (skeleton_dir / ".ai-team" / "framework" / "AGENTS.md").write_text("framework", encoding="utf-8")
    (skeleton_dir / "doc_templates" / "requirements").mkdir(parents=True, exist_ok=True)
    (skeleton_dir / "doc_templates" / "requirements" / "current.yaml").write_text("title: ''\n", encoding="utf-8")

    (skeleton_dir / ".ai-team" / "tests").mkdir(parents=True, exist_ok=True)
    (skeleton_dir / ".ai-team" / "tests" / "noise.txt").write_text("should not ship", encoding="utf-8")
    (skeleton_dir / "pyproject.toml").write_text("noise", encoding="utf-8")

    copied = copy_skeleton(skeleton_dir, target_dir)

    assert copied == 4
    assert (target_dir / "AGENTS.md").is_file()
    assert (target_dir / ".github" / "agents" / "coordinator.agent.md").is_file()
    assert (target_dir / ".ai-team" / "framework" / "AGENTS.md").is_file()
    assert (target_dir / "doc_templates" / "requirements" / "current.yaml").is_file()
    assert not (target_dir / ".ai-team" / "tests").exists()
    assert not (target_dir / "pyproject.toml").exists()


def test_cleanup_legacy_framework_layout_removes_old_top_level_dirs(tmp_path: Path) -> None:
    project_dir = tmp_path / "project"
    for relative_path in ("framework", "flows", "agents", "team_orchestrator", "state"):
        path = project_dir / relative_path
        path.mkdir(parents=True, exist_ok=True)
        (path / "marker.txt").write_text("legacy", encoding="utf-8")

    removed = cleanup_legacy_framework_layout(project_dir)

    assert removed == ["framework", "flows", "agents", "team_orchestrator", "state"]
    for relative_path in removed:
        assert not (project_dir / relative_path).exists()
