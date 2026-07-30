"""Rate limiting module."""

from __future__ import annotations

import time
from collections import defaultdict
from threading import Lock

from gateway.config import settings


class RateLimitExceeded(Exception):
    """Raised when a client exceeds their rate limit."""
    def __init__(self, retry_after: int) -> None:
        self.retry_after = retry_after
        super().__init__(f"Rate limit exceeded. Retry after {retry_after} seconds.")


class RateLimiter:
    """In-memory rate limiter.

    TODO: Back this by Redis for distributed rate limiting.
    """

    def __init__(self) -> None:
        self._counts: dict[str, list[float]] = defaultdict(list)
        self._lock = Lock()

    def allow_request(self, client_ip: str) -> None:
        """Check if a request is allowed. Raises RateLimitExceeded if not."""
        now = time.time()
        window_start = now - settings.rate_window_seconds

        with self._lock:
            # Clean up old requests outside the window
            self._counts[client_ip] = [
                timestamp for timestamp in self._counts[client_ip] if timestamp > window_start
            ]

            if len(self._counts[client_ip]) >= settings.rate_limit:
                # Calculate retry after based on the oldest request in the window
                oldest_request = self._counts[client_ip][0]
                retry_after = int((oldest_request + settings.rate_window_seconds) - now)
                # Ensure retry_after is at least 1 second
                retry_after = max(1, retry_after)
                raise RateLimitExceeded(retry_after=retry_after)

            self._counts[client_ip].append(now)


rate_limiter = RateLimiter()
