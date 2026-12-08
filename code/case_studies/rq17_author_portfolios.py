"""Case study — RQ17: Do playwrights have signature archetype portfolios?

Builds docs/case-studies/rq17-author-portfolios.html and
docs/case-studies/rq17_author_cluster_lifts.csv. Read-only with respect to data/.

Rules fixed in advance:
  authors    the site's author field, split into names by common.author_names()
             (Anonymous and names marked "(?)" dropped; a play by two named
             authors is credited to both). Authors with 60 or more credited
             clustered characters are studied.
  unit       the play. Characters of one play are not independent, so every
             test shuffles whole plays between authors: the play-by-author
             table is kept and the plays' cluster counts are permuted.
Tests fixed in advance:
  1. overall association of author and cluster (Cramer's V) against the
     play-shuffled expectation
  2. the author-by-cluster lift table (an author's share of a cluster divided
     by the cluster's share of all named-author characters); one-sided
     play-shuffle p for each of the 19 x 25 cells, 20,000 shuffles,
     Benjamini-Hochberg correction at 0.05
  3. the four signatures recorded in the register from the 2026-07-06 run
     (Marlowe and kings, Rowley and clowns, Randolph and conjurers,
     Fletcher / Massinger / Shirley and high-style leads), read from the same
     table
  4. portfolio breadth: the effective number of clusters (exponential of the
     Shannon entropy) in random samples of 60 of the author's characters,
     against the same for samples of 60 from all named-author characters
  5. without clusters: mean cosine similarity between characters of two plays
     by the same author against two plays by different authors, for pairs of
     plays dated within 10 years of each other (play-adjusted space);
     author labels shuffled across plays
Follow-up check, added after the first results (not fixed in advance):
  a. period: tests 1 and 2 repeated with plays shuffled only among plays of the
     same decade (undated plays among themselves), 10,000 shuffles. The
     "decade-expected" lift is the mean lift in these shuffles: what the
     author's dates alone would give.

Usage:  python code/case_studies/rq17_author_portfolios.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from common import tag, clink, table, who

SLUG = "rq17-author-portfolios"
MIN_CHARS = 60
SAMPLE = 60
N_SHUFFLE = 20000
REGISTER = [("Marlowe, Christopher", 8, 2.6), ("Rowley, William", 0, 2.6),
            ("Randolph, Thomas", 20, 3.2), ("Fletcher, John", 5, None),
            ("Massinger, Philip", 5, None), ("Shirley, James", 5, None)]


def short(a: str) -> str:
    return a.split(",")[0]


def cramers_v(ct: np.ndarray) -> float:
    n = ct.sum()
    exp = np.outer(ct.sum(1), ct.sum(0)) / n
    return float(np.sqrt(((ct - exp) ** 2 / exp).sum() / (n * (min(ct.shape) - 1))))


def main():
    t, sp, names = C.load()
    K = len(names)
    T = t[t.clustered].copy()
    T["auths"] = T.author.map(C.author_names)
    N = T[T.auths.map(len) > 0]
    plays = sorted(N.TCP.unique())
    pi = {p: i for i, p in enumerate(plays)}
    P = np.zeros((len(plays), K))                       # play x cluster counts
    for tcp, k in zip(N.TCP, N.cluster):
        P[pi[tcp], k] += 1
    ex = N.explode("auths")
    vc = ex.auths.value_counts()
    AU = [a for a in vc.index if vc[a] >= MIN_CHARS]
    A = np.zeros((len(AU), len(plays)))                 # author x play incidence
    for a, tcp in set(zip(ex.auths, ex.TCP)):
        if a in AU:
            A[AU.index(a), pi[tcp]] = 1
    base = P.sum(0) / P.sum()

    def lifts(Pm):
        cnt = A @ Pm
        return cnt / cnt.sum(1, keepdims=True) / base, cnt

    L, cnt = lifts(P)
    rng = np.random.default_rng(42)
    ge = np.zeros_like(L)
    v_null = []
    for b in range(N_SHUFFLE):
        Pp = P[rng.permutation(len(plays))]
        Ln, cn = lifts(Pp)
        ge += Ln >= L
        if b < 2000:
            v_null.append(cramers_v(cn))
    p = (ge + 1) / (N_SHUFFLE + 1)
    V = cramers_v(cnt)
    v_null = np.array(v_null)
    p_v = C.perm_p(V, v_null)

    # Benjamini-Hochberg over the 19 x 25 cells
    flat = p.ravel()
    order = np.argsort(flat)
    m = len(flat)
    passed = flat[order] <= 0.05 * np.arange(1, m + 1) / m
    kmax = np.where(passed)[0].max() if passed.any() else -1
    sig = np.zeros(m, bool)
    sig[order[:kmax + 1]] = True
    sig = sig.reshape(p.shape)
    n_raw05 = int((p <= 0.05).sum())

    # follow-up check a: plays shuffled within decades
    yr_p = N.groupby("TCP").yg.first().reindex(plays).values
    dec = np.where(np.isnan(yr_p), -1, yr_p // 10 * 10).astype(int)
    groups = [np.where(dec == d)[0] for d in np.unique(dec)]
    ge_d = np.zeros_like(L)
    exp_d = np.zeros_like(L)
    vd_null = []
    n_strat = 10000
    for b in range(n_strat):
        idx = np.arange(len(plays))
        for g in groups:
            idx[g] = g[rng.permutation(len(g))]
        Ln, cn = lifts(P[idx])
        ge_d += Ln >= L
        exp_d += Ln
        if b < 2000:
            vd_null.append(cramers_v(cn))
    p_d = (ge_d + 1) / (n_strat + 1)
    exp_d /= n_strat
    vd_null = np.array(vd_null)
    p_vd = C.perm_p(V, vd_null)

    # breadth
    def effn(counts, draws=1000):
        pool = np.repeat(np.arange(K), counts.astype(int))
        out = []
        for _ in range(draws):
            c = np.bincount(rng.choice(pool, SAMPLE, replace=False), minlength=K) / SAMPLE
            c = c[c > 0]
            out.append(np.exp(-(c * np.log(c)).sum()))
        return float(np.mean(out)), float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))

    ref = effn(P.sum(0), 4000)
    B = pd.DataFrame([dict(author=a, chars=int(cnt[i].sum()), plays=int(A[i].sum()),
                           effn=effn(cnt[i])[0],
                           top3=float(np.sort(cnt[i])[::-1][:3].sum() / cnt[i].sum()),
                           top=[(int(k), float(L[i, k]), float(p[i, k]), int(cnt[i, k]), bool(sig[i, k]),
                                 float(exp_d[i, k]), float(p_d[i, k]))
                                for k in np.argsort(-L[i])[:3]])
                      for i, a in enumerate(AU)])

    # test 5: same-author against different-author play pairs, within 10 years
    X = sp["adj"]
    D = N[N.yg.notna()]
    dplays = sorted(D.TCP.unique())
    di = {q: i for i, q in enumerate(dplays)}
    M = np.zeros((len(dplays), X.shape[1]))
    for tcp, g in D.groupby("TCP"):
        M[di[tcp]] = X[g.index.values].mean(0)          # mean vector of a play's characters
    S = M @ M.T                                         # mean cosine between two plays' characters
    yr = D.groupby("TCP").yg.first().reindex(dplays).values
    near = (np.abs(yr[:, None] - yr[None, :]) <= 10) & ~np.eye(len(dplays), dtype=bool)
    dex = D.explode("auths")
    all_auth = sorted(dex.auths.unique())
    ai = {a: i for i, a in enumerate(all_auth)}
    Inc = np.zeros((len(dplays), len(all_auth)))
    for a, tcp in set(zip(dex.auths, dex.TCP)):
        Inc[di[tcp], ai[a]] = 1

    def same_diff(I):
        same = (I @ I.T) > 0
        return float(S[near & same].mean() - S[near & ~same].mean()), int((near & same).sum() // 2)

    obs5, n_same = same_diff(Inc)
    null5 = np.array([same_diff(Inc[rng.permutation(len(dplays))])[0] for _ in range(4000)])
    p5 = C.perm_p(obs5, null5)
    sd_pair = float(S[near].std())
    per_author = []
    for a in AU:
        own = Inc[:, ai[a]] > 0
        if own.sum() < 3:
            continue
        inn = S[np.ix_(own, own)][near[np.ix_(own, own)]]
        out = S[np.ix_(own, ~own)][near[np.ix_(own, ~own)]]
        if len(inn) and len(out):
            per_author.append(dict(author=a, plays=int(own.sum()), diff=float(inn.mean() - out.mean())))
    PA = pd.DataFrame(per_author).sort_values("diff", ascending=False)

    out = pd.DataFrame(L, index=AU, columns=[f"{k} {names[k]}" for k in range(K)]).round(3)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(C.OUT_DIR / "rq17_author_cluster_lifts.csv")

    reg = []
    for a, k, old in REGISTER:
        i = AU.index(a)
        reg.append(dict(author=a, k=k, old=old, lift=float(L[i, k]), p=float(p[i, k]),
                        n=int(cnt[i, k]), sig=bool(sig[i, k]), exp_d=float(exp_d[i, k]),
                        p_d=float(p_d[i, k])))
    R = pd.DataFrame(reg)

    n_num = int(t[t.clustered & t.authors_display.astype(str).str.fullmatch(r"\d+(\.0)?")].TCP.nunique())
    print(f"named-author characters {len(N):,} in {len(plays)} plays; authors {len(AU)}")
    print(f"V {V:.3f} null {v_null.mean():.3f} p {p_v:.4f}; cells p<=.05: {n_raw05} of {m} "
          f"(expected {0.05 * m:.0f}); BH-significant {int(sig.sum())}")
    print("min p", flat.min(), "; cells with p<=0.001:", int((p <= 0.001).sum()))
    print(B.drop(columns=["top"]).round(2).to_string())
    for r in B.itertuples():
        print(f"{r.author:24s} " + "; ".join(f"{k} x{l:.2f} p={pp:.4f} n={n}{'*' if s_ else ''} (decade x{e:.2f}, p={pd_:.4f})"
                                             for k, l, pp, n, s_, e, pd_ in r.top))
    print(f"within decades: V null {vd_null.mean():.3f} p {p_vd:.4f}; cells p<=.05: {int((p_d <= 0.05).sum())}")
    print(R.round(4).to_string())
    print(f"corpus effn {ref}")
    print(f"test5: same-different {obs5:.4f} (pair sd {sd_pair:.4f}; {n_same} same-author pairs) "
          f"null mean {null5.mean():.4f} sd {null5.std():.4f} p {p5:.4f}")
    print(PA.round(4).to_string())
    print("plays with a number in the author field (clustered):", n_num)

    # ------------------------------------------------------------------ page
    def pf(v, floor):
        return f"{v:.3f}" if v >= floor else f"&lt; {floor:g}"

    best = np.unravel_index(np.argmin(p), p.shape)          # the strongest single pairing
    b_author, b_k = AU[best[0]], int(best[1])
    Bs = B.sort_values("effn")
    b_lab = [short(a) for a in Bs.author] + [f"Random samples (95% range)"]
    b_val = list(Bs.effn) + [ref[0]]
    fig_breadth = C.interval_svg(b_lab, b_val, list(Bs.effn) + [ref[1]], list(Bs.effn) + [ref[2]],
                                 fmt="{:.1f}", marks={len(b_lab) - 1}, left=190,
                                 xlab=f"effective number of clusters in a sample of {SAMPLE} characters")
    fig_same = C.bars_svg([short(a) for a in PA.author], list(PA["diff"]), fmt="{:+.4f}", ref=0.0,
                          ref_label="same as plays by other authors")
    top_rows = []
    for r in B.itertuples():
        top_rows.append((short(r.author), r.chars, r.plays,
                         "; ".join(f"{clink(names, k)} ×{l:.2f} ({n})" for k, l, pp, n, s_, e, pd_ in r.top),
                         pf(r.top[0][2], 0.001), f"×{r.top[0][5]:.2f}", pf(r.top[0][6], 0.001)))
    reg_rows = []
    for r in R.itertuples():
        verdict = ("above chance" if max(r.p, r.p_d) <= 0.01 else
                   "same direction, not secure" if r.lift > 1 and min(r.p, r.p_d) <= 0.05
                   else "not reproduced")
        reg_rows.append((short(r.author), clink(names, r.k), f"×{r.old:.1f}" if pd.notna(r.old) else "named, no figure",
                         f"×{r.lift:.2f}", r.n, pf(r.p, 0.001), pf(r.p_d, 0.001), verdict))
    # characters: the three pairings with the smallest p
    order_cells = np.dstack(np.unravel_index(np.argsort(p, axis=None), p.shape))[0][:3]
    ch_rows = []
    for i_a, k in order_cells:
        a = AU[i_a]
        g = N[N.auths.map(lambda l: a in l) & (N.cluster == k)].nlargest(4, "centroid_sim")
        ch_rows.append((short(a), clink(names, int(k)), f"×{L[i_a, k]:.2f}", int(cnt[i_a, k]),
                        "; ".join(who(t, c) for c in g.character_id)))
    i_m, i_j, i_s = AU.index("Marlowe, Christopher"), AU.index("Jonson, Ben"), AU.index("Shakespeare, William")
    eff = dict(zip(B.author, B.effn))
    low3 = ", ".join(f"{short(a)} {e:.1f}" for a, e in zip(Bs.author[:3], Bs.effn[:3]))
    pos = int((PA["diff"] > 0).sum())

    # the readings of the register's six pairings, as published before 8 December 2026
    assert [r[-1] for r in reg_rows] == ["not reproduced", "same direction, not secure", "not reproduced",
                                         "same direction, not secure", "not reproduced", "same direction, not secure"]
    shir = R[R.author == "Shirley, James"].iloc[0]
    assert (f"{shir.p:.3f}", f"{shir.p_d:.3f}", n_same, f"{obs5:+.4f}", f"{obs5 / sd_pair:.2f}") == ("0.003", "0.041", 1870, "+0.0033", "0.24")
    assert int(sig.sum()) == 0 and p_v < 0.001            # "no single pairing passes correction"; "above chance"
    chap = B[B.author.str.startswith("Chapman")].iloc[0].top[0]       # (cluster, lift, p, n, significant, decade lift, p within decades)
    assert (int(chap[0]), f"{chap[6]:.3f}") == (13, "0.048"), chap
    NOTE = ("The authors of this study come from the site's author field, which did not change, so the lifts are the "
            "same. The dates changed, and with them the checks made within decades: for example, the p of Shirley "
            f"with high-style leads within decades is {shir.p_d:.3f}, where it was 0.057, and its reading (same "
            "direction, not secure) is the same. In the table of each author's clusters one other p within decades "
            f"moved across 0.05: that of Chapman's first cluster is {chap[6]:.3f}, where it was 0.051; no statement "
            "of the page rests on it. The comparison of plays dated within ten years of each other has "
            f"{n_same:,} same-author pairs, where it had 1,764 (difference {obs5:+.4f}, which is {obs5 / sd_pair:.2f} of "
            "the standard deviation across play pairs; before +0.0037 and 0.26). The reading of each of the "
            "register's six pairings is the same. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Authors differ in their mix of character types, but only a
little. The link between author and cluster is above chance (Cramér's V {V:.3f} against
{v_null.mean():.3f} when whole plays are shuffled between authors, p {pf(p_v, 0.001)}), and a
check that uses no clusters agrees. No author has a narrow portfolio: each of the {len(AU)}
authors spreads his characters over about as many clusters as a random sample of the same size.
No single pairing of an author with a cluster passes correction for {m} comparisons. The
strongest is {short(b_author)} with {clink(names, b_k)} (×{L[best]:.1f}). None of the six
signatures the register recorded from the July 2026 run is secure on the current partition.
Shirley and high-style leads comes nearest (×{float(R[R.author == 'Shirley, James'].lift.iloc[0]):.1f});
Marlowe's kings and Randolph's conjurers are not reproduced.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ17 (status EVIDENCE, to be re-verified on the current partition):</b> "Do author
signatures survive play-centering, and how broad is each author's portfolio?"</p>
<p><b>Claim tested:</b> each playwright favours a few kinds of character, so that an author can
be told by the clusters his characters fall in. The register recorded these from an earlier
run: "Marlowe→kings ×2.6, Rowley→clowns ×2.6, Randolph→conjurers ×3.2,
Fletcher/Massinger/Shirley→high-style leads".</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the author menu set to one author: the author's characters are
highlighted, and they lie in every region of the map.</li>
<li><b>Cluster pages</b>: the roster can be sorted by author, so an author's members of a
cluster can be counted by hand.</li>
<li>This study adds what the site does not show: the share expected by chance when characters
of one play are kept together, and a breadth figure for each author.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All clustered characters in plays with at least one named author in the site's author field:
{len(N):,} characters in {len(plays)} plays. "Anonymous" and names the catalogue marks as
uncertain are not counted. A play by two named authors is credited to both, so collaborators
share characters. The {len(AU)} authors with {MIN_CHARS} or more credited characters are
studied.</p>
<p class="muted">{n_num} plays with clustered characters have a number in place of the author's
name in the metadata (plays by Ford, Marston, Nabbes, Chapman, Shirley, Middleton, and
<i>Gorboduc</i>). They are left out here. The metadata are left as they stand (PROVENANCE_LOG
Entry 019). Ford and Nabbes would enter the list of authors if these plays carried their
names.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Author and cluster overall</h3>
<p>Cramér's V between author and cluster is {V:.3f}. When the plays' cluster counts are
shuffled between plays, so that each author keeps the same number of plays but receives other
plays' casts, V averages {v_null.mean():.3f} (p {pf(p_v, 0.001)}). {n_raw05} of the {m}
author-and-cluster cells have p ≤ 0.05, where {0.05 * m:.0f} are expected by chance. None of
them passes Benjamini-Hochberg correction at 0.05 (smallest p = {flat.min():.5f}).</p>
<h3>Each author's most over-represented clusters</h3>
{table(["Author", "Characters", "Plays", "Three highest lifts (characters)", "p, first", "Decade-expected lift, first", "p within decades, first"],
       top_rows, num=(1, 2, 4, 5, 6))}
<p class="muted">Lift is the author's share of a cluster divided by the cluster's share of all
named-author characters. p is one-sided, from {N_SHUFFLE:,} shuffles of plays between authors.
The last two columns come from a check added after the first results and not fixed in advance:
plays are shuffled only among plays of the same decade, which shows what the author's dates
alone would give. Under that check V is expected to be {vd_null.mean():.3f}
(p {pf(p_vd, 0.001)}) and {int((p_d <= 0.05).sum())} cells have p ≤ 0.05. Full table:
<a href="rq17_author_cluster_lifts.csv">rq17_author_cluster_lifts.csv</a>.</p>
<h3>The register's signatures on the current partition</h3>
{table(["Author", "Cluster", "Register (July 2026 run)", "Lift now", "Characters", "p", "p within decades", "Reading"],
       reg_rows, num=(3, 4, 5, 6))}
<p class="muted">Reading: "above chance" needs p ≤ 0.01 in both tests; "same direction, not
secure" is a lift above 1 with p ≤ 0.05 in one of them; otherwise "not reproduced". The
register's figures came from a run made before duplicate editions were removed.</p>
<h3>Portfolio breadth</h3>
<p>Breadth is the effective number of clusters in a random sample of {SAMPLE} of the author's
characters (25 if the sample were spread evenly, 1 if all fell in one cluster). Samples of
{SAMPLE} from all named-author characters give {ref[0]:.1f} (95% of samples between {ref[1]:.1f}
and {ref[2]:.1f}).</p>
<div class="fig">{fig_breadth}</div>
<p>Every author lies inside the range of random samples, which is the last row of the figure.
The narrowest are {low3}.</p>
<h3>Without clusters</h3>
<p>For pairs of plays dated within 10 years of each other, the mean cosine similarity between
the characters of two plays by the same author is {obs5:+.4f} higher than between two plays by
different authors ({n_same:,} same-author pairs). That is {obs5 / sd_pair:.2f} of the standard
deviation across play pairs; p {pf(p5, 0.001)} when author labels are shuffled across plays.
The figure shows the same difference for each author's own plays.</p>
<div class="fig">{fig_same}</div>
<p class="muted">{pos} of {len(PA)} authors are above zero. The values for Wilson, Randolph and
Rowley rest on four plays each.</p>

<h2>5. Characters</h2>
<p>The three pairings with the smallest p, with the author's most typical members of the
cluster:</p>
{table(["Author", "Cluster", "Lift", "Characters", "Most typical members"], ch_rows, num=(2, 3))}

<h2>6. Criticism</h2>
<blockquote>Marlowe deliberately kept to cartoons, even in Barabas, wickedest of Jews, and Ben
Jonson as deliberately confined himself to ideograms, even in Volpone, whose final punishment
so saddens us.<cite>Harold Bloom,
<i>Shakespeare: The Invention of the Human</i> (1998), p. 5</cite></blockquote>
<p><b>Prediction.</b> If Marlowe and Jonson kept to a few fixed kinds of figure, their
characters should fall in fewer clusters than Shakespeare's. Observed breadth: Marlowe
{eff['Marlowe, Christopher']:.1f}, Jonson {eff['Jonson, Ben']:.1f}, Shakespeare
{eff['Shakespeare, William']:.1f}. The three are the same. Whatever difference Bloom describes,
it is not a difference in the range of kinds of speaker an author wrote.
<a href="rq03-stockness-canonicity.html">RQ3</a> tests the other reading, how close each
character stands to the centre of its kind.</p>

<h2>7. Evidence</h2>
<p>Part 4: three tables and two figures. Part 5: named characters for the three strongest
pairings.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> an author signal survives play-centering. It is small.</li>
<li><b>Not supported:</b> narrow portfolios, and large author-specific lifts. The largest lifts
in a table of this kind rest on few characters (Randolph and conjurers: {int(R[R.author == 'Randolph, Thomas'].n.iloc[0])}
characters), and such cells change from one run to the next.</li>
<li><b>Period.</b> Authors write in particular decades and clusters have dates
(<a href="rq12-birthdates-and-extinctions.html">RQ12</a>). The check within decades shows that
dates account for part of some pairings (the decade-expected lift for {short(b_author)} and
cluster {b_k} is ×{exp_d[best]:.2f}), but the overall link between author and cluster is not
reduced.</li>
<li><b>Collaboration.</b> Characters in a co-written play are credited to every named author.
This blurs the portfolios of Fletcher, Beaumont, Massinger, Dekker, Webster, Middleton and
Rowley. Dividing such plays by scene would need attributions that the corpus does not
hold.</li>
<li><b>Genre.</b> An author who wrote mainly comedy will have more comic types. The tests do
not separate an author's choice of genre from his handling of character within a genre.</li>
<li><b>Plays with no author name.</b> {n_num} plays are left out (part 3).</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Authors and tests fixed before looking", "Yes; the within-decade check was added afterwards"),
    ("Result above chance", "Yes for the overall link (two tests); no single pairing passes correction"),
    ("Independent of the cluster solution", "Yes for the test on play pairs"),
    ("Unit of analysis", "The play, not the character"),
    ("Engages named criticism", "Yes: Bloom, quoted with page"),
    ("Metadata coverage", f"{len(N):,} of {int(t.clustered.sum()):,} clustered characters have a named author; {n_num} plays have a number in place of the name and are left out"),
], ("promising", "The answer is clear: authors have weak signatures and broad portfolios, and the register's older lifts should not be cited. For print it would need the plays that carry no author name and a treatment of co-written plays."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq17_author_portfolios.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Harold Bloom, <i>Shakespeare: The Invention of the Human</i> (New York:
Riverhead, 1998), p. 5.</li>
</ul>"""
    C.page(SLUG, "Do playwrights have signature portfolios of character types?", "RQ17", body, "RQ17")


if __name__ == "__main__":
    main()
