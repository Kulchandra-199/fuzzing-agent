#!/bin/bash
# Test script for the fuzzer

set -e

echo "=== Cursor API Fuzzing Agent Test ==="
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version

# Install dependencies
echo ""
echo "2. Installing dependencies..."
pip install -q -r requirements.txt
pip install -q -e .

# Start test server in background
echo ""
echo "3. Starting test server..."
python3 examples/test_server.py &
SERVER_PID=$!
sleep 3

# Initialize fuzz run
echo ""
echo "4. Initializing fuzz run..."
cursor init --spec examples/sample_api.yaml --out ./runs/test-run

# Update config with localhost allowlist
echo ""
echo "5. Updating config..."
cat > ./runs/test-run/config.json << 'EOF'
{
  "allowlist_domains": ["localhost:8000"],
  "disable_methods": ["DELETE", "PUT", "PATCH"],
  "rate_limit_rps": 10,
  "concurrency": 5,
  "max_payloads_per_endpoint": 50,
  "baseline_timeout_ms": 2000,
  "minimize_timeout_ms": 5000,
  "gemini_api_key": null,
  "gemini_model_generation": "gemini-1.5-flash",
  "gemini_model_triage": "gemini-1.5-flash"
}
EOF

# Run fuzzer
echo ""
echo "6. Running fuzzer..."
cursor run --run-dir ./runs/test-run

# Generate report
echo ""
echo "7. Generating report..."
cursor report --run-dir ./runs/test-run

# Kill test server
echo ""
echo "8. Cleaning up..."
kill $SERVER_PID 2>/dev/null || true

echo ""
echo "=== Test Complete ==="
echo "Check ./runs/test-run/findings/ for detailed reports"

