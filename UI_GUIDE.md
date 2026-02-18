# Streamlit UI Guide

## Overview

The Cursor Fuzzing Agent now includes a beautiful web interface built with Streamlit that exposes all CLI functionality through an intuitive web UI.

## 🚀 Quick Start

### Launch the UI
```bash
# Option 1: Use the launcher script
python run_ui.py

# Option 2: Direct Streamlit command
streamlit run streamlit_app.py

# Option 3: Run the demo (includes both CLI and UI)
python demo.py
```

The UI will open at `http://localhost:8501` in your default browser.

## 📱 UI Pages

### 1. Dashboard (🏠)
**Overview of all fuzzing runs and findings**

- **Metrics Cards**: Total runs, findings, active runs, completed runs
- **Recent Runs Table**: Shows all runs with status, endpoint count, and findings
- **Quick Actions**: View findings for any run with one click

**Features:**
- Real-time status updates
- Color-coded run status (🟢 completed, 🟡 running, 🔴 failed)
- Click any run to view its findings

### 2. New Run (🚀)
**Create and configure new fuzzing runs**

**Step 1: Upload OpenAPI Spec**
- Drag & drop or browse for YAML/JSON files
- Automatic spec validation and parsing
- Preview of endpoints and schemas
- Support for OpenAPI 3.x specifications

**Step 2: Configuration**
- **Run Name**: Custom name for the fuzzing session
- **Allowed Domains**: Whitelist of domains to fuzz (safety)
- **Max Payloads**: Number of payloads per endpoint (1-1000)
- **Rate Limit**: Requests per second (1-100)
- **Concurrency**: Parallel request limit (1-50)
- **Gemini API Key**: Optional for AI-powered mutations

**Step 3: Safety Settings**
- **Disabled Methods**: Choose which HTTP methods to skip
- Default: DELETE, PUT, PATCH disabled for safety
- Options: HEAD, OPTIONS can also be disabled

**Step 4: Create and Run**
- One-click run creation and execution
- Real-time progress updates
- Automatic error handling and reporting

### 3. Findings (📊)
**Browse, filter, and analyze findings**

**Run Selection**
- Dropdown with all available runs
- Shows finding count for each run
- Automatic loading of findings

**Filtering Options**
- **Severity Filter**: Filter by severity level (1-10)
- **Endpoint Filter**: Filter by specific endpoints
- **Search**: Text search in finding summaries

**Finding Cards**
Each finding displays:
- **Finding ID**: Unique identifier
- **Endpoint**: HTTP method and path
- **Severity**: 1-10 scale with color coding
- **Summary**: AI-generated or manual description
- **Response Info**: Status code, latency, response body
- **Minimized Payload**: Smallest payload that triggers the issue
- **Next Tests**: Suggested follow-up tests
- **Replay Button**: Generate curl command to reproduce

**Color Coding**
- 🔴 **High Severity** (7-10): Red background
- 🟡 **Medium Severity** (4-6): Yellow background  
- 🟢 **Low Severity** (1-3): Blue background

### 4. Settings (⚙️)
**Configuration and environment setup**

**Environment Variables**
- Instructions for setting up Gemini API key
- Unsafe mode configuration
- Copy-paste commands for shell setup

**Configuration Files**
- Location of run configuration files
- JSON structure explanation

**About Section**
- Version information
- Technology stack
- Links to documentation

## 🎯 Key Features

### Smart Integration
- **CLI Backend**: UI calls the same CLI commands you'd use manually
- **Real-time Updates**: Progress bars and status updates during fuzzing
- **Error Handling**: Graceful error messages and recovery suggestions

### User Experience
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Intuitive Navigation**: Clear page structure and breadcrumbs
- **Rich Visualizations**: Charts, tables, and formatted code blocks
- **One-Click Actions**: Replay findings, view details, create runs

### Safety First
- **Allowlist Enforcement**: Only fuzz approved domains
- **Method Restrictions**: Disable destructive HTTP methods
- **Confirmation Dialogs**: Prevent accidental destructive operations
- **Audit Trail**: All actions logged and visible

## 🔧 Advanced Usage

### Custom Configuration
The UI automatically creates and manages run configurations, but you can also:

1. **Edit Config Files**: Modify `runs/<run-name>/config.json` directly
2. **Environment Variables**: Set `GEMINI_API_KEY` for AI features
3. **Custom Domains**: Add staging/production domains to allowlist

### Integration with CI/CD
The UI can be integrated into CI/CD pipelines:

```bash
# Run headless fuzzing
streamlit run streamlit_app.py --server.headless true --server.port 8501

# Or use CLI directly in CI
cursor run --run-dir ./runs/ci-run
```

### Multiple Users
For team usage:
- Each user can create their own runs
- Shared findings directory for collaboration
- Individual API keys for Gemini integration

## 🐛 Troubleshooting

### Common Issues

**"No runs found"**
- Create a new run using the "New Run" page
- Ensure OpenAPI spec is valid
- Check that allowlist domains are configured

**"Fuzzing failed"**
- Verify target server is running and accessible
- Check allowlist configuration
- Review error messages in the UI

**"UI not loading"**
- Ensure Streamlit is installed: `pip install streamlit`
- Check port 8501 is available
- Try: `streamlit run streamlit_app.py --server.port 8502`

**"Gemini errors"**
- Verify API key is set correctly
- Check API quota and billing
- Review error messages in the UI

### Performance Tips

**Large APIs**
- Reduce `max_payloads_per_endpoint` for faster runs
- Increase `concurrency` for better performance
- Use Gemini API for smarter, more targeted mutations

**Slow UI**
- Close unused browser tabs
- Restart Streamlit if memory usage is high
- Use CLI for batch operations

## 📚 Examples

### Example 1: Basic Fuzzing
1. Go to "New Run" page
2. Upload your OpenAPI spec
3. Set allowlist to your staging domain
4. Click "Create and Start Fuzzing"
5. View results in "Findings" page

### Example 2: AI-Powered Fuzzing
1. Set `GEMINI_API_KEY` environment variable
2. Create new run with Gemini enabled
3. Get smarter mutations and better triage
4. Review AI-generated summaries and next steps

### Example 3: Team Collaboration
1. Each team member creates their own runs
2. Share findings via the web interface
3. Use replay commands to reproduce issues
4. Export findings for bug tracking systems

## 🔗 Integration

The UI integrates seamlessly with:
- **Bug Trackers**: Export findings as JSON/Markdown
- **CI/CD**: Run headless fuzzing in pipelines  
- **Monitoring**: Real-time progress and status updates
- **Documentation**: Generate reports for stakeholders

## 🚀 Next Steps

After using the UI:
1. **Review Findings**: Use the filtering and search features
2. **Replay Issues**: Generate curl commands to reproduce
3. **Export Reports**: Save findings for your team
4. **Integrate**: Add to your development workflow
5. **Scale**: Use CLI for automated fuzzing

The Streamlit UI makes API fuzzing accessible to everyone on your team, from security engineers to developers!
