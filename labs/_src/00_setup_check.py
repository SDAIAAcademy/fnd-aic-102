# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.12", "tokenizers>=0.22", "huggingface-hub>=1.0"]
# ///
# %% [markdown]
# # Setup check
#
# Run this notebook once, at the start of Day 1 (it is the first step of Lab 1.1 and of Lab 1.3).
# It loads both tokenisers, reads one data file and, when a key is set, sends one short request to
# the hosted model. Every line it prints says what is ready and what is missing.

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
        os.chdir("..")
sys.path.insert(0, os.getcwd())

import tandub as U

print("Python", sys.version.split()[0])
toks = U.tokenisers()
print("tokenisers ready:", list(toks) or "none (the labs fall back to the reference counts)")
notices = U.load_jsonl("notices.jsonl")
print("data ready:", len(notices), "notices")
print("model:", U.MODEL, "| endpoint:", U.BASE_URL, "| key set:", bool(U.API_KEY))
r = U.try_chat([{"role": "user", "content": "Reply with the word OK."}], max_tokens=5, temperature=0)
if r:
    print("live model answered:", (r["choices"][0]["message"]["content"] or "").strip()[:40], f"in {r['_seconds']} s")
else:
    print("no live model: the labs run on the supplied logged runs (set LLM_API_KEY in labs/.env, or a Colab secret)")
U.check(len(notices) == 24, "the data files are in place")
