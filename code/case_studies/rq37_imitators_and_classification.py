"""Case study RQ37: do characters who imitate others resist classification?

The question in the register
  "Do parasites, disguisers and intriguers show the widest spread of chunks across clusters?"
  Readings: Fallon, "Formal Men", pp. 30, 39, 43 (parodic figures such as Mosca "aim for an
  elasticity that eludes and dissolves characterization"; "to be reduced to type is to become
  a machine"); Bradbrook, Themes and Conventions, p. 62 ("the dissociation of character in
  disguise"); Montagu, Essay (1772), p. 112 (characters "formed entirely of one passion" that
  move "like a piece of clock-work").

State of the study
  The register asks about the spread of the pieces of a part over the clusters. That needs
  vectors for pieces (rq34_piece_embed.py, see RQ34), and until that file exists and passes
  its check the rating is "not yet testable". Two things can be measured now and are
  reported: with the site's own vectors, whether these parts as wholes are harder to place in
  a cluster (test W); with word frequencies, whether their pieces differ more from one
  another.

RULES. Fixed on 8 December 2026, before any test below had been run on the real texts in any
representation and before any piece vector existed. The code for pieces was tried only on
made-up vectors (RQ34_PIECES names a file of them; the word frequencies are then made up as
well). Test W uses the site's real vectors; it was run with the real list for the first time
after these rules were committed. Before that its code was tried only with the label dealt at
random among the clustered parts.

The parts in question
  Listed parts: the site's clustered parts whose own line in the catalogue's list of roles
    says that the character poses as someone, is disguised as someone, or adopts an alias (the
    pattern POSE of case study RQ29), or calls the character a parasite. 279 parts in 155
    plays (264 by the first rule, 16 by the second, one by both).
  Hand list of the register: Mosca (Volpone), Face (The Alchemist), Brainworm (Every Man in
    His Humour), Vindice (The Revenger's Tragedy). Mosca and Vindice are listed parts; Face
    and Brainworm have no line in the catalogue's roles. The four are described one by one.
  Intriguers: the catalogue's lines do not say who intrigues (no line has the word, and none
    has "schemer" or "plotter"), so that part of the question rests on the hand list alone.
  Montagu's characters of one passion: no list can be made from the catalogue. Not tested.

Test W (whole parts, now). For every clustered part, in the site's space:
  margin      cosine to the nearest cluster centre minus cosine to the second nearest. A small
              margin says that the part lies between two clusters.
  fit         cosine to the centre of its own cluster (the site's own figure).
  steadiness  over the 50 refits of case study RQ30 (k-means, 25 clusters, seeds 1 to 50):
              the share of the other members of its cluster on the site that are in its
              cluster in the refit, averaged over the refits. A small value says that the
              part changes company from one fit to the next.
  Length: each measure minus its mean over the clustered parts in the same tenth of length
  (tenths of the clustered parts by number of words).
  Listed parts against the other clustered parts of their own plays (pieces.within_play_test;
  labels dealt again inside plays 2,000 times; two-sided p). Reading, from the margin:
  "listed parts are harder to place" (difference below 0, p < 0.05), "easier to place" (above
  0, p < 0.05), otherwise "no difference found". Fit and steadiness are reported beside it.
Piece test (when the piece vectors exist). Parts of at least 6 pieces; cluster of a piece and
  bands of length as in RQ36 and RQ34.
  S  spread over clusters: the chance that two pieces of the part lie in different clusters.
  V  spread without clusters: the mean squared distance of a piece from the mean of the part.
  Each minus its mean over the measured parts in the same band. Listed parts against the
  other measured parts of their plays, as in test W. Reading, from S: "listed parts are spread
  wider" (above 0, p < 0.05), "spread less" (below 0, p < 0.05), otherwise "no difference
  found". V is reported beside it.
  Checks: that a piece can be given a cluster at all (pieces.own_cluster_share, as in RQ36);
  (a) the test with pieces of twice the size (pieces.pair_up); (b) the test with each measure
  taken minus its mean over the parts of the same band and the same fifth of distance from
  the play (pieces.distance_from_play). The reason for (b): in the site's space a piece is
  the direction in which it differs from the other parts of its play, so the pieces of a part
  that differs little from the rest of its play point more widely, whatever the part says.
  (In the trial on made-up vectors, where the pieces of every part are equally far apart by
  construction, V in the site's space followed the length of the play mean that the adjustment
  subtracts, rank correlation -0.44, and the listed parts differed from the others on that
  ground alone, p = 0.003 with pieces of twice the size. A second trial, with made-up pieces
  placed equally far from the real vector of their part, showed that check (b) works for S:
  the parts nearer to their play than its median part had the larger S, p = 0.002, and no
  longer after the centring, p = 0.72 to 0.79; for V a small difference remained.) V is
  therefore also reported with the unadjusted vectors, which do not have this property, and
  is to be read from those.
Rating
  not yet testable   while the file of piece vectors does not exist or fails its check. Test W
                     is reported but does not set the rating, because the register asks about
                     the pieces.
  Then: weak if the clusters of pieces are not usable. strong if they are usable and the
  reading from S is a difference that both checks repeat (same side, p < 0.05). promising if
  the test or check (a) finds a difference, but not all three. weak if neither finds one.
With word frequencies (now): V of listed parts against the others, as in the piece test.

What had been seen before the rules were fixed
  The lines of the catalogue for the four parts of the hand list; how many role lines hold
  each of some fifty words for kinds of person (parasite 16, trickster 4, flatterer 9, and so
  on), from which the list rule was chosen; the numbers of listed parts (279; 180 of them 6
  word pieces or longer, in 122 plays). That for 96.2% of the clustered parts the cluster on
  the site is the cluster with the nearest centre. The published results of RQ29 (disguised
  heroines lie inside the women's region) and RQ30 (how far refits agree). No margin, fit or
  steadiness of any listed part, and no piece of any part in any representation.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

import common as C
import pieces as Q
from rq29_disguised_heroines import POSE

SLUG = "rq37-imitators-and-classification"
MIN_PIECES, N_SHUFFLE, K, SEEDS = 6, 2000, 25, tuple(range(1, 51))
HAND = [
    ("A04632.6::MOSCA", "the register; Fallon, p. 43"),
    ("A04636::FACE", "the register"),
    ("A04632.1::BRAINWORM", "the register"),
    ("A13843::VINDICE", "the register"),
]
WHOLE = ("margin", "fit", "steadiness")


def listed(t):
    """(pose, parasite): the two rules on the part's own line in the catalogue's roles."""
    line = t.role_line.fillna("")
    pose = line.apply(lambda s: bool(POSE.search(s))).values
    para = line.str.contains(r"\bparasite", case=False, regex=True).values
    return pose, para


def read_whole(d):
    if d["p"] < 0.05:
        return "listed parts are harder to place" if d["diff"] < 0 else "listed parts are easier to place"
    return "no difference found"


def read_pieces(d):
    if d is None or not np.isfinite(d["p"]):
        return "not measured"
    if d["p"] < 0.05:
        return "listed parts are spread wider" if d["diff"] > 0 else "listed parts are spread less"
    return "no difference found"


def whole_parts(t, sp, lab, seed=37):
    """Test W."""
    cl = np.flatnonzero(t.clustered.values)
    S = sp["adj"][cl] @ sp["centroids"].T
    top = np.sort(S, axis=1)
    own = t.cluster.values[cl].astype(int)
    L = C.kmeans_fits(sp["adj"][cl], K, SEEDS)
    size = np.bincount(own, minlength=K)
    steady = np.zeros(len(cl))
    for lab_r in L:
        cont = np.zeros((K, int(lab_r.max()) + 1))
        np.add.at(cont, (own, lab_r), 1)
        steady += (cont[own, lab_r] - 1) / np.maximum(size[own] - 1, 1)
    T = pd.DataFrame(dict(row=cl, character_id=t.character_id.values[cl], TCP=t.TCP.values[cl], n_words=t.n_words.values[cl],
                          cluster=own, nearest=S.argmax(1), second=np.argsort(S, axis=1)[:, -2],
                          margin=top[:, -1] - top[:, -2], fit=S[np.arange(len(cl)), own], steadiness=steady / len(L),
                          listed=lab[cl])).set_index("row")
    assert np.abs(T.fit.values - t.centroid_sim.values[cl]).max() < 1e-3
    cuts = np.percentile(T.n_words, np.arange(10, 100, 10))
    T["tenth"] = np.searchsorted(cuts, T.n_words.values, side="right")
    for m in WHOLE:
        T[m + "c"] = T[m] - T.groupby("tenth")[m].transform("mean")
    r = dict(T=T, cuts=cuts, n=len(T), listed=int(T.listed.sum()), own_is_nearest=float((T.nearest == T.cluster).mean()))
    r["tests"] = {m: Q.within_play_test(T[m + "c"].values, T.listed.values, T.TCP.values, N_SHUFFLE, seed + i)
                  for i, m in enumerate(WHOLE)}
    r["means"] = {m: (float(T[m][T.listed].mean()), float(T[m][~T.listed].mean())) for m in WHOLE}
    r["read"] = read_whole(r["tests"]["margin"])
    hand = {}
    for cid, src in HAND:
        x = T[T.character_id == cid]
        if len(x):
            x = x.iloc[0]
            same = T[T.tenth == x.tenth]
            hand[cid] = dict(n_words=int(x.n_words), cluster=int(x.cluster), nearest=int(x.nearest), second=int(x.second),
                             listed=bool(x.listed), tenth=int(x.tenth), band_n=len(same),
                             **{m: float(x[m]) for m in WHOLE},
                             **{m + "_pct": float((same[m] < x[m]).mean()) for m in WHOLE})
    r["hand"] = hand
    return r


def family(pc, X, t, lab, name, rows, band, clusters=None, seed=137):
    """The piece test for one kind of piece."""
    T = Q.spread_all(pc, X, rows, clusters)
    T["band"] = band
    for col in ("character_id", "TCP", "n_words", "cluster"):
        T[col] = t[col].values[rows]
    T["listed"] = lab[rows]
    have = [m for m in ("S", "V") if m in T.columns]
    T["D"] = Q.distance_from_play()[rows]
    Q.centre_in_cells(T, have)
    r = dict(name=name, T=T, measures=have, n=len(T), listed=int(T.listed.sum()))
    r["tests"] = {m: Q.within_play_test(T[m + "c"].values, T.listed.values, T.TCP.values, N_SHUFFLE, seed + i)
                  for i, m in enumerate(have)}
    r["tests_d"] = {m: Q.within_play_test(T[m + "d"].values, T.listed.values, T.TCP.values, N_SHUFFLE, seed + 20 + i)
                    for i, m in enumerate(have)}
    r["means"] = {m: (float(T[m][T.listed].mean()), float(T[m][~T.listed].mean())) for m in have}
    r["read"] = read_pieces(r["tests"].get("S"))
    r["read_d"] = read_pieces(r["tests_d"].get("S"))
    if clusters is not None:
        r["usable"] = Q.own_cluster_share(pc, clusters, rows)
    hand = {}
    for cid, src in HAND:
        x = np.flatnonzero(t.character_id.values == cid)
        if len(x) and x[0] in T.index:
            x = int(x[0])
            same = T[T.band == T.band[x]]
            hand[cid] = dict(n=int(T.n[x]), band_n=len(same), **{m: float(T[m][x]) for m in have},
                             **{m + "_pct": float((same[m] < T[m][x]).mean()) for m in have})
            if clusters is not None:
                hand[cid]["seq"] = [int(c) for c in clusters[pc.rows(x)]]
    r["hand"] = hand
    return r


def compute():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    C.add_roles(t)
    pose, para = listed(t)
    lab = (pose | para) & t.clustered.values
    R = dict(t=t, names=names, made_up=Q.made_up(), lab=lab,
             counts=dict(listed=int(lab.sum()), pose=int((pose & t.clustered.values).sum()),
                         parasite=int((para & t.clustered.values).sum()), both=int((pose & para & t.clustered.values).sum()),
                         plays=int(t.TCP[lab].nunique())))
    assert (R["counts"]["listed"], R["counts"]["pose"], R["counts"]["parasite"], R["counts"]["plays"]) == (279, 264, 16, 155)
    R["whole"] = None if Q.made_up() else whole_parts(t, sp, lab)
    wp = Q.word_pieces()
    rows = np.flatnonzero(t.clustered.values & (wp.n_of >= MIN_PIECES))
    R["words"] = family(wp, Q.word_vectors(wp), t, lab, "words", rows, Q.band_of(wp.n_of[rows]))
    mp = Q.load_model_pieces()
    R["file"] = None if mp is None else dict(settings=mp["settings"], check=mp["check"], void=mp["void"])
    R["model"] = None
    if mp is not None and mp["void"] is None:
        pc = mp["pieces"]
        S = Q.site_space(mp["vec"], pc.owner)
        rows = np.flatnonzero(t.clustered.values & (pc.n_of >= MIN_PIECES))
        band = Q.band_of(pc.n_of[rows])
        R["model"] = family(pc, S, t, lab, "site", rows, band, Q.clusters_of(S))
        pc2, S2 = Q.pair_up(pc, S)
        R["double"] = family(pc2, S2, t, lab, "pieces of twice the size", rows, band, Q.clusters_of(S2))
        R["raw"] = family(pc, mp["vec"], t, lab, "unadjusted vectors", rows, band)
        reads = [R["model"]["read"], R["double"]["read"], R["model"]["read_d"]]
        usable = R["model"]["usable"]["ok"]
        found = [x not in ("no difference found", "not measured") for x in reads]
        R["reads"], R["usable"] = reads, usable
        R["rating"] = ("weak" if not usable or not (found[0] or found[1]) else
                       "strong" if all(found) and len(set(reads)) == 1 else "promising")
    else:
        R["rating"] = "not yet testable"
    return R
