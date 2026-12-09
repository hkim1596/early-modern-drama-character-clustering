"""RQ46. Fixed rules for exact verbal tags and repetition with a change.

In the modernized text of each clustered role, lowercase alphabetic words
and count consecutive four-word sequences within an individual speech.
Exact score: occurrences beyond the first of each sequence divided by all
four-word windows. Variation score: share of distinct four-word sequences
with a different third word attested after the same first two and before the
same fourth word. Count each sequence once. Relate scores to centroid
similarity using effects within play, controlling log length and the other
score. Bootstrap whole plays for 95% intervals (1,000 draws, seed 46).
Compare comic and other plays and show cluster means with sample sizes.
Check Nym and Touchstone (literal phrases are illustrative). Repeat excluding
prefix-affected roles, affected texts and non-English texts. Promising only
if an exact effect keeps its direction away from zero across the main and
strict checks. These repeated sequences include ordinary syntax.
"""
