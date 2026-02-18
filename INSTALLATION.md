# Installation Guide

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## Step-by-Step Installation

### 1. Clone or Navigate to Project

```bash
cd /path/to/fuzzing-agent
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Cursor Package

```bash
pip install -e .
```

### 6. Verify Installation

```bash
cursor --help
```

You should see the CLI help output with all available commands.

## Configuration

### Set Gemini API Key (Optional but Recommended)

For better semantic mutations and triage:

```bash
export GEMINI_API_KEY="your-gemini-api-key-here"
```

Add to your shell profile (~/.bashrc, ~/.zshrc) to persist:

```bash
echo 'export GEMINI_API_KEY="your-key"' >> ~/.zshrc
```

## Quick Test

Run the component tests to verify everything works:

```bash
python test_components.py
```

Expected output:
```
=== Component Testing ===

Testing OpenAPI parser...
✓ Parsed 2 endpoints
...
=== All Tests Passed ===
```

## Run Example Fuzzing Session

### 1. Start Test Server

```bash
python examples/test_server.py
```

### 2. In Another Terminal

```bash
# Activate venv
source venv/bin/activate

# Initialize run
cursor init --spec examples/sample_api.yaml --out ./runs/demo

# Edit config to add localhost to allowlist
# Edit runs/demo/run_state.json:
#   "allowlist_domains": ["localhost:8000"]

# Run fuzzer
cursor run --run-dir ./runs/demo

# View results
cursor report --run-dir ./runs/demo
```

## Troubleshooting

### Import Errors

If you see `ModuleNotFoundError`, ensure:
1. Virtual environment is activated
2. Dependencies are installed: `pip install -r requirements.txt`
3. Package is installed: `pip install -e .`

### "externally-managed-environment" Error

Use a virtual environment instead of system Python:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Permission Errors

On macOS/Linux, ensure scripts are executable:
```bash
chmod +x test_fuzzer.sh
```

### Server Not Running

Before fuzzing, ensure:
1. Test server is running: `python examples/test_server.py`
2. Server is accessible: `curl http://localhost:8000/docs`
3. Allowlist is configured in run config

## Uninstallation

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv

# Remove run outputs
rm -rf runs/
```

## Next Steps

See [QUICKSTART.md](QUICKSTART.md) for detailed usage guide.

