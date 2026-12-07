import csv
import io
import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "benchmarks" / "ledger_benchmark.py"
BENCHMARK = runpy.run_path(str(SCRIPT))
build_examples, score = BENCHMARK["build_examples"], BENCHMARK["score"]


def test_public_questions_agree_with_answer_key():
    examples = build_examples()
    assert [ex["id"] for ex in examples] == [f"ledger-{i}" for i in range(1, 6)]
    for ex in examples:
        instructions, table = ex["query"].split("\n\n")
        depot, opening = re.search(r"depot (\w+) is (\d+) units", instructions).groups()
        events = list(csv.DictReader(io.StringIO(table)))
        assert len(events) > len({e["event_id"] for e in events})
        unique = {tuple(e.values()) for e in events}
        assert len(unique) == len({e["event_id"] for e in events})
        change = sum(int(qty) * {"in": 1, "out": -1}[kind]
                     for _, site, kind, qty in unique if site == depot)
        assert ex["answer"] == int(opening) + change


def test_score_requires_whole_integer_answer():
    ex = build_examples()[1]  # expected zero
    for answer in [0, "0", "\n 0 "]:
        assert score(answer, ex)
    for answer in [False, None, 0.0, "0 units", "0 or 1", 1, {"answer": 0}]:
        assert not score(answer, ex)


def test_cli_offline(tmp_path):
    def run(*args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    prompts = json.loads(run("prompts").stdout)
    assert prompts == [{k: ex[k] for k in ("id", "query")} for ex in build_examples()]
    predictions = tmp_path / "predictions.json"
    values = dict(zip((p["id"] for p in prompts), [32, 0, -8, 40, None]))
    predictions.write_text(json.dumps(values))
    report = json.loads(run("score", str(predictions)).stdout)
    assert (report["correct"], report["total"]) == (4, 5)
    assert report["examples"]["ledger-5"] is False
    del values["ledger-5"]
    predictions.write_text(json.dumps(values))
    assert run("score", str(predictions)).returncode != 0
