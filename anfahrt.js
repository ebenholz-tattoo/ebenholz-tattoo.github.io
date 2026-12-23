/* Anfahrt: Reiter Bahn / Bus / Auto */
(function () {
  var tabs = [].slice.call(document.querySelectorAll('.anf-tablist [role="tab"]'));
  if (!tabs.length) return;
  // Goldene Markierung gleitet zum gewählten Reiter (Position als CSS-Variablen, gezeichnet in style.css)
  var list = tabs[0].parentNode;
  function mark() {
    var t = tabs.filter(function (x) { return x.getAttribute('aria-selected') === 'true'; })[0];
    if (!t || !t.offsetWidth) return;
    list.style.setProperty('--gx', t.offsetLeft + 'px');
    list.style.setProperty('--gw', t.offsetWidth + 'px');
    list.classList.add('gleitet');
  }
  function select(t) {
    tabs.forEach(function (x) {
      var on = x === t;
      x.setAttribute('aria-selected', on ? 'true' : 'false');
      x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
    });
    mark();
  }
  mark();
  addEventListener('resize', mark);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(mark);
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(t); });
    t.addEventListener('keydown', function (ev) {
      var n = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0;
      if (!n) return;
      var next = tabs[(i + n + tabs.length) % tabs.length]; select(next); next.focus();
    });
  });
})();
