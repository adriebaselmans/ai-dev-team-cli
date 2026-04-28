from __future__ import annotations

import shlex
import subprocess
from pathlib import Path

from adt.config import AGENT_PRESETS, DEFAULT_AGENT


def resolve_agent_command(agent_name: str, custom_command: str = "") -> list[str]:
    if agent_name == "Custom":
        return shlex.split(custom_command)
    return list(AGENT_PRESETS.get(agent_name, AGENT_PRESETS[DEFAULT_AGENT]))


def launch_agent(agent_name: str, project_dir: Path, custom_command: str = "") -> int:
    if agent_name in ("None", "None (setup only)"):
        return 0
    cmd = resolve_agent_command(agent_name, custom_command)
    if not cmd:
        return 1
    return subprocess.run(cmd, cwd=project_dir).returncode
