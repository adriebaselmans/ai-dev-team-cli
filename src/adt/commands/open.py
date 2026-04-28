from __future__ import annotations

from pathlib import Path

import questionary

from adt.agents import launch_agent
from adt.config import AGENT_PRESETS, Config
from adt.commands.status import run_status
from adt.skeleton import is_adt_project, read_metadata
from adt.ui import console, print_error, print_info


RESUME_CHOICES = list(AGENT_PRESETS.keys()) + ["Custom", "Show status only"]


def run_open(cfg: Config) -> None:
    default_dir = str(Path.cwd())
    path_str = questionary.text("Project path:", default=default_dir).ask()
    if not path_str:
        return
    project_dir = Path(path_str).resolve()

    if not is_adt_project(project_dir):
        print_error(f"Not an ADT project: {project_dir}")
        return

    metadata = read_metadata(project_dir) or {}
    version = metadata.get("skeleton_version", "?")
    commit = metadata.get("skeleton_commit", "?")
    print_info(f"Detected skeleton {version} ({commit})")
    console.print()

    run_status(project_dir)
    console.print()

    default_agent = cfg.default_agent if cfg.default_agent in RESUME_CHOICES else RESUME_CHOICES[0]
    action = questionary.select(
        "What would you like to do?",
        choices=RESUME_CHOICES,
        default=default_agent,
    ).ask()
    if action is None or action == "Show status only":
        return

    custom_command = ""
    if action == "Custom":
        custom_command = questionary.text("Custom launch command:").ask() or ""
        if not custom_command:
            print_error("No custom command provided.")
            return

    print_info(f"Launching {action}...")
    console.print()
    launch_agent(action, project_dir, custom_command)
