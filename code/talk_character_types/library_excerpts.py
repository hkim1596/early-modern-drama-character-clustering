"""Cut the quoted passages out of the library PDFs for the talk.

Each excerpt is a few lines of a printed page with the quoted lines marked in yellow.
It also saves the cover or title page of each work.
Usage: python3 code/talk_character_types/library_excerpts.py /path/to/library
The library is Heejin Kim's reading library; the PDFs are not part of this repository.
"""
import re, subprocess, sys, os, tempfile, html
from PIL import Image, ImageDraw

LIB = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'talks', 'character-types', 'assets')
DPI = 220
MARK = (255, 223, 138)   # the marker colour laid over the quoted lines

DORAN = '16 General Shakespeare criticism and early modern drama/Doran, Madeleine. Endeavors of Art [16.48].pdf'
WR3 = '01 Reference works, bibliographies and databases/Wiggins, Martin. Catherine Richardson. British Drama 1533-1642, A Catalogue, Volume 3, 1590-1597. Oxford University Press, 2013 (vol. 3) [1.72].pdf'
WEIM = '07 Criticism/07.2 Broader studies of the histories/Weimann, Robert. Shakespeare and the Popular Tradition in the Theatre - Studies in the Social Dimension of Dramatic Form and Function [7.2.192].pdf'
LOST = "16 General Shakespeare criticism and early modern drama/McInnis, David, Matthew Steggle, eds. Lost Plays in Shakespeare's England [16.160].pdf"
SAL = '16 General Shakespeare criticism and early modern drama/Salingar, Leo. Shakespeare and Traditions of Comedy [16.24].pdf'
BEV = '06 Sources and literary influences/06.1 Studies/Bevington, David. From Mankind to Marlowe - Growth of Structure in the Popular Drama of Tudor England [6.1.9].pdf'
MORG = '13 Criticism, editing and textual commentary before 1900/Morgann, Maurice. An Essay on the Dramatic Character of Sir John Falstaff. Printed for T. Davies, 1777 [13.55].pdf'
FJ = '05 Authorship, collaboration and dating/Freebury-Jones, Darren. Kyd and Shakespeare- Authorship versus Influence [5.76].pdf'
CRAIG = '05 Authorship, collaboration and dating/Craig, Hugh. Authorship. In The Oxford Handbook of Shakespeare, ed. Arthur F. Kinney, 2012 [5.39].pdf'
BURR = '17 Textual criticism and bibliography, general/Burrows, John. Questions of Authorship - Attribution and Beyond [17.4].pdf'
BOURUS = "04 Textual studies/Bourus, Terri. Young Shakespeare's Young Hamlet - Print, Piracy, and Performance [4.13].pdf"
NOSAC = '05 Authorship, collaboration and dating/Taylor, Gary. Gabriel Egan, eds. The New Oxford Shakespeare, Authorship Companion. Oxford University Press, 2017 [5.209].pdf'

# name, file, pdf page, first words of the quotation, last words, lines of context, column (None, 'L', 'R')
SPECS = [
    ('doran-216', DORAN, 235, 'ONE OF THE delights', 'Tamburlaines and Antonys', 1, None),
    ('doran-220', DORAN, 239, 'by vocation of life', 'a courtier, flattering', 2, None),
    ('doran-328', DORAN, 347, 'We know from the start', 'Cesario is Viola', 2, None),
    ('lost-2', LOST, 16, 'Second, the', 'makes them untypical', 2, None),
    ('knutson-33', LOST, 46, 'Henry David Gray', 'unearthed bone', 2, None),
    ('wr-mouse', WR3, 95, 'Master MOUSE', 'table at court', 2, None),
    ('wr-julia', WR3, 265, 'Madam JULIA', 'Sebastian, a page', 2, None),
    ('wr-lance', WR3, 265, 'Signor LANCE', "Proteus' servant", 1, None),
    ('wr-portia', WR3, 354, 'PORTIA, a lady', 'young male lawyer', 2, None),
    ('wr-shylock', WR3, 354, 'SHYLOCK, a rich', "Jessica's father", 2, None),
    ('wr-falstaff', WR3, 374, 'Sir John FALSTAFF', 'written as Oldcastle', 2, None),
    ('weimann-130', WEIM, 152, 'And Hamlet, like the old', 'Shakespearean character', 2, None),
    ('weimann-150', WEIM, 172, 'Hamlet, however , is no Vice', 'or even Shakespeare', 2, None),
    ('weimann-187', WEIM, 209, 'clown and fool of Renaissance', 'outmoded court fool', 2, None),
    ('weimann-191', WEIM, 213, 'In this respect', 'immortalized Tarlton', 2, None),
    ('salingar-172', SAL, 182, 'In the main plots', 'passed to his heroines', 2, None),
    ('bevington-218', BEV, 229, 'The protagonist, Barabas', 'homiletic "tragedy', 2, None),
    ('freebury-5', FJ, 5, 'Finally, the chief source', 'of the same name', 2, None),
    ('freebury-erne', FJ, 5, 'Notably, Lukas Erne', 'from Kyd', 2, None),
    ('bourus-178', BOURUS, 193, 'Fundamentally, Shakespeare substitutes', 'old, married one', 2, None),
    ('bourus-209', BOURUS, 222, 'Shakespeare, a young writer', '13 years later', 2, None),
    ('nosac-547', NOSAC, 582, 'We find the arguments', 'alternative explanation', 2, None),
    ('craig-22', CRAIG, 45, 'It turns out that', 'modelled statistically', 2, None),
    ('doran-138', DORAN, 157, 'The interests in psychology', 'society around him', 2, None),
    ('doran-319', DORAN, 338, 'Whatever led Shakespeare to present the case', 'tragic downfall, either', 2, None),
    ('doran-307', DORAN, 326, 'Even in the first form of the play', 'leads to Hamlet', 2, None),
    ('bourus-178b', BOURUS, 193, 'The 1603 quarto text', 'as Nashe claimed', 2, None),
    ('bourus-133', BOURUS, 149, 'The canonical text more than doubles', 'criticism in that', 2, None),
]
# whole or part pages: name, file, pdf page, fraction of the page height kept (top, bottom)
# cover or title page of each work: name, file, pdf page
COVERS = [
    ('doran', DORAN, 2), ('wr', WR3, 1), ('weimann', WEIM, 1), ('lost', LOST, 1), ('salingar', SAL, 3),
    ('bevington', BEV, 1), ('morgann', MORG, 7), ('freebury', FJ, 1), ('burrows', BURR, 2), ('craig', CRAIG, 1),
    ('bourus', BOURUS, 1), ('nosac', NOSAC, 1),
]
PAGES = [
    ('morgann-title', MORG, 7, 0.0, 1.0),
    ('morgann-4', MORG, 20, 0.45, 1.0),
    ('burrows-p1', BURR, 2, 0.0, 0.62),
]

def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())

def words(pdf, page):
    x = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True).stdout
    pw = float(re.search(r'<page width="([\d.]+)"', x).group(1)); ph = float(re.search(r'height="([\d.]+)"', x).group(1))
    ws = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in
          re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', x)]
    return pw, ph, ws

def find(ws, phrase, start=0):
    toks = [norm(t) for t in phrase.split() if norm(t)]
    seq = [norm(w[4]) for w in ws]
    for i in range(start, len(seq)):
        j, k, miss = i, 0, 0
        while k < len(toks) and j < len(seq) and j < i + len(toks) + 3:
            if seq[j] == '':
                j += 1; continue
            if seq[j] == toks[k] or (len(toks[k]) > 4 and (toks[k] in seq[j] or seq[j] in toks[k])):
                k += 1
            else:
                miss += 1
                if miss > 1: break
                k += 1
            j += 1
        if k == len(toks) and miss <= 1 and seq[i] and (seq[i] == toks[0] or toks[0] in seq[i]):
            return i, j - 1
    return None

def render(pdf, page):
    d = tempfile.mkdtemp()
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(DPI), '-png', pdf, os.path.join(d, 'p')], check=True)
    return Image.open(os.path.join(d, os.listdir(d)[0])).convert('RGB')

def excerpt(name, rel, page, first, last, ctx, col):
    pdf = os.path.join(LIB, rel)
    pw, ph, ws = words(pdf, page)
    a = find(ws, first)
    if not a: print('NOT FOUND start', name); return
    b = find(ws, last, a[0])
    if not b: print('NOT FOUND end', name); return
    sel = ws[a[0]:b[1] + 1]
    lh = sorted(w[3] - w[1] for w in sel)[len(sel) // 2] * 1.35
    y0, y1 = min(w[1] for w in sel), max(w[3] for w in sel)
    # the column: words whose x overlaps the selection's x extent
    sx0, sx1 = min(w[0] for w in sel), max(w[2] for w in sel)
    two_col = (sx1 - sx0) < 0.6 * pw and any(True for w in ws)
    band = [w for w in ws if w[3] > y0 - ctx * lh and w[1] < y1 + ctx * lh]
    if (sx1 - sx0) < 0.55 * pw:   # a column of a two-column page
        mid = pw / 2
        left = (sx0 + sx1) / 2 < mid
        band = [w for w in band if ((w[0] + w[2]) / 2 < mid) == left]
    x0, x1 = min(w[0] for w in band), max(w[2] for w in band)
    cy0, cy1 = max(0, y0 - ctx * lh), min(ph, y1 + ctx * lh)
    img = render(pdf, page); s = img.width / pw
    pad = 26
    lpad = 22 if (sx1 - sx0) < 0.55 * pw else pad + 14
    box = (int(max(0, x0 * s - lpad)), int(cy0 * s), int(min(img.width, x1 * s + pad)), int(cy1 * s))
    crop = img.crop(box)
    g = crop.convert('L').convert('RGB')
    # mark the quoted lines the way a reader marks a page: yellow laid over the text
    from PIL import ImageChops
    lines = {}
    for w in sel:
        lines.setdefault(round((w[1] + w[3]) / 2 / (lh / 1.35 * 0.8)), []).append(w)
    mask = Image.new('RGB', g.size, (255, 255, 255)); d = ImageDraw.Draw(mask)
    for ws_ in lines.values():
        lx0, lx1 = min(w[0] for w in ws_), max(w[2] for w in ws_)
        ly0, ly1 = min(w[1] for w in ws_), max(w[3] for w in ws_)
        d.rectangle([int(lx0 * s) - box[0] - 4, int(ly0 * s) - box[1] - 3, int(lx1 * s) - box[0] + 4, int(ly1 * s) - box[1] + 3], fill=MARK)
    g = ImageChops.multiply(g, mask)
    g.save(os.path.join(OUT, 'lib-' + name + '.jpg'), quality=82, optimize=True)
    print('ok', name, g.size)

def whole(name, rel, page, top, bottom):
    img = render(os.path.join(LIB, rel), page)
    g = img.crop((0, int(img.height * top), img.width, int(img.height * bottom))).convert('L')
    g.save(os.path.join(OUT, 'lib-' + name + '.jpg'), quality=82, optimize=True)
    print('ok', name, g.size)

def cover(name, rel, page):
    img = render(os.path.join(LIB, rel), page)
    img.thumbnail((520, 760))
    img.save(os.path.join(OUT, 'cover-' + name + '.jpg'), quality=84, optimize=True)
    print('ok cover', name, img.size)

if __name__ == '__main__':
    only = set(sys.argv[2:])   # optional: names of single excerpts to make again
    for c in COVERS:
        if not only: cover(*c)
    for sp in SPECS:
        if not only or sp[0] in only: excerpt(*sp)
    for pg in PAGES:
        if not only or pg[0] in only: whole(*pg)
