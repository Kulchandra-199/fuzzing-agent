#!/usr/bin/env python3
"""Launcher script for the Streamlit UI."""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Launch the Streamlit UI."""
    
    # Check if we're in the right directory
    if not Path("streamlit_app.py").exists():
        print("Error: streamlit_app.py not found. Please run from the project root directory.")
        sys.exit(1)
    
    # Check if streamlit is installed
    try:
        import streamlit
    except ImportError:
        print("Streamlit not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit", "pandas"], check=True)
    
    # Launch Streamlit
    print("🚀 Starting Cursor Fuzzing Agent UI...")
    print("📱 Open your browser to http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 UI stopped")
    except subprocess.CalledProcessError as e:
        print(f"Error launching UI: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
