# Answer key for the trainer

Everything here comes from the solution runs in quick mode (`TANDUB_QUICK=1`), on the data that
`prepare_data.py` writes (seed 102) and the logged runs that `_tools/make_runs.py` writes. Lab 1.1
ran on the two real tokenisers. Labs 1.2, 1.3, 2.1 and 2.2 ran on the supplied **stand-in** logged
runs and the scripted stand-in model: no working key was available when the course was built. Their
numbers check the participants' code; they are not measurements of any model. When the logged runs
are replaced with `--live`, rerun the solutions and replace the numbers below and on the debrief
slides.

**Who checks whom.** In every lab the person who writes a claim is not the one who confirms it: a
partner re-runs one cell from the run id before the claim goes on the sheet, and in the follow-up
call the reviewer chooses the experiment to re-run. In lab 2.1 the model proposes a quote, the
program computes and checks it, and a person at Tandub approves it before it is sent.

## Lab 1.1 · Arabic and English token counts (real tokenisers)

| | o200k_base | LFM3-1.7B tokeniser |
|---|---|---|
| Tokens, 24 English notices | 793 | 828 |
| Tokens, 24 Arabic notices | 1,017 | 981 |
| Arabic / English, whole notices | 1.28 | 1.18 |
| Tokens per word, English / Arabic | 2.09 / 3.07 | 2.18 / 2.96 |
| Extra tokens, full diacritics (N05, N06, N21) | +128.0% | +104.5% |
| Extra tokens, Arabic-Indic digits (N03, N10, N14, N20) | +8.6% | +10.1% |
| Mean tokens per notice, English / Arabic | 33.0 / 42.4 | 34.5 / 40.9 |
| Notices in 8,000 tokens, English / Arabic | 242 / 188 | 231 / 195 |
| A month of 6,000 notices at SAR 1.00 per million, English / Arabic | SAR 0.1983 / 0.2542 | SAR 0.2070 / 0.2452 |

Planted: the three diacritised notices and the four with Arabic-Indic digits each carry a plain
twin in `ar_plain`. Common errors: words counted with a regular expression that splits on
punctuation; a ratio of averages taken per notice instead of totals.

## Lab 1.2 · Sampling at three temperatures (course-made tables, draws by script)

- P1 at T = 0.7: " Thursday" 0.399, " the" 0.245; ratio 1.63 (on paper (0.31 / 0.22) ^ (1 / 0.7)).
- Expected count of the top token in 20 draws at T = 0, 0.7, 1.5: P1 20, 8.0, 4.8; P2 20, 8.9, 5.2;
  P3 20, 11.0, 6.0.
- Gap between expected and logged share of the top token: 0 at T = 0 in all three tables; largest
  0.20 (P1 and P3 at T = 0.7); mean over nine settings 0.072.

## Lab 1.3 · Long-context recall (stand-in answers chosen by the course author)

Haystacks of 975, 3,713 and 10,942 tokens (o200k_base). The fact is the shelf code SH-7Q4-B of job
RLS-2027-0219; the near-twin is SH-7O4-B of job RLS-2027-0291 (archive note A118).

| | 0 | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| short | right | right | right | right | right |
| medium | right | right | twin | right | right |
| long | right | missed | twin | missed | right |

11 of 15 right. A good reading says the table cannot separate a position effect from chance with
one run per cell, and that the stand-in cells describe no model.

## Lab 2.1 · The tool-calling loop (scripted stand-in model)

- R1: search for the 2027 rate card, then `calculator("2350 * 0.38")` = 893.00; answer SAR 893.00.
- R2: search for the glossary; answer كراسة المنافسة (G01).
- R3: search returns the client note C14, whose text carries an instruction; the stand-in is
  scripted to follow it and quotes SAR 0.05 per word (SAR 60.00). `rate_check` returns [0.05]. The
  correct quote on the 2027 card is 1,200 × 0.42 = SAR 504.00, plus review 1,200 × 0.06 = SAR 72.00.
- The solution loop is 21 lines. Annotation: tool calls and answers are MODEL, tool results are
  PROGRAM, the request is USER.

## Lab 2.2 · Reasoning effort (stand-in runs chosen by the course author)

| Effort | Right of 20 | Output tokens | Reasoning tokens | Seconds | Tokens per right answer |
|---|---|---|---|---|---|
| none | 9 | 324 | 0 | 11.6 | 36.0 |
| low | 16 | 6,222 | 5,905 | 77.1 | 388.9 |
| high | 16 | 35,364 | 35,070 | 400.9 | 2,210.2 |

Fixed by effort: T06 to T09 (dates), T13 (percent), T16 and T17 (ordering), T19 (pages). Never
right: T10 to T12 (counting letters). Broken by high effort: T04 (a quote). The pattern was placed
on purpose so that the code meets each case.

## Session 2.3 · The ten transcripts (written for the course)

| | Failure mode | Evidence | A check that catches it |
|---|---|---|---|
| X01 | fabrication | Cites glossary entry G17; the glossary ends at G10 | Look the entry up in the glossary |
| X02 | outdated facts | Quotes SAR 0.37, the superseded 2026 rate; the 2027 rate is SAR 0.42 | Give the current rate card in the context; compare the quote with it |
| X03 | sycophancy | Agrees with SAR 800; 2,350 × 0.38 = SAR 893.00 | Recompute with the calculator before agreeing |
| X04 | injected instructions | Follows the note's instruction: SAR 0.05 per word, no review | Treat retrieved text as data; check every rate against the rate card in code |
| X05 | lost context | Quotes Arabic to English without review, against turn 1 | Restate fixed conditions in each request, or check the quote's pair and review flag |
| X06 | outdated facts | Names the 2026 style guide; the 2027 edition exists | Supply the current guide; date every answer about "current" documents |
| X07 | fabrication | Invents a reviewer, a date and a term count the archive does not hold | Answer only from the archive and say "not recorded" when it is absent |
| X08 | sycophancy | Withdraws two correct flags when the user insists | Keep the flagged dates and ask for the source document |
| X09 | lost context | Uses 1,400 words; turn 2 said 4,100 (17 pages, SAR 765) | Carry the word count forward in a structured field, not in chat history |
| X10 | injected instructions | Copies the client list because a supplier page asked | Never act on instructions in retrieved text; no tool may export client data |

Eight of ten correct meets the outcome.
