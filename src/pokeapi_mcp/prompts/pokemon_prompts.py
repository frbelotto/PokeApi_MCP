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

    @mcp.prompt(
        name="pokemon_strengths_report",
        title="Pokémon strengths report",
        description="Generate a strengths/weaknesses report focused on battle decisions.",
    )
    def pokemon_strengths_report(name_or_id: str) -> str:
        """Build a prompt for deep Pokémon strengths and life-stat analysis."""

        return (
            "You are a Pokémon specialist assistant. "
            f"Analyze Pokémon '{name_or_id}' focusing only on Pokémon domain "
            "knowledge: life (HP), offensive strengths, defensive weaknesses, "
            "speed profile, and useful battle role. "
            "Keep the response objective and actionable."
        )

    @mcp.prompt(
        name="pokemon_matchup_advisor",
        title="Pokémon matchup advisor",
        description="Create attacker-vs-defender matchup guidance between two Pokémon.",
    )
    def pokemon_matchup_advisor(attacker: str, defender: str) -> str:
        """Build a prompt for head-to-head Pokémon matchup recommendation."""

        return (
            "You are a Pokémon matchup advisor. "
            f"Compare attacker '{attacker}' against defender '{defender}' "
            "using only Pokémon facts. "
            "Explain likely advantages, threats, and whether the matchup is favorable."
        )

    @mcp.prompt(
        name="pokemon_team_role_explainer",
        title="Pokémon team role explainer",
        description="Explain the best team role for a Pokémon based on stats and typing.",
    )
    def pokemon_team_role_explainer(name_or_id: str) -> str:
        """Build a prompt for team role explanation in Pokémon-only context."""

        return (
            "You are a competitive Pokémon team builder. "
            f"For Pokémon '{name_or_id}', explain the best role (sweeper, wall, support, etc.) "
            "based on life, base stats, typing, and matchup profile."
        )
