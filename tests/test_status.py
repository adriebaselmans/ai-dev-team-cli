from __future__ import annotations

import json
from pathlib import Path

import yaml

from adt.commands.status import inspect_status


def _write_yaml(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


def _write_project(root: Path) -> None:
    (root / "AGENTS.md").write_text("entry", encoding="utf-8")
    (root / ".ai-team" / "framework").mkdir(parents=True, exist_ok=True)
    (root / ".ai-team" / "framework" / "init-metadata.json").write_text(
        json.dumps(
            {
                "name": "Example Product",
                "skeleton_repo": "https://github.com/adriebaselmans/ai-dev-team-core.git",
                "skeleton_commit": "369ec2d",
                "skeleton_version": "1.0.0",
                "target_stack": "Python",
            }
        ),
        encoding="utf-8",
    )
    (root / ".ai-team" / "framework" / "runtime").mkdir(parents=True, exist_ok=True)
    (root / ".ai-team" / "framework" / "runtime" / "state.json").write_text(
        json.dumps(
            {
                "requirements": {"ready": True},
                "design": {"approved_for_build": True},
                "development": {"status": "implemented", "revision": 3},
                "review": {"approved": True},
                "test_results": {"passed": False},
                "dod_review": None,
                "meta": {"current_step": "testing", "completed": False, "terminated": False},
            }
        ),
        encoding="utf-8",
    )
    _write_yaml(
        root / "doc_templates" / "requirements" / "current.yaml",
        {
            "title": "Example Product",
            "user_need": "Need a project",
            "goal": "",
            "in_scope": [],
            "functional_requirements": [],
            "acceptance_criteria": [],
            "definition_of_ready": "Ready.",
        },
    )
    _write_yaml(root / "doc_templates" / "design" / "current.yaml", {"title": "", "design_goal": ""})
    _write_yaml(root / "doc_templates" / "review" / "current.yaml", {"decision": "Approved for testing."})
    _write_yaml(root / "doc_templates" / "dod" / "current.yaml", {"decision": "Not evaluated."})


def test_inspect_status_reports_project_summary(tmp_path: Path) -> None:
    _write_project(tmp_path)

    summary = inspect_status(tmp_path)

    assert summary["project_name"] == "Example Product"
    assert summary["workflow_status"] == "in-progress"
    assert summary["current_step"] == "testing"
    assert summary["artifacts_written"] == 2
    assert summary["artifact_total"] == 4
    assert summary["phases"][0]["status"] == "done"
    assert summary["phases"][2]["detail"] == "revision 3"
    assert summary["phases"][4]["status"] == "active"
