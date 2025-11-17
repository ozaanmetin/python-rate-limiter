"""Base class for rate limiters."""

from abc import ABC, abstractmethod
from threading import Lock
from typing import Optional, Dict


class RateLimiter(ABC):
    """Abstract base class for rate limiters."""

    def __init__(self, rate: int, period: float = 1.0):
        """
        Initialize the rate limiter.

        rate: Maximum number of requests allowed
        period: Time period in seconds (default: 1.0)
        """
        self.rate = rate
        self.period = period
        self._locks: Dict[str, Lock] = {}
        self._global_lock = Lock()

    def _get_lock(self, key: str) -> Lock:
        """
        Get or create a lock for a specific key.

        key: The key to get a lock for
        returns: A threading.Lock for the specified key
        """
        with self._global_lock:
            if key not in self._locks:
                self._locks[key] = Lock()
            return self._locks[key]

    @abstractmethod
    def allow(self, key: str = "default") -> bool:
        """
        Check if a request should be allowed.

        key: Optional key for per-user/per-resource rate limiting
        returns: True if request is allowed, False otherwise
        """
        pass

    @abstractmethod
    def get_retry_after(self, key: str = "default") -> Optional[float]:
        """
        Get the number of seconds until the rate limit resets.

        key: Optional key for per-user/per-resource rate limiting
        returns: Seconds until rate limit resets, or None if currently allowed
        """
        pass

    def reset(self, key: str = "default"):
        """
        Reset the rate limiter for a specific key.

        Args:
            key: Optional key to reset
        """
        pass
