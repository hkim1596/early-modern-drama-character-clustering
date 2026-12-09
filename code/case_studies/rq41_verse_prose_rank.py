"""Does verse and prose still follow rank after 1598?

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

Audit TCP verse-line and paragraph markup before inference. Count words in
unambiguously tagged verse lines and paragraphs of explicitly attributed
speeches, excluding stage directions. Inspect short paragraphs for line breaks;
a <p> is a paragraph, never automatic evidence of prose. Report per-text share
and a sample of ambiguous markup. Use both-line-and-paragraph texts (at least
100 words of each) and parts with 50 marked words. Contrast royal/noble versus
commoner/servant from RQ28, within plays with both groups; report equally
weighted play-level gaps before 1598 and from 1598, and 95% intervals for their
difference by resampling plays inside period. Report descriptive cluster means.
At least ten mixed plays per period and evidence that the tags separate actual
prose and verse reliably in both periods are needed for a substantive rating.
Without that validation report not yet testable, retaining the markup audit.
If validated: strong when both the positive early gap and its decline exclude
zero in all samples, promising for the first condition alone, otherwise weak.
"""
