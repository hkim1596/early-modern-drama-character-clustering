"""Map positions of the parts of the 1603 quarto of Hamlet and of the Folio parts
that answer to them, for the picture on the talk's slide about the quarto.

The quarto's positions come from data/hamlet_quarto_placement.csv. The Folio parts'
positions are read from the published Map, as code/add_hamlet_quarto.py reads them.
Output: docs/talks/character-types/data/hamlet_map_pairs.json

    python code/talk_character_types/hamlet_map_pairs.py
"""
import base64
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("aq", ROOT / "code/add_hamlet_quarto.py")
aq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aq)

t = pd.read_csv(ROOT / "data/character_documents.csv.gz", low_memory=False)
cl = pd.read_csv(ROOT / "docs/case-studies/rq37_parts.csv",
                 usecols=["character_id", "cluster"]).set_index("character_id").cluster
t["cluster"] = t.character_id.map(cl).fillna(-1).astype(int)
html = (ROOT / "docs/interactive_clusters__archetype.html").read_text(encoding="utf-8")
data, _, _ = aq.map_data(aq.strip_trace(html))
xy = {}
for k in sorted(c for c in t.cluster.unique() if c >= 0):
    tr = data[k]
    rows = np.where(t.cluster.values == k)[0]
    x = np.frombuffer(base64.b64decode(tr["x"]["bdata"]), dtype=tr["x"]["dtype"])
    y = np.frombuffer(base64.b64decode(tr["y"]["bdata"]), dtype=tr["y"]["dtype"])
    assert len(x) == len(rows), (k, len(x), len(rows))
    for r, a, b in zip(rows, x, y):
        xy[t.character_id[r]] = (float(a), float(b), int(k))

out = []
for _, r in pd.read_csv(ROOT / "data/hamlet_quarto_placement.csv").iterrows():
    row = dict(quarto=r.display_name, words=int(r.n_words), quarto_group=int(r.cluster),
               qx=float(r.x), qy=float(r.y), folio=None)
    f = r.folio_part
    if isinstance(f, str) and f in xy:
        fx, fy, fk = xy[f]
        row.update(folio=f.split("::")[1], folio_group=fk, fx=round(fx, 4), fy=round(fy, 4),
                   same_group=bool(fk == int(r.cluster)),
                   folio_among_five_nearest=f in str(r.nearest_members),
                   likeness=float(r.likeness_to_folio_part))
    out.append(row)
dest = ROOT / "docs/talks/character-types/data/hamlet_map_pairs.json"
dest.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
paired = [o for o in out if o["folio"]]
print(len(out), "quarto parts;", len(paired), "with a Folio part;",
      sum(o["same_group"] for o in paired), "in the same group;",
      sum(o["folio_among_five_nearest"] for o in paired), "placed with the Folio part among the five nearest")
for o in paired:
    print(f'{o["quarto"]:14}{o["folio"]:14}{o["quarto_group"]:3}{o["folio_group"]:3} {o["same_group"]!s:6}{o["folio_among_five_nearest"]!s:6}{o["likeness"]}')
