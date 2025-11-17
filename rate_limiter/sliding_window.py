"""Sliding Window Counter rate limiter implementation."""

import time
from typing import Dict, Optional
from .base import RateLimiter


class SlidingWindowCounter(RateLimiter):
    """
    Sliding Window Counter rate limiter.

    Uses a hybrid approach that combines fixed windows with sliding calculation.
    More accurate than fixed window, more efficient than sliding log.
    Calculates a weighted average of the current and previous window.
    """

    def __init__(self, rate: int, period: float = 1.0):
        """
        Initialize the Sliding Window Counter rate limiter.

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

    def _get_estimated_count(self, window: Dict[str, any], now: float) -> float:
        """
        Calculate estimated count using sliding window algorithm.

        window: The window state dictionary
        now: Current timestamp

        returns: Estimated request count for the sliding window
        """
        current_window_key = self._get_window_key(now)

        # Time elapsed in current window
        window_start_time = current_window_key * self.period
        time_in_current_window = now - window_start_time

        # Weight for previous window (decreases as we move through current window)
        previous_weight = 1.0 - (time_in_current_window / self.period)

        # Get counts
        current_count = window.get("current_count", 0)
        previous_count = window.get("previous_count", 0)

        # Weighted sum
        estimated_count = (previous_count * previous_weight) + current_count
        return estimated_count

    def allow(self, key: str = "default") -> bool:
        """
        Check if a request should be allowed.

        key: Optional key for per-user/per-resource rate limiting
        returns: True if request is allowed, False otherwise
        """
        lock = self._get_lock(key)
        with lock:
            now = time.time()
            current_window_key = self._get_window_key(now)

            # Initialize window if it doesn't exist
            if key not in self._windows:
                self._windows[key] = {
                    "current_window": current_window_key,
                    "current_count": 0,
                    "previous_count": 0
                }

            window = self._windows[key]

            # Check if we've moved to a new window
            if window["current_window"] < current_window_key:
                # Calculate how many windows we've skipped
                windows_skipped = current_window_key - window["current_window"]

                if windows_skipped == 1:
                    # Normal case: moved to next window
                    window["previous_count"] = window["current_count"]
                else:
                    # Skipped multiple windows (idle period)
                    window["previous_count"] = 0

                window["current_count"] = 0
                window["current_window"] = current_window_key

            # Check if request would exceed limit
            estimated_count = self._get_estimated_count(window, now)

            if estimated_count < self.rate:
                window["current_count"] += 1
                return True

            return False

    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """
        Get the number of seconds until the rate limit resets.
        Seconds until estimated_count < rate, or None if currently allowed.
        """
        lock = self._get_lock(key)
        with lock:
            now = time.time()
            current_window_key = self._get_window_key(now)

            # If no window exists, request is allowed
            if key not in self._windows:
                return None

            window = self._windows[key]

            # If we've moved to a new window, request is allowed
            if window["current_window"] < current_window_key:
                return None

            # Current estimated count
            estimated_count = self._get_estimated_count(window, now)
            if estimated_count < self.rate:
                return None  # allowed now

            # Compute earliest t >= now when estimated(t) < rate
            # window start
            ws = window["current_window"] * self.period
            current_count = window.get("current_count", 0)
            previous_count = window.get("previous_count", 0)

            next_window_start = (current_window_key + 1) * self.period

            # If previous_count is zero, estimated depends only on current_count,
            # so we must wait until next window.
            if previous_count <= 0:
                return max(0.0, next_window_start - now)

            # Solve for t:
            # t > ws + period * (current_count + previous_count - rate) / previous_count
            numerator = (current_count + previous_count - self.rate)
            # If numerator <= 0 then already allowed (shouldn't happen because we checked), but guard:
            if numerator <= 0:
                return 0.0

            t = ws + (self.period * numerator) / previous_count

            # Cap to next_window_start (can't be later than window end)
            if t >= next_window_start:
                return max(0.0, next_window_start - now)

            # Ensure non-negative
            retry_after = t - now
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
