// Pictures of the 1603 quarto of Hamlet as it stands on the site, for the talk.
// With a local server on docs/ (port 8765) and PLOTLY_JS set to a local plotly.min.js:
//   node code/talk_character_types/capture_quarto.js
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', '..', 'docs', 'talks', 'character-types', 'assets');
const BASE = process.env.SITE_BASE || 'http://localhost:8765/';
// Both texts of Hamlet on the Map: positions from hamlet_map_pairs.py
const PAIRS = require(path.join(__dirname, '..', '..', 'docs', 'talks', 'character-types', 'data', 'hamlet_map_pairs.json'));
// labels: [quarto part, text, arrow dx, arrow dy, which end ('q' or 'f')]
const LABELS = [
  ['HAMLET', 'Hamlet', 30, 55, 'q'], ['GHOST', 'Ghost', 75, -30, 'q'], ['OFELIA', 'Ofelia, Ophelia', -40, -45, 'q'],
  ['GERTRED', 'Gertred', -40, 55, 'q'], ['GERTRED', 'Gertrude', -45, 40, 'f'], ['CORAMBIS', 'Corambis, Polonius', 80, 80, 'q'],
  ['GRAVEDIGGER', 'Gravedigger', 40, -45, 'q'], ['LEARTES', 'Leartes', -55, -5, 'q'], ['LEARTES', 'Laertes', -85, -10, 'f'],
  ['HORATIO', 'Horatio (1603)', 75, -30, 'q'], ['HORATIO', 'Horatio (Folio)', -30, 72, 'f'] ];

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1360, height: 765 }, deviceScaleFactor: 1.5, colorScheme: 'light' });
  const page = await ctx.newPage();
  if (process.env.PLOTLY_JS) await page.route('**/cdn.plot.ly/**', r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: 'application/javascript' }));
  await page.goto(BASE + 'characters/A11959_HAMLET.html', { waitUntil: 'load' }); await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(OUT, 'site-q1-hamlet.png') }); console.log('saved site-q1-hamlet.png');
  await page.goto(BASE + 'case-studies/rq06-landmark-origins.html', { waitUntil: 'load' });
  await page.evaluate(() => { document.querySelectorAll('details').forEach(d => d.open = true); document.getElementById('quarto-1603').scrollIntoView(); });
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(OUT, 'site-rq06-quarto.png') }); console.log('saved site-rq06-quarto.png');

  const p2 = await (await browser.newContext({ viewport: { width: 1100, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' })).newPage();
  if (process.env.PLOTLY_JS) await p2.route('**/cdn.plot.ly/**', r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: 'application/javascript' }));
  await p2.goto(BASE + 'interactive_clusters__archetype.html', { waitUntil: 'load' });
  await p2.waitForFunction(() => window.Plotly && document.querySelector('.plotly-graph-div') && document.querySelector('.plotly-graph-div').data);
  await p2.waitForTimeout(1200);
  await p2.evaluate(async ({ pairs, labels }) => {
    const g = document.querySelector('.plotly-graph-div');
    const W = 760, H = 520, RED = '#c0392b', BLUE = '#1e5fa8';
    g.parentElement.style.height = H + 'px'; g.parentElement.style.width = W + 'px';
    const qi = g.data.findIndex(t => t.meta === 'q1603');
    await Plotly.restyle(g, { 'marker.opacity': 0.13 });
    await Plotly.restyle(g, { visible: false }, [qi]);
    const pr = pairs.filter(p => p.folio), lx = [], ly = [];
    pr.forEach(p => { lx.push(p.qx, p.fx, null); ly.push(p.qy, p.fy, null); });
    await Plotly.addTraces(g, [
      { type: 'scattergl', mode: 'lines', x: lx, y: ly, line: { color: '#222', width: 2 }, hoverinfo: 'skip' },
      { type: 'scattergl', mode: 'markers', x: pr.map(p => p.fx), y: pr.map(p => p.fy), hoverinfo: 'skip',
        marker: { symbol: 'circle', size: 19, color: 'rgba(255,255,255,.85)', line: { color: BLUE, width: 3.5 } } },
      { type: 'scattergl', mode: 'markers', x: pairs.map(p => p.qx), y: pairs.map(p => p.qy), hoverinfo: 'skip',
        marker: { symbol: 'diamond', size: 11, color: RED, line: { color: '#fff', width: 1 } } } ]);
    const by = Object.fromEntries(pairs.map(p => [p.quarto, p]));
    const ann = labels.map(([k, text, ax, ay, end]) => ({ x: end === 'f' ? by[k].fx : by[k].qx, y: end === 'f' ? by[k].fy : by[k].qy, text, ax, ay,
      showarrow: true, arrowcolor: end === 'f' ? BLUE : RED, arrowwidth: 1.5, arrowhead: 0, standoff: 11,
      font: { size: 18, color: '#163b43', family: 'Georgia, serif' }, bgcolor: 'rgba(255,254,250,.94)', bordercolor: end === 'f' ? BLUE : RED, borderwidth: 1.5, borderpad: 4 }));
    const key = (y, text, color) => ({ xref: 'paper', yref: 'paper', x: 0.01, y, xanchor: 'left', yanchor: 'top', showarrow: false, text, align: 'left',
      font: { size: 18, color, family: 'Georgia, serif' }, bgcolor: 'rgba(255,254,250,.94)', borderpad: 3 });
    ann.push(key(0.995, '<b>◆ quarto of 1603</b>', RED), key(0.925, '<b>◯ Folio of 1623</b>', BLUE), key(0.855, '— the same part', '#222'));
    await Plotly.relayout(g, { updatemenus: [], showlegend: false, height: H, width: W, margin: { l: 6, r: 6, t: 6, b: 6 }, annotations: ann });
  }, { pairs: PAIRS, labels: LABELS });
  await p2.waitForTimeout(1200);
  await p2.locator('.plotly-graph-div').screenshot({ path: path.join(OUT, 'map-quarto.png') }); console.log('saved map-quarto.png');
  await browser.close();
})();
