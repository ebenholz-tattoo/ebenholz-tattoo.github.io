/* Guest Artists: wer einen kommenden Termin hat, rückt nach oben ("Als Nächstes bei uns"),
   chronologisch sortiert. Abgelaufene Termine fallen automatisch zurück in die normale Liste. */
(function () {
  var next = document.querySelector('.js-guests-next');
  var rest = document.querySelector('.js-guests-rest');
  if (!next || !rest) return;
  var en = document.documentElement.lang === 'en';
  var M = en ? ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
             : ['Jan.','Feb.','März','Apr.','Mai','Juni','Juli','Aug.','Sep.','Okt.','Nov.','Dez.'];
  var d = new Date();
  var today = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  function parts(s) { var p = s.split('-'); return { m: +p[1] - 1, d: +p[2] }; }
  function label(v) {
    var f = parts(v.from), t = parts(v.to);
    if (v.from <= today) return en ? 'In the studio now · until ' + M[t.m] + ' ' + t.d : 'Jetzt im Studio · bis ' + t.d + '. ' + M[t.m];
    if (en) return f.m === t.m ? M[f.m] + ' ' + f.d + '–' + t.d : M[f.m] + ' ' + f.d + ' – ' + M[t.m] + ' ' + t.d;
    return f.m === t.m ? f.d + '.–' + t.d + '. ' + M[f.m] : f.d + '. ' + M[f.m] + ' – ' + t.d + '. ' + M[t.m];
  }
  var cards = Array.prototype.slice.call(document.querySelectorAll('#guests .card'));
  var upcoming = [], others = [];
  cards.forEach(function (c) {
    var visits = [];
    try { visits = JSON.parse(c.getAttribute('data-visits') || '[]'); } catch (e) {}
    var v = visits.filter(function (x) { return x.to >= today; }).sort(function (a, b) { return a.from < b.from ? -1 : 1; })[0];
    var badge = c.querySelector('.status-guest');
    if (v) {
      c.classList.add('is-next');
      if (badge) { badge.textContent = label(v); badge.classList.add('status-date'); }
      upcoming.push({ c: c, from: v.from });
    } else {
      c.classList.remove('is-next');
      if (badge) { badge.textContent = 'Guest Artist'; badge.classList.remove('status-date'); }
      others.push(c);
    }
  });
  upcoming.sort(function (a, b) { return a.from < b.from ? -1 : 1; }).forEach(function (u) { next.appendChild(u.c); });
  others.sort(function (a, b) { return (+a.getAttribute('data-order')) - (+b.getAttribute('data-order')); })
        .forEach(function (c) { rest.appendChild(c); });
  document.querySelector('.js-guests-next-h').hidden = !upcoming.length;
  document.querySelector('.js-guests-rest-h').hidden = !(upcoming.length && others.length);
  next.hidden = !upcoming.length;
})();
