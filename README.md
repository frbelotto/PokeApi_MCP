# PokeAPI MCP Server

Model Context Protocol (MCP) server that exposes Pokémon data from [PokeAPI](https://pokeapi.co/) as:

- **Tools** for model-driven actions
- **Resources** for contextual reads
- **Prompts** for user-invoked workflows

## Current status

Initial implementation in progress.

Implemented so far:

- Python package scaffold (`src/pokeapi_mcp`)
- MCP bootstrap with `streamable-http` transport support
- Async PokeAPI client with retry + in-memory TTL cache
- Initial tool/resource/prompt registration

## Local development

Create environment and install dependencies with UV:

- `uv sync`

Run the server:

- `uv run pokeapi-mcp`

## Environment configuration

Optional environment variables (prefix: `POKEAPI_MCP_`):

- `TRANSPORT` (`streamable-http`, `stdio`, `sse`)
- `POKEAPI_BASE_URL`
- `REQUEST_TIMEOUT_SECONDS`
- `MAX_RETRIES`
- `CACHE_TTL_SECONDS`
- `DEFAULT_PAGE_LIMIT`
- `MAX_PAGE_LIMIT`
- `USER_AGENT`
