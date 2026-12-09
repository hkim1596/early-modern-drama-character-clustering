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

import numpy as np
import pandas as pd

import common as C
import role_evidence as R


def measure(d, field):
    d = d.dropna(subset=[field])
    y, labels = pd.factorize(d[field], sort=True)
    counts = np.bincount(y)
    groups = list(d.groupby("TCP", sort=True).indices.values())
    mixed = sum(len(set(y[i])) > 1 for i in groups)
    result = {"Attribute": field, "Parts": len(d), "Mixed plays": mixed}
    if sum(counts >= 10) < 2 or mixed < 10:
        return result
    rng = np.random.default_rng(38)
    k = d.cluster.to_numpy(int)
    obs = C.nmi(y, k)
    shuffled = np.empty_like(y)
    null = []
    for _ in range(499):
        for idx in groups:
            shuffled[idx] = rng.permutation(y[idx])
        null.append(C.nmi(shuffled, k))
    half = []
    for _ in range(100):
        idx = np.concatenate([groups[i] for i in rng.choice(len(groups), len(groups) // 2, replace=False)])
        half.append(C.nmi(y[idx], k[idx]))
    lo, hi = np.quantile(half, [0.025, 0.975])
    return dict(
        result,
        NMI=obs,
        **{
            "Shuffle mean": np.mean(null),
            "p": C.two_sided_p(obs, null),
            "Half-sample low": lo,
            "Half-sample high": hi,
        },
    )


def main():
    t, _, _ = R.corpus()
    attrs = ["rank", "occupation", "age", "gender"]
    results = []
    for sample, d in R.samples(t).items():
        rows = [measure(d, a) for a in attrs]
        for row, adj in zip(rows, R.holm([r.get("p", np.nan) for r in rows])):
            results.append(dict(row, Sample=sample, **{"Adjusted p": adj}))
    data = pd.DataFrame(results)
    primary = data.iloc[:4]
    consistent = [
        a
        for a, g in data.groupby("Attribute")
        if (g["Adjusted p"] < 0.05).all() and (g["NMI"] > g["Shuffle mean"]).all()
    ]
    verdict = (
        "strong"
        if len(consistent) >= 3
        else "promising"
        if consistent
        else "weak"
        if data.p.notna().any()
        else "not yet testable"
    )
    finding = (
        "The following catalogue attributes share more information with the clusters than expected "
        "when the labels are shuffled inside plays in every check: " + ", ".join(consistent) + "."
        if consistent
        else "No attribute showed a reproducible excess over its within-play comparison."
    )
    finding += (
        f" The primary normalized associations range from {primary.NMI.min():.3f} to {primary.NMI.max():.3f}."
    )
    fig = C.bars_svg(
        primary.Attribute.tolist(), (primary.NMI - primary["Shuffle mean"]).tolist(), fmt="{:.3f}", left=135
    )
    ex = []
    for f in attrs:
        rows = t[t[f].notna()].sort_values("character_id")
        if len(rows):
            r = rows.iloc[len(rows) // 2]
            ex.append(R.example(t, r, f"The rule assigns {r[f]} for {f}. Catalogue entry: {r.role_line}"))
    ex.insert(
        0,
        R.speech_example(
            t,
            "A03181::DICK",
            "And making of snow bails and throwing the same",
            "Heywood’s boy petitions Jupiter for snow. His idea of good weather is an opportunity for play. Wiggins calls him a little boy, giving an explicit age label.",
        ),
    )
    ex.insert(
        1,
        R.speech_example(
            t,
            "A11954.13::MALVOLIO",
            "I marvel your Ladyship takes delight in such a barren rascal:",
            "Olivia’s steward rebukes her for indulging Feste. His household position is explicit in the catalogue, even as the speech claims authority over another servant.",
        ),
    )
    ex.append(
        "<p><b>Classification check.</b> After the first run, checking labels exposed uncertain age phrases and OCR text from the next role. These were removed from the new age and occupation rules. The tests and thresholds were retained.</p>"
    )
    R.finish(
        38,
        "rq38-attributes-of-a-person",
        "Which attributes of a person does the speech space encode?",
        (verdict, finding),
        "Wiggins lists “age, occupation, relationships with other roles, and gender” "
        "(<i>British Drama</i>, I, p. xxvii). Doran cites Thomas Wilson’s account of expectations for the soldier "
        "and the scholar (<i>Endeavors of Art</i>, p. 220). Can a catalogue description be read from a group of speeches?",
        "Each attribute is tested separately. Age requires an explicit youth or elder term. Occupation covers four named "
        "fields. Rank and gender use the published rules. Normalized mutual information (NMI) measures the association "
        "between two sets of labels from zero to one. Cluster numbers have no numerical order. We shuffle attributes 499 "
        "times within plays, adjust the four p values by Holm’s rule, and draw half of the plays 100 times without replacement.",
        "<p>Observed normalized mutual information above the within-play shuffle mean.</p>" + fig,
        R.frame(
            data,
            [
                "Sample",
                "Attribute",
                "Parts",
                "Mixed plays",
                "NMI",
                "Shuffle mean",
                "Adjusted p",
                "Half-sample low",
                "Half-sample high",
            ],
        ),
        "".join(ex),
        "Unknown ages and occupations are common. The findings concern the roles described by these terms. "
        "The half-sample interval shows variation across sets of plays, and the measures do not apportion independent effects "
        "of attributes that can occur together.",
        data,
        [
            ("Question tested", "Is the association greater than expected within plays?"),
            (
                "Multiplicity and sensitivity",
                f"{len(consistent)} of four attributes pass Holm’s cutoff in all four samples.",
            ),
            (
                "Scope",
                "The result concerns association for labelled roles. It does not show that the four traits explain independent portions of speech variation.",
            ),
        ],
    )


if __name__ == "__main__":
    main()
