"""Safety controls for fuzzing operations."""

import os
from typing import List
from .models import RunConfig


class SafetyChecker:
    """Safety checks before running fuzzing."""
    
    def __init__(self, config: RunConfig, unsafe_mode: bool = False):
        self.config = config
        self.unsafe_mode = unsafe_mode
    
    def check(self) -> bool:
        """Perform all safety checks."""
        
        # Check allowlist
        if not self.config.allowlist_domains:
            print("Error: No allowlist domains configured")
            return False
        
        # Check destructive methods
        if self.unsafe_mode:
            authorized_by = os.environ.get("AUTHORIZED_BY")
            if not authorized_by:
                print("Error: AUTHORIZED_BY environment variable required for unsafe mode")
                return False
            
            print(f"Warning: Running in UNSAFE mode (authorized by {authorized_by})")
            print("Destructive methods enabled!")
        
        return True

