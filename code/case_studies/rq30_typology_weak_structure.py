"""Case study — RQ30: What is a defensible typology when cluster structure is weak?

Builds docs/case-studies/rq30-typology-weak-structure.html,
docs/case-studies/rq30_cores.csv and docs/case-studies/rq30_null_worlds.csv.
Read-only with respect to data/.

What had been seen before the rules below were written
  RQ1 (published): silhouette 0.02; five refits agree with the site's
  partition at 0.27 to 0.32 (adjusted Rand index); a member keeps on average
  32% of its cluster-mates; four clusters hold together and four do not.
  While the running time of a refit was measured for this study, one refit
  (seed 1) was compared with the site's partition (0.32) and with a refit on
  100 principal components (0.29). Nothing had been computed about cores, about
  a space without types, about outside labels or about the whole-document
  vectors.

The method under test (the project's notes of July 2026 call it "consensus
cores": many seeds, a table of how often two parts share a cluster, stable
cores)
  Refits      k-means, k = 25, n_init = 10, seeds 1 to 50, on the 6,466
              clustered parts in the play-adjusted space (the site's space).
  Together    for two parts: the share of the 50 refits in which they are in
              the same cluster.
  Core        two parts are tied if they are together in at least 90% of the
              refits. A core is a group of parts connected by such ties, with
              at least 10 members. A part in no core is a border part.
  The rule does not use the site's own partition (seed 42), so it can be
  applied to any space.

Tests fixed before any of them was run
  1. Against a space without types. Two kinds of made-up space keep the
     overall shape of the real one and have no types in them:
       normal    each principal component of the real space is replaced by
                 normal noise of the same spread;
       shuffled  the values of each principal component are shuffled among
                 the parts, each component by itself (this keeps the exact
                 distribution of every component and breaks every link
                 between components).
     Each made-up space is put on the unit sphere like the real one.
     (a) Agreement between refits (mean adjusted Rand index over the pairs of
         5 refits) in 10 normal and 10 shuffled spaces, beside the same
         figure for the first 5 refits of the real space.
     (b) Cores by the rule above (50 refits) in 2 normal and 2 shuffled
         spaces: number of cores, share of parts in a core.
     The method has something to find if the real space is above every
     made-up space on (a) and on the share of parts in a core.
  2. What the cores are. Number and size; share of the parts in a core; for
     each core the site cluster most of its members belong to and how many
     belong to it; how many site clusters have no core.
  3. Outside labels. Two labels that the space was not built from: the gender
     of the part and its rank (servant, royal, noble, gentry, commoner), both
     read from the part's line in the Wiggins catalogue (rules of RQ27 and
     RQ28). For each label: how well the site cluster of a part tells its
     label, measured as the share of the label's uncertainty that the cluster
     removes (mutual information divided by the entropy of the label), among
     core parts and among border parts, at equal numbers (the larger group is
     cut down at random to the size of the smaller, 200 draws), with an
     interval from resampling plays. Cores "carry the types" if the figure is
     higher among core parts for both labels and the interval of the
     difference excludes zero.
  4. Cores and typicality. The site already ranks the members of a cluster by
     typicality. (a) How well typicality tells a core part from a border part
     (share of pairs in the right order; 0.5 is chance), inside clusters.
     (b) Test 3 repeated with "the most typical members" in place of core
     parts: in each cluster as many members as the cluster has core parts,
     taken from the top of the typicality list. If (a) is above 0.9 and (b)
     gives the same figures as test 3, the cores add nothing to typicality.
  5. Another number of clusters. 20 refits at k = 15 and 20 at k = 40. Of the
     pairs of parts that are in one core at k = 25, the share that are
     together in at least 90% of the refits at k = 15 and at k = 40; the same
     share for pairs of border parts that share a site cluster.
  6. Another representation. The whole-document vectors of the same parts
     (one vector for the whole part, not the mean of its chunks;
     data/embeddings_wholedoc.npy), adjusted for play and length in the same
     way, 50 refits. Of the pairs of parts in one core of the site's space,
     the share that are together in at least 90%, and in at least 50%, of the
     refits there; the same for pairs of border parts that share a site
     cluster, and for all pairs of parts.

Rating rule (fixed in advance)
  strong     test 1 holds, cores carry more of both outside labels (test 3),
             and more than half of the core pairs stay together in at least
             50% of the refits of the other representation (test 6);
  promising  test 1 holds and one of the other two fails or is mixed;
  weak       test 1 fails.
  The question also asks whether the method can be argued for other corpora.
  One corpus cannot show that; the page says so whatever the rating.

Changed after the first run (said on the page)
  Tests 3 and 4(b), the interval. The rule says "an interval from resampling
  plays" and does not say how. The first run resampled plays with repeats
  (1,000 times) and cut the larger group down inside each resample. With this
  measure that is wrong: a part that is drawn twice raises the measure, and
  the group that is not cut down keeps more repeated parts than the group
  that is cut down. The fault showed in the output: for rank the interval of
  the figure for core parts (0.209 to 0.275) did not contain the figure
  itself (0.199). The intervals now come from 1,000 half-samples of the
  plays (half of the plays, drawn without repeats; the figure plus and minus
  1.96 times the standard deviation of the half-sample values). The kind of
  interval was chosen before the half-samples were run. With the first
  method the interval of the difference excluded zero for both labels; with
  the second it reaches zero for gender. The first method is kept in the
  script (label_test) so that its figures can be made again.

Added after the results were seen (marked on the page; not fixed in advance)
  a. Other lines for a tie (80% and 95% in place of 90%), in the real space
     and in the four made-up spaces that have 50 refits.
  b. Random picks: in each site cluster as many members as it has core
     parts, taken at random, 1,000 times, as a second check on test 3.
  c. The difference between core parts and the most typical members, with
     an interval.
  d. What a core is made of: the share of pairs of one core that are tied
     directly; the number of parts with no tie; the length of core and
     border parts; the largest part of each play.
  e. The share of pairs together in at least 50% of the refits at k = 15
     and k = 40 (the rule for test 5 names 90% only).
  f. The cores of the whole-document space itself.
  g. A comparison with the stability table of RQ1.
  h. The mean agreement over the pairs of the first ten refits, for the
     spaces that have 50.
  i. Length in the second representation: how well the first five principal
     components of each adjusted space give the length of a part (R-squared,
     the measure of code/04_cluster.py), and test 6 again for the pairs of
     one core whose two parts are of similar length and for the pairs whose
     parts differ more (cut at the median difference in the logarithm of the
     number of words). Added on 2026-12-08, after RQ31 had shown that the
     whole-document vectors keep more of the length of a part.

Rating when the rule is silent
  The rule has no line for "test 1 holds and neither of the other two
  conditions is met". It had been decided before the tests were run to give
  the lower rating in a case that the rule did not cover. That decision was
  not in the committed header; the page says so.

The first run of this script makes 440 refits and takes about an hour. They
are kept in code/case_studies/.cache, and later runs take about a minute.

Usage:  python code/case_studies/rq30_typology_weak_structure.py
"""
from __future__ import annotations

import html
import itertools
import re
import warnings

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, table, clink

SLUG = "rq30-typology-weak-structure"
K, R, TIE, MIN_CORE = 25, 50, 0.90, 10
SEEDS = tuple(range(1, R + 1))
NULL_A = [("normal", 100 + i) for i in range(10)] + [("shuffled", 200 + i) for i in range(10)]
NULL_B = [("normal", 100), ("normal", 101), ("shuffled", 200), ("shuffled", 201)]
N_DRAW, N_BOOT = 200, 1000              # equal-number draws; resamples with repeats (first run)
N_HALF, N_CUT, N_PICK = 1000, 5, 1000   # half-samples of plays; cuts in each; random picks
OTHER_TIES = (0.80, 0.95)               # addition a
RANKS = ["servant", "royal", "noble", "gentry", "commoner"]
# Parts named in the prose of the page; the script asserts where each of them stands.
CLOWNS = ["A11954.10::TOUCHSTONE", "A11954.5::DROMIO OF SYRACUSE", "A11954.14::AUTOLYCUS",
          "A11954.2::LANCE", "A11954.12::LAVACHE"]
RULERS = ["A11954.30::BRUTUS", "A11975::HENRY", "A11966::HOTSPUR"]
_PCA = {}


# ----------------------------------------------------------------------
# the method
# ----------------------------------------------------------------------
def null_space(X, kind, seed):
    """A made-up space with the overall shape of X and no types in it (test 1)."""
    if "p" not in _PCA:
        mu = X.mean(0, dtype=np.float64)
        U, s, Vt = np.linalg.svd(X.astype(np.float64) - mu, full_matrices=False)
        _PCA["p"] = (mu, U * s, Vt)
    mu, Z, Vt = _PCA["p"]
    rng = np.random.default_rng(seed)
    if kind == "normal":
        Zn = rng.standard_normal(Z.shape) * Z.std(0)
    else:
        Zn = np.column_stack([rng.permutation(Z[:, j]) for j in range(Z.shape[1])])
    return C.c4.l2((Zn @ Vt + mu).astype(np.float32))


def together(L):
    """For every pair of parts: the number of the refits in L in which they share a cluster."""
    n = L.shape[1]
    Cn = np.zeros((n, n), dtype=np.uint8)
    for lab in L:
        Cn += (lab[:, None] == lab[None, :])
    return Cn


def need(share, r):
    return int(np.ceil(share * r - 1e-9))


def cores(Cn, r, tie=TIE, min_core=MIN_CORE):
    """0 for a border part; 1, 2, ... for the cores, the largest first."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    A = Cn >= need(tie, r)
    np.fill_diagonal(A, False)
    nc, comp = connected_components(csr_matrix(A), directed=False)
    size = np.bincount(comp, minlength=nc)
    keep = np.where(size >= min_core)[0]
    order = keep[np.argsort(-size[keep], kind="stable")]
    core = np.zeros(len(comp), dtype=int)
    for i, c in enumerate(order, 1):
        core[comp == c] = i
    return core


def core_stats(c):
    return dict(cores=int(c.max()), in_core=float((c > 0).mean()),
                largest=int(np.bincount(c)[1:].max()) if c.max() else 0)


def mean_ari(L):
    from sklearn.metrics import adjusted_rand_score
    return float(np.mean([adjusted_rand_score(a, b) for a, b in itertools.combinations(L, 2)]))


def info_share(cl, lab):
    """Mutual information of cluster and label divided by the entropy of the label."""
    a, b = pd.factorize(cl)[0], pd.factorize(lab)[0]
    M = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(M, (a, b), 1)
    P = M / M.sum()
    pc, pl = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    nz = P > 0
    mi = float((P[nz] * np.log(P[nz] / (pc @ pl)[nz])).sum())
    h = float(-(pl[pl > 0] * np.log(pl[pl > 0])).sum())
    return mi / h if h > 0 else float("nan")


def label_test(cl, lab, inside, pid, seed):
    """Test 3 for one label. inside: boolean, the group under test (core parts, or the most
    typical members); the other parts are compared with it at equal numbers (N_DRAW draws).
    chance_*: the same figure with the labels shuffled inside the group.
    rep_*: the intervals of the first run, from N_BOOT resamples of plays WITH repeats. They are
    biased for this measure (see the docstring) and are kept only so that the figures of the
    first run, which the page reports, can be made again."""
    known = pd.notna(lab)
    rng = np.random.default_rng(seed)
    A, Bd = np.where(known & inside)[0], np.where(known & ~inside)[0]
    n = min(len(A), len(Bd))
    fa, fb, ca, cb = [], [], [], []
    for _ in range(N_DRAW):
        a = rng.choice(A, n, replace=False) if len(A) > n else A
        b = rng.choice(Bd, n, replace=False) if len(Bd) > n else Bd
        fa.append(info_share(cl[a], lab[a])); fb.append(info_share(cl[b], lab[b]))
        ca.append(info_share(cl[a], rng.permutation(lab[a]))); cb.append(info_share(cl[b], rng.permutation(lab[b])))
    up = np.unique(pid[known])
    rows = {p: np.where(known & (pid == p))[0] for p in up}
    bs = []
    for _ in range(N_BOOT):
        idx = np.concatenate([rows[p] for p in rng.choice(up, len(up))])
        a, b = idx[inside[idx]], idx[~inside[idx]]
        m = min(len(a), len(b))
        a = rng.choice(a, m, replace=False) if len(a) > m else a
        b = rng.choice(b, m, replace=False) if len(b) > m else b
        x, y = info_share(cl[a], lab[a]), info_share(cl[b], lab[b])
        bs.append((x, y, x - y))
    bs = np.array(bs)
    q = lambda k: (float(np.percentile(bs[:, k], 2.5)), float(np.percentile(bs[:, k], 97.5)))
    return dict(n_in=len(A), n_out=len(Bd), n=n, inside=float(np.mean(fa)), outside=float(np.mean(fb)),
                chance_in=float(np.mean(ca)), chance_out=float(np.mean(cb)),
                diff=float(np.mean(fa) - np.mean(fb)), rep_in=q(0), rep_out=q(1), rep_diff=q(2))


def equal_n(cl, lab, A, B, rng, cuts):
    """Mean over `cuts` equal-number cuts of the information share in group A and in group B."""
    n = min(len(A), len(B))
    xa, xb = [], []
    for _ in range(cuts):
        a = rng.choice(A, n, replace=False) if len(A) > n else A
        b = rng.choice(B, n, replace=False) if len(B) > n else B
        xa.append(info_share(cl[a], lab[a])); xb.append(info_share(cl[b], lab[b]))
    return float(np.mean(xa)), float(np.mean(xb))


def half_samples(cl, lab, flags, pid, seed):
    """Half of the plays, drawn without repeats, N_HALF times. flags: name -> boolean (the group
    under test). For each name an array (N_HALF, 3): inside, outside, difference."""
    known = pd.notna(lab)
    rng = np.random.default_rng(seed)
    up = np.unique(pid[known])
    out = {k: [] for k in flags}
    for _ in range(N_HALF):
        keep = np.zeros(pid.max() + 1, bool)
        keep[rng.choice(up, len(up) // 2, replace=False)] = True
        idx = np.where(known & keep[pid])[0]
        for k, f in flags.items():
            x, y = equal_n(cl, lab, idx[f[idx]], idx[~f[idx]], rng, N_CUT)
            out[k].append((x, y, x - y))
    return {k: np.array(v) for k, v in out.items()}


def random_picks(cl, lab, per_cluster, seed):
    """Addition b. In each site cluster as many members as it has core parts, taken at random,
    N_PICK times. Array (N_PICK, 3): inside, outside, difference (one equal-number cut each)."""
    known = pd.notna(lab)
    rng = np.random.default_rng(seed)
    members = {c: np.where(cl == c)[0] for c in np.unique(cl)}
    kn = np.where(known)[0]
    out = []
    for _ in range(N_PICK):
        f = np.zeros(len(cl), bool)
        for c, k in per_cluster.items():
            if k:
                f[rng.choice(members[c], k, replace=False)] = True
        x, y = equal_n(cl, lab, kn[f[kn]], kn[~f[kn]], rng, 1)
        out.append((x, y, x - y))
    return np.array(out)


def pair_share(Cn, r, mask, thr):
    return float((Cn[mask] >= need(thr, r)).mean())


# ----------------------------------------------------------------------
# the computation
# ----------------------------------------------------------------------
def compute():
    import rq28_service_and_genre as rq28
    from scipy.stats import spearmanr
    from sklearn.metrics import adjusted_rand_score
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    X = sp["adj"][m]
    Xw = C.site_adjust(np.load(C.config.DATA_DIR / "embeddings_wholedoc.npy"))[m]
    n = len(T)
    cl = T.cluster.values.astype(int)
    pid = pd.factorize(T.TCP.values)[0]
    r = dict(t=t, T=T, names=names, n=n, cl=cl)

    # the refits of the real space, and its cores
    L = C.kmeans_fits(X, K, SEEDS)
    Cn = together(L)
    core = cores(Cn, R)
    inside = core > 0
    r.update(core=core, site_ari=[float(adjusted_rand_score(cl, l)) for l in L])

    # test 1
    w = [dict(space="real", kind="real", seed=0, agreement5=mean_ari(L[:5]), agreement10=mean_ari(L[:10]), **core_stats(core))]
    other = {tie: {"real": core_stats(cores(Cn, R, tie=tie))} for tie in OTHER_TIES}
    for kind, seed in NULL_A:
        Xn = null_space(X, kind, seed)
        row = dict(space=f"{kind} {seed}", kind=kind, seed=seed, agreement5=mean_ari(C.kmeans_fits(Xn, K, SEEDS[:5])))
        if (kind, seed) in NULL_B:
            Ln = C.kmeans_fits(Xn, K, SEEDS)
            Cx = together(Ln)
            row.update(agreement10=mean_ari(Ln[:10]), **core_stats(cores(Cx, R)))
            for tie in OTHER_TIES:
                other[tie][f"{kind} {seed}"] = core_stats(cores(Cx, R, tie=tie))
            del Cx
        w.append(row)
    r.update(W=pd.DataFrame(w), other=other)

    # test 2
    rows, cen = [], np.zeros(n)
    for c in range(1, core.max() + 1):
        mem = np.where(core == c)[0]
        sub = Cn[np.ix_(mem, mem)].astype(float) / R
        cen[mem] = (sub.sum(1) - 1) / (len(mem) - 1)
        vc = pd.Series(cl[mem]).value_counts()
        rows.append(dict(core=c, size=len(mem), main=int(vc.index[0]), in_main=int(vc.iloc[0]),
                         clusters=int(len(vc)), plays=int(len(set(pid[mem])))))
    ties = (Cn >= need(TIE, R)).sum(1) - 1
    r.update(CO=pd.DataFrame(rows), cen=cen, no_tie=int((ties == 0).sum()),
             tied_no_core=int(((ties > 0) & ~inside).sum()),
             by_cluster=pd.Series(cl[inside]).value_counts().reindex(range(K), fill_value=0),
             size_cluster=pd.Series(cl).value_counts().reindex(range(K), fill_value=0))

    # tests 3 and 4
    T["own"] = T.character_id.str.split("::").str[1]
    rank = np.array([rq28.rank_of(l, o) for l, o in zip(T.role_line, T.own)], dtype=object)
    gender = np.where(T.gender.isin(["female", "male"]), T.gender, None).astype(object)
    typ = T.centroid_sim.values.astype(float)
    typical = np.zeros(n, bool)
    for c in range(K):
        k_ = int((inside & (cl == c)).sum())
        mem = np.where(cl == c)[0]
        typical[mem[np.argsort(-typ[mem], kind="stable")[:k_]]] = True
    per_cluster = {c: int((inside & (cl == c)).sum()) for c in range(K)}
    r.update(rank=rank, gender=gender, typical=typical)
    r["t3"] = {"gender": label_test(cl, gender, inside, pid, 30), "rank": label_test(cl, rank, inside, pid, 31)}
    r["t4b"] = {"gender": label_test(cl, gender, typical, pid, 30), "rank": label_test(cl, rank, typical, pid, 31)}
    r["half"] = {"gender": half_samples(cl, gender, {"core": inside, "typical": typical}, pid, 40),
                 "rank": half_samples(cl, rank, {"core": inside, "typical": typical}, pid, 41)}
    r["picks"] = {"gender": random_picks(cl, gender, per_cluster, 50), "rank": random_picks(cl, rank, per_cluster, 51)}
    num = den = 0.0
    for c in range(K):
        a, b = typ[inside & (cl == c)], typ[~inside & (cl == c)]
        if len(a) and len(b):
            num += C.auc(a, b) * len(a) * len(b); den += len(a) * len(b)
    r.update(auc_typ=num / den, overlap=float((typical & inside).sum() / inside.sum()))

    # tests 5 and 6
    up = np.triu(np.ones((n, n), bool), 1)
    same_core = (core[:, None] == core[None, :]) & inside[:, None] & up
    border_cl = (cl[:, None] == cl[None, :]) & ~inside[:, None] & ~inside[None, :] & up
    groups = (("core", same_core), ("border", border_cl), ("all", up))
    r["pairs"] = dict(core=int(same_core.sum()), border=int(border_cl.sum()), all=int(up.sum()))
    out = {"real": {(g, thr): pair_share(Cn, R, mk, thr) for g, mk in groups for thr in (0.9, 0.5)}}
    for name_, M, k_, seeds in (("k15", X, 15, SEEDS[:20]), ("k40", X, 40, SEEDS[:20]), ("whole", Xw, K, SEEDS)):
        Lk = C.kmeans_fits(M, k_, seeds)
        Ck = together(Lk)
        out[name_] = {(g, thr): pair_share(Ck, len(seeds), mk, thr) for g, mk in groups for thr in (0.9, 0.5)}
        if name_ == "whole":
            cw = cores(Ck, len(seeds))
            r["whole"] = dict(agreement5=mean_ari(Lk[:5]), both=float(((cw > 0) & inside).sum() / inside.sum()),
                              **core_stats(cw))
            # addition i: length in the two adjusted spaces, and test 6 by the difference in length of a pair
            logw = np.log(T.n_words.values.astype(float))
            dl = np.abs(logw[:, None] - logw[None, :])
            cut = float(np.median(dl[same_core]))
            near, far = same_core & (dl <= cut), same_core & (dl > cut)
            lw_core = logw[cw > 0]
            r["length"] = dict(cut=cut, ratio=float(np.exp(cut)), n_near=int(near.sum()), n_far=int(far.sum()),
                               near=pair_share(Ck, len(seeds), near, 0.5), far=pair_share(Ck, len(seeds), far, 0.5),
                               near_site=pair_share(Cn, R, near, 0.5), far_site=pair_share(Cn, R, far, 0.5),
                               r2_site=float(C.c4.length_r2(X, logw)), r2_whole=float(C.c4.length_r2(Xw, logw)),
                               # how far the cores of each space sort the parts by length: share of the variance of
                               # log words that lies between cores (core parts only)
                               eta_site=float(C.eta2(logw[inside], core[inside])), eta_whole=float(C.eta2(lw_core, cw[cw > 0])))
            del dl, near, far
        del Ck
    r["t56"] = out

    # additions d and g
    w_ = T.n_words.values
    lead = T.loc[T.groupby("TCP").n_words.idxmax()].index.values
    st = pd.read_csv(C.OUT_DIR / "rq01_cluster_stability.csv").set_index("cluster")
    share_cl = (r["by_cluster"] / r["size_cluster"])
    r.update(words_core=float(np.median(w_[inside])), words_border=float(np.median(w_[~inside])),
             n_plays=int(T.TCP.nunique()), lead_in=int(inside[lead].sum()),
             rq1_rho=float(spearmanr(st.mean_share_of_mates_kept.reindex(range(K)).values, share_cl.values)[0]),
             ties=ties)
    return r


# ----------------------------------------------------------------------
# the page
# ----------------------------------------------------------------------
def pct(v, d=0):
    return f"{100 * v:.{d}f}%"


def sg(v, d=3):
    return f"{v:.{d}f}".replace("-", "&minus;")


def main():
    import rq06_landmark_origins as rq6
    OUT = C.OUT_DIR
    r = compute()
    t, T, names, n, cl, core = r["t"], r["T"], r["names"], r["n"], r["cl"], r["core"]
    inside = core > 0
    W, CO = r["W"], r["CO"]
    assert n == 6466 and len(SEEDS) == 50

    def published(name, *phrases):
        """Each phrase taken from a page already published must still stand on it."""
        pth = OUT / f"{name}.html"
        txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", pth.read_text(encoding="utf-8"))).split())
        for ph in phrases:
            assert ph in txt, f"{name} no longer says: {ph}"

    published("rq01-types-or-continuum", "silhouette 0.02 at every k tried", "0.27 to 0.32 on the adjusted Rand index",
              "only 32% of a character's cluster-mates", "the system of rigidly defined types",
              "intelligible descriptive vocabulary", "Four regions hold together across refits")
    published("rq04-organizing-axes", "nature (sex, nation, age) and fortune (rank, wealth)")
    log = " ".join((C.ROOT / "PROVENANCE_LOG.md").read_text(encoding="utf-8").split())
    i_ = log.index("Proposed but NOT implemented:")
    assert "consensus clustering" in log[i_:i_ + 400] and "### 7. Open items" in log[:i_]
    # the five refits of RQ1 are the first five here
    assert round(min(r["site_ari"][:5]), 2) == 0.27 and round(max(r["site_ari"][:5]), 2) == 0.32

    # ---------------- test 1
    real = W.iloc[0]
    nul = W[W.kind != "real"]
    nb = nul[nul.cores.notna()]
    assert len(nul) == 20 and len(nb) == 4
    a_real, a_lo, a_hi = float(real.agreement5), float(nul.agreement5.min()), float(nul.agreement5.max())
    t1 = a_real > a_hi and real.in_core > nb.in_core.max()
    n_cores, n_in = int(real.cores), int(inside.sum())
    assert t1 and n_cores == 21 and n_in == 1222 and nb.in_core.max() < 0.01
    assert int(nb.cores.min()) == 1 and int(nb.cores.max()) == 4
    assert f"{a_real:.2f}" == "0.29" and f"{a_lo:.2f}" == "0.18" and f"{a_hi:.2f}" == "0.21"
    kinds = {"normal": "Normal noise", "shuffled": "Shuffled components"}
    rng_a = {k: (float(nul[nul.kind == k].agreement5.min()), float(nul[nul.kind == k].agreement5.mean()),
                 float(nul[nul.kind == k].agreement5.max())) for k in kinds}
    fig_a = C.bars_svg(["The real space"] + [f"{kinds[k]}: 10 spaces ({rng_a[k][0]:.2f} to {rng_a[k][2]:.2f})" for k in kinds],
                       [a_real] + [rng_a[k][1] for k in kinds], fmt="{:.2f}", marks={0}, left=300)
    lab_b = ["The real space"] + [f"{kinds[x.kind]}, space {i % 2 + 1}" for i, x in enumerate(nb.itertuples())]
    fig_b = C.bars_svg(lab_b, [100 * real.in_core] + [100 * v for v in nb.in_core], fmt="{:.1f}%", marks={0}, left=300)
    t1_rows = [["The real space", "1", f"{a_real:.3f}", f"{real.agreement10:.3f}", n_cores, pct(real.in_core, 1), int(real.largest)]]
    for k in kinds:
        s = nul[nul.kind == k]
        t1_rows.append([f"{kinds[k]}, 10 spaces", "10", f"{s.agreement5.min():.3f} to {s.agreement5.max():.3f}", "", "", "", ""])
        for i, x in enumerate(s[s.cores.notna()].itertuples(), 1):
            t1_rows.append([f"&nbsp;&nbsp;{kinds[k]}, space {i} (50 refits)", "1", f"{x.agreement5:.3f}", f"{x.agreement10:.3f}",
                            int(x.cores), pct(x.in_core, 1), int(x.largest)])
    oth = r["other"]
    thr_rows = []
    for tie in (0.80, TIE, 0.95):
        if tie == TIE:
            d = {"real": core_stats(core), **{x.space: dict(cores=int(x.cores), in_core=float(x.in_core), largest=int(x.largest))
                                                for x in nb.itertuples()}}
        else:
            d = oth[tie]
        nu = [v for k, v in d.items() if k != "real"]
        f2 = lambda key, f: (f(nu[0][key]) if len({v[key] for v in nu}) == 1
                             else f"{f(min(v[key] for v in nu))} to {f(max(v[key] for v in nu))}")
        thr_rows.append([pct(tie) + (" (the rule)" if tie == TIE else ""), d["real"]["cores"], pct(d["real"]["in_core"], 1),
                         f"{d['real']['largest']:,}", f2("cores", str), f2("in_core", lambda v: pct(v, 1)),
                         f2("largest", lambda v: f"{v:,}")])
    o80, o95 = oth[0.80], oth[0.95]
    assert o80["real"]["largest"] > 2000 and o80["real"]["in_core"] > 3 * max(v["in_core"] for k, v in o80.items() if k != "real")
    assert min(v["cores"] for k, v in o80.items() if k != "real") >= 10
    assert 0.6 < nul.agreement5.mean() / a_real < 0.72
    assert o95["real"]["cores"] == 11 and all(v["cores"] == 0 for k, v in o95.items() if k != "real")

    # ---------------- test 2
    sizes = CO["size"].tolist()
    assert sizes[0] == 142 and sizes[-1] == 10 and len(sizes) == 21
    num_w = "zero one two three four five six seven eight nine ten".split()
    one_cluster = int((CO.in_main / CO["size"] >= 0.9).sum())
    mains = set(CO.main)
    no_core = sorted(set(range(K)) - mains)
    by, size_cl = r["by_cluster"], r["size_cluster"]
    share_cl = (by / size_cl)
    empty = [c for c in range(K) if by[c] == 0]
    assert one_cluster == 14 and len(no_core) == 7 and empty == [21] and by[12] == 1
    order = share_cl.sort_values(ascending=False, kind="stable").index.tolist()
    fig_cl = C.bars_svg([f"{c} {names[c]} ({by[c]} of {size_cl[c]})" for c in order], [100 * share_cl[c] for c in order],
                        fmt="{:.0f}%", left=330, ref=100 * real.in_core, ref_label=f"all parts: {pct(real.in_core)}")
    st1 = pd.read_csv(OUT / "rq01_cluster_stability.csv").set_index("cluster").mean_share_of_mates_kept
    rq1_top = st1.sort_values(ascending=False, kind="stable").index[:4].tolist()
    assert rq1_top == [6, 0, 5, 1] and set(order[:3]) == {6, 0, 5} and r["rq1_rho"] > 0.75
    place_1 = order.index(1) + 1
    spread = CO[CO.in_main / CO["size"] < 0.9].clusters
    assert (int(spread.min()), int(spread.max())) == (3, 4)
    p_real = r["t56"]["real"]
    assert r["no_tie"] + r["tied_no_core"] + n_in == n

    def members(c):
        mem = np.where(core == c)[0]
        return mem[np.argsort(-r["cen"][mem], kind="stable")]

    gender, rank = r["gender"], r["rank"]
    core_rows = []
    for x in CO.itertuples():
        mem = members(x.core)
        vc = pd.Series(cl[mem]).value_counts()
        g = pd.Series(gender[mem]).value_counts()
        rk = pd.Series(rank[mem]).dropna().value_counts()
        core_rows.append([x.core, x.size,
                          ", ".join(f"{clink(names, k)} ({v})" if i == 0 else f"{int(k)} ({v})" for i, (k, v) in enumerate(vc.items())),
                          f"{int(g.get('female', 0))}, {int(g.get('male', 0))}",
                          f"{rk.index[0]}, {int(rk.iloc[0])} of {int(rk.sum())}" if len(rk) else "none known",
                          "; ".join(C.who(t, T.character_id[i]) for i in mem[:4])])
    cid_core = dict(zip(T.character_id, core))
    c_clown = int(CO[CO.main == 0].core.iloc[0])
    c_ruler = int(CO[CO.main == 18].core.iloc[0])
    c_wives = int(CO[CO.main == 1].core.iloc[0])
    assert all(cid_core[c] == c_clown for c in CLOWNS) and all(cid_core[c] == c_ruler for c in RULERS)
    assert (c_clown, c_ruler, c_wives) == (2, 3, 8)
    gw = pd.Series(gender[core == c_wives]).value_counts()
    assert gw["female"] == 37 and gw["male"] == 9
    EX = rq6.LANDMARKS + ["A13843::VINDICE", "A11966::FALSTAFF"]
    idx = {c: int(np.where(T.character_id.values == c)[0][0]) for c in EX}
    assert all(core[i] == 0 and r["ties"][i] == 0 for i in idx.values())
    assert cl[idx["A11954.32::HAMLET"]] == 11 and names[11] == "Tosspots & tavern railers"
    assert CO.set_index("core").main.loc[[1, 2, 3, 4, 8]].tolist() == [6, 0, 18, 5, 1]
    assert pd.Series(cl[core == c_ruler]).value_counts().index[:2].tolist() == [18, 8]
    ex_rows = [[C.who(t, c), clink(names, cl[i]), f"{T.centroid_sim[i]:.2f}", int(r["ties"][i]), "border part"] for c, i in idx.items()]
    lead_share = r["lead_in"] / r["n_plays"]
    assert abs(lead_share - real.in_core) < 0.01

    # ---------------- tests 3 and 4
    def iv(name, grp):
        pt = r["t3" if grp == "core" else "t4b"][name]
        H = r["half"][name][grp]
        sd = H.std(0, ddof=1)
        return dict(pt=pt, lo=pt["diff"] - 1.96 * sd[2], hi=pt["diff"] + 1.96 * sd[2], pos=float((H[:, 2] > 0).mean()))

    I = {(nm, g): iv(nm, g) for nm in ("gender", "rank") for g in ("core", "typical")}
    holds = {nm: I[(nm, "core")]["pt"]["diff"] > 0 and I[(nm, "core")]["lo"] > 0 for nm in ("gender", "rank")}
    t3 = "holds" if all(holds.values()) else "mixed" if any(holds.values()) else "fails"
    assert holds == {"gender": False, "rank": True} and t3 == "mixed"
    # wording: for gender the interval "includes zero" and most half-samples give a difference above zero
    assert I[("gender", "core")]["lo"] < -0.005 and I[("gender", "core")]["hi"] > 0.1 and I[("gender", "core")]["pos"] > 0.95
    # the note at the top of the page names these figures (the published page had -0.002 to 0.157 and 97.6%)
    assert (round(I[("gender", "core")]["lo"], 3), round(I[("gender", "core")]["hi"], 3)) == (-0.012, 0.144)
    assert round(100 * I[("gender", "core")]["pos"], 1) == 95.9
    # the first run: resamples with repeats
    f3 = r["t3"]
    assert f3["rank"]["rep_in"][0] > f3["rank"]["inside"]          # the fault that showed
    assert f3["gender"]["rep_diff"][0] > 0 and f3["rank"]["rep_diff"][0] > 0

    def lab_rows(grp, what):
        rows = []
        for nm in ("gender", "rank"):
            x = I[(nm, grp)]; p = x["pt"]
            rows.append([nm.capitalize(), f"{p['n']:,}", f"{p['inside']:.3f}", f"{p['chance_in']:.3f}", f"{p['outside']:.3f}",
                         f"{p['chance_out']:.3f}", sg(p["diff"]), f"{sg(x['lo'])} to {sg(x['hi'])}", pct(x["pos"], 1)])
        return table(["Label", "Parts in each group", what, "With labels shuffled", "The other parts", "With labels shuffled",
                      "Difference", "Interval", "Half-samples with a difference above zero"], rows, num=(1, 2, 3, 4, 5, 6, 7, 8))

    picks = {}
    for nm in ("gender", "rank"):
        P = r["picks"][nm]
        picks[nm] = dict(mean=float(P[:, 2].mean()), reach=int((P[:, 2] >= f3[nm]["diff"]).sum()))
    assert picks["rank"]["reach"] <= 1 and 0 < picks["gender"]["reach"] < 0.05 * N_PICK
    cm = {}
    for nm in ("gender", "rank"):
        d = r["half"][nm]["core"][:, 2] - r["half"][nm]["typical"][:, 2]
        p = r["t3"][nm]["diff"] - r["t4b"][nm]["diff"]
        cm[nm] = (p, p - 1.96 * d.std(ddof=1), p + 1.96 * d.std(ddof=1))
    assert all(v[1] < 0 < v[2] for v in cm.values())
    assert all(not (I[(nm, "typical")]["lo"] > 0) for nm in ("gender", "rank"))
    auc_typ, overlap = r["auc_typ"], r["overlap"]
    assert auc_typ < 0.9 and 0.5 < overlap < 0.55
    lab4 = ["Gender: core parts and border parts", "Rank: core parts and border parts",
            "Gender: most typical members and the rest", "Rank: most typical members and the rest"]
    keys4 = [("gender", "core"), ("rank", "core"), ("gender", "typical"), ("rank", "typical")]
    fig_lab = C.interval_svg(lab4, [I[k]["pt"]["diff"] for k in keys4], [I[k]["lo"] for k in keys4], [I[k]["hi"] for k in keys4],
                             fmt="{:.3f}", ref=0.0, ref_label="no difference", marks={0, 1}, left=290)

    # ---------------- tests 5 and 6
    p5 = r["t56"]
    t6 = p5["whole"][("core", 0.5)] > 0.5
    assert not t6 and 0.45 < p5["whole"][("core", 0.5)] < 0.5
    assert p5["k15"][("core", 0.5)] > 0.95 and 0.5 < p5["k40"][("core", 0.5)] < 0.7 and p5["k40"][("core", 0.9)] < 0.05
    assert p5["k40"][("border", 0.5)] < 0.1
    pr = r["pairs"]

    def prow(lab, key):
        d = p5[key]
        return [lab] + [pct(d[(g, thr)], 1 if d[(g, thr)] >= 0.001 else 2) for g in ("core", "border", "all") for thr in (0.9, 0.5)]

    pair_tab = table(["Refits", "Pairs in one core: together in at least 90%", "in at least 50%",
                      "Pairs of border parts of one site cluster: at least 90%", "at least 50%",
                      "All pairs of parts: at least 90%", "at least 50%"],
                     [prow("15 clusters, 20 refits", "k15"), prow("40 clusters, 20 refits", "k40"),
                      prow("Whole-document vectors, 25 clusters, 50 refits", "whole"),
                      prow("For comparison: the 50 refits from which the cores were made", "real")], num=(1, 2, 3, 4, 5, 6))
    fig_pairs = C.bars_svg(["15 clusters: pairs in one core", "15 clusters: border pairs of one site cluster",
                            "40 clusters: pairs in one core", "40 clusters: border pairs of one site cluster",
                            "Whole-document vectors: pairs in one core", "Whole-document vectors: border pairs of one site cluster"],
                           [100 * p5[k][(g, 0.5)] for k in ("k15", "k40", "whole") for g in ("core", "border")],
                           fmt="{:.0f}%", marks={0, 2, 4}, left=330, ref=50, ref_label="half")
    wh = r["whole"]
    assert wh["cores"] == 25 and wh["in_core"] > real.in_core and wh["agreement5"] > a_real
    # addition i: length in the second representation
    ln = r["length"]
    assert ln["n_near"] + ln["n_far"] == pr["core"] and abs(ln["n_near"] - ln["n_far"]) <= 2
    assert 0.14 < ln["r2_site"] < 0.16 and 0.48 < ln["r2_whole"] < 0.50
    assert 0.20 < ln["eta_site"] < 0.22 and 0.82 < ln["eta_whole"] < 0.85
    assert 0.61 < ln["near"] < 0.64 and 0.30 < ln["far"] < 0.33 and ln["near"] > 0.5 > ln["far"]
    assert 0.96 < ln["near_site"] < 0.97 and 0.95 < ln["far_site"] < 0.96
    assert 2.1 < ln["ratio"] < 2.2

    # ---------------- rating
    others_met = int(t3 == "holds") + int(t6)
    if not t1:
        verdict, silent = "weak", False
    elif others_met == 2:
        verdict, silent = "strong", False
    elif t3 == "holds" or t6:
        verdict, silent = "promising", False
    else:
        verdict, silent = "weak", True          # the rule has no line for this; the lower rating
    assert verdict == "weak" and silent

    # ---------------- files
    Wc = W.rename(columns={"agreement5": "agreement_5_refits", "agreement10": "agreement_10_refits",
                           "in_core": "share_in_core", "largest": "largest_core"}).copy()
    for c in ("agreement_5_refits", "agreement_10_refits", "share_in_core"):
        Wc[c] = Wc[c].round(4)
    for c in ("cores", "largest_core"):
        Wc[c] = Wc[c].astype("Int64")
    Wc.to_csv(OUT / "rq30_null_worlds.csv", index=False)
    cc = T[inside].copy()
    cc["core"] = core[inside]
    cc["share_of_refits_with_the_rest"] = np.round(r["cen"][inside], 3)
    cc["character"] = [C.name_of(x) for x in cc.itertuples()]
    cc["gender_read"] = gender[inside]
    cc["rank_read"] = rank[inside]
    cc["cluster_name"] = [names[int(c)] for c in cc.cluster]
    cc["yg"] = cc.yg.astype("Int64")
    cc = cc.sort_values(["core", "share_of_refits_with_the_rest"], ascending=[True, False], kind="stable")
    cc[["core", "character_id", "character", "title", "yg", "cluster", "cluster_name", "share_of_refits_with_the_rest",
        "n_words", "gender_read", "rank_read"]].rename(columns={"title": "play", "yg": "year", "cluster": "site_cluster",
                                                               "n_words": "words"}).to_csv(OUT / "rq30_cores.csv", index=False)

    core_tab = table(["Core", "Parts", "Site clusters of its members (number)", "Women, men (where known)",
                      "Most frequent rank (of those known)", "The four members most often with the rest"], core_rows, num=(0, 1))
    g3, r3 = I[("gender", "core")], I[("rank", "core")]
    # Corrected catalogue records (Entry 022). Figures "before" are those of the page published in version 1.7.0.
    assert (f3["gender"]["n_in"] + f3["gender"]["n_out"], f3["rank"]["n_in"] + f3["rank"]["n_out"]) == (3228, 2664)
    records_note = C.records_note(
        "Gender is now read for 3,228 parts (3,156 before) and rank for 2,664 (2,610 before). The cores do not use the "
        "catalogue and are the same. In test 3 the interval of the difference for gender now runs from "
        f"{sg(g3['lo'])} to {sg(g3['hi'])} (&minus;0.002 to 0.157 before), and {pct(g3['pos'], 1)} of the half-samples give a "
        "difference above zero (97.6% before). The page had said that the two further conditions were missed "
        "&ldquo;both narrowly&rdquo;. Those words are taken out of the finding and the verdict, because the miss for gender "
        "is larger than it was. Test 3 stays mixed and the rating stays weak.")
    reg = ("Low-silhouette regimes are the norm for humanities embedding spaces &mdash; can "
           "consensus-cores-over-refits be argued as a general method, with this corpus as the demonstration?")
    body = f"""
<div class="finding"><b>Finding.</b> A division of all {n:,} parts into 25 kinds cannot be
defended. Refits of the clustering agree with one another at {a_real:.2f}; made-up spaces that
have the overall shape of the real space and no types in them reach {a_lo:.2f} to {a_hi:.2f}. A
stricter rule can be defended in part. It keeps only groups of parts that share a cluster in at
least 90% of 50 refits (cores) and leaves every other part unplaced. The real space has
{n_cores} cores with {n_in:,} parts ({pct(real.in_core)}). The made-up spaces have one to four
cores with under 1% of their parts. The cores stay whole when 15 clusters are asked for and are
cut into smaller pieces at 40. They tell a part's rank better than the unplaced parts do. Two
further conditions fixed in advance are not met. For gender the interval of the
difference includes zero. In a second representation of the same text,
{pct(p5['whole'][('core', 0.5)])} of the pairs of parts in one core stay together in at least
half of the refits, where the rule asked for more than half of the pairs. The result also depends on the line of 90%. What this evidence supports is a
list of {n_cores} groups that leaves four parts in five unplaced.</div>
{records_note}

<h2>1. Question and claim</h2>
<p>RQ30 (status EVIDENCE, "method emerging"): "{reg}"</p>
<p><b>Claim tested:</b> where one division into clusters cannot be trusted, the groups that
come back in nearly every refit are a typology that can be defended. <b>Counts for it:</b> such
groups are found in the real space and not in spaces without types; they agree with facts about
the parts that the space was not built from; they come back when the number of clusters or the
representation of the text is changed. <b>Counts against it:</b> spaces without types give as
many; the groups carry no more of the outside facts than other parts; they are gone when the
representation is changed.</p>
<p><b>The state of the method in the project.</b> The register gives as evidence for RQ30 that
the "consensus-core decision" is "already adopted for the typology". The project's log lists
consensus clustering under "Proposed but NOT implemented" (PROVENANCE_LOG, section 7, item 3),
and the site shows one k-means division (25 clusters, seed 42). The cores are computed here for
the first time. This study changes nothing on the site.</p>
<p><b>The method under test.</b> k-means with 25 clusters is run 50 times on the {n:,} clustered
parts in the site's space, each time from another starting point. Two parts are <i>tied</i> if
they are in the same cluster in at least 90% of the 50 refits. A <i>core</i> is a group of at
least ten parts connected by ties. A part in no core is a <i>border part</i>. The rule does not
use the site's own division, so it can be applied to any space.</p>
<p><b>What had been seen before the tests were fixed.</b> The published figures of
<a href="rq01-types-or-continuum.html">RQ1</a>: silhouette 0.02; five refits agree with the
site's division at 0.27 to 0.32; a member keeps on average 32% of its cluster-mates; four
clusters hold together and four do not. While the running time of a refit was measured, one refit
was compared with the site's division (0.32) and with a refit on 100 principal components
(0.29). Nothing had been computed about cores, about spaces without types, about outside labels
or about the whole-document vectors.</p>

<h2>2. Route through the site</h2>
<p><b><a href="../methods.html">Methods page</a>:</b> the silhouette and refit figures of the
recorded run.</p>
<p><b><a href="rq01-types-or-continuum.html">RQ1</a>:</b> the bar chart of the stability of
each cluster across five refits. The clusters at the top of that chart are the clusters with the
most core parts here (rank correlation {r['rq1_rho']:.2f} over the 25 clusters).</p>
<p><b>Cluster pages:</b> each roster is sorted by typicality. The top of a roster is not the
same thing as a core: of the core parts, {pct(overlap)} are among the equally many most typical
members of their clusters (part 4, test 4).</p>
<p><b><a href="rq30_cores.csv">rq30_cores.csv</a>:</b> every core part with the number of its
core. To use a part as a member of a kind, look for it in this file first. A part that is not in
the file is a border part: its cluster on the site is one of several it could have had.</p>
<p><b>Character pages:</b> the nearest parts of a border part are still its nearest parts. What
is not secure for a border part is the cluster and its name.</p>

<h2>3. Case selection rule</h2>
<p>All {n:,} clustered parts; none was chosen by hand. The refits, the tie, the core, the two
kinds of made-up space, the two outside labels, the six tests and the rating rule were written
into the script and committed before any test was run. Gender is read for
{f3['gender']['n_in'] + f3['gender']['n_out']:,} parts and rank for
{f3['rank']['n_in'] + f3['rank']['n_out']:,}, both from the part's line in the Wiggins catalogue
(the rules of <a href="rq27-female-roles.html">RQ27</a> and
<a href="rq28-service-and-genre.html">RQ28</a>). In part 5 the members shown for a core are the
four that share a cluster with the other members most often; the six single parts are the ones
used in <a href="rq33-survival-and-lost-plays.html">RQ33</a>.</p>
<p><b>Changed after the first run.</b> The rule for test 3 asks for "an interval from resampling
plays" and does not say how. The first run drew plays with repeats. With this measure that is
wrong: a part that is drawn twice raises the measure, and the group that is not cut down to the
size of the other keeps more repeated parts. The fault showed in the output: for rank the
interval for core parts ({f3['rank']['rep_in'][0]:.3f} to {f3['rank']['rep_in'][1]:.3f}) did not
contain the figure itself ({f3['rank']['inside']:.3f}). The intervals on this page come from
{N_HALF:,} half-samples of the plays: half of the plays are drawn without repeats, and the
interval is the figure plus and minus 1.96 times the standard deviation of the half-sample
values. The kind of interval was chosen before the half-samples were run. The change matters.
With the first method the interval of the difference excluded zero for both labels (gender
{f3['gender']['rep_diff'][0]:.3f} to {f3['gender']['rep_diff'][1]:.3f}, rank
{f3['rank']['rep_diff'][0]:.3f} to {f3['rank']['rep_diff'][1]:.3f}). With the second it includes
zero for gender.</p>
<p><b>Added after the results were seen.</b> Nine additions, each marked "not fixed in advance"
where it stands: other lines for a tie; random picks as a second check on test 3; the difference
between core parts and the most typical members; what a core is made of; the 50% line in test
5; the cores of the whole-document space; the comparison with RQ1; the agreement over ten
refits; length in the second representation.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Test 1. Spaces without types</h3>
<p>A made-up space keeps the spread of the real space along each of its principal directions and
has no types in it. In the first kind each direction is filled with normal noise. In the second
the real values of each direction are shuffled among the parts, each direction by itself. Each
made-up space is clustered in the same way as the real one.</p>
{table(["Space", "Spaces", "Agreement between five refits (adjusted Rand index)", "Between ten refits", "Cores", "Parts in a core", "Largest core"], t1_rows, num=(1, 2, 3, 4, 5, 6))}
<p class="muted">Agreement between ten refits: not fixed in advance; it shows that the figure
for five refits does not depend on which five.</p>
<div class="fig">{fig_a}</div>
<p class="muted">Agreement between five refits of one space. 1 would mean the same division
every time; 0 is what unrelated divisions give.</p>
<div class="fig">{fig_b}</div>
<p class="muted">Share of the parts in a core (50 refits).</p>
<p>The real space is above every made-up space on both measures, so test 1 holds. The two
measures do not say the same thing. On agreement between refits the made-up spaces reach about
two thirds of the real figure ({nul.agreement5.mean():.2f} on average against {a_real:.2f}):
k-means returns partly the same division of any cloud of this shape, with or without types. A
figure such as "refits agree at 0.3" is therefore weak evidence of types. On cores the difference
is large: {pct(real.in_core)} of the parts against less than 1%.</p>
<p><b>Other lines for a tie</b> (not fixed in advance).</p>
{table(["Two parts are tied if together in at least", "Real space: cores", "Parts in a core", "Largest core", "Four made-up spaces: cores", "Parts in a core", "Largest core"], thr_rows, num=(1, 2, 3, 4, 5, 6))}
<p>The real space is above the made-up spaces at each line. The list of cores is not the same
at each line. At 80% the ties join {o80['real']['largest']:,} parts into one group, which is of
no use as a kind, and the made-up spaces also give cores. At 95% {o95['real']['cores']} cores
remain with {pct(o95['real']['in_core'])} of the parts. The number of cores and the share of
parts in them are results of the line of 90% that was fixed in advance, and of the smallest size
of ten.</p>

<h3>Test 2. What the cores are</h3>
<p>{n_cores} cores, of {sizes[-1]} to {sizes[0]} parts, hold {n_in:,} of the {n:,} parts
({pct(real.in_core, 1)}). The table of the cores is in part 5. In {one_cluster} of the
{n_cores} cores at least nine members in ten belong to one site cluster; the other
{num_w[n_cores - one_cluster]} lie across three or four site clusters.
{num_w[len(no_core)].capitalize()} site clusters are the main cluster of no core ({", ".join(clink(names, c) for c in no_core)}). One site cluster
has no core part at all ({clink(names, 21)}) and one has a single core part
({clink(names, 12)}).</p>
<div class="fig">{fig_cl}</div>
<p class="muted">Share of the members of each site cluster that are in a core, with the
numbers. Dashed line: all parts.</p>
<p><b>What a core is made of</b> (not fixed in advance). A core is a chain. Two of its members
need not be tied to each other: of the pairs of parts in one core,
{pct(p_real[('core', 0.9)])} are tied directly and {pct(p_real[('core', 0.5)])} are together in
at least half of the refits. {r['no_tie']:,} parts ({pct(r['no_tie'] / n)}) have no tie with any
other part, and {r['tied_no_core']} have a tie and are in no group of ten. Core parts are not
shorter or longer than border parts (median {r['words_core']:.0f} words against
{r['words_border']:.0f}). The largest part of a play is a core part as often as any other part:
in {r['lead_in']} of the {r['n_plays']} plays with clustered parts ({pct(lead_share)}).</p>
<p><b>Comparison with RQ1</b> (not fixed in advance). RQ1 measured for each site cluster the
share of cluster-mates that a member keeps in five refits. Over the 25 clusters that figure and
the share of members in a core rise together (rank correlation {r['rq1_rho']:.2f}). Three of the
four clusters that RQ1 called stable are the three with the largest share of core parts
({", ".join(clink(names, c) for c in order[:3])}). The fourth, {clink(names, 1)}, is in place
{place_1} of 25.</p>

<h3>Test 3. Do the cores carry more of the outside labels?</h3>
<p>The measure says how much of a label the site cluster of a part tells: 0 if knowing the
cluster says nothing about the label, 1 if it fixes the label (the mutual information of cluster
and label, divided by the entropy of the label). It is computed among core parts and among border
parts, at equal numbers. "With labels shuffled" is the same figure when
the labels are shuffled among the parts of the group; it shows what the measure gives by chance
at this number of parts.</p>
{lab_rows("core", "Core parts")}
<div class="fig">{fig_lab}</div>
<p class="muted">Difference in the measure between the two groups, with intervals from
{N_HALF:,} half-samples of the plays. Upper two rows: test 3. Lower two rows: test 4(b).</p>
<p>For rank the cores carry more: {r3['pt']['inside']:.2f} against {r3['pt']['outside']:.2f},
and the interval of the difference is clear of zero. For gender the two figures are nearly the same as for rank
({g3['pt']['inside']:.2f} against {g3['pt']['outside']:.2f}), but the difference is less
certain: the interval runs from {sg(g3['lo'])} to {sg(g3['hi'])}, and {pct(g3['pos'], 1)} of
the half-samples give a difference above zero. By the rule fixed in advance the cores "carry the
types" only if the interval excludes zero for both labels. It does for one. Test 3 is
mixed.</p>
<p><b>Random picks</b> (not fixed in advance). Core parts are not spread evenly over the site
clusters, and that alone could change the measure. In {N_PICK:,} random picks of as many members
from each site cluster as it has core parts, the mean difference is
{sg(picks['gender']['mean'])} for gender and {sg(picks['rank']['mean'])} for rank.
{picks['gender']['reach']} of the {N_PICK:,} picks reach the difference of the cores for gender
and {"none" if picks['rank']['reach'] == 0 else picks['rank']['reach']} for rank. This check
treats parts of one play as independent, which they are not, so it is the weaker of the two
checks.</p>

<h3>Test 4. Cores and typicality</h3>
<p>(a) Inside a site cluster, typicality puts a core part above a border part in
{pct(auc_typ)} of the pairs (50% is chance). (b) The same test as test 3 with the most typical
members in place of the core parts:</p>
{lab_rows("typical", "Most typical members")}
<p>By the rule fixed in advance the cores add nothing to typicality if (a) is above 90% and (b)
gives the same figures as test 3. (a) is not above 90%, and {pct(overlap)} of the core parts are
among the most typical members, so the two ways of choosing do not choose the same parts. On (b)
the differences are smaller for the most typical members than for the core parts, and neither of
their intervals is clear of zero. But the difference between the two ways of choosing is itself
not secure (not fixed in advance: core parts minus most typical members, gender
{sg(cm['gender'][0])}, interval {sg(cm['gender'][1])} to {sg(cm['gender'][2])}; rank
{sg(cm['rank'][0])}, interval {sg(cm['rank'][1])} to {sg(cm['rank'][2])}). The test shows that
cores are another selection than typicality. It does not show that they are the better
one.</p>

<h3>Tests 5 and 6. Another number of clusters, another representation</h3>
<p>The pairs of parts that are in one core ({pr['core']:,} pairs) are followed into other
refits: with 15 and with 40 clusters in the site's space, and with 25 clusters on the
whole-document vectors (one vector for the whole part, where the site uses the mean of the
vectors of its pieces; the same text, model and adjustments). They are compared with the pairs
of border parts that share a site cluster ({pr['border']:,} pairs) and with all pairs.</p>
{pair_tab}
<p class="muted">The 50% columns of the first two rows are not fixed in advance.</p>
<div class="fig">{fig_pairs}</div>
<p class="muted">Share of pairs that are together in at least half of the refits. Dashed line:
the half that the rating rule asks for in the whole-document vectors.</p>
<p><b>Test 5.</b> With 15 clusters the cores stay whole: {pct(p5['k15'][('core', 0.5)])} of
their pairs are together in at least half of the refits and {pct(p5['k15'][('core', 0.9)])} in
at least 90%. With 40 clusters they are cut into smaller pieces:
{pct(p5['k40'][('core', 0.9)], 1)} of the pairs are together in at least 90% of the refits and
{pct(p5['k40'][('core', 0.5)])} in at least half, against {pct(p5['k40'][('border', 0.5)])} of
the pairs of border parts.</p>
<p><b>Test 6.</b> On the whole-document vectors {pct(p5['whole'][('core', 0.5)], 1)} of the
pairs in one core are together in at least half of the refits, against
{pct(p5['whole'][('border', 0.5)])} of the pairs of border parts and
{pct(p5['whole'][('all', 0.5)])} of all pairs. The cores do not disappear, but fewer than half of
their pairs stay together, and the rating rule asks for more than half. (Not fixed in advance: the whole-document space
has its own cores, {wh['cores']} of them with {pct(wh['in_core'])} of the parts, and its refits
agree with one another at {wh['agreement5']:.2f}. {pct(wh['both'])} of the core parts of the
site's space are core parts there.)</p>
<p><b>Length in the second representation.</b> (Not fixed in advance; added on 8 December 2026,
after <a href="rq31-representing-character.html">RQ31</a>.) The whole-document vectors keep
more of the length of a part than the site's vectors do. After the same adjustments, the
length of a part can be read from the first five principal components with an R&sup2; of
{ln['r2_whole']:.2f}, against {ln['r2_site']:.2f} in the site's space. The cores of the whole-document space are in
large part classes of length: {pct(ln['eta_whole'])} of the variance in length among its core
parts lies between its cores, against {pct(ln['eta_site'])} for the cores of the site's space
(length as the logarithm of the number of words). Test 6 follows this. Take the pairs of parts
in one core of the site's space and divide them at their median difference in length, where
the longer part has {ln['ratio']:.1f} times the words of the shorter. Of the pairs that differ
less, {pct(ln['near'])} are together in at least half of the whole-document refits. Of the
pairs that differ more, {pct(ln['far'])}. In the site's own refits the two figures are
{pct(ln['near_site'])} and {pct(ln['far_site'])}. So test 6, as it was fixed, mixes two
things: whether the cores return in another representation, and how far that representation
sorts parts by their length. The rating keeps to the rule as it was fixed. A second
representation that does not carry length would be a fairer test. It was not made.</p>

<h2>5. Characters</h2>
{core_tab}
<p class="muted">"Site clusters of its members": the site cluster that holds most members is
named; the others are given by number. Gender and rank are read from the catalogue line of a
part and are known for about half of the parts. "Most often with the rest": the mean share of
the 50 refits in which the part shares a cluster with each other member of the core.</p>
<p>The five largest cores lie in the site clusters named for messengers and soldiers, clowns,
statesmen, romantic leads and attendant courtiers. Core {c_clown} has among its members
Shakespeare's Touchstone, Dromio of Syracuse, Autolycus, Lance and Lavache. Core {c_ruler} lies
across the clusters of chronicle statesmen and of martial kings; Brutus, Henry the Fifth and
Hotspur are in it. In core {c_wives}, {gw['female']} of the {gw['female'] + gw['male']} parts of
known gender are women. Several cores are harder to describe from their members. The names of
the site clusters were given to the clusters of one division and are not a description of the
cores.</p>
{table(["Part", "Site cluster", "Typicality", "Parts tied to it", "In a core?"], ex_rows, num=(2, 3))}
<p class="muted">Examples, not a sample: the four landmark parts of
<a href="rq06-landmark-origins.html">RQ6</a>, with Vindice and the Falstaff of <i>1 Henry
IV</i>.</p>
<p>None of the six is in a core, and none is tied to any other part: there is no part with
which any of them shares a cluster in nine refits out of ten. Nothing follows from this about
leading parts in general, since the largest part of a play is a core part as often as any other
part. It does follow that a sentence such as "Hamlet belongs to the cluster of tosspots and
tavern railers" reports one division out of many.</p>

<h2>6. Criticism</h2>
<blockquote>"the system of rigidly defined types"<cite>M. C. Bradbrook, <i>Themes and
Conventions of Elizabethan Tragedy</i>, p. 61</cite></blockquote>
<blockquote>psychology gave dramatists "less … a set of rigid types than … a readily
intelligible descriptive vocabulary"<cite>Madeleine Doran, <i>Endeavors of Art</i>,
p. 230</cite></blockquote>
<p><b>Predictions.</b> A system of rigidly defined types predicts that nearly every part has a
fixed place. A descriptive vocabulary predicts shared features combined in many ways, with fixed
kinds only here and there. Four parts in five have no fixed place, which is nearer to Doran.
<a href="rq01-types-or-continuum.html">RQ1</a> reached the same reading from five refits; the
cores say which parts are the exception. The two outside labels of test 3 are among the
attributes of a person that Doran lists from the rhetorical tradition (p. 219, as used in
<a href="rq04-organizing-axes.html">RQ4</a>): sex under nature, rank under fortune.</p>
<p><b>The method.</b> Counting how often two items share a cluster over many runs is what Monti,
Tamayo, Mesirov and Golub named consensus clustering. Their method runs the clustering again on
resampled data; the method tested here runs it again from other starting points only.
Şenbabaoğlu, Michailidis and Li tested consensus clustering on simulated data and report that
it "is able to divide randomly generated unimodal data into apparently stable clusters for a
range of K"; they recommend a test against simulated data with one centre that keep the
correlations of the real data. Test 1 is a test of that kind. Its first half repeats their
finding on this corpus: refits agree with one another in spaces without types too.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@ figures. Part 5: two tables. Every core part:
<a href="rq30_cores.csv">rq30_cores.csv</a>. The real space and the 20 made-up spaces:
<a href="rq30_null_worlds.csv">rq30_null_worlds.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>What can be defended.</b> Three statements, in falling order of strength.</p>
<ol>
<li><b>The space is not a cloud without types.</b> It has {n_cores} groups that return in
nearly every refit, with {pct(real.in_core)} of the parts; spaces of the same shape without
types have almost none. This holds at each line for a tie that was tried.</li>
<li><b>A list of cores with the rest left unplaced.</b> The cores stay whole at 15 clusters, are
cut at 40, and tell rank better than the border parts do. The list depends on the line of 90%
and on the smallest size of ten, and about half of it depends on the way a part is turned into
one vector.</li>
<li><b>Not: every part has one of 25 types.</b> {pct(1 - real.in_core)} of the parts are in no
core, and {pct(r['no_tie'] / n)} have no other part that stays with them in nine refits out of
ten.</li>
</ol>
<p><b>A dense region is not yet a type.</b> The made-up spaces are two ways of having no types.
A space could have regions where parts lie closer together for another reason, such as a few
formulas of speech that many short parts share, and the rule would report them as cores. Tests 3
and 6 are the checks against this, and neither is fully passed.</p>
<p><b>One algorithm.</b> All refits are k-means. Cores that return under k-means from many
starting points may not return under another way of clustering. That was not tested.</p>
<p><b>Half of the parts have no label.</b> Gender and rank are read for about half of the
parts, and the rules that read them make mistakes
(<a href="rq27-female-roles.html">RQ27</a>, <a href="rq28-service-and-genre.html">RQ28</a>).
Test 3 says nothing about the parts without a catalogue line.</p>
<p><b>The second representation is not independent, and it carries length.</b> The
whole-document vectors come from the same text and the same model, and they sort parts by
their length far more than the site's vectors do (test 6). A representation made in another
way, such as counts of words (<a href="rq31-representing-character.html">RQ31</a>), would be a
harder test.</p>
<p><b>As a general method.</b> One corpus cannot show that a method is general. What can be
carried to another corpus is the procedure: many refits; made-up spaces of the same shape; a list
of cores with the share of items left unplaced; outside labels compared at equal numbers, with
intervals from half-samples of whatever unit the items come in (here the play); other numbers of
clusters and other lines for a tie; a second representation. On this corpus the procedure gives
a smaller and less secure typology than the register expected.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: all {n:,} clustered parts; cores by a rule that does not use the site's division"),
    ("Tests fixed before they were run", "Six tests and the rating rule, yes. The interval of tests 3 and 4(b) was changed after the first run, as part 3 says. Eight additions are marked"),
    ("Result clear of chance", f"Test 1: 20 made-up spaces for agreement, 4 for cores, the real space above all of them. Test 3: intervals from {N_HALF:,} half-samples of plays; clear for rank; for gender the interval includes zero"),
    ("Stable across clustering runs", f"The cores are made from 50 runs. They stay whole at 15 clusters and are cut at 40. At a line of 80% the ties join {o80['real']['largest']:,} parts into one group"),
    ("The same in another representation", f"In part: {pct(p5['whole'][('core', 0.5)])} of the pairs in one core stay together on the whole-document vectors. The share is {pct(ln['near'])} for pairs of similar length and {pct(ln['far'])} for pairs that differ more (not fixed in advance). The unadjusted space was not tested"),
    ("Engages named criticism", "Bradbrook and Doran, quoted with pages; two papers on the method"),
    ("Sources checked", "Bradbrook and Doran on the page, for RQ1 and RQ4. The two papers on the method on the publishers' pages; one sentence of an abstract is quoted. The register and the log read again"),
], (verdict, f"Test 1 holds clearly. Neither of the two further conditions is met: for gender the interval of the difference includes zero ({sg(g3['lo'])} to {sg(g3['hi'])}), and {pct(p5['whole'][('core', 0.5)])} of the pairs in one core stay together on the whole-document vectors, where the rule asked for more than half. The rule fixed in advance gives &ldquo;promising&rdquo; when one of the two fails and has no line for both. It had been decided before the tests were run to give the lower rating in a case that the rule did not cover; that decision is not in the committed header, so only the rule itself can be checked there. With either condition met the rating would be promising."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq30_typology_weak_structure.py</code> (with
<code>common.py</code>; the rank rule of <code>rq28_service_and_genre.py</code>; the landmark
parts of <code>rq06_landmark_origins.py</code>). The first run makes 440 refits and takes about
an hour; they are kept in <code>code/case_studies/.cache</code> and later runs take about a
minute.</li>
<li>Whole-document vectors: <code>data/embeddings_wholedoc.npy</code>, in the project's data
folder and not in the repository.</li>
<li>Criticism: M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (Cambridge
UP, 1935), p. 61. Madeleine Doran, <i>Endeavors of Art</i> (Wisconsin UP, 1954), pp. 219,
230.</li>
<li>Method: Stefano Monti, Pablo Tamayo, Jill Mesirov and Todd Golub, "Consensus Clustering: A
Resampling-Based Method for Class Discovery and Visualization of Gene Expression Microarray
Data", <i>Machine Learning</i> 52 (2003), 91&ndash;118. Yasin Şenbabaoğlu, George Michailidis
and Jun Z. Li, "Critical Limitations of Consensus Clustering in Class Discovery", <i>Scientific
Reports</i> 4 (2014), article 6207 (the sentence quoted is in the abstract). Both were read on
the publishers' pages on 8 December 2026; neither is in the project's References folder.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ30, read on 8 December 2026. Log: PROVENANCE_LOG.md,
section 7, item 3.</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    body = body.replace("@TAB@", words[part4.count("<table")]).replace("@FIG@", words[part4.count('<div class="fig">')])
    C.page(SLUG, "What is a defensible typology when cluster structure is weak?", "RQ30", body, "RQ30")
    return locals()


if __name__ == "__main__":
    main()
