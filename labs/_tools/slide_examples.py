# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken>=0.12", "tokenizers>=0.22", "huggingface-hub>=1.0"]
# ///
"""Compute every number the concept slides show. From labs/:

    uv run _tools/slide_examples.py

The concept slides use parallel examples, never the lab's own data: a staff memo in place of
the client notices, a table about a meeting in place of the three lab tables, a payroll sum in
place of the rate card. The lab's own results appear only on the debrief slides.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))
import tandub as U  # noqa: E402

MEMO_EN = "The staff meeting moves to Sunday 7 February 2027 in room 4."
MEMO_AR = "يُنقل اجتماع الموظفين إلى يوم الأحد 7 فبراير 2027 في القاعة 4."
MEMO_AR_DIAC = "يُنْقَلُ اجْتِمَاعُ المُوَظَّفِينَ إِلَى يَوْمِ الأَحَدِ 7 فِبْرَايِرَ 2027 فِي القَاعَةِ 4."
MEMO_AR_INDIC = "يُنقل اجتماع الموظفين إلى يوم الأحد ٧ فبراير ٢٠٢٧ في القاعة ٤."

# a made-up next-token table for the slides: "The meeting was moved to"
SLIDE_TABLE = {" Sunday": 0.40, " next": 0.25, " the": 0.20, " room": 0.10, " noon": 0.05}


def tempered(p: dict, t: float) -> dict:
    if t == 0:
        best = max(p, key=p.get)
        return {k: float(k == best) for k in p}
    z = {k: math.log(v) / t for k, v in p.items()}
    m = max(z.values())
    e = {k: math.exp(v - m) for k, v in z.items()}
    s = sum(e.values())
    return {k: round(v / s, 2) for k, v in e.items()}


def main() -> None:
    toks = U.tokenisers()
    for name, f in toks.items():
        print(f"== {name}")
        for label, s in [("en", MEMO_EN), ("ar", MEMO_AR), ("ar diacritics", MEMO_AR_DIAC), ("ar indic digits", MEMO_AR_INDIC)]:
            pieces = f(s)
            print(f"{label:<16} words {len(s.split()):>2}  tokens {len(pieces):>3}  {pieces}")
    print("== slide table, 'The meeting was moved to'")
    for t in (0, 0.7, 1.5):
        print(t, tempered(SLIDE_TABLE, t))
    # the payroll sum of the tool slide (in place of the lab's rate card)
    print("== tool slide: 14 staff x SAR 350 allowance =", 14 * 350)
    # the cost slide: a 1,000-notice batch at 40 and 30 tokens, example price SAR 1.00 per million
    for tok in (30, 40):
        print(f"== cost slide: 1,000 messages x {tok} tokens = {tok * 1000:,} tokens, SAR {tok * 1000 / 1e6:.3f}")

    # the effort slide: two made-up levels on a 20-task set, to show cost per right answer
    for name, right, tokens in (("level A", 12, 3000), ("level B", 13, 15000)):
        print(f"== effort slide: {name} {right}/20 right, {tokens:,} output tokens, {tokens / right:.1f} tokens per right answer")


if __name__ == "__main__":
    main()
