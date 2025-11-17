"""Custom exceptions for rate limiter."""


class RateLimitExceeded(Exception):
    """Raised when rate limit is exceeded."""

    def __init__(self, message="Rate limit exceeded", retry_after=None):
        """
        Initialize the exception.

        message: Error message
        retry_after: Seconds until the rate limit resets (optional)
        """
        self.retry_after = retry_after
        super().__init__(message)

    def __str__(self):
        if self.retry_after is not None:
            return f"{super().__str__()} (retry after {self.retry_after:.2f}s)"
        return super().__str__()
