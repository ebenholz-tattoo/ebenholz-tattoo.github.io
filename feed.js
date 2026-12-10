/* Insta-Feed + Gutschein-Video: Video-Kacheln laufen stumm in Schleife, sobald sie sichtbar sind */
(function () {
  var vids = [].slice.call(document.querySelectorAll('.insta-tile video, video.js-autoplay'));
  if (!vids.length) return;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (still || !('IntersectionObserver' in window)) return; // Standbild bleiben
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      var v = en.target;
      if (en.isIntersecting) { v.preload = 'auto'; var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); }
      else v.pause();
    });
  }, { threshold: 0.35 });
  vids.forEach(function (v) { io.observe(v); });
})();
