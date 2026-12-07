# Quick Start

![Quickstart](../images/quickstart.jpeg)

## Basic usage

```python
from fast_rlm import RLMConfig, run

config = RLMConfig(primary_agent="z-ai/glm-5")
result = run("Count the r's in cherry, pear, and strawberry.", config=config)
print(result["results"])   # the final answer
print(result["usage"])     # reported tokens and cost
print(result["log_file"])  # path to the JSONL transcript
```

There is no default model. Pick one you can access and set the [credentials for its backend](../guide/configuration.md#model-names). The examples below reuse `config`.

## From the command line

```bash
fast-rlm "Count the r's in cherry, pear, and strawberry." --primary-agent z-ai/glm-5
```

To ask about a file, put the instruction first and pass the path with `--input-file`:

```bash
printf 'name,count\npear,2\ncherry,3\n' > fruit.csv
fast-rlm "How many pieces of fruit are there?" --input-file fruit.csv --primary-agent z-ai/glm-5 -q
```

`-q` prints just the result. `fast-rlm --help` lists the available flags. The Python equivalent is:

```python
result = run(input_file="fruit.csv", instruction="How many pieces of fruit are there?", config=config)
```

JSON and YAML files are parsed; JSONL and NDJSON become lists. Other files, including CSV, are passed as text with a format hint. With a dict from a file, the loader also inserts the instruction if the dict has no `instruction` key.

## Structured input & output

### Structured input

The REPL can work with a Python dict or list directly. If your data already has structure, there is no need to turn it into a string:

```python
result = run(
    {"counts": {"pear": 2, "cherry": 3}},
    instruction="Add the counts and return the total.",
    output_schema=int,
    config=config,
)
print(result["results"])  # expected: 5
```

For longer documents, pass the whole text as `query` or use `input_file`. It lives in the REPL as `context`, so the agent can search and slice it without putting the whole document into a model call. Input size is still limited by available memory.

### Structured output

`output_schema` validates the value passed to `FINAL`. If it doesn't match, the agent gets validation errors and can retry within its remaining steps. Pass a primitive such as `int`, a JSON Schema dict, or a Pydantic model or generic. Install Pydantic separately if you use its types. The result is ordinary data, not a model instance.

A parent can constrain a child's answer the same way, using a JSON Schema inside the REPL:

```repl
total = await llm_query("Add 2 and 3.", {"type": "integer"})
```

## Parameters

| Argument | When to use it |
|---|---|
| `query` or `input_file` | Provide exactly one: text, a dict, a list, or a file path via `input_file`. |
| `config` | An `RLMConfig` or dict with a root model. See [Configuration](../guide/configuration.md). |
| `instruction` | Append a directive to the root agent's prompt. It does not propagate to children. |
| `output_schema` | Require a particular shape for the final result. |
| `prefix`, `log_dir` | Name the log and choose its directory (default: `logs/` under the current directory). |
| `tools`, `env_variables`, `mcp_servers` | Expose Python functions, selected environment variables, or MCP servers. See [Advanced Customization](../guide/advanced.md). |
| `llm_kwargs`, `vertex` | Supply extra chat-completion parameters or select Vertex AI. Supported parameters depend on the backend. |
| `verbosity`, `verbose`, `on_step` | Control output and receive progress events (below). |
| `session_dir`, `session_id`, `add_session_code_to_context` | Reuse root state across calls. See [Resumable Sessions](../guide/sessions.md). |

## Progress and quiet mode

`verbosity="full"` is the default. Use `"summary"` for the answer and usage, or `"silent"` to suppress engine output. The equivalent levels are `2`, `1` and `0`. `verbosity` takes precedence over the older `verbose` boolean.

```python
def progress(event):
    if event["event_type"] == "execution_result":
        print("Finished step", event["step"], "at depth", event["depth"])

result = run("What is 2 + 3?", config=config, verbosity="silent", on_step=progress)
```

The callback runs in a background thread and can receive events from child agents too. It works even in silent mode.
