"""Minimizer using delta debugging."""

import copy
from typing import Dict, Any, Callable, Optional
from .models import Response, Endpoint, Payload


class DDMinimizer:
    """Delta debugging minimizer."""
    
    def __init__(self, max_attempts: int = 50):
        self.max_attempts = max_attempts
    
    async def minimize(
        self, 
        payload: Dict[str, Any], 
        endpoint: Endpoint,
        executor,
        base_url: str,
        check_fn: Callable[[Response], bool]
    ) -> Dict[str, Any]:
        """Minimize payload using delta debugging."""
        
        current = copy.deepcopy(payload)
        attempts = 0
        
        while attempts < self.max_attempts:
            # Try removing each field
            reduced = False
            
            for key in list(current.keys()):
                test_payload = copy.deepcopy(current)
                del test_payload[key]
                
                if not test_payload:  # Don't test empty payload
                    continue
                
                # Test if failure still occurs
                test_payload_obj = Payload(
                    data=test_payload,
                    endpoint=f"{endpoint.method} {endpoint.path}",
                    generation_method="minimized"
                )
                
                responses = await executor.execute_payloads(endpoint, [test_payload_obj], base_url)
                
                if responses and check_fn(responses[0]):
                    current = test_payload
                    reduced = True
                    break
            
            # Try reducing values
            if not reduced:
                for key, value in list(current.items()):
                    if isinstance(value, str) and len(value) > 1:
                        test_payload = copy.deepcopy(current)
                        test_payload[key] = value[:len(value)//2]
                        
                        test_payload_obj = Payload(
                            data=test_payload,
                            endpoint=f"{endpoint.method} {endpoint.path}",
                            generation_method="minimized"
                        )
                        
                        responses = await executor.execute_payloads(endpoint, [test_payload_obj], base_url)
                        
                        if responses and check_fn(responses[0]):
                            current = test_payload
                            reduced = True
                            break
            
            if not reduced:
                break
            
            attempts += 1
        
        return current

