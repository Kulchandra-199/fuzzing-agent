"""Report command for generating findings summaries."""

import json
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table

from ..models import Finding

console = Console()


def report_command(run_dir: Path, output: Optional[Path] = None) -> None:
    """Generate human-readable report."""
    
    findings_file = run_dir / "findings.json"
    if not findings_file.exists():
        console.print("[red]No findings file found[/red]")
        return
    
    with open(findings_file, "r") as f:
        findings_data = json.load(f)
    
    findings = [Finding(**f) for f in findings_data]
    
    if not findings:
        console.print("[green]No issues found![/green]")
        return
    
    # Display table
    table = Table(title="Fuzzing Findings")
    table.add_column("ID", style="cyan")
    table.add_column("Endpoint", style="magenta")
    table.add_column("Severity", style="red")
    table.add_column("Summary", style="yellow")
    
    for finding in findings:
        table.add_row(
            finding.id[:8],
            finding.endpoint,
            str(finding.severity),
            finding.triage.summary[:50]
        )
    
    console.print(table)
    
    # Generate combined report
    if output:
        report = "# Fuzzing Report\n\n"
        report += f"Total findings: {len(findings)}\n\n"
        
        for finding in findings:
            report += f"## {finding.id}\n"
            report += f"**Endpoint:** {finding.endpoint}\n"
            report += f"**Severity:** {finding.severity}/10\n"
            report += f"**Summary:** {finding.triage.summary}\n\n"
        
        with open(output, "w") as f:
            f.write(report)
        
        console.print(f"[green]Report saved to {output}[/green]")

