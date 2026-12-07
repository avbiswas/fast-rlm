# Benchmarks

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

For a live experiment, select the model explicitly with `--model`. Start with `-n 1 -c 1` (one example, one concurrent run). `--max-money` is a **per-run soft limit**, not a cap on the whole benchmark.
