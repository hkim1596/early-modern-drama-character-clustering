"""Case study — RQ27: Do female roles occupy distinct regions, and does the female repertoire diversify?

Builds docs/case-studies/rq27-female-roles.html and
docs/case-studies/rq27_female_roles.csv. Read-only with respect to data/.

What had been seen before the rules below were written
  RQ4: gender is the strongest facet in the play-adjusted space (a part's ten
  nearest neighbours share its gender 67% of the time against 57% by chance),
  and the share of women runs from 8% to 66% across the clusters. RQ14: women's
  parts use more first-person and inward words. RQ29: the gender axis tells a
  woman's part from a man's 77% of the time. The first half of the question is
  therefore partly answered; tests 2 to 6 had not been run in any form.

Gender tags
  common.gender_of on the character's own line in the Wiggins catalogue, as in
  RQ4. A random sample of 200 tagged parts was read for this study
  (`--sample` prints it): 3 tags were wrong. Two samples of 100 untagged parts
  were read in the same way: about one in eight is a woman's part.
  women = parts tagged female; men = parts tagged male; other parts = every
  clustered part not tagged female (tagged men and untagged parts).

Measures (play-adjusted space; clustered characters)
  likeness      mean cosine similarity between two parts of a group taken from
                different plays. A higher value means a narrower group.
  kinds         the number of clusters a group would fill if its members were
                spread evenly (1 / sum of squared shares, with the estimator
                that does not depend on the size of the group)
  gender axis   common.axis_scores: the direction from the mean of men's parts
                to the mean of women's parts, each part scored on an axis built
                without its own play; AUC = how often a woman's part scores
                above a man's
Tests fixed before any of them was run
  1. regions    AUC of the gender axis, with an interval from resampling
                plays, in both spaces; likeness among women, among men, and
                between a woman and a man; the share of women in each cluster
  2. narrower   likeness among women minus likeness among men, and the
                difference in kinds. Chance: the tags shuffled among the tagged
                parts of the same play and the same half of part length (2,000
                shuffles). The same against all other parts. By genre class.
  3. widening   decades 1580s to 1630s: likeness among women, among men, and
                kinds for women, by decade (pairs inside the decade); the
                slope per decade of each, and of women minus men. Chance: whole
                plays shuffled among the decades (2,000 shuffles).
  4. companies  AUC of the gender axis in plays of the boy companies and in
                plays of the adult companies, for all years and for 1599 to
                1613; difference with an interval from resampling plays
  5. genre      by genre class: AUC of the gender axis; women's share of the
                tagged parts and of their words, per play (plays with four or
                more tagged parts), with a Kruskal-Wallis test across classes
  6. between clusters  the margin of RQ1 (similarity to the own centre minus
                similarity to the nearest other centre), length-adjusted as in
                RQ3: women against men, with the shuffle of test 2. An indirect
                check of Belsey's claim; the direct test needs a vector for
                each scene.

Checks added after the first results (marked on the page as not fixed in advance)
  The measures of tests 2 and 3 give the larger group an advantage. The 25
  clusters are drawn from all parts, and about four in five are men's. The
  centre of the space is the average of the other parts of a play, most of
  them men's, and similarity is an angle seen from that centre, so a group
  that lies away from the centre looks more alike than it is. Four checks
  treat the two groups alike.
  a. equal numbers   samples with as many men's parts as women's (969 each,
                20 samples), the centre moved to the sample's average, 25
                clusters drawn again; kinds of each group. The same with
                1,200 parts and the share of women's parts set from 20% to 80%.
  b. centre halfway  likeness with the centre placed halfway between the
                average woman's part and the average man's part
  c. spread     half the mean squared distance between two parts of a group
                from different plays, in the play-adjusted space before its
                last normalisation (common.adjusted_unnormalised). It does
                not depend on where the centre is. Overall and inside thirds
                of part length, because long parts stand nearer to the rest
                of their play.
  d. widening and genre again, with kinds counted in the partitions of (a)
  e. likeness inside thirds of part length (the measure of test 2)
  f. women's share of the tagged parts per play, by company type (plays with
     four or more tagged parts), also for comedies of 1599 to 1613
  g. added on 8 December 2026, when the catalogue records of 23 texts were
     corrected (PROVENANCE_LOG Entry 022; 993 women's parts for 969): the
     widening test of (d) with ten other draws of the 20 sets of clusters,
     each from a generator of its own (seeds 1 to 10). Reason: with the
     corrected records the count of (d) for women's parts came near the 5%
     line (p = 0.064; 0.270 with the records as first joined), and the count
     rests on random sets.

Usage:  python code/case_studies/rq27_female_roles.py [--sample | --as-first-joined]
        --sample            prints the samples read for the check of the tags
        --as-first-joined   runs the tests up to (g) on the table without the
                            corrected catalogue records, prints them and
                            writes nothing
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import kruskal

import common as C
from common import tag, clink, table

SLUG = "rq27-female-roles"
N_SHUF, N_BOOT = 2000, 2000
N_SAMPLES, N_SWEEP, SWEEP_N = 20, 20, 1200
OTHER_SEEDS = range(1, 11)        # other draws of the sets of clusters (check added on 8 December 2026)
SHARES = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
DECADES = [1580, 1590, 1600, 1610, 1620, 1630]
CHECK = dict(n=200, wrong=3, seed=2027, unt_line=(100, 4), unt_noline=(100, 20), seed2=2028)
GENRES = ["Comedy", "Tragedy", "Tragicomedy", "History"]


def pf(p):
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def pv(p):
    return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"


def sgn(v, d=3):
    if abs(v) < 0.5 * 10 ** -d:
        return f"{0:.{d}f}"
    return f"{v:+.{d}f}".replace("-", "&minus;")


def simpson_kinds(counts):
    """Effective number of clusters, 1 / sum p^2, with the unbiased estimator of sum p^2."""
    c = np.asarray(counts, float)
    n = c.sum()
    return float(n * (n - 1) / (c * (c - 1)).sum()) if n > 1 and (c * (c - 1)).sum() > 0 else float("nan")


def print_samples(t):
    T = t[t.clustered & (t.gender != "unknown")]
    rng = np.random.default_rng(CHECK["seed"])
    S = T.iloc[np.sort(rng.choice(len(T), CHECK["n"], replace=False))]
    for k, r in enumerate(S.itertuples(), 1):
        print(f"{k:3d} {r.gender[0].upper()} {r.character_id:28s} | {str(r.role_line)[:120]}")
    U = t[t.clustered & (t.gender == "unknown")]
    rng = np.random.default_rng(CHECK["seed2"])
    A = U[U.role_line.notna()]
    for k, r in enumerate(A.iloc[np.sort(rng.choice(len(A), 100, replace=False))].itertuples(), 1):
        print(f"{k:3d} ? {r.character_id:28s} | {str(r.role_line)[:100]}")
    B = U[U.role_line.isna()]
    print("; ".join(f"{r.character_id.split('::')[1]} ({str(r.title)[:18]})"
                    for r in B.iloc[np.sort(rng.choice(len(B), 100, replace=False))].itertuples()))


def main():
    warnings.filterwarnings("ignore")
    as_first_joined = "--as-first-joined" in sys.argv     # the table without the corrected catalogue records
    t, sp, names = C.load(corrected=not as_first_joined)
    t = C.add_roles(t)
    if "--sample" in sys.argv:
        return print_samples(t)
    T = t[t.clustered].reset_index(drop=True)
    X = sp["adj"][t.clustered.values]
    Xr = sp["raw"][t.clustered.values]
    n = len(T)
    plays = T.TCP.values
    pid = pd.factorize(plays)[0]
    nP = pid.max() + 1
    W = (T.gender == "female").values
    M = (T.gender == "male").values
    O = ~W
    lab = T.cluster.values
    T["gc"] = T.genre.map(C.genre_class)
    T["dec"] = (T.yg // 10 * 10)
    T["fam"] = T.company.map(C.company_family)
    T["boy"] = T.fam.map(lambda f: C.is_boy_company(f) if isinstance(f, str) else np.nan)
    lw = np.log(T.n_words.values)
    half = (lw > np.median(lw)).astype(int)
    rng = np.random.default_rng(42)
    n_untagged = int((~W & ~M).sum())
    est_unt_f = (int(T.role_line[~W & ~M].notna().sum()) * CHECK["unt_line"][1] / CHECK["unt_line"][0]
                 + int(T.role_line[~W & ~M].isna().sum()) * CHECK["unt_noline"][1] / CHECK["unt_noline"][0])
    share_unt_f = est_unt_f / n_untagged
    est_all_f = (W.sum() + est_unt_f) / n
    print(f"clustered {n}; women {W.sum()}, men {M.sum()}, untagged {n_untagged}; estimated women among untagged "
          f"{share_unt_f:.3f}; estimated share of women among all parts {est_all_f:.3f}")

    G = (X @ X.T).astype(np.float32)
    same = pid[:, None] == pid[None, :]
    G[same] = 0.0
    N0 = (~same).astype(np.float32)

    def like(a, b=None):
        """Mean similarity between parts of mask a (and mask b) in different plays."""
        a = a.astype(np.float32)
        b = a if b is None else b.astype(np.float32)
        return float(a @ G @ b / (a @ N0 @ b))

    # ---------------------------------------------------------- 1. regions
    def gscores(Mx):
        s = C.axis_scores(Mx, W, M, plays)
        return (s - s[M].mean()) / (s[W].mean() - s[M].mean())
    g, g_raw = gscores(X), gscores(Xr)
    T["g"] = g
    rows_by_play = [np.where(pid == p)[0] for p in range(nP)]

    def boot_auc(score, mask=None, B=N_BOOT):
        """AUC with an interval from resampling plays."""
        ok = np.ones(n, bool) if mask is None else mask
        pl = [r[ok[r] & (W | M)[r]] for r in rows_by_play]
        pl = [r for r in pl if len(r)]
        allr = np.concatenate(pl)
        obs = C.auc(score[allr][W[allr]], score[allr][M[allr]])
        out = []
        for _ in range(B):
            idx = np.concatenate([pl[k] for k in rng.integers(0, len(pl), len(pl))])
            w = W[idx]
            if w.sum() and (~w).sum():
                out.append(C.auc(score[idx][w], score[idx][~w]))
        return obs, float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), np.array(out), len(pl)
    A_adj, A_raw = boot_auc(g), boot_auc(g_raw)
    S_WW, S_MM, S_WM, S_OO = like(W), like(M), like(W, M), like(O)
    cl = pd.DataFrame({"women": np.bincount(lab[W], minlength=25), "men": np.bincount(lab[M], minlength=25)})
    cl["share"] = cl.women / (cl.women + cl.men)
    cl["of_women"] = cl.women / W.sum()
    base_f = float(W.sum() / (W.sum() + M.sum()))
    top5 = float(cl.of_women.sort_values(ascending=False).head(5).sum())
    top5_m = float((cl.men / M.sum()).sort_values(ascending=False).head(5).sum())
    print(f"1 AUC adj {A_adj[0]:.3f} ({A_adj[1]:.3f}-{A_adj[2]:.3f}), raw {A_raw[0]:.3f} ({A_raw[1]:.3f}-{A_raw[2]:.3f}); "
          f"likeness WW {S_WW:.4f} MM {S_MM:.4f} WM {S_WM:.4f} OO {S_OO:.4f}; women in five fullest clusters {top5:.3f}, "
          f"men {top5_m:.3f}")

    # --------------------------------------------------------- 2. narrower
    kinds = lambda m: simpson_kinds(np.bincount(lab[m], minlength=25))
    S = X @ sp["centroids"].T
    own = S[np.arange(n), lab]
    S2 = S.copy()
    S2[np.arange(n), lab] = -9
    margin = own - S2.max(1)
    lb = pd.qcut(lw, 10, labels=False)
    margin_adj = margin - pd.Series(margin).groupby(lb).transform("mean").values
    typ_adj = T.centroid_sim.values - T.centroid_sim.groupby(lb).transform("mean").values

    ti = np.where(W | M)[0]                      # the tagged parts
    Gt, Nt = G[np.ix_(ti, ti)], N0[np.ix_(ti, ti)]
    lab_t, mar_t, typ_t = lab[ti], margin_adj[ti], typ_adj[ti]

    def stats(w):
        """w: mask over the tagged parts (True = woman). The rest are men."""
        a, b = w.astype(np.float32), (~w).astype(np.float32)
        lw_, lm_ = float(a @ Gt @ a / (a @ Nt @ a)), float(b @ Gt @ b / (b @ Nt @ b))
        kw_, km_ = (simpson_kinds(np.bincount(lab_t[w], minlength=25)),
                    simpson_kinds(np.bincount(lab_t[~w], minlength=25)))
        return np.array([lw_ - lm_, kw_ - km_, mar_t[w].mean() - mar_t[~w].mean(),
                         typ_t[w].mean() - typ_t[~w].mean(), lw_, lm_])
    Wt = W[ti]
    obs2 = stats(Wt)
    grp = pd.Series(np.arange(len(ti))).groupby([pid[ti], half[ti]]).apply(lambda s: s.values).tolist()
    movable = sum(len(gp) for gp in grp if 0 < Wt[gp].sum() < len(gp))
    tagged = ti
    null2 = np.zeros((N_SHUF, 6))
    for b in range(N_SHUF):
        w = np.zeros(len(ti), bool)
        for gp in grp:
            k = int(Wt[gp].sum())
            if k:
                w[rng.choice(gp, k, replace=False)] = True
        null2[b] = stats(w)
    R2 = {name: dict(obs=float(obs2[i]), exp=float(null2[:, i].mean()), p=C.two_sided_p(obs2[i], null2[:, i]))
          for i, name in enumerate(["like", "kinds", "margin", "typ"])}
    kinds_W, kinds_M, kinds_O = kinds(W), kinds(M), kinds(O)
    print("2 narrower", {k: {a: round(b, 4) for a, b in v.items()} for k, v in R2.items()},
          f"kinds W {kinds_W:.2f} M {kinds_M:.2f} other {kinds_O:.2f}; null like W {null2[:, 4].mean():.4f} "
          f"M {null2[:, 5].mean():.4f}; tagged parts in groups where the tags can move: {movable} of {len(tagged)}")
    by_genre = []
    for gname in GENRES:
        gm = (T.gc == gname).values
        by_genre.append(dict(genre=gname, women=int((W & gm).sum()), men=int((M & gm).sum()),
                             ww=like(W & gm), mm=like(M & gm), wm=like(W & gm, M & gm),
                             kw=kinds(W & gm), km=kinds(M & gm)))
    BG = pd.DataFrame(by_genre)
    print(BG.round(4).to_string())

    # --------------------------------------------------------- 3. widening
    Wp = np.zeros((nP, n), np.float32)
    Wp[pid[W], np.where(W)[0]] = 1
    Mp = np.zeros((nP, n), np.float32)
    Mp[pid[M], np.where(M)[0]] = 1
    PW, CW = Wp @ G @ Wp.T, Wp @ N0 @ Wp.T
    PM, CM = Mp @ G @ Mp.T, Mp @ N0 @ Mp.T
    clW = np.zeros((nP, 25))
    np.add.at(clW, (pid[W], lab[W]), 1)
    clM = np.zeros((nP, 25))
    np.add.at(clM, (pid[M], lab[M]), 1)
    play_dec = pd.Series(T.dec.values).groupby(pid).first().values
    in_range = np.isin(play_dec, DECADES)
    P_idx = np.where(in_range)[0]

    def by_decade(dec_of):
        out = []
        for d in DECADES:
            a = P_idx[dec_of == d]
            ix = np.ix_(a, a)
            out.append((PW[ix].sum() / CW[ix].sum(), PM[ix].sum() / CM[ix].sum(),
                        simpson_kinds(clW[a].sum(0)), simpson_kinds(clM[a].sum(0))))
        return np.array(out)

    def slopes(v):
        x = np.arange(len(DECADES)) - (len(DECADES) - 1) / 2
        return np.array([np.polyfit(x, v[:, 0], 1)[0], np.polyfit(x, v[:, 1], 1)[0],
                         np.polyfit(x, v[:, 0] - v[:, 1], 1)[0], np.polyfit(x, v[:, 2], 1)[0],
                         np.polyfit(x, v[:, 2] - v[:, 3], 1)[0]])
    D = by_decade(play_dec[P_idx])
    obs3 = slopes(D)
    null3 = np.array([slopes(by_decade(rng.permutation(play_dec[P_idx]))) for _ in range(N_SHUF)])
    R3 = {name: dict(obs=float(obs3[i]), exp=float(null3[:, i].mean()), p=C.two_sided_p(obs3[i], null3[:, i]))
          for i, name in enumerate(["ww", "mm", "diff", "kinds", "kinds_diff"])}
    dec_tab = pd.DataFrame(D, columns=["ww", "mm", "kw", "km"], index=DECADES)
    dec_tab["plays"] = [int((play_dec[P_idx] == d).sum()) for d in DECADES]
    dec_tab["women"] = [int((W & (T.dec.values == d)).sum()) for d in DECADES]
    dec_tab["men"] = [int((M & (T.dec.values == d)).sum()) for d in DECADES]
    dec_tab["share"] = dec_tab.women / (dec_tab.women + dec_tab.men)
    dec_tab["words"] = [float(T.n_words[W & (T.dec.values == d)].sum()
                              / T.n_words[(W | M) & (T.dec.values == d)].sum()) for d in DECADES]
    dec_tab["auc"] = [C.auc(g[W & (T.dec.values == d)], g[M & (T.dec.values == d)]) for d in DECADES]
    print("3 widening", {k: {a: round(b, 5) for a, b in v.items()} for k, v in R3.items()})
    print(dec_tab.round(4).to_string())

    # -------------------------------------------------------- 4. companies
    boy = (T.boy == True).values                                    # noqa: E712
    adult = (T.boy == False).values                                 # noqa: E712
    yrs = (T.yg >= 1599).values & (T.yg <= 1613).values
    R4 = {}
    for name, extra in [("all years", np.ones(n, bool)), ("1599 to 1613", yrs)]:
        b_, a_ = boot_auc(g, boy & extra), boot_auc(g, adult & extra)
        k = min(len(b_[3]), len(a_[3]))
        dd = b_[3][:k] - a_[3][:k]
        R4[name] = dict(boy=b_[:3], adult=a_[:3], diff=b_[0] - a_[0], lo=float(np.percentile(dd, 2.5)),
                        hi=float(np.percentile(dd, 97.5)), boy_plays=b_[4], adult_plays=a_[4],
                        boy_w=int((W & boy & extra).sum()), adult_w=int((W & adult & extra).sum()),
                        boy_share=float((W & boy & extra).sum() / ((W | M) & boy & extra).sum()),
                        adult_share=float((W & adult & extra).sum() / ((W | M) & adult & extra).sum()))
    print("4 companies", {k: {a: (tuple(round(x, 3) for x in b) if isinstance(b, tuple) else round(b, 3))
                              for a, b in v.items()} for k, v in R4.items()})

    # ------------------------------------------------------------ 5. genre
    pt = pd.DataFrame({"pid": pid, "W": W, "M": M, "words": T.n_words.values, "gc": T.gc.values})
    pt = pt[pt.W | pt.M]
    pp = pt.groupby("pid").agg(tagged=("W", "size"), women=("W", "sum"), gc=("gc", "first"),
                               words=("words", "sum"))
    pp["w_words"] = pt[pt.W].groupby("pid").words.sum().reindex(pp.index).fillna(0)
    pp = pp[pp.tagged >= 4]
    pp["share"] = pp.women / pp.tagged
    pp["wshare"] = pp.w_words / pp.words
    R5 = []
    for gname in GENRES:
        gm = (T.gc == gname).values
        a = boot_auc(g, gm, B=1000)
        sub = pp[pp.gc == gname]
        bs = [sub.iloc[rng.integers(0, len(sub), len(sub))][["share", "wshare"]].mean().values for _ in range(1000)]
        bs = np.array(bs)
        R5.append(dict(genre=gname, plays=len(sub), auc=a[0], lo=a[1], hi=a[2], share=float(sub.share.mean()),
                       s_lo=float(np.percentile(bs[:, 0], 2.5)), s_hi=float(np.percentile(bs[:, 0], 97.5)),
                       wshare=float(sub.wshare.mean()), w_lo=float(np.percentile(bs[:, 1], 2.5)),
                       w_hi=float(np.percentile(bs[:, 1], 97.5)),
                       mean_w=float(T.n_words[W & gm].mean()), mean_m=float(T.n_words[M & gm].mean())))
    R5 = pd.DataFrame(R5)
    kw5 = {c: float(kruskal(*[pp[c][pp.gc == gname] for gname in GENRES]).pvalue) for c in ("share", "wshare")}
    print("5 genre\n", R5.round(3).to_string(), "\nKW", {k: round(v, 5) for k, v in kw5.items()},
          "plays with 4+ tagged parts", len(pp))

    # ================================== added after the first results
    from sklearn.cluster import KMeans
    l2 = C.c4.l2
    del G, N0, same
    rng2 = np.random.default_rng(2027)
    U = C.adjusted_unnormalised()[t.clustered.values]
    unorm = np.linalg.norm(U, axis=1)
    r_len = float(np.corrcoef(unorm, lw)[0, 1])
    order_p = np.argsort(pid, kind="stable")
    starts = np.searchsorted(pid[order_p], np.arange(nP))

    def play_sums(Z, a):
        """Per play: the sum of the rows of mask a, their number, and the sum of their squared lengths."""
        Za = np.where(a[:, None], Z, 0)[order_p]
        S_ = np.add.reduceat(Za, starts, axis=0)
        c_ = np.bincount(pid[a], minlength=nP).astype(float)
        q_ = np.bincount(pid[a], weights=(Z[a] ** 2).sum(1), minlength=nP)
        return S_.astype(np.float64), c_, q_

    def spread_of(S_, c_, q_, k=None):
        """Half the mean squared distance over ordered pairs of parts from different plays
        (play p counted k[p] times)."""
        k = np.ones(nP) if k is None else k
        s = (k[:, None] * S_).sum(0)
        cross = s @ s - ((k ** 2) * (S_ ** 2).sum(1)).sum()
        Ctot = (k * c_).sum()
        pairs = Ctot ** 2 - ((k * c_) ** 2).sum()
        return float(((k * q_ * (Ctot - k * c_)).sum() - cross) / pairs)

    # (b) what likeness measures: the distance of a group's average from the centre
    dist_W, dist_M = float(np.sqrt(S_WW)), float(np.sqrt(S_MM))
    dist_WM = float(np.sqrt(S_WW + S_MM - 2 * S_WM))
    half_like = (S_WW + S_MM - 2 * S_WM) / 4          # likeness of either group with the centre halfway
    half_cross = -half_like                           # and between a woman's part and a man's
    print(f"added b: average woman's part {dist_W:.3f} from the centre, average man's part {dist_M:.3f}; "
          f"apart {dist_WM:.3f}; likeness with the centre halfway {half_like:.4f} for both")

    # (c) spread around the own average, before the last normalisation
    SW_u, SM_u, SO_u = play_sums(U, W), play_sums(U, M), play_sums(U, O)
    spread = {g_: spread_of(*S_) for g_, S_ in (("W", SW_u), ("M", SM_u), ("O", SO_u))}
    boot_ratio = np.array([[spread_of(*SW_u, k) / spread_of(*SM_u, k), spread_of(*SW_u, k) / spread_of(*SO_u, k)]
                           for k in (np.bincount(rng2.integers(0, nP, nP), minlength=nP).astype(float)
                                     for _ in range(N_BOOT))])
    ratio_u = (spread["W"] / spread["M"], spread["W"] / spread["O"])
    ratio_ci = [(float(np.percentile(boot_ratio[:, j], 2.5)), float(np.percentile(boot_ratio[:, j], 97.5))) for j in (0, 1)]
    third = pd.qcut(lw, 3, labels=False)
    thirds = []
    for k3 in range(3):
        a3 = third == k3
        sw3, sm3, so3 = play_sums(U, W & a3), play_sums(U, M & a3), play_sums(U, O & a3)
        bt = np.array([[spread_of(*sw3, k) / spread_of(*sm3, k), spread_of(*sw3, k) / spread_of(*so3, k)]
                       for k in (np.bincount(rng2.integers(0, nP, nP), minlength=nP).astype(float) for _ in range(1000))])
        thirds.append(dict(third=k3, lo=int(T.n_words[a3].min()), hi=int(T.n_words[a3].max()),
                           women=int((W & a3).sum()), men=int((M & a3).sum()),
                           sw=spread_of(*sw3), sm=spread_of(*sm3), so=spread_of(*so3),
                           r_lo=float(np.percentile(bt[:, 0], 2.5)), r_hi=float(np.percentile(bt[:, 0], 97.5)),
                           ro_lo=float(np.percentile(bt[:, 1], 2.5)), ro_hi=float(np.percentile(bt[:, 1], 97.5))))
    TH = pd.DataFrame(thirds)
    print(f"added c: spread W {spread['W']:.4f} M {spread['M']:.4f} O {spread['O']:.4f}; ratio W/M {ratio_u[0]:.3f} "
          f"({ratio_ci[0][0]:.3f}-{ratio_ci[0][1]:.3f}), W/other {ratio_u[1]:.3f} ({ratio_ci[1][0]:.3f}-{ratio_ci[1][1]:.3f}); "
          f"length of the centred vector against log words r = {r_len:.3f}")
    print(TH.round(4).to_string())

    # (d) independent directions of difference, at equal numbers
    def directions(R):
        R = R - R.mean(0)
        Gm_ = R @ R.T
        return float(np.trace(Gm_) ** 2 / (Gm_ ** 2).sum())
    wi, mi, oi = np.where(W)[0], np.where(M)[0], np.where(O)[0]
    dir_W = directions(X[wi])
    dir_M = np.array([directions(X[rng2.choice(mi, len(wi), replace=False)]) for _ in range(N_SAMPLES)])
    dir_O = np.array([directions(X[rng2.choice(oi, len(wi), replace=False)]) for _ in range(N_SAMPLES)])
    print(f"added d: directions women {dir_W:.1f}; men {dir_M.mean():.1f} ({dir_M.min():.1f} to {dir_M.max():.1f}); "
          f"other {dir_O.mean():.1f} ({dir_O.min():.1f} to {dir_O.max():.1f})")

    # (a) equal numbers: clusters drawn again from samples
    ti_all = np.where(W | M)[0]

    def sample_fit(ia, ib, move=True, keep=False):
        idx = np.concatenate([ia, ib])
        c = X[idx].mean(0) if move else 0.0
        km = KMeans(n_clusters=25, n_init=3, random_state=int(rng2.integers(1 << 30))).fit(l2(X[idx] - c))
        l_ = km.labels_
        res = (simpson_kinds(np.bincount(l_[:len(ia)], minlength=25)), simpson_kinds(np.bincount(l_[len(ia):], minlength=25)))
        if keep:                      # labels of every tagged part in this partition
            return res + (km.predict(l2(X[ti_all] - c)),)
        return res
    EQ, parts = {}, []
    for nm_, b_idx in (("M", mi), ("O", oi)):
        r_mv, r_no = [], []
        for _ in range(N_SAMPLES):
            f = sample_fit(wi, rng2.choice(b_idx, len(wi), replace=False), keep=(nm_ == "M"))
            r_mv.append(f[:2])
            if nm_ == "M":
                parts.append(f[2])
            r_no.append(sample_fit(wi, rng2.choice(b_idx, len(wi), replace=False), move=False))
        r_mv, r_no = np.array(r_mv), np.array(r_no)
        EQ[nm_] = dict(w=float(r_mv[:, 0].mean()), b=float(r_mv[:, 1].mean()),
                       diff=float((r_mv[:, 0] - r_mv[:, 1]).mean()),
                       lo=float((r_mv[:, 0] - r_mv[:, 1]).min()), hi=float((r_mv[:, 0] - r_mv[:, 1]).max()),
                       w_more=int((r_mv[:, 0] > r_mv[:, 1]).sum()),
                       w0=float(r_no[:, 0].mean()), b0=float(r_no[:, 1].mean()),
                       lo0=float((r_no[:, 0] - r_no[:, 1]).min()), hi0=float((r_no[:, 0] - r_no[:, 1]).max()),
                       w0_more=int((r_no[:, 0] > r_no[:, 1]).sum()))
    sweep = []
    for q in SHARES:
        na = int(round(SWEEP_N * q))
        r_ = np.array([sample_fit(rng2.choice(wi, na, replace=False), rng2.choice(mi, SWEEP_N - na, replace=False))
                       for _ in range(N_SWEEP)])
        sweep.append(dict(share=q, w=float(r_[:, 0].mean()), m=float(r_[:, 1].mean()),
                          w_more=int((r_[:, 0] > r_[:, 1]).sum())))
    SWP = pd.DataFrame(sweep)
    print("added a: equal numbers", {k_: {a_: round(b_, 2) for a_, b_ in v.items()} for k_, v in EQ.items()})
    print(SWP.round(2).to_string())

    # (e) widening and genre again: kinds counted in the equal-number partitions, and the spread
    parts = np.array(parts)                                  # [samples, tagged parts]
    Wt_, pid_t = W[ti_all], pid[ti_all]
    cW = np.zeros((nP, N_SAMPLES, 25))
    cM = np.zeros((nP, N_SAMPLES, 25))
    for s_ in range(N_SAMPLES):
        np.add.at(cW[:, s_], (pid_t[Wt_], parts[s_][Wt_]), 1)
        np.add.at(cM[:, s_], (pid_t[~Wt_], parts[s_][~Wt_]), 1)

    def kinds_rows(cnt):
        """cnt: [groups, samples, 25] counts -> kinds per group, averaged over the samples."""
        n_ = cnt.sum(-1)
        return (n_ * (n_ - 1) / (cnt * (cnt - 1)).sum(-1)).mean(-1)

    def kinds_pair(sel, k=None):
        """Kinds of women's and of men's parts in the plays of mask sel (play p counted k[p] times)."""
        k = sel.astype(float) if k is None else k * sel
        return (float(kinds_rows(np.einsum("p,psk->sk", k, cW)[None])[0]),
                float(kinds_rows(np.einsum("p,psk->sk", k, cM)[None])[0]))

    FK = kinds_pair(np.ones(nP, bool))
    play_gc = pd.Series(T.gc.values).groupby(pid).first().values
    IG = []
    for gname in GENRES:                    # also: equal numbers inside the genre, 10 clusters
        gm = (T.gc == gname).values
        wg, mg = np.where(W & gm)[0], np.where(M & gm)[0]
        n_ = min(len(wg), len(mg))
        r_ = []
        for _ in range(N_SAMPLES):
            idx = np.concatenate([rng2.choice(wg, n_, replace=False), rng2.choice(mg, n_, replace=False)])
            l_ = KMeans(n_clusters=10, n_init=3, random_state=int(rng2.integers(1 << 30))).fit_predict(
                l2(X[idx] - X[idx].mean(0)))
            r_.append((simpson_kinds(np.bincount(l_[:n_], minlength=10)), simpson_kinds(np.bincount(l_[n_:], minlength=10))))
        r_ = np.array(r_)
        fk = kinds_pair(play_gc == gname)
        IG.append(dict(genre=gname, n=n_, fw=fk[0], fm=fk[1], w=float(r_[:, 0].mean()), m=float(r_[:, 1].mean()),
                       w_more=int((r_[:, 0] > r_[:, 1]).sum()),
                       ratio=spread_of(*play_sums(U, W & gm)) / spread_of(*play_sums(U, M & gm))))
    IG = pd.DataFrame(IG)
    print("added e: kinds in the equal-number partitions, all tagged parts: women %.2f men %.2f" % FK)
    print(IG.round(3).to_string())

    PWu, PMu = SW_u[0] @ SW_u[0].T, SM_u[0] @ SM_u[0].T

    def spread_set(Pm, c_, q_, a):
        ix = np.ix_(a, a)
        cross = Pm[ix].sum() - np.trace(Pm[ix])
        Ctot = c_[a].sum()
        return ((q_[a] * (Ctot - c_[a])).sum() - cross) / (Ctot ** 2 - (c_[a] ** 2).sum())

    def fair_by_decade(dec_of):
        Dm = (dec_of[None, :] == np.array(DECADES)[:, None]).astype(float)        # [decades, plays in range]
        kw_ = kinds_rows(np.einsum("dp,psk->dsk", Dm, cW[P_idx]))
        km_ = kinds_rows(np.einsum("dp,psk->dsk", Dm, cM[P_idx]))
        sw_ = np.array([spread_set(PWu, SW_u[1], SW_u[2], P_idx[dec_of == d]) for d in DECADES])
        sm_ = np.array([spread_set(PMu, SM_u[1], SM_u[2], P_idx[dec_of == d]) for d in DECADES])
        return kw_, km_, sw_, sm_

    def fair_slopes(kw_, km_, sw_, sm_):
        x = np.arange(len(DECADES)) - (len(DECADES) - 1) / 2
        return np.array([np.polyfit(x, kw_, 1)[0], np.polyfit(x, km_, 1)[0], np.polyfit(x, kw_ - km_, 1)[0],
                         np.polyfit(x, sw_ / sm_, 1)[0]])
    fair_dec = fair_by_decade(play_dec[P_idx])
    obs3f = fair_slopes(*fair_dec)
    null3f = np.array([fair_slopes(*fair_by_decade(rng2.permutation(play_dec[P_idx]))) for _ in range(N_SHUF)])
    R3F = {name: dict(obs=float(obs3f[i]), exp=float(null3f[:, i].mean()), p=C.two_sided_p(obs3f[i], null3f[:, i]))
           for i, name in enumerate(["kw", "km", "diff", "ratio"])}
    dec_tab["fkw"], dec_tab["fkm"], dec_tab["sw"], dec_tab["sm"] = fair_dec
    print("added e: widening again", {k_: {a_: round(b_, 4) for a_, b_ in v.items()} for k_, v in R3F.items()})
    print(dec_tab[["fkw", "fkm", "sw", "sm"]].round(4).to_string())

    # Added on 8 December 2026, with the corrected catalogue records (not fixed in advance). The counts of kinds in
    # the equal-number partitions rest on N_SAMPLES random sets of clusters. The test of widening is run again with
    # other draws of the sets. Each draw has a generator of its own, so no other figure of the page depends on it.
    def widen_other(seed):
        r_ = np.random.default_rng(seed)
        cw_, cm_ = np.zeros((nP, N_SAMPLES, 25)), np.zeros((nP, N_SAMPLES, 25))
        for s_ in range(N_SAMPLES):
            idx = np.concatenate([wi, r_.choice(mi, len(wi), replace=False)])
            c = X[idx].mean(0)
            fit_ = KMeans(n_clusters=25, n_init=3, random_state=int(r_.integers(1 << 30))).fit(l2(X[idx] - c))
            lab_ = fit_.predict(l2(X[ti_all] - c))
            np.add.at(cw_[:, s_], (pid_t[Wt_], lab_[Wt_]), 1)
            np.add.at(cm_[:, s_], (pid_t[~Wt_], lab_[~Wt_]), 1)

        def sl(dec_of):
            Dm = (dec_of[None, :] == np.array(DECADES)[:, None]).astype(float)
            kw_ = kinds_rows(np.einsum("dp,psk->dsk", Dm, cw_[P_idx]))
            km_ = kinds_rows(np.einsum("dp,psk->dsk", Dm, cm_[P_idx]))
            x = np.arange(len(DECADES)) - (len(DECADES) - 1) / 2
            return np.array([np.polyfit(x, kw_, 1)[0], np.polyfit(x, km_, 1)[0], np.polyfit(x, kw_ - km_, 1)[0]])
        obs_ = sl(play_dec[P_idx])
        null_ = np.array([sl(r_.permutation(play_dec[P_idx])) for _ in range(N_SHUF)])
        return {k_: dict(obs=float(obs_[i]), p=C.two_sided_p(obs_[i], null_[:, i])) for i, k_ in enumerate(["kw", "km", "diff"])}
    OTHER = [widen_other(seed) for seed in OTHER_SEEDS]
    print("added 8 December 2026: widening with other draws of the sets (observed, p)")
    for seed, o in zip(OTHER_SEEDS, OTHER):
        print(f"   draw {seed}: " + "; ".join(f"{k_} {v['obs']:+.3f} p {v['p']:.4f}" for k_, v in o.items()))
    if as_first_joined:
        print("--as-first-joined: the table without the corrected catalogue records; nothing is written.")
        return

    # (f) women's share of a play's parts, by company type and by genre, on two bases
    allp = pd.DataFrame({"pid": pid, "words": T.n_words.values}).groupby("pid").agg(n_all=("words", "size"),
                                                                                   words_all=("words", "sum"))
    pp2 = pp.join(allp)
    pp2["share_all"] = pp2.women / pp2.n_all                # women's tagged parts among all clustered parts
    pp2["wshare_all"] = pp2.w_words / pp2.words_all
    first = lambda col: pd.Series(col).groupby(pid).first().reindex(pp2.index).values
    pp2["boy"], pp2["yg"] = first(T.boy.values), first(T.yg.values)
    COLS = ["share", "wshare", "share_all", "wshare_all"]
    R6c = {}
    for name, sel in [("all years", pp2.boy.notna()),
                      ("1599 to 1613", pp2.boy.notna() & (pp2.yg >= 1599) & (pp2.yg <= 1613)),
                      ("comedies, 1599 to 1613", pp2.boy.notna() & (pp2.yg >= 1599) & (pp2.yg <= 1613) & (pp2.gc == "Comedy"))]:
        b_, a_ = pp2[sel & (pp2.boy == True)], pp2[sel & (pp2.boy == False)]          # noqa: E712
        bs = np.array([b_[COLS].values[rng2.integers(0, len(b_), len(b_))].mean(0) -
                       a_[COLS].values[rng2.integers(0, len(a_), len(a_))].mean(0) for _ in range(2000)])
        R6c[name] = dict(boy_n=len(b_), adult_n=len(a_),
                         **{c_: dict(boy=float(b_[c_].mean()), adult=float(a_[c_].mean()),
                                     diff=float(b_[c_].mean() - a_[c_].mean()),
                                     lo=float(np.percentile(bs[:, j], 2.5)), hi=float(np.percentile(bs[:, j], 97.5)))
                            for j, c_ in enumerate(COLS)})
    for k_, v in R6c.items():
        print("added f:", k_, v["boy_n"], v["adult_n"], {c_: {a_: round(b_, 3) for a_, b_ in v[c_].items()} for c_ in COLS})
    G5 = []
    for gname in GENRES:
        sub = pp2[pp2.gc == gname]
        bs = np.array([sub[["share_all", "wshare_all"]].values[rng2.integers(0, len(sub), len(sub))].mean(0)
                       for _ in range(1000)])
        G5.append(dict(genre=gname, share_all=float(sub.share_all.mean()), sa_lo=float(np.percentile(bs[:, 0], 2.5)),
                       sa_hi=float(np.percentile(bs[:, 0], 97.5)), wshare_all=float(sub.wshare_all.mean()),
                       wa_lo=float(np.percentile(bs[:, 1], 2.5)), wa_hi=float(np.percentile(bs[:, 1], 97.5))))
    G5 = pd.DataFrame(G5)
    kw5a = {c_: float(kruskal(*[pp2[c_][pp2.gc == gname] for gname in GENRES]).pvalue) for c_ in ("share_all", "wshare_all")}
    print(G5.round(3).to_string(), "\nKW all-parts base", {k_: round(v, 5) for k_, v in kw5a.items()})

    out = cl.copy()
    out.insert(0, "cluster_name", [names[k] for k in range(25)])
    out.index.name = "cluster"
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(4).to_csv(C.OUT_DIR / "rq27_female_roles.csv")

    # ------------------------------------------------------------------ page
    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ").lower() in docs_text(cid).lower(), f"quotation not in corpus text: {cid}"
        return text
    q_gert = quote("A18407::GERTRUDE", "yet I must be a Lady: and I praise God my mother must call me Medam")
    q_kath = quote("A11954.24::KATHERINE", "Sir, I am about to weep; but thinking that / We are a Queen (or long have dreamed so) "
                   "certain / The daughter of a King, my drops of tears, / I'll turn to sparks of fire.")
    q_cleo = quote("A11954.35::CLEOPATRA", "Give me my Robe, put on my Crown, I have / Immortal longings in me.")
    q_maria = quote("A11954.13::MARIA", "My purpose is indeed a horse of that colour.")
    q_val = quote("A11954.2::VALENTINE", "To die, is to be banished from my self, / And Silvia is my self: banished from her / Is self from self.")
    q_gond = quote("A06458::GONDARINO", "Was there ever any man that hated his wife after death but I? and for her sake all "
                   "women, women that were created only for the preservation of little dogs.")
    EX_W = ["A18407::GERTRUDE", "A18403::TAMYRA", "A11954.24::KATHERINE", "A11954.10::ROSALIND", "A11954.15::CONSTANCE",
            "A11954.26::VOLUMNIA", "A11954.13::VIOLA", "A11954.31::LADY MACBETH", "A68727::PORTIA", "A11954.20::JOAN",
            "A11954.35::CLEOPATRA", "A12017::TAMORA", "A04633.1::URSULA", "A20098::DOLL", "A12969::CHAT",
            "A11954.13::MARIA", "A04896::PONERIA"]
    EX_M = ["A20083::HAMMON", "A06458::GONDARINO", "A06289::AMINTOR", "A11954.2::VALENTINE"]
    row_of = {c: i for i, c in enumerate(T.character_id.values)}
    assert all(T.gender[row_of[c]] == "female" for c in EX_W) and all(T.gender[row_of[c]] == "male" for c in EX_M)
    ex_rows = [(C.who(t, c), "woman's" if c in EX_W else "man's", sgn(g[row_of[c]], 2), clink(names, int(lab[row_of[c]])))
               for c in sorted(EX_W + EX_M, key=lambda c: -g[row_of[c]])]
    below_w, above_m = float((g[W] < 0.5).mean()), float((g[M] > 0.5).mean())

    pct = lambda v, d=0: f"{v * 100:.{d}f}%"
    ci = lambda lo, hi, d=3: f"{lo:.{d}f} to {hi:.{d}f}"
    pts = lambda v: sgn(v * 100, 1)
    cl_top = cl.sort_values("of_women", ascending=False)
    top_rows = [(clink(names, int(k)), int(r.women), int(r.men), pct(r.share), pct(r.of_women, 1), pct(r.men / M.sum(), 1))
                for k, r in cl_top.head(6).iterrows()]
    low_k = int(cl.share.idxmin())
    top5_names = ", ".join(clink(names, int(k)) for k in cl_top.index[:5])
    k_hi = [int(k) for k in cl.share.sort_values(ascending=False).index[:3]]

    fig_sweep = C.line_svg({"women's parts": ([int(q * 100) for q in SWP.share], list(SWP.w)),
                            "men's parts": ([int(q * 100) for q in SWP.share], list(SWP.m))},
                           ylab="kinds filled, of 25", xlab="women's parts in the sample (%)", fmt="{:.1f}")
    fig_dec = C.line_svg({"women's parts": (DECADES, list(dec_tab.fkw)), "men's parts": (DECADES, list(dec_tab.fkm))},
                         ylab="kinds filled, of 25 (clusters drawn from equal numbers)",
                         xlab="decade of first performance", fmt="{:.1f}")
    a_lab = ["All tagged parts", "Boy companies", "Adult companies", "Boy companies, 1599 to 1613",
             "Adult companies, 1599 to 1613"] + list(R5.genre)
    a_val = [A_adj[0], R4["all years"]["boy"][0], R4["all years"]["adult"][0], R4["1599 to 1613"]["boy"][0],
             R4["1599 to 1613"]["adult"][0]] + list(R5.auc)
    a_lo = [A_adj[1], R4["all years"]["boy"][1], R4["all years"]["adult"][1], R4["1599 to 1613"]["boy"][1],
            R4["1599 to 1613"]["adult"][1]] + list(R5.lo)
    a_hi = [A_adj[2], R4["all years"]["boy"][2], R4["all years"]["adult"][2], R4["1599 to 1613"]["boy"][2],
            R4["1599 to 1613"]["adult"][2]] + list(R5.hi)
    fig_auc = C.interval_svg(a_lab, a_val, a_lo, a_hi, fmt="{:.2f}", ref=0.5, ref_label="no better than chance (0.5)",
                             marks={0}, left=190)

    eqM, eqO = EQ["M"], EQ["O"]
    alike_rows = [
        ("Kinds, in the site's 25 clusters", f"{kinds_W:.1f}", f"{kinds_M:.1f}", f"{kinds_O:.1f}"),
        (f"Kinds, clusters drawn from equal numbers, centre moved (mean of {N_SAMPLES} samples)",
         f"{eqM['w']:.1f}", f"{eqM['b']:.1f}", f"{eqO['b']:.1f} (women's {eqO['w']:.1f})"),
        ("The same, centre left where the site has it", f"{eqM['w0']:.1f}", f"{eqM['b0']:.1f}",
         f"{eqO['b0']:.1f} (women's {eqO['w0']:.1f})"),
        ("Spread around the group's own average", f"{spread['W']:.3f}", f"{spread['M']:.3f}", f"{spread['O']:.3f}"),
        (f"Independent directions of difference among {W.sum()} parts", f"{dir_W:.0f}",
         f"{dir_M.mean():.0f} ({dir_M.min():.0f} to {dir_M.max():.0f})", f"{dir_O.mean():.0f} ({dir_O.min():.0f} to {dir_O.max():.0f})"),
    ]
    th_rows = [(f"{r.lo:,} to {r.hi:,} words", int(r.women), int(r.men), f"{r.sw:.3f}", f"{r.sm:.3f}",
                f"{r.sw / r.sm:.2f} ({r.r_lo:.2f} to {r.r_hi:.2f})", f"{r.sw / r.so:.2f} ({r.ro_lo:.2f} to {r.ro_hi:.2f})")
               for r in TH.itertuples()]
    sweep_rows = [(pct(r.share), f"{r.w:.1f}", f"{r.m:.1f}", f"{r.w_more} of {N_SWEEP}") for r in SWP.itertuples()]
    bg_rows = [(r.genre, int(r.women), int(r.men), f"{r.ww:.3f}", f"{r.mm:.3f}", f"{r.kw:.1f}", f"{r.km:.1f}",
                f"{i.w:.1f}", f"{i.m:.1f}", f"{i.w_more} of {N_SAMPLES}", f"{i.ratio:.2f}")
               for r, i in zip(BG.itertuples(), IG.itertuples())]
    dec_rows = [(f"{d}s", int(r.plays), int(r.women), int(r.men), f"{r.ww:.3f}", f"{r.mm:.3f}", f"{r.kw:.1f}", f"{r.km:.1f}",
                 f"{r.fkw:.1f}", f"{r.fkm:.1f}", f"{r.sw / r.sm:.2f}", f"{r.auc:.2f}") for d, r in dec_tab.iterrows()]
    slope_rows = [
        ("Likeness among women's parts", sgn(R3["ww"]["obs"], 4), sgn(R3["ww"]["exp"], 4), pv(R3["ww"]["p"]), "fixed"),
        ("Likeness among men's parts", sgn(R3["mm"]["obs"], 4), sgn(R3["mm"]["exp"], 4), pv(R3["mm"]["p"]), "fixed"),
        ("Likeness, women's minus men's", sgn(R3["diff"]["obs"], 4), sgn(R3["diff"]["exp"], 4), pv(R3["diff"]["p"]), "fixed"),
        ("Kinds of women's parts, site clusters", sgn(R3["kinds"]["obs"], 2), sgn(R3["kinds"]["exp"], 2), pv(R3["kinds"]["p"]), "fixed"),
        ("Kinds, women's minus men's, site clusters", sgn(R3["kinds_diff"]["obs"], 2), sgn(R3["kinds_diff"]["exp"], 2),
         pv(R3["kinds_diff"]["p"]), "fixed"),
        ("Kinds of women's parts, clusters from equal numbers", sgn(R3F["kw"]["obs"], 2), sgn(R3F["kw"]["exp"], 2),
         pv(R3F["kw"]["p"]), "added"),
        ("Kinds of men's parts, clusters from equal numbers", sgn(R3F["km"]["obs"], 2), sgn(R3F["km"]["exp"], 2),
         pv(R3F["km"]["p"]), "added"),
        ("Kinds, women's minus men's, clusters from equal numbers", sgn(R3F["diff"]["obs"], 2), sgn(R3F["diff"]["exp"], 2),
         pv(R3F["diff"]["p"]), "added"),
        ("Spread of women's parts over spread of men's", sgn(R3F["ratio"]["obs"], 3), sgn(R3F["ratio"]["exp"], 3),
         pv(R3F["ratio"]["p"]), "added"),
    ]

    def co_row(name):
        r, c = R4[name], R6c[name]
        return (name, f"{r['boy_plays']} / {r['adult_plays']}", f"{r['boy'][0]:.2f} ({ci(r['boy'][1], r['boy'][2], 2)})",
                f"{r['adult'][0]:.2f} ({ci(r['adult'][1], r['adult'][2], 2)})",
                f"{sgn(r['diff'], 2)} ({sgn(r['lo'], 2)} to {sgn(r['hi'], 2)})")
    co_rows = [co_row("all years"), co_row("1599 to 1613")]

    def sh_row(name, col, label):
        c = R6c[name]
        v = c[col]
        return (name, label, f"{c['boy_n']} / {c['adult_n']}", pct(v["boy"], 1), pct(v["adult"], 1),
                f"{pts(v['diff'])} ({pts(v['lo'])} to {pts(v['hi'])})")
    sh_rows = [sh_row(nm_, col, lab_) for nm_ in R6c for col, lab_ in
               (("share", "of the tagged parts"), ("share_all", "of all parts"), ("wshare_all", "of all words"))]
    ge_rows = [(r.genre, int(r.plays), f"{r.auc:.2f} ({ci(r.lo, r.hi, 2)})", f"{pct(r.share, 1)} ({pct(r.s_lo, 1)} to {pct(r.s_hi, 1)})",
                f"{pct(r.wshare, 1)} ({pct(r.w_lo, 1)} to {pct(r.w_hi, 1)})",
                f"{pct(a.share_all, 1)} ({pct(a.sa_lo, 1)} to {pct(a.sa_hi, 1)})",
                f"{pct(a.wshare_all, 1)} ({pct(a.wa_lo, 1)} to {pct(a.wa_hi, 1)})",
                f"{r.mean_w:,.0f} / {r.mean_m:,.0f}") for r, a in zip(R5.itertuples(), G5.itertuples())]
    y13 = R6c["1599 to 1613"]
    cross = SWP[(SWP.w > SWP.m)].share.min()
    g5 = G5.set_index("genre")
    r5 = R5.set_index("genre")

    # the wording below is written for these outcomes
    assert A_adj[1] > 0.7 and A_raw[1] > 0.7, "wording: a region of their own"
    assert R2["like"]["p"] < 0.01 and R2["kinds"]["p"] < 0.01 and kinds_W < kinds_M - 5, "wording: the fixed tests"
    assert abs(eqM["diff"]) < 1.5 and abs(eqM["w0"] - eqM["b0"]) < 2 and abs(eqO["diff"]) < 1.5, "wording: equal numbers"
    assert SWP.w.iloc[0] < SWP.m.iloc[0] - 3 and SWP.w.iloc[-1] > SWP.m.iloc[-1] + 3, "wording: the sweep"
    assert all(0.94 < r.r_lo < 1 < r.r_hi < 1.09 for r in TH.itertuples()), "wording: spread inside thirds"
    assert abs(dir_W - dir_M.mean()) < 3 and dir_M.min() < dir_W < dir_M.max(), "wording: directions"
    # Widening. The two tests of women's parts that were fixed in advance, and every test of the difference between
    # women's and men's parts, are far from the 5% line. (With the catalogue records as first joined the likeness
    # among men's parts had p = 0.069; with the corrected records of 8 December 2026 it has p = 0.043.) One count
    # added after the first results is near the line with the corrected records: the kinds of women's parts in the
    # equal-number partitions (as first joined: +0.37 per decade, p = 0.270). The kinds of men's parts rise as well.
    assert all(R3[k_]["p"] > 0.5 for k_ in ("ww", "diff", "kinds", "kinds_diff")), "wording: the tests fixed in advance"
    assert R3F["diff"]["p"] > 0.3 and all(o["diff"]["p"] > 0.3 for o in OTHER) and R3F["ratio"]["p"] > 0.05, "wording: the difference"
    kw_obs, kw_p = [o["kw"]["obs"] for o in OTHER], [o["kw"]["p"] for o in OTHER]
    km_obs, km_p = [o["km"]["obs"] for o in OTHER], [o["km"]["p"] for o in OTHER]
    assert 0.05 < R3F["kw"]["p"] < 0.10 and R3F["kw"]["obs"] > 0.3 and min(kw_obs) > 0.3, "wording: near the line, a rise in every draw"
    assert 0.02 < min(kw_p) and max(kw_p) < 0.25 and 0 < sum(v < 0.05 for v in kw_p) < len(kw_p) / 2, "wording: p on both sides of 0.05"
    assert R3F["km"]["p"] < 0.02 and min(km_obs) > 0.25 and sum(v < 0.05 for v in km_p) > len(km_p) / 2, "wording: men's parts rise as well"
    assert abs(np.mean(kw_obs + [R3F["kw"]["obs"]]) - 0.5) < 0.15 and abs(np.mean(km_obs + [R3F["km"]["obs"]]) - 0.5) < 0.15, "wording: about half a kind"
    assert 0.03 < R3["mm"]["p"] < 0.05 and R3["mm"]["obs"] < 0, "wording: men's parts"
    n_oth = len(OTHER)
    oth_word = {8: "eight", 10: "ten", 12: "twelve", 20: "twenty"}[n_oth]
    span = lambda v, f: f"{f(min(v))} to {f(max(v))}"
    other_rows = [(lab_, sgn(R3F[k_]["obs"], 2), pv(R3F[k_]["p"]), span([o[k_]["obs"] for o in OTHER], lambda x: sgn(x, 2)),
                   span([o[k_]["p"] for o in OTHER], lambda x: f"{x:.3f}"),
                   f"{sum(o[k_]['p'] < 0.05 for o in OTHER)} of {n_oth}")
                  for k_, lab_ in (("kw", "Kinds of women's parts, clusters from equal numbers"),
                                   ("km", "Kinds of men's parts, clusters from equal numbers"),
                                   ("diff", "Kinds, women's minus men's, clusters from equal numbers"))]
    kw_span, kw_pspan = span(kw_obs, lambda x: sgn(x, 2)), span(kw_p, lambda x: f"{x:.2f}")
    kw_below, km_below = sum(v < 0.05 for v in kw_p), sum(v < 0.05 for v in km_p)
    assert round(R3["mm"]["p"], 3) == 0.043, "the note at the top of the page names this figure"
    assert (int(W.sum()), int(M.sum())) == (993, 2235), "the note at the top of the page: 72 more tagged parts than 969 and 2,187"
    assert all(R4[k_]["lo"] < 0 < R4[k_]["hi"] for k_ in R4), "wording: companies, manner"
    assert all(R6c[k_]["share"]["lo"] > 0 and R6c[k_]["share_all"]["lo"] > 0 for k_ in R6c), "wording: companies, number"
    assert R2["margin"]["p"] > 0.05, "wording: margin"
    assert g5.wshare_all["Tragicomedy"] > g5.wshare_all[["Comedy", "Tragedy"]].max() > g5.wshare_all["History"], "wording: genre"
    assert abs(g5.wshare_all["Tragedy"] - g5.wshare_all["Comedy"]) < 0.02, "wording: tragedy and comedy"

    body = f"""
<div class="finding"><b>Finding.</b> Women's parts form a region of their own, and it is not a
narrower one. A direction in the speech space tells a woman's part from a man's
{pct(A_adj[0])} of the time (95% interval {pct(A_adj[1])} to {pct(A_adj[2])}). On the site
women's parts look confined: they fill the equivalent of {kinds_W:.0f} of the 25 clusters and
men's parts {kinds_M:.0f}, and five clusters hold {pct(top5)} of them. That appearance comes
from their number. About four parts in five are men's, so the clusters and the centre of the
space are set mostly by men's parts. When the clusters are drawn again from equal numbers of
women's and men's parts, women's parts fill {eqM['w']:.1f} kinds and men's {eqM['b']:.1f}, and
when women's parts are made the larger group it is the men's parts that look confined.
Measured around its own average, the women's region is as wide as the men's. The two tests
fixed in advance show no widening between the 1580s and the 1630s. A count added afterwards, in
clusters drawn from equal numbers, rises a little for women's and for men's parts alike; for
women's parts the rise is near the 5% line and is not secure (p {pf(R3F['kw']['p'])}; from
{min(kw_p):.2f} to {max(kw_p):.2f} in {oth_word} other random draws). The difference in manner
between women's and men's parts is the same in plays of the boy companies and of the adult
companies. A check added afterwards
finds a difference in number: in 1599 to 1613 a play of the boy companies gives women
{pct(y13['share']['boy'])} of its tagged parts, and a play of the adult companies
{pct(y13['share']['adult'])}.</div>
{C.records_note(f"""Seventy-two more parts have a gender tag: {W.sum()} women's parts, where the first
version of this page had 969, and {M.sum():,} men's parts for 2,187. Most figures moved a little. Two results on
widening moved further (part 4, "Widening across the period?"). One test fixed in advance crossed the 5% line: the
fall in the likeness among men's parts across the decades has p {pf(R3['mm']['p'])}, where it had p = 0.069. It is a
test of men's parts. One count added after the first results came near that line: the kinds of women's parts in the
clusters drawn from equal numbers rise by {sgn(R3F['kw']['obs'], 2)} per decade, p {pf(R3F['kw']['p'])}, where the
page had +0.37, p = 0.270. That count rests on {N_SAMPLES} random sets of clusters, so the test was run again with
{oth_word} other draws of the sets (added on this date, not fixed in advance): the rise runs from {kw_span} and p
from {kw_pspan}. The same count rises for men's parts, and the difference between women's and men's parts stays far
from the line. The two tests of the women's region that were fixed in advance stay far from it as well (p
{pf(R3['ww']['p'])} and p {pf(R3['kinds']['p'])}). The finding said "Nothing widens between the 1580s and the 1630s";
it now says that the tests fixed in advance show no widening and that the added count is near the line.
In the finding, the clusters drawn again from equal numbers give 20.8 kinds for women's parts and 20.8 for men's
(20.9 and 20.4 before); these come from random draws of parts.
The sample of 200 tags in part 3 was drawn and read before the correction. All 73 gender tags that the corrected role
lists give were read since: 70 are right and 3 are wrong (a chorus tagged as a man, a captain and an apothecary
tagged as women; in each the scanned role list runs on into the next line). They are left as the rule gives them.
The reading of the claim that the region widens now carries this lead (part 8). The readings of the other three
claims and the rating did not change.""", now=("women's parts fill 20.8 kinds and men's 20.8",
                                              "the rise is near the 5% line and is not secure",
                                              f"per decade (p {pf(R3F['kw']['p'])})".replace("&lt;", "<")))}

<h2>1. Question and claim</h2>
<p><b>RQ27 (status OPEN):</b> "Do female roles occupy distinct regions, and does the female
repertoire diversify? Given the boy-actor constraint, is the female-character space narrower,
and does it widen across the period? Requires gender tags (speaker maps / DraCor-style
metadata)."</p>
<p><b>Claims tested.</b> (a) Women's parts occupy a region of their own. Counts for it: a
direction in the space that tells women's parts from men's well above chance. (b) The region
is narrower than the region of men's parts. Counts for it: women's parts more alike, or spread
over fewer kinds, than men's, by a measure that treats the two groups alike. (c) The region
widens across the period. Counts for it: a rise from the 1580s to the 1630s in the variety of
women's parts, beyond what a shuffle of plays among decades gives. (d) The limit set by boy
actors. All women's parts were played by boys, in every company, so the corpus has no group
without the limit. What can be compared is the companies in which every part was played by a
boy and the companies in which only a few players were boys.</p>
<p class="muted">What had been seen before the tests were fixed.
<a href="rq04-organizing-axes.html">RQ4</a>: gender is the strongest facet of the space, and
the share of women runs from {pct(cl.share.min())} to {pct(cl.share.max())} across the
clusters. <a href="rq14-interiority-over-time.html">RQ14</a>: women's parts use more
first-person and inward words. <a href="rq29-disguised-heroines.html">RQ29</a>: the gender axis
separates the two groups. Claim (a) was therefore partly answered already. The six tests of
part 4 were fixed in the script before any of them was run. Their results showed that two of
the measures cannot answer claim (b), and the checks that replace them were added afterwards.
They are marked.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages.</b> The clusters with the highest share of women's parts are
{clink(names, k_hi[0])}, {clink(names, k_hi[1])} and {clink(names, k_hi[2])}. The roster of each
lists its members in date order. The lowest share is in {clink(names, low_k)}.</li>
<li><b><a href="rq04-organizing-axes.html">RQ4</a></b> has a chart of the share of women's
parts in every cluster.</li>
<li><b>Map.</b> A double click on one of these clusters in the legend shows it alone: the
region where women's parts are most frequent.</li>
<li>The site has no field for gender. The tags come from the catalogue's description of each
character. Women's and men's parts in each cluster:
<a href="rq27_female_roles.csv">rq27_female_roles.csv</a>.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All {n:,} clustered characters. <b>Gender</b> comes from the rule of
<a href="rq04-organizing-axes.html">RQ4</a>, applied to the character's own line in the Wiggins
catalogue: {W.sum()} parts are tagged female, {M.sum():,} male, and {n_untagged:,} have no tag
(the line has no word that settles it, or the speaker could not be joined to a line).</p>
<p><b>Check of the tags by hand.</b> A random sample of {CHECK['n']} tagged parts was read:
{CHECK['wrong']} tags were wrong. Two random samples of 100 untagged parts were read:
{CHECK['unt_line'][1]} of the 100 that have a catalogue line are women's parts, and
{CHECK['unt_noline'][1]} of the 100 that have none. About one untagged part in eight is
therefore a woman's, and women's parts are about {pct(est_all_f)} of all clustered parts.
<b>Tagged men are not a fair sample of men's parts.</b> The rule tags a man when his line has
a word of kinship or a title (father, husband, king, lord). A man described by his occupation
alone (a servant, a soldier, a merchant) has no tag. Each comparison is therefore made twice:
with the tagged men, and with <i>other parts</i>, which are all parts not tagged female.</p>
<p><b>Measures.</b> <i>Gender axis</i>: the direction from the average of men's parts to the
average of women's parts, with each part scored on an axis built without its own play. Its
quality is the share of pairs, one woman's part and one man's, in which the woman's part
scores higher (0.5 is chance, 1 is perfect). <i>Likeness</i>: the mean similarity of two parts
of a group taken from different plays. <i>Kinds</i>: the number of clusters a group would fill
if its members were spread evenly over them; a group spread evenly over all the clusters has
25 kinds, a group held in one cluster has 1. <i>Spread</i> is defined in part 4 where it is
used.</p>
<p><b>Groups of plays.</b> Decades by first performance, 1580s to 1630s. Genre classes as in
<a href="rq21-genre-from-cast.html">RQ21</a>. Company types as in
<a href="rq20-rival-repertories.html">RQ20</a>: the boy companies are the Children of the
Chapel and of the Queen's Revels, the Children of Paul's and the Children of the King's Revels;
plays with no company, or more than one, are left out.</p>

<h2>4. Results {tag('new')}</h2>
<h3>A region of their own</h3>
<p>On the gender axis a woman's part scores higher than a man's part {pct(A_adj[0], 1)} of the
time (95% interval from resampling plays: {pct(A_adj[1], 1)} to {pct(A_adj[2], 1)}). In the
unadjusted space the figure is {pct(A_raw[0], 1)} ({pct(A_raw[1], 1)} to {pct(A_raw[2], 1)}).
The two groups overlap: {pct(below_w)} of women's parts stand nearer to the men's average than
to the women's, and {pct(above_m)} of men's parts stand nearer to the women's.</p>
{table(["Cluster", "Women's parts", "Men's parts", "Women's share of the tagged parts", "Of all women's parts", "Of all men's parts"], top_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">The six clusters that hold the most women's parts. Among all tagged parts
{pct(base_f)} are women's. Cluster names do not describe every member of a cluster.</p>

<h3>Narrower? The two tests fixed in advance</h3>
<p>Both tests say yes, and say it strongly.</p>
<ul>
<li><b>Kinds.</b> Women's parts fill {kinds_W:.1f} kinds of the site's 25 clusters and men's
parts {kinds_M:.1f} (other parts: {kinds_O:.1f}). Five clusters ({top5_names}) hold
{pct(top5)} of women's parts; the five fullest clusters for men hold {pct(top5_m)} of men's
parts. The difference is {sgn(R2['kinds']['obs'], 1)} kinds. When the tags are shuffled among
the tagged parts of the same play and the same half of part length, it is
{sgn(R2['kinds']['exp'], 1)} on average (p {pf(R2['kinds']['p'])}).</li>
<li><b>Likeness.</b> Two women's parts from different plays have a mean similarity of
{S_WW:.3f}, two men's parts {S_MM:.3f}, a woman's and a man's {S_WM:.3f}. The difference
between the first two is {sgn(R2['like']['obs'])}, against {sgn(R2['like']['exp'])} when the
tags are shuffled (p {pf(R2['like']['p'])}).</li>
</ul>
<p>The difference is not chance, and it is not an effect of the play or of part length. It is
still not evidence that women's parts are a narrower repertoire, for the reason that follows.</p>

<h3>Why these two measures cannot answer the question {tag('new')}</h3>
<p class="muted">Added after the first results; not fixed in advance.</p>
<p>When two groups lie in different regions, both measures make the smaller group look
narrower, and about four parts in five are men's.</p>
<ul>
<li><b>Kinds.</b> The 25 clusters were drawn from all {n:,} parts. The method cuts the space
into small pieces where parts are many and into large pieces where parts are few. The region
where women's parts lie holds few parts, so it is cut into few clusters, and women's parts
appear to be gathered in a few kinds.</li>
<li><b>Likeness.</b> In the play-adjusted space each part is measured from the average of the
other parts of its play, and similarity is the angle between two parts seen from that point.
Most of the other parts are men's. The centre therefore lies near the average man's part
({dist_M:.2f} away) and far from the average woman's part ({dist_W:.2f} away). Two parts that
lie far from the centre on the same side are seen at a small angle. The likeness of a group is
the square of the distance of its average from the centre: {dist_W:.2f} squared is
{dist_W ** 2:.3f}, and {dist_M:.2f} squared is {dist_M ** 2:.3f}. It restates the first result,
a region of their own, and says nothing of the width of the region. With the centre placed
halfway between the two averages, the likeness is {half_like:.4f} for both groups, by
construction.</li>
</ul>

<h3>The two groups treated alike {tag('new')}</h3>
<p class="muted">Added after the first results; not fixed in advance.</p>
<p><b>Equal numbers.</b> A sample is drawn with as many men's parts as women's ({W.sum()}
each), the centre is moved to the average of the sample, and 25 clusters are drawn again from
the sample alone. This is repeated {N_SAMPLES} times. Women's parts fill {eqM['w']:.1f} kinds
on average and men's parts {eqM['b']:.1f} (difference {sgn(eqM['diff'], 1)}; from
{sgn(eqM['lo'], 1)} to {sgn(eqM['hi'], 1)} over the samples; women's parts fill more kinds in
{eqM['w_more']} of {N_SAMPLES}). With the centre left where the site has it, the figures are
{eqM['w0']:.1f} and {eqM['b0']:.1f}. The difference of {abs(R2['kinds']['obs']):.1f} kinds in
the site's clusters is gone.</p>
<p>The same experiment with samples of {SWEEP_N:,} parts, in which the share of women's parts
is set from 20% to 80%:</p>
<div class="fig">{fig_sweep}</div>
<p class="muted">Kinds filled by women's parts and by men's parts in 25 clusters drawn from a
sample, by the share of women's parts in the sample (mean of {N_SWEEP} samples at each share).</p>
{table(["Women's parts in the sample", "Kinds, women's parts", "Kinds, men's parts", "Samples in which women's parts fill more kinds"], sweep_rows, num=(0, 1, 2, 3))}
<p>The group that is the smaller part of the sample fills fewer kinds, whichever group it is.
At 20% women's parts fill {SWP.w.iloc[0]:.1f} kinds and men's {SWP.m.iloc[0]:.1f}; at 80% the
figures are {SWP.w.iloc[-1]:.1f} and {SWP.m.iloc[-1]:.1f}. The lines cross near one half.
On the site women's parts are about a fifth of all parts.</p>
<p><b>Spread.</b> The play-adjusted space is made in steps: the average of the other parts of
the play is taken away from each part, three directions that follow part length are removed,
and the result is brought to length one. Before the last step the place of the centre does
not matter. There the <i>spread</i> of a group is
half the mean squared distance between two of its parts from different plays. It is
{spread['W']:.3f} for women's parts, {spread['M']:.3f} for tagged men's parts and
{spread['O']:.3f} for other parts. Long parts stand nearer to the rest of their play (r =
{sgn(r_len, 2)} between that distance and the logarithm of the word count), and women's parts
are shorter, so the comparison is made inside thirds of part length:</p>
{table(["Part length", "Women's parts", "Men's parts", "Spread, women's", "Spread, men's", "Ratio to men's (95% interval)", "Ratio to other parts (95% interval)"], th_rows, num=(1, 2, 3, 4, 5, 6))}
<p>Against the tagged men the ratio is 1 within the interval in every third. Against all other
parts the spread of women's parts is lower by about
{pct((2 - TH.sw.iloc[1] / TH.so.iloc[1] - TH.sw.iloc[2] / TH.so.iloc[2]) / 2)} in the two upper
thirds. That is the largest difference any of these measures finds.</p>
<p><b>Directions.</b> A third measure uses neither clusters nor distances from a centre: the
number of independent directions in which the parts of a group differ from one another
(the participation ratio of the group's covariance), at equal numbers.</p>
{table(["Measure", "Women's parts", "Tagged men's parts", "Other parts"], alike_rows, num=(1, 2, 3))}
<p class="muted">Rows 2, 3 and 5 are means over {N_SAMPLES} samples of {W.sum()} men's or other
parts (range over the samples in brackets in row 5). In rows 2 and 3 the last column gives the
samples of other parts, with the kinds of the women's parts in the same clusters.</p>

<h3>Widening across the period?</h3>
{table(["Decade", "Plays", "Women's parts", "Men's parts", "Likeness, women's", "Likeness, men's", "Kinds, women's (site)", "Kinds, men's (site)", "Kinds, women's (equal numbers)", "Kinds, men's (equal numbers)", "Spread, women's over men's", "Gender axis"], dec_rows, num=tuple(range(1, 12)))}
<p class="muted">Likeness and spread use pairs of parts inside the decade. Kinds (equal numbers)
are counted in the {N_SAMPLES} sets of clusters drawn from equal numbers of women's and men's
parts. Gender axis: how often a woman's part scores above a man's.</p>
<div class="fig">{fig_dec}</div>
{table(["Change per decade", "Observed", "Expected when plays are shuffled among decades", "p", "Test"], slope_rows, num=(1, 2, 3))}
<p>The two measures of the variety of women's parts that were fixed in advance do not rise
across the six decades beyond what a shuffle of plays gives (p {pf(R3['ww']['p'])} and p
{pf(R3['kinds']['p'])}), and by no measure does the difference between women's and men's parts
change. One of the two measures added afterwards does rise: the kinds of women's parts in the
clusters drawn from equal numbers, by {sgn(R3F['kw']['obs'], 2)} per decade (p
{pf(R3F['kw']['p'])}). That is near the 5% line and not below it. The kinds of men's parts rise
in the same clusters ({sgn(R3F['km']['obs'], 2)} per decade, p {pf(R3F['km']['p'])}; not fixed
in advance), and the difference between the two does not change (p {pf(R3F['diff']['p'])}). The
likeness among men's parts falls a little ({sgn(R3['mm']['obs'], 4)} per decade, p
{pf(R3['mm']['p'])}; this test was fixed in advance). Nine tests are in the table, and no
correction for their number was made.</p>
<p>The two counts in clusters drawn from equal numbers rest on {N_SAMPLES} random sets of
clusters. The test was therefore run again with {oth_word} other draws of the sets (added on 8
December 2026, when the catalogue records of 23 texts were corrected; not fixed in advance):</p>
{table(["Change per decade", "The draw of this page", "p", f"{oth_word.capitalize()} other draws, lowest to highest", "p, lowest to highest", "Draws with p below 0.05"], other_rows, num=(1, 2, 3, 4, 5))}
<p>In every draw the kinds of women's parts rise, by about half a kind per decade, and the kinds
of men's parts rise by about as much. For women's parts p lies between {min(kw_p):.2f} and
{max(kw_p):.2f} and is below 0.05 in {kw_below} of the {oth_word} draws; for men's parts it is
below 0.05 in {km_below}. So the clusters drawn from equal numbers show a small rise in the
kinds of parts of both sexes. It is not a widening of the women's region in particular, and for
women's parts it is not secure: it comes from a count added after the first results, it is near
the line, and its p depends on the draw. With the catalogue records as first joined, the draw
of this page gave +0.37 per decade (p = 0.270) for women's parts. It is recorded here as a
lead.</p>

<h3>Boy companies and adult companies</h3>
<p>In a boy company every part was played by a boy. If the manner of women's parts were shaped
by the players who could take them, the difference between women's and men's parts might be
smaller there. It is not:</p>
{table(["Plays", "Plays (boy / adult)", "Gender axis, boy companies", "Gender axis, adult companies", "Difference (95% interval)"], co_rows, num=(1, 2, 3, 4))}
<div class="fig">{fig_auc}</div>
<p class="muted">How often a woman's part scores above a man's on the gender axis, with 95%
intervals from resampling plays, for all tagged parts, by company type and by genre class.</p>
<p class="muted">Check added after the first results. The number of women's parts does differ.
Per play, among plays with four or more tagged parts:</p>
{table(["Plays", "Women's share", "Plays (boy / adult)", "Boy companies", "Adult companies", "Difference in points (95% interval)"], sh_rows, num=(2, 3, 4, 5))}
<p>A play of the boy companies gives women a larger share of its parts than a play of the adult
companies. The difference is there in 1599 to 1613, when both kinds of company were playing in
London, and among the comedies of those years. It holds on both bases: among the tagged parts,
and among all parts of the play (which does not depend on which men have a tag). For the share
of the words the interval reaches zero in two of the three rows.</p>

<h3>Genre</h3>
{table(["Genre class", "Plays", "Gender axis (95% interval)", "Women's share of tagged parts", "Women's share of tagged words", "Women's share of all parts", "Women's share of all words", "Mean words, women's / men's parts"], ge_rows, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Shares are means over plays with four or more tagged parts, with 95% intervals
from resampling plays. The first two shares were fixed in advance; the two with all parts as
the base were added afterwards. Kruskal-Wallis tests across the four classes: p
{pf(kw5['share'])} and p {pf(kw5['wshare'])} for the tagged base, p {pf(kw5a['share_all'])} and
p {pf(kw5a['wshare_all'])} for all parts.</p>
<p>The gender axis works about equally well in every genre class. The share of speech differs.
Women's parts have the largest share of the words in tragicomedy
({pct(g5.wshare_all['Tragicomedy'], 1)} of all words) and the smallest in history
({pct(g5.wshare_all['History'], 1)}). Tragedy ({pct(g5.wshare_all['Tragedy'], 1)}) and comedy
({pct(g5.wshare_all['Comedy'], 1)}) do not differ.</p>
{table(["Genre class", "Women's parts", "Men's parts", "Likeness, women's", "Likeness, men's", "Kinds, women's (site)", "Kinds, men's (site)", "Kinds of 10, women's (equal numbers inside the genre)", "Kinds of 10, men's", "Samples in which women's parts fill more kinds", "Spread, women's over men's"], bg_rows, num=tuple(range(1, 11)))}
<p class="muted">Narrowness by genre class. Columns 4 to 7 are the measures fixed in advance and
share their fault. The last four columns were added afterwards: 10 clusters drawn from equal
numbers of women's and men's parts of the genre class ({N_SAMPLES} samples), and the ratio of
spreads. Counted in the clusters drawn from the whole corpus at equal numbers, women's parts
fill fewer kinds than men's in tragedy ({IG.fw[1]:.1f} against {IG.fm[1]:.1f}) and tragicomedy
({IG.fw[2]:.1f} against {IG.fm[2]:.1f}) and more in comedy ({IG.fw[0]:.1f} against
{IG.fm[0]:.1f}); clusters drawn inside each genre class do not show this, and it is not counted
as a result.</p>

<h3>Between clusters</h3>
<p>The margin of <a href="rq01-types-or-continuum.html">RQ1</a> is a part's similarity to the
centre of its own cluster minus its similarity to the nearest other centre. A part with a small
margin stands between two clusters. After allowing for part length, the margin of women's
parts differs from that of men's by {sgn(R2['margin']['obs'], 4)}, against
{sgn(R2['margin']['exp'], 4)} when the tags are shuffled (p {pf(R2['margin']['p'])}). Women's
parts do not stand between clusters more than men's parts do.</p>

<h2>5. Characters</h2>
{table(["Part", "Tag", "Gender axis", "Cluster"], ex_rows, num=(2,))}
<p class="muted">Twenty-one parts chosen by hand after the results, to show the range; they are
not a sample and no test uses them. Gender axis: 0 is the average man's part and 1 the average
woman's part.</p>
<blockquote>"{q_gert}"<cite>Gertrude, <i>Eastward Ho</i> (corpus text, TCP A18407)</cite></blockquote>
<blockquote>"{q_kath}"<cite>Queen Katherine, <i>Henry the Eighth</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_cleo}"<cite>Cleopatra, <i>Antony and Cleopatra</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_maria}"<cite>Maria, <i>Twelfth Night</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_val}"<cite>Valentine, <i>The Two Gentlemen of Verona</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_gond}"<cite>Gondarino, <i>The Woman Hater</i> (corpus text, TCP A06458)</cite></blockquote>
{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p>A reading of these examples, not a test. The women's parts highest on the axis are a
citizen's daughter set on marrying a knight (Gertrude), a countess in a love intrigue (Tamyra)
and a queen who defends her marriage (Katherine). The women's parts lowest on it are a witch
and bawd (Poneria), a chambermaid who plots with the men of the household (Maria), an alehouse
keeper (Dame Chat), a prostitute (Doll) and a pig-woman (Ursula). Tamora stands at the men's
average and Cleopatra halfway between the two. The men's parts highest on the axis are wooers
and husbands, and Gondarino, whose subject is women. The axis seems to carry the subjects of a
part and the persons it addresses as much as a manner of speaking. The clusters say the same:
in the six that hold the most women's parts, between a third and three fifths of the tagged
parts are men's (table in part 4), and their names are names of subjects and relations.</p>

<h2>6. Criticism</h2>
<blockquote>The women of Elizabethan drama may be divided into the chaste and the unchaste. It
was a masculine drama, as befitted the predominantly masculine audience.<cite>M. C. Bradbrook,
<i>Themes and Conventions of Elizabethan Tragedy</i> (1935), p. 58</cite></blockquote>
<blockquote>Permitted to break their silence in order to acquiesce in the utterances of others,
women were denied any single place from which to speak for themselves.<cite>Catherine Belsey,
<i>The Subject of Tragedy</i> (1985), p. 149</cite></blockquote>
<blockquote>In the family as in the state women had no single, unified, fixed position from
which to speak.<cite>Belsey, p. 162</cite></blockquote>
<blockquote>While their rhetoric of choice varies from soliloquy, to song, to silence,
rhetorical women in the tragedies &mdash; including Lady Macbeth, Desdemona, Cleopatra, Tamora,
Lavinia, Cordelia, and Ophelia &mdash; are fated, across the board, to suffer and die for their
social and verbal crimes.<cite>Katharine F. M. Musgrave, &ldquo;When Rhetoric Is a Lady&rdquo;
(2006), p. 7</cite></blockquote>
<p><b>Predictions.</b> Read as a statement about the range of parts, Bradbrook's division
predicts a small repertoire: two kinds of women's part against many kinds of men's. Belsey's
claim concerns the single part. A woman who speaks
from several incompatible positions should stand between clusters, or change place from scene
to scene. The project's survey of criticism (proposition 13) draws a further prediction from
Musgrave, which her thesis does not state in these words: if all stage rhetoric was written and
spoken by men and boys, women's parts "should distribute across registers rather than form a
gender cluster". Her own contrast between the tragedies and the comedies predicts that
tragedy gives women less room to speak.</p>
<p><b>Observed.</b> Women's parts are not a small repertoire. At equal numbers they fill as
many kinds as men's parts, and they differ from one another in as many directions. The survey's
prediction is half met: women's parts are spread across as wide a range as men's, and they
also form a region of their own, because the whole range is displaced toward the subjects of
marriage, kin and household. The indirect test of Belsey's claim finds nothing: women's parts
do not stand between clusters more than men's. The later <a href="rq36-sequence-of-positions.html"><b>RQ36</b> test of successive speech pieces</a>
found a small, uncertain difference in switching between clusters. Tragedy does not give women's parts a smaller share of the
words than comedy; history does.</p>

<h2>7. Evidence</h2>
<p>Part 4: ten tables and three figures. Part 5: one table. Women's and men's parts in each of
the 25 clusters: <a href="rq27_female_roles.csv">rq27_female_roles.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> a region of women's parts, distinct from the region of men's parts in
every genre class, in every decade and in both kinds of company.</li>
<li><b>Not supported:</b> a narrower repertoire. The two measures fixed in advance show one,
and both follow the size of the group. Three measures that treat the groups alike show none.
This part of the result rests on checks added after the first results.</li>
<li><b>Not supported by the tests fixed in advance:</b> a widening across the period. A lead: a
count added afterwards, the kinds of parts in clusters drawn from equal numbers, rises by about
half a kind per decade for women's and for men's parts alike. For women's parts the rise is
near the 5% line and is not secure (part 4).</li>
<li><b>A lead:</b> plays of the boy companies give women a larger share of the parts. This fits
a limit on the number of boys an adult company had, and it was not fixed in advance.</li>
<li><b>For users of the site.</b> On the Map and the cluster pages women's parts appear in few
clusters. This should not be read as a small repertoire. The same caution applies to any small
group of parts that differs from the rest: it will fill few of the site's clusters, and its
members will look more alike in the play-adjusted space than those of a large group, whether
or not its range is small.</li>
<li><b>The tags.</b> About {pct(CHECK['wrong'] / CHECK['n'], 1)} of the tags are wrong, and
tagged men are a selected group. The comparison with all other parts gives the same answers,
except that the spread of women's parts is a few per cent lower.</li>
<li><b>The centre.</b> The check with equal numbers moves the centre of the whole space once.
It does not rebuild the space with each play centred on an equal number of women's and men's
parts, which most plays could not supply.</li>
<li><b>One vector for a part.</b> A part that moves between positions is averaged. The variety
measured here is variety between parts, not within them.</li>
<li><b>What the axis carries.</b> Subject and addressee are part of it (part 5). A space built
from speech with the subjects removed might separate the two groups less.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: all clustered characters; gender tags by the rule of RQ4, checked by hand ({CHECK['wrong']} wrong in {CHECK['n']})"),
    ("Tests fixed before they were run", "Six tests, yes. The checks that decide claim (b) were added after the first results and are marked"),
    ("Result clear of chance", f"The region: yes ({pct(A_adj[1])} to {pct(A_adj[2])}). No narrower repertoire: three measures agree; the equal-number difference is {sgn(eqM['diff'], 1)} kinds (from {sgn(eqM['lo'], 1)} to {sgn(eqM['hi'], 1)} over samples)"),
    ("Stable across clustering runs", f"The gender axis and the spread do not use clusters. The equal-number result is a mean over {N_SAMPLES} sets of clusters"),
    ("Not explained by length, genre or period", "The shuffle keeps play and length; the spread is compared inside thirds of length; genre and decade are shown separately"),
    ("Engages named criticism", "Yes: Bradbrook, Belsey and Musgrave, quoted with pages"),
    ("Quotations checked", "Yes: play quotations against the corpus text, criticism against the page"),
], ("promising", "A clear region, and a clear demonstration that its apparent narrowness on the site follows from the number of women's parts. The second half was reached by checks added afterwards. For print it needs those checks fixed in advance on a second corpus or a second embedding, and a space rebuilt with the centre set evenly."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq27_female_roles.py</code> (with <code>common.py</code>).
<code>--sample</code> prints the samples read for the check of the tags.</li>
<li>Catalogue lines: Martin Wiggins with Catherine Richardson, <i>British Drama 1533&ndash;1642:
A Catalogue</i> (Oxford: Oxford University Press, 2012&ndash;), as carried in the project
table.</li>
<li>Criticism: M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (Cambridge:
Cambridge University Press, 1935; reprint of 1966), p. 58. Catherine Belsey, <i>The Subject of
Tragedy: Identity and Difference in Renaissance Drama</i> (London: Methuen, 1985), pp. 149,
162. Katharine F. M. Musgrave, &ldquo;When Rhetoric Is a Lady: Rhetorical Identity and
Shakespearean Female Characterization&rdquo; (MA thesis, Universit&eacute; de Montr&eacute;al,
2006), p. 7. The survey of criticism is the project file
<code>Character_Criticism_Survey_2026-07-09.md</code>, section 3, proposition 13.</li>
</ul>"""
    C.page(SLUG, "Do women's parts form a narrower region, and does it widen?", "RQ27", body, "RQ27")
    return locals()


if __name__ == "__main__":
    main()
