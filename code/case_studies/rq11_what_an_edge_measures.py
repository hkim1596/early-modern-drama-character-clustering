"""Case study — RQ11: What does a nearest-ancestor edge actually measure?

Builds docs/case-studies/rq11-what-an-edge-measures.html and
docs/case-studies/rq11_edge_controls.csv. Read-only with respect to data/.

For each dated clustered character, its single nearest earlier character from
another play (the top edge), in both spaces. Controls fixed in advance: how
often the top edge joins characters that share
  author     first-named author (anonymous left out)
  company    first-performance company (unknown left out)
  genre      catalogue genre
  date       performance years within 10 years of each other
against the share expected if the earlier character were picked at random
from the same eligible pool (ratio > 1 = the edge prefers that kind of pair).
Bootstrap 95% intervals over characters. Shared sources (Wiggins's Sources
field) are not joined to the project table, so the "common source" control
cannot be run yet.

Usage:  python code/case_studies/rq11_what_an_edge_measures.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, table

SLUG = "rq11-what-an-edge-measures"


def controls(t, sp, space):
    T, top, ok, S, valid = C.ancestor_graph(t, sp, space, 10)
    y = T.yg.values

    def norm(s):
        return np.array([x if x not in ("Anonymous", "Unknown") else "" for x in s.fillna("")])
    facets = {"same author": np.array([a.split(";")[0].strip() for a in norm(T.author)]),
              "same company": norm(T.company), "same genre": norm(T.genre)}
    rows = []
    rng = np.random.default_rng(42)
    for nm, arr in list(facets.items()) + [("within 10 years", None)]:
        obs, exp = [], []
        for j in range(len(T)):
            if not ok[j, 0]:
                continue
            cand = np.where(valid[j])[0]
            if arr is None:
                obs.append(float(y[j] - y[top[j, 0]] <= 10))
                exp.append(((y[j] - y[cand]) <= 10).mean())
                continue
            if not arr[j] or not arr[top[j, 0]]:
                continue
            c2 = cand[arr[cand] != ""]
            if not len(c2):
                continue
            obs.append(float(arr[top[j, 0]] == arr[j]))
            exp.append((arr[c2] == arr[j]).mean())
        obs, exp = np.array(obs), np.array(exp)
        b = [(lambda k: obs[k].mean() / exp[k].mean())(rng.integers(0, len(obs), len(obs)))
             for _ in range(1000)]
        rows.append(dict(space=space, control=nm, edges=len(obs), observed=obs.mean(),
                         expected=exp.mean(), ratio=obs.mean() / exp.mean(),
                         ci_low=np.quantile(b, .025), ci_high=np.quantile(b, .975)))
    return pd.DataFrame(rows)


def main():
    t, sp, names = C.load()
    R = pd.concat([controls(t, sp, "adj"), controls(t, sp, "raw")], ignore_index=True)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(4).to_csv(C.OUT_DIR / "rq11_edge_controls.csv", index=False)
    print(R.round(3).to_string())
    A = R[R.space == "adj"].set_index("control")
    W = R[R.space == "raw"].set_index("control")

    def rrow(r):
        return (esc(r.control), "play-adjusted" if r.space == "adj" else "unadjusted",
                f"{r.edges:,}", f"{r.observed:.1%}", f"{r.expected:.1%}",
                f"{r.ratio:.2f} ({r.ci_low:.2f} to {r.ci_high:.2f})")

    fig = C.bars_svg([f"{c}, play-adjusted" for c in A.index] + [f"{c}, unadjusted" for c in W.index],
                     list(A.ratio) + list(W.ratio), ref=1, ref_label="chance = 1", fmt="{:.2f}",
                     marks=set(range(len(A))))

    # the ratios on the page as published before 8 December 2026 (its csv)
    BEFORE = {('adj', 'same author'): 1.5934, ('adj', 'same company'): 1.33, ('adj', 'same genre'): 1.3899, ('adj', 'within 10 years'): 1.1434, ('raw', 'same author'): 4.3585, ('raw', 'same company'): 2.3119, ('raw', 'same genre'): 2.2274, ('raw', 'within 10 years'): 1.431}
    now_ = {(r.space, r.control): r.ratio for r in R.itertuples()}
    assert list(now_) == list(BEFORE)
    assert max(abs(now_[k] - v) for k, v in BEFORE.items() if k[0] == "adj") < 0.025
    assert max(abs(now_[k] - v) for k, v in BEFORE.items() if k[0] == "raw" and k[1] != "same author") < 0.04
    assert f"{W.loc['same author', 'ratio']:.2f}" == "4.45" and int(A.loc["within 10 years", "edges"]) == 6087
    assert (R.ci_low > 1).all()                                                       # "each preference is real"
    NOTE = ("The author, company, genre and date at the two ends of an edge come from the catalogue records. "
            f"{int(A.loc['within 10 years', 'edges']):,} edges have a date at both ends, where 6,030 had. No ratio in the "
            "play-adjusted space moved by more than 0.02. In the unadjusted space the ratio for a shared author is "
            f"{W.loc['same author', 'ratio']:.2f} (4.36 before), so the finding prints 4.5 where it printed 4.4, and "
            "the other three moved by less than 0.04. Every interval still lies above 1. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> In the play-adjusted space, a character's nearest earlier
character shares its author {A.loc['same author', 'observed']:.0%} of the time (chance
{A.loc['same author', 'expected']:.0%}), its company {A.loc['same company', 'observed']:.0%}
(chance {A.loc['same company', 'expected']:.0%}), and its genre
{A.loc['same genre', 'observed']:.0%} (chance {A.loc['same genre', 'expected']:.0%}). It lies
within ten years {A.loc['within 10 years', 'observed']:.0%} of the time (chance
{A.loc['within 10 years', 'expected']:.0%}). Each preference is real but small. Most edges join
characters by different authors, in different companies and genres. Shared house style and
genre convention are therefore not the main thing an edge measures. They cannot be ruled out
for the rest either, because the controls that would separate borrowing from convention
(shared sources) are not yet in the data. The unadjusted space leans further toward shared
author (ratio {W.loc['same author', 'ratio']:.1f}).</div>
{C.records_note(NOTE, now=("(ratio 4.5)",))}

<h2>1. Question and claim</h2>
<p><b>RQ11 (status OPEN):</b> "Indebtedness, or Stoll's 'kinship, not indebtedness'? Can
influence be separated from convergence on shared convention (genre, common sources, company
style)?"</p>
<p><b>Claim tested:</b> an edge reflects something beyond shared circumstances. <b>Counts for
it:</b> edges that mostly cross author, company and genre. <b>Counts against it:</b> edges that
mostly stay within one author, company or genre, which would point to house style or
convention.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character pages</b> give author, company and genre for both ends of an edge.</li>
<li>RQ6 and RQ7 list edges for named characters; use this study's ratios to judge how much a
shared author or company could explain.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>Every dated clustered character's top edge is used; characters whose own value is unknown
are left out of that control only. The expected share is computed from each character's own
pool of eligible earlier characters, so it allows for the dates and the size of each author's
and company's output.</p>
<p class="muted">{C.author_gap_note("Their characters are left out of the author control, as those of anonymous plays are.")}</p>

<h2>4. Results {tag('new')}</h2>
{table(["Control", "Space", "Edges", "Observed", "Expected", "Ratio (95% interval)"],
       [rrow(r) for r in R.itertuples()], num=(2, 3, 4, 5))}
<div class="fig">{fig}</div>
<p class="muted">Full table: <a href="rq11_edge_controls.csv">rq11_edge_controls.csv</a>.</p>

<h2>5. Characters</h2>
<p>The two strongest edges in RQ6 cross every control: {who(t, 'A15519::GERONTUS')} to
{who(t, 'A68727::SHYLOCK')} (different authors, companies and decades), and
{who(t, 'A04648::MACILENTE')} to {who(t, 'A07074::MALEVOLE')} (Jonson to Marston, an adult
company to a boys' company).</p>

<h2>6. Criticism</h2>
<blockquote>Stoll seeks "not any indebtedness, but a kinship."<cite>E. E. Stoll, <i>Art and
Artifice in Shakespeare</i>, p. 56</cite></blockquote>
<p>Martin Wiggins's catalogue lists each play's verbal sources and the works it mentions
(Vol. I, p. xxx). That field is an outside record of borrowing which could be used to
validate edges.</p>
<p><b>Prediction.</b> If edges measured only kinship in Stoll's sense, they would stay within
genre and period. They lean that way only a little; most edges cross genre, and over half are
more than ten years apart.</p>

<h2>7. Evidence</h2>
<p>Part 4: one figure, both spaces.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> edges are not mainly shared author, company, genre or date.</li>
<li><b>Not settled:</b> influence against convention. A shared-source control and a
date-reversal test are needed.</li>
<li><b>Company data</b> are missing for about a third of plays.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Controls fixed before looking", "Yes: four controls, both spaces"),
    ("Result above chance", "Each preference is small; the main result is that most edges cross all four"),
    ("Separates influence from convention", "No: shared sources are not in the data yet"),
    ("Engages named criticism", "Yes: Stoll, Wiggins"),
    ("Quotations", "None here; see RQ6"),
], ("promising", "The controls make every edge claim in RQ6 and RQ7 more credible. Joining the Wiggins Sources field would make this strong."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq11_what_an_edge_measures.py</code> (with <code>common.py</code>).</li>
<li>Criticism: E. E. Stoll, <i>Art and Artifice in Shakespeare</i> (1933), p. 56; Martin
Wiggins, <i>British Drama 1533–1642</i>, Vol. I, p. xxx.</li>
</ul>"""
    C.page(SLUG, "What does a nearest-ancestor edge measure?", "RQ11", body, "RQ11")


if __name__ == "__main__":
    main()
