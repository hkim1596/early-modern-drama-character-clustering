"""Case study — RQ8: Do style-lineages and function-lineages diverge?

Builds docs/case-studies/rq08-style-vs-function.html and
docs/case-studies/rq08_facet_overlap.csv. Read-only with respect to data/.

Three facets for the same dated clustered characters:
  speech, play-adjusted   the clustering space
  speech, unadjusted      the stored embeddings (keeps play, author, period)
  description             the character's own line in the Wiggins Roles list,
                          with names, bracketed scene references and
                          possessive names removed; TF-IDF over the remaining
                          words (English stop words removed, words in at least
                          3 lines). This is an outside account of who the
                          character is and what it does in the plot, used here
                          as the function facet that the register's planned
                          "character card" was meant to supply.
Tests (fixed in advance):
  1. rank correlation, over 200,000 random pairs of characters with a
     description, between speech similarity and description similarity
  2. for each character with at least 30 eligible earlier characters that have
     descriptions: overlap of its 10 nearest earlier characters in speech and
     in description, against the overlap expected by chance (100 / pool size)
  3. the register's own case, Falstaff (1 Henry IV): ancestors in each facet

Usage:  python code/case_studies/rq08_style_vs_function.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.feature_extraction.text import TfidfVectorizer

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq08-style-vs-function"
CASE = "A11966::FALSTAFF"


def desc(line):
    if not isinstance(line, str):
        return None
    s = C._POSS.sub(" person ", line)
    s = re.sub(r"\b[A-Z][A-Z'’\-]{1,}\b", " ", s)
    s = re.sub(r"\([^)]*\)", " ", s)
    return s.lower()


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    Sr = C.ancestor_graph(t, sp, "raw", 10)[3]
    T = T.merge(t[["character_id", "role_line"]], on="character_id", how="left") \
        if "role_line" not in T.columns else T
    T["desc"] = [desc(x) for x in T.role_line]
    has = T.desc.notna().values
    vec = TfidfVectorizer(stop_words="english", min_df=3, token_pattern=r"[a-z][a-z\-]{2,}")
    D = vec.fit_transform(T.desc[has].fillna(""))
    Dn = np.zeros((len(T), D.shape[1]), np.float32)
    Dn[has] = D.toarray()
    SD = Dn @ Dn.T
    idx = np.where(has)[0]

    rng = np.random.default_rng(42)
    a, b = rng.choice(idx, 200000), rng.choice(idx, 200000)
    m = a != b
    corr = {
        "speech (play-adjusted) and description": spearmanr(S[a[m], b[m]], SD[a[m], b[m]])[0],
        "speech (unadjusted) and description": spearmanr(Sr[a[m], b[m]], SD[a[m], b[m]])[0],
        "speech (play-adjusted) and speech (unadjusted)": spearmanr(S[a[m], b[m]], Sr[a[m], b[m]])[0],
    }

    rows = []
    for i in idx:
        cand = np.where(valid[i] & has)[0]
        if len(cand) < 30:
            continue
        sa = set(cand[np.argsort(-S[i, cand])[:10]])
        sr = set(cand[np.argsort(-Sr[i, cand])[:10]])
        sd = set(cand[np.argsort(-SD[i, cand])[:10]])
        rows.append(dict(character_id=T.character_id[i], pool=len(cand),
                         expected=100 / len(cand), adj_desc=len(sa & sd),
                         raw_desc=len(sr & sd), adj_raw=len(sa & sr)))
    O = pd.DataFrame(rows)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    O.round(4).to_csv(C.OUT_DIR / "rq08_facet_overlap.csv", index=False)
    print(corr, O[["expected", "adj_desc", "raw_desc", "adj_raw"]].mean().round(3).to_dict(),
          (O.adj_desc == 0).mean())

    i = T.index[T.character_id == CASE][0]
    lists = {}
    for nm, M, pool in (("play-adjusted speech", S, valid[i]), ("unadjusted speech", Sr, valid[i]),
                        ("description", SD, valid[i] & has)):
        cand = np.where(pool)[0]
        lists[nm] = cand[np.argsort(-M[i, cand])[:10]]
    case_rows = [(k + 1, *[who(t, T.character_id[lists[nm][k]]) for nm in lists])
                 for k in range(10)]

    # which characters diverge most: high speech similarity to a description-distant ancestor
    hi = O[O.pool >= 200].sort_values(["adj_desc", "adj_raw"]).head(0)

    ovl = O[["adj_desc", "raw_desc", "adj_raw"]].mean()
    fig = C.bars_svg(["play-adjusted speech and description", "unadjusted speech and description",
                      "play-adjusted and unadjusted speech", "chance"],
                     [ovl.adj_desc, ovl.raw_desc, ovl.adj_raw, O.expected.mean()],
                     fmt="{:.2f}", marks={0, 1, 2})

    k_adj, k_raw = "speech (play-adjusted) and description", "speech (unadjusted) and description"
    assert len(idx) == 4781 and (f"{corr[k_adj]:.3f}", f"{corr[k_raw]:.3f}", f"{ovl.adj_desc:.2f}") == ("0.041", "0.212", "0.23")
    assert 1.8 < ovl.adj_desc / O.expected.mean() < 2.5 and (O.adj_desc == 0).mean() > 0.8      # "twice chance"; "share none"
    sp_names = [C.short(t, T.character_id[j]) for j in lists["play-adjusted speech"]]
    assert {"Simplicity", "Lance", "Adam"} <= set(sp_names), sp_names                         # the finding's last sentence
    NOTE = (f"This study uses the catalogue's role lines as descriptions. {len(idx):,} dated clustered characters have "
            "one, where 4,655 had. The rank correlation between likeness of speech and likeness of description is "
            f"{corr[k_adj]:.3f} in the play-adjusted space (0.044 before) and {corr[k_raw]:.3f} in the unadjusted space "
            f"(0.213), and the two lists of ten share {ovl.adj_desc:.2f} characters on average (0.24). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Style lineages and function lineages largely go their
own ways. The function facet here is the Wiggins catalogue's own description of each
character. Speech similarity in the play-adjusted space hardly follows it (rank correlation
{corr['speech (play-adjusted) and description']:.2f} over 200,000 pairs). A character's ten
nearest earlier characters by speech and its ten nearest by description share
{ovl.adj_desc:.2f} characters on average: twice chance ({O.expected.mean():.2f}), but
{(O.adj_desc == 0).mean():.0%} of characters share none. The unadjusted speech space follows
the description more closely ({corr['speech (unadjusted) and description']:.2f}). Falstaff
shows the split: his nearest earlier characters by speech are clowns (Simplicity, Lance,
Adam), and by description they are old men and knights.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ8 (status EVIDENCE):</b> "Can a character inherit its rhetoric from one ancestor and
its dramatic role from another, and is facet divergence itself a literary-historical
finding?"</p>
<p><b>Claim tested:</b> the ancestors found by speech and the ancestors found by role differ.
<b>Counts for it:</b> low agreement between the facets. <b>Counts against it:</b> the same
ancestors in every facet.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character page</b>: the speech side (cluster, typicality, the full speech text).</li>
<li>The Wiggins description is not on the site; it is in the project table
(<code>roles</code> column) and in the printed catalogue.</li>
<li>This study's table in part 5 shows, side by side, the nearest earlier characters by each
facet.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All dated clustered characters with a matched Wiggins line
({len(idx):,}) are used. The register's own example, Falstaff in <i>1 Henry IV</i>, is the
case in part 5. The planned function facet (a character card written from the speeches by a
language model) was never built; the catalogue description stands in for it, and has the
advantage of being written by a person who did not see this project's results.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Pair of facets", "Rank correlation over 200,000 pairs"],
       [(esc(k), f"{v:.3f}") for k, v in corr.items()], num=(1,))}
<h3>Shared ancestors among the ten nearest earlier characters</h3>
<div class="fig">{fig}</div>
<p class="muted">Per-character overlaps: <a href="rq08_facet_overlap.csv">rq08_facet_overlap.csv</a>.</p>

<h2>5. Characters</h2>
<p>{who(t, CASE)}: {clus(t, names, CASE)} {tag('rec')}. Wiggins describes him as "{esc('; '.join((T.role_line[i] or '').split(', ', 1)[-1].split('; ')[:2]))}".</p>
{table(["#", "Play-adjusted speech", "Unadjusted speech", "Description"], case_rows)}
<p>The register recorded, from the 2026-07-06 proof of concept, that Falstaff's Vice and
jester ancestors appeared in the unadjusted space and weakened after play-centering. In the
current run it is the other way round. The play-adjusted space gives the clown line
(Simplicity, Lance, Adam). The unadjusted space gives the long parts of the history plays
(the Bastard, Cade, Richard III), with Will Summers and Sin among them. The description gives
old men and knights.</p>
<div class="quote-pair">
<blockquote>"honour pricks me on yea, but how if honour prick me off when I come on? how then can
honour set to a leg? no, or and arm? no"<cite>Falstaff, <i>1 Henry IV</i> 5.1 (corpus text, TCP
A11966)</cite></blockquote>
<blockquote>"I tell you what sir as I was going a field to serve my father's great horse"
<cite>Mouse, the clown, <i>Mucedorus</i>, for comparison with Falstaff's clown neighbours
(corpus text, TCP A07859)</cite></blockquote>
</div>
{C.QUOTE_NOTE}

<h2>6. Criticism</h2>
<blockquote>"the descendants of the Vice develop into complicated characters rather than
necessarily 'debatable' ones"<cite>Ruth Lunney, "Rewriting the Narrative", p. 75</cite></blockquote>
<blockquote>"not even Volpone … undergoes significant change, but Falstaff, like Hamlet, is
always transforming himself"<cite>Harold Bloom, <i>Shakespeare: The Invention of the Human</i>,
p. 281</cite></blockquote>
<p><b>Predictions.</b> Lunney's account of the Vice's descendants predicts a speech lineage that
runs through comic and Vice-like characters while the roles change. Falstaff's
play-adjusted speech ancestors fit that: clowns, while his role is an old knight's.</p>

<h2>7. Evidence</h2>
<p>Part 4 gives the corpus-level agreement between facets; part 5 gives one character's three
lineages.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> facets diverge; the speech lineage of most characters is not their role
lineage.</li>
<li><b>Short descriptions.</b> Many Wiggins lines are a few words ("a servant"); description
similarity is coarse, which lowers agreement.</li>
<li><b>Why the unadjusted space agrees more.</b> It keeps what a character shares with its
play and period, and the descriptions also carry period information (titles, offices).</li>
<li><b>The earlier Falstaff observation</b> does not reproduce; it came from the run before
duplicate editions were removed.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests fixed before looking", "Yes"),
    ("Result above chance", "Agreement is above chance but low, which is the result"),
    ("Outside function facet", "Yes: the Wiggins description, not derived from the speeches"),
    ("Engages named criticism", "Yes: Lunney, Bloom"),
    ("Quotations checked against the text analysed", "Yes"),
], ("promising", "The divergence is clear and uses an outside facet. A fuller function facet (plot role from the Wiggins plot summaries) would make it strong."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq08_style_vs_function.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Ruth Lunney, "Rewriting the Narrative", p. 75 (the essay in the project's
References folder); Bloom (1998), p. 281.</li>
</ul>"""
    C.page(SLUG, "Do style lineages and function lineages diverge?", "RQ8", body, "RQ8")


if __name__ == "__main__":
    main()
