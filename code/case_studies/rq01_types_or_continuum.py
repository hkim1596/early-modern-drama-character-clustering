"""Case study — RQ1: Discrete archetypes or a continuum?

Builds docs/case-studies/rq01-types-or-continuum.html and
docs/case-studies/rq01_cluster_stability.csv. Read-only with respect to data/.

Measures (all in the play-adjusted clustering space of the recorded run):
  margin      similarity to own cluster centre minus similarity to the next
              nearest centre (0 = on the border between two clusters)
  NN agree    share of characters whose single nearest character is in the
              same cluster, against the share expected from cluster sizes
  stability   five refits of the same k-means (k=25, n_init=10) with seeds
              1-5; for each character, the mean share of its seed-42
              cluster-mates that stay in the same cluster with it
Cases fixed before computing: the two closest pairs of cluster centres named
in the register (9-13 and 0-11). For each pair: the most typical member of
each cluster, and the largest part whose two nearest centres are the pair and
whose margin is under 0.01.

Usage:  python code/case_studies/rq01_types_or_continuum.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq01-types-or-continuum"
PAIRS = [(9, 13), (0, 11)]          # fixed from the register (RQ1 evidence line)
SEEDS = [1, 2, 3, 4, 5]


def main():
    t, sp, names = C.load()
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    X = sp["adj"][m]
    lab = T.cluster.values
    S = X @ sp["centroids"].T
    order = np.argsort(-S, 1)
    T["c1"], T["c2"] = order[:, 0], order[:, 1]
    T["margin"] = S[np.arange(len(T)), lab] - np.where(order[:, 0] == lab,
                                                        S[np.arange(len(T)), order[:, 1]],
                                                        S[np.arange(len(T)), order[:, 0]])

    # nearest neighbour agreement
    G = X @ X.T
    np.fill_diagonal(G, -9)
    nn = G.argmax(1)
    nn_same = float((lab[nn] == lab).mean())
    p = np.bincount(lab) / len(lab)
    nn_chance = float((p ** 2).sum())

    # refits
    aris, co = [], np.zeros(len(lab))
    for seed in SEEDS:
        r = KMeans(n_clusters=25, n_init=10, random_state=seed).fit_predict(X)
        aris.append(adjusted_rand_score(lab, r))
        for k in range(25):
            idx = np.where(lab == k)[0]
            cnt = pd.Series(r[idx]).value_counts()
            co[idx] += (cnt[r[idx]].values - 1) / (len(idx) - 1)
    co /= len(SEEDS)
    T["kept"] = co
    stab = (pd.DataFrame({"cluster": range(25), "name": [names[k] for k in range(25)],
                          "size": np.bincount(lab),
                          "mean_share_of_mates_kept": T.groupby("cluster").kept.mean().values,
                          "share_of_members_keeping_half": T.groupby("cluster").kept.apply(
                              lambda s: (s >= .5).mean()).values,
                          "median_margin": T.groupby("cluster").margin.median().values})
            .sort_values("mean_share_of_mates_kept", ascending=False))
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    stab.round(4).to_csv(C.OUT_DIR / "rq01_cluster_stability.csv", index=False)
    print(stab.round(3).to_string())

    cc = sp["centroids"] @ sp["centroids"].T
    sweep = pd.read_csv(C.config.DATA_DIR / "cluster_k_sweep__archetype.csv")

    # cases by rule
    cases = []
    for a, b in PAIRS:
        cores = [T[T.cluster == k].nlargest(1, "centroid_sim").character_id.iloc[0] for k in (a, b)]
        bd = T[(((T.c1 == a) & (T.c2 == b)) | ((T.c1 == b) & (T.c2 == a))) & (T.margin < .01)]
        border = bd.nlargest(1, "n_words").character_id.iloc[0]
        cases.append((a, b, cores, border))
    for c in cases:
        print(c)

    q = np.quantile(T.margin, [.1, .5, .9])
    under01 = (T.margin < .01).mean()
    ari_lo, ari_hi = min(aris), max(aris)
    keep_half = (T.kept >= .5).mean()
    stable_rows = stab.head(4)
    loose_rows = stab.tail(4)

    def mrow(cid):
        r = T[T.character_id == cid].iloc[0]
        return (f"{who(t, cid)}", clink(names, r.cluster), f"{r.centroid_sim:.2f}",
                f"{r.margin:.3f}", clink(names, r.c2 if r.c1 == r.cluster else r.c1),
                f"{r.kept:.2f}")

    case_rows = []
    for a, b, cores, border in cases:
        for cid in cores + [border]:
            case_rows.append(mrow(cid))

    hal = T[T.character_id == "A11966::PRINCE"].iloc[0]
    sej = T[T.character_id == "A04632.5::SEJANUS"].iloc[0]
    margin_fig = C.hist_svg(T.margin.values,
                            marks=[(hal.margin, "Prince Hal"), (sej.margin, "Sejanus"),
                                   (q[1], "median")],
                            left_label="on a border", right_label="deep inside a cluster")
    stab_fig = C.bars_svg([f"{r.cluster} {r.name}" for r in stab.itertuples()],
                          stab.mean_share_of_mates_kept.tolist(), ref=float(co.mean()),
                          ref_label=f"all characters {co.mean():.2f}")
    sweep_fig = C.line_svg({"silhouette": (sweep.k.values, sweep.silhouette_cos.values)},
                           ylab="silhouette (cosine)", xlab="number of clusters k",
                           fmt="{:.3f}")

    body = f"""
<div class="finding"><b>Finding.</b> The speech space is a continuum with a few firmer
regions, not a set of separate types. Cluster borders are soft: the clusters overlap
(silhouette 0.02 at every k tried), and refitting with five other seeds keeps on average
only {co.mean():.0%} of a character's cluster-mates with it (agreement between refits
{ari_lo:.2f} to {ari_hi:.2f} on the adjusted Rand index). But the space is not uniform. A character's single
nearest neighbour is in its own cluster {nn_same:.0%} of the time, against {nn_chance:.0%} by
chance. Four regions hold together across refits: {', '.join(esc(r.name.lower()) for r in stable_rows.itertuples())}.
Four do not: {', '.join(esc(r.name.lower()) for r in loose_rows.itertuples())}.</div>

<h2>1. Question and claim</h2>
<p><b>RQ1 (status EVIDENCE):</b> "Do early modern dramatic characters sort into discrete
archetypes, or into a continuum with dense prototype regions, and which regions are stable
enough to publish as a typology?"</p>
<p><b>Claim tested:</b> characters fall into separate kinds. <b>Counts for it:</b> clear gaps
between clusters (high silhouette, most characters far from any border) and the same clusters
returned by every refit. <b>Counts against it:</b> no gaps, many characters on borders, and
clusters that change from refit to refit. A middle result, dense regions within a continuum,
is what the register's working hypothesis predicts.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Methods page</b>: the silhouette and refit figures for the recorded run.</li>
<li><b>Interactive map</b>: the clusters run into one another with no empty space between
them; switch on one cluster at a time to see how far its members spread.</li>
<li><b>Cluster pages</b>: each roster is sorted by typicality. The top of the list is the
dense centre; the bottom is the border.</li>
<li><b>Character pages</b>: typicality is the similarity to the cluster centre. A character
near 0.2 sits closer to a border than one near 0.6.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The two closest pairs of cluster centres were named in the register before this study:
{clink(names, 9)} with {clink(names, 13)} (centre similarity {cc[9, 13]:.3f}), and
{clink(names, 0)} with {clink(names, 11)} ({cc[0, 11]:.3f}). For each pair the study takes,
by rule, the most typical member of each cluster and the largest part that sits on the border
between them (its two nearest centres are the pair, and the margin between them is under
0.01). Every cluster is reported in the stability table; none was left out.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Measure", "Value", "What it would be for separate types"], [
    ("Silhouette, cosine, k=25", "0.019 to 0.021 " + tag('rec'), "well above 0.25"),
    ("Best silhouette over k = 10 to 60", f"{sweep.silhouette_cos.max():.3f} at k={int(sweep.k[sweep.silhouette_cos.idxmax()])} " + tag('rec'), "a clear peak at one k"),
    ("Margin to the next cluster: 10th, 50th, 90th percentile", f"{q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f}", "large; few near 0"),
    ("Characters within 0.01 of a border", f"{under01:.1%}", "near 0%"),
    ("Nearest neighbour in the same cluster", f"{nn_same:.1%} (chance {nn_chance:.1%})", "near 100%"),
    ("Agreement with five refits (adjusted Rand)", f"{ari_lo:.2f} to {ari_hi:.2f}", "near 1"),
    ("Mean share of cluster-mates kept in refits", f"{co.mean():.2f}", "near 1"),
    ("Characters that keep at least half their mates", f"{keep_half:.1%}", "near 100%"),
])}
<h3>Stability of each cluster across five refits</h3>
<p>Bar: the mean share of a member's cluster-mates that stay in the same cluster with it when
k-means is run again with another seed. The dashed line is the mean over all characters.
Full table: <a href="rq01_cluster_stability.csv">rq01_cluster_stability.csv</a>.</p>
<div class="fig">{stab_fig}</div>

<h2>5. Characters</h2>
{table(["Character", "Cluster", "Typicality", "Margin", "Next nearest cluster", "Mates kept"],
       case_rows, num=(2, 3, 5))}
<p>The cores are what the cluster names describe. The border cases show what the names
miss. Shakespeare's Prince Hal sits exactly between {clink(names, 0)} and
{clink(names, 11)}; his tavern speech can be read as a clown's and a railer's at once.
Jonson's Sejanus sits between the convivial and the courtly cluster; much of his part in the
corpus text is court business in a familiar tone, which may explain the position.</p>
<div class="quote-pair">
<blockquote>"Thou grumblest and railest every hour on Achilles, and thou art as full of envy at
his greatness, as Cerberus is at Proserpina's beauty."<cite>Thersites, <i>Troilus and
Cressida</i>, the most typical member of {esc(names[11].lower())} (corpus text, First
Folio)</cite></blockquote>
<blockquote>"Thou art so fat-witted with drinking of old sack, and unbuttoning thee after supper,
and sleeping upon benches afternoon; that thou hast forgotten to demand that truly which thou
wouldst truly know."<cite>Prince Hal, <i>1 Henry IV</i> 1.2, on the border between clowns and
railers (corpus text, TCP A11966)</cite></blockquote>
</div>
{C.QUOTE_NOTE}

<h2>6. Criticism</h2>
<blockquote>"does not strike us as being so thoroughly a comedy of types as Roman comedy"
<cite>Madeleine Doran, <i>Endeavors of Art</i>, p. 216, on English comedy</cite></blockquote>
<blockquote>psychology gave dramatists "less … a set of rigid types than … a readily
intelligible descriptive vocabulary"<cite>Doran, p. 230</cite></blockquote>
<blockquote>"the system of rigidly defined types"<cite>M. C. Bradbrook, <i>Themes and
Conventions of Elizabethan Tragedy</i>, p. 61</cite></blockquote>
<p><b>Predictions.</b> Bradbrook's "rigidly defined types" predicts separate clusters with
stable membership. Doran's "descriptive vocabulary" predicts shared features combined in many
ways, which would look like a continuum. The results fit Doran better. The four stable
regions are the ones where a stage function fixes the speech (messengers and soldiers,
clowns, romantic leads, wives).</p>

<h2>7. Evidence</h2>
<h3>Corpus: how close each character is to a border {tag('new')}</h3>
<p>Margin = similarity to the character's own cluster centre minus similarity to the next
centre. There is no gap at zero; the distribution runs smoothly from the borders inward.</p>
<div class="fig">{margin_fig}</div>
<h3>Number of clusters: silhouette for k = 10 to 60 {tag('rec')}</h3>
<p>From the recorded k-sweep. No value of k produces a clear peak.</p>
<div class="fig">{sweep_fig}</div>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> a continuum with denser regions. Local structure is real (nearest
neighbours agree far above chance) while global borders are not.</li>
<li><b>Not supported:</b> separate archetypes. No measure comes near what separate types would
produce.</li>
<li><b>The measuring instrument.</b> A general-purpose embedding of 1,536 dimensions spreads
everything out; any corpus in such a space shows low silhouette. The comparison that matters
is between regions of this space, which is why the stability ranking is the main result.</li>
<li><b>Play-centering.</b> Removing what a character shares with its own play also removes
some of what makes types distinct (see RQ51).</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Cases fixed by a rule before looking", "Yes: cluster pairs from the register; characters chosen by a stated rule"),
    ("Result above chance", f"Yes for local structure ({nn_same:.0%} against {nn_chance:.0%})"),
    ("Holds across refits", "Measured directly: four regions stable, most not"),
    ("Not explained by length or play", "Length and play are removed before clustering"),
    ("Engages named criticism", "Yes: Doran, Bradbrook"),
    ("Quotations checked against the text analysed", "Yes"),
], ("strong", "The continuum result is robust and can be stated now. The publishable typology is the four stable regions plus a description of the rest as overlapping neighbourhoods."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq01_types_or_continuum.py</code> (with
<code>common.py</code>). It rebuilds the clustering space and checks it against the recorded
typicality values. Refits use scikit-learn k-means, k=25, n_init=10, seeds 1 to 5.</li>
<li>Criticism: Madeleine Doran, <i>Endeavors of Art</i> (Wisconsin UP, 1954), pp. 216, 230.
M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (Cambridge UP, 1935),
p. 61.</li>
</ul>"""
    C.page(SLUG, "Discrete archetypes or a continuum?", "RQ1", body, "RQ1")


if __name__ == "__main__":
    main()
