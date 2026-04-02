from __future__ import annotations

import sys
from pathlib import Path

import questionary

from adt.config import Config, load_config, save_config
from adt.commands.create import run_create
from adt.commands.open import run_open
from adt.commands.status import run_status
from adt.ui import console, print_error, print_header, print_success


MENU_CHOICES = [
    "Create new project",
    "Open existing project",
    "Show project status",
    "Configure",
    "Exit",
]


def _ensure_config(cfg: Config) -> Config:
    if cfg.is_valid():
        return cfg

    console.print("  [yellow]First-run setup[/yellow]: point to your local ai-dev-team-core clone.\n")
    skeleton_path = questionary.text(
        "Path to ai-dev-team-core:",
        default=str(cfg.skeleton_path or ""),
    ).ask()
    if not skeleton_path:
        print_error("Skeleton path is required.")
        sys.exit(1)

    cfg.skeleton_path = skeleton_path
    if not cfg.is_valid():
        print_error(f"Invalid skeleton: {skeleton_path} (missing AGENTS.md or framework/)")
        sys.exit(1)

    save_config(cfg)
    print_success(f"Config saved to {cfg.skeleton_dir()}")
    console.print()
    return cfg


def _run_configure(cfg: Config) -> Config:
    skeleton_path = questionary.text(
        "Path to ai-dev-team-core:",
        default=cfg.skeleton_path,
    ).ask()
    if skeleton_path:
        cfg.skeleton_path = skeleton_path

    agent = questionary.select(
        "Default AI agent:",
        choices=["Codex", "Claude Code", "VS Code", "Custom"],
        default=cfg.default_agent,
    ).ask()
    if agent:
        cfg.default_agent = agent
    if agent == "Custom":
        cmd = questionary.text("Custom launch command:", default=cfg.custom_agent_command).ask()
        cfg.custom_agent_command = cmd or ""

    save_config(cfg)
    print_success("Config updated.")
    return cfg


def main() -> int:
    print_header()
    cfg = load_config()
    cfg = _ensure_config(cfg)

    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=MENU_CHOICES,
        ).ask()

        if choice is None or choice == "Exit":
            break

        console.print()

        if choice == "Create new project":
            run_create(cfg)
        elif choice == "Open existing project":
            run_open(cfg)
        elif choice == "Show project status":
            path_str = questionary.text("Project path:", default=str(Path.cwd())).ask()
            if path_str:
                run_status(Path(path_str).resolve())
        elif choice == "Configure":
            cfg = _run_configure(cfg)

        console.print()

    return 0
