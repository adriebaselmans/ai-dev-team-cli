from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from adt.skeleton import (
    ARTIFACTS_DIR,
    MEMORY_RECORDS_DIR,
    STATE_RELPATH,
    is_adt_project,
    read_metadata,
)
from adt.ui import console, print_error, print_phase_table, print_project_panel


# (state_key, label, "done" predicate)
PHASE_MAP: list[tuple[str, str, str]] = [
    ("requirements", "Requirements", "ready"),
    ("design", "Architecture", "approved_for_build"),
    ("development", "Development", "status_implemented"),
    ("review", "Review", "approved"),
    ("test_results", "Testing", "passed"),
    ("dod_review", "DoD Review", "approved"),
]


def _is_done(section: dict[str, Any] | None, predicate: str) -> bool:
    if not section:
        return False
    if predicate == "ready":
        return bool(section.get("ready"))
    if predicate == "approved_for_build":
        return bool(section.get("approved_for_build"))
    if predicate == "status_implemented":
        return str(section.get("status", "")).lower() == "implemented"
    if predicate == "approved":
        return bool(section.get("approved"))
    if predicate == "passed":
        return bool(section.get("passed"))
    return False


def _phase_status(state: dict[str, Any]) -> list[dict[str, str]]:
    phases: list[dict[str, str]] = []
    for key, name, predicate in PHASE_MAP:
        section = state.get(key)
        if section is None:
            phases.append({"name": name, "status": "pending", "detail": ""})
            continue
        detail = ""
        if key == "development":
            rev = (section or {}).get("revision", "")
            if rev:
                detail = f"revision {rev}"
        status = "done" if _is_done(section, predicate) else "active"
        phases.append({"name": name, "status": status, "detail": detail})
    return phases


def _count_memory_records(project_dir: Path) -> int:
    records_dir = project_dir / MEMORY_RECORDS_DIR
    if not records_dir.is_dir():
        return 0
    return sum(1 for f in records_dir.rglob("*") if f.is_file())


_BLANK_STATUS_MARKERS = {"pending.", "not ready.", "not reviewed.", "not evaluated."}


def _is_artifact_written(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return False
    if not isinstance(data, dict):
        return False
    status = str(data.get("status", "")).strip().lower()
    decision = str(data.get("decision", "")).strip().lower()
    if status and status not in _BLANK_STATUS_MARKERS:
        return True
    if decision and decision not in _BLANK_STATUS_MARKERS:
        return True
    # design has no status field; treat as written when design_goal is non-empty.
    design_goal = str(data.get("design_goal", "")).strip()
    if design_goal:
        return True
    # Any list field with content also counts.
    for value in data.values():
        if isinstance(value, list) and value:
            return True
    return False


def _count_artifacts(project_dir: Path) -> tuple[int, int]:
    written = 0
    names = ("requirements", "design", "review", "dod")
    for name in names:
        if _is_artifact_written(project_dir / ARTIFACTS_DIR / name / "current.yaml"):
            written += 1
    return written, len(names)


def run_status(project_dir: Path) -> None:
    if not is_adt_project(project_dir):
        print_error(f"Not an ADT project: {project_dir}")
        return

    metadata = read_metadata(project_dir) or {}
    state_file = project_dir / STATE_RELPATH

    state: dict[str, Any] = {}
    if state_file.is_file():
        try:
            state = json.loads(state_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            state = {}

    meta = state.get("meta", {}) if isinstance(state, dict) else {}
    current_step = str(meta.get("current_step") or "–")
    completed = bool(meta.get("completed", False))
    terminated = bool(meta.get("terminated", False))

    art_written, art_total = _count_artifacts(project_dir)
    mem_count = _count_memory_records(project_dir)

    ref = metadata.get("skeleton_ref", "") or "default"
    print_project_panel(
        metadata.get("name", project_dir.name),
        [
            ("Skeleton", f"{metadata.get('skeleton_version', '?')} ({metadata.get('skeleton_commit', '?')})"),
            ("Ref", str(ref)),
            ("Stack", metadata.get("target_stack", "–") or "–"),
            ("Current step", current_step),
            ("Status", "completed" if completed else "terminated" if terminated else "in-progress"),
            ("Artifacts", f"{art_written}/{art_total} written"),
            ("Memory records", str(mem_count)),
        ],
    )

    if state:
        console.print()
        print_phase_table(_phase_status(state))
