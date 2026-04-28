from __future__ import annotations

import argparse
from pathlib import Path

import questionary

from adt.commands.create import CreateOptions, execute_create, run_create
from adt.commands.open import run_open
from adt.commands.status import run_status
from adt.commands.update import execute_update, run_update
from adt.config import AGENT_PRESETS, CONFIG_FILE, Config, DEFAULT_AGENT, load_config, save_config
from adt.skeleton import DEFAULT_SKELETON_REPO
from adt.ui import console, print_header, print_success


MENU_CHOICES = [
    "Create new project",
    "Open existing project",
    "Update skeleton",
    "Show project status",
    "Configure",
    "Exit",
]

AGENT_CONFIG_CHOICES = list(AGENT_PRESETS.keys()) + ["Custom"]


def _run_configure(cfg: Config) -> Config:
    default_agent = cfg.default_agent if cfg.default_agent in AGENT_CONFIG_CHOICES else DEFAULT_AGENT
    agent = questionary.select(
        "Default AI agent:",
        choices=AGENT_CONFIG_CHOICES,
        default=default_agent,
    ).ask()
    if agent:
        cfg.default_agent = agent
    if agent == "Custom":
        cmd = questionary.text("Custom launch command:", default=cfg.custom_agent_command).ask()
        cfg.custom_agent_command = cmd or ""

    ref = questionary.text(
        "Default skeleton ref (branch/tag, blank = remote default):",
        default=cfg.default_skeleton_ref,
    ).ask()
    if ref is not None:
        cfg.default_skeleton_ref = ref

    save_config(cfg)
    print_success(f"Config updated in {CONFIG_FILE}.")
    return cfg


def _interactive(cfg: Config) -> int:
    print_header()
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
        elif choice == "Update skeleton":
            run_update(cfg)
        elif choice == "Show project status":
            path_str = questionary.text("Project path:", default=str(Path.cwd())).ask()
            if path_str:
                run_status(Path(path_str).resolve())
        elif choice == "Configure":
            cfg = _run_configure(cfg)

        console.print()

    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="adt", description="AI Dev Team CLI")
    sub = parser.add_subparsers(dest="command")

    p_create = sub.add_parser("create", help="Create a new project from the skeleton")
    p_create.add_argument("--name", required=True)
    p_create.add_argument("--description", default="")
    p_create.add_argument("--target", required=True, help="Target directory")
    p_create.add_argument("--stack", default="")
    p_create.add_argument("--agent", default="None (setup only)", help="Agent to launch (or 'None')")
    p_create.add_argument("--custom-command", default="")
    p_create.add_argument("--ref", default="", help="Skeleton ref (branch/tag)")
    p_create.add_argument("--repo", default=DEFAULT_SKELETON_REPO)
    p_create.add_argument("--no-git", action="store_true", help="Do not git init the project")

    p_update = sub.add_parser("update", help="Refresh the skeleton in an existing project")
    p_update.add_argument("--project", default=".", help="Project directory")
    p_update.add_argument("--ref", default="", help="Skeleton ref (branch/tag); blank keeps current")
    p_update.add_argument("--repo", default=DEFAULT_SKELETON_REPO)
    p_update.add_argument("--yes", action="store_true", help="Apply without confirmation")

    p_status = sub.add_parser("status", help="Show project status")
    p_status.add_argument("--project", default=".", help="Project directory")

    sub.add_parser("menu", help="Launch the interactive menu (default)")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    cfg = load_config()

    if args.command in (None, "menu"):
        return _interactive(cfg)

    if args.command == "status":
        run_status(Path(args.project).resolve())
        return 0

    if args.command == "update":
        return execute_update(
            Path(args.project).resolve(),
            ref=args.ref,
            skeleton_repo=args.repo,
            yes=args.yes,
            interactive=False,
        )

    if args.command == "create":
        opts = CreateOptions(
            project_name=args.name,
            project_description=args.description or f"{args.name} project",
            target_dir=Path(args.target).resolve(),
            target_stack=args.stack,
            agent_choice=args.agent,
            custom_command=args.custom_command,
            init_git=not args.no_git,
            skeleton_ref=args.ref,
            skeleton_repo=args.repo,
        )
        return execute_create(cfg, opts)

    parser.print_help()
    return 2
