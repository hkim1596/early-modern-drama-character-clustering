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

Notes added after the first runs (8 December 2026). No rule above was changed.
  1. The tests were first run directly after the rules were committed, on the table as it was
     first joined. Later the same day the catalogue records of 23 texts were corrected
     (PROVENANCE_LOG Entry 022). No test of this study reads a catalogue record: the tests use
     the list of clustered parts, their text and their text id, which the correction did not
     touch. The page shows titles and years from the corrected records.
  2. Addition, not fixed in advance: the three moving parts with the largest R are in one
     text, Hercules Furens (1561), which prints Seneca's Latin with the English translation;
     their step is the change of language. pieces.other_language finds the texts that are not
     wholly in English (two), and the page gives test 1 without them beside the test.
  3. A statement above is wrong in part. Of the daughters of Theophilus in The Virgin Martyr,
     Caliste is a clustered part (373 words) and Christeta is not (124 words). Both are far
     too short to be measured (12 pieces are about 2,400 words), so no test is touched, and
     the named list was left as it was fixed.
  4. Addition, not fixed in advance: test 1 without the parts, and without the texts, that
     have a speech without a speech prefix in the wrong part or in no part
     (pieces.prefix_check; found while RQ37 was written).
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


def test1(T, seed=35):
    """Test 1 on the parts of T: the readings of the moving parts, and among the decided ones
    the share read as sudden with its interval."""
    r = {}
    Mv = T[T.moves]
    r["shares"] = {k: float((Mv.kind == k).mean()) if len(Mv) else float("nan") for k in ("sudden", "gradual", "undecided")}
    r["counts"] = {k: int((Mv.kind == k).sum()) for k in ("sudden", "gradual", "undecided")}
    r["counts_still"] = {k: int((T.kind[~T.moves] == k).sum()) for k in ("sudden", "gradual", "undecided")}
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
    return r


def study(pc, X, t, min_pieces, name, seed=35):
    """Tests 1 to 3 for one kind of piece."""
    rows = np.flatnonzero(t.clustered.values & (pc.n_of >= min_pieces))
    mv = Q.movement_all(pc, X, rows, N_ORDERS)
    T = t.loc[rows, ["character_id", "TCP", "title", "author", "genre", "yg", "n_words"]].copy()
    T["row"], T["n"], T["p"], T["G"] = rows, mv.n.values, mv.p.values, mv.G.values
    out = []
    for r in rows:
        s = pc.rows(r)
        y = course(X[s])
        d = read_course(y, np.random.default_rng([seed, int(r)]))
        d["share"] = step_share(X[s], np.random.default_rng([seed, int(r), 1]))
        d["course"] = y                                     # kept for the figures of the page
        d["cut_share"] = d["cut"] / pc.n_of[r]
        d["cut_place"] = float(pc.place[s][d["cut"]])       # place in the play of the first piece after the step
        out.append(d)
    T = pd.concat([T.reset_index(drop=True), pd.DataFrame(out)], axis=1)
    T["moves"] = T.p <= 0.05
    r = dict(name=name, T=T, n=len(T), n_moving=int(T.moves.sum()))
    Mv = T[T.moves]
    r.update(test1(T, seed))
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


# ----------------------------------------------------------------------
# The page
# ----------------------------------------------------------------------
REGISTER = "When characters change, does the chunk sequence show a slope or a single jump?"
BRAD_61 = ("Again, characters did not develop. They might be suddenly reversed by love-at-first-sight, or repentance, "
           "but these complete changes of heart are not natural at all. The character is instantaneously swung from "
           "one attitude to its opposite, and always to its opposite. Kings become beggars (they are never reduced to "
           "genteel poverty), mothers kill their children, whores become immovably chaste, and misers incredibly "
           "generous. The process is never graduated, and the change is never less than from black to white, from "
           "wrong to right.")
BRAD_62 = "The complete reversal of character is fairly common in tragedy."
BRAD_62_NOTE = ("Vide Eugenia (<i>Lust's Dominion</i>), Piero (<i>Antonio's Revenge</i>), Aurelia and Pietro (<i>The "
                "Malcontent</i>), Lorrique (<i>Hoffman</i>), Bosola (<i>The Duchess of Malfi</i>), Evadne (<i>The Maid's "
                "Tragedy</i>), Helvetius (<i>The Second Maiden's Tragedy</i>), the Mother (<i>Women, Beware Women</i>), "
                "the daughters of Theophilus (<i>The Virgin Martyr</i>).")
BRAD_62_MASK = ("The fixed type made such reversals of character the only possible form of character-development: each "
                "type was like a mask which could only be replaced by another mask and not modified in itself.")
DORAN_253 = ("Leontes' jealousy in <i>The Winter's Tale</i> is a good example. Unlike Othello's it appears suddenly, "
             "unmotivated and full blown. But <i>Othello</i> is a study in motivation&mdash;that is, in the movement of "
             "a man to tragedy; <i>The Winter's Tale</i> is not.")
DORAN_253_S = ("It is a kind of synecdoche of construction, a commonplace of Elizabethan dramatic technique; unless we "
               "understand it so, we condemn the plays for lack of realism, where literal realism is not intended.")
RICH_35 = ("In order, therefore, to explain any unusual alteration of temper or character, we must consider the nature "
           "of the ruling passion, and observe its tendency. In the character of Macbeth, we have an instance of a "
           "very extraordinary change.")
RICH_68 = ("Thus, by considering the rise and progress of a ruling passion, and the fatal consequences of its "
           "indulgence, we have shown, how a beneficent mind may become inhuman: and how those who are naturally of "
           "an amiable temper, if they suffer themselves to be corrupted, will become more ferocious and more unhappy "
           "than men of a constitution originally hard and unfeeling.")
T1_SENTENCE = {
    "sudden prevails": "Among the moving parts that can be read, most change in one step.",
    "gradual prevails": "Among the moving parts that can be read, most change by degrees.",
    "no prevailing shape": "Among the moving parts that can be read, neither a step nor a slope prevails.",
    "too few decided parts": "Too few moving parts can be read as one or the other.",
}
NOT_IN_CORPUS = ("Eugenia (<i>Lust's Dominion</i>), Helvetius (<i>The Second Maiden's Tragedy</i>) and the Mother (<i>Women "
                 "Beware Women</i>), whom Bradbrook's note names, are in plays that the corpus does not hold. The "
                 "daughters of Theophilus (<i>The Virgin Martyr</i>) are in the corpus with 373 and 124 words, far too "
                 "few to be measured; they were not put on the list")


def fitted(y, kind, cut):
    """The description of a course that its reading names: the line, or the step at the cut."""
    n = len(y)
    x = np.arange(n) - (n - 1) / 2
    if kind == "sudden":
        return np.where(np.arange(n) < cut, y[:cut].mean(), y[cut:].mean())
    return y.mean() + (y @ x) / (x @ x) * x


def main():
    import re
    R = compute()
    t, names = R["t"], R["names"]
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
    count = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
             "seventeen eighteen nineteen twenty").split()
    wp = Q.word_pieces()
    mp = Q.load_model_pieces()
    other = Q.other_language()

    # ---------------- facts that the page states in words
    assert len(t) == 9638 and int(t.clustered.sum()) == 6466
    assert (len(SUDDEN), len(GRADUAL)) == (10, 6)
    t0 = Q.first_joined() if not trial else t
    # no test reads a catalogue record: the parts measured, their text and their text id are the same in both tables
    assert (t0.TCP.values == t.TCP.values).all() and (t0.clustered.values == t.clustered.values).all()
    if not trial:
        assert W["n"] == 844 and W["n_moving"] == 324 and W["decided"] == 102
        assert (W["counts"]["sudden"], W["counts"]["gradual"], W["counts"]["undecided"]) == (44, 58, 222)
        assert W["t1"]["read"] == "no prevailing shape"
        assert W["short"] == ["A07074::AURELIA", "A07074::PIETRO", "A11954.31::LADY MACBETH", "A12030::HUSBAND", "A13843::GRATIANA"]
        assert sorted(other["texts"]) == ["A09214", "A11911"] and other["texts"]["A09214"] == (103, 103) and other["texts"]["A11911"] == (36, 110)
        assert other["elsewhere"] == (14, 8) and 0.42 < other["q005"] < 0.43

    # ---------------- one kind of piece: tests 1 to 3
    def fam_html(r, pc, site, head):
        T, t1 = r["T"], r["t1"]
        Mv = T[T.moves]
        c, cs = r["counts"], r["counts_still"]
        n_still = r["n"] - r["n_moving"]
        cell = lambda k, n_: f"{k:,} ({pct(k / n_)})" if n_ else "0"
        rows1 = [["Parts that move", f"{r['n_moving']:,}", cell(c["sudden"], r["n_moving"]), cell(c["gradual"], r["n_moving"]),
                  cell(c["undecided"], r["n_moving"])],
                 ["Parts that do not move", f"{n_still:,}", cell(cs["sudden"], n_still), cell(cs["gradual"], n_still),
                  cell(cs["undecided"], n_still)]]
        if r["decided"] >= 10:
            t1_text = (f"<p>Among the {r['decided']} moving parts that are read as one or the other, {pct(t1['share'])} are read "
                       f"as sudden (95% interval {pct(t1['lo'])} to {pct(t1['hi'])}; whole plays drawn again {N_BOOT:,} "
                       f"times). <b>Reading by the rule: {t1['read']}.</b> {T1_SENTENCE[t1['read']]}</p>")
        else:
            t1_text = f"<p><b>Reading by the rule: {t1['read']}.</b> {T1_SENTENCE[t1['read']]}</p>"
        # test 2
        nm = r["named"].sort_values(["named", "share"], ascending=[False, False])
        src = dict(SUDDEN + GRADUAL)
        rows2 = [[who(x.character_id), "reversed" if x.named == "sudden" else "developing", src[x.character_id], x.n,
                  "yes" if x.moves else "no", pv(x.p), num(x.R, 2), f"{x.share:.2f}", x.kind,
                  f"after piece {x.cut} of {x.n}", f"{x.cut_place:.2f}"] for x in nm.itertuples()]
        labels = [fix(C.short(t, x.character_id)) + ", " + C.fit(short_title(x.title), 22) for x in nm.itertuples()]
        fig2 = C.bars_svg(labels, nm.share.tolist(), fmt="{:.2f}", ref=0.5, ref_label="half", left=250,
                          marks={i for i, k in enumerate(nm.named) if k == "sudden"})
        short = [f"{fix(C.short(t, cid))} ({int(pc.n_of[t.index[t.character_id == cid][0]])} pieces)" for cid in r["short"]]
        # the reading of a course and the step share are two measures: name the parts for which they point different ways
        odd = nm[((nm.kind == "gradual") & (nm.share > 0.5)) | ((nm.kind == "sudden") & (nm.share < 0.5))]
        two_note = ("<p class=\"muted\">The reading of a course and the step share are two measures (part 3), and they can "
                    "point different ways. The reading sets R against courses made from the part's own fitted line and fitted "
                    "step. The step share sets R against random orders of the part's own pieces."
                    + (" Here they differ for " + join([f"{who(x.character_id)}, read as {x.kind} with a step share of {x.share:.2f}"
                                                         for x in odd.itertuples()]) + "." if len(odd) else "") + "</p>")
        if r["name"] == "words" and not trial:
            assert list(odd.character_id) == ["A14872::DUCHESS"] and odd.kind.iloc[0] == "gradual" and round(float(odd.share.iloc[0]), 2) == 0.68
        t2 = r["t2"]
        if t2 is None:
            t2_text = "<p>Too few of the named parts are long enough for the test.</p>"
        else:
            n_s, n_g = t2["n_sudden"], t2["n_gradual"]
            some = lambda k_: "none" if k_ == 0 else count[k_]
            kinds = lambda lab: join([f"{some(int(((nm.named == lab) & (nm.kind == k)).sum()))} as {k}" for k in ("sudden", "gradual", "undecided")])
            t2_text = (
                f"<p>The mean step share is {t2['mean_sudden']:.2f} for the {count[n_s]} parts named as reversed and "
                f"{t2['mean_gradual']:.2f} for the {count[n_g]} named as developing: a difference of {sg(t2['diff'], 2)}, "
                f"p = {pv(t2['p'])} (one-sided; the two labels dealt again among the {len(nm)} parts {N_DEAL:,} times). By the "
                f"rule the lists are {'<b>borne out</b>' if t2['p'] < 0.05 else '<b>not borne out</b>'}. Of the parts "
                f"named as reversed, the reading of the single course takes {kinds('sudden')}; of those named as "
                f"developing, {kinds('gradual')}.</p>")
        short_text = (f"<p class=\"muted\">Named and in the corpus, but shorter than {MIN_PIECES} pieces and so not measured: "
                      f"{join(short)}. {NOT_IN_CORPUS}.</p>") if short else f"<p class=\"muted\">{NOT_IN_CORPUS}.</p>"
        # test 3
        t3 = r["t3"]
        if t3["n"]:
            rows3 = [["The step as a share of the part (pieces before it, of all pieces)"] + [f"{v:.2f}" for v in t3["share"]],
                     ["The place of the step in the play (0 = start, 1 = end)"] + [f"{v:.2f}" for v in t3["place"]]]
            t3_html = (table(["", "A quarter of the steps fall before", "Half before", "Three quarters before"], rows3, num=(1, 2, 3))
                       + f"<p class=\"muted\">The {t3['n']} moving parts read as sudden. Described, not tested. The cut may "
                         f"fall after the second piece at the earliest and before the last two at the latest.</p>")
        else:
            t3_html = "<p>No moving part is read as sudden.</p>"
        return f"""
<h3>{head}Test 1. Slope or step among the parts that move</h3>
{table(["", "Parts", "Read as sudden", "Read as gradual", "Undecided"], rows1, num=(1, 2, 3, 4))}
<p class="muted">{r['n']:,} clustered parts of {MIN_PIECES} pieces or more. A part moves if at most 5% of {N_ORDERS:,}
random orders of its pieces put its first and last third as far apart as the true order does (the test of RQ34,
plain measure). Sudden: one step describes the course clearly better than a line. Gradual: a line describes it
clearly better than one step. The second row shows how often a part without a clear movement is read as one or
the other.</p>
{t1_text}

<h3>{head}Test 2. The characters that the readings name</h3>
{table(["Part", "Named as", "Source", "Pieces", "Moves", "p of the part", "R", "Step share", "Reading of the course", "Best step", "Its place in the play"], rows2, num=(3, 5, 6, 7, 10))}
<div class="fig">{fig2}</div>
<p class="muted">The step share of each named part: the share of {N_ORDERS:,} random orders of its pieces that give a
smaller R than the true order. Near 1, a step; near 0, a line; with no change it falls anywhere between. The parts
named as reversed are drawn in the accent colour.</p>
{two_note}
{t2_text}
{short_text}

<h3>{head}Test 3. Where the step falls</h3>
{t3_html}"""

    # ---------------- two courses drawn (not fixed in advance)
    main_fam, main_pc = (Mo, mp["pieces"]) if Mo is not None else (W, wp)
    nmm = main_fam["named"]

    def drawn(x, what):
        y = np.asarray(x.course, dtype=float)
        xs = np.arange(1, len(y) + 1)
        return C.line_svg({"course": (xs, y), what: (xs, fitted(y, x.kind, int(x.cut)))}, ylab="place along the line from beginning to end",
                          xlab="piece of the part, in the order of the play", fmt="{:.1f}", xstep=5)

    sud_named = nmm[nmm.moves & (nmm.kind == "sudden")].sort_values("share", ascending=False)
    gra_named = nmm[nmm.moves & (nmm.kind == "gradual")].sort_values("share")
    courses_html = ""
    if len(sud_named) and len(gra_named):
        a, b = gra_named.iloc[0], sud_named.iloc[0]
        courses_html = f"""
<h3>Two courses drawn {nf}</h3>
<div class="fig">{drawn(a, "fitted line")}</div>
<p class="muted">{who(a.character_id)}: {a.n} pieces; step share {a.share:.2f}; read as gradual.</p>
<div class="fig">{drawn(b, "fitted step")}</div>
<p class="muted">{who(b.character_id)}: {b.n} pieces; step share {b.share:.2f}; read as sudden, with the step after
piece {b.cut}, at {b.cut_place:.2f} of the way through the play.</p>
<p>The two figures show what the readings mean. They were chosen after the tests had been run: of the named parts
that move, the one read as gradual with the lowest step share and the one read as sudden with the highest. Each
point is one piece of about 200 words. Its height says how far the piece stands along the line that runs from the
beginning of the part to its end; the line is drawn from the other half of the pieces, so that no piece helps to
place itself.</p>"""

    # ---------------- the texts that are not wholly in English (not fixed in advance)
    T = main_fam["T"]
    in_other = T.TCP.isin(list(other["texts"])).values
    low_by_row = pd.Series(other["low"]).groupby(wp.owner).sum()
    rows_o = [[who(x.character_id), x.n, int(low_by_row.get(x.row, 0)), int(wp.n_of[x.row]), "yes" if x.moves else "no", num(x.R, 2),
               f"{x.share:.2f}", x.kind] for x in T[in_other].sort_values("R", ascending=False).itertuples()]
    sub = test1(T[~in_other])
    # how the two texts were found: the moving parts with the largest R in word frequencies
    top3 = W["T"][W["T"].moves].sort_values("R", ascending=False).head(3)
    found_in_hf = set(top3.TCP) == {"A11911"}
    if not trial and Mo is None:
        assert int(in_other.sum()) == 7 and sub["t1"]["read"] == "no prevailing shape"
    if not trial:
        assert found_in_hf and set(top3.kind) == {"sudden"}
        assert int(low_by_row.get(t.index[t.character_id == "A11954.19::CATHERINE"][0], 0)) == 3
        vm = t[t.TCP == "A07249"].set_index("normalized_name")
        assert (int(vm.n_words["CALISTE"]), int(vm.n_words["CHRISTETA"])) == (373, 124) and "Virgin Martyr" in vm.title.iloc[0]
        assert not t.title.astype(str).str.contains("Lust's Dominion|Maiden's Tragedy|Women Beware", regex=True).any()
    by_shak = lambda lst: sum("Shakespeare, William" in C.author_names(t.author[t.character_id == c].iloc[0]) for c, _ in lst)
    assert (by_shak(GRADUAL), by_shak(SUDDEN)) == (4, 1)
    found_line = (
        f"The {count[len(top3)]} moving parts with the largest R in word frequencies were read after the tests had been run. "
        f"All of them are in one text, <i>{esc(short_title(top3.title.iloc[0]))}</i> ({int(top3.yg.iloc[0])}): "
        f"{join([fix(C.short(t, c)) for c in top3.character_id])}. The step of these parts is the change from Latin to English."
        if found_in_hf else
        "One text of the corpus, <i>Hercules Furens</i> (1561), holds Latin and English.")
    other_html = f"""
<h3>Two texts that are not wholly in English {nf}</h3>
<p>{found_line} That text prints Seneca's Latin together with the English translation, and the project's table
holds both as the speeches of one part. A second text, <i>Pedantius</i>, is a Latin comedy.</p>
{table(["Part", "Pieces", "Word pieces not in English", "Of word pieces", "Moves", "R", "Step share", "Reading of the course"], rows_o, num=(1, 2, 3, 5, 6))}
<p class="muted">The rule was made after these parts had been read. Of the word forms of a piece of 200 words, the
share that is among the 200 commonest forms of the corpus is above {int(other['q005'] * 100) / 100:.2f} for 99.5% of the
{other['n']:,} pieces. A piece is counted as not English when the share is under {Q.ENGLISH_MIN:.2f}, and a text as not
wholly in English when it has at least {Q.OTHER_MIN_PIECES} such pieces. Two texts meet the rule: all
{other['texts']['A09214'][1]} pieces of <i>Pedantius</i> and {other['texts']['A11911'][0]} of the {other['texts']['A11911'][1]}
pieces of <i>Hercules Furens</i>. Elsewhere {other['elsewhere'][0]} pieces in {count[other['elsewhere'][1]]} texts are under the
line, among them Latin verses in civic entertainments and the French of Catherine in <i>Henry the Fifth</i>. The
table lists the measured parts of the two texts{' with their values in the site&rsquo;s space' if Mo is not None else ''}.</p>
<p>Without the {int(in_other.sum())} measured parts of the two texts, test 1 counts {sub['counts']['sudden']} moving parts read
as sudden, {sub['counts']['gradual']} as gradual and {sub['counts']['undecided']} undecided; among the {sub['decided']} that are
read, {pct(sub['t1']['share'])} are sudden (95% interval {pct(sub['t1']['lo'])} to {pct(sub['t1']['hi'])}). The reading is
{sub['t1']['read']}, compared with {main_fam['t1']['read']} for all measured parts. The tests of the rule keep these parts, because they are clustered parts of the
site: each of them has a place on the Map and a cluster.</p>"""

    # ---------------- the speeches without a speech prefix (not fixed in advance; note 4 of the header)
    PX = Q.prefix_check()
    in_parts, in_texts = T.character_id.isin(PX["parts"]).values, T.TCP.isin(PX["texts"]).values
    base, sub_p, sub_t = test1(T), test1(T[~in_parts]), test1(T[~in_texts])
    assert base["counts"] == main_fam["counts"] and base["t1"] == main_fam["t1"]     # with nothing left out: the fixed test again

    def prow(label, n_, x):
        d_ = x["t1"]
        ok = x["decided"] >= 10
        return [label, f"{n_:,}", f"{sum(x['counts'].values()):,}", x["counts"]["sudden"], x["counts"]["gradual"], x["counts"]["undecided"],
                pct(d_["share"]) if ok else "", f"{pct(d_['lo'])} to {pct(d_['hi'])}" if ok else "", d_["read"]]

    held_x, lacks_x = PX["held"], PX["lacks"]
    nm_x = main_fam["named"]
    touched = [c for c in nm_x.character_id if c in PX["parts"]]

    def what_of(c):
        h_, l_ = int(held_x.get(c, 0)), int(lacks_x.get(c, 0))
        bits = ([f"holds {h_:,} words of other parts"] if h_ else []) + ([f"lacks {l_:,} {'' if h_ else 'words '}of its own"] if l_ else [])
        return f"{fix(C.short(t, c))} (the stored part {' and '.join(bits)})"

    reads_p = [x["t1"]["read"] for x in (base, sub_p, sub_t)]
    same_p = len(set(reads_p)) == 1
    read_line = (f"The reading is the same in all three rows: {reads_p[0]}." if same_p else
                 f"The reading is &ldquo;{reads_p[0]}&rdquo; with all parts, &ldquo;{reads_p[1]}&rdquo; without the parts and "
                 f"&ldquo;{reads_p[2]}&rdquo; without the texts.")
    named_line = ("" if not touched else
                  f" Of the {len(nm_x)} named parts of test 2, {count[len(touched)]} "
                  f"{'holds such a speech or lacks one' if len(touched) == 1 else 'hold such a speech or lack one'}: "
                  f"{join([what_of(c) for c in touched])}.")
    stored_line = ("Some speeches are stored under the wrong part or under none (part 4). "
                   + ("Test 1 reads the same without the parts and without the texts concerned." if same_p else
                      f"Test 1 reads &ldquo;{reads_p[0]}&rdquo; with all parts, &ldquo;{reads_p[1]}&rdquo; without the parts concerned "
                      f"and &ldquo;{reads_p[2]}&rdquo; without the texts concerned."))
    prefix_html = f"""
<h3>Speeches without a speech prefix {nf}</h3>
{Q.prefix_note()}
<p><b>What it means for the tests of this page.</b> {int(in_parts.sum())} of the {len(T):,} measured parts hold such a
speech of another part or lack one of their own, and {int(in_texts.sum())} measured parts are in the
{T.TCP[in_texts].nunique()} texts that have such a speech. Test 1 was made again without the parts, and again without
the texts.</p>
{table(["", "Parts measured", "Parts that move", "Read as sudden", "Read as gradual", "Undecided", "Sudden among the decided", "95% interval", "Reading"],
       [prow("All parts (the test as fixed)", len(T), base),
        prow(f"Without the {int(in_parts.sum())} measured parts that hold or lack such a speech", int((~in_parts).sum()), sub_p),
        prow(f"Without every text that has such a speech ({int(in_texts.sum())} measured parts)", int((~in_texts).sum()), sub_t)],
       num=(1, 2, 3, 4, 5, 6, 7))}
<p>{read_line}{named_line}</p>"""
    if not trial and Mo is None:
        assert (int(in_parts.sum()), int(in_texts.sum()), int(T.TCP[in_texts].nunique())) == (137, 239, 101)
        assert reads_p == ["no prevailing shape"] * 3
        assert (sub_p["counts"]["sudden"], sub_p["counts"]["gradual"], sub_t["counts"]["sudden"], sub_t["counts"]["gradual"]) == (38, 49, 30, 46)
        assert touched == ["A20062::BELLAFRONT"] and (int(held_x.get(touched[0], 0)), int(lacks_x.get(touched[0], 0))) == (0, 128)

    # ---------------- the file
    def course_rows(r, rep):
        T_ = r["T"]
        return pd.DataFrame(dict(
            representation=rep, character_id=T_.character_id, title=T_.title, pieces=T_.n, moves=T_.moves, p_of_the_part=T_.p.round(4),
            R=T_.R.round(4), step_share=T_.share.round(3), reading=T_.kind, pieces_before_the_step=T_.cut,
            step_as_share_of_the_part=T_.cut_share.round(3), place_of_the_step_in_the_play=T_.cut_place.round(3),
            named=T_.named.replace({"sudden": "reversed", "gradual": "developing"})))

    frames = ([course_rows(Mo, "site's space")] if Mo is not None else []) + [course_rows(W, "word frequencies")]
    pd.concat(frames).to_csv(OUT / "rq35_courses.csv", index=False, lineterminator="\n")

    # ---------------- sentences that depend on the state of the piece vectors
    w1, w2, wc = W["t1"], W["t2"], W["counts"]
    nmw = W["named"]
    one = lambda cid: nmw[nmw.character_id == cid].iloc[0]
    if not trial:
        assert w2["n_sudden"] == 6 and w2["n_gradual"] == 5 and w2["p"] > 0.4 and abs(w2["diff"]) < 0.02
        assert all(one(c).kind == "gradual" and one(c).moves for c in ("A11978::LEAR", "A11954.34::OTHELLO", "A14872::DUCHESS", "A20062::BELLAFRONT"))
        assert one("A11978::LEAR").share < 0.01 and one("A11954.34::OTHELLO").share < 0.02 and one("A20062::BELLAFRONT").share < 0.02
        assert one("A07018::EDWARD II").kind == "sudden" and one("A07018::EDWARD II").moves and one("A07018::EDWARD II").share > 0.99
        assert one("A11954.31::MACBETH").kind == "sudden" and not one("A11954.31::MACBETH").moves and 0.05 < one("A11954.31::MACBETH").p < 0.06
        assert all(one(c).kind == "undecided" for c in ("A14872::BOSOLA", "A11954.14::LEONTES", "A18596::LORRIQUE", "A06289::EVADNE", "A07064::PIERO"))
        assert all(one(c).moves for c in ("A14872::BOSOLA", "A11954.14::LEONTES", "A18596::LORRIQUE"))
        assert not one("A06289::EVADNE").moves and not one("A07064::PIERO").moves
        assert one("A07018::EDWARD II").cut == 17 and one("A07018::EDWARD II").n == 29 and 0.63 < one("A07018::EDWARD II").cut_place < 0.65
        assert one("A20062::BELLAFRONT").cut == 12 and one("A20062::BELLAFRONT").n == 14
    words_line = (
        f"With the frequencies of the 200 commonest word forms in place of the model's vectors: of the {W['n']:,} clustered "
        f"parts of {count[MIN_PIECES]} pieces or more, {W['n_moving']} move between their beginning and their end by the test "
        f"of RQ34. Of these, {wc['sudden']} ({pct(W['shares']['sudden'])}) are read as sudden, which means that one step "
        f"describes their course clearly better than a line; {wc['gradual']} ({pct(W['shares']['gradual'])}) are read as "
        f"gradual; and {wc['undecided']} ({pct(W['shares']['undecided'])}) cannot be read either way. Among the "
        f"{W['decided']} that can be read, {pct(w1['share'])} are sudden (95% interval {pct(w1['lo'])} to {pct(w1['hi'])}), so "
        f"neither shape prevails. Bradbrook's sentence that the process &ldquo;is never graduated&rdquo; is not borne out "
        f"by these figures, and neither is its opposite. The characters that Bradbrook and Doran name as reversed and "
        f"those that Richardson, Bradbrook and Doran name as developing are not told apart (mean step share "
        f"{w2['mean_sudden']:.2f} against {w2['mean_gradual']:.2f}, p = {pv(w2['p'])}); {count[len(W['short']) - 1]} of the ten "
        f"named as reversed are too short to be measured. The three parts with the clearest step are in a text that "
        f"prints Latin beside English, and their step is the change of language."
    ) if not trial else "The word frequencies on this trial page are made up."
    if not trial:
        assert sum(1 for c in W["short"] if c in dict(SUDDEN)) == 4 and "A11954.31::LADY MACBETH" in W["short"]
    rating = R["rating"]
    if Mo is None:
        state_line = ("The run that makes them is prepared (see RQ34) and should take about ten minutes on the project's server"
                      if file is None else "A file of piece vectors exists but cannot be used (part 1)")
        finding = (
            f"The register asks whether, when a character changes, the pieces of its part show a slope or a single jump. "
            f"For the site's space that cannot be tested yet: the site has one vector for each part, and the question "
            f"needs vectors for pieces of a part. {state_line}; until then the rating is &ldquo;not yet testable&rdquo;. "
            f"{words_line} These figures describe the commonest words. They are not the site's space and they do not "
            f"rate the question. {stored_line}")
        verdict_text = (
            "By the rule fixed in advance: the question is about the site's space, and "
            + ("no vector for a piece of a part exists yet. " if file is None else f"the file of piece vectors cannot be used ({esc(file['void'])}). ")
            + "The tests made with word frequencies are reported beside the rating and cannot set it. When the piece "
              "vectors have been made and pass their check, the script sets the rating by the rule of part 3: strong if "
              "the step share tells the two named lists apart and test 1 reads the same in the site's space and in both "
              "checks; promising or weak otherwise.")
    else:
        m1, m2, mc = Mo["t1"], Mo["t2"], Mo["counts"]
        valid, stable = R["valid"], R["stable"]
        finding = (
            f"In the site's space, {Mo['n_moving']:,} of the {Mo['n']:,} clustered parts of {count[MIN_PIECES]} pieces or more "
            f"move between their beginning and their end. Of these, {mc['sudden']} ({pct(Mo['shares']['sudden'])}) are read "
            f"as sudden (one step describes their course clearly better than a line), {mc['gradual']} "
            f"({pct(Mo['shares']['gradual'])}) as gradual, and {mc['undecided']} ({pct(Mo['shares']['undecided'])}) cannot be read "
            f"either way. Among the {Mo['decided']} that can be read, {pct(m1['share'])} are sudden (95% interval "
            f"{pct(m1['lo'])} to {pct(m1['hi'])}): {m1['read']}. "
            + (f"Mean step share is {m2['mean_sudden']:.2f} for parts named as reversed and "
               f"{m2['mean_gradual']:.2f} for those named as developing. The one-sided test of a larger "
               f"step share in the reversed group gives p = {pv(m2['p'])}. " if m2 else
               "Too few named parts qualify to compare their step shares. ") + stored_line)
        why = ("the step shares support the predicted ordering of the named groups" if valid else
               "the step shares do not support the predicted ordering of the named groups")
        why += (" and test 1 reads the same in the site's space and in both checks" if stable
                else " and test 1 does not read the same in the site's space and in both checks")
        verdict_text = f"By the rule fixed in advance: {why} ({join(R['reads'])})."

    # ---------------- part 4
    if Mo is not None:
        ck = R["checks"]
        rows_ck = [[name.capitalize(), f"{x['n']:,}", f"{x['n_moving']:,}", x["counts"]["sudden"], x["counts"]["gradual"], x["counts"]["undecided"],
                    pct(x["t1"]["share"]) if x["decided"] >= 10 else "", x["t1"]["read"]]
                   for name, x in [("the site's space", Mo)] + [(c["name"], c) for c in ck]]
        checks_html = f"""
<h3>The checks</h3>
{table(["Representation", "Parts", "Parts that move", "Sudden", "Gradual", "Undecided", "Sudden among the decided", "Reading of test 1"], rows_ck, num=(1, 2, 3, 4, 5, 6))}
<p class="muted">Test 1 is stable if it has the same reading in all three rows. Pieces of twice the size: parts of
at least {MIN_DOUBLE} such pieces.</p>"""
        results = ("<p>The tests were made twice: in the site's space, which the question is about, and with word "
                   "frequencies, which were the only measure before the piece vectors existed.</p>"
                   + fam_html(Mo, mp["pieces"], True, "The site's space. ") + checks_html + fam_html(W, wp, False, "Word frequencies. "))
    else:
        results = ("<p>The tests below were made with word frequencies, the only representation of a piece that exists "
                   "now: each piece of 200 words is described by how often it uses each of the 200 commonest word forms "
                   "of the corpus. This is another measure than the site's, so the tables show what can be said now and "
                   "do not answer the register's question.</p>" + fam_html(W, wp, False, ""))

    first_html = "" if trial else Q.first_runs_note(
        "No test of this study reads a catalogue record: the tests use the list of clustered parts, their text and "
        "their text id, and the script checks that these are the same in both tables. The first runs and the runs "
        "for this page therefore give the same figures. Titles and years on this page are those of the corrected "
        "records.")
    read_now = ("" if trial else
                "Read as single parts with word frequencies: Lear and Othello are read as gradual, with step shares of "
                f"{one('A11978::LEAR').share:.2f} and {one('A11954.34::OTHELLO').share:.2f}, which is what Bradbrook and Doran say of "
                "them, and so is the Duchess of Malfi. Edward II, whom Doran names with her, is read as sudden: his course "
                f"has one step after piece {one('A07018::EDWARD II').cut} of {one('A07018::EDWARD II').n}, at "
                f"{one('A07018::EDWARD II').cut_place:.2f} of the way through the play. Macbeth's course is read as sudden as "
                f"well, but his part does not move by the test of RQ34 (p = {pv(one('A11954.31::MACBETH').p)}). Of the six "
                "parts named as reversed that are long enough, none is read as sudden. Bellafront is read as gradual; "
                f"her best step would fall after piece {one('A20062::BELLAFRONT').cut} of {one('A20062::BELLAFRONT').n}. Bosola, "
                "Leontes and Lorrique move and cannot be read either way; Evadne and Piero do not move.")

    body = f"""
{Q.trial_note()}<div class="finding"><b>Finding.</b> {finding}</div>

<h2>1. Question and claim</h2>
<p>RQ35 (status OPEN): {q(REGISTER)}</p>
<p><b>The readings.</b> The register sets two views against each other; they are quoted in part 6. Richardson
explains the change of Macbeth by &ldquo;the rise and progress of a ruling passion&rdquo;, a change by degrees.
Bradbrook holds that the characters of Elizabethan tragedy are &ldquo;instantaneously swung from one attitude to
its opposite&rdquo; and that &ldquo;the process is never graduated&rdquo;, and she names reversed characters in a
note. Doran reads sudden changes as a convention of construction and sets Leontes, whose jealousy &ldquo;appears
suddenly&rdquo;, against Othello. The register infers that Richardson predicts a slope and Bradbrook a jump.</p>
<p><b>Claim tested:</b> where the speech of a part changes in the course of a play, it changes in one step and not
by degrees. <b>Counts for it:</b> among the moving parts that can be read, sudden prevails; the characters named
as reversed have a clearer step than those named as developing. <b>Counts against it:</b> gradual prevails, or
neither does; the two named lists are not told apart.</p>
<p><b>What the measure is, and what it is not.</b> Each piece of a part gets one number: how far it stands along
the line from the beginning of the part to its end. A slope is a course that rises evenly; a step is a course
with one level up to a point and another level after it. Bradbrook writes about a change of attitude: the miser
who becomes generous, the whore who becomes chaste. The measure sees speech in pieces of about 200 words. It can
find a step only where at least two pieces stand on either side of it, so a repentance in the last 400 words of
a part is out of its reach. A step in speech can also have other causes than a change of heart: another person
addressed, another kind of scene, and in one text another language (part 4).</p>
{Q.file_note(file)}
<p><b>What had been seen before the rules were fixed.</b> The numbers of parts by length. The pages of the
readings. The plot sentences of the catalogue that speak of repentance or conversion; a list of reformed
characters by rule from those sentences was given up, because the sentences do not say reliably who repents. No
course of any part had been computed in any representation. The code was tried on made-up vectors only. One thing
was changed after that trial and before the rules were fixed: the score that compares named parts. Its first
form depended on the length of a part where nothing but chance was in the vectors, so the step share took its
place (part 3). The rules were committed to the repository (commit {Q.RULES_COMMIT}) before the first test on the
real texts.</p>
{first_html}

<h2>2. Route through the site</h2>
<p><b>Character pages.</b> A character page prints the whole part under &ldquo;Full speech&rdquo;, in the order in
which the table stores it, which is not the order of the play
(<a href="rq34-change-within-a-play.html">RQ34</a>, part 4). The course of a part cannot be read from its page.</p>
<p><b>The <a href="../interactive_clusters__archetype.html">Map</a> and the
<a href="../cluster_evidence.html">cluster pages</a></b> show one point for each part. Here the course of the {main_fam['n']:,} clustered parts of
{count[MIN_PIECES]} pieces or more can be examined in the results and data file.</p>
<p><b>File of this study:</b> <a href="rq35_courses.csv">rq35_courses.csv</a> (one row for each measured part in each representation: its
number of pieces, whether it moves, R, its step share, the reading of its course, and where its best step
falls).</p>

<h2>3. Case selection rule</h2>
<p>All of this part was fixed before any test was run (the header of the script, commit {Q.RULES_COMMIT}).</p>
<p><b>Pieces and movement:</b> as in <a href="rq34-change-within-a-play.html">RQ34</a>. <b>Parts measured:</b> the
site's clustered parts of at least {MIN_PIECES} pieces. <b>Moving parts:</b> those that move in the plain measure
of RQ34 (at most 5% of {N_ORDERS:,} random orders of the pieces give as large a distance between the first and the
last third).</p>
<p><b>The course of a part.</b> So that a piece does not help to draw the line it is measured on, the pieces are
split by place into odd and even. The line for the odd pieces runs from the mean of the even pieces of the first
third to the mean of the even pieces of the last third, and the reverse. The number of a piece is its inner
product with the line of the other half, minus the mean of that number over its own half.</p>
<p><b>Two descriptions.</b> <i>Line:</i> the course as a straight line over the pieces, by least squares.
<i>Step:</i> one level up to a cut and another after it; the cut may fall after the second piece at the earliest
and before the last two at the latest. R is the logarithm of the squared error of the line divided by that of
the step: a large R says that one step describes the course better than a line.</p>
<p><b>Reading R for one part.</b> {N_SIM:,} courses are made from the fitted line with its errors in random order,
and {N_SIM:,} from the fitted step with its errors in random order. <i>Sudden:</i> R is above 95% of the courses
made from the line and not among the lowest 5% of those made from the step. <i>Gradual:</i> R is among the lowest
5% of the courses made from the step and not above 95% of those made from the line. <i>Undecided:</i>
otherwise.</p>
<p><b>The step share</b> compares parts of different length. It is the share of {N_ORDERS:,} random orders of a
part's own pieces that give a smaller R than the true order; for each order the course is made afresh. With no
change at all it falls anywhere between 0 and 1 with equal chance, whatever the length of the part; a step moves
it towards 1 and a line towards 0.</p>
<p><b>The tests.</b> <i>Test 1:</i> among the moving parts, the shares read as sudden, gradual and undecided;
among the decided ones the share read as sudden, with a 95% interval from {N_BOOT:,} resamples of whole plays. The
reading is &ldquo;sudden prevails&rdquo; if the interval lies above one half, &ldquo;gradual prevails&rdquo; if
it lies below, otherwise &ldquo;no prevailing shape&rdquo;. <i>Test 2:</i> the characters that the readings name,
whether they move or not. Reversed: Bosola, Evadne, Piero, Lorrique, Pietro and Aurelia (Bradbrook, p. 62,
note 1), Gratiana and Bellafront (Bradbrook, p. 62), Leontes and the Husband of <i>A Yorkshire Tragedy</i>
(Doran, p. 253). Developing: Macbeth (Richardson, pp. 36, 68; Bradbrook, p. 61), Lear and Lady Macbeth
(Bradbrook, p. 61), the Duchess of Malfi and Edward II (Doran, p. 257), Othello (Doran, p. 253). The statistic is
the mean step share of the first list minus that of the second; the two labels are dealt again among the named
parts {N_DEAL:,} times (one-sided p). The lists are &ldquo;borne out&rdquo; if p is below 0.05. <i>Test 3:</i> for
the moving parts read as sudden, where the step falls. Described, not tested.</p>
<p><b>Checks, for the model's pieces:</b> test 1 with the unadjusted vectors and with pieces of twice the size.</p>
<p><b>Rating.</b> Only the site's space can rate the question. &ldquo;Not yet testable&rdquo; while the piece
vectors do not exist or fail their check. Then: the measure is <i>valid</i> if test 2 is borne out in the site's
space, and test 1 is <i>stable</i> if it has the same reading in the site's space and in both checks. Strong if
valid and stable. Promising if valid but not stable, or if not valid but stable with a prevailing shape. Weak
otherwise.</p>

<h2>4. Results {tag('new')}</h2>
{Q.order_note()}
{results}
{courses_html}
{other_html}
{prefix_html}

<h2>5. Characters</h2>
<p>The named characters are listed in test 2 of part 4, each with a link to its page. {read_now}
A value for one part is unstable, and these readings of single parts are not tests.</p>

<h2>6. Criticism</h2>
<blockquote>{BRAD_61}<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (1935), p. 61</cite></blockquote>
<blockquote>{BRAD_62}<cite>Bradbrook, p. 62. Her note 1 to this sentence: &ldquo;{BRAD_62_NOTE}&rdquo;</cite></blockquote>
<blockquote>{BRAD_62_MASK}<cite>Bradbrook, p. 62</cite></blockquote>
<p>Bradbrook's first passage is the claim of test 1: where a character changes, the change is complete and
without stages. Her note supplies most of the list of reversed characters in test 2. Her last sentence gives the
reason she sees: a fixed type can be replaced by another type, and it cannot be modified.</p>
<blockquote>{DORAN_253_S}<cite>Madeleine Doran, <i>Endeavors of Art</i> (1954), p. 253, on a scene of <i>A Yorkshire Tragedy</i></cite></blockquote>
<blockquote>{DORAN_253}<cite>Doran, p. 253</cite></blockquote>
<p>Doran does not deny the sudden changes. She reads them as a short way of building a play: the change stands for
a longer process that the play does not show. She gives one pair for test 2, Leontes (sudden) against Othello
(a movement). On her reading a sudden change is a matter of how much of the process is staged, so a measure of
speech should find it in the parts she names, if it can find it at all.</p>
<blockquote>{RICH_35}<cite>William Richardson, <i>Essays on Some of Shakespeare's Dramatic Characters</i>, fifth edition (1797), pp. 35&ndash;36</cite></blockquote>
<blockquote>{RICH_68}<cite>Richardson, p. 68</cite></blockquote>
<p>Richardson's essay on Macbeth follows a change through its stages, which is why the register takes him as the
voice for a slope. He writes about one character of Shakespeare. Bradbrook, on her p. 61, also makes Shakespeare
the exception: Lear, Macbeth and Lady Macbeth &ldquo;may be said in some sense to develop&rdquo;. The two
therefore agree on Macbeth, and they differ on what is usual outside Shakespeare, which is the matter of
test 1.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@. The course of every measured part: <a href="rq35_courses.csv">rq35_courses.csv</a>.
The order of every part: <a href="play_order.csv">play_order.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> {'Not settled. The register asks about the site&rsquo;s space, and that test waits for the piece vectors. With word frequencies, neither a step nor a slope prevails among the parts that can be read, and the measure does not tell the characters named as reversed from those named as developing. Two thirds of the moving parts cannot be read either way.' if Mo is None else esc(T1_SENTENCE[Mo['t1']['read']]) + ' The rating in part 9 says how far this can be relied on.'}</p>
<p><b>How many parts can be read?</b> In the primary comparison, {int(main_fam['T'].n.between(12,20).sum()):,}
of {main_fam['n']:,} measured parts have twelve to twenty pieces. Among the {main_fam['n_moving']:,} parts that
move, {main_fam['decided']:,} have a course that can be classified as sudden or gradual. A wide interval around
the share of sudden courses can reflect few classified parts as well as similar frequencies of the two shapes.</p>
<p><b>A step in speech is not a reversal of character.</b> The speech of a part can change at one point because
the part begins to address other persons, because the play turns from one kind of scene to another, or because
prose gives way to verse. In <i>Hercules Furens</i> it changes because the language changes. The measure cannot
tell these from a change of heart.</p>
<p><b>The stored text.</b> {stored_line} The figures are in part 4.</p>
<p><b>Short reversals are out of reach.</b> The step may not fall inside the first two or the last two pieces, and
a piece is about 200 words. The conversions that Bradbrook describes can take a few lines near the end of a part.
A part that repents in its last speech has no step that this measure can find.</p>
<p><b>The named lists are short and uneven.</b> Of the ten characters named as reversed, {count[sum(c in dict(SUDDEN) for c in main_fam['short'])]} fall below the primary comparison’s minimum length. Bradbrook's note names three more whose plays the corpus does not hold. Of the six named as developing, {count[sum(c in dict(GRADUAL) for c in main_fam['short'])]} fall below the minimum. The two lists also differ in more than the kind of change: {count[by_shak(GRADUAL)]} of
the six named as developing are in plays by Shakespeare, and {count[by_shak(SUDDEN)]} of the ten named as reversed. A
difference between the lists would not have separated the kind of change from the dramatist.</p>
<p><b>The length of a part.</b> R itself depends on the number of pieces: with few pieces a step fits a course of
pure chance better than with many. The comparison of the named parts uses the step share, which the trial on
made-up vectors showed to be free of that (the header of the script gives the figures).</p>
<p><b>What was not tested.</b> Whether the steps found are changes of the character and not of its situation.
{'Whether a part changes by a step or a slope in the site&rsquo;s space also remains untested.' if Mo is None else ''}
More than one step in a part. Parts shorter than twelve pieces, which are most parts of the corpus.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: the {main_fam['n']:,} clustered parts of {count[MIN_PIECES]} pieces or more in the primary comparison; the named characters are taken from the readings, with pages"),
    ("Tests fixed before they were run", f"Yes: tests 1 to 3, the checks and the rating rule were committed (commit {Q.RULES_COMMIT}) before any test was run on the real texts. The additions are marked"),
    ("Result clear of chance", (f"With word frequencies: test 1, {pct(w1['share'])} of the decided parts are sudden, and the interval ({pct(w1['lo'])} to {pct(w1['hi'])}) includes one half; test 2, p = {pv(w2['p'])}" if not trial else "Made-up numbers") + ("" if Mo is None else f". In the site's space: test 1, {pct(m1['share'])} ({pct(m1['lo'])} to {pct(m1['hi'])}); test 2, p = {pv(m2['p']) if m2 else 'not measured'}")),
    ("Stable across clustering runs", "No test uses the clusters"),
    ("The same in both spaces", "Not yet known: the site's space cannot be tested until the piece vectors exist" if Mo is None else f"Test 1 in the site's space, with the unadjusted vectors and with pieces of twice the size: {join(R['reads'])}"),
    ("Engages named criticism", "Yes: Bradbrook, Doran and Richardson, quoted with pages; the characters they name are test 2"),
    ("Sources checked", "The three books read again on the page on 8 December 2026. The register read again"),
], (rating, verdict_text))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq35_drift_or_reversal.py</code> (with <code>common.py</code>,
<code>pieces.py</code> and <code>playorder.py</code>). About one minute with word frequencies. It writes nothing
to the data folder.</li>
<li>Piece vectors: <code>{Q.EMBED_SCRIPT}</code>, on the machine that made the site's embeddings; see
<a href="rq34-change-within-a-play.html">RQ34</a>. The same file serves RQ34 to RQ37.</li>
<li>Criticism: M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (Cambridge: Cambridge
University Press, 1935; reprint of 1966), pp. 61&ndash;62. Madeleine Doran, <i>Endeavors of Art: A Study of Form
in Elizabethan Drama</i> (Madison: University of Wisconsin Press, 1954), pp. 253, 257. William Richardson,
<i>Essays on Some of Shakespeare's Dramatic Characters. To Which Is Added, an Essay on the Faults of
Shakespeare</i>, fifth edition (London: J. Murray and S. Highley, 1797; the year is that of the title page of the
copy read), pp. 35&ndash;36, 68.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ35, read on 8 December 2026.</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    n_fig = part4.count('<div class="fig">')
    in_words = lambda k_: count[k_] if k_ < len(count) else str(k_)
    body = body.replace("@TAB@", in_words(part4.count("<table"))).replace("@FIG@", "one figure" if n_fig == 1 else f"{in_words(n_fig)} figures")
    if trial:
        C.OUT_DIR = OUT
    C.page(SLUG, "When a part changes, is the change gradual or sudden?", "RQ35", body, "RQ35")
    return locals()


if __name__ == "__main__":
    main()
