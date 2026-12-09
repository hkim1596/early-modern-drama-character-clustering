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

Note added after the first runs (8 December 2026). No rule above was changed.
  The tests were first run directly after the rules were committed, on the table as it was
  first joined: the numbers of parts given above (368 women's, 975 men's, 216 plays with
  both) are those of that table. Later the same day the catalogue records of 23 texts were
  corrected (PROVENANCE_LOG Entry 022), which gives a role line, and so a gender by the rule,
  to more parts: 376 women's and 994 men's parts, 220 plays with both. The page reports the
  tests on the corrected records. The script makes them once more on the table as first
  joined (pieces.first_joined) and the page says where the two differ.

Additions after the first runs. Not fixed in advance; each is marked so on the page.
  1. How much of the spread V in word frequencies comes from counting words in pieces of 200
     (dealt_check). Added when the comparison of V had been seen (women's parts larger,
     p = 0.0025) and called for an explanation. The words of every part are dealt at random
     among its pieces; the deals are random, so the check is made with three seeds and the
     page gives all three.
  2. The parts that Sinfield names, in word frequencies (V, J, and what the order of the
     words adds), because test 3 cannot be made before the piece vectors exist.
  3. The comparison of V without the two texts that are not wholly in English
     (pieces.other_language; found while the results of RQ35 were read).
  4. The comparison of women's with men's parts without the parts, and without the texts,
     that have a speech without a speech prefix in the wrong part or in no part
     (pieces.prefix_check; found while RQ37 was written).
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
    # the same tests with the genders of the table as first joined (the note of the header)
    R["first"] = None if Q.made_up() else family(wp, Q.word_vectors(wp), Q.first_joined(), "words", rows,
                                                 Q.band_of(wp.n_of[rows]))
    # how much of the spread in word frequencies comes from counting (added after the first runs)
    R["dealt"] = None if Q.made_up() else dealt_check(wp, t, rows, Q.band_of(wp.n_of[rows]))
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


# ----------------------------------------------------------------------
# Additions made after the first runs (not fixed in advance)
# ----------------------------------------------------------------------
DEAL_SEEDS, N_DEAL = (36, 37, 38), 20


def dealt_check(wp, t, rows, band):
    """How much of the spread V of a part in word frequencies comes from counting words in
    pieces of 200. For each of three seeds: the words of every part are dealt at random among
    its pieces 20 times (pieces.dealt_spread); `dealt` is the mean spread that gives, and
    `excess` = V - dealt is what the order of the words adds. Women's against men's parts as
    in test 1, for both. D: the three values for every measured part."""
    g = t.gender.values[rows]
    m = np.isin(g, ["female", "male"])
    out = []
    for s in DEAL_SEEDS:
        D = Q.dealt_spread(wp, rows, n_deal=N_DEAL, seed=s)
        D["band"] = band
        res = dict(seed=s, V=float(D.V.mean()), dealt=float(D.dealt.mean()), excess=float(D.excess.mean()),
                   D=D[["V", "dealt", "excess"]].copy())
        for col in ("dealt", "excess"):
            c = (D[col] - D.groupby("band")[col].transform("mean")).values
            res[col + "_test"] = Q.within_play_test(c[m], g[m] == "female", t.TCP.values[rows][m], N_SHUFFLE, 36)
        out.append(res)
    return out


def without_texts(r, texts, measure, seed):
    """Test 1 for one measure as if the texts given were not in the corpus: their parts are left
    out, and the means of the bands of length are taken again without them."""
    T = r["T"]
    K = T[~T.TCP.isin(list(texts))]
    c = K[measure] - K.groupby("band")[measure].transform("mean")
    g = K.gender.isin(["female", "male"]).values
    return Q.within_play_test(c.values[g], (K.gender == "female").values[g], K.TCP.values[g], N_SHUFFLE, seed)


def without_rows(r, drop, measure, seed):
    """Test 1 for one measure as if the rows of r["T"] marked in `drop` were not in the corpus:
    they are left out, and the means of the bands of length are taken again. With nothing
    dropped it gives the fixed test again."""
    K = r["T"][~np.asarray(drop)]
    c = K[measure] - K.groupby("band")[measure].transform("mean")
    g = K.gender.isin(["female", "male"]).values
    return Q.within_play_test(c.values[g], (K.gender == "female").values[g], K.TCP.values[g], N_SHUFFLE, seed)


# ----------------------------------------------------------------------
# The page
# ----------------------------------------------------------------------
REGISTER = ("Do female parts cross between clusters more often than male parts of the same size, and along recurring "
            "routes?")
SINF_53 = ("Desdemona is a disjointed sequence of positions that women are conventionally supposed to occupy. The bold "
           "Desdemona of the opening romantic initiative is one possible position&mdash;we see it also in Rosalind in "
           "<i>As You Like It</i>, Jessica in <i>The Merchant of Venice</i>, Perdita in <i>The Winter's Tale</i>. The "
           "nagging spouse is another.")
SINF_53_B = ("How this happens might be elaborated through action, dialogue, and soliloquy. It may not be easy, but "
             "Shakespeare is reckoned to be good at this sort of thing&mdash;in Othello's case, we may observe his "
             "changing attitudes in considerable detail.")
SINF_54 = ("Desdemona has no character of her own; she is a convenience in the story of Othello, Iago, and Venice.")
SINF_54_C = ("Like Desdemona, Cressida is organized to suit her role in the story of the men. A character is not a "
             "character when she or he is needed to shore up a patriarchal representation.")
SINF_56 = ("In this way, virtually the same pattern is presumed for Lady Macbeth as for Desdemona: initial bold behavior "
           "is succeeded eventually by a reversion to &ldquo;feminine&rdquo; passivity, with an episode of nagging the "
           "husband in between.")
BRAD_58 = ("The women of Elizabethan drama may be divided into the chaste and the unchaste. It was a masculine drama, "
           "as befitted the predominantly masculine audience.")
MEASURE_NAME = {
    "A": "A, switching: share of neighbouring pieces in different clusters",
    "S": "S, spread over clusters: chance that two pieces lie in different clusters",
    "O": "O, order: A minus S",
    "B": "B, beginning and end in different clusters",
    "V": "V, spread without clusters: mean squared distance of a piece from the mean of the part",
    "J": "J, neighbouring pieces against all pairs of pieces",
}
DES = "A11954.34::DESDEMONA"
# The three passages of Desdemona that Sinfield quotes (pp. 52-53), as the corpus text has them, with the
# piece of 200 words in which each begins; then her last words in the play.
DES_QUOTES = [
    ("if I be left behind / A Moth of Peace, and he go to the War, / The Rites for why I love him, are bereft me", 1,
     "to the Senate (1.3). Sinfield quotes the passage for the bold Desdemona of the opening (p. 52)"),
    ("My Lord shall never rest, / I'll watch him tame, and talk him out of patience; / His Bed shall seem a School, his Board a Shrift", 3,
     "to Cassio (3.3). Sinfield quotes it for the wife who tries to manage her husband, the position he calls the "
     "nagging spouse (pp. 52&ndash;53)"),
    ("those that do teach young Babes / Do it with gentle means, and easy tasks. / He might have chid me so: for in good faith / "
     "I am a Child to chiding.", 10,
     "to Iago, after Othello has abused her (4.2). Sinfield quotes it for her acquiescence; the last of his three "
     "positions is the Desdemona who submits (p. 53)"),
]
DES_LAST = ("No body: I my self, farewell: / Commend me to my kind Lord: o farewell.", 14)
DES_AFTER = "What wouldst write of me"            # in the stored text this follows her last words; in the play it is in 2.1


def main():
    import re
    R = compute()
    t, names = R["t"], R["names"]
    W, Mo, file, F = R["words"], R["model"], R["file"], R["first"]
    trial = Q.made_up()
    OUT = Q.out_dir()
    esc, table, tag = C.esc, C.table, C.tag
    pct, sg, num, pv, join = Q.pct, Q.sg, Q.num, Q.pv, Q.join
    nf = tag("new") + " <span class='muted'>not fixed in advance</span>"
    q = lambda s_: f"&ldquo;{esc(s_)}&rdquo;"
    who = lambda cid: C.who(t, cid)
    count = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
             "seventeen eighteen nineteen twenty").split()
    wp = Q.word_pieces()
    mp = Q.load_model_pieces()
    other = Q.other_language()
    wrong = Q.wrong_records()

    # ---------------- facts that the page states in words
    assert len(t) == 9638 and int(t.clustered.sum()) == 6466
    n_gender = (int((t.gender[t.clustered] == "female").sum()), int((t.gender[t.clustered] == "male").sum()))
    assert n_gender == (993, 2235)
    no_line = [c for c, _, _ in NAMED if not isinstance(t.role_line[t.character_id == c].iloc[0], str)]
    assert no_line == ["A11954.34::DESDEMONA", "A11954.25::CRESSIDA", "A11954.34::OTHELLO"]
    assert t.gender[t.character_id == "A11954.31::LADY MACBETH"].iloc[0] == "female"
    wv, wj = W["tests"]["V"], W["tests"]["J"]
    cl, Tm = t[t.clustered], W["T"]
    med = (float(cl.n_words[cl.gender == "female"].median()), float(cl.n_words[cl.gender == "male"].median()))
    npc = (float(Tm.n[Tm.gender == "female"].mean()), float(Tm.n[Tm.gender == "male"].mean()))
    if not trial:
        assert (W["n"], W["women"], W["men"]) == (2407, 376, 994) and (wv["plays"], wv["n1"], wv["n0"]) == (220, 348, 692)
        assert (F["women"], F["men"], F["tests"]["V"]["plays"]) == (368, 975, 216)
        assert wv["diff"] > 0 and wv["p"] < 0.01 and wv["lo"] > 0 and wj["p"] > 0.10
        assert F["tests"]["V"]["diff"] > 0 and F["tests"]["V"]["p"] < 0.01 and F["tests"]["J"]["p"] > 0.10
        # the eight texts whose role list is still wrong: none of their measured parts has a gender
        Tw = W["T"]
        assert len(wrong) == 8 and not Tw.gender[Tw.TCP.isin(wrong)].isin(["female", "male"]).any()
        # a known error of the gender rule: a man tagged as a woman because the line of the role list runs on
        lys = t[t.character_id == "A16527.3::LYSIMACHUS"].iloc[0]
        assert lys.gender == "female" and "Queen" in lys.role_line and "mother" in lys.role_line and "captain" in lys.role_line
        assert lys.title == "The Alexandraean Tragedy" and lys.author == "Alexander, William"
        assert Tw.gender[Tw.character_id == "A16527.3::LYSIMACHUS"].iloc[0] == "female"
        # women's parts are shorter, among the clustered parts and among the measured ones
        assert med == (778.0, 910.0) and round(npc[0], 1) == 10.1 and round(npc[1], 1) == 12.0
        # most clustered parts, and most women's parts, are shorter than six pieces
        assert W["n"] < 0.5 * 6466 and W["women"] < 0.5 * n_gender[0]
    # seven First Folio texts of the clustered set have no catalogue record in the table
    fol = t[t.TCP.astype(str).str.startswith("A11954.") & t.clustered]
    no_rec = sorted(k for k, g_ in fol.groupby("TCP") if g_.roles.isna().all())
    assert len(no_rec) == 7 and {"A11954.34", "A11954.25"} <= set(no_rec) and "A11954.31" not in no_rec
    Q.published("rq27-female-roles", "Women's parts form a region of their own, and it is not a narrower one.")

    # ---------------- one kind of piece
    def test_rows(r, measures):
        rows = []
        for m in measures:
            d, e = r["tests"][m], r["tests_d"][m]
            dg = 4 if m != "V" or r["name"] != "words" else 1
            rows.append([MEASURE_NAME[m], num(r["means"][m]["female"], dg), num(r["means"][m]["male"], dg), sg(d["diff"], dg),
                         f"{sg(d['lo'], dg)} to {sg(d['hi'], dg)}", pv(d["p"]), sg(e["diff"], dg), pv(e["p"])])
        return rows

    HEAD = ["Measure", "Women's parts: mean", "Men's parts: mean", "Women's minus men's, inside plays", "95% interval", "p",
            "The same with the distance from the play held equal", "p"]

    def counts_note(r):
        d = r["tests"][r["measures"][0]]
        return (f"{r['n']:,} clustered parts of {count[MIN_PIECES]} pieces or more; {r['women']:,} are women's parts and {r['men']:,} men's "
                f"by the gender rule, and the others have no line in the catalogue's roles or no gendered word in it. The "
                f"comparison is made inside the {d['plays']} plays that have measured parts of both ({d['n1']} women's and "
                f"{d['n0']} men's parts); each measure is taken minus its mean over the measured parts in the same band of "
                f"length. p: the two labels dealt again among the parts of each play {N_SHUFFLE:,} times, two-sided. "
                f"Interval: whole plays drawn again 2,000 times.")

    def decade_html(r):
        key = r["decade_measure"]
        rows = [[f"{d}s", nf_, num(f, 4 if key == "A" else 1), nm_, num(m_, 4 if key == "A" else 1)]
                for d, nf_, f, nm_, m_ in r["decades"] if nf_ >= 10 and nm_ >= 10]
        return (table(["Decade of first performance", "Women's parts", f"Mean {key}", "Men's parts", f"Mean {key}"], rows, num=(1, 2, 3, 4))
                + f"<p class=\"muted\">Decades with at least ten measured parts of each. {key} as measured, not centred by "
                  f"length. Described, not tested.</p>")

    def model_html(r):
        u = r["usable"]
        rt = r["routes"]
        cn = lambda k: C.clink(names, k)
        rows_r = []
        for g, lab in (("female", "Women's parts"), ("male", "Men's parts")):
            x = rt[g]
            rows_r.append([lab, x["n"], f"{x['share']:.3f}" if x["n"] >= 10 else "", f"{x['chance']:.3f}" if x["n"] >= 10 else "",
                           pv(x["p"]) if x["n"] >= 10 else "too few",
                           "; ".join(f"{cn(a)} to {cn(b)}: {c_} ({rev} the other way)" for a, b, c_, rev in x["top"])])
        rows_n = []
        for cid, g, src in NAMED:
            if cid in r["named"]:
                x = r["named"][cid]
                rows_n.append([who(cid), src, x["n"], cn(x["own"]), " ".join(str(c_) for c_ in x["seq"]), f"{x['A']:.2f}", f"{x['A_pct']:.2f}",
                               f"{x['S']:.2f}", f"{x['S_pct']:.2f}"])
        dbl, raw = R["double"], R["raw"]
        rows_c = [["Pieces of 256 tokens (the test)", sg(r["tests"]["A"]["diff"], 4), pv(r["tests"]["A"]["p"]), r["read"]],
                  ["Check (a): pieces of twice the size", sg(dbl["tests"]["A"]["diff"], 4), pv(dbl["tests"]["A"]["p"]), dbl["read"]],
                  ["Check (b): distance from the play held equal", sg(r["tests_d"]["A"]["diff"], 4), pv(r["tests_d"]["A"]["p"]), r["read_d"]]]
        f_a = [("Pieces of 256 tokens (the test)", r["tests"]["A"]), ("Check (a): pieces of twice the size", dbl["tests"]["A"]),
               ("Check (b): distance from the play held equal", r["tests_d"]["A"])]
        fig_a = C.interval_svg([lab_ for lab_, _ in f_a], [d_["diff"] for _, d_ in f_a], [d_["lo"] for _, d_ in f_a],
                               [d_["hi"] for _, d_ in f_a], fmt="{:+.4f}", ref=0.0, ref_label="no difference", left=270)
        rf, rm = rt["female"], rt["male"]
        recur = lambda x: "too few routes to test" if x["n"] < 10 else ("recurring routes" if x["p"] < 0.05 else "no recurring routes found")
        return f"""
<h3>The site's space. Can a piece be given a cluster?</h3>
<p>{pct(u['share'])} of the {u['pieces']:,} pieces of the measured parts fall in the cluster of their own part. If the
clusters of the pieces had nothing to do with the parts, {pct(u['chance'])} would. The rule asks for at least twice
that: the clusters of pieces are <b>{'usable' if u['ok'] else 'not usable'}</b>. The pieces fall in {u['kinds']} of the 25
clusters, and the largest holds {pct(u['largest'])} of them.</p>

<h3>The site's space. Test 1: do women's parts switch cluster more often?</h3>
{table(HEAD, test_rows(r, r["measures"]), num=(1, 2, 3, 5, 6, 7))}
<p class="muted">{counts_note(r)}</p>
<p><b>Reading by the rule (from A): {r['read']}.</b> The other five measures are reported and do not enter the
rating.</p>
{table(["", "A: women's minus men's", "p", "Reading"], rows_c, num=(1, 2))}
<p class="muted">The rating asks whether the two checks repeat the test (same side, p below 0.05).</p>
<div class="fig">{fig_a}</div>
<p class="muted">A, the share of neighbouring pieces that lie in different clusters: women's parts minus men's parts
of the same length, inside plays. Each line is a 95% interval (whole plays drawn again 2,000 times). An interval
that crosses the dashed line includes no difference.</p>
{table(["Unadjusted vectors", "Women's parts: mean", "Men's parts: mean", "Women's minus men's, inside plays", "95% interval", "p", "With the distance held equal", "p"], test_rows(raw, raw["measures"]), num=(1, 2, 3, 5, 6, 7))}
<p class="muted">V and J with the vectors as embedded. In the site's space the pieces of a part that differs little
from the rest of its play point more widely whatever the part says (part 3), so V is to be read from this
table.</p>

<h3>The site's space. Test 2: recurring routes</h3>
{table(["", "Parts whose beginning and end lie in different clusters", "One-way share", "By chance", "p", "The five commonest routes"], rows_r, num=(1, 2, 3, 4))}
<p class="muted">The route of a part runs from the cluster nearest to the mean of its first third to the cluster
nearest to the mean of its last third. One-way share: for every pair of clusters the difference between the
numbers of parts going each way, summed and divided by the number of routes. Chance: the direction of every part
reversed with probability one half, {N_SHUFFLE:,} times.</p>
<p>Women's parts: {recur(rf)}. Men's parts: {recur(rm)}.</p>

<h3>The site's space. Test 3: the parts that Sinfield names</h3>
{table(["Part", "Source", "Pieces", "Cluster of the part on the site", "Clusters of its pieces, in the order of the play", "A", "Share of its band with a smaller A", "S", "Share of its band with a smaller S"], rows_n, num=(2, 5, 6, 7, 8))}
<p class="muted">Described, not tested: four parts cannot test a statement about women's parts.</p>

<h3>The site's space. By decade</h3>
{decade_html(r)}"""

    # ---------------- word frequencies: the fixed comparison and three additions
    dc = R["dealt"]
    Tw = W["T"]
    sub_v = None if trial else without_texts(W, other["texts"], "V", 36 + W["measures"].index("V"))
    in_other = Tw.TCP.isin(list(other["texts"])) & Tw.gender.isin(["female", "male"])
    words_named = ""
    if not trial:
        d0 = dc[0]
        ex_p = [x["excess_test"]["p"] for x in dc]
        ex_d = [x["excess_test"]["diff"] for x in dc]
        de_d = [x["dealt_test"]["diff"] for x in dc]
        assert all(x["dealt_test"]["p"] < 0.01 and x["dealt_test"]["diff"] > 0 for x in dc)
        # what the order adds: p between 0.05 and 0.10 in each of the three runs, every interval includes zero
        assert all(0.05 < p_ < 0.10 for p_ in ex_p) and all(d_ > 0 for d_ in ex_d) and min(ex_d) > 3 and max(ex_d) < 9
        assert all(x["excess_test"]["lo"] < 0 < x["excess_test"]["hi"] for x in dc)
        assert 0.80 < d0["dealt"] / d0["V"] < 0.88 and abs(d0["V"] - Tw.V.mean()) < 1e-6
        assert all(abs(x["dealt_test"]["diff"] + x["excess_test"]["diff"] - wv["diff"]) < 1e-6 for x in dc)
        # the two texts that are not wholly in English: four measured parts with a gender, all in Hercules Furens
        assert sorted(other["texts"]) == ["A09214", "A11911"]
        assert int(in_other.sum()) == 4 and set(Tw.TCP[in_other]) == {"A11911"}
        assert [C.short(t, c_) for c_ in Tw.character_id[in_other]] == ["Megara", "Amphitryon", "Lycus", "Hercules"]
        assert sub_v["p"] < 0.01 and sub_v["diff"] > 0 and sub_v["plays"] == wv["plays"] - 1
        Ds = [x["D"] for x in dc]                           # per run: V, dealt and excess of every measured part
        assert all((D_.index == Tw.index).all() and np.allclose(D_.V.values, Tw.V.values) for D_ in Ds)
        span = lambda v, dg: (num(min(v), dg) if num(min(v), dg) == num(max(v), dg) else f"{num(min(v), dg)} to {num(max(v), dg)}")
        rows_n, named_ex = [], {}
        for cid, g, src in NAMED:
            x = Tw[Tw.character_id == cid]
            if len(x):
                row, x = x.index[0], x.iloc[0]
                same = Tw.index[Tw.band == x.band]
                ex = [float(D_.excess[row]) for D_ in Ds]
                ex_pct = [float((D_.excess[same] < D_.excess[row]).mean()) for D_ in Ds]
                v_pct = float((Tw.V[same] < x.V).mean())
                named_ex[cid] = dict(V=float(x.V), v_pct=v_pct, ex=ex, ex_pct=ex_pct)
                rows_n.append([who(cid), src, "yes: " + t.gender[t.character_id == cid].iloc[0] if cid not in no_line else "no line in the roles",
                               int(x.n), num(x.V, 1), f"{v_pct:.2f}", span(ex, 1), span(ex_pct, 2), f"{x.J:.2f}",
                               f"{(Tw.J[same] < x.J).mean():.2f}"])
        assert len(rows_n) == 4
        words_named = f"""
<h3>The parts that Sinfield names, in word frequencies {nf}</h3>
{table(["Part", "Source", "Counts in the test", "Pieces", "V", "Share of its band with a smaller V", "What the order adds (three runs)", "Share of its band with a smaller value", "J", "Share of its band with a smaller J"], rows_n, num=(3, 4, 5, 6, 7, 8, 9))}
<p class="muted">{'The rule describes these parts by the clusters of their pieces, which are unavailable.' if Mo is None else 'Test 3 above gives the clusters of their 256-token pieces.'} This table
gives what word frequencies have for them. What the order adds is V minus the dealt spread of the part; the deals
are random, so the lowest and the highest of the three runs are given. Three of the four parts are in texts
without a catalogue record, so they have no line in the roles and do not count in the comparison above.</p>
@NAMED@"""
        wom = [c_ for c_, g_, _ in NAMED if g_ == "female"]
        lo_w = min(min(named_ex[c_]["ex_pct"]) for c_ in wom)
        hi_w = max(max(named_ex[c_]["ex_pct"]) for c_ in wom)
        oth = named_ex["A11954.34::OTHELLO"]["ex_pct"]
        assert len(wom) == 3 and lo_w > 0.80 and 0.40 < min(oth) and max(oth) < 0.55
        words_named = words_named.replace("@NAMED@", (
            f"<p>For the three women's parts, what the order of the words adds is larger than for {pct(lo_w, 0)} to "
            f"{pct(hi_w, 0)} of the parts in the same band of length. For Othello it is larger than for {pct(min(oth), 0)} to "
            f"{pct(max(oth), 0)}. That is what Sinfield's reading of these parts would lead one to expect. It is no test of "
            f"his claim: he chose the three parts because he found them discontinuous, a value for one part is "
            f"unstable, and four parts cannot show what women's parts in general are like.</p>"))
    words_test = f"""
{table(HEAD, test_rows(W, W["measures"]), num=(1, 2, 3, 5, 6, 7))}
<p class="muted">{counts_note(W)} The distance from the play is defined for the site's space; it is held equal here
only because the fixed code does so for every representation.</p>"""
    if not trial:
        share_v = wv["diff"] / Tw.V.mean()
        f_rows = [("V, the spread of the pieces of a part", wv), ("Of that: the dealt spread (which words are used)", dc[0]["dealt_test"]),
                  ("Of that: what the order of the words adds", dc[0]["excess_test"])]
        fig_w = C.interval_svg([lab_ for lab_, _ in f_rows], [d_["diff"] for _, d_ in f_rows], [d_["lo"] for _, d_ in f_rows],
                               [d_["hi"] for _, d_ in f_rows], fmt="{:+.1f}", ref=0.0, ref_label="no difference", left=292)
        assert wv["lo"] > 0 and dc[0]["dealt_test"]["lo"] > 0 and dc[0]["excess_test"]["lo"] < 0 < dc[0]["excess_test"]["hi"]
        words_read = f"""
<p><b>What the table shows.</b> The pieces of a woman's part differ from one another a little more than the pieces of
a man's part of the same length in the same play: the difference in V is {sg(wv['diff'], 1)}, which is {pct(share_v)}
of the mean V of all measured parts ({num(Tw.V.mean(), 1)}), with p = {pv(wv['p'])}. J does not differ (p = {pv(wj['p'])}):
in women's and in men's parts alike, neighbouring pieces are a little more alike than pieces far apart (J is
{num(Tw.J.mean(), 2)} on average, and below 1 for {pct((Tw.J < 1).mean(), 0)} of the measured parts).</p>

<h3>How much of the spread comes from counting {nf}</h3>
<p>A piece of 200 words gives only a rough count of the 200 commonest forms. Two pieces of the same part therefore
differ a good deal by counting alone, and by how much depends on which forms the part uses. To see how much, the
words of every part were dealt at random among its pieces {N_DEAL} times, and the spread was measured again. That
dealt spread is {num(d0['dealt'], 1)} on average, {pct(d0['dealt'] / d0['V'], 0)} of the mean V. What remains, V minus
the dealt spread, is what the order of the words in the part adds ({num(d0['excess'], 1)} on average).</p>
{table(["Seed of the deals", "Dealt spread: women's minus men's, inside plays", "p", "What the order adds: women's minus men's", "95% interval", "p"],
       [[x["seed"], sg(x["dealt_test"]["diff"], 1), pv(x["dealt_test"]["p"]), sg(x["excess_test"]["diff"], 1),
         f"{sg(x['excess_test']['lo'], 1)} to {sg(x['excess_test']['hi'], 1)}", pv(x["excess_test"]["p"])] for x in dc], num=(1, 2, 3, 4, 5))}
<p class="muted">The same comparison as in the table above, for the two parts of V; the two differences add up to
the difference in V. The deals are random, so the check was made three times with different seeds.</p>
<div class="fig">{fig_w}</div>
<p class="muted">Women's parts minus men's parts of the same length, inside plays, in word frequencies. Each line is a
95% interval (whole plays drawn again 2,000 times). The second and third rows are the two parts of V in the first of
the three runs of the deals (seed {dc[0]['seed']}); they add up to the first row. An interval that crosses the dashed
line includes no difference.</p>
<p>Most of the difference between women's and men's parts is in the dealt spread ({sg(min(de_d), 1)} to {sg(max(de_d), 1)}
of the {sg(wv['diff'], 1)}). The dealt spread depends only on how often a part as a whole uses each word form, and
not on where the words stand. So most of the difference comes from which words women's parts use. What the order
of the words adds is larger for women's parts by {sg(min(ex_d), 1)} to {sg(max(ex_d), 1)}. For that difference p is
{pv(min(ex_p))} to {pv(max(ex_p))} in the three runs, and every interval includes zero. Those values are near the line
of 0.05 and above it: the word frequencies do not show that women's parts change more from one stretch of the
play to the next than men's parts do, and they do not exclude it. The check was added after the comparison had
been run, when its result called for an explanation.</p>
{words_named}

<h3>Without the two texts that are not wholly in English {nf}</h3>
<p>Two texts of the corpus hold Latin: <i>Pedantius</i> is a Latin comedy, and the text of <i>Hercules Furens</i>
prints Seneca's Latin with the English translation (<a href="rq35-drift-or-reversal.html">RQ35</a>, part 4, gives
the rule that finds them). {count[int(in_other.sum())].capitalize()} of their measured parts have a gender by the rule,
all in <i>Hercules Furens</i> ({join([C.short(t, c_) for c_ in Tw.character_id[in_other]])}). With the two texts left out
and the means of the bands taken again, the difference in V is {sg(sub_v['diff'], 1)} (p = {pv(sub_v['p'])}; {sub_v['plays']}
plays).</p>
<p>The eight texts whose role list is known to be wrong (<a href="record_check.csv">record_check.csv</a>; they were
recorded and not corrected) do not enter the comparison: none of their measured parts has a gender by the
rule.</p>"""
    else:
        words_read = ""

    if Mo is not None and not trial:
        clean_model = without_texts(Mo, other["texts"], "A", 36 + Mo["measures"].index("A"))
        words_read += (f"<p>For the main 256-token test, excluding the same two texts gives a switch-rate "
                       f"difference of {sg(clean_model['diff'], 4)} (95% interval {sg(clean_model['lo'], 4)} "
                       f"to {sg(clean_model['hi'], 4)}; p = {pv(clean_model['p'])}, {clean_model['plays']} "
                       f"plays). The rule reads: {reading(clean_model)}.</p>")

    # ---------------- the file
    def spread_rows(r, rep):
        T_ = r["T"]
        d = dict(representation=rep, character_id=T_.character_id, title=t.title.values[T_.index.values], gender_by_the_rule=T_.gender,
                 pieces=T_.n, band=[Q.BAND_NAMES[b] for b in T_.band], V=T_.V.round(6 if rep != "word frequencies" else 3), J=T_.J.round(4))
        for m in ("A", "S", "O", "B"):
            if m in T_.columns:
                d[m] = T_[m].round(4)
        if "first" in T_.columns:
            d["cluster_of_the_beginning"], d["cluster_of_the_end"] = T_["first"], T_["last"]
        return pd.DataFrame(d)

    words_rows = spread_rows(W, "word frequencies")
    if not trial:
        dealt_mean = np.mean([D_.dealt.values for D_ in Ds], axis=0)
        words_rows["V_dealt"] = dealt_mean.round(3)
        words_rows["V_order"] = (Tw.V.values - dealt_mean).round(3)
    frames = ([spread_rows(Mo, "site's space")] if Mo is not None else []) + [words_rows]
    pd.concat(frames).to_csv(OUT / "rq36_spread.csv", index=False, lineterminator="\n")

    # ---------------- quotations of Desdemona (the corpus text), and the piece in which each begins
    docs_text = " ".join(C.speech(t, DES, 10 ** 6).split())
    r_des = int(t.index[t.character_id == DES][0])
    play_text = " ".join(Q.ordered()["words"][r_des])
    s_des = wp.rows(r_des)
    n_des = int(wp.n_of[r_des])

    def piece_of(phrase):                                    # the piece of 200 words in which a phrase begins
        assert play_text.count(phrase) == 1, phrase
        k = len(play_text[:play_text.index(phrase)].split())
        return 1 + int(np.flatnonzero((wp.a[s_des] <= k) & (k < wp.b[s_des]))[0])

    quotes_html = ""
    for text, piece, what in DES_QUOTES + [DES_LAST + ("",)]:
        plain = text.replace(" / ", " ")
        assert plain in docs_text, f"quotation not in the corpus text: {text[:30]}"
        assert piece_of(plain) == piece, (text[:30], piece_of(plain))
        if what:
            quotes_html += (f"<blockquote>{esc(text)}<cite>Desdemona {what}. Piece {piece} of {n_des}</cite></blockquote>\n")
    last = DES_LAST[0].replace(" / ", " ")
    after = docs_text[docs_text.index(last) + len(last):].split()
    # in the stored text her last words are followed by speeches that the play has in her second piece
    assert n_des == 14 and " ".join(after).startswith(DES_AFTER) and len(after) == 105 and piece_of(DES_AFTER) == 2
    assert play_text.rstrip().endswith("o farewell.")

    # ---------------- sentences that depend on the state of the piece vectors
    rating = R["rating"]
    primary = W if Mo is None else Mo
    unit = "200-word" if Mo is None else "256-token"
    primary_table = primary["T"]
    parts_per_gender = {g: primary_table.loc[primary_table.gender == g, "n"].mean()
                        for g in ("female", "male")}
    words_line = (
        f"Word frequencies can say less than the register asks: only whether the pieces of women's parts differ more "
        f"from one another than the pieces of men's parts. They do, by a little. Inside the {wv['plays']} plays that have "
        f"measured parts of both, the spread of a woman's part is larger than that of a man's part of the same length by "
        f"{sg(wv['diff'], 1)}, which is {pct(wv['diff'] / Tm.V.mean())} of the mean spread (95% interval {sg(wv['lo'], 1)} to "
        f"{sg(wv['hi'], 1)}; p = {pv(wv['p'])}). A check added afterwards shows that most of this difference is still "
        f"there when the words of each part are dealt at random among its pieces, so it comes from which words "
        f"women's parts use and not from where the words stand. What the order of the words adds is not clearly "
        f"larger for women's parts (p from {pv(min(ex_p))} to {pv(max(ex_p))} in three runs, near the line of 0.05 and "
        f"above it). Whether neighbouring pieces are more alike than distant ones does not differ between women's and "
        f"men's parts (p = {pv(wj['p'])})."
    ) if not trial else "The word frequencies on this trial page are made up."
    if Mo is None:
        state_line = ("The run that makes them is prepared (see RQ34) and should take about ten minutes on the project's server"
                      if file is None else "A file of piece vectors exists but cannot be used (part 1)")
        finding = (
            f"The register asks whether women's parts cross between the site's clusters more often than men's parts of "
            f"the same size, and along recurring routes. That cannot be tested yet: a cluster is a region of the model's "
            f"space, and a piece of a part can be given a cluster only when there are vectors for pieces. {state_line}; "
            f"until then the rating is &ldquo;not yet testable&rdquo;. {words_line} Of the four parts that Sinfield names, "
            f"Desdemona, Cressida and Othello are in texts without a catalogue record and so have no gender by the "
            f"rule; they are described and do not count in the comparison. These figures describe the commonest words. "
            f"They are not the site's space and they do not rate the question. @STORED@")
        verdict_text = (
            "By the rule fixed in advance: the question is about the clusters of the site, and "
            + ("no vector for a piece of a part exists yet. " if file is None else f"the file of piece vectors cannot be used ({esc(file['void'])}). ")
            + "The comparison made with word frequencies is reported beside the rating and cannot set it. When the piece "
              "vectors have been made and pass their check, the script sets the rating by the rule of part 3: weak if "
              "a piece cannot be given a cluster; strong if women's and men's parts differ in switching and both checks "
              "repeat it; promising or weak otherwise.")
    else:
        ma = Mo["tests"]["A"]
        finding = (
            f"In the site's space, a piece of a part falls in the cluster of its own part in {pct(Mo['usable']['share'])} of "
            f"cases ({pct(Mo['usable']['chance'])} by chance), so the clusters of pieces are "
            f"{'usable' if R['usable'] else 'not usable'}. Women's against men's parts of the same length, inside the "
            f"{ma['plays']} plays that have measured parts of both: {Mo['read']} (difference in the share of neighbouring "
            f"pieces that lie in different clusters {sg(ma['diff'], 4)}, p = {pv(ma['p'])}). With pieces of twice the size: "
            f"{R['double']['read']}. With the distance from the play held equal: {Mo['read_d']}. Routes from the cluster of "
            f"the beginning to the cluster of the end: p = {pv(Mo['routes']['female']['p'])} for women's parts and "
            f"{pv(Mo['routes']['male']['p'])} for men's. @STORED@")
        verdict_text = (f"By the rule fixed in advance: the clusters of pieces are {'usable' if R['usable'] else 'not usable'}; "
                        f"the test, check (a) and check (b) read: {join(R['reads'])}.")

    # ---------------- the speeches without a speech prefix (not fixed in advance; addition 4 of the header)
    PX = Q.prefix_check()

    def prefix_table(r):
        T_ = r["T"]
        ip, it = T_.character_id.isin(PX["parts"]).values, T_.TCP.isin(PX["texts"]).values
        side = lambda x: 0 if not x["p"] < 0.05 else (1 if x["diff"] > 0 else -1)
        rows, same = [], True
        for i, m in enumerate(r["measures"]):
            a = r["tests"][m]
            z = without_rows(r, np.zeros(len(T_), dtype=bool), m, 36 + i)
            assert abs(z["diff"] - a["diff"]) < 1e-9 and z["p"] == a["p"]          # with nothing left out: the fixed test again
            b, c = without_rows(r, ip, m, 36 + i), without_rows(r, it, m, 36 + i)
            dg = 4 if m != "V" or r["name"] != "words" else 1
            same = same and side(a) == side(b) == side(c)
            rows.append([MEASURE_NAME[m], sg(a["diff"], dg), pv(a["p"]), a["plays"], sg(b["diff"], dg), pv(b["p"]), b["plays"],
                         sg(c["diff"], dg), pv(c["p"]), c["plays"]])
        info = dict(parts=int(ip.sum()), women=int((ip & (T_.gender == "female").values).sum()),
                    men=int((ip & (T_.gender == "male").values).sum()), in_texts=int(it.sum()), texts=int(T_.TCP[it].nunique()),
                    n=len(T_), same=same, tests={m: (without_rows(r, ip, m, 36 + i), without_rows(r, it, m, 36 + i))
                                                 for i, m in enumerate(r["measures"])})
        return rows, info

    PHEAD = ["Measure", "All parts (the test as fixed): women's minus men's", "p", "Plays", "Without the parts that hold or lack such a speech",
             "p", "Plays", "Without every text that has such a speech", "p", "Plays"]
    fams = ([("The site's space", Mo)] if Mo is not None else []) + [("Word frequencies", W)]
    px = [(lab, *prefix_table(r_)) for lab, r_ in fams]
    px_same = all(info["same"] for _, _, info in px)
    i0 = px[0][2]                                            # the representation that the page reads its test from
    named_px = [c for c, _, _ in NAMED if c in PX["parts"]]
    named_px_line = ("None of the four parts that Sinfield names holds such a speech or lacks one." if not named_px else
                     f"Of the four parts that Sinfield names, {join([C.short(t, c) for c in named_px])} "
                     f"{'holds' if len(named_px) == 1 else 'hold'} such a speech or {'lacks' if len(named_px) == 1 else 'lack'} one.")
    px_read = ("No reading changes: every difference that is clear of chance (p below 0.05) with all parts is clear of chance, "
               "on the same side, without the parts and without the texts, and every difference that is not stays so."
               if px_same else
               "A reading changes: in at least one row p crosses 0.05, or the difference changes its side, when the parts or "
               "the texts are left out.")
    stored_line = ("Some speeches are stored under the wrong part or under none (part 4). "
                   + ("The comparison of women's with men's parts reads the same without the parts and without the texts concerned."
                      if px_same else
                      "Without the parts or the texts concerned, the comparison of women's with men's parts does not read the "
                      "same in every measure (part 4)."))
    prefix_html = f"""
<h3>Speeches without a speech prefix {nf}</h3>
{Q.prefix_note()}
<p><b>What it means for the tests of this page.</b> {i0['parts']} of the {i0['n']:,} measured parts hold such a speech of
another part or lack one of their own; {i0['women']} of them are women's parts and {i0['men']} men's parts by the gender
rule. {i0['in_texts']} measured parts are in the {i0['texts']} texts that have such a speech. The comparison of women's with
men's parts was made again without the parts, and again without the texts, with the means of the bands of length
taken again.</p>
{"".join((f'<p class="muted">{lab}.</p>' if len(px) > 1 else '') + table(PHEAD, rows_, num=(1, 2, 3, 4, 5, 6, 7, 8, 9)) for lab, rows_, _ in px)}
<p class="muted">Plays: the plays that still have measured women's and men's parts.</p>
<p>{px_read} {named_px_line}</p>"""
    if not trial and Mo is None:
        assert (i0["parts"], i0["women"], i0["men"], i0["in_texts"], i0["texts"]) == (282, 40, 98, 634, 113)
        assert px_same and not named_px
        vp, vt = i0["tests"]["V"]
        assert vp["diff"] > 0 and vp["p"] < 0.01 and vt["diff"] > 0 and vt["p"] < 0.01 and (vp["plays"], vt["plays"]) == (195, 157)
        assert min(x["p"] for x in i0["tests"]["J"]) > 0.10

    if Mo is not None:
        results = ("<p>The tests were made in the site's space, which the question is about. The comparison with word "
                   "frequencies, the only measure before the piece vectors existed, follows.</p>" + model_html(Mo)
                   + "<h3>Word frequencies. Spread and order without clusters</h3>" + words_test + words_read)
    else:
        results = ("<p>No piece has a cluster yet, so the measures on clusters (A, S, O and B of part 3) and tests 2 and 3 "
                   "cannot be made. The comparison below uses word frequencies, the only representation of a piece that "
                   "exists now: each piece of 200 words is described by how often it uses each of the 200 commonest word "
                   "forms of the corpus. It has the two measures that need no clusters, V and J.</p>"
                   "<h3>Word frequencies. Spread and order without clusters</h3>" + words_test + words_read)

    if trial:
        first_html = ""
    else:
        fv, fj = F["tests"]["V"], F["tests"]["J"]
        first_html = Q.first_runs_note(
            f"The correction gives a line in the roles, and so a gender by the rule, to more parts. On the table as first "
            f"joined, {F['women']} of the measured parts were women's and {F['men']} men's, in {fv['plays']} plays with both; "
            f"on the corrected records {W['women']} and {W['men']}, in {wv['plays']} plays. The difference in V was "
            f"{sg(fv['diff'], 1)} (p = {pv(fv['p'])}) then and is {sg(wv['diff'], 1)} (p = {pv(wv['p'])}) now; for J, p was "
            f"{pv(fj['p'])} then and is {pv(wj['p'])} now. No reading differs.")

    body = f"""
{Q.trial_note()}<div class="finding"><b>Finding.</b> {finding}</div>

<h2>1. Question and claim</h2>
<p>RQ36 (status OPEN): {q(REGISTER)}</p>
<p><b>The readings.</b> The register takes the question from Alan Sinfield, quoted in part 6. Sinfield argues that
Desdemona is not one continuous person: she is &ldquo;a disjointed sequence of positions that women are
conventionally supposed to occupy&rdquo;, first the bold lover, then the nagging spouse, at last the wife who
submits. He sets her against Othello, whose changes the play shows in detail. Following Janet Adelman, he finds a
similar pattern in Cressida, and he argues that the usual account of Lady Macbeth presumes the same sequence.
Bradbrook, in a sentence the register adds, divides the women of Elizabethan drama into two kinds. The register
infers that Sinfield's claim implies more switching between clusters in women's parts.</p>
<p><b>Claim tested:</b> the speech of a woman's part crosses between the site's clusters more often than the
speech of a man's part of the same size, and the crossings follow recurring routes. <b>Counts for it:</b> more
switching in women's parts than in men's parts of the same plays; routes that run one way more often than chance
gives. <b>Counts against it:</b> no difference in switching, or more of it in men's parts; no recurring
routes.</p>
<p><b>What a switch of cluster is, and what it is not.</b> Sinfield's positions are roles that a culture assigns
to women: the bold lover, the nagging wife, the patient victim. A cluster of the site is a region of speech that
the model found, without any such list. A part whose pieces fall in different clusters speaks in different ways
at different points. That may be a change of position in Sinfield's sense, and it may be a change of scene, of
the person addressed or of the matter in hand. The study measures how often the speech of a part changes its
kind, and does not claim that a kind of speech is a position.</p>
{Q.file_note(file)}
<p><b>What had been seen before the rules were fixed.</b> The numbers of parts long enough to be measured and how
many of them the gender rule takes. That Desdemona, Cressida and Othello have no line in the catalogue's roles,
because their texts have no catalogue record, so that they are described in test 3 and do not count in test 1.
Sinfield's pages. The published results of <a href="rq27-female-roles.html">RQ27</a> (women's parts form a region
of their own, and it is not narrower than that of men's parts). Two trials on made-up vectors, from which checks
(a) and (b) of part 3 were taken. No piece of any part had been measured in any representation. The rules were
committed to the repository (commit {Q.RULES_COMMIT}) before the first test on the real texts.</p>
{first_html}

<h2>2. Route through the site</h2>
<p><b><a href="../cluster_evidence.html">Cluster pages</a> and the
<a href="../interactive_clusters__archetype.html">Map</a>.</b> The site gives every part one cluster and one
point. The cluster of {who("A11954.31::LADY MACBETH")}, for example, is {C.clus(t, names, "A11954.31::LADY MACBETH")}.
Nothing on the site shows whether the first scenes of a part and its last scenes would fall in the same
cluster.</p>
<p><b>Character pages</b> print the whole part, in the order in which the table stores it, which is not the order
of the play (<a href="rq34-change-within-a-play.html">RQ34</a>, part 4). Desdemona's page shows it: in the text
printed there, her last words in the play are followed by speeches from an earlier scene (part 5).</p>
<p><b>Gender</b> is not a field of the site. It is read from the part's own line in the catalogue's list of
roles, by the rule of <a href="rq27-female-roles.html">RQ27</a>: {n_gender[0]:,} of the 6,466 clustered parts are
women's by that rule and {n_gender[1]:,} men's.</p>
<p><b>File of this study:</b> <a href="rq36_spread.csv">rq36_spread.csv</a> (one row for each measured part: its
gender by the rule, its number of pieces and its measures; for word frequencies also V_dealt, the dealt spread of
part 4 as the mean of the three runs, and V_order, V minus that).</p>

<h2>3. Case selection rule</h2>
<p>All of this part was fixed before any test was run (the header of the script, commit {Q.RULES_COMMIT}).</p>
<p><b>Pieces, the site's space, bands of length:</b> as in <a href="rq34-change-within-a-play.html">RQ34</a>.
<b>Cluster of a piece:</b> the cluster of the site whose centre is nearest to the piece in the site's space.
<b>Parts measured:</b> the site's clustered parts of at least {MIN_PIECES} pieces. <b>Women's and men's parts:</b>
those whose own line in the catalogue's list of roles has a gendered word (the rule of RQ27). Parts without such a
line count for neither.</p>
<p><b>Measures of a part.</b> <i>A, switching:</i> the share of neighbouring pieces that lie in different
clusters. <i>S, spread over clusters:</i> the chance that two pieces of the part lie in different clusters; if
the order of the pieces did not matter, A would equal S on average. <i>O, order:</i> A minus S; below 0, the part
stays in one cluster for a run of pieces and then leaves it, which is what &ldquo;a sequence of
positions&rdquo; describes. <i>B, beginning and end:</i> 1 if the cluster nearest to the mean of the first third
of the pieces is another than that nearest to the mean of the last third. <i>V, spread without clusters:</i> the
mean squared distance of a piece from the mean of the part. <i>J:</i> the mean squared distance between
neighbouring pieces divided by that between all pairs of pieces; 1 on average if the order does not matter.
&ldquo;Of the same size&rdquo;: each measure is taken minus its mean over the measured parts in the same band of
length ({join(Q.BAND_NAMES)}).</p>
<p><b>Test 1.</b> Women's against men's parts inside plays: in each play that has measured parts of both, the mean
A of the women's parts minus that of the men's; the plays are averaged with the weight n1 &times; n0 / (n1 + n0).
Chance: the two labels dealt again among the parts of each play, {N_SHUFFLE:,} times; two-sided p. Reading:
&ldquo;women's parts switch more&rdquo; (above 0, p below 0.05), &ldquo;men's parts switch more&rdquo; (below 0,
p below 0.05), otherwise &ldquo;no difference found&rdquo;. The same comparison is reported for S, O, B, V and J;
these do not enter the rating. <b>Test 2.</b> Recurring routes: the route of a part runs from the cluster of its
beginning to the cluster of its end, where the two differ. One-way share, with the direction of every part
reversed at random {N_SHUFFLE:,} times for chance; &ldquo;recurring routes&rdquo; if p is below 0.05. Made for
women's and for men's parts. <b>Test 3.</b> The parts that Sinfield names: Desdemona (p. 53), Cressida (p. 54),
Lady Macbeth (p. 56), and Othello, whom he sets against Desdemona (p. 53). Described, not tested. <b>By
decade:</b> mean A of women's and of men's parts. Described.</p>
<p><b>Checks.</b> First, that a piece can be given a cluster at all: the share of pieces that fall in the cluster
of their own part must be at least twice what it would be if the clusters of the pieces had nothing to do with
the parts. Then test 1 again (a) with pieces of twice the size and (b) with each measure taken minus its mean over
the parts of the same band and the same fifth of distance from the play. The reason for (b): in the site's space
a piece is the direction in which it differs from the other parts of its play, so the pieces of a part that
differs little from the rest of its play point more widely, whatever the part says. Two trials on made-up
vectors showed the effect and showed that (b) removes it for the measures on clusters; for V a small difference
remained, so V is also reported with the unadjusted vectors and is to be read from those.</p>
<p><b>Rating.</b> &ldquo;Not yet testable&rdquo; while the piece vectors do not exist or fail their check. Then:
weak if the clusters of pieces are not usable; strong if they are usable and test 1 finds a difference that both
checks repeat; promising if test 1 or check (a) finds a difference, but not all three; weak if neither finds
one. <b>With word frequencies:</b> V and J only, women's against men's parts as in test 1. This is not the
register's test.</p>

<h2>4. Results {tag('new')}</h2>
{Q.order_note()}
{results}

<h3>{'Word frequencies. ' if Mo is not None else ''}By decade</h3>
{decade_html(W)}
{prefix_html}

<h2>5. Characters</h2>
<p>Sinfield's first case is {who(DES)}. Her part is {n_des} pieces of 200 words long. Sinfield quotes three
passages for the three positions he names (pp. 52&ndash;53). They are given here as the corpus text has them, in
the order of the play, with the piece in which each stands.</p>
{quotes_html}{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p>Sinfield quotes a modern edition, so his wording differs in places from the Folio text of the corpus
(&ldquo;for which I love him&rdquo;, &ldquo;a child at chiding&rdquo;).</p>
<p>Her last words in the play are in piece {DES_LAST[1]}: &ldquo;{esc(DES_LAST[0])}&rdquo; In the project's table the
text of her part does not end there. After &ldquo;o farewell&rdquo; it goes on for another {len(after)} words, with
speeches that the play has in her second piece (&ldquo;{esc(DES_AFTER)}, if thou shouldst praise me?&rdquo;),
because the text is stored speech prefix by speech prefix. The pieces of this study are cut from the text in the
order of the play.</p>
<p>The three positions stand far apart in her part: in pieces {join([str(p_) for _, p_, _ in DES_QUOTES])} of {n_des}.
{"Whether those pieces fall in different clusters of the site is what test 3 will show when the piece vectors exist; the pieces of that test are cut by the model's tokens and are numbered differently." if Mo is None else "Test 3 in part 4 gives the clusters of her pieces; the pieces of that test are cut by the model's tokens and are numbered differently from the pieces of 200 words used here."}
A value for one part is unstable, and four named parts are not a test.</p>

<h2>6. Criticism</h2>
<blockquote>{SINF_53}<cite>Alan Sinfield, <i>Faultlines: Cultural Materialism and the Politics of Dissident Reading</i> (1992), p. 53</cite></blockquote>
<blockquote>{SINF_54}<cite>Sinfield, p. 54</cite></blockquote>
<p>These two passages are the claim. Sinfield's point is not that Desdemona changes. It is that her changes have
no continuity, because each of her states is a position that the story of the men needs at that point. Just
before the first passage he grants that a change like hers could be written as one continuous course, and he
observes that the play writes such a course for Othello:</p>
<blockquote>{SINF_53_B}<cite>Sinfield, p. 53</cite></blockquote>
<p>That is why the register's question compares women's parts with men's parts, and why test 3 sets Othello
beside Desdemona.</p>
<blockquote>{SINF_54_C}<cite>Sinfield, p. 54, after his account of Janet Adelman's reading of Cressida</cite></blockquote>
<blockquote>{SINF_56}<cite>Sinfield, p. 56, on the account of Lady Macbeth that most commentators accept and Freud rejects</cite></blockquote>
<p>Sinfield's three cases are all Shakespeare's. The register's question is wider than his claim: it asks about
women's parts in general. A result for the whole corpus would therefore neither confirm nor refute what he says
about three parts.</p>
<blockquote>{BRAD_58}<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (1935), p. 58</cite></blockquote>
<p>Bradbrook's sentence is about kinds of women, and not about change inside a part. It bears on the question in
one way: if women's parts fall into few kinds, the positions between which a part can move are few as well.
<a href="rq27-female-roles.html">RQ27</a> tested whether the region of women's parts is narrower than that of
men's parts and did not find it.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@. The measures of every measured part: <a href="rq36_spread.csv">rq36_spread.csv</a>. The
order of every part: <a href="play_order.csv">play_order.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> {'Not settled. The register asks about the clusters of the site, and that test waits for the piece vectors. With word frequencies, the pieces of women&rsquo;s parts differ a little more from one another than those of men&rsquo;s parts, but most of that difference is there when the words are dealt at random among the pieces, and what the order of the words adds is not clearly larger for women&rsquo;s parts.' if Mo is None else 'By the rule: ' + esc(Mo['read']) + '. The rating in part 9 says how far this can be relied on.'}</p>
<p><b>The gender rule.</b> Gender is read from a word in the part's line of the catalogue's roles. Parts without
a line, or without a gendered word in it, count for neither, and they are many: {primary['n'] - primary['women'] - primary['men']:,} of
the {primary['n']:,} parts measured in {unit} pieces. The role lists are scanned text, and a line sometimes runs on into the next.
Lysimachus, a captain in William Alexander's <i>The Alexandraean Tragedy</i>, is counted as a woman, because his
line runs on into the line of Queen Olympias. Single tags were not corrected by hand. An error of this kind puts
a man's part among the women's or a woman's part among the men's. That makes the two groups more alike and so
works against finding a difference.</p>
<p><b>The stored text.</b> {stored_line} The figures are in part 4.</p>
<p><b>Counting in small pieces.</b> In word frequencies most of the spread of a part comes from counting words in
pieces of 200, and that share depends on which forms a part uses. The check in part 4 separates it from what
the order of the words adds. The site's space does not count word forms, but a piece of 256 tokens is also a
less exact description than a whole part, and how far that affects the measures on clusters {'will have to be' if Mo is None else 'is to be'}
judged from checks (a) and (b).</p>
<p><b>Women's parts are shorter.</b> Among the clustered parts the median woman's part has {med[0]:,.0f} words and
the median man's part {med[1]:,.0f}; among the measured parts the women's have {num(parts_per_gender['female'], 1)} {unit} pieces on average and
the men's {num(parts_per_gender['male'], 1)}. A shorter part has fewer pieces, and the measures depend on the number of pieces. The
comparison is made inside bands of length and inside plays. Inside a band the parts still differ in length, and
no finer control was applied.</p>
<p><b>Who is spoken to.</b> How much the speech of a part varies may depend on how many persons it speaks to and
on whether those persons change from act to act. If women's parts differ from men's parts in that, a difference
in spread could come from it. The measure does not separate this from a difference in how the part is
written.</p>
<p><b>Shakespeare's Folio texts.</b> {count[len(no_rec)].capitalize()} texts of the First Folio whose parts are in the
clustered set have no catalogue record in the project's table, among them <i>Othello</i> and <i>Troilus and
Cressida</i>. Their parts have no line in the roles, so three of Sinfield's four named parts are outside
test 1.</p>
<p><b>What was not tested.</b> Whether a cluster of the site corresponds to a position in Sinfield's sense.
Whether the pieces of women's parts cross between clusters{' (the piece vectors do not exist yet)' if Mo is None else ' for reasons other than those named above'}.
Parts shorter than six pieces, which are most of the clustered parts ({6466 - primary['n']:,} of 6,466) and most of the
women's parts among them ({n_gender[0] - primary['women']} of {n_gender[0]}, using {unit} pieces).</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: the {primary['n']:,} clustered parts of six {unit} pieces or more, with gender by the rule of RQ27; the named parts are Sinfield's, with pages"),
    ("Tests fixed before they were run", f"Yes: tests 1 to 3, the checks and the rating rule were committed (commit {Q.RULES_COMMIT}) before any test was run on the real texts. The additions are marked"),
    ("Result clear of chance", (f"With word frequencies: V, p = {pv(wv['p'])}; the share of V that the order of the words adds, p from {pv(min(ex_p))} to {pv(max(ex_p))}; J, p = {pv(wj['p'])}" if not trial else "Made-up numbers") + ("" if Mo is None else f". In the site's space: A, p = {pv(Mo['tests']['A']['p'])}")),
    ("Stable across clustering runs", "Not tested: the cluster of a piece is taken from the clusters of the recorded run only" if Mo is not None else "Not yet known: no piece has a cluster"),
    ("Switching checks in the site's space", "The test awaits piece vectors." if Mo is None else f"The primary test, twice-sized pieces and adjustment for distance from the play: {join(R['reads'])}"),
    ("Engages named criticism", "Yes: Sinfield and Bradbrook, quoted with pages; Sinfield's named parts are test 3"),
    ("Sources checked", "Sinfield, pp. 52 to 56, and Bradbrook, p. 58, read again on the page on 8 December 2026. The register read again"),
], (rating, verdict_text))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq36_sequence_of_positions.py</code> (with <code>common.py</code>,
<code>pieces.py</code> and <code>playorder.py</code>). It writes nothing
to the data folder.</li>
<li>Piece vectors: <code>{Q.EMBED_SCRIPT}</code>, on the machine that made the site's embeddings; see
<a href="rq34-change-within-a-play.html">RQ34</a>. The same file serves RQ34 to RQ37.</li>
<li>Criticism: Alan Sinfield, <i>Faultlines: Cultural Materialism and the Politics of Dissident Reading</i>
(Berkeley: University of California Press, 1992), pp. 52&ndash;56. M. C. Bradbrook, <i>Themes and Conventions of
Elizabethan Tragedy</i> (Cambridge: Cambridge University Press, 1935; reprint of 1966), p. 58.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ36, read on 8 December 2026.</li>
</ul>"""
    assert body.count("@STORED@") == 1
    body = body.replace("@STORED@", stored_line)
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    in_words = lambda k_: count[k_] if k_ < len(count) else str(k_)
    n_fig = part4.count('<div class="fig">')
    body = body.replace("@TAB@", in_words(part4.count("<table"))).replace("@FIG@", "one figure" if n_fig == 1 else f"{in_words(n_fig)} figures")
    if trial:
        C.OUT_DIR = OUT
    C.page(SLUG, "Are female roles built from a sequence of conventional positions?", "RQ36", body, "RQ36")
    return locals()


if __name__ == "__main__":
    main()
