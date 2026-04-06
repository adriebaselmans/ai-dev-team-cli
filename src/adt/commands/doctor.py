from __future__ import annotations

from pathlib import Path
from typing import Any

from adt.commands.status import inspect_status
from adt.skeleton import is_adt_project, read_metadata
from adt.ui import console, print_check_table, print_error, print_project_panel


REQUIRED_PATHS = [
    "AGENTS.md",
    ".ai-team/framework/AGENTS.md",
    ".ai-team/flows/software_delivery.yaml",
    ".ai-team/framework/runtime/team.yaml",
    ".ai-team/framework/config/runtimes.yaml",
    ".ai-team/framework/runtime/state.json",
    ".github/agents",
    ".github/skills",
]


def inspect_doctor(project_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, str]] = []

    if is_adt_project(project_dir):
        checks.append({"name": "ADT project markers", "status": "ok", "detail": "Root markers detected."})
    else:
        checks.append({"name": "ADT project markers", "status": "fail", "detail": "Missing AGENTS.md or .ai-team/."})

    for rel_path in REQUIRED_PATHS:
        path = project_dir / rel_path
        checks.append(
            {
                "name": rel_path,
                "status": "ok" if path.exists() else "fail",
                "detail": "present" if path.exists() else "missing",
            }
        )

    metadata = read_metadata(project_dir)
    if metadata is None:
        checks.append(
            {
                "name": ".ai-team/framework/init-metadata.json",
                "status": "warn",
                "detail": "missing; skeleton provenance is unavailable",
            }
        )
    else:
        missing_fields = [
            field
            for field in ("name", "skeleton_repo", "skeleton_commit", "skeleton_version")
            if not metadata.get(field)
        ]
        checks.append(
            {
                "name": ".ai-team/framework/init-metadata.json",
                "status": "ok" if not missing_fields else "warn",
                "detail": "complete" if not missing_fields else "missing: " + ", ".join(missing_fields),
            }
        )

    status_summary = inspect_status(project_dir) if is_adt_project(project_dir) else None
    if status_summary is None:
        checks.append({"name": "Workflow status", "status": "warn", "detail": "Unavailable until project markers exist."})
    elif status_summary["workflow_status"] == "not-started" or status_summary["current_step"] == "-":
        checks.append({"name": "Workflow status", "status": "warn", "detail": "Project is bootstrapped but not started."})
    else:
        checks.append(
            {
                "name": "Workflow status",
                "status": "ok",
                "detail": f"{status_summary['workflow_status']} at step {status_summary['current_step']}",
            }
        )

    failing = sum(1 for check in checks if check["status"] == "fail")
    warnings = sum(1 for check in checks if check["status"] == "warn")
    return {
        "project_name": metadata.get("name", project_dir.name) if metadata else project_dir.name,
        "checks": checks,
        "failing": failing,
        "warnings": warnings,
        "healthy": failing == 0,
    }


def run_doctor(project_dir: Path) -> None:
    if not project_dir.exists():
        print_error(f"Path does not exist: {project_dir}")
        return

    report = inspect_doctor(project_dir)
    print_project_panel(
        report["project_name"],
        [
            ("Path", str(project_dir)),
            ("Failures", str(report["failing"])),
            ("Warnings", str(report["warnings"])),
            ("Healthy", "yes" if report["healthy"] else "no"),
        ],
    )
    console.print()
    print_check_table(report["checks"])
