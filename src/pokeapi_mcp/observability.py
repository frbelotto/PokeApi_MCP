"""Observability helpers for tool/resource execution flow."""

from __future__ import annotations

import logging
from time import perf_counter
from uuid import uuid4

logger = logging.getLogger(__name__)


def new_request_id() -> str:
    """Create a short request identifier for tracing logs."""

    return uuid4().hex[:12]


def log_operation_start(operation: str, request_id: str, args: dict[str, object]) -> float:
    """Log operation start and return a timer baseline."""

    logger.info("op_start op=%s request_id=%s args=%s", operation, request_id, args)
    return perf_counter()


def log_operation_success(operation: str, request_id: str, started_at: float) -> None:
    """Log successful operation completion with elapsed time."""

    elapsed_ms = (perf_counter() - started_at) * 1000
    logger.info("op_success op=%s request_id=%s elapsed_ms=%.2f", operation, request_id, elapsed_ms)


def log_operation_error(
    operation: str,
    request_id: str,
    started_at: float,
    error_code: str,
) -> None:
    """Log failed operation completion with elapsed time and error code."""

    elapsed_ms = (perf_counter() - started_at) * 1000
    logger.warning(
        "op_error op=%s request_id=%s elapsed_ms=%.2f error_code=%s",
        operation,
        request_id,
        elapsed_ms,
        error_code,
    )
