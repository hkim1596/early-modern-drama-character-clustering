"""Case study — RQ13: Is there a measurable inflection near 1600?

Builds docs/case-studies/rq13-inflection-near-1600.html and
docs/case-studies/rq13_change_points.csv. Read-only with respect to data/.

Two measures per dated clustered character (play-adjusted space), fixed in advance:
  novelty       1 - mean similarity to its 5 nearest characters in a random
                sample of 100 characters from other plays first performed in
                the previous 20 years (equal pool size, so later characters are
                not penalised for having more predecessors); characters with
                fewer than 100 such predecessors are left out
  atypicality   1 - typicality (distance from own cluster centre)
Change point: the single year b (1582-1636) that best splits the characters
into "before b" and "from b" with different means (least squares). Tested
against 200 random reorderings of the years; a 95% bootstrap interval for b
from 200 resamples of characters.
The three datings in the register: Lunney 1585-95; the canonical account
c. 1600; Weimann and Bruster later 1590s and early 1600s.

Usage:  python code/case_studies/rq13_inflection_near_1600.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, table

SLUG = "rq13-inflection-near-1600"


def best_break(yy, v, lo=1582, hi=1636):
    bs = np.arange(lo, hi + 1)
    sse = []
    for b in bs:
        a, c = v[yy < b], v[yy >= b]
        sse.append(((a - a.mean()) ** 2).sum() + ((c - c.mean()) ** 2).sum())
    sse = np.array(sse)
    k = sse.argmin()
    return int(bs[k]), sse[k], ((v - v.mean()) ** 2).sum()


def main():
    t, sp, names = C.load()
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    y = T.yg.values
    rng = np.random.default_rng(42)
    nov = np.full(len(T), np.nan)
    for i in range(len(T)):
        pool = np.where(valid[i] & (y >= y[i] - 20))[0]
        if len(pool) < 100:
            continue
        p = rng.choice(pool, 100, replace=False)
        nov[i] = 1 - np.sort(S[i, p])[-5:].mean()
    T = T.assign(novelty=nov, atypicality=1 - T.centroid_sim)
    D = T[(T.yg >= 1576) & (T.yg <= 1642)]

    rows, curves = [], {}
    for m in ("novelty", "atypicality"):
        d = D[D[m].notna()]
        yy, v = d.yg.values, d[m].values
        b, s, s0 = best_break(yy, v)
        gain = 1 - s / s0
        perm = np.array([1 - best_break(yy, rng.permutation(v))[1] / s0 for _ in range(200)])
        boots = []
        for _ in range(200):
            k = rng.integers(0, len(v), len(v))
            boots.append(best_break(yy[k], v[k])[0])
        rows.append(dict(measure=m, characters=len(v), break_year=b,
                         ci_low=np.quantile(boots, .025), ci_high=np.quantile(boots, .975),
                         share_of_variance=gain, p=(np.sum(perm >= gain) + 1) / 201,
                         mean_before=v[yy < b].mean(), mean_after=v[yy >= b].mean()))
        g = d.groupby(d.yg // 5 * 5)[m].agg(["size", "mean"])
        g = g[g["size"] >= 50]
        curves[m] = g
    R = pd.DataFrame(rows)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(4).to_csv(C.OUT_DIR / "rq13_change_points.csv", index=False)
    print(R.round(4).to_string())
    n, a = R.iloc[0], R.iloc[1]

    def z(s):
        return (s - s.mean()) / s.std()
    fig = C.line_svg({"novelty": (curves["novelty"].index.values.astype(float), z(curves["novelty"]["mean"]).values),
                      "atypicality": (curves["atypicality"].index.values.astype(float), z(curves["atypicality"]["mean"]).values)},
                     ylab="5-year mean, standardised", xlab="first performance (5-year bins with 50+ characters)",
                     fmt="{:.1f}")
    D2 = D[D.novelty.notna()]
    most = D2[(D2.yg >= n.break_year) & (D2.yg < n.break_year + 10)].nlargest(6, "novelty")

    body = f"""
<div class="finding"><b>Finding.</b> The corpus places a small change between about 1595 and
1603. The best single break in novelty (how unlike its recent predecessors a character is)
falls at {n.break_year} (95% interval {n.ci_low:.0f} to {n.ci_high:.0f}). For atypicality
(distance from the cluster centre) it falls at {a.break_year} (interval {a.ci_low:.0f} to
{a.ci_high:.0f}). Both breaks are well beyond chance (p = {n.p:.3f}) but small: each explains
about {n.share_of_variance:.1%} and {a.share_of_variance:.1%} of the variation between
characters. The timing fits Weimann and Bruster's "later 1590s and early 1600s" and the usual
account of a change around 1600. It does not fit Lunney's 1585–95, and it does not fit the
view that there was no change. Novelty peaks in the 1600s and 1610s and falls back in the
1620s and 1630s.</div>

<h2>1. Question and claim</h2>
<p><b>RQ13 (status OPEN):</b> "The canonical development narrative … vs the no-development camp
(Stoll/Schücking; Belsey/Maus as retrojection critics) vs the rival re-datings (Lunney 1585–95;
Weimann–Bruster post-1598). Where does the corpus put the change-point, if anywhere?"</p>
<p><b>Claim tested:</b> there is a change point, and the three datings predict different years:
Lunney's 1585–95, the canonical c. 1600, Weimann and Bruster's late 1590s to early 1600s. The
no-development view predicts no break beyond chance.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Interactive map</b>: filter by decade to see the space fill. The Map's decades go by
the catalogued year, which is largely the year of printing (see
<a href="../methods.html">Methods</a>); this study dates a play by its first performance where
the catalogue records one.</li>
<li><b>Character pages</b>: typicality (whose complement is the atypicality used here).</li>
<li>This study adds the novelty measure and the change-point test.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All dated clustered characters first performed between 1576 and 1642 are used; novelty
needs at least 100 characters from other plays in the previous 20 years, which leaves out
the earliest years. Both measures and the test were fixed before any break was computed.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Measure", "Characters", "Break year", "95% interval", "Mean before", "Mean from break", "Variance explained", "p"],
       [(esc(r.measure), f"{r.characters:,}", r.break_year, f"{r.ci_low:.0f} to {r.ci_high:.0f}",
         f"{r.mean_before:.4f}", f"{r.mean_after:.4f}", f"{r.share_of_variance:.2%}", f"{r.p:.3f}")
        for r in R.itertuples()], num=(1, 2, 4, 5, 6, 7))}
<div class="fig">{fig}</div>
<p class="muted">Both curves are standardised so they can share an axis. Full table:
<a href="rq13_change_points.csv">rq13_change_points.csv</a>.</p>

<h2>5. Characters</h2>
<p>The most novel characters in the ten years from the break, by the measure above:</p>
{table(["Character", "Novelty"], [(who(t, r.character_id), f"{r.novelty:.3f}") for r in most.itertuples()], num=(1,))}

<h2>6. Criticism</h2>
<blockquote>"the new rhetoric of character … emerged in the years between 1585 and 1595"
<cite>Ruth Lunney, <i>Marlowe and the Popular Tradition</i>, p. 67</cite></blockquote>
<blockquote>"in the later 1590s and early 1600s, … an unprecedented depth of dramatic
character"<cite>Robert Weimann and Douglas Bruster, p. 179</cite></blockquote>
<p><b>Prediction and result.</b> The breaks at {a.break_year} and {n.break_year} fall in
Weimann and Bruster's window. Lunney's window ends where the novelty interval begins.</p>

<h2>7. Evidence</h2>
<p>Part 4: change points with intervals and the five-year curves.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> a small, dateable change in the late 1590s to early 1600s.</li>
<li><b>Size.</b> The change is small against the variation between characters; "inflection"
overstates it.</li>
<li><b>Survival and repertory.</b> The 1600s include many boys' company plays and printed
plays of the Chamberlain's and King's Men; a change in which plays survive could produce a
change in measures (RQ16, RQ33).</li>
<li><b>Measure.</b> Novelty here is speech novelty, not psychological depth; the critics'
"depth" is a further step.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes: two measures, one break model, permutation and bootstrap"),
    ("Result above chance", f"Yes (p = {n.p:.3f}), small"),
    ("Robust across measures", "Partly: both point estimates fall in 1595–1603, but the atypicality interval is wide"),
    ("Engages named criticism", "Yes: Lunney; Weimann and Bruster"),
    ("Quotations", "None; characters linked"),
], ("promising", "A dated break that matches one of the three critical datings. A control for which companies' plays survive would make it strong."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq13_inflection_near_1600.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Lunney (2002), p. 67; Robert Weimann and Douglas Bruster, p. 179 (as cited in the
project's RQ document of 2026-12-06).</li>
</ul>"""
    C.page(SLUG, "Is there a measurable change near 1600?", "RQ13", body, "RQ13")


if __name__ == "__main__":
    main()
