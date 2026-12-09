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

Notes added after the first runs (8 December 2026). No rule above was changed.
  1. The tests were first run directly after the rules were committed, on the table as it was
     first joined. Later the same day the catalogue records of 23 texts were corrected
     (PROVENANCE_LOG Entry 022); the correction changes the decade or the genre of some parts,
     which tests 2, 3 and 5 use. The page reports the tests on the corrected records. The
     script makes them once more on the table as first joined (pieces.first_joined) and the
     page says where the two differ.
  2. Addition, not fixed in advance: where the p of test 2, 3 or 5 lies between 0.02 and 0.10,
     the shuffle is made again 100,000 times with another seed and that p is given beside the
     p of the rule. The reading by the rule uses the 2,000 shuffles fixed above.
  3. Further additions, not fixed in advance; each is marked so on the page.
     (a) A table of the word forms that change most in the named parts that move
         (forms_that_change), to show what the measure responds to.
     (b) Tests 2 and 3 without the eight texts whose catalogue record is still wrong
         (pieces.wrong_records).
     (c) Tests 2 and 3 without the two texts that are not wholly in English
         (pieces.other_language; found while the results of RQ35 were read). In the parts of
         Hercules Furens (1561) the Latin stands before the English, so their movement in the
         plain measure is the change of language.
     (d) Tests 2, 3 and 4 without the parts, and tests 2 and 3 without the texts, that have a
         speech without a speech prefix in the wrong part or in no part (pieces.prefix_check;
         found while RQ37 was written). Four of the parts named as unchanged are among them
         (Volpone, Mosca, Face, Mammon).
     For (c) and (d) the means of the bands of length are taken again (tests_without).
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
N_LONG, NEAR = 100000, (0.02, 0.10)     # addition: a p near the line is estimated again with more shuffles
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
    args = (np.asarray(value)[m], np.asarray(label)[m], T.TCP.values[m], T.decade.values[m])
    obs, mu, p = Q.play_shuffle_test(*args, n_shuffle=N_SHUFFLE, seed=seed)
    lab = np.asarray(label)[m]
    # addition (note 2 of the header): a p near the line, estimated again with more shuffles
    p_long = Q.play_shuffle_test(*args, n_shuffle=N_LONG, seed=seed + 1000)[2] if NEAR[0] <= p <= NEAR[1] else None
    return dict(diff=obs, null=mu, p=p, effect=obs - mu, n=int(lab.sum()),
                plays=int(T.TCP[m][lab].nunique()), n_other=int((~lab).sum()), p_long=p_long)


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


def family(pc, X, singles, t, name, moves=None):
    """Tests 1 to 5 for one kind of piece, with the plain and the local measure of movement.
    moves: the two tables of movement from an earlier call. The movement of a part uses no
    catalogue record, so the tests can be made again with another table without measuring
    the parts again."""
    rows = np.flatnonzero(t.clustered.values & (pc.n_of >= MIN_PIECES))
    A, B = moves if moves is not None else (Q.movement_all(pc, X, rows, N_ORDERS),
                                            Q.local_movement_all(pc, X, rows, singles, N_ORDERS))
    assert (A.index.values == rows).all() and (B.index.values == rows).all()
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
    r = dict(name=name, T=T, moves=(A, B), n=len(T), plays=int(T.TCP.nunique()), thin=float((B.thin.values > 0).mean()),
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
    _, key = P.read_tables()
    long = np.array([len(key[(r.TCP, r.normalized_name)].split()) >= 1000 for r in docs.itertuples()])
    runs = sum(len(P.runs_of(L[c]["order"])) for c in t.character_id if not L[c]["in_order"])
    return dict(n=len(rows), in_order=int(in_order[rows].sum()), kept=float(np.mean(kept)),
                kept_q=(float(np.percentile(kept, 25)), float(np.percentile(kept, 75))),
                all_in=int(in_order.sum()), all_n=len(in_order), ham_forms=len(docs.raw_names[ham].split(" | ")),
                ham_runs=len(P.runs_of(lay["order"])), ham_place_last=place_last, ham_raw=docs.raw_names[ham],
                long=int(long.sum()), long_in=int((long & in_order).sum()), runs=int(runs),
                ham_first=" ".join(words[:10]), ham_stored_first=" ".join(stored.split()[:10]))


def compute():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    wp = Q.word_pieces()
    Z = Q.word_vectors(wp)
    one, fifth1 = Q.one_piece_parts(wp)
    R = dict(t=t, names=names, wp_n=len(wp.owner), wp_parts=int((wp.n_of > 0).sum()),
             made_up=Q.made_up(), order=order_facts(t, wp))
    singles = (one, fifth1, Q.whole_part_word_vectors(one))
    R["words"] = family(wp, Z, singles, t, "words")
    # the same tests on the table as first joined (note 1 of the header)
    R["first"] = None if Q.made_up() else family(wp, Z, singles, Q.first_joined(), "words", moves=R["words"]["moves"])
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



# ----------------------------------------------------------------------
# The page
# ----------------------------------------------------------------------
REGISTER = ("Does a character's speech move through the space between the start and end of its part, and is such "
            "movement rarer outside Shakespeare?")
BRAD_61 = ("Again, characters did not develop. They might be suddenly reversed by love-at-first-sight, or repentance, "
           "but these complete changes of heart are not natural at all. The character is instantaneously swung from "
           "one attitude to its opposite, and always to its opposite.")
BRAD_61_62 = ("Again, Shakespeare is the exception. Lear, Macbeth and Lady Macbeth may be said in some sense to "
              "develop. But their development is never brought forward for open discussion, or isolated from the "
              "general movement of the play, as, say, the development of Rebecca in <i>Rosmersholm</i>. Outside "
              "Shakespeare character-development is very rare: the Duchess of Malfi and Beatrice-Joanna in <i>The "
              "Changeling</i> are outstanding cases.")
DORAN_256 = ("The problem of static characters is primarily the problem of comedy, the problem of developing "
             "characters primarily of tragedy.")
DORAN_257 = ("the characters in <i>Twelfth Night</i> are instances of the former, the gradual revelation of basically "
             "unchanged character; the great tragic figures are instances of the latter, the developing of a character "
             "under stress. But there are other successes besides Shakespeare's. One reason for the vitality of the "
             "best of Jonson's comic characters&mdash;like Volpone, Mosca, Face, Sir Epicure, Ursula, and "
             "Busy&mdash;is that their resources of character and of language are gradually called into play by the "
             "variety of situations in which they appear. And some of the memorable figures of tragedy&mdash;like "
             "Marlowe's Edward II, Middleton's Beatrice Joanna, Webster's Duchess of Malfi&mdash;deteriorate or are "
             "ennobled in the course of the action without loss of the illusion of a living personality.")
BLOOM_281 = ("Not even Volpone, greatest of Jonson's characters, undergoes significant change, but Falstaff, like "
             "Hamlet, is always transforming himself, always thinking, speaking, and overhearing himself in a "
             "quicksilver metamorphosis, always willing the change and suffering the change that is Shakespeare's "
             "tribute to the reality of our lives.")
WHERE = {"above": "above", "below": "below", "neither": "not apart"}
T2_SENTENCE = {
    "supported": "Parts in Shakespeare's plays move more than parts in other plays, in the plain and in the local measure.",
    "in part": ("Parts in Shakespeare's plays move more than parts in other plays in the plain measure only. The "
                "difference may then belong to his plays and not to his characters."),
    "the reverse": "Parts in Shakespeare's plays move less than parts in other plays.",
    "not supported": "The test gives insufficient evidence that parts in Shakespeare's plays move more than parts in other plays.",
}
T3_SENTENCE = {
    "supported": "Parts in tragedies move more than parts in comedies, in the plain and in the local measure.",
    "in part": ("Parts in tragedies move more than parts in comedies in the plain measure only. When what the other "
                "parts of the play say at the same points is taken out, the difference is no longer clear of chance, "
                "so it may belong to the plays and not to the characters."),
    "the reverse": "Parts in tragedies move less than parts in comedies.",
    "not supported": "Parts in tragedies do not move more than parts in comedies.",
}


def forms_that_change(wp, Z, row, show=4):
    """For one part: the word forms whose frequency differs most between the first and the last third of its
    pieces, each with its rate per 1,000 words in the two thirds. Returns (more at the start, more at the end).
    Not fixed in advance: a description of what a movement in word frequencies is made of."""
    mu, sd = Q._MEM["scale"]
    X = Z[wp.rows(row)].astype(np.float64)
    n = len(X)
    k = n // 3
    d = X[n - k:].mean(0) - X[:k].mean(0)
    rate = np.maximum(X * sd + mu, 0) * 1000
    a, b = rate[:k].mean(0), rate[n - k:].mean(0)
    order = np.argsort(d, kind="stable")
    names = Q.forms()
    one = lambda j: f"<i>{C.esc(names[j])}</i> ({a[j]:.1f} to {b[j]:.1f})"
    return [one(j) for j in order[:show]], [one(j) for j in order[::-1][:show]]


def tests_without(r, drop):
    """Tests 2 and 3, in the plain and in the local measure, as if the rows of r["T"] marked in
    `drop` were not in the corpus: they are left out, and the means of the bands of length are
    taken again. Not fixed in advance (note 3 of the header). With nothing dropped it gives the
    fixed tests again."""
    T = r["T"][~np.asarray(drop)].reset_index(drop=True)
    Gc, Glc = centre(T.G, T.band.values), centre(T.Gl, T.band.values)
    tc = T.gc.isin(["Tragedy", "Comedy"]).values
    trag = (T.gc == "Tragedy").values
    t2 = (label_test(Gc, T.shak, T), label_test(Glc, T.shak, T))
    t3 = (label_test(Gc, trag, T, tc), label_test(Glc, trag, T, tc))
    return dict(n=len(T), t2=t2, t3=t3, t2_read=reading(*t2), t3_read=reading(*t3))


def main():
    import re
    R = compute()
    t, names, o = R["t"], R["names"], R["order"]
    W, Mo, file = R["words"], R["model"], R["file"]
    trial = Q.made_up()
    OUT = Q.out_dir()
    esc, table, tag = C.esc, C.table, C.tag
    pct, sg, num, pv, join = Q.pct, Q.sg, Q.num, Q.pv, Q.join
    nf = tag("new") + " <span class='muted'>not fixed in advance</span>"
    q = lambda s_: f"&ldquo;{esc(s_)}&rdquo;"
    fix = lambda s_: s_.replace("Edward Ii", "Edward II")
    who = lambda cid: fix(C.who(t, cid))
    short_title = lambda x: re.split(r" \(|, or |, ", str(x))[0]
    count = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen".split()

    # ---------------- facts that the page states in words
    assert len(t) == 9638 and t.TCP.nunique() == 557 and int(t.clustered.sum()) == 6466
    assert (o["all_n"], o["all_in"], o["long"], o["long_in"], o["runs"]) == (9638, 3566, 2867, 301, 62102)
    assert (o["n"], o["in_order"], o["ham_forms"], o["ham_runs"]) == (2407, 229, 6, 17)
    assert o["ham_raw"] == "Ham. | Ham | Ham, | Ha. | Hamlet. | Ham. within." and 0.60 < o["ham_place_last"] < 0.62
    assert o["ham_first"] == o["ham_stored_first"] == "A little more then kin, and less then kind. Not"
    assert W["n"] == 2407 and W["plays"] == 429 and W["alone"] == 0 and not W["missing"]
    assert (len(CHANGERS), len(UNCHANGED)) == (8, 6)
    ham_page = Q.site_text(C.ROOT / "docs" / "characters" / f"{C.s7.slugify('A11954.32::HAMLET')}.html")
    assert "Full speech A little more then kin, and less then kind." in ham_page
    assert "Come, for England. Mother, mother, mother. Generated automatically" in ham_page
    assert ham_page.index("The rest is silence.") < ham_page.index("Mother, mother, mother.")
    wrong = Q.wrong_records()
    assert len(wrong) == 8
    Q.published("rq31-representing-character", "The other 8 texts are left as they are: 4 carry the role list and plot of an "
                "unrelated catalogue entry, and 4 have a role list that does not fit their speakers.",
                "The other fields of these eight records were not checked for this study.")
    n_shak_plays = int(t[t.clustered & pd.Series([SHAKESPEARE in C.author_names(a) for a in t.author], index=t.index)].TCP.nunique())
    assert n_shak_plays == 38

    # ---------------- one kind of piece: tests 1 to 5 and the tables
    def fam_html(r, site, head):
        T, t1 = r["T"], r["t1"]
        d = 4 if site else 1
        nm = r["named"].sort_values(["named", "pct"], ascending=[True, False])
        n_ch, n_un = int((nm.named == "changer").sum()), int((nm.named == "unchanged").sum())
        chance = 1.96 * (0.05 * 0.95 / r["n"]) ** 0.5
        rows1 = [[Q.BAND_NAMES[b], f"{n_:,}", pct(a), pct(l_), num(g, d), num(gl, d)]
                 for b, (n_, a, l_, g, gl) in enumerate(t1["bands"])]
        rows1.append(["<b>All</b>", f"{r['n']:,}", pct(t1["plain"]), pct(t1["local"]), num(T.G.mean(), d), num(T.Gl.mean(), d)])

        def rows_label(pair, first):
            return [[lab, f"{x['n']:,}", f"{x['plays']:,}", f"{x['n_other']:,}", sg(x["diff"], d), sg(x["null"], d),
                     pv(x["p"]), WHERE[state(x)]] for lab, x in zip(("Plain", "Local"), pair)]

        def near(pair):
            bits = [f"{pv(x['p_long'])} in the {lab} measure, where {N_SHUFFLE:,} shuffles gave {pv(x['p'])}"
                    for lab, x in zip(("plain", "local"), pair) if x.get("p_long") is not None]
            if not bits:
                return ""
            return (f"<p>{nf} A p near 0.05 that rests on {N_SHUFFLE:,} shuffles is uncertain by about 0.01 either way. "
                    f"With {N_LONG:,} shuffles and another seed the p is {join(bits)}. The reading by the rule keeps to "
                    f"the {N_SHUFFLE:,} shuffles; the longer run says how near to the line it stands.</p>")

        rows4 = []
        for x in nm.itertuples():
            src = dict(CHANGERS + UNCHANGED).get(x.character_id, "Doran, p. 257")
            rows4.append([who(x.character_id), "changing" if x.named == "changer" else "unchanged", src, x.n,
                          num(x.G, d), pv(x.p), f"{x.pct:.2f}", num(x.Gl, d), pv(x.pl), f"{x.pctl:.2f}"])
        t4 = r["t4"]
        moving = lambda k: int(((nm.named == k) & (nm.p <= 0.05)).sum())
        labels = [fix(C.short(t, x.character_id)) + ", " + C.fit(short_title(x.title), 22) for x in nm.itertuples()]
        fig = C.bars_svg(labels, nm.pct.tolist(), fmt="{:.2f}", ref=0.5, ref_label="half", left=250,
                         marks={i for i, k in enumerate(nm.named) if k == "changer"})
        if t4 is None:
            t4_text = "<p>Too few of the named parts are long enough for the test.</p>"
        else:
            (d4, p4), (d4l, p4l) = t4
            t4_text = (f"<p>The mean share is {nm.pct[nm.named == 'changer'].mean():.2f} for the {count[n_ch]} parts named as "
                       f"changing and {nm.pct[nm.named == 'unchanged'].mean():.2f} for the {count[n_un]} named as unchanged: a "
                       f"difference of {sg(d4, 2)}, p = {pv(p4)} (one-sided; the two labels dealt again among the "
                       f"{len(nm)} parts {N_DEAL:,} times). In the local measure the difference is {sg(d4l, 2)}, p = {pv(p4l)}. "
                       f"By the rule the lists are {'<b>borne out</b>' if p4 < 0.05 else '<b>not borne out</b>'} "
                       f"(p below 0.05 in the plain measure). {moving('changer')} of the {n_ch} parts named as changing "
                       f"move by the test of each part (p at most 0.05 in the plain measure), and {moving('unchanged')} of "
                       f"the {n_un} named as unchanged.</p>")
        au = r["authors"]
        rows_au = [[esc(a), n_, pl, pct(mv), sg(gc, d), sg(glc, d)] for a, n_, pl, mv, gc, glc in au]
        rank = [a for a, *_ in au].index(SHAKESPEARE) + 1 if SHAKESPEARE in [a for a, *_ in au] else None
        rows_dec = [[f"{dec}s", n_, pct(mv), sg(gc, d), sg(glc, d)] for dec, n_, mv, gc, glc in r["decades"]]
        lead_n = r["t5"][0]
        out = f"""
<h3>{head}Test 1. Do parts move?</h3>
{table(["Length of the part", "Parts", "Parts that move: plain measure", "Local measure", "Mean G: plain", "Local"], rows1, num=(1, 2, 3, 4, 5))}
<p class="muted">{r['n']:,} clustered parts of six pieces or more, in {r['plays']} plays. A part moves if at most 5% of
{N_ORDERS:,} random orders of its pieces put its first and last third as far apart as the true order does. G is the
squared distance between the two thirds minus its mean over the random orders.</p>
<p>{pct(t1['plain'])} of the parts move in the plain measure and {pct(t1['local'])} in the local one;
{pct(t1['both'])} move in both. If the order of the pieces carried nothing, about 5% would (with {r['n']:,} parts,
between {pct(0.05 - chance)} and {pct(0.05 + chance)} in 95 cases of 100). The share rises with the length of the
part. That does not show that long parts change more: a part of many pieces gives the test more to work with,
which is why G is compared inside bands of length in the tests below. In {pct(r['thin'])} of the parts one fifth of
the play or more held fewer than {Q.LOCAL_MIN_WORDS} words of other parts, and the whole play was used in its
place.</p>

<h3>{head}Test 2. Shakespeare against the other dramatists</h3>
{table(["Measure", "Parts in Shakespeare's plays", "Plays", "Other parts", "Mean centred G: his parts minus the others", "Mean of the shuffles", "p", "Against the shuffles"], rows_label(r["t2"], True), num=(1, 2, 3, 4, 5, 6))}
<p class="muted">Centred G: G minus the mean G of the parts in the same band of length. The label &ldquo;a play
by Shakespeare&rdquo; was moved among whole plays inside decades of first performance {N_SHUFFLE:,} times; p is
two-sided, on the distance from the mean of the shuffles.</p>
<p><b>Reading by the rule: {r['t2_read']}.</b> {T2_SENTENCE[r['t2_read']]}</p>
{near(r["t2"])}

<h3>{head}Test 3. Tragedy against comedy</h3>
{table(["Measure", "Parts in tragedies", "Tragedies", "Parts in comedies", "Mean centred G: tragedies minus comedies", "Mean of the shuffles", "p", "Against the shuffles"], rows_label(r["t3"], False), num=(1, 2, 3, 4, 5, 6))}
<p><b>Reading by the rule: {r['t3_read']}.</b> {T3_SENTENCE[r['t3_read']]}</p>
{near(r["t3"])}

<h3>{head}Test 4. The characters that the readings name</h3>
{table(["Part", "Named as", "Source", "Pieces", "G: plain", "p of the part", "Share of its band with a smaller G", "G: local", "p of the part", "Share of its band"], rows4, num=(3, 4, 5, 6, 7, 8, 9))}
<div class="fig">{fig}</div>
<p class="muted">The share of the measured parts of the same band of length that have a smaller G (plain
measure). The parts named as changing are drawn in the accent colour. A part at 0.50 moves as much as the middle
part of its band.</p>
{t4_text}

<h3>{head}Test 5. The largest part of each play</h3>
{table(["Measure", "Largest parts of Shakespeare's plays", "Plays", "Largest parts of other plays", "Mean centred G: his minus the others", "Mean of the shuffles", "p", "Against the shuffles"], rows_label(r["t5"], True), num=(1, 2, 3, 4, 5, 6))}
<p><b>Reading by the rule: {r['t5_read']}.</b> Only the part with the most words in each play is counted here
({lead_n['n']} parts of Shakespeare's plays against {lead_n['n_other']} of other plays).</p>
{near(r["t5"])}

<h3>{head}By dramatist and by decade</h3>
{table(["Dramatist", "Parts", "Plays", "Parts that move", "Mean centred G: plain", "Local"], rows_au, num=(1, 2, 3, 4, 5))}
<p class="muted">Dramatists with at least {MIN_AUTHOR} measured parts, in the order of the plain measure. A play by
two dramatists counts for both. {r['no_author']} of the {r['n']:,} parts are in plays for which the site names no
dramatist; they are in no row. Described, not tested: among {len(au)} dramatists some will stand at the top and
some at the bottom by chance.</p>
<p>{esc(au[0][0])} stands highest ({au[0][1]} parts, {pct(au[0][3])} of them move) and {esc(au[-1][0])} lowest
({au[-1][1]} parts, {pct(au[-1][3])}). {'Shakespeare is ' + str(rank) + ' of ' + str(len(au)) + ' in this order.' if rank else ''}</p>
{table(["Decade of first performance", "Parts", "Parts that move", "Mean centred G: plain", "Local"], rows_dec, num=(1, 2, 3, 4))}
<p class="muted">Decades with at least 20 measured parts. {r['undated']} parts are in texts without a year of first
performance.</p>"""
        return out

    # ---------------- the texts with a wrong catalogue record (not fixed in advance)
    def without_wrong(r):
        T = r["T"]
        keep = ~T.TCP.isin(wrong).values
        tc = T.gc.isin(["Tragedy", "Comedy"]).values
        return dict(n=int((~keep).sum()), t2=label_test(T.Gc, T.shak, T, keep), t3=label_test(T.Gc, (T.gc == "Tragedy").values, T, tc & keep))

    main_fam = Mo if Mo is not None else W
    clean = without_wrong(main_fam)
    assert not any(SHAKESPEARE in a for a in main_fam["T"].authors[main_fam["T"].TCP.isin(wrong)])
    shak_no_genre = int((main_fam["T"].shak & main_fam["T"].gc.isna()).sum())
    shak_trag = int((main_fam["T"].shak & (main_fam["T"].gc == "Tragedy")).sum())

    # ---------------- two texts not wholly in English; speeches without a speech prefix
    # (not fixed in advance; note 3 of the header). Made for the representation that the page
    # reads its tests from: the site's space when the piece vectors exist, word frequencies now.
    other, PX = Q.other_language(), Q.prefix_check()
    Tm = main_fam["T"]
    dm = 4 if Mo is not None else 1
    in_other = Tm.TCP.isin(list(other["texts"])).values
    in_parts = Tm.character_id.isin(PX["parts"]).values
    in_texts = Tm.TCP.isin(PX["texts"]).values
    v_all = tests_without(main_fam, np.zeros(len(Tm), dtype=bool))
    assert all(abs(v_all[k_][i]["diff"] - main_fam[k_][i]["diff"]) < 1e-9 and v_all[k_][i]["p"] == main_fam[k_][i]["p"]
               for k_ in ("t2", "t3") for i in (0, 1))                  # with nothing dropped: the fixed tests again
    v_other, v_parts, v_texts = (tests_without(main_fam, m_) for m_ in (in_other, in_parts, in_texts))
    cnt = lambda k_: count[k_] if k_ < len(count) else f"{k_:,}"
    VHEAD = ["", "Parts", "Test 2, plain measure: Shakespeare minus the others", "p", "Test 2, local measure", "p",
             "Reading of test 2", "Test 3, plain measure: tragedies minus comedies", "p", "Test 3, local measure", "p",
             "Reading of test 3"]

    def vrow(label, v):
        cells = [label, f"{v['n']:,}"]
        for key in ("t2", "t3"):
            for x in v[key]:
                cells += [sg(x["diff"], dm), pv(x["p"])]
            cells.append(v[key + "_read"])
        return cells

    def long_note(variants):
        bits = [f"{tname}, {mname} measure, {lab}: {pv(x['p_long'])}"
                for lab, v in variants for key, tname in (("t2", "test 2"), ("t3", "test 3"))
                for x, mname in zip(v[key], ("plain", "local")) if x.get("p_long") is not None]
        return (f" Where a p lies between {NEAR[0]:.2f} and {NEAR[1]:.2f}, {N_LONG:,} shuffles with another seed give: "
                f"{'; '.join(bits)}." if bits else "")

    def reads_sentence(tname, key, variants):
        rs = [v[key + "_read"] for _, v in variants]
        if len(set(rs)) == 1:
            return f"{tname} reads &ldquo;{rs[0]}&rdquo; in {'both rows' if len(rs) == 2 else 'all ' + count[len(rs)] + ' rows'}."
        return f"{tname} reads " + join([f"&ldquo;{r_}&rdquo; {lab}" for (lab, _), r_ in zip(variants, rs)]) + "."

    # the two texts
    hf, ped = Tm[Tm.TCP == "A11911"], Tm[Tm.TCP == "A09214"]
    wp_w, low = Q.word_pieces(), np.asarray(other["low"])
    lat_first = all(bool(low[wp_w.rows(int(r_))].any()) and bool((np.sort(low[wp_w.rows(int(r_))])[::-1] == low[wp_w.rows(int(r_))]).all())
                    for r_ in hf.row)
    high = int((hf.pct >= 0.75).sum())
    SENECA = "Seneca, Lucius Annaeus"
    is_sen = np.array([SENECA in a for a in Tm.authors])
    sen_all, sen_rest = Tm[is_sen], Tm[is_sen & (Tm.TCP != "A11911").values]
    au_rows = main_fam["authors"]
    sen_line = ""
    if SENECA in [a for a, *_ in au_rows] and len(hf) and len(sen_rest):
        top_other = max(x[4] for x in au_rows if x[0] != SENECA)
        m_all, m_rest = float(sen_all.Gc.mean()), float(sen_rest.Gc.mean())
        place = (" The row stands highest in the table with them and without them." if min(m_all, m_rest) > top_other else
                 " With them the row stands highest in the table; without them it does not." if m_all > top_other else "")
        sen_line = (f" {count[len(hf)].capitalize()} of the {len(sen_all)} parts in the row of Seneca in the table of dramatists are "
                    f"parts of this text. With them the mean centred G of the row is {sg(m_all, dm)}; without them it is "
                    f"{sg(m_rest, dm)} ({len(sen_rest)} parts).{place}")
    var_o = [("with all parts", v_all), ("without the two texts", v_other)]
    lang_line = ((f"In each measured part of <i>Hercules Furens</i> the pieces in Latin stand before the pieces in English, so "
                  f"the first third of the part and the last differ in language. ") if lat_first and len(hf) else "") + (
                 f"In the plain measure {'all ' + count[len(hf)] if high == len(hf) else count[high] + ' of the ' + count[len(hf)]} "
                 f"have a larger G than three quarters of the parts of their band." if len(hf) else "") + (
                 " For these parts the measure registers the change of language and not a change in the character."
                 if lat_first and len(hf) and high * 2 >= len(hf) else "")
    other_html = f"""
<h3>Two texts that are not wholly in English {nf}</h3>
<p>Two texts of the corpus hold Latin: <i>Pedantius</i> is a Latin comedy, and the text of <i>Hercules Furens</i>
(1561) prints Seneca's Latin with the English translation. They were found after the tests of this page had been
run (<a href="rq35-drift-or-reversal.html">RQ35</a>, part 4, gives the rule that finds them). {cnt(int(in_other.sum())).capitalize()} of their
parts are measured here: {cnt(len(ped))} of <i>Pedantius</i> and {cnt(len(hf))} of <i>Hercules Furens</i>. {lang_line}{sen_line}</p>
{table(VHEAD, [vrow("All parts (the tests as fixed)", v_all), vrow(f"Without the {int(in_other.sum())} measured parts of the two texts", v_other)], num=(1, 2, 3, 4, 5, 7, 8, 9, 10))}
<p class="muted">The means of the bands of length are taken again without the parts left out.{long_note(var_o)}</p>
<p>{reads_sentence("Test 2", "t2", var_o)} {reads_sentence("Test 3", "t3", var_o)} The tests of the rule keep these parts,
because they are clustered parts of the site.</p>"""

    # the speeches without a speech prefix
    held_x, lacks_x = PX["held"], PX["lacks"]
    texts_m = sorted(set(Tm.TCP[in_texts]))
    D_x = PX["D"].set_index("text")
    conc = (D_x.words_heading_names_another + D_x.words_in_no_part_heading_names_a_part) / D_x.words_of_the_text
    small = int((conc.loc[texts_m] < 0.01).sum())

    def genre_means(mask):
        k_ = Tm[mask]
        tr, co = k_[k_.gc == "Tragedy"], k_[k_.gc == "Comedy"]
        return float(tr.Gc.mean()), len(tr), float(co.Gc.mean()), len(co)

    g_in, g_out = genre_means(in_texts), genre_means(~in_texts)
    nm_x = main_fam["named"]
    touched = [c for c in nm_x.character_id if c in PX["parts"]]
    keep_n = ~nm_x.character_id.isin(PX["parts"]).values
    is_ch = (nm_x.named == "changer").values
    t4_wo = (named_test(nm_x.pct.values[keep_n], is_ch[keep_n])
             if is_ch[keep_n].sum() >= 2 and (~is_ch[keep_n]).sum() >= 2 else None)

    def what_of(c):
        h_, l_ = int(held_x.get(c, 0)), int(lacks_x.get(c, 0))
        bits = ([f"holds {h_:,} words of other parts"] if h_ else []) + ([f"lacks {l_:,} {'' if h_ else 'words '}of its own"] if l_ else [])
        return f"{fix(C.short(t, c))} (the stored part {' and '.join(bits)})"

    var_p = [("with all parts", v_all), ("without the parts", v_parts), ("without the texts", v_texts)]
    named_line = ""
    if touched:
        kinds_t = set(nm_x.named[~keep_n])
        as_ = (", all named as unchanged" if kinds_t == {"unchanged"} else ", all named as changing" if kinds_t == {"changer"} else "")
        named_line = (f"<p><b>The named parts of test 4.</b> {count[len(touched)].capitalize()} of the {len(nm_x)} named parts hold such a "
                      f"speech or lack one{as_}: {join([what_of(c) for c in touched])}. The values of these parts describe stored "
                      f"texts that are not wholly theirs.")
        t4m = main_fam["t4"]
        if t4_wo is not None and t4m is not None:
            same4 = (t4_wo[1] < 0.05) == (t4m[0][1] < 0.05)
            named_line += (f" Without them the difference between the two lists is {sg(t4_wo[0], 2)} (p = {pv(t4_wo[1])}) in the "
                           f"plain measure; with them it is {sg(t4m[0][0], 2)} (p = {pv(t4m[0][1])}). "
                           + (f"The lists are {'borne out' if t4m[0][1] < 0.05 else 'not borne out'} either way."
                              if same4 else "The reading of test 4 changes."))
        named_line += "</p>"
    d_in, d_out = g_in[0] - g_in[2], g_out[0] - g_out[2]
    wider = d_in > d_out > 0
    cmp_line = ("The difference between tragedy and comedy is larger in the texts that have such a speech than in the others."
                if wider else
                "The difference between tragedy and comedy is smaller in the texts that have such a speech than in the others."
                if d_out > d_in > 0 else "")
    changed = [key for key in ("t2", "t3") if len({v[key + "_read"] for _, v in var_p}) > 1]
    cannot = ("Whether the two groups of texts differ because of the speeches in the wrong place or because of the kind of "
              "text these are, this check cannot say. The reading that changes should be taken as resting in part on the "
              "texts that have such a speech." if changed else "")
    prefix_html = f"""
<h3>Speeches without a speech prefix {nf}</h3>
{Q.prefix_note()}
<p><b>What it means for the tests of this page.</b> {int(in_parts.sum())} of the {len(Tm):,} measured parts hold such a
speech of another part or lack one of their own. {int(in_texts.sum())} measured parts are in the {len(texts_m)} texts that
have such a speech. That is the wider circle, and it matters for the local measure, which reads what the other
parts of a play say at the same points: a speech stored under the wrong part touches the local measure of every
part of that play. Tests 2 and 3 were made again without the parts, and again without the texts.</p>
{table(VHEAD, [vrow("All parts (the tests as fixed)", v_all),
               vrow(f"Without the {int(in_parts.sum())} measured parts that hold or lack such a speech", v_parts),
               vrow(f"Without every text that has such a speech ({int(in_texts.sum())} measured parts)", v_texts)], num=(1, 2, 3, 4, 5, 7, 8, 9, 10))}
<p class="muted">The means of the bands of length are taken again without the parts left out.{long_note(var_p)}</p>
<p>{reads_sentence("Test 2", "t2", var_p)} {reads_sentence("Test 3", "t3", var_p)} To leave out the texts is a severe step:
it removes {pct(in_texts.mean(), 0)} of the measured parts, and in {small} of the {len(texts_m)} texts the speeches concerned
hold less than 1% of the words. In the texts that have such a speech, the parts in tragedies have a mean centred G
of {sg(g_in[0], dm)} ({g_in[1]} parts) and the parts in comedies of {sg(g_in[2], dm)} ({g_in[3]} parts), a difference of
{sg(d_in, dm)}; in the other texts the two means are {sg(g_out[0], dm)} ({g_out[1]} parts) and {sg(g_out[2], dm)} ({g_out[3]} parts),
a difference of {sg(d_out, dm)}. The means are centred as in the test as fixed. {cmp_line} {cannot}</p>
{named_line}"""
    stored_bits = []
    for tname, key in (("test 2", "t2"), ("test 3", "t3")):
        a_, b_, c_ = (v[key + "_read"] for _, v in var_p)
        if b_ != a_:
            stored_bits.append(f"without the parts that hold or lack such a speech, {tname} reads &ldquo;{b_}&rdquo; "
                               f"(p = {pv(v_parts[key][0]['p'])} in the plain measure)")
        if c_ != a_:
            stored_bits.append(f"without every text that has such a speech, {tname} reads &ldquo;{c_}&rdquo; "
                               f"(p = {pv(v_texts[key][0]['p'])} in the plain measure)")
    if not stored_bits:
        stored_tail = "Tests 2 and 3 read the same without the parts and without the texts concerned."
    elif all(b_.startswith("without every text") for b_ in stored_bits):
        stored_tail = "Tests 2 and 3 read the same without the parts concerned; " + join(stored_bits) + "."
    else:
        stored_tail = join(stored_bits) + "."
        stored_tail = stored_tail[0].upper() + stored_tail[1:]
    stored_line = "The project's table stores some speeches under the wrong part or under none (part 4). " + stored_tail
    if not trial and Mo is None:
        assert (int(in_other.sum()), len(ped), len(hf), high, lat_first) == (10, 4, 6, 6, True)
        assert (len(sen_all), len(sen_rest)) == (26, 20) and "stands highest in the table with them and without them" in sen_line
        assert (int(in_parts.sum()), int(in_texts.sum()), len(texts_m), small) == (282, 634, 113, 33)
        assert [v["t2_read"] for v in (v_all, v_other, v_parts, v_texts)] == ["not supported"] * 4
        assert [v["t3_read"] for v in (v_all, v_other, v_parts, v_texts)] == ["supported", "supported", "supported", "not supported"]
        assert v_parts["t3"][0]["p"] < 0.01 and v_parts["t3"][1]["p"] < 0.05
        assert 0.05 < v_texts["t3"][0]["p"] < 0.15 and v_texts["t3"][1]["p"] > 0.3 and v_texts["t3"][0]["diff"] > 0
        assert min(x["p"] for v in (v_other, v_parts, v_texts) for x in v["t2"]) > 0.5
        assert wider and d_in > d_out + 10 and changed == ["t3"]
        assert [C.short(t, c) for c in touched] == ["Mosca", "Volpone", "Face", "Mammon"] and set(nm_x.named[~keep_n]) == {"unchanged"}
        assert (int(held_x.get("A04632.6::VOLPONE", 0)), int(lacks_x.get("A04632.6::VOLPONE", 0))) == (852, 484)
        assert (int(lacks_x.get("A04636::FACE", 0)), int(lacks_x.get("A04636::MAMMON", 0))) == (129, 224)
        assert t4_wo[1] > 0.05 and main_fam["t4"][0][1] > 0.05 and t4_wo[0] > 0
        assert stored_line.endswith("without every text that has such a speech, test 3 reads &ldquo;not supported&rdquo; "
                                    f"(p = {pv(v_texts['t3'][0]['p'])} in the plain measure).")

    # ---------------- what a movement in word frequencies is made of (not fixed in advance)
    forms_html = ""
    if not trial:
        wp = Q.word_pieces()
        Z = Q.word_vectors(wp)
        nmw = W["named"].sort_values(["named", "pct"], ascending=[True, False])
        rows_f = []
        for x in nmw[nmw.p <= 0.05].itertuples():
            a, b = forms_that_change(wp, Z, int(x.row))
            rows_f.append([who(x.character_id), "changing" if x.named == "changer" else "unchanged", x.n, "; ".join(a), "; ".join(b)])
        lear = forms_that_change(wp, Z, int(nmw[nmw.character_id == "A11978::LEAR"].row.iloc[0]))
        oliv = forms_that_change(wp, Z, int(nmw[nmw.character_id == "A11954.13::OLIVIA"].row.iloc[0]))
        assert any(s_.startswith("<i>our</i> (17.8 to 0.0)") for s_ in lear[0])
        one = lambda cid: nmw[nmw.character_id == cid].iloc[0]
        assert all(0.84 <= one(c).pct <= 0.90 for c in ("A11978::LEAR", "A07018::EDWARD II", "A11966::FALSTAFF", "A14872::DUCHESS"))
        assert one("A11954.32::HAMLET").p <= 0.05 and 0.40 < one("A11954.32::HAMLET").pct < 0.50
        assert all(0.40 < one(c).pct < 0.56 for c in ("A11954.31::MACBETH", "A11954.31::LADY MACBETH")) and one("A11974::FALSTAFF").pct < 0.25
        assert all(one(c).pct < 0.20 for c in ("A04632.6::VOLPONE", "A04636::FACE"))
        assert all(one(c).p <= 0.05 for c in ("A04632.6::MOSCA", "A04636::MAMMON", "A11954.13::OLIVIA", "A11954.13::VIOLA", "A11954.13::SIR TOBY"))
        assert {x.character_id for x in nmw[(nmw.named == "unchanged") & (nmw.p <= 0.05)].itertuples()} == {
            "A04632.6::MOSCA", "A04636::MAMMON", "A11954.13::OLIVIA", "A11954.13::VIOLA", "A11954.13::SIR TOBY"}
        assert any(s_.startswith("<i>you</i> (49.0 to 13.4)") for s_ in oliv[0]) and any(s_.startswith("<i>thee</i> (1.3 to 13.8)") for s_ in oliv[1])
        forms_html = f"""
<h3>What a movement in word frequencies is made of {nf}</h3>
{table(["Part", "Named as", "Pieces", "More frequent in the first third (per 1,000 words: first third to last third)", "More frequent in the last third"], rows_f, num=(2,))}
<p class="muted">The named parts that move by the test of each part (plain measure, word frequencies). For each,
the four word forms whose frequency falls most and the four whose frequency rises most between the first and the
last third of the part, by the scale on which the measure counts them. This table was added after the tests had
been run, to show what the measure responds to.</p>
<p>The table shows what kind of change the word frequencies register. Lear says <i>our</i> 17.8 times in 1,000
words in the first third of his part and not once in the last third: the king who speaks of himself in the plural
is gone, and <i>eyes</i>, <i>see</i>, <i>am</i> and <i>man</i> take its place. Olivia addresses others as
<i>you</i> in her first third (49.0 in 1,000 words) and as <i>thee</i> in her last (13.8 against 1.3). These are
changes in a part's situation and in the persons it addresses. Some of them are what a critic would call
development and some are not, and the measure cannot tell the two apart.</p>"""

    # ---------------- the files
    def movement_rows(r, rep, d):
        T = r["T"]
        return pd.DataFrame(dict(
            representation=rep, character_id=T.character_id, title=T.title, pieces=T.n, band=[Q.BAND_NAMES[b] for b in T.band],
            M=T.M.round(d), floor=T.floor.round(d), G=T.G.round(d), p=T.p.round(4), G_local=T.Gl.round(d), p_local=T.pl.round(4),
            share_of_band_with_smaller_G=T.pct.round(3), share_of_band_local=T.pctl.round(3),
            named=T.named.replace({"changer": "changing"})))

    frames = ([movement_rows(Mo, "site's space", 6)] if Mo is not None else []) + [movement_rows(W, "word frequencies", 3)]
    pd.concat(frames).to_csv(OUT / "rq34_movement.csv", index=False, lineterminator="\n")

    # ---------------- the first runs, on the table as first joined
    w1, w2, w3, w4 = W["t1"], W["t2"], W["t3"], W["t4"]
    F = R["first"]
    first_html = ""
    if F is not None:
        f2, f3, f5 = F["t2"], F["t3"], F["t5"]
        assert F["t1"] == w1 and F["t4"] == w4 and F["n"] == W["n"]
        assert F["t2_read"] == W["t2_read"] == "not supported" and F["t5_read"] == W["t5_read"] == "not supported"
        assert (F["t3_read"], W["t3_read"]) == ("in part", "supported")
        assert f3[0]["p"] < 0.01 and 0.05 <= f3[1]["p"] < 0.06 and 0.04 < f3[1]["p_long"] < 0.05
        assert (F["undated"], W["undated"]) == (171, 151)
        assert (f3[0]["n"], f3[0]["plays"], f3[0]["n_other"]) == (510, 101, 990)
        assert (w3[0]["n"], w3[0]["plays"], w3[0]["n_other"]) == (519, 102, 998)
        first_html = Q.first_runs_note(
            f"These first runs used word frequencies. Tests 1 and 4 use no catalogue record and are the same on both tables. Tests 2, 3 and 5 use the decade of "
            f"first performance, and test 3 the genre. On the table as first joined, {F['undated']} of the measured parts "
            f"had no year of first performance ({W['undated']} now), and test 3 compared {f3[0]['n']} parts in "
            f"{f3[0]['plays']} tragedies with {f3[0]['n_other']} parts in comedies ({w3[0]['n']} in {w3[0]['plays']} with "
            f"{w3[0]['n_other']} now). Tests 2 and 5 read &ldquo;not supported&rdquo; on both tables (test 2: p = "
            f"{pv(f2[0]['p'])} and {pv(f2[1]['p'])} then, {pv(w2[0]['p'])} and {pv(w2[1]['p'])} now). <b>The reading of "
            f"test 3 differs.</b> On the table as first joined the local measure gave p = {pv(f3[1]['p'])}, just above "
            f"the line, and the reading by the rule was &ldquo;in part&rdquo;. On the corrected records it gives p = "
            f"{pv(w3[1]['p'])}, just below the line, and the reading is &ldquo;supported&rdquo;. With {N_LONG:,} shuffles "
            f"the two values are {pv(f3[1]['p_long'])} and {pv(w3[1]['p_long'])}. The two tables therefore differ less "
            f"than the two readings suggest: on both, parts in tragedies move more than parts in comedies in the plain "
            f"measure (p = {pv(f3[0]['p'])} then, {pv(w3[0]['p'])} now), and in the local measure the difference stands "
            f"near the line.")

    # ---------------- sentences that depend on the state of the piece vectors
    nmw = W["named"]
    n_ch, n_un = int((nmw.named == "changer").sum()), int((nmw.named == "unchanged").sum())
    words_line = (
        f"With the frequencies of the 200 commonest word forms in place of the model's vectors, {pct(w1['plain'])} of the "
        f"{W['n']:,} parts measured differ between their first and their last third by more than random orders of their "
        f"pieces would give (5% is expected by chance), and {pct(w1['local'])} do so when what the other parts of the play "
        f"say at the same points is taken out. Parts in Shakespeare's plays do not move more than parts in other plays "
        f"(p = {pv(w2[0]['p'])} and {pv(w2[1]['p'])}). Parts in tragedies move more than parts in comedies "
        f"(p = {pv(w3[0]['p'])}); once the change of the whole play is taken out, the difference stands near the line "
        f"(p = {pv(w3[1]['p'])}). "
        f"The {count[n_ch]} characters that Bradbrook, Doran and Bloom name as changing lie higher than the "
        f"{count[n_un]} they name as unchanged, but the difference is not clear of chance (p = {pv(w4[0][1])})."
    ) if not trial else "The word frequencies on this trial page are made up."
    if not trial:
        assert W["t2_read"] == "not supported" and W["t3_read"] == "supported" and w4[0][1] >= 0.05 and w4[0][0] > 0
        assert w3[0]["p"] < 0.01 and NEAR[0] <= w3[1]["p"] < 0.05 and NEAR[0] <= w3[1]["p_long"] < 0.05
        assert min(w2[0]["p"], w2[1]["p"]) > 0.5
    rating = R["rating"]
    if Mo is None:
        state_line = ("The run that makes them is prepared and should take about ten minutes on the project's server"
                      if file is None else "A file of piece vectors exists but cannot be used (part 1)")
        finding = (
            f"The register asks whether a character's speech moves through the site's space between the start and the "
            f"end of its part. That cannot be tested yet: the site has one vector for each part, and the question needs "
            f"vectors for pieces of a part. {state_line}; until then the rating is &ldquo;not yet testable&rdquo;. Three things "
            f"were found without the model. (1) The project's table stores the text of a part speech prefix by speech "
            f"prefix, not in the order of the play. The stored text is in the order of the play for {o['all_in']:,} of the "
            f"{o['all_n']:,} parts, and for {o['in_order']} of the {o['n']:,} parts long enough to be measured here. "
            f"Hamlet's stored text, and the &ldquo;Full speech&rdquo; on his character page, ends with &ldquo;Mother, "
            f"mother, mother.&rdquo;, which he says a little past the middle of the play. This study puts every part back "
            f"in the order of the play before it measures anything. (2) {words_line} These figures describe the commonest "
            f"words. They are not the site's space and they do not rate the question. (3) {stored_line}")
        verdict_text = (
            "By the rule fixed in advance: the question is about the site's space, and "
            + ("no vector for a piece of a part exists yet. " if file is None else f"the file of piece vectors cannot be used ({esc(file['void'])}). ")
            + "The tests made with word frequencies are reported beside the rating and cannot set it. When the piece "
              "vectors have been made and pass their check, the script sets the rating by the rule of part 3: strong if "
              "the measure tells the named characters apart and test 2 comes out the same in the site's space, in the "
              "local measure and in two checks; promising or weak otherwise.")
    else:
        m1, m2, m3, m4 = Mo["t1"], Mo["t2"], Mo["t3"], Mo["t4"]
        valid, stable = R["valid"], R["stable"]
        finding = (
            f"In the site's space, {pct(m1['plain'])} of the {Mo['n']:,} parts measured differ between their first and "
            f"their last third by more than random orders of their pieces would give (5% is expected by chance), and "
            f"{pct(m1['local'])} do so when what the other parts of the play say at the same points is taken out. "
            f"Shakespeare against the other dramatists: {Mo['t2_read']} (p = {pv(m2[0]['p'])} in the plain measure, "
            f"{pv(m2[1]['p'])} in the local one). {T2_SENTENCE[Mo['t2_read']]} Tragedy against comedy: {Mo['t3_read']} "
            f"(p = {pv(m3[0]['p'])} and {pv(m3[1]['p'])}). The characters that Bradbrook, Doran and Bloom name as "
            f"changing {'move more than' if m4 and m4[0][1] < 0.05 else 'are not told apart from'} those they name as "
            f"unchanged (p = {pv(m4[0][1]) if m4 else 'not measured'}). The text of a part is stored speech prefix by "
            f"speech prefix and not in the order of the play ({o['all_in']:,} of {o['all_n']:,} parts are in order); "
            f"every part was put back in the order of the play before it was cut into pieces. {stored_line}")
        why = ("the measure tells the named characters apart" if valid else "the measure does not tell the named characters apart")
        why += (" and test 2 comes out the same in the site's space, in the local measure and in both checks" if stable
                else " and test 2 does not come out the same in the site's space, the local measure and both checks")
        verdict_text = (f"By the rule fixed in advance: {why} ({join(R['states'])}). "
                        + ("A measure that does not tell the named characters apart cannot show that there is no difference."
                           if not valid else ""))

    # ---------------- part 4
    order_html = f"""
<h3>The order of the stored text</h3>
<p>Stage 01 of the pipeline builds the text of a part from the speeches printed under each form of its speech
prefix: first all the speeches under one form, then all those under the next, in the order of the column
<code>raw_names</code>. Inside one form the speeches follow the play. Across forms they do not. A part printed
under a single form is therefore in the order of the play, and most long parts are not.</p>
{table(["", "Parts", "Stored text is in the order of the play", "Share"], [
    ["All parts of the table", f"{o['all_n']:,}", f"{o['all_in']:,}", pct(o['all_in'] / o['all_n'])],
    ["Parts of 1,000 words or more", f"{o['long']:,}", f"{o['long_in']:,}", pct(o['long_in'] / o['long'])],
    ["Clustered parts of six pieces or more (the parts measured here)", f"{o['n']:,}", f"{o['in_order']:,}", pct(o['in_order'] / o['n'])],
], num=(1, 2, 3))}
<p class="muted">Counted by <code>playorder.py</code>, which reads the place of every speech from the TEI files
and pairs the words of the stored text with them. Joined again prefix by prefix, the speeches read from the files
give the output of stage 01 exactly, for all 557 texts.</p>
<p>In the other {o['all_n'] - o['all_in']:,} parts the stored text falls into {o['runs']:,} stretches that stand in
another order than in the play. For the parts measured here, the last third of the stored text holds on average
{pct(o['kept'])} of words that belong to the last third of the part in the order of the play (a quarter of the
parts are below {pct(o['kept_q'][0], 0)}, a quarter above {pct(o['kept_q'][1], 0)}). A comparison of the beginning
and the end of a part made on the stored text would therefore compare something else.</p>
<p><b>An example.</b> Hamlet's speeches are printed under {count[o['ham_forms']]} forms of his prefix
({esc(o['ham_raw'].replace(' | ', ' · '))}). His stored text begins &ldquo;A little more then kin, and less
then kind.&rdquo;, runs to &ldquo;The rest is silence.&rdquo;, and then goes on with the speeches printed under
the other forms. Its last words are &ldquo;Mother, mother, mother.&rdquo;, printed under &ldquo;Ham.
within.&rdquo;; he says them at {o['ham_place_last']:.2f} of the way through the play. Put back in the order of
the play, the text is {o['ham_runs']} stretches of the stored text and ends with &ldquo;The rest is
silence.&rdquo;</p>
<p><b>What this means for the site.</b> Two things use the stored order. The site's vector of a part is the mean
of the vectors of windows of 1,024 tokens, and stage 03 cut those windows from the stored text. A window can
therefore hold speeches from different points of the play; since the vector of the part is a mean over all its
windows, the effect on it is expected to be small, and the run of the piece vectors will measure it. And the
character pages print the &ldquo;Full speech&rdquo; of a part in the stored order (part 2). Nothing in the data
or on those pages was changed for this study. The order of every part is written to
<a href="play_order.csv">play_order.csv</a>, so that any other study can use it.</p>"""
    if Mo is not None:
        ck = R["checks"]
        rows_ck = [["The site's space, plain measure", f"{Mo['n']:,}", pct(m1["plain"]), sg(m2[0]["diff"], 4), pv(m2[0]["p"]), WHERE[state(m2[0])],
                    sg(m3[0]["diff"], 4), pv(m3[0]["p"])],
                   ["The site's space, local measure", f"{Mo['n']:,}", pct(m1["local"]), sg(m2[1]["diff"], 4), pv(m2[1]["p"]), WHERE[state(m2[1])],
                    sg(m3[1]["diff"], 4), pv(m3[1]["p"])]]
        for c in ck:
            rows_ck.append([c["name"].capitalize(), f"{c['n']:,}", pct(c["moves"]), sg(c["t2"]["diff"], 4), pv(c["t2"]["p"]), WHERE[state(c["t2"])],
                            sg(c["t3"]["diff"], 4), pv(c["t3"]["p"])])
        checks_html = f"""
<h3>The checks</h3>
{table(["Representation", "Parts", "Parts that move", "Test 2: Shakespeare minus the others", "p", "Against the shuffles", "Test 3: tragedies minus comedies", "p"], rows_ck, num=(1, 2, 3, 4, 6, 7))}
<p class="muted">The rating uses the first four rows (the site's space, the local measure, pieces of twice the
size, the unadjusted vectors): test 2 is stable if it lies in the same place against its shuffles in all four.
Here: {join(R['states'])}. The windows of 1,024 tokens are reported and do not enter the rating.</p>
<p>The two kinds of piece agree as follows: for the {R['agree'][0]:,} parts measured with both, the rank
correlation between G in the site's space and G in word frequencies is {R['agree'][1]:.2f}.</p>"""
        results = (f"<p>The tests were made twice: in the site's space, which the question is about, and with word "
                   f"frequencies, which were the only measure before the piece vectors existed.</p>"
                   + fam_html(Mo, True, "The site's space. ") + checks_html + fam_html(W, False, "Word frequencies. "))
    else:
        results = ("<p>The tests below were made with word frequencies, the only representation of a piece that exists "
                   "now. Each piece of 200 words is described by how often it uses each of the 200 commonest word forms "
                   "of the corpus. This is another measure than the site's (RQ31 found that word frequencies and the "
                   "site's vectors find different neighbours for a part), so the tables show what can be said now and "
                   "do not answer the register's question.</p>" + fam_html(W, False, ""))
    Q.published("rq31-representing-character", "word frequencies")

    cw = clean
    body = f"""
{Q.trial_note()}<div class="finding"><b>Finding.</b> {finding}</div>

<h2>1. Question and claim</h2>
<p>RQ34 (status OPEN): {q(REGISTER)}</p>
<p><b>The readings.</b> The register takes the question from three books, quoted in part 6. Bradbrook says that
characters in Elizabethan tragedy do not develop, that they are reversed in one stroke, and that Shakespeare is
the exception. Doran holds that static characters belong mainly to comedy and developing ones mainly to tragedy,
and names successes of both kinds. Bloom sets Jonson's characters, who do not change, against Falstaff and
Hamlet, who do. Between them the three name characters that change and characters that do not, so the test has
predictions fixed by others.</p>
<p><b>Claim tested:</b> the speech of a part differs between its beginning and its end by more than chance, and
this is rarer outside Shakespeare. <b>Counts for it:</b> more parts move than chance gives; parts in
Shakespeare's plays move more than parts in other plays, also when the change of the whole play is taken out;
the characters named as changing move more than those named as unchanged. <b>Counts against it:</b> no more
parts move than chance gives; no difference for Shakespeare; the named lists are not told apart.</p>
<p><b>What a movement of speech is, and what it is not.</b> The critics write about the development of a
character: a person who is changed by what happens to him or her. The measure sees speech only. It asks whether
the last third of a part differs from the first third by more than the order of its pieces would explain. A
character can develop without such a difference, and speech can differ for other reasons: another person
addressed, another kind of scene, prose in place of verse. The study measures a change of speech and does not
claim to measure development.</p>
{Q.file_note(file)}
<p><b>What had been seen before the rules were fixed.</b> The numbers of parts and pieces by length, counted with
a stand-in for the model's way of cutting text. The order of the stored text (part 4). The pages of the three
readings. No movement of any part had been computed in any representation. The code was tried on made-up
vectors only; while those were in use the word frequencies were replaced by made-up numbers as well. The rules
were committed to the repository (commit {Q.RULES_COMMIT}) before the first test on the real texts.</p>
{first_html}

<h2>2. Route through the site</h2>
<p><b>Character pages.</b> A character page prints the whole part under the heading &ldquo;Full speech&rdquo;.
That text follows the stored order, not the order of the play.
<a href="../characters/{C.s7.slugify('A11954.32::HAMLET')}.html">Hamlet's page</a> begins with &ldquo;A little
more then kin, and less then kind.&rdquo; and ends with &ldquo;Come, for England. Mother, mother, mother.&rdquo;;
&ldquo;The rest is silence.&rdquo; stands earlier on the page. A reader cannot take the beginning and the end of
a long part from the top and the bottom of its page.</p>
<p><b>The <a href="../interactive_clusters__archetype.html">Map</a> and the
<a href="../cluster_evidence.html">cluster pages</a></b> show one point for each part. This study follows the course of the {main_fam['n']:,} clustered
parts of six pieces or more.</p>
<p><b>Files of this study:</b> <a href="play_order.csv">play_order.csv</a> (for each of the {o['all_n']:,} parts:
the number of its words, the stretches of its stored text in the order of the play, and a checksum of the
ordered text); <a href="rq34_movement.csv">rq34_movement.csv</a> (one row for each measured part in each representation: its number of
pieces, its movement, the floor from random orders, G and p in the plain and in the local measure, and its place
in its band of length).</p>

<h2>3. Case selection rule</h2>
<p>All of this part was fixed before any test was run (the header of the script, commit {Q.RULES_COMMIT}).</p>
<p><b>Pieces.</b> The embedded text of a part (names masked), in the order of the play, is cut into pieces: 256
tokens for the model, which is about 200 words, and 200 words for the word frequencies. A last piece under a
quarter of that size joins the piece before it. <b>Parts measured:</b> the site's clustered parts of at least
{MIN_PIECES} pieces.</p>
<p><b>Movement of a part.</b> M is the squared distance between the mean of its first third of pieces and the
mean of its last third (a third is the whole number of pieces in a third of the part; the pieces between are not
used). The <i>floor</i> is the mean of M over {N_ORDERS:,} random orders of the same pieces. G = M minus the
floor: the movement beyond what the order of the pieces gives by chance. The part <i>moves</i> if at most 5% of
the random orders, the true order counted among them, give an M as large as the true one.</p>
<p><b>Two measures.</b> <i>Plain:</i> as just defined. <i>Local:</i> from the difference between the first and the
last third, the same difference in what the other parts of the play say at those points is taken away (each
piece is paired with the speech of the other parts in its fifth of the play). A change that the whole play makes,
such as a last act of laments, is removed in this way. The floor of the local measure comes from random orders
made in every part of the play at once.</p>
<p><b>Length.</b> G is compared inside four bands of length: {join(Q.BAND_NAMES)}. Centred G is G minus the mean
G of the parts in the same band.</p>
<p><b>The tests.</b> <i>Test 1:</i> the share of parts that move. <i>Test 2:</i> mean centred G of the parts in
Shakespeare's {n_shak_plays} plays (the plays with his name among the authors that the site gives) minus that of
all other parts; the label is moved among whole plays inside decades of first performance {N_SHUFFLE:,} times.
The reading is &ldquo;supported&rdquo; if the difference lies above the shuffles with p below 0.05 in the plain
and in the local measure, &ldquo;in part&rdquo; if only in the plain one, &ldquo;the reverse&rdquo; if it lies
below them in the plain one, and otherwise &ldquo;not supported&rdquo;. <i>Test 3:</i> the same for parts in
tragedies against parts in comedies (Doran, p. 256). <i>Test 4:</i> the characters that the readings name.
Changing: Lear, Macbeth and Lady Macbeth (Bradbrook, p. 61), the Duchess of Malfi (Bradbrook, p. 62; Doran,
p. 257), Edward II (Doran, p. 257), Falstaff in both parts of <i>Henry IV</i> and Hamlet (Bloom, p. 281).
Unchanged: Volpone (Bloom; Doran), Mosca, Face, Sir Epicure Mammon, Ursula and Busy (Doran, p. 257), and the
parts of <i>Twelfth Night</i> that are long enough (Doran, p. 257). Beatrice-Joanna, whom Bradbrook and Doran
name, is not in the corpus. For each part: the share of the measured parts of its band that have a smaller G.
The statistic is the mean share of the changing list minus that of the unchanged list; the two labels are dealt
again among the named parts {N_DEAL:,} times (one-sided p). The lists are &ldquo;borne out&rdquo; if p is below
0.05 in the plain measure. <i>Test 5:</i> test 2 for the largest part of each play only.</p>
<p><b>Checks, for the model's pieces:</b> tests 2 and 3 with pieces of twice the size, with the unadjusted
vectors, and with windows of 1,024 tokens.</p>
<p><b>Rating.</b> Only the site's space can rate the question. &ldquo;Not yet testable&rdquo; while the piece
vectors do not exist or fail their check. Then: the measure is <i>valid</i> if test 4 is borne out in the site's
space, and test 2 is <i>stable</i> if its difference lies in the same place against its shuffles in the site's
space, in the local measure and in the first two checks. Strong if valid and stable. Promising if valid but not
stable, or if not valid but the difference of test 2 lies on the same side with p below 0.05 in all four. Weak
otherwise: a measure that does not tell the named characters apart cannot show that there is no difference.</p>

<h2>4. Results {tag('new')}</h2>
{order_html}
{results}

<h3>Without the texts whose catalogue record is still wrong {nf}</h3>
<p>The check of the catalogue records made for <a href="rq31-representing-character.html">RQ31</a>
(<a href="record_check.csv">record_check.csv</a>) found {count[len(wrong)]} texts whose record is still wrong in some
part: four carry the role list and the plot of an unrelated entry, and four have a role list that does not fit
their speakers. They were recorded and not corrected, and their other fields were not checked. {cw['n']} of the
measured parts are in those texts; none of the texts is credited to Shakespeare. Without them, test 2 gives a
difference of {sg(cw['t2']['diff'], 4 if Mo is not None else 1)} (p = {pv(cw['t2']['p'])}) and test 3 a difference of
{sg(cw['t3']['diff'], 4 if Mo is not None else 1)} (p = {pv(cw['t3']['p'])}), both in the plain measure.</p>
{other_html}
{prefix_html}

<h2>5. Characters</h2>
<p>The named characters are listed in test 4 of part 4, each with a link to its page. {'Read as single parts with word frequencies: Lear, Edward II, Falstaff in <i>1 Henry IV</i> and the Duchess of Malfi are among the parts of their length that move most (shares of 0.84 to 0.90), which is what Bradbrook, Doran and Bloom say of them. Hamlet moves by the test of his own part, but no more than the middle part of his band; Macbeth and Lady Macbeth are near the middle, and Falstaff in <i>2 Henry IV</i> is low. Of the characters named as unchanged, Volpone and Face are low, as Bloom and Doran say; Mosca, Sir Epicure Mammon, Olivia, Viola and Sir Toby move by the test of their own parts.' if not trial else ''}
{('The stored text of ' + join([fix(C.short(t, c)) for c in touched]) + ' holds speeches of other parts or lacks speeches of its own (part 4). ') if touched else ''}A value for one part is unstable, and these readings of single parts are not tests.</p>
{forms_html}

<h2>6. Criticism</h2>
<blockquote>{BRAD_61}<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (1935), p. 61</cite></blockquote>
<blockquote>{BRAD_61_62}<cite>Bradbrook, pp. 61&ndash;62</cite></blockquote>
<p>Bradbrook makes two statements that can be tested apart. Outside Shakespeare, development is very rare: that
is test 2, and her named exceptions are in test 4. Where characters do change, they are reversed in one stroke:
that is the subject of <a href="rq35-drift-or-reversal.html">RQ35</a>.</p>
<blockquote>{DORAN_256}<cite>Madeleine Doran, <i>Endeavors of Art</i> (1954), p. 256</cite></blockquote>
<blockquote>{DORAN_257}<cite>Doran, p. 257</cite></blockquote>
<p>Doran's first sentence is test 3. Her second passage gives most of the list of unchanged characters, and it
says something that the measure must be read against: Jonson's comic characters are unchanged in character, but
their &ldquo;resources of character and of language are gradually called into play&rdquo;. A character of that
kind may well speak differently at the end of a play than at the beginning. A measure of speech can therefore
find movement in a part that Doran calls unchanged, and that would not contradict her.</p>
<blockquote>{BLOOM_281}<cite>Harold Bloom, <i>Shakespeare: The Invention of the Human</i> (1998), p. 281</cite></blockquote>
<p>Bloom's sentence gives one unchanged character, Volpone, and two that change, Falstaff and Hamlet.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@. The order of every part: <a href="play_order.csv">play_order.csv</a>. The
movement of every measured part: <a href="rq34_movement.csv">rq34_movement.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> {'Not settled. The register asks about the site&rsquo;s space, and that test waits for the piece vectors. With word frequencies, many parts differ between their beginning and their end by more than chance; that much is clear. Whether this is rarer outside Shakespeare is not shown: his parts do not move more than others, but the measure also fails to tell the characters named as changing from those named as unchanged, so it cannot be relied on to find a difference if there is one.' if Mo is None else esc(T2_SENTENCE[Mo['t2_read']]) + ' The rating in part 9 says how far this can be relied on.'}</p>
<p><b>Speech changes for reasons that are not development.</b> A part speaks to other persons at the end of a play
than at the beginning, about other matters, and in other kinds of scene. The table of word forms in part 5
shows this: the forms that change are pronouns of address, the royal plural, words for the matter in hand.
The local measure removes what the whole play does at the same points, but not what the situation of one part
does to its speech.</p>
<p><b>Tragedy and comedy.</b> The two named lists differ in more than change. The characters named as changing
are in tragedies and histories; those named as unchanged are in comedies by Jonson and in <i>Twelfth Night</i>.
A test 4 that was borne out would therefore not separate &ldquo;changing&rdquo; from &ldquo;tragic&rdquo;. Test 3
compares the two genres directly.</p>
<p><b>Length.</b> Longer parts move more often by the test of each part, because the test has more pieces. The
comparisons between groups use G centred inside bands of length. Inside the highest band parts still differ
much in length, and no finer control was applied.</p>
<p><b>Genre and date of Shakespeare's Folio texts.</b> Seven texts of the First Folio have no catalogue record
in the project's table and so no genre, among them <i>Hamlet</i> and <i>Othello</i>. {shak_no_genre} of the
{int(main_fam['T'].shak.sum())} measured parts in Shakespeare's plays are in plays without a genre and are left out of
test 3; {shak_trag} are counted as parts in tragedies.</p>
<p><b>Plays without a dramatist on the site.</b> {C.author_gap_note("They count among the plays not by Shakespeare in tests 2 and 5, which is right for all of them, and they are in no row of the table of dramatists.")}</p>
<p><b>The order of the text.</b> Every measure here is made on the text put back in the order of the play. The
pairing of the stored words with the speeches of the TEI files is exact for the parts whose words did not have to
be moved and nearly exact for the others; <code>playorder.py</code> reports how many words it pairs.</p>
<p><b>The stored text.</b> {stored_line} The texts concerned are those printed without a speech prefix at the
head of a scene, and those in which speeches stand outside the speech elements of the file; part 4 gives the
figures and says what the check can and cannot show.</p>
<p><b>What was not tested.</b> Whether the movement found is a change of the character and not of its situation.
{'Movement in the site&rsquo;s space also remains untested.' if Mo is None else ''}
Parts shorter than six pieces, which are most parts of the corpus.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: the {main_fam['n']:,} clustered parts of six pieces or more in the primary comparison; the named characters are taken from the three readings, with pages"),
    ("Tests fixed before they were run", f"Yes: tests 1 to 5, the checks and the rating rule were committed (commit {Q.RULES_COMMIT}) before any test was run on the real texts. The additions are marked"),
    ("Result clear of chance", (f"With word frequencies: test 1, yes ({pct(w1['plain'])} of parts move against 5% by chance); test 2, no difference (p = {pv(w2[0]['p'])}); test 3, p = {pv(w3[0]['p'])} in the plain measure and {pv(w3[1]['p'])} in the local one; test 4, p = {pv(w4[0][1])}" if not trial else "Made-up numbers") + ("" if Mo is None else f". In the site's space: test 2, p = {pv(m2[0]['p'])}; test 4, p = {pv(m4[0][1]) if m4 else 'not measured'}")),
    ("Stable across clustering runs", "No test uses the clusters"),
    ("The same in both spaces", "Not yet known: the site's space cannot be tested until the piece vectors exist" if Mo is None else f"Test 2 against its shuffles in the site's space, the local measure, pieces of twice the size and the unadjusted vectors: {join(R['states'])}"),
    ("Engages named criticism", "Yes: Bradbrook, Doran and Bloom, quoted with pages; the characters they name are test 4"),
    ("Sources checked", "The three books read again on the page on 8 December 2026 (Doran, p. 257, on the image of the page). The register read again"),
], (rating, verdict_text))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq34_change_within_a_play.py</code> (with <code>common.py</code>,
<code>pieces.py</code> and <code>playorder.py</code>). About two minutes with word frequencies. It reads the TEI
files, both tables of speeches and <a href="play_order.csv">play_order.csv</a>, and writes nothing to the data
folder.</li>
<li>Order of the text: <code>code/case_studies/playorder.py</code> writes <a href="play_order.csv">play_order.csv</a>
(first 16 characters of its SHA-256 checksum: <code>{Q.order_file_sha()}</code>) and checks the counts given in
part 4.</li>
<li>Piece vectors: <code>{Q.EMBED_SCRIPT}</code>, on the machine that made the site's embeddings. Its header
says what it reads and writes. The same file serves RQ35, RQ36 and RQ37.</li>
<li>Criticism: M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (Cambridge: Cambridge
University Press, 1935; reprint of 1966), pp. 61&ndash;62. Madeleine Doran, <i>Endeavors of Art: A Study of Form
in Elizabethan Drama</i> (Madison: University of Wisconsin Press, 1954), pp. 256&ndash;257. Harold Bloom,
<i>Shakespeare: The Invention of the Human</i> (New York: Riverhead Books, 1998), p. 281.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ34, read on 8 December 2026.</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    n_fig = part4.count('<div class="fig">')
    in_words = lambda k_: count[k_] if k_ < len(count) else str(k_)
    body = body.replace("@TAB@", in_words(part4.count("<table"))).replace("@FIG@", "one figure" if n_fig == 1 else f"{in_words(n_fig)} figures")
    if trial:
        C.OUT_DIR = OUT
    C.page(SLUG, "Do characters change in the course of a play, and is change rare outside Shakespeare?", "RQ34", body, "RQ34")
    return locals()


if __name__ == "__main__":
    main()
