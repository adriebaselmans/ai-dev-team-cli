from __future__ import annotations

from pathlib import Path

import questionary

from adt.skeleton import (
    DEFAULT_SKELETON_REPO,
    cloned_skeleton,
    copy_skeleton,
    get_skeleton_commit,
    get_skeleton_version,
    is_adt_project,
    read_metadata,
    stamp_metadata,
)
from adt.ui import console, print_error, print_info, print_success, print_warn


def _print_change_summary(report) -> None:
    if report.added:
        console.print(f"  [green]+ {len(report.added)} new[/green]")
        for path in report.added[:20]:
            console.print(f"    [dim]+ {path}[/dim]")
        if len(report.added) > 20:
            console.print(f"    [dim]... and {len(report.added) - 20} more[/dim]")
    if report.modified:
        console.print(f"  [yellow]~ {len(report.modified)} modified[/yellow]")
        for path in report.modified[:20]:
            console.print(f"    [dim]~ {path}[/dim]")
        if len(report.modified) > 20:
            console.print(f"    [dim]... and {len(report.modified) - 20} more[/dim]")
    if not report.added and not report.modified:
        console.print("  [dim]No changes — skeleton already up to date.[/dim]")


def execute_update(
    project_dir: Path,
    *,
    ref: str = "",
    skeleton_repo: str = DEFAULT_SKELETON_REPO,
    yes: bool = False,
    interactive: bool = True,
) -> int:
    if not is_adt_project(project_dir):
        print_error(f"Not an ADT project: {project_dir}")
        return 1

    metadata = read_metadata(project_dir) or {}
    if not ref:
        ref = str(metadata.get("skeleton_ref", "")) or ""

    ref_label = ref or "default"
    print_info(f"Fetching skeleton from {skeleton_repo} ({ref_label})")
    try:
        with cloned_skeleton(skeleton_repo, ref) as skeleton_dir:
            commit = get_skeleton_commit(skeleton_dir)
            version = get_skeleton_version(skeleton_dir)
            preview = copy_skeleton(skeleton_dir, project_dir, dry_run=True)
            console.print()
            console.print(f"  [bold]Update preview:[/bold] {version} ({commit})")
            _print_change_summary(preview)
            console.print()

            if preview.total_changed == 0:
                # Still re-stamp to record the new commit/ref the user is now pinned to.
                stamp_metadata(
                    project_dir,
                    skeleton_commit=commit,
                    skeleton_version=version,
                    skeleton_ref=ref,
                    skeleton_repo=skeleton_repo,
                )
                print_success("Metadata refreshed.")
                return 0

            if not yes:
                if interactive:
                    proceed = questionary.confirm("Apply these changes?", default=True).ask()
                else:
                    print_warn("Re-run with --yes to apply.")
                    return 0
                if not proceed:
                    print_warn("Update cancelled.")
                    return 0

            report = copy_skeleton(skeleton_dir, project_dir, dry_run=False)
    except RuntimeError as exc:
        print_error(str(exc))
        return 1

    stamp_metadata(
        project_dir,
        skeleton_commit=commit,
        skeleton_version=version,
        skeleton_ref=ref,
        skeleton_repo=skeleton_repo,
    )
    print_success(
        f"Updated to {version} ({commit}): "
        f"{len(report.added)} added, {len(report.modified)} modified."
    )
    return 0


def run_update(cfg) -> None:  # used by interactive menu
    default_dir = str(Path.cwd())
    path_str = questionary.text("Project path:", default=default_dir).ask()
    if not path_str:
        return
    project_dir = Path(path_str).resolve()

    metadata = read_metadata(project_dir) or {}
    current_ref = str(metadata.get("skeleton_ref", "") or "")
    ref = questionary.text(
        "Skeleton ref (branch/tag, blank = keep current):",
        default=current_ref,
    ).ask()
    if ref is None:
        return
    execute_update(project_dir, ref=ref or "", interactive=True)
