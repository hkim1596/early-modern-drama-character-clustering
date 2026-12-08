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
              "CE": Cm & E, "TE": Tr & E, "CL": Cm & L, "TL": Tr & L}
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

    out = PR.assign(servant=T.character_id.values[PR.s.values], master=T.character_id.values[PR.m.values],
                    title=T.title.values[PR.s.values], genre_class=PR.gc,
                    line=T.role_line.values[PR.s.values])[
        ["servant", "master", "owner", "title", "genre_class", "m_rank", "zs_raw", "zm_raw", "d_raw", "zs_adj", "zm_adj", "d_adj", "line"]]
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(3).to_csv(C.OUT_DIR / "rq28_service_pairs.csv", index=False)
    return locals()


if __name__ == "__main__":
    main()
