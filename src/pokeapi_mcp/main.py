"""Executable entrypoint for the PokeAPI MCP server."""

from __future__ import annotations

from pokeapi_mcp.config import get_settings
from pokeapi_mcp.logging_config import configure_logging
from pokeapi_mcp.server import create_server


def main() -> None:
    """Start the server with the configured MCP transport."""

    configure_logging()
    settings = get_settings()

    mcp = create_server()
    mcp.run(transport=settings.transport)


if __name__ == "__main__":
    main()
