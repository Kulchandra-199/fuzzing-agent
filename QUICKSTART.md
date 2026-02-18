# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
pip install -e .
```

2. Set up Gemini API key (optional, but recommended):
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

## Running the Fuzzer

### Step 1: Start the Test Server

In one terminal, start the test server:

```bash
python examples/test_server.py
```

This will start a FastAPI server on `http://localhost:8000` with intentional bugs.

### Step 2: Initialize a Fuzz Run

In another terminal, initialize a fuzzing session:

```bash
cursor init --spec examples/sample_api.yaml --out ./runs/test-run-1
```

### Step 3: Configure the Run

Edit `./runs/test-run-1/config.json` to add localhost to allowlist:

```json
{
  "allowlist_domains": ["localhost:8000"],
  "disable_methods": ["DELETE", "PUT", "PATCH"],
  "rate_limit_rps": 5,
  "concurrency": 10,
  "max_payloads_per_endpoint": 100
}
```

### Step 4: Run the Fuzzer

```bash
cursor run --run-dir ./runs/test-run-1
```

The fuzzer will:
- Generate mutated payloads using dumb mutations and Gemini (if available)
- Execute them against the test server
- Detect interesting responses (errors, stack traces, etc.)
- Minimize failing payloads
- Triage findings using Gemini (if available)

### Step 5: View Results

Generate a report:

```bash
cursor report --run-dir ./runs/test-run-1 --output report.md
```

View findings in the terminal (table format):

```bash
cursor report --run-dir ./runs/test-run-1
```

### Step 6: Replay a Finding

```bash
cursor replay <finding-id> --run-dir ./runs/test-run-1
```

This will show you the curl command to reproduce the issue.

## Understanding the Output

The fuzzer creates:

- `runs/<run-id>/config.json` - Run configuration
- `runs/<run-id>/spec.json` - Parsed OpenAPI spec
- `runs/<run-id>/findings.json` - All findings in JSON format
- `runs/<run-id>/findings/<id>.md` - Individual finding reports

## Safety Features

1. **Allowlist**: Only runs against domains in the allowlist
2. **Disabled methods**: DELETE, PUT, PATCH disabled by default
3. **Unsafe mode**: Use `--unsafe` flag with `AUTHORIZED_BY` env var for destructive tests

Example:
```bash
export AUTHORIZED_BY="security-team"
cursor run --run-dir ./runs/test-run-1 --unsafe
```

## Tips

- Start with a small `max_payloads_per_endpoint` (e.g., 20) for faster testing
- Use Gemini API for better semantic mutations and triage
- Review findings in `findings/<id>.md` for detailed reports
- The minimizer reduces payloads to the smallest form that still triggers the bug

