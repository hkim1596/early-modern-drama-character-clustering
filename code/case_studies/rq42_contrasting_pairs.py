"""Do plays pair characters of the same rank and age but opposite natures?

Rules fixed 9 December 2026, before computing or inspecting any of these outcomes.
Earlier studies already report associations with gender, rank and service, and
document the coverage and errors in the catalogue and speech maps. Those results
were known. Use the published 25 clusters and the corrected catalogue joins.
Never treat an unmatched or unclassified role as an observed negative unless
the test explicitly defines the comparison that way. Report coverage, examples
and limitations. Every test is repeated with flagged parts removed, with whole
texts affected by a prefix error removed, and without the two partly non-English
texts. Inference keeps the play together or permutes within it. Random seed is
the RQ number. Figures and tables must distinguish an unavailable estimate from
zero. No source metadata is changed.

Use the RQ28 rank and the explicit RQ38 age rule. Among parts with both tags,
compare same-age, same-rank pairs with remaining eligible pairs of their own
play. Distance is cosine distance between their assigned cluster centres in the
published adjusted space. Average pair distances in each group then average the
paired difference over plays. Within each play randomly assign the measured
parts' cluster IDs to its measured roles 499 times. Report all eligible pairs
and number of mixed plays. At least ten mixed plays needed. Strong if positive
and p < .05 in all samples; promising if positive and p < .05 in main only;
weak if measured but not positive/significant; not yet testable below coverage.
Distance measures rhetorical grouping, not the dramatic motive of opposition.
"""
