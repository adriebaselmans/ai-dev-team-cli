from __future__ import annotations

from pathlib import Path

import questionary

from adt.config import Config
from adt.skeleton import DEFAULT_SKELETON_REPO, is_adt_project, read_metadata
from adt.ui import print_error, print_info, print_success
from adt.commands.create import bootstrap_project


def sync_project(target_dir: Path, *, skeleton_repo: str = DEFAULT_SKELETON_REPO) -> dict[str, object]:
    if not is_adt_project(target_dir):
        raise RuntimeError(f"Not an ADT project: {target_dir}")

    metadata = read_metadata(target_dir) or {}
    project_name = str(metadata.get("name") or target_dir.name)
    target_stack = str(metadata.get("target_stack") or "")

    return bootstrap_project(
        target_dir,
        project_name=project_name,
        project_description=f"{project_name} project",
        target_stack=target_stack,
        skeleton_repo=skeleton_repo,
        init_git=False,
        run_init=False,
        cleanup_legacy=True,
    )


def run_sync(_: Config) -> None:
    target_str = questionary.text("Project path:", default=str(Path.cwd())).ask()
    if not target_str:
        return

    target_dir = Path(target_str).resolve()
    try:
        result = sync_project(target_dir)
    except RuntimeError as exc:
        print_error(str(exc))
        return

    print_success(
        "Synced skeleton "
        f"({result['copied_items']} items from {result['skeleton_version']} @ {result['skeleton_commit']})"
    )
    print_success(f"Updated metadata at {result['metadata_path']}")
    print_info("Review local changes in your current Codex or VS Code Copilot workspace.")
