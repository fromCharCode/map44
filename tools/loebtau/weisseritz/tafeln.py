# Drei Infotafeln am Weißeritzgrünzug als ein Bild (drei Felder nebeneinander). Standorte stehen in OpenStreetMap (tourism=information, board_type=history).
# Hintergrundfarbe, Seitenverhältnis und Aufteilung nach einem Foto der Mühlgrabentafel, Text und Karte sind eigene Arbeit: Die Karte entsteht aus den
# Kartendaten des Spiels, der Text nennt nur Fakten in eigenen Worten. Aufruf: python3 tafeln.py <Kachelordner> <Projektordner godot>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

KACHELN, PROJEKT = sys.argv[1], sys.argv[2]
B, H, F = 640, 1056, 2                                  # Feldgröße, doppelt gezeichnet und verkleinert, damit Schrift und Straßen glatt sind
GRUEN, DUNKEL, HELL = (124, 163, 92), (28, 38, 24), (232, 233, 226)
TAFELN = [
    ("Die Weißeritzkurve", (-1681.4, 539.8), 420, [
        "Bis 1893 floss die Weißeritz von hier aus durch die Friedrichstadt zur Elbe. Seitdem führt ein neues Bett nach Nordwesten, es mündet in Cotta.",
        "Beim Hochwasser im August 2002 brach der Fluss an dieser Stelle aus und nahm seinen alten Weg, bis zum Hauptbahnhof.",
        "Danach wurden Mauern und Flusssohle zwischen Plauen und der Mündung ausgebaut."]),
    ("Der Weißeritzmühlgraben", (-1711.8, 1614.2), 420, [
        "Etwa auf dieser Höhe zweigte der Mühlgraben von der Weißeritz ab. Ein Wehr staute den Fluss, der Graben führte das Wasser zu den Mühlen der Stadt.",
        "Er ist seit dem 16. Jahrhundert belegt, war rund vier Kilometer lang und endete an der Elbe.",
        "Im Oktober 1937 wurde er geschlossen."]),
    ("Mühlen am Mühlgraben", (-1704.2, 1084.3), 420, [
        "Am Weißeritzmühlgraben standen unter anderem eine Walkmühle, eine Pulvermühle, eine Spiegelschleife und ein Bohrwerk für Kanonen.",
        "Auch Gerber, Fischer und Flößer lebten vom Wasser des Grabens.",
        "Ab dem 19. Jahrhundert verschwand er Stück für Stück unter Straßen und Höfen."]),
]


def schrift(name, groesse):
    return ImageFont.truetype(os.path.join(PROJEKT, "assets/fonts", name), groesse * F)


def umbruch(d, text, font, breite):
    zeilen, z = [], ""
    for w in text.split():
        if z and d.textlength(z + " " + w, font=font) > breite:
            zeilen.append(z)
            z = w
        else:
            z = (z + " " + w).strip()
    return zeilen + [z]


def karte(stadt, ort, weite, b, h):
    """Schwarzplan um den Standort: Häuser grau, Straßen hell, Wasser blau, roter Punkt"""
    im = Image.new("RGB", (b, h), (205, 208, 198))
    d = ImageDraw.Draw(im)
    m = b / weite
    um = lambda p: ((p[0] - ort[0]) * m + b / 2, (p[1] - ort[1]) * m + h / 2)
    for c in stadt:
        for w in c["water"]:
            d.polygon([um(p) for p in w["rings"][0]], fill=(92, 142, 178))
    for c in stadt:
        for g in c["buildings"]:
            r = g.get("ring") or g.get("rings", [None])[0] or g.get("pts")
            if r:
                d.polygon([um(p) for p in r], fill=(142, 146, 140))
        for s in c["roads"]:
            d.line([um(p) for p in s["pts"]], fill=(244, 244, 238), width=max(2, int(s["width"] * m)), joint="curve")
    x, y, r = b / 2, h / 2, 9 * F
    d.ellipse((x - r, y - r, x + r, y + r), fill=(196, 38, 30), outline=(250, 250, 250), width=2 * F)
    return im


stadt = []
for k in ("408_5654", "408_5652", "408_5656"):
    stadt.append(json.load(open(os.path.join(KACHELN, k, "city.json"))))
print("Hausfelder:", sorted(stadt[0]["buildings"][0])[:20])
bild = Image.new("RGB", (B * F * len(TAFELN), H * F), GRUEN)
for i, (titel, ort, weite, text) in enumerate(TAFELN):
    t = Image.new("RGB", (B * F, H * F), GRUEN)
    d = ImageDraw.Draw(t)
    rand = 34 * F
    y = 34 * F
    for z in umbruch(d, titel, schrift("NotoSans-CondensedBold.ttf", 54), B * F - 2 * rand):
        d.text((rand, y), z, font=schrift("NotoSans-CondensedBold.ttf", 54), fill=DUNKEL)
        y += 62 * F
    y += 16 * F
    k = karte(stadt, ort, weite, B * F - 2 * rand, 430 * F)
    t.paste(k, (rand, y))
    y += k.height + 26 * F
    f = schrift("NotoSans-CondensedSemiBold.ttf", 27)
    for absatz in text:
        for z in umbruch(d, absatz, f, B * F - 2 * rand):
            d.text((rand, y), z, font=f, fill=DUNKEL)
            y += 34 * F
        y += 15 * F
    print(titel, "Text endet bei", y // F, "von", H)
    d.rectangle((rand, (H - 34) * F, B * F - rand, (H - 31) * F), fill=HELL)
    bild.paste(t, (i * B * F, 0))
bild = bild.resize((B * len(TAFELN), H), Image.LANCZOS)
bild.save(os.path.join(PROJEKT, "assets/models/loebtau/weisseritz/tafeln.png"))
