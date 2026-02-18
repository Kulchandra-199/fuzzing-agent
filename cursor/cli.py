"""CLI interface for Cursor fuzzing agent."""

import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table

from .commands.init import init_command
from .commands.run import run_command
from .commands.report import report_command
from .commands.replay import replay_command

app = typer.Typer(
    name="cursor",
    help="AI-powered API fuzzing agent using Gemini",
    no_args_is_help=True
)

console = Console()

@app.command()
def init(
    spec: Path = typer.Option(..., "--spec", "-s", help="OpenAPI spec file"),
    out: Path = typer.Option(..., "--out", "-o", help="Output directory for run")
):
    """Initialize a new fuzz run."""
    init_command(spec, out)

@app.command()
def run(
    run_dir: Path = typer.Option(..., "--run-dir", "-d", help="Run directory"),
    unsafe: bool = typer.Option(False, "--unsafe", help="Allow destructive methods")
):
    """Execute the fuzz run."""
    run_command(run_dir, unsafe)

@app.command()
def report(
    run_dir: Path = typer.Option(..., "--run-dir", "-d", help="Run directory"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file")
):
    """Generate human-readable report."""
    report_command(run_dir, output)

@app.command()
def replay(
    finding_id: str = typer.Argument(..., help="Finding ID to replay"),
    run_dir: Path = typer.Option(..., "--run-dir", "-d", help="Run directory")
):
    """Replay a specific finding."""
    replay_command(finding_id, run_dir)

if __name__ == "__main__":
    app()
