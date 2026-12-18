"""Base classes for fake API servers."""

import base64
import os
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from functools import wraps
from typing import Any, Callable

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel


class PaginatedResponse(BaseModel):
    """Standard paginated response format."""

    data: list[dict[str, Any]]
    next_cursor: str | None
    has_more: bool
    total: int | None = None


@dataclass
class RateLimitConfig:
    """Rate limiting configuration."""

    requests_per_minute: int = 100
    enabled: bool = True


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.requests: dict[str, list[float]] = defaultdict(list)

    def check(self, client_id: str) -> tuple[bool, int]:
        """Check if request is allowed. Returns (allowed, retry_after_seconds)."""
        if not self.config.enabled:
            return True, 0

        now = time.time()
        window_start = now - 60  # 1 minute window

        # Clean old requests
        self.requests[client_id] = [
            t for t in self.requests[client_id] if t > window_start
        ]

        if len(self.requests[client_id]) >= self.config.requests_per_minute:
            oldest = min(self.requests[client_id])
            retry_after = int(oldest + 60 - now) + 1
            return False, retry_after

        self.requests[client_id].append(now)
        return True, 0


# Token validation
VALID_TOKENS = {
    "admin": {"role": "admin", "user_id": "admin"},
    "service": {"role": "service", "user_id": "service"},
}

# Generate user tokens
for i in range(1, 101):
    VALID_TOKENS[f"user_{i}"] = {"role": "user", "user_id": f"user_{i}"}


def validate_token(token: str) -> dict[str, str] | None:
    """Validate a bearer token and return user info."""
    if token.startswith("expired_"):
        return None
    if token == "invalid":
        return None
    return VALID_TOKENS.get(token)


def encode_cursor(offset: int) -> str:
    """Encode an offset as a cursor string."""
    return base64.urlsafe_b64encode(str(offset).encode()).decode()


def decode_cursor(cursor: str) -> int:
    """Decode a cursor string to an offset."""
    try:
        return int(base64.urlsafe_b64decode(cursor.encode()).decode())
    except Exception:
        return 0


def create_base_app(name: str, rate_limit_config: RateLimitConfig | None = None) -> FastAPI:
    """Create a FastAPI app with common middleware."""
    app = FastAPI(title=f"Northpeak {name} API (Fake)")

    # Rate limiter
    rate_limiter = RateLimiter(rate_limit_config or RateLimitConfig())

    # Chaos mode
    chaos_enabled = os.getenv("FAKE_API_CHAOS", "0") == "1"

    @app.middleware("http")
    async def auth_and_rate_limit(request: Request, call_next: Callable) -> Response:
        # Skip for health check
        if request.url.path == "/health":
            return await call_next(request)

        # Auth check
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"error": "Missing or invalid Authorization header"},
            )

        token = auth_header[7:]  # Remove "Bearer "
        user_info = validate_token(token)

        if user_info is None:
            if token.startswith("expired_"):
                return JSONResponse(
                    status_code=401,
                    content={"error": "Token expired"},
                )
            return JSONResponse(
                status_code=403,
                content={"error": "Invalid token"},
            )

        # Rate limit check
        client_id = user_info["user_id"]
        allowed, retry_after = rate_limiter.check(client_id)

        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"error": "Rate limit exceeded"},
                headers={"Retry-After": str(retry_after)},
            )

        # Chaos mode (simulated failures)
        if chaos_enabled and request.query_params.get("chaos") != "false":
            import random

            roll = random.random()
            if roll < 0.05:  # 5% server error
                return JSONResponse(
                    status_code=500,
                    content={"error": "Internal server error (chaos)"},
                )
            elif roll < 0.07:  # 2% timeout (simulate with delay)
                time.sleep(30)
            elif roll < 0.08:  # 1% malformed response
                return Response(content="{{malformed", media_type="application/json")

        # Add user info to request state
        request.state.user = user_info

        return await call_next(request)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/metrics")
    async def metrics() -> str:
        # Basic Prometheus metrics
        return """
# HELP fake_api_requests_total Total requests
# TYPE fake_api_requests_total counter
fake_api_requests_total 0
"""

    return app
