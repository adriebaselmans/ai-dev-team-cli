from __future__ import annotations

from adt.cli import build_parser


def test_parser_supports_repo_lifecycle_commands() -> None:
    parser = build_parser()

    bootstrap = parser.parse_args(["bootstrap", "C:\\work\\demo", "--name", "Demo"])
    sync = parser.parse_args(["sync-core", "C:\\work\\demo"])
    doctor = parser.parse_args(["doctor", "C:\\work\\demo"])

    assert bootstrap.command == "bootstrap"
    assert bootstrap.name == "Demo"
    assert sync.command == "sync-core"
    assert doctor.command == "doctor"
