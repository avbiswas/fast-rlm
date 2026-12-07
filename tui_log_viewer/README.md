# fast-rlm log viewer

Open a JSONL transcript to inspect the root agent, its children, and the code and output for each step. Pass a session directory or `state.json` to browse linked runs instead.

From an installed fast-rlm environment:

```bash
fast-rlm-log logs/run.jsonl --tui
```

Replace `logs/run.jsonl` with the `log_file` returned by `run()`. To work on the viewer from this directory:

```bash
bun install
bun run dev /path/to/run.jsonl
```

See the [log viewer guide](../docs/guide/log-viewer.md) for navigation and the text-only alternative.
