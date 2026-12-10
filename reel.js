/* Reels: Button auf der Artist-Karte bzw. erste Kachel in der Galerie öffnet das Video (mit Ton) */
(function () {
  document.querySelectorAll('.reel-open').forEach(function (b) {
    b.addEventListener('click', function (ev) {
      ev.stopPropagation();
      var d = document.getElementById(b.getAttribute('data-reel'));
      if (!d) return;
      var v = d.querySelector('video');
      d.showModal();
      v.preload = 'auto';
      var pr = v.play(); if (pr && pr.catch) pr.catch(function () {});
    });
  });
  document.querySelectorAll('.reel-dlg').forEach(function (d) {
    var v = d.querySelector('video');
    d.querySelector('.reel-close').addEventListener('click', function () { d.close(); });
    d.addEventListener('click', function (ev) { if (ev.target === d) d.close(); });
    d.addEventListener('close', function () { v.pause(); v.currentTime = 0; });
  });
})();
