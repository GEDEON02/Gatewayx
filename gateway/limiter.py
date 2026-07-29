"""Rate limiting placeholder module."""

from __future__ import annotations


class RateLimiter:
    """Placeholder rate limiter.

    TODO: Back this by Redis and apply tenant/user-level limits.
    """

    def allow_request(self, _key: str) -> bool:
        """Return whether a request should be allowed."""
        return True


rate_limiter = RateLimiter()
