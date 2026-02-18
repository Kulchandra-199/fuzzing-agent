# Project Files

## Documentation
- `README.md` - Main project documentation
- `INSTALLATION.md` - Installation guide
- `QUICKSTART.md` - Quick start tutorial
- `PROJECT_SUMMARY.md` - Complete project summary with test results
- `FILES.md` - This file (project structure reference)
- `concept.md` - Original MVP specification

## Package Files
- `pyproject.toml` - Modern Python package configuration
- `setup.py` - Package setup script
- `requirements.txt` - Python dependencies
- `.gitignore` - Git ignore rules

## Main Package (`cursor/`)
### Core Modules
- `__init__.py` - Package initialization
- `cli.py` - CLI interface using Typer
- `models.py` - Pydantic data models (Endpoint, Payload, Response, Finding, etc.)
- `parsers.py` - OpenAPI 3.x parser
- `mutators.py` - Dumb mutation engine for payload generation
- `gemini_client.py` - Gemini API integration for semantic mutations and triage
- `executor.py` - Async HTTP executor with rate limiting
- `detector.py` - Response detector for interesting/buggy responses
- `minimizer.py` - Delta debugging (DDMin) payload minimizer
- `safety.py` - Safety checker for allowlist and destructive methods

### Commands (`cursor/commands/`)
- `__init__.py` - Commands package init
- `init.py` - Initialize new fuzz run from OpenAPI spec
- `run.py` - Execute fuzzing with full pipeline
- `report.py` - Generate findings reports
- `replay.py` - Replay findings with curl commands

## Examples (`examples/`)
- `sample_api.yaml` - Sample OpenAPI specification
- `test_server.py` - FastAPI test server with intentional bugs

## Test Files
- `test_components.py` - Component unit tests
- `test_fuzzer.sh` - Full integration test script

## Generated Files (Not in Git)
### Run Outputs (`runs/`)
```
runs/<run-id>/
├── config.json          # Run configuration
├── spec.json           # Parsed OpenAPI spec
├── run_state.json      # Complete run state
├── findings.json       # All findings in JSON
├── baseline/           # Baseline responses
├── payloads/           # Generated payloads (optional)
└── findings/           # Individual finding reports (.md)
    └── <finding-id>.md
```

### Python Build Artifacts
- `venv/` - Virtual environment
- `cursor_fuzzing_agent.egg-info/` - Package metadata
- `__pycache__/` - Python bytecode cache

## File Count Summary
- **Python files**: 15 core modules
- **Documentation**: 6 markdown files
- **Configuration**: 4 files (pyproject.toml, setup.py, requirements.txt, .gitignore)
- **Examples**: 2 files
- **Tests**: 2 files

## Key File Relationships

```
CLI Entry (cli.py)
    │
    ├─> init command ─> parsers.py ─> models.py
    │
    ├─> run command
    │    ├─> safety.py (check allowlist)
    │    ├─> mutators.py (generate payloads)
    │    ├─> gemini_client.py (semantic mutations)
    │    ├─> executor.py (execute requests)
    │    ├─> detector.py (find issues)
    │    ├─> minimizer.py (reduce payloads)
    │    └─> gemini_client.py (triage findings)
    │
    ├─> report command ─> findings.json
    │
    └─> replay command ─> findings.json
```

## Data Flow

1. **Init**: OpenAPI YAML → parsers.py → Endpoint models → run_state.json
2. **Run**: run_state.json → mutators.py + gemini_client.py → Payloads → executor.py → Responses → detector.py → Findings → minimizer.py → Minimized findings → findings.json
3. **Report**: findings.json → Rich table output + Markdown reports
4. **Replay**: findings.json → curl commands

## Adding New Features

### New Mutation Strategy
1. Create new method in `mutators.py`
2. Call from `run.py` in the fuzzing loop

### New Detector Rule
1. Add detection logic in `detector.py`
2. Update `is_interesting()` method

### New CLI Command
1. Create new file in `cursor/commands/`
2. Register in `cursor/cli.py`

### New Response Parser
1. Extend `parsers.py` for different spec formats
2. Update `init.py` to support new format

