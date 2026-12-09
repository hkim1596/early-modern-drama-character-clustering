"""Case study 1 — RQ6: Where do landmark characters come from?

Builds docs/case-studies/rq06-landmark-origins.html and its evidence table
docs/case-studies/rq06_ancestor_ranks.csv from the 2026-07-07 run.

Read-only with respect to the project data: it reads
  data/character_documents.csv(.gz), data/embeddings.npy,
  data/cluster_xy_table__archetype.csv, data/cluster_names__archetype.json
and writes only the two files above.

The two spaces measured
  play-adjusted  = the clustering space of stage 04 (L2 → leave-one-out play
                   centering → 3 rounds of length deflation), rebuilt here with
                   the stage-04 functions; the script checks that it reproduces
                   the recorded centroid similarities.
  unadjusted     = the L2-normalised embeddings as stored.

Ancestor rank of A for character C = 1 + the number of candidates more similar
to C than A is, where candidates = clustered characters (the 6,466) from other
plays, dated strictly earlier than C under performance-first dating (the
site's year_gen: first-performance year, else catalogued year).

Usage:  python code/case_studies/rq06_landmark_origins.py
"""
from __future__ import annotations

import html
import importlib.util
import json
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
def load():
    doc_path = config.DATA_DIR / "character_documents.csv"
    if not doc_path.exists():
        doc_path = config.DATA_DIR / "character_documents.csv.gz"
    docs = pd.read_csv(doc_path, usecols=["character_id", "TCP", "n_words"],
                       low_memory=False)
    emb = np.load(config.DATA_DIR / "embeddings.npy").astype(np.float32)
    t = pd.read_csv(config.DATA_DIR / "cluster_xy_table__archetype.csv", low_memory=False)
    from utils import apply_record_corrections  # catalogue records of 23 texts (PROVENANCE_LOG Entry 022)
    apply_record_corrections(t, config.DATA_DIR / "catalogue_record_corrections.json")
    assert (t.character_id.values == docs.character_id.values).all(), "row order differs"

    logw = np.log10(docs["n_words"].clip(lower=1)).values
    raw = c4.l2(emb)
    adj = c4.deflate_length(c4.loo_play_centering(raw, docs["TCP"].values), logw,
                            config.LENGTH_DEFLATE_ROUNDS)

    # Reproduction check: centroid similarity recomputed from cluster means
    m = t.cluster.values >= 0
    Xf = c4.l2(adj[m])
    lab = t.cluster.values[m]
    cent = c4.l2(np.vstack([Xf[lab == k].mean(0) for k in range(lab.max() + 1)]))
    sims = (Xf * cent[lab]).sum(1)
    err = np.abs(sims - t.centroid_sim.values[m]).max()
    print(f"reproduction check: max |centroid_sim difference| = {err:.4f}")
    assert err < 0.01, "play-adjusted space does not reproduce the recorded run"

    # performance-first year (same rule as stage 07's year_gen)
    perf = pd.to_numeric(t.date_first_performance, errors="coerce")
    need = perf.isna() & t.date_first_performance.notna()
    perf[need] = pd.to_numeric(t.loc[need, "date_first_performance"].astype(str)
                               .str.extract(r"(\d{4})")[0], errors="coerce")
    perf = perf.where((perf >= 1400) & (perf <= 1700))
    yr = pd.to_numeric(t.year, errors="coerce")
    need = yr.isna() & t.year.notna()
    yr[need] = pd.to_numeric(t.loc[need, "year"].astype(str)
                             .str.extract(r"(\d{4})")[0], errors="coerce")
    t["yg"] = perf.fillna(yr)
    from utils import derive_display_columns   # clean display titles, as on the site
    disp = derive_display_columns(t.copy(), fills_path=config.DATA_DIR / "manual_metadata_fills.json")
    t = t[["character_id", "TCP", "normalized_name", "display_name", "n_words", "cluster",
           "centroid_sim", "yg"]].copy()
    t["title"] = disp["title"].values
    names = {int(k): v["name"] for k, v in json.load(open(
        config.DATA_DIR / "cluster_names__archetype.json"))["clusters"].items()}
    return t, {"adj": c4.l2(adj), "raw": raw}, names


def candidates(t, spaces, cid, later=False):
    """Similarity of every eligible earlier (or later) character to cid."""
    i = t.index[t.character_id == cid][0]
    pool = (t.cluster.values >= 0) & t.yg.notna().values & (t.TCP.values != t.TCP[i])
    pool &= (t.yg.values > t.yg[i]) if later else (t.yg.values < t.yg[i])
    d = t[pool].copy()
    for s, M in spaces.items():
        d[s] = M[pool] @ M[i]
        d[s + "_rank"] = d[s].rank(ascending=False, method="min").astype(int)
    return d


# ----------------------------------------------------------------------
# Cases
# ----------------------------------------------------------------------
# Lineages fixed in advance: the hand-built genealogies listed as validation
# sets in the project's Related_Studies_Bibliography §3 (2026-07-08), plus the
# Hamlet←Hieronimo pair from the RQ6 proof of concept (2026-07-06).
TESTS = [
    # (lineage, later character, named earlier character, source of the claim)
    ("Stage Jew", "A68727::SHYLOCK", "A06991::BARABAS", "Logan 2007 (Barabas → Shylock)"),
    ("Malcontent", "A07074::MALEVOLE", "A11954.32::HAMLET", "Stoll 1906 (Hamlet, Jaques, Malevole)"),
    ("Malcontent", "A07074::MALEVOLE", "A11954.10::JAQUES", "Stoll 1906"),
    ("Malcontent", "A13843::VINDICE", "A07074::MALEVOLE", "Bradbrook 1935, p. 69"),
    ("Malcontent", "A14872::BOSOLA", "A07074::MALEVOLE", "Bradbrook 1935, p. 69"),
    ("Revenger", "A11954.32::HAMLET", "A04942::HIERONIMO", "Bowers 1940; RQ6 proof of concept"),
    ("Revenger", "A18596::HOFFMAN", "A04942::HIERONIMO", "Bowers 1940; RQ6 proof of concept"),
    ("Revenger", "A13843::VINDICE", "A04942::HIERONIMO", "Bowers 1940"),
    ("Revenger", "A13843::VINDICE", "A11954.32::HAMLET", "Bowers 1940"),
    ("Tamburlaine's followers", "A11262::LOCRINE", "A07004.1::TAMBURLAINE", "Berek 1982"),
    ("Tamburlaine's followers", "A11262::HUMBER", "A07004.1::TAMBURLAINE", "Berek 1982"),
    ("Tamburlaine's followers", "A06184::SULLA", "A07004.1::TAMBURLAINE", "Berek 1982"),
    ("Tamburlaine's followers", "A06184::MARIUS", "A07004.1::TAMBURLAINE", "Berek 1982"),
]
# Found by the data, outside the rule above (reported separately).
FOUND = [
    ("Stage Jew", "A68727::SHYLOCK", "A15519::GERONTUS", "data; discussed by Lunney 2002, p. 113"),
    ("Malcontent", "A07074::MALEVOLE", "A04648::MACILENTE", "data"),
    ("Tamburlaine's followers", "A01839::SELIMUS", "A07004.1::TAMBURLAINE", "data"),
]
LANDMARKS = ["A68727::SHYLOCK", "A07074::MALEVOLE", "A11954.32::HAMLET",
             "A01839::SELIMUS"]
HIST_PAIRS = [("A68727::SHYLOCK", ["A15519::GERONTUS", "A06991::BARABAS"]),
              ("A07074::MALEVOLE", ["A04648::MACILENTE", "A11954.32::HAMLET"]),
              ("A11954.32::HAMLET", ["A04942::HIERONIMO"]),
              ("A01839::SELIMUS", ["A07004.1::TAMBURLAINE"])]


def verdict(ra, rr, n):
    top = max(1, round(n * 0.01))
    a, r = ra <= top, rr <= top
    if a and r:
        return "recovered in both measures"
    if a or r:
        return "recovered in one measure only"
    if min(ra, rr) <= max(1, round(n * 0.05)):
        return "near the top (within 5%)"
    return "not recovered"


# ----------------------------------------------------------------------
# HTML helpers
# ----------------------------------------------------------------------
def who(t, cid, link=True, root="../"):
    r = t[t.character_id == cid].iloc[0]
    title = r.title if isinstance(r.title, str) else r.TCP
    lab = f"{r.display_name.title() if isinstance(r.display_name, str) else r.normalized_name}"
    txt = f"{esc(lab)} <span class='muted'>({esc(str(title))}, {int(r.yg)})</span>"
    if link and r.cluster >= 0:
        return f"<a href='{root}characters/{s7.slugify(cid)}.html'>{txt}</a>"
    return txt


def short(t, cid):
    r = t[t.character_id == cid].iloc[0]
    return str(r.normalized_name).title()


def histogram_svg(d, space, marks, t, w=470, h=120, bins=40):
    v = d[space].values
    lo, hi = float(v.min()), float(v.max())
    counts, edges = np.histogram(v, bins=bins, range=(lo, hi))
    pad_l, pad_b, pad_t = 8, 22, 26
    bw = (w - 2 * pad_l) / bins
    cmax = counts.max()
    x = lambda s: pad_l + (s - lo) / (hi - lo) * (w - 2 * pad_l)
    parts = [f"<svg viewBox='0 0 {w} {h}' class='hist' role='img'>"]
    for k, c in enumerate(counts):
        bh = (h - pad_b - pad_t) * c / cmax
        parts.append(f"<rect x='{pad_l + k * bw:.1f}' y='{h - pad_b - bh:.1f}' "
                     f"width='{bw - 1:.1f}' height='{bh:.1f}' class='bin'/>")
    for j, cid in enumerate(marks):
        if cid not in set(d.character_id):
            continue
        row = d[d.character_id == cid].iloc[0]
        xx = x(row[space])
        mk = "m1" if j == 0 else "m2"
        parts.append(f"<line x1='{xx:.1f}' x2='{xx:.1f}' y1='{pad_t - 4 + 12 * j}' "
                     f"y2='{h - pad_b}' class='{mk}' stroke-width='2'/>")
        anchor = "end" if xx > w * 0.6 else "start"
        dx = -4 if anchor == "end" else 4
        parts.append(f"<text x='{xx + dx:.1f}' y='{pad_t + 12 * j}' font-size='11' "
                     f"text-anchor='{anchor}' class='{mk}' stroke='none'>{esc(short(t, cid))}: "
                     f"rank {int(row[space + '_rank'])}</text>")
    parts.append(f"<text x='{pad_l}' y='{h - 6}' font-size='10' class='faint'>"
                 f"less similar</text><text x='{w - pad_l}' y='{h - 6}' font-size='10' "
                 f"text-anchor='end' class='faint'>more similar</text></svg>")
    return "".join(parts)


def timeline_svg(t, edges):
    """One row per lineage: characters on a dated baseline, each tested link
    drawn as an arc from the earlier to the later character.
    edges: list of (lineage, later_cid, earlier_cid, rank_adj, rank_raw, n)."""
    lineages = []
    for e in edges:
        if e[0] not in lineages:
            lineages.append(e[0])
    w, row_h, left = 1000, 160, 175
    h = row_h * len(lineages) + 30
    y0, y1 = 1576, 1622
    x = lambda y: left + (y - y0) / (y1 - y0) * (w - left - 40)
    p = [f"<svg viewBox='0 0 {w} {h}' class='timeline' role='img'>"]
    for yy in range(1580, 1621, 10):
        p.append(f"<line x1='{x(yy):.0f}' x2='{x(yy):.0f}' y1='8' y2='{h - 24}' "
                 f"class='grid'/><text x='{x(yy):.0f}' y='{h - 8}' font-size='11' "
                 f"text-anchor='middle' class='faint'>{yy}</text>")
    for li, lin in enumerate(lineages):
        base = row_h * li + row_h - 54
        p.append(f"<text x='8' y='{base + 4:.0f}' font-size='13' font-weight='600' "
                 f">{esc(lin)}</text>"
                 f"<line x1='{left - 10}' x2='{w - 20}' y1='{base}' y2='{base}' "
                 f"class='base'/>")
        lin_edges = [e for e in edges if e[0] == lin]
        nodes = {}
        for e in lin_edges:
            for cid in (e[1], e[2]):
                nodes[cid] = float(t.loc[t.character_id == cid, "yg"].iloc[0])
        order = sorted(nodes, key=lambda c: (nodes[c], c))
        pos = {}
        for k, c in enumerate(order):     # nudge characters that share a year
            same = [o for o in order[:k] if nodes[o] == nodes[c]]
            pos[c] = x(nodes[c]) + 14 * len(same)
        for e in sorted(lin_edges, key=lambda e: -abs(pos[e[1]] - pos[e[2]])):
            xa, xb = pos[e[2]], pos[e[1]]
            best = min(e[3], e[4])
            if best <= max(1, round(e[5] * .01)):
                colour, width, dash = "e-top", 2.6, ""
            elif best <= max(1, round(e[5] * .05)):
                colour, width, dash = "e-near", 2, ""
            else:
                colour, width, dash = "e-no", 1.6, " stroke-dasharray='4 3'"
            lift = min(88, 18 + abs(xb - xa) * 0.28)
            mx = (xa + xb) / 2
            p.append(f"<path d='M{xa:.0f},{base} Q{mx:.0f},{base - 2 * lift:.0f} "
                     f"{xb:.0f},{base}' fill='none' class='{colour}' "
                     f"stroke-width='{width}'{dash}><title>{esc(short(t, e[2]))} to "
                     f"{esc(short(t, e[1]))}: rank {e[3]:,} play-adjusted, {e[4]:,} "
                     f"unadjusted, of {e[5]:,} earlier characters</title></path>")
        for k, c in enumerate(order):
            ly = base + 16 + 13 * (k % 3)
            p.append(f"<circle cx='{pos[c]:.0f}' cy='{base}' r='4.5' class='node' "
                     f"stroke-width='1.4'/>"
                     f"<text x='{pos[c]:.0f}' y='{ly}' font-size='11' "
                     f"text-anchor='middle'>{esc(short(t, c))}</text>")
    p.append("</svg>")
    return "".join(p)


def tag(kind):
    return {"rec": "<span class='status s-rec'>recorded run</span>",
            "new": "<span class='status s-new'>new count</span>",
            "lead": "<span class='status s-lead'>lead, not tested</span>"}[kind]


# ----------------------------------------------------------------------
def main():
    t, spaces, cnames = load()

    rows = []
    for group, kind in ((TESTS, "rule"), (FOUND, "found")):
        for lin, later, earlier, src in group:
            d = candidates(t, spaces, later)
            r = d[d.character_id == earlier].iloc[0]
            top_adj = d.nsmallest(1, "adj_rank").character_id.iloc[0]
            top_raw = d.nsmallest(1, "raw_rank").character_id.iloc[0]
            rows.append(dict(lineage=lin, set=kind, later=later, earlier=earlier,
                             claim_source=src, n_candidates=len(d),
                             rank_play_adjusted=int(r.adj_rank),
                             rank_unadjusted=int(r.raw_rank),
                             first_play_adjusted=top_adj, first_unadjusted=top_raw))
    R = pd.DataFrame(rows)
    R["result"] = [verdict(a, b, n) for a, b, n in
                   zip(R.rank_play_adjusted, R.rank_unadjusted, R.n_candidates)]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R.to_csv(OUT_DIR / "rq06_ancestor_ranks.csv", index=False)
    print(R[["later", "earlier", "rank_play_adjusted", "rank_unadjusted",
             "n_candidates", "result"]].to_string())

    def rank_cell(r):
        return (f"<td class='num'>{r.rank_play_adjusted:,}</td>"
                f"<td class='num'>{r.rank_unadjusted:,}</td>"
                f"<td class='num'>{r.n_candidates:,}</td>")

    def table(sub):
        out = ["<table><tr><th>Lineage</th><th>Later character</th>"
               "<th>Named earlier character</th><th>Rank, play-adjusted</th>"
               "<th>Rank, unadjusted</th><th>Earlier characters</th>"
               "<th>Result</th><th>Claim from</th></tr>"]
        for r in sub.itertuples():
            out.append(f"<tr><td>{esc(r.lineage)}</td><td>{who(t, r.later)}</td>"
                       f"<td>{who(t, r.earlier)}</td>{rank_cell(r)}"
                       f"<td>{esc(r.result)}</td><td class='muted'>{esc(r.claim_source.replace('RQ6 proof of concept', 'initial comparison'))}"
                       f"</td></tr>")
        out.append("</table>")
        return "".join(out)

    rule = R[R.set == "rule"]
    n_both = int((rule.result == "recovered in both measures").sum())
    n_one = int((rule.result == "recovered in one measure only").sum())
    n_near = int((rule.result == "near the top (within 5%)").sum())
    n_not = int((rule.result == "not recovered").sum())

    # ancestor / descendant lists per landmark
    def nbr_table(cid):
        anc = candidates(t, spaces, cid)
        des = candidates(t, spaces, cid, later=True)
        out = ["<table><tr><th>#</th><th>Nearest earlier, play-adjusted</th>"
               "<th>Nearest earlier, unadjusted</th><th>Nearest later, play-adjusted</th>"
               "<th>Nearest later, unadjusted</th></tr>"]
        cols = [anc.nsmallest(5, "adj_rank"), anc.nsmallest(5, "raw_rank"),
                des.nsmallest(5, "adj_rank"), des.nsmallest(5, "raw_rank")]
        for k in range(5):
            cells = "".join(f"<td>{who(t, c.character_id.iloc[k])}</td>" for c in cols)
            out.append(f"<tr><td>{k + 1}</td>{cells}</tr>")
        out.append("</table>")
        return "".join(out)

    def clus(cid):
        r = t[t.character_id == cid].iloc[0]
        return (f"<a href='../cluster_{int(r.cluster):02d}.html'>cluster {int(r.cluster)}, "
                f"{esc(cnames[int(r.cluster)])}</a> (typicality {r.centroid_sim:.2f})")

    hists = []
    for later, marks in HIST_PAIRS:
        d = candidates(t, spaces, later)
        hists.append(
            f"<h3>{who(t, later)}: all {len(d):,} earlier characters</h3>"
            f"<div class='fig-pair'><div><h4>Play-adjusted</h4><div class='fig'>"
            f"{histogram_svg(d, 'adj', marks, t)}</div></div><div><h4>Unadjusted</h4>"
            f"<div class='fig'>{histogram_svg(d, 'raw', marks, t)}</div></div></div>")

    edges = [(r.lineage, r.later, r.earlier, r.rank_play_adjusted, r.rank_unadjusted,
              r.n_candidates) for r in R.itertuples()]

    # the table as published before 8 December 2026 (its csv): earlier characters, the two ranks, the result
    BEFORE = {('A68727::SHYLOCK', 'A06991::BARABAS'): (1571, 17, 2, 'recovered in one measure only'),
              ('A07074::MALEVOLE', 'A11954.32::HAMLET'): (2515, 453, 1, 'recovered in one measure only'),
              ('A07074::MALEVOLE', 'A11954.10::JAQUES'): (2515, 1140, 333, 'not recovered'),
              ('A13843::VINDICE', 'A07074::MALEVOLE'): (2947, 625, 3, 'recovered in one measure only'),
              ('A14872::BOSOLA', 'A07074::MALEVOLE'): (4105, 1067, 13, 'recovered in one measure only'),
              ('A11954.32::HAMLET', 'A04942::HIERONIMO'): (2111, 115, 22, 'near the top (within 5%)'),
              ('A18596::HOFFMAN', 'A04942::HIERONIMO'): (2242, 34, 3, 'recovered in one measure only'),
              ('A13843::VINDICE', 'A04942::HIERONIMO'): (2947, 2114, 191, 'not recovered'),
              ('A13843::VINDICE', 'A11954.32::HAMLET'): (2947, 25, 2, 'recovered in both measures'),
              ('A11262::LOCRINE', 'A07004.1::TAMBURLAINE'): (1403, 105, 30, 'near the top (within 5%)'),
              ('A11262::HUMBER', 'A07004.1::TAMBURLAINE'): (1403, 58, 29, 'near the top (within 5%)'),
              ('A06184::SULLA', 'A07004.1::TAMBURLAINE'): (634, 10, 6, 'recovered in one measure only'),
              ('A06184::MARIUS', 'A07004.1::TAMBURLAINE'): (634, 30, 10, 'near the top (within 5%)'),
              ('A68727::SHYLOCK', 'A15519::GERONTUS'): (1571, 1, 1, 'recovered in both measures'),
              ('A07074::MALEVOLE', 'A04648::MACILENTE'): (2515, 3, 2, 'recovered in both measures'),
              ('A01839::SELIMUS', 'A07004.1::TAMBURLAINE'): (4343, 1, 7, 'recovered in both measures')}
    NOW = {(r.later, r.earlier): (int(r.n_candidates), int(r.rank_play_adjusted), int(r.rank_unadjusted), r.result)
           for r in R.itertuples()}
    assert list(NOW) == list(BEFORE) and all(NOW[k][3] == BEFORE[k][3] for k in NOW), "a result changed"
    moved = {k: (BEFORE[k][:3], NOW[k][:3]) for k in NOW if NOW[k] != BEFORE[k]}
    assert len(moved) == 5 and sorted(v[1][0] - v[0][0] for v in moved.values()) == [9, 11, 12, 12, 12], moved
    assert sorted((v[0][1], v[1][1]) for v in moved.values() if v[0][1] != v[1][1]) == [(625, 627), (1067, 1069), (2114, 2123)]
    assert all(v[0][2] == v[1][2] for v in moved.values())
    # the figures typed in the finding
    assert NOW[("A68727::SHYLOCK", "A15519::GERONTUS")][:3] == (1571, 1, 1)
    assert NOW[("A07074::MALEVOLE", "A04648::MACILENTE")][1:3] == (3, 2)
    assert NOW[("A11954.32::HAMLET", "A04942::HIERONIMO")][:3] == (2111, 115, 22)
    from common import records_note
    NOTE = ("The dates of the corrected texts enter this page through the counts of earlier characters. Five rows of "
            "the table count 9 to 12 more earlier characters than before, and in three of them the play-adjusted rank "
            "moved (625 to 627, 1,067 to 1,069 and 2,114 to 2,123). No unadjusted rank moved, and every result in the "
            "table is the same.")

    title = s7.finding_title("RQ6")
    body = f"""
<div class="wrap cs">
<nav class="crumbs"><a href="../index.html">Home</a> › <a href="index.html">Case studies</a></nav>
<h1>{esc(title)}</h1>
<p>{s7.evidence_badge('strong')} Two pairs of characters rank near the top in both measures.
Whether one playwright borrowed from another is less certain.</p>

<div class="finding"><b>Gerontus</b> of <i>The Three Ladies of London</i> (1581) ranks
first among the 1,571 earlier characters compared with <b>Shylock</b>, both before and
after adjusting each character’s speech for the play it belongs to. Jonson’s <b>Macilente</b>
ranks second for Marston’s <b>Malevole</b> before adjustment and third afterwards.
Both pairs emerged from the data. Of the {len(rule)} links specified in advance from the
scholarship, {n_both} {'is' if n_both == 1 else 'are'} in the top 1% in both measures, {n_one} in one
measure only, {n_near} in the top 5%, and {n_not} outside the top 5% in both.
For Hamlet, Hieronimo ranks 22nd of 2,111 before adjustment and 115th afterwards.</div>
{records_note(NOTE)}

<h2>1. How the comparison works</h2>
<p>For each lineage proposed by a critic, the test ranks the earlier character against all
other earlier characters by similarity of speech. A place in the top 1% supports a close
verbal resemblance. A rank near the middle is what chance predicts.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Character page</b> of the later character (for example
{who(t, 'A68727::SHYLOCK')}): note the cluster, the typicality and the first-performance year.</li>
<li><b>Cluster page</b> for that cluster: read the roster in date order to see which earlier
members share the region; read "Landmarks" for prototype candidates.</li>
<li><b>Interactive map</b>: filter by decade to see what was on stage before the character.</li>
<li><b>Character page</b> of the proposed ancestor: compare the full speech.</li>
<li>The ranks on this page go one step further than the site: they compare a character with
<i>every</i> earlier character, not only with members of its own cluster.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The lineages tested were fixed before any ranks were computed. They are the hand-built
genealogies listed as validation sets in the project's <i>Related Studies</i> bibliography,
section 3 (2026-07-08): Stoll on the malcontent, Bowers on the revenger, Berek on
Tamburlaine's imitators, Logan on Marlowe's Barabas and Shylock, plus the Hieronimo–Hamlet
pair from the project’s initial comparison. A pair is tested only when both characters are in the
6,466 clustered characters and the later one has a later performance date. Robert Greene's
<i>Selimus</i> (1592), on Berek's list, is not in the corpus; <i>Alphonsus</i> shares
Tamburlaine's year (1587), so it cannot be tested.</p>

<h2>4. Results table {tag('new')}</h2>
<p>Rank 1 means the named character is the most similar of all earlier characters from other
plays. "Play-adjusted" is the space the clusters are built in (each character compared with
its own play-mates, part length removed). "Unadjusted" is the embedding as stored, which
keeps what a character shares with its play, author and period.</p>
<h3>Lineages fixed in advance</h3>
{table(rule)}
<h3>Found by the data, outside the rule</h3>
{table(R[R.set == 'found'])}
<p class="muted">Full table: <a href="rq06_ancestor_ranks.csv">rq06_ancestor_ranks.csv</a>.
By chance alone, a named character would rank in the top 1% about once in a hundred
tests.</p>

<h2>5. Characters</h2>

<h3>Shylock and Gerontus</h3>
<p>{who(t, 'A68727::SHYLOCK')}: {clus('A68727::SHYLOCK')} {tag('rec')}.
{who(t, 'A15519::GERONTUS')}, Robert Wilson's Jewish moneylender who lends to the merchant
Mercadore and forgives the debt rather than see him renounce his faith:
{clus('A15519::GERONTUS')} {tag('rec')}. The two are in different clusters, but Gerontus is
Shylock's closest earlier character in both measures {tag('new')}. Marlowe's Barabas is
second in the unadjusted measure and 17th in the play-adjusted one.</p>
<div class="quote-pair">
<blockquote>"But many of you Christians make no conscience to falsify your faith and break
your day. I should have been paid at three months end, and now it is two year you have
been away."<cite>Gerontus, <i>The Three Ladies of London</i> (corpus text, TCP A15519;
Lunney quotes the same lines from the edition she uses, ll. 1245-6)</cite></blockquote>
<blockquote>"He hath disgraced me, and hindered me half a million, laughed at my losses,
mocked at my gains, scorned my nation, thwarted my bargains, cooled my friends, heated mine
enemies, and what's his reason? I am a Jew."<cite>Shylock, <i>The Merchant of Venice</i>
3.1 (corpus text, TCP A68727)</cite></blockquote>
</div>

<h3>Malevole, Macilente and Hamlet</h3>
<p>{who(t, 'A07074::MALEVOLE')}: {clus('A07074::MALEVOLE')} {tag('rec')}.
{who(t, 'A04648::MACILENTE')}: {clus('A04648::MACILENTE')} {tag('rec')}.
In the unadjusted measure Malevole's two closest earlier characters are Hamlet and Macilente,
and his closest later characters include Flamineo, Vindice and Bosola {tag('new')}. In the
play-adjusted measure only Macilente stays near the top (rank 3).</p>
<div class="quote-pair">
<blockquote>"I'll come among you, you goatish-blooded toderers, as gum into taffeta, to fret,
to fret."<cite>Malevole, <i>The Malcontent</i> 1.2 (corpus text, TCP A07074)</cite></blockquote>
<blockquote>"I envy not this buffon, for indeed / Neither his fortune's nor his parts deserve
it; / But I do hate him as I hate the devil."<cite>Macilente, <i>Every Man Out of His
Humour</i> (corpus text, TCP A04648)</cite></blockquote>
</div>

<h3>Hamlet and Hieronimo</h3>
<p><a href="../talks/hamlet/#hieronimo-grief">Conference presentation on Hamlet’s genealogy</a> · Paired passages from Kyd and Shakespeare, with the full talk in English and Korean.</p>
<p>{who(t, 'A11954.32::HAMLET')}: {clus('A11954.32::HAMLET')} {tag('rec')}.
{who(t, 'A04942::HIERONIMO')}: {clus('A04942::HIERONIMO')} {tag('rec')}.
Hieronimo ranks 22nd of 2,111 earlier characters for Hamlet in the unadjusted measure (top
1.1%) and 115th in the play-adjusted one (top 5.5%) {tag('new')}. He ranks third for Henry
Chettle's Hoffman (1602), another revenger, in the unadjusted measure.</p>
<div class="quote-pair">
<blockquote>"O eyes, no eyes but fountains fraught with tears, / O life, no life, but lively
form of death: / O world, no world but mass of public wrongs."<cite>Hieronimo, <i>The
Spanish Tragedy</i> 3.2 (corpus text, TCP A04942)</cite></blockquote>
<blockquote>"O what a rogue and peasant slave am I? / Is it not monstrous that this player
here, / But in a fiction, in a dream of passion, / Could force his soul so to his whole
conceit"<cite>Hamlet, <i>Hamlet</i> 2.2 (corpus text, First Folio)</cite></blockquote>
</div>

<h3>Tamburlaine and Goffe's Selimus</h3>
<p>{who(t, 'A07004.1::TAMBURLAINE')}: {clus('A07004.1::TAMBURLAINE')} {tag('rec')}.
{who(t, 'A01839::SELIMUS')} in Thomas Goffe's <i>The Raging Turk</i>:
{clus('A01839::SELIMUS')} {tag('rec')}. The two share a cluster, and Tamburlaine is the
closest of 4,343 earlier characters to Goffe's Selimus in the play-adjusted measure and
seventh in the unadjusted one, about thirty years later {tag('new')}. Of Berek's 1580s imitators, Lodge's Sulla ranks Tamburlaine
10th of 634 and 6th unadjusted.</p>
<div class="quote-pair">
<blockquote>"I hold the Fates bound fast in iron chains, / And with my hand turn Fortune's
wheel about"<cite>Tamburlaine, <i>1 Tamburlaine</i> 1.2 (corpus text)</cite></blockquote>
<blockquote>"for with this hand I [move] / The wheel of Fate"<cite>Selimus, <i>The Raging
Turk</i> (corpus text, TCP A01839; the corpus reads "I mou", cut at the line end)</cite></blockquote>
</div>
<p class="muted">Play quotations follow the corpus text (EEBO-TCP transcription, with the
project's modernised spelling), which is the text the speech space was built from. Words
split at a line end in the transcription are rejoined (for example "Nam cion" as "nation",
"Toad rers" as "toderers") and capitals are normalised; nothing else is changed. Act and
scene are given for orientation. A slash marks the start of a new line of verse.</p>

<h2>6. Criticism</h2>
<blockquote>"It was familiar to the audience from earlier plays, including the <i>Three
Ladies</i>. The most notable instance there is that of the charitable Jew Gerontus"
<cite>Ruth Lunney, <i>Marlowe and the Popular Tradition</i>, p. 113, on Barabas's satire of
the Christians</cite></blockquote>
<blockquote>"Philologus (the despairing Calvinist hero of <i>The Conflict of Conscience</i>)
is supplanted by Faustus, Cambises (the appalling tyrant) by Macbeth, and Hieronymo (the
avenger) by Hamlet."<cite>Lunney, p. 126</cite></blockquote>
<blockquote>"The boldest form of this convention is that of the disguised villain hero,
Malevole, Vindice, Bosola"<cite>M. C. Bradbrook, <i>Themes and Conventions of Elizabethan
Tragedy</i>, p. 69</cite></blockquote>
<blockquote>"its bitter Malevoles, Vindicis, and Flamineos"<cite>Madeleine Doran,
<i>Endeavors of Art</i>, p. 216, listing the "vivid and memorable figures" of Elizabethan
drama</cite></blockquote>
<p><b>Predictions.</b> Lunney links Barabas to Gerontus by a shared kind of satire, so
Gerontus should rank high for Barabas's successor as well; he ranks first for Shylock.
Bradbrook and Doran name Malevole, Vindice, Bosola and Flamineo as one kind, so the four
should sit close together; they do in the unadjusted measure (Vindice ranks Malevole 3rd,
Bosola ranks Vindice 4th) but not in the play-adjusted one. Lunney's "supplanted" describes a
change in how the avenger is presented, not a copy; a middling rank for Hieronimo fits that
reading better than a first place would.</p>

<h2>7. Evidence at four levels</h2>
<h3>Corpus: where the named ancestor falls among all earlier characters {tag('new')}</h3>
<p>Each grey bar counts earlier characters at that level of similarity. The coloured line
marks the named ancestor and its rank.</p>
{''.join(hists)}
<h3>Lineage: every link in the results table, on a timeline {tag('new')}</h3>
<p>Each arc runs from the earlier character to the later one. Purple: the earlier character is in the top 1% of candidates in at least one measure. Gold: top 5%. Grey dashes: not near the top. Hover over an arc for both ranks. Characters with the same year are nudged apart so their labels can be read.</p>
<div class='fig'>{timeline_svg(t, edges)}</div>
<h3>Neighbourhood: the five nearest earlier and later characters {tag('new')}</h3>
{''.join(f'<details><summary>{who(t, c, link=False)}</summary>{nbr_table(c)}</details>' for c in LANDMARKS)}
<h3>Speech</h3>
<p>See the paired quotations in part 5, and the full speech on each character page.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Supported:</b> the speech space can recover named lineages at corpus scale. Two pairs
reach the top three of more than 1,500 candidates in both measures.</li>
<li><b>Not supported:</b> that it recovers every lineage. Jaques is not near Malevole, and
Hieronimo is not near Vindice. The proof-of-concept result for Hamlet does not hold in the
current run.</li>
<li><b>The two measures disagree in a useful way.</b> The malcontent line appears only in the
unadjusted measure, which keeps what a character shares with its play, author and decade. It
may record a shared Jacobean satiric style (what Stoll called "kinship") rather than a
character copied from another. Compare the findings on
<a href="rq08-style-vs-function.html">speech and dramatic role</a> and
<a href="rq11-what-an-edge-measures.html">what characters with similar voices share</a>.</li>
<li><b>Subject matter.</b> Names are masked, but words such as "Jew", "ducats" and "interest"
are not. The Shylock–Gerontus link may rest partly on shared subject (moneylending) as well
as shared manner. A test that also masks these words is needed.</li>
<li><b>Author.</b> No top pair shares an author, so author style does not explain them.</li>
</ul>

<h2>9. Evidence and limits</h2>
<table>
<tr><th>Criterion</th><th>Evidence</th></tr>
<tr><td>Lineages fixed by a rule before looking</td><td>Yes for the main table; Gerontus,
Macilente and Goffe's Selimus were found afterwards and are reported apart</td></tr>
<tr><td>Result above chance</td><td>Yes for Shylock–Gerontus (1 of 1,571) and
Malevole–Macilente (3 and 2 of 2,515)</td></tr>
<tr><td>Holds in both measures</td><td>Yes for those two; the malcontent line holds in one</td></tr>
<tr><td>Not explained by author or play</td><td>Yes: different authors and plays</td></tr>
<tr><td>Not explained by shared subject</td><td>Not checked (see part 8)</td></tr>
<tr><td>Engages named criticism</td><td>Yes: Lunney, Bradbrook, Doran</td></tr>
<tr><td>Quotations checked against the text analysed</td><td>Yes: all quoted from the corpus text</td></tr>
</table>
<p>The Shylock–Gerontus and Malevole–Macilente rankings hold in both measures.
Shared subject matter could account for some of the resemblance, particularly the
moneylending vocabulary shared by Shylock and Gerontus. The proposed malcontent
line appears only before adjustment for the play. The rankings give little support
to Hieronimo as Hamlet’s direct ancestor.</p>

<details class="evidence-notes"><summary>Data and reading notes</summary>
<p>Study RQ6</p>
<p>Each number on this page is marked {tag('rec')} when the site already shows it,
{tag('new')} when it was computed for this case study by
<code>code/case_studies/rq06_landmark_origins.py</code>, or {tag('lead')} when it is a
pattern that still needs a test.</p>
<h2>10. Reproduction and sources</h2>
<ul>
<li>Run: {RUN}. Script: <code>code/case_studies/rq06_landmark_origins.py</code>; it rebuilds
the clustering space with the stage-04 functions and checks it against the recorded
typicality values before computing any rank.</li>
<li>Data read: <code>data/embeddings.npy</code>, <code>data/character_documents.csv</code>,
<code>data/cluster_xy_table__archetype.csv</code>, <code>data/cluster_names__archetype.json</code>.
No data file is changed.</li>
<li>Dating: performance-first, as on the cluster pages (first-performance year, else the
catalogued year).</li>
<li>Criticism: Ruth Lunney, <i>Marlowe and the Popular Tradition: Innovation in the English
Drama before 1595</i> (Manchester UP, 2002), pp. 113, 126. M. C. Bradbrook, <i>Themes and
Conventions of Elizabethan Tragedy</i> (Cambridge UP, 1935), p. 69. Madeleine Doran,
<i>Endeavors of Art</i> (Wisconsin UP, 1954), p. 216.</li>
<li>Lineage sources named in the rule: E. E. Stoll, "Shakspere, Marston, and the Malcontent
Type", <i>Modern Philology</i> 3 (1906); Fredson Bowers, <i>Elizabethan Revenge Tragedy</i>
(1940); Peter Berek, "Tamburlaine's Weak Sons", <i>Renaissance Drama</i> n.s. 13 (1982);
Robert A. Logan, <i>Shakespeare's Marlowe</i> (2007).</li>
</ul>
</details>
</div>"""

    page = (f"<!doctype html><html lang='en'><head>{s7.page_head(title, '../')}"
            f"</head><body>{s7.masthead('../', 'cases')}{body}</body></html>")
    (OUT_DIR / "rq06-landmark-origins.html").write_text(page, encoding="utf-8")
    print("written", OUT_DIR / "rq06-landmark-origins.html")


if __name__ == "__main__":
    main()
