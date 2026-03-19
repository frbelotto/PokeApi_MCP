"""Resource registration for Pokémon data exposure."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from pokeapi_mcp.client.pokeapi_client import PokeApiClient
from pokeapi_mcp.config import Settings
from pokeapi_mcp.domain.pokemon_domain import build_battle_profile, build_type_matchup
from pokeapi_mcp.validation import normalize_name_or_id


async def _type_relations_for_pokemon(
    client: PokeApiClient,
    pokemon_payload: dict[str, object],
) -> dict[str, dict[str, list[str]]]:
    """Fetch damage relation maps for all Pokémon types in payload."""

    relations: dict[str, dict[str, list[str]]] = {}
    for item in pokemon_payload.get("types", []):
        type_name = item.get("type", {}).get("name")
        if not type_name:
            continue

        type_payload = await client.get_type(str(type_name))
        damage_relations = type_payload.get("damage_relations", {})
        relations[str(type_name)] = {
            "double_damage_to": [
                x["name"] for x in damage_relations.get("double_damage_to", [])
            ],
            "double_damage_from": [
                x["name"] for x in damage_relations.get("double_damage_from", [])
            ],
            "half_damage_from": [
                x["name"] for x in damage_relations.get("half_damage_from", [])
            ],
            "no_damage_from": [
                x["name"] for x in damage_relations.get("no_damage_from", [])
            ],
        }

    return relations


def register_pokemon_resources(mcp: FastMCP, client: PokeApiClient, settings: Settings) -> None:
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

        normalized = normalize_name_or_id(name_or_id, settings)
        payload = await client.get_pokemon(normalized)
        return json.dumps(payload, ensure_ascii=False, indent=2)

    @mcp.resource(
        "pokeapi://pokemon/{name_or_id}/battle-profile",
        name="pokemon_battle_profile_resource",
        title="Pokémon Battle Profile",
        description="Read a battle-focused Pokémon profile including life (HP) and base stats.",
        mime_type="application/json",
    )
    async def pokemon_battle_profile_resource(name_or_id: str) -> str:
        """Expose a curated battle profile resource."""

        normalized = normalize_name_or_id(name_or_id, settings)
        payload = await client.get_pokemon(normalized)
        profile = build_battle_profile(payload)
        return json.dumps(profile, ensure_ascii=False, indent=2)

    @mcp.resource(
        "pokeapi://pokemon/{name_or_id}/matchup",
        name="pokemon_matchup_resource",
        title="Pokémon Matchup Profile",
        description="Read offensive strengths and defensive weaknesses/resistances/immunities.",
        mime_type="application/json",
    )
    async def pokemon_matchup_resource(name_or_id: str) -> str:
        """Expose matchup data for strengths/weaknesses questions."""

        normalized = normalize_name_or_id(name_or_id, settings)
        payload = await client.get_pokemon(normalized)
        relations = await _type_relations_for_pokemon(client, payload)
        matchup = build_type_matchup(payload, relations)
        return json.dumps(matchup, ensure_ascii=False, indent=2)
