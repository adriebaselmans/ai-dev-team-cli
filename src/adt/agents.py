from __future__ import annotations

import subprocess
from pathlib import Path

from adt.config import AGENT_PRESETS


def launch_agent(agent_name: str, project_dir: Path, custom_command: str = "") -> None:
    if agent_name == "None":
        return
    if agent_name == "Custom":
        cmd = custom_command.split()
    else:
        cmd = list(AGENT_PRESETS.get(agent_name, AGENT_PRESETS["Codex"]))

    subprocess.run(cmd, cwd=project_dir)
