"""Case study — RQ12: Do archetypes have birthdates, peaks, and extinctions?

Builds docs/case-studies/rq12-birthdates-and-extinctions.html and
docs/case-studies/rq12_cluster_periods.csv. Read-only with respect to data/.

Two dating rules, because the register's figures used a different one:
  performance-first  first-performance year, else catalogued year (the site's
                     rule, used in every other case study)
  catalogued         the year field of the table (mostly the printed edition)
Tests fixed in advance:
  1. cluster x period (before 1590, 1590-1609, 1610-1642): chi-square and
     Cramer's V, with lift = share in the period / the period's share overall
  2. each cluster's share by decade (1560s-1630s; earlier years pooled) and
     its peak decade
  3. diversity per decade: entropy of the cluster distribution in random
     samples of 150 characters per decade (500 draws), so that decades with
     more surviving plays do not look more diverse

Usage:  python code/case_studies/rq12_birthdates_and_extinctions.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

import common as C
from common import esc, tag, who, clink, table

SLUG = "rq12-birthdates-and-extinctions"
SHOW = [2, 15, 22, 4, 19, 20]


def period_table(d, col):
    per = pd.cut(d[col], [0, 1589, 1609, 1700], labels=["before 1590", "1590-1609", "1610-1642"])
    ct = pd.crosstab(d.cluster, per)
    chi = chi2_contingency(ct)
    v = float(np.sqrt(chi[0] / (len(d) * 2)))
    share = ct.div(ct.sum(axis=1), axis=0)
    base = ct.sum(axis=0) / ct.values.sum()
    lift = share / base
    lift["median_year"] = d.groupby("cluster")[col].median()
    return lift, chi[1], v


def main():
    t, sp, names = C.load()
    T = t[t.clustered].copy()
    T["catalogued"] = C._year(T.year)
    d1 = T[T.yg.notna()]
    d2 = T[T.catalogued.notna()]
    L1, p1, v1 = period_table(d1, "yg")
    L2, p2, v2 = period_table(d2, "catalogued")
    out = L1.add_suffix(" (performance)").join(L2.add_suffix(" (catalogued)"))
    out.insert(0, "name", [names[k] for k in out.index])
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(3).to_csv(C.OUT_DIR / "rq12_cluster_periods.csv")

    d1 = d1.assign(dec=(d1.yg.clip(lower=1559) // 10 * 10).astype(int))
    decs = sorted(d1.dec.unique())
    shares = pd.crosstab(d1.dec, d1.cluster, normalize="index")
    peak = shares.idxmax()
    rng = np.random.default_rng(42)
    ent = []
    for dcd in decs:
        lab = d1[d1.dec == dcd].cluster.values
        if len(lab) < 150:
            ent.append((dcd, len(lab), np.nan, np.nan, np.nan))
            continue
        e = []
        for _ in range(500):
            s = rng.choice(lab, 150, replace=False)
            p = np.bincount(s, minlength=25) / 150
            p = p[p > 0]
            e.append(-(p * np.log2(p)).sum())
        ent.append((dcd, len(lab), np.mean(e), np.quantile(e, .025), np.quantile(e, .975)))
    E = pd.DataFrame(ent, columns=["decade", "n", "entropy", "lo", "hi"])
    print(E.round(3).to_string(), p1, v1, p2, v2)

    early = L1.sort_values("before 1590", ascending=False).head(4).index
    late = L1.sort_values("1610-1642", ascending=False).head(4).index

    def lrow(k):
        return (clink(names, k), f"{L1.loc[k, 'before 1590']:.2f}", f"{L1.loc[k, '1590-1609']:.2f}",
                f"{L1.loc[k, '1610-1642']:.2f}", f"{L1.loc[k, 'median_year']:.0f}",
                f"{L2.loc[k, 'median_year']:.0f}", str(int(peak[k])) + "s")

    allrows = [lrow(k) for k in L1.sort_values("median_year").index]
    xs = np.array(decs, float)
    fig = C.line_svg({f"{k} {names[k]}": (xs, shares[k].reindex(decs).values * 100) for k in SHOW[:4]},
                     ylab="% of characters in the decade", xlab="decade (performance-first)",
                     fmt="{:.0f}")
    Ev = E.dropna()
    efig = C.line_svg({"entropy": (Ev.decade.values.astype(float), Ev.entropy.values)},
                      ylab="bits (sample of 150)", xlab="decade", fmt="{:.2f}")

    # median year of each cluster, by first performance and by catalogued year, as published before 8 December 2026
    BEFORE = {0: (1606.0, 1612.0), 1: (1607.0, 1611.0), 2: (1603.0, 1606.0), 3: (1605.5, 1607.5), 4: (1609.5, 1620.0), 5: (1605.0, 1609.0), 6: (1607.0, 1613.0), 7: (1606.0, 1611.0), 8: (1605.0, 1608.0), 9: (1607.0, 1611.5), 10: (1604.0, 1608.0), 11: (1605.0, 1608.0), 12: (1606.0, 1613.0), 13: (1604.0, 1608.0), 14: (1606.0, 1609.0), 15: (1604.0, 1609.0), 16: (1605.5, 1610.0), 17: (1605.0, 1609.0), 18: (1606.0, 1611.0), 19: (1608.5, 1619.0), 20: (1609.0, 1621.0), 21: (1606.0, 1612.0), 22: (1604.0, 1607.0), 23: (1606.5, 1613.0), 24: (1608.5, 1615.0)}
    mv1 = [k for k, v in BEFORE.items() if L1.loc[k, "median_year"] != v[0]]
    mv2 = [k for k, v in BEFORE.items() if L2.loc[k, "median_year"] != v[1]]
    assert (len(mv1), len(mv2)) == (6, 6), (mv1, mv2)
    assert max(abs(L1.loc[k, "median_year"] - v[0]) for k, v in BEFORE.items()) <= 1
    assert max(abs(L2.loc[k, "median_year"] - v[1]) for k, v in BEFORE.items()) <= 1
    assert (len(d1), len(d2), f"{v1:.3f}", f"{v2:.3f}") == (6097, 6097, "0.104", "0.113") and max(p1, p2) < 0.001
    # the finding's statements about single clusters and decades
    assert set(early) == {2, 24, 22, 15} and set(late) == {4, 20, 19, 24}
    assert all(L1.loc[k, "before 1590"] > 1.2 and L1.loc[k, "1610-1642"] < 0.9 for k in (2, 15, 22, 10))
    assert all(L1.loc[k, "1610-1642"] > 1.15 for k in (4, 20, 19, 24))
    per_dec = pd.crosstab(d1.dec, d1.cluster).loc[1580:1630]
    assert per_dec.shape == (6, 25) and per_dec.values.min() >= 6, per_dec.values.min()
    e6 = E[(E.decade >= 1580) & (E.decade <= 1630)]
    assert len(e6) == 6 and e6.entropy.max() - e6.entropy.min() < 0.1 and e6.lo.max() < e6.hi.min()
    assert 1619 <= L2.loc[20, "median_year"] <= 1622 and 8 <= L2.loc[20, "median_year"] - L1.loc[20, "median_year"] <= 13
    NOTE = (f"{len(d1):,} clustered characters have a date, where 6,040 had. The link between cluster and period is "
            f"V = {v1:.3f} by first performance (0.105 before) and {v2:.3f} by catalogued year (0.114), so the finding "
            "prints 0.10 where it printed 0.11. The median year of six clusters by first performance, and of six by "
            "catalogued year, moved by half a year or one year. The same four clusters are the most over-represented "
            "before 1590 and the same four from 1610. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Regions of the space have dates, but weak ones. The link
between cluster and period is real (Cramér's V {v1:.2f}, p &lt; 0.001) and small. Allegory,
devils and Vices, ghosts and mourners are early-rooted: they are over-represented before 1590
and thin out afterwards. Constant ladies, conjurers, the tragicomic sufferers and the gods are
late. No region is born or dies inside the period: every cluster has at least six members in
every decade from the 1580s to the 1630s. Diversity does not change: in equal samples, the spread of characters over
clusters is much the same in every decade from the 1580s to the 1630s. The register's late
medians (about 1620 for {esc(names[20].lower())}) come from catalogued (mostly print) dates; with
first-performance dates the same clusters are late, but by about a decade less.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ12 (status EVIDENCE):</b> "Are types historically rooted rather than timeless, and does
the space diversify or consolidate across 1576–1642?"</p>
<p><b>Claim tested:</b> regions have birthdates, peaks and extinctions, and the space changes in
diversity. <b>Counts for it:</b> clusters confined to periods, and entropy that rises or falls.
<b>Counts against it:</b> every cluster present throughout, and flat entropy.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b>: the decade strip on each page shows the cluster's share of dated
members against the corpus.</li>
<li><b>Interactive map</b>: the decade filter.</li>
<li>The strip and the Map's decades go by the catalogued year, which is largely the year of
printing (see <a href="../methods.html">Methods</a>). This study dates a play by its first
performance where the catalogue records one, and Part 4 gives the results under both rules.</li>
<li>This study adds the test, the two dating rules and the diversity measure.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All clustered characters with a date are used: {len(d1):,} by first performance and
{len(d2):,} by catalogued year. Periods were fixed in advance at 1590 and 1610, the register's own
cut points.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Cluster", "Lift before 1590", "1590–1609", "1610–1642", "Median year (performance)", "Median year (catalogued)", "Peak decade"],
       allrows, num=(1, 2, 3, 4, 5))}
<p class="muted">Lift 1 = the cluster's share of the period equals its share of the corpus.
Performance dating: p = {p1:.1e}, V = {v1:.3f}. Catalogued dating: p = {p2:.1e}, V = {v2:.3f}.
Full table: <a href="rq12_cluster_periods.csv">rq12_cluster_periods.csv</a>.</p>
<h3>Share by decade for two early and two late clusters</h3>
<div class="fig">{fig}</div>
<h3>Diversity by decade (entropy of the cluster distribution, samples of 150)</h3>
<div class="fig">{efig}</div>
{table(["Decade", "Characters", "Entropy (bits)", "95% range"],
       [(f"{int(r.decade)}s", r.n, f"{r.entropy:.2f}" if pd.notna(r.entropy) else "too few",
         f"{r.lo:.2f} to {r.hi:.2f}" if pd.notna(r.entropy) else "") for r in E.itertuples()], num=(1, 2))}
<p class="muted">The maximum for 25 clusters is {np.log2(25):.2f} bits.</p>

<h2>5. Characters</h2>
<p>The most typical members of each cluster come from across the period. In the
earliest-rooted cluster, {clink(names, int(early[0]))}, they include Counsel in
<i>Cambises</i> (1561) and God's Promise in <i>Like Will to Like</i> (1568), but also Harmony in
the Inner Temple masque (1619). In {clink(names, 4)}, one of the latest, they include Penelope in
Shirley's <i>The Gamester</i> (1633) and Julia in <i>The Duchess of Malfi</i> (1614), but also
the Queen in <i>Cambises</i> (1561). A region's date is a matter of proportion, not of
presence.</p>

<h2>6. Criticism</h2>
<blockquote>"the new rhetoric of character … emerged in the years between 1585 and 1595"
<cite>Ruth Lunney, <i>Marlowe and the Popular Tradition</i>, p. 67</cite></blockquote>
<p><b>Prediction.</b> A new rhetoric of character in 1585–95 should leave early-rooted clusters
behind. The early clusters here (allegory, devils, ghosts) do decline after 1590, but none
disappears: they become masque, pageant and supernatural voices. RQ13 tests the timing.</p>

<h2>7. Evidence</h2>
<p>Part 4: period lifts under both dating rules, decade curves, and diversity with sampling
ranges.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> regions have dates in a weak sense (early-rooted and late clusters).</li>
<li><b>Not supported:</b> births and extinctions within the period, or a change in diversity.</li>
<li><b>Dating.</b> The choice of dating rule moves medians by about a decade; any claim about
when a type peaks must say which rule it uses.</li>
<li><b>Survival.</b> Early drama survives in fewer, and different, texts (interludes printed
for reading and acting by small troupes), which shapes what "early" looks like (RQ33).</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes: periods from the register; entropy in equal samples"),
    ("Result above chance", f"Yes for cluster and period (p &lt; 0.001), but small (V {v1:.2f})"),
    ("Robust to the dating rule", "The order of clusters is; the medians are not"),
    ("Engages named criticism", "Yes: Lunney"),
    ("Quotations", "None; rosters linked"),
], ("promising", "The early and late regions are clear and the no-extinction result is useful. The register's medians need to be restated with performance dates."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq12_birthdates_and_extinctions.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Lunney (2002), p. 67.</li>
</ul>"""
    C.page(SLUG, "Do archetypes have birthdates, peaks and extinctions?", "RQ12", body, "RQ12")


if __name__ == "__main__":
    main()
