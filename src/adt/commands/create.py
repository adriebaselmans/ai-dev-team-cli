from __future__ import annotations

from pathlib import Path

import questionary

from adt.config import Config
from adt.skeleton import (
    DEFAULT_SKELETON_REPO,
    cleanup_legacy_framework_layout,
    cloned_latest_skeleton,
    copy_skeleton,
    get_skeleton_commit,
    get_skeleton_version,
    stamp_metadata,
)
from adt.ui import console, print_error, print_info, print_success


def bootstrap_project(
    target_dir: Path,
    *,
    project_name: str,
    project_description: str,
    target_stack: str = "",
    skeleton_repo: str = DEFAULT_SKELETON_REPO,
    init_git: bool = True,
    run_init: bool = True,
    cleanup_legacy: bool = False,
) -> dict[str, object]:
    target_dir.mkdir(parents=True, exist_ok=True)

    git_initialized = False
    if init_git and not (target_dir / ".git").exists():
        result = subprocess.run(["git", "init"], cwd=target_dir, capture_output=True, text=True)
        git_initialized = result.returncode == 0

    with cloned_latest_skeleton(skeleton_repo) as skeleton_dir:
        skeleton_commit = get_skeleton_commit(skeleton_dir)
        skeleton_version = get_skeleton_version(skeleton_dir)
        copied = copy_skeleton(skeleton_dir, target_dir)

    removed_legacy_paths = cleanup_legacy_framework_layout(target_dir) if cleanup_legacy else []

    metadata_path = stamp_metadata(
        target_dir,
        skeleton_commit=skeleton_commit,
        skeleton_version=skeleton_version,
        project_name=project_name,
        skeleton_repo=skeleton_repo,
        target_stack=target_stack,
    )

    return {
        "target_dir": str(target_dir),
        "project_name": project_name,
        "copied_items": copied,
        "skeleton_repo": skeleton_repo,
        "skeleton_commit": skeleton_commit,
        "skeleton_version": skeleton_version,
        "metadata_path": str(metadata_path),
        "git_initialized": git_initialized,
        "init_ran": False,
        "init_returncode": None,
        "removed_legacy_paths": removed_legacy_paths,
    }


def run_create(_: Config) -> None:
    project_name = questionary.text("Project name:").ask()
    if not project_name:
        return

    project_description = questionary.text(
        "Project description:",
        default=f"{project_name} project",
    ).ask()
    if not project_description:
        return

    default_dir = str(Path.cwd() / project_name)
    target_str = questionary.text("Target directory:", default=default_dir).ask()
    if not target_str:
        return

    target_stack = questionary.text("Target stack (optional, e.g. React + TypeScript):").ask() or ""
    init_git = bool(questionary.confirm("Initialize git repo?", default=True).ask())
    try:
        result = bootstrap_project(
            Path(target_str).resolve(),
            project_name=project_name,
            project_description=project_description,
            target_stack=target_stack,
            init_git=init_git,
            run_init=False,
        )
    except RuntimeError as exc:
        print_error(str(exc))
        return

    if result["git_initialized"]:
        print_success(f"Initialized git repo at {result['target_dir']}")
    print_success(
        "Copied skeleton "
        f"({result['copied_items']} items from {result['skeleton_version']} @ {result['skeleton_commit']})"
    )
    print_success(f"Wrote metadata to {result['metadata_path']}")

    if result["removed_legacy_paths"]:
        print_info("Removed legacy framework paths: " + ", ".join(result["removed_legacy_paths"]))

    console.print()
    print_success(f"Project ready at {result['target_dir']}")
    print_info("Open the project in your Codex or VS Code Copilot workspace.")
