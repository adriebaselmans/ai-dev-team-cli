from __future__ import annotations

import argparse
from pathlib import Path

from adt import cli


def test_parser_supports_create_update_status_menu() -> None:
    parser = cli._build_parser()
    args = parser.parse_args(["create", "--name", "demo", "--target", "out"])
    assert args.command == "create"
    assert args.name == "demo"
    assert args.target == "out"

    args = parser.parse_args(["update", "--project", ".", "--ref", "release/3.1", "--yes"])
    assert args.command == "update"
    assert args.ref == "release/3.1"
    assert args.yes is True

    args = parser.parse_args(["status", "--project", "/tmp/x"])
    assert args.command == "status"
    assert args.project == "/tmp/x"

    args = parser.parse_args(["menu"])
    assert args.command == "menu"


def test_no_args_invokes_interactive(monkeypatch) -> None:
    called = {}

    def fake_interactive(cfg):
        called["yes"] = True
        return 0

    monkeypatch.setattr(cli, "_interactive", fake_interactive)
    monkeypatch.setattr(cli, "load_config", lambda: cli.Config())
    rc = cli.main([])
    assert rc == 0
    assert called.get("yes") is True
