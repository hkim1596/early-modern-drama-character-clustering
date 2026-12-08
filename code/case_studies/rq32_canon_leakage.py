"""Case study — RQ32: How much canon leakage survives name masking?

Builds docs/case-studies/rq32-canon-leakage.html,
docs/case-studies/rq32_name_residue.csv and
docs/case-studies/rq32_play_signal.csv. Read-only with respect to data/.

The worry. The embedding model has read Shakespeare many times. If it
recognises a famous play or part in the speeches it is given, it may place the
part by what it knows about the play and not by how the part speaks. Stage 02
masks names of persons and places before the text is embedded. The register
asks how much recognition is left after that, and names two tools: probes of
famous characters, and a comparison of vectors made with and without names.

What can and cannot be done here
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
      versions). This script shows on the stored vectors how many nearest
      parts change when the vectors are rounded in that way.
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

Usage:  python code/case_studies/rq32_canon_leakage.py
"""
from __future__ import annotations

SLUG = "rq32-canon-leakage"


def main():
    raise SystemExit("rules written; the tests are added in the next commit")


if __name__ == "__main__":
    main()
