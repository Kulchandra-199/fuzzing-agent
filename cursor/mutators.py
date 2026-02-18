"""Mutation engines for generating fuzzing payloads."""

import random
import string
from typing import Dict, Any, List
from .models import Endpoint, Payload


class DumbMutator:
    """Simple mutation engine for basic fuzzing."""
    
    def __init__(self):
        self.injection_patterns = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "<script>alert('xss')</script>",
            "../../etc/passwd",
            "{{7*7}}",
            "${7*7}",
            "{{config}}",
            "{{''.__class__.__mro__[2].__subclasses__()}}",
            "{{request}}",
            "{{''.__class__.__mro__[2].__subclasses__()[40]('/etc/passwd').read()}}"
        ]
    
    def mutate(self, endpoint: Endpoint, count: int = 10) -> List[Payload]:
        """Generate mutated payloads for an endpoint."""
        payloads = []
        
        if not endpoint.request_schema:
            return payloads
        
        for _ in range(count):
            payload = self._generate_payload(endpoint.request_schema)
            payloads.append(Payload(
                data=payload,
                endpoint=f"{endpoint.method} {endpoint.path}",
                generation_method="dumb"
            ))
        
        return payloads
    
    def _generate_payload(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a single mutated payload."""
        payload = {}
        
        if schema.get("type") == "object" and "properties" in schema:
            for field, field_schema in schema["properties"].items():
                payload[field] = self._mutate_field(field_schema)
        
        return payload
    
    def _mutate_field(self, field_schema: Dict[str, Any]) -> Any:
        """Mutate a single field based on its schema."""
        field_type = field_schema.get("type", "string")
        
        if field_type == "string":
            return self._mutate_string(field_schema)
        elif field_type == "integer":
            return self._mutate_integer(field_schema)
        elif field_type == "number":
            return self._mutate_number(field_schema)
        elif field_type == "boolean":
            return random.choice([True, False, "true", "false", 1, 0])
        elif field_type == "array":
            return self._mutate_array(field_schema)
        elif field_type == "object":
            return self._mutate_object(field_schema)
        else:
            return self._mutate_string(field_schema)
    
    def _mutate_string(self, field_schema: Dict[str, Any]) -> str:
        """Mutate string fields."""
        mutations = [
            "",  # Empty string
            "A" * 1000,  # Very long string
            "A" * 10000,  # Extremely long string
            random.choice(self.injection_patterns),  # Injection
            "null",  # String "null"
            "undefined",  # String "undefined"
            "NaN",  # String "NaN"
            "Infinity",  # String "Infinity"
            "true",  # String "true"
            "false",  # String "false"
            "0",  # String "0"
            "1",  # String "1"
            "-1",  # String "-1"
            "0.0",  # String "0.0"
            "1.0",  # String "1.0"
            "-1.0",  # String "-1.0"
            "{}",  # String "{}"
            "[]",  # String "[]"
            "null",  # String "null"
            "undefined",  # String "undefined"
            "NaN",  # String "NaN"
            "Infinity",  # String "Infinity"
            "true",  # String "true"
            "false",  # String "false"
            "0",  # String "0"
            "1",  # String "1"
            "-1",  # String "-1"
            "0.0",  # String "0.0"
            "1.0",  # String "1.0"
            "-1.0",  # String "-1.0"
            "{}",  # String "{}"
            "[]",  # String "[]"
        ]
        
        return random.choice(mutations)
    
    def _mutate_integer(self, field_schema: Dict[str, Any]) -> int:
        """Mutate integer fields."""
        mutations = [
            0, 1, -1, 2147483647, -2147483648,  # Boundary values
            999999999, -999999999,  # Large numbers
            random.randint(-1000, 1000)  # Random
        ]
        return random.choice(mutations)
    
    def _mutate_number(self, field_schema: Dict[str, Any]) -> float:
        """Mutate number fields."""
        mutations = [
            0.0, 1.0, -1.0, 3.14159, -3.14159,  # Common values
            float('inf'), float('-inf'), float('nan'),  # Special values
            random.uniform(-1000, 1000)  # Random
        ]
        return random.choice(mutations)
    
    def _mutate_array(self, field_schema: Dict[str, Any]) -> List[Any]:
        """Mutate array fields."""
        items_schema = field_schema.get("items", {"type": "string"})
        
        mutations = [
            [],  # Empty array
            [self._mutate_field(items_schema)],  # Single item
            [self._mutate_field(items_schema) for _ in range(10)],  # Multiple items
            [self._mutate_field(items_schema) for _ in range(100)],  # Many items
        ]
        return random.choice(mutations)
    
    def _mutate_object(self, field_schema: Dict[str, Any]) -> Dict[str, Any]:
        """Mutate object fields."""
        if "properties" in field_schema:
            obj = {}
            for prop, prop_schema in field_schema["properties"].items():
                obj[prop] = self._mutate_field(prop_schema)
            return obj
        return {}
