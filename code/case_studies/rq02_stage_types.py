"""Case study — RQ2: Which historical stage types are recoverable from speech alone?

Builds docs/case-studies/rq02-stage-types.html and docs/case-studies/rq02_type_labels.csv.
Read-only with respect to data/.

Outside evidence: the Roles list of Martin Wiggins's British Drama catalogue,
already joined to each play in the project table. For every clustered
character the script finds its own line in that list (common.role_entry) and
looks for the period type words fixed below, before any result was seen.
These words come from the register's own list (Vice, clown, nuntius, braggart,
malcontent, gull) plus the types named in the cluster names.

For each type word:
  n           clustered characters whose Wiggins line uses the word
  top cluster the cluster holding most of them, its share and its lift
              (share / the cluster's share of all characters)
  cohesion    mean cosine similarity between pairs of holders in the
              play-adjusted space, against 1,000 random sets of the same size
              drawn from characters that have a Wiggins line (z score)
A type counts as recovered when its holders are more alike than random sets
(z >= 3) AND at least a quarter of them share one cluster.

Usage:  python code/case_studies/rq02_stage_types.py
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, who, clus, clink, table

SLUG = "rq02-stage-types"
TYPES = {   # label: pattern on the character's Wiggins line (fixed in advance)
    "Vice": r"\b(?:the|a) vice\b(?![-\w])",
    "clown": r"\bclown",
    "fool or jester": r"\b(?:fool|jester)\b",
    "messenger (nuntius)": r"\bmessenger|\bnuntius",
    "braggart": r"\bbragg|\bboast|miles gloriosus",
    "malcontent": r"\bmalcontent",
    "gull": r"\bgull\b",
    "parasite or flatterer": r"\bparasite|\bsycophant|\bflatterer",
    "nurse": r"\bnurse\b",
    "usurer": r"\busurer|money-?lender",
    "pedant or schoolmaster": r"\bpedant|schoolmaster",
    "conjurer, magician or witch": r"\bconjur|\bmagician|\bsorcer|\bwitch\b|\bwizard|\benchanter",
    "ghost": r"\bghost\b",
    "bawd or courtesan": r"\bbawd\b|\bcourtesan|\bwhore\b|\bprostitute",
    "servant": r"\bservant|serving-?man",
}
N_NULL = 1000


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    X = sp["adj"][m]
    base = np.bincount(T.cluster, minlength=25) / len(T)
    pool = np.where(T.role_line.notna())[0]
    rng = np.random.default_rng(42)

    def coh(idx):
        V = X[idx]
        G = V @ V.T
        n = len(idx)
        return (G.sum() - n) / (n * (n - 1))

    rows, holders = [], {}
    for lab, pat in TYPES.items():
        hit = T.role_line.fillna("").str.contains(pat, flags=re.I, regex=True).values
        idx = np.where(hit)[0]
        holders[lab] = idx
        if len(idx) < 5:
            rows.append(dict(type=lab, n=len(idx), top_cluster=None, top_share=None,
                             lift=None, cohesion=None, null_mean=None, z=None,
                             result="too few to test"))
            continue
        vc = T.cluster[idx].value_counts()
        top = int(vc.index[0])
        ob = coh(idx)
        null = np.array([coh(rng.choice(pool, len(idx), replace=False)) for _ in range(N_NULL)])
        z = (ob - null.mean()) / null.std()
        share = vc.iloc[0] / len(idx)
        res = ("recovered" if z >= 3 and share >= .25 else
               "alike but spread across clusters" if z >= 3 else "not recovered")
        rows.append(dict(type=lab, n=len(idx), top_cluster=top, top_share=share,
                         lift=share / base[top], cohesion=ob, null_mean=null.mean(), z=z,
                         result=res))
    R = pd.DataFrame(rows)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.round(4).to_csv(C.OUT_DIR / "rq02_type_labels.csv", index=False)
    print(R.round(3).to_string())

    def rrow(r):
        if r.top_cluster is None or pd.isna(r.top_cluster):
            return (esc(r.type), r.n, "", "", "", "", esc(r.result))
        return (esc(r.type), r.n, clink(names, int(r.top_cluster)), f"{r.top_share:.0%}",
                f"{r.lift:.1f}", f"{r.cohesion:.3f} vs {r.null_mean:.3f} (z {r.z:.1f})",
                f"<b>{esc(r.result)}</b>" if r.result == "recovered" else esc(r.result))

    def members(lab, k=12):
        idx = holders[lab]
        s = T.iloc[idx].sort_values("centroid_sim", ascending=False).head(k)
        return table(["Character", "Wiggins line", "Cluster"],
                     [(who(t, r.character_id), esc((r.role_line or "")[:110]),
                       clink(names, r.cluster)) for r in s.itertuples()])

    rec = R[R.result == "recovered"]
    notrec = R[R.result != "recovered"]
    n_lines = int(T.role_line.notna().sum())
    fig = C.bars_svg([f"{r.type} (n={r.n})" for r in R.dropna(subset=["z"]).itertuples()],
                     R.dropna(subset=["z"]).z.tolist(), ref=3, ref_label="z = 3",
                     fmt="{:.1f}",
                     marks={i for i, r in enumerate(R.dropna(subset=["z"]).itertuples())
                            if r.result == "recovered"})

    # the table as published before 8 December 2026: holders of each type word and the verdict
    BEFORE = {'Vice': (9, 'recovered'),
              'clown': (27, 'recovered'),
              'fool or jester': (15, 'recovered'),
              'messenger (nuntius)': (23, 'recovered'),
              'braggart': (7, 'not recovered'),
              'malcontent': (5, 'not recovered'),
              'gull': (3, 'too few to test'),
              'parasite or flatterer': (19, 'not recovered'),
              'nurse': (18, 'alike but spread across clusters'),
              'usurer': (29, 'alike but spread across clusters'),
              'pedant or schoolmaster': (14, 'recovered'),
              'conjurer, magician or witch': (27, 'recovered'),
              'ghost': (60, 'alike but spread across clusters'),
              'bawd or courtesan': (67, 'alike but spread across clusters'),
              'servant': (257, 'alike but spread across clusters')}
    gained = {k: int(n) - BEFORE[k][0] for k, n in zip(R.type, R.n) if int(n) != BEFORE[k][0]}
    assert gained == {"nurse": 1, "usurer": 1, "pedant or schoolmaster": 1, "ghost": 1, "servant": 4}, gained
    assert all(BEFORE[k][1] == v for k, v in zip(R.type, R.result)), "a verdict changed"
    assert n_lines == 4781 and len(T) == 6466
    Rt = R.set_index("type")
    assert int(Rt.top_cluster["Vice"]) == 11 and Rt.top_share["Vice"] > 0.4      # the finding's last sentence
    assert list(rec.type) == ["Vice", "clown", "fool or jester", "messenger (nuntius)", "pedant or schoolmaster",
                              "conjurer, magician or witch"]
    assert all(Rt.result[k] == "not recovered" for k in ("braggart", "malcontent", "parasite or flatterer"))
    NOTE = (f"This study reads the role lines of the catalogue. {n_lines:,} of the {len(T):,} clustered characters "
            "now have one, where 4,655 had, and five of the fifteen type words gained holders (nurse, usurer, pedant "
            "or schoolmaster and ghost one each, servant four). Shares, lifts and z values moved a little. The "
            "verdict on every type is the same.")

    body = f"""
<div class="finding"><b>Finding.</b> Using the period's own labels from the Wiggins catalogue,
{len(rec)} of the {len(R[R.result != 'too few to test'])} testable stage types are recovered
from masked speech alone: {', '.join(esc(x) for x in rec.type)}. Their holders are far more
alike than random sets of characters, and many share one cluster. The braggart, the
malcontent and the parasite are not recovered: the people the catalogue calls by these names
do not speak alike. The gull cannot be tested, because the catalogue uses the word for only
{len(holders['gull'])} clustered characters. One result runs against the cluster names: the Vices
of the interludes sit mainly in {clink(names, 11)}, not in {clink(names, 15)}.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ2 (status EVIDENCE):</b> "Which types named by theatre history (Vice, clown,
nuntius, braggart, malcontent, gull, …) emerge from masked speech alone, and which named
types dissolve?"</p>
<p><b>Claim tested:</b> a type named in the period is a way of speaking. <b>Counts for
it:</b> the characters given that name are more alike than random characters and gather in
one cluster. <b>Counts against it:</b> they are no more alike than chance. A type that fails
may still be real as a plot function or a costume, but not as a voice.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b>: read the names and the roster of {clink(names, 0)},
{clink(names, 6)}, {clink(names, 20)} and {clink(names, 11)}.</li>
<li><b>Character pages</b>: open the holders listed in part 5 and compare their cluster with
the catalogue's description.</li>
<li><b>Interactive map</b>: use the highlight menu to switch on one cluster and see whether
a type's members sit together.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The labels come from outside the speech data: each play's Roles list in Martin Wiggins,
<i>British Drama 1533–1642: A Catalogue</i>, which the project table already joins to the
play. The script finds each clustered character's own line in that list (matched for
{n_lines:,} of 6,466 characters, {n_lines / 6466:.0%}) and searches it for the type words
below. The list of words was fixed before any result was computed: the register's own list
(Vice, clown, nuntius, braggart, malcontent, gull) and the types named in the cluster names.
Every type is reported, including those that fail.</p>
<p class="muted">Patterns: {'; '.join(f'<b>{esc(k)}</b> <code>{esc(v)}</code>' for k, v in TYPES.items())}.</p>

<h2>4. Results {tag('new')}</h2>
{table(["Type (Wiggins word)", "Holders", "Cluster with most", "Share", "Lift", "Cohesion vs random", "Result"],
       [rrow(r) for r in R.itertuples()], num=(1, 3, 4))}
<p class="muted">Lift = the share in that cluster divided by the cluster's share of all
6,466 characters (1 = no concentration). Cohesion = mean similarity between pairs of holders;
z = how many standard deviations above {N_NULL:,} random sets of the same size. Full table:
<a href="rq02_type_labels.csv">rq02_type_labels.csv</a>.</p>
<div class="fig">{fig}</div>

<h2>5. Characters</h2>
<h3>The Vice: interlude Vices, most typical first</h3>
{members('Vice')}
<p>Nichol Newfangle and Ill Report, the two most typical Vices, are among the most typical
members of {clink(names, 11)}. The speech region of the Vice is the tavern railer's: abuse,
oaths and jokes addressed to the audience. {clink(names, 15)} holds devils and grotesques
rather than the Vice himself.</p>
<h3>The clown</h3>
{members('clown', 8)}
<h3>The braggart: a type that does not hold together</h3>
{members('braggart')}
<div class="quote-pair">
<blockquote>"Marry here was a benediction of the Devil's good grace, body of me I was so
afraid I was like to bestench the place."<cite>Nichol Newfangle, the Vice, <i>Like Will to
Like</i> (corpus text, TCP A01353)</cite></blockquote>
<blockquote>"I tell you what sir as I was going a field to serve my father's great horse, and
carried a bottle of hay upon my head, now do you see sir, I fast hoodwinked, that I could
see nothing"<cite>Mouse, the clown, <i>Mucedorus</i> (corpus text, TCP A07859)</cite></blockquote>
</div>
<blockquote>"I fight not with my tongue, this is my Oratrix."<cite>Basilisco, a braggart,
<i>Soliman and Perseda</i> (corpus text, TCP A12578). The seven characters the catalogue
calls braggarts fall in {T.iloc[holders['braggart']].cluster.nunique()} different
clusters.</cite></blockquote>
{C.QUOTE_NOTE}

<h2>6. Criticism</h2>
<p>The register names the types from theatre history. Two passages state the opposite
expectations for this test:</p>
<blockquote>"the system of rigidly defined types"<cite>M. C. Bradbrook, <i>Themes and
Conventions of Elizabethan Tragedy</i>, p. 61</cite></blockquote>
<blockquote>"a soldier counted a great bragger … a scholar simple … a courtier,
flattering"<cite>Thomas Wilson, quoted by Madeleine Doran, <i>Endeavors of Art</i>, p. 220,
on decorum of the person</cite></blockquote>
<p><b>Predictions.</b> If decorum assigned each kind of person a manner of speech, as Wilson
says, the braggart soldier should be recovered as clearly as the clown. He is not. The types
that are recovered are those defined by a stage task (carrying news, conjuring, clowning,
the Vice's direct address), not by a moral character (boasting, flattering, discontent).</p>

<h2>7. Evidence</h2>
<p>The figure in part 4 shows each type's cohesion score. The character tables in part 5 show
which cluster each holder is in; follow the links to read the full speech.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> types defined by a stage task survive name masking and play-centering.</li>
<li><b>Not supported:</b> that every named type is a voice. Braggart, malcontent and parasite
holders do not speak alike.</li>
<li><b>Small numbers.</b> The catalogue uses some words rarely (Vice {len(holders['Vice'])},
malcontent {len(holders['malcontent'])}); a type can fail because too few characters carry
the word.</li>
<li><b>Matching.</b> {6466 - n_lines:,} clustered characters have no matched Wiggins line
(mostly First Folio texts, which the join does not cover, and names spelled differently in
the catalogue). Their absence lowers the counts but does not favour any type.</li>
<li><b>Subject words.</b> Messengers report battles and conjurers name spirits; part of their
cohesion may be subject rather than manner.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Labels fixed by a rule before looking", "Yes: period words from an outside catalogue"),
    ("Result above chance", "Yes for " + ", ".join(rec.type) + "; tested against 1,000 random sets"),
    ("Failures reported", "Yes: braggart, malcontent, parasite, gull"),
    ("Not explained by length or play", "Length and play are removed before clustering"),
    ("Not explained by subject words", "Not checked"),
    ("Engages named criticism", "Yes: Bradbrook, Doran (Wilson)"),
    ("Quotations checked against the text analysed", "Yes"),
], ("strong", "The split between task types (recovered) and moral types (not recovered) is clear and uses an outside label source. The Vice result is a finding in its own right."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq02_stage_types.py</code> (with <code>common.py</code>).</li>
<li>Labels: Martin Wiggins with Catherine Richardson, <i>British Drama 1533–1642: A
Catalogue</i> (Oxford UP, 2012–), Roles field, as joined in
<code>data/cluster_xy_table__archetype.csv</code>.</li>
<li>Criticism: Bradbrook (1935), p. 61; Doran (1954), p. 220.</li>
</ul>"""
    C.page(SLUG, "Which stage types can be recovered from speech alone?", "RQ2", body, "RQ2")


if __name__ == "__main__":
    main()
