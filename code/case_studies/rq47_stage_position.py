"""RQ47. Fixed rules for Weimann's stage-position group.

Take Shakespeare's Launce, Speed, Bottom, Juliet's Nurse, Richard of
Gloucester (Richard III), Iago, Lear's Fool, Edmund, Thersites, Falstaff
(both Henry IV plays and Merry Wives), Macbeth's Porter, Hamlet's
gravediggers, and parts explicitly named Clown. Exclude duplicate editions
within work and role by earliest TCP identifier. Compare mean pairwise
adjusted cosine across different plays with 999 random sets: replace each
target within its own play with a distinct non-target matching catalogue
rank (including unknown), choosing randomly among up to five closest in log
words. Count and omit unmatchable targets. Report null range, two-sided
distance-from-null-mean p, and deficits in known rank. Within texts with
marked scenes, measure shares of targets' and comparators' speeches that
close scenes, preserving the same matched design. Repeat after dropping
prefix-affected parts, affected plays, and non-English plays. Promising at
most if greater cohesion survives the strict exclusions and p < .05 in the
main test. Scene closure is a staging clue, not proof of audience address.
"""
