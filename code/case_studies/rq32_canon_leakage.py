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
  4. The control that needs the model (not run; rules fixed now).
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

Usage:  python code/case_studies/rq32_canon_leakage.py
"""
from __future__ import annotations

SLUG = "rq32-canon-leakage"


def main():
    raise SystemExit("rules written; the tests are added in the next commit")


if __name__ == "__main__":
    main()
