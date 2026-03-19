"""Validation and normalization helpers for Pokémon-only operations."""

from __future__ import annotations

import re

from pokeapi_mcp.config import Settings
from pokeapi_mcp.errors import ValidationInputError

POKEMON_IDENTIFIER_RE = re.compile(r"^[a-z0-9-]+$")


def normalize_name_or_id(value: str, settings: Settings) -> str | int:
    """Normalize Pokémon identifier while enforcing strict domain constraints."""

    raw = value.strip().lower()
    if not raw:
        raise ValidationInputError(
            code="invalid_identifier",
            message="Pokémon identifier cannot be empty.",
        )

    if len(raw) > settings.max_identifier_length:
        raise ValidationInputError(
            code="identifier_too_long",
            message="Pokémon identifier is too long.",
            details={"max_identifier_length": settings.max_identifier_length},
        )

    if raw.isdigit():
        return int(raw)

    if not POKEMON_IDENTIFIER_RE.fullmatch(raw):
        raise ValidationInputError(
            code="invalid_identifier_format",
            message="Use only lowercase letters, digits, and hyphen in Pokémon names.",
        )

    return raw


def normalize_pagination(limit: int, offset: int, settings: Settings) -> tuple[int, int]:
    """Normalize pagination while preserving API safety boundaries."""

    bounded_limit = min(max(limit, 1), settings.max_page_limit)
    bounded_offset = max(offset, 0)
    return bounded_limit, bounded_offset
