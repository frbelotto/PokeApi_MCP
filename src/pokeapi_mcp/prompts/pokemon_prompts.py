"""Prompt registration for common Pokémon workflows."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register_pokemon_prompts(mcp: FastMCP) -> None:
    """Register reusable prompt templates for Pokémon tasks."""

    @mcp.prompt(
        name="pokemon_battle_brief",
        title="Pokémon battle brief",
        description="Create a concise battle-oriented briefing for a given Pokémon.",
    )
    def pokemon_battle_brief(name_or_id: str) -> str:
        """Build prompt text for strategic analysis by name or id."""

        return (
            "You are a competitive Pokémon analyst. "
            f"Create a battle brief for Pokémon '{name_or_id}', including: "
            "typing strengths/weaknesses, likely role, and practical matchup notes."
        )
