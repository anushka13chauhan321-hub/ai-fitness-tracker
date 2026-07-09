"""A dependency-based in-memory rate limiter (per-key fixed window).

No external dependency so tests stay hermetic. Not distributed — for multi-worker
production, back this with Redis. Disabled when settings mark testing.
"""
import time
from collections import defaultdict
from typing import Dict, List

from fastapi import HTTPException, Request, status


class RateLimiter:
    def __init__(self, max_requests: int = 60, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window = window_seconds
        self._hits: Dict[str, List[float]] = defaultdict(list)

    def _key(self, request: Request) -> str:
        client = request.client.host if request.client else "unknown"
        return f"{client}:{request.url.path}"

    def check(self, request: Request) -> None:
        now = time.time()
        key = self._key(request)
        window_start = now - self.window
        hits = [t for t in self._hits[key] if t > window_start]
        if len(hits) >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later.",
            )
        hits.append(now)
        self._hits[key] = hits

    def __call__(self, request: Request) -> None:
        self.check(request)
