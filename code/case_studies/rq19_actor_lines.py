"""Case study — RQ19: Can actor-specific lines be detected?

Builds docs/case-studies/rq19-actor-lines.html and
docs/case-studies/rq19_actor_parts.csv. Read-only with respect to data/.

Cases fixed in advance from one published source, Bart van Es, Shakespeare in
Company (2013):
  Kemp               Lance, Bottom, Lancelot Gobbo, Peter, Dogberry (pp. 83, 89, 167)
  Armin              Touchstone, Thersites, Feste, Lavache, Lear's Fool (pp. 167, 178)
  Burbage, recorded  Richard III, Hamlet, Othello, Lear, Ferdinand in The Duchess
                     of Malfi, Volpone (p. 234: parts for which he was celebrated,
                     with the documents in note 10, and the lead in Volpone)
  Burbage, extended  the recorded parts and eight that van Es assigns to him
                     without a document: Richard II (p. 115) and Henry V, Brutus,
                     Duke Vincentio, Macbeth, Timon, Antony, Coriolanus (pp. 237-38)
  Hieronimo          played by Burbage according to the elegy (p. 115) but written
                     years earlier for another company; kept out of the sets
Tests fixed in advance (play-adjusted space):
  cohesion   mean cosine similarity between the members of a set (every member
             is in a different play)
  control 1  size and date: each member replaced by a random clustered part
             from another play, dated within 5 years, in the same size band
             (150-499, 500-1,499, 1,500-3,999, 4,000 or more words), outside
             all sets; 10,000 control sets
  control 2  the same kind of part written for other companies
             clowns: clown, fool and jester parts of other companies, 1585-1614
                     (the rule of RQ15); random sets of the same size
             leads:  the largest part of each play of 1590-1616 whose company
                     is known and is not the Chamberlain's / King's Men; random
                     sets of the same size
             10,000 control sets; p is the share at least as cohesive as the
             actor's set
Not a test (three parts only): how near Hieronimo, Ferdinand and Volpone stand
to the Shakespeare parts in the extended Burbage set, against the same pool of
other companies' leads.
Checks added after the results above (not fixed in advance):
  a. the ten Shakespeare clown parts: the cohesion of Armin's five against all
     252 ways to choose five of the ten (exact)
  b. the Burbage sets against the largest parts of other companies' tragedies
     and histories only
  c. Armin parts by other hands, named by van Es (pp. 172, 176): Passarello in
     the additions to The Malcontent, the clown Robin in Wilkins's Miseries of
     Enforced Marriage, and Tutch and John of the Hospital in Armin's own Two
     Maids of More-Clacke. The test was fixed before these four parts were
     looked at: their mean similarity to the five Shakespeare Armin parts,
     against random sets of four from the pool of other companies' clowns
     (10,000 draws); and the same for similarity to the Armin parts minus
     similarity to the Kemp parts.

Usage:  python code/case_studies/rq19_actor_lines.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from common import tag, who, table
from rq15_kemp_to_armin import KEMP, ARMIN, PAT, own_head

SLUG = "rq19-actor-lines"
BURBAGE_REC = ["A11954.23::RICHARD", "A11954.32::HAMLET", "A11954.34::OTHELLO", "A11978::LEAR",
               "A14872::FERDINAND", "A04632.6::VOLPONE"]
BURBAGE_EXT = BURBAGE_REC + ["A11994::RICHARD", "A11975::HENRY", "A11954.30::BRUTUS", "A11954.4::DUKE",
                             "A11954.31::MACBETH", "A11954.29::TIMON", "A11954.35::ANTONY",
                             "A11954.26::CORIOLANUS"]
HIERONIMO = "A04942::HIERONIMO"
ARMIN_OTHER = ["A07074::PASSARELLO", "A15352::CLOWN", "A21411::TOUCH", "A21411::JOHN"]
SETS = [("Kemp", KEMP, "clowns"), ("Armin", ARMIN, "clowns"),
        ("Burbage, recorded", BURBAGE_REC, "leads"), ("Burbage, extended", BURBAGE_EXT, "leads")]
BANDS = [149, 499, 1499, 3999, 10 ** 7]
N_DRAWS = 10000


def cohesion(M):
    S = M @ M.T
    iu = np.triu_indices(len(M), 1)
    return float(S[iu].mean())


def main():
    t, sp, names = C.load()
    t = C.add_roles(t)
    X = sp["adj"]
    rng = np.random.default_rng(42)
    pos = {c: i for i, c in enumerate(t.character_id)}
    t["band"] = pd.cut(t.n_words, BANDS, labels=False)
    t["fam"] = t.company.map(C.company_family)
    in_sets = set(KEMP + ARMIN + BURBAGE_EXT + [HIERONIMO] + ARMIN_OTHER)
    missing = [c for c in in_sets if c not in pos]
    assert not missing, missing
    E = t[t.clustered & t.yg.notna() & ~t.character_id.isin(in_sets)]

    # pools for control 2
    head = t.role_line.map(own_head)
    is_clown = head.str.contains(PAT) | t.display_name.fillna("").str.contains(PAT)
    ckm = t.company.fillna("").str.contains("Chamberlain|King's Men")
    clown_pool = t[t.clustered & is_clown & ~ckm & t.yg.between(1585, 1614)
                   & ~t.character_id.isin(in_sets)]
    lead = t[t.clustered].sort_values("n_words", ascending=False).drop_duplicates("TCP")
    lead_pool = lead[lead.yg.between(1590, 1616) & lead.fam.notna()
                     & (lead.fam != "Chamberlain's / King's Men") & ~lead.character_id.isin(in_sets)]
    pools = {"clowns": clown_pool, "leads": lead_pool}

    def draw_distinct_plays(pool_idx, pool_tcp, k):
        while True:
            pick = rng.choice(len(pool_idx), k, replace=False)
            if len(set(pool_tcp[pick])) == k:
                return pool_idx[pick]

    rows, detail, nulls = [], [], {}
    for label, ids, kind in SETS:
        m = t.set_index("character_id").loc[ids].reset_index()
        assert m.TCP.nunique() == len(m), "two members in one play"
        idx = np.array([pos[c] for c in ids])
        coh = cohesion(X[idx])
        # control 1
        cands = []
        for r in m.itertuples():
            c = E[(E.TCP != r.TCP) & (E.yg.sub(r.yg).abs() <= 5) & (E.band == r.band)]
            cands.append((c.index.values, c.TCP.values))
        n_c1 = [len(c[0]) for c in cands]
        null1 = np.empty(N_DRAWS)
        for b in range(N_DRAWS):
            while True:
                pick = [rng.integers(len(ci)) for ci, _ in cands]
                tcps = [cands[j][1][pick[j]] for j in range(len(cands))]
                if len(set(tcps)) == len(tcps):
                    break
            null1[b] = cohesion(X[[cands[j][0][pick[j]] for j in range(len(cands))]])
        # control 2
        pool = pools[kind]
        pidx, ptcp = pool.index.values, pool.TCP.values
        null2 = np.array([cohesion(X[draw_distinct_plays(pidx, ptcp, len(ids))]) for _ in range(N_DRAWS)])
        nulls[label] = null2
        rows.append(dict(set=label, n=len(ids), cohesion=coh,
                         c1_mean=float(null1.mean()), c1_p=C.perm_p(coh, null1),
                         c2_mean=float(null2.mean()), c2_p=C.perm_p(coh, null2),
                         c2_hi=float(np.percentile(null2, 95)), kind=kind, pool=len(pool),
                         pool_plays=int(pool.TCP.nunique()), min_c1=min(n_c1)))
        S = X[idx] @ X[idx].T
        for j, r in enumerate(m.itertuples()):
            detail.append(dict(set=label, character_id=r.character_id, title=r.title, year=r.yg,
                               words=int(r.n_words), cluster=int(r.cluster),
                               mean_sim_to_rest=float((S[j].sum() - S[j, j]) / (len(ids) - 1))))
    R = pd.DataFrame(rows)
    Dt = pd.DataFrame(detail)

    # probe: the three non-Shakespeare parts against the Shakespeare parts of the extended set
    sh12 = [c for c in BURBAGE_EXT if c not in ("A14872::FERDINAND", "A04632.6::VOLPONE")]
    A = X[[pos[c] for c in sh12]]
    pool_sim = (X[lead_pool.index.values] @ A.T).mean(1)
    probe = []
    for c in ["A14872::FERDINAND", "A04632.6::VOLPONE", HIERONIMO]:
        v = float((X[pos[c]] @ A.T).mean())
        probe.append(dict(character_id=c, sim=v, pct=float((pool_sim < v).mean())))
    PB = pd.DataFrame(probe)

    # check a: Armin's five among all 252 fives of the ten Shakespeare clown parts
    import itertools
    ten = KEMP + ARMIN
    M10 = X[[pos[c] for c in ten]]
    all5 = np.array([cohesion(M10[list(c)]) for c in itertools.combinations(range(10), 5)])
    coh_armin, coh_kemp = cohesion(M10[5:]), cohesion(M10[:5])
    rank_armin = int((all5 >= coh_armin - 1e-12).sum())
    rank_kemp = int((all5 >= coh_kemp - 1e-12).sum())
    cross_ka = float((M10[:5] @ M10[5:].T).mean())
    S10 = M10 @ M10.T

    # check b: Burbage sets against other companies' leads in tragedies and histories
    lead_th = lead_pool[lead_pool.genre.map(C.genre_class).isin(["Tragedy", "History"])]
    tidx, ttcp = lead_th.index.values, lead_th.TCP.values
    rows_b = []
    for label, ids, kind in SETS[2:]:
        coh = cohesion(X[[pos[c] for c in ids]])
        nb = np.array([cohesion(X[draw_distinct_plays(tidx, ttcp, len(ids))]) for _ in range(N_DRAWS)])
        rows_b.append(dict(set=label, cohesion=coh, mean=float(nb.mean()), p=C.perm_p(coh, nb), pool=len(lead_th)))
    RB = pd.DataFrame(rows_b)
    th_sim = (X[tidx] @ A.T).mean(1)
    PB["pct_th"] = [float((th_sim < v).mean()) for v in PB.sim]

    # check c: Armin parts by other hands
    AR, KE = X[[pos[c] for c in ARMIN]], X[[pos[c] for c in KEMP]]
    cp = clown_pool
    cpx = X[cp.index.values]
    pool_a, pool_k = (cpx @ AR.T).mean(1), (cpx @ KE.T).mean(1)
    O4 = X[[pos[c] for c in ARMIN_OTHER]]
    o_a, o_k = (O4 @ AR.T).mean(1), (O4 @ KE.T).mean(1)
    stat_a, stat_d = float(o_a.mean()), float((o_a - o_k).mean())
    na, nd = np.empty(N_DRAWS), np.empty(N_DRAWS)
    for b in range(N_DRAWS):
        pick = rng.choice(len(cp), len(ARMIN_OTHER), replace=False)
        na[b], nd[b] = pool_a[pick].mean(), (pool_a[pick] - pool_k[pick]).mean()
    p_a, p_d = C.perm_p(stat_a, na), C.perm_p(stat_d, nd)
    OT = pd.DataFrame({"character_id": ARMIN_OTHER, "to_armin": o_a, "to_kemp": o_k,
                       "pct": [float((pool_a < v).mean()) for v in o_a]})

    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    Dt.round(4).to_csv(C.OUT_DIR / "rq19_actor_parts.csv", index=False)
    pd.set_option("display.width", 250)
    print(R.round(4).to_string())
    print(Dt.round(3).to_string())
    print(PB.round(3).to_string(), "pool mean", round(float(pool_sim.mean()), 4))
    print("clown pool", len(clown_pool), "lead pool", len(lead_pool))
    print(lead_pool.fam.value_counts().to_string())
    print(f"ten clown parts: Armin {coh_armin:.3f} rank {rank_armin}/252; Kemp {coh_kemp:.3f} rank {rank_kemp}/252; cross {cross_ka:.3f}")
    print(RB.round(4).to_string())
    print(OT.round(3).to_string())
    print(f"other hands -> Armin five: {stat_a:.3f} vs pool {na.mean():.3f} p {p_a:.4f}; minus Kemp: {stat_d:.3f} vs {nd.mean():.3f} p {p_d:.4f}")

    # ------------------------------------------------------------------ page
    def pf(v):
        return f"{v:.3f}" if v >= 0.001 else "&lt; 0.001"

    Rk = R.set_index("set")
    ke, ar, br, be = (Rk.loc[k] for k in ("Kemp", "Armin", "Burbage, recorded", "Burbage, extended"))
    fig_clown = C.hist_svg(nulls["Armin"], marks=[(ke.cohesion, f"Kemp's five {ke.cohesion:.2f}"),
                                                  (ar.cohesion, f"Armin's five {ar.cohesion:.2f}")],
                           lo=float(min(nulls["Armin"].min(), ke.cohesion) - 0.01),
                           hi=float(max(nulls["Armin"].max(), ar.cohesion) + 0.01),
                           left_label="less alike", right_label="more alike")
    lab10 = [C.short(t, c) if c != "A11978::FOOL" else "Lear's Fool" for c in ten]
    simtab = C.sim_table(lab10, S10, cap=0.45, breaks={5})
    rb = RB.set_index("set")
    res_rows = []
    for r in R.itertuples():
        res_rows.append((r.set, r.n, f"{r.cohesion:.3f}", f"{r.c1_mean:.3f}", pf(r.c1_p),
                         f"{r.c2_mean:.3f}", pf(r.c2_p)))
    PBi = PB.set_index("character_id")
    OTi = OT.set_index("character_id")
    ot_rows = [(who(t, c), C.clus(t, names, c), f"{OTi.loc[c, 'to_armin']:.2f}", f"{OTi.loc[c, 'to_kemp']:.2f}",
                f"{OTi.loc[c, 'pct']:.0%}") for c in ARMIN_OTHER]
    pb_rows = [(who(t, c), C.clus(t, names, c), f"{PBi.loc[c, 'sim']:.2f}", f"{PBi.loc[c, 'pct']:.0%}",
                f"{PBi.loc[c, 'pct_th']:.0%}") for c in PB.character_id]
    members = []
    for label, ids, kind in SETS[:3]:
        members.append((label, "; ".join(who(t, c) for c in ids)))
    members.append(("Burbage, extended (added to the recorded parts)",
                    "; ".join(who(t, c) for c in BURBAGE_EXT[len(BURBAGE_REC):])))
    arm_in = float(Dt[Dt.set == "Armin"].mean_sim_to_rest.min()), float(Dt[Dt.set == "Armin"].mean_sim_to_rest.max())

    assert (f"{ar.c2_p:.2f}", rank_armin, f"{ke.c2_p:.2f}", f"{p_a:.2f}", f"{rb.loc['Burbage, recorded', 'p']:.2f}",
            f"{rb.loc['Burbage, extended', 'p']:.2f}") == ("0.03", 4, "0.97", "0.69", "0.22", "0.14")
    NOTE = ("The sets that the actors' parts are compared with (clown parts and leading parts written for other "
            "companies) changed a little, because company and genre come from the catalogue records. Each p in the "
            "finding prints the same as before or differs by 0.01 (0.69 for 0.70; 0.22 for 0.21). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> No actor's line can be shown with the casting evidence
available. The five parts Shakespeare wrote for Armin are a close group: closer than sets of
five clown parts written for other companies (p = {ar.c2_p:.2f}), and the {rank_armin}th closest
of the 252 ways to choose five of Shakespeare's ten clown parts. The five Kemp parts are not a
group at all (p = {ke.c2_p:.2f}). But four Armin parts written by other hands, among them the
clown in Armin's own play, are no nearer to Shakespeare's Armin parts than other companies'
clowns are (p = {p_a:.2f}). Burbage's parts are more alike than leading parts in general, but
not more alike than the leading parts of other companies' tragedies and histories
(p = {rb.loc['Burbage, recorded', 'p']:.2f} for six recorded parts, {rb.loc['Burbage, extended', 'p']:.2f} for
fourteen). What the Armin group shares may be the actor or may be Shakespeare's writing of the
fool between 1599 and 1605; these data cannot separate the two.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ19 (status OPEN):</b> "Are roles written for the same body (Kemp parts, Armin parts,
Burbage parts) more similar to each other than matched controls — across plays and even
companies? Requires casting-scholarship joins."</p>
<p><b>Claim tested:</b> a part written for a known actor carries that actor's line, so the
actor's parts speak more like each other than like comparable parts written for others.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages</b> for the two clown regions show where the Kemp and Armin parts fall
(see <a href="rq15-kemp-to-armin.html">RQ15</a>).</li>
<li><b>Character pages</b> for the parts in part 3 give the full speech of each, so that two
parts can be read side by side.</li>
<li>The site holds no casting information. This study adds the casting, from one published
source, and the comparison with parts written for other companies.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All sets come from Bart van Es, <i>Shakespeare in Company</i> (2013), and were fixed before
any similarity was computed.</p>
{table(["Set", "Parts"], members)}
<p class="muted">Kemp: pp. 83, 89, 167. Armin: pp. 167, 178. Burbage, recorded: p. 234 (the
parts "for which he was celebrated", with the documents in note 10, and the lead in
<i>Volpone</i>). Burbage, extended: Richard II (p. 115) and the dominant roles of 1599 to 1608
that van Es assigns to him without a document (pp. 237&ndash;38). Hieronimo, which the elegy on
Burbage names (p. 115), was written years earlier for another company and is kept out of the
sets.</p>
<p>Control pools: {len(clown_pool)} clown, fool and jester parts of other companies, 1585 to
1614 (the rule of RQ15); the largest part in each of {len(lead_pool)} plays of other companies,
1590 to 1616.</p>

<h2>4. Results {tag('new')}</h2>
<p>Cohesion is the mean cosine similarity between the members of a set. Control 1 replaces each
part by a random part of similar size and date. Control 2 draws random sets of the same size
from the same kind of part written for other companies. p is the share of 10,000 control sets
at least as cohesive as the actor's set.</p>
{table(["Set", "Parts", "Cohesion", "Control 1: size and date, mean", "p", "Control 2: same kind of part, mean", "p"],
       res_rows, num=(1, 2, 3, 4, 5, 6))}
<h3>The clowns</h3>
<p>Cohesion of 10,000 random sets of five clown parts of other companies, with the two actors'
sets marked.</p>
<div class="fig">{fig_clown}</div>
<p>Similarity between Shakespeare's ten clown parts (Kemp's five first, then Armin's five):</p>
{simtab}
<p class="muted">Check added after the first results, not fixed in advance: Armin's five are the
{rank_armin}th most cohesive of the 252 ways to choose five of these ten parts (exact p =
{rank_armin / 252:.3f}); Kemp's five are the {rank_kemp}th. The mean similarity between a Kemp
part and an Armin part is {cross_ka:.2f}. Lance, a Kemp part of 1593, is as close to the Armin
parts as they are to each other.</p>
<h3>Armin parts by other hands</h3>
<p>Van Es names four Armin parts not written by Shakespeare (pp. 172, 176). This test was fixed
after the results above and before these parts were looked at. If Armin's line belonged to the
actor, they should stand nearer to Shakespeare's five Armin parts than other companies' clowns
do.</p>
{table(["Part", "Cluster", "Mean similarity to the five Armin parts", "To the five Kemp parts", "Percentile among other companies' clowns"],
       ot_rows, num=(2, 3, 4))}
<p class="muted">Tutch appears in the corpus as Touch. The clown of <i>The Miseries of Enforced
Marriage</i> is the part van Es calls Robin.</p>
<p>Their mean similarity to the Armin five is {stat_a:.3f}; random sets of four other-company
clowns average {na.mean():.3f} (p = {p_a:.2f}). Similarity to the Armin parts minus similarity
to the Kemp parts: {stat_d:.3f} against {nd.mean():.3f} (p = {p_d:.2f}). Passarello alone is as
close to the Armin parts as they are to each other ({arm_in[0]:.2f} to {arm_in[1]:.2f}).</p>
<h3>Burbage</h3>
{table(["Set", "Cohesion", "Other companies' leads in tragedies and histories, mean", "p"],
       [(r.set, f"{r.cohesion:.3f}", f"{r['mean']:.3f}", pf(r.p)) for _, r in RB.iterrows()], num=(1, 2, 3))}
<p class="muted">Added after the first results, not fixed in advance. The pool is the largest
part in each of {int(RB.pool.iloc[0])} tragedies and histories of other companies, 1590 to
1616. Against leads of all genres (control 2 above) the Burbage sets are more cohesive; against
tragic and historical leads they are not.</p>
<p>Three parts not by Shakespeare, against the twelve Shakespeare parts of the extended set
{tag('lead')}:</p>
{table(["Part", "Cluster", "Mean similarity to the twelve Shakespeare parts", "Percentile among other companies' leads", "Among leads of tragedies and histories"],
       pb_rows, num=(2, 3, 4))}

<h2>5. Characters</h2>
<p>Feste, Touchstone, Thersites, Lavache and Lear's Fool each have a mean similarity of
{arm_in[0]:.2f} to {arm_in[1]:.2f} to the other four. For comparison, two characters taken at
random from different plays have a similarity near zero. Every part with its similarity to
the rest of its set: <a href="rq19_actor_parts.csv">rq19_actor_parts.csv</a>.</p>

<h2>6. Criticism</h2>
<blockquote>Though striking in degree, there is nothing unique in the adaptation that
Shakespeare made to Armin. Other writers for the company made similar adjustments.<cite>Bart
van Es, <i>Shakespeare in Company</i> (2013), p. 176</cite></blockquote>
<p><b>Prediction.</b> Armin parts by other writers should resemble Shakespeare's Armin parts.
Observed: Passarello, the part van Es names first, does (percentile
{OTi.loc['A07074::PASSARELLO', 'pct']:.0%}). The clown of <i>The Miseries of Enforced Marriage</i>
and the two parts in Armin's own play do not.</p>
<blockquote>Later company history shows us these roles were considered as a unit, to be taken by
the ensemble&rsquo;s leading man.<cite>Bart van Es, <i>Shakespeare in Company</i> (2013),
p. 238</cite></blockquote>
<p><b>Prediction.</b> Burbage's roles should be more alike than leading parts written for other
companies. Observed: they are more alike than leading parts in general, and no more alike than
the leading parts of tragedies and histories. The likeness belongs to the kind of play.</p>

<h2>7. Evidence</h2>
<p>Part 4: four tables, one figure and the table of similarities.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported in part:</b> Shakespeare's five Armin parts form a close group, by two
tests.</li>
<li><b>Not supported:</b> a Kemp line; a Burbage line beyond the likeness of tragic leads; an
Armin line that holds across authors.</li>
<li><b>Author and actor cannot be separated.</b> Nearly all parts with known casting were
written by Shakespeare for his own company within a few years of each other. The four Armin
parts by other hands are the only cases that separate the two, and they are too few to settle
it (one of the four agrees with an actor's line, three do not).</li>
<li><b>Kemp's set is mixed.</b> Peter has 264 words, and Dogberry falls in the legal cluster.
A set of five with one very short part gives an unstable figure.</li>
<li><b>Casting evidence.</b> Only the recorded Burbage parts rest on documents. The extended
set and several clown attributions are inferences by scholars from the size and kind of the
part, which makes the test partly circular for those parts.</li>
<li><b>The text.</b> <i>The Malcontent</i> is in the corpus in its enlarged King's Men version,
and its metadata give the children's company that first performed it.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Cases fixed before looking", "Yes, from one source with page numbers"),
    ("Tests fixed in advance", "The two controls yes; three checks were added afterwards and are marked"),
    ("Result above chance", "Only for Armin's five Shakespeare parts"),
    ("Actor separated from author and period", "No"),
    ("Engages named criticism", "Yes: van Es, quoted with page"),
    ("Number of cases", "5, 5, 6 and 14 parts; 4 parts by other hands"),
], ("weak", "The casting record is too thin and too tied to one author to test an actor's line. The close group of Armin parts and the likeness of Passarello to them are leads. A list of Armin parts by other writers, fixed from a casting study before testing, would make this testable."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq19_actor_lines.py</code> (with <code>common.py</code> and the
clown rule of <code>rq15_kemp_to_armin.py</code>).</li>
<li>Casting and criticism: Bart van Es, <i>Shakespeare in Company</i> (Oxford: Oxford University
Press, 2013), pp. 83, 89, 115, 167, 172, 176, 178, 234, 237&ndash;38.</li>
</ul>"""
    C.page(SLUG, "Can an actor's line be detected in the parts written for him?", "RQ19", body, "RQ19")


if __name__ == "__main__":
    main()
