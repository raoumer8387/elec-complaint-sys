from collections import defaultdict, deque
from collections.abc import Callable
from threading import Lock
import time
from typing import Protocol

from fastapi import Request

from app.core.config import get_settings
from app.core.exceptions import RateLimitError
from app.core.middleware import get_client_ip


class RateLimiter(Protocol):
    def check(self, key: str, max_requests: int, window_seconds: int) -> None: ...
    def reset(self) -> None: ...


class InMemoryRateLimiter:
    """Thread-safe sliding-window in-memory rate limiter (Redis-free, swappable via Protocol)."""

    def __init__(self) -> None:
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                retry_after = max(1, int(bucket[0] + window_seconds - now))
                raise RateLimitError(
                    message="Rate limit exceeded. Please try again later.",
                    details={"retry_after_seconds": retry_after},
                )
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


rate_limiter: RateLimiter = InMemoryRateLimiter()


def create_rate_limit_dependency(
    scope: str,
    max_requests_fn: Callable[[], int],
    window_seconds_fn: Callable[[], int],
) -> Callable[[Request], None]:
    def _dependency(request: Request) -> None:
        settings = get_settings()
        if not settings.rate_limit_enabled:
            return
        client_ip = get_client_ip(request)
        key = f"{scope}:{client_ip}"
        rate_limiter.check(
            key=key,
            max_requests=max_requests_fn(),
            window_seconds=window_seconds_fn(),
        )

    return _dependency


login_rate_limit = create_rate_limit_dependency(
    scope="auth:login",
    max_requests_fn=lambda: get_settings().login_rate_limit_max,
    window_seconds_fn=lambda: get_settings().login_rate_limit_window_seconds,
)

forgot_password_rate_limit = create_rate_limit_dependency(
    scope="auth:forgot-password",
    max_requests_fn=lambda: get_settings().forgot_password_rate_limit_max,
    window_seconds_fn=lambda: get_settings().forgot_password_rate_limit_window_seconds,
)
