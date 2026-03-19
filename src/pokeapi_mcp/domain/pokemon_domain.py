"""Domain transformations focused on Pokémon battle-related questions."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from pokeapi_mcp.errors import ValidationInputError

POKEMON_STATS = {
    "hp",
    "attack",
    "defense",
    "special-attack",
    "special-defense",
    "speed",
}

ALL_DAMAGE_TYPES = [
    "normal",
    "fire",
    "water",
    "electric",
    "grass",
    "ice",
    "fighting",
    "poison",
    "ground",
    "flying",
    "psychic",
    "bug",
    "rock",
    "ghost",
    "dragon",
    "dark",
    "steel",
    "fairy",
]


def _base_stats_map(pokemon_payload: dict[str, Any]) -> dict[str, int]:
    stats: dict[str, int] = {}
    for item in pokemon_payload.get("stats", []):
        name = item.get("stat", {}).get("name", "")
        if name in POKEMON_STATS:
            stats[name] = int(item.get("base_stat", 0))

    missing = POKEMON_STATS - set(stats)
    if missing:
        raise ValidationInputError(
            code="invalid_pokemon_payload",
            message="Pokémon payload is missing expected base stats.",
            details={"missing_stats": sorted(missing)},
        )

    return stats


def build_battle_profile(pokemon_payload: dict[str, Any]) -> dict[str, Any]:
    """Build a compact battle-oriented profile with life and strengths baseline."""

    stats = _base_stats_map(pokemon_payload)
    abilities = [a["ability"]["name"] for a in pokemon_payload.get("abilities", [])]
    types = [t["type"]["name"] for t in pokemon_payload.get("types", [])]

    total_base_stats = sum(stats.values())

    return {
        "name": pokemon_payload.get("name"),
        "id": pokemon_payload.get("id"),
        "height": pokemon_payload.get("height"),
        "weight": pokemon_payload.get("weight"),
        "base_stats": {
            "hp": stats["hp"],
            "attack": stats["attack"],
            "defense": stats["defense"],
            "special_attack": stats["special-attack"],
            "special_defense": stats["special-defense"],
            "speed": stats["speed"],
            "total": total_base_stats,
        },
        "types": types,
        "abilities": abilities,
    }


def build_type_matchup(
    pokemon_payload: dict[str, Any],
    type_relations_by_type: dict[str, dict[str, list[str]]],
) -> dict[str, Any]:
    """Build offensive strengths and defensive weaknesses/resistances/immunities."""

    pokemon_types = [t["type"]["name"] for t in pokemon_payload.get("types", [])]
    if not pokemon_types:
        raise ValidationInputError(
            code="invalid_pokemon_payload",
            message="Pokémon payload does not include types.",
        )

    offensive_double_damage_to: set[str] = set()
    defensive_multiplier: dict[str, float] = defaultdict(lambda: 1.0)

    for current_type in pokemon_types:
        rel = type_relations_by_type.get(current_type, {})
        offensive_double_damage_to.update(rel.get("double_damage_to", []))

        for attack_type in ALL_DAMAGE_TYPES:
            if attack_type in rel.get("double_damage_from", []):
                defensive_multiplier[attack_type] *= 2.0
            elif attack_type in rel.get("half_damage_from", []):
                defensive_multiplier[attack_type] *= 0.5
            elif attack_type in rel.get("no_damage_from", []):
                defensive_multiplier[attack_type] *= 0.0

    weaknesses = sorted([k for k, v in defensive_multiplier.items() if v > 1.0])
    resistances = sorted([k for k, v in defensive_multiplier.items() if 0.0 < v < 1.0])
    immunities = sorted([k for k, v in defensive_multiplier.items() if v == 0.0])

    return {
        "name": pokemon_payload.get("name"),
        "types": pokemon_types,
        "offensive_strengths": sorted(offensive_double_damage_to),
        "defensive_weaknesses": weaknesses,
        "defensive_resistances": resistances,
        "defensive_immunities": immunities,
    }


def compare_pokemon(pokemon_a: dict[str, Any], pokemon_b: dict[str, Any]) -> dict[str, Any]:
    """Compare two Pokémon by base stats and identify winners by stat."""

    stats_a = _base_stats_map(pokemon_a)
    stats_b = _base_stats_map(pokemon_b)

    winners: dict[str, str] = {}
    for stat_key in sorted(POKEMON_STATS):
        if stats_a[stat_key] > stats_b[stat_key]:
            winners[stat_key] = str(pokemon_a.get("name"))
        elif stats_b[stat_key] > stats_a[stat_key]:
            winners[stat_key] = str(pokemon_b.get("name"))
        else:
            winners[stat_key] = "tie"

    total_a = sum(stats_a.values())
    total_b = sum(stats_b.values())

    overall: str
    if total_a > total_b:
        overall = str(pokemon_a.get("name"))
    elif total_b > total_a:
        overall = str(pokemon_b.get("name"))
    else:
        overall = "tie"

    return {
        "pokemon_a": {"name": pokemon_a.get("name"), "base_stats": stats_a, "total": total_a},
        "pokemon_b": {"name": pokemon_b.get("name"), "base_stats": stats_b, "total": total_b},
        "winners_by_stat": winners,
        "overall_winner": overall,
    }
