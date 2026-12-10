"""
hamlet_quarto_section.py — the section of the Shylock and Hamlet case study (rq06) that
sets the quarto of Hamlet printed in 1603 beside the Folio text.

The figures are read from docs/talks/character-types/data/hamlet_two_texts.csv, which
code/talk_character_types/hamlet_two_texts.py writes. Used by
code/case_studies/rq06_landmark_origins.py when the page is built, and by
code/add_hamlet_quarto.py to put the section into the published page.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "docs/talks/character-types/data/hamlet_two_texts.csv"
START, END = "<!--q1603-->", "<!--/q1603-->"
SRC_START, SRC_END = "<!--q1603src-->", "<!--/q1603src-->"

PARTS = [  # label, Folio part, quarto part
    ("Hamlet", "HAMLET", "HAMLET"), ("Laertes (Leartes)", "LAERTES", "LEARTES"),
    ("Ghost", "GHOST", "GHOST"), ("Queen (Gertrude, Gertred)", "GERTRUDE", "GERTRED"),
    ("King (Claudius)", "CLAUDIUS", "CLAUDIUS"), ("Horatio", "HORATIO", "HORATIO"),
    ("Polonius (Corambis)", "POLONIUS", "CORAMBIS"), ("Ophelia (Ofelia)", "OPHELIA", "OFELIA"),
]


def _ord(n: int) -> str:
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n:,}{suf}"


def section() -> str:
    if not CSV.exists():
        return ""
    d = pd.read_csv(CSV)

    def rank(test, later, measure, earlier="A04942::HIERONIMO"):
        r = d[d.test.str.startswith(test) & (d.later == later) & (d.earlier == earlier) & (d.measure == measure)]
        return int(r["rank"].iloc[0]), int(r["of"].iloc[0])

    rows = []
    for label, f, q in PARTS:
        fa, n = rank("Hieronimo for the parts of the Folio", f"A11954.32::{f}", "play-adjusted")
        fu, _ = rank("Hieronimo for the parts of the Folio", f"A11954.32::{f}", "unadjusted")
        qa, _ = rank("Hieronimo for the parts of the quarto", f"A11959::{q}", "play-adjusted")
        qu, _ = rank("Hieronimo for the parts of the quarto", f"A11959::{q}", "unadjusted")
        rows.append(f"<tr><td>{label}</td><td class='num'>{fa:,}</td><td class='num'>{qa:,}</td>"
                    f"<td class='num'>{fu:,}</td><td class='num'>{qu:,}</td></tr>")
    f89a, n89 = rank("Hieronimo for Hamlet, among", "A11954.32::HAMLET", "play-adjusted")
    f89u, _ = rank("Hieronimo for Hamlet, among", "A11954.32::HAMLET", "unadjusted")
    q89a, _ = rank("Hieronimo for Hamlet, among", "A11959::HAMLET", "play-adjusted")
    q89u, _ = rank("Hieronimo for Hamlet, among", "A11959::HAMLET", "unadjusted")
    fa, n = rank("Hieronimo for the parts of the Folio", "A11954.32::HAMLET", "play-adjusted")
    qa, _ = rank("Hieronimo for the parts of the quarto", "A11959::HAMLET", "play-adjusted")

    def note(test, later, earlier):
        r = d[d.test.str.startswith(test) & (d.later == later) & (d.earlier == earlier)]
        return r.note.iloc[0].split("mean difference ")[1].replace("-", "−")

    g = "Groups the quarto Hamlet"
    mourn = note(g, "A11959::HAMLET", "Mourners, mothers & doleful voices")
    ghost = note(g, "A11959::HAMLET", "Ghosts, curses & horror voices")
    schem = note(g, "A11959::HAMLET", "Intriguers & schemers")
    s = "Short early text"
    m = "Mourners, mothers & doleful voices"
    ctl = ", ".join(f"{lab} {note(s, cid, m)}" for lab, cid in [
        ("Romeo", "A12010::ROMEO"), ("Juliet", "A12010::JULIET"),
        ("Warwick in <i>3 Henry VI</i>", "A10726::WARWICK"),
        ("Falstaff in <i>The Merry Wives of Windsor</i>", "A11983::FALSTAFF")])
    dt = d[d.test.str.startswith("Date from")].note.tolist()
    return f"""{START}
<h3 id="quarto-1603">Hamlet and Hieronimo in the quarto of 1603 and in the Folio <span class='status s-new'>new count</span></h3>
<p>The counts above use the Folio text of <i>Hamlet</i>, the one text of the play that was
clustered. The quarto printed in 1603 is also in the data. It is about half as long, and
scholars dispute when it was written and how it came to be printed. Its parts are now on the
site (<a href='../characters/A11959_HAMLET.html'>Hamlet in the quarto of 1603</a>), placed
after the groups were formed; see <a href='../methods.html#quarto-1603'>Methods</a>. The
table gives the rank of Hieronimo among the {n:,} earlier characters for each part, in both
texts. The same {n:,} characters are used for both texts, so the two columns can be compared.</p>
<table><tr><th>Part</th><th class='num'>Folio, play-adjusted</th><th class='num'>Quarto, play-adjusted</th><th class='num'>Folio, unadjusted</th><th class='num'>Quarto, unadjusted</th></tr>
{''.join(rows)}</table>
<ul>
<li><b>In the Folio text Hamlet is not the part nearest to Hieronimo.</b> In the play-adjusted
measure Laertes and the Ghost rank Hieronimo higher than Hamlet does. This recount gives
{_ord(fa)} for Hamlet where the table in part 4 gives 115th; two earlier characters are almost
tied at that place.</li>
<li><b>In the quarto Hamlet is the part nearest to Hieronimo.</b> Hieronimo is {_ord(qa)} for the
quarto's Hamlet and {_ord(fa)} for the Folio's. Among the {n89:,} characters earlier than 1589,
the year in which Nashe mentions a <i>Hamlet</i>, Hieronimo is {_ord(q89a)} for the quarto's
Hamlet ({_ord(q89u)} unadjusted) and {_ord(f89a)} for the Folio's ({_ord(f89u)} unadjusted).</li>
<li><b>The two Hamlets lean toward different groups.</b> Both are placed in
<a href='../cluster_11.html'>cluster 11</a>. Set against the Folio's Hamlet, the quarto's is
nearer to the members of Mourners, mothers &amp; doleful voices ({mourn}) and of Ghosts, curses
&amp; horror voices ({ghost}), and further from Intriguers &amp; schemers ({schem}). The figures
are differences in mean likeness, in hundredths.</li>
<li><b>Other short early texts do not shift this way.</b> The same comparison toward the
mourners' group gives {ctl}. So the shift is not what a shorter text does in general.</li>
<li><b>The comparison cannot date the quarto.</b> A test that dates a play from its ten most
similar plays has a {dt[0].replace('error', 'error of')} on plays of known date, and it puts the Folio text at {dt[1].split()[-1]}
and the quarto at {dt[2].split()[-1]}. The count therefore does not say whether the quarto is
Shakespeare's early version, as Terri Bourus and Gary Taylor argue, or a later shortened or
reported text, and it does not say who wrote the <i>Hamlet</i> of 1589.</li>
</ul>
<p class='muted'>Figures: <a href='../talks/character-types/data/hamlet_two_texts.csv'>hamlet_two_texts.csv</a>,
written by <code>code/talk_character_types/hamlet_two_texts.py</code>. The placement of the
quarto's parts: <code>data/hamlet_quarto_placement.csv</code>.</p>
{END}
"""


def sources_item() -> str:
    if not CSV.exists():
        return ""
    return (f"{SRC_START}<li>The quarto of 1603: Terri Bourus, <i>Young Shakespeare's Young Hamlet: Print, "
            "Piracy, and Performance</i> (Palgrave Macmillan, 2014); Terri Bourus, ed., \"Canonizing Q1 "
            "<i>Hamlet</i>\", <i>Critical Survey</i> 31.1/2 (2019). The counts for the two texts are made by "
            "<code>code/talk_character_types/hamlet_two_texts.py</code> from the same data and with the same "
            f"measures as the rest of this page.</li>{SRC_END}\n")
