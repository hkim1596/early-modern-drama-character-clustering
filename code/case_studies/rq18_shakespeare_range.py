"""Case study — RQ18: Is Shakespeare's character range exceptional?

Builds docs/case-studies/rq18-shakespeare-range.html and
docs/case-studies/rq18_author_range.csv. Read-only with respect to data/.

Rules fixed in advance:
  authors    as in RQ17: common.author_names() on the site's author field; the
             19 authors with 60 or more credited clustered characters. A play
             by two named authors counts for both.
  space      play-adjusted (the clustering space)
Measures fixed in advance:
  1. range       mean cosine distance between two of an author's characters
                 taken from different plays
                 a. as it stands, for each author
                 b. adjusted for genre and part size. Pairs are sorted into
                    cells by the two characters' genre classes and size bands
                    (150-499, 500-1,499, 1,500 or more words). Shakespeare is
                    compared with each other author on the cells in which both
                    have 30 or more pairs, weighted by Shakespeare's number of
                    pairs in each cell. Characters in plays with no genre in
                    the metadata are left out of b.
                    (The first version of b was one least-squares model of pair
                    distance on author, genre pair and size pair. It could not
                    separate author from genre for authors whose genres no
                    other author shares, so the comparison by matched cells
                    replaced it. Shakespeare's position was the same in both.)
                 95% intervals from 300 resamples of each author's plays
  2. isolation   1 - mean cosine similarity to a character's 10 nearest
                 characters in plays that share no named author with its own
                 play. So that prolific authors are not favoured, the 10 are
                 found in a random 5,000 of those characters (mean of 5 draws).
                 Length, genre class and decade are removed by least squares
                 and the residual is given in standard deviations. Authors are
                 compared by character and by play; Shakespeare's plays against
                 all other named-author plays by Mann-Whitney.
  3. large parts measure 2 for parts of 1,500 words or more
Follow-up check, added after the first results (not fixed in advance):
  a. novelty     isolation counts later imitations as neighbours. Novelty looks
                 backward only: 1 - mean cosine similarity to the 10 nearest
                 characters dated earlier, in plays that share no named author,
                 found in a random 500 of them (mean of 5 draws). Characters
                 dated 1590 to 1613, Shakespeare's working years. Year, length
                 and genre class removed by least squares.
Breadth across clusters is taken from RQ17 and typicality from RQ3.

Usage:  python code/case_studies/rq18_shakespeare_range.py
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

import common as C
from common import tag, who, table

SLUG = "rq18-shakespeare-range"
MIN_CHARS = 60
BANDS = [149, 499, 1499, 10 ** 7]
BAND_NAMES = ["150-499", "500-1,499", "1,500+"]
POOL, DRAWS, KNN = 5000, 5, 10
SH = "Shakespeare, William"


def short(a: str) -> str:
    return a.split(",")[0]


def main():
    t, sp, names = C.load()
    X = sp["adj"]
    rng = np.random.default_rng(42)
    T = t[t.clustered].copy()
    T["pos"] = T.index
    T["auths"] = T.author.map(C.author_names)
    T["gc"] = T.genre.map(C.genre_class)
    T["band"] = pd.cut(T.n_words, BANDS, labels=BAND_NAMES).astype(str)
    N = T[T.auths.map(len) > 0].copy()
    ex = N.explode("auths")
    vc = ex.auths.value_counts()
    AU = [a for a in vc.index if vc[a] >= MIN_CHARS]

    # ---------------------------------------------------------------- 1. range
    # aggregate every within-author pair of characters from different plays into cells:
    # (author, play p, play q, size band of the p character, size band of the q character)
    rows = []
    for a in AU:
        g = ex[ex.auths == a]
        byplay = {tcp: h for tcp, h in g.groupby("TCP")}
        for p_, q_ in itertools.combinations(sorted(byplay), 2):
            hp, hq = byplay[p_], byplay[q_]
            D = 1 - X[hp.pos.values] @ X[hq.pos.values].T
            bp, bq = hp.band.values, hq.band.values
            gp, gq = hp.gc.iloc[0], hq.gc.iloc[0]
            for b1 in BAND_NAMES:
                for b2 in BAND_NAMES:
                    sub = D[np.ix_(bp == b1, bq == b2)]
                    if sub.size:
                        rows.append((a, p_, q_, gp, gq, "|".join(sorted((b1, b2))), sub.size, sub.sum()))
    PR = pd.DataFrame(rows, columns=["author", "p", "q", "gp", "gq", "size", "n", "sum"])
    PR["genre"] = [("|".join(sorted((a_, b_))) if isinstance(a_, str) and isinstance(b_, str) else None)
                   for a_, b_ in zip(PR.gp, PR.gq)]

    def raw_range(df, w=None):
        w = np.ones(len(df)) if w is None else w
        s = pd.DataFrame({"a": df.author.values, "n": df.n.values * w, "s": df["sum"].values * w})
        g = s.groupby("a").sum()
        return (g.s / g.n).reindex(AU)

    raw0 = raw_range(PR)
    G = PR[PR.genre.notna()].reset_index(drop=True)
    G["cell"] = G.genre + " / " + G["size"]
    others = [a for a in AU if a != SH]

    def matched(w):
        """Shakespeare minus each other author on shared cells, weighted by Shakespeare's pairs."""
        d = pd.DataFrame({"a": G.author.values, "c": G.cell.values, "n": G.n.values * w,
                          "s": G["sum"].values * w, "n0": G.n.values})
        g = d.groupby(["a", "c"]).sum()
        g["m"] = g.s / g.n.where(g.n > 0)
        sh = g.loc[SH]
        out, cover = {}, {}
        for b in others:
            ob = g.loc[b]
            cells = [c for c in sh.index if c in ob.index and sh.n0[c] >= 30 and ob.n0[c] >= 30
                     and sh.n[c] > 0 and ob.n[c] > 0]
            if not cells:
                out[b], cover[b] = np.nan, 0.0
                continue
            wts = sh.n0[cells].values
            out[b] = float(((sh.m[cells].values - ob.m[cells].values) * wts).sum() / wts.sum())
            cover[b] = float(wts.sum() / sh.n0.sum())
        return pd.Series(out), pd.Series(cover)

    md0, cover = matched(np.ones(len(G)))
    boots_raw, boots_md = [], []
    plays_of = {a: sorted(set(PR[PR.author == a].p) | set(PR[PR.author == a].q)) for a in AU}
    for _ in range(300):
        wt = {}
        for a in AU:
            pl = plays_of[a]
            c = np.bincount(rng.integers(0, len(pl), len(pl)), minlength=len(pl))
            wt.update({(a, q): k for q, k in zip(pl, c)})
        w_all = np.array([wt[(a, p_)] * wt[(a, q_)] for a, p_, q_ in zip(PR.author, PR.p, PR.q)], float)
        boots_raw.append(raw_range(PR, w_all).values)
        w_g = np.array([wt[(a, p_)] * wt[(a, q_)] for a, p_, q_ in zip(G.author, G.p, G.q)], float)
        boots_md.append(matched(w_g)[0].reindex(others).values)
    boots_raw, boots_md = np.array(boots_raw), np.array(boots_md)
    RG = pd.DataFrame({"author": AU, "chars": [int(vc[a]) for a in AU],
                       "plays": [len(plays_of[a]) for a in AU],
                       "raw": raw0.values, "raw_lo": np.nanpercentile(boots_raw, 2.5, 0),
                       "raw_hi": np.nanpercentile(boots_raw, 97.5, 0)})
    RG["raw_rank"] = RG.raw.rank(ascending=False).astype(int)
    MD = pd.DataFrame({"author": others, "diff": md0.reindex(others).values,
                       "lo": np.nanpercentile(boots_md, 2.5, 0), "hi": np.nanpercentile(boots_md, 97.5, 0),
                       "cover": cover.reindex(others).values})
    i_sh = AU.index(SH)
    top_raw = float((np.nanargmax(boots_raw, 1) == i_sh).mean())
    # scale: standard deviation of the distance between two characters from different plays
    samp = rng.choice(T.pos.values, 3000, replace=False)
    Ssamp = X[samp] @ X[samp].T
    diff_play = T.TCP.reindex(samp).values[:, None] != T.TCP.reindex(samp).values[None, :]
    sd_pair = float(Ssamp[diff_play].std())
    mean_pair = float(1 - Ssamp[diff_play].mean())

    # ------------------------------------------------------------ 2. isolation
    all_pos = T.pos.values
    auth_sets = {tcp: set(a) for tcp, a in zip(T.TCP, T.auths)}
    tcp_all = T.TCP.values
    iso = pd.Series(np.nan, index=N.index)
    for tcp, g in N.groupby("TCP"):
        mine = auth_sets[tcp]
        ok = np.array([(q != tcp) and not (auth_sets[q] & mine) for q in tcp_all])
        cand = all_pos[ok]
        acc = np.zeros(len(g))
        for _ in range(DRAWS):
            sub = rng.choice(cand, POOL, replace=False)
            S = X[g.pos.values] @ X[sub].T
            acc += 1 - np.sort(S, axis=1)[:, -KNN:].mean(1)
        iso.loc[g.index] = acc / DRAWS
    N["iso"] = iso
    N["dec"] = np.where(N.yg.notna(), (N.yg // 10 * 10), -1).astype(int)
    gcount = N.gc.value_counts()
    N["gcl"] = [g if isinstance(g, str) and gcount[g] >= 30 else ("other" if isinstance(g, str) else "(none)")
                for g in N.gc]
    Zi = np.column_stack([pd.get_dummies(N.dec).astype(float).values,
                          pd.get_dummies(N.gcl).astype(float).values[:, 1:],
                          np.log(N.n_words.values)])
    beta = np.linalg.lstsq(Zi, N.iso.values, rcond=None)[0]
    N["res"] = (N.iso.values - Zi @ beta) / N.iso.std()
    N["raw_z"] = (N.iso - N.iso.mean()) / N.iso.std()
    exN = N.explode("auths")
    play_res = N.groupby("TCP").res.mean()
    is_sh_play = pd.Series({tcp: SH in auth_sets[tcp] for tcp in play_res.index})

    def author_table(df, col="res"):
        out = []
        for a in AU:
            g = df[df.auths == a]
            out.append(dict(author=a, n=len(g), mean=float(g[col].mean()),
                            by_play=float(g.groupby("TCP")[col].mean().mean())))
        o = pd.DataFrame(out)
        o["rank"] = o["mean"].rank(ascending=False).astype(int)
        return o

    IS = author_table(exN)
    IS_raw = author_table(exN, "raw_z")
    big = exN[exN.n_words >= 1500]
    ISB = author_table(big)
    mw = mannwhitneyu(play_res[is_sh_play], play_res[~is_sh_play])
    d_play = float(play_res[is_sh_play].mean() - play_res[~is_sh_play].mean())
    bigN = N[N.n_words >= 1500]
    pb = bigN.groupby("TCP").res.mean()
    sh_b = pd.Series({tcp: SH in auth_sets[tcp] for tcp in pb.index})
    mwb = mannwhitneyu(pb[sh_b], pb[~sh_b])
    d_big = float(pb[sh_b].mean() - pb[~sh_b].mean())

    shN = N[N.auths.map(lambda l: SH in l)]
    N["pct"] = N.res.rank(pct=True)
    shL = N.loc[shN.index][N.loc[shN.index].n_words >= 1000]
    most, least = shL.nlargest(8, "res"), shL.nsmallest(8, "res")
    FAMOUS = ["A11954.32::HAMLET", "A11966::FALSTAFF", "A11954.34::IAGO", "A11954.35::CLEOPATRA",
              "A11978::LEAR", "A11954.31::MACBETH", "A11954.10::ROSALIND", "A68727::SHYLOCK"]
    fam = N[N.character_id.isin(FAMOUS)]
    print("famous found:", len(fam), sorted(set(FAMOUS) - set(fam.character_id)))

    # follow-up check a: novelty (backward only), 1590-1613
    D = T[T.yg.notna()]
    d_pos, d_year, d_tcp = D.pos.values, D.yg.values, D.TCP.values
    def novelty_run(rng_):
        """Novelty of every part of 1590 to 1613, with the random samples of earlier parts drawn from rng_."""
        W = N[(N.yg >= 1590) & (N.yg <= 1613)].copy()
        nov = pd.Series(np.nan, index=W.index)
        for tcp, g in W.groupby("TCP"):
            mine = auth_sets[tcp]
            ok = (d_year < g.yg.iloc[0]) & np.array([not (auth_sets[q] & mine) for q in d_tcp])
            cand = d_pos[ok]
            if len(cand) < 500:
                continue
            acc = np.zeros(len(g))
            for _ in range(DRAWS):
                sub = rng_.choice(cand, 500, replace=False)
                acc += 1 - np.sort(X[g.pos.values] @ X[sub].T, axis=1)[:, -KNN:].mean(1)
            nov.loc[g.index] = acc / DRAWS
        W["nov"] = nov
        W = W[W.nov.notna()].copy()
        Zn = np.column_stack([np.ones(len(W)), W.yg.values - 1600, (W.yg.values - 1600) ** 2,
                              pd.get_dummies(W.gcl).astype(float).values[:, 1:], np.log(W.n_words.values)])
        bn = np.linalg.lstsq(Zn, W.nov.values, rcond=None)[0]
        W["nres"] = (W.nov.values - Zn @ bn) / W.nov.std()
        pn = W.groupby("TCP").nres.mean()
        sh_n = pd.Series({tcp: SH in auth_sets[tcp] for tcp in pn.index})
        mwn = mannwhitneyu(pn[sh_n], pn[~sh_n])
        d_nov = float(pn[sh_n].mean() - pn[~sh_n].mean())
        W["npct"] = W.nres.rank(pct=True)
        return W, sh_n, mwn, d_nov

    W, sh_n, mwn, d_nov = novelty_run(rng)                 # the page's figures, from the script's one stream
    # Added on 8 December 2026 (not fixed in advance): the same with four other streams of random numbers. A
    # part's novelty is a mean over DRAWS = 5 samples of 500 earlier parts, so it depends on the draw.
    other = [novelty_run(np.random.default_rng(s)) for s in (1, 2, 3, 4)]
    draws_npct = pd.concat([W.set_index("character_id").npct] + [o[0].set_index("character_id").npct for o in other], axis=1)
    draws_play = [(d_nov, float(mwn.pvalue))] + [(o[3], float(o[2].pvalue)) for o in other]
    print("novelty over five draws: difference", [round(d, 3) for d, _ in draws_play], "p", [round(p_, 3) for _, p_ in draws_play])

    out = RG.merge(IS[["author", "mean", "by_play", "rank"]].rename(
        columns={"mean": "isolation", "by_play": "isolation_by_play", "rank": "isolation_rank"}), on="author")
    out = out.merge(MD.rename(columns={"diff": "shakespeare_minus_author_matched", "lo": "matched_lo",
                                       "hi": "matched_hi", "cover": "matched_coverage"}), on="author", how="left")
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(4).to_csv(C.OUT_DIR / "rq18_author_range.csv", index=False)
    pd.set_option("display.width", 250)
    print(RG.round(4).to_string())
    print(f"pair distance: mean {mean_pair:.4f} sd {sd_pair:.4f}; Shakespeare widest in resamples: {top_raw:.2f}")
    print(MD.round(4).to_string())
    print(IS.round(3).to_string())
    print(ISB.round(3).to_string())
    print(f"plays: Shakespeare {int(is_sh_play.sum())} vs {int((~is_sh_play).sum())}: diff {d_play:+.3f} p {mw.pvalue:.4f}")
    print(f"large parts by play: {int(sh_b.sum())} vs {int((~sh_b).sum())}: diff {d_big:+.3f} p {mwb.pvalue:.4f}")
    print(f"novelty 1590-1613 by play: {int(sh_n.sum())} vs {int((~sh_n).sum())}: diff {d_nov:+.3f} p {mwn.pvalue:.4f}; chars {len(W)}")
    print(most[["character_id", "n_words", "res", "pct"]].round(2).to_string())
    print(least[["character_id", "n_words", "res", "pct"]].round(2).to_string())
    fam = N[N.character_id.isin(FAMOUS)].merge(W[["character_id", "npct"]], on="character_id", how="left")
    print(fam[["character_id", "n_words", "res", "pct", "npct"]].round(2).to_string())
    no_genre_sh = sorted(shN[shN.gc.isna()].title.unique())
    print("Shakespeare plays with no genre:", no_genre_sh)

    # 95% interval for the by-play difference in isolation (resampling plays)
    a_, b_ = play_res[is_sh_play].values, play_res[~is_sh_play].values
    bd = [rng.choice(a_, len(a_)).mean() - rng.choice(b_, len(b_)).mean() for _ in range(4000)]
    ci_play = (float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5)))
    print("by-play isolation difference 95% interval", ci_play)

    # ------------------------------------------------------------------ page
    def pf(v):
        return f"{v:.3f}" if v >= 0.001 else "&lt; 0.001"

    RGs = RG.sort_values("raw", ascending=False).reset_index(drop=True)
    fig_range = C.interval_svg([short(a) for a in RGs.author], list(RGs.raw), list(RGs.raw_lo), list(RGs.raw_hi),
                               fmt="{:.4f}", ref=mean_pair,
                               ref_label=f"any two characters from different plays: {mean_pair:.4f}",
                               marks={int(RGs.index[RGs.author == SH][0])})
    ISs = IS.sort_values("mean", ascending=False).reset_index(drop=True)
    fig_iso = C.bars_svg([short(a) for a in ISs.author], [round(float(v), 2) + 0.0 for v in ISs["mean"]],
                         fmt="{:+.2f}", ref=0.0,
                         ref_label="mean of all named-author characters",
                         marks={int(ISs.index[ISs.author == SH][0])})
    sh_rg = RG[RG.author == SH].iloc[0]
    sh_is = IS[IS.author == SH].iloc[0]
    sh_isb = ISB[ISB.author == SH].iloc[0]
    MDv = MD[MD["diff"].notna()].copy()
    n_narrow = int((MDv["diff"] < 0).sum())
    n_clear_narrow = int((MDv.hi < 0).sum())
    n_clear_wide = int((MDv.lo > 0).sum())
    md_rows = [(short(r.author), f"{r['diff']:+.4f}", f"{r.lo:+.4f} to {r.hi:+.4f}", f"{r.cover:.0%}")
               for _, r in MDv.sort_values("diff").iterrows()]
    no_cells = ", ".join(short(a) for a in MD[MD["diff"].isna()].author)
    top3 = "{}, {} and {}".format(*[short(a) for a in ISs.author[:3]])
    rg_ = lambda c: (float(draws_npct.loc[c].min()), float(draws_npct.loc[c].max()))
    fam_rows = [(who(t, r.character_id), f"{int(r.n_words):,}", f"{r.res:+.2f}", f"{r.pct:.0%}",
                 f"{r.npct:.0%} ({rg_(r.character_id)[0]:.0%} to {rg_(r.character_id)[1]:.0%})" if pd.notna(r.npct) else "")
                for r in fam.sort_values("res", ascending=False).itertuples()]
    # how far a single part's novelty percentile depends on the random draw (five draws)
    rho_draws = draws_npct.corr(method="spearman").values
    rho_min = float(rho_draws[~np.eye(5, dtype=bool)].min())
    spread = draws_npct.max(1) - draws_npct.min(1)
    shy = "A68727::SHYLOCK"
    assert draws_npct.notna().all().all() and rho_min > 0.97 and 0.05 < spread.median() < 0.10
    assert (f"{draws_npct.loc[shy].iloc[0]:.0%}", f"{rg_(shy)[0]:.0%}", f"{rg_(shy)[1]:.0%}") == ("43%", "43%", "63%")
    assert spread[fam.character_id].drop(shy).max() < 0.11
    assert min(p_ for _, p_ in draws_play) > 0.5 and max(d for d, _ in draws_play) < 0 and mwb.pvalue > 0.05
    assert (f"{ci_play[0]:+.2f}", f"{ci_play[1]:+.2f}", f"{mw.pvalue:.2f}") == ("-0.16", "+0.07", "0.46")
    NOTE = ("Most figures on this page moved in the second decimal or not at all: for example, the difference "
            f"between Shakespeare's plays and the others in isolation has the same interval ({ci_play[0]:+.2f} to "
            f"{ci_play[1]:+.2f}) with p = {mw.pvalue:.2f}, where p was 0.44. One figure for a single part moved a long "
            f"way: Shylock's novelty percentile is {draws_npct.loc[shy].iloc[0]:.0%}, where the page had 60%. His own "
            "record and the parts earlier than his did not change. The novelty of a part is a mean over five random "
            "samples of 500 earlier parts, and the script's one stream of random numbers gives other samples once the "
            "set of dated parts has changed. The table in part 5 now gives, for each of the eight famous parts, the "
            f"lowest and the highest percentile of five draws (for Shylock {rg_(shy)[0]:.0%} to {rg_(shy)[1]:.0%}; "
            "added on this date, not fixed in advance). The comparison of Shakespeare's plays with the others in "
            "novelty gives the same answer in all five draws. No reading changed.")
    most_rows = [(who(t, r.character_id), C.clus(t, names, r.character_id), f"{int(r.n_words):,}", f"{r.res:+.2f}")
                 for r in most.itertuples()]
    least_rows = [(who(t, r.character_id), C.clus(t, names, r.character_id), f"{int(r.n_words):,}", f"{r.res:+.2f}")
                  for r in least.itertuples()]
    hi_f = [C.short(t, r.character_id) for r in fam.sort_values("res", ascending=False).itertuples() if r.pct >= 0.9]
    lo_f = [C.short(t, r.character_id) for r in fam.sort_values("res", ascending=False).itertuples() if r.pct < 0.5]

    body = f"""
<div class="finding"><b>Finding.</b> By these measures Shakespeare's range is not exceptional.
Two of his characters taken from different plays are slightly closer to each other than two
characters of most other authors: he ranks {int(sh_rg.raw_rank)} of {len(AU)} for range. His
characters are as far from other authors' characters as the average named-author character
(rank {int(sh_is['rank'])} of {len(AU)}; by play {d_play:+.2f} standard deviations, 95% interval
{ci_play[0]:+.2f} to {ci_play[1]:+.2f}, p = {mw.pvalue:.2f}). The same holds for large parts and
when only earlier drama is counted. The most isolated characters are those of {top3}. Of eight
famous parts, {" and ".join(hi_f)} are among the most isolated tenth of all characters;
{", ".join(lo_f[:-1])} and {lo_f[-1]} are in the less isolated half.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ18 (status OPEN):</b> "Bradley/Bloom exceptionalism as an outlier test: are
Shakespeare's characters more dispersed/atypical than contemporaries', controlling for role
size and genre?"</p>
<p><b>Claim tested:</b> Shakespeare's characters cover a wider range than other dramatists'
characters, and are less like anyone else's.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the author menu set to Shakespeare: his characters lie in every region
of the map.</li>
<li><b>Cluster pages</b>: sort the roster by author to see where his characters stand in each
cluster, and by typicality to see how close to the centre they are.</li>
<li>The site does not list a character's nearest neighbours. This study computes them, and adds
comparisons across authors: range, and distance from other authors' characters.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The same {len(N):,} clustered characters and {len(AU)} authors as in
<a href="rq17-author-portfolios.html">RQ17</a>. A play with two named authors counts for both.
Shakespeare is credited with {int(sh_rg.plays)} plays and {int(sh_rg.chars)} characters;
<i>Edward III</i> and <i>Arden of Faversham</i>, where the catalogue marks his part as
uncertain, are not counted as his.</p>
<p class="muted">{C.author_gap_note("As in RQ17, they count for no author here, so Ford and Nabbes are not among the authors compared.")}</p>
<p class="muted">Seven Shakespeare texts have no genre in the metadata ({", ".join(no_genre_sh)}).
They are left out of the genre-matched comparison of range and kept in every other test.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Range</h3>
<p>Range is the mean cosine distance between two of an author's characters taken from
different plays (0 = the same speech profile, 1 = unrelated). Lines are 95% intervals from
resampling each author's plays.</p>
<div class="fig">{fig_range}</div>
<p>All {len(AU)} authors lie within {RG.raw.max() - RG.raw.min():.3f} of each other. The standard
deviation of the distance between two characters is {sd_pair:.3f}, so the differences between
authors are small. Shakespeare was the widest author in {top_raw:.0%} of the resamples. A low
value here means that the author's characters share something across his plays, which is the
author signal measured in RQ17.</p>
<p><b>Matched for genre and part size.</b> Shakespeare's range minus the other author's, on
pairs of characters of the same genre classes and size bands. A negative value means
Shakespeare's range is the narrower.</p>
{table(["Compared with", "Shakespeare minus author", "95% interval", "Share of Shakespeare's pairs covered"],
       md_rows, num=(1, 2, 3))}
<p class="muted">Shakespeare is narrower than {n_narrow} of {len(MDv)} authors; the interval
excludes zero for {n_clear_narrow} of them. He is clearly wider than {n_clear_wide}
(Greene, on {MDv[MDv.author == 'Greene, Robert'].cover.iloc[0]:.0%} of the pairs).
{no_cells.replace(", ", " and ")} have no cell in common with Shakespeare and cannot be
compared.</p>
<h3>Isolation</h3>
<p>Isolation is one minus the mean similarity to a character's 10 nearest characters in other
authors' plays, with length, genre class and decade removed, in standard deviations. Each bar
is an author's mean.</p>
<div class="fig">{fig_iso}</div>
{table(["Comparison", "Plays", "Difference by play", "p"],
       [("Shakespeare's plays against other named-author plays, all parts", f"{int(is_sh_play.sum())} against {int((~is_sh_play).sum())}", f"{d_play:+.2f}", pf(mw.pvalue)),
        ("The same, parts of 1,500 words or more", f"{int(sh_b.sum())} against {int((~sh_b).sum())}", f"{d_big:+.2f}", pf(mwb.pvalue)),
        ("Novelty against earlier drama only, plays of 1590 to 1613 (added after the first results)", f"{int(sh_n.sum())} against {int((~sh_n).sum())}", f"{d_nov:+.2f}", pf(mwn.pvalue))],
       num=(1, 2, 3))}
<p class="muted">Differences are in standard deviations; p from Mann-Whitney tests on play
means. For large parts Shakespeare ranks {int(sh_isb['rank'])} of {len(AU)}. The novelty row
was not fixed in advance. It was added because isolation counts later imitations of a
character as neighbours, and novelty counts only characters dated earlier.</p>

<h2>5. Characters</h2>
<p>Eight famous parts, chosen before their values were computed. The percentile is the part's
place among all {len(N):,} named-author characters (100% = the most isolated).</p>
{table(["Character", "Words", "Isolation", "Percentile", "Novelty percentile, 1590 to 1613 (lowest and highest of five draws)"], fam_rows, num=(1, 2, 3, 4))}
<p class="muted">The novelty of a part is a mean over {DRAWS} random samples of 500 earlier parts, so its percentile
depends on the draw. The brackets give the lowest and the highest of five draws (added on 8 December 2026, not fixed
in advance). Over all {len(draws_npct):,} parts of 1590 to 1613, the percentiles of any two draws have a rank
correlation of {rho_min:.2f} or more, and half of the parts move by {spread.median() * 100:.0f} points or more between
their lowest and their highest draw. The comparison of plays is steadier: in the five draws the difference between
Shakespeare's plays and the others is {min(d for d, _ in draws_play):+.2f} to {max(d for d, _ in draws_play):+.2f}
standard deviations, with p from {min(p_ for _, p_ in draws_play):.2f} to {max(p_ for _, p_ in draws_play):.2f}.</p>
<p>Shakespeare's most isolated parts of 1,000 words or more:</p>
{table(["Character", "Cluster", "Words", "Isolation"], most_rows, num=(2, 3))}
<p>His least isolated parts of 1,000 words or more:</p>
{table(["Character", "Cluster", "Words", "Isolation"], least_rows, num=(2, 3))}

<h2>6. Criticism</h2>
<blockquote>In the writings of other poets a character is too often an individual; in those of
Shakespeare it is commonly a species.<cite>Samuel Johnson, Preface to Shakespeare (1765), in
<i>Johnson on Shakespeare</i>, ed. Walter Raleigh (1908), p. 12</cite></blockquote>
<blockquote>Far from trafficking solely in characters who speak realistically, possess
&ldquo;deep&rdquo; interiority, and are highly particularized, Shakespeare, like other
playwrights, makes ample use of &ldquo;artificial&rdquo; rhetoric, &ldquo;shallow&rdquo;
characters, and lines shared by multiple &ldquo;individuals&rdquo; across his
career.<cite>Lara Bovilsky, &ldquo;Poor Painted Shadows&rdquo; (2021), p. 180</cite></blockquote>
<p><b>Predictions.</b> Johnson's sentence predicts that Shakespeare's characters stand closer
to common kinds than other poets' characters do: lower isolation. The view that his characters
are uniquely individual, which Bloom states (quoted in
<a href="rq17-author-portfolios.html">RQ17</a>), predicts higher isolation and wider range.
Bovilsky predicts no difference from his contemporaries. Observed: no difference in isolation,
and a range that is among the narrower ones. This fits Bovilsky. It does not show that Johnson
or Bloom is wrong about what they valued, because the measure records likeness of speech and
nothing else.</p>

<h2>7. Evidence</h2>
<p>Part 4: two figures and two tables. Part 5: named parts. Author values:
<a href="rq18_author_range.csv">rq18_author_range.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> a wider range or greater isolation for Shakespeare's characters. The
interval for the by-play difference in isolation ({ci_play[0]:+.2f} to {ci_play[1]:+.2f}) rules
out a difference of 0.2 standard deviations in either direction.</li>
<li><b>What the measure is.</b> The space records how a character speaks over the whole part.
It does not record change within a part, inwardness, or the quality of the writing. A claim
about depth is not tested here (see <a href="rq14-interiority-over-time.html">RQ14</a>).</li>
<li><b>Imitation.</b> A much-imitated character has close neighbours and so looks less
isolated. The novelty check, which counts only earlier characters, gives the same answer.</li>
<li><b>Size of the author's corpus.</b> Shakespeare has the most characters in the corpus. The
neighbours are therefore taken from other authors' plays only, and from a pool of the same
size for every character.</li>
<li><b>Collaboration and revision.</b> Plays written with others or revised (the Henry VI
plays, <i>Timon</i>, <i>Macbeth</i>, <i>Measure for Measure</i>, <i>Pericles</i>) are counted as
Shakespeare's.</li>
<li><b>Genre metadata.</b> Seven of his texts, with Hamlet, Othello and Richard III among them,
have no genre and are missing from the matched comparison of range.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Measures fixed before looking", "Yes for range and isolation; the novelty check was added afterwards"),
    ("Result", "No difference, in four comparisons, with an interval that excludes a moderate difference"),
    ("Independent of the cluster solution", "Yes"),
    ("Unit of analysis", "The play, for tests and intervals"),
    ("Engages named criticism", "Yes: Johnson and Bovilsky, quoted with page; Bloom"),
    ("Metadata coverage", "Seven Shakespeare texts lack genre; 22 plays by other authors lack an author name (see RQ17)"),
], ("promising", "A clear negative answer on measures fixed in advance. It bears only on likeness of speech. It would be stronger with the missing genres filled and with a second measure of individuality that does not come from the same embedding."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq18_shakespeare_range.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Samuel Johnson, Preface to Shakespeare (1765), in <i>Johnson on Shakespeare:
Essays and Notes</i>, ed. Walter Raleigh (London: Henry Frowde, 1908), p. 12. Lara Bovilsky,
&ldquo;Poor Painted Shadows: &lsquo;Non-Shakespearean&rsquo; Characterization in
Shakespeare,&rdquo; <i>Journal for Early Modern Cultural Studies</i> 21.2 (2021): 178&ndash;209,
p. 180. Harold Bloom, <i>Shakespeare: The Invention of the Human</i> (New York: Riverhead,
1998), p. 5.</li>
</ul>"""
    C.page(SLUG, "Is Shakespeare's range of characters exceptional?", "RQ18", body, "RQ18")


if __name__ == "__main__":
    main()
