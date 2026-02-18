"""API call logger for real-time monitoring."""

import json
import time
from pathlib import Path
from typing import Dict, Any


class APICallLogger:
    """Logger for API calls that can be monitored by Streamlit."""
    
    def __init__(self, log_file: str = "api_calls.log"):
        self.log_file = Path(log_file)
        self.log_file.touch()
    
    def log_request_start(self, method: str, url: str, payload: Dict[str, Any]):
        """Log the start of an API request."""
        self._write_log({
            "type": "request_start",
            "method": method,
            "url": url,
            "payload": payload,
            "timestamp": time.time()
        })
    
    def log_response_success(self, method: str, url: str, status: int, latency_ms: float, response_size: int):
        """Log a successful API response."""
        self._write_log({
            "type": "response_success",
            "method": method,
            "url": url,
            "status": status,
            "latency_ms": latency_ms,
            "response_size": response_size,
            "timestamp": time.time()
        })
    
    def log_response_error(self, method: str, url: str, error: str, latency_ms: float):
        """Log an API request error."""
        self._write_log({
            "type": "response_error",
            "method": method,
            "url": url,
            "error": error,
            "latency_ms": latency_ms,
            "timestamp": time.time()
        })
    
    def _write_log(self, data: Dict[str, Any]):
        """Write log entry to file."""
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(data) + '\n')
    
    def get_recent_calls(self, limit: int = 50) -> list:
        """Get recent API calls from log file."""
        calls = []
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                for line in lines[-limit:]:
                    try:
                        calls.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue
        except FileNotFoundError:
            pass
        return calls
    
    def clear_log(self):
        """Clear the log file."""
        self.log_file.write_text('')
