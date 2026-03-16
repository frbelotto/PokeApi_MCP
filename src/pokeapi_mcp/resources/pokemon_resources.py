"""Resource registration for Pokémon data exposure."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from pokeapi_mcp.client.pokeapi_client import PokeApiClient


def register_pokemon_resources(mcp: FastMCP, client: PokeApiClient) -> None:
    """Register Pokémon resources and URI templates."""

    @mcp.resource(
        "pokeapi://pokemon/{name_or_id}",
        name="pokemon_resource",
        title="Pokémon Resource",
        description="Read a Pokémon payload as contextual resource.",
        mime_type="application/json",
    )
    async def pokemon_resource(name_or_id: str) -> str:
        """Expose a Pokémon payload through resource URI resolution."""

        payload = await client.get_pokemon(name_or_id)
        return json.dumps(payload, ensure_ascii=False, indent=2)
