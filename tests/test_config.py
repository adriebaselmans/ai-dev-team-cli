from __future__ import annotations

from pathlib import Path

import pytest

from adt.agents import resolve_agent_command
from adt.config import CONFIG_FILE, DEFAULT_AGENT, Config, load_config, save_config


@pytest.fixture()
def isolated_config(tmp_path, monkeypatch):
    cfg_file = tmp_path / "config.yaml"
    monkeypatch.setattr("adt.config.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("adt.config.CONFIG_FILE", cfg_file)
    return cfg_file


def test_default_config_uses_claude_code(isolated_config: Path) -> None:
    cfg = load_config()
    assert cfg.default_agent == DEFAULT_AGENT == "Claude Code"
    assert cfg.custom_agent_command == ""
    assert cfg.default_skeleton_ref == ""


def test_save_and_load_roundtrip(isolated_config: Path) -> None:
    cfg = Config(
        default_agent="VS Code",
        custom_agent_command="myagent --flag value",
        default_skeleton_ref="release/3.1",
    )
    save_config(cfg)
    loaded = load_config()
    assert loaded.default_agent == "VS Code"
    assert loaded.custom_agent_command == "myagent --flag value"
    assert loaded.default_skeleton_ref == "release/3.1"


def test_unknown_agent_falls_back_to_default(isolated_config: Path) -> None:
    isolated_config.write_text("default_agent: Codex\n", encoding="utf-8")
    cfg = load_config()
    assert cfg.default_agent == DEFAULT_AGENT


def test_resolve_custom_command_uses_shlex() -> None:
    argv = resolve_agent_command("Custom", 'mytool --path "C:\\Some Folder\\bin" --flag')
    assert argv[0] == "mytool"
    assert "C:\\Some Folder\\bin" in argv


def test_resolve_known_agent_returns_preset() -> None:
    assert resolve_agent_command("VS Code") == ["code", "."]
    assert resolve_agent_command("Claude Code") == ["claude"]
    assert resolve_agent_command("Copilot CLI") == ["copilot"]


def test_codex_is_no_longer_offered() -> None:
    from adt.config import AGENT_PRESETS

    assert "Codex" not in AGENT_PRESETS
