"""
Python Rate Limiter - A generic rate limiting library.

Provides multiple rate limiting algorithms with thread-safe and async support.
"""

from .base import RateLimiter
from .token_bucket import TokenBucket
from .sliding_window import SlidingWindowCounter
from .fixed_window import FixedWindow
from .exceptions import RateLimitExceeded
from .decorators import (
    rate_limit,
    async_rate_limit,
)

__version__ = "0.1.0"

__all__ = [
    # Base class
    "RateLimiter",
    # Algorithms
    "TokenBucket",
    "SlidingWindowCounter",
    "FixedWindow",
    # Exceptions
    "RateLimitExceeded",
    # Decorators
    "rate_limit",
    "async_rate_limit",
]
