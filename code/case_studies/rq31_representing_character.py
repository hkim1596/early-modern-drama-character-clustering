"""Case study — RQ31: How should dramatic character be represented computationally?

Builds docs/case-studies/rq31-representing-character.html and
docs/case-studies/rq31_representations.csv. Read-only with respect to data/.

The register asks: "One space, or multi-facet embeddings whose disagreements
are signal?" Its planned second facet (a character card written by a language
model) and third facet (network features) do not exist in the project data.
Three representations of the same speech do exist or can be computed without
a new embedding run, and RQ8 has compared speech with the catalogue's
description of each part. This study tests the question on those three.

What had been seen before the rules below were written
  The note in code/config.py that in the first whole-document run the length
  of a part could be read from five principal components (R squared 0.90).
  RQ4: in the site's space the ten nearest neighbours of a part share its
  gender 67% of the time (chance 57%) and its rank 32% (chance 21%). RQ8:
  speech and catalogue description hardly agree (rank correlation 0.04 in the
  play-adjusted space, 0.21 unadjusted). RQ11: nearest earlier parts share
  author, company and genre only a little above chance in the play-adjusted
  space. RQ28: the play-adjusted space takes out what the parts of a play
  share. Nothing had been computed with the whole-document vectors or with
  word frequencies, and no test below had been run in any form.

Representations (the 6,466 clustered parts)
  chunked   the site's vectors: the part is cut into pieces of 1,024 tokens,
            each piece is embedded, and the vectors are averaged
            (data/embeddings.npy)
  whole     one vector for the whole part, same model and instruction
            (data/embeddings_wholedoc.npy, the control run of July 2026)
  words     how often the part uses each of the 200 most frequent word forms
            of the corpus (modern spelling, lower case; a form is left out if
            more than half of its occurrences away from the start of a
            sentence are capitalised, which marks a name), as a share of the
            part's words, each word put on a common scale (mean 0, spread 1)
  Each is used as it stands ("unadjusted", rows of unit length) and
  "play-adjusted" by the steps of stage 04 (each part minus the mean of the
  other parts of its play; the length direction removed three times; unit
  length). For chunked this is the site's space.
  Similarity is the cosine. Neighbours are always parts of other plays.

Outside facts (none of them was used to build a representation)
  gender    female or male, from the part's catalogue line (rule of RQ27)
  rank      servant, royal, noble, gentry, commoner (rule of RQ28)
  author    for plays with exactly one named author
  genre     genre class of RQ21 (comedy, tragedy, history, tragicomedy, ...)
  decade    decade of first performance
  "Agreement" for a fact and a representation: for each part with the fact
  known, the share of its 10 nearest parts (of other plays, fact known) that
  have the same value; the mean over parts. Chance is the same figure when the
  10 are drawn at random from the parts of other plays. Intervals come from
  resampling plays (1,000 draws).

Tests fixed before any of them was run
  1. Do the representations agree? For each pair of representations: the mean
     number of parts that the two lists of 10 nearest have in common, and the
     rank correlation of the two similarities over 200,000 pairs of parts
     drawn at random (fixed seed). Unadjusted with unadjusted, play-adjusted
     with play-adjusted.
  2. What does each one know? Agreement for the five facts in the six spaces,
     beside chance.
  3. Length. How much of the length of a part (log of its words) can be read
     from the first five principal components of each space (the audit of
     stage 04).
  4. Are the disagreements signal? Take chunked and words. A "chunked-only"
     neighbour of a part is one of its 10 nearest in chunked that is not among
     its 100 nearest in words; a "words-only" neighbour is the reverse. For
     each fact: the share of chunked-only neighbours with the same value as
     the part, the share of words-only neighbours with the same value, and
     the difference, with an interval from resampling plays. The
     disagreements are signal if the interval excludes zero for at least two
     facts and the differences do not all point the same way (each
     representation is better on at least one fact). If they all point one
     way, one representation is simply better and the other adds nothing.
     Run for the unadjusted pair and for the play-adjusted pair. The same
     table is given for chunked against whole.
  5. Does a combination know more? The two similarities (chunked, words) are
     each put on a common scale and added. Agreement for the five facts with
     the combined similarity, beside each one alone. The combination helps on
     a fact if it is above both and the interval of its lead over the better
     one excludes zero.

Rating rule (fixed in advance)
  strong     test 4 holds for the unadjusted and for the play-adjusted pair,
             and the combination helps on at least two facts in both;
  promising  test 4 holds for at least one pair;
  weak       test 4 holds for neither.
  Whatever the rating, the page says that the register's own second and third
  facets were not tested.

Changed before any test was run (said on the page)
  The word list. The rule above leaves out a form "if more than half of its
  occurrences away from the start of a sentence are capitalised, which marks
  a name". A count of the word forms, made before any test, showed that in
  the project's text the rule does not do that. It would leave out ten
  common words that the text prints with a capital (I, I'll, lord, like, oh,
  king, god, master, lady, gods) and no name: by the pipeline's own masking
  of names, no form among the 400 most frequent is a name. The list used is
  the 200 most frequent forms with none left out. Tests 2, 4 and 5 were also
  run with the list as first fixed ("fixed" in the code); the page gives
  those results and the rating they lead to.
  The pairs of test 1 are pairs of parts of different plays, like the
  neighbours.

Added after the results were seen (marked on the page; not fixed in advance)
  a. What the length of a part alone tells about the five facts.
  b. Agreement by the length of the part (thirds).
  c. For six example parts, the nearest part in each play-adjusted space, and
     where the Falstaff of 2 Henry IV stands among the parts nearest to the
     Falstaff of 1 Henry IV in each of the six spaces.
  d. Tests 2, 4 and 5 again with texts that print the same speeches counted
     as one play (twelve pairs of texts that share a quarter or more of their
     runs of four words, found by check_records.py), so that a part cannot be
     the neighbour of its own other printing.
  e. How many of a part's ten nearest in one representation are missing from
     its hundred nearest in the other (the number of neighbours test 4 is
     about).
  f. The rating again if an interval whose limit is within 0.001 of zero is
     counted as not excluding zero.

Usage:  python code/case_studies/rq31_representing_character.py
"""
from __future__ import annotations

import collections
import html
import re
import warnings

import numpy as np
import pandas as pd

import common as C
from common import esc, tag, table

SLUG = "rq31-representing-character"
N_FORMS, K_NEAR, K_FAR = 200, 10, 100
N_PAIRS, N_BOOT = 200_000, 1000
REPS = ("chunked", "whole", "words")
ADJ = ("raw", "adj")
FACTS = ("gender", "rank", "author", "genre", "decade")
TOKEN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
TOKEN_OR_STOP = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?|[.?!]")
# What the rule for names, as first fixed, would have left out (see the docstring).
CAPITALISED = ["i", "i'll", "lord", "like", "oh", "king", "god", "master", "lady", "gods", "mistress", "court"]
EDGE = 0.001                            # an interval limit nearer to zero than this is "on the line"


# ----------------------------------------------------------------------
# the word representation
# ----------------------------------------------------------------------
def word_counts(texts):
    """Counts of lower-cased word forms in the corpus, and, for the rule as first fixed, how
    often each form is capitalised away from the start of a sentence."""
    low, mid, cap_mid = collections.Counter(), collections.Counter(), collections.Counter()
    for txt in texts:
        start = True
        for m in TOKEN_OR_STOP.finditer(txt):
            w = m.group(0)
            if w in ".?!":
                start = True
                continue
            lw = w.lower()
            low[lw] += 1
            if not start:
                mid[lw] += 1
                if w[0].isupper():
                    cap_mid[lw] += 1
            start = False
    return low, mid, cap_mid


def word_matrix(texts, forms, rows):
    """Share of each part's words taken by each form; each column put on a common scale with
    the mean and spread of the rows given (the clustered parts)."""
    col = {w: j for j, w in enumerate(forms)}
    M = np.zeros((len(texts), len(forms)), dtype=np.float64)
    for i, txt in enumerate(texts):
        toks = [w.lower() for w in TOKEN.findall(txt)]
        if not toks:
            continue
        for w, c in collections.Counter(toks).items():
            j = col.get(w)
            if j is not None:
                M[i, j] = c
        M[i] /= len(toks)
    mu, sd = M[rows].mean(0), M[rows].std(0)
    return ((M - mu) / sd).astype(np.float32)


# ----------------------------------------------------------------------
# neighbours, agreement, intervals
# ----------------------------------------------------------------------
def sim(X, pid):
    """Cosine similarity of every pair of rows; pairs of one play are set to -9."""
    S = X @ X.T
    S[pid[:, None] == pid[None, :]] = -9.0
    return S


def nearest(S, k):
    part = np.argpartition(-S, k, axis=1)[:, :k]
    o = np.argsort(-np.take_along_axis(S, part, 1), axis=1, kind="stable")
    return np.take_along_axis(part, o, 1)


def agreement(S, lab, known):
    """For each part with the fact known: the share of its K_NEAR nearest parts (other plays,
    fact known) with the same value; and the share to expect by chance. Arrays over the known
    parts. S already has pairs of one play at -9."""
    idx = np.where(known)[0]
    Sk = S[np.ix_(idx, idx)]
    L = pd.factorize(lab[idx])[0]
    nb = nearest(Sk, K_NEAR)
    a = (L[nb] == L[:, None]).mean(1)
    cand = Sk > -8                                   # parts of other plays
    same = (L[:, None] == L[None, :]) & cand
    ch = same.sum(1) / cand.sum(1)
    return a, ch


class Boot:
    """Resampling of plays for means and ratios of per-part figures."""

    def __init__(self, pid, n_boot=N_BOOT, seed=31):
        self.pid = pid
        self.nP = int(pid.max()) + 1
        rng = np.random.default_rng(seed)
        self.draws = rng.integers(0, self.nP, size=(n_boot, self.nP))
        self.W = np.stack([np.bincount(d, minlength=self.nP) for d in self.draws]).astype(np.float64)

    def by_play(self, v, idx):
        return np.bincount(self.pid[idx], weights=v, minlength=self.nP)

    def ratio(self, num, den, idx):
        """Interval of sum(num) / sum(den) over the parts idx."""
        a, b = self.W @ self.by_play(num, idx), self.W @ self.by_play(den, idx)
        r = a / b
        return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))

    def mean(self, v, idx):
        return self.ratio(v, np.ones(len(idx)), idx)

    def diff_ratio(self, n1, d1, n2, d2, idx):
        r = (self.W @ self.by_play(n1, idx)) / (self.W @ self.by_play(d1, idx)) - \
            (self.W @ self.by_play(n2, idx)) / (self.W @ self.by_play(d2, idx))
        return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def only_test(NA, NB, labs, B):
    """Test 4 for one pair of representations. NA, NB: the K_FAR nearest of each part in A and
    in B. An A-only neighbour is among the first K_NEAR in A and not among the K_FAR in B."""
    n = len(NA)
    inB = np.zeros((n, n), bool); np.put_along_axis(inB, NB, True, 1)
    inA = np.zeros((n, n), bool); np.put_along_axis(inA, NA, True, 1)
    a_only = [NA[i, :K_NEAR][~inB[i, NA[i, :K_NEAR]]] for i in range(n)]
    b_only = [NB[i, :K_NEAR][~inA[i, NB[i, :K_NEAR]]] for i in range(n)]
    out = dict(n_a=float(np.mean([len(x) for x in a_only])), n_b=float(np.mean([len(x) for x in b_only])),
               common=float(np.mean([len(set(NA[i, :K_NEAR]) & set(NB[i, :K_NEAR])) for i in range(n)])))
    for f, (lab, known) in labs.items():
        L = pd.factorize(lab)[0]                      # -1 where not known
        sa, na, sb, nb_ = (np.zeros(n) for _ in range(4))
        for i in np.where(known)[0]:
            ja, jb = a_only[i], b_only[i]
            ja, jb = ja[known[ja]], jb[known[jb]]
            sa[i], na[i], sb[i], nb_[i] = (L[ja] == L[i]).sum(), len(ja), (L[jb] == L[i]).sum(), len(jb)
        idx = np.arange(n)
        pa, pb = sa.sum() / na.sum(), sb.sum() / nb_.sum()
        out[f] = dict(a=float(pa), b=float(pb), diff=float(pa - pb), pairs_a=int(na.sum()), pairs_b=int(nb_.sum()),
                      ci=B.diff_ratio(sa, na, sb, nb_, idx))
    return out


def standard(S):
    """A similarity table on a common scale: mean 0 and spread 1 over the pairs of parts of
    different plays; pairs of one play stay at -9."""
    ok = S > -8
    v = S[ok]
    Z = (S - v.mean()) / v.std()
    Z[~ok] = -9.0
    return Z


def tests_245(S, N, labs, B, pairs4, words5):
    """Tests 2, 4 and 5 on the similarity tables S (pairs of one play at -9) and the lists of
    nearest parts N. Returns (test 2, the per-part agreement, test 4, test 5)."""
    per, t2 = {}, {}
    for f, (lab, known) in labs.items():
        idx = np.where(known)[0]
        for k in S:
            a, ch = agreement(S[k], lab, known)
            per[(f, k)] = a
            t2[(f, k)] = dict(agree=float(a.mean()), chance=float(ch.mean()), ci=B.mean(a, idx))
    t4 = {(a_, b_, adj): only_test(N[(a_, adj)], N[(b_, adj)], labs, B) for adj in ADJ for a_, b_ in pairs4}
    t5 = {}
    for adj in ADJ:
        for wname in words5:
            Sc = standard(S[("chunked", adj)]) + standard(S[(wname, adj)])
            for f, (lab, known) in labs.items():
                idx = np.where(known)[0]
                a, _ = agreement(Sc, lab, known)
                a1, a2 = per[(f, ("chunked", adj))], per[(f, (wname, adj))]
                better = a1 if a1.mean() >= a2.mean() else a2
                t5[(f, adj, wname)] = dict(comb=float(a.mean()), chunked=float(a1.mean()), words=float(a2.mean()),
                                           lead=float((a - better).mean()), ci=B.mean(a - better, idx),
                                           ci_comb=B.mean(a, idx))
            del Sc
    return t2, per, t4, t5


# ----------------------------------------------------------------------
# the computation
# ----------------------------------------------------------------------
def compute():
    import rq28_service_and_genre as rq28
    from scipy.stats import spearmanr
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    t = C.add_roles(t)
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    n = len(T)
    pid = pd.factorize(T.TCP.values)[0]
    logw_all = C._CACHE["logw"]
    r = dict(t=t, T=T, names=names, n=n)

    # ---- the words
    docs = pd.read_csv(C.config.DATA_DIR / "character_documents.csv.gz",
                       usecols=["character_id", "speech_text", "speech_text_embedding"], low_memory=False)
    assert (docs.character_id.values == t.character_id.values).all()
    texts = docs.speech_text.fillna("").astype(str).tolist()
    low, mid, cap_mid = word_counts(texts)
    ranked = [w for w, c in sorted(low.items(), key=lambda kv: (-kv[1], kv[0]))]
    forms = ranked[:N_FORMS]
    is_cap = lambda w: mid[w] > 0 and cap_mid[w] / mid[w] > 0.5
    forms_fixed = [w for w in ranked if not is_cap(w)][:N_FORMS]
    dropped = [w for w in ranked[:ranked.index(forms_fixed[-1]) + 1] if is_cap(w)]
    lowm = collections.Counter()
    for txt in docs.speech_text_embedding.fillna("").astype(str):
        lowm.update(w.lower() for w in TOKEN.findall(txt))
    masked = {w: 1 - lowm[w] / low[w] for w in ranked[:400]}
    r.update(forms=forms, forms_fixed=forms_fixed, dropped=dropped, n_tokens=int(sum(low.values())), n_forms=len(low),
             count_last=int(low[forms[-1]]), masked_max=max(masked.values()), masked_max_form=max(masked, key=masked.get),
             cap_share={w: cap_mid[w] / mid[w] for w in dropped})
    Zw = word_matrix(texts, forms, m)
    Zf = word_matrix(texts, forms_fixed, m)

    # ---- the spaces, all 9,638 rows, then the clustered parts
    Ew = np.load(C.config.DATA_DIR / "embeddings_wholedoc.npy").astype(np.float32)
    full = {("chunked", "raw"): sp["raw"], ("chunked", "adj"): sp["adj"],
            ("whole", "raw"): C.c4.l2(Ew), ("whole", "adj"): C.site_adjust(Ew),
            ("words", "raw"): C.c4.l2(Zw), ("words", "adj"): C.site_adjust(Zw),
            ("fixed", "raw"): C.c4.l2(Zf), ("fixed", "adj"): C.site_adjust(Zf)}
    r["length"] = {k: dict(all=C.c4.length_r2(v.astype(np.float64), logw_all), clustered=C.c4.length_r2(v[m].astype(np.float64), logw_all[m]))
                   for k, v in full.items()}
    X = {k: np.ascontiguousarray(v[m]) for k, v in full.items()}
    S = {k: sim(v, pid) for k, v in X.items()}
    N = {k: nearest(v, K_FAR) for k, v in S.items()}

    # ---- the outside facts
    T["own"] = T.character_id.str.split("::").str[1]
    au = [C.author_names(a) for a in T.author]
    labs = {
        "gender": np.where(T.gender.isin(["female", "male"]), T.gender, None).astype(object),
        "rank": np.array([rq28.rank_of(l, o) for l, o in zip(T.role_line, T.own)], dtype=object),
        "author": np.array([a[0] if len(a) == 1 else None for a in au], dtype=object),
        "genre": np.array([C.genre_class(g) for g in T.genre], dtype=object),
        "decade": np.array([None if pd.isna(y) else int(y // 10 * 10) for y in T.yg], dtype=object),
    }
    labs = {f: (lab, pd.notna(lab)) for f, lab in labs.items()}
    r["facts"] = {f: dict(known=int(k.sum()), values=int(pd.Series(lab[k]).nunique()), plays=int(len(set(pid[k]))))
                  for f, (lab, k) in labs.items()}
    B = Boot(pid)

    # ---- test 1
    rng = np.random.default_rng(310)
    ii, jj = rng.integers(0, n, 3 * N_PAIRS), rng.integers(0, n, 3 * N_PAIRS)
    ok = pid[ii] != pid[jj]
    ii, jj = ii[ok][:N_PAIRS], jj[ok][:N_PAIRS]
    assert len(ii) == N_PAIRS
    t1 = {}
    for adj in ADJ:
        for a_, b_ in (("chunked", "whole"), ("chunked", "words"), ("whole", "words")):
            NA, NB = N[(a_, adj)][:, :K_NEAR], N[(b_, adj)][:, :K_NEAR]
            common = float(np.mean([len(set(x) & set(y)) for x, y in zip(NA, NB)]))
            rho = float(spearmanr(S[(a_, adj)][ii, jj], S[(b_, adj)][ii, jj])[0])
            t1[(a_, b_, adj)] = dict(common=common, rho=rho)
    r["t1"] = t1

    # ---- tests 2, 4 and 5
    r["t2"], per, r["t4"], r["t5"] = tests_245(
        S, N, labs, B, (("chunked", "words"), ("chunked", "whole"), ("chunked", "fixed")), ("words", "fixed"))

    # ---- additions a, b, c
    lw = np.log10(T.n_words.values.astype(float))
    SL = -np.abs(lw[:, None] - lw[None, :]).astype(np.float32)
    SL[pid[:, None] == pid[None, :]] = -9.0
    r["length_alone"] = {}
    for f, (lab, known) in labs.items():
        a, ch = agreement(SL, lab, known)
        r["length_alone"][f] = (float(a.mean()), float(ch.mean()))
    del SL
    cut = np.percentile(T.n_words.values, [100 / 3, 200 / 3])
    band = np.digitize(T.n_words.values, cut)
    r["band_cut"] = [float(c) for c in cut]
    r["bands"] = {(f, k, b): float(per[(f, k)][band[np.where(known)[0]] == b].mean())
                  for f, (lab, known) in labs.items() for k in S if k[0] in ("chunked", "words") for b in range(3)}
    import rq06_landmark_origins as rq6
    ex = {}
    for cid in rq6.LANDMARKS + ["A13843::VINDICE", "A11966::FALSTAFF"]:
        i = int(np.where(T.character_id.values == cid)[0][0])
        ex[cid] = dict(near={rep: T.character_id[int(N[(rep, "adj")][i, 0])] for rep in REPS},
                       sim={rep: float(S[(rep, "adj")][i, N[(rep, "adj")][i, 0]]) for rep in REPS},
                       common={rep: len(set(N[("chunked", "adj")][i, :K_NEAR]) & set(N[(rep, "adj")][i, :K_NEAR]))
                               for rep in ("whole", "words")})
    r["examples"] = ex
    i, j = (int(np.where(T.character_id.values == c)[0][0]) for c in ("A11966::FALSTAFF", "A11974::FALSTAFF"))
    r["falstaff"] = {k: int((S[k][i] > S[k][i, j]).sum()) + 1 for k in S if k[0] in REPS}

    # ---- addition d: texts that print the same speeches counted as one play
    import check_records
    pairs = check_records.printings(t)
    tcp = T.TCP.values
    parent = {c: c for c in pd.unique(tcp)}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a_, b_, _ in pairs:
        parent[find(b_)] = find(a_)
    group = np.array([find(c) for c in tcp])
    pid2 = pd.factorize(group)[0]
    in_pair = sorted({x for a_, b_, _ in pairs for x in (a_, b_)})
    rows = np.where(np.isin(tcp, in_pair))[0]
    r["twins"] = dict(
        pairs=pairs, texts=len(in_pair), parts=int(len(rows)), plays=int(pid.max()) + 1, plays_merged=int(pid2.max()) + 1,
        titles={x: str(T.title[tcp == x].iloc[0]) for x in in_pair},
        # for how many of these parts is the nearest part a part of a text with the same speeches?
        first={k: int(sum(group[N[k][q, 0]] == group[q] for q in rows)) for k in N if k[0] in ("chunked", "words")})
    keys = [(rep, adj) for rep in ("chunked", "words") for adj in ADJ]
    S2 = {k: sim(X[k], pid2) for k in keys}
    N2 = {k: nearest(v, K_FAR) for k, v in S2.items()}
    t2b, _, t4b, t5b = tests_245(S2, N2, labs, Boot(pid2), (("chunked", "words"),), ("words",))
    r["twin_run"] = dict(t2=t2b, t4=t4b, t5=t5b)

    # ---- texts with a wrong catalogue record (check_records.py): how many parts, and which facts they have.
    #      Since site version 1.8.0 the texts with the record of another work are corrected when the table is loaded
    #      (PROVENANCE_LOG Entry 022); "left" are the texts that are recorded only.
    rc = pd.read_csv(C.OUT_DIR / "record_check.csv", dtype=str).fillna("")
    kinds = ("record of another work", "catalogue number of another entry", "role list does not fit the speakers")
    bad = {k: sorted(set(rc.text[rc.kind == k])) for k in kinds}
    done = set(rc.text[rc.status.str.startswith("corrected")])
    left = {k: [x for x in v if x not in done] for k, v in bad.items()}
    anyleft = np.isin(tcp, [x for v in left.values() for x in v])
    wrong_decade = 0                    # parts that had the wrong decade of first performance before the correction
    for _, q in rc[rc.kind == "record of another work"].iterrows():
        m_ = re.search(r"first performance (\d{4})", q.what_the_source_files_show)
        if m_ and q.first_performance_in_table and int(m_.group(1)) // 10 != int(q.first_performance_in_table) // 10:
            wrong_decade += int((tcp == q.text).sum())
    r["records"] = dict(texts={k: len(v) for k, v in bad.items()}, left={k: len(v) for k, v in left.items()},
                        parts=int(anyleft.sum()), parts_by_kind={k: int(np.isin(tcp, v).sum()) for k, v in bad.items()},
                        gender=int((anyleft & labs["gender"][1]).sum()), rank=int((anyleft & labs["rank"][1]).sum()),
                        author=int((anyleft & labs["author"][1]).sum()), wrong_decade=wrong_decade,
                        author_unrelated=int((np.isin(tcp, left["catalogue number of another entry"]) & labs["author"][1]).sum()))
    del S2, N2
    return r


# ----------------------------------------------------------------------
# the page
# ----------------------------------------------------------------------
NAME = {"chunked": "site's vectors", "whole": "whole-part vectors", "words": "word frequencies",
        "fixed": "word frequencies, list as first fixed"}
SET = {"raw": "unadjusted", "adj": "play-adjusted"}


def pct(v, d=0):
    return f"{100 * v:.{d}f}%"


def sg(v, d=3):
    return f"{v:+.{d}f}".replace("-", "&minus;")


def lim(v, d=3):
    """An interval limit; one that would print as zero gets another decimal."""
    while d < 5 and v != 0 and abs(v) < 0.5 * 10 ** -d:
        d += 1
    return f"{v:.{d}f}".replace("-", "&minus;")


def rng(ci, d=3):
    return f"{lim(ci[0], d)} to {lim(ci[1], d)}"


def join(xs, last="and"):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]


def clear(ci):
    return ci[0] > 0 or ci[1] < 0


def clear_wide(ci):
    """Excludes zero by more than EDGE."""
    return ci[0] > EDGE or ci[1] < -EDGE


def read4(v, test=clear):
    """Test 4: (holds, facts on which A's own neighbours agree more, facts on which B's do),
    counting only the facts whose interval excludes zero."""
    s = [f for f in FACTS if test(v[f]["ci"])]
    pos, neg = [f for f in s if v[f]["diff"] > 0], [f for f in s if v[f]["diff"] < 0]
    return len(s) >= 2 and bool(pos) and bool(neg), pos, neg


def read5(t5, adj, w, test=clear):
    """Test 5: the facts on which the two added are above both and the lead excludes zero."""
    return [f for f in FACTS if t5[(f, adj, w)]["comb"] > max(t5[(f, adj, w)]["chunked"], t5[(f, adj, w)]["words"])
            and test(t5[(f, adj, w)]["ci"]) and t5[(f, adj, w)]["lead"] > 0]


def rate(h4, h5):
    if all(h4) and all(len(x) >= 2 for x in h5):
        return "strong"
    return "promising" if any(h4) else "weak"


def main():
    OUT = C.OUT_DIR
    r = compute()
    t, T, n = r["t"], r["T"], r["n"]
    assert n == 6466 and T.TCP.nunique() == 494

    def published(name, *phrases):
        """Each phrase taken from a page already published must still stand on it."""
        txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (OUT / f"{name}.html").read_text(encoding="utf-8"))).split())
        for ph in phrases:
            assert ph in txt, f"{name} no longer says: {ph}"

    published("rq08-style-vs-function", "Speech similarity in the play-adjusted space hardly follows it (rank correlation 0.04",
              "The unadjusted speech space follows the description more closely (0.21)")
    published("rq25-claims-of-the-criticism", "each character was given his own mode of speech",
              "What one vector for a part cannot hold", "What a character says differs from what the others say about the character")
    assert C.config.EMBED_CHUNK_TOKENS == 1024

    # ---------------- the word list
    forms, dropped = r["forms"], r["dropped"]
    assert len(forms) == N_FORMS and forms[:6] == ["and", "the", "i", "to", "of", "a"]
    assert dropped == ["i", "i'll", "lord", "like", "oh", "king", "god", "master", "lady", "gods"]
    assert r["masked_max"] < 0.16 and r["masked_max_form"] == "s"
    assert all(w in forms for w in ("hath", "has", "does", "o", "oh", "tis", "it's", "thou", "you", "love", "king", "death"))
    assert r["cap_share"]["like"] > 0.9 and r["cap_share"]["i"] > 0.99

    # ---------------- test 1
    t1 = r["t1"]
    pairs1 = (("chunked", "whole"), ("chunked", "words"), ("whole", "words"))
    t1_rows = [[f"{NAME[a].capitalize()} and {NAME[b]}", f"{t1[(a, b, 'raw')]['common']:.2f}", f"{t1[(a, b, 'raw')]['rho']:.2f}",
                f"{t1[(a, b, 'adj')]['common']:.2f}", f"{t1[(a, b, 'adj')]['rho']:.2f}"] for a, b in pairs1]
    chance_common = K_NEAR * K_NEAR / n
    fig1 = C.bars_svg([f"{SET[adj].capitalize()}: {NAME[a]} and {NAME[b]}" for adj in ADJ for a, b in pairs1],
                      [t1[(a, b, adj)]["common"] for adj in ADJ for a, b in pairs1], fmt="{:.2f}", left=330, marks={0, 3})
    cw_raw, cw_adj = t1[("chunked", "whole", "raw")]["common"], t1[("chunked", "whole", "adj")]["common"]
    cx_raw, cx_adj = t1[("chunked", "words", "raw")]["common"], t1[("chunked", "words", "adj")]["common"]
    assert 1.4 < cw_raw < 1.7 and 4.6 < cw_adj < 5.0 and 0.1 < cx_adj < cx_raw < 0.5
    assert max(v["common"] for k, v in t1.items() if "words" in k) < 0.5
    assert min(v["common"] for v in t1.values()) > 5 * chance_common

    # ---------------- test 2
    t2, facts = r["t2"], r["facts"]
    cols = [(rep, adj) for adj in ADJ for rep in REPS]
    t2_rows = []
    best = {}
    for f in FACTS:
        row = [f.capitalize(), f"{facts[f]['known']:,}", facts[f]["values"], pct(t2[(f, ('chunked', 'raw'))]["chance"], 1)]
        for adj in ADJ:
            vals = {rep: t2[(f, (rep, adj))]["agree"] for rep in REPS}
            best[(f, adj)] = max(vals, key=vals.get)
            row += [f"<b>{pct(v, 1)}</b>" if rep == best[(f, adj)] else pct(v, 1) for rep, v in vals.items()]
        t2_rows.append(row)
    for f in FACTS:
        for k in cols:
            assert t2[(f, k)]["ci"][0] > t2[(f, k)]["chance"], (f, k)        # every space is above chance on every fact
    best_raw = {rep: [f for f in FACTS if best[(f, "raw")] == rep] for rep in REPS}
    assert best_raw == {"chunked": ["gender", "rank", "genre"], "whole": [], "words": ["author", "decade"]}
    assert all(t2[(f, ("chunked", "raw"))]["agree"] > t2[(f, ("whole", "raw"))]["agree"] for f in FACTS)
    assert all(abs(t2[(f, ("chunked", "adj"))]["agree"] - t2[(f, ("whole", "adj"))]["agree"]) < 0.01 for f in FACTS)
    au_raw = [t2[("author", (rep, "raw"))]["agree"] for rep in REPS]
    au_adj = [t2[("author", (rep, "adj"))]["agree"] for rep in REPS]
    au_chance = t2[("author", ("chunked", "raw"))]["chance"]
    assert 0.085 < min(au_raw) and max(au_raw) < 0.195 and 0.045 < min(au_adj) and max(au_adj) < 0.065 and 0.03 < au_chance < 0.035
    assert facts["gender"]["known"] == 3228 and facts["rank"]["known"] == 2664       # 3,156 and 2,610 before the records were corrected
    assert facts["genre"]["known"] == 5968 and facts["decade"]["known"] == 6097      # 5,911 and 6,040

    # ---------------- test 3
    L = r["length"]
    assert abs(L[("chunked", "raw")]["all"] - 0.7784) < 0.001 and abs(L[("chunked", "adj")]["all"] - 0.3504) < 0.001
    assert abs(L[("whole", "raw")]["all"] - 0.90) < 0.005 and abs(L[("whole", "adj")]["all"] - 0.33) < 0.005     # code/config.py
    t3_rows = [[f"{NAME[rep].capitalize()}, {SET[adj]}", f"{L[(rep, adj)]['all']:.2f}", f"{L[(rep, adj)]['clustered']:.2f}"]
               for rep in REPS for adj in ADJ]
    assert L[("words", "raw")]["clustered"] < 0.15 and L[("words", "raw")]["all"] < 0.15 and L[("words", "adj")]["clustered"] < 0.02
    assert L[("whole", "adj")]["clustered"] > 0.4 > L[("chunked", "adj")]["clustered"]

    # ---------------- test 4
    t4 = r["t4"]

    def t4_table(b, a_name, b_name):
        rows = []
        for f in FACTS:
            row = [f.capitalize()]
            for adj in ADJ:
                x = t4[("chunked", b, adj)][f]
                row += [pct(x["a"], 1), pct(x["b"], 1), sg(x["diff"]), rng(x["ci"])]
            rows.append(row)
        hd = ["Fact"]
        for adj in ADJ:
            hd += [f"{SET[adj].capitalize()}: found only by the {a_name}", f"only by the {b_name}", "Difference", "Interval"]
        return table(hd, rows, num=tuple(range(1, 9)))

    R4 = {(b, adj): read4(t4[("chunked", b, adj)]) for b in ("words", "whole", "fixed") for adj in ADJ}
    assert all(R4[("words", adj)][0] for adj in ADJ) and all(R4[("fixed", adj)][0] for adj in ADJ)
    for adj in ADJ:
        assert R4[("words", adj)][1] == ["gender", "rank", "genre"] and R4[("words", adj)][2] == ["author", "decade"]
        assert R4[("fixed", adj)][1] == ["gender", "rank", "genre"] and R4[("fixed", adj)][2] == ["author"]
    assert R4[("whole", "raw")] == (False, list(FACTS), [])                 # all one way: the site's vectors
    assert R4[("whole", "adj")] == (False, [], ["gender", "author", "genre"])
    v_raw, v_adj = t4[("chunked", "words", "raw")], t4[("chunked", "words", "adj")]
    w_raw, w_adj = t4[("chunked", "whole", "raw")], t4[("chunked", "whole", "adj")]
    assert 7.5 < v_raw["n_a"] < 9.5 and 7.5 < v_raw["n_b"] < 9.5 and v_adj["n_a"] > 9 and v_adj["n_b"] > 9
    whole_pts = [100 * abs(w_adj[f]["diff"]) for f in R4[("whole", "adj")][2]]
    assert 0.5 < min(whole_pts) and max(whole_pts) < 4.5
    lab4 = [f"{SET[adj].capitalize()}: {f}" for adj in ADJ for f in FACTS]
    key4 = [(adj, f) for adj in ADJ for f in FACTS]
    fig4 = C.interval_svg(lab4, [t4[("chunked", "words", a)][f]["diff"] for a, f in key4],
                          [t4[("chunked", "words", a)][f]["ci"][0] for a, f in key4],
                          [t4[("chunked", "words", a)][f]["ci"][1] for a, f in key4],
                          fmt="{:+.3f}", ref=0.0, ref_label="no difference", left=190)

    # ---------------- test 5
    t5 = r["t5"]
    helps = {(adj, w): read5(t5, adj, w) for adj in ADJ for w in ("words", "fixed")}
    # before the records of 23 texts were corrected (Entry 022) the unadjusted list had gender too, on an interval on the line
    assert helps[("raw", "words")] == ["author", "decade"] and helps[("adj", "words")] == ["gender", "author", "decade"]
    g5raw = t5[("gender", "raw", "words")]
    assert g5raw["lead"] > 0 and g5raw["ci"][0] < 0 < g5raw["ci"][1]                  # wording: a lead whose interval includes zero
    assert (lim(g5raw["ci"][0]), f"{g5raw['ci'][1]:.3f}") == ("&minus;0.001", "0.012")  # the note at the top names these figures
    assert helps[("raw", "fixed")] == ["author", "decade"] and helps[("adj", "fixed")] == ["gender", "author", "decade"]
    never = [f for f in FACTS if all(f not in helps[(adj, "words")] for adj in ADJ)]
    assert never == ["rank", "genre"]
    for f in never:                    # unadjusted the two added are below the site's vectors alone; play-adjusted no difference
        assert t5[(f, "raw", "words")]["ci"][1] < 0 and not clear(t5[(f, "adj", "words")]["ci"])
        assert t5[(f, "raw", "words")]["chunked"] > t5[(f, "raw", "words")]["words"]
    t5_rows = []
    for f in FACTS:
        row = [f.capitalize()]
        for adj in ADJ:
            x = t5[(f, adj, "words")]
            row += [pct(x["chunked"], 1), pct(x["words"], 1), pct(x["comb"], 1), sg(x["lead"]), rng(x["ci"])]
        t5_rows.append(row)
    hd5 = ["Fact"]
    for adj in ADJ:
        hd5 += [f"{SET[adj].capitalize()}: site's vectors", "word frequencies", "the two added", "Lead over the better one", "Interval"]
    fig5 = C.interval_svg(lab4, [t5[(f, a, "words")]["lead"] for a, f in key4], [t5[(f, a, "words")]["ci"][0] for a, f in key4],
                          [t5[(f, a, "words")]["ci"][1] for a, f in key4], fmt="{:+.3f}", ref=0.0,
                          ref_label="no lead over the better one", left=190)
    max_gain = 100 * max(t5[(f, adj, "words")]["lead"] for f in FACTS for adj in ADJ)

    # ---------------- rating, and the rating when an interval on the line does not count (addition f)
    verdict = rate([R4[("words", adj)][0] for adj in ADJ], [helps[(adj, "words")] for adj in ADJ])
    verdict_fixed = rate([R4[("fixed", adj)][0] for adj in ADJ], [helps[(adj, "fixed")] for adj in ADJ])
    assert verdict == "strong" and verdict_fixed == "strong"
    on_line = [("test 4", f, adj) for adj in ADJ for f in FACTS
               if clear(t4[("chunked", "words", adj)][f]["ci"]) and not clear_wide(t4[("chunked", "words", adj)][f]["ci"])] + \
              [("test 5", f, adj) for adj in ADJ for f in FACTS
               if clear(t5[(f, adj, "words")]["ci"]) and not clear_wide(t5[(f, adj, "words")]["ci"])]
    assert on_line == [("test 5", "author", "adj")], on_line            # three before the records were corrected (Entry 022)
    R4w = {adj: read4(t4[("chunked", "words", adj)], clear_wide) for adj in ADJ}
    helps_w = {adj: read5(t5, adj, "words", clear_wide) for adj in ADJ}
    assert rate([R4w[adj][0] for adj in ADJ], [helps_w[adj] for adj in ADJ]) == "strong"
    assert helps_w == {"raw": ["author", "decade"], "adj": ["gender", "decade"]}
    assert R4w == {adj: R4[("words", adj)] for adj in ADJ}             # wording: test 4 reads the same

    # ---------------- additions
    LA = r["length_alone"]
    assert all(abs(a - ch) < 0.015 for a, ch in LA.values())
    la_rows = [[f.capitalize(), pct(LA[f][0], 1), pct(LA[f][1], 1)] for f in FACTS]
    cut = r["band_cut"]
    bands = r["bands"]
    band_name = [f"150 to {int(cut[0]):,} words", f"{int(cut[0]) + 1:,} to {int(cut[1]):,} words", f"over {int(cut[1]):,} words"]
    band_rows = []
    for f in FACTS:
        for adj in ADJ:
            band_rows.append([f.capitalize(), SET[adj]] + [pct(bands[(f, (rep, adj), b)], 1) for b in range(3) for rep in ("chunked", "words")])
    lead_w = {f: [b for b in range(3) if bands[(f, ("words", "raw"), b)] > bands[(f, ("chunked", "raw"), b)] + 0.001] for f in FACTS}
    rise_w = {f: bands[(f, ("words", "raw"), 2)] - bands[(f, ("words", "raw"), 0)] for f in FACTS}
    rise_c = {f: bands[(f, ("chunked", "raw"), 2)] - bands[(f, ("chunked", "raw"), 0)] for f in FACTS}
    assert lead_w["author"] == [1, 2] and lead_w["decade"] == [1, 2]
    assert rise_w["author"] > 3 * rise_c["author"] and rise_w["decade"] > 1.5 * rise_c["decade"]
    fx_rows = []
    for f in FACTS:
        row = [f.capitalize()]
        for adj in ADJ:
            x, y = t4[("chunked", "fixed", adj)][f], t5[(f, adj, "fixed")]
            row += [sg(x["diff"]), rng(x["ci"]), sg(y["lead"]), rng(y["ci"])]
        fx_rows.append(row)
    hdf = ["Fact"]
    for adj in ADJ:
        hdf += [f"{SET[adj].capitalize()}: test 4, difference", "Interval", "Test 5, lead", "Interval"]
    assert all(not clear(t4[("chunked", "fixed", adj)]["decade"]["ci"]) for adj in ADJ)       # decade: not clear with the list as first fixed
    assert all(t2[("decade", ("fixed", adj))]["agree"] > t2[("decade", ("chunked", adj))]["agree"] for adj in ADJ)

    # texts that print the same speeches counted as one play
    tw, twin = r["twins"], r["twin_run"]
    assert len(tw["pairs"]) == 12 and tw["texts"] == 20 and tw["plays"] == 494 and tw["plays_merged"] == 483
    assert ("A04632.1", "A04647") in [(a, b) for a, b, s in tw["pairs"]]
    assert tw["titles"]["A04632.1"] == "Every Man in His Humour" and tw["titles"]["A04647"] == "Every Man in His Humor"
    assert {"A02732", "A04637.1", "A04632.10", "A20069"} <= set(tw["titles"])
    move = max([abs(twin["t2"][k]["agree"] - t2[k]["agree"]) for k in twin["t2"]] +
               [abs(twin["t4"][k][f][s_] - t4[k][f][s_]) for k in twin["t4"] for f in FACTS for s_ in ("a", "b")] +
               [abs(twin["t5"][k]["comb"] - t5[k]["comb"]) for k in twin["t5"]])
    assert move < 0.002, move
    R4t = {adj: read4(twin["t4"][("chunked", "words", adj)]) for adj in ADJ}
    helps_t = {adj: read5(twin["t5"], adj, "words") for adj in ADJ}
    for adj in ADJ:
        assert R4t[adj] == R4[("words", adj)]
    assert helps_t == {adj: helps[(adj, "words")] for adj in ADJ}      # wording: test 5 reads the same
    assert rate([R4t[adj][0] for adj in ADJ], [helps_t[adj] for adj in ADJ]) == "strong"
    assert tw["parts"] == 81 and tw["first"][("chunked", "adj")] == 72

    # texts with a wrong catalogue record
    rec = r["records"]
    assert rec["texts"] == {"record of another work": 16, "catalogue number of another entry": 4, "role list does not fit the speakers": 4}
    n_bad_texts = sum(rec["texts"].values())
    assert rec["left"] == {"record of another work": 0, "catalogue number of another entry": 4, "role list does not fit the speakers": 4}
    n_left_texts = sum(rec["left"].values())
    assert rec["parts_by_kind"]["record of another work"] == 117 and rec["parts"] == 118 and rec["wrong_decade"] == 27
    assert rec["gender"] == 0 and rec["rank"] == 0 and rec["author_unrelated"] == 0
    assert rec["parts_by_kind"]["catalogue number of another entry"] == 56

    # examples
    ex = r["examples"]
    ex_rows = [[C.who(t, cid)] + [f"{C.who(t, e['near'][rep])} {e['sim'][rep]:.2f}" for rep in REPS] +
               [e["common"]["whole"], e["common"]["words"]] for cid, e in ex.items()]
    ex_common_w = [e["common"]["words"] for e in ex.values()]
    assert sorted(ex_common_w) == [0, 0, 0, 0, 0, 1] and ex["A11966::FALSTAFF"]["common"]["words"] == 1
    fal = r["falstaff"]
    assert fal == {("chunked", "raw"): 1, ("chunked", "adj"): 17, ("whole", "raw"): 2, ("whole", "adj"): 1,
                   ("words", "raw"): 1, ("words", "adj"): 1}
    assert ex["A11966::FALSTAFF"]["near"]["whole"] == "A11974::FALSTAFF" == ex["A11966::FALSTAFF"]["near"]["words"]

    # ---------------- file
    rows = []
    for (a, b, adj), v in t1.items():
        rows += [dict(test=1, setting=SET[adj], item=f"{a} / {b}", fact="", measure=k_, value=v_) for k_, v_ in
                 (("parts in common among the ten nearest", v["common"]), ("rank correlation of similarities", v["rho"]))]
    for (f, (rep, adj)), v in t2.items():
        rows.append(dict(test=2, setting=SET[adj], item=rep, fact=f, measure="agreement", value=v["agree"], low=v["ci"][0],
                         high=v["ci"][1], chance=v["chance"]))
    for (rep, adj), v in L.items():
        rows += [dict(test=3, setting=SET[adj], item=rep, fact="", measure=f"length R2, {k_}", value=v_) for k_, v_ in
                 (("all 9,638 parts", v["all"]), ("6,466 clustered parts", v["clustered"]))]

    def rows4(src, note=""):
        out = []
        for (a, b, adj), v in src.items():
            out += [dict(test=4, setting=SET[adj], item=f"{a} / {b}{note}", fact="", measure=k_, value=v_) for k_, v_ in
                    (("of the ten nearest by the first, not among the hundred nearest by the second", v["n_a"]),
                     ("of the ten nearest by the second, not among the hundred nearest by the first", v["n_b"]))]
            for f in FACTS:
                x = v[f]
                out += [dict(test=4, setting=SET[adj], item=f"{a} / {b}{note}", fact=f, measure="same value, found only by the first", value=x["a"]),
                        dict(test=4, setting=SET[adj], item=f"{a} / {b}{note}", fact=f, measure="same value, found only by the second", value=x["b"]),
                        dict(test=4, setting=SET[adj], item=f"{a} / {b}{note}", fact=f, measure="difference", value=x["diff"], low=x["ci"][0], high=x["ci"][1])]
        return out

    def rows5(src, note=""):
        out = []
        for (f, adj, w), x in src.items():
            out += [dict(test=5, setting=SET[adj], item=f"chunked + {w}{note}", fact=f, measure="agreement of the two added", value=x["comb"],
                         low=x["ci_comb"][0], high=x["ci_comb"][1]),
                    dict(test=5, setting=SET[adj], item=f"chunked + {w}{note}", fact=f, measure="lead over the better one", value=x["lead"],
                         low=x["ci"][0], high=x["ci"][1])]
        return out

    one = "; texts with the same speeches as one play"
    rows += rows4(t4) + rows5(t5)
    rows += [dict(test=2, setting=SET[adj], item=f"{rep}{one}", fact=f, measure="agreement", value=v["agree"], low=v["ci"][0], high=v["ci"][1],
                  chance=v["chance"]) for (f, (rep, adj)), v in twin["t2"].items()]
    rows += rows4(twin["t4"], one) + rows5(twin["t5"], one)
    D = pd.DataFrame(rows)
    for c in ("value", "low", "high", "chance"):
        D[c] = D[c].astype(float).round(4)
    D.to_csv(OUT / "rq31_representations.csv", index=False)

    reg = "One space, or multi-facet embeddings whose disagreements are signal?"
    # Corrected catalogue records (Entry 022). Figures "before" are those of the page published in version 1.7.0.
    records_note = C.records_note(
        f"Gender is now read for {facts['gender']['known']:,} parts (3,156 before), rank for {facts['rank']['known']:,} "
        f"(2,610), genre for {facts['genre']['known']:,} (5,911) and the decade for {facts['decade']['known']:,} (6,040). "
        "One reading changes. In test 5, without the play adjustment, the page said that adding the two measures helps on "
        f"gender, author and decade. It now helps on {join(helps[('raw', 'words')])} only: the interval of the lead on gender "
        f"ran from 0.0003 to 0.013 and was marked as on the line, and it now runs from {lim(g5raw['ci'][0])} to "
        f"{g5raw['ci'][1]:.3f}. After the play adjustment the reading is the same as before "
        f"({join(helps[('adj', 'words')])}). Test 4 reads the same. Three intervals were on the line and one is now. "
        "The 16 texts that carried the record of another work are no longer among the texts with a wrong record "
        "(part 8). The rating stays strong.")
    w_only, c_only = v_raw["author"]["b"], v_raw["author"]["a"]
    helped = join(sorted(set(helps[("raw", "words")]) | set(helps[("adj", "words")]), key=FACTS.index))
    body = f"""
<div class="finding"><b>Finding.</b> Three representations of the same speeches find different
neighbours, and where two of them differ each is right about something else. The site's vectors
and vectors made from the whole part at once share {cw_adj:.1f} of a part's ten nearest parts
after the play adjustment and {cw_raw:.1f} before it. The frequencies of the 200 most frequent
word forms share {cx_adj:.1f} to {cx_raw:.1f} of ten with the site's vectors. A neighbour that
only the site's vectors find has more often the same {join(R4[('words', 'raw')][1])} as the
part. A neighbour that only the word frequencies find has more often the same author: without
the play adjustment in {pct(w_only)} of cases against {pct(c_only)}. Adding the two measures
raises agreement a little on {helped} and not on {join(never, 'or')}. On this evidence one space
is not enough: of the two, the site's vectors are the better guide to what kind of part a part
is, and word frequencies are the better guide to who wrote it. The register's own second facet,
a description of each part written by a language model, does not exist yet and was not
tested.</div>
{records_note}

<h2>1. Question and claim</h2>
<p>RQ31 (status EVIDENCE, "strategy adopted"): "{reg}"</p>
<p>The register records a design with three facets: (A) the speech of a part, cut into pieces
and averaged, which it calls style; (B) a description of the part written by a language model
from the masked speeches and the catalogue's plot and roles, which it calls function; (C)
features of the part's place in the play. Facets B and C do not exist in the project data.
<a href="rq08-style-vs-function.html">RQ8</a> used the catalogue's own description of each part
in place of B. This study asks the question of three representations of the speech itself, two
of which were already computed and one of which needs no model.</p>
<p><b>Claim tested:</b> representations of the same parts disagree, and the disagreements are
signal: each one is right about something that the other misses. <b>Counts for it:</b> the
lists of nearest parts differ; on some outside facts the neighbours that only the first finds
agree more often with the part, and on other facts the neighbours that only the second finds;
adding the two does better than either. <b>Counts against it:</b> the lists are the same; or
one representation is better on every fact, so that the other adds nothing.</p>
<p><b>The three representations.</b> <i>Site's vectors</i>: the part is cut into pieces of
1,024 tokens, the model turns each piece into a vector, and the vectors are averaged.
<i>Whole-part vectors</i>: the model turns the whole part into one vector (the control run of
July 2026; same model and instruction). <i>Word frequencies</i>: how often the part uses each of
the 200 most frequent word forms of the corpus, as a share of its words, each form put on a
common scale. Each is used as it stands (unadjusted) and after the site's play adjustment (each
part minus the mean of the other parts of its play, the direction of length removed). The
play-adjusted site's vectors are the site's space. Neighbours are always parts of other
plays.</p>
<p><b>What had been seen before the tests were fixed.</b> The note in the project's settings
that in the first whole-part run the length of a part could be read from five principal
components (R&sup2; 0.90). <a href="rq04-organizing-axes.html">RQ4</a>: in the site's space the
ten nearest parts share a part's gender 67% of the time (chance 57%) and its rank 32% (chance
21%). RQ8: speech and catalogue description hardly agree.
<a href="rq11-what-an-edge-measures.html">RQ11</a>: nearest earlier parts share author, company
and genre only a little above chance in the play-adjusted space. Nothing had been computed with
the whole-part vectors or with word frequencies.</p>

<h2>2. Route through the site</h2>
<p><b>The <a href="../interactive_clusters__archetype.html">Map</a> and the
<a href="../cluster_evidence.html">cluster pages</a>:</b> both are made from one representation,
the site's vectors after the play adjustment. Parts that are near each other in that space tend
to be drawn near each other on the Map and to fall in the same cluster. This study shows how far
"near" depends on that choice: about half of a part's ten nearest parts are found again with
whole-part vectors, and almost none with word frequencies.</p>
<p><b>Case studies that follow the nearest earlier part</b>
(<a href="rq06-landmark-origins.html">RQ6</a>, <a href="rq11-what-an-edge-measures.html">RQ11</a>,
<a href="rq33-survival-and-lost-plays.html">RQ33</a>): their nearest parts are nearest in the
site's space.</p>
<p><b><a href="../methods.html">Methods page</a>:</b> the play adjustment and the length
audit, which test 3 repeats for each representation.</p>
<p><b><a href="rq04-organizing-axes.html">RQ4</a> and
<a href="rq08-style-vs-function.html">RQ8</a>:</b> what the site's space follows (gender, rank)
and what it does not (the catalogue's description of the part).</p>
<p><b><a href="rq31_representations.csv">rq31_representations.csv</a>:</b> every figure of the
five tests. The site shows one space only; the other two are not on the site.</p>

<h2>3. Case selection rule</h2>
<p>All {n:,} clustered parts. Five outside facts, none of them used to build a representation:
gender and rank from the part's catalogue line (rules of
<a href="rq27-female-roles.html">RQ27</a> and <a href="rq28-service-and-genre.html">RQ28</a>);
the author, for plays with exactly one named author; the genre class of
<a href="rq21-genre-from-cast.html">RQ21</a>; the decade of first performance.
<i>Agreement</i> of a representation with a fact: for each part with the fact known, the share
of its ten nearest parts (other plays, fact known) that have the same value; the mean over
parts. Chance is the share to expect if the ten were drawn at random from the parts of other
plays. Intervals come from {N_BOOT:,} resamples of the plays. The representations, the facts,
the five tests and the rating rule were committed before any test was run.
{C.author_gap_note()}</p>
<p><b>Changed before any test was run.</b> The rule for the word list left out a form "if more
than half of its occurrences away from the start of a sentence are capitalised, which marks a
name". A count of the word forms, made before any test, showed that the rule does not do that in
the project's text. It would leave out ten common words that the text prints with a capital
({", ".join("I" if w == "i" else "I'll" if w == "i'll" else w for w in dropped)}) and no name:
by the pipeline's own masking of names, no form among the 400 most frequent is a name. (The
modern-spelling text prints <i>Like</i> with a capital in {pct(r['cap_share']['like'])} of the
places away from the start of a sentence.) The list used is the 200 most frequent forms with
none left out. Tests 2, 4 and 5 were also run with the list as first fixed, and the results are
given at the end of part 4. The rating is the same with both lists.</p>
<p><b>Added after the results were seen.</b> Six additions, each marked "not fixed in
advance": what the length of a part alone tells about the five facts; how many neighbours test
4 is about; the rating if an interval that only just excludes zero is not counted; the tests
again with texts that print the same speeches counted as one play; agreement by the length of
the part; the nearest part of six example parts in each space (part 5).</p>

<h2>4. Results {tag('new')}</h2>
<h3>Test 1. Do the representations agree?</h3>
{table(["Pair", "Unadjusted: parts in common among the ten nearest", "Rank correlation of the two similarities", "Play-adjusted: parts in common", "Rank correlation"], t1_rows, num=(1, 2, 3, 4))}
<div class="fig">{fig1}</div>
<p class="muted">Parts that the two lists of ten nearest parts have in common, mean over the
{n:,} parts. Two lists drawn at random would share {chance_common:.3f}. The rank correlation is
over {N_PAIRS:,} pairs of parts of different plays.</p>
<p>The site's vectors and the whole-part vectors come from the same model and the same text.
Unadjusted they share {cw_raw:.1f} of a part's ten nearest parts; after the play adjustment
{cw_adj:.1f}. The word frequencies share less than one part in ten with either, in both
settings. All six figures are several times what two lists drawn at random would share. So the
nearest parts of a part depend on the representation: another representation of the same
speeches gives another list.</p>

<h3>Test 2. What does each one know?</h3>
{table(["Fact", "Parts with the fact known", "Values", "Chance", "Unadjusted: site's vectors", "whole-part vectors", "word frequencies", "Play-adjusted: site's vectors", "whole-part vectors", "word frequencies"], t2_rows, num=tuple(range(1, 10)))}
<p class="muted">Agreement: the share of the ten nearest parts with the same value. Bold: the
highest of the three in that setting; it marks the highest figure, not a tested difference. The
intervals are in the file.</p>
<p>Every representation is above chance on every fact in both settings: the lower limit of each
interval is above the chance level. Unadjusted, the site's vectors agree most with
{join(best_raw['chunked'])}, and the word frequencies with {join(best_raw['words'])}. The play
adjustment takes out what the parts of a play share, and author, genre and decade are the same
for every part of a play. After it the figures for these three fall most of the way to chance:
for author from {100 * min(au_raw):.0f}&ndash;{100 * max(au_raw):.0f}% to
{100 * min(au_adj):.0f}&ndash;{100 * max(au_adj):.0f}%, against a chance level of
{100 * au_chance:.0f}%. After the adjustment the site's vectors and the whole-part vectors are
within one point of each other on every fact.</p>

<h3>Test 3. Length</h3>
{table(["Space", "R&sup2; of length from five principal components: all 9,638 parts", "The 6,466 clustered parts"], t3_rows, num=(1, 2))}
<p>The first column is the audit that the pipeline makes. For the site's vectors it gives the
recorded figures again ({L[('chunked', 'raw')]['all']:.2f} before the adjustment,
{L[('chunked', 'adj')]['all']:.2f} after), and for the whole-part vectors the figures that the
project's settings record for its first run ({L[('whole', 'raw')]['all']:.2f} and
{L[('whole', 'adj')]['all']:.2f}). Word frequencies hold little of the length of a part. Among
the clustered parts the whole-part vectors keep most of it after the adjustment:
{L[('whole', 'adj')]['clustered']:.2f}, against {L[('chunked', 'adj')]['clustered']:.2f} for the
site's vectors.</p>
<p><b>What length alone tells</b> (not fixed in advance). If the ten "nearest" parts are the
ten of most nearly the same length, agreement is at chance for every fact:</p>
{table(["Fact", "Agreement by length alone", "Chance"], la_rows, num=(1, 2))}
<p>So a representation does not gain agreement with these facts by holding length.</p>

<h3>Test 4. Are the disagreements signal?</h3>
<p>A neighbour "found only by" the first representation is one of a part's ten nearest in the
first that is not among its hundred nearest in the second. Of a part's ten nearest by the
site's vectors, {v_raw['n_a']:.1f} on average are not among its hundred nearest by word
frequencies ({v_adj['n_a']:.1f} after the play adjustment); in the other direction
{v_raw['n_b']:.1f} ({v_adj['n_b']:.1f}). The test is therefore about most of the neighbours
(count not fixed in advance). The table gives the share of such neighbours that have the same
value as the part. Site's vectors against word frequencies:</p>
{t4_table("words", "site's vectors", "word frequencies")}
<div class="fig">{fig4}</div>
<p class="muted">Difference between the two shares, with intervals from {N_BOOT:,} resamples of
plays. Right of the line: neighbours found only by the site's vectors agree more often. Left:
neighbours found only by the word frequencies.</p>
<p>In both settings the interval excludes zero for at least two facts and the differences do
not all point one way, so by the rule fixed in advance the disagreements are signal. The
neighbours that only the site's vectors find agree more often on
{join(R4[('words', 'raw')][1])}; those that only the word frequencies find agree more often on
{join(R4[('words', 'raw')][2])}. Unadjusted the differences are large for author
({pct(c_only)} against {pct(w_only)}) and genre ({pct(v_raw['genre']['a'])} against
{pct(v_raw['genre']['b'])}). After the play adjustment they are small, from
{100 * min(abs(v_adj[f]['diff']) for f in FACTS):.1f} to
{100 * max(abs(v_adj[f]['diff']) for f in FACTS):.1f} points, and the interval for gender has
its lower limit at {lim(v_adj['gender']['ci'][0])}.</p>
<p>The same table for the site's vectors against the whole-part vectors:</p>
{t4_table("whole", "site's vectors", "whole-part vectors")}
<p>Fewer neighbours are in question here (unadjusted {w_raw['n_a']:.1f} and {w_raw['n_b']:.1f}
of ten, play-adjusted {w_adj['n_a']:.1f} and {w_adj['n_b']:.1f}), and the differences whose
interval excludes zero point one way in each setting. Unadjusted, the neighbours that only the
site's vectors find agree more often on all five facts. After the play adjustment, those that
only the whole-part vectors find agree more often on {join(R4[('whole', 'adj')][2])}, by one to
four points. By the rule this is not "signal" in the sense of test 4: in each setting one of the
two is simply better where they differ, and it is not the same one in both.</p>

<h3>Test 5. Does a combination know more?</h3>
<p>The two similarities (site's vectors, word frequencies) are each put on a common scale and
added, with equal weight and nothing tuned.</p>
{table(hd5, t5_rows, num=tuple(range(1, 11)))}
<div class="fig">{fig5}</div>
<p class="muted">Lead of the two added over the better of the two alone, with intervals from
{N_BOOT:,} resamples of plays.</p>
<p>The combination helps on a fact if it is above both and the interval of its lead excludes
zero. Unadjusted it helps on {join(helps[('raw', 'words')])}; play-adjusted on
{join(helps[('adj', 'words')])}. On {join(never)} it does not help: unadjusted it is below the
site's vectors alone (the intervals exclude zero), and play-adjusted it is level with them. On
gender without the play adjustment the two added are above both, but the interval of the lead
includes zero ({lim(g5raw['ci'][0])} to {g5raw['ci'][1]:.3f}). The gains are small, at most
{max_gain:.1f} points, and one of the five intervals that exclude zero only just does so (author
play-adjusted, lower limit {lim(t5[('author', 'adj', 'words')]['ci'][0])}).</p>

<h3>Additions and checks</h3>
<p><b>An interval on the line</b> (not fixed in advance). One of the intervals above that
exclude zero has a limit within {EDGE} of zero (test 5: author, play-adjusted), and {N_BOOT:,}
resamples cannot tell such a limit from zero. If it is counted as not excluding zero, test 4
reads the same, the combination still helps on two facts in each setting
({join(helps_w['raw'])} unadjusted; {join(helps_w['adj'])} play-adjusted), and the rating is
the same. When this page was first published three intervals were on the line; the other two
were for gender (see the note at the top of the page).</p>
<p><b>With the word list as first fixed</b> (ten capitalised forms left out). Test 4 holds in
both settings, the combination helps on {join(helps[('raw', 'fixed')])} unadjusted and on
{join(helps[('adj', 'fixed')])} play-adjusted, and the rating is the same. One reading changes:
in test 4 the difference on decade is no longer clear of zero in either setting. That word
frequencies find neighbours by the same author does not depend on the list; that they find
neighbours of the same decade more often than the site's vectors do depends on it.</p>
{table(hdf, fx_rows, num=tuple(range(1, 9)))}
<p><b>Texts that print the same speeches</b> (not fixed in advance). A check of the texts
(<code>check_records.py</code>) found {len(tw['pairs'])} pairs of clustered texts that share a
quarter or more of their runs of four words. Some are two printings of one work, such as the two
texts of <i>Every Man in His Humour</i>; others print the same speeches, such as the accounts
of the royal entry of 1604. They are {tw['texts']} texts with {tw['parts']} of the {n:,} parts.
In the tests above each text is a play of its own, and for {tw['first'][('chunked', 'adj')]} of
these {tw['parts']} parts the nearest part in the site's space is a part of a text with the
same speeches. Tests 2, 4 and 5 were run again with such texts counted as one play
({tw['plays_merged']} plays in place of {tw['plays']}). No share in the tables above moves by
more than {100 * move:.1f} point. Tests 4 and 5 read the same in both settings, and the rating
is the same. The figures are in the file.</p>
<p><b>By the length of the part</b> (not fixed in advance). Agreement of the site's vectors
and of the word frequencies for the shortest, middle and longest third of the parts:</p>
{table(["Fact", "Setting", f"{band_name[0]}: site's vectors", "word frequencies", f"{band_name[1]}: site's vectors", "word frequencies", f"{band_name[2]}: site's vectors", "word frequencies"], band_rows, num=tuple(range(2, 8)))}
<p>Word frequencies gain more than the site's vectors from a longer part: unadjusted, from the
shortest to the longest third their agreement on author rises by {100 * rise_w['author']:.1f}
points (site's vectors {100 * rise_c['author']:.1f}) and on decade by
{100 * rise_w['decade']:.1f} (site's vectors {100 * rise_c['decade']:.1f}). On author and on
decade they are ahead of the site's vectors in the middle and the longest third and not in the
shortest. For a part of under about {int(round(cut[0], -1)):,} words, word frequencies tell no
more about the author than the site's vectors do.</p>

<h2>5. Characters</h2>
{table(["Part", "Nearest part: site's vectors", "Whole-part vectors", "Word frequencies", "Ten nearest shared with whole-part vectors", "With word frequencies"], ex_rows, num=(4, 5))}
<p class="muted">Not fixed in advance. Examples, not a sample: the four landmark parts of
<a href="rq06-landmark-origins.html">RQ6</a>, with Vindice and the Falstaff of <i>1 Henry
IV</i>. Play-adjusted spaces; parts of other plays; the number after a name is the
similarity.</p>
<p>The table shows test 1 for single parts. For five of these six parts the ten nearest by word
frequencies share no part with the ten nearest by the site's vectors; for the sixth they share
one. In five of the six spaces the Falstaff of <i>2 Henry IV</i> is the nearest or the second
nearest part to the Falstaff of <i>1 Henry IV</i>; in the sixth, the site's space, he is the
{fal[('chunked', 'adj')]}th. A sentence of the form "the nearest part to X is Y" is a sentence
about one representation. Figures for a single part are examples; they are not stable.</p>

<h2>6. Criticism</h2>
<blockquote>In Hamlet, each character was given his own mode of speech, and from Hamlet to Antony
and Cleopatra this discrimination of language applies to all tragedies until, in the romances,
we find a notable modification of this technique&mdash;indeed, to a certain extent, a
decline.<cite>Wolfgang Clemen, <i>The Development of Shakespeare's Imagery</i> (1951), p. 120</cite></blockquote>
<p><b>What follows from it.</b> Clemen's sentence is about Shakespeare's tragedies from
<i>Hamlet</i> on. The site rests on a wider form of the same idea: that a part can be known by
its mode of speech. The sentence does not say what a mode of speech is made of, and the three
representations are three answers. Word frequencies count how often a part uses the commonest
words: small words such as <i>and</i>, <i>the</i>, <i>I</i>, <i>to</i> and <i>of</i>, and
common words of the plays such as <i>love</i>, <i>king</i> and <i>death</i>. Authorship studies have used such counts since John Burrows's Delta measure, which compares
texts by the frequencies of their most frequent words, each put on a common scale. The model's
vectors are made by a language model from the text of the speeches; what they hold is not
known in advance, and tests 2 and 4 are a way to find out. The results fit a difference between
the two: word frequencies follow the writer more than the vectors do, and the vectors follow
the kind of part (gender, rank, genre) more than word frequencies do.</p>
<p><b>The register's names for the facets.</b> The register calls the site's vectors the
"style" facet. On the five facts tested here they behave less like a measure of a writer's
style than word frequencies do, and more like a measure of the kind of part. The register's
"function" facet (B) is a different thing again: a description of what the part does in the
plot. RQ8 found that speech hardly follows the catalogue's description.</p>
<p><b>Limits that the survey of criticism states.</b> Two propositions recorded in
<a href="rq25-claims-of-the-criticism.html">RQ25</a> apply to all three representations: what
a character says differs from what the others say about the character (24, Goldman), and one
vector for a part cannot hold the order of the speeches, the person addressed, what is left
unsaid, or the actor's body (25). All three representations here are made of the part's own
words and nothing else.</p>

<h2>7. Evidence</h2>
<p>Part 4: @TAB@ tables and @FIG@ figures. Part 5: one table. Every figure with its interval:
<a href="rq31_representations.csv">rq31_representations.csv</a>. The check of the texts:
<a href="record_check.csv">record_check.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<p><b>The answer on this evidence.</b> More than one space. A second representation that costs
almost nothing to compute finds other neighbours than the site's space and is right about
other things. For a question about the kind of part (gender, rank, genre), the model's vectors
are the better instrument of the two. For a question about the writer, word frequencies are
better, and the unadjusted space must be used, since the play adjustment removes most of what
a play's parts share. A statement that two parts are alike holds for one representation and
should name it.</p>
<p><b>Printing and regularised spelling.</b> The word list includes forms such as <i>hath</i>
and <i>has</i>, <i>does</i>, <i>o</i> and <i>oh</i>, <i>'tis</i> and <i>it's</i>. Their
frequencies follow the date and may follow the printing house and the regularising of the
spelling as well as the writer. That would raise the agreement of word frequencies with decade
and author for a reason that has nothing to do with character. It was not tested.</p>
<p><b>Wrong catalogue records.</b> The check of the texts made for this study
(<a href="record_check.csv">record_check.csv</a>; PROVENANCE_LOG Entry 021) also found
{n_bad_texts} texts whose catalogue record is wrong in some part.
{rec['texts']['record of another work']} of them carried the first performance, genre and role
list of another text in the same volume (13 of them its title too). They hold
{rec['parts_by_kind']['record of another work']} of the {n:,} parts. When this page was first
published nothing had been changed: almost none of these parts had a gender or a rank, and
{rec['wrong_decade']} had the wrong decade of first performance. On 8 December 2026 each of the
{rec['texts']['record of another work']} texts was given its own record (PROVENANCE_LOG Entry
022), and every figure on this page was computed again. The other {n_left_texts} texts are left
as they are: {rec['left']['catalogue number of another entry']} carry the role list and plot of
an unrelated catalogue entry, and {rec['left']['role list does not fit the speakers']} have a
role list that does not fit their speakers. They hold {rec['parts']} parts
({pct(rec['parts'] / n, 1)}). None of these parts has a gender or a rank in this study, since
their names are not found in a wrong role list, so they count as unknown. The
{rec['left']['catalogue number of another entry']} texts with an unrelated entry
({rec['parts_by_kind']['catalogue number of another entry']} parts) have no author in the table
either and count as unknown for author. The other fields of these eight records were not
checked for this study.</p>
<p><b>Facts about the play and facts about the part.</b> Author, genre and decade are the same
for every part of a play. Gender and rank belong to the part; they are known for
{facts['gender']['known']:,} and {facts['rank']['known']:,} of the {n:,} parts. After the play
adjustment the comparison on author, genre and decade is between small remainders.</p>
<p><b>The combination.</b> The two similarities were added with equal weight. Another weighting
might do better; none was tried, so that nothing is fitted to the facts it is tested on.</p>
<p><b>Site's vectors and whole-part vectors.</b> The pipeline moved from whole-part vectors to
pieces because the length of a part could be read from the whole-part vectors (note in the
project's settings). That is still so (test 3). Unadjusted, the site's vectors agree more with
all five facts (tests 2 and 4). After the play adjustment the two agree with the facts equally
(test 2), and where they differ the whole-part vectors agree a little more often on
{join(R4[('whole', 'adj')][2])} (test 4). Length alone tells nothing about the five facts. So
for the site's space, which is play-adjusted, these five facts give no reason to prefer pieces
to whole parts; the reason for pieces remains the length audit.</p>
<p><b>What was not tested.</b> The register's second and third facets: a description of each
part written by a language model, and features of the part's place in the play. Neither exists
in the project data. The result here is about three representations of the same words.</p>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: all {n:,} clustered parts; five outside facts by rules of earlier studies"),
    ("Tests fixed before they were run", "Five tests and the rating rule, yes. The word list was changed before any test was run, as part 3 says, and the tests were run with both lists. Six additions are marked"),
    ("Result clear of chance", f"Intervals from {N_BOOT:,} resamples of plays. Test 4: the interval excludes zero for all five facts in both settings, for one of the ten only just. The rating does not depend on the intervals that only just exclude zero"),
    ("Stable across clustering runs", "No test uses the clusters"),
    ("The same in both spaces", "Test 4 holds unadjusted and play-adjusted. The differences are large unadjusted and small play-adjusted"),
    ("Engages named criticism", "Clemen, quoted with page; two propositions of the survey as stated limits; Burrows for the word frequencies"),
    ("Sources checked", "Clemen on the page, for RQ25. Burrows's article by its details and by a later description of its measure, not read itself. The register read again"),
], (verdict, f"By the rule fixed in advance: test 4 holds in both settings, and the combination helps on at least two facts in both. The same with the word list as first fixed, with texts that print the same speeches counted as one play, and if intervals that only just exclude zero are not counted. Two cautions on what the rating covers. The gains from adding the two measures are small ({max_gain:.1f} points at most). And the study compares three representations of the same words; the register's own second and third facets were not tested."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq31_representing_character.py</code> (with
<code>common.py</code>; the rank rule of <code>rq28_service_and_genre.py</code>; the landmark
parts of <code>rq06_landmark_origins.py</code>; the check of the texts in
<code>check_records.py</code>, which is run first). About two minutes.</li>
<li>Whole-part vectors: <code>data/embeddings_wholedoc.npy</code>, in the project's data folder
and not in the repository. Word frequencies: computed by the script from the modern-spelling
text in <code>data/character_documents.csv.gz</code>.</li>
<li>The 200 word forms, most frequent first: {esc(" ".join(forms))}.</li>
<li>Criticism: Wolfgang Clemen, <i>The Development of Shakespeare's Imagery</i> (1951), p. 120
(checked for RQ25). The project's survey of character criticism, propositions 24 and 25.</li>
<li>Method: John Burrows, "'Delta': a Measure of Stylistic Difference and a Guide to Likely
Authorship", <i>Literary and Linguistic Computing</i> 17.3 (2002), 267&ndash;287. Its details
were checked on the web on 8 December 2026; the description of the measure is taken from David
L. Hoover, "Testing Burrows's Delta", <i>Literary and Linguistic Computing</i> 19.4 (2004),
from p. 453. Neither is in the project's References folder. Burrows's measure takes the mean of
the absolute differences; this study uses the cosine.</li>
<li>Register: RESEARCH_QUESTIONS.md, RQ31, read on 8 December 2026.</li>
</ul>"""
    part4 = body[body.index("<h2>4. Results"):body.index("<h2>5. Characters")]
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    body = body.replace("@TAB@", words[part4.count("<table")]).replace("@FIG@", words[part4.count('<div class="fig">')])
    C.page(SLUG, "How should dramatic character be represented computationally?", "RQ31", body, "RQ31")
    return locals()


if __name__ == "__main__":
    main()
