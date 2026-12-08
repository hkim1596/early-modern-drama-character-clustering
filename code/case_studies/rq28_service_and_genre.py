"""Case study — RQ28: Do service relations structure the space more than genre does?

Builds docs/case-studies/rq28-service-and-genre.html and
docs/case-studies/rq28_service_pairs.csv. Read-only with respect to data/.

What had been seen before the rules below were written
  RQ4: in the play-adjusted space a part's ten nearest neighbours share its
  rank more often than its genre or decade. RQ29: a service axis built with
  the rank rule of RQ4 tells a servant's part from a part of another rank 77%
  of the time in the play-adjusted space. RQ21: genre can be read from the
  language of a whole play 77% of the time and from its cast 55% of the time.
  RQ27: a small group looks narrower than it is in the site's clusters, so
  every measure below is independent of the size of the groups or is taken
  at equal numbers. Nothing had been computed in the unadjusted space for
  service, and no test below had been run in any form. While the servant
  rule was written, catalogue lines were read; no outcome was looked at.

Servant rule (replaces the servant class of RQ4, whose rule read the whole
line and so caught "poses as a page" and "formerly a servant")
  A part is a servant's if its own line in the Wiggins catalogue
  (a) begins with a servant word as the name of the part (SERVANT, PAGE,
      NURSE ...), or
  (b) has a servant word in lower case in its first clause (the text before
      the first semicolon), in a phrase between commas that has none of the
      words later, formerly, poses, recently, sometimes, once, disguised,
      pretends, alias, plays, ultimately, supposed. The word may not be a
      possessive ("the maid's"), the owner named before it may not be the
      part itself (a sign that another entry has run on), and the bare word
      "maid" counts only as "X's maid" or "maid of / to / in".
  Other ranks: royal, noble, gentry, commoner, by the words of RQ4, for parts
  that are not servants. `--sample` prints the samples read for the check.
Master of a servant: the owner named in the servant's first clause ("Olivia's
  steward", "servant of Atreus"), when the last word of that name is a word of
  the name of exactly one other clustered part of the play, not a servant.

Groups (clustered characters)
  service   servants against parts of other ranks
  genre     comedy against tragedy (genre classes of RQ21)
  period    plays first performed up to 1600 against plays of 1615 and later
            (the first and the last third of the dated plays)

Measures
  axis      common.axis_scores: the direction from the average of one group
            to the average of the other, each part scored on an axis built
            without its own play. Its quality is the share of pairs, one part
            from each group, that it puts in the right order (0.5 is chance).
  distance  the squared distance between the two group averages, as a share
            of the spread of the parts around their own group average. Every
            product in it is between parts of different plays, so it needs no
            fitted axis and does not depend on the size of the groups.
  agreement of two directions: the cosine between them, with each length
            estimated from parts of different plays (it is 1 when the two
            directions are the same, and noise does not pull it toward 0).
Tests fixed before any of them was run (both spaces unless said)
  1. separation   axis quality for service, genre and period: all parts, with
                  an interval from resampling plays; and at equal numbers (as
                  many parts on each side as there are servants; 20 draws).
                  Service "structures the space more than genre" if its
                  quality is higher at equal numbers in the unadjusted space,
                  where what the characters of a play share has not been
                  taken out.
  2. distance     the same three contrasts by the distance measure, with an
                  interval from resampling plays
  3. crosscut     (a) agreement between the service direction of comedies and
                  of tragedies, and of early and late plays; between the genre
                  direction of servants and of other ranks, and of early and
                  late plays; between the period direction of servants and of
                  other ranks, and of comedies and tragedies. (b) the quality
                  of an axis built in one group when it is used in the other
                  (comedy to tragedy, early to late, servants to other ranks,
                  and each in reverse), beside the quality of the axis built
                  in that group itself.
  4. pairs        servants and their own masters in the same play: how often
                  the servant scores higher than the master on the service
                  axis; the mean difference (one value per play, interval from
                  resampling plays); the share of the difference between a
                  servant and a master that is common to pairs of different
                  plays; the agreement between the mean difference in comedies
                  and in tragedies.
  5. ladder and controls   the mean position of each rank on the service axis;
                  axis quality for servants against commoners alone; axis
                  quality inside thirds of part length, among parts tagged
                  male and among parts tagged female.

Checks added after the first results (marked on the page; not fixed in advance)
  The five tests treat service and genre as two axes. Their results raised a
  question the tests do not answer: how far the two directions are one.
  a. the agreement (cosine) between the service direction and the genre
     direction, and between each and the period direction
  b. each axis used for the other contrast: how well the service axis tells a
     comedy part from a tragedy part; how well the genre axis tells a servant
     from a part of another rank (all parts, inside comedies, inside
     tragedies); in how many pairs the servant stands nearer comedy than the
     master; the mean position of each rank on the genre axis inside comedies
     and inside tragedies
  c. each axis with the other direction removed from it

Usage:  python code/case_studies/rq28_service_and_genre.py [--sample]
"""
from __future__ import annotations

import re
import sys
import warnings

import numpy as np
import pandas as pd

import common as C
from common import tag, clink, table
from rq04_organizing_axes import RANK

SLUG = "rq28-service-and-genre"
N_BOOT, N_DRAWS = 2000, 20
WORDS = (r"servant|servingman|serving-man|servingmaid|serving-maid|page|page-boy|footboy|maid|maidservant|"
         r"chambermaid|waiting-woman|waiting-maid|waiting-gentlewoman|handmaid|steward|butler|footman|groom|"
         r"lackey|attendant|nurse|apprentice|prentice|usher|bondman|bondwoman|slave|cook|porter|coachman|tire-woman")
LOW = re.compile(rf"\b({WORDS})\b(?!['’]s)")
HEAD = re.compile(rf"^\W*(?:(?:A|An|The|First|Second|Third|Fourth|Old|Young|\d+)\s+)*({WORDS.upper()})S?\b")
SKIP = re.compile(r"\b(later|formerly|poses|posing|recently|sometimes?|once|disguised?|pretends|alias|plays|"
                  r"ultimately|supposed|former|ex-)\b", re.I)
MAID = re.compile(r"['’]s?\s+(?:[a-z\-]+\s+){0,2}maid\b|\bmaid\s+(?:of|to|in)\b")
OWNER = re.compile(rf"((?:[A-Z][\w\-]*\s+)*[A-Z][\w\-]*)['’]s?\s+(?:[a-z\-]+\s+){{0,3}}?(?:{WORDS})\b")
OWNER_OF = re.compile(rf"\b(?:{WORDS})\s+(?:of|to)\s+((?:[A-Z][\w\-]*\s+)*[A-Z][\w\-]*)", re.I)
OTHER_RANKS = [r for r in RANK if r[0] != "servant"]
CHECK = dict(n=150, seed=2030, seed2=2031,           # read before any test was run
             wrong=4,        # a line joined to the wrong speaker, a lord who poses as a servant, two lords called attendants
             wide=3,         # a devil, a spirit and a court doctor whom the catalogue calls servants
             hidden=0,       # household servants among 150 parts of other ranks
             hidden_wide=5,  # two ladies attending, a secretary, a factor, a retainer
             subrank=19)     # parts of other ranks placed in the wrong one of the four ranks
GENRES2 = ("Comedy", "Tragedy")


def owner_of(seg_or_clause: str):
    m = OWNER.search(seg_or_clause) or OWNER_OF.search(seg_or_clause)
    return m.group(1) if m else None


def servant_rule(line, own_name=""):
    """'head', 'clause' or None (see the header)."""
    if not isinstance(line, str):
        return None
    if HEAD.search(line):
        return "head"
    first = line.split(";")[0]
    own = {w.upper() for w in re.split(r"[\s\-]+", own_name) if len(w) > 2}
    for seg in first.split(","):
        if SKIP.search(seg):
            continue
        m = LOW.search(seg)
        if not m or (m.group(1) == "maid" and not MAID.search(seg)):
            continue
        o = owner_of(seg)
        if o and o.split()[-1].upper() in own:
            continue
        return "clause"
    return None


def rank_of(line, own_name=""):
    if not isinstance(line, str):
        return None
    if servant_rule(line, own_name):
        return "servant"
    for k, p in OTHER_RANKS:
        if re.search(p, line, re.I):
            return k
    return None


def pf(p):
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def sgn(v, d=2):
    if abs(v) < 0.5 * 10 ** -d:
        return f"{0:.{d}f}"
    return f"{v:+.{d}f}".replace("-", "&minus;")


def num(v, d=2):
    return f"{v:.{d}f}".replace("-", "&minus;")


def print_samples(T):
    rng = np.random.default_rng(CHECK["seed"])
    S = T[T["rank"] == "servant"]
    for k, r in enumerate(S.iloc[np.sort(rng.choice(len(S), CHECK["n"], replace=False))].itertuples(), 1):
        print(f"{k:3d} S {r.character_id:26s} | {str(r.role_line)[:130]}")
    rng = np.random.default_rng(CHECK["seed2"])
    R = T[T["rank"].isin(["royal", "noble", "gentry", "commoner"])]
    for k, r in enumerate(R.iloc[np.sort(rng.choice(len(R), CHECK["n"], replace=False))].itertuples(), 1):
        print(f"{k:3d} {r.rank[0].upper()} {r.character_id:26s} | {str(r.role_line)[:130]}")


class Pairs:
    """Mean products between parts of different plays, for named groups of rows of Z."""

    def __init__(self, Z, pid, groups):
        self.nP = int(pid.max()) + 1
        self.S, self.c, self.P = {}, {}, {}
        for g, a in groups.items():
            S = np.zeros((self.nP, Z.shape[1]))
            np.add.at(S, pid[a], Z[a].astype(np.float64))
            self.S[g], self.c[g] = S, np.bincount(pid[a], minlength=self.nP).astype(float)

    def m(self, g, h, k=None):
        """Mean product of a part of group g and a part of group h from different plays
        (play p counted k[p] times)."""
        if (g, h) not in self.P:
            self.P[(g, h)] = self.S[g] @ self.S[h].T
        Pm, cg, ch = self.P[(g, h)], self.c[g], self.c[h]
        if k is None:
            return float((Pm.sum() - np.trace(Pm)) / (cg.sum() * ch.sum() - (cg * ch).sum()))
        return float((k @ Pm @ k - (k * k * np.diag(Pm)).sum()) / ((k @ cg) * (k @ ch) - (k * k * cg * ch).sum()))

    def dist2(self, a, b, k=None):
        return self.m(a, a, k) + self.m(b, b, k) - 2 * self.m(a, b, k)

    def effect(self, a, b, k=None):
        return self.dist2(a, b, k) / (1 - (self.m(a, a, k) + self.m(b, b, k)) / 2)

    def cosine(self, a, b, c, d, k=None):
        """Agreement of the direction b -> a with the direction d -> c."""
        inner = self.m(a, c, k) - self.m(a, d, k) - self.m(b, c, k) + self.m(b, d, k)
        den = self.dist2(a, b, k) * self.dist2(c, d, k)
        return float(inner / np.sqrt(den)) if den > 0 else float("nan")


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    t = C.add_roles(t)
    T = t[t.clustered].reset_index(drop=True)
    T["own"] = T.character_id.str.split("::").str[1]
    T["how"] = [servant_rule(l, o) for l, o in zip(T.role_line, T.own)]
    T["rank"] = [rank_of(l, o) for l, o in zip(T.role_line, T.own)]
    if "--sample" in sys.argv:
        return print_samples(T)
    X = {"adj": sp["adj"][t.clustered.values], "raw": sp["raw"][t.clustered.values]}
    SPACES = [("raw", "unadjusted"), ("adj", "play-adjusted")]
    n = len(T)
    plays = T.TCP.values
    pid = pd.factorize(plays)[0]
    nP = pid.max() + 1
    rows_by_play = [np.where(pid == p)[0] for p in range(nP)]
    rng = np.random.default_rng(42)
    T["gc"] = T.genre.map(C.genre_class)
    yr = T.groupby("TCP").yg.first().dropna()
    Y1, Y2 = int(yr.quantile(1 / 3)), int(yr.quantile(2 / 3))
    S = (T["rank"] == "servant").values
    R = T["rank"].isin(["royal", "noble", "gentry", "commoner"]).values
    Hi = T["rank"].isin(["royal", "noble"]).values
    Cm, Tr = (T.gc == "Comedy").values, (T.gc == "Tragedy").values
    E, L = (T.yg <= Y1).values, (T.yg >= Y2).values
    CONTRASTS = [("service", "servants", "other ranks", S, R), ("genre", "comedy", "tragedy", Cm, Tr),
                 ("period", f"up to {Y1}", f"{Y2} and later", E, L)]
    nS = int(S.sum())
    print(f"clustered {n}; servants {nS} (head {int((T.how == 'head').sum())}), other ranks {int(R.sum())}; comedy {Cm.sum()}, "
          f"tragedy {Tr.sum()}; up to {Y1}: {E.sum()} parts in {T.TCP[E].nunique()} plays, {Y2} and later: {L.sum()} parts in "
          f"{T.TCP[L].nunique()} plays")

    def boot(score, pos, neg, B=N_BOOT):
        """AUC of fixed scores with an interval from resampling plays."""
        pl = [r[(pos | neg)[r]] for r in rows_by_play]
        pl = [r for r in pl if len(r)]
        obs = C.auc(score[pos], score[neg])
        out = []
        for _ in range(B):
            idx = np.concatenate([pl[k] for k in rng.integers(0, len(pl), len(pl))])
            w = pos[idx]
            if w.sum() and (~w).sum():
                out.append(C.auc(score[idx][w], score[idx][~w]))
        return obs, float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))

    # ------------------------------------------------------- 1. separation
    SC, R1 = {}, []
    for key, lab in SPACES:
        for cname, la, lb, A, B_ in CONTRASTS:
            s = C.axis_scores(X[key], A, B_, plays)
            SC[(key, cname)] = s
            full = boot(s, A, B_)
            eq = []
            for _ in range(N_DRAWS):
                a = np.zeros(n, bool)
                b = np.zeros(n, bool)
                a[rng.choice(np.where(A)[0], nS, replace=False)] = True
                b[rng.choice(np.where(B_)[0], nS, replace=False)] = True
                sd = C.axis_scores(X[key], a, b, plays)
                eq.append(C.auc(sd[a], sd[b]))
            R1.append(dict(space=lab, key=key, contrast=cname, a=la, b=lb, na=int(A.sum()), nb=int(B_.sum()),
                           auc=full[0], lo=full[1], hi=full[2], eq=float(np.mean(eq)), eq_lo=float(np.min(eq)),
                           eq_hi=float(np.max(eq))))
    R1 = pd.DataFrame(R1)
    print("1 separation\n", R1.drop(columns=["key", "a", "b"]).round(3).to_string())

    # --------------------------------------------------------- 2. distance
    GROUPS = {"S": S, "R": R, "C": Cm, "T": Tr, "E": E, "L": L,
              "SC": S & Cm, "RC": R & Cm, "ST": S & Tr, "RT": R & Tr, "SE": S & E, "RE": R & E, "SL": S & L, "RL": R & L,
              "CE": Cm & E, "TE": Tr & E, "CL": Cm & L, "TL": Tr & L,
              "HC": Hi & Cm, "HT": Hi & Tr}           # the last two are used only by the checks added afterwards
    PS = {key: Pairs(X[key], pid, GROUPS) for key, _ in SPACES}
    KS = [np.bincount(rng.integers(0, nP, nP), minlength=nP).astype(float) for _ in range(N_BOOT)]

    def with_ci(f):
        obs = f(None)
        bs = np.array([f(k) for k in KS])
        ok = np.isfinite(bs)
        return obs, float(np.percentile(bs[ok], 2.5)), float(np.percentile(bs[ok], 97.5)), float(ok.mean())
    R2 = []
    for key, lab in SPACES:
        for cname, a, b in (("service", "S", "R"), ("genre", "C", "T"), ("period", "E", "L")):
            e = with_ci(lambda k: PS[key].effect(a, b, k))
            R2.append(dict(space=lab, key=key, contrast=cname, effect=e[0], lo=e[1], hi=e[2],
                           d2=PS[key].dist2(a, b), within=(PS[key].m(a, a) + PS[key].m(b, b)) / 2))
    R2 = pd.DataFrame(R2)
    print("2 distance\n", R2.drop(columns=["key"]).round(4).to_string())

    # --------------------------------------------------------- 3. crosscut
    COS = [("service direction", "comedies and tragedies", "SC", "RC", "ST", "RT"),
           ("service direction", "early and late plays", "SE", "RE", "SL", "RL"),
           ("genre direction", "servants and other ranks", "SC", "ST", "RC", "RT"),
           ("genre direction", "early and late plays", "CE", "TE", "CL", "TL"),
           ("period direction", "servants and other ranks", "SE", "SL", "RE", "RL"),
           ("period direction", "comedies and tragedies", "CE", "CL", "TE", "TL")]
    R3a = []
    for key, lab in SPACES:
        for what, between, a, b, c, d in COS:
            v = with_ci(lambda k: PS[key].cosine(a, b, c, d, k))
            R3a.append(dict(space=lab, key=key, direction=what, between=between, cos=v[0], lo=v[1], hi=v[2], defined=v[3],
                            n=(int(GROUPS[a].sum()), int(GROUPS[b].sum()), int(GROUPS[c].sum()), int(GROUPS[d].sum()))))
    R3a = pd.DataFrame(R3a)
    print("3a agreement of directions\n", R3a.drop(columns=["key"]).round(3).to_string())

    TRANS = [("service", "comedies", "tragedies", S, R, Cm, Tr), ("service", "early plays", "late plays", S, R, E, L),
             ("genre", "servants", "other ranks", Cm, Tr, S, R), ("genre", "early plays", "late plays", Cm, Tr, E, L),
             ("period", "servants", "other ranks", E, L, S, R), ("period", "comedies", "tragedies", E, L, Cm, Tr)]
    R3b = []
    for key, lab in SPACES:
        for cname, ga, gb, A, B_, G1, G2 in TRANS:
            s1 = C.axis_scores(X[key], A & G1, B_ & G1, plays)       # axis built in group 1
            s2 = C.axis_scores(X[key], A & G2, B_ & G2, plays)       # axis built in group 2
            for src, dst, s_other, s_own, Gd in ((ga, gb, s1, s2, G2), (gb, ga, s2, s1, G1)):
                tr_, own = boot(s_other, A & Gd, B_ & Gd, 1000), boot(s_own, A & Gd, B_ & Gd, 1000)
                R3b.append(dict(space=lab, key=key, contrast=cname, built=src, used=dst, n=(int((A & Gd).sum()), int((B_ & Gd).sum())),
                                transfer=tr_[0], t_lo=tr_[1], t_hi=tr_[2], own=own[0], o_lo=own[1], o_hi=own[2],
                                kept=(tr_[0] - 0.5) / (own[0] - 0.5) if own[0] > 0.5 else float("nan")))
    R3b = pd.DataFrame(R3b)
    print("3b transfer\n", R3b.drop(columns=["key"]).round(3).to_string())

    # ------------------------------------------------------------ 4. pairs
    pairs = []
    for tcp, grp in T.groupby("TCP"):
        cast = [(set(re.split(r"[\s\-]+", r.own.upper())), r.Index) for r in grp.itertuples()]
        for r in grp.itertuples():
            if r.rank != "servant" or r.how != "clause":
                continue
            o = owner_of(str(r.role_line).split(";")[0])
            if not o:
                continue
            key_ = o.split()[-1].upper()
            cands = [i for toks, i in cast if key_ in toks and i != r.Index]
            if len(cands) == 1 and not S[cands[0]]:
                pairs.append((r.Index, cands[0], o))
    PR = pd.DataFrame(pairs, columns=["s", "m", "owner"])
    PR["play"] = pid[PR.s.values]
    PR["gc"] = T.gc.values[PR.s.values]
    PR["m_rank"] = T["rank"].values[PR.m.values]
    n_pairs, n_pair_plays = len(PR), PR.play.nunique()
    R4 = {}
    for key, lab in SPACES:
        s = SC[(key, "service")]
        z = (s - s[R].mean()) / (s[S].mean() - s[R].mean())
        PR[f"d_{key}"] = z[PR.s.values] - z[PR.m.values]
        PR[f"zs_{key}"], PR[f"zm_{key}"] = z[PR.s.values], z[PR.m.values]
        byp = PR.groupby("play")[f"d_{key}"].mean()
        bs = [byp.values[rng.integers(0, len(byp), len(byp))].mean() for _ in range(N_BOOT)]
        # the part of the difference that pairs of different plays share
        Dm = np.zeros((nP, X[key].shape[1]))
        np.add.at(Dm, PR.play.values, (X[key][PR.s.values] - X[key][PR.m.values]).astype(np.float64))
        cnt = np.bincount(PR.play.values, minlength=nP).astype(float)
        has = cnt > 0
        Dm[has] /= cnt[has, None]
        Gd = Dm @ Dm.T

        def common(k, sel=has):
            k = k * sel
            return float((k @ Gd @ k - (k * k * np.diag(Gd)).sum()) / (k.sum() ** 2 - (k * k).sum())
                         / ((k * np.diag(Gd)).sum() / k.sum()))
        cm_ = common(np.ones(nP))
        cb = [common(k) for k in KS[:1000]]
        play_gc = pd.Series(T.gc.values).groupby(pid).first().values
        pc, pt = has & (play_gc == "Comedy"), has & (play_gc == "Tragedy")

        def genre_cos(k):
            kc, kt = k * pc, k * pt
            inner = (kc @ Gd @ kt) / (kc.sum() * kt.sum())
            nc = (kc @ Gd @ kc - (kc * kc * np.diag(Gd)).sum()) / (kc.sum() ** 2 - (kc * kc).sum())
            nt = (kt @ Gd @ kt - (kt * kt * np.diag(Gd)).sum()) / (kt.sum() ** 2 - (kt * kt).sum())
            return float(inner / np.sqrt(nc * nt)) if nc > 0 and nt > 0 else float("nan")
        gcos = genre_cos(np.ones(nP))
        gb = np.array([genre_cos(k) for k in KS[:1000]])
        gb = gb[np.isfinite(gb)]
        R4[key] = dict(space=lab, higher=float((PR[f"d_{key}"] > 0).mean()), plays_higher=float((byp > 0).mean()),
                       mean=float(byp.mean()), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)),
                       common=cm_, c_lo=float(np.percentile(cb, 2.5)), c_hi=float(np.percentile(cb, 97.5)),
                       gcos=gcos, g_lo=float(np.percentile(gb, 2.5)), g_hi=float(np.percentile(gb, 97.5)),
                       n_c=int(pc.sum()), n_t=int(pt.sum()),
                       by_genre={g_: (int((PR.gc == g_).sum()), float(PR[f"d_{key}"][PR.gc == g_].mean()),
                                      float((PR[f"d_{key}"][PR.gc == g_] > 0).mean())) for g_ in ("Comedy", "Tragedy", "Tragicomedy", "History")})
    print(f"4 pairs: {n_pairs} in {n_pair_plays} plays; master's rank {PR.m_rank.fillna('none').value_counts().to_dict()}")
    for key in R4:
        print("  ", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in R4[key].items()})

    # ---------------------------------------------- 5. ladder and controls
    LAD = []
    ORDER = ["servant", "commoner", "gentry", "noble", "royal", "no rank"]
    rk = T["rank"].fillna("no rank").values
    for key, lab in SPACES:
        s = SC[(key, "service")]
        z = (s - s[R].mean()) / (s[S].mean() - s[R].mean())
        for r_ in ORDER:
            a = rk == r_
            byp = pd.Series(z[a]).groupby(pid[a]).mean().values
            bs = []
            pl = [r[a[r]] for r in rows_by_play]
            pl = [r for r in pl if len(r)]
            for _ in range(1000):
                idx = np.concatenate([pl[k] for k in rng.integers(0, len(pl), len(pl))])
                bs.append(z[idx].mean())
            LAD.append(dict(space=lab, key=key, rank=r_, n=int(a.sum()), mean=float(z[a].mean()),
                            lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5))))
    LAD = pd.DataFrame(LAD)
    print("5 ladder\n", LAD.drop(columns=["key"]).round(3).to_string())
    Cn = (T["rank"] == "commoner").values
    lw = np.log(T.n_words.values)
    third = np.full(n, -1)
    third[S | R] = pd.qcut(lw[S | R], 3, labels=False)
    CTRL = []
    for key, lab in SPACES:
        s = SC[(key, "service")]
        sc_ = C.axis_scores(X[key], S, Cn, plays)
        v = boot(sc_, S, Cn, 1000)
        CTRL.append(dict(space=lab, key=key, what="servants against commoners (own axis)", n=(nS, int(Cn.sum())), auc=v[0], lo=v[1], hi=v[2]))
        for k3 in range(3):
            a3 = third == k3
            v = boot(s, S & a3, R & a3, 1000)
            w_ = T.n_words[a3]
            CTRL.append(dict(space=lab, key=key, what=f"parts of {int(w_.min()):,} to {int(w_.max()):,} words",
                             n=(int((S & a3).sum()), int((R & a3).sum())), auc=v[0], lo=v[1], hi=v[2]))
        for gname, gm in (("parts tagged male", (T.gender == "male").values), ("parts tagged female", (T.gender == "female").values)):
            v = boot(s, S & gm, R & gm, 1000)
            CTRL.append(dict(space=lab, key=key, what=gname, n=(int((S & gm).sum()), int((R & gm).sum())), auc=v[0], lo=v[1], hi=v[2]))
    CTRL = pd.DataFrame(CTRL)
    print("5 controls\n", CTRL.drop(columns=["key"]).round(3).to_string())
    print("median words: servants %d, other ranks %d; women among tagged servants %.2f, among tagged other ranks %.2f" % (
        T.n_words[S].median(), T.n_words[R].median(),
        ((T.gender == "female") & S).sum() / ((T.gender != "unknown") & S).sum(),
        ((T.gender == "female") & R).sum() / ((T.gender != "unknown") & R).sum()))

    # ------------------------------ 6. added after the first results (see the header)
    fold_seed = np.random.default_rng(42)
    uniq_plays = np.unique(plays)
    fold_of = dict(zip(uniq_plays, fold_seed.permutation(len(uniq_plays)) % 10))
    fold = np.array([fold_of[p] for p in plays])

    def scores_without(Xk, pos, neg, gpos=None, gneg=None):
        """As common.axis_scores (the same ten groups of plays), with the direction
        gneg -> gpos removed from the axis in each group."""
        out_ = np.full(len(Xk), np.nan)
        for k in range(10):
            tr = fold != k
            d = Xk[tr & pos].mean(0) - Xk[tr & neg].mean(0)
            if gpos is not None:
                g_ = Xk[tr & gpos].mean(0) - Xk[tr & gneg].mean(0)
                d = d - (d @ g_) / (g_ @ g_) * g_
            out_[fold == k] = Xk[fold == k] @ (d / np.linalg.norm(d))
        return out_
    assert np.allclose(scores_without(X["adj"], S, R), SC[("adj", "service")]), "the groups of plays differ from common.axis_scores"
    ADD = {}
    for key, lab in SPACES:
        P_ = PS[key]
        ss, sg = SC[(key, "service")], SC[(key, "genre")]
        a = dict(space=lab,
                 cos_sg=with_ci(lambda k: P_.cosine("S", "R", "C", "T", k)),
                 cos_sp=with_ci(lambda k: P_.cosine("S", "R", "E", "L", k)),
                 cos_gp=with_ci(lambda k: P_.cosine("C", "T", "E", "L", k)),
                 cos_sg_serv=with_ci(lambda k: P_.cosine("S", "R", "SC", "ST", k)),     # genre direction among servants alone
                 cos_sg_high=with_ci(lambda k: P_.cosine("S", "R", "HC", "HT", k)),     # among royal and noble parts alone
                 genre_on_service=boot(ss, Cm, Tr, 1000), service_on_genre=boot(sg, S, R, 1000),
                 service_on_genre_c=boot(sg, S & Cm, R & Cm, 1000), service_on_genre_t=boot(sg, S & Tr, R & Tr, 1000),
                 pairs_nearer_comedy=float((sg[PR.s.values] > sg[PR.m.values]).mean()))
        s_wo = scores_without(X[key], S, R, Cm, Tr)
        g_wo = scores_without(X[key], Cm, Tr, S, R)
        a["service_wo_genre"] = boot(s_wo, S, R, 1000)
        a["pairs_wo_genre"] = float((s_wo[PR.s.values] > s_wo[PR.m.values]).mean())
        a["genre_wo_service"] = boot(g_wo, Cm, Tr, 1000)
        zg = (sg - sg[Tr].mean()) / (sg[Cm].mean() - sg[Tr].mean())
        lg = {}
        for gname, gm in (("Comedy", Cm), ("Tragedy", Tr)):
            for r_ in ORDER:
                a_ = (rk == r_) & gm
                pl = [r[a_[r]] for r in rows_by_play]
                pl = [r for r in pl if len(r)]
                bs = [zg[np.concatenate([pl[k] for k in rng.integers(0, len(pl), len(pl))])].mean() for _ in range(1000)]
                lg[(gname, r_)] = (int(a_.sum()), float(zg[a_].mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
        a["ladder_genre"] = lg
        ADD[key] = a
        print("6 added", lab, {k_: (np.round(v, 3).tolist() if isinstance(v, tuple) else round(v, 3) if isinstance(v, float) else "")
                               for k_, v in a.items() if k_ not in ("space", "ladder_genre")})
        print("   ladder on the genre axis", {k_: tuple(round(x_, 2) for x_ in v) for k_, v in lg.items()})

    # where the servants are among the site's clusters (for the route through the site)
    labc = T.cluster.values.astype(int)
    CL = pd.DataFrame({"serv": np.bincount(labc[S], minlength=25), "other": np.bincount(labc[R], minlength=25),
                       "all": np.bincount(labc, minlength=25)})
    CL["share"] = CL.serv / (CL.serv + CL.other)
    CL["of_serv"], CL["of_other"] = CL.serv / S.sum(), CL.other / R.sum()
    CL["comedy"], CL["tragedy"] = np.bincount(labc[Cm], minlength=25), np.bincount(labc[Tr], minlength=25)
    print("6 clusters: fewest comedy parts", int(CL.comedy.min()), "fewest tragedy parts", int(CL.tragedy.min()),
          "| lowest share of comedy", round(float((CL.comedy / CL["all"]).min()), 3), "of tragedy", round(float((CL.tragedy / CL["all"]).min()), 3))

    out = PR.assign(servant=T.character_id.values[PR.s.values], master=T.character_id.values[PR.m.values],
                    title=T.title.values[PR.s.values], genre_class=PR.gc,
                    line=T.role_line.values[PR.s.values])[
        ["servant", "master", "owner", "title", "genre_class", "m_rank", "zs_raw", "zm_raw", "d_raw", "zs_adj", "zm_adj", "d_adj", "line"]]
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(3).to_csv(C.OUT_DIR / "rq28_service_pairs.csv", index=False)

    # ------------------------------------------------------------------ page
    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ").lower() in docs_text(cid).lower(), f"quotation not in corpus text: {cid}"
        return text
    q_lance = quote("A11954.2::LANCE", "I think Crab my dog, be the sourest natured dog that lives: my mother weeping: my father "
                    "wailing: my sister crying: our maid howling: our cat wringing her hands, and all our house in a great "
                    "perplexity, yet did not this cruel-hearted cur shed one tear")
    q_prot = quote("A11954.2::PROTEUS", "Thou Julia thou hast metamorphis'd me: / Made me neglect my studies, lose my time; / "
                   "War with good counsel; set the world at nought")
    q_wag = quote("A07009::WAGNER", "I think my master means to die shortly, / For he hath given to me all his goods")
    q_faust = quote("A07009::FAUSTUS", "Was this the face that launched a thousand ships? / And burned the topless towers of Ilium?")
    q_emil = quote("A11954.34::EMILIA", "It's not a year or two shows us a man: / They are all but stomachs, and we all but food, / "
                   "They eat us hungerly, and when they are full / They belch us.")
    q_desd = quote("A11954.34::DESDEMONA", "My heart's subdued / Even to the very quality of my lord; / I saw Othello's visage in his mind")
    q_meph = quote("A07009::MEPHISTOPHELES", "Why this is hell, nor am I out of it")

    pct = lambda v, d=0: f"{v * 100:.{d}f}%"
    iv = lambda lo, hi, d=2: f"{num(lo, d)} to {num(hi, d)}"
    vi = lambda v, lo, hi, d=2: f"{num(v, d)} ({iv(lo, hi, d)})"
    row_of = {c: i for i, c in enumerate(T.character_id.values)}
    Z = {}
    for key, _ in SPACES:
        s_ = SC[(key, "service")]
        Z[key] = (s_ - s_[R].mean()) / (s_[S].mean() - s_[R].mean())

    # the pairs shown in part 5 (chosen by hand after the results)
    EX = [("A11954.2::LANCE", "A11954.2::PROTEUS"), ("A11954.2::SPEED", "A11954.2::VALENTINE"), ("A07009::WAGNER", "A07009::FAUSTUS"),
          ("A11954.10::ADAM", "A11954.10::ORLANDO"), ("A11954.13::MARIA", "A11954.13::OLIVIA"), ("A11954.2::LUCETTA", "A11954.2::JULIA"),
          ("A11954.30::LUCIUS", "A11954.30::BRUTUS"), ("A11954.36::PISANIO", "A11954.36::POSTHUMUS"),
          ("A11954.13::MALVOLIO", "A11954.13::OLIVIA"), ("A11978::OSWALD", "A11978::GONERIL"), ("A68727::LANCELOT", "A68727::SHYLOCK"),
          ("A12016::TRANIO", "A12016::LUCENTIO"), ("A11954.1::ARIEL", "A11954.1::PROSPERO"), ("A14872::CARIOLA", "A14872::DUCHESS"),
          ("A04632.6::MOSCA", "A04632.6::VOLPONE"), ("A14875::ZANCHE", "A14875::VITTORIA"), ("A14872::ANTONIO", "A14872::DUCHESS"),
          ("A07009::MEPHISTOPHELES", "A07009::LUCIFER")]
    EX_NOLINE = [("A11954.34::EMILIA", "A11954.34::DESDEMONA"), ("A11954.28::NURSE", "A11954.28::JULIET")]
    pair_set = set(zip(T.character_id.values[PR.s.values], T.character_id.values[PR.m.values]))
    assert all(p_ in pair_set for p_ in EX) and not any(p_ in pair_set for p_ in EX_NOLINE)
    assert all(pd.isna(T.role_line[row_of[c]]) for p_ in EX_NOLINE for c in p_), "these parts should have no catalogue line"

    def ex_row(sv, ms, note=""):
        i, j = row_of[sv], row_of[ms]
        mlink = f"<a href='../characters/{C.s7.slugify(ms)}.html'>{C.short(t, ms)}</a>"
        return (Z["raw"][i] - Z["raw"][j],
                (C.who(t, sv), mlink, sgn(Z["raw"][i]), sgn(Z["raw"][j]), sgn(Z["raw"][i] - Z["raw"][j]),
                 sgn(Z["adj"][i] - Z["adj"][j]), note))
    ex_rows = [r_ for _, r_ in sorted([ex_row(a_, b_) for a_, b_ in EX] +
                                      [ex_row(a_, b_, "no catalogue line; not one of the pairs") for a_, b_ in EX_NOLINE],
                                      key=lambda x_: -x_[0])]

    r1 = {(r.key, r.contrast): r for r in R1.itertuples()}
    r2 = {(r.key, r.contrast): r for r in R2.itertuples()}
    sep_rows = []
    for key, lab in SPACES:
        for cname, la, lb, A_, B_ in CONTRASTS:
            a, b = r1[(key, cname)], r2[(key, cname)]
            sep_rows.append((lab.capitalize(), f"<b>{cname}</b>: {la} against {lb}", f"{a.na:,} / {a.nb:,}", vi(a.auc, a.lo, a.hi),
                             vi(a.eq, a.eq_lo, a.eq_hi), vi(b.effect, b.lo, b.hi, 3 if b.effect > 0.01 else 4)))
    fig_sep = C.interval_svg([f"{lab.capitalize()} space: {c[0]}" for key, lab in SPACES for c in CONTRASTS],
                             [r1[(key, c[0])].eq for key, _ in SPACES for c in CONTRASTS],
                             [r1[(key, c[0])].eq_lo for key, _ in SPACES for c in CONTRASTS],
                             [r1[(key, c[0])].eq_hi for key, _ in SPACES for c in CONTRASTS],
                             fmt="{:.2f}", ref=0.5, ref_label="no better than chance (0.5)", marks={0, 3}, left=210)

    r3a = {(r.key, r.direction, r.between): r for r in R3a.itertuples()}

    def cos_cell(key, what, between):
        r = r3a[(key, what, between)]
        mark = "" if r.defined > 0.999 else " &dagger;"
        return vi(r.cos, r.lo, r.hi) + mark
    cos_rows = [(what.capitalize(), between, cos_cell("raw", what, between), cos_cell("adj", what, between))
                for what, between, *_ in COS]
    tr_rows = [(f"<b>{r.contrast}</b>", r.built, r.used, f"{r.n[0]:,} / {r.n[1]:,}", vi(r.transfer, r.t_lo, r.t_hi),
                vi(r.own, r.o_lo, r.o_hi), num(r.kept)) for r in R3b[R3b.key == "raw"].itertuples()]
    tr_adj = R3b[(R3b.key == "adj") & (R3b.contrast == "service")]
    tr_adj_weak = R3b[(R3b.key == "adj") & (R3b.contrast != "service")]
    tr_raw_s = R3b[(R3b.key == "raw") & (R3b.contrast == "service")]

    p_raw, p_adj = R4["raw"], R4["adj"]
    pg_rows = [(g_, p_raw["by_genre"][g_][0], sgn(p_raw["by_genre"][g_][1]), pct(p_raw["by_genre"][g_][2]),
                sgn(p_adj["by_genre"][g_][1]), pct(p_adj["by_genre"][g_][2])) for g_ in ("Comedy", "Tragedy", "Tragicomedy", "History")]
    fig_pairs = C.hist_svg(PR.d_raw.values, marks=[(0.0, "no difference"), (float(PR.d_raw.mean()), f"mean of the pairs {PR.d_raw.mean():.2f}")],
                           bins=40, left_label="the master scores higher", right_label="the servant scores higher")

    lad = {(r.key, r.rank): r for r in LAD.itertuples()}
    RANK_NAME = {"servant": "Servants", "commoner": "Commoners", "gentry": "Gentry", "noble": "Nobles", "royal": "Royal persons",
                 "no rank": "No rank in the catalogue line"}
    lad_rows = [(RANK_NAME[r_], f"{lad[('raw', r_)].n:,}", vi(lad[("raw", r_)].mean, lad[("raw", r_)].lo, lad[("raw", r_)].hi),
                 vi(lad[("adj", r_)].mean, lad[("adj", r_)].lo, lad[("adj", r_)].hi)) for r_ in ORDER]
    fig_lad = {key: C.interval_svg([RANK_NAME[r_] for r_ in ORDER], [lad[(key, r_)].mean for r_ in ORDER],
                                   [lad[(key, r_)].lo for r_ in ORDER], [lad[(key, r_)].hi for r_ in ORDER], fmt="{:.2f}",
                                   ref=0.0, ref_label="average part of the other ranks (0)", marks={0}, left=190)
               for key, _ in SPACES}
    ct = {(r.key, r.what): r for r in CTRL.itertuples()}
    ctrl_rows = [(w_.capitalize() if not w_.startswith("parts of") else "Service axis, " + w_, f"{ct[('raw', w_)].n[0]:,} / {ct[('raw', w_)].n[1]:,}",
                  vi(ct[("raw", w_)].auc, ct[("raw", w_)].lo, ct[("raw", w_)].hi), vi(ct[("adj", w_)].auc, ct[("adj", w_)].lo, ct[("adj", w_)].hi))
                 for w_ in CTRL[CTRL.key == "raw"].what]
    ctrl_rows = [(("Service axis, " + a_[0].lower()) if a_[0].startswith("Parts tagged") else a_[0],) + a_[1:] for a_ in ctrl_rows]

    A_raw, A_adj = ADD["raw"], ADD["adj"]
    cc = lambda v: vi(*v[:3]) + ("" if v[3] > 0.999 else " &dagger;")
    add_rows = [
        ("Agreement of the service direction and the genre direction (1 is the same direction, 0 is a right angle)",
         cc(A_raw["cos_sg"]), cc(A_adj["cos_sg"])),
        ("The same, with the genre direction taken among servants alone", cc(A_raw["cos_sg_serv"]), cc(A_adj["cos_sg_serv"])),
        ("The same, with the genre direction taken among royal and noble parts alone", cc(A_raw["cos_sg_high"]), cc(A_adj["cos_sg_high"])),
        ("A comedy part scores higher than a tragedy part on the <b>service</b> axis", vi(*A_raw["genre_on_service"]), vi(*A_adj["genre_on_service"])),
        ("A servant's part scores nearer comedy than a part of another rank on the <b>genre</b> axis",
         vi(*A_raw["service_on_genre"]), vi(*A_adj["service_on_genre"])),
        ("The same, inside comedies", vi(*A_raw["service_on_genre_c"]), vi(*A_adj["service_on_genre_c"])),
        ("The same, inside tragedies", vi(*A_raw["service_on_genre_t"]), vi(*A_adj["service_on_genre_t"])),
        (f"Pairs in which the servant stands nearer comedy than the master, of {n_pairs}",
         pct(A_raw["pairs_nearer_comedy"]), pct(A_adj["pairs_nearer_comedy"])),
        ("Service axis with the genre direction removed: servants against other ranks", vi(*A_raw["service_wo_genre"]), vi(*A_adj["service_wo_genre"])),
        (f"The same axis: pairs in which the servant scores higher than the master, of {n_pairs}",
         pct(A_raw["pairs_wo_genre"]), pct(A_adj["pairs_wo_genre"])),
        ("Genre axis with the service direction removed: comedy against tragedy", vi(*A_raw["genre_wo_service"]), vi(*A_adj["genre_wo_service"])),
        ("Agreement of the service direction and the period direction (toward the earlier plays)",
         cc(A_raw["cos_sp"]), cc(A_adj["cos_sp"])),
    ]
    lg = A_raw["ladder_genre"]
    lg_rows = [(RANK_NAME[r_], f"{lg[('Comedy', r_)][0]:,}", vi(*lg[("Comedy", r_)][1:]), f"{lg[('Tragedy', r_)][0]:,}", vi(*lg[("Tragedy", r_)][1:]))
               for r_ in ORDER]

    cl_top = CL.sort_values("serv", ascending=False)
    cl_rows = [(clink(names, int(k)), int(r.serv), int(r.other), pct(r.share), pct(r.of_serv, 1), pct(r.of_other, 1))
               for k, r in cl_top.head(6).iterrows()]
    cl_low = [int(k) for k in CL.sort_values("serv").index[:3]]
    top5_share = float(cl_top.of_serv.head(5).sum())
    n_other = {r_: int((T["rank"] == r_).sum()) for r_ in ("royal", "noble", "gentry", "commoner")}
    n_norank = int(T["rank"].isna().sum())
    servants_by_genre = {g_: float(S[(T.gc == g_).values & (S | R)].mean()) for g_ in ("Comedy", "Tragedy", "Tragicomedy", "History")}
    med_s, med_r = int(T.n_words[S].median()), int(T.n_words[R].median())
    tagged = (T.gender != "unknown").values
    fem_s = float(((T.gender == "female").values & S).sum() / (tagged & S).sum())
    fem_r = float(((T.gender == "female").values & R).sum() / (tagged & R).sum())
    eqv = lambda key, c: r1[(key, c)].eq
    kept_raw = (float(tr_raw_s.kept.min()), float(tr_raw_s.kept.max()))
    kept_adj = (float(tr_adj.kept.min()), float(tr_adj.kept.max()))

    # the wording below is written for these outcomes
    assert r1[("raw", "genre")].eq_lo > r1[("raw", "service")].eq_hi, "wording: genre above service, unadjusted"
    assert abs(eqv("raw", "service") - eqv("raw", "period")) < 0.02, "wording: service and period alike, unadjusted"
    assert r2[("raw", "genre")].lo > r2[("raw", "service")].hi and r2[("raw", "service")].effect > r2[("raw", "period")].effect, "wording: distance"
    assert r1[("adj", "service")].eq_lo > max(r1[("adj", "genre")].eq_hi, r1[("adj", "period")].eq_hi), "wording: service first, play-adjusted"
    assert r1[("adj", "service")].eq > r1[("raw", "service")].eq, "wording: service clearer after the adjustment"
    for key in ("raw", "adj"):
        assert all(r3a[(key, "service direction", b_)].lo > 0.6 for b_ in ("comedies and tragedies", "early and late plays")), "wording: service direction"
        assert R4[key]["higher"] > 0.85 and R4[key]["lo"] > 0.7 and R4[key]["g_lo"] > 0.7, "wording: pairs"
        m_ = [lad[(key, r_)].mean for r_ in ("servant", "commoner", "gentry", "noble", "royal")]
        assert all(a_ > b_ for a_, b_ in zip(m_, m_[1:])), "wording: ladder"
        assert all(r.lo > 0.7 for r in CTRL[CTRL.key == key].itertuples()), "wording: controls"
    assert all(r3a[("raw", "genre direction", b_)].cos > 0.9 for b_ in ("servants and other ranks", "early and late plays")), "wording: genre direction"
    assert max(r3a[("raw", "period direction", b_)].cos for b_ in ("servants and other ranks", "comedies and tragedies")) < \
        min(r3a[("raw", "service direction", b_)].cos for b_ in ("comedies and tragedies", "early and late plays")), "wording: period direction least stable"
    assert 0.8 < kept_raw[0] and kept_raw[1] < 1.15 and 0.9 < kept_adj[0] and kept_adj[1] < 1.05, "wording: transfer"
    assert tr_adj_weak.own.max() < 0.63 and tr_adj_weak[tr_adj_weak.built.isin(["servants", "other ranks"])].transfer.max() < 0.52, "wording: weak axes"
    assert A_raw["cos_sg"][1] > 0.6 and A_adj["cos_sg"][1] > 0.4, "wording: the two directions lean the same way"
    assert A_raw["genre_on_service"][1] > 0.78 and A_raw["service_wo_genre"][1] > 0.7 and A_raw["pairs_wo_genre"] > 0.85, "wording: added checks"
    assert A_raw["genre_wo_service"][1] > 0.8 and A_raw["cos_sp"][2] < 0, "wording: added checks, genre and period"
    assert 0.4 < lg[("Tragedy", "servant")][1] < 0.7 and 0.4 < lg[("Comedy", "royal")][1] < 0.7, "wording: halfway"
    assert CHECK["hidden"] == 0
    ex_d = sorted(Z["raw"][row_of[a_]] - Z["raw"][row_of[b_]] for a_, b_ in EX + EX_NOLINE)
    assert ex_d[3] < 0 < ex_d[4], "wording: four pairs at the foot of the table"
    foot = {a_ for a_, b_ in EX if Z["raw"][row_of[a_]] < Z["raw"][row_of[b_]]}
    assert foot == {"A04632.6::MOSCA", "A14875::ZANCHE", "A14872::ANTONIO", "A07009::MEPHISTOPHELES"}, foot
    assert abs(Z["raw"][row_of["A04632.6::MOSCA"]] - Z["raw"][row_of["A04632.6::VOLPONE"]]) < 0.2 and \
        Z["raw"][row_of["A04632.6::VOLPONE"]] > 0.6, "wording: Mosca and Volpone"
    assert all(abs(Z["raw"][row_of[c]]) < 0.4 for c in ("A14875::ZANCHE", "A14872::ANTONIO", "A07009::MEPHISTOPHELES")), "wording: near the other ranks"
    d_emil = float(Z["raw"][row_of["A11954.34::EMILIA"]] - Z["raw"][row_of["A11954.34::DESDEMONA"]])
    assert abs(d_emil - p_raw["mean"]) < 0.2, "wording: Emilia and Desdemona"
    own_early = float(tr_raw_s[tr_raw_s.used == "early plays"].own.iloc[0])
    own_late = float(tr_raw_s[tr_raw_s.used == "late plays"].own.iloc[0])
    assert abs(own_early - own_late) < 0.05, "wording: as clear early as late"
    assert A_raw["cos_sg_serv"][1] > 0.4 and A_raw["cos_sg_high"][1] > 0.4, "wording: not the mix of ranks"
    assert abs(A_raw["cos_sg_serv"][0] - A_raw["cos_sg"][0]) < 0.1 and abs(A_raw["cos_sg_high"][0] - A_raw["cos_sg"][0]) < 0.1
    assert CL.comedy.min() >= 20 and CL.tragedy.min() >= 20, "wording: the Map"

    assert (nS, int(R.sum()), Y1, Y2, int(E.sum()), T.TCP[E].nunique(), int(L.sum()), T.TCP[L].nunique(), n_pairs, n_pair_plays) == \
        (429, 2235, 1601, 1615, 2242, 157, 1887, 156, 284, 167)
    assert (pct(eqv("raw", "genre")), pct(eqv("raw", "service")), pct(eqv("raw", "period"))) == ("88%", "77%", "75%")
    assert (pct(eqv("adj", "service")), pct(eqv("adj", "genre")), pct(eqv("adj", "period"))) == ("80%", "55%", "54%")
    assert (pct(p_raw["higher"]), n_pairs) == ("89%", 284)        # the summary on the index of the case studies says so
    import json
    in_corr = T.TCP.isin(list(json.loads(C.RECORDS.read_text(encoding="utf-8"))["corrections"])).values
    new_serv = T[S & in_corr]
    # read by hand on 8 December 2026 (this page's own rule; the rule of RQ4 gives other tags for six of these parts)
    assert set(new_serv.character_id) == {
        "A04633.2::AMBLER", "A04633.3::BROKER", "A72473.19::GENTLEMAN", "A72473.22::TRYGUST", "A72473.22::KEEP",
        "A72473.22::PLEASANCE", "A72473.22::NEEDLE", "A72473.23::PUPPY", "A72473.23::POL-MARTEN", "A72473.23::WISPE"}
    assert int((R & in_corr).sum()) == 44
    assert all(T["rank"][T.character_id == c].isna().all() for c in ("A04633.2::SATAN", "A72473.11::SLUG", "A72473.23::HILTS"))
    NOTE = (f"The rule tags {nS} parts as servants, where it tagged 419, and {int(R.sum()):,} parts of the other ranks "
            f"(2,191). More plays have a date, so the early third of the plays now runs up to {Y1} ({int(E.sum()):,} "
            f"parts in {T.TCP[E].nunique()} plays), where it ran up to 1600 (2,111 parts in 149 plays), and the late "
            f"third has {int(L.sum()):,} parts in {T.TCP[L].nunique()} plays (1,841 in 150). {n_pairs} servants have a "
            f"master who speaks in the same play (280), and {pct(p_raw['higher'])} of them score higher on the axis than "
            f"the master (88%; to one decimal {pct(p_raw['higher'], 1)} against 88.2%). In the unadjusted space the period axis is right "
            f"{pct(eqv('raw', 'period'))} of the time, where it was right 77%, and the genre and service axes print as "
            f"before; in the play-adjusted space the three figures are {pct(eqv('adj', 'service'))}, "
            f"{pct(eqv('adj', 'genre'))} and {pct(eqv('adj', 'period'))} (81%, 56% and 53%). The 54 rank tags that "
            "this page's rule gives in the corrected texts were read. Of the 10 servant tags none is wrong and one is "
            f"doubtful ({C.who(t, 'A72473.22::PLEASANCE')}, who is thought to be a waiting-woman and is an heiress). Of "
            "the 44 tags of other ranks 9 are wrong (in 6 the rule takes a title in a possessive or a nickname for the "
            "part's own; in 3 the scanned role list runs on into the next line) and 8 are doubtful. They are left as "
            "the rule gives them. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> No. Genre is the larger difference, and the two are not
separate. In the unadjusted space, with {nS} parts on each side, a direction tells a comedy
part from a tragedy part {pct(eqv('raw', 'genre'))} of the time, a servant's part from a part of
another rank {pct(eqv('raw', 'service'))}, and a part of an early play from a part of a late play
{pct(eqv('raw', 'period'))}. Service is a corpus-wide axis all the same. The direction from
other ranks to servants is nearly the same in comedies and tragedies and in early and late
plays, and an axis built in one of these groups works in the other. Of {n_pairs} servants
whose master speaks in the same play, {pct(p_raw['higher'])} score higher on the axis than
the master. The axis is a ladder of rank: servants, commoners, gentry, nobles, royal persons.
In the play-adjusted space, in which the site's clusters and Map are drawn, service is by far
the strongest of the three ({pct(eqv('adj', 'service'))} against {pct(eqv('adj', 'genre'))} and
{pct(eqv('adj', 'period'))}), because that space takes out what the parts of one play share, and
genre and date belong to the whole play. A check added afterwards finds that the service
direction and the genre direction lean the same way: on the genre axis a servant in a tragedy
stands about halfway between the average tragedy part and the average comedy part.</div>
{C.records_note(NOTE)}

<h2>1. Question and claim</h2>
<p><b>RQ28 (status OPEN):</b> "Do service relations structure the space more than genre does?
Masters vs servants as a corpus-wide axis: do rank/service registers crosscut genre and period
more strongly than either?"</p>
<p><b>Claims tested.</b> (a) There is a corpus-wide axis of service. Counts for it: a direction
in the space that tells servants' parts from parts of other ranks well above chance.
(b) Service structures the space more than genre does. Counts for it: the service axis tells
its two groups apart better than the genre axis tells its two groups, with equal numbers of
parts, in the unadjusted space. (c) Service crosscuts genre and period. Counts for it: the same
service direction in comedies and in tragedies, and in early and in late plays; an axis built
in one of these groups that works in the other; and a servant who scores higher than the
master of the same play. For "more strongly than either", the genre direction and the period
direction are put to the same tests.</p>
<p class="muted">What had been seen before the tests were fixed.
<a href="rq04-organizing-axes.html">RQ4</a>: in the play-adjusted space the ten nearest
neighbours of a part share its rank more often than its genre or its decade.
<a href="rq29-disguised-heroines.html">RQ29</a>: a service axis built with the rank rule of RQ4
tells a servant's part from a part of another rank 77% of the time in the play-adjusted space.
<a href="rq21-genre-from-cast.html">RQ21</a>: genre can be read from the language of a whole
play 77% of the time and from its cast 55% of the time.
<a href="rq27-female-roles.html">RQ27</a>: a small group looks narrower than it is in the
site's clusters, so each measure here is independent of the size of the groups or is taken at
equal numbers. Nothing had been computed for service in the unadjusted space. The five tests of
part 4 were fixed in the script before any of them was run. The last section of part 4 was
added after their results and is marked.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Cluster pages.</b> No cluster is a cluster of servants. The five clusters with the most
servants' parts hold {pct(top5_share)} of them (table below). Three clusters have almost none:
{clink(names, cl_low[0])}, {clink(names, cl_low[1])} and {clink(names, cl_low[2])}.</li>
<li><b>Character pages.</b> The pages of a servant and of the master show the cluster of each
and the whole speech of the part: {C.who(t, 'A11954.2::SPEED')} is in
{C.clus(t, names, 'A11954.2::SPEED')}; {C.who(t, 'A11954.2::VALENTINE', year=False)} is in
{C.clus(t, names, 'A11954.2::VALENTINE')}.</li>
<li><b>Map.</b> The Map is drawn in the play-adjusted space. In the genre menu, Comedy and
then Tragedy each light up points in every cluster (the cluster with the fewest has
{int(CL.comedy.min())} comedy parts, and the cluster with the fewest has
{int(CL.tragedy.min())} tragedy parts). Part 4 gives the reason.</li>
<li>The site has no field for rank. The tags come from the catalogue's description of each
character. The servants with a master in the same play, and the positions of both on the
service axis: <a href="rq28_service_pairs.csv">rq28_service_pairs.csv</a>.</li>
</ol>
{table(["Cluster", "Servants' parts", "Parts of other ranks", "Servants' share of the parts with a rank", "Of all servants' parts", "Of all parts of other ranks"], cl_rows, num=(1, 2, 3, 4, 5))}
<p class="muted">The six clusters that hold the most servants' parts. Among all parts with a
rank, {pct(nS / (nS + int(R.sum())))} are servants'. Cluster names do not describe every member
of a cluster. A small group that differs from the rest fills few of the site's clusters
whether or not its range is small (<a href="rq27-female-roles.html">RQ27</a>).</p>

<h2>3. Case selection rule</h2>
<p>All {n:,} clustered characters. <b>Servants.</b> A part is a servant's if its own line in
the Wiggins catalogue names it by a servant word (SERVANT, PAGE, NURSE and the like), or has a
servant word in its first clause: servant, servingman, page, maid, waiting-woman, steward,
butler, groom, lackey, attendant, nurse, apprentice, usher, slave, cook, porter and a few
others. A phrase with "later", "formerly", "poses as", "disguised" or a like word does not
count, so a lord who poses as a page is not a servant here. The rule tags {nS} parts
({int((T.how == 'head').sum())} by the name of the part). <b>Other ranks</b> are royal
({n_other['royal']}), noble ({n_other['noble']}), gentry ({n_other['gentry']}) and commoner
({n_other['commoner']}), by the words of <a href="rq04-organizing-axes.html">RQ4</a>:
{int(R.sum()):,} parts. The other {n_norank:,} parts have no rank: the line has no word that
settles it, or the speaker could not be joined to a line.</p>
<p><b>Check of the rule by hand,</b> made before any test was run. A random sample of
{CHECK['n']} servants was read: {CHECK['wrong']} tags were wrong (a line joined to the wrong
speaker, a lord who poses as a servant, two lords described as attendants), and
{CHECK['wide']} are servants only in a wide sense (a devil, a spirit and a court doctor whom
the catalogue calls servants). A random sample of {CHECK['n']} parts of other ranks was read:
none is a household servant; {CHECK['hidden_wide']} attend on someone in a wider sense (two
ladies in attendance, a secretary, a factor, a retainer); about {CHECK['subrank']} are placed
in the wrong one of the four other ranks. The rule of RQ4, which read the whole line, had about
one servant tag in six wrong, and it is not used here.</p>
<p><b>Master of a servant.</b> The owner named in the servant's first clause ("Olivia's
steward", "servant of Atreus"), when that name belongs to exactly one other clustered part of
the play and that part is not a servant: {n_pairs} pairs in {n_pair_plays} plays.</p>
<p><b>The three contrasts.</b> <i>Service</i>: servants against parts of other ranks.
<i>Genre</i>: comedy ({int(Cm.sum()):,} parts) against tragedy ({int(Tr.sum()):,}), by the genre
classes of <a href="rq21-genre-from-cast.html">RQ21</a>. <i>Period</i>: plays first performed
up to {Y1} ({int(E.sum()):,} parts in {T.TCP[E].nunique()} plays) against plays of {Y2} and
later ({int(L.sum()):,} parts in {T.TCP[L].nunique()} plays), the first and the last third of
the dated plays.</p>
<p><b>The two spaces.</b> The <i>unadjusted</i> space is the embedding of each part as it
comes from the model. The <i>play-adjusted</i> space is the one the site uses: each part is
measured from the average of the other parts of its play, and three directions that follow
part length are removed.</p>
<p><b>Measures.</b> <i>Axis</i>: the direction from the average of one group to the average of
the other, with each part scored on an axis built without its own play. Its <i>quality</i> is
the share of pairs, one part from each group, that it puts in the right order (0.5 is chance,
1 is perfect). <i>Distance</i>: the squared distance between the two group averages, as a
share of the spread of the parts around their own group average; every product in it is taken
between parts of different plays, and it does not depend on the size of the groups.
<i>Agreement</i> of two directions: 1 when they are the same direction, 0 when they are at a
right angle; it is estimated from parts of different plays, so that noise does not pull it
toward 0, and an estimate can pass 1 a little by chance. Intervals are 95% intervals from
resampling plays.</p>

<h2>4. Results {tag('new')}</h2>
<h3>Which difference is the largest</h3>
{table(["Space", "Contrast", "Parts", "Axis quality, all parts", f"Axis quality, {nS} parts on each side", "Distance"], sep_rows, num=(2, 3, 4, 5))}
<p class="muted">Tests 1 and 2. Axis quality with all parts: 95% interval from resampling
plays. With {nS} parts on each side: mean of {N_DRAWS} draws, with the lowest and the highest
draw.</p>
<div class="fig">{fig_sep}</div>
<p class="muted">Axis quality with {nS} parts on each side: mean and range of {N_DRAWS}
draws.</p>
<p><b>Unadjusted space.</b> Genre is the largest of the three differences. With equal numbers
the genre axis is right {pct(eqv('raw', 'genre'))} of the time, the service axis
{pct(eqv('raw', 'service'))} and the period axis {pct(eqv('raw', 'period'))}; the lowest draw
for genre ({num(r1[('raw', 'genre')].eq_lo)}) is above the highest for service
({num(r1[('raw', 'service')].eq_hi)}). The distance measure gives the same order:
{num(r2[('raw', 'genre')].effect, 3)} for genre, {num(r2[('raw', 'service')].effect, 3)} for
service, {num(r2[('raw', 'period')].effect, 3)} for period. By the rule fixed in the script,
service does not structure the space more than genre does. It structures it about as much as
the date of the play does.</p>
<p><b>Play-adjusted space.</b> The order is the reverse: service
{pct(eqv('adj', 'service'))}, genre {pct(eqv('adj', 'genre'))}, period
{pct(eqv('adj', 'period'))}. This follows from how the space is made. Each part is measured
from the average of the other parts of its play. Genre and date belong to the whole play, so
most of what they add to a part is in that average and is taken away with it. Service is a
difference between the parts of one play. The adjustment leaves it, and makes it a little
clearer ({pct(eqv('raw', 'service'))} becomes {pct(eqv('adj', 'service'))}), because
differences between plays no longer blur it. The site's clusters and its Map are drawn in this
space. They show rank and function more than genre for that reason, and they should not be
read as evidence that genre matters little.</p>

<h3>The same direction in every genre and period</h3>
{table(["Direction", "Compared between", "Agreement, unadjusted", "Agreement, play-adjusted"], cos_rows, num=(2, 3))}
<p class="muted">Test 3a. &dagger; The direction is too short to be estimated in some
resamples of the plays.</p>
<p>The direction from other ranks to servants is nearly the same direction in comedies as in
tragedies, and in early plays as in late plays, in both spaces. In the unadjusted space the
genre direction holds at least as well: it is the same among servants as among other ranks, and
the same early and late. The period direction holds least well. In the play-adjusted space the
genre and period directions are too short to compare.</p>
{table(["Contrast", "Axis built in", "Used in", "Parts of the two sides there", "Quality of the borrowed axis", "Quality of the group's own axis", "Share kept"], tr_rows, num=(3, 4, 5, 6))}
<p class="muted">Test 3b, unadjusted space. Share kept: the borrowed axis's distance above 0.5,
as a share of that of the group's own axis.</p>
<p>A service axis built in comedies alone tells servants from other ranks in tragedies, and the
reverse; the same holds between early and late plays. The borrowed axis keeps between
{pct(kept_raw[0])} and {pct(kept_raw[1])} of what the group's own axis achieves; it can pass
100% where the group's own axis rests on few parts. In the play-adjusted space it keeps between
{pct(kept_adj[0])} and {pct(kept_adj[1])}. The genre axis also carries over, between servants
and other ranks and between early and late plays. In the
play-adjusted space the genre and period axes are weak in every group (quality at most
{num(float(tr_adj_weak.own.max()))}) and do not carry over from servants to other ranks or
back.</p>

<h3>Servants and their own masters</h3>
<p>{n_pairs} servants have a master who speaks in the same play and is not a servant
({n_pair_plays} plays). In the unadjusted space the servant scores higher on the service axis
than the master in {pct(p_raw['higher'], 1)} of the pairs; in {pct(p_raw['plays_higher'], 1)}
of the plays the mean difference is above zero. On a scale where 0 is the average part of the
other ranks and 1 the average servant's part, the mean difference is {num(p_raw['mean'])}
({iv(p_raw['lo'], p_raw['hi'])}), with each play counted once. In the play-adjusted space the
figures are
{pct(p_adj['higher'], 1)}, {pct(p_adj['plays_higher'], 1)} and {num(p_adj['mean'])}
({iv(p_adj['lo'], p_adj['hi'])}).</p>
<div class="fig">{fig_pairs}</div>
<p class="muted">The {n_pairs} pairs by the difference between the servant's and the master's
position on the service axis, unadjusted space. The mean marked here counts each pair once; the
mean in the text counts each play once.</p>
{table(["Genre class", "Pairs", "Mean difference, unadjusted", "Servant higher", "Mean difference, play-adjusted", "Servant higher"], pg_rows, num=(1, 2, 3, 4, 5))}
<p>The service axis is one direction. The whole difference between a servant's vector and the
master's has many directions, and most of it is particular to the pair:
{pct(p_raw['common'], 1)} of its squared length ({pct(p_raw['c_lo'], 1)} to
{pct(p_raw['c_hi'], 1)}) is common to pairs of different plays in the unadjusted space, and
{pct(p_adj['common'], 1)} in the play-adjusted space. That common part is the same in comedies
and in tragedies: the agreement between the mean difference of the {p_raw['n_c']} comedies and
of the {p_raw['n_t']} tragedies with a pair is {vi(p_raw['gcos'], p_raw['g_lo'], p_raw['g_hi'])}
(play-adjusted {vi(p_adj['gcos'], p_adj['g_lo'], p_adj['g_hi'])}).</p>

<h3>A ladder of rank</h3>
{table(["Rank", "Parts", "Mean position on the service axis, unadjusted", "Play-adjusted"], lad_rows, num=(1, 2, 3))}
<div class="fig">{fig_lad['raw']}</div>
<p class="muted">Mean position of each rank on the service axis in the unadjusted space, with
95% intervals. 0 is the average part of the other ranks taken together, 1 the average servant's
part.</p>
<p>The axis was built from two groups only, servants and all other ranks together. The four
other ranks still fall on it in the order of rank, in both spaces: commoners nearest the
servants, royal persons furthest. It is an axis of rank, and service is its lower end. Parts
with no rank in the catalogue line stand near the middle.</p>
{table(["Control", "Parts", "Axis quality, unadjusted", "Play-adjusted"], ctrl_rows, num=(1, 2, 3))}
<p class="muted">Test 5. The first row uses an axis built from servants and commoners alone.
The other rows use the service axis inside one third of part length, or among the parts of one
gender (tags of <a href="rq27-female-roles.html">RQ27</a>).</p>
<p>Servants are told from commoners alone about as well as from all other ranks, so the axis is
not only a contrast of high and low birth. It is not an effect of length (a servant's part has
a median of {med_s} words, a part of another rank {med_r:,}) or of gender (women's parts are
{pct(fem_s)} of the tagged servants and {pct(fem_r)} of the tagged parts of other ranks): it
holds inside each third of length and within each gender.</p>

<h3>The service direction and the genre direction {tag('new')}</h3>
<p class="muted">Added after the first results; not fixed in advance.</p>
<p>The five tests treat service and genre as two axes. They are not at a right angle.</p>
{table(["Check", "Unadjusted", "Play-adjusted"], add_rows, num=(1, 2))}
<p class="muted">&dagger; The direction is too short to be estimated in some resamples of the
plays. In the play-adjusted space little of the genre direction is left, and inside one rank it
cannot be estimated.</p>
<p>In the unadjusted space the agreement between the two directions is
{num(A_raw['cos_sg'][0])}. A servant's part differs from a part of another rank in much the same
way as a comedy part differs from a tragedy part. The service axis, built with no knowledge of
genre, tells a comedy part from a tragedy part {pct(A_raw['genre_on_service'][0])} of the time.
The genre axis places a servant nearer comedy than the master in
{pct(A_raw['pairs_nearer_comedy'])} of the pairs. The agreement is not an effect of the mix of
ranks in the two genres (servants are {pct(servants_by_genre['Comedy'])} of the parts with a
rank in comedies and {pct(servants_by_genre['Tragedy'])} in tragedies): in the unadjusted space
it is as high when the genre direction is taken among servants alone, or among royal and noble
parts alone.</p>
{table(["Rank", "Parts in comedies", "Position on the genre axis", "Parts in tragedies", "Position on the genre axis"], lg_rows, num=(1, 2, 3, 4))}
<p class="muted">Unadjusted space. 0 is the average tragedy part and 1 the average comedy
part.</p>
<p>A servant in a tragedy stands at {num(lg[('Tragedy', 'servant')][1])}, about halfway between
the average tragedy part and the average comedy part. A royal person in a comedy stands at
{num(lg[('Comedy', 'royal')][1])}. Each contrast also has a part of its own. With the genre
direction removed from it, the service axis still tells servants from other ranks
{pct(A_raw['service_wo_genre'][0])} of the time, and places the servant above the master in
{pct(A_raw['pairs_wo_genre'])} of the pairs. With the service direction removed, the genre axis
is still right {pct(A_raw['genre_wo_service'][0])} of the time. The period direction leans the
other way: servants' parts stand a little toward the side of the later plays (agreement with
the direction of the earlier plays {vi(*A_raw['cos_sp'][:3])}).</p>

<h2>5. Characters</h2>
{table(["Servant", "Master", "Servant's position", "Master's position", "Difference", "Difference, play-adjusted", ""], ex_rows, num=(2, 3, 4, 5))}
<p class="muted">Twenty pairs chosen by hand after the results, to show the range; they are not
a sample and no test uses them. Position on the service axis in the unadjusted space: 0 is the
average part of the other ranks and 1 the average servant's part. Two of the plays have no
catalogue lines in the project table, so their pairs are not among the {n_pairs}.</p>
<blockquote>"{q_lance}"<cite>Lance, <i>The Two Gentlemen of Verona</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_prot}"<cite>Proteus, his master</cite></blockquote>
<blockquote>"{q_wag}"<cite>Wagner, <i>Doctor Faustus</i> (corpus text, TCP A07009)</cite></blockquote>
<blockquote>"{q_faust}"<cite>Faustus, his master</cite></blockquote>
<blockquote>"{q_emil}"<cite>Emilia, <i>Othello</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_desd}"<cite>Desdemona, her mistress</cite></blockquote>
<blockquote>"{q_meph}"<cite>Mephistopheles, <i>Doctor Faustus</i> (corpus text, TCP A07009)</cite></blockquote>
{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p>A reading of these examples, not a test. The servants furthest above their masters are the
clowns and pages of comedy, who speak of dogs, money and dinner while the master speaks of
love (Lance and Proteus, Speed and Valentine). The same difference appears in tragedy: Wagner
and Faustus, Lucius and Brutus, Emilia and Desdemona. In the four pairs at the foot of the
table the servant does not score higher. Mosca and Volpone stand at the same height: the
master of this comedy stands as far toward the servants' side as his parasite. The other three
are servants by the catalogue's description who stand near the average of the other ranks: a
waiting-woman in a love intrigue (Zanche), a steward who is married to the duchess he serves
(Antonio), and a devil who serves Lucifer. The axis seems to follow the manner of a part more
than the bare fact of service.</p>

<h2>6. Criticism</h2>
<blockquote>they use one order of speech for all persons: a gross Indecorum, for a crow will ill
counterfeit the nightingale's sweet voice; even so affected speech doth misbecome a
clown.<cite>George Whetstone, Epistle Dedicatory to <i>Promos and Cassandra</i> (1578), as
quoted in Madeleine Doran, <i>Endeavors of Art</i> (1954), p. 220</cite></blockquote>
<blockquote>One of the fullest treatments is in Minturno's <i>Arte poetica</i>, where we learn
that a character must act and speak according to his sex, his age, his fortune, his nation or
city, his nature, his art or profession, his relations and associates.<cite>Doran,
p. 77</cite></blockquote>
<blockquote>Aristotle's "better" and "worse" as distinguishing the characters of tragedy and
comedy had become universally "of superior" and "of inferior social standing." The idea of
decorum affected style &mdash; the choice between levels of diction, between verse and prose,
between different kinds of verse.<cite>Doran, p. 78</cite></blockquote>
<blockquote>We only find, here and there, an adaptation of the language to the various groups of
characters: servants speak a language different from that of courtiers, etc.<cite>Wolfgang
Clemen, <i>The Development of Shakespeare's Imagery</i> (1951), p. 119, on Shakespeare's early
comedies</cite></blockquote>
<blockquote>It emerges that Emilia uses a completely different linguistic code from Desdemona
or any other character in the play, and the distinction between the codes is essentially a
social distinction.<cite>Giorgio Melchiori, &ldquo;The Rhetoric of Character Construction:
<i>Othello</i>&rdquo;, <i>Shakespeare Survey</i> 34 (1981), p. 68</cite></blockquote>
<p><b>Predictions.</b> The doctrine of decorum, as Doran describes it, makes two demands at
once. A person should speak according to his condition, so servants and masters should differ
in every kind of play. And the kinds themselves were told apart by the standing of their
persons and by a level of style, so comedy as a whole should stand on the side of the lower
ranks and tragedy on the side of the higher. Clemen finds the difference between servants and
courtiers already in Shakespeare's early comedies, before he finds any language proper to a
single character. Read for the corpus as a whole, this predicts that the service direction is
as clear in the early plays as in the late. Melchiori finds a social distinction of codes
inside one tragedy.</p>
<p><b>Observed.</b> All of these are met. Servants differ from other ranks in the same
direction in comedies and tragedies, and the ranks fall on that direction in order. The
direction is the same in plays up to {Y1} and in plays of {Y2} and later, and the axis is as
good in the first group ({num(own_early)}) as in the second ({num(own_late)}). Comedy as a whole
stands on the servants' side of it and tragedy on the side of nobles and royal persons, which
is what the doctrine prescribes (the last check of part 4, added after the first results). In
<i>Othello</i>, Emilia stands {num(d_emil)} above Desdemona on the service axis; the mean
difference in the plays with a pair is {num(p_raw['mean'])}. What the
criticism does not settle is the relative size of the two differences, and the answer depends
on the space: genre is the larger difference between parts taken from the whole corpus, and
rank is the larger difference between the parts of one play.</p>

<h2>7. Evidence</h2>
<p>Part 2: one table. Part 4: eight tables and three figures. Part 5: one table. The pairs of
servant and master, with the positions of both in the two spaces:
<a href="rq28_service_pairs.csv">rq28_service_pairs.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> that service structures the space more than genre does. In the
unadjusted space genre is the larger difference by both measures. Service is about as large a
difference as the period.</li>
<li><b>Supported:</b> a corpus-wide axis of service that crosscuts genre and period. It has the
same direction in comedies and tragedies and in early and late plays, it carries over between
them, and it orders a servant and the master of the same play in about seven pairs of eight.</li>
<li><b>Not supported:</b> that it crosscuts "more strongly than either". In the unadjusted
space the genre direction holds across ranks and periods at least as well. The period
direction holds least well.</li>
<li><b>Depends on the space.</b> In the play-adjusted space service is far the strongest of the
three. That space removes what the parts of a play share, and genre and date are shared by the
parts of a play. The comparison in the unadjusted space is the one that answers the question
as it is put.</li>
<li><b>Added after the results:</b> service and genre share a direction. The speech of low rank
and the speech of comedy differ from the speech of high rank and of tragedy in much the same
way. This needs a test fixed in advance on other data.</li>
<li><b>For users of the site.</b> The clusters and the Map show differences between the parts
of a play: rank, function, gender. Differences between whole plays (genre, date, author) were
mostly taken out with the play. To study those, use the menus of the Map or the unadjusted
vectors.</li>
<li><b>The tags.</b> Rank comes from the catalogue's description, and {pct(n_norank / n)} of
the parts have none. A servant whom the catalogue describes only by name or by a trade is
missed. Among the tagged servants about {pct(CHECK['wrong'] / CHECK['n'], 1)} are wrong.</li>
<li><b>What the axis carries.</b> The embedding reads words. A servant's words include forms of
address to a superior, errands, money and food, and the axis may follow these subjects as much
as a manner of speaking. Verse and prose are not marked in the corpus text, so their share in
the axis is not measured.</li>
<li><b>One vector for a part.</b> A servant who speaks one way to the master and another way
to fellow servants is averaged.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: all clustered characters; servants by a rule on the catalogue line, checked by hand before any test ({CHECK['wrong']} wrong in {CHECK['n']})"),
    ("Tests fixed before they were run", "Five tests, yes, with the rule that decides the comparison with genre. The check of the two directions was added afterwards and is marked"),
    ("Result clear of chance", f"Yes: with equal numbers the ranges for genre and service do not overlap; the servant scores higher than the master in {pct(p_raw['higher'])} of {n_pairs} pairs; agreement of the service direction across genres {vi(r3a[('raw', 'service direction', 'comedies and tragedies')].cos, r3a[('raw', 'service direction', 'comedies and tragedies')].lo, r3a[('raw', 'service direction', 'comedies and tragedies')].hi)}"),
    ("Stable across clustering runs", "No test uses the clusters"),
    ("Not explained by length, genre or period", "Holds inside thirds of part length, within each gender, in comedies and tragedies, and in early and late plays"),
    ("Engages named criticism", "Yes: Doran on decorum (with Whetstone and Minturno), Clemen and Melchiori, quoted with pages"),
    ("Quotations checked", "Yes: play quotations against the corpus text, criticism against the page"),
], ("strong", "A clear answer by tests fixed in advance: genre is the larger difference in the corpus as a whole, and rank is a ladder with the same direction in every genre and period. The finding that the two directions lean the same way was added afterwards. For print the ranks need a second coding by hand for a sample of plays, because the catalogue line gives a rank to only two parts in five."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq28_service_and_genre.py</code> (with <code>common.py</code>
and the rank words of <code>rq04_organizing_axes.py</code>). <code>--sample</code> prints the
samples read for the check of the rule.</li>
<li>Catalogue lines: Martin Wiggins with Catherine Richardson, <i>British Drama 1533&ndash;1642:
A Catalogue</i> (Oxford: Oxford University Press, 2012&ndash;), as carried in the project
table.</li>
<li>Criticism: Madeleine Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i>
(Madison: University of Wisconsin Press, 1954), pp. 77, 78, 220. Wolfgang Clemen, <i>The
Development of Shakespeare's Imagery</i> (1951; undated reprint, New York: Hill and Wang),
p. 119. Giorgio Melchiori,
&ldquo;The Rhetoric of Character Construction: <i>Othello</i>&rdquo;, <i>Shakespeare Survey</i>
34 (1981), 61&ndash;72, p. 68.</li>
</ul>"""
    C.page(SLUG, "Do service relations structure the space more than genre does?", "RQ28", body, "RQ28")
    return locals()


if __name__ == "__main__":
    main()
