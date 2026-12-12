"""Positions of named characters on the Map, for the labelled Map pictures of the talk.

Reads the published Map (docs/interactive_clusters__archetype.html) and the table of parts
(docs/case-studies/rq37_parts.csv), and writes /tmp/map_labels.json, which
capture_map_labels.js reads. A Map trace holds the members of one group in the order of the
table, so a part's place is found by its row among the parts of its group.
"""
import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
html = (ROOT / 'docs/interactive_clusters__archetype.html').read_text(encoding='utf-8')
j = html.find('[', html.find('Plotly.newPlot('))
data, _ = json.JSONDecoder().raw_decode(html[j:])
parts = pd.read_csv(ROOT / 'docs/case-studies/rq37_parts.csv', usecols=['character_id', 'cluster'])


def xy(cid):
    k = int(parts.loc[parts.character_id == cid, 'cluster'].iloc[0])
    row = list(parts[parts.cluster == k].character_id).index(cid)
    tr = data[k]
    x = np.frombuffer(base64.b64decode(tr['x']['bdata']), dtype=tr['x']['dtype'])
    y = np.frombuffer(base64.b64decode(tr['y']['bdata']), dtype=tr['y']['dtype'])
    name = tr['hovertext'][row]
    assert cid.endswith('::NAN') or cid.split('::')[1].split()[0] in name.upper(), (cid, name)
    return float(x[row]), float(y[row]), k


def points(k):
    tr = data[k]
    return (np.frombuffer(base64.b64decode(tr['x']['bdata']), dtype=tr['x']['dtype']),
            np.frombuffer(base64.b64decode(tr['y']['bdata']), dtype=tr['y']['dtype']))


def window(groups):
    """The part of the Map that holds nearly all members of the groups, in the shape of the picture."""
    x = np.concatenate([points(k)[0] for k in groups]); y = np.concatenate([points(k)[1] for k in groups])
    x0, x1 = np.percentile(x, [2, 98]); y0, y1 = np.percentile(y, [2, 98])
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    h = max((y1 - y0) / 2, (x1 - x0) / 2 * 460 / 620) * 1.25
    return [float(cx - h * 620 / 460), float(cx + h * 620 / 460)], [float(cy - h), float(cy + h)]


# picture -> (groups shown in colour, [(character id, label, colour, ax, ay)])
PICS = {
    'map-shylock.png': ([], [('A68727::SHYLOCK', 'Shylock, 1596', '#163b43', 45, -40),
                             ('A15519::GERONTUS', 'Gerontus, 1581', '#ab4960', -52, -40),
                             ('A06991::BARABAS', 'Barabas, 1589', '#b47a2c', 52, 40)]),
    'map-hamlet.png': ([], [('A11954.32::HAMLET', 'Hamlet', '#163b43', -52, -36),
                            ('A04942::HIERONIMO', 'Hieronimo', '#ab4960', 52, -36),
                            ('A11954.25::THERSITES', 'Thersites', '#1e748d', 60, 24),
                            ('A11954.34::IAGO', 'Iago', '#1e748d', -52, -36),
                            ('A11954.29::APEMANTUS', 'Apemantus', '#1e748d', -70, 30),
                            ('A01353::NICHOL NEWFANGLE', 'Nichol Newfangle, a Vice', '#b47a2c', 10, 62)]),
    'map-falstaff.png': ([0], [('A11966::FALSTAFF', 'Falstaff', '#163b43', 68, 48),
                               ('A15517::SIMPLICITY', 'Simplicity', '#1e748d', -68, 48),
                               ('A11954.2::LANCE', 'Lance', '#1e748d', 60, -40),
                               ('A06185::ADAM', 'Adam', '#1e748d', -60, -40)]),
    'map-vice-clown.png': ([0, 11], []),
    'map-clown-group.png': ([0], []),
    'map-revengers.png': ([], [('A04942::HIERONIMO', 'Hieronimo', '#ab4960', 52, -30),
                               ('A11954.32::HAMLET', 'Hamlet', '#1e748d', -50, -40),
                               ('A07064::ANTONIO', 'Antonio', '#ab4960', -52, -30),
                               ('A18596::HOFFMAN', 'Hoffman', '#ab4960', -55, 30),
                               ('A13843::VINDICE', 'Vindice', '#1e748d', -60, 30),
                               ('A18421::CLERMONT', 'Clermont', '#1e748d', -62, -20),
                               ('A11954.34::IAGO', 'Iago', '#1e748d', -50, -36),
                               ('A11954.25::THERSITES', 'Thersites', '#1e748d', 58, 26)]),
    'map-heroines.png': ([], [('A11954.13::VIOLA', 'Viola', '#ab4960', -30, -55), ('A11954.10::ROSALIND', 'Rosalind', '#ab4960', 55, -36),
                              ('A68727::PORTIA', 'Portia', '#ab4960', -70, 8), ('A11954.2::JULIA', 'Julia', '#ab4960', 52, 36)]),
}
out = {}
for name, (groups, pts) in PICS.items():
    labs = []
    for cid, lab, col, ax, ay in pts:
        x, y, k = xy(cid)
        labs.append(dict(x=x, y=y, text=lab, color=col, ax=ax, ay=ay, group=k))
    rng = window(groups) if groups else None
    if name == 'map-vice-clown.png':
        labs.append(dict(x=rng[0][0] + .04 * (rng[0][1] - rng[0][0]), y=rng[1][1] - .08 * (rng[1][1] - rng[1][0]), text='Clowns, beggars and street sellers', color='#636efa', plain=True))
        labs.append(dict(x=rng[0][0] + .04 * (rng[0][1] - rng[0][0]), y=rng[1][1] - .18 * (rng[1][1] - rng[1][0]), text='Tosspots and tavern railers: most of the Vices', color='#b47a2c', plain=True))
    if name == 'map-clown-group.png':
        labs.append(dict(x=rng[0][0] + .04 * (rng[0][1] - rng[0][0]), y=rng[1][1] - .08 * (rng[1][1] - rng[1][0]), text='Clowns, beggars and street sellers: 317 parts', color='#636efa', plain=True))
    marks = []
    if name == 'map-heroines.png':
        h = pd.read_csv(ROOT / 'docs/case-studies/rq29_disguised_heroines.csv')
        named = {p[0] for p in pts}
        marks = [dict(x=xy(c)[0], y=xy(c)[1], color='#ab4960') for c in h.character_id if c not in named]
    out[name] = dict(groups=groups, labels=labs, marks=marks, range=rng, recolour={'11': '#b47a2c'} if 11 in groups else {})
Path('/tmp/map_labels.json').write_text(json.dumps(out))
for n, v in out.items():
    print(n, [(l['text'], round(l['x'], 1), round(l['y'], 1)) for l in v['labels']])
