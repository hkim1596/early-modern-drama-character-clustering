"""Case study — RQ9: What is the tempo of imitation?

Builds docs/case-studies/rq09-tempo-of-imitation.html and
docs/case-studies/rq09_lags_by_type.csv. Read-only with respect to data/.

Links: every (earlier character -> later character) pair where the earlier one
is among the later one's 10 nearest earlier characters from other plays
(play-adjusted space; common.ancestor_graph).
  lag          later year - earlier year (performance-first dating)
  expected lag for each earlier character, the mean lag it would have if every
               later character chose its 10 at random among its eligible
               earlier characters (so an early character's long lags are not
               counted as slow imitation)
  difference   lag - expected lag; negative = followers came sooner than chance
Types (fixed in advance): Wiggins type words for clown, revenger, lover or
suitor, Vice, messenger, king (the register names clowns, revengers and
romantic leads). Bootstrap 95% intervals over links.

Added on 8 December 2026 (not fixed in advance): a second interval for each type
that resamples the earlier characters, each with all its links, because the links
of one earlier character are not independent. It has its own stream of random
numbers, so the intervals over links are computed as before.

Usage:  python code/case_studies/rq09_tempo_of_imitation.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq09-tempo-of-imitation"
TYPES = {"clown": r"\bclown", "revenger": r"\breveng|\bavenge",
         "lover or suitor": r"\bsuitor|\blover\b|\bwooer",
         "Vice": r"\b(?:the|a) vice\b(?![-\w])", "messenger": r"\bmessenger|\bnuntius",
         "king": r"\bking\b"}
CASE = "A11954.25::THERSITES"


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    y = T.yg.values
    rows = [(i, j, r + 1, y[j] - y[i]) for j in range(len(T))
            for r, i in enumerate(top[j][ok[j]])]
    L = pd.DataFrame(rows, columns=["anc", "child", "rank", "lag"])
    nE = valid.sum(1).astype(float)
    w = np.where(nE > 0, np.minimum(10, nE) / np.maximum(nE, 1), 0)
    W = valid * w[:, None]
    exp_lag = (W * (y[:, None] - y[None, :])).sum(0) / np.maximum(W.sum(0), 1e-9)
    L["expected"] = exp_lag[L.anc]
    L["diff"] = L.lag - L.expected
    rng = np.random.default_rng(42)

    def boot(v):
        b = [rng.choice(v, len(v)).mean() for _ in range(1000)]
        return np.quantile(b, .025), np.quantile(b, .975)

    rng_c = np.random.default_rng(9)          # the check added on 8 December 2026

    def boot_chars(l):
        g = [d.values for _, d in l.groupby("anc")["diff"]]
        b = [np.concatenate([g[q] for q in rng_c.integers(0, len(g), len(g))]).mean() for _ in range(2000)]
        return np.quantile(b, .025), np.quantile(b, .975), len(g)

    out = []
    for k, p in TYPES.items():
        mem = np.where(T.role_line.fillna("").str.contains(p, flags=re.I))[0]
        l = L[L.anc.isin(mem)]
        lo, hi = boot(l["diff"].values)
        clo, chi, n_with = boot_chars(l)
        out.append(dict(type=k, ancestors=len(mem), links=len(l), median_lag=l.lag.median(),
                        mean_lag=l.lag.mean(), expected=l.expected.mean(),
                        difference=l["diff"].mean(), ci_low=lo, ci_high=hi,
                        within_5_years=(l.lag <= 5).mean(), lag_90th=l.lag.quantile(.9),
                        with_links=n_with, char_low=clo, char_high=chi))
    R = pd.DataFrame(out)
    Rt = R.set_index("type")

    def apart(lo_, hi_):
        return sorted((a, b) for a in R.type for b in R.type if a < b
                      and (Rt.loc[a, hi_] < Rt.loc[b, lo_] or Rt.loc[b, hi_] < Rt.loc[a, lo_]))

    # what the finding says of the types
    assert (R.difference < 0).all()
    assert [k for k in R.type if Rt.ci_high[k] >= 0] == ["clown", "revenger", "messenger"]
    assert 0 < Rt.ci_high["clown"] < 0.01 and f"{Rt.ci_high['clown']:+.3f}" == "+0.005"
    assert apart("ci_low", "ci_high") == [("Vice", "clown"), ("Vice", "king")]
    assert apart("char_low", "char_high") == []
    assert [k for k in R.type if Rt.char_high[k] >= 0] == ["clown", "revenger", "messenger"]
    assert (Rt.ancestors["revenger"], Rt.ancestors["Vice"]) == (5, 9) and sorted(R.ancestors)[:2] == [5, 9]
    assert (Rt.with_links["revenger"], Rt.with_links["Vice"]) == (4, 9)
    lo_all, hi_all = boot(L["diff"].values)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(3).to_csv(C.OUT_DIR / "rq09_lags_by_type.csv", index=False)
    print(R.round(2).to_string(), L.lag.mean(), L.expected.mean(), lo_all, hi_all)

    i = T.index[T.character_id == CASE][0]
    lc = L[L.anc == i]
    case_hist = C.hist_svg(lc.lag.values, marks=[(lc.expected.iloc[0], "expected mean"),
                                                 (lc.lag.mean(), "observed mean")],
                           bins=20, left_label="years after", right_label="years after")
    all_hist = C.hist_svg(L["diff"].values, marks=[(0, "chance"), (L["diff"].mean(), "mean")],
                          bins=50, left_label="sooner than chance", right_label="later than chance")

    def lim(v):
        return f"{v:+.1f}" if abs(v) >= 0.05 else f"{v:+.3f}"

    # the page as published before 8 December 2026 (its csv): intervals over links and differences
    BEFORE = dict(ancestors=486, links=6326,
                  ci={"clown": (-1.857, -0.089), "revenger": (-10.441, 0.95), "lover or suitor": (-2.337, -0.597),
                      "Vice": (-6.455, -2.661), "messenger": (-2.6, 0.381), "king": (-1.974, -1.291)},
                  difference={"clown": -0.989, "revenger": -5.056, "lover or suitor": -1.49, "Vice": -4.531,
                              "messenger": -1.151, "king": -1.636})
    moved = max(abs(Rt.difference[k] - v) for k, v in BEFORE["difference"].items())
    assert moved < 0.5 and (int(R.ancestors.sum()), int(R.links.sum())) == (490, 6365)
    was_apart = [k for k, (lo_, hi_) in BEFORE["ci"].items() if lo_ > BEFORE["ci"]["Vice"][1]]
    assert was_apart == ["clown", "lover or suitor", "messenger", "king"]
    assert [k for k, (lo_, hi_) in BEFORE["ci"].items() if hi_ >= 0] == ["revenger", "messenger"]
    NOW = (f"{Rt.difference['clown']:+.1f} ({Rt.ci_low['clown']:+.1f} to {lim(Rt.ci_high['clown'])})",
           "Across 60,870 links", "between 0.9 and 5.1 years sooner")
    note = (f"The rows of the table on this page count {int(R.ancestors.sum())} earlier characters and "
            f"{int(R.links.sum()):,} links together, where they counted {BEFORE['ancestors']} and "
            f"{BEFORE['links']:,}, and no difference moved by as much as half a year. Over all characters the page "
            "counts 60,870 links (60,300). The finding gives the range of the six types as 0.9 to 5.1 years, where it "
            "said one to five years. One statement changes: the interval for clowns now has its "
            f"upper limit at zero ({Rt.ci_low['clown']:+.1f} to {lim(Rt.ci_high['clown'])} years; it was "
            f"{BEFORE['ci']['clown'][0]:+.1f} to {BEFORE['ci']['clown'][1]:+.1f}), so the finding names clowns beside "
            "revengers and messengers. One statement was inexact when the page was first published and is corrected: "
            "the finding said that the intervals of the types overlap, but the Vice's interval lay below those of "
            "clowns, lovers, messengers and kings then, and it lies below those of clowns and kings now. The finding "
            "now says so, and the table has a second interval that resamples the earlier characters (added on this "
            "date, not fixed in advance); with it the intervals of all six types overlap. The conclusion and the "
            "rating are the same.")

    body = f"""
<div class="finding"><b>Finding.</b> Followers come only a little sooner than a character's
date alone would predict. Across {len(L):,} links, the mean lag is
{L.lag.mean():.1f} years, against {L.expected.mean():.1f} expected
(difference {L['diff'].mean():+.1f} years, 95% interval {lo_all:+.1f} to {hi_all:+.1f}). The
types differ in raw lag (Vices' followers come {R.set_index('type').loc['Vice', 'mean_lag']:.0f}
years later on average, lovers' {R.set_index('type').loc['lover or suitor', 'mean_lag']:.0f}),
but almost all of that difference comes from when each type first appeared. After allowing for
date, the types are followed between {abs(R.difference).min():.1f} and {abs(R.difference).max():.1f} years sooner
than chance (for revengers and messengers the interval includes zero, and for clowns its upper limit
is at zero). In the table the Vice's interval lies below those of clowns and kings; when the earlier
characters are resampled instead of the links, the intervals of all six types overlap. The two largest
differences belong to the two smallest types (revengers, {Rt.ancestors['revenger']} earlier characters;
Vices, {Rt.ancestors['Vice']}). The data do not establish a type-specific tempo.</div>
{C.records_note(note, now=NOW)}

<h2>1. Question and claim</h2>
<p><b>RQ9 (status OPEN):</b> "How quickly does a hit character spawn followers, how long does a
line stay productive, and do tempos differ by type (clowns vs revengers vs romantic leads)?"</p>
<p><b>Claim tested:</b> imitation has a tempo, and it differs by type. <b>Counts for it:</b> lags
well below what dates alone predict, and different by type. <b>Counts against it:</b> lags close
to the date-based expectation for every type.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster page</b>: the roster in date order and the decade strip show when a region
fills.</li>
<li><b>Character page</b>: the first-performance year used here.</li>
<li>The RQ7 case study lists the descendants of each prototype.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All links in the play-adjusted graph are used. The types are fixed Wiggins words; the
register names clowns, revengers and romantic leads, and the study adds the Vice, messengers
and kings for comparison. Only five characters are called revengers in their Wiggins lines,
so that type is small. The character in part 5 is RQ7's case, Thersites.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Type", "Earlier characters", "Links", "Mean lag (years)", "Expected", "Difference (95% interval)",
        "Interval when earlier characters are resampled", "Within 5 years", "90th percentile"],
       [(esc(r.type), r.ancestors, f"{r.links:,}", f"{r.mean_lag:.1f}", f"{r.expected:.1f}",
         f"{r.difference:+.1f} ({r.ci_low:+.1f} to {lim(r.ci_high)})", f"{r.char_low:+.1f} to {lim(r.char_high)}",
         f"{r.within_5_years:.0%}", f"{r.lag_90th:.0f}")
        for r in R.itertuples()], num=(1, 2, 3, 4, 7, 8))}
<p class="muted">Full table: <a href="rq09_lags_by_type.csv">rq09_lags_by_type.csv</a>. The interval in the sixth
column resamples the links, as fixed for this study. The links of one earlier character are not independent, so
the seventh column, added on 8 December 2026 and not fixed in advance, resamples the earlier characters, each with
all its links. An earlier character without a link enters neither interval
({Rt.with_links['revenger']} of the {Rt.ancestors['revenger']} revengers have a link). A limit printed with
three decimals is one that would round to zero.</p>
<h3>All links: lag minus expected lag</h3>
<div class="fig">{all_hist}</div>

<h2>5. Characters</h2>
<p>{who(t, CASE)}: {clus(t, names, CASE)}. His {len(lc)} followers come a mean
{lc.lag.mean():.1f} years after him, against {lc.expected.iloc[0]:.1f} expected from his date.
{(lc.lag <= 10).mean():.0%} of them appear within ten years; the last appears in
{int(lc.lag.max() + T.yg[i])}.</p>
<div class="fig">{case_hist}</div>
<p>See RQ7 for the list of his followers and quotations.</p>

<h2>6. Criticism</h2>
<blockquote>by 1600 Falstaff or Oldcastle appeared "in at least seven distinct
productions"<cite>Deutermann, "The Persons of the Play" (<i>PMLA</i>, 2025), p. 394</cite></blockquote>
<p><b>Prediction.</b> A hit like Falstaff should produce a burst of imitations within a few
years. The corpus shows bursts of that kind for single characters (Thersites), but on average
a character's followers arrive barely sooner than chance.</p>

<h2>7. Evidence</h2>
<p>Part 4 gives the corpus distribution; part 5 gives one character's followers by year.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> type-specific tempo. Raw differences between types reflect their
dates of origin. The Vice's larger difference after allowing for date rests on
{Rt.ancestors['Vice']} earlier characters, and its interval overlaps the others' when the
characters are resampled.</li>
<li><b>Supported, weakly:</b> followers come slightly sooner than chance, which fits either
imitation or a shared period style.</li>
<li><b>Dating.</b> Performance dates are often estimates within a range of years, which blurs
lags under five years.</li>
<li><b>Survival.</b> Lost plays would add links (RQ33).</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes"),
    ("Result above chance", f"Only slightly ({abs(L['diff'].mean()):.1f} years sooner than chance overall)"),
    ("Controls for date of origin", "Yes: expected lag per earlier character"),
    ("Engages named criticism", "Yes: Deutermann"),
    ("Quotations", "None here; see RQ7"),
], ("weak", "The result is mainly negative: no type-specific tempo. It is worth reporting as a caution against reading raw lags."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq09_tempo_of_imitation.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Deutermann, "The Persons of the Play", p. 394 (file in References).</li>
</ul>"""
    C.page(SLUG, "What is the tempo of imitation?", "RQ9", body, "RQ9")


if __name__ == "__main__":
    main()
