"""One-shot, direct-model OpenRouter pilot. Dry-run unless --execute is passed."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ledger_benchmark import build_examples, score

# USD per million tokens, captured from the OpenRouter catalog 2026-12-08.
# Router enforces these price ceilings; no tools, flat fees, retries or caching hints.
RATES = {
    "openai/gpt-6-luna": (0.10, 0.50),
    "openai/gpt-6.2-astra": (8, 40),
    "openai/gpt-6.2-sol": (2, 10),
    "anthropic/claude-haiku-5.5": (0.10, 0.50),
    "anthropic/claude-sonnet-5.5": (2, 10),
    "anthropic/claude-fable-5.2": (8, 40),
    "google/gemini-4-hydrogen": (1.50, 7.50),
    "google/gemini-4-neon": (3, 15),
    "qwen/qwen4-35b-a3b": (0.06, 0.36),
    "minimax/minimax-m3.1-flash": (0.075, 0.30),
    "z-ai/glm-5.3-flash": (0.0356, 0.0815),
    "z-ai/glm-5.4": (1.40, 4.40),
}
OUTPUT_LIMIT = 512
# Keep headroom below the user's $1 cumulative cap.
CAP = 0.90
URL = "https://openrouter.ai/api/v1/chat/completions"
JOURNAL = Path(__file__).with_name(".ledger_pilot_journal.jsonl")


def planned(model, example):
    query = example["query"]
    if not query.isascii():
        raise ValueError("Only the fixed ASCII ledger prompts are budgeted")
    inp, out = RATES[model]
    # At most one token per ASCII byte for byte-fallback tokenizers, plus an
    # allowance for chat templates. Double output also reserves for reasoning.
    bound = ((len(query) + 4096) * inp + 2 * OUTPUT_LIMIT * out) / 1e6
    body = {"model": model, "messages": [{"role": "user", "content": query}],
            "max_tokens": OUTPUT_LIMIT, "stream": False, "provider": {
                "max_price": {"prompt": inp, "completion": out, "request": 0},
                "require_parameters": True, "allow_fallbacks": False}}
    return bound, body


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request_one(body, key):
    req = Request(URL, data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with build_opener(NoRedirect).open(req, timeout=90) as response:
        return json.load(response)


def record(journal, event):
    journal.write(json.dumps(event, allow_nan=False) + "\n")
    journal.flush()
    os.fsync(journal.fileno())


def run(models, examples, journal, key, send=request_one):
    fcntl.flock(journal, fcntl.LOCK_EX | fcntl.LOCK_NB)
    journal.seek(0)
    events = [json.loads(line) for line in journal]
    if any(e["event"] == "halt" for e in events):
        raise ValueError("Previous billing anomaly; inspect journal before further spending")
    seen = {(e["model"], e["id"]) for e in events if e["event"] == "reserve"}
    spent_bound = sum(e["bound"] for e in events if e["event"] == "reserve")
    jobs = [(m, ex, *planned(m, ex)) for m in models for ex in examples
            if (m, ex["id"]) not in seen]
    if spent_bound + sum(job[2] for job in jobs) > CAP:
        raise ValueError("Whole remaining pilot exceeds the cumulative reservation limit")
    for model, ex, bound, body in jobs:
        tag = {"model": model, "id": ex["id"]}
        # Even a timeout or process crash consumes the full reservation forever.
        record(journal, dict(tag, event="reserve", bound=bound))
        start = time.monotonic()
        try:
            result = send(body, key)
        except (HTTPError, URLError, TimeoutError) as error:
            status = getattr(error, "code", None)
            record(journal, dict(tag, event="error", status=status, kind=type(error).__name__))
            if status in (401, 402, 403, 429):
                raise
            continue
        if "error" in result:
            record(journal, dict(tag, event="error", status=result["error"].get("code")))
            continue
        usage = result["usage"]
        cost = usage["cost"]
        if not isinstance(cost, (int, float)) or not 0 <= cost <= bound:
            record(journal, dict(tag, event="halt"))
            raise ValueError("Provider billing outside reservation")
        choice = result["choices"][0]
        pred = choice["message"]["content"] or ""
        event = dict(tag, event="result", cost=cost, prediction=pred,
                     correct=score(pred, ex), finish=choice["finish_reason"],
                     input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"],
                     seconds=round(time.monotonic() - start, 2))
        record(journal, event)
        print(json.dumps(event), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+", choices=RATES)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if len(set(args.models)) != len(args.models):
        parser.error("duplicate model")
    examples = build_examples()
    bound = sum(planned(m, ex)[0] for m in args.models for ex in examples)
    print(f"{len(args.models)*len(examples)} planned requests; fresh-run reservation ${bound:.6f}", flush=True)
    if args.execute:
        key = os.environ["RLM_MODEL_API_KEY"]
        with JOURNAL.open("a+") as journal:
            run(args.models, examples, journal, key)


if __name__ == "__main__":
    main()
