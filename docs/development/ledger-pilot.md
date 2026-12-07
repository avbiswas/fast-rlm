# Five-question ledger pilot

Each model received the same five CSV ledger questions on December 8, 2026. These were direct OpenRouter chat completions, not recursive fast-rlm runs. Each request allowed up to 512 completion tokens, with provider-default sampling and reasoning, no tools, and no retries. A response passed if its trimmed text exactly matched the expected integer.

| Model | Correct / answered | Input / output tokens | Reported cost (USD) |
|---|---|---:|---:|
| `openai/gpt-6-luna` | 5 / 5 | 600 / 218 | 0 |
| `anthropic/claude-haiku-5.5` | 5 / 5 | 810 / 459 | 0.000310500 |
| `google/gemini-4-hydrogen` | 5 / 5 | 795 / 728 | 0.006652500 |
| `qwen/qwen4-35b-a3b` | 5 / 5 | 705 / 301 | 0.000114785 |
| `minimax/minimax-m3.1-flash` | 5 / 5 | 1,599 / 345 | 0 |
| `z-ai/glm-5.3-flash` | No answers | Not reported | Not reported |

The five answering models all returned `32`, `0`, `-8`, `40`, and `21`, respectively, for `ledger-1` through `ledger-5`. Five questions with identical scores do not establish a model ranking.

**Billing:** The 25 responses with usage reported $0.007077785 in total. A zero reported cost is not a promise of free pricing. The runner reserved $0.089393756 for all 30 attempts before accounting for outcomes. Five attempts had no reported usage; reported cost plus those five reservations was $0.008295851, not a confirmed bill.

**Missing responses:** All five Z.ai requests returned HTTP 404. The lowest input price listed in a subsequent endpoint check exceeded the pilot's configured ceiling. This is consistent with no eligible route, not evidence of a wrong model answer. Prices were not raised and the requests were not retried.

See [Benchmarks](benchmarks.md) to generate the questions or score predictions offline.
