"""Check of the speeches that have no speech prefix. Read-only with respect to data/.

Builds docs/case-studies/speech_prefix_check.csv (one row for each text) and
docs/case-studies/speech_prefix_speeches.csv (one row for each speech concerned). No page.
Nothing in the data, the metadata or the site is changed by this script; it only reports.

Why it exists
  Case study RQ37 looked for the speech in which Mosca praises the parasite (Volpone, 3.1) and
  found it in the part of Corvino. Brainworm's speech on his disguise (Every Man in His
  Humour, 2.4) stands in the part of Kitely. This script follows that up for every text.

How a speech gets its speaker
  Stage 01 (code/01_build_corpus.py, extract_speeches) reads the speech elements of a text
  file in order. A speech with a speech prefix goes to that prefix. A speech without one
  goes to the last prefix read before it. In most texts a speech without a prefix is rare.
  In texts printed in the classical way it is the rule for the first speech of every
  scene: the scene is headed by the names of the persons in it, and the first speech has
  no prefix because the first person named speaks it. The folio texts of Ben Jonson are
  printed so, and so are translations of Terence, Seneca, Guarini and Tasso.

Three things follow, and the script counts each (column "kind")
  given to the last prefix   a speech element without a prefix. Stage 01 gives it to the
                             last prefix read: at the start of a scene, to whoever spoke
                             last in the scene before.
  before the first prefix    a speech element without a prefix that stands before the first
                             prefix of the file. Stage 01 drops it: it is in no part (the
                             first speech of Volpone is one).
  outside a speech element   lines or prose that stand in a division of the file which has
                             speeches, but not inside any speech element. Stage 01 reads
                             speech elements only, so these are in no part. In some files
                             the first speech of a scene is transcribed so (the quarto of
                             The Alchemist, Supposes, the Seneca translations). In masques
                             and entertainments much of it is description, not speech.

Where it stands (column "place")
    opens a division       no speech element stands before it in its division of the file
                           (a scene, an act, a song)
    after a list of names  a speech stands before it in the division, and what stands
                           directly before it is a heading or direction made of names only
                           (a text that prints a list of persons at each new scene but whose
                           file does not divide the acts into scenes: the quarto of
                           Catiline). Counted so only in a text that has three or more of
                           them: a single name that stands alone before a speech can also
                           be the name signed under a letter that has just been read (The
                           Devil's Charter), and then the earlier speaker goes on.
    after another direction  what stands directly before it is another stage direction (an
                           entrance, a song, a letter that is read). Who speaks differs from
                           case to case: the person who enters, the singer, or the earlier
                           speaker, who goes on. Counted, but nothing is said of them.
    after a speech         no heading or direction stands directly before it. Nothing in the
                           file says who speaks.

What the script concludes, and only for the first two places
  stored under another part   kind "given to the last prefix", and the first name of the
                              heading is a part of the text other than the part that
                              received the speech
  in no part                  the two other kinds, and the first name of the heading is a
                              part of the text. For lines outside a speech element this is
                              asked only in a scene, an act or a play that is one division,
                              where such lines are speech; in a masque they may be description.
                              Also a speech of the first kind whose last prefix has no part
                              in the project's table (a servant with one line, "All"): the
                              speech went to that prefix and is in no part of the table.
  Where the first name of the heading fits the part that received the speech, stage 01 was
  right. Where it fits no part, or two parts equally, nothing is concluded; so the counts
  are too low rather than too high.

The heading of a speech
  The headings and stage directions that stand in an unbroken row directly before the speech
  (a page break is passed over). A line that only numbers the act or scene is left out, and
  so is what stands before such a line; a number at the start of a heading is cut off. A
  direction that says only "To them" (or "To him", "To the rest") is left out: in the folio
  texts it stands in the margin beside the list of names. For a speech that opens a
  division the heading is the first of the row whose first name fits a part of the text
  (the list of names comes first, and a note in the margin after it); for a speech inside a
  division it is the last of the row. The first name of a heading: its text up to the first
  comma, semicolon or colon, or up to the first full stop that ends a word of four letters
  or more (a full stop after a shorter piece is taken as the end of an abbreviation, and
  the name is then also read together with the next piece), without a leading "Enter". A
  heading that begins "To them" and goes on with names says who joins the scene, not who
  speaks, and is left unmatched; so is a heading that begins with "The" and names a group
  ("THE SENATE"), and one that begins with a word such as "Song" or "Exeunt".
  A heading is "made of names only" if every word of it begins with a capital letter (apart
  from a few words such as "and", "the", "to them", "solus") and it does not begin with
  Enter, Exit, Exeunt, Manet or Song.

Matching a name to a part
  The first name of a heading is matched to a part of the text by its letters (capitals, W
  for VV, U for V, I for J and Y). The score of a part is the ratio of difflib.SequenceMatcher
  for the whole name, or 0.95 times the highest ratio between the first word of four letters
  or more in the heading and a word of the part's name, whichever is higher. The heading
  names the part with the highest score if that score is 0.6 or more. Equal scores are
  separated by the number of words of the heading that begin a word of the part's name
  ("E. KNO'WELL" is Edward Knowell, not Knowell), then by the ratio for the whole name; if
  they are still equal the heading is left unmatched. A name of three letters or fewer (PUG,
  DOL, COB) must fit exactly.

How far to trust it
  This is a rule of thumb, and the counts are an estimate, not an edition. Three checks:
  (1) The rows of Volpone and of Every Man in His Humour (72 speeches that open a scene:
      70 given to the last prefix, and the first speech of each play) were read one by
      one, the heading beside the first words of the speech: in each the part that the
      rule names is the speaker of that speech in the play. No edition was collated; the
      reading rests on the words of the speeches.
  (2) Every Man Out of His Humour is in the corpus twice: the folio text (A04632.2) prints
      the lists of names, the quarto (A04648) prints a prefix before every speech. main()
      looks up each speech that the folio heading gives to a part in the stored text of
      the quarto and asserts that the quarto has it in the part of the same name.
  (3) Rows of about twenty other texts were read in samples. That reading changed the rule
      three times before the figures were fixed (PROVENANCE_LOG, Entry 023).
  Known ways in which a row can be wrong: where a text prints the title of the play or a
  long direction before the first speech of a division, the part named may not be the
  speaker (the speech is then still stored under a part that does not speak it); a name
  can be matched to a part with a like name ("a Messenger" to "1 Singer").
"""
from __future__ import annotations

import difflib
import importlib.util
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import common as C

OUT = C.OUT_DIR / "speech_prefix_check.csv"
OUT_SPEECHES = C.OUT_DIR / "speech_prefix_speeches.csv"
AGREE = 0.6
MIN_LISTS = 3
KINDS = ("given to the last prefix", "before the first prefix", "outside a speech element")
PLACES = ("opens a division", "after a list of names", "after another direction", "after a speech")
SCENES = ("scene", "act", "act_and_scene", "scene_proper", "play")      # divisions in which lines outside a speech element are speech
COLS = ["text", "kind", "words", "prefix", "received_by", "place", "division", "heading", "heading_names", "same", "begins"]
_MEM: dict = {}

_ORD = ("primus prima secundus secunda tertius tertia quartus quarta quintus quinta sextus sexta septimus septima "
        "octavus octava nonus nona decimus decima ultimus ultima first second third fourth fifth sixth seventh "
        "eighth ninth tenth last").split()
_DIV = "act actus scene sceene scena scaena scoena schaena scen scaen sce sc".split()
_NZ = lambda w: w.lower().replace("ſ", "s").replace("v", "u").replace("j", "i")
_ORD_N, _DIV_N = {_NZ(x) for x in _ORD}, {_NZ(x) for x in _DIV}
_JOIN = re.compile(r"^\W*to\s+(?:them|him|her|the\s+rest)\b", re.I)
_AFTER = re.compile(r"[\s.,]*\bto\s+(?:them|him|her|the\s+rest)\b.*$", re.I)
_ENTER = re.compile(r"^(?:here\s+)?(?:re-?enter(?:s|eth)?|enters?|entreth|entereth|intrat|comm?eth\s+in)\b[\s.,]*", re.I)
_GENERIC = {"song", "songe", "exeunt", "exit", "exiunt", "finis", "first", "second", "third", "entry", "entrie",
            "musicke", "musick", "music", "dance", "sing", "manet", "manent"}
_NOT_NAMES = {"enter", "enters", "reenter", "intrat", "here", "then", "they", "he", "she"} | _GENERIC
_TITLES = {"MRS", "SIR", "CAP", "DON"}
_SMALL = {"and", "the", "to", "them", "him", "her", "rest", "r", "rs", "c", "solus", "sola", "alone", "with", "others"}


def _stage01():
    if "s1" not in _MEM:
        spec = importlib.util.spec_from_file_location("stage01", Path(C.ROOT) / "code" / "01_build_corpus.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _MEM["s1"] = m
    return _MEM["s1"]


def letters(s: str) -> str:
    s = re.sub(r"[^A-Z]", "", str(s).upper())            # the long s becomes S
    return s.replace("VV", "W").replace("V", "U").replace("J", "I").replace("Y", "I")


def _n_letters(s: str) -> int:
    return len(re.sub(r"[^A-Za-zſ]", "", s))


def score(heading: str, name: str) -> tuple:
    """How well the first name of a heading fits the name of a part; see the header.
    Returns (score, words of the heading that begin a word of the name, ratio of the whole)."""
    a_all, b_all = letters(heading), letters(name)
    if not a_all or not b_all:
        return (0.0, 0, 0.0)
    whole = difflib.SequenceMatcher(None, a_all, b_all).ratio()
    hw = [letters(x) for x in re.split(r"[\s.]+", heading) if letters(x)]
    nw = [letters(y) for y in re.split(r"[\s.]+", name) if letters(y)]
    first = next((x for x in hw if len(x) >= 4), None)
    if first is None and len(hw) == 1:                    # a name of three letters (PUG, DOL, COB)
        first = hw[0]
    word = max((difflib.SequenceMatcher(None, first, y).ratio() for y in nw), default=0.0) if first else 0.0
    begins = sum(any(y.startswith(x) for y in nw) for x in hw)
    return (round(max(whole, 0.95 * word), 6), begins, round(whole, 6))


def named_part(readings, name_of: dict):
    """The part of the text that the first name of a heading names, or None. The readings of
    the first name are tried in order (see first_name); a reading of three letters or fewer
    must fit a name or a word of a name exactly."""
    for r in readings or []:
        sc = sorted(((score(r, n), c) for c, n in name_of.items()), reverse=True)
        need = 0.9 if len(letters(r)) <= 3 else AGREE
        if sc and sc[0][0][0] >= need:
            if len(sc) > 1 and sc[1][0] == sc[0][0]:
                return None
            # a reading of two pieces ("EDW. KNO'WELL"): a first piece of three letters must
            # begin a word of the name, or it is a name of its own ("Iug. Barnabe" is Jug)
            words = [letters(y) for y in re.split(r"[\s.]+", name_of[sc[0][1]]) if letters(y)]
            short = [letters(x) for x in r.split(". ")[:-1] if len(letters(x)) == 3 and letters(x) not in _TITLES]
            if any(not any(w.startswith(x) for w in words) for x in short):
                return None
            return sc[0][1]
    return None


def without_number(text: str) -> str:
    """A heading without the number of the act or scene at its start ("Act I. Scene IIII.
    FACE, DOL, SVBTLE." gives "FACE, DOL, SVBTLE."). A line that is only a number gives ""."""
    end, seen = 0, False
    for i, m in enumerate(re.finditer(r"[A-Za-zſ0-9]+", text)):
        w = m.group(0).lower()
        if _NZ(w) in _DIV_N:
            seen = True
        elif not (_NZ(w) in _ORD_N or re.fullmatch(r"[ivxlcj]+|\d+", w) or (w == "the" and i == 0)):
            break
        end = m.end()
    return text[end:].strip(" .,:;|") if seen else text.strip()


def first_name(text: str) -> list:
    """The readings of the first name of a heading, in the order in which they are tried;
    see the header. Names are divided by commas in some texts and by full stops in others,
    and a full stop also ends an abbreviation ("EDW. KNO'WELL", "M r. MATTHEW"). So the
    first reading ends at the first full stop; if that piece has fewer than four letters
    the next reading takes the following piece with it."""
    text = without_number(text).lstrip("¶— (")
    if not text or _JOIN.match(text):
        return []
    first = re.split(r"[,;:]", text)[0].strip(" .")
    if re.match(r"the\s", first, re.I):                   # "THE SENATE": a group, not a speaker
        return []
    first = _AFTER.sub("", _ENTER.sub("", first)).strip(" .")
    start = re.match(r"[A-Za-zſ]+", first)
    if start and start.group(0).lower().replace("ſ", "s") in _GENERIC:
        return []
    out, acc = [], ""
    for piece in [x.strip() for x in re.split(r"\.(?:\s+|$)", first) if x.strip()]:
        acc = f"{acc}. {piece}" if acc else piece
        if _n_letters(acc) >= 3:
            out.append(acc[:60])
        if _n_letters(piece) >= 4:
            break
    return out


def only_names(text: str) -> bool:
    """Whether a heading is made of names only; see the header."""
    words = [m.group(0) for m in re.finditer(r"[A-Za-zſ]+", without_number(text))]
    if not words or words[0].lower().replace("ſ", "s") in _NOT_NAMES:
        return False
    return all(w[0].isupper() or w.lower().replace("ſ", "s") in _SMALL for w in words)


def row_before(el) -> list:
    """The headings and stage directions that stand in an unbroken row directly before a
    speech, in the order of the file, without lines that only number the act or scene (and
    what stands before such a line) and without a bare "To them"."""
    out, prev = [], el.find_previous_sibling()
    while prev is not None and prev.name in ("pb", "gap", "milestone", "stage", "head"):
        if prev.name in ("stage", "head"):
            out.append(" ".join(prev.get_text(" ").split()))
        prev = prev.find_previous_sibling()
    out = out[::-1]
    last_number = max((i for i, x in enumerate(out) if x and not without_number(x)), default=-1)
    out = out[last_number + 1:]
    bare = lambda x: bool(_JOIN.match(x)) and not re.search(r"[A-Za-zſ]{3}", _JOIN.sub("", x).replace("singing", "").replace("ſinging", ""))
    return [x for x in out if x and not bare(x)]


def _placed(el, opens: bool, name_of: dict) -> tuple:
    """(place, heading, part named) of a speech or of a block of lines."""
    row = row_before(el)
    head = meant = None
    if opens:
        place = PLACES[0]
        for x in row:
            m = named_part(first_name(x), name_of)
            if m is not None:
                head, meant = x, m
                break
        if head is None and row:
            head = row[0]
    elif row:
        head = row[-1]
        place = PLACES[1] if only_names(head) else PLACES[2]
        meant = named_part(first_name(head), name_of)
    else:
        place = PLACES[3]
    return place, head, meant


def scan_text(tcp: str, t: pd.DataFrame) -> dict:
    """One text file as stage 01 reads it. Returns the number of speeches that stage 01
    reads and one row for every speech of the three kinds of the header."""
    from bs4 import BeautifulSoup
    s1 = _stage01()
    xp = s1.XML_DIR / f"{tcp}.xml"
    parts = t[t.TCP == tcp]
    form_to = {}
    for cid, raw in zip(parts.character_id, parts.raw_names):
        for f in str(raw).split(" | "):
            form_to[f.strip()] = cid
    name_of = dict(zip(parts.character_id, parts.normalized_name))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        soup = BeautifulSoup(xp.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    rows = []

    def add(kind, el, body, opens, current, division):
        place, head, meant = _placed(el, opens, name_of)
        got = form_to.get(current) if kind == KINDS[0] else None
        rows.append(dict(text=tcp, kind=kind, words=len(body.split()), prefix=current if kind == KINDS[0] else None,
                         received_by=got, place=place, division=division, heading=None if head is None else head[:120],
                         heading_names=meant, same=bool(meant == got) if (meant is not None and kind == KINDS[0]) else None,
                         begins=" ".join(body.split()[:8])))

    # the speech elements, as stage 01 reads them
    current, n_sp = None, 0
    for sp in soup.find_all("sp"):
        el = sp.find("speaker")
        named = False
        if el is not None:
            name = s1.collapse_ws(el.get_text(" "))
            if name:
                current, named = name, True
        body = s1.collapse_ws(" ".join(e.get_text(" ") for e in sp.find_all(["l", "p"])))
        if not body:
            continue
        if current is not None:
            n_sp += 1
            if named or el is not None:
                continue
        add(KINDS[0] if current is not None else KINDS[1], sp, body, sp.find_previous_sibling("sp") is None, current,
            sp.parent.get("type") if sp.parent is not None else None)

    # lines and prose outside any speech element, in a division that has speeches
    for div in soup.find_all("div"):
        kids = [k for k in div.children if getattr(k, "name", None)]
        if not any(k.name == "sp" for k in kids):
            continue
        block, seen_sp, opened = [], False, True
        for k in kids + [None]:
            if k is not None and k.name in ("l", "p", "lg"):
                if not block:
                    opened = not seen_sp
                block.append(k)
                continue
            if k is not None and k.name in ("pb", "gap", "milestone"):
                continue
            if block:
                body = s1.collapse_ws(" ".join(e.get_text(" ") for e in block))
                if body:
                    add(KINDS[2], block[0], body, opened, None, div.get("type"))
                block = []
            if k is not None and k.name == "sp":
                seen_sp = True
    if sum(r["place"] == PLACES[1] for r in rows) < MIN_LISTS:
        for r in rows:
            if r["place"] == PLACES[1]:
                r["place"] = PLACES[2]
    return dict(speeches=n_sp, rows=rows)


def misplaced(R: pd.DataFrame) -> pd.DataFrame:
    """The speeches that are stored under a part that their heading does not name."""
    return R[(R.kind == KINDS[0]) & R.place.isin(PLACES[:2]) & R.same.isin([False]) & R.received_by.notna()]


def in_no_part(R: pd.DataFrame) -> pd.DataFrame:
    """The speeches that are in no part though their heading names a part of the text: the
    speeches before the first prefix, the lines outside a speech element (in a scene, an act
    or an undivided play), and the speeches given to a last prefix that has no part in the
    table."""
    k1 = (R.kind == KINDS[0]) & R.same.isin([False]) & R.received_by.isna()
    k2 = R.kind == KINDS[1]
    k3 = (R.kind == KINDS[2]) & R.division.isin(SCENES)
    return R[(k1 | k2 | k3) & R.place.isin(PLACES[:2]) & R.heading_names.notna()]


def of_part(R: pd.DataFrame, cid: str) -> dict:
    """For one part: the words of speeches that its text holds though the heading names
    another part; the words of speeches that the heading gives to it but that are stored
    under another part; and the words of speeches that the heading gives to it but that
    are in no part."""
    M, Z = misplaced(R), in_no_part(R)
    held, lacks, lost = M[M.received_by == cid], M[M.heading_names == cid], Z[Z.heading_names == cid]
    return dict(held=int(held.words.sum()), held_speeches=len(held), lacks=int(lacks.words.sum()),
                lacks_speeches=len(lacks), held_from=sorted(set(held.heading_names)),
                lacks_in=sorted(set(lacks.received_by.dropna())), nowhere=int(lost.words.sum()), nowhere_speeches=len(lost))


def _key(s: str, n: int) -> str:
    return "".join(letters(x) for x in re.findall(r"[A-Za-zſ']+", s)[:n])


def _best(k: str, T: str) -> float:
    """The best ratio of k against a stretch of T of the same length, looked for wherever
    five letters of k stand in T (so that a difference of spelling does not hide it)."""
    out, seen = 0.0, set()
    for i in range(0, max(1, len(k) - 4)):
        for m in re.finditer(re.escape(k[i:i + 5]), T):
            st = max(0, m.start() - i)
            if st not in seen:
                seen.add(st)
                out = max(out, difflib.SequenceMatcher(None, k, T[st:st + len(k)]).ratio())
    return out


def against_second_printing(E: pd.DataFrame, t: pd.DataFrame, tcp="A04632.2", other="A04648") -> dict:
    """Check (2) of the header. For each speech of the text `tcp` that a heading gives to a
    part, the parts of the text `other` (a printing with a prefix before every speech) whose
    stored text holds the first eight words of the speech (ratio 0.85 or more; speeches of
    fewer than 16 letters in those words are too short to look up)."""
    C.speech(t, t.character_id.iloc[0], 5)
    docs, names = C._CACHE["speech"], t.set_index("character_id").normalized_name
    parts = t[t.TCP == other].character_id.tolist()
    T = {c: "".join(letters(x) for x in re.findall(r"[A-Za-zſ']+", str(docs.get(c, "")))) for c in parts}
    X = E[(E.text == tcp) & E.heading_names.notna() & E.place.isin(PLACES[:2])]
    out = dict(speeches=len(X), short=0, not_found=0, one_part=0, agree=0, two_parts=0, two_parts_with_the_named=0, in_receiver=0)
    for _, r in X.iterrows():
        k = _key(r.begins, 8)
        if len(k) < 16:
            out["short"] += 1
            continue
        hit = [names[c] for c in parts if _best(k, T[c]) >= 0.85]
        named, got = names[r.heading_names], names.get(r.received_by)
        if not hit:
            out["not_found"] += 1
        elif len(hit) == 1:
            out["one_part"] += 1
            out["agree"] += int(hit[0] == named)
            out["in_receiver"] += int(hit[0] == got)
        else:
            out["two_parts"] += 1
            out["two_parts_with_the_named"] += int(named in hit)
    return out


def main():
    warnings.filterwarnings("ignore")
    t, _, _ = C.load()
    out, every = [], []
    for tcp, g in t.groupby("TCP", sort=True):
        r = scan_text(tcp, t)
        R = pd.DataFrame(r["rows"], columns=COLS)
        every.append(R)
        K1, K2, K3 = (R[R.kind == k] for k in KINDS)
        M, Z = misplaced(R), in_no_part(R)
        title = g.title.iloc[0] if isinstance(g.title.iloc[0], str) else ""
        row = dict(text=tcp, title=title, clustered_parts=int(g.clustered.sum()), words_of_the_text=int(g.n_words.sum()),
                   speeches=r["speeches"], without_prefix=len(K1), words_without_prefix=int(K1.words.sum()))
        for p in PLACES:
            row[p.replace(" ", "_")] = int((K1.place == p).sum())
        row.update(heading_names_another=len(M), words_heading_names_another=int(M.words.sum()),
                   heading_names_the_same=int((K1.place.isin(PLACES[:2]) & K1.same.isin([True])).sum()),
                   before_the_first_prefix=len(K2), words_before_the_first_prefix=int(K2.words.sum()),
                   outside_a_speech_element=len(K3), words_outside_a_speech_element=int(K3.words.sum()),
                   in_no_part_heading_names_a_part=len(Z), words_in_no_part_heading_names_a_part=int(Z.words.sum()))
        out.append(row)
    D = pd.DataFrame(out)
    D["share_of_words"] = ((D.words_heading_names_another + D.words_in_no_part_heading_names_a_part)
                           / D.words_of_the_text.clip(lower=1)).round(4)
    E = pd.concat(every, ignore_index=True)
    D.to_csv(OUT, index=False, lineterminator="\n")
    E.to_csv(OUT_SPEECHES, index=False, lineterminator="\n")

    # ---- the figures that the case studies and the log report
    K1, K2, K3 = (E[E.kind == k] for k in KINDS)
    M, Z = misplaced(E), in_no_part(E)
    two = K1[K1.place.isin(PLACES[:2])]
    S = dict(texts=len(D), words_all=int(D.words_of_the_text.sum()),
             texts_with=int(K1.text.nunique()), speeches=len(K1), words=int(K1.words.sum()),
             places={p: int((K1.place == p).sum()) for p in PLACES},
             another=len(M), another_words=int(M.words.sum()), another_texts=int(M.text.nunique()),
             same=int(two.same.isin([True]).sum()), unmatched=int(two.same.isna().sum()),
             before=len(K2), before_words=int(K2.words.sum()), before_texts=int(K2.text.nunique()),
             outside=len(K3), outside_words=int(K3.words.sum()), outside_texts=int(K3.text.nunique()),
             outside_scenes=int(K3.division.isin(SCENES).sum()), outside_scenes_words=int(K3[K3.division.isin(SCENES)].words.sum()),
             nowhere=len(Z), nowhere_words=int(Z.words.sum()), nowhere_texts=int(Z.text.nunique()),
             nowhere_before=int((Z.kind == KINDS[1]).sum()), nowhere_before_words=int(Z[Z.kind == KINDS[1]].words.sum()),
             nowhere_outside=int((Z.kind == KINDS[2]).sum()), nowhere_outside_words=int(Z[Z.kind == KINDS[2]].words.sum()),
             nowhere_given=int((Z.kind == KINDS[0]).sum()), nowhere_given_words=int(Z[Z.kind == KINDS[0]].words.sum()))
    # the clustered parts that hold a speech of another part, and those that lack one of their own
    cl = t[t.clustered].set_index("character_id").n_words
    held = M.groupby("received_by").words.sum()
    lacks = pd.concat([M, Z]).groupby("heading_names").words.sum()
    held, lacks = held[held.index.isin(cl.index)], lacks[lacks.index.isin(cl.index)]
    S.update(clustered=len(cl), parts_holding=len(held), parts_holding_tenth=int((held / cl.reindex(held.index) >= 0.10).sum()),
             parts_lacking=len(lacks), parts_lacking_tenth=int((lacks / cl.reindex(lacks.index) >= 0.10).sum()),
             parts_either=len(set(held.index) | set(lacks.index)),
             texts_either=int(pd.concat([M, Z]).text.nunique()),
             clustered_texts_either=int(D[(D.clustered_parts > 0) & ((D.heading_names_another > 0) | (D.in_no_part_heading_names_a_part > 0))].shape[0]))
    S["second_printing"] = against_second_printing(E, t)
    print(f"{S['texts']} texts, {S['words_all']:,} words in the parts of the table")
    print(f"given to the last prefix: {S['speeches']:,} speeches without a prefix, {S['words']:,} words, in {S['texts_with']} texts; places {S['places']}")
    print(f"  stored under another part (the heading names another part): {S['another']:,} speeches, {S['another_words']:,} words, "
          f"{S['another_texts']} texts (the same part: {S['same']}; not matched: {S['unmatched']})")
    print(f"before the first prefix (dropped): {S['before']:,} speeches, {S['before_words']:,} words, {S['before_texts']} texts")
    print(f"outside a speech element: {S['outside']:,} blocks, {S['outside_words']:,} words, {S['outside_texts']} texts "
          f"(in scenes, acts and undivided plays: {S['outside_scenes']:,} blocks, {S['outside_scenes_words']:,} words)")
    print(f"  in no part though the heading names a part: {S['nowhere']:,} speeches, {S['nowhere_words']:,} words, {S['nowhere_texts']} texts "
          f"(before the first prefix {S['nowhere_before']}, {S['nowhere_before_words']:,} words; outside a speech element "
          f"{S['nowhere_outside']}, {S['nowhere_outside_words']:,} words; given to a prefix that has no part in the table "
          f"{S['nowhere_given']}, {S['nowhere_given_words']:,} words)")
    print(f"clustered parts that hold a speech of another part: {S['parts_holding']} ({S['parts_holding_tenth']} for a tenth of their words or more); "
          f"that lack one of their own: {S['parts_lacking']} ({S['parts_lacking_tenth']}); either: {S['parts_either']} of {S['clustered']:,}; "
          f"texts: {S['texts_either']} ({S['clustered_texts_either']} with clustered parts)")
    print("second printing of Every Man Out:", S["second_printing"])

    # ---- checks. The figures that the log and the case studies state.
    assert (S["texts"], S["words_all"], S["texts_with"], S["speeches"], S["words"]) == (557, 8523521, 147, 880, 77012)
    assert S["places"] == dict(zip(PLACES, (593, 36, 79, 172)))
    assert (S["another"], S["another_words"], S["another_texts"], S["same"], S["unmatched"]) == (508, 37278, 46, 37, 77)
    assert (S["before"], S["before_words"], S["before_texts"]) == (73, 14397, 56)
    assert (S["outside"], S["outside_words"], S["outside_texts"], S["outside_scenes"], S["outside_scenes_words"]) == (1326, 162646, 281, 905, 95287)
    assert (S["nowhere"], S["nowhere_words"], S["nowhere_texts"]) == (511, 64936, 119)
    assert (S["nowhere_before"], S["nowhere_before_words"], S["nowhere_outside"], S["nowhere_outside_words"]) == (29, 5208, 475, 59558)
    assert (S["nowhere_given"], S["nowhere_given_words"]) == (7, 170)
    # the speeches that open a scene or follow a list of names: each is in one of four groups
    assert S["another"] + S["nowhere_given"] + S["same"] + S["unmatched"] == S["places"][PLACES[0]] + S["places"][PLACES[1]]
    assert (S["clustered"], S["parts_holding"], S["parts_holding_tenth"], S["parts_lacking"], S["parts_lacking_tenth"],
            S["parts_either"], S["texts_either"], S["clustered_texts_either"]) == (6466, 165, 56, 400, 158, 461, 137, 113)
    # check (1): the two plays whose rows were read one by one
    for tcp, n_open, n_other, w_other, n_same, w_first in (("A04632.6", 38, 36, 1792, 1, 229), ("A04632.1", 32, 31, 1333, 1, 28)):
        R = E[E.text == tcp]
        K1, K2 = R[R.kind == KINDS[0]], R[R.kind == KINDS[1]]
        assert (len(K1), set(K1.place), len(misplaced(R)), int(misplaced(R).words.sum()), int(K1.same.isin([True]).sum())) == (n_open, {PLACES[0]}, n_other, w_other, n_same), tcp
        assert len(K2) == 1 and int(K2.words.iloc[0]) == w_first and K2.heading_names.notna().all(), tcp
    V, B = E[E.text == "A04632.6"], E[E.text == "A04632.1"]
    mosca = V[V.begins.str.startswith("I Feare, I shall begin to grow in")].iloc[0]
    assert (mosca.words, mosca.received_by, mosca.heading_names) == (271, "A04632.6::CORVINO", "A04632.6::MOSCA")
    bray = B[B.begins.str.startswith("S'Lid, I cannot choose but laugh, to see")].iloc[0]
    assert (bray.words, bray.received_by, bray.heading_names) == (250, "A04632.1::KITELY", "A04632.1::BRAINWORM")
    first = V[V.kind == KINDS[1]].iloc[0]
    assert first.begins.startswith("GOod morning to the day") and first.heading_names == "A04632.6::VOLPONE"
    # a speech of Corvino went to the prefix of a servant who has no part in the table (2.6)
    serv = V[V.begins.str.startswith("LEt him come in, his master's dead")].iloc[0]
    assert (serv.kind, serv.words, serv.prefix, serv.heading_names) == (KINDS[0], 22, "SER.", "A04632.6::CORVINO") and pd.isna(serv.received_by)
    assert len(in_no_part(V)) == 2 and int(in_no_part(V).words.sum()) == 229 + 22
    # check (2): the quarto of Every Man Out has each speech in the part that the folio heading names
    assert S["second_printing"] == dict(speeches=30, short=2, not_found=0, one_part=27, agree=27, two_parts=1,
                                        two_parts_with_the_named=1, in_receiver=0)
    # the opening soliloquy of Richard III is in no part in the Folio text (lines outside a speech element)
    r3 = E[(E.text == "A11954.23") & E.begins.str.contains("Winter of our Di")].iloc[0]
    assert (r3.kind, r3.words, r3.heading_names) == (KINDS[2], 309, "A11954.23::RICHARD")
    print("written", OUT)
    return D, E, S


if __name__ == "__main__":
    main()
