"""A small in-memory rate limiter for sign-up and login (the public sign-up guardrails).

Sliding-window log per key (for example "login:<client IP>"): at most `limit` hits in the last `window` seconds. It lives
in this process's memory, so it resets when the service restarts and is per instance. That fits this deployment (one auth
instance); several instances would need a shared store such as Redis. It is a brake on bots and password guessing, not
the only protection: login is also slow on purpose (Argon2id) and never says which part of the credentials was wrong.
"""

import os
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status


class RateLimiter:
    def __init__(self, limit: int, window_seconds: float):
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def hit(self, key: str, now: float | None = None) -> float | None:
        """Record one attempt. Returns None if it is allowed, or how many seconds until the next one would be."""
        now = time.monotonic() if now is None else now
        hits = self._hits[key]
        while hits and hits[0] <= now - self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            return hits[0] + self.window - now
        hits.append(now)
        return None

    def reset(self) -> None:
        self._hits.clear()


def client_ip(request: Request) -> str:
    """The caller's IP address. Behind Railway's edge and the gateway, the edge appends the real client address to
    X-Forwarded-For, so the LAST entry is the one a client cannot forge. Without the header (local runs, tests), the
    socket's own address."""
    forwarded = request.headers.get("x-forwarded-for", "")
    parts = [p.strip() for p in forwarded.split(",") if p.strip()]
    if parts:
        return parts[-1]
    return request.client.host if request.client else "unknown"


def enabled() -> bool:
    """AUTH_RATE_LIMITS=off switches the limits off. Only the other services' test runs do this, because they sign up
    many users from one address; never set it in a deployment."""
    return os.environ.get("AUTH_RATE_LIMITS", "on").strip().lower() != "off"


def enforce(limiter: RateLimiter, key: str) -> None:
    if not enabled():
        return
    wait = limiter.hit(key)
    if wait is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Please wait a little and try again.",
            headers={"Retry-After": str(max(1, int(wait) + 1))},
        )
