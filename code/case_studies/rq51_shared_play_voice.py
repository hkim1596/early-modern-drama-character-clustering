"""RQ51. Does play adjustment remove a shared style of characterization?

Fixed before inspection of the new results, 9 December 2026.
For each play with four or more clustered parts and at least one comparison
play by the same named author in the same decade, calculate mean within-play
raw cosine minus mean cross-play cosine. Match candidate peers to the lengths
of the parts they replace within a factor of two. Weight plays equally.
Repeat in adjusted space and after excluding flagged parts, flagged plays and
other-language plays. Show by decade and author; contrast Lyly and Shakespeare
before 1600 with contemporaries, without treating co-authorship as sole authorship.
Bootstrap plays, separately within decade, 2,000 times. A positive raw excess
with a 95% interval excluding zero across the exclusions and a smaller adjusted
excess rates promising. Other measured outcomes rate weak. A shared statistical
signature alone cannot establish deliberate imitation among a play's characters.
"""
