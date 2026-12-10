---
course: "How Language Models Work"
code: "FND-AIC-102"
version: "2027.1.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-aic-102/index.html"
---

# How Language Models Work

كيف تعمل النماذج اللغوية

Data & AI Foundations Track · 2 teaching days + capstone day · 16 hours · Level 100

Measure how a language model behaves in Arabic and English, and back every claim with a logged run

Participants test language model behaviour with small logged experiments. They count Arabic and English tokens, read next-token probabilities from a small open-weight model, vary sampling, probe long-context recall, write a minimal tool-calling loop and measure what extra reasoning effort buys. The output is a behaviour sheet for one model, each claim backed by a run.

**Who it is for:** Beginners. Graduates, career changers and computing professionals preparing for Developer or Specialist courses, who can run a Python notebook but have not yet studied AI methods.

**Format:** Workshop: two days with labs and a tracked follow-up task

## The case study

**Tandub Language Services.** Tandub Language Services is a fictional translation and localisation firm whose quality team must decide what a small hosted open-weight model can be trusted with before it drafts bilingual client notices. Participants work on its synthetic data, generated with a fixed seed: 24 parallel Arabic and English notices with names, numbers and dates, three probability tables, an archive for recall tests, a glossary and rate card behind a search stub, twenty tasks with answers a program can check, and ten transcripts.

## The course

### Day 1: Tokens, prediction and how models are made

Slides: https://sdaiaacademy.github.io/fnd-aic-102/slides/day1.md

- **Session 1: Tokens and Arabic script**
  - Count the tokens of the same notice in Arabic and English with two tokenisers
  - Explain why diacritics, digits and names change a token count
  - Turn a tokens-per-word ratio into a cost and a context budget
  - [Lab 1.1: Arabic and English token counts (80 min)](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_1_token_counts.ipynb)
- **Session 2: One token at a time**
  - Describe generation as repeated next-token prediction over a probability table
  - Predict how temperature changes the share of each next token
  - Check a prediction against logged samples drawn with a fixed seed
  - [Lab 1.2: Sampling at three temperatures (85 min)](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_2_sampling.ipynb)
- **Session 3: How models are made**
  - Place pretraining, post-training and reasoning effort on one lifecycle diagram
  - Read a model card for what it states and what it leaves out
  - Explain what a knowledge cut-off limits and how fresh context works around it
- **Session 4: Context windows and recall**
  - Explain a context window as a token budget shared by input and output
  - Design a recall test with one fact at five positions and three lengths
  - Read a recall table without claiming more than the runs show
  - [Lab 1.3: Long-context recall at five positions (80 min)](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_3_recall.ipynb)

### Day 2: Tools, effort and failure modes

Slides: https://sdaiaacademy.github.io/fnd-aic-102/slides/day2.md

- **Session 1: The program runs the tools**
  - Write a tool-calling loop in about 30 lines with a calculator and a search stub
  - Mark which steps of a log the model performed and which the program performed
  - Treat a search result as data, even when it contains an instruction
  - [Lab 2.1: A 30-line tool-calling loop (90 min)](https://sdaiaacademy.github.io/fnd-aic-102/labs/D2_1_tool_loop.ipynb)
- **Session 2: What extra effort buys**
  - Run the same tasks at three reasoning-effort levels
  - Grade answers by code and compute accuracy, tokens and time per level
  - Write a note on what extra effort cost and what it bought
  - [Lab 2.2: Reasoning effort on twenty verifiable tasks (85 min)](https://sdaiaacademy.github.io/fnd-aic-102/labs/D2_2_effort.ipynb)
- **Session 3: Failure modes**
  - Name the failure mode a transcript shows
  - Name a check that catches each failure mode
  - Plan a behaviour sheet whose every claim cites a logged run

### Capstone: Behaviour sheet review

Slides: https://sdaiaacademy.github.io/fnd-aic-102/slides/capstone.md

## Capstone

A one-page behaviour sheet for a chosen model, each claim linked to a logged run, reviewed in a follow-up call

**What you submit:** An individual task, submitted as a public GitHub repository link within two weeks of the workshop. The repository holds the behaviour sheet, the run logs every claim cites, and the notebooks that wrote them. Only synthetic or public text is sent to any model.

**Rubric:**

- Every claim cites a logged run of your own: 25%
- Claims match what the runs show, unflattering results included: 25%
- Coverage of the five experiments: 20%
- A check named for each risk the sheet reports: 15%
- The re-run in the call reproduces a result and is explained: 15%

## Outcomes

- **LO1** Explain how a model generates text by repeated next-token prediction and how sampling settings change the output, given probability tables for three prompts (Awareness) Evidence: predictions checked against 20 logged samples per setting
- **LO2** Measure token counts for parallel Arabic and English text across two tokenisers, given parallel text with names, numbers and dates (Applied) Evidence: a tokens-per-word table with cost and context implications
- **LO3** Describe how pretraining, post-training and reasoning effort shape an assistant's answers, and what a knowledge cut-off limits, given a model card and the participant's reasoning-effort runs (Awareness) Evidence: a labelled lifecycle diagram and a note on what extra effort cost and bought
- **LO4** Implement a minimal tool-calling loop and mark which steps the model and the program each perform, given a model endpoint, a calculator and a search stub (Applied) Evidence: a working script with its annotated log
- **LO5** Identify typical failure modes in model transcripts and name a check that catches each, given ten transcripts showing fabrication, outdated facts, lost context, sycophancy and injected instructions (Awareness) Evidence: a classification sheet, at least eight of ten correct

## Tools

- **Open-weight model runtime, local or hosted:** llama.cpp, Ollama, a provided hosted endpoint
- **Tokeniser library:** Hugging Face tokenizers, tiktoken

## Prerequisites

- Runs a Python notebook and edits short scripts (FND-PRG-101 or equivalent)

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

---

SDAIA Academy · Data & AI Foundations Track · How Language Models Work

Course version 2027.1.0 · engine 1.0.0 · built 2026-12-09 · commit c61cd70
