/* Presentation pages: one slide at a time with fuller information below it,
   a presenting view, pages of the site opened inside the presentation, and print. */
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var n = slides.length, cur = 0;
  var $ = function (id) { return document.getElementById(id); };
  var body = document.body, params = new URLSearchParams(location.search);
  var select = $('slide-select');

  /* The Map page of the site, shown inside a slide or the window: hide its heading so the plot fills the frame. */
  function trimMap(f) {
    f.addEventListener('load', function () {
      try {
        var d = f.contentDocument, w = f.contentWindow;
        var st = d.createElement('style');
        st.textContent = '.masthead,.crumbs,.mapwrap>h1,.mapwrap>.lede{display:none!important}.mapwrap{max-width:none!important;margin:0!important;padding:0 6px!important}.mapwrap>div{height:100vh!important}body{margin:0;overflow:hidden}';
        d.head.appendChild(st);
        var g = d.querySelector('.plotly-graph-div');
        var again = function () { if (w.Plotly && g) w.Plotly.Plots.resize(g); };
        again(); setTimeout(again, 600); setTimeout(again, 2500);
        w.addEventListener('resize', again);
      } catch (e) { /* another origin: leave the page as it is */ }
    });
  }
  function loadFrame(box) {
    if (box.classList.contains('loaded')) return;
    var f = document.createElement('iframe');
    f.title = 'The interactive Map of the site'; trimMap(f); f.src = box.getAttribute('data-src');
    box.appendChild(f); box.classList.add('loaded');
  }
  function fit() {
    if (!body.classList.contains('present')) return;
    var z = Math.min(window.innerWidth / 1300, (window.innerHeight - 60) / 712);
    document.documentElement.style.setProperty('--zoom', z.toFixed(4));
  }
  /* Enlarge the content of a slide until it fills the height left under the title. */
  function grow(s) {
    var fb = s.querySelector('.fitbox'); if (!fb || s.querySelector('.liveframe')) return;
    var v = fb.parentNode, st = s.querySelector('.stage');
    fb.style.zoom = '';
    var avail = v.clientHeight, nat = fb.offsetHeight, h0 = st.offsetHeight;
    if (!avail || !nat) return;
    var z = Math.min(1.6, avail / nat);
    for (; z > 1.03; z -= 0.03) {
      fb.style.zoom = z.toFixed(3);
      if (st.offsetHeight <= h0 && v.scrollHeight <= v.clientHeight + 1 && fb.scrollWidth <= fb.clientWidth + 1) return;
    }
    fb.style.zoom = '';
  }
  function growAll() { slides.forEach(grow); }
  function growWhenLoaded(s) {
    grow(s);
    Array.prototype.forEach.call(s.querySelectorAll('img'), function (im) { if (!im.complete) im.addEventListener('load', function () { grow(s); }); });
  }
  function show(i, scroll) {
    cur = Math.max(0, Math.min(n - 1, i));
    slides.forEach(function (s, k) { s.classList.toggle('current', k === cur); });
    var s = slides[cur];
    $('pos').textContent = String(cur + 1).padStart(2, '0') + ' / ' + n;
    $('pos-section').textContent = s.querySelector('.section-heading').textContent;
    $('prev').disabled = cur === 0; $('next').disabled = cur === n - 1;
    $('progress-bar').style.width = (100 * (cur + 1) / n) + '%';
    select.value = String(cur + 1);
    document.title = s.getAttribute('data-title') + ' · Character types';
    history.replaceState(null, '', location.pathname + location.search + '#slide-' + (cur + 1));
    if (body.classList.contains('present')) { var lf = s.querySelector('.liveframe'); if (lf) loadFrame(lf); }
    if (body.classList.contains('all')) slides.forEach(growWhenLoaded); else growWhenLoaded(s);
    if (scroll !== false && !body.classList.contains('present')) {
      if (body.classList.contains('all')) s.scrollIntoView(); else window.scrollTo(0, Math.max(0, $('deck').offsetTop - 70));
    }
  }
  function present(on) {
    body.classList.toggle('present', on); body.classList.remove('all');
    $('present').textContent = on ? 'Leave presenting' : 'Present';
    if (on && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(function () {});
    if (!on && document.fullscreenElement) document.exitFullscreen();
    fit(); show(cur);
  }

  /* Pictures on slides not yet shown are loaded only when needed. Printing needs all of them. */
  function loadAllImages() {
    var imgs = Array.prototype.slice.call(document.images);
    imgs.forEach(function (im) { im.loading = 'eager'; });
    return Promise.all(imgs.map(function (im) {
      return im.complete ? null : new Promise(function (r) { im.onload = im.onerror = r; });
    }));
  }
  window.addEventListener('beforeprint', loadAllImages);
  window.deckReadyToPrint = loadAllImages;

  $('prev').onclick = function () { show(cur - 1); };
  $('next').onclick = function () { show(cur + 1); };
  select.onchange = function () { show(parseInt(select.value, 10) - 1); };
  $('present').onclick = function () { present(!body.classList.contains('present')); };
  $('all').onclick = function () {
    var on = !body.classList.contains('all'); body.classList.toggle('all', on);
    this.textContent = on ? 'One slide' : 'All slides'; show(cur);
  };
  $('toc-open').onclick = function () { $('toc-dialog').showModal(); };
  $('print').onclick = function () { $('print-dialog').showModal(); };
  document.addEventListener('fullscreenchange', function () { if (!document.fullscreenElement && body.classList.contains('present')) present(false); });
  window.addEventListener('resize', function () { fit(); if (body.classList.contains('all')) growAll(); else grow(slides[cur]); });

  document.addEventListener('click', function (e) {
    var t = e.target.closest('button, a'); if (!t) return;
    if (t.hasAttribute('data-close')) { var d = t.closest('dialog'); d.close(); }
    if (t.hasAttribute('data-goto')) { $('toc-dialog').close(); show(parseInt(t.getAttribute('data-goto'), 10) - 1); }
    if (t.hasAttribute('data-open')) {
      var url = t.getAttribute('data-open');
      $('site-dialog-title').textContent = t.getAttribute('data-label') || 'The site';
      $('site-dialog-link').href = url;
      $('site-frame-host').innerHTML = '';
      var f = document.createElement('iframe'); f.title = t.getAttribute('data-label') || 'The site';
      if (/interactive_clusters/.test(url)) trimMap(f);
      f.src = url;
      $('site-frame-host').appendChild(f); $('site-dialog').showModal();
    }
    if (t.hasAttribute('data-zoom')) { $('figure-image').src = t.getAttribute('data-zoom'); $('figure-image').alt = t.getAttribute('aria-label') || ''; $('figure-dialog').showModal(); }
    if (t.classList.contains('load')) loadFrame(t.closest('.liveframe'));
    if (t.hasAttribute('data-print')) {
      $('print-dialog').close();
      body.classList.toggle('print-notes', t.getAttribute('data-print') === 'notes');
      loadAllImages().then(function () { body.classList.add('measure'); growAll(); body.classList.remove('measure'); window.print(); });
    }
  });
  $('site-dialog').addEventListener('close', function () { $('site-frame-host').innerHTML = ''; });
  Array.prototype.forEach.call(document.querySelectorAll('dialog'), function (d) {
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  });

  document.addEventListener('keydown', function (e) {
    if (document.querySelector('dialog[open]')) return;
    if (e.target.matches('select, input, textarea')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown' || (e.key === ' ' && body.classList.contains('present'))) { e.preventDefault(); show(cur + 1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); show(cur - 1); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(n - 1);
    else if (e.key === 'p' || e.key === 'P') present(!body.classList.contains('present'));
    else if (e.key === 'm' || e.key === 'M') document.querySelector('.site-links [data-open]').click();
  });
  window.addEventListener('hashchange', function () {
    var m = /^#slide-(\d+)$/.exec(location.hash); if (m && parseInt(m[1], 10) - 1 !== cur) show(parseInt(m[1], 10) - 1);
  });

  var m = /^#(?:slide-)?(\d+)$/.exec(location.hash);
  if (params.get('view') === 'all') { body.classList.add('all'); $('all').textContent = 'One slide'; }
  show(m ? parseInt(m[1], 10) - 1 : 0, !!m);
  if (params.get('view') === 'present') { body.classList.add('present'); $('present').textContent = 'Leave presenting'; fit(); show(cur); }
})();
