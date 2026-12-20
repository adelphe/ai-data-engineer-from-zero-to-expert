"""Retry utilities with exponential backoff.

This module provides retry decorators and utilities for handling
transient failures in data ingestion.
"""

from __future__ import annotations

import logging
import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from functools import wraps
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass
class RetryConfig:
    """Configuration for retry behavior.

    Attributes:
        max_attempts: Maximum number of attempts (including first try).
        base_delay: Initial delay in seconds before first retry.
        max_delay: Maximum delay between retries (caps exponential growth).
        exponential_base: Base for exponential backoff (default 2).
        jitter: Whether to add random jitter to delays.
        retryable_exceptions: Tuple of exception types to retry on.
    """

    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True
    retryable_exceptions: tuple[type[Exception], ...] = (Exception,)

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for a given attempt number.

        Uses exponential backoff: delay = base_delay * (exponential_base ^ attempt)
        Capped at max_delay.

        Args:
            attempt: Current attempt number (0-indexed).

        Returns:
            Delay in seconds.
        """
        delay = self.base_delay * (self.exponential_base**attempt)
        delay = min(delay, self.max_delay)

        if self.jitter:
            # Add random jitter up to 25% of delay
            jitter = random.uniform(0, delay * 0.25)
            delay += jitter

        return delay


def retry_with_backoff(
    config: RetryConfig | None = None,
    max_attempts: int | None = None,
    base_delay: float | None = None,
    retryable_exceptions: tuple[type[Exception], ...] | None = None,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator for retrying functions with exponential backoff.

    Can be used with a RetryConfig or with individual parameters.

    Args:
        config: RetryConfig instance (overrides other parameters).
        max_attempts: Maximum attempts if not using config.
        base_delay: Base delay in seconds if not using config.
        retryable_exceptions: Exceptions to retry on if not using config.

    Returns:
        Decorator function.

    Example:
        >>> @retry_with_backoff(max_attempts=3, base_delay=1.0)
        ... def fetch_data():
        ...     return requests.get("https://api.example.com/data")
        ...
        >>> @retry_with_backoff(config=RetryConfig(max_attempts=5))
        ... def fetch_data():
        ...     return requests.get("https://api.example.com/data")
    """
    if config is None:
        config = RetryConfig(
            max_attempts=max_attempts or 3,
            base_delay=base_delay or 1.0,
            retryable_exceptions=retryable_exceptions or (Exception,),
        )

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exception: Exception | None = None

            for attempt in range(config.max_attempts):
                try:
                    return func(*args, **kwargs)

                except config.retryable_exceptions as e:
                    last_exception = e

                    # Don't retry on last attempt
                    if attempt == config.max_attempts - 1:
                        break

                    delay = config.get_delay(attempt)
                    logger.warning(
                        f"Attempt {attempt + 1}/{config.max_attempts} failed for "
                        f"{func.__name__}: {e}. Retrying in {delay:.2f}s..."
                    )
                    time.sleep(delay)

            # All attempts failed
            raise last_exception  # type: ignore[misc]

        return wrapper

    return decorator


class RetryableOperation:
    """Context manager for retryable operations with checkpointing.

    Useful for operations that need manual checkpoint management
    rather than function-level retries.

    Example:
        >>> op = RetryableOperation(config=RetryConfig(max_attempts=3))
        >>> while op.should_retry():
        ...     try:
        ...         result = do_something()
        ...         op.success()
        ...     except Exception as e:
        ...         op.failed(e)
        >>> if op.succeeded:
        ...     print("Operation completed successfully")
    """

    def __init__(self, config: RetryConfig | None = None):
        """Initialize the retryable operation.

        Args:
            config: Retry configuration. Uses defaults if not provided.
        """
        self.config = config or RetryConfig()
        self.attempt = 0
        self.succeeded = False
        self.last_error: Exception | None = None

    def should_retry(self) -> bool:
        """Check if another attempt should be made.

        Returns:
            True if attempts remain and not yet succeeded.
        """
        return self.attempt < self.config.max_attempts and not self.succeeded

    def success(self) -> None:
        """Mark the operation as successful."""
        self.succeeded = True

    def failed(self, error: Exception) -> None:
        """Record a failure and wait before next retry.

        Args:
            error: The exception that caused the failure.
        """
        self.last_error = error

        if self.attempt < self.config.max_attempts - 1:
            delay = self.config.get_delay(self.attempt)
            logger.warning(
                f"Attempt {self.attempt + 1}/{self.config.max_attempts} failed: "
                f"{error}. Retrying in {delay:.2f}s..."
            )
            time.sleep(delay)

        self.attempt += 1

    def raise_if_failed(self) -> None:
        """Raise the last error if operation did not succeed.

        Raises:
            Exception: The last error encountered.
        """
        if not self.succeeded and self.last_error:
            raise self.last_error
