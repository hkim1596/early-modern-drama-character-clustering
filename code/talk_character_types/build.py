import re
"""Build the presentation pages for
"The Distribution and Genealogy of Character Types in Early Modern English Drama, Traced with Deep Learning".

Writes docs/talks/character-types/index.html. Each slide has a stage (what is shown to the room)
and, below it, fuller information with sources. Buttons on a slide open pages of this site,
including the interactive Map, inside the presentation.

The images in assets/ come from capture_site.js (screenshots of this site) and
library_excerpts.py (covers and marked passages from printed books and articles).
Usage: python3 code/talk_character_types/build.py
"""
import os, html, json, random, re
from pathlib import Path

HERE = Path(__file__).resolve().parent

import hashlib
_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'talks', 'character-types')
# The addresses of the stylesheet and the script carry a mark of their contents, so that a browser
# that holds an older copy fetches the new one after every change.
ASSET_V = hashlib.md5(open(os.path.join(_dir, 'deck.css'), 'rb').read() + open(os.path.join(_dir, 'deck.js'), 'rb').read()).hexdigest()[:8]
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


# Slides with much on them: boxes and gaps are set closer, so that nothing runs past the foot of the slide.
TIGHT = ('Two things are traced', 'A part becomes a list', 'The model gives every speech', 'Clustering finds where', 'The Map shows every', 'The Map limited', 'Pointing at a dot', 'The catalogue identifies 32', 'The comparison cannot date', 'Most plays of the period', 'Hamlet’s own speech', 'Two clowns from', 'Moll Cutpurse', 'Falstaff’s character', 'A part becomes', 'Critics have traced lines',
         'A Vice, a clown and a braggart', 'They speak like other', 'Distribution: the clowns', 'Allegorical voices', 'Gerontus ranks first',
         'The quarto’s Hamlet is nearer', 'After <i>Hamlet</i>')


def S(sec, title, visual, more, src=(), live=(), cls=''):
    """sec: section number; visual: HTML shown on the stage; more: paragraphs of fuller information;
    src: keys of WORKS or plain strings; live: (label, address) pairs opened inside the presentation."""
    if title.startswith(TIGHT):
        cls += ' tight'
    slides.append(dict(sec=sec, title=title, visual=visual, more=more, src=src, live=live, cls=cls))


def img(name, alt, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="assets/{name}" alt="{html.escape(alt)}" loading="lazy">'


def shot(name, alt, cap='', cls=''):
    """A picture of the site or one of its charts. A click enlarges it."""
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return f'<figure class="shot {cls}"><button type="button" class="zoom" data-zoom="assets/{name}" aria-label="Enlarge: {html.escape(alt)}">{img(name, alt)}</button>{c}</figure>'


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


def ranktable(head, rows):
    """A small table of places in a ranking. A cell is text, or (text, class): n = a number, near = close, far = distant."""
    def cell(c, tag='td'):
        if isinstance(c, tuple):
            return f'<{tag} class="{c[1]}">{c[0]}</{tag}>'
        return f'<{tag}>{c}</{tag}>'
    h = ''.join(f'<th{" class=n" if i else ""}>{x}</th>' for i, x in enumerate(head))
    return '<table class="rt"><thead><tr>' + h + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(cell(c) for c in r) + '</tr>' for r in rows) + '</tbody></table>'


def divbars(rows, top):
    """Bars that run left for a negative value and right for a positive one. rows: (label, value)."""
    out = ['<div class="div">']
    for lab, v in rows:
        w = 100 * abs(v) / top
        out.append(f'<div class="drow"><span>{lab}</span><div class="l">' + (f'<i style="width:{w:.1f}%"></i>' if v < 0 else '')
                   + '</div><div class="r">' + (f'<i style="width:{w:.1f}%"></i>' if v > 0 else '') + f'</div><b>{v:+.1f}</b></div>')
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


def beside(picture, items, under=None):
    """A picture with its key points in a column of boxes at its side, and, if wanted, a row of boxes under both."""
    out = f'<div class="beside">{picture}<div class="keys col">' + ''.join(f'<div class="{c}"><b>{a}</b> <span>{b}</span></div>' for a, b, c in items) + '</div></div>'
    return out + (keys(*under) if under else '')


def kcol(head, items):
    """A column of key boxes under a label."""
    return (f'<div class="keyfig"><h3>{head}</h3><div class="keys col">'
            + ''.join(f'<div class="{c}"><b>{a}</b> <span>{b}</span></div>' for a, b, c in items) + '</div></div>')


def rows(*items):
    """Full-width rows: a name at the left, a few words at the right."""
    return '<div class="cards rows">' + ''.join(f'<div class="c{i % 3 + 1}"><h3>{a}</h3> <p>{b}</p></div>' for i, (a, b) in enumerate(items)) + '</div>'


def flow(*steps):
    return '<div class="flow">' + ''.join(f'<div class="step s{i % 4}"><span>{i + 1}</span> <b>{a}</b> <p>{b}</p></div>' for i, (a, b) in enumerate(steps)) + '</div>'


def chain(items, seps=None, head=''):
    """A row of boxes joined by signs: a line of descent, or steps. items: (title, text, colour k1..k4)."""
    seps = seps or ['→'] * (len(items) - 1)
    out = []
    for i, (a, b, c) in enumerate(items):
        out.append(f'<div class="node {c}"><b>{a}</b>' + (f' <p>{b}</p>' if b else '') + '</div>')
        if i < len(items) - 1:
            out.append(f'<span class="sep">{seps[i]}</span>')
    h = f'<h3>{head}</h3>' if head else ''
    return f'<div class="keyfig">{h}<div class="chain">' + ''.join(out) + '</div></div>'


def keys(*items):
    """Key information in boxes: a figure or a word in large type, a few words under it. items: (large, small, colour k1..k3)."""
    return '<div class="keys">' + ''.join(f'<div class="{c}"><b>{a}</b> <span>{b}</span></div>' for a, b, c in items) + '</div>'


def pairs(head, items):
    """Small two-line cards: a word above, what goes with it below."""
    return (f'<div class="keyfig"><h3>{head}</h3><div class="pairs">'
            + ''.join(f'<div><b>{a}</b> <span>{b}</span></div>' for a, b in items) + '</div></div>')


def survival():
    """McInnis and Steggle's three figures as one bar."""
    total, kept, lost = 3000, 543, 744
    rest = total - kept - lost
    return ('<div class="keyfig"><h3>About 3,000 plays written for the commercial theatres</h3><div class="share">'
            f'<div class="a" style="flex:{kept}"><b>543</b> <span>survive</span></div>'
            f'<div class="b" style="flex:{lost}"><b>744</b> <span>lost, and known by a title or a record</span></div>'
            f'<div class="c" style="flex:{rest}"><b>about 1,700</b> <span>lost without a trace that can be identified</span></div></div></div>')


def vectors():
    """Three parts as rows of numbers: real values from the data (embedding_example.json)."""
    d = json.loads((HERE / 'embedding_example.json').read_text())
    def strip(name):
        cells = []
        for v in d[name]['adj']:
            a = min(1.0, abs(v) / d['scale'])
            col = '30,116,141' if v > 0 else '171,73,96'
            cells.append(f'<i style="background:rgba({col},{a:.2f})"></i>')
        return '<div class="strip">' + ''.join(cells) + '</div>'
    nums = ', '.join(f'{v:.3f}'.replace('-', '−') for v in d['mouse']['stored'])
    like = lambda v: f'{v:.2f}'.replace('-', '−')
    return f'''<div class="vectors">
<p class="stored"><b>Mouse’s part, as the model returns it:</b> <span>{nums}, … </span> <em>1,536 numbers</em></p>
<div class="vrow c1"><span>Mouse</span>{strip('mouse')}</div>
<div class="vrow c1"><span>Lance</span>{strip('lance')}</div>
<div class="vrow c2"><span>Tamburlaine</span>{strip('tamburlaine')}</div>
<div class="vres"><div class="c1"><b>Mouse and Lance</b> <span>the same direction in {d['agree']['ml']}% of the numbers</span> <em>likeness {like(d['like']['ml'])}</em></div>
<div class="c2"><b>Mouse and Tamburlaine</b> <span>the same direction in {d['agree']['mt']}% of the numbers</span> <em>likeness {like(d['like']['mt'])}</em></div></div>
</div>'''


def axis(y0, y1, events, bands=(), h=250, step=5):
    """A line of years with marked events. events: (year, label, level, colour class); bands: (from, to, level, class)."""
    x = lambda yr: 60 + (yr - y0) * 1060 / (y1 - y0)
    base = h - 46
    out = [f'<svg class="axis" viewBox="0 0 1180 {h}" role="img" aria-label="Years {y0} to {y1}">',
           f'<line class="base" x1="{x(y0)}" y1="{base}" x2="{x(y1)}" y2="{base}"/>']
    for yr in range(y0, y1 + 1, step):
        out.append(f'<line class="tick" x1="{x(yr)}" y1="{base}" x2="{x(yr)}" y2="{base + 8}"/><text class="yr" x="{x(yr)}" y="{base + 30}">{yr}</text>')
    for a, b, lev, c in bands:
        out.append(f'<rect class="band {c}" x="{x(a)}" y="{base - 14}" width="{x(b) - x(a)}" height="28" rx="6"/>')
    for ev in events:
        yr, lab, lev, c = ev[:4]
        ty = base - 34 - lev * 46
        out.append(f'<line class="stem {c}" x1="{x(yr)}" y1="{base}" x2="{x(yr)}" y2="{ty + 8}"/><circle class="{c}" cx="{x(yr)}" cy="{base}" r="8"/>')
        lines = re.sub(r'<i>(.*?)</i>', r'<tspan font-style="italic">\1</tspan>', lab).split('|')
        anchor = ev[4] if len(ev) > 4 else ('end' if yr > y1 - (y1 - y0) * .12 else ('start' if yr < y0 + (y1 - y0) * .1 else 'middle'))
        dx = {'end': -8, 'start': 8, 'middle': 0}[anchor]
        for k, ln in enumerate(lines):
            cls = 'ev b' if k == 0 else 'ev'
            out.append(f'<text class="{cls} {c}" x="{x(yr) + dx}" y="{ty - (len(lines) - 1 - k) * 21}" style="text-anchor:{anchor}">{ln}</text>')
    out.append('</svg>')
    return ''.join(out)


def scale(lo, hi, ticks, marks):
    """A scale with named points. ticks: (value, label); marks: (value, label, colour class, level)."""
    x = lambda v: 80 + (v - lo) * 1020 / (hi - lo)
    out = ['<svg class="axis" viewBox="0 0 1180 190" role="img" aria-label="Scale">', f'<line class="base" x1="{x(lo)}" y1="120" x2="{x(hi)}" y2="120"/>']
    for v, lab in ticks:
        out.append(f'<line class="tick" x1="{x(v)}" y1="106" x2="{x(v)}" y2="134"/><text class="yr" x="{x(v)}" y="160">{lab}</text>')
    for v, lab, c, lev in marks:
        ty = 78 - lev * 34
        out.append(f'<line class="stem {c}" x1="{x(v)}" y1="120" x2="{x(v)}" y2="{ty + 8}"/><circle class="{c}" cx="{x(v)}" cy="120" r="9"/><text class="ev b {c}" x="{x(v)}" y="{ty}" style="text-anchor:middle">{lab}</text>')
    out.append('</svg>')
    return ''.join(out)


def chips(title, items, c):
    return f'<div class="chipset {c}"><h3>{title}</h3><p>' + ''.join(f'<span>{i}</span>' for i in items) + '</p></div>'


CS = SITE + 'case-studies/'
CH = SITE + 'characters/'

# ================================================================ 1. The question
S(1, '', f'''<div class="titlepage"><div>
<h1 lang="ko">{KO}</h1>
<p class="en-title">{EN}</p>
<div class="byrow"><p class="by"><b>Heejin Kim</b><br>Department of English Language and Literature<br>Digital Humanities Engineering Center<br>Kyungpook National University</p>
<figure class="qr"><img src="assets/qr-site.png" alt="QR code for the site: hkim1596.github.io/early-modern-drama-character-clustering"><figcaption>The site<br><span>hkim1596.github.io/early-modern-drama-character-clustering</span></figcaption></figure></div>
</div>{img('map-all.png', 'The Map of the site: every character as a coloured dot')}</div>''',
  ['This presentation follows two questions that the site was built to answer. Where does each type of dramatic voice occur across the plays of the period? And which earlier characters does a later character most resemble?',
   'The pages work as slides and as a reading text. Each slide has fuller information below it, with the sources. Buttons on the slides open the site’s own pages, including the interactive Map, without leaving the presentation.'],
  live=[('Open the Map', MAP), ('Open the site', SITE + 'index.html')], cls='title')

S(1, '6,466 speaking characters in 494 plays, 1520 to 1641',
  '''<div class="beside half"><div class="numbers grid2"><div class="n1"><b>494</b> <span>plays</span></div><div class="n2"><b>6,466</b> <span>speaking characters</span></div><div class="n3"><b>25</b> <span>groups of voices</span></div><div class="n4"><b>1520–1641</b> <span>years covered</span></div></div>'''
  + '<div class="keys col"><div class="k2"><b>a few dozen</b> <span>characters that one reader can compare closely</span></div><div class="k1"><b>6,466</b> <span>parts in the surviving plays, set side by side</span></div></div></div>',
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
  + keys(('Kept', 'how often each word occurs', 'k1'), ('Not kept', 'the order of the words, and who is spoken to', 'k3')),
  ['The counts on the right were made from the text of Shylock’s part as it stands on the site. The ten commonest words are words that every speaker uses.',
   'A counting method compares such tables. Two parts are alike if their tables are alike. Nothing else about the speech enters the comparison.'],
  src=['Counts from the text of Shylock’s part on the site (EEBO-TCP transcription, modernized spelling).', MV_SRC],
  live=[('Shylock’s page on the site', CH + 'A68727_SHYLOCK.html')])

S(2, 'Counting sets aside word order',
  cols('''<div class="order"><p><span class="tk a">I</span><span class="tk b">am</span><span class="tk c">not</span><span class="tk d">that</span><span class="tk a">I</span><span class="tk e">play</span></p>
<p><span class="tk a">I</span><span class="tk e">play</span><span class="tk c">not</span><span class="tk d">that</span><span class="tk a">I</span><span class="tk b">am</span></p></div>
<table class="counts"><tr><th>I</th><th>am</th><th>not</th><th>that</th><th>play</th></tr><tr><td>2</td><td>1</td><td>1</td><td>1</td><td>1</td></tr></table>''',
       facs('facs-viola.jpg', 'Viola, <i>Twelfth Night</i> 1.5.', FF_ED), cls='even')
  + keys(('Line 1', 'Viola, in <i>Twelfth Night</i>', 'k1'), ('Line 2', 'the same six words in another order', 'k2'), ('Result', 'a different meaning and the same counts', 'k3')),
  ['Viola’s line tells Olivia that she is acting a part. The rearranged line says the opposite: that the speaker is not acting. A table of counts cannot tell the two apart.',
   'For the question of authorship this loss does not matter much, because a writer’s rates of common words hold whatever the sentence says. For the question of what kind of part a speech belongs to, it matters a great deal.'],
  src=[FF_SRC],
  live=[('Viola’s page on the site', CH + 'A11954_13_VIOLA.html')])

S(2, 'Counting treats a word as the same word wherever it stands',
  cols(facs('facs-mv33.jpg', 'Shylock, <i>The Merchant of Venice</i> 3.3.', MV_ED),
       facs('facs-cordelia.jpg', 'Cordelia, <i>King Lear</i> 1.1.', FF_ED, cls='rose'))
  + keys(('Shylock’s bond', 'a legal contract', 'k2'), ('Cordelia’s bond', 'a daughter’s duty', 'k3'), ('The count', '“bond”, once in each', 'k1')),
  ['Shylock’s bond is the signed contract by which Antonio owes him a pound of flesh. Cordelia’s bond is the tie between child and parent. The word is the same and the meaning is not.',
   'A reader settles the meaning from the words around it: “have my” in one case, “love”, “majesty” and “according to” in the other. A counting method does not look at those surrounding words.'],
  src=[MV_SRC, FF_SRC])

S(2, 'Word counts are good evidence of authorship',
  source('craig', 'lib-craig-22.jpg', 'Craig, “Authorship” (2012), p. 22.', 'Craig, Authorship, page 22')
  + chain([('A whole play', 'or a long scene', 'k1'), ('The rates of common words', 'the, and, I, you, not', 'k2'), ('Who wrote it?', 'the question that counting answers best', 'k3')])
  + keys(('Counting', 'remains the better evidence of who wrote a part', 'k1'), ('A different question', 'what kind of part is it? That needs a different method', 'k2')),
  ['Hugh Craig states the case for counting. Readers hear an author’s voice in a phrase or a favourite word, and the traces of that voice in the rates of single words can be measured.',
   'This presentation does not set the newer method against that result. Counting remains the better evidence of who wrote a part. The claim is narrower: a different method is needed for a different question, the question of what kind of part it is.'],
  src=['craig'], cls='pagewide withkey')

S(2, 'A language model reads each word with the words around it',
  cols('<p class="ctx">I’ll <u>have</u> <u>my</u> <mark>bond</mark>.</p><p class="sense s1">a contract</p>',
       '<p class="ctx">I <u>love</u> your <u>majesty</u><br><u>According</u> to <u>my</u> <mark class="rose">bond</mark></p><p class="sense s2">a duty</p>')
  + keys(('Trained on', 'a very large amount of text', 'k1'), ('Learned from it', 'which words are used together, and in what order', 'k2')),
  ['A language model of the kind used here is a deep learning system. It was trained by reading a very large body of text and learning to predict words from their context.',
   'As a result it does not give “bond” one fixed value. It gives the word a value that depends on the underlined words near it. The two bonds therefore come out differently, as they do for a reader.'])

S(2, 'A part becomes a list of 1,536 numbers',
  vectors()
  + keys(('One strip', 'the first 120 of a part’s 1,536 numbers', 'k2'), ('Blue', 'a number above zero', 'k1'), ('Red', 'a number below zero', 'k3'), ('Stronger colour', 'a larger number', 'k2')),
  ['This is what the model returns. It reads everything a character says and gives back 1,536 numbers. The list is called an embedding. No single number has a meaning that can be named. What carries meaning is the pattern of the whole list.',
   'Two parts are compared by comparing their lists, number by number. Mouse and Lance, the two clowns, point the same way in 62 of every 100 numbers. Mouse and Tamburlaine do so in 47 of every 100, which is what chance would give.',
   'The likeness of two parts is one figure made from all 1,536 comparisons. It runs from −1 to 1. For Mouse and Lance it is 0.36. For Mouse and Tamburlaine it is −0.10.',
   'A list of 1,536 numbers is a position in a space with 1,536 directions. The Map on the site reduces that to two directions so that it can be drawn, and loses some detail in doing so. Every figure in this presentation is computed from the full lists.',
   'The first line of the slide gives the numbers as the model returns them for Mouse. The strips show the numbers the site uses, after each part has been set against the other parts of its own play.'],
  src=['The numbers are those of the site’s data for Mouse (<i>Mucedorus</i>), Lance (<i>The Two Gentlemen of Verona</i>) and Tamburlaine (<i>1 Tamburlaine</i>).'],
  live=[('Mouse’s page', CH + 'A07859_MOUSE.html')], cls='vecslide')

S(2, 'The model gives every speech a position',
  cols('''<ol class="speeches">
<li class="c1">''' + img('facs-muc.jpg', 'Original print: Mouse, Mucedorus') + '''<span>Mouse, <i>Mucedorus</i> (edition of 1606)</span></li>
<li class="c1">''' + img('facs-lance.jpg', 'Original print: Lance, The Two Gentlemen of Verona') + '''<span>Lance, <i>The Two Gentlemen of Verona</i> (First Folio, 1623)</span></li>
<li class="c2">''' + img('facs-tam.jpg', 'Original print: Tamburlaine') + '''<span>Tamburlaine, <i>1 Tamburlaine</i> (edition of 1605)</span></li></ol>''',
       scatter(), cls='lean-right')
  + keys(('Near', 'written in a similar way', 'k1'), ('Far', 'written differently', 'k3'), ('A sketch', 'on the site a position comes from the character’s whole part', 'k2')),
  ['The model turns a speech into a list of numbers. The list can be treated as a position, as a pair of numbers gives a position on a map. Speeches that are alike in vocabulary, syntax, subject and manner come out near one another.',
   'On the site each character is represented by everything the character says. Names are hidden and spelling is modernized first, so that the position reflects the manner of speaking and not the names in the play.',
   'Two clowns talking about a horse and a dog lie close together. A conqueror speaking of fate and fortune lies far from both.',
   'In modern spelling the three lines read: “I tell you what sir, as I was going a field to serve my father’s great horse”; “I think Crab my dog be the sourest natured dog that lives”; “I hold the Fates bound fast in iron chains, / And with my hand turn Fortune’s wheel about”.'],
  src=[MUC_SRC, FF_SRC, 'Page image: <i>Tamburlaine the Greate</i> (London: Edward Allde for Edward White, 1605), Boston Public Library copy on the Internet Archive.'],
  live=[('Mouse’s page', CH + 'A07859_MOUSE.html')])

S(2, 'Clustering finds where the positions gather',
  livemap('map-all.png', 'The Map with all 25 groups')
  + keys(('25 groups', 'found from the speeches', 'k1'), ('Not defined beforehand', 'the names were given afterwards', 'k2'), ('Regions, not boxes', 'a part at the edge shares features with the next group', 'k3')),
  ['Clustering is the step that finds groups among the positions. The method is told how many groups to find and nothing about what they should be. The names of the groups (for example “Clowns, beggars and street sellers”) were given afterwards, from the members and their distinctive words.',
   'A group has a centre and an edge. Characters near the centre are typical of it. Characters at the edge share features with neighbouring groups, so the groups should be read as regions of a continuous space and not as boxes.'],
  live=[('Open the Map in a larger window', MAP), ('All 25 groups', SITE + 'cluster_evidence.html')], cls='live')

S(2, 'The two methods find different neighbours for the same character',
  '''<div class="versus"><div class="v1"><h3>Word counts</h3><dl><dt>What is compared</dt><dd>how often the 200 commonest words occur</dd><dt>A neighbour found only this way more often has</dt><dd class="tags"><span class="tag">the same author</span></dd></dl></div>
<div class="v2"><h3>Language model</h3><dl><dt>What is compared</dt><dd>the whole part, read in order</dd><dt>A neighbour found only this way more often has</dt><dd class="tags"><span class="tag">the same gender</span><span class="tag">the same rank</span><span class="tag">the same genre</span></dd></dl></div></div>'''
  + keys(('0.2 to 0.4 of 10', 'nearest neighbours that the two methods share, on average', 'k3')),
  ['One of the case studies on the site makes this comparison directly. For each character it finds the ten nearest neighbours by word counts and the ten nearest by the language model. The two lists hardly overlap.',
   'The neighbours found only by counting more often share the character’s author. The neighbours found only by the language model more often share the character’s gender, social rank and genre. Counting is the better guide to who wrote a part. The language model is the better guide to what kind of part it is, which is the subject of this presentation.'],
  src=['Site: Case studies, “Word frequencies and embeddings find different neighbours” (well supported).'],
  live=[('Open this case study', CS + 'rq31-representing-character.html')])

# ================================================================ 3. Criticism
S(3, 'Critics have sorted stage characters into types',
  source('doran', 'lib-doran-216.jpg', 'Doran, <i>Endeavors of Art</i> (1954), p. 216.', 'Doran, Endeavors of Art, page 216')
  + pairs('Doran’s types, each named by its examples', [('salty', 'Dolls, Cocledemoys'), ('foolish', 'Druggers, Yellowhammers'), ('bitter', 'Malevoles, Vindicis'), ('poetical', 'Lacys, Orsinos'),
          ('pretty and resourceful', 'Luces, Rosalinds'), ('lawless', 'Vittorias, Livias'), ('gorgeous', 'Tamburlaines, Antonys')]),
  ['Madeleine Doran opens her chapter on character with a list of types, each named by examples in the plural: Dolls and Cocledemoys, Druggers and Yellowhammers, Malevoles and Vindicis.',
   'The list is built from her memory of the plays. That is how types have always been established, and it is the kind of claim the site lets a reader check: do the characters a critic places together in fact speak alike?'],
  src=['doran'], cls='pagewide withkey')

S(3, 'The period had its own list of types',
  source('doran', 'lib-doran-220.jpg', 'Doran, <i>Endeavors of Art</i>, p. 220, quoting Thomas Wilson’s <i>Arte of Rhetorique</i>.', 'Doran, Endeavors of Art, page 220')
  + pairs('Wilson’s rule: the calling gives the manner of speech', [('a soldier', 'a great bragger'), ('a scholar', 'simple'), ('a russet coat', 'sad, sometimes crafty'), ('a courtier', 'flattering'), ('a citizen', 'gentle')]),
  ['Doran quotes Thomas Wilson’s rhetoric: a soldier is a great bragger, a scholar simple, a courtier flattering. Such lists were taught in the schoolroom as rules of decorum, the rule that a speaker should talk in the way proper to age, sex, rank and calling.',
   'So the idea that characters fall into types by their manner of speaking is not a modern imposition. Dramatists were trained to write that way.'],
  src=['doran'], cls='pagewide withkey')

S(3, 'Critics have traced lines of descent between characters',
  timeline()
  + keys(('Each line', 'drawn by a critic from the plays that critic knew', 'k2'), ('Each point', 'placed at the year of first performance', 'k1')),
  ['Four well-known lines of descent are shown, with the critics who proposed them: the stage Jew from Barabas to Shylock, the revenger from Hieronimo to Hamlet and Vindice, the followers of Tamburlaine, and the malcontent from Hamlet to Bosola.',
   'The case study on the site tests each of them. For the later character in each line, it ranks every earlier character by likeness of speech and reports where the proposed ancestor falls.'],
  src=['The lines and the critics are those listed in the site’s case study “Gerontus is Shylock’s closest match among 1,571 earlier characters”.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(3, 'Most plays of the period are lost',
  source('lost', 'lib-lost-2.jpg', 'McInnis and Steggle, Introduction, <i>Lost Plays in Shakespeare’s England</i> (2014), p. 2.', 'Lost Plays in Shakespeare’s England, page 2')
  + survival()
  + keys(('Not a fair sample', 'the survivors are the plays that reached print', 'k2'), ('The limit', 'a lost play may stand between two surviving ones', 'k3')),
  ['About 543 plays survive from the commercial theatres. McInnis and Steggle point out that the lost plays that can be identified outnumber them, and that the survivors are not a fair sample: they are the plays that reached print.',
   'The three figures are theirs (pp. 1–2). About 3,000 plays is Andrew Gurr’s estimate of all that were written for the commercial theatres. The counts of 543 surviving plays and 744 lost plays that can be identified are Martin Wiggins’s. The authors call all three approximate.',
   'Any distribution or genealogy is therefore drawn from the plays that survive. A lost play may stand between two surviving ones. This limit applies to a critic’s reading and to a computed ranking alike.'],
  src=['lost'], cls='pagewide withkey')

# ================================================================ 4. The site
S(4, 'The site',
  beside(shot('site-home.png', 'Home page of the site'), [('The Map', 'every character as a point', 'k1'), ('Groups', 'one page for each of the 25 groups', 'k2'), ('Case studies', '53 findings, each tied to its evidence', 'k3'), ('Character pages', 'the records and the full text of every part', 'k1')],
         under=[('The address', 'hkim1596.github.io/early-modern-drama-character-clustering', 'k2')]),
  ['The site has three main parts. The Map shows every character as a point. The Clusters pages give one page for each of the 25 groups. The Case studies report 53 findings, each tied to the characters and speeches behind it.',
   'Every character also has a page of its own, with the records of the play and the full text of the part.'],
  live=[('Open the site', SITE + 'index.html'), ('Map', MAP), ('Groups', SITE + 'cluster_evidence.html'), ('Case studies', CS + 'index.html')])

S(4, 'The texts are from EEBO-TCP; the records are from Wiggins and Richardson’s catalogue and DEEP',
  source('wr', 'lib-wr-mouse.jpg', 'Wiggins and Richardson, <i>British Drama</i>, vol. 3, p. 83: roles of <i>Mucedorus</i> (no. 884).', 'Catalogue entry for Mouse in Mucedorus')
  + keys(('The whole part', 'everything a character says is one text', 'k1'), ('150 words', 'shorter parts are left out', 'k2'), ('Names hidden', 'and spelling modernized before the model reads', 'k3')),
  ['The play texts are the transcriptions of the Early English Books Online Text Creation Partnership. Dates, genres, companies and the description of each role come from Wiggins and Richardson’s catalogue and from the Database of Early English Playbooks.',
   'The catalogue describes each role in a line or two: Mouse is “a young clown, later Segasto’s servant”. Those descriptions make it possible to ask whether characters the catalogue describes alike also speak alike.',
   'The tutorial that follows keeps to one character, Mouse, the clown of <i>Mucedorus</i>.'],
  src=['wr'], live=[('Mouse’s page', CH + 'A07859_MOUSE.html')], cls='pagewide')

S(4, 'The Map shows every character as a dot',
  livemap('map-all.png', 'The Map')
  + keys(('Colour', 'marks the group', 'k1'), ('Menus', 'limit the Map to a decade, genre, author, play, theatre or company', 'k2')),
  ['Colour marks the group. The menus above the plot limit it to a decade, a genre, an author, a play, a play type, a theatre or a company.',
   'The Map can be used here. Load it in the slide, or open it in the larger window. It is the same page as on the site.'],
  live=[('Open the Map in a larger window', MAP)], cls='live')

S(4, 'The Map limited to the 1590s',
  livemap('map-1590s.png', 'The Map with the 1590s highlighted')
  + keys(('Decade menu', 'choose “1590s”; other decades are dimmed', 'k1'), ('Legend', 'a click hides a group; a double click shows it alone', 'k2'), ('To try', 'choose one author and see how widely the parts are spread', 'k3')),
  ['Choose “1590s” in the decade menu. Characters of other decades are dimmed. Clicking a group name in the legend hides or shows that group, and a double click shows that group alone.',
   'To try on the spot: choose an author, such as Shakespeare, and see how widely one author’s characters are spread over the groups.'],
  live=[('Open the Map in a larger window', MAP)], cls='live')

S(4, 'Pointing at a dot names the character',
  livemap('map-hover-mouse.png', 'Hover box for Mouse')
  + keys(('The box', 'play, author, date, genre, character, group, distinctive words', 'k1'), ('Here', 'Mouse, in <i>Mucedorus</i>: Clowns, beggars and street sellers', 'k2'), ('A double click', 'on a dot opens that character’s own page', 'k3')),
  ['The box gives the play, author, date, genre, the character, the group and the group’s distinctive words. Here it is Mouse, in <i>Mucedorus</i>, in the group “Clowns, beggars and street sellers”.',
   'A double click on a dot opens that character’s own page, in a window inside the presentation. The button below opens Mouse’s page directly.'],
  live=[('Open the Map in a larger window', MAP), ('Mouse’s page', CH + 'A07859_MOUSE.html')], cls='live')

S(4, 'The character page gives the records and the full speech',
  beside(shot('site-mouse.png', 'Character page for Mouse'), [('The play', '<i>Mucedorus</i>, first performed 1590', 'k1'), ('2,576 words', 'the whole part, given in full on the page', 'k2'), ('The group', 'Clowns, beggars and street sellers', 'k3')]),
  ['The page lists the play, author, date, genre, company, the number of words and the group, and then gives the whole part.',
   'Every number on the site leads back to a page like this one, so that a result can be checked by reading.'],
  live=[('Open Mouse’s page', CH + 'A07859_MOUSE.html')])

S(4, 'The group page lists its members by date',
  beside(shot('site-cluster-clowns.png', 'Group page: Clowns, beggars and street sellers'), [('317 characters', 'in Mouse’s group', 'k1'), ('206 plays', 'have a part in the group', 'k2'), ('By decade', 'how the members are spread over the period', 'k3'), ('Also on the page', 'distinctive words, typical members, earliest strong examples', 'k1')]),
  ['The page for a group shows how its members are spread over the decades, its distinctive words, its most typical members and its earliest strong examples.',
   'Mouse’s group, “Clowns, beggars and street sellers”, has 317 characters from 206 plays.'],
  live=[('Open this group', SITE + 'cluster_00.html'), ('All 25 groups', SITE + 'cluster_evidence.html')])

S(4, '53 findings, each with a label for the strength of its evidence',
  beside(shot('site-case-studies.png', 'Case studies page'), [('Well supported', 'the evidence holds under the checks', 'k1'), ('Tentative', 'the evidence points one way, with reservations', 'k2'), ('Limited support', 'and “more data needed”', 'k3'), ('Interpretation', 'a reading, not a measurement', 'k2')]),
  ['Each case study states one finding in a sentence, shows the evidence, and carries a label that says how far the evidence goes. Findings that failed are listed with the rest.',
   'The cases in the rest of this presentation are taken from these pages.'],
  live=[('Open the case studies', CS + 'index.html')])

# ================================================================ 5. Distribution
S(5, 'The 25 groups differ in size and in date',
  beside(shot('site-clusters.png', 'Clusters page'), [('Size', 'the number of characters and of plays', 'k1'), ('Range', 'the first and last year of the group', 'k2'), ('Median year', 'where the weight of the group lies', 'k3')],
         under=[('Large groups', 'are present throughout the period', 'k1'), ('Small groups', 'lean to the early interludes or the late tragicomedies', 'k2')]),
  ['The first way to look at distribution is the list of groups itself. Some groups are large and present throughout the period. Others are small, or weighted towards the early interludes or the late tragicomedies.'],
  live=[('Open the list of groups', SITE + 'cluster_evidence.html')])

S(5, 'Two clowns from different plays share a group 40.7% of the time',
  cols('<p class="kicker">Two parts with the same role label, from different plays: how much more often they share a group than chance would give</p>'
       + bars([('clown', 36.4, 'b1'), ('Vice', 10.2, 'b3'), ('fool', 9.2, 'b2'), ('parasite', 5.9, 'b4'), ('servant', 2.2, 'b5')], unit=' pts', top=40),
       shot('map-clown-group.png', 'Part of the Map with the clowns’ group in colour', 'Part of the Map. The clowns of different plays gather in one group.'), cls='even')
  + keys(('4.3%', 'two parts in the same group by chance', 'k2'), ('40.7%', 'two clowns from different plays in the same group', 'k1'), ('Servant', 'a position in a household, not a manner of speaking', 'k3')),
  ['The catalogue calls some characters “clown”. Take any two of them from different plays. They fall in the same group 40.7% of the time, where chance would give 4.3%. The bars show the difference from chance for five labels.',
   'The clown is the clearest case. Vices and fools also gather. Servants gather only weakly, because “servant” describes a position in a household and not a manner of speaking.'],
  src=['Site: Case studies, “Clowns in different plays often sound alike” (well supported).'],
  live=[('Open this case study', CS + 'rq39-period-role-labels.html'), ('The clowns’ group', SITE + 'cluster_00.html')], cls='sidepic')

S(5, 'Six named types are found from speech; the braggart, malcontent and parasite are not',
  cols(chips('Found from speech', ['Vice', 'clown', 'fool or jester', 'messenger', 'pedant or schoolmaster', 'conjurer, magician or witch'], 'yes'),
       chips('Not found', ['braggart', 'malcontent', 'parasite'], 'no'), cls='lean-left')
  + keys(('6 of 14', 'types that could be tested are found from speech', 'k1'), ('The test', 'uses the role names in the catalogue', 'k2')),
  ['A second case study asks whether the model can tell, from speech alone, which characters the catalogue gives a particular type name. It can for six of the fourteen types that have enough examples to test.',
   'The braggart, the malcontent and the parasite are not recovered. The characters the catalogue calls braggarts do not speak alike. These types seem to be defined by what the character does in the plot, or by the attitude of others, more than by a shared way of talking.'],
  src=['Site: Case studies, “Clowns, fools and messengers each share patterns of speech” (well supported).'],
  live=[('Open this case study', CS + 'rq02-stage-types.html')])

S(5, 'A Vice, a clown and a braggart',
  cols(facs('facs-lwl.jpg', 'Nichol Newfangle, the Vice, <i>Like Will to Like</i>.', 'Tudor Facsimile Texts photographic facsimile (1909) of an early edition, from EarlyPrint.',
            modern='“Marry here was a benediction of the Devil’s good grace, / Body of me I was so afraid I was like to bestench the place.”', cls='gold'),
       facs('facs-sp.jpg', 'Basilisco, a braggart, <i>Soliman and Perseda</i>.', 'Edition of 1599 (London: Edward Allde for Edward White). Boston Public Library copy, from EarlyPrint.', cls='rose'))
  + facs('facs-muc.jpg', 'Mouse, the clown, <i>Mucedorus</i>.', 'Edition of 1606, microfilm of the early print, Internet Archive.', cls='wide slim')
  + keys(('Vice and clown', 'share a manner of speaking', 'k1'), ('The braggart', 'is defined by what he does in the plot', 'k3')),
  ['In these lines the Vice and the clown both speak in prose, about the body and about things close at hand.',
   'Basilisco is a braggart in the plot: he boasts and runs away. His sentences do not resemble those of other braggarts closely enough for the type to be found from speech.'],
  src=['Page images as shown on EarlyPrint (earlyprint.org): <i>Like Will to Like</i>, Tudor Facsimile Texts (London: Jack, 1909), University of California copy on the Internet Archive; <i>The Tragedie of Solimon and Perseda</i> (London, 1599), Boston Public Library copy on the Internet Archive.',
       MUC_SRC],
  live=[('Newfangle', CH + 'A01353_NICHOL_NEWFANGLE.html'), ('Mouse', CH + 'A07859_MOUSE.html'), ('Basilisco', CH + 'A12578_BASILISCO.html')])

S(5, 'Weimann: the clown joined the Vice and the court fool',
  cols(source('weimann', 'lib-weimann-187.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i> (1978), p. 187.', 'Weimann, page 187')
       + chain([('The morality Vice', '', 'k3'), ('The court fool', '', 'k2'), ('The clown', 'Tarlton', 'k1')], seps=['+', '→']),
       shot('map-vice-clown.png', 'The Map with the clowns’ group and the railers’ group', 'On the Map the two groups lie side by side.'), cls='even'),
  ['Robert Weimann describes the clown and fool of Renaissance drama as combining elements of the morality Vice and the court fool. His evidence is the history of the stage and of the actors, above all Richard Tarlton.',
   'The site gives some support from speech. The Vices of the interludes sit mainly in the group “Tosspots and tavern railers”, next to the clowns, and not in the group “Devils, vices and grotesques”.'],
  src=['weimann'], live=[('Tosspots and tavern railers', SITE + 'cluster_11.html'), ('Clowns, beggars and street sellers', SITE + 'cluster_00.html')], cls='sidepic')

S(5, 'Allegorical voices, Vices, ghosts and mourners are commoner before 1590',
  shot('fig-period-share.png', 'Share by decade for two early and two late groups', cls='stack')
  + keys(('Before 1590', 'allegorical voices, Vices, ghosts and mourners are commoner', 'k1'), ('From 1610', 'constant ladies, conjurers, tragicomic sufferers and gods are commoner', 'k2'), ('Tentative', 'the early decades have few plays', 'k3')),
  ['Distribution over time. Each line gives one group’s share of all characters in each decade. The groups of allegorical voices and of devils and Vices fall after the 1580s. The groups that belong to tragicomedy rise after 1610.',
   'The label on this finding is “tentative”, because the early decades have few plays.'],
  src=['Site: Case studies, “Allegorical voices cluster early and tragicomic sufferers cluster late” (tentative).'],
  live=[('Open this case study', CS + 'rq12-birthdates-and-extinctions.html')])

S(5, 'No group begins or ends within the period',
  shot('fig-period-diversity.png', 'Diversity of groups by decade', cls='stack')
  + keys(('The same spread', 'of characters over the groups in each decade', 'k1'), ('At least 6', 'members of every group in every decade, 1580s to 1630s', 'k2')),
  ['It would be natural to expect types to be invented and to die out. The groups do not behave that way. Every group has at least six members in every decade from the 1580s to the 1630s.',
   'What changes is the share of each group, not the list of groups. The kinds of voice were available throughout; dramatists used them in different proportions.'],
  src=['Site: the same case study.'],
  live=[('Open this case study', CS + 'rq12-birthdates-and-extinctions.html')])

S(5, 'Servants speak lower on a scale of rank than their own masters in 89% of 284 pairs',
  shot('fig-servants.png', 'Servants and their own masters on the scale of rank', cls='stack')
  + keys(('89%', 'of the pairs: the servant speaks lower than the master', 'k3'), ('284 pairs', 'a servant and that servant’s own master, in one play', 'k1'), ('The scale', 'servants, commoners, gentry, nobles, royal persons', 'k2'), ('Holds', 'in comedies and in tragedies, early and late', 'k1')),
  ['A scale of rank can be drawn through the positions, from the speech of servants at one end to the speech of royal persons at the other. The case study then takes 284 pairs of a servant and that servant’s own master in the same play.',
   'In 89% of the pairs the servant’s speech lies lower on the scale than the master’s. The result holds in comedies and in tragedies, early and late. Decorum of rank is observed within the household of a single play.'],
  src=['Site: Case studies, “Genre separates speakers more clearly than service rank” (well supported).'],
  live=[('Open this case study', CS + 'rq28-service-and-genre.html')])

S(5, 'In Shakespeare’s comedies the heroines take the lead through disguise',
  source('salingar', 'lib-salingar-172.jpg', 'Salingar, <i>Shakespeare and the Traditions of Comedy</i> (1974), p. 172.', 'Salingar, page 172')
  + cols(chain([('Classical comedy', 'the slave leads the intrigue', 'k2'), ('Shakespeare', 'the heroine leads, in disguise', 'k3')]),
         pairs('The heroine and the name she takes', [('Julia', 'Sebastian'), ('Portia', 'Balthasar'), ('Rosalind', 'Ganymede'), ('Viola', 'Cesario')])),
  ['Leo Salingar observes that in Shakespeare’s romantic comedies the initiative in disguise and improvisation passes from the slaves of classical comedy to the heroine.',
   'That raises a question the site can test. When a heroine puts on a man’s clothes, does her speech move towards the speech of men’s parts?'],
  src=['salingar'], cls='pagewide withkey')

S(5, 'The catalogue identifies 32 such heroines in 29 plays',
  cols(source('wr', 'lib-wr-portia.jpg', 'Vol. 3, p. 342: <i>The Merchant of Venice</i>.', 'Catalogue entry for Portia'),
       '<figure class="source nocover"><div class="printed">' + img('lib-wr-julia.jpg', 'Catalogue entry for Julia') + '<figcaption>Vol. 3, p. 253: <i>The Two Gentlemen of Verona</i>.</figcaption></div></figure>', cls='lean-left')
  + pairs('Six of the 32', [('Portia', '<i>The Merchant of Venice</i>'), ('Julia', '<i>The Two Gentlemen of Verona</i>'), ('Rosalind', '<i>As You Like It</i>'), ('Viola', '<i>Twelfth Night</i>'), ('Bellario', '<i>Philaster</i>'), ('Galatea', 'Lyly, <i>Gallathea</i>')])
  + keys(('Found from the catalogue', 'which records a disguise in a fixed form: “poses as”, “assumes the alias”', 'k1'), ('Independent', 'the cases were chosen without regard to the result', 'k2')),
  ['The heroines were found from the catalogue’s role descriptions, which record a disguise in a fixed form: Portia “poses as Balthasar, a young male lawyer”; Julia “assumes the alias Sebastian, a page”.',
   'Using the catalogue keeps the choice of cases independent of the result.'],
  src=['wr'], live=[('Open this case study', CS + 'rq29-disguised-heroines.html')])

S(5, 'They speak like other women’s parts',
  cols(shot('fig-heroines.png', 'Positions of the heroines on the scale from men’s parts to women’s parts'),
       shot('map-heroines.png', 'The Map with the 32 heroines marked', 'The 32 heroines on the Map. They lie in 13 of the 25 groups.'), cls='even')
  + keys(('1.30', 'the 32 heroines, on average', 'k3'), ('1.10', 'comparable women’s parts', 'k2'), ('The scale', '0 is the average man’s part, 1 the average woman’s part', 'k1')),
  ['A scale is drawn from the average man’s part to the average woman’s part. The disguised heroines do not fall between the two. They fall on the women’s side, a little beyond comparable women’s parts.',
   'They are also spread over 13 of the 25 groups, so they do not form a type of their own by speech. The label is “tentative”: there are only 32 cases.'],
  src=['Site: Case studies, “Most heroines in male disguise sound close to other women’s parts” (tentative).'],
  live=[('Open this case study', CS + 'rq29-disguised-heroines.html'), ('Open the Map', MAP)], cls='sidepic')

S(5, 'The audience knows who Cesario is',
  source('doran', 'lib-doran-328.jpg', 'Doran, <i>Endeavors of Art</i>, p. 328.', 'Doran, page 328')
  + cols(facs('facs-viola.jpg', 'Viola, <i>Twelfth Night</i> 1.5.', FF_ED),
         '<div class="keys col"><div class="k1"><b>The audience</b> <span>knows from the start that Cesario is Viola</span></div><div class="k3"><b>The part</b> <span>is still written as a woman’s part</span></div></div>', cls='even'),
  ['Doran explains why the result makes sense. In Shakespeare’s handling of disguise the audience knows from the start that Cesario is Viola, and the pleasure lies in dramatic irony.',
   'The disguise is in the clothes and in the plot. The dramatist keeps writing a woman’s part, and the audience is meant to hear it.'],
  src=['doran', FF_SRC], live=[('Viola’s page', CH + 'A11954_13_VIOLA.html')], cls='pagewide')

S(5, 'Moll Cutpurse is the one who sits among the men',
  facs('facs-rg.jpg', 'Moll, <i>The Roaring Girl</i>.', 'First edition (London: Nicholas Okes for Thomas Archer, 1611). Boston Public Library copy, from EarlyPrint.', cls='gold wide slim')
  + scale(-1, 2, [(0, 'the average man’s part'), (1, 'the average woman’s part')],
          [(-0.55, 'Moll', 'e3', 0), (1.1, 'comparable women’s parts', 'e2', 1), (1.3, 'the 32 heroines', 'e1', 0)])
  + keys(('Moll', 'wears men’s clothes openly', 'k3'), ('Not a disguise', 'so she is not one of the 32', 'k2'), ('−0.55', 'her place on the scale: lower than 95% of women’s parts', 'k1')),
  ['One more part was looked up by name. Moll, in Middleton and Dekker’s <i>The Roaring Girl</i>, is not one of the 32, because she is not in disguise. On the scale she stands at −0.55, below the average of the men’s parts and lower than 95% of women’s parts.',
   'Her case differs in kind. She does not pretend to be a man. She dresses and speaks as she chooses in her own person, and the play is about that choice.'],
  src=['Site: the same case study.', 'Page image: <i>The Roaring Girle, or Moll Cut-Purse</i> (London, 1611), Boston Public Library copy on the Internet Archive, as shown on EarlyPrint (earlyprint.org).'],
  live=[('Moll’s page', CH + 'A07524_MOLL.html'), ('Open this case study', CS + 'rq29-disguised-heroines.html')])

# ================================================================ 6. Genealogy
S(6, 'Critics name Marlowe’s Barabas as Shylock’s model',
  source('bevington', 'lib-bevington-218.jpg', 'Bevington, <i>From Mankind to Marlowe</i> (1962), p. 218.', 'Bevington, page 218')
  + chain([('Barabas', '<i>The Jew of Malta</i>, about 1589. Part merchant, part morality Vice.', 'k2'), ('Shylock', '<i>The Merchant of Venice</i>, 1596. “A rich old Jew and usurer.”', 'k1')], head='The line that critics draw'),
  ['The first case of genealogy is the best known. Shylock (1596) is regularly traced to Barabas in Marlowe’s <i>The Jew of Malta</i> (about 1589). David Bevington describes Barabas as in part a lifelike Jewish merchant and in part an embodiment of the morality Vice.',
   'The catalogue describes Shylock as “a rich old Jew and usurer; Jessica’s father”. The test is to rank every earlier character against him.'],
  src=['bevington', 'wr'], live=[('Shylock’s page', CH + 'A68727_SHYLOCK.html'), ('Barabas’s page', CH + 'A06991_BARABAS.html')], cls='pagewide withkey')

S(6, 'All 1,571 earlier characters are ranked against Shylock',
  cols(shot('fig-shylock-rank-a.png', 'Rank chart for Shylock, first comparison'), shot('fig-shylock-rank-b.png', 'Rank chart for Shylock, second comparison'), cls='even charts')
  + keys(('Left', 'each part set against the rest of its own play', 'k2'), ('Right', 'the speeches compared as they stand', 'k1'), ('Further right', 'closer to Shylock’s speech; the coloured lines are the named characters', 'k3')),
  ['There are 1,571 characters in plays first performed before <i>The Merchant of Venice</i>. Each is compared with Shylock, and the chart shows how many fall at each level of likeness.',
   'The comparison is made in two ways. One uses the positions as they are. The other first removes what all the characters of one play have in common, so that a match is not simply a match between two plays.'],
  src=['Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters” (well supported).'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(6, 'Gerontus ranks first; Barabas ranks second and 17th',
  shot('tab-shylock-nearest.png', 'Shylock’s five nearest earlier and later characters', cls='stack')
  + keys(('Gerontus', 'first in both comparisons. <i>The Three Ladies of London</i>, 1581', 'k3'), ('Barabas', 'second in one comparison, 17th in the other', 'k2'), ('1,571', 'earlier characters ranked', 'k1')),
  ['The critics’ candidate does well. Barabas is second in one comparison and 17th in the other, out of 1,571.',
   'But the first place in both comparisons goes to a character few readers will know: Gerontus, in Robert Wilson’s <i>The Three Ladies of London</i>.'],
  src=['Site: the same case study.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html'), ('Gerontus’s page', CH + 'A15519_GERONTUS.html')])

S(6, 'Gerontus is the moneylender of Robert Wilson’s <i>The Three Ladies of London</i>',
  flow(('1581', 'The play is first performed. Bevington calls it “a popular play of 1581”.'),
       ('The loan', 'Gerontus, a Jew in Turkey, lends money to the Italian merchant Mercadore.'),
       ('The trial', 'Mercadore offers to turn Turk to escape the debt.'),
       ('The release', 'Gerontus forgives the debt rather than see him renounce his faith.'))
  + keys(('Robert Wilson', 'actor and playwright; a late morality play', 'k2'), ('The honest party', 'is Gerontus; the Christian merchant breaks faith', 'k1'), ('15 years', 'before Shylock', 'k3')),
  ['<i>The Three Ladies of London</i> is a late morality play by the actor and playwright Robert Wilson. Its three ladies are Lucre, Love and Conscience.',
   'Gerontus appears in a short episode. He is the creditor, and he is the honest party: the Christian merchant is the one who breaks faith. Fifteen years before Shylock, the play puts a Jewish moneylender before a judge and lets him state his grievance.'],
  src=['bevington', 'Site: the same case study.'],
  live=[('Gerontus’s page', CH + 'A15519_GERONTUS.html')])

S(6, 'Gerontus and Shylock speak of a debt and of Christian dealing',
  cols(facs('facs-ladies.jpg', 'Gerontus, <i>The Three Ladies of London</i> (1581).', TL_ED,
            modern='“But many of you Christians make no conscience to falsify your faith and break your day. / I should have been paid at the month’s end, and now it is two year you have been away.”'),
       facs('facs-mv31.jpg', 'Shylock, <i>The Merchant of Venice</i> 3.1 (1596).', MV_ED, cls='rose'))
  + keys(('Different groups', 'on the site', 'k2'), ('The closest pair', 'of 1,571 earlier characters', 'k1'), ('Both', 'speak as creditors, name Christian dealing, and count', 'k3')),
  ['Read side by side, the likeness is plain. Both speak as creditors. Both set their own dealing against the dealing of Christians. Both count: three months, two years, half a million.',
   'The ranking found the pair. It took a reading of the two speeches to see what the likeness consists of.'],
  src=[TL_SRC, MV_SRC],
  live=[('Gerontus', CH + 'A15519_GERONTUS.html'), ('Shylock', CH + 'A68727_SHYLOCK.html')])

S(6, 'Doran: Shakespeare presents the case for Shylock as eloquently as the case against him',
  cols(source('doran', 'lib-doran-319.jpg', 'Doran, <i>Endeavors of Art</i>, p. 319.', 'Doran, page 319')
       + chain([('Gerontus, 1581', 'the lender argues his case', 'k3'), ('Shylock, 1596', 'the case for him and against him', 'k1')]),
       shot('map-shylock.png', 'The Map with Gerontus, Barabas and Shylock marked', 'The three on the Map. Positions on the Map are approximate.'), cls='even'),
  ['Doran notes that Shakespeare gave Shylock an eloquent plea in his own defence, and that a disputatious age was used to hearing both sides of a case argued.',
   'Gerontus is an earlier example of the same thing on the popular stage: the moneylender allowed to argue his case. The match shows likeness of speech. It does not show that Shakespeare read or saw Wilson’s play.'],
  src=['doran'], live=[('Open the Map', MAP)], cls='sidepic')

HAM_SRC = ('Counts made for this presentation from the site’s data with the method of the case study: '
           '<a href="data/hamlet_two_texts.csv">hamlet_two_texts.csv</a>, written by code/talk_character_types/hamlet_two_texts.py. '
           'Where two characters are almost tied, a figure can differ by one place from the case study page.')
Q1_ED = 'First quarto (London: for Nicholas Ling and John Trundell, 1603). Copy digitised by Google, Internet Archive.'
Q1_SRC = ('Page image: <i>The Tragicall Historie of Hamlet Prince of Denmarke</i> (London, 1603), a copy digitised by Google, on the Internet Archive '
          '(archive.org/details/shakespeare-hamlet-first-quarto-1603). The speech runs over a page break; the line marks it.')

S(6, 'Critics trace Hamlet to Kyd’s Hieronimo',
  q('Shakespeare, perhaps more than anyone else, seems to have specifically profited from Kyd’s works.', 'Lukas Erne, <i>Beyond The Spanish Tragedy: A Study of the Works of Thomas Kyd</i> (2001), p. 5')
  + source('doran', 'lib-doran-307.jpg', 'Doran, <i>Endeavors of Art</i>, p. 307, on <i>The Spanish Tragedy</i>.', 'Doran, page 307')
  + chain([('Hieronimo', '<i>The Spanish Tragedy</i>, about 1587', 'k3'), ('Hamlet', '1601', 'k1'), ('Vindice', '<i>The Revenger’s Tragedy</i>, 1606', 'k2')], head='The line of revengers (Bowers, 1940)'),
  ['The second case is Hamlet. The ancestor that critics name is Hieronimo, the grieving father and revenger of Thomas Kyd’s <i>The Spanish Tragedy</i> (about 1587). Fredson Bowers set out the line of revengers from Hieronimo to Hamlet to Vindice.',
   'Lukas Erne writes that Shakespeare profited from Kyd’s works more than anyone else did. Madeleine Doran finds in Kyd’s play “the germ of the thing that leads to Hamlet”: revenge treated as a problem in character as well as in action.'],
  src=['Lukas Erne, <i>Beyond The Spanish Tragedy: A Study of the Works of Thomas Kyd</i> (Manchester University Press, 2001), p. 5.', 'doran', 'bourus'],
  live=[('Hieronimo’s page', CH + 'A04942_HIERONIMO.html'), ('Hamlet’s page', CH + 'A11954_32_HAMLET.html')], cls='pagewide withkey tight')

S(6, 'The case asks three questions',
  flow(('How near?', 'How near is Hamlet’s speech to Hieronimo’s?'), ('If not Hieronimo, who?', 'Which earlier characters account for Hamlet’s speech?'), ('Both texts?', 'Is the answer the same for the quarto of 1603 and for the Folio?'))
  + keys(('Bourus on the debt', 'she agrees that <i>Hamlet</i> takes from Kyd', 'k2'), ('And on the difference', '<i>Hamlet</i> rejects Kyd’s long set speeches, his Latin and his formal verse (p. 178)', 'k3')),
  ['The case asks three questions. How near is Hamlet’s speech to Hieronimo’s? If Hieronimo does not account for it, which earlier characters do? And since two early texts of <i>Hamlet</i> survive, the quarto of 1603 and the Folio, is the answer the same for both?',
   'Terri Bourus disagrees with Erne about who wrote the first <i>Hamlet</i>, and agrees about the debt. She adds that <i>Hamlet</i> takes from Kyd’s play and also turns away from it: it rejects Kyd’s long set speeches, his Latin and his formal verse (p. 178).'],
  src=['bourus'])

S(6, 'Hieronimo ranks 22nd and 115th of 2,111 earlier characters',
  cols(shot('fig-hamlet-rank-a.png', 'Rank chart for Hamlet, first comparison'), shot('fig-hamlet-rank-b.png', 'Rank chart for Hamlet, second comparison'), cls='even charts')
  + keys(('22nd', 'the speeches compared as they stand', 'k1'), ('115th', 'each part set against the rest of its own play', 'k2'), ('High, and not first', 'of 2,111 earlier characters', 'k3')),
  ['The Hamlet on the site is the Hamlet of the Folio text. By the date the site gives the play, 1601, there are 2,111 earlier characters to compare with him.',
   'Hieronimo is 22nd when the speeches are compared as they stand, which is within the nearest 1.1%. He is 115th when each part is first set against the other parts of its own play, which is within the nearest 5.5%. The second way is the one the Map uses.',
   'So the likeness that critics describe is there. It is not the closest likeness. Gerontus was first for Shylock in both comparisons. Hieronimo is not first for Hamlet in either.'],
  src=['Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters” (well supported).'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html')])

S(6, 'What the two share is the lament of a man alone',
  cols(facs('facs-spt.jpg', 'Hieronimo, <i>The Spanish Tragedy</i> 3.2.', 'Edition of 1633 (London: Augustine Mathewes for Francis Grove). Boston Public Library copy, Internet Archive.'),
       facs('facs-hamlet.jpg', 'Hamlet, <i>Hamlet</i> 2.2.', FF_ED, cls='rose'))
  + keys(('Hieronimo', 'laments in set figures', 'k3'), ('Hamlet', 'turns the lament on himself', 'k1'), ('Hamlet also', 'jokes, riddles, mocks and talks in prose', 'k2')),
  ['Hieronimo’s lament is built from repetition, antithesis and exclamation. Doran takes these lines as her example of the schoolroom devices for heightening passion, and notes that the taste of a few years later laughed at them (pp. 244–5).',
   'Hamlet’s soliloquy is also the speech of a man alone who measures his grief against his power to act. It has no such pattern. He begins by abusing himself and goes on to argue with himself.',
   'The lament is one part of what Hamlet says. He also jokes, riddles, mocks and talks in prose, which Hieronimo seldom does.'],
  src=['doran', 'Page image: <i>The Spanish Tragedy, or, Hieronimo is mad againe</i> (London, 1633), Boston Public Library copy on the Internet Archive. The site’s text follows the edition of 1592; EarlyPrint has no open page image of it.', FF_SRC],
  live=[('Hieronimo', CH + 'A04942_HIERONIMO.html'), ('Hamlet', CH + 'A11954_32_HAMLET.html')])

S(6, 'In the Folio text Laertes and the Ghost stand nearer to Hieronimo than Hamlet does',
  cols(ranktable(['Part in the Folio <i>Hamlet</i>', 'Place of Hieronimo'],
                 [['Laertes', ('24th', 'n near')], ['The Ghost', ('32nd', 'n near')], ['The Queen', ('74th', 'n')], ['The King', ('112th', 'n')], ['Hamlet', ('116th', 'n')]]),
       facs('facs-laertes.jpg', 'Laertes, <i>Hamlet</i> 4.5.', FF_ED, cls='rose'))
  + keys(('The figure', 'the place of Hieronimo among 2,111 earlier characters', 'k2'), ('A lower number', 'a closer likeness', 'k1'), ('The Ghost', 'is in Hieronimo’s group: Ghosts, curses and horror voices', 'k3')),
  ['The ranking made for Hamlet can be made for every part in the play. Hieronimo is nearer to Laertes and to the Ghost than he is to the prince. The figures in the table come from the comparison that sets each part against its own play. With the speeches compared as they stand, Hieronimo is 5th for Laertes, 16th for the Ghost and 22nd for Hamlet.',
   'Laertes is the son who hears that his father has been killed and swears revenge at once, whatever it costs him. The Ghost demands revenge. On the site the Ghost belongs to the group “Ghosts, curses and horror voices”, which is Hieronimo’s group.',
   'So Kyd’s manner is in the play, as the critics say. In the Folio text it is strongest in the parts around the prince.'],
  src=[HAM_SRC, FF_SRC],
  live=[('Laertes’s page', CH + 'A11954_32_LAERTES.html'), ('The Ghost’s page', CH + 'A11954_32_GHOST.html'), ('Ghosts, curses and horror voices', SITE + 'cluster_22.html')], cls='lean-left')

S(6, 'Hamlet’s own speech is nearest to fools, railers and the Vices of the old plays',
  chips('The four nearest earlier characters', ['Planet, <i>Jack Drum</i> (1600)', 'Anaides, <i>Cynthia’s Revels</i> (1600)', 'Will Summers, a fool (1592)', 'a Clown (1591)'], '')
  + chips('Among the six nearest before 1589', ['Rosko, a servant (1578)', 'Ill Report, a Vice (1569)', 'Simplicity (1588)', 'Nichol Newfangle, a Vice (1568)'], 'gold')
  + chips('Among the ten nearest later characters', ['Thersites (1602)', 'Sly, <i>The Malcontent</i> (1604)', 'Iago (1604)', 'Lear’s Fool (1605)'], 'no')
  + keys(('Hamlet’s group on the site', 'Tosspots and tavern railers', 'k1'), ('In the same group', 'most of the Vices of the interludes', 'k2'), ('As the speeches stand', 'the two nearest are Richard III and the Bastard', 'k3')),
  ['When Hamlet’s part is set against the rest of his play, what is left is what he has and the others lack. That is his prose, his mockery and his wordplay, and it places him with clowns, fools and satirists.',
   'His four nearest earlier characters are Planet of <i>Jack Drum’s Entertainment</i> and Anaides of Jonson’s <i>Cynthia’s Revels</i>, two satirical talkers from plays of 1600; Will Summers, the fool of Nashe’s <i>Summer’s Last Will and Testament</i>; and the Clown of Greene’s <i>Orlando Furioso</i>. Before 1589 the nearest include Rosko, the servant of a courtesan in <i>Promos and Cassandra</i>, the ballad-seller Simplicity of <i>The Three Lords and Three Ladies of London</i>, and two Vices of the interludes, Ill Report of <i>The Most Virtuous and Godly Susanna</i> and Nichol Newfangle of <i>Like Will to Like</i>. Of all the characters of other plays, early or late, Thersites is among the three nearest and Iago among the five.',
   'With the speeches compared as they stand, his two nearest earlier characters are Richard III and the Bastard of <i>King John</i>. Both address the audience directly, and Weimann places both among the characters who speak from the Vice’s position on the stage.',
   'The cluster’s name is not a description of Hamlet. Over repeated groupings he stays near the border between the railers and the clowns. The neighbours are the evidence.'],
  src=[HAM_SRC, 'Site: the character page for Hamlet, and the case studies “Gerontus is Shylock’s closest match” and “The new character criticism”.'],
  live=[('Hamlet’s page', CH + 'A11954_32_HAMLET.html'), ('Tosspots and tavern railers', SITE + 'cluster_11.html')])

S(6, 'Weimann traced Hamlet’s wordplay to the Vice in 1978',
  cols(source('weimann', 'lib-weimann-130.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, p. 130.', 'Weimann, page 130'),
       '<div class="numbers two"><div class="n1"><b>71 of 140</b> <span>proverbs in the play are spoken by the Prince (Tilley’s count)</span></div>'
       '<div class="n3"><b>about 90</b> <span>puns, more than any other character in Shakespeare (Mahood’s count)</span></div></div>', cls='lean-left')
  + chain([('The morality Vice', 'sets the pace for wordplay', 'k3'), ('Hamlet', 'does the same', 'k1')]),
  ['Robert Weimann reached the same result from the history of the stage. Hamlet, like the old morality Vice, sets the pace for wordplay and uses more puns than any other character in Shakespeare. Half of the proverbs in the play are his.',
   'The two counts are not Weimann’s own. He takes the proverbs from M. P. Tilley and the puns from M. M. Mahood.',
   'The ranking on the site was made without any knowledge of this argument. It compares speech with speech, and it puts the Vices of the interludes among Hamlet’s nearest earlier characters.'],
  src=['weimann'], cls='sidepic')

S(6, 'Weimann also set a limit: Hamlet is no Vice',
  cols(source('weimann', 'lib-weimann-150.jpg', 'Weimann, p. 150.', 'Weimann, page 150')
       + chips('Weimann’s list of those who speak from the same place on the stage (p. 224). In bold: among the ten later characters nearest to Hamlet on the site',
               ['the clowns', 'Richard of Gloucester', '<b>Iago</b>', '<b>Thersites</b>', 'Apemantus', 'the Bastard', 'Hamlet in his madness'], 'gold'),
       shot('map-hamlet.png', 'The Map with Hamlet, Hieronimo, Iago, Thersites, Apemantus and Nichol Newfangle marked', 'Hamlet and the characters named here, on the Map. Hieronimo is far off.'), cls='even')
  ,
  ['Weimann lists the characters who speak from the same position on the stage, close to the audience: the clowns, Richard of Gloucester, Iago, Thersites, Apemantus, the Bastard, and Hamlet in his madness (p. 224). He writes that in speech patterns Hamlet and Apemantus have much in common (p. 230). These are the names the ranking returns.',
   'He also sets a limit. Hamlet is no Vice, and his relations with the Vice are more tenuous than Richard III’s. The ranking agrees with that too: the Vices are among Hamlet’s neighbours, and the nearest of them is not as near as Thersites or Iago.',
   'The picture is taken from the Map of the site. Hamlet lies beside Nichol Newfangle, the Vice of <i>Like Will to Like</i>, and near Thersites and Apemantus. Hieronimo lies at the other side of the Map. Positions on the Map are approximate; the ranks are computed from the full lists of numbers.'],
  src=['weimann'], live=[('Open the Map', MAP), ('Hamlet’s page', CH + 'A11954_32_HAMLET.html')], cls='sidepic')

S(6, 'A <i>Hamlet</i> was on the stage by 1589, and no record names its author',
  axis(1585, 1625, [(1589, 'Nashe mocks|a <i>Hamlet</i>', 0, 'e1'), (1594, 'Henslowe records|a performance', 2, 'e1', 'end'), (1596, 'Lodge recalls|its ghost', 0, 'e1', 'start'),
                    (1603, 'first quarto', 1, 'e3', 'end'), (1604.5, 'second quarto', 1, 'e2', 'start'), (1623, 'Folio', 0, 'e2')], h=290)
  + '<div class="cards two"><div class="c3"><h3>A lost play by Kyd</h3><p>Malone; Erne; Freebury-Jones. The play of 1589 is lost. It was a source for Shakespeare.</p></div>'
    '<div class="c2"><h3>Shakespeare’s own first version</h3><p>Bourus; Taylor and Loughnane. The play of 1589 survives as the quarto of 1603. Shakespeare revised it about 1602.</p></div></div>',
  ['So far the Hamlet in question has been the Hamlet of the Folio. There is an earlier one. A play about Hamlet was on the stage by 1589. Thomas Nashe mocks it in that year, Philip Henslowe records a performance in 1594, and Thomas Lodge recalls its ghost in 1596. None of the three names an author.',
   'Three texts of Shakespeare’s play were printed: the short quarto of 1603, the long quarto of 1604–5, and the Folio of 1623.',
   'One account, which goes back to Edmond Malone, holds that the play of 1589 is lost and was written by Thomas Kyd. Lukas Erne and Darren Freebury-Jones follow it. Freebury-Jones calls the lost play the chief source of Shakespeare’s tragedy.',
   'The other account is Terri Bourus’s: the play of 1589 was Shakespeare’s own first version, it survives as the quarto of 1603, and he revised it about 1602. Gary Taylor and Rory Loughnane accept her case in the New Oxford Shakespeare.',
   'The dispute matters to this case in a plain way. On Malone’s account the Hamlet who first followed Hieronimo is lost and cannot be compared. On Bourus’s account he survives in the quarto of 1603.'],
  src=['bourus', 'nosac', 'For the other account: Darren Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”, p. 5; Lukas Erne, <i>Beyond The Spanish Tragedy</i> (2001).'])

S(6, 'Scholars dispute who wrote the <i>Hamlet</i> of 1589',
  source('bourus', 'lib-bourus-209.jpg', 'Bourus, <i>Young Shakespeare’s Young Hamlet</i>, p. 209.', 'Bourus, page 209')
  + source('nosac', 'lib-nosac-547.jpg', 'Taylor and Loughnane, “The Canon and Chronology of Shakespeare’s Works”, p. 547.', 'Taylor and Loughnane, page 547'),
  ['Terri Bourus disputes each step of the older account. Malone’s case rested on his belief that Shakespeare wrote nothing before 1591, which no one now holds. R. B. McKerrow, W. W. Greg and E. A. J. Honigmann had already judged that Nashe’s words do not show Kyd to be the author. Bourus argues that the play of 1589 was Shakespeare’s own first version, that it survives as the quarto of 1603, and that he revised it about 1602. Gary Taylor and Rory Loughnane accept her case in the New Oxford Shakespeare and date the first version to late 1588 and the revision to 1602–3.'],
  src=['bourus', 'nosac',
       'Terri Bourus, “Enter Shakespeare’s Young Hamlet, 1589”, <i>Actes des congrès de la Société française Shakespeare</i> 34 (2016).',
       'Terri Bourus, ed., “Canonizing Q1 Hamlet”, special double issue, <i>Critical Survey</i> 31.1/2 (2019): Dennis McCarthy, “Harvey’s 1593 ‘To Be and Not To Be’: The Authorship and Date of the First Quarto of Hamlet”, pp. 87–100; John V. Nance, “Shakespeare, Virgil and the First Hamlet”, pp. 113–29; Douglas Bruster, “Beautified Q1 Hamlet”, pp. 58–71; Rory Loughnane, “What Doesn’t Happen in Hamlet”, pp. 168–86.',
       'For the other account: Darren Freebury-Jones, “Kyd and Shakespeare: Authorship versus Influence”, p. 5; Lukas Erne, <i>Beyond The Spanish Tragedy</i> (2001).'], cls='twopages')

S(6, 'The essays of 2019 on the quarto do not speak with one voice',
  cols(kcol('For the early date', [('Bourus', 'the play of 1589 is Shakespeare’s own first version', 'k1'), ('Taylor and Loughnane', 'first version late 1588, revision 1602–3', 'k1'), ('McCarthy', 'Nashe, Harvey and Jonson knew the text of the quarto', 'k1'), ('Nance', 'the Troy speech owes nothing to <i>Dido</i>', 'k1')]),
       kcol('Open, or against', [('Bruster', '“whether by Kyd or by Shakespeare”; the quarto perhaps reported', 'k2'), ('Loughnane', '“little agreement” about where the quarto comes from', 'k2'), ('Wiggins, 2014', 'the quarto is a later, derived text', 'k3'), ('Stern, 2013', 'the quarto is a later, derived text', 'k3')]), cls='even')
  + keys(('What is at stake', 'is the early play a source for Shakespeare’s later play, or an early version of it?', 'k3')),
  ['Taylor and Loughnane state what is at stake: who wrote the early play “determines whether we consider it a source for Shakespeare’s later play, or an early version of that later play” (p. 544).',
   'In 2019 Bourus edited a double issue of <i>Critical Survey</i> on the quarto. In it Dennis McCarthy argues from the pamphlets of Nashe and Gabriel Harvey (1593–4), from Ben Jonson and from the title page that the play they knew was the text of the quarto (pp. 89–97). John V. Nance removes one obstacle to the early date, the supposed debt of the Troy speech to Marlowe and Nashe’s <i>Dido</i> (pp. 117–23).',
   'The issue does not speak with one voice. Douglas Bruster leaves the author of the early play open, “whether by Kyd or by Shakespeare” (p. 67), and still treats the quarto as a version of the Folio text, perhaps reported (p. 69). Rory Loughnane writes that there is “little agreement” about where the quarto comes from (p. 185). Outside the issue, Martin Wiggins’s catalogue of 2014 and Tiffany Stern’s article of 2013 keep the quarto as a later, derived text. The question is open.'],
  src=['Terri Bourus, ed., “Canonizing Q1 Hamlet”, ' + CS31 + ': Dennis McCarthy, pp. 89–97; John V. Nance, pp. 117–23; Douglas Bruster, pp. 67–9; Rory Loughnane, p. 185.', 'nosac'])

S(6, 'Taylor finds Shakespeare’s phrasing, and none of Kyd’s, in a scene only the 1603 quarto has',
  cols('<p class="lead">Phrases in the scene that occur in only one other play of 1564–1614</p>'
       + bars([('Shakespeare', 12, 'b1'), ('Jonson', 3, 'b2'), ('Chapman', 2, 'b3'), ('Kyd', 0, 'b4')], unit='', top=12)
       + keys(('271', 'words in the scene', 'k1'), ('346', 'plays checked', 'k2'), ('33', 'such phrases', 'k3')),
       q('Shakespeare did not need Thomas Kyd to teach him anything about Gothic ghosts. And we do not need a lost play by Thomas Kyd, or elaborate theories of unauthorised transmission, to explain anything in the text of Q1 <i>Hamlet</i>, or anything in the references to a play about Hamlet between 1589 and 1596.',
         'Gary Taylor, “Shakespeare’s Early Gothic Hamlet”, ' + CS31 + ', p. 19', 'inline rose')),
  ['The quarto of 1603 has one scene that the later texts lack. In it Horatio tells the Queen that Hamlet is back in Denmark, and she takes her son’s side against the King. Gary Taylor tested its 271 words against the 346 plays in Literature Online that were first acted between 1564 and 1614, looking for runs of two, three or four words that occur in only one other play.',
   'He found 33. Twelve are in Shakespeare, four times as many as in any other playwright, and eight of the twelve are in plays of 1588 to 1595. Of Kyd he reports: “Thomas Kyd, the alleged author of the 1589 ‘Ur-Hamlet’, has no parallels at all” (p. 10). In a second test, against 15,109 books printed in the same years, Shakespeare again came first.'],
  src=['Gary Taylor, “Shakespeare’s Early Gothic Hamlet”, ' + CS31 + ', pp. 4–25. The figures are from pp. 9–13 and the Appendix, pp. 20–23.'])

S(6, 'Taylor adds a second test and two arguments from the stage',
  rows(('8 of the 12', 'parallels with Shakespeare are in plays of 1588 to 1595'), ('15,109 books', 'a second test, against the books printed in the same years: Shakespeare again first'),
       ('The Ghost', 'speaks to the living and frightens them; the ghosts of Seneca and of Kyd do not (pp. 5–7)'), ('The ending', 'four deaths in under 200 words, as in <i>Titus Andronicus</i> (pp. 14–16)'))
  + keys(('In 1987', 'Taylor accepted the lost play by Kyd; here he withdraws that view', 'k2'), ('Not on the site', 'this is evidence of who wrote a scene; the site compares characters', 'k1')),
  ['Taylor concludes that Shakespeare wrote the scene, and wrote it early. He adds two arguments from the stage. The Ghost speaks to the living and frightens them, which the ghosts of Seneca and of Kyd do not do (pp. 5–7). The quarto ends like <i>Titus Andronicus</i>, with four deaths in under 200 words (pp. 14–16). Taylor is withdrawing his own earlier view here: in 1987 he had accepted the lost play by Kyd (p. 24, note 24).',
   'This is evidence about who wrote one scene. It is evidence of a kind the site does not have. What the site can do is compare the characters of the quarto with every earlier character, as it did for the Folio.'],
  src=['Gary Taylor, “Shakespeare’s Early Gothic Hamlet”, ' + CS31 + ', pp. 4–25.'])

S(6, 'The quarto of 1603 is on the site, and half of its parts keep the Folio’s group',
  beside(shot('map-quarto.png', 'The Map with the parts of the 1603 quarto as red diamonds, the same parts in the Folio as blue rings, and a line joining each pair'),
         [('16 parts', 'of the quarto, as red diamonds; blue rings are the same parts in the Folio', 'k3'),
          ('7 of 14 pairs', 'share a group: Hamlet, the Ghost, Ofelia, Gertred, Corambis, the Gravedigger, Gilderstone', 'k2'),
          ('7 change group', 'among them Leartes, Horatio and the King', 'k1'),
          ('Read the group, not the length', 'each diamond was set among the five members of its group most like it; a line’s length is not a measurement', 'k3')]),
  ['The groups on the site were formed from one text of each play, and for <i>Hamlet</i> that text is the Folio. The quarto of 1603 was read into the data with the other texts. Its 16 parts of 150 words or more are now on the site as a play in its own right: each was placed afterwards in the group it is nearest to, and the groups themselves were not formed again.',
   'The picture sets the two texts together on the Map. A red diamond is a part of the quarto, a blue ring is the same part in the Folio, and a line joins the two. Fourteen of the quarto’s parts have a counterpart in the Folio. Seven of the fourteen fall in the same group as their counterpart: Hamlet, the Ghost, Ofelia, Gertred, Corambis, the Gravedigger and Gilderstone. Seven fall in another group, among them Leartes, Horatio and the King. Leartes falls with the romantic leads, where the Folio’s Laertes is with the grieving nobles.',
   'The picture has a limit. The quarto’s parts were not given a position by the method that made the Map. Each diamond was set among the five members of its group that are most like it. For each of the seven pairs that share a group, the Folio part is the member most like the quarto part, so the diamond was drawn towards the ring. For the other seven, the diamond stands in the area of another group. The picture therefore shows which parts keep their group and which do not. It does not measure how far a part changed: the length of a line is not a measurement. The measured likeness of each pair is given three slides later.'],
  src=[HAM_SRC],
  live=[('The quarto’s Hamlet', CH + 'A11959_HAMLET.html'), ('Open the Map', MAP)])

S(6, 'The same soliloquy in the two texts',
  cols(facs('facs-hamlet-q1.jpg', 'Hamlet, the quarto of 1603.', Q1_ED),
       facs('facs-hamlet.jpg', 'Hamlet, the Folio, 2.2.', FF_ED, cls='rose'))
  + keys(('16,048 words', 'the quarto of 1603', 'k3'), ('28,055 words', 'the Folio text', 'k1'), ('Shown', 'the same soliloquy in both', 'k2')),
  ['The quarto is a little over half as long as the Folio text. The slide shows the opening of the same soliloquy in each: the wording, the order of the lines and the length all differ.'],
  src=[Q1_SRC, FF_SRC])

S(6, 'Scholars of the quarto describe a different prince and a different court',
  ranktable(['', 'Quarto of 1603', 'Later texts'],
            [['Hamlet’s age', 'about 17', '30'], ['The prince', '“an adolescent intensely focused on action”', 'delays, and rebukes himself at greater length'],
             ['The Queen', 'swears she knew nothing of the murder; sides with her son', 'has no such scene'],
             ['Ofelia, Ophelia', 'keeps breaking in on Hamlet', 'is talked over'], ['The counsellor', 'Corambis', 'Polonius']])
  + keys(('Continisio', 'on the prince and the Queen (pp. 145–50)', 'k1'), ('Wagoner', 'on Ofelia in the nunnery scene (pp. 47–53)', 'k2')),
  ['Scholars who study the quarto describe different characters. Tommaso Continisio notes that Yorick’s skull has lain in the earth “this dozen year”, which makes the quarto’s Hamlet about 17, where the longer text makes him 30. The quarto’s prince goes straight at his revenge and asks his mother to help him; the Queen swears that she knew nothing of the murder and sides with her son (pp. 145–8). He calls the quarto’s Hamlet “an adolescent intensely focused on action” (p. 150).',
   'Michael M. Wagoner shows that in the nunnery scene the quarto’s Ofelia keeps breaking in on Hamlet, while the later Ophelia is talked over (pp. 47–53). The counsellor is called Corambis, not Polonius.'],
  src=['Tommaso Continisio, “‘Brief Let Me Be’: Telescoped Action and Characters in Q1 and Q2 Hamlet”, ' + CS31 + ', pp. 144–52.',
       'Michael M. Wagoner, “Ofelia’s Interruption of Ophelia in Hamlet”, ' + CS31 + ', pp. 43–57.'])

S(6, 'Each part of the quarto is nearest to its own counterpart in the Folio',
  beside('<div><p class="lead">Likeness of each quarto part to its Folio counterpart (from −1 to 1)</p>'
         + bars([('The Ghost', 0.82, 'b1'), ('Marcellus', 0.74, 'b2'), ('The Gravedigger', 0.66, 'b2'), ('Hamlet', 0.66, 'b3'), ('Horatio', 0.62, 'b2'), ('Corambis (Polonius)', 0.62, 'b2'),
                 ('Ofelia', 0.57, 'b2'), ('The King', 0.53, 'b4'), ('Leartes', 0.51, 'b4'), ('Gertred, the Queen', 0.49, 'b4')], unit='', top=1) + '</div>',
         [('Changes least', 'the Ghost', 'k1'), ('Between', 'Hamlet', 'k2'), ('Change most', 'the Queen, the King and Laertes', 'k3')]),
  ['The comparison confirms that these are the same parts and that they differ. For each main part of the quarto, the nearest part in the Folio play is its counterpart. The Ghost changes least between the two texts. The Queen, the King and Laertes change most, and Hamlet stands between.',
   'The bars are computed from the parts as they stand on the site. A figure of 1 would mean that the two parts could not be told apart.'],
  src=[HAM_SRC],
  live=[('Case study: the quarto and the Folio', CS + 'rq06-landmark-origins.html#quarto-1603')])

S(6, 'The quarto’s Hamlet stands nearer to Hieronimo than the Folio’s does',
  cols(ranktable(['Part', 'Folio text', 'Quarto of 1603'],
                 [['Hamlet', ('116th', 'n'), ('38th', 'n near')], ['The Ghost', ('32nd', 'n near'), ('44th', 'n')], ['Laertes', ('24th', 'n near'), ('107th', 'n')],
                  ['The King', ('112th', 'n'), ('346th', 'n far')], ['The Queen', ('74th', 'n'), ('753rd', 'n far')]]),
       source('bourus', 'lib-bourus-178b.jpg', 'Bourus, <i>Young Shakespeare’s Young Hamlet</i>, p. 178.', 'Bourus, page 178'))
  + keys(('In the quarto', 'the prince is the part nearest to Hieronimo', 'k3'), ('In the Folio', 'he is the fifth', 'k1'), ('Measured against', 'the same 2,111 earlier characters', 'k2')),
  ['For the quarto’s Hamlet, Hieronimo is 38th of the 2,111 earlier characters, where for the Folio’s Hamlet he is 116th. With the speeches compared as they stand he is 12th for the quarto’s Hamlet and 22nd for the Folio’s. Both comparisons move the same way.',
   'The other parts move the other way. Laertes is nearer to Hieronimo in the Folio (24th) than in the quarto (107th). So in the quarto the manner of Kyd’s revenger is strongest in the prince, and in the Folio it is strongest in Laertes and the Ghost.'],
  src=['bourus', HAM_SRC],
  live=[('Hieronimo’s page', CH + 'A04942_HIERONIMO.html'), ('Hamlet’s page (Folio text)', CH + 'A11954_32_HAMLET.html')], cls='lean-left')

S(6, 'Among the 768 characters before 1589, Hieronimo is the nearest of all to the quarto’s Hamlet',
  cols(ranktable(['Place of Hieronimo among the 768', 'As they stand', 'Against its own play'],
                 [['The quarto’s Hamlet', ('1st', 'n near'), ('12th', 'n near')], ['The Folio’s Hamlet', ('2nd', 'n'), ('32nd', 'n')]])
       + '<div class="keys col"><div class="k2"><b>If the quarto is the play of 1589</b> <span>only the 768 characters before 1589 are earlier</span></div><div class="k3"><b>Bourus</b> <span>the quarto “does indeed imitate Kyd, as Nashe claimed” (p. 178)</span></div></div>',
       shot('site-rq06-quarto.png', 'The case study’s section on the quarto and the Folio'), cls='even charts')
  + keys(('On the site', 'the case study gives Hieronimo’s place for eight parts, in both texts', 'k1')),
  ['If the quarto is the play of 1589, the earlier characters are only those before 1589, and there are 768 of them. Among these Hieronimo is the nearest of all to the quarto’s Hamlet when the speeches are compared as they stand, and 12th in the other comparison. The Folio’s Hamlet, set against the same 768, has him 2nd and 32nd.',
   'Bourus writes that the quarto “does indeed imitate Kyd, as Nashe claimed”, and that at several points it stands closer to the play’s sources and to the 1580s than the later texts do (p. 178). The ranking agrees with her description of the two texts.'],
  src=['bourus', HAM_SRC],
  live=[('Case study: the quarto and the Folio', CS + 'rq06-landmark-origins.html#quarto-1603')])

S(6, 'The quarto’s Hamlet is nearer to the mourners; the Folio’s is nearer to the schemers',
  cols('<p class="lead">Groups of earlier characters: nearer to the Folio’s Hamlet (left) or to the quarto’s (right)</p>'
       + divbars([('Mourners, mothers and doleful voices', 4.6), ('Ghosts, curses and horror voices', 3.1), ('Grieving nobles and sufferers', 2.3),
                  ('Citizens, tradesfolk and neighbours', -3.9), ('Allegory, Nature and pageant voices', -3.9), ('Intriguers and schemers', -5.6)], top=6),
       source('bourus', 'lib-bourus-133.jpg', 'Bourus, <i>Young Shakespeare’s Young Hamlet</i>, p. 133.', 'Bourus, page 133'))
  + keys(('Shown', 'the three groups at each end, of 25', 'k2'), ('Unit', 'mean difference in likeness, in hundredths', 'k1')),
  ['Every earlier character is a little nearer to one Hamlet or to the other. Taken by group, the quarto’s Hamlet is nearer to the mourners, to the ghosts and cursers, and to the grieving nobles. The Folio’s Hamlet is nearer to the intriguers and schemers.'],
  src=['bourus', 'Tommaso Continisio, “‘Brief Let Me Be’: Telescoped Action and Characters in Q1 and Q2 Hamlet”, ' + CS31 + ', pp. 144–52.', HAM_SRC], cls='lean-left')

S(6, 'The quarto’s Hamlet gains on the voices of English Seneca; the Folio’s gains on men who plot',
  cols(chips('Nearer to the quarto’s Hamlet: voices of lament', ['Dercetas, <i>Antonius</i>', 'Cornelia, <i>Cornelia</i>', 'Antigone, <i>Jocasta</i>', 'Marcella, <i>Gorboduc</i>', 'Hecuba, <i>Troas</i>'], 'no'),
       chips('Nearer to the Folio’s Hamlet: men who plot and argue', ['Worcester, <i>1 Henry IV</i>', 'Buckingham, <i>Richard III</i>', 'Ateukin, <i>James IV</i>', 'Planet, <i>Jack Drum</i> (1600)', 'Anaides, <i>Cynthia’s Revels</i> (1600)'], ''), cls='even')
  + keys(('Nashe, 1589', 'English Seneca affords “whole Hamlets, I should say handfuls of tragical speeches”', 'k3'))
  + keys(('1,063 lines', 'in the quarto from Hamlet’s self-rebuke to his revenge', 'k1'), ('2,364 lines', 'in the longer text (Bourus, pp. 132–3)', 'k1'), ('After late 1601', 'the revision follows the satirical plays of Jonson, Marston and Dekker (Bourus, p. 197)', 'k2')),
  ['The characters that the quarto’s Hamlet gains on most are voices of lament from Seneca in English and from the tragedies modelled on him: Dercetas in <i>Antonius</i>, Cornelia in Kyd’s <i>Cornelia</i>, Antigone in <i>Jocasta</i>, Marcella in <i>Gorboduc</i>, Hecuba in <i>Troas</i>. Nashe’s gibe of 1589 was that English Seneca would afford “whole Hamlets, I should say handfuls of tragical speeches” (quoted by Bourus, p. 159).',
   'The characters that the Folio’s Hamlet gains on most are men who plot and argue: Worcester in <i>1 Henry IV</i>, Buckingham in <i>Richard III</i>, Ateukin in <i>James IV</i>. And the two nearest earlier characters of the Folio’s Hamlet, Planet and Anaides, are from plays of 1600 by Marston and Jonson. For the quarto’s Hamlet they are 9th and 7th, and the nearest is Lance, the clown of <i>The Two Gentlemen of Verona</i>.',
   'This matches what scholars of the two texts report. Bourus counts 1,063 lines in the quarto between Hamlet’s self-rebuke and his revenge, and 2,364 in the longer text, which also lengthens his criticism of himself (pp. 132–3). She shows that the revision cannot have begun before late 1601, after the satirical plays of Jonson, Marston and Dekker in the quarrel of the theatres (p. 197). Continisio sets the quarto’s prince, bent on action, against the later prince, a figure, in a phrase he quotes, of “immense psychological complexity” (p. 150).'],
  src=['bourus', HAM_SRC])

S(6, 'Four other short early texts do not shift this way',
  '<p class="lead">Shift toward the mourners’ group: the short early text set against the Folio text</p>'
  + divbars([('Hamlet, quarto of 1603', 4.6), ('Romeo, quarto of 1597', -0.3), ('Juliet, quarto of 1597', -0.4),
             ('Warwick, <i>3 Henry VI</i>, 1595', -0.5), ('Falstaff, <i>Merry Wives</i>, 1602', -5.3)], top=6)
  + keys(('Hamlet', 'the mourners’ group is 1st of 25', 'k3'), ('The other four parts', '13th, 15th, 19th and 23rd', 'k1'), ('Agrees with Bourus', 'and does not prove her account: a cut or reported text could also keep the laments', 'k2')),
  ['A short text might differ from a long one simply because it is short. Four other plays of Shakespeare survive in a short early text and a Folio text, and their texts are in the data too. In none of them does a leading part of the short text move toward the mourners or the ghosts. The shift is particular to <i>Hamlet</i>.',
   'The result agrees with Bourus’s account, in which the quarto is the earlier play and the revision moved the prince away from Kyd. It does not prove that account. A text shortened for the stage, or written down from memory, could lose the reflective speeches and keep the laments. The four other short texts make a general explanation of that kind less likely. They cannot rule out a particular history for this one play.'],
  src=[HAM_SRC, 'The short early texts: <i>Romeo and Juliet</i> (1597), <i>The Merry Wives of Windsor</i> (1602), and <i>The True Tragedy of Richard Duke of York</i> (1595), the short text of <i>3 Henry VI</i>.'], cls='widebars')

S(6, 'The comparison cannot date the quarto or name its author',
  '<p class="lead">A test: date a play from the ten plays most like it. The shaded bars show how far the test is usually wrong.</p>'
  + axis(1585, 1620, [(1589, 'a <i>Hamlet</i>|on the stage', 0, 'e1'), (1602, 'the revision,|on Bourus’s account', 1, 'e1', 'end'),
                      (1608, 'the test’s date for|the Folio text', 0, 'e3', 'end'), (1610, 'the test’s date for|the quarto', 0, 'e3', 'start')],
         bands=[(1601.5, 1614.5, 0, 'e3'), (1603.5, 1616.5, 0, 'e3')], h=270)
  + '<div class="cards two"><div class="c2"><h3>What the comparison shows</h3><p>The quarto’s prince speaks more like Kyd’s revenger and the mourners of the older tragedy than the Folio’s prince does.</p></div>'
    '<div class="c3"><h3>What it cannot show</h3><p>Which text came first, when either was written, or who wrote it.</p></div></div>'
  + keys(('One position for each part', 'the soliloquies and the mockery are averaged', 'k1'), ('Groups not formed again', 'the quarto’s parts were placed afterwards', 'k3')),
  ['The comparison cannot date either text. I tried to date plays from the dates of the plays most like them. For plays of known date between 1580 and 1615 that method is wrong by a median of six and a half years, and it places both texts of <i>Hamlet</i> after 1605: the Folio text at 1608 and the quarto at 1610. It cannot tell 1589 from 1602.',
   'It cannot name an author. Taylor’s test of phrasing is evidence of that kind; likeness of manner between characters is not.',
   'A part has one position for all its speeches, so the soliloquies and the mockery are averaged. And the quarto’s parts were placed on the site after the groups had been formed from the Folio text. To form the groups again with the quarto as one of the plays would move other parts and change the figures of every case study; that has not been done.'],
  src=[HAM_SRC])

S(6, 'After <i>Hamlet</i> the revengers divide: some speak like Hieronimo, others like Hamlet',
  cols(ranktable(['Later character', 'Hieronimo', 'Hamlet'],
                 [['Antonio, <i>Antonio’s Revenge</i> (1602)', ('5th', 'n near'), ('550th', 'n far')],
                  ['Hoffman, <i>Hoffman</i> (1602)', ('35th', 'n near'), ('328th', 'n far')],
                  ['Vindice, <i>The Revenger’s Tragedy</i> (1606)', ('2,124th', 'n far'), ('25th', 'n near')],
                  ['Clermont, <i>The Revenge of Bussy</i> (1610)', ('2,123rd', 'n far'), ('79th', 'n near')],
                  ['Iago, <i>Othello</i> (1604)', ('696th', 'n far'), ('2nd', 'n near')],
                  ['Thersites, <i>Troilus and Cressida</i> (1602)', ('522nd', 'n far'), ('8th', 'n near')]]),
       shot('map-revengers.png', 'The Map with Hieronimo, Antonio, Hoffman, Hamlet, Vindice, Clermont, Iago and Thersites marked', 'On the Map: Antonio and Hoffman beside Hieronimo; the others near Hamlet.'), cls='even')
  + keys(('Shaded', 'the nearer of the two for each later part', 'k3'), ('Ranked among', '2,242 to 3,634 earlier characters', 'k2')),
  ['Critics draw one line of revengers. By speech there are two. Antonio and Hoffman, in plays written within a year or so of the Folio <i>Hamlet</i>, speak like Hieronimo: he is 5th of 2,242 earlier characters for Antonio and 35th for Hoffman. Titus Andronicus, before them, has Hieronimo 11th of 1,403. The Folio’s Hamlet is far from the two later ones: 550th for Antonio and 328th for Hoffman. The nearest earlier character to Antonio is the Ghost of <i>Hamlet</i>.',
   'Vindice and Clermont, the revengers of 1606 and 1610, speak like Hamlet. For Vindice, Hamlet is 25th of 2,959 and Hieronimo 2,124th.',
   'Hamlet’s manner also passes to parts that are not revengers. He is the 2nd nearest earlier character to Iago, after Lorenzo, the villain of <i>The Spanish Tragedy</i>, and the 8th nearest to Thersites. With the speeches compared as they stand, a comparison that favours long parts, Hamlet is among the five nearest earlier characters for all six in the table and the nearest of all for Iago and for Malevole.',
   'The picture is from the Map of the site. Positions on the Map are approximate; the ranks in the table are computed from the full lists of numbers.'],
  src=[HAM_SRC, 'Site: Case studies, “Gerontus is Shylock’s closest match among 1,571 earlier characters”.'],
  live=[('Open this case study', CS + 'rq06-landmark-origins.html'), ('Vindice’s page', CH + 'A13843_VINDICE.html'), ('Iago’s page', CH + 'A11954_34_IAGO.html'), ('Open the Map', MAP)], cls='sidepic')

S(6, 'The usual line of revengers joins two things: the task and the manner of speech',
  source('doran', 'lib-doran-138.jpg', 'Doran, <i>Endeavors of Art</i>, p. 138.', 'Doran, page 138')
  + cols(chain([('Kyd’s manner', 'the lament and the curse', 'k3'), ('Titus, Antonio, Hoffman', 'and, in the Folio <i>Hamlet</i>, Laertes and the Ghost', 'k3')]),
         chain([('The fool’s and the Vice’s manner', 'mockery and wordplay', 'k1'), ('The Folio’s Hamlet', 'then Vindice, Clermont, Iago, Thersites', 'k1')])),
  ['Doran describes the type that follows <i>Hamlet</i>: the malcontent, in whom the interest in psychology and the interest in satire join, “with his bitter wit exposing all the ugliness of the society around him”.',
   'The case comes to this. The usual line from Hieronimo to Hamlet to Vindice joins two things that the comparison separates, the revenger’s task and the manner of speech. Kyd’s manner, the lament and the curse, goes on in Titus, Antonio and Hoffman, and in the Folio <i>Hamlet</i> it is in Laertes and the Ghost. The Folio prince has the revenger’s task and speaks in the manner of the fool and the Vice. That combination is what Vindice, Iago and the malcontents take up. The quarto of 1603 has a prince who stands nearer to Kyd.'],
  src=['doran', HAM_SRC], cls='pagewide withkey')

S(6, 'Falstaff’s character has been argued over since 1777',
  cols('<figure class="source"><div class="cover big">' + img('lib-morgann-title.jpg', 'Title page of Morgann’s Essay, 1777') + '</div><div class="printed"><button type="button" class="zoom" data-zoom="assets/lib-morgann-4.jpg" aria-label="Enlarge the page">' + img('lib-morgann-4.jpg', 'Morgann, page 4') + '</button><figcaption>Morgann, <i>Essay</i> (1777), title page and p. 4.</figcaption></div></figure>',
       q('Cowardice <i>is not</i> the <i>Impression</i>, which the <i>whole</i> character of <i>Falstaff</i> is …', 'Morgann, pp. 4–5', 'gold'), cls='lean-left')
  + keys(('What he does', 'single actions, such as running away', 'k2'), ('The impression', 'of the whole character: not cowardice', 'k1'), ('On the site', 'the same distinction: role and voice', 'k3')),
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
  cols(chips('Nearest by speech', ['Simplicity', 'Lance', 'Adam'], 'yes') + chips('Nearest by role description', ['old men', 'knights'], 'gold'),
       facs('facs-h4.jpg', 'Falstaff, <i>1 Henry IV</i> 5.1.', 'First quarto (London: P. S. for Andrew Wise, 1598), Internet Archive.'), cls='even')
  + keys(('82%', 'of characters: the ten nearest by speech and the ten nearest by role share no one', 'k3')),
  ['The case study compares two kinds of neighbour. One list is made from the speeches. The other is made from the catalogue’s descriptions of the roles.',
   'For Falstaff the lists differ completely: clowns by speech, old men and knights by role. That is true of most characters. For 82% of them the two lists of ten have no one in common. A genealogy has to say whether it follows voice or role.'],
  src=['Site: Case studies, “Falstaff sounds like earlier clowns and is described like earlier knights” (tentative).',
       'Page image: <i>The History of Henrie the Fourth</i> (London, 1598), scan on the Internet Archive (archive.org/details/shakespearehenryivQ1).'],
  live=[('Open this case study', CS + 'rq08-style-vs-function.html')])

S(6, 'Weimann traced Falstaff to the stage clown Tarlton',
  cols(source('weimann', 'lib-weimann-191.jpg', 'Weimann, <i>Shakespeare and the Popular Tradition in the Theater</i>, p. 191.', 'Weimann, page 191')
       + chain([('Tarlton', 'the clown of <i>The Famous Victories</i>', 'k2'), ('Kempe', 'probably acted Falstaff', 'k3'), ('Falstaff', '“an immortalized Tarlton”', 'k1')]),
       shot('map-falstaff.png', 'Part of the Map: Falstaff among the clowns', 'Part of the Map. Falstaff lies among the clowns, with his three nearest earlier characters.'), cls='even'),
  ['Weimann’s account is from theatre history. Will Kempe probably acted Falstaff, as Tarlton had acted the clown’s part in <i>The Famous Victories of Henry V</i>; in that respect Falstaff was “an immortalized Tarlton”.',
   'The history of the actors and the comparison of speech point the same way: Falstaff’s voice descends from the clown.'],
  src=['weimann'], live=[('The clowns’ group', SITE + 'cluster_00.html')], cls='sidepic')

# ================================================================ 7. Other fields
S(7, 'The same method applies to any drama with speech prefixes',
  flow(('A printed play', 'Every speech is assigned to a speaker by its prefix.'),
       ('One part', 'All the speeches of one speaker are gathered.'),
       ('A position', 'The language model reads the part and places it.'),
       ('Groups and ranks', 'Clustering finds the groups. Dates give the order.'))
  + keys(('Spanish', 'Golden Age drama', 'k1'), ('French', 'classical drama', 'k2'), ('Korean', 'drama', 'k3'), ('Needed', 'a language model trained on the language', 'k1')),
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
  '<div class="cards rows"><div class="c1"><h3>Trials</h3><p>Records name the judge, the accused and each witness.</p></div><div class="c2"><h3>Sermons</h3><p>Each sermon has a preacher, a date and a place.</p></div><div class="c3"><h3>Debates</h3><p>Parliamentary records name every speaker.</p></div></div>'
  + keys(('A first question', 'do people of the same rank, region or trade speak alike?', 'k1'), ('A second question', 'how does a manner of speaking spread over time?', 'k2')),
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
  + keys(('6,466 parts', 'compared', 'k1'), ('One group, two speeches', 'what the comparison led to', 'k2'), ('Still to do', 'read the speeches', 'k3')),
  ['The two words of the title come down to two pictures. Distribution: one group of voices, the clowns, found across 206 plays. Genealogy: one pair of speeches, fifteen years apart.',
   'In both cases the computation did the part of the work that no reader could do, comparing every part with every other. It then handed back a short list of passages for a reader to judge.'],
  live=[('Open the Map', MAP)])

S(8, 'Limits of the evidence',
  '<div class="cards rows"><div class="c1"><h3>Likeness of speech</h3><p>The comparison measures how alike two parts are in language. It does not measure plot, staging or costume.</p></div><div class="c2"><h3>What survives</h3><p>It covers surviving plays, one edition of each, and parts of 150 words or more.</p></div><div class="c3"><h3>No proof of contact</h3><p>It cannot show who read or saw what.</p></div></div>',
  ['A close match between two characters shows that they speak alike. Whether one dramatist knew the other’s play is a separate question, to be settled by other evidence.',
   'The labels on the case studies (“well supported”, “tentative” and so on) are part of the result and should be quoted with it.'],
  live=[('The site’s methods page', SITE + 'methods.html')])

S(8, 'Address and sources',
  '<div class="closing"><div class="addrrow"><figure class="qr big"><img src="assets/qr-site.png" alt="QR code for the site: hkim1596.github.io/early-modern-drama-character-clustering"></figure><p class="addr">hkim1596.github.io/early-modern-drama-character-clustering<br>github.com/hkim1596/early-modern-drama-character-clustering</p></div><div class="shelf">'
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
<div class="visual"><div class="fitbox">{s['visual']}</div></div>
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
<link rel="stylesheet" href="deck.css?v={ASSET_V}">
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
<dialog id="site-dialog" aria-labelledby="site-dialog-title"><div class="dialog-top"><div><p class="dialog-kicker">From the site</p><h2 id="site-dialog-title"></h2></div><div class="dialog-actions"><button type="button" id="site-dialog-back" hidden>← Back to the Map</button><a id="site-dialog-link" target="_blank" rel="noopener">Open in a new tab ↗</a><button type="button" data-close>Close ×</button></div></div><div id="site-frame-host"></div></dialog>
<dialog id="figure-dialog" aria-label="Enlarged picture"><div class="dialog-top"><h2>Enlarged</h2><button type="button" data-close>Close ×</button></div><div class="figure-scroll"><img id="figure-image" alt=""></div></dialog>
<dialog id="print-dialog" aria-labelledby="print-title"><div class="dialog-top"><h2 id="print-title">Print</h2><button type="button" data-close>Close ×</button></div><p>Choose what to print. In the print window, choose “Save as PDF” to make a file.</p><div class="print-choices"><button type="button" class="primary" data-print="slides">Slides only, one per page</button><button type="button" data-print="notes">Slides with the fuller information</button></div></dialog>
<script src="deck.js?v={ASSET_V}"></script>
</body></html>
'''
with open(OUT, 'w', encoding='utf-8') as f:
    # A space between neighbouring inline elements, so that their words stay
    # apart even where the stylesheet is missing or out of date.
    _inl = r'(?:a|span|b|i|em|strong|button|li|td|th|dt|dd)'
    doc = re.sub(r'(</' + _inl + r'>)(<' + _inl + r'\b)', r'\1 \2', doc)
    f.write(doc)
print('slides:', n)
