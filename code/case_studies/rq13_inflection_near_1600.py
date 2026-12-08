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

Added on 8 December 2026 (not fixed in advance). When the catalogue records of
23 texts were corrected (PROVENANCE_LOG Entry 022), 57 more parts had a year,
and five of the six names in the list of the most novel characters changed.
The measure draws a random sample for each character, and one stream of random
numbers serves the whole script, so every draw changes when the set of dated
parts changes. The whole computation is therefore repeated with four other
streams (SEEDS_CHECK). The page reports what is the same in all five and what
is not. The figures of the page itself are those of stream 42, as before.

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


SEEDS_CHECK = (1, 2, 3, 4)


def one_run(T, S, valid, seed):
    """Novelty, the two breaks, the five-year curves and the six most novel characters for one stream of random numbers."""
    y = T.yg.values
    rng = np.random.default_rng(seed)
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
    D2 = D[D.novelty.notna()]
    b = R.iloc[0].break_year
    most = D2[(D2.yg >= b) & (D2.yg < b + 10)].nlargest(6, "novelty")
    return R, curves, most, nov


def main():
    t, sp, names = C.load()
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    R, curves, most, nov = one_run(T, S, valid, 42)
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

    # ---- the same computation with four other streams of random numbers (added 8 December 2026; not fixed in advance)
    runs = {42: (R, most, nov)}
    for sd in SEEDS_CHECK:
        R_, _, most_, nov_ = one_run(T, S, valid, sd)
        runs[sd] = (R_, most_, nov_)
    seeds = list(runs)
    nv = {sd: runs[sd][0].iloc[0] for sd in seeds}
    at = {sd: runs[sd][0].iloc[1] for sd in seeds}
    assert {int(x.break_year) for x in nv.values()} == {1603} and {int(x.break_year) for x in at.values()} == {1595}
    assert {(round(float(x.ci_low)), round(float(x.ci_high))) for x in nv.values()} == {(1595, 1603)}
    assert {round(float(x.ci_low)) for x in at.values()} == {1590, 1591} and {round(float(x.ci_high)) for x in at.values()} == {1604, 1605}
    assert all(abs(x.p - 1 / 201) < 1e-9 for x in list(nv.values()) + list(at.values()))      # the smallest p that 200 reorderings can give
    gains = sorted(float(x.share_of_variance) for x in nv.values())
    assert 0.009 < gains[0] < 0.0095 and 0.0125 < gains[-1] < 0.0135
    assert len({round(float(x.share_of_variance), 6) for x in at.values()}) == 1              # atypicality draws no sample
    pairs = [(a_, b_) for i_, a_ in enumerate(seeds) for b_ in seeds[i_ + 1:]]
    shared = [len(set(runs[a_][1].character_id) & set(runs[b_][1].character_id)) for a_, b_ in pairs]
    rho = []
    for a_, b_ in pairs:
        x_, y_ = pd.Series(runs[a_][2]), pd.Series(runs[b_][2])
        ok_ = x_.notna() & y_.notna()
        rho.append(float(x_[ok_].rank().corr(y_[ok_].rank())))
    assert len(pairs) == 10 and max(shared) <= 2 and 0.74 < min(rho) and max(rho) < 0.77
    # The page published before the catalogue records were corrected (stream 42, 5,638 characters) listed Schoolmaster,
    # Gentleman, George, Graccus, Getica and Caligula. Only Caligula is in the list now.
    assert int(n.characters) == 5695 and most.character_id.str.split("::").str[1].tolist() == \
        ["LEOFSTAN", "DEVIL", "1 SENATOR", "SERVULUS", "CALIGULA", "FEE-SIMPLE"]
    assert (f"{n.share_of_variance:.1%}", f"{a.share_of_variance:.1%}", f"{a.ci_high:.0f}") == ("1.1%", "0.4%", "1605")
    records_note = C.records_note(
        "57 more parts have a year of first performance and the parts of 14 texts have another year, so "
        f"{int(n.characters):,} characters are in the test (5,638 before). The two breaks fall at the same years, "
        f"{n.break_year} and {a.break_year}, with the same p, and the means in the table moved in the fourth decimal. "
        "Three statements of the page changed. The interval of the "
        f"atypicality break now ends at {a.ci_high:.0f} (1619 before). The two breaks explain "
        f"{n.share_of_variance:.1%} and {a.share_of_variance:.1%} of the variation (1.0% and 0.3% before). Five of the six "
        "names in the list of the most novel characters are new. A check added for this correction (part 5) shows that "
        "the list, and within narrow limits the first percentage, depend on the random sample that the measure draws; "
        "the break years, the interval of the novelty break and p do not. The reading and the rating are unchanged.")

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
{records_note}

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
<p>Characters with the highest novelty in the ten years from the break, in the random draw
that this page uses:</p>
{table(["Character", "Novelty"], [(who(t, r.character_id), f"{r.novelty:.3f}") for r in most.itertuples()], num=(1,))}
<p><b>How far the figures depend on the random draw</b> (added 8 December 2026; not fixed in
advance). Novelty compares a character with a random sample of 100 predecessors, and the samples
are drawn again whenever the set of dated parts changes. The whole computation was repeated with
four other draws. In all five the break in novelty fell at {n.break_year} with the interval
{n.ci_low:.0f} to {n.ci_high:.0f}, the break in atypicality fell at {a.break_year} with an
interval from 1590 or 1591 to 1604 or 1605, and p was {n.p:.3f}. The share of the variation that
the novelty break explains ranged from {gains[0]:.1%} to {gains[-1]:.1%}. The list of six does
not hold: any two of the five draws share at most {max(shared)} of the six names, and the
novelty values of two draws agree at a rank correlation of {min(rho):.2f} to {max(rho):.2f}.
The six names above are examples of high values in one draw. They are not the six most novel
parts of the corpus, and no claim about a single character should rest on this measure.</p>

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
    ("Robust across measures", f"Partly: both point estimates fall in 1595–1603; the atypicality interval is the wider one ({a.ci_low:.0f} to {a.ci_high:.0f})"),
    ("The same in other random draws", "Break years, the interval of the novelty break and p: yes, in five draws. The list of the most novel characters: no (part 5)"),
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
