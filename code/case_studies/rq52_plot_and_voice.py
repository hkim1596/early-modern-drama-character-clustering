"""RQ52. Do the most distinctive voices matter least to a plot summary?

Fixed before inspection of the new results, 9 December 2026.
Count whole-word mentions in each available Wiggins plot summary for clustered
parts with an unambiguous proper-name token. Drop titles, generic roles and
tokens shared by members of a cast. Retain measured zero counts. Relate
distinctiveness (negative centroid similarity) to mentions by within-play
Spearman correlation, recording the same relationship with words spoken and
the partial rank correlation controlling for word count. Each play needs five
eligible names and variation. Give plays equal weight; bootstrap plays 2,000
times. Inspect King John / Constance as a source-nominated example. Report
coverage, OCR/name limitations and runs without flagged parts, flagged plays
and other-language texts. Promising if the adjusted mean is negative with a
95% interval excluding zero across exclusions; weak otherwise, not yet
testable if fewer than ten plays qualify. Mentions measure catalogue coverage.
"""
