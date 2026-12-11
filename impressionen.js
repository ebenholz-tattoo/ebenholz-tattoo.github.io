/* Slideshows: laufen immer automatisch durch.
   - Filmstreifen unter dem Hero: läuft per CSS von rechts nach links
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
  // Filmstreifen unter dem Hero: Tempo nach Breite, damit es immer gleich flott läuft (~70 px/s)
  document.querySelectorAll('.filmstrip .fs-track').forEach(function (strip) {
    var set = strip.querySelector('.fs-set');
    var rev = strip.closest('.fs-rev');
    var tune = function () {
      var w = set.getBoundingClientRect().width, v = innerWidth < 720 ? 50 : 70;
      if (!w) return;
      strip.style.animationDuration = (w / v) + 's';
      // nach rechts laufender Streifen: so starten, dass Platz 1 rechts im Bild steht
      if (rev) strip.style.animationDelay = (-innerWidth / v) + 's';
    };
    tune(); addEventListener('resize', tune); addEventListener('load', tune);
    // unterer Streifen: steht still, bis er gleich ins Bild kommt (80 px Vorlauf), läuft dann für immer.
    // So sieht man Platz 1 zuerst und der Streifen steht nie, wenn man ihn sieht. Ohne IntersectionObserver läuft er einfach sofort.
    if (!rev && 'IntersectionObserver' in window) {
      strip.style.animationPlayState = 'paused';
      var io = new IntersectionObserver(function (es) {
        if (es.some(function (x) { return x.isIntersecting; })) { strip.style.animationPlayState = 'running'; io.disconnect(); }
      }, { rootMargin: '80px 0px 80px 0px' });
      io.observe(strip);
    }
  });
  document.querySelectorAll('.js-slideshow').forEach(function (b) {
    run(b, [].slice.call(b.querySelectorAll('.ss-slide')), +b.getAttribute('data-interval') || 3500, null);
  });
})();
