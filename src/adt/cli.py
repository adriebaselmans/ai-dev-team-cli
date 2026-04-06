from __future__ import annotations

import argparse
from pathlib import Path

import questionary

from adt.commands.create import bootstrap_project, run_create
from adt.commands.doctor import run_doctor
from adt.commands.status import run_status
from adt.commands.sync import run_sync, sync_project
from adt.config import CONFIG_FILE, Config, load_config, save_config
from adt.skeleton import DEFAULT_SKELETON_REPO
from adt.ui import console, print_header, print_success


MENU_CHOICES = [
    "Bootstrap project",
    "Sync skeleton",
    "Show project status",
    "Doctor project",
    "Configure",
    "Exit",
]


def _run_configure(cfg: Config) -> Config:
    agent = questionary.select(
        "Default launcher (optional convenience only):",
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


def _interactive_menu() -> int:
    print_header()
    cfg = load_config()
    if not CONFIG_FILE.is_file():
        save_config(cfg)
        print_success(f"Preferences saved in {CONFIG_FILE}")
        console.print()

    while True:
        choice = questionary.select("What would you like to do?", choices=MENU_CHOICES).ask()
        if choice is None or choice == "Exit":
            break

        console.print()
        if choice == "Bootstrap project":
            run_create(cfg)
        elif choice == "Sync skeleton":
            run_sync(cfg)
        elif choice == "Show project status":
            path_str = questionary.text("Project path:", default=str(Path.cwd())).ask()
            if path_str:
                run_status(Path(path_str).resolve())
        elif choice == "Doctor project":
            path_str = questionary.text("Project path:", default=str(Path.cwd())).ask()
            if path_str:
                run_doctor(Path(path_str).resolve())
        elif choice == "Configure":
            cfg = _run_configure(cfg)

        console.print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="adt",
        description="Bootstrap, inspect, and maintain repositories built from ai-dev-team-core.",
    )
    sub = parser.add_subparsers(dest="command")

    bootstrap = sub.add_parser("bootstrap", help="Create or initialize a project from the latest core skeleton.")
    bootstrap.add_argument("path", nargs="?", default=".", help="Target project directory.")
    bootstrap.add_argument("--name", help="Project name. Defaults to the target directory name.")
    bootstrap.add_argument("--description", help="Project description.")
    bootstrap.add_argument("--stack", default="", help="Target stack metadata.")
    bootstrap.add_argument("--skeleton-repo", default=None, help="Override the skeleton repository URL.")
    bootstrap.add_argument("--no-git", action="store_true", help="Do not initialize git when the target has no .git directory.")
    bootstrap.add_argument("--no-init", action="store_true", help="No-op compatibility flag retained after the slim runtime migration.")

    sync = sub.add_parser("sync-core", help="Refresh an existing ADT project from the latest core skeleton.")
    sync.add_argument("path", nargs="?", default=".", help="Existing ADT project directory.")
    sync.add_argument("--skeleton-repo", default=None, help="Override the skeleton repository URL.")

    status = sub.add_parser("status", help="Show workflow and artifact status for an ADT project.")
    status.add_argument("path", nargs="?", default=".", help="ADT project directory.")

    doctor = sub.add_parser("doctor", help="Check whether an ADT project is structurally healthy.")
    doctor.add_argument("path", nargs="?", default=".", help="ADT project directory.")

    configure = sub.add_parser("configure", help="Update local CLI preferences.")
    configure.add_argument("--default-agent", choices=["Codex", "Claude Code", "VS Code", "Custom"])
    configure.add_argument("--custom-command", default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        return _interactive_menu()

    if args.command == "bootstrap":
        target_dir = Path(args.path).resolve()
        project_name = args.name or target_dir.name
        project_description = args.description or f"{project_name} project"
        result = bootstrap_project(
            target_dir,
            project_name=project_name,
            project_description=project_description,
            target_stack=args.stack,
            skeleton_repo=args.skeleton_repo or DEFAULT_SKELETON_REPO,
            init_git=not args.no_git,
            run_init=False,
        )
        print_success(
            f"Bootstrapped {target_dir} from {result['skeleton_version']} @ {result['skeleton_commit']}"
        )
        return 0

    if args.command == "sync-core":
        result = sync_project(Path(args.path).resolve(), skeleton_repo=args.skeleton_repo or DEFAULT_SKELETON_REPO)
        print_success(
            f"Synced {args.path} to {result['skeleton_version']} @ {result['skeleton_commit']}"
        )
        return 0

    if args.command == "status":
        run_status(Path(args.path).resolve())
        return 0

    if args.command == "doctor":
        run_doctor(Path(args.path).resolve())
        return 0

    if args.command == "configure":
        cfg = load_config()
        if args.default_agent:
            cfg.default_agent = args.default_agent
        if args.custom_command is not None:
            cfg.custom_agent_command = args.custom_command
        save_config(cfg)
        print_success(f"Config updated in {CONFIG_FILE}.")
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2
