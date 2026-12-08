"""Check of the catalogue records joined to the texts. Read-only with respect to data/.

Builds docs/case-studies/record_check.csv. No page. Nothing in the data, the metadata or
the site is changed by this script; it only reports.

Why it exists
  Case study RQ31 looked for plays that are in the corpus in two texts and found two texts
  with the title "The Vision of Delight" whose speakers are different (Delight, Fancy and
  Wonder in one; Hercules, a Pygmy and Mercury in the other). This script follows that up
  for every text.

How the records reach the site
  The site's table takes, for each text (TCP id), a record from the catalogue: title, date
  of first performance, genre, company, the list of roles and the plot. Two source files
  say which catalogue entry belongs to which text:
    data/deep_tcp_british_drama.xlsx      one row per text id, with a catalogue number
                                          ("DEEP file" below)
    data/british_drama_matched_manual.xlsx one row per catalogue entry, with a text id,
                                          the roles and the plot ("match file" below)

Checks
  1. ids       For every entry of the match file: is its text id one that the DEEP file
               gives for the same catalogue number?
  2. speakers  For every text with a role list of 20 characters or more: the share of its
               distinctive speaker names (names found in under 4% of all role lists) that
               occur in the role list joined to it, and the same share for the role list
               of the entry that the DEEP file names for that text. A text is reported
               when it has three or more such names and under a third occur in its own
               list.
  3. numbers   Texts whose author field in the site's table is a number (the 23 plays of
               PROVENANCE_LOG Entry 019): is the catalogue number in the DEEP file's row
               for the text the number of an entry with the same title?
  4. printings Pairs of clustered texts that share a quarter or more of their runs of four
               words (modern-spelling text, lower case, letters only; one run in four is
               sampled by a fixed rule). These are two printings of one work, or texts
               that print the same speeches.

Usage:  python code/case_studies/check_records.py
"""
from __future__ import annotations

import collections
import re
import warnings
import zlib

import numpy as np
import pandas as pd

import common as C

WORD = re.compile(r"[a-z]+")
GENERIC = {"first", "second", "third", "fourth", "fifth", "sixth", "sir", "lord", "lady", "mistress", "master", "young", "old",
           "the", "of", "a", "and", "king", "queen", "duke", "captain"}
RUN, SAMPLE, SHARE = 4, 4, 0.25


def tokens(s):
    return set(WORD.findall(str(s).lower().replace("’", "'")))


def norm_number(series):
    return series.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)


def speaker_names(ids):
    """One distinctive word for each speaker of a text (the last word of the name that is
    not a number or a title)."""
    out = []
    for cid in ids:
        w = [x for x in WORD.findall(cid.split("::")[1].lower()) if x not in GENERIC and len(x) > 2]
        if w:
            out.append(w[-1])
    return list(dict.fromkeys(out))


def shared_runs(tcp, texts):
    """For every pair of texts: the number of sampled runs of RUN words that both have, as a
    share of the runs of the text with fewer. Returns {(a, b): (share, shared)}."""
    by = collections.defaultdict(set)
    for k, txt in zip(tcp, texts):
        w = WORD.findall(txt.lower())
        for i in range(len(w) - RUN + 1):
            h = zlib.crc32(" ".join(w[i:i + RUN]).encode())
            if h % SAMPLE == 0:
                by[k].add(h)
    inv = collections.defaultdict(list)
    for k, s in by.items():
        for h in s:
            inv[h].append(k)
    pair = collections.Counter()
    for lst in inv.values():
        if 1 < len(lst) <= 6:                       # a run found in many texts is a common phrase
            for i in range(len(lst)):
                for j in range(i + 1, len(lst)):
                    pair[tuple(sorted((lst[i], lst[j])))] += 1
    return {k: (c / min(len(by[k[0]]), len(by[k[1]])), c) for k, c in pair.items() if c >= 30}


def printings(t=None):
    """Pairs of clustered texts that share SHARE or more of their runs of four words."""
    if t is None:
        t = C.load()[0]
    docs = pd.read_csv(C.config.DATA_DIR / "character_documents.csv.gz", usecols=["character_id", "speech_text"], low_memory=False)
    assert (docs.character_id.values == t.character_id.values).all()
    m = t.clustered.values
    sh = shared_runs(t.TCP.values[m], docs.speech_text[m].fillna("").astype(str).tolist())
    return sorted(((a, b, round(s, 3)) for (a, b), (s, c) in sh.items() if s >= SHARE), key=lambda x: -x[2])


def main():
    warnings.filterwarnings("ignore")
    t, sp, names = C.load()
    deep = pd.read_excel(C.config.DATA_DIR / "deep_tcp_british_drama.xlsx", dtype=str).fillna("")
    match = pd.read_excel(C.config.DATA_DIR / "british_drama_matched_manual.xlsx", dtype=str).fillna("")
    deep["k"], match["k"] = norm_number(deep["brit_drama_number"]), norm_number(match["brit_drama_number"])
    match["tcp"] = match["TCP"].str.strip()
    assert len(match) == 467 and len(deep) == 769

    P = t.groupby("TCP", sort=False).agg(title=("title", "first"), yg=("yg", "first"), genre=("genre", "first"), roles=("roles", "first"),
                                         parts=("character_id", "size"), clustered=("clustered", "sum"),
                                         ids=("character_id", list))
    assert len(P) == 557 and int((P.clustered > 0).sum()) == 494
    deep_by_tcp = deep.drop_duplicates("TCP").set_index("TCP")
    entry = match.drop_duplicates("k").set_index("k")
    has_list = P.roles.notna() & (P.roles.astype(str).str.len() >= 20)
    lists = {tcp: tokens(r) for tcp, r in P.roles[has_list].items()}
    distinct = {}
    for tcp, r in P.roles[has_list].items():
        distinct.setdefault(re.sub(r"\s+", " ", str(r))[:200], tcp)
    df = pd.Series([w for tcp in distinct.values() for w in lists[tcp]]).value_counts()

    def rare(tcp):
        return [w for w in speaker_names(P.ids[tcp]) if df.get(w, 0) < 0.04 * len(distinct)]

    def fit(ws, roles):
        if not ws or not isinstance(roles, str) or len(roles) < 20:
            return np.nan
        r = tokens(roles)
        return sum(w in r for w in ws) / len(ws)

    def row(kind, tcp, finding, evidence, number="", right=""):
        p = P.loc[tcp] if tcp in P.index else None
        return dict(kind=kind, text=tcp, title_in_table="" if p is None else p.title,
                    first_performance_in_table="" if p is None or pd.isna(p.yg) else str(int(p.yg)),
                    clustered_parts="" if p is None else str(int(p.clustered)), catalogue_number=str(number), finding=finding,
                    evidence=evidence, what_the_source_files_show=right)

    out = []

    # ---- 1. ids
    nums = deep[deep.k.str.fullmatch(r"\d+")].groupby("k").TCP.agg(lambda s: sorted(set(s)))
    shifted = {}                                   # text id in the match file -> (number, text ids in the DEEP file)
    for _, r in match.iterrows():
        if r.k in nums.index and r.tcp and r.tcp not in nums[r.k] and "missing" not in nums[r.k]:
            shifted[r.tcp] = (r.k, nums[r.k])
    # one entry (1584) names a text of an earlier printing that the DEEP file lists under another number
    shifted = {k: v for k, v in shifted.items() if k.split(".")[0] in {x.split(".")[0] for x in v[1]}}
    assert len(shifted) == 17, len(shifted)
    for tcp, (k, right_ids) in sorted(shifted.items()):
        here = deep_by_tcp.loc[tcp] if tcp in deep_by_tcp.index else None
        right_id = [x for x in right_ids if x.split(".")[0] == tcp.split(".")[0]][0]
        e = entry.loc[k]
        if tcp not in P.index:
            out.append(row("record joined to another text", tcp, f"The match file gives entry {k} ({deep_by_tcp.item_title[right_id]}) the text id {tcp}; "
                           f"there is no such text. The DEEP file gives {right_id}.", "ids compared", k, f"{right_id} has no record"))
            continue
        ws = rare(tcp)
        own = fit(ws, P.roles[tcp])
        k_here = here.k if here is not None else ""
        true = fit(ws, entry.roles[k_here]) if k_here in entry.index else np.nan
        what = f"By the DEEP file this text is {here.item_title} (entry {k_here}, first performance {here.date_first_performance})" if here is not None else ""
        ev = f"distinctive speaker names: {len(ws)}; in the role list now joined: {own:.0%}"
        if not np.isnan(true):
            ev += f"; in the role list of entry {k_here}: {true:.0%}"
        out.append(row("record of another work", tcp, f"The match file gives entry {k} ({deep_by_tcp.item_title[right_id]}) the text id {tcp}; "
                       f"the DEEP file gives {right_id}. The text carries the first performance, genre, company, roles and plot of entry {k}.",
                       ev, k, what))
    wrong_record = [r["text"] for r in out if r["kind"] == "record of another work"]
    assert len(wrong_record) == 16
    left_bare = sorted({[x for x in v[1] if x.split(".")[0] == k.split(".")[0]][0] for k, v in shifted.items()} - set(shifted))
    for tcp in left_bare:
        here = deep_by_tcp.loc[tcp]
        out.append(row("record joined to the next text", tcp, f"Entry {here.k} ({here.item_title}) belongs to this text by the DEEP file; "
                       f"the match file joins it to another text id, so this text has no first performance, genre, roles or plot.",
                       "ids compared", here.k, f"first performance {here.date_first_performance}"))

    # ---- 2. speakers
    low = []
    for tcp in P.index[has_list]:
        ws = rare(tcp)
        if len(ws) >= 3:
            own = fit(ws, P.roles[tcp])
            if own < 1 / 3:
                low.append((tcp, len(ws), own))
    low_ids = [x[0] for x in low]
    for tcp, n_names, own in low:
        if tcp in wrong_record:
            continue
        here = deep_by_tcp.loc[tcp] if tcp in deep_by_tcp.index else None
        k = here.k if here is not None else ""
        e_title = entry.title[k] if k in entry.index else ""
        beg = re.sub(r"\s+", " ", str(P.roles[tcp]))[:70]
        out.append(row("role list does not fit the speakers", tcp,
                       f"{own:.0%} of {n_names} distinctive speaker names are in the role list joined to the text. The list begins: {beg}",
                       f"catalogue number in the DEEP file: {k}; title of that entry in the match file: {e_title}", k))
    missed = sorted(set(wrong_record) - set(low_ids))          # too few distinctive names for the rule of check 2
    print("wrong records that check 2 alone does not report:", missed)

    # ---- 3. numbers
    ad = t.groupby("TCP", sort=False).authors_display.first().astype(str)
    numeric = deep_by_tcp.loc[[x for x in P.index if re.fullmatch(r"\d+(\.0)?", ad[x])]].reset_index()
    assert len(numeric) == 23
    bad_number = []
    for _, r in numeric.iterrows():
        e_title = entry.title[r.k] if r.k in entry.index else ""
        # the titles in the match file are often cut short, so a word may match by its beginning
        a = [w for w in tokens(P.title[r.TCP]) if len(w) >= 4]
        b = [w for w in tokens(e_title) if len(w) >= 4]
        if not any(x.startswith(y) or y.startswith(x) for x in a for y in b):
            bad_number.append(r.TCP)
            beg = re.sub(r"\s+", " ", str(P.roles[r.TCP]))[:60]
            out.append(row("catalogue number of another entry", r.TCP,
                           f"The DEEP file's row for this text has a number in the author field and the catalogue number {r.k}; "
                           f"entry {r.k} in the match file is \"{e_title}\". Roles joined: {beg}",
                           "titles compared", r.k))
    assert bad_number == ["A01052", "A07970", "A12130", "A12151"], bad_number

    # ---- 4. printings
    pr = printings(t)
    assert len(pr) == 12, pr
    for a, b, s in pr:
        out.append(row("two texts with the same speeches", a, f"Shares {s:.0%} of its runs of four words with {b} ({P.title[b]}); both texts have clustered parts "
                       f"({int(P.clustered[a])} and {int(P.clustered[b])}).", "runs of four words compared", "", b))

    # a text reported under check 3 is not reported again under check 2
    out = [r for r in out if not (r["kind"] == "role list does not fit the speakers" and r["text"] in bad_number)]
    misfit = [r["text"] for r in out if r["kind"] == "role list does not fit the speakers"]
    assert misfit == ["A04638", "A07240", "A12143", "A13345"], misfit
    cl = lambda ids: int(P.clustered[[i for i in ids if i in P.index]].sum())
    D = pd.DataFrame(out).astype(str)
    D.to_csv(C.OUT_DIR / "record_check.csv", index=False)
    assert D.kind.value_counts().to_dict() == {
        "record of another work": 16, "two texts with the same speeches": 12, "record joined to the next text": 7,
        "role list does not fit the speakers": 4, "catalogue number of another entry": 4, "record joined to another text": 1}
    assert cl(wrong_record) == 117 and cl([x for x in wrong_record if x.startswith("A72473")]) == 67
    kinds = D.kind.value_counts()
    print(kinds.to_string())
    print("texts with the record of another work:", len(wrong_record), "| with clustered parts:", int((P.clustered[wrong_record] > 0).sum()),
          "| clustered parts:", cl(wrong_record))
    print("of these, title wrong too (A72473):", sum(x.startswith("A72473") for x in wrong_record),
          "| clustered parts:", cl([x for x in wrong_record if x.startswith("A72473")]))
    print("left without a record:", left_bare)
    print("catalogue number of another entry:", bad_number, "| clustered parts:", cl(bad_number))
    print("role list does not fit:", misfit, "| clustered parts:", cl(misfit))
    print("pairs of texts with the same speeches:", len(pr), "| texts:", len({x for a, b, s in pr for x in (a, b)}))
    return locals()


if __name__ == "__main__":
    main()
