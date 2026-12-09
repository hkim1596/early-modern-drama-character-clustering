"""Do personified abstractions hand their speech regions on to named characters?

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

Select clustered roles assigned to the catalogue's Allegorical Roles category
by the existing role join. For each find its nearest strictly later eligible
proper-named part in each later first-performance decade, excluding its own
play, other allegorical roles, unmatched roles and role-noun prefixes. Use
the site's adjusted cosine and deterministic ID tiebreaks. A control anchor
is sampled from a nonallegorical part in the same first-performance decade
and same length fifth (exclude its own play); take its nearest later named
part under the same rule. Compare mean similarity, average by source play,
over 100 draws; report the control range. Dates must order both members.
The nearest candidate in every decade is descriptive evidence only. Require
five source plays with comparable controls. Promising if excess is positive
above the 97.5th percentile of the control distribution in all samples;
otherwise weak when measurable, not yet testable below coverage. No strong
rating from similarity alone: historical transmission requires other evidence.
"""
