"""Case study — RQ29: Where do cross-dressed heroines sit?

Builds docs/case-studies/rq29-disguised-heroines.html and
docs/case-studies/rq29_disguised_heroines.csv. Read-only with respect to data/.

What had been seen before the rules below were written
  The format proposal of 2026-12-07 looked up nine heroines by name (Viola,
  Bellario, Galatea, Phyllida, Julia, Rosalind, Imogen, Portia, Moll) and found
  four of them in cluster 4. It named two conditions for a strong case: that a
  list made by rule still puts several heroines in one region, and that Viola
  and Bellario stay together in at least four of five refits. While the rule
  was being written from the catalogue's wording, the cluster number of each
  candidate was on the screen. The rule itself uses only the wording of the
  catalogue line. No test below had been run on any list before it was fixed.

Case rule (the character's own line in the Wiggins catalogue)
  open form       the line is read as a woman's by common.gender_of, and it
                  says that she poses as, is disguised or dressed as, or
                  adopts or assumes the alias, name or identity of, a male
                  persona: in the clause after that phrase (up to the next
                  semicolon) a male word (Master, boy, page, footboy, man,
                  male, squire, brother, eunuch, youth, gentleman, ship-boy,
                  lawyer, clerk, servingman, son) comes before any female word
  concealed form  the entry stands under a male persona (boy, page, man, son,
                  Master, gentleman, squire or youth before the words "in
                  reality") and the clause after "in reality" is read as a
                  woman's by common.gender_of
  Every line that the rule marks was read. Where the scanned catalogue has
  garbled a name, so that one entry runs on into the next, the case was given
  to the right speaker by hand (three cases; listed in HAND and RUN_ON).
  Only clustered characters (150 words or more) can be measured.
  Moll Cutpurse is added by name, because the register names her; she wears
  men's clothes openly and is not in disguise. She is shown and not counted.

Matched women (the comparison for every test)
  For each case: the characters tagged female, not on the list, from plays
  with no case, in the same genre class, with a part between two thirds and
  one and a half times as long. Fewer than 10 such women: the genre condition
  is dropped.

Tests fixed before any of them was run (play-adjusted space; one value per
play, the mean of its cases, where two cases share a play)
  1. gender axis   the direction from the mean of male parts to the mean of
                   female parts, built without any play that has a case and
                   cross-fitted by play (common.axis_scores); scale 0 = the
                   mean of male parts, 1 = the mean of female parts. Case
                   minus the mean of its matched women; mean over plays with
                   an interval from resampling plays; Wilcoxon signed-rank
                   test. The same in the unadjusted space, as a check. Open
                   against concealed form: difference of means, with a p from
                   shuffling the two labels among the cases.
  2. neighbours    the share tagged male among a character's 20 nearest
                   tagged characters in other plays; case against matched
                   women in the same way.
  3. cohesion      mean similarity between cases from different plays,
                   against 5,000 lists in which each case is replaced by one
                   of its matched women drawn at random.
  4. clusters      cases in each recorded cluster, against the number expected
                   from the matched women; cluster 4 for the whole list and
                   for the cases the proposal had not looked at.
  5. refits        Viola and Bellario in one cluster in how many of the five
                   refits of RQ1 (the proposal's condition); the share of
                   pairs of cases from different plays that share a cluster,
                   in the recorded run and in the refits, against the same
                   5,000 lists.
  6. service axis  the direction from the mean of parts of other ranks to the
                   mean of servants' parts (rank rule of RQ4), built in the
                   same way; case against matched women. The proposal read
                   the shared feature as the speech of a servant who loves in
                   silence; this tests the servant half of that reading.

Usage:  python code/case_studies/rq29_disguised_heroines.py
"""
from __future__ import annotations

import re
import warnings

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

import common as C
from common import tag, clink, table, who
from rq04_organizing_axes import rank_of

SLUG = "rq29-disguised-heroines"
N_DRAW, N_BOOT, K_NB = 5000, 5000, 20
POSE = re.compile(r"\b(poses as|posing as|pose as|(?:adopts|assumes|adopt|adopting|assumed|using|under) "
                  r"(?:the|an|a) (?:alias|aliases|identity|name|role|disguise)(?: of)?|dressed as|dresses as|"
                  r"disguised as|disguises (?:herself|himself) as|impersonates|pretends to be)\b", re.I)
MALE_P = re.compile(r"\b(Master|boy|page|footboy|man|male|squire|brother|eunuch|youth|gentleman|ship-boy|"
                    r"lawyer|clerk|servingman|son)\b")
FEM_P = re.compile(r"\b(woman|daughter|sister|lady|wife|widow|maid|girl|mother|nun|queen|gentlewoman|"
                   r"shepherdess|nymph|goddess|chambermaid|waiting-woman|waiting-maid|princess|niece|bride|"
                   r"witch|concubine|milkmaid)\b", re.I)
HEAD_P = re.compile(r"\b(Master|boy|page|man|son|gentleman|squire|youth)\b")
# Entries whose name is garbled in the scanned catalogue, so that the automatic match of
# line to speaker failed. The wording quoted here is checked against the play's Roles text.
HAND = {
    "A11954.2::JULIA": ("open", "Proteus’ beloved; assumes the alias Sebastian, a page"),
    "A07063::MELLIDA": ("open", "Piero's daughter, Rosaline's cousin; adopts the alias of her own page"),
    "A12078::SUSAN": ("open", "Nan’s sister; also called Sue; poses as a page"),
}
# Lines that the rule marks only because the next entry (a garbled name) runs on into them.
RUN_ON = {"A11954.2::SPEED": "A11954.2::JULIA"}
NAMED = {"A07524::MOLL": "named in the register; wears men's clothes openly, not as a disguise"}
SEEN = ["A11954.13::VIOLA", "A06343::BELLARIO", "A06619::GALATEA", "A06619::PHYLLIDA", "A11954.2::JULIA",
        "A11954.10::ROSALIND", "A11954.36::IMOGEN", "A68727::PORTIA", "A07524::MOLL"]
K4 = 4


def rule(line):
    """'open', 'concealed' or None, from the character's own catalogue line."""
    if not isinstance(line, str):
        return None
    m = re.search(r"\bin reality\b", line, re.I)
    if m and HEAD_P.search(line[:m.start()]) and C.gender_of(line[m.end():].split(";")[0]) == "female":
        return "concealed"
    if C.gender_of(line) == "female":
        for m in POSE.finditer(line):
            clause = line[m.end():].split(";")[0]
            a, f = MALE_P.search(clause), FEM_P.search(clause)
            if a and (not f or a.start() < f.start()):
                return "open"
    return None


def pf(p):
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def pv(p):
    return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"


def sgn(v, d=2):
    return f"{v:+.{d}f}".replace("-", "&minus;")


def num(v, d=2):
    return f"{v:.{d}f}".replace("-", "&minus;")


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    t = C.add_roles(t)
    flat = lambda s: re.sub(r"\s+", " ", re.sub(r"=====\s*PAGE\s*\d+\s*=====", " ", str(s)))

    # ------------------------------------------------------------- the list
    t["form"] = [rule(x) for x in t.role_line]
    marked = t[t.form.notna()]
    assert set(RUN_ON) <= set(marked.character_id), "run-on lines changed"
    for cid, (form, wording) in HAND.items():
        roles = flat(t.loc[t.character_id == cid, "roles"].iloc[0])
        assert wording in roles, f"catalogue wording not found for {cid}"
        assert rule("Madam X, " + wording) == form, f"hand-matched line does not satisfy the rule: {cid}"
    cases = {r.character_id: (r.form, "rule", r.role_line) for r in marked.itertuples()
             if r.character_id not in RUN_ON}
    for cid, (form, wording) in HAND.items():
        cases[cid] = (form, "rule, line matched by hand", wording)
    all_marked = len(cases)
    T = t[t.clustered].reset_index(drop=True)
    pos = {c: i for i, c in enumerate(T.character_id)}
    not_clustered = sorted(c for c in cases if c not in pos)
    cases = {c: v for c, v in cases.items() if c in pos}
    L = pd.DataFrame([dict(cid=c, form=v[0], how=v[1], line=v[2]) for c, v in cases.items()])
    L["i"] = L.cid.map(pos)
    L = L.join(T[["TCP", "title", "yg", "n_words", "cluster", "centroid_sim", "genre"]], on="i")
    L = L.sort_values(["yg", "cid"]).reset_index(drop=True)
    L["seen"] = L.cid.isin(SEEN)
    n_case, n_play = len(L), L.TCP.nunique()
    print(f"{all_marked} lines satisfy the rule; {n_case} clustered in {n_play} plays; "
          f"not clustered: {not_clustered}")
    print(L[["cid", "form", "how", "yg", "n_words", "cluster"]].to_string())

    X = sp["adj"][t.clustered.values]
    Xr = sp["raw"][t.clustered.values]
    plays = T.TCP.values
    is_case = T.character_id.isin(L.cid).values
    case_play = np.isin(plays, L.TCP.unique())
    fem = (T.gender == "female").values & ~is_case
    mal = (T.gender == "male").values & ~is_case
    T["gc"] = T.genre.map(C.genre_class)
    T["rank"] = [rank_of(x) for x in T.role_line]

    # ------------------------------------------------------ matched women
    pool = fem & ~case_play
    ctrl = {}
    widened = 0
    for r in L.itertuples():
        w, gc = r.n_words, T.gc[r.i]
        size = (T.n_words.values >= w / 1.5) & (T.n_words.values <= w * 1.5)
        c = np.where(pool & size & (T.gc.values == gc))[0] if isinstance(gc, str) else np.array([], int)
        if len(c) < 10:
            c = np.where(pool & size)[0]
            widened += 1
        ctrl[r.cid] = c
    L["n_ctrl"] = [len(ctrl[c]) for c in L.cid]
    print("matched women per case: min", L.n_ctrl.min(), "median", L.n_ctrl.median(), "| genre dropped for", widened)
    rng = np.random.default_rng(42)

    def by_play(v):
        return pd.Series(np.asarray(v, float)).groupby(L.TCP.values).mean()

    def matched(values, label):
        """Case minus the mean of its matched women, one value per play."""
        v = np.asarray(values, float)
        case = v[L.i.values]
        cm = np.array([v[ctrl[c]].mean() for c in L.cid])
        d = by_play(case - cm)
        b = d.values[rng.integers(0, len(d), (N_BOOT, len(d)))].mean(1)
        res = dict(case=float(by_play(case).mean()), ctrl=float(by_play(cm).mean()), diff=float(d.mean()),
                   lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)),
                   p=float(wilcoxon(d.values).pvalue), below=float((d < 0).mean()))
        print(label, {k: round(x, 4) for k, x in res.items()})
        return res, case, cm

    # ------------------------------------------------------ 1. gender axis
    def scaled(M):
        s = C.axis_scores(M, fem, mal, plays, exclude=case_play)
        m0, m1 = s[mal & ~case_play].mean(), s[fem & ~case_play].mean()
        return (s - m0) / (m1 - m0)
    g_adj, g_raw = scaled(X), scaled(Xr)
    auc_adj = C.auc(g_adj[fem & ~case_play], g_adj[mal & ~case_play])
    auc_raw = C.auc(g_raw[fem & ~case_play], g_raw[mal & ~case_play])
    sd_f = float(g_adj[fem & ~case_play].std())
    print(f"gender axis: AUC adjusted {auc_adj:.3f}, unadjusted {auc_raw:.3f}; sd of female scores {sd_f:.2f}")
    R1, L["g"], L["g_ctrl"] = matched(g_adj, "1 gender axis (adjusted)")
    R1r, L["g_raw"], _ = matched(g_raw, "1 gender axis (unadjusted)")
    L["g_pct_f"] = [float((g_adj[fem & ~case_play] < v).mean()) for v in L.g]
    L["g_pct_m"] = [float((g_adj[mal & ~case_play] < v).mean()) for v in L.g]
    below_all_mid = int((L.g < 0.5).sum())
    # open against concealed
    dg = (L.g - L.g_ctrl).values
    is_conc = (L.form == "concealed").values
    form_diff = float(dg[is_conc].mean() - dg[~is_conc].mean())
    null = np.array([(lambda p: dg[p].mean() - dg[~p].mean())(rng.permutation(is_conc)) for _ in range(10000)])
    form_p = C.two_sided_p(form_diff, null)
    form_means = {f: (float(L.g[L.form == f].mean()), float(dg[(L.form == f).values].mean()), int((L.form == f).sum()))
                  for f in ("open", "concealed")}
    print("open/concealed", form_means, "difference", round(form_diff, 3), "p", round(form_p, 4))

    # ------------------------------------------------------- 2. neighbours
    tagged = np.where(fem | mal | is_case)[0]
    male_tag = (T.gender == "male").values
    G = X @ X[tagged].T
    G[plays[:, None] == plays[tagged][None, :]] = -9
    nb = np.argsort(-G, 1)[:, :K_NB]
    T["nb_male"] = male_tag[tagged][nb].mean(1)
    del G
    R2, L["nb"], L["nb_ctrl"] = matched(T.nb_male.values, "2 neighbours male share")
    nb_m_mean = float(T.nb_male[mal & ~case_play].mean())
    nb_f_mean = float(T.nb_male[fem & ~case_play].mean())
    base_male = float(male_tag[tagged].mean())

    # --------------------------------------------- 3-5. cohesion, clusters, refits
    ref = C.refits(t, sp)
    lab = T.cluster.values
    diff_play = L.TCP.values[:, None] != L.TCP.values[None, :]
    iu = np.triu(diff_play, 1)

    def coh(idx):
        S = X[idx] @ X[idx].T
        return float(S[iu].mean())

    def share_same(labels, idx):
        a = labels[idx]
        return float((a[:, None] == a[None, :])[iu].mean())

    obs_coh = coh(L.i.values)
    obs_same = share_same(lab, L.i.values)
    obs_same_ref = float(np.mean([share_same(r, L.i.values) for r in ref]))
    new = (~L.seen).values
    obs_k4, obs_k4_new = int((L.cluster == K4).sum()), int((L.cluster[new] == K4).sum())
    n_coh, n_same, n_same_ref, n_k4, n_k4_new = [], [], [], [], []
    counts = np.zeros((N_DRAW, 25))
    cl = [ctrl[c] for c in L.cid]
    for b in range(N_DRAW):
        idx = np.array([c[rng.integers(len(c))] for c in cl])
        n_coh.append(coh(idx))
        n_same.append(share_same(lab, idx))
        n_same_ref.append(np.mean([share_same(r, idx) for r in ref]))
        counts[b] = np.bincount(lab[idx], minlength=25)
        n_k4.append((lab[idx] == K4).sum())
        n_k4_new.append((lab[idx[new]] == K4).sum())
    n_coh, n_same, n_same_ref = map(np.array, (n_coh, n_same, n_same_ref))
    n_k4, n_k4_new = np.array(n_k4), np.array(n_k4_new)
    R3 = dict(obs=obs_coh, exp=float(n_coh.mean()), p=C.two_sided_p(obs_coh, n_coh),
              lo=float(np.percentile(n_coh, 2.5)), hi=float(np.percentile(n_coh, 97.5)))
    exp_cl = counts.mean(0)
    obs_cl = np.bincount(L.cluster.values, minlength=25)
    p_cl = np.array([C.perm_p(obs_cl[k], counts[:, k]) for k in range(25)])
    R4 = dict(k4=obs_k4, k4_exp=float(n_k4.mean()), k4_p=C.perm_p(obs_k4, n_k4),
              k4_new=obs_k4_new, k4_new_exp=float(n_k4_new.mean()), k4_new_p=C.perm_p(obs_k4_new, n_k4_new),
              n_new=int(new.sum()))
    base4_all = float((lab == K4).mean())
    base4_fem = float((lab[fem] == K4).mean())
    R5 = dict(same=obs_same, same_exp=float(n_same.mean()), same_p=C.two_sided_p(obs_same, n_same),
              ref=obs_same_ref, ref_exp=float(n_same_ref.mean()), ref_p=C.two_sided_p(obs_same_ref, n_same_ref))
    iv, ib = pos["A11954.13::VIOLA"], pos["A06343::BELLARIO"]
    vb = [int(r[iv] == r[ib]) for r in ref]
    vb_sim = float(X[iv] @ X[ib])
    Sv = X @ X[iv]
    Sv[plays == plays[iv]] = -9
    vb_rank = int((Sv > Sv[ib]).sum()) + 1
    n_other = int((plays != plays[iv]).sum())
    print("3 cohesion", {k: round(v, 4) for k, v in R3.items()})
    print("4 clusters", R4, "base rate of cluster 4:", round(base4_all, 3), "among women", round(base4_fem, 3))
    print(pd.DataFrame({"obs": obs_cl, "exp": exp_cl.round(2), "p": p_cl.round(4)})[obs_cl > 0].to_string())
    print("5 refits", {k: round(v, 4) for k, v in R5.items()}, "Viola-Bellario", vb, "sim", round(vb_sim, 3),
          "rank", vb_rank, "of", n_other)

    # ------------------------------------------------------ 6. service axis
    serv = (T["rank"] == "servant").values & ~is_case
    other = T["rank"].isin(["royal", "noble", "gentry", "commoner"]).values & ~is_case

    def scaled_s(M):
        s = C.axis_scores(M, serv, other, plays, exclude=case_play)
        m0, m1 = s[other & ~case_play].mean(), s[serv & ~case_play].mean()
        return (s - m0) / (m1 - m0)
    s_adj = scaled_s(X)
    auc_s = C.auc(s_adj[serv & ~case_play], s_adj[other & ~case_play])
    R6, L["s"], L["s_ctrl"] = matched(s_adj, "6 service axis")
    print(f"service axis AUC {auc_s:.3f}; servants {int(serv.sum())}, other ranks {int(other.sum())}")
    # the cases whose persona is a page, boy or servant, against the rest (not fixed in advance)
    page_like = L.line.str.contains(r"\b(page|boy|footboy|servant|ship-boy|clerk)\b", regex=True).values
    ds = (L.s - L.s_ctrl).values
    page_means = (float(ds[page_like].mean()), int(page_like.sum()), float(ds[~page_like].mean()), int((~page_like).sum()))
    print("service: page-like personas", page_means)

    # ----------------------------------------- checks added after the first results
    # a. cohesion counted only between cases whose plays have no author in common
    auth = [frozenset(C.author_names(a)) or frozenset(["play " + tcp]) for a, tcp in zip(T.author, T.TCP)]

    def coh_da(idx):
        S = X[idx] @ X[idx].T
        m = iu & np.array([[not (auth[a] & auth[b]) for b in idx] for a in idx])
        return float(S[m].mean()), int(m.sum())
    obs_da, n_da = coh_da(L.i.values)
    rng2 = np.random.default_rng(7)
    null_da = np.array([coh_da(np.array([c[rng2.integers(len(c))] for c in cl]))[0] for _ in range(2000)])
    R3a = dict(obs=obs_da, exp=float(null_da.mean()), p=C.two_sided_p(obs_da, null_da), pairs=n_da,
               all_pairs=int(iu.sum()))
    print("a cohesion, different authors", {k: round(v, 4) for k, v in R3a.items()})
    # b. who stands nearest to the average of the cases
    centre = X[L.i.values].mean(0)
    centre /= np.linalg.norm(centre)
    sc = X @ centre
    sc[case_play] = -9
    near = np.argsort(-sc)[:12]
    top100 = np.argsort(-sc)[:100]
    near_f = float((T.gender.values[top100] == "female").sum() / max(1, (T.gender.values[top100] != "unknown").sum()))
    base_f = float(fem.sum() / (fem.sum() + mal.sum()))
    near_cl = pd.Series(lab[top100]).value_counts().head(3)
    print("b nearest to the centre:", [T.character_id[i] for i in near], "| women among the tagged of the nearest 100:",
          round(near_f, 3), "base", round(base_f, 3), "| clusters", near_cl.to_dict())
    # c. the closest pairs of cases from different plays
    Sc = X[L.i.values] @ X[L.i.values].T
    pr = [(float(Sc[a, b]), a, b) for a in range(n_case) for b in range(a + 1, n_case) if iu[a, b]]
    pr.sort(reverse=True)
    print("c closest pairs:", [(L.cid[a].split("::")[1], L.cid[b].split("::")[1], round(v, 3)) for v, a, b in pr[:8]])
    all_sim = np.array([v for v, _, _ in pr])

    # ---------------------------------------------------- Moll, and the CSV
    im = pos["A07524::MOLL"]
    moll = dict(g=float(g_adj[im]), nb=float(T.nb_male[im]), s=float(s_adj[im]), cluster=int(lab[im]),
                pct_f=float((g_adj[fem & ~case_play] < g_adj[im]).mean()))
    print("Moll", {k: round(v, 3) for k, v in moll.items()})
    out = L[["cid", "title", "yg", "form", "how", "n_words", "cluster", "centroid_sim", "g", "g_ctrl", "g_raw",
             "nb", "nb_ctrl", "s", "s_ctrl", "n_ctrl", "seen", "line"]].copy()
    out.columns = ["character_id", "play", "year", "form", "how_listed", "words", "cluster", "typicality",
                   "gender_axis", "gender_axis_matched_women", "gender_axis_unadjusted", "male_share_of_neighbours",
                   "male_share_matched_women", "service_axis", "service_axis_matched_women", "matched_women",
                   "looked_up_in_the_proposal", "catalogue_wording"]
    C.OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.round(4).to_csv(C.OUT_DIR / "rq29_disguised_heroines.csv", index=False)

    # ------------------------------------------------------------------ page
    stitle = lambda s: re.split(r" \(|, or |; or ", str(s))[0]
    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ").lower() in docs_text(cid).lower(), f"quotation not in corpus text: {cid}"
        return text
    q_viola1 = quote("A11954.13::VIOLA", "I am not that I play.")
    q_viola2 = quote("A11954.13::VIOLA", "Disguise, I see thou art a wickedness, / Wherein the pregnant enemy does much.")
    q_bell = quote("A06343::BELLARIO", "Sir, you did take me up when I was nothing, / And I am only yet some thing, by being yours")
    q_ros = quote("A11954.10::ROSALIND", "I could find in my heart to disgrace my men apparel, and to cry like a woman")
    q_gal = quote("A06619::GALATEA", "miserable Gallathea, that having put on the apparel of a boy, thou canst also put on the mind.")
    q_moll = quote("A07524::MOLL", "I please my self, and care not else who loves me.")

    fem_ref = g_adj[fem & ~case_play]
    share_f_below = float((fem_ref < 0.5).mean())
    n_open, n_conc = int((L.form == "open").sum()), int((L.form == "concealed").sum())
    n_hand = int((L.how != "rule").sum())
    n_clusters = int((obs_cl > 0).sum())
    order = L.sort_values("g", ascending=False)
    # row labels: the name and the title, the title cut at the end of a word where the two are too long
    labels = [f"{C.short(t, r.cid)} ({C.fit(stitle(r.title), 39 - len(C.short(t, r.cid)))})"
              for r in order.itertuples()] + ["Moll Cutpurse (added by name)"]
    vals = list(order.g.values) + [moll["g"]]
    conc_marks = {k for k, f in enumerate(order.form.values) if f == "concealed"}
    fig_axis = C.bars_svg(labels, vals, fmt="{:.2f}", ref=1.0, ref_label="average female part (1)", marks=conc_marks,
                          left=270)
    fig_coh = C.hist_svg(n_coh, marks=[(R3["exp"], f"matched women, mean {R3['exp']:.3f}"),
                                       (R3["obs"], f"the heroines {R3['obs']:.3f}")],
                         lo=min(float(n_coh.min()), R3["obs"]) - 0.005, hi=max(float(n_coh.max()), R3["obs"]) + 0.005,
                         bins=40, left_label="less alike", right_label="more alike")

    def row(r):
        star = "*" if r.seen else ""
        return (who(t, r.cid) + star, r.form + (" (matched by hand)" if r.how != "rule" else ""), f"{int(r.n_words):,}",
                clink(names, int(r.cluster)), num(r.g), f"{r.nb:.0%}", sgn(r.s))
    case_rows = [row(r) for r in L.itertuples()]
    case_rows.append((who(t, "A07524::MOLL") + "*", "added by name; not in disguise",
                      f"{int(T.n_words[im]):,}", clink(names, moll["cluster"]), sgn(moll["g"]), f"{moll['nb']:.0%}",
                      sgn(moll["s"])))
    sum_rows = [
        ("Gender axis, play-adjusted space (0 = average male part, 1 = average female part)", num(R1['case']),
         num(R1['ctrl']), f"{sgn(R1['diff'])} ({sgn(R1['lo'])} to {sgn(R1['hi'])})", pv(R1["p"])),
        ("Gender axis, unadjusted space", num(R1r['case']), num(R1r['ctrl']),
         f"{sgn(R1r['diff'])} ({sgn(R1r['lo'])} to {sgn(R1r['hi'])})", pv(R1r["p"])),
        (f"Men's parts among the {K_NB} nearest tagged parts in other plays", f"{R2['case']:.0%}", f"{R2['ctrl']:.0%}",
         f"{sgn(R2['diff'] * 100, 1)} points ({sgn(R2['lo'] * 100, 1)} to {sgn(R2['hi'] * 100, 1)})", pv(R2["p"])),
        ("Service axis (0 = average part of another rank, 1 = average servant's part)", num(R6['case']),
         num(R6['ctrl']), f"{sgn(R6['diff'])} ({sgn(R6['lo'])} to {sgn(R6['hi'])})", pv(R6["p"])),
    ]
    cl_order = [k for k in np.argsort(-obs_cl) if obs_cl[k] > 0]
    cl_rows = [(clink(names, k), int(obs_cl[k]), f"{exp_cl[k]:.1f}", pv(p_cl[k])) for k in cl_order]
    n_tests_cl = len(cl_order)
    k21 = 21
    in21 = ", ".join(C.short(t, c) for c in L.cid[L.cluster == k21])
    in4 = ", ".join(C.short(t, c) for c in L.cid[L.cluster == K4])
    near_rows = [(who(t, T.character_id[i]), T.gender[i], clink(names, int(lab[i])), f"{sc[i]:.2f}") for i in near]
    pair_txt = "; ".join(f"{C.short(t, L.cid[a])} and {C.short(t, L.cid[b])} ({v:.2f})" for v, a, b in pr[:6])
    low3 = order.tail(3)
    low_txt = ", ".join(f"{C.short(t, r.cid)} ({sgn(r.g)})" for r in low3.itertuples())
    top3 = order.head(3)
    top_txt = ", ".join(f"{C.short(t, r.cid)} ({r.g:.2f})" for r in top3.itertuples())
    cast = {}
    for tcp in ("A11954.13", "A06343"):
        c = T[T.TCP == tcp].sort_values("n_words", ascending=False).head(6)
        cast[tcp] = [(C.name_of(r), clink(names, int(r.cluster))) for r in c.itertuples()]
    cast_rows = [(a[0], a[1], b[0], b[1]) for a, b in zip(cast["A11954.13"], cast["A06343"])]
    bell = L[L.cid == "A06343::BELLARIO"].iloc[0]
    viola = L[L.cid == "A11954.13::VIOLA"].iloc[0]
    shak5 = ["A11954.2::JULIA", "A68727::PORTIA", "A11954.10::ROSALIND", "A11954.13::VIOLA", "A11954.36::IMOGEN"]
    assert set(shak5) <= set(L.cid), "Belsey's five"
    assert R1["diff"] > 0 and R1["lo"] > -0.1, "finding wording: gender axis"
    assert R3["p"] < 0.05 and R3a["p"] < 0.05, "finding wording: cohesion"
    assert sum(vb) == 0 and int(lab[iv]) == K4 and int(lab[ib]) == K4, "finding wording: Viola and Bellario"
    assert moll["g"] < 0 and bell.g == L.g.max(), "wording: Moll and Bellario"
    assert R4["k4_p"] > 0.05 and R4["k4_new_p"] > 0.05, "wording: cluster 4"

    assert (n_case, n_play) == (32, 29)                                               # the same heroines as before
    assert (f"{R1['case']:.2f}", f"{R1['ctrl']:.2f}", sgn(R1["diff"]), sgn(R1["lo"]), sgn(R1["hi"])) == \
        ("1.30", "1.10", sgn(0.20), sgn(-0.09), sgn(0.49)), (R1["case"], R1["ctrl"], R1["diff"], R1["lo"], R1["hi"])
    assert (f"{R3['obs']:.3f}", f"{R3['exp']:.3f}", f"{R3['p']:.3f}", f"{R4['k4_exp']:.1f}", f"{R4['k4_p']:.3f}") == ("0.088", "0.052", "0.006", "4.2", "0.115")
    NOTE = (f"The rule finds the same {n_case} heroines in {n_play} plays. The sets they are compared with changed a "
            "little, because gender, genre and date come from the catalogue records. On the gender axis the heroines "
            f"average {R1['case']:.2f} against {R1['ctrl']:.2f} for matched women (difference {sgn(R1['diff'])}, interval "
            f"{sgn(R1['lo'])} to {sgn(R1['hi'])}; before 1.31, +0.21 and &minus;0.08 to +0.50). Two heroines from different "
            f"plays are more alike than two matched women at p {pf(R3['p'])} (p = 0.008 before), and cluster {K4} holds "
            f"{R4['k4']} of them against {R4['k4_exp']:.1f} expected (4.3), p = 0.115 (0.122). The sample of 200 gender tags named in part 8 "
            "was read before the correction. All 73 gender tags that the corrected role lists give were read since: 70 "
            "are right and 3 are wrong (the scanned role list runs on into the next line). No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> Neither. A rule applied to the catalogue finds {n_case}
heroines in male disguise in {n_play} plays. They sit inside the region of women's parts, not
between the women's and the men's. On an axis that runs from the average male part (0) to the
average female part (1), they average {R1['case']:.2f}, against {R1['ctrl']:.2f} for women's
parts of the same genre and length (difference {sgn(R1['diff'])}, 95% interval {sgn(R1['lo'])}
to {sgn(R1['hi'])}). Their nearest neighbours are men's parts no more often than the
neighbours of other women's parts ({R2['case']:.0%} against {R2['ctrl']:.0%}). They are not a
region of their own either. They are spread over {n_clusters} of the 25 clusters. Cluster
{K4}, which held four of the nine heroines looked up earlier, holds {R4['k4']} of the
{n_case}, against {R4['k4_exp']:.1f} expected from matched women (p {pf(R4['k4_p'])}), and
Viola and Bellario share a cluster in the recorded run and in none of five refits. One
positive result remains: two heroines from different plays are more alike than two matched
women ({R3['obs']:.3f} against {R3['exp']:.3f}, p {pf(R3['p'])}). Moll Cutpurse, who wears
men's clothes openly, is the one who sits among the men.</div>
{C.records_note(NOTE, now=("(p = 0.115)",))}

<h2>1. Question and claim</h2>
<p><b>RQ29 (status OPEN):</b> "Where do cross-dressed heroines sit? Between gendered regions,
or in a region of their own? Requires a curated case list (Rosalind, Viola, Portia, Moll
Cutpurse, &hellip;)."</p>
<p><b>Claims tested.</b> (a) The heroines stand between the region of women's parts and the
region of men's parts. Counts for it: a position on the gender axis below that of other
women's parts, and more men's parts among their neighbours. (b) The heroines form a group of
their own. Counts for it: heroines from different plays more alike than other women's parts
are, and gathered in one cluster in the recorded run and in refits.</p>
<p class="muted">What had been seen before the rules were fixed. The format proposal of 7
December 2026 looked up nine heroines by name and found four of them in cluster {K4}. It set
two conditions for a strong case: that a list made by rule still puts several heroines in one
region, and that Viola and Bellario stay together in at least four of five refits. The nine
are marked with an asterisk in the table of part 3. While the rule of part 3 was being written
from the catalogue's wording, the cluster number of each candidate was visible. The rule uses
only the wording. The six tests of part 4 were fixed before any of them was run.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character pages.</b> Each heroine has a page with her cluster, her typicality and her
full speech. Viola: {C.clus(t, names, 'A11954.13::VIOLA')}. Bellario:
{C.clus(t, names, 'A06343::BELLARIO')}.</li>
<li><b>Cluster page</b> for {clink(names, K4)}: the roster in date order shows {in4}.</li>
<li><b>Map</b>, with the title menu set to <i>Twelfth Night</i> and then to <i>Philaster</i>:
the cast of each play, spread over the clusters (table in part 5).</li>
<li>The site has no field for gender and no list of disguised characters. This study takes
both from the catalogue's description of each character:
<a href="rq29_disguised_heroines.csv">rq29_disguised_heroines.csv</a>.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The list comes from the character's own line in the Wiggins catalogue, which the project
table carries for each play. Two forms of entry count.</p>
<ul>
<li><b>Open form</b> ({n_open} cases). The entry stands under the woman's name and says that
she "poses as", is "disguised as", or "adopts" or "assumes the alias" of a male persona.
Example: "VIOLA, Sebastian&rsquo;s twin sister, of noble blood; adopts the alias Master
Cesario, a eunuch".</li>
<li><b>Concealed form</b> ({n_conc} cases). The entry stands under the male persona and says
who the character is "in reality". Example: "BELLARIO, Philaster&rsquo;s page, said to be an
orphan and about eighteen years old, but little; in reality, Euphrasia, a lady, Dion&rsquo;s
daughter".</li>
</ul>
<p>The exact wording of the rule is in the script. {all_marked} catalogue lines satisfy it.
{n_case} belong to characters with 150 words or more, in {n_play} plays; the other
{len(not_clustered)} are too short to be in the speech space. Every marked line was read. In
three cases the scanned catalogue has garbled the name (Julia, Mellida, Susan), so that the
line could not be joined to its speaker automatically; these were joined by hand and are
marked in the table. One line was marked wrongly for the same reason (Speed's entry runs on
into Julia's) and was removed. The list includes the "five heroines of Shakespearean comedy"
that Belsey counts (Julia, Portia, Rosalind, Viola, Imogen).</p>
<p><b>Moll Cutpurse</b> is named in the register. The rule does not find her, and should not:
the catalogue says she is "addressed as &hellip; Jack when in men&rsquo;s clothes", and she
wears them openly. She is shown beside the list and is not counted in any test.</p>
<p><b>Matched women.</b> Every comparison is with women's parts of the same kind: for each
heroine, the parts tagged female (by the rule of <a href="rq04-organizing-axes.html">RQ4</a>)
that are not on the list, come from plays without a disguised heroine, belong to the same
genre class, and are between two thirds and one and a half times as long. A heroine has
{int(L.n_ctrl.median())} such parts at the median (fewest {int(L.n_ctrl.min())}); for
{widened} heroines the genre condition had to be dropped to reach ten.</p>

<h3>The list {tag('new')}</h3>
{table(["Character", "Form of entry", "Words", "Cluster", "Gender axis", "Men's parts among neighbours", "Service axis"], case_rows, num=(2, 4, 5, 6))}
<p class="muted">* looked up by name in the proposal, before the rule was written. Gender axis:
0 is the average male part and 1 the average female part. Men's parts among neighbours: the
share tagged male among the {K_NB} nearest tagged parts in other plays; the share among all
tagged parts is {base_male:.0%}. Service axis: 0 is the average part of another rank and 1 the
average servant's part. Cluster names do not describe every member of a cluster.</p>

<h2>4. Results {tag('new')}</h2>
<h3>The summary</h3>
{table(["Measure", "Heroines", "Matched women", "Difference (95% interval)", "p"], sum_rows, num=(1, 2, 3, 4))}
<p class="muted">One value per play (two heroines of one play are averaged). The interval
comes from resampling the {n_play} plays; p is from a Wilcoxon signed-rank test over plays.</p>

<h3>Between the two regions?</h3>
<p>The gender axis is the direction from the average of the parts tagged male to the average
of the parts tagged female. It is built without any play that has a disguised heroine, and
each part is scored on an axis built without its own play. On it a woman's part scores higher
than a man's part {auc_adj:.0%} of the time, so the axis reads gender well but far from
perfectly.</p>
<div class="fig">{fig_axis}</div>
<p class="muted">Each heroine's position on the gender axis. The solid line at 0 is the average
male part and the dashed line at 1 the average female part. Bars in the accent colour are the
concealed form of entry.</p>
<p>{n_case - below_all_mid} of the {n_case} heroines stand nearer to the women's average than
to the men's; {below_all_mid} stand nearer to the men's (among all women's parts,
{share_f_below:.0%} do). The most female by this measure are {top_txt}; the least are
{low_txt}. On average the heroines are a little beyond the women's average, and the interval
rules out a shift toward the men's side of more than {abs(R1['lo']):.2f}. The unadjusted space
gives the same answer, and so do the neighbours: a heroine's nearest parts are men's parts
{R2['case']:.0%} of the time, a matched woman's {R2['ctrl']:.0%} of the time (men's parts
themselves: {nb_m_mean:.0%}).</p>

<h3>Open and concealed disguise</h3>
<p>The {n_conc} heroines entered under the male persona average {form_means['concealed'][0]:.2f}
on the gender axis and the {n_open} entered under their own names
{form_means['open'][0]:.2f}. Set against their matched women the difference is
{sgn(form_diff)} (p {pf(form_p)} when the two labels are shuffled among the cases), which six
cases cannot settle. The concealed cases do not agree among themselves: Bellario is the most
female of all {n_case} ({bell.g:.2f}), while Snap and Milisent stand at the men's average.</p>

<h3>A group of their own?</h3>
<p>Two heroines from different plays have a mean similarity of {R3['obs']:.3f}. In 5,000 lists
in which each heroine is replaced by one of her matched women, the mean is {R3['exp']:.3f}
(95% of lists between {R3['lo']:.3f} and {R3['hi']:.3f}; p {pf(R3['p'])}).</p>
<div class="fig">{fig_coh}</div>
<p>The heroines are more alike than women's parts of the same genre and length. The excess is
small: the closest pairs ({pair_txt}) are far apart by the standard of true neighbours, and
Bellario is only the {vb_rank}th closest of {n_other:,} characters to Viola
(similarity {vb_sim:.2f}).</p>
<p class="muted">Checks added after the first results. (a) Counting only pairs whose plays have
no author in common ({R3a['pairs']} of {R3a['all_pairs']} pairs): {R3a['obs']:.3f} against
{R3a['exp']:.3f}, p {pf(R3a['p'])}; the likeness is not one author's manner. (b) The
characters nearest to the average of the {n_case} heroines, outside their plays, are listed
below. Of the nearest 100 that have a gender tag, {near_f:.0%} are women (all tagged parts:
{base_f:.0%}), and {int(near_cl.iloc[0])} of the 100 are in {clink(names, int(near_cl.index[0]))}.</p>
{table(["Nearest to the heroines' average", "Tag", "Cluster", "Similarity"], near_rows, num=(3,))}

<h3>The proposal's two conditions</h3>
{table(["Cluster", "Heroines", "Expected from matched women", "p (this many or more)"], cl_rows, num=(1, 2, 3))}
<p>Cluster {K4} was picked out in the proposal, so it has one test of its own: {R4['k4']}
heroines against {R4['k4_exp']:.1f} expected (p {pf(R4['k4_p'])}). Among the {R4['n_new']}
heroines that had not been looked up, it holds {R4['k4_new']} against
{R4['k4_new_exp']:.1f} expected (p {pf(R4['k4_new_p'])}). The first condition is not met:
cluster {K4} has a base rate of {base4_all:.1%} among all characters and {base4_fem:.1%} among
women's parts, and the heroines are there about as often as women's parts of their kind. The
count for {clink(names, k21)} ({in21}) is the one small p among {n_tests_cl} clusters and does
not survive a correction for that number of tests.</p>
<p>The second condition is not met either. Viola and Bellario are both in cluster {K4} in the
recorded run, and in none of the five refits of <a href="rq01-types-or-continuum.html">RQ1</a>
are they in one cluster. Over all pairs of heroines from different plays, {R5['same']:.1%}
share a cluster in the recorded run ({R5['same_exp']:.1%} for matched women, p
{pf(R5['same_p'])}) and {R5['ref']:.1%} in the refits ({R5['ref_exp']:.1%}, p
{pf(R5['ref_p'])}).</p>

<h3>Servants?</h3>
<p>The proposal read the shared feature as the speech of a servant who loves her master in
silence. The service axis tests the servant half of that reading. It is built like the gender
axis, from the parts that the rank rule of RQ4 calls servants and the parts of other ranks; a
servant's part scores higher than another part {auc_s:.0%} of the time. The heroines average
{num(R6['case'])} and their matched women {num(R6['ctrl'])} (difference {sgn(R6['diff'])},
interval {sgn(R6['lo'])} to {sgn(R6['hi'])}). As a group they do not speak like servants.</p>
<p class="muted">Check added after the first results: the {page_means[1]} heroines whose persona
is a page, boy, servant or clerk stand {sgn(page_means[0])} from their matched women on the
service axis, and the other {page_means[3]} stand {sgn(page_means[2])}. The direction fits
the reading; the split was not fixed in advance and is a lead, not a result.</p>

<h3>Moll Cutpurse</h3>
<p>Moll scores {sgn(moll['g'])} on the gender axis, lower than {1 - moll['pct_f']:.0%} of
women's parts and below the men's average. {moll['nb']:.0%} of her nearest tagged parts are
men's. She is in {clink(names, moll['cluster'])}. The part that puts on men's clothes without
pretending to be a man is the part that speaks as the men do.</p>

<h2>5. Characters</h2>
<blockquote>"{q_viola1}"<cite>Viola, <i>Twelfth Night</i> (corpus text, TCP A11954)</cite></blockquote>
<blockquote>"{q_viola2}"<cite>Viola, <i>Twelfth Night</i></cite></blockquote>
<blockquote>"{q_bell}"<cite>Bellario, <i>Philaster</i> (corpus text, TCP A06343, the edition of
1620)</cite></blockquote>
<blockquote>"{q_ros}"<cite>Rosalind, <i>As You Like It</i> (corpus text; the transcription
reads "men apparel")</cite></blockquote>
<blockquote>"{q_gal}"<cite>Galatea, <i>Gallathea</i> (corpus text, TCP A06619)</cite></blockquote>
<blockquote>"{q_moll}"<cite>Moll, <i>The Roaring Girl</i> (corpus text, TCP A07524)</cite></blockquote>
{C.QUOTE_NOTE}
{C.SLASH_NOTE}
<p>Viola speaks of her disguise to the audience and Bellario never does: the corpus text of
<i>Philaster</i> is the edition of 1620, and Bellario's speech of disclosure in the last act
is not in any speaker's text there. Viola scores {viola.g:.2f} on the gender axis and
Bellario {bell.g:.2f}. The six largest parts of the two plays:</p>
{table(["<i>Twelfth Night</i>", "Cluster", "<i>Philaster</i>", "Cluster"], cast_rows)}
<p>In both plays the heroine who serves as a page is placed in cluster {K4} and the lady she
serves or rivals in {clink(names, 12)}. The proposal took this for its main exhibit. It is true
of the recorded run; the refits do not keep Viola and Bellario together, so the exhibit
cannot carry a claim.</p>

<h2>6. Criticism</h2>
<blockquote>In the comedies, female rhetoricians &mdash; including Portia, Viola, and Rosalind
&mdash; are allowed to live happily ever after, but most of their public speaking is done
while disguised as men<cite>Katharine F. M. Musgrave, &ldquo;When Rhetoric Is a Lady&rdquo;
(2006), p. 7</cite></blockquote>
<blockquote>We know from the start that Cesario is Viola. [&hellip;] But in <i>Philaster</i>,
though we may guess through our experience with the habits of romantic tragi-comedy that
Bellario is a girl, her identity is carefully kept concealed.<cite>Madeleine Doran,
<i>Endeavors of Art</i> (1954), p. 328</cite></blockquote>
<blockquote>When this motif occurs in the drama or in the narrative fiction of this earlier
period, the audience or reader usually knows the identity of the &lsquo;boy&rsquo; from the
moment of the disguise. But there is at least one exception.<cite>Catherine Belsey, <i>The
Subject of Tragedy</i> (1985), p. 89; the exception is <i>Philaster</i></cite></blockquote>
<blockquote>it is widely agreed that Olivia&rsquo;s scenes with Cesario/Viola produce
distinctively intricate impressions of interaction between simulated selves<cite>Alan
Sinfield, <i>Faultlines</i> (1992), p. 67</cite></blockquote>
<p><b>Predictions.</b> If the heroines do most of their speaking as men, and if speaking as a
man changes the manner of the speech, their parts should stand toward the men's side of the
gender axis. Doran and Belsey divide the cases by what the audience knows: Viola's disguise is
open and Bellario's is kept from the audience. If the writing followed that difference, a
concealed heroine would be written as the boy she seems to be and would stand with the men's
parts. Sinfield's remark concerns a pair of speakers in one scene and predicts nothing about
likeness between them.</p>
<p><b>Observed.</b> The heroines do not stand toward the men's side. A disguised heroine is
written in the manner of women's parts, for the whole of her part taken together. The
division between open and concealed disguise is not visible as a rule: Bellario, the case
that Doran and Belsey both single out, has the most female manner of the {n_case}. Two other
concealed cases, Snap and Milisent, are written as boys. Olivia and Viola, partners in the
scenes Sinfield describes, are in different clusters.</p>

<h2>7. Evidence</h2>
<p>Part 3: the case table. Part 4: three tables and two figures. Part 5: one table. Every case with its scores
and the catalogue wording that put it on the list:
<a href="rq29_disguised_heroines.csv">rq29_disguised_heroines.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Not supported:</b> a position between the regions of women's and men's parts.</li>
<li><b>Not supported:</b> a region or cluster of the heroines' own. Both conditions that the
proposal set for a strong case fail.</li>
<li><b>Supported, and small:</b> heroines in different plays, by different authors, are more
alike than other women's parts of the same genre and length. Their average lies among the
young and constant women of cluster {K4}.</li>
<li><b>The whole part is one vector.</b> A heroine's speeches in disguise and out of it are
pooled. To compare Cesario and Viola directly, each stretch of speech would also need a label for
whether Viola is in disguise. <a href="rq34-change-within-a-play.html">RQ34</a> through
<a href="rq37-imitators-and-classification.html">RQ37</a> now measure successive pieces of speech in play order.</li>
<li><b>The kind of role.</b> Matched women share genre and length, not role. Many disguised
heroines are young lovers and leads of a love plot, and the matched women include mothers,
queens and bawds. The likeness among the heroines may belong to the young woman in love and
not to the disguise. A comparison with undisguised heroines of love plots would separate the
two, and needs a rule for naming them.</li>
<li><b>The gender tags.</b> They come from a rule applied to the catalogue line. In a random
sample of 200 tagged parts read for this batch, 3 tags were wrong. The axis built from them
tells women's parts from men's {auc_adj:.0%} of the time.</li>
<li><b>The list.</b> It depends on the catalogue's wording and on the speakers that could be
joined to a catalogue line. A disguised heroine whose line says nothing of the disguise
(Jessica) is not on it.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Case list fixed by a rule", f"Yes: {n_case} cases from the catalogue's wording, {n_hand} joined to their speakers by hand; cluster numbers were visible while the rule was written"),
    ("Tests fixed before they were run", "Yes: six tests; three checks added afterwards and marked"),
    ("Result clear of chance", f"The absence of a shift toward men's parts is clear (interval {sgn(R1['lo'])} to {sgn(R1['hi'])}); the likeness among heroines has p {pf(R3['p'])}"),
    ("Stable across clustering runs", "The grouping in cluster 4 is not: Viola and Bellario share a cluster in 0 of 5 refits. The tests of position and likeness do not use clusters"),
    ("Not explained by length, genre or author", "Length and genre are matched; the likeness holds between authors. The kind of role is not controlled"),
    ("Engages named criticism", "Yes: Musgrave, Doran, Belsey and Sinfield, quoted with pages"),
    ("Quotations checked", "Yes: play quotations against the corpus text, criticism against the page"),
], ("promising", "A clear negative answer to both halves of the question, on a list made by rule and tests fixed in advance, with one small positive result. For print it needs the comparison with undisguised heroines, and vectors for separate scenes to ask whether the disguised speeches differ."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq29_disguised_heroines.py</code> (with
<code>common.py</code> and the rank rule of <code>rq04_organizing_axes.py</code>).</li>
<li>Catalogue lines: Martin Wiggins with Catherine Richardson, <i>British Drama 1533&ndash;1642:
A Catalogue</i> (Oxford: Oxford University Press, 2012&ndash;), as carried in the project
table.</li>
<li>Criticism: Katharine F. M. Musgrave, &ldquo;When Rhetoric Is a Lady: Rhetorical Identity
and Shakespearean Female Characterization&rdquo; (MA thesis, Universit&eacute; de
Montr&eacute;al, 2006), p. 7. Madeleine Doran, <i>Endeavors of Art: A Study of Form in
Elizabethan Drama</i> (Madison: University of Wisconsin Press, 1954), p. 328. Catherine
Belsey, <i>The Subject of Tragedy: Identity and Difference in Renaissance Drama</i> (London:
Methuen, 1985), pp. 89&ndash;90. Alan Sinfield, <i>Faultlines: Cultural Materialism and the
Politics of Dissident Reading</i> (Berkeley: University of California Press, 1992), p. 67.</li>
</ul>"""
    C.page(SLUG, "Where do heroines in male disguise sit?", "RQ29", body, "RQ29")
    return locals()


if __name__ == "__main__":
    main()
