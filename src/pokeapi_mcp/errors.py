"""Error types and mapping helpers for MCP tool responses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class PokeMcpError(Exception):
    """Base application error with safe, client-facing metadata."""

    code: str
    message: str
    details: dict[str, Any] | None = None


class ValidationInputError(PokeMcpError):
    """Raised when client input violates domain constraints."""


class UpstreamServiceError(PokeMcpError):
    """Raised when PokeAPI fails in a way users can act on."""


class NotFoundError(PokeMcpError):
    """Raised when a Pokémon entity cannot be found."""


def error_payload(exc: Exception, request_id: str) -> dict[str, Any]:
    """Convert internal exceptions into a safe serialized payload."""

    if isinstance(exc, PokeMcpError):
        return {
            "ok": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details or {},
                "request_id": request_id,
            },
        }

    return {
        "ok": False,
        "error": {
            "code": "internal_error",
            "message": "Unexpected server error while processing Pokémon request.",
            "details": {},
            "request_id": request_id,
        },
    }
