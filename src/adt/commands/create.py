from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import questionary

from adt.config import Config
from adt.skeleton import (
    DEFAULT_SKELETON_REPO,
    cloned_latest_skeleton,
    copy_skeleton,
    get_skeleton_commit,
    get_skeleton_version,
    stamp_metadata,
)
from adt.ui import console, print_error, print_info, print_success, print_warn


def bootstrap_project(
    target_dir: Path,
    *,
    project_name: str,
    project_description: str,
    target_stack: str = "",
    skeleton_repo: str = DEFAULT_SKELETON_REPO,
    init_git: bool = True,
    run_init: bool = True,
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

    metadata_path = stamp_metadata(
        target_dir,
        skeleton_commit=skeleton_commit,
        skeleton_version=skeleton_version,
        project_name=project_name,
        skeleton_repo=skeleton_repo,
        target_stack=target_stack,
    )

    init_ran = False
    init_returncode: int | None = None
    init_script = target_dir / "init.py"
    if run_init and init_script.is_file():
        init_ran = True
        init_result = subprocess.run(
            [
                sys.executable,
                str(init_script),
                "--name",
                project_name,
                "--description",
                project_description,
                "--stack",
                target_stack,
            ],
            cwd=target_dir,
            capture_output=True,
            text=True,
        )
        init_returncode = init_result.returncode
        stamp_metadata(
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
        "init_ran": init_ran,
        "init_returncode": init_returncode,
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
    run_init = bool(questionary.confirm("Run init.py after bootstrap?", default=True).ask())

    try:
        result = bootstrap_project(
            Path(target_str).resolve(),
            project_name=project_name,
            project_description=project_description,
            target_stack=target_stack,
            init_git=init_git,
            run_init=run_init,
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

    if result["init_ran"]:
        if result["init_returncode"] == 0:
            print_success("Ran init.py")
        else:
            print_warn(f"init.py exited with code {result['init_returncode']}")

    console.print()
    print_success(f"Project ready at {result['target_dir']}")
    print_info("Open the project in your Codex or VS Code Copilot workspace.")
