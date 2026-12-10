"""Counts for the Hamlet case of the talk: the Folio text and the quarto of 1603 compared.

The site clusters one text of each play. For Hamlet it keeps the Folio text (TCP A11954.32) and
leaves the quarto of 1603 (TCP A11959) out of the clustering, but data/embeddings.npy holds a
vector for every part of both texts. (Since site v1.16.0 the quarto's parts are shown on the site,
placed after clustering by code/add_hamlet_quarto.py.) This script compares the two with the method of the case study
code/case_studies/rq06_landmark_origins.py:

  play-adjusted  the space the clusters are built in (stage 04: each part set against the other
                 parts of its own play, part length removed);
  unadjusted     the vectors as stored.

The rank of an earlier character A for a character C is 1 + the number of earlier clustered
characters of other plays that are more like C than A is. Dates are of first performance, as on
the site. Neither text of Hamlet counts as an earlier play for the other.

It reads data/character_documents.csv.gz, data/embeddings.npy, data/canonical_editions.json,
docs/case-studies/rq37_parts.csv (the cluster of each part) and data/cluster_names__archetype.json.
It writes docs/talks/character-types/data/hamlet_two_texts.csv and changes no other file.
Usage: python3 code/talk_character_types/hamlet_two_texts.py
"""
import csv, importlib.util, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'code'))
import config  # noqa: E402
from utils import apply_record_corrections  # noqa: E402

spec = importlib.util.spec_from_file_location('stage04', ROOT / 'code' / '04_cluster.py')
c4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c4)

OUT = ROOT / 'docs' / 'talks' / 'character-types' / 'data' / 'hamlet_two_texts.csv'
F_TCP, Q_TCP = 'A11954.32', 'A11959'

t = pd.read_csv(ROOT / 'data' / 'character_documents.csv.gz', low_memory=False,
                usecols=['character_id', 'TCP', 'n_words', 'display_name', 'title', 'year', 'date_first_performance'])
apply_record_corrections(t, config.DATA_DIR / 'catalogue_record_corrections.json')
emb = np.load(ROOT / 'data' / 'embeddings.npy').astype(np.float32)
raw = c4.l2(emb)
adj = c4.l2(c4.deflate_length(c4.loo_play_centering(raw, t.TCP.values),
                              np.log10(t.n_words.clip(lower=1)).values, config.LENGTH_DEFLATE_ROUNDS))
SP = {'play-adjusted': adj, 'unadjusted': raw}
cl = pd.read_csv(ROOT / 'docs' / 'case-studies' / 'rq37_parts.csv', usecols=['character_id', 'cluster']).set_index('character_id').cluster
t['cluster'] = t.character_id.map(cl).fillna(-1).astype(int)


def year(s):
    v = pd.to_numeric(s, errors='coerce'); need = v.isna() & s.notna()
    v[need] = pd.to_numeric(s[need].astype(str).str.extract(r'(\d{4})')[0], errors='coerce'); return v


perf = year(t.date_first_performance); perf = perf.where((perf >= 1400) & (perf <= 1700))
t['yg'] = perf.fillna(year(t.year))
for w in json.load(open(ROOT / 'data' / 'canonical_editions.json'))['works'].values():
    if w.get('year'):
        t.loc[(t.TCP == w['keep']) & t.yg.isna(), 'yg'] = w['year']
names = {int(k): v['name'] for k, v in json.load(open(ROOT / 'data' / 'cluster_names__archetype.json'))['clusters'].items()}
ix = {c: i for i, c in enumerate(t.character_id)}
BOTH = (F_TCP, Q_TCP)


def pool(i, before, excl=BOTH):
    p = (t.cluster.values >= 0) & t.yg.notna().values & (t.TCP.values != t.TCP[i]) & (t.yg.values < before)
    for x in excl:
        p &= t.TCP.values != x
    return p


def rank(later, earlier, space, before=None, excl=BOTH):
    i, j = ix[later], ix[earlier]; M = SP[space]
    p = pool(i, t.yg[i] if before is None else before, excl)
    return int((M[p] @ M[i] > M[j] @ M[i]).sum()) + 1, int(p.sum())


rows = []
def put(test, later, earlier, space, r, n, note=''):
    rows.append(dict(test=test, later=later, earlier=earlier, measure=space, rank=r, of=n, note=note))

H = 'A04942::HIERONIMO'
# 1. Hieronimo among the earlier characters of each part of the two texts (both dated 1601, as the site dates the play)
pairs = [('HAMLET', 'HAMLET'), ('LAERTES', 'LEARTES'), ('GHOST', 'GHOST'), ('GERTRUDE', 'GERTRED'), ('CLAUDIUS', 'CLAUDIUS'),
         ('HORATIO', 'HORATIO'), ('POLONIUS', 'CORAMBIS'), ('OPHELIA', 'OFELIA')]
for f, q in pairs:
    for s in SP:
        put('Hieronimo for the parts of the Folio text', f'{F_TCP}::{f}', H, s, *rank(f'{F_TCP}::{f}', H, s, 1601))
        put('Hieronimo for the parts of the quarto of 1603', f'{Q_TCP}::{q}', H, s, *rank(f'{Q_TCP}::{q}', H, s, 1601))
# 2. the same for the two Hamlets if the part is dated 1589
for c in (f'{F_TCP}::HAMLET', f'{Q_TCP}::HAMLET'):
    for s in SP:
        put('Hieronimo for Hamlet, among characters earlier than 1589', c, H, s, *rank(c, H, s, 1589))
# 3. later revengers and satirists: where Hieronimo and the Folio Hamlet stand among their earlier characters
later = ['A12017::TITUS', 'A07064::ANTONIO', 'A18596::HOFFMAN', 'A13843::VINDICE', 'A18421::CLERMONT', 'A11954.34::IAGO',
         'A11954.25::THERSITES', 'A11954.29::APEMANTUS', 'A07074::MALEVOLE', 'A14875::FLAMINEO', 'A14872::BOSOLA']
for c in later:
    for s in SP:
        put('Hieronimo and Hamlet for later parts', c, H, s, *rank(c, H, s, excl=(Q_TCP,)))
        if t.yg[ix[c]] > 1601:
            put('Hieronimo and Hamlet for later parts', c, f'{F_TCP}::HAMLET', s, *rank(c, f'{F_TCP}::HAMLET', s, excl=(Q_TCP,)))
# 4. which groups the quarto's Hamlet is nearer to than the Folio's (mean difference in likeness to the members of a group)
def group_shift(f, q, space='play-adjusted'):
    i, j = ix[f], ix[q]; M = SP[space]
    p = pool(i, 1601, excl=(t.TCP[i], t.TCP[j])); d = M[p] @ M[j] - M[p] @ M[i]; c = t.cluster.values[p]
    return {k: float(d[c == k].mean()) for k in range(25)}

shift = group_shift(f'{F_TCP}::HAMLET', f'{Q_TCP}::HAMLET')
order = sorted(shift, key=lambda k: -shift[k])
for pos, k in enumerate(order, 1):
    rows.append(dict(test='Groups the quarto Hamlet is nearer to than the Folio Hamlet', later=f'{Q_TCP}::HAMLET', earlier=names[k],
                     measure='play-adjusted', rank=pos, of=25, note=f'mean difference {100 * shift[k]:+.1f}'))
# 5. the same for the largest part with a counterpart in four other short early texts that have a Folio text
controls = [('Romeo', 'A11954.28::ROMEO', 'A12010::ROMEO'), ('Juliet', 'A11954.28::JULIET', 'A12010::JULIET'),
            ('Falstaff, Merry Wives', 'A11954.3::FALSTAFF', 'A11983::FALSTAFF'), ('Warwick, 3 Henry VI', 'A11954.22::WARWICK', 'A10726::WARWICK')]
for label, f, q in [('Hamlet', f'{F_TCP}::HAMLET', f'{Q_TCP}::HAMLET')] + controls:
    sh = group_shift(f, q); od = sorted(sh, key=lambda k: -sh[k])
    for k in (10, 22):
        rows.append(dict(test='Short early text against Folio text: shift toward a group', later=q, earlier=names[k], measure='play-adjusted',
                         rank=od.index(k) + 1, of=25, note=f'{label}: mean difference {100 * sh[k]:+.1f}'))
# 6. likeness of each quarto part to its Folio counterpart
for f, q in pairs:
    rows.append(dict(test='Likeness of the quarto part to the Folio part (cosine)', later=f'{Q_TCP}::{q}', earlier=f'{F_TCP}::{f}', measure='play-adjusted',
                     rank='', of='', note=f'{float(adj[ix[f"{F_TCP}::{f}"]] @ adj[ix[f"{Q_TCP}::{q}"]]):.2f}'))

# 7. can the vectors date a play? The median year of the ten plays most like it (whole plays, unadjusted)
def play_vec(tc):
    m = t.TCP.values == tc; w = t.n_words.values[m].astype(float); v = (raw[m] * w[:, None]).sum(0); return v / np.linalg.norm(v)

plays = t[t.cluster >= 0].groupby('TCP').yg.first().dropna()
P = np.vstack([play_vec(tc) for tc in plays.index]); yrs = plays.values
def date_of(v, skip):
    s = P @ v; s[skip] = -9; return float(np.median(yrs[np.argsort(-s)[:10]]))

err = np.array([date_of(P[i], np.arange(len(yrs)) == i) - yrs[i] for i in range(len(yrs))])
m = (yrs >= 1580) & (yrs <= 1615)
rows.append(dict(test='Date from the ten most similar plays', later='plays of known date, 1580 to 1615', earlier='', measure='unadjusted', rank='', of=int(m.sum()),
                 note=f'median error {np.median(np.abs(err[m])):.1f} years'))
for tc, label in ((F_TCP, 'Folio text'), (Q_TCP, 'quarto of 1603')):
    rows.append(dict(test='Date from the ten most similar plays', later=f'Hamlet, {label}', earlier='', measure='unadjusted', rank='', of='',
                     note=f'median year {date_of(play_vec(tc), np.isin(plays.index, BOTH)):.0f}'))

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['test', 'later', 'earlier', 'measure', 'rank', 'of', 'note']); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['test'][:44]:44s} {r['later']:24s} {r['earlier'][:34]:34s} {r['measure']:13s} {r['rank']!s:>5} {r['of']!s:>5} {r['note']}")
