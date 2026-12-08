"""The speeches of every text in the order of the play, and the place of every word of a
part's embedded text in that order. Shared by the case studies that need to know where in a
play something is said (strand I, and the studies of verse, of scene endings and of plays by
two authors).

Why this module exists
  Stage 01 (stage_table in 01_build_corpus.py) joins the text of a part speech prefix by speech
  prefix: all the speeches printed under "Ham." come first, then all those under "Hamlet.", and
  so on, in the order of the column raw_names. Inside one prefix the speeches follow the play.
  Across prefixes they do not. Of the 2,867 parts of 1,000 words or more, the stored text of
  301 (10.5%) is in the order of the play. For the site's vector of a part this matters little
  (the vector is a mean over the whole part). For any question about the beginning and the end
  of a part it decides everything, so the text is put back in the order of the play here.

What it does
  1. speeches_of(tcp) reads the TEI file of a text as stage 01 does (the same elements, the
     same joining of white space) but keeps every speech apart, with its place in the play, the
     act and scene it stands in where the file marks them, and the number of its words set as
     verse lines (<l>) and as prose (<p>). The check in all_speeches() joins the speeches of
     every prefix again and compares them with data/character_json_single_plays, which is the
     output of stage 01: all 557 texts agree exactly.
  2. layout(...) pairs the words of a part in three versions: the original spelling (which is
     the speeches of 1., joined), the modern spelling (column speech_text) and the embedded
     text (column speech_text_embedding, after cleaning and masking). The versions say the same
     words in the same order with local differences (a spelling, a masked name, a removed stage
     direction), so they are paired by walking along both and looking a short way ahead where
     they differ. Every word of the embedded text thereby gets the speech it belongs to.
  3. The embedded text in the order of the play is the same words, sorted by the place of
     their speech in the play (words of one speech keep their order). For a part whose stored
     text is already in order it is the stored text, letter for letter.

The module reads data/tcp_drama_single_plays, data/character_json_single_plays,
data/character_table_original.csv and data/character_documents.csv(.gz). It writes nothing to
data/. The parsed speeches are kept in code/case_studies/.cache (not part of the repository).
"""
from __future__ import annotations

import collections
import hashlib
import json
import pickle
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
XML_DIR = DATA / "tcp_drama_single_plays"
JSON_DIR = DATA / "character_json_single_plays"
CACHE = Path(__file__).resolve().parent / ".cache"
VERSION = "playorder-1"

_WS = re.compile(r"\s+")
_DIV = re.compile(r"^div\d*$")


def collapse_ws(text: str) -> str:
    return _WS.sub(" ", text).strip()


# ----------------------------------------------------------------------
# 1. Speeches in the order of the play
# ----------------------------------------------------------------------
def speeches_of(tcp: str) -> list[dict]:
    """The speeches of one text in the order of the file. The rules for what counts as a speech
    and for its text are those of extract_speeches() in 01_build_corpus.py: a speech without a
    <speaker> belongs to the speaker before it, a speech before any speaker is left out, and a
    speech without words is left out."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup((XML_DIR / f"{tcp}.xml").read_text(encoding="utf-8", errors="ignore"),
                         "html.parser")
    acts: dict[int, int] = {}
    scenes: dict[int, int] = {}
    out = []
    current = None
    for sp in soup.find_all("sp"):
        el = sp.find("speaker")
        if el is not None:
            name = collapse_ws(el.get_text(" "))
            if name:
                current = name
        if current is None:
            continue
        body = collapse_ws(" ".join(e.get_text(" ") for e in sp.find_all(["l", "p"])))
        if not body:
            continue
        act = scene = None
        kind = None
        for d in sp.find_parents(_DIV):
            ty = (d.get("type") or "").lower()
            if kind is None:
                kind = ty                                    # the division the speech stands in
            if scene is None and ty in ("scene", "act_and_scene"):
                scene = scenes.setdefault(id(d), len(scenes) + 1)
            if act is None and ty == "act":
                act = acts.setdefault(id(d), len(acts) + 1)
        out.append(dict(
            speaker=current, body=body, n=len(body.split()),
            verse=sum(len(e.get_text(" ").split()) for e in sp.find_all("l")),
            prose=sum(len(e.get_text(" ").split()) for e in sp.find_all("p")),
            act=act, scene=scene, div=kind))
    start = 0
    for k, s in enumerate(out):
        s["k"] = k
        s["start"] = start                                   # words of the play before this speech
        start += s["n"]
    return out


def _stamp(tcps) -> str:
    h = hashlib.sha256(VERSION.encode())
    for t in tcps:
        p = XML_DIR / f"{t}.xml"
        h.update(f"{t}:{p.stat().st_size}".encode())
    return h.hexdigest()[:16]


_SPEECHES: dict = {}


def all_speeches(tcps) -> dict[str, list[dict]]:
    """speeches_of() for every text named, checked against the output of stage 01 and kept in
    the cache folder (reading the 557 files takes about two minutes)."""
    tcps = sorted(set(tcps))
    stamp = _stamp(tcps)
    if stamp in _SPEECHES:
        return _SPEECHES[stamp]
    f = CACHE / f"playorder_speeches_{stamp}.pkl"
    if f.exists():
        res = pickle.load(open(f, "rb"))
    else:
        res = {}
        for t in tcps:
            sps = speeches_of(t)
            by: dict[str, list[str]] = collections.OrderedDict()
            for s in sps:
                by.setdefault(s["speaker"], []).append(s["body"])
            joined = {n: collapse_ws(" ".join(v)) for n, v in by.items()}
            stored = json.loads((JSON_DIR / f"{t}.json").read_text(encoding="utf-8"))["speeches"]
            assert joined == stored, f"{t}: the speeches read here are not those of stage 01"
            res[t] = sps
        CACHE.mkdir(exist_ok=True)
        pickle.dump(res, open(f, "wb"))
    _SPEECHES[stamp] = res
    return res


# ----------------------------------------------------------------------
# 2. Pairing the words of two versions of a text
# ----------------------------------------------------------------------
_LETTERS = re.compile(r"[^a-z]")
_DOUBLE = re.compile(r"(.)\1+")
_PLAIN = re.compile(r"[^a-z0-9]")
LONG_S = chr(0x17F)


def fold(word: str) -> str:
    """A key that an original spelling and its modern spelling usually share."""
    w = word.lower().replace(LONG_S, "s").replace("vv", "w")
    w = _LETTERS.sub("", w)
    w = w.replace("v", "u").replace("j", "i").replace("y", "i")
    w = _DOUBLE.sub(r"\1", w)
    if len(w) > 2 and w.endswith("e"):
        w = w[:-1]
    return w


def plain(word: str) -> str:
    return _PLAIN.sub("", word.lower())


def pairs(a: list[str], b: list[str], reach: int = 40) -> list[tuple[int, int]]:
    """The places where two lists of keys agree, found in one walk along both. Where the keys
    differ, the nearest place ahead (at most `reach` words in either list) where they agree
    again is taken; a place further than six words ahead must be followed by two more agreeing
    keys. The result is monotone and does not depend on anything but the two lists."""
    n, m = len(a), len(b)
    out = []
    i = j = 0
    while i < n and j < m:
        if a[i] == b[j]:
            out.append((i, j))
            i += 1
            j += 1
            continue
        found = None
        for d in range(1, 2 * reach + 1):
            half = d // 2
            for off in range(0, d + 1):                     # the most even split first
                di = half + (off + 1) // 2 * (1 if off % 2 else -1)
                if di < 0 or di > d or di > reach or d - di > reach:
                    continue
                dj = d - di
                ii, jj = i + di, j + dj
                if ii >= n or jj >= m or a[ii] != b[jj]:
                    continue
                need = 1 if d <= 6 else 2
                if all(not (ii + q < n and jj + q < m) or a[ii + q] == b[jj + q]
                       for q in range(1, need + 1)):
                    found = (di, dj)
                    break
            if found:
                break
        if found is None:
            i += 1
            j += 1
        else:
            i += found[0]
            j += found[1]
    return out


def project(pr: list[tuple[int, int]], n: int, m: int) -> np.ndarray:
    """For every place of the second list a place of the first (never going back): the paired
    place where there is one, and a place in proportion between the pairs on either side
    where there is none."""
    if m == 0:
        return np.zeros(0, dtype=np.int64)
    if not pr:
        return np.minimum(np.arange(m) * n // m, n - 1)
    pi = np.array([p[0] for p in pr], dtype=float)
    pj = np.array([p[1] for p in pr], dtype=float)
    xs = np.concatenate([[-1.0], pj, [float(m)]])
    ys = np.concatenate([[-1.0], pi, [float(n)]])
    out = np.interp(np.arange(m), xs, ys)
    out = np.clip(np.floor(out + 1e-9), 0, n - 1).astype(np.int64)
    return np.maximum.accumulate(out)


# ----------------------------------------------------------------------
# 3. The layout of a part
# ----------------------------------------------------------------------
def part_layout(sps: list[dict], raw_names: str, original: str, modern: str, embedded: str) -> dict:
    """Where every word of a part's embedded text stands in the play.

    Returns  speech   for every word of the embedded text (in the stored order), the number k
                      of its speech in the play
             order    the places of the words of the embedded text in the order of the play
             in_order True if the stored text is already in the order of the play
             paired   the share of words paired in the two steps (original with modern,
                      modern with embedded)
    """
    forms = raw_names.split(" | ")
    by: dict[str, list[int]] = collections.defaultdict(list)
    for s in sps:
        by[s["speaker"]].append(s["k"])
    stored = [k for f in forms for k in by[f]]              # the order of the stored text
    assert " ".join(sps[k]["body"] for k in stored) == original, "the part is not the speeches of its prefixes"
    o_speech = np.repeat(np.array(stored, dtype=np.int64), [sps[k]["n"] for k in stored])
    O, M, E = original.split(), modern.split(), embedded.split()
    assert len(O) == len(o_speech)
    p1 = pairs([fold(w) for w in O], [fold(w) for w in M])
    p2 = pairs([plain(w) for w in M], [plain(w) for w in E])
    m_to_o = project(p1, len(O), len(M))
    e_to_m = project(p2, len(M), len(E))
    speech = o_speech[m_to_o[e_to_m]] if len(E) else np.zeros(0, dtype=np.int64)
    order = np.argsort(speech, kind="stable")
    return dict(speech=speech, order=order,
                in_order=bool((order == np.arange(len(order))).all()),
                stored_in_order=all(x < y for x, y in zip(stored, stored[1:])),
                paired=(len(p1) / max(len(M), 1), len(p2) / max(len(E), 1)),
                n_speeches=len(stored))


def runs_of(order: np.ndarray) -> list[tuple[int, int]]:
    """The order of the play as runs of words of the stored text: [(first, last + 1), ...]."""
    if len(order) == 0:
        return []
    cut = np.flatnonzero(np.diff(order) != 1) + 1
    starts = np.concatenate([[0], cut])
    ends = np.concatenate([cut, [len(order)]])
    return [(int(order[s]), int(order[e - 1]) + 1) for s, e in zip(starts, ends)]


def text_from_runs(words: list[str], runs: list[tuple[int, int]]) -> str:
    return " ".join(" ".join(words[a:b]) for a, b in runs)


def checksum(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def read_tables():
    """(documents, original): the columns of the two tables that the layout needs, every cell as
    the text that stands in the file."""
    import pandas as pd
    path = DATA / "character_documents.csv"
    if not path.exists():
        path = DATA / "character_documents.csv.gz"
    docs = pd.read_csv(path, usecols=["character_id", "TCP", "normalized_name", "raw_names",
                                      "speech_text", "speech_text_embedding"],
                       dtype=str, keep_default_na=False)
    orig = pd.read_csv(DATA / "character_table_original.csv", dtype=str, keep_default_na=False,
                       encoding="utf-8-sig", usecols=["TCP", "normalized_name", "speech_text"])
    key = {(r.TCP, r.normalized_name): r.speech_text for r in orig.itertuples()}
    return docs, key


_LAYOUT: dict = {}


def layout_all():
    """part_layout() for every part of the table: {character_id: layout}, with the speeches of
    every text under the key None. Kept in the cache folder."""
    if "all" in _LAYOUT:
        return _LAYOUT["all"]
    docs, key = read_tables()
    sps = all_speeches(docs.TCP.unique())
    stamp = hashlib.sha256((VERSION + _stamp(sorted(docs.TCP.unique()))
                            + checksum("\n".join(docs.speech_text_embedding))).encode()).hexdigest()[:16]
    f = CACHE / f"playorder_layout_{stamp}.pkl"
    if f.exists():
        res = pickle.load(open(f, "rb"))
    else:
        res = {}
        for r in docs.itertuples():
            res[r.character_id] = part_layout(sps[r.TCP], r.raw_names, key[(r.TCP, r.normalized_name)],
                                              r.speech_text, r.speech_text_embedding)
        pickle.dump(res, open(f, "wb"))
    res[None] = sps
    _LAYOUT["all"] = res
    return res


# ----------------------------------------------------------------------
# 4. The order file for the run that embeds pieces of parts
# ----------------------------------------------------------------------
ORDER_FILE = ROOT / "docs" / "case-studies" / "play_order.csv"


def ordered_text(embedded: str, lay: dict) -> str:
    """The embedded text of a part with its words in the order of the play."""
    if lay["in_order"]:
        return embedded
    return text_from_runs(embedded.split(), runs_of(lay["order"]))


def word_place(lay: dict, sps: list[dict]) -> np.ndarray:
    """For every word of the play-ordered text of a part, its place in the play as a number
    from 0 to 1: the middle of its speech, counted in words of the whole text."""
    total = sps[-1]["start"] + sps[-1]["n"]
    mid = np.array([s["start"] + s["n"] / 2 for s in sps]) / total
    return mid[lay["speech"][lay["order"]]]


def read_order_file(path: Path = ORDER_FILE):
    """[(character_id, runs, checksum)] in the order of the table."""
    import csv
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            runs = [tuple(int(x) for x in p.split("-")) for p in r["runs"].split()] if r["runs"] else []
            out.append((r["character_id"], runs, r["checksum"]))
    return out


def main() -> None:
    """Writes docs/case-studies/play_order.csv and checks the numbers given at the top of this
    file. For every part: the runs of words of the stored embedded text in the order of the
    play (empty if the stored text is already in order) and a checksum of the ordered text."""
    import csv
    docs, key = read_tables()
    L = layout_all()
    sps = L[None]
    rows = []
    n_in = n_long = n_long_in = n_runs = 0
    p1, p2 = [], []
    for r in docs.itertuples():
        lay = L[r.character_id]
        runs = [] if lay["in_order"] else runs_of(lay["order"])
        txt = ordered_text(r.speech_text_embedding, lay)
        assert sorted(txt.split()) == sorted(r.speech_text_embedding.split())
        assert lay["in_order"] == lay["stored_in_order"]
        rows.append([r.character_id, len(txt.split()), " ".join(f"{a}-{b}" for a, b in runs), checksum(txt)])
        n_in += lay["in_order"]
        n_runs += len(runs)
        long = len(key[(r.TCP, r.normalized_name)].split()) >= 1000
        n_long += long
        n_long_in += long and lay["in_order"]
        p1.append(lay["paired"][0])
        p2.append(lay["paired"][1])
    n_speeches = sum(len(v) for v in sps.values())
    used = sum(L[c]["n_speeches"] for c in docs.character_id)
    print(f"{len(rows):,} parts in {docs.TCP.nunique()} texts; {n_speeches:,} speeches read, {used:,} of them in a part of the table")
    print(f"stored text in the order of the play: {n_in:,} parts; of the {n_long:,} parts of 1,000 words or more: {n_long_in}")
    print(f"runs to move in the other {len(rows) - n_in:,} parts: {n_runs:,}")
    print(f"words paired: original with modern {np.mean(p1):.3f} (lowest {min(p1):.3f}), "
          f"modern with embedded {np.mean(p2):.3f} (lowest {min(p2):.3f})")
    assert (len(rows), docs.TCP.nunique(), n_in, n_long, n_long_in, n_runs) == (9638, 557, 3566, 2867, 301, 62102)
    assert used == 309406
    with open(ORDER_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["character_id", "words", "runs", "checksum"])
        w.writerows(rows)
    back = read_order_file()
    assert [b[0] for b in back] == docs.character_id.tolist()
    sha = hashlib.sha256(ORDER_FILE.read_bytes()).hexdigest()
    print(f"written {ORDER_FILE.name}: {ORDER_FILE.stat().st_size:,} bytes, sha256 {sha[:16]}")


if __name__ == "__main__":
    main()
