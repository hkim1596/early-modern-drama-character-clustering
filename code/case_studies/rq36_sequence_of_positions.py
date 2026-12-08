"""Case study RQ36: are female roles built from a sequence of conventional positions?

The question in the register
  "Do female parts cross between clusters more often than male parts of the same size, and
  along recurring routes?"  Readings: Sinfield, Faultlines, p. 53 (Desdemona "a disjointed
  sequence of positions that women are conventionally supposed to occupy"), p. 54 (Adelman on
  Cressida), p. 56 (Lady Macbeth); Bradbrook, Themes and Conventions, p. 58 (women "divided
  into the chaste and the unchaste").

State of the study
  A cluster of the site is a region of the model's space, so a piece of a part can be given a
  cluster only when there are vectors for pieces (rq34_piece_embed.py, see RQ34). Until that
  file exists and passes its check, the rating is "not yet testable", and the script reports
  only what word frequencies can say: whether the pieces of women's parts differ more from one
  another than the pieces of men's parts. When the file exists the script makes the tests
  below in the site's space and sets the rating by the rule.

RULES. Fixed on 8 December 2026, before any test below had been run on the real texts in any
representation and before any piece vector existed. The code was tried only on made-up
vectors (RQ34_PIECES names a file of them; the word frequencies are then made up as well).

Pieces, the site representation, bands of length: as in RQ34 (pieces.py).
Cluster of a piece
  The cluster of the site whose centre is nearest (highest cosine) to the piece in the site
  representation.
Parts measured
  The site's clustered parts that are at least 6 pieces long. Women's and men's parts are
  those whose own line in the catalogue's list of roles has a gendered word (the rule of
  common.gender_of, as in RQ27). Parts without such a line count for neither.
Measures of a part (pieces.spread_all)
  A  switching: the share of neighbouring pieces that lie in different clusters.
  S  spread over clusters: the chance that two pieces of the part lie in different clusters.
     If the order of the pieces did not matter, A would equal S on average.
  O  order: A - S. Below 0, the part stays in one cluster for a run of pieces and then
     leaves it, which is what "a sequence of positions" describes.
  B  beginning and end: 1 if the cluster nearest to the mean of the first third of the pieces
     is another than the cluster nearest to the mean of the last third, else 0.
  V  spread without clusters: the mean squared distance of a piece from the mean of the part.
  J  the mean squared distance between neighbouring pieces divided by that between all pairs
     of pieces (1 on average if the order does not matter).
  "Of the same size": each measure is taken minus its mean over the measured parts in the
  same band of length (6 to 8 pieces, 9 to 12, 13 to 20, 21 or more).

Test 1. Do women's parts switch cluster more often? Women's against men's parts inside
  plays (pieces.within_play_test): in each play that has measured parts of both, the mean A of
  the women's parts minus that of the men's; plays averaged with weight n1 * n0 / (n1 + n0).
  Chance: the two labels dealt again among the parts of each play, 2,000 times; two-sided p.
  Reading: "women's parts switch more" (difference above 0, p < 0.05), "men's parts switch
  more" (below 0, p < 0.05), otherwise "no difference found". The same comparison is reported
  for S, O, B, V and J; these do not enter the rating.
Test 2. Recurring routes. The route of a part is (cluster of its beginning, cluster of its
  end) as defined for B, for parts where the two differ. One-way share: for every pair of
  clusters the difference between the numbers of parts going each way, summed over the pairs
  and divided by the number of routes. Chance: the direction of every part reversed with
  probability one half, 2,000 times; one-sided p. Made for women's and for men's parts.
  "Recurring routes" if p < 0.05. The five commonest routes of each are listed.
Test 3. The parts that Sinfield names: Desdemona (p. 53), Cressida (p. 54), Lady Macbeth
  (p. 56), and Othello, whom he sets against Desdemona (p. 53). For each the clusters of its
  pieces in order, and A and S with their place among the measured parts of the same band.
  Described, not tested: three parts cannot test a statement about women's parts.
By decade. Mean A of women's and of men's parts by decade of first performance. Described.
Check that a piece can be given a cluster at all
  The share of the pieces of the measured parts that fall in the cluster of their own part,
  against the share expected if the clusters of the pieces had nothing to do with the parts
  (the sum over clusters of: share of pieces that fall in it, times share of pieces whose
  part is in it). The clusters of pieces are "usable" if the share is at least twice that.
Checks of test 1
  (a) size of the pieces: with pieces of twice the size (pieces.pair_up), on the same parts
      and bands.
  (b) distance from the play: in the site's space a piece is the direction in which it
      differs from the other parts of its play, so the pieces of a part that differs little
      from the rest of its play point more widely, whatever the part says. (In the trial on
      made-up vectors, where the pieces of every part are equally far apart by construction,
      the spread V in the site's space followed the length of the play mean that the
      adjustment subtracts, rank correlation -0.44.) So the test is made again with each
      measure taken minus its mean over the parts of the same band and the same fifth of
      distance (pieces.distance_from_play; fifths cut inside each band). A second trial, with
      made-up pieces placed equally far from the real vector of their part, showed that this
      works for the measures on clusters: the parts nearer to their play than its median part
      had the larger A and S (p = 0.002), and no longer after the centring (p = 0.72 to
      0.79). For V a small difference remained (p = 0.002).
  V and J are therefore also reported with the unadjusted vectors, which do not have this
  property, and V is to be read from those.
  (Clusters exist only in the site's space, so A, S, O and B cannot be checked in that way.)
Rating
  not yet testable   while the file of piece vectors does not exist or fails its check.
  Then: weak if the clusters of pieces are not usable. strong if they are usable and test 1
  finds a difference that both checks repeat (same side, p < 0.05). promising if they are
  usable and test 1 or check (a) finds a difference, but not all three. weak if neither
  test 1 nor check (a) finds one.
With word frequencies (now)
  V and J only, women's against men's parts as in test 1. This is not the register's test.

What had been seen before the rules were fixed
  The numbers of parts: 2,407 clustered parts of 6 word pieces or more, 368 of them women's
  and 975 men's by the rule, 216 plays with both. That Desdemona, Cressida and Othello have
  no line in the catalogue's roles (their texts have no catalogue record), so that they are
  described in test 3 but do not count in test 1. Sinfield's pages. The published results of
  RQ27 (women's parts form a region of their own; they are not narrower than men's). The
  two trials on made-up vectors described under the checks. No piece of any part in any
  representation.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

import common as C
import pieces as Q

SLUG = "rq36-sequence-of-positions"
MIN_PIECES, N_SHUFFLE = 6, 2000
NAMED = [
    ("A11954.34::DESDEMONA", "female", "Sinfield, p. 53"),
    ("A11954.25::CRESSIDA", "female", "Sinfield, p. 54"),
    ("A11954.31::LADY MACBETH", "female", "Sinfield, p. 56"),
    ("A11954.34::OTHELLO", "male", "Sinfield, p. 53"),
]
MEASURES = ("A", "S", "O", "B", "V", "J")


def reading(d):
    if d is None or not np.isfinite(d["p"]):
        return "not measured"
    if d["p"] < 0.05:
        return "women's parts switch more" if d["diff"] > 0 else "men's parts switch more"
    return "no difference found"


def ends(pc, X, rows):
    """Cluster nearest to the mean of the first third and of the last third of each part."""
    a, b = [], []
    for r in rows:
        x = X[pc.rows(r)].astype(np.float64)
        k = len(x) // 3
        a.append(x[:k].mean(0))
        b.append(x[len(x) - k:].mean(0))
    return Q.clusters_of(np.vstack(a).astype(np.float32)), Q.clusters_of(np.vstack(b).astype(np.float32))


def routes(first, last, seed):
    """One-way share of the routes (first, last) and its chance value (see test 2)."""
    first, last = np.asarray(first), np.asarray(last)
    m = first != last
    first, last = first[m], last[m]
    n = len(first)
    if n < 10:
        return dict(n=n, share=float("nan"), chance=float("nan"), p=float("nan"), top=[])
    lo, hi = np.minimum(first, last), np.maximum(first, last)
    pair = lo * 1000 + hi
    keys, inv = np.unique(pair, return_inverse=True)
    sign = np.where(first < last, 1.0, -1.0)

    def one_way(sg):                                         # sg: signs in rows
        tot = np.zeros((sg.shape[0], len(keys)))
        np.add.at(tot.T, inv, sg.T)
        return np.abs(tot).sum(1) / n

    obs = float(one_way(sign[None, :])[0])
    rng = np.random.default_rng(seed)
    null = one_way(sign[None, :] * rng.choice([-1.0, 1.0], size=(N_SHUFFLE, n)))
    cnt = pd.Series(list(zip(first.tolist(), last.tolist()))).value_counts()
    top = [(int(a), int(b), int(c), int(cnt.get((b, a), 0))) for (a, b), c in
           sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:5]]
    return dict(n=n, share=obs, chance=float(null.mean()), p=C.perm_p(obs, null), top=top)


def family(pc, X, t, name, rows, band, clusters=None, seed=36):
    """The measures and tests for one kind of piece. rows: the parts measured; band: their
    band of length (from the pieces of the main size)."""
    T = Q.spread_all(pc, X, rows, clusters)
    T["band"] = band
    for col in ("character_id", "TCP", "gender", "yg", "n_words", "cluster"):
        T[col] = t[col].values[rows]
    if clusters is not None:
        T["first"], T["last"] = ends(pc, X, rows)
        T["B"] = (T["first"] != T["last"]).astype(float)
    have = [m for m in MEASURES if m in T.columns]
    T["D"] = Q.distance_from_play()[rows]
    Q.centre_in_cells(T, have)
    G = T[T.gender.isin(["female", "male"])]
    r = dict(name=name, T=T, measures=have, n=len(T), women=int((G.gender == "female").sum()), men=int((G.gender == "male").sum()))
    r["tests"] = {m: Q.within_play_test(G[m + "c"].values, (G.gender == "female").values, G.TCP.values, N_SHUFFLE, seed + i)
                  for i, m in enumerate(have)}
    r["tests_d"] = {m: Q.within_play_test(G[m + "d"].values, (G.gender == "female").values, G.TCP.values, N_SHUFFLE, seed + 20 + i)
                    for i, m in enumerate(have)}
    r["means"] = {m: {g: float(G[m][G.gender == g].mean()) for g in ("female", "male")} for m in have}
    r["read"] = reading(r["tests"].get("A"))
    r["read_d"] = reading(r["tests_d"].get("A"))
    key = "A" if "A" in have else "V"
    dec = (G.yg // 10 * 10)
    r["decades"] = [(int(d), int(((dec == d) & (G.gender == "female")).sum()), float(G[key][(dec == d) & (G.gender == "female")].mean()),
                     int(((dec == d) & (G.gender == "male")).sum()), float(G[key][(dec == d) & (G.gender == "male")].mean()))
                    for d in sorted(dec.dropna().unique())]
    r["decade_measure"] = key
    if clusters is not None:
        r["routes"] = {g: routes(G["first"][G.gender == g], G["last"][G.gender == g], seed + 50 + j)
                       for j, g in enumerate(("female", "male"))}
        r["usable"] = Q.own_cluster_share(pc, clusters, rows)
        seqs = {}
        for cid, g, src in NAMED:
            x = np.flatnonzero(t.character_id.values == cid)
            if len(x) and x[0] in T.index:
                x = int(x[0])
                same = T[(T.band == T.band[x])]
                seqs[cid] = dict(seq=[int(c) for c in clusters[pc.rows(x)]], n=int(T.n[x]), A=float(T.A[x]), S=float(T.S[x]),
                                 O=float(T.O[x]), own=int(t.cluster.values[x]),
                                 A_pct=float((same.A < T.A[x]).mean()), S_pct=float((same.S < T.S[x]).mean()), band_n=len(same))
        r["named"] = seqs
    return r


def compute():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    C.add_roles(t)
    R = dict(t=t, names=names, made_up=Q.made_up())
    wp = Q.word_pieces()
    rows = np.flatnonzero(t.clustered.values & (wp.n_of >= MIN_PIECES))
    R["words"] = family(wp, Q.word_vectors(wp), t, "words", rows, Q.band_of(wp.n_of[rows]))
    mp = Q.load_model_pieces()
    R["file"] = None if mp is None else dict(settings=mp["settings"], check=mp["check"], void=mp["void"])
    R["model"] = None
    if mp is not None and mp["void"] is None:
        pc = mp["pieces"]
        S = Q.site_space(mp["vec"], pc.owner)
        rows = np.flatnonzero(t.clustered.values & (pc.n_of >= MIN_PIECES))
        band = Q.band_of(pc.n_of[rows])
        R["model"] = family(pc, S, t, "site", rows, band, Q.clusters_of(S))
        pc2, S2 = Q.pair_up(pc, S)
        R["double"] = family(pc2, S2, t, "pieces of twice the size", rows, band, Q.clusters_of(S2))
        R["raw"] = family(pc, mp["vec"], t, "unadjusted vectors", rows, band)
        reads = [R["model"]["read"], R["double"]["read"], R["model"]["read_d"]]
        usable = R["model"]["usable"]["ok"]
        found = [x not in ("no difference found", "not measured") for x in reads]
        R["reads"], R["usable"] = reads, usable
        R["rating"] = ("weak" if not usable or not (found[0] or found[1]) else
                       "strong" if all(found) and len(set(reads)) == 1 else "promising")
    else:
        R["rating"] = "not yet testable"
    return R
