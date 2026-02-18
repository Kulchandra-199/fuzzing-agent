"""Parsers for different API specification formats."""

import json
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin

from .models import Endpoint


class OpenAPIParser:
    """Parser for OpenAPI 3.x specifications."""
    
    def parse(self, spec_path) -> List[Endpoint]:
        """Parse OpenAPI spec and return list of endpoints."""
        
        # Convert string to Path if needed
        if isinstance(spec_path, str):
            spec_path = Path(spec_path)
        
        # Load spec file
        with open(spec_path, 'r') as f:
            if spec_path.suffix.lower() in ['.yaml', '.yml']:
                spec = yaml.safe_load(f)
            else:
                spec = json.load(f)
        
        endpoints = []
        base_url = spec.get('servers', [{}])[0].get('url', 'http://localhost:8000')
        
        # Extract paths and methods
        for path, path_item in spec.get('paths', {}).items():
            for method, operation in path_item.items():
                if method.upper() in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']:
                    
                    # Extract request schema
                    request_schema = self._extract_request_schema(operation)
                    
                    endpoint = Endpoint(
                        method=method.upper(),
                        path=path,
                        request_schema=request_schema
                    )
                    endpoints.append(endpoint)
        
        return endpoints, base_url
    
    def _extract_request_schema(self, operation: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract request schema from operation."""
        
        # Check for request body
        request_body = operation.get('requestBody', {})
        if request_body:
            content = request_body.get('content', {})
            json_content = content.get('application/json', {})
            if json_content:
                return json_content.get('schema')
        
        # Check for parameters
        parameters = operation.get('parameters', [])
        if parameters:
            schema = {
                "type": "object",
                "properties": {},
                "required": []
            }
            
            for param in parameters:
                if param.get('in') == 'query':
                    param_schema = param.get('schema', {})
                    schema['properties'][param['name']] = param_schema
                    if param.get('required', False):
                        schema['required'].append(param['name'])
            
            return schema if schema['properties'] else None
        
        return None
