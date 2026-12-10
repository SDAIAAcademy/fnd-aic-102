# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.8"]
# ///
"""Write the logged runs supplied with the labs (labs/data/runs/*.jsonl). From labs/:

    uv run _tools/make_runs.py            # the stand-in edition (no key needed)
    uv run _tools/make_runs.py --live     # replace them with real runs on the configured model

The stand-in edition is what this repository ships, because no working key was available when
the course was built. Every record it writes says "source": "stand-in" and how it was made:

- sampling.jsonl: 20 draws per prompt and temperature from the course-made tables in
  data/prob_tables.json, with a fixed seed per setting. The draws are real draws from those
  tables; the tables themselves are not a model's output.
- recall.jsonl: the answers for one fact at five positions in three haystack lengths. The
  answers were chosen by the course author (11 right, 2 that give the near-twin code, 2 that say
  the job is not there) so the scoring code meets every case. They are not a model's behaviour.
- effort.jsonl: answers, token counts and durations for twenty tasks at three effort levels,
  chosen by the course author with a fixed seed so the grading and cost code meet every case
  (a task effort fixes, one it never fixes, one it breaks). They are not measurements.

--live sends 180 + 15 + 60 = 255 requests (more than five days of a free tier without credits); run it
with purchased credits, then update the slides and solutions/answer_key.md.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))
import tandub as U  # noqa: E402

OUT = LABS / "data" / "runs"
TEMPS = [0.0, 0.7, 1.5]
LENGTHS = {"short": 20, "medium": 80, "long": 239}
POSITIONS = [0.0, 0.25, 0.5, 0.75, 1.0]
LEVELS = ["none", "low", "high"]


def write(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{name}: {len(rows)} records")


def tempered(logprobs: dict, t: float) -> dict:
    if t == 0:
        best = max(logprobs, key=logprobs.get)
        return {k: 1.0 if k == best else 0.0 for k in logprobs}
    z = {k: v / t for k, v in logprobs.items()}
    m = max(z.values())
    e = {k: math.exp(v - m) for k, v in z.items()}
    s = sum(e.values())
    return {k: v / s for k, v in e.items()}


def haystack(archive: list[dict], fact: dict, n: int, pos: float) -> str:
    return U.reference_haystack(archive, fact, n, pos)


def sampling(live: bool) -> list[dict]:
    rows = []
    for i, t in enumerate(U.load_json("prob_tables.json")):
        for j, temp in enumerate(TEMPS):
            seed = 1000 + 10 * i + j
            if live:
                draws = []
                for k in range(20):
                    r = U.chat([{"role": "user", "content": t["prompt"]}], max_tokens=1, temperature=temp, seed=seed + k)
                    draws.append(r["choices"][0]["message"]["content"] or "")
                rows.append({"prompt_id": t["id"], "temperature": temp, "seed": seed, "samples": draws, "source": "live",
                             "model": U.MODEL})
                continue
            rng = random.Random(seed)
            p = tempered(t["logprobs"], temp)
            toks, w = list(p), list(p.values())
            draws = [rng.choices(toks, weights=w)[0] for _ in range(20)]
            rows.append({"prompt_id": t["id"], "temperature": temp, "seed": seed, "samples": draws, "source": "stand-in",
                         "how": "drawn by script from the course-made table"})
    return rows


SCRIPTED_RECALL = {("medium", 0.5): "twin", ("long", 0.25): "missing", ("long", 0.5): "twin", ("long", 0.75): "missing"}


def recall(live: bool) -> list[dict]:
    import tiktoken

    enc = tiktoken.get_encoding("o200k_base")
    archive, fact = U.load_jsonl("archive.jsonl"), U.load_json("recall_fact.json")
    rows = []
    for name, n in LENGTHS.items():
        for pos in POSITIONS:
            text = haystack(archive, fact, n, pos)
            prompt = f"Archive notes:\n{text}\n\nQuestion: {fact['question']}"
            rec = {"length": name, "paragraphs": n + 1, "position": pos, "prompt_tokens_o200k": len(enc.encode(prompt))}
            if live:
                r = U.chat([{"role": "user", "content": prompt}], max_tokens=400, temperature=0, seed=7)
                rec |= {"answer": r["choices"][0]["message"]["content"], "source": "live", "model": U.MODEL,
                        "usage": r.get("usage")}
            else:
                kind = SCRIPTED_RECALL.get((name, pos), "right")
                answer = {"right": fact["code"], "twin": fact["twin_code"],
                          "missing": f"I could not find job {fact['job']} in these notes."}[kind]
                rec |= {"answer": answer, "source": "stand-in", "how": "answer chosen by the course author"}
            rows.append(rec)
    return rows


def wrong(task: dict, rng: random.Random):
    a = task["answer"]
    if task["kind"] == "text":
        codes = a.split(",")
        codes[1], codes[2] = codes[2], codes[1]
        return ",".join(codes)
    if task["category"] == "counting":
        return a + rng.choice([-1, 1, 2])
    return round(a * rng.choice([0.9, 1.1]), 2) if isinstance(a, float) else a + rng.choice([-1, 1])


# which (task, level) cells the stand-in gets wrong: counting never fixed, dates fixed by effort,
# T04 broken by high effort, a few slips at "none" and "low"
SCRIPTED_WRONG = {("T10", l) for l in LEVELS} | {("T11", l) for l in LEVELS} | {("T12", l) for l in LEVELS} | {
    ("T06", "none"), ("T07", "none"), ("T08", "none"), ("T09", "none"), ("T13", "none"), ("T16", "none"),
    ("T17", "none"), ("T17", "low"), ("T19", "none"), ("T04", "high")}


def effort(live: bool) -> list[dict]:
    rng = random.Random(202)
    rows = []
    for task in U.load_jsonl("tasks.jsonl"):
        for level in LEVELS:
            if live:
                params = {"max_tokens": 4000, "temperature": 0, "seed": 11}
                params["reasoning"] = {"effort": level} if level != "none" else {"effort": "none"}
                r = U.chat([{"role": "user", "content": task["prompt"]}], **params)
                u = r.get("usage") or {}
                rows.append({"task": task["id"], "effort": level, "answer": r["choices"][0]["message"]["content"],
                             "completion_tokens": u.get("completion_tokens"),
                             "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                             "seconds": r["_seconds"], "source": "live", "model": U.MODEL})
                continue
            reasoning = {"none": 0, "low": rng.randint(150, 450), "high": rng.randint(800, 2600)}[level]
            visible = rng.randint(6, 24)
            ans = wrong(task, rng) if (task["id"], level) in SCRIPTED_WRONG else task["answer"]
            rows.append({"task": task["id"], "effort": level, "answer": str(ans), "completion_tokens": reasoning + visible,
                         "reasoning_tokens": reasoning, "seconds": round(0.4 + (reasoning + visible) / 90, 2),
                         "source": "stand-in", "how": "chosen by the course author, seed 202"})
    return rows


def main() -> None:
    live = "--live" in sys.argv
    if live and not U.live_ready():
        sys.exit("--live needs LLM_API_KEY (see labs/.env.example)")
    write("sampling.jsonl", sampling(live))
    write("recall.jsonl", recall(live))
    write("effort.jsonl", effort(live))


if __name__ == "__main__":
    main()
