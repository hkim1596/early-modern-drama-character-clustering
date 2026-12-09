"""Which attributes of a person does the speech space encode?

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

Use RQ28 rank and the existing gender rule. Age requires an explicit child/youth
or elder marker in a role's own description; occupation requires an explicit
military, religious, learned/professional, or artisan/trading designation.
Leave ambiguous and absent attributes unclassified. Test each attribute against
categorical cluster membership using normalized mutual information, never the
numeric order of cluster IDs. Compare with 499 within-play shuffles and disclose
the spread across 100 half-samples of plays without replacement. Require at
least two classes with ten parts and ten informative plays. Use Holm's .05 cutoff
across four attributes. Strong if at least three tests pass in all four samples;
promising if at least one passes in all four; weak if testable but none does;
not yet testable if no attribute meets coverage.
"""
