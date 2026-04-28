from __future__ import annotations

import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


def _ensure_utf8_stdio() -> None:
    """Best-effort: reconfigure std streams to UTF-8 so Rich glyphs don't crash on cp1252."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


_ensure_utf8_stdio()


def _supports_unicode() -> bool:
    enc = (getattr(sys.stdout, "encoding", "") or "").lower()
    return "utf" in enc


_OK, _WARN, _ERR, _DOT = ("✓", "⚠", "✗", "•") if _supports_unicode() else ("[OK]", "[!]", "[X]", "-")

console = Console()

APP_TITLE = "AI Dev Team"
APP_VERSION = "0.2"


def print_header() -> None:
    title = Text(f"  {APP_TITLE}  ", style="bold white")
    version = Text(f"v{APP_VERSION}", style="dim")
    console.print()
    console.print(Panel(title + version, border_style="bright_cyan", expand=False))
    console.print()


def print_success(msg: str) -> None:
    console.print(f"  [green]{_OK}[/green] {msg}")


def print_warn(msg: str) -> None:
    console.print(f"  [yellow]{_WARN}[/yellow] {msg}")


def print_error(msg: str) -> None:
    console.print(f"  [red]{_ERR}[/red] {msg}")


def print_info(msg: str) -> None:
    console.print(f"  [dim]{_DOT}[/dim] {msg}")


def print_phase_table(phases: list[dict[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("status", width=3)
    table.add_column("phase", min_width=18)
    table.add_column("detail")
    if _supports_unicode():
        icon_map = {"done": "[green]✓[/green]", "active": "[cyan]◑[/cyan]", "pending": "[dim]○[/dim]"}
    else:
        icon_map = {"done": "[green][OK][/green]", "active": "[cyan][..][/cyan]", "pending": "[dim][  ][/dim]"}
    for p in phases:
        icon = icon_map.get(p.get("status", "pending"), icon_map["pending"])
        table.add_row(icon, p.get("name", ""), p.get("detail", ""))
    console.print(table)


def print_project_panel(title: str, rows: list[tuple[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("key", style="bold", min_width=16)
    table.add_column("value")
    for key, value in rows:
        table.add_row(key, value)
    console.print(Panel(table, title=f"[bold]{title}[/bold]", border_style="bright_cyan", expand=False))
