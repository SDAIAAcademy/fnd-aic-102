---
course: "How Language Models Work"
code: "FND-AIC-102"
version: "2027.1.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-aic-102/slides/day1.html"
---

# How Language Models Work

## Day 1: Tokens, prediction and how models are made

From the pieces a model reads to the stages that made it

#### [day1#title] Tokens, prediction and how models are made

*SDAIA Academy · How Language Models Work*

Day 1: From the pieces a model reads to the stages that made it

Data & AI Foundations Track · 2 teaching days + capstone day · 4 sessions · 3 labs · FND-AIC-102

#### [day1#agenda] Tokens, prediction and how models are made

*Today*

- **Session 1 · Tokens and Arabic script**: How a tokeniser splits Arabic and English text, and why the count is the unit of cost and of context
- **Session 2 · One token at a time**: Attention in outline, a probability over the vocabulary at every step, and how temperature and top-p reshape it
- **Session 3 · How models are made**: Pretraining, post-training, reasoning effort and the knowledge cut-off, read from a real model card into a labelled lifecycle diagram
- **Session 4 · Context windows and recall**: What fits in a context window, what falls out, and how to test whether a fact placed in it is recalled

#### [day1#setup-check] Open the setup notebook and run it once

*Before the first lab*

- **Colab:** open `labs/00_setup_check.ipynb` from the course page and run all cells.
- **A laptop:** clone the repository, then `cd labs` and `uv run jupyter lab`.
- It loads two tokenisers, reads the case data and pings the model once if a key is set.
- No key yet? Every lab runs on supplied logged runs and says so.

- **What proves it works.** The last line reads `ok: the data files are in place`, and the tokeniser line names two tokenisers.

### Session 1: Tokens and Arabic script

#### [day1#s1] Tokens and Arabic script

*Session 1*

- Count the tokens of the same notice in Arabic and English with two tokenisers
- Explain why diacritics, digits and names change a token count
- Turn a tokens-per-word ratio into a cost and a context budget

#### [day1#tokens-not-words] A model reads tokens, not words

*What a model reads*

A staff memo of 12 words, as one tokeniser (o200k_base) splits it:

`The` ` staff` ` meeting` ` moves` ` to` ` Sunday` ` ` `7` ` February` ` ` `202` `7` ` in` ` room` ` ` `4` `.`

- **17 tokens** for 12 words: common words are one token, numbers break into pieces.
- A tokeniser is a fixed vocabulary learnt before the model, plus rules to split any text into it.
- Every count, price and limit you meet today is in tokens.

#### [day1#same-memo-two-scripts] The Arabic memo takes more tokens on both tokenisers

*The same memo in two scripts*

| Memo (12 words each) | o200k_base | LFM3-1.7B tokeniser |
| --- | --- | --- |
| English | 17 | 17 |
| Arabic | 21 | 20 |

Counted with `labs/_tools/slide_examples.py` on a memo written for the slide.

> **Two tokenisers, two counts.** Each model family has its own vocabulary, so a count belongs to a tokeniser, not to a text.

#### [day1#why-arabic-splits] A vocabulary holds whole pieces of the text it was built from

*Why the counts differ*

- The vocabulary is learnt from a large text collection: frequent strings become single tokens.
- Less Arabic in that collection means fewer whole Arabic words in the vocabulary.
- Arabic attaches the article and some prepositions to the word: الموظفين is one word but often two tokens.

- **The Arabic memo, split.** `ي` `ُن` `قل` ` اجتماع` ` الموظ` `فين` ` إلى` ` يوم` The first eight tokens on o200k_base.

#### [day1#diacritics-cost] Full diacritics nearly triple the memo's tokens

*Diacritics*

- **21** plain Arabic memo
- **59** the same memo, fully diacritised
- **22** with Arabic-Indic digits

o200k_base; the LFM3 tokeniser gives 20, 52 and 21. From `labs/_tools/slide_examples.py`.

> **Use them where they help a reader:** a name, a legal term, a word with two readings. Not on every line of a bulk notice.

#### [day1#tokens-are-the-bill] Tokens are both the bill and the budget

*Tokens as cost and context*

1. **Tokens in** prompt, examples, history
2. **Tokens out** the answer, and any reasoning
3. **Price** per million tokens, in and out

- **Cost.** 1,000 messages of 30 tokens are 30,000 tokens; at 40 tokens, 40,000. At an example price of SAR 1.00 per million: SAR 0.030 against SAR 0.040.
- **Context.** The window is counted in tokens too: a text that tokenises longer leaves less room for examples and history.

#### [day1#what-tandub-asks] Tandub's question: what does each language cost us?

*The case*

- About **6,000 notices a month** in each language: deliveries, quotes, reminders, invoices.
- Names, reference codes, dates and amounts in every notice.
- Some staff write with full diacritics; some write Arabic-Indic digits.
- The quality team wants numbers before any model drafts a notice.

- **Your output.** A tokens-per-word table for two tokenisers, a cost line and a context line, and two claims for the behaviour sheet, each with its run id.

#### [day1#check-tokens] Which change cuts the token bill of a bulk notice most?

*Checkpoint*

**Question:** A team sends 5,000 short Arabic reminders a week, written with full diacritics and Western digits. Which single change lowers their token count most?

- A. Shorter words where a synonym exists
- B. Dropping the diacritics from the bulk text
- C. Switching to Arabic-Indic digits
- D. Sending an English copy as well

#### [day1#lab-1-1] Arabic and English token counts

Lab 1.1 · 80 min

A tokens-per-word table for 24 parallel notices across two tokenisers, with what it means for cost and context

[D1_1_token_counts.ipynb](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_1_token_counts.ipynb)

- [ ] Run the setup cell and load the 24 parallel notices (5 min)
- [ ] Count the tokens of every notice with both tokenisers (15 min)
- [ ] Build the tokens-per-word table by language and tokeniser (15 min)
- [ ] Find the notices that cost most and say why: diacritics, digits, names (15 min)
- [ ] Write the cost line and the context line for one month of notices (20 min)
- [ ] Write two claims for the behaviour sheet and log the run (10 min)
- [ ] ✱ Stretch: Add a third encoding and say whether the Arabic penalty shrinks

#### [day1#debrief-1-1] On Tandub's notices, Arabic takes 18% to 28% more tokens

*Lab 1.1 debrief*

| 24 notices | o200k_base | LFM3 tokeniser |
| --- | --- | --- |
| Tokens per word, English | 2.09 | 2.18 |
| Tokens per word, Arabic | 3.07 | 2.96 |
| Arabic tokens / English tokens, whole notices | 1.28 | 1.18 |
| Extra tokens: full diacritics (3 notices) | +128.0% | +104.5% |
| Extra tokens: Arabic-Indic digits (4 notices) | +8.6% | +10.1% |
| Notices that fit in 8,000 tokens, English / Arabic | 242 / 188 | 231 / 195 |

### Session 2: One token at a time

#### [day1#s2] One token at a time

*Session 2*

- Describe generation as repeated next-token prediction over a probability table
- Predict how temperature changes the share of each next token
- Check a prediction against logged samples drawn with a fixed seed

#### [day1#generation-loop] Generation is one prediction, repeated

*How text comes out*

1. **1 · Read** the tokens so far
2. **2 · Score** every token of the vocabulary
3. **3 · Pick** one token from those scores
4. **4 · Append** and go back to 1

> **Takeaway.** A paragraph is hundreds of these steps; nothing in the loop checks a fact.

#### [day1#attention-outline] Attention lets each position weigh every earlier token

*Transformers and attention, in outline*

- Each token becomes a vector (an embedding).
- Attention layers let each position mix in the tokens it finds relevant, earlier ones only.
- After many layers, the last position's vector is turned into one score per vocabulary token.
- Not every model is all attention: the small model tested here mixes attention with convolution layers.

- **The model under test.** 24 layers: 13 gated short convolutions, 5 sliding-window attention, 6 global attention; 1.73 billion parameters.

#### [day1#a-table-per-step] Each step ends in a probability table over the next token

*The output of one step*

A made-up table for "The meeting was moved to":

| Item | Value |
| --- | --- |
| " Sunday" | 0.40 |
| " next" | 0.25 |
| " the" | 0.20 |
| " room" | 0.10 |
| " noon" | 0.05 |

An endpoint can return this as logprobs: the natural logarithm of each probability.

#### [day1#temperature-reshapes] Temperature sharpens or flattens the table before the pick

*Temperature*

| Token | T = 0 | T = 0.7 | T = 1.5 |
| --- | --- | --- | --- |
| " Sunday" | 1.00 | 0.48 | 0.33 |
| " next" | 0 | 0.25 | 0.24 |
| " the" | 0 | 0.18 | 0.21 |
| " room" | 0 | 0.07 | 0.13 |
| " noon" | 0 | 0.02 | 0.08 |

Each logprob divided by T, then renormalised; T = 0 always takes the top token. Computed by `labs/_tools/slide_examples.py`.

#### [day1#top-p] Top-p keeps the smallest set that covers a share of the probability

*Top-p*

- Sort the tokens, add their probabilities until the sum reaches p.
- Drop the rest, renormalise, then sample.
- On the slide table with p = 0.9: 0.40 + 0.25 + 0.20 = 0.85, so " room" joins too; " noon" is dropped.

- **Why it matters.** A high temperature with no top-p lets very unlikely tokens through: in a notice, a wrong date or a stray word.

#### [day1#seed-not-truth] A seed repeats the draws, not the truth

*Seeds and repeatability*

- **A seed fixes.** The random numbers the sampler uses: same table, same seed, same tokens.
- **A seed does not fix.** The model version, the endpoint's own settings or the hardware: change any of them and the table changes.

> **Fluent is not verified.** SDAIA's Generative AI Guidelines for Public (SDAIA-P115, section 5.3) put the duty to verify generated content on the user.

#### [day1#check-sampling] What does temperature 0 guarantee?

*Checkpoint*

**Question:** A colleague sets temperature 0 for every client notice "so the model cannot make mistakes". What does the setting actually give her?

- A. Answers checked against the source
- B. The same notice on every endpoint
- C. Shorter notices with fewer tokens
- D. The top token at each step, from this model

#### [day1#lab-1-2] Sampling at three temperatures

Lab 1.2 · 85 min

Predictions for three probability tables at three temperatures, checked against 20 logged samples per setting

[D1_2_sampling.ipynb](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_2_sampling.ipynb)

- [ ] Load the three probability tables and read the top tokens (10 min)
- [ ] Apply a temperature by hand to one table (15 min)
- [ ] Predict the share of each token at temperatures 0, 0.7 and 1.5 (15 min)
- [ ] Draw 20 samples per setting with a fixed seed and compare (20 min)
- [ ] Check your predictions against the 20 logged samples per setting (15 min)
- [ ] Write the explanation of generation and log the run (10 min)
- [ ] ✱ Stretch: Add top-p 0.9 and say which tokens it removes from each table

#### [day1#debrief-1-2] Twenty draws land near the prediction, and T = 0 lands on it

*Lab 1.2 debrief*

- At T = 0 the gap between predicted and logged share of the top token was 0 in all three tables.
- At T = 0.7 the largest gaps were 0.20: twenty draws are few.
- Mean gap over the nine settings: 0.072.

> **What this tested.** Your arithmetic against sampling from course-made tables. It says nothing yet about a model: that needs your live runs.

### Session 3: How models are made

#### [day1#s3] How models are made

*Session 3*

- Place pretraining, post-training and reasoning effort on one lifecycle diagram
- Read a model card for what it states and what it leaves out
- Explain what a knowledge cut-off limits and how fresh context works around it

#### [day1#three-stages] Two training stages make the model; effort is spent when it answers

*From text to assistant*

1. **Pretraining** predict the next token over a huge text collection
2. **Post-training** examples and rewards that shape an assistant
3. **Answer time** reasoning tokens before the reply, if enabled

> **Takeaway.** Knowledge comes mostly from pretraining; manner, format and tool use mostly from post-training.

#### [day1#pretraining] Pretraining reads trillions of tokens to predict the next one

*Pretraining*

- The label of every position is simply the token that follows it.
- What the collection holds, the model can echo; what it lacks, the model guesses.
- The collection stops at a date: the **knowledge cut-off**.

- **The model under test, per its card.** 22 trillion tokens in two stages; the last 3.5 trillion are curated data with more agent traces and tool calls, and extend the context to 256K tokens.

#### [day1#post-training] Post-training teaches the manner of an assistant

*Post-training*

| Stage on the card | What it shapes |
| --- | --- |
| Supervised fine-tuning, 1.75 trillion tokens | Chat, reasoning, tool-call formats |
| Reinforcement learning with a length penalty | Concise answers on checkable tasks |
| On-policy distillation from six specialist teachers | One model with the teachers' skills |
| Agentic reinforcement learning | Behaviour inside agent harnesses |

> **A side effect to test:** rewards for pleasing answers can teach agreement with the user. Session 2.3 calls it sycophancy.

#### [day1#reasoning-effort] Reasoning effort buys thinking tokens at answer time

*Reasoning effort and test-time compute*

- A reasoning model writes tokens before its answer: more tokens, more chances to correct itself.
- The endpoint used here takes an effort level, from none to high and above.
- Reasoning tokens are billed as output tokens, whether or not you see them.

- **The open question.** On which tasks does extra effort change the answer, and what does each right answer then cost? Lab 2.2 measures it.

#### [day1#knowledge-cutoff] After the cut-off the model has no facts, only guesses

*Knowledge cut-off*

- **What a cut-off limits.** Anything that happened or changed after the collection was frozen: a new rate card, a renamed unit, this year's edition of a style guide.
- **What works around it.** Putting the current document in the context (retrieval, Day 2), and asking the model to answer from it only.

> **Finding.** The card of the model under test states no knowledge cut-off date. Asking the model for its own cut-off is not evidence either.

#### [day1#read-the-card] Read a model card for what it states and what it leaves out

*The model card as evidence*

| The card states | The card leaves out |
| --- | --- |
| Parameters, layers, context length, vocabulary size | The knowledge cut-off date |
| Training stages and token counts | Each language's share of the text collection |
| Supported languages, Arabic among them | Measured Arabic quality on your kind of text |
| A licence, and where it is not recommended | Behaviour on your own tasks |

LFM3-1.7B model card on Hugging Face, read 25 November 2026.

#### [day1#label-the-lifecycle] Label the lifecycle of the model under test

*Activity, 10 minutes*

1. **Stage 1** name, data, what it gives
2. **Stage 2** name, methods, what it gives
3. **At answer time** setting, cost, what it may buy

- Mark on it where the knowledge cut-off falls, and what the card says about it.
- Mark where your Day 2 effort runs will go, and where retrieval adds fresh text.

#### [day1#check-lifecycle] Where does a new fact come from?

*Checkpoint*

**Question:** Tandub issued a new style guide last month. A model released a year ago is asked which edition is in force. What would let it answer correctly?

- A. The new guide placed in the prompt, with an instruction to answer from it
- B. A higher reasoning-effort level for the question
- C. A temperature of 0 so that it answers carefully
- D. Asking the model first for its cut-off date

### Session 4: Context windows and recall

#### [day1#s4] Context windows and recall

*Session 4*

- Explain a context window as a token budget shared by input and output
- Design a recall test with one fact at five positions and three lengths
- Read a recall table without claiming more than the runs show

#### [day1#window-budget] A context window is one token budget for input and output

*The context window*

- Instructions, documents, history and the answer share it.
- Past the limit, text is cut or the request is refused.
- The model under test lists 256K tokens, input and output together.

> **In the window is not the same as used.** A fact can sit inside the budget and still be missed or confused with a similar one.

#### [day1#recall-test-design] One fact, five positions, three lengths, one near-twin

*Designing a recall test*

- **Positions.** 0, 0.25, 0.5, 0.75, 1: from the first line to the last.
- **Lengths.** Short, medium and long stretches of the same archive.
- **A near-twin.** A similar note with a code one character away, so a lucky guess is visible.

> **Score by code:** right, near-twin or missed. Never by reading the answer and deciding it "looks right".

#### [day1#one-cell-one-run] One run per cell is an anecdote, not a rate

*Reading the result*

- A cell can flip on a second run with another seed.
- Say what produced each cell: a live call, on which model and day, or a supplied log.
- Write the claim at the size of the evidence: "missed at position 0.5 of the long haystack in one run".

> **Lost context** is a failure mode of Session 2.3: the fact was given, and the answer ignores it.

#### [day1#check-recall] What does a 256K window tell you about recall?

*Checkpoint*

**Question:** The quality lead says: "The window is 256K tokens and our archive extract is 11,000, so the model will find any line in it." What is the best reply?

- A. We need a model with a larger window first
- B. It is fine once diacritics are removed
- C. Fitting is not finding: test the line at several positions
- D. Set the temperature to 0 and it will find it

#### [day1#lab-1-3] Long-context recall at five positions

Lab 1.3 · 80 min

A recall table for one archive fact placed at five positions in haystacks of three lengths

[D1_3_recall.ipynb](https://sdaiaacademy.github.io/fnd-aic-102/labs/D1_3_recall.ipynb)

- [ ] Check the endpoint and key, or switch to the logged runs (10 min)
- [ ] Build haystacks of three lengths from the archive (15 min)
- [ ] Place the fact at five positions and send each prompt (20 min)
- [ ] Score the answers by code and build the recall table (20 min)
- [ ] Write what the table shows and what it does not, and log the run (15 min)
- [ ] ✱ Stretch: Place two facts at once and test whether the second one is recalled

#### [day1#debrief-1-3] Your table is only as good as the source of each cell

*Lab 1.3 debrief*

- The supplied logs give 11 right of 15, two near-twins and two misses: placed by the course author to exercise the scorer.
- Your live cells, if any, are the only ones about a model.
- Compare your live row with the logged row: same pattern, or not?

- **For the sheet.** One recall claim, sized to the live runs behind it, with run ids, model and date.

#### [day1#wrap-up] Three things to keep

*Day 1 wrap-up*

- **Tokens are the unit.** Of cost and of context; the same text costs differently in Arabic and English, and per tokeniser.
- **One token at a time.** A table at each step, reshaped by temperature; T = 0 is repeatable, not correct.
- **Made in stages.** Pretraining gives knowledge up to a cut-off; post-training gives manner; the window holds what is fresh.

#### [day1#next] Bring a working key and your three runs

*Before Day 2*

- A key for the endpoint in `labs/.env` or a Colab secret, checked with the setup notebook.
- Your `labs/runs/` folder from today.
- Your lifecycle diagram: tomorrow's effort runs go on it.
