"""Case study — RQ14: Does marked interiority increase over time, and when?

Builds docs/case-studies/rq14-interiority-over-time.html and
docs/case-studies/rq14_interiority_by_decade.csv. Read-only with respect to data/.

The register suggests soliloquy share or a self-referential register as a
proxy. The corpus text holds each character's speeches without scene context,
so soliloquies cannot be identified. Two word-rate proxies, fixed in advance,
per 1,000 words of a character's speech:
  first person   i, me, my, mine, myself
  inward words   heart, soul, mind, thought(s), think, conscience, bosom,
                 breast, inward, within, myself, fear, grief, passion(s)
Tests: Spearman correlation with first-performance year; decade means;
women against men by decade (gender from the Wiggins line, as in RQ4).

Usage:  python code/case_studies/rq14_interiority_over_time.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr

import common as C
from common import esc, tag, who, table

SLUG = "rq14-interiority-over-time"
FP = {"i", "me", "my", "mine", "myself"}
IN = {"heart", "soul", "mind", "thought", "thoughts", "think", "conscience", "bosom", "breast",
      "inward", "within", "myself", "fear", "grief", "passion", "passions"}


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    T = t[t.clustered & t.yg.notna()].copy()
    C.speech(t, T.character_id.iloc[0])
    docs = C._CACHE["speech"]
    fp, inw = [], []
    for cid in T.character_id:
        w = re.findall(r"[a-z']+", str(docs.get(cid, "")).lower())
        n = max(1, len(w))
        fp.append(sum(x in FP for x in w) / n * 1000)
        inw.append(sum(x in IN for x in w) / n * 1000)
    T["first_person"] = fp
    T["inward"] = inw
    T["decade"] = (T.yg.clip(1559, 1640) // 10 * 10).astype(int)
    by = T.groupby("decade")[["first_person", "inward"]].mean()
    g = T[T.gender != "unknown"]
    bg = g.groupby(["decade", "gender"])[["first_person", "inward"]].mean().unstack()
    out = by.join(bg.set_axis([f"{a} {b}" for a, b in bg.columns], axis=1))
    out.insert(0, "characters", T.groupby("decade").size())
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(2).to_csv(C.OUT_DIR / "rq14_interiority_by_decade.csv")
    r_fp = spearmanr(T.yg, T.first_person)
    r_in = spearmanr(T.yg, T.inward)
    gf, gm = g[g.gender == "female"], g[g.gender == "male"]
    mw_fp = mannwhitneyu(gf.first_person, gm.first_person)
    mw_in = mannwhitneyu(gf.inward, gm.inward)
    print(out.round(1).to_string(), r_fp, r_in, mw_fp.pvalue, mw_in.pvalue)

    xs = by.index.values.astype(float)
    fig = C.line_svg({"women, inward": (bg.index.values.astype(float), bg[("inward", "female")].values),
                      "men, inward": (bg.index.values.astype(float), bg[("inward", "male")].values),
                      "all, inward": (xs, by.inward.values)},
                     ylab="inward words per 1,000", xlab="decade (performance-first)", fmt="{:.1f}")
    fig2 = C.line_svg({"women": (bg.index.values.astype(float), bg[("first_person", "female")].values),
                       "men": (bg.index.values.astype(float), bg[("first_person", "male")].values)},
                      ylab="first-person words per 1,000", xlab="decade", fmt="{:.0f}")
    leads = T[T.n_words == T.groupby("TCP").n_words.transform("max")]
    top_in = leads[leads.n_words >= 3000].nlargest(6, "inward")

    def pf(p):
        return "p &lt; 0.001" if p < 0.0005 else f"p = {p:.3f}"

    assert (len(T), len(g)) == (6097, 3228)
    assert (f"{r_fp.statistic:.2f}", f"{r_fp.pvalue:.2f}", f"{r_in.statistic:.2f}") == ("0.01", "0.66", "-0.05") and r_in.pvalue < 0.0005
    five = [d for d in bg.index if 1590 <= d <= 1630]                                 # "in every decade from the 1590s to the 1630s"
    assert len(five) == 5 and all(bg.loc[d, (m_, "female")] > bg.loc[d, (m_, "male")] for d in five for m_ in ("first_person", "inward"))
    NOTE = (f"{len(T):,} dated clustered characters are used, where 6,040 were, and gender is known for {len(g):,} of "
            f"them (3,156). The first-person rate still does not change with date (Spearman {r_fp.statistic:.2f}, "
            f"p = {r_fp.pvalue:.2f}; p was 0.42). Inward words still fall slightly ({r_in.statistic:.2f}, {pf(r_in.pvalue)}; "
            "before -0.04, p = 0.001). Women's parts use both more than men's in every decade from the 1590s to the "
            "1630s, as before; the rate of inward words in men's parts prints 6.4 per 1,000 words, where it printed "
            "6.5. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Two word-based measures of a self-referring, inward
register show no rise across the period. The first-person rate does not change with date
(Spearman {r_fp.statistic:.2f}, p = {r_fp.pvalue:.2f}). Inward words (heart, soul, mind,
conscience, grief and the like) fall slightly ({r_in.statistic:.2f}, {pf(r_in.pvalue)}). Women's
parts use both more than men's in every decade from the 1590s to the 1630s (first person
{gf.first_person.mean():.0f} against {gm.first_person.mean():.0f} per 1,000 words; inward words
{gf.inward.mean():.1f} against {gm.inward.mean():.1f}). By these measures there is no date at which
interiority appears, and no sign that women's parts lack it. The register's preferred
measure, soliloquy share, cannot be computed from the corpus text.</div>
{C.records_note(NOTE, now=("inward words 8.0 against 6.4",))}

<h2>1. Question and claim</h2>
<p><b>RQ14 (status OPEN):</b> "The Belsey-vs-Maus decade panel: does an interiority proxy
(soliloquy share, self-referential register) trend across decades, and does the timing match
either account?"</p>
<p><b>Claim tested:</b> inward speech increases over the period. Catherine Belsey places the
interior subject after the period; Katharine Eisaman Maus finds a concern with inwardness
throughout it. A rise within the period would support neither in its strong form; a flat line
is compatible with Maus.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character pages</b>: the full speech text, where the words counted here can be read in
context.</li>
<li>This study adds the counts, which the site does not show.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All dated clustered characters ({len(T):,}). Word lists fixed in advance (script header).
Gender is known for {len(g):,} of them.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Decade", "Characters", "First person", "Inward words", "Women, first person", "Men, first person", "Women, inward", "Men, inward"],
       [(f"{d}s", int(r['characters']), f"{r['first_person']:.1f}", f"{r['inward']:.1f}",
         f"{r.get('first_person female', np.nan):.1f}", f"{r.get('first_person male', np.nan):.1f}",
         f"{r.get('inward female', np.nan):.1f}", f"{r.get('inward male', np.nan):.1f}")
        for d, r in out.iterrows()], num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Rates per 1,000 words. Women against men over all decades: first person
p = {mw_fp.pvalue:.1e}, inward words p = {mw_in.pvalue:.1e} (Mann-Whitney). Full table:
<a href="rq14_interiority_by_decade.csv">rq14_interiority_by_decade.csv</a>.</p>
<h3>Inward words by decade</h3>
<div class="fig">{fig}</div>
<h3>First-person words by decade</h3>
<div class="fig">{fig2}</div>

<h2>5. Characters</h2>
<p>Leading parts of 3,000 words or more with the highest rate of inward words:</p>
{table(["Character", "Inward words per 1,000", "First person per 1,000"],
       [(who(t, r.character_id), f"{r.inward:.1f}", f"{r.first_person:.0f}") for r in top_in.itertuples()], num=(1, 2))}

<h2>6. Criticism</h2>
<p>Marcus Nordlund, <i>The Shakespearean Inside</i> (2017), pp. 11 and 162&ndash;64, counts soliloquies and solo asides. He finds that eleven Shakespeare plays have &ldquo;zero female insides&rdquo; and that soliloquies of planning become rarer after 1590&ndash;94.</p>
<p><b>Prediction.</b> If women's parts lacked inner life in the way Nordlund's count suggests,
women should use fewer inward words. They use more. Nordlund counts soliloquies of planning,
a narrower thing than the word rates here, so the two results can both stand.</p>

<h2>7. Evidence</h2>
<p>Part 4: decade table and two figures.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> a rise in inward speech across the period, by these measures.</li>
<li><b>Supported:</b> women's parts use more first-person and inward words than men's.</li>
<li><b>Proxy.</b> Word rates are a crude stand-in for interiority. Soliloquy share needs the
play texts with scene and stage information, which the corpus text does not keep for each
speech.</li>
<li><b>Grief words</b> are part of the list; women's parts include many mourners (RQ4), which
raises their rate.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Measures fixed before looking", "Yes"),
    ("Result above chance", "The gender difference is; the trend is flat or slightly down"),
    ("Valid measure of interiority", "Weak: word rates only; soliloquies not identifiable"),
    ("Engages named criticism", "Partly: Nordlund; Belsey and Maus named but not quoted"),
    ("Quotations", "None; characters linked"),
], ("weak", "The negative trend result and the gender contrast are clear but rest on a crude proxy. A soliloquy measure from the full play texts is needed."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq14_interiority_over_time.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Marcus Nordlund, <i>The Shakespearean Inside: A Study of the Complete Soliloquies and Solo Asides</i> (2017), pp. 11, 162–64;
Catherine Belsey, <i>The Subject of Tragedy</i> (1985); Katharine Eisaman Maus,
<i>Inwardness and Theater in the English Renaissance</i> (1995).</li>
</ul>"""
    C.page(SLUG, "Does inward speech increase over time?", "RQ14", body, "RQ14")


if __name__ == "__main__":
    main()
