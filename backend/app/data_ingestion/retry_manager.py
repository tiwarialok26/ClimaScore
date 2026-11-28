"""
ClimaScore — Retry and Circuit Breaker Manager
Ensures robust execution against external APIs with exponential backoff and jitter.
"""
import time
import math
import random
import asyncio
import logging
from typing import Callable, Any, Optional

logger = logging.getLogger(__name__)


class CircuitBreakerOpenException(Exception):
    """Raised when the circuit breaker is active to prevent overloading endpoints."""
    pass


class RetryManager:
    """
    Manages retry logic with exponential backoff, jitter, and circuit-breaker safety.
    """

    def __init__(
        self,
        max_retries: int = 3,
        initial_backoff: float = 1.0,
        backoff_multiplier: float = 2.0,
        max_backoff: float = 30.0,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0
    ):
        self.max_retries = max_retries
        self.initial_backoff = initial_backoff
        self.backoff_multiplier = backoff_multiplier
        self.max_backoff = max_backoff
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self._failure_counts: dict[str, int] = {}
        self._last_failure_times: dict[str, float] = {}
        self._circuit_states: dict[str, str] = {}  # "closed", "open", "half-open"

    def is_circuit_open(self, service_name: str) -> bool:
        state = self._circuit_states.get(service_name, "closed")
        if state == "open":
            last_fail = self._last_failure_times.get(service_name, 0.0)
            if time.time() - last_fail > self.recovery_timeout:
                logger.info(f"[{service_name}] Circuit Breaker transitioning to HALF-OPEN")
                self._circuit_states[service_name] = "half-open"
                return False
            return True
        return False

    def record_success(self, service_name: str):
        self._failure_counts[service_name] = 0
        self._circuit_states[service_name] = "closed"

    def record_failure(self, service_name: str):
        count = self._failure_counts.get(service_name, 0) + 1
        self._failure_counts[service_name] = count
        self._last_failure_times[service_name] = time.time()

        if count >= self.failure_threshold:
            logger.warning(f"[{service_name}] Failure threshold ({self.failure_threshold}) reached! Circuit OPEN.")
            self._circuit_states[service_name] = "open"

    async def execute_with_retry(
        self,
        service_name: str,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        if self.is_circuit_open(service_name):
            raise CircuitBreakerOpenException(
                f"Circuit breaker is OPEN for {service_name}. Temporarily using cached/fallback values."
            )

        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                res = await func(*args, **kwargs)
                self.record_success(service_name)
                return res
            except Exception as e:
                last_exc = e
                logger.warning(f"[{service_name}] Attempt {attempt}/{self.max_retries} failed: {e}")
                if attempt < self.max_retries:
                    backoff = min(
                        self.max_backoff,
                        self.initial_backoff * (self.backoff_multiplier ** (attempt - 1))
                    )
                    # Add jitter (±20%)
                    jitter = backoff * random.uniform(-0.2, 0.2)
                    sleep_time = max(0.1, backoff + jitter)
                    await asyncio.sleep(sleep_time)

        self.record_failure(service_name)
        raise last_exc or Exception(f"All retries failed for {service_name}")


_retry_manager: Optional[RetryManager] = None

def get_retry_manager() -> RetryManager:
    global _retry_manager
    if _retry_manager is None:
        _retry_manager = RetryManager()
    return _retry_manager
