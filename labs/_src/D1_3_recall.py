# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.12"]
# ///
# %% [markdown]
# # Lab 1.3 · Long-context recall at five positions
#
# Day 1 · Session 4 (Context windows and recall) · 80 min.
#
# Tandub's job archive holds hundreds of short notes. The quality team wants to know whether a
# model given a long stretch of the archive finds the one line that answers a question. You build
# haystacks of three lengths, place one fact at five positions in each, send the fifteen prompts
# (or read the logged answers), score the answers by code and write a recall table.
#
# **AI policy: AI-tutor for code.** An assistant may explain an error or a function; the design
# of the test and the reading of the table are yours.
#
# **Reference state.** `data/archive.jsonl` (239 job notes), `data/recall_fact.json` (the fact,
# its question and a near-twin) and `data/runs/recall.jsonl` (15 logged answers). The logged
# answers are a stand-in chosen by the course author so the scoring meets every case; with a key,
# task 3 sends five prompts of your own. Free tiers allow about 20 requests a minute.
#
# **Tasks**
# - [ ] 1 · Check the endpoint and key, or switch to the logged runs (10')
# - [ ] 2 · Build haystacks of three lengths from the archive (15')
# - [ ] 3 · Place the fact at five positions and send each prompt (20')
# - [ ] 4 · Score the answers by code and build the recall table (20')
# - [ ] 5 · Write what the table shows and what it does not, and log the run (15')
# - [ ] ✱ Stretch · Place two facts at once and test whether the second one is recalled

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/fnd-aic-102.git"
    if not Path("/content/fnd-aic-102").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/fnd-aic-102"], check=True)
    os.chdir("/content/fnd-aic-102/labs")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], check=True)
else:
    while not Path("tandub.py").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import tandub as U

try:
    import tiktoken

    ENC = tiktoken.get_encoding("o200k_base")
    n_tokens = lambda s: len(ENC.encode(s))  # noqa: E731
except Exception:
    n_tokens = lambda s: round(len(s) / 4)  # noqa: E731  - a rough count when the tokeniser is unavailable
    print("tiktoken unavailable: token counts are estimated as characters / 4")

# %% [markdown]
# ## 1 · The endpoint, or the logged runs (10')

# %%
print("model:", U.MODEL, "| endpoint:", U.BASE_URL)
ping = U.try_chat([{"role": "user", "content": "Reply with the word OK."}], max_tokens=5, temperature=0)
LIVE = ping is not None
print("live calls:", "yes" if LIVE else "no, the lab reads data/runs/recall.jsonl")

# %% [markdown]
# ## 2 · Build the haystacks (15')
#
# A haystack is the first `n` archive notes with the fact sentence inserted at a position from 0
# (the very start) to 1 (the very end). The archive also holds a near-twin: a note about job
# RLS-2027-0291 whose code differs from the answer by one character. Keep it in every haystack, at
# the middle of the notes if it is not already among them: it is what makes the test honest.
#
# ✏️ **Exercise** · Write `build_haystack(archive, fact, n, position)`.

# %%
archive = U.load_jsonl("archive.jsonl")
fact = U.load_json("recall_fact.json")
LENGTHS = {"short": 20, "medium": 80, "long": 239}
POSITIONS = [0.0, 0.25, 0.5, 0.75, 1.0]
print(fact["sentence"])
print(fact["question"])


def build_haystack(archive: list[dict], fact: dict, n: int, position: float) -> str:
    # BEGIN SOLUTION
    paras = [a["text"] for a in archive[:n]]
    twin = next(a["text"] for a in archive if fact["twin_job"] in a["text"])
    if twin not in paras:
        paras[len(paras) // 2] = twin
    paras.insert(round(position * len(paras)), fact["sentence"])
    return "\n".join(paras)
    # END SOLUTION


# %%
logged = U.logged("recall")
prompts = {}
for name, n in LENGTHS.items():
    for pos in POSITIONS:
        try:
            hay = build_haystack(archive, fact, n, pos)
        except NotImplementedError:
            hay = U.reference_haystack(archive, fact, n, pos)
        prompts[(name, pos)] = f"Archive notes:\n{hay}\n\nQuestion: {fact['question']}"
for name in LENGTHS:
    print(name, n_tokens(prompts[(name, 0.0)]), "tokens")
same = all(n_tokens(prompts[(r["length"], r["position"])]) == r["prompt_tokens_o200k"] for r in logged)
U.check(fact["twin_code"] in prompts[("short", 0.5)] and fact["code"] in prompts[("long", 1.0)],
        "every haystack holds the fact and its near-twin")
print("token counts equal the logged prompts:", same)

# %% [markdown]
# ## 3 · Send the prompts (20')
#
# With a key, send the five prompts of one length (`short` in quick mode, `medium` otherwise) at
# temperature 0 and log each answer. The other ten cells come from the logged runs. Without a key
# all fifteen come from the logged runs.

# %%
answers = {(r["length"], r["position"]): (r["answer"], r["source"]) for r in logged}
MINE = U.pick("medium", "short")
if LIVE:
    for pos in POSITIONS:
        r = U.try_chat([{"role": "user", "content": prompts[(MINE, pos)]}], max_tokens=400, temperature=0, seed=7)
        if r is None:
            break
        a = r["choices"][0]["message"]["content"] or ""
        answers[(MINE, pos)] = (a, "live")
        U.log_run("lab1_3_live", {"source": "live", "length": MINE, "position": pos, "answer": a, "usage": r.get("usage")})
print(sum(1 for a in answers.values() if a[1] == "live"), "live answers,", len(answers), "in all")

# %% [markdown]
# ## 4 · Score by code (20')
#
# An answer is `right` when it contains the code of the fact, `twin` when it contains the
# near-twin's code, and `missed` otherwise (a refusal, another code, nothing).
#
# ✏️ **Exercise** · Write `score(answer, fact)`.

# %%
def score(answer: str, fact: dict) -> str:
    # BEGIN SOLUTION
    a = answer.strip()
    if fact["code"] in a:
        return "right"
    if fact["twin_code"] in a:
        return "twin"
    return "missed"
    # END SOLUTION


# %%
table = {}
for key, (a, src) in answers.items():
    try:
        table[key] = score(a, fact)
    except NotImplementedError:
        table[key] = U.reference("recall_table")[key[0]][str(key[1])]
print(f"{'length':<8}" + "".join(f"{p:>8}" for p in POSITIONS))
for name in LENGTHS:
    print(f"{name:<8}" + "".join(f"{table[(name, p)]:>8}" for p in POSITIONS))
right = sum(v == "right" for v in table.values())
print(f"right: {right} of {len(table)}")
if not any(src == "live" for _a, src in answers.values()):
    ref = U.reference("recall_table")
    U.check(all(table[(n, p)] == ref[n][str(p)] for n in LENGTHS for p in POSITIONS), "the table matches the reference")

# %% [markdown]
# **Look at** the table, then at the source of each cell. One cell per answer is a sample of one:
# a cell can flip on a second run, and stand-in cells say nothing about a model.

# %% [markdown]
# ## 5 · What the table shows, and what it does not (15')
#
# ✏️ **Exercise** · In `my_reading()` write two sentences: what the table shows, and one thing it
# cannot show (think of the number of runs per cell, and of where the answers came from).

# %%
def my_reading() -> str:
    # BEGIN SOLUTION
    live = sum(1 for _a, src in answers.values() if src == "live")
    return (f"{right} of {len(table)} cells were right; the misses and near-twin answers sit in the longer haystacks "
            f"({live} cells came from live calls, the rest from the supplied logged runs). With one answer per cell, "
            "the table cannot tell a position effect from chance, and stand-in cells describe no model at all.")
    # END SOLUTION


try:
    reading = my_reading()
except NotImplementedError:
    reading = ""
print(reading)
run_id = U.log_run("lab1_3", {"source": "live" if LIVE else "logged", "table": {f"{k[0]}|{k[1]}": v for k, v in table.items()},
                              "reading": reading})
print("logged as", run_id)

# %% [markdown]
# ## Checkpoint
#
# 1. The window of the model is 256K tokens and your longest haystack is about 11,000. Why test recall at all?
# <details><summary>Answer</summary>Fitting in the window says the text was read in, not that every line of it is used. Recall has to be measured at the lengths and positions you will use.</details>
#
# 2. The model answered SH-7O4-B. Why is that worse than "I could not find it"?
# <details><summary>Answer</summary>It is a confident wrong answer that looks right: a reader without the archive cannot tell it from the true code. A refusal at least invites a check.</details>
#
# 3. How would you make one cell of the table trustworthy?
# <details><summary>Answer</summary>Repeat it: several runs per cell (different seeds, or the fact reworded), then report a rate, not one answer.</details>
#
# ## Carry forward
#
# `labs/runs/lab1_3.jsonl` (and `lab1_3_live.jsonl` with a key) feed the recall line of your
# behaviour sheet.
