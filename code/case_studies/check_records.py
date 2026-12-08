"""Check of the catalogue records joined to the texts. Read-only with respect to data/.

Builds docs/case-studies/record_check.csv. No page. Nothing in the data, the metadata or
the site is changed by this script; it only reports.

State since site version 1.8.0 (PROVENANCE_LOG Entry 022, approved by Heejin on
2026-12-08): the 23 texts of check 1 take their own record when the table is loaded
(data/catalogue_record_corrections.json, applied by utils.apply_record_corrections). The
table itself, as stage 04 wrote it, is unchanged, and checks 1 to 6 read it WITHOUT the
correction, so that they still show what was wrong and why. Check 7 then tests the
correction. The other findings (checks 2, 3, 4 and 6) are recorded only; nothing is
corrected for them.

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
  5. trial     For the 23 texts of check 1 (16 with the record of another work, 7 without
               a record): how many of their clustered parts are matched to a line of the
               role list now, and how many would be if each text had the role list of the
               entry that the DEEP file names for it. The trial is made on a copy in
               memory. Nothing is written.
  6. no record Clustered texts without a role list for which the DEEP file names an entry
               that the match file holds, joined to another text (another printing of
               the work). Texts with a number in the author field are left out (check 3).
  7. corrected The file of corrections is what the source files give
               (code/build_record_corrections.py builds it again and compares); it lists
               the 23 texts of check 1 and no other; with it, the table as the site and
               the case studies load it gives every one of the 23 texts the title, first
               performance, roles and plot of its own row in the DEEP file; the counts of
               the trial of check 5 are the counts of the loaded table; clusters and the
               set of clustered parts are the same with and without the correction.

Usage:  python code/case_studies/check_records.py
"""
from __future__ import annotations

import collections
import re
import warnings
import zlib

import json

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
    t, sp, names = C.load(corrected=False)         # the table as stage 04 wrote it (checks 1 to 6)
    C._ROLE_CACHE.clear()                          # empties the cache of role lists (not needed since it is kept by text id and list)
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
    # how far the text id of the match file is from the id the DEEP file gives, in items of the volume
    steps = collections.Counter()
    for tcp, (k, right_ids) in shifted.items():
        right_id = [x for x in right_ids if x.split(".")[0] == tcp.split(".")[0]][0]
        steps[(tcp.split(".")[0], int(tcp.split(".")[1]) - int(right_id.split(".")[1]))] += 1
    # Jonson's two volumes: one item too high. Alexander's volume: one and two items too low.
    assert dict(steps) == {("A04633", 1): 2, ("A72473", 1): 13, ("A16527", -1): 1, ("A16527", -2): 1}, steps
    shares = []                                    # (text, share of names in the list now joined, share in the list of its own entry)
    for tcp, (k, right_ids) in sorted(shifted.items()):
        here = deep_by_tcp.loc[tcp] if tcp in deep_by_tcp.index else None
        right_id = [x for x in right_ids if x.split(".")[0] == tcp.split(".")[0]][0]
        e = entry.loc[k]
        if tcp not in P.index:
            out.append(row("entry joined to a text id that does not exist", tcp, f"The match file gives entry {k} ({deep_by_tcp.item_title[right_id]}) the text id {tcp}; "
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
        shares.append((tcp, own, true))
        out.append(row("record of another work", tcp, f"The match file gives entry {k} ({deep_by_tcp.item_title[right_id]}) the text id {tcp}; "
                       f"the DEEP file gives {right_id}. In the table as stage 04 wrote it, the text carries the first performance, genre, "
                       f"company, roles and plot of entry {k}.",
                       ev, k, what))
    wrong_record = [r["text"] for r in out if r["kind"] == "record of another work"]
    assert len(wrong_record) == 16 and sum(x.startswith("A72473") for x in wrong_record) == 13
    # in every one of the 16 texts at most 4% of the distinctive names are in the list now joined; for the 14 whose own
    # entry is in the match file, half or more are in the list of that entry
    assert len(shares) == 16 and max(o for _, o, _ in shares) <= 0.045
    own_entry = [x for _, _, x in shares if not np.isnan(x)]
    assert len(own_entry) == 14 and min(own_entry) >= 0.5, own_entry
    # decade of first performance: the record now joined against the DEEP file's row for the text itself
    def decade_off(tcp):
        y = re.search(r"\d{4}", str(deep_by_tcp.date_first_performance[tcp]))
        return y is not None and not pd.isna(P.yg[tcp]) and int(P.yg[tcp]) // 10 != int(y.group()) // 10
    off = {tcp: int(P.clustered[tcp]) for tcp in wrong_record if decade_off(tcp) and P.clustered[tcp] > 0}
    assert off == {"A04633.3": 22, "A72473.9": 5}, off
    left_bare = sorted({[x for x in v[1] if x.split(".")[0] == k.split(".")[0]][0] for k, v in shifted.items()} - set(shifted))
    for tcp in left_bare:
        here = deep_by_tcp.loc[tcp]
        out.append(row("no record: its entry is joined to another text", tcp, f"Entry {here.k} ({here.item_title}) belongs to this text by the DEEP file; "
                       f"the match file joins it to another text id, so in the table as stage 04 wrote it this text has no first performance, "
                       f"genre, roles or plot.",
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
    fixed = D.kind.isin(["record of another work", "no record: its entry is joined to another text"])
    D["status"] = np.where(fixed, "corrected when the table is loaded, since site version 1.8.0 (PROVENANCE_LOG Entry 022)",
                           "recorded only; nothing is corrected")
    D.to_csv(C.OUT_DIR / "record_check.csv", index=False)
    assert D.kind.value_counts().to_dict() == {
        "record of another work": 16, "two texts with the same speeches": 12, "no record: its entry is joined to another text": 7,
        "role list does not fit the speakers": 4, "catalogue number of another entry": 4, "entry joined to a text id that does not exist": 1}
    assert cl(wrong_record) == 117 and cl([x for x in wrong_record if x.startswith("A72473")]) == 67
    assert cl(left_bare) == 57 and cl(bad_number) == 56 and cl(misfit) == 62
    twice = sorted({x for a, b, s in pr for x in (a, b)})
    assert len(twice) == 20 and cl(twice) == 81, (len(twice), cl(twice))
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

    # ---- 5. trial: the role list of the entry that the DEEP file names, on a copy in memory
    texts23 = sorted(wrong_record) + left_bare
    assert len(texts23) == 23 and cl(texts23) == 174
    C.add_roles(t)
    trial = t.drop(columns=["role_line", "role_match", "gender"]).copy()
    for tcp in texts23:
        k = deep_by_tcp.k[tcp]
        trial.loc[trial.TCP == tcp, "roles"] = entry.roles[k] if k in entry.index else np.nan
    C._ROLE_CACHE.clear()                          # empties the cache of role lists (not needed since it is kept by text id and list)
    C.add_roles(trial)
    C._ROLE_CACHE.clear()

    def matched(tt, ids=None):
        c = tt[tt.clustered & tt.TCP.isin(ids)] if ids is not None else tt[tt.clustered]
        return int(c.role_line.notna().sum()), int((c.gender == "male").sum()), int((c.gender == "female").sum())

    now23, then23, now_all, then_all = matched(t, texts23), matched(trial, texts23), matched(t), matched(trial)
    assert now23 == (2, 1, 0) and then23 == (128, 49, 24), (now23, then23)
    assert now_all == (4655, 2187, 969) and then_all == (4781, 2235, 993), (now_all, then_all)
    no_entry = [tcp for tcp in texts23 if deep_by_tcp.k[tcp] not in entry.index]
    assert no_entry == ["A72473.21", "A72473.24"], no_entry
    print("trial, 23 texts, 174 clustered parts: matched to a role line", now23[0], "->", then23[0],
          "| with a gender", now23[1] + now23[2], "->", then23[1] + then23[2], f"({then23[1]} male, {then23[2]} female)")
    print("trial, all 6,466 clustered parts: matched to a role line", now_all[0], "->", then_all[0],
          "| with a gender", now_all[1] + now_all[2], "->", then_all[1] + then_all[2])
    print("texts of the 23 whose entry is not in the match file:", no_entry)
    # genre and company of the record now joined, against the DEEP file's row for the text itself
    g_now, c_now = t.groupby("TCP", sort=False).genre.first(), t.groupby("TCP", sort=False).company.first()
    same_kind = [tcp for tcp in wrong_record if C.genre_class(g_now[tcp]) == C.genre_class(deep_by_tcp.genre_brit_display[tcp])]
    print("of the 16, genre of the same kind as the text's own entry:", len(same_kind),
          "| others:", [(tcp, g_now[tcp], deep_by_tcp.genre_brit_display[tcp]) for tcp in wrong_record if tcp not in same_kind])
    print("company now and by the DEEP file:", [(tcp, c_now[tcp], deep_by_tcp.company_first_performance_brit_display[tcp]) for tcp in wrong_record
                                                 if c_now[tcp] != deep_by_tcp.company_first_performance_brit_display[tcp]])
    assert len(same_kind) == 12
    assert (g_now["A72473.24"], c_now["A72473.24"], int(P.clustered["A72473.24"])) == ("Comedy", "Queen Henrietta Maria's Men", 14)
    assert (c_now["A72473.23"], deep_by_tcp.company_first_performance_brit_display["A72473.23"], int(P.clustered["A72473.23"])) == \
        ("King's Men", "Queen Henrietta Maria's Men", 17)

    # ---- 6. clustered texts without a role list whose entry, by the DEEP file, is in the match file
    def same_title(tcp, k):
        a = [w for w in tokens(deep_by_tcp.item_title[tcp]) if len(w) >= 4]
        b = [w for w in tokens(entry.title[k]) if len(w) >= 4]
        return any(x.startswith(y) or y.startswith(x) for x in a for y in b)

    empty = P.roles.fillna("").astype(str).str.strip() == ""
    bare_all = [tcp for tcp in P.index if P.clustered[tcp] > 0 and empty[tcp]]
    assert len(bare_all) == 58 and cl(bare_all) == 555, (len(bare_all), cl(bare_all))
    named = [tcp for tcp in bare_all if tcp in deep_by_tcp.index and deep_by_tcp.k[tcp] in entry.index]
    # a row of the DEEP file with a number in the author field carries the number of another entry (check 3)
    ragged = [tcp for tcp in named if re.fullmatch(r"\d+(\.0)?", str(deep_by_tcp.authors_display[tcp]).strip())]
    could = [tcp for tcp in named if tcp not in ragged]
    assert ragged == ["A07979"] and [tcp for tcp in named if not same_title(tcp, deep_by_tcp.k[tcp])] == ragged, ragged
    others = sorted(set(could) - set(left_bare))
    folio = [x for x in others if x.startswith("A11954.")]
    print("clustered texts without a role list:", len(bare_all), "| parts:", cl(bare_all))
    print("of these, the DEEP file names an entry that the match file holds, with a title word in common:", len(could),
          "| the 7 of check 1 and", len(others), "others, parts:", cl(others), "| First Folio texts among them:", len(folio), "parts:", cl(folio))
    print("left out, number in the author field of the DEEP file:", ragged)
    assert set(left_bare) <= set(could) and len(could) == 25 and len(others) == 18 and cl(others) == 182
    assert len(folio) == 7 and cl(folio) == 129, folio

    # ---- 7. the correction of the 23 texts, applied when the table is loaded (PROVENANCE_LOG Entry 022)
    import build_record_corrections as B
    built = json.loads(json.dumps(B.build()))                  # made again from the source files
    stored = json.loads(C.RECORDS.read_text(encoding="utf-8"))
    assert stored == built, "data/catalogue_record_corrections.json is not what the source files give"
    assert sorted(stored["corrections"]) == sorted(texts23), "the file lists other texts than the 23 of check 1"
    tc = C.load()[0].copy()                                    # the table as the site and the case studies load it
    C._ROLE_CACHE.clear()
    C.add_roles(tc)
    C._ROLE_CACHE.clear()
    assert (tc.character_id.values == t.character_id.values).all()
    assert (tc.cluster.values == t.cluster.values).all() and (tc.clustered.values == t.clustered.values).all()
    assert np.array_equal(tc.x.values, t.x.values, equal_nan=True) and np.array_equal(tc.y.values, t.y.values, equal_nan=True)
    rest = ~tc.TCP.isin(texts23).values
    for c in t.columns:                                        # every other text is as it was
        a, b = t[c][rest], tc[c][rest]
        assert ((a == b) | (a.isna() & b.isna())).all(), c
    fills = json.load(open(C.config.DATA_DIR / "manual_metadata_fills.json", encoding="utf-8"))["fills"]
    with_fill = [x for x in texts23 if (fills.get(x) or {}).get("title")]
    assert len(with_fill) == 10                                # their titles were approved in Entry 005 and stay
    squeeze = lambda v: re.sub(r"\s+", " ", str(v)).strip()
    for tcp in texts23:
        d, r = deep_by_tcp.loc[tcp], tc[tc.TCP == tcp].iloc[0]
        assert r.title == (fills[tcp]["title"] if tcp in with_fill else d.item_title), tcp
        assert str(r.date_first_performance) == d.date_first_performance and r.authors_display == d.authors_display, tcp
        y = re.search(r"\d{4}", d.date_first_performance)
        assert y is not None and int(r.yg) == int(y.group()), tcp
        if d.k in entry.index:
            e = entry.loc[d.k]
            assert r["roles"] == e["roles"] and r["plot"] == squeeze(e["plot"]), tcp
            assert r["Stage Directions and Speech Prefixes"] == e["Stage Directions and Speech Prefixes"], tcp
            assert r.genre == d.genre_brit_display and r.company == d.company_first_performance_brit_display, tcp
        else:                                                  # not in the catalogue: no roles, no plot; genre of the DEEP row
            assert pd.isna(r["roles"]) and pd.isna(r["plot"]) and r.genre == d.genre_annals_display and r.company == "Unacted", tcp
    assert matched(tc, texts23) == then23 and matched(tc) == then_all
    titles_new = sorted(x for x in texts23 if tc.title[tc.TCP == x].iloc[0] != t.title[t.TCP == x].iloc[0])
    assert len(titles_new) == 13 and all(x.startswith("A72473") for x in titles_new) and cl(titles_new) == 67
    dated_new = [x for x in texts23 if pd.isna(P.yg[x])]
    assert sorted(dated_new) == left_bare                     # the 7 texts without a record had no date in the case studies
    year_moves = {x: (int(P.yg[x]), int(tc.yg[tc.TCP == x].iloc[0])) for x in wrong_record
                  if int(P.yg[x]) != int(tc.yg[tc.TCP == x].iloc[0])}
    assert len(year_moves) == 14 and sorted(x for x, (a, b) in year_moves.items() if a // 10 != b // 10) == sorted(off), year_moves
    print("correction: the file agrees with the source files; 23 texts;", len(titles_new), "titles change (", cl(titles_new), "parts );",
          len(with_fill), "titles of Entry 005 stay;", len(dated_new), "texts get a date of first performance;",
          len(year_moves), "of the 16 get another year, 2 of them another decade")
    print("correction, loaded table: matched to a role line", matched(tc, texts23)[0], "of", cl(texts23),
          "| with a gender", sum(matched(tc, texts23)[1:]), "| all clustered parts with a gender", sum(matched(tc)[1:]))
    return locals()


if __name__ == "__main__":
    main()
