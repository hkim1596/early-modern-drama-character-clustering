"""Pieces of parts: a part's speeches in the order of the play, cut into runs of about 200
words, with the place of every piece in the play and its vector. Shared by the case studies
on change within a play (RQ34 to RQ37).

Two kinds of piece are handled in the same way.
  word pieces    runs of 200 words of the play-ordered embedded text (a last run under 50 words
                 joins the run before it). Their vector is the frequency of the 200 commonest
                 word forms of the corpus (the list of case study RQ31), each on the scale of
                 the clustered parts. They need no model and exist now.
  model pieces   runs of 256 tokens of the same text (about 200 words), cut with the rule of
                 stage 03 and embedded with the model of the site by rq34_piece_embed.py. They
                 are read from data/rq34_piece_embeddings.npz when that file exists.

The place of a piece in the play is the mean place of its words; the place of a word is the
middle of its speech, counted in words of the whole text, from 0 (start) to 1 (end).

Spaces for model pieces
  unadjusted     the vectors as embedded (unit length).
  site           each piece minus the mean of the other parts of its play (the vector that
                 stage 04 subtracts from the part itself), put to unit length, the three length
                 directions of stage 04 removed, unit length again. The directions are found on
                 the parts as stage 04 finds them, and the module asserts that they give the
                 site's space for the parts.
For model pieces and for word pieces alike, a second measure of movement ("local", see
local_movement_all) sets the movement of a part against what the other parts of its play say at
the same points of the play, so that a change of the whole play is not counted as a change of
one character. For word pieces "site" is the frequency vector itself (subtracting the same
vector from every piece of a part does not change a distance inside the part).

The module writes nothing to data/.
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
import playorder as P

PIECE_FILE = C.config.DATA_DIR / "rq34_piece_embeddings.npz"
WORDS, FIFTHS, N_FORMS = 200, 5, 200
LOCAL_MIN_WORDS = 400                   # words of other parts that a fifth of the play must hold
BANDS = ((6, 8), (9, 12), (13, 20), (21, 10 ** 6))
BAND_NAMES = ("6 to 8 pieces", "9 to 12", "13 to 20", "21 or more")
TOKEN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")          # a word form, as in RQ31

_MEM: dict = {}


# ----------------------------------------------------------------------
# The play-ordered text of every part
# ----------------------------------------------------------------------
def ordered():
    """dict(texts, places, tcp): for every row of the table, the embedded text in the order of
    the play (a list of words), the place of every word in the play, and the text id."""
    if "ordered" in _MEM:
        return _MEM["ordered"]
    t, _, _ = C.load()
    docs, _ = P.read_tables()
    assert (docs.character_id.values == t.character_id.values).all()
    L = P.layout_all()
    sps = L[None]
    order = P.read_order_file()
    assert [o[0] for o in order] == docs.character_id.tolist()
    words, places = [], []
    for r, (_, runs, want) in zip(docs.itertuples(), order):
        lay = L[r.character_id]
        txt = P.ordered_text(r.speech_text_embedding, lay)
        assert P.checksum(txt) == want, f"{r.character_id}: the order file does not belong to this text"
        words.append(txt.split())
        places.append(P.word_place(lay, sps[r.TCP]))
        assert len(words[-1]) == len(places[-1])
    _MEM["ordered"] = dict(words=words, places=places, tcp=docs.TCP.values, speeches=sps, layout=L)
    return _MEM["ordered"]


def order_file_sha() -> str:
    return hashlib.sha256(P.ORDER_FILE.read_bytes()).hexdigest()[:16]


# ----------------------------------------------------------------------
# Cutting
# ----------------------------------------------------------------------
def cut_words(n: int, size: int = WORDS):
    """[(first word, last word + 1)] of the runs of `size` words of a text of n words; a last
    run shorter than a quarter of the size joins the run before it (the rule of stage 03)."""
    starts = list(range(0, n, size))
    if len(starts) > 1 and n - starts[-1] < size // 4:
        starts.pop()
    return [(s, starts[i + 1] if i + 1 < len(starts) else n) for i, s in enumerate(starts)]


class Pieces:
    """Pieces of every part that is two pieces or longer, in the order of the table and, inside
    a part, in the order of the play.
      owner   row of the table        a, b    first word and last word + 1 in the ordered text
      seq     number inside the part  n       number of pieces of the part
      place   place in the play       fifth   words of the piece in each fifth of the play
    """

    def __init__(self, owner, a, b, kind):
        o = ordered()
        self.kind = kind
        self.owner = np.asarray(owner, dtype=np.int64)
        self.a, self.b = np.asarray(a, dtype=np.int64), np.asarray(b, dtype=np.int64)
        assert (np.diff(self.owner) >= 0).all()
        n_of = np.bincount(self.owner, minlength=len(o["words"]))
        self.n = n_of[self.owner]
        first = np.concatenate([[0], np.cumsum(n_of)[:-1]])
        self.first = first                                   # first piece of every row
        self.n_of = n_of
        self.seq = np.arange(len(self.owner)) - first[self.owner]
        self.place = np.zeros(len(self.owner))
        self.fifth = np.zeros((len(self.owner), FIFTHS))
        for i, (r, x, y) in enumerate(zip(self.owner, self.a, self.b)):
            pl = o["places"][r][x:y]
            self.place[i] = pl.mean()
            self.fifth[i] = np.bincount(np.minimum((pl * FIFTHS).astype(int), FIFTHS - 1), minlength=FIFTHS)

    def rows(self, r: int) -> slice:
        return slice(self.first[r], self.first[r] + self.n_of[r])

    def text(self, i: int) -> str:
        return " ".join(ordered()["words"][self.owner[i]][self.a[i]:self.b[i]])


def word_pieces() -> Pieces:
    if "wp" not in _MEM:
        o = ordered()
        owner, a, b = [], [], []
        for r, w in enumerate(o["words"]):
            c = cut_words(len(w))
            if len(c) < 2:
                continue
            for x, y in c:
                owner.append(r)
                a.append(x)
                b.append(y)
        _MEM["wp"] = Pieces(owner, a, b, "words")
    return _MEM["wp"]


# ----------------------------------------------------------------------
# Word-frequency vectors
# ----------------------------------------------------------------------
def forms():
    """The 200 most frequent word forms of the corpus, as case study RQ31 lists them (counted
    in the text with names, lower-cased)."""
    if "forms" not in _MEM:
        docs, _ = P.read_tables()
        low = collections.Counter()
        for txt in docs.speech_text:
            low.update(w.lower() for w in TOKEN.findall(txt))
        ranked = [w for w, c in sorted(low.items(), key=lambda kv: (-kv[1], kv[0]))]
        _MEM["forms"] = ranked[:N_FORMS]
    return _MEM["forms"]


def _shares(word_lists):
    col = {w: j for j, w in enumerate(forms())}
    M = np.zeros((len(word_lists), N_FORMS))
    for i, ws in enumerate(word_lists):
        toks = [w.lower() for w in TOKEN.findall(" ".join(ws))]
        if not toks:
            continue
        for w, c in collections.Counter(toks).items():
            j = col.get(w)
            if j is not None:
                M[i, j] = c
        M[i] /= len(toks)
    return M


def word_vectors(pc: Pieces) -> np.ndarray:
    """The share of each piece's words taken by each of the 200 forms, each form on the scale
    (mean and spread) of the clustered parts."""
    if made_up():
        # Trying the code: made-up numbers stand in for the frequencies as well, so that no
        # result on the real texts is seen before the rules of a study are fixed.
        return np.random.default_rng(1).standard_normal((len(pc.owner), N_FORMS)).astype(np.float32)
    o = ordered()
    t, _, _ = C.load()
    if "scale" not in _MEM:
        S = _shares([o["words"][r] for r in np.flatnonzero(t.clustered.values)])
        _MEM["scale"] = (S.mean(0), S.std(0))
    mu, sd = _MEM["scale"]
    M = _shares([o["words"][r][x:y] for r, x, y in zip(pc.owner, pc.a, pc.b)])
    return ((M - mu) / sd).astype(np.float32)


# ----------------------------------------------------------------------
# Model pieces
# ----------------------------------------------------------------------
def piece_path():
    """The file of piece vectors. RQ34_PIECES names another file (used to try the code on
    made-up vectors); the scripts then write their pages to a scratch folder."""
    p = os.environ.get("RQ34_PIECES")
    return Path(p) if p else PIECE_FILE


def made_up() -> bool:
    return bool(os.environ.get("RQ34_PIECES"))


def _word_starts(words):
    """Character at which every word of a single-spaced text begins."""
    L = np.fromiter((len(w) for w in words), dtype=np.int64, count=len(words))
    return np.concatenate([[0], np.cumsum(L + 1)[:-1]])


def load_model_pieces():
    """None if the file of piece vectors does not exist. Otherwise dict(pieces, vec, windows,
    wvec, settings, void): the pieces of 256 tokens and the windows of 1,024 tokens with their
    unit vectors. void is a sentence if the file must not be used (the check of the run failed
    or the file belongs to other texts), else None."""
    if "mp" in _MEM:
        return _MEM["mp"]
    path = piece_path()
    if not path.exists():
        _MEM["mp"] = None
        return None
    o = ordered()
    t, sp, _ = C.load()
    z = np.load(path, allow_pickle=False)
    settings = json.loads(str(z["settings"]))
    void = None
    if list(z["ids"]) != t.character_id.tolist():
        void = "the file lists other parts than the table"
    elif settings.get("order_file_sha256") != order_file_sha() and not made_up():
        void = "the file was made with another order file"
    out = dict(settings=settings, path=path)
    starts = [None] * len(o["words"])

    def as_pieces(prefix, kind):
        owner, f, l_ = z[prefix + "_owner"], z[prefix + "_first"], z[prefix + "_last"]
        a, b = np.zeros(len(owner), dtype=np.int64), np.zeros(len(owner), dtype=np.int64)
        for i, (r, x, y) in enumerate(zip(owner, f, l_)):
            if starts[r] is None:
                starts[r] = _word_starts(o["words"][r])
            # a word belongs to the piece that holds its first character
            a[i] = np.searchsorted(starts[r], x, side="left")
            b[i] = np.searchsorted(starts[r], y, side="left")
        # the cuts fall on token boundaries, so two pieces can share a word: give it to the first
        for i in range(1, len(owner)):
            if owner[i] == owner[i - 1]:
                a[i] = b[i - 1]
        assert (b > a).all(), "an empty piece"
        v = z[prefix + "_vec"].astype(np.float32)
        v /= np.clip(np.linalg.norm(v, axis=1, keepdims=True), 1e-12, None)
        return Pieces(owner, a, b, kind), v, z[prefix + "_tokens"].astype(np.int64)

    out["pieces"], out["vec"], out["tokens"] = as_pieces("p", "pieces of 256 tokens")
    out["windows"], out["wvec"], out["wtokens"] = as_pieces("w", "windows of 1,024 tokens")
    # every piece covers its part: the words of a part are the words of its pieces
    pc = out["pieces"]
    for r in np.flatnonzero(pc.n_of):
        s = pc.rows(r)
        assert pc.a[s][0] == 0 and pc.b[s][-1] == len(o["words"][r]) and (pc.a[s][1:] == pc.b[s][:-1]).all()
    # the check of the run, made again here
    wn = out["windows"]
    moved = np.array([not o["layout"][c]["in_order"] for c in t.character_id])
    pooled = np.zeros_like(sp["raw"], dtype=np.float64)
    np.add.at(pooled, wn.owner, out["wvec"].astype(np.float64) * np.maximum(out["wtokens"], 1)[:, None])
    has = wn.n_of > 0
    cos = (C.c4.l2(pooled[has].astype(np.float32)) * sp["raw"][has]).sum(1)
    same = ~moved[has]
    share = float((cos[same] >= 0.99).mean()) if same.any() else 0.0
    out["check"] = dict(parts=int(same.sum()), share=share, mean=float(cos[same].mean()), lowest=float(cos[same].min()),
                        moved_parts=int((~same).sum()), moved_mean=float(cos[~same].mean()),
                        moved_lowest=float(cos[~same].min()))
    if void is None and share < 0.95 and not made_up():
        void = (f"the check of the run fails: the mean of the windows gives the stored vector (cosine at least 0.99) "
                f"for {100 * share:.1f}% of the {int(same.sum())} parts checked, and the rule asks for 95%")
    out["void"] = void
    _MEM["mp"] = out
    return out


# ----------------------------------------------------------------------
# Spaces
# ----------------------------------------------------------------------
def length_directions():
    """(loo, W): for every part the mean of the other parts of its play (zero for a play of
    one part), and the three length directions of stage 04, found as deflate_length() finds
    them. Asserted: applying them to the parts gives the site's space."""
    if "dirs" in _MEM:
        return _MEM["dirs"]
    t, sp, _ = C.load()
    raw, plays, logw = sp["raw"], C._CACHE["plays"], C._CACHE["logw"]
    loo = np.zeros_like(raw)
    for p in pd.unique(plays):
        idx = np.where(plays == p)[0]
        if len(idx) > 1:
            loo[idx] = (raw[idx].sum(0)[None, :] - raw[idx]) / (len(idx) - 1)
    X = C.c4.l2(raw - loo)
    y = (logw - logw.mean()).astype(np.float32)
    W = []
    for _ in range(C.config.LENGTH_DEFLATE_ROUNDS):
        Xc = X - X.mean(0)
        w = np.linalg.lstsq(Xc.T @ Xc + 10.0 * np.eye(X.shape[1], dtype=np.float32), Xc.T @ y, rcond=None)[0]
        w /= np.linalg.norm(w)
        W.append(w.astype(np.float32))
        X = X - np.outer(X @ w, w)
    assert np.abs(C.c4.l2(X) - sp["adj"]).max() < 1e-4, "the length directions do not give the site's space"
    _MEM["dirs"] = (loo, np.vstack(W))
    return _MEM["dirs"]


def _finish(X):
    """Unit length, the three length directions removed in turn, unit length."""
    _, W = length_directions()
    X = C.c4.l2(X)
    for w in W:
        X = X - np.outer(X @ w, w)
    return C.c4.l2(X)


def site_space(vec, owner):
    """Model pieces in the site's space."""
    loo, _ = length_directions()
    return _finish(vec - loo[owner])


def one_piece_parts(pc: Pieces):
    """(rows, fifth): the parts that are one piece long and the number of their words in each
    fifth of the play. In the site's space their vector is the vector of the part."""
    o = ordered()
    rows = np.flatnonzero(pc.n_of == 0)
    fifth = np.zeros((len(rows), FIFTHS))
    for i, r in enumerate(rows):
        fifth[i] = np.bincount(np.minimum((o["places"][r] * FIFTHS).astype(int), FIFTHS - 1), minlength=FIFTHS)
    return rows, fifth


def whole_part_word_vectors(rows):
    """Word-frequency vectors of whole parts (for the parts that are one piece long)."""
    o = ordered()
    pc = Pieces.__new__(Pieces)
    pc.owner = np.asarray(rows, dtype=np.int64)
    pc.a = np.zeros(len(rows), dtype=np.int64)
    pc.b = np.array([len(o["words"][r]) for r in rows], dtype=np.int64)
    return word_vectors(pc)


def local_movement_all(pc: Pieces, X: np.ndarray, rows, singles=None, n_shuffle=1000, seed=34) -> pd.DataFrame:
    """Movement of a part measured against what the other parts of its play say at the same
    points of the play.

    For a part with first third A and last third C of its pieces, the plain movement vector is
    mean(A) - mean(C). Here the same difference in the other parts' speech at those points is
    subtracted from it: every piece is paired with the mean of the other parts' pieces in its
    fifth of the play. A piece of another part counts in each fifth with the number of its
    words that stand there, and the piece in hand takes the fifths in the shares of its own
    words. A fifth in which the other parts have under 400 words is replaced by the whole
    play. M is the squared length of the result.

    The floor cannot come from random orders of the part alone, because the means of the other
    parts are themselves uncertain, more so in a play with few other speakers. So the random
    orders are made in every part of the play at once (the vectors of each part are dealt
    again among its own places) and M is computed again each time. G = M - floor and p are
    then read as for the plain movement.

    singles = (rows, fifth, vectors) adds the parts that are one piece long to the other
    parts. Everything is linear in the vectors, so the work is done on the table of inner
    products of the pieces of a play."""
    o = ordered()
    play_id = pd.factorize(o["tcp"])[0]
    rows = np.asarray(rows, dtype=np.int64)
    n_x = len(pc.owner)
    owner, fifth, V = pc.owner, pc.fifth, X.astype(np.float64)
    if singles is not None:
        owner = np.concatenate([owner, singles[0]])
        fifth = np.vstack([fifth, singles[1]])
        V = np.vstack([V, singles[2].astype(np.float64)])
    play_of_piece = play_id[owner]
    order = np.argsort(play_of_piece, kind="stable")
    bounds = np.searchsorted(play_of_piece[order], np.arange(play_id.max() + 2))
    out = []
    for p in np.unique(play_id[rows]):
        idx = order[bounds[p]:bounds[p + 1]]
        own = owner[idx]
        F = fifth[idx]
        gram = V[idx] @ V[idx].T
        blocks = [np.flatnonzero(own == r) for r in np.unique(own)]
        for r in rows[play_id[rows] == p]:
            mine = np.flatnonzero((own == r) & (idx < n_x))          # in the order of the play
            n = len(mine)
            k = n // 3
            base = np.zeros(n)
            base[:k], base[n - k:] = 1.0 / k, -1.0 / k
            c = np.zeros(len(idx))
            c[mine] = base
            other = own != r
            W = F[other].sum(0)
            if W.sum() > 0:
                thin = W < LOCAL_MIN_WORDS
                weight = np.where(thin[None, :], F[other].sum(1, keepdims=True) / W.sum(),
                                  F[other] / np.maximum(W, 1e-9)[None, :])       # other pieces x fifths
                share = F[mine] / F[mine].sum(1, keepdims=True)
                c[other] = -(base @ share) @ weight.T
            M = float(c @ gram @ c)
            rng = np.random.default_rng([seed, int(r), 1])
            Cm = np.zeros((n_shuffle, len(idx)))
            for blk in blocks:
                if len(blk) == 1:
                    Cm[:, blk[0]] = c[blk[0]]
                else:
                    Cm[:, blk] = rng.permuted(np.tile(c[blk], (n_shuffle, 1)), axis=1)
            null = ((Cm @ gram) * Cm).sum(1)
            out.append(dict(row=int(r), M=M, floor=float(null.mean()), G=float(M - null.mean()),
                            p=float((1 + (null >= M - 1e-12).sum()) / (1 + n_shuffle)),
                            others=float(W.sum()), thin=int((W < LOCAL_MIN_WORDS).sum())))
    return pd.DataFrame(out).set_index("row").loc[rows]


def clusters_of(X):
    """The site's cluster whose centre is nearest (highest cosine) to every row of X."""
    _, sp, _ = C.load()
    return (X @ sp["centroids"].T).argmax(1)


# ----------------------------------------------------------------------
# Measures on the pieces of one part
# ----------------------------------------------------------------------
def band_of(n):
    n = np.asarray(n)
    out = np.full(n.shape, -1)
    for k, (lo, hi) in enumerate(BANDS):
        out[(n >= lo) & (n <= hi)] = k
    return out


def movement(X: np.ndarray, n_shuffle: int, rng) -> dict:
    """Movement of one part between its beginning and its end. X: its pieces in the order of the
    play. Returns M (squared distance between the mean of the first third and the mean of the
    last third of the pieces; a third is the whole number of pieces in n / 3), floor (the mean
    of the same quantity over random orders of the pieces), G = M - floor, p (the share of
    random orders with a quantity at least M, counting the true order as one of them) and var
    (the mean squared distance of a piece from the mean of the part, with n - 1 below)."""
    n = len(X)
    k = n // 3
    X = X.astype(np.float64)
    gram = X @ X.T
    base = np.zeros(n)
    base[:k], base[n - k:] = 1.0, -1.0                       # first third minus last third
    M = float(base @ gram @ base) / (k * k)
    S = rng.permuted(np.tile(base, (n_shuffle, 1)), axis=1)
    null = ((S @ gram) * S).sum(1) / (k * k)
    mean = X.mean(0)
    return dict(M=M, floor=float(null.mean()), G=float(M - null.mean()),
                p=float((1 + (null >= M - 1e-12).sum()) / (1 + n_shuffle)),
                var=float(((X - mean) ** 2).sum() / (n - 1)), n=n, k=k)


def movement_all(pc: Pieces, X: np.ndarray, rows, n_shuffle=1000, seed=34) -> pd.DataFrame:
    """movement() for the rows of the table given; one random stream per part, so that the
    result for a part does not depend on which other parts are measured."""
    out = []
    for r in rows:
        rng = np.random.default_rng([seed, int(r)])
        d = movement(X[pc.rows(r)], n_shuffle, rng)
        d["row"] = int(r)
        out.append(d)
    return pd.DataFrame(out).set_index("row")


def spread_all(pc: Pieces, X: np.ndarray, rows, clusters=None) -> pd.DataFrame:
    """How far the pieces of a part lie from one another, for the rows of the table given.
      n   number of pieces
      V   spread: the mean squared distance of a piece from the mean of the part (n - 1 below).
          The mean squared distance between two pieces of the part is exactly 2 V.
      J   the mean squared distance between neighbouring pieces, divided by 2 V. Over random
          orders of the pieces its mean is exactly 1; below 1, neighbouring pieces are more
          alike than pieces far apart.
    With the cluster of every piece (clusters):
      S   the chance that two pieces of the part lie in different clusters
      A   the share of neighbouring pieces that lie in different clusters. Over random orders
          of the pieces its mean is exactly S.
      O   A - S: below 0, the part stays in a cluster for a run of pieces and then leaves it
      kinds, switches   the number of clusters the pieces lie in, and of changes of cluster
                        between neighbouring pieces."""
    out = []
    for r in rows:
        s = pc.rows(r)
        x = X[s].astype(np.float64)
        n = len(x)
        V = float(((x - x.mean(0)) ** 2).sum() / (n - 1))
        d = dict(row=int(r), n=n, V=V, J=float(((x[1:] - x[:-1]) ** 2).sum(1).mean() / max(2 * V, 1e-300)))
        if clusters is not None:
            c = np.asarray(clusters[s])
            cnt = np.bincount(c)
            d["S"] = float(1 - (cnt * (cnt - 1)).sum() / (n * (n - 1)))
            d["switches"] = int((c[1:] != c[:-1]).sum())
            d["A"] = d["switches"] / (n - 1)
            d["O"] = d["A"] - d["S"]
            d["kinds"] = int((cnt > 0).sum())
        out.append(d)
    return pd.DataFrame(out).set_index("row")


def dealt_spread(pc: Pieces, rows, n_deal=20, seed=36) -> pd.DataFrame:
    """For word pieces. V: the spread of each part given (as spread_all computes it). dealt: the
    mean V over n_deal trials in which the words of the part are dealt at random among its
    pieces, the sizes of the pieces kept. excess = V - dealt.

    A piece of 200 words gives only a rough count of the commonest forms, so two pieces of
    the same part differ a good deal by counting alone, and by how much depends on which
    forms the part uses. `dealt` is that share of the spread; `excess` is what the order of
    the words in the part adds to it."""
    o = ordered()
    col = {w: j for j, w in enumerate(forms())}
    word_vectors(pc)                                         # makes the scale
    mu, sd = _MEM["scale"]
    out = []
    for r in rows:
        words = o["words"][r]
        s = pc.rows(r)
        a, b = pc.a[s], pc.b[s]
        n = len(a)
        tok_word, tok_form = [], []
        for i, w in enumerate(words):
            for tk in TOKEN.findall(w):
                tok_word.append(i)
                tok_form.append(col.get(tk.lower(), -1))
        tok_word, tok_form = np.array(tok_word), np.array(tok_form)
        ok = tok_form >= 0
        place = np.repeat(np.arange(n), b - a)               # piece of every word position

        def spread(piece_of_word):
            pt = piece_of_word[tok_word]
            M = np.zeros((n, N_FORMS))
            np.add.at(M, (pt[ok], tok_form[ok]), 1)
            X = (M / np.maximum(np.bincount(pt, minlength=n), 1)[:, None] - mu) / sd
            return float(((X - X.mean(0)) ** 2).sum() / (n - 1))

        rng = np.random.default_rng([seed, int(r)])
        dealt = float(np.mean([spread(place[rng.permutation(len(words))]) for _ in range(n_deal)]))
        v = spread(place)
        out.append(dict(row=int(r), V=v, dealt=dealt, excess=v - dealt))
    return pd.DataFrame(out).set_index("row")


def distance_from_play() -> np.ndarray:
    """For every part: the length of the difference between its vector (unit length) and the
    mean of the other parts of its play, before the site puts that difference to unit length.
    A part with a small distance differs little from the rest of its play; in the site's space
    the directions of its pieces are then spread more widely whatever it says."""
    _, sp, _ = C.load()
    loo, _ = length_directions()
    return np.linalg.norm(sp["raw"] - loo, axis=1)


def centre_in_cells(T: pd.DataFrame, measures, fifths=5) -> pd.DataFrame:
    """Adds, for every measure m, m + "c" (m minus its mean over the parts of the same band of
    length) and m + "d" (m minus its mean over the parts of the same band and the same fifth
    of distance from the play; the fifths are cut inside each band). T needs the columns band
    and D."""
    T["fifth"] = T.groupby("band")["D"].transform(lambda x: np.minimum((x.rank(method="first") - 1) * fifths // len(x), fifths - 1)).astype(int)
    for m in measures:
        T[m + "c"] = T[m] - T.groupby("band")[m].transform("mean")
        T[m + "d"] = T[m] - T.groupby(["band", "fifth"])[m].transform("mean")
    return T


def own_cluster_share(pc: Pieces, clusters, rows) -> dict:
    """Can a piece be given a cluster at all? share: the share of the pieces of the parts given
    that fall in the site's cluster of their own part. chance: the share expected if the
    clusters of the pieces had nothing to do with the parts (the sum over clusters of: share of
    pieces that fall in it, times share of pieces whose part is in it). ok: share is at least
    twice chance."""
    t, _, _ = C.load()
    own = np.concatenate([np.full(pc.n_of[x], t.cluster.values[x]) for x in rows]).astype(int)
    got = np.concatenate([np.asarray(clusters[pc.rows(x)]) for x in rows]).astype(int)
    k = int(max(own.max(), got.max())) + 1
    a, b = np.bincount(own, minlength=k), np.bincount(got, minlength=k)
    chance = float((a / len(own) * b / len(got)).sum())
    share = float((own == got).mean())
    return dict(share=share, chance=chance, ok=bool(share >= 2 * chance), pieces=len(own),
                kinds=int((b > 0).sum()), largest=float(b.max() / len(got)))


def within_play_test(value, label, play, n_shuffle=2000, seed=36) -> dict:
    """Do the labelled parts differ from the other parts of their own plays?

    Only plays that have parts of both kinds count. In each, the mean of `value` over the
    labelled parts minus the mean over the others; the plays are averaged with the weight
    n1 * n0 / (n1 + n0) (n1 labelled and n0 other parts in the play). Chance: the labels are
    dealt again among the parts of each play, n_shuffle times; two-sided p on the distance from
    the mean of the deals. lo, hi: 95% interval of the difference from 2,000 resamples of whole
    plays."""
    value, label = np.asarray(value, dtype=float), np.asarray(label, dtype=bool)
    plays, inv = np.unique(np.asarray(play, dtype=object).astype(str), return_inverse=True)
    n1 = np.bincount(inv, weights=label, minlength=len(plays))
    n0 = np.bincount(inv, minlength=len(plays)) - n1
    both = (n1 > 0) & (n0 > 0)
    keep = both[inv]
    if both.sum() < 2:
        return dict(diff=float("nan"), p=float("nan"), plays=int(both.sum()), n1=int(label[keep].sum()),
                    n0=int((~label[keep]).sum()), lo=float("nan"), hi=float("nan"))
    value, label, inv = value[keep], label[keep], inv[keep]
    w = n1 * n0 / np.maximum(n1 + n0, 1)
    a, b = (w / np.maximum(n1, 1))[inv], (w / np.maximum(n0, 1))[inv]

    def stat(L):                                             # L: labels in rows
        return (L @ (value * (a + b)) - (value * b).sum()) / w[both].sum()

    obs = float(stat(label[None, :].astype(float))[0])
    order = np.argsort(inv, kind="stable")
    start = np.concatenate([[0], np.cumsum(np.bincount(inv, minlength=len(plays)))[:-1]])
    first = (np.arange(len(inv)) - start[inv[order]]) < n1[inv[order]]      # the first n1 places of each play
    rng = np.random.default_rng(seed)
    L = np.zeros((n_shuffle, len(inv)))
    for i in range(n_shuffle):
        deal = np.lexsort((rng.random(len(inv)), inv))       # the parts of each play in random order
        L[i, deal] = first
    null = stat(L)
    # interval: whole plays drawn again with repeats
    ids = np.flatnonzero(both)
    num = np.array([(value[inv == p_] * np.where(label[inv == p_], a[inv == p_], -b[inv == p_])).sum() for p_ in ids])
    pick = rng.integers(0, len(ids), (2000, len(ids)))
    boot = num[pick].sum(1) / w[ids][pick].sum(1)
    return dict(diff=obs, p=C.two_sided_p(obs, null), plays=int(both.sum()), n1=int(label.sum()), n0=int((~label).sum()),
                lo=float(np.percentile(boot, 2.5)), hi=float(np.percentile(boot, 97.5)), null_mean=float(null.mean()))


def pair_up(pc: Pieces, X: np.ndarray):
    """Pieces of twice the size: the mean of each two neighbouring pieces of a part. With an
    odd number of pieces the last one is left out, so that every double piece is the mean of
    exactly two (a mean of three would vary less than the others, and the pieces of a part
    could then not be treated alike). Returns (pieces, vectors)."""
    owner, a, b, V = [], [], [], []
    for r in np.flatnonzero(pc.n_of):
        s = pc.rows(r)
        idx = np.arange(s.start, s.stop)
        groups = [idx[i:i + 2] for i in range(0, len(idx) - 1, 2)]
        if len(groups) < 2:
            continue
        for g in groups:
            owner.append(r)
            a.append(pc.a[g[0]])
            b.append(pc.b[g[-1]])
            V.append(X[g].mean(0))
    return Pieces(owner, a, b, pc.kind + ", in pairs"), np.vstack(V).astype(np.float32)


def play_shuffle_test(value, label, play, strata, n_shuffle=2000, seed=34):
    """Difference between the mean of `value` over the parts with the label and over the other
    parts, with the label moved among whole plays inside strata (a play has the label if any of
    its parts has it; parts of labelled plays that do not carry the label themselves stay
    unlabelled). Returns (difference, null mean, two-sided p)."""
    value, label = np.asarray(value, dtype=float), np.asarray(label, dtype=bool)
    plays, inv = np.unique(play, return_inverse=True)
    lab_play = np.zeros(len(plays), dtype=bool)
    lab_play[inv[label]] = True
    assert (lab_play[inv] == label).all(), "the label must hold for every part of a labelled play"
    st_play = np.empty(len(plays), dtype=object)
    st_play[inv] = np.asarray(strata, dtype=object)

    def stat(lp):
        m = lp[inv]
        return value[m].mean() - value[~m].mean()

    obs = stat(lab_play)
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(st_play == s) for s in sorted(set(st_play.tolist()), key=str)]
    null = np.empty(n_shuffle)
    for i in range(n_shuffle):
        lp = lab_play.copy()
        for g in groups:
            lp[g] = lab_play[rng.permutation(g)]
        null[i] = stat(lp)
    return float(obs), float(null.mean()), C.two_sided_p(obs, null)


# ----------------------------------------------------------------------
# Helpers for the pages of the studies that use the pieces (RQ34 to RQ37)
# ----------------------------------------------------------------------
TRIAL_OUT = "/tmp/rq34_trial/case-studies"
EMBED_SCRIPT = "code/case_studies/rq34_piece_embed.py"
RULES_COMMIT = "9bbaeac32"               # the commit that holds the rules of RQ34 to RQ37, made before any real test


def out_dir() -> Path:
    """Where a study writes its page and its files: the folder of the site, or a scratch
    folder when the piece vectors are made up (RQ34_PIECES is set)."""
    if not made_up():
        return C.OUT_DIR
    p = Path(os.environ.get("RQ34_TRIAL_OUT", TRIAL_OUT))
    p.mkdir(parents=True, exist_ok=True)
    return p


def trial_note() -> str:
    return ("<p><b>Trial page.</b> The piece vectors used on this page are made up, and so are the word "
            "frequencies. The page was written to try the code. Nothing on it is a result, and it is not part "
            "of the site.</p>") if made_up() else ""


def pct(v, d=1) -> str:
    return f"{100 * v:.{d}f}%"


def sg(v, d=3) -> str:
    s = f"{v:+.{d}f}"
    return ("0" if float(s) == 0 else s).replace("-", "&minus;")


def num(v, d=3) -> str:
    s = f"{v:.{d}f}"
    return (s.lstrip("-") if float(s) == 0 else s).replace("-", "&minus;")


def pv(p) -> str:
    """A p value: two decimals from 0.10 up, three below, four below 0.01."""
    if not np.isfinite(p):
        return "not measured"
    if p >= 0.0995:
        return f"{p:.2f}"
    if p >= 0.00995:
        return f"{p:.3f}"
    return f"{p:.4f}".rstrip("0")


def join(xs, last="and") -> str:
    xs = list(xs)
    if not xs:
        return ""
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]


def file_note(file) -> str:
    """One paragraph on the state of the file of piece vectors. file: None, or the dict that
    the studies keep of it (settings, check, void)."""
    if file is None:
        return (f"<p><b>The piece vectors do not exist yet.</b> The script that makes them is written "
                f"(<code>{EMBED_SCRIPT}</code>). It needs the embedding model, and the model could not be run where "
                f"this study was made: that environment cannot reach the site from which the model is downloaded, "
                f"and the project's embeddings are made on a server with a graphics card. On that machine the "
                f"script is run from the folder <code>code/</code> as "
                f"<code>python case_studies/rq34_piece_embed.py</code>. It should take about ten minutes after the "
                f"model is loaded. Before it loads the model it puts every part in the order of the play and "
                f"compares a checksum of each text with <a href=\"play_order.csv\">play_order.csv</a>; if one "
                f"differs it stops. It writes one file, <code>rq34_piece_embeddings.npz</code> (about 200 MB), to "
                f"the data folder and changes no other file. Its option <code>--check-only</code> makes the "
                f"comparison of the texts without the model; that was run here and passed, and the rest of the "
                f"script was tried with a stand-in for the model. With the file in the data folder, the script of "
                f"this page makes the tests in the site's space, sets the rating by the rule of part 3 and "
                f"rebuilds the page. No rule and no line of the analysis changes for that.</p>")
    st, ck = file["settings"], file["check"]
    run = (f"The piece vectors were made on {C.esc(str(st.get('made', 'a date not recorded')))} "
           f"({C.esc(str(st.get('device', '')))}, {C.esc(str(st.get('dtype', '')))}): "
           f"{int(st.get('n_pieces', 0)):,} pieces of 256 tokens in {int(st.get('seconds_pieces', 0)):,} seconds and "
           f"{int(st.get('n_windows', 0)):,} windows of 1,024 tokens in {int(st.get('seconds_windows', 0)):,} seconds.")
    check = (f"<b>The check of the run.</b> For the {ck['parts']:,} parts whose stored text is already in the order of "
             f"the play and that are two windows or longer, the mean of the new windows must give the site's vector "
             f"again. The cosine is at least 0.99 for {pct(ck['share'])} of them (mean {ck['mean']:.4f}, lowest "
             f"{ck['lowest']:.4f}); the rule asks for 95%.")
    moved = (f" For the {ck['moved_parts']:,} longer parts whose words had to be moved into the order of the play, the "
             f"cosine between the mean of the new windows and the site's vector is {ck['moved_mean']:.4f} on average "
             f"(lowest {ck['moved_lowest']:.4f}). That is how much the order of the stored text changed the site's "
             f"vectors of those parts.") if ck.get("moved_parts") else ""
    if file["void"]:
        return f"<p><b>The piece vectors exist, but they cannot be used:</b> {C.esc(file['void'])}. {run} {check}{moved}</p>"
    return f"<p><b>The piece vectors exist and pass their check.</b> {run} {check}{moved}</p>"


def order_note() -> str:
    """The short note on the order of the stored text, for the pages that do not treat it."""
    return ("<p><b>Order of the text.</b> The table of the project stores the text of a part speech prefix by "
            "speech prefix, not in the order of the play. Every piece on this page is cut from the text put back in "
            "the order of the play (<code>playorder.py</code>; the order of every part is in "
            "<a href=\"play_order.csv\">play_order.csv</a>). The finding is set out in "
            "<a href=\"rq34-change-within-a-play.html\">RQ34</a>, part 4.</p>")


def site_text(path) -> str:
    """The text of a page of the site, without tags, and without the space that a tag leaves
    before a comma, a full stop or a bracket."""
    import html as _html
    s = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", Path(path).read_text(encoding="utf-8"))
    s = " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", s)).split())
    return re.sub(r"\s+([,.;:)])", r"\1", s).replace("( ", "(")


def published(name, *phrases) -> None:
    """Each phrase taken from a page already published must still stand on it."""
    txt = site_text(C.OUT_DIR / f"{name}.html")
    for ph in phrases:
        assert ph in txt, f"{name} no longer says: {ph}"


def wrong_records() -> set:
    """The texts whose catalogue record is still wrong in some part: the check made for RQ31
    (record_check.csv) found 4 texts that carry the role list and plot of an unrelated entry
    and 4 whose role list does not fit their speakers. They were recorded and not corrected.
    (The 23 texts of the other two kinds have their own record since site version 1.8.0.)"""
    rec = pd.read_csv(C.OUT_DIR / "record_check.csv")
    kinds = ["catalogue number of another entry", "role list does not fit the speakers"]
    assert rec.status[rec.kind.isin(kinds)].str.startswith("recorded only").all()
    assert rec.status[rec.kind.isin(["record of another work", "no record: its entry is joined to another text"])
                      ].str.startswith("corrected when the table is loaded").all()
    return set(rec[rec.kind.isin(kinds)].text)


# ----------------------------------------------------------------------
# Texts that are not wholly in English (found after the first runs; not fixed in advance)
# ----------------------------------------------------------------------
ENGLISH_MIN, OTHER_MIN_PIECES = 0.30, 5


def other_language() -> dict:
    """Texts whose speeches are not, or not wholly, in English. Found after the tests of RQ34 to
    RQ37 had been run, when the parts with the largest steps (RQ35) were read: the text of
    Hercules Furens (A11911, 1561) prints Seneca's Latin with the English translation, and its
    parts hold both; Pedantius (A09214) is a Latin comedy.

    The rule, made after that was seen: of the word forms of a piece of 200 words, the share
    that is among the 200 commonest forms of the corpus. In English the share is high (0.43 or
    more for 99.5% of the pieces); a piece is counted as not English under 0.30, and a text as
    not wholly in English if it has at least 5 such pieces. Returns dict(share: for every word
    piece; low: the pieces under the line; texts: {text id: (pieces under the line, pieces)};
    elsewhere: the number of pieces under the line in other texts, and of those texts)."""
    if "other" not in _MEM:
        pc = word_pieces()
        o = ordered()
        common = set(forms())
        share = np.zeros(len(pc.owner))
        for i, (r, a, b) in enumerate(zip(pc.owner, pc.a, pc.b)):
            toks = [w.lower() for w in TOKEN.findall(" ".join(o["words"][r][a:b]))]
            share[i] = np.mean([w in common for w in toks]) if toks else 1.0
        low = share < ENGLISH_MIN
        tcp = np.asarray(o["tcp"])[pc.owner]
        n_low = pd.Series(low).groupby(tcp).sum()
        n_all = pd.Series(low).groupby(tcp).size()
        texts = {k: (int(n_low[k]), int(n_all[k])) for k in sorted(n_low.index[n_low >= OTHER_MIN_PIECES])}
        rest = n_low[(n_low > 0) & (n_low < OTHER_MIN_PIECES)]
        _MEM["other"] = dict(share=share, low=low, texts=texts, elsewhere=(int(rest.sum()), int(len(rest))),
                             q005=float(np.percentile(share, 0.5)), n_low=int(low.sum()), n=len(low))
    return _MEM["other"]


# ----------------------------------------------------------------------
# The table as it was when the tests were first run
# ----------------------------------------------------------------------
FIRST_RUNS = "8 December 2026"


def first_joined():
    """The site's table as it was first joined, with the role line and the gender of every
    part: the table on which the tests of RQ34 to RQ37 were first run, half an hour before the
    correction of the catalogue records of 23 texts was approved (PROVENANCE_LOG Entry 022).
    The scripts make their tests on the corrected records and, with this table, once more as
    they were first made, so that a page can say where the two differ."""
    if "t0" not in _MEM:
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            t0, _, _ = C.load(corrected=False)
        t, _, _ = C.load()
        assert (t0.character_id.values == t.character_id.values).all() and (t0.clustered.values == t.clustered.values).all()
        assert (t0.cluster.values == t.cluster.values).all() and (t0.n_words.values == t.n_words.values).all()
        _MEM["t0"] = C.add_roles(t0)
    return _MEM["t0"]


def first_runs_note(what: str) -> str:
    """The paragraph of a page on the first runs of its tests. `what` says where the tests on
    the table as first joined differ from those on the corrected records."""
    return (f"<p><b>The first runs and the corrected catalogue records.</b> The tests were first run on {FIRST_RUNS}, "
            f"directly after the rules had been committed, on the project's table as it then was. Later the same day the "
            f"catalogue records of 23 texts were corrected (<a href=\"record_check.csv\">record_check.csv</a>; "
            f"PROVENANCE_LOG Entry 022). Every figure on this page is from the corrected records, and no rule was changed "
            f"between the two. So that the two can be compared, the script makes the tests once more on the table as it "
            f"was first joined. {what}</p>")


# ----------------------------------------------------------------------
# Speeches without a speech prefix (found while RQ37 was written; not fixed in advance)
# ----------------------------------------------------------------------
PREFIX_SCRIPT = "code/case_studies/check_speech_prefixes.py"


def prefix_check() -> dict:
    """What the check of the speeches without a speech prefix found (check_speech_prefixes.py;
    its header gives the rule and its limits). In a text printed in the classical way the
    first speech of a scene has no prefix: the scene is headed by the names of the persons in
    it, and the first person named speaks. The table of the project gives such a speech to
    whoever spoke last before it, and it leaves out what stands before the first prefix of a
    file or outside its speech elements.

    Read from the two files that the check writes. Returns dict(
      E, D    speech_prefix_speeches.csv (one row for each speech concerned) and
              speech_prefix_check.csv (one row for each text)
      M       the speeches stored under a part that the heading of their scene does not name
      Z       the speeches that a heading gives to a part of the text but that are in no part
      held    by part: the words of speeches of M in its stored text
      lacks   by part: the words of speeches of M and Z that the heading gives to it
      parts   the clustered parts that hold such a speech or lack one
      texts   the texts that have a speech of M or of Z
      K       the module of the check)."""
    if "prefix" not in _MEM:
        import check_speech_prefixes as K
        E, D = pd.read_csv(K.OUT_SPEECHES), pd.read_csv(K.OUT)
        E["same"] = E.same.map({True: True, False: False, "True": True, "False": False})
        M, Z = K.misplaced(E), K.in_no_part(E)
        t, _, _ = C.load()
        cl = set(t.character_id[t.clustered.values])
        held = M.groupby("received_by").words.sum()
        lacks = pd.concat([M, Z]).groupby("heading_names").words.sum()
        d = dict(E=E, D=D, M=M, Z=Z, held=held, lacks=lacks, K=K, parts=(set(held.index) | set(lacks.index)) & cl,
                 texts=set(M.text) | set(Z.text))
        # the figures that the check itself asserts when it writes the files
        assert (len(E), len(D)) == (880 + 73 + 1326, 557)
        assert (len(M), int(M.words.sum()), int(M.text.nunique())) == (508, 37278, 46)
        assert (len(Z), int(Z.words.sum()), int(Z.text.nunique())) == (511, 64936, 119)
        assert (len(d["parts"]), len(d["texts"])) == (461, 137)
        _MEM["prefix"] = d
    return _MEM["prefix"]


def prefix_note(what: str = "") -> str:
    """The paragraph on the speeches without a speech prefix, for the pages that do not set the
    finding out. `what` says what the page did about it."""
    p = prefix_check()
    M, Z = p["M"], p["Z"]
    return (f"<p><b>What was found.</b> In a text printed in the classical way (the folios of Ben "
            f"Jonson, translations of Terence and Seneca) the first speech of a scene has no speech prefix: the scene is "
            f"headed by the names of the persons in it, and the first person named speaks. The table of the project gives "
            f"such a speech to whoever spoke last before it. It also leaves out what stands before the first speech "
            f"prefix of a text file or outside its speech elements. This was found while "
            f"<a href=\"rq37-imitators-and-classification.html\">RQ37</a> was written, after the tests of this page had "
            f"been run; part 4 of that page sets it out. A check (<code>check_speech_prefixes.py</code>) estimates that "
            f"{len(M):,} speeches ({int(M.words.sum()):,} words) are stored under a part that the heading of their scene "
            f"does not name, and that {len(Z):,} speeches ({int(Z.words.sum()):,} words) which a heading gives to a part "
            f"are in no part. {len(p['parts']):,} of the 6,466 clustered parts hold such a speech of another part or lack "
            f"one of their own (<a href=\"speech_prefix_check.csv\">speech_prefix_check.csv</a>, "
            f"<a href=\"speech_prefix_speeches.csv\">speech_prefix_speeches.csv</a>). The table was not changed. "
            f"{what}</p>")
