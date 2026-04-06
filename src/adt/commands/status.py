from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from adt.skeleton import is_adt_project, read_metadata
from adt.ui import console, print_error, print_phase_table, print_project_panel


PHASE_MAP = [
    ("requirements", "Requirements", "requirements.ready"),
    ("design", "Architecture", "design.approved_for_build"),
    ("development", "Development", "development.status"),
    ("review", "Review", "review.approved"),
    ("test_results", "Testing", "test_results.passed"),
    ("dod_review", "DoD Review", "dod_review.approved"),
]


def _resolve(state: dict[str, Any], dotpath: str) -> Any:
    current: Any = state
    for seg in dotpath.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(seg)
    return current


def _load_state(project_dir: Path) -> dict[str, Any]:
    state_file = project_dir / ".ai-team" / "framework" / "runtime" / "state.json"
    if not state_file.is_file():
        return {}
    return json.loads(state_file.read_text(encoding="utf-8"))


def _artifact_is_written(project_dir: Path, name: str) -> bool:
    path = project_dir / "doc_templates" / name / "current.yaml"
    if not path.is_file():
        return False
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if name == "requirements":
        return bool(
            payload.get("title")
            or payload.get("user_need")
            or payload.get("goal")
            or payload.get("in_scope")
            or payload.get("functional_requirements")
            or payload.get("acceptance_criteria")
            or payload.get("definition_of_ready") not in {"", "Not ready."}
        )
    if name == "design":
        return any(bool(payload.get(key)) for key in payload)
    if name == "review":
        return payload.get("decision") not in {"", "Not reviewed."}
    if name == "dod":
        return payload.get("decision") not in {"", "Not evaluated."}
    return bool(payload)


def _count_memory_records(project_dir: Path) -> int:
    records_dir = project_dir / ".ai-team" / "framework" / "memory" / "records"
    if not records_dir.is_dir():
        return 0
    return sum(1 for file in records_dir.iterdir() if file.is_file())


def _count_artifacts(project_dir: Path) -> tuple[int, int]:
    names = ("requirements", "design", "review", "dod")
    written = sum(1 for name in names if _artifact_is_written(project_dir, name))
    return written, len(names)


def _phase_status(state: dict[str, Any]) -> list[dict[str, str]]:
    phases: list[dict[str, str]] = []
    for key, name, check_path in PHASE_MAP:
        section = state.get(key)
        value = _resolve(state, check_path)
        if section is None:
            phases.append({"name": name, "status": "pending", "detail": ""})
            continue

        if value is True or value in {"implemented", "ready"}:
            detail = ""
            if key == "development":
                revision = (section or {}).get("revision")
                if revision:
                    detail = f"revision {revision}"
            phases.append({"name": name, "status": "done", "detail": detail})
            continue

        detail = ""
        if isinstance(section, dict):
            detail = str(section.get("status") or section.get("decision") or "")
        phases.append({"name": name, "status": "active", "detail": detail})
    return phases


def inspect_status(project_dir: Path) -> dict[str, Any]:
    metadata = read_metadata(project_dir) or {}
    state = _load_state(project_dir)
    meta = state.get("meta", {}) if isinstance(state, dict) else {}
    artifacts_written, artifact_total = _count_artifacts(project_dir)

    if not state:
        current_step = "-"
        workflow_status = "not-started"
    else:
        current_step = str(meta.get("current_step") or "-")
        completed = bool(meta.get("completed", False))
        terminated = bool(meta.get("terminated", False))
        workflow_status = "completed" if completed else "terminated" if terminated else "in-progress"

    return {
        "project_name": metadata.get("name", project_dir.name),
        "skeleton_version": metadata.get("skeleton_version", "?"),
        "skeleton_commit": metadata.get("skeleton_commit", "?"),
        "target_stack": metadata.get("target_stack", "-") or "-",
        "current_step": current_step,
        "workflow_status": workflow_status,
        "artifacts_written": artifacts_written,
        "artifact_total": artifact_total,
        "memory_records": _count_memory_records(project_dir),
        "phases": _phase_status(state) if state else [],
    }


def run_status(project_dir: Path) -> None:
    if not is_adt_project(project_dir):
        print_error(f"Not an ADT project: {project_dir}")
        return

    summary = inspect_status(project_dir)
    print_project_panel(
        summary["project_name"],
        [
            ("Skeleton", f"{summary['skeleton_version']} ({summary['skeleton_commit']})"),
            ("Stack", str(summary["target_stack"])),
            ("Current step", str(summary["current_step"])),
            ("Status", str(summary["workflow_status"])),
            ("Artifacts", f"{summary['artifacts_written']}/{summary['artifact_total']} written"),
            ("Memory records", str(summary["memory_records"])),
        ],
    )

    if summary["phases"]:
        console.print()
        print_phase_table(summary["phases"])
