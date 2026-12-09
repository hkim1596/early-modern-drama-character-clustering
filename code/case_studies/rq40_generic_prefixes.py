"""Are characters with generic speech prefixes more typical?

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

Use actual printed prefix spellings in the published speaker map. A strict
positive has an expanded occupational, kinship, social or functional role noun
and optional numerals or modifiers, with no conflicting full prefix. Compare
against speakers bearing an unabbreviated prefix matching a proper character
name. Leave ambiguous and short forms unknown. Within log-word length fifths
and broad genre, subtract cell means from centroid similarity. Compare the two
kinds inside plays (499 shuffles) and report decade shares among classified
parts, using first performance and the play as unit. Report the early/late
difference before/after 1600 and a 95% whole-play bootstrap interval within
each period. Require ten mixed plays. Strong for a positive typicality result
(p < .05) in all samples and a stable nonzero date difference; promising for
the reproducible positive typicality result alone, otherwise weak if testable.
"""
