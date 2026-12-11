/* Slideshows: laufen immer automatisch durch.
   - Filmstreifen: laufen per CSS, lassen sich aber mit Finger/Maus verschieben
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
    // Selbst wischen: Antippen hält den Streifen an, Ziehen verschiebt ihn nach links/rechts,
    // Loslassen lässt ihn an der neuen Stelle weiterlaufen. Senkrechtes Scrollen bleibt beim Browser (touch-action: pan-y).
    if (strip.getAnimations) {
      var drag = null;
      var anim = function () { return strip.getAnimations()[0]; };
      var end = function (ev) {
        if (!drag || (ev && ev.pointerId !== drag.id)) return;
        if (drag.moved) { try { strip.releasePointerCapture(drag.id); } catch (_) {} }
        strip.classList.remove('fs-drag');
        if (drag.wasRunning) drag.a.play();
        drag = null;
      };
      strip.addEventListener('pointerdown', function (ev) {
        var a = anim();
        if (!a || (ev.pointerType === 'mouse' && ev.button !== 0)) return;
        drag = { x: ev.clientX, t0: a.currentTime || 0, a: a, wasRunning: a.playState === 'running', moved: false, id: ev.pointerId };
        a.pause();
      });
      strip.addEventListener('pointermove', function (ev) {
        if (!drag || ev.pointerId !== drag.id) return;
        var dx = ev.clientX - drag.x;
        if (!drag.moved) {
          if (Math.abs(dx) < 5) return;
          drag.moved = true; strip.classList.add('fs-drag');
          try { strip.setPointerCapture(drag.id); } catch (_) {}
        }
        var w = set.getBoundingClientRect().width, d = drag.a.effect.getComputedTiming().duration;
        if (!w || !d) return;
        var t = drag.t0 + (rev ? 1 : -1) * dx / w * d;
        while (t < 0) t += d;
        drag.a.currentTime = t;
      });
      // kein 'lostpointercapture': bei Touch hält zuerst das angetippte Bild den Finger fest; wenn der Streifen
      // ihn übernimmt, meldet das Bild "verloren" (das Ereignis steigt nach oben) und würde das Ziehen sofort beenden.
      ['pointerup', 'pointercancel'].forEach(function (n) { strip.addEventListener(n, end); });
      strip.addEventListener('dragstart', function (ev) { ev.preventDefault(); });
    }
  });
  // Rechtsklick / langes Drücken auf Videos und Filmstreifen: kein Menü mit „Video speichern“
  document.addEventListener('contextmenu', function (ev) {
    if (ev.target.closest && ev.target.closest('video, .filmstrip, .gutschein-video')) ev.preventDefault();
  });
  document.querySelectorAll('.js-slideshow').forEach(function (b) {
    run(b, [].slice.call(b.querySelectorAll('.ss-slide')), +b.getAttribute('data-interval') || 3500, null);
  });
})();
