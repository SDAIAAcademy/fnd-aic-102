# How Language Models Work: labs

Hands-on notebooks for the SDAIA Academy course **FND-AIC-102 How Language Models Work (كيف تعمل النماذج اللغوية)**. Every lab works on **Tandub Language Services**, a fictional translation and localisation firm whose quality team writes a behaviour sheet for a small hosted model before it drafts bilingual client notices. Each lab starts from a supplied reference state, so none depends on an earlier one.

A laptop processor or a Colab CPU runtime is enough. Nothing downloads a model: lab 1.1 fetches two tokeniser vocabulary files (a few megabytes) on first use.

## Quick start

**Google Colab.** Open a notebook from the course page; its first cell clones this repository and installs `requirements-colab.txt`. For live calls add your key in the Secrets panel as `LLM_API_KEY` and turn on notebook access.

**Locally.**
```bash
git clone https://github.com/SDAIAAcademy/fnd-aic-102
cd fnd-aic-102/labs
cp .env.example .env           # then paste your key into .env
uv sync                        # creates the environment from pyproject.toml (uv.lock pins every version)
uv run jupyter lab
```

Run `00_setup_check.ipynb` once at the start of Day 1.

## The hosted model

| Setting (`.env`) | Default | Notes |
|---|---|---|
| `LLM_API_KEY` | none | a free key from the endpoint; `OPENROUTER_API_KEY` is read too |
| `LLM_BASE_URL` | `https://openrouter.ai/api/v1` | any endpoint with a chat-completions API |
| `LLM_MODEL` | `liquid/lfm-3-1.7b:free` | a small open-weight model listed as free, with logprobs, tools and reasoning; choose another if it is withdrawn or busy, and name it on your sheet |
| `TANDUB_TOKENIZER` | `LiquidAI/LFM3-1.7B` | the public model page the second tokeniser's vocabulary file is fetched from |
| `TANDUB_QUICK` | `0` | `1` makes every solution run in seconds and sends fewer live requests |
| `TANDUB_OFFLINE` | `0` | `1` sends no request even when a key is set |

Free tiers limit requests (on the default endpoint, 20 a minute and 50 a day without purchased credits: [rate limits](https://openrouter.ai/docs/api_reference/limits)). Each lab therefore reads logged runs supplied with the course (`data/runs/`) and adds a few live calls, which `tandub.log_run` writes with their run id to `labs/runs/`. Send only the course's synthetic texts to the endpoint.

**The supplied logged runs of this edition are a stand-in.** No working key was available when the course was built, so `data/runs/*.jsonl` was written by `_tools/make_runs.py`, not by a model. Every record says `"source": "stand-in"`, and the notebooks print a notice when they read them. A trainer with a key replaces them with `uv run _tools/make_runs.py --live` (255 requests: more than five days of a free tier without credits, or one day with purchased credits) and then updates the slides and `solutions/answer_key.md`.

## Notebooks

| Day | Session | Notebook | AI policy |
|---|---|---|---|
| 0 | Setup | [`00_setup_check.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/00_setup_check.ipynb) | |
| 1 | Tokens and Arabic script | [`D1_1_token_counts.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/D1_1_token_counts.ipynb) | **AI-off** |
| 1 | One token at a time | [`D1_2_sampling.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/D1_2_sampling.ipynb) | **AI-off** |
| 1 | Context windows and recall | [`D1_3_recall.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/D1_3_recall.ipynb) | AI-tutor for code |
| 2 | The program runs the tools | [`D2_1_tool_loop.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/D2_1_tool_loop.ipynb) | AI-tutor for code |
| 2 | What extra effort buys | [`D2_2_effort.ipynb`](https://colab.research.google.com/github/SDAIAAcademy/fnd-aic-102/blob/main/labs/D2_2_effort.ipynb) | AI-tutor for code |

Session 2.3 (failure modes) has no notebook: it classifies the ten transcripts of `data/transcripts.jsonl` on the sheet `sheets/transcript_classification.md`. The behaviour sheet starts from `capstone/behaviour_sheet_template.md`.

## Files

| Path | What it is |
|---|---|
| `prepare_data.py` | Writes the case data into `data/` (standard library, seed 102) |
| `tandub.py` | Shared helpers: data, quick mode, references, the endpoint client, run logging, the stand-in model of lab 2.1 |
| `data/` | The case data, the supplied logged runs (`runs/`) and the reference results of the safety nets (`reference/`) |
| `_src/` | The percent-format sources of the notebooks; `_tools/py2nb.py` builds the notebooks and `solutions/` from them |
| `_tools/` | The logged-run writer, the reference writer, the numbers of the concept slides, the staged-files scan |
| `solutions/` | The solution notebooks and the trainer's answer key |

Edit the sources, not the notebooks: from `labs/`, `uv run python _tools/py2nb.py`.
