"""Case study — RQ4: What organizes the space once length and play identity are removed?

Builds docs/case-studies/rq04-organizing-axes.html and docs/case-studies/rq04_facets.csv.
Read-only with respect to data/.

Facets compared (each only where known):
  genre, decade (performance-first), author (anonymous left out), company
  (unknown left out)                 -- from the project table
  gender, social rank                -- from the character's own line in the
                                        Wiggins Roles list (common.role_entry,
                                        common.gender_of; rank rule below)
  part length (fifths of log words)  -- left after length deflation
  play                               -- removed by play-centering; a check
Two measures, because the facets have different numbers of categories:
  neighbour agreement   for each character, the share of its 10 nearest
                        characters (play-adjusted space) with the same facet
                        value; reported as kappa = (agreement - chance) /
                        (1 - chance), chance = sum of squared category shares
  Cramer's V            between cluster and facet
Rank rule (first match wins, on the whole Wiggins line, possessives kept so
that "the Duke's daughter" counts as noble): servant words, then royal, noble,
gentry, commoner occupations. Fixed before any result was computed.

Usage:  python code/case_studies/rq04_organizing_axes.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq04-organizing-axes"
RANK = [
    ("servant", r"\b(servant|servingman|serving-man|page|maid|waiting-woman|waiting-gentlewoman|"
                r"steward|butler|footman|groom|lackey|attendant|nurse|man to|apprentice)\b"),
    ("royal", r"\b(king|queen|prince|princess|emperor|empress|sultan|sultana)\b"),
    ("noble", r"\b(duke|duchess|earl|countess|count|marquis|marquess|baron|nobleman|"
              r"noblewoman|lord|lady|cardinal|archbishop|bishop|viscount)\b"),
    ("gentry", r"\b(sir|knight|gentleman|gentlewoman|squire|esquire|gallant)\b"),
    ("commoner", r"\b(citizen|merchant|goldsmith|tradesman|shoemaker|tailor|smith|carpenter|"
                 r"weaver|innkeeper|host|hostess|vintner|tapster|shepherd|shepherdess|"
                 r"countryman|peasant|farmer|yeoman|clown|beggar|soldier|sailor|fisherman|"
                 r"miller|butcher|baker|cobbler|constable|watchman|apothecary|usurer|"
                 r"scrivener|bawd|courtesan|whore|thief|pedlar)\b"),
]
K = 10


def rank_of(line):
    if not line:
        return None
    for k, p in RANK:
        if re.search(p, line, re.I):
            return k
    return None


def cramer(a, b):
    ct = pd.crosstab(a, b).values
    n = ct.sum()
    e = np.outer(ct.sum(1), ct.sum(0)) / n
    return float(np.sqrt(((ct - e) ** 2 / e).sum() / (n * (min(ct.shape) - 1))))


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    X = sp["adj"][m]
    G = X @ X.T
    np.fill_diagonal(G, -9)
    nbr = np.argsort(-G, 1)[:, :K]

    T["rank"] = [rank_of(x) for x in T.role_line]
    T["decade"] = (T.yg // 10 * 10)
    facets = {
        "gender": T.gender.where(T.gender != "unknown"),
        "social rank": T["rank"],
        "part length (fifths)": pd.Series(pd.qcut(np.log(T.n_words), 5, labels=False)),
        "genre": T.genre.where(T.genre.fillna("") != ""),
        "company": T.company.where(~T.company.fillna("").isin(["", "Unknown"])),
        "decade": T.decade,
        "author": T.author.where(~T.author.fillna("").isin(["", "Anonymous"])),
        "play (removed by design)": T.TCP,
    }

    def knn(lab):
        ok = lab.notna().values
        L = lab.values
        agree = []
        for i in np.where(ok)[0]:
            nb = [j for j in nbr[i] if ok[j]]
            if nb:
                agree.append(np.mean([L[j] == L[i] for j in nb]))
        p = lab[ok].value_counts(normalize=True)
        ch = float((p ** 2).sum())
        a = float(np.mean(agree))
        return int(ok.sum()), a, ch, (a - ch) / (1 - ch)

    rows = []
    for f, lab in facets.items():
        n, a, ch, kap = knn(lab)
        s = lab.notna()
        rows.append(dict(facet=f, n_known=n, categories=int(lab.nunique()),
                         neighbour_agreement=a, chance=ch, kappa=kap,
                         cramers_v=cramer(T.cluster[s], lab[s])))
    R = pd.DataFrame(rows).sort_values("kappa", ascending=False)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(4).to_csv(C.OUT_DIR / "rq04_facets.csv", index=False)
    print(R.round(3).to_string())

    g = T[T.gender != "unknown"]
    fs = g.groupby("cluster").gender.apply(lambda s: (s == "female").mean()).sort_values()
    overall_f = float((g.gender == "female").mean())
    lo, hi = int(fs.index[0]), int(fs.index[-1])
    f_in_lo = g[(g.cluster == lo) & (g.gender == "female")].nlargest(1, "n_words").character_id.iloc[0]
    m_in_hi = g[(g.cluster == hi) & (g.gender == "male")].nlargest(1, "n_words").character_id.iloc[0]
    print("cases", lo, hi, f_in_lo, m_in_hi)
    rk = T[T["rank"].notna()]
    rank_tab = pd.crosstab(rk.cluster, rk["rank"], normalize="index")

    R2 = R[~R.facet.str.startswith("play")]
    fig = C.bars_svg([f"{r.facet} (n={r.n_known:,})" for r in R2.itertuples()],
                     R2.kappa.tolist(), fmt="{:.3f}",
                     marks={i for i, r in enumerate(R2.itertuples())
                            if r.facet in ("gender", "social rank")})
    gfig = C.bars_svg([f"{k} {names[k]}" for k in fs.index], fs.values.tolist(),
                      ref=overall_f, ref_label=f"all {overall_f:.0%}", fmt="{:.0%}")
    top_rank = {r: rank_tab[r].idxmax() for r in rank_tab.columns}

    # kappa of each facet on the page as published before 8 December 2026 (its csv)
    BEFORE = {'gender': 0.2193, 'part length (fifths)': 0.1503, 'social rank': 0.1497, 'genre': 0.1193, 'company': 0.0735, 'decade': 0.0695, 'author': 0.0568, 'play (removed by design)': 0.04}
    Rf = R.set_index("facet")
    assert list(R.facet) == list(BEFORE), "the order of the facets changed"
    assert max(abs(Rf.kappa[k] - v) for k, v in BEFORE.items()) < 0.002
    assert [int(Rf.n_known[k]) for k in ("gender", "social rank", "genre", "company", "decade")] == [3228, 2676, 5968, 4238, 6097]
    assert int(Rf.categories["genre"]) == 39 and (lo, f"{fs.iloc[0]:.0%}") == (14, "7%")
    NOTE = ("The labels of this study come from the catalogue records. Gender is now known for 3,228 clustered "
            "characters (3,156 before), rank for 2,676 (2,620), genre for 5,968 (5,911), company for 4,238 (4,202) and "
            "a date for 6,097 (6,040); there are 39 genre labels where there were 38. No kappa moved by as much as "
            "0.002, the order of the facets is the same, and the share of women in the cluster with the fewest prints "
            "7% for 8%. All 73 gender tags that the corrected role lists give were read: 70 are right and 3 are wrong "
            "(a chorus tagged as a man, a captain and an apothecary tagged as women; in each the scanned role list "
            "runs on into the next line). Of the 57 rank tags they give, 13 are wrong (in 8 the rule takes a title in "
            "a phrase such as \"Lady Tailbush's gentleman usher\" for the part's own, in 5 the line runs on) and 9 are "
            "doubtful. The tags are left as the rule gives them.")

    body = f"""
<div class="finding"><b>Finding.</b> Once length and play are removed, the strongest
organizing facet is gender. Social rank comes next, level with what remains of part
length. Genre follows, and company, decade and author come last. A character's ten nearest neighbours share
its gender {R.set_index('facet').loc['gender', 'neighbour_agreement']:.0%} of the time (chance
{R.set_index('facet').loc['gender', 'chance']:.0%}), and its social rank
{R.set_index('facet').loc['social rank', 'neighbour_agreement']:.0%} of the time (chance
{R.set_index('facet').loc['social rank', 'chance']:.0%}). The share of women runs from
{fs.iloc[0]:.0%} in {clink(names, lo)} to {fs.iloc[-1]:.0%} in {clink(names, hi)}. Some part
length remains in the space after the length correction.</div>
{C.records_note(NOTE, now=("Gender is known for 3,228 characters and rank for 2,676",))}

<h2>1. Question and claim</h2>
<p><b>RQ4 (status OPEN):</b> "Dramatic function vs social rank vs register vs genre: which
is the dominant organizing axis of character-space?"</p>
<p><b>Claim tested:</b> the space is organized by who the character is (gender, rank) more than
by what kind of play it is in (genre, date, company, author). Each facet is measured in the
same way, so the facets can be ranked. Dramatic function has no outside label yet; the
type words of RQ2 are the nearest substitute.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b>: each page lists genre and decade lifts; compare them with the
gender shares in part 4 of this study.</li>
<li><b>Interactive map</b>: colour is by cluster; the regions of women's parts
({clink(names, 1)}, {clink(names, 4)}) and of kings and statesmen ({clink(names, 8)},
{clink(names, 18)}) lie at opposite sides.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All clustered characters with a known value of each facet are used. Gender and rank come
from the character's own line in the Wiggins Roles list. The gender rule takes the first
gendered word in the head of the line, after removing phrases that name another person in
the possessive ("Duke Senior's daughter" counts as a daughter). The rank rule is in the
script header. Gender is known for {facets['gender'].notna().sum():,} characters and rank
for {facets['social rank'].notna().sum():,}. The rule was checked by reading
random samples of 60 lines. Three earlier versions were corrected after such checks: the
first made 4 errors in 60 (role lines that ran on into the next entry), the second 1 in 60
("her" referring to another person), the third matched one character to a namesake's line
(Mary Bloodhound to her father's). With the final rules, lines shared by two people of the
same surname are left unmatched rather than guessed. The
two characters named in part 5 were chosen by rule: the largest female part in the cluster with the
fewest women, and the largest male part in the cluster with the most.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Facet", "Characters with a value", "Categories", "Neighbour agreement", "Chance", "Kappa", "Cramér's V with cluster"],
       [(esc(r.facet), f"{r.n_known:,}", r.categories, f"{r.neighbour_agreement:.1%}", f"{r.chance:.1%}",
         f"{r.kappa:.3f}", f"{r.cramers_v:.3f}") for r in R.itertuples()], num=(1, 2, 3, 4, 5, 6))}
<p class="muted">Kappa = how far neighbour agreement is above chance, on a scale where 0 is
chance and 1 is perfect. Cramér's V depends on the number of categories, so compare it only
between facets with similar numbers. Full table: <a href="rq04_facets.csv">rq04_facets.csv</a>.</p>
<div class="fig">{fig}</div>
<h3>Share of women in each cluster (characters with known gender)</h3>
<div class="fig">{gfig}</div>
<h3>Where each rank is most concentrated</h3>
{table(["Rank", "Cluster with the highest share", "Share in that cluster"],
       [(esc(r), clink(names, k), f"{rank_tab.loc[k, r]:.0%}") for r, k in top_rank.items()], num=(2,))}

<h2>5. Characters</h2>
<p>{who(t, f_in_lo)}: {clus(t, names, f_in_lo)}, a woman in the cluster with the fewest women.
{who(t, m_in_hi)}: {clus(t, names, m_in_hi)}, a man in the cluster with the most women.</p>
<p>Gender is the strongest facet, but it is far from a division into two regions:
{1 - fs.iloc[-1]:.0%} of the characters of known gender in {clink(names, hi)} are men, and every cluster has some women.</p>

<h2>6. Criticism</h2>
<blockquote>Ambition and lust are "practically the only two" motives admitted in tragedy.
<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i>, p. 56</cite></blockquote>
<p>Lily B. Campbell (<i>Shakespeare's Tragic Heroes</i>, pp. 109, 148, 175, 208) reads
<i>Hamlet</i>, <i>Othello</i>, <i>King Lear</i> and <i>Macbeth</i> as tragedies of grief,
jealousy, wrath and fear. Madeleine Doran (<i>Endeavors of Art</i>, p. 219) gives the
rhetorical attributes of a person, which include nature (sex, nation, age) and fortune
(rank, wealth).</p>
<p><b>Predictions.</b> Bradbrook and Campbell point to passion as an axis. Doran's
attributes point to gender and rank. The facets tested here support Doran's list. Passion
has no outside label yet, but the clusters named for grief ({clink(names, 10)},
{clink(names, 19)}) suggest it is a further axis worth coding.</p>

<h2>7. Evidence</h2>
<p>The two figures in part 4 show the facets in one scale and the gender gradient across
clusters.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> person attributes organize the space more than genre, date, company or
author.</li>
<li><b>Authors.</b> {C.author_gap_note("They are left out of the author facet, as anonymous plays are.")}</li>
<li><b>Coverage.</b> Gender and rank are known only where the Wiggins line could be matched
and is informative, which leaves out most First Folio texts and many minor parts.</li>
<li><b>Words that name gender.</b> Name masking does not remove words such as "my lord",
"madam" or "husband" in a character's speech. Part of the gender signal is these words.</li>
<li><b>Function.</b> Dramatic function is not coded and may explain more than any facet
here; the stable task types of RQ2 are a first step.</li>
<li><b>Length</b> still organizes the space a little (kappa
{R.set_index('facet').loc['part length (fifths)', 'kappa']:.3f}) after three rounds of
deflation.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Facets and rules fixed before looking", "Yes"),
    ("Result above chance", "Yes for every facet; the ranking is the result"),
    ("Outside labels", "Yes: Wiggins Roles for gender and rank; catalogue fields for the rest"),
    ("Coding checked by hand", "Gender: four random checks of 60 lines; the errors found were fixed in the matching. Rank: not checked"),
    ("Engages named criticism", "Yes: Bradbrook, Campbell, Doran"),
    ("Quotations checked against the text analysed", "No quotations; characters linked"),
], ("promising", "The ranking of facets is clear and useful for the paper's framing. A hand check of the rank coding and a coded function facet would make it strong."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq04_organizing_axes.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Bradbrook (1935), p. 56; Lily B. Campbell, <i>Shakespeare's Tragic Heroes:
Slaves of Passion</i> (1930), pp. 109, 148, 175, 208; Doran (1954), p. 219.</li>
</ul>"""
    C.page(SLUG, "What organizes the space once length and play are removed?", "RQ4", body, "RQ4")


if __name__ == "__main__":
    main()
