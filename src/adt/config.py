from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


CONFIG_DIR = Path.home() / ".adt"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

AGENT_PRESETS: dict[str, list[str]] = {
    "Codex": ["codex", "--ask-for-approval", "never"],
    "Claude Code": ["claude"],
    "VS Code": ["code", "."],
}


@dataclass
class Config:
    default_agent: str = "Codex"
    custom_agent_command: str = ""

    def agent_command(self, choice: str | None = None) -> list[str]:
        agent = choice or self.default_agent
        if agent == "Custom":
            return self.custom_agent_command.split()
        return list(AGENT_PRESETS.get(agent, AGENT_PRESETS["Codex"]))


def load_config() -> Config:
    if not CONFIG_FILE.is_file():
        return Config()
    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return Config(
        default_agent=str(data.get("default_agent", "Codex")),
        custom_agent_command=str(data.get("custom_agent_command", "")),
    )


def save_config(cfg: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "default_agent": cfg.default_agent,
        "custom_agent_command": cfg.custom_agent_command,
    }
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False)
