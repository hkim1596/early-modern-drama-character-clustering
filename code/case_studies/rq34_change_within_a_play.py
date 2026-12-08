"""Case study RQ34: do characters change in the course of a play, and is change rare
outside Shakespeare?

The question in the register
  "Does a character's speech move through the space between the start and end of its part,
  and is such movement rarer outside Shakespeare?"  Readings: Bradbrook, Themes and
  Conventions, pp. 61-62; Doran, Endeavors of Art, pp. 256-57; Bloom, Shakespeare: The
  Invention of the Human, p. 281.

State of the study
  The site has one vector for each part, so the question cannot be put to the site's space
  until there are vectors for pieces of a part. rq34_piece_embed.py makes them; it needs the
  embedding model and is run on the machine that made the site's embeddings. Until its file
  (data/rq34_piece_embeddings.npz) exists and passes its check, this script makes the same
  tests with word frequencies, which need no model, and the rating is "not yet testable".
  When the file exists the script makes the tests in the site's space and sets the rating by
  the rule below. Nothing in this file needs to change for that.

A fact about the corpus that the study had to deal with first
  The text of a part is stored speech prefix by speech prefix, not in the order of the play
  (playorder.py). Every measure here is made on the text put back in the order of the play.

RULES. Fixed on 8 December 2026, before any test below had been run on the real texts in any
representation and before any piece vector existed. The code was tried only on made-up
vectors (RQ34_PIECES names a file of them; the word frequencies are then made up as well).

Pieces
  A part's embedded text (names masked) in the order of the play, cut into pieces: 256 tokens
  for the model (about 200 words), 200 words for the word frequencies; a last piece under a
  quarter of that size joins the piece before it. (pieces.py)
Parts measured
  The site's clustered parts that are at least 6 pieces long.
Movement of a part
  M = squared distance between the mean of its first third of pieces and the mean of its last
  third (a third = the whole number of pieces in n / 3; the pieces between are not used).
  floor = the mean of M over 1,000 random orders of the same pieces.
  G = M - floor, the movement beyond what the order of the pieces would give by chance.
  The part "moves" if at most 5% of the random orders (the true order counted among them)
  give an M as large as the true one.
Representations
  site      model pieces adjusted as the site adjusts parts (pieces.site_space).
  words     word frequencies of the 200 commonest forms (the list of RQ31).
The movement of each is measured twice.
  plain     as defined above.
  local     against what the other parts of the play say at the same points of the play
            (pieces.local_movement_all): from the difference between the means of the first
            and the last third, the same difference in the other parts' speech at those points
            is subtracted. Its floor comes from random orders made in every part of the play
            at once. A change that the whole play makes is removed here.
Length
  G is compared inside four bands of length: 6 to 8 pieces, 9 to 12, 13 to 20, 21 or more.
  "Centred G" is G minus the mean G of the parts in the same band.

Test 1. Do parts move? The share of parts that move, in each representation. With no order
  in the pieces the share would be 5%.
Test 2. Is movement rarer outside Shakespeare? Mean centred G of the parts of Shakespeare's
  plays minus that of all other parts. Shakespeare's plays: those with "Shakespeare, William"
  among the authors named by the site (common.author_names). Chance: the label is moved among
  whole plays inside decades of first performance, 2,000 times; two-sided p on the distance
  from the mean of the shuffles.
  Reading: "supported" if the difference lies above the shuffles with p < 0.05 in the plain
  and in the local representation; "in part" if only in the plain one (the difference may
  then belong to his plays and not to his characters); "the reverse" if it lies below the
  shuffles with p < 0.05 in the plain one; otherwise "not supported".
Test 3. Tragedy against comedy (Doran, p. 256: static characters are "primarily the problem
  of comedy", developing characters "primarily of tragedy"). Mean centred G of parts in
  tragedies minus parts in comedies (common.genre_class); the label moved among the tragedies
  and comedies of a decade, 2,000 times. Read as test 2.
Test 4. The characters that the readings name. Changers: Lear, Macbeth, Lady Macbeth
  (Bradbrook, p. 61), the Duchess of Malfi (Bradbrook, p. 62; Doran, p. 257), Edward II (Doran,
  p. 257), Falstaff in 1 and 2 Henry IV and Hamlet (Bloom, p. 281). Beatrice-Joanna (Bradbrook,
  Doran) is not in the corpus. Unchanged: Volpone (Bloom; Doran), Mosca, Face, Sir Epicure
  Mammon, Ursula and Busy (Doran, p. 257), and the parts of Twelfth Night that are long
  enough (Doran, p. 257: "the gradual revelation of basically unchanged character").
  For each: the share of the measured parts of its band that have a smaller G. Statistic: the
  mean of that share for the changers minus the mean for the unchanged. Chance: the two labels
  are dealt again among the named parts 10,000 times; one-sided p. The lists are "borne out" if
  p < 0.05 in the plain representation.
Test 5. The largest part of each play only (most words among the measured parts): test 2
  again.
Checks, when the model pieces exist: test 2 and test 3 with (a) pieces of twice the size
  (the mean of each two neighbouring pieces; with an odd number of pieces the last is left
  out), (b) the unadjusted vectors, (c) the windows of
  1,024 tokens (parts of at least 3 windows). No decision hangs on a single check; the rating
  rule says how they are used.
Rating (the question is about the site's space, so only the model pieces can rate it)
  not yet testable   while the file of piece vectors does not exist or fails its check.
  Then, with  valid  = test 4 borne out in the site representation (the measure tells apart
                       the characters that the readings say change and do not change), and
              stable = the difference of test 2 lies in the same place against its shuffles
                       (above with p < 0.05, below with p < 0.05, or neither) in site, in local
                       and in checks (a) and (b):
  strong if valid and stable. promising if valid but not stable, or if not valid but the
  difference of test 2 lies on the same side (above or below, p < 0.05) in all four. weak
  otherwise: a measure that does not tell the named characters apart cannot show that there
  is no difference.

What had been seen before the rules were fixed
  The numbers of parts and pieces by length, counted with a stand-in for the tokenizer. The
  order of the stored text (playorder.py). The pages of the readings. No movement of any
  part in any representation.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
import pieces as Q
import playorder as P

SLUG = "rq34-change-within-a-play"
MIN_PIECES, N_ORDERS, N_SHUFFLE, N_DEAL = 6, 1000, 2000, 10000
MIN_AUTHOR = 20
SHAKESPEARE = "Shakespeare, William"
CHANGERS = [
    ("A11978::LEAR", "Bradbrook, p. 61"),
    ("A11954.31::MACBETH", "Bradbrook, p. 61"),
    ("A11954.31::LADY MACBETH", "Bradbrook, p. 61"),
    ("A14872::DUCHESS", "Bradbrook, p. 62; Doran, p. 257"),
    ("A07018::EDWARD II", "Doran, p. 257"),
    ("A11966::FALSTAFF", "Bloom, p. 281"),
    ("A11974::FALSTAFF", "Bloom, p. 281"),
    ("A11954.32::HAMLET", "Bloom, p. 281"),
]
UNCHANGED = [
    ("A04632.6::VOLPONE", "Bloom, p. 281; Doran, p. 257"),
    ("A04632.6::MOSCA", "Doran, p. 257"),
    ("A04636::FACE", "Doran, p. 257"),
    ("A04636::MAMMON", "Doran, p. 257"),
    ("A04633.1::URSULA", "Doran, p. 257"),
    ("A04633.1::BUSY", "Doran, p. 257"),
]
TWELFTH_NIGHT = "A11954.13"            # its measured parts join the unchanged (Doran, p. 257)


# ----------------------------------------------------------------------
# Tests
# ----------------------------------------------------------------------
def centre(G, band):
    G = np.asarray(G, dtype=float)
    out = np.empty_like(G)
    for b in np.unique(band):
        out[band == b] = G[band == b] - G[band == b].mean()
    return out


def label_test(value, label, T, mask=None, seed=34):
    """Test 2 or 3 on the rows of T: (difference, mean of the shuffles, p, effect, parts with
    the label, plays with the label)."""
    m = np.ones(len(T), dtype=bool) if mask is None else np.asarray(mask)
    obs, mu, p = Q.play_shuffle_test(np.asarray(value)[m], np.asarray(label)[m], T.TCP.values[m],
                                     T.decade.values[m], n_shuffle=N_SHUFFLE, seed=seed)
    lab = np.asarray(label)[m]
    return dict(diff=obs, null=mu, p=p, effect=obs - mu, n=int(lab.sum()),
                plays=int(T.TCP[m][lab].nunique()), n_other=int((~lab).sum()))


def state(r):
    """above / below / neither: where a difference lies against its shuffles."""
    if r["p"] < 0.05:
        return "above" if r["effect"] > 0 else "below"
    return "neither"


def reading(plain, local):
    a, b = state(plain), state(local)
    if a == "above" and b == "above":
        return "supported"
    if a == "above":
        return "in part"
    if a == "below":
        return "the reverse"
    return "not supported"


def named_test(pct, is_changer, seed=34):
    """Test 4: (difference of mean shares, one-sided p)."""
    pct, is_changer = np.asarray(pct, dtype=float), np.asarray(is_changer, dtype=bool)
    obs = pct[is_changer].mean() - pct[~is_changer].mean()
    rng = np.random.default_rng(seed)
    null = np.empty(N_DEAL)
    for i in range(N_DEAL):
        lab = rng.permutation(is_changer)
        null[i] = pct[lab].mean() - pct[~lab].mean()
    return float(obs), float((1 + (null >= obs - 1e-12).sum()) / (1 + N_DEAL))


def family(pc, X, singles, t, name):
    """Tests 1 to 5 for one kind of piece, with the plain and the local measure of movement."""
    rows = np.flatnonzero(t.clustered.values & (pc.n_of >= MIN_PIECES))
    A = Q.movement_all(pc, X, rows, N_ORDERS)
    B = Q.local_movement_all(pc, X, rows, singles, N_ORDERS)
    T = t.loc[rows, ["character_id", "TCP", "title", "author", "genre", "yg", "n_words"]].copy()
    T["row"] = rows
    T["n"] = A.n.values
    T["band"] = Q.band_of(T.n.values)
    T["G"], T["p"], T["M"], T["floor"], T["var"] = A.G.values, A.p.values, A.M.values, A.floor.values, A["var"].values
    T["Gl"], T["pl"] = B.G.values, B.p.values
    T["Gc"], T["Glc"] = centre(T.G, T.band.values), centre(T.Gl, T.band.values)
    T["decade"] = np.where(T.yg.notna(), np.floor(T.yg.fillna(0) / 10) * 10, -1).astype(int)
    T["authors"] = [C.author_names(a) for a in T.author]
    T["shak"] = [SHAKESPEARE in a for a in T.authors]
    T["gc"] = T.genre.map(C.genre_class)
    T = T.reset_index(drop=True)
    r = dict(name=name, T=T, n=len(T), plays=int(T.TCP.nunique()), thin=float((B.thin.values > 0).mean()),
             alone=int((B.others.values <= 0).sum()))
    # test 1
    r["t1"] = dict(plain=float((T.p <= 0.05).mean()), local=float((T.pl <= 0.05).mean()),
                   both=float(((T.p <= 0.05) & (T.pl <= 0.05)).mean()),
                   bands=[(int((T.band == b).sum()), float((T.p[T.band == b] <= 0.05).mean()),
                           float((T.pl[T.band == b] <= 0.05).mean()), float(T.G[T.band == b].mean()),
                           float(T.Gl[T.band == b].mean())) for b in range(len(Q.BANDS))])
    # test 2
    r["t2"] = (label_test(T.Gc, T.shak, T), label_test(T.Glc, T.shak, T))
    r["t2_read"] = reading(*r["t2"])
    # test 3
    tc = T.gc.isin(["Tragedy", "Comedy"]).values
    trag = (T.gc == "Tragedy").values
    r["t3"] = (label_test(T.Gc, trag, T, tc), label_test(T.Glc, trag, T, tc))
    r["t3_read"] = reading(*r["t3"])
    # test 4
    pct = np.array([float((T.G[T.band == b] < g).mean()) for g, b in zip(T.G, T.band)])
    pctl = np.array([float((T.Gl[T.band == b] < g).mean()) for g, b in zip(T.Gl, T.band)])
    T["pct"], T["pctl"] = pct, pctl
    kind = {c: "changer" for c, _ in CHANGERS}
    kind.update({c: "unchanged" for c, _ in UNCHANGED})
    T["named"] = [kind.get(c, "unchanged" if tcp == TWELFTH_NIGHT else "") for c, tcp in zip(T.character_id, T.TCP)]
    nm = T[T.named != ""]
    r["named"] = nm
    r["missing"] = sorted(c for c, _ in CHANGERS + UNCHANGED if c not in set(T.character_id))
    if (nm.named == "changer").sum() >= 2 and (nm.named == "unchanged").sum() >= 2:
        r["t4"] = (named_test(nm.pct, nm.named == "changer"), named_test(nm.pctl, nm.named == "changer"))
    else:
        r["t4"] = None
    # test 5: the largest part of each play
    lead = T.groupby("TCP").n_words.idxmax().values
    L = T.loc[lead].reset_index(drop=True)
    L["Gc"], L["Glc"] = centre(L.G, L.band.values), centre(L.Gl, L.band.values)
    r["t5"] = (label_test(L.Gc, L.shak, L), label_test(L.Glc, L.shak, L))
    r["t5_read"] = reading(*r["t5"])
    # tables: dramatists and decades
    au = {}
    for i, names in enumerate(T.authors):
        for a in names:
            au.setdefault(a, []).append(i)
    r["authors"] = sorted(
        [(a, len(ix), int(T.TCP[ix].nunique()), float((T.p[ix] <= 0.05).mean()), float(T.Gc[ix].mean()),
          float(T.Glc[ix].mean())) for a, ix in au.items() if len(ix) >= MIN_AUTHOR],
        key=lambda x: (-x[4], x[0]))
    r["no_author"] = int(sum(1 for a in T.authors if not a))
    r["decades"] = [(int(d), int((T.decade == d).sum()), float((T.p[T.decade == d] <= 0.05).mean()),
                     float(T.Gc[T.decade == d].mean()), float(T.Glc[T.decade == d].mean()))
                    for d in sorted(T.decade.unique()) if d > 0 and (T.decade == d).sum() >= 20]
    r["undated"] = int((T.decade < 0).sum())
    return r


def check(pc, X, t, main_T, min_units, name):
    """Tests 2 and 3 for one more representation, on the parts of the main test that have at
    least `min_units` pieces of this kind; bands as in the main test."""
    ok = main_T[pc.n_of[main_T.row.values] >= min_units].reset_index(drop=True)
    A = Q.movement_all(pc, X, ok.row.values, N_ORDERS)
    Gc = centre(A.G.values, ok.band.values)
    tc = ok.gc.isin(["Tragedy", "Comedy"]).values
    return dict(name=name, n=len(ok), t2=label_test(Gc, ok.shak, ok), t3=label_test(Gc, (ok.gc == "Tragedy").values, ok, tc),
                moves=float((A.p.values <= 0.05).mean()), G=A.G.values, rows=ok.row.values)


def order_facts(t, wp):
    """What the order of the stored text does to a comparison of beginning and end."""
    o = Q.ordered()
    docs, _ = P.read_tables()
    L = o["layout"]
    rows = np.flatnonzero(t.clustered.values & (wp.n_of >= MIN_PIECES))
    in_order = np.array([L[c]["in_order"] for c in t.character_id])
    kept = []
    for r in rows:
        order = L[t.character_id[r]]["order"]               # places of the stored words in play order
        n = len(order)
        rank = np.empty(n, dtype=np.int64)
        rank[order] = np.arange(n)                           # rank[j]: place in the play of stored word j
        last = rank[n - n // 3:]                             # the last third of the stored text
        kept.append(float((last >= n - n // 3).mean()))
    ham = t.index[t.character_id == "A11954.32::HAMLET"][0]
    lay = L["A11954.32::HAMLET"]
    stored = docs.speech_text_embedding[ham]
    assert stored.endswith("Mother, mother, mother.")
    place_last = float(P.word_place(lay, o["speeches"]["A11954.32"])[np.argsort(lay["order"])][-1])
    words = o["words"][ham]
    assert " ".join(words[-4:]) == "The rest is silence."
    return dict(n=len(rows), in_order=int(in_order[rows].sum()), kept=float(np.mean(kept)),
                kept_q=(float(np.percentile(kept, 25)), float(np.percentile(kept, 75))),
                all_in=int(in_order.sum()), all_n=len(in_order), ham_forms=len(docs.raw_names[ham].split(" | ")),
                ham_runs=len(P.runs_of(lay["order"])), ham_place_last=place_last, ham_raw=docs.raw_names[ham])


def compute():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    wp = Q.word_pieces()
    Z = Q.word_vectors(wp)
    one, fifth1 = Q.one_piece_parts(wp)
    R = dict(t=t, names=names, wp_n=len(wp.owner), wp_parts=int((wp.n_of > 0).sum()),
             made_up=Q.made_up(), order=order_facts(t, wp))
    R["words"] = family(wp, Z, (one, fifth1, Q.whole_part_word_vectors(one)), t, "words")
    mp = Q.load_model_pieces()
    R["file"] = None if mp is None else dict(settings=mp["settings"], check=mp["check"], void=mp["void"],
                                             n_pieces=len(mp["pieces"].owner), n_windows=len(mp["windows"].owner))
    R["model"] = None
    if mp is not None and mp["void"] is None:
        pc = mp["pieces"]
        S = Q.site_space(mp["vec"], pc.owner)
        one, fifth1 = Q.one_piece_parts(pc)
        R["model"] = family(pc, S, (one, fifth1, sp["adj"][one]), t, "model")
        T = R["model"]["T"]
        pc2, S2 = Q.pair_up(pc, S)
        wn = mp["windows"]
        R["checks"] = [check(pc2, S2, t, T, 3, "pieces of twice the size"),
                       check(pc, mp["vec"], t, T, MIN_PIECES, "unadjusted vectors"),
                       check(wn, Q.site_space(mp["wvec"], wn.owner), t, T, 3, "windows of 1,024 tokens")]
        # agreement of the two kinds of piece on the parts measured by both
        W = R["words"]["T"].set_index("character_id")
        both = T[T.character_id.isin(W.index)]
        from scipy.stats import spearmanr
        R["agree"] = (len(both), float(spearmanr(both.G.values, W.G[both.character_id].values)[0]))
        valid = R["model"]["t4"] is not None and R["model"]["t4"][0][1] < 0.05
        R["states"] = [state(R["model"]["t2"][0]), state(R["model"]["t2"][1])] + [state(c["t2"]) for c in R["checks"][:2]]
        stable = len(set(R["states"])) == 1
        R["valid"], R["stable"] = bool(valid), bool(stable)
        R["rating"] = ("strong" if valid and stable else
                       "promising" if valid or (stable and R["states"][0] != "neither") else "weak")
    else:
        R["rating"] = "not yet testable"
    return R

