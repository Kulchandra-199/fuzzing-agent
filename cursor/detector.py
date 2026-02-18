"""Detector for identifying interesting responses."""

import re
from typing import List
from .models import Response, Endpoint, Payload


class ResponseDetector:
    """Detect interesting/buggy responses."""
    
    def __init__(self):
        self.error_keywords = [
            'stack trace', 'stacktrace', 'exception', 'traceback',
            'error at ', 'at line', 'at column', 
            'internal server error', 'sqlexception', 'nullpointerexception'
        ]
    
    def is_interesting(
        self, 
        response: Response, 
        baseline: Response = None
    ) -> bool:
        """Check if response is interesting/buggy."""
        
        # 5xx errors
        if response.status >= 500:
            return True
        
        # Error keywords in body
        body_lower = response.body.lower()
        if any(keyword in body_lower for keyword in self.error_keywords):
            return True
        
        # Latency spike (if baseline available)
        if baseline and response.latency_ms > baseline.latency_ms * 10:
            return True
        
        return False

