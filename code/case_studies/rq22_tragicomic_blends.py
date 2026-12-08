"""Case study — RQ22: Are tragicomic characters measurable blends?

Builds docs/case-studies/rq22-tragicomic-blends.html and
docs/case-studies/rq22_tragicomedy_scores.csv. Read-only with respect to data/.

Rules fixed in advance:
  plays      genre class (common.genre_class) Comedy, Tragedy or Tragicomedy,
             dated 1600 to 1642 (all but one of the tragicomedies fall there)
  characters the clustered characters of those plays
  axis       the comedy-tragedy axis: the mean vector of tragedy characters
             minus the mean vector of comedy characters. It is built ten times,
             each time leaving out a tenth of the comedies and tragedies, and
             the plays left out are scored with the axis built without them.
             Tragicomedy characters never enter the axis; their score is the
             mean over the ten axes. Scores are scaled so that the held-out
             comedy characters average 0 and the held-out tragedy characters 1.
  spaces     the unadjusted space (a character's speech as it stands, which
             includes the general manner of its play) and the play-adjusted
             space (the play's own average removed, which leaves the kind of
             speaker within the play)
Tests fixed in advance:
  1. position: the mean score of tragicomedy characters, with an interval
     from resampling plays
  2. blend against mixture: the spread of scores inside a play (standard
     deviation, plays with 5 or more characters). A blend predicts the spread
     of a comedy or a tragedy. A mixture of comic and tragic persons predicts
     a wider spread. Both predictions are simulated from the comedies' and
     tragedies' own within-play deviations, so the page can say whether the
     test is able to tell them apart.
  3. a third thing:
     a. how far the centre of the tragicomedy characters lies off the line
        between the comedy centre and the tragedy centre, against sets of
        comedies and tragedies of the same number and the same decades
     b. tragicomedy against comedy and tragedy together, by a linear model on
        the cast profile and on 25 components of the play as a whole
        (cross-validated area under the curve, labels shuffled 500 times)
     c. neighbours: the share of tragicomedy characters among the 10 nearest
        characters (other plays) of a tragicomedy character, against the
        share expected, with genre labels shuffled among plays in a decade
  4. the register's signal: the lift of tragicomedy on cluster 19, with
     labels shuffled among plays; again within 1600-1642; and again without
     the plays credited to Fletcher or Massinger
Checks added after the first results (not fixed in advance):
  a. the two ends: the share of each genre's characters below the 10th and
     above the 90th percentile of the comedy and tragedy characters' scores
     in the play-adjusted space; the share of plays with a part in both;
     the mean score of each cluster, to say what the axis measures there
  b. the spread test again: with one axis for all characters; with part
     length removed from the score; against comedies and tragedies of the
     same decades
  c. the neighbour test again without neighbours from plays that share an
     author (authors from the site's author field, or from the catalogue's
     author column where that field is empty)
  d. position by a play-level model: comedy against tragedy from the cast
     profile and from the 25 whole-play components, applied to tragicomedies
  e. a description of the direction in which tragicomedy lies off the line
Change of procedure after the first results:
  the scoring is run ten times with different divisions of the plays into
  tenths, and a character's ten scores are averaged. A first run with one
  division showed that one descriptive figure of check a (plays with a part
  in both tenths) changed with the division. Tests 1 and 2 gave the same
  answer with one division (position 0.55 and 0.67; spread 0.45 and 4.2).

Usage:  python code/case_studies/rq22_tragicomic_blends.py
"""
from __future__ import annotations

import re
import warnings

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import common as C
from common import tag, clink, table, who

SLUG = "rq22-tragicomic-blends"
Y0, Y1 = 1600, 1642
GENRES = ["Comedy", "Tragicomedy", "Tragedy"]
PLURAL = {"Comedy": "Comedies", "Tragicomedy": "Tragicomedies", "Tragedy": "Tragedies"}
MIN_SD, MIN_CAST = 5, 8
N_REP = 10
N_BOOT, N_SIM, N_SETS, N_PERM, N_SHUF, N_LIFT = 5000, 5000, 2000, 500, 2000, 20000
K19 = 19
SPACE_NAME = {"raw": "Unadjusted", "adj": "Play-adjusted"}


def axis_scores(X, play, gc, rng):
    """Scores on the comedy-tragedy axis, built ten times without a tenth of the plays."""
    is_c, is_t, is_tc = gc == "Comedy", gc == "Tragedy", gc == "Tragicomedy"
    fold = {}
    for g_ in ("Comedy", "Tragedy"):
        ps = pd.unique(play[gc == g_])
        for i, p in enumerate(rng.permutation(ps)):
            fold[p] = i % 10
    cf = np.array([fold.get(p, -1) for p in play])
    s = np.zeros(len(play))
    for f in range(10):
        mu_c, mu_t = X[is_c & (cf != f)].mean(0), X[is_t & (cf != f)].mean(0)
        d = mu_t - mu_c
        proj = (X - mu_c) @ d / (d @ d)
        te = cf == f
        s[te] = proj[te]
        s[is_tc] += proj[is_tc] / 10
    a, b = s[is_c].mean(), s[is_t].mean()
    return (s - a) / (b - a)


def axis_scores_repeated(X, play, gc, rng, n=None):
    """The mean of N_REP rounds of axis_scores, each with a new division of the plays into
    tenths, so that the scores do not depend on one division."""
    return np.mean([axis_scores(X, play, gc, rng) for _ in range(n or N_REP)], axis=0)


def play_sd(score, play):
    """Standard deviation of the score inside each play with MIN_SD or more characters."""
    S = pd.DataFrame({"play": play, "s": score})
    n = S.groupby("play").s.transform("size")
    return S[n >= MIN_SD].groupby("play").s.std(ddof=1)


def boot_mean(v, rng, n=2000):
    v = np.asarray(v, float)
    m = v[rng.integers(0, len(v), (n, len(v)))].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def cv_proba(Xf, yb, seed, balanced=False):
    out = np.zeros(len(yb))
    for tr, te in StratifiedKFold(10, shuffle=True, random_state=seed).split(Xf, yb):
        m = make_pipeline(StandardScaler(), LogisticRegression(
            C=1.0, max_iter=3000, class_weight="balanced" if balanced else None)).fit(Xf[tr], yb[tr])
        out[te] = m.predict_proba(Xf[te])[:, 1]
    return out


def author_key(name: str) -> str:
    """'Marston, John, 1575?-1634.' and 'Marston, John' -> 'marston, john'."""
    parts = [p.strip() for p in str(name).split(",")]
    return ", ".join(parts[:2]).lower().strip(" .")


def pf(p):
    """'= 0.006' or '< 0.001', to follow the letter p."""
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def iv(a, b):
    """An interval for a table cell, kept on one line."""
    return f"{a:.2f}&nbsp;to&nbsp;{b:.2f}".replace("-", "&minus;")


def pv(p):
    """A bare p value for a table cell."""
    return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    K = len(names)
    A = t[t.clustered].copy()
    A["gc"] = A.genre.map(C.genre_class)
    T = A[A.gc.isin(GENRES) & A.yg.between(Y0, Y1)].copy()
    T["dec"] = (T.yg // 10 * 10).astype(int)
    idx = T.index.values
    play, gc = T.TCP.values, T.gc.values
    is_c, is_t, is_tc = gc == "Comedy", gc == "Tragedy", gc == "Tragicomedy"
    pg = T.groupby("TCP").agg(gc=("gc", "first"), n=("character_id", "size"), dec=("dec", "first"),
                              title=("title", "first"), yg=("yg", "first"),
                              auth=("authors_display", "first"), catauth=("Author", "first"))
    n_plays = pg.gc.value_counts()
    n_chars = {g_: int((gc == g_).sum()) for g_ in GENRES}
    left_out = A[(A.gc == "Tragicomedy") & ~A.yg.between(Y0, Y1)].groupby("TCP").agg(
        title=("title", "first"), yg=("yg", "first"))
    rng = np.random.default_rng(42)
    pd.set_option("display.width", 250)
    print("plays", dict(n_plays), "characters", n_chars, "left out:", left_out.to_dict("records"))

    code = {p: i for i, p in enumerate(pg.index)}
    pc = np.array([code[p] for p in play])
    lab = pg.gc.values.copy()
    decs = pg.dec.values
    tot = np.bincount(pc, minlength=len(pg))

    def shuffle_in_decade(v):
        sh = v.copy()
        for dd in np.unique(decs):
            m_ = decs == dd
            sh[m_] = rng.permutation(sh[m_])
        return sh

    # authors, for check c
    au = {}
    for p, r in pg.iterrows():
        nm = C.author_names(r.auth) or C.author_names(r.catauth)
        au[p] = frozenset(author_key(x) for x in nm)
    pl = list(pg.index)
    related = np.array([[i == j or bool(au[p] & au[q]) for j, q in enumerate(pl)] for i, p in enumerate(pl)])
    no_author = sum(1 for p in pl if not au[p])

    R = {}
    for space in ("raw", "adj"):
        X = sp[space][idx]
        s = axis_scores_repeated(X, play, gc, rng)
        S = pd.DataFrame({"play": play, "gc": gc, "s": s})
        # 1. position, with a play bootstrap
        by = S.groupby("play").agg(sum=("s", "sum"), n=("s", "size"), gc=("gc", "first"))
        parts = {g_: by[by.gc == g_][["sum", "n"]].values for g_ in GENRES}
        boot = np.empty(N_BOOT)
        for b in range(N_BOOT):
            m = {}
            for g_ in GENRES:
                a_ = parts[g_][rng.integers(0, len(parts[g_]), len(parts[g_]))]
                m[g_] = a_[:, 0].sum() / a_[:, 1].sum()
            boot[b] = (m["Tragicomedy"] - m["Comedy"]) / (m["Tragedy"] - m["Comedy"])
        pos = float(s[is_tc].mean())
        auc_char = float(roc_auc_score(is_t[is_c | is_t].astype(int), s[is_c | is_t]))
        pm = S.groupby("play").agg(m=("s", "mean"), gc=("gc", "first"), n=("s", "size"))
        # 2. spread inside the play
        sdp = play_sd(s, play)
        sd_by = {g_: sdp[pg.loc[sdp.index, "gc"] == g_] for g_ in GENRES}
        mw_c = float(mannwhitneyu(sd_by["Tragicomedy"], sd_by["Comedy"]).pvalue)
        mw_t = float(mannwhitneyu(sd_by["Tragicomedy"], sd_by["Tragedy"]).pvalue)
        nn = S.groupby("play").s.transform("size").values
        res = (s - S.groupby("play").s.transform("mean").values) * np.sqrt(nn / np.maximum(nn - 1, 1))
        res_pool = res[(is_c | is_t) & (nn >= MIN_SD)]
        sizes = pm.loc[sd_by["Tragicomedy"].index, "n"].values
        sim_blend, sim_mix = np.empty(N_SIM), np.empty(N_SIM)
        for b in range(N_SIM):
            sb, sm = [], []
            for n_ in sizes:
                r_ = rng.choice(res_pool, n_)
                sb.append(r_.std(ddof=1))
                sm.append((r_ + (rng.random(n_) < pos)).std(ddof=1))
            sim_blend[b], sim_mix[b] = np.mean(sb), np.mean(sm)
        sd_ci = {g_: boot_mean(sd_by[g_].values, rng) for g_ in GENRES}
        # check b: the spread again
        mC, mT, mTC = X[is_c].mean(0), X[is_t].mean(0), X[is_tc].mean(0)
        d = mT - mC
        one = play_sd((X - mC) @ d / (d @ d), play)
        lw = np.log(T.n_words.values.astype(float))
        D_ = np.column_stack([np.ones(len(lw)), lw, lw ** 2])
        nolen = play_sd(s - D_ @ np.linalg.lstsq(D_, s, rcond=None)[0], play)
        alt = {}
        for nm, v in (("one", one), ("nolen", nolen)):
            g_of = pg.loc[v.index, "gc"]
            alt[nm] = dict(means={g_: float(v[g_of == g_].mean()) for g_ in GENRES},
                           p_c=float(mannwhitneyu(v[g_of == "Tragicomedy"], v[g_of == "Comedy"]).pvalue),
                           p_t=float(mannwhitneyu(v[g_of == "Tragicomedy"], v[g_of == "Tragedy"]).pvalue))
        ct_sd = sdp[pg.loc[sdp.index, "gc"] != "Tragicomedy"]
        ct_dec = pg.loc[ct_sd.index, "dec"].values
        tc_dec_counts = pg.loc[sd_by["Tragicomedy"].index, "dec"].value_counts()
        dm = np.array([np.mean(np.concatenate([rng.choice(ct_sd.values[ct_dec == dd], cnt)
                                               for dd, cnt in tc_dec_counts.items()])) for _ in range(N_SIM)])
        obs_sd = float(sd_by["Tragicomedy"].mean())
        p_dm = C.perm_p(obs_sd, dm)
        # check a: the two ends
        q10, q90 = np.percentile(s[is_c | is_t], [10, 90])
        tails = {g_: (float((s[gc == g_] < q10).mean()), float((s[gc == g_] > q90).mean())) for g_ in GENRES}
        gt = S.assign(lo=s < q10, hi=s > q90).groupby("play").agg(lo=("lo", "sum"), hi=("hi", "sum"), n=("s", "size"))
        gt = gt[gt.n >= MIN_SD]
        both = ((gt.lo > 0) & (gt.hi > 0)).values
        bl = pg.loc[gt.index, "gc"].values
        bd = pg.loc[gt.index, "dec"].values
        both_by = {g_: (int(both[bl == g_].sum()), int((bl == g_).sum())) for g_ in GENRES}
        nullb = []
        for b in range(10000):
            sh = bl.copy()
            for dd in np.unique(bd):
                m_ = bd == dd
                sh[m_] = rng.permutation(sh[m_])
            nullb.append(both[sh == "Tragicomedy"].mean())
        p_both = C.perm_p(both[bl == "Tragicomedy"].mean(), np.array(nullb))
        cl_mean = S[is_c | is_t].assign(k=T.cluster.values[is_c | is_t]).groupby("k").s.mean()
        # 3a. off the line
        v = mTC - mC
        a_in = float(v @ d / (d @ d))
        r_vec = v - a_in * d
        off = float(np.linalg.norm(r_vec) / np.linalg.norm(d))
        ct_plays = pg[pg.gc != "Tragicomedy"]
        by_dec = {dd: list(g_.index) for dd, g_ in ct_plays.groupby("dec")}
        tc_decs = pg[pg.gc == "Tragicomedy"].dec.values
        rows_of = {p: np.where(play == p)[0] for p in pg.index}
        off_null = np.empty(N_SETS)
        for b in range(N_SETS):
            in_set = np.zeros(len(play), bool)
            for dd, cnt in zip(*np.unique(tc_decs, return_counts=True)):
                for p in rng.choice(by_dec[dd], cnt, replace=False):
                    in_set[rows_of[p]] = True
            c2, t2 = X[is_c & ~in_set].mean(0), X[is_t & ~in_set].mean(0)
            d2 = t2 - c2
            v2 = X[in_set].mean(0) - c2
            off_null[b] = np.linalg.norm(v2 - (v2 @ d2 / (d2 @ d2)) * d2) / np.linalg.norm(d2)
        p_off = C.perm_p(off, off_null)
        # check e: what the off-line direction is (description)
        third = (X - (mC + a_in * d)) @ r_vec / (r_vec @ r_vec)
        # 3c. neighbours (and check c: other authors only)
        Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
        nbr = {}
        for nm, excl in (("all", play[:, None] == play[None, :]), ("other", related[pc][:, pc])):
            sim = Xn @ Xn.T
            sim[excl] = -9
            nb = np.argsort(-sim, axis=1)[:, :10]
            del sim
            cand = (~related) if nm == "other" else ~np.eye(len(pl), dtype=bool)

            def ratio(labels, nb=nb, cand=cand):
                g_char = labels[pc]
                out = {}
                for g_ in GENRES:
                    m_ = g_char == g_
                    exp = ((cand @ (tot * (labels == g_))) / (cand @ tot))[pc[m_]].mean()
                    out[g_] = float((g_char[nb[m_]] == g_).mean() / exp)
                return out
            obs = ratio(lab)
            null = {g_: [] for g_ in GENRES}
            for b in range(N_SHUF):
                o = ratio(shuffle_in_decade(lab))
                for g_ in GENRES:
                    null[g_].append(o[g_])
            nbr[nm] = {g_: dict(ratio=obs[g_], null=float(np.mean(null[g_])),
                                p=C.perm_p(obs[g_], np.array(null[g_]))) for g_ in GENRES}
        R[space] = dict(s=s, pos=pos, lo=float(np.percentile(boot, 2.5)), hi=float(np.percentile(boot, 97.5)),
                        auc_char=auc_char, pm=pm, sd_by=sd_by, sd_ci=sd_ci, mw_c=mw_c, mw_t=mw_t, obs_sd=obs_sd,
                        sim_blend=sim_blend, sim_mix=sim_mix, alt=alt, dm=dm, p_dm=p_dm, tails=tails,
                        both_by=both_by, p_both=p_both, q=(float(q10), float(q90)), cl_mean=cl_mean,
                        off=off, off_null=off_null, p_off=p_off, a_in=a_in, third=third, nbr=nbr)
        r = R[space]
        print(f"\n[{space}] 1 position {pos:.3f} ({r['lo']:.3f} to {r['hi']:.3f}); AUC characters {auc_char:.3f}")
        print(" 2 within-play sd: " + ", ".join(f"{g_} {sd_by[g_].mean():.3f} {sd_ci[g_]}" for g_ in GENRES)
              + f"; MW vs C {mw_c:.4f}, vs T {mw_t:.4f}; blend {sim_blend.mean():.3f} "
              f"({np.percentile(sim_blend, 2.5):.3f}-{np.percentile(sim_blend, 97.5):.3f}); mixture {sim_mix.mean():.3f} "
              f"({np.percentile(sim_mix, 2.5):.3f}-{np.percentile(sim_mix, 97.5):.3f})")
        print("   check b:", {k_: ({g_: round(x_, 3) for g_, x_ in v_["means"].items()}, round(v_["p_c"], 4), round(v_["p_t"], 4))
                              for k_, v_ in alt.items()}, f"decade-matched {dm.mean():.3f} p {p_dm:.4f}")
        print("   check a: tails", {g_: (round(a_, 3), round(b_, 3)) for g_, (a_, b_) in tails.items()}, "both", both_by, f"p {p_both:.4f}")
        print(f" 3a off {off:.3f}; matched {off_null.mean():.3f} (95% {np.percentile(off_null, 95):.3f}); p {p_off:.4f}")
        print(" 3c", {nm: {g_: (round(x_['ratio'], 3), round(x_['null'], 3), round(x_['p'], 4)) for g_, x_ in v_.items()}
                      for nm, v_ in nbr.items()})

    # 3b. tragicomedy against the rest, play level; check d: position by a play-level model
    big = pg[pg.n >= MIN_CAST]
    plays = list(big.index)
    pi = {p: i for i, p in enumerate(plays)}
    Tb = T[T.TCP.isin(pi)]
    P = np.zeros((len(plays), K))
    np.add.at(P, (np.array([pi[p] for p in Tb.TCP]), Tb.cluster.values), 1)
    prof = P / P.sum(1, keepdims=True)
    M = np.vstack([sp["raw"][Tb.index[Tb.TCP == p]].mean(0) for p in plays])
    comp = PCA(25, random_state=0).fit_transform(M - M.mean(0))
    gb = big.gc.values
    yb = (gb == "Tragicomedy").astype(int)
    two = gb != "Tragicomedy"
    y2 = (gb[two] == "Tragedy").astype(int)
    AUC, LEAN = {}, {}
    for nm, Xf in (("cast", prof), ("whole", comp)):
        obs = float(np.mean([roc_auc_score(yb, cv_proba(Xf, yb, s_, True)) for s_ in range(20)]))
        null = np.array([roc_auc_score(ys, cv_proba(Xf, ys, 1000 + b, True))
                         for b, ys in ((b, yb[rng.permutation(len(yb))]) for b in range(N_PERM))])
        AUC[nm] = dict(auc=obs, null=float(null.mean()), hi=float(np.percentile(null, 95)), p=C.perm_p(obs, null))
        oof, tcp_ = np.zeros(int(two.sum())), np.zeros(int((~two).sum()))
        for s_ in range(20):
            for tr, te in StratifiedKFold(10, shuffle=True, random_state=s_).split(Xf[two], y2):
                m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=3000)).fit(Xf[two][tr], y2[tr])
                oof[te] += m.predict_proba(Xf[two][te])[:, 1] / 20
                tcp_ += m.predict_proba(Xf[~two])[:, 1] / 200
        pc_, pt_ = oof[y2 == 0], oof[y2 == 1]
        bs = []
        for b in range(N_BOOT):
            a_, b_, c_ = (x_[rng.integers(0, len(x_), len(x_))].mean() for x_ in (pc_, pt_, tcp_))
            bs.append((c_ - a_) / (b_ - a_))
        LEAN[nm] = dict(c=float(pc_.mean()), t=float(pt_.mean()), tc=float(tcp_.mean()),
                        pos=float((tcp_.mean() - pc_.mean()) / (pt_.mean() - pc_.mean())),
                        lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)),
                        auc=float(roc_auc_score(y2, oof)))
        print(f" 3b {nm}: AUC {obs:.3f} null {AUC[nm]['null']:.3f} (95% {AUC[nm]['hi']:.3f}) p {AUC[nm]['p']:.4f}; "
              f"check d: {LEAN[nm]}")

    # 4. the register's signal
    G = A[A.gc.notna()].copy()
    gp = G.groupby("TCP").agg(gc=("gc", "first"), yg=("yg", "first"), auth=("authors_display", "first"))
    cnt = pd.crosstab(G.TCP, G.cluster).reindex(index=gp.index, columns=range(K), fill_value=0).values
    is_tc_p = (gp.gc.values == "Tragicomedy")
    dec_all = np.where(gp.yg.notna(), (gp.yg.fillna(0) // 10 * 10), -1).astype(int)

    def lifts(tc_mask, pool_mask):
        tot_ = cnt[pool_mask].sum(0)
        tcs = cnt[tc_mask & pool_mask].sum(0)
        return (tcs / tcs.sum()) / (tot_ / tot_.sum())

    def lift_test(pool_mask, strata=None):
        obs = lifts(is_tc_p, pool_mask)
        ii = np.where(pool_mask)[0]
        null = np.empty((N_LIFT, K))
        for b in range(N_LIFT):
            sh = is_tc_p.copy()
            if strata is None:
                sh[ii] = rng.permutation(sh[ii])
            else:
                for dd in np.unique(strata[ii]):
                    j = ii[strata[ii] == dd]
                    sh[j] = rng.permutation(sh[j])
            null[b] = lifts(sh, pool_mask)
        tcs = cnt[is_tc_p & pool_mask]
        return dict(lift=obs, p=(1 + (null >= obs).sum(0)) / (N_LIFT + 1), plays=int((is_tc_p & pool_mask).sum()),
                    chars=int(tcs.sum()), in19=int(tcs[:, K19].sum()))
    all_mask = np.ones(len(gp), bool)
    per = (gp.gc.isin(GENRES) & gp.yg.between(Y0, Y1)).values
    fm = gp.auth.fillna("").str.contains("Fletcher|Massinger").values
    L = {"all": lift_test(all_mask), "all_dec": lift_test(all_mask, dec_all), "per": lift_test(per),
         "per_dec": lift_test(per, dec_all), "no_fm": lift_test(per & ~fm), "no_fm_dec": lift_test(per & ~fm, dec_all)}
    lift_all_clustered = float((A.cluster[A.gc == "Tragicomedy"] == K19).mean() / (A.cluster == K19).mean())
    for k_, v_ in L.items():
        print(f" 4 {k_}: lift on 19 {v_['lift'][K19]:.2f} (p {v_['p'][K19]:.4f}); plays {v_['plays']}, characters "
              f"{v_['chars']}, in 19: {v_['in19']}; top " + ", ".join(f"{k}:{v_['lift'][k]:.2f}(p{v_['p'][k]:.3f})"
                                                                     for k in np.argsort(-v_['lift'])[:4]))
    pp = L["per_dec"]["p"]
    order = np.argsort(pp)
    passed = pp[order] <= 0.05 * np.arange(1, K + 1) / K
    bh = [int(k) for k in order[:(np.where(passed)[0].max() + 1 if passed.any() else 0)]]
    share19 = {g_: float((T.cluster[T.gc == g_] == K19).mean()) for g_ in GENRES}
    print(" BH passes (period, within decade):", bh, "share in 19:", {g_: round(v_, 4) for g_, v_ in share19.items()},
          "lift against all clustered:", round(lift_all_clustered, 2))

    # check e: describe the off-line direction (unadjusted space)
    T["third"] = R["raw"]["third"]
    T["s_raw"], T["s_adj"] = R["raw"]["s"], R["adj"]["s"]
    th_cl = T.groupby("cluster").third.mean().sort_values()
    pm3 = T.groupby("TCP").agg(third=("third", "mean"), gc=("gc", "first"), yg=("yg", "first"),
                               title=("title", "first"), auth=("authors_display", "first"))
    ct3 = pm3[pm3.gc != "Tragicomedy"]
    r_year = float(np.corrcoef(ct3.third, ct3.yg)[0, 1])
    top_other = ct3.sort_values("third", ascending=False).head(10)
    n_ms = int(top_other.auth.fillna("").str.contains("Massinger|Shirley|Fletcher").sum())
    print(f" check e: corr with year among comedies and tragedies {r_year:.3f}; top clusters {list(th_cl.index[-4:][::-1])}; "
          f"bottom {list(th_cl.index[:4])}; of the 10 highest other plays, {n_ms} by Fletcher, Massinger or Shirley")
    print(top_other[["title", "gc", "yg", "auth", "third"]].to_string())

    out = T[["character_id", "display_name", "title", "yg", "gc", "cluster", "n_words", "s_raw", "s_adj"]].copy()
    out.columns = ["character_id", "character", "play", "year", "genre_class", "cluster", "words",
                   "score_unadjusted", "score_play_adjusted"]
    out[["score_unadjusted", "score_play_adjusted"]] = out[["score_unadjusted", "score_play_adjusted"]].round(3)
    out["year"] = out.year.astype(int)
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(C.OUT_DIR / "rq22_tragicomedy_scores.csv", index=False)

    # ------------------------------------------------------------------ page
    raw, adj = R["raw"], R["adj"]
    LO, HI = -1.5, 2.5
    figs_pos = "".join(
        f"<p class='figcap'>{PLURAL[g_]}: {n_chars[g_]:,} characters</p><div class='fig'>"
        + C.hist_svg(np.clip(raw["s"][gc == g_], LO, HI), marks=[(float(raw["s"][gc == g_].mean()),
                     f"mean {round(float(raw['s'][gc == g_].mean()), 2) + 0.0:.2f}")], lo=LO, hi=HI, h=118, bins=40,
                     left_label="comedy side", right_label="tragedy side") + "</div>"
        for g_ in GENRES)
    pos_rows = [
        ("Characters: speech as it stands (unadjusted space)", f"{raw['pos']:.2f}", iv(raw['lo'], raw['hi']),
         f"{raw['auc_char']:.2f}"),
        ("Characters: kind of speaker within the play (play-adjusted space)", f"{adj['pos']:.2f}",
         iv(adj['lo'], adj['hi']), f"{adj['auc_char']:.2f}"),
        ("Plays: a comedy-or-tragedy model on the cast profile", f"{LEAN['cast']['pos']:.2f}",
         iv(LEAN['cast']['lo'], LEAN['cast']['hi']), f"{LEAN['cast']['auc']:.2f}"),
        ("Plays: the same model on the play as a whole", f"{LEAN['whole']['pos']:.2f}",
         iv(LEAN['whole']['lo'], LEAN['whole']['hi']), f"{LEAN['whole']['auc']:.2f}"),
    ]
    rng_ = lambda v: iv(np.percentile(v, 2.5), np.percentile(v, 97.5))
    fig_sd = C.interval_svg(
        ["Comedies, observed", "Tragedies, observed", "Tragicomedies, observed",
         "Predicted for a blend", "Predicted for a mixture"],
        [raw["sd_by"]["Comedy"].mean(), raw["sd_by"]["Tragedy"].mean(), raw["obs_sd"],
         raw["sim_blend"].mean(), raw["sim_mix"].mean()],
        [raw["sd_ci"]["Comedy"][0], raw["sd_ci"]["Tragedy"][0], raw["sd_ci"]["Tragicomedy"][0],
         np.percentile(raw["sim_blend"], 2.5), np.percentile(raw["sim_mix"], 2.5)],
        [raw["sd_ci"]["Comedy"][1], raw["sd_ci"]["Tragedy"][1], raw["sd_ci"]["Tragicomedy"][1],
         np.percentile(raw["sim_blend"], 97.5), np.percentile(raw["sim_mix"], 97.5)],
        fmt="{:.2f}", marks={2}, left=190,
        xlab="spread of scores inside a play (1 = the distance from comedy to tragedy)")
    sd_rows = []
    for sp_, r in (("raw", raw), ("adj", adj)):
        sd_rows.append((SPACE_NAME[sp_], f"{r['sd_by']['Comedy'].mean():.2f}", f"{r['obs_sd']:.2f}",
                        f"{r['sd_by']['Tragedy'].mean():.2f}", pv(r["mw_c"]), pv(r["mw_t"]),
                        f"{r['sim_blend'].mean():.2f}&nbsp;({rng_(r['sim_blend'])})",
                        f"{r['sim_mix'].mean():.2f}&nbsp;({rng_(r['sim_mix'])})"))
    tail_rows = [(PLURAL[g_], f"{n_chars[g_]:,}", f"{adj['tails'][g_][0]:.1%}", f"{adj['tails'][g_][1]:.1%}",
                  f"{adj['both_by'][g_][0]} of {adj['both_by'][g_][1]} ({adj['both_by'][g_][0] / adj['both_by'][g_][1]:.0%})")
                 for g_ in GENRES]
    cm = adj["cl_mean"].sort_values()
    fig_axis = C.bars_svg([f"{int(k)} {names[int(k)]}" for k in cm.index], [float(v_) for v_ in cm.values],
                          fmt="{:+.1f}", marks={i for i, k in enumerate(cm.index) if int(k) in (0, K19)})
    third_rows = [
        ("Centre off the comedy&ndash;tragedy line, unadjusted space (share of the line's length)", f"{raw['off']:.2f}",
         f"{raw['off_null'].mean():.2f}", f"{np.percentile(raw['off_null'], 95):.2f}", pv(raw["p_off"])),
        ("The same, play-adjusted space", f"{adj['off']:.2f}", f"{adj['off_null'].mean():.2f}",
         f"{np.percentile(adj['off_null'], 95):.2f}", pv(adj["p_off"])),
        ("Tragicomedy told from comedy and tragedy by the cast profile (area under the curve)",
         f"{AUC['cast']['auc']:.2f}", f"{AUC['cast']['null']:.2f}", f"{AUC['cast']['hi']:.2f}", pv(AUC["cast"]["p"])),
        ("The same, by the play as a whole", f"{AUC['whole']['auc']:.2f}", f"{AUC['whole']['null']:.2f}",
         f"{AUC['whole']['hi']:.2f}", pv(AUC["whole"]["p"])),
    ]
    nb_rows = []
    for sp_, r in (("raw", raw), ("adj", adj)):
        for nm, lab_ in (("all", "all other plays"), ("other", "other authors' plays only")):
            nb_rows.append((f"{SPACE_NAME[sp_]}, {lab_}",) + tuple(
                f"{r['nbr'][nm][g_]['ratio']:.2f} ({pv(r['nbr'][nm][g_]['p'])})" for g_ in GENRES))
    lift_rows = [
        ("All characters whose play has a genre", L["all"]["plays"], f"{L['all']['in19']} of {L['all']['chars']}",
         f"{L['all']['lift'][K19]:.2f}", pv(L["all"]["p"][K19]), pv(L["all_dec"]["p"][K19])),
        (f"Comedy, tragedy and tragicomedy, {Y0} to {Y1}", L["per"]["plays"], f"{L['per']['in19']} of {L['per']['chars']}",
         f"{L['per']['lift'][K19]:.2f}", pv(L["per"]["p"][K19]), pv(L["per_dec"]["p"][K19])),
        ("The same, without plays credited to Fletcher or Massinger", L["no_fm"]["plays"],
         f"{L['no_fm']['in19']} of {L['no_fm']['chars']}", f"{L['no_fm']['lift'][K19]:.2f}",
         pv(L["no_fm"]["p"][K19]), pv(L["no_fm_dec"]["p"][K19])),
    ]
    lp = L["per_dec"]
    others = [k for k in np.argsort(-lp["lift"]) if k != K19][:3]

    # characters at the two ends, and a quotation pair from one play
    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ") in docs_text(cid), f"quotation not in corpus text: {cid}"
        return text
    q_low = quote("A11954.4::POMPEY", "Truly Sir, in my poor opinion they will too't then: if your worship will "
                  "take order for the drabs and the knaves, you needs not to fear the bawds.")
    q_high = quote("A11954.4::CLAUDIO", "I, but to die, and go we know not where, / To lie in cold obstruction, and "
                   "to rot, / This sensible warm motion, to become / A kneaded clod;")
    tcT = T[T.gc == "Tragicomedy"]
    sc = lambda cid: float(T.s_adj[T.character_id == cid].iloc[0])
    low_end = tcT.sort_values("s_adj").head(8)
    high_end = tcT.sort_values("s_adj", ascending=False).head(8)
    low_cl = tcT[tcT.s_adj < adj["q"][0]].cluster.value_counts()
    high_cl = tcT[tcT.s_adj > adj["q"][1]].cluster.value_counts()
    n_low, n_high = int(low_cl.sum()), int(high_cl.sum())
    mm = tcT[tcT.TCP == "A11954.4"].sort_values("s_adj")
    tc_authors = pg[pg.gc == "Tragicomedy"].auth.fillna("")
    n_mass, n_fl = int(tc_authors.str.contains("Massinger").sum()), int(tc_authors.str.contains("Fletcher").sum())
    words = T.groupby("gc").n_words.mean()
    n_cl_tc = int(A.cluster[A.genre.fillna("") == "Tragicomedy"].nunique())
    fs = tcT[tcT.TCP == "A00962"]
    fs_low, fs_high = int((fs.s_adj < adj["q"][0]).sum()), int((fs.s_adj > adj["q"][1]).sum())
    assert adj["tails"]["Tragicomedy"][0] > adj["tails"]["Comedy"][0] > 0, "low-end wording"
    assert adj["tails"]["Tragicomedy"][1] > adj["tails"]["Tragedy"][1] > 0, "high-end wording"
    assert LEAN["cast"]["lo"] < 0.02 and adj["hi"] > 0.95, "interval wording"
    # Corrected catalogue records (PROVENANCE_LOG Entry 022). Figures "before" are those of the page as published before.
    assert (int(n_plays["Comedy"]), int(n_plays["Tragedy"]), int(n_plays["Tragicomedy"])) == (109, 63, 27)
    assert adj["mw_c"] < 0.001 and pf(adj["mw_t"]) == "= 0.019", "the planned comparison"
    assert adj["both_by"]["Tragicomedy"] == (21, 27) and f"{adj['p_both']:.3f}" == "0.062"
    records_note = C.records_note(
        "One comedy and one tragedy among these texts are now in the comparison, with their right genre and date "
        f"({int(n_plays['Comedy'])} comedies and {int(n_plays['Tragedy'])} tragedies; 108 and 62 before). The tests fixed in "
        "advance read the same. Many figures moved a little, and two p moved further. The wider spread of a "
        "tragicomedy's cast against a tragedy's, the planned "
        f"comparison, has p {pf(adj['mw_t'])} (0.006 before). The share of tragicomedies with a part in both the lowest and "
        f"the highest tenth is {adj['both_by']['Tragicomedy'][0]} of {adj['both_by']['Tragicomedy'][1]} (22 of 27 before), and "
        f"its p is {adj['p_both']:.3f} (0.036 before), which is no longer below 0.05; part 4 now says so. That count was added "
        "after the results and is not one of the tests. Two other figures of the finding print differently: the "
        "characters of one tragedy stand 0.44 apart (0.45), and the spread of a cast is 4.3 for a tragicomedy against "
        "3.4 and 3.8 for a comedy and a tragedy (4.2 against 3.4 and 3.7). The rating is unchanged.",
        now=("(0.45 against 0.44;", "(4.3 against 3.4 and 3.8;"))

    body = f"""
<div class="finding"><b>Finding.</b> Both, at different levels. In manner of speech a
tragicomic character is a blend. On a scale where the comedy characters of {Y0} to {Y1}
average 0 and the tragedy characters 1, tragicomedy characters average {raw['pos']:.2f} (95%
interval {raw['lo']:.2f} to {raw['hi']:.2f}), and the characters of one tragicomedy stand as
close together as the characters of one tragedy ({raw['obs_sd']:.2f} against
{raw['sd_by']['Tragedy'].mean():.2f}; a cast divided between comic and tragic speakers would
give {raw['sim_mix'].mean():.2f}). In the kinds of speaker that a cast brings together, a
tragicomedy is not a blend. Its cast is spread more widely than the cast of a comedy or of a
tragedy ({adj['obs_sd']:.1f} against {adj['sd_by']['Comedy'].mean():.1f} and
{adj['sd_by']['Tragedy'].mean():.1f}; p {pf(adj['mw_c'])} and p {pf(adj['mw_t'])}): it has the
low parts of a comedy, mostly clowns, and the high parts of a tragedy, mostly grieving nobles
and romantic leads, at once. That is what Fletcher's definition of the kind allows. A third
element exists and is small.</div>
{records_note}

<h2>1. Question and claim</h2>
<p><b>RQ22 (status OPEN, signal):</b> "Tragicomedy lifts ×2.1 on the Fletcherian cluster — but
are tragicomic characters interpolated between comic and tragic regions at the individual
level, or a third thing?"</p>
<p><b>Claims tested.</b> Three readings are set against each other. <i>Blend:</i> each
tragicomic character stands between the comic and the tragic. <i>Mixture:</i> a tragicomedy
puts comic characters and tragic characters side by side. <i>A third thing:</i> tragicomic
characters have a place of their own, off the line that joins the other two.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Map</b>, with the genre menu set to Tragicomedy: the characters are found in
{"all 25" if n_cl_tc == 25 else str(n_cl_tc) + " of the 25"} clusters and have no region of
their own.</li>
<li><b>Cluster page</b> for {clink(names, K19)}: sort the roster by genre to see the
tragicomedy members that the register's signal counts.</li>
<li><b>Character pages</b>: read two parts of one play side by side, for example
{who(t, 'A11954.4::POMPEY')} and {who(t, 'A11954.4::CLAUDIO')}.</li>
<li>The site does not measure where a character stands between two genres. This study adds
that measure: <a href="rq22_tragicomedy_scores.csv">rq22_tragicomedy_scores.csv</a> gives it
for every character used here.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>Plays whose genre class is Comedy, Tragedy or Tragicomedy and whose date is {Y0} to {Y1}:
{int(n_plays['Comedy'])} comedies ({n_chars['Comedy']:,} clustered characters),
{int(n_plays['Tragedy'])} tragedies ({n_chars['Tragedy']:,}) and
{int(n_plays['Tragicomedy'])} tragicomedies ({n_chars['Tragicomedy']:,}). The genre class is
the head word of the first genre the metadata lists, so a "Pastoral Tragicomedy" counts as a
tragicomedy. {"One tragicomedy (" + "<i>" + str(left_out.title.iloc[0]) + "</i>, " + str(int(left_out.yg.iloc[0])) + ") is earlier and is left out. " if len(left_out) == 1 else ""}The
period is limited so that comedy and tragedy are measured in the decades in which the
tragicomedies were written.</p>
<p><b>The scale.</b> The comedy&ndash;tragedy axis is the direction from the average comedy
character to the average tragedy character. Every character gets a score on it: 0 is the
comedy average and 1 the tragedy average. Comedies and tragedies are scored by an axis built
without them (ten rounds, a tenth of the plays left out each time), and tragicomedies never
help to build it.</p>
<p><b>Two spaces.</b> The unadjusted space holds a character's speech as it stands, and so
includes the general manner of its play. The play-adjusted space has each play's own average
removed; what is left is the kind of speaker a character is within its play.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Where tragicomedy stands</h3>
{table(["Measure", "Position of tragicomedy (comedy 0, tragedy 1)", "95% interval", "How well the measure tells comedy from tragedy"], pos_rows, num=(1, 2, 3))}
<p class="muted">Intervals come from resampling plays {N_BOOT:,} times. The last column is the
share of comedy&ndash;tragedy pairs that the measure puts in the right order (0.5 is chance, 1 is
perfect). The two play-level rows were added after the first results and were not fixed in
advance: a model trained to tell comedies from tragedies gives each play a probability of
being a tragedy, and the position compares the tragicomedies' mean probability
({LEAN['cast']['tc']:.2f} from the cast, {LEAN['whole']['tc']:.2f} from the whole play) with
those of comedies ({LEAN['cast']['c']:.2f}, {LEAN['whole']['c']:.2f}) and tragedies
({LEAN['cast']['t']:.2f}, {LEAN['whole']['t']:.2f}) that the model had not seen.</p>
<p>By every measure the estimate for tragicomedy lies between the two. How far along depends
on the measure, from a third to two thirds of the way, and the intervals are wide. The
cast-profile model cannot exclude that tragicomedies stand with the comedies (its interval
reaches 0), and the play-adjusted measure of characters cannot exclude that they stand with
the tragedies (its interval reaches almost to 1).</p>
<p>Scores of single characters in the unadjusted space. Each panel is scaled to its own
tallest bar; scores beyond the ends are counted in the end bars.</p>
{figs_pos}

<h3>Blend or mixture: the spread inside a play</h3>
<p>If a tragicomedy set comic speakers beside tragic speakers, the scores inside one play would
be spread widely. If every character were shifted towards the middle, the spread would be that
of a comedy or a tragedy. Both predictions were simulated from the comedies' and tragedies' own
within-play differences, for casts of the tragicomedies' sizes.</p>
<div class="fig">{fig_sd}</div>
<p class="muted">Unadjusted space. Observed rows: mean over plays, with a 95% interval from
resampling plays. Predicted rows: mean and middle 95% of {N_SIM:,} simulations. The table
below gives both spaces. Its unit is the distance from the comedy average to the tragedy
average in each space; that distance is small in the play-adjusted space, which is why the
figures there are larger. p is from a Mann-Whitney test over plays.</p>
{table(["Space", "Comedies", "Tragicomedies", "Tragedies", "p, against comedies", "p, against tragedies", "Blend predicts", "Mixture predicts"], sd_rows, num=(1, 2, 3, 4, 5, 6, 7))}
<p>In the unadjusted space the two predictions are far apart, so the test can decide, and it
decides for the blend: a tragicomedy's characters are as close together as a tragedy's and
nowhere near the spread of a mixed cast. The whole cast moves towards the middle together.</p>
<p>In the play-adjusted space comedy and tragedy characters differ so little one by one that
the two predictions coincide, and the simulation cannot decide. The observed spread is
nevertheless wider in tragicomedies than in comedies or in tragedies. The next part looks at
that.</p>

<h3>Kinds of speaker: both ends at once</h3>
<p class="muted">This part was added after the first results and was not fixed in advance,
except for the comparison of spreads in the table above.</p>
<p>In the play-adjusted space the axis orders kinds of speaker. Each bar is the mean score of
a cluster's comedy and tragedy characters; the two coloured clusters are the ones most
over-represented in tragicomedy (see the last table).</p>
<div class="fig">{fig_axis}</div>
<p>The lowest tenth and the highest tenth are cut on the comedy and tragedy characters
together (scores below {adj['q'][0]:.1f} and above {adj['q'][1]:.1f}).</p>
{table(["Genre", "Characters", "In the lowest tenth", "In the highest tenth", "Plays with a part in both"], tail_rows, num=(1, 2, 3, 4))}
<p>Tragicomedy characters fall in the lowest tenth about as often as comedy characters do,
and in the highest tenth about as often as tragedy characters do; in both cases a little more
often. A tragicomedy has the low end of a comedy and the high end of a tragedy in one cast.
With genre labels shuffled among the plays of each decade, a share of plays with a part in
both tenths as high as the tragicomedies' occurs with p = {adj['p_both']:.3f}, so on this count
alone the tragicomedies are not clearly apart from the other plays.</p>
<p>The wider spread is the planned comparison, and it holds under three checks: when one axis
is used for all characters (tragicomedies {adj['alt']['one']['means']['Tragicomedy']:.2f},
comedies {adj['alt']['one']['means']['Comedy']:.2f}, tragedies
{adj['alt']['one']['means']['Tragedy']:.2f}; p {pf(adj['alt']['one']['p_c'])} and
p {pf(adj['alt']['one']['p_t'])}), when part length is removed from the score
({adj['alt']['nolen']['means']['Tragicomedy']:.2f}, {adj['alt']['nolen']['means']['Comedy']:.2f},
{adj['alt']['nolen']['means']['Tragedy']:.2f}; p {pf(adj['alt']['nolen']['p_c'])} and
p {pf(adj['alt']['nolen']['p_t'])}), and against comedies and tragedies of the same decades
({adj['obs_sd']:.2f} against {adj['dm'].mean():.2f}, p {pf(adj['p_dm'])}).</p>

<h3>A third thing?</h3>
{table(["Test", "Tragicomedy", "By chance, mean", "By chance, top 5% begins at", "p"], third_rows, num=(1, 2, 3, 4))}
<p class="muted">Rows 1 and 2: chance is {N_SETS:,} sets of {int(n_plays['Tragicomedy'])} comedies
and tragedies drawn from the tragicomedies' decades; such a set lies off the line only by
accident of sampling. Rows 3 and 4: the area under the curve is the share of pairs (one
tragicomedy, one other play) that the model puts in the right order; chance is the same model
with the tragicomedy label shuffled among plays {N_PERM} times; plays with {MIN_CAST} or more
clustered characters ({len(plays)} plays, {int(yb.sum())} tragicomedies).</p>
<p>The centre of tragicomic speech lies about halfway along the line and off it by
{raw['off']:.2f} of its length, where sampling alone gives {raw['off_null'].mean():.2f}. The
excess is real and small. A model can pick out tragicomedies from the manner of the whole play
to a moderate degree ({AUC['whole']['auc']:.2f}), and not reliably from the cast profile
({AUC['cast']['auc']:.2f}, p {pf(AUC['cast']['p'])}).</p>
<p>Neighbours. For each character, the 10 nearest characters from other plays were found
among the {len(T):,} characters of this study. The table gives how many times more often than
expected a neighbour belongs to the character's own genre (p in brackets, labels shuffled
among plays of a decade {N_SHUF:,} times).</p>
{table(["Space and neighbours counted", "Comedy", "Tragicomedy", "Tragedy"], nb_rows, num=(1, 2, 3))}
<p class="muted">The "other authors" rows were added after the first results. They leave out
neighbours from plays that share an author with the character's play. Authors are read from
the site's author field, or from the catalogue's author column where that field is empty;
{no_author} of the {len(pg)} plays have no author name in either and are treated as sharing
none. A tragicomedy character
has tragicomedy neighbours more often than chance, about as much as a tragedy character has
tragedy neighbours. This rules out the reading that tragicomic characters are comedy
characters and tragedy characters under another label. It does not separate a blend from a
third thing, because characters that stand between two regions are also each other's
neighbours.</p>
<p><b>What the third element is</b> {tag('lead')}. The direction in which tragicomedy lies
off the line points towards {", ".join(clink(names, int(k)) for k in th_cl.index[-3:][::-1])},
and away from {", ".join(clink(names, int(k)) for k in th_cl.index[:3])}. It is not peculiar
to plays labelled tragicomedy. Among comedies and tragedies it rises with date (correlation
with year {r_year:.2f}), and {n_ms} of the 10 comedies and tragedies that have most of it are
by Fletcher, Massinger or Shirley (first: <i>{top_other.title.iloc[0]}</i>). This is a
description made after the results, not a test.</p>

<h3>The register's signal</h3>
{table(["Compared with", "Tragicomedies", "Their characters in cluster 19", "Lift", "p, labels shuffled among plays", "p, shuffled within decades"], lift_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">Lift is the share of tragicomedy characters in the cluster divided by the
share of all the characters compared. The register's ×2.1 is recomputed here as
×{L['all']['lift'][K19]:.2f} (×{lift_all_clustered:.2f} against all clustered characters,
with or without a genre); the reason for the small difference was not traced.</p>
<p>The signal is there. Within {Y0} to {Y1} it is smaller, because {clink(names, K19)} is a
late cluster and so are the tragicomedies. In that period
{share19['Tragicomedy']:.1%} of tragicomedy characters are in the cluster, against
{share19['Comedy']:.1%} of comedy characters and {share19['Tragedy']:.1%} of tragedy
characters. Other clusters lifted in the same comparison:
{", ".join(f"{clink(names, int(k))} ×{lp['lift'][k]:.2f} (p {pf(lp['p'][k])})" for k in others)}.
{"No cluster passes" if not bh else "Clusters passing"} correction over the 25 clusters{"" if not bh else ": " + ", ".join(str(k) for k in bh)}.</p>

<h2>5. Characters</h2>
<p><i>Measure for Measure</i> is a tragicomedy in the metadata. On the play-adjusted axis its
parts run from {who(t, mm.character_id.iloc[0], year=False)} ({mm.s_adj.iloc[0]:+.1f}) to
{who(t, mm.character_id.iloc[-1], year=False)} ({mm.s_adj.iloc[-1]:+.1f}), with
{who(t, 'A11954.4::ANGELO', year=False)} at {sc('A11954.4::ANGELO'):+.1f} and
{who(t, 'A11954.4::ISABELLA', year=False)} at {sc('A11954.4::ISABELLA'):+.1f}.</p>
<div class="quote-pair">
<blockquote>"{q_low}"<cite>Pompey, <i>Measure for Measure</i> (corpus text, TCP A11954);
cluster {clink(names, 0)}; score {sc('A11954.4::POMPEY'):+.1f}</cite></blockquote>
<blockquote>"{q_high}"<cite>Claudio, <i>Measure for Measure</i> (corpus text, TCP A11954);
cluster {clink(names, 5)}; score {sc('A11954.4::CLAUDIO'):+.1f}</cite></blockquote>
</div>
{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p><b>Low end</b> of the tragicomedies ({n_low} characters in the lowest tenth;
{", ".join(f"{int(v_)} in {clink(names, int(k))}" for k, v_ in low_cl.head(2).items())}):
{", ".join(who(t, c_) for c_ in low_end.character_id)}.</p>
<p><b>High end</b> ({n_high} characters in the highest tenth;
{", ".join(f"{int(v_)} in {clink(names, int(k))}" for k, v_ in high_cl.head(3).items())}):
{", ".join(who(t, c_) for c_ in high_end.character_id)}.</p>

<h2>6. Criticism</h2>
<blockquote>Guarini rightly argues that there is no question, in the tragi-comedy he is
seeking to define, of a mere compound of the unchanged elements of tragedy and comedy; for
these are not found in tragi-comedy as entire forms, but only as qualities that, like heat and
cold, moist and dry, in interaction lose their own proper forms and conspire to make new ones.
Copper and tin are mixed to make bronze; but bronze is different from
either.<cite>Madeleine Doran, <i>Endeavors of Art</i> (1954), p. 207</cite></blockquote>
<p><b>Prediction.</b> If English tragicomedy is what Guarini describes, its characters should
not divide into comic ones and tragic ones (no "mere compound"), and the whole should differ
somewhat from both. <b>Observed.</b> In manner of speech the first holds: the cast of a
tragicomedy stands together between comedy and tragedy, and a divided cast is excluded. The
second holds only to a small degree: most of what distinguishes tragicomic speech lies on the
line between the two.</p>
<blockquote>A tragi-comedy is not so called in respect of mirth and killing, but in respect it
wants deaths, which is enough to make it no tragedy, yet brings some near it, which is enough
to make it no comedy, which must be a representation of familiar people, with such kind of
trouble as no life be questioned; so that a god is as lawful in this as in tragedy, and mean
people as in a comedy.<cite>John Fletcher, the definition prefixed to <i>The Faithful
Shepherdess</i>, as quoted in Doran, <i>Endeavors of Art</i>, p. 209</cite></blockquote>
<blockquote>It is interesting to note, however, that in Fletcher&rsquo;s reduction of Guarini
to a brief formula, the subtler points have fallen out and prominence is given to social
position and ending, the key points in the old conventionalized formulae for tragedy and
comedy.<cite>Doran, <i>Endeavors of Art</i>, p. 209</cite></blockquote>
<p><b>Prediction.</b> Fletcher's definition has two parts. The first concerns the action (no
deaths, but some brought near death), which a measure of speech cannot test. The second
concerns persons: a tragicomedy may take its high persons from tragedy and its mean people
from comedy. If playwrights did so, a tragicomedy's cast should reach to both ends of the
scale of persons. <b>Observed.</b> The casts do reach to both ends, more than the casts of
comedies or tragedies: clowns at one end, grieving nobles and romantic leads at the other.
<i>The Faithful Shepherdess</i> itself has {fs_low} of its {len(fs)} clustered parts in the
lowest tenth and {fs_high} in the highest.</p>
<p>The two statements describe different things, and the two spaces separate them. Guarini's
blend is found in the manner that a whole play shares. Fletcher's persons from both kinds are
found in the differences between the speakers of one play.</p>

<h2>7. Evidence</h2>
<p>Part 4: six tables and three figures. Scores of all {len(T):,} characters in both spaces:
<a href="rq22_tragicomedy_scores.csv">rq22_tragicomedy_scores.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported: blend, in manner of speech.</b> The test had two distinct predictions and
the result fits one of them.</li>
<li><b>Supported with a caution: both ends, in kinds of speaker.</b> The wider spread was a
planned comparison. Describing it by the two tenths, and the checks on it, came after the
results.</li>
<li><b>Qualified: a third thing.</b> Small, and shared with the comedies and tragedies of the
same playwrights and years. It may be the manner of a school or a period more than of a
genre.</li>
<li><b>Labels.</b> {int(n_plays['Tragicomedy'])} plays carry the label, one label for each
play, from the catalogue. Plays that critics call tragicomedies but the metadata calls
comedies or romances are not counted as tragicomedies here.</li>
<li><b>Few authors.</b> {n_mass} of the tragicomedies are Massinger's and {n_fl} have
Fletcher's name. The neighbour result holds without same-author neighbours, and the lift on
cluster 19 holds without Fletcher's and Massinger's plays; the other tests were not repeated
without them.</li>
<li><b>What the axis measures</b> is not known in detail. In the unadjusted space it may owe
much to verse and prose, or to subject matter. In the play-adjusted space it orders kinds of
speaker from clowns to romantic leads, which is close to an order of rank and style.</li>
<li><b>Part length.</b> Tragicomedy parts are longer on average ({words['Tragicomedy']:,.0f}
words against {words['Comedy']:,.0f} in comedy and {words['Tragedy']:,.0f} in tragedy). The
spread result holds with part length removed from the score.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Plays, axis and tests fixed before looking", "Yes for tests 1 to 4; the part on the two ends and four checks were added afterwards and are marked"),
    ("The main test could have failed either way", f"Yes in the unadjusted space: blend predicts {raw['sim_blend'].mean():.2f}, mixture {raw['sim_mix'].mean():.2f}, observed {raw['obs_sd']:.2f}"),
    ("Units are plays, not characters", "Yes: intervals and tests resample or shuffle whole plays"),
    ("Period and authorship considered", "Period: yes, decade-matched controls. Authorship: in part"),
    ("Enough cases", f"Limited: {int(n_plays['Tragicomedy'])} tragicomedies"),
    ("Engages named criticism", "Yes: Guarini's account and Fletcher's definition, both from Doran, with pages"),
], ("promising", "The question gets a two-part answer that fits the two period accounts of the kind: the play's manner is a blend, as Guarini has it, and its cast is drawn from both ends, as Fletcher has it. The second part should be tested again, with the test fixed in advance, on other plays or other genre labels before it is used as a finding."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq22_tragicomic_blends.py</code> (with <code>common.py</code>).</li>
<li>Criticism: Madeleine Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i>
(Madison: University of Wisconsin Press, 1954), pp. 207 and 209.</li>
<li>Related: <a href="rq21-genre-from-cast.html">RQ21</a> (genre from the cast),
<a href="rq16-late-institutions.html">RQ16</a> (cluster 19 and the late drama).</li>
</ul>"""
    C.page(SLUG, "Are tragicomic characters blends of the comic and the tragic?", "RQ22", body, "RQ22")


if __name__ == "__main__":
    main()
