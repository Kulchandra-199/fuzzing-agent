# Cursor - AI-Powered API Fuzzing Agent

A lightweight, fast MVP of an AI-powered API fuzzing agent that uses **Gemini** for semantic payload generation, triage, and minimization guidance.

## 🚀 Quick Start

### Option 1: Web UI (Recommended)
```bash
# Install dependencies
pip install -r requirements.txt
pip install -e .

# Launch web interface
python run_ui.py
# or
streamlit run streamlit_app.py
```

### Option 2: Command Line
```bash
# Install dependencies
pip install -r requirements.txt
pip install -e .

# Run demo
python demo.py
```

## ✨ Features

- **Web UI** - Beautiful Streamlit interface for easy use
- **CLI Interface** - Full command-line functionality
- **OpenAPI Support** - Ingest OpenAPI 3.x specifications
- **Smart Mutations** - Dumb + Gemini-guided semantic mutations
- **Concurrent Execution** - Rate-limited, async HTTP requests
- **Intelligent Detection** - Finds 5xx errors, stack traces, schema mismatches
- **Payload Minimization** - Delta debugging reduces failing test cases
- **Rich Reports** - JSON findings + Markdown reports with replay commands
- **Safety First** - Allowlist enforcement, destructive method protection

## 🖥️ Web Interface

The Streamlit UI provides:

- **Dashboard** - Overview of all fuzzing runs and findings
- **New Run Wizard** - Upload OpenAPI specs and configure runs
- **Findings Explorer** - Browse, filter, and analyze findings
- **Replay Tools** - Generate curl commands to reproduce issues
- **Settings** - Configure environment and preferences

![UI Screenshot](https://via.placeholder.com/800x400/1f77b4/ffffff?text=Cursor+Fuzzing+Agent+UI)

## 💻 Command Line Usage

```bash
# Initialize a fuzz run
cursor init --spec ./openapi.yml --out ./runs/run-2025-01-16

# Execute the fuzz run (non-destructive by default)
cursor run --run-dir ./runs/run-2025-01-16

# Generate human-readable report
cursor report --run-dir ./runs/run-2025-01-16 --output findings.md

# Replay a specific finding
cursor replay --finding-id <id> --run-dir ./runs/run-2025-01-16
```

## ⚙️ Configuration

### Environment Variables
```bash
# For Gemini integration (optional but recommended)
export GEMINI_API_KEY="your-api-key-here"

# For unsafe mode (allows destructive methods)
export AUTHORIZED_BY="your-name"
```

### Run Configuration
Each run stores configuration in `runs/<run-id>/config.json`:
```json
{
  "allowlist_domains": ["localhost:8000", "staging.example.com"],
  "disable_methods": ["DELETE", "PUT", "PATCH"],
  "rate_limit_rps": 5,
  "concurrency": 10,
  "max_payloads_per_endpoint": 100
}
```

## 🛡️ Safety

- **Allowlist Only** - Only runs against explicitly allowed domains
- **Method Restrictions** - Destructive methods disabled by default
- **Unsafe Mode** - Requires `--unsafe` flag + `AUTHORIZED_BY` env var
- **Audit Logging** - All requests and decisions logged
