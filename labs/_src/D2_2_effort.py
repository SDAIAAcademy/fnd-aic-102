# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# %% [markdown]
# # Lab 2.2 · Reasoning effort on twenty verifiable tasks
#
# Day 2 · Session 2 (What extra effort buys) · 85 min.
#
# A reasoning model can spend tokens thinking before it answers, and the endpoint lets you set
# how much. Tandub's quality team wants to know whether paying for more effort buys right answers
# on its everyday sums: quotes, dates, pages, discounts, ordering and counting. You run twenty tasks
# whose answers a program can check at three effort levels, grade them by code, and write what
# the extra effort cost and what it bought.
#
# **AI policy: AI-tutor for code.** An assistant may explain an error; the reading of the numbers
# is yours.
#
# **Reference state.** `data/tasks.jsonl` (twenty tasks; the answers were computed by
# `prepare_data.py`) and `data/runs/effort.jsonl` (60 logged runs). The logged runs are a stand-in
# chosen by the course author so that the grading and cost code meet every case; they are not
# measurements. With a key, task 2 runs a few tasks of your own at each level (a free tier allows
# about 50 requests a day).
#
# **Tasks**
# - [ ] 1 · Load the twenty tasks and the grader (10')
# - [ ] 2 · Run each task at three effort levels, or read the logged runs (20')
# - [ ] 3 · Grade by code and compute accuracy per level (15')
# - [ ] 4 · Compute tokens and time per level and the cost of one correct answer (20')
# - [ ] 5 · List the tasks that changed with effort and those that never did (10')
# - [ ] 6 · Write the effort note and log the run (10')
# - [ ] ✱ Stretch · Repeat the low and high levels on a second model and compare the two notes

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

import re

import tandub as U

LEVELS = ["none", "low", "high"]

# %% [markdown]
# ## 1 · The tasks and the grader (10')
#
# A model's answer is text: "The total is SAR 1,176.00." The grader pulls out what can be checked.
#
# ✏️ **Exercise** · Write `grade(task, answer)`. For a `number` task take the last number in the
# answer (commas removed) and accept it within 0.01 of `task["answer"]`. For a `text` task take
# the job codes `RLS-2027-dddd` in the order they appear and compare them, joined by commas.

# %%
tasks = {t["id"]: t for t in U.load_jsonl("tasks.jsonl")}
for t in list(tasks.values())[:3]:
    print(t["id"], t["category"], "|", t["prompt"][:90], "| answer:", t["answer"])
print(sorted({t["category"] for t in tasks.values()}))


def grade(task: dict, answer: str) -> bool:
    # BEGIN SOLUTION
    answer = answer or ""
    if task["kind"] == "text":
        return ",".join(re.findall(r"RLS-2027-\d{4}", answer)) == task["answer"]
    nums = re.findall(r"-?\d[\d,]*(?:\.\d+)?", answer)
    if not nums:
        return False
    return abs(float(nums[-1].replace(",", "")) - float(task["answer"])) < 0.01
    # END SOLUTION


# %%
try:
    tests = [grade(tasks["T01"], "The total is SAR 1,176.00."), grade(tasks["T01"], "About SAR 1,100."),
             grade(tasks["T18"], tasks["T18"]["answer"].replace(",", ", "))]
except NotImplementedError:
    def grade(task: dict, answer: str) -> bool:
        answer = answer or ""
        if task["kind"] == "text":
            return ",".join(re.findall(r"RLS-2027-\d{4}", answer)) == task["answer"]
        nums = re.findall(r"-?\d[\d,]*(?:\.\d+)?", answer)
        return bool(nums) and abs(float(nums[-1].replace(",", "")) - float(task["answer"])) < 0.01
    print("grade: using the reference version")
    tests = [grade(tasks["T01"], "The total is SAR 1,176.00."), grade(tasks["T01"], "About SAR 1,100."),
             grade(tasks["T18"], tasks["T18"]["answer"].replace(",", ", "))]
print(tests)
U.check(tests == [True, False, True], "the grader accepts the right total, rejects a wrong one and reads codes")

# %% [markdown]
# ## 2 · Run, or read the logged runs (20')
#
# With a key, the cell runs the first few tasks at each level (`reasoning: {"effort": level}`) and
# logs each run with its tokens and seconds. The rest come from the logged runs. Read the endpoint's
# answer for `reasoning_tokens`: when it is missing or zero at every level, the effort setting may
# not be honoured for this model, and that is a finding too.

# %%
runs = {(r["task"], r["effort"]): r for r in U.logged("effort")}
MINE = list(tasks)[: U.pick(6, 3)]
if U.live_ready():
    for tid in MINE:
        for level in LEVELS:
            r = U.try_chat([{"role": "user", "content": tasks[tid]["prompt"]}], max_tokens=4000, temperature=0, seed=11,
                           reasoning={"effort": level})
            if r is None:
                break
            u = r.get("usage") or {}
            rec = {"task": tid, "effort": level, "answer": r["choices"][0]["message"].get("content") or "",
                   "completion_tokens": u.get("completion_tokens") or 0,
                   "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
                   "seconds": r["_seconds"], "source": "live"}
            runs[(tid, level)] = rec
            U.log_run("lab2_2_live", dict(rec))
        else:
            continue
        break
print(sum(r["source"] == "live" for r in runs.values()), "live runs,", len(runs), "in all")

# %% [markdown]
# ## 3 · Accuracy per level (15')
#
# ✏️ **Exercise** · Write `summarise(runs, tasks, level)` that returns a dict with `right` (graded
# right), `of`, `completion_tokens`, `reasoning_tokens` and `seconds` (one decimal) over the runs of
# that level.

# %%
def summarise(runs: dict, tasks: dict, level: str) -> dict:
    # BEGIN SOLUTION
    rs = [r for (t, l), r in runs.items() if l == level]
    return {"right": sum(grade(tasks[r["task"]], r["answer"]) for r in rs), "of": len(rs),
            "completion_tokens": sum(r["completion_tokens"] for r in rs),
            "reasoning_tokens": sum(r["reasoning_tokens"] for r in rs),
            "seconds": round(sum(r["seconds"] for r in rs), 1)}
    # END SOLUTION


# %%
summary = {}
for level in LEVELS:
    try:
        summary[level] = summarise(runs, tasks, level)
    except NotImplementedError:
        summary[level] = {k: v for k, v in U.reference("effort_summary")[level].items() if k != "tokens_per_right_answer"}
    print(level, summary[level])
all_logged = all(r["source"] != "live" for r in runs.values())
if all_logged:
    ref = U.reference("effort_summary")
    U.check(all(summary[l]["right"] == ref[l]["right"] and summary[l]["completion_tokens"] == ref[l]["completion_tokens"]
                for l in LEVELS), "the summary matches the reference")

# %% [markdown]
# ## 4 · What one right answer costs (20')
#
# Reasoning tokens are billed as output tokens. Use an example price of SAR 1.00 per million output
# tokens (your endpoint's price replaces it; free tiers bill nothing but still count tokens and
# requests).
#
# ✏️ **Exercise** · Write `per_right(s, price_per_million)` that returns the output tokens per right
# answer and the cost of one right answer, both to one decimal and four decimals.

# %%
PRICE = 1.00  # SAR per million output tokens: an example, not a vendor's price


def per_right(s: dict, price_per_million: float) -> tuple[float, float]:
    # BEGIN SOLUTION
    if not s["right"]:
        return None, None
    tokens = s["completion_tokens"] / s["right"]
    return round(tokens, 1), round(tokens * price_per_million / 1_000_000, 4)
    # END SOLUTION


# %%
cost = {}
for level in LEVELS:
    try:
        cost[level] = per_right(summary[level], PRICE)
    except NotImplementedError:
        t = summary[level]["completion_tokens"] / max(summary[level]["right"], 1)
        cost[level] = (round(t, 1), round(t * PRICE / 1e6, 4))
print(f"{'level':<6}{'right':>7}{'tokens':>9}{'seconds':>9}{'tokens/right':>14}{'SAR/right':>11}")
for level in LEVELS:
    s = summary[level]
    print(f"{level:<6}{s['right']:>4}/{s['of']:<2}{s['completion_tokens']:>9}{s['seconds']:>9}{str(cost[level][0]):>14}{str(cost[level][1]):>11}")
if all_logged:
    U.check(cost["high"][0] == U.reference("effort_summary")["high"]["tokens_per_right_answer"], "tokens per right answer match")

# %% [markdown]
# ## 5 · Which tasks moved (10')
#
# ✏️ **Exercise** · Write `movers(runs, tasks)` that returns three sorted lists of task ids:
# `fixed` (wrong at `none`, right at `high`), `never` (wrong at every level) and `broken` (right at
# `low`, wrong at `high`).

# %%
def movers(runs: dict, tasks: dict) -> dict:
    # BEGIN SOLUTION
    ok = {(t, l): grade(tasks[t], runs[(t, l)]["answer"]) for t in tasks for l in LEVELS}
    return {"fixed": sorted(t for t in tasks if not ok[(t, "none")] and ok[(t, "high")]),
            "never": sorted(t for t in tasks if not any(ok[(t, l)] for l in LEVELS)),
            "broken": sorted(t for t in tasks if ok[(t, "low")] and not ok[(t, "high")])}
    # END SOLUTION


# %%
try:
    moved = movers(runs, tasks)
except NotImplementedError:
    cells = U.reference("effort_cells")
    moved = {"fixed": sorted(t for t in cells if not cells[t]["none"] and cells[t]["high"]),
             "never": sorted(t for t in cells if not any(cells[t].values())),
             "broken": sorted(t for t in cells if cells[t]["low"] and not cells[t]["high"])}
for k, v in moved.items():
    print(k, v, [tasks[t]["category"] for t in v])
if all_logged:
    U.check(moved["never"] == ["T10", "T11", "T12"], "the counting tasks were never right in the logged runs")

# %% [markdown]
# **Look at** the categories of `never`. Capability is jagged: a model that handles dates can still
# miscount letters in a short phrase, and effort does not smooth every edge. In the stand-in runs the
# pattern was placed by the course author; only your live runs say whether this model shows it.

# %% [markdown]
# ## 6 · The effort note (10')
#
# ✏️ **Exercise** · In `my_note()`, write three sentences for your sheet: what extra effort cost,
# what it bought, and on which tasks it did nothing. Name where the numbers came from.

# %%
def my_note() -> str:
    # BEGIN SOLUTION
    src = "the supplied stand-in runs" if all_logged else "runs that include live calls"
    return (f"From none to high, output tokens per right answer rose from {cost['none'][0]} to {cost['high'][0]} "
            f"and total time from {summary['none']['seconds']} to {summary['high']['seconds']} seconds ({src}). "
            f"Right answers went from {summary['none']['right']} to {summary['high']['right']} of 20; low already reached "
            f"{summary['low']['right']}. Effort never fixed {', '.join(moved['never'])} and broke {', '.join(moved['broken']) or 'none'}.")
    # END SOLUTION


try:
    note = my_note()
except NotImplementedError:
    note = ""
print(note)
run_id = U.log_run("lab2_2", {"source": "logged" if all_logged else "live", "summary": summary,
                              "cost_per_right": cost, "movers": moved, "note": note})
print("logged as", run_id)

# %% [markdown]
# ## Checkpoint
#
# 1. High effort used far more tokens than low for the same number of right answers. What does your note recommend?
# <details><summary>Answer</summary>Low for these tasks, or the level that reaches the needed accuracy at the lowest cost per right answer; high only where it changes the answer.</details>
#
# 2. Why grade by code rather than by reading the answers?
# <details><summary>Answer</summary>Sixty answers read by eye drift; a program applies the same rule to every one, and the rule is written down for the sheet.</details>
#
# 3. Three tasks stayed wrong at every level. What would you do before trusting the model with that kind of task?
# <details><summary>Answer</summary>Give the sum to a tool (the calculator of lab 2.1, or code), or check every answer: more effort did not fix it.</details>
#
# ## Carry forward
#
# `labs/runs/lab2_2.jsonl` holds the effort note for the sheet and for your lifecycle diagram.
