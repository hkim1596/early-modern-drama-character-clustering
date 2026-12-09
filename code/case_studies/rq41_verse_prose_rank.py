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

from collections import Counter, defaultdict
from functools import lru_cache
import re

from lxml import etree
import numpy as np
import pandas as pd

import common as C
import playorder
import role_evidence as R


def local(tag):
    return tag.rsplit("}", 1)[-1].lower() if isinstance(tag, str) else ""


def body_text(node):
    parts = [node.text or ""]
    for child in node:
        if local(child.tag) not in {"speaker", "stage", "note", "fw", "head"}:
            parts.append(body_text(child))
        parts.append(child.tail or "")
    return "".join(parts)


@lru_cache(maxsize=1)
def audit():
    t, _, _ = R.corpus()
    results, examples = [], []
    for tcp, rows in t.groupby("TCP", sort=True):
        aliases = defaultdict(set)
        for r in rows.itertuples():
            for alias in str(r.raw_names).split(" | "):
                aliases[" ".join(alias.split())].add(r.character_id)
        path = playorder.XML_DIR / (tcp + ".xml")
        root = etree.parse(str(path), etree.XMLParser(recover=True, huge_tree=True))
        by_part = defaultdict(Counter)
        for sp in root.xpath("//*[local-name()='sp' or local-name()='SP']"):
            heads = [n for n in sp if local(n.tag) == "speaker"]
            if not heads:
                continue
            who = " ".join("".join(heads[0].itertext()).split())
            ids = aliases.get(who, set())
            if len(ids) != 1:
                continue
            cid = next(iter(ids))
            nodes = [
                n
                for n in sp.iterdescendants()
                if local(n.tag) in {"l", "p"}
                and not any(
                    local(a.tag) in {"stage", "note", "l", "p", "speaker"}
                    for a in n.iterancestors()
                    if a is not sp and sp in a.iterancestors()
                )
            ]
            for n in nodes:
                line = " ".join(body_text(n).split())
                wc = len(re.findall(r"\b[\w'’]+\b", line))
                if not wc:
                    continue
                tag = local(n.tag)
                by_part[cid][tag] += wc
                if tag == "p":
                    by_part[cid]["paragraphs"] += 1
                    if wc <= 12:
                        by_part[cid]["short paragraphs"] += 1
                    lb = any(local(d.tag) == "lb" for d in n.iterdescendants())
                    if lb:
                        by_part[cid]["with line break"] += 1
                    if (lb or 5 <= wc <= 12) and len(line) > 15:
                        examples.append((tcp, cid, lb, line[:150])) if len(examples) < 2 or (
                            examples[-1][0] != tcp and len(examples) < 1000
                        ) else None
        for cid, counter in by_part.items():
            results.append(dict(character_id=cid, **counter))
    cols = ["l", "p", "paragraphs", "short paragraphs", "with line break"]
    df = pd.DataFrame(results).set_index("character_id").reindex(columns=cols).fillna(0)
    return df, examples


def main():
    t, _, _ = R.corpus()
    counts, ex = audit()
    t = t.join(counts, on="character_id")
    summary = []
    cluster_rows = []
    for sample, d in R.samples(t).items():
        totals = d.groupby("TCP")[["l", "p"]].sum()
        eligible = totals[(totals.l >= 100) & (totals.p >= 100)].index
        m = d[d.TCP.isin(eligible) & ((d.l + d.p) >= 50)].copy()
        m["share"] = m.l / (m.l + m.p)
        m["group"] = m["rank"].map({"royal": "High", "noble": "High", "servant": "Low", "commoner": "Low"})
        means = m.dropna(subset=["group", "perf"]).groupby(["TCP", "perf", "group"]).share.mean().unstack()
        means = means.reindex(columns=["High", "Low"]).dropna()
        gaps = (means.High - means.Low).reset_index(name="gap")
        early = gaps.loc[gaps.perf < 1598, "gap"].to_numpy()
        late = gaps.loc[gaps.perf >= 1598, "gap"].to_numpy()
        row = {
            "Sample": sample,
            "Mixed-markup plays": len(eligible),
            "Measured parts": len(m),
            "Paragraphs": int(d.paragraphs.sum()),
            "Short paragraphs": int(d["short paragraphs"].sum()),
            "With line-break tag": int(d["with line break"].sum()),
            "Early mixed-rank plays": len(early),
            "Later mixed-rank plays": len(late),
        }
        if len(early) and len(late):
            rng = np.random.default_rng(41)
            e = rng.choice(early, (1000, len(early)), replace=True).mean(1)
            l = rng.choice(late, (1000, len(late)), replace=True).mean(1)
            changes = e - l
            row.update(
                {
                    "Early gap": early.mean(),
                    "Early low": np.quantile(e, 0.025),
                    "Early high": np.quantile(e, 0.975),
                    "Later gap": late.mean(),
                    "Decline": early.mean() - late.mean(),
                    "Decline low": np.quantile(changes, 0.025),
                    "Decline high": np.quantile(changes, 0.975),
                }
            )
        summary.append(row)
        for k, g in m.groupby("cluster"):
            cluster_rows.append(
                {"Sample": sample, "Cluster": int(k), "Parts": len(g), "Mean line share": g.share.mean()}
            )
    data = pd.DataFrame(summary)
    clusters = pd.DataFrame(cluster_rows)
    primary = data.iloc[0]
    examples = []
    for tcp, cid, lb, txt in ex[:: max(1, len(ex) // 3)][:3]:
        r = t[t.character_id == cid].iloc[0]
        examples.append(
            R.example(
                t,
                r,
                "The XML puts this text in a paragraph"
                + (" containing a line break" if lb else "")
                + ": “"
                + txt
                + "”",
            )
        )
    cm = clusters[clusters.Sample == "All eligible parts"]
    # A positive check on the warning about short paragraphs. Jingle's rhyme is
    # split across three consecutive paragraph elements, with explicit speaker.
    root = etree.parse(str(playorder.XML_DIR / "A02827.xml"))
    groups = [
        [" ".join(body_text(p).split()) for p in sp if local(p.tag) == "p"]
        for sp in root.xpath("//*[local-name()='sp']")
    ]
    assert any(
        g[:3] == ["Sweet Mother. If I were to chuse a Mother,", "Thou and no other", "Should be my Mother."]
        for g in groups
    )
    examples.insert(
        0,
        R.speech_example(
            t,
            "A02827::JINGLE",
            "If I were to choose a Mother, Thou and no other Should be my Mother.",
            "In <i>Apollo Shroving</i>, Jingle addresses Mother Indulgence as he tries to leave Apollo’s apprenticeship. The witness puts his three rhyming lines into three successive paragraph elements. A mechanical prose count would include all three.",
        ),
    )
    R.finish(
        41,
        "rq41-verse-prose-rank",
        "Does the relation between verse, prose and rank weaken after 1598?",
        (
            "not yet testable",
            f"The markup permits a comparison in {int(primary['Early mixed-rank plays'])} earlier and "
            f"{int(primary['Later mixed-rank plays'])} later mixed-rank plays. Paragraph markup alone cannot establish prose.",
        ),
        "Douglas Bruster describes Shakespeare’s “redefinition of prose as a significant element of aristocratic speech” "
        "(“The Politics of Shakespeare’s Prose,” in <i>Rematerializing Shakespeare</i>, p. 96). A period-wide test needs reliable verse and prose assignments across editions.",
        "The numerator counts words in explicit verse-line elements. The denominator adds words in paragraph elements. We use only speeches with an explicit, uniquely mapped "
        "prefix, omit directions and notes, require 100 words in each tag in a play and 50 marked words in a part. Each mixed-rank play contributes the difference between "
        "the mean tagged line share of its high and low parts. Intervals use 1,000 draws of whole plays inside each period. The short-paragraph audit uses twelve words or fewer.",
        "<p>Mean share of explicitly line-tagged words by cluster in the mixed-markup sample.</p>"
        + (
            C.bars_svg([f"Cluster {k}" for k in cm.Cluster], cm["Mean line share"].tolist(), left=120)
            if len(cm)
            else C.bars_svg(
                ["Mixed-markup plays"], [int(primary["Mixed-markup plays"])], fmt="{:.0f}", left=180
            )
        ),
        R.frame(data, list(data.columns)),
        "".join(examples),
        "A short paragraph can hold dialogue in either form. A line-break tag also records physical layout and does not identify meter. "
        "The register’s verse-versus-prose claim needs an independently checked sample of both categories from the two periods. "
        "The cluster averages and rank gaps describe the XML encoding; their uncertainty does not cover error in its interpretation.",
        pd.concat(
            [data.assign(Analysis="markup audit"), clusters.assign(Analysis="cluster means")],
            ignore_index=True,
        ),
        [
            ("Observable quantity", "Words in explicit verse-line and paragraph tags."),
            ("Source check", "Jingle’s rhyming verse is encoded as paragraphs."),
            (
                "Missing evidence",
                "An independent verse/prose classification sampled in both periods. The observed rank gaps concern markup only.",
            ),
        ],
    )


if __name__ == "__main__":
    main()
