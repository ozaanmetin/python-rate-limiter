"""
Rate Limiting Example with FastAPI

This example demonstrates how to implement rate limiting in an API gateway.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from rate_limiter import (
    TokenBucket,
    SlidingWindowCounter,
    FixedWindow,
    RateLimitExceeded,
    async_rate_limit,
    rate_limit,
)


def ip_based_key(request: Request) -> str:
    """Generate rate limit key based on client IP address."""
    return f"ip:{request.client.host}" if request.client else "unknown"


app = FastAPI()

# Rate limiters (low limits for demonstration)
token_limiter = TokenBucket(rate=5, period=60)
sliding_window_limiter = SlidingWindowCounter(rate=10, period=60.0)
fixed_window_limiter = FixedWindow(rate=20, period=60.0)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Return custom error response when rate limit is exceeded."""
    return JSONResponse(
        status_code=429,
        headers={
            "X-RateLimit-Retry-After": str(exc.retry_after or 0),
            "Retry-After": str(int(exc.retry_after or 0))
        },
        content={
            "error": "Rate limit exceeded",
            "message": str(exc),
            "retry_after": exc.retry_after
        }
    )


# Basic endpoints without rate limiting
@app.get("/")
async def root():
    return {"message": "Welcome to the Rate Limited FastAPI!."}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# Token bucket rate limiter example - IP based
@app.get("/data")
@async_rate_limit(token_limiter, key=lambda request: ip_based_key(request))
async def get_data(request: Request):
    return {"data": "Here is some protected data."}


# Sliding window rate limiter example - IP based
@app.get("/sliding-window")
@async_rate_limit(sliding_window_limiter, key=lambda request: ip_based_key(request))
async def get_sliding_window_data(request: Request):
    return {"data": "This data is protected by sliding window rate limiting."}


# Fixed window rate limiter example - User ID based
@app.get("/fixed-window/{user_id}")
@async_rate_limit(fixed_window_limiter, key=lambda user_id: f"user:{user_id}")
async def get_fixed_window_data(user_id: str):
    return {"data": f"This data is protected by fixed window rate limiting for user {user_id}."}


# Synchronous endpoint with rate limiting
@app.get("/sync-endpoint")
@rate_limit(fixed_window_limiter, key=lambda request: ip_based_key(request))
def sync_endpoint(request: Request):
    return {"message": "This is a synchronous endpoint protected by rate limiting."}


if __name__ == "__main__":
    import uvicorn

    print("\n" + "=" * 60)
    print("FastAPI Decorator Rate Limiting Examples")
    print("=" * 60)

    uvicorn.run(app, host="0.0.0.0", port=8000)