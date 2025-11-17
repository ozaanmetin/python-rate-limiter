"""Fixed Window rate limiter implementation."""

import time
from typing import Dict, Optional
from .base import RateLimiter


class FixedWindow(RateLimiter):
    """
    Fixed Window rate limiter.

    Divides time into fixed windows and counts requests per window.
    Simple and efficient, but allows bursts at window boundaries.

    Note: This implementation can allow up to 2x the rate at window boundaries.
    For example, with a limit of 100/minute, you could make 100 requests at
    0:59 and another 100 at 1:00.
    """

    def __init__(self, rate: int, period: float = 1.0):
        """
        Initialize the Fixed Window rate limiter.

        rate: Maximum number of requests allowed per period
        period: Time period in seconds (default: 1.0)
        """
        super().__init__(rate, period)
        self._windows: Dict[str, Dict[str, any]] = {}

    def _get_window_key(self, timestamp: float) -> int:
        """
        Get the window key for a given timestamp.

        timestamp: The timestamp to get window for
        returns: Integer window key
        """
        return int(timestamp // self.period)

    def allow(self, key: str = "default") -> bool:
        """
        Check if a request should be allowed.

        key: Optional key for per-user/per-resource rate limiting
        returns: True if request is allowed, False otherwise
        """
        print(self._windows)
        lock = self._get_lock(key)
        with lock:
            now = time.time()
            current_window_key = self._get_window_key(now)

            # Initialize window if it doesn't exist
            if key not in self._windows:
                self._windows[key] = {
                    "window": current_window_key,
                    "count": 0
                }

            window = self._windows[key]

            # Check if we've moved to a new window
            if window["window"] < current_window_key:
                window["window"] = current_window_key
                window["count"] = 0

            # Check if request would exceed limit
            if window["count"] < self.rate:
                window["count"] += 1
                return True

            return False

    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """
        Get the number of seconds until the rate limit resets.

        key: Optional key for per-user/per-resource rate limiting
        returns: Seconds until rate limit resets, or None if currently allowed
        """
        lock = self._get_lock(key)
        with lock:
            now = time.time()
            current_window_key = self._get_window_key(now)

            # If no window exists, request is allowed
            if key not in self._windows:
                return None

            window = self._windows[key]

            # Check if we've moved to a new window
            if window["window"] < current_window_key:
                return None  # We've moved to a new window, request allowed

            # Check if we're under the limit
            if window["count"] < self.rate:
                return None  # Request is allowed

            # Calculate time until next window
            next_window_start = (current_window_key + 1) * self.period
            retry_after = next_window_start - now

            return max(0.0, retry_after)

    def reset(self, key: str = "default"):
        """
        Reset the rate limiter for a specific key.
        key: Optional key to reset
        """
        lock = self._get_lock(key)
        with lock:
            if key in self._windows:
                del self._windows[key]
