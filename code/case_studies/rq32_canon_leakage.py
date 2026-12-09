"""Case study — RQ32: How much canon leakage survives name masking?

Builds docs/case-studies/rq32-canon-leakage.html and, beside it,
rq32_name_residue.csv (the name-like word forms with their counts),
rq32_play_signal.csv (one row for each text), rq32_sample_read.csv (the 200
occurrences that were read) and rq32_control_texts.csv (the checksums that tie
the control run to the texts counted here). Read-only with respect to data/.

The worry. The embedding model has read Shakespeare many times. If it
recognises a famous play or part in the speeches it is given, it may place the
part by what it knows about the play and not by how the part speaks. Stage 02
masks names of persons and places before the text is embedded. The register
asks how much recognition is left after that, and names two tools: probes of
famous characters, and a comparison of vectors made with and without names.

Original design, 8 December 2026 (before the GPU control)
  A comparison of vectors made with and without names needs the embedding
  model. The model cannot be run in the environment where this study was
  made (the model host is blocked there, and the project's own machine for
  embedding is a server with a graphics card). No stored run is a usable
  control: the run of May 2026 kept the names, but it also used the original
  spelling and an earlier assignment of speeches to speakers (1,516 of its
  12,630 part ids exist in the current table), so three things differ at
  once. Tests 1 to 3 below use only the stored text and the stored vectors.
  Test 4 is written out and needs one run of the model; the script
  rq32_control_embed.py makes that run.

What had been seen before the rules below were written
  The Methods page says that name-like tokens survive in the cluster
  vocabularies ("mephastophilis") and that a second masking pass is a
  recorded open item. The code of stage 02 was read to learn how names are
  found. The ids and word counts of the May 2026 run were compared with the
  current table (the figures above). No count of surviving names had been
  made, and no test below had been run in any form.

Tests fixed before any of them was run
  1. What is left in the embedded text (counts, no chance model).
     a. Names of the play's own speakers. For each play, the name words of its
        speakers exactly as stage 02 collects them (cast_name_tokens). Their
        occurrences in the play's speeches before masking (speech_text) and
        after (speech_text_embedding), in any letter case; the share removed;
        the occurrences left, split into capitalised and lower case.
     b. Other name-like words. A word form is name-like if it occurs at least
        5 times in the corpus away from the start of a sentence, at least 90%
        of those occurrences are capitalised, and it is not in the guard lists
        of stage 02 (titles, role words, personifications, sacred words).
        Occurrences per 1,000 words before and after masking; the 30 most
        frequent survivors.
     c. Both figures for Shakespeare's parts and for all other parts.
  2. Are the parts of a famous play drawn together more than their words
     explain? For each clustered part: is the nearest part, among the parts of
     all plays, a part of its own play? This "play signal" is measured in the
     unadjusted chunked space, in the unadjusted whole-document space, and in
     a baseline that knows only word counts (the 5,000 most frequent word
     forms of the embedded text, tf-idf weights, cosine). A play's excess is
     its play signal in the embedding minus its play signal in the baseline.
     If the model recognised Shakespeare's plays, their excess would be
     larger than that of other plays. Test: mean excess of Shakespeare's
     plays minus mean excess of the other plays (plays with at least 5
     clustered parts), against 2,000 shuffles of the Shakespeare label among
     plays of the same decade; two-sided p. Both embedding spaces are tested.
     The play signal in the play-adjusted space is reported beside them.
  3. Does what is left of the names matter? Over plays: the rank correlation
     between the rate of name words left in a play's embedded text (1a and 1b
     together, per 1,000 words) and the play's excess (test 2), with a p from
     2,000 shuffles of the rates among plays.
  4. The control that needs the model (not run; rules fixed now; amended
     on 2026-12-08 before any control vector existed, see below).
     Sample   the parts of Shakespeare's 38 plays and, for each, one part by
              another author from the same decade and the same tenth of part
              length (drawn without replacement, seed 2026).
     Versions (i) the stored embedded text; (ii) the same part with the names
              left in (speech_text; it also keeps the stage directions and
              abbreviations that stage 02 removes or repairs, so the
              difference is an upper bound on the effect of names).
     Check    the new vectors of version (i) must match the stored vectors
              (cosine at least 0.99 for at least 95% of the sample);
              otherwise the control is void.
     Measures (m1) the cosine between the two versions of a part, for
              Shakespeare and for the matched parts; (m2) the play signal
              inside the sample for each version and group. Leakage through
              names is the rise of (m2) from version (i) to version (ii);
              "more for Shakespeare" is the difference of the two rises, with
              an interval from resampling plays.
     Limit    recognition that does not depend on names (a famous line
              recognised from its wording) is not measured by this control.
              Tests 2 and 3 are the only evidence on it here.

Rating rule (fixed in advance)
  not yet testable  while the control of test 4 has not been run. The page
                    then reports what tests 1 to 3 found, and says plainly if
                    test 2 shows an excess for Shakespeare (p below 0.05).
  When the file of control vectors exists (data/rq32_control_embeddings.npz)
  this script runs test 4 and the rating is decided then, by the size of the
  two rises.

Details settled when the tests were written (2026-12-08)
  Test 1. The first counts were seen before these details were settled.
    * Words. A word is a run of letters, and an apostrophe or a hyphen between
      letters does not end it; a final 's is taken off ("Caesar's" counts
      under "caesar"). A first count that cut words at apostrophes was
      dominated by the letter s of "what's".
    * Guard lists in 1b. A form is left out if it, or its part before a first
      apostrophe or hyphen, is in the guard lists ("I'll" is the pronoun I).
    * "Other" in 1b. In a play, a name-like form is counted under 1b unless
      it is one of that play's own name words (1a).
    * The long s. 817 of the 22,835 name words that stage 02 collects contain
      the long s of the old speech prefixes ("Horeſtes"), which the
      modern-spelling text does not use. Rule 1a is run with the name words
      exactly as collected. A second count reads the long s as s and drops
      the words that then fall in the guard lists ("maſter"). The second
      count is not fixed in advance.
    * Parts. Test 1 counts all 9,638 parts of the table (557 texts), which
      is the text that stage 02 masked. "Shakespeare's parts" are the parts
      of texts whose author field names him without a mark of doubt.
  Tests 2 and 3. Settled before either was run in any form.
    * Parts: the 6,466 clustered parts. The nearest part is the part with
      the highest cosine among the other 6,465.
    * Baseline: scikit-learn's TfidfVectorizer over the 5,000 most frequent
      word forms (runs of letters, lower case) of the embedded text of
      these parts, with its default weights.
    * Shakespeare's plays: the 38 texts with clustered parts whose author
      field names him without a mark of doubt. Two texts credited to him
      with "(?)" count among the others.
    * Decade: the decade of first performance used by the other case
      studies (t.yg). Texts without one form a group of their own.
    * Test 3 takes the rate over the embedded text of a play's clustered
      parts, because test 2 is about those parts. The rate is 1a (all
      occurrences left, name words as collected) plus 1b.
  Test 4, amended on 2026-12-08. No control vector existed, and tests 2 and 3
  had not been run in any form. Three things in the rule as first fixed
  (above) are changed, for the reasons given; the rest stands.
    * Every part, not a sample. As first fixed, the control embedded
      Shakespeare's parts and one matched part for each. A matched part
      would have been in the sample without the other parts of its play, so
      its play signal could not be measured, and measure m2 would have had
      nothing to compare Shakespeare with. The run of July 2026 embedded all
      9,638 parts in 5 minutes 15 seconds (PROVENANCE_LOG, commit 2c9ac1d),
      so the control embeds every part in both versions and no sample is
      drawn.
    * Version (ii). As first fixed it was speech_text as it stands, which
      differs from the embedded text by more than the names. It is now the
      text as stage 02 has it just before it masks: the same repairs and the
      same removal of stage directions (its functions repair_tcp and
      strip_stage_directions), no masking. This script checks, word by
      word, that version (ii) and the stored embedded text differ only
      where the stored text has a placeholder. The difference between the
      two versions is then the effect of the masking and not an upper bound.
      The repair of abbreviation marks is run with the corpus word list only
      (the rule stage 02 uses when the package wordfreq is absent), so that
      the text does not depend on the machine; the check shows that this
      reproduces the stored text.
    * Measures. (m1) the cosine between the two versions of a part: its mean
      for Shakespeare's clustered parts and for the other clustered parts,
      and their difference within fifths of the rate of masked places per
      1,000 words (a part with more names moves more), weighted by the number
      of Shakespeare's parts in each fifth, with an interval from resampling
      plays. (m2) the play signal of test 2 (nearest part among the 6,466
      clustered parts, unadjusted space; the play-adjusted space beside it)
      for each version. Leakage through names is the rise of m2 from version
      (i) to version (ii). "More for Shakespeare" is the mean rise of his 38
      plays minus the mean rise of the other plays with at least 5 clustered
      parts, with the shuffle of test 2 (2,000 shuffles of the label inside
      decades, two-sided p) and an interval from resampling plays.
    * The check stands as fixed, now over every part: the new vector of
      version (i) must have a cosine of at least 0.99 with the stored vector
      for at least 95% of the parts; otherwise the control is void.
    * Both scripts must use the same texts. This script writes a checksum of
      both versions of every part to docs/case-studies/rq32_control_texts.csv.
      rq32_control_embed.py builds the texts again on the server and stops
      before it loads the model if a checksum differs.
    * The control vectors are kept as 16-bit numbers (59 MB for both
      versions; about 55 MB as the file is written). This script shows on the
      stored vectors how many nearest parts change when the vectors are
      rounded in that way.
    * Rating once the control has been run: "promising" if the check of
      the control passes, whatever the two rises are, because recognition
      that does not depend on names stays untested; "not yet testable" if
      the check fails. "Strong" is not open to this study as designed.

Added after the results were seen (marked on the page; not fixed in advance)
  a. A reading of the 30 most frequent survivors of 1b (personal name,
     title, common noun with a capital, error of the modern-spelling text
     and so on), made by reading the places where they occur, with the
     count of each form in the original-spelling text beside it.
  b. Words that the modern-spelling text puts in the place of another word
     ("Wertenberg" for "wert", "Actium" for "action"), counted in the
     original-spelling and the modern-spelling tables.
  c. Test 3 again with the capitalised occurrences only, and without the
     forms of the 30 that were read as not names.
  d. Six example parts (the examples of RQ30 and RQ31): what is masked in
     each and which name-like words are left.
  e. A reading of 200 of the occurrences left under rule 1b, drawn at random
     (seed 327), each with the words around it. The reading is in SAMPLE_READ;
     the script checks that the sample drawn is the sample that was read.
  f. Where the nearest part of a part is (its own play, another play by the
     same author, elsewhere), and test 2 again with the parts of the author's
     other plays not eligible as the nearest part.
  g. The excess of each author with 8 or more plays in the comparison, and
     the rank correlation between the number of plays by a play's author and
     the play's excess.
  h. Shakespeare's plays one by one, in the order of their excess; the texts
     taken from the First Folio and the others.
  i. Test 2 with the baseline built in four other ways (BASELINES), without
     any baseline, with the label shuffled among plays of the same decade and
     about the same number of parts, and without the two texts of the
     comparison that print the same speeches.
  j. Names of a play's own speakers left in another spelling (the rule is in
     variant_of), and test 3 with that rate. A first count left out spellings
     that differ only in i and j or u and v; the rule was corrected before the
     page was written (8,318 places by the first count, 8,992 by the rule as
     it stands). Where two name words of a play fit a form equally well, the
     first in alphabetical order is taken. Before that was fixed, the name
     word taken depended on the order in which Python read the set, and the
     first full run of the script stopped at its own check of one pair; no
     total was affected, only which of two names a place was counted under.
  k. Rarer forms: always capitalised, one to four occurrences.
  l. The words of the cluster pages' vocabulary lists, classed by rule 1b.
  m. How stage 02's own lists and its corpus word list explain what is left;
     the words masked most often; rule 1b counted in the cleaned text before
     masking as well as in the speeches as they stand.

Trying the code of test 4. With RQ32_CONTROL set to the path of a file of
made-up vectors, the script runs test 4 on that file, says on the page that
the vectors are made up, and writes the page and the four files to the folder
named by RQ32_TRIAL_OUT (default /tmp/rq32_trial/case-studies), not to the
site.

Update, 9 December 2026. The GPU run for test 4 is complete. The text above
records the rules and circumstances before that run. With the verified NPZ
in the data directory, this script reports the replication check and both
measures. A passing control adds per-play masked, named and difference
columns to rq32_play_signal.csv for both spaces. Word-count baselines freeze
the forms tied at the vocabulary cutoffs in rq32_tfidf_ties.json. These are
the choices of the Linux NumPy 2.2.6 frequency sort. They reproduce the
published test-2 primary baseline for all 494 texts with clustered parts on macOS as well.

Usage:  python code/case_studies/rq32_canon_leakage.py
"""
from __future__ import annotations

import collections
import csv
import difflib
import html
import json
import os
import re
import sys
import warnings

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, table
import rq32_control_embed as CE

SLUG = "rq32-canon-leakage"
N_SHUF, N_BOOT = 2000, 2000
MIN_PARTS = 5                           # plays with at least this many clustered parts
MIN_AUTHOR_PLAYS = 8                    # authors shown one by one (addition g)
TOP = 30                                # the most frequent survivors that are read
N_READ = 200                            # occurrences left, drawn at random and read (addition e)
N_FEATURES = 5000                       # word forms of the baseline
SHAKESPEARE = "Shakespeare, William"
CONTROL = "rq32_control_embeddings.npz"
TOKEN = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*")       # a word: letters, with ' or - between letters
LETTERS = r"[^\W\d_]+"                                      # the baseline's word: a run of letters
PLACEHOLDER = re.compile(r"someone|that place|foreigners|foreign|the gods|the god", re.I)
TWO_WORDS = re.compile(r"\b(that) (place)|\b(the) (gods?)", re.I)
GLUE = chr(0xE000)                      # holds a placeholder of two words together while texts are compared
LONG_S = chr(0x17F)
SIZE_CUTS = [10, 15, 20]               # bands of the number of clustered parts: 5-9, 10-14, 15-19, 20 and more
BASELINES = {"every word form found in two parts or more": dict(min_df=2),
             "the 20,000 most frequent word forms": dict(max_features=20000),
             "the 1,000 most frequent word forms": dict(max_features=1000),
             "the 5,000 most frequent, counts damped (1 + log of the count)": dict(max_features=5000, sublinear_tf=True)}
# Addition b: words of the modern-spelling table that stand where the original-spelling table
# has another word (the word given), or a name in another form.
PUT_IN = {"wertenberg": "wert", "actium": "action", "beatrice": "beat", "kenned": "kent", "due": "dew",
          "lyons": "lyons", "taylor": "taylor", "flaviam": "flavia", "victoriam": "victoria"}
EXAMPLES = ["A68727::SHYLOCK", "A07074::MALEVOLE", "A11954.32::HAMLET", "A01839::SELIMUS",
            "A13843::VINDICE", "A11966::FALSTAFF"]

# Addition a: how each of the 30 most frequent survivors of rule 1b was read, from the places
# where it occurs in the embedded text: (kind, note, part, words of that part). The kinds:
# "name" (a person, a people or a place), "title" (a form of address), "word" (an ordinary word
# printed with a capital), "sacred" (a sacred name), "error" (a word that the modern-spelling
# table has in the place of another) and "broken" (a piece of a word). main() checks that these
# are the 30 forms, in this order, and that each example stands in the embedded text.
READING = {
    "s": ("broken", "a capital S that stands apart from the rest of its word", "A00958::AUBREY", "a weak woman only left To S ay their bloody hands"),
    "lordship": ("title", "form of address", "A00725::WILL", "you may thank his Lordship indeed"),
    "wertenberg": ("error", "stands for \u201cwert\u201d", "A00958::AUBREY", "As if thou Wertenberg to pass a ford"),
    "john": ("name", "first name", "A01779::VALENTINE", "John the Mercer"),
    "christian": ("word", "word for a faith; stage 02 keeps it on purpose", "A00725::SIR ABRAHAM", "as I am a Christian I cannot endure him"),
    "mr": ("title", "form of address", "A00958::MASTER-COOK", "good Mr Sheriff, let me not be printed"),
    "ladyship": ("title", "form of address", "A00725::SCUDMORE", "I'll send your Ladyship to the Devil quick"),
    "lion": ("word", "the animal", "A00725::SIR ABRAHAM", "Love, thou hast made a Lion of a Sheep"),
    "jack": ("name", "first name; in some places the noun (a vessel, a machine, a knave)", "A02070::GEORGE-A-GREENE", "Proud dapper Jack, vail bonnet"),
    "beatrice": ("error", "stands for \u201cbeat\u201d", "A00959::BUBE", "And Beatrice the Fryer, if he go not well"),
    "senate": ("word", "the body of senators", "A00979::ARMILLUS", "Commend the Senate for their gravity"),
    "christians": ("word", "word for a faith", "A00960::RALPH", "As other Christians do"),
    "\u028b": ("broken", "the first letter of a name, printed apart (\u201c\u01b2 ulcan\u201d for Vulcan)", "A01989::NEBULO", "Did \u01b2 ulcan do so?"),
    "ocean": ("word", "the sea", "A00968::THIERRY", "The rages of the Ocean have their slumbers"),
    "thomas": ("name", "first name", "A03217::GRESHAM", "Thomas Ramsies mind"),
    "harry": ("name", "first name", "A03208::ELIZABETH", "Help me to some ink and paper good Sir Harry"),
    "due": ("error", "stands for \u201cdew\u201d", "A00969::THESEUS", "The blissful Due of heaven"),
    "latin": ("word", "the language", "A00966::TOBY", "for he speaks Latin"),
    "taylor": ("word", "a tailor", "A00725::FREDERICK", "Thou'ast a good Taylor"),
    "lyons": ("word", "lions", "A01500::CORNELIA", "Tigers, and Lyons, breed with you for ever"),
    "tom": ("name", "first name", "A01779::VALENTINE", "Tom the Drapers man"),
    "jesu": ("sacred", "a form of the name Jesus, which stage 02 keeps on purpose", "A00723::DRAWER", "O Jesu."),
    "henry": ("name", "first name", "A03224.1::KING EDWARD", "King Henry is dead"),
    "anthony": ("name", "Mark Antony, or the first name", "A06982::HEROD", "I aided Anthony"),
    "kenned": ("error", "stands for \u201cKent\u201d", "A02070::KING JAMES", "My Lord of Kenned. you are welcome to the court"),
    "inn": ("word", "an inn", "A02127::BACON", "My scholar shall go bring them to their Inn"),
    "island": ("word", "an island", "A00760::NENNIUS", "To sink our Island with his Armies weight"),
    "richard": ("name", "first name", "A03224.1::CROSBY", "Think that in Richard's time"),
    "philip": ("name", "first name; in some places it stands for \u201cfillip\u201d", "A06270::ALVA", "Of royal Philip, nor withstand his right"),
    "adam": ("name", "the first man", "A00960::BRISAC", "from Adam to this time"),
}
# Addition e: the reading of N_READ occurrences drawn at random, in the order of the sample.
# N name, T title, W ordinary word, S sacred name, E error of the modern-spelling table,
# B piece of a word, D stage direction ("exit").
SAMPLE_READ = ("TNNTEWWENW" "DWWTNNNTNN" "TBWWTNWNWN" "NNNEBWNWBN" "NWNWWWNNNT"
               "TWNWWNWNNW" "WNWTBEENWN" "NBTNWNDNWN" "WWEEWWNNWN" "NNWNNNNNEW"
               "NNNNNNNWNN" "NTNWNNWNWN" "NWNNWNNSNN" "NWNNNNBTWB" "NWWNNNNWWW"
               "NNNNNNNNNN" "WNBNNTWTNE" "NNWWWNWNWN" "NWNTWWNWNN" "TNNNWTNNBT")
SAMPLE_KIND = {"N": "name of a person, a people or a place", "T": "title or form of address", "W": "ordinary word",
               "S": "sacred name", "E": "error of the modern-spelling table", "B": "piece of a word", "D": "stage direction"}
SAMPLE_ID = "61a948960e8f3b2b"          # checksum of the sample that was read (part ids and forms, in order)


# ----------------------------------------------------------------------
# words and names
# ----------------------------------------------------------------------
def form_of(w: str) -> str:
    """The form under which a word is counted: lower case, a final 's taken off."""
    f = w.lower().replace("’", "'")
    return f[:-2] if f.endswith("'s") else f


def fold(f: str) -> str:
    """A form as the old spelling might print it: i for j, u for v, s for the long s."""
    return f.replace("j", "i").replace("v", "u").replace(LONG_S, "s")


def same_length_lower(s: str) -> str:
    """Lower case, letter for letter (Python's own rule for ignoring case reads the long s as s)."""
    return "".join(c.lower() if len(c.lower()) == 1 else c for c in s)


def name_pattern(words):
    """The name words of one play as stage 02 looks for them: whole words, with a genitive
    ending allowed. Run on a lower-case copy of the text."""
    if not words:
        return None
    alts = "|".join(re.escape(x) for x in sorted(words, key=len, reverse=True))
    return re.compile(rf"(?<![^\W_])({alts})('s|s|')?(?![^\W_])")


def count_names(pat, text):
    """Occurrences of a play's name words in a text, in any letter case: (all, capitalised)."""
    if pat is None:
        return 0, 0
    n = c = 0
    for mt in pat.finditer(same_length_lower(text)):
        n += 1
        c += text[mt.start()].isupper()
    return n, c


def edit_distance(a: str, b: str, cap: int) -> int:
    """Number of letters to add, drop or change to turn a into b; cap + 1 if it is more than cap."""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > cap:
            return cap + 1
        prev = cur
    return prev[-1]


def variant_of(form: str, name_words):
    """Addition j. The name word of the play that the form is another spelling of, or None. Both
    are read with i for j, u for v and s for the long s. If they are then the same word, the form
    is a spelling of the name ("Iessica" for "Jessica"). Otherwise they must begin with the same
    letter, and one letter may differ when the shorter has 4 or 5 letters, two when it has 6 or
    more. The form itself is never one of the name words (rule 1b leaves those out). The name
    words are read in alphabetical order, and of several that fit equally well the first is
    taken, so that the count of each pair of spellings is the same in every run (the name words
    of a play are kept as a set, which Python reads in an order that changes from run to run)."""
    f = fold(form)
    best = None
    for w in sorted(name_words):
        g = fold(w)
        if f == g:
            return w
        k = min(len(f), len(g))
        if k < 4 or f[0] != g[0]:
            continue
        cap = 1 if k < 6 else 2
        d = edit_distance(f, g, cap)
        if d <= cap and (best is None or d < best[0]):
            best = (d, w)
    return best[1] if best else None


def compare_texts(named: str, masked: str):
    """The places where the text with names and the embedded text differ, word by word.
    Returns a list of (kind, words of the text with names, words of the embedded text); kind is
    "mask" when the embedded text has a placeholder there, "capital" when the two differ only
    in a capital letter, "other" for anything else."""
    glue = lambda mt: (mt.group(1) or mt.group(3)) + GLUE + (mt.group(2) or mt.group(4))
    A, B = TWO_WORDS.sub(glue, named).split(), TWO_WORDS.sub(glue, masked).split()
    if A == B:
        return []
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        a, b = " ".join(A[i1:i2]).replace(GLUE, " "), " ".join(B[j1:j2]).replace(GLUE, " ")
        kind = "capital" if a.lower() == b.lower() else "mask" if PLACEHOLDER.search(b) else "other"
        out.append((kind, a, b))
    return out


# ----------------------------------------------------------------------
# the play signal
# ----------------------------------------------------------------------
def nearest_other(X):
    """For each row, the row with the highest cosine among the others (rows of unit length)."""
    S = X @ X.T
    np.fill_diagonal(S, -9.0)
    return S.argmax(1)


def play_signal(X, pid, n_plays):
    """(per part: is the nearest part of the same play; per play: the share of its parts)."""
    own = (pid[nearest_other(X)] == pid).astype(float)
    return own, np.bincount(pid, weights=own, minlength=n_plays) / np.bincount(pid, minlength=n_plays)


def label_test(v, lab, strata, seed):
    """Mean of v over the labelled plays minus the mean over the others; a p from N_SHUF
    shuffles of the label among the plays of one stratum; an interval from resampling the
    plays of each group."""
    obs = float(v[lab].mean() - v[~lab].mean())
    rng = np.random.default_rng(seed)
    groups = [np.where(strata == s_)[0] for s_ in pd.unique(strata)]
    null = np.empty(N_SHUF)
    for b in range(N_SHUF):
        sh = lab.copy()
        for g in groups:
            sh[g] = lab[g][rng.permutation(len(g))]
        null[b] = v[sh].mean() - v[~sh].mean()
    a, o = v[lab], v[~lab]
    boot = np.array([a[rng.integers(0, len(a), len(a))].mean() - o[rng.integers(0, len(o), len(o))].mean()
                     for _ in range(N_BOOT)])
    return dict(obs=obs, p=C.two_sided_p(obs, null), null_mean=float(null.mean()),
                ci=(float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))),
                mean_lab=float(a.mean()), mean_other=float(o.mean()), n_lab=int(lab.sum()), n_other=int((~lab).sum()))


def rank_test(x, y, seed):
    """Rank correlation of x and y over plays, with a p from N_SHUF shuffles of x."""
    from scipy.stats import spearmanr
    obs = float(spearmanr(x, y)[0])
    rng = np.random.default_rng(seed)
    null = np.array([spearmanr(x[rng.permutation(len(x))], y)[0] for _ in range(N_SHUF)])
    return dict(rho=obs, p=C.two_sided_p(obs, null), n=int(len(x)))


# ----------------------------------------------------------------------
# test 4: the control (runs only when the file of control vectors exists)
# ----------------------------------------------------------------------
def control_path():
    """The file of control vectors. RQ32_CONTROL names another file (used to try the code on
    made-up vectors; the page then says so and is not written to the site)."""
    p = os.environ.get("RQ32_CONTROL")
    return (C.config.DATA_DIR / CONTROL) if not p else __import__("pathlib").Path(p)


def control(path, t, sp, m, pid, n_plays, big, sh_play, dec, sh_row, rate_masks, texts_digest):
    z = np.load(path, allow_pickle=False)
    settings = json.loads(str(z["settings"]))
    assert list(z["ids"]) == list(t.character_id.values), "the control vectors are not in the order of the table"
    assert settings["texts_digest"] == texts_digest, "the control vectors were not made from the texts counted here"
    Vm, Vn = C.c4.l2(z["masked"].astype(np.float32)), C.c4.l2(z["named"].astype(np.float32))
    c = dict(settings=settings, made_up=bool(os.environ.get("RQ32_CONTROL")))

    # the check
    same = (Vm * sp["raw"]).sum(1)
    c["check"] = dict(share=float((same >= 0.99).mean()), mean=float(same.mean()), low=float(same.min()))
    c["passed"] = c["check"]["share"] >= 0.95

    # m1: how far a part moves when its names are put back
    m1 = (Vm * Vn).sum(1)[m]
    sh = sh_row[m]
    rate = rate_masks[m]
    cuts = np.quantile(rate, [0.2, 0.4, 0.6, 0.8])
    fifth = np.digitize(rate, cuts)
    w5 = np.array([(sh & (fifth == q)).sum() for q in range(5)], float)
    assert (w5 > 0).all() and all((~sh & (fifth == q)).any() for q in range(5))

    def sums(group):
        S = np.zeros((5, n_plays)); N = np.zeros((5, n_plays))
        for q in range(5):
            k = group & (fifth == q)
            S[q] = np.bincount(pid[k], weights=m1[k], minlength=n_plays)
            N[q] = np.bincount(pid[k], minlength=n_plays)
        return S, N
    (Ss, Ns), (So, No) = sums(sh), sums(~sh)
    one = np.ones(n_plays)
    strat = lambda w: float((((Ss @ w) / (Ns @ w) - (So @ w) / (No @ w)) * w5).sum() / w5.sum())
    rng = np.random.default_rng(324)
    ids_s, ids_o = np.where(sh_play)[0], np.where(~sh_play)[0]
    boot = []
    for _ in range(N_BOOT):
        w = np.bincount(np.r_[rng.choice(ids_s, len(ids_s)), rng.choice(ids_o, len(ids_o))], minlength=n_plays).astype(float)
        if ((Ns @ w) > 0).all() and ((No @ w) > 0).all():
            boot.append(strat(w))
    c["m1"] = dict(sh=float(m1[sh].mean()), other=float(m1[~sh].mean()), diff=strat(one),
                   ci=(float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))), n_boot=len(boot),
                   cuts=[float(x) for x in cuts],
                   fifths=[dict(sh=float(m1[sh & (fifth == q)].mean()), other=float(m1[~sh & (fifth == q)].mean()),
                                n_sh=int((sh & (fifth == q)).sum()), n_other=int((~sh & (fifth == q)).sum())) for q in range(5)],
                   rate_sh=float(rate[sh].mean()), rate_other=float(rate[~sh].mean()))

    # m2: the play signal with the names masked and with the names left in
    c["m2"] = {}
    for space, (A, B) in {"unadjusted": (Vm[m], Vn[m]), "adjusted": (C.site_adjust(Vm)[m], C.site_adjust(Vn)[m])}.items():
        own_m, sig_m = play_signal(np.ascontiguousarray(A), pid, n_plays)
        own_n, sig_n = play_signal(np.ascontiguousarray(B), pid, n_plays)
        rise = sig_n - sig_m
        c["m2"][space] = dict(masked=float(own_m.mean()), named=float(own_n.mean()),
                              masked_sh=float(own_m[sh].mean()), named_sh=float(own_n[sh].mean()),
                              masked_other=float(own_m[~sh].mean()), named_other=float(own_n[~sh].mean()),
                              test=label_test(rise[big], sh_play[big], dec[big], seed=325),
                              masked_by_play=sig_m, named_by_play=sig_n, rise=rise)
    own_stored, _ = play_signal(np.ascontiguousarray(sp["raw"][m]), pid, n_plays)
    c["stored_signal"] = float(own_stored.mean())
    return c


# ----------------------------------------------------------------------
# the computation
# ----------------------------------------------------------------------
def compute():
    warnings.filterwarnings("ignore")
    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
    import inspect
    S2 = CE.load_stage("02_build_character_documents.py")
    # what the page says about stage 02 is checked against its code
    assert S2.PLACEHOLDER == {"person": "someone", "place": "that place", "nation": "foreign", "deity": "the god"}
    assert "len(toks) == 1 and (low in self.vocab" in inspect.getsource(S2.Pipeline.ner_mask)      # a single word of the corpus word list is left
    assert "capitalize ordinary" in inspect.getsource(S2.Pipeline.ner_mask)
    assert "c >= 5" in inspect.getsource(S2.build_corpus_vocab)                                    # the word list: five occurrences or more
    assert "t.capitalize()" in inspect.getsource(S2.compile_token_regex) and "t.lower()" not in inspect.getsource(S2.compile_token_regex)
    assert "('s|s|')?" in inspect.getsource(S2.compile_token_regex)                                # the genitive ending, in lower case
    assert "jew" in S2.NATIONS and "christian" not in S2.NATIONS and "christian" not in S2.GUARD
    assert "causal LM" in (C.ROOT / "code" / "03_embed.py").read_text(encoding="utf-8")
    t, sp, names = C.load()
    m = t.clustered.values
    r = dict(t=t, names=names)

    # ---- the texts: before (speech_text), with names (version ii), masked (version i, the embedded text)
    src = CE.find_documents(C.config.DATA_DIR)
    docs = CE.read_documents(src)
    assert (docs.character_id.values == t.character_id.values).all()
    before = docs.speech_text.tolist()
    masked, named = CE.build_texts(docs, S2)
    tcp = docs.TCP.values
    n = len(docs)
    stored = pd.read_csv(src, usecols=["character_id", "n_masked_person", "n_masked_place", "n_masked_nation",
                                       "n_masked_deity", "n_masked_total"], low_memory=False)
    assert (stored.character_id.values == t.character_id.values).all()
    r["stage02"] = {k: int(stored[f"n_masked_{k}"].sum()) for k in ("person", "place", "nation", "deity", "total")}
    sh_row = np.array([SHAKESPEARE in C.author_names(a) for a in t.author])
    r["sh_row"] = sh_row

    # ---- the two versions differ only where a name was masked
    kinds, places, odd = collections.Counter(), np.zeros(n, int), []
    put_back = {cid: collections.Counter() for cid in EXAMPLES}
    masked_words, odd_texts = collections.Counter(), {}
    for i in range(n):
        cid = docs.character_id[i]
        for kind, a, b in compare_texts(named[i], masked[i]):
            kinds[kind] += 1
            if kind == "mask":
                places[i] += 1
                masked_words[a.strip(".,;:!?()[]'\"")] += 1
                if cid in put_back:
                    put_back[cid][a.strip(".,;:!?()[]'\"")] += 1
            else:
                odd.append((cid, kind, a, b))
                if kind == "other":
                    odd_texts[cid] = (named[i], masked[i])
    sums_m, sums_n = [CE.checksum(x) for x in masked], [CE.checksum(x) for x in named]
    idx = {cid: i for i, cid in enumerate(docs.character_id)}
    r["reading_ok"] = {f: " ".join(ph.split()) in " ".join(masked[idx[cid]].split()) for f, (_, _, cid, ph) in READING.items()}
    r.update(masked_words=masked_words, odd_texts=odd_texts, ids=docs.character_id.tolist())
    r.update(kinds=dict(kinds), places=places, odd=odd, put_back=put_back, sums=(sums_m, sums_n),
             texts_digest=CE.digest(sums_m + sums_n), n_same=int(sum(a == b for a, b in zip(named, masked))))

    # ---- test 1a: the name words of the play's own speakers
    by_play = collections.defaultdict(list)
    for row in docs[["TCP", "normalized_name", "raw_names"]].to_dict("records"):
        by_play[row["TCP"]].append(row)
    own = {p: S2.cast_name_tokens(rs) for p, rs in by_play.items()}                      # as stage 02 collects them
    own_s = {p: {x for x in (w.replace(LONG_S, "s") for w in ws) if not S2.in_guard(x)} for p, ws in own.items()}
    pat = {p: name_pattern(ws) for p, ws in own.items()}
    pat_s = {p: name_pattern(ws) for p, ws in own_s.items()}
    a1 = np.zeros((n, 10), int)       # as collected: before, with names, masked (all, capitalised); long s as s: before, masked
    for i in range(n):
        p = tcp[i]
        a1[i, 0:2], a1[i, 2:4], a1[i, 4:6] = count_names(pat[p], before[i]), count_names(pat[p], named[i]), count_names(pat[p], masked[i])
        a1[i, 6:8], a1[i, 8:10] = count_names(pat_s[p], before[i]), count_names(pat_s[p], masked[i])
    own_low, own_cap, own_cap_shown = collections.Counter(), collections.Counter(), []
    for i in range(n):
        if a1[i, 4]:
            for mt in pat[tcp[i]].finditer(same_length_lower(masked[i])):
                if masked[i][mt.start()].isupper():
                    own_cap[mt.group(1)] += 1
                    own_cap_shown.append((docs.character_id[i], " ".join(masked[i][max(0, mt.start() - 50): mt.end() + 40].split())))
                else:
                    own_low[mt.group(1)] += 1
    r.update(own_low=own_low, own_cap=own_cap, own_cap_shown=own_cap_shown)
    r.update(a1=a1, n_name_words=sum(len(v) for v in own.values()),
             n_long_s=sum(1 for ws in own.values() for w in ws if LONG_S in w), n_name_words_s=sum(len(v) for v in own_s.values()),
             long_s_in_text=(sum(LONG_S in x for x in before), sum(LONG_S in x for x in masked)))

    # ---- test 1b: other name-like words
    st = collections.defaultdict(lambda: [0, 0, 0])      # away from a sentence start; capitalised among those; at a sentence start
    for tx in before:
        for mt in TOKEN.finditer(tx):
            w = mt.group()
            s_ = st[form_of(w)]
            if S2.SENT_INITIAL.search(tx[max(0, mt.start() - 40):mt.start()]):
                s_[2] += 1
            else:
                s_[0] += 1
                s_[1] += w[0].isupper()
    guarded = lambda f: S2.in_guard(f) or S2.in_guard(f.split("'")[0]) or S2.in_guard(f.split("-")[0])
    like = {f for f, (n_, c_, _) in st.items() if f and n_ >= 5 and c_ >= 0.9 * n_ and not guarded(f)}
    rare = {f for f, (n_, c_, _) in st.items() if f and 0 < n_ < 5 and c_ == n_ and not guarded(f)}
    rare_n = [0, 0, 0, 0]                                # rarer forms, always capitalised: before, masked (all parts; Shakespeare's)
    occ = np.zeros((n, 4), int)                          # before; masked; masked and capitalised; cleaned text with names
    left = [None] * n                                    # the name-like forms left in each part
    left_rare = [None] * n                               # the rarer capitalised forms left in each part
    surv, befc, surv_cap, namc = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    plays_left, shown = collections.defaultdict(set), collections.defaultdict(list)
    words = np.zeros((n, 3), int)                        # words before; in the embedded text; in the cleaned text with names
    for i in range(n):
        mine = own[tcp[i]]
        other = lambda f: f in like and f not in mine and not (f.endswith("s") and f[:-1] in mine)
        is_rare = lambda f: f in rare and f not in mine and not (f.endswith("s") and f[:-1] in mine)
        for mt in TOKEN.finditer(before[i]):
            words[i, 0] += 1
            f = form_of(mt.group())
            if other(f):
                occ[i, 0] += 1
                befc[f] += 1
            elif is_rare(f):
                rare_n[0] += 1
                rare_n[2] += bool(sh_row[i])
        for mt in TOKEN.finditer(named[i]):
            words[i, 2] += 1
            f = form_of(mt.group())
            if other(f):
                occ[i, 3] += 1
                namc[f] += 1
        cnt = collections.Counter()
        tx = masked[i]
        for mt in TOKEN.finditer(tx):
            words[i, 1] += 1
            f = form_of(mt.group())
            if other(f):
                cnt[f] += 1
                cap = mt.group()[0].isupper()
                occ[i, 2] += cap
                surv_cap[f] += cap
                if len(shown[f]) < 12 and tcp[i] not in {p_ for p_, _, _ in shown[f]}:
                    shown[f].append((tcp[i], docs.character_id[i], " ".join(tx[max(0, mt.start() - 60): mt.end() + 50].split())))
            elif is_rare(f):
                rare_n[1] += 1
                rare_n[3] += bool(sh_row[i])
        occ[i, 1] = sum(cnt.values())
        left[i] = cnt
        left_rare[i] = collections.Counter(f for f in (form_of(mt.group()) for mt in TOKEN.finditer(tx)) if is_rare(f))
        for f, k in cnt.items():
            surv[f] += k
            plays_left[f].add(tcp[i])
    # addition j: names of the play's own speakers left in another spelling
    var_of, var_n, var_pairs, var_plays, var_src = {}, np.zeros(n, int), collections.Counter(), set(), collections.Counter()
    for i in range(n):
        p = tcp[i]
        for src_, cnts in (("like", left[i]), ("rare", left_rare[i])):
            for f, k in cnts.items():
                if (p, f) not in var_of:
                    var_of[(p, f)] = variant_of(f, own[p])
                w = var_of[(p, f)]
                if w:
                    var_n[i] += k
                    var_pairs[(w, f)] += k
                    var_src[src_] += k
                    var_src["same letters"] += k * (fold(w) == fold(f))
                    var_plays.add(p)
    r.update(var_n=var_n, var_pairs=var_pairs, var_plays=len(var_plays), var_src=dict(var_src))
    top = [f for f, _ in surv.most_common(TOP)]
    # addition e: N_READ of the occurrences left, drawn at random, with the words around them
    total_left = int(occ[:, 1].sum())
    picks = np.sort(np.random.default_rng(327).choice(total_left, N_READ, replace=False))
    ends = np.cumsum(occ[:, 1])
    sample = []
    for k in picks:
        i = int(np.searchsorted(ends, k, side="right"))
        want, seen = int(k - (ends[i] - occ[i, 1])), -1
        mine = own[tcp[i]]
        for mt in TOKEN.finditer(masked[i]):
            f = form_of(mt.group())
            if f in like and f not in mine and not (f.endswith("s") and f[:-1] in mine):
                seen += 1
                if seen == want:
                    tx = masked[i]
                    sample.append((docs.character_id[i], f, " ".join(tx[max(0, mt.start() - 70):mt.start()].split()),
                                   mt.group(), " ".join(tx[mt.end():mt.end() + 50].split())))
                    break
    assert len(sample) == N_READ
    r["sample"] = sample
    r.update(rare_forms=len(rare), rare_n=rare_n, rare=rare, own=own)
    # addition m: how stage 02 treats the name-like forms. Its lists of deities, classical persons,
    # places and nations; its corpus word list (a run of letters found 5 times or more), which keeps
    # the named-entity step from masking a single word
    vocab = S2.build_corpus_vocab(docs[["speech_text"]].to_dict("records"))
    lists = set(S2.DEITIES) | set(S2.PLACES) | set(S2.NATIONS) | set(S2.FREQUENT_CLASSICAL_PERSONS)
    r.update(in_lists={f for f in like if f in lists}, in_vocab={f for f in like if f in vocab}, n_vocab=len(vocab),
             n_lists=len(lists), namc=namc)
    r.update(like=like, occ=occ, words=words, surv=surv, befc=befc, surv_cap=surv_cap, top=top,
             plays_left={f: len(v) for f, v in plays_left.items()}, shown={f: shown[f] for f in surv if surv[f] >= 20},
             stats={f: tuple(st[f]) for f in like})

    # ---- additions a and b: the same forms in the original-spelling table
    orig_tab = pd.read_csv(C.config.DATA_DIR / "character_table_original.csv", usecols=["TCP", "normalized_name", "speech_text"],
                           dtype=str, keep_default_na=False)
    orig_tab = orig_tab[orig_tab.normalized_name != "__crowd__"].reset_index(drop=True)
    assert len(orig_tab) == n and (orig_tab.TCP.values == tcp).all()
    original = orig_tab.speech_text.tolist()
    c_orig, c_mod, c_emb = collections.Counter(), collections.Counter(), collections.Counter()
    for tx in original:
        c_orig.update(fold(form_of(w)) for w in TOKEN.findall(tx))
    for tx in before:
        c_mod.update(form_of(w) for w in TOKEN.findall(tx))
    for tx in masked:
        c_emb.update(form_of(w) for w in TOKEN.findall(tx))
    edge = ".,;:!?()[]\"'’‘“”-—"
    paired = {f: collections.Counter() for f in PUT_IN}
    n_paired = w_paired = 0
    for a, b in zip(original, before):
        A, B = a.split(), b.split()
        if len(A) != len(B):
            continue
        n_paired += 1
        w_paired += len(A)
        for x, y in zip(A, B):
            y = y.strip(edge)
            if y[:1].isupper() and form_of(y) in paired:
                paired[form_of(y)][fold(form_of(x.strip(edge)))] += 1
    grab = lambda tx, pat: (re.search(pat, tx) or [None])[0]
    ih = idx["A11954.32::HAMLET"]
    oh = orig_tab[(orig_tab.TCP == "A11954.32") & (orig_tab.normalized_name == "HAMLET")].speech_text
    assert len(oh) == 1
    line = r"S\w+ [^.]{0,30}? to the Word, the Word to [^,]{0,20}(?=,)"
    r["hamlet_line"] = dict(original=grab(oh.iloc[0], line), modern=grab(before[ih], line), embedded=grab(masked[ih], line))
    r.update(c_mod={f: c_mod[f] for f in like | set(PUT_IN)}, c_emb={f: c_emb[f] for f in like | set(PUT_IN)},
             c_orig={f: c_orig[fold(f)] for f in like | set(PUT_IN) | set(PUT_IN.values())},
             paired=paired, n_paired=n_paired, w_paired=w_paired, plays_put_in={f: len({tcp[i] for i in range(n) if left[i].get(f)}) for f in PUT_IN})

    # ---- the six example parts
    ex = {}
    for cid in EXAMPLES:
        i = int(np.where(t.character_id.values == cid)[0][0])
        own_left = collections.Counter(mt.group(1) for mt in pat[tcp[i]].finditer(same_length_lower(masked[i])))
        ex[cid] = dict(words=int(words[i, 1]), places=int(places[i]), own_before=int(a1[i, 0]), own_left=own_left,
                       other_before=int(occ[i, 0]), other_left=left[i], put_back=put_back[cid],
                       stage02={k: int(stored[f"n_masked_{k}"][i]) for k in ("person", "place", "nation", "deity", "total")})
    r["examples"] = ex

    # ---- test 2: the play signal
    T = t[m].reset_index(drop=True)
    pid, play_ids = pd.factorize(T.TCP.values)
    nP = len(play_ids)
    Ew = np.load(C.config.DATA_DIR / "embeddings_wholedoc.npy").astype(np.float32)
    assert Ew.shape == sp["raw"].shape
    texts_m = [masked[i] for i in np.where(m)[0]]
    # NumPy's frequency sort chooses different members of a tie on different CPUs.
    # Use the forms selected at the cutoff by the Linux run that reproduces the published
    # baseline. Every form above the cutoff is still selected by counting the input texts.
    counter = CountVectorizer(token_pattern=LETTERS, lowercase=True)
    counts = np.asarray(counter.fit_transform(texts_m).sum(axis=0)).ravel()
    terms = counter.get_feature_names_out()
    with open(C.ROOT / "code/case_studies/rq32_tfidf_ties.json", encoding="utf-8") as f:
        frozen_ties = json.load(f)

    def word_baseline(max_features=None, **kwargs):
        vocabulary = None
        if max_features is not None:
            cutoff = int(np.partition(counts, -max_features)[-max_features])
            ties = frozen_ties[str(max_features)]
            keep = set(ties["selected_forms"])
            assert cutoff == ties["occurrences"] and keep <= set(terms[counts == cutoff]), "baseline cutoff changed"
            vocabulary = sorted(set(terms[counts > cutoff]) | keep)
            assert len(vocabulary) == max_features, "baseline vocabulary size changed"
        vectorizer = TfidfVectorizer(token_pattern=LETTERS, lowercase=True, vocabulary=vocabulary, **kwargs)
        return vectorizer.fit_transform(texts_m).astype(np.float32)

    Wd = word_baseline(max_features=N_FEATURES).toarray()
    X = {"chunked": sp["raw"][m], "whole": C.c4.l2(Ew)[m], "adjusted": sp["adj"][m], "words": Wd}
    own_part, sig = {}, {}
    for k, x in X.items():
        own_part[k], sig[k] = play_signal(np.ascontiguousarray(x, dtype=np.float32), pid, nP)
    first = T.groupby(pid).first()
    n_parts = np.bincount(pid, minlength=nP)
    big = n_parts >= MIN_PARTS
    sh_play = np.array([SHAKESPEARE in C.author_names(a) for a in first.author])
    dec = np.array(["none" if pd.isna(y) else str(int(y // 10 * 10)) for y in first.yg])
    r.update(T=T, pid=pid, play_ids=play_ids, first=first, n_parts=n_parts, big=big, sh_play=sh_play, dec=dec,
             sig=sig, own_part=own_part, vocabulary=Wd.shape[1],
             t2={k: label_test((sig[k] - sig["words"])[big], sh_play[big], dec[big], seed=322) for k in ("chunked", "whole", "adjusted")},
             t2_plain={k: label_test(sig[k][big], sh_play[big], dec[big], seed=323) for k in ("chunked", "whole", "adjusted", "words")})

    # addition i: the same test with the baseline built in other ways, and with the label shuffled
    # among plays of the same decade and of about the same number of parts
    other_base = {}
    for label, kw in BASELINES.items():
        Wk = word_baseline(**kw)
        Sk = (Wk @ Wk.T).toarray()
        np.fill_diagonal(Sk, -9.0)
        own_k = (pid[Sk.argmax(1)] == pid).astype(float)
        sg = np.bincount(pid, weights=own_k, minlength=nP) / n_parts
        other_base[label] = dict(features=int(Wk.shape[1]), signal=float(own_k.mean()), sh=float(sg[big & sh_play].mean()),
                                 other=float(sg[big & ~sh_play].mean()),
                                 **{k: label_test((sig[k] - sg)[big], sh_play[big], dec[big], seed=322) for k in ("chunked", "whole")})
        del Sk, Wk
    band = np.digitize(n_parts, SIZE_CUTS)
    strata = np.array([f"{d}-{b}" for d, b in zip(dec, band)])
    r.update(other_base=other_base, band=band,
             t2_size_strata={k: label_test((sig[k] - sig["words"])[big], sh_play[big], strata[big], seed=330) for k in ("chunked", "whole")})

    # additions f and g: an author with many plays. The nearest part of a part may be in another
    # play by the same author; the signal again when such parts cannot be chosen.
    au = [frozenset(C.author_names(a)) for a in T.author]
    au_names = sorted(set().union(*au))
    col = {a: j for j, a in enumerate(au_names)}
    A = np.zeros((len(T), len(au_names)), np.float32)
    for i, s_ in enumerate(au):
        for a in s_:
            A[i, col[a]] = 1
    same_play = pid[:, None] == pid[None, :]
    block = ((A @ A.T) > 0) & ~same_play
    sig_b, where = {}, {}
    sh_part = sh_row[m]
    named_author = np.array([len(s_) > 0 for s_ in au])
    for k, x in X.items():
        S = np.ascontiguousarray(x, dtype=np.float32)
        S = S @ S.T
        np.fill_diagonal(S, -9.0)
        nn_ = S.argmax(1)
        where[k] = {g: dict(own=float((pid[nn_] == pid)[sel].mean()), author=float(block[np.arange(len(T)), nn_][sel].mean()))
                    for g, sel in (("sh", sh_part), ("other", ~sh_part & named_author))}
        S[block] = -9.0
        own_b = (pid[S.argmax(1)] == pid).astype(float)
        sig_b[k] = np.bincount(pid, weights=own_b, minlength=nP) / n_parts
        del S
    plays_of = collections.Counter(a for s_ in (frozenset(C.author_names(a)) for a in first.author[big]) for a in s_)
    n_by_author = np.array([max([plays_of[a] for a in C.author_names(x)] or [1]) for x in first.author])
    by_author = {}
    for a, k in plays_of.items():
        if k >= MIN_AUTHOR_PLAYS:
            sel = big & np.array([a in C.author_names(x) for x in first.author])
            by_author[a] = dict(plays=int(sel.sum()), chunked=float(sig["chunked"][sel].mean()), whole=float(sig["whole"][sel].mean()),
                                words=float(sig["words"][sel].mean()),
                                chunked_b=float(sig_b["chunked"][sel].mean()), words_b=float(sig_b["words"][sel].mean()))
    r.update(sig_b=sig_b, where=where, by_author=by_author, n_by_author=n_by_author,
             t2_block={k: label_test((sig_b[k] - sig_b["words"])[big], sh_play[big], dec[big], seed=328) for k in ("chunked", "whole")},
             t2_size={k: rank_test(n_by_author[big].astype(float), (sig[k] - sig["words"])[big], seed=329) for k in ("chunked", "whole")},
             t2_size_b={k: rank_test(n_by_author[big].astype(float), (sig_b[k] - sig_b["words"])[big], seed=329) for k in ("chunked", "whole")})

    # the same signal when the vectors are kept as 16-bit numbers (the form of the control file)
    x16 = C.c4.l2(sp["raw"][m].astype(np.float16).astype(np.float32))
    nn, nn16 = nearest_other(np.ascontiguousarray(sp["raw"][m])), nearest_other(np.ascontiguousarray(x16))
    r["round16"] = dict(nearest_changed=int((nn != nn16).sum()), signal_changed=int(((pid[nn] == pid) != (pid[nn16] == pid)).sum()))

    # ---- test 3: does what is left of the names go with the excess
    mi = np.where(m)[0]
    per_play = lambda v: np.bincount(pid, weights=v[mi].astype(float), minlength=nP)
    wds = per_play(words[:, 1])
    not_names = [f for f in top if READING[f][0] != "name"]
    drop = np.array([sum(left[i][f] for f in not_names) for i in range(n)])
    rates = {"fixed": 1000 * per_play(a1[:, 4] + occ[:, 1]) / wds,
             "capitalised": 1000 * per_play(a1[:, 5] + occ[:, 2]) / wds,
             "names": 1000 * per_play(a1[:, 4] + occ[:, 1] - drop) / wds,
             "variants": 1000 * per_play(var_n) / wds}
    r.update(rates=rates, not_names=not_names,
             t3={(v, k): rank_test(rates[v][big], (sig[k] - sig["words"])[big], seed=326) for v in rates for k in ("chunked", "whole")})

    # ---- test 4, when the control vectors exist
    r["control"] = None
    cp = control_path()
    if cp.exists():
        rate_masks = 1000 * places / np.maximum(words[:, 1], 1)
        r["control"] = control(cp, t, sp, m, pid, nP, big, sh_play, dec, sh_row, rate_masks, r["texts_digest"])
    return r


# ----------------------------------------------------------------------
# the page
# ----------------------------------------------------------------------
KIND = {"name": "name", "title": "title", "word": "ordinary word", "sacred": "sacred name",
        "error": "error of the modern-spelling table", "broken": "piece of a word"}
SPACE = {"chunked": "Site's vectors, unadjusted", "whole": "Whole-part vectors, unadjusted",
         "adjusted": "Site's space (play-adjusted)", "words": "Word counts (the baseline)"}
REGISTER = ("Does the embedding model still \"recognize\" Hamlet despite masking? Needs a leakage audit (probe famous "
            "characters; masked-vs-unmasked controls). Note: masking round-2 for variant name forms still pending.")
CHANG = "We formulate our task as a cloze: given some context, predict a single token that fills in a mask."


def pct(v, d=0):
    return f"{100 * v:.{d}f}%"


def sg(v, d=3):
    return f"{v:+.{d}f}".replace("-", "&minus;")


def num(v, d=3):
    s_ = f"{v:.{d}f}"
    return (s_.lstrip("-") if float(s_) == 0 else s_).replace("-", "&minus;")


def pv(p):
    """A p from 2,000 shuffles: two decimals from 0.10 up, three below, four below 0.01."""
    if p >= 0.0995:
        return f"{p:.2f}"
    if p >= 0.01:
        return f"{p:.3f}"
    return f"{p:.4f}".rstrip("0")


def small(v, d=4, sign=False):
    """A small number; one that would print as zero gets more decimals (up to six)."""
    while d < 6 and v != 0 and abs(v) < 0.5 * 10 ** -d:
        d += 1
    return sg(v, d) if sign else num(v, d)


def rng(ci, d=3):
    return f"{num(ci[0], d)} to {num(ci[1], d)}"


def join(xs, last="and"):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]


def wilson(k, n_, z=1.96):
    """An interval for a share k of n_ read (Wilson's rule)."""
    p = k / n_
    mid = (p + z * z / (2 * n_)) / (1 + z * z / n_)
    half = z * ((p * (1 - p) / n_ + z * z / (4 * n_ * n_)) ** 0.5) / (1 + z * z / n_)
    return mid - half, mid + half


def site_text(path):
    """The text of a page of the site, without tags, and without the space that a tag leaves
    before a comma, a full stop or a bracket."""
    s = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", path.read_text(encoding="utf-8"))
    s = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())
    return re.sub(r"\s+([,.;:)])", r"\1", s).replace("( ", "(")


def short_title(x):
    return re.split(r" \(|, or |, ", str(x))[0]


def control_html(c, r):
    """Test 4, when the control vectors exist: (html of the section, rating, sentence for the rating)."""
    st, ck, m1 = c["settings"], c["check"], c["m1"]
    rows1 = [[f"{'Lowest' if q == 0 else 'Highest' if q == 4 else 'Second' if q == 1 else 'Middle' if q == 2 else 'Fourth'} fifth",
              f"{x['n_sh']:,}", num(x["sh"], 4), f"{x['n_other']:,}", num(x["other"], 4), small(x["sh"] - x["other"], sign=True)]
             for q, x in enumerate(m1["fifths"])]
    rows2 = []
    for space, lab in (("unadjusted", "Site's vectors, unadjusted"), ("adjusted", "Site's space (play-adjusted)")):
        x = c["m2"][space]
        rows2.append([lab, pct(x["masked"], 1), pct(x["named"], 1), sg(x["named"] - x["masked"]), sg(x["test"]["mean_lab"]),
                      sg(x["test"]["mean_other"]), sg(x["test"]["obs"]), pv(x["test"]["p"]), rng(x["test"]["ci"])])
    u = c["m2"]["unadjusted"]
    adj = c["m2"]["adjusted"]
    passed = c["passed"]
    contrasts = [x["test"] for x in (u, adj)]
    control_figure = C.interval_svg(
        ["Unadjusted", "Play-adjusted"], [100 * x["obs"] for x in contrasts],
        [100 * x["ci"][0] for x in contrasts], [100 * x["ci"][1] for x in contrasts],
        xlab="Difference in the mean rise, percentage points", ref=0, fmt="{:.1f}", left=130,
    )
    made = ("<p><b>These vectors are made up.</b> They were written to try the code of test 4. Nothing in this "
            "section is a result, and this page is not part of the site.</p>") if c["made_up"] else ""
    body = f"""{made}
<p>The control used <code>{esc(str(st.get('model', 'model not recorded')))}</code> and finished on {esc(str(st.get('made', 'a date not recorded')))} ({esc(str(st.get('device', '')))},
{esc(str(st.get('dtype', '')))}; {int(st.get('chunks_masked', 0)):,} windows for the masked text in
{int(st.get('seconds_masked', 0)):,} seconds and {int(st.get('chunks_named', 0)):,} for the text with names in
{int(st.get('seconds_named', 0)):,} seconds). The vectors were made from the texts counted on this page (checksum
{esc(str(st.get('texts_digest', '')))}).</p>
<p><b>The check.</b> The new vector of the masked text has a cosine of at least 0.99 with the stored vector for
{pct(ck['share'], 1)} of the {len(r['t']):,} parts (mean {ck['mean']:.4f}, lowest {ck['low']:.8f}). The rule asks for at
least 95%. The check {'passes' if passed else 'fails, and the control is void as it stands'}.</p>
<p><b>Measure 1. How far a part moves when its names are put back.</b> Mean cosine between the two versions of a
part: {m1['sh']:.4f} for Shakespeare's clustered parts and {m1['other']:.4f} for the other clustered parts.
Shakespeare's parts have {m1['rate_sh']:.1f} masked places per 1,000 words and the others {m1['rate_other']:.1f}, and a
part with more masked places moves more, so the two groups are compared within fifths of that rate.</p>
{table(["Masked places per 1,000 words", "Shakespeare's parts", "Mean cosine", "Other parts", "Mean cosine", "Difference"], rows1, num=(1, 2, 3, 4, 5))}
<p class="muted">The difference within fifths, weighted by the number of Shakespeare's parts in each:
{small(m1['diff'], sign=True)} (interval {small(m1['ci'][0])} to {small(m1['ci'][1])}, from {m1['n_boot']:,} resamples of plays). Below zero means that
Shakespeare's parts move more than other parts with as many masked places.</p>
<p><b>Measure 2. The play signal with the names masked and with the names left in.</b></p>
{table(["Space", "Nearest part is of the same play: names masked", "Names left in", "Rise", "Mean rise, Shakespeare's 38 plays", "Other plays", "Difference", "p", "Interval"], rows2, num=tuple(range(1, 9)))}
<p class="muted">The changes in this table are fractions of parts (0.01 is one percentage point). A rise quantifies
the contribution of restored names to finding another part of the same play. Names can mark a play in
its text even in the absence of prior exposure to that play. p from {N_SHUF:,} shuffles of the Shakespeare label among plays of
the same decade; interval from {N_BOOT:,} resamples of plays. With the stored vectors the first figure is
{pct(c['stored_signal'], 1)}.</p>
<p>With the names left in, the play signal in the site's unadjusted vectors {'rises' if u['named'] > u['masked'] else 'does not rise'}
from {pct(u['masked'], 1)} to {pct(u['named'], 1)}. The rise is {sg(u['test']['mean_lab'])} for Shakespeare's plays and
{sg(u['test']['mean_other'])} for the others (difference {sg(u['test']['obs'])}, p = {pv(u['test']['p'])}). This
measures what the masking takes away. It does not measure recognition that does not depend on names.</p>"""
    if passed:
        body += f"""<div class="fig">{control_figure}</div>
<p>Points show the additional change for Shakespeare’s plays. Lines give 95% intervals from
resampling plays separately within each author group. The shuffle addresses a different question:
it holds the decade composition of each group fixed. In the unadjusted space, its null mean is
{100*u['test']['null_mean']:+.1f} percentage points. Compare the observed difference of
{100*u['test']['obs']:+.1f} to that distribution (p = {pv(u['test']['p'])}).
The site’s play-adjusted vectors give a difference of {100*adj['test']['obs']:+.1f} points
(p = {pv(adj['test']['p'])}).</p>"""
    line = (f"With the names restored, the nearest part belongs to the same play for "
            f"{pct(u['named'], 1)} of clustered parts, up from {pct(u['masked'], 1)} with names masked. The mean change per play is {100*u['test']['mean_lab']:+.1f} percentage points for "
            f"Shakespeare against {100*u['test']['mean_other']:+.1f} for other plays (two-sided, decade-stratified p = {pv(u['test']['p'])}).")
    if passed:
        return body, "promising", ("By the rule fixed before the control was run: the check of the control passes, so the effect "
                                   "of the names is measured. Recognition that does not depend on names stays untested, and "
                                   "&ldquo;strong&rdquo; is not open to this study as designed."), line
    check_only = body.split("<p><b>Measure 1.", 1)[0]
    return (check_only, "not yet testable", "The control was run and its check fails, so by the rule fixed in advance the control is void.",
            "The masked GPU vectors failed the preassigned replication check. Test 4 cannot support an effect estimate.")


def main():
    import hashlib
    from pathlib import Path
    import rq06_landmark_origins as rq6
    r = compute()
    c = r["control"]
    trial = bool(c and c["made_up"])
    OUT = C.OUT_DIR
    if trial:                                # made-up vectors: the page and the files are written outside the site
        OUT = Path(os.environ.get("RQ32_TRIAL_OUT", "/tmp/rq32_trial/case-studies"))
        OUT.mkdir(parents=True, exist_ok=True)
    SITE = C.ROOT / "docs"
    t, names, sh = r["t"], r["names"], r["sh_row"]
    n = len(t)
    assert n == 9638 and t.TCP.nunique() == 557 and int(t.clustered.sum()) == 6466
    assert EXAMPLES == rq6.LANDMARKS + ["A13843::VINDICE", "A11966::FALSTAFF"]

    def published(name, *phrases):
        """Each phrase taken from a page already published must still stand on it."""
        txt = site_text(C.OUT_DIR / f"{name}.html")
        for ph in phrases:
            assert ph in txt, f"{name} no longer says: {ph}"

    published("rq31-representing-character", "Whole-part vectors", "the control run of July 2026")
    published("rq30-typology-weak-structure", "Malevole", "Selimus", "Vindice")
    published("rq31-representing-character", "Malevole", "Selimus", "Vindice", "each part minus the mean of the other parts of its play")
    doubt = {p for p, a in zip(t.TCP, t.author) if isinstance(a, str) and "Shakespeare" in a and SHAKESPEARE not in C.author_names(a)}
    assert len(doubt) == 2                   # two texts credited to him with a mark of doubt

    # ---------------- what the site says
    methods = site_text(SITE / "methods.html")
    M1 = "Character and place names in the speeches are masked (someone, that place, …) and spelling is modernized, so clusters reflect register rather than named content."
    M2 = "Name-like tokens that survive (e.g. mephastophilis) are residue of incomplete masking, not register — a second masking pass is a recorded open item."
    assert M1 in methods and M2 in methods
    like, rare, own = r["like"], r["rare"], r["own"]
    var_forms = {f for (_, f) in r["var_pairs"]}
    vocab_words, vocab_like, vocab_var = [], [], []
    for k in range(25):
        tx = site_text(SITE / f"cluster_{k:02d}.html")
        mt = re.search(r"Distinguishing vocabulary: (.*?) Tokens that look like proper names in this list \(e\.g\. massinissa, faukenbridge\) "
                       r"are residue of incomplete name-masking, not register", tx)
        assert mt, f"cluster {k}: the list of distinguishing vocabulary was not found"
        ws = [w.strip() for w in mt.group(1).split(",")]
        assert len(ws) == 10
        vocab_words += ws
        vocab_like += [w for w in ws if form_of(w) in like]
        vocab_var += [w for w in ws if form_of(w) in like and form_of(w) in var_forms]
    assert len(vocab_words) == 250 and len(vocab_like) == 77
    assert all(w in vocab_like for w in ("massinissa", "mephastophilis", "faukenbridge", "griselda", "harry", "henry", "george", "tom"))
    n_vocab_var = len(vocab_var)
    assert all(w in vocab_var for w in ("massinissa", "hercles")) and 10 <= n_vocab_var <= 40
    ham_page = site_text(SITE / "characters" / f"{C.s7.slugify('A11954.32::HAMLET')}.html")
    assert ham_page.count("Horatio") >= 10 and "someone" not in ham_page
    assert (C.config.DATA_DIR / "character_documents.csv.gz").exists()

    # ---------------- stage 02 and the two texts
    s2 = r["stage02"]
    assert s2 == dict(person=96342, place=18901, nation=9645, deity=11611, total=136499)
    kinds, places, odd = r["kinds"], r["places"], r["odd"]
    assert kinds == dict(mask=131682, capital=8, other=1) and int(places.sum()) == 131682
    n_diff = sum(kinds.values())
    with_mask = int((places > 0).sum())
    assert with_mask == 8601 and r["n_same"] == 1037 and with_mask + r["n_same"] == n and n_diff == 131691
    assert r["texts_digest"] == "8e548f9aa6e77a52"
    caps = [o for o in odd if o[1] == "capital"]
    assert collections.Counter(o[3] for o in caps) == {"The gods": 7, "That place": 1} and all(o[2] == o[3].lower() for o in caps)
    assert [o[:2] for o in odd if o[1] == "other"] == [("A04633.3::CUSTOMERS", "other")]
    o_named, o_masked = r["odd_texts"]["A04633.3::CUSTOMERS"]
    assert o_named.endswith("And I. Ha'you any Forest-newes? And I. And I. And I. And I.")
    assert o_masked.endswith("And someone any Forest-newes? And someone And I. And I.")
    mw = r["masked_words"]
    mw_top = mw.most_common(12)
    assert [w for w, _ in mw_top[:7]] == ["France", "Caesar", "England", "Jove", "French", "English", "Actium"] and mw["Actium"] == 791
    hl = r["hamlet_line"]
    assert hl == dict(original="Sute the Action to the Word, the Word to the Action", modern="Suit the Actium to the Word, the Word to the Actium",
                      embedded="Suit the that place to the Word, the Word to the that place")

    # ---------------- test 1a
    a1 = r["a1"]
    A = a1.sum(0)
    assert list(A) == [89594, 81504, 89044, 80955, 8296, 206, 90014, 81802, 8694, 471]
    assert (r["n_name_words"], r["n_long_s"], r["n_name_words_s"]) == (22835, 817, 22483) and r["long_s_in_text"] == (0, 0)
    rem_all, rem_cap = 1 - A[4] / A[0], 1 - A[5] / A[1]
    assert abs(rem_all - 0.9074) < 0.0005 and abs(rem_cap - 0.99747) < 0.00005
    own_low, own_cap = r["own_low"], r["own_cap"]
    assert sum(own_low.values()) == A[4] - A[5] == 8090 and len(own_low) == 973 and sum(own_cap.values()) == A[5]
    assert [w for w, _ in own_low.most_common(6)] == ["good", "thi", "soul", "great", "him", "keep"]
    assert own_cap["caesar"] == 36 and sum(v for k, v in own_cap.items() if k.endswith("s")) == 82 and own_cap["sforza"] == 4
    caesars = [x for x in r["own_cap_shown"] if "CAESARS" in x[1]]
    assert len(caesars) == 36 and {x[0].split("::")[0] for x in caesars} == {"A04632.4", "A04632.5"}
    caesar_titles = [str(t[t.TCP == p].title.iloc[0]) for p in ("A04632.4", "A04632.5")]
    assert {own_cap[w] for w in ("shepherds", "knights", "priests", "queens", "judges")} == {12, 11, 6, 5}
    rows_1a = [
        [f"Name words exactly as stage 02 collects them ({r['n_name_words']:,})", f"{A[0]:,}", f"{A[1]:,}", f"{A[2]:,}", f"{A[4]:,}", f"{A[5]:,}",
         pct(rem_all, 1), pct(rem_cap, 2)],
        [f"Long s read as s; role words dropped ({r['n_name_words_s']:,}); not fixed in advance", f"{A[6]:,}", f"{A[7]:,}", "", f"{A[8]:,}", f"{A[9]:,}",
         pct(1 - A[8] / A[6], 1), pct(1 - A[9] / A[7], 2)]]

    # ---------------- test 1b
    occ, words, surv, befc, namc, surv_cap = r["occ"], r["words"], r["surv"], r["befc"], r["namc"], r["surv_cap"]
    O, W = occ.sum(0), words.sum(0)
    assert len(like) == 4293 and list(O) == [85526, 45204, 43724, 81939] and list(W) == [8496827, 8510788, 8490647]
    per = lambda a, b: 1000 * a / b
    rate_before, rate_named, rate_left = per(O[0], W[0]), per(O[3], W[2]), per(O[1], W[1])
    assert abs(rate_before - 10.07) < 0.005 and abs(rate_named - 9.65) < 0.005 and abs(rate_left - 5.31) < 0.005
    assert (befc["exit"], namc["exit"], surv["exit"], befc["exeunt"], namc["exeunt"], surv["exeunt"]) == (2170, 98, 98, 1082, 80, 80)
    top = r["top"]
    assert top == list(READING) and len(top) == TOP and all(r["reading_ok"].values()) and len(r["reading_ok"]) == TOP
    assert (surv["s"], surv["lordship"], surv["wertenberg"], surv["john"]) == (2284, 1180, 735, 730)
    top_n = sum(surv[f] for f in top)
    by_kind = collections.Counter()
    for f in top:
        by_kind[READING[f][0]] += surv[f]
    assert top_n == 11660 and dict(by_kind) == dict(broken=2536, title=2084, error=1519, name=2529, word=2815, sacred=177)
    top_names = [f for f in top if READING[f][0] == "name"]
    assert top_names == ["john", "jack", "thomas", "harry", "tom", "henry", "anthony", "richard", "philip", "adam"]
    plays_left = r["plays_left"]
    show = lambda f: esc(f.capitalize())
    rows_top = []
    for f in top:
        kind, note, cid, ph = READING[f]
        rows_top.append([f"<b>{show(f)}</b>", f"{esc(KIND[kind].capitalize())}: {esc(note)}", f"{surv[f]:,}", f"{namc[f]:,}", f"{plays_left[f]:,}",
                         f"{C.who(t, cid, year=False)}: &ldquo;{esc(ph)}&rdquo;"])

    # addition e: the sample that was read
    sample = r["sample"]
    sid = hashlib.sha256("|".join(f"{cid}:{f}" for cid, f, *_ in sample).encode()).hexdigest()[:16]
    assert sid == SAMPLE_ID, f"the sample drawn is not the sample that was read ({sid})"
    assert len(SAMPLE_READ) == N_READ == len(sample) == 200
    read = collections.Counter(SAMPLE_READ)
    assert dict(read) == dict(N=104, W=57, T=18, E=9, B=9, D=2, S=1)
    lo_n, hi_n = wilson(read["N"], N_READ)
    assert 0.45 < lo_n < 0.46 and 0.58 < hi_n < 0.59
    est_names = [round(x * O[1], -2) for x in (read["N"] / N_READ, lo_n, hi_n)]
    rows_read = [[esc(SAMPLE_KIND[k].capitalize()), f"{v}", pct(v / N_READ, 1)] for k, v in read.most_common()]
    sample_names = [w for (cid, f, b, w, a), k in zip(sample, SAMPLE_READ) if k == "N"]

    # addition m: why the names are left
    in_lists, in_vocab = r["in_lists"], r["in_vocab"]
    assert (r["n_vocab"], r["n_lists"], len(in_lists), len(in_vocab)) == (29993, 652, 483, 4192) and in_lists <= in_vocab

    def group(sel):
        fs = [f for f in like if sel(f)]
        return len(fs), sum(namc[f] for f in fs), sum(surv[f] for f in fs)
    g_list, g_vocab, g_none = group(lambda f: f in in_lists), group(lambda f: f not in in_lists and f in in_vocab), group(lambda f: f not in in_vocab)
    assert g_list == (483, 33158, 305) and g_vocab == (3709, 47484, 43864) and g_none == (101, 1297, 1035)
    assert all(f in in_vocab and f not in in_lists for f in top_names)
    assert all(re.search(r"[^a-z]", f) for f in like - in_vocab)             # a form outside the word list has a letter outside a-z
    rows_why = [[lab, f"{g[0]:,}", f"{g[1]:,}", f"{g[2]:,}", pct(1 - g[2] / g[1], 1)] for lab, g in (
        ("In one of stage 02's lists of gods, classical persons, places and peoples", g_list),
        ("In no list, but found five times or more in the corpus, so that the step that looks for further names leaves the word alone when it stands by itself", g_vocab),
        ("Neither (forms with a hyphen, an apostrophe or an unusual letter)", g_none))]

    # addition j: speaker names left in another spelling
    var_n, var_pairs = r["var_n"], r["var_pairs"]
    assert int(var_n.sum()) == 8992 and int((var_n > 0).sum()) == 2816 and r["var_plays"] == 434
    assert r["var_src"] == {"like": 7455, "rare": 1537, "same letters": 1005}
    vp = var_pairs.most_common(12)
    assert vp[0] == (("iohn", "john"), 132) and vp[1] == (("antony", "anthony"), 116) and vp[3] == (("antonio", "anthonio"), 100)
    assert vp[4] == (("seianvs", "seianus"), 93) and vp[11] == (("phyllis", "phillis"), 64) and sum(var_pairs.values()) == 8992
    assert var_pairs[("ie" + LONG_S * 2 + "ica", "iessica")] == 58 and var_pairs[("desdemona", "desdemon")] == 65
    var_sh, var_ot = per(var_n[sh].sum(), words[sh, 1].sum()), per(var_n[~sh].sum(), words[~sh, 1].sum())
    assert abs(var_sh - 1.23) < 0.005 and abs(var_ot - 1.03) < 0.005

    # addition k: rarer forms
    assert r["rare_forms"] == 25016 and r["rare_n"] == [32508, 18816, 2975, 1837]

    # addition b: words that the modern-spelling table puts in the place of another
    paired, c_mod, c_emb, ppi = r["paired"], r["c_mod"], r["c_emb"], r["plays_put_in"]
    assert (r["n_paired"], r["w_paired"]) == (4244, 1791172)
    rows_put = []
    for f, was in PUT_IN.items():
        tot_ = sum(paired[f].values())
        hit = paired[f][fold(was)]
        rows_put.append([f"<b>{show(f)}</b>", esc(was if f not in ("flaviam", "victoriam", "kenned") else was.capitalize()), f"{c_mod[f]:,}", f"{c_emb[f]:,}", f"{ppi[f]:,}",
                         f"{tot_:,}", f"{hit:,}"])
    assert (c_mod["wertenberg"], c_emb["wertenberg"], ppi["wertenberg"], sum(paired["wertenberg"].values()), paired["wertenberg"]["wert"]) == (741, 735, 297, 137, 134)
    assert (c_mod["actium"], c_emb["actium"], sum(paired["actium"].values()), paired["actium"]["action"]) == (797, 0, 190, 186)
    assert (c_mod["beatrice"], c_emb["beatrice"], sum(paired["beatrice"].values()), paired["beatrice"]["beat"], paired["beatrice"]["beatrice"]) == (511, 401, 101, 87, 13)
    assert paired["kenned"]["kent"] == 33 and paired["due"]["dew"] == 56 and sum(paired["due"].values()) == 56
    put_left = sum(c_emb[f] for f in ("wertenberg", "beatrice", "kenned", "due"))

    # ---------------- test 1c
    n_sh, n_ot = int(sh.sum()), int((~sh).sum())
    assert (n_sh, t[sh].TCP.nunique(), n_ot, t[~sh].TCP.nunique()) == (1120, 45, 8518, 512)
    S, Ot = a1[sh].sum(0), a1[~sh].sum(0)
    assert (S[0], S[1], S[4], S[5], Ot[0], Ot[1], Ot[4], Ot[5]) == (12190, 11640, 564, 14, 77404, 69864, 7732, 192)
    r1c = {}
    for lab, k in (("sh", sh), ("ot", ~sh)):
        r1c[lab] = dict(before=per(occ[k, 0].sum(), words[k, 0].sum()), named=per(occ[k, 3].sum(), words[k, 2].sum()),
                        left=per(occ[k, 1].sum(), words[k, 1].sum()))
    assert abs(r1c["sh"]["before"] - 10.67) < 0.005 and abs(r1c["sh"]["left"] - 5.72) < 0.005
    assert abs(r1c["ot"]["before"] - 9.99) < 0.005 and abs(r1c["ot"]["left"] - 5.26) < 0.005
    rows_1c = [
        [f"Shakespeare's parts ({n_sh:,} in 45 texts)", f"{S[0]:,}", f"{S[4]:,}", pct(1 - S[4] / S[0], 1), f"{S[1]:,}", f"{S[5]:,}", pct(1 - S[5] / S[1], 2),
         f"{r1c['sh']['named']:.2f}", f"{r1c['sh']['left']:.2f}", f"{var_sh:.2f}"],
        [f"All other parts ({n_ot:,} in 512 texts)", f"{Ot[0]:,}", f"{Ot[4]:,}", pct(1 - Ot[4] / Ot[0], 1), f"{Ot[1]:,}", f"{Ot[5]:,}", pct(1 - Ot[5] / Ot[1], 2),
         f"{r1c['ot']['named']:.2f}", f"{r1c['ot']['left']:.2f}", f"{var_ot:.2f}"]]

    # ---------------- test 2
    T, pid, big, shp, dec, sig, sig_b = r["T"], r["pid"], r["big"], r["sh_play"], r["dec"], r["sig"], r["sig_b"]
    first, n_parts = r["first"], r["n_parts"]
    nP = len(r["play_ids"])
    n_big, n_shp = int(big.sum()), int(shp.sum())
    assert len(T) == 6466 and nP == 494 and n_big == 424 and n_shp == int((shp & big).sum()) == 38
    assert sorted(set(dec[shp])) == ["1590", "1600", "1610"] and r["vocabulary"] == N_FEATURES
    op = {k: float(v.mean()) for k, v in r["own_part"].items()}
    assert all(abs(op[k] - v) < 0.0005 for k, v in dict(chunked=0.3955, whole=0.3500, adjusted=0.1513, words=0.2912).items())
    grp = {k: (float(sig[k][big & shp].mean()), float(sig[k][big & ~shp].mean())) for k in sig}
    t2, t2p = r["t2"], r["t2_plain"]
    tc, tw, ta = t2["chunked"], t2["whole"], t2["adjusted"]
    assert tc["n_lab"] == 38 and tc["n_other"] == 386
    assert abs(tc["obs"] - 0.1019) < 0.0005 and tc["p"] < 0.01 and tc["ci"][0] > 0.04
    assert abs(tc["mean_lab"] - 0.194) < 0.0005 and abs(tc["mean_other"] - 0.092) < 0.0005
    assert abs(tw["obs"] - 0.0501) < 0.0005 and 0.15 < tw["p"] < 0.26 and tw["ci"][0] < 0 < tw["ci"][1]
    assert ta["mean_lab"] < 0 and ta["mean_other"] < 0 and ta["p"] > 0.05
    assert 0.4 < tw["obs"] / tc["obs"] < 0.6
    excess_shown = tc["p"] < 0.05                # the rating rule: say plainly if test 2 shows an excess for Shakespeare
    assert excess_shown and not tw["p"] < 0.05

    def row2(k, label=None, test=True):
        cells = [label or SPACE[k], pct(op[k], 1), num(grp[k][0]), num(grp[k][1])]
        if test:
            x = t2[k]
            return cells + [sg(x["mean_lab"]), sg(x["mean_other"]), sg(x["obs"]), pv(x["p"]), rng(x["ci"])]
        return cells + [""] * 5
    rows_t2 = [row2("chunked"), row2("whole"), row2("words", test=False),
               row2("adjusted", "Site's space (play-adjusted); reported beside the two, not one of the two spaces of the test")]
    fig_sig = C.bars_svg([f"{SPACE[k]}: {g}" for k in ("chunked", "whole", "words", "adjusted") for g in ("Shakespeare's 38 plays", "other 386 plays")],
                         [grp[k][j] for k in ("chunked", "whole", "words", "adjusted") for j in (0, 1)], fmt="{:.2f}", left=330, marks={0, 2, 4, 6})

    # addition i: no baseline; other baselines; the label shuffled inside decade and size band
    assert all(t2p[k]["p"] > 0.1 for k in t2p)
    assert abs(t2p["chunked"]["obs"] - 0.0355) < 0.0005 and abs(t2p["whole"]["obs"] + 0.0163) < 0.0005 and abs(t2p["words"]["obs"] + 0.0665) < 0.0005
    ob = r["other_base"]
    assert list(ob) == list(BASELINES) and [v["features"] for v in ob.values()] == [44533, 20000, 1000, 5000]
    rows_base = [[f"The baseline of the rule: the {N_FEATURES:,} most frequent word forms", f"{N_FEATURES:,}", pct(op["words"], 1), sg(tc["obs"]), pv(tc["p"]), sg(tw["obs"]), pv(tw["p"])]]
    for lab, v in ob.items():
        rows_base.append([esc(lab.capitalize()), f"{v['features']:,}", pct(v["signal"], 1), sg(v["chunked"]["obs"]), pv(v["chunked"]["p"]), sg(v["whole"]["obs"]), pv(v["whole"]["p"])])
    base_obs = [tc["obs"]] + [v["chunked"]["obs"] for v in ob.values()]
    assert 0.065 < min(base_obs) < 0.075 and 0.115 < max(base_obs) < 0.125
    # The label is shuffled among plays of the same decade. When the catalogue records of 23 texts were corrected
    # (PROVENANCE_LOG Entry 022) seven texts were given a decade and two another one, so the shuffles are other
    # shuffles. Two p that were just under 0.05 (0.047 and 0.048) are now just over it.
    at_line = {lab: v["chunked"]["p"] for lab, v in ob.items() if v["chunked"]["p"] >= 0.05}
    assert list(at_line) == ["every word form found in two parts or more", "the 20,000 most frequent word forms"]
    assert [pv(x) for x in at_line.values()] == ["0.055", "0.051"] and tc["p"] < 0.01
    assert all(v["chunked"]["p"] < 0.01 for lab, v in ob.items() if lab not in at_line)
    whole_clear = [lab for lab, v in ob.items() if v["whole"]["p"] < 0.05]
    assert whole_clear == ["the 5,000 most frequent, counts damped (1 + log of the count)"]
    damped = ob[whole_clear[0]]
    assert damped["signal"] > op["chunked"] > op["words"]
    ts = r["t2_size_strata"]
    assert ts["chunked"]["p"] < 0.02 and ts["whole"]["p"] > 0.1
    mean_parts = (float(n_parts[big & shp].mean()), float(n_parts[big & ~shp].mean()))
    assert abs(mean_parts[0] - 17.8) < 0.05 and abs(mean_parts[1] - 14.5) < 0.05

    # the texts that print the same speeches (the check made for RQ31): test 2 without those that are in the comparison
    rec = pd.read_csv(C.OUT_DIR / "record_check.csv")
    twin_rows = rec[rec.kind == "two texts with the same speeches"]
    twins = set(twin_rows.text) | {re.search(r"with (\S+) \(", f).group(1) for f in twin_rows.finding}
    ids_play = list(r["play_ids"])
    twins_in = sorted(p for p in twins if p in ids_play and big[ids_play.index(p)])
    assert twins_in == ["A04632.1", "A04647"] and all("Every Man in His Hum" in str(first.title.iloc[ids_play.index(p)]) for p in twins_in)
    keep = big & ~np.isin(np.array(ids_play), twins_in)
    t2_twins = label_test((sig["chunked"] - sig["words"])[keep], shp[keep], dec[keep], seed=331)
    assert abs(t2_twins["obs"] - tc["obs"]) < 0.001 and t2_twins["p"] < 0.02 and t2_twins["n_other"] == 384

    # addition f: where the nearest part is; the test with the author's other plays not eligible
    where, tb = r["where"], r["t2_block"]
    au = [frozenset(C.author_names(a)) for a in T.author]
    sh_part = sh[t.clustered.values]
    n_where = (int(sh_part.sum()), int((~sh_part & np.array([len(x) > 0 for x in au])).sum()))
    assert n_where[0] == 677
    rows_where = [[SPACE[k], pct(where[k]["sh"]["own"]), pct(where[k]["sh"]["author"]), pct(where[k]["other"]["own"]), pct(where[k]["other"]["author"])]
                  for k in ("chunked", "whole", "words", "adjusted")]
    assert where["words"]["sh"]["author"] > 0.35 > 0.25 > where["chunked"]["sh"]["author"] > 0.2 and where["words"]["other"]["author"] < 0.12
    assert abs(tb["chunked"]["obs"] - 0.1036) < 0.0005 and tb["chunked"]["p"] < 0.02 and tb["whole"]["p"] > 0.2

    # addition g: authors one by one
    ba = r["by_author"]
    exc = lambda a: ba[a]["chunked"] - ba[a]["words"]
    order = sorted(ba, key=lambda a: -exc(a))
    assert len(ba) == 11 and ba[SHAKESPEARE]["plays"] == 38 and all(v["plays"] >= MIN_AUTHOR_PLAYS for v in ba.values())
    assert max(v["plays"] for a, v in ba.items() if a != SHAKESPEARE) == 27
    alike = ["Lyly, John", "Dekker, Thomas", "Fletcher, John", "Jonson, Ben"]
    assert set(order[:5]) == set(alike) | {SHAKESPEARE} and min(exc(a) for a in alike) > 0.15
    ex = sig["chunked"] - sig["words"]
    ex_all = float(ex[big].mean())
    rows_au = [[esc(a), f"{ba[a]['plays']}", num(ba[a]["chunked"]), num(ba[a]["words"]), sg(exc(a)), num(ba[a]["chunked_b"]), num(ba[a]["words_b"]),
                sg(ba[a]["chunked_b"] - ba[a]["words_b"])] for a in order]
    fig_au = C.bars_svg([f"{a.split(',')[0]} ({ba[a]['plays']} plays)" for a in order], [exc(a) for a in order], fmt="{:+.2f}", ref=ex_all,
                        ref_label=f"all {n_big} plays {ex_all:+.2f}", marks={order.index(SHAKESPEARE)}, left=170)
    tz, tzb = r["t2_size"], r["t2_size_b"]
    assert 0.09 < tz["chunked"]["rho"] < 0.11 and tz["chunked"]["p"] < 0.06 and tzb["chunked"]["p"] > 0.2

    # addition h: Shakespeare's plays one by one
    idx_sh = np.where(shp)[0]
    order_sh = idx_sh[np.argsort(-ex[idx_sh], kind="stable")]
    titles = [short_title(first.title.iloc[i]) for i in order_sh]
    assert titles[:3] == ["Cymbeline", "Measure for Measure", "Henry the Eighth"] and titles[-3:] == ["King John", "Hamlet", "The Merchant of Venice"]
    ex_of = dict(zip(titles, [float(ex[i]) for i in order_sh]))
    assert ex_of["Hamlet"] < -0.1 and ex_of["The Merchant of Venice"] < -0.13 and ex_of["Cymbeline"] > 0.47 and len(ex_of) == 38
    fig_sh = C.bars_svg(titles, [ex_of[x] for x in titles], fmt="{:+.2f}", ref=tc["mean_other"], ref_label=f"other plays {tc['mean_other']:+.2f}",
                        marks={titles.index("Hamlet")}, left=190, bar_h=15)
    i_ham = int(order_sh[titles.index("Hamlet")])
    assert r["play_ids"][i_ham] == "A11954.32"
    ham_sig = (float(sig["chunked"][i_ham]), float(sig["words"][i_ham]))
    assert ham_sig[0] < grp["chunked"][0] and ham_sig[1] > grp["words"][0]
    folio = np.array([str(p).startswith("A11954.") for p in r["play_ids"]])
    ex_folio, ex_quarto = float(ex[shp & folio].mean()), float(ex[shp & ~folio].mean())
    assert int((shp & folio).sum()) == 24 and int((shp & ~folio).sum()) == 14 and abs(ex_folio - 0.203) < 0.001 and abs(ex_quarto - 0.178) < 0.001

    # 16-bit numbers
    assert r["round16"] == dict(nearest_changed=3, signal_changed=1)

    # ---------------- test 3
    t3, rates = r["t3"], r["rates"]
    assert len(r["not_names"]) == 20
    rate_all, rate_shp, rate_otp = float(rates["fixed"][big].mean()), float(rates["fixed"][big & shp].mean()), float(rates["fixed"][big & ~shp].mean())
    assert abs(rate_all - 6.11) < 0.01 and abs(rate_shp - 6.32) < 0.01 and abs(rate_otp - 6.09) < 0.01
    T3 = (("fixed", "The rule as fixed: all name words left (1a and 1b together)"),
          ("capitalised", "Capitalised occurrences only (not fixed in advance)"),
          ("names", "Without the 20 of the 30 most frequent forms that were read as not names (not fixed in advance)"),
          ("variants", "Speaker names left in another spelling only (not fixed in advance)"))
    rows_t3 = [[lab, num(t3[(v, "chunked")]["rho"]), pv(t3[(v, "chunked")]["p"]), num(t3[(v, "whole")]["rho"]), pv(t3[(v, "whole")]["p"])] for v, lab in T3]
    assert all(x["p"] > 0.1 and abs(x["rho"]) < 0.1 and x["n"] == n_big for x in t3.values())
    assert t3[("fixed", "chunked")]["rho"] < 0

    # ---------------- the six example parts (addition d)
    E = r["examples"]
    ex_rows = []
    for cid in EXAMPLES:
        e = E[cid]
        left_ = sorted(e["other_left"].items(), key=lambda kv: (-kv[1], kv[0]))
        ex_rows.append([C.who(t, cid), f"{e['words']:,}", f"{e['places']:,}", ", ".join(f"{esc(w)} {k}" for w, k in e["put_back"].most_common(6)),
                        f"{sum(e['other_left'].values())}", ", ".join(f"{esc(f.capitalize())} {k}" for f, k in left_[:7])])
    H, SY, SE, FA = E["A11954.32::HAMLET"], E["A68727::SHYLOCK"], E["A01839::SELIMUS"], E["A11966::FALSTAFF"]
    assert (H["words"], H["places"]) == (10777, 138) and H["put_back"].most_common(2) == [("Horatio", 18), ("Hamlet", 10)] and H["put_back"]["Actium"] == 6
    assert (H["other_left"]["nunnery"], H["other_left"]["pyrrhus"], H["other_left"]["gonzago"], H["other_left"]["wittenberg"]) == (5, 4, 3, 1)
    assert (SY["put_back"]["Tuball"], SY["put_back"]["Jew"], SY["other_left"]["christian"], SY["other_left"]["iessica"], SY["other_left"]["anthonio"]) == (8, 5, 11, 7, 6)
    assert SE["other_left"]["bajazet"] == 16 and (FA["other_left"]["jack"], FA["other_left"]["harry"], FA["other_left"]["bardoll"]) == (5, 4, 4)
    assert FA["put_back"]["Jack Falstalffe"] == 6
    told = {"A68727::SHYLOCK": ("iessica", "ryalto"), "A07074::MALEVOLE": ("altofront",), "A11954.32::HAMLET": ("gonzago", "guildensterne"),
            "A13843::VINDICE": ("gloriana",), "A11966::FALSTAFF": ("bardoll", "falstalffe")}
    assert all(E[cid]["other_left"][f] > 0 for cid, fs in told.items() for f in fs)
    assert var_pairs[("baiazet", "bajazet")] == 74 and var_pairs[("antonio", "anthonio")] == 100

    # ---------------- the texts with a wrong catalogue record (the check made for RQ31)
    wrong = set(rec[rec.kind.isin(["record of another work", "catalogue number of another entry", "role list does not fit the speakers"])].text)
    assert len(wrong) == 24 and not any(SHAKESPEARE in C.author_names(a) for a in t[t.TCP.isin(wrong)].author)
    n_done = len(wrong & set(rec[rec.status.str.startswith("corrected")].text))
    assert n_done == 16
    published("rq31-representing-character", "texts whose catalogue record is wrong in some part")

    # ---------------- test 4
    run4, verdict, verdict_text, control_line = "", "not yet testable", "", ""
    if c:
        run4, verdict, verdict_text, control_line = control_html(c, r)

    # ---------------- the files
    res = pd.DataFrame([dict(form=f, in_text_before_cleaning=befc[f], in_cleaned_text_with_names=namc[f], left_in_embedded_text=surv[f],
                             left_capitalised=surv_cap[f], texts_where_left=plays_left.get(f, 0), in_a_name_list_of_stage_02=int(f in in_lists),
                             in_corpus_word_list=int(f in in_vocab), other_spelling_of_a_speaker_name_in_some_text=int(f in var_forms),
                             reading=KIND[READING[f][0]] if f in READING else "", note=READING[f][1] if f in READING else "")
                        for f in sorted(like, key=lambda f: (-surv[f], f))])
    assert len(res) == 4293 and int(res.left_in_embedded_text.sum()) == O[1]
    res.to_csv(OUT / "rq32_name_residue.csv", index=False)
    ps = pd.DataFrame(dict(
        TCP=r["play_ids"], title=first.title.values, author=first.author.values, first_performance=first.yg.values, clustered_parts=n_parts,
        shakespeare=shp.astype(int), in_the_test=big.astype(int),
        signal_site_vectors_unadjusted=sig["chunked"], signal_whole_part_vectors=sig["whole"], signal_site_space=sig["adjusted"],
        signal_word_counts=sig["words"], excess_site_vectors=ex, excess_whole_part_vectors=sig["whole"] - sig["words"],
        signal_site_vectors_other_plays_of_author_not_eligible=sig_b["chunked"], signal_word_counts_other_plays_of_author_not_eligible=sig_b["words"],
        name_words_left_per_1000=rates["fixed"], capitalised_name_words_left_per_1000=rates["capitalised"],
        other_spellings_of_speaker_names_per_1000=rates["variants"]))
    if c and c["passed"]:
        for space, values in c["m2"].items():
            for column in ("masked_by_play", "named_by_play", "rise"):
                ps[f"control_{space}_{column}"] = values[column]
    for col in ps.columns[7:]:
        ps[col] = ps[col].astype(float).round(4)
    ps.to_csv(OUT / "rq32_play_signal.csv", index=False)
    pd.DataFrame([dict(character_id=cid, form=f, words_before=b, word=w, words_after=a, reading=SAMPLE_KIND[k])
                  for (cid, f, b, w, a), k in zip(sample, SAMPLE_READ)]).to_csv(OUT / "rq32_sample_read.csv", index=False)
    sums_m, sums_n = r["sums"]
    assert r["ids"] == list(t.character_id.values) and CE.digest(sums_m + sums_n) == r["texts_digest"]
    pd.DataFrame(dict(character_id=r["ids"], places=places, masked=sums_m, named=sums_n)).to_csv(OUT / "rq32_control_texts.csv", index=False)
    assert CE.read_checksums(OUT / "rq32_control_texts.csv") == (r["ids"], sums_m, sums_n)

    # ---------------- the page
    log = (C.ROOT / "PROVENANCE_LOG.md").read_text(encoding="utf-8")
    assert "15,734 chunks / 9,638 characters, 5 m 15 s" in log and "stage-02 masking round 2 (fuzzy cast-list matching)" in log
    nf = tag("new") + " <span class='muted'>not fixed in advance</span>"
    q = lambda s_: f"&ldquo;{esc(s_)}&rdquo;"
    pair = lambda w, f: f"{esc(w.capitalize())} &rarr; {esc(f.capitalize())}"
    var_total, var_parts, var_plays = int(var_n.sum()), int((var_n > 0).sum()), r["var_plays"]
    var_list = ", ".join(f"{pair(w, f)} {k}" for (w, f), k in vp)
    mw_list = ", ".join(f"{esc(w)} {k:,}" for w, k in mw_top)
    low_list = ", ".join(f"<i>{w}</i> ({own_low[w]})" for w in ("good", "soul", "great", "him", "keep"))
    name_list = ", ".join(show(f) for f in top_names)
    half = "about half" if 0.45 <= read["N"] / N_READ <= 0.55 else None
    assert half
    stage_dirs = befc["exit"] + befc["exeunt"]
    removed_1b = 1 - O[1] / O[3]
    assert abs(removed_1b - 0.448) < 0.001
    not_run = f"""<p><b>Not run.</b> The control embeds every one of the {n:,} parts twice, with the model and the settings of the
site's vectors: once from the embedded text as it is stored, and once from the same text with the names left in.
The second text is built with stage 02's own cleaning, so the two differ only at the {n_diff:,} places counted above.
<i>Check:</i> the new vectors of the masked text must match the stored vectors (cosine at least 0.99 for at least
95% of the parts); otherwise the control is void. <i>Measure 1:</i> how far a part moves when its names are put
back (the cosine between its two vectors), for Shakespeare's parts and for other parts with as many masked places.
<i>Measure 2:</i> the play signal of test 2 with the names masked and with the names left in. The rise from the
first to the second is the leakage through names; the question is whether it is larger for Shakespeare's 38
plays than for the others.</p>
<p><b>What the control can and cannot show.</b> It measures what the masking takes away. If the names carry
recognition, putting them back will draw the parts of a famous play together more than the parts of other plays.
It does not measure recognition that needs no name, such as a famous line known by its wording. On that, tests 2
and 3 are the only evidence here.</p>
<p><b>How to run it.</b> On the machine that made the site's embeddings, from the folder <code>code/</code>:
<code>python case_studies/rq32_control_embed.py</code> (with <code>CHAR_CLUSTERING_BASE</code> set to the project
folder if the data are kept elsewhere, as for stage 03). The run of
July 2026 embedded all parts once in 5 minutes 15 seconds (PROVENANCE_LOG, Entry 001), so two passes should take
about 11 minutes after the model is loaded. Before it loads the model, the script builds both texts again and
compares a checksum of every text with <a href="rq32_control_texts.csv">rq32_control_texts.csv</a>; if one differs
it stops. It writes <code>rq32_control_embeddings.npz</code> (about 55 MB) to the data folder and changes no other
file. With that file in the data folder, the script of this page runs test 4 and rebuilds the page. The vectors
are kept as 16-bit numbers; rounding the stored vectors in that way changes the nearest part of
{r['round16']['nearest_changed']} of the 6,466 parts.</p>"""
    if verdict_text == "":
        verdict_text = (f"By the rule fixed in advance, while the control of test 4 has not been run. What tests 1 to 3 "
                        f"found stands beside the rating: names are left in the embedded text, test 2 shows an excess for "
                        f"Shakespeare's plays in the site's unadjusted vectors (p = {pv(tc['p'])}) and none that is clear in the "
                        f"whole-part vectors, and test 3 finds no link between the names left and the excess. The control "
                        f"needs one run of about 11 minutes on the project's server. When it has been run and its check "
                        f"passes, the rating by the rule will be &ldquo;promising&rdquo;, whatever it finds, because recognition "
                        f"that does not depend on names stays untested.")
    trial_note = ("<p><b>Trial page.</b> The control vectors used on this page are made up, to try the code of test 4. "
                  "This page is not part of the site.</p>") if trial else ""
    if c:
        finding_control = control_line
        test4_scope = ("The control uses both versions of every part. Its replication check and the two "
                       "measures are reported in part 4.")
    else:
        finding_control = ("A GPU run on both the masked and named versions of the corpus is needed to "
                           "measure how much masking changes the nearest-neighbour result.")
        test4_scope = "The generator and the fixed plan for comparing the two versions are described in part 4."
    gpu_outcome = ("The control passed its replication check." if c and c["passed"] else
                   "An interpretable control requires the prespecified replication check to pass.")
    not_tested = ("The remaining question is whether the model can identify a play or a character "
                  "from masked speech, including recognition of a familiar passage by its wording.")
    remaining_scope = not_tested
    if not c or not c["passed"]:
        not_tested += " The effect of restoring names still lacks a validated control."

    # Corrected catalogue records (Entry 022). Figures "before" are those of the page published in version 1.7.0.
    assert (pv(tc["p"]), pv(tw["p"])) == ("0.0025", "0.17")
    records_note = C.records_note(
        "The masking and the count of names left (test 1) do not use the catalogue and are the same. Test 2 shuffles the "
        "Shakespeare label among plays of the same decade. The correction gave seven texts a decade and two another one, "
        "so every p of test 2 now comes from other shuffles; the differences that are tested do not depend on the decade "
        f"and are the same. The p of the test as fixed is {pv(tc['p'])} in the site's unadjusted vectors (0.005 before) and "
        f"{pv(tw['p'])} in the whole-part vectors (0.20 before). One statement no longer holds. With other baselines of word "
        "counts the page said that p was below 0.05 in every row; in two of the five rows it is now "
        f"{' and '.join(pv(x) for x in at_line.values())} (0.047 and 0.048 before). At the time of that catalogue correction the control vectors were unavailable.")
    body = f"""
{trial_note}<div class="finding"><b>Finding.</b> {finding_control} Three other measurements use the stored texts and vectors. (1) The masking removes {pct(rem_cap, 2)} of the capitalised occurrences of
the names of a play's own speakers. Other name-like words are left at {rate_left:.1f} per 1,000 words
({rate_named:.1f} before the masking). About half of those left are names such as John, Harry and Pyrrhus. They are
left because the step of stage 02 that looks for further names leaves a single word alone if the word occurs five
times or more in the corpus. In {var_plays} of the 557 texts the name of a speaker of the play is left in another
spelling (Anthonio for Antonio, Iessica for Jessica). (2) The parts of one play are each other's nearest parts
more often than their shared words explain. For Shakespeare's {n_shp} plays this excess is larger than for other
plays in the site's unadjusted vectors ({tc['mean_lab']:.2f} against {tc['mean_other']:.2f}, p = {pv(tc['p'])}). An excess
of that kind is what recognition of famous plays would produce, but it does not show recognition: plays by Lyly,
Dekker, Fletcher and Jonson have an excess of about the same size; in vectors made from whole parts the
difference is half as large and not clear of chance (p = {pv(tw['p'])}); and <i>Hamlet</i> and <i>The Merchant
of Venice</i> are two of his three plays with the smallest excess. (3) Plays with more names left do not have a
larger excess. The site's own space is play-adjusted, and the adjustment removes most of what the parts of a play
share: the nearest part is of the same play for {pct(op['chunked'])} of parts before it and {pct(op['adjusted'])}
after it.</div>
{records_note}

<h2>1. Question and claim</h2>
<p>RQ32 (status OPEN): {q(REGISTER)}</p>
<p><b>The worry.</b> The embedding model was made from a very large amount of text. Shakespeare's plays are among
the most printed and most quoted texts in English, so it is assumed here that the model has read them many
times; the assumption was not tested. If the model recognises a famous play in the speeches it is given, it may
place a part by what it knows about the play and not by how the part speaks. The position of Hamlet on the Map
would then be in part a fact about the fame of <i>Hamlet</i>. The register calls this canon leakage. To guard
against it, stage 02 of the pipeline replaces names with placeholders before the text is embedded:
<i>someone</i> for a person, <i>that place</i> for a place, <i>foreign</i> or <i>foreigners</i> for a people,
<i>the god</i> or <i>the gods</i> for a pagan god. The register asks how much recognition is left after
that.</p>
<p><b>Claim tested:</b> after the masking, the vectors still carry what the model knows about a famous play.
<b>Counts for it:</b> names are left in the embedded text; the parts of a famous play are drawn together more
than their words explain, and more than the parts of other plays; plays with more names left are drawn together
more; putting the names back moves the parts of famous plays more than other parts. <b>Counts against it:</b> no
names left; no excess for famous plays; no link between the names left and the excess; the same effect of the
names for famous plays and for others.</p>
<p><b>Scope of the control.</b> The register proposes character-recognition probes and a comparison
of vectors with names masked and restored. Tests 1 to 3 use the existing texts and vectors. {test4_scope}
The earlier May 2026 run cannot isolate masking: spelling and speaker assignments also changed, and only
1,516 of its 12,630 part IDs occur in the current table (backup examined 8 December 2026).</p>
<p><b>What had been seen before the tests were fixed.</b> The Methods page says that name-like words are left in
the cluster vocabularies and that a second masking pass is an open item. The code of stage 02 had been read to
learn how names are found. The part ids of the May 2026 run had been compared with the current table. No count
of the names left had been made, and no test had been run in any form.</p>

<h2>2. Route through the site</h2>
<p><b><a href="../methods.html">Methods page</a>:</b> {q(M1)} And, on the vocabulary of the clusters: {q(M2)}</p>
<p><b>The <a href="../cluster_evidence.html">cluster pages</a>:</b> each of the 25 pages lists ten words under
&ldquo;Distinguishing vocabulary&rdquo;, with a note that words which look like proper names are what the masking
left. This is the place on the site where a reader sees the residue. Of the {len(vocab_words)} words in the 25
lists, {len(vocab_like)} are name-like words by rule 1b of this study (for example <i>massinissa</i>,
<i>mephastophilis</i>, <i>griselda</i>, <i>harry</i>, <i>henry</i>, <i>george</i> and <i>tom</i>), and
{n_vocab_var} of those are another spelling of the name of a speaker in some play (<i>massinissa</i>,
<i>hercles</i>).</p>
<p><b>Character pages:</b> a character page prints the speeches with the names in them
(<a href="../characters/{C.s7.slugify('A11954.32::HAMLET')}.html">Hamlet's page</a> prints &ldquo;Horatio&rdquo;).
The text that the model was given is not shown on the site. It is the column
<code>speech_text_embedding</code> of <code>data/character_documents.csv.gz</code> in the repository.</p>
<p><b>The <a href="../interactive_clusters__archetype.html">Map</a> and the clusters</b> are made from the
play-adjusted vectors. Test 2 measures how far the parts of one play are drawn together before and after that
adjustment.</p>
<p><b>Files of this study:</b> <a href="rq32_name_residue.csv">rq32_name_residue.csv</a> (the {len(like):,}
name-like word forms with their counts); <a href="rq32_play_signal.csv">rq32_play_signal.csv</a> (one row for
each of the {nP} texts, with masked and restored control values when the replication check passes); <a href="rq32_sample_read.csv">rq32_sample_read.csv</a> (the {N_READ} occurrences that
were read, with the reading of each); <a href="rq32_control_texts.csv">rq32_control_texts.csv</a> (the checksums
that tie the control run to the texts counted here).</p>

<h2>3. Case selection rule</h2>
<p>Test 1 counts all {n:,} parts of the table (557 texts), which is the text that stage 02 masked. Tests 2 and 3
use the 6,466 clustered parts ({nP} texts); a play enters the comparison if it has at least {MIN_PARTS} clustered
parts ({n_big} texts). The famous case is Shakespeare, because the register names Hamlet: the texts whose author
field names him without a mark of doubt (45 texts in test 1; {n_shp} with clustered parts in tests 2 and 3; two
texts credited to him with a question mark count among the others). The project has no measure of how famous
each play is, so the study compares his plays with the rest and then lists his plays one by one.</p>
<p><b>The tests, fixed before any of them was run.</b> <i>Test 1</i>, what is left in the embedded text. (a) The
name words of each play's own speakers, exactly as stage 02 collects them: their occurrences before and after
the masking. (b) Other name-like words. A word form is name-like if it occurs at least 5 times away from the
start of a sentence, at least 90% of those occurrences are capitalised, and it is not in stage 02's lists of
titles, role words, personifications and sacred words. (c) Both counts for Shakespeare's parts and for the rest.
<i>Test 2.</i> For each clustered part: is its nearest part, among the parts of all plays, a part of its own
play? This <i>play signal</i> is measured in the site's vectors before the play adjustment, in the whole-part
vectors (<a href="rq31-representing-character.html">RQ31</a>), and in a baseline that knows only word counts (the
{N_FEATURES:,} most frequent word forms of the embedded text, with tf-idf weights). A play's <i>excess</i> is its
play signal in the vectors minus its play signal in the baseline. If the model recognised Shakespeare's plays,
their excess would be larger. The test is the mean excess of his plays minus the mean excess of the other
plays, against {N_SHUF:,} shuffles of the Shakespeare label among plays of the same decade. <i>Test 3.</i> Over
plays, the rank correlation between the rate of name words left (1a and 1b together) and the excess.
<i>Test 4.</i> The control with the model. <i>Rating rule:</i> &ldquo;not yet testable&rdquo; if the control
is unavailable or fails the reproduction check; &ldquo;promising&rdquo; if that check passes.
Recognition from wording alone remains outside this control.</p>
<p><b>Changed before tests 2 and 3 were run and before any control vector existed.</b> Test 4 as first fixed
embedded Shakespeare's parts and, for each, one matched part by another author. A matched part would have been
in the sample without the other parts of its play, so its play signal could not have been measured. The control
now embeds every part. As first fixed, the text with names was the speeches as they stand before stage 02,
which differ from the embedded text by more than the names. It is now the text as stage 02 has it just before
it masks. Both forms of the rule are in the header of the script.</p>
<p><b>Settled when the tests were written.</b> The first counts of test 1 had been seen when these details were
settled: what counts as a word (a first count that cut words at apostrophes was dominated by the letter s of
&ldquo;what's&rdquo;); that a name-like form is counted under 1b unless it is one of the play's own name words;
and a second count of 1a that reads the long s of the old speech prefixes as s.</p>
<p><b>Added after the results were seen.</b> Each is marked &ldquo;not fixed in advance&rdquo; where it appears: a
reading of the {TOP} most frequent name-like forms left; a reading of {N_READ} occurrences drawn at random; how
stage 02's own lists explain what is left; speaker names left in another spelling; rarer forms; words that the
modern-spelling text puts in the place of another word; test 2 again with other baselines, without a baseline,
with another shuffle, and with the parts of the author's other plays not eligible; authors and Shakespeare's
plays one by one; test 3 with three other rates; six example parts.</p>

<h2>4. Results {tag('new')}</h2>
<h3>What stage 02 masks</h3>
<p>Stage 02 looks for names in three steps: the names of the play's own speakers; its own lists of gods,
classical persons, places and peoples ({r['n_lists']} words); and a program that finds names in running text
(spaCy), for whatever is left. It counted {s2['total']:,} masks: {s2['person']:,} persons, {s2['place']:,}
places, {s2['nation']:,} peoples and {s2['deity']:,} gods. For the control, the text with the names left in was
built again with stage 02's own cleaning and compared with the embedded text word by word. The two differ at
{n_diff:,} places: {kinds['mask']:,} where the embedded text has a placeholder; {kinds['capital']} where it only
has a capital letter on words of the play itself (&ldquo;The gods&rdquo; seven times, &ldquo;That place&rdquo;
once); and one where stage 02 masked the words &ldquo;I. And I.&rdquo; as a name and the comparison cannot pair
the two texts. The number of places is lower than the number of masks because stage 02 writes one placeholder
for names that stand side by side (&ldquo;Jack Falstalffe&rdquo; becomes &ldquo;someone&rdquo;). {with_mask:,} of
the {n:,} parts have at least one masked place; {r['n_same']:,} parts are the same in both texts.</p>
<p>The words masked most often: {mw_list}. The seventh, Actium, is almost never a name in these texts. The
modern-spelling text prints it where the original has the word <i>action</i>, and stage 02 then masks it as a
place (see below).</p>

<h3>Test 1a. The names of the play's own speakers</h3>
{table(["Name words", "In the speeches before stage 02: all", "Capitalised", "After cleaning, before masking: all", "Left in the embedded text: all", "Capitalised", "Removed: all", "Capitalised"], rows_1a, num=tuple(range(1, 8)))}
<p class="muted">Occurrences in all {n:,} parts, in any letter case. Cleaning: stage 02's repair of the
transcription and its removal of stage directions.</p>
<p>For the names that stage 02 looks for, the masking is nearly complete: {pct(rem_cap, 2)} of the capitalised
occurrences are gone. Stage 02 masks a speaker's name only where it is printed with a capital, so that a
speaker called Good or Soul does not take the ordinary word with him. Of the {A[4]:,} occurrences left,
{A[4] - A[5]:,} are in lower case, in {len(own_low)} word forms, for example {low_list}. These are ordinary
words, left on purpose. {A[5]} are capitalised: &ldquo;CAESARS&rdquo; in capitals in two texts of one volume
({own_cap['caesar']} places; stage 02 looks for the genitive ending in lower case only); plural role words such
as Shepherds ({own_cap['shepherds']}), Knights ({own_cap['knights']}), Priests ({own_cap['priests']}), Queens
({own_cap['queens']}) and Judges ({own_cap['judges']}); and names printed with two capitals.</p>
<p>{r['n_long_s']} of the {r['n_name_words']:,} name words contain the long s of the old speech prefixes
(Hore&#383;tes). The modern-spelling text does not print the long s, so these name words find nothing. Read
with s, and without the role words that then appear (ma&#383;ter), the count left is {A[8]:,}, of which {A[9]}
capitalised: a few hundred more names are left than the first row shows.</p>

<h3>Test 1b. Other name-like words</h3>
<p>{len(like):,} word forms are name-like by the rule. They occur {O[0]:,} times in the speeches before stage 02
({rate_before:.1f} per 1,000 words). {stage_dirs:,} of these are the stage directions Exit and Exeunt, which the
cleaning takes out. In the cleaned text, before the masking, there are {O[3]:,} ({rate_named:.1f} per 1,000
words). In the embedded text {O[1]:,} are left ({rate_left:.1f} per 1,000 words), {O[2]:,} of them
capitalised. The masking removes {pct(removed_1b)} of them.</p>
{table(["Word form", "Read as", "Left", "Before masking", "Texts in which it is left", "Example from the embedded text"], rows_top, num=(2, 3, 4))}
<p class="muted">The {TOP} most frequent name-like forms left (rule 1b). The reading of each form was made after
the counts, from the places where it occurs; it is not fixed in advance. Examples are quoted as the embedded
text prints them.</p>
<p>The {TOP} forms hold {top_n:,} of the {O[1]:,} occurrences left. Ten are names of persons
({by_kind['name']:,} occurrences): {name_list}. Three are forms of address ({by_kind['title']:,}). Ten are
ordinary words that the text prints with a capital ({by_kind['word']:,}). Four are words that the
modern-spelling text has put in the place of another word ({by_kind['error']:,}; see below). Two are pieces of
broken words ({by_kind['broken']:,}), and one is a sacred name ({by_kind['sacred']}).</p>

<h3>A reading of {N_READ} occurrences drawn at random {nf}</h3>
{table(["Read as", "Of 200", "Share"], rows_read, num=(1, 2))}
<p>The {TOP} most frequent forms are not a fair picture of the rest, so {N_READ} of the {O[1]:,} occurrences left
were drawn at random and read with the words around them
(<a href="rq32_sample_read.csv">rq32_sample_read.csv</a>). {half.capitalize()} are names of persons, peoples or
places: {read['N']} of {N_READ} ({pct(read['N'] / N_READ)}; with {N_READ} read, between {pct(lo_n)} and
{pct(hi_n)}). If the sample is fair, about {int(est_names[0]):,} of the occurrences left are names (between
{int(est_names[1]):,} and {int(est_names[2]):,}), which is {per(est_names[0], W[1]):.1f} per 1,000 words. The
rest are ordinary words with a capital, forms of address, errors of the modern-spelling text and pieces of
broken words. The reading is one reader's judgement of each place.</p>

<h3>Why the names are left {nf}</h3>
{table(["Name-like forms", "Forms", "Occurrences before masking", "Left", "Removed"], rows_why, num=(1, 2, 3, 4))}
<p>Stage 02 removes nearly every occurrence of a name that is in one of its own lists. For any other word its
last step decides, the program that finds names in running text. That step has a safeguard. Early modern print
gives a capital to many ordinary nouns, so the step leaves a single word alone if the word occurs five times or
more in the corpus, in any letter case (function <code>ner_mask</code> of stage 02). A name-like form, by rule
1b, occurs at least five times. The safeguard therefore covers {len(in_vocab):,} of the {len(like):,} name-like
forms, among them all ten first names of the table above, and the step can mask such a name only as part of a
longer name. That is why John, Harry and Thomas are left wherever they are not speakers of the play.</p>

<h3>Speaker names left in another spelling {nf}</h3>
<p>The register notes that a second masking round for variant forms of names is pending (PROVENANCE_LOG, part
7, item 3). To count what that round would find, a capitalised form left in a play's text is taken as another
spelling of a speaker's name of that play in two cases: the two are the same word once i is read for j, u for
v and s for the long s (Iessica for Jessica); or they begin with the same letter and differ by one letter when
the shorter has four or five letters, by at most two when it has six or more. There are {var_total:,} such
places, in {var_parts:,} parts of {var_plays} of the 557 texts ({r['var_src']['same letters']:,} of them differ
only in i and j, u and v or the long s). The most frequent (the name as stage 02 collected it from the speech
prefixes, then the form left in the text):
{var_list}. Where two names of a play fit a form equally well, the place is counted under the first of them in
alphabetical order. These places are part of the counts above and below ({r['var_src']['like']:,} among the name-like
forms of 1b, {r['var_src']['rare']:,} among the rarer forms); they are not in addition to them. The rule is a
rough one: it will take some other word for a spelling of a name, and it will miss spellings that differ
more.</p>

<h3>Rarer forms {nf}</h3>
<p>Rule 1b needs five occurrences. {r['rare_forms']:,} more word forms occur one to four times away from the
start of a sentence and always with a capital. They occur {r['rare_n'][0]:,} times in the speeches before stage
02 and {r['rare_n'][1]:,} times in the embedded text. They were not read, so how many of them are names is not
known.</p>

<h3>Words that the modern-spelling text puts in the place of another word {nf}</h3>
{table(["Word in the modern-spelling text", "Word in the original-spelling text", "Occurrences in the modern-spelling text", "Left in the embedded text", "Texts in which it is left", "Places paired", "Of which the original has the word of column 2"], rows_put, num=(2, 3, 4, 5, 6))}
<p class="muted">The project has the speeches in two tables, one in the original spelling and one in a
modernised spelling made before this pipeline; stage 02 reads the second. The two were paired word by word for
the {r['n_paired']:,} parts that have the same number of words in both ({r['w_paired']:,} words).</p>
<p>The reading of the {TOP} forms found words that are not in the plays. <i>Wertenberg</i> stands for
<i>wert</i> (&ldquo;As if thou Wertenberg to pass a ford&rdquo;) and is left in {ppi['wertenberg']} texts.
<i>Beatrice</i> stands for <i>beat</i> in {paired['beatrice']['beat']} of {sum(paired['beatrice'].values())}
paired places, <i>Kenned</i> for <i>Kent</i>, <i>Due</i> for <i>dew</i>. <i>Actium</i> stands for
<i>action</i>, and stage 02 masks it as a place, so the embedded text has &ldquo;that place&rdquo; where the
play has &ldquo;action&rdquo;. One line of Hamlet's part in the three texts: original spelling,
{q(hl['original'])}; modern spelling, {q(hl['modern'])}; embedded text, {q(hl['embedded'])}. <i>Lyons</i> and
<i>Taylor</i> are old spellings of <i>lions</i> and <i>tailor</i> that the modern-spelling text keeps with a
capital. <i>Flaviam</i> and <i>Victoriam</i> are the names Flavia and Victoria. These words are not a matter of
names only. They are errors in the text from which every vector was made: Wertenberg, Beatrice, Kenned and Due
stand in the embedded text {put_left:,} times, and a masked Actium stands for <i>action</i> in most of at least
{mw['Actium']} places. Nothing was changed for this study; the words found are recorded in PROVENANCE_LOG, Entry
021.</p>

<h3>Test 1c. Shakespeare's parts and the rest</h3>
{table(["Parts", "Speaker names before: all", "Left", "Removed", "Capitalised: before", "Left", "Removed", "Other name-like words per 1,000 words: before masking", "Left", "Speaker names in another spelling, per 1,000 words"], rows_1c, num=tuple(range(1, 10)))}
<p>The masking does as much for Shakespeare's parts as for the rest. A little more of the speaker names is
removed in his parts, and a little more of the other name-like words is left
({r1c['sh']['left']:.1f} against {r1c['ot']['left']:.1f} per 1,000 words).</p>"""
    body += f"""
<h3>Test 2. Are the parts of Shakespeare's plays drawn together more than their words explain?</h3>
{table(["Representation", "Nearest part is of the same play, all 6,466 parts", "Mean over Shakespeare's 38 plays", "Other 386 plays", "Excess over the baseline: Shakespeare", "Other plays", "Difference", "p", "Interval"], rows_t2, num=tuple(range(1, 9)))}
<div class="fig">{fig_sig}</div>
<p class="muted">Play signal: the share of a play's clustered parts whose nearest part, among the 6,465 other
clustered parts, is a part of the same play; mean over plays with at least {MIN_PARTS} clustered parts. Excess:
the play signal minus the play signal in the baseline of word counts. p from {N_SHUF:,} shuffles of the
Shakespeare label among plays of the same decade; interval from {N_BOOT:,} resamples of plays, which do not take
the decade into account. The baseline is not play-adjusted, so in the last row the excess is below zero for both
groups.</p>
<p>In the site's vectors before the play adjustment, the nearest part of a part is a part of the same play for
{pct(op['chunked'])} of parts. A baseline that knows only which words a part uses gives {pct(op['words'])}. So
plays in general show an excess over the baseline: the vectors hold more of what the parts of a play share than
word counts do.</p>
<p><b>Test 2 shows an excess for Shakespeare in the site's unadjusted vectors.</b> The excess of his plays is
{tc['mean_lab']:.3f} and that of the other plays {tc['mean_other']:.3f}. The difference of {tc['obs']:.3f} is clear
of chance (p = {pv(tc['p'])}; interval {rng(tc['ci'])}). In the whole-part vectors the difference is
{tw['obs']:.3f} and is not clear of chance (p = {pv(tw['p'])}; interval {rng(tw['ci'])}).</p>
<p>The difference comes from the baseline as much as from the vectors. In the site's unadjusted vectors the play
signal of his plays is only a little higher than that of other plays ({grp['chunked'][0]:.2f} against
{grp['chunked'][1]:.2f}). In the baseline it is lower ({grp['words'][0]:.2f} against {grp['words'][1]:.2f}). Without
any baseline, the play signal of his plays does not differ clearly from that of other plays in any
representation (site's unadjusted vectors {sg(t2p['chunked']['obs'])}, p = {pv(t2p['chunked']['p'])}; whole-part
vectors {sg(t2p['whole']['obs'])}, p = {pv(t2p['whole']['p'])}; site's space {sg(t2p['adjusted']['obs'])}, p =
{pv(t2p['adjusted']['p'])}; this comparison is not fixed in advance).</p>

<h3>Is it the number of plays by one author? {nf}</h3>
{table(["Representation", f"Shakespeare's {n_where[0]} clustered parts: nearest part in the same play", "In another play of his", f"Other parts with a named author ({n_where[1]:,}): in the same play", "In another play by the same author"], rows_where, num=(1, 2, 3, 4))}
<p>Shakespeare has {n_shp} plays in the comparison, more than any other author, so a part of his has many parts
by the same author to be near. By word counts, the nearest part of a part of his is in another play of his
{pct(where['words']['sh']['author'])} of the time and in its own play {pct(where['words']['sh']['own'])} of the
time, and that lowers his play signal in the baseline. In the site's unadjusted vectors the two figures are
{pct(where['chunked']['sh']['author'])} and {pct(where['chunked']['sh']['own'])}. The test was therefore run
again with the parts of the author's other plays not eligible as the nearest part. The difference stays: in the
site's unadjusted vectors {sg(tb['chunked']['obs'])} (p = {pv(tb['chunked']['p'])}), in the whole-part vectors
{sg(tb['whole']['obs'])} (p = {pv(tb['whole']['p'])}). Over the {n_big} plays, the rank correlation between the
number of plays by a play's author and its excess is {num(tz['chunked']['rho'], 2)} (p = {pv(tz['chunked']['p'])});
with the author's other plays not eligible it is {num(tzb['chunked']['rho'], 2)} (p = {pv(tzb['chunked']['p'])}).
So the number of his plays does not explain the excess.</p>

<h3>Authors one by one {nf}</h3>
{table(["Author", "Plays", "Play signal: site's unadjusted vectors", "Word counts", "Excess", "With the author's other plays not eligible: site's vectors", "Word counts", "Excess"], rows_au, num=tuple(range(1, 8)))}
<div class="fig">{fig_au}</div>
<p class="muted">The {len(ba)} authors with at least {MIN_AUTHOR_PLAYS} plays in the comparison (a play with two
named authors counts for both). Excess in the site's unadjusted vectors; the line is the mean of all {n_big}
plays.</p>
<p>Shakespeare's excess is not his alone. Lyly ({sg(exc('Lyly, John'), 2)}), Dekker ({sg(exc('Dekker, Thomas'), 2)}),
Fletcher ({sg(exc('Fletcher, John'), 2)}) and Jonson ({sg(exc('Jonson, Ben'), 2)}) stand beside him
({sg(exc(SHAKESPEARE), 2)}). If the excess were recognition of famous texts, it should be largest for the most
famous author and small for an author such as Dekker or Lyly, whose plays are far less often printed and quoted
(an assumption; no count was made). That is not the pattern. No test was made of the differences between single
authors.</p>

<h3>Shakespeare's plays one by one {nf}</h3>
<div class="fig">{fig_sh}</div>
<p class="muted">Excess of each of Shakespeare's {n_shp} plays in the site's unadjusted vectors. The line is the
mean of the other {tc['n_other']} plays. A play has between {int(n_parts[shp].min())} and {int(n_parts[shp].max())}
clustered parts, so the figure for one play is rough.</p>
<p>The largest excess is that of <i>{titles[0]}</i> ({sg(ex_of[titles[0]], 2)}), <i>{titles[1]}</i> and
<i>{titles[2]}</i>. The smallest is that of <i>{titles[-1]}</i> ({sg(ex_of[titles[-1]], 2)}), <i>{titles[-2]}</i>
({sg(ex_of[titles[-2]], 2)}) and <i>{titles[-3]}</i>. If the excess measured recognition of a famous play,
<i>Hamlet</i> should stand near the top. It stands second from the bottom: its play signal is {ham_sig[0]:.2f} in
the site's unadjusted vectors, below the mean of his plays ({grp['chunked'][0]:.2f}), and {ham_sig[1]:.2f} by word
counts, above their mean ({grp['words'][0]:.2f}). The {int((shp & folio).sum())} plays taken from the First Folio have a mean excess of
{ex_folio:.2f} and the {int((shp & ~folio).sum())} taken from other printings {ex_quarto:.2f}.</p>

<h3>Other baselines and another shuffle {nf}</h3>
{table(["Baseline of word counts", "Word forms", "Its play signal, all parts", "Difference of the excess, site's unadjusted vectors", "p", "Whole-part vectors", "p"], rows_base, num=tuple(range(1, 7)))}
<p>The size of the difference depends on what the baseline holds: from {min(base_obs):.2f} to {max(base_obs):.2f}
in the site's unadjusted vectors. Its p is below 0.01 in three rows of five. In the two rows with the longest
lists of word forms it is {" and ".join(pv(x) for x in at_line.values())}, at the line of 0.05; these two were 0.047
and 0.048 when the page was first published, and {N_SHUF:,} shuffles cannot tell such figures apart (see the note
at the top of the page). In the whole-part vectors it is clear of chance
in one row of five, the baseline with damped counts, and that baseline finds the own play more often than the
vectors do ({pct(damped['signal'])} of parts). With the Shakespeare label shuffled among plays of the same decade and about
the same number of parts (his plays have {mean_parts[0]:.1f} clustered parts on average, the others
{mean_parts[1]:.1f}), the p of the test as fixed is {pv(ts['chunked']['p'])} in the site's unadjusted vectors and
{pv(ts['whole']['p'])} in the whole-part vectors.</p>

<h3>Test 3. Do plays with more names left have a larger excess?</h3>
{table(["Rate of names left, per 1,000 words", "Rank correlation with the excess, site's unadjusted vectors", "p", "Whole-part vectors", "p"], rows_t3, num=(1, 2, 3, 4))}
<p class="muted">Over the {n_big} plays with at least {MIN_PARTS} clustered parts; p from {N_SHUF:,} shuffles of the
rates among plays.</p>
<p>No. The embedded text of a play's clustered parts has {rate_all:.1f} name words left per 1,000 words on
average ({rate_shp:.1f} in Shakespeare's plays, {rate_otp:.1f} in the others). Plays with more names left do not
have a larger excess: the rank correlation is {num(t3[('fixed', 'chunked')]['rho'], 2)}
(p = {pv(t3[('fixed', 'chunked')]['p'])}), and it is no larger with the three other rates. So the names that the
masking leaves do not explain the excess of test 2. The test does not show that names have no effect: every
play has names left, and the test only compares plays with more and with fewer.</p>

<h3>Test 4. Restoring the masked names</h3>
{run4 if c else not_run}

<h2>5. Characters</h2>
{table(["Part", "Words in the embedded text", "Masked places", "Masked most often", "Name-like words left", "Left most often"], ex_rows, num=(1, 2, 4))}
<p class="muted">Not fixed in advance. Examples, not a sample: the six parts used as examples in
<a href="rq30-typology-weak-structure.html">RQ30</a> and <a href="rq31-representing-character.html">RQ31</a>. The
number after a word is the number of places. Name-like words left: rule 1b.</p>
<p>The table shows for single parts what test 1 counts. In Hamlet's part the names of the speakers are gone
(Horatio 18 times, Hamlet 10, Laertes 6), and so are England and Denmark. Left are the names of persons who do
not speak in the play (Pyrrhus, Gonzago), the place Wittenberg, the word Nunnery, and Guildensterne, a
speaker's name in another spelling. Six of the masked places are the word <i>action</i>, which the
modern-spelling text prints as Actium. In Shylock's part Tuball, Venice and the word Jew are masked. Stage 02
has Jew in its list of peoples, and a note in its code says that it keeps Christian as a word of register; so in
this part one of the two words is masked and the other is left 11 times. Iessica and Anthonio are left because
the text spells the names of two speakers in another way than the speech prefixes do. Selimus keeps Bajazet 16 times for the same reason, and
Falstaff keeps Jack, Harry and Bardoll. A reader who knows the plays could tell most of these parts from the
names that are left: Iessica and Ryalto; Altofront; Gonzago and Guildensterne; Gloriana; Bardoll and Falstalffe.
Test 4 measures the change in the vectors when masked names are restored. Identifying the play from these surviving clues would require a separate recognition test.</p>

<h2>6. Criticism</h2>
<p>No work in the project's References folder treats this question. It is a question about the instrument, and
the nearest published evidence is from the study of language models.</p>
<blockquote>{esc(CHANG)}<cite>Kent K. Chang, Mackenzie Cramer, Sandeep Soni and David Bamman, &ldquo;Speak,
Memory: An Archaeology of Books Known to ChatGPT/GPT-4&rdquo;, <i>Proceedings of the 2023 Conference on Empirical
Methods in Natural Language Processing</i> (2023), pp. 7312&ndash;7327, section 3.1</cite></blockquote>
<p><b>What follows from it.</b> Chang and co-authors gave two language models passages of 40 to 60 tokens
from books, each with one name of a person replaced by a mask and no other name in it, and asked for the name.
On <i>Alice's Adventures in Wonderland</i> one model gave the right name for 98% of the passages and the other
for 82% (their Table 1); a human reader working from the passage alone scored 0% (section 3.2). Books whose
passages are found more often on the web were filled in better, which the authors report as a correlation and
not as a cause (section 6.2). The result bears on the site in one way: masking the names does not hide a
well-known text from a model that has read it often. That is the register's worry, stated for another kind of
model.</p>
<p><b>What does not follow.</b> The models of that study produce text, and they were asked for the name. The
site's model produces a vector for a passage and is asked for nothing; stage 03 of the pipeline loads it as a
language model of the same general kind, but whether its vector for a masked speech holds anything like
&ldquo;this is <i>Hamlet</i>&rdquo; is not shown by that study. The study tests no plays and no text of this
period. The article motivates the control. It is not evidence about this corpus.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@ figures. Part 5: one table. Every name-like form with its counts:
<a href="rq32_name_residue.csv">rq32_name_residue.csv</a>. Every play with its play signals and rates:
<a href="rq32_play_signal.csv">rq32_play_signal.csv</a>. The {N_READ} occurrences read:
<a href="rq32_sample_read.csv">rq32_sample_read.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> {gpu_outcome} {remaining_scope} The Methods page says that some name-like words are left;
the counts show how many. About half of {rate_left:.1f} name-like words per 1,000 are names, and speaker names
in another spelling are left in {var_plays} texts. The parts of Shakespeare's plays are drawn together more than
their words explain, and more so than the parts of other plays in one of the two unadjusted spaces. That fits
recognition, but three findings speak against reading it so: other authors show the same excess, the plays with
the smallest excess include <i>Hamlet</i> and <i>The Merchant of Venice</i>, and the names left do not go with
the excess.</p>
<p><b>What a second masking pass would have to cover.</b> Two kinds of name, by these counts. First, the names
of a play's speakers in other spellings ({var_total:,} places). Second, names that occur five times or more in
the corpus and are in none of stage 02's lists, which its safeguard now protects (about
{int(est_names[0]):,} places, by the sample). The forms are listed in
<a href="rq32_name_residue.csv">rq32_name_residue.csv</a>, but about half of their occurrences are not names,
so the list would have to be read before it is used. Any change to the masking changes the embedded text and
needs a new run of the model. Nothing was changed for this study.</p>
<p><b>Another reading: an author's manner, not fame.</b> The excess measures what the parts of a play share beyond the words they
use: the order of the words, the build of the sentences, a subject treated in different words. A model made to
read meaning will find more of that than word counts do, for any play. It may find more of it in authors whose
plays are each strongly of one piece. That would explain why Lyly, Dekker, Fletcher and Jonson stand beside
Shakespeare, and it has nothing to do with what the model has read before. This reading was not tested.</p>
<p><b>The baseline.</b> The difference of test 2 rests on a baseline, and with other baselines it is between
{min(base_obs):.2f} and {max(base_obs):.2f}. Without a baseline there is no clear difference. A result that needs
a baseline to appear is weaker than one that does not.</p>
<p><b>The site's space.</b> The Map and the clusters use the play-adjusted vectors: each part minus the mean of
the other parts of its play. Whatever the parts of a play share, for whatever reason, is mostly removed by that
step: the play signal falls from {pct(op['chunked'])} to {pct(op['adjusted'])}, and in the site's space it is
{grp['adjusted'][0]:.2f} for Shakespeare's plays against {grp['adjusted'][1]:.2f} for the others, a difference that
is not clear of chance (p = {pv(t2p['adjusted']['p'])}). So if the model does recognise a play, the adjustment
removes much of what that would do to the Map. It cannot remove what the model may know about one part as distinct
from the rest of its play (the prince as distinct from the play <i>Hamlet</i>). No test here measures that.</p>
<p><b>Errors in the embedded text.</b> The words that the modern-spelling text puts in the place of others
(Wertenberg, Actium and the rest) are in many texts. They do not bear on recognition, but they are noise in
every vector, and a masked <i>action</i> is a loss of a word that matters in a play.</p>
<p><b>Wrong catalogue records.</b> The check of the texts made for <a href="rq31-representing-character.html">RQ31</a>
(<a href="record_check.csv">record_check.csv</a>) found {len(wrong)} texts whose catalogue record is wrong in some
part. {n_done} of them carried the record of another work and were given their own on 8 December 2026 (PROVENANCE_LOG
Entry 022). The masking uses the text’s own speech prefixes. Tests 2 and 4 use the catalogue’s author and decade. None of the {len(wrong)} texts is credited to Shakespeare. The
same check found pairs of texts that print the same speeches. Only one pair is in the comparison of test 2, the
two versions of <i>Every Man in His Humour</i>; without those two texts the difference is
{sg(t2_twins['obs'])} (p = {pv(t2_twins['p'])}).</p>
<p><b>What was not tested.</b> {not_tested}</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: all {n:,} parts for test 1, the 6,466 clustered parts for tests 2 and 3. Test 4 specifies all parts for replication and clustered parts for the play signal. The author field identifies Shakespeare’s plays"),
    ("Tests fixed before they were run", "Tests 1 to 4 and the rating rule, yes. Test 4 was amended before tests 2 and 3 were run and before any control vector existed. Details of test 1 were settled after its first counts. The additions are marked"),
    ("Result clear of chance", f"Test 1: counts, no chance model; the reading of {N_READ} has an interval. Test 2: p = {pv(tc['p'])} in the site's unadjusted vectors, {pv(tw['p'])} in the whole-part vectors. Test 3: no link. {gpu_outcome}"),
    ("Stable across clustering runs", "Tests use the clustering eligibility threshold and the recorded speech vectors; they do not compare cluster assignments"),
    ("The same in both spaces", "No. The excess for Shakespeare is clear in the site's unadjusted vectors only. In the site's own space the play signal is small for all plays"),
    ("Engages named criticism", "No criticism treats the question. One study of language models, quoted with its section, with what follows from it and what does not"),
    ("Sources checked", "The article read on the web on 8 December 2026 (publisher's page and full text). The register read again. Stage 02 and stage 03 read in the repository"),
], (verdict, verdict_text))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq32_canon_leakage.py</code> (with <code>common.py</code> and
<code>rq32_control_embed.py</code>, whose functions build the two texts). The word-count baselines read
<code>rq32_tfidf_ties.json</code>, which fixes the original Linux choices for words tied at the vocabulary cutoffs. It needs
<code>data/embeddings_wholedoc.npy</code> (the whole-part vectors, in the project's data folder and not in the
repository) and both tables of speeches.</li>
<li>Control run: <code>code/case_studies/rq32_control_embed.py</code>, on the machine that made the site's
embeddings. Place its output in <code>data/rq32_control_embeddings.npz</code> to reproduce test 4. Checksum of the texts counted here:
<code>{r['texts_digest']}</code>.</li>
<li>The reading of the {TOP} forms and of the {N_READ} occurrences is in the script (<code>READING</code>,
<code>SAMPLE_READ</code>); the script checks that the sample drawn is the sample that was read.</li>
<li>Article: Kent K. Chang, Mackenzie Cramer, Sandeep Soni and David Bamman, &ldquo;Speak, Memory: An Archaeology
of Books Known to ChatGPT/GPT-4&rdquo;, <i>Proceedings of the 2023 Conference on Empirical Methods in Natural
Language Processing</i>, pp. 7312&ndash;7327,
<a href="https://aclanthology.org/2023.emnlp-main.453">aclanthology.org/2023.emnlp-main.453</a>; full text read at
<a href="https://ar5iv.labs.arxiv.org/html/2305.00118">ar5iv.labs.arxiv.org/html/2305.00118</a>. Read on 8
December 2026. Not in the project's References folder.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ32, read on 8 December 2026. PROVENANCE_LOG, Entry 001 (the run of July
2026) and part 7, item 3 (the second masking round).</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    count = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split()
    body = body.replace("@TAB@", count[part4.count("<table")]).replace("@FIG@", count[part4.count('<div class="fig">')])
    if trial:
        C.OUT_DIR = OUT
    C.page(SLUG, "How much canon leakage survives name masking?", "RQ32", body, "RQ32")
    return locals()


if __name__ == "__main__":
    main()
