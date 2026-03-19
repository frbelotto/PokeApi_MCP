"""Asynchronous PokeAPI client with retry and TTL cache support."""

from __future__ import annotations

import asyncio
import logging
from time import monotonic
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict

from pokeapi_mcp.config import Settings
from pokeapi_mcp.errors import NotFoundError, UpstreamServiceError

logger = logging.getLogger(__name__)


class CacheEntry(BaseModel):
    """Cached payload with expiration timestamp."""

    model_config = ConfigDict(frozen=True)

    expires_at: float
    payload: dict[str, Any]


class PokeApiClient:
    """Typed wrapper over the public PokeAPI v2 endpoints."""

    def __init__(self, settings: Settings) -> None:
        """Initialize the client and in-memory cache structures."""

        self._settings = settings
        self._http = httpx.AsyncClient(
            base_url=settings.pokeapi_base_url.rstrip("/") + "/",
            timeout=settings.request_timeout_seconds,
            headers={"User-Agent": settings.user_agent, "Accept": "application/json"},
        )
        self._cache: dict[str, CacheEntry] = {}
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_upstream_requests)

    async def aclose(self) -> None:
        """Close underlying HTTP resources."""

        await self._http.aclose()

    def _cache_get(self, key: str) -> dict[str, Any] | None:
        """Return cache entry when it exists and is not expired."""

        entry = self._cache.get(key)
        if entry is None:
            return None

        if monotonic() >= entry.expires_at:
            self._cache.pop(key, None)
            return None

        return entry.payload

    def _cache_set(self, key: str, payload: dict[str, Any]) -> None:
        """Store payload in cache with configured TTL."""

        expires_at = monotonic() + self._settings.cache_ttl_seconds
        self._cache[key] = CacheEntry(expires_at=expires_at, payload=payload)

    async def _request_json(
        self,
        endpoint: str,
        *,
        query: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Execute a resilient GET request and return JSON payload."""

        cache_key = f"{endpoint}?{query!r}"
        cached = self._cache_get(cache_key)
        if cached is not None:
            return cached

        attempts = self._settings.max_retries + 1
        last_error: Exception | None = None

        for attempt in range(attempts):
            try:
                async with self._semaphore:
                    response = await self._http.get(endpoint.lstrip("/"), params=query)
                response.raise_for_status()
                payload: dict[str, Any] = response.json()
                self._cache_set(cache_key, payload)
                return payload
            except httpx.HTTPStatusError as exc:
                if exc.response.status_code == 404:
                    raise NotFoundError(
                        code="pokemon_not_found",
                        message="Requested Pokémon data was not found.",
                        details={"endpoint": endpoint},
                    ) from exc

                if exc.response.status_code < 500:
                    raise UpstreamServiceError(
                        code="upstream_rejected_request",
                        message="PokeAPI rejected the request parameters.",
                        details={"status_code": exc.response.status_code, "endpoint": endpoint},
                    ) from exc

                last_error = exc
                logger.warning("Transient PokeAPI error on attempt %s/%s", attempt + 1, attempts)
            except (httpx.RequestError, ValueError) as exc:
                last_error = exc
                logger.warning("PokeAPI request failed on attempt %s/%s", attempt + 1, attempts)

            if attempt < attempts - 1:
                await asyncio.sleep(0.2 * (2**attempt))

        raise UpstreamServiceError(
            code="upstream_unavailable",
            message="PokeAPI is temporarily unavailable. Please retry shortly.",
            details={"endpoint": endpoint, "attempts": attempts},
        ) from last_error

    async def get_pokemon(self, name_or_id: str | int) -> dict[str, Any]:
        """Return a single Pokémon payload by id or name."""

        return await self._request_json(f"pokemon/{name_or_id}")

    async def list_pokemon(self, *, limit: int, offset: int) -> dict[str, Any]:
        """Return a paginated list of Pokémon resources."""

        return await self._request_json("pokemon", query={"limit": limit, "offset": offset})

    async def get_type(self, type_name: str) -> dict[str, Any]:
        """Return details for one Pokémon type."""

        return await self._request_json(f"type/{type_name}")

    async def get_pokemon_species(self, name_or_id: str | int) -> dict[str, Any]:
        """Return species metadata for one Pokémon."""

        return await self._request_json(f"pokemon-species/{name_or_id}")
