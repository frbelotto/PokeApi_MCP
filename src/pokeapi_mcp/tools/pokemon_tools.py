"""Tool registration for Pokémon operations."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from pokeapi_mcp.client.pokeapi_client import PokeApiClient
from pokeapi_mcp.config import Settings


def register_pokemon_tools(mcp: FastMCP, client: PokeApiClient, settings: Settings) -> None:
    """Register Pokémon tools in the MCP server instance."""

    @mcp.tool(
        name="pokemon_get",
        title="Get Pokémon",
        description="Return detailed data for a Pokémon by id or name.",
        structured_output=True,
    )
    async def pokemon_get(name_or_id: str) -> dict[str, Any]:
        """Return a Pokémon document directly from PokeAPI."""

        return await client.get_pokemon(name_or_id)

    @mcp.tool(
        name="pokemon_list",
        title="List Pokémon",
        description="Return a paginated list of Pokémon references.",
        structured_output=True,
    )
    async def pokemon_list(limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """Return paginated Pokémon references with server-side guardrails."""

        bounded_limit = min(max(limit, 1), settings.max_page_limit)
        bounded_offset = max(offset, 0)
        return await client.list_pokemon(limit=bounded_limit, offset=bounded_offset)
