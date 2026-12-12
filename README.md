# Website Ebenholz – Atelier & Tattookunst

Statische Seite für ebenholz.shop, läuft über GitHub Pages. Kein Baukasten, keine Cookies, kein Tracking.

- Inhalte der Startseite (Artists, FAQ, Gutschein-Links, WhatsApp-Nummer): `content.json`
- Danach `python3 tools/build.py` ausführen → schreibt `index.html`
- Design: `style.css`, Schriften lokal in `fonts/`, Bilder in `media/`
- Alte WordPress-Adressen (`/ueber-uns`, `/faq`, `/shop` …) leiten per Ordner mit `index.html` weiter, alles andere fängt `404.html` ab.
- `"preview": true` in `content.json` setzt `noindex`. Beim Umzug auf ebenholz.shop auf `false` stellen und `CNAME` anlegen.

- Handbuch für Claude-Sessions: `CLAUDE.md`
