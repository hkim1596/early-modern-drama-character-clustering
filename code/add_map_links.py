"""Make a double click on a point of the published Map open that character's page.

The Map page is written by stage 06, which needs a data table that is not in the
repository. This script changes the published page instead: it gives every point the
file name of its character page (Plotly `customdata`) and adds a short script that
opens the page on a double click. It can be run again at any time; run it after
stage 06/07 or code/add_hamlet_quarto.py if those rewrite the Map without the links.

    python code/add_map_links.py
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
spec = importlib.util.spec_from_file_location("aq", ROOT / "code/add_hamlet_quarto.py")
aq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aq)

TAG = "maplinks"
HINT = " Double-click a point to open that character's page."
SCRIPT = r"""
<!--maplinks--><script>
/* A double click on a point opens the character's page. Inside the presentation
   the page opens in the presentation's own window; elsewhere it opens in a new tab. */
(function () {
  var gd = document.querySelector('.plotly-graph-div');
  var last = null;
  function open(page, label) {
    var url = new URL('characters/' + page, location.href).href;
    try {
      if (window.parent !== window && typeof window.parent.openSitePage === 'function') {
        window.parent.openSitePage(url, label); return;
      }
    } catch (e) { /* the page that holds this one is on another site */ }
    if (!window.open(url, '_blank')) location.href = url;
  }
  function ready() {
    if (!(gd && gd.on && gd._fullLayout)) { setTimeout(ready, 50); return; }
    gd.on('plotly_click', function (ev) {
      var p = ev && ev.points && ev.points[0];
      if (!p || !p.customdata) { last = null; return; }
      var m = /Character: ([^<]+)/.exec(p.hovertext || (p.data.hovertext || [])[p.pointNumber] || '');
      last = { page: p.customdata, label: m ? m[1] : 'Character', at: Date.now(),
               x: gd._fullLayout.xaxis.range.slice(), y: gd._fullLayout.yaxis.range.slice() };
    });
    gd.on('plotly_doubleclick', function () {
      if (!last || Date.now() - last.at > 700) return;
      var hit = last; last = null;
      /* a double click also resets the zoom: put the view back as it was */
      setTimeout(function () { Plotly.relayout(gd, { 'xaxis.range': hit.x, 'yaxis.range': hit.y }); }, 0);
      open(hit.page, hit.label);
    });
  }
  ready();
})();
</script><!--/maplinks-->
"""


def main() -> None:
    p = DOCS / "interactive_clusters__archetype.html"
    html = p.read_text(encoding="utf-8")
    html = re.sub(rf"\n?<!--{TAG}-->.*?<!--/{TAG}-->\n?", "\n", html, flags=re.S).replace(HINT, "")
    data, start, end = aq.map_data(html)

    t = pd.read_csv(ROOT / "data/character_documents.csv.gz",
                    usecols=["character_id", "display_name", "normalized_name"])
    cl = pd.read_csv(DOCS / "case-studies/rq37_parts.csv",
                     usecols=["character_id", "cluster"]).set_index("character_id").cluster
    t["cluster"] = t.character_id.map(cl).fillna(-1).astype(int)
    n = checked = 0
    for k in sorted(c for c in t.cluster.unique() if c >= 0):
        tr = data[k]
        assert tr["name"].startswith(f"{k}:"), tr["name"]
        rows = t[t.cluster.values == k]
        assert len(rows) == len(tr["hovertext"]), (k, len(rows), len(tr["hovertext"]))
        pages = [aq.page_name(c) for c in rows.character_id]
        for page, hover, r in zip(pages, tr["hovertext"], rows.itertuples()):
            assert (DOCS / "characters" / page).exists(), page
            name = r.display_name if isinstance(r.display_name, str) and r.display_name else r.normalized_name
            # stage 06 leaves a name out of the hover text when it reads as "nan" (four parts called Nan)
            checked += (f"Character: {name}<br>" in hover + "<br>") or name.lower() in ("nan", "none", "unknown")
        tr["customdata"] = pages
        n += len(pages)
    assert checked == n, f"{n - checked} of {n} points do not match the character named in their hover text"

    q = pd.read_csv(ROOT / "data/hamlet_quarto_placement.csv")
    for tr in data:
        if tr.get("meta") == aq.MARK:
            assert len(tr["x"]) == len(q) and np.allclose(tr["x"], q.x) and np.allclose(tr["y"], q.y)
            tr["customdata"] = [aq.page_name(c) for c in q.character_id]
            for page in tr["customdata"]:
                assert (DOCS / "characters" / page).exists(), page
            n += len(q)

    html = html[:start] + aq.js(data) + html[end:]
    anchor = "double-click to show it alone."
    assert html.count(anchor) == 1
    html = html.replace(anchor, anchor + HINT)
    foot = '<footer class="site-footer">'
    assert html.count(foot) == 1
    html = html.replace(foot, SCRIPT.strip() + "\n\n" + foot)
    p.write_text(html, encoding="utf-8")
    print(f"{n} points now open their character page on a double click")


if __name__ == "__main__":
    main()
