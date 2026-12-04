/* Eindrücke aus dem Atelier: automatisch laufende Slideshow */
(function () {
  var box = document.querySelector('.impressionen');
  if (!box) return;
  var slides = [].slice.call(box.querySelectorAll('.imp-slide'));
  var dots = [].slice.call(box.querySelectorAll('.imp-dots button'));
  if (slides.length < 2) return;
  var cur = 0, timer = null;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(i) {
    slides[cur].classList.remove('on'); dots[cur] && dots[cur].removeAttribute('aria-current');
    cur = (i + slides.length) % slides.length;
    slides[cur].classList.add('on'); dots[cur] && dots[cur].setAttribute('aria-current', 'true');
  }
  function start() { if (!still) { stop(); timer = setInterval(function () { show(cur + 1); }, 4500); } }
  function stop() { if (timer) clearInterval(timer); timer = null; }
  dots.forEach(function (d, i) { d.addEventListener('click', function () { show(i); start(); }); });
  box.addEventListener('mouseenter', stop); box.addEventListener('mouseleave', start);
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
  start();
})();
