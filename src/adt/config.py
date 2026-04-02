from __future__ import annotations

from dataclasses import dataclass, field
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
    skeleton_path: str = ""
    default_agent: str = "Codex"
    custom_agent_command: str = ""

    def skeleton_dir(self) -> Path:
        return Path(self.skeleton_path)

    def is_valid(self) -> bool:
        d = self.skeleton_dir()
        return d.is_dir() and (d / "AGENTS.md").is_file() and (d / "framework").is_dir()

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
        skeleton_path=str(data.get("skeleton_path", "")),
        default_agent=str(data.get("default_agent", "Codex")),
        custom_agent_command=str(data.get("custom_agent_command", "")),
    )


def save_config(cfg: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "skeleton_path": cfg.skeleton_path,
        "default_agent": cfg.default_agent,
        "custom_agent_command": cfg.custom_agent_command,
    }
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False)
