"""Englische Fassung: Ersetzungen für die festen Texte der Seite (build.py ruft translate() auf).
Jede Zeile: (deutscher Text, englischer Text, nur_als_ganzer_Knoten).
nur_als_ganzer_Knoten=True heißt: wird nur ersetzt, wo der Text allein zwischen > und < steht (für kurze Wörter)."""
import re

PAIRS = [
    ('>Datenschutz</a>).', '>privacy policy</a>).', False),
    # Kopf und Meta
    ("<title>Ebenholz – Tattoo Atelier in Leipzig-Stötteritz</title>", "<title>Ebenholz – Tattoo Atelier in Leipzig-Stötteritz, Germany</title>", False),
    ('content="Ebenholz – Atelier und Tattookunst in Leipzig-Stötteritz. Blackwork, Dark Art, Neo-Traditional, Fineline und mehr. Individuelle Motive, Anfrage per WhatsApp, Gutscheine online."',
     'content="Ebenholz – tattoo atelier in Leipzig-Stötteritz, Germany. Blackwork, realism, dark art, neo-traditional, fineline and more. Custom designs, requests via Instagram, WhatsApp or email, gift vouchers online."', False),
    ('content="Ebenholz – Tattoo Atelier in Leipzig"', 'content="Ebenholz – Tattoo Atelier in Leipzig"', False),
    ('content="Willkommen im Ebenholz. Hier kannst du sein, wie du bist."', 'content="Welcome to Ebenholz. Here you can be who you are."', False),
    ("Zum Inhalt", "Skip to content", True),
    ('aria-label="Ebenholz – zur Startseite"', 'aria-label="Ebenholz – to the start page"', False),
    ('aria-label="Hauptmenü"', 'aria-label="Main menu"', False),
    ("Gutschein", "Voucher", True),
    ("Anfahrt", "Directions", True),
    ("Kontakt", "Contact", True),
    ("Tattoo anfragen", "Request a tattoo", True),
    # Startbereich
    ("Atelier &amp; Tattookunst · Leipzig-Stötteritz", "Atelier &amp; tattoo art · Leipzig-Stötteritz", False),
    ("Willkommen im Ebenholz. Hier kannst du sein, wie du bist.", "Welcome to Ebenholz. Here you can be who you are.", False),
    ("Blackwork, Realismus, Traditional, Illustrative, Fineline und vieles mehr. Individuelle Motive, gestochen nach deinen Wünschen und den höchsten Hygienestandards.",
     "Blackwork, realism, traditional, illustrative, fineline and much more. Custom designs, tattooed to your wishes and to the highest hygiene standards.", False),
    ("Zu den Künstlern", "Meet the artists", True),
    (" · Bleib auf dem Laufenden bei Ebenholz", " · Stay up to date with Ebenholz", False),
    ("Gutschein kaufen", "Buy a voucher", True),
    ("Folge uns auf Instagram", "Follow us on Instagram", True),
    ('aria-label="Unsere Bewertungen auf Google ansehen"', 'aria-label="See our reviews on Google"', False),
    ('aria-label="Eindrücke aus dem Atelier"', 'aria-label="Impressions from the atelier"', False),
    # Artists
    ("Finde den Artist, der zu dir passt", "Find the artist who suits you", True),
    ("Zu Gast im Ebenholz", "Visiting Ebenholz", True),
    ('Tätowieren im Raum mit grüner Wand und gerahmter Kunst', 'Tattooing in the room with the green wall and framed art', False),
    ('Getrocknete Distel im Atelier', 'Dried thistle in the studio', False),
    ('Gemälde von Elisa: Frau mit vier Augen, Ausschnitt', 'Painting by Elisa: woman with four eyes, detail', False),
    ('Lila Trockenblumen im Atelier', 'Purple dried flowers in the studio', False),
    ('Bilder aus dem Studio', 'Pictures from the studio', False),
    ('Video: Halloween Walk-in Day 2026 im Ebenholz', 'Video: Halloween walk-in day 2026 at Ebenholz', False),
    ('Video: Spaß im Atelier – wer hält beim Tätowieren still?', 'Video: fun in the studio – who can keep still while getting tattooed?', False),
    ('Video: Ich, mein Kontostand und ein neues Tattoo', 'Video: me, my bank account and a new tattoo', False),
    ('Video: Spaß unter Kolleginnen im Ebenholz', 'Video: fun among colleagues at Ebenholz', False),
    ('Eine Artist mit Hörnern tätowiert im Atelier, im Ringlicht spiegelt sich die Bilderwand', 'An artist wearing horns tattoos in the studio, the gallery wall reflected in the ring light', False),
    ('Linework eines großen Rückenstücks, die Vorlage hängt daneben', 'Linework for a large back piece, with the reference hanging beside it', False),
    ('Goldener Spiegel an der grünen Bilderwand, darin eine Artist', 'Gold mirror on the green gallery wall, an artist reflected in it', False),
    ('Artist tätowiert eine Schulter vor einer Wand voller gerahmter Kunst', 'Artist tattooing a shoulder in front of a wall of framed art', False),
    ('Katzen-Motiv wird als Fineline am Unterarm gestochen', 'Cat design being tattooed as fineline on a forearm', False),
    ('Halloween im Ebenholz: zwei Gäste als Fliegenpilze unter dem Laubbogen', 'Halloween at Ebenholz: two guests dressed as toadstools under the leaf arch', False),
    ('Halloween im Ebenholz: zwei Bräute mit Kürbis und Kerzenleuchter', 'Halloween at Ebenholz: two brides with a pumpkin and a candelabra', False),
    ('Rote und weiße Gladiolen vor einem Gemälde', 'Red and white gladioli in front of a painting', False),
    ('Gemälde einer Frau mit gemalten Tränen hinter Gladiolen', 'Painting of a woman with painted tears behind gladioli', False),
    ('Halloween im Studio: Gäste und Team in Kostümen, schwarz-weiß', 'Halloween in the studio: guests and team in costume, black and white', False),
    ('Tattoomaschine im Close-up', 'Tattoo machine close-up', False),
    ('Artist mit Hörnern beugt sich konzentriert über ein Tattoo, warmes Licht im Atelier', 'Artist wearing horns leaning in to focus on a tattoo, warm light in the studio', False),
    ('Guest Artist Haru tätowiert im Ebenholz', 'Guest artist Haru tattooing at Ebenholz', False),
    ("Reel ansehen", "Watch reel", True),
    ("abspielen\"", "– play\"", False),
    ('aria-label="Reel von ', 'aria-label="Reel by ', False),
    ("beim Tätowieren im Ebenholz", "tattooing at Ebenholz", False),
    ("Tee wird im Atelier eingegossen, zwischen Kerzen und Teeservice", "Tea being poured in the studio, among candles and a tea set", False),
    ("Als Nächstes bei uns", "Coming up next", True),
    ("Immer wieder zu Gast", "Regular guests", True),
    ('aria-label="Schließen"', 'aria-label="Close"', False),
    # Instagram
    ("Bleib auf dem Laufenden bei Instagram", "Stay up to date on Instagram", True),
    ("News aus dem Atelier", "News from the atelier", True),
    ("Folgen", "Follow", True),
    # Studio
    ("Das Studio", "The studio", True),
    ("Mit Liebe gewachsen. Nichts von der Stange.", "Grown with love. Nothing off the shelf.", True),
    ("Unser Atelier haben wir über Jahre mit viel Liebe aufgebaut, Stück für Stück. Hier sollst du dich wohlfühlen, hier wirst du mit deinen Ideen ernst genommen, und Individualität wird bei uns großgeschrieben.",
     "We built our atelier with a lot of love over the years, piece by piece. This is a place to feel at home, where your ideas are taken seriously and individuality comes first.", True),
    ("Du bist willkommen.", "You are welcome here.", True),
    ("Unabhängig von Geschlecht, Herkunft, Sprache, Glaube oder sexueller Orientierung. Wir stehen klar gegen Nazis und jede Form von Faschismus. #SafeSpace",
     "Regardless of gender, origin, language, faith or sexual orientation. We clearly stand against Nazis and every form of fascism. #SafeSpace", True),
    ("Vegan und nachhaltig.", "Vegan and sustainable.", True),
    ("Wir arbeiten mit veganen und tierversuchsfreien Produkten. Auch alle Süßigkeiten und Getränke, die wir dir anbieten, sind vegan.", "We work with vegan, cruelty-free products. All the sweets and drinks we offer you are vegan too.", True),
    ("Getränke-Flatrate.", "Free drinks.", True),
    ("Wenn du bei uns tätowiert wirst, sind Kaffee, Tee und Softdrinks für dich frei, so viel du magst.", "When you get tattooed with us, coffee, tea and soft drinks are on the house, as much as you like.", True),
    ("Hygiene nach DIN EN 17169.", "Hygiene according to DIN EN 17169.", True),
    ("Das Team ist bei einem staatlich geprüften Desinfektor geschult. Vorbereitung, Termin und Nachsorge laufen nach Norm.",
     "Our team is trained by a state-certified disinfection specialist. Preparation, session and aftercare all follow the standard.", True),
    # Gutschein
    ("Verschenk ein Tattoo.", "Give a tattoo as a gift.", True),
    ("Mit PayPal zahlen", "Pay with PayPal", True),
    ("Betrag frei wählbar · auch Später bezahlen, Apple Pay, Kredit- oder Debitkarte", "Choose any amount · also Pay Later, Apple Pay, credit or debit card", True),
    ("Mit SumUp zahlen", "Pay with SumUp", True),
    ("online per Karte, feste Beträge von 50 bis 300 €", "online by card, fixed amounts from €50 to €300", True),
    # FAQ, Guestspot
    ("Häufige Fragen", "Frequently asked questions", True),
    ("Lust auf einen Guestspot?", "Fancy a guest spot?", True),
    ("Guestspot anfragen", "Request a guest spot", True),
    ("Du tätowierst und möchtest als Gast bei uns arbeiten? Schreib uns eine Nachricht.", "Are you a tattoo artist and would like to work with us as a guest? Send us a message.", True),
    # Anfahrt
    ("So findest du uns", "How to find us", True),
    ("Adresse", "Address", True),
    ("04299 Leipzig-Stötteritz", "04299 Leipzig-Stötteritz, Germany", True),
    ("Nächste Haltestelle:", "Nearest stop:", False),
    (" · Straßenbahn 4 · Bus 74", " · tram 4 · bus 74", False),
    ("In Google Maps öffnen", "Open in Google Maps", True),
    ("Route planen", "Plan your route", True),
    ('aria-label="Anreise"', 'aria-label="Getting here"', False),
    (">Bahn<", ">Train &amp; tram<", False),
    (">Auto<", ">Car<", False),
    ("<strong>Straßenbahn 4</strong> Richtung Stötteritz bis zur Haltestelle <strong>Kolmstraße</strong>.",
     "Take <strong>tram 4</strong> towards Stötteritz to the stop <strong>Kolmstraße</strong>.", False),
    ("<strong>Mit der S-Bahn</strong> (z. B. S1) bis <strong>Leipzig-Stötteritz</strong>, dort in die Straßenbahn 4 Richtung Stötteritz umsteigen und bis <strong>Kolmstraße</strong> fahren.",
     "<strong>By S-Bahn</strong> (e.g. S1) to <strong>Leipzig-Stötteritz</strong>, change there to tram 4 towards Stötteritz and ride to <strong>Kolmstraße</strong>.", False),
    ("Ab Kolmstraße sind es ca. 2 Minuten zu Fuß bis zur Sommerfelder Str. 34.", "From Kolmstraße it's about a 2-minute walk to Sommerfelder Str. 34.", False),
    ("<strong>Buslinie 74</strong> bis zur Haltestelle <strong>Kolmstraße</strong>.", "Take <strong>bus 74</strong> to the stop <strong>Kolmstraße</strong>.", False),
    ("Ins Navi: <strong>", "For your sat nav: <strong>", False),
    ("Parken: Eigene Parkplätze können wir leider nicht garantieren, in der Regel findest du aber immer etwas in der Nähe.",
     "Parking: we unfortunately can't guarantee a space, but you'll usually find something nearby.", False),
    ("Aktuelle Fahrzeiten findest du bei den <a", "Current timetables are available from the <a", False),
    (">Leipziger Verkehrsbetrieben<", ">Leipzig transport company (LVB)<", False),
    # Footer
    ("Atelier &amp; Tattookunst", "Atelier &amp; tattoo art", True),
    ("Linie 4 · Haltestelle Kolmstraße", "Tram 4 · stop Kolmstraße", True),
    ("Termine", "Appointments", True),
    ("Nur nach Absprache", "By arrangement only", True),
    ("Rechtliches", "Legal", True),
    ("Impressum", "Legal notice (German)", True),
    ("Datenschutz", "Privacy policy (German)", True),
    # Anfrage-Fenster
    ("Tattoo-Anfrage", "Tattoo request", True),
    ("Anfrage ans Ebenholz", "Your request to Ebenholz", True),
    ("Wie möchtest du uns erreichen?", "How would you like to reach us?", True),
    ("Instagram-Nachricht", "Instagram message", True),
    ("Formular per Mail", "Form by email", True),
    ("Name*", "Name*", True),
    ("E-Mail*", "Email*", True),
    ("Telefon (optional)", "Phone (optional)", True),
    ("Bei wem?", "With whom?", True),
    ("Egal / lasst mich beraten", "Anyone / please advise me", True),
    ("Motiv-Idee*", "Design idea*", True),
    ('placeholder="Was schwebt dir vor? Stil, Elemente, Bedeutung …"', 'placeholder="What do you have in mind? Style, elements, meaning …"', False),
    ("Stelle am Körper", "Placement", True),
    ('placeholder="z. B. Unterarm innen"', 'placeholder="e.g. inner forearm"', False),
    ("Größe (ca. cm)", "Size (approx. cm)", True),
    ('placeholder="z. B. 10 × 15"', 'placeholder="e.g. 10 × 15"', False),
    ("Farbe", "Colour", True),
    ("Weiß ich noch nicht", "Not sure yet", True),
    (">Farbig<", ">Colour<", False),
    ("Dein erstes Tattoo?", "Your first tattoo?", True),
    ("Keine Angabe", "Prefer not to say", True),
    (">Ja<", ">Yes<", False),
    (">Nein<", ">No<", False),
    ("Noch etwas?", "Anything else?", True),
    ('placeholder="Wunschzeitraum, Fragen …"', 'placeholder="Preferred dates, questions …"', False),
    ("Referenzbilder kannst du uns nach dem Absenden per WhatsApp oder an info@ebenholz.shop schicken. Wir nutzen deine Angaben nur, um deine Anfrage zu beantworten (",
     "You can send us reference images via WhatsApp or to info@ebenholz.shop after submitting. We only use your details to answer your request (", False),
    ("Anfrage absenden", "Send request", True),
    ("Danke!", "Thank you!", True),
    ("Deine Anfrage ist bei uns angekommen. Wir melden uns so bald wie möglich bei dir.", "Your request has reached us. We'll get back to you as soon as possible.", True),
]

# Muster mit Namen
REGEX = [
    (r'>Arbeiten von ([^<]+)<', r'>Work by \1<'),
    (r'aria-label="Arbeiten von ([^"]+)"', r'aria-label="Work by \1"'),
    (r'<p class="kicker">Arbeiten von</p>', r'<p class="kicker">Work by</p>'),
    (r'>Anfrage an ([^<]+)<', r'>Ask \1<'),
    (r'aria-label="([^"]+) auf Instagram: ', r'aria-label="\1 on Instagram: '),
    (r'aria-label="Instagram-Beitrag: ', r'aria-label="Instagram post: '),
    (r'aria-label="Bild (\d+)"', r'aria-label="Image \1"'),
    (r'Die Arbeiten von ([^<]+?) kommen bald hierher\.', r"\1's work is coming here soon."),
    (r' Bis dahin findest du sie auf Instagram: ', r' Until then, you can find it on Instagram: '),
    (r'>Schreib (@[^ ]+) direkt an\. Das geht am schnellsten, so hast du den direkten Draht zu uns\.<',
     r">Message \1 directly. It's the quickest way and puts you in direct touch with us.<"),
    (r'>Hier landest du bei unserer Shop-WhatsApp, wir helfen dir weiter\.<', r">This takes you to our studio WhatsApp, and we'll help you from there.<"),
    (r'>Lieber per Mail\? Das kommt bei unserem ([^ ]+) an\.<', r'>Prefer email? Your message goes to our \1.<'),
]


def translate(page):
    missing = []
    for de, en, node in PAIRS:
        if node:
            pat = re.compile(r'>(\s*)' + re.escape(de) + r'(\s*)<')
            page, n = pat.subn(lambda m: '>' + m.group(1) + en + m.group(2) + '<', page)
        else:
            n = page.count(de)
            page = page.replace(de, en)
        if not n:
            missing.append(de)
    for pat, rep in REGEX:
        page = re.sub(pat, rep, page)
    return page, missing
