# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.12", "tokenizers>=0.22", "huggingface-hub>=1.0"]
# ///
"""Write the reference results of every exercise into labs/data/reference/, for the safety-net
cells of the notebooks and for the trainer's answer key. From labs/, after prepare_data.py and
_tools/make_runs.py:

    uv run _tools/make_reference.py

Lab 1.1's counts come from the two real tokenisers (their vocabulary files are fetched on first
use). Everything else is computed from the data files and the supplied logged runs, with the
same formulas the solutions use.
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))
sys.path.insert(0, str(LABS / "_tools"))
import tandub as U  # noqa: E402
from make_runs import TEMPS, haystack, tempered, LENGTHS, POSITIONS, LEVELS  # noqa: E402

REF = U.DATA / "reference"


def write(name: str, obj) -> None:
    REF.mkdir(parents=True, exist_ok=True)
    (REF / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                      newline="\n")
    print("wrote", name)


def lab1_1() -> None:
    toks = U.tokenisers()
    assert len(toks) == 2, "both tokenisers are needed to write the reference counts"
    notices = U.load_jsonl("notices.jsonl")
    counts = {n: {l: [len(f(x[l])) for x in notices] for l in ("en", "ar")} for n, f in toks.items()}
    write("token_counts", counts)
    tpw = {n: {l: round(sum(counts[n][l]) / sum(len(x[l].split()) for x in notices), 2) for l in ("en", "ar")}
           for n in toks}
    write("tokens_per_word", tpw)
    extra = {}
    for n, f in toks.items():
        extra[n] = {}
        for feat in ("diacritics", "arabic_indic_digits"):
            pairs = [x for x in notices if feat in x["features"]]
            shares = [(len(f(x["ar"])) - len(f(x["ar_plain"]))) / len(f(x["ar_plain"])) for x in pairs]
            extra[n][feat] = round(100 * sum(shares) / len(shares), 1)
    write("extra_share", extra)
    lines = {}
    for n in toks:
        lines[n] = {}
        for l in ("en", "ar"):
            mean = sum(counts[n][l]) / len(notices)
            lines[n][l] = [round(mean, 1), round(mean * 6000 * 1.00 / 1_000_000, 4), int(8000 // mean)]
    write("cost_lines", lines)


def lab1_2() -> None:
    tables = U.load_json("prob_tables.json")
    pred = {t["id"]: {str(T): {k: round(v, 3) for k, v in tempered(t["logprobs"], T).items()} for T in TEMPS}
            for t in tables}
    write("tempered", pred)
    runs = U.load_jsonl("runs/sampling.jsonl")
    shares = {}
    for r in runs:
        c = Counter(r["samples"])
        shares.setdefault(r["prompt_id"], {})[str(r["temperature"])] = {k: c[k] / 20 for k in c}
    write("logged_shares", shares)


def lab1_3() -> None:
    fact = U.load_json("recall_fact.json")
    runs = U.load_jsonl("runs/recall.jsonl")
    table = {}
    for r in runs:
        a = r["answer"].strip()
        verdict = "right" if fact["code"] in a else ("twin" if fact["twin_code"] in a else "missed")
        table.setdefault(r["length"], {})[str(r["position"])] = verdict
    write("recall_table", table)


def lab2_2() -> None:
    tasks = {t["id"]: t for t in U.load_jsonl("tasks.jsonl")}
    runs = U.load_jsonl("runs/effort.jsonl")

    def ok(task, answer):
        if task["kind"] == "text":
            return answer.replace(" ", "") == task["answer"]
        try:
            return abs(float(answer.replace(",", "")) - float(task["answer"])) < 0.01
        except ValueError:
            return False

    summary = {}
    for level in LEVELS:
        rs = [r for r in runs if r["effort"] == level]
        right = sum(ok(tasks[r["task"]], r["answer"]) for r in rs)
        tokens = sum(r["completion_tokens"] for r in rs)
        summary[level] = {"right": right, "of": len(rs), "completion_tokens": tokens,
                          "reasoning_tokens": sum(r["reasoning_tokens"] for r in rs),
                          "seconds": round(sum(r["seconds"] for r in rs), 1),
                          "tokens_per_right_answer": round(tokens / right, 1) if right else None}
    write("effort_summary", summary)
    cells = {t: {r["effort"]: ok(tasks[t], r["answer"]) for r in runs if r["task"] == t} for t in tasks}
    write("effort_cells", cells)


if __name__ == "__main__":
    lab1_1()
    lab1_2()
    lab1_3()
    lab2_2()
