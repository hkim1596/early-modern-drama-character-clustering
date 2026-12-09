"""Do the period's own role labels match the clusters?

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

Use explicit vice, clown, fool, parasite, and servant in the role's own catalogue
entry. Exclude other people's descriptions and make the servant rule that of RQ28.
Within matched entries, test each label's concentration (probability that two
labelled parts from different plays share a cluster) against redistributing the
labels within each play 499 times. At least ten parts, five plays. Correct five
tests by Holm. For Vice before 1590, identify its modal cluster only if at least
five parts in three plays qualify; count occupants by label in that region
from 1590 onward. If that gate fails report why historical continuation cannot
be tested. A source label is the catalogue's, unless an original witness is
identified. Strong requires at least two significant reproducible labels and a
measurable Vice transition; promising at least one significant reproducible
label; weak if tested but neither; not yet testable if none can be tested.
"""

import re
import numpy as np
import pandas as pd

import common as C
import role_evidence as R
from rq28_service_and_genre import servant_rule

LABELS = ["vice", "clown", "fool", "parasite", "servant"]


def measure(d, label):
    flag = d[label].to_numpy(bool)
    groups = list(d.groupby("TCP", sort=True).indices.values())
    cl = d.cluster.to_numpy(int)
    n = flag.sum()
    counts = np.array([flag[i].sum() for i in groups])
    den = n * n - counts @ counts
    row = {"Label": label, "Parts": int(n), "Plays": int((counts > 0).sum())}
    if n < 10 or row["Plays"] < 5 or not den:
        return row
    pid = pd.factorize(d.TCP, sort=True)[0]

    def same(mask):
        total = np.bincount(cl[mask], minlength=25)
        local = np.bincount((pid * 25 + cl)[mask], minlength=len(groups) * 25)
        return (total @ total - local @ local) / den

    rng = np.random.default_rng(39)
    obs = same(flag)
    null = []
    for _ in range(499):
        randomized = np.zeros(len(flag), dtype=bool)
        for i, n_i in zip(groups, counts):
            if n_i:
                randomized[rng.choice(i, n_i, replace=False)] = True
        null.append(same(randomized))
    return dict(row, Agreement=obs, **{"Shuffle mean": np.mean(null), "p": C.two_sided_p(obs, null)})


def main():
    t, _, names = R.corpus()
    t = t[t.role_line.notna()].copy()
    for term in LABELS[:-1]:
        pattern = (
            r"\bvice\b(?![-‐‑– ](?:admiral|chancellor|regent|president|captain))"
            if term == "vice"
            else r"\b" + term + r"\b"
        )
        t[term] = t.own.str.contains(pattern, regex=True)
    t["servant"] = [bool(servant_rule(line, n)) for line, n in zip(t.role_line, t.normalized_name)]
    rows, transitions, examples = [], [], []
    for sample, d in R.samples(t).items():
        measures = [measure(d, k) for k in LABELS]
        for row, adj in zip(measures, R.holm([r.get("p", np.nan) for r in measures])):
            rows.append(dict(row, Sample=sample, **{"Adjusted p": adj}))
        early = d[d.vice & (d.perf < 1590)]
        k = int(early.cluster.mode().min()) if len(early) >= 5 and early.TCP.nunique() >= 3 else None
        later = d[(d.perf >= 1590) & (d.cluster == k)]
        transitions.append(
            {
                "Sample": sample,
                "Early Vices": len(early),
                "Early plays": early.TCP.nunique(),
                "Modal cluster": k,
                "Later matched roles": len(later) if k is not None else np.nan,
                **{a: int(later[a].sum()) if k is not None else np.nan for a in LABELS},
            }
        )
        if not examples:
            for a in LABELS:
                q = d[d[a]].sort_values("character_id")
                if len(q):
                    r = q.iloc[len(q) // 2]
                    examples.append(R.example(t, r, f"Label: {a}. Catalogue entry: {r.role_line}"))
    data = pd.DataFrame(rows)
    trans = pd.DataFrame(transitions)
    stable = [
        a
        for a, g in data.groupby("Label")
        if (g["Adjusted p"] < 0.05).all() and (g.Agreement > g["Shuffle mean"]).all()
    ]
    rating = (
        "strong"
        if len(stable) >= 2 and trans["Modal cluster"].notna().all()
        else "promising"
        if stable
        else "weak"
        if data.p.notna().any()
        else "not yet testable"
    )
    signal = (
        "Concentration recurs in every check for " + ", ".join(stable) + "."
        if stable
        else "No tested label showed concentration in every check."
    )
    early_note = (
        "The early Vice group meets the threshold in every sample."
        if trans["Modal cluster"].notna().all()
        else "The early Vice group falls below the threshold in at least one sample."
    )
    main_rows = data.iloc[:5]
    examples.insert(
        0,
        R.speech_example(
            t,
            "A01353::NICHOL NEWFANGLE",
            "Is there never a knave her will keep the Devil company?",
            "In <i>Like Will to Like</i>, Lucifer’s godson calls for a companion for the devil. Wiggins identifies him as the Vice.",
        ),
    )
    examples.insert(
        1,
        R.speech_example(
            t,
            "A11954.13::FESTE",
            "those that are fools, let them use their talents.",
            "Olivia’s jester defends the uses of folly. The catalogue calls him a fool; the word wit alone would not put him in that category.",
        ),
    )
    examples.insert(
        0,
        R.speech_example(
            t,
            "A11954.10::TOUCHSTONE",
            "In respect that it is solitary, I Like it very well:",
            "Rosalind’s travelling companion turns an account of country life into an exercise in contradicting himself. The catalogue explicitly labels him a court clown.",
        ),
    )
    regional = trans.iloc[0]
    if pd.notna(regional["Modal cluster"]):
        early_note += (
            f" Before 1590 the modal cluster is {C.clink(names, int(regional['Modal cluster']))}; from 1590 it contains "
            f"{int(regional['Later matched roles'])} matched parts, including {int(regional['servant'])} labelled servants."
        )
    measurable = main_rows.dropna(subset=["Agreement"]).copy()
    lift = (measurable.Agreement - measurable["Shuffle mean"]) * 100
    examples.append(
        "<p><b>Classification check.</b> After the first run, inspection exposed Vice-Admirals, possessives and OCR text from the next role. The extractor was corrected and every test repeated. The fixed measures and thresholds were retained.</p>"
    )
    R.finish(
        39,
        "rq39-period-role-labels",
        "Do historical role labels match the clusters?",
        (rating, signal + " " + early_note),
        "Wiggins calls Merry Report in Heywood’s <i>Play of the Weather</i> “the vice” (<i>British Drama</i>, I, p. 2). "
        "The word in this entry identifies one function; its presence in later catalogue descriptions is a separate question.",
        "For each explicit label, the measure is the probability that two labelled roles from different plays share a cluster. "
        "In 499 comparisons, each play keeps its number of labelled parts; the labels move among its matched roles. "
        "Holm’s correction covers five tests. A modal early Vice cluster requires five Vices in three plays. If two clusters tie, "
        "the smaller published ID is used. The later counts allow a part to carry more than one label.",
        "<p>Excess chance, in percentage points, that two parts from different plays with the same label share a cluster, relative to the shuffle mean.</p>"
        + C.bars_svg(measurable.Label.tolist(), lift.tolist(), fmt="{:.1f}", left=140),
        R.frame(data, ["Sample", "Label", "Parts", "Plays", "Agreement", "Shuffle mean", "Adjusted p"])
        + "<h3>Vice before 1590 and the later occupants of its region</h3>"
        + R.frame(trans, list(trans.columns)),
        "".join(examples),
        "Wiggins’s descriptions combine documentary evidence with editorial identification. "
        "Concentration measures a shared region of speech. It cannot establish direct historical transmission.",
        pd.concat(
            [data.assign(Analysis="concentration"), trans.assign(Analysis="vice succession")],
            ignore_index=True,
        ),
        [
            ("Reproducible concentration", ", ".join(stable) or "None"),
            ("Early Vice region", early_note),
            (
                "Historical inference",
                "The test asks whether enough early Vice roles can be located to follow their most frequent cluster from 1590 onward. It also asks whether at least two labels each identify parts that cluster together more often than chance predicts across all checks. It does not establish descent from the Vices.",
            ),
        ],
    )


if __name__ == "__main__":
    main()
