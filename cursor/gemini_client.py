"""Gemini API client for generation and triage."""

import json
import os
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from .models import Endpoint, Payload, Response, Triage


class GeminiClient:
    """Client for Gemini API interactions."""
    
    def __init__(self, api_key: str = None, model_generation: str = "gemini-2.0-flash-exp", model_triage: str = "gemini-2.0-flash-exp"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")
        
        genai.configure(api_key=self.api_key)
        self.model_generation = genai.GenerativeModel(model_generation)
        self.model_triage = genai.GenerativeModel(model_triage)
    
    def generate_payloads(self, endpoint: Endpoint, count: int = 10) -> List[Payload]:
        """Generate semantic payloads using Gemini."""
        
        prompt = f"""You are a payload generator. Endpoint: {endpoint.method} {endpoint.path}
Schema: {json.dumps(endpoint.request_schema)}
Generate exactly {count} mutated JSON payloads exploring: type errors, boundary values, missing/extra fields, injection patterns, deep nesting. 
Return ONLY a JSON array of payload objects, no other text."""
        
        try:
            response = self.model_generation.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(temperature=0.2)
            )
            
            payloads_data = json.loads(response.text)
            
            payloads = []
            for payload_data in payloads_data:
                payloads.append(Payload(
                    data=payload_data,
                    endpoint=f"{endpoint.method} {endpoint.path}",
                    generation_method="gemini"
                ))
            
            return payloads[:count]
            
        except Exception as e:
            print(f"Gemini generation failed: {e}")
            return []
    
    def triage_finding(
        self, 
        endpoint: Endpoint, 
        payload: Dict[str, Any], 
        response: Response
    ) -> Triage:
        """Triage a finding using Gemini."""
        
        prompt = f"""You are a vulnerability triage assistant. Given endpoint, request payload, response status and body, and schema, provide:
1) 2-line summary of why this is interesting
2) Severity 1-10
3) 3 short next tests to confirm/root-cause

Endpoint: {endpoint.method} {endpoint.path}
Payload: {json.dumps(payload)}
Response Status: {response.status}
Response Body: {response.body[:1000]}
Schema: {json.dumps(endpoint.request_schema)}

Respond in JSON: {{"summary":"...","severity":5,"next_tests":["...","...","..."]}}"""
        
        try:
            response_gen = self.model_triage.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(temperature=0.1)
            )
            
            triage_data = json.loads(response_gen.text)
            
            return Triage(
                summary=triage_data.get("summary", "Unknown issue"),
                severity=triage_data.get("severity", 5),
                next_tests=triage_data.get("next_tests", [])
            )
            
        except Exception as e:
            print(f"Gemini triage failed: {e}")
            return Triage(
                summary=f"Error during triage: {str(e)}",
                severity=5,
                next_tests=[]
            )
    
    def get_minimization_hints(self, payload: Dict[str, Any], response: Response) -> List[str]:
        """Get minimization hints from Gemini."""
        
        prompt = f"""You are a minimization assistant. Given a failing payload and response, suggest an ordered list of fields or transformations to try removing/shortening to minimize the payload while preserving the failure.

Payload: {json.dumps(payload)}
Response: Status {response.status}, Body: {response.body[:500]}

Return ONLY a JSON array like ["remove.field_name","shorten.array_field","replace.id_with_small_int"], no other text."""
        
        try:
            response_gen = self.model_generation.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(temperature=0.1)
            )
            
            hints = json.loads(response_gen.text)
            return hints if isinstance(hints, list) else []
            
        except Exception as e:
            print(f"Gemini minimization hints failed: {e}")
            return []

