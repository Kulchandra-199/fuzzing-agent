"""Data models for Cursor fuzzing agent."""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class Endpoint(BaseModel):
    """Represents an API endpoint."""
    method: str
    path: str
    request_schema: Optional[Dict[str, Any]] = None
    baseline_response: Optional[Dict[str, Any]] = None


class Payload(BaseModel):
    """Represents a fuzzing payload."""
    data: Dict[str, Any]
    endpoint: str
    generation_method: str  # "dumb" or "gemini"


class Response(BaseModel):
    """Represents an HTTP response."""
    status: int
    headers: Dict[str, str]
    body: str
    latency_ms: float


class Triage(BaseModel):
    """Triage information for a finding."""
    summary: str
    severity: int = Field(ge=1, le=10)
    next_tests: List[str]


class Finding(BaseModel):
    """Represents a discovered issue."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    endpoint: str
    payload_minimized: Dict[str, Any]
    response: Response
    severity: int = Field(ge=1, le=10)
    triage: Triage
    timestamps: Dict[str, str] = Field(default_factory=lambda: {
        "discovered": datetime.now().isoformat()
    })


class RunConfig(BaseModel):
    """Configuration for a fuzz run."""
    allowlist_domains: List[str] = Field(default_factory=list)
    disable_methods: List[str] = Field(default_factory=lambda: ["DELETE", "PUT", "PATCH"])
    rate_limit_rps: int = 5
    concurrency: int = 10
    max_payloads_per_endpoint: int = 100
    baseline_timeout_ms: int = 2000
    minimize_timeout_ms: int = 5000
    gemini_api_key: Optional[str] = None
    gemini_model_generation: str = "gemini-2.0-flash-exp"
    gemini_model_triage: str = "gemini-2.0-flash-exp"


class RunState(BaseModel):
    """State of a fuzz run."""
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    config: RunConfig
    endpoints: List[Endpoint] = Field(default_factory=list)
    findings: List[Finding] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    status: str = "initialized"  # initialized, running, completed, failed
