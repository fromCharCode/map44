"""Vier Aushänge für die Schaukästen der Haltestelle als ein Bild: Liniennetz, Abfahrten Wallstraße, Abfahrten Wilsdruffer Straße, Umgebungsplan.

    python aushang.py <city.json der Kachel 410_5656> <Schrift.ttf> <Schrift fett.ttf> [timetable.json]

Selbst gezeichnet, ohne Zeichen oder Gestaltung eines Verkehrsbetriebs. Linien, Ziele, Nachbarhalte und Abfahrten stammen aus dem Soll-Fahrplan des
Spiels (godot/assets/fahrplan/timetable.json, gtfs.de, DELFI e.V., CC BY 4.0), der Umgebungsplan aus den Kartendaten. Nach einem neuen Fahrplan
erneut aufrufen.
"""
import json
import sys
from collections import Counter, defaultdict

from grund import ZIEL
from PIL import Image, ImageDraw, ImageFont

B, H = 682, 1024
S = 2                                             # doppelt zeichnen, dann verkleinern: glatte Kanten
city = json.load(open(sys.argv[1]))
TINTE, GRAU, PAPIER, BLAU = (28, 34, 44), (120, 126, 134), (236, 234, 226), (24, 62, 110)
bild = Image.new("RGB", (4 * B * S, H * S), PAPIER)
z = ImageDraw.Draw(bild)
schrift = lambda g, fett=False: ImageFont.truetype(sys.argv[3 if fett else 2], g * S)          # noqa: E731


def kopf(i, titel, unter):
    x = i * B * S
    z.rectangle((x, 0, x + B * S, 104 * S), fill=BLAU)
    z.text((x + 34 * S, 18 * S), titel, font=schrift(42, True), fill=(240, 240, 236))
    z.text((x + 34 * S, 68 * S), unter, font=schrift(20), fill=(200, 210, 224))


# 1 Liniennetz: Halte und Folgen nach dem Soll-Fahrplan, Lage vereinfacht
kopf(0, "Liniennetz", "Straßenbahn rund um den Postplatz, vereinfacht")
FARBE = {"1": (196, 52, 42), "2": (222, 120, 40), "3": (190, 60, 130), "4": (28, 120, 68), "7": (38, 92, 160), "9": (120, 80, 50), "11": (40, 150, 170), "12": (110, 70, 160)}
ORTE = {"Postplatz": (300, 470), "Theaterplatz": (300, 375), "Neustädter Markt": (300, 285), "Carolaplatz": (420, 225), "Albertplatz": (540, 165), "Palaisplatz": (210, 225),
        "Anton-/Leipziger Straße": (110, 165), "Kongresszentrum": (110, 285), "Am Zwingerteich": (200, 375), "Schweriner Straße": (190, 470), "Bahnhof Mitte": (70, 470),
        "Freiberger Platz": (215, 560), "S-Bf. Freiberger Straße": (140, 640), "Florastraße": (65, 720), "Altmarkt": (410, 470), "Pirnaischer Platz": (530, 470),
        "Straßburger Platz": (620, 560), "Prager Straße": (410, 585), "Walpurgisstraße": (410, 665), "Hauptbahnhof Nord": (410, 745), "Hauptbahnhof": (320, 815),
        "Gret-Palucca-Straße": (500, 805), "Lennéplatz": (600, 840)}
OST = ["Altmarkt", "Pirnaischer Platz", "Straßburger Platz"]
WEGE = {"1": ["Bahnhof Mitte", "Schweriner Straße", "Postplatz"] + OST, "2": ["Bahnhof Mitte", "Schweriner Straße", "Postplatz"] + OST,
        "9": ["Anton-/Leipziger Straße", "Palaisplatz", "Neustädter Markt", "Theaterplatz", "Postplatz"] + OST,
        "4": ["Anton-/Leipziger Straße", "Palaisplatz", "Neustädter Markt", "Theaterplatz", "Postplatz", "Prager Straße", "Walpurgisstraße", "Hauptbahnhof Nord", "Gret-Palucca-Straße", "Lennéplatz"],
        "3": ["Albertplatz", "Carolaplatz", "Neustädter Markt", "Theaterplatz", "Postplatz", "Prager Straße", "Walpurgisstraße", "Hauptbahnhof Nord", "Hauptbahnhof"],
        "7": ["Albertplatz", "Carolaplatz", "Neustädter Markt", "Theaterplatz", "Postplatz", "Prager Straße", "Walpurgisstraße", "Hauptbahnhof Nord", "Hauptbahnhof"],
        "11": ["Anton-/Leipziger Straße", "Kongresszentrum", "Am Zwingerteich", "Postplatz", "Prager Straße", "Walpurgisstraße", "Hauptbahnhof Nord", "Gret-Palucca-Straße", "Lennéplatz"],
        "12": ["Florastraße", "S-Bf. Freiberger Straße", "Freiberger Platz", "Postplatz", "Prager Straße", "Pirnaischer Platz", "Straßburger Platz"]}
kanten = defaultdict(list)
for n, w in WEGE.items():
    for p, q in zip(w[:-1], w[1:]):
        kanten[tuple(sorted((p, q), key=lambda o: (ORTE[o][1], ORTE[o][0])))].append(n)
zahl = Counter()
for (p, q), linien in kanten.items():
    (ax, ay), (bx, by) = ORTE[p], ORTE[q]
    L = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    for k, n in enumerate(linien):                       # gleichlaufende Linien nebeneinander
        o = (k - (len(linien) - 1) / 2) * 7
        dx, dy = -(by - ay) / L * o, (bx - ax) / L * o
        z.line([((ax + dx) * S, (ay + dy) * S), ((bx + dx) * S, (by + dy) * S)], fill=FARBE[n], width=6 * S)
    for o in (p, q):
        zahl[o] = max(zahl[o], len(linien))
NEBEN = {"Anton-/Leipziger Straße": (-60, -40), "Carolaplatz": (16, 2), "Albertplatz": (-40, -42), "Palaisplatz": (-10, -44), "Kongresszentrum": (18, -12), "Am Zwingerteich": (-130, -6),
         "Schweriner Straße": (-62, -40), "Bahnhof Mitte": (-50, 16), "Freiberger Platz": (-128, -24), "S-Bf. Freiberger Straße": (20, 4), "Florastraße": (20, 2), "Altmarkt": (-28, 20),
         "Pirnaischer Platz": (-50, -44), "Straßburger Platz": (-74, 22), "Gret-Palucca-Straße": (-20, -46), "Lennéplatz": (-34, 18), "Hauptbahnhof": (-122, -12), "Postplatz": (32, -50)}
for o, (x, y) in ORTE.items():
    r = 9 + 3 * (zahl[o] - 1) + (4 if o == "Postplatz" else 0)
    z.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(250, 250, 247), outline=TINTE, width=3 * S)
    q = NEBEN.get(o, (r + 8, -12))
    z.text(((x + q[0]) * S, (y + q[1]) * S), o, font=schrift(24 if o == "Postplatz" else 17, o == "Postplatz"), fill=TINTE)

# Fahrplan: je Bahnsteig die zwei Halte der Datei (Name "Dresden Postplatz", nach Lage), je Linie eine Tafel in jede Richtung
plan = json.load(open(sys.argv[4] if len(sys.argv) > 4 else ZIEL / "../../fahrplan/timetable.json"))
tag = plan["days"]["wt"]
STEIG = {"Wallstraße": ((231.3, -9.3), (240.9, 58.7)), "Wilsdruffer Straße": ((260.8, -38.8), (307.8, -23.6))}
LINIEN = {"Wallstraße": ["3", "4", "7", "11", "12"], "Wilsdruffer Straße": ["1", "2", "4", "9"]}
kurz = lambda n: n.replace("Dresden ", "").replace(" Gleisschleife", "").replace("Btf ", "Betriebshof ").replace(" Ullersdorfer Pl", "").split(" (")[0].replace("DD ", "")    # noqa: E731


def abfahrten(ort, linie):
    halt = min(range(len(plan["stops"])), key=lambda i: (plan["stops"][i][1] - ort[0]) ** 2 + (plan["stops"][i][2] - ort[1]) ** 2)
    assert plan["stops"][halt][0] == "Dresden Postplatz"
    zeiten = set()
    for w in plan["lines"]:
        if w["ref"] == linie and w["kind"] == "tram":
            for i, h in enumerate(w["stops"][:-1]):        # am Endhalt fährt nichts ab
                if h == halt:
                    zeiten |= {((d + w["t"][i]) // 60, kurz(w["head"])) for d in w["dep"].get("wt", [])}
    return sorted(zeiten)


ziele = {}
for feld, steig in ((1, "Wallstraße"), (2, "Wilsdruffer Straße")):
    kopf(feld, "Abfahrt", "Postplatz, Bahnsteig " + steig + ", Montag bis Freitag")
    hoch = 860 / len(LINIEN[steig])
    for r, linie in enumerate(LINIEN[steig]):
        for s in (0, 1):
            x, y = feld * B + 24 + s * 325, 116 + r * hoch
            ab = abfahrten(STEIG[steig][s], linie)
            if not ab:
                continue
            haupt = Counter(n for _, n in ab).most_common()
            ziele.setdefault(linie, {})[s] = ziele.get(linie, {}).get(s, haupt[0][0])
            mark = {n: "" if k == 0 else "abcdefgh"[k - 1] for k, (n, _) in enumerate(haupt)}
            z.rounded_rectangle([x * S, y * S, (x + 36) * S, (y + 24) * S], 5 * S, fill=FARBE[linie])
            L = z.textlength(linie, font=schrift(18, True))
            z.text(((x + 18) * S - L / 2, (y - 1) * S), linie, font=schrift(18, True), fill=(250, 250, 247))
            z.text(((x + 44) * S, y * S), haupt[0][0], font=schrift(17, True), fill=TINTE)
            stunden = defaultdict(list)
            for m, n in ab:
                stunden[m // 60].append("%02d%s" % (m % 60, mark[n]))
            reihe = sorted(stunden)
            je = -(-len(reihe) // 2)
            zeile = min((hoch - 50) / je, 14.5)
            for k, h in enumerate(reihe):
                xx, yy = x + (k // je) * 158, y + 29 + (k % je) * zeile
                z.text((xx * S, yy * S), "%d" % (h % 24), font=schrift(11, True), fill=TINTE)
                z.text(((xx + 18) * S, yy * S), "  ".join(stunden[h]), font=schrift(11), fill=(70, 76, 86))
            if len(haupt) > 1:
                fuss = ", ".join(mark[n] + " " + n for n, _ in haupt[1:])
                while z.textlength(fuss, font=schrift(9)) > 312 * S:
                    fuss = fuss.rsplit(",", 1)[0]
                z.text((x * S, (y + 31 + je * zeile) * S), fuss, font=schrift(9), fill=GRAU)
    z.text(((feld * B + 24) * S, 992 * S), "Soll-Fahrplan vom %s.%s.%s. Daten: gtfs.de, DELFI e.V., CC BY 4.0" % (tag[6:], tag[4:6], tag[:4]), font=schrift(12), fill=GRAU)
for k, (n, c) in enumerate(FARBE.items()):
    x, y = 24 + (k // 4) * 325, 888 + (k % 4) * 29
    z.rounded_rectangle([x * S, y * S, (x + 36) * S, (y + 23) * S], 5 * S, fill=c)
    L = z.textlength(n, font=schrift(17, True))
    z.text(((x + 18) * S - L / 2, (y - 1) * S), n, font=schrift(17, True), fill=(250, 250, 247))
    z.text(((x + 46) * S, y * S), ziele[n][0] + " / " + ziele[n][1], font=schrift(15), fill=TINTE)

# 4 Umgebungsplan, Norden oben
x = 3 * B * S
kopf(3, "Umgebungsplan", "Postplatz und Freiberger Straße")
X0, Z0, M = 20.0, -330.0, (B - 40) / 400.0
pt = lambda p: (x + (20 + (p[0] - X0) * M) * S, (124 + (p[1] - Z0) * M) * S)                    # noqa: E731
feld = Image.new("RGB", bild.size, (224, 222, 210))
f = ImageDraw.Draw(feld)
for t in city["trees"]:
    if X0 - 20 < t[0] < X0 + 420 and Z0 - 20 < t[1] < Z0 + 560:
        a, b = pt(t)
        r = 4.5 * M * S
        f.ellipse([a - r, b - r, a + r, b + r], fill=(176, 200, 150))
for nur in (False, True):
    for r in city["roads"]:
        fahr = r["cls"] in ("primary", "secondary", "tertiary", "residential", "unclassified", "service", "living_street")
        if fahr != nur:
            continue
        f.line([pt(p) for p in r["pts"]], fill=(252, 250, 244) if fahr else (238, 234, 222), width=int(max((r["width"] + 1) * M, 2) * S), joint="curve")
for g in city["rails"]:
    f.line([pt(p) for p in g["pts"]], fill=(196, 52, 42), width=2 * S)
for b in city["buildings"]:
    f.polygon([pt(p) for p in b["rings"][0]], fill=(196, 176, 154), outline=(150, 132, 114))
k = (int(x + 20 * S), 124 * S, int(x + (B - 20) * S), (H - 74) * S)
bild.paste(feld.crop(k), k[:2])
z = ImageDraw.Draw(bild)
z.rectangle(k, outline=TINTE, width=2 * S)
for ort in ((240, 25), (284, -31)):
    a, b = pt(ort)
    z.ellipse([a - 11 * S, b - 11 * S, a + 11 * S, b + 11 * S], fill=(200, 30, 34), outline=(255, 255, 255), width=3 * S)
z.ellipse([x + 34 * S, 967 * S, x + 54 * S, 987 * S], fill=(200, 30, 34))
z.text((x + 64 * S, 964 * S), "Haltestelle Postplatz", font=schrift(20, True), fill=TINTE)
z.text((x + 300 * S, 964 * S), "Norden ist oben", font=schrift(20), fill=GRAU)
bild = bild.resize((4 * B, H), Image.LANCZOS)
bild.save(ZIEL / "aushang.png", optimize=True)
print("aushang.png", (ZIEL / "aushang.png").stat().st_size // 1024, "KB")
