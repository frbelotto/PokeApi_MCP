"""Tool registration for Pokémon operations."""

from __future__ import annotations

import logging
from typing import Any

from mcp.server.fastmcp import FastMCP

from pokeapi_mcp.client.pokeapi_client import PokeApiClient
from pokeapi_mcp.config import Settings
from pokeapi_mcp.domain.pokemon_domain import (
    build_battle_profile,
    build_type_matchup,
    compare_pokemon,
)
from pokeapi_mcp.errors import error_payload
from pokeapi_mcp.observability import (
    log_operation_error,
    log_operation_start,
    log_operation_success,
    new_request_id,
)
from pokeapi_mcp.validation import normalize_name_or_id, normalize_pagination

logger = logging.getLogger(__name__)


def _ok_payload(data: dict[str, Any], request_id: str) -> dict[str, Any]:
    return {"ok": True, "request_id": request_id, "data": data}


async def _type_relations_for_pokemon(
    client: PokeApiClient,
    pokemon_payload: dict[str, Any],
) -> dict[str, dict[str, list[str]]]:
    """Fetch damage relations for each Pokémon type."""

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

        request_id = new_request_id()
        started = log_operation_start(
            "pokemon_get",
            request_id,
            {"name_or_id": name_or_id},
        )
        try:
            normalized = normalize_name_or_id(name_or_id, settings)
            payload = await client.get_pokemon(normalized)
            log_operation_success("pokemon_get", request_id, started)
            return _ok_payload(payload, request_id)
        except Exception as exc:
            data = error_payload(exc, request_id)
            log_operation_error(
                "pokemon_get",
                request_id,
                started,
                str(data.get("error", {}).get("code", "unknown_error")),
            )
            logger.exception("pokemon_get failed request_id=%s", request_id)
            return data

    @mcp.tool(
        name="pokemon_list",
        title="List Pokémon",
        description="Return a paginated list of Pokémon references.",
        structured_output=True,
    )
    async def pokemon_list(limit: int = 20, offset: int = 0) -> dict[str, Any]:
        """Return paginated Pokémon references with server-side guardrails."""

        request_id = new_request_id()
        started = log_operation_start(
            "pokemon_list",
            request_id,
            {"limit": limit, "offset": offset},
        )
        try:
            bounded_limit, bounded_offset = normalize_pagination(limit, offset, settings)
            payload = await client.list_pokemon(limit=bounded_limit, offset=bounded_offset)
            log_operation_success("pokemon_list", request_id, started)
            return _ok_payload(payload, request_id)
        except Exception as exc:
            data = error_payload(exc, request_id)
            log_operation_error(
                "pokemon_list",
                request_id,
                started,
                str(data.get("error", {}).get("code", "unknown_error")),
            )
            logger.exception("pokemon_list failed request_id=%s", request_id)
            return data

    @mcp.tool(
        name="pokemon_battle_profile",
        title="Pokémon battle profile",
        description="Return life (HP), base stats, typing, and abilities for one Pokémon.",
        structured_output=True,
    )
    async def pokemon_battle_profile(name_or_id: str) -> dict[str, Any]:
        """Provide battle-oriented profile for Pokémon questions about strengths and life."""

        request_id = new_request_id()
        started = log_operation_start(
            "pokemon_battle_profile",
            request_id,
            {"name_or_id": name_or_id},
        )
        try:
            normalized = normalize_name_or_id(name_or_id, settings)
            payload = await client.get_pokemon(normalized)
            data = build_battle_profile(payload)
            log_operation_success("pokemon_battle_profile", request_id, started)
            return _ok_payload(data, request_id)
        except Exception as exc:
            data = error_payload(exc, request_id)
            log_operation_error(
                "pokemon_battle_profile",
                request_id,
                started,
                str(data.get("error", {}).get("code", "unknown_error")),
            )
            logger.exception("pokemon_battle_profile failed request_id=%s", request_id)
            return data

    @mcp.tool(
        name="pokemon_strengths_weaknesses",
        title="Pokémon strengths and weaknesses",
        description="Return offensive strengths and defensive weaknesses/resistances/immunities.",
        structured_output=True,
    )
    async def pokemon_strengths_weaknesses(name_or_id: str) -> dict[str, Any]:
        """Answer matchup-focused questions for a given Pokémon."""

        request_id = new_request_id()
        started = log_operation_start(
            "pokemon_strengths_weaknesses",
            request_id,
            {"name_or_id": name_or_id},
        )
        try:
            normalized = normalize_name_or_id(name_or_id, settings)
            pokemon_payload = await client.get_pokemon(normalized)
            relations = await _type_relations_for_pokemon(client, pokemon_payload)
            data = build_type_matchup(pokemon_payload, relations)
            log_operation_success("pokemon_strengths_weaknesses", request_id, started)
            return _ok_payload(data, request_id)
        except Exception as exc:
            data = error_payload(exc, request_id)
            log_operation_error(
                "pokemon_strengths_weaknesses",
                request_id,
                started,
                str(data.get("error", {}).get("code", "unknown_error")),
            )
            logger.exception("pokemon_strengths_weaknesses failed request_id=%s", request_id)
            return data

    @mcp.tool(
        name="pokemon_compare",
        title="Compare two Pokémon",
        description="Compare two Pokémon by base stats and identify strengths side-by-side.",
        structured_output=True,
    )
    async def pokemon_compare(first_pokemon: str, second_pokemon: str) -> dict[str, Any]:
        """Support direct strength/life comparison between two Pokémon."""

        request_id = new_request_id()
        started = log_operation_start(
            "pokemon_compare",
            request_id,
            {"first_pokemon": first_pokemon, "second_pokemon": second_pokemon},
        )
        try:
            first = normalize_name_or_id(first_pokemon, settings)
            second = normalize_name_or_id(second_pokemon, settings)
            first_payload = await client.get_pokemon(first)
            second_payload = await client.get_pokemon(second)
            data = compare_pokemon(first_payload, second_payload)
            log_operation_success("pokemon_compare", request_id, started)
            return _ok_payload(data, request_id)
        except Exception as exc:
            data = error_payload(exc, request_id)
            log_operation_error(
                "pokemon_compare",
                request_id,
                started,
                str(data.get("error", {}).get("code", "unknown_error")),
            )
            logger.exception("pokemon_compare failed request_id=%s", request_id)
            return data
