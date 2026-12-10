<!-- academy:title -->
# How Language Models Work

كيف تعمل النماذج اللغوية

Data & AI Foundations Track · SDAIA Academy · FND-AIC-102 · Level 100

Measure how a language model behaves in Arabic and English, and back every claim with a logged run

Participants test language model behaviour with small logged experiments. They count Arabic and English tokens, read next-token probabilities from a small open-weight model, vary sampling, probe long-context recall, write a minimal tool-calling loop and measure what extra reasoning effort buys. The output is a behaviour sheet for one model, each claim backed by a run.

**Format:** Workshop: two days with labs and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/fnd-aic-102/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Explain how a model generates text by repeated next-token prediction and how sampling settings change the output, given probability tables for three prompts | Awareness | predictions checked against 20 logged samples per setting |
| LO2 | Measure token counts for parallel Arabic and English text across two tokenisers, given parallel text with names, numbers and dates | Applied | a tokens-per-word table with cost and context implications |
| LO3 | Describe how pretraining, post-training and reasoning effort shape an assistant's answers, and what a knowledge cut-off limits, given a model card and the participant's reasoning-effort runs | Awareness | a labelled lifecycle diagram and a note on what extra effort cost and bought |
| LO4 | Implement a minimal tool-calling loop and mark which steps the model and the program each perform, given a model endpoint, a calculator and a search stub | Applied | a working script with its annotated log |
| LO5 | Identify typical failure modes in model transcripts and name a check that catches each, given ten transcripts showing fabrication, outdated facts, lost context, sycophancy and injected instructions | Awareness | a classification sheet, at least eight of ten correct |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Tokens, prediction and how models are made | Tokens and Arabic script; One token at a time; How models are made; Context windows and recall | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Tools, effort and failure modes | The program runs the tools; What extra effort buys; Failure modes | [`slides/day2.html`](slides/day2.html) |
| Capstone | Behaviour sheet review |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**Tandub Language Services (شركة تَنْضُب للخدمات اللغوية)** is a fictional translation and localisation firm. Its quality team must decide what a small hosted open-weight model can be trusted with before the model drafts bilingual client notices, and writes a behaviour sheet for it. Every file is synthetic and generated with a fixed seed (`labs/prepare_data.py`, seed 102): 24 parallel Arabic and English notices with names, numbers and dates; three course-made next-token tables; a job archive of 239 notes for recall tests; a glossary and two rate cards behind a search stub; twenty tasks whose answers a program checks; and ten transcripts. Names, codes and amounts are invented; the files hold no telephone, identity, account or card numbers. The firm's own rule, modelled on SDAIA's guidelines for government use of generative AI, is that only synthetic or public text is sent to a hosted model.

## How the course is organised

Two teaching days, an AI-off scenario check at the end of Day 2, and a tracked follow-up task that ends in a review call. Sixteen hours in all (960 minutes):

| Part | Minutes | What happens |
|---|---|---|
| Instruction | 300 | Concepts, demonstrations and checkpoints in the seven sessions: 45, 40, 45 and 15 on Day 1; 40, 15 and 100 on Day 2. Sessions 1.3 and 2.3 have no lab: 1.3 ends in a lifecycle diagram, 2.3 in the classification of ten transcripts and the behaviour sheet brief |
| Labs | 420 | Lab 1.1 80, lab 1.2 85, lab 1.3 80, lab 2.1 90, lab 2.2 85 |
| Assessment | 60 | The supervised scenario check at the end of Day 2: rules and devices away 5, the check 50, collection 5 |
| Guided self-study | 120 | The tracked follow-up task: re-run three experiments live on the chosen model (60), write the behaviour sheet (60) |
| Capstone | 60 | The follow-up call in groups of six: opening 3; six participants each with a 4-minute talk, 4 minutes of re-run and questions and 1 minute of changeover (54); close 3 |

Day 1 is 390 minutes of teaching; Day 2 is 330 minutes of teaching and the 60-minute check.

## Assessment

- Supervised AI-off scenario check (30%)
- Lab notebooks with logged runs (30%)
- Behaviour sheet (40%)

**Passing:** 60% overall and at least 50% on the scenario check.

**Authenticity:** In the follow-up call the participant re-runs one experiment from the sheet and explains its result.

**Certificate:** completion with assessed work.

The behaviour sheet is scored with the rubric of the capstone deck (five criteria, 100 points); the scenario check items are kept out of this repository.

## AI policy

AI-off for the scenario check and the first two labs; AI-tutor for code in the other labs; AI-full for the behaviour sheet, whose claims must cite the participant's own runs.

## Responsible use

Participants treat fluent output as unverified, spot instructions injected through retrieved text, and measure the extra token cost Arabic text can carry; labs use synthetic and public text only

## The capstone: a behaviour sheet

A one-page behaviour sheet for a chosen model, each claim linked to a logged run, reviewed in a follow-up call. Each participant submits a public GitHub repository link within two weeks of the workshop, holding the sheet (`labs/capstone/behaviour_sheet_template.md` is the starting point), the run logs each claim cites and the notebooks that wrote them. In the call the participant presents the sheet in four minutes, then re-runs one experiment and answers questions in four.

## Models and logged runs

The labs call a small open-weight model through a free hosted endpoint with a chat-completions API (`labs/.env.example`; the model and the endpoint are settings, so any comparable model can be the one under test). Each lab reads logged runs supplied with the course and adds a few live calls of the participant's own. **The supplied logged runs of this edition are a stand-in**: no working key was available when the course was built, so `labs/data/runs/` was written by `labs/_tools/make_runs.py`, not by a model, and every record says so. Lab 1.1 needs no model and runs on the real tokenisers. A trainer with a key replaces the stand-in with `uv run _tools/make_runs.py --live` (from `labs/`) and then updates the debrief slides and `labs/solutions/answer_key.md`.

<!-- academy:labs -->
## Labs

Every lab is a notebook in `labs/`. Open it in Google Colab from the course page, or run it locally with `uv`. Exercises raise `NotImplementedError` until they are done; the reference versions are in `labs/solutions/`.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Arabic and English token counts | [`D1_1_token_counts.ipynb`](labs/D1_1_token_counts.ipynb) |
| 1.2 | Day 1 · Session 2 | Sampling at three temperatures | [`D1_2_sampling.ipynb`](labs/D1_2_sampling.ipynb) |
| 1.3 | Day 1 · Session 4 | Long-context recall at five positions | [`D1_3_recall.ipynb`](labs/D1_3_recall.ipynb) |
| 2.1 | Day 2 · Session 1 | A 30-line tool-calling loop | [`D2_1_tool_loop.ipynb`](labs/D2_1_tool_loop.ipynb) |
| 2.2 | Day 2 · Session 2 | Reasoning effort on twenty verifiable tasks | [`D2_2_effort.ipynb`](labs/D2_2_effort.ipynb) |
<!-- /academy:labs -->

## Prerequisites

- Runs a Python notebook and edits short scripts (FND-PRG-101 or equivalent)

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Open-weight model runtime, local or hosted:** llama.cpp, Ollama, a provided hosted endpoint
- **Tokeniser library:** Hugging Face tokenizers, tiktoken
<!-- /academy:tools -->

<!-- academy:sources -->
## Sources

### National references

- [SDAIA: Generative Artificial Intelligence Guidelines for Government (SDAIA-P116, version 1, May 2025)](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
- [سدايا: مبادئ الذكاء الاصطناعي التوليدي للجهات الحكومية (SDAIA-P116، الإصدار 1، مايو 2025)](https://sdaia.gov.sa/ar/SDAIA/about/Files/GenAIGuidelinesForGovernmentARCompressed.pdf)
- [SDAIA: Generative Artificial Intelligence Guidelines for Public (SDAIA-P115, version 1, May 2025)](https://sdaia.gov.sa/en/SDAIA/about/Files/GenerativeAIPublicEN.pdf)
- [سدايا: مبادئ الذكاء الاصطناعي التوليدي للعموم (SDAIA-P115، الإصدار 1، مايو 2025)](https://sdaia.gov.sa/ar/SDAIA/about/Files/GenerativeAIPublicAR.pdf)
- [SDAIA: Regulations and policies (index page)](https://sdaia.gov.sa/en/SDAIA/about/Pages/RegulationsAndPolicies.aspx)

### The model under test and its endpoint

- [LiquidAI LFM3-1.7B model card (read 25 November 2026)](https://huggingface.co/LiquidAI/LFM3-1.7B)
- [OpenRouter: list of models and their supported parameters](https://openrouter.ai/api/v1/models)
- [OpenRouter: request parameters (temperature, seed, logprobs, top_logprobs, reasoning)](https://openrouter.ai/docs/api_reference/parameters)
- [OpenRouter: reasoning tokens and effort levels](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens)
- [OpenRouter: rate limits for free models](https://openrouter.ai/docs/api_reference/limits)

### Tokeniser libraries

- [tiktoken (BPE tokeniser library)](https://github.com/openai/tiktoken)
- [Hugging Face tokenizers](https://github.com/huggingface/tokenizers)

### Model runtimes (examples of the runtime slot)

- [llama.cpp](https://github.com/ggml-org/llama.cpp)
- [Ollama](https://github.com/ollama/ollama)
<!-- /academy:sources -->

### National references

- SDAIA generative AI guidelines: version 1 of May 2025, the edition that SDAIA's regulations and policies page links to (https://sdaia.gov.sa/en/SDAIA/about/Pages/RegulationsAndPolicies.aspx, checked 25 November 2026):
  - Generative Artificial Intelligence Guidelines for Government, SDAIA-P116 («مبادئ الذكاء الاصطناعي التوليدي للجهات الحكومية»): https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf (Arabic: https://sdaia.gov.sa/ar/SDAIA/about/Files/GenAIGuidelinesForGovernmentARCompressed.pdf)
  - Generative Artificial Intelligence Guidelines for Public, SDAIA-P115 («مبادئ الذكاء الاصطناعي التوليدي للعموم»): https://sdaia.gov.sa/en/SDAIA/about/Files/GenerativeAIPublicEN.pdf (Arabic: https://sdaia.gov.sa/ar/SDAIA/about/Files/GenerativeAIPublicAR.pdf)
