"""Check of the modern-spelling text against the original-spelling text. Read-only.

The project has the speeches of every part in two forms: the original spelling
(data/character_table_original.csv) and a modernised spelling made before this
pipeline, which stage 02 reads (speech_text in data/character_documents.csv.gz).
Case study RQ32 found words in the modern-spelling text that are not in the
plays ("Wertenberg" where the play has "wert", "Actium" where it has "action")
and reports them in a table on its page.

This script counts a few more cases of the same kind, which were seen while the
texts were read for RQ32 and are not on that page. It sets the two texts side
by side, word by word, for the parts that have the same number of words in
both (4,244 of the 9,638 parts, the pairing of rq32_canon_leakage.py), and
for each word of the list below it counts what the original has in the same
place. A word is compared without the punctuation around it; the word of the
modern-spelling text must be spelled as listed, capitals included; the word of
the original is put in lower case with s for the long s.

Nothing is written. Every count recorded in PROVENANCE_LOG, Entry 021,
observation 3, under "a further count", is asserted here.

Usage:  python code/case_studies/check_modern_spelling.py
"""
from __future__ import annotations

import collections
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

# word of the modern-spelling text: (word of the original, paired places, of which the original has that word)
WORDS = {
    "endue": ("due", 189, 184),
    "and": ("an", 37230, 2847),
    "God": ("got", 1963, 338),
    "Hope's": ("hopes", 337, 334),
    "Fortune's": ("fortunes", 365, 362),
    "Astrologiam": ("astrologia", 7, 7),
    "Baize": ("bayes", 1, 1),
}
EDGE = ".,;:!?()[]\"'’‘“”-—"
LONG_S = chr(0x17F)


def main():
    modern = pd.read_csv(C.config.DATA_DIR / "character_documents.csv.gz", usecols=["TCP", "normalized_name", "speech_text"],
                         dtype=str, keep_default_na=False, low_memory=False)
    original = pd.read_csv(C.config.DATA_DIR / "character_table_original.csv", usecols=["TCP", "normalized_name", "speech_text"],
                           dtype=str, keep_default_na=False)
    original = original[original.normalized_name != "__crowd__"].reset_index(drop=True)
    assert len(modern) == len(original) == 9638 and (modern.TCP.values == original.TCP.values).all()
    assert (modern.normalized_name.values == original.normalized_name.values).all()
    found = {w: collections.Counter() for w in WORDS}
    parts = words = 0
    for a, b in zip(original.speech_text, modern.speech_text):
        A, B = a.split(), b.split()
        if len(A) != len(B):
            continue
        parts += 1
        words += len(A)
        for x, y in zip(A, B):
            y = y.strip(EDGE)
            if y in found:
                found[y][x.strip(EDGE).lower().replace(LONG_S, "s")] += 1
    assert (parts, words) == (4244, 1791172), (parts, words)
    print(f"{parts:,} parts have the same number of words in both texts ({words:,} words).")
    print(f"{'modern-spelling text':22s}{'paired places':>14s}   the original has")
    for w, (was, n_places, n_was) in WORDS.items():
        c = found[w]
        assert (sum(c.values()), c[was]) == (n_places, n_was), (w, sum(c.values()), c[was])
        print(f"{w:22s}{sum(c.values()):14,d}   " + ", ".join(f"{k} {v:,}" for k, v in c.most_common(4)))


if __name__ == "__main__":
    main()
