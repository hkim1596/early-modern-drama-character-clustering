"""Build the presentation pages for
"The Distribution and Genealogy of Character Types in Early Modern English Drama, Traced with Deep Learning".

Writes docs/talks/character-types/index.html. Each slide has a stage (what is shown to the room)
and, below it, fuller information with sources. Buttons on a slide open pages of this site,
including the interactive Map, inside the presentation.

The images in assets/ come from capture_site.js (screenshots of this site) and
library_excerpts.py (covers and marked passages from printed books and articles).
Usage: python3 code/talk_character_types/build.py
"""
import os, html, random, re

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'talks', 'character-types', 'index.html')
KO = '딥러닝으로 추적한 초기 근대 영국 희곡 인물 유형의 분포와 계보'
EN = 'The Distribution and Genealogy of Character Types in Early Modern English Drama, Traced with Deep Learning'
SITE = '../../'
MAP = SITE + 'interactive_clusters__archetype.html'

SECTIONS = {
    1: 'The question',
    2: 'From counting words to reading speech',
    3: 'Types and descent in criticism',
    4: 'The site',
    5: 'Distribution',
    6: 'Genealogy',
    7: 'Other fields',
    8: 'Close',
}

# Works quoted on the slides. All are in the reading library for this project.
WORKS = {
    'burrows': ('cover-burrows.jpg', 'John Burrows, “Questions of Authorship: Attribution and Beyond”, <i>Computers and the Humanities</i> 37 (2003), 5–32'),
    'craig': ('cover-craig.jpg', 'Hugh Craig, “Authorship”, in <i>The Oxford Handbook of Shakespeare</i>, ed. Arthur F. Kinney (Oxford University Press, 2012)'),
    'doran': ('cover-doran.jpg', 'Madeleine Doran, <i>Endeavors of Art: A Study of Form in Elizabethan Drama</i> (University of Wisconsin Press, 1954)'),
    'lost': ('cover-lost.jpg', 'David McInnis and Matthew Steggle, eds., <i>Lost Plays in Shakespeare’s England</i> (Palgrave Macmillan, 2014)'),
    'wr': ('cover-wr.jpg', 'Martin Wiggins, in association with Catherine Richardson, <i>British Drama 1533–1642: A Catalogue</i>, vol. 3, <i>1590–1597</i> (Oxford University Press, 2013)'),
    'weimann': ('cover-weimann.jpg', 'Robert Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, ed. Robert Schwartz (Johns Hopkins University Press, 1978)'),
    'salingar': ('cover-salingar.jpg', 'Leo Salingar, <i>Shakespeare and the Traditions of Comedy</i> (Cambridge University Press, 1974)'),
    'bevington': ('cover-bevington.jpg', 'David M. Bevington, <i>From Mankind to Marlowe: Growth of Structure in the Popular Drama of Tudor England</i> (Harvard University Press, 1962)'),
    'freebury': ('cover-freebury.jpg', 'Darren Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”'),
    'bourus': ('cover-bourus.jpg', 'Terri Bourus, <i>Young Shakespeare’s Young Hamlet: Print, Piracy, and Performance</i> (Palgrave Macmillan, 2014)'),
    'nosac': ('cover-nosac.jpg', 'Gary Taylor and Rory Loughnane, “The Canon and Chronology of Shakespeare’s Works”, in <i>The New Oxford Shakespeare: Authorship Companion</i>, ed. Gary Taylor and Gabriel Egan (Oxford University Press, 2017)'),
    'morgann': ('cover-morgann.jpg', 'Maurice Morgann, <i>An Essay on the Dramatic Character of Sir John Falstaff</i> (London: T. Davies, 1777)'),
}

slides = []


def S(sec, title, visual, more, src=(), live=(), cls=''):
    """sec: section number; visual: HTML shown on the stage; more: paragraphs of fuller information;
    src: keys of WORKS or plain strings; live: (label, address) pairs opened inside the presentation."""
    slides.append(dict(sec=sec, title=title, visual=visual, more=more, src=src, live=live, cls=cls))


def img(name, alt, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="assets/{name}" alt="{html.escape(alt)}" loading="lazy">'


def shot(name, alt, cap=''):
    """A picture of the site or one of its charts. A click enlarges it."""
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return f'<figure class="shot"><button type="button" class="zoom" data-zoom="assets/{name}" aria-label="Enlarge: {html.escape(alt)}">{img(name, alt)}</button>{c}</figure>'


def source(work, page_img, where, quote_alt):
    """A quotation shown as the printed page, with the cover of the work beside it."""
    cover, full = WORKS[work]
    short = full.split(',')[0]
    return f'''<figure class="source">
<div class="cover">{img(cover, 'Cover or title page: ' + short)}</div>
<div class="printed"><button type="button" class="zoom" data-zoom="assets/{page_img}" aria-label="Enlarge the page">{img(page_img, quote_alt)}</button>
<figcaption>{where}</figcaption></div>
</figure>'''


def facs(name, who, edition, modern='', cls=''):
    """A passage shown as the original printed page (image taken from EarlyPrint). A click enlarges it."""
    m = f'<p class="modern">{modern}</p>' if modern else ''
    return (f'<figure class="facs {cls}"><button type="button" class="zoom" data-zoom="assets/{name}" '
            f'aria-label="Enlarge the printed passage">{img(name, "Original print: " + re.sub("<[^>]+>", "", who))}</button>'
            f'{m}<figcaption><b>{who}</b> {edition}</figcaption></figure>')


MV_ED = 'First quarto (London: I. R. for Thomas Heyes, 1600). Harry Ransom Center copy, from EarlyPrint.'
FF_ED = 'First Folio (London, 1623). Boston Public Library copy, Internet Archive.'
CS31 = '<i>Critical Survey</i> 31.1/2 (2019)'
FF_SRC = 'Page image: <i>Mr. William Shakespeares Comedies, Histories, &amp; Tragedies</i> (London: Isaac Jaggard and Edward Blount, 1623), Boston Public Library copy on the Internet Archive (archive.org/details/mrvvilliamshakes00shak).'
TL_ED = 'Tudor Facsimile Texts photographic facsimile (1911) of the 1584 edition, Internet Archive.'
TL_SRC = 'Page image: <i>The Three Ladies of London</i>, Tudor Facsimile Texts (1911), a photographic facsimile of the edition of 1584, University of California copy on the Internet Archive (archive.org/details/threeladiesoflon00wilsrich). EarlyPrint has no open page image of this play.'
MUC_SRC = 'Page image: <i>A most pleasant Comedie of Mucedorus</i> (London, 1606), microfilm of the early edition on the Internet Archive (Early English Books, 1475–1640).'
MV_SRC = 'Page image: <i>The most excellent Historie of the Merchant of Venice</i> (London, 1600), Harry Ransom Center, University of Texas at Austin, as shown on EarlyPrint (earlyprint.org).'


def q(text, who, cls=''):
    return f'<blockquote class="quote {cls}"><p>{text}</p><footer>{who}</footer></blockquote>'


def note(t):
    return f'<p class="note">{t}</p>'


def cols(*parts, cls=''):
    return f'<div class="cols {cls}" style="--n:{len(parts)}">' + ''.join(f'<div>{p}</div>' for p in parts) + '</div>'


def bars(rows, unit='%', top=None, mark=None, mark_label=''):
    """Horizontal bars. rows: (label, value, colour class)."""
    top = top or max(v for _, v, _ in rows)
    out = ['<div class="bars">']
    for lab, v, c in rows:
        out.append(f'<div class="bar"><span>{lab}</span><div class="track"><div class="fill {c}" style="width:{100 * v / top:.1f}%"></div>'
                   + (f'<i class="mark" style="left:{100 * mark / top:.1f}%"></i>' if mark else '')
                   + f'</div><b>{v:g}{unit}</b></div>')
    if mark:
        out.append(f'<p class="barkey"><i></i>{mark_label}</p>')
    out.append('</div>')
    return ''.join(out)


def livemap(fallback, alt):
    """The interactive Map inside the slide. The picture shows until the Map is loaded, and in print."""
    return f'''<div class="liveframe" data-src="{MAP}">
{img(fallback, alt)}
<button type="button" class="load">Load the interactive Map here</button>
</div>'''


def scatter():
    """A drawing of positions: three small clouds of points, with three named speeches."""
    random.seed(7)
    pts = []
    for cx, cy, col, n in ((150, 250, 'c1', 26), (420, 110, 'c2', 24), (520, 300, 'c3', 20)):
        for _ in range(n):
            pts.append((cx + random.gauss(0, 42), cy + random.gauss(0, 34), col))
    dots = ''.join(f'<circle class="{c}" cx="{x:.0f}" cy="{y:.0f}" r="5"/>' for x, y, c in pts)
    return f'''<svg class="scatter" viewBox="0 0 660 400" role="img" aria-label="Positions of speeches: speeches 1 and 2 lie close together, speech 3 lies apart">
<rect x="1" y="1" width="658" height="398" rx="12" class="frame"/>
<ellipse cx="150" cy="250" rx="118" ry="96" class="hull h1"/><ellipse cx="420" cy="110" rx="112" ry="88" class="hull h2"/><ellipse cx="520" cy="300" rx="104" ry="84" class="hull h3"/>
{dots}
<g class="named"><circle cx="128" cy="236" r="13"/><text x="128" y="243">1</text><circle cx="176" cy="270" r="13"/><text x="176" y="277">2</text><circle cx="430" cy="104" r="13"/><text x="430" y="111">3</text></g>
<line x1="141" y1="245" x2="165" y2="262" class="near"/><line x1="187" y1="262" x2="419" y2="112" class="far"/>
<text x="150" y="376" class="lab">near: alike</text><text x="330" y="176" class="lab">far: unlike</text>
</svg>'''


def timeline():
    rows = [
        ('Stage Jew', 'Logan 2007', 't1', [(1589, 'Barabas'), (1596, 'Shylock')]),
        ('Revenger', 'Bowers 1940', 't2', [(1587, 'Hieronimo'), (1601, 'Hamlet'), (1606, 'Vindice')]),
        ('Tamburlaine’s followers', 'Berek 1982', 't3', [(1587, 'Tamburlaine'), (1588, 'Sulla, Marius'), (1594, 'Locrine, Humber')]),
        ('Malcontent', 'Stoll 1906, Bradbrook 1935', 't4', [(1601, 'Hamlet'), (1604, 'Malevole'), (1606, 'Vindice'), (1614, 'Bosola')]),
    ]
    x = lambda yr: 330 + (yr - 1585) * 27.5
    out = ['<svg class="timeline" viewBox="0 0 1180 430" role="img" aria-label="Lines of descent proposed by critics, 1585 to 1615">']
    for yr in range(1585, 1616, 5):
        out.append(f'<line class="grid" x1="{x(yr)}" y1="24" x2="{x(yr)}" y2="386"/><text class="yr" x="{x(yr)}" y="412">{yr}</text>')
    for i, (name, critic, c, pts) in enumerate(rows):
        y = 70 + i * 92
        out.append(f'<text class="row {c}" x="0" y="{y - 4}">{name}</text><text class="critic" x="0" y="{y + 20}">{critic}</text>')
        out.append(f'<line class="descent {c}" x1="{x(pts[0][0])}" y1="{y}" x2="{x(pts[-1][0])}" y2="{y}"/>')
        for j, (yr, who) in enumerate(pts):
            up = (name.startswith('Tamb') and j == 1) or who == 'Malevole'
            anchor = 'end' if (name.startswith('Tamb') and j == 0) else 'middle'
            dx = -12 if anchor == 'end' else 0
            ty = y - 16 if up else y + 30
            if anchor == 'end':
                ty = y + 6
            out.append(f'<circle class="{c}" cx="{x(yr)}" cy="{y}" r="8"/><text class="who" x="{x(yr) + dx}" y="{ty}" style="text-anchor:{anchor}">{who}</text>')
    out.append('</svg>')
    return ''.join(out)


def flow(*steps):
    return '<div class="flow">' + ''.join(f'<div class="step s{i % 4}"><span>{i + 1}</span><b>{a}</b><p>{b}</p></div>' for i, (a, b) in enumerate(steps)) + '</div>'


def chips(title, items, c):
    return f'<div class="chipset {c}"><h3>{title}</h3><p>' + ''.join(f'<span>{i}</span>' for i in items) + '</p></div>'


CS = SITE + 'case-studies/'
CH = SITE + 'characters/'

# ================================================================ 1. The question
S(1, '', f'''<div class="titlepage"><div>
<h1 lang="ko">{KO}</h1>
<p class="en-title">{EN}</p>
<p class="by"><b>Heejin Kim</b><br>Department of English Language and Literature<br>Digital Humanities Engineering Center<br>Kyungpook National University</p>
</div>{img('map-all.png', 'The Map of the site: every character as a coloured dot')}</div>''',
  ['This presentation follows two questions that the site was built to answer. Where does each type of dramatic voice occur across the plays of the period? And which earlier characters does a later character most resemble?',
   'The pages work as slides and as a reading text. Each slide has fuller information below it, with the sources. Buttons on the slides open the site’s own pages, including the interactive Map, without leaving the presentation.'],
  live=[('Open the Map', MAP), ('Open the site', SITE + 'index.html')], cls='title')

S(1, '6,466 speaking characters in 494 plays, 1520 to 1641',
  '''<div class="numbers"><div class="n1"><b>494</b><span>plays</span></div><div class="n2"><b>6,466</b><span>speaking characters</span></div><div class="n3"><b>25</b><span>groups of voices</span></div><div class="n4"><b>1520–1641</b><span>years covered</span></div></div>'''
  + note('One reader can compare a few dozen characters closely. The surviving repertoire has thousands.'),
  ['The site holds every speaking character with a part of 150 words or more in 494 surviving plays, from the early Tudor interludes to the closing of the theatres. That is 6,466 parts.',
   'A critic who writes about “the clown” or “the malcontent” draws on the plays that critic has read and remembers. The aim here is to place all the surviving parts side by side, so that a claim about a type can be checked against the whole repertoire.'],
  live=[('Open the site', SITE + 'index.html')])

S(1, 'Two things are traced: distribution and genealogy',
  cols(shot('map-all.png', 'The Map: every character as a dot, coloured by group', '<b class="k1">Distribution</b> Where each type of voice occurs: in which decades, genres, authors and companies.'),
       shot('fig-lineage.png', 'Time line of proposed lines of descent, 1580 to 1620', '<b class="k2">Genealogy</b> Which earlier characters a character most resembles.')),
  ['Distribution is a question about groups. If characters are grouped by how they speak, which groups are large, which are early or late, and which belong to one genre?',
   'Genealogy is a question about pairs. For one character, such as Shylock, every earlier character can be ranked by how closely its speech resembles his. Critics have proposed such lines of descent for a long time. The ranking tests them against every earlier part that survives.'],
  live=[('Open the Map', MAP), ('Case study: Shylock and Hamlet', CS + 'rq06-landmark-origins.html')])

# ================================================================ 2. Method
S(2, 'Earlier computational study of drama counted words',
  cols('<figure class="source nocover firstpage"><div class="printed"><button type="button" class="zoom" data-zoom="assets/lib-burrows-p1.jpg" aria-label="Enlarge the page">' + img('lib-burrows-p1.jpg', 'First page of Burrows, Questions of Authorship') + '</button><figcaption>Burrows, “Questions of Authorship” (2003), p. 5.</figcaption></div></figure>',
       '<div class="cards one"><div class="c3"><h3>“Bag of words”</h3><p>Every word of a text is counted. The order of the words is set aside.</p></div><div class="c2"><h3>The question it was built for</h3><p>Who wrote this text?</p></div></div>'),
  ['For several decades the main computational method in the study of early modern drama was to count words. John Burrows showed that the rates of the very common words (the, and, I, of) differ steadily from one writer to another.',
   'The method was built to answer one question above all: who wrote this text? It answers that question well, and it is the basis of much recent work on Shakespeare’s collaborations.'],
  src=['burrows'], cls='pagewide')

S(2, 'A speech becomes a table of counts',
  cols(facs('facs-mv13.jpg', 'Shylock, <i>The Merchant of Venice</i> 1.3.', MV_ED),
       '<p class="kicker">Shylock’s whole part: the ten most frequent words</p>'
       + bars([('the', 125, 'b1'), ('I', 120, 'b1'), ('and', 101, 'b1'), ('a', 85, 'b1'), ('to', 80, 'b1'),
               ('you', 71, 'b2'), ('my', 69, 'b2'), ('of', 66, 'b2'), ('me', 51, 'b2'), ('in', 46, 'b2')], unit=''), cls='lean-right')
  + note('The table is all that the method keeps.'),
  ['The counts on the right were made from the text of Shylock’s part as it stands on the site. The ten commonest words are words that every speaker uses.',
   'A counting method compares such tables. Two parts are alike if their tables are alike. Nothing else about the speech enters the comparison.'],
  src=['Counts from the text of Shylock’s part on the site (EEBO-TCP transcription, modernized spelling).', MV_SRC],
  live=[('Shylock’s page on the site', CH + 'A68727_SHYLOCK.html')])

S(2, 'Counting sets aside word order',
  '''<div class="order"><p><span class="tk a">I</span><span class="tk b">am</span><span class="tk c">not</span><span class="tk d">that</span><span class="tk a">I</span><span class="tk e">play</span></p>
<p><span class="tk a">I</span><span class="tk e">play</span><span class="tk c">not</span><span class="tk d">that</span><span class="tk a">I</span><span class="tk b">am</span></p></div>
<table class="counts"><tr><th>I</th><th>am</th><th>not</th><th>that</th><th>play</th></tr><tr><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td></tr></table>'''
  + facs('facs-viola.jpg', 'Viola, <i>Twelfth Night</i> 1.5.', FF_ED, cls='wide slim small')
  + note('The first line is Viola’s, in <i>Twelfth Night</i>. The second rearranges the same six words. The lines say different things and give the same counts.'),
  ['Viola’s line tells Olivia that she is acting a part. The rearranged line says the opposite: that the speaker is not acting. A table of counts cannot tell the two apart.',
   'For the question of authorship this loss does not matter much, because a writer’s rates of common words hold whatever the sentence says. For the question of what kind of part a speech belongs to, it matters a great deal.'],
  src=[FF_SRC],
  live=[('Viola’s page on the site', CH + 'A11954_13_VIOLA.html')])

S(2, 'Counting treats a word as the same word wherever it stands',
  cols(facs('facs-mv33.jpg', 'Shylock, <i>The Merchant of Venice</i> 3.3.', MV_ED),
       facs('facs-cordelia.jpg', 'Cordelia, <i>King Lear</i> 1.1.', FF_ED, cls='rose'))
  + note('One bond is a legal contract. The other is a daughter’s duty. A count records “bond” once in each.'),
  ['Shylock’s bond is the signed contract by which Antonio owes him a pound of flesh. Cordelia’s bond is the tie between child and parent. The word is the same and the meaning is not.',
   'A reader settles the meaning from the words around it: “have my” in one case, “love”, “majesty” and “according to” in the other. A counting method does not look at those surrounding words.'],
  src=[MV_SRC, FF_SRC])

S(2, 'Word counts are good evidence of authorship',
  source('craig', 'lib-craig-22.jpg', 'Craig, “Authorship” (2012), p. 22.', 'Craig, Authorship, page 22')
  + note('The unit is usually the whole play or a long scene. The question is who wrote it.'),
  ['Hugh Craig states the case for counting. Readers hear an author’s voice in a phrase or a favourite word, and the traces of that voice in the rates of single words can be measured.',
   'This presentation does not set the newer method against that result. Counting remains the better evidence of who wrote a part. The claim is narrower: a different method is needed for a different question, the question of what kind of part it is.'],
  src=['craig'], cls='pagewide')

S(2, 'A language model reads each word with the words around it',
  cols('<p class="ctx">I’ll <u>have</u> <u>my</u> <mark>bond</mark>.</p><p class="sense s1">a contract</p>',
       '<p class="ctx">I <u>love</u> your <u>majesty</u><br><u>According</u> to <u>my</u> <mark class="rose">bond</mark></p><p class="sense s2">a duty</p>')
  + note('The model has been trained on a very large amount of text, and has learned from it which words are used together and in what order.'),
  ['A language model of the kind used here is a deep learning system. It was trained by reading a very large body of text and learning to predict words from their context.',
   'As a result it does not give “bond” one fixed value. It gives the word a value that depends on the underlined words near it. The two bonds therefore come out differently, as they do for a reader.'])

S(2, 'The model gives every speech a position',
  cols('''<ol class="speeches">
<li class="c1">''' + img('facs-muc.jpg', 'Original print: Mouse, Mucedorus') + '''<span>Mouse, <i>Mucedorus</i> (edition of 1606)</span></li>
<li class="c1">''' + img('facs-lance.jpg', 'Original print: Lance, The Two Gentlemen of Verona') + '''<span>Lance, <i>The Two Gentlemen of Verona</i> (First Folio, 1623)</span></li>
<li class="c2">''' + img('facs-tam.jpg', 'Original print: Tamburlaine') + '''<span>Tamburlaine, <i>1 Tamburlaine</i> (edition of 1605)</span></li></ol>''',
       scatter(), cls='lean-right')
  + note('Speeches written in a similar way receive nearby positions. The drawing is a sketch; the positions on the site are computed from each character’s whole part.'),
  ['The model turns a speech into a list of numbers. The list can be treated as a position, as a pair of numbers gives a position on a map. Speeches that are alike in vocabulary, syntax, subject and manner come out near one another.',
   'On the site each character is represented by everything the character says. Names are hidden and spelling is modernized first, so that the position reflects the manner of speaking and not the names in the play.',
   'Two clowns talking about a horse and a dog lie close together. A conqueror speaking of fate and fortune lies far from both.',
   'In modern spelling the three lines read: “I tell you what sir, as I was going a field to serve my father’s great horse”; “I think Crab my dog be the sourest natured dog that lives”; “I hold the Fates bound fast in iron chains, / And with my hand turn Fortune’s wheel about”.'],
  src=[MUC_SRC, FF_SRC, 'Page image: <i>Tamburlaine the Greate</i> (London: Edward Allde for Edward White, 1605), Boston Public Library copy on the Internet Archive.'],
  live=[('Mouse’s page', CH + 'A07859_MOUSE.html')])

S(2, 'Clustering finds where the positions gather',
  livemap('map-all.png', 'The Map with all 25 groups')
  + note('The 25 groups come from the speeches. No one defined them beforehand.'),
  ['Clustering is the step that finds groups among the positions. The method is told how many groups to find and nothing about what they should be. The names of the groups (for example “Clowns, beggars and street sellers”) were given afterwards, from the members and their distinctive words.',
   'A group has a centre and an edge. Characters near the centre are typical of it. Characters at the edge share features with neighbouring groups, so the groups should be read as regions of a continuous space and not as boxes.'],
  live=[('Open the Map in a larger window', MAP), ('All 25 groups', SITE + 'cluster_evidence.html')], cls='live')

S(2, 'The two methods find different neighbours for the same character',
  '''<div class="versus"><div class="v1"><h3>Word counts</h3><dl><dt>What is compared</dt><dd>how often the 200 commonest words occur</dd><dt>A neighbour found only this way more often has</dt><dd>the same <b>author</b></dd></dl></div>
<div class="v2"><h3>Language model</h3><dl><dt>What is compared</dt><dd>the whole part, read in order</dd><dt>A neighbour found only this way more often has</dt><dd>the same <b>gender, rank and genre</b></dd></dl></div></div>'''
  + note('Of a character’s ten nearest neighbours, the two methods share fewer than one on average (0.2 to 0.4).'),
  ['One of the case studies on the site makes this comparison directly. For each character it finds the ten nearest neighbours by word counts and the ten nearest by the language model. The two lists hardly overlap.',
   'The neighbours found only by counting more often share the character’s author. The neighbours found only by the language model more often share the character’s gender, social rank and genre. Counting is the better guide to who wrote a part. The language model is the better guide to what kind of part it is, which is the subject of this presentation.'],
  src=['Site: Case studies, “Word frequencies and embeddings find different neighbours” (well supported).'],
  live=[('Open this case study', CS + 'rq31-representing-character.html')])

# ================================================================ 3. Criticism
S(3, 'Critics have sorted stage characters into types',
  source('doran', 'lib-doran-216.jpg', 'Doran, <i>Endeavors of Art</i> (1954), p. 216.', 'Doran, Endeavors of Art, page 216'),
  ['Madeleine Doran opens her chapter on character with a list of types, each named by examples in the plural: Dolls and Cocledemoys, Druggers and Yellowhammers, Malevoles and Vindicis.',
   'The list is built from her memory of the plays. That is how types have always been established, and it is the kind of claim the site lets a reader check: do the characters a critic places together in fact speak alike?'],
  src=['doran'], cls='pagewide')

S(3, 'The period had its own list of types',
  source('doran', 'lib-doran-220.jpg', 'Doran, <i>Endeavors of Art</i>, p. 220, quoting Thomas Wilson’s <i>Arte of Rhetorique</i>.', 'Doran, Endeavors of Art, page 220'),
  ['Doran quotes Thomas Wilson’s rhetoric: a soldier is a great bragger, a scholar simple, a courtier flattering. Such lists were taught in the schoolroom as rules of decorum, the rule that a speaker should talk in the way proper to age, sex, rank and calling.',
   'So the idea that characters fall into types by their manner of speaking is not a modern imposition. Dramatists were trained to write that way.'],
  src=['doran'], cls='pagewide')

S(3, 'Critics have traced lines of descent between characters',
  timeline()
  + note('Each line was drawn by a critic from the plays that critic knew. Characters are placed at the year of first performance.'),
  ['Four well-known lines of descent are shown, with the critics who proposed them: the stage Jew from Barabas to Shylock, the revenger from Hieronimo to Hamlet and Vindice, the followers of Tamburlaine, and the malcontent from Hamlet to Bosola.',
   'The case study on the site tests each of them. For the later character in each line, it ranks every earlier character by likeness of speech and reports where the proposed ancestor falls.'],
  src=['The lines and the critics are those listed in the site’s case study “Gerontus is Shylock’s closest match among 1,571 earlier characters”.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(3, 'Most plays of the period are lost',
  source('lost', 'lib-lost-2.jpg', 'McInnis and Steggle, Introduction, <i>Lost Plays in Shakespeare’s England</i> (2014), p. 2.', 'Lost Plays in Shakespeare’s England, page 2'),
  ['About 543 plays survive from the commercial theatres. McInnis and Steggle point out that the lost plays that can be identified outnumber them, and that the survivors are not a fair sample: they are the plays that reached print.',
   'Any distribution or genealogy is therefore drawn from the plays that survive. A lost play may stand between two surviving ones. This limit applies to a critic’s reading and to a computed ranking alike.'],
  src=['lost'], cls='pagewide')

# ================================================================ 4. The site
S(4, 'The site',
  shot('site-home.png', 'Home page of the site', 'hkim1596.github.io/early-modern-drama-character-clustering'),
  ['The site has three main parts. The Map shows every character as a point. The Clusters pages give one page for each of the 25 groups. The Case studies report 53 findings, each tied to the characters and speeches behind it.',
   'Every character also has a page of its own, with the records of the play and the full text of the part.'],
  live=[('Open the site', SITE + 'index.html'), ('Map', MAP), ('Groups', SITE + 'cluster_evidence.html'), ('Case studies', CS + 'index.html')])

S(4, 'The texts are from EEBO-TCP; the records are from Wiggins and Richardson’s catalogue and DEEP',
  source('wr', 'lib-wr-mouse.jpg', 'Wiggins and Richardson, <i>British Drama</i>, vol. 3, p. 83: roles of <i>Mucedorus</i> (no. 884).', 'Catalogue entry for Mouse in Mucedorus')
  + '<ul class="facts"><li>Each character is represented by everything the character says.</li><li>Parts under 150 words are left out.</li><li>Names are hidden and spelling is modernized before the model reads the speech.</li></ul>',
  ['The play texts are the transcriptions of the Early English Books Online Text Creation Partnership. Dates, genres, companies and the description of each role come from Wiggins and Richardson’s catalogue and from the Database of Early English Playbooks.',
   'The catalogue describes each role in a line or two: Mouse is “a young clown, later Segasto’s servant”. Those descriptions make it possible to ask whether characters the catalogue describes alike also speak alike.',
   'The tutorial that follows keeps to one character, Mouse, the clown of <i>Mucedorus</i>.'],
  src=['wr'], live=[('Mouse’s page', CH + 'A07859_MOUSE.html')], cls='pagewide')

S(4, 'The Map shows every character as a dot',
  livemap('map-all.png', 'The Map'),
  ['Colour marks the group. The menus above the plot limit it to a decade, a genre, an author, a play, a play type, a theatre or a company.',
   'The Map can be used here. Load it in the slide, or open it in the larger window. It is the same page as on the site.'],
  live=[('Open the Map in a larger window', MAP)], cls='live')

S(4, 'The Map limited to the 1590s',
  livemap('map-1590s.png', 'The Map with the 1590s highlighted'),
  ['Choose “1590s” in the decade menu. Characters of other decades are dimmed. Clicking a group name in the legend hides or shows that group, and a double click shows that group alone.',
   'To try on the spot: choose an author, such as Shakespeare, and see how widely one author’s characters are spread over the groups.'],
  live=[('Open the Map in a larger window', MAP)], cls='live')

S(4, 'Pointing at a dot names the character',
  livemap('map-hover-mouse.png', 'Hover box for Mouse'),
  ['The box gives the play, author, date, genre, the character, the group and the group’s distinctive words. Here it is Mouse, in <i>Mucedorus</i>, in the group “Clowns, beggars and street sellers”.',
   'The button below opens Mouse’s own page.'],
  live=[('Open the Map in a larger window', MAP), ('Mouse’s page', CH + 'A07859_MOUSE.html')], cls='live')

S(4, 'The character page gives the records and the full speech',
  shot('site-mouse.png', 'Character page for Mouse', '<i>Mucedorus</i>, first performed 1590. 2,576 words. Group: Clowns, beggars and street sellers.'),
  ['The page lists the play, author, date, genre, company, the number of words and the group, and then gives the whole part.',
   'Every number on the site leads back to a page like this one, so that a result can be checked by reading.'],
  live=[('Open Mouse’s page', CH + 'A07859_MOUSE.html')])

S(4, 'The group page lists its members by date',
  shot('site-cluster-clowns.png', 'Group page: Clowns, beggars and street sellers', '317 characters from 206 plays.'),
  ['The page for a group shows how its members are spread over the decades, its distinctive words, its most typical members and its earliest strong examples.',
   'Mouse’s group, “Clowns, beggars and street sellers”, has 317 characters from 206 plays.'],
  live=[('Open this group', SITE + 'cluster_00.html'), ('All 25 groups', SITE + 'cluster_evidence.html')])

S(4, '53 findings, each with a label for the strength of its evidence',
  shot('site-case-studies.png', 'Case studies page', 'Labels: well supported, tentative, limited support, more data needed, interpretation.'),
  ['Each case study states one finding in a sentence, shows the evidence, and carries a label that says how far the evidence goes. Findings that failed are listed with the rest.',
   'The cases in the rest of this presentation are taken from these pages.'],
  live=[('Open the case studies', CS + 'index.html')])

# ================================================================ 5. Distribution
S(5, 'The 25 groups differ in size and in date',
  shot('site-clusters.png', 'Clusters page', 'Each entry gives the number of characters and plays, the range of years and the median year.'),
  ['The first way to look at distribution is the list of groups itself. Some groups are large and present throughout the period. Others are small, or weighted towards the early interludes or the late tragicomedies.'],
  live=[('Open the list of groups', SITE + 'cluster_evidence.html')])

S(5, 'Two clowns from different plays share a group 40.7% of the time',
  '<p class="kicker">Two parts with the same role label, from different plays: how much more often they share a group than chance would give</p>'
  + bars([('clown', 36.4, 'b1'), ('Vice', 10.2, 'b3'), ('fool', 9.2, 'b2'), ('parasite', 5.9, 'b4'), ('servant', 2.2, 'b5')], unit=' pts', top=40)
  + note('Chance alone would put two parts in the same group 4.3% of the time. For two clowns the figure is 40.7%.'),
  ['The catalogue calls some characters “clown”. Take any two of them from different plays. They fall in the same group 40.7% of the time, where chance would give 4.3%. The bars show the difference from chance for five labels.',
   'The clown is the clearest case. Vices and fools also gather. Servants gather only weakly, because “servant” describes a position in a household and not a manner of speaking.'],
  src=['Site: Case studies, “Clowns in different plays often sound alike” (well supported).'],
  live=[('Open this case study', CS + 'rq39-period-role-labels.html'), ('The clowns’ group', SITE + 'cluster_00.html')])

S(5, 'Six named types are found from speech; the braggart, malcontent and parasite are not',
  cols(chips('Found from speech', ['Vice', 'clown', 'fool or jester', 'messenger', 'pedant or schoolmaster', 'conjurer, magician or witch'], 'yes'),
       chips('Not found', ['braggart', 'malcontent', 'parasite'], 'no'), cls='lean-left')
  + note('6 of the 14 types that could be tested, using the role names in the catalogue.'),
  ['A second case study asks whether the model can tell, from speech alone, which characters the catalogue gives a particular type name. It can for six of the fourteen types that have enough examples to test.',
   'The braggart, the malcontent and the parasite are not recovered. The characters the catalogue calls braggarts do not speak alike. These types seem to be defined by what the character does in the plot, or by the attitude of others, more than by a shared way of talking.'],
  src=['Site: Case studies, “Clowns, fools and messengers each share patterns of speech” (well supported).'],
  live=[('Open this case study', CS + 'rq02-stage-types.html')])

S(5, 'A Vice, a clown and a braggart',
  cols(facs('facs-lwl.jpg', 'Nichol Newfangle, the Vice, <i>Like Will to Like</i>.', 'Tudor Facsimile Texts photographic facsimile (1909) of an early edition, from EarlyPrint.',
            modern='“Marry here was a benediction of the Devil’s good grace, / Body of me I was so afraid I was like to bestench the place.”', cls='gold'),
       facs('facs-sp.jpg', 'Basilisco, a braggart, <i>Soliman and Perseda</i>.', 'Edition of 1599 (London: Edward Allde for Edward White). Boston Public Library copy, from EarlyPrint.', cls='rose'))
  + facs('facs-muc.jpg', 'Mouse, the clown, <i>Mucedorus</i>.', 'Edition of 1606, microfilm of the early print, Internet Archive.', cls='wide slim')
  + note('Vice and clown share a manner of speaking. The braggart is defined by what he does in the plot.'),
  ['In these lines the Vice and the clown both speak in prose, about the body and about things close at hand.',
   'Basilisco is a braggart in the plot: he boasts and runs away. His sentences do not resemble those of other braggarts closely enough for the type to be found from speech.'],
  src=['Page images as shown on EarlyPrint (earlyprint.org): <i>Like Will to Like</i>, Tudor Facsimile Texts (London: Jack, 1909), University of California copy on the Internet Archive; <i>The Tragedie of Solimon and Perseda</i> (London, 1599), Boston Public Library copy on the Internet Archive.',
       MUC_SRC],
  live=[('Newfangle', CH + 'A01353_NICHOL_NEWFANGLE.html'), ('Mouse', CH + 'A07859_MOUSE.html'), ('Basilisco', CH + 'A12578_BASILISCO.html')])

S(5, 'Weimann: the clown joined the Vice and the court fool',
  source('weimann', 'lib-weimann-187.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i> (1978), p. 187.', 'Weimann, page 187'),
  ['Robert Weimann describes the clown and fool of Renaissance drama as combining elements of the morality Vice and the court fool. His evidence is the history of the stage and of the actors, above all Richard Tarlton.',
   'The site gives some support from speech. The Vices of the interludes sit mainly in the group “Tosspots and tavern railers”, next to the clowns, and not in the group “Devils, vices and grotesques”.'],
  src=['weimann'], live=[('Tosspots and tavern railers', SITE + 'cluster_11.html')], cls='pagewide')

S(5, 'Allegorical voices, Vices, ghosts and mourners are commoner before 1590',
  shot('fig-period-share.png', 'Share by decade for two early and two late groups', 'Constant ladies, conjurers, tragicomic sufferers and gods are commoner from 1610.'),
  ['Distribution over time. Each line gives one group’s share of all characters in each decade. The groups of allegorical voices and of devils and Vices fall after the 1580s. The groups that belong to tragicomedy rise after 1610.',
   'The label on this finding is “tentative”, because the early decades have few plays.'],
  src=['Site: Case studies, “Allegorical voices cluster early and tragicomic sufferers cluster late” (tentative).'],
  live=[('Open this case study', CS + 'rq12-birthdates-and-extinctions.html')])

S(5, 'No group begins or ends within the period',
  shot('fig-period-diversity.png', 'Diversity of groups by decade', 'The spread of characters over the groups is much the same in each decade.'),
  ['It would be natural to expect types to be invented and to die out. The groups do not behave that way. Every group has at least six members in every decade from the 1580s to the 1630s.',
   'What changes is the share of each group, not the list of groups. The kinds of voice were available throughout; dramatists used them in different proportions.'],
  src=['Site: the same case study.'],
  live=[('Open this case study', CS + 'rq12-birthdates-and-extinctions.html')])

S(5, 'Servants speak lower on a scale of rank than their own masters in 89% of 284 pairs',
  shot('fig-servants.png', 'Servants and their own masters on the scale of rank', 'The scale runs: servants, commoners, gentry, nobles, royal persons.'),
  ['A scale of rank can be drawn through the positions, from the speech of servants at one end to the speech of royal persons at the other. The case study then takes 284 pairs of a servant and that servant’s own master in the same play.',
   'In 89% of the pairs the servant’s speech lies lower on the scale than the master’s. The result holds in comedies and in tragedies, early and late. Decorum of rank is observed within the household of a single play.'],
  src=['Site: Case studies, “Genre separates speakers more clearly than service rank” (well supported).'],
  live=[('Open this case study', CS + 'rq28-service-and-genre.html')])

S(5, 'In Shakespeare’s comedies the heroines take the lead through disguise',
  source('salingar', 'lib-salingar-172.jpg', 'Salingar, <i>Shakespeare and the Traditions of Comedy</i> (1974), p. 172.', 'Salingar, page 172'),
  ['Leo Salingar observes that in Shakespeare’s romantic comedies the initiative in disguise and improvisation passes from the slaves of classical comedy to the heroine.',
   'That raises a question the site can test. When a heroine puts on a man’s clothes, does her speech move towards the speech of men’s parts?'],
  src=['salingar'], cls='pagewide')

S(5, 'The catalogue identifies 32 such heroines in 29 plays',
  cols(source('wr', 'lib-wr-portia.jpg', 'Vol. 3, p. 342: <i>The Merchant of Venice</i>.', 'Catalogue entry for Portia'),
       '<figure class="source nocover"><div class="printed">' + img('lib-wr-julia.jpg', 'Catalogue entry for Julia') + '<figcaption>Vol. 3, p. 253: <i>The Two Gentlemen of Verona</i>.</figcaption></div></figure>', cls='lean-left')
  + note('The 32 include Portia, Julia, Rosalind, Viola, Bellario and Lyly’s Galatea.'),
  ['The heroines were found from the catalogue’s role descriptions, which record a disguise in a fixed form: Portia “poses as Balthasar, a young male lawyer”; Julia “assumes the alias Sebastian, a page”.',
   'Using the catalogue keeps the choice of cases independent of the result.'],
  src=['wr'], live=[('Open this case study', CS + 'rq29-disguised-heroines.html')])

S(5, 'They speak like other women’s parts',
  shot('fig-heroines.png', 'Positions of the heroines on the scale from men’s parts to women’s parts', 'On a scale where 0 is the average man’s part and 1 the average woman’s part, the heroines average 1.30 and comparable women’s parts 1.10.'),
  ['A scale is drawn from the average man’s part to the average woman’s part. The disguised heroines do not fall between the two. They fall on the women’s side, a little beyond comparable women’s parts.',
   'They are also spread over 13 of the 25 groups, so they do not form a type of their own by speech. The label is “tentative”: there are only 32 cases.'],
  src=['Site: Case studies, “Most heroines in male disguise sound close to other women’s parts” (tentative).'],
  live=[('Open this case study', CS + 'rq29-disguised-heroines.html')])

S(5, 'The audience knows who Cesario is',
  source('doran', 'lib-doran-328.jpg', 'Doran, <i>Endeavors of Art</i>, p. 328.', 'Doran, page 328')
  + facs('facs-viola.jpg', 'Viola, <i>Twelfth Night</i> 1.5.', FF_ED, cls='wide slim'),
  ['Doran explains why the result makes sense. In Shakespeare’s handling of disguise the audience knows from the start that Cesario is Viola, and the pleasure lies in dramatic irony.',
   'The disguise is in the clothes and in the plot. The dramatist keeps writing a woman’s part, and the audience is meant to hear it.'],
  src=['doran', FF_SRC], live=[('Viola’s page', CH + 'A11954_13_VIOLA.html')], cls='pagewide')

S(5, 'Moll Cutpurse is the one who sits among the men',
  facs('facs-rg.jpg', 'Moll, <i>The Roaring Girl</i>.', 'First edition (London: Nicholas Okes for Thomas Archer, 1611). Boston Public Library copy, from EarlyPrint.', cls='gold wide')
  + note('Moll wears men’s clothes openly and not as a disguise.'),
  ['One of the 32 stands apart. Moll, in Middleton and Dekker’s <i>The Roaring Girl</i>, lies among the men’s parts on the scale.',
   'Her case differs in kind. She does not pretend to be a man. She dresses and speaks as she chooses in her own person, and the play is about that choice.'],
  src=['Site: the same case study.', 'Page image: <i>The Roaring Girle, or Moll Cut-Purse</i> (London, 1611), Boston Public Library copy on the Internet Archive, as shown on EarlyPrint (earlyprint.org).'],
  live=[('Moll’s page', CH + 'A07524_MOLL.html'), ('Open this case study', CS + 'rq29-disguised-heroines.html')])

# ================================================================ 6. Genealogy
S(6, 'Critics name Marlowe’s Barabas as Shylock’s model',
  source('bevington', 'lib-bevington-218.jpg', 'Bevington, <i>From Mankind to Marlowe</i> (1962), p. 218.', 'Bevington, page 218'),
  ['The first case of genealogy is the best known. Shylock (1596) is regularly traced to Barabas in Marlowe’s <i>The Jew of Malta</i> (about 1589). David Bevington describes Barabas as in part a lifelike Jewish merchant and in part an embodiment of the morality Vice.',
   'The catalogue describes Shylock as “a rich old Jew and usurer; Jessica’s father”. The test is to rank every earlier character against him.'],
  src=['bevington', 'wr'], live=[('Shylock’s page', CH + 'A68727_SHYLOCK.html'), ('Barabas’s page', CH + 'A06991_BARABAS.html')], cls='pagewide')

S(6, 'All 1,571 earlier characters are ranked against Shylock',
  '<div class="stack">' + shot('fig-shylock-rank-a.png', 'Rank chart for Shylock, first comparison') + shot('fig-shylock-rank-b.png', 'Rank chart for Shylock, second comparison') + '</div>'
  + note('Each grey bar counts earlier characters at one level of likeness. The further right, the closer the speech is to Shylock’s. The coloured lines mark the named characters.'),
  ['There are 1,571 characters in plays first performed before <i>The Merchant of Venice</i>. Each is compared with Shylock, and the chart shows how many fall at each level of likeness.',
   'The comparison is made in two ways. One uses the positions as they are. The other first removes what all the characters of one play have in common, so that a match is not simply a match between two plays.'],
  src=['Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters” (well supported).'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(6, 'Gerontus ranks first; Barabas ranks second and 17th',
  shot('tab-shylock-nearest.png', 'Shylock’s five nearest earlier and later characters', 'Gerontus, in <i>The Three Ladies of London</i> (1581), is first in both comparisons.'),
  ['The critics’ candidate does well. Barabas is second in one comparison and 17th in the other, out of 1,571.',
   'But the first place in both comparisons goes to a character few readers will know: Gerontus, in Robert Wilson’s <i>The Three Ladies of London</i>.'],
  src=['Site: the same case study.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html'), ('Gerontus’s page', CH + 'A15519_GERONTUS.html')])

S(6, 'Gerontus is the moneylender of Robert Wilson’s <i>The Three Ladies of London</i>',
  flow(('1581', 'The play is first performed. Bevington calls it “a popular play of 1581”.'),
       ('The loan', 'Gerontus, a Jew in Turkey, lends money to the Italian merchant Mercadore.'),
       ('The trial', 'Mercadore offers to turn Turk to escape the debt.'),
       ('The release', 'Gerontus forgives the debt rather than see him renounce his faith.')),
  ['<i>The Three Ladies of London</i> is a late morality play by the actor and playwright Robert Wilson. Its three ladies are Lucre, Love and Conscience.',
   'Gerontus appears in a short episode. He is the creditor, and he is the honest party: the Christian merchant is the one who breaks faith. Fifteen years before Shylock, the play puts a Jewish moneylender before a judge and lets him state his grievance.'],
  src=['bevington', 'Site: the same case study.'],
  live=[('Gerontus’s page', CH + 'A15519_GERONTUS.html')])

S(6, 'Gerontus and Shylock speak of a debt and of Christian dealing',
  cols(facs('facs-ladies.jpg', 'Gerontus, <i>The Three Ladies of London</i> (1581).', TL_ED,
            modern='“But many of you Christians make no conscience to falsify your faith and break your day. / I should have been paid at the month’s end, and now it is two year you have been away.”'),
       facs('facs-mv31.jpg', 'Shylock, <i>The Merchant of Venice</i> 3.1 (1596).', MV_ED, cls='rose'))
  + note('The two are in different groups on the site and are still the closest pair.'),
  ['Read side by side, the likeness is plain. Both speak as creditors. Both set their own dealing against the dealing of Christians. Both count: three months, two years, half a million.',
   'The ranking found the pair. It took a reading of the two speeches to see what the likeness consists of.'],
  src=[TL_SRC, MV_SRC],
  live=[('Gerontus', CH + 'A15519_GERONTUS.html'), ('Shylock', CH + 'A68727_SHYLOCK.html')])

S(6, 'Doran: Shakespeare presents the case for Shylock as eloquently as the case against him',
  source('doran', 'lib-doran-319.jpg', 'Doran, <i>Endeavors of Art</i>, p. 319.', 'Doran, page 319'),
  ['Doran notes that Shakespeare gave Shylock an eloquent plea in his own defence, and that a disputatious age was used to hearing both sides of a case argued.',
   'Gerontus is an earlier example of the same thing on the popular stage: the moneylender allowed to argue his case. The match shows likeness of speech. It does not show that Shakespeare read or saw Wilson’s play.'],
  src=['doran'], cls='pagewide')

S(6, 'Kyd’s Hieronimo is the ancestor critics name for Hamlet',
  q('Shakespeare, perhaps more than anyone else, seems to have specifically profited from Kyd’s works.', 'Lukas Erne, <i>Beyond The Spanish Tragedy: A Study of the Works of Thomas Kyd</i> (2001), p. 5')
  + source('bourus', 'lib-bourus-178.jpg', 'Bourus, <i>Young Shakespeare’s Young Hamlet</i>, p. 178.', 'Bourus, page 178'),
  ['The second case is Hamlet. The usual ancestor is Hieronimo, the grieving father and revenger of Thomas Kyd’s <i>The Spanish Tragedy</i> (about 1587). Lukas Erne, in his study of Kyd’s works, writes that Shakespeare, more than anyone else, profited from them.',
   'Terri Bourus, who disagrees with Erne about who wrote the first <i>Hamlet</i>, agrees about this debt. She writes that all scholars agree that <i>Hamlet</i> was deeply influenced by Kyd’s play, and she states the relation in one sentence: Shakespeare substitutes a young, unmarried revenger for Kyd’s old, married one.',
   'The site’s case study lists the line of revengers from Hieronimo to Hamlet to Vindice, as set out by Fredson Bowers.'],
  src=['Lukas Erne, <i>Beyond The Spanish Tragedy: A Study of the Works of Thomas Kyd</i> (Manchester University Press, 2001), p. 5.', 'bourus'], live=[('Hieronimo’s page', CH + 'A04942_HIERONIMO.html'), ('Hamlet’s page', CH + 'A11954_32_HAMLET.html')], cls='pagewide')

S(6, 'Hieronimo ranks 22nd of 2,111 earlier characters',
  '<div class="stack">' + shot('fig-hamlet-rank-a.png', 'Rank chart for Hamlet, first comparison') + shot('fig-hamlet-rank-b.png', 'Rank chart for Hamlet, second comparison') + '</div>'
  + note('22nd (top 1.1%) in one comparison and 115th (top 5.5%) in the other. High, and not first.'),
  ['By the time of <i>Hamlet</i> there are 2,111 earlier characters to compare. Hieronimo is 22nd in one comparison and 115th in the other.',
   'That is strong support for a real likeness, and it is not the closest likeness. Something else in Hamlet’s speech is nearer to other characters.'],
  src=['Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters” (well supported).'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(6, 'Both speak of grief that outruns words',
  cols(facs('facs-spt.jpg', 'Hieronimo, <i>The Spanish Tragedy</i> 3.2.', 'Edition of 1633 (London: Augustine Mathewes for Francis Grove). Boston Public Library copy, Internet Archive.'),
       facs('facs-hamlet.jpg', 'Hamlet, <i>Hamlet</i> 2.2.', FF_ED, cls='rose'))
  + note('The likeness is in the soliloquy of grief. Hamlet’s part has much else in it.'),
  ['Hieronimo’s lament is formal and patterned. Hamlet’s soliloquy turns on himself and on the player. The shared ground is a speaker alone, measuring his grief against his power to act.',
   'Hamlet also jokes, riddles, mocks and talks in prose, which Hieronimo seldom does. Those parts of his speech pull him elsewhere.'],
  src=['Page image: <i>The Spanish Tragedy, or, Hieronimo is mad againe</i> (London, 1633), Boston Public Library copy on the Internet Archive. The site’s text follows an earlier edition; EarlyPrint has no open page image of one.', FF_SRC],
  live=[('Hieronimo', CH + 'A04942_HIERONIMO.html'), ('Hamlet', CH + 'A11954_32_HAMLET.html')])

S(6, 'Scholars dispute who wrote the <i>Hamlet</i> of 1589',
  source('bourus', 'lib-bourus-209.jpg', 'Bourus, <i>Young Shakespeare’s Young Hamlet</i>, p. 209.', 'Bourus, page 209')
  + source('nosac', 'lib-nosac-547.jpg', 'Taylor and Loughnane, “The Canon and Chronology of Shakespeare’s Works”, p. 547.', 'Taylor and Loughnane, page 547'),
  ['A play about Hamlet was on the stage by 1589. Thomas Nashe mocks it in that year, Philip Henslowe records a performance in 1594, and Thomas Lodge recalls its ghost in 1596. None of the three names an author.',
   'One account, which goes back to Edmond Malone, holds that this play is lost and was written by Thomas Kyd. Lukas Erne and Darren Freebury-Jones follow it. Freebury-Jones calls the lost play the chief source of Shakespeare’s tragedy.',
   'Terri Bourus disputes each step. Malone’s case rested on his belief that Shakespeare wrote nothing before 1591, which no one now holds. R. B. McKerrow, W. W. Greg and E. A. J. Honigmann had already judged that Nashe’s words do not show Kyd to be the author. Bourus argues that the play of 1589 was Shakespeare’s own first version, that it survives as the quarto of 1603, and that he revised it about 1602. Gary Taylor and Rory Loughnane accept her case in the New Oxford Shakespeare and date the first version to late 1588 and the revision to 1602–3.',
   'Taylor and Loughnane state what is at stake: who wrote the early play “determines whether we consider it a source for Shakespeare’s later play, or an early version of that later play” (p. 544).',
   'In 2019 Bourus edited a double issue of <i>Critical Survey</i> on the quarto of 1603. In it Dennis McCarthy argues from the pamphlets of Nashe and Gabriel Harvey (1593–4) and from Ben Jonson that the play they knew was the text of the quarto, and from the title page, which says the play was acted “in the Cittie of London”, where playing stopped after the winter of 1594–5 (pp. 89–97). John V. Nance removes one obstacle to the early date: the supposed debt of the Troy speech to Marlowe and Nashe’s <i>Dido</i>, printed in 1594, rests on a change that editors made to the text of <i>Dido</i> from <i>Hamlet</i> itself (pp. 117–23).',
   'The issue does not speak with one voice. Douglas Bruster leaves the author of the early play open, “whether by Kyd or by Shakespeare” (p. 67), and still treats the quarto as a version of the Folio text, perhaps reported (p. 69). Rory Loughnane writes that there is “little agreement” about where the quarto comes from (p. 185). Outside the issue, Martin Wiggins’s catalogue of 2014 and Tiffany Stern’s article of 2013 keep the quarto as a later, derived text. The question is open.',
   'For this study the two accounts have different consequences. If the early play is lost, the closest ancestor of Hamlet may be a part that cannot be compared. If Bourus is right, nothing is missing: the first Hamlet answered Hieronimo within about two years. The site compares the Folio text, which on her account is the revised play of 1602–3. The quarto of 1603 is not among the plays on the site, so her account cannot be tested there yet.'],
  src=['bourus', 'nosac',
       'Terri Bourus, “Enter Shakespeare’s Young Hamlet, 1589”, <i>Actes des congrès de la Société française Shakespeare</i> 34 (2016).',
       'Terri Bourus, ed., “Canonizing Q1 Hamlet”, special double issue, <i>Critical Survey</i> 31.1/2 (2019): Dennis McCarthy, “Harvey’s 1593 ‘To Be and Not To Be’: The Authorship and Date of the First Quarto of Hamlet”, pp. 87–100; John V. Nance, “Shakespeare, Virgil and the First Hamlet”, pp. 113–29; Douglas Bruster, “Beautified Q1 Hamlet”, pp. 58–71; Rory Loughnane, “What Doesn’t Happen in Hamlet”, pp. 168–86.',
       'For the other account: Darren Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”, p. 5; Lukas Erne, <i>Beyond The Spanish Tragedy</i> (2001).'], cls='twopages')

S(6, 'Taylor finds Shakespeare’s phrasing, and none of Kyd’s, in a scene only the 1603 quarto has',
  cols('<p class="lead">Phrases in the scene that occur in only one other play of 1564–1614</p>'
       + bars([('Shakespeare', 12, 'b1'), ('Jonson', 3, 'b2'), ('Chapman', 2, 'b3'), ('Kyd', 0, 'b4')], unit='', top=12)
       + note('271 words, checked against 346 plays. 33 such phrases in all.'),
       q('Shakespeare did not need Thomas Kyd to teach him anything about Gothic ghosts. And we do not need a lost play by Thomas Kyd, or elaborate theories of unauthorised transmission, to explain anything in the text of Q1 <i>Hamlet</i>, or anything in the references to a play about Hamlet between 1589 and 1596.',
         'Gary Taylor, “Shakespeare’s Early Gothic Hamlet”, ' + CS31 + ', p. 19', 'inline rose')),
  ['The quarto of 1603 has one scene that the later texts lack. In it Horatio tells the Queen that Hamlet is back in Denmark, and she takes her son’s side against the King. Gary Taylor tested its 271 words against the 346 plays in Literature Online that were first acted between 1564 and 1614, looking for runs of two, three or four words that occur in only one other play.',
   'He found 33. Twelve are in Shakespeare, four times as many as in any other playwright, and eight of the twelve are in plays of 1588 to 1595. Of Kyd he reports: “Thomas Kyd, the alleged author of the 1589 ‘Ur-Hamlet’, has no parallels at all” (p. 10). In a second test, against 15,109 books printed in the same years, Shakespeare again came first.',
   'Taylor concludes that Shakespeare wrote the scene, and wrote it early, since it is far plainer than his writing of 1599 to 1602. He adds two arguments from the stage. The Ghost speaks to the living and frightens them, which the ghosts of Seneca and of Kyd do not do (pp. 5–7). The quarto ends like <i>Titus Andronicus</i>, with four deaths in under 200 words (pp. 14–16).',
   'Taylor is withdrawing his own earlier view here. In 1987 he had accepted the lost play by Kyd (p. 24, note 24).',
   'The test covers one short scene. It shows who wrote that scene; the early date of the whole quarto is argued from it and from the other evidence.'],
  src=['Gary Taylor, “Shakespeare’s Early Gothic Hamlet”, ' + CS31 + ', pp. 4–25. The figures are from pp. 9–13 and the Appendix, pp. 20–23.'])

S(6, 'The characters of the 1603 quarto are not those of the Folio',
  cols(q('Q1 offers a compelling portrait of an adolescent intensely focused on action', 'Tommaso Continisio, “‘Brief Let Me Be’: Telescoped Action and Characters in Q1 and Q2 Hamlet”, ' + CS31 + ', p. 150', 'inline'),
       q('an Ofelia who is assertive and aggressive, able to contend with the prince of Denmark not as a weepy girl but as a powerful young woman', 'Michael M. Wagoner, “Ofelia’s Interruption of Ophelia in Hamlet”, ' + CS31 + ', p. 53', 'inline rose'))
  + note('Hamlet is about 17, not 30. The Queen swears she knew nothing of the murder and sides with her son. The counsellor is Corambis, not Polonius.'),
  ['If the quarto of 1603 is the play of 1589, then the Hamlet who first answered Hieronimo is the Hamlet of that text, and he is a different part from the one on the site.',
   'Tommaso Continisio compares the characters in the two versions. In the quarto Yorick’s skull has lain in the earth “this dozen year”, which makes Hamlet about 17; in the longer text he is 30. The quarto prince goes straight at his revenge and asks his mother to help him. The Queen swears that she never knew of the murder, and in the scene Taylor tested she works with Horatio against the King (pp. 145–8).',
   'Michael M. Wagoner shows that in the nunnery scene the quarto’s Ofelia keeps breaking in on Hamlet, while the later Ophelia is talked over (pp. 47–53). Laurie Johnson counts 272 lines of the quarto with no counterpart in the later texts and finds that the word “heart” gathers in them around Corambis and his children; the name itself can be read as “two-hearted” (pp. 132–40).',
   'The debt to Kyd stays on either account. Johnson notes a line of Leartes in the quarto that echoes Hieronimo and remarks that Shakespeare in 1589 “could, of course, have been influenced by Kyd’s then-recent play” (p. 135). The likeness between Hamlet and Hieronimo that the site measures does not depend on a lost play.',
   'What the site cannot yet say is whether the quarto’s Hamlet stands nearer to Hieronimo than the Folio’s does. That comparison would be the test of the Bourus and Taylor account in the terms of this study.'],
  src=['Tommaso Continisio, “‘Brief Let Me Be’: Telescoped Action and Characters in Q1 and Q2 Hamlet”, ' + CS31 + ', pp. 144–52.',
       'Michael M. Wagoner, “Ofelia’s Interruption of Ophelia in Hamlet”, ' + CS31 + ', pp. 43–57.',
       'Laurie Johnson, “Unique Lines and the Ambient Heart of Q1 Hamlet”, ' + CS31 + ', pp. 130–43.'])

S(6, 'The site places Hamlet among the tavern railers, with the old Vices',
  shot('tab-hamlet-nearest.png', 'Hamlet’s five nearest earlier and later characters', 'His nearest earlier characters include Planet of <i>Jack Drum’s Entertainment</i>, Will Summers, the fool of Nashe’s <i>Summer’s Last Will and Testament</i>, and the Clown of <i>Orlando Furioso</i>.'),
  ['Hamlet’s group on the site is “Tosspots and tavern railers”, the group where the Vices of the interludes are found. His nearest earlier characters are satirists, a fool and a clown.',
   'This is the part of Hamlet that Hieronimo does not account for: the wordplay, the mockery, the antic disposition.'],
  src=['Site: the same case study, and the character page for Hamlet.'],
  live=[('Hamlet’s page', CH + 'A11954_32_HAMLET.html'), ('Tosspots and tavern railers', SITE + 'cluster_11.html')])

S(6, 'Weimann described the same kinship in 1978',
  source('weimann', 'lib-weimann-130.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, p. 130.', 'Weimann, page 130')
  + '<figure class="source second"><div class="cover"></div><div class="printed"><button type="button" class="zoom" data-zoom="assets/lib-weimann-150.jpg" aria-label="Enlarge the page">' + img('lib-weimann-150.jpg', 'Weimann, page 150') + '</button><figcaption>p. 150.</figcaption></div></figure>',
  ['Weimann reached the same place by another road. Hamlet, like the old morality Vice, sets the pace for wordplay and uses more puns than any other Shakespearean character. Yet Weimann adds that Hamlet is no Vice, and that his relations with the Vice are more tenuous than Richard III’s.',
   'A reading from the history of the stage and a result from computation agree, and both stop short of calling Hamlet a Vice.'],
  src=['weimann'], cls='twopages')

S(6, 'Hamlet is the closest earlier match for later malcontents',
  cols(source('doran', 'lib-doran-138.jpg', 'Doran, <i>Endeavors of Art</i>, p. 138.', 'Doran, page 138'),
       shot('fig-lineage.png', 'Lineage time line'), cls='lean-left')
  + note('Hamlet is Malevole’s closest earlier character in one comparison, and in the top 1% for Vindice in both.'),
  ['Looking forward from Hamlet, the line of descent holds better. Doran describes the malcontent as the favourite type in which the interests in psychology and in satire joined, “with his bitter wit exposing all the ugliness of the society around him”.',
   'On the site Hamlet is the closest earlier character to Malevole in one comparison and within the top 1% for Vindice in both. His later neighbours include Bosola, Flamineo, Iago and Lear.'],
  src=['doran', 'Site: the same case study.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html'), ('Malevole’s page', CH + 'A07074_MALEVOLE.html')])

S(6, 'Falstaff’s character has been argued over since 1777',
  cols('<figure class="source"><div class="cover big">' + img('lib-morgann-title.jpg', 'Title page of Morgann’s Essay, 1777') + '</div><div class="printed"><button type="button" class="zoom" data-zoom="assets/lib-morgann-4.jpg" aria-label="Enlarge the page">' + img('lib-morgann-4.jpg', 'Morgann, page 4') + '</button><figcaption>Morgann, <i>Essay</i> (1777), title page and p. 4.</figcaption></div></figure>',
       q('Cowardice <i>is not</i> the <i>Impression</i>, which the <i>whole</i> character of <i>Falstaff</i> is …', 'Morgann, pp. 4–5', 'gold'), cls='lean-left'),
  ['The third case is Falstaff. Maurice Morgann’s essay of 1777 is one of the first pieces of criticism to treat a dramatic character at length. He argues that the impression Falstaff’s whole character makes is not one of cowardice, whatever single actions suggest.',
   'Morgann’s distinction between what a character does and the impression the character makes is close to the distinction the site draws between role and voice.'],
  src=['morgann'], live=[('Falstaff’s page', CH + 'A11966_FALSTAFF.html')], cls='morgann')

S(6, 'The catalogue describes a knight; the site groups him with clowns',
  cols(source('wr', 'lib-wr-falstaff.jpg', 'Vol. 3, p. 362: <i>1 Henry IV</i> (no. 1059).', 'Catalogue entry for Falstaff'),
       shot('site-falstaff.png', 'Character page for Falstaff', 'Site group: Clowns, beggars and street sellers.'), cls='lean-left'),
  ['The catalogue gives Falstaff’s role: “an old, fat knight”. By role he belongs with knights and old men.',
   'By speech the site places him in “Clowns, beggars and street sellers”, the group Mouse belongs to.'],
  src=['wr'], live=[('Falstaff’s page', CH + 'A11966_FALSTAFF.html'), ('The clowns’ group', SITE + 'cluster_00.html')])

S(6, 'By speech his nearest earlier characters are clowns; by role they are old men and knights',
  cols(chips('Nearest by speech', ['Simplicity', 'Lance', 'Adam'], 'yes'), chips('Nearest by role description', ['old men', 'knights'], 'gold'))
  + facs('facs-h4.jpg', 'Falstaff, <i>1 Henry IV</i> 5.1.', 'First quarto (London: P. S. for Andrew Wise, 1598), Internet Archive.', cls='wide slim')
  + note('For 82% of characters, the ten nearest by speech and the ten nearest by role description have no one in common.'),
  ['The case study compares two kinds of neighbour. One list is made from the speeches. The other is made from the catalogue’s descriptions of the roles.',
   'For Falstaff the lists differ completely: clowns by speech, old men and knights by role. That is true of most characters. For 82% of them the two lists of ten have no one in common. A genealogy has to say whether it follows voice or role.'],
  src=['Site: Case studies, “Falstaff sounds like earlier clowns and is described like earlier knights” (tentative).',
       'Page image: <i>The History of Henrie the Fourth</i> (London, 1598), scan on the Internet Archive (archive.org/details/shakespearehenryivQ1).'],
  live=[('Open this case study', CS + 'rq08-style-vs-function.html')])

S(6, 'Weimann traced Falstaff to the stage clown Tarlton',
  source('weimann', 'lib-weimann-191.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, p. 191.', 'Weimann, page 191'),
  ['Weimann’s account is from theatre history. Will Kempe probably acted Falstaff, as Tarlton had acted the clown’s part in <i>The Famous Victories of Henry V</i>; in that respect Falstaff was “an immortalized Tarlton”.',
   'The history of the actors and the comparison of speech point the same way: Falstaff’s voice descends from the clown.'],
  src=['weimann'], cls='pagewide')

# ================================================================ 7. Other fields
S(7, 'The same method applies to any drama with speech prefixes',
  flow(('A printed play', 'Every speech is assigned to a speaker by its prefix.'),
       ('One part', 'All the speeches of one speaker are gathered.'),
       ('A position', 'The language model reads the part and places it.'),
       ('Groups and ranks', 'Clustering finds the groups. Dates give the order.')),
  ['Nothing in the method is special to English. Spanish Golden Age drama, French classical drama and Korean drama all come as printed texts in which each speech is assigned to a speaker.',
   'The two questions carry over unchanged. How are types of voice distributed? Which earlier characters does a later one most resemble? A language model trained on the language in question is needed.'])

S(7, 'In the novel, dialogue can be gathered by character',
  flow(('A novel', 'Narration and dialogue are mixed, and speakers are not always named.'),
       ('Attribution', 'Each quoted speech is assigned to a character. This is the main preparatory work.'),
       ('One voice', 'All that a character says is gathered into one part.'),
       ('Comparison', 'The characters of many novels are placed and grouped together.')),
  ['A novel does not have speech prefixes, so the dialogue has to be assigned to speakers first. That is laborious, though tools for it exist.',
   'Once it is done, the characters of a century of novels can be placed and grouped as the characters of the plays are here, and the same questions about types and descent can be asked.'])

S(7, 'Records of speech outside literature: trials, sermons, debates',
  '<div class="cards"><div class="c1"><h3>Trials</h3><p>Records name the judge, the accused and each witness.</p></div><div class="c2"><h3>Sermons</h3><p>Each sermon has a preacher, a date and a place.</p></div><div class="c3"><h3>Debates</h3><p>Parliamentary records name every speaker.</p></div></div>'
  + note('A historian can ask whether people of the same rank, region or trade speak alike, and how a manner of speaking spreads over time.'),
  ['The method needs only texts divided by speaker and some records about the speakers. Many historical sources have that form.',
   'The ranking by date that was used for Shylock and Hamlet can show, in such sources, where a manner of speaking first appears and who takes it up.'])

S(7, 'What a new project needs',
  flow(('Texts', 'Transcribed, in a consistent form.'),
       ('Speakers', 'Each passage assigned to a speaker or an author.'),
       ('Records', 'Dates and other facts to compare the results with.'),
       ('A way back', 'A site or table that links every result to the text.')),
  ['The fourth item matters most for scholars in the humanities. A number is a pointer to passages that must then be read. The site was built so that every figure leads back to a character’s page and the full speech.'],
  live=[('The site’s methods page', SITE + 'methods.html')])

# ================================================================ 8. Close
S(8, 'Distribution: the clowns. Genealogy: Gerontus and Shylock',
  cols(shot('map-clowns.png', 'The Map showing only Clowns, beggars and street sellers'),
       facs('facs-ladies.jpg', 'Gerontus, 1581.', 'Tudor Facsimile Texts facsimile (1911) of the 1584 edition.')
       + facs('facs-mv31.jpg', 'Shylock, 1596.', 'Quarto of 1600, Harry Ransom Center copy, from EarlyPrint.', cls='rose'))
  + note('A comparison of 6,466 parts led to one group and to two speeches. The speeches still have to be read.'),
  ['The two words of the title come down to two pictures. Distribution: one group of voices, the clowns, found across 206 plays. Genealogy: one pair of speeches, fifteen years apart.',
   'In both cases the computation did the part of the work that no reader could do, comparing every part with every other. It then handed back a short list of passages for a reader to judge.'],
  live=[('Open the Map', MAP)])

S(8, 'Limits of the evidence',
  '<div class="cards"><div class="c1"><h3>Likeness of speech</h3><p>The comparison measures how alike two parts are in language. It does not measure plot, staging or costume.</p></div><div class="c2"><h3>What survives</h3><p>It covers surviving plays, one edition of each, and parts of 150 words or more.</p></div><div class="c3"><h3>No proof of contact</h3><p>It cannot show who read or saw what.</p></div></div>',
  ['A close match between two characters shows that they speak alike. Whether one dramatist knew the other’s play is a separate question, to be settled by other evidence.',
   'The labels on the case studies (“well supported”, “tentative” and so on) are part of the result and should be quoted with it.'],
  live=[('The site’s methods page', SITE + 'methods.html')])

S(8, 'Address and sources',
  '<div class="closing"><p class="addr">hkim1596.github.io/early-modern-drama-character-clustering<br>github.com/hkim1596/early-modern-drama-character-clustering</p><div class="shelf">'
  + ''.join(img(WORKS[k][0], 'Cover: ' + WORKS[k][1].split(',')[0]) for k in ('burrows', 'craig', 'doran', 'bevington', 'weimann', 'salingar', 'lost', 'wr', 'bourus', 'nosac', 'morgann'))
  + '</div><p class="by">Heejin Kim, Kyungpook National University</p></div>',
  ['Play texts: EEBO-TCP. Records: Wiggins and Richardson, <i>British Drama 1533–1642: A Catalogue</i>; DEEP: Database of Early English Playbooks.'],
  src=list(WORKS.keys()),
  live=[('Open the site', SITE + 'index.html')])

# ================================================================ page
n = len(slides)
parts, options = [], []
last_sec = None
sec_first = {}
for i, s in enumerate(slides, 1):
    sec_first.setdefault(s['sec'], i)
for i, s in enumerate(slides, 1):
    plain = html.unescape(''.join(c for c in __import__('re').sub(r'<[^>]+>', '', s['title']))) or 'Title'
    seclab = f"{s['sec']}. {SECTIONS[s['sec']]}"
    if s['sec'] != last_sec:
        if last_sec is not None:
            options.append('</optgroup>')
        options.append(f'<optgroup label="{html.escape(seclab)}">')
        last_sec = s['sec']
    options.append(f'<option value="{i}">{i:02d} · {html.escape(plain)}</option>')
    head = f'<h2 class="slide-title">{s["title"]}</h2>' if s['title'] else ''
    live = ''
    if s['live']:
        live = '<div class="livebar"><span>On the site</span>' + ''.join(
            f'<button type="button" data-open="{u}" data-label="{html.escape(l)}">{l}</button>' for l, u in s['live']) + '</div>'
    srcs = ''
    if s['src']:
        items = ''.join(f'<li>{WORKS[k][1] + "." if k in WORKS else k}</li>' for k in s['src'])
        srcs = f'<h3>Sources</h3><ul class="srclist">{items}</ul>'
    more = ''.join(f'<p>{p}</p>' for p in s['more'])
    parts.append(f'''<article class="slide sec{s['sec']} {s['cls']}" id="slide-{i}" data-n="{i}" data-title="{html.escape(plain)}" data-section="{s['sec']}">
<section class="stage" aria-label="Slide {i} of {n}">
<header class="stage-heading"><p class="section-heading">{seclab}</p><span class="stage-number">{i:02d} <span>/ {n}</span></span></header>
{head}
<div class="visual">{s['visual']}</div>
{live}
</section>
<section class="reading" aria-label="Fuller information for slide {i}">
<p class="eyebrow">Fuller information</p>
<div class="prose">{more}</div>
{srcs}
</section>
</article>''')
options.append('</optgroup>')

toc = ''.join(f'<li><button type="button" data-goto="{sec_first[k]}"><span>{k}. {v}</span><small>{sec_first[k]}–{(sec_first.get(k + 1, n + 1)) - 1}</small></button></li>' for k, v in SECTIONS.items())

doc = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{EN}</title>
<meta name="description" content="Presentation: {EN}. Heejin Kim, Kyungpook National University.">
<link rel="stylesheet" href="deck.css">
</head><body>
<!-- Generated by code/talk_character_types/build.py. Edit there, not here. -->
<a class="skip-link" href="#deck">Skip to the slides</a>
<header class="site-header">
<a class="brand" href="{SITE}index.html">Early Modern Drama <span>Presentation</span></a>
<nav class="site-links" aria-label="The site"><button type="button" data-open="{MAP}" data-label="Map">Map</button><button type="button" data-open="{SITE}cluster_evidence.html" data-label="Groups">Groups</button><button type="button" data-open="{CS}index.html" data-label="Case studies">Case studies</button></nav>
</header>
<div class="course-heading"><h1>{EN}</h1><p lang="ko">{KO}</p></div>
<div class="toolbar">
<button type="button" id="toc-open">Contents</button>
<div class="slide-selector"><label for="slide-select">Slide</label><select id="slide-select">{''.join(options)}</select></div>
<button type="button" id="all">All slides</button>
<button type="button" id="print">Print</button>
<button type="button" id="present" class="primary">Present</button>
</div>
<main id="deck">
<div class="progress" aria-hidden="true"><div id="progress-bar"></div></div>
{chr(10).join(parts)}
</main>
<nav class="slide-navigation" aria-label="Slide controls">
<button type="button" id="prev">← Previous</button>
<div class="slide-position"><b id="pos"></b><span id="pos-section"></span></div>
<button type="button" id="next" class="primary">Next →</button>
</nav>
<dialog id="toc-dialog" aria-labelledby="toc-title"><div class="dialog-top"><h2 id="toc-title">Contents</h2><button type="button" data-close>Close ×</button></div><ol class="toc">{toc}</ol></dialog>
<dialog id="site-dialog" aria-labelledby="site-dialog-title"><div class="dialog-top"><div><p class="dialog-kicker">From the site</p><h2 id="site-dialog-title"></h2></div><div class="dialog-actions"><a id="site-dialog-link" target="_blank" rel="noopener">Open in a new tab ↗</a><button type="button" data-close>Close ×</button></div></div><div id="site-frame-host"></div></dialog>
<dialog id="figure-dialog" aria-label="Enlarged picture"><div class="dialog-top"><h2>Enlarged</h2><button type="button" data-close>Close ×</button></div><div class="figure-scroll"><img id="figure-image" alt=""></div></dialog>
<dialog id="print-dialog" aria-labelledby="print-title"><div class="dialog-top"><h2 id="print-title">Print</h2><button type="button" data-close>Close ×</button></div><p>Choose what to print. In the print window, choose “Save as PDF” to make a file.</p><div class="print-choices"><button type="button" class="primary" data-print="slides">Slides only, one per page</button><button type="button" data-print="notes">Slides with the fuller information</button></div></dialog>
<script src="deck.js"></script>
</body></html>
'''
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(doc)
print('slides:', n)
