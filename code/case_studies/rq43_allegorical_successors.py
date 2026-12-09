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

from functools import lru_cache
import numpy as np
import pandas as pd

import common as C
import role_evidence as R
from rq40_generic_prefixes import prefix_kind

# Source inventory made from the printed field before looking up any neighbours.
# A number alone, a contested identification and non-speaking figures do not
# license classifying anyone else in the play. Numbers are Wiggins entry IDs.
SOURCES = [
    (2, "I", 2, "Merry Report"),
    (60, "I", 60, "Common People"),
    (79, "I", 78, "Truth|Free Speech"),
    (184, "I", 188, "Missa|Knowledge"),
    (249, "I", 261, "Grace|Virtue|Nature"),
    (273, "I", 292, "Death"),
    (284, "I", 306, "Thanatus|Psyche|Ecclesia|Africus|Europaeus"),
    (438, "I", 464, "Fortune"),
    (486, "II", 54, "Conditions"),
    (576, "II", 129, "Idleness"),
    (578, "II", 133, "Deep Desire"),
    (666, "II", 233, "Madness"),
    (702, "II", 271, "Desire"),
    (783, "II", 370, "Revenge"),
    (811, "II", 429, "Fame|Death"),
    (839, "II", 489, "Truth|Poetry|Report"),
    (849, "III", 23, "Devastation"),
    (884, "III", 83, "Comedy|Envy"),
    (930, "III", 187, "Honesty"),
    (1224, "IV", 186, "Nature"),
    (1270, "IV", 266, "Revenge"),
    (1296, "IV", 313, "Livor"),
    (1526, "V", 358, "Night"),
    (1534, "V", 382, "Fame"),
    (1601, "VI", 31, "Ponophilus|Anchinoeus"),
    (1630, "VI", 112, "Fortune"),
    (1631, "VI", 116, "Time"),
    (1645, "VI", 160, "Earth"),
    (1650, "VI", 181, "Night"),
    (1654, "VI", 197, "Time"),
    (1699, "VI", 281, "Honour"),
    (1730, "VI", 362, "Time"),
    (1762, "VI", 427, "Nature"),
    (1771, "VI", 453, "Cam"),
    (1810, "VI", 552, "Iniquity"),
    (1823, "VII", 21, "Nemesis"),
    (1977, "VII", 326, "Time"),
    (2393, "IX", 88, "Peace"),
]


def main():
    t, spaces, _ = R.corpus()
    t = t.copy()
    full = C.read_table()
    t["entry"] = pd.to_numeric(full.brit_drama_number, errors="coerce").reindex(t.index)
    source = {
        (n, name.upper()): f"{vol}, p. {page}" for n, vol, page, forms in SOURCES for name in forms.split("|")
    }
    t["citation"] = [source.get((n, str(name).upper())) for n, name in zip(t.entry, t.normalized_name)]
    t = t[t.role_line.notna() & t.perf.notna()].copy()
    t["fifth"] = pd.qcut(t.n_words, 5, labels=False, duplicates="drop")
    t["named"] = [prefix_kind(r, n) == "proper name" for r, n in zip(t.raw_names, t.normalized_name)]
    t["human"] = t["rank"].notna() | t.own.str.contains(
        r"\b(?:daughter|son|wife|husband|brother|sister|mother|father|widow|friend)\b"
    )
    t["nonallegorical"] = (
        t.citation.isna()
        & t.named
        & t.human
        & ~(t.own + " " + t.normalized_name.str.lower()).str.contains(
            r"\b(?:god|goddess|ghost|spirit|personification|allegory|allegorical)\b"
        )
    )
    matrix = spaces["adj"]
    results = []
    retrieved = []
    for sample, d in R.samples(t).items():
        pool = d[d.nonallegorical].sort_values("character_id")
        sources = d[d.citation.notna()].sort_values("character_id")
        rng = np.random.default_rng(43)
        records = []

        @lru_cache(maxsize=None)
        def best(idx, decade):
            anchor = d.loc[idx]
            eligible = pool[(pool.decade == decade) & (pool.perf > anchor.perf) & (pool.TCP != anchor.TCP)]
            if eligible.empty:
                return None
            scores = matrix[eligible.index] @ matrix[idx]
            k = int(scores.argmax())
            return int(eligible.index[k]), float(scores[k])

        for a in sources.itertuples():
            controls = pool[(pool.decade == a.decade) & (pool.fifth == a.fifth) & (pool.TCP != a.TCP)]
            drawn = rng.choice(controls.index, 100, replace=True) if len(controls) else []
            obs = []
            comparators = []
            for dec in sorted(pool.decade.unique()):
                if dec <= a.decade:
                    continue
                b = best(a.Index, dec)
                if b is None:
                    continue
                target = d.loc[b[0]]
                retrieved.append(
                    {
                        "Sample": sample,
                        "Source": a.character_id,
                        "Source play": a.TCP,
                        "Wiggins": a.citation,
                        "Source year": a.perf,
                        "Entry": a.entry,
                        "Later decade": int(dec),
                        "Target": target.character_id,
                        "Target year": target.perf,
                        "Cosine": b[1],
                        "Control pool": len(controls),
                    }
                )
                if len(drawn):
                    ctr = [best(int(i), dec) for i in drawn]
                    if all(c is not None for c in ctr):
                        obs.append(b[1])
                        comparators.append([c[1] for c in ctr])
            if obs:
                records.append((a.TCP, np.mean(obs), np.mean(comparators, axis=0)))
        groups = sorted(set(x[0] for x in records))
        row = {
            "Sample": sample,
            "Sources": len(sources),
            "Source plays": sources.TCP.nunique(),
            "Named candidates": len(pool),
            "Matched source plays": len(groups),
        }
        if groups:
            observed = np.mean([np.mean([s for p, s, ctrl in records if p == g]) for g in groups])
            null = np.mean(
                [np.mean([ctrl for p, s, ctrl in records if p == g], axis=0) for g in groups], axis=0
            )
            row.update(
                {
                    "Source mean": observed,
                    "Control mean": null.mean(),
                    "Control low": np.quantile(null, 0.025),
                    "Control high": np.quantile(null, 0.975),
                }
            )
        results.append(row)
    data = pd.DataFrame(results).reindex(
        columns=[
            "Sample",
            "Sources",
            "Source plays",
            "Named candidates",
            "Matched source plays",
            "Source mean",
            "Control mean",
            "Control low",
            "Control high",
        ]
    )
    matches = pd.DataFrame(retrieved)
    first = data.iloc[0]
    rating = (
        "not yet testable"
        if first["Matched source plays"] < 5
        else "promising"
        if ((data["Matched source plays"] >= 5) & (data["Source mean"] > data["Control high"])).all()
        else "weak"
    )
    finding = (
        f"The linked catalogue entries yield {int(first.Sources)} allegorical parts in {int(first['Source plays'])} plays. "
        f"{int(first['Matched source plays'])} plays contribute to the length- and decade-matched comparison."
    )
    if pd.notna(first["Control low"]):
        finding += (
            f" Mean similarity is {first['Source mean']:.3f}; matched controls span "
            f"{first['Control low']:.3f}–{first['Control high']:.3f}."
        )
    ex = []
    for cid in ["A04942::REVENGE", "A07859::ENVY", "A11954.14::TIME"]:
        z = (
            matches[(matches.Sample == "All eligible parts") & (matches.Source == cid)]
            if len(matches)
            else pd.DataFrame()
        )
        if len(z):
            x = z.iloc[0]
            ex.append(
                f"<p>{C.who(t, cid)} (Wiggins {x.Wiggins}) has its nearest eligible later neighbour in the {x['Later decade']}s "
                f"in {C.who(t, x.Target)} (cosine {x.Cosine:.3f}).</p>"
            )
    fig = C.interval_svg(
        data.Sample.tolist(),
        data["Source mean"].tolist(),
        data["Control low"].tolist(),
        data["Control high"].tolist(),
        fmt="{:.3f}",
        left=225,
        xlab="Nearest later cosine",
    )
    ex.insert(
        0,
        R.speech_example(
            t,
            "A04942::REVENGE",
            "And serve for Chorus in this tragedy.",
            "Revenge asks Andrea’s ghost to watch his revenge unfold and names their office as spectators. That position in the action helps explain why a shared theme alone gives an incomplete reading of a later near neighbour.",
        ),
    )
    ex.append(
        "<p><b>Classification check.</b> After initial retrieval, a ghost with a human proper name exposed a limitation of the role-line filter. The named human pool now also excludes supernatural words in the normalized name. All comparisons were repeated.</p>"
    )
    R.finish(
        43,
        "rq43-allegorical-successors",
        "Do later named characters occupy the speech regions of allegorical roles?",
        (rating, finding),
        "Wiggins restricts his heading to “explicitly personified abstractions” (<i>British Drama</i>, I, p. xxviii). "
        "He marks Revenge as an allegorical chorus in <i>The Spanish Tragedy</i> (II, p. 370). Doran traces the dramatic uses of the Good and Evil Angels "
        "in <i>Endeavors of Art</i>, pp. 254–56. Later neighbours provide a starting point for testing a specific historical link.",
        "The digital Roles column omits the Allegorical Roles field. The script therefore records a partial, separately transcribed inventory of printed "
        f"identifications from {len(SOURCES)} catalogue entries. An anchor needs an exact entry and part-name match, an individual role line and a performance date. "
        "In each strictly later decade we take the closest human role with an identified personal-name prefix and explicit rank or relationship. "
        "Comparisons draw 100 controls from such human roles in the anchor’s decade and word-count fifth, excluding its play. The same later decades "
        "are used for both, and each source play has equal weight. The table gives the middle 95% of the control draws.",
        "<p>Each point shows the allegorical sources’ mean. The line gives the middle 95% of the matched human-control draws.</p>"
        + fig,
        R.frame(data, list(data.columns)),
        "".join(ex),
        "The inventory omits many plays whose catalogue entry gives only a count. The conservative named-character rule excludes abbreviated prefixes "
        "and names outside its list. A nearest part is always returned when a later decade contains a candidate. Shared speech by itself identifies no line of transmission.",
        pd.concat(
            [data.assign(Analysis="comparison"), matches.assign(Analysis="retrieval")], ignore_index=True
        ),
        [
            ("Coverage", f"{int(first['Matched source plays'])} source plays have suitable controls."),
            (
                "Observed similarity",
                f"{first['Source mean']:.3f}; the middle 95% of matched draws runs from {first['Control low']:.3f} to {first['Control high']:.3f}.",
            ),
            (
                "Interpretation",
                "A later neighbour can be read in context. Evidence for transmission requires an independent connection between the plays.",
            ),
        ],
    )


if __name__ == "__main__":
    main()
