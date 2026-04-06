from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()

APP_TITLE = "AI Dev Team"
APP_VERSION = "0.2.0"


def print_header() -> None:
    title = Text(f"  {APP_TITLE}  ", style="bold white")
    version = Text(f"v{APP_VERSION}", style="dim")
    console.print()
    console.print(Panel(title + version, border_style="bright_cyan", expand=False))
    console.print()


def print_success(msg: str) -> None:
    console.print(f"  [green][OK][/green] {msg}")


def print_warn(msg: str) -> None:
    console.print(f"  [yellow][WARN][/yellow] {msg}")


def print_error(msg: str) -> None:
    console.print(f"  [red][ERR][/red] {msg}")


def print_info(msg: str) -> None:
    console.print(f"  [dim]-[/dim] {msg}")


def print_phase_table(phases: list[dict[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("status", width=8)
    table.add_column("phase", min_width=18)
    table.add_column("detail")
    for phase in phases:
        icon = {
            "done": "[green][OK][/green]",
            "active": "[cyan][..][/cyan]",
            "pending": "[dim][--][/dim]",
        }.get(phase.get("status", "pending"), "[dim][--][/dim]")
        table.add_row(icon, phase.get("name", ""), phase.get("detail", ""))
    console.print(table)


def print_project_panel(title: str, rows: list[tuple[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("key", style="bold", min_width=16)
    table.add_column("value")
    for key, value in rows:
        table.add_row(key, value)
    console.print(Panel(table, title=f"[bold]{title}[/bold]", border_style="bright_cyan", expand=False))


def print_check_table(checks: list[dict[str, str]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("status", width=8)
    table.add_column("check", min_width=20)
    table.add_column("detail")
    for check in checks:
        icon = {
            "ok": "[green][OK][/green]",
            "warn": "[yellow][WARN][/yellow]",
            "fail": "[red][FAIL][/red]",
        }.get(check.get("status", "warn"), "[yellow][WARN][/yellow]")
        table.add_row(icon, check.get("name", ""), check.get("detail", ""))
    console.print(table)
