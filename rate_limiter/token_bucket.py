"""Token Bucket rate limiter implementation."""

import time
from typing import Dict, Optional
from .base import RateLimiter


class TokenBucket(RateLimiter):
    """
    Token Bucket rate limiter.

    Tokens are added to a bucket at a constant rate. Each request consumes one token.
    If no tokens are available, the request is rejected. 
    This allows for bursts of traffic when tokens have accumulated.
    """

    def __init__(self, rate: int, period: float = 1.0):
        """
        Initialize the Token Bucket rate limiter.

        rate: Number of tokens added per period
        period: Time period in seconds (default: 1.0)
        capacity: Maximum number of tokens in bucket (default: rate)
        """
        super().__init__(rate, period)
        self.capacity = rate
        self._buckets: Dict[str, Dict[str, float]] = {}

    def _refill(self, bucket: Dict[str, float], now: float):
        """
        Refill the bucket with tokens based on elapsed time.

        bucket: The bucket state dictionary
        now: Current timestamp
        """
        elapsed = now - bucket["last_refill"]
        tokens_to_add = elapsed * (self.rate / self.period)
        bucket["tokens"] = min(self.capacity, bucket["tokens"] + tokens_to_add)
        bucket["last_refill"] = now

    def allow(self, key: str = "default") -> bool:
        """
        Check if a request should be allowed.

        key: Optional key for per-user/per-resource rate limiting
        returns: True if request is allowed (token available), False otherwise
        """

        lock = self._get_lock(key)
        with lock:
            now = time.time()

            # Initialize bucket if it doesn't exist
            if key not in self._buckets:
                self._buckets[key] = {
                    "tokens": float(self.capacity),
                    "last_refill": now
                }

            bucket = self._buckets[key]
            self._refill(bucket, now)

            # Try to consume a token
            if bucket["tokens"] >= 1.0:
                bucket["tokens"] -= 1.0
                return True

            return False

    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """
        Get the number of seconds until a token will be available.

        key: Optional key for per-user/per-resource rate limiting
        returns seconds until a token is available, or None if token currently available
        """
        lock = self._get_lock(key)
        with lock:
            now = time.time()

            # Initialize bucket if it doesn't exist
            if key not in self._buckets:
                return None

            bucket = self._buckets[key]
            self._refill(bucket, now)

            # Check if tokens are available
            if bucket["tokens"] >= 1.0:
                return None

            # Calculate time until next token
            tokens_needed = 1.0 - bucket["tokens"]
            time_per_token = self.period / self.rate
            return tokens_needed * time_per_token

    def reset(self, key: str = "default"):
        """
        Reset the rate limiter for a specific key.

        key: Optional key to reset
        """
        lock = self._get_lock(key)
        with lock:
            if key in self._buckets:
                del self._buckets[key]