"""Logging setup for MCP server runtime."""

import logging


def configure_logging() -> None:
    """Configure process logging to stderr with a compact structured format."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
