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
             "total_editions", "date_first_performance", "year"]

_CACHE: dict = {}


def _year(series: pd.Series) -> pd.Series:
    v = pd.to_numeric(series, errors="coerce")
    need = v.isna() & series.notna()
    v[need] = pd.to_numeric(series[need].astype(str).str.extract(r"(\d{4})")[0],
                            errors="coerce")
    return v


def load():
    """Return (t, spaces, cluster_names). t is row-aligned with the embeddings."""
    if "t" in _CACHE:
        return _CACHE["t"], _CACHE["spaces"], _CACHE["names"]
    doc_path = config.DATA_DIR / "character_documents.csv"
    if not doc_path.exists():
        doc_path = config.DATA_DIR / "character_documents.csv.gz"
    docs = pd.read_csv(doc_path, usecols=["character_id", "TCP", "n_words"],
                       low_memory=False)
    emb = np.load(config.DATA_DIR / "embeddings.npy").astype(np.float32)
    full = pd.read_csv(config.DATA_DIR / "cluster_xy_table__archetype.csv",
                       low_memory=False)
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
    _CACHE.update(t=t, spaces=spaces, names=names)
    return t, spaces, names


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
    if tcp not in _ROLE_CACHE:
        flat = re.sub(r"=====\s*PAGE\s*\d+\s*=====", " ", text)
        flat = re.sub(r"\s+", " ", flat)
        _ROLE_CACHE[tcp] = (flat, [(m.start(), m.end(), m.group(1))
                                   for m in _CAPS.finditer(flat)
                                   if m.group(1) != "ROLES"])
    return _ROLE_CACHE[tcp]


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


# ----------------------------------------------------------------------
# HTML helpers
# ----------------------------------------------------------------------
def name_of(r) -> str:
    n = r.display_name if isinstance(r.display_name, str) else r.normalized_name
    return str(n).title()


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
    out = ["<table><tr>" + "".join(f"<th>{h}</th>" for h in header) + "</tr>"]
    for row in rows:
        out.append("<tr>" + "".join(
            f"<td class='num'>{c}</td>" if i in num else f"<td>{c}</td>"
            for i, c in enumerate(row)) + "</tr>")
    out.append("</table>")
    return "".join(out)


def bars_svg(labels, values, w=640, bar_h=18, fmt="{:.2f}", ref=None, ref_label="",
             marks=None):
    """Horizontal bar chart. marks: set of indexes drawn in the accent colour."""
    marks = marks or set()
    left, right = 230, 70
    h = bar_h * len(labels) + 30
    vmax = max(max(values), ref or 0) or 1
    sx = lambda v: left + v / vmax * (w - left - right)
    p = [f"<svg viewBox='0 0 {w} {h}' class='bars' role='img'>"]
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 8 + i * bar_h
        cls = "m1" if i in marks else "bin"
        p.append(f"<text x='{left - 6}' y='{y + bar_h * .68:.0f}' font-size='11' "
                 f"text-anchor='end'>{esc(lab)}</text>"
                 f"<rect x='{left}' y='{y + 2}' width='{max(0.5, sx(v) - left):.1f}' "
                 f"height='{bar_h - 5}' class='{cls}'/>"
                 f"<text x='{sx(v) + 4:.1f}' y='{y + bar_h * .68:.0f}' font-size='10' "
                 f"class='faint'>{fmt.format(v)}</text>")
    if ref is not None:
        p.append(f"<line x1='{sx(ref):.1f}' x2='{sx(ref):.1f}' y1='4' y2='{h - 18}' "
                 f"class='m2' stroke-width='1.5' stroke-dasharray='4 3'/>"
                 f"<text x='{sx(ref):.1f}' y='{h - 5}' font-size='10' text-anchor='middle' "
                 f"class='m2' stroke='none'>{esc(ref_label)}</text>")
    p.append("</svg>")
    return "".join(p)


def hist_svg(values, marks=(), w=640, h=130, bins=40, lo=None, hi=None,
             left_label="", right_label=""):
    """Histogram with labelled marker lines. marks: list of (value, label)."""
    v = np.asarray(values, float)
    lo = float(v.min()) if lo is None else lo
    hi = float(v.max()) if hi is None else hi
    counts, _ = np.histogram(v, bins=bins, range=(lo, hi))
    pad, pb, pt = 8, 22, 30
    bw = (w - 2 * pad) / bins
    x = lambda s: pad + (s - lo) / (hi - lo) * (w - 2 * pad)
    p = [f"<svg viewBox='0 0 {w} {h}' class='hist' role='img'>"]
    for k, c in enumerate(counts):
        bh = (h - pb - pt) * c / max(1, counts.max())
        p.append(f"<rect x='{pad + k * bw:.1f}' y='{h - pb - bh:.1f}' width='{bw - 1:.1f}' "
                 f"height='{bh:.1f}' class='bin'/>")
    for j, (val, lab) in enumerate(marks):
        xx = x(val)
        mk = "m1" if j % 2 == 0 else "m2"
        yy = pt - 6 + 11 * (j % 3)
        anchor = "end" if xx > w * 0.6 else "start"
        dx = -4 if anchor == "end" else 4
        p.append(f"<line x1='{xx:.1f}' x2='{xx:.1f}' y1='{yy - 8}' y2='{h - pb}' class='{mk}' "
                 f"stroke-width='2'/><text x='{xx + dx:.1f}' y='{yy}' font-size='11' "
                 f"text-anchor='{anchor}' class='{mk}' stroke='none'>{esc(lab)}</text>")
    p.append(f"<text x='{pad}' y='{h - 6}' font-size='10' class='faint'>{esc(left_label)} "
             f"({lo:.2f})</text><text x='{w - pad}' y='{h - 6}' font-size='10' "
             f"text-anchor='end' class='faint'>{esc(right_label)} ({hi:.2f})</text></svg>")
    return "".join(p)


def line_svg(series: dict, w=640, h=220, ylab="", xlab="", fmt="{:.2f}"):
    """Simple line chart. series: {label: (xs, ys)}; up to 4 series."""
    xs_all = np.concatenate([np.asarray(v[0], float) for v in series.values()])
    ys_all = np.concatenate([np.asarray(v[1], float) for v in series.values()])
    x0, x1 = xs_all.min(), xs_all.max()
    y0, y1 = min(0, ys_all.min()), ys_all.max() * 1.08 or 1
    L, R, T, B = 48, 110, 12, 30
    X = lambda v: L + (v - x0) / ((x1 - x0) or 1) * (w - L - R)
    Y = lambda v: h - B - (v - y0) / ((y1 - y0) or 1) * (h - T - B)
    p = [f"<svg viewBox='0 0 {w} {h}' class='lines' role='img'>"]
    for k in range(5):
        yv = y0 + (y1 - y0) * k / 4
        p.append(f"<line x1='{L}' x2='{w - R}' y1='{Y(yv):.1f}' y2='{Y(yv):.1f}' class='grid'/>"
                 f"<text x='{L - 4}' y='{Y(yv) + 3:.1f}' font-size='10' text-anchor='end' "
                 f"class='faint'>{fmt.format(yv)}</text>")
    for xv in np.unique(np.asarray(xs_all)):
        if len(np.unique(xs_all)) <= 12 or int(xv) % 20 == 0:
            p.append(f"<text x='{X(xv):.1f}' y='{h - 12}' font-size='10' text-anchor='middle' "
                     f"class='faint'>{int(xv)}</text>")
    for i, (lab, (xs, ys)) in enumerate(series.items()):
        cls = ["l1", "l2", "l3", "l4"][i % 4]
        pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(xs, ys))
        p.append(f"<polyline points='{pts}' fill='none' class='{cls}' stroke-width='2'/>")
        for a, b in zip(xs, ys):
            p.append(f"<circle cx='{X(a):.1f}' cy='{Y(b):.1f}' r='2.6' class='{cls}f'>"
                     f"<title>{esc(lab)}: {int(a)}, {fmt.format(b)}</title></circle>")
        p.append(f"<text x='{w - R + 6}' y='{Y(ys[-1]) + 4:.1f}' font-size='11' "
                 f"class='{cls}' stroke='none'>{esc(lab)}</text>")
    if ylab:
        p.append(f"<text x='4' y='10' font-size='10' class='faint'>{esc(ylab)}</text>")
    if xlab:
        p.append(f"<text x='{(w - R + L) / 2:.0f}' y='{h - 1}' font-size='10' "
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
