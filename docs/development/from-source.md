# Development from Source

From the project root, install Python 3.10+ and [Deno](https://deno.land/) 2+, then set up the Python environment:

```bash
uv sync
uv run fast-rlm --help
```

The Python package looks for the bundled TypeScript engine in a wheel, or the engine in the project root when developing from source. Bun is only needed for the interactive viewer. Install the [credentials for your backend](../guide/configuration.md#model-names) before running a model.

## Run an example

```bash
uv run fast-rlm "What is 2 + 3?" --primary-agent z-ai/glm-5
```

This calls the selected model. The standalone `deno task test_counting_r` also calls a model, using `test_counting_r.config.yaml`; it is not an offline unit test. For a direct `deno task subagent` run, set `primary_agent` in the engine's `rlm_config.yaml` or supply `--config` with your own YAML.

## Where to make changes

| Path | What lives there |
|---|---|
| `fast_rlm/` | Python API (`run`, `Session`, `RLMConfig`), subprocess launcher, and `fast-rlm` / `fast-rlm-log` entry points |
| `src/` | Deno engine: recursion, Pyodide REPL, model backends, logging and session state |
| `tests/` | Python and Deno tests |
| `tui_log_viewer/` | Bun / OpenTUI log viewer |
| `benchmarks/` | [Evaluation scripts](benchmarks.md) |
| `docs/`, `mkdocs.yml` | MkDocs Material source and navigation |

To check documentation changes without touching an existing `site/`, install `mkdocs-material` in a docs environment and build to a fresh directory:

```bash
mkdocs build --strict --site-dir "$(mktemp -d)"
```
