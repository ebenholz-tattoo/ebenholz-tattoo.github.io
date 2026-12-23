/* Galerie „Arbeiten von …“: Bilder im Originalformat (Mosaik wie Jonas' Live-Galerie) + Lightbox */
(function () {
  function layout(grid) {
    var cs = getComputedStyle(grid);
    var cols = cs.gridTemplateColumns.split(' ').length;
    var gap = parseFloat(cs.columnGap) || 0;
    var row = parseFloat(cs.gridAutoRows) || 4;
    var colW = (grid.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - gap * (cols - 1)) / cols;
    grid.querySelectorAll('figure').forEach(function (f) {
      var img = f.querySelector('img');
      var span = Math.min(cols, (f.classList.contains('quer') ? 2 : 1));
      var w = colW * span + gap * (span - 1);
      var ratio = (img.naturalWidth && img.naturalHeight) ? img.naturalHeight / img.naturalWidth : (+img.getAttribute('height') / +img.getAttribute('width'));
      f.style.gridRowEnd = 'span ' + Math.ceil((w * ratio + 10) / row);
    });
    // Hover-Vergrößerung: am Rand nach innen wachsen, damit nichts abgeschnitten wird
    var left = grid.getBoundingClientRect().left + parseFloat(cs.paddingLeft);
    var right = grid.getBoundingClientRect().right - parseFloat(cs.paddingRight);
    grid.querySelectorAll('figure').forEach(function (f) {
      var r = f.getBoundingClientRect();
      var x = r.left - left < 5 ? 'left' : (right - r.right < 5 ? 'right' : 'center');
      var y = r.top - grid.getBoundingClientRect().top - parseFloat(cs.paddingTop) < 5 ? 'top' : 'center';
      f.style.transformOrigin = x + ' ' + y;
    });
  }

  function lightbox(d) {
    var imgs = [].slice.call(d.querySelectorAll('.works-grid figure:not(.reel-tile) img'));
    if (!imgs.length) return null;
    var lb = document.createElement('div');
    lb.className = 'wlb';
    var EN = document.documentElement.lang === 'en';
    lb.innerHTML = '<img alt=""><button type="button" class="x" aria-label="' + (EN ? 'Close' : 'Schließen') + '">&times;</button>' +
      '<button type="button" class="p" aria-label="' + (EN ? 'Previous image' : 'Vorheriges Bild') + '">&#8249;</button><button type="button" class="n" aria-label="' + (EN ? 'Next image' : 'Nächstes Bild') + '">&#8250;</button><p class="cnt"></p>';
    d.appendChild(lb);
    var big = lb.querySelector('img'), cnt = lb.querySelector('.cnt'), cur = 0;
    function show(i) { cur = (i + imgs.length) % imgs.length; big.src = imgs[cur].src; big.alt = imgs[cur].alt; cnt.textContent = (cur + 1) + ' / ' + imgs.length; lb.classList.add('on'); }
    imgs.forEach(function (im, i) { im.parentNode.addEventListener('click', function () { show(i); }); });
    lb.querySelector('.x').addEventListener('click', function () { lb.classList.remove('on'); });
    lb.querySelector('.p').addEventListener('click', function () { show(cur - 1); });
    lb.querySelector('.n').addEventListener('click', function () { show(cur + 1); });
    lb.addEventListener('click', function (ev) { if (ev.target === lb) lb.classList.remove('on'); });
    d.addEventListener('keydown', function (ev) {
      if (!lb.classList.contains('on')) return;
      if (ev.key === 'ArrowLeft') show(cur - 1);
      if (ev.key === 'ArrowRight') show(cur + 1);
    });
    d.addEventListener('cancel', function (ev) { if (lb.classList.contains('on')) { ev.preventDefault(); lb.classList.remove('on'); } });
    return lb;
  }

  document.querySelectorAll('[data-works]').forEach(function (b) {
    var d = document.getElementById(b.dataset.works);
    if (!d || !d.showModal) return;
    var grid = d.querySelector('.works-grid');
    var lb = lightbox(d);
    var karte = b.closest('.card') || b;
    b.addEventListener('click', function () { fensterAuf(karte, d, function () { d.showModal(); layout(grid); }); });
    function zu() { fensterZu(karte, d); }
    d.querySelector('.works-close').addEventListener('click', zu);
    d.addEventListener('click', function (ev) { if (ev.target === d) zu(); });
    d.addEventListener('cancel', function (ev) { if (ev.target === d && !ev.defaultPrevented) { ev.preventDefault(); zu(); } });
    d.addEventListener('close', function () { if (lb) lb.classList.remove('on'); });
    grid.querySelectorAll('img').forEach(function (im) { im.addEventListener('load', function () { if (d.open) layout(grid); }); });
    addEventListener('resize', function () { if (d.open) layout(grid); });
  });
})();
