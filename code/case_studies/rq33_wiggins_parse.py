"""Counts of surviving and lost plays from Wiggins's catalogue, for case study RQ33.

Reads the nine PDF volumes of Martin Wiggins, British Drama 1533-1642: A
Catalogue, volumes I to IX (1533 to 1636), and writes two files of counts:

  rq33_catalogue_counts.csv   by year: entries of a playing company (c), of
                              another named production (o) and with no
                              production read (n), by status
  rq33_catalogue_tables.csv   by volume: kind of first production (table B),
                              company (table C) and genre class (table D)

Status: T = the entry's first field is headed TEXT (a text survives, in whole
or part), E = EVIDENCE (the play is lost and known from records), P =
EVIDENCE/TEXT, "?" (U in the tables) = the heading could not be read.

The volumes are not in the repository (they are in copyright). The program
needs the PDF files with their text layer and the command pdftotext (poppler;
the counts were made with version 22.02.0). Only counts are published. The
text layer is poor in places, and the number of an entry is not always read
correctly in volumes I, II and VIII, so no statement about a single entry
should be drawn from the working files.

Steps
  1. pdftotext -bbox gives every word with its place on the page. Words are
     put into a running head and two columns (the gutter is the vertical line
     near the middle that the fewest words cross) and grouped into lines.
  2. A line is a field heading if it is short, mostly capitals and within one
     or two letters of a heading the catalogue uses (TEXT, EVIDENCE, GENRE,
     DATE, ORIGINAL PRODUCTION and so on). Every heading TEXT, EVIDENCE or
     EVIDENCE/TEXT opens an entry.
  3. Entry numbers. The number printed above a heading is read where it can
     be (titles of lost plays are printed white on black and are often not in
     the text layer). The headings of a volume are then given consecutive
     numbers by the path of least cost through the numbers read on the page
     and in the running heads; gaps are allowed and cost more.
  4. An entry whose heading was not read: the text between its neighbours is
     cut at the headings REFERENCES (or GENRE, DATE, TITLE, ROLES, PLOT). If
     the pieces match the missing numbers, the status of each is read from
     its text: an entry with a surviving text has lines such as "Speech
     Prefixes" or a count of lines. If not, the entries are left unread.
  5. Year: the entry's "Best Guess", else its plain date; an entry with
     limits only, or with a year that breaks the order of the catalogue,
     takes the year of the entries before it.
  6. Kind of first production: from the first 48 characters of the field
     ORIGINAL PRODUCTION. Company and genre class: see company() and
     genre_class() below.

Known limits (case study RQ33 reports a check of 50 entries): the kind of
production is not read for about one named production in three, and some
colleges, towns and companies are put under "other". The counts for playing
companies are therefore too low by an unknown amount. The status agreed with
the heading on the page for all 50.

An entry without the field ORIGINAL PRODUCTION is counted under "none read"
even when another field names a company. With --notes the program counts, by
volume, the entries without that field whose EVIDENCE or EARLY STAGE HISTORY
names Henslowe.

Usage
  python code/case_studies/rq33_wiggins_parse.py <folder with the PDFs> <work folder>
  python code/case_studies/rq33_wiggins_parse.py <folder with the PDFs> <work folder> --sample --notes

The work folder receives v1.bbox.html to v9.bbox.html, a cache of the lines,
entries.json and the two csv files. The program prints the checksum of each
csv file and says whether it equals the one recorded here. With --sample it
also prints the 50 entries drawn for the check (seed 2026) with what was
read for each.
"""
from __future__ import annotations

import collections
import hashlib
import html
import json
import pickle
import random
import re
import subprocess
import sys
from pathlib import Path

COUNTS_SHA256 = "2cc245c979fe72e40f8a8067d6a4f14fbf2a0ed6cbdebc021683ab46bcbf1e2c"
TABLES_SHA256 = "e27c6fc4ec48ab3a9b4ace21d66e0a84c4fd1ceb1d511636594794a3629db879"

ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9}
# first and last entry number of each volume, and its years
START = {1: 1, 2: 441, 3: 840, 4: 1096, 5: 1380, 6: 1590, 7: 1812, 8: 2079, 9: 2353}
END = {1: 440, 2: 839, 3: 1095, 4: 1379, 5: 1589, 6: 1811, 7: 2078, 8: 2352, 9: 2560}
RNG = {1: (1533, 1566), 2: (1567, 1589), 3: (1590, 1597), 4: (1598, 1602), 5: (1603, 1608),
       6: (1609, 1616), 7: (1617, 1623), 8: (1624, 1631), 9: (1632, 1636)}


# ---------------------------------------------------------------- 1. words to lines
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)


def volumes(folder):
    """volume number -> PDF, from the file names ('... British Drama 1590-1597 III.pdf')"""
    out = {}
    for p in sorted(Path(folder).glob("*.pdf")):
        m = re.search(r"\s([IVX]+)\.pdf$", p.name)
        if m and m.group(1) in ROMAN:
            out[ROMAN[m.group(1)]] = p
    missing = sorted(set(range(1, 10)) - set(out))
    if missing:
        raise SystemExit(f"volumes not found in {folder}: {missing}")
    return out


def bbox(vol, pdf, work):
    out = Path(work) / f"v{vol}.bbox.html"
    if not out.exists():
        part = Path(work) / f"v{vol}.bbox.part"       # renamed when complete, so that a stopped run leaves no half file
        subprocess.run(["pdftotext", "-bbox", str(pdf), str(part)], check=True, stderr=subprocess.DEVNULL)
        part.rename(out)
    return out


def gutter(words, W):
    """x between 0.40 W and 0.60 W crossed by the fewest words"""
    best, bx = None, W / 2
    x = 0.40 * W
    while x <= 0.60 * W:
        c = sum(1 for (x0, y0, x1, y1, t) in words if x0 < x < x1)
        score = (c, abs(x - W / 2))
        if best is None or score < best:
            best, bx = score, x
        x += 2
    return bx


def group_lines(ws):
    ws = sorted(ws, key=lambda w: (w[1], w[0]))
    out = []
    for w in ws:
        yc = (w[1] + w[3]) / 2
        if out and abs(out[-1]["yc"] - yc) <= 3.2:
            out[-1]["ws"].append(w)
            n = len(out[-1]["ws"])
            out[-1]["yc"] += (yc - out[-1]["yc"]) / n
        else:
            out.append({"yc": yc, "ws": [w]})
    res = []
    for L in out:
        L["ws"].sort(key=lambda w: w[0])
        res.append({"y": round(L["yc"], 1), "h": round(max(w[3] - w[1] for w in L["ws"]), 2),
                    "x": round(L["ws"][0][0], 1), "text": " ".join(w[4] for w in L["ws"])})
    return res


def lines(vol, work):
    """list of dicts: page (PDF page from 1), col ('H' running head, 'L', 'R'), y, h, x, text"""
    pk = Path(work) / f"v{vol}.lines.pkl"
    if pk.exists():
        return pickle.load(open(pk, "rb"))
    s = open(Path(work) / f"v{vol}.bbox.html", encoding="utf-8", errors="replace").read()
    out = []
    for pi, (W, H, body) in enumerate(PAGE.findall(s), 1):
        W, H = float(W), float(H)
        words = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WORD.findall(body)]
        if not words:
            continue
        top = min(w[1] for w in words)
        head = [w for w in words if w[1] < top + 6 and w[1] < 0.09 * H]
        rest = [w for w in words if w not in head]
        g = gutter(rest, W) if rest else W / 2
        for L in group_lines(head):
            out.append(dict(page=pi, col="H", **L))
        for col, sel in (("L", [w for w in rest if (w[0] + w[2]) / 2 < g]),
                         ("R", [w for w in rest if (w[0] + w[2]) / 2 >= g])):
            for L in group_lines(sel):
                out.append(dict(page=pi, col=col, **L))
    part = Path(work) / f"v{vol}.lines.part"
    with open(part, "wb") as fh:
        pickle.dump(out, fh)
    part.rename(pk)
    return out


# ---------------------------------------------------------------- 2. headings and entries
DIG = str.maketrans({"l": "1", "I": "1", "i": "1", "O": "0", "o": "0", "S": "5", "s": "5", "B": "8",
                     "Z": "2", "z": "2", "g": "9"})
FIELDS = ["TEXT", "EVIDENCE", "GENRE", "TITLE", "AUTHOR", "AUTHORS", "DATE", "ORIGINAL PRODUCTION", "PLOT",
          "SCENE DESIGNATION", "ROLES", "OTHER CHARACTERS", "SETTING", "SOURCES", "LANGUAGE", "FORM", "STAGING",
          "MUSIC AND SOUND", "MUSIC", "PROPS", "COSTUMES AND MAKE-UP", "COSTUMES", "EARLY STAGE HISTORY",
          "EARLY TEXTUAL HISTORY", "EDITIONS", "REFERENCES", "PRODUCTION EXPENSES", "PRODUCTION FINANCE"]
FSET = {re.sub(r"[^A-Z]", "", f): f for f in FIELDS}


def lev(a, b):
    """edit distance; 9 if the lengths differ by more than 2"""
    if abs(len(a) - len(b)) > 2:
        return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def field_of(text):
    """the field heading a line is, or None"""
    raw = text.strip()
    if len(raw) > 26 or len(raw) < 3:
        return None
    letters = re.sub(r"[^A-Za-z]", "", raw)
    if len(letters) < 4 and letters.upper() not in ("TEXT", "PLOT", "DATE", "FORM"):
        return None
    up = sum(1 for c in letters if c.isupper())
    if up < 0.7 * len(letters):
        return None
    k = letters.upper()
    if k in ("EVIDENCETEXT", "TEXTEVIDENCE"):
        return "EVIDENCE/TEXT"
    if k in FSET:
        return FSET[k]
    best = None
    for f in FSET:
        d = lev(k, f)
        lim = 1 if len(f) <= 6 else 2
        if d <= lim and (best is None or d < best[0]):
            best = (d, FSET[f])
    return best[1] if best else None


def head_info(text):
    """(entry number, year) from a running head; either may be None"""
    t = text
    yr = None
    num = None
    # entry number: 1 to 4 digits followed by a period, not the year
    for m2 in re.finditer(r"(?<![\d.])([\dliIOoSs]{1,4})\s*[.,]\s*(?=[A-Z\d\[(\'\"‘“]|$)", t):
        cand = m2.group(1).translate(DIG)
        if cand.isdigit():
            num = int(cand)
            break
    yrs = [int(x) for x in re.findall(r"\b(1[5-6]\d\d)\b", t)]
    if yrs:
        # the year stands at the start or the end of the head
        yr = yrs[0] if re.match(r"^\W*1[5-6]\d\d\b", t) else yrs[-1]
        if num == yr:
            num = None
    return num, yr


def parse(vol, work):
    """body lines, running heads, year of each page, and the entry headings of a volume"""
    L = lines(vol, work)
    body = [l for l in L if l["col"] in "LR"]
    heads = [l for l in L if l["col"] == "H"]
    page_year = {}
    for h in heads:
        n, y = head_info(h["text"])
        if y:
            page_year.setdefault(h["page"], y)
    ent = []
    for i, l in enumerate(body):
        f = field_of(l["text"])
        if f in ("TEXT", "EVIDENCE", "EVIDENCE/TEXT"):
            # look back for the line with the entry's number and title
            num = None
            for j in range(i - 1, max(i - 7, -1), -1):
                tj = body[j]["text"].strip()
                m = re.match(r"^\W{0,2}([\dliIOoSs]{1,4})\s*[.,]\s*(\S.*)?$", tj)
                if m and m.group(1).translate(DIG).isdigit() and re.search(r"\d", m.group(1)) \
                        and (m.group(2) is None or re.match(r"^(\d\s+)?[A-Z\[('\"‘“]", m.group(2))):
                    num = int(m.group(1).translate(DIG))
                    break
                if field_of(tj):
                    break
            ent.append(dict(i=i, num=num, status=f, page=l["page"]))
    page_head = {}
    for h in heads:
        n_, y_ = head_info(h["text"])
        if n_ and re.search(r"\d{2}", h["text"]):
            page_head.setdefault(h["page"], n_)
    for e in ent:
        e["head_num"] = page_head.get(e["page"])
    # position of the heading among the headings of its page
    bypage = collections.defaultdict(list)
    for k, e in enumerate(ent):
        bypage[e["page"]].append(k)
    for p, ks in bypage.items():
        for k in ks:
            ent[k]["first_on_page"] = (k == ks[0])
            ent[k]["last_on_page"] = (k == ks[-1])
    return body, heads, page_year, ent


# ---------------------------------------------------------------- 3. entry numbers
def find_parity(heads_text):
    """the parity of the PDF pages that are right-hand pages (the page number ends their running head)"""
    c = collections.Counter()
    for page, text in heads_text:
        t = text.strip()
        if re.search(r"\d{2,3}\s*$", t) and not re.match(r"^\d{1,3}\s*[I|l]", t):
            c[page % 2] += 1
        elif re.match(r"^\d{1,3}\s*[I|l]\s", t):
            c[1 - page % 2] += 1
    return c.most_common(1)[0][0] if c else 1


def align(vol, ent, parity_right):
    """Offsets o such that heading k of the volume is entry k + o: the path of least cost."""
    base = START[vol]
    n = len(ent)
    width = (END[vol] - START[vol] + 1) - n + 12      # the most headings that can be missing, plus room
    width = max(width, 12)
    states = list(range(base - 3, base + width + 1))
    INF = 1e9
    cost = [0.0 if s == base else 1.5 * abs(s - base) for s in states]
    back = []
    for k in range(n):
        r = ent[k]["num"]
        emit = [0.0 if (r is None or r - k == s) else 1.0 for s in states]
        h = ent[k].get("head_num")
        if h is not None and START[vol] <= h <= END[vol]:
            pg = ent[k]["page"]
            if pg % 2 == parity_right and ent[k].get("last_on_page"):        # right page: the head names the last entry
                emit = [e_ + (0.0 if k + s == h else 0.8) for e_, s in zip(emit, states)]
            elif pg % 2 != parity_right and ent[k].get("first_on_page"):     # left page: the entry at the top
                emit = [e_ + (0.0 if k + s in (h, h + 1) else 0.8) for e_, s in zip(emit, states)]
        if k == 0:
            cost = [c + e for c, e in zip(cost, emit)]
            back.append([None] * len(states))
            continue
        new, bk = [], []
        for si, s in enumerate(states):
            best, arg = INF, None
            for d in range(-2, 9):                    # s = previous + d
                pi = si - d
                if 0 <= pi < len(states):
                    step = 0.0 if d == 0 else (1.5 * d if d > 0 else 2.5 * -d)
                    c = cost[pi] + step
                    if c < best:
                        best, arg = c, pi
            new.append(best + emit[si])
            bk.append(arg)
        cost = new
        back.append(bk)
    si = min(range(len(states)), key=lambda i: cost[i])
    offs = [None] * n
    for k in range(n - 1, -1, -1):
        offs[k] = states[si]
        if back[k][si] is not None:
            si = back[k][si]
    return offs


def fields_between(body, i0, i1):
    """field -> text, for the lines body[i0:i1]"""
    out, cur = collections.OrderedDict(), None
    for l in body[i0:i1]:
        f = field_of(l["text"])
        if f:
            cur = f
            out.setdefault(cur, [])
        elif cur:
            out[cur].append(l["text"])
    return {k: " ".join(v) for k, v in out.items()}


# ---------------------------------------------------------------- 4 to 6. one row for each entry
FEAT = re.compile(r"s\.\s*p\.\s*s|s\.\s*d\.\s*s\b|Speech\s+Prefixes|Lines\s*\(Spoken\)|Lines\s*\(Written\)", re.I)
DIGFIX = str.maketrans({"l": "1", "I": "1", "i": "1", "O": "0", "o": "0", "s": "5", "S": "5"})


def year_from_date(text, lo, hi):
    """Best Guess year, else the single year of a plain date; None if only limits are given."""
    if not text:
        return None, ""
    t = text[:160]

    def years(s):
        s2 = re.sub(r"(?<=[\dlIiOosS])\s(?=[\dlIiOosS]{1,3}\b)", "", s)
        out = []
        for m in re.finditer(r"(?<![\w.])([1lIi2][\dlIiOosS]{3})(?![\w])", s2):
            v = m.group(1).translate(DIGFIX)
            if v.isdigit():
                y = int(v)
                if y >= 2000:
                    y -= 1000          # '2606' for 1606
                if lo - 40 <= y <= hi + 10:
                    out.append(y)
        return out

    m = re.search(r"B[ec]st\s*Gu[ec]ss\s*[:;.]?\s*(.{0,24})", t, re.I)
    if m:
        ys = years(m.group(1))
        if ys:
            return ys[0], "best guess"
    if re.search(r"L[il1]m[il1]t", t, re.I):
        return None, "limits only"
    ys = years(t[:60])
    if ys:
        return ys[0], "date"
    return None, ""


def klass(prod):
    """kind of first production, from the start of the field ORIGINAL PRODUCTION"""
    p = (prod or "").strip()
    if not p:
        return ""
    h = p[:48]
    if re.search(r"College|University|School(?!master)|\bInn\b|Inns of|Inner Temple|Middle Temple|Gray'?s|Lincoln'?s", h):
        return "academic"
    if re.search(r"Children of|\bBoys\b|Paul'?\s*s Boys|Children\b", h):
        return "boys"
    if re.search(r"(Drapers|Grocers|Merchant|Fishmongers|Goldsmiths|Skinners|Haberdashers|Ironmongers|Clothworkers|Mercers|Salters|Vintners)", h):
        return "civic"
    if re.search(r"'\s*s?\s*M[ec][no]\b|\bM[ec]n\b|\bPlayers\b|Revels Company|\bCompany\b", h):
        return "men"
    if re.search(r"Court\b|Palace|Whitehall|Royal", h):
        return "court"
    if re.search(r"London|City|Lord Mayor|Mayor|Guild|[Tt]own|parish", h):
        return "civic"
    if re.search(r"household|House\b|Castle|family", h):
        return "household"
    return "other"


def build(work, show=print):
    """rows (one for each entry number 1 to 2,560) and the set of numbers read on the page"""
    rows, read = {}, set()
    for vol in range(1, 10):
        body, heads, page_year, ent = parse(vol, work)
        parity = find_parity([(h["page"], h["text"]) for h in heads])
        offs = align(vol, ent, parity)
        lo_n, hi_n = START[vol], END[vol]
        byn = {}
        for k, (e, o) in enumerate(zip(ent, offs)):
            n = k + o
            if e["num"] == n:
                read.add(n)
            if n in byn or n < lo_n or n > hi_n:      # a second heading for one number: the first is kept
                continue
            byn[n] = (k, e)
        for n in sorted(byn):
            k, e = byn[n]
            i1 = ent[k + 1]["i"] - 3 if k + 1 < len(ent) else len(body)
            f = fields_between(body, e["i"], max(i1, e["i"] + 1))
            rows[n] = dict(n=n, vol=vol, page=e["page"],
                           status={"TEXT": "T", "EVIDENCE": "E", "EVIDENCE/TEXT": "P"}[e["status"]], src="heading",
                           date=f.get("DATE", ""), prod=f.get("ORIGINAL PRODUCTION", ""), genre=f.get("GENRE", ""))
        # entries whose heading was not read
        missing = sorted(set(range(lo_n, hi_n + 1)) - set(byn))
        runs = []
        for n in missing:
            if runs and runs[-1][-1] == n - 1:
                runs[-1].append(n)
            else:
                runs.append([n])
        for r in runs:
            a, b = r[0] - 1, r[-1] + 1
            i0 = byn[a][1]["i"] + 1 if a in byn else None
            i1 = byn[b][1]["i"] - 3 if b in byn else len(body)
            if i0 is None:
                i0 = max(0, i1 - 500)
            refs = [i for i in range(i0, i1) if field_of(body[i]["text"]) == "REFERENCES"]
            cuts = refs[:] if a in byn else [i0] + refs
            segs = []
            if len(cuts) >= len(r) + 1:
                for j in range(len(r)):
                    segs.append((cuts[j] + 1, cuts[j + 1]))
            elif len(cuts) == len(r):
                for j in range(len(r)):
                    segs.append((cuts[j] + 1, cuts[j + 1] if j + 1 < len(cuts) else i1))
            if len(segs) != len(r) and a in byn:
                # second way: every entry has the headings GENRE, DATE and TITLE near its start
                for fld in ("GENRE", "DATE", "TITLE", "ROLES", "PLOT"):
                    hs = [i for i in range(i0, i1) if field_of(body[i]["text"]) == fld]
                    if len(hs) == len(r) + 1:
                        segs = [(hs[j + 1] - 1, hs[j + 2] - 1 if j + 2 < len(hs) else i1) for j in range(len(r))]
                        break
            ok = len(segs) == len(r)
            for j, n in enumerate(r):
                if ok:
                    s0, s1 = segs[j]
                    f = fields_between(body, s0, s1)
                    txt = " ".join(x["text"] for x in body[s0:s1])
                    rows[n] = dict(n=n, vol=vol, page=body[min(s0, len(body) - 1)]["page"],
                                   status="T" if FEAT.search(txt) else "E", src="rule", date=f.get("DATE", ""),
                                   prod=f.get("ORIGINAL PRODUCTION", ""), genre=f.get("GENRE", ""))
                else:
                    rows[n] = dict(n=n, vol=vol, page=body[min(i0, len(body) - 1)]["page"], status="?",
                                   src="unresolved", date="", prod="", genre="")
            if not ok:
                show(f"  volume {vol}, entries {r[0]} to {r[-1]}: {len(segs)} pieces for {len(r)} entries, left unread")
    return [rows[n] for n in sorted(rows)], read


def final(rows, read):
    out = []
    for r in rows:
        lo, hi = RNG[r["vol"]]
        y, how = year_from_date(r["date"], lo, hi)
        if y is not None and not (lo <= y <= hi):
            y, how = None, "outside the volume's years"
        g = re.split(r"Contemp|Cont[ce]m|\(", r["genre"] or "")[0].strip().lower()
        g = re.sub(r"[^a-z? \-]", "", g)[:28].strip()
        out.append(dict(n_est=r["n"], n_read=int(r["n"] in read), vol=r["vol"], page=r["page"], status=r["status"],
                        src=r["src"], year=y, year_src=how, cls=klass(r["prod"]), genre=g, prod=(r["prod"] or "")[:60]))
    # The catalogue is in order of time. A year that is missing, or that is earlier than the middle
    # one of the five years read before it or later than the middle one of the five read after
    # it, is replaced by the last accepted year before it (inside the volume).
    for vol in range(1, 10):
        v = [o for o in out if o["vol"] == vol]
        known = [(i, o["year"]) for i, o in enumerate(v) if o["year"] is not None]
        good = {}
        for j, (i, y) in enumerate(known):
            prev = [yy for _, yy in known[max(0, j - 5):j]]
            nxt = [yy for _, yy in known[j + 1:j + 6]]
            okp = (not prev) or y >= sorted(prev)[len(prev) // 2]
            okn = (not nxt) or y <= sorted(nxt)[len(nxt) // 2]
            if okp and okn:
                good[i] = y
        last = RNG[vol][0]
        for i, o in enumerate(v):
            if i in good:
                last = good[i]
                o["year"] = good[i]
            else:
                o["year_src"] = "from the entries before it" if o["year"] is None \
                    else "reading rejected; from the entries before it"
                o["year"] = last
    return out


# ---------------------------------------------------------------- the two files of counts
def counts_csv(ent):
    c = collections.defaultdict(collections.Counter)
    for e in ent:
        g = "c" if e["cls"] in ("men", "boys") else ("n" if e["cls"] == "" else "o")
        c[e["year"]][g + e["status"]] += 1
    cols = [g + s for g in "con" for s in "TEP?"]
    return "year," + ",".join(cols) + "\n" + "".join(
        f"{y}," + ",".join(str(c[y][k]) for k in cols) + "\n" for y in range(1533, 1637))


COMPANIES = [
    ("Admiral's Men", r"adm[a-z]{0,2}ral|atlmiral"),
    ("Palsgrave's Men", r"palsgrave"),
    ("Prince Charles's Men", r"princech"),
    ("Prince's Men", r"^princesme"),
    ("Chamberlain's Men", r"chamber|chambed"),
    ("Children of the King's Revels", r"childrenofthekingsrevels"),
    ("King's Revels Company", r"kingsrevels"),
    ("Revels Company", r"^revelscompany"),
    ("King's Men", r"k[a-z]{0,3}ngsme|^kings$|kirilfsmen"),
    ("Queen Henrietta's Men", r"queenhe|quee?nh[a-z]{1,3}ri"),
    ("Queen Anne's Men", r"queenanne"),
    ("Worcester's Men", r"worcester"),
    ("Lady Elizabeth's Men", r"ladyelizabeth"),
    ("Children of the Queen's Revels", r"queensrevels|whitefriars"),
    ("Children of the Chapel", r"chapel"),
    ("Children of Paul's", r"pauls"),
    ("Queen's Men", r"^queensme"),
    ("Strange's Men", r"strange"),
    ("Sussex's Men", r"sussex"),
    ("Leicester's Men", r"leicester"),
    ("Pembroke's Men", r"pembroke"),
    ("Warwick's Men", r"warwick|wanvick"),
    ("Derby's Men", r"derby"),
]


def company(prod):
    """the company named in the first 48 characters of ORIGINAL PRODUCTION (letters only, lower case);
    the patterns allow for the misreadings found in the text layer"""
    h = re.sub(r"[^a-z]", "", (prod or "")[:48].lower())
    for name, pat in COMPANIES:
        if re.search(pat, h):
            return name
    return "another company"


GENRE_WORDS = (r"romance|roinarice|legend|moral|mor-al|pastoral|biblical|anthology|jig|masque|entertainment|myth|"
               r"pageant|ageant|induction|satire|adventure|allegor|play")


def genre_class(g):
    s = re.sub(r"[^a-z]", "", (g or "").lower())
    if not s:
        return "none"
    hits = []
    for name, pat in (("other", r"tra[a-z]{1,3}comed|agicomed"), ("comedy", r"com[a-z]{0,2}d|corned|cotnecly"),
                      ("tragedy", r"traged"), ("history", r"histo[rt]y")):
        m = re.search(pat, s)
        if m:
            hits.append((m.start(), name))
    if hits:
        # 'tragicomedy' also contains 'comed': the earlier start wins
        return sorted(hits)[0][1]
    return "other" if re.search(GENRE_WORDS, (g or "").lower()) else "none"


KIND = {"men": "men's company", "boys": "boys' company", "court": "court", "civic": "civic", "academic": "academic",
        "household": "household", "other": "other", "": "none read"}


def tables_csv(ent):
    rows = collections.defaultdict(collections.Counter)
    for e in ent:
        st = {"T": "T", "E": "E", "P": "P", "?": "U"}[e["status"]]
        rows[("B", e["vol"], KIND[e["cls"]])][st] += 1
        if e["cls"] in ("men", "boys"):
            rows[("C", e["vol"], company(e["prod"]))][st] += 1
            rows[("D", e["vol"], genre_class(e["genre"]))][st] += 1
    out = ["table,period,group,T,E,P,U"]
    for k in sorted(rows):
        c = rows[k]
        out.append(f"{k[0]},{k[1]},{k[2]},{c['T']},{c['E']},{c['P']},{c['U']}")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- the check of 50 entries
def sample(ent, work, seed=2026, n=50):
    """prints the entries drawn for the check of case study RQ33 with what the program read"""
    idx = sorted(random.Random(seed).sample(range(len(ent)), n))
    cache = {}
    for s, k in enumerate(idx, 1):
        e = ent[k]
        if e["vol"] not in cache:
            body = [l for l in lines(e["vol"], work) if l["col"] in "LR"]
            hd = [i for i, l in enumerate(body) if field_of(l["text"]) in ("TEXT", "EVIDENCE", "EVIDENCE/TEXT")]
            cache[e["vol"]] = (body, hd)
        body, hd = cache[e["vol"]]
        print(f"=== sample {s} | entry {e['n_est']} (number read: {'yes' if e['n_read'] else 'no'}) volume {e['vol']} "
              f"PDF page {e['page']} | status {e['status']} ({e['src']}) year {e['year']} ({e['year_src']}) "
              f"kind '{e['cls']}' genre '{e['genre']}' production '{e['prod'][:40]}'")
        on = [i for i in hd if body[i]["page"] == e["page"]]
        if not on:
            on = [i for i in hd if body[i]["page"] < e["page"]][-1:] + [i for i in hd if body[i]["page"] > e["page"]][:1]
            print("   (no heading read on this page; the nearest before and after)")
        for i in on:
            j = hd.index(i)
            i1 = hd[j + 1] - 3 if j + 1 < len(hd) else len(body)
            f = fields_between(body, i, max(i1, i + 1))
            title = " / ".join(body[x]["text"][:60] for x in range(max(0, i - 2), i))
            print(f"   p{body[i]['page']}{body[i]['col']} [{title}] {body[i]['text']} | DATE: {f.get('DATE', '')[:70]} | "
                  f"PROD: {f.get('ORIGINAL PRODUCTION', '')[:60]} | GENRE: {f.get('GENRE', '')[:30]}")


def notes(work):
    """by volume: entries with and without the field ORIGINAL PRODUCTION, and how many of those without
    it name Henslowe in EVIDENCE or EARLY STAGE HISTORY (entries whose heading was read)"""
    print("volume: status, entries with the field ORIGINAL PRODUCTION, without it, without it and naming Henslowe")
    for vol in range(1, 10):
        body, heads, page_year, ent = parse(vol, work)
        offs = align(vol, ent, find_parity([(h["page"], h["text"]) for h in heads]))
        seen, c = set(), collections.Counter()
        for k, (e, o) in enumerate(zip(ent, offs)):
            n = k + o
            if n in seen or n < START[vol] or n > END[vol]:
                continue
            seen.add(n)
            i1 = ent[k + 1]["i"] - 3 if k + 1 < len(ent) else len(body)
            f = fields_between(body, e["i"], max(i1, e["i"] + 1))
            st = {"TEXT": "T", "EVIDENCE": "E", "EVIDENCE/TEXT": "P"}[e["status"]]
            hens = bool(re.search(r"Hens[il1]owe", f.get("EVIDENCE", "") + " " + f.get("EARLY STAGE HISTORY", "")))
            c[(st, "with")] += "ORIGINAL PRODUCTION" in f
            c[(st, "without")] += "ORIGINAL PRODUCTION" not in f
            c[(st, "henslowe")] += ("ORIGINAL PRODUCTION" not in f) and hens
        print(f"  {vol}: " + "; ".join(f"{st} {c[(st, 'with')]}, {c[(st, 'without')]}, {c[(st, 'henslowe')]}" for st in "TEP"))


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        raise SystemExit(__doc__)
    folder, work = Path(args[0]), Path(args[1])
    work.mkdir(parents=True, exist_ok=True)
    for vol, pdf in sorted(volumes(folder).items()):
        bbox(vol, pdf, work)
    rows, read = build(work)
    ent = final(rows, read)
    json.dump(ent, open(work / "entries.json", "w"))
    st = collections.Counter(e["status"] for e in ent)
    print(f"{len(ent)} entries: text survives {st['T']}, lost {st['E']}, part {st['P']}, not read {st['?']}; "
          f"number read on the page for {sum(e['n_read'] for e in ent)}")
    ok = True
    for name, text, want in (("rq33_catalogue_counts.csv", counts_csv(ent), COUNTS_SHA256),
                             ("rq33_catalogue_tables.csv", tables_csv(ent), TABLES_SHA256)):
        (work / name).write_text(text, encoding="utf-8")
        got = hashlib.sha256(text.encode()).hexdigest()
        ok = ok and got == want
        print(f"{name}: sha256 {got} ({'as recorded' if got == want else 'DIFFERS from the recorded ' + want})")
    if "--sample" in argv:
        sample(ent, work)
    if "--notes" in argv:
        notes(work)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
