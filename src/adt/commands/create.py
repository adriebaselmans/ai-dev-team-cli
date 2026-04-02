from __future__ import annotations

import subprocess
from pathlib import Path

import questionary

from adt.agents import launch_agent
from adt.config import AGENT_PRESETS, Config, save_config
from adt.skeleton import (
    DEFAULT_SKELETON_REPO,
    cloned_latest_skeleton,
    copy_skeleton,
    get_skeleton_commit,
    get_skeleton_version,
    stamp_metadata,
)
from adt.ui import console, print_error, print_success, print_warn


AGENT_CHOICES = list(AGENT_PRESETS.keys()) + ["Custom", "None (setup only)"]


def run_create(cfg: Config) -> None:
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
    target_dir = Path(target_str).resolve()

    target_stack = questionary.text("Target stack (optional, e.g. React + TypeScript):").ask() or ""

    agent_choice = questionary.select(
        "AI agent to launch:",
        choices=AGENT_CHOICES,
        default=cfg.default_agent if cfg.default_agent in AGENT_CHOICES else "Codex",
    ).ask()
    if agent_choice is None:
        return

    custom_command = ""
    if agent_choice == "Custom":
        custom_command = questionary.text("Custom launch command:").ask() or ""
        if not custom_command:
            print_error("No custom command provided.")
            return

    # Create target directory
    target_dir.mkdir(parents=True, exist_ok=True)

    # Git init
    init_git = questionary.confirm("Initialize git repo?", default=True).ask()
    if init_git:
        subprocess.run(["git", "init"], cwd=target_dir, capture_output=True)
        print_success(f"Initialized git repo at {target_dir}")

    # Fetch and copy latest skeleton
    print_success(f"Fetching latest skeleton from {DEFAULT_SKELETON_REPO}")
    try:
        with cloned_latest_skeleton() as skeleton_dir:
            skeleton_commit = get_skeleton_commit(skeleton_dir)
            skeleton_version = get_skeleton_version(skeleton_dir)
            count = copy_skeleton(skeleton_dir, target_dir)
    except RuntimeError as exc:
        print_error(str(exc))
        return

    print_success(f"Copied skeleton ({count} items from {skeleton_version} @ {skeleton_commit})")

    # Stamp metadata
    stamp_metadata(
        target_dir,
        skeleton_commit=skeleton_commit,
        skeleton_version=skeleton_version,
        project_name=project_name,
        skeleton_repo=DEFAULT_SKELETON_REPO,
        target_stack=target_stack,
    )
    print_success("Wrote init-metadata.json")

    # Run init.py if it exists in the target
    init_script = target_dir / "init.py"
    if init_script.is_file():
        print_success("Running init.py")
        result = subprocess.run(
            [
                "python",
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
        if result.returncode == 0:
            print_success("Ran init.py")
        else:
            print_warn(f"init.py exited with code {result.returncode}")
            if result.stderr.strip():
                console.print(f"    [dim]{result.stderr.strip()}[/dim]")

        stamp_metadata(
            target_dir,
            skeleton_commit=skeleton_commit,
            skeleton_version=skeleton_version,
            project_name=project_name,
            skeleton_repo=DEFAULT_SKELETON_REPO,
            target_stack=target_stack,
        )

    # Save agent preference
    if agent_choice not in ("Custom", "None (setup only)"):
        cfg.default_agent = agent_choice
        save_config(cfg)

    # Launch agent
    console.print()
    actual_agent = agent_choice.replace(" (setup only)", "")
    if actual_agent == "None":
        print_success(f"Project ready at {target_dir}")
    else:
        print_success(f"Launching {actual_agent}...")
        console.print()
        launch_agent(actual_agent, target_dir, custom_command)
