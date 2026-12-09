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

Notes added after the first runs (8 December 2026). No rule above was changed.
  1. The tests were first run directly after the rules were committed, on the table as it was
     first joined: the numbers of listed parts given above (279 in 155 plays; 180 of 6 word
     pieces or more, in 122 plays) are those of that table. Later the same day the catalogue
     records of 23 texts were corrected (PROVENANCE_LOG Entry 022), which gives four more
     parts a role line that the list rule takes: 283 listed parts in 157 plays (268 by the
     first rule, 16 by the second, one by both); 184 of them 6 word pieces or longer, in 124
     plays. The page reports the tests on the corrected records. The script makes them once
     more with the list of the table as first joined (pieces.first_joined) and the page says
     where the two differ.
  2. A statement above is wrong in part. "Face and Brainworm have no line in the catalogue's
     roles": the catalogue's list of roles for The Alchemist does have a line for Face
     ("Captain Face, Subtle's associate; alias Jeremy, Lovewit's butler and housekeeper ...").
     In the scanned text of that list the line begins with one word to a line and the name is
     not in capitals as the names of the other roles are; the project's matching of parts to
     lines does not find it, and so the project's table gives Face no line. The
     line would not meet the list rule either: "alias Jeremy" is not among the phrases of the
     pattern POSE. Brainworm has no line because his text (A04632.1, the folio text of Every
     Man in His Humour) has no catalogue record in the project's table.
  3. Additions that were not fixed in advance; each is marked on the page.
     (a) The list read by hand: the 16 lines with "parasite", every eleventh of the 268 lines
         of the first rule, and the four lines that the correction of the records added. A
         line that runs on into the line of the next person gives the rule's words to the
         wrong part (NOT_THEIR_OWN below).
     (b) Test W and the comparison in word frequencies without the two texts that are not
         wholly in English (pieces.other_language), and a look at the eight texts whose role
         list is known to be wrong (pieces.wrong_records).
     (c) The speeches without a speech prefix. The speech in which Mosca praises the parasite
         (Volpone, 3.1) was looked for in the stored text of his part, to quote it on the
         page, and was found in the part of Corvino. check_speech_prefixes.py follows that up
         for every text; the page sets the finding out. Test W and the comparison in word
         frequencies are made again without the parts that hold or lack such a speech, and
         without every text that has one.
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
    assert (R["counts"]["listed"], R["counts"]["pose"], R["counts"]["parasite"], R["counts"]["plays"]) == (283, 268, 16, 157)
    R["whole"] = None if Q.made_up() else whole_parts(t, sp, lab)
    wp = Q.word_pieces()
    rows = np.flatnonzero(t.clustered.values & (wp.n_of >= MIN_PIECES))
    R["words"] = family(wp, Q.word_vectors(wp), t, lab, "words", rows, Q.band_of(wp.n_of[rows]))
    R["counts"].update(long=int(lab[rows].sum()), long_plays=int(t.TCP[rows][lab[rows]].nunique()))
    # the same tests with the list of the table as first joined (the note of the header)
    R["first"] = None
    if not Q.made_up():
        t0 = Q.first_joined()
        pose0, para0 = listed(t0)
        lab0 = (pose0 | para0) & t.clustered.values
        F = dict(lab=lab0, counts=dict(listed=int(lab0.sum()), pose=int((pose0 & t.clustered.values).sum()),
                                       parasite=int((para0 & t.clustered.values).sum()), plays=int(t.TCP[lab0].nunique()),
                                       long=int(lab0[rows].sum()), long_plays=int(t.TCP[rows][lab0[rows]].nunique())))
        assert (F["counts"]["listed"], F["counts"]["pose"], F["counts"]["parasite"], F["counts"]["plays"]) == (279, 264, 16, 155)
        assert (F["counts"]["long"], F["counts"]["long_plays"]) == (180, 122) and not (lab0 & ~lab).any()
        F["whole"] = whole_parts(t, sp, lab0)
        F["words"] = family(wp, Q.word_vectors(wp), t, lab0, "words", rows, Q.band_of(wp.n_of[rows]))
        R["first"] = F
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


# ----------------------------------------------------------------------
# Additions made after the first runs (not fixed in advance; note 3 of the header)
# ----------------------------------------------------------------------
# The list read by hand. listed part: (the clustered part whose words they are, the words that
# the rule found). The second part has no line of its own in the project's table, because its
# line has run into the line before it.
NOT_THEIR_OWN = {
    "A07063::CASTILIO": ("A07063::FOROBOSCO", "parasite"),
    "A08262::PERIDURE": ("A08262::SYCOPHANT", "parasite"),
    "A21411::FERRIS": ("A21411::TOUCH", "poses as"),
    "A04633.2::SATAN": ("A04633.2::PUG", "assumes the identity"),
    "A04636::MAMMON": ("A04636::SURLY", "poses as"),
}
PARASITES = ["A01513.1::PASIPHILO", "A01840::MISANDER", "A02168::ATEUKIN", "A04632.6::MOSCA", "A04658::FLY", "A07024::WHIBBLE",
             "A07025::ARDELIO", "A07063::CASTILIO", "A08262::PERIDURE", "A08360::HERMON", "A08360::TYNDAR", "A09134::PEDANTE",
             "A09214::TYROPHAGUS", "A13804::APPETITUS", "A20083::DODGER", "A21159::CARISOPHUS"]
SAMPLE_STEP = 11                        # every eleventh line of the first rule, in the order of the table
SAMPLE = ["A00723::HONOUR", "A01049::ROMANELLO", "A02125::ORLANDO", "A03202::FRENCH LADY", "A04604::LUCILIO", "A04658::FRANK",
          "A06289::ASPATIA", "A07025::AUTOLYCUS", "A07246::VITELLI", "A07507::FIDELIO", "A09651::REVENGE", "A11954.10::CELIA",
          "A11978::EDGAR", "A12078::NAN", "A12148::PIMPONIO", "A12954::EUPHORBUS", "A14625::CARNAL CONCUPISCENCE",
          "A14875::GASPARO", "A17460::DORIGENE", "A19877::SCOPERTA", "A20065::LODOVICO", "A20088::GAZETTO", "A21411::FERRIS",
          "A72254::CONSTANTINA", "B14290::CYTHERIS"]
ADDED = ["A04633.2::SATAN", "A72473.23::SIR HUGH", "A72473.23::HILTS", "A72473.23::METAPHOR"]


def whole_without(W, drop, seed=37):
    """Test W as if the rows of W["T"] marked in `drop` were not in the corpus: they are left
    out, and the means of the tenths of length are taken again."""
    T = W["T"][~np.asarray(drop)]
    return {m: Q.within_play_test((T[m] - T.groupby("tenth")[m].transform("mean")).values, T.listed.values, T.TCP.values,
                                  N_SHUFFLE, seed + i) for i, m in enumerate(WHOLE)}


def pieces_without(r, drop, measure="V", seed=137):
    """The piece test for one measure as if the rows of r["T"] marked in `drop` were not in the
    corpus; the means of the bands of length are taken again."""
    T = r["T"][~np.asarray(drop)]
    c = T[measure] - T.groupby("band")[measure].transform("mean")
    return Q.within_play_test(c.values, T.listed.values, T.TCP.values, N_SHUFFLE, seed + r["measures"].index(measure))


# ----------------------------------------------------------------------
# The page
# ----------------------------------------------------------------------
REGISTER = "Do parasites, disguisers and intriguers show the widest spread of chunks across clusters?"
FALLON_30 = ("The second half considers a kind of character that threatens to break apart this explanation of what "
             "character does&mdash;a kind defined precisely by its aptitude for parody. In treating the kinds that "
             "character articulates as fundamentally alienable and endlessly manipulable, such parodic subjects aim for an "
             "elasticity that eludes and dissolves characterization. At this limit point lies the Formal Man, who, in being "
             "a version of everyone, turns out to be no one at all: &ldquo;a Negative.&rdquo;")
FALLON_39 = ("Parody points out the typicality that inhabits each individual&mdash;it reminds us that we are, as Kockelman "
             "would have it, composites of social kinds&mdash;but it also insists that to be reduced to type is to become a "
             "machine. This diagnosis of mechanical rigidity in turn discloses, as its opposite, a conviction that "
             "meaningful selfhood consists in elasticity&mdash;in the flexibility that enables one to inhabit types without "
             "being possessed by them.")
FALLON_43 = ("A similar combination of implication and impunity, and a similar determination not to be read, mark Mosca, "
             "the &ldquo;parasite&rdquo; who serves, represents, and feeds on Jonson's Volpone.")
FALLON_43_B = ("In designating him a parasite, Jonson aligns Mosca with a stock figure of Plautine and Terentian "
               "comedy&mdash;the parasite was a servant and a schemer&mdash;and one whose influence appears as well in the "
               "zanni of the commedia dell'arte.")
BRAD_62 = ("These reversals are, however, so frankly artificial that there is no point in dwelling on their lack of "
           "verisimilitude. They are closely related to other conventions, such as the dissociation of character in "
           "disguise; and in the case of Vindice's mother, there may be another explanation.")
MONTAGU_112 = ("This is the more astonishing as the author has not confined himself like all other dramatic writers to a "
               "certain theatrical character; which, formed entirely of one passion, presents to us always the Patriot, the "
               "Lover, or the Conqueror. These, still turning on the same hinge, describe, like a piece of clock-work, a "
               "regular circle of movements. In human nature, of which Shakespear's characters are a just imitation, every "
               "passion is controlled and forced into many deviations by various incidental dispositions and humours. The "
               "operations of this complicated machine are far more difficult to trace, than the steady undeviating line "
               "of the artificial character formed on one simple principle.")
MEASURE_NAME = {
    "margin": "Margin: cosine to the nearest cluster centre minus cosine to the second nearest",
    "fit": "Fit: cosine to the centre of the part's own cluster",
    "steadiness": "Steadiness: share of its cluster on the site that is with it in a refit, mean of 50 refits",
    "S": "S, spread over clusters: chance that two pieces lie in different clusters",
    "V": "V, spread without clusters: mean squared distance of a piece from the mean of the part",
}
MOSCA, FACE, BRAINWORM, VINDICE = (c for c, _ in HAND)
# Quotations, as the corpus text has them: (the part whose stored text holds the passage, the
# part that speaks it, the passage, where it stands). " / " marks the end of a verse line.
QUOTES = [
    ("A04632.6::CORVINO", MOSCA,
     "Success hath made me wanton. I could skip / Out of my skin, now, Like a subtle snake, / I am so limber. Oh! Your "
     "Parasite / Is a most precious thing, dropped from above, / Not bred amongst clods, and clot-poules, here on earth. / "
     "I muse, the mystery was not made a science, / It is so liberally professed!",
     "Mosca, alone (<i>Volpone</i>, 3.1). In the project's table the speech is in the part of Corvino"),
    ("A04632.6::CORVINO", MOSCA,
     "But your fine, elegant rascal, that can rise, / And stoop (almost together) Like and arrow; / Shoot through the air, "
     "as nimbly as a star; / Turn short, as does a swallow; and be here, / And there, and here, and yonder, all at once; / "
     "Present to any humour, all occasion; / And change a visor, swifter, then a thought!",
     "Mosca, later in the same speech"),
    (VINDICE, VINDICE, "I'll quickly turn into another.",
     "Vindice to his brother, before he puts on his disguise (<i>The Revenger's Tragedy</i>, Act 1)"),
    (VINDICE, VINDICE, "What brother? am I far enough from my self?",
     "Vindice, when he comes back in disguise (Act 1)"),
    ("A04632.1::KITELY", BRAINWORM,
     "'Slid, I cannot choose but laugh, to see myself translated thus, from a poor creature to a creator; for now must I "
     "create and intolerable sort of lies, or my present profession looses the grace",
     "Brainworm, alone, disguised as a soldier (<i>Every Man in His Humour</i>, 2.4). In the project's table the speech "
     "is in the part of Kitely"),
    (FACE, FACE,
     "Here's one from Captain Face, Sir, / Desires you meet him i'the Temple-Church, / Some half hour hence, and upon "
     "earnest business.",
     "Face, as the alchemist's servant, to Surly (<i>The Alchemist</i>, 2.3): he brings a message from Captain Face, who "
     "is himself"),
    (FACE, FACE,
     "No Lungs / Nor Lights ha'beene seen here these three weeks, Sir, / Within these doors, upon my word.",
     "Face, as Jeremy the butler, before Mammon and Surly (5.3). Lungs is one of his names as the alchemist's servant"),
]


def main():
    import re
    R = compute()
    t, names = R["t"], R["names"]
    W, Wd, Mo, file, F, cnt, lab = R["whole"], R["words"], R["model"], R["file"], R["first"], R["counts"], R["lab"]
    trial = Q.made_up()
    OUT = Q.out_dir()
    esc, table, tag = C.esc, C.table, C.tag
    pct, sg, num, pv, join = Q.pct, Q.sg, Q.num, Q.pv, Q.join
    nf = tag("new") + " <span class='muted'>not fixed in advance</span>"
    q = lambda s_: f"&ldquo;{esc(s_)}&rdquo;"
    who = lambda cid: C.who(t, cid)
    short = lambda cid: C.short(t, cid)
    count = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
             "seventeen eighteen nineteen twenty").split()
    other, wrong, P = Q.other_language(), Q.wrong_records(), Q.prefix_check()
    K = P["K"]
    by = t.set_index("character_id")
    row_of = {c: i for i, c in zip(t.index, t.character_id)}
    line = lambda cid: by.role_line[cid] if isinstance(by.role_line[cid], str) else None
    pose, para = listed(t)
    cl = t.clustered.values

    # ---------------- facts that the page states in words
    assert len(t) == 9638 and int(t.clustered.sum()) == 6466
    assert (cnt["listed"], cnt["pose"], cnt["parasite"], cnt["both"], cnt["plays"]) == (283, 268, 16, 1, 157)
    assert (cnt["long"], cnt["long_plays"]) == (184, 124)
    assert t.character_id[pose & para & cl].tolist() == ["A09134::PEDANTE"]
    # the hand list: Mosca and Vindice are listed; Face and Brainworm have no line in the table
    assert [bool(lab[row_of[c]]) for c, _ in HAND] == [True, False, False, True]
    assert "servant and parasite" in line(MOSCA) and "adopts the alias Piato" in line(VINDICE)
    assert line(FACE) is None and line(BRAINWORM) is None and by.role_match[FACE] == "none"
    face_roles = " ".join(str(by.roles[FACE]).split())
    face_line = face_roles[face_roles.index("Captain Face"):face_roles.index("Caution") + len("Caution")]
    assert face_line.startswith("Captain Face, Subtle’s associate; alias Jeremy, Lovewit’s butler and housekeeper")
    assert "Lungs" in face_line and not POSE.search(face_line) and "parasite" not in face_line
    assert "Captain \nFace, \nSubtle’s \nassociate; \nalias \nJeremy," in str(by.roles[FACE])     # one word to a line
    emi = t[t.TCP == "A04632.1"]
    assert len(emi) == 17 and emi.clustered.all() and emi.roles.isna().all() and emi.yg.isna().all()
    # the play of Face: Subtle is listed rightly, Mammon wrongly, and Surly and Dol have no line
    assert bool(lab[row_of["A04636::SUBTLE"]]) and "poses as an alchemist" in line("A04636::SUBTLE")
    assert line("A04636::DOL") is None and "poses as a lord’s sister" in face_roles
    assert sorted(short(c) for c in t.character_id[lab & (t.TCP == "A04632.6").values]) == ["Mosca", "Nano", "Volpone"]
    assert t.character_id[lab & (t.TCP == "A13843").values].tolist() == [VINDICE]
    # the list read by hand
    assert t.character_id[para & cl].tolist() == PARASITES and len(PARASITES) == 16
    assert t.character_id[pose & cl].tolist()[::SAMPLE_STEP] == SAMPLE and len(SAMPLE) == 25
    letters = lambda s_: re.sub(r"[^A-Z]", "", s_.upper())
    for a, (b, word) in NOT_THEIR_OWN.items():
        la = line(a)
        assert lab[row_of[a]] and not lab[row_of[b]] and bool(by.clustered[b]) and line(b) is None, (a, b)
        name_b = b.split("::")[1]
        assert la.upper().index(name_b) < la.lower().index(word), (a, b)       # the name of the next person, then the words
    wrong_para = [c for c in PARASITES if c in NOT_THEIR_OWN]
    wrong_sample = [c for c in SAMPLE if c in NOT_THEIR_OWN]
    wrong_added = [c for c in ADDED if c in NOT_THEIR_OWN]
    assert (len(wrong_para), len(wrong_sample), len(wrong_added)) == (2, 1, 1) and "A04636::MAMMON" not in SAMPLE
    assert "adopts the role of Pallas at the banquet" in line("B14290::CYTHERIS")
    assert all(lab[row_of[c]] for c in ADDED)
    for c, words in (("A72473.23::SIR HUGH", "poses as Captain Thumbs"), ("A72473.23::HILTS", "poses as a servingman"),
                     ("A72473.23::METAPHOR", "poses as a pursuivant")):
        assert words in line(c)
    # no line of the catalogue names an intriguer
    assert not t.role_line.fillna("").str.contains(r"intrigu|schemer|plotter", case=False, regex=True).any()
    assert names[int(by.cluster[MOSCA])] == "Intriguers & schemers"
    # the two texts that are not wholly in English hold one listed part; the eight with a wrong role list hold none
    in_other = lab & t.TCP.isin(list(other["texts"])).values
    assert sorted(other["texts"]) == ["A09214", "A11911"] and t.character_id[in_other].tolist() == ["A09214::TYROPHAGUS"]
    assert len(wrong) == 8 and not (lab & t.TCP.isin(wrong).values).any()
    Q.published("rq29-disguised-heroines", "They sit inside the region of women's parts")
    Q.published("rq30-typology-weak-structure", "Refits of the clustering agree with one another at 0.29")

    # ---------------- the speeches without a speech prefix
    E, D, M_, Z_ = P["E"], P["D"], P["M"], P["Z"]
    K1, K2, K3 = (E[E.kind == k] for k in K.KINDS)
    two = K1[K1.place.isin(K.PLACES[:2])]
    k_same, k_none = two[two.same.isin([True])], two[two.same.isna()]
    k_rest = K1[~K1.place.isin(K.PLACES[:2])]
    k3s = K3[K3.division.isin(K.SCENES)]
    z_given = Z_[Z_.kind == K.KINDS[0]]
    assert (len(K1), int(K1.words.sum()), K1.text.nunique()) == (880, 77012, 147)
    assert (len(M_), int(M_.words.sum()), M_.text.nunique()) == (508, 37278, 46)
    assert (len(k_same), len(k_none), len(k_rest), len(z_given), int(z_given.words.sum())) == (37, 77, 251, 7, 170)
    assert len(M_) + len(z_given) + len(k_same) + len(k_none) == len(two)
    assert (len(K2), int(K2.words.sum()), K2.text.nunique()) == (73, 14397, 56)
    assert (len(K3), int(K3.words.sum()), K3.text.nunique(), len(k3s), int(k3s.words.sum())) == (1326, 162646, 281, 905, 95287)
    assert (len(Z_), int(Z_.words.sum()), Z_.text.nunique()) == (511, 64936, 119)
    words_table = int(D.words_of_the_text.sum())
    assert words_table == int(t.n_words.sum()) == 8523521
    clw = t[t.clustered].set_index("character_id").n_words
    held, lacks = P["held"], P["lacks"]
    held_c, lacks_c = held[held.index.isin(clw.index)], lacks[lacks.index.isin(clw.index)]
    tenth = lambda s_: int((s_ / clw.reindex(s_.index) >= 0.10).sum())
    assert (len(held_c), tenth(held_c), len(lacks_c), tenth(lacks_c), len(P["parts"])) == (165, 56, 400, 158, 461)
    D2 = D[(D.heading_names_another > 0) | (D.in_no_part_heading_names_a_part > 0)]
    assert (len(D2), int((D2.clustered_parts > 0).sum())) == (137, 113) and set(D2.text) == P["texts"]
    # Jonson's texts: the items of his three collected volumes, and his plays printed singly
    volumes = ("A04632.", "A04633.", "A72473.")
    in_vol = t.TCP.astype(str).str.startswith(volumes)
    assert set(t.author[in_vol & (t.author.fillna("") != "")]) == {"Jonson, Ben"}
    single = sorted(set(t.TCP[t.author.fillna("").str.contains("Jonson, Ben") & ~in_vol]) & set(M_.text))
    assert single == ["A04640", "A04645", "A04658"]
    m_jonson = M_[M_.text.astype(str).str.startswith(volumes) | M_.text.isin(single)]
    hp = {c: K.of_part(E, c) for c, _ in HAND}
    assert (hp[MOSCA]["held"], hp[MOSCA]["held_speeches"], hp[MOSCA]["lacks"], hp[MOSCA]["lacks_speeches"], hp[MOSCA]["nowhere"]) == (299, 5, 494, 12, 0)
    assert (hp[BRAINWORM]["held"], hp[BRAINWORM]["held_speeches"], hp[BRAINWORM]["lacks"], hp[BRAINWORM]["lacks_speeches"]) == (633, 5, 342, 2)
    assert hp[BRAINWORM]["lacks_in"] == ["A04632.1::KITELY"] and hp[BRAINWORM]["nowhere"] == 0
    assert (hp[FACE]["held"], hp[FACE]["lacks"], hp[FACE]["nowhere"], hp[FACE]["nowhere_speeches"]) == (0, 0, 129, 9)
    assert (hp[VINDICE]["held"], hp[VINDICE]["lacks"], hp[VINDICE]["nowhere"]) == (0, 0, 0)
    knowell = M_[(M_.received_by == BRAINWORM) & (M_.heading_names == "A04632.1::KNOWELL")].words.max()
    para_row = M_[(M_.heading_names == MOSCA) & M_.begins.str.startswith("I Feare, I shall begin to grow in")].iloc[0]
    assert knowell == 561 and (para_row.words, para_row.received_by) == (271, "A04632.6::CORVINO")
    vol = E[(E.text == "A04632.6") & (E.kind == K.KINDS[1])].iloc[0]
    r3 = E[(E.text == "A11954.23") & E.begins.str.contains("Winter of our Di")].iloc[0]
    assert (vol.words, vol.heading_names) == (229, "A04632.6::VOLPONE") and vol.begins.startswith("GOod morning to the day")
    assert (r3.kind, r3.words, r3.heading_names) == (K.KINDS[2], 309, "A11954.23::RICHARD")
    assert "winter of our" not in " ".join(C.speech(t, "A11954.23::RICHARD", 10 ** 6).split()).lower()
    hier = E[(E.text == "A04942") & E.begins.str.startswith("Vindicta mihi")].iloc[0]
    assert (hier.kind, hier.place, hier.words) == (K.KINDS[2], K.PLACES[2], 330) and "Spanish Tragedy" in by.title["A04942::HIERONIMO"]
    lst = set(t.character_id[lab])
    n_lst = (len(lst & set(held.index)), len(lst & set(lacks.index)), len(lst & P["parts"]))
    lst_texts = lab & t.TCP.isin(P["texts"]).values
    assert n_lst == (5, 17, 19) and (int(lst_texts.sum()), int(t.TCP[lst_texts].nunique())) == (50, 30)
    share_held = lambda c: hp[c]["held"] / int(by.n_words[c])

    # ---------------- quotations: each must stand in the stored text of the part named as holding it
    stored = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())
    quote = {}
    for holder, speaker, text, where in QUOTES:
        plain = text.replace(" / ", " ")
        assert plain in stored(holder), f"quotation not in the corpus text: {text[:30]}"
        if holder != speaker:
            assert plain not in stored(speaker), text[:30]
        quote.setdefault(speaker, []).append(f"<blockquote>{esc(text)}<cite>{where}</cite></blockquote>")
    assert "I am the Housekeeper" in stored(FACE)

    # ---------------- tables of part 4
    part4 = []                                               # sections of part 4, in order
    state = ("<p>No piece has a cluster yet, so the piece test of part 3 cannot be made. Two things can be measured now, "
             "and they are reported here: test W, which uses the site's own vectors for whole parts, and the spread of "
             "the pieces in word frequencies.</p>" if Mo is None else
             "<p>The piece test was made in the site's space, which the question is about. Test W and the comparison in "
             "word frequencies, the only measures before the piece vectors existed, are reported with it.</p>")
    both_name = who("A09134::PEDANTE")
    span = lambda v: f"{sg(min(v), 0)} to {sg(max(v), 0)}"
    rows_read = [
        ["Every line that has the word &ldquo;parasite&rdquo;", len(PARASITES), len(PARASITES) - len(wrong_para),
         "; ".join(f"{short(c)} ({esc(str(by.title[c]))}): the parasite is {short(NOT_THEIR_OWN[c][0])}" for c in wrong_para)],
        [f"Every eleventh line of the first rule, in the order of the table", len(SAMPLE), len(SAMPLE) - len(wrong_sample),
         "; ".join(f"{short(c)} ({esc(str(by.title[c]))}): it is {short(NOT_THEIR_OWN[c][0])} who poses as someone" for c in wrong_sample)],
        ["The four lines that the correction of the records added", len(ADDED), len(ADDED) - len(wrong_added),
         "; ".join(f"{short(c)} ({esc(str(by.title[c]))}): it is {short(NOT_THEIR_OWN[c][0])} who takes another identity" for c in wrong_added)],
    ]
    est = round(cnt["pose"] * len(wrong_sample) / len(SAMPLE))
    assert est == 11
    part4.append(f"""
<h3>The listed parts</h3>
<p>{cnt['listed']} clustered parts in {cnt['plays']} plays meet the rule: {cnt['pose']} by its first half (the line says
that the character poses as someone, is disguised as someone or adopts an alias) and {cnt['parasite']} by its second
(the line calls the character a parasite). {count[cnt['both']].capitalize()} part meets both, {both_name}.
{cnt['long']} of the listed parts are six word pieces or longer, in {cnt['long_plays']} plays.</p>

<h3>The list read by hand {nf}</h3>
<p>The catalogue's lists of roles reach the project as scanned text, and a line sometimes runs on into the line of
the next person. The words that the rule finds are then that person's. To see how often this happens, lines were
read after the tests had been run.</p>
{table(["Lines read", "Lines", "The words are the part's own", "The words belong to the next person on the list"], rows_read, num=(1, 2))}
<p>In each of these cases the person whose words they are is a clustered part that has no line of its own in the
project's table, so the rule takes the wrong part and misses the right one. A fifth case was met in the play of
Face: Mammon is a listed part, because his line runs on into Surly's, and it is Surly who poses as a Spanish
count. One line of the sample, that of Cytheris in <i>Poetaster</i>, says that she &ldquo;adopts the role of Pallas
at the banquet&rdquo;: a part in a game, not a disguise. One wrong line in a sample of {len(SAMPLE)} suggests that
about {est} of the {cnt['pose']} lines of the first rule are of this kind; the sample is too small to say more
exactly. The list was not corrected by hand. A wrong line puts an ordinary part among the listed parts and leaves
a disguiser among the others. That makes the two groups more alike and works against finding a difference.</p>""")

    if not trial:
        wm, wf, ws = (W["tests"][m] for m in WHOLE)
        fw = F["whole"]["tests"]
        assert W["read"] == "no difference found" and min(wm["p"], wf["p"], ws["p"]) > 0.4
        assert all(d["lo"] < 0 < d["hi"] for d in (wm, wf, ws))
        assert (W["n"], W["listed"], wm["plays"], wm["n1"], wm["n0"]) == (6466, 283, 157, 283, 2134)
        assert round(W["own_is_nearest"], 3) == 0.962
        assert F["whole"]["read"] == "no difference found" and (fw["margin"]["plays"], fw["margin"]["n1"], fw["margin"]["n0"]) == (155, 279, 2104)
        assert min(fw[m]["p"] for m in WHOLE) > 0.4
        TW = W["T"]
        all_mean = {m: float(TW[m].mean()) for m in WHOLE}
        edge = {m: max(abs(W["tests"][m]["lo"]), abs(W["tests"][m]["hi"])) / all_mean[m] for m in WHOLE}
        assert edge["margin"] < 0.13 and edge["fit"] < 0.05 and edge["steadiness"] < 0.07
        rows_w = [[MEASURE_NAME[m], num(W["means"][m][0], 4), num(W["means"][m][1], 4), sg(W["tests"][m]["diff"], 4),
                   f"{sg(W['tests'][m]['lo'], 4)} to {sg(W['tests'][m]['hi'], 4)}", pv(W["tests"][m]["p"])] for m in WHOLE]
        hand_w = W["hand"]
        assert all(hand_w[c]["nearest"] == hand_w[c]["cluster"] and hand_w[c]["tenth"] == 9 for c, _ in HAND)
        band_w = hand_w[MOSCA]["band_n"]
        assert {hand_w[c]["band_n"] for c, _ in HAND} == {band_w} and band_w == int((TW.tenth == 9).sum())
        rows_hw = [[who(c), src, "yes" if hand_w[c]["listed"] else "no", f"{hand_w[c]['n_words']:,}", C.clink(names, hand_w[c]["cluster"]),
                    C.clink(names, hand_w[c]["second"]), num(hand_w[c]["margin"], 3), f"{hand_w[c]['margin_pct']:.2f}",
                    num(hand_w[c]["fit"], 3), f"{hand_w[c]['fit_pct']:.2f}", num(hand_w[c]["steadiness"], 3),
                    f"{hand_w[c]['steadiness_pct']:.2f}"] for c, src in HAND]
        hm, hf, hb, hv = hand_w[MOSCA], hand_w[FACE], hand_w[BRAINWORM], hand_w[VINDICE]
        # the sentences on the four parts
        assert min(hf["margin_pct"], hf["fit_pct"], hf["steadiness_pct"]) > 0.65
        # The historical fit put Mosca below the tenth percentile of steadiness.
        # Different local k-means refits can move this descriptive percentile;
        # the page prints it directly. Its textual comparison is to the median.
        assert hm["fit_pct"] < 0.20 and hm["steadiness_pct"] < 0.50 and 0.30 < hm["margin_pct"] < 0.45
        assert hb["fit_pct"] < 0.10 and 0.45 < hb["margin_pct"] < 0.60 and 0.20 < hb["steadiness_pct"] < 0.35
        assert 0.45 < hv["margin_pct"] < 0.60 and 0.50 < hv["fit_pct"] < 0.65 and 0.20 < hv["steadiness_pct"] < 0.35
        pc_of = lambda m, k_: 100 * W["tests"][m][k_] / all_mean[m]
        fig_wp = C.interval_svg(["Margin", "Fit", "Steadiness"], [pc_of(m, "diff") for m in WHOLE], [pc_of(m, "lo") for m in WHOLE],
                                [pc_of(m, "hi") for m in WHOLE], fmt="{:+.1f}%", ref=0.0, ref_label="no difference", left=110)
        assert all(abs(pc_of(m, "diff")) < 3 and -13 < pc_of(m, "lo") < 0 < pc_of(m, "hi") < 13 for m in WHOLE)
        part4.append(f"""
<h3>Test W. Are the listed parts harder to place as wholes?</h3>
{table(["Measure of a whole part, in the site's space", "Listed parts: mean", "Other clustered parts: mean", "Listed minus the other parts of the same plays, at equal length", "95% interval", "p"], rows_w, num=(1, 2, 3, 4, 5))}
<p class="muted">The {W['n']:,} clustered parts; {W['listed']} are listed. The means are over all clustered parts. The
comparison is made inside the {wm['plays']} plays that have listed parts and other clustered parts ({wm['n1']} listed and
{wm['n0']:,} other parts); each measure is taken minus its mean over the clustered parts in the same tenth of length.
p: the label dealt again among the parts of each play {N_SHUFFLE:,} times, two-sided. Interval: whole plays drawn
again 2,000 times.</p>
<div class="fig">{fig_wp}</div>
<p class="muted">The three differences of the table (listed parts minus the other parts of the same plays, at equal
length), each as a percentage of the mean of its measure over all clustered parts, so that the three can stand on
one scale. Each line is the 95% interval of the table. Every interval crosses the dashed line: none of the three
measures shows a difference.</p>
<p><b>Reading by the rule (from the margin): {W['read']}.</b> For {pct(W['own_is_nearest'])} of the clustered parts
the cluster on the site is the cluster whose centre is nearest, so the margin says by how much the part's own
cluster stands ahead of the next. The listed parts do not lie nearer to a second cluster than the other parts of
their plays. They do not fit their own cluster less well, and their company does not change more from one fit to
the next. The intervals are narrow. Set against the mean of each measure over all clustered parts, they exclude a
difference of more than {pct(edge['margin'], 0)} of the mean margin, {pct(edge['fit'], 0)} of the mean fit and
{pct(edge['steadiness'], 0)} of the mean steadiness, in either direction.</p>""")

    # word frequencies
    wv, wvd = Wd["tests"]["V"], Wd["tests_d"]["V"]
    Tv = Wd["T"]
    if not trial:
        assert (Wd["n"], Wd["listed"], wv["plays"], wv["n1"], wv["n0"]) == (2407, 184, 123, 183, 620)
        assert wv["p"] > 0.4 and wv["lo"] < 0 < wv["hi"] and wvd["p"] > 0.4
        fv = F["words"]["tests"]["V"]
        assert (fv["plays"], fv["n1"], fv["n0"]) == (121, 179, 611) and fv["p"] > 0.4
        assert (F["counts"]["listed"], F["counts"]["plays"], F["counts"]["long"], F["counts"]["long_plays"]) == (279, 155, 180, 122)
        assert sorted(t.character_id[lab & ~F["lab"]]) == sorted(ADDED)
    rows_v = [[MEASURE_NAME["V"], num(Wd["means"]["V"][0], 1), num(Wd["means"]["V"][1], 1), sg(wv["diff"], 1),
               f"{sg(wv['lo'], 1)} to {sg(wv['hi'], 1)}", pv(wv["p"]), sg(wvd["diff"], 1), pv(wvd["p"])]]
    HEAD_V = ["Measure", "Listed parts: mean", "Other measured parts: mean", "Listed minus the other parts of the same plays, at equal length",
              "95% interval", "p", "The same with the distance from the play held equal", "p"]
    hand_v = Wd["hand"]
    rows_hv = [[who(c), hand_v[c]["n"], Q.BAND_NAMES[int(Tv.band[row_of[c]])], f"{hand_v[c]['band_n']:,}", num(hand_v[c]["V"], 1),
                f"{hand_v[c]['V_pct']:.2f}"] for c, _ in HAND if c in hand_v]
    words_html = f"""
<h3>Word frequencies. Do the pieces of listed parts differ more from one another?</h3>
{table(HEAD_V, rows_v, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">{Wd['n']:,} clustered parts of {count[MIN_PIECES]} word pieces or more; {Wd['listed']} are listed. The
comparison is made inside the {wv['plays']} plays that have measured parts of both kinds ({wv['n1']} listed and
{wv['n0']} other parts); V is taken minus its mean over the measured parts in the same band of length. p and interval
as in test W. The distance from the play is defined for the site's space; it is held equal here only because the
fixed code does so for every representation.</p>"""
    if not trial:
        assert len(rows_hv) == 4 and all(0.2 < hand_v[c]["V_pct"] < 0.5 for c, _ in HAND)
        words_html += f"""
<p>Each piece of 200 words is described by how often it uses each of the 200 commonest word forms of the corpus.
By that measure the pieces of a listed part differ from one another as much as the pieces of the other parts of
its play: the difference in V is {sg(wv['diff'], 1)}, which is {pct(abs(wv['diff']) / float(Tv.V.mean()))} of the mean V
of all measured parts, with p = {pv(wv['p'])}. <a href="rq36-sequence-of-positions.html">RQ36</a> (part 4) shows that
most of V in word frequencies comes from counting words in pieces of 200. That was not separated here, because
there is no difference to explain.</p>"""
    part4.append(words_html)

    # the model's pieces
    if Mo is not None:
        u, dbl, raw = Mo["usable"], R["double"], R["raw"]
        rows_m = [[MEASURE_NAME[m], num(Mo["means"][m][0], 4), num(Mo["means"][m][1], 4), sg(Mo["tests"][m]["diff"], 4),
                   f"{sg(Mo['tests'][m]['lo'], 4)} to {sg(Mo['tests'][m]['hi'], 4)}", pv(Mo["tests"][m]["p"]),
                   sg(Mo["tests_d"][m]["diff"], 4), pv(Mo["tests_d"][m]["p"])] for m in Mo["measures"]]
        rows_c = [["Pieces of 256 tokens (the test)", sg(Mo["tests"]["S"]["diff"], 4), pv(Mo["tests"]["S"]["p"]), Mo["read"]],
                  ["Check (a): pieces of twice the size", sg(dbl["tests"]["S"]["diff"], 4), pv(dbl["tests"]["S"]["p"]), dbl["read"]],
                  ["Check (b): distance from the play held equal", sg(Mo["tests_d"]["S"]["diff"], 4), pv(Mo["tests_d"]["S"]["p"]), Mo["read_d"]]]
        rows_raw = [[MEASURE_NAME["V"], num(raw["means"]["V"][0], 4), num(raw["means"]["V"][1], 4), sg(raw["tests"]["V"]["diff"], 4),
                     f"{sg(raw['tests']['V']['lo'], 4)} to {sg(raw['tests']['V']['hi'], 4)}", pv(raw["tests"]["V"]["p"]),
                     sg(raw["tests_d"]["V"]["diff"], 4), pv(raw["tests_d"]["V"]["p"])]]
        hand_m = Mo["hand"]
        rows_hm = [[who(c), hand_m[c]["n"], C.clink(names, int(by.cluster[c])), " ".join(str(k_) for k_ in hand_m[c]["seq"]),
                    f"{hand_m[c]['S']:.2f}", f"{hand_m[c]['S_pct']:.2f}", num(hand_m[c]["V"], 4), f"{hand_m[c]['V_pct']:.2f}"]
                   for c, _ in HAND if c in hand_m]
        dm = Mo["tests"]["S"]
        f_s = [("Pieces of 256 tokens (the test)", Mo["tests"]["S"]), ("Check (a): pieces of twice the size", dbl["tests"]["S"]),
               ("Check (b): distance from the play held equal", Mo["tests_d"]["S"])]
        fig_s = C.interval_svg([lab_ for lab_, _ in f_s], [d_["diff"] for _, d_ in f_s], [d_["lo"] for _, d_ in f_s],
                               [d_["hi"] for _, d_ in f_s], fmt="{:+.4f}", ref=0.0, ref_label="no difference", left=270)
        part4.append(f"""
<h3>The site's space. Can a piece be given a cluster?</h3>
<p>{pct(u['share'])} of the {u['pieces']:,} pieces of the measured parts fall in the cluster of their own part. If the
clusters of the pieces had nothing to do with the parts, {pct(u['chance'])} would. The rule asks for at least twice
that: the clusters of pieces are <b>{'usable' if u['ok'] else 'not usable'}</b>. The pieces fall in {u['kinds']} of the 25
clusters, and the largest holds {pct(u['largest'])} of them.</p>

<h3>The site's space. The piece test: are the pieces of listed parts spread wider?</h3>
{table(HEAD_V, rows_m, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">{Mo['n']:,} clustered parts of {count[MIN_PIECES]} pieces or more; {Mo['listed']} are listed. Inside the
{dm['plays']} plays that have measured parts of both kinds ({dm['n1']} listed and {dm['n0']} other parts); each measure
is taken minus its mean over the measured parts in the same band of length.</p>
<p><b>Reading by the rule (from S): {Mo['read']}.</b></p>
{table(["", "S: listed minus others", "p", "Reading"], rows_c, num=(1, 2))}
<p class="muted">The rating asks whether the two checks repeat the test (same side, p below 0.05).</p>
<div class="fig">{fig_s}</div>
<p class="muted">S, the chance that two pieces of a part lie in different clusters: listed parts minus the other
parts of the same plays, at equal length. Each line is a 95% interval (whole plays drawn again 2,000 times). An
interval that crosses the dashed line includes no difference.</p>
{table(["Unadjusted vectors"] + HEAD_V[1:], rows_raw, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">V with the vectors as embedded. In the site's space the pieces of a part that differs little from
the rest of its play point more widely whatever the part says (part 3), so V is to be read from this table.</p>

<h3>The site's space. The pieces of the four parts of the hand list</h3>
{table(["Part", "Pieces", "Cluster of the part on the site", "Clusters of its pieces, in the order of the play", "S", "Share of its band with a smaller S", "V", "Share of its band with a smaller V"], rows_hm, num=(1, 4, 5, 6, 7))}
<p class="muted">Described, not tested: four parts cannot test a statement about a kind of part.</p>""")

    # the hand list, with what exists now
    if not trial:
        part4.append(f"""
<h3>The four parts of the register's hand list</h3>
{table(["Part", "Source", "Listed by the rule", "Words", "Cluster on the site", "Second nearest cluster", "Margin", "Share of its tenth with a smaller margin", "Fit", "Share with a smaller fit", "Steadiness", "Share with a smaller steadiness"], rows_hw, num=(3, 6, 7, 8, 9, 10, 11))}
<p class="muted">Whole parts in the site's space. All four are in the longest tenth of the clustered parts
({band_w} parts), and for each the cluster on the site is the cluster whose centre is nearest. Fit is the figure
that a character page calls Typicality.</p>
{table(["Part", "Word pieces", "Band of length", "Parts in the band", "V", "Share of its band with a smaller V"], rows_hv, num=(1, 3, 4, 5))}
<p class="muted">The spread of the pieces in word frequencies.</p>
<p>Described, not tested. Face stands above the middle of the parts of his length in all three measures of the
whole part: his margin is larger than that of {pct(hf['margin_pct'], 0)} of them, his fit than that of
{pct(hf['fit_pct'], 0)} and his steadiness than that of {pct(hf['steadiness_pct'], 0)}. Vindice is near the middle in
margin and fit ({pct(hv['margin_pct'], 0)} and {pct(hv['fit_pct'], 0)}) and lower in steadiness ({pct(hv['steadiness_pct'], 0)}).
Mosca and Brainworm fit their clusters less well than most parts of their length: Mosca's fit is larger than that
of {pct(hm['fit_pct'], 0)} of them and his steadiness than that of {pct(hm['steadiness_pct'], 0)}; Brainworm's fit is
larger than that of {pct(hb['fit_pct'], 0)}. In word frequencies none of the four has a wide spread of pieces: each
lies below the middle of its band of length.</p>
<p>The steadiness percentiles use fifty refits. Mosca stood above 9.7% of his length group on the earlier
<a href="https://github.com/hkim1596/early-modern-drama-character-clustering/blob/f40e2d6b9c6fc7d59f22a668a3d37589f632a639/docs/case-studies/rq37_parts.csv">published refits</a> and above {pct(hm['steadiness_pct'], 1)} on the current refits. This crosses the earlier
description’s tenth-percentile boundary; on both runs he is below the median. Fit and margin use the recorded partition. These named checks
describe individual parts and do not enter the rating.</p>
<p>So two of the four parts are placed less surely than most parts, one more surely, and one about as surely.
That is no test of the register's claim. The four were named because a reader found them elastic, a value for a
single part is unstable, and the stored text of Mosca and of Brainworm is not wholly their own, as the next
section shows.</p>""")

    # ---------------- speeches without a speech prefix
    def krow(label, x, texts=True):
        return [label, f"{len(x):,}", f"{int(x.words.sum()):,}", x.text.nunique() if texts else ""]

    rows_k = [
        krow("Speech elements without a speech prefix. Stage 01 gives each to the last prefix read", K1),
        krow("&emsp;of them: the speech opens a scene or follows a list of names, and the heading names another part than "
             "the one that received it (stored under another part)", M_),
        krow("&emsp;the heading names a part, and the last prefix has no part in the table (in no part)", z_given),
        krow("&emsp;the heading names the part that received the speech (stage 01 was right)", k_same),
        krow("&emsp;the heading names no part of the text, or two equally well (nothing is concluded)", k_none),
        krow("&emsp;the speech follows another stage direction or another speech (nothing is concluded)", k_rest),
        krow("Speech elements before the first speech prefix of the file. Stage 01 drops them", K2),
        krow("Lines outside any speech element, in a division of the file that has speeches. Stage 01 does not read them", K3),
        krow("&emsp;of them in scenes, acts and plays without divisions", k3s),
        krow("In no part, though a heading gives the speech to a part of the text (from the three kinds together)", Z_),
    ]
    top = D.sort_values("words_heading_names_another", ascending=False).head(10)
    by_text = t.drop_duplicates("TCP").set_index("TCP")
    has_title = lambda tcp: isinstance(by_text.title[tcp], str) and by_text.title[tcp] not in ("", tcp)
    title_of = lambda tcp: f"<i>{esc(by_text.title[tcp])}</i>" if has_title(tcp) else "no title in the project's table"
    rows_top = [[r_.text, title_of(r_.text), int(r_.heading_names_another), f"{int(r_.words_heading_names_another):,}",
                 f"{int(r_.words_of_the_text):,}", pct(r_.words_heading_names_another / r_.words_of_the_text)] for r_ in top.itertuples()]
    assert top.text.iloc[0] == "A02284" and "A04632.6" in set(top.text) and "A04632.1" not in set(top.text)
    rows_hp = [[who(c), f"{int(by.n_words[c]):,}", f"{hp[c]['held']:,}" + (f" ({hp[c]['held_speeches']} speeches)" if hp[c]["held"] else ""),
                pct(share_held(c)) if hp[c]["held"] else "",
                f"{hp[c]['lacks']:,}" + (f" ({hp[c]['lacks_speeches']} speeches)" if hp[c]["lacks"] else ""),
                f"{hp[c]['nowhere']:,}" + (f" ({hp[c]['nowhere_speeches']} speeches)" if hp[c]["nowhere"] else "")] for c, _ in HAND]
    assert 0.04 < share_held(MOSCA) < 0.05 and 0.19 < share_held(BRAINWORM) < 0.20
    sp2 = K.against_second_printing(E, t)
    assert sp2 == dict(speeches=30, short=2, not_found=0, one_part=27, agree=27, two_parts=1, two_parts_with_the_named=1, in_receiver=0)
    read_rows = E[E.text.isin(["A04632.6", "A04632.1"]) & (E.place == K.PLACES[0]) & E.kind.isin(K.KINDS[:2])]
    assert len(read_rows) == 72 and para_row.heading == "MOSCA."
    robust_html = ""
    same_m = True
    if not trial:
        drop_p, drop_t = TW.character_id.isin(P["parts"]).values, TW.TCP.isin(P["texts"]).values
        dv_p, dv_t = Tv.character_id.isin(P["parts"]).values, Tv.TCP.isin(P["texts"]).values
        zero = whole_without(W, np.zeros(len(TW), dtype=bool))
        assert all(abs(zero[m]["diff"] - W["tests"][m]["diff"]) < 1e-12 and zero[m]["p"] == W["tests"][m]["p"] for m in WHOLE)
        variants = [("All parts (the test as fixed)", W["tests"], wv),
                    (f"Without the {int(drop_p.sum())} clustered parts that hold or lack such a speech", whole_without(W, drop_p), pieces_without(Wd, dv_p)),
                    (f"Without every text that has such a speech ({int(drop_t.sum()):,} clustered parts)", whole_without(W, drop_t), pieces_without(Wd, dv_t))]
        assert (int(drop_p.sum()), int(dv_p.sum())) == (461, 282) and int((drop_p & TW.listed.values).sum()) == 19
        assert all(min(w_[m]["p"] for m in WHOLE) > 0.4 and v_["p"] > 0.4 for _, w_, v_ in variants)
        v_zero = pieces_without(Wd, np.zeros(len(Tv), dtype=bool))
        assert abs(v_zero["diff"] - wv["diff"]) < 1e-12 and v_zero["p"] == wv["p"]
        model_rb, none_changes = "", "No reading changes."
        if Mo is not None:
            # the state after the server run: the piece test in the site's space, in the same two ways
            Tmo = Mo["T"]
            mo_p, mo_t = Tmo.character_id.isin(P["parts"]).values, Tmo.TCP.isin(P["texts"]).values
            m_zero = pieces_without(Mo, np.zeros(len(Tmo), dtype=bool), "S")
            assert abs(m_zero["diff"] - Mo["tests"]["S"]["diff"]) < 1e-12 and m_zero["p"] == Mo["tests"]["S"]["p"]
            m_p, m_t = pieces_without(Mo, mo_p, "S"), pieces_without(Mo, mo_t, "S")
            m_reads = [read_pieces(m_p), read_pieces(m_t)]
            same_m = all(x == Mo["read"] for x in m_reads)
            model_rb = (f"<p>The piece test in the site's space (S) was made again in the same two ways. Without the "
                        f"{int(mo_p.sum())} measured parts that hold or lack such a speech, the difference between listed "
                        f"parts and the others is {sg(m_p['diff'], 4)} (p = {pv(m_p['p'])}; {m_p['n1']} listed parts in "
                        f"{m_p['plays']} plays): {m_reads[0]}. Without every text that has such a speech "
                        f"({int(mo_t.sum())} measured parts) it is {sg(m_t['diff'], 4)} (p = {pv(m_t['p'])}; {m_t['n1']} "
                        f"listed parts in {m_t['plays']} plays): {m_reads[1]}. "
                        + ("Both read as the test with all parts does." if same_m else
                           f"The test with all parts reads: {Mo['read']}. A reading that differs here rests in part on "
                           "the parts or the texts left out.") + "</p>")
            if not same_m:
                none_changes = "No reading of test W or of the comparison in word frequencies changes; the piece test in the site's space is given above."
        rows_rb = [[lab_, sg(w_["margin"]["diff"], 4), pv(w_["margin"]["p"]), sg(w_["fit"]["diff"], 4), pv(w_["fit"]["p"]),
                    sg(w_["steadiness"]["diff"], 4), pv(w_["steadiness"]["p"]), f"{w_['margin']['n1']} in {w_['margin']['plays']}",
                    sg(v_["diff"], 1), pv(v_["p"]), f"{v_['n1']} in {v_['plays']}"] for lab_, w_, v_ in variants]
        robust_html = f"""
<p><b>What it means for the tests of this page.</b> Of the {cnt['listed']} listed parts, {n_lst[2]} hold such a speech of
another part or lack one of their own ({count[n_lst[0]]} hold one, {n_lst[1]} lack one), and {int(lst_texts.sum())} are in
the {len(P['texts'])} texts that have such a speech. Test W and the comparison in word frequencies were made again
without those parts, and again without those texts, with the means of the tenths and bands of length taken
again.</p>
{table(["", "Margin: listed minus others", "p", "Fit", "p", "Steadiness", "p", "Listed parts, in plays", "V in word frequencies", "p", "Listed parts, in plays"], rows_rb, num=(1, 2, 3, 4, 5, 6, 8, 9))}
{model_rb}
<p>{none_changes} For the four parts of the hand list the matter is different, because a value for one
part depends on the words of that part. {esc(short(MOSCA))}'s stored part holds {hp[MOSCA]['held']} words of other
persons ({pct(share_held(MOSCA))} of it) and lacks {hp[MOSCA]['lacks']} of his own, among them the speech in praise of the
parasite. {esc(short(BRAINWORM))}'s stored part holds {hp[BRAINWORM]['held']} words of other persons
({pct(share_held(BRAINWORM))} of it), of which {int(knowell)} are a soliloquy of Knowell, and lacks {hp[BRAINWORM]['lacks']}
of his own. {esc(short(FACE))}'s part holds no speech of another and lacks {hp[FACE]['nowhere']} words that are in
no part. The low fit of Brainworm in the table above may be owed in part to the fifth of his stored text that is
not his. That cannot be settled without embedding the parts again.</p>"""
    part4.append(f"""
<h3>Speeches without a speech prefix {nf}</h3>
<p><b>How it was found.</b> The speech in which Mosca praises the parasite (<i>Volpone</i>, 3.1; quoted in part 5)
was looked for in the stored text of his part, to quote it on this page. It is not there. It is in the part of
Corvino. Brainworm's speech on his disguise is in the part of Kitely.</p>
<p><b>Why.</b> Jonson's folio prints his plays in the classical way. A scene is headed by the names of the
persons in it, and the first speech has no speech prefix, because the first person named speaks it. Scene 1 of
Act 3 is headed &ldquo;MOSCA.&rdquo; and the speech follows without a prefix. Translations of Terence, Seneca,
Guarini and Tasso are printed in the same way. The first stage of the project's pipeline
(<code>code/01_build_corpus.py</code>) reads the speech elements of a text file in order and gives a speech
without a prefix to the last prefix read, which at the start of a scene is whoever spoke last in the scene
before: at the end of Act 2 that is Corvino. The same stage drops a speech that stands before the first prefix of
a file, and it does not read lines that stand outside a speech element.</p>
{table(["What the check counts", "Speeches", "Words", "Texts"], rows_k, num=(1, 2, 3))}
<p class="muted">From <a href="speech_prefix_speeches.csv">speech_prefix_speeches.csv</a>, written by
<code>check_speech_prefixes.py</code>; the header of that script gives the rule in full. The corpus has 557 texts,
and the parts of the project's table hold {words_table:,} words. The heading of a speech is the row of headings
and stage directions directly before it; its first name is matched to the parts of the text by its letters. For
lines outside a speech element the question is asked only in a scene, an act or a play without divisions, where
such lines are speech; in a masque much of what stands outside the speech elements is description.</p>
<p>By this estimate {len(M_)} speeches ({int(M_.words.sum()):,} words, in {M_.text.nunique()} texts) are stored under a part that
does not speak them, and {len(Z_)} speeches ({int(Z_.words.sum()):,} words, in {Z_.text.nunique()} texts) that a heading
gives to a part are in no part. {len(m_jonson)} of the {len(M_)} are in texts of Jonson: the texts of the three
volumes of his works that the corpus has (text ids that begin A04632, A04633 and A72473) and three plays printed
singly. Among the speeches
in no part are
the first speech of <i>Volpone</i> (&ldquo;Good morning to the day; and, next, my gold&rdquo;, {int(vol.words)} words) and,
in the Folio text of <i>Richard the Third</i>, the soliloquy that opens the play ({int(r3.words)} words): its lines stand
outside any speech element of the file. {len(held_c)} clustered parts hold a speech of another part, {tenth(held_c)} of
them for a tenth of their words or more. {len(lacks_c)} lack a speech of their own; for {tenth(lacks_c)} of them the
missing words come to a tenth or more of the words they have. {len(P['parts'])} of the 6,466 clustered parts are of one
kind or the other, in
{int((D2.clustered_parts > 0).sum())} texts. Against the whole table the words are few
({pct((int(M_.words.sum()) + int(Z_.words.sum())) / words_table)} of its words); in the texts concerned they are not.</p>
{table(["Text", "Title in the project's table", "Speeches stored under another part", "Their words", "Words of the text in the table", "Share"], rows_top, num=(2, 3, 4, 5))}
<p class="muted">The ten texts with the most words stored under another part. Every text is in
<a href="speech_prefix_check.csv">speech_prefix_check.csv</a>.</p>
<p><b>How far the estimate can be trusted.</b> It is a rule of thumb and not an edition. Three things were done
to check it. The 72 speeches that open a scene of <i>Volpone</i> or of <i>Every Man in His Humour</i> were read
one by one, the heading beside the first words of the speech: in each, the part that the rule names is the
speaker of that speech in the play (no edition was collated). <i>Every Man Out of His Humour</i> is in the corpus
twice, in the folio text and in a quarto that prints a prefix before every speech. Of the {sp2['speeches']} speeches that
the folio headings give to a part, {sp2['short']} are too short to look up and {sp2['two_parts']} is found in two parts of the
quarto; each of the other {sp2['one_part']} is found in one part of the quarto, and it is the part that the rule names.
Rows of about twenty other texts were read in samples, and that reading changed the rule several times before
the figures were fixed; the project's log records each change. Two kinds of error are known. Where a text prints its title or a long direction before the
first speech of a division, the part named may not be the speaker. A name can be matched to a part with a like
name. The counts are too low rather than too high: where a heading fits no part nothing is concluded, and a
speech that follows an entrance in the middle of a scene is not counted at all. Hieronimo's &ldquo;Vindicta
mihi&rdquo; in <i>The Spanish Tragedy</i> ({int(hier.words)} words) is such a speech: its lines stand outside any
speech element, after the direction for his entrance, and are in no part.</p>
{table(["Part of the hand list", "Words of the stored part", "Words of other persons in it", "Share of the part", "Words of its own stored under another part", "Words of its own in no part"], rows_hp, num=(1, 2, 3, 4, 5))}
<p class="muted">From the rows of the check that open a scene. Songs and letters in the middle of a scene are not
counted here.</p>
{robust_html}
<p><b>Nothing was changed.</b> The project's table, its vectors and the site are as they were. To give these
speeches to the parts that the headings name would change the text of several hundred parts, and with it their
vectors and the clusters. That is a decision for the owner of the project; it is recorded as an open item in the
project's log (PROVENANCE_LOG, Entry 023).</p>""")

    # ---------------- the two texts not wholly in English; the eight texts with a wrong role list
    if not trial:
        d_o = TW.TCP.isin(list(other["texts"])).values
        w_o, v_o = whole_without(W, d_o), pieces_without(Wd, Tv.TCP.isin(list(other["texts"])).values)
        tyro = "A09214::TYROPHAGUS"
        clean_model_html = ""
        if Mo is not None:
            model_clean = pieces_without(Mo, Mo["T"].TCP.isin(other["texts"]).values, "S")
            tyro_pieces = Mo["T"].loc[Mo["T"].character_id == tyro, "n"]
            token_note = (f"Tyrophagus has {int(tyro_pieces.iloc[0])} token-based pieces and enters this test. "
                          if len(tyro_pieces) else "")
            clean_model_html = (f"<p>For the main 256-token test, excluding the two texts gives a spread "
                                f"difference of {sg(model_clean['diff'], 4)} (95% interval {sg(model_clean['lo'], 4)} "
                                f"to {sg(model_clean['hi'], 4)}; p = {pv(model_clean['p'])}, {model_clean['plays']} "
                                f"plays). {token_note}The rule reads: {read_pieces(model_clean)}.</p>")
        assert int((d_o & TW.listed.values).sum()) == 1 and tyro not in set(Tv.character_id) and int(by.n_words[tyro]) == 804
        assert min(w_o[m]["p"] for m in WHOLE) > 0.4 and v_o["p"] > 0.4 and v_o["n1"] == wv["n1"]
        part4.append(f"""
<h3>Two texts that are not wholly in English, and eight with a wrong role list {nf}</h3>
<p>Two texts of the corpus hold Latin (<a href="rq35-drift-or-reversal.html">RQ35</a>, part 4, gives the rule that
finds them). One listed part is in them: Tyrophagus, the parasite of the Latin comedy <i>Pedantius</i>
({int(by.n_words[tyro])} words; too short for six 200-word pieces). Without the two texts, test W gives a difference in margin of
{sg(w_o['margin']['diff'], 4)} (p = {pv(w_o['margin']['p'])}), and for fit and steadiness p = {pv(w_o['fit']['p'])} and
{pv(w_o['steadiness']['p'])}; the difference in V is {sg(v_o['diff'], 1)} (p = {pv(v_o['p'])}). Neither reading changes.</p>
{clean_model_html}
<p>The eight texts whose role list is known to be wrong (<a href="record_check.csv">record_check.csv</a>; they
were recorded and not corrected) hold no listed part.</p>""")

    # ---------------- the file
    cols = dict(character_id=t.character_id[cl].values, title=t.title[cl].values,
                listed_by=np.where((pose & para)[cl], "both", np.where(pose[cl], "poses or disguised", np.where(para[cl], "parasite", ""))),
                hand_list=["yes" if c in dict(HAND) else "" for c in t.character_id[cl]], words=t.n_words[cl].values)
    out = pd.DataFrame(cols)
    if not trial:
        assert (TW.character_id.values == out.character_id.values).all()
        out["tenth_of_length"] = TW.tenth.values + 1
        out["cluster"], out["nearest_cluster"], out["second_nearest_cluster"] = TW.cluster.values, TW.nearest.values, TW.second.values
        for m in WHOLE:
            out[m] = TW[m].round(4).values
    vmap = dict(zip(Tv.character_id, zip(Tv.n, Tv.V)))
    out["word_pieces"] = [vmap[c][0] if c in vmap else "" for c in out.character_id]
    out["V_word_frequencies"] = [round(float(vmap[c][1]), 3) if c in vmap else "" for c in out.character_id]
    if Mo is not None:
        mm = Mo["T"].set_index("character_id")
        rr = R["raw"]["T"].set_index("character_id")
        out["pieces_256_tokens"] = [int(mm.n[c]) if c in mm.index else "" for c in out.character_id]
        out["S_site"] = [round(float(mm.S[c]), 4) if c in mm.index else "" for c in out.character_id]
        out["V_unadjusted"] = [round(float(rr.V[c]), 6) if c in rr.index else "" for c in out.character_id]
    out["words_of_other_parts_held"] = [int(held.get(c, 0)) for c in out.character_id]
    out["words_of_its_own_stored_elsewhere_or_nowhere"] = [int(lacks.get(c, 0)) for c in out.character_id]
    out.to_csv(OUT / "rq37_parts.csv", index=False, lineterminator="\n")
    assert (out.listed_by != "").sum() == cnt["listed"]

    stored_result = "The tests give the same reading after the affected parts or their texts are removed."
    if not same_m:
        stored_result = (f"Removing affected parts gives {m_reads[0]} (p = {pv(m_p['p'])}); excluding their whole "
                         f"texts gives {m_reads[1]} (p = {pv(m_t['p'])}). These sensitivity checks do not set the rating.")
    # ---------------- sentences that depend on the state of the piece vectors
    rating = R["rating"]
    if not trial:
        first_words = ("Two things can be measured now" if Mo is None else
                       "Two other things were measured before the piece vectors existed")
        now_line = (
            f"{first_words}, and neither finds a difference. The catalogue's lists of roles say of "
            f"{cnt['listed']} clustered parts that the character poses as someone, is disguised or adopts an alias, or is a "
            f"parasite. As wholes, these parts are placed in a cluster of the site as surely as the other parts of their "
            f"own plays: the margin between the nearest and the second nearest cluster centre differs by "
            f"{sg(wm['diff'], 3)} (95% interval {sg(wm['lo'], 3)} to {sg(wm['hi'], 3)}; p = {pv(wm['p'])}), and neither the fit "
            f"to their own cluster nor the steadiness of their company over 50 refits differs (p = {pv(wf['p'])} and "
            f"{pv(ws['p'])}). In the frequencies of the commonest words, the pieces of a listed part differ from one "
            f"another as much as those of the other parts of its play (p = {pv(wv['p'])}). Of the four parts that the "
            f"register names, Mosca and Brainworm fit their clusters less well than most parts of their length, Face "
            f"better than most, and Vindice lies near the middle; four parts are not a test. The list is imperfect: it rests "
            f"on scanned role lists, in a sample of {len(SAMPLE)} of its lines one belongs to another person, it cannot find "
            f"intriguers, and it misses Face.")
        defect_line = (
            f" While this page was written a defect of the project's table was found. In texts printed without a "
            f"speech prefix at the head of a scene, the first speech is stored under whoever spoke last: Mosca's speech "
            f"in praise of the parasite is in the part of Corvino. A check estimates {len(M_)} speeches stored under "
            f"another part and {len(Z_)} that are in no part (part 4). {stored_result}")
    else:
        now_line, defect_line = "The figures on this trial page are made up.", ""
    if Mo is None:
        state_line = ("The run that makes them is prepared (see RQ34) and should take about ten minutes on the project's server"
                      if file is None else "A file of piece vectors exists but cannot be used (part 1)")
        finding = (
            f"The register asks whether parasites, disguisers and intriguers show the widest spread of pieces across "
            f"the site's clusters. That cannot be tested yet: a cluster is a region of the model's space, and a piece of "
            f"a part can be given a cluster only when there are vectors for pieces. {state_line}; until then the rating "
            f"is &ldquo;not yet testable&rdquo;. {now_line}{defect_line}")
        verdict_text = (
            "By the rule fixed in advance: the question is about the pieces of a part in the clusters of the site, and "
            + ("no vector for a piece of a part exists yet. " if file is None else f"the file of piece vectors cannot be used ({esc(file['void'])}). ")
            + "Test W and the comparison in word frequencies are reported beside the rating and cannot set it. When the "
              "piece vectors have been made and pass their check, the script sets the rating by the rule of part 3: weak "
              "if a piece cannot be given a cluster; strong if the listed parts differ in spread and both checks repeat "
              "it; promising or weak otherwise.")
    else:
        dm = Mo["tests"]["S"]
        finding = (
            f"In the site's space, a piece of a part falls in the cluster of its own part in {pct(Mo['usable']['share'])} of "
            f"cases ({pct(Mo['usable']['chance'])} by chance), so the clusters of pieces are "
            f"{'usable' if R['usable'] else 'not usable'}. The {Mo['listed']} listed parts of six pieces or more against the "
            f"other measured parts of their plays: {Mo['read']} (difference in the spread over clusters {sg(dm['diff'], 4)}, "
            f"p = {pv(dm['p'])}). With pieces of twice the size: {R['double']['read']}. With the distance from the play held "
            f"equal: {Mo['read_d']}. {now_line}{defect_line}")
        if 0.02 <= dm["p"] <= 0.10:
            finding += (f" The primary p value ({pv(dm['p'])}) is near the fixed 0.05 threshold. Its "
                        f"95% interval runs from {sg(dm['lo'], 4)} to {sg(dm['hi'], 4)}.")
        verdict_text = (f"By the rule fixed in advance: the clusters of pieces are {'usable' if R['usable'] else 'not usable'}; "
                        f"the test, check (a) and check (b) read: {join(R['reads'])}.")

    if trial:
        first_html = ""
    else:
        first_html = Q.first_runs_note(
            f"The correction gives four more parts a line that the rule takes ({join([short(c) + ' (' + esc(str(by.title[c])) + ')' for c in ADDED])}): "
            f"{F['counts']['listed']} listed parts in {F['counts']['plays']} plays then, {cnt['listed']} in {cnt['plays']} now. On "
            f"the table as first joined the difference in margin was {sg(fw['margin']['diff'], 4)} (p = {pv(fw['margin']['p'])}); "
            f"it is {sg(wm['diff'], 4)} (p = {pv(wm['p'])}) now. For fit, p was {pv(fw['fit']['p'])} and is {pv(wf['p'])}; for "
            f"steadiness, {pv(fw['steadiness']['p'])} and {pv(ws['p'])}. In word frequencies the difference in V was "
            f"{sg(fv['diff'], 1)} (p = {pv(fv['p'])}) and is {sg(wv['diff'], 1)} (p = {pv(wv['p'])}). No reading differs.")

    med_w = (int(np.median(t.n_words[lab])), int(np.median(t.n_words[cl & ~lab])))
    assert med_w[0] > 2 * med_w[1]
    length_line = ""
    if not trial:
        by_tenth = TW.groupby("tenth")[["margin", "fit"]].mean()
        assert by_tenth.margin[0] > by_tenth.margin[9] + 0.01 and by_tenth.fit[9] > by_tenth.fit[0] + 0.03
        length_line = (f"The measures of a whole part vary with its length: the mean margin is {num(by_tenth.margin[0], 3)} in the "
                       f"shortest tenth of the clustered parts and {num(by_tenth.margin[9], 3)} in the longest, and the mean fit "
                       f"{num(by_tenth.fit[0], 3)} and {num(by_tenth.fit[9], 3)}.")
    answer = ("Not settled. The register asks about the pieces of a part in the clusters of the site, and that test waits "
              "for the piece vectors. What can be measured now does not support the claim: as wholes, the parts that "
              "the catalogue describes as posing, disguised or parasites are placed in a cluster as surely as the other "
              "parts of their plays, and in word frequencies their pieces are no further apart."
              if Mo is None else "By the rule: " + esc(Mo["read"]) + ". The rating in part 9 says how far this can be relied on.")
    body = f"""
{Q.trial_note()}<div class="finding"><b>Finding.</b> {finding}</div>

<h2>1. Question and claim</h2>
<p>RQ37 (status OPEN): {q(REGISTER)}</p>
<p><b>The readings.</b> The register takes the question from three readings, quoted in part 6. Samuel Fallon
writes about the &ldquo;characters&rdquo; of the years around 1600, the portraits of social types in the
character books and the stage figures made in the same way. He reads them as parody: to describe a person as a
type is to show a habit that runs like a machine. Against the persons described so he sets figures who take up
types and put them off again, and whose &ldquo;elasticity&rdquo; escapes description. Mosca, the parasite of
<i>Volpone</i>, is one of them. M. C. Bradbrook names, among the conventions of the Elizabethan stage,
&ldquo;the dissociation of character in disguise&rdquo;. Elizabeth Montagu sets Shakespeare's characters against
those of other dramatists, which are &ldquo;formed entirely of one passion&rdquo; and move &ldquo;like a piece
of clock-work&rdquo;. The register infers that elastic figures should have the widest spread inside a part and
Montagu's clock-work figures the narrowest. It names four parts to look at: Mosca, Face, Brainworm and
Vindice.</p>
<p><b>Claim tested:</b> the pieces of the parts of parasites, disguisers and intriguers are spread over more
clusters of the site than the pieces of other parts of the same length. <b>Counts for it:</b> a wider spread in
the listed parts than in the other parts of the same plays, which the checks repeat. <b>Counts against it:</b> no
difference, or a narrower spread.</p>
<p><b>Two questions in one.</b> &ldquo;Resist classification&rdquo; can mean that the speech of such a part
changes its kind from scene to scene, which is what the register's question about pieces asks. It can also mean
that the part as a whole lies between the kinds, so that no cluster holds it well. The second can be tested now
with the site's own vectors (test W of part 3); the first needs vectors for pieces.</p>
{Q.file_note(file)}
<p><b>What had been seen before the rules were fixed.</b> The lines of the catalogue for the four parts of the
hand list. How many role lines hold each of some fifty words for kinds of person (parasite 16, flatterer 9,
trickster 4 and so on), from which the list rule was chosen. The numbers of listed parts. That for 96.2% of the
clustered parts the cluster on the site is the cluster whose centre is nearest. The published results of
<a href="rq29-disguised-heroines.html">RQ29</a> (heroines in male disguise sit inside the region of women's
parts) and <a href="rq30-typology-weak-structure.html">RQ30</a> (how far refits of the clustering agree). No margin, fit or
steadiness of any listed part, and no piece of any part in any representation. The code of test W had been tried
only with the label dealt at random among the clustered parts. The rules were committed to the repository
(commit {Q.RULES_COMMIT}) before the first test with the real list.</p>
{first_html}

<h2>2. Route through the site</h2>
<p><b><a href="../cluster_evidence.html">Cluster pages</a> and the
<a href="../interactive_clusters__archetype.html">Map</a>.</b> The site gives every part one cluster and one
point. {who(MOSCA)} is in {C.clus(t, names, MOSCA)}; {who(FACE)} in {C.clus(t, names, FACE)}; {who(BRAINWORM)} in
{C.clus(t, names, BRAINWORM)}; {who(VINDICE)} in {C.clus(t, names, VINDICE)}.</p>
<p><b>Character pages</b> give the cluster of a part and its <i>Typicality</i>, the cosine between the part and
the centre of its cluster. This page calls that figure the fit. Nothing on the site says how near the part lies
to a second cluster, whether it would stay with the same parts if the clusters were made again, or whether its
first scenes and its last would fall in the same cluster. The character page also prints the whole part as the
project's table stores it. For Mosca and for Brainworm that text holds speeches of other persons and lacks some
of their own (part 4).</p>
<p><b>Who poses, who is a parasite.</b> The site has no such field. The catalogue's list of roles has a line for
most parts, and the line often says so: &ldquo;{esc(line(MOSCA))}&rdquo;.</p>
<p><b>Files of this study:</b> <a href="rq37_parts.csv">rq37_parts.csv</a> (one row for each clustered part:
whether the rule lists it, its measures as a whole part, the spread of its pieces in word frequencies, and the
words that the check of part 4 finds in the wrong place). <a href="speech_prefix_check.csv">speech_prefix_check.csv</a>
and <a href="speech_prefix_speeches.csv">speech_prefix_speeches.csv</a> (the check of the speeches without a
speech prefix: one row for each text, and one for each speech).</p>

<h2>3. Case selection rule</h2>
<p>All of this part was fixed before any test was run (the header of the script, commit {Q.RULES_COMMIT}). One
sentence of it was wrong and is corrected at the end of this part.</p>
<p><b>Listed parts.</b> The site's clustered parts whose own line in the catalogue's list of roles says that the
character poses as someone, is disguised as someone or adopts an alias (the pattern of
<a href="rq29-disguised-heroines.html">RQ29</a>), or calls the character a parasite. <b>Hand list of the
register:</b> Mosca, Face, Brainworm, Vindice; described one by one. <b>Intriguers:</b> no line of the catalogue
has the word, and none has &ldquo;schemer&rdquo; or &ldquo;plotter&rdquo;, so that part of the question rests on
the hand list alone. <b>Montagu's characters of one passion:</b> no list of them can be made from the catalogue.
Not tested.</p>
<p><b>Test W (whole parts, now).</b> For every clustered part, in the site's space. <i>Margin:</i> the cosine to
the nearest cluster centre minus the cosine to the second nearest; a small margin says that the part lies between
two clusters. <i>Fit:</i> the cosine to the centre of its own cluster. <i>Steadiness:</i> over the 50 refits of
RQ30 (k-means, 25 clusters, seeds 1 to 50), the share of the other members of its cluster on the site that are in
its cluster in the refit, averaged over the refits; a small value says that the part changes company from one
fit to the next. Each measure is taken minus its mean over the clustered parts in the same tenth of length.
Listed parts against the other clustered parts of their own plays: in each play that has both, the mean of the
listed parts minus the mean of the others, the plays averaged with the weight n1 &times; n0 / (n1 + n0); the
label dealt again among the parts of each play {N_SHUFFLE:,} times; two-sided p. Reading, from the margin:
&ldquo;listed parts are harder to place&rdquo; (below 0, p below 0.05), &ldquo;easier to place&rdquo; (above 0, p
below 0.05), otherwise &ldquo;no difference found&rdquo;. Fit and steadiness are reported beside it.</p>
<p><b>Piece test using 256-token vectors.</b> Parts of at least {MIN_PIECES} pieces; the cluster of a piece
and the bands of length as in <a href="rq36-sequence-of-positions.html">RQ36</a> and
<a href="rq34-change-within-a-play.html">RQ34</a>. <i>S, spread over clusters:</i> the chance that two pieces of
the part lie in different clusters. <i>V, spread without clusters:</i> the mean squared distance of a piece from
the mean of the part. Each is taken minus its mean over the measured parts in the same band. Listed parts against
the other measured parts of their plays, as in test W. Reading, from S: &ldquo;listed parts are spread
wider&rdquo; (above 0, p below 0.05), &ldquo;spread less&rdquo; (below 0, p below 0.05), otherwise &ldquo;no
difference found&rdquo;. <b>Checks:</b> that a piece can be given a cluster at all; the test (a) with pieces of
twice the size and (b) with each measure taken minus its mean over the parts of the same band and the same fifth
of distance from the play. The reason for (b) is given in RQ36, part 3; V is to be read from the unadjusted
vectors.</p>
<p><b>Rating.</b> &ldquo;Not yet testable&rdquo; while the piece vectors do not exist or fail their check; test W
is reported but does not set the rating, because the register asks about the pieces. Then: weak if the clusters
of pieces are not usable; strong if they are usable and the reading from S is a difference that both checks
repeat; promising if the test or check (a) finds a difference, but not all three; weak if neither finds one.
<b>With word frequencies (now):</b> V of the listed parts against the others, as in the piece test.</p>
<p><b>A correction.</b> The header of the script said that Face and Brainworm have no line in the catalogue's
roles. For Face that is not exact. The catalogue has a line for him: &ldquo;{esc(face_line)}&rdquo;. In the
scanned text of that list the line begins with one word to a line, and the name is not in capitals as the names
of the other roles are. The project's matching of parts to lines does not find it, and so the project's table
gives Face no line. The line would not meet the rule either, because &ldquo;alias
Jeremy&rdquo; is not among the phrases of the pattern. Brainworm has no line because his text, the folio text of
<i>Every Man in His Humour</i>, has no catalogue record in the project's table. The rule and the list were not
changed.</p>

<h2>4. Results {tag('new')}</h2>
{Q.order_note()}
{state}
{"".join(part4)}

<h2>5. Characters</h2>
<p>The four parts of the register's hand list, each with words of its own on what it is doing. The passages are
given as the corpus text has them.</p>
<p><b>Mosca</b> is the only one of the four who is called a parasite, and he says what a parasite is. His
account is of the figure that Fallon describes: one who can be anywhere and can be anyone.</p>
{"".join(quote[MOSCA])}
<p>In the project's table both passages are in the part of Corvino, and Mosca's character page does not have
them (part 4).</p>
<p><b>Vindice</b> enters the court of <i>The Revenger's Tragedy</i> as Piato, a pander; the catalogue's line for
him records the alias. He marks the change in words.</p>
{"".join(quote[VINDICE])}
<p><b>Brainworm</b>, the servant of <i>Every Man in His Humour</i>, takes one disguise after another. His first
speech in disguise speaks of the change as a kind of making.</p>
{"".join(quote[BRAINWORM])}
<p><b>Face</b> goes by several names in <i>The Alchemist</i>: Captain Face to the customers, Lungs as the
alchemist's servant, and Jeremy, the butler of the house. Twice he speaks of one of these as of another
person.</p>
{"".join(quote[FACE])}
{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p>What these passages have in common is that the speaker talks about changing. That is not the same as a change
in how he talks. Mosca's praise of the parasite is one long speech in one manner. Whether the parts of such
figures move between kinds of speech is what the piece test will measure; that they say they change is no
evidence for it.</p>

<h2>6. Criticism</h2>
<blockquote>{FALLON_30}<cite>Samuel Fallon, &ldquo;Formal Men: On Parody and Character&rdquo;, <i>Journal for Early Modern Cultural Studies</i> 21.2 (2021), p. 30</cite></blockquote>
<blockquote>{FALLON_39}<cite>Fallon, p. 39</cite></blockquote>
<p>Fallon's two terms are the object of parody, a person reduced to a type and so to a mechanism, and the subject
of parody, who can put types on and off. The Formal Man of the first passage is a character of John Earle's.
The register's question takes the second term and asks whether it can be seen in the spread of a part.</p>
<blockquote>{FALLON_43}<cite>Fallon, p. 43</cite></blockquote>
<blockquote>{FALLON_43_B}<cite>Fallon, p. 43</cite></blockquote>
<p>The second of these sentences bears on the list rule. Fallon's elastic figure is, in the play's own word, a
stock figure: the parasite of Roman comedy. A stock figure is a type. If Mosca's speech is that of the type, the
measure may place him well and find his pieces close together, and Fallon's reading would not be touched by
that: his elasticity is a matter of what Mosca does with the other persons of the play, and the speech space
measures how a part speaks.</p>
<blockquote>{BRAD_62}<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan Tragedy</i> (1935), p. 62</cite></blockquote>
<p>Bradbrook is writing about sudden reversals of character, and she sets disguise beside them as a convention
of the same kind: the person in disguise need not be in keeping with the person without it. For the question
this suggests that the part of a disguiser may hold two kinds of speech, one for each person. Vindice is her
example in the same sentence, though for his mother's reversal and not for his own disguise.</p>
<blockquote>{MONTAGU_112}<cite>Elizabeth Montagu, <i>An Essay on the Writings and Genius of Shakespear</i> (1769; edition of 1772), p. 112</cite></blockquote>
<p>Montagu is praising the second part of <i>Henry the Fourth</i> for keeping its persons like themselves, and
she sets against Shakespeare's mixed characters the character of one passion, whose line is steady. The
register reads this as a prediction: such characters should have the narrowest spread. The catalogue offers no
way to list them, and this was not tested.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@. The measures of every clustered part: <a href="rq37_parts.csv">rq37_parts.csv</a>. The check
of the speeches without a speech prefix: <a href="speech_prefix_check.csv">speech_prefix_check.csv</a> and
<a href="speech_prefix_speeches.csv">speech_prefix_speeches.csv</a>. The order of every part:
<a href="play_order.csv">play_order.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> {answer}</p>
<p><b>What the list can find.</b> The rule reads one line of a role list for each part. It finds the persons of
whom the catalogue says that they pose, are disguised or use an alias, and those it calls parasites. A line of
this kind does not say for how much of the play the pose lasts: a part that is disguised for one scene is listed
beside a part that is disguised throughout. A long disguise and a short one are not told apart, and that works
against finding a difference. The rule cannot find intriguers. It misses persons whose line has run into the
line before, and it lists a few persons for another's pose (part 4). In <i>The Alchemist</i> it lists Subtle and
Mammon and misses Face, Surly and Dol.</p>
<p><b>What test W measures.</b> Margin, fit and steadiness say how a part as a whole lies among the cluster
centres. They do not say how its pieces are spread. A part can move between two kinds of speech and still, as a
whole, lie close to one centre; and a part can lie between two centres because all of its speech is of a mixed
kind. Test W answers the second of the two questions of part 1 and not the register's.</p>
<p><b>The site's name for a cluster.</b> Mosca's cluster is named &ldquo;Intriguers &amp; schemers&rdquo;. To take
the members of that cluster as the intriguers of the question would be circular for test W, which asks how well
parts fit their clusters, and it was not done.</p>
<p><b>The stored text.</b> In texts printed in the classical way some speeches are stored under another part or
under none (part 4). {stored_result} The
values of single parts are another matter: those of Mosca and Brainworm describe stored texts that are not wholly
theirs.</p>
<p><b>Length.</b> The listed parts are longer than other parts: among the clustered parts the median listed part
has {med_w[0]:,} words and the median of the others {med_w[1]:,}. {length_line} So every comparison is made at equal
length (inside tenths of length for whole parts, inside bands for pieces) and inside plays. Inside a tenth the
parts still differ in length.</p>
<p><b>What was not tested.</b> The spread of pieces over the clusters of the site{' (the piece vectors do not exist yet)' if Mo is None else ' for parts shorter than six pieces'}.
Intriguers, except through the hand list. Montagu's characters of one passion. Whether a disguised person speaks
differently in disguise and out of it: the catalogue does not say which speeches are spoken in disguise.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: the {cnt['listed']} clustered parts whose line in the catalogue's roles meets the rule. The rule is imperfect: of {len(SAMPLE)} lines read as a sample, {count[len(wrong_sample)]} belongs to another person; intriguers cannot be listed"),
    ("Tests fixed before they were run", f"Yes: test W, the piece test, the checks and the rating rule were committed (commit {Q.RULES_COMMIT}) before any test was run with the real list. The additions are marked"),
    ("Result clear of chance", ("Test W: margin, p = " + pv(wm["p"]) + "; fit, p = " + pv(wf["p"]) + "; steadiness, p = " + pv(ws["p"]) + ". Word frequencies: V, p = " + pv(wv["p"]) + ". No difference found; the intervals are narrow" if not trial else "Made-up numbers") + ("" if Mo is None else f". In the site's space: S, p = {pv(Mo['tests']['S']['p'])}")),
    ("Stable across clustering runs", "For whole parts, steadiness is itself a measure over 50 refits. For pieces: " + ("not tested; the cluster of a piece is taken from the clusters of the recorded run only" if Mo is not None else "not yet known, because no piece has a cluster")),
    ("Spread checks in the site's space", "The test awaits piece vectors." if Mo is None else f"The primary test, twice-sized pieces and adjustment for distance from the play: {join(R['reads'])}"),
    ("Engages named criticism", "Yes: Fallon, Bradbrook and Montagu, quoted with pages; the register's four parts are described one by one"),
    ("Sources checked", "Fallon, pp. 30, 39 and 43, Bradbrook, p. 62, and Montagu, p. 112, read again on the page on 8 December 2026. The register read again"),
], (rating, verdict_text))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq37_imitators_and_classification.py</code> (with <code>common.py</code>,
<code>pieces.py</code>, <code>playorder.py</code> and the pattern of <code>rq29_disguised_heroines.py</code>).
It writes nothing to the data folder.</li>
<li>The check of the speeches without a speech prefix: <code>{Q.PREFIX_SCRIPT}</code>, about two minutes; it reads
the text files and the project's table and changes neither. This page reads the two files that it writes.</li>
<li>Piece vectors: <code>{Q.EMBED_SCRIPT}</code>, on the machine that made the site's embeddings; see
<a href="rq34-change-within-a-play.html">RQ34</a>. The same file serves RQ34 to RQ37.</li>
<li>Criticism: Samuel Fallon, &ldquo;Formal Men: On Parody and Character&rdquo;, <i>Journal for Early Modern
Cultural Studies</i> 21.2 (2021), pp. 26&ndash;53. M. C. Bradbrook, <i>Themes and Conventions of Elizabethan
Tragedy</i> (Cambridge: Cambridge University Press, 1935; reprint of 1966), p. 62. Elizabeth Montagu, <i>An Essay
on the Writings and Genius of Shakespear</i> (London, 1769; the edition of 1772), p. 112.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ37, read on 8 December 2026.</li>
</ul>"""
    p4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    in_words = lambda k_: count[k_] if k_ < len(count) else str(k_)
    n_fig = p4.count('<div class="fig">')
    body = body.replace("@TAB@", in_words(p4.count("<table"))).replace("@FIG@", "no figure" if n_fig == 0 else "one figure" if n_fig == 1 else f"{in_words(n_fig)} figures")
    if trial:
        C.OUT_DIR = OUT
    C.page(SLUG, "Do characters who imitate others resist classification?", "RQ37", body, "RQ37")
    return locals()


if __name__ == "__main__":
    main()
