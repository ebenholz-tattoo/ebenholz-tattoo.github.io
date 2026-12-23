/* Fenster wachsen aus dem angetippten Element heraus (Galerie aus der Artist-Karte, Anfrage aus dem Knopf)
   und schrumpfen beim Schließen dorthin zurück. Nutzt View Transitions; ohne Unterstützung oder bei
   „Bewegung reduzieren“ geht das Fenster einfach wie bisher auf. */
(function () {
  var NAME = 'fenster', laufend = null;
  function geht() { return document.startViewTransition && !matchMedia('(prefers-reduced-motion:reduce)').matches; }
  function sichtbar(el) {
    if (!el || !el.isConnected) return false;
    var r = el.getBoundingClientRect();
    return r.width > 0 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth;
  }
  function wechsel(von, nach, art, tun) {
    if (!geht() || !sichtbar(art === 'auf' ? von : nach)) { tun(); return; }
    if (laufend) laufend.skipTransition();
    var html = document.documentElement;
    html.dataset.fenster = art;
    html.classList.toggle('aus-knopf', (art === 'auf' ? von : nach).classList.contains('btn'));
    von.style.viewTransitionName = NAME;
    var t = laufend = document.startViewTransition(function () {
      von.style.viewTransitionName = '';
      tun();
      nach.style.viewTransitionName = NAME;
    });
    t.ready.catch(function () {}); // übersprungen: Fenster ist trotzdem offen bzw. zu
    t.finished.then(function () {
      nach.style.viewTransitionName = '';
      if (laufend === t) { laufend = null; delete html.dataset.fenster; }
    });
  }
  window.fensterAuf = function (quelle, dlg, tun) { wechsel(quelle, dlg, 'auf', tun); };
  window.fensterZu = function (quelle, dlg) {
    if (!dlg.open) return;
    wechsel(dlg, quelle, 'zu', function () { dlg.close(); });
  };
})();
