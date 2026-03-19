# PokeAPI MCP Server

Model Context Protocol (MCP) server that exposes Pokémon data from [PokeAPI](https://pokeapi.co/) as:

- **Tools** for model-driven actions
- **Resources** for contextual reads
- **Prompts** for user-invoked workflows

This server is designed **exclusively** to answer Pokémon-related questions (for example: life/HP, strengths, weaknesses, typing, and battle comparisons).

## Current status

Multi-phase baseline implemented (Phases 1–5 initial scope).

Implemented highlights:

- Python package scaffold (`src/pokeapi_mcp`)
- MCP bootstrap with `streamable-http` transport support
- Async PokeAPI client with retry + in-memory TTL cache
- Input normalization and standardized error payloads
- Operation tracing with request IDs and elapsed time
- Domain-focused battle analytics tools and resources

### Available tools

- `pokemon_get` — raw Pokémon payload by id/name
- `pokemon_list` — paginated Pokémon listing
- `pokemon_battle_profile` — life (HP), base stats, types, abilities
- `pokemon_strengths_weaknesses` — offensive strengths and defensive matchup profile
- `pokemon_compare` — side-by-side stat comparison between two Pokémon

### Available resources

- `pokeapi://pokemon/{name_or_id}`
- `pokeapi://pokemon/{name_or_id}/battle-profile`
- `pokeapi://pokemon/{name_or_id}/matchup`

### Available prompts

- `pokemon_battle_brief`
- `pokemon_strengths_report`
- `pokemon_matchup_advisor`
- `pokemon_team_role_explainer`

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
- `MAX_IDENTIFIER_LENGTH`
- `MAX_CONCURRENT_UPSTREAM_REQUESTS`
- `USER_AGENT`

## Notes

- The server intentionally avoids non-Pokémon domains.
- The best way to validate interactively is through MCP Inspector after starting the server.
