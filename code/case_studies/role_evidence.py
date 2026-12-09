"""Shared catalogue classifications, exclusions and page output for strand J."""

from __future__ import annotations

import re
from functools import lru_cache
from html import escape

import numpy as np
import pandas as pd

import common as C
import pieces
from rq28_service_and_genre import rank_of, SKIP


# Only descriptions of the person, stopping before another person or a change of role.
def own_words(line):
    if not isinstance(line, str):
        return ""
    first = line.split(";")[0]
    first = re.split(
        r"\b(?:who|whom|whose|and later|also called|also known|formerly|poses|disguised)\b",
        first,
        maxsplit=1,
        flags=re.I,
    )[0]
    # OCR sometimes joins the beginning of a second role to the first entry.
    next_role = re.search(
        r"(?<=\s)(?:A|An|The|Sir|Lord|Lady|Master|Mistress)\s+"
        r"(?:[a-z]+[A-Z]\w*|[A-Z][a-z]*[A-Z]+\w*)",
        first,
    )
    if next_role:
        first = first[: next_role.start()]
    first = re.sub(r"\b[\w-]+[’']s\b", " ", C._POSS.sub(" ", first))
    phrases = [
        c
        for c in first.split(",")
        if not SKIP.search(c) and not re.search(r"\b(?:perhaps|possibly|probably|may be|might be)\b", c, re.I)
    ]
    return " ".join(
        re.split(r"\b(?:of|to|in|with|for|under|by)\b", C._POSS.sub(" ", c), maxsplit=1, flags=re.I)[0]
        for c in phrases
    ).lower()


def one_class(text, categories):
    hits = [cat for cat, terms in categories.items() if re.search(r"\b(?:" + terms + r")\b", text)]
    return hits[0] if len(hits) == 1 else None


AGE = {
    "young": "young|youth|boy|girl|child|infant|adolescent|teenager",
    "older": "old|elderly|aged|ancient man|ancient woman",
}
WORK = {
    "military": "soldier|captain|lieutenant|corporal|sergeant|general|commander|ensign",
    "religious": "priest|friar|monk|abbot|abbess|nun|bishop|archbishop|cardinal|parson|chaplain",
    "learned or professional": "scholar|doctor|physician|lawyer|attorney|surgeon|schoolmaster|scrivener",
    "trade or craft": "merchant|goldsmith|tradesman|shoemaker|tailor|smith|carpenter|weaver|vintner|miller|butcher|baker|cobbler|pedlar|apothecary|bookseller|haberdasher",
}


@lru_cache(maxsize=1)
def corpus():
    t, spaces, names = C.load()
    t = C.add_roles(t.copy())
    t = t[t.clustered].copy()
    # Eight role lists are known mismatches, recorded in the site's audit.
    wrong = t.TCP.isin(pieces.wrong_records())
    t.loc[wrong, ["role_line", "roles"]] = None
    t.loc[wrong, "gender"] = "unknown"
    t["gender"] = t.gender.replace("unknown", None)
    t["own"] = t.role_line.map(own_words)
    t["age"] = t.own.map(lambda s: one_class(s, AGE))
    t["occupation"] = t.own.map(lambda s: one_class(s, WORK))
    t["rank"] = [rank_of(line, name) for line, name in zip(t.role_line, t.normalized_name)]
    t["perf"] = C._year(t.date_first_performance).where(lambda y: y.between(1400, 1700))
    t["decade"] = (t.perf // 10) * 10
    return t, spaces, names


def samples(t):
    check = pieces.prefix_check()
    # These two text IDs were established and published by pieces.other_language() in Entry 023.
    return {
        "All eligible parts": t,
        "Without affected parts": t[~t.character_id.isin(check["parts"])],
        "Without affected texts": t[~t.TCP.isin(check["texts"])],
        "Without partly non-English texts": t[~t.TCP.isin(["A09214", "A11911"])],
    }


def holm(ps):
    v = np.asarray(ps, dtype=float)
    order = np.argsort(np.where(np.isfinite(v), v, 1.0))
    adjusted = np.full(len(v), np.nan)
    largest = 0.0
    for j, i in enumerate(order):
        if np.isfinite(v[i]):
            largest = max(largest, min(1.0, (len(v) - j) * v[i]))
            adjusted[i] = largest
    return adjusted


def display(v):
    if v is None or (isinstance(v, (int, float, np.number)) and not np.isfinite(v)):
        return "—"
    if isinstance(v, (float, np.floating)):
        return f"{v:.3f}"
    return escape(str(v))


def frame(d, columns):
    content = C.table(
        columns, [[display(v) for v in row] for row in d[columns].itertuples(index=False, name=None)]
    )
    return f'<div style="overflow-x:auto" tabindex="0" aria-label="Scrollable results table">{content}</div>'


def example(t, row, note):
    return f"<p>{C.who(t, row.character_id)}. {escape(note)}</p>"


def speech_example(t, cid, quote, context):
    row = t.loc[t.character_id == cid].iloc[0]
    assert quote in C.speech(t, cid, n_words=int(row.n_words) * 2 + 200)
    _, _, names = corpus()
    return f"<p>{C.who(t, cid)}. {context} <q>{escape(quote)}</q> {C.clink(names, row.cluster)}.</p>"


def finish(
    number, slug, title, finding, reading, method, figure, table, example_html, caveat, data, criteria
):
    file = slug.replace("-", "_") + ".csv"
    data.to_csv(C.OUT_DIR / file, index=False, float_format="%.6g")
    figure = figure.replace("<svg ", '<div class="fig"><svg ', 1).replace("</svg>", "</svg></div>", 1)
    rating, explanation = finding
    body = (
        f'<div class="finding"><b>{escape(C.s7.EVIDENCE_LABELS[rating])}.</b> {explanation}</div>'
        f"<h2>The question in the criticism</h2><p>{reading}</p>"
        f"<h2>What was measured</h2><p>{method}</p>"
        f"<h2>Results {C.tag('new')}</h2>{figure}{table}"
        f"<h2>Reading the evidence</h2>{example_html}<p>{caveat}</p>"
        f'<p class="muted">The four runs use the published partition. They omit, in turn, individual parts '
        f"with known prefix problems, entire texts containing a prefix problem, and the two texts known "
        f"to contain substantial non-English speech. Catalogue-based labels exclude the previously "
        f"identified mismatched role lists. A dash marks insufficient or unavailable evidence. "
        f"For the shuffle tests, values of p between 0.02 and 0.10 lie near the decision threshold.</p>"
        f"<h2>Follow the comparison on the site</h2><p>Open a linked speaker above, find the quoted phrase under "
        f"Full speech, and follow the cluster link to inspect other parts grouped with it. The "
        f'<a href="../interactive_clusters__archetype.html">interactive map</a> shows their positions; '
        f'the <a href="{file}">analysis table (CSV)</a> gives the comparison and exclusions.</p>'
        f"<h2>Evidence and limits</h2>{C.strength_table(criteria, finding)}"
    )
    C.page(slug, title, f"RQ{number}", body, number)
    print(f"RQ{number}: {rating}: {explanation}")
