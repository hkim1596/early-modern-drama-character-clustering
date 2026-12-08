"""Case study — RQ16: Do indoor playhouses, boy companies, and the Fletcherian
turn create new regions?

Builds docs/case-studies/rq16-late-institutions.html and
docs/case-studies/rq16_marker_lifts.csv. Read-only with respect to data/.

Four markers, fixed in advance, on clustered characters dated 1600 or later:
  boy companies        company name contains "Children of"
  indoor, adult        theater_type is "Indoor" and the company is not a boy company
                       (theater_type is recorded for a minority of plays)
  tragicomedy          genre contains "Tragicomedy"
  Fletcher             author field contains "Fletcher"
Tests fixed in advance:
  1. new territory: distance from earlier drama = 1 - mean cosine similarity
     to the 10 nearest characters dated before 1600 (play-adjusted space),
     with decade and log length removed by least squares; marker against
     the rest, by character and by play (Mann-Whitney)
  2. concentration: for each marker, its share of each cluster's post-1600
     members and the lift over its overall share; a marker that made a new
     region would fill most of some cluster
Follow-up checks on the boy companies, added after the first results (not
fixed in advance):
  a. boy companies against adult playing companies only (company name contains
     "Men" or "Company"; masques, unacted and unassigned plays left out), for
     all years from 1600 and for 1600-1613, the years in which the boy
     companies were active
  b. within author: for each author with plays for both kinds of company from
     1600 on, mean play-level distance in boy-company plays minus the same
     for adult-company plays (Wilcoxon signed-rank). Collaborations count
     under each author named, so the comparisons are not independent.

Usage:  python code/case_studies/rq16_late_institutions.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, wilcoxon

import common as C
from common import tag, who, clink, table

SLUG = "rq16-late-institutions"
AUTHORS = ["Jonson", "Chapman", "Middleton", "Marston", "Dekker", "Beaumont", "Fletcher", "Day",
           "Field", "Webster", "Heywood", "Shakespeare", "Sharpham", "Barry", "Armin", "Markham",
           "Machin", "Mason"]
MARKERS = [("boys", "Boy companies"), ("indoor", "Indoor playhouse, adult company"),
           ("tc", "Tragicomedy"), ("fletch", "Fletcher")]


def main():
    t, sp, names = C.load()
    X = sp["adj"]
    T = t[t.clustered & t.yg.notna()].copy()
    T["pos"] = T.index
    T["boys"] = T.company.fillna("").str.contains("Children of")
    T["adult"] = T.company.fillna("").str.contains(r"Men\b|Company", regex=True) & ~T.boys
    T["indoor"] = T.theater_type.eq("Indoor") & ~T.boys
    T["tc"] = T.genre.fillna("").str.contains("Tragicomedy")
    T["fletch"] = T.author.fillna("").str.contains("Fletcher")
    early = T[T.yg < 1600]
    late = T[T.yg >= 1600].copy()
    S = X[late.pos.values] @ X[early.pos.values].T
    late["dist"] = 1 - np.sort(S, axis=1)[:, -10:].mean(1)
    late["dec"] = (late.yg // 10 * 10).astype(int)
    Z = np.column_stack([pd.get_dummies(late.dec).astype(float).values, np.log(late.n_words.values)])
    beta = np.linalg.lstsq(Z, late.dist.values, rcond=None)[0]
    late["res"] = (late.dist.values - Z @ beta) / late.dist.std()
    plays = late.groupby("TCP").agg(res=("res", "mean"), **{m: (m, "first") for m, _ in MARKERS})

    rows, lifts = [], {}
    for m, label in MARKERS:
        a, b = late[late[m]].res, late[~late[m]].res
        pa, pb = plays[plays[m]].res, plays[~plays[m]].res
        share = late.groupby("cluster")[m].mean()
        lift = share / late[m].mean()
        lifts[label] = lift
        top = lift.sort_values(ascending=False)
        rows.append(dict(m=m, label=label, n=int(late[m].sum()), n_plays=int(plays[m].sum()),
                         diff=float(a.mean() - b.mean()), p=float(mannwhitneyu(a, b).pvalue),
                         pdiff=float(pa.mean() - pb.mean()), pp=float(mannwhitneyu(pa, pb).pvalue),
                         overall=float(late[m].mean()), max_k=int(share.idxmax()), max_share=float(share.max()),
                         top=[(int(k), float(v)) for k, v in top.head(3).items()],
                         low=[(int(k), float(v)) for k, v in top.tail(2).items()]))
    R = pd.DataFrame(rows).set_index("m")

    # follow-up checks on the boy companies (added after the first results)
    fb, fa = late[late.boys], late[late.adult]
    fa13 = fa[fa.yg <= 1613]
    pb_, pa_, pa13 = (g.groupby("TCP").res.mean() for g in (fb, fa, fa13))
    F = dict(n_adult=len(pa_), n_adult13=len(pa13),
             d_all=float(pb_.mean() - pa_.mean()), p_all=float(mannwhitneyu(pb_, pa_).pvalue),
             d_13=float(pb_.mean() - pa13.mean()), p_13=float(mannwhitneyu(pb_, pa13).pvalue))
    arows = []
    for au in AUTHORS:
        sa = late[late.author.fillna("").str.contains(au)]
        b_, a_ = sa[sa.boys].groupby("TCP").res.mean(), sa[sa.adult].groupby("TCP").res.mean()
        if len(b_) and len(a_):
            arows.append(dict(author=au, boy_plays=len(b_), adult_plays=len(a_),
                              boys=float(b_.mean()), adult=float(a_.mean())))
    A = pd.DataFrame(arows)
    A["diff"] = A.boys - A.adult
    w = wilcoxon(A["diff"])
    # authors of the boy-company plays: the display author, or, where that is empty, the
    # catalogue author column of the same table (read only; the metadata is not changed)
    big4 = "Jonson|Marston|Chapman|Middleton"
    bp = late[late.boys].drop_duplicates("TCP")
    by_display = bp.author.fillna("").str.contains(big4)
    by_catalogue = (bp.author.fillna("") == "") & bp["Author"].fillna("").astype(str).str.contains(big4)
    n_big4, n_cat = int((by_display | by_catalogue).sum()), int(by_catalogue.sum())
    n_noauthor = int((bp.author.fillna("") == "").sum())
    print(F, "\n", A.round(3).to_string(), "\n", w, n_big4, n_cat, n_noauthor)
    L = pd.DataFrame(lifts)
    L.insert(0, "name", [names[k] for k in L.index])
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    L.round(3).to_csv(C.OUT_DIR / "rq16_marker_lifts.csv")
    print(R.drop(columns=["label"]).to_string())
    print(L.round(2).to_string())
    by = R.loc["boys"]
    lb = lifts["Boy companies"]
    boys_top = late[late.boys & (late.n_words >= 1000)].nlargest(6, "res")
    cov = float(t[t.clustered & t.yg.notna() & (t.yg >= 1600)].theater_type.notna().mean())
    c19 = late[late.cluster == 19]

    fig = C.bars_svg([r.label for r in R.itertuples()], [r.diff for r in R.itertuples()],
                     fmt="{:+.2f}", ref=0.0, ref_label="same distance as other parts of the same decade and length")

    # Corrected catalogue records (PROVENANCE_LOG Entry 022). Figures "before" are those of the page as published before.
    jon = A.set_index("author").loc["Jonson"]
    assert len(A) == 8 and int((A["diff"] > 0).sum()) == 7 and jon["diff"] < 0 and int(jon.adult_plays) == 10
    assert f"{w.pvalue:.3f}" == "0.055" and f"{jon['diff']:+.2f}" == "-0.34"
    assert int(len(late)) == 4087 and late.TCP.nunique() == 307
    records_note = C.records_note(
        f"{len(late):,} clustered parts in {late.TCP.nunique()} plays are dated 1600 or later (4,030 in 300 before). "
        "The figures of the tests fixed in advance moved a little, and the tests read the same. One follow-up check "
        "reads differently. Within authors, Jonson now has "
        f"{int(jon.adult_plays)} dated plays for adult companies (9 before) and his difference is &minus;{abs(jon['diff']):.2f} "
        "(&minus;0.27 before). Seven of the eight authors still have more distant parts in their boy-company plays, but the "
        f"signed-rank test over the eight gives p = {w.pvalue:.3f}, where the page had 0.023. The verdict no longer says "
        "that the boy-company difference holds in three comparisons. Two figures of the finding print differently: no "
        "cluster draws more than 28% of its post-1600 members from one marker (29%), and the difference for the boy "
        "companies by play has p = 0.044 (0.041). The rating is unchanged.",
        now=("No cluster draws more than 28%", "+0.10 by play, p = 0.044"))

    body = f"""
<div class="finding"><b>Finding.</b> None of the four late-period markers fills a region of its
own. No cluster draws more than {R.max_share.max():.0%} of its post-1600 members from any one
of them. Parts written for the boy companies are slightly further from pre-1600 drama than
other parts of the same decade and length ({by['diff']:+.2f} standard deviations by character,
p &lt; 0.001; {by.pdiff:+.2f} by play, p = {by.pp:.3f}). The difference is larger against
adult-company plays of the same years ({F['d_13']:+.2f} by play, p &lt; 0.001), and
{int((A['diff'] > 0).sum())} of the {len(A)} authors who wrote for both kinds of company show
it. Parts for adult companies at indoor playhouses, parts in tragicomedies, and parts in
Fletcher's plays are not further from earlier drama than their contemporaries. The late changes
appear as shifts of emphasis among existing regions, not as new regions.</div>
{records_note}

<h2>1. Question and claim</h2>
<p><b>RQ16 (status EVIDENCE, partial):</b> "Are late-period institutional changes visible as new
territory in character-space, or as restyling of old territory?"</p>
<p><b>Claim tested:</b> boy companies, indoor playhouses and Fletcherian tragicomedy brought
kinds of dramatic speech that earlier drama did not have.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, filtered by company or genre: boy-company and tragicomedy parts are spread
across the map.</li>
<li><b>Cluster page</b> for {clink(names, 19)}: the cluster the register links to the late
tragicomic register. {float(c19.tc.mean()):.0%} of its post-1600 members are from
tragicomedies. {tag('new')}</li>
<li>This study adds the distance from pre-1600 drama, which the site does not show.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All clustered characters dated 1600 or later ({len(late):,}, in {len(plays):,} plays),
compared with all clustered characters dated before 1600 ({len(early):,}). Markers are read
from the metadata as described in the script header. Playhouse type is recorded for
{cov:.0%} of these characters, so the indoor group is a minority of the plays that were in
fact staged indoors. Beeston's Boys (1637 on) are not counted as a boy company.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Distance from pre-1600 drama</h3>
<p>Each bar is the marker group's mean distance minus the mean of all other post-1600 parts,
after removing decade and length, in standard deviations.</p>
<div class="fig">{fig}</div>
{table(["Marker", "Characters", "Plays", "Difference by character", "p", "Difference by play", "p"],
       [(r.label, r.n, r.n_plays, f"{r.diff:+.2f}", f"{r.p:.3f}" if r.p >= 0.001 else "&lt; 0.001",
         f"{r.pdiff:+.2f}", f"{r.pp:.3f}" if r.pp >= 0.001 else "&lt; 0.001") for r in R.itertuples()],
       num=(1, 2, 3, 4, 5, 6))}
<h3>Follow-up checks on the boy companies</h3>
<p>These two checks were added after the results above were seen. They were not fixed in
advance.</p>
{table(["Comparison", "Plays", "Difference by play", "p"],
       [(f"Boy companies against adult playing companies, 1600 on", f"{len(pb_)} against {F['n_adult']}", f"{F['d_all']:+.2f}", f"{F['p_all']:.3f}" if F['p_all'] >= 0.001 else "&lt; 0.001"),
        (f"Boy companies against adult playing companies, 1600 to 1613", f"{len(pb_)} against {F['n_adult13']}", f"{F['d_13']:+.2f}", f"{F['p_13']:.3f}" if F['p_13'] >= 0.001 else "&lt; 0.001")],
       num=(1, 2, 3))}
<p class="muted">Adult playing companies are those whose name contains "Men" or "Company".
Masques, unacted plays and plays with no company are left out of this comparison.</p>
{table(["Author", "Boy-company plays", "Adult-company plays", "Mean distance, boy-company plays", "Mean distance, adult-company plays", "Difference"],
       [(r.author, r.boy_plays, r.adult_plays, f"{r.boys:+.2f}", f"{r.adult:+.2f}", f"{r.diff:+.2f}") for r in A.itertuples()],
       num=(1, 2, 3, 4, 5))}
<p class="muted">Authors with at least one play for each kind of company from 1600 on. Mean
difference {A['diff'].mean():+.2f} standard deviations; Wilcoxon signed-rank p = {w.pvalue:.3f}.
A play by two authors is counted under each, so the {len(A)} rows are not independent
(Dekker and Webster share two boy-company plays; Beaumont and Fletcher share three).</p>
<h3>Concentration in clusters</h3>
{table(["Marker", "Share of all post-1600 parts", "Largest share of any cluster", "Most over-represented clusters (lift)", "Most under-represented (lift)"],
       [(r.label, f"{r.overall:.0%}", f"{r.max_share:.0%} ({clink(names, r.max_k)})",
         "; ".join(f"{clink(names, k)} {v:.2f}" for k, v in r.top),
         "; ".join(f"{clink(names, k)} {v:.2f}" for k, v in r.low)) for r in R.itertuples()], num=(1,))}
<p class="muted">Lift is the marker's share of a cluster's post-1600 members divided by its
share of all post-1600 parts. Full table: <a href="rq16_marker_lifts.csv">rq16_marker_lifts.csv</a>.</p>

<h2>5. Characters</h2>
<p>Boy-company parts of 1,000 words or more that are furthest from pre-1600 drama:</p>
{table(["Character", "Cluster", "Distance (standard deviations above parts of the same decade and length)"],
       [(who(t, r.character_id), C.clus(t, names, r.character_id), f"{r.res:+.1f}") for r in boys_top.itertuples()], num=(2,))}

<h2>6. Criticism</h2>
<blockquote>The satirical impulse was central to the culture of the children&rsquo;s companies;
the depiction of English citizen virtue was thus all but impossible on the indoor
stage.<cite>Bart van Es, <i>Shakespeare in Company</i> (2013), p. 205</cite></blockquote>
<p><b>Prediction.</b> If van Es is right, boy-company parts should be over-represented in the
satirical regions and under-represented in {clink(names, 3)}. Observed lifts for boy
companies: {clink(names, 7)} {lb[7]:.2f}, {clink(names, 23)} {lb[23]:.2f},
{clink(names, 3)} {lb[3]:.2f}. The Latin-wit region fits the prediction. The citizen
region does not: boy-company plays have as many citizen parts as other plays, although the
cluster does not record whether a citizen is shown as virtuous or mocked.</p>

<h2>7. Evidence</h2>
<p>Part 4: the distance figure and two tables.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> new regions created by indoor playhouses, tragicomedy or Fletcher.</li>
<li><b>Supported in part:</b> boy-company parts are a little further from earlier drama. The
difference is small (a fifth to a quarter of a standard deviation).</li>
<li><b>Authors.</b> {n_big4} of the {len(pb_)} boy-company plays are by Jonson, Marston, Chapman
or Middleton, alone or with others. For {n_cat} of these the site's author field is empty, and
the name is read from the catalogue author column of the same table (the field holds a
number for them; the metadata are left as they stand, PROVENANCE_LOG Entry 019). The follow-up check within authors points the same way, less surely:
{int((A['diff'] > 0).sum())} of {len(A)} authors have more distant parts in their boy-company
plays, and the signed-rank test over the {len(A)} gives p = {w.pvalue:.3f}. Jonson is the exception. The rows share plays, so this
needs a stricter test before it is relied on.</li>
<li><b>Subject matter.</b> The boy companies staged mainly satirical comedy in these years.
The distance may reflect that kind of play and not the fact that boys acted it.</li>
<li><b>Clusters are fixed at 25.</b> A new kind of speech that is small in number would be
absorbed into an existing cluster. The distance measure in part 4 does not depend on the
clusters, and it also shows little.</li>
<li><b>Playhouse data</b> cover a minority of plays.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Markers and tests fixed before looking", "Yes"),
    ("Result above chance", "Boy companies only, and small; it holds against adult companies of the same years"),
    ("Checks fixed in advance", "The main tests yes; the two follow-up checks no"),
    ("Independent of the cluster solution", "Yes for the distance measure"),
    ("Engages named criticism", "Yes: van Es, quoted with page"),
    ("Metadata coverage", f"Company and genre good; playhouse type {cov:.0%}"),
], ("promising", "The negative answer (no new regions) is well supported. The boy-company difference is small. It holds against other parts of the same decade and against adult-company plays of the same years; within authors 7 of 8 show it, at p = 0.055. It needs a test fixed in advance that separates company from author and from kind of play."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq16_late_institutions.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Bart van Es, <i>Shakespeare in Company</i> (Oxford: Oxford University Press,
2013), p. 205.</li>
</ul>"""
    C.page(SLUG, "Do boy companies, indoor playhouses and tragicomedy create new regions?", "RQ16", body, "RQ16")


if __name__ == "__main__":
    main()
