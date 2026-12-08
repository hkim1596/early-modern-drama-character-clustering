"""Case study — RQ10: Which transmission mechanisms leave measurable signatures?

Builds docs/case-studies/rq10-transmission-signatures.html and
docs/case-studies/rq10_cluster_shapes.csv. Read-only with respect to data/.

Graph: the play-adjusted nearest-earlier graph (common.ancestor_graph, k=10).
Shapes measured per cluster (fixed in advance):
  star     Gini coefficient of descendant counts among members (1 = all
           descendants on one character, 0 = spread evenly)
  chain    following each member's nearest earlier character in the same
           cluster back in time: mean and longest number of steps
  burst    share of links to a later character within 5 years
Each is compared with a null graph in which every character picks its 10
earlier characters at random among the eligible ones (same dates, same pool).
The Vice line: the clusters of all later characters that list a character
called "the Vice" in its Wiggins line among their 10 nearest earlier
characters, against the cluster shares of all later characters.

Usage:  python code/case_studies/rq10_transmission_signatures.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq10-transmission-signatures"


def gini(x):
    x = np.sort(np.asarray(x, float))
    n = len(x)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum())) if x.sum() else np.nan


def shapes(T, top, ok, cl, y):
    n = len(T)
    ch = np.zeros(n)
    links = []
    for j in range(n):
        for i in top[j][ok[j]]:
            ch[i] += 1
            links.append((i, j))
    par = np.full(n, -1)
    for j in range(n):
        for i in top[j][ok[j]]:
            if cl[i] == cl[j]:
                par[j] = i
                break
    depth = np.zeros(n, int)
    for j in np.argsort(y, kind="stable"):
        depth[j] = depth[par[j]] + 1 if par[j] >= 0 else 0
    L = np.array(links)
    lag = y[L[:, 1]] - y[L[:, 0]]
    rows = []
    for k in range(25):
        m = cl == k
        lk = cl[L[:, 0]] == k
        rows.append(dict(cluster=k, gini=gini(ch[m]), mean_chain=depth[m].mean(),
                         longest_chain=int(depth[m].max()), burst=(lag[lk] <= 5).mean()))
    return pd.DataFrame(rows), L


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    y = T.yg.values
    cl = T.cluster.values
    R, L = shapes(T, top, ok, cl, y)

    rng = np.random.default_rng(42)
    rtop = np.zeros_like(top)
    rok = np.zeros_like(ok)
    for j in range(len(T)):
        cand = np.where(valid[j])[0]
        if len(cand):
            pick = rng.choice(cand, min(10, len(cand)), replace=False)
            rtop[j, :len(pick)] = pick
            rok[j, :len(pick)] = True
    N, _ = shapes(T, rtop, rok, cl, y)
    R = R.merge(N.rename(columns={c: "null_" + c for c in N.columns if c != "cluster"}), on="cluster")
    R["name"] = [names[k] for k in R.cluster]
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(3).to_csv(C.OUT_DIR / "rq10_cluster_shapes.csv", index=False)
    print(R.round(2).to_string())

    vice = np.where(T.role_line.fillna("").str.contains(r"\b(?:the|a) vice\b(?![-\w])",
                                                         flags=re.I))[0]
    kids = sorted({int(j) for i, j in L if i in set(vice)})
    vk = pd.Series(cl[kids]).value_counts()
    base = pd.Series(cl[L[:, 1]]).value_counts(normalize=True)
    V = pd.DataFrame({"n": vk, "share": vk / len(kids)})
    V["lift"] = V.share / base.reindex(V.index)
    V = V.sort_values("n", ascending=False)
    print(V.head(8))

    Rs = R.sort_values("mean_chain", ascending=False)
    fig = C.bars_svg([f"{r.cluster} {r.name}" for r in Rs.itertuples()], Rs.mean_chain.tolist(),
                     ref=float(R.null_mean_chain.mean()), ref_label="random graph", fmt="{:.1f}")
    vice_rows = [(clink(names, k), int(r.n), f"{r.share:.0%}", f"{r.lift:.1f}")
                 for k, r in V.head(8).iterrows()]

    # star measure, mean chain and longest chain of each cluster on the page as published before 8 December 2026 (its csv)
    BEFORE = {0: (0.671, 6.404, 12), 1: (0.664, 4.884, 9), 2: (0.659, 4.311, 9), 3: (0.655, 4.098, 10), 4: (0.645, 4.102, 9), 5: (0.68, 4.39, 9), 6: (0.653, 3.548, 7), 7: (0.654, 2.757, 6), 8: (0.656, 4.431, 9), 9: (0.668, 2.902, 10), 10: (0.642, 3.895, 7), 11: (0.684, 4.979, 9), 12: (0.702, 3.531, 8), 13: (0.693, 3.763, 9), 14: (0.669, 3.86, 8), 15: (0.668, 3.48, 8), 16: (0.668, 3.991, 9), 17: (0.656, 2.386, 8), 18: (0.675, 3.213, 7), 19: (0.632, 3.307, 7), 20: (0.688, 3.604, 7), 21: (0.685, 2.14, 7), 22: (0.619, 5.657, 11), 23: (0.657, 3.103, 7), 24: (0.651, 3.669, 8)}
    Rc = R.set_index("cluster")
    assert max(abs(Rc.gini[k] - v[0]) for k, v in BEFORE.items()) < 0.0055
    assert max(abs(Rc.mean_chain[k] - v[1]) for k, v in BEFORE.items()) < 0.07
    assert [k for k, v in BEFORE.items() if int(Rc.longest_chain[k]) != v[2]] == [1] and int(Rc.longest_chain[1]) == 10
    assert (R.gini > R.null_gini).all()                                              # "every cluster is more star-like"
    assert (int(Rs.cluster.iloc[0]), int(Rs.cluster.iloc[-1]), int(V.index[0]), int(V.index[1]), len(kids)) == (0, 21, 11, 0, 297)
    NOTE = ("Seven texts gained a date and fourteen another year, so the graph of nearest earlier characters changed "
            "a little. No cluster's star measure moved by more than 0.005 and no mean chain by as much as 0.07 steps; "
            f"the longest chain of {clink(names, 1)} is 10 steps for 9. The columns headed Random come from one random "
            "graph, which is drawn anew with the changed dates, and moved more (the mean chain by up to half a step). "
            f"The interlude Vices have {len(kids)} descendants, where they had 294. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> The descendant graph has the same overall shape in every
region, so the shape alone cannot tell the transmission mechanisms apart. Every cluster is
more star-like than a random graph (descendants concentrated on a few characters; Gini
{R.gini.min():.2f} to {R.gini.max():.2f}, against about {R.null_gini.mean():.2f} at random), and the
range between clusters is narrow. Chains differ more. {clink(names, int(Rs.cluster.iloc[0]))} has the
longest chains of characters each nearest to the one before (mean
{Rs.mean_chain.iloc[0]:.1f} steps, longest {int(Rs.longest_chain.iloc[0])}).
{clink(names, int(Rs.cluster.iloc[-1]))} has the shortest ({Rs.mean_chain.iloc[-1]:.1f}). One
mechanism does leave a trace: the descendants of the interlude Vices are concentrated in
{clink(names, int(V.index[0]))} and {clink(names, int(V.index[1]))}. The Vice's speech lives on
under other labels.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ10 (status OPEN):</b> "Survey §2b catalogues the mechanisms: classical-typological
imitation, the Vice line (Spivack; Weimann's platea-function rewrite; Lunney's cut), actor
transmission (Tarlton→Kemp→Armin), market imitation/theatergrams, pedagogical ethopoeia.
Which produce distinguishable graph patterns (chains vs stars vs bursts)?"</p>
<p><b>Claim tested:</b> different mechanisms leave different shapes. Actor transmission should
make chains (one player's parts passed on), a single hit should make a star, and market
imitation should make bursts. <b>Counts for it:</b> clusters that differ clearly in shape.
<b>Counts against it:</b> the same shape everywhere.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b>: the roster in date order; a chain shows as a sequence of similar
characters across decades.</li>
<li>RQ7 for single prototypes (stars), RQ9 for lags (bursts).</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All clusters are measured in the same way, and each measure is compared with a random
graph built on the same dates. The Vice line uses the characters the Wiggins catalogue calls
"the Vice" (from RQ2). Actor transmission needs casting records, which the project does not
have; it is left to RQ19.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Cluster", "Star (Gini)", "Random", "Mean chain", "Random", "Longest chain", "Within 5 years", "Random"],
       [(clink(names, r.cluster), f"{r.gini:.2f}", f"{r.null_gini:.2f}", f"{r.mean_chain:.1f}",
         f"{r.null_mean_chain:.1f}", r.longest_chain, f"{r.burst:.0%}", f"{r.null_burst:.0%}")
        for r in Rs.itertuples()], num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Full table: <a href="rq10_cluster_shapes.csv">rq10_cluster_shapes.csv</a>.</p>
<h3>Mean chain length by cluster</h3>
<div class="fig">{fig}</div>
<h3>Where the Vices' descendants sit</h3>
{table(["Cluster", "Descendants", "Share", "Lift over all descendants"], vice_rows, num=(1, 2, 3))}

<h2>5. Characters</h2>
<p>The Vices, as in RQ2: {who(t, 'A01353::NICHOL NEWFANGLE')}, {who(t, 'A01509::ILL REPORT')},
{who(t, 'A10041::AMBIDEXTER')}. Their {len(kids)} descendants run from the 1570s to the 1630s;
see the RQ2 page for quotations.</p>

<h2>6. Criticism</h2>
<blockquote>"the descendants of the Vice develop into complicated characters rather than
necessarily 'debatable' ones"<cite>Ruth Lunney, "Rewriting the Narrative", p. 75</cite></blockquote>
<p><b>Prediction.</b> Lunney expects the Vice's line to continue in later, more complex
characters. The descendants found here are tavern railers, clowns, conjurers and gulls: the
speech continues, under other names and in other roles.</p>

<h2>7. Evidence</h2>
<p>Part 4 compares every cluster with a random graph and shows where the Vice line goes.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> that mechanisms can be told apart by graph shape alone. Shapes vary
little between clusters.</li>
<li><b>Supported:</b> the Vice line continues in identifiable regions.</li>
<li><b>Chain length depends on time span.</b> Clusters that started early have more room for
long chains; the random graph controls for this only in part.</li>
<li><b>What the star shape shows (added 8 December 2026).</b>
<a href="rq25-claims-of-the-criticism.html">RQ25</a> found that the characters with the most
descendants are the most typical members of their clusters, and that a count that runs backward
in time, which cannot record imitation, ranks them nearly the same way. The concentration of
descendants on a few characters is what a region with a centre produces. It is not a sign that
those characters were imitated.</li>
<li><b>Missing data.</b> Actor transmission and pedagogy need casting and schooling records
that are not in the project.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Measures fixed before looking", "Yes"),
    ("Compared with a random graph", "Yes"),
    ("Separates the mechanisms", "No"),
    ("Engages named criticism", "Yes: Lunney"),
    ("Quotations", "None here; see RQ2"),
], ("weak", "Graph shape does not separate mechanisms. The Vice-line result is worth keeping and belongs with RQ2 and RQ39."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq10_transmission_signatures.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Lunney, "Rewriting the Narrative", p. 75.</li>
</ul>"""
    C.page(SLUG, "Which transmission mechanisms leave measurable signatures?", "RQ10", body, "RQ10")


if __name__ == "__main__":
    main()
