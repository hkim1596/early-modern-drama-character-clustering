// Screenshots of the site for the talk "The Distribution and Genealogy of Character Types".
// Run a local server on docs/ first:  python3 -m http.server 8765 --directory docs
// Then: node code/talk_character_types/capture_site.js
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', '..', 'docs', 'talks', 'character-types', 'assets');
const BASE = process.env.SITE_BASE || 'http://localhost:8765/';

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1360, height: 765 }, deviceScaleFactor: 1.5, colorScheme: 'light' });
  const page = await ctx.newPage();
  // The Map loads Plotly from a CDN. Where the CDN cannot be reached, set PLOTLY_JS to a local copy of plotly.min.js.
  if (process.env.PLOTLY_JS) await page.route('**/cdn.plot.ly/**', r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: 'application/javascript' }));
  const shot = async (name, opts = {}) => { await page.screenshot({ path: path.join(OUT, name), ...opts }); console.log('saved', name); };
  const go = async (p) => { await page.goto(BASE + p, { waitUntil: 'load' }); await page.waitForTimeout(400); };
  const el = async (name, locator) => { await locator.scrollIntoViewIfNeeded(); await locator.screenshot({ path: path.join(OUT, name) }); console.log('saved', name); };

  await go('index.html'); await shot('site-home.png');
  await go('cluster_evidence.html'); await shot('site-clusters.png');
  await go('case-studies/index.html'); await shot('site-case-studies.png');
  await go('characters/A07859_MOUSE.html'); await shot('site-mouse.png');
  await go('characters/A11966_FALSTAFF.html'); await shot('site-falstaff.png');
  await go('cluster_00.html'); await shot('site-cluster-clowns.png');
  await go('cluster_11.html'); await shot('site-cluster-railers.png');

  // Hamlet: find the page by title
  const fs = require('fs');
  const chars = fs.readdirSync(path.join(__dirname, '..', '..', 'docs', 'characters')).filter(f => /_HAMLET\.html$/.test(f));
  for (const f of chars) {
    const t = fs.readFileSync(path.join(__dirname, '..', '..', 'docs', 'characters', f), 'utf8');
    if (/Hamlet, Prince of Denmark/.test(t) && /Cluster 11/.test(t)) { await go('characters/' + f); await shot('site-hamlet.png'); break; }
  }

  // Case-study figures
  await go('case-studies/rq06-landmark-origins.html');
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  const figs6 = page.locator('.fig');
  await el('fig-shylock-rank-a.png', figs6.nth(0));
  await el('fig-shylock-rank-b.png', figs6.nth(1));
  await el('fig-hamlet-rank-a.png', figs6.nth(4));
  await el('fig-hamlet-rank-b.png', figs6.nth(5));
  await el('fig-lineage.png', figs6.nth(8));
  const tables = page.locator('table', { hasText: 'Nearest earlier, play-adjusted' });
  const n = await tables.count(); console.log('tables', n);
  for (let i = 0; i < n; i++) {
    const txt = await tables.nth(i).evaluate(e => e.textContent);
    if (/gerontus/i.test(txt) && /hackneyman/i.test(txt)) await el('tab-shylock-nearest.png', tables.nth(i));
    if (/planet/i.test(txt) && /will summers/i.test(txt)) await el('tab-hamlet-nearest.png', tables.nth(i));
  }
  await go('case-studies/rq39-period-role-labels.html'); await el('fig-clowns.png', page.locator('.fig').nth(0));
  await go('case-studies/rq12-birthdates-and-extinctions.html');
  await el('fig-period-share.png', page.locator('.fig').nth(0)); await el('fig-period-diversity.png', page.locator('.fig').nth(1));
  await go('case-studies/rq28-service-and-genre.html'); await el('fig-servants.png', page.locator('.fig').nth(1));
  await go('case-studies/rq29-disguised-heroines.html'); await el('fig-heroines.png', page.locator('.fig').nth(1));
  await go('case-studies/rq06-landmark-origins.html');
  await page.locator('.route').first().scrollIntoViewIfNeeded(); await shot('site-case-route.png');

  // The Map (Plotly)
  await page.setViewportSize({ width: 1360, height: 900 });
  await go('interactive_clusters__archetype.html');
  await page.waitForFunction(() => window.Plotly && document.querySelector('.plotly-graph-div') && document.querySelector('.plotly-graph-div').data);
  await page.waitForTimeout(1500);
  const gd = page.locator('.plotly-graph-div');
  await gd.scrollIntoViewIfNeeded();
  await el('map-all.png', gd);
  // one decade
  await page.evaluate(() => {
    const g = document.querySelector('.plotly-graph-div');
    for (const m of g.layout.updatemenus) for (const b of m.buttons) if (/^Decade: 1590s/.test(b.label)) Plotly.restyle(g, b.args[0], b.args[1]);
  });
  await page.waitForTimeout(1200); await el('map-1590s.png', gd);
  // reset, then hover Mouse
  await page.evaluate(() => {
    const g = document.querySelector('.plotly-graph-div');
    const b = g.layout.updatemenus[0].buttons[0]; Plotly.restyle(g, b.args[0], b.args[1]);
  });
  await page.waitForTimeout(800);
  const hit = await page.evaluate(() => {
    const g = document.querySelector('.plotly-graph-div');
    for (let c = 0; c < g.data.length; c++) {
      const d = g.data[c]; const pools = [d.text, d.hovertext, d.customdata];
      for (const pool of pools) { if (!pool) continue;
        for (let i = 0; i < pool.length; i++) { const s = JSON.stringify(pool[i]); if (/MOUSE/i.test(s) && /Mucedorus/i.test(s)) return { c, i, s: s.slice(0, 200) }; } }
    }
    return null;
  });
  console.log('mouse point', JSON.stringify(hit));
  if (hit) {
    const pt = await page.evaluate((h) => {
      const g = document.querySelector('.plotly-graph-div'); const d = g._fullData[h.c]; const fl = g._fullLayout; const r = g.getBoundingClientRect();
      return { x: r.left + fl.xaxis._offset + fl.xaxis.l2p(d.x[h.i]), y: r.top + fl.yaxis._offset + fl.yaxis.l2p(d.y[h.i]) };
    }, hit);
    await page.mouse.move(pt.x - 30, pt.y - 30); await page.mouse.move(pt.x, pt.y, { steps: 8 });
    await page.waitForTimeout(1000); await page.screenshot({ path: path.join(OUT, 'map-hover-mouse.png'), clip: await gd.boundingBox() }); console.log('saved map-hover-mouse.png');
    await page.mouse.move(5, 5);
  }
  // one group alone (the trace that holds Mouse)
  if (hit) {
    await page.evaluate((h) => { const g = document.querySelector('.plotly-graph-div'); Plotly.restyle(g, { visible: g.data.map((d, i) => i === h.c ? true : 'legendonly') }); }, hit);
    await page.waitForTimeout(1200); await el('map-clowns.png', gd);
  }
  await browser.close();
})();
