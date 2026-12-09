"""Presentation and documented corpus exclusions shared by RQ44–48."""
import numpy as np
import pandas as pd

import common as C
import pieces

LANGUAGE_TEXTS = {"A09214", "A11911"}  # pieces.other_language(), Entry 023


def samples(frame):
    affected = pieces.prefix_check()
    english = ~frame.TCP.isin(LANGUAGE_TEXTS)
    return {
        "All parts": frame,
        "English texts": frame[english],
        "Unaffected parts, English": frame[english & ~frame.character_id.isin(affected["parts"])],
        "Unaffected texts, English": frame[english & ~frame.TCP.isin(affected["texts"])],
    }


def compare_table(headers, rows):
    return C.table(headers, rows, num=tuple(range(1, len(headers))))


def fnum(x, digits=3):
    return f"{x:.{digits}f}" if np.isfinite(x) else "—"


def speech_texts():
    path = C.config.DATA_DIR / "character_documents.csv"
    if not path.exists():
        path = path.with_suffix(".csv.gz")
    return pd.read_csv(path, usecols=["character_id", "speech_text"], keep_default_na=False).set_index("character_id").speech_text


def quote(text):
    return f"<blockquote>{C.esc(text)}</blockquote>"


def write_study(num, slug, title, finding, body, verdict, grounds, csv, csv_description):
    notes = (
        "<h2>Reproduce this reading</h2>"
        f"<p>From <code>code/case_studies/</code>, run <code>python {slug.replace('-', '_')}.py</code>. "
        "The script reads the published cluster table, the catalogue corrections and the July 2026 speech corpus. "
        f"<a href='{csv}'>{csv_description}</a>. The rules were committed before the analysis "
        "in <code>83cdcbb43</code>.</p>"
    )
    body = (f"<div class='finding'>{C.tag('new')} {finding}</div>" + body
            + "<h2>Strength of the case</h2>" + C.strength_table(grounds, (verdict, finding)) + notes)
    C.page(slug, title, f"RQ{num}", body, num)
    print(f"RQ{num}: {verdict}. {finding}")


def modern_speeches(parts):
    """Yield each part and its modernized speech turns with the original XML boundaries."""
    from collections import defaultdict
    import playorder as P
    docs, originals = P.read_tables()
    speeches = P.all_speeches(docs.TCP.unique())
    by_name = {}
    for tcp, items in speeches.items():
        groups = defaultdict(list)
        for speech in items:
            groups[speech["speaker"]].append(speech)
        by_name[tcp] = groups
    ids = set(parts.character_id)
    for r in docs[docs.character_id.isin(ids)].itertuples():
        turns = [s for name in r.raw_names.split(" | ") for s in by_name[r.TCP].get(name, [])]
        old = originals[r.TCP,r.normalized_name]
        assert " ".join(s["body"] for s in turns) == old
        modern = r.speech_text.split()
        original = old.split()
        aligned = P.pairs([P.fold(w) for w in original],[P.fold(w) for w in modern])
        positions = P.project(aligned,len(original),len(modern))
        # Pairs and project use the same original-to-modern alignment as playorder.part_layout.
        stops = np.searchsorted(positions, np.cumsum([s["n"] for s in turns]))
        assert len(stops) and stops[-1] == len(modern)
        starts = np.r_[0, stops[:-1]]
        yield r, [" ".join(modern[a:b]) for a,b in zip(starts,stops)]
