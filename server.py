#!/usr/bin/env python3
"""MCP server wrapping the Langfuse CLI (langfuse-cli).

Exposes read-only Langfuse operations as MCP tools: traces, observations,
sessions, prompts, datasets, scores, and metrics.

Requires: npx langfuse-cli (Node.js 18+)
Auth: LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY, LANGFUSE_HOST env vars.
"""

import json
import os
import subprocess
import sys
from typing import Any


def run_langfuse(*args: str) -> dict[str, Any]:
    """Run a langfuse-cli command and return parsed JSON output."""
    host = os.environ.get("LANGFUSE_HOST", "https://cloud.langfuse.com")
    public_key = os.environ.get("LANGFUSE_PUBLIC_KEY", "")
    secret_key = os.environ.get("LANGFUSE_SECRET_KEY", "")
    # langfuse-cli uses basic auth: public_key:secret_key
    bearer_token = f"{public_key}:{secret_key}" if public_key and secret_key else ""
    auth_args = []
    if host:
        auth_args.extend(["--server", host])
    if bearer_token:
        auth_args.extend(["--bearer-token", bearer_token])
    cmd = ["npx", "langfuse-cli", *args, *auth_args, "--json"]
    env = {**os.environ}
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out after 60s"}

    output = result.stdout.strip()
    if not output:
        if result.stderr:
            # Filter out npx noise
            stderr = "\n".join(
                line for line in result.stderr.strip().split("\n")
                if not line.startswith("npx: installed") and not line.startswith("npm warn")
            ).strip()
            if stderr:
                return {"error": stderr}
        return {"error": "No output from langfuse-cli"}
    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return {"raw_output": output}


# Read-only tool definitions
TOOLS = [
    # --- Traces ---
    {
        "name": "langfuse_traces_list",
        "description": "List traces from Langfuse. Supports filtering by name, user, session, tags, time range, and environment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Filter by trace name"},
                "user_id": {"type": "string", "description": "Filter by user ID"},
                "session_id": {"type": "string", "description": "Filter by session ID"},
                "from_timestamp": {"type": "string", "description": "Only traces on or after this ISO 8601 datetime"},
                "to_timestamp": {"type": "string", "description": "Only traces before this ISO 8601 datetime"},
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Only traces including all of these tags"},
                "environment": {"type": "array", "items": {"type": "string"}, "description": "Filter by environment (e.g. production, staging)"},
                "version": {"type": "string", "description": "Filter by version"},
                "release": {"type": "string", "description": "Filter by release"},
                "order_by": {"type": "string", "description": "Sort order: [field].[asc/desc] e.g. timestamp.desc"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    {
        "name": "langfuse_traces_get",
        "description": "Get a specific trace by ID. Returns full trace with observations, scores, and metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "trace_id": {"type": "string", "description": "The trace ID"},
            },
            "required": ["trace_id"],
        },
    },
    # --- Observations ---
    {
        "name": "langfuse_observations_list",
        "description": "List observations (spans, generations, events). Filter by trace, name, type, level, time range.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "trace_id": {"type": "string", "description": "Filter by trace ID"},
                "name": {"type": "string", "description": "Filter by observation name"},
                "type": {"type": "string", "description": "Filter by type: SPAN, GENERATION, or EVENT"},
                "level": {"type": "string", "description": "Filter by level: DEBUG, DEFAULT, WARNING, ERROR"},
                "user_id": {"type": "string", "description": "Filter by user ID"},
                "from_start_time": {"type": "string", "description": "Only observations on or after this ISO 8601 datetime"},
                "to_start_time": {"type": "string", "description": "Only observations before this ISO 8601 datetime"},
                "environment": {"type": "array", "items": {"type": "string"}, "description": "Filter by environment"},
                "version": {"type": "string", "description": "Filter by version"},
                "parent_observation_id": {"type": "string", "description": "Filter by parent observation ID"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    {
        "name": "langfuse_observations_get",
        "description": "Get a specific observation by ID.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "observation_id": {"type": "string", "description": "The observation ID"},
            },
            "required": ["observation_id"],
        },
    },
    # --- Sessions ---
    {
        "name": "langfuse_sessions_list",
        "description": "List sessions. Filter by time range and environment.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "from_timestamp": {"type": "string", "description": "Only sessions created on or after this ISO 8601 datetime"},
                "to_timestamp": {"type": "string", "description": "Only sessions created before this ISO 8601 datetime"},
                "environment": {"type": "array", "items": {"type": "string"}, "description": "Filter by environment"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    {
        "name": "langfuse_sessions_get",
        "description": "Get a specific session by ID with its traces.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string", "description": "The session ID"},
            },
            "required": ["session_id"],
        },
    },
    # --- Prompts ---
    {
        "name": "langfuse_prompts_list",
        "description": "List prompt names with versions and labels.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Filter by prompt name"},
                "label": {"type": "string", "description": "Filter by label"},
                "tag": {"type": "string", "description": "Filter by tag"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    {
        "name": "langfuse_prompts_get",
        "description": "Get a specific prompt by name. Optionally specify version or label.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt_name": {"type": "string", "description": "The prompt name"},
                "version": {"type": "integer", "description": "Specific version number"},
                "label": {"type": "string", "description": "Label (defaults to 'production' if no label or version set)"},
            },
            "required": ["prompt_name"],
        },
    },
    # --- Datasets ---
    {
        "name": "langfuse_datasets_list",
        "description": "List all datasets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    {
        "name": "langfuse_datasets_get",
        "description": "Get a specific dataset by name.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dataset_name": {"type": "string", "description": "The dataset name"},
            },
            "required": ["dataset_name"],
        },
    },
    {
        "name": "langfuse_dataset_runs_list",
        "description": "Get runs for a specific dataset.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dataset_name": {"type": "string", "description": "The dataset name"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
            "required": ["dataset_name"],
        },
    },
    {
        "name": "langfuse_dataset_run_get",
        "description": "Get a specific dataset run and its items.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dataset_name": {"type": "string", "description": "The dataset name"},
                "run_name": {"type": "string", "description": "The run name"},
            },
            "required": ["dataset_name", "run_name"],
        },
    },
    {
        "name": "langfuse_dataset_items_list",
        "description": "List dataset items. Optionally filter by dataset name, source trace/observation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dataset_name": {"type": "string", "description": "Filter by dataset name"},
                "source_trace_id": {"type": "string", "description": "Filter by source trace ID"},
                "source_observation_id": {"type": "string", "description": "Filter by source observation ID"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    # --- Scores ---
    {
        "name": "langfuse_scores_list",
        "description": "List scores. Filter by trace, session, name, source, data type, time range.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "trace_id": {"type": "string", "description": "Filter by trace ID"},
                "session_id": {"type": "string", "description": "Filter by session ID"},
                "observation_id": {"type": "string", "description": "Filter by observation ID (comma-separated for multiple)"},
                "name": {"type": "string", "description": "Filter by score name"},
                "source": {"type": "string", "description": "Filter by source: API, ANNOTATION, EVAL"},
                "data_type": {"type": "string", "description": "Filter by data type: NUMERIC, BOOLEAN, CATEGORICAL"},
                "from_timestamp": {"type": "string", "description": "Only scores created on or after this ISO 8601 datetime"},
                "to_timestamp": {"type": "string", "description": "Only scores created before this ISO 8601 datetime"},
                "environment": {"type": "array", "items": {"type": "string"}, "description": "Filter by environment"},
                "limit": {"type": "integer", "description": "Items per page (default 10)", "default": 10},
                "page": {"type": "integer", "description": "Page number, starts at 1", "default": 1},
            },
        },
    },
    # --- Metrics ---
    {
        "name": "langfuse_metrics_list",
        "description": "Query aggregated metrics from Langfuse. Supports observations, scores-numeric, and scores-categorical views with dimensions, measures, filters, and time granularity.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "JSON string of the metrics query object. See langfuse metrics API docs for structure."},
            },
            "required": ["query"],
        },
    },
]


def _build_args(arguments: dict, key: str, flag: str | None = None) -> list[str]:
    """Build CLI args from an argument dict entry."""
    val = arguments.get(key)
    if val is None:
        return []
    cli_flag = flag or f"--{key.replace('_', '-')}"
    if isinstance(val, list):
        args = []
        for item in val:
            args.extend([cli_flag, str(item)])
        return args
    return [cli_flag, str(val)]


def handle_tool_call(name: str, arguments: dict) -> str:
    """Execute a tool and return the result as a string."""

    if name == "langfuse_traces_list":
        args = ["api", "traces", "list"]
        for key in ("name", "user_id", "session_id", "from_timestamp", "to_timestamp",
                     "version", "release", "order_by", "limit", "page"):
            args.extend(_build_args(arguments, key))
        for key in ("tags", "environment"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_traces_get":
        result = run_langfuse("api", "traces", "get", arguments["trace_id"])

    elif name == "langfuse_observations_list":
        args = ["api", "observations", "list"]
        for key in ("trace_id", "name", "type", "level", "user_id",
                     "from_start_time", "to_start_time", "version",
                     "parent_observation_id", "limit", "page"):
            args.extend(_build_args(arguments, key))
        args.extend(_build_args(arguments, "environment"))
        result = run_langfuse(*args)

    elif name == "langfuse_observations_get":
        result = run_langfuse("api", "observations", "get", arguments["observation_id"])

    elif name == "langfuse_sessions_list":
        args = ["api", "sessions", "list"]
        for key in ("from_timestamp", "to_timestamp", "limit", "page"):
            args.extend(_build_args(arguments, key))
        args.extend(_build_args(arguments, "environment"))
        result = run_langfuse(*args)

    elif name == "langfuse_sessions_get":
        result = run_langfuse("api", "sessions", "get", arguments["session_id"])

    elif name == "langfuse_prompts_list":
        args = ["api", "prompts", "list"]
        for key in ("name", "label", "tag", "limit", "page"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_prompts_get":
        args = ["api", "prompts", "get", arguments["prompt_name"]]
        for key in ("version", "label"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_datasets_list":
        args = ["api", "datasets", "list"]
        for key in ("limit", "page"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_datasets_get":
        result = run_langfuse("api", "datasets", "get-v2", arguments["dataset_name"])

    elif name == "langfuse_dataset_runs_list":
        args = ["api", "datasets", "get-get-runs", arguments["dataset_name"]]
        for key in ("limit", "page"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_dataset_run_get":
        result = run_langfuse("api", "datasets", "get-get-run",
                              arguments["dataset_name"], arguments["run_name"])

    elif name == "langfuse_dataset_items_list":
        args = ["api", "dataset-items", "list"]
        for key in ("dataset_name", "source_trace_id", "source_observation_id", "limit", "page"):
            args.extend(_build_args(arguments, key))
        result = run_langfuse(*args)

    elif name == "langfuse_scores_list":
        args = ["api", "score-v2s", "get-scores"]
        for key in ("trace_id", "session_id", "observation_id", "name", "source",
                     "data_type", "from_timestamp", "to_timestamp", "limit", "page"):
            args.extend(_build_args(arguments, key))
        args.extend(_build_args(arguments, "environment"))
        result = run_langfuse(*args)

    elif name == "langfuse_metrics_list":
        query = arguments.get("query", "{}")
        result = run_langfuse("api", "metrics-v2s", "list", "--query", query)

    else:
        result = {"error": f"Unknown tool: {name}"}

    return json.dumps(result, indent=2)


def main():
    """MCP stdio server main loop."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue

        method = request.get("method", "")
        req_id = request.get("id")

        if method == "initialize":
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "langfuse", "version": "0.1.0"},
                },
            }
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": TOOLS},
            }
        elif method == "tools/call":
            tool_name = request.get("params", {}).get("name", "")
            tool_args = request.get("params", {}).get("arguments", {})
            try:
                result_text = handle_tool_call(tool_name, tool_args)
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": result_text}],
                    },
                }
            except Exception as e:
                response = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error: {e}"}],
                        "isError": True,
                    },
                }
        else:
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown method: {method}"},
            }

        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
