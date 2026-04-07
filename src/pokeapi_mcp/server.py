"""MCP server factory and capability registration."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from pokeapi_mcp.client.pokeapi_client import PokeApiClient
from pokeapi_mcp.config import get_settings
from pokeapi_mcp.prompts.pokemon_prompts import register_pokemon_prompts
from pokeapi_mcp.resources.pokemon_resources import register_pokemon_resources
from pokeapi_mcp.tools.pokemon_tools import register_pokemon_tools


def create_server() -> FastMCP:
    """Create and configure the MCP server instance."""

    settings = get_settings()
    mcp = FastMCP(
        name=settings.app_name,
        host=settings.host,
        port=settings.port,
        streamable_http_path=settings.streamable_http_path,
    )

    client = PokeApiClient(settings)
    register_pokemon_tools(mcp, client, settings)
    register_pokemon_resources(mcp, client, settings)
    register_pokemon_prompts(mcp)

    return mcp
