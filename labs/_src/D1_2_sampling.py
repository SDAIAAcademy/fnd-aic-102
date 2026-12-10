# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# %% [markdown]
# # Lab 1.2 · Sampling at three temperatures
#
# Day 1 · Session 2 (One token at a time) · 85 min.
#
# A model writes one token at a time: at each step it gives a probability to every token of its
# vocabulary, and a sampler picks one. Tandub's quality team wants to know how much a notice can
# vary between two runs. You take three next-token tables, reshape them by hand with a
# temperature, predict what 20 draws will show, draw them, and check your predictions against 20
# logged samples per setting.
#
# **AI policy: AI-off.** Do the arithmetic and write the code of this lab without an assistant.
#
# **Reference state.** `data/prob_tables.json` (three tables) and `data/runs/sampling.jsonl`
# (20 logged samples per prompt and temperature). The tables were written for the course in the
# shape of a small model's top eight candidates; they are not a model's output, and the notebook
# says so when it reads them. With a key, the last task also asks the real model for its own table.
#
# **Tasks**
# - [ ] 1 · Load the three probability tables and read the top tokens (10')
# - [ ] 2 · Apply a temperature by hand to one table (15')
# - [ ] 3 · Predict the share of each token at temperatures 0, 0.7 and 1.5 (15')
# - [ ] 4 · Draw 20 samples per setting with a fixed seed and compare (20')
# - [ ] 5 · Check your predictions against the 20 logged samples per setting (15')
# - [ ] 6 · Write the explanation of generation and log the run (10')
# - [ ] ✱ Stretch · Add top-p 0.9 and say which tokens it removes from each table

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

import math
import random
from collections import Counter

import tandub as U

# %% [markdown]
# ## 1 · Read the tables (10')
#
# Each table holds the natural logarithm of a probability (a *logprob*) for eight candidate next
# tokens. `math.exp` turns a logprob back into a probability. A leading space is part of a token.

# %%
tables = U.load_json("prob_tables.json")
print(tables[0]["note"])
for t in tables:
    probs = {k: math.exp(v) for k, v in t["logprobs"].items()}
    top = sorted(probs.items(), key=lambda kv: -kv[1])[:3]
    print(t["id"], repr(t["prompt"]), "->", [(k, round(p, 2)) for k, p in top])
U.check(len(tables) == 3 and all(len(t["logprobs"]) == 8 for t in tables), "three tables of eight candidates")

# %% [markdown]
# ## 2 · A temperature by hand (15')
#
# The sampler divides every logprob by the temperature T, then turns the results back into
# probabilities that add up to 1 (a *softmax*). T below 1 sharpens the table; T above 1 flattens
# it; T = 0 means "always take the most likely token".
#
# On paper first: take P1's two top tokens, " Thursday" (0.31) and " the" (0.22). At T = 0.7, the
# ratio between them becomes (0.31 / 0.22) to the power 1 / 0.7. Work it out, then write the code.
#
# ✏️ **Exercise** · Write `apply_temperature(logprobs, T)` that returns a dict of probabilities.

# %%
def apply_temperature(logprobs: dict, T: float) -> dict:
    # BEGIN SOLUTION
    if T == 0:
        best = max(logprobs, key=logprobs.get)
        return {k: 1.0 if k == best else 0.0 for k in logprobs}
    z = {k: v / T for k, v in logprobs.items()}
    m = max(z.values())
    e = {k: math.exp(v - m) for k, v in z.items()}
    s = sum(e.values())
    return {k: v / s for k, v in e.items()}
    # END SOLUTION


# %%
TEMPS = [0.0, 0.7, 1.5]
ref = U.reference("tempered")
pred = {}
for t in tables:
    for T in TEMPS:
        try:
            p = apply_temperature(t["logprobs"], T)
            pred[(t["id"], T)] = {k: round(v, 3) for k, v in p.items()}
        except NotImplementedError:
            pred[(t["id"], T)] = ref[t["id"]][str(T)]
p1 = pred[("P1", 0.7)]
print("P1 at T=0.7:", p1)
print("ratio Thursday / the at T=0.7:", round(p1[" Thursday"] / p1[" the"], 2), "(on paper: (0.31/0.22) ** (1/0.7))")
U.check(all(pred[(t["id"], T)] == ref[t["id"]][str(T)] for t in tables for T in TEMPS), "the tempered tables match")

# %% [markdown]
# ## 3 · Predict (15')
#
# Before drawing anything, write your prediction: in 20 draws, how often will the top token come
# up at each temperature? The expected count is 20 times its probability.
#
# ✏️ **Exercise** · Write `expected_counts(probs, n)` that returns the expected count of each token
# in `n` draws, rounded to one decimal.

# %%
def expected_counts(probs: dict, n: int) -> dict:
    # BEGIN SOLUTION
    return {k: round(n * v, 1) for k, v in probs.items()}
    # END SOLUTION


# %%
expected = {}
for key, probs in pred.items():
    try:
        expected[key] = expected_counts(probs, 20)
    except NotImplementedError:
        expected[key] = {k: round(20 * v, 1) for k, v in probs.items()}
for t in tables:
    top = max(t["logprobs"], key=t["logprobs"].get)
    print(t["id"], repr(top), {T: expected[(t["id"], T)][top] for T in TEMPS})
U.check(expected[("P1", 0.0)][" Thursday"] == 20.0, "at T=0 the top token is expected 20 times in 20")

# %% [markdown]
# ## 4 · Draw (20')
#
# ✏️ **Exercise** · Write `draw(probs, n, seed)` that draws `n` tokens with
# `random.Random(seed).choices`. A fixed seed makes your draws repeatable: run the cell twice and
# compare.

# %%
def draw(probs: dict, n: int, seed: int) -> list[str]:
    # BEGIN SOLUTION
    rng = random.Random(seed)
    return rng.choices(list(probs), weights=list(probs.values()), k=n)
    # END SOLUTION


# %%
mine = {}
for i, t in enumerate(tables):
    for j, T in enumerate(TEMPS):
        seed = 2000 + 10 * i + j
        try:
            mine[(t["id"], T)] = draw(pred[(t["id"], T)], 20, seed)
        except NotImplementedError:
            rng = random.Random(seed)
            p = pred[(t["id"], T)]
            mine[(t["id"], T)] = rng.choices(list(p), weights=list(p.values()), k=20)
for key, draws in mine.items():
    print(key, Counter(draws).most_common(3))
U.check(set(mine[("P1", 0.0)]) == {" Thursday"}, "T=0 always gives the top token")
U.check(len(set(mine[("P2", 1.5)])) > len(set(mine[("P2", 0.7)])), "T=1.5 spreads P2 over more tokens than T=0.7")

# %% [markdown]
# ## 5 · Check against the logged samples (15')
#
# `data/runs/sampling.jsonl` holds 20 samples per prompt and temperature, each with its seed. Read
# the notice it prints: these samples were drawn by a script from the same tables, so they test your
# prediction against sampling, not against a model.
#
# ✏️ **Exercise** · Write `share_gap(expected, samples)`: for the token you expected most often,
# the absolute difference between its expected share and its observed share in `samples`.

# %%
def share_gap(expected: dict, samples: list[str]) -> float:
    # BEGIN SOLUTION
    top = max(expected, key=expected.get)
    return round(abs(expected[top] / 20 - samples.count(top) / len(samples)), 2)
    # END SOLUTION


# %%
logged = U.logged("sampling")
gaps = {}
for r in logged:
    key = (r["prompt_id"], r["temperature"])
    try:
        gaps[key] = share_gap(expected[key], r["samples"])
    except NotImplementedError:
        top = max(expected[key], key=expected[key].get)
        gaps[key] = round(abs(expected[key][top] / 20 - r["samples"].count(top) / 20), 2)
for key, g in gaps.items():
    print(key, "gap", g)
mean_gap = round(sum(gaps.values()) / len(gaps), 3)
print("mean gap over 9 settings:", mean_gap)
U.check(all(gaps[(p, 0.0)] == 0 for p in ("P1", "P2", "P3")), "at T=0 the prediction is exact")

# %% [markdown]
# **With a key** the cell below asks the model itself for its first-token table on P1 (one
# request with `logprobs`). Its table will differ from the course-made one: that difference is a
# finding for your sheet.

# %%
r = U.try_chat([{"role": "user", "content": "Complete the sentence: " + tables[0]["prompt"]}], max_tokens=1,
               temperature=0, seed=7, logprobs=True, top_logprobs=8)
if r:
    lp = r["choices"][0].get("logprobs") or {}
    content = lp.get("content") or []
    live_table = {c["token"]: round(c["logprob"], 3) for c in content[0]["top_logprobs"]} if content else {}
    print("live first-token table:", live_table or "the endpoint returned no logprobs")
    U.log_run("lab1_2_live", {"source": "live", "prompt": tables[0]["prompt"], "top_logprobs": live_table})
else:
    print("No live table: your sheet can cite the course-made tables only as such.")

# %% [markdown]
# ## 6 · Explain generation, and log the run (10')
#
# ✏️ **Exercise** · In `my_explanation()`, write three sentences: what the model produces at each
# step, what the temperature changes, and what a fixed seed does and does not guarantee.

# %%
def my_explanation() -> str:
    # BEGIN SOLUTION
    return ("At every step the model gives a probability to each token of its vocabulary, and the sampler picks one, "
            "appends it and repeats. Temperature reshapes the table before the pick: at 0 the top token always wins, "
            f"at 1.5 the rarer tokens come up more often (mean gap between prediction and 20 draws: {mean_gap}). "
            "A fixed seed repeats the same draws from the same table; it does not make a different model, prompt or "
            "endpoint give the same answer.")
    # END SOLUTION


try:
    explanation = my_explanation()
except NotImplementedError:
    explanation = ""
print(explanation)
run_id = U.log_run("lab1_2", {"source": "local", "tables": "course-made", "gaps": {f"{k[0]}|{k[1]}": v for k, v in gaps.items()},
                              "mean_gap": mean_gap, "explanation": explanation})
print("logged as", run_id)

# %% [markdown]
# ## Checkpoint
#
# 1. At temperature 0 the notice is the same every time. Does that make it correct?
# <details><summary>Answer</summary>No. Temperature 0 gives the most likely token at each step, which is the most probable continuation, not a checked fact.</details>
#
# 2. You raise the temperature from 0.7 to 1.5. What happens to the rarest token of a table?
# <details><summary>Answer</summary>Its probability rises: dividing logprobs by a larger T shrinks the gaps between them, so the table flattens.</details>
#
# 3. Two colleagues run the same prompt with the same seed on two different endpoints and get different notices. Why?
# <details><summary>Answer</summary>A seed fixes the sampler's random draws, not the model, its version, the hardware or the endpoint's own settings. Same seed, different table, different draws.</details>
#
# ## Carry forward
#
# `labs/runs/lab1_2.jsonl` holds your gaps and explanation. Lab 1.3 starts from its own files.
