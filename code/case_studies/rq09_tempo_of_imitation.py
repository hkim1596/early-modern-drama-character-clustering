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

    out = []
    for k, p in TYPES.items():
        mem = np.where(T.role_line.fillna("").str.contains(p, flags=re.I))[0]
        l = L[L.anc.isin(mem)]
        lo, hi = boot(l["diff"].values)
        out.append(dict(type=k, ancestors=len(mem), links=len(l), median_lag=l.lag.median(),
                        mean_lag=l.lag.mean(), expected=l.expected.mean(),
                        difference=l["diff"].mean(), ci_low=lo, ci_high=hi,
                        within_5_years=(l.lag <= 5).mean(), lag_90th=l.lag.quantile(.9)))
    R = pd.DataFrame(out)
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

    body = f"""
<div class="finding"><b>Finding.</b> Followers come only a little sooner than a character's
date alone would predict. Across {len(L):,} links, the mean lag is
{L.lag.mean():.1f} years, against {L.expected.mean():.1f} expected
(difference {L['diff'].mean():+.1f} years, 95% interval {lo_all:+.1f} to {hi_all:+.1f}). The
types differ in raw lag (Vices' followers come {R.set_index('type').loc['Vice', 'mean_lag']:.0f}
years later on average, lovers' {R.set_index('type').loc['lover or suitor', 'mean_lag']:.0f}),
but almost all of that difference comes from when each type first appeared. After allowing for
date, the types are followed between one and five years sooner than chance (for messengers
and revengers the interval includes zero), and their intervals overlap. The data show no type-specific tempo.</div>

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
{table(["Type", "Earlier characters", "Links", "Mean lag (years)", "Expected", "Difference (95% interval)", "Within 5 years", "90th percentile"],
       [(esc(r.type), r.ancestors, f"{r.links:,}", f"{r.mean_lag:.1f}", f"{r.expected:.1f}",
         f"{r.difference:+.1f} ({r.ci_low:+.1f} to {r.ci_high:+.1f})", f"{r.within_5_years:.0%}", f"{r.lag_90th:.0f}")
        for r in R.itertuples()], num=(1, 2, 3, 4, 6, 7))}
<p class="muted">Full table: <a href="rq09_lags_by_type.csv">rq09_lags_by_type.csv</a>.</p>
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
dates of origin.</li>
<li><b>Supported, weakly:</b> followers come slightly sooner than chance, which fits either
imitation or a shared period style.</li>
<li><b>Dating.</b> Performance dates are often estimates within a range of years, which blurs
lags under five years.</li>
<li><b>Survival.</b> Lost plays would add links (RQ33).</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes"),
    ("Result above chance", "Only slightly (one to two years sooner than chance overall)"),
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
