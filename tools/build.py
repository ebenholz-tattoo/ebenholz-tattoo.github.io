#!/usr/bin/env python3
"""Baut index.html aus content.json. Aufruf: python3 tools/build.py (im Repo-Ordner)."""
import json, html, re, sys, urllib.parse, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
LANG = sys.argv[1] if len(sys.argv) > 1 else "de"
if LANG == "en":
    _en = json.loads((ROOT / "content_en.json").read_text(encoding="utf-8"))
    for _k in ("anfrage_text", "anfrage_text_guest", "google_note"):
        if _k in _en:
            C[_k] = _en[_k]
    if "faq" in _en:
        C["faq"] = [dict(_de, **_x) for _de, _x in zip(C["faq"], _en["faq"])]
    if "gutschein_text" in _en:
        C["gutschein"]["text"] = _en["gutschein_text"]
    for _a in C["artists"]:
        _a.update(_en.get("artists", {}).get(_a["short"], {}))
V = (ROOT / "tools" / "version.txt").read_text().strip() if (ROOT / "tools" / "version.txt").exists() else "1"
PRELOADER_LOGO = (ROOT / "tools" / "logo-linie.svg").read_text(encoding="utf-8").strip()
e = lambda s: html.escape(s or "", quote=True)


def wa_link(artist=None, guest=False):
    if not C["whatsapp"]:
        return "#kontakt"
    if guest and C.get("anfrage_text_guest"):
        text = C["anfrage_text_guest"].replace("{name}", artist)
    else:
        bei = ((" with " if LANG == "en" else " bei ") + artist) if artist else ""
        text = C["anfrage_text"].replace("{bei}", bei)
    return f"https://wa.me/{C['whatsapp']}?text={urllib.parse.quote(text)}"


IG_ICON = '<svg class="ig" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.4" cy="6.6" r="1.2" fill="currentColor"/></svg>'


def ig_handle(url):
    return "@" + url.rstrip("/").split("/")[-1]



REEL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 8.5h18M8 3l3 5.5M14 3l3 5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10 11.5v6l5-3z" fill="currentColor"/></svg>'


def insta_tile(p):
    if p.get("video"):
        media = (f'<video muted loop playsinline preload="none" poster="{e(p["image"])}" aria-hidden="true">'
                 f'<source src="{e(p["video"])}" type="video/mp4"></video>'
                 f'<span class="insta-reel" aria-hidden="true">{REEL_ICON}</span>')
    else:
        media = f'<img src="{e(p["image"])}" alt="{e(p["alt"])}" loading="lazy" width="389" height="389">'
    return (f'<a class="insta-tile{" is-video" if p.get("video") else ""}" href="{e(p["url"])}" target="_blank" rel="noopener" '
            f'aria-label="Instagram-Beitrag: {e(p["alt"])}">{media}<span class="insta-tile-ig" aria-hidden="true">{IG_ICON}</span></a>')


def fhash(path):
    """Kurzer Fingerabdruck einer Datei, damit Browser ausgetauschte Bilder neu laden."""
    import hashlib
    try:
        return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]
    except OSError:
        return "0"

def artist_card(a):
    reel_btn = reel_dlg = ""
    if a.get("reel"):
        rid = "reel-arbeiten-" + re.sub(r"[^a-z0-9]+", "-", a["short"].lower()).strip("-")
        reel_btn = f'<button type="button" class="reel-btn reel-open" data-reel="{rid}" aria-label="Reel von {e(a["short"])} abspielen"><span aria-hidden="true">&#9654;</span> Reel</button>'
        reel_dlg = (f'<dialog class="reel-dlg" id="{rid}" aria-label="Reel von {e(a["name"])}">'
                    f'<button type="button" class="reel-close" aria-label="Schließen">&times;</button>'
                    f'<video controls controlslist="nodownload noremoteplayback" disablepictureinpicture playsinline preload="none" poster="{e(a["reel"]["poster"])}" width="720" height="1280"><source src="{e(a["reel"]["video"])}" type="video/mp4"></video></dialog>')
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
    if True:
        wid = "arbeiten-" + re.sub(r"[^a-z0-9]+", "-", a["short"].lower()).strip("-")
        works_btn = (f'<button type="button" class="btn btn-outline btn-gallery" data-works="{wid}" aria-label="Galerie von {e(a["short"])} öffnen">'
                     f'<svg class="gal-ic" viewBox="0 0 20 20" aria-hidden="true"><rect x="1" y="1" width="8" height="8" rx="1.5"/><rect x="11" y="1" width="8" height="8" rx="1.5"/><rect x="1" y="11" width="8" height="8" rx="1.5"/><rect x="11" y="11" width="8" height="8" rx="1.5"/></svg>'
                     f'<span>Zur Galerie</span><span class="gal-arrow" aria-hidden="true">→</span></button>')
        imgs = "".join(
            f'<figure class="{"quer" if w.get("w", 1200) > w.get("h", 1500) * 1.1 else ""}"><img src="{e(w["image"])}" alt="{e(w["alt"])}" loading="lazy" width="{w.get("w", 1200)}" height="{w.get("h", 1500)}"></figure>'
            for w in a.get("works", []))
        reel_tile = ""
        if a.get("reel"):
            reel_tile = (f'<figure class="reel-tile"><button type="button" class="reel-open" data-reel="reel-{wid}" aria-label="Reel von {e(a["short"])} abspielen">'
                         f'<img src="{e(a["reel"]["poster"])}" alt="Reel: {e(a["short"])} beim Tätowieren im Ebenholz" loading="lazy" width="720" height="1280">'
                         f'<span class="reel-play" aria-hidden="true">&#9654;</span><span class="reel-label">Reel ansehen</span></button></figure>')
        if imgs or reel_tile:
            imgs = reel_tile + imgs
        if not imgs:
            ig_hint = (f' Bis dahin findest du sie auf Instagram: <a href="{e(a["instagram"])}" target="_blank" rel="noopener">{e(ig_handle(a["instagram"]))}</a>.'
                       if a.get("instagram") else "")
            imgs = f'<p class="works-empty">Die Arbeiten von {e(a["short"])} kommen bald hierher.{ig_hint}</p>'
        works_dialog = (f'<dialog class="works" id="{wid}" aria-label="Arbeiten von {e(a["name"])}">'
                        f'<div class="works-head"><div><p class="kicker">Arbeiten von</p><h3>{e(a["name"])}</h3></div>'
                        f'<button type="button" class="works-close" aria-label="Schließen">&times;</button></div>'
                        f'<div class="works-grid">{imgs}</div>'
                        f'<div class="works-foot"><a class="btn btn-gold js-anfrage" data-artist="{e(a["short"])}" href="{e(wa_link(a["short"], a.get("guest", False)))}" target="_blank" rel="noopener">Anfrage an {e(a["short"])}</a></div>'
                        f'</dialog>')
    return f'''
      <article class="card"{(" data-visits='" + e(json.dumps(a["visits"])) + "'") if a.get("visits") else ""}>
        <div class="card-img{" has-reel" if a.get("reel") else ""}"><span class="ci-crop"><img src="{e(a["image"])}?v={fhash(a["image"])}" alt="{e(a["alt"])}" loading="lazy" style="{crop_vars(a)}"></span>{status}{band}{reel_btn}</div>
        <div class="card-body">
          <h3>{e(a["name"])}</h3>
          <p class="styles">{e(a["styles"])}</p>
          <p>{e(a["text"])}</p>
          <div class="card-actions">
            {works_btn}<a class="btn btn-gold js-anfrage" data-artist="{e(a["short"])}" href="{e(wa_link(a["short"], a.get("guest", False)))}" target="_blank" rel="noopener">Anfrage an {e(a["short"])}</a>
          </div>
        </div>{works_dialog}{reel_dlg}
      </article>'''


def strip_order(items, prefix=()):
    """Filmstreifen mischen. Hauptregel (Jonas): immer abwechselnd Tattoo-Arbeit (tag "tattoo") und
    Vibe-Shot (alle anderen tags: arbeit, atelier, detail, halloween …) – Tattoo, Mensch, Tattoo, Mensch …
    Dafür müssen gleich viele Tattoos wie Vibe-Shots drin sein (sonst bricht der Bau mit Hinweis ab).
    Zusätzlich (auch über das Ende zurück zum Anfang):
    - nie zwei Querformate nebeneinander, höchstens drei Hochformate am Stück
    - Vibe-Gruppen (z. B. halloween) und zwei Arbeiten desselben Artists möglichst gleichmäßig verteilt
    Viele Zufallsversuche mit festem Startwert (immer gleiches Ergebnis), der gleichmäßigste gültige gewinnt.
    prefix: die ersten Bilder, von Jonas per Hand festgelegt. Die bleiben genau so (auch wenn sie eine Regel
    brechen); nur der Rest danach wird nach den Regeln sortiert und setzt den Wechsel passend fort."""
    import random
    tag = lambda x: x.get("tag", "sonst")
    land = lambda x: x.get("w", 1) > x.get("h", 1)
    prefix = list(prefix)
    pre_ids = {id(x) for x in prefix}
    rest = [x for x in items if id(x) not in pre_ids]
    tats = [x for x in rest if tag(x) == "tattoo"]
    vibes = [x for x in rest if tag(x) != "tattoo"]
    tat_first = not prefix or tag(prefix[-1]) != "tattoo"
    if len(tats) != len(vibes):
        raise SystemExit(f"Filmstreifen: {len(tats)} Tattoos, aber {len(vibes)} Vibe-Shots – für Tattoo/Vibe im Wechsel müssen es gleich viele sein")
    n = len(items)
    if n < 4:
        return list(items)

    P = len(prefix)

    def valid_ring(seq):
        for i in range(n):
            if all((i + k) % n < P for k in range(2)):
                continue  # Paar liegt ganz in Jonas' Handauswahl
            a, b = seq[i], seq[(i + 1) % n]
            if land(a) and land(b):
                return False
            if all((i + k) % n < P for k in range(4)):
                continue
            if not any(land(seq[(i + k) % n]) for k in range(4)):
                return False
        return True

    def spread(seq, key):
        pos = {}
        for i, x in enumerate(seq):
            k = key(x)
            if k:
                pos.setdefault(k, []).append(i)
        m = len(seq); cost = 0.0
        for ps in pos.values():
            if len(ps) < 2:
                continue
            ideal = m / len(ps)
            gaps = [(ps[(k + 1) % len(ps)] - ps[k]) % m for k in range(len(ps))]
            cost += sum((g - ideal) ** 2 for g in gaps) / len(ps)
        return cost

    def tag_runs(seq):  # gleiche Vibe-Gruppe direkt hintereinander (im Vibe-Takt) vermeiden
        return sum(1 for i in range(len(seq)) if tag(seq[i]) == tag(seq[(i + 1) % len(seq)]))

    rng = random.Random(1312)
    best, best_cost = None, None
    for attempt in range(6000):
        v = vibes[:]; t = tats[:]
        rng.shuffle(v); rng.shuffle(t)
        seq = list(prefix)
        for a_, b_ in (zip(t, v) if tat_first else zip(v, t)):
            seq += [a_, b_]
        if not valid_ring(seq):
            continue
        c = tag_runs(v) * 50 + spread(v, tag) + 0.5 * spread(t, lambda x: x.get("artist"))
        if best is None or c < best_cost:
            best, best_cost = seq, c
    if best is None:
        raise SystemExit("Filmstreifen: keine gültige Reihenfolge gefunden – Hoch-/Querformat-Mix prüfen")
    return best

SV = C.get("strip_videos", [])
_IMP = {x["image"]: x for x in C.get("impressionen", [])}
_VID = {x["video"]: x for x in SV}


def manual_head(key):
    """Handauswahl aus content.json → [("img", x) / ("vid", x)]."""
    head = []
    for pth in C.get("strip_manual", {}).get(key, []):
        if pth in _IMP:
            head.append(("img", _IMP[pth]))
        elif pth in _VID:
            head.append(("vid", _VID[pth]))
        else:
            raise SystemExit(f"strip_manual[{key}]: {pth} gibt es nicht in impressionen/strip_videos")
    return head


HEAD_TOP, HEAD_BOT = manual_head("oben"), manual_head("unten")
STRIP_TOP = strip_order(C.get("impressionen", []), [x for k, x in HEAD_TOP if k == "img"])
STRIP = strip_order(C.get("impressionen", []), [x for k, x in HEAD_BOT if k == "img"])

def crop_vars(a):
    """Bildausschnitt der Karte: focus/zoom für den Rechner, focus_m/zoom_m fürs Handy (fehlt es, gilt der Rechner-Wert)."""
    fx, fy = (a.get("focus") or "50% 50%").split()
    mx, my = (a.get("focus_m") or a.get("focus") or "50% 50%").split()
    z, zm = a.get("zoom", 1), a.get("zoom_m", a.get("zoom", 1))
    return f"--fx:{fx};--fy:{fy};--z:{z};--fxm:{mx};--fym:{my};--zm:{zm}"


VIBE = "Ebenholz-Vibes"  # Filmstreifen-Beschriftung für alles ohne Artist


def filmstrip(items, extra="", label="Eindrücke aus dem Atelier", eager=False, videos=None, every=3, head=()):
    """Ein Filmstreifen; nach jedem `every`-ten Bild läuft ein Video-Frame (3:4, stumm, Schleife, spielt nur wenn sichtbar)."""
    dec = ' fetchpriority="high"' if eager else ''
    videos = videos or []
    # Handauswahl vorne übernehmen; danach nach jedem `every`-ten Bild ein Video, zuerst die noch nicht gezeigten
    seq = list(head)
    shown = {id(x) for k, x in head}
    vq = [v for v in videos if id(v) not in shown] + [v for v in videos if id(v) in shown]
    since = 0
    for k, x in reversed(seq):
        if k == "vid":
            break
        since += 1
    vi = 0
    for x in items[sum(1 for k, _ in head if k == "img"):]:
        if videos and since >= every:
            seq.append(("vid", vq[vi % len(vq)])); vi += 1; since = 0
        seq.append(("img", x)); since += 1
    rev = "fs-rev" in extra
    if rev:
        # oberer Streifen läuft nach rechts: Platz 1 steht beim Laden ganz rechts, danach kommen 2, 3 … von links nach
        seq.reverse()
    def frame(i, kind, x, k):
        if kind == "vid":
            return (f'<figure class="fs-frame fs-video" data-n="{i + 1}" data-artist="{e(x.get("artist", VIBE))}"><video class="js-autoplay" muted loop playsinline preload="none" '
                    f'poster="{e(x["poster"])}" width="480" height="640"{" aria-hidden=\"true\"" if k else f" aria-label=\"{e(x['alt'])}\""}>'
                    f'<source src="{e(x["video"])}" type="video/mp4"></video></figure>')
        art = f' data-artist="{e(x.get("artist", VIBE))}"' 
        return (f'<figure class="fs-frame" data-n="{i + 1}"{art}><img src="{e(x["image"])}" alt="{"" if k else e(x["alt"])}" width="{x["w"]}" height="{x["h"]}" '
                f'decoding="async"{dec if ((i >= len(seq) - 8 if rev else i < 4) and not k) else ""}></figure>')
    sets = "".join(f'<div class="fs-set"{" aria-hidden=\"true\"" if k else ""}>' + "".join(frame(i, kind, x, k) for i, (kind, x) in enumerate(seq)) + '</div>' for k in (0, 1))
    return f'<section class="impressionen filmstrip{extra}" aria-label="{label}">\n  <div class="fs-track">{sets}</div>\n</section>'



def imp_slide(i, x):
    lazy = "" if i == 0 else 'loading="lazy" '
    if x.get("pair"):
        imgs = "".join(f'<img src="{e(y["image"])}" alt="{e(y["alt"])}" {lazy}width="1000" height="1500" style="object-position:{e(y.get("pos", "50% 40%"))}">' for y in x["pair"])
        return f'<figure class="imp-slide pair{" on" if i == 0 else ""}">{imgs}</figure>'
    return (f'<figure class="imp-slide{" on" if i == 0 else ""}"><img src="{e(x["image"])}" alt="{e(x["alt"])}" {lazy}width="1800" height="1200" '
            f'style="object-position:{e(x.get("pos", "50% 50%"))}"></figure>')


def faq_item(f):
    return f'''
      <details>
        <summary>{e(f["q"])}</summary>
        <p>{e(f["a"])}</p>{faq_btns(f)}
      </details>'''


def faq_btns(f):
    if not f.get("buttons"):
        return ""
    out = []
    for b in f["buttons"]:
        if b.get("anfrage"):
            out.append(f'<a class="btn btn-outline js-anfrage" href="{e(wa_link())}" target="_blank" rel="noopener">{e(b["label"])}</a>')
        else:
            out.append(f'<a class="btn btn-gold" href="{e(b["href"])}">{e(b["label"])}</a>')
    return '<div class="faq-btns">' + "".join(out) + '</div>'



SHOWN = [a for a in C["artists"] if C.get("preview") or not a.get("placeholder")]
ANFRAGE_DATA = {
    "key": C.get("web3forms_key", ""),
    "email": C["email"],
    "general": {"wa": wa_link(), "ig": "https://ig.me/m/" + ig_handle(C["instagram"])[1:], "ig_name": ig_handle(C["instagram"])},
    "artists": {a["short"]: {"name": a["name"], "wa": wa_link(a["short"], a.get("guest", False)),
                             "ig": ("https://ig.me/m/" + ig_handle(a["instagram"])[1:]) if a.get("instagram") else "",
                             "ig_name": ig_handle(a["instagram"]) if a.get("instagram") else "",
                             # eigene Website / eigene Mail des Artists (z. B. Marlen): dann Mail direkt an sie statt Formular an info@
                             "web": a.get("website", ""), "mail": a.get("email", "")} for a in SHOWN},
}
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'
STARS = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg><svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg><svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg><svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg><svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg>'
MAIL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m4 7 8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
WEB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3Z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
artist_opts = '<option value="">Egal / lasst mich beraten</option>' + "".join(f'<option value="{e(a["short"])}">{e(a["name"])}</option>' for a in SHOWN)
_guests = [a for a in C["artists"] if a.get("guest") and (C.get("preview") or not a.get("placeholder"))]
MONTHS = (["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sep.", "Okt.", "Nov.", "Dez."] if LANG != "en"
          else ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])

def next_visit(a, today):
    vs = sorted((v for v in a.get("visits", []) if v["to"] >= today), key=lambda v: v["from"])
    return vs[0] if vs else None

def visit_label(v, today):
    import datetime as _dt
    f, t = (_dt.date.fromisoformat(v["from"]), _dt.date.fromisoformat(v["to"]))
    if LANG == "en":
        rng = (f"{MONTHS[f.month-1]} {f.day}–{t.day}" if f.month == t.month else f"{MONTHS[f.month-1]} {f.day} – {MONTHS[t.month-1]} {t.day}")
        return f"In the studio now · until {MONTHS[t.month-1]} {t.day}" if v["from"] <= today else rng
    rng = (f"{f.day}.–{t.day}. {MONTHS[f.month-1]}" if f.month == t.month else f"{f.day}. {MONTHS[f.month-1]} – {t.day}. {MONTHS[t.month-1]}")
    return f"Jetzt im Studio · bis {t.day}. {MONTHS[t.month-1]}" if v["from"] <= today else rng

import datetime as _dt
_today = _dt.date.today().isoformat()
_next = sorted([a for a in _guests if next_visit(a, _today)], key=lambda a: next_visit(a, _today)["from"])
_rest = [a for a in _guests if a not in _next]

def guest_card(a):
    html = artist_card(a).replace('<article class="card"', f'<article data-order="{_guests.index(a)}" class="card"', 1)
    v = next_visit(a, _today)
    if v:
        html = html.replace('<span class="status status-guest">Guest Artist</span>',
                            f'<span class="status status-guest status-date">{e(visit_label(v, _today))}</span>', 1)
        html = html.replace('class="card"', 'class="card is-next"', 1)
    return html

GUESTS = (f'''
<section id="guests" class="band guests-band">
  <div class="wrap">
    <p class="kicker center">Guest Artists</p>
    <h2 class="center">Zu Gast im Ebenholz</h2>
    <h3 class="guests-sub js-guests-next-h"{"" if _next else " hidden"}>Als Nächstes bei uns</h3>
    <div class="cards js-guests-next">{"".join(guest_card(a) for a in _next)}
    </div>
    <h3 class="guests-sub js-guests-rest-h"{"" if (_next and _rest) else " hidden"}>Immer wieder zu Gast</h3>
    <div class="cards js-guests-rest">{"".join(guest_card(a) for a in _rest)}
    </div>
  </div>
</section>
''' if _guests else "")

ANFRAGE_DIALOG = f"""
<dialog class="anfrage" id="anfrage" aria-labelledby="anfrage-title">
  <div class="works-head"><div><p class="kicker">Tattoo-Anfrage</p><h3 id="anfrage-title">Anfrage ans Ebenholz</h3></div>
  <button type="button" class="works-close" aria-label="Schließen">&times;</button></div>
  <div class="anfrage-body">
    <p class="muted anfrage-intro">Wie möchtest du uns erreichen?</p>
    <div class="wege">
      <a class="weg" id="weg-ig" href="{e(ANFRAGE_DATA['general']['ig'])}" target="_blank" rel="noopener">{IG_ICON}<span><strong>Instagram-Nachricht</strong><small id="weg-ig-text">Schreib {e(ig_handle(C["instagram"]))} direkt an. Das geht am schnellsten, so hast du den direkten Draht zu uns.</small></span></a>
      <a class="weg" id="weg-wa" href="{e(wa_link())}" target="_blank" rel="noopener">{WA_ICON}<span><strong>WhatsApp</strong><small id="weg-wa-text">Hier landest du bei unserer Shop-WhatsApp, wir helfen dir weiter.</small></span></a>
      <a class="weg" id="weg-web" href="#" target="_blank" rel="noopener" hidden>{WEB_ICON}<span><strong>Website</strong><small id="weg-web-text"></small></span></a>
      <a class="weg" id="weg-mail-direkt" href="#" hidden>{MAIL_ICON}<span><strong>Mail</strong><small id="weg-mail-direkt-text"></small></span></a>
      <button type="button" class="weg" id="weg-mail">{MAIL_ICON}<span><strong>Formular per Mail</strong><small>Lieber per Mail? Das kommt bei unserem {e(C["email"])} an.</small></span></button>
    </div>
    <form id="anfrage-form" class="anfrage-form" hidden novalidate>
      <div class="f-row">
        <label>Name*<input name="name" required autocomplete="name"></label>
        <label>E-Mail*<input name="email" type="email" required autocomplete="email"></label>
      </div>
      <div class="f-row">
        <label>Telefon (optional)<input name="telefon" type="tel" autocomplete="tel"></label>
        <label>Bei wem?<select name="artist">{artist_opts}</select></label>
      </div>
      <label>Motiv-Idee*<textarea name="motiv" rows="3" required placeholder="Was schwebt dir vor? Stil, Elemente, Bedeutung …"></textarea></label>
      <div class="f-row">
        <label>Stelle am Körper<input name="stelle" placeholder="z. B. Unterarm innen"></label>
        <label>Größe (ca. cm)<input name="groesse" placeholder="z. B. 10 × 15"></label>
      </div>
      <div class="f-row">
        <label>Farbe<select name="farbe"><option value="">Weiß ich noch nicht</option><option>Farbig</option><option>Black/Grey</option></select></label>
        <label>Dein erstes Tattoo?<select name="erstes"><option value="">Keine Angabe</option><option>Ja</option><option>Nein</option></select></label>
      </div>
      <label>Noch etwas?<textarea name="nachricht" rows="2" placeholder="Wunschzeitraum, Fragen …"></textarea></label>
      <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
      <p class="f-note">Referenzbilder kannst du uns nach dem Absenden per WhatsApp oder an {e(C["email"])} schicken. Wir nutzen deine Angaben nur, um deine Anfrage zu beantworten (<a href="datenschutz.html">Datenschutz</a>).</p>
      <p class="f-error" id="anfrage-error" hidden></p>
      <button class="btn btn-gold" type="submit" id="anfrage-send">Anfrage absenden</button>
    </form>
    <div class="anfrage-ok" id="anfrage-ok" hidden><p class="kicker">Danke!</p><p>Deine Anfrage ist bei uns angekommen. Wir melden uns so bald wie möglich bei dir.</p></div>
  </div>
</dialog>
<script type="application/json" id="anfrage-data">{json.dumps(ANFRAGE_DATA, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="anfrage.js?v={V}" defer></script>"""

g = C["gutschein"]
if g["sumup"] or g["paypal"]:
    gbtn = ""
    if g["paypal"]:
        gbtn += f'<a class="btn btn-dark btn-pay" href="{e(g["paypal"])}" target="_blank" rel="noopener"><span>Mit PayPal zahlen</span><small>Betrag frei wählbar · auch Später bezahlen, Apple Pay, Kredit- oder Debitkarte</small></a>'
    if g["sumup"]:
        gbtn += f'<a class="btn btn-outline-dark btn-pay" href="{e(g["sumup"])}" target="_blank" rel="noopener"><span>Mit SumUp zahlen</span><small>online per Karte, feste Beträge von 50 bis 300 €</small></a>'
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
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="dark">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ebenholz – Tattoo Atelier in Leipzig-Stötteritz</title>
<meta name="description" content="Ebenholz – Atelier und Tattookunst in Leipzig-Stötteritz. Blackwork, Dark Art, Neo-Traditional, Fineline und mehr. Individuelle Motive, Anfrage per WhatsApp, Gutscheine online.">
{robots}
<link rel="canonical" href="https://ebenholz.shop/{"en/" if LANG == "en" else ""}">
<link rel="alternate" hreflang="de" href="https://ebenholz.shop/">
<link rel="alternate" hreflang="en" href="https://ebenholz.shop/en/">
<meta property="og:type" content="website">
<meta property="og:title" content="Ebenholz – Tattoo Atelier in Leipzig">
<meta property="og:description" content="Willkommen im Ebenholz. Hier kannst du sein, wie du bist.">
<meta property="og:image" content="https://ebenholz.shop/media/og.jpg">
<meta property="og:url" content="https://ebenholz.shop/">
<meta name="theme-color" content="#0e0c0b">
<link rel="icon" type="image/png" href="media/favicon-48.png">
<link rel="apple-touch-icon" href="media/apple-touch-icon.png">
<link rel="preload" href="fonts/frank-ruhl-libre-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css?v={V}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
<script>(function(){{var h=document.documentElement,auf;h.classList.add('is-loading');window.torAuf=function(){{if(auf)return;auf=1;if(matchMedia('(prefers-reduced-motion:reduce)').matches){{h.classList.remove('is-loading');return}}var t=[].filter.call(document.querySelectorAll('.site-header,main>*'),function(x){{var b=x.getBoundingClientRect();if(b.bottom<=0||b.top>=innerHeight)return;x.style.transformOrigin='50% '+(innerHeight/2-b.top)+'px';x.classList.add('naeher');return true}});requestAnimationFrame(function(){{requestAnimationFrame(function(){{h.classList.add('is-opening');h.classList.remove('is-loading');setTimeout(function(){{h.classList.remove('is-opening');t.forEach(function(x){{x.style.transformOrigin='';x.classList.remove('naeher')}})}},1550)}})}})}};setTimeout(window.torAuf,3500)}})();</script>
</head>
<body>
<div class="preloader" aria-hidden="true"><div class="preloader-tor"><div class="preloader-fluegel">{PRELOADER_LOGO}</div><div class="preloader-fluegel"></div></div></div>
<script>(function(f){{f[1].appendChild(f[0].firstElementChild.cloneNode(true))}})(document.querySelectorAll('.preloader-fluegel'));</script>
<a class="skip" href="#main">Zum Inhalt</a>
<header class="site-header">
  <button type="button" class="menu-toggle" aria-expanded="false" aria-controls="hauptmenue" aria-label="Menü öffnen"><span></span><span></span><span></span></button>
  <a class="logo" href="#top" aria-label="Ebenholz – zur Startseite"><img src="media/logo-fraktur-240.webp" srcset="media/logo-fraktur-240.webp 1x, media/logo-fraktur-480.webp 2x" alt="Ebenholz – Atelier &amp; Tattookunst" width="140" height="80"></a>
  <nav id="hauptmenue" aria-label="Hauptmenü">
    <a href="#artists">Artists</a>
    <a href="#instagram">Instagram</a>
    <a href="#studio">Studio</a>
    <a href="#gutschein">Gutschein</a>
    <a href="#faq">FAQ</a>
    <a href="#anfahrt">Anfahrt</a>
    <a href="#kontakt">Kontakt</a>
  </nav>
  <div class="header-right">
    <div class="lang-switch" role="group" aria-label="Sprache / Language"><a href="{"../" if LANG == "en" else "./"}" lang="de" hreflang="de"{' aria-current="true"' if LANG == "de" else ""}>DE</a><a href="{"./" if LANG == "en" else "en/"}" lang="en" hreflang="en"{' aria-current="true"' if LANG == "en" else ""}>EN</a></div>
    <a class="ig-pill" href="{e(C["instagram"])}" target="_blank" rel="noopener" aria-label="Ebenholz auf Instagram: {e(ig_handle(C["instagram"]))}">{IG_ICON}<span class="ig-pill-handle">{e(ig_handle(C["instagram"]))}</span></a>
    <div class="header-ctas"><a class="btn btn-outline header-artists" href="#artists">Zu den Künstlern</a><a class="btn btn-gold header-cta js-anfrage" href="{e(wa_link())}" target="_blank" rel="noopener">Tattoo anfragen</a></div>
  </div>
</header>

<main id="main">
{filmstrip(STRIP_TOP, " fs-top fs-rev", "Arbeiten und Eindrücke aus dem Atelier", True, SV[len(SV) // 2:] + SV[:len(SV) // 2], head=HEAD_TOP)}

<section id="top" class="hero wrap">
  <div class="hero-text">
    <p class="kicker">Atelier &amp; Tattookunst · Leipzig-Stötteritz</p>
    <h1>Willkommen im Ebenholz.<span class="h1-line">Hier kannst du sein, wie du bist.</span></h1>
    <p class="lead">Blackwork, Realismus, Traditional, Illustrative, Fineline und vieles mehr. Individuelle Motive, gestochen nach deinen Wünschen und den höchsten Hygienestandards.</p>
    <div class="actions">
      <a class="btn btn-gold btn-lg" href="#artists">Zu den Künstlern</a>
      <a class="btn btn-outline btn-lg js-anfrage" href="{e(wa_link())}" target="_blank" rel="noopener">Tattoo anfragen</a>
      <a class="btn btn-outline btn-lg" href="#gutschein">Gutschein kaufen</a>
    </div>
    <a class="ig-hero" href="{e(C["instagram"])}" target="_blank" rel="noopener">
      <span class="ig-hero-icon">{IG_ICON}</span>
      <span class="ig-hero-text"><span class="ig-hero-title">Folge uns auf Instagram</span><span class="ig-hero-sub">{e(ig_handle(C["instagram"]))} · Bleib auf dem Laufenden bei Ebenholz</span></span>
    </a>
  </div>
</section>

{filmstrip(STRIP, videos=SV, head=HEAD_BOT)}

<section id="artists" class="band">
  <div class="wrap">
    <p class="kicker center">Resident Artists</p>
    <h2 class="center">Finde den Artist, der zu dir passt</h2>
    <div class="cards">{"".join(artist_card(a) for a in C["artists"] if not a.get("guest") and (C.get("preview") or not a.get("placeholder")))}
    </div>
  </div>
</section>
{GUESTS}
<section id="instagram" class="wrap insta">
  <div class="insta-head">
    <div>
      <p class="kicker">Bleib auf dem Laufenden bei Instagram</p>
      <h2>News aus dem Atelier</h2>
    </div>
    <a class="ig-follow" href="{e(C["instagram"])}" target="_blank" rel="noopener"><span class="ig-follow-icon">{IG_ICON}</span><span class="ig-follow-text"><strong>Folgen</strong><span>{e(ig_handle(C["instagram"]))}</span></span></a>
  </div>
  <div class="insta-grid">{"".join(insta_tile(p) for p in C.get("instagram_feed", []))}</div>
</section>

<section id="studio" class="split wrap">
  <div class="studio-show js-slideshow" data-interval="3500" aria-label="Bilder aus dem Studio">{"".join(f'<img class="ss-slide{" on" if i == 0 else ""}" src="{e(x["image"])}" alt="{e(x["alt"])}" loading="lazy" width="1000" height="1333" style="object-position:{e(x.get("pos", "50% 50%"))}">' for i, x in enumerate(C.get("studio_slides", [])))}</div>
  <div>
    <p class="kicker">Das Studio</p>
    <h2>Mit Liebe gewachsen. Nichts von der Stange.</h2>
    <p class="muted">Unser Atelier haben wir über Jahre mit viel Liebe aufgebaut, Stück für Stück. Hier sollst du dich wohlfühlen, hier wirst du mit deinen Ideen ernst genommen, und Individualität wird bei uns großgeschrieben.</p>
    <div class="values">
      <div><h3>Du bist willkommen.</h3><p>Unabhängig von Geschlecht, Herkunft, Sprache, Glaube oder sexueller Orientierung. Wir stehen klar gegen Nazis und jede Form von Faschismus. #SafeSpace</p></div>
      <div><h3>Vegan und nachhaltig.</h3><p>Wir arbeiten mit veganen und tierversuchsfreien Produkten. Auch alle Süßigkeiten und Getränke, die wir dir anbieten, sind vegan.</p></div>
      <div><h3>Getränke-Flatrate.</h3><p>Wenn du bei uns tätowiert wirst, sind Kaffee, Tee und Softdrinks für dich frei, so viel du magst.</p></div>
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
    <video class="gutschein-video js-autoplay" muted loop playsinline preload="none" poster="media/video/teatime.webp" width="720" height="900" aria-label="Tee wird im Atelier eingegossen, zwischen Kerzen und Teeservice"><source src="media/video/teatime.mp4" type="video/mp4"></video>
  </div>
</section>

<section id="faq" class="wrap narrow">
  <div class="g-wrap">
    <a class="g-badge" href="{e(C["google_reviews_url"])}" target="_blank" rel="noopener" aria-label="Unsere Bewertungen auf Google ansehen">
      <span class="g-score">{e(C["google_score"])}</span>
      <span class="g-text"><span class="g-stars" aria-hidden="true">{STARS}</span><span class="g-sub">{e(C["google_note"])}</span></span>
      <span class="g-arrow" aria-hidden="true">&#8599;</span>
    </a>
  </div>
  <h2 class="center">Häufige Fragen</h2>
  <div class="faq">{"".join(faq_item(f) for f in C["faq"])}
  </div>
</section>

<section class="guest">
  <div class="wrap guest-split">
    <img src="media/atelier/n8.webp" alt="Guest Artist Haru tätowiert im Ebenholz" loading="lazy" width="1000" height="1500">
    <div>
      <p class="guest-title">Lust auf einen Guestspot?</p>
      <p class="muted">Du tätowierst und möchtest als Gast bei uns arbeiten? Schreib uns eine Nachricht.</p>
      <a class="btn btn-outline" href="mailto:{e(C["email"])}?subject=Guestspot">Guestspot anfragen</a>
    </div>
  </div>
</section>

<section id="anfahrt" class="wrap anfahrt">
  <p class="kicker">So findest du uns</p>
  <h2>Anfahrt</h2>
  <div class="anf-grid">
    <div class="anf-card">
      <p class="anf-label">Adresse</p>
      <p class="anf-addr">Ebenholz<br>Sommerfelder Str. 34<br>04299 Leipzig-Stötteritz</p>
      <p class="anf-stop"><span class="anf-dot" aria-hidden="true"></span>Nächste Haltestelle: <strong>Kolmstraße</strong> · Straßenbahn 4 · Bus 74</p>
      <div class="anf-btns">
        <a class="btn btn-gold" href="https://www.google.com/maps/search/?api=1&amp;query=Ebenholz+Tattoo+Sommerfelder+Stra%C3%9Fe+34+04299+Leipzig" target="_blank" rel="noopener">In Google Maps öffnen</a>
        <a class="btn btn-outline" href="https://www.google.com/maps/dir/?api=1&amp;destination=Sommerfelder+Stra%C3%9Fe+34+04299+Leipzig" target="_blank" rel="noopener">Route planen</a>
      </div>
    </div>
    <div class="anf-tabs">
      <div class="anf-tablist" role="tablist" aria-label="Anreise">
        <button type="button" role="tab" id="tab-bahn" aria-controls="anf-bahn" aria-selected="true">Bahn</button>
        <button type="button" role="tab" id="tab-bus" aria-controls="anf-bus" aria-selected="false" tabindex="-1">Bus</button>
        <button type="button" role="tab" id="tab-auto" aria-controls="anf-auto" aria-selected="false" tabindex="-1">Auto</button>
      </div>
      <div class="anf-panel" role="tabpanel" id="anf-bahn" aria-labelledby="tab-bahn">
        <ol class="anf-steps">
          <li><strong>Straßenbahn 4</strong> Richtung Stötteritz bis zur Haltestelle <strong>Kolmstraße</strong>.</li>
          <li><strong>Mit der S-Bahn</strong> (z. B. S1) bis <strong>Leipzig-Stötteritz</strong>, dort in die Straßenbahn 4 Richtung Stötteritz umsteigen und bis <strong>Kolmstraße</strong> fahren.</li>
          <li>Ab Kolmstraße sind es ca. 2 Minuten zu Fuß bis zur Sommerfelder Str. 34.</li>
        </ol>
      </div>
      <div class="anf-panel" role="tabpanel" id="anf-bus" aria-labelledby="tab-bus" hidden>
        <ol class="anf-steps">
          <li><strong>Buslinie 74</strong> bis zur Haltestelle <strong>Kolmstraße</strong>.</li>
          <li>Ab Kolmstraße sind es ca. 2 Minuten zu Fuß bis zur Sommerfelder Str. 34.</li>
        </ol>
      </div>
      <div class="anf-panel" role="tabpanel" id="anf-auto" aria-labelledby="tab-auto" hidden>
        <ol class="anf-steps">
          <li>Ins Navi: <strong>Sommerfelder Str. 34, 04299 Leipzig</strong>.</li>
          <li>Parken: Eigene Parkplätze können wir leider nicht garantieren, in der Regel findest du aber immer etwas in der Nähe.</li>
        </ol>
      </div>
      <p class="anf-note">Aktuelle Fahrzeiten findest du bei den <a href="https://www.l.de/" target="_blank" rel="noopener">Leipziger Verkehrsbetrieben</a>.</p>
    </div>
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
{ANFRAGE_DIALOG}
<script src="wachsen.js?v={V}" defer></script>
<script src="works.js?v={V}" defer></script>
<script src="guests.js?v={V}" defer></script>
<script src="mobile.js?v={V}" defer></script>
<script src="reel.js?v={V}" defer></script>
<script src="anfahrt.js?v={V}" defer></script>
<script src="impressionen.js?v={V}" defer></script>
<script src="feed.js?v={V}" defer></script>
<script>(function(){{var t0=Date.now();function done(){{setTimeout(window.torAuf,Math.max(0,1750-(Date.now()-t0)))}}if(document.readyState==='complete')done();else addEventListener('load',done);}})();</script>
</body>
</html>
'''
if LANG == "en":
    sys.path.insert(0, str(ROOT / "tools"))
    from i18n_en import translate
    page, _missing = translate(page)
    for _a in ("src", "href", "srcset", "poster"):
        page = re.sub(_a + r'="(?!https?:|mailto:|tel:|#|\.\./|\./|data:|//)', _a + '="../', page)
    page = re.sub(r'(srcset="[^"]*)', lambda m: re.sub(r', (media/)', r', ../\1', m.group(1)), page)
    page = page.replace('og:url" content="https://ebenholz.shop/"', 'og:url" content="https://ebenholz.shop/en/"')
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "index.html").write_text(page, encoding="utf-8")
    print("en/index.html gebaut" + (", NICHT übersetzt gefunden: " + str(_missing) if _missing else ""))
    sys.exit(0)
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html gebaut, Version", V)
import subprocess
subprocess.run([sys.executable, __file__, "en"], check=True)


# ---------- Fokus-Werkzeug (nicht verlinkt, noindex) ----------
_fk = [{"name": a["short"], "img": a["image"], "focus": a.get("focus", "50% 50%")} for a in C["artists"]]
FOKUS = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Bildausschnitt der Artist-Karten</title>
<link rel="stylesheet" href="style.css?v=__V__">
<style>
body{padding:32px 20px 80px}.fk-head{max-width:1200px;margin:0 auto 24px}.fk-head p{color:var(--muted);max-width:760px}
.fk-grid{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:18px}
.fk-item{background:var(--bg2);border:1px solid var(--line);padding:10px}
.fk-frame{position:relative;width:100%;aspect-ratio:3/5;overflow:hidden;cursor:grab;touch-action:none;border:1px solid #3a3029}
.fk-frame.drag{cursor:grabbing}.fk-frame img{width:100%;height:100%;object-fit:cover;user-select:none;-webkit-user-drag:none;pointer-events:none}
.fk-frame::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(transparent 82%,rgba(0,0,0,.55))}
.fk-meta{display:flex;justify-content:space-between;align-items:center;margin-top:8px;font-size:14px}
.fk-meta b{font-family:var(--serif);font-size:18px}.fk-meta code{color:var(--gold)}
.fk-reset{background:none;border:0;color:var(--soft);cursor:pointer;font:inherit;font-size:12px;text-decoration:underline}
.fk-out{max-width:1200px;margin:28px auto 0;display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.fk-out textarea{flex:1 1 420px;min-height:110px;background:var(--bg2);color:var(--text);border:1px solid var(--line);padding:12px;font:13px/1.5 monospace}
</style></head><body>
<div class="fk-head"><p class="kicker">Werkzeug</p><h1>Bildausschnitt der Artist-Karten</h1>
<p>Zieh jedes Bild mit der Maus (oder dem Finger) nach links, rechts, oben oder unten, bis das Gesicht so sitzt, wie es auf der Karte sein soll. Der Rahmen hat genau das Format der Karten. Die Werte werden in diesem Browser gespeichert; wenn du fertig bist, sag Claude einfach Bescheid oder kopiere den Text unten in den Chat.</p></div>
<div class="fk-grid" id="fk"></div>
<div class="fk-out"><textarea id="fk-text" readonly></textarea><button class="btn btn-gold" id="fk-copy" type="button">Werte kopieren</button></div>
<script>
var DATA=__DATA__;
var store={};try{store=JSON.parse(localStorage.getItem('ebenholzFokus')||'{}')}catch(e){}
var grid=document.getElementById('fk'),out=document.getElementById('fk-text');
function txt(){out.value=DATA.map(function(d){return d.name+': '+(store[d.name]||d.focus)}).join('\\n');try{localStorage.setItem('ebenholzFokus',JSON.stringify(store))}catch(e){}}
DATA.forEach(function(d){
  var it=document.createElement('div');it.className='fk-item';
  it.innerHTML='<div class="fk-frame"><img alt=""></div><div class="fk-meta"><b></b><code></code><button class="fk-reset" type="button">zurücksetzen</button></div>';
  var fr=it.querySelector('.fk-frame'),im=it.querySelector('img'),code=it.querySelector('code');
  it.querySelector('b').textContent=d.name;im.src=d.img;
  var pos=(store[d.name]||d.focus).split(' ').map(parseFloat);
  function apply(){var v=Math.round(pos[0])+'% '+Math.round(pos[1])+'%';im.style.objectPosition=v;code.textContent=v;store[d.name]=v;txt();}
  var start=null;
  fr.addEventListener('pointerdown',function(e){fr.setPointerCapture(e.pointerId);fr.classList.add('drag');start={x:e.clientX,y:e.clientY,p:pos.slice()};});
  fr.addEventListener('pointermove',function(e){if(!start)return;
    var r=fr.getBoundingClientRect(),nw=im.naturalWidth||1,nh=im.naturalHeight||1,sc=Math.max(r.width/nw,r.height/nh);
    var ox=nw*sc-r.width,oy=nh*sc-r.height;
    if(ox>1)pos[0]=Math.min(100,Math.max(0,start.p[0]-(e.clientX-start.x)/ox*100));
    if(oy>1)pos[1]=Math.min(100,Math.max(0,start.p[1]-(e.clientY-start.y)/oy*100));
    apply();});
  ['pointerup','pointercancel'].forEach(function(t){fr.addEventListener(t,function(){start=null;fr.classList.remove('drag');});});
  it.querySelector('.fk-reset').addEventListener('click',function(){pos=d.focus.split(' ').map(parseFloat);apply();});
  grid.appendChild(it);apply();
});
document.getElementById('fk-copy').addEventListener('click',function(){out.select();try{navigator.clipboard.writeText(out.value)}catch(e){document.execCommand('copy')}this.textContent='Kopiert';});
</script></body></html>"""
(ROOT / "fokus.html").write_text(FOKUS.replace("__V__", str(V)).replace("__DATA__", json.dumps(_fk, ensure_ascii=False)), encoding="utf-8")
