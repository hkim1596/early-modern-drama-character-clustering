"""Case study RQ35: when a part changes, is the change gradual or sudden?

The question in the register
  "When characters change, does the chunk sequence show a slope or a single jump?"
  Readings: Richardson, Essays, pp. 36, 68 (Macbeth: "the rise and progress of a ruling
  passion"); Bradbrook, Themes and Conventions, pp. 61-62 ("instantaneously swung from one
  attitude to its opposite ... The process is never graduated"); Doran, Endeavors of Art,
  p. 253 (sudden changes as "a kind of synecdoche of construction").

State of the study
  As for RQ34: the question is about the site's space and needs vectors for pieces of a part
  (rq34_piece_embed.py). Until that file exists and passes its check, the script makes the
  tests with word frequencies and the rating is "not yet testable". When the file exists the
  script makes the tests in the site's space and sets the rating by the rule below.

RULES. Fixed on 8 December 2026, before any test below had been run on the real texts in any
representation and before any piece vector existed. The code was tried only on made-up
vectors (RQ34_PIECES names a file of them; the word frequencies are then made up as well).

Pieces, representations, movement: as in RQ34 (pieces.py). Site representation for the model
pieces; the frequencies of the 200 commonest forms for the word pieces.
Parts measured
  The site's clustered parts that are at least 12 pieces long. "Moving parts" are those
  that move in the plain measure of RQ34 (at most 5% of 1,000 random orders give as large a
  distance between the first and the last third).
The course of a part
  Each piece gets one number: how far it stands along the line from the beginning of the part
  to its end. So that a piece does not help to draw the line it is measured on, the pieces are
  split by place into odd and even. The line for the odd pieces runs from the mean of the even
  pieces of the first third to the mean of the even pieces of the last third (unit length),
  and the reverse. The number of a piece is its inner product with the line of the other
  half, minus the mean of that number over its own half.
Two descriptions of the course
  line   y = a + b * place, by least squares.
  step   one level up to a cut and another level after it; the cut may fall after the 2nd
         piece at the earliest and before the last 2 at the latest; least squares.
  R = ln(residual sum of squares of the line / that of the step). A large R says that one
  step describes the course better than a line.
Reading R for one part
  1,000 courses are made from the fitted line plus its residuals in random order, and 1,000
  from the fitted step plus its residuals in random order; R is computed for each.
  sudden     R is above 95% of the courses made from the line, and not among the lowest 5% of
             the courses made from the step.
  gradual    R is among the lowest 5% of the courses made from the step, and not above 95% of
             the courses made from the line.
  undecided  otherwise.
  The step share of a part compares its R with the R of 1,000 random orders of its own pieces
  (for each order the course is made afresh, line and all): it is the share of those orders
  that give a smaller R. With no change at all it is equally likely to fall anywhere between
  0 and 1, whatever the length of the part; a step moves it towards 1 and a line towards 0.
  (R itself is not compared between parts: with few pieces a step fits a course of pure
  chance better than with many. A first form of the score, the mean of the two shares used
  for the reading, was given up after the trial on made-up vectors: with nothing but chance
  in the vectors it fell from 0.48 for parts of 13 pieces to 0.41 for parts of 37, and the
  test of the named characters, whose two lists differ in length, came out below 0.05 in 8%
  of 400 trials where 5% is right. With the step share the same 400 trials gave a mean of
  0.48 to 0.51 for every named part and a result below 0.05 in 5.8%.)

Test 1. Among the moving parts: the shares read as sudden, gradual and undecided. Bradbrook's
  sentence predicts that sudden prevails. Among the decided parts, the share read as sudden
  with a 95% interval from 2,000 resamples of whole plays. Reading: "sudden prevails" if the
  interval lies above one half, "gradual prevails" if it lies below, otherwise "no
  prevailing shape".
Test 2. The characters that the readings name, whether they move or not (all need 12
  pieces). Sudden: Bosola, Evadne, Piero in Antonio's Revenge, Lorrique, Pietro and Aurelia
  (Bradbrook, p. 62, note 1), Gratiana, the mother of Vindice, and Bellafront in 1 The Honest
  Whore (Bradbrook, p. 62), Leontes and the Husband of A Yorkshire Tragedy (Doran, p. 253).
  Gradual: Macbeth (Richardson, pp. 36, 68; Bradbrook, p. 61), Lear and Lady Macbeth
  (Bradbrook, p. 61: they "may be said in some sense to develop"), the Duchess of Malfi and
  Edward II (Doran, p. 257: they "deteriorate or are ennobled in the course of the action"),
  Othello (Doran, p. 253: "a study in ... the movement of a man to tragedy"). Not in the
  corpus: Eugenia (Lust's Dominion), Helvetius (The Second Maiden's Tragedy), the Mother
  (Women Beware Women), Beatrice-Joanna. The daughters of Theophilus (The Virgin Martyr) are
  not among the clustered parts.
  Statistic: mean step share of the sudden list minus that of the gradual list. Chance: the
  two labels dealt again among the named parts 10,000 times; one-sided p. The lists are
  "borne out" if p < 0.05.
Test 3. For the moving parts read as sudden: where the step falls, as a share of the part
  and as a place in the play. Described, not tested.
Checks, when the model pieces exist: test 1 with the unadjusted vectors and with pieces of
  twice the size (parts of at least 8 such pieces).
Rating
  not yet testable   while the file of piece vectors does not exist or fails its check.
  Then, with  valid  = test 2 borne out in the site representation, and
              stable = test 1 has the same reading in the site representation and in both
                       checks:
  strong if valid and stable. promising if valid but not stable, or if not valid but stable
  with a prevailing shape. weak otherwise.

What had been seen before the rules were fixed
  The numbers of parts by length; the pages of the readings; the list of plot sentences of
  the catalogue that speak of repentance or conversion (a list by rule from those sentences
  was given up because the sentences do not say reliably who repents). No course of any part
  in any representation.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

import common as C
import pieces as Q

SLUG = "rq35-drift-or-reversal"
MIN_PIECES, MIN_DOUBLE, N_ORDERS, N_SIM, N_BOOT, N_DEAL = 12, 8, 1000, 1000, 2000, 10000
SUDDEN = [
    ("A14872::BOSOLA", "Bradbrook, p. 62, note 1"),
    ("A06289::EVADNE", "Bradbrook, p. 62, note 1"),
    ("A07064::PIERO", "Bradbrook, p. 62, note 1"),
    ("A18596::LORRIQUE", "Bradbrook, p. 62, note 1"),
    ("A07074::PIETRO", "Bradbrook, p. 62, note 1"),
    ("A07074::AURELIA", "Bradbrook, p. 62, note 1"),
    ("A13843::GRATIANA", "Bradbrook, p. 62"),
    ("A20062::BELLAFRONT", "Bradbrook, p. 62"),
    ("A11954.14::LEONTES", "Doran, p. 253"),
    ("A12030::HUSBAND", "Doran, p. 253"),
]
GRADUAL = [
    ("A11954.31::MACBETH", "Richardson, pp. 36, 68; Bradbrook, p. 61"),
    ("A11978::LEAR", "Bradbrook, p. 61"),
    ("A11954.31::LADY MACBETH", "Bradbrook, p. 61"),
    ("A14872::DUCHESS", "Doran, p. 257"),
    ("A07018::EDWARD II", "Doran, p. 257"),
    ("A11954.34::OTHELLO", "Doran, p. 253"),
]


# ----------------------------------------------------------------------
# The course of a part and its two descriptions
# ----------------------------------------------------------------------
def courses(G, orders):
    """One number for each piece of a part (see the rule at the top), for every order of its
    pieces given. G: the inner products of the pieces in the order of the play; orders: rows
    of piece numbers. Returns one course in each row."""
    orders = np.atleast_2d(orders)
    n = G.shape[0]
    k = n // 3
    place = np.arange(n)
    Gp = G[orders[:, :, None], orders[:, None, :]]
    Y = np.zeros((len(orders), n))
    for half in (0, 1):
        other = place % 2 != half
        a, c = other & (place < k), other & (place >= n - k)
        w = c / c.sum() - a / a.sum()                       # from the beginning to the end, other half only
        norm = np.sqrt(np.maximum(np.einsum("i,pij,j->p", w, Gp, w), 1e-24))
        mine = place % 2 == half
        v = (Gp[:, mine, :] @ w) / norm[:, None]
        Y[:, mine] = v - v.mean(1, keepdims=True)
    return Y


def course(X):
    """The course of a part whose pieces X stand in the order of the play."""
    X = X.astype(np.float64)
    return courses(X @ X.T, np.arange(len(X)))[0]


def step_share(X, rng):
    """Share of N_ORDERS random orders of the pieces that give a smaller R than the true order."""
    X = X.astype(np.float64)
    n = len(X)
    orders = np.vstack([np.arange(n)[None, :], rng.permuted(np.tile(np.arange(n), (N_ORDERS, 1)), axis=1)])
    rl, rs, _ = fits(courses(X @ X.T, orders))
    R = np.log(np.maximum(rl, 1e-300) / np.maximum(rs, 1e-300))
    return float((R[1:] < R[0]).mean())


def fits(Y):
    """Y: courses in rows. Returns (rss line, rss step, best cut) for every row; the cut is the
    number of pieces before the step."""
    Y = np.atleast_2d(Y).astype(np.float64)
    n = Y.shape[1]
    x = np.arange(n) - (n - 1) / 2
    b = (Y @ x) / (x @ x)
    res = Y - Y.mean(1, keepdims=True) - np.outer(b, x)
    rss_line = (res ** 2).sum(1)
    c1 = np.cumsum(Y, axis=1)
    c2 = np.cumsum(Y ** 2, axis=1)
    cuts = np.arange(2, n - 1)                              # pieces before the step: 2 .. n - 2
    left = c2[:, cuts - 1] - c1[:, cuts - 1] ** 2 / cuts
    right = (c2[:, -1:] - c2[:, cuts - 1]) - (c1[:, -1:] - c1[:, cuts - 1]) ** 2 / (n - cuts)
    rss = left + right
    j = rss.argmin(1)
    return rss_line, rss[np.arange(len(Y)), j], cuts[j]


def read_course(y, rng):
    """R, the cut, and the reading (sudden, gradual, undecided) of one course."""
    n = len(y)
    rl, rs, cut = fits(y)
    R = float(np.log(max(rl[0], 1e-300) / max(rs[0], 1e-300)))
    x = np.arange(n) - (n - 1) / 2
    b = (y @ x) / (x @ x)
    line = y.mean() + b * x
    step = np.where(np.arange(n) < cut[0], y[:cut[0]].mean(), y[cut[0]:].mean())
    sims = []
    for model in (line, step):
        res = y - model
        S = model[None, :] + rng.permuted(np.tile(res, (N_SIM, 1)), axis=1)
        a, b_, _ = fits(S)
        sims.append(np.log(np.maximum(a, 1e-300) / np.maximum(b_, 1e-300)))
    q_line = float((sims[0] < R).mean())                   # share of courses made from the line with a smaller R
    q_step = float((sims[1] < R).mean())                   # the same for courses made from the step
    if q_line > 0.95 and q_step >= 0.05:
        kind = "sudden"
    elif q_step < 0.05 and q_line <= 0.95:
        kind = "gradual"
    else:
        kind = "undecided"
    return dict(R=R, cut=int(cut[0]), kind=kind, q_line=q_line, q_step=q_step)


def study(pc, X, t, min_pieces, name, seed=35):
    """Tests 1 to 3 for one kind of piece."""
    rows = np.flatnonzero(t.clustered.values & (pc.n_of >= min_pieces))
    mv = Q.movement_all(pc, X, rows, N_ORDERS)
    T = t.loc[rows, ["character_id", "TCP", "title", "author", "genre", "yg", "n_words"]].copy()
    T["row"], T["n"], T["p"], T["G"] = rows, mv.n.values, mv.p.values, mv.G.values
    out = []
    for r in rows:
        s = pc.rows(r)
        d = read_course(course(X[s]), np.random.default_rng([seed, int(r)]))
        d["share"] = step_share(X[s], np.random.default_rng([seed, int(r), 1]))
        d["cut_share"] = d["cut"] / pc.n_of[r]
        d["cut_place"] = float(pc.place[s][d["cut"]])       # place in the play of the first piece after the step
        out.append(d)
    T = pd.concat([T.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    T["moves"] = T.p <= 0.05
    r = dict(name=name, T=T, n=len(T), n_moving=int(T.moves.sum()))
    Mv = T[T.moves]
    r["shares"] = {k: float((Mv.kind == k).mean()) if len(Mv) else float("nan") for k in ("sudden", "gradual", "undecided")}
    r["counts"] = {k: int((Mv.kind == k).sum()) for k in ("sudden", "gradual", "undecided")}
    r["shares_still"] = {k: float((T.kind[~T.moves] == k).mean()) if (~T.moves).any() else float("nan")
                         for k in ("sudden", "gradual", "undecided")}
    dec = Mv[Mv.kind != "undecided"]
    r["decided"] = len(dec)
    if len(dec) >= 10:
        share = float((dec.kind == "sudden").mean())
        plays = dec.TCP.unique()
        by = {p: ((g.kind == "sudden").sum(), len(g)) for p, g in dec.groupby("TCP")}
        num = np.array([by[p][0] for p in plays], dtype=float)
        den = np.array([by[p][1] for p in plays], dtype=float)
        rng = np.random.default_rng(seed)
        pick = rng.integers(0, len(plays), (N_BOOT, len(plays)))
        boot = num[pick].sum(1) / den[pick].sum(1)
        lo, hi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
        r["t1"] = dict(share=share, lo=lo, hi=hi,
                       read="sudden prevails" if lo > 0.5 else "gradual prevails" if hi < 0.5 else "no prevailing shape")
    else:
        r["t1"] = dict(share=float("nan"), lo=float("nan"), hi=float("nan"), read="too few decided parts")
    kind = {c: "sudden" for c, _ in SUDDEN}
    kind.update({c: "gradual" for c, _ in GRADUAL})
    T["named"] = [kind.get(c, "") for c in T.character_id]
    nm = T[T.named != ""]
    r["named"] = nm
    r["short"] = sorted(c for c, _ in SUDDEN + GRADUAL if c not in set(T.character_id))
    if (nm.named == "sudden").sum() >= 2 and (nm.named == "gradual").sum() >= 2:
        is_s = (nm.named == "sudden").values
        Sv = nm.share.values
        obs = float(Sv[is_s].mean() - Sv[~is_s].mean())
        rng = np.random.default_rng(seed + 1)
        null = np.empty(N_DEAL)
        for i in range(N_DEAL):
            lab = rng.permutation(is_s)
            null[i] = Sv[lab].mean() - Sv[~lab].mean()
        r["t2"] = dict(diff=obs, p=float((1 + (null >= obs - 1e-12).sum()) / (1 + N_DEAL)),
                       n_sudden=int(is_s.sum()), n_gradual=int((~is_s).sum()),
                       mean_sudden=float(Sv[is_s].mean()), mean_gradual=float(Sv[~is_s].mean()))
    else:
        r["t2"] = None
    sud = Mv[Mv.kind == "sudden"]
    r["t3"] = dict(n=len(sud),
                   share=[float(np.percentile(sud.cut_share, q)) for q in (25, 50, 75)] if len(sud) else None,
                   place=[float(np.percentile(sud.cut_place, q)) for q in (25, 50, 75)] if len(sud) else None)
    return r


def compute():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    wp = Q.word_pieces()
    R = dict(t=t, names=names, made_up=Q.made_up())
    R["words"] = study(wp, Q.word_vectors(wp), t, MIN_PIECES, "words")
    mp = Q.load_model_pieces()
    R["file"] = None if mp is None else dict(settings=mp["settings"], check=mp["check"], void=mp["void"])
    R["model"] = None
    if mp is not None and mp["void"] is None:
        pc = mp["pieces"]
        S = Q.site_space(mp["vec"], pc.owner)
        R["model"] = study(pc, S, t, MIN_PIECES, "model")
        pc2, S2 = Q.pair_up(pc, S)
        R["checks"] = [study(pc, mp["vec"], t, MIN_PIECES, "unadjusted vectors"),
                       study(pc2, S2, t, MIN_DOUBLE, "pieces of twice the size")]
        valid = R["model"]["t2"] is not None and R["model"]["t2"]["p"] < 0.05
        reads = [R["model"]["t1"]["read"]] + [c["t1"]["read"] for c in R["checks"]]
        stable = len(set(reads)) == 1
        shaped = reads[0] in ("sudden prevails", "gradual prevails")
        R["valid"], R["stable"], R["reads"] = bool(valid), bool(stable), reads
        R["rating"] = "strong" if valid and stable else "promising" if valid or (stable and shaped) else "weak"
    else:
        R["rating"] = "not yet testable"
    return R
