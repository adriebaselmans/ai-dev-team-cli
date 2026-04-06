from __future__ import annotations

import json
from pathlib import Path

from adt.commands.doctor import inspect_doctor


def test_inspect_doctor_flags_missing_project_markers(tmp_path: Path) -> None:
    report = inspect_doctor(tmp_path)

    assert report["healthy"] is False
    assert report["failing"] >= 1
    assert any(check["name"] == "ADT project markers" and check["status"] == "fail" for check in report["checks"])


def test_inspect_doctor_reports_bootstrapped_project(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("entry", encoding="utf-8")
    (tmp_path / ".github" / "agents").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".github" / "skills").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".ai-team" / "framework" / "AGENTS.md").parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / ".ai-team" / "framework" / "AGENTS.md").write_text("contract", encoding="utf-8")
    (tmp_path / ".ai-team" / "flows").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".ai-team" / "flows" / "software_delivery.yaml").write_text("name: flow", encoding="utf-8")
    (tmp_path / ".ai-team" / "framework" / "runtime").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".ai-team" / "framework" / "runtime" / "team.yaml").write_text("version: 1", encoding="utf-8")
    (tmp_path / ".ai-team" / "framework" / "runtime" / "state.json").write_text(
        json.dumps({"meta": {"current_step": None, "completed": False, "terminated": False}}),
        encoding="utf-8",
    )
    (tmp_path / ".ai-team" / "framework" / "config").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".ai-team" / "framework" / "config" / "runtimes.yaml").write_text("version: 1", encoding="utf-8")
    (tmp_path / ".ai-team" / "framework" / "init-metadata.json").write_text(
        json.dumps(
            {
                "name": "Example Product",
                "skeleton_repo": "https://github.com/adriebaselmans/ai-dev-team-core.git",
                "skeleton_commit": "369ec2d",
                "skeleton_version": "1.0.0",
            }
        ),
        encoding="utf-8",
    )

    report = inspect_doctor(tmp_path)

    assert report["healthy"] is True
    assert report["warnings"] >= 1
    assert any(check["name"] == "Workflow status" and check["status"] == "warn" for check in report["checks"])
