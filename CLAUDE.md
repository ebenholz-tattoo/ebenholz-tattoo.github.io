# CLAUDE.md – Handbuch für die Website ebenholz.shop

Lies diese Datei zuerst, bevor du an der Seite arbeitest. Sie gilt für jede Claude-Session in diesem Repo.

> Achtung: Das Repo ist öffentlich und alles darin ist auch unter ebenholz.shop abrufbar. Hier gehören keine Klarnamen, Passwörter, Kundendaten oder internen Absprachen hinein. Die stehen in Jonas' Obsidian-Vault (`Projekte/Ebenholz/`) und in den Anweisungen seines Claude-Projekts.

## Worum es geht
- Website des Tattoo-Ateliers **Ebenholz – Atelier & Tattookunst**, Sommerfelder Str. 34, 04299 Leipzig-Stötteritz.
- Ansprechpartner für Änderungen: Jonas (Manager des Ateliers). Haupttätowiererin ist **Eliza Báthory**.
- Live seit 11.12.2026 unter **https://ebenholz.shop** (GitHub Pages, Repo `ebenholz-tattoo/ebenholz-tattoo.github.io`, Branch `main`).
- Ziel der Seite: **mehr Buchungen für die Artists.** Die zwei wichtigsten Wege stehen immer oben in der Kopfzeile: „Zu den Künstlern“ und „Tattoo anfragen“.
- Design „Atelier“: Schwarz und Gold, Fraktur-Logo, Frank Ruhl Libre (seit 23.12.2026) + Inter (lokal in `fonts/`; Playfair kursiv nur noch auf der virtuellen Gutschein-Karte). Kein Baukasten, keine Cookies, kein Tracking.

## Aufbau
| Datei | Zweck |
|---|---|
| `content.json` | **Alle Inhalte** der Startseite: Artists (Residents und Guests), Arbeiten, FAQ, Gutschein, Filmstreifen, Instagram-Kacheln, Studio-Slides, WhatsApp, Mail |
| `content_en.json` | Englische Texte für Artists, FAQ usw. (nach Kurzname `short`) |
| `tools/build.py` | Baut `index.html`, `en/index.html` und `fokus.html` aus `content.json` |
| `tools/i18n_en.py` | Übersetzungspaare DE→EN für feste Texte (`PAIRS`). Fehlt ein Paar, meldet der Build „NICHT übersetzt gefunden“ |
| `tools/version.txt` | Cache-Version für CSS/JS (`?v=`) |
| `style.css` | Ganzes Design. Neue Regeln **unten anhängen**, mit kurzem deutschem Kommentar |
| `impressionen.js` | Filmstreifen (Auto-Lauf, Start bei Sichtbarkeit, Wischen mit Finger/Maus), Slideshows, Kontextmenü auf Videos gesperrt |
| `works.js` | Galerie-Lightbox („Zur Galerie“ auf den Karten) |
| `wachsen.js` | Galerie wächst aus der Artist-Karte, Anfrage-Fenster aus dem Knopf (View Transitions; ältere Browser öffnen normal) |
| `anfrage.js` | Fenster „Tattoo anfragen“ mit den 3 Wegen (Instagram des Artists bevorzugt, Shop-WhatsApp, Mail-Formular über Web3Forms) |
| `guests.js`, `reel.js`, `feed.js`, `anfahrt.js`, `mobile.js` | Gastbesuche, Reel-Player, Instagram-Kacheln, Karte/Anfahrt, Handy-Menü |
| `impressum.html`, `datenschutz.html`, `404.html` | Statische Seiten (Version dort per `sed` mitziehen, siehe unten) |
| `CNAME` | `ebenholz.shop` – nicht löschen |
| `ueber-uns/`, `faq/`, `shop/`, `warenkorb/`, `blog/`, `kontakt/` … | Weiterleitungen alter WordPress-Adressen |
| `media/portrait/` | Kartenbilder der Artists (webp, ca. 860×1070) |
| `media/works/` | Arbeiten je Artist, `kurzname-01.webp` … (webp, 1200 px breit) |
| `media/atelier/` | Bilder für Filmstreifen und Studio-Slides |
| `media/strip-video/` | Videos im Filmstreifen (mp4 480×640, stumm, kurz, mit Poster-`.webp` gleichen Namens) |
| `media/insta/` | Instagram-Kacheln (Bild/Video) |

### Wichtige Felder in `content.json`
- `artists[]`: `name`, `short`, `styles`, `text`, `image`, `alt`, `instagram`, optional `website`/`email` (eigene Kontaktwege), `status`, `works[]` (`image`, `alt`, `w`, `h`), `guest: true` für Gäste, `visits[]` (`from`/`to` ISO-Datum) für Gastbesuche.
- Bildausschnitt der Karte: `focus`/`zoom` (Rechner) und `focus_m`/`zoom_m` (Handy), z. B. `"focus": "16% 13%", "zoom": 1.21`. Werkzeug dafür: `fokus.html` (wird mitgebaut).
- `impressionen[]`: Filmstreifen-Bilder (`image`, `alt`, `w`, `h`, `tag`).
- `strip_videos[]`: Filmstreifen-Videos (`video`, `poster`, `alt`, `artist`). `artist` erscheint als Beschriftung („03 ▸ KIM“), ohne Artist steht „Ebenholz-Vibes“.
- `strip_manual`: feste Reihenfolge der ersten Bilder in beiden Streifen (`oben`/`unten`), danach sortiert `strip_order()` automatisch (Hoch-/Querformat abwechselnd, alle 3 Bilder ein Video).
- `gutschein`: SumUp- und PayPal-Link + Text. `whatsapp`, `email`, `instagram`, `faq[]`.

## Arbeitsablauf bei jeder Änderung
1. `git pull` im Repo.
2. Inhalte in `content.json` (und ggf. `content_en.json`) ändern, Design in `style.css`, Verhalten in den `.js`-Dateien.
3. Neue Bilder: nach `webp` wandeln (Arbeiten 1200 px breit, Qualität ~82), sprechender Dateiname, `alt`-Text auf Deutsch (wer, was, wo am Körper, „gestochen von …“), `w`/`h` eintragen.
4. Bei CSS/JS-Änderungen Version hochzählen:
   ```bash
   v=$(($(cat tools/version.txt)+1)); echo $v > tools/version.txt
   sed -i -E "s/style\.css\?v=[0-9]+/style.css?v=$v/" impressum.html datenschutz.html 404.html vorschau-polaroid.html
   ```
5. Bauen: `python3 tools/build.py` → muss mit „en/index.html gebaut“ enden, ohne „NICHT übersetzt“. Neue feste Texte als Paar in `tools/i18n_en.py` ergänzen.
6. `tools/__pycache__` nicht mit committen (`git checkout tools/__pycache__`).
7. Testen mit Playwright gegen `python3 -m http.server 8765`:
   - Handy: Viewport 390×844, `is_mobile`, `has_touch`. Rechner: 1440×900, dazu 1000 px (Tablet).
   - Keine `pageerror`, keine kaputten Bilder, Screenshot der geänderten Stelle ansehen.
   - Touch-Gesten auf Chromium per CDP `Input.dispatchTouchEvent` prüfen (Maus allein reicht nicht, siehe Filmstreifen-Fehler vom 11.12.2026).
8. Commit (deutsche Nachricht) und Push:
   ```bash
   git -c push.negotiate=true push -q origin main
   ```
   Commit-Nachrichten enden mit `Co-Authored-By: Claude <noreply@anthropic.com>`.
9. Nach 1–3 Minuten live prüfen: `curl -s "https://ebenholz.shop/?nc=$RANDOM" | grep …`.
10. Statuszeile in Jonas' Obsidian-Vault anhängen: `Projekte/Ebenholz/Website Ebenholz.md` (Format `- TT.MM.JJJJ: …`).

## Feste Regeln (von Jonas)
- Schreibweisen: **Blackwork** (nie „Blackword“), **Xia** (nicht „Shia“), **Eliza Báthory**, „Ebenhølz“ nur auf Instagram.
- Links immer vollständig mit `https://`.
- Die Shop-WhatsApp (+49 177 8033553) ist 24/7: nirgends schreiben, dass das Atelier gerade geschlossen oder nicht erreichbar ist. Anrufe gehen nicht, nur schreiben.
- Anfragen: Weg über das Instagram des Artists ist bevorzugt, dann Shop-WhatsApp, dann Mail.
- Artists mit eigener Website/Mail (Felder `website`/`email` im Artist, derzeit Marlen mit Website + Mail, Coco nur mit Mail): Im Anfrage-Fenster erscheint ihre Website, und statt des Formulars (Web3Forms geht immer an die Shop-Mail) ein direkter Mail-Link an ihre Adresse. Die Shop-WhatsApp bleibt.
- Nur Tattoos, auch Cover-ups – keine Piercings.
- Videos nicht herunterladbar machen (kein Kontextmenü, `controlslist="nodownload"`).
- Keine Cookies, kein Tracking, keine externen Schriften/Skripte ohne Rücksprache (Datenschutz).
- DNS-Einträge der Domain (vor allem alles rund um Mail) nie anfassen.
- Keine Kundendaten, Backups oder Zugangsdaten ins Repo.
- Nur ändern, was gefragt ist. Auffälliges ansprechen statt still mitkorrigieren. Annahmen offen nennen.

## Residents und Guests (Stand 12.12.2026)
- Residents (9): Eliza, Lilia, Coco, Silvia, Marlen, Bigos Ink, Andi, Stefanie, Xia.
- Guests (8): Gabriela (lebt in Italien, kommt regelmäßig), Roxy (seit Dez. 2026 Guest), Haru, Mila, Penvmbra, vacuum, Niklas, Kim.

## Typische Aufträge
- **„Hier ein neues Bild/Video von X“** → als Arbeit bei X (`works`) oder in den Filmstreifen (`impressionen` / `strip_videos` mit `artist`), Alt-Text schreiben, bauen, testen, pushen. Wenn unklar ist, wohin es soll: kurz fragen.
- **Text eines Artists ändern** → `content.json` (DE) und `content_en.json` (EN) gemeinsam.
- **Artist wechselt Resident ↔ Guest** → `guest` setzen/entfernen und Position in der Liste anpassen.
- **Kartenbild nachjustieren** → `focus`/`zoom` (Rechner) bzw. `focus_m`/`zoom_m` (Handy).
