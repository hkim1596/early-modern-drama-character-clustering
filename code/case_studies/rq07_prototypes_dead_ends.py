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

Correction of 8 December 2026 (PROVENANCE_LOG Entry 020). RQ25 tested what the
score measures, and this script now repeats its two checks with the same code:
  typicality for its length   the recorded similarity of a part to the centre
             of its cluster, minus the mean of the parts in the same tenth of
             part length; its place is the share of those parts with a lower
             value
  backward count   common.backward_counts(): how many EARLIER characters have a
             part among their ten nearest LATER characters of other plays,
             against the number expected. An earlier part cannot imitate a
             later one.
The score follows typicality, and the backward count ranks the parts nearly as
the forward count does. The page, its finding and its rating were changed
accordingly; no number published before was changed.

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

    # what the score measures (added 8 December 2026, after RQ25)
    _, _, _, S_adj, valid_adj = C.ancestor_graph(t, sp, "adj", 10)
    Tc = t[t.clustered].copy()
    tenth = pd.qcut(np.log(Tc.n_words), 10, labels=False)
    typ_adj = Tc.centroid_sim - Tc.groupby(tenth).centroid_sim.transform("mean")
    typ_pct = Tc.groupby(tenth).centroid_sim.rank(pct=True)
    T["typ_adj"] = T.character_id.map(dict(zip(Tc.character_id, typ_adj)))
    T["typ_pct"] = T.character_id.map(dict(zip(Tc.character_id, typ_pct)))
    T["back_children"], T["back_expected"] = C.backward_counts(S_adj, valid_adj, 10)

    E = T[T.expected >= 5]
    ER = R[R.expected >= 5]
    B = E[E.back_expected >= 5]
    back_score = B.back_children / B.back_expected
    chk = dict(n=len(E), rho_typ=float(spearmanr(E.score, E.typ_adj).statistic),
               n_both=len(B), rho_back_typ=float(spearmanr(back_score, B.typ_adj).statistic),
               rho_fwd_typ=float(spearmanr(B.score, B.typ_adj).statistic),
               rho_fwd_back=float(spearmanr(B.score, back_score).statistic))
    print("what the score measures:", {k: round(v, 3) for k, v in chk.items()})
    assert chk["rho_typ"] > 0.6 and chk["rho_back_typ"] > 0.6 and chk["rho_fwd_back"] > 0.7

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

    def prow2(r):                                   # with the two columns added on 8 December 2026
        return prow(r) + (f"{r.typ_pct * 100:.1f}%", f"{int(r.back_children)} / {r.back_expected:.1f}")

    top15 = E.nlargest(15, "score")
    top_adj = [prow2(r) for r in top15.itertuples()]
    top_raw = [prow(r) for r in ER.nlargest(10, "score").itertuples()]
    assert (top15.typ_pct > 0.95).all()
    print(top15[["character_id", "yg", "back_children", "back_expected"]].round(1).to_string())
    assert (top15.back_children > 2 * top15.back_expected).all()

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

    # the fifteen highest scores on the page as published before 8 December 2026 (its csv), and the labels corrected
    BEFORE_TOP15 = ['A15549::SOPHOS', 'A04888::EDGAR', 'A20100::EARL', 'A11954.25::THERSITES', 'A12578::PISTON', 'A06343::BELLARIO', 'A03248::ISABELLA', 'A11262::TROMPART', 'A03244::PRIEST', 'A03248::MARSHAL', 'A11954.23::STANLEY', 'A15517::SIMPLICITY', 'A20092::PLAIN-DEALING', 'A18415::AURELIO', 'A06629::LEARCHUS']
    assert set(top15.character_id) == set(BEFORE_TOP15) and len(E) == 3634
    assert int((E.TCP == "A16527.4").sum()) == 11 and len(E) - 11 == 3623        # the parts added to the 3,623
    assert {"A11954.12::PAROLLES", "A11978::FOOL", "A11954.29::APEMANTUS", "A04636::SURLY", "A11954.1::CALIBAN"} <= set(K.character_id)
    staple = K[K.TCP == "A04633.3"]
    assert sorted(staple.character_id) == ["A04633.3::EXPECTATION", "A04633.3::SHUNFIELD", "A04633.3::TATTLE"] and (staple.yg == 1626).all()
    town = K[K.character_id == "A72473.10::TOWNSHEAD"].iloc[0]
    assert town.title == "The Gypsies Metamorphosed" and town.yg == 1621
    NOTE = (f"{len(E):,} parts have a score, where 3,623 had: the eleven clustered parts of Alexander's <i>Julius "
            "Caesar</i>, which now has a date, are added. Scores moved a little. The fifteen highest belong to the same "
            "fifteen parts, and two neighbouring pairs changed places. Two labels in the list of Thersites's followers "
            "in part 5 were wrong and are right now: three parts of <i>The Staple of News</i> stand at 1626, where "
            "they stood at 1616 with the record of <i>The Devil Is an Ass</i>, and Townshead, shown as a part of "
            "<i>News from the New World Discovered in the Moon</i> (1620), is a part of <i>The Gypsies "
            "Metamorphosed</i> (1621). Figures of the two finding boxes that print differently: Thersites has 80 "
            "followers against 9.4 expected (9.3); 214 of the 3,634 scored parts are dead ends (216 of 3,623); the "
            "comparison with print afterlife has 237 plays (236); the backward count ranks the parts as the forward "
            "count does at +0.76 (+0.75); and 29 earlier characters have Thersites among their nearest later "
            "characters against 4.6 expected (4.7). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> A prototype score (descendants found, divided by
descendants expected from the character's date) picks out a few characters whom many later
characters resemble. Among those from the canonical repertory, Shakespeare's Thersites (1602) is
the clearest: {int(ths.children)} later characters list him among their ten nearest
earlier characters, against {ths.expected:.1f} expected. They include Apemantus, Lear's Fool,
Parolles, Caliban and Jonson's Surly. Dead ends are few in the play-adjusted space
({d_adj.dead_ends} of {d_adj.eligible:,}). Prototype status predicts print afterlife only
weakly: plays with a stronger prototype had slightly more editions before 1642 (Spearman
{d_adj.rho_editions:.2f}, p = {d_adj.p_editions:.3f}, {d_adj.n_plays} plays). The unadjusted
space is not usable for this question. Its "prototypes" are simply the longest parts
(Hamlet, Richard III), because long speeches are close to everything there.</div>
<div class="finding"><b>Correction, 8 December 2026.</b>
<a href="rq25-claims-of-the-criticism.html">RQ25</a> tested what the score measures. It follows
typicality: the correlation between the score and a part's typicality for its length is
{chk['rho_typ']:+.2f}, and all fifteen parts with the highest scores are in the most typical
twentieth of the parts of their length. A count that runs backward in time (how many earlier
characters have a part among their ten nearest later characters) follows typicality as closely
({chk['rho_back_typ']:+.2f}) and ranks the parts nearly as the forward count does
({chk['rho_fwd_back']:+.2f}). An earlier part cannot imitate a later one. The score therefore
shows how central a part is in its region of the space. It does not show that a part was
imitated. The first version of this finding called these characters "strongly generative",
which claimed too much. Thersites stands at {ths.typ_pct * 100:.1f}% for typicality, and
{int(ths.back_children)} earlier characters have him among their ten nearest later characters,
against {ths.back_expected:.1f} expected.</div>
{C.records_note(NOTE, now=("against 9.4 expected", "(214 of 3,634)", "237 plays", "(+0.76)", "against 4.6 expected"))}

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
{table(["Character", "Cluster", "Descendants", "Expected", "Score", "Typicality for its length", "Backward count, found / expected"], top_adj, num=(2, 3, 4, 5, 6))}
<p class="muted">The last two columns were added on 8 December 2026. Typicality for its length:
the share of the parts in the same tenth of part length that are less typical of their cluster.
Backward count: the number of earlier characters that have the part among their ten nearest
later characters of other plays, and the number expected. For every one of the fifteen the
backward count is more than twice the number expected.</p>
<h3>Highest scores in the unadjusted space, for comparison</h3>
{table(["Character", "Cluster", "Descendants", "Expected", "Score"], top_raw, num=(2, 3, 4))}
<h3>Checks on the graph</h3>
{table(["Space", "Skew of descendant counts", "Largest count", "Correlation with part length", "Dead ends", "Editions test"],
       [(r.space, f"{r[2]:.1f}", r.max_children, f"{r.r_length:.2f}", f"{r.dead_ends} of {r.eligible:,}",
         f"rho {r.rho_editions:.2f}, p = {r.p_editions:.3f}") for r in Dg.itertuples()], num=(1, 2, 3))}
<p class="muted">Full ranking: <a href="rq07_prototype_scores.csv">rq07_prototype_scores.csv</a>.</p>
<h3>What the score measures {tag('new')}</h3>
<p class="muted">Added on 8 December 2026, after
<a href="rq25-claims-of-the-criticism.html">RQ25</a>; not fixed in advance. RQ25 gives the test
and the intervals. {chk['n']:,} parts have a score; {chk['n_both']:,} of them have at least 5
expected in the backward direction as well.</p>
{table(["Check", "Parts", "Spearman correlation"],
       [("Prototype score with typicality for its length", f"{chk['n']:,}", f"{chk['rho_typ']:+.2f}"),
        ("Backward count with typicality for its length", f"{chk['n_both']:,}", f"{chk['rho_back_typ']:+.2f}"),
        ("Prototype score with typicality for its length, the same parts", f"{chk['n_both']:,}", f"{chk['rho_fwd_typ']:+.2f}"),
        ("Prototype score with backward count", f"{chk['n_both']:,}", f"{chk['rho_fwd_back']:+.2f}")], num=(1, 2))}
<p>The parts with the highest scores are the most typical members of their clusters, and a
count that cannot record imitation ranks them nearly the same way. A part near the centre of a
region is near many parts, earlier and later. The score is a measure of how central a part is,
and the ranking in the CSV should be read as such.</p>
<h3>Mean prototype score by cluster</h3>
<div class="fig">{fig}</div>

<h2>5. Characters</h2>
<h3>Thersites and his descendants</h3>
<p>{who(t, CASE)}: {clus(t, names, CASE)} {tag('rec')}. These are the later characters that list
him among their ten nearest earlier characters, in date order. The last column gives his
place in each list {tag('new')}.</p>
<p class="muted">Read with the correction above. The list shows which later characters most
resemble Thersites, who is one of the most typical members of his cluster. It does not show
descent.</p>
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
<li><b>Found:</b> in the play-adjusted space a small number of characters have far more later
likenesses than chance gives, and their plays were reprinted a little more.</li>
<li><b>Not supported (added 8 December 2026):</b> that these characters were followed more than
others. The score follows typicality ({chk['rho_typ']:+.2f}), and a count that runs backward in
time ranks the parts nearly the same way ({chk['rho_fwd_back']:+.2f}). A part near the centre
of a region is near many parts on both sides of its date. To show that a part was followed, the
years after it must be set against the years before it.
<a href="rq25-claims-of-the-criticism.html">RQ25</a> does this for Falstaff. It has not been
done for all characters.</li>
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
    ("Measures what the question asks", "No: the score follows typicality, and a backward count ranks the parts nearly the same way (added 8 December 2026)"),
    ("Engages named criticism", "Yes: Weimann"),
    ("Quotations checked against the text analysed", "Yes"),
], ("weak", "Lowered from promising on 8 December 2026. The ranking can be reproduced, but RQ25 showed that it ranks how central a part is, so it does not answer which characters were followed. The afterlife link is weak and needs a stage-history measure. The next step is a measure that sets the years after each part against the years before it."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq07_prototypes_dead_ends.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Robert Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>,
ed. Robert Schwartz (Johns Hopkins UP, 1978), pp. 224, 230.</li>
</ul>"""
    C.page(SLUG, "Which characters were prototypes, and which dead ends?", "RQ7", body, "RQ7")


if __name__ == "__main__":
    main()
