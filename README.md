## Overview

This repository provides rate limiting implementations for Python applications. It supports three popular rate limiting algorithms: Token Bucket, Sliding Window Counter, and Fixed Window. Each algorithm is designed to be thread-safe, async-compatible, and easy to integrate into your existing codebase with decorators.

## Requirements

- Python 3.8+
- No external dependencies

### Running the Example API

Start the FastAPI server:

```bash
python main.py
```

The server will start at `http://localhost:8000`

### Testing Rate Limits

You can test the rate limiting in multiple ways:

#### 1. Swagger UI (Recommended for Quick Testing)

Visit `http://localhost:8000/docs` in your browser to access the interactive Swagger UI. You can easily test each endpoint and see rate limiting in action:

- `/data` - Token Bucket example (5 requests/min)
- `/sliding-window` - Sliding Window example (10 requests/min)
- `/fixed-window/{user_id}` - Fixed Window example (20 requests/min)
- `/sync-endpoint` - Synchronous endpoint example

**Note**: The rate limits are intentionally set very low for demonstration purposes, so you can quickly trigger rate limit errors and see the behavior.

#### 2. Manual Testing with curl

```bash
# Test Token Bucket endpoint
for i in {1..10}; do curl http://localhost:8000/data; done

# Test Sliding Window endpoint
curl http://localhost:8000/sliding-window

# Test Fixed Window with user ID
curl http://localhost:8000/fixed-window/user123
```

When you exceed the rate limit, you'll receive a 429 response with retry information:

```json
{
  "error": "Rate limit exceeded",
  "message": "Rate limit exceeded. Try again in 45.2 seconds.",
  "retry_after": 45.2
}
```

## Algorithms

### Token Bucket
Tokens are added to a bucket at a constant rate. Each request consumes one token. Allows controlled bursts of traffic.

**Best for**: API rate limiting where occasional bursts are acceptable

### Sliding Window Counter
Uses a hybrid approach combining fixed windows with sliding calculation. More accurate than fixed window, more efficient than sliding log.

**Best for**: Production systems needing good accuracy with reasonable resources

### Fixed Window
Simple counter per time window. Very efficient but can allow up to 2x limit at window boundaries.

**Best for**: Simple use cases where edge bursts are acceptable
