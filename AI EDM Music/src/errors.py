"""Custom exceptions and error handling utilities."""

import asyncio
import time
from functools import wraps
from typing import Callable, TypeVar

from .config import MAX_RETRIES, REQUEST_DELAY


T = TypeVar('T')


class SunoError(Exception):
    """Base exception for Suno AI client errors."""
    pass


class AuthenticationError(SunoError):
    """Authentication failed."""
    pass


class TrackGenerationError(SunoError):
    """Track generation failed."""
    pass


class TrackDownloadError(SunoError):
    """Track download failed."""
    pass


class RateLimitError(SunoError):
    """Rate limit exceeded."""
    pass


class ConfigurationError(SunoError):
    """Configuration error."""
    pass


def retry_with_backoff(
    max_retries: int = MAX_RETRIES,
    initial_delay: float = REQUEST_DELAY,
    backoff_factor: float = 2.0,
    max_delay: float = 60.0,
    exceptions: tuple = (Exception,)
):
    """
    Retry decorator with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay between retries in seconds
        backoff_factor: Multiplier for delay after each retry
        max_delay: Maximum delay between retries in seconds
        exceptions: Tuple of exceptions to catch and retry
    
    Returns:
        Decorated function
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> T:
            delay = initial_delay
            
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries - 1:
                        print(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                        print(f"Retrying in {delay:.1f} seconds...")
                        await asyncio.sleep(delay)
                        delay = min(delay * backoff_factor, max_delay)
                    else:
                        print(f"All {max_retries} attempts failed")
                        raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> T:
            delay = initial_delay
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries - 1:
                        print(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                        print(f"Retrying in {delay:.1f} seconds...")
                        time.sleep(delay)
                        delay = min(delay * backoff_factor, max_delay)
                    else:
                        print(f"All {max_retries} attempts failed")
                        raise
        
        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class RateLimiter:
    """Rate limiter for API requests."""
    
    def __init__(self, max_calls: int = 10, period: float = 60.0):
        """
        Initialize rate limiter.
        
        Args:
            max_calls: Maximum number of calls allowed
            period: Time period in seconds
        """
        self.max_calls = max_calls
        self.period = period
        self.calls = []
    
    async def acquire(self):
        """Acquire permission to make a request."""
        now = time.time()
        
        # Remove old calls outside the period
        self.calls = [call_time for call_time in self.calls if now - call_time < self.period]
        
        # Check if we've exceeded the limit
        if len(self.calls) >= self.max_calls:
            # Calculate wait time
            oldest_call = min(self.calls)
            wait_time = self.period - (now - oldest_call) + 0.1  # Add small buffer
            if wait_time > 0:
                print(f"Rate limit reached. Waiting {wait_time:.1f} seconds...")
                await asyncio.sleep(wait_time)
                # Remove old calls again after waiting
                now = time.time()
                self.calls = [call_time for call_time in self.calls if now - call_time < self.period]
        
        # Record this call
        self.calls.append(time.time())
    
    def reset(self):
        """Reset the rate limiter."""
        self.calls = []


def handle_playwright_error(func: Callable[..., T]) -> Callable[..., T]:
    """
    Decorator to handle Playwright-specific errors.
    
    Args:
        func: Function to decorate
    
    Returns:
        Decorated function
    """
    @wraps(func)
    async def wrapper(*args, **kwargs) -> T:
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            error_msg = str(e)
            
            # Handle specific Playwright errors
            if "timeout" in error_msg.lower():
                raise SunoError(f"Operation timed out: {error_msg}")
            elif "not found" in error_msg.lower() or "selector" in error_msg.lower():
                raise SunoError(f"Element not found - Suno AI interface may have changed: {error_msg}")
            elif "navigation" in error_msg.lower():
                raise SunoError(f"Navigation failed: {error_msg}")
            else:
                raise SunoError(f"Playwright error: {error_msg}") from e
    
    return wrapper

