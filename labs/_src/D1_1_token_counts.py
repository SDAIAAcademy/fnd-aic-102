# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.12", "tokenizers>=0.22", "huggingface-hub>=1.0"]
# ///
# %% [markdown]
# # Lab 1.1 · Arabic and English token counts
#
# Day 1 · Session 1 (Tokens and Arabic script) · 80 min.
#
# Tandub Language Services sends the same notice to clients in Arabic and in English. Before the
# quality team lets a model draft them, it wants to know what each language costs in tokens. You
# count the tokens of 24 parallel notices with two tokenisers, build a tokens-per-word table, find
# what makes a notice expensive, and turn the table into a cost line and a context line.
#
# **AI policy: AI-off.** Write the code of this lab without an assistant.
#
# **Reference state.** The lab starts from `data/notices.jsonl`; it needs no earlier lab and no key.
# The two tokenisers fetch their vocabulary files on first use (a few megabytes; no model is
# downloaded). Offline, the lab reads the counts in `data/reference/`.
#
# **Tasks**
# - [ ] 1 · Run the setup cell and load the 24 parallel notices (5')
# - [ ] 2 · Count the tokens of every notice with both tokenisers (15')
# - [ ] 3 · Build the tokens-per-word table by language and tokeniser (15')
# - [ ] 4 · Find the notices that cost most and say why: diacritics, digits, names (15')
# - [ ] 5 · Write the cost line and the context line for one month of notices (20')
# - [ ] 6 · Write two claims for the behaviour sheet and log the run (10')
# - [ ] ✱ Stretch · Add a third encoding and say whether the Arabic penalty shrinks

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

# %% [markdown]
# ## 1 · Load the notices (5')
#
# Each record holds one notice in English (`en`) and Arabic (`ar`). Seven Arabic notices also keep
# a plain twin (`ar_plain`): three were written with full diacritics, four with Arabic-Indic digits.
# `features` says which.

# %%
notices = U.load_jsonl("notices.jsonl")
print(len(notices), "notices")
for n in notices[:3]:
    print(n["id"], "|", n["en"], "|", n["ar"])
U.check(len(notices) == 24 and all(n["en"] and n["ar"] for n in notices), "24 parallel notices loaded")

# %% [markdown]
# ## 2 · Count tokens with both tokenisers (15')
#
# `U.tokenisers()` returns two functions, each turning a text into its list of tokens:
# `o200k_base` (a byte-pair encoding of the tiktoken library) and the tokeniser of the small
# open-weight model the course tests (Hugging Face tokenizers). Look at one Arabic notice token by
# token before you count.
#
# ✏️ **Exercise** · Write `count_tokens(texts, tok)` that returns the number of tokens of each text.

# %%
TOKS = U.tokenisers()
ref_counts = U.reference("token_counts")
if not TOKS:
    print("No tokeniser could be loaded: the lab continues on the reference counts.")
NAMES = list(TOKS) or list(ref_counts)
print("tokenisers:", NAMES)
if TOKS:
    first = NAMES[0]
    print(TOKS[first](notices[0]["ar"]))


def count_tokens(texts: list[str], tok) -> list[int]:
    # BEGIN SOLUTION
    return [len(tok(t)) for t in texts]
    # END SOLUTION


# %%
# Check, with a safety net: the cells below still run when the exercise is not done yet
counts = {}
for name in NAMES:
    for lang in ("en", "ar"):
        texts = [n[lang] for n in notices]
        try:
            counts[(name, lang)] = count_tokens(texts, TOKS[name]) if TOKS else ref_counts[name][lang]
        except NotImplementedError:
            counts[(name, lang)] = ref_counts[name][lang]
for key, value in counts.items():
    print(key, sum(value))
U.check(all(counts[(n, l)] == ref_counts[n][l] for n in NAMES for l in ("en", "ar")),
        "the counts equal the reference counts of both tokenisers")

# %% [markdown]
# ## 3 · Tokens per word (15')
#
# A word here is a run of characters between spaces: `len(text.split())`. Tokens per word is the
# total of tokens divided by the total of words, per language and tokeniser.
#
# ✏️ **Exercise** · Write `tokens_per_word(texts, token_counts)` and fill the table.

# %%
def tokens_per_word(texts: list[str], token_counts: list[int]) -> float:
    # BEGIN SOLUTION
    return round(sum(token_counts) / sum(len(t.split()) for t in texts), 2)
    # END SOLUTION


# %%
table = {}
for name in NAMES:
    for lang in ("en", "ar"):
        texts = [n[lang] for n in notices]
        try:
            table[(name, lang)] = tokens_per_word(texts, counts[(name, lang)])
        except NotImplementedError:
            table[(name, lang)] = U.reference("tokens_per_word")[name][lang]
print(f"{'tokeniser':<14}{'English':>9}{'Arabic':>9}{'Arabic / English':>18}")
for name in NAMES:
    en, ar = table[(name, "en")], table[(name, "ar")]
    print(f"{name:<14}{en:>9}{ar:>9}{ar / en:>18.2f}")
U.check(all(table[(n, l)] == U.reference("tokens_per_word")[n][l] for n in NAMES for l in ("en", "ar")),
        "tokens per word match the reference")

# %% [markdown]
# **Look at** the last column. An Arabic notice has fewer words than its English twin (Arabic
# joins articles and prepositions to the word), so tokens per word alone can mislead: compare also
# the tokens of the whole notice, which is what is billed.

# %% [markdown]
# ## 4 · What makes a notice expensive (15')
#
# Seven notices have a plain twin. For each, the extra share of tokens is
# `(tokens(ar) - tokens(ar_plain)) / tokens(ar_plain)`.
#
# ✏️ **Exercise** · Write `extra_share(tok_count, with_feature, plain)` that returns the mean extra
# share (as a percentage, one decimal) over a list of pairs.

# %%
def extra_share(tok_count, with_feature: list[str], plain: list[str]) -> float:
    # BEGIN SOLUTION
    shares = [(tok_count(a) - tok_count(b)) / tok_count(b) for a, b in zip(with_feature, plain)]
    return round(100 * sum(shares) / len(shares), 1)
    # END SOLUTION


# %%
ref_extra = U.reference("extra_share")
extra = {}
for name in NAMES:
    for feature in ("diacritics", "arabic_indic_digits"):
        pairs = [n for n in notices if feature in n["features"]]
        try:
            if not TOKS:
                raise NotImplementedError
            extra[(name, feature)] = extra_share(lambda s: len(TOKS[name](s)), [n["ar"] for n in pairs],
                                                 [n["ar_plain"] for n in pairs])
        except NotImplementedError:
            extra[(name, feature)] = ref_extra[name][feature]
        print(f"{name:<14}{feature:<22}+{extra[(name, feature)]}% tokens ({len(pairs)} notices)")
U.check(all(extra[(n, f)] == ref_extra[n][f] for n in NAMES for f in ("diacritics", "arabic_indic_digits")),
        "the extra shares match the reference")

# names: how many tokens does each person name take in each script? (the notices use Arabic
# placeholder names, Fulan and Fulana, "so-and-so": they name no one)
names = [("Fulana bint Fulan", "فلانة بنت فلان"), ("Fulan Al-Fulani", "فلان الفلاني"), ("Fulana Al-Fulaniya", "فلانة الفلانية")]
if TOKS:
    for en, ar in names:
        print(en, {k: len(f(en)) for k, f in TOKS.items()}, "|", ar, {k: len(f(ar)) for k, f in TOKS.items()})

# %% [markdown]
# ## 5 · The cost line and the context line (20')
#
# Tandub sends about 6,000 notices a month in each language. Use an example price of SAR 1.00 per
# million input tokens: the price of your endpoint replaces it, and the ratio between the two
# languages does not depend on it.
#
# ✏️ **Exercise** · Write `month_cost(mean_tokens, notices_per_month, price_per_million)` and
# `fit_in(budget, mean_tokens)` (how many whole notices fit in a token budget). Then fill the two
# lines below for one tokeniser.

# %%
PRICE = 1.00          # SAR per million input tokens: an example price, not a vendor's
PER_MONTH = 6000      # notices a month in each language (case figure)
BUDGET = 8000         # tokens of context reserved for example notices in a prompt


def month_cost(mean_tokens: float, notices_per_month: int, price_per_million: float) -> float:
    # BEGIN SOLUTION
    return round(mean_tokens * notices_per_month * price_per_million / 1_000_000, 4)
    # END SOLUTION


def fit_in(budget: int, mean_tokens: float) -> int:
    # BEGIN SOLUTION
    return int(budget // mean_tokens)
    # END SOLUTION


# %%
lines = {}
for name in NAMES:
    for lang in ("en", "ar"):
        mean = sum(counts[(name, lang)]) / len(notices)
        try:
            lines[(name, lang)] = (round(mean, 1), month_cost(mean, PER_MONTH, PRICE), fit_in(BUDGET, mean))
        except NotImplementedError:
            lines[(name, lang)] = tuple(U.reference("cost_lines")[name][lang])
for name in NAMES:
    (me, ce, fe), (ma, ca, fa) = lines[(name, "en")], lines[(name, "ar")]
    print(f"{name}: English {me} tokens a notice, SAR {ce} a month, {fe} notices in {BUDGET:,} tokens")
    print(f"{' ' * len(name)}  Arabic  {ma} tokens a notice, SAR {ca} a month, {fa} notices in {BUDGET:,} tokens")
U.check(all(list(lines[(n, l)]) == U.reference("cost_lines")[n][l] for n in NAMES for l in ("en", "ar")),
        "cost and context lines match the reference")

# %% [markdown]
# ## 6 · Two claims for the behaviour sheet, and the log (10')
#
# ✏️ **Exercise** · Write `my_claims()`. A claim is one sentence that a run backs, for example "on tokeniser X, an Arabic notice costs
# N times the tokens of its English twin (run 1.1-001)". Write two of your own, then log the run:
# `U.log_run` appends it to `labs/runs/lab1_1.jsonl` and returns the run id your sheet cites.

# %%
def my_claims() -> list[str]:
    # BEGIN SOLUTION
    name = NAMES[0]
    ratio = sum(counts[(name, "ar")]) / sum(counts[(name, "en")])
    return [f"On {name}, the 24 Arabic notices take {ratio:.2f} times the tokens of their English twins.",
            f"On {name}, full diacritics add {extra[(name, 'diacritics')]}% tokens to an Arabic notice."]
    # END SOLUTION


try:
    claims = my_claims()
except NotImplementedError:
    claims = []
print(claims)
run_id = U.log_run("lab1_1", {"source": "local", "tokenisers": NAMES,
                              "tokens_per_word": {f"{k[0]}|{k[1]}": v for k, v in table.items()},
                              "extra_share_pct": {f"{k[0]}|{k[1]}": v for k, v in extra.items()},
                              "cost_lines": {f"{k[0]}|{k[1]}": v for k, v in lines.items()}, "claims": claims})
print("logged as", run_id)

# %% [markdown]
# ## Checkpoint
#
# 1. Two notices say the same thing. Why can the Arabic one be dearer even when it has fewer words?
# <details><summary>Answer</summary>Cost follows tokens, not words. A tokeniser trained on less Arabic text has fewer whole Arabic pieces in its vocabulary, so it splits Arabic words into more tokens.</details>
#
# 2. Diacritics make a notice easier to read aloud. What do they do to its token count, and when is that worth it?
# <details><summary>Answer</summary>They add tokens (see your task 4 line). Keep them where a reading could be ambiguous, such as a name or a legal term, and leave them out of bulk notices.</details>
#
# 3. Why does the context line matter as much as the cost line?
# <details><summary>Answer</summary>The window is counted in tokens too: the same budget holds fewer Arabic notices, so fewer examples or less history fit in a prompt.</details>
#
# ## Carry forward
#
# `labs/runs/lab1_1.jsonl` holds your run and its two claims. The behaviour sheet cites it by run
# id. Lab 1.2 starts from its own files.
