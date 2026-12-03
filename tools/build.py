#!/usr/bin/env python3
"""Baut index.html aus content.json. Aufruf: python3 tools/build.py (im Repo-Ordner)."""
import json, html, re, urllib.parse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
V = (ROOT / "tools" / "version.txt").read_text().strip() if (ROOT / "tools" / "version.txt").exists() else "1"
e = lambda s: html.escape(s or "", quote=True)


def wa_link(artist=None, guest=False):
    if not C["whatsapp"]:
        return "#kontakt"
    if guest and C.get("anfrage_text_guest"):
        text = C["anfrage_text_guest"].replace("{name}", artist)
    else:
        bei = f" bei {artist}" if artist else ""
        text = C["anfrage_text"].replace("{bei}", bei)
    return f"https://wa.me/{C['whatsapp']}?text={urllib.parse.quote(text)}"


IG_ICON = '<svg class="ig" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.2" fill="currentColor"/></svg>'


def ig_handle(url):
    return "@" + url.rstrip("/").split("/")[-1]


def artist_card(a):
    status = ""
    if a.get("status"):
        cls = "open" if "open" in a["status"].lower() else "closed"
        status = f'<span class="status status-{cls}">{e(a["status"])}</span>'
    if a.get("guest"):
        status = '<span class="status status-guest">Guest Artist</span>'
    band = ""
    if a.get("instagram"):
        band = (f'<a class="ig-band" href="{e(a["instagram"])}" target="_blank" rel="noopener" '
                f'aria-label="{e(a["short"])} auf Instagram: {e(ig_handle(a["instagram"]))}">'
                f'{IG_ICON}<span class="ig-text"><span class="ig-label">Instagram</span>'
                f'<span class="ig-handle">{e(ig_handle(a["instagram"]))}</span></span></a>')
    works_btn = works_dialog = ""
    if a.get("works"):
        wid = "arbeiten-" + re.sub(r"[^a-z0-9]+", "-", a["short"].lower()).strip("-")
        works_btn = f'<button type="button" class="btn btn-outline" data-works="{wid}">Arbeiten von {e(a["short"])}</button>'
        imgs = "".join(
            f'<figure><img src="{e(w["image"])}" alt="{e(w["alt"])}" loading="lazy" width="{w.get("w", 1200)}" height="{w.get("h", 1500)}"></figure>'
            for w in a["works"])
        works_dialog = (f'<dialog class="works" id="{wid}" aria-label="Arbeiten von {e(a["name"])}">'
                        f'<div class="works-head"><div><p class="kicker">Arbeiten von</p><h3>{e(a["name"])}</h3></div>'
                        f'<button type="button" class="works-close" aria-label="Schließen">&times;</button></div>'
                        f'<div class="works-grid">{imgs}</div>'
                        f'<div class="works-foot"><a class="btn btn-gold" href="{e(wa_link(a["short"], a.get("guest", False)))}" target="_blank" rel="noopener">Anfrage an {e(a["short"])}</a></div>'
                        f'</dialog>')
    return f'''
      <article class="card">
        <div class="card-img"><img src="{e(a["image"])}" alt="{e(a["alt"])}" loading="lazy" width="600" height="600">{status}{band}</div>
        <div class="card-body">
          <h3>{e(a["name"])}</h3>
          <p class="styles">{e(a["styles"])}</p>
          <p>{e(a["text"])}</p>
          <div class="card-actions">
            <a class="btn btn-gold" href="{e(wa_link(a["short"], a.get("guest", False)))}" target="_blank" rel="noopener">Anfrage an {e(a["short"])}</a>{works_btn}
          </div>
        </div>{works_dialog}
      </article>'''


def faq_item(f):
    return f'''
      <details>
        <summary>{e(f["q"])}</summary>
        <p>{e(f["a"])}</p>
      </details>'''


g = C["gutschein"]
if g["sumup"] or g["paypal"]:
    gbtn = ""
    if g["sumup"]:
        gbtn += f'<a class="btn btn-dark" href="{e(g["sumup"])}" target="_blank" rel="noopener">Gutschein online kaufen</a>'
    if g["paypal"]:
        gbtn += f'<a class="btn btn-outline-dark" href="{e(g["paypal"])}" target="_blank" rel="noopener">Mit PayPal zahlen</a>'
else:
    gbtn = f'<a class="btn btn-dark" href="{e(wa_link())}" target="_blank" rel="noopener">Gutschein anfragen</a>'

robots = '<meta name="robots" content="noindex">' if C.get("preview") else '<meta name="robots" content="index, follow">'

schema = {
    "@context": "https://schema.org",
    "@type": "TattooParlor",
    "name": "Ebenholz – Atelier & Tattookunst",
    "url": "https://ebenholz.shop/",
    "image": "https://ebenholz.shop/media/og.jpg",
    "email": C["email"],
    "address": {"@type": "PostalAddress", "streetAddress": "Sommerfelder Straße 34", "postalCode": "04299",
                "addressLocality": "Leipzig", "addressRegion": "Sachsen", "addressCountry": "DE"},
    "areaServed": "Leipzig",
    "sameAs": [C["instagram"]],
}

page = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ebenholz – Tattoo Atelier in Leipzig-Stötteritz</title>
<meta name="description" content="Ebenholz – Atelier und Tattookunst in Leipzig-Stötteritz. Blackwork, Dark Art, Neo-Traditional, Fineline und mehr. Individuelle Motive, Anfrage per WhatsApp, Gutscheine online.">
{robots}
<link rel="canonical" href="https://ebenholz.shop/">
<meta property="og:type" content="website">
<meta property="og:title" content="Ebenholz – Tattoo Atelier in Leipzig">
<meta property="og:description" content="Ein Studio, in dem du sein kannst, wie du bist.">
<meta property="og:image" content="https://ebenholz.shop/media/og.jpg">
<meta property="og:url" content="https://ebenholz.shop/">
<meta name="theme-color" content="#0e0c0b">
<link rel="icon" type="image/png" href="media/favicon-48.png">
<link rel="apple-touch-icon" href="media/apple-touch-icon.png">
<link rel="preload" href="fonts/playfair-display-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css?v={V}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Zum Inhalt</a>
<header class="site-header">
  <a class="logo" href="#top" aria-label="Ebenholz – zur Startseite"><img src="media/logo-fraktur-240.webp" srcset="media/logo-fraktur-240.webp 1x, media/logo-fraktur-480.webp 2x" alt="Ebenholz – Atelier &amp; Tattookunst" width="140" height="80"></a>
  <nav aria-label="Hauptmenü">
    <a href="#artists">Artists</a>
    <a href="#instagram">Instagram</a>
    <a href="#studio">Studio</a>
    <a href="#gutschein">Gutschein</a>
    <a href="#faq">FAQ</a>
    <a href="#kontakt">Kontakt</a>
  </nav>
  <div class="header-right">
    <a class="ig-pill" href="{e(C["instagram"])}" target="_blank" rel="noopener" aria-label="Ebenholz auf Instagram: {e(ig_handle(C["instagram"]))}">{IG_ICON}<span class="ig-pill-handle">{e(ig_handle(C["instagram"]))}</span></a>
    <a class="btn btn-gold header-cta" href="{e(wa_link())}" target="_blank" rel="noopener">Tattoo anfragen</a>
  </div>
</header>

<main id="main">
<section id="top" class="hero wrap">
  <div class="hero-text">
    <p class="kicker">Atelier &amp; Tattookunst · Leipzig-Stötteritz</p>
    <h1>Ein Studio, in dem du sein kannst, wie du bist.</h1>
    <p class="lead">Blackwork, Dark Art, Neo-Traditional, Fineline und mehr. Individuelle Motive, gestochen nach höchsten Hygienestandards.</p>
    <div class="actions">
      <a class="btn btn-gold btn-lg" href="{e(wa_link())}" target="_blank" rel="noopener">Tattoo anfragen</a>
      <a class="btn btn-outline btn-lg" href="#gutschein">Gutschein kaufen</a>
    </div>
    <a class="ig-hero" href="{e(C["instagram"])}" target="_blank" rel="noopener">
      <span class="ig-hero-icon">{IG_ICON}</span>
      <span class="ig-hero-text"><span class="ig-hero-title">Folge uns auf Instagram</span><span class="ig-hero-sub">{e(ig_handle(C["instagram"]))} · neue Arbeiten aus dem Atelier</span></span>
    </a>
    <p class="meta">{e(C["google_rating"])} · Anfragen per WhatsApp</p>
  </div>
  <div class="hero-img"><img src="media/eingang.webp" alt="Eingangsbereich des Ateliers mit Chesterfield-Sofas und Bilderwand" width="1024" height="576" fetchpriority="high"></div>
</section>

<section id="artists" class="band">
  <div class="wrap">
    <p class="kicker center">Resident Artists</p>
    <h2 class="center">Finde deinen Artist</h2>
    <div class="cards">{"".join(artist_card(a) for a in C["artists"] if C.get("preview") or not a.get("placeholder"))}
    </div>
    <p class="note center">Der Button öffnet WhatsApp mit einer vorbereiteten Anfrage an uns.</p>
  </div>
</section>

<section id="instagram" class="wrap insta">
  <div class="insta-head">
    <div>
      <p class="kicker">Bleib auf dem Laufenden bei Instagram</p>
      <h2>News aus dem Atelier</h2>
    </div>
    <a class="ig-follow" href="{e(C["instagram"])}" target="_blank" rel="noopener"><span class="ig-follow-icon">{IG_ICON}</span><span class="ig-follow-text"><strong>Folgen</strong><span>{e(ig_handle(C["instagram"]))}</span></span></a>
  </div>
  <div class="insta-grid">{"".join(f'<a class="insta-tile" href="{e(p["url"])}" target="_blank" rel="noopener" aria-label="Instagram-Beitrag: {e(p["alt"])}"><img src="{e(p["image"])}" alt="{e(p["alt"])}" loading="lazy" width="389" height="389"><span class="insta-tile-ig" aria-hidden="true">{IG_ICON}</span></a>' for p in C.get("instagram_feed", []))}</div>
</section>

<section id="studio" class="split wrap">
  <img src="media/galerie.webp" alt="Bilderwand im Atelier mit Anime-Kunst in Goldrahmen" loading="lazy" width="1024" height="576">
  <div>
    <p class="kicker">Das Studio</p>
    <h2>Zeitloses Design trifft auf Anime.</h2>
    <p class="muted">Kein Tattoostudio von der Ecke: ein Atelier mit Chesterfield, Kunst an den Wänden und Zeit für dein Motiv.</p>
    <div class="values">
      <div><h3>Du bist willkommen.</h3><p>Unabhängig von Geschlecht, Herkunft, Sprache, Glaube oder sexueller Orientierung. Wir stehen klar gegen Nazis und jede Form von Faschismus.</p></div>
      <div><h3>Vegan und nachhaltig.</h3><p>Wir arbeiten mit veganen und tierversuchsfreien Produkten.</p></div>
      <div><h3>Hygiene nach DIN EN 17169.</h3><p>Das Team ist bei einem staatlich geprüften Desinfektor geschult. Vorbereitung, Termin und Nachsorge laufen nach Norm.</p></div>
    </div>
  </div>
</section>

<section id="gutschein" class="gold-band">
  <div class="wrap split-tight">
    <div>
      <h2>Verschenk ein Tattoo.</h2>
      <p class="lead-dark">{e(g["text"])}</p>
      <div class="actions">{gbtn}</div>
    </div>
    <img src="media/tee.webp" alt="Kerzen und Teeservice im Atelier" loading="lazy" width="1024" height="576">
  </div>
</section>

<section id="faq" class="wrap narrow">
  <h2 class="center">Häufige Fragen</h2>
  <div class="faq">{"".join(faq_item(f) for f in C["faq"])}
  </div>
</section>

<section class="guest">
  <div class="wrap center">
    <p class="guest-title">Lust auf einen Guestspot?</p>
    <p class="muted" lang="en">Interested in a guest spot at our studio? Write us a message.</p>
    <a class="btn btn-outline" href="mailto:{e(C["email"])}?subject=Guestspot">Guestspot anfragen</a>
  </div>
</section>
</main>

<footer id="kontakt" class="site-footer wrap">
  <div>
    <p class="f-title">Ebenholz</p>
    <p>Atelier &amp; Tattookunst<br>Sommerfelder Str. 34<br>04299 Leipzig<br>Linie 4 · Haltestelle Kolmstraße</p>
  </div>
  <div>
    <p class="f-head">Termine</p>
    <p>Nur nach Absprache</p>
  </div>
  <div class="f-links">
    <p class="f-head">Kontakt</p>
    <a href="{e(wa_link())}" target="_blank" rel="noopener">WhatsApp</a>
    <a href="{e(C["instagram"])}" target="_blank" rel="noopener">Instagram</a>
    <a href="mailto:{e(C["email"])}">{e(C["email"])}</a>
  </div>
  <div class="f-links">
    <p class="f-head">Rechtliches</p>
    <a href="impressum.html">Impressum</a>
    <a href="datenschutz.html">Datenschutz</a>
  </div>
</footer>
<script>
document.querySelectorAll('[data-works]').forEach(function(b){{
  var d=document.getElementById(b.dataset.works); if(!d||!d.showModal) return;
  b.addEventListener('click',function(){{d.showModal();}});
  d.querySelector('.works-close').addEventListener('click',function(){{d.close();}});
  d.addEventListener('click',function(ev){{if(ev.target===d) d.close();}});
  d.querySelectorAll('figure').forEach(function(f){{f.addEventListener('click',function(){{f.classList.toggle('big');}});}});
}});
</script>
</body>
</html>
'''
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html gebaut, Version", V)
