# Benchmarks

## Five ledger questions (offline)

Use `benchmarks/ledger_benchmark.py` to print five fixed questions about a CSV ledger. Each asks for one integer. Generating questions and scoring answers require only Python's standard library: neither command calls a model.

```bash
python3 benchmarks/ledger_benchmark.py prompts
python3 benchmarks/ledger_benchmark.py score answers.json
```

The first command prints a JSON array of `id` and `query` pairs. For the second, save a JSON object with one predicted answer for each of the five IDs as `answers.json`. Use IDs from `prompts`, not their positions in the array. Keep the answer key out of model inputs.

## Direct-model pilot

On macOS or Linux, `python3 benchmarks/ledger_pilot.py openai/gpt-6-luna` previews five requests without sending them. Live execution requires `--execute` and `RLM_MODEL_API_KEY`. The runner writes a local reservation journal before each request. Keep that journal between runs: deleting it discards the spending and duplicate-request checks for earlier runs.

Five models returned five correct answers each. A sixth returned no answers. See the [pilot results](ledger-pilot.md) for costs and limitations. This pilot did not run recursive fast-rlm agents.

## Long-context benchmarks (live model calls)

These scripts run the full agent. NIAH makes its own data; LongBench and OOLONG stream examples from Hugging Face. Install the dataset dependency from the project root with `uv sync --extra benchmarks`.

| Script in `benchmarks/` | What the agent does | Scoring |
|---|---|---|
| `niah_benchmark.py` | Retrieve a hidden number from a synthetic document. Adjust its size with `--haystack-words`. | Numeric match |
| `longbench_benchmark.py` | Answer a question about a story (`--config narrativeqa`) or another LongBench subset. | Best token F1 against reference answers; default pass threshold `0.3` |
| `oolong_synth_benchmark.py` | Aggregate information across many labeled lines. Filter with `--task counting`, `user`, or `timeline`. | Numeric match or normalized label match |

Inspect the options without running inference:

```bash
uv run benchmarks/niah_benchmark.py --help
```

For a live experiment, select the model explicitly with `--model`. Start with `-n 1 -c 1` (one example, one concurrent run). `--max-money` is a **per-run soft limit**, not a cap on the whole benchmark. Dataset downloads, model calls, and optional LongBench judging are separate from offline ledger scoring.
