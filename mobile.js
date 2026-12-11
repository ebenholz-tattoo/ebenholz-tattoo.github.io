/* Handy: Menü-Knopf im Header + Wisch-Karussell für Artist-Karten (Punkte zeigen, wo man ist) */
(function () {
  var en = document.documentElement.lang === 'en';
  var btn = document.querySelector('.menu-toggle'), head = document.querySelector('.site-header');
  if (btn && head) {
    btn.addEventListener('click', function () {
      var open = head.classList.toggle('menu-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? (en ? 'Close menu' : 'Menü schließen') : (en ? 'Open menu' : 'Menü öffnen'));
    });
    head.querySelectorAll('nav a').forEach(function (a) {
      a.addEventListener('click', function () { head.classList.remove('menu-open'); btn.setAttribute('aria-expanded', 'false'); });
    });
  }
  document.querySelectorAll('#artists .cards, #guests .cards').forEach(function (row) {
    var cards = [].slice.call(row.querySelectorAll(':scope > .card'));
    if (cards.length < 2) return;
    var dots = document.createElement('div');
    dots.className = 'swipe-dots';
    cards.forEach(function (c, i) {
      var d = document.createElement('button');
      d.type = 'button';
      d.setAttribute('aria-label', (en ? 'Artist ' + (i + 1) + ' of ' : 'Artist ' + (i + 1) + ' von ') + cards.length);
      d.addEventListener('click', function () { row.scrollTo({ left: c.offsetLeft - (row.clientWidth - c.clientWidth) / 2, behavior: 'smooth' }); });
      dots.appendChild(d);
    });
    row.after(dots);
    var mark = function () {
      var mid = row.scrollLeft + row.clientWidth / 2, best = 0, bd = 1e9;
      cards.forEach(function (c, i) { var d = Math.abs(c.offsetLeft + c.clientWidth / 2 - mid); if (d < bd) { bd = d; best = i; } });
      [].forEach.call(dots.children, function (d, i) { d.toggleAttribute('aria-current', i === best); });
    };
    row.addEventListener('scroll', function () { requestAnimationFrame(mark); }, { passive: true });
    mark();
  });
})();
