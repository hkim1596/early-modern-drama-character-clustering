"""RQ49. Do two authors sustain the voice of the same character?

Fixed before inspection of the new results, 9 December 2026.
Use Henry VIII as a bounded test if acts and scenes and a published division
of hands can be aligned to the corpus. Remove speeches with ambiguous attribution.
Pool each part's speeches by attributed hand. Compare profiles of common function
words for same-person pairs with every other eligible part in the other hand,
in both directions. Each sample needs 150 words; repeat at 100 and 250.
Show results excluding prefix-flagged parts, flagged plays, and other-language plays.
Use no whole-part site vector to stand for a single hand. One play can yield a
promising case if at least four parts qualify and over half of same-person matches
rank in the top half in both directions at 150 and 250 words; otherwise weak.
If attribution or fewer than two comparable parts are available, not yet testable.
The register and published methodological cautions were seen before fixing these rules.
"""
