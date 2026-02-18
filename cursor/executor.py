"""HTTP executor for running fuzzing requests."""

import asyncio
import time
import json
from typing import List, Dict, Any, Optional
import httpx
from asyncio_throttle import Throttler
from pathlib import Path

from .models import Endpoint, Payload, Response


class HTTPExecutor:
    """Async HTTP executor with rate limiting."""
    
    def __init__(self, rate_limit_rps: int = 5, concurrency: int = 10, timeout: int = 30, callback=None, log_file: str = "api_calls.log"):
        self.rate_limit_rps = rate_limit_rps
        self.concurrency = concurrency
        self.timeout = timeout
        self.throttler = Throttler(rate_limit=rate_limit_rps, period=1.0)
        self.semaphore = asyncio.Semaphore(concurrency)
        self.callback = callback  # Callback for real-time updates
        self.log_file = Path(log_file)
        self.log_file.touch()  # Create log file if it doesn't exist
    
    def _log_api_call(self, call_data: Dict[str, Any]):
        """Log API call to file for UI monitoring."""
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(call_data) + '\n')
        except Exception:
            pass  # Don't fail if logging fails
    
    async def execute_payloads(
        self, 
        endpoint: Endpoint, 
        payloads: List[Payload],
        base_url: str = "http://localhost:8000"
    ) -> List[Response]:
        """Execute multiple payloads against an endpoint."""
        
        tasks = []
        for payload in payloads:
            task = self._execute_single_payload(endpoint, payload, base_url)
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return valid responses
        valid_responses = []
        for response in responses:
            if isinstance(response, Response):
                valid_responses.append(response)
            elif isinstance(response, Exception):
                # Create error response
                error_response = Response(
                    status=0,
                    headers={},
                    body=f"Request failed: {str(response)}",
                    latency_ms=0.0
                )
                valid_responses.append(error_response)
        
        return valid_responses
    
    async def _execute_single_payload(
        self, 
        endpoint: Endpoint, 
        payload: Payload, 
        base_url: str
    ) -> Response:
        """Execute a single payload against an endpoint."""
        
        async with self.semaphore:
            async with self.throttler:
                return await self._make_request(endpoint, payload, base_url)
    
    async def _make_request(
        self, 
        endpoint: Endpoint, 
        payload: Payload, 
        base_url: str
    ) -> Response:
        """Make HTTP request and return response."""
        
        url = f"{base_url.rstrip('/')}{endpoint.path}"
        start_time = time.time()
        
        # Log and notify callback about request start
        call_data = {
            "type": "request_start",
            "method": endpoint.method,
            "url": url,
            "payload": payload.data,
            "timestamp": start_time
        }
        self._log_api_call(call_data)
        if self.callback:
            self.callback(call_data)
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.request(
                    method=endpoint.method,
                    url=url,
                    json=payload.data,
                    headers={"Content-Type": "application/json"}
                )
                
                latency_ms = (time.time() - start_time) * 1000
                
                # Log and notify callback about successful response
                call_data = {
                    "type": "response_success",
                    "method": endpoint.method,
                    "url": url,
                    "status": response.status_code,
                    "latency_ms": latency_ms,
                    "response_size": len(response.text),
                    "timestamp": time.time()
                }
                self._log_api_call(call_data)
                if self.callback:
                    self.callback(call_data)
                
                return Response(
                    status=response.status_code,
                    headers=dict(response.headers),
                    body=response.text,
                    latency_ms=latency_ms
                )
                
        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            
            # Log and notify callback about error
            call_data = {
                "type": "response_error",
                "method": endpoint.method,
                "url": url,
                "error": str(e),
                "latency_ms": latency_ms,
                "timestamp": time.time()
            }
            self._log_api_call(call_data)
            if self.callback:
                self.callback(call_data)
            
            return Response(
                status=0,
                headers={},
                body=f"Request failed: {str(e)}",
                latency_ms=latency_ms
            )
