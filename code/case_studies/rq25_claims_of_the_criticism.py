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

Usage:  python code/case_studies/rq25_claims_of_the_criticism.py
"""
from __future__ import annotations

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
    T["sh"] = T.author.map(lambda s: "Shakespeare" in C.author_names(s))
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
    nov = np.full(len(G), np.nan)
    for i in range(len(G)):
        pool = np.where(valid[i] & (gy >= gy[i] - 20))[0]
        if len(pool) < 100:
            continue
        nov[i] = 1 - np.sort(S[i, rng13.choice(pool, 100, replace=False)])[-5:].mean()
    G["novelty"] = nov
    G["band5"] = G.yg // 5 * 5
    G["nov_adj"] = G.novelty - G.groupby("band5").novelty.transform("mean")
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
                        near_before=float(g.near_before), near_after=float(g.near_after),
                        gain=float(g.gain), gain_pct=float((Gs.gain < g.gain).mean())))
    RES["29b"] = dict(rows=fal, n_span=len(Gs), mean_gain=float(Gs.gain.mean()),
                      share_positive=float((Gs.gain > 0).mean()))

    # ------------------------------------------------------------ 29c
    def rank_among(X, i, j, cand):
        s = X[cand] @ X[i]
        return int((s > X[j] @ X[i]).sum() + 1), int(cand.sum())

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
        s_all = X[earlier] @ X[i0]
        pct = {k: [float((s_all < X[j] @ X[i0]).mean()) for j in v] for k, v in hold.items()}
        sv = X[both] @ X[i0]
        k_ = len(hold["clown"])
        obs = C.auc(sv[:k_], sv[k_:])
        null = np.array([C.auc(sv[list(c)], np.delete(sv, list(c)))
                         for c in itertools.combinations(range(len(both)), k_)])
        r29e["spaces"][key] = dict(auc=float(obs), p=float((np.abs(null - .5) >= abs(obs - .5) - 1e-12).mean()),
                                   n_splits=len(null), pct=pct,
                                   median_clown=float(np.median(pct["clown"])),
                                   median_vice=float(np.median(pct["Vice"])))
    r29e["holders"] = {k: [T.character_id[j] for j in v] for k, v in hold.items()}
    RES["29e"] = r29e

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
    return RES, T, G, DIFF, names, t


if __name__ == "__main__":
    main()
