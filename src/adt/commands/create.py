from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import questionary

from adt.agents import launch_agent
from adt.config import AGENT_PRESETS, Config, save_config
from adt.skeleton import (
    DEFAULT_SKELETON_REPO,
    cloned_skeleton,
    copy_skeleton,
    get_skeleton_commit,
    get_skeleton_version,
    stamp_metadata,
)
from adt.ui import console, print_error, print_info, print_success, print_warn


AGENT_CHOICES = list(AGENT_PRESETS.keys()) + ["Custom", "None (setup only)"]


@dataclass
class CreateOptions:
    project_name: str
    project_description: str
    target_dir: Path
    target_stack: str = ""
    agent_choice: str = "None (setup only)"
    custom_command: str = ""
    init_git: bool = True
    skeleton_ref: str = ""
    skeleton_repo: str = DEFAULT_SKELETON_REPO


def _prompt_options(cfg: Config) -> CreateOptions | None:
    project_name = questionary.text("Project name:").ask()
    if not project_name:
        return None

    project_description = questionary.text(
        "Project description:",
        default=f"{project_name} project",
    ).ask()
    if not project_description:
        return None

    default_dir = str(Path.cwd() / project_name)
    target_str = questionary.text("Target directory:", default=default_dir).ask()
    if not target_str:
        return None

    target_stack = questionary.text("Target stack (optional, e.g. React + TypeScript):").ask() or ""

    skeleton_ref = questionary.text(
        "Skeleton ref (branch/tag, blank = default):",
        default=cfg.default_skeleton_ref,
    ).ask()
    if skeleton_ref is None:
        return None

    default_agent = cfg.default_agent if cfg.default_agent in AGENT_CHOICES else AGENT_CHOICES[0]
    agent_choice = questionary.select(
        "AI agent to launch:",
        choices=AGENT_CHOICES,
        default=default_agent,
    ).ask()
    if agent_choice is None:
        return None

    custom_command = ""
    if agent_choice == "Custom":
        custom_command = questionary.text("Custom launch command:").ask() or ""
        if not custom_command:
            print_error("No custom command provided.")
            return None

    init_git = questionary.confirm("Initialize git repo?", default=True).ask()

    return CreateOptions(
        project_name=project_name,
        project_description=project_description,
        target_dir=Path(target_str).resolve(),
        target_stack=target_stack,
        agent_choice=agent_choice,
        custom_command=custom_command,
        init_git=bool(init_git),
        skeleton_ref=skeleton_ref or "",
    )


def execute_create(cfg: Config, opts: CreateOptions) -> int:
    opts.target_dir.mkdir(parents=True, exist_ok=True)

    if opts.init_git and not (opts.target_dir / ".git").is_dir():
        subprocess.run(["git", "init"], cwd=opts.target_dir, capture_output=True)
        print_success(f"Initialized git repo at {opts.target_dir}")

    ref_label = opts.skeleton_ref or "default"
    print_info(f"Fetching skeleton from {opts.skeleton_repo} ({ref_label})")
    try:
        with cloned_skeleton(opts.skeleton_repo, opts.skeleton_ref) as skeleton_dir:
            commit = get_skeleton_commit(skeleton_dir)
            version = get_skeleton_version(skeleton_dir)
            report = copy_skeleton(skeleton_dir, opts.target_dir)
    except RuntimeError as exc:
        print_error(str(exc))
        return 1

    print_success(
        f"Copied skeleton {version} ({commit}): "
        f"{len(report.added)} added, {len(report.modified)} modified, "
        f"{len(report.unchanged)} unchanged"
    )

    stamp_metadata(
        opts.target_dir,
        skeleton_commit=commit,
        skeleton_version=version,
        skeleton_ref=opts.skeleton_ref,
        project_name=opts.project_name,
        skeleton_repo=opts.skeleton_repo,
        target_stack=opts.target_stack,
    )
    print_success("Wrote init-metadata.json")

    init_script = opts.target_dir / "init.py"
    if init_script.is_file():
        print_info("Running init.py")
        result = subprocess.run(
            [
                sys.executable,
                str(init_script),
                "--name",
                opts.project_name,
                "--description",
                opts.project_description,
                "--stack",
                opts.target_stack,
            ],
            cwd=opts.target_dir,
        )
        if result.returncode == 0:
            print_success("init.py completed")
        else:
            print_warn(f"init.py exited with code {result.returncode}")
        # Re-stamp because init.py may have rewritten metadata fields.
        stamp_metadata(
            opts.target_dir,
            skeleton_commit=commit,
            skeleton_version=version,
            skeleton_ref=opts.skeleton_ref,
            project_name=opts.project_name,
            skeleton_repo=opts.skeleton_repo,
            target_stack=opts.target_stack,
        )

    if opts.agent_choice not in ("Custom", "None (setup only)"):
        cfg.default_agent = opts.agent_choice
        save_config(cfg)

    actual_agent = opts.agent_choice.replace(" (setup only)", "")
    if actual_agent == "None":
        print_success(f"Project ready at {opts.target_dir}")
        return 0

    console.print()
    print_info(f"Launching {actual_agent}...")
    console.print()
    return launch_agent(actual_agent, opts.target_dir, opts.custom_command)


def run_create(cfg: Config) -> None:
    opts = _prompt_options(cfg)
    if opts is None:
        return
    execute_create(cfg, opts)
