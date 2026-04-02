from __future__ import annotations

from pathlib import Path

import questionary

from adt.config import CONFIG_FILE, Config, load_config, save_config
from adt.commands.create import run_create
from adt.commands.open import run_open
from adt.commands.status import run_status
from adt.ui import console, print_header, print_success


MENU_CHOICES = [
    "Create new project",
    "Open existing project",
    "Show project status",
    "Configure",
    "Exit",
]


def _run_configure(cfg: Config) -> Config:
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
    print_success(f"Config updated in {CONFIG_FILE}.")
    return cfg


def main() -> int:
    print_header()
    cfg = load_config()
    if not CONFIG_FILE.is_file():
        save_config(cfg)
        print_success(f"Preferences saved in {CONFIG_FILE}")
        console.print()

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
