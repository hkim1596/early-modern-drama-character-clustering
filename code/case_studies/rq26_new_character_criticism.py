"""Case study — RQ26: Can this project be the quantitative wing of the "new character criticism"?

Builds docs/case-studies/rq26-new-character-criticism.html. Read-only with
respect to data/.

RQ26 is a framing question, and nothing on the page is a test. The page reports
  1. what the three sources named in the register say, quoted from pages that
     were read: Newman 2021, Nordlund 2017, Deutermann 2025;
  2. the record of the case studies published so far: the ratings in the index
     (CASE_STUDIES in 07_generate_site.py) and the scorecard of RQ25
     (docs/case-studies/rq25_scorecard.csv), counted here;
  3. statements of the register or of earlier pages that a later test changed.
     Each is checked against the text of the page as it is published, so that
     this page cannot fall out of step with the others;
  4. the share of Shakespeare's plays and parts in the corpus, counted here;
  5. one example of what a single vector for a part holds: Hamlet's similarity
     to the 25 cluster centres (counted here), with his margin and stability
     as RQ25 computed them (read from rq25_named_characters.csv). Hamlet is
     the longest of Shakespeare's parts in the corpus. He is not the longest
     part of all: three parts of The Spanish Bawd are longer, and the script
     checks both statements.

Run after the other case-study scripts: it reads their pages and two of
their tables.

Usage:  python code/case_studies/rq26_new_character_criticism.py
"""
from __future__ import annotations

import html
import re

import numpy as np
import pandas as pd

import common as C
from common import tag, clink, table

SLUG = "rq26-new-character-criticism"
HAMLET = "A11954.32::HAMLET"
ORDER = ["strong", "promising", "weak", "not yet testable", "framing"]
OUTCOMES = ["supported", "supported in part", "not supported", "not decided", "not tested", "cannot be tested yet",
            "a limit"]


def main():
    t, sp, names = C.load()
    m = t.clustered.values
    T = t[m].reset_index(drop=True)
    A = sp["adj"][m]

    # ---------------------------------------------------------------- the published record
    CS = C.s7.CASE_STUDIES
    slug_of = {e["rq"]: e["slug"] for e in CS}
    assert slug_of["RQ26"] == SLUG and len(CS) == len(slug_of)
    rq = lambda k: f"<a href='{slug_of[f'RQ{k}']}.html'>RQ{k}</a>"

    def published(k, *phrases):
        """Each phrase taken from a published page must still stand on it."""
        p = C.OUT_DIR / f"{slug_of[f'RQ{k}']}.html"
        assert p.exists(), f"RQ{k} is not built; run it first"
        txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8"))).split())
        for ph in phrases:
            assert ph in txt, f"RQ{k} no longer says: {ph}"

    published(2, "sit mainly in 11 Tosspots & tavern railers , not in 15 Devils, vices & grotesques")
    published(3, "Leading parts are as typical as other parts of the same length",
              "5 fall below the middle of their cluster and 4 above it", "Shakespeare's are slightly above average",
              "Such credits are 33 of Shakespeare's 710 characters")
    published(6, "The earlier finding that Hieronimo is Hamlet's closest ancestor does not hold in the current run",
              "22nd of 2,111")
    published(7, "Correction, 8 December 2026", "Lowered from promising on 8 December 2026",
              'Hamlet and Apemantus "have much in common" in their speech',
              'The first version of this finding called these characters "strongly generative"')
    published(12, "come from catalogued (mostly print) dates", "by about a decade less")
    published(17, "None of the six signatures the register recorded from the July 2026 run is secure on the current "
                  "partition")
    published(18, "he ranks 17 of 19 for range")
    published(20, "Correction, 8 December 2026", "The play's Falstaff figure is not close to Falstaff.",
              "he is the 10th nearest of the 4,407 later characters of other plays to the Falstaff of 1 Henry IV")
    published(24, "The parts under 150 words are 34% of all speaking parts")
    published(25, "the count of followers measures how central a part is and not how much it was imitated",
              "They have not been checked against the critics' texts for this page",
              "no group of Shakespeare's plays differs from the other plays of its years beyond chance")
    # the Methods page of the site (written by stage 07), read in the same way
    meth = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (C.OUT_DIR.parent / "methods.html").read_text(
        encoding="utf-8"))).split())
    # the sentence was reworded on 8 December 2026 (PROVENANCE_LOG Entry 021); this page reports both wordings
    assert "canonical protagonists are found at both ends of the scale" in meth, "the Methods page has changed"
    assert "protagonists are often low" not in meth, "the Methods page still has the old sentence"
    published(27, "That appearance comes from their number")
    published(28, "because that space takes out what the parts of one play share")

    strands = C.s7.STRANDS
    by_strand = {}
    for e in CS:
        by_strand.setdefault(e["strand"], []).append(e)
    tally = {v: sum(e["verdict"] == v for e in CS) for v in ORDER}
    assert sum(tally.values()) == len(CS)
    strand_rows = [(strands[k], str(len(v))) + tuple(str(sum(e["verdict"] == o for e in v) or "") for o in ORDER
                                                      if tally[o])
                   for k, v in by_strand.items()]
    strand_rows.append(("<b>All</b>", f"<b>{len(CS)}</b>") + tuple(f"<b>{tally[o]}</b>" for o in ORDER if tally[o]))
    first_rq, last_rq = CS[0]["rq"], CS[-1]["rq"]
    # every rating that occurs is named (a study rated "not yet testable" was first published in version 1.7.0)
    rating_words = ", ".join(f"{tally[o]} {o}" for o in ORDER if tally[o])
    MEANING = {"strong": "ready to cite", "promising": "a clear result that needs one more check",
               "weak": "no clear result", "not yet testable": "the data needed does not exist yet",
               "framing": "a conceptual question"}
    legend = " ".join(f"{o.capitalize()}: {MEANING[o]}." for o in ORDER if tally[o])
    index_txt = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", (C.OUT_DIR / "index.html").read_text(
        encoding="utf-8"))).split())
    for o in ORDER:                      # the meanings are those of the index page
        assert f"{o} ({MEANING[o]})" in index_txt, f"the index page no longer defines '{o}' in these words"

    SC = pd.read_csv(C.OUT_DIR / "rq25_scorecard.csv")
    assert len(SC) == 33 and set(SC.outcome) <= set(OUTCOMES)
    oc = {o: int((SC.outcome == o).sum()) for o in OUTCOMES}
    n_tested = sum(oc[o] for o in OUTCOMES[:4])
    assert n_tested == 21 and oc["cannot be tested yet"] == 7
    needs = SC[SC.outcome == "cannot be tested yet"]
    see = lambda v: "" if not isinstance(v, str) else " See " + ", ".join(
        rq(int(k)) for k in re.findall(r"RQ(\d+)", v)) + "."
    need_rows = [(str(r.number), C.esc(r.source), C.esc(r.proposition), C.esc(r.result) + see(r.tested_in))
                 for r in needs.itertuples()]
    n_not = oc["not supported"]
    oc_rows = [(o, str(oc[o]), ", ".join(str(k) for k in SC[SC.outcome == o].number)) for o in OUTCOMES]

    # ---------------------------------------------------------------- the corpus
    sh = T.author.map(lambda s: "Shakespeare, William" in C.author_names(s))
    n_plays, n_sh_plays = int(T.TCP.nunique()), int(T[sh].TCP.nunique())
    n_parts, n_sh_parts = len(T), int(sh.sum())
    assert n_sh_plays == 38
    doubt = T[T.author.fillna("").str.contains("Shakespeare") & ~sh]
    assert set(doubt.TCP) == {"A20951", "A21144"} and doubt.author.str.contains(r"Shakespeare, William \(\?\)").all()
    assert set(doubt.title) == {"Master Arden of Faversham in Kent", "The Reign of King Edward the Third"}
    print(f"plays {n_plays}, Shakespeare's {n_sh_plays}; parts {n_parts}, Shakespeare's {n_sh_parts}")

    # ---------------------------------------------------------------- Hamlet
    i = int(np.where(T.character_id.values == HAMLET)[0][0])
    sims = A[i] @ sp["centroids"].T
    order = np.argsort(-sims)
    assert int(order[0]) == int(T.cluster[i]) and abs(float(sims[order[0]]) - float(T.centroid_sim[i])) < 1e-3
    NC = pd.read_csv(C.OUT_DIR / "rq25_named_characters.csv").set_index("cid")
    h = NC.loc[HAMLET]
    assert abs(h.typ - float(T.centroid_sim[i])) < 1e-3
    ham_rows = [(clink(names, int(k)), f"{sims[k]:.2f}") for k in order[:5]] + \
               [(clink(names, int(order[-1])) + " (the least like)", f"{sims[order[-1]]:.2f}".replace("-", "&minus;"))]
    words = int(T.n_words[i])
    longer = T[T.n_words > words]
    assert words == int(T[sh].n_words.max()), "Hamlet is no longer the longest of Shakespeare's parts"
    assert len(longer) == 3 and set(longer.TCP) == {"A18331"}, "the parts longer than Hamlet have changed"
    bawd_row = t[t.TCP == "A18331"].iloc[0]
    assert bawd_row.genre == "Literary Tragicomedy" and "Mabbe, James, trans." in bawd_row.author \
        and int(bawd_row.yg) == 1631
    rank_all = int((T.n_words > words).sum()) + 1
    ape = T[(T.display_name.str.upper() == "APEMANTUS") & sh]
    assert len(ape) == 1 and int(ape.cluster.iloc[0]) == int(T.cluster[i])
    FAL1, FAL2 = NC.loc["A11966::FALSTAFF"], NC.loc["A11974::FALSTAFF"]
    assert FAL1.play == "1 Henry the Fourth" and FAL2.play == "2 Henry the Fourth"
    text = "".join(C.speech(t, HAMLET, 10 ** 6).split()).lower()

    def quote(q):
        assert "".join(q.replace(" / ", " ").split()).lower() in text, f"not in the corpus text: {q}"
        return q

    q1 = quote("To be, or not to be, that is the question")
    q2 = quote("Slanders Sir: for the satirical slave says here, that old men have grey beards; that their faces "
               "are wrinkled; their eyes purging thick amber, or plumtree gum")
    pct = lambda v: f"{v * 100:.0f}%"

    src_rows = [
        ("Harry Newman, &ldquo;Introduction: Character Beyond Shakespeare&rdquo; (2021)",
         "&ldquo;explicitly calls for it&rdquo;",
         "He argues that character criticism is too much centred on Shakespeare, and wants &ldquo;to diversify "
         "the aims and methodologies of new character criticism&rdquo; (p. 2). He names the digital humanities "
         "among the fields that the essays of the issue draw on (p. 2). He lists &ldquo;the value of scientific "
         "methodologies and data for the analysis of literature&rdquo; among the debates that are carried on "
         "through character (p. 3); his note to that phrase cites work on cognitive science (p. 18, n. 16). He "
         "does not call for quantitative study of character."),
        ("Marcus Nordlund, <i>The Shakespearean Inside</i> (2017)",
         "&ldquo;the proof-of-concept to scale&rdquo;",
         "A study of all the soliloquies and solo asides in Shakespeare's plays by &ldquo;a combination of "
         "computer-assisted quantitative analysis and traditional literary scholarship&rdquo; (p. 1). Each speech "
         "was coded by hand for a set of attributes, and the codes were counted (p. 2). The book covers "
         "Shakespeare only. Its principle is the one this project follows (quoted in part 6). Its unit is not: "
         "soliloquies are not marked in the corpus text, so its counts cannot be repeated here."),
        ("Allison K. Deutermann, &ldquo;The Persons of the Play: Falstaff and the Thickening of Dramatic "
         "Character&rdquo; (2025)",
         "&ldquo;shows the flagship venue wants the argument&rdquo;",
         "An article in <i>PMLA</i> on Falstaff as a singular figure and as a type that others repeat (p. 399). "
         "It argues from reading and from the history of the stage and of print. It does not ask for "
         f"quantitative work. Its claims can be put as tests, and {rq(25)} does so."),
    ]
    changed_rows = [
        ("The register", "Hieronimo is Hamlet's nearest earlier character (the first trial of the method).",
         f"He is the 22nd and the 115th of 2,111, by the two measures. {rq(6)}"),
        ("The cluster names", "Cluster 15 is named for devils and Vices.",
         f"The Vices of the interludes sit mainly in cluster 11, the tavern railers. {rq(2)}"),
        ("The register", "Some regions are born late (a median of about 1620 for the conjurers).",
         f"The late medians came from dates of printing. By dates of first performance the same clusters are "
         f"late by about ten years less. {rq(12)}"),
        ("The register", "Six authors each have a signature cluster.",
         f"None of the six is secure on the current clusters. {rq(17)}"),
        ("The register, and the site's Methods page until 8 December 2026", "Canonical protagonists are often "
         "low-typicality blends.",
         f"Leading parts are as typical as other parts of the same length. Of the nine canonical characters "
         f"that the register names, five stand below the middle of their cluster and four above it. {rq(3)} "
         f"The Methods page now says that canonical protagonists are found at both ends of the scale."),
        ("The site's Map and cluster pages", "Women's parts fill fewer clusters than men's, so their region looks "
         "narrower.", f"The appearance comes from their number. With equal numbers the two are equally wide. {rq(27)}"),
        ("The site's Map and cluster pages", "Parts of one kind of play, or of one decade, should sit together.",
         f"The play-adjusted space, in which the Map is drawn, takes out what the parts of one play share. Kind "
         f"and date belong mostly to the whole play and are seen in the unadjusted space. {rq(28)}"),
        (f"{rq(7)}, as first published", "The prototype score &ldquo;picks out a few strongly generative "
         "characters&rdquo;.",
         f"The score follows typicality, and a count that runs backward in time ranks the parts nearly the same "
         f"way. It shows how central a part is. The page is corrected and its rating lowered. {rq(25)}"),
        (f"{rq(20)}, as first published", "&ldquo;The play's Falstaff figure is not close to Falstaff&rdquo; "
         "(of <i>1 Sir John Oldcastle</i>).",
         f"The two Falstaffs are the 24th and the 48th of his 1,785 earlier characters, and he is the 10th "
         f"nearest of the 4,407 later characters of other plays to the Falstaff of <i>1 Henry IV</i>. The "
         f"sentence is corrected. {rq(25)}"),
    ]
    n_own = sum(1 for r in changed_rows if r[0].startswith(("The register", "The cluster names")))
    assert len(changed_rows) == 9 and n_own == 5

    NOTE = ("This page reports the other pages and tests nothing. One count that it gives changed: the priest Sir John "
            "is the 10th nearest of the 4,407 later characters of other plays to the Falstaff of <i>1 Henry IV</i>, "
            "where the page said 4,350. The ratings and the outcomes that it reports did not change.")

    body = f"""
<div class="finding"><b>Finding.</b> This is a framing question, and nothing on this page is a
test. The page reports what the sources say and what the case studies have shown so far. The
answer they allow is: in part. <b>What is gained</b> is one measure for every part of 150 words
or more in {n_plays} plays, of which {n_sh_plays} are Shakespeare's. With it, {n_tested} of the
33 propositions that the project's survey drew from the criticism have been tested, and
{len(CS)} case studies carry a rating ({rating_words}). The tests can fail: {len(changed_rows)}
statements of the register, of the site or of earlier case studies were corrected by later
tests.
<b>What is lost</b> is as plain. One vector for a part holds no order of speeches, no
addressee, no scene and no silence, so {oc['cannot be tested yet']} of the 33 propositions
cannot be tested with the present data. A named character is one point, and its values are not
stable. The site's Map needs three cautions that the case studies found. <b>The sources:</b>
the register says more than one of them does. Newman asks for character criticism beyond
Shakespeare and for more varied methods. He does not call for quantitative study.</div>
{C.records_note(NOTE, now=("of the 4,407 later characters",))}

<h2>1. Question and claim</h2>
<p><b>RQ26 (status OPEN, positioning):</b> "Can this project be the quantitative wing of the
'new character criticism'?" The register continues: "Newman (JEMCS 2021) explicitly calls for
it; Nordlund 2017 is the proof-of-concept to scale; Deutermann (PMLA 2025) shows the flagship
venue wants the argument. What does character criticism look like when its propositions become
falsifiable &mdash; and what is lost as well as gained?"</p>
<p><b>What this page does.</b> It checks the three sources against their pages. It counts the
record of the case studies. It lists what the method cannot reach. <b>Counts for the
claim:</b> the sources ask for work of this kind; propositions of the criticism can be tested,
and the tests are able to fail. <b>Counts against it:</b> the sources do not ask for it; the
tests need so many qualifications that they decide little; what the criticism cares about most
is out of reach.</p>
<p class="muted">Everything reported here was known before the page was written. It adds three
counts: the share of Shakespeare in the corpus, the tally of ratings, and Hamlet's similarity
to the cluster centres.</p>

<h2>2. Route through the site</h2>
<ol class="route">
<li><b>Case studies.</b> The <a href="index.html">index</a> gives the rating of every study.
{rq(25)} arranges them by the proposition of the criticism that each one tests.</li>
<li><b>Map and cluster pages</b>, read with three cautions (part 4): a small group looks
narrower than it is ({rq(27)}); kind and date are mostly taken out of the Map ({rq(28)}); a
part with many near neighbours is a central part, not a much imitated one ({rq(25)}).</li>
<li><b>Character pages.</b> One page and one vector for each part. The page for
{C.who(t, HAMLET)} is the example in part 5.</li>
</ol>

<h2>3. Case selection rule</h2>
<p>The sources are the three that the register names for this question. The record is every
case study published on the site, {first_rq} to {last_rq}, with the rating given in part 9 of
its page, and the scorecard of {rq(25)}. The counts of case studies and ratings on this page are
those of version {C.s7.SITE_VERSION} of the site; they change when further case studies are
published. The statements that later tests corrected are those
that a published page reports as not borne out; each is checked by the script against the text
of that page. The example in part 5 is the longest of Shakespeare's parts in the corpus.</p>

<h2>4. Results {tag('new')}</h2>
<h3>What the three sources say</h3>
{table(["Source", "The register says", "The text says"], src_rows)}
<p>The register is right about the direction and wrong about one source. The strongest support
for this project in Newman is not a call for numbers. It is his main argument: that character
criticism judges every writer by Shakespeare and seldom looks at the rest of the drama. A
measure that is the same for every part of every play answers that argument directly.
Nordlund's book is the nearer model, and it stops at Shakespeare.</p>

<h3>Shakespeare among the others</h3>
<p>{n_sh_plays} of the {n_plays} plays with clustered parts are Shakespeare's
({pct(n_sh_plays / n_plays)}), and {n_sh_parts:,} of the {n_parts:,} clustered parts
({pct(n_sh_parts / n_parts)}). Two plays that the site's author field gives to him with a
question mark, <i>Arden of Faversham</i> and <i>Edward III</i>, are not counted here
({len(doubt)} parts; {rq(3)} counts them and has 710 for him). Where the case studies have
set him beside the other dramatists, he has not stood apart. In range he is the 17th of 19
authors: two of his characters from different plays are slightly closer to each other than two
characters of most other authors ({rq(18)}). His characters are slightly more typical of their
clusters than the average, not less ({rq(3)}). His casts are more differentiated from 1595
than before, at the edge of chance; other authors' casts rise over the same years, and no group
of his plays differs from the other plays of its years beyond chance ({rq(25)}). These are
answers to a question that, on Newman's account, is seldom asked: where Shakespeare stands
among the other dramatists.</p>

<h3>What became testable</h3>
{table(["Strand of the register", "Case studies"] + [o for o in ORDER if tally[o]], strand_rows, num=tuple(range(1, 2 + sum(1 for o in ORDER if tally[o]))))}
<p class="muted">Ratings as given in part 9 of each page and defined on the
<a href="index.html">index</a>. {legend}</p>
{table(["Outcome in the scorecard of RQ25", "Propositions", "Numbers"], oc_rows, num=(1,))}
<p>{n_tested} of the 33 propositions have been tested. The propositions that hold are about
the whole system: regions of manner with typical centres and soft borders, ordered by rank,
gender and stage task. The propositions that do not hold are mostly about single great
characters and about Shakespeare as an exception ({rq(25)}).</p>

<h3>Statements that later tests corrected</h3>
{table(["Where it stood", "The statement", "What the test found"], changed_rows)}
<p>This list is the practical meaning of "falsifiable" here. The first five statements were the
project's own, made from an earlier run, from the cluster names or in the account of the
method. The next two are ways of reading the Map that seem natural and are mistaken. The last
two were published on this site as case studies, and both pages were corrected on 8 December
2026. The register and the cluster names stand as they were. The sentence of the Methods page
was reworded on 8 December 2026 (site version 1.7.0), and this paragraph and the fifth row of the
table were changed on the same day to say so.</p>

<h3>What the present data cannot test</h3>
{table(["", "From", "Proposition, in the survey's reading", "What it needs"], need_rows)}
<p>All seven need more than one vector for a part: a vector for each scene, marks for
soliloquy, or vectors of what is said to and about a character. The map has one vector for each whole part. <a href="rq34-change-within-a-play.html">RQ34</a> through
<a href="rq37-imitators-and-classification.html">RQ37</a> also measure successive 256-token pieces. Those pieces can cross scenes and do not identify an addressee or a soliloquy. Proposition 25 of the survey states the same
limit in general: the order of the speeches, the person addressed, what is left unsaid and the
actor's body are not in the vector.</p>

<h2>5. Characters</h2>
<p>One example of what the single vector holds. {C.who(t, HAMLET)} is the longest of
Shakespeare's parts in the corpus: {words:,} words in one vector. (It is the {rank_all}th
longest part of all. The three longer parts are in <i>The Spanish Bawd</i> of 1631, James
Mabbe's translation of Rojas's <i>Celestina</i>, which the catalogue classes as a literary
tragicomedy.) The site places Hamlet in {clink(names, int(T.cluster[i]))} {tag('rec')}. His
similarity to the centres of the clusters {tag('new')}:</p>
{table(["Cluster centre", "Similarity of Hamlet's part"], ham_rows, num=(1,))}
<blockquote>"{q1}"<cite>Hamlet (corpus text, First Folio)</cite></blockquote>
<blockquote>"{q2}"<cite>Hamlet to Polonius (corpus text, First Folio)</cite></blockquote>
{C.QUOTE_NOTE}
<p>The part is like the railers and the clowns first, and the two are close together
({sims[order[0]]:.2f} and {sims[order[1]]:.2f}). {rq(25)} measured how firmly he belongs. His
margin over the next centre is small: {pct(1 - h.margin_pct)} of the parts of his length have a
larger one. Over five refits of the clusters he keeps {pct(h.kept)} of his cluster-mates, and
{pct(1 - h.kept_pct)} of the parts of his length keep more. The cluster's name is therefore not
a description of Hamlet. What the vector records is still something in the part: it holds long
stretches of mocking prose, as in the second quotation, and Weimann writes that Hamlet and
Apemantus "have much in common" in their speech (p. 230, quoted in {rq(7)}); Apemantus is in the
same cluster. What the vector does not record is the difference between the two quotations.
The soliloquy and the mockery are averaged, and so are the scenes, the persons addressed and
the order in which the part is heard.</p>

<h2>6. Criticism</h2>
<blockquote>Character critics rarely look beyond drama, or indeed beyond solo-authored plays, and
are usually more concerned with Shakespeare's exceptionality than his place in a collaborative
and intertextual culture of characterological experimentation across a range of genres and
media.<cite>Harry Newman, &ldquo;Introduction: Character Beyond Shakespeare&rdquo;, <i>Journal
for Early Modern Cultural Studies</i> 21.2 (2021), pp. 1&ndash;2</cite></blockquote>
<blockquote>It is only when we can generalise defensibly about broader tendencies in
Shakespeare's dramatic practice that we can convincingly establish the unusual or even singular
nature of individual plays, scenes, characters, or speeches.<cite>Marcus Nordlund, <i>The
Shakespearean Inside: A Study of the Complete Soliloquies and Solo Asides</i> (2017),
p. 1</cite></blockquote>
<blockquote>The singular figure and the endlessly iterated type are not distinct categories of
character or characterization so much as doubled, or twinned, products of the same thickening
process.<cite>Allison K. Deutermann, &ldquo;The Persons of the Play: Falstaff and the Thickening
of Dramatic Character&rdquo;, <i>PMLA</i> 140.3 (2025), p. 399</cite></blockquote>
<p><b>How the three bear on the project.</b> Newman describes the gap: criticism that measures
every writer by Shakespeare. The corpus fills it for the drama, including plays of joint
authorship. It holds none of the other kinds of writing that the essays of his issue take up
(&ldquo;character sketches, prose fiction, elegy, epic, allegory, and life-writing&rdquo;,
p. 2). Nordlund states the principle. A character can be called singular only against a general
tendency, and the tendency has to be established first. He establishes it for Shakespeare's
soliloquies. This project attempts it for the speech of every part of 150 words or more in the
{n_plays} plays of the corpus, with a coarser instrument. Deutermann's sentence is a claim about
the system of characters: the singular
figure and the type come from one process. {rq(25)} tested it. The result was mixed, and the
test showed more about the method than about Falstaff.</p>

<h2>7. Evidence</h2>
<p>Part 4: five tables. Part 5: one table. The ratings are in the
<a href="index.html">index</a>; the scorecard is
<a href="rq25_scorecard.csv">rq25_scorecard.csv</a>.</p>

<h2>8. Result and other explanations</h2>
<ul>
<li><b>Gained: a common measure.</b> Every part of 150 words or more, in each of the {n_plays}
plays of the corpus, is described in the same way. A claim about a kind of character, an
author or a period can be set against all the other parts of the corpus.</li>
<li><b>Gained: tests that can fail.</b> {n_tested} propositions tested, of which {n_not} are
not supported. {len(changed_rows)} statements corrected: {n_own} of the project's own from
before the case studies, two ways of reading the Map, and two from the case studies
themselves.</li>
<li><b>Gained: Shakespeare in his place.</b> He is {pct(n_sh_plays / n_plays)} of the plays,
and by these measures he is not an exception among the dramatists.</li>
<li><b>Lost: everything inside a part.</b> Scene, order, address and silence. These are the
subject of the {oc['cannot be tested yet']} propositions that cannot be tested, and of
proposition 25.</li>
<li><b>Lost: the single character.</b> A part is one point. The Falstaffs of the two
<i>Henry IV</i> plays stand at {pct(FAL1.typ_pct)} and {pct(FAL2.typ_pct)} for typicality among
parts of their length ({rq(25)}). A claim about one character cannot rest on such a value.</li>
<li><b>A cost: the instrument needs its own study.</b> Three results of strands F and G
are about how to read the measure and not about the drama: the size of a group ({rq(27)}), what
the play-adjusted space takes out ({rq(28)}), and what a count of followers records
({rq(25)}).</li>
<li><b>A cost: the propositions are narrower than the criticism.</b> Each proposition is the
survey's reading of a critic, made so that it could be tested. A proposition that fails is not
a critic refuted. Lunney's account of how an audience is asked to respond, for example, is not
reached by any measure used here.</li>
<li><b>The texts.</b> One early printed edition of each play, in a transcription with errors.
The corpus is the drama of EEBO-TCP, not every play that survives. Parts under 150 words, a
third of all speaking parts, are outside the clusters ({rq(24)}).</li>
<li><b>"Wing".</b> The register's word supposes a body of criticism that wants this work. On
the evidence of the three sources that is an inference of the project and not something the
sources say.</li>
</ul>

<h2>9. Strength of the case</h2>
{C.strength_table([
    ("Sources read and quoted with pages", "Yes: Newman pp. 1 to 3 and note 16, Nordlund pp. 1 to 2, Deutermann p. 399"),
    ("The register's account of its sources", "Not exact: Newman makes no call for quantitative study"),
    ("Record counted, not chosen", f"Yes: all {len(CS)} case studies and all 33 propositions"),
    ("Statements of other pages checked", "Yes: the script fails if a page no longer says what is reported here"),
    ("A test of its own", "None. This is a framing page"),
], ("framing", "This page supplies the positioning for a paper: what the sources do and do not say, the record of tests, and a plain list of what is lost. It should be read with RQ25. The claim that the field wants this work rests on inference and should be worded with care in print."))}

<h2>10. Reproduction and sources</h2>
<ul>
<li>Script: <code>code/case_studies/rq26_new_character_criticism.py</code> (with
<code>common.py</code>). It reads the index entries in <code>code/07_generate_site.py</code>,
<code>rq25_scorecard.csv</code>, <code>rq25_named_characters.csv</code> and the published pages
it cites.</li>
<li>Criticism: Harry Newman, &ldquo;Introduction: Character Beyond Shakespeare&rdquo;,
<i>Journal for Early Modern Cultural Studies</i> 21.2 (Spring 2021), 1&ndash;25, pp. 1&ndash;3
and p. 18, n. 16. Marcus Nordlund, <i>The Shakespearean Inside: A Study of the Complete
Soliloquies and Solo Asides</i> (Edinburgh: Edinburgh University Press, 2017), pp. 1&ndash;2.
Allison K. Deutermann, &ldquo;The Persons of the Play: Falstaff and the Thickening of Dramatic
Character&rdquo;, <i>PMLA</i> 140.3 (2025), p. 399.</li>
<li>The propositions: <i>Character Criticism of Early Modern Plays: A Working Survey</i>
(project file, 9 July 2026), section 3, as reported in {rq(25)}.</li>
</ul>"""
    C.page(SLUG, "Can this project be the quantitative wing of the new character criticism?", "RQ26", body, "RQ26")


if __name__ == "__main__":
    main()
