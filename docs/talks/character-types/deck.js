// One slide at a time, scaled to the window. Without this script the slides are a plain scrolling page.
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var pos = document.getElementById('pos'), prev = document.getElementById('prev'), next = document.getElementById('next');
  var allBtn = document.getElementById('all'), printBtn = document.getElementById('print');
  var i = 0, present = true;

  function fit() {
    var s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    document.documentElement.style.setProperty('--scale', s);
  }
  function show(n, keepHash) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (s, k) { s.classList.toggle('current', k === i); });
    pos.textContent = (i + 1) + ' / ' + slides.length;
    prev.disabled = i === 0; next.disabled = i === slides.length - 1;
    if (!keepHash) history.replaceState(null, '', '#' + (i + 1));
  }
  function mode(p) {
    present = p;
    document.body.classList.toggle('present', p);
    allBtn.textContent = p ? 'All slides' : 'One at a time';
    if (!p) slides[i].scrollIntoView();
  }
  function fromHash() { var n = parseInt(location.hash.replace('#', ''), 10); return isNaN(n) ? 0 : n - 1; }

  prev.addEventListener('click', function () { show(i - 1); });
  next.addEventListener('click', function () { show(i + 1); });
  allBtn.addEventListener('click', function () { mode(!present); });
  printBtn.addEventListener('click', function () { window.print(); });
  window.addEventListener('resize', fit);
  window.addEventListener('hashchange', function () { show(fromHash(), true); });
  document.addEventListener('keydown', function (e) {
    if (!present || e.metaKey || e.ctrlKey || e.altKey) return;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].indexOf(e.key) > -1) { e.preventDefault(); show(i + 1); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].indexOf(e.key) > -1) { e.preventDefault(); show(i - 1); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
  });
  var x0 = null;
  document.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (x0 === null || !present) return;
    var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
  });
  document.getElementById('deck').addEventListener('click', function (e) {
    if (!present || e.target.closest('a')) return;
    show(i + (e.clientX > window.innerWidth / 2 ? 1 : -1));
  });

  fit(); mode(new URLSearchParams(location.search).get('view') !== 'all'); show(fromHash(), true);
})();
