"""Case study — RQ24: the parts under 150 words as a layer of dramatic function.

Builds docs/case-studies/rq24-small-parts.html, docs/case-studies/rq24_small_parts.csv
(one row per small part) and docs/case-studies/rq24_small_parts_by_play.csv (one row per
play). Read-only with respect to data/.

Rules fixed in advance:
  plays        the plays left after duplicate editions are removed
               (data/edition_dedup__archetype.csv)
  part         one speaker in the play's speaker map (corpus build, stage 01). Group
               speakers (All, Both, Omnes and the like) and speech prefixes that the
               build could not resolve are not parts.
  small part   a part with fewer than 150 words in the play (the clustering threshold),
               in two bands:
     briefest  under 200 characters of speech. The build drops these, so they are not
               in the corpus; they are counted from the build record
               (data/corpus_master.xlsx, sheet "characters", status "dropped_short").
     short     200 characters or more and under 150 words: in the corpus, not clustered
  measures     for each play: the number of small parts; small parts as a share of all
               parts; the words of small parts as a share of the words of all parts
  name class   "function name": the name has a number (a digit or an ordinal), or every
               word of it is in ROLE_WORDS below (ranks, offices, trades, kin, age, sex,
               nation). Any other name is an "own name": personal names and the names
               of gods, places and abstractions. ROLE_WORDS was drawn up by reading
               every word used in the names of parts, before any count by date, genre
               or playhouse was made.
  nearest cluster  for short parts, which have vectors: the nearest of the 25 recorded
               cluster centres in the play-adjusted space
  factors      year (first performance, else catalogued year); genre class (classes
               with 20 or more plays); venue, from the catalogue's theatre field:
               indoor playhouse, outdoor playhouse, court, university (plays with one
               of these only); company: boy or adult (company families as in RQ20)
Tests fixed in advance (the unit is always the play):
  1. date     Spearman correlation of each measure with year, over all dated plays and
              over 1576 to 1642 (from the opening of the Theatre to the closing of the
              playhouses); means by decade (decades with 10 or more plays)
  2. genre    Kruskal-Wallis across genre classes; p also from shuffling genre labels
              among plays of the same decade
  3. venue and company   indoor against outdoor playhouse, boy against adult company:
              difference of means, p from shuffling labels among plays of the same
              decade
  4. joint    a linear model of the share of parts that are small on year, genre class
              and the logarithm of the play's word count (plays of 1576 to 1642 in the
              tested genre classes), with intervals from resampling plays
  5. composition   the share of small parts with a function name, by band and against
              larger parts; the same share per play (plays with 3 or more small parts)
              against year, genre, venue and company as in tests 1 to 3; the nearest
              cluster of short parts against the clusters of the larger parts; the
              association of nearest cluster with genre class and with decade
              (Cramér's V, p from shuffling whole plays)
  6. check on the count   unresolved speech prefixes under 150 words counted as parts

Usage:  python code/case_studies/rq24_small_parts.py
"""
from __future__ import annotations

import re
import warnings

import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr

import common as C
from common import tag, clink, table, who

SLUG = "rq24-small-parts"
MIN_PLAYS, MIN_DECADE = 20, 10
Y0, Y1 = 1576, 1642
N_PERM, N_BOOT = 5000, 5000

ROLE_WORDS = set("""
SERVANT SERVANTS MESSENGER MESSENGERS SOLDIER SOLDIERS GENTLEMAN GENTLEMEN OFFICER OFFICERS
BOY BOYS LORD LORDS LADY LADIES PAGE PAGES SERVINGMAN SERVINGMEN CAPTAIN CAPTAINS HERALD MAN
MEN WOMAN WOMEN PRIEST PRIESTS DRAWER DRAWERS SERGEANT SERGEANTS CITIZEN CITIZENS CONSTABLE
PORTER MAID TAILOR KEEPER KEEPERS GUARD JUDGE JUDGES WATCH WATCHMAN WATCHMEN OLD YOUNG WIFE
WIVES PRENTICE PRENTICES APPRENTICES AMBASSADOR AMBASSADORS SHEPHERD SHEPHERDS COURTIER NYMPH
NYMPHS SHERIFF SAILOR SAILORS FRIAR FRIARS GENTLEWOMAN SENATOR SENATORS CLERK EXECUTIONER
HUNTSMAN HUNTSMEN SON JAILER GAOLER PRISONER VOICE SCRIVENER SINGER QUEEN QUEENS CARDINAL
PHYSICIAN KNIGHT KNIGHTS GALLANT GALLANTS PARSON FIDDLER FIDDLERS DEVIL LIEUTENANT GOSSIP
MASTER MUSICIAN MUSICIANS DOCTOR DOCTORS SPIRIT SPIRITS MAYOR MAYORESS NURSE POST FRIEND
FRIENDS SCOUT HABERDASHER MOTHER FATHER NOBLES NOBLE NOBLEMAN NOBLEMEN VINTNER SHOEMAKER
WITNESS WITNESSES MURDERER MURDERERS HOSTESS HOST BUTLER BILLMAN BILLMEN BEADLE COUNTRYMAN
COUNTRYWOMAN WENCH WENCHES GROOM MADMAN CHILD CHILDREN PEOPLE SECRETARY FAIRY JUSTICE BISHOP
ARCHBISHOP USHER PLAYER MARSHAL CHAMBERLAIN THIEF THIEVES SEXTON NUN NUNS ANGEL MERCHANT
MERCHANTS PLEBEIAN COACHMAN PURSUIVANT JEWELLER BARBER LICTOR LICTORS POET POETS CUTPURSE
SURGEON CHIRURGEON PAINTER CARRIER CONCUBINE GHOST GHOSTS APPARITION BROTHER OSTLER PIRATE
SCHOOLBOY WAITING VILLAIN RUFFIAN RUFFIANS FRENCHMAN FRENCHWOMAN DAME NEIGHBOR NEIGHBOUR
NEIGHBOURS NOTARY ABBOT ABBESS UNIDENTIFIED PROLOGUE EPILOGUE CHORUS PRESENTER ECHO BEGGAR
BEGGARS APOTHECARY DUKE KING SUITOR SUITORS CONSPIRATOR PILGRIM TOWNSMAN BEARER ORACLE
FALCONER SELLER BALLAD WARDEN CHAMPION POOR PERFUMER MATE MALCONTENT SCHOLAR SCHOLARS BANDIT
WARDER LEGATE SCRIBE COUSIN CARPENTER CARPENTERS TRAVELLER DAUGHTER REBEL TURK TURKS PREACHER
HOUSEKEEPER ATTENDANT ATTENDANTS CRIER COURTESAN HANGMAN DWARF FLAMEN IRISHMAN SPANIARD
SPANIARDS ENGLISHMAN WELSHMAN CLOWN MILLER STEWARD PRINCE PRINCESS SLAVE GOVERNOR TAPSTER
GUNNER DUCHESS FOOTMAN PURITAN MISTRESS NUNTIUS TIPSTAFF MARINER MARINERS FISHERMAN CONSUL
PETITIONER ANCIENT GYPSY FRENCH ROMAN ENGLISH WELSH SPANISH GREEK EGYPTIAN RUSSIAN POLISH
TURKISH GERMAN NORTHERN PAWN WHITE BLACK ADMIRAL ADVOCATE AEDILE ANGLER ANOTHER ARMORER
BACHELOR BAILIFF BAWD BELLMAN BOATSWAIN BOTTLEMAN BROKER BURGHER BURGHERS BUYER CARMAN CARTER
CARTERS CATCHPOLE CHAMBERMAID CHURCHWARDEN COBBLER COLLECTOR CONJURER CONJUROR CORNCUTTER
COSTERMONGER COUNT COUNTESS CREDITOR CREDITORS CROWD CUSTOMERS CUTLER DAMSEL DANCER DANCERS
DEPUTY EMBROIDERER ENCHANTER ESQUIRE FAMILIST FELLOW FENCER FIENDS FOLLOWERS FOOL FORESTER
GARDENER GENERAL GIRL GOLDSMITH GUARDSMAN GUESTS HACKSTER HARPER HEADSMAN INTERPRETER JUGGLER
LACKEY LAWYER LICENTIATE LINENER LIVERYMAN MAGISTRATES MAKER MARQUESS MASON MATRON MILKMAID
MILLINER MINION MONK MONKS MOORS MOURNER MOWER MUFTI MUTE NOVICE NUNCIO NUNTIO OTHER OUTLAW
PALMER PANTLER PARITORS PASHA PASHAS PATRICIAN PEDLER PHILOSOPHER PIONERS POPE PRAECO
PRESIDENTS PRODIGAL PROJECTOR PROPHET PROTESTANT PURVEYOR PYGMY REVELLERS RINGERS ROGUE RUSTIC
RUSTICS SALTER SCOLD SEDANMAN SEMPSTER SENTINEL SENTRY SEWER SHIPMASTER SISTER SKIPPER SMITH
SOOTHSAYER SPURRIER SPY SQUIRE SUMNER SUMMONER SWAGGERER SWAINS SWORDMAN TIREMAN TRIBUNE
TRIBUNES TRULL TUTOR VARLET VETERAN WAITERS WATERMAN WHORE WHORES WIDOW WITCH WORKMEN ZANY
VOLSCE PICTS QUIRE ELVES COUNTRY TENOR TREBLE BASS CANTUS ALCHEMIST ARTIFICER ASTRONOMER
AUDITOR AUGUR AUTHOR BELDAMS BRAGGART BRIDE BURGOMASTER CAPUCHIN CHRONICLER COLLIER COLONEL
COOK COOKS CRIPPLE DAUPHIN DEBTOR EARL EMPEROR EMPRESS EUNUCH FARMER FERRYMAN GIANT
GRAVEDIGGER HACKNEYMAN HERMIT INFANTA INFORMER INTELLIGENCERS JANIZARIES JEWS MAGICIAN
MINISTER PEDANT POSTILION PREFECT PRINTER PROCTOR PROVOST PUPPETS SCHOOLMASTER SEARCHERS
SOLDAN SULTAN TAVERNER VICEROY VIRGINS VOTARIES WOODMEN WOOER YEOMAN SATYR TENANT PARDONER
LOVER USURER FACTOR PANDER MERCER TREASURER PROLOCUTOR LANDLORD POTTER NIECE UNCLE PROMOTER
PRIOR PRIORESS PLOWMAN CHANCELLOR HUSBAND BASTARD VICE NUTRICE ANCILLA SERVUS SERVA MERETRIX
SACERDOS JUDEX REX PAUPER MEDICUS POETA
""".split())
LINK_WORDS = set("OF THE TO A AND IN S ELDER YOUNGER".split())
ORDINALS = set("FIRST SECOND THIRD FOURTH FIFTH SIXTH SEVENTH EIGHTH NINTH TENTH".split())
MEASURES = [("n_small", "Small parts in the play"),
            ("share_parts", "Small parts as a share of all parts"),
            ("share_words", "Share of the play's words")]


def pf(p):
    """'= 0.006' or '< 0.001', to follow the letter p."""
    return "&lt; 0.001" if p < 0.001 else f"= {p:.3f}"


def pv(p):
    return "&lt; 0.001" if p < 0.001 else f"{p:.3f}"


def sgn(v, d=3):
    return f"{v:+.{d}f}".replace("-", "&minus;")


def pct(v, d=0):
    return f"{100 * v:.{d}f}%"


def name_class(name: str) -> str:
    """'function' or 'own' (rule in the header)."""
    words = re.findall(r"[A-Za-z]+|\d+", str(name).upper())
    if any(w.isdigit() or w in ORDINALS for w in words):
        return "function"
    rest = [w for w in words if w not in LINK_WORDS]
    return "function" if rest and all(w in ROLE_WORDS for w in rest) else "own"


def numbered(name: str) -> bool:
    words = re.findall(r"[A-Za-z]+|\d+", str(name).upper())
    return any(w.isdigit() or w in ORDINALS for w in words)


def venue_of(theater) -> str | None:
    """One venue class from the catalogue's theatre field, or None when the field is empty
    or names more than one of the four classes."""
    if not isinstance(theater, str) or not theater.strip():
        return None
    found = set()
    if "Indoor Professional" in theater:
        found.add("Indoor playhouse")
    if "Outdoor Professional" in theater:
        found.add("Outdoor playhouse")
    if "before the Court" in theater:
        found.add("Court")
    if "at University" in theater:
        found.add("University")
    return found.pop() if len(found) == 1 else None


def within_perm(values, labels, strata, stat, n=N_PERM, seed=0):
    """Null distribution of stat(values, labels) with labels shuffled inside strata."""
    rng = np.random.default_rng(seed)
    labels = np.asarray(labels, object)
    groups = [np.where(strata == s)[0] for s in pd.unique(strata)]
    out = np.empty(n)
    for i in range(n):
        lab = labels.copy()
        for g in groups:
            lab[g] = labels[rng.permutation(g)]
        out[i] = stat(values, lab)
    return out


def kw_stat(values, labels):
    groups = [values[labels == g] for g in pd.unique(labels)]
    return kruskal(*groups).statistic


def cramers_v(a, b) -> float:
    tab = pd.crosstab(pd.Series(a), pd.Series(b)).values.astype(float)
    n = tab.sum()
    exp = tab.sum(1, keepdims=True) * tab.sum(0, keepdims=True) / n
    chi2 = ((tab - exp) ** 2 / np.where(exp > 0, exp, 1)).sum()
    return float(np.sqrt(chi2 / (n * (min(tab.shape) - 1))))


def build_parts(t):
    """One row per part of every kept play: corpus rows plus the dropped briefest parts."""
    dd = pd.read_csv(C.config.DATA_DIR / "edition_dedup__archetype.csv")
    dup = set(dd.TCP[~dd.included_in_clustering])
    kept = t[~t.TCP.isin(dup)]
    a = pd.DataFrame({"TCP": kept.TCP.values, "name": kept.normalized_name.astype(str).values,
                      "n_words": kept.n_words.values, "character_id": kept.character_id.values,
                      "row": kept.index.values})
    a["band"] = np.where(a.n_words < 150, "short", "larger")
    sheet = pd.read_excel(C.config.DATA_DIR / "corpus_master.xlsx", sheet_name="characters")
    sheet = sheet[sheet.TCP.isin(set(kept.TCP))]
    b = sheet[(sheet.status == "dropped_short") & (sheet.name != "__crowd__")]
    b = pd.DataFrame({"TCP": b.TCP.values, "name": b.name.astype(str).values,
                      "n_words": b.n_words.values, "character_id": None, "row": -1,
                      "band": "briefest"})
    unres = sheet[sheet.status == "unresolved_excluded"]
    crowd = sheet[sheet.name == "__crowd__"]
    parts = pd.concat([a, b], ignore_index=True)
    parts["small"] = parts.band != "larger"
    parts["nclass"] = parts.name.map(name_class)
    parts["numbered"] = parts.name.map(numbered)
    return parts, unres, crowd, dup


def play_table(t, parts, dup):
    g = parts.groupby("TCP")
    pl = pd.DataFrame({
        "n_parts": g.size(),
        "n_small": g.small.sum(),
        "n_briefest": g.apply(lambda d: int((d.band == "briefest").sum())),
        "n_short": g.apply(lambda d: int((d.band == "short").sum())),
        "words": g.n_words.sum(),
        "words_small": g.apply(lambda d: int(d.n_words[d.small].sum())),
        "n_small_function": g.apply(lambda d: int(((d.nclass == "function") & d.small).sum())),
    })
    pl["share_parts"] = pl.n_small / pl.n_parts
    pl["share_words"] = pl.words_small / pl.words
    pl["fn_share"] = np.where(pl.n_small >= 3, pl.n_small_function / pl.n_small.clip(lower=1), np.nan)
    first = t[~t.TCP.isin(dup)].groupby("TCP").first()
    pl["title"] = first.title
    pl["year"] = first.yg
    pl["decade"] = (pl.year // 10 * 10)
    pl["genre_class"] = first.genre.map(C.genre_class)
    pl["venue"] = first.theater.map(venue_of)
    fam = first.company.map(C.company_family)
    pl["company_family"] = fam
    pl["company_type"] = fam.map(lambda f: None if not isinstance(f, str)
                                 else ("Boy company" if C.is_boy_company(f) else "Adult company"))
    return pl.reset_index()


def two_group(d, col, a, b, measure, seed=0, by_genre=False):
    """Difference of means a minus b. Labels are shuffled among plays of the same decade
    (and, with by_genre, the same genre class). 'expected' is the mean difference under
    that shuffling: what the dates (and genres) of the two groups give by themselves. p is
    two-sided, for the distance of the observed difference from the expected one."""
    d = d[d[col].isin([a, b]) & d.year.notna() & d[measure].notna()]
    if by_genre:
        d = d[d.genre_class.notna()]
    v, lab = d[measure].values.astype(float), d[col].values
    strata = d.decade.astype(int).astype(str).values
    if by_genre:
        strata = np.array([f"{x}|{g}" for x, g in zip(strata, d.genre_class.values)], object)
    stat = lambda vv, ll: vv[ll == a].mean() - vv[ll == b].mean()
    obs = stat(v, lab)
    null = within_perm(v, lab, strata, stat, seed=seed)
    exp = float(null.mean())
    p = (np.sum(np.abs(null - exp) >= abs(obs - exp)) + 1) / (len(null) + 1)
    return dict(a=float(v[lab == a].mean()), b=float(v[lab == b].mean()), diff=float(obs),
                expected=exp, p=float(p), na=int((lab == a).sum()), nb=int((lab == b).sum()))


def genre_test(d, classes, measure, seed=0):
    """Kruskal-Wallis across genre classes; p also with labels shuffled inside decades."""
    d = d[d.genre_class.isin(classes) & d[measure].notna()]
    kw = kruskal(*[d[measure][d.genre_class == g].values for g in classes])
    dd = d[d.year.notna()]
    v, lab, dec = dd[measure].values.astype(float), dd.genre_class.values, dd.decade.values
    obs = kw_stat(v, lab)
    null = within_perm(v, lab, dec, kw_stat, n=2000, seed=seed)
    return dict(H=float(kw.statistic), p=float(kw.pvalue), n=len(d),
                p_dec=float(C.perm_p(obs, null)), n_dec=len(dd))


def date_test(d, measure):
    d = d[d.year.notna() & d[measure].notna()]
    per = d[(d.year >= Y0) & (d.year <= Y1)]
    a, b = spearmanr(d.year, d[measure]), spearmanr(per.year, per[measure])
    return dict(all=(float(a[0]), float(a[1]), len(d)), per=(float(b[0]), float(b[1]), len(per)))


def joint_model(d, classes, measure="share_parts", base="Comedy", seed=0):
    d = d[d.year.between(Y0, Y1) & d.genre_class.isin(classes)].reset_index(drop=True)
    others = [g for g in classes if g != base]
    X = np.column_stack([np.ones(len(d)), (d.year.values - 1600) / 10.0,
                         np.log10(d.words.values)] +
                        [(d.genre_class.values == g).astype(float) for g in others])
    y = d[measure].values.astype(float)
    labels = ["(constant)", "Year, per decade", "Play length, per tenfold increase in words"] + \
             [f"{g}, against {base}" for g in others]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    rng = np.random.default_rng(seed)
    boots = np.empty((N_BOOT, X.shape[1]))
    for i in range(N_BOOT):
        idx = rng.integers(0, len(d), len(d))
        boots[i] = np.linalg.lstsq(X[idx], y[idx], rcond=None)[0]
    lo, hi = np.percentile(boots, [2.5, 97.5], axis=0)
    res = y - X @ beta
    r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return dict(labels=labels, beta=beta, lo=lo, hi=hi, n=len(d), r2=float(r2))


def analyse():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    parts, unres, crowd, dup = build_parts(t)
    pl = play_table(t, parts, dup)
    R = dict(t=t, sp=sp, names=names, parts=parts, pl=pl, unres=unres, crowd=crowd)

    gcount = pl.genre_class.value_counts()
    classes = [g for g, c in gcount.items() if c >= MIN_PLAYS]
    R["classes"] = classes
    dcount = pl.decade.value_counts()
    decades = sorted(d for d, c in dcount.items() if c >= MIN_DECADE)
    R["decades"] = decades

    # 1 date, 2 genre, 3 venue and company
    R["date"] = {m: date_test(pl, m) for m, _ in MEASURES + [("fn_share", ""), ("n_parts", ""), ("words", "")]}
    R["genre"] = {m: genre_test(pl, classes, m, seed=i) for i, (m, _) in
                  enumerate(MEASURES + [("fn_share", "")])}
    R["venue"] = {m: two_group(pl, "venue", "Indoor playhouse", "Outdoor playhouse", m, seed=i)
                  for i, (m, _) in enumerate(MEASURES + [("fn_share", "")])}
    R["company"] = {m: two_group(pl, "company_type", "Boy company", "Adult company", m, seed=i)
                    for i, (m, _) in enumerate(MEASURES + [("fn_share", "")])}
    R["length"] = {m: spearmanr(pl.words, pl[m]) for m, _ in MEASURES}
    # 4 joint model
    R["joint"] = joint_model(pl, classes)

    # 5 composition: nearest cluster of the short parts
    A, cent = sp["adj"], sp["centroids"]
    sh = parts[parts.band == "short"].copy()
    S = A[sh.row.values] @ cent.T
    sh["near"] = S.argmax(1)
    sh["near_sim"] = S.max(1)
    big = parts[parts.band == "larger"].copy()
    big["cluster"] = t.cluster.values[big.row.values]
    big["sim"] = t.centroid_sim.values[big.row.values]
    R["sh"], R["big"] = sh, big
    k = len(names)
    share_s = np.bincount(sh.near, minlength=k) / len(sh)
    share_b = np.bincount(big.cluster, minlength=k) / len(big)
    R["share_s"], R["share_b"] = share_s, share_b

    meta = pl.set_index("TCP")
    for d in (sh, big):
        d["genre_class"] = meta.genre_class.reindex(d.TCP).values
        d["decade"] = meta.decade.reindex(d.TCP).values

    def v_test(d, col, key, levels, seed=0, n=1000):
        d = d[d[key].isin(levels)]
        obs = cramers_v(d[col].values, d[key].values)
        rng = np.random.default_rng(seed)
        plays = d.TCP.unique()
        lab = d.groupby("TCP")[key].first().reindex(plays).values
        codes = pd.Categorical(d.TCP, categories=plays).codes
        null = np.empty(n)
        for i in range(n):
            null[i] = cramers_v(d[col].values, rng.permutation(lab)[codes])
        return dict(v=obs, p=float(C.perm_p(obs, null)), null=float(null.mean()), n=len(d),
                    plays=len(plays))

    R["v_genre_small"] = v_test(sh, "near", "genre_class", classes)
    R["v_decade_small"] = v_test(sh, "near", "decade", decades, seed=1)
    # the same for larger parts, on samples of the same size as the short parts
    rng = np.random.default_rng(5)
    vg, vd = [], []
    bg, bd = big[big.genre_class.isin(classes)], big[big.decade.isin(decades)]
    ng, nd = int(sh.genre_class.isin(classes).sum()), int(sh.decade.isin(decades).sum())
    for _ in range(200):
        a = bg.iloc[rng.choice(len(bg), ng, replace=False)]
        vg.append(cramers_v(a.cluster.values, a.genre_class.values))
        b = bd.iloc[rng.choice(len(bd), nd, replace=False)]
        vd.append(cramers_v(b.cluster.values, b.decade.values))
    R["v_genre_big"], R["v_decade_big"] = float(np.mean(vg)), float(np.mean(vd))

    # Checks added after the first results (not fixed in advance)
    allm = [m for m, _ in MEASURES] + ["fn_share"]
    R["venue_g"] = {m: two_group(pl, "venue", "Indoor playhouse", "Outdoor playhouse", m,
                                 seed=20 + i, by_genre=True) for i, m in enumerate(allm)}
    R["company_g"] = {m: two_group(pl, "company_type", "Boy company", "Adult company", m,
                                   seed=30 + i, by_genre=True) for i, m in enumerate(allm)}
    #   the make-up of short parts against the smallest clustered parts
    low = big[big.n_words < 300]
    share_low = np.bincount(low.cluster, minlength=k) / len(low)
    med = big.groupby("cluster").n_words.median().reindex(range(k)).values
    R["share_low"], R["med_words"], R["n_low"] = share_low, med, len(low)
    R["rho_len"] = spearmanr(med, share_s / share_b)
    R["rho_low"] = spearmanr(share_low, share_s)
    #   the commonest function names among small parts, by genre class
    sm = parts[parts.small].copy()
    sm["base"] = (sm.name.str.upper().str.replace(r"\d+", " ", regex=True)
                  .str.replace(r"\b(" + "|".join(ORDINALS) + r")\b", " ", regex=True)
                  .str.split().str.join(" "))
    sm["genre_class"] = meta.genre_class.reindex(sm.TCP).values
    sm["decade"] = meta.decade.reindex(sm.TCP).values
    R["sm"] = sm

    # 6 check: unresolved prefixes under 150 words counted as parts
    u = unres[unres.n_words < 150].groupby("TCP").size()
    chk = pl.copy()
    add = u.reindex(chk.TCP).fillna(0).values
    chk["n_small"] = chk.n_small + add
    chk["n_parts"] = chk.n_parts + add
    chk["share_parts"] = chk.n_small / chk.n_parts
    R["chk_date"] = {m: date_test(chk, m) for m in ("n_small", "share_parts")}
    R["chk_genre"] = {m: genre_test(chk, classes, m, seed=9) for m in ("n_small", "share_parts")}
    R["chk"] = chk
    return R


def short_title(x) -> str:
    return re.sub(r"\s*\(.*$", "", str(x)).strip()


def nice(name: str) -> str:
    n = re.sub(r"'S\b", "'s", str(name).title())
    return re.sub(r"(?<=\w) (The|Of|To|And|In|A)\b", lambda m: " " + m.group(1).lower(), n)


def points(v, d=0) -> str:
    """A difference between two shares, in percentage points."""
    x = round(100 * v, d)
    return f"{sgn(100 * v, d)} point{'' if abs(x) == 1 else 's'}"


def each_p(ps) -> str:
    """'p < 0.001 for each' when that is true of all, else the values in order."""
    if all(p < 0.001 for p in ps):
        return "p &lt; 0.001 for each"
    return "p " + ", ".join(pf(p) for p in ps)


NUMBER_WORDS = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]


def boot_ci(v, rng, n=N_BOOT):
    v = np.asarray(v, float)
    m = v[rng.integers(0, len(v), (n, len(v)))].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def main():
    R = analyse()
    t, names, parts, pl = R["t"], R["names"], R["parts"], R["pl"]
    sh, big, sm = R["sh"], R["big"], R["sm"]
    classes, decades = R["classes"], R["decades"]
    rng = np.random.default_rng(11)
    esc = C.esc

    # ------------------------------------------------------------ counts
    small = parts[parts.small]
    n_plays, n_parts, n_small = len(pl), len(parts), len(small)
    n_short, n_brief = int((parts.band == "short").sum()), int((parts.band == "briefest").sum())
    w_share = small.n_words.sum() / parts.n_words.sum()
    n_under_all = int((t.n_words < 150).sum())           # the register's figure: every edition
    fn_small = float((small.nclass == "function").mean())
    unres, crowd = R["unres"], R["crowd"]
    in_corpus = parts[parts.band != "briefest"]
    joined = int(t.raw_names.reindex(in_corpus.row.values).map(
        lambda r: len(set(re.findall(r"(?<![A-Za-z])(\d)(?=[\s\.,]|$)", str(r)))) >= 2).sum())

    band_rows = []
    for key, lab in [("briefest", "Briefest: under 200 characters (not in the corpus)"),
                     ("short", "Short: 200 characters or more, under 150 words"),
                     ("larger", "Larger: 150 words or more (the clustered parts)")]:
        d = parts[parts.band == key]
        band_rows.append([lab, f"{len(d):,}", f"{d.n_words.median():.0f}",
                          pct((d.nclass == "function").mean()), pct(d.numbered.mean())])

    # ------------------------------------------------------------ date
    dec_rows = []
    for d in decades:
        g = pl[pl.decade == d]
        dec_rows.append([f"{int(d)}s", len(g), f"{g.n_parts.mean():.1f}", f"{g.n_small.mean():.1f}",
                         f"{g.n_briefest.mean():.1f}", pct(g.share_parts.median()),
                         pct(g.share_words.median(), 1), pct(g.fn_share.mean())])
    line_dec = [d for d in decades if d >= 1580]
    L = pl[pl.decade.isin(line_dec)].groupby("decade")
    fig_line = C.line_svg({
        "all speaking parts": (np.array(line_dec), L.n_parts.mean().values),
        "small parts": (np.array(line_dec), L.n_small.mean().values),
        "briefest parts": (np.array(line_dec), L.n_briefest.mean().values),
    }, ylab="parts in a play (mean)", xlab="decade of first performance", fmt="{:.1f}")
    D = R["date"]
    d90, d30 = pl[pl.decade == 1590], pl[pl.decade == 1630]
    d60 = pl[pl.decade == 1560]

    # ------------------------------------------------------------ genre
    G = pl[pl.genre_class.isin(classes)]
    order = G.groupby("genre_class").share_parts.mean().sort_values(ascending=False).index.tolist()
    gen_rows, g_val, g_lo, g_hi = [], [], [], []
    for g in order:
        d = G[G.genre_class == g]
        lo, hi = boot_ci(d.share_parts.values, rng)
        g_val.append(d.share_parts.mean()); g_lo.append(lo); g_hi.append(hi)
        gen_rows.append([g, len(d), f"{d.n_parts.mean():.1f}", f"{d.n_small.mean():.1f}",
                         f"{pct(d.share_parts.mean())} ({pct(lo)} to {pct(hi)})",
                         pct(d.share_words.mean(), 1), f"{d.words.mean():,.0f}",
                         pct(d.fn_share.mean())])
    fig_gen = C.interval_svg(order, [100 * v for v in g_val], [100 * v for v in g_lo],
                             [100 * v for v in g_hi], fmt="{:.0f}%", left=110,
                             xlab="small parts as a share of all parts in a play (%)")
    GT = R["genre"]
    J = R["joint"]
    joint_rows = [[lab, sgn(100 * b + 0.0, 1), f"{sgn(100 * lo, 1)} to {sgn(100 * hi, 1)}"]
                  for lab, b, lo, hi in zip(J["labels"][1:], J["beta"][1:], J["lo"][1:], J["hi"][1:])]
    jd = dict(zip(J["labels"], zip(J["beta"], J["lo"], J["hi"])))
    n_hist = int((pl.genre_class == "History").sum())
    n_hist90 = int(((pl.genre_class == "History") & (pl.decade == 1590)).sum())

    # ------------------------------------------------------------ venue and company
    fmt = {"n_small": lambda v: f"{v:.1f}", "share_parts": lambda v: pct(v),
           "share_words": lambda v: pct(v, 1), "fn_share": lambda v: pct(v)}
    dfmt = {"n_small": lambda v: sgn(v, 1), "share_parts": lambda v: points(v),
            "share_words": lambda v: points(v, 1), "fn_share": lambda v: points(v)}
    mlab = dict(MEASURES + [("fn_share", "Small parts with a function name")])
    vc_rows = []
    for key, gkey, lab in [("venue", "venue_g", "Indoor playhouse against outdoor playhouse"),
                           ("company", "company_g", "Boy company against adult company")]:
        for i, m in enumerate(["n_small", "share_parts", "share_words", "fn_share"]):
            r, rg = R[key][m], R[gkey][m]
            vc_rows.append([f"<b>{lab}</b> ({r['na']} and {r['nb']} plays)" if i == 0 else "",
                            mlab[m], fmt[m](r["a"]), fmt[m](r["b"]), dfmt[m](r["diff"]),
                            dfmt[m](r["expected"]), pv(r["p"]), pv(rg["p"])])
    ven_rows = []
    for v in ["Indoor playhouse", "Outdoor playhouse", "Court", "University"]:
        d = pl[pl.venue == v]
        ven_rows.append([v, len(d), f"{d.n_parts.mean():.1f}", f"{d.n_small.mean():.1f}",
                         pct(d.share_parts.mean()), pct(d.share_words.mean(), 1),
                         f"{d.words.mean():,.0f}"])
    n_venue = int(pl.venue.isin(["Indoor playhouse", "Outdoor playhouse"]).sum())
    cm = pl[(pl.genre_class == "Comedy") & pl.year.between(1600, 1609) & pl.company_type.notna()]
    cm_b, cm_a = cm[cm.company_type == "Boy company"], cm[cm.company_type == "Adult company"]

    # ------------------------------------------------------------ names
    top = sm[sm.nclass == "function"].base.value_counts().head(12)
    cls_n = sm.genre_class.value_counts()
    name_cols = [g for g in ["Comedy", "Tragedy", "History", "Tragicomedy", "Romance", "Moral", "Masque"]
                 if g in classes]
    name_rows = []
    for nm, cnt in top.items():
        row = [nice(nm), cnt]
        for g in name_cols:
            k_ = int(((sm.base == nm) & (sm.nclass == "function") & (sm.genre_class == g)).sum())
            row.append(f"{100 * k_ / cls_n[g]:.1f}")
        name_rows.append(row)
    FN = R["date"]["fn_share"]

    # ------------------------------------------------------------ nearest cluster
    k = len(names)
    share_s, share_b, share_low, med = R["share_s"], R["share_b"], R["share_low"], R["med_words"]
    o = np.argsort(-share_s)
    cl_rows = [[clink(names, c), pct(share_s[c], 1), pct(share_low[c], 1), pct(share_b[c], 1),
                f"{med[c]:.0f}"] for c in o[:8]]
    top5 = o[:5]
    bottom = [c for c in o[::-1] if share_s[c] < 0.005]
    VG, VD = R["v_genre_small"], R["v_decade_small"]

    # ------------------------------------------------------------ plays
    P = pl.sort_values("n_small", ascending=False).head(8)
    play_rows = [[f"<i>{esc(short_title(r.title))}</i>" + (f" ({int(r.year)})" if pd.notna(r.year) else ""),
                  r.genre_class or "not given", r.n_parts, r.n_small, r.n_briefest,
                  pct(r.n_small_function / r.n_small)] for r in P.itertuples()]

    def cast(tcp):
        d = parts[(parts.TCP == tcp) & parts.small].sort_values("n_words", ascending=False)
        f = [nice(n) for n in d.name[d.nclass == "function"]]
        o_ = [nice(n) for n in d.name[d.nclass == "own"]]
        return len(d), f, o_
    cor_n, cor_f, cor_o = cast("A11954.26")
    jc_n, jc_f, jc_o = cast("A11954.30")
    old = pl[pl.TCP == "A08469"].iloc[0]

    docs_text = lambda cid: " ".join(C.speech(t, cid, 10 ** 6).split())

    def quote(cid, text):
        assert text.replace(" / ", " ") in docs_text(cid), f"quotation not in corpus text: {cid}"
        return text
    q_sooth = quote("A11954.30::SOOTHSAYER", "Caesar. Beware the Ides of March.")
    q_cato = quote("A11954.30::CATO", "I will proclaim my name about the Field. / I am the Son of Marcus "
                   "Cato, hoe. / A Foe to Tyrants, and my Countries Friend.")
    q_m1 = quote("A68931::MESSENGER", "Madame, I bring you news from Ireland, / The wild Onele my lord, is up "
                 "in Arms,")
    q_m2 = quote("A68931::MESSENGER", "O fly my Lord, the rebels are entered Southwark, and have almost won "
                 "the bridge,")
    w_of = lambda cid: int(t.n_words[t.character_id == cid].iloc[0])

    # ------------------------------------------------------------ files
    meta = pl.set_index("TCP")
    out = small.copy()
    out["title"] = meta.title.reindex(out.TCP).values
    out["year"] = meta.year.reindex(out.TCP).values
    out["genre_class"] = meta.genre_class.reindex(out.TCP).values
    near = sh.set_index(sh.index).near.reindex(out.index)
    out["nearest_cluster"] = near.astype("Int64")
    out["nearest_cluster_name"] = near.map(lambda c: names[int(c)] if pd.notna(c) else "")
    out = out.rename(columns={"n_words": "words", "nclass": "name_class"})
    out[["TCP", "title", "year", "genre_class", "name", "words", "band", "name_class", "numbered",
         "nearest_cluster", "nearest_cluster_name"]].sort_values(["TCP", "words"], ascending=[True, False]
         ).to_csv(C.OUT_DIR / "rq24_small_parts.csv", index=False)
    pl[["TCP", "title", "year", "decade", "genre_class", "venue", "company_family", "company_type",
        "words", "n_parts", "n_small", "n_briefest", "n_short", "share_parts", "share_words",
        "n_small_function", "fn_share"]].round(4).to_csv(
        C.OUT_DIR / "rq24_small_parts_by_play.csv", index=False)

    CH = R["chk_date"]
    rho = lambda x: sgn(x[0], 2)
    hist_n = pl[pl.genre_class == "History"].n_small.mean()
    com_n = pl[pl.genre_class == "Comedy"].n_small.mean()

    sp_ = D["share_parts"]["per"]
    assert (f"{sp_[0]:.2f}", f"{sp_[1]:.3f}") == ("-0.09", "0.060"), sp_                       # "falls less clearly"
    assert D["n_small"]["per"][1] < 0.001 and D["n_parts"]["per"][1] < 0.001 and D["n_small"]["per"][2] == 410
    assert D["words"]["per"][1] > 0.05 and f"{D['share_words']['per'][1]:.3f}" == "0.022"
    assert jd["Year, per decade"][1] < 0 < jd["Year, per decade"][2] and J["n"] == 351          # "no trend with date"
    assert GT["n_small"]["p_dec"] < 0.001 and f"{R['company_g']['n_small']['p']:.3f}" == "0.007"
    assert (f"{hist_n:.1f}", f"{com_n:.1f}", f"{d90.n_small.mean():.1f}", f"{d30.n_small.mean():.1f}") == ("14.9", "6.6", "11.0", "5.6")
    NOTE = ("The plays of this study are grouped by date, genre class and company, which come from the catalogue "
            f"records. {D['n_small']['per'][2]} plays of {Y0} to {Y1} have a date, where 403 had, and {J['n']} of them "
            "are in the genre classes of the joint model (346). Means, shares and p values moved a little: for "
            f"example, a history has {hist_n:.1f} small parts on average (15.3 before), and the boy companies' plays "
            f"have fewer small parts at p {pf(R['company_g']['n_small']['p'])} (p = 0.006). One p moved across the 5% "
            f"line: the share of parts that are small falls with date at {rho(sp_)}, p {pf(sp_[1])}, where it was "
            "&minus;0.10, p = 0.048. The page said before, and says now, that this share falls less clearly than the "
            "number of small parts, and not at all once genre and play length are allowed for. In the finding the "
            "number of small parts in the 1630s prints 5.6, where it printed 5.7. No reading changed.")

    body = f"""
<div class="finding"><b>Finding.</b> The first claim holds for about half of the layer, and
the second holds for genre. The parts under 150 words are {pct(n_small / n_parts)} of all
speaking parts and speak {pct(w_share, 1)} of the words. {pct(fn_small)} of them have a
function name (Servant, 1 Gentleman); the others have names of their own. The size of the
layer depends most on genre: a history has {hist_n:.1f} small parts on average and a comedy
{com_n:.1f}, and the genre classes also differ among plays of the same decade
(p {pf(GT['n_small']['p_dec'])}). The number of small parts in a play falls after the 1590s,
from {d90.n_small.mean():.1f} to {d30.n_small.mean():.1f} in the 1630s, as casts get smaller;
with genre and play length allowed for, their share of the cast has no trend with date. Plays
for the boy companies have fewer small parts than plays for the adult companies of the same
decade and genre class ({R['company']['n_small']['a']:.1f} against
{R['company']['n_small']['b']:.1f}; p {pf(R['company_g']['n_small']['p'])}). The comparison of
playhouses rests on {n_venue} plays. The cluster nearest to a short part follows the part's
length, so the clusters are not evidence about what these parts do.</div>
{C.records_note(NOTE, now=("from 11.0 to 5.6 in the 1630s",))}

<h2>1. Question and claim</h2>
<p><b>RQ24 (status OPEN):</b> "The 2,299 roles under 150 words (median 79) as a layer of pure
dramatic function: does the size and composition of the functionary economy change with
playhouse, genre, or decade?"</p>
<p><b>Claims tested.</b> First, that the parts under 150 words are parts of pure function:
servants, messengers and numbered gentlemen with no identity of their own. Second, that the
number of such parts in a play, and the kinds of part among them, differ by playhouse, genre
or decade. Counts against the first: many small parts with names of their own. Counts against
the second: no difference between plays of different kinds or dates.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Methods</b>: the site says that characters speaking fewer than 150 words are left out
of the clustering. They are not on the map and have no character pages.</li>
<li><b>Cluster page</b> {clink(names, 16)}: sort its roster by words, smallest first. These
are among the smallest parts the site shows, and they give an idea of the parts just below
the line.</li>
<li>The site shows nothing below 150 words. This study counts those parts from the corpus
and from the record of the corpus build:
<a href="rq24_small_parts.csv">rq24_small_parts.csv</a> (every small part) and
<a href="rq24_small_parts_by_play.csv">rq24_small_parts_by_play.csv</a> (every play).</li>
</ol>

<h2>3. Case selection rule</h2>
<p>All {n_plays} plays that remain when duplicate editions are removed. A part is one speaker
in the play's speaker map. A small part has fewer than 150 words in the play. Small parts are
of two kinds. The <b>short</b> parts have 200 characters of speech or more; they are in the
corpus, with a median of {parts.n_words[parts.band == 'short'].median():.0f} words. The
<b>briefest</b> parts have under 200 characters, a median of
{parts.n_words[parts.band == 'briefest'].median():.0f} words; the corpus build dropped them, and
they are counted here from its record.</p>
<p>The register's figure of {n_under_all:,} is the number of short parts in every edition.
{n_under_all - n_short} of them are in duplicate editions, which leaves {n_short:,}. With the
{n_brief:,} briefest parts the layer has {n_small:,} parts.</p>
<p><b>Names.</b> A part has a <b>function name</b> when its name has a number (1 Gentleman,
Second Soldier) or is made only of words for rank, office, trade, kin, age, sex or nation
(Servant, Messenger, Old Woman, Frenchman). Any other name counts as a name of its own:
personal names, and the names of gods, places and abstractions. The word list is in the
script.</p>
<p><b>Factors.</b> Year of first performance; genre class (the {len(classes)} classes with
{MIN_PLAYS} or more plays); venue, where the catalogue names one kind only; boy or adult
company.</p>
<p class="muted">What the count cannot see. It follows the speech prefixes of the printed
text, as the corpus build mapped them to speakers. Parts with no speech are not counted. All
speeches under one function name are one part, so the several messengers of a play are one
Messenger. {joined} parts in the corpus join speakers that the printed text numbers apart: the
three queens of <i>The Two Noble Kinsmen</i> are one part, Queens. Two persons with the same
name are joined: Cinna the conspirator and Cinna the poet
in <i>Julius Caesar</i>. Not counted as parts: {len(crowd)} group speakers (All, Both, Omnes),
with {int(crowd.n_words.sum()):,} words, and {len(unres)} speech prefixes that the build could
not resolve, with {int(unres.n_words.sum()):,} words.</p>

<h2>4. Results {tag('new')}</h2>
<h3>The size of the layer</h3>
<p>The {n_plays} plays have {n_parts:,} speaking parts. {n_small:,} of them, {pct(n_small / n_parts)},
are small parts, and they speak {pct(w_share, 1)} of the words. A play has
{pl.n_small.mean():.1f} small parts on average among {pl.n_parts.mean():.1f} parts;
{int((pl.n_small == 0).sum())} plays have none.</p>
{table(["Kind of part", "Parts", "Median words", "With a function name", "With a number"], band_rows, num=(1, 2, 3, 4))}
<p>{pct(fn_small)} of the small parts have a function name. The share falls as parts grow, but
a third of the briefest parts and more than half of the short parts have names of their
own.</p>

<h3>Date</h3>
<p>Parts in a play, by decade of first performance, 1580s to 1630s:</p>
<div class="fig">{fig_line}</div>
{table(["Decade", "Plays", "Parts in a play (mean)", "Small parts (mean)", "Of them briefest (mean)", "Small parts as a share of all parts (median)", "Share of the play's words (median)", "Small parts with a function name (mean)"], dec_rows, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Decades with {MIN_DECADE} or more plays. The two shares are medians, because
a few short masques and pageants in which small parts speak most of the words would raise a
mean. The last column is the mean over plays with 3 or more small parts.</p>
<p>From {Y0} (the year the Theatre opened) to {Y1} (the year the playhouses closed), the
number of small parts in a play falls: {d90.n_small.mean():.1f} in the 1590s,
{d30.n_small.mean():.1f} in the 1630s (rank correlation with year {rho(D['n_small']['per'])},
p {pf(D['n_small']['per'][1])}, {D['n_small']['per'][2]} plays). The whole cast falls at the same
time, from {d90.n_parts.mean():.1f} parts to {d30.n_parts.mean():.1f}
({rho(D['n_parts']['per'])}, p {pf(D['n_parts']['per'][1])}), while plays do not get shorter
({rho(D['words']['per'])}, p {pf(D['words']['per'][1])}). The share of parts that are small
falls less clearly: a median of {pct(d90.share_parts.median())} in the 1590s and
{pct(d30.share_parts.median())} in the 1630s ({rho(D['share_parts']['per'])},
p {pf(D['share_parts']['per'][1])}). The share of the words that small parts speak falls from a
median of {pct(d90.share_words.median(), 1)} to {pct(d30.share_words.median(), 1)}
({rho(D['share_words']['per'])}, p {pf(D['share_words']['per'][1])}).</p>
<p>The plays of the 1560s are a different case: {d60.n_small.mean():.1f} small parts in a play,
a median of {pct(d60.share_parts.median())} of the parts. Over all dated plays the number of small parts shows
no trend ({rho(D['n_small']['all'])}, p {pf(D['n_small']['all'][1])}, {D['n_small']['all'][2]} plays).</p>

<h3>Genre</h3>
<p>Small parts as a share of all parts in a play, with 95% intervals:</p>
<div class="fig">{fig_gen}</div>
{table(["Genre class", "Plays", "Parts in a play", "Small parts", "Small parts as a share of all parts (95% interval)", "Share of the play's words", "Words in a play", "Small parts with a function name"], gen_rows, num=(1, 2, 3, 4, 5, 6, 7))}
<p class="muted">Means over the plays of each class.</p>
<p>Genre is the clearest factor. The classes differ in the number of small parts, in their
share of the parts and in their share of the words (Kruskal-Wallis,
{each_p([GT[m]['p'] for m in ('n_small', 'share_parts', 'share_words')])}). Each difference
remains when genre labels are shuffled only among plays of the same decade
({each_p([GT[m]['p_dec'] for m in ('n_small', 'share_parts', 'share_words')])}). A history has
more than twice as many small parts as a comedy. A masque has few parts, and almost half of
them are small.</p>
<p><b>Date, genre and play length together.</b> A linear model of the share of parts that are
small, for the {J['n']} plays of {Y0} to {Y1} in these classes:</p>
{table(["Term", "Change in the share, in points", "95% interval"], joint_rows, num=(1, 2))}
<p>With genre and play length allowed for, the share has no trend with date
({sgn(100 * jd['Year, per decade'][0], 1)} points a decade, interval
{sgn(100 * jd['Year, per decade'][1], 1)} to {sgn(100 * jd['Year, per decade'][2], 1)}). The fall
after the 1590s in the table above goes with the change in the kinds of play: {n_hist90} of the
{n_hist} histories are of the 1590s. Histories and tragedies keep their larger shares against
comedies of the same date and length. The model explains {pct(J['r2'])} of the variation
between plays.</p>

<h3>Playhouse and company</h3>
{table(["Venue", "Plays", "Parts in a play", "Small parts", "Small parts as a share of all parts", "Share of the play's words", "Words in a play"], ven_rows, num=(1, 2, 3, 4, 5, 6))}
<p class="muted">The catalogue names a venue of one kind for
{int(pl.venue.notna().sum())} of the {n_plays} plays, and a playhouse for {n_venue}.</p>
{table(["Comparison", "Measure", "First group", "Second group", "Difference", "Difference expected from the dates alone", "p", "p with genre also held"], vc_rows, num=(2, 3, 4, 5, 6, 7))}
<p class="muted">The expected difference is the mean difference when labels are shuffled among
plays of the same decade; p is for the distance of the observed difference from it. The last
column was added after the first results: labels are shuffled among plays of the same decade
and the same genre class.</p>
<p>Plays for the outdoor playhouses have more small parts than plays for the indoor
playhouses, beyond what their dates and genres give, and their small parts speak a larger
share of the words. In the share of parts the difference is not clear of chance. Plays for
the boy companies have fewer small parts than plays for the adult companies of the same
decade and genre class, on every measure of size.</p>
<p>The small parts of the boy companies' plays less often have function names
({pct(R['company']['fn_share']['a'])} against {pct(R['company']['fn_share']['b'])}). The
difference is not found in the largest group that can be compared, the comedies of
1600 to 1609 ({pct(cm_b.fn_share.mean())} in {len(cm_b)} boy-company comedies,
{pct(cm_a.fn_share.mean())} in {len(cm_a)} adult-company comedies); it comes from the other
genres and from the 1580s and 1590s.</p>

<h3>Which functions</h3>
<p class="muted">Description added after the first results. The twelve commonest function
names among small parts, with numbers taken off the name (1 Servant and 2 Servant both count
under Servant). The genre columns give parts with that name in every 100 small parts of the
class.</p>
{table(["Function name", "Small parts"] + [f"{g} ({cls_n[g]})" for g in name_cols], name_rows, num=tuple(range(1, 2 + len(name_cols))))}
<p>The function names follow the genre. Soldiers and captains belong to tragedy and history,
boys and servingmen to comedy, and the chorus to masque and tragedy. Servants and messengers
are common in comedy, tragedy, history, tragicomedy and romance, and absent from the moral
plays and masques.</p>
<p>The share of small parts with function names rises with date, from
{pct(d60.fn_share.mean())} in the 1560s to {pct(pl[pl.decade == 1600].fn_share.mean())} in the
1600s (rank correlation with year over {Y0} to {Y1}: {rho(FN['per'])}, p {pf(FN['per'][1])},
{FN['per'][2]} plays). It differs by genre class (Kruskal-Wallis p {pf(GT['fn_share']['p'])};
within decades p {pf(GT['fn_share']['p_dec'])}): highest in tragicomedy, lowest in masques
and moral plays, where a small part is more often a god or an abstraction.</p>

<h3>Where the short parts fall among the clusters</h3>
<p>The {n_short:,} short parts have vectors in the speech space, so each can be given the
nearest of the 25 cluster centres.</p>
{table(["Nearest cluster", "Share of short parts", "Share of clustered parts of 150 to 299 words", "Share of all clustered parts", "Median words of the cluster's parts"], cl_rows, num=(1, 2, 3, 4))}
<p>Five clusters take {pct(share_s[top5].sum())} of the short parts; the same five hold
{pct(share_b[top5].sum())} of the clustered parts. {NUMBER_WORDS[len(bottom)]} clusters take almost none
({", ".join(clink(names, c) for c in bottom)}: together {pct(share_s[bottom].sum(), 1)} of short
parts against {pct(share_b[bottom].sum())} of clustered parts).</p>
<p class="muted">Check added after the first results. This pattern follows part length more
than function. The short parts fall where the smallest clustered parts fall: over the 25
clusters, the rank correlation between a cluster's share of short parts and its share of
clustered parts of 150 to 299 words is {R['rho_low'][0]:.2f}. The clusters that take most short
parts are the clusters whose own parts are shortest (rank correlation between the median
length of a cluster's parts and its share of short parts relative to its size:
{sgn(R['rho_len'][0], 2)}). A cluster's name describes its larger parts and should not be
read as a description of the short parts placed near it.</p>
<p>The nearest cluster of a short part is weakly linked to the genre class of its play
(Cramér's V {VG['v']:.2f}, against {VG['null']:.2f} when genre labels are shuffled between
plays; p {pf(VG['p'])}; {R['v_genre_big']:.2f} for larger parts in samples of the same size).
It is not linked to the decade (V {VD['v']:.2f} against {VD['null']:.2f}; p {pf(VD['p'])}).</p>

<h3>A check on the count</h3>
<p>With the {int((unres.n_words < 150).sum())} unresolved speech prefixes under 150 words
counted as small parts, the results stand: the number of small parts against year over
{Y0} to {Y1} is {rho(CH['n_small']['per'])} (p {pf(CH['n_small']['per'][1])}), and the genre
classes still differ (p {pf(R['chk_genre']['n_small']['p'])} for the number,
p {pf(R['chk_genre']['share_parts']['p'])} for the share). The fall in the share of parts is no
longer clear of chance ({rho(CH['share_parts']['per'])}, p {pf(CH['share_parts']['per'][1])}).</p>

<h2>5. Plays and parts</h2>
<p>The eight plays with the most small parts:</p>
{table(["Play", "Genre class", "Speaking parts", "Small parts", "Of them briefest", "Small parts with a function name"], play_rows, num=(2, 3, 4, 5))}
<p><b>Two Roman tragedies by one author.</b> <i>Coriolanus</i> has {cor_n} small parts and every
one has a function name: {", ".join(cor_f[:10])} and {len(cor_f) - 10} more.
<i>Julius Caesar</i> has {jc_n}, and {len(jc_o)} of them have names of their own:
{", ".join(jc_o)}. The other {len(jc_f)} are {", ".join(jc_f)}. Most of the names in
<i>Julius Caesar</i> are those of historical persons. Whether a small part is named depends
on the source and on the dramatist's choice as well as on the kind of play.</p>
<p>A small part with a function name, the Soothsayer of <i>Julius Caesar</i>
({w_of('A11954.30::SOOTHSAYER')} words in the corpus text):</p>
<blockquote>{q_sooth}<cite>Soothsayer, <i>Julius Caesar</i> (corpus text, TCP A11954)</cite></blockquote>
<p>A small part with a name of its own in the same play, Cato
({w_of('A11954.30::CATO')} words), whose business in the scene is to say who he is:</p>
<blockquote>{q_cato}<cite>Cato, <i>Julius Caesar</i> (corpus text, TCP A11954)</cite></blockquote>
<p>One function name can cover several persons. The Messenger of <i>2 Henry the Sixth</i>
({w_of('A68931::MESSENGER')} words) brings news in different scenes, and is counted as one
part:</p>
<blockquote>{q_m1}<cite>Messenger, <i>2 Henry the Sixth</i> (corpus text, TCP A68931)</cite></blockquote>
<blockquote>{q_m2}<cite>Messenger, later in the same play</cite></blockquote>
{C.QUOTE_NOTE}
{C.SLASH_NOTE}

<h2>6. Criticism</h2>
<blockquote>Characters also often serve primarily didactic, narrative, practical, or aesthetic
functions: reinforcing central moral, political, or stylistic elements of the narrative;
offering exposition or narrating plot developments; providing or removing props, sounds, and
bodies to propel and resolve play actions.<cite>Lara Bovilsky, &ldquo;Poor Painted
Shadows&rdquo; (2021), p. 180</cite></blockquote>
<blockquote>Nor was realism the only popular narrative mode: characters might stand for types
of people, their faculties and social institutions, or structuring elements of experience at
the macro scale of allegorical drama (e.g., &ldquo;Rumor,&rdquo; &ldquo;Revenge,&rdquo; or
&ldquo;Time&rdquo;) as well as in more low-key portrayals of quasi-&ldquo;individuals&rdquo;
who perform representative examples of professions (e.g., &ldquo;Cobbler&rdquo; or
&ldquo;Scrivener&rdquo;), ranks of society (e.g., &ldquo;Lord&rdquo; or
&ldquo;Gentleman&rdquo;), sociopolitical identifications (e.g., &ldquo;Citizen&rdquo;), or
members of nations (e.g., &ldquo;Dutchman&rdquo;).<cite>Bovilsky, p. 180</cite></blockquote>
<blockquote>Sharers were different from hired men: these were also actors and they might have
a long association with a group of players, but they lacked a stake in the company&rsquo;s
assets and were entrusted only with minor roles.<cite>Bart van Es, <i>Shakespeare in
Company</i> (2013), p. 103</cite></blockquote>
<blockquote>The play has sixty-nine parts and thus requires exceptional doubling for a
company of around fourteen performers.<cite>van Es, p. 135, on <i>1 Sir John
Oldcastle</i></cite></blockquote>
<p><b>Predictions.</b> Bovilsky's professions, ranks, identifications and nations are the
kinds of function name counted here; her account predicts many such parts, in Shakespeare as
elsewhere. Van Es ties minor roles to the hired men of an adult company and the number of
parts to doubling, which predicts that the layer of small parts depends on the kind of
company. M. C. Bradbrook's first and second gentlemen, quoted in
<a href="rq23-lead-and-cast.html">RQ23</a>, are numbered parts of this kind.</p>
<p><b>Observed.</b> The function names are there in number, but they are only half of the
layer: {pct(1 - fn_small)} of small parts have names of their own. The company matters: the
boy companies' plays have fewer small parts. Van Es's play is fourth in the table above. He
gives it sixty-nine parts, citing the Malone Society edition of 1908; the corpus build finds
{old.n_parts} speaking parts, {old.n_small} of them small. The two counts need not agree,
because the build counts only speakers with speech prefixes and joins some of them. Bovilsky
notes (p. 204, note 8) that M. M. Mahood's
<i>Playing Bit Parts in Shakespeare</i> &ldquo;is a rare example of a broad investigation&rdquo;
of such parts; the count given here covers {n_plays} plays by all dramatists.</p>

<h2>7. Evidence</h2>
<p>Part 4: eight tables and two figures. Part 5: one table. Every small part:
<a href="rq24_small_parts.csv">rq24_small_parts.csv</a>. Every play:
<a href="rq24_small_parts_by_play.csv">rq24_small_parts_by_play.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported in part:</b> a layer of pure function. About half of the small parts are
named by office or kind. The rest have names of their own.</li>
<li><b>Supported:</b> the size of the layer changes with genre.</li>
<li><b>Supported in part:</b> it changes with date. From the 1590s plays have fewer small
parts, and fewer parts of every size. The share of parts that are small falls less clearly,
and not at all once genre is allowed for.</li>
<li><b>Supported in part:</b> it changes with company and playhouse. The boy companies' plays
have fewer small parts. The outdoor playhouses' plays have more, but a playhouse is known for
{n_venue} plays only.</li>
<li><b>Speech prefixes.</b> The count follows the printed text. A printer who sets
&ldquo;1&rdquo; and &ldquo;2&rdquo; where another sets &ldquo;All&rdquo; makes more parts. A
difference between decades or genres could be in part a difference in how plays were
printed.</li>
<li><b>The speaker map.</b> Parts under one function name are joined, and parts without
speech are missed (see part 3). Both make the count too low, and more so in plays with many
messengers and soldiers.</li>
<li><b>Play length.</b> Masques are short, which raises the shares for that class. The joint
model allows for length.</li>
<li><b>The line at 150 words.</b> It is the line the clustering used. The two kinds of small
part are given apart in the tables so that a reader can draw the line lower.</li>
<li><b>Clusters.</b> The cluster nearest a short part depends on its length. The site is
right to leave these parts out of the map.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Rules, measures and tests fixed before looking", "Yes; three checks and one description added afterwards and marked"),
    ("Result clear of chance", f"Genre: yes (p {pv(GT['n_small']['p'])}, also within decades). Date: the number of small parts falls from the 1590s ({rho(D['n_small']['per'])}); their share of the cast does not clearly change"),
    ("Holds with other factors allowed for", f"Genre holds with date and play length. Company holds with date and genre. Playhouse rests on {n_venue} plays"),
    ("Independent of the cluster solution", "Yes for size and names, which use no clusters. The nearest-cluster result follows part length and is not used as evidence"),
    ("Count checked against another source", "No. The count follows speech prefixes and the corpus build's speaker map. The role lists of the catalogue would be the check"),
    ("Engages named criticism", "Yes: Bovilsky and van Es, quoted with pages"),
], ("promising", "Clear answers on size from tests fixed in advance: genre is the main factor, the layer shrinks with the cast after the 1590s, and the boy companies' plays have fewer small parts. The claim of pure function holds for half of the layer. The count needs a check against the catalogue's role lists before the figures are used in print."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq24_small_parts.py</code> (with <code>common.py</code>).
It reads the corpus, the record of duplicate editions
(<code>data/edition_dedup__archetype.csv</code>) and the record of the corpus build
(<code>data/corpus_master.xlsx</code>, sheet <code>characters</code>).</li>
<li>Criticism: Lara Bovilsky, &ldquo;Poor Painted Shadows: &lsquo;Non-Shakespearean&rsquo;
Characterization in Shakespeare,&rdquo; <i>Journal for Early Modern Cultural Studies</i> 21.2
(2021): 178&ndash;209, p. 180 and p. 204, note 8. Bart van Es, <i>Shakespeare in Company</i>
(Oxford: Oxford University Press, 2013), pp. 103 and 135. M. C. Bradbrook, <i>Themes and
Conventions of Elizabethan Tragedy</i> (Cambridge: Cambridge University Press, 1935; reprinted
1966), pp. 58&ndash;59.</li>
</ul>"""
    C.page(SLUG, "Do the small parts change with genre, date or playhouse?", "RQ24", body, "RQ24")


if __name__ == "__main__":
    main()
