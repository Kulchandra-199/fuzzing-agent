#!/usr/bin/env python3
"""Demo script showing both CLI and UI usage."""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path

def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def run_command(cmd, description):
    """Run a command and show output."""
    print(f"\n🔄 {description}")
    print(f"Command: {cmd}")
    print("-" * 40)
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("❌ Command timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run the demo."""
    print_header("Cursor API Fuzzing Agent - Demo")
    
    print("""
This demo will show you both CLI and UI usage of the fuzzing agent.

Choose an option:
1. CLI Demo - Run fuzzing from command line
2. UI Demo - Launch web interface
3. Both - Run CLI demo then launch UI
4. Exit
    """)
    
    choice = input("Enter your choice (1-4): ").strip()
    
    if choice == "1":
        cli_demo()
    elif choice == "2":
        ui_demo()
    elif choice == "3":
        cli_demo()
        print("\n" + "="*60)
        input("Press Enter to continue to UI demo...")
        ui_demo()
    elif choice == "4":
        print("👋 Goodbye!")
        return
    else:
        print("❌ Invalid choice")
        return

def cli_demo():
    """Run CLI demo."""
    print_header("CLI Demo")
    
    print("""
This demo will:
1. Start a test server with intentional bugs
2. Initialize a fuzz run
3. Execute fuzzing
4. Show results
    """)
    
    input("Press Enter to start...")
    
    # Start test server
    print("\n🚀 Starting test server...")
    server_process = subprocess.Popen([
        sys.executable, "examples/test_server.py"
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for server to start
    time.sleep(3)
    
    try:
        # Initialize run
        success = run_command(
            "cursor init --spec examples/sample_api.yaml --out ./runs/demo-run",
            "Initializing fuzz run"
        )
        
        if not success:
            print("❌ Failed to initialize run")
            return
        
        # Update config
        print("\n🔧 Updating configuration...")
        config_cmd = '''
cat > ./runs/demo-run/run_state.json << 'EOF'
{
  "run_id": "demo-run-123",
  "config": {
    "allowlist_domains": ["localhost:8000"],
    "disable_methods": ["DELETE", "PUT", "PATCH"],
    "rate_limit_rps": 10,
    "concurrency": 5,
    "max_payloads_per_endpoint": 20,
    "baseline_timeout_ms": 2000,
    "minimize_timeout_ms": 5000,
    "gemini_api_key": null,
    "gemini_model_generation": "gemini-1.5-flash",
    "gemini_model_triage": "gemini-1.5-flash"
  },
  "endpoints": [
    {
      "method": "POST",
      "path": "/users",
      "request_schema": {
        "type": "object",
        "properties": {
          "username": {"type": "string"},
          "email": {"type": "string"},
          "age": {"type": "integer"}
        },
        "required": ["username", "email"]
      },
      "baseline_response": null
    },
    {
      "method": "POST",
      "path": "/orders",
      "request_schema": {
        "type": "object",
        "properties": {
          "user_id": {"type": "integer"},
          "items": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "product_id": {"type": "integer"},
                "quantity": {"type": "integer"}
              }
            }
          },
          "total": {"type": "number"}
        },
        "required": ["user_id", "items"]
      },
      "baseline_response": null
    }
  ],
  "findings": [],
  "created_at": "2025-01-16T00:00:00",
  "status": "initialized"
}
EOF
'''
        subprocess.run(config_cmd, shell=True)
        
        # Run fuzzing
        success = run_command(
            "cursor run --run-dir ./runs/demo-run",
            "Running fuzzing (this may take a moment...)"
        )
        
        if success:
            # Show results
            run_command(
                "cursor report --run-dir ./runs/demo-run",
                "Generating findings report"
            )
            
            # Show a specific finding
            run_command(
                "ls runs/demo-run/findings/ | head -1 | xargs -I {} cursor replay {} --run-dir ./runs/demo-run",
                "Replaying a finding"
            )
        
    finally:
        # Stop server
        print("\n🛑 Stopping test server...")
        server_process.terminate()
        server_process.wait()

def ui_demo():
    """Run UI demo."""
    print_header("UI Demo")
    
    print("""
This will launch the Streamlit web interface where you can:
1. Upload OpenAPI specs
2. Configure fuzzing runs
3. View findings in a nice interface
4. Replay findings with curl commands

The UI will open in your default browser.
    """)
    
    input("Press Enter to launch UI...")
    
    # Check if streamlit is installed
    try:
        import streamlit
    except ImportError:
        print("📦 Installing Streamlit...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit", "pandas"], check=True)
    
    # Launch UI
    print("🚀 Launching Streamlit UI...")
    print("📱 The UI will open in your browser at http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the UI")
    
    try:
        # Open browser
        webbrowser.open("http://localhost:8501")
        
        # Launch streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 UI stopped")
    except Exception as e:
        print(f"❌ Error launching UI: {e}")

if __name__ == "__main__":
    main()
