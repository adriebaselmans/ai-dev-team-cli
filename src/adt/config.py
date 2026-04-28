from __future__ import annotations

import shlex
from dataclasses import dataclass
from pathlib import Path

import yaml


CONFIG_DIR = Path.home() / ".adt"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

# Built-in agent launchers. Keys are user-facing labels; values are argv lists.
AGENT_PRESETS: dict[str, list[str]] = {
    "Claude Code": ["claude"],
    "Copilot CLI": ["copilot"],
    "VS Code": ["code", "."],
}

DEFAULT_AGENT = "Claude Code"


@dataclass
class Config:
    default_agent: str = DEFAULT_AGENT
    custom_agent_command: str = ""
    default_skeleton_ref: str = ""

    def agent_command(self, choice: str | None = None) -> list[str]:
        agent = choice or self.default_agent
        if agent == "Custom":
            return shlex.split(self.custom_agent_command)
        return list(AGENT_PRESETS.get(agent, AGENT_PRESETS[DEFAULT_AGENT]))


def load_config() -> Config:
    if not CONFIG_FILE.is_file():
        return Config()
    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    agent = str(data.get("default_agent", DEFAULT_AGENT))
    if agent not in AGENT_PRESETS and agent != "Custom":
        agent = DEFAULT_AGENT
    return Config(
        default_agent=agent,
        custom_agent_command=str(data.get("custom_agent_command", "")),
        default_skeleton_ref=str(data.get("default_skeleton_ref", "")),
    )


def save_config(cfg: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "default_agent": cfg.default_agent,
        "custom_agent_command": cfg.custom_agent_command,
        "default_skeleton_ref": cfg.default_skeleton_ref,
    }
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False)
