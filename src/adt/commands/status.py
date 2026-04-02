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


def _phase_status(state: dict[str, Any], current_step: str) -> list[dict[str, str]]:
    phases: list[dict[str, str]] = []
    for key, name, check_path in PHASE_MAP:
        val = _resolve(state, check_path)
        section = state.get(key)
        if section is None:
            phases.append({"name": name, "status": "pending", "detail": ""})
        elif val is True or val == "implemented" or val == "ready":
            detail = ""
            if key == "development":
                rev = (section or {}).get("revision", "")
                if rev:
                    detail = f"revision {rev}"
            phases.append({"name": name, "status": "done", "detail": detail})
        else:
            detail = ""
            if key == "development":
                rev = (section or {}).get("revision", "")
                detail = f"revision {rev}" if rev else ""
            phases.append({"name": name, "status": "active", "detail": detail})
    return phases


def _count_memory_records(project_dir: Path) -> int:
    records_dir = project_dir / "framework" / "memory" / "records"
    if not records_dir.is_dir():
        return 0
    return sum(1 for f in records_dir.iterdir() if f.is_file())


def _count_artifacts(project_dir: Path) -> tuple[int, int]:
    total = 0
    written = 0
    for name in ("requirements", "design", "review", "dod"):
        total += 1
        p = project_dir / "doc_templates" / name / "current.yaml"
        if p.is_file() and p.stat().st_size > 10:
            written += 1
    return written, total


def run_status(project_dir: Path) -> None:
    if not is_adt_project(project_dir):
        print_error(f"Not an ADT project: {project_dir}")
        return

    metadata = read_metadata(project_dir) or {}
    state_file = project_dir / "framework" / "runtime" / "state.json"

    state: dict[str, Any] = {}
    if state_file.is_file():
        state = json.loads(state_file.read_text(encoding="utf-8"))

    meta = state.get("meta", {})
    current_step = str(meta.get("current_step") or "–")
    completed = meta.get("completed", False)
    terminated = meta.get("terminated", False)

    art_written, art_total = _count_artifacts(project_dir)
    mem_count = _count_memory_records(project_dir)

    print_project_panel(
        metadata.get("name", project_dir.name),
        [
            ("Skeleton", f"{metadata.get('skeleton_version', '?')} ({metadata.get('skeleton_commit', '?')})"),
            ("Stack", metadata.get("target_stack", "–") or "–"),
            ("Current step", current_step),
            ("Status", "completed" if completed else "terminated" if terminated else "in-progress"),
            ("Artifacts", f"{art_written}/{art_total} written"),
            ("Memory records", str(mem_count)),
        ],
    )

    if state:
        console.print()
        phases = _phase_status(state, current_step)
        print_phase_table(phases)
