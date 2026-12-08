"""Case study — RQ3: Is "stockness" measurable, and inversely related to canonicity?

Builds docs/case-studies/rq03-stockness-canonicity.html and
docs/case-studies/rq03_author_typicality.csv. Read-only with respect to data/.

Typicality = the recorded centroid similarity (cosine to own cluster centre,
play-adjusted space). Because typicality still rises a little with part length
(r = 0.11 with log words), the comparisons use length-adjusted typicality:
typicality minus the mean typicality of characters in the same tenth of part
length.

Tests fixed in advance
  1. Leading parts (the largest part in each play) against all other parts.
  2. Leading parts: typicality against the number of editions of the play
     before 1642 (Wiggins/DEEP 'total_editions'), Spearman.
  3. Authors named by Johnson and Bloom (Shakespeare, Marlowe, Jonson) and the
     five other authors with the most clustered characters; credited alone or
     with others; mean length-adjusted typicality with a bootstrap 95% interval.
  4. The nine characters named in the register's RQ3 evidence line.

Note of 8 December 2026 (PROVENANCE_LOG Entry 020). Test 3 matches an author's
surname anywhere in the site's author field, so it also counts credits that the
field marks with a question mark (for Shakespeare: Arden of Faversham and
Edward III). Later studies (RQ18, RQ25, RQ26) leave such credits out and give
Shakespeare 677 characters in 38 plays, against 710 here. The published numbers
are not changed. A paragraph under the author table now states the rule, lists
the plays concerned and gives the three means without them. It uses its own
random generator, so the intervals published before come out the same.

Usage:  python code/case_studies/rq03_stockness_canonicity.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq03-stockness-canonicity"
AUTHORS = ["Shakespeare", "Marlowe", "Jonson", "Fletcher", "Middleton", "Shirley",
           "Heywood", "Dekker"]
NAMED = ["A11954.31::MACBETH", "A04645::TRUEWIT", "A11954.26::CORIOLANUS",
         "A11954.34::OTHELLO", "A11978::LEAR", "A11954.1::PROSPERO",
         "A04632.6::VOLPONE", "A04636::FACE", "A11954.32::HAMLET"]


def main():
    t, sp, names = C.load()
    T = t[t.clustered].copy()
    T["pct"] = T.groupby("cluster").centroid_sim.rank(pct=True)
    T["lead"] = T.n_words == T.groupby("TCP").n_words.transform("max")
    T["lb"] = pd.qcut(np.log(T.n_words), 10, labels=False)
    T["res"] = T.centroid_sim - T.groupby("lb").centroid_sim.transform("mean")
    r_len = np.corrcoef(T.centroid_sim, np.log(T.n_words))[0, 1]
    rng = np.random.default_rng(42)

    def boot(v):
        v = np.asarray(v)
        b = [rng.choice(v, len(v)).mean() for _ in range(2000)]
        return v.mean(), np.quantile(b, .025), np.quantile(b, .975)

    lead = boot(T[T.lead].res)
    other = boot(T[~T.lead].res)
    L = T[T.lead & T.editions.notna()]
    rho = spearmanr(L.centroid_sim, L.editions)
    multi = L[L.editions >= 3]

    arows = []
    for a in AUTHORS:
        s = T[T.author.fillna("").str.contains(a)]
        mu, lo, hi = boot(s.res)
        arows.append(dict(author=a, n=len(s), mean_adjusted=mu, ci_low=lo, ci_high=hi,
                          median_percentile_in_cluster=s.pct.median()))
    A = pd.DataFrame(arows).sort_values("mean_adjusted", ascending=False)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    A.round(4).to_csv(C.OUT_DIR / "rq03_author_typicality.csv", index=False)
    print(A.round(4).to_string(), "\nlead", lead, "other", other, "rho", rho)

    def ci(mu, lo, hi):
        return f"{mu:+.3f} ({lo:+.3f} to {hi:+.3f})"

    # ---- added 8 December 2026: credits marked with a question mark (see the header note)
    def sure_of(a):
        return T.author.map(lambda v: any(x.startswith(a + ",") for x in C.author_names(v)))

    rng2 = np.random.default_rng(2026)
    unc, sure_mean = [], {}
    for a in AUTHORS:
        sub = T.author.fillna("").str.contains(a)
        sure = sure_of(a)
        assert not (sure & ~sub).any()
        sure_mean[a] = float(T[sure].res.mean())
        q = T[sub & ~sure]
        if len(q):
            assert q.author.str.contains(a + r"[^;]*\(\?\)").all(), a
            v = T[sure].res.values
            b = [rng2.choice(v, len(v)).mean() for _ in range(2000)]
            unc.append(dict(author=a, n=int(sub.sum()), n_q=len(q), n_sure=int(sure.sum()),
                            plays_sure=int(T[sure].TCP.nunique()),
                            titles=[x for x in q.drop_duplicates("TCP").sort_values("TCP").title],
                            mean=float(T[sub].res.mean()), mean_sure=sure_mean[a],
                            lo=float(np.quantile(b, .025)), hi=float(np.quantile(b, .975))))
    assert [u["author"] for u in unc] == ["Shakespeare", "Middleton", "Heywood"]
    assert max(sure_mean, key=sure_mean.get) == "Marlowe" and min(sure_mean, key=sure_mean.get) == "Jonson"
    U = {u["author"]: u for u in unc}
    assert U["Shakespeare"]["n_sure"] == 677 and U["Shakespeare"]["plays_sure"] == 38 and U["Shakespeare"]["lo"] > 0
    max_move = max(abs(u["mean"] - u["mean_sure"]) for u in unc)
    slug_of = {e["rq"]: e["slug"] for e in C.s7.CASE_STUDIES}
    both = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
    later = both([f"<a href='{slug_of[k]}.html'>{k}</a>" for k in ("RQ18", "RQ25", "RQ26")])
    f3 = lambda v: f"{v:+.3f}".replace("-0.000", "0.000").replace("+0.000", "0.000").replace("-", "&minus;")
    unc_txt = "; ".join(
        f"{u['n_q']} of {u['author']}'s {u['n']} characters ("
        + both([f"<i>{esc(x)}</i>" for x in u["titles"]]) + ")" for u in unc)
    print("uncertain credits:", [(u["author"], u["n_q"], round(u["mean_sure"], 4)) for u in unc],
          "largest move", round(max_move, 4))

    named_rows = []
    for cid in NAMED:
        r = T[T.character_id == cid].iloc[0]
        named_rows.append((who(t, cid), clink(names, r.cluster), f"{r.centroid_sim:.2f}",
                           f"{r.pct:.0%}", "yes" if r.lead else "no"))
    named = T[T.character_id.isin(NAMED)]
    n_low = int((named.pct < .5).sum())

    fig = C.bars_svg([f"{r.author} (n={r.n})" for r in A.itertuples()],
                     [r.mean_adjusted for r in A.itertuples()],
                     fmt="{:+.3f}", ref=0.0, ref_label="corpus mean",
                     marks={i for i, r in enumerate(A.itertuples())
                            if r.author in ("Shakespeare", "Marlowe", "Jonson")})
    hist = C.hist_svg(T.centroid_sim.values,
                      marks=[(T.loc[T.character_id == c, "centroid_sim"].iloc[0], C.short(t, c))
                             for c in ["A11954.31::MACBETH", "A04632.6::VOLPONE",
                                       "A11954.32::HAMLET"]],
                      left_label="least typical", right_label="most typical")

    assert len(L) == 421 and (f"{rho.statistic:.2f}", f"{rho.pvalue:.2f}") == ("0.07", "0.17")
    NOTE = (f"One count on this page changed: {len(L)} leading parts have the catalogue's count of editions, where 414 "
            f"had. The result of that comparison prints the same (Spearman {rho.statistic:.2f}, p = {rho.pvalue:.2f}). "
            "No other figure and no reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Typicality works as a measure of individual
characters, but it is not inversely related to canonicity. Leading parts are as typical as
other parts of the same length (difference {lead[0] - other[0]:+.3f}). A play's number of
editions before 1642 does not predict how typical its leading part is (Spearman
{rho.statistic:.2f}, p = {rho.pvalue:.2f}). Of the nine canonical characters named in the
register, {n_low} fall below the middle of their cluster and {9 - n_low} above it. Authors differ
clearly. Marlowe's characters are the most typical of the eight authors tested and Jonson's
the least. Shakespeare's are slightly above average.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ3 (status EVIDENCE):</b> "Can typicality be treated as a variable of individual
characters, and are canonical protagonists systematically low-typicality blends?"</p>
<p><b>Claim tested:</b> canonical characters are less typical than the rest. <b>Counts for
it:</b> leading parts, much-reprinted plays and the canonical authors' characters score
lower than comparable characters. <b>Counts against it:</b> no difference, or the
reverse.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character page</b>: typicality is shown for every clustered character, with its rank in
the cluster.</li>
<li><b>Cluster page</b>: the roster is sorted from most to least typical; the canonical
characters in part 5 can be found in their rosters.</li>
<li>This study adds the length adjustment and the comparisons by author and edition count,
which the site does not show.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All 6,466 clustered characters are used. A play's leading part is its largest speaking
part. Edition counts are the play's editions before 1642 as recorded in the catalogue fields
joined to the table (available for {len(L):,} of 494 leading parts). The authors are the
three named in the criticism below plus the five others with the most clustered characters;
a play counts for an author when the author is credited alone or with others. The nine
named characters are those listed in the register before this study.</p>
<p class="muted">{C.author_gap_note("They count for no author in this study; three of them are by Middleton or Shirley, who are among the eight authors compared.")}</p>

<h2>4. Results {tag('new')}</h2>
{table(["Test", "Result"], [
    ("Typicality and part length", f"r = {r_len:.2f}; comparisons below use length-adjusted typicality"),
    ("Leading parts, mean adjusted typicality (95% interval)", ci(*lead)),
    ("All other parts", ci(*other)),
    ("Leading parts: typicality against editions before 1642", f"Spearman {rho.statistic:.2f}, p = {rho.pvalue:.2f}, n = {len(L)}"),
    ("Leading parts of plays with 3 or more editions", f"n = {len(multi)}, median typicality {multi.centroid_sim.median():.2f} (all leads {T[T.lead].centroid_sim.median():.2f})"),
])}
<h3>By author: mean length-adjusted typicality</h3>
{table(["Author", "Characters", "Mean adjusted typicality (95% interval)", "Median rank in own cluster"],
       [(esc(r.author), r.n, ci(r.mean_adjusted, r.ci_low, r.ci_high), f"{r.median_percentile_in_cluster:.0%}") for r in A.itertuples()], num=(1,))}
<p class="muted">The dashed line is the corpus mean. Full table: <a href="rq03_author_typicality.csv">rq03_author_typicality.csv</a>.</p>
<p class="muted"><b>Added 8 December 2026.</b> This table counts a play for an author also where
the site's author field marks the credit with a question mark. Such credits are {unc_txt}. Without
them the means are {f3(U['Shakespeare']['mean_sure'])} for Shakespeare (95% interval
{f3(U['Shakespeare']['lo'])} to {f3(U['Shakespeare']['hi'])}), {f3(U['Middleton']['mean_sure'])}
for Middleton and {f3(U['Heywood']['mean_sure'])} for Heywood. No mean moves by more than
{max_move:.3f}; Marlowe's remains the highest and Jonson's the lowest. {later} leave such
credits out, and so count {U['Shakespeare']['n_sure']} characters in
{U['Shakespeare']['plays_sure']} plays for Shakespeare.</p>
<div class="fig">{fig}</div>

<h2>5. Characters</h2>
{table(["Character", "Cluster", "Typicality", "Rank in cluster (100% = most typical)", "Leading part"], named_rows, num=(2, 3))}
<p>The register's list mixes both ends. Macbeth is the eighth least typical of the 242 members of
{clink(names, 18)}, but Prospero, Volpone and Face are among the most typical members of their
clusters. The canonical characters do not share a level of typicality.</p>
<div class="quote-pair">
<blockquote>"To morrow, and to morrow, and to morrow, creeps in this petty pace from day to
day, to the last syllable of recorded time"<cite>Macbeth, <i>Macbeth</i> 5.5, typicality
0.20 (corpus text, First Folio)</cite></blockquote>
<blockquote>"Let me see, a pearl? A diamant? plate? cecchines? good morning's purchase; Why,
this is better then rob churches, yet"<cite>Volpone, <i>Volpone</i> 1.5, typicality 0.47
(corpus text, TCP A04632.6)</cite></blockquote>
</div>
{C.QUOTE_NOTE}

<h2>6. Criticism</h2>
<blockquote>"In the writings of other poets a character is too often an individual; in those
of Shakespeare it is commonly a species."<cite>Samuel Johnson, Preface to Shakespeare
(1765), p. 12 of the edition in the project's References folder</cite></blockquote>
<blockquote>"Marlowe deliberately kept to cartoons … Ben Jonson as deliberately confined
himself to ideograms."<cite>Harold Bloom, <i>Shakespeare: The Invention of the Human</i>,
p. 5</cite></blockquote>
<p>Sharon O'Dair (in Desmet and Sawyer, eds., pp. 81–83) defends the "cartoon" as a self
known through its social roles.</p>
<p><b>Predictions.</b> Johnson predicts high typicality for Shakespeare. Bloom predicts high
typicality for Marlowe and Jonson and low for Shakespeare. The data agree with Bloom on
Marlowe and disagree with him on Jonson, whose characters are the least typical of the eight
authors. Shakespeare's characters are slightly more typical than average, which leans toward
Johnson. Neither critic's view of Shakespeare as an outlier is supported.</p>

<h2>7. Evidence</h2>
<h3>Corpus: distribution of typicality {tag('rec')}</h3>
<div class="fig">{hist}</div>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> typicality is a usable variable: it separates authors consistently and
places characters along a graded scale.</li>
<li><b>Not supported:</b> that canonical characters are low-typicality blends. The register's
examples were chosen from both ends of the scale.</li>
<li><b>Jonson.</b> Jonson's low typicality may reflect his comic method (humours as
exaggerated individuals; see RQ44), or the size of his casts of unusual speakers.</li>
<li><b>Edition counts</b> are a narrow measure of canonicity (pre-1642 print only, and
missing for most First Folio texts). A measure from later reception, such as criticism
volume, is still needed.</li>
<li><b>Cluster centres.</b> Typicality is measured against centres that the characters
themselves help define; an author with many characters in a cluster pulls its centre
toward them. That would raise, not lower, Jonson's score.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes: four tests stated in the script header"),
    ("Result above chance", "The author differences are (intervals exclude 0 for Marlowe, Jonson, Shakespeare); the canonicity claim is not"),
    ("Controls for part length", "Yes: length-adjusted typicality"),
    ("Outside measure of canonicity", "Partly: pre-1642 editions only"),
    ("Engages named criticism", "Yes: Johnson, Bloom, O'Dair"),
    ("Quotations checked against the text analysed", "Yes"),
], ("promising", "The negative result on canonicity and the Marlowe/Jonson contrast are clear. A stronger canonicity measure from later reception is needed before publication."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq03_stockness_canonicity.py</code> (with
<code>common.py</code>).</li>
<li>Criticism: Samuel Johnson, Preface (1765), p. 12 in the edition on disk; Harold Bloom,
<i>Shakespeare: The Invention of the Human</i> (Riverhead, 1998), p. 5; Sharon O'Dair, in
Christy Desmet and Robert Sawyer, eds., pp. 81–83.</li>
</ul>"""
    C.page(SLUG, "Is stockness measurable, and is it lower in canonical characters?", "RQ3",
           body, "RQ3")


if __name__ == "__main__":
    main()
