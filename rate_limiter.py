import time
from functools import wraps
from typing import Any, Callable
import logging

class RateLimiter:
    def __init__(self, max_requests: int = 60, time_window: int = 60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
        
    def can_make_request(self) -> bool:
        current_time = time.time()
        # Remove old requests
        self.requests = [req_time for req_time in self.requests 
                        if current_time - req_time < self.time_window]
        
        if len(self.requests) < self.max_requests:
            self.requests.append(current_time)
            return True
        return False
    
    def wait_for_next_slot(self):
        while not self.can_make_request():
            time.sleep(1)  # Wait 1 second before checking again

def rate_limit(f: Callable) -> Callable:
    """Decorator to apply rate limiting to a function"""
    limiter = RateLimiter()
    
    @wraps(f)
    def wrapper(*args, **kwargs) -> Any:
        limiter.wait_for_next_slot()
        return f(*args, **kwargs)
    return wrapper