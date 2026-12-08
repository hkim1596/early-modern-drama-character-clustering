"""Case study — RQ20: Do rival repertories imitate each other's hits?

Builds docs/case-studies/rq20-rival-repertories.html and
docs/case-studies/rq20_company_edges.csv. Read-only with respect to data/.

Graph: for each dated clustered character, its 10 nearest earlier characters
from other plays in the play-adjusted space (common.ancestor_graph, as in
RQ7-RQ11). An edge runs from the later character to an earlier one.
Company: the company of first performance, grouped into families by
common.company_family() (a company and its continuation under a new patron
are one family). Only edges with a known family at both ends are used.

Tests fixed in advance. In each, the expected value is what a later character
would give if its earlier characters were drawn at random from all its
eligible earlier characters with a known company; 95% intervals come from
2,000 resamples of the later plays.
  1. volume     share of edges that cross company families, observed / expected
  2. direction  for a pair of families X and Y: edges from X characters to
                earlier Y characters, observed / expected, in both directions
                a. Chamberlain's / King's Men and Admiral's / Prince Henry's /
                   Palsgrave's Men
                b. adult companies and boy companies, later characters of
                   1600 to 1613
  3. hits       a hit is a play with three or more editions in the metadata.
                Share of edge targets that come from hits, observed minus
                expected, for cross-family and same-family edges; Wilcoxon
                signed-rank test over later plays
  4. lag        years between the two ends of an edge, observed minus
                expected, for cross-family and same-family edges
Check added after the first results (not fixed in advance):
  a. direction 2b again with the earlier boy-company characters limited to
     1599 and later, the years of the revived boy companies
Named case fixed in advance: 1 Sir John Oldcastle (Admiral's Men, 1599), which
van Es (p. 135) gives as a response to the Henry IV plays. For each of its
characters: how many of the 10 nearest earlier characters come from 1 and 2
Henry IV, against the number expected at random.

Correction of 8 December 2026 (PROVENANCE_LOG Entry 020). The first version of
the page said that the play's Falstaff figure, the priest Sir John, "is not
close to Falstaff". The numbers did not carry that: the two Falstaffs are 24th
and 48th of his 1,785 earlier characters. RQ25 then looked from Falstaff's
side. This script now adds that view (not fixed in advance): the place of Sir
John among the later characters of other plays, by similarity to each
Falstaff. The wording was corrected; no number published before was changed.

Usage:  python code/case_studies/rq20_rival_repertories.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

import common as C
from common import tag, who, table

SLUG = "rq20-rival-repertories"
CK = "Chamberlain's / King's Men"
AP = "Admiral's / Prince Henry's / Palsgrave's Men"
N_BOOT = 2000
HIT = 3
OLDCASTLE, HENRY4 = "A08469", ["A11966", "A11974"]


def main():
    t, sp, names = C.load()
    T, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    rng = np.random.default_rng(42)
    n = len(T)
    fam = np.array([C.company_family(c) for c in T.company], dtype=object)
    known = np.array([f is not None for f in fam])
    boy = np.array([C.is_boy_company(f) for f in fam])
    y = T.yg.values
    tcp = T.TCP.values
    hit = (T.editions.fillna(0).values >= HIT)
    has_ed = T.editions.notna().values
    play_ids = pd.factorize(tcp)[0]
    n_plays = play_ids.max() + 1

    # per later character: chosen targets and eligible candidates with a known family
    rec = []
    for i in range(n):
        if not known[i]:
            continue
        elig = np.where(valid[i] & known)[0]
        ch = top[i][ok[i]]
        ch = ch[known[ch]]
        if not len(elig) or not len(ch):
            continue
        cross_e, cross_c = fam[elig] != fam[i], fam[ch] != fam[i]
        d = dict(i=i, play=play_ids[i], k=len(ch), obs_cross=int(cross_c.sum()),
                 exp_cross=float(len(ch) * cross_e.mean()))
        for cls, me, mc in (("cross", cross_e, cross_c), ("same", ~cross_e, ~cross_c)):
            if me.any() and mc.any():
                he, hc = has_ed[elig] & me, has_ed[ch] & mc
                if he.any() and hc.any():
                    d[f"hit_{cls}"] = float(hit[ch[hc]].mean() - hit[elig[he]].mean())
                    d[f"hit_obs_{cls}"] = float(hit[ch[hc]].mean())
                    d[f"hit_exp_{cls}"] = float(hit[elig[he]].mean())
                d[f"lag_{cls}"] = float((y[i] - y[ch[mc]]).mean() - (y[i] - y[elig[me]]).mean())
                d[f"lag_obs_{cls}"] = float((y[i] - y[ch[mc]]).mean())
                d[f"lag_exp_{cls}"] = float((y[i] - y[elig[me]]).mean())
        rec.append(d)
    E = pd.DataFrame(rec)

    def boot_ratio(num, den, plays):
        g = pd.DataFrame({"p": plays, "a": num, "b": den}).groupby("p").sum()
        a, b = g.a.values, g.b.values
        idx = rng.integers(0, len(g), (N_BOOT, len(g)))
        r = a[idx].sum(1) / b[idx].sum(1)
        return float(a.sum() / b.sum()), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5)), len(g)

    # 1. volume
    vol = boot_ratio(E.obs_cross.values, E.exp_cross.values, E.play.values)
    obs_share = float(E.obs_cross.sum() / E.k.sum())
    exp_share = float(E.exp_cross.sum() / E.k.sum())

    # 2. direction
    def direction(later_mask, earlier_mask, label):
        num, den, pl = [], [], []
        for i in np.where(later_mask & known)[0]:
            elig = np.where(valid[i] & known)[0]
            ch = top[i][ok[i]]
            ch = ch[known[ch]]
            if not len(elig) or not len(ch):
                continue
            num.append(int(earlier_mask[ch].sum()))
            den.append(float(len(ch) * earlier_mask[elig].mean()))
            pl.append(play_ids[i])
        r = boot_ratio(np.array(num), np.array(den), np.array(pl))
        return dict(label=label, obs=int(np.sum(num)), exp=float(np.sum(den)), ratio=r[0], lo=r[1], hi=r[2],
                    plays=r[3], chars=len(num))

    is_ck, is_ap = fam == CK, fam == AP
    w = (y >= 1600) & (y <= 1613)
    adult = known & ~boy
    DIR = pd.DataFrame([
        direction(is_ap, is_ck, "Admiral's family characters to earlier Chamberlain's / King's characters"),
        direction(is_ck, is_ap, "Chamberlain's / King's characters to earlier Admiral's family characters"),
        direction(is_ck, is_ck, "Chamberlain's / King's characters to earlier characters of their own family"),
        direction(is_ap, is_ap, "Admiral's family characters to earlier characters of their own family"),
        direction(adult & w, boy, "Adult-company characters, 1600 to 1613, to earlier boy-company characters"),
        direction(boy & w, adult, "Boy-company characters, 1600 to 1613, to earlier adult-company characters"),
        direction(boy & w, boy, "Boy-company characters, 1600 to 1613, to earlier boy-company characters"),
        direction(adult & w, adult, "Adult-company characters, 1600 to 1613, to earlier adult-company characters"),
        direction(adult & w, boy & (y >= 1599), "Adult-company characters, 1600 to 1613, to boy-company characters of 1599 on"),
    ])
    DIR["short"] = ["Admiral's family, to earlier Chamberlain's / King's",
                    "Chamberlain's / King's, to earlier Admiral's family",
                    "Chamberlain's / King's, to their own earlier plays",
                    "Admiral's family, to their own earlier plays",
                    "Adult companies, to earlier boy companies",
                    "Boy companies, to earlier adult companies",
                    "Boy companies, to earlier boy companies",
                    "Adult companies, to earlier adult companies",
                    "Adult companies, to boy companies of 1599 on"]

    # 3 and 4. hits and lag, by later play
    def by_play(col):
        g = E[["play", col]].dropna().groupby("play")[col].mean()
        if len(g) < 5:
            return dict(n=len(g), mean=float("nan"), p=float("nan"))
        return dict(n=len(g), mean=float(g.mean()), p=float(wilcoxon(g.values).pvalue))

    HL = {c: by_play(c) for c in ("hit_cross", "hit_same", "lag_cross", "lag_same")}
    means = {c: float(E[c].mean()) for c in ("hit_obs_cross", "hit_exp_cross", "hit_obs_same", "hit_exp_same",
                                             "lag_obs_cross", "lag_exp_cross", "lag_obs_same", "lag_exp_same")}

    # named case: Oldcastle and the Henry IV plays
    h4 = np.isin(tcp, HENRY4)
    oc = np.where(tcp == OLDCASTLE)[0]
    oc_rows = []
    for i in oc:
        ch = top[i][ok[i]]
        elig = np.where(valid[i])[0]
        oc_rows.append(dict(character_id=T.character_id[i], n_h4=int(h4[ch].sum()),
                            exp=float(len(ch) * h4[elig].mean()),
                            nearest=T.character_id[ch[0]], nearest_sim=float(S[i, ch[0]]),
                            best_h4=T.character_id[np.where(h4)[0][np.argmax(S[i, h4])]],
                            best_h4_sim=float(S[i, h4].max()),
                            best_h4_rank=int((S[i, elig] > S[i, h4].max()).sum() + 1), n_elig=len(elig)))
    OC = pd.DataFrame(oc_rows)
    # the Falstaff figure: where the two Falstaffs stand among Sir John of Wrotham's earlier characters
    i_sj = int(np.where(T.character_id.values == "A08469::SIR JOHN")[0][0])
    el = np.where(valid[i_sj])[0]
    order_sj = el[np.argsort(-S[i_sj, el])]
    fal = {}
    for cid in ("A11966::FALSTAFF", "A11974::FALSTAFF"):
        j = int(np.where(T.character_id.values == cid)[0][0])
        fal[cid] = (int(np.where(order_sj == j)[0][0]) + 1, float(S[i_sj, j]))
    sj_top = [T.character_id[j] for j in order_sj[:3]]
    # the view from Falstaff's side (added 8 December 2026, after RQ25; not fixed in advance): where
    # Sir John stands among the later characters of other plays, by similarity to each Falstaff
    sj_from = {}
    for cid in ("A11966::FALSTAFF", "A11974::FALSTAFF"):
        j = int(np.where(T.character_id.values == cid)[0][0])
        later = np.where(valid[:, j])[0]
        assert i_sj in later
        sj_from[cid] = (int((S[later, j] > S[i_sj, j]).sum() + 1), len(later))
    print("Sir John among the later characters of each Falstaff:", sj_from)
    # is the Henry IV count unusual for a play of 1599? the same count for every other play of 1598-1601
    comp = []
    for q in np.unique(tcp[(y >= 1598) & (y <= 1601)]):
        if q == OLDCASTLE or q in HENRY4:
            continue
        idx = np.where(tcp == q)[0]
        tot = sum(int(h4[top[i][ok[i]]].sum()) for i in idx)
        comp.append(dict(TCP=q, title=T.title[idx[0]], per_char=tot / len(idx), n=len(idx), tot=tot,
                         fam=fam[idx[0]]))
    CP = pd.DataFrame(comp).sort_values("per_char", ascending=False).reset_index(drop=True)
    oc_per = float(OC.n_h4.sum() / len(OC))
    oc_rank = int((CP.per_char >= oc_per).sum() + 1)

    # examples: the closest edges from the Admiral's family to the Chamberlain's / King's family
    ex = []
    for i in np.where(is_ap)[0]:
        for j in top[i][ok[i]]:
            if fam[j] == CK:
                ex.append((float(S[i, j]), T.character_id[i], T.character_id[j]))
    for i in np.where(is_ck)[0]:
        for j in top[i][ok[i]]:
            if fam[j] == AP:
                ex.append((float(S[i, j]), T.character_id[i], T.character_id[j]))
    EX = pd.DataFrame(ex, columns=["sim", "later", "earlier"]).sort_values("sim", ascending=False)

    DIR.round(4).to_csv(C.OUT_DIR / "rq20_company_edges.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 90)
    print(f"later characters used {len(E)}; plays {E.play.nunique()}; edges {int(E.k.sum())}")
    print(f"volume: observed cross share {obs_share:.3f} expected {exp_share:.3f} ratio {vol}")
    print(DIR.round(3).to_string())
    print(HL)
    print({k: round(v, 3) for k, v in means.items()})
    print(OC.round(3).to_string())
    print(f"Oldcastle: Henry IV neighbours per character {oc_per:.2f}; rank {oc_rank} of {len(CP) + 1} plays of 1598-1601")
    print(CP.head(8).round(2).to_string())
    print(EX.head(14).to_string())
    print("Sir John of Wrotham:", fal, sj_top, len(el))

    # ------------------------------------------------------------------ page
    def pf(v):
        return f"{v:.3f}" if v >= 0.001 else "&lt; 0.001"

    D = DIR.set_index("short")
    fig_dir = C.interval_svg(list(DIR.short), list(DIR.ratio), list(DIR.lo), list(DIR.hi), fmt="{:.2f}",
                             ref=1.0, ref_label="as many as chance gives", left=318)
    d_apck, d_ckap = D.iloc[0], D.iloc[1]
    d_ab, d_ba, d_ab99 = D.iloc[4], D.iloc[5], D.iloc[8]
    n_char_known, n_char_all = int(known.sum()), n
    dir_rows = [(r.label, r.plays, f"{r.obs:,}", f"{r.exp:,.0f}", f"{r.ratio:.2f}", f"{r.lo:.2f} to {r.hi:.2f}")
                for r in DIR.itertuples()]
    oc_show = OC[(OC.n_h4 > 0) | (OC.character_id == "A08469::SIR JOHN")].sort_values("n_h4", ascending=False)
    oc_tab = [(who(t, r.character_id, year=False), r.n_h4, who(t, r.best_h4), f"{r.best_h4_rank} of {r.n_elig:,}")
              for r in oc_show.itertuples()]
    cp_rows = [(f"<i>{C.esc(str(r.title))}</i>", f"{r.per_char:.2f}", r.n) for r in CP.head(5).itertuples()]
    cp_rows.insert(oc_rank - 1, ("<i>1 Sir John Oldcastle</i>", f"{oc_per:.2f}", len(OC)))
    ex_rows = [(who(t, r.later), who(t, r.earlier), f"{r.sim:.2f}") for r in EX.head(6).itertuples()]
    n_oc_with = int((OC.n_h4 > 0).sum())
    f1, f2 = "A11966::FALSTAFF", "A11974::FALSTAFF"
    ordn = lambda k: f"{k:,}" + ("th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th"))
    assert fal[f2][0] < fal[f1][0] and max(fal[f1][0], fal[f2][0]) / len(el) < 0.03 and min(fal[f1][0], fal[f2][0]) > 10
    assert sj_from[f1][0] <= 10 < sj_from[f2][0]

    # ratios with their intervals on the page as published before 8 December 2026 (its csv)
    BEFORE = {"Admiral's family, to earlier Chamberlain's / King's": (0.9218, 0.807, 1.0227),
              "Chamberlain's / King's, to earlier Admiral's family": (1.0336, 0.962, 1.1106),
              "Chamberlain's / King's, to their own earlier plays": (1.0173, 0.963, 1.0662),
              "Admiral's family, to their own earlier plays": (1.1486, 1.0215, 1.313),
              'Adult companies, to earlier boy companies': (0.8289, 0.7753, 0.8838),
              'Boy companies, to earlier adult companies': (0.9516, 0.9248, 0.9777),
              'Boy companies, to earlier boy companies': (1.1213, 1.0531, 1.1955),
              'Adult companies, to earlier adult companies': (1.0752, 1.0512, 1.0999),
              'Adult companies, to boy companies of 1599 on': (0.857, 0.7819, 0.9381)}
    assert list(D.index) == list(BEFORE)
    assert max(abs(D.ratio[k] - v[0]) for k, v in BEFORE.items()) < 0.01
    assert all((D.lo[k] > 1) == (v[1] > 1) and (D.hi[k] < 1) == (v[2] < 1) for k, v in BEFORE.items()), "an interval crossed 1"
    assert (n_char_known, n_char_all, int(E.k.sum()), len(E), E.play.nunique()) == (4041, 6097, 24518, 3987, 251)
    assert (f"{obs_share:.1%}", f"{exp_share:.1%}", sj_from[f1]) == ("87.0%", "88.5%", (10, 4407))
    # the finding's statements on the two adult companies and on the adult and boy companies
    assert d_apck.lo < 1 < d_apck.hi and d_ckap.lo < 1 < d_ckap.hi and d_ab.hi < 1
    NOTE = (f"A company is known for {n_char_known:,} of the {n_char_all:,} dated clustered characters, where it was "
            f"known for 4,020 of 6,040, and the links counted are {int(E.k.sum()):,} from {len(E):,} characters in "
            f"{E.play.nunique()} plays (24,404, 3,966 and 250 before). {obs_share:.1%} of the links cross company "
            f"families against {exp_share:.1%} expected (87.1% and 88.6%), so the finding prints 88% for the share "
            "that chance gives, where it printed 89%. No ratio in the table of directions moved by "
            "as much as 0.01, and no interval moved across 1. Sir John is still the 10th nearest later character to "
            f"the Falstaff of <i>1 Henry IV</i>, now of {sj_from[f1][1]:,} (4,350). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> In the surviving plays, the characters of one company are
not drawn toward the earlier characters of a rival. {obs_share:.0%} of nearest-earlier links
cross from one company to another, slightly fewer than the {exp_share:.0%} that chance gives.
Between the two long-lived adult companies neither follows the other more than chance. Links
do not favour plays that were printed three or more times, and links to another company are
not more recent than links within a company. One difference appears between kinds of company:
from 1600 to 1613, adult-company characters have fewer boy-company characters among their
nearest earlier characters than chance gives (ratio {d_ab.ratio:.2f}). One named case agrees in
part with the claim of imitation: the characters of <i>1 Sir John Oldcastle</i> have
{oc_per / OC.exp.mean():.1f} times the expected number of <i>Henry IV</i> characters among their
nearest earlier characters, in the minor parts. The play's Falstaff figure, the priest Sir
John, has the two Falstaffs {ordn(fal[f2][0])} and {ordn(fal[f1][0])} among his {len(el):,}
earlier characters: they are near him, and they are not among his ten nearest. Seen from the
other side, he is the {ordn(sj_from[f1][0])} nearest of the {sj_from[f1][1]:,} later characters
of other plays to the Falstaff of <i>1 Henry IV</i>.</div>
<div class="finding"><b>Correction, 8 December 2026.</b> The first version of this finding ended:
"The play's Falstaff figure is not close to Falstaff." That was too strong for the numbers,
which are unchanged. The view from Falstaff's side was added after
<a href="rq25-claims-of-the-criticism.html">RQ25</a>.</div>
{C.records_note(NOTE, now=("slightly fewer than the 88% that chance gives",))}

<h2>1. Question and claim</h2>
<p><b>RQ20 (status OPEN):</b> "Cross-company descendant edges in the genealogy graph: their
volume, direction, and lag. Requires company metadata on the graph (see also RQ11
controls)."</p>
<p><b>Claim tested:</b> when one company had a success, rival companies wrote characters like
it, so that links between characters cross companies more than chance gives, run toward
successful plays, and follow quickly.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the company menu: each company's characters are spread over the whole
map.</li>
<li><b>Character pages</b> give the company and first-performance year of each character.</li>
<li>The site does not show which earlier characters a character is nearest to. This study uses
the nearest-earlier graph of <a href="rq07-prototypes-dead-ends.html">RQ7</a> to
<a href="rq11-what-an-edge-measures.html">RQ11</a> and adds the company at both ends.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>Each dated clustered character is linked to its 10 nearest earlier characters from other
plays. A company and its continuation under a new patron count as one family (Chamberlain's
and King's Men; Admiral's, Prince Henry's and Palsgrave's Men; Worcester's and Queen Anne's
Men; Children of the Chapel and of the Queen's Revels). A company is known for
{n_char_known:,} of the {n_char_all:,} dated clustered characters. Links are counted only when
the company is known at both ends: {int(E.k.sum()):,} links from {len(E):,} characters in
{E.play.nunique()} plays.</p>
<p class="muted">Seven Shakespeare texts have no company in the metadata (among them
<i>Hamlet</i>, <i>Othello</i> and <i>The Merry Wives of Windsor</i>) and are not counted on
either side.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Volume</h3>
<p>{obs_share:.1%} of links cross company families. If each character's earlier characters were
drawn at random from those eligible, {exp_share:.1%} would. Ratio {vol[0]:.3f} (95% interval
{vol[1]:.3f} to {vol[2]:.3f}). Characters are slightly more like their own company's earlier
characters, and the preference is small.</p>
<h3>Direction</h3>
<p>Each row gives the number of links from one group to earlier characters of another, divided
by the number chance gives. Lines are 95% intervals from resampling the later plays.</p>
<div class="fig">{fig_dir}</div>
{table(["Links", "Later plays", "Observed", "Expected", "Ratio", "95% interval"], dir_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">The last row was added after the first results and was not fixed in advance.
It limits the earlier boy-company characters to 1599 and later, so that the plays of Lyly's
time are not counted.</p>
<h3>Hits and lag</h3>
{table(["Links", "Share of targets from plays with three or more editions", "Share expected", "p", "Mean years between the two ends", "Years expected", "p"],
       [("To another company", f"{means['hit_obs_cross']:.1%}", f"{means['hit_exp_cross']:.1%}", pf(HL['hit_cross']['p']),
         f"{means['lag_obs_cross']:.1f}", f"{means['lag_exp_cross']:.1f}", pf(HL['lag_cross']['p'])),
        ("Within a company", f"{means['hit_obs_same']:.1%}", f"{means['hit_exp_same']:.1%}", pf(HL['hit_same']['p']),
         f"{means['lag_obs_same']:.1f}", f"{means['lag_exp_same']:.1f}", pf(HL['lag_same']['p']))],
       num=(1, 2, 3, 4, 5, 6))}
<p class="muted">p from Wilcoxon signed-rank tests over later plays. Links of both kinds are
about half a year more recent than chance gives. Links to another company are not quicker than
links within a company.</p>

<h2>5. Characters</h2>
<h3>The named case: <i>1 Sir John Oldcastle</i> and the <i>Henry IV</i> plays</h3>
<p>The play has {len(OC)} clustered characters. {n_oc_with} of them have at least one
<i>Henry IV</i> character among their 10 nearest earlier characters: {int(OC.n_h4.sum())} of
{len(OC) * 10} places, where {OC.exp.sum():.1f} are expected at random.</p>
{table(["Character in Oldcastle", "Henry IV characters among its 10", "Closest Henry IV character", "Rank of that character among all earlier characters"],
       oc_tab, num=(1,))}
<p>Sir John of Wrotham is the play's Falstaff figure. His nearest earlier characters are
{", ".join(who(t, c) for c in sj_top)}. Falstaff of <i>2 Henry IV</i> ranks
{fal['A11974::FALSTAFF'][0]} of {len(el):,} and Falstaff of <i>1 Henry IV</i> ranks
{fal['A11966::FALSTAFF'][0]}. Both are in the nearest 3% of his earlier characters, and neither
is among his ten nearest.</p>
<p>The view from Falstaff's side {tag('new')}. <span class="muted">Added on 8 December 2026,
after <a href="rq25-claims-of-the-criticism.html">RQ25</a>; not fixed in advance.</span> Of the
{sj_from[f1][1]:,} later characters of other plays, Sir John is the {ordn(sj_from[f1][0])}
nearest to the Falstaff of <i>1 Henry IV</i> and the {ordn(sj_from[f2][0])} nearest to the
Falstaff of <i>2 Henry IV</i>. The two views differ because a rank depends on how crowded the
neighbourhood of a character is. The Falstaff of <i>1 Henry IV</i> has few near characters, so
the priest stands high in his list. RQ25 gives the comparison among all characters, of any
date.</p>
<p>The same count for every play dated 1598 to 1601 {tag('lead')}:</p>
{table(["Play", "Henry IV characters per character, among the 10 nearest earlier", "Characters"], cp_rows, num=(1, 2))}
<p class="muted"><i>Oldcastle</i> is {oc_rank}{'rd' if oc_rank == 3 else 'th'} of {len(CP) + 1} plays;
the other {len(CP)} plays average {CP.tot.sum() / CP.n.sum():.2f} per character. <i>Henry V</i> is
Shakespeare's own sequel. {int((CP.head(5).fam == AP).sum())} of the other five plays shown are
Admiral's Men plays. This was noticed afterwards and is not a test.</p>
<h3>The closest links between the two adult families</h3>
{table(["Later character", "Earlier character", "Similarity"], ex_rows, num=(2,))}

<h2>6. Criticism</h2>
<blockquote>The Henry IV plays, especially, can be shown to have inspired contemporary
responses. Yet, in terms of characterization, these plays have little in common with
Shakespeare&rsquo;s original.<cite>Bart van Es, <i>Shakespeare in Company</i> (2013),
p. 135</cite></blockquote>
<p><b>Prediction.</b> <i>Oldcastle</i> answers <i>Henry IV</i> in its story, and its characters
should not be especially close to Shakespeare's. Observed: the cast as a whole is closer to
the <i>Henry IV</i> casts than chance gives, through a carrier, a hostess, conspirators and
officers of the law.
The Falstaff figure has no <i>Henry IV</i> character among his ten nearest earlier characters,
which agrees with van Es. But the two Falstaffs are near him, and he is one of the ten later
characters nearest to the Falstaff of <i>1 Henry IV</i>. In manner of speech the play has more
in common with Shakespeare's than van Es allows, in the minor parts and to a smaller degree in
the priest. (Corrected 8 December 2026.)</p>
<blockquote>It is my argument in this chapter that the playwright&rsquo;s work in the early
1600s involves an ideological rejection of the new drama even as it adopts important parts of
the content of this work.<cite>Bart van Es, <i>Shakespeare in Company</i> (2013), p. 197</cite></blockquote>
<p><b>Prediction.</b> Adult-company characters after 1600 should not move toward the
boy-company characters. Observed: they have fewer boy-company characters among their nearest
earlier characters than chance gives (ratio {d_ab.ratio:.2f}; {d_ab99.ratio:.2f} against the
boy companies of 1599 on).</p>

<h2>7. Evidence</h2>
<p>Part 4: one figure and two tables. Part 5: the named case and examples. Ratios:
<a href="rq20_company_edges.csv">rq20_company_edges.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> a general pull between rival repertories, a preference for printed
successes, or quicker links across companies.</li>
<li><b>Supported in part:</b> one named response to a success is visible in its minor parts.
Its Falstaff figure has no <i>Henry IV</i> character among his ten nearest earlier characters,
but he is the {ordn(sj_from[f1][0])} nearest later character to the Falstaff of <i>1 Henry
IV</i> (a view added on 8 December 2026). Adult and boy companies each stay closer to their own
kind.</li>
<li><b>Lost plays.</b> Most of the Admiral's Men's repertory is lost. The family is
represented here by {int(d_apck.plays)} plays against {int(d_ckap.plays)} for the Chamberlain's
and King's Men. A pull toward plays that do not survive cannot be seen.</li>
<li><b>What a hit is.</b> Editions measure success in print. Success on the stage, as recorded
in Henslowe's receipts, is not in the metadata.</li>
<li><b>What a link is.</b> A link is likeness of speech, not proof of borrowing
(<a href="rq11-what-an-edge-measures.html">RQ11</a>). Imitation of a plot or a title leaves no
trace here.</li>
<li><b>Company metadata.</b> A third of dated characters have no known company, and seven
Shakespeare texts are among them.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Tests and named case fixed before looking", "Yes; one check and one list were added afterwards and are marked"),
    ("Result", "No pull between rivals, with narrow intervals; one small difference between adult and boy companies"),
    ("Independent of the cluster solution", "Yes"),
    ("Unit of analysis", "The later play, for intervals and tests"),
    ("Engages named criticism", "Yes: van Es, quoted with page"),
    ("Metadata coverage", f"Company known for {n_char_known / n_char_all:.0%} of dated characters; the Admiral's repertory is mostly lost"),
], ("promising", "A clear negative answer for the surviving plays, and a named case that can be read closely. It needs a measure of success on the stage and cannot speak for lost plays."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq20_rival_repertories.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Bart van Es, <i>Shakespeare in Company</i> (Oxford: Oxford University Press,
2013), pp. 135&ndash;36, 197.</li>
</ul>"""
    C.page(SLUG, "Do rival companies imitate each other's successful characters?", "RQ20", body, "RQ20")


if __name__ == "__main__":
    main()
