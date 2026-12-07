# Configuration

Set `primary_agent` to the model you want to run. Leave `sub_agent` out to use the same model for child agents.

```python
from fast_rlm import RLMConfig, run

config = RLMConfig(primary_agent="z-ai/glm-5", max_global_calls=8)
result = run("Count the r's in cherry, pear, and strawberry.", config=config)
```

## Fields

| Field | Default | What it controls |
|---|---|---|
| `primary_agent` | Required | Root model or agent selector. |
| `sub_agent` | Same as `primary_agent` | Model for delegated work. |
| `max_depth` | `3` | Recursion limit; the root is at depth zero. |
| `max_calls_per_subagent` | `20` | Step budget for each agent. |
| `max_global_calls` | No limit; `50` if either selector uses ACP | Call budget shared by root and children. |
| `truncate_len` | `10000` | Characters of REPL output shown per step. The variable in the REPL is not shortened. |
| `max_money_spent` | `0.2` | Soft limit in USD, based on reported cost. |
| `max_completion_tokens` | `50000` | Cumulative completion tokens across the run. |
| `max_prompt_tokens` | `200000` | Per-call limit on reported input **plus output**, not a running total. |
| `api_max_retries` | `3` | Retry setting for API requests. |
| `api_timeout_ms` | `30000` from YAML; `600000` on a bare `RLMConfig()` | API request timeout in milliseconds. CLI agent turns have their own timeout. |
| `enable_tools` / `enable_structured_io` | `True` / `True` | Enable Python tool support and structured I/O, respectively. |
| `inherit_tools` / `inherit_mcp` | `False` / `False` | Give children the parent's Python tools or MCP access when the parent does not specify a list. An explicit empty list grants none. |
| `enable_compression_guard` | `True` | Ask for confirmation before delegating a large, barely shortened context. |
| `compression_min_chars` / `compression_ratio` | `5000` / `0.6` | Size and relative-length thresholds for that check. |
| `cli_agents` / `acp_agents` | `None` / `None` | Register a named adapter or replace a built-in preset. |
| `cli_minimal` | `False` | Enable the CLI preset's optional minimal mode. For Claude Code this requires API billing. |
| `cli_allow_api_key` | `False` | Allow a CLI to start with an otherwise refused billing key. |

For CLI native tool detection, use a plain config dict: `{"primary_agent": "cli:codex?model=gpt-5.5-codex", "cli_native_tools": "error"}`. This engine setting accepts `"error"` (default), `"warn"` or `"off"`; it is not a Python dataclass field.

!!! warning "A dollar budget is not a billing ceiling"
    fast-rlm checks spend after a call returns. The last call and calls already in flight can take the run over budget. If the backend reports no cost, the dollar limit cannot stop it. Use `max_global_calls` to bound calls, especially on ACP, which reports neither cost nor tokens. Each run gets a new budget.

## How config merging works

A dict overrides just the keys you supply in the engine's `rlm_config.yaml`. `RLMConfig.default()` reads that YAML into a dataclass you can edit. Passing a dataclass sends **all** its fields, so `RLMConfig(...)` uses the constructor defaults rather than inheriting individual YAML settings. `instruction`, `tools`, `output_schema` and `log_dir` are arguments to [`run()`](../getting-started/quickstart.md#parameters), not config fields.

## Model names

| To use | Set `primary_agent` to | Authentication |
|---|---|---|
| OpenRouter (default endpoint) | A listed model, e.g. `z-ai/glm-5` | `RLM_MODEL_API_KEY`, then `OPENAI_API_KEY`, then `OPENROUTER_API_KEY` |
| Another OpenAI-compatible endpoint | The endpoint's own model ID | Same key order; set `RLM_MODEL_BASE_URL` |
| Vertex AI | `vertex/google/gemini-2.5-flash`, for example | Google ADC and `GOOGLE_CLOUD_PROJECT`; `vertex=True` selects Vertex for API models run through Python |
| Native Anthropic | `claude-…` or `anthropic/claude-…` | `ANTHROPIC_API_KEY` or `RLM_ANTHROPIC_API_KEY`; without a native key the model goes to the compatible endpoint |
| [CLI agent](cli-agents.md) | `cli:claude-code?model=sonnet`, for example | Install and log in to the agent CLI; name a model for built-in presets |
| [ACP agent](acp-agents.md) | `acp:opencode`, for example | Install the adapter with `fast-rlm acp install` and log in to the underlying agent |

Use model IDs available to your account. OpenRouter lists its current IDs in the [model catalog](https://openrouter.ai/models).
