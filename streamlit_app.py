"""Streamlit UI for Cursor API Fuzzing Agent."""

import streamlit as st
import json
import subprocess
import os
import tempfile
from pathlib import Path
import pandas as pd
from datetime import datetime
import time

# Set page config
st.set_page_config(
    page_title="Cursor - API Fuzzing Agent",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
    .finding-card {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f8f9fa;
    }
    .severity-high {
        background-color: #f8d7da;
        border-color: #f5c6cb;
    }
    .severity-medium {
        background-color: #fff3cd;
        border-color: #ffeaa7;
    }
    .severity-low {
        background-color: #d1ecf1;
        border-color: #bee5eb;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'runs' not in st.session_state:
    st.session_state.runs = []
if 'current_run' not in st.session_state:
    st.session_state.current_run = None
if 'findings' not in st.session_state:
    st.session_state.findings = []
if 'live_api_calls' not in st.session_state:
    st.session_state.live_api_calls = []

# Clear old API calls on app start
if st.session_state.live_api_calls:
    st.session_state.live_api_calls = []

def api_callback(call_data):
    """Callback function to receive API call updates."""
    if 'live_api_calls' not in st.session_state:
        st.session_state.live_api_calls = []
    
    st.session_state.live_api_calls.append(call_data)
    
    # Keep only last 100 calls to prevent memory issues
    if len(st.session_state.live_api_calls) > 100:
        st.session_state.live_api_calls = st.session_state.live_api_calls[-100:]

def run_cli_command(command, cwd=None):
    """Run a CLI command and return output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=300  # 5 minute timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)

def load_runs():
    """Load existing runs from the runs directory."""
    runs_dir = Path("runs")
    if not runs_dir.exists():
        return []
    
    runs = []
    for run_dir in runs_dir.iterdir():
        if run_dir.is_dir():
            run_state_file = run_dir / "run_state.json"
            if run_state_file.exists():
                try:
                    with open(run_state_file, 'r') as f:
                        run_data = json.load(f)
                    runs.append({
                        'id': run_data['run_id'],
                        'name': run_dir.name,
                        'path': str(run_dir),
                        'created_at': run_data.get('created_at', 'Unknown'),
                        'status': run_data.get('status', 'unknown'),
                        'endpoint_count': len(run_data.get('endpoints', [])),
                        'finding_count': len(run_data.get('findings', []))
                    })
                except Exception as e:
                    st.error(f"Error loading run {run_dir.name}: {e}")
    
    return sorted(runs, key=lambda x: x['created_at'], reverse=True)

def load_findings(run_path):
    """Load findings from a run directory."""
    findings_file = Path(run_path) / "findings.json"
    if not findings_file.exists():
        return []
    
    try:
        with open(findings_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading findings: {e}")
        return []

def main():
    # Header
    st.markdown('<h1 class="main-header">🔍 Cursor - API Fuzzing Agent</h1>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("Navigation")
    
    # Initialize page in session state
    if 'page' not in st.session_state:
        st.session_state.page = "🏠 Dashboard"
    
    page = st.sidebar.selectbox(
        "Choose a page",
        ["🏠 Dashboard", "🚀 New Run", "📊 Findings", "⚙️ Settings"],
        index=["🏠 Dashboard", "🚀 New Run", "📊 Findings", "⚙️ Settings"].index(st.session_state.page)
    )
    
    # Update session state if page changed
    if page != st.session_state.page:
        st.session_state.page = page
    
    # Load runs
    runs = load_runs()
    st.session_state.runs = runs
    
    if st.session_state.page == "🏠 Dashboard":
        show_dashboard()
    elif st.session_state.page == "🚀 New Run":
        show_new_run()
    elif st.session_state.page == "📊 Findings":
        show_findings()
    elif st.session_state.page == "⚙️ Settings":
        show_settings()

def show_dashboard():
    """Show the main dashboard."""
    st.header("Dashboard")
    
    # Stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Runs", len(st.session_state.runs))
    
    with col2:
        total_findings = sum(run['finding_count'] for run in st.session_state.runs)
        st.metric("Total Findings", total_findings)
    
    with col3:
        active_runs = len([r for r in st.session_state.runs if r['status'] == 'running'])
        st.metric("Active Runs", active_runs)
    
    with col4:
        completed_runs = len([r for r in st.session_state.runs if r['status'] == 'completed'])
        st.metric("Completed Runs", completed_runs)
    
    # Recent runs
    st.subheader("Recent Runs")
    if st.session_state.runs:
        df = pd.DataFrame(st.session_state.runs)
        df['created_at'] = pd.to_datetime(df['created_at'], format='ISO8601').dt.strftime('%Y-%m-%d %H:%M')
        
        # Display runs in a nice format
        for _, run in df.iterrows():
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1])
                
                with col1:
                    st.write(f"**{run['name']}**")
                    st.caption(f"Created: {run['created_at']}")
                
                with col2:
                    status_color = "🟢" if run['status'] == 'completed' else "🟡" if run['status'] == 'running' else "🔴"
                    st.write(f"{status_color} {run['status'].title()}")
                
                with col3:
                    st.write(f"📡 {run['endpoint_count']} endpoints")
                
                with col4:
                    st.write(f"🐛 {run['finding_count']} findings")
                
                with col5:
                    if st.button("View", key=f"view_{run['id']}"):
                        st.session_state.current_run = run['id']
                        # Switch to findings page
                        st.session_state.page = "📊 Findings"
                        st.rerun()
    else:
        st.info("No runs found. Create a new run to get started!")

def show_new_run():
    """Show the new run creation page."""
    st.header("Create New Fuzz Run")
    
    # Step 1: Upload OpenAPI spec
    st.subheader("Step 1: Upload OpenAPI Specification")
    
    uploaded_file = st.file_uploader(
        "Choose an OpenAPI YAML/JSON file",
        type=['yaml', 'yml', 'json'],
        help="Upload your OpenAPI 3.x specification file"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        # Parse and display spec info
        try:
            if uploaded_file.name.endswith(('.yaml', '.yml')):
                import yaml
                with open(tmp_file_path, 'r') as f:
                    spec_data = yaml.safe_load(f)
            else:
                with open(tmp_file_path, 'r') as f:
                    spec_data = json.load(f)
            
            st.success("✅ OpenAPI spec loaded successfully!")
            
            # Display spec info
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Title:** {spec_data.get('info', {}).get('title', 'Unknown')}")
                st.write(f"**Version:** {spec_data.get('info', {}).get('version', 'Unknown')}")
                
                # Show base URL from spec
                servers = spec_data.get('servers', [])
                if servers:
                    base_url = servers[0].get('url', 'Not specified')
                    st.write(f"**Base URL:** {base_url}")
                else:
                    st.write("**Base URL:** Not specified (will use localhost:8000)")
            
            with col2:
                paths = spec_data.get('paths', {})
                st.write(f"**Endpoints:** {len(paths)}")
                
                # Show endpoints
                if paths:
                    st.write("**Available endpoints:**")
                    for path, methods in paths.items():
                        for method in methods.keys():
                            if method.upper() in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']:
                                st.code(f"{method.upper()} {path}")
            
            # Step 2: Configuration
            st.subheader("Step 2: Configuration")
            
            # Show warning if base URL is not localhost
            servers = spec_data.get('servers', [])
            if servers:
                base_url = servers[0].get('url', '')
                if base_url and 'localhost' not in base_url and '127.0.0.1' not in base_url:
                    st.warning(f"⚠️ **Warning:** The spec specifies a remote URL ({base_url}). Make sure this server is running and accessible, or the fuzzer will get connection errors.")
            
            col1, col2 = st.columns(2)
            
            with col1:
                run_name = st.text_input(
                    "Run Name",
                    value=f"run-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                    help="Name for this fuzzing run"
                )
                
                # Extract domain from spec's base URL
                spec_domain = "localhost:8000"
                if servers:
                    base_url = servers[0].get('url', '')
                    if base_url:
                        try:
                            from urllib.parse import urlparse
                            parsed = urlparse(base_url)
                            if parsed.hostname:
                                port = parsed.port or (443 if parsed.scheme == 'https' else 80)
                                spec_domain = f"{parsed.hostname}:{port}"
                        except:
                            pass
                
                allowlist_domains = st.text_area(
                    "Allowed Domains",
                    value=f"{spec_domain}\nlocalhost:8000\nstaging.example.com",
                    help="One domain per line. Only these domains will be fuzzed.",
                    height=100
                )
                
                max_payloads = st.number_input(
                    "Max Payloads per Endpoint",
                    min_value=1,
                    max_value=1000,
                    value=50,
                    help="Maximum number of payloads to generate per endpoint"
                )
            
            with col2:
                rate_limit = st.number_input(
                    "Rate Limit (RPS)",
                    min_value=1,
                    max_value=100,
                    value=5,
                    help="Requests per second"
                )
                
                concurrency = st.number_input(
                    "Concurrency",
                    min_value=1,
                    max_value=50,
                    value=10,
                    help="Number of concurrent requests"
                )
                
                gemini_key = st.text_input(
                    "Gemini API Key (Optional)",
                    type="password",
                    help="For better semantic mutations and triage"
                )
            
            # Disabled methods
            st.subheader("Safety Settings")
            disabled_methods = st.multiselect(
                "Disabled HTTP Methods",
                options=["DELETE", "PUT", "PATCH", "HEAD", "OPTIONS"],
                default=["DELETE", "PUT", "PATCH"],
                help="These methods will be skipped during fuzzing"
            )
            
        except Exception as e:
            st.error(f"❌ Error parsing OpenAPI spec: {str(e)}")
            # Clean up temp file
            try:
                os.unlink(tmp_file_path)
            except:
                pass
        
        # Step 3: Create and run
        st.subheader("Step 3: Create and Run")
        
        # Live API Calls Monitor
        st.subheader("🔴 Live API Calls")
        
        # Read API calls from log file
        api_calls = []
        try:
            log_file = Path("api_calls.log")
            if log_file.exists():
                with open(log_file, 'r') as f:
                    for line in f:
                        try:
                            api_calls.append(json.loads(line.strip()))
                        except json.JSONDecodeError:
                            continue
        except Exception:
            pass
        
        if api_calls:
            # Create columns for the live monitor
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # Show recent API calls
                recent_calls = api_calls[-10:]  # Last 10 calls
                for call in reversed(recent_calls):
                    timestamp = datetime.fromtimestamp(call['timestamp']).strftime('%H:%M:%S')
                    
                    if call['type'] == 'request_start':
                        st.info(f"🔄 [{timestamp}] {call['method']} {call['url']}")
                    elif call['type'] == 'response_success':
                        status_color = "🟢" if call['status'] < 400 else "🟡" if call['status'] < 500 else "🔴"
                        st.success(f"{status_color} [{timestamp}] {call['method']} {call['url']} → {call['status']} ({call['latency_ms']:.1f}ms)")
                    elif call['type'] == 'response_error':
                        st.error(f"❌ [{timestamp}] {call['method']} {call['url']} → ERROR: {call['error']}")
            
            with col2:
                st.metric("Total Calls", len(api_calls))
                if st.button("Clear Log"):
                    log_file = Path("api_calls.log")
                    if log_file.exists():
                        log_file.unlink()
                    st.rerun()
        else:
            st.info("No API calls logged yet. Start a fuzzing run to see live API calls!")
        
        if st.button("🚀 Create and Start Fuzzing", type="primary"):
            try:
                with st.spinner("Creating fuzz run..."):
                    # Create run directory
                    runs_dir = Path("runs")
                    runs_dir.mkdir(exist_ok=True)
                    run_dir = runs_dir / run_name
                    run_dir.mkdir(exist_ok=True)
                    
                    # Copy spec file to run directory
                    spec_file = run_dir / "spec.yaml"
                    with open(spec_file, 'wb') as f:
                        f.write(uploaded_file.getvalue())
                    
                    # Initialize run
                    cmd = f"cursor init --spec {spec_file} --out {run_dir}"
                    returncode, stdout, stderr = run_cli_command(cmd)
                    
                    if returncode == 0:
                        st.success("✅ Run initialized successfully!")
                        
                        # Update configuration
                        config = {
                            "allowlist_domains": [d.strip() for d in allowlist_domains.split('\n') if d.strip()],
                            "disable_methods": disabled_methods,
                            "rate_limit_rps": rate_limit,
                            "concurrency": concurrency,
                            "max_payloads_per_endpoint": max_payloads,
                            "baseline_timeout_ms": 2000,
                            "minimize_timeout_ms": 5000,
                            "gemini_api_key": gemini_key if gemini_key else None,
                            "gemini_model_generation": "gemini-2.0-flash-exp",
                            "gemini_model_triage": "gemini-2.0-flash-exp"
                        }
                        
                        # Update run state
                        run_state_file = run_dir / "run_state.json"
                        with open(run_state_file, 'r') as f:
                            run_state = json.load(f)
                        
                        run_state['config'] = config
                        
                        with open(run_state_file, 'w') as f:
                            json.dump(run_state, f, indent=2)
                        
                        # Start fuzzing
                        st.info("Starting fuzzing process...")
                        
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        cmd = f"cursor run --run-dir {run_dir}"
                        returncode, stdout, stderr = run_cli_command(cmd)
                        
                        if returncode == 0:
                            st.success("🎉 Fuzzing completed successfully!")
                            st.session_state.current_run = run_name
                            st.rerun()
                        else:
                            st.error(f"❌ Fuzzing failed: {stderr}")
                    else:
                        st.error(f"❌ Failed to initialize run: {stderr}")
            except Exception as e:
                st.error(f"❌ Error creating run: {str(e)}")
            finally:
                # Clean up temp file
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass
    
    else:
        st.info("👆 Please upload an OpenAPI specification file to get started")

def show_findings():
    """Show findings page."""
    st.header("Findings")
    
    if not st.session_state.runs:
        st.info("No runs available. Create a new run first.")
        return
    
    # Select run
    run_options = {f"{run['name']} ({run['finding_count']} findings)": run for run in st.session_state.runs}
    
    # Auto-select run if coming from dashboard
    default_index = 0
    if st.session_state.current_run:
        for i, run in enumerate(st.session_state.runs):
            if run['id'] == st.session_state.current_run:
                default_index = i
                break
    
    selected_run_name = st.selectbox(
        "Select a run to view findings:", 
        list(run_options.keys()),
        index=default_index
    )
    
    # Clear current_run after using it
    if st.session_state.current_run:
        st.session_state.current_run = None
    
    if selected_run_name:
        selected_run = run_options[selected_run_name]
        findings = load_findings(selected_run['path'])
        
        if findings:
            st.subheader(f"Findings from {selected_run['name']}")
            
            # Filters
            col1, col2, col3 = st.columns(3)
            
            with col1:
                severity_filter = st.selectbox(
                    "Filter by Severity",
                    ["All"] + list(set(str(f['severity']) for f in findings))
                )
            
            with col2:
                endpoint_filter = st.selectbox(
                    "Filter by Endpoint",
                    ["All"] + list(set(f['endpoint'] for f in findings))
                )
            
            with col3:
                search_term = st.text_input("Search in findings", placeholder="Enter search term...")
            
            # Filter findings
            filtered_findings = findings
            
            if severity_filter != "All":
                filtered_findings = [f for f in filtered_findings if str(f['severity']) == severity_filter]
            
            if endpoint_filter != "All":
                filtered_findings = [f for f in filtered_findings if f['endpoint'] == endpoint_filter]
            
            if search_term:
                filtered_findings = [
                    f for f in filtered_findings 
                    if search_term.lower() in f.get('triage', {}).get('summary', '').lower()
                ]
            
            st.write(f"Showing {len(filtered_findings)} of {len(findings)} findings")
            
            # Display findings
            for i, finding in enumerate(filtered_findings):
                severity = finding.get('severity', 5)
                severity_class = "severity-high" if severity >= 7 else "severity-medium" if severity >= 4 else "severity-low"
                
                with st.expander(f"🐛 {finding['endpoint']} - Severity {severity}/10", expanded=False):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**Finding ID:** `{finding['id']}`")
                        st.write(f"**Endpoint:** {finding['endpoint']}")
                        st.write(f"**Severity:** {severity}/10")
                        
                        triage = finding.get('triage', {})
                        st.write(f"**Summary:** {triage.get('summary', 'No summary available')}")
                        
                        # Response info
                        response = finding.get('response', {})
                        st.write(f"**Response Status:** {response.get('status', 'Unknown')}")
                        st.write(f"**Response Time:** {response.get('latency_ms', 0):.2f}ms")
                        
                        if response.get('body'):
                            st.write("**Response Body:**")
                            st.code(response['body'][:500] + ("..." if len(response['body']) > 500 else ""))
                    
                    with col2:
                        # Minimized payload
                        st.write("**Minimized Payload:**")
                        st.code(json.dumps(finding.get('payload_minimized', {}), indent=2))
                        
                        # Next tests
                        next_tests = triage.get('next_tests', [])
                        if next_tests:
                            st.write("**Next Tests:**")
                            for test in next_tests:
                                st.write(f"• {test}")
                        
                        # Replay button
                        if st.button(f"🔄 Replay", key=f"replay_{finding['id']}"):
                            # Generate curl command
                            method = finding['endpoint'].split()[0] if ' ' in finding['endpoint'] else "POST"
                            path = finding['endpoint'].split()[1] if ' ' in finding['endpoint'] else finding['endpoint']
                            payload = json.dumps(finding.get('payload_minimized', {}))
                            
                            curl_cmd = f"curl -X {method} 'http://localhost:8000{path}' \\\n"
                            curl_cmd += f"  -H 'Content-Type: application/json' \\\n"
                            curl_cmd += f"  -d '{payload}'"
                            
                            st.code(curl_cmd, language="bash")
        else:
            st.info(f"No findings found in {selected_run['name']}")

def show_settings():
    """Show settings page."""
    st.header("Settings")
    
    st.subheader("Environment Variables")
    st.info("Set these environment variables for better functionality:")
    
    st.code("""
# For Gemini integration (optional but recommended)
export GEMINI_API_KEY="your-gemini-api-key"

# For unsafe mode (allows destructive methods)
export AUTHORIZED_BY="your-name"
    """, language="bash")
    
    st.subheader("Configuration Files")
    st.write("Configuration is stored in each run's directory:")
    st.code("runs/<run-name>/config.json", language="text")
    
    st.subheader("About")
    st.write("**Cursor API Fuzzing Agent**")
    st.write("Version: 0.1.0")
    st.write("Built with Python, Streamlit, and Gemini AI")
    
    st.subheader("Documentation")
    st.write("📖 [README.md](README.md)")
    st.write("🚀 [Quick Start Guide](QUICKSTART.md)")
    st.write("📋 [Installation Guide](INSTALLATION.md)")

if __name__ == "__main__":
    main()
