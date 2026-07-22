from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock

from fastapi import HTTPException, Request, status


@dataclass
class RateLimitRule:
    max_attempts: int
    window_seconds: int
    message: str = "Too many attempts. Please try again later."


class InMemoryRateLimiter:
    def __init__(self):
        self._events = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, rule: RateLimitRule) -> None:
        now = datetime.utcnow()
        cutoff = now - timedelta(seconds=rule.window_seconds)
        with self._lock:
            events = self._events[key]
            while events and events[0] < cutoff:
                events.popleft()
            if len(events) >= rule.max_attempts:
                raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=rule.message)
            events.append(now)

    def clear(self, key_prefix: str) -> None:
        with self._lock:
            for key in list(self._events.keys()):
                if key.startswith(key_prefix):
                    self._events.pop(key, None)


rate_limiter = InMemoryRateLimiter()

LOGIN_RULE = RateLimitRule(5, 15 * 60, "Too many failed login attempts. Please try again later.")
VERIFY_RULE = RateLimitRule(5, 10 * 60, "Too many verification attempts. Please request a new code.")
RESEND_RULE = RateLimitRule(3, 10 * 60, "Too many verification code requests. Please wait before trying again.")
FORGOT_PASSWORD_RULE = RateLimitRule(3, 15 * 60, "Too many password reset requests. Please try again later.")


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",", 1)[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limit(request: Request, action: str, identifier: str, rule: RateLimitRule) -> None:
    normalized_identifier = (identifier or "unknown").strip().lower()
    key = f"{action}:{client_ip(request)}:{normalized_identifier}"
    rate_limiter.check(key, rule)
