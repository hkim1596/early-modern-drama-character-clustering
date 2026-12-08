"""Case study — RQ23: Is "one blended protagonist + pure functionaries" a period norm?

Builds docs/case-studies/rq23-lead-and-cast.html and
docs/case-studies/rq23_lead_and_cast.csv. Read-only with respect to data/.

Rules fixed in advance:
  plays       8 or more clustered characters
  lead        the largest speaking part among the play's clustered characters
  typicality  the recorded centroid similarity: cosine between the character
              and the centre of its own cluster, play-adjusted space
  margin      similarity to the own centre minus similarity to the nearest
              other centre (the measure of RQ1); a small margin means the
              character stands between two clusters
  length      both measures are also given length-adjusted, as in RQ3: the
              value minus the mean for characters in the same tenth of part
              length (tenths cut on all clustered characters)
Tests fixed in advance:
  1. lead against cast: in each play, the lead's value minus the mean of the
     rest of its cast; mean over plays with an interval from resampling
     plays; Wilcoxon signed-rank test; share of plays in which the lead is
     below the median of the rest; share in which the lead is the lowest of
     the cast, against the share expected by chance (the mean of 1/cast size)
  2. gradient: mean of each measure by size rank in the play (1, 2, 3, 4 to
     6, 7 and below); Spearman correlation of part length with the measure
     inside each play
  3. contrast or common level: Spearman correlation, across plays, between
     the lead's typicality and the mean typicality of the rest of the cast.
     The claimed pattern predicts no positive correlation.
  4. genre and date: the lead-minus-cast difference by genre class (classes
     with 20 or more plays; Kruskal-Wallis) and against year (Spearman)
  5. the nine canonical characters named in the register's RQ3 evidence line
Checks added after the first results (not fixed in advance):
  a. how many plays show the whole pattern (lead in the lowest quarter of all
     characters by typicality, rest of the cast above the corpus mean),
     against the number expected if the two were unrelated
  b. lead and cast levels by genre class, and the clusters that leads fall in
  c. a measure that does not use the clusters: nearness, the mean similarity
     of a character to its 10 nearest characters in other plays

Usage:  python code/case_studies/rq23_lead_and_cast.py
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr, wilcoxon

import common as C
from common import tag, clink, table, who

SLUG = "rq23-lead-and-cast"
MIN_CAST, MIN_PLAYS = 8, 20
N_BOOT = 5000
NAMED = ["A11954.31::MACBETH", "A04645::TRUEWIT", "A11954.26::CORIOLANUS",
         "A11954.34::OTHELLO", "A11978::LEAR", "A11954.1::PROSPERO",
         "A04632.6::VOLPONE", "A04636::FACE", "A11954.32::HAMLET"]
RANKS = ["1 (the lead)", "2", "3", "4 to 6", "7 and below"]
MEASURES = [("typ", "Typicality"), ("typ_adj", "Typicality, length-adjusted"),
            ("margin", "Margin"), ("margin_adj", "Margin, length-adjusted")]


def pf(p):
    """'= 0.006' or '< 0.001', to follow the letter p."""
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def pv(p):
    return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"


def sgn(v, d=3):
    return f"{v:+.{d}f}".replace("-", "&minus;")


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    T = t[t.clustered].copy()
    X = sp["adj"][T.index.values]
    S = X @ sp["centroids"].T
    lab = T.cluster.values
    own = S[np.arange(len(T)), lab]
    S2 = S.copy()
    S2[np.arange(len(T)), lab] = -9
    T["typ"] = T.centroid_sim.values
    T["margin"] = own - S2.max(1)
    # check c: nearness to the 10 nearest characters in other plays (no clusters involved)
    Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
    G = Xn @ Xn.T
    G[T.TCP.values[:, None] == T.TCP.values[None, :]] = -9
    T["near"] = np.sort(G, axis=1)[:, -10:].mean(1)
    del G
    lw = np.log(T.n_words)
    T["lb"] = pd.qcut(lw, 10, labels=False)
    for m in ("typ", "margin", "near"):
        T[m + "_adj"] = T[m] - T.groupby("lb")[m].transform("mean")
    r_len = {m: float(np.corrcoef(T[m], lw)[0, 1]) for m in ("typ", "margin", "near")}
    T["gc"] = T.genre.map(C.genre_class)
    n_in = T.groupby("TCP").character_id.transform("size")
    B = T[n_in >= MIN_CAST].copy()
    B["rank"] = B.groupby("TCP").n_words.rank(ascending=False, method="first")
    B["lead"] = B["rank"] == 1
    B["rk"] = pd.cut(B["rank"], [0, 1, 2, 3, 6, 999], labels=RANKS)
    pl = B.groupby("TCP").agg(gc=("gc", "first"), yg=("yg", "first"), n=("character_id", "size"),
                              title=("title", "first"))
    lead_id = B[B.lead].set_index("TCP").character_id
    pl["lead_id"] = lead_id
    rng = np.random.default_rng(42)
    exp_least = float((1 / pl.n).mean())

    def boot(v):
        v = np.asarray(v, float)
        b = v[rng.integers(0, len(v), (N_BOOT, len(v)))].mean(1)
        return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))

    # 1. lead against cast
    R1 = {}
    for m in ("typ", "typ_adj", "margin", "margin_adj", "near", "near_adj"):
        lead = B[B.lead].set_index("TCP")[m]
        rest = B[~B.lead].groupby("TCP")[m].mean()
        med = B[~B.lead].groupby("TCP")[m].median()
        d = (lead - rest).loc[pl.index]
        pl["lead_" + m], pl["rest_" + m], pl["d_" + m] = lead, rest, d
        lowest = (B[m] == B.groupby("TCP")[m].transform("min")) & B.lead
        R1[m] = dict(lead=float(lead.mean()), rest=float(rest.mean()), diff=float(d.mean()), ci=boot(d.values),
                     median=float(d.median()), p=float(wilcoxon(d).pvalue),
                     below=float((lead < med).mean()), above_mean=float((d > 0).mean()),
                     lowest=float(lowest.groupby(B.TCP).any().mean()))
    # 2. gradient
    grad = B.groupby("rk")[["n_words", "typ", "typ_adj", "margin", "margin_adj"]].mean()
    grad["n"] = B.groupby("rk").size()
    within = {}
    for m in ("typ", "typ_adj", "margin", "margin_adj"):
        r = B.groupby("TCP").apply(lambda g: spearmanr(g.n_words, g[m])[0]).dropna()
        within[m] = dict(mean=float(r.mean()), pos=float((r > 0).mean()), p=float(wilcoxon(r).pvalue))
    # 3. contrast or common level
    rho3 = {m: spearmanr(pl["lead_" + m], pl["rest_" + m]) for m in ("typ", "typ_adj", "margin")}
    # 4. genre and date
    keep = pl.gc.value_counts()
    classes = [c for c in keep.index if keep[c] >= MIN_PLAYS]
    GEN = []
    for c in ["All plays"] + classes:
        sub = pl if c == "All plays" else pl[pl.gc == c]
        lo, hi = boot(sub.d_typ.values)
        lo2, hi2 = boot(sub.d_typ_adj.values)
        GEN.append(dict(genre=c, plays=len(sub), lead=float(sub.lead_typ.mean()), rest=float(sub.rest_typ.mean()),
                        d=float(sub.d_typ.mean()), lo=lo, hi=hi, d_adj=float(sub.d_typ_adj.mean()), lo2=lo2, hi2=hi2,
                        below=float((B[B.lead].set_index("TCP").typ.loc[sub.index]
                                     < B[~B.lead].groupby("TCP").typ.median().loc[sub.index]).mean())))
    GEN = pd.DataFrame(GEN)
    kw = {m: float(kruskal(*[pl[m][pl.gc == c] for c in classes]).pvalue)
          for m in ("d_typ", "d_typ_adj", "d_margin", "lead_typ", "rest_typ")}
    dated = pl[pl.yg.notna()]
    rho_year = {m: spearmanr(dated.yg, dated[m]) for m in ("d_typ", "d_typ_adj", "d_margin")}
    dated = dated.assign(dec=(dated.yg // 10 * 10).astype(int))
    DEC = dated.groupby("dec").agg(plays=("d_typ", "size"), d=("d_typ", "mean"), d_adj=("d_typ_adj", "mean"),
                                   dm=("d_margin", "mean"))
    DEC = DEC[DEC.plays >= MIN_PLAYS]
    # 5. the nine named characters
    T["pct"] = T.typ.rank(pct=True)
    NM = []
    for cid in NAMED:
        r = T[T.character_id == cid].iloc[0]
        cast = T[T.TCP == r.TCP]
        rest = cast[cast.character_id != cid]
        NM.append(dict(cid=cid, size_rank=int((cast.n_words > r.n_words).sum()) + 1, cast=len(cast), typ=float(r.typ),
                       pct=float(r.pct), from_low=int((cast.typ < r.typ).sum()) + 1, rest=float(rest.typ.mean()),
                       margin=float(r.margin), rest_margin=float(rest.margin.mean())))
    NM = pd.DataFrame(NM)
    mu, q1 = float(T.typ.mean()), float(T.typ.quantile(.25))
    NM["pattern"] = (NM.typ < q1) & (NM.rest > mu) & (NM.size_rank == 1)
    # check a: the whole pattern
    pat = (pl.lead_typ < q1) & (pl.rest_typ > mu)
    share_low, share_rest = float((pl.lead_typ < q1).mean()), float((pl.rest_typ > mu).mean())
    pat_exp = share_low * share_rest * len(pl)
    PAT = pl[pat].sort_values("d_typ")
    pat_comedy = int((PAT.gc == "Comedy").sum())
    # check b: leads by cluster
    L = B[B.lead]
    by_cl = L.groupby("cluster").agg(n=("typ", "size"), typ=("typ", "mean"))
    by_cl = by_cl[by_cl.n >= 10].sort_values("typ")
    lead_top = {c: L[L.gc == c].cluster.value_counts(normalize=True).head(3) for c in ("Comedy", "Tragedy")}
    low_comic = L[L.gc == "Comedy"].sort_values("typ").head(8)

    out = pl[["title", "yg", "gc", "n", "lead_id", "lead_typ", "rest_typ", "d_typ", "d_typ_adj", "lead_margin",
              "rest_margin", "d_margin"]].copy()
    out.columns = ["play", "year", "genre_class", "clustered_characters", "lead", "lead_typicality",
                   "cast_typicality", "difference", "difference_length_adjusted", "lead_margin", "cast_margin",
                   "margin_difference"]
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(4).to_csv(C.OUT_DIR / "rq23_lead_and_cast.csv")

    pd.set_option("display.width", 250)
    print("plays", len(pl), "characters", len(B), "length correlations", {k: round(v, 3) for k, v in r_len.items()})
    print(pd.DataFrame(R1).T.round(4).to_string())
    print(grad.round(4).to_string())
    print("within-play", {k: {a: round(b, 4) for a, b in v.items()} for k, v in within.items()})
    print("lead vs rest across plays", {k: (round(v[0], 3), round(v[1], 5)) for k, v in rho3.items()})
    print(GEN.round(4).to_string())
    print("KW", {k: round(v, 5) for k, v in kw.items()}, "year", {k: (round(v[0], 3), round(v[1], 4)) for k, v in rho_year.items()})
    print(DEC.round(4).to_string())
    print(NM.round(3).to_string())
    print(f"pattern: {int(pat.sum())} of {len(pl)}; expected {pat_exp:.1f}; leads in lowest quarter {share_low:.3f}; "
          f"rest above mean {share_rest:.3f}; comedies among them {pat_comedy}")
    print(by_cl.round(3).to_string())

    # ------------------------------------------------------------------ page
    r_t, r_ta, r_m, r_ma = R1["typ"], R1["typ_adj"], R1["margin"], R1["margin_adj"]
    mac = float(pl.d_typ.loc["A11954.31"])
    fig_hist = C.hist_svg(pl.d_typ.values, marks=[(0.0, "no difference"), (r_t["diff"], f"mean {sgn(r_t['diff'])}".replace("&minus;", "-")),
                                                  (mac, "Macbeth")],
                          lo=-0.3, hi=0.3, bins=40, left_label="lead less typical than its cast",
                          right_label="lead more typical")
    fig_gen = C.interval_svg([f"{r.genre} ({r.plays})" for r in GEN.itertuples()], GEN.d.values, GEN.lo.values,
                             GEN.hi.values, fmt="{:+.3f}", ref=0.0, ref_label="lead as typical as the rest of its cast",
                             marks={0}, left=170)
    res_rows = []
    for m, labm in MEASURES:
        r = R1[m]
        res_rows.append((labm, f"{r['lead']:.3f}", f"{r['rest']:.3f}",
                         f"{sgn(r['diff'])} ({sgn(r['ci'][0])}&nbsp;to&nbsp;{sgn(r['ci'][1])})", pv(r["p"]),
                         f"{r['below']:.0%}", f"{r['lowest']:.1%}"))
    grad_rows = [(k, f"{int(g.n):,}", f"{g.n_words:,.0f}", f"{g.typ:.3f}", sgn(g.typ_adj), f"{g.margin:.3f}",
                  sgn(g.margin_adj)) for k, g in grad.iterrows()]
    gen_rows = [(r.genre, r.plays, f"{r.lead:.3f}", f"{r.rest:.3f}",
                 f"{sgn(r.d)} ({sgn(r.lo)}&nbsp;to&nbsp;{sgn(r.hi)})",
                 f"{sgn(r.d_adj)} ({sgn(r.lo2)}&nbsp;to&nbsp;{sgn(r.hi2)})", f"{r.below:.0%}") for r in GEN.itertuples()]
    dec_rows = [(f"{int(d)}s", int(r.plays), sgn(r.d), sgn(r.d_adj), sgn(r.dm)) for d, r in DEC.iterrows()]
    nm_rows = [(who(t, r.cid), f"{r.size_rank} of {r.cast}", f"{r.typ:.2f}", f"{r.pct:.0%}",
                f"{r.from_low} of {r.cast}", f"{r.rest:.2f}", "yes" if r.pattern else "no") for r in NM.itertuples()]
    n_low_named = int((NM.typ < q1).sum())
    pat_list = ", ".join(who(t, r.lead_id) for r in PAT.head(8).itertuples())
    com = GEN[GEN.genre == "Comedy"].iloc[0]
    trg = GEN[GEN.genre == "Tragedy"].iloc[0]
    assert r_t["diff"] > 0 and r_t["ci"][0] > 0, "finding wording"
    assert rho3["typ"][0] > 0 and rho3["typ"][1] < 0.05, "common-level wording"
    assert com.lead < trg.lead and com.rest < trg.rest, "genre wording"

    assert (int(com.plays), int(trg.plays)) == (147, 95) and kw["d_typ_adj"] < 0.001 and kw["d_typ"] < 0.001
    assert com.lo < 0 < com.hi and (GEN[GEN.genre != "Comedy"].lo > 0).all()       # "comedy is the only one"
    assert all(v[1] > 0.5 for v in rho_year.values())                              # "date does not"
    turf = t[t.character_id == "A72473.23::TURF"].iloc[0]
    assert turf.title == "A Tale of a Tub" and turf.yg == 1633 and "A72473.23::TURF" in set(low_comic.character_id)
    NOTE = (f"The same {len(pl)} plays are used. Their grouping by genre and by decade changed a little (comedy "
            f"{int(com.plays)} plays for 146, tragedy {int(trg.plays)} for 94), and the differences in the tables moved in "
            "the third decimal. The length-adjusted test across the genre classes prints p &lt; 0.001, where it printed "
            "p = 0.001. One label was wrong and is right now: Turf, listed in part 5 among the least typical comic leads as "
            "a part of <i>The Magnetic Lady</i> (1632), is the largest part of <i>A Tale of a Tub</i> (1633). No "
            "reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> No. In the {len(pl)} plays with {MIN_CAST} or more
clustered characters, the largest part is on average more typical of its cluster than the
rest of its cast, not less ({r_t['lead']:.3f} against {r_t['rest']:.3f}; difference
{sgn(r_t['diff'])}, 95% interval {sgn(r_t['ci'][0])} to {sgn(r_t['ci'][1])}). It is less
typical than the middle of its cast in {r_t['below']:.0%} of plays, and typicality falls
from the largest parts to the smallest. With part length allowed for, the lead does not
differ from its cast. Leads do not stand between clusters more than other parts do. The
whole pattern (an untypical lead in a typical cast) occurs in {int(pat.sum())} plays,
<i>Macbeth</i> among them, which is no more than chance would give ({pat_exp:.0f}). Genre
matters and date does not: of the five genre classes, comedy is the only one in which the
lead is not more typical than its cast.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ23 (status OPEN, signal):</b> "The canonical cases show low-typicality protagonists
surrounded by high-typicality functionaries (RQ3) — is that cast-level pattern period-wide,
and does the mix shift by genre or decade?"</p>
<p><b>Claim tested:</b> a play of the period is normally built from one leading part that
does not fit a type and a cast of parts that do. Counts for it: leads less typical than
their casts in most plays, and typicality rising as parts get smaller. Counts against it: no
difference, or the reverse.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the title menu set to one play: the play's characters are picked out,
and their spread over the clusters can be seen.</li>
<li><b>Character pages</b>: each gives the character's typicality and its rank in its
cluster. Reading the lead and then the smaller parts of one play shows the pattern for that
play, as the register did for the canonical cases.</li>
<li>The site has no page that sets a lead beside its cast. This study does that for every
play: <a href="rq23_lead_and_cast.csv">rq23_lead_and_cast.csv</a>.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All plays with {MIN_CAST} or more clustered characters: {len(pl)} plays and {len(B):,}
characters. The lead is the play's largest speaking part. Typicality is the similarity
between a character and the centre of its cluster, as the site shows it. The margin is the
similarity to the own centre minus the similarity to the nearest other centre; a character
with a small margin stands between two clusters, which is the sense of "blended" used here
(as in <a href="rq01-types-or-continuum.html">RQ1</a>).</p>
<p class="muted">Parts under 150 words are not in the speech space, so the smallest
functionaries are not measured here (see <a href="rq24-small-parts.html">RQ24</a>). Typicality
rises a little with part length (r = {r_len['typ']:.2f} with the logarithm of the word count)
and the margin falls a little (r = {r_len['margin']:.2f}). A short part gives a less exact
vector, which lowers its similarity to any centre. The length-adjusted figures allow for
this, as in <a href="rq03-stockness-canonicity.html">RQ3</a>: each value is taken as its
distance from the mean of parts in the same tenth of part length.</p>

<h2>4. Results {tag('new')}</h2>
<h3>The lead against the rest of its cast</h3>
{table(["Measure", "Leads, mean", "Rest of cast, mean", "Lead minus cast (95% interval)", "p", "Plays with the lead below the middle of its cast", "Plays with the lead lowest of all"], res_rows, num=(1, 2, 3, 4, 5, 6))}
<p class="muted">p is from a Wilcoxon signed-rank test over plays. If the lead were like any
other member of its cast, it would be below the middle in 50% of plays and the lowest in
{exp_least:.1%}. The small p for the margin comes from the shape of margins inside a cast: a
few parts have large margins and raise the mean, so that most members of a cast are below it
(median difference {sgn(r_m['median'])}). Against the middle of its cast the lead is where
chance puts it.</p>
<p>Each play's difference in typicality, lead minus the mean of the rest of the cast:</p>
<div class="fig">{fig_hist}</div>
<p>The lead is above the mean of its cast in {r_t['above_mean']:.0%} of plays. The canonical
case sits far to the left: Macbeth is {abs(mac):.2f} below his cast.</p>

<h3>From the largest parts to the smallest</h3>
{table(["Size rank in the play", "Characters", "Mean words", "Typicality", "Length-adjusted", "Margin", "Length-adjusted"], grad_rows, num=(1, 2, 3, 4, 5, 6))}
<p>Inside a play, longer parts are more typical: the rank correlation between part length
and typicality is positive in {within['typ']['pos']:.0%} of plays (mean
{within['typ']['mean']:.2f}, p {pf(within['typ']['p'])}). The margin runs slightly the other
way: the smallest parts sit a little more clearly inside one cluster (mean correlation
{sgn(within['margin']['mean'], 2)}, p {pf(within['margin']['p'])}), while being further from
its centre. With length allowed for, neither measure changes with rank in a regular way.</p>

<h3>A contrast, or a common level?</h3>
<p>If plays were built on a contrast between lead and cast, an untypical lead should go with
a typical cast. Across plays the two rise together: the rank correlation between the lead's
typicality and the mean typicality of the rest of its cast is {rho3['typ'][0]:.2f}
(p {pf(rho3['typ'][1])}). A play has a level of typicality that its lead shares.</p>
<p class="muted">Check added after the first results: the whole pattern, a lead in the lowest
quarter of all characters by typicality (below {q1:.2f}) with a cast above the corpus mean
({mu:.2f}), occurs in {int(pat.sum())} of {len(pl)} plays. {share_low:.0%} of leads are in the
lowest quarter and {share_rest:.0%} of casts are above the mean, so {pat_exp:.0f} plays would
show both if the two were unrelated.</p>

<h3>Genre and date</h3>
<p>Lead minus cast, typicality, with 95% intervals:</p>
<div class="fig">{fig_gen}</div>
{table(["Genre class", "Plays", "Leads", "Rest of cast", "Lead minus cast (95% interval)", "Length-adjusted (95% interval)", "Lead below the middle of its cast"], gen_rows, num=(1, 2, 3, 4, 5, 6))}
<p>The difference varies by genre (Kruskal-Wallis p {pf(kw['d_typ'])}; length-adjusted
p {pf(kw['d_typ_adj'])}). Comedy is the exception to the general result: its leads are no more
typical than their casts, and with length allowed for they are less typical. Comedy leads
are also less typical than the leads of the other genres ({com.lead:.3f} against
{trg.lead:.3f} in tragedy; across the five classes p {pf(kw['lead_typ'])}).</p>
{table(["Decade", "Plays", "Lead minus cast, typicality", "Length-adjusted", "Lead minus cast, margin"], dec_rows, num=(1, 2, 3, 4))}
<p>There is no trend with date: the rank correlation of the difference with the year of the
play is {sgn(rho_year['d_typ'][0], 2)} (p {pf(rho_year['d_typ'][1])}) for typicality and
{sgn(rho_year['d_margin'][0], 2)} (p {pf(rho_year['d_margin'][1])}) for the margin.</p>
<p class="muted">Check added after the first results, with a measure that does not use the
clusters: nearness, the mean similarity of a character to its 10 nearest characters in other
plays. Leads {R1['near']['lead']:.3f}, rest of cast {R1['near']['rest']:.3f}; difference
{sgn(R1['near']['diff'])} ({sgn(R1['near']['ci'][0])} to {sgn(R1['near']['ci'][1])}),
length-adjusted {sgn(R1['near_adj']['diff'])} ({sgn(R1['near_adj']['ci'][0])} to
{sgn(R1['near_adj']['ci'][1])}). The answer does not depend on the cluster solution.</p>

<h2>5. Characters</h2>
<p>The nine canonical characters named in the register's evidence for
<a href="rq03-stockness-canonicity.html">RQ3</a>:</p>
{table(["Character", "Size rank in the play", "Typicality", "Percentile among all characters", "Rank in the cast, from least typical", "Rest of cast, mean", "Whole pattern"], nm_rows, num=(1, 2, 3, 4, 5))}
<p>{n_low_named} of the nine are in the lowest quarter of all characters, and
{int(NM.pattern.sum())} shows the whole pattern. Prospero, Volpone, Face and Hamlet are more
typical than most characters. The canonical cases do not agree among themselves.</p>
<p><b>Plays that do show the pattern</b> ({int(pat.sum())}; {pat_comedy} of them comedies).
The leads of the eight with the largest gap between lead and cast: {pat_list}.</p>
<p><b>The least typical comic leads:</b>
{", ".join(who(t, c_) + f" ({v_:.2f})" for c_, v_ in zip(low_comic.character_id, low_comic.typ))}.
Leads placed in {clink(names, int(by_cl.index[0]))} are the least typical on average
({by_cl.typ.iloc[0]:.2f}, {int(by_cl.n.iloc[0])} leads) and leads placed in
{clink(names, int(by_cl.index[-1]))} the most ({by_cl.typ.iloc[-1]:.2f},
{int(by_cl.n.iloc[-1])} leads), among clusters with 10 or more leads.</p>

<h2>6. Criticism</h2>
<blockquote>For there was no attempt to make the minor characters &ldquo;human&rdquo;. First
and second gentlemen were used as channels for conveying information to the audience; there
was no effort to disguise the fact by making one of them into a comic clergyman and the other
into a maiden aunt.<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan
Tragedy</i> (1935), pp. 58&ndash;59</cite></blockquote>
<blockquote>The figures of Elizabethan drama, even the minor ones, are abundantly possessed of
that <i>energeia</i> which Aristotle had praised and which renaissance critics recognized as
the <i>sine qua non</i> of successful imaginative writing.<cite>Madeleine Doran,
<i>Endeavors of Art</i> (1954), p. 216</cite></blockquote>
<blockquote>It argues instead that our identification of Shakespearean characters with
qualities of depth, interior complexity, individuation, and naturalistic representation
results from selective reading of Shakespeare, a critical synecdoche or tunnel vision, with a
minority of characters from Shakespeare&rsquo;s plays taken as representative of
Shakespeare&rsquo;s entire character practice.<cite>Lara Bovilsky, &ldquo;Poor Painted
Shadows&rdquo; (2021), pp. 179&ndash;80</cite></blockquote>
<p><b>Predictions.</b> Bradbrook's minor characters carry the plot and have nothing of their
own; if such parts speak in the common manner of their kind, they should be the most typical
parts in a cast. Doran expects individual life even in minor figures, which predicts no such
rise in typicality among small parts. Bovilsky's argument predicts that a pattern drawn from
a few famous parts will not hold for the plays at large.</p>
<p><b>Observed.</b> Small parts are not the most typical; they are the least. That does not
contradict Bradbrook. A part that only carries information may have no manner of its own to
be typical of, and a short part is also measured less exactly. It does go against the
register's reading of such parts as pure types. Bovilsky's prediction holds: the pattern
belongs to some plays, such as <i>Macbeth</i>, and to no more plays than chance gives.</p>

<h2>7. Evidence</h2>
<p>Part 4: four tables and two figures. Part 5: one table. Every play, with its lead and the
differences: <a href="rq23_lead_and_cast.csv">rq23_lead_and_cast.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> the pattern is not a norm of the period. The average runs the other
way.</li>
<li><b>Supported in part:</b> the mix shifts by genre. It does not shift by decade.</li>
<li><b>Part length.</b> The raw figures favour long parts, because a long part is measured
more exactly. The length-adjusted figures remove this and leave no difference between lead
and cast, except in comedy. Neither version gives the claimed pattern.</li>
<li><b>What typicality measures.</b> Closeness to a common manner of speech, in a space from
which the play's own average has been removed. A tragic lead who speaks the high style of
many tragic leads is typical in this sense, whatever critics say of the character's
individuality.</li>
<li><b>The largest part is not always the protagonist.</b> Othello is the second part in his
play. The rule was kept because it needs no judgement.</li>
<li><b>The smallest parts are missing.</b> Parts under 150 words are outside the space.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Plays, measures and tests fixed before looking", "Yes; three checks added afterwards and marked"),
    ("Result clear of chance", f"Yes: lead minus cast {sgn(r_t['diff'])}, interval {sgn(r_t['ci'][0])} to {sgn(r_t['ci'][1])}, {len(pl)} plays"),
    ("Holds with part length allowed for", "The reverse of the claim disappears; the claim itself still finds no support"),
    ("Independent of the cluster solution", "Yes: the same result from nearness to neighbours"),
    ("Named cases examined", f"Yes: {int(NM.pattern.sum())} of 9 shows the whole pattern"),
    ("Engages named criticism", "Yes: Bradbrook, Doran and Bovilsky, quoted with pages"),
], ("promising", "A clear negative answer on tests fixed in advance, with one positive lead: comedy builds its casts differently. The comic result needs its own test, and the measure of typicality needs a check that does not depend on part length."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq23_lead_and_cast.py</code> (with <code>common.py</code>).</li>
<li>Criticism: M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i>
(Cambridge: Cambridge University Press, 1935; reprinted 1966), pp. 58&ndash;59. Madeleine
Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i> (Madison: University of
Wisconsin Press, 1954), p. 216. Lara Bovilsky, &ldquo;Poor Painted Shadows:
&lsquo;Non-Shakespearean&rsquo; Characterization in Shakespeare,&rdquo; <i>Journal for Early
Modern Cultural Studies</i> 21.2 (2021): 178&ndash;209, pp. 179&ndash;80.</li>
</ul>"""
    C.page(SLUG, "Is one blended lead among typical parts the normal cast?", "RQ23", body, "RQ23")


if __name__ == "__main__":
    main()
