"""Decorators for rate limiting functions."""

import functools
from typing import Callable, Optional, Any
from .base import RateLimiter
from .exceptions import RateLimitExceeded


def rate_limit(
    limiter: RateLimiter,
    key: Optional[Callable[..., str]] = None,
):
    """
    Decorator to rate limit synchronous functions.

    limiter: RateLimiter instance to use
    key: Optional function to extract rate limit key from function arguments.
         If None, uses "default" key for all calls.

    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Determine the rate limit key
            if key is None:
                limit_key = "default"
            else:
                limit_key = key(*args, **kwargs)

            # Check rate limit
            if not limiter.allow(limit_key):
                retry_after = limiter.get_retry_after(limit_key)
                raise RateLimitExceeded(
                    f"Rate limit exceeded for key '{limit_key}'",
                    retry_after=retry_after
                )

            # Execute the function
            return func(*args, **kwargs)

        return wrapper
    return decorator


def async_rate_limit(
    limiter: RateLimiter,
    key: Optional[Callable[..., str]] = None,
):
    """
    Decorator to rate limit asynchronous functions.

    limiter: RateLimiter instance to use
    key: Optional function to extract rate limit key from function arguments.
            If None, uses "default" key for all calls.

    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            # Determine the rate limit key
            if key is None:
                limit_key = "default"
            else:
                limit_key = key(*args, **kwargs)

            # Check rate limit
            if not limiter.allow(limit_key):
                retry_after = limiter.get_retry_after(limit_key)
                raise RateLimitExceeded(
                    f"Rate limit exceeded for key '{limit_key}'",
                    retry_after=retry_after
                )
    
            # Execute the function
            return await func(*args, **kwargs)

        return wrapper
    return decorator
