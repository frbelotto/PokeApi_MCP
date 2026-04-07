"""Executable entrypoint for the PokeAPI MCP server."""

from __future__ import annotations

import logging

from pokeapi_mcp.config import get_settings
from pokeapi_mcp.logging_config import configure_logging
from pokeapi_mcp.server import create_server

logger = logging.getLogger(__name__)


def main() -> None:
    """Start the server with the configured MCP transport."""

    configure_logging()
    settings = get_settings()

    if settings.transport == "streamable-http":
        logger.info(
            "Starting MCP server on streamable-http at http://%s:%s%s",
            settings.host,
            settings.port,
            settings.streamable_http_path,
        )
    else:
        logger.info("Starting MCP server with transport=%s", settings.transport)

    mcp = create_server()
    mcp.run(transport=settings.transport)


if __name__ == "__main__":
    main()
