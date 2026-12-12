// Pictures of the Map with named characters marked, for the talk.
// First: python3 code/talk_character_types/map_labels.py   (writes /tmp/map_labels.json)
// Then, with a local server on docs/ (port 8765) and PLOTLY_JS set to a local plotly.min.js:
//   node code/talk_character_types/capture_map_labels.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const OUT = path.join(__dirname, '..', '..', 'docs', 'talks', 'character-types', 'assets');
const BASE = process.env.SITE_BASE || 'http://localhost:8765/';
const PICS = JSON.parse(fs.readFileSync('/tmp/map_labels.json', 'utf8'));

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 1100, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' })).newPage();
  if (process.env.PLOTLY_JS) await page.route('**/cdn.plot.ly/**', r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: 'application/javascript' }));
  for (const [name, pic] of Object.entries(PICS)) {
    await page.goto(BASE + 'interactive_clusters__archetype.html', { waitUntil: 'load' });
    await page.waitForFunction(() => window.Plotly && document.querySelector('.plotly-graph-div') && document.querySelector('.plotly-graph-div').data);
    await page.waitForTimeout(1200);
    await page.evaluate(async (pic) => {
      const g = document.querySelector('.plotly-graph-div');
      g.parentElement.style.height = '460px'; g.parentElement.style.width = '620px';
      const n = g.data.length;
      const op = [], vis = [];
      for (let i = 0; i < n; i++) { const on = pic.groups.includes(i); op.push(pic.groups.length ? (on ? 0.85 : 0.12) : 0.3); vis.push(i < 25); }
      await Plotly.restyle(g, { 'marker.opacity': op, visible: vis });
      for (const [k, c] of Object.entries(pic.recolour || {})) await Plotly.restyle(g, { 'marker.color': c }, [Number(k)]);
      const dots = pic.labels.filter(l => !l.plain);
      if (dots.length) await Plotly.addTraces(g, { type: 'scatter', mode: 'markers', x: dots.map(l => l.x), y: dots.map(l => l.y), hoverinfo: 'skip', showlegend: false,
        marker: { size: 15, color: dots.map(l => l.color), line: { color: '#fff', width: 2.5 } } });
      if ((pic.marks || []).length) await Plotly.addTraces(g, { type: 'scatter', mode: 'markers', x: pic.marks.map(m => m.x), y: pic.marks.map(m => m.y), hoverinfo: 'skip', showlegend: false,
        marker: { size: 12, color: pic.marks.map(m => m.color), line: { color: '#fff', width: 2 } } });
      const xs = pic.labels.map(l => l.x), ys = pic.labels.map(l => l.y);
      const lay = { updatemenus: [], showlegend: false, height: 460, width: 620, margin: { l: 6, r: 6, t: 6, b: 6 },
        annotations: pic.labels.map(l => l.plain ? { x: l.x, y: l.y, xanchor: 'left', text: '● ' + l.text, showarrow: false, font: { size: 17, color: l.color, family: 'Georgia, serif' }, bgcolor: 'rgba(255,254,250,.92)', borderpad: 4 } : ({ x: l.x, y: l.y, text: l.text, ax: l.ax, ay: l.ay, showarrow: true, arrowcolor: l.color, arrowwidth: 2, arrowhead: 0, standoff: 10,
          font: { size: 17, color: '#163b43', family: 'Georgia, serif' }, bgcolor: 'rgba(255,254,250,.92)', bordercolor: l.color, borderwidth: 1.5, borderpad: 5 })) };
      if (pic.range) { lay['xaxis.range'] = pic.range[0]; lay['yaxis.range'] = pic.range[1]; }
      await Plotly.relayout(g, lay);
    }, pic);
    await page.waitForTimeout(1200);
    await page.locator('.plotly-graph-div').screenshot({ path: path.join(OUT, name) });
    console.log('saved', name);
  }
  await browser.close();
})();
