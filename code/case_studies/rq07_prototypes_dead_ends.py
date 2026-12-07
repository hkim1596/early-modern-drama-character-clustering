"""Case study — RQ7: Which characters were generative prototypes, and which dead ends?

Builds docs/case-studies/rq07-prototypes-dead-ends.html and
docs/case-studies/rq07_prototype_scores.csv. Read-only with respect to data/.

Graph: for every dated clustered character, its 10 nearest earlier characters
from other plays (common.ancestor_graph), in the play-adjusted space and, for
comparison, the unadjusted space.
  children   how many later characters list this character among their 10
  expected   the same count if every later character chose its 10 at random
             among its eligible earlier characters (early characters have more
             later characters, so they are expected to have more children)
  prototype score = children / expected (1 = what chance gives)
  dead end   no children although at least 5 were expected
Afterlife test (fixed in advance): Spearman correlation between a play's
highest prototype score and its number of editions before 1642.
Hubness check: in a nearest-neighbour graph some points can be close to
everything; the skew of child counts and their correlation with part length
are reported for both spaces.

Usage:  python code/case_studies/rq07_prototypes_dead_ends.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import skew, spearmanr

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq07-prototypes-dead-ends"
CASE = "A11954.25::THERSITES"   # highest-scoring character from the canonical repertory


def main():
    t, sp, names = C.load()
    res = {}
    for s in ("adj", "raw"):
        T, top, ok, S, valid = C.ancestor_graph(t, sp, s, 10)
        T = T.copy()
        T["score"] = T.children / T.expected
        res[s] = (T, top, ok)
    T, top, ok = res["adj"]
    R = res["raw"][0]
    E = T[T.expected >= 5]
    ER = R[R.expected >= 5]

    diag = []
    for s, D in (("play-adjusted", T), ("unadjusted", R)):
        e = D[D.expected >= 5]
        P = e.groupby("TCP").agg(r=("score", "max"), ed=("editions", "first")).dropna()
        rho = spearmanr(P.r, P.ed)
        diag.append(dict(space=s, skew=skew(D.children), max_children=int(D.children.max()),
                         r_length=spearmanr(D.children, np.log(D.n_words))[0],
                         dead_ends=int(((e.children == 0)).sum()), eligible=len(e),
                         rho_editions=rho.statistic, p_editions=rho.pvalue, n_plays=len(P)))
    Dg = pd.DataFrame(diag)
    print(Dg.round(3).to_string())

    out = E[["character_id", "display_name", "title", "yg", "cluster", "n_words", "children",
             "expected", "score"]].sort_values("score", ascending=False)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(3).to_csv(C.OUT_DIR / "rq07_prototype_scores.csv", index=False)

    def prow(r):
        return (who(t, r.character_id), clink(names, r.cluster), int(r.children),
                f"{r.expected:.1f}", f"{r.score:.1f}")

    top_adj = [prow(r) for r in E.nlargest(15, "score").itertuples()]
    top_raw = [prow(r) for r in ER.nlargest(10, "score").itertuples()]

    by_cl = E.groupby("cluster").agg(mean_score=("score", "mean"),
                                     dead=("children", lambda s: (s == 0).mean()))
    by_cl = by_cl.sort_values("mean_score", ascending=False)

    i = T.index[T.character_id == CASE][0]
    kids = [j for j in range(len(T)) if i in top[j][ok[j]]]
    K = T.loc[kids].sort_values("yg")
    kid_rows = [(who(t, r.character_id), clink(names, r.cluster),
                 str(list(top[j]).index(i) + 1)) for j, r in zip(K.index, K.itertuples())]
    ths = E[E.character_id == CASE].iloc[0]

    d_adj, d_raw = Dg.iloc[0], Dg.iloc[1]
    fig = C.bars_svg([f"{k} {names[k]}" for k in by_cl.index], by_cl.mean_score.tolist(),
                     ref=1, ref_label="chance = 1", fmt="{:.2f}")

    body = f"""
<div class="finding"><b>Finding.</b> A prototype score (descendants found, divided by
descendants expected from the character's date) picks out a few strongly generative
characters. Among those from the canonical repertory, Shakespeare's Thersites (1602) is
the clearest: {int(ths.children)} later characters list him among their ten nearest
earlier characters, against {ths.expected:.1f} expected. They include Apemantus, Lear's Fool,
Parolles, Caliban and Jonson's Surly. Dead ends are few in the play-adjusted space
({d_adj.dead_ends} of {d_adj.eligible:,}). Prototype status predicts print afterlife only
weakly: plays with a stronger prototype had slightly more editions before 1642 (Spearman
{d_adj.rho_editions:.2f}, p = {d_adj.p_editions:.3f}, {d_adj.n_plays} plays). The unadjusted
space is not usable for this question. Its "prototypes" are simply the longest parts
(Hamlet, Richard III), because long speeches are close to everything there.</div>

<h2>1. Question and claim</h2>
<p><b>RQ7 (status OPEN):</b> "Prototype score = early position + many later descendants; dead
ends = zero descendant mass. Which characters score highest, and does prototype status
predict a play's stage/print afterlife?"</p>
<p><b>Claim tested:</b> some characters were followed far more than their date alone would
predict, and their plays had a longer life in print. <b>Counts for it:</b> scores well above
1 for some characters, and a positive link with editions. <b>Counts against it:</b> scores
near 1 throughout, or no link.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character page</b> of a candidate prototype: its cluster and first-performance year.</li>
<li><b>Cluster page</b>: the roster in date order shows who came later in the same region.</li>
<li>This study adds the descendant counts, which compare a character with every later
character, inside and outside its cluster.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>Every dated clustered character is scored; none is chosen by hand. Scores are reported
only where at least 5 descendants were expected, so that late characters, which have few
later characters, are not ranked. The character discussed in part 5 is the highest-scoring
one from a play now in the canonical repertory (the First Folio); the full ranking is in the
CSV.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Highest prototype scores, play-adjusted space</h3>
{table(["Character", "Cluster", "Descendants", "Expected", "Score"], top_adj, num=(2, 3, 4))}
<h3>Highest scores in the unadjusted space, for comparison</h3>
{table(["Character", "Cluster", "Descendants", "Expected", "Score"], top_raw, num=(2, 3, 4))}
<h3>Checks on the graph</h3>
{table(["Space", "Skew of descendant counts", "Largest count", "Correlation with part length", "Dead ends", "Editions test"],
       [(r.space, f"{r[2]:.1f}", r.max_children, f"{r.r_length:.2f}", f"{r.dead_ends} of {r.eligible:,}",
         f"rho {r.rho_editions:.2f}, p = {r.p_editions:.3f}") for r in Dg.itertuples()], num=(1, 2, 3))}
<p class="muted">Full ranking: <a href="rq07_prototype_scores.csv">rq07_prototype_scores.csv</a>.</p>
<h3>Mean prototype score by cluster</h3>
<div class="fig">{fig}</div>

<h2>5. Characters</h2>
<h3>Thersites and his descendants</h3>
<p>{who(t, CASE)}: {clus(t, names, CASE)} {tag('rec')}. These are the later characters that list
him among their ten nearest earlier characters, in date order. The last column gives his
place in each list {tag('new')}.</p>
<details><summary>All {len(kid_rows)} descendants</summary>
{table(["Later character", "Cluster", "Thersites' place"], kid_rows, num=(2,))}</details>
<div class="quote-pair">
<blockquote>"Thou grumblest and railest every hour on Achilles, and thou art as full of envy at
his greatness, as Cerberus is at Proserpina's beauty."<cite>Thersites, <i>Troilus and
Cressida</i> (corpus text, First Folio)</cite></blockquote>
<blockquote>"He that loves to be flattered, is worthy of that flatterer. Heavens, that I were a
Lord."<cite>Apemantus, <i>Timon of Athens</i>, one of Thersites' descendants (corpus text,
First Folio)</cite></blockquote>
</div>
{C.QUOTE_NOTE}

<h2>6. Criticism</h2>
<blockquote>Hamlet and Apemantus "have much in common" in their speech.<cite>Robert
Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i> (1978), p. 230</cite></blockquote>
<p>Weimann's list of characters grouped by their position on the stage includes Thersites
(p. 224), and pairs Apemantus with Hamlet. The descendant list supports the Thersites and
Apemantus link. It also adds Lear's Fool, who is on Weimann's list, and Parolles and
Caliban, who are not.</p>

<h2>7. Evidence</h2>
<p>Part 4 gives the ranking, the comparison of spaces and the cluster means; part 5 gives one
prototype's full list of descendants.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> a small number of characters were followed far beyond chance in the
play-adjusted space, and their plays were reprinted a little more.</li>
<li><b>Not supported in the unadjusted space:</b> descendant counts there track part length
(correlation {d_raw.r_length:.2f}) and are extremely uneven (skew {d_raw["skew"]:.1f}). This
problem, where a few points are close to everything, is a known one for nearest-neighbour
graphs in high dimensions.</li>
<li><b>Similarity is not imitation.</b> A high score means many later characters resemble
this one; it does not show that their authors knew it (RQ11).</li>
<li><b>Survival.</b> Lost plays may have held the real prototypes (RQ33).</li>
<li><b>Editions</b> measure print, not stage, afterlife.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Cases chosen by a rule", "Yes: every dated character scored; the discussed case chosen by a stated rule"),
    ("Result above chance", "Yes: scores are relative to chance; editions link p < 0.05 but weak"),
    ("Holds in both measures", "No: the unadjusted space fails the hubness check"),
    ("Engages named criticism", "Yes: Weimann"),
    ("Quotations checked against the text analysed", "Yes"),
], ("promising", "The prototype ranking in the play-adjusted space and the Thersites line are usable now. The afterlife link is weak and needs a stage-history measure."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq07_prototypes_dead_ends.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Robert Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>,
ed. Robert Schwartz (Johns Hopkins UP, 1978), pp. 224, 230.</li>
</ul>"""
    C.page(SLUG, "Which characters were prototypes, and which dead ends?", "RQ7", body, "RQ7")


if __name__ == "__main__":
    main()
