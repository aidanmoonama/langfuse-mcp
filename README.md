# langfuse-mcp

A read-only [MCP](https://modelcontextprotocol.io/) server for [Langfuse](https://langfuse.com), wrapping the official [`langfuse-cli`](https://github.com/langfuse/langfuse-cli).

Gives Claude Code (or any MCP client) access to your Langfuse observability data — traces, observations, sessions, prompts, datasets, scores, and metrics.

## Requirements

- Python 3.10+
- Node.js 18+ (for `npx langfuse-cli`)

## Setup

Add to your Claude Code config (`~/.claude.json`):

```json
{
  "mcpServers": {
    "langfuse": {
      "type": "stdio",
      "command": "python3",
      "args": ["/path/to/langfuse-mcp/server.py"],
      "env": {
        "LANGFUSE_PUBLIC_KEY": "pk-lf-...",
        "LANGFUSE_SECRET_KEY": "sk-lf-...",
        "LANGFUSE_HOST": "https://us.cloud.langfuse.com"
      }
    }
  }
}
```

## Available Tools

All tools are **read-only** — no mutations.

| Tool | Description |
|------|-------------|
| `langfuse_list_traces` | List traces with optional filters (name, user, session, tags, timestamp) |
| `langfuse_get_trace` | Get a single trace by ID |
| `langfuse_list_observations` | List observations with optional filters |
| `langfuse_get_observation` | Get a single observation by ID |
| `langfuse_list_sessions` | List sessions |
| `langfuse_get_session` | Get a single session by ID |
| `langfuse_list_prompts` | List prompts |
| `langfuse_get_prompt` | Get a prompt by name (and optional version) |
| `langfuse_list_datasets` | List datasets |
| `langfuse_get_dataset` | Get a dataset by name |
| `langfuse_list_dataset_runs` | List runs for a dataset |
| `langfuse_get_dataset_run` | Get a specific dataset run |
| `langfuse_list_dataset_items` | List items in a dataset |
| `langfuse_list_scores` | List scores with optional filters |
| `langfuse_list_metrics` | List daily metrics |

## License

MIT
