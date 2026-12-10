// Pictures of the four main pages for the cards on the landing page (docs/index.html).
// Each picture is a part of the page as it is shown at this moment: 480 by 270 CSS
// pixels of the page, enlarged to 760 by 428 so that it stays legible on a small card.
// Take them again when the look of those pages changes.
//
// Run a local server on docs/ first:  python3 -m http.server 8765 --directory docs
// Then: node code/capture_home_pictures.js
// The Map loads Plotly from a CDN. Where the CDN cannot be reached, set PLOTLY_JS to a
// local copy of plotly.min.js.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const OUT = path.join(__dirname, '..', 'docs', 'assets');
const BASE = process.env.SITE_BASE || 'http://localhost:8765/';
const W = 480, H = 270.4, SCALE = 760 / W;

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const open = async (width, height, scale = SCALE) => {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale, colorScheme: 'light' });
    const page = await ctx.newPage();
    if (process.env.PLOTLY_JS) await page.route('**/cdn.plot.ly/**', r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: 'application/javascript' }));
    return page;
  };
  const save = async (page, key, clip) => {
    await page.screenshot({ path: path.join(OUT, `home-${key}.jpg`), type: 'jpeg', quality: 84, clip });
    console.log('saved', `home-${key}.jpg`);
  };

  // Text pages, at the width of a phone: put the element named by the selector `above`
  // pixels under the top menu and take the page from there.
  const page = await open(W, 700);
  const fromElement = async (key, url, selector, above = 12) => {
    await page.goto(BASE + url, { waitUntil: 'load' });
    const top = await page.evaluate(([s, a]) => {
      const e = document.querySelector(s);
      const mast = document.querySelector('.masthead').getBoundingClientRect().height;
      window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - mast - a);
      return mast;
    }, [selector, above]);
    await page.waitForTimeout(300);
    await save(page, key, { x: 0, y: top, width: W, height: H });
  };
  await fromElement('clusters', 'cluster_evidence.html', 'h2.fam');
  await fromElement('case-studies', 'case-studies/rq06-landmark-origins.html', 'h3:has(+ .fig-pair)');
  await fromElement('methods', 'methods.html', 'h1');

  // The Map: the cloud of points across the whole width of the plotting area, without the
  // menus and the legend. The page is opened once to measure that area, then again at the
  // scale that makes it 760 pixels wide.
  const plotArea = async (width, scale) => {
    const map = await open(width, 1100, scale);
    await map.goto(BASE + 'interactive_clusters__archetype.html', { waitUntil: 'load' });
    await map.waitForFunction(() => window.Plotly && document.querySelector('.plotly-graph-div') && document.querySelector('.plotly-graph-div').data);
    await map.waitForTimeout(1500);
    const r = await map.evaluate(() => {
      const g = document.querySelector('.plotly-graph-div');
      g.scrollIntoView({ block: 'start' });
      const a = g.querySelector('.nsewdrag').getBoundingClientRect();   // the plotting area
      return { x: a.x, y: a.y, width: a.width, height: a.height };
    });
    return [map, r];
  };
  const [, measured] = await plotArea(1200, 1);
  const [map, plot] = await plotArea(1200, 760 / measured.width);
  const h = plot.width * 428 / 760;
  await save(map, 'map', { x: plot.x, y: plot.y + (plot.height - h) / 2, width: plot.width, height: h });
  await browser.close();
})();
