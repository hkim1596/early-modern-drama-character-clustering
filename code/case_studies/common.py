"""Shared code for the research case studies (docs/case-studies/).

Every case-study script imports this module. It is read-only with respect to
the project data: it reads
  data/character_documents.csv(.gz), data/embeddings.npy,
  data/cluster_xy_table__archetype.csv, data/cluster_names__archetype.json
and never writes to data/.

What it provides
  load()            the character table and the two measurement spaces
                    (play-adjusted = the stage-04 clustering space, checked
                    against the recorded run; unadjusted = stored L2 embeddings)
  role_entry()      a character's own line in the Wiggins "Roles" list that is
                    joined to each play in the project table
  gender_of()       female / male / unknown from that line (rule below)
  page()            writes a case-study page in the site shell
  who(), clus(), tag(), table(), bars_svg(), strength_table()  HTML helpers
"""
from __future__ import annotations

import difflib
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:  # pandas 3 infers a strict string dtype that the shared utils do not expect
    pd.set_option("future.infer_string", False)
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
import config  # noqa: E402

OUT_DIR = ROOT / "docs" / "case-studies"
RUN = "2026-07-07 run (k=25, seed 42, 6,466 clustered characters)"


def _load_stage(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "code" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


c4 = _load_stage("stage04", "04_cluster.py")
s7 = _load_stage("stage07", "07_generate_site.py")
esc = s7.esc


# ----------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------
META_COLS = ["character_id", "TCP", "normalized_name", "display_name", "raw_names",
             "n_words", "cluster", "centroid_sim", "x", "y", "roles", "plot",
             "Stage Directions and Speech Prefixes", "authors_display",
             "genre_brit_display", "genre_annals_display", "genre_wiggins",
             "company_first_performance_brit_display",
             "company_first_performance_annals_display", "theater", "theater_type",
             "total_editions", "date_first_performance", "year",
             "Author"]          # catalogue author as given in the table (read only)

_CACHE: dict = {}


def _year(series: pd.Series) -> pd.Series:
    v = pd.to_numeric(series, errors="coerce")
    need = v.isna() & series.notna()
    v[need] = pd.to_numeric(series[need].astype(str).str.extract(r"(\d{4})")[0],
                            errors="coerce")
    return v


RECORDS = config.DATA_DIR / "catalogue_record_corrections.json"


def read_table(corrected=True, **kw):
    """The site's table, data/cluster_xy_table__archetype.csv, as stages 06 and 07 read it:
    with the catalogue records of 23 texts corrected on loading (PROVENANCE_LOG Entry 022;
    utils.apply_record_corrections). corrected=False gives the table as stage 04 wrote it;
    only check_records.py, which documents what was wrong, reads it that way."""
    full = pd.read_csv(config.DATA_DIR / "cluster_xy_table__archetype.csv", low_memory=False, **kw)
    if corrected:
        from utils import apply_record_corrections
        apply_record_corrections(full, RECORDS)
    return full


_NOTE_CHECKS: list = []


def records_note(changes: str, now=()) -> str:
    """The dated note of a published page that was computed again after the catalogue records
    of 23 texts were corrected (PROVENANCE_LOG Entry 022, site version 1.8.0). `changes` says
    what changed on the page. Every figure it names is asserted in the page's script, or it is
    given in `now`: phrases that the page itself must print outside this note (page() checks
    them, so that a figure typed into a note cannot differ from the figure of the page)."""
    _NOTE_CHECKS.extend(now)
    return ('<div class="finding records-note"><b>Corrected catalogue records, 8 December 2026.</b> Twenty-three texts in three '
            'collected volumes (two volumes of Jonson\'s <i>Works</i> and Alexander\'s <i>Monarchic Tragedies</i>) had been '
            'joined to the wrong catalogue entry: 16 carried the record of another work of the same volume and 7 had none. '
            'Each now has its own record (<a href="record_check.csv">record_check.csv</a>; PROVENANCE_LOG Entry 022), and '
            f'this page was computed again. {changes}</div>')


def load(corrected=True):
    """Return (t, spaces, cluster_names). t is row-aligned with the embeddings.
    corrected=False: without the corrected catalogue records (see read_table); the result
    is then not kept for later calls."""
    if corrected and "t" in _CACHE:
        return _CACHE["t"], _CACHE["spaces"], _CACHE["names"]
    doc_path = config.DATA_DIR / "character_documents.csv"
    if not doc_path.exists():
        doc_path = config.DATA_DIR / "character_documents.csv.gz"
    docs = pd.read_csv(doc_path, usecols=["character_id", "TCP", "n_words"],
                       low_memory=False)
    emb = np.load(config.DATA_DIR / "embeddings.npy").astype(np.float32)
    full = read_table(corrected)
    assert (full.character_id.values == docs.character_id.values).all(), "row order differs"

    logw = np.log10(docs["n_words"].clip(lower=1)).values
    raw = c4.l2(emb)
    adj = c4.deflate_length(c4.loo_play_centering(raw, docs["TCP"].values), logw,
                            config.LENGTH_DEFLATE_ROUNDS)

    # Reproduction check against the recorded run
    m = full.cluster.values >= 0
    Xf = c4.l2(adj[m])
    lab = full.cluster.values[m]
    cent = c4.l2(np.vstack([Xf[lab == k].mean(0) for k in range(lab.max() + 1)]))
    err = np.abs((Xf * cent[lab]).sum(1) - full.centroid_sim.values[m]).max()
    print(f"reproduction check: max |centroid_sim difference| = {err:.4f}")
    assert err < 0.01, "play-adjusted space does not reproduce the recorded run"

    perf = _year(full.date_first_performance).where(lambda s: (s >= 1400) & (s <= 1700))
    t = full[[c for c in META_COLS if c in full.columns]].copy()
    t["yg"] = perf.fillna(_year(full.year))
    from utils import derive_display_columns   # clean display fields, as on the site
    disp = derive_display_columns(full.copy(),
                                  fills_path=config.DATA_DIR / "manual_metadata_fills.json")
    for c in ("title", "author", "genre", "company"):
        if c in disp.columns:
            t[c] = disp[c].values
    if "author" not in t.columns:
        t["author"] = t["authors_display"]
    t["editions"] = pd.to_numeric(t.total_editions.astype(str).str.extract(r"(\d+)")[0],
                                  errors="coerce")
    t["clustered"] = t.cluster.values >= 0
    names = {int(k): v["name"] for k, v in json.load(open(
        config.DATA_DIR / "cluster_names__archetype.json"))["clusters"].items()}
    spaces = {"adj": c4.l2(adj), "raw": raw}
    # centroids of the recorded clusters in the play-adjusted space (all 9,638 rows)
    A = spaces["adj"]
    spaces["centroids"] = c4.l2(np.vstack([A[t.cluster.values == k].mean(0)
                                           for k in range(lab.max() + 1)]))
    _CACHE.update(plays=docs["TCP"].values, logw=logw)
    if corrected:
        _CACHE.update(t=t, spaces=spaces, names=names)
    return t, spaces, names


def adjusted_unnormalised():
    """The play-adjusted vectors before the last normalisation: each raw vector minus the
    mean of the other characters of its play, with the length directions of stage 04
    removed. Dividing each row by its length gives the site's play-adjusted space (this is
    asserted). The length of a row says how far the part stands from the rest of its play."""
    if "unnorm" in _CACHE:
        return _CACHE["unnorm"]
    t, sp, _ = load()
    raw, plays, logw = sp["raw"], _CACHE["plays"], _CACHE["logw"]
    v = np.empty_like(raw)
    for p in pd.unique(plays):
        idx = np.where(plays == p)[0]
        if len(idx) == 1:
            v[idx] = raw[idx]
            continue
        s = raw[idx].sum(0)
        v[idx] = raw[idx] - (s[None, :] - raw[idx]) / (len(idx) - 1)
    X = c4.l2(v).copy()
    y = (logw - logw.mean()).astype(np.float32)
    ws = []
    for _ in range(config.LENGTH_DEFLATE_ROUNDS):       # the directions that stage 04 removes
        Xc = X - X.mean(0)
        w = np.linalg.lstsq(Xc.T @ Xc + 10.0 * np.eye(X.shape[1], dtype=np.float32), Xc.T @ y, rcond=None)[0]
        w /= np.linalg.norm(w)
        ws.append(w)
        X = X - np.outer(X @ w, w)
    Wm = np.vstack(ws)
    u = v - (v @ Wm.T) @ Wm
    assert np.abs(c4.l2(u) - sp["adj"]).max() < 1e-4, "un-normalised vectors do not reproduce the play-adjusted space"
    _CACHE["unnorm"] = u
    return u


# ----------------------------------------------------------------------
# Wiggins role lines
# ----------------------------------------------------------------------
_CAPS = re.compile(r"\b([A-Z][A-Z'’\-]{2,})\b")
_TITLE_WORDS = {"lord", "lady", "master", "mistress", "sir", "madam", "dame", "don",
                "donna", "signor", "signora", "signior", "monsieur", "queen", "king",
                "prince", "princess", "duke", "duchess", "earl", "countess", "count",
                "old", "young", "the", "a", "an", "of", "two", "three", "first",
                "second", "third", "doctor", "captain", "friar",
                "goodman", "goody", "saint", "st", "emperor", "empress",
                "cardinal", "bishop", "archbishop", "marquis", "marquess", "baron",
                "lieutenant", "sergeant", "corporal", "constable", "justice", "alderman"}
_ROLE_CACHE: dict = {}


def _role_index(tcp: str, text: str):
    # Kept by text id and by the role list itself: a text can have one list in the table as
    # stage 04 wrote it and another with the corrected catalogue records (Entry 022), and
    # one process may read both.
    key = (tcp, text)
    if key not in _ROLE_CACHE:
        flat = re.sub(r"=====\s*PAGE\s*\d+\s*=====", " ", text)
        flat = re.sub(r"\s+", " ", flat)
        _ROLE_CACHE[key] = (flat, [(m.start(), m.end(), m.group(1))
                                   for m in _CAPS.finditer(flat)
                                   if m.group(1) != "ROLES"])
    return _ROLE_CACHE[key]


def role_entry(name, roles, tcp) -> tuple[str | None, str]:
    """The character's own line in the Wiggins Roles list, and how it was matched
    ('exact', 'first', 'fuzzy' or 'none'). The line runs from the title words
    before the capitalised name to the next capitalised name."""
    if not isinstance(roles, str) or not isinstance(name, str):
        return None, "none"
    flat, caps = _role_index(tcp, roles)
    toks = [w for w in re.split(r"[\s\.,]+", name.upper()) if len(w) >= 3 and not w.isdigit()]
    if not toks:
        return None, "none"
    title = toks[0].lower() if len(toks) > 1 and toks[0].lower() in _TITLE_WORDS else None
    if title:
        toks = toks[1:]
    hit, how = None, "none"
    for j, (s0, _, w) in enumerate(caps):
        if title and title not in flat[max(0, s0 - 30):s0].lower():
            continue
        if w == toks[-1] or (w == toks[0] and how == "none"):
            hit, how = j, "exact" if w == toks[-1] or len(toks) == 1 else "first"
            if how == "exact":
                break
    if hit is not None and how == "exact":
        # the same capitalised name in two entries (Justice Overdo and Mistress
        # Overdo): ambiguous unless a title in the character's name settled it
        same = [j for j, (s0, _, w) in enumerate(caps) if w == caps[hit][2]
                and not (title and title not in flat[max(0, s0 - 30):s0].lower())]
        firsts = [j for j in same if j == 0 or caps[j][0] - caps[j - 1][1] > 1
                  or caps[j - 1][2] in toks]
        if not title:   # "Lady MACBETH" is another person than MACBETH
            firsts = [j for j in firsts if not re.search(
                r"\b(lady|mistress|madam|dame|goody|mother)[\s\[]+(?:[A-Z][a-z]+\s+)?$",
                flat[max(0, caps[j][0] - 25):caps[j][0]], re.I)] or firsts
        if len(firsts) > 1:
            return None, "ambiguous"
        if firsts:
            hit = firsts[0]
    if hit is None and len(toks[0]) >= 5:
        best = 0.0
        for j, (_, _, w) in enumerate(caps):
            r = difflib.SequenceMatcher(None, toks[0], w).ratio()
            if r >= 0.83 and r > best:
                best, hit, how = r, j, "fuzzy"
    if hit is None:
        return None, "none"
    s, e, w = caps[hit]
    k = hit + 1                    # skip further capitalised words of the same name
    while (k < len(caps) and caps[k][0] - caps[k - 1][1] <= 1
           and caps[k][2] in toks):
        k += 1
    end = caps[k][0] if k < len(caps) else len(flat)
    before = flat[max(0, s - 60):s].split(" ")
    pre = []
    for word in reversed([b for b in before if b]):
        if word.lower().strip(".,;") in _TITLE_WORDS:
            pre.insert(0, word)
        else:
            break
    line = (" ".join(pre) + " " + flat[s:end]).strip()
    # a two-part name matched on its last part (MARY BLOODHOUND on "Master
    # BLOODHOUND") must show the first part too
    if (len(toks) > 1 and how != "fuzzy" and toks[0].lower() not in " ".join(line.split()[:4]).lower()
            and toks[0].lower() not in flat[max(0, s - 30):s].lower()):
        return None, "none"
    # cut a trailing title word that belongs to the next entry
    words = line.split(" ")
    while len(words) > 1 and words[-1].lower().strip(".,;") in _TITLE_WORDS:
        words.pop()
    return " ".join(words).strip(" ,;"), how


_FEM = re.compile(r"\b(she|herself|wife|widow|daughter|mother|sister|niece|aunt|"
                  r"queen|lady|madam|mistress|duchess|princess|countess|empress|maid|"
                  r"maiden|woman|women|girl|virgin|nun|abbess|nurse|courtesan|whore|"
                  r"bawd|wench|gentlewoman|waiting-woman|goddess|nymph|"
                  r"female|bride|dame|donna|signora|grandmother|sultana|"
                  r"shepherdess|huntress|prioress|lady-in-waiting|"
                  r"stepmother|mother-in-law|daughter-in-law)\b", re.I)
_MALE = re.compile(r"\b(he|himself|husband|son|father|brother|nephew|uncle|king|"
                   r"lord|duke|prince|earl|count|emperor|man|men|boy|gentleman|knight|"
                   r"friar|monk|priest|bishop|cardinal|squire|male|bridegroom|"
                   r"widower|god|signor|signior|don|sir|master|grandfather|"
                   r"stepfather|father-in-law|son-in-law|marquis|baron|abbot)\b", re.I)


_POSS = re.compile(r"(?:\b(?:[A-Z][\w\-]*|of|the)\s+)*[A-Z][\w\-]*['’]s\b")


def gender_of(line: str | None) -> str:
    """Rule, fixed before any result was looked at. Phrases that name another
    person in the possessive ("Duke Senior's", "Mistress Touchstone's") are
    removed first, because the word after them describes this character
    ("Duke Senior's daughter"). Then the first gendered word in the line decides:
    female for a word in _FEM (pronoun, kin term, title, occupation), male for a
    word in _MALE. No gendered word: unknown."""
    if not line:
        return "unknown"
    s = _POSS.sub(" ", line)
    # only the head of the description: up to the first ';' and at most 14 words
    s = " ".join(s.split(";")[0].split()[:14])
    if re.search(r"\bfemale\b", s, re.I):
        return "female"
    f, m = _FEM.search(s), _MALE.search(s)
    if f and (not m or f.start() < m.start()):
        return "female"
    if m:
        return "male"
    return "unknown"


def add_roles(t: pd.DataFrame) -> pd.DataFrame:
    if "role_line" in t.columns:
        return t
    res = [role_entry(n, r, tcp) for n, r, tcp in
           zip(t.normalized_name, t.roles, t.TCP)]
    t["role_line"] = [r[0] for r in res]
    t["role_match"] = [r[1] for r in res]
    t["gender"] = [gender_of(r[0]) for r in res]
    return t


# ----------------------------------------------------------------------
# Metadata classes shared by several case studies (rules fixed in advance)
# ----------------------------------------------------------------------
def author_names(s) -> list:
    """Named authors credited to a play in the site's author field. The field is split on
    ';'. 'Anonymous', entries marked uncertain with '(?)' and empty entries are dropped. The
    markers 'trans.', 'rev.' and 'Sir' are removed, so a translator or reviser is credited
    by name. A play with two named authors is credited to both."""
    out = []
    if not isinstance(s, str):
        return out
    for p in s.split(";"):
        p = p.strip().rstrip(".").strip()
        if not p or p.lower().startswith(("anonymous", "unknown")) or "(?)" in p or p == "nan":
            continue
        p = re.sub(r",?\s*\b(?:rev|trans|Sir)\b\.?", "", p).strip(" ,.")
        if p and not p.replace(".", "").isdigit():
            out.append(p)
    return out


def genre_class(g):
    """One genre class per play from the site's genre field: the head word of the first term
    listed. 'Pastoral Tragicomedy' gives Tragicomedy; 'Tragedy; History' gives Tragedy;
    'Biblical History' and 'Pseudo-History' give History; 'Morality;Masque' gives Moral.
    An empty field gives None."""
    if not isinstance(g, str) or not g.strip():
        return None
    head = re.split(r"[\s\-]+", g.split(";")[0].strip())[-1]
    return {"Morality": "Moral"}.get(head, head)


# A playing company and its continuation under a new patron are one family. The
# Chamberlain's Men became the King's Men in 1603, the Admiral's Men became Prince Henry's
# Men in 1603 and the Palsgrave's Men in 1613, Worcester's Men became Queen Anne's Men in
# 1603, and the Children of the Chapel became the Children of the Queen's Revels in 1604.
_COMPANY_FAMILY = [
    (r"Chamberlain's|^King's Men", "Chamberlain's / King's Men"),
    (r"Admiral's|Prince Henry's|Palsgrave's", "Admiral's / Prince Henry's / Palsgrave's Men"),
    (r"Worcester's|Queen Anne's", "Worcester's / Queen Anne's Men"),
    (r"Children of the Chapel \(second\)|Queen'?s Revels", "Chapel / Queen's Revels Children"),
    (r"Children of Paul's \(second\)", "Children of Paul's (second)"),
    (r"Children of Paul's \(first\)", "Children of Paul's (first)"),
    (r"Children of the Chapel \(first\)", "Children of the Chapel (first)"),
    (r"Children of the King's Revels", "Children of the King's Revels"),
    (r"Queen Henrietta", "Queen Henrietta Maria's Men"),
    (r"Lady Elizabeth's", "Lady Elizabeth's Men"),
    (r"Derby's|Strange's", "Derby's (Strange's) Men"),
    (r"Queen Elizabeth's", "Queen Elizabeth's Men"),
    (r"Pembroke's", "Pembroke's Men"),
    (r"Prince Charles's Men \(first\)", "Prince Charles's Men (first)"),
    (r"Prince Charles's Men \(second\)", "Prince Charles's Men (second)"),
    (r"Red Bull \(Revels\) Company \(first\)", "Red Bull (Revels) Company (first)"),
    (r"King's Revels Company", "King's Revels Company"),
    (r"Beeston's Boys", "Beeston's Boys"),
    (r"Sussex's", "Sussex's Men"),
    (r"Leicester's", "Leicester's Men"),
    (r"Ogilby's", "Ogilby's Men"),
    (r"Red Bull Company \(second\)", "Red Bull Company (second)"),
]


def company_family(c):
    """The playing company of a play's first performance, with a company and its
    continuation under a new patron counted as one family (list above). Attributions the
    catalogue marks '(?)' are kept. A field that names two companies, or 'Unknown',
    'Unacted' or nothing, gives None."""
    if not isinstance(c, str):
        return None
    s = c.replace("(?)", "").strip()
    if not s or s.lower().startswith(("unknown", "unacted")) or s.replace(".", "").isdigit():
        return None
    if re.search(r";| and | or ", s):
        return None
    for pat, fam in _COMPANY_FAMILY:
        if re.search(pat, s):
            return fam
    return s


def is_boy_company(family) -> bool:
    return isinstance(family, str) and "Children" in family


def author_gap() -> int:
    """Plays with clustered characters whose author field holds a number in place of a name,
    so that the site's author field is empty for them. Heejin decided on 2026-12-08 to leave
    the metadata as it is (PROVENANCE_LOG Entry 019); studies that group plays by author
    say on the page how they treat these plays."""
    t = load()[0]
    return int(t[t.clustered & t.authors_display.astype(str).str.fullmatch(r"\d+(\.0)?")].TCP.nunique())


def author_gap_note(effect="They count for no author in this study.") -> str:
    return (f"{author_gap()} plays with clustered characters have a number in place of the "
            "author's name in the site's metadata (plays by Ford, Marston, Nabbes, Chapman, "
            f"Shirley and Middleton, and <i>Gorboduc</i>). {effect} The metadata are left as "
            "they stand (PROVENANCE_LOG Entry 019).")


# ----------------------------------------------------------------------
# Small statistics
# ----------------------------------------------------------------------
def eta2(values: np.ndarray, groups: np.ndarray) -> float:
    v = np.asarray(values, float)
    g = pd.Series(groups)
    tot = ((v - v.mean()) ** 2).sum()
    between = sum(len(idx) * (v[idx].mean() - v.mean()) ** 2
                  for idx in g.groupby(g).indices.values())
    return float(between / tot) if tot else float("nan")


def nmi(a, b) -> float:
    from sklearn.metrics import normalized_mutual_info_score
    return float(normalized_mutual_info_score(a, b))


def perm_p(observed: float, null: np.ndarray, greater=True) -> float:
    null = np.asarray(null)
    k = (null >= observed).sum() if greater else (null <= observed).sum()
    return (k + 1) / (len(null) + 1)


def two_sided_p(observed: float, null: np.ndarray) -> float:
    """Two-sided p on the distance from the mean of the null distribution (a
    null drawn inside strata is not centred on zero)."""
    null = np.asarray(null, float)
    mu = null.mean()
    return float(((np.abs(null - mu) >= abs(observed - mu)).sum() + 1) / (len(null) + 1))


def auc(pos, neg) -> float:
    """Area under the curve: the chance that a value drawn from pos is larger
    than a value drawn from neg (ties count half)."""
    from scipy.stats import rankdata
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def axis_scores(X, pos, neg, plays, folds=10, seed=42, exclude=None):
    """Scores on the direction from the mean of the neg rows to the mean of the
    pos rows, for every row of X, cross-fitted by play: the plays are divided
    into `folds` groups, and the rows of one group are scored on a direction
    built from the other groups only. Rows in `exclude` (a boolean mask) never
    help to build a direction; they are scored like any other row. The score is
    the plain projection on the unit direction."""
    X = np.asarray(X)
    pos, neg = np.asarray(pos, bool), np.asarray(neg, bool)
    plays = np.asarray(plays)
    ex = np.zeros(len(X), bool) if exclude is None else np.asarray(exclude, bool)
    uniq = np.unique(plays)
    rng = np.random.default_rng(seed)
    fold_of = dict(zip(uniq, rng.permutation(len(uniq)) % folds))
    f = np.array([fold_of[p] for p in plays])
    out = np.full(len(X), np.nan)
    for k in range(folds):
        tr = (f != k) & ~ex
        d = X[tr & pos].mean(0) - X[tr & neg].mean(0)
        out[f == k] = X[f == k] @ (d / np.linalg.norm(d))
    return out


def refits(t, sp, seeds=(1, 2, 3, 4, 5)):
    """The five refits used in RQ1: k-means with k=25 and n_init=10 on the
    clustered characters in the play-adjusted space, one per seed. Returns an
    array [len(seeds), number of clustered characters] of cluster labels, in
    the row order of t[t.clustered]."""
    key = ("refits", tuple(seeds))
    if key not in _CACHE:
        from sklearn.cluster import KMeans
        X = sp["adj"][t.clustered.values]
        _CACHE[key] = np.vstack([KMeans(n_clusters=25, n_init=10, random_state=s).fit_predict(X)
                                 for s in seeds])
    return _CACHE[key]


CACHE_DIR = Path(__file__).resolve().parent / ".cache"


def kmeans_fits(X, k=25, seeds=(1, 2, 3, 4, 5), n_init=10):
    """Cluster labels of k-means refits of the rows of X, one row of labels per seed (the
    settings of refits() when k = 25). A fit takes several seconds and some studies need
    hundreds, so each fit is kept on disk in code/case_studies/.cache (not part of the
    repository), under a name made from a hash of X and the settings. Delete that folder to
    compute every fit again."""
    import hashlib
    from sklearn.cluster import KMeans
    X = np.ascontiguousarray(X, dtype=np.float32)
    h = hashlib.sha1(X.tobytes()).hexdigest()[:16]
    CACHE_DIR.mkdir(exist_ok=True)
    out = []
    for s in seeds:
        f = CACHE_DIR / f"km_{h}_{X.shape[0]}x{X.shape[1]}_k{k}_n{n_init}_s{s}.npy"
        if f.exists():
            lab = np.load(f)
        else:
            lab = KMeans(n_clusters=k, n_init=n_init, random_state=s).fit_predict(X).astype(np.int16)
            np.save(f, lab)
        out.append(lab)
    return np.vstack(out)


def site_adjust(M):
    """Any matrix with one row for each row of the table, adjusted as stage 04 adjusts the
    site's vectors: rows put to unit length, each row minus the mean of the other parts of
    its play, the length direction removed (LENGTH_DEFLATE_ROUNDS times), unit length again.
    site_adjust(the site's embeddings) is the play-adjusted space."""
    load()
    plays, logw = _CACHE["plays"], _CACHE["logw"]
    return c4.l2(c4.deflate_length(c4.loo_play_centering(c4.l2(np.asarray(M, dtype=np.float32)), plays),
                                   logw, config.LENGTH_DEFLATE_ROUNDS))


# ----------------------------------------------------------------------
# HTML helpers
# ----------------------------------------------------------------------
def name_of(r) -> str:
    n = r.display_name if isinstance(r.display_name, str) else r.normalized_name
    return re.sub(r"'S\b", "'s", str(n).title())      # JAILER'S DAUGHTER -> Jailer's Daughter


def who(t, cid, link=True, root="../", year=True):
    r = t[t.character_id == cid].iloc[0]
    title = r.title if isinstance(r.title, str) else r.TCP
    yr = f", {int(r.yg)}" if year and pd.notna(r.yg) else ""
    txt = f"{esc(name_of(r))} <span class='muted'>({esc(str(title))}{yr})</span>"
    if link and r.cluster >= 0:
        return f"<a href='{root}characters/{s7.slugify(cid)}.html'>{txt}</a>"
    return txt


def short(t, cid):
    return name_of(t[t.character_id == cid].iloc[0])


def clus(t, names, cid, root="../"):
    r = t[t.character_id == cid].iloc[0]
    if r.cluster < 0:
        return "not clustered (under 150 words or a duplicate edition)"
    return (f"<a href='{root}cluster_{int(r.cluster):02d}.html'>cluster {int(r.cluster)}, "
            f"{esc(names[int(r.cluster)])}</a> (typicality {r.centroid_sim:.2f})")


def clink(names, k, root="../"):
    return f"<a href='{root}cluster_{int(k):02d}.html'>{int(k)} {esc(names[int(k)])}</a>"


def tag(kind):
    return {"rec": "<span class='status s-rec'>recorded run</span>",
            "new": "<span class='status s-new'>new count</span>",
            "lead": "<span class='status s-lead'>lead, not tested</span>"}[kind]


def table(header, rows, num=()):
    out = ["<table><tr>" + "".join(
        f"<th class='num'>{h}</th>" if i in num else f"<th>{h}</th>" for i, h in enumerate(header)) + "</tr>"]
    for row in rows:
        out.append("<tr>" + "".join(
            f"<td class='num'>{c}</td>" if i in num else f"<td>{c}</td>"
            for i, c in enumerate(row)) + "</tr>")
    out.append("</table>")
    return "".join(out)


def sim_table(labels, S, cap=0.5, breaks=()):
    """A square table of similarities with each cell shaded by its value (one hue, from
    clear at 0 to strongest at cap). breaks: indexes before which a heavier rule is drawn,
    to separate groups. The diagonal is left empty."""
    n = len(labels)
    out = ["<table class='simtab'><tr><th></th>" + "".join(
        f"<th class='{'brk' if j in breaks else ''}'>{esc(l)}</th>" for j, l in enumerate(labels)) + "</tr>"]
    for i in range(n):
        cells = []
        for j in range(n):
            cls = ("brk " if j in breaks else "") + ("brkrow" if i in breaks else "")
            if i == j:
                cells.append(f"<td class='{cls}'></td>")
                continue
            v = float(S[i][j])
            a = int(round(max(0.0, min(v, cap)) / cap * 42))
            cells.append(f"<td class='{cls}' style='background:color-mix(in srgb, var(--accent) {a}%, transparent)'>"
                         f"{v + 0.0:.2f}</td>")
        out.append(f"<tr><th class='{'brkrow' if i in breaks else ''}'>{esc(labels[i])}</th>" + "".join(cells) + "</tr>")
    out.append("</table>")
    return "".join(out)


def _tw(text, size=11) -> float:
    """Approximate width of a label in SVG units for the site's sans-serif font."""
    return len(str(text)) * size * 0.56


def _nice_ticks(lo: float, hi: float, n: int = 5):
    """Round tick values that cover lo..hi, and the decimals needed to print them."""
    span = (hi - lo) or 1.0
    mag = 10 ** np.floor(np.log10(span / (n - 1)))
    for m in (1, 2, 2.5, 5, 10):
        step = m * mag
        if span / step <= n + 1:
            break
    t0, t1 = np.floor(lo / step + 1e-9) * step, np.ceil(hi / step - 1e-9) * step
    dec = max(0, int(-np.floor(np.log10(step) + 1e-9))) + (1 if m == 2.5 else 0)
    return np.arange(t0, t1 + step / 2, step), dec


def fit(text, n: int) -> str:
    """text cut to at most n characters at the end of a word, with an ellipsis."""
    text = str(text)
    if len(text) <= n:
        return text
    cut = text[:max(1, n - 1)]
    if " " in cut:
        cut = cut[:cut.rindex(" ")]
    return cut.rstrip(" ,;:") + "\u2026"


def bars_svg(labels, values, w=640, bar_h=18, fmt="{:.2f}", ref=None, ref_label="",
             marks=None, left=230):
    """Horizontal bar chart. marks: set of indexes drawn in the accent colour.
    If any value is below zero, bars are drawn to the left and right of a zero line.
    left: the width kept for the row labels. A value label that would stand on the
    reference line is moved to the far side of it."""
    marks = marks or set()
    right = 70
    h = bar_h * len(labels) + 30
    signed = min(values) < 0
    if signed:
        lo = min(min(values), ref or 0, 0)
        hi = max(max(values), ref or 0, 0)
        x0, x1 = left + 48, w - right          # 48 units keep negative value labels clear of row labels
        sx = lambda v: x0 + (v - lo) / ((hi - lo) or 1) * (x1 - x0)
    else:
        vmax = max(max(values), ref or 0) or 1
        sx = lambda v: left + v / vmax * (w - left - right)
    zero = sx(0)
    rects, texts = [], []
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 8 + i * bar_h
        ty = f"{y + bar_h * .68:.0f}"
        cls = "m1" if i in marks else "bin"
        if v < 0:
            x, tx, anchor = sx(v), sx(v) - 4, " text-anchor='end'"
        else:
            x, tx, anchor = zero, sx(v) + 4, ""
        if ref is not None:                      # keep the value clear of the reference line
            tw_ = _tw(fmt.format(v), 10)
            a_, b_ = (tx - tw_, tx) if v < 0 else (tx, tx + tw_)
            if a_ - 5 < sx(ref) < b_ + 5:
                tx = sx(ref) - 5 if v < 0 else sx(ref) + 5
        rects.append(f"<text x='{left - 6}' y='{ty}' font-size='11' text-anchor='end'>{esc(lab)}</text>"
                     f"<rect x='{x:.1f}' y='{y + 2}' width='{max(0.5, abs(sx(v) - zero)):.1f}' "
                     f"height='{bar_h - 5}' class='{cls}'><title>{esc(lab)}: {fmt.format(v)}</title></rect>")
        texts.append(f"<text x='{tx:.1f}' y='{ty}' font-size='10'{anchor} class='faint halo'>"
                     f"{fmt.format(v)}</text>")
    p = [f"<svg viewBox='0 0 {w} {h}' class='bars' role='img'>"] + rects
    if signed and ref != 0:
        p.append(f"<line x1='{zero:.1f}' x2='{zero:.1f}' y1='4' y2='{h - 18}' class='base'/>")
    if ref is not None:
        half = _tw(ref_label, 10) / 2 + 2
        lx = min(max(sx(ref), half), w - half)
        p.append(f"<line x1='{sx(ref):.1f}' x2='{sx(ref):.1f}' y1='4' y2='{h - 18}' "
                 f"class='m2' stroke-width='1.5' stroke-dasharray='4 3'/>"
                 f"<text x='{lx:.1f}' y='{h - 5}' font-size='10' text-anchor='middle'>"
                 f"{esc(ref_label)}</text>")
    p += texts
    p.append("</svg>")
    return "".join(p)


def interval_svg(labels, values, lo, hi, w=640, row_h=18, fmt="{:.3f}", ref=None, ref_label="",
                 marks=None, xlab="", left=150, right=64):
    """One row per label: a dot at the value on a line from lo to hi (an interval).
    marks: set of indexes drawn in the accent colour, with the label in bold."""
    marks = marks or set()
    n = len(labels)
    h = row_h * n + 46
    vmin = min(list(lo) + ([ref] if ref is not None else []))
    vmax = max(list(hi) + ([ref] if ref is not None else []))
    ticks, dec = _nice_ticks(vmin, vmax, 5)
    a, b = float(ticks[0]), float(ticks[-1])
    sx = lambda v: left + (v - a) / ((b - a) or 1) * (w - left - right)
    y_axis = 8 + n * row_h
    p = [f"<svg viewBox='0 0 {w} {h}' class='intervals' role='img'>"]
    for tv in ticks:
        p.append(f"<line x1='{sx(tv):.1f}' x2='{sx(tv):.1f}' y1='6' y2='{y_axis}' class='grid'/>"
                 f"<text x='{sx(tv):.1f}' y='{y_axis + 13}' font-size='10' text-anchor='middle' "
                 f"class='faint'>{tv + 0.0:.{dec}f}</text>")
    if ref is not None:
        half = _tw(ref_label, 10) / 2 + 2
        lx = min(max(sx(ref), half), w - half)
        p.append(f"<line x1='{sx(ref):.1f}' x2='{sx(ref):.1f}' y1='4' y2='{y_axis}' class='m2' "
                 f"stroke-width='1.5' stroke-dasharray='4 3'/>"
                 f"<text x='{lx:.1f}' y='{h - 5}' font-size='10' text-anchor='middle'>{esc(ref_label)}</text>")
    elif xlab:
        p.append(f"<text x='{(left + w - right) / 2:.0f}' y='{h - 5}' font-size='10' "
                 f"text-anchor='middle' class='faint'>{esc(xlab)}</text>")
    for i, (lab, v, l_, h_) in enumerate(zip(labels, values, lo, hi)):
        y = 8 + i * row_h + row_h / 2
        cls = "m1" if i in marks else "pt"
        wt = " font-weight='600'" if i in marks else ""
        tx = sx(h_) + 6
        if ref is not None and tx - 3 <= sx(ref) <= tx + _tw(fmt.format(v), 10) + 2:
            tx = sx(ref) + 5          # keep the value clear of the reference line
        p.append(f"<text x='{left - 8}' y='{y + 3.8:.1f}' font-size='11' text-anchor='end'{wt}>{esc(lab)}</text>"
                 f"<line x1='{sx(l_):.1f}' x2='{sx(h_):.1f}' y1='{y:.1f}' y2='{y:.1f}' class='ci'/>"
                 f"<circle cx='{sx(v):.1f}' cy='{y:.1f}' r='4' class='{cls} ring'>"
                 f"<title>{esc(lab)}: {fmt.format(v)} ({fmt.format(l_)} to {fmt.format(h_)})</title></circle>"
                 f"<text x='{tx:.1f}' y='{y + 3.5:.1f}' font-size='10' class='faint halo'>"
                 f"{fmt.format(v)}</text>")
    p.append("</svg>")
    return "".join(p)


def _place_marks(xs, widths, lo_x, hi_x, levels=3):
    """Choose a side (label right or left of its line) and a row for each marker label so
    that labels do not run over each other, over another marker's line, or off the chart."""
    import itertools
    n = len(xs)
    if n == 0:
        return []
    options = list(itertools.product(("start", "end"), range(levels)))

    def extent(i, side):
        return (xs[i] + 4, xs[i] + 4 + widths[i]) if side == "start" else (xs[i] - 4 - widths[i], xs[i] - 4)

    best, best_cost = None, None
    combos = itertools.product(options, repeat=n) if n <= 4 else [tuple(("start", i % levels) for i in range(n))]
    for combo in combos:
        cost = 0.0
        ext = [extent(i, combo[i][0]) for i in range(n)]
        for i in range(n):
            side, lev = combo[i]
            cost += lev + (0.1 if side == "end" else 0)
            if ext[i][0] < lo_x or ext[i][1] > hi_x:
                cost += 100
            for j in range(n):
                if j == i:
                    continue
                if combo[j][1] <= lev and ext[i][0] - 2 <= xs[j] <= ext[i][1] + 2:
                    cost += 20                      # another marker's line would cross this label
                if j > i and combo[j][1] == lev and ext[i][0] < ext[j][1] + 4 and ext[j][0] < ext[i][1] + 4:
                    cost += 50                      # two labels on the same row overlap
        if best_cost is None or cost < best_cost:
            best, best_cost = combo, cost
    return list(best)


def hist_svg(values, marks=(), w=640, h=140, bins=40, lo=None, hi=None,
             left_label="", right_label=""):
    """Histogram with labelled marker lines. marks: list of (value, label)."""
    v = np.asarray(values, float)
    lo = float(v.min()) if lo is None else lo
    hi = float(v.max()) if hi is None else hi
    counts, _ = np.histogram(v, bins=bins, range=(lo, hi))
    pad, pb, pt = 8, 22, 42
    bw = (w - 2 * pad) / bins
    x = lambda s: pad + (s - lo) / (hi - lo) * (w - 2 * pad)
    p = [f"<svg viewBox='0 0 {w} {h}' class='hist' role='img'>"]
    for k, c in enumerate(counts):
        bh = (h - pb - pt) * c / max(1, counts.max())
        p.append(f"<rect x='{pad + k * bw:.1f}' y='{h - pb - bh:.1f}' width='{bw - 1:.1f}' "
                 f"height='{bh:.1f}' class='bin'/>")
    xs = [x(val) for val, _ in marks]
    place = _place_marks(xs, [_tw(lab, 11) for _, lab in marks], pad, w - pad)
    lines, texts = [], []
    for j, (val, lab) in enumerate(marks):
        side, lev = place[j]
        mk = "m1" if j % 2 == 0 else "m2"
        yy = 12 + 11 * lev
        dx = -4 if side == "end" else 4
        lines.append(f"<line x1='{xs[j]:.1f}' x2='{xs[j]:.1f}' y1='{yy - 8}' y2='{h - pb}' class='{mk}' "
                     f"stroke-width='2'/>")
        texts.append(f"<text x='{xs[j] + dx:.1f}' y='{yy}' font-size='11' text-anchor='{side}' "
                     f"class='halo'>{esc(lab)}</text>")
    p += lines + texts
    p.append(f"<text x='{pad}' y='{h - 6}' font-size='10' class='faint'>{esc(left_label)} "
             f"({lo:.2f})</text><text x='{w - pad}' y='{h - 6}' font-size='10' "
             f"text-anchor='end' class='faint'>{esc(right_label)} ({hi:.2f})</text></svg>")
    return "".join(p)


def line_svg(series: dict, w=640, h=230, ylab="", xlab="", fmt="{:.2f}", xstep=20):
    """Simple line chart. series: {label: (xs, ys)}; up to 4 series. Each line is named at its
    right-hand end; names that would collide are moved apart and joined to their line. With
    more than 12 places on the horizontal axis, every xstep-th is numbered."""
    xs_all = np.concatenate([np.asarray(v[0], float) for v in series.values()])
    ys_all = np.concatenate([np.asarray(v[1], float) for v in series.values()])
    x0, x1 = xs_all.min(), xs_all.max()
    ticks, dec = _nice_ticks(min(0.0, float(np.nanmin(ys_all))), float(np.nanmax(ys_all)))
    y0, y1 = float(ticks[0]), float(ticks[-1])
    L, T, B = 48, 26, 40
    R = int(min(250, max(72, 30 + 1.12 * max(_tw(lab, 11) for lab in series))))
    X = lambda v: L + (v - x0) / ((x1 - x0) or 1) * (w - L - R)
    Y = lambda v: h - B - (v - y0) / ((y1 - y0) or 1) * (h - T - B)
    pct = "%" in fmt
    p = [f"<svg viewBox='0 0 {w} {h}' class='lines' role='img'>"]
    for yv in ticks:
        lab = f"{yv * 100:.{max(0, dec - 2)}f}%" if pct else f"{yv + 0.0:.{dec}f}"
        p.append(f"<line x1='{L}' x2='{w - R}' y1='{Y(yv):.1f}' y2='{Y(yv):.1f}' class='grid'/>"
                 f"<text x='{L - 5}' y='{Y(yv) + 3.5:.1f}' font-size='10' text-anchor='end' "
                 f"class='faint'>{lab}</text>")
    for xv in np.unique(np.asarray(xs_all)):
        if len(np.unique(xs_all)) <= 12 or int(xv) % xstep == 0:
            p.append(f"<text x='{X(xv):.1f}' y='{h - B + 14}' font-size='10' text-anchor='middle' "
                     f"class='faint'>{int(xv)}</text>")
    ends = []
    for i, (lab, (xs, ys)) in enumerate(series.items()):
        cls = ["l1", "l2", "l3", "l4"][i % 4]
        pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(xs, ys))
        p.append(f"<polyline points='{pts}' fill='none' class='{cls}' stroke-width='2'/>")
        for a, b in zip(xs, ys):
            p.append(f"<circle cx='{X(a):.1f}' cy='{Y(b):.1f}' r='2.6' class='{cls}f'>"
                     f"<title>{esc(lab)}: {int(a)}, {fmt.format(b)}</title></circle>")
        ends.append([lab, cls, X(xs[-1]), Y(ys[-1])])
    # names at the line ends: at least 13 units apart, kept inside the plot's height
    order = sorted(range(len(ends)), key=lambda i: ends[i][3])
    ly = [e[3] for e in ends]
    prev = T - 13
    for i in order:
        ly[i] = max(ly[i], prev + 13)
        prev = ly[i]
    prev = h - B + 13
    for i in reversed(order):
        ly[i] = min(ly[i], prev - 13)
        prev = ly[i]
    for (lab, cls, ex, ey), yy in zip(ends, ly):
        p.append(f"<line x1='{ex + 4:.1f}' y1='{ey:.1f}' x2='{w - R + 14}' y2='{yy:.1f}' "
                 f"class='{cls} lead'/>"
                 f"<text x='{w - R + 18}' y='{yy + 3.8:.1f}' font-size='11'>{esc(lab)}</text>")
    if ylab:
        p.append(f"<text x='4' y='11' font-size='10' class='faint'>{esc(ylab)}</text>")
    if xlab:
        p.append(f"<text x='{(w - R + L) / 2:.0f}' y='{h - 7}' font-size='10' "
                 f"text-anchor='middle' class='faint'>{esc(xlab)}</text>")
    p.append("</svg>")
    return "".join(p)


def strength_table(rows, verdict):
    """rows: list of (criterion, answer). verdict: 'strong' | 'promising' | 'weak' |
    'not yet testable' plus a sentence."""
    level, text = verdict
    cls = {"strong": "v-strong", "promising": "v-prom", "weak": "v-weak",
           "not yet testable": "v-weak", "framing": "v-prom"}[level]
    return (table(["Criterion", "Now"], rows) +
            f"<p><b>Verdict:</b> <span class='verdict {cls}'>{esc(level)}</span> {text}</p>")


def page(slug: str, title: str, rq: str, body: str, number: int | str):
    """Wrap body in the site shell and write docs/case-studies/<slug>.html."""
    head = (f"<div class='wrap cs'><nav class='crumbs'><a href='../index.html'>Home</a> › "
            f"<a href='index.html'>Case studies</a> › {esc(rq)}</nav>"
            f"<h1>{esc(title)}</h1><p class='lede'>Case study · research question "
            f"{esc(rq)} · {RUN}</p>"
            f"<p>Each number on this page is marked {tag('rec')} when the site already shows "
            f"it, {tag('new')} when it was computed for this case study by "
            f"<code>code/case_studies/{slug.replace('-', '_')}.py</code>, or {tag('lead')} "
            f"when it is a pattern that still needs a test.</p>")
    if _NOTE_CHECKS:                       # figures named in the note on the corrected catalogue records
        rest = re.sub(r'(?s)<div class="finding records-note">.*?</div>', " ", body)
        rest = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", rest)).split())
        for ph in _NOTE_CHECKS:
            assert ph in rest, f"{slug}: the note names a figure that the page does not print: {ph}"
        _NOTE_CHECKS.clear()
    html_ = (f"<!doctype html><html lang='en'><head>"
             f"{s7.page_head(f'{rq} · {title}', '../')}</head><body>"
             f"{s7.masthead('../', 'cases')}{head}{body}</div></body></html>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"{slug}.html").write_text(html_, encoding="utf-8")
    print("written", OUT_DIR / f"{slug}.html")


QUOTE_NOTE = ("<p class='muted'>Play quotations follow the corpus text (EEBO-TCP "
              "transcription, with the project's modernised spelling), which is the text the "
              "speech space was built from. Words split at a line end in the transcription are "
              "rejoined and capitals are normalised; nothing else is changed.</p>")
SLASH_NOTE = "<p class='muted'>In the quotations a slash marks the start of a new line of verse.</p>"


def speech(t, cid, n_words=60, start=None, contains=None):
    """A passage of the character's corpus speech text (for quotations).
    contains: a phrase to centre on; start: word offset."""
    docs = _CACHE.get("speech")
    if docs is None:
        p = config.DATA_DIR / "character_documents.csv"
        if not p.exists():
            p = config.DATA_DIR / "character_documents.csv.gz"
        docs = pd.read_csv(p, usecols=["character_id", "speech_text"], low_memory=False
                           ).set_index("character_id").speech_text
        _CACHE["speech"] = docs
    text = str(docs.get(cid, ""))
    words = text.split()
    if contains:
        i = text.find(contains)
        if i < 0:
            return None
        start = len(text[:i].split())
    start = start or 0
    return " ".join(words[start:start + n_words])


# ----------------------------------------------------------------------
# Genealogy graph (RQ7-RQ11)
# ----------------------------------------------------------------------
def ancestor_graph(t, sp, space="adj", k=10):
    """Directed nearest-earlier graph over dated clustered characters.
    Returns (T, top, ok, S, valid):
      T      dated clustered characters (reset index), with columns
             children (times the character is among a later character's k
             nearest earlier characters from other plays) and expected (the
             same count if every later character chose its k at random)
      top    [n, k] indexes into T of each character's k nearest earlier
      ok     [n, k] mask of real entries (fewer than k earlier candidates)
      S      [n, n] cosine similarities in the chosen space
      valid  [n, n] True where column j is an eligible earlier candidate for row i"""
    key = (space, k)
    cache = _CACHE.setdefault("graph", {})
    if key in cache:
        return cache[key]
    sel = t.clustered.values & t.yg.notna().values
    T = t[sel].reset_index(drop=True).copy()
    M = sp[space][np.where(sel)[0]]
    S = M @ M.T
    y = T.yg.values
    tcp = T.TCP.values
    valid = (y[None, :] < y[:, None]) & (tcp[None, :] != tcp[:, None])
    S2 = np.where(valid, S, -9)
    top = np.argsort(-S2, 1)[:, :k]
    ok = np.take_along_axis(S2, top, 1) > -9
    nE = valid.sum(1)
    ch = np.zeros(len(T))
    ex = np.zeros(len(T))
    for i in range(len(T)):
        ch[top[i][ok[i]]] += 1
        if nE[i]:
            ex[valid[i]] += min(k, nE[i]) / nE[i]
    T["children"] = ch
    T["expected"] = ex
    T["n_earlier"] = nE
    cache[key] = (T, top, ok, S, valid)
    return cache[key]


def backward_counts(S, valid, k=10):
    """The follower count of ancestor_graph() turned round in time (RQ25). For each
    character: how many EARLIER characters have it among their k nearest LATER characters
    of other plays (children), and the same count if every earlier character chose its k
    at random among its later characters (expected). An earlier part cannot imitate a
    later one, so this count shows what a follower count records apart from imitation.
    S, valid: as returned by ancestor_graph()."""
    later_ok = valid.T
    S2 = np.where(later_ok, S, -9)
    top = np.argsort(-S2, 1)[:, :k]
    ok = np.take_along_axis(S2, top, 1) > -9
    nL = later_ok.sum(1)
    ch = np.zeros(len(S))
    ex = np.zeros(len(S))
    for i in range(len(S)):
        ch[top[i][ok[i]]] += 1
        if nL[i]:
            ex[later_ok[i]] += min(k, nL[i]) / nL[i]
    return ch, ex
