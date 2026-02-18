"""Initialize command for creating new fuzz runs."""

import json
import typer
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..models import RunConfig, RunState
from ..parsers import OpenAPIParser

console = Console()


def init_command(spec_path: Path, output_dir: Path) -> None:
    """Initialize a new fuzz run."""
    
    if not spec_path.exists():
        console.print(f"[red]Error: Spec file {spec_path} does not exist[/red]")
        raise typer.Exit(1)
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        # Parse OpenAPI spec
        task = progress.add_task("Parsing OpenAPI spec...", total=None)
        parser = OpenAPIParser()
        endpoints, base_url = parser.parse(spec_path)
        progress.update(task, description="OpenAPI spec parsed")
        
        # Create default config
        config = RunConfig()
        
        # Create run state
        run_state = RunState(
            config=config,
            endpoints=endpoints
        )
        
        # Save files
        progress.update(task, description="Saving run configuration...")
        
        # Save config
        with open(output_dir / "config.json", "w") as f:
            json.dump(config.model_dump(), f, indent=2)
        
        # Save spec
        with open(output_dir / "spec.json", "w") as f:
            json.dump([ep.model_dump() for ep in endpoints], f, indent=2)
        
        # Save run state
        with open(output_dir / "run_state.json", "w") as f:
            json.dump(run_state.model_dump(), f, indent=2)
        
        # Create subdirectories
        (output_dir / "baseline").mkdir(exist_ok=True)
        (output_dir / "payloads").mkdir(exist_ok=True)
        (output_dir / "findings").mkdir(exist_ok=True)
        
        progress.update(task, description="Run initialized successfully")
    
    console.print(f"[green]✓[/green] Fuzz run initialized in {output_dir}")
    console.print(f"[blue]Found {len(endpoints)} endpoints to fuzz[/blue]")
    console.print(f"[yellow]Run ID: {run_state.run_id}[/yellow]")
