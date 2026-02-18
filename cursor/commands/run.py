"""Run command for executing fuzz tests."""

import json
import asyncio
import os
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from datetime import datetime

from ..models import RunConfig, RunState, Endpoint, Finding, Response
from ..mutators import DumbMutator
from ..gemini_client import GeminiClient
from ..executor import HTTPExecutor
from ..detector import ResponseDetector
from ..minimizer import DDMinimizer
from ..safety import SafetyChecker

console = Console()


def run_command(run_dir: Path, unsafe: bool = False) -> None:
    """Execute the fuzz run."""
    
    # Load run state
    with open(run_dir / "run_state.json", "r") as f:
        run_state = RunState(**json.load(f))
    
    # Safety check
    safety = SafetyChecker(run_state.config, unsafe)
    if not safety.check():
        console.print("[red]Safety check failed![/red]")
        return
    
    # Run async fuzzing
    asyncio.run(fuzz_run(run_dir, run_state, unsafe, callback=None))


async def fuzz_run(run_dir: Path, run_state: RunState, unsafe: bool, callback=None):
    """Main fuzzing logic."""
    
    config = run_state.config
    findings = []
    
    # Initialize components
    mutator = DumbMutator()
    detector = ResponseDetector()
    executor = HTTPExecutor(
        rate_limit_rps=config.rate_limit_rps,
        concurrency=config.concurrency,
        timeout=config.baseline_timeout_ms // 1000,
        callback=callback
    )
    minimizer = DDMinimizer()
    
    # Initialize Gemini if API key available
    gemini = None
    if config.gemini_api_key or os.environ.get("GEMINI_API_KEY"):
        try:
            gemini = GeminiClient(
                api_key=config.gemini_api_key,
                model_generation=config.gemini_model_generation,
                model_triage=config.gemini_model_triage
            )
        except Exception as e:
            console.print(f"[yellow]Gemini not available: {e}[/yellow]")
    
    # Get base URL from spec or config
    base_url = "http://localhost:8000"
    if config.allowlist_domains:
        base_url = f"http://{config.allowlist_domains[0]}"
    
    # Try to extract base URL from the spec file
    try:
        spec_file = run_dir / "spec.yaml"
        if not spec_file.exists():
            spec_file = run_dir / "spec.json"
        
        if spec_file.exists():
            from ..parsers import OpenAPIParser
            parser = OpenAPIParser()
            _, spec_base_url = parser.parse(spec_file)
            if spec_base_url and spec_base_url != "http://localhost:8000":
                base_url = spec_base_url
                console.print(f"[blue]Using base URL from spec: {base_url}[/blue]")
    except Exception as e:
        console.print(f"[yellow]Could not extract base URL from spec: {e}[/yellow]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console
    ) as progress:
        
        task = progress.add_task("Fuzzing endpoints...", total=len(run_state.endpoints))
        
        for endpoint in run_state.endpoints:
            # Skip disabled methods
            if endpoint.method in config.disable_methods:
                progress.update(task, advance=1, description=f"Skipping {endpoint.method} {endpoint.path} (disabled)")
                continue
            
            progress.update(task, description=f"Fuzzing {endpoint.method} {endpoint.path}")
            
            # Generate payloads
            payloads = mutator.mutate(endpoint, count=min(50, config.max_payloads_per_endpoint))
            
            # Add Gemini payloads if available
            if gemini and len(payloads) < config.max_payloads_per_endpoint:
                gemini_payloads = gemini.generate_payloads(
                    endpoint, 
                    count=config.max_payloads_per_endpoint - len(payloads)
                )
                payloads.extend(gemini_payloads)
            
            # Execute payloads
            responses = await executor.execute_payloads(endpoint, payloads, base_url)
            
            # Detect interesting responses
            for i, response in enumerate(responses):
                if detector.is_interesting(response):
                    payload_data = payloads[i].data
                    
                    # Minimize payload
                    minimized = await minimizer.minimize(
                        payload_data,
                        endpoint,
                        executor,
                        base_url,
                        lambda r: detector.is_interesting(r)
                    )
                    
                    # Triage with Gemini
                    triage = None
                    if gemini:
                        triage = gemini.triage_finding(endpoint, minimized, response)
                    else:
                        from ..models import Triage
                        triage = Triage(
                            summary=f"Interesting response: {response.status}",
                            severity=5 if response.status >= 500 else 3,
                            next_tests=["Manual investigation required"]
                        )
                    
                    # Create finding
                    finding = Finding(
                        endpoint=f"{endpoint.method} {endpoint.path}",
                        payload_minimized=minimized,
                        response=response,
                        severity=triage.severity,
                        triage=triage
                    )
                    findings.append(finding)
                    
                    console.print(f"[red]✗[/red] Found issue: {triage.summary[:80]}")
            
            progress.update(task, advance=1)
    
    # Save findings
    with open(run_dir / "findings.json", "w") as f:
        json.dump([f.model_dump() for f in findings], f, indent=2)
    
    # Save individual reports
    for finding in findings:
        report_path = run_dir / "findings" / f"{finding.id}.md"
        with open(report_path, "w") as f:
            f.write(generate_finding_report(finding))
    
    # Update run state
    run_state.findings = findings
    run_state.status = "completed"
    with open(run_dir / "run_state.json", "w") as f:
        json.dump(run_state.model_dump(), f, indent=2)
    
    console.print(f"\n[green]✓[/green] Fuzzing complete! Found {len(findings)} issues")


def generate_finding_report(finding: Finding) -> str:
    """Generate Markdown report for a finding."""
    
    return f"""# Finding: {finding.id}
Endpoint: {finding.endpoint}
Severity: {finding.severity}/10

## Minimized payload
```json
{json.dumps(finding.payload_minimized, indent=2)}
```

## Response

Status: {finding.response.status}
Latency: {finding.response.latency_ms:.2f}ms

```
{finding.response.body[:1000]}
```

## Triage summary

{finding.triage.summary}

## Next tests

{chr(10).join(f"* {test}" for test in finding.triage.next_tests)}

## Replay

```bash
curl -X POST '{finding.endpoint}' -H 'Content-Type: application/json' -d '{json.dumps(finding.payload_minimized)}'
```
"""

