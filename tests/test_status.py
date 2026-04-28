from __future__ import annotations

import json
from pathlib import Path

import yaml

from adt.commands.status import _count_artifacts, _is_artifact_written, _phase_status
from adt.skeleton import ARTIFACTS_DIR, METADATA_RELPATH, SKELETON_ROOT, AGENTS_FILE


def _make_project(root: Path) -> Path:
    project = root / "demo"
    (project / SKELETON_ROOT / "framework").mkdir(parents=True)
    (project / SKELETON_ROOT / "runtime").mkdir(parents=True)
    (project / SKELETON_ROOT / "memory" / "records").mkdir(parents=True)
    (project / AGENTS_FILE).write_text("# A\n", encoding="utf-8")
    (project / METADATA_RELPATH).parent.mkdir(parents=True, exist_ok=True)
    (project / METADATA_RELPATH).write_text(
        json.dumps({"name": "demo", "skeleton_version": "3.1.0", "skeleton_commit": "abc"}),
        encoding="utf-8",
    )
    for name in ("requirements", "design", "review", "dod"):
        (project / ARTIFACTS_DIR / name).mkdir(parents=True)
    return project


def _write_artifact(project: Path, name: str, payload: dict) -> None:
    path = project / ARTIFACTS_DIR / name / "current.yaml"
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")


def test_blank_artifacts_count_as_zero(tmp_path: Path) -> None:
    project = _make_project(tmp_path)
    _write_artifact(project, "requirements", {"status": "Pending.", "title": "", "in_scope": []})
    _write_artifact(project, "design", {"design_goal": "", "interfaces": []})
    _write_artifact(project, "review", {"status": "Pending.", "decision": "Not reviewed."})
    _write_artifact(project, "dod", {"status": "Pending.", "decision": "Not evaluated."})

    written, total = _count_artifacts(project)
    assert (written, total) == (0, 4)


def test_written_artifact_detected_via_status(tmp_path: Path) -> None:
    project = _make_project(tmp_path)
    _write_artifact(project, "requirements", {"status": "Approved.", "title": "X"})
    assert _is_artifact_written(project / ARTIFACTS_DIR / "requirements" / "current.yaml")


def test_written_artifact_detected_via_list_field(tmp_path: Path) -> None:
    project = _make_project(tmp_path)
    _write_artifact(project, "design", {"design_goal": "", "interfaces": ["IFoo"]})
    assert _is_artifact_written(project / ARTIFACTS_DIR / "design" / "current.yaml")


def test_phase_status_uses_predicate_per_phase() -> None:
    state = {
        "requirements": {"ready": True},
        "design": {"approved_for_build": True},
        "development": {"status": "implemented", "revision": "r2"},
        "review": {"approved": False},
        "test_results": None,
        "dod_review": {"approved": True},
    }
    phases = _phase_status(state)
    statuses = {p["name"]: p["status"] for p in phases}
    assert statuses["Requirements"] == "done"
    assert statuses["Architecture"] == "done"
    assert statuses["Development"] == "done"
    assert statuses["Review"] == "active"
    assert statuses["Testing"] == "pending"
    assert statuses["DoD Review"] == "done"

    dev_detail = next(p["detail"] for p in phases if p["name"] == "Development")
    assert dev_detail == "revision r2"
