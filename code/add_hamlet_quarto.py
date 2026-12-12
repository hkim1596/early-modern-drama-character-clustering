"""
add_hamlet_quarto.py — show the 1603 quarto of Hamlet on the site as its own play
==================================================================================
The quarto of 1603 (EEBO-TCP A11959) is in the embeddings and in the table of parts,
but the clustering keeps one text of each play and for Hamlet it keeps the Folio text
(A11954.32). This script places the quarto's parts on the published site without
fitting the groups again:

  1. each quarto part of 150 words or more is put in the same adjusted space as the
     clustered parts (play centring within the quarto, then removal of the length
     direction, as in 04_cluster.py);
  2. it is given the group whose centre it is nearest to, and its typicality (cosine
     to that centre), which is the figure the site prints for every part;
  3. its place on the Map is the weighted mean position of the five members of that
     group nearest to it;
  4. the Map gets one more trace, each part gets a character page, each group that
     receives a part gets a short section, and the Folio pages link to the quarto
     pages;
  5. the Shylock and Hamlet case study (rq06) gets the section that sets the two
     texts side by side (code/hamlet_quarto_section.py).

The groups, their centres, the count of 6,466 clustered parts and every case study
are unchanged. The quarto parts are marked everywhere as placed afterwards.

The script can be run again at any time; it replaces what it wrote before. Run it
after stage 07 or after refresh_site_shell.py if those are run.

    pip install scikit-learn
    python code/add_hamlet_quarto.py

Output besides the pages: data/hamlet_quarto_placement.csv
"""
from __future__ import annotations

import base64
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT / "docs"
sys.path.insert(0, str(HERE))
import config  # noqa: E402
import hamlet_quarto_section as hq  # noqa: E402


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


c4 = _load("stage04", "04_cluster.py")
s7 = _load("stage07", "07_generate_site.py")

QUARTO = "A11959"
FOLIO = "A11954.32"
PLAY_TITLE = "Hamlet, Prince of Denmark (quarto of 1603)"
TRACE_NAME = "Hamlet, quarto of 1603 (placed afterwards)"
MARK = "q1603"
NEIGHBOURS = 5
# quarto part -> the Folio part that answers to it
COUNTERPART = {
    "2 SENTINEL": "BARNARDO", "HORATIO": "HORATIO", "MARCELLUS": "MARCELLUS",
    "CLAUDIUS": "CLAUDIUS", "GERTRED": "GERTRUDE", "HAMLET": "HAMLET",
    "CORAMBIS": "POLONIUS", "LEARTES": "LAERTES", "OFELIA": "OPHELIA",
    "GHOST": "GHOST", "ROSSENCRAFT": "ROSENCRANTZ", "GILDERSTONE": "GUILDENSTERN",
    "PLAYER": "1 PLAYER", "GRAVEDIGGER": "GRAVEDIGGER",
}
NOTE = (
    "This part comes from the quarto of <i>Hamlet</i> printed in 1603. The groups on this "
    "site were formed from one text of each play, and for <i>Hamlet</i> that text is the "
    "Folio of 1623. The parts of the quarto were placed afterwards: each was given the "
    "group whose centre it is nearest to, and the groups themselves were not formed again. "
    "The quarto's parts are not in the count of 6,466 clustered characters or in the case "
    "studies, except where a case study says so. No date of first performance is given, "
    "because scholars dispute when this text was written and how it came to be printed."
)


def esc(x) -> str:
    return s7.esc(x)


# ───────────────────────── placement ─────────────────────────
def place() -> tuple[pd.DataFrame, pd.DataFrame]:
    t = pd.read_csv(ROOT / "data/character_documents.csv.gz", low_memory=False)
    emb = np.load(ROOT / "data/embeddings.npy").astype(np.float32)
    assert len(t) == len(emb)
    logw = np.log10(t.n_words.clip(lower=1)).values
    raw = c4.l2(emb)
    adj = c4.l2(c4.deflate_length(c4.loo_play_centering(raw, t.TCP.values), logw,
                                  config.LENGTH_DEFLATE_ROUNDS))
    cl = pd.read_csv(DOCS / "case-studies/rq37_parts.csv",
                     usecols=["character_id", "cluster"]).set_index("character_id").cluster
    t["cluster"] = t.character_id.map(cl).fillna(-1).astype(int)
    k_all = sorted(c for c in t.cluster.unique() if c >= 0)
    cent = c4.l2(np.vstack([adj[t.cluster.values == k].mean(0) for k in k_all]))

    # positions of the clustered parts, read from the published Map
    html = (DOCS / "interactive_clusters__archetype.html").read_text(encoding="utf-8")
    data, _, _ = map_data(strip_trace(html))
    xy = np.full((len(t), 2), np.nan)
    for k in k_all:
        tr = data[k]
        assert tr["name"].startswith(f"{k}:"), tr["name"]
        rows = np.where(t.cluster.values == k)[0]
        x = np.frombuffer(base64.b64decode(tr["x"]["bdata"]), dtype=tr["x"]["dtype"])
        y = np.frombuffer(base64.b64decode(tr["y"]["bdata"]), dtype=tr["y"]["dtype"])
        assert len(x) == len(rows), (k, len(x), len(rows))
        xy[rows, 0], xy[rows, 1] = x, y

    ix = {c: i for i, c in enumerate(t.character_id)}
    out = []
    for i in np.where((t.TCP.values == QUARTO) & (t.n_words.values >= config.MIN_WORDS_CLUSTER))[0]:
        sims = cent @ adj[i]
        order = np.argsort(-sims)
        k = int(order[0])
        mem = np.where(t.cluster.values == k)[0]
        s = adj[mem] @ adj[i]
        top = np.argsort(-s)[:NEIGHBOURS]
        w = s[top] - s[top].min() + 1e-3
        pos = (xy[mem[top]] * w[:, None]).sum(0) / w.sum()
        name = t.display_name[i]
        fol = COUNTERPART.get(name)
        fi = ix.get(f"{FOLIO}::{fol}") if fol else None
        out.append({
            "character_id": t.character_id[i], "display_name": name,
            "n_words": int(t.n_words[i]), "cluster": k,
            "typicality": round(float(sims[k]), 4),
            "second_cluster": int(order[1]),
            "second_typicality": round(float(sims[order[1]]), 4),
            "x": round(float(pos[0]), 4), "y": round(float(pos[1]), 4),
            "nearest_members": " | ".join(t.character_id[mem[top]]),
            "folio_part": f"{FOLIO}::{fol}" if fi is not None else "",
            "folio_cluster": int(t.cluster[fi]) if fi is not None else "",
            "likeness_to_folio_part": round(float(adj[i] @ adj[fi]), 4) if fi is not None else "",
        })
    return pd.DataFrame(out), t


# ───────────────────────── the Map ─────────────────────────
def map_data(html: str):
    j = html.find("[", html.find("Plotly.newPlot("))
    data, end = json.JSONDecoder().raw_decode(html[j:])
    return data, j, j + end


def strip_trace(html: str) -> str:
    """Remove the quarto trace and note if an earlier run added them."""
    key = ',{"meta":"%s"' % MARK
    a = html.find(key)
    if a != -1:
        _, n = json.JSONDecoder().raw_decode(html[a + 1:])
        html = html[:a] + html[a + 1 + n:]
    return re.sub(rf"\n?<!--{MARK}-->.*?<!--/{MARK}-->", "", html, flags=re.S)


def js(obj) -> str:
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            .replace("<", "\\u003c").replace(">", "\\u003e"))


def write_map(pl: pd.DataFrame, names: dict) -> None:
    p = DOCS / "interactive_clusters__archetype.html"
    html = strip_trace(p.read_text(encoding="utf-8"))
    _, _, end = map_data(html)
    hover = [
        f"Play: {PLAY_TITLE}<br>Author: Shakespeare, William<br>Printed: 1603"
        f"<br>Genre: Tragedy<br>Character: {r.display_name}"
        f"<br>Nearest group: {r.cluster}: {names[r.cluster]}"
        f"<br>Placed afterwards; the groups were not formed again"
        for r in pl.itertuples()
    ]
    trace = {
        "meta": MARK, "hoverinfo": "text", "hovertext": hover,
        "marker": {"color": "#c8102e", "symbol": "diamond", "size": 11, "opacity": 1.0,
                   "line": {"color": "#ffffff", "width": 1.5}},
        "mode": "markers", "name": TRACE_NAME, "showlegend": True,
        "x": [float(v) for v in pl.x], "y": [float(v) for v in pl.y], "type": "scattergl",
        # file name of each part's page: a double click on the point opens it (code/add_map_links.py)
        "customdata": [page_name(r.character_id) for r in pl.itertuples()],
    }
    html = html[:end - 1] + "," + js(trace) + html[end - 1:]
    note = (f'\n<!--{MARK}--><p class="lede" style="font-size:.92rem">The red diamonds are the '
            f'{len(pl)} parts of the quarto of <i>Hamlet</i> printed in 1603. They were placed '
            'afterwards, each beside the members of the group it is nearest to; the groups were '
            'formed from the Folio text. The menus above the map do not filter them. See '
            f'<a href="methods.html#quarto-1603">Methods</a>.</p><!--/{MARK}-->')
    anchor = "distances on the map are approximate.</p>"
    assert anchor in html
    html = html.replace(anchor, anchor + note, 1)
    p.write_text(html, encoding="utf-8")


# ───────────────────────── pages ─────────────────────────
def page_name(character_id: str) -> str:
    return s7.slugify(character_id) + ".html"


def write_character_pages(pl: pd.DataFrame, t: pd.DataFrame, names: dict) -> None:
    labels = pd.read_csv(ROOT / "data/cluster_labels__archetype.csv").set_index("cluster")
    df = pd.DataFrame({"cluster": list(names), "topic_label": [f"{k}: {v}" for k, v in names.items()]})
    rows = t.set_index("character_id")
    for r in pl.itertuples():
        src = rows.loc[r.character_id]
        row = pd.Series({
            "cluster": r.cluster, "display_name": r.display_name, "title": PLAY_TITLE,
            "author": "Shakespeare, William", "year": 1603, "Date_Decade": "1600s",
            "genre": "Tragedy", "raw_names": src.raw_names, "n_words": src.n_words,
            "n_chars": src.n_chars, "year_perf": np.nan, "centroid_sim": r.typicality,
            "TCP": QUARTO, "brit_drama_number": np.nan, "speech_text": src.speech_text,
            "plot": "",
        })
        html = s7.render_character_page(row, df, labels)
        link = ""
        if r.folio_part:
            fpage = page_name(r.folio_part)
            if (DOCS / "characters" / fpage).exists():
                fname = r.folio_part.split("::")[1]
                same = "the same group" if r.folio_cluster == r.cluster else (
                    f"group {r.folio_cluster}, {esc(names[r.folio_cluster])}")
                link = (f' The Folio part that answers to this one is <a href="{fpage}">'
                        f'{esc(fname)}</a>, which is in {same}.')
        box = f'<div class="finding"><b>A part placed afterwards.</b> {NOTE}{link}</div>\n\n<h2>Metadata</h2>'
        assert "<h2>Metadata</h2>" in html
        html = html.replace("<h2>Metadata</h2>", box, 1)
        html = html.replace("<th>Typicality</th><td>",
                            "<th>Typicality</th><td>", 1).replace(
            "(cosine to cluster centroid)", "(cosine to the centre of the nearest group)", 1)
        (DOCS / "characters" / page_name(r.character_id)).write_text(html, encoding="utf-8")


def link_folio_pages(pl: pd.DataFrame) -> None:
    for r in pl.itertuples():
        if not r.folio_part:
            continue
        p = DOCS / "characters" / page_name(r.folio_part)
        if not p.exists():
            continue
        html = re.sub(rf"\n?<!--{MARK}-->.*?<!--/{MARK}-->", "", p.read_text(encoding="utf-8"), flags=re.S)
        note = (f'\n<!--{MARK}--><p class="lede" style="font-size:.92rem">This is the part as '
                'printed in the Folio of 1623. The part that answers to it in the quarto of 1603 '
                f'is <a href="{page_name(r.character_id)}">{esc(r.display_name)}</a>, which was '
                f'placed on the site afterwards.</p><!--/{MARK}-->')
        html, n = re.subn(r'(<p class="lede">in <em>.*?</p>)', lambda m: m.group(1) + note, html, count=1, flags=re.S)
        assert n == 1, p
        p.write_text(html, encoding="utf-8")


def write_cluster_sections(pl: pd.DataFrame) -> None:
    for p in sorted(DOCS.glob("cluster_[0-9][0-9].html")):
        k = int(p.stem.split("_")[1])
        html = re.sub(rf"<!--{MARK}-->.*?<!--/{MARK}-->\n*", "", p.read_text(encoding="utf-8"), flags=re.S)
        sub = pl[pl.cluster == k].sort_values("typicality", ascending=False)
        if len(sub):
            items = "".join(
                f'<li><a href="characters/{page_name(r.character_id)}">{esc(r.display_name)}</a>'
                f' <span class="muted">· {r.n_words:,} words · typicality {r.typicality:.2f}</span></li>'
                for r in sub.itertuples())
            n = len(sub)
            sec = (f'<!--{MARK}--><h2 id="quarto-1603">Placed afterwards: the quarto of Hamlet (1603)</h2>\n'
                   f'<p class="lede" style="font-size:.92rem">{n} part{"s" if n > 1 else ""} of the quarto of '
                   f'<i>Hamlet</i> printed in 1603 {"are" if n > 1 else "is"} nearest to the centre of this '
                   'group. The group was formed from one text of each play, and for <i>Hamlet</i> that is '
                   'the Folio text. The quarto parts are not counted among the members above. See '
                   '<a href="methods.html#quarto-1603">Methods</a>.</p>\n'
                   f'<ul>{items}</ul><!--/{MARK}-->\n\n')
            anchor = "<h2>Representative speech excerpts</h2>"
            assert anchor in html, p
            html = html.replace(anchor, sec + anchor, 1)
        p.write_text(html, encoding="utf-8")


def write_methods(pl: pd.DataFrame) -> None:
    p = DOCS / "methods.html"
    html = re.sub(rf"\n?<!--{MARK}-->.*?<!--/{MARK}-->", "", p.read_text(encoding="utf-8"), flags=re.S)
    sec = s7.quarto_1603_note(len(pl))
    anchor = "clustered characters shown here.</p>"
    assert anchor in html
    p.write_text(html.replace(anchor, anchor + "\n" + sec, 1), encoding="utf-8")


def write_rq06() -> None:
    p = DOCS / "case-studies/rq06-landmark-origins.html"
    html = p.read_text(encoding="utf-8")
    html = re.sub(re.escape(hq.START) + r".*?" + re.escape(hq.END) + r"\n*", "", html, flags=re.S)
    html = re.sub(re.escape(hq.SRC_START) + r".*?" + re.escape(hq.SRC_END) + r"\n*", "", html, flags=re.S)
    a = "<h3>Tamburlaine and Goffe's Selimus</h3>"
    b = "Robert A. Logan, <i>Shakespeare's Marlowe</i> (2007).</li>\n"
    assert html.count(a) == 1 and html.count(b) == 1
    html = html.replace(a, hq.section() + a, 1).replace(b, b + hq.sources_item(), 1)
    p.write_text(html, encoding="utf-8")


def main() -> None:
    pl, t = place()
    names = {int(k): v["name"] for k, v in json.load(
        open(ROOT / "data/cluster_names__archetype.json"))["clusters"].items()}
    pl.insert(4, "cluster_name", pl.cluster.map(names))
    pl.to_csv(ROOT / "data/hamlet_quarto_placement.csv", index=False)
    write_map(pl, names)
    write_character_pages(pl, t, names)
    link_folio_pages(pl)
    write_cluster_sections(pl)
    write_methods(pl)
    write_rq06()
    print(pl[["display_name", "n_words", "cluster", "cluster_name", "typicality",
              "folio_part", "folio_cluster"]].to_string(index=False))
    print(f"placed {len(pl)} parts of {QUARTO}")


if __name__ == "__main__":
    main()
