"""Case study — RQ15: Does the clown region reorganize when Armin replaces Kemp?

Builds docs/case-studies/rq15-kemp-to-armin.html and
docs/case-studies/rq15_clown_parts.csv. Read-only with respect to data/.

Cases fixed in advance from one published source, Bart van Es, Shakespeare in
Company (2013):
  Kemp parts   Lance, Bottom, Lancelot Gobbo, Peter, Dogberry   (pp. 83, 89, 167)
  Armin parts  Touchstone, Thersites, Feste, Lavache, Lear's Fool (pp. 167, 178)
Comparison group: clown and fool parts of all other companies, 1585-1614,
found by rule (the head of the character's own Wiggins line, or the speech
name, contains clown, fool or jester), split at 1600.
Tests fixed in advance:
  1. difference in differences on one axis: similarity to the centre of
     cluster 11 minus similarity to the centre of cluster 0 (the two clown
     regions); (Armin - Kemp) - (other companies after 1600 - before 1600);
     permutation of period labels within each group, 10,000 draws
  2. distance between the two groups' mean vectors (1 - cosine), with an
     exact test over all 252 ways to split the ten Shakespeare parts 5/5,
     and a permutation test for the other companies
Usage:  python code/case_studies/rq15_kemp_to_armin.py
"""
from __future__ import annotations

import itertools
import re

import numpy as np
import pandas as pd

import common as C
from common import tag, who, clink, table

SLUG = "rq15-kemp-to-armin"
KEMP = ["A11954.2::LANCE", "A11989::BOTTOM", "A68727::LANCELOT", "A11954.28::PETER", "A11991::DOGBERRY"]
ARMIN = ["A11954.10::TOUCHSTONE", "A11954.25::THERSITES", "A11954.13::FESTE",
         "A11954.12::LAVACHE", "A11978::FOOL"]
PAT = re.compile(r"\b(?:clown|fool|jester)s?\b", re.I)


def own_head(line: str) -> str:
    """The character's own description: the Wiggins line before the first ';',
    cut where a following entry begins (a word with a capital letter after its
    first letter, from the catalogue's small capitals, after the character's
    own name)."""
    s = C._POSS.sub(" ", str(line or "")).split(";")[0]
    words = s.split()
    seen_name = False
    for i, w in enumerate(words):
        if re.search(r"\w[A-Z]", w):
            if seen_name:
                j = i
                while j > 0 and words[j - 1] in {"A", "An", "The", "Master", "Mistress", "Lord", "Lady", "Sir", "Signor", "old", "young"}:
                    j -= 1
                return " ".join(words[:j])
            seen_name = True
    return s


def unit(v):
    return v / np.linalg.norm(v)


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    X, cen = sp["adj"], sp["centroids"]
    pos = {c: i for i, c in enumerate(t.character_id)}
    t["axis"] = X @ cen[11] - X @ cen[0]
    t["sim0"] = X @ cen[0]
    t["sim11"] = X @ cen[11]

    head = t.role_line.map(own_head)
    t["is_clown"] = head.str.contains(PAT) | t.display_name.fillna("").str.contains(PAT)
    ckm = t.company.fillna("").str.contains("Chamberlain|King's Men")
    O = t[t.clustered & t.is_clown & ~ckm & t.yg.between(1585, 1614)].copy()
    O["group"] = np.where(O.yg <= 1599, "other, before 1600", "other, 1600 on")
    S = t.set_index("character_id").loc[KEMP + ARMIN].reset_index()
    S["group"] = ["Kemp"] * 5 + ["Armin"] * 5
    allp = pd.concat([S, O])
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    allp[["character_id", "display_name", "title", "yg", "company", "group", "cluster",
          "sim0", "sim11", "axis", "role_line"]].round(4).to_csv(C.OUT_DIR / "rq15_clown_parts.csv", index=False)

    # test 1: difference in differences
    a_k, a_a = S.axis.values[:5], S.axis.values[5:]
    pre, post = O[O.yg <= 1599].axis.values, O[O.yg >= 1600].axis.values
    did = (a_a.mean() - a_k.mean()) - (post.mean() - pre.mean())
    rng = np.random.default_rng(42)
    sa, so = S.axis.values, O.axis.values
    null = []
    for _ in range(10000):
        p1, p2 = rng.permutation(sa), rng.permutation(so)
        null.append((p1[5:].mean() - p1[:5].mean()) - (p2[len(pre):].mean() - p2[:len(pre)].mean()))
    p_did = float(np.mean(np.abs(null) >= abs(did)))

    # test 2: distance between group means
    def gap(a, b):
        return 1 - float(unit(X[[pos[c] for c in a]].mean(0)) @ unit(X[[pos[c] for c in b]].mean(0)))
    ten = KEMP + ARMIN
    g_s = gap(KEMP, ARMIN)
    nulls = [gap([ten[i] for i in range(10) if i not in s], [ten[i] for i in s])
             for s in itertools.combinations(range(10), 5)]
    p_s = float(np.mean(np.array(nulls) >= g_s - 1e-12))
    o_pre, o_post = O[O.yg <= 1599].character_id.tolist(), O[O.yg >= 1600].character_id.tolist()
    g_o = gap(o_pre, o_post)
    pool = o_pre + o_post
    nullo = []
    for _ in range(5000):
        q = list(rng.permutation(pool))
        nullo.append(gap(q[:len(o_pre)], q[len(o_pre):]))
    p_o = float(np.mean(np.array(nullo) >= g_o))
    print(f"DiD {did:.3f} p {p_did:.3f}; gap Shakespeare {g_s:.3f} p {p_s:.3f}; other {g_o:.3f} p {p_o:.3f}")
    print(S[["display_name", "group", "cluster", "sim0", "sim11", "axis"]].round(3).to_string())
    print(len(pre), len(post))

    k0 = int((S.cluster.values[:5] == 0).sum()), int((S.cluster.values[:5] == 11).sum())
    a0 = int((S.cluster.values[5:] == 0).sum()), int((S.cluster.values[5:] == 11).sum())
    ok = O.cluster.isin([0, 11])
    share_pre = float(ok[O.yg <= 1599].mean())
    share_post = float(ok[O.yg >= 1600].mean())
    fig = C.bars_svg(
        [f"{r.display_name.title()} ({r.group})" for r in S.itertuples()]
        + ["other companies, before 1600 (mean)", "other companies, 1600 on (mean)"],
        [round(float(v), 2) + 0.0 for v in list(S.axis.values) + [pre.mean(), post.mean()]],
        fmt="{:+.2f}", ref=0.0,
        ref_label="equal similarity to clusters 11 and 0")

    low = S[(S.group == "Kemp") & (S.sim0 < S[S.group == "Armin"].sim0.min())]
    low_names = ", ".join(n.title() for n in low.display_name)

    def srow(r):
        return (who(t, r.character_id), r.group, C.clus(t, names, r.character_id),
                f"{r.sim0:.2f}", f"{r.sim11:.2f}", f"{round(float(r.axis), 2) + 0.0:+.2f}")

    body = f"""
<div class="finding"><b>Finding.</b> The test does not show the change that theatre history
describes. Five parts written for Will Kemp and five written for Robert Armin, as listed by Bart
van Es, are no further apart than a random split of the same ten parts (exact p =
{p_s:.2f}). On the axis between the two clown regions, the shift from Kemp to Armin is not
different from the shift among other companies' clowns over the same years (difference
{did:+.3f}, p = {p_did:.2f}). Both sets sit mainly in {clink(names, 0)} and
{clink(names, 11)}. With five parts on each side, the test can detect only a large change.</div>

<h2>1. Question and claim</h2>
<p><b>RQ15 (status OPEN):</b> "Kemp&rarr;Armin flip: do Chamberlain's/King's Men clowns shift
region pre/post 1600 while other companies' clowns stay put (difference-in-differences
design)?"</p>
<p><b>Claim tested:</b> when Armin replaced Kemp as the company's clown in 1600, the speech
of the company's clown parts moved to a different region, and other companies' clowns did
not move in the same way.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b> for {clink(names, 0)} and {clink(names, 11)}: most clown and fool
parts, from all companies, are in one of these two.</li>
<li><b>Character pages</b> for the ten parts in part 5: each shows the part's cluster and
nearest neighbours.</li>
<li>This study adds the two-group comparison, which the site does not show.</li>
</ol>

<h2>3. Case selection rule</h2>
<ul>
<li><b>Kemp parts</b> (5): Lance, Bottom, Lancelot Gobbo, Peter, Dogberry, as listed by van Es
(pp. 83, 89, 167). Costard and other parts sometimes given to Kemp are left out because van Es
does not name them.</li>
<li><b>Armin parts</b> (5): Touchstone, Thersites, Feste, Lavache (van Es's "Lavatch") and the
Fool in <i>King Lear</i> (pp. 167, 178).</li>
<li><b>Other companies</b>: every clustered part dated 1585&ndash;1614 whose own Wiggins
description, or speech name, contains <i>clown</i>, <i>fool</i> or <i>jester</i>, in plays
not assigned to the Chamberlain's or King's Men: {len(pre)} before 1600 and {len(post)} from
1600 on. Full list: <a href="rq15_clown_parts.csv">rq15_clown_parts.csv</a>.</li>
<li>The Shakespeare texts are the corpus texts; most are First Folio texts.</li>
</ul>

<h2>4. Results {tag('new')}</h2>
<h3>Position on the axis between the two clown regions</h3>
<p>Each value is similarity to the centre of cluster 11 minus similarity to the centre of
cluster 0, in the play-adjusted space. Positive means nearer to {clink(names, 11)}.</p>
<div class="fig">{fig}</div>
{table(["Test", "Value", "p"],
       [("Difference in differences, (Armin &minus; Kemp) &minus; (other companies after &minus; before)", f"{did:+.3f}", f"{p_did:.2f}"),
        ("Distance between Kemp and Armin mean vectors", f"{g_s:.3f}", f"{p_s:.2f} (exact, 252 splits)"),
        ("Distance between other companies' clowns before and after 1600", f"{g_o:.3f}", f"{p_o:.2f}")], num=(1,))}
<p class="muted">Kemp parts in cluster 0: {k0[0]}, in cluster 11: {k0[1]}. Armin parts in
cluster 0: {a0[0]}, in cluster 11: {a0[1]}. Other companies' clowns in either cluster:
{share_pre:.0%} before 1600, {share_post:.0%} from 1600 on.</p>

<h2>5. Characters</h2>
{table(["Part", "Actor (van Es)", "Cluster", "Similarity to cluster 0", "Similarity to cluster 11", "Axis"],
       [srow(r) for r in S.itertuples()], num=(3, 4, 5))}
<p>A pattern seen after the tests were run, not tested: all 5 Armin parts are closer to the
centre of {clink(names, 0)} than {len(low)} of the 5 Kemp parts ({low_names}). In the
plays these Kemp parts are a weaver, two servants and a constable, not fools by occupation.
This may reflect what van Es describes: Kemp played comic tradesmen and servants, Armin played
professional fools. {tag('lead')}</p>

<h2>6. Criticism</h2>
<blockquote>Having written a series of clownish roles for Kemp (such as Launcelot Gobbo, Bottom,
Peter, and Dogberry) Shakespeare began in 1600 to write a series of very different characters
with an explicitly foolish persona: these included Touchstone, Thersites, Feste, and the Fool in
Lear.<cite>Bart van Es, <i>Shakespeare in Company</i> (2013), p. 167</cite></blockquote>
<blockquote>the satirical &lsquo;fool&rsquo;, Robert Armin, is the opposite of the indulgent
&lsquo;clown&rsquo;, Will Kemp.<cite>van Es, p. 163</cite></blockquote>
<p><b>Prediction.</b> If the difference van Es describes is a difference in the kind of speech
the parts have, the Armin parts should sit apart from the Kemp parts, and other companies'
clowns should not move in the same way after 1600. The first half of this prediction is not
met at a level the test can detect.</p>

<h2>7. Evidence</h2>
<p>Parts 4 and 5: the axis figure, three tests, and the table of the ten parts.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> a regional shift in the company's clown parts at 1600 that other
companies do not share.</li>
<li><b>Small numbers.</b> Five parts against five. An exact test on 252 splits cannot reach
p &lt; 0.05 unless the two sets are nearly separate.</li>
<li><b>What the space measures.</b> The space groups speech by its vocabulary and register
(RQ8). Van Es's contrast is partly about the performer's manner, the fool's relation to the
audience, and the part's place in the plot, which may not change the words much.</li>
<li><b>Mixed lists.</b> Dogberry, a Kemp part, was later played by Armin (van Es, p. 178).
Thersites is in a play whose first performance is uncertain.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Cases fixed before looking", "Yes: van Es's lists and a word rule for other companies"),
    ("Result above chance", "No"),
    ("Enough cases", "No: five against five"),
    ("Engages named criticism", "Yes: van Es, quoted with pages"),
    ("Quotations", "Criticism only; characters linked"),
], ("weak", "A clean design with a null result, on too few parts to rule out a moderate change. The lead in part 5 needs a larger set of fool and clown parts to test."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq15_kemp_to_armin.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Bart van Es, <i>Shakespeare in Company</i> (Oxford: Oxford University Press,
2013), pp. 83, 89, 163, 167, 178.</li>
</ul>"""
    C.page(SLUG, "Does the clown region change when Armin replaces Kemp?", "RQ15", body, "RQ15")


if __name__ == "__main__":
    main()
