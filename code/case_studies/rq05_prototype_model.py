"""Case study — RQ5: Is the prototype model the right formalization of "archetype"?

Builds docs/case-studies/rq05-prototype-model.html. Read-only with respect to data/.

RQ5 is a framing question. The script tests four things that the three
candidate models predict differently, all in the play-adjusted space:
  1. graded membership: from RQ1 (no gap at cluster borders)
  2. best examples carry the name: characters whom the Wiggins catalogue calls
     by a recovered type word (RQ2: clown, Vice, fool or jester, messenger,
     conjurer etc., pedant) and who sit in that type's main cluster - are they
     above the cluster's median typicality? (binomial test against 50%)
  3. family resemblance: mean similarity of members to their cluster centre
     against mean similarity of members to one another; and the share of
     characters whose nearest neighbour is in the same cluster, by quarter of
     typicality
  4. timelessness (Frye): does any cluster's date distribution differ from the
     corpus's (two-sample Kolmogorov-Smirnov, Bonferroni over 25 clusters)?

Usage:  python code/case_studies/rq05_prototype_model.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.stats import binomtest, ks_2samp

import common as C
from common import esc, tag, who, clink, table

SLUG = "rq05-prototype-model"
TYPES = {   # recovered in RQ2: pattern, main cluster
    "clown": (r"\bclown", 0),
    "Vice": (r"\b(?:the|a) vice\b(?![-\w])", 11),
    "fool or jester": (r"\b(?:fool|jester)\b", 11),
    "messenger (nuntius)": (r"\bmessenger|\bnuntius", 6),
    "conjurer, magician or witch": (r"\bconjur|\bmagician|\bsorcer|\bwitch\b|\bwizard|\benchanter", 20),
    "pedant or schoolmaster": (r"\bpedant|schoolmaster", 7),
}


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    X = sp["adj"][m]
    T["pct"] = T.groupby("cluster").centroid_sim.rank(pct=True)

    rows, held = [], pd.Series(False, index=T.index)
    for k, (p, c) in TYPES.items():
        h = T.role_line.fillna("").str.contains(p, flags=re.I) & (T.cluster == c)
        held |= h
        rows.append((esc(k), clink(names, c), int(h.sum()), f"{T[h].pct.median():.0%}",
                     f"{(T[h].pct > .5).mean():.0%}"))
    above = int((T[held].pct > .5).sum())
    bt = binomtest(above, int(held.sum()), .5)

    G = X @ X.T
    np.fill_diagonal(G, -9)
    nn = G.argmax(1)
    T["nn_same"] = T.cluster.values[nn] == T.cluster.values
    T["q"] = pd.cut(T.pct, [0, .25, .5, .75, 1], labels=["least typical quarter", "second",
                                                         "third", "most typical quarter"])
    qtab = T.groupby("q", observed=True).nn_same.mean()

    lab = T.cluster.values
    cent = sp["centroids"]
    mm, mc = [], []
    for k in range(25):
        V = X[lab == k]
        g = V @ V.T
        n = len(V)
        mm.append((g.sum() - n) / (n * (n - 1)))
        mc.append((V @ cent[k]).mean())

    yrs = T.yg.dropna()
    ks = []
    for k in range(25):
        y = T[T.cluster == k].yg.dropna()
        r = ks_2samp(y, yrs)
        ks.append((k, r.statistic, r.pvalue, float(y.median())))
    ks.sort(key=lambda x: -x[1])
    n_sig = sum(1 for x in ks if x[2] < .05 / 25)
    print(above, held.sum(), bt.pvalue, qtab.to_dict(), np.mean(mm), np.mean(mc), n_sig, ks[:3])

    best = []
    for k, (p, c) in TYPES.items():
        h = T.role_line.fillna("").str.contains(p, flags=re.I) & (T.cluster == c)
        if h.any():
            r = T[h].nlargest(1, "pct").iloc[0]
            best.append((esc(k), who(t, r.character_id), f"{r.pct:.0%}"))

    qfig = C.bars_svg(list(qtab.index.astype(str)), qtab.values.tolist(), fmt="{:.0%}")

    assert (ks[0][0], f"{ks[0][1]:.2f}", f"{ks[0][3]:.0f}", n_sig) == (20, "0.11", "1610", 0)
    assert (above, int(held.sum())) == (32, 47)
    NOTE = ("One sentence on this page changed. The cluster whose dates differ most from the dates of the whole corpus "
            f"is now {clink(names, ks[0][0])} (median year {ks[0][3]:.0f}); it was {clink(names, 19)} (median year 1608). "
            "As before, no cluster differs at the corrected level, and no other figure on the page moved.")

    body = f"""
<div class="finding"><b>Finding.</b> The measured space behaves as a prototype model
predicts. Membership is graded, with no gap at the borders (RQ1). Characters the period
itself called clowns, Vices, fools, messengers, conjurers and pedants sit near the centres
of their clusters: {above} of {int(held.sum())} are above their cluster's median
typicality (binomial p = {bt.pvalue:.3f}). Members resemble the centre (mean similarity
{np.mean(mc):.2f}) much more than they resemble one another ({np.mean(mm):.2f}), which is
family resemblance. The least typical quarter of each cluster has its nearest neighbour in
another cluster {1 - qtab.iloc[0]:.0%} of the time. No cluster is confined to a period of
the corpus, which leaves the historical question to RQ12.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ5 (status OPEN, framing):</b> "Rosch/Crane graded prototypes vs Theophrastan
categories vs Frye mythic archetypes: which regime fits what the data shows?"</p>
<p>This is a question about how to describe the results, not a single test. The three models
make different predictions that the data can check:</p>
{table(["Model", "Membership", "Best examples", "Change over time"], [
    ("Theophrastan category (a fixed list of traits)", "all or nothing; sharp borders", "every member equally good", "fixed"),
    ("Prototype (Rosch; Crane)", "graded; soft borders", "the named, best-known examples sit at the centre", "may shift"),
    ("Frye archetype (recurring mythic pattern)", "not specified", "not specified", "the same in every period"),
])}

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b>: rosters are sorted by typicality, which is the prototype model's
"goodness of example". Read the top and the bottom of one roster.</li>
<li><b>Character pages</b>: each gives the typicality and the rank in the cluster.</li>
<li>RQ1 and RQ2 case studies: the border and label results that this study builds on.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The labelled characters are those whose Wiggins line uses a type word that RQ2 found to
be recovered, and who sit in that type's main cluster. The rule was fixed by RQ2 before
this study looked at typicality. All clusters are used for tests 3 and 4.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Do the period's named examples sit at the centre?</h3>
{table(["Type word", "Main cluster", "Labelled members", "Median rank in cluster", "Above the median"],
       rows, num=(2, 3, 4))}
<p>Pooled: {above} of {int(held.sum())} above the median; binomial test against 50%,
p = {bt.pvalue:.3f}.</p>
<h3>Family resemblance</h3>
{table(["Measure", "Value"], [
    ("Mean similarity of a member to its cluster centre", f"{np.mean(mc):.3f}"),
    ("Mean similarity between two members of the same cluster", f"{np.mean(mm):.3f}"),
] + [(f"Nearest neighbour in the same cluster: {q}", f"{v:.0%}") for q, v in qtab.items()],
num=(1,))}
<div class="fig">{qfig}</div>
<h3>Change over time</h3>
<p>Of 25 clusters, {n_sig} {'has' if n_sig == 1 else 'have'} a date distribution that differs
from the corpus's at the corrected level. The largest difference is {clink(names, ks[0][0])}
(KS {ks[0][1]:.2f}, median year {ks[0][3]:.0f}). RQ12 looks at dates more closely.</p>

<h2>5. Characters</h2>
<p>The most central labelled member of each type:</p>
{table(["Type word", "Character", "Rank in cluster"], best, num=(2,))}
<p>See the RQ2 case study for quotations from the Vice, the clown and the braggart.</p>

<h2>6. Criticism</h2>
<blockquote>psychology gave dramatists "less … a set of rigid types than … a readily
intelligible descriptive vocabulary"<cite>Madeleine Doran, <i>Endeavors of Art</i>,
p. 230</cite></blockquote>
<blockquote>the humour technique "starts with the person and makes an individual excess";
pushed far, it moves "towards caricature rather than towards typicality"<cite>Doran,
pp. 230–31</cite></blockquote>
<p>The project's criticism survey (2026-07-09, §2b) recommends the prototype regime and
advises against Frye. Eleanor Rosch's prototype theory ("Cognitive Representations of
Semantic Categories", 1975) and Mary Thomas Crane's use of it for early modern categories
(<i>Shakespeare's Brain</i>, 2001) are the sources for that model; the Theophrastan
<i>Characters</i>, revived after Casaubon's 1592 edition (Doran, p. 228), stand for the
fixed category.</p>
<p><b>Predictions.</b> Doran's "descriptive vocabulary" is close to a prototype account:
shared features combined in varying amounts. The results support it over the fixed
category. They do not test Frye directly; the date result leaves timeless patterns
possible.</p>

<h2>7. Evidence</h2>
<p>The figure in part 4 shows that the least typical members are the ones most often next to
members of other clusters, as graded membership predicts.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> the prototype model fits better than the fixed category.</li>
<li><b>Built in by the method.</b> k-means assigns each character to the nearest centre, so
some prototype structure (members closer to the centre than to each other) is partly a
product of the method. The label test (part 4, first table) does not depend on the method,
because the labels come from outside.</li>
<li><b>Small numbers.</b> 58 labelled characters; the result is significant but modest.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes: four tests in the script header"),
    ("Result above chance", f"Yes for the label test (p = {bt.pvalue:.3f})"),
    ("Independent of the method", "Partly: the label test is; family resemblance is partly built in"),
    ("Engages named criticism", "Yes: Doran; Rosch and Crane named as sources of the model"),
    ("Quotations", "None here; see RQ2"),
], ("framing", "This is the conceptual section of the paper. The label test is the one piece of evidence that can be cited on its own."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq05_prototype_model.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Doran (1954), pp. 228, 230–31. Eleanor Rosch, "Cognitive Representations of
Semantic Categories", <i>Journal of Experimental Psychology: General</i> 104 (1975). Mary
Thomas Crane, <i>Shakespeare's Brain</i> (Princeton UP, 2001). Northrop Frye, <i>Anatomy of
Criticism</i> (1957).</li>
</ul>"""
    C.page(SLUG, "Is the prototype model the right account of an archetype?", "RQ5", body, "RQ5")


if __name__ == "__main__":
    main()
