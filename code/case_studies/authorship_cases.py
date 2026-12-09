"""Shared reporting and sensitivity checks for RQ49–53 (strand M)."""
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd

import common as C
import pieces

# Entry 023 and pieces.other_language(): fixed on the published set of texts.
OTHER_LANGUAGE = {"A09214", "A11911"}
RULES = "843df08724b9"


def samples(t):
    flags = pieces.prefix_check()
    return {
        "All eligible": t[t.clustered],
        "Omit flagged parts": t[t.clustered & ~t.character_id.isin(flags["parts"])],
        "Omit flagged plays": t[t.clustered & ~t.TCP.isin(flags["texts"])],
        "English texts": t[t.clustered & ~t.TCP.isin(OTHER_LANGUAGE)],
    }


def boot_mean(values, strata=None, seed=51):
    """Equal weight per play, sampling separately inside each supplied stratum."""
    values = np.asarray(values, float)
    if not len(values):
        return (np.nan, np.nan)
    strata = np.zeros(len(values), int) if strata is None else np.asarray(strata)
    rng = np.random.default_rng(seed)
    draws = np.zeros(2000)
    for key in sorted(set(strata)):
        block = values[strata == key]
        draws += rng.choice(block, size=(len(draws), len(block))).sum(axis=1)
    return np.quantile(draws / len(values), [.025, .975])


def fmt(x, digits=3):
    return f"{x:.{digits}f}" if pd.notna(x) else "—"


def interval(bounds):
    return " to ".join(fmt(x) for x in bounds)


def write_data(script, frame):
    filename = Path(script).stem + ".csv"
    frame.to_csv(C.OUT_DIR / filename, index=False, float_format="%.6f")
    return filename


def excerpt(t, cid, phrase, n=23):
    q = C.speech(t, cid, n_words=n, contains=phrase)
    assert q and q.startswith(phrase), (cid, phrase)
    return f"<blockquote>{escape(q)}…<cite>{C.who(t, cid)}</cite></blockquote>"


def publish(script, question, title, answer, sections, checks, rating, reason, csv, route):
    slug = Path(script).stem.replace("_", "-")
    rows = [("Evidence", checks[0]), ("Coverage and controls", checks[1]),
            ("Interpretive limit", checks[2])]
    body = (f'<div class="finding"><b>Finding.</b> {answer} {C.tag("new")}</div>'
            + sections + '<h2>Use the site</h2><p>' + route + '</p>'
            + '<h2>Strength of the case</h2>' + C.strength_table(rows, (rating, reason))
            + '<h2>Reproduce the results</h2><p>Run <code>python code/case_studies/'
            + Path(script).name + '</code> against the recorded corpus. '
            + f'The rules were committed before the tests in <a href="https://github.com/hkim1596/early-modern-drama-character-clustering/commit/{RULES}">{RULES}</a>. '
            + f'Download the <a href="{csv}">analysis rows (CSV)</a>. '
            + 'The prefix checks omit affected parts or whole plays using the published '
            + '<a href="speech_prefix_check.csv">speech-prefix audit</a>. The English-text check omits '
            + '<i>Pedantius</i> and the bilingual <i>Hercules Furens</i>.</p>')
    # Wide numeric tables scroll within the text column on small screens.
    body = body.replace("<table>", '<div style="max-width:100%;overflow-x:auto"><table>').replace(
        "</table>", "</table></div>")
    C.page(slug, title, question, body, question)
    print(question, rating, answer)
