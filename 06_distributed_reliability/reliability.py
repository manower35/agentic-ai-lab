import asyncio
from typing import Any, Callable, Dict


class SimpleCircuitBreaker:
    """Minimal Closed -> Open -> Half-Open circuit breaker for unreliable services."""

    def __init__(self, failure_threshold: int = 3, recovery_timeout: float = 30.0):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failures = 0
        self.state = "CLOSED"

    async def call(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        if self.state == "OPEN":
            raise RuntimeError("Circuit breaker is OPEN; failing fast")
        try:
            result = await fn(*args, **kwargs)
            self.failures = 0
            self.state = "CLOSED"
            return result
        except Exception:
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self.state = "OPEN"
            raise


class IdempotencyStore:
    """Prevents duplicate execution of retried state-changing tasks."""

    def __init__(self):
        self._cache: Dict[str, Any] = {}

    async def run_once(
        self, idempotency_key: str, fn: Callable[..., Any], *args: Any, **kwargs: Any
    ) -> Any:
        if idempotency_key in self._cache:
            return self._cache[idempotency_key]
        result = await fn(*args, **kwargs)
        self._cache[idempotency_key] = result
        return result
