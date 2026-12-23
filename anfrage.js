/* Tattoo-Anfrage: Auswahl WhatsApp / Formular per Mail / Instagram-Nachricht */
(function () {
  var dlg = document.getElementById('anfrage');
  var dataEl = document.getElementById('anfrage-data');
  if (!dlg || !dlg.showModal || !dataEl) return; // ohne Dialog-Support bleibt der WhatsApp-Link
  var D = JSON.parse(dataEl.textContent);
  var EN = document.documentElement.lang === 'en';
  var form = document.getElementById('anfrage-form');
  var ok = document.getElementById('anfrage-ok');
  var err = document.getElementById('anfrage-error');
  var send = document.getElementById('anfrage-send');
  var wa = document.getElementById('weg-wa');
  var ig = document.getElementById('weg-ig');
  var igText = document.getElementById('weg-ig-text');
  var waText = document.getElementById('weg-wa-text');
  var mailBtn = document.getElementById('weg-mail');
  var title = document.getElementById('anfrage-title');
  var web = document.getElementById('weg-web');
  var webText = document.getElementById('weg-web-text');
  var mailDirekt = document.getElementById('weg-mail-direkt');
  var mailDirektText = document.getElementById('weg-mail-direkt-text');

  // Absende-Knopf: füllt sich beim Senden gold, am Ende erscheint ein Haken
  var sendText = send.textContent;
  function sendReset() { send.disabled = false; send.classList.remove('laeuft', 'fertig'); send.textContent = sendText; }
  function sendStart() {
    var label = EN ? 'Sending …' : 'Wird gesendet …';
    send.disabled = true;
    send.innerHTML = '<span>' + label + '</span><span class="send-voll" aria-hidden="true"><span>' + label + '</span>' +
      '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.6 4.6L19 7.4" pathLength="1"/></svg></span>';
    send.classList.add('laeuft');
  }
  function sendFertig(danach) {
    // Aktuellen Füllstand festhalten, damit die Füllung von dort weiterläuft statt zu springen
    var voll = send.querySelector('.send-voll');
    voll.style.clipPath = getComputedStyle(voll).clipPath;
    voll.style.animation = 'none';
    void voll.offsetWidth;
    send.classList.add('fertig');
    voll.style.clipPath = '';
    setTimeout(danach, matchMedia('(prefers-reduced-motion:reduce)').matches ? 300 : 1250);
  }

  var quelle = null;
  function open(artist, knopf) {
    var a = artist && D.artists[artist];
    title.textContent = a ? (EN ? 'Your request to ' : 'Anfrage an ') + artist : (EN ? 'Your request to Ebenholz' : 'Anfrage ans Ebenholz');
    wa.href = a ? a.wa : D.general.wa;
    var igUrl = a ? a.ig : D.general.ig;
    var igName = a ? a.ig_name : D.general.ig_name;
    ig.hidden = !igUrl;
    if (igUrl) { ig.href = igUrl; igText.textContent = EN ? 'Message ' + igName + ' directly. It\'s the quickest way and puts you in direct touch with ' + (a ? artist : 'us') + '.' : 'Schreib ' + igName + ' direkt an. Das geht am schnellsten, so hast du den direkten Draht ' + (a ? 'zu ' + artist : 'zu uns') + '.'; }
    // Reihenfolge: bei Artist-Anfrage Instagram zuerst, bei allgemeiner Anfrage WhatsApp zuerst
    if (a) wa.parentNode.insertBefore(ig, wa); else wa.parentNode.insertBefore(wa, ig);
    waText.textContent = EN ? (a ? 'This takes you to our studio WhatsApp and we\'ll connect you.' : 'This takes you to our studio WhatsApp, and we\'ll help you from there.') : (a ? 'Hier landest du bei unserer Shop-WhatsApp und wir connecten euch.' : 'Hier landest du bei unserer Shop-WhatsApp, wir helfen dir weiter.');
    // Artist mit eigener Website / Mail (z. B. Marlen): Website zeigen, Mail direkt an sie statt Formular an info@
    var aWeb = a && a.web, aMail = a && a.mail;
    web.hidden = !aWeb;
    if (aWeb) { web.href = aWeb; webText.textContent = (EN ? 'Everything about ' + artist + ' on ' : 'Alles über ' + artist + ' auf ') + aWeb.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '') + '.'; }
    mailDirekt.hidden = !aMail;
    mailBtn.hidden = !!aMail;
    if (aMail) {
      mailDirekt.href = 'mailto:' + aMail + '?subject=' + encodeURIComponent((EN ? 'Tattoo request for ' : 'Tattoo-Anfrage an ') + artist);
      mailDirektText.textContent = (EN ? 'Prefer email? Write to ' + artist + ' directly at ' : 'Lieber per Mail? Schreib ' + artist + ' direkt an ') + aMail + '.';
    }
    if (aWeb) wa.parentNode.insertBefore(web, wa);
    form.hidden = true; ok.hidden = true; err.hidden = true;
    mailBtn.classList.remove('active');
    form.elements.artist.value = a ? artist : '';
    quelle = knopf;
    fensterAuf(knopf, dlg, function () {
      document.querySelectorAll('dialog[open]').forEach(function (d) { if (d !== dlg) d.close(); });
      dlg.showModal();
    });
  }

  document.querySelectorAll('.js-anfrage').forEach(function (b) {
    b.addEventListener('click', function (ev) { ev.preventDefault(); open(b.dataset.artist || '', b); });
  });
  function zu() { fensterZu(quelle, dlg); }
  dlg.querySelector('.works-close').addEventListener('click', zu);
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) zu(); });
  dlg.addEventListener('cancel', function (ev) { if (ev.target === dlg) { ev.preventDefault(); zu(); } });
  mailBtn.addEventListener('click', function () {
    form.hidden = !form.hidden;
    mailBtn.classList.toggle('active', !form.hidden);
    if (!form.hidden) form.elements.name.focus();
  });

  function text(f) {
    var who = f.artist.value ? D.artists[f.artist.value].name : 'egal / Beratung';
    return [
      'Name: ' + f.name.value,
      'E-Mail: ' + f.email.value,
      'Telefon: ' + (f.telefon.value || '–'),
      'Bei wem: ' + who,
      'Motiv-Idee: ' + f.motiv.value,
      'Stelle am Körper: ' + (f.stelle.value || '–'),
      'Größe (ca. cm): ' + (f.groesse.value || '–'),
      'Farbe: ' + (f.farbe.value || 'weiß ich noch nicht'),
      'Erstes Tattoo: ' + (f.erstes.value || 'keine Angabe'),
      'Nachricht: ' + (f.nachricht.value || '–')
    ].join('\n');
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var f = form.elements;
    err.hidden = true;
    if (!form.checkValidity()) {
      err.textContent = EN ? 'Please fill in your name, a valid email address and your design idea.' : 'Bitte fülle Name, eine gültige E-Mail-Adresse und deine Motiv-Idee aus.';
      err.hidden = false;
      return;
    }
    if (f.botcheck.checked) return;
    var subject = (EN ? '[EN] Tattoo-Anfrage' : 'Tattoo-Anfrage') + (f.artist.value ? ' an ' + f.artist.value : '') + ' – ' + f.name.value;
    if (!D.key) { // noch kein Versanddienst eingerichtet: Mailprogramm öffnen
      location.href = 'mailto:' + D.email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text(f));
      return;
    }
    sendStart();
    fetch('https://api.web3forms.com/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        access_key: D.key, subject: subject, from_name: 'Ebenholz Website', replyto: f.email.value,
        name: f.name.value, email: f.email.value, message: text(f), botcheck: false
      })
    }).then(function (r) { return r.json(); }).then(function (r) {
      if (!r.success) throw new Error(r.message || 'Fehler');
      sendFertig(function () { form.hidden = true; form.reset(); ok.hidden = false; sendReset(); });
    }).catch(function () {
      err.textContent = (EN ? 'Sorry, that didn\'t work. Please message us on WhatsApp or write to ' : 'Das hat leider nicht geklappt. Schreib uns bitte per WhatsApp oder an ') + D.email + '.';
      err.hidden = false;
      sendReset();
    });
  });
})();
