"""Replay command for replaying findings."""

import json
from pathlib import Path
from rich.console import Console
from rich.syntax import Syntax

from ..models import Finding

console = Console()


def replay_command(finding_id: str, run_dir: Path) -> None:
    """Replay a specific finding."""
    
    findings_file = run_dir / "findings.json"
    if not findings_file.exists():
        console.print("[red]No findings file found[/red]")
        return
    
    with open(findings_file, "r") as f:
        findings_data = json.load(f)
    
    # Find matching finding
    finding_data = None
    for f in findings_data:
        if f["id"].startswith(finding_id):
            finding_data = f
            break
    
    if not finding_data:
        console.print(f"[red]Finding {finding_id} not found[/red]")
        return
    
    finding = Finding(**finding_data)
    
    # Generate curl command
    method = finding.endpoint.split()[0] if ' ' in finding.endpoint else "POST"
    path = finding.endpoint.split()[1] if ' ' in finding.endpoint else finding.endpoint
    payload_json = json.dumps(finding.payload_minimized)
    
    curl_cmd = f"curl -X {method} 'http://localhost:8000{path}' \\\n"
    curl_cmd += f"  -H 'Content-Type: application/json' \\\n"
    curl_cmd += f"  -d '{payload_json}'"
    
    console.print("\n[bold]Replay command:[/bold]")
    syntax = Syntax(curl_cmd, "bash", theme="monokai", line_numbers=False)
    console.print(syntax)
    
    console.print(f"\n[bold]Expected response:[/bold]")
    console.print(f"Status: {finding.response.status}")
    console.print(f"Body preview: {finding.response.body[:200]}")

