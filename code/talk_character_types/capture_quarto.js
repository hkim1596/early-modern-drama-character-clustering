// Pictures of the 1603 quarto of Hamlet as it stands on the site, for the talk.
// With a local server on docs/ (port 8765) and PLOTLY_JS set to a local plotly.min.js:
//   node code/talk_character_types/capture_quarto.js
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', '..', 'docs', 'talks', 'character-types', 'assets');
const BASE = process.env.SITE_BASE || 'http://localhost:8765/';
// positions from data/hamlet_quarto_placement.csv
const LABELS = [
  { text: 'Hamlet', x: 1.8774, y: 4.3224, ax: 60, ay: 50 }, { text: 'Ghost', x: -0.2689, y: 8.6171, ax: 60, ay: -20 },
  { text: 'Leartes', x: -2.6563, y: 5.6353, ax: -70, ay: -10 }, { text: 'Gertred', x: -2.1309, y: 4.4925, ax: -70, ay: 40 },
  { text: 'Ofelia', x: -2.2353, y: 6.3919, ax: -60, ay: -45 }, { text: 'Gravedigger', x: 2.3175, y: 4.7061, ax: 80, ay: -30 },
  { text: 'Corambis', x: -0.6787, y: 4.6135, ax: -10, ay: 60 } ];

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
  await p2.evaluate(async (labels) => {
    const g = document.querySelector('.plotly-graph-div');
    g.parentElement.style.height = '460px'; g.parentElement.style.width = '620px';
    const op = g.data.map(t => t.meta === 'q1603' ? 1 : 0.16);
    await Plotly.restyle(g, { 'marker.opacity': op });
    const qi = g.data.findIndex(t => t.meta === 'q1603');
    await Plotly.restyle(g, { 'marker.size': 13 }, [qi]);
    await Plotly.relayout(g, { updatemenus: [], showlegend: false, height: 460, width: 620, margin: { l: 6, r: 6, t: 6, b: 6 },
      annotations: labels.map(l => ({ x: l.x, y: l.y, text: l.text, ax: l.ax, ay: l.ay, showarrow: true, arrowcolor: '#ab4960', arrowwidth: 2, arrowhead: 0, standoff: 8,
        font: { size: 17, color: '#163b43', family: 'Georgia, serif' }, bgcolor: 'rgba(255,254,250,.92)', bordercolor: '#ab4960', borderwidth: 1.5, borderpad: 5 })) });
  }, LABELS);
  await p2.waitForTimeout(1200);
  await p2.locator('.plotly-graph-div').screenshot({ path: path.join(OUT, 'map-quarto.png') }); console.log('saved map-quarto.png');
  await browser.close();
})();
