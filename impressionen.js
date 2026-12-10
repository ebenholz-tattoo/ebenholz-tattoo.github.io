/* Slideshows: laufen immer automatisch durch.
   - .impressionen (unter dem Hero): mit Punkten, Wechsel alle 3 s
   - .js-slideshow (z. B. Studio): ohne Bedienung, Takt aus data-interval */
(function () {
  function run(box, slides, ms, dots) {
    if (slides.length < 2) return;
    var cur = 0, timer = null;
    function show(i) {
      slides[cur].classList.remove('on'); dots && dots[cur] && dots[cur].removeAttribute('aria-current');
      cur = (i + slides.length) % slides.length;
      slides[cur].classList.add('on'); dots && dots[cur] && dots[cur].setAttribute('aria-current', 'true');
      var nx = slides[(cur + 1) % slides.length];   // nächstes Bild schon mal laden
      [].forEach.call(nx.querySelectorAll ? (nx.tagName === 'IMG' ? [nx] : nx.querySelectorAll('img')) : [], function (im) { im.loading = 'eager'; });
    }
    function start() { stop(); timer = setInterval(function () { show(cur + 1); }, ms); }
    function stop() { if (timer) clearInterval(timer); timer = null; }
    dots && dots.forEach(function (d, i) { d.addEventListener('click', function () { show(i); start(); }); });
    document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
    start();
  }
  var imp = document.querySelector('.impressionen');
  if (imp) run(imp, [].slice.call(imp.querySelectorAll('.imp-slide')), 3000, [].slice.call(imp.querySelectorAll('.imp-dots button')));
  document.querySelectorAll('.js-slideshow').forEach(function (b) {
    run(b, [].slice.call(b.querySelectorAll('.ss-slide')), +b.getAttribute('data-interval') || 3500, null);
  });
})();
