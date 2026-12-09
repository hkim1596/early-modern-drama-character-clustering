"""Case study — RQ25: Which claims of 250 years of character criticism survive quantitative test?

Builds docs/case-studies/rq25-claims-of-the-criticism.html and, beside it,
rq25_scorecard.csv, rq25_named_characters.csv and rq25_play_differentiation.csv.
Read-only with respect to data/.

The page has two parts.
  Scorecard   The thirty-three propositions of the project's survey of the
              criticism (Character_Criticism_Survey_2026-07-09.md, section 3),
              each set beside the published case study that tested it. Nothing
              is computed for the scorecard: it reports RQ1 to RQ24, RQ27 and
              RQ28 as published.
  New tests   Four propositions that no case study had tested: 21 (Clemen),
              29 (Deutermann), 30 (Lunney), 33 (Pearlman). The register asks
              for this: "pick 3-5 propositions testable on current outputs;
              pre-register analysis choices before running." The rules below
              were written, and this header was committed, before any of the
              four tests was run in any form.

What had been seen before the rules below were written
  Published pages. RQ3: the typicality of Macbeth (0.20, the eighth least
  typical of the 242 members of his cluster), Hamlet (0.41) and Volpone
  (0.47). RQ6: Hieronimo is 22nd (unadjusted) and 115th (play-adjusted) of
  Hamlet's 2,111 earlier characters. RQ7: the fifteen highest prototype
  scores; the score was not set beside typicality. RQ8: Falstaff's nearest
  earlier characters by speech are clowns. RQ10: the followers of the
  interlude Vices are mostly tavern railers and clowns. RQ13: a small break
  between 1595 and 1603. RQ18: Falstaff (1 Henry IV) and Macbeth are in the
  most isolated tenth of characters and at the 94th and 97th percentile of
  novelty; Hamlet is at the 40th and the 47th. RQ20: the priest Sir John of
  1 Sir John Oldcastle is not close to Falstaff. RQ22 and RQ23: how widely a
  cast is spread differs by genre.
  While this study was prepared: the identifiers, dates, lengths and genres of
  the named characters and of Shakespeare's plays; the number of plays of
  other authors in each span of years; the number of parts that the catalogue
  calls a Vice (9) or a clown (7) before 1597. No measure below had been
  computed for any group or named character except as listed here.

Shared definitions (clustered characters; play-adjusted space unless said)
  typicality     the recorded similarity to the centre of the part's own cluster
  margin         typicality minus the similarity to the nearest other centre
                 (RQ1)
  centres near   the number of cluster centres a part resembles: with s the
                 similarities to the 25 centres, negative values set to 0,
                 (sum of s) squared / (sum of s squared). It is 1 when the
                 part resembles one centre only and 25 when it resembles all
                 alike.
  stability      over the five refits of RQ1, the mean share of the part's
                 cluster-mates that stay in one cluster with it
  for its length the place of a value among the parts in the same tenth of
                 part length (0% lowest, 100% highest); "length-adjusted" is
                 the value minus the mean of that tenth (as in RQ3)
  prototype score   followers found / followers expected from the date, in
                 the graph of RQ7 (ten nearest earlier characters from other
                 plays); for parts with at least 5 expected
  novelty        as in RQ13 (same sample, same numbers); "for its date" is
                 the value minus the mean of the parts first performed in the
                 same five years
  rank among earlier characters   the place of an earlier part among all
                 clustered parts of other plays dated before the later part,
                 by similarity to it (1 = nearest); in both spaces
  intervals      95%, from 2,000 resamples of whole plays

Proposition 29 (Deutermann): "the most-followed prototypes should also be the
least typical", and the questions about Falstaff
  29a  Among parts with a prototype score: the Spearman correlation of the
       score with length-adjusted typicality, and with novelty for its date;
       the same inside each tenth of length (mean of ten correlations); and
       the mean of each in four bands of the score (lowest half, 50-80%,
       80-95%, top 5%). The survey predicts a negative correlation with
       typicality. Deutermann's own sentence (the singular figure and the
       repeated type are products of one process) predicts a positive one
       with novelty. The geometry of a nearest-neighbour graph leads one to
       expect the opposite of both: a part near the centre of a region, with
       close predecessors, is near many later parts.
  29b  Falstaff in 1 Henry IV, 2 Henry IV and The Merry Wives of Windsor (all
       dated 1597): the prototype score and its place among all scored parts;
       typicality for its length; novelty for its date. Then the twenty years
       before set against the twenty years after: the mean similarity of the
       part to its five nearest parts in a sample of 100 parts of other plays
       from each span, averaged exactly over all such samples. "Gain" is
       after minus before; it is placed among the gains of all parts first
       performed 1590-1604 that have 100 parts on each side. The claim that
       a singular figure became a type predicts a high gain.
  29c  Do the Falstaff texts form a group: the rank of each of the three
       among the parts of other plays (any date) nearest to each of the
       others, in both spaces; and the same for Sir John (the priest of
       Wrotham) and Oldcastle of 1 Sir John Oldcastle against Falstaff in
       1 Henry IV.
  29d  Does the Falstaff of The Merry Wives move toward comedy: unadjusted
       space; the axis from history parts to comedy parts of plays first
       performed 1587-1607 (common.axis_scores, each part scored on an axis
       built without its play; The Merry Wives has no genre in the metadata
       and builds no axis); scale 0 = average history part, 1 = average
       comedy part. Falstaff's place in each of the three plays, the mean
       place of the other parts of each play, and the difference.
  29e  Clown or Vice. Whether the clown Derick is nearer to Falstaff than the
       Vice cannot be tested: The Famous Victories of Henry V is not in the
       corpus. In its place: are the parts that the catalogue calls a clown
       nearer to Falstaff (1 Henry IV) than the parts it calls a Vice (the
       words and patterns of RQ2; parts dated before 1597: 7 and 9)? The
       share of clown-Vice pairs in which the clown is the nearer, with an
       exact p over all divisions of the 16 parts, in both spaces. All nine
       Vices are earlier than all seven clowns, so date and type cannot be
       separated here.

Proposition 33 (Pearlman): round characters resemble several centres and none
strongly; flat characters sit deep in one
  33a  His three pairs: Julia and Juliet, Talbot and Hotspur, Titus and
       Hamlet. Typicality, margin and centres near, each for its length.
       Predicted: the later of each pair has the lower typicality, the lower
       margin and the more centres near. Three pairs cannot reach
       significance by a count of signs (3 of 3 has a chance of 1 in 8).
  33b  Falstaff (three texts): the same three values. Predicted as for the
       later of a pair.
  33c  The same question for all of Shakespeare's large parts (1,000 words or
       more): plays first performed up to 1594 against plays of 1595 to 1601
       (the three earlier characters are dated 1590 to 1594, the three later
       1595 to 1601). One value per play (the mean of the length-adjusted
       measure over its large parts); the difference of the two groups; p
       from 10,000 shuffles of the plays between the groups. The same for
       plays not credited to Shakespeare, 1590-1594 against 1595-1601, and
       the difference between the two differences with an interval.

Proposition 21 (Clemen): the characters of one play differ little in speech
in Shakespeare's early plays; in the middle period only some types have a
language of their own; from Hamlet to Antony and Cleopatra every character of
a tragedy has; in the romances this declines
  Measure   Unadjusted space, with the average of all clustered parts taken
            out first. For each part of a play: 1 minus the cosine between
            the part and the average of the other clustered parts of the
            play. Plays with at least 5 clustered parts. Long parts, and
            parts in plays whose other parts are long or many, are nearer to
            the rest of their play whoever wrote them, so the value is set
            against a regression fitted on all plays (the tenth of length of
            the part; the number of other parts and their mean log length,
            each with its square). A play's differentiation is the mean of
            what is left over its parts, in standard deviations of the plays.
            Second version: parts of 500 words or more only (plays with at
            least 4).
  Groups    Shakespeare's plays (credited to him without a question mark, as
            in RQ17 and RQ18) by Clemen's own division. Early: first performed
            up to 1594. Middle: 1595 to 1599. Tragedies: the six plays with a
            chapter in his part on the great tragedies (Hamlet, Othello, King
            Lear, Coriolanus, Antony and Cleopatra, Timon of Athens) and
            Macbeth, which lies between them. Romances: the three with a
            chapter in his part on the romances (The Tempest, The Winter's
            Tale, Cymbeline). His other plays from 1600 are shown and belong
            to no group.
  21a  Contrasts: middle minus early, tragedies minus middle, tragedies minus
       early, romances minus tragedies; p from 20,000 shuffles of the plays
       between the two groups. Clemen predicts +, +, +, -.
  21b  The site dates King John 1591; most editions date it 1595-96. The
       contrasts are repeated with King John in the middle group.
  21c  Shakespeare's or the period's: plays not credited to Shakespeare,
       first performed 1590-1594, 1595-1599, 1600-1608 and 1609-1613: the
       mean of each span, the same contrasts between spans, and Shakespeare's
       group minus the other plays of the same span. For 1600-1608 also the
       other authors' tragedies alone, and for 1609-1613 their romances and
       tragicomedies alone, since each of Clemen's last two groups is of one
       kind.

Proposition 30 (Lunney): "debatable" characters (Faustus first, then Richard
II, Hamlet, Macbeth) against merely "complicated" ones (Richard III,
Hieronimo, Tamburlaine, Barabas, Volpone)
  30a  Contested membership. Stability and margin, each for its length, for
       her four debatable characters and six complicated parts (Tamburlaine
       in both parts). Predicted by the survey: the debatable are lower on
       both. The difference of the mean places, with an exact p over the 210
       ways to choose four of the ten.
  30b  Does Faustus sit with Marlowe's other heroes: whether he shares a
       cluster with Tamburlaine (each part) and Barabas on the site and in
       each of the five refits; the same for Faustus with Richard II, Hamlet
       and Macbeth; and the rank of Tamburlaine and Barabas among Faustus's
       earlier characters.
  30c  Her line of descent. Rank among earlier characters: Faustus and
       Richard II for Hamlet; Faustus for Richard II; Hieronimo for Hamlet
       (known from RQ6); Philologus for Faustus and Cambises for Macbeth (the
       figures she says they supplant).
  30d  "Complication ... led to Volpone rather than Hamlet": the place of each
       earlier complicated part (Richard III, Hieronimo, Tamburlaine twice,
       Barabas) among Volpone's earlier characters and among Hamlet's, as the
       share of earlier characters that are further away. Predicted: higher
       for Volpone in each of the five.
  30e  Her dating (1585 to 1595) was tested in RQ13 and is reported from it.
       Her second measure (a character who does not take up the words of the
       speech before) needs the order of speeches and cannot be computed.
Proposition 10 (Whately) is read from the table of 30a: Macbeth should stand
between centres (a low margin, more centres near) and Richard III near one.
One pair; an illustration, not a test.

Added on 8 December 2026 (not fixed in advance), when the page was computed
again with the corrected catalogue records (PROVENANCE_LOG Entry 022)
  The novelty of a part (test 29) rests, as in RQ13, on one random sample of
  100 earlier parts. That is enough for a correlation over thousands of
  parts (29a). For a single part the place among all parts depends on the
  sample: the published page gave the Falstaff of 1 Henry IV 83%, and the
  same rule gave 53% when the dated set changed and the sample was drawn
  anew. Test 29b therefore also gives (i) the lowest and highest place of
  each Falstaff text in twenty other samples (seeds 1 to 20) and (ii) its
  place when the value is averaged exactly over all samples of 100
  (expected_top_mean, the function used for the nearness of 29b). What the
  page says of the novelty of a single part rests on (ii), with the range
  (i) beside it. It no longer calls the Falstaff of 1 Henry IV novel.

Usage:  python code/case_studies/rq25_claims_of_the_criticism.py
"""
from __future__ import annotations

import html
import itertools
import re
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import gammaln
from scipy.stats import spearmanr

import common as C
from common import tag, clink, table

SLUG = "rq25-claims-of-the-criticism"
N_BOOT = 2000
FALSTAFF = {"A11966::FALSTAFF": "1 Henry IV", "A11974::FALSTAFF": "2 Henry IV",
            "A11954.3::FALSTAFF": "The Merry Wives of Windsor"}
OLDCASTLE = ["A08469::SIR JOHN", "A08469::OLDCASTLE"]
PAIRS33 = [("A11954.2::JULIA", "A11954.28::JULIET"), ("A11954.20::TALBOT", "A11966::HOTSPUR"),
           ("A12017::TITUS", "A11954.32::HAMLET")]
DEBATABLE = ["A07009::FAUSTUS", "A11994::RICHARD", "A11954.32::HAMLET", "A11954.31::MACBETH"]
COMPLICATED = ["A11954.23::RICHARD", "A04942::HIERONIMO", "A07004.1::TAMBURLAINE",
               "A07004.2::TAMBURLAINE", "A06991::BARABAS", "A04632.6::VOLPONE"]
SUPPLANTED = [("A68918::PHILOLOGUS", "A07009::FAUSTUS"), ("A10041::CAMBISES", "A11954.31::MACBETH")]
SH_TRAG = ["A11954.32", "A11954.34", "A11978", "A11954.31", "A11954.35", "A11954.29", "A11954.26"]
SH_ROM = ["A11954.1", "A11954.14", "A11954.36"]
KING_JOHN = "A11954.15"
TYPE_PAT = {"Vice": r"\b(?:the|a) vice\b(?![-\w])", "clown": r"\bclown"}      # as in RQ2


# ---------------------------------------------------------------- small helpers
def _logc(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


_W = {}


def expected_top_mean(v, m=100, j=5):
    """The mean, over all samples of m of the values v, of the mean of the j largest values
    of the sample (exact). The r-th largest of all N values is the q-th largest of a sample
    with probability C(r-1, q-1) C(N-r, m-q) / C(N, m)."""
    v = np.sort(np.asarray(v, float))[::-1]
    n = len(v)
    if n not in _W:
        r = np.arange(1, n + 1)
        w = np.zeros(n)
        for q in range(1, j + 1):
            okk = (r - 1 >= q - 1) & (n - r >= m - q)
            lw = _logc(r - 1, q - 1) + _logc(np.maximum(n - r, 0), m - q) - _logc(n, m)
            w += np.where(okk, np.exp(np.where(okk, lw, -np.inf)), 0.0)
        assert abs(w.sum() - j) < 1e-6
        _W[n] = w / j
    return float(_W[n] @ v)


def play_groups(plays):
    plays = np.asarray(plays)
    return [np.where(plays == p)[0] for p in pd.unique(plays)]


def boot_plays(stat, plays, n=N_BOOT, seed=0):
    """95% interval of stat(row indexes) from n resamples of whole plays."""
    g = play_groups(plays)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        pick = rng.integers(0, len(g), len(g))
        out.append(stat(np.concatenate([g[k] for k in pick])))
    return np.quantile(np.array(out, float), [.025, .975], axis=0)


def shuffle_diff(a, b, n=20000, seed=0):
    """mean(b) - mean(a) and a two-sided p from n shuffles of the values between the groups."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    obs = b.mean() - a.mean()
    v = np.concatenate([a, b])
    rng = np.random.default_rng(seed)
    null = np.empty(n)
    for i in range(n):
        q = rng.permutation(v)
        null[i] = q[len(a):].mean() - q[:len(a)].mean()
    return float(obs), float(((np.abs(null) >= abs(obs) - 1e-12).sum() + 1) / (n + 1))


def boot_mean(v, n=N_BOOT, seed=0):
    v = np.asarray(v, float)
    rng = np.random.default_rng(seed)
    b = rng.choice(v, (n, len(v))).mean(1)
    return float(v.mean()), float(np.quantile(b, .025)), float(np.quantile(b, .975))


def boot_diff(a, b, n=N_BOOT, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    d = rng.choice(b, (n, len(b))).mean(1) - rng.choice(a, (n, len(a))).mean(1)
    return float(b.mean() - a.mean()), float(np.quantile(d, .025)), float(np.quantile(d, .975))


def differentiation(T, R, min_words, min_parts):
    """Proposition 21. Per part: 1 - cosine between the part and the average of the other
    parts of its play (unadjusted vectors with the average of all clustered parts taken
    out), and what is left of it after a regression on the lengths (see the header).
    Returns (parts, plays, R squared of the regression)."""
    logw = np.log(T.n_words.values.astype(float))
    X = R - R.mean(0)
    X = X / np.linalg.norm(X, axis=1, keepdims=True)
    use = T.n_words.values >= min_words
    rows = []
    for idx in play_groups(T.TCP.values):
        idx = idx[use[idx]]
        if len(idx) < min_parts:
            continue
        s = X[idx].sum(0)
        oth = (s[None, :] - X[idx]) / (len(idx) - 1)
        cos = (X[idx] * oth).sum(1) / np.linalg.norm(oth, axis=1)
        rows.append(pd.DataFrame(dict(row=idx, TCP=T.TCP.values[idx[0]], d=1 - cos,
                                      n_oth=len(idx) - 1,
                                      mlw=(logw[idx].sum() - logw[idx]) / (len(idx) - 1),
                                      logw=logw[idx])))
    D = pd.concat(rows, ignore_index=True)
    D["lb"] = pd.qcut(D.logw, 10, labels=False)
    ln = np.log(D.n_oth.values.astype(float))
    Xd = np.column_stack([np.eye(10)[D.lb.values], ln, ln ** 2, D.mlw.values, D.mlw.values ** 2])
    beta = np.linalg.lstsq(Xd, D.d.values, rcond=None)[0]
    fit = Xd @ beta
    D["res"] = D.d.values - fit
    r2 = 1 - ((D.d - fit) ** 2).sum() / ((D.d - D.d.mean()) ** 2).sum()
    P = D.groupby("TCP").agg(res=("res", "mean"), raw=("d", "mean"), parts=("d", "size"),
                             mean_logw=("logw", "mean"))
    P["z"] = (P.res - P.res.mean()) / P.res.std()
    return D, P, float(r2)


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    A, R = sp["adj"][m], sp["raw"][m]
    plays = T.TCP.values
    row = {c: i for i, c in enumerate(T.character_id)}
    for c in list(FALSTAFF) + OLDCASTLE + [x for p in PAIRS33 for x in p] + DEBATABLE + COMPLICATED \
            + [x for p in SUPPLANTED for x in p]:
        assert c in row, c
    lab = T.cluster.values
    n = len(T)

    # ------------------------------------------------------------ shared measures
    T["lb"] = pd.qcut(np.log(T.n_words), 10, labels=False)
    Sc = A @ sp["centroids"].T
    order = np.argsort(-Sc, 1)
    own = Sc[np.arange(n), lab]
    assert np.abs(own - T.centroid_sim.values).max() < 1e-3
    T["typ"] = T.centroid_sim.values
    T["c2"] = np.where(order[:, 0] == lab, order[:, 1], order[:, 0])
    T["margin"] = own - Sc[np.arange(n), T.c2.values]
    posS = np.clip(Sc, 0, None)
    T["centres"] = posS.sum(1) ** 2 / (posS ** 2).sum(1)
    ref = C.refits(t, sp)
    co = np.zeros(n)
    for r in ref:                                   # as in RQ1
        for k in range(25):
            idx = np.where(lab == k)[0]
            cnt = pd.Series(r[idx]).value_counts()
            co[idx] += (cnt[r[idx]].values - 1) / (len(idx) - 1)
    T["kept"] = co / len(ref)
    for c in ("typ", "margin", "centres", "kept"):
        T[c + "_pct"] = T.groupby("lb")[c].rank(pct=True)
        T[c + "_adj"] = T[c] - T.groupby("lb")[c].transform("mean")
    T["gc"] = T.genre.map(C.genre_class)
    T["sh"] = T.author.map(lambda s: "Shakespeare, William" in C.author_names(s))
    assert T[T.sh].TCP.nunique() == 38 and not T.sh[T.TCP.isin(["A21144", "A20951"])].any()   # Edward III, Arden
    top_tenth_from = int(T[T.lb == 9].n_words.min())
    RES = dict(top_tenth_from=top_tenth_from, n_top_tenth=int((T.lb == 9).sum()))

    # ------------------------------------------------------------ graph and novelty
    G, top, ok, S, valid = C.ancestor_graph(t, sp, "adj", 10)
    G = G.copy()
    G["score"] = G.children / G.expected
    gy = G.yg.values
    gtcp = G.TCP.values
    grow = {c: i for i, c in enumerate(G.character_id)}
    rng13 = np.random.default_rng(42)               # the sample of RQ13, drawn the same way
    pools = [np.where(valid[i] & (gy >= gy[i] - 20))[0] for i in range(len(G))]

    def nov_draw(rng_):
        v = np.full(len(G), np.nan)
        for i, pool in enumerate(pools):
            if len(pool) >= 100:
                v[i] = 1 - np.sort(S[i, rng_.choice(pool, 100, replace=False)])[-5:].mean()
        return v

    G["novelty"] = nov_draw(rng13)
    G["band5"] = G.yg // 5 * 5

    def for_date(v):
        v = pd.Series(v, index=G.index)
        return (v - v.groupby(G.band5).transform("mean")).values

    G["nov_adj"] = for_date(G.novelty.values)
    # added on 8 December 2026 (see the header): twenty other samples, and the value averaged over all samples
    NOV_OTHER = [for_date(nov_draw(np.random.default_rng(seed))) for seed in range(1, 21)]
    G["nov_all_adj"] = for_date(np.array([1 - expected_top_mean(S[i, pool]) if len(pool) >= 100 else np.nan
                                          for i, pool in enumerate(pools)]))

    def place_of(a, i):
        return float((a[~np.isnan(a)] < a[i]).mean())
    G = G.merge(T[["character_id", "typ_adj", "typ_pct", "lb"]], on="character_id", how="left")
    assert (G.character_id.values == np.array(list(grow))).all()

    # ------------------------------------------------------------ 29a
    E = G[G.expected >= 5].copy()
    E["band"] = pd.cut(E.score.rank(pct=True), [0, .5, .8, .95, 1.0],
                       labels=["lowest half", "50% to 80%", "80% to 95%", "top 5%"])
    Ei = E.index.values
    sc_, ty_, nv_ = G.score.values, G.typ_adj.values, G.nov_adj.values

    def rho(idx, y):
        k = idx[~np.isnan(y[idx])]
        return spearmanr(sc_[k], y[k]).statistic

    def top_gap(idx, y, cut):
        k = idx[~np.isnan(y[idx])]
        hi = sc_[k] >= cut
        return y[k][hi].mean() - y[k][~hi].mean()

    cut95 = float(E.score.quantile(.95))
    r29 = {}
    for key, y in (("typicality", ty_), ("novelty", nv_)):
        within = np.mean([rho(Ei[E.lb.values == b], y) for b in range(10)])
        lo, hi = boot_plays(lambda rel: rho(Ei[rel], y), E.TCP.values, seed=2051)
        glo, ghi = boot_plays(lambda rel: top_gap(Ei[rel], y, cut95), E.TCP.values, seed=2052)
        col = "typ_adj" if key == "typicality" else "nov_adj"
        bands = []
        for b, g in E[E[col].notna()].groupby("band", observed=True):
            blo, bhi = boot_plays(lambda rel, g=g: g[col].values[rel].mean(), g.TCP.values, seed=2053)
            bands.append((str(b), len(g), float(g[col].mean()), float(blo), float(bhi)))
        r29[key] = dict(rho=float(rho(Ei, y)), lo=float(lo), hi=float(hi), within=float(within),
                        gap=float(top_gap(Ei, y, cut95)), gap_lo=float(glo), gap_hi=float(ghi),
                        n=int((~np.isnan(y[Ei])).sum()), bands=bands)
    r29["rho_len"] = float(spearmanr(E.score, np.log(E.n_words)).statistic)
    r29["nov_all_rho"] = float(rho(Ei, G.nov_all_adj.values))
    r29["nov_draw_agree"] = [float(spearmanr(a[~np.isnan(a)], G.nov_all_adj.values[~np.isnan(a)]).statistic)
                             for a in [G.nov_adj.values] + NOV_OTHER]
    r29["n_scored"] = len(E)
    r29["cut95"] = cut95
    RES["29a"] = r29

    # ------------------------------------------------------------ 29b
    span = np.where((gy >= 1590) & (gy <= 1604))[0]
    before = np.full(len(G), np.nan)
    after = np.full(len(G), np.nan)
    for i in span:
        other = gtcp != gtcp[i]
        pb = np.where(other & (gy < gy[i]) & (gy >= gy[i] - 20))[0]
        pa = np.where(other & (gy > gy[i]) & (gy <= gy[i] + 20))[0]
        if len(pb) >= 100 and len(pa) >= 100:
            before[i] = expected_top_mean(S[i, pb])
            after[i] = expected_top_mean(S[i, pa])
    G["near_before"], G["near_after"] = before, after
    G["gain"] = G.near_after - G.near_before
    Gs = G[G.gain.notna()]
    fal = []
    for cid, play in FALSTAFF.items():
        g = G.loc[grow[cid]]
        fal.append(dict(cid=cid, play=play, words=int(g.n_words), cluster=int(g.cluster),
                        children=int(g.children), expected=float(g.expected), score=float(g.score),
                        score_pct=float((E.score < g.score).mean()),
                        typ=float(T.typ[row[cid]]), typ_pct=float(T.typ_pct[row[cid]]),
                        nov_pct=float((G.nov_adj.dropna() < g.nov_adj).mean()),
                        nov_other=[place_of(a, grow[cid]) for a in NOV_OTHER],
                        nov_all_pct=place_of(G.nov_all_adj.values, grow[cid]),
                        near_before=float(g.near_before), near_after=float(g.near_after),
                        gain=float(g.gain), gain_pct=float((Gs.gain < g.gain).mean())))
    RES["29b"] = dict(rows=fal, n_span=len(Gs), mean_gain=float(Gs.gain.mean()),
                      share_positive=float((Gs.gain > 0).mean()))

    # ------------------------------------------------------------ 29c
    def rank_among(X, i, j, cand):
        s = X @ X[i]
        return int((s[cand] > s[j]).sum() + 1), int(cand.sum())

    r29c = []
    for a in FALSTAFF:
        for b in list(FALSTAFF) + (OLDCASTLE if a == "A11966::FALSTAFF" else []):
            if a == b:
                continue
            cand = plays != plays[row[a]]
            ra = rank_among(A, row[a], row[b], cand)
            rr = rank_among(R, row[a], row[b], cand)
            r29c.append(dict(of=a, target=b, rank_adj=ra[0], rank_raw=rr[0], n=ra[1]))
    RES["29c"] = r29c

    # ------------------------------------------------------------ 29d
    win = ((T.yg >= 1587) & (T.yg <= 1607)).values
    pos_ = (T.gc == "Comedy").values & win
    neg_ = (T.gc == "History").values & win
    sc = C.axis_scores(R, pos_, neg_, plays)
    z = (sc - sc[neg_].mean()) / (sc[pos_].mean() - sc[neg_].mean())
    r29d = dict(auc=C.auc(sc[pos_], sc[neg_]), n_comedy=int(pos_.sum()), n_history=int(neg_.sum()),
                plays_comedy=int(T[pos_].TCP.nunique()), plays_history=int(T[neg_].TCP.nunique()), rows=[])
    for cid, play in FALSTAFF.items():
        i = row[cid]
        rest = (plays == plays[i]) & (T.character_id.values != cid)
        r29d["rows"].append(dict(cid=cid, play=play, falstaff=float(z[i]), rest=float(z[rest].mean()),
                                 n_rest=int(rest.sum()), pct_in_play=float((z[rest] < z[i]).mean())))
    RES["29d"] = r29d

    # ------------------------------------------------------------ 29e
    i0 = row["A11966::FALSTAFF"]
    earlier = (T.yg.values < T.yg.values[i0]) & (plays != plays[i0])
    hold = {k: np.where(earlier & T.role_line.fillna("").str.contains(p, flags=re.I, regex=True).values)[0]
            for k, p in TYPE_PAT.items()}
    r29e = dict(n_vice=len(hold["Vice"]), n_clown=len(hold["clown"]), n_earlier=int(earlier.sum()), spaces={})
    both = np.concatenate([hold["clown"], hold["Vice"]])
    r29e["plays_of_holders"] = len(set(plays[both]))
    for key, X in (("adj", A), ("raw", R)):
        s_one = X @ X[i0]
        s_all = s_one[earlier]
        pct = {k: [float((s_all < s_one[j]).mean()) for j in v] for k, v in hold.items()}
        sv = s_one[both]
        k_ = len(hold["clown"])
        obs = C.auc(sv[:k_], sv[k_:])
        null = np.array([C.auc(sv[list(c)], np.delete(sv, list(c)))
                         for c in itertools.combinations(range(len(both)), k_)])
        r29e["spaces"][key] = dict(auc=float(obs), p=float((np.abs(null - .5) >= abs(obs - .5) - 1e-12).mean()),
                                   n_splits=len(null), pct=pct,
                                   median_clown=float(np.median(pct["clown"])),
                                   median_vice=float(np.median(pct["Vice"])))
    r29e["holders"] = {k: [T.character_id[j] for j in v] for k, v in hold.items()}
    r29e["median_words"] = {k: float(np.median(T.n_words.values[v])) for k, v in hold.items()}
    r29e["years"] = {k: (int(T.yg.values[v].min()), int(T.yg.values[v].max())) for k, v in hold.items()}
    RES["29e"] = r29e

    # ------------------------------------------------------------ added after the first results (see the page)
    # (i) The count of followers turned round in time. If the score of 29a records imitation,
    # it should not be matched by a count that runs backward: how many EARLIER parts have a
    # part among their ten nearest LATER parts of other plays, against the number expected.
    chL, exL = C.backward_counts(S, valid, 10)
    G["back_children"], G["back_expected"] = chL, exL
    G["back_score"] = np.where(exL >= 5, chL / np.where(exL > 0, exL, 1), np.nan)
    B = G[(G.expected >= 5) & (G.back_expected >= 5)]
    Bi = B.index.values
    bs_ = G.back_score.values

    def rho2(idx, a, b):
        return spearmanr(a[idx], b[idx]).statistic

    add = dict(n=len(B),
               back_typ=float(rho2(Bi, bs_, ty_)), fwd_typ=float(rho2(Bi, sc_, ty_)),
               fwd_back=float(rho2(Bi, sc_, bs_)))
    for key, (a, b) in dict(back_typ=(bs_, ty_), fwd_back=(sc_, bs_)).items():
        lo, hi = boot_plays(lambda rel, a=a, b=b: rho2(Bi[rel], a, b), B.TCP.values, seed=2091)
        add[key + "_ci"] = (float(lo), float(hi))
    add["falstaff"] = [dict(cid=c, back_children=int(G.back_children[grow[c]]),
                            back_expected=float(G.back_expected[grow[c]])) for c in FALSTAFF]
    # (ii) the nearest parts of other plays to the Falstaff of 1 Henry IV, for the reader
    i0 = row["A11966::FALSTAFF"]
    cand0 = plays != plays[i0]
    near = {}
    for key, X in (("adj", A), ("raw", R)):
        s_one = np.where(cand0, X @ X[i0], -9)
        near[key] = [(T.character_id[j], float(s_one[j])) for j in np.argsort(-s_one)[:12]]
    add["nearest_falstaff"] = near
    RES["added"] = add

    # ------------------------------------------------------------ 33a, 33b
    def vals(cid):
        r = T.loc[row[cid]]
        return dict(cid=cid, words=int(r.n_words), year=int(r.yg), cluster=int(r.cluster), second=int(r.c2),
                    typ=float(r.typ), typ_pct=float(r.typ_pct), margin=float(r.margin),
                    margin_pct=float(r.margin_pct), centres=float(r.centres),
                    centres_pct=float(r.centres_pct), kept=float(r.kept), kept_pct=float(r.kept_pct),
                    tenth=int(r.lb))

    RES["33a"] = [(vals(a), vals(b)) for a, b in PAIRS33]
    RES["33b"] = [vals(c) for c in FALSTAFF]

    # ------------------------------------------------------------ 33c
    big = T[(T.n_words >= 1000) & T.yg.notna()]
    r33c = {}
    for col in ("typ_adj", "margin_adj", "centres_adj"):
        pm = big.groupby("TCP").agg(v=(col, "mean"), yg=("yg", "first"), sh=("sh", "first"))
        g = dict(sh_early=pm[pm.sh & (pm.yg <= 1594)].v.values,
                 sh_late=pm[pm.sh & (pm.yg >= 1595) & (pm.yg <= 1601)].v.values,
                 ot_early=pm[~pm.sh & (pm.yg >= 1590) & (pm.yg <= 1594)].v.values,
                 ot_late=pm[~pm.sh & (pm.yg >= 1595) & (pm.yg <= 1601)].v.values)
        d_sh, p_sh = shuffle_diff(g["sh_early"], g["sh_late"], 10000, seed=2061)
        d_ot, p_ot = shuffle_diff(g["ot_early"], g["ot_late"], 10000, seed=2062)
        rng = np.random.default_rng(2063)
        dd = []
        for _ in range(N_BOOT):
            b = {k: rng.choice(v, len(v)).mean() for k, v in g.items()}
            dd.append((b["sh_late"] - b["sh_early"]) - (b["ot_late"] - b["ot_early"]))
        r33c[col] = dict(n={k: len(v) for k, v in g.items()}, mean={k: float(v.mean()) for k, v in g.items()},
                         d_sh=d_sh, p_sh=p_sh, d_ot=d_ot, p_ot=p_ot, dd=float(d_sh - d_ot),
                         dd_lo=float(np.quantile(dd, .025)), dd_hi=float(np.quantile(dd, .975)),
                         sd_parts=float(T[col].std()))
    r33c["n_parts"] = dict(sh_early=int((big.sh & (big.yg <= 1594)).sum()),
                           sh_late=int((big.sh & (big.yg >= 1595) & (big.yg <= 1601)).sum()),
                           ot_early=int((~big.sh & (big.yg >= 1590) & (big.yg <= 1594)).sum()),
                           ot_late=int((~big.sh & (big.yg >= 1595) & (big.yg <= 1601)).sum()))
    RES["33c"] = r33c

    # ------------------------------------------------------------ 21
    meta = T.groupby("TCP").agg(title=("title", "first"), yg=("yg", "first"), gc=("gc", "first"),
                                sh=("sh", "first"), author=("author", "first"))

    def group_of(tcp, r, kj_middle=False):
        if not r.sh:
            return None
        if tcp in SH_TRAG:
            return "tragedies"
        if tcp in SH_ROM:
            return "romances"
        if kj_middle and tcp == KING_JOHN:
            return "middle"
        if r.yg <= 1594:
            return "early"
        if r.yg <= 1599:
            return "middle"
        return "other, from 1600"

    def span_of(r):
        if r.sh or pd.isna(r.yg):
            return None
        for lo, hi in ((1590, 1594), (1595, 1599), (1600, 1608), (1609, 1613)):
            if lo <= r.yg <= hi:
                return f"{lo}-{hi}"
        return None

    CONTRASTS = [("early", "middle", "+"), ("middle", "tragedies", "+"), ("early", "tragedies", "+"),
                 ("tragedies", "romances", "-")]
    SPANS = {"early": "1590-1594", "middle": "1595-1599", "tragedies": "1600-1608", "romances": "1609-1613"}
    r21 = {}
    DIFF = {}
    for ver, (mw, mp) in (("all", (150, 5)), ("large", (500, 4))):
        D, P, r2 = differentiation(T, R, mw, mp)
        P = P.join(meta)
        P["group"] = [group_of(k, r) for k, r in P.iterrows()]
        P["group_kj"] = [group_of(k, r, True) for k, r in P.iterrows()]
        P["span"] = [span_of(r) for _, r in P.iterrows()]
        DIFF[ver] = P
        out = dict(r2=r2, n_plays=len(P), n_parts=len(D),
                   check_len=float(spearmanr(P.z, P.mean_logw).statistic),
                   check_parts=float(spearmanr(P.z, P.parts).statistic), groups={}, spans={},
                   contrasts=[], contrasts_kj=[], span_contrasts=[], sh_minus_others=[], kinds={})
        for gname in ("early", "middle", "tragedies", "romances", "other, from 1600"):
            v = P[P.group == gname].z.values
            out["groups"][gname] = (len(v),) + boot_mean(v, seed=2071)
        for s in SPANS.values():
            v = P[P.span == s].z.values
            out["spans"][s] = (len(v),) + boot_mean(v, seed=2072)
        for a, b, sign in CONTRASTS:
            for col, key in (("group", "contrasts"), ("group_kj", "contrasts_kj")):
                d, p = shuffle_diff(P[P[col] == a].z.values, P[P[col] == b].z.values, 20000, seed=2073)
                out[key].append(dict(a=a, b=b, predicted=sign, diff=d, p=p,
                                     n_a=int((P[col] == a).sum()), n_b=int((P[col] == b).sum())))
            d, p = shuffle_diff(P[P.span == SPANS[a]].z.values, P[P.span == SPANS[b]].z.values, 20000, seed=2074)
            out["span_contrasts"].append(dict(a=SPANS[a], b=SPANS[b], diff=d, p=p))
        for gname, s in SPANS.items():
            d, lo, hi = boot_diff(P[P.span == s].z.values, P[P.group == gname].z.values, seed=2075)
            _, p = shuffle_diff(P[P.span == s].z.values, P[P.group == gname].z.values, 20000, seed=2076)
            out["sh_minus_others"].append(dict(group=gname, span=s, diff=d, lo=lo, hi=hi, p=p))
        ot = P[P.span == "1600-1608"]
        v = ot[ot.gc == "Tragedy"].z.values
        w = ot[ot.gc != "Tragedy"].z.values
        d, p = shuffle_diff(w, v, 20000, seed=2077)
        out["kinds"]["tragedy_1600_1608"] = dict(n=len(v), mean=boot_mean(v, seed=2078), n_rest=len(w),
                                                 rest=float(w.mean()), diff=d, p=p)
        d2, lo2, hi2 = boot_diff(v, P[P.group == "tragedies"].z.values, seed=2079)
        out["kinds"]["sh_trag_minus_other_trag"] = dict(diff=d2, lo=lo2, hi=hi2,
                                                        p=shuffle_diff(v, P[P.group == "tragedies"].z.values, 20000, seed=2080)[1])
        ot = P[P.span == "1609-1613"]
        v = ot[ot.gc.isin(["Romance", "Tragicomedy"])].z.values
        out["kinds"]["romance_1609_1613"] = dict(n=len(v), mean=boot_mean(v, seed=2081) if len(v) else None)
        if len(v) >= 2:
            d3, lo3, hi3 = boot_diff(v, P[P.group == "romances"].z.values, seed=2082)
            out["kinds"]["sh_rom_minus_other_rom"] = dict(diff=d3, lo=lo3, hi=hi3)
        # all plays by genre class, for the reader (not a test)
        out["by_genre"] = {k: (int(len(g)), float(g.z.mean())) for k, g in P.groupby("gc") if len(g) >= 10}
        r21[ver] = out
    RES["21"] = r21

    # ------------------------------------------------------------ 30a
    ten = DEBATABLE + COMPLICATED
    r30 = dict(rows=[dict(vals(c), kind="debatable" if c in DEBATABLE else "complicated") for c in ten])
    for col in ("kept_pct", "margin_pct", "centres_pct", "typ_pct"):
        v = np.array([T[col][row[c]] for c in ten])
        obs = v[:4].mean() - v[4:].mean()
        null = np.array([v[list(c)].mean() - np.delete(v, list(c)).mean()
                         for c in itertools.combinations(range(10), 4)])
        r30[col] = dict(debatable=float(v[:4].mean()), complicated=float(v[4:].mean()), diff=float(obs),
                        p_lower=float((null <= obs + 1e-12).mean()),
                        p_two=float((np.abs(null) >= abs(obs) - 1e-12).mean()))
    RES["30a"] = r30

    # ------------------------------------------------------------ 30b
    def together(a, b):
        i, j = row[a], row[b]
        return dict(a=a, b=b, site=bool(lab[i] == lab[j]), refits=int((ref[:, i] == ref[:, j]).sum()))

    def earlier_rank(later, earlier_cid):
        i, j = row[later], row[earlier_cid]
        cand = (T.yg.values < T.yg.values[i]) & (plays != plays[i])
        assert cand[j], (later, earlier_cid)
        ra, rr = rank_among(A, i, j, cand), rank_among(R, i, j, cand)
        nn = ra[1]
        return dict(later=later, earlier=earlier_cid, n=nn, rank_adj=ra[0], rank_raw=rr[0],
                    pct_adj=(nn - ra[0]) / (nn - 1), pct_raw=(nn - rr[0]) / (nn - 1))

    fau = "A07009::FAUSTUS"
    marl = ["A07004.1::TAMBURLAINE", "A07004.2::TAMBURLAINE", "A06991::BARABAS"]
    RES["30b"] = dict(
        together=[together(fau, c) for c in marl + ["A11994::RICHARD", "A11954.32::HAMLET", "A11954.31::MACBETH"]],
        ranks=[earlier_rank(fau, c) for c in marl],
        chance_refit=float(np.mean([((np.bincount(r) / n) ** 2).sum() for r in ref])),
        chance_site=float(((np.bincount(lab) / n) ** 2).sum()),
        mean_kept=float(T.kept.mean()))

    # ------------------------------------------------------------ 30c, 30d
    ham, r2_ = "A11954.32::HAMLET", "A11994::RICHARD"
    RES["30c"] = [earlier_rank(ham, fau), earlier_rank(ham, r2_), earlier_rank(r2_, fau),
                  earlier_rank(ham, "A04942::HIERONIMO")] + [earlier_rank(b, a) for a, b in SUPPLANTED]
    vol = "A04632.6::VOLPONE"
    earlier5 = ["A11954.23::RICHARD", "A04942::HIERONIMO", "A07004.1::TAMBURLAINE", "A07004.2::TAMBURLAINE",
                "A06991::BARABAS"]
    RES["30d"] = [dict(part=c, volpone=earlier_rank(vol, c), hamlet=earlier_rank(ham, c)) for c in earlier5]

    # ------------------------------------------------------------ tables beside the page
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    named = list(dict.fromkeys(list(FALSTAFF) + OLDCASTLE + [x for p in PAIRS33 for x in p] + ten
                               + [x for p in SUPPLANTED for x in p]))
    NC = pd.DataFrame([vals(c) for c in named])
    NC.insert(1, "character", [C.name_of(T.loc[row[c]]) for c in named])
    NC.insert(2, "play", [T.title[row[c]] for c in named])
    NC = NC.merge(G[["character_id", "children", "expected", "score", "novelty", "nov_adj", "near_before",
                     "near_after", "gain"]].rename(columns={"character_id": "cid"}), on="cid", how="left")
    NC.round(4).to_csv(C.OUT_DIR / "rq25_named_characters.csv", index=False)
    PD_ = DIFF["all"].join(DIFF["large"][["z", "parts"]].rename(columns={"z": "z_large_parts", "parts": "large_parts"}))
    PD_[["title", "author", "yg", "gc", "parts", "raw", "res", "z", "large_parts", "z_large_parts", "group",
         "span"]].rename(columns={"yg": "first_performance", "gc": "genre_class", "raw": "mean_distance",
                                  "res": "mean_distance_adjusted", "z": "differentiation",
                                  "z_large_parts": "differentiation_large_parts", "group": "clemen_group",
                                  "span": "span_other_authors"}).round(4).to_csv(
        C.OUT_DIR / "rq25_play_differentiation.csv")

    import json
    print(json.dumps(RES, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))

    # ------------------------------------------------------------------ page
    pct = lambda v, d=0: f"{v * 100:.{d}f}%"
    num = lambda v, d=2: f"{v:.{d}f}".replace("-", "&minus;")

    def sgn(v, d=2):
        if abs(v) < 0.5 * 10 ** -d:
            return f"{0:.{d}f}"
        return f"{v:+.{d}f}".replace("-", "&minus;")

    siv = lambda lo, hi, d=2: f"{sgn(lo, d)} to {sgn(hi, d)}"
    vi = lambda v, lo, hi, d=2: f"{sgn(v, d)} ({siv(lo, hi, d)})"
    pv = lambda p: "p &lt; 0.001" if p < 0.001 else (f"p = {p:.3f}" if p < 0.1 else f"p = {p:.2f}")
    ordinal = lambda k: f"{k:,}" + ("th" if 10 <= k % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(k % 10, "th"))

    slug_of = {e["rq"]: e["slug"] for e in C.s7.CASE_STUDIES}
    slug_of.update({"RQ25": SLUG, "RQ26": "rq26-new-character-criticism", "RQ27": "rq27-female-roles",
                    "RQ28": "rq28-service-and-genre", "RQ29": "rq29-disguised-heroines"})
    rq = lambda k: f"<a href='{slug_of[f'RQ{k}']}.html'>RQ{k}</a>"

    def published(k, *phrases):
        """The scorecard reports pages already published. Each phrase taken from one of them
        must still stand on it, so that the scorecard cannot fall out of step."""
        p = C.OUT_DIR / f"{slug_of[f'RQ{k}']}.html"
        if not p.exists():
            print(f"   (RQ{k} is not built yet; its phrases are not checked)")
            return
        txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8"))).split())
        for ph in phrases:
            assert ph in txt, f"RQ{k} no longer says: {ph}"

    published(1, "Four regions hold together across refits")
    published(2, "6 of the 14 testable stage types are recovered from masked speech alone",
              "The braggart, the malcontent and the parasite are not recovered")
    published(3, "Leading parts are as typical as other parts of the same length")
    published(4, "the strongest organizing facet is gender")
    published(5, "32 of 47 are above their cluster's median typicality")
    published(7, "Correction, 8 December 2026", "Lowered from promising on 8 December 2026")
    published(10, "the shape alone cannot tell the transmission mechanisms apart", "What the star shape shows")
    published(20, "Correction, 8 December 2026", "24th and 48th among his 1,785")
    published(11, "Each preference is real but small")
    published(12, "every cluster has at least six members in every decade from the 1580s to the 1630s",
              "8 Martial kings & Roman gravity 1.02")
    published(13, "The corpus places a small change between about 1595 and 1603",
              "For atypicality (distance from the cluster centre) it falls at 1595",
              "1.1% and 0.4% of the variation between characters")      # 1.0% and 0.3% before the records were corrected (Entry 022)
    published(14, "The first-person rate does not change with date", "cannot be computed from the corpus text")
    published(15, "exact p = 0.15")
    published(18, "he ranks 17 of 19 for range", "All 19 authors lie within 0.012 of each other",
              "Macbeth and Falstaff are among the most isolated tenth of all characters",
              "Hamlet, Iago, Cleopatra and Rosalind are in the less isolated half")
    published(19, "The five parts Shakespeare wrote for Armin are a close group",
              "No actor's line can be shown with the casting evidence available")
    published(21, "55% correct over five genres against 45%", "(77% correct")
    published(23, "With part length allowed for, the lead does not differ from its cast")
    published(27, "78% of the time")
    published(28, "The axis is a ladder of rank")

    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ").lower() in docs_text(cid).lower(), f"quotation not in corpus text: {cid}"
        return text

    F1, F2, F3 = list(FALSTAFF)
    q_f1 = quote(F1, "banish plump Jack, and banish all the world")
    q_f1b = quote(F1, "what is honour? a word, what is in that word honour? what is that honour? air")
    q_f2 = quote(F2, "I am not only witty in my self, but the cause that wit is in other men")
    q_f3 = quote(F3, "I had been drowned, but that the shore was shelvy and shallow: a death that I abhor: for the "
                     "water swells a man; and what a thing should I have been, when I had been swelled?")
    SJ = "A08469::SIR JOHN"
    q_sj = quote(SJ, "Nay, I am a pitiful thief, all the hurt I do a man, I take but his purse, I'll kill no man")
    q_sj2 = quote(SJ, "Me thinks the King should be good to thieves be cause he has been a thief himself, though I "
                      "think now he be turned trueman. How? because he once robbed me before I fell to the trade my "
                      "self, when that foul villainous guts, that led him to all that rogery, was in's company "
                      "there, that Fall staff.")
    # shown with the word divided at a line end rejoined, and the name in its usual form in brackets
    q_sj2 = q_sj2.replace("be cause", "because").replace("Fall staff", "[Falstaff]")
    assert "I have my Doll, my concubine" in docs_text(SJ)
    # The corpus text of the priest's part also holds two stage directions and one speech of
    # another speaker. The page says so (added 8 December 2026, before publication).
    SJ_EXTRA = ["enter the Irish man with his master slain.", "The Irish man falls to rifle his master.",
                "Alas poe mester, S. Rishard Lee, be saint Patrick is rob and cut thy trote, for dee shame, and "
                "die money, and dee gold ring, be me truly is love thee well, but now dow be kill thee, be shit "
                "ten kanaue."]
    for x in SJ_EXTRA:
        assert x in docs_text(SJ), x
    sj_extra_words = sum(len(x.split()) for x in SJ_EXTRA)
    sj_words = int(T.loc[T.character_id == SJ, "n_words"].iloc[0])
    assert sj_words == len(docs_text(SJ).split())
    all_text = C._CACHE["speech"].reindex(T.character_id).fillna("").astype(str)
    n_exeunt = int(all_text.str.contains(r"\bexeunt\b", case=False, regex=True).sum())
    print(f"Sir John: {sj_extra_words} of {sj_words} words are not his; 'exeunt' in {n_exeunt} of {len(T)} parts")
    assert "how canst thou tell he has been a thief?" in docs_text("A08469::HENRY V")

    name = lambda cid: C.short(t, cid)
    link = lambda cid, year=True: C.who(t, cid, year=year)
    cl = lambda cid: clink(names, int(T.cluster[row[cid]]))
    V = {c: vals(c) for c in dict.fromkeys(list(FALSTAFF) + [x for p in PAIRS33 for x in p] + ten)}

    # ---- 29
    a29, n29 = r29["typicality"], r29["novelty"]
    assert a29["rho"] > 0.5 and a29["lo"] > 0.5 and n29["rho"] < -0.5 and n29["hi"] < -0.5
    assert abs(a29["rho"] - a29["within"]) < 0.02 and abs(n29["rho"] - n29["within"]) < 0.02
    sd_typ = float(T.typ.std())
    rows_29a = [("Typicality for its length", f"{a29['n']:,}", vi(a29["rho"], a29["lo"], a29["hi"]), sgn(a29["within"]),
                 vi(a29["gap"], a29["gap_lo"], a29["gap_hi"])),
                ("Novelty for its date", f"{n29['n']:,}", vi(n29["rho"], n29["lo"], n29["hi"]), sgn(n29["within"]),
                 vi(n29["gap"], n29["gap_lo"], n29["gap_hi"]))]
    fig29 = C.interval_svg([f"{b[0]} of the scores ({b[1]:,} parts)" for b in a29["bands"]],
                           [b[2] for b in a29["bands"]], [b[3] for b in a29["bands"]], [b[4] for b in a29["bands"]],
                           fmt="{:+.2f}", ref=0.0, ref_label="average for the length", marks={3}, left=235)
    assert [b[2] for b in a29["bands"]] == sorted(b[2] for b in a29["bands"])
    assert add["back_typ"] > 0.5 and add["fwd_back"] > 0.6
    top15 = E.nlargest(15, "score")
    assert (top15.typ_pct > 0.95).all()
    roster_place = T.groupby("cluster").centroid_sim.rank(ascending=False)     # place in the cluster's roster
    top15_place = [int(roster_place[row[c]]) for c in top15.character_id]
    assert max(top15_place) <= 20
    FA = {d["cid"]: d for d in fal}
    assert FA[F2]["score"] > 4 and FA[F1]["score"] < 0.2 and FA[F3]["children"] == 0
    assert all(d["gain"] > 0 for d in fal) and RES["29b"]["share_positive"] < 0.5
    rows_29b = [(link(d["cid"]), f"{d['words']:,}", clink(names, d["cluster"]),
                 f"{d['children']} / {num(d['expected'], 1)}", pct(d["score_pct"]), pct(d["typ_pct"]),
                 pct(d["nov_pct"]), f"{pct(min(d['nov_other']))} to {pct(max(d['nov_other']))}", pct(d["nov_all_pct"]),
                 num(d["near_before"], 3), num(d["near_after"], 3), sgn(d["gain"], 3),
                 pct(d["gain_pct"])) for d in fal]
    # wording of the Falstaff paragraph (added on 8 December 2026)
    assert FA[F2]["nov_all_pct"] < 0.25 and pct(max(FA[F2]["nov_other"] + [FA[F2]["nov_pct"]])) == "50%"   # "not novel"
    assert min(FA[F1]["nov_other"]) < 0.5 < max(FA[F1]["nov_other"]) and 0.5 < FA[F1]["nov_all_pct"] < 0.75   # "above the middle"
    assert FA[F1]["typ_pct"] < 0.33 and FA[F3]["typ_pct"] < 0.33 and FA[F2]["typ_pct"] > 0.8
    assert r29["nov_all_rho"] < n29["rho"] < -0.5 and min(r29["nov_draw_agree"]) > 0.8
    back = {d["cid"]: d for d in add["falstaff"]}
    R29c = {(d["of"], d["target"]): d for d in r29c}
    short_play = {F1: "1 Henry IV", F2: "2 Henry IV", F3: "The Merry Wives"}
    lab29c = lambda c: (f"Falstaff, <i>{short_play[c]}</i>" if c in FALSTAFF else
                        {"A08469::SIR JOHN": "Sir John of Wrotham, <i>1 Sir John Oldcastle</i>",
                         "A08469::OLDCASTLE": "Oldcastle, <i>1 Sir John Oldcastle</i>"}[c])
    rows_29c = [(lab29c(d["of"]), lab29c(d["target"]), f"{d['rank_adj']:,}", f"{d['rank_raw']:,}", f"{d['n']:,}")
                for d in r29c]
    assert R29c[(F1, F2)]["rank_raw"] == 1 and R29c[(F1, SJ)]["rank_adj"] < R29c[(F1, F3)]["rank_adj"]
    near_rows = [(f"{k + 1}", link(c), cl(c), num(s_, 2)) for k, (c, s_) in enumerate(add["nearest_falstaff"]["adj"])]
    near_ids = [c for c, _ in add["nearest_falstaff"]["adj"]]
    assert SJ in near_ids and "A08469::HARPOOLE" in near_ids
    n_cl0 = sum(int(T.cluster[row[c]]) == 0 for c in near_ids)
    D29 = {d["cid"]: d for d in r29d["rows"]}
    rows_29d = [(f"<i>{d['play']}</i>", sgn(d["falstaff"]), sgn(d["rest"]), sgn(d["falstaff"] - d["rest"]),
                 str(d["n_rest"]), pct(d["pct_in_play"])) for d in r29d["rows"]]
    drift = D29[F3]["falstaff"] - (D29[F1]["falstaff"] + D29[F2]["falstaff"]) / 2
    cast_shift = D29[F3]["rest"] - (D29[F1]["rest"] + D29[F2]["rest"]) / 2
    assert drift > 0.3 and cast_shift > drift and D29[F3]["pct_in_play"] == 1.0
    e_adj, e_raw = r29e["spaces"]["adj"], r29e["spaces"]["raw"]
    assert e_adj["auc"] > 0.8 and e_adj["p"] < 0.01 and e_raw["auc"] < 0.5 and e_raw["p"] > 0.1
    assert r29e["years"]["Vice"][1] < r29e["years"]["clown"][0]
    n_pairs_e = r29e["n_clown"] * r29e["n_vice"]
    rows_29e = [(lab_, pct(d["median_clown"]), pct(d["median_vice"]), pct(d["auc"]), pv(d["p"]))
                for lab_, d in (("Play-adjusted", e_adj), ("Unadjusted", e_raw))]

    # ---- 33
    def row33(c, label=None):
        d = V[c]
        return (label or link(c), f"{d['words']:,}", clink(names, d["cluster"]),
                f"{num(d['typ'])} &middot; {pct(d['typ_pct'])}", f"{num(d['margin'], 3)} &middot; {pct(d['margin_pct'])}",
                f"{num(d['centres'], 1)} &middot; {pct(d['centres_pct'])}")
    rows_33 = []
    for a_, b_ in PAIRS33:
        rows_33 += [row33(a_), row33(b_)]
    rows_33f = [row33(c) for c in FALSTAFF]
    k_typ = sum(V[b_]["typ_pct"] < V[a_]["typ_pct"] for a_, b_ in PAIRS33)
    k_mar = sum(V[b_]["margin_pct"] < V[a_]["margin_pct"] for a_, b_ in PAIRS33)
    k_cen = sum(V[b_]["centres_pct"] > V[a_]["centres_pct"] for a_, b_ in PAIRS33)
    assert (k_typ, k_mar, k_cen) == (1, 2, 3)
    words = {0: "none", 1: "one", 2: "two", 3: "all three"}
    c33 = RES["33c"]
    lab33 = {"typ_adj": "Typicality", "margin_adj": "Margin", "centres_adj": "Centres near"}
    rows_33c = []
    for col in ("typ_adj", "margin_adj", "centres_adj"):
        d = c33[col]
        dd = 3 if col != "centres_adj" else 2
        rows_33c.append((lab33[col], sgn(d["mean"]["sh_early"], dd), sgn(d["mean"]["sh_late"], dd),
                         f"{sgn(d['d_sh'], dd)} ({pv(d['p_sh'])})", sgn(d["mean"]["ot_early"], dd),
                         sgn(d["mean"]["ot_late"], dd), f"{sgn(d['d_ot'], dd)} ({pv(d['p_ot'])})",
                         vi(d["dd"], d["dd_lo"], d["dd_hi"], dd), num(d["sd_parts"], dd)))
    m33 = c33["margin_adj"]
    assert m33["p_sh"] < 0.05 and m33["d_sh"] < 0 and m33["d_ot"] < 0 and m33["dd_lo"] < 0 < m33["dd_hi"]
    assert c33["typ_adj"]["p_sh"] > 0.1 and c33["centres_adj"]["p_sh"] > 0.1
    n33 = c33["typ_adj"]["n"]

    # ---- 21
    A21, L21 = r21["all"], r21["large"]
    gname = {"early": "Early plays, up to 1594", "middle": "Middle period, 1595 to 1599",
             "tragedies": "Tragedies, <i>Hamlet</i> to <i>Coriolanus</i>", "romances": "Romances",
             "other, from 1600": "His other plays from 1600 (in no group)"}
    rows_21g = [(gname[g], str(A21["groups"][g][0]), vi(*A21["groups"][g][1:]), vi(*L21["groups"][g][1:]))
                for g in gname]
    rows_21s = [(f"Other authors' plays, {s.replace('-', ' to ')}", str(A21["spans"][s][0]), vi(*A21["spans"][s][1:]),
                 vi(*L21["spans"][s][1:])) for s in SPANS.values()]
    cname = {("early", "middle"): "Middle period minus early plays", ("middle", "tragedies"): "Tragedies minus middle period",
             ("early", "tragedies"): "Tragedies minus early plays", ("tragedies", "romances"): "Romances minus tragedies"}
    rows_21c = []
    for k, c_ in enumerate(A21["contrasts"]):
        kj, lg_, sp_ = A21["contrasts_kj"][k], L21["contrasts"][k], A21["span_contrasts"][k]
        rows_21c.append((cname[(c_["a"], c_["b"])], "higher" if c_["predicted"] == "+" else "lower",
                         f"{sgn(c_['diff'])} ({pv(c_['p'])})", f"{sgn(kj['diff'])} ({pv(kj['p'])})",
                         f"{sgn(lg_['diff'])} ({pv(lg_['p'])})", f"{sgn(sp_['diff'])} ({pv(sp_['p'])})"))
    C21 = {(c_["a"], c_["b"]): c_ for c_ in A21["contrasts"]}
    CL21 = {(c_["a"], c_["b"]): c_ for c_ in L21["contrasts"]}
    S21 = {(c_["a"], c_["b"]): c_ for c_ in A21["span_contrasts"]}
    em, mt, et, tr_ = (C21[("early", "middle")], C21[("middle", "tragedies")], C21[("early", "tragedies")],
                       C21[("tragedies", "romances")])
    assert em["diff"] > 0 and 0.05 < em["p"] < 0.1 and CL21[("early", "middle")]["p"] < 0.05
    assert mt["diff"] < 0 and mt["p"] > 0.5 and tr_["diff"] > 0 and et["p"] > 0.1
    s13 = S21[("1590-1594", "1600-1608")]
    assert s13["diff"] > 0 and s13["p"] < 0.05
    k21 = A21["kinds"]
    kt = k21["tragedy_1600_1608"]
    assert kt["diff"] < 0 and kt["p"] < 0.05
    shm = {d["group"]: d for d in A21["sh_minus_others"]}
    assert all(d["lo"] < 0 < d["hi"] for d in A21["sh_minus_others"])
    glab = ["Shakespeare, early plays", "Shakespeare, middle period", "Shakespeare, tragedies", "Shakespeare, romances"]
    order_g = ["early", "middle", "tragedies", "romances"]
    fig21 = C.interval_svg(
        [f"{glab[k]} ({A21['groups'][g][0]} plays)" for k, g in enumerate(order_g)]
        + [f"Other authors, {s.replace('-', ' to ')} ({A21['spans'][s][0]} plays)" for s in SPANS.values()],
        [A21["groups"][g][1] for g in order_g] + [A21["spans"][s][1] for s in SPANS.values()],
        [A21["groups"][g][2] for g in order_g] + [A21["spans"][s][2] for s in SPANS.values()],
        [A21["groups"][g][3] for g in order_g] + [A21["spans"][s][3] for s in SPANS.values()],
        fmt="{:+.2f}", ref=0.0, ref_label="average play", marks={0, 1, 2, 3}, left=250)
    PS = DIFF["all"][DIFF["all"].sh].sort_values("z", ascending=False)
    assert len(PS) == 38
    rank_of = {k: i + 1 for i, k in enumerate(PS.index)}
    ham_tcp, cor_tcp = "A11954.32", "A11954.26"
    top_sh = ", ".join(f"<i>{r.title.split(' (')[0].split(',')[0]}</i> ({sgn(r.z)})" for r in PS.head(4).itertuples())
    low_sh = ", ".join(f"<i>{r.title.split(' (')[0].split(',')[0]}</i> ({sgn(r.z)})" for r in PS.tail(3).itertuples())
    bg = A21["by_genre"]

    # ---- 30
    kind_lab = {"debatable": "debatable", "complicated": "complicated"}
    rows_30a = [(link(d["cid"]), d["kind"], clink(names, d["cluster"]), f"{num(d['kept'])} &middot; {pct(d['kept_pct'])}",
                 f"{num(d['margin'], 3)} &middot; {pct(d['margin_pct'])}", f"{num(d['centres'], 1)} &middot; {pct(d['centres_pct'])}",
                 f"{num(d['typ'])} &middot; {pct(d['typ_pct'])}") for d in r30["rows"]]
    k30, m30 = r30["kept_pct"], r30["margin_pct"]
    rows_30m = [("Stability", pct(k30["debatable"]), pct(k30["complicated"]), sgn(k30["diff"] * 100, 0) + " points",
                 pv(k30["p_lower"]), pv(k30["p_two"])),
                ("Margin", pct(m30["debatable"]), pct(m30["complicated"]), sgn(m30["diff"] * 100, 0) + " points",
                 pv(m30["p_lower"]), pv(m30["p_two"]))]
    assert k30["diff"] > 0 and m30["diff"] < 0 and m30["p_lower"] >= 0.05
    b30 = RES["30b"]
    tg = {d["b"]: d for d in b30["together"]}
    rk = {d["earlier"]: d for d in b30["ranks"]}
    rows_30b = []
    for c in marl + ["A11994::RICHARD", "A11954.32::HAMLET", "A11954.31::MACBETH"]:
        d = tg[c]
        r_ = rk.get(c)
        rows_30b.append((link(c), cl(c), "yes" if d["site"] else "no", f"{d['refits']} of 5",
                         f"{r_['rank_adj']:,} of {r_['n']:,}" if r_ else "later than Faustus",
                         f"{r_['rank_raw']:,} of {r_['n']:,}" if r_ else ""))
    assert not any(tg[c]["site"] or tg[c]["refits"] for c in marl)
    assert len({int(T.cluster[row[c]]) for c in marl + [fau]}) == 3
    rows_30c = [(link(d["earlier"]), link(d["later"]), f"{d['rank_adj']:,}", f"{d['rank_raw']:,}", f"{d['n']:,}",
                 pct(d["pct_adj"]), pct(d["pct_raw"])) for d in RES["30c"]]
    c30 = {(d["earlier"], d["later"]): d for d in RES["30c"]}
    hf, hr, rf, hh = (c30[(fau, ham)], c30[(r2_, ham)], c30[(fau, r2_)], c30[("A04942::HIERONIMO", ham)])
    assert hh["rank_adj"] == 115 and hh["rank_raw"] == 22          # as published in RQ6
    assert hh["rank_adj"] < hr["rank_adj"] < hf["rank_adj"] and rf["pct_adj"] < 0.2
    cm = c30[("A10041::CAMBISES", "A11954.31::MACBETH")]
    ph = c30[("A68918::PHILOLOGUS", fau)]
    rows_30d = [(link(d["part"]), pct(d["volpone"]["pct_adj"], 1), pct(d["hamlet"]["pct_adj"], 1),
                 pct(d["volpone"]["pct_raw"], 1), pct(d["hamlet"]["pct_raw"], 1)) for d in RES["30d"]]
    k_vol = sum(d["volpone"]["pct_adj"] > d["hamlet"]["pct_adj"] for d in RES["30d"])
    k_vol_raw = sum(d["volpone"]["pct_raw"] > d["hamlet"]["pct_raw"] for d in RES["30d"])
    assert k_vol == 2 and k_vol_raw == 1
    tam = [d for d in RES["30d"] if "TAMBURLAINE" in d["part"]]
    r3h = [d for d in RES["30d"] if d["part"] == "A11954.23::RICHARD"][0]
    assert r3h["hamlet"]["rank_raw"] == 1
    mac, r3 = V["A11954.31::MACBETH"], V["A11954.23::RICHARD"]

    # ---- the scorecard
    T["pc"] = T.groupby("cluster").centroid_sim.rank(pct=True)          # the measure of RQ3
    pc = lambda c: float(T.pc[row[c]])
    sew = {k: pc(c) for k, c in dict(Macbeth="A11954.31::MACBETH", Othello="A11954.34::OTHELLO", Lear="A11978::LEAR",
                                      Hamlet="A11954.32::HAMLET", Antony="A11954.35::ANTONY",
                                      Coriolanus="A11954.26::CORIOLANUS", Prospero="A11954.1::PROSPERO").items()}
    assert [round(sew[k] * 100) for k in ("Macbeth", "Othello", "Lear", "Hamlet", "Coriolanus", "Prospero")] == \
        [3, 25, 49, 68, 27, 94]                                          # as published in RQ3
    here = "this page"
    SCORE = [
        (1, "Bradley; Paris", "The great tragic protagonists are outliers. Minor and early figures sit close to a type.",
         f"{rq(3)}, {rq(18)}, {rq(23)}",
         "Leading parts are as typical as other parts of the same length. Macbeth and Falstaff are among the most "
         "isolated tenth of all characters; Hamlet, Iago and Cleopatra are in the less isolated half.", "not supported"),
        (2, "Schücking", "Parts written before 1600 and for the open playhouses sit closer to their type than later "
         "parts and parts for the indoor playhouses.", f"{rq(13)}",
         "Distance from the cluster centre rises a little from about 1595 (0.4% of the variation between characters). "
         "Typicality has not been compared between kinds of playhouse.", "supported in part"),
        (3, "Schücking", "A part such as Cleopatra is made of scenes that do not agree with one another.", "",
         "Needs a vector for each scene of a part. The map pools the full part. The pieces measured in RQ34 can cross scene boundaries.", "cannot be tested yet"),
        (4, "Belsey against Maus", "Belsey: an inward voice emerges between the 1590s and the 1630s. Maus: it is there "
         "from the first playhouses.", f"{rq(14)}",
         "The rate of first-person words does not change with date, and inward words fall slightly. This is Maus's "
         "side. Two counts of words are a weak measure of what either critic means.", "supported in part"),
        (5, "Belsey", "The inward voice is carried by soliloquy.", f"{rq(14)}",
         "Soliloquies are not marked in the corpus text.", "cannot be tested yet"),
        (6, "Maus", "Villains form no region because they change their manner from scene to scene.", f"{rq(2)}",
         "Needs a vector for each scene. A related result: the parts that the catalogue calls malcontents, braggarts "
         "or parasites do not speak alike.", "cannot be tested yet"),
        (7, "van Es", "The clown parts of Shakespeare's company change when Armin replaces Kemp, about 1599.",
         f"{rq(15)}, {rq(19)}",
         "Five Kemp parts and five Armin parts are no further apart than a random division of the ten (p = 0.15). "
         "Shakespeare's five Armin parts are a close group, but Armin's parts by other writers are not near them. "
         "With five parts on each side only a large change could be seen.", "not supported"),
        (8, "Weimann and Bruster", "The writing of individual characters changes between 1598 and 1604.", f"{rq(13)}",
         "The corpus places a change between about 1595 and 1603. It is beyond chance and small (about 1% of the "
         "variation between characters).", "supported"),
        (9, "Coleridge; Salingar", "Shakespeare's characters differ from one another more than those of Marlowe, Jonson "
         "or Webster.", f"{rq(18)}",
         "Shakespeare ranks 17 of 19 authors for range, and all 19 lie close together.", "not supported"),
        (10, "Whately", "Macbeth stands between two kinds of speech; Richard III is near one.", f"{here}, part 4",
         f"One pair, looked up here. Macbeth is nearer a border between clusters than Richard III (margin at "
         f"{pct(mac['margin_pct'])} for his length, against {pct(r3['margin_pct'])}), but he resembles fewer centres "
         f"({num(mac['centres'], 1)} against {num(r3['centres'], 1)}).", "not tested"),
        (11, "Dawson; Marelj", "The effect of a person is the reverse of typicality: Falstaff, Cleopatra and Henry V "
         "should stand apart from the clusters.", f"{rq(3)}, {rq(18)}, {here}",
         f"Canonical characters are not less typical than others. Cleopatra is in the less isolated half of "
         f"characters. Of the three Falstaff texts, two are untypical for their length ({pct(V[F1]['typ_pct'])} and "
         f"{pct(V[F3]['typ_pct'])}) and one is among the most typical ({pct(V[F2]['typ_pct'])}).", "not supported"),
        (12, "Weimann", "The clowns' manner of speech is stable across decades and kinds of play. The conqueror's "
         "manner is a fashion of the 1580s.", f"{rq(1)}, {rq(12)}, {rq(28)}",
         "The clowns' region is one of four that hold together when the clusters are fitted again, and every region "
         "has members in every decade. The region of martial kings is no more common before 1590 than later (1.02 "
         "times its share of all parts). Low speech differs from high speech in the same direction in every kind of "
         "play and period.", "supported in part"),
        (13, "Musgrave", "Women's parts are spread over the kinds of speech and form no region of their own.",
         f"{rq(4)}, {rq(27)}",
         "Gender is the strongest organising facet of the space, and a direction tells a woman's part from a man's 78% "
         "of the time. Women's parts are spread as widely as men's once the numbers are made equal.", "not supported"),
        (14, "Muir, Schücking, van Es and others", "A link to a nearest earlier character can be read as imitation of a "
         "text, as the expectation of an audience, or as transmission by an actor.",
         f"{rq(6)} to {rq(11)}, {rq(19)}, {rq(20)}, {here}",
         f"The links prefer the same author, company and kind of play only a little; the shape of the graph does not "
         f"tell the readings apart; no actor's line can be shown. Here: the number of followers follows typicality "
         f"({sgn(a29['rho'])}) and is matched by a count that runs backward in time.", "not decided"),
        (15, "Sewell", "Hamlet, Othello, Macbeth and Lear are singular. Antony, Coriolanus and the characters of the "
         "romances are near a type.", f"{rq(3)}",
         f"Place within the cluster, the measure of RQ3: Macbeth {pct(sew['Macbeth'])}, Othello {pct(sew['Othello'])}, "
         f"Lear {pct(sew['Lear'])}, Hamlet {pct(sew['Hamlet'])}; Antony {pct(sew['Antony'])} (added here), Coriolanus "
         f"{pct(sew['Coriolanus'])}, Prospero {pct(sew['Prospero'])}. The averages lean as predicted; Hamlet and "
         "Coriolanus go against it. Seven characters cannot settle it.", "not decided"),
        (16, "Desmet", "Writers trained at school to compose speeches for types produce regions of manner (the mourner, "
         "the railer, the counsellor). Hero and villain are verdicts given by other speakers and form no region.",
         f"{rq(1)}, {rq(2)}, {rq(5)}",
         "Six stage types defined by a task are recovered from speech alone (Vice, clown, fool, messenger, pedant, "
         "conjurer). The braggart, the malcontent and the parasite are not. The regions have typical members at the "
         "centre and no sharp borders.", "supported"),
        (17, "Crane", "Categories of character have typical centres, graded membership and no sharp borders.",
         f"{rq(1)}, {rq(5)}",
         "A continuum with a few firmer regions. The characters whom the period itself called clowns, Vices, fools, "
         "messengers, conjurers or pedants sit near the centres of their clusters (32 of 47 above the median).",
         "supported"),
        (18, "Empson", "Part of the signal belongs to the play and not to the character: a key word can run through a "
         "whole cast.", f"{rq(21)}, {rq(28)}",
         "Kind and date belong mostly to the whole play: genre is read from the language of a play 77% of the time and "
         "from its cast 55%. Rank and gender are differences between the parts of one play. His key words have not "
         "been tested.", "supported in part"),
        (19, "Stoll against Empson", "Iago descends from the Vice and the Machiavel (Stoll), or is put together from "
         "respectable types (Empson).", "", f"Not tested. The method of {rq(6)} would serve.", "not tested"),
        (20, "Charney", "In the prayer scene Hamlet and Claudius exchange styles.", "",
         "Needs a vector for each scene.", "cannot be tested yet"),
        (21, "Clemen", "The characters of one play differ little in speech in Shakespeare's early plays, more in some "
         "types of the middle period, most in the tragedies from <i>Hamlet</i> to <i>Antony and Cleopatra</i>, and less "
         "again in the romances.", f"{here}",
         f"From the early plays to the middle period the casts become more differentiated, at the edge of chance "
         f"({sgn(em['diff'])}, {pv(em['p'])}), and other authors' plays rise over the same years. The tragedies are "
         f"not above the middle period ({sgn(mt['diff'])}), and the three romances are the highest group, not a "
         "decline.", "supported in part"),
        (22, "Van Laan", "A repertory of roles (revenger, Machiavel, braggart, clever servant, shrew, malcontent) "
         "should match the regions.", f"{rq(2)}, {rq(28)}",
         "Tested with the catalogue's words, not with his list. Braggarts and malcontents are not recovered. Servants "
         "differ from their masters in one direction in every kind of play.", "supported in part"),
        (23, "Rabkin", "A play sets opposed characters against each other (Richard II and Bolingbroke, Hamlet and "
         "Fortinbras).", "", "Not tested.", "not tested"),
        (24, "Goldman", "What a character says differs from what the others say about the character.", "",
         "Needs vectors of what is said about each character.", "cannot be tested yet"),
        (25, "Goldman, Weil, Maguire, Tribble and others", "What one vector for a part cannot hold: the order of the "
         "speeches, the person addressed, what is left unsaid, the actor's body.", f"{rq(26)}",
         "A statement of limits.", "a limit"),
        (26, "Nordlund", "His counts of what Shakespeare's soliloquies do (a rise of apostrophe between 1605 and 1609): "
         "a habit of Shakespeare's, or of the period?", "",
         "Not tested. Soliloquies are not marked in the corpus text. The share of the mourners' region in each five "
         "years could be counted.", "not tested"),
        (27, "Felski", "Villainy is a judgment made by the audience and not a way of speaking.", f"{rq(2)}",
         "As for 16: kinds defined by a moral character are not recovered from speech.", "supported"),
        (28, "O'Dair", "Persons are social roles, and each role has its manner of speech. Speech with the names masked "
         "should give a map of roles.", f"{rq(4)}, {rq(27)}, {rq(28)}",
         "Gender and rank organise the space. The ranks fall in order on one direction: servants, commoners, gentry, "
         "nobles, royal persons. Her second point, a manner that runs through all the roles of one person, needs a "
         "vector for each scene.", "supported"),
        (29, "Deutermann", "The parts most often followed should be the least typical. Falstaff is a singular figure "
         "who became a type.", f"{here}",
         f"The general prediction fails: the parts most often followed are the most typical ({sgn(a29['rho'])}). For "
         f"Falstaff: each of the three texts has closer likenesses in the twenty years after 1597 than in the twenty "
         f"before, by very little for <i>1 Henry IV</i>. The Falstaff of <i>The Merry Wives</i> stands further toward "
         "comedy, but the rest of that play's cast moves further than he does. The clown Derick is not in the "
         "corpus.", "supported in part"),
        (30, "Lunney", "&ldquo;Debatable&rdquo; characters (Faustus, Richard II, Hamlet, Macbeth) are less settled in a "
         "cluster than merely &ldquo;complicated&rdquo; ones (Richard III, Hieronimo, Tamburlaine, Barabas, Volpone). "
         "The change falls between 1585 and 1595.", f"{here}, {rq(13)}",
         f"The debatable characters are not less stable ({pct(k30['debatable'])} against {pct(k30['complicated'])}). "
         f"Faustus and Richard II are not among Hamlet's nearer earlier characters. The break in the corpus falls "
         "between 1595 and 1603.", "not supported"),
        (31, "Selleck", "The self of the period is made in address. Vectors should be built from what is said to and "
         "about each character.", "", "Needs new vectors.", "cannot be tested yet"),
        (32, "Taylor", "A play is heard once and in order. An average over a part loses the order.", "",
         "A limit (see 25). His measure of variation inside a part needs a vector for each scene.", "cannot be tested yet"),
        (33, "Pearlman", "A round character resembles several types and none strongly. A flat character sits deep in "
         "one. Julia, Talbot and Titus are remade as Juliet, Hotspur and Hamlet.", f"{here}",
         f"Of his three pairs the later character is less typical in {words[k_typ]} and nearer a border in "
         f"{words[k_mar]}; it resembles more centres in {words[k_cen]}, by small amounts. Shakespeare's large parts of "
         "1595 to 1601 stand a little nearer a border than his earlier ones, and so do other authors'.", "not supported"),
    ]
    assert [s_[0] for s_ in SCORE] == list(range(1, 34))
    ORDER = ["supported", "supported in part", "not supported", "not decided", "not tested", "cannot be tested yet",
             "a limit"]
    GLOSS = {"supported": "the result agrees with the prediction",
             "supported in part": "one part of the prediction holds, or it holds on a weak measure",
             "not supported": "the result does not agree with the prediction",
             "not decided": "tested, and the result does not settle it",
             "not tested": "could be tested with the present data",
             "cannot be tested yet": "needs data the project does not have",
             "a limit": "not a claim to test"}
    assert all(s_[5] in ORDER for s_ in SCORE)
    tally = {o: [s_[0] for s_ in SCORE if s_[5] == o] for o in ORDER}
    n_tested = sum(len(tally[o]) for o in ORDER[:4])
    PILL = {"supported": "v-strong", "supported in part": "v-prom", "not supported": "v-weak"}
    pill = lambda o: (f"<span class='verdict {PILL[o]}' style='white-space:nowrap'>{o}</span>" if o in PILL
                      else f"<span class='muted'>{o}</span>")
    score_rows = [(str(k), who_, claim, where, result, pill(o)) for k, who_, claim, where, result, o in SCORE]
    tally_rows = [(pill(o), str(len(tally[o])), GLOSS[o], ", ".join(map(str, tally[o]))) for o in ORDER]
    strip = lambda s_: " ".join(html.unescape(re.sub(r"<[^>]+>", "", s_)).split())
    pd.DataFrame([dict(number=k, source=who_, proposition=strip(claim), tested_in=strip(where), result=strip(result),
                       outcome=o) for k, who_, claim, where, result, o in SCORE]).to_csv(
        C.OUT_DIR / "rq25_scorecard.csv", index=False)
    count = {o: len(v) for o, v in tally.items()}
    assert sum(count.values()) == 33
    numword = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
               10: "ten", 21: "twenty-one", 20: "twenty", 22: "twenty-two"}
    yr = lambda tcp: int(t[t.TCP == tcp].year.iloc[0])
    # TCP A11954 is the First Folio; for seven of its texts the table's year is the year of performance
    assert all(c.startswith("A11954.") for c in (F3, "A11954.32::HAMLET", "A11954.28::JULIET", "A11954.23::RICHARD"))
    assert yr("A07009") == 1604

    # the dated note on the corrected catalogue records (Entry 022); the figures in brackets stood on the page
    # as published in version 1.7.0
    assert (r29["n_scored"], RES["29b"]["n_span"], kt["n"], kt["n_rest"]) == (3634, 1922, 21, 66)
    assert (sgn(s13["diff"]), pv(s13["p"])) == ("+0.39", "p = 0.044") and pct(FA[F1]["nov_pct"]) == "53%"
    assert (pct(min(FA[F1]["nov_other"])), pct(max(FA[F1]["nov_other"])), pct(FA[F1]["nov_all_pct"])) == ("37%", "82%", "68%")
    NOTE = ("The scorecard reports the other pages as they stand after the correction. One figure in it changed (the "
            "rise of the distance from the cluster centre is 0.4% of the variation between characters, where it was "
            "0.3%), and no outcome changed. In the four new tests the counts moved a little: "
            f"{r29['n_scored']:,} parts have a prototype score (3,623), {RES['29b']['n_span']:,} parts were first "
            f"performed 1590 to 1604 (1,910), and other authors' plays of 1600 to 1608 stand {sgn(s13['diff'])} above "
            f"those of 1590 to 1594, {pv(s13['p'])} (+0.41, p = 0.037). One statement changed. The page said that the "
            "Falstaff of <i>1 Henry IV</i> is novel for his date (83%). That place rests on one random sample of 100 "
            "earlier parts for each part. The sample was drawn anew because the set of dated parts changed, and his "
            f"place is now {pct(FA[F1]['nov_pct'])}. A check added today (part 4, test 29b) shows that the place of a "
            f"single part depends on the sample: for him between {pct(min(FA[F1]['nov_other']))} and "
            f"{pct(max(FA[F1]['nov_other']))} in twenty other samples, and {pct(FA[F1]['nov_all_pct'])} when the value "
            "is averaged over all samples. The page no longer calls him novel. The finding and the outcome for "
            "proposition 29 are the same.")

    body = f"""
<div class="finding"><b>Finding.</b> The project's survey drew thirty-three propositions from
the criticism of dramatic character. {numword[n_tested].capitalize()} have now been tested on
this site: {numword[count['supported']]} are supported, {numword[count['supported in part']]}
in part, {numword[count['not supported']]} are not supported, and {numword[count['not decided']]}
are not decided. What is supported is the account of the whole system: regions of manner with
typical centres and no sharp borders, ordered by rank, gender and stage task, with no region for
moral kinds, and a small change near 1600. What is not supported, by these measures, is most of
what the criticism says of single great characters and of Shakespeare as an exception. Four
propositions are tested here for the first time, by rules saved before the tests were run.
<b>Deutermann:</b> the parts with the most followers are the most typical, not the least
(correlation {sgn(a29['rho'])}), and a count that runs backward in time gives the same relation,
so the count of followers measures how central a part is and not how much it was imitated. The
three Falstaff texts have closer likenesses in the twenty years after 1597 than in the twenty
before, which {pct(RES['29b']['share_positive'])} of the parts of those years have; for the
Falstaff of <i>1 Henry IV</i> the difference is very small. <b>Pearlman:</b> his three pairs do not move as predicted. <b>Clemen:</b>
Shakespeare's casts are more differentiated from 1595 than before, at the edge of chance, and
other authors' casts rise over the same years; the tragedies are not the peak and the romances
are not a decline. <b>Lunney:</b> her debatable characters are not less settled in
their clusters than her complicated ones, and Faustus and Richard II are not among Hamlet's
nearer earlier characters.</div>
{C.records_note(NOTE, now=("That does not hold in this form",))}

<h2>1. Question and claim</h2>
<p><b>RQ25 (status OPEN, toolkit ready):</b> "Which claims of 250 years of character criticism
survive quantitative test?" The register adds: "pick 3&ndash;5 propositions testable on current
outputs; pre-register analysis choices before running."</p>
<p><b>What this page does.</b> (a) A scorecard. Each of the thirty-three propositions is set
beside the published case studies that tested it, with the result. Nothing is computed for the
scorecard. (b) Four new tests, of propositions 21 (Clemen), 29 (Deutermann), 30 (Lunney) and 33
(Pearlman), which no case study had tested. For each, the script states what would count for the
proposition and what against it, and the script with these rules was saved in the repository
before any of the four was run.</p>
<p class="muted">What had been seen before the rules were written. {rq(3)}: the typicality of
Macbeth (0.20), Hamlet (0.41) and Volpone (0.47). {rq(6)}: Hieronimo is 22nd (unadjusted) and
115th (play-adjusted) of Hamlet's 2,111 earlier characters. {rq(7)}: the fifteen highest
prototype scores; the score had not been set beside typicality. {rq(8)}: Falstaff's nearest
earlier characters by speech are clowns. {rq(10)}: the followers of the interlude Vices are
mostly tavern railers and clowns. {rq(13)}: a small break between 1595 and 1603. {rq(18)}:
Falstaff (<i>1 Henry IV</i>) and Macbeth are in the most isolated tenth of characters and at the
94th and 97th percentile of novelty; Hamlet is at the 40th and the 47th. {rq(20)}: where the
two Falstaffs stand among the earlier characters of the priest Sir John. {rq(22)} and {rq(23)}:
how widely a cast is spread differs by genre. While the study was prepared: the dates, lengths and genres
of the named characters and plays, and the number of parts the catalogue calls a Vice or a
clown before 1597. Two checks in part 4 were added after the first results, and a third on
8 December 2026, when the page was computed again with the corrected catalogue records. All three
are marked.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Case studies.</b> The <a href="index.html">index</a> lists every case study with its
rating. This page arranges the same studies by the proposition that each one tests (part
4).</li>
<li><b>Character pages.</b> The three Falstaff texts are three characters on the site, in three
clusters {tag('rec')}: {link(F1)} in {cl(F1)}, {link(F2)} in {cl(F2)}, and {link(F3)} in
{cl(F3)}. Each page gives the typicality of the part and its whole speech.</li>
<li><b>Cluster pages.</b> A roster can be sorted by typicality. The fifteen parts with the most
followers in the graph of {rq(7)} all stand among the first twenty of their cluster's roster
(part 4).</li>
<li>The site does not list a character's nearest neighbours or its followers. This study
computes them. Values for every character named here:
<a href="rq25_named_characters.csv">rq25_named_characters.csv</a>. The differentiation of every
play: <a href="rq25_play_differentiation.csv">rq25_play_differentiation.csv</a>. The scorecard:
<a href="rq25_scorecard.csv">rq25_scorecard.csv</a>.</li>
</ol>

<h2>3. Case selection rule</h2>
<p><b>The propositions</b> are the thirty-three of section 3 of the project's working survey of
the criticism (<i>Character Criticism of Early Modern Plays: A Working Survey</i>, 9 July 2026;
a file of the project, not a publication). Each puts a critic's claim in a form that the data
could contradict. The wording is the survey's and not the critic's. For the four propositions
tested here, the critic's own words are quoted in part 6 with the page.</p>
<p><b>The scorecard.</b> A proposition is set beside every published case study that tests it
or a part of it. The outcome is one of seven: {'; '.join(f'<b>{o}</b> ({GLOSS[o]})' for o in ORDER)}.</p>
<p><b>The four new tests.</b> Propositions 21, 29, 30 and 33 were chosen because no case study
had tested them and each can be tested on the present data. The characters are those the
critics name. Deutermann: Falstaff in <i>1 Henry IV</i>, <i>2 Henry IV</i> and <i>The Merry
Wives of Windsor</i>, and the two leading figures of <i>1 Sir John Oldcastle</i>. Pearlman:
Julia and Juliet, Talbot and Hotspur, Titus and Hamlet. Lunney: Faustus, Richard II, Hamlet and
Macbeth as debatable; Richard III, Hieronimo, Tamburlaine (both parts), Barabas and Volpone as
complicated. Clemen: Shakespeare's plays in four groups that follow the parts of his book.
Shakespeare's plays are the 38 that the site's author field credits to him without a question
mark; <i>Edward III</i> and <i>Arden of Faversham</i> are counted with the other authors'
plays, as in {rq(17)} and {rq(18)}.</p>
<p><b>Texts and dates.</b> The Falstaff of <i>The Merry Wives</i>, Hamlet, Juliet and Richard
III are read in the text of the First Folio (1623); Faustus in the text of {yr('A07009')}.
Dates are of first performance, as the project table gives them from the catalogue. All parts
named here have {RES['top_tenth_from']:,}
words or more, except Julia ({V['A11954.2::JULIA']['words']:,}), and so belong to the longest
tenth of the {n:,} clustered parts; "for its length" places a value among the
{RES['n_top_tenth']} parts of that tenth (Julia among the parts of the tenth below).</p>

<h2>4. Results {tag('new')}</h2>
<h3>The scorecard</h3>
{table(["", "From", "Proposition, in the survey's reading", "Tested in", "Result", "Outcome"], score_rows)}
{table(["Outcome", "Propositions", "Meaning", "Numbers"], tally_rows, num=(1,))}
<p>{numword[n_tested].capitalize()} of the thirty-three propositions have been tested.
{numword[count['not tested']].capitalize()} more could be tested with the present data.
{numword[count['cannot be tested yet']].capitalize()} wait for data the project does not have:
a vector for each scene of a part, marks for soliloquy, or vectors of what is said to and about
a character. One is a statement of limits.</p>
<p>The supported propositions describe the system as a whole. Categories of character have
typical centres and soft borders (17). The regions follow a manner of speaking or a stage task
and not a moral verdict (16, 27). Social role orders the space (28). There is a small change
near 1600 (8). The propositions that are not supported concern single characters and single
authors. The great protagonists are not outliers as a class (1, 11). Shakespeare's range is not
the widest (9). The clown parts do not change with the actor (7). Women's parts do form a region
of their own (13). The new tests add two of the same kind (30, 33), and the general prediction
of a third fails (29).</p>
<p>Two cautions. First, several of the supported propositions predict that something will not
be found (a region of villains), and an absence is easier to meet than a presence. Second, a
proposition about one named character is tested on one point. The two Falstaffs of the
<i>Henry IV</i> plays are one character by any account, and they stand at
{pct(V[F1]['typ_pct'])} and {pct(V[F2]['typ_pct'])} for typicality (below). A value for one
named part is a weak basis for a claim about a character, in this study and in the earlier
ones.</p>

<h3>Proposition 29: the most followed and the least typical (Deutermann)</h3>
<p>The prototype score of {rq(7)} is the number of later characters that have a part among
their ten nearest earlier characters, divided by the number expected from the date.
{r29['n_scored']:,} parts have a score (at least 5 followers expected). The survey predicts
that the parts with the highest scores are the least typical.</p>
{table(["Measure", "Parts", "Correlation with the prototype score", "Inside tenths of part length", "Top 5% of the scores minus the rest"], rows_29a, num=(1, 2, 3, 4))}
<p class="muted">Test 29a. Spearman correlations; 95% intervals from resampling plays.
Typicality for its length is typicality minus the mean of the parts of the same tenth of
length (standard deviation of typicality {num(sd_typ)}). Novelty is the measure of {rq(13)};
"for its date" takes out the mean of the parts first performed in the same five years.</p>
<div class="fig">{fig29}</div>
<p class="muted">Mean typicality for its length in four bands of the prototype score, with 95%
intervals.</p>
<p>The prediction fails, and the result is the reverse. The parts with the most followers are
the most typical for their length ({sgn(a29['rho'])}) and the least novel for their date
({sgn(n29['rho'])}). The fifteen parts with the highest scores, which {rq(7)} lists as
prototypes, all stand above 95% for typicality. The script said before the test that the
geometry of such a graph leads one to expect this: a part near the centre of a region is near
many later parts.</p>
<p><b>A count that runs backward in time</b> {tag('new')}. <span class="muted">Added after the
first results; not fixed in advance.</span> An earlier part cannot imitate a later one. The
count was turned round all the same: how many earlier parts have a given part among their ten
nearest <i>later</i> parts of other plays, against the number expected. Among the
{add['n']:,} parts with at least 5 expected in both directions, this backward count follows
typicality as closely as the forward count does ({sgn(add['back_typ'])}, interval
{siv(*add['back_typ_ci'])}; forward {sgn(add['fwd_typ'])}), and the two counts agree with each
other ({sgn(add['fwd_back'])}, interval {siv(*add['fwd_back_ci'])}). The count of followers
therefore records first how near a part stands to the centre of a region. It cannot be read as
a count of imitations. This qualifies the prototype score of {rq(7)}, and a note has been added
there.</p>
<p><b>Falstaff.</b></p>
{table(["Part", "Words", "Cluster", "Followers found / expected", "Place of the score", "Typicality for its length", "Novelty for its date", "The same in 20 other samples", "Novelty for its date, averaged over all samples", "Nearness, 20 years before", "Nearness, 20 years after", "Gain", "Place of the gain"], rows_29b, num=(1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12))}
<p class="muted">Test 29b. Places are the share of parts with a lower value: of the
{r29['n_scored']:,} scored parts for the score, of the parts of the same length for typicality,
of all dated parts for novelty, and of the {RES['29b']['n_span']:,} parts first performed 1590
to 1604 for the gain. Nearness: the mean similarity of the part to its five nearest parts in a
sample of 100 parts of other plays from the span, averaged exactly over all such samples. Gain
is after minus before.</p>
<p class="muted"><b>The novelty of a single part</b> {tag('new')}. Added on 8 December 2026; not
fixed in advance. Novelty, as the rule of this page fixed it, rests on one random sample of 100
earlier parts for each part (the measure of {rq(13)}). Over thousands of parts this is enough:
the places in one sample agree with the places from the value averaged over all samples (rank
correlation {num(min(r29['nov_draw_agree']))} to {num(max(r29['nov_draw_agree']))} in twenty-one
samples), and with the averaged value the correlation of test 29a is
{sgn(r29['nov_all_rho'])}. For a single part the place depends on the sample. The table
therefore adds two columns: the lowest and the highest place of the part in twenty other
samples, and its place when the value is averaged exactly over all samples of 100.</p>
<p>The three texts do not behave as one character. The Falstaff of <i>2 Henry IV</i> is a
typical member of {cl(F2)} ({pct(FA[F2]['typ_pct'])} for its length), is not novel
({pct(FA[F2]['nov_all_pct'])} with the averaged value; in single samples his place runs from
{pct(min(FA[F2]['nov_other']))} to {pct(max(FA[F2]['nov_other']))}) and has {FA[F2]['children']}
followers where {num(FA[F2]['expected'], 1)} are expected. The Falstaff of <i>1 Henry IV</i> is
untypical ({pct(FA[F1]['typ_pct'])}) and has {FA[F1]['children']} follower. This page said that
he is novel for his date. That does not hold in this form: his place is
{pct(FA[F1]['nov_pct'])} in the sample of this page and runs from {pct(min(FA[F1]['nov_other']))}
to {pct(max(FA[F1]['nov_other']))} in twenty other samples. With the averaged value it is
{pct(FA[F1]['nov_all_pct'])}, which is above the middle and well below the most novel parts.
The Falstaff of <i>The Merry Wives</i> is
untypical ({pct(FA[F3]['typ_pct'])}) and has none. So the untypical Falstaff and the followed Falstaff are two texts of one
character, and the count of followers again goes with typicality.</p>
<p>The comparison of the twenty years before with the twenty years after does not depend on
where a part stands, because both sides are measured for the same part. Among the
{RES['29b']['n_span']:,} parts first performed 1590 to 1604, {pct(RES['29b']['share_positive'])}
have a gain above zero. All three Falstaff texts do: {sgn(FA[F1]['gain'], 3)},
{sgn(FA[F2]['gain'], 3)} and {sgn(FA[F3]['gain'], 3)}, which places them at
{pct(FA[F1]['gain_pct'])}, {pct(FA[F2]['gain_pct'])} and {pct(FA[F3]['gain_pct'])} among their
contemporaries. This is the direction that Deutermann's account of a figure who becomes a type
predicts. It is clear for the Falstaff of <i>2 Henry IV</i>. For the Falstaff of
<i>1 Henry IV</i> the two sides are nearly equal ({num(FA[F1]['near_before'], 3)} and
{num(FA[F1]['near_after'], 3)}).</p>
{table(["Nearest parts of other plays to", "Part looked for", "Rank, play-adjusted", "Rank, unadjusted", "Among"], rows_29c, num=(2, 3, 4))}
<p class="muted">Test 29c. Rank 1 is the nearest of all clustered parts of other plays, of any
date.</p>
<p>In the unadjusted space the Falstaff of <i>2 Henry IV</i> is the nearest of all
{R29c[(F1, F2)]['n']:,} parts of other plays to the Falstaff of <i>1 Henry IV</i>; in the
play-adjusted space it is the {ordinal(R29c[(F1, F2)]['rank_adj'])}. The Falstaff of <i>The
Merry Wives</i> is further from both: {ordinal(R29c[(F1, F3)]['rank_adj'])} and
{ordinal(R29c[(F2, F3)]['rank_adj'])} in the play-adjusted space,
{ordinal(R29c[(F1, F3)]['rank_raw'])} and {ordinal(R29c[(F2, F3)]['rank_raw'])} in the
unadjusted. The ranks are not the same from the two sides. A part in a crowded region has many
near parts, and a given neighbour stands lower in its list: the Falstaff of <i>1 Henry IV</i>
is the {ordinal(R29c[(F2, F1)]['rank_adj'])} nearest to the Falstaff of <i>2 Henry IV</i>,
and from the side of <i>The Merry Wives</i> the Falstaff of <i>2 Henry IV</i> is the
{ordinal(R29c[(F3, F2)]['rank_adj'])}. The priest Sir John of Wrotham in <i>1 Sir John Oldcastle</i>, the answer of a rival
company to these plays, is the {ordinal(R29c[(F1, SJ)]['rank_adj'])} nearest part to the
Falstaff of <i>1 Henry IV</i> in the play-adjusted space and the
{ordinal(R29c[(F1, SJ)]['rank_raw'])} in the unadjusted: nearer than the Falstaff of <i>The
Merry Wives</i>. Oldcastle himself is not near
({ordinal(R29c[(F1, 'A08469::OLDCASTLE')]['rank_adj'])} and
{ordinal(R29c[(F1, 'A08469::OLDCASTLE')]['rank_raw'])}). {rq(20)} looked from the priest's side
and found the two Falstaffs 24th and 48th among his 1,785 earlier characters. Its sentence that
the play's Falstaff figure "is not close to Falstaff" was too strong, and it has been
reworded.</p>
{table(["Play", "Falstaff", "Mean of the other parts", "Falstaff minus the others", "Other parts", "Other parts below Falstaff"], rows_29d, num=(1, 2, 3, 4, 5))}
<p class="muted">Test 29d. Unadjusted space. The axis runs from the average history part (0) to
the average comedy part (1) of plays first performed 1587 to 1607 ({r29d['n_history']} parts of
{r29d['plays_history']} histories, {r29d['n_comedy']:,} parts of {r29d['plays_comedy']}
comedies). Each part is scored on an axis built without its own play. The axis puts a comedy
part above a history part {pct(r29d['auc'])} of the time.</p>
<p>Falstaff stands near the comedy end already in the two histories
({sgn(D29[F1]['falstaff'])} and {sgn(D29[F2]['falstaff'])}), far from the other parts of those
plays ({sgn(D29[F1]['rest'])} and {sgn(D29[F2]['rest'])}). In <i>The Merry Wives</i> he stands
at {sgn(D29[F3]['falstaff'])}, further toward comedy than every other part of that play (mean
{sgn(D29[F3]['rest'])}). From the histories to <i>The Merry Wives</i> he moves by
{sgn(drift)}, which is the direction Deutermann describes. The casts move by more
({sgn(cast_shift)}): set against the other parts of his play, he stands less far toward comedy
in <i>The Merry Wives</i> ({sgn(D29[F3]['falstaff'] - D29[F3]['rest'])}) than in the histories
({sgn(D29[F1]['falstaff'] - D29[F1]['rest'])} and {sgn(D29[F2]['falstaff'] - D29[F2]['rest'])}).
The unadjusted space keeps what the parts of a play share, and kind belongs mostly to the whole
play ({rq(28)}). The test therefore cannot separate a change in Falstaff from the difference
between the plays.</p>
{table(["Space", "Median place of the clowns", "Median place of the Vices", "Pairs in which the clown is the nearer", "Exact p"], rows_29e, num=(1, 2, 3, 4))}
<p class="muted">Test 29e. Place: the share of the {r29e['n_earlier']:,} earlier parts of other
plays that are further from the Falstaff of <i>1 Henry IV</i>. {r29e['n_clown']} parts that the
catalogue calls a clown and {r29e['n_vice']} that it calls a Vice, all first performed before
1597; {n_pairs_e} pairs; p over all {e_adj['n_splits']:,} ways to divide the sixteen parts.</p>
<p>Whether the clown Derick is nearer to Falstaff than the Vice cannot be tested: <i>The Famous
Victories of Henry V</i> is not in the corpus. The wider question can. In the play-adjusted
space the clowns are nearer to Falstaff than the Vices: the median clown is nearer to him than
{pct(e_adj['median_clown'])} of his earlier characters, the median Vice than
{pct(e_adj['median_vice'])}. In the unadjusted space the order is the other way and is within
chance. That space favours long parts ({rq(7)}), and the Vices' parts are long (median
{r29e['median_words']['Vice']:,.0f} words against {r29e['median_words']['clown']:,.0f}). Date and
type cannot be separated: the nine Vices are of {r29e['years']['Vice'][0]} to
{r29e['years']['Vice'][1]} and the seven clowns of {r29e['years']['clown'][0]} to
{r29e['years']['clown'][1]}.</p>

<h3>Proposition 33: flat characters remade as round ones (Pearlman)</h3>
{table(["Character", "Words", "Cluster", "Typicality &middot; place for its length", "Margin &middot; place", "Centres near &middot; place"], rows_33 + rows_33f, num=(1, 3, 4, 5))}
<p class="muted">Tests 33a and 33b. Margin: typicality minus the similarity to the nearest other
centre; a low margin means the part stands near a border between two clusters. Centres near:
the number of cluster centres the part resembles, from 1 (one centre only) to 25 (all alike);
the median part has {num(float(T.centres.median()), 1)}.</p>
<p>Pearlman's prediction is that the later character of each pair is less typical, nearer a
border, and like more centres. The later character is less typical in {words[k_typ]} pair of
three (Hotspur against Talbot; Juliet and Hamlet are more typical than Julia and Titus). It is
nearer a border in {words[k_mar]}. It resembles more centres in {words[k_cen]}, by small
amounts. Three pairs cannot settle the matter: three of three has a chance of one in eight.
Falstaff, whom Pearlman calls several types in one, resembles few centres in <i>1 Henry IV</i>
({num(V[F1]['centres'], 1)}, at {pct(V[F1]['centres_pct'])} for his length) and many in <i>The
Merry Wives</i> ({num(V[F3]['centres'], 1)}, at {pct(V[F3]['centres_pct'])}).</p>
{table(["Measure, large parts", f"Shakespeare, up to 1594 ({n33['sh_early']} plays)", f"Shakespeare, 1595 to 1601 ({n33['sh_late']} plays)", "Change", f"Others, 1590 to 1594 ({n33['ot_early']} plays)", f"Others, 1595 to 1601 ({n33['ot_late']} plays)", "Change", "Shakespeare's change minus the others'", "Standard deviation of parts"], rows_33c, num=(1, 2, 3, 4, 5, 6, 7, 8))}
<p class="muted">Test 33c. Parts of 1,000 words or more ({c33['n_parts']['sh_early']} and
{c33['n_parts']['sh_late']} of Shakespeare's, {c33['n_parts']['ot_early']} and
{c33['n_parts']['ot_late']} of the others'). Each value is the mean over plays of the measure
with the mean of parts of the same length taken out. p from 10,000 shuffles of the plays between
the two spans; interval from resampling plays.</p>
<p>For all of Shakespeare's large parts the change from the plays up to 1594 to those of 1595
to 1601 is small. Typicality and the number of centres near do not change beyond chance. The
margin falls by {num(abs(m33['d_sh']), 3)} ({pv(m33['p_sh'])}), about
{num(abs(m33['d_sh']) / m33['sd_parts'], 1)} of a standard deviation: his large parts of 1595
to 1601 stand a little nearer a border. Other authors' large parts move the same way
({sgn(m33['d_ot'], 3)}, {pv(m33['p_ot'])}), and the difference between Shakespeare and the
others is within chance. Three measures were tested, so one p of
{num(m33['p_sh'], 2)} is weak evidence.</p>

<h3>Proposition 21: the differentiation of the characters of one play (Clemen)</h3>
<p>For each part, the measure is the distance between its speech and the average speech of the
other parts of its play, set against what the lengths of the parts and the size of the cast
lead one to expect. A play's differentiation is the mean over its parts, in standard deviations
of the {A21['n_plays']} plays with at least 5 clustered parts (0 is the average play).</p>
<div class="fig">{fig21}</div>
<p class="muted">Differentiation of the casts of Shakespeare's plays in Clemen's four groups,
and of other authors' plays of the same years, with 95% intervals.</p>
{table(["Group", "Plays", "Differentiation, all clustered parts", "Parts of 500 words or more"], rows_21g + rows_21s, num=(1, 2, 3))}
{table(["Contrast", "Clemen predicts", "Shakespeare", "With <i>King John</i> in the middle period", "Parts of 500 words or more", "Other authors' plays of the same years"], rows_21c, num=(2, 3, 4, 5))}
<p class="muted">Test 21. p from 20,000 shuffles of the plays between the two groups. The site
dates <i>King John</i> 1591; most editions date it 1595&ndash;96. The regression on the lengths
explains {pct(A21['r2'])} of the differences between parts; what is left has no relation to the
mean length of a play's parts ({sgn(A21['check_len'])}) or to their number
({sgn(A21['check_parts'])}).</p>
<p>Only the first step of Clemen's account is found, and it is not secure. The casts of the
middle period are more differentiated than the casts of the early plays ({sgn(em['diff'])},
{pv(em['p'])}, which is at the edge of chance; with large parts only
{sgn(CL21[('early', 'middle')]['diff'])}, {pv(CL21[('early', 'middle')]['p'])}). The tragedies
are not above the middle period ({sgn(mt['diff'])}), and the three
romances are the highest group, not a decline ({sgn(tr_['diff'])} above the tragedies,
{pv(tr_['p'])}). The rise is not Shakespeare's alone: other authors' plays of 1600 to 1608 are
more differentiated than those of 1590 to 1594 ({sgn(s13['diff'])}, {pv(s13['p'])}), and no
group of Shakespeare's plays differs from the other plays of its years beyond chance.</p>
<p>The kind of play matters to this measure. Among other authors' plays of 1600 to 1608, the
{kt['n']} tragedies stand at {sgn(kt['mean'][0])} and the {kt['n_rest']} other plays at
{sgn(kt['rest'])} ({pv(kt['p'])}): a tragedy has the less differentiated cast. Set against
other authors' tragedies of the same years, Shakespeare's seven stand
{vi(k21['sh_trag_minus_other_trag']['diff'], k21['sh_trag_minus_other_trag']['lo'], k21['sh_trag_minus_other_trag']['hi'])}
higher, which is within chance. Among his 38 plays the most differentiated casts are those of
{top_sh}; the least are those of {low_sh}. <i>Hamlet</i> is the
{ordinal(rank_of[ham_tcp])} of the 38, which agrees with what Clemen says of that play, and
<i>Coriolanus</i> the
{ordinal(rank_of[cor_tcp])}. The measure takes in every difference of speech between the parts
of a play: subject, rank, verse and prose. Plays that bring gods, kings, clowns and bawds
together stand highest. Clemen writes of imagery, which is a narrower thing.</p>

<h3>Proposition 30: debatable and complicated characters (Lunney)</h3>
{table(["Character", "Lunney's kind", "Cluster", "Stability &middot; place for its length", "Margin &middot; place", "Centres near &middot; place", "Typicality &middot; place"], rows_30a, num=(3, 4, 5, 6))}
{table(["Measure", "Mean place, debatable (4)", "Mean place, complicated (6)", "Difference", "Exact p, debatable lower", "Exact p, two-sided"], rows_30m, num=(1, 2, 3, 4, 5))}
<p class="muted">Test 30a. Stability: over five refits of the clusters, the mean share of a
part's cluster-mates that stay in one cluster with it ({rq(1)}). The test uses stability and
margin; centres near and typicality are shown beside them. Exact p over the 210 ways to choose
four of the ten parts.</p>
<p>The survey proposed that a debatable character would show as contested membership: a part
that the clusters place differently from one fit to the next. This is not found. The four
debatable characters are, if anything, the more stable ({pct(k30['debatable'])} against
{pct(k30['complicated'])}). Their margin is lower ({pct(m30['debatable'])} against
{pct(m30['complicated'])}), which is the predicted direction, and within chance for ten parts
({pv(m30['p_lower'])}). Hamlet is the one character of the four who stands low on both.</p>
{table(["Faustus with", "Cluster", "Same cluster on the site", "Same cluster in the refits", "Rank among Faustus's earlier characters, play-adjusted", "Unadjusted"], rows_30b, num=(3, 4, 5))}
<p class="muted">Test 30b. Faustus is in {cl(fau)}. Two parts taken at random share a cluster
{pct(b30['chance_site'])} of the time.</p>
<p>Marlowe's heroes are not one region. Faustus, Tamburlaine and Barabas are in three clusters
on the site, and Faustus shares a cluster with neither of the others in any refit. In the
play-adjusted space the two Tamburlaines and Barabas are not among his nearer earlier
characters. In the unadjusted space, which keeps what an author's plays share, Barabas is the
{ordinal(rk['A06991::BARABAS']['rank_raw'])} nearest of {rk['A06991::BARABAS']['n']:,}.</p>
{table(["Earlier character", "Later character", "Rank, play-adjusted", "Rank, unadjusted", "Among", "Nearer than, play-adjusted", "Unadjusted"], rows_30c, num=(2, 3, 4, 5, 6))}
<p class="muted">Test 30c. Rank among all clustered parts of other plays dated before the later
character. "Nearer than": the share of those parts that are further away.</p>
<p>Lunney's line runs from Faustus through Richard II to Hamlet. In the play-adjusted space
Faustus is the {ordinal(hf['rank_adj'])} of Hamlet's {hf['n']:,} earlier characters, which is
the middle, and Richard II the {ordinal(hr['rank_adj'])}. Faustus is among the furthest of
Richard II's earlier characters ({ordinal(rf['rank_adj'])} of {rf['n']:,}). Hieronimo, the
avenger whom she says Hamlet supplants, is nearer ({ordinal(hh['rank_adj'])}), though not near
the top. Of the other two figures she says were supplanted, Cambises is near Macbeth
({ordinal(cm['rank_adj'])} of {cm['n']:,}) and Philologus is not near Faustus
({ordinal(ph['rank_adj'])} of {ph['n']:,}). In the unadjusted space long parts by one author
stand close together: Richard II is the {ordinal(hr['rank_raw'])} nearest to Hamlet and
Richard III the nearest of all.</p>
{table(["Earlier complicated part", "Nearer to Volpone than, play-adjusted", "Nearer to Hamlet than, play-adjusted", "To Volpone, unadjusted", "To Hamlet, unadjusted"], rows_30d, num=(1, 2, 3, 4))}
<p class="muted">Test 30d. The share of each later character's earlier characters that are
further from him than the part named.</p>
<p>"Complication ... led to Volpone rather than Hamlet." In the play-adjusted space this holds
for {words[k_vol]} of the five parts, the two Tamburlaines, who are the
{ordinal(tam[0]['volpone']['rank_adj'])} and {ordinal(tam[1]['volpone']['rank_adj'])} nearest
of Volpone's {tam[0]['volpone']['n']:,} earlier characters. Richard III, Hieronimo and Barabas
are nearer to Hamlet than to Volpone. Her dating of the change to 1585&ndash;95 was tested in
{rq(13)}: the break in the corpus falls between 1595 and 1603. Her second sign of a debatable
character, that he does not take up the words of the speech before, needs the order of the
speeches and cannot be computed.</p>

<h2>5. Characters</h2>
<p>The twelve parts of other plays nearest to the Falstaff of <i>1 Henry IV</i> in the
play-adjusted space {tag('new')}. <span class="muted">Added for the reader; no test uses this
list.</span></p>
{table(["", "Part", "Cluster", "Similarity"], near_rows, num=(3,))}
<p>{n_cl0} of the twelve are in {clink(names, 0)}, among them clowns, a gaoler and a cook. Two
are from <i>1 Sir John Oldcastle</i>: the priest Sir John and the servant Harpoole. The Falstaff
of <i>2 Henry IV</i> is the {ordinal(R29c[(F1, F2)]['rank_adj'])}.</p>
<blockquote>"{q_f1b}"<cite>Falstaff, <i>1 Henry IV</i> (corpus text, TCP A11966)</cite></blockquote>
<blockquote>"{q_f1}"<cite>Falstaff, <i>1 Henry IV</i></cite></blockquote>
<blockquote>"{q_f2}"<cite>Falstaff, <i>2 Henry IV</i> (corpus text, TCP A11974)</cite></blockquote>
<blockquote>"{q_f3}"<cite>Falstaff, <i>The Merry Wives of Windsor</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_sj}"<cite>Sir John of Wrotham, <i>1 Sir John Oldcastle</i> (corpus text, TCP A08469)</cite></blockquote>
<blockquote>"{q_sj2}"<cite>Sir John of Wrotham to King Henry V, who is in disguise and asks
between the two sentences how he can tell. For the name the corpus text reads "Fall
staff".</cite></blockquote>
{C.QUOTE_NOTE}
<p class="muted">The corpus text of the priest's part ({sj_words:,} words) also holds two stage
directions ("{SJ_EXTRA[0]}" and "{SJ_EXTRA[1]}") and one speech of the Irishman
({len(SJ_EXTRA[2].split())} words, beginning "Alas poe mester"), which it does not separate
from the priest's speeches: {sj_extra_words} words in all, {sj_extra_words / sj_words:.0%} of
the part. They are in the vector for Sir John. Stage directions that stand inside a speech are
in the corpus text of other parts as well: the word "exeunt" occurs in the text of
{n_exeunt:,} of the {len(T):,} clustered parts. The corpus is left as it stands.</p>
<p>A reading, not a test. The priest of Wrotham takes purses on the highway, keeps a companion
called Doll, and names Falstaff as the man who led the King into robbery. The play sets him
beside Falstaff, and the numbers find the likeness in his speech. The Falstaff of <i>The Merry
Wives</i> tells over what was done to him; the parts nearest to him stand further off than the
nearest parts of the other two Falstaffs (test 29b).</p>

<h2>6. Criticism</h2>
<blockquote>The singular figure and the endlessly iterated type are not distinct categories of
character or characterization so much as doubled, or twinned, products of the same thickening
process.<cite>Allison K. Deutermann, &ldquo;The Persons of the Play: Falstaff and the Thickening
of Dramatic Character&rdquo;, <i>PMLA</i> 140.3 (2025), p. 399</cite></blockquote>
<blockquote>Derick, most likely played by the celebrated clown Richard Tarlton, is more like
Shakespeare's Falstaff than Oldcastle is in this play<cite>Deutermann, p. 394, on <i>The Famous
Victories of Henry V</i></cite></blockquote>
<blockquote>By what agency are such flat, apparently one-dimensional figures as Julia and Talbot
and Titus reinvented within a decade as Juliet and Hotspur and Hamlet?<cite>E. Pearlman,
&ldquo;Shakespeare's Projected Persons&rdquo;, <i>Style</i> 28.1 (1994), p. 31</cite></blockquote>
<blockquote>Falstaff appears to develop an inner being because he is a canting Puritan as well as
Riot, fool, and miles gloriosus.<cite>Pearlman, p. 31</cite></blockquote>
<blockquote>In Shakespeare's "middle period" we discover the beginning of a more subtle
differentiation. But this differentiation is as yet restricted to certain outstanding types such
as Falstaff and Parolles, the Nurse and Shylock, Mrs. Quickly and Doll Tearsheet.<cite>Wolfgang
Clemen, <i>The Development of Shakespeare's Imagery</i> (1951), p. 119</cite></blockquote>
<blockquote>In Hamlet, each character was given his own mode of speech, and from Hamlet to Antony
and Cleopatra this discrimination of language applies to all tragedies until, in the romances,
we find a notable modification of this technique&mdash;indeed, to a certain extent, a
decline.<cite>Clemen, p. 120</cite></blockquote>
<blockquote>Marlowe's place in the narrative of character should be seen not as marginal but
seminal, with Faustus in particular showing the way to Hamlet.<cite>Ruth Lunney,
&ldquo;Rewriting the Narrative of Dramatic Character, or, Not &lsquo;Shakespearean&rsquo; but
&lsquo;Debatable&rsquo;&rdquo;, <i>Medieval &amp; Renaissance Drama in England</i> 14 (2001),
p. 67</cite></blockquote>
<blockquote>We learn a great deal about Richard and Hieronymo, or for that matter Tamburlaine and
Barabas. [...] Complication was the dominant trend in the late sixteenth-century drama, but it
led to Volpone rather than Hamlet. The first of the new "debatable" characters was Marlowe's
Faustus.<cite>Lunney, p. 68</cite></blockquote>
<blockquote>The more fully "debatable" character emerges in Shakespeare's plays a few years after
Faustus, with figures such as Richard II.<cite>Lunney, p. 79</cite></blockquote>
<p><b>Predictions.</b> Deutermann describes one process that makes a figure both singular and
a type that others repeat; the survey turned this into a prediction that the parts with the
most followers are the least typical. Pearlman predicts that Juliet, Hotspur and Hamlet stand
further from a single type than Julia, Talbot and Titus. Clemen predicts a rise in the
differentiation of the characters of a play from the early plays to the tragedies, and a fall in
the romances. Lunney places debatability in what the audience is asked to do; the survey
proposed that it would show as a part that the clusters cannot place, and that Hamlet's
nearest earlier characters would include Faustus and Richard II.</p>
<p><b>Observed.</b> The first prediction fails as the survey put it, for a reason of method:
followers go with typicality. Deutermann's own account of Falstaff fares better, on thin
evidence. Each Falstaff text has likenesses after 1597 at least as close as those before, and
in the play-adjusted space the earlier clowns are nearer to him than the earlier Vices. The
Falstaff of <i>The Merry Wives</i> stands further toward comedy than the Falstaff of the
histories, but the difference is smaller than the difference between the casts. Pearlman's
pairs give no clear result. Of Clemen's account only the first
step is found, at the edge of chance, and other authors' plays rise over the same years.
<i>Hamlet</i> has one of the most differentiated casts in Shakespeare, as he says; the
tragedies as a group do not. The trace
that the survey proposed for Lunney's debatable characters is not found, and her line of
descent does not show in the manner of speech. This says nothing about her account of how
audiences were asked to respond, which these data do not reach.</p>

<h2>7. Evidence</h2>
<p>Part 4: the scorecard and its tally; for the four new tests, sixteen tables and two figures.
Part 5: one table. Beside the page: <a href="rq25_scorecard.csv">rq25_scorecard.csv</a>,
<a href="rq25_named_characters.csv">rq25_named_characters.csv</a> and
<a href="rq25_play_differentiation.csv">rq25_play_differentiation.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>The scorecard.</b> Claims about the system as a whole are mostly supported. Claims about
single great characters and about Shakespeare as an exception are mostly not. The second kind
is the harder to test here: each named character is one point, and the numbers of cases are
small.</li>
<li><b>Not supported (29, general form):</b> the parts with the most followers are the most
typical. A count that runs backward in time behaves the same way, so the count is a measure of
how central a part is. For users of the site: the prototype scores of {rq(7)} should be read
in this light, and so should the concentration of followers on a few characters that {rq(10)}
reports. A note has been added to both pages.</li>
<li><b>Supported in part (29, Falstaff):</b> closer likenesses after 1597 than before for all
three texts, by very little for <i>1 Henry IV</i>; clowns nearer than Vices in the
play-adjusted space only, where date and type cannot be separated. The move toward comedy in
<i>The Merry Wives</i> is smaller than the move of the whole cast. Three texts and sixteen
earlier parts are few.</li>
<li><b>Not supported (33):</b> the three pairs are mixed, and the small fall in margin between
1594 and 1601 is shared by other authors.</li>
<li><b>Supported in part (21):</b> the rise from the early plays to the middle period. It is at
the edge of chance ({pv(em['p'])}; {pv(CL21[('early', 'middle')]['p'])} with large parts only),
and it is the period's as much as Shakespeare's. The peak in the tragedies and the decline in
the romances are not found; with seven and three plays the test could not show a small
difference. The measure follows the mixture of kinds of speaker in a play and cannot isolate
imagery.</li>
<li><b>Not supported (30):</b> contested membership, the line of descent, and the lead to
Volpone. The measures may be the wrong trace of what Lunney describes.</li>
<li><b>One point for one character.</b> The two Falstaffs of the <i>Henry IV</i> plays are
each other's close neighbours, yet they differ in cluster, in typicality
({pct(V[F1]['typ_pct'])} and {pct(V[F2]['typ_pct'])}) and in followers ({FA[F1]['children']}
and {FA[F2]['children']}). Values for single named parts move this much. Tests on a few named
characters cannot carry a claim alone.</li>
<li><b>Many comparisons.</b> This page reports many tests. A single p near 0.05 among them is
weak evidence.</li>
<li><b>The survey's wording.</b> Twenty-nine propositions are given as the survey reads the
critics. They have not been checked against the critics' texts for this page.</li>
<li><b>Dates and texts.</b> The groups depend on the catalogue's dates of first performance.
Several of Shakespeare's plays are read in the Folio text.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", "Yes: the thirty-three propositions as the survey lists them; the characters the critics name; Shakespeare's plays grouped by the parts of Clemen's book"),
    ("Tests fixed before they were run", "The four new tests, yes: the script with the rules was saved in the repository before the first run. Two checks were added afterwards, and a third on 8 December 2026; all are marked. The scorecard reports other pages"),
    ("Result clear of chance", f"For the general test, yes: followers and typicality {sgn(a29['rho'])} ({siv(a29['lo'], a29['hi'])}). For named characters, no: three pairs, ten parts, three Falstaff texts"),
    ("Stable across clustering runs", "Typicality, margin and centres near depend on the recorded clusters. Stability uses five refits. The measure for Clemen and the ranks use no clusters"),
    ("Not explained by length, genre or period", "Values are placed among parts of the same length. The measure for Clemen allows for the lengths of the parts and the size of the cast, and it depends on the kind of play"),
    ("Engages named criticism", "Yes: Deutermann, Pearlman, Clemen and Lunney, quoted with pages. The other propositions are in the survey's wording"),
    ("Quotations checked", "Yes: play quotations against the corpus text, criticism against the page"),
], ("promising", "The scorecard gives a clear pattern, and each row leads to a published page. The four new tests were fixed in advance, but three of them rest on a few named characters and decide little. The result with the most consequence is one of method: the count of followers measures how central a part is. For print, the propositions need to be checked against the critics' own texts, and the tests of named characters need more cases."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq25_claims_of_the_criticism.py</code> (with
<code>common.py</code>). The rules of the four tests are in its header. The first saved version
of the script holds the rules and no result (repository history, 8 December 2026).</li>
<li>The propositions: <i>Character Criticism of Early Modern Plays: A Working Survey</i>
(project file, 9 July 2026), section 3.</li>
<li>Criticism: Allison K. Deutermann, &ldquo;The Persons of the Play: Falstaff and the Thickening
of Dramatic Character&rdquo;, <i>PMLA</i> 140.3 (2025), pp. 394, 399. E. Pearlman,
&ldquo;Shakespeare's Projected Persons&rdquo;, <i>Style</i> 28.1 (1994), 31&ndash;41, p. 31. Wolfgang
Clemen, <i>The Development of Shakespeare's Imagery</i> (1951; undated reprint, New York: Hill
and Wang), pp. 119, 120. Ruth Lunney, &ldquo;Rewriting the Narrative of Dramatic Character, or,
Not &lsquo;Shakespearean&rsquo; but &lsquo;Debatable&rsquo;&rdquo;, <i>Medieval &amp; Renaissance
Drama in England</i> 14 (2001), 66&ndash;85, pp. 67, 68, 79.</li>
<li>Catalogue lines and dates: Martin Wiggins with Catherine Richardson, <i>British Drama
1533&ndash;1642: A Catalogue</i> (Oxford: Oxford University Press, 2012&ndash;), as carried in
the project table.</li>
</ul>"""
    C.page(SLUG, "Which claims of 250 years of character criticism survive a quantitative test?", "RQ25", body, "RQ25")
    return RES, T, G, DIFF, names, t


if __name__ == "__main__":
    main()
