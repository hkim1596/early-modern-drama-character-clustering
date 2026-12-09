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

import numpy as np
import pandas as pd

import common as C
import role_evidence as R


def measure(d, dist):
    usable = d.dropna(subset=["age", "rank"])
    rng = np.random.default_rng(42)
    plays = []
    witnesses = []
    for tcp, g in usable.groupby("TCP", sort=True):
        left, right = np.triu_indices(len(g), 1)
        age = g.age.to_numpy()
        rank = g["rank"].to_numpy()
        same = (age[left] == age[right]) & (rank[left] == rank[right])
        if not same.any() or same.all():
            continue
        labels = g.cluster.to_numpy(int)

        def gap(c):
            ds = dist[c[left], c[right]]
            return ds[same].mean() - ds[~same].mean()

        obs = gap(labels)
        null = np.array([gap(rng.permutation(labels)) for _ in range(499)])
        plays.append((int(same.sum()), int((~same).sum()), obs, null))
        j = np.flatnonzero(same)[0]
        witnesses.append((g.iloc[left[j]], g.iloc[right[j]]))
    row = {
        "Age and rank known": len(usable),
        "Mixed plays": len(plays),
        "Matched pairs": sum(x[0] for x in plays),
        "Other pairs": sum(x[1] for x in plays),
    }
    if plays:
        observed = np.mean([x[2] for x in plays])
        null = np.mean([x[3] for x in plays], axis=0)
        row.update(
            {
                "Distance gap": observed,
                "Shuffle mean": null.mean(),
                "p": C.two_sided_p(observed, null) if len(plays) >= 10 else np.nan,
            }
        )
    return row, witnesses


def main():
    t, spaces, _ = R.corpus()
    dist = 1.0 - spaces["centroids"] @ spaces["centroids"].T
    rows = []
    examples = []
    for label, d in R.samples(t).items():
        row, pairs = measure(d, dist)
        rows.append(dict(row, Sample=label))
        if label == "All eligible parts":
            for a, b in pairs[:3]:
                examples.append(
                    f"<p>{C.who(t, a.character_id)} and {C.who(t, b.character_id)} both receive "
                    f"the labels {R.display(a.age)} and {R.display(a['rank'])}. Their cluster centres are "
                    f"{dist[a.cluster, b.cluster]:.3f} apart in cosine distance.</p>"
                )
    data = pd.DataFrame(rows).reindex(
        columns=[
            "Sample",
            "Age and rank known",
            "Mixed plays",
            "Matched pairs",
            "Other pairs",
            "Distance gap",
            "Shuffle mean",
            "p",
        ]
    )
    enough = data["Mixed plays"] >= 10
    positive = (data["Distance gap"] > data["Shuffle mean"]) & (data["Distance gap"] > 0) & (data.p < 0.05)
    rating = (
        "not yet testable"
        if not enough.iloc[0]
        else "strong"
        if (enough & positive).all()
        else "promising"
        if positive.iloc[0]
        else "weak"
    )
    r = data.iloc[0]
    finding = f"The catalogue supplies {r['Matched pairs']} same-age, same-rank pairs in {r['Mixed plays']} plays with a comparison pair."
    examples.insert(
        0,
        R.speech_example(
            t,
            "A00960::BRISAC",
            "to join Our ancient families, and make them one,",
            "Brisac welcomes a marriage alliance. His brother Miramont objects to his treatment of the elder son. The catalogue rules assign both brothers to the same older gentry group.",
        ),
    )
    examples.insert(
        1,
        R.speech_example(
            t,
            "A00960::MIRAMONT",
            "though you be My brother and from one blood sprung,",
            "Miramont invokes their common blood as grounds for a rebuke. The phrase supplies a point of difference more precise than the distance between the two cluster centres.",
        ),
    )
    if r["Distance gap"] < 0:
        finding += f" Their cluster centres are closer by {abs(r['Distance gap']):.3f} on average, the reverse of the predicted direction."
    examples.append(
        "<p><b>Classification check.</b> The age labels incorporate the RQ38 check after its first run, excluding uncertain age phrases. All comparisons use the revised classifications.</p>"
    )
    R.finish(
        42,
        "rq42-contrasting-pairs",
        "Do plays contrast characters of the same age and rank?",
        (rating, finding),
        "Doran quotes Maurice Kyffin’s introduction to Terence’s <i>Andria</i>: Simo is “hot and testy” and Chremes “mild and moderate” "
        "(<i>Endeavors of Art</i>, p. 225). The question is whether this pattern of contrast appears across plays.",
        "A play must supply two characters with the same coded age and rank, and a comparison pair differing on at least one. "
        "Each play contributes one mean difference. Larger positive values mean greater distance for the matched pair. "
        "The comparison shuffles cluster assignments within each play 499 times. Ten informative plays are required for a p value.",
        "<p>Plays supplying both kinds of pair under each exclusion.</p>"
        + C.bars_svg(data.Sample.tolist(), data["Mixed plays"].tolist(), fmt="{:.0f}", left=230),
        R.frame(data, list(data.columns)),
        "".join(examples) or "<p>No eligible example pair was recovered.</p>",
        "Explicit age words describe a selective set of roles, and cluster centres summarize whole parts. Contrasting natures in a particular scene may be expressed through action or a short exchange.",
        data,
        [
            ("Eligible plays", str(r["Mixed plays"])),
            ("Predicted direction", "A positive gap would indicate contrast."),
            (
                "Observed direction",
                f"The primary gap is {r['Distance gap']:+.3f} (p = {r.p:.3f}); the pairs are closer than their comparison pairs."
                if r["Distance gap"] < 0
                else f"Measured gap {r['Distance gap']:+.3f}.",
            ),
        ],
    )


if __name__ == "__main__":
    main()
