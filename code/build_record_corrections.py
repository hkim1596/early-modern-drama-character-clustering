"""Build data/catalogue_record_corrections.json: the catalogue records of 23 texts,
corrected when the table is loaded (PROVENANCE_LOG Entry 022; approved by Heejin on
2026-12-08).

What is wrong
  The site's table joins each catalogue entry to one text by the text id written in
  data/british_drama_matched_manual.xlsx (the "match file"). Seventeen of those ids name
  the wrong item of a collected volume (code/case_studies/check_records.py, check 1).
  So 16 texts carry the record of another work of the same volume, and 7 texts have no
  record, because theirs is joined to another text.

The rule of the correction
  data/deep_tcp_british_drama.xlsx (the "DEEP file") has one row for each of the 23 texts.
  That row names the right catalogue entry and already carries its title, roles, plot and
  stage directions. Each text takes its own row of the DEEP file:
    1. every column of the table that is a column of the DEEP file takes the value of the
       DEEP file's row for the text;
    2. the catalogue title (column "title") takes the row's "bd_title";
    3. the plot is written with single spaces, as stage 02 writes every plot;
    4. the marker "not in BritDrama" counts as empty (two texts, Mortimer His Fall and
       The Sad Shepherd, have no catalogue entry: they take the title, author, date and
       genre of their DEEP rows and have no roles and no plot);
    5. three columns that record the earlier join of the entry (brit_drama_number_deep,
       deep_match_count, deep_match_status) take the values of the entry's row in
       data/metadata.xlsx; three others (stc_deep, TCP_deep, EEBO) are empty, as they are
       for the other items of these volumes.
  No value is typed by hand. Every value in the output is read from the three files.

What this script does not do
  It changes no source file, no vector and no cluster. It writes one file,
  data/catalogue_record_corrections.json. utils.apply_record_corrections applies that file
  when stages 06 and 07 and the case studies read the table. The titles approved in
  Entry 005 (data/manual_metadata_fills.json) are left as they are and still take
  precedence on the site; ten of the 23 texts have one.

Checks made here (the script stops if one fails)
  - the 23 texts are those of check 1 of check_records.py (docs/case-studies/record_check.csv,
    which that script writes from the source files and the table as stage 04 wrote it; the
    evidence given for each text in the output is taken from that file);
  - the DEEP file has exactly one row for each of them;
  - for the 21 texts with an entry, title, roles, plot and stage directions of the DEEP
    row are those of the match file's entry with the same number;
  - the way values are written is the way the table holds them: for the texts of the table
    that are joined to the right entry, the same rule gives back the values the table has
    (the columns and texts where the table describes another printing are counted and
    printed).

Usage:  python code/build_record_corrections.py            # writes the file
        python code/build_record_corrections.py --check    # compares with the file, writes nothing
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys

import numpy as np
import pandas as pd

import config

DATA = config.DATA_DIR
OUT = DATA / "catalogue_record_corrections.json"
TABLE = DATA / f"cluster_xy_table__{config.CLUSTER_TABLES[0]}.csv"
CHECK_CSV = config.RESULTS_DIR / "case-studies" / "record_check.csv"
MARKER = "not in BritDrama"
WRONG, BARE = "record of another work", "no record: its entry is joined to another text"

# The 23 texts (16 with the record of another work, 7 without a record), as found by check 1.
TEXTS = ("A04633.2", "A04633.3", "A16527.1", "A16527.3", "A16527.4",
         "A72473.4", "A72473.5", "A72473.6", "A72473.7", "A72473.8", "A72473.9", "A72473.10", "A72473.11", "A72473.12",
         "A72473.14", "A72473.15", "A72473.16", "A72473.19", "A72473.20", "A72473.21", "A72473.22", "A72473.23", "A72473.24")
JOIN_COLS = ("brit_drama_number_deep", "deep_match_count", "deep_match_status")     # from the entry's row in metadata.xlsx
EMPTY_COLS = ("stc_deep", "TCP_deep", "EEBO")                                       # empty for items of these volumes


def number(v) -> str:
    """A catalogue number as text: '1810' for 1810, 1810.0 or '1810'."""
    return re.sub(r"\.0$", "", str(v).strip())


def collapse_ws(s):
    """As stage 02 (02_build_character_documents.collapse_ws)."""
    return re.sub(r"\s+", " ", s).strip() if isinstance(s, str) else s


def missing(v) -> bool:
    return v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and v.strip() == "") or v is pd.NA


def as_in_table(v, is_number: bool):
    """A value read from a source file, in the form the table holds it: a number for a
    number column; otherwise text, as pandas writes the cell to the csv file."""
    if missing(v):
        return None
    if is_number:
        return float(v)
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return str(float(v))
    return str(v)


def same(a, b) -> bool:
    if missing(a) and missing(b):
        return True
    if missing(a) or missing(b):
        return False
    if isinstance(a, float) or isinstance(b, (float, np.floating)):
        try:
            return float(a) == float(b)
        except (TypeError, ValueError):
            return False
    return str(a) == str(b)


def build():
    table = pd.read_csv(TABLE, low_memory=False)
    deep = pd.read_excel(DATA / "deep_tcp_british_drama.xlsx")
    match = pd.read_excel(DATA / "british_drama_matched_manual.xlsx")
    meta = pd.read_excel(DATA / "metadata.xlsx")
    assert len(deep) == 769 and len(match) == 467 and len(meta) == 467 and len(table) == 9638
    meta_cols = [c for c in table.columns if c in meta.columns]            # the 119 columns stage 02 joined to the texts
    assert len(meta_cols) == 119 and set(meta.columns) == set(meta_cols)
    deep_cols = [c for c in meta_cols if c in deep.columns]
    other = [c for c in meta_cols if c not in deep_cols]
    assert len(deep_cols) == 112 and other == ["title", "deep_match_count", "deep_match_status", "stc_deep", "TCP_deep", "EEBO",
                                               "brit_drama_number_deep"], other
    is_number = {c: pd.api.types.is_numeric_dtype(table[c]) for c in meta_cols}
    for d in (deep, match, meta):
        d["k"] = d["brit_drama_number"].map(number)
    P = table.drop_duplicates("TCP").set_index("TCP", drop=False)           # one row per text, as the table has it now

    # ---- the 23 texts are those of check 1
    chk = pd.read_csv(CHECK_CSV, dtype=str).fillna("")
    chk = chk[chk.kind.isin([WRONG, BARE])].set_index("text")
    assert sorted(chk.index) == sorted(TEXTS) and (chk.kind == WRONG).sum() == 16 and (chk.kind == BARE).sum() == 7

    def record_of(tcp, d, join=True):
        """The record of one text from its row d of the DEEP file: {column: value}. With join=False the three columns
        of the earlier join are left out (used only by the test of the rule below)."""
        rec = {}
        for c in deep_cols:
            v = d[c]
            if isinstance(v, str) and v.strip() == MARKER:
                v = None
            if c == "plot":
                v = collapse_ws(v)
            rec[c] = as_in_table(v, is_number[c])
        rec["title"] = as_in_table(d["bd_title"], is_number["title"])
        if not join:
            return rec
        e = meta[meta.k == d.k]
        assert len(e) <= 1, (tcp, d.k)
        for c in JOIN_COLS:
            rec[c] = as_in_table(e.iloc[0][c], is_number[c]) if len(e) else None
        for c in EMPTY_COLS:
            rec[c] = None
        assert rec["TCP"] == tcp and set(rec) == set(meta_cols)
        return rec

    # ---- the rule gives back the table for the texts that are joined to the right entry
    one_row = deep.TCP.value_counts()
    tested, differ, by_text = 0, collections.Counter(), collections.Counter()
    for tcp, row in P.iterrows():
        if tcp in TEXTS or missing(row.deep_match_status) or one_row.get(tcp, 0) != 1:
            continue
        d = deep[deep.TCP == tcp].iloc[0]
        if d.k != number(row.brit_drama_number):
            continue
        tested += 1
        rec = record_of(tcp, d, join=False)
        for c in deep_cols + ["title"]:
            if c != "stc" and not same(rec[c], row[c]):
                differ[c] += 1
                by_text[tcp] += 1
    # Texts where a value differs: the table has, for these, the DEEP columns of another printing of the work (the join
    # took the first row of the DEEP file with the entry's number), or the row of the DEEP file is ragged (Entry 019).
    print(f"rule tested on {tested} texts joined to the right entry: {tested - len(by_text)} give back every value of the table;",
          f"{len(by_text)} differ in some column:", dict(sorted(by_text.items())))
    assert tested == 431 and len(by_text) <= 20, (tested, len(by_text))
    clean = [c for c in deep_cols + ["title"] if c != "stc" and differ[c] == 0]
    print("columns that never differ:", len(clean), "of", len(deep_cols),
          "| among them:", [c for c in ("roles", "plot", "Stage Directions and Speech Prefixes", "title", "item_title", "date_first_performance",
                                         "genre_brit_display", "company_first_performance_brit_display", "authors_display") if c in clean])
    for c in ("roles", "plot", "Stage Directions and Speech Prefixes", "title"):
        assert differ[c] == 0, (c, differ[c])

    # ---- the corrections
    out = {}
    for tcp in TEXTS:
        rows = deep[deep.TCP == tcp]
        assert len(rows) == 1, (tcp, len(rows))
        d = rows.iloc[0]
        has_entry = d.k != MARKER
        e = match[match.k == d.k]
        assert len(e) == (1 if has_entry else 0), (tcp, d.k, len(e))
        if has_entry:                                   # the DEEP row carries the entry of the match file with its number
            e = e.iloc[0]
            for a, b in (("bd_title", "title"), ("roles", "roles"), ("plot", "plot"),
                         ("Stage Directions and Speech Prefixes", "Stage Directions and Speech Prefixes")):
                assert same(d[a], e[b]), (tcp, a)
        else:
            assert all(missing(d[c]) for c in ("bd_title", "roles", "plot", "Stage Directions and Speech Prefixes"))
        rec = record_of(tcp, d)
        now = P.loc[tcp]
        carried = None if missing(now.brit_drama_number) else {"catalogue_number": number(now.brit_drama_number),
                                                                "title": str(now.item_title)}
        kind = chk.kind[tcp]
        assert (carried is None) == (kind == BARE)
        changed = sorted(c for c in meta_cols if c != "TCP" and not same(rec[c], now[c]))
        out[tcp] = {
            "title": str(d.item_title),
            "catalogue_number": d.k if has_entry else None,
            "kind": "carried the record of another work" if kind == WRONG else "had no record",
            "carried": carried,
            "evidence": "Check of 2026-12-08 (docs/case-studies/record_check.csv). "
                        + (chk.finding[tcp] + " " + chk.evidence[tcp].capitalize() + ". " + chk.what_the_source_files_show[tcp]).strip().rstrip(".") + ".",
            "source": f"data/deep_tcp_british_drama.xlsx, row with TCP = {tcp}"
                      + (f" (catalogue entry {d.k})" if has_entry else " (marked there as not in the catalogue)"),
            "columns_changed": len(changed),
            "record": {c: v for c, v in rec.items() if v is not None},
        }
    assert len(out) == 23 and sum(v["catalogue_number"] is None for v in out.values()) == 2
    doc = {
        "_note": ("Catalogue records of 23 texts in three collected volumes (A72473, A04633, A16527), corrected when the table is "
                  "loaded. 16 texts carried the record of another work of the same volume and 7 had no record, because the "
                  "hand-made match file (data/british_drama_matched_manual.xlsx) names the wrong item of the volume for 17 "
                  "entries. Approved by Heejin 2026-12-08 (PROVENANCE_LOG Entry 022; decision card of 12:25 UTC: 'Each text "
                  "takes the record your DEEP file names, as a logged list applied on loading; clusters stay'). Applied by "
                  "utils.apply_record_corrections in stages 06 and 07 and in the case studies; source files, vectors, the set "
                  "of clustered texts and the clusters are NOT modified. Each text takes the values of its own row in "
                  "data/deep_tcp_british_drama.xlsx; 'record' holds every column of that row that has a value, in the form "
                  "the table holds it; a column of 'columns' that is not in 'record' is empty for the text. Built by "
                  "code/build_record_corrections.py, which reads the values from the source files and types none by hand; "
                  "checked by code/case_studies/check_records.py. The titles of Entry 005 "
                  "(data/manual_metadata_fills.json) still take precedence on the site."),
        "columns": meta_cols,
        "corrections": out,
    }
    return doc


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compare with the file in data/ and write nothing")
    args = ap.parse_args()
    doc = build()
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if args.check:
        assert OUT.exists(), f"{OUT} is missing"
        assert OUT.read_text(encoding="utf-8") == text, "the file in data/ is not what the source files give"
        print(f"{OUT.name}: agrees with the source files ({len(doc['corrections'])} texts)")
        return
    OUT.write_text(text, encoding="utf-8")
    for tcp, e in doc["corrections"].items():
        was = "no record" if e["carried"] is None else f"{e['carried']['catalogue_number']} {e['carried']['title']}"
        print(f"  {tcp:<10} {e['title'][:44]:<44} entry {str(e['catalogue_number']):<5} was: {was[:46]:<46} columns changed: {e['columns_changed']}")
    print(f"wrote {OUT} ({len(text):,} characters)")


if __name__ == "__main__":
    sys.exit(main())
