#!/usr/bin/env python3
"""Einteilung der Grundflächen, für die die Kartendaten keinen Belag kennen (Vorgärten, Höfe, Flächen zwischen Häusern).

  python3 tools/grundflaechen.py <kacheldaten> <bilder> <nutzung.json> [<kachel> ...] [--bild <ordner>] [--tabelle <datei>]
    [--elbwiesen <datei>] [--haeuser <ordner lod2_parts>] [--bahnsteige <datei>] [--bahn <datei>]

Bisher entschied der Bodenshader je Bildpunkt nach dem Grünwert des Luftbilds. Daraus wurden Rasenflecken mit weichem Rand
in einer Splittfläche. Hier entsteht eine ruhige Einteilung mit 1 m je Pixel: zusammenhängende Flächen, kleine Inseln
gehören zu ihrer Umgebung, Ränder liegen an Wegen, Bordsteinen und Hauswänden, weil nur innerhalb der Grundfläche
geglättet wird. Ergebnis im Rotkanal von godot/assets/strasse/belag/<kachel>.json (4 * Klasse, siehe wegebelag.py und
shaders/terrain.gdshader): 1 Rasen, 2 Pflaster, 3 Asphalt, 4 Splitt, 5 Waldboden. Von Hand gesetzte Flächen aus wegebelag.py bleiben.

Ab 15 Grad Neigung liegt nie eine befestigte Fläche. Das Luftbild stammt aus dem Winter, kahles Gehölz und Schatten sehen darin
grau aus wie Asphalt. Was dort nicht deutlich grün ist, wird Waldboden. Straßen und Wege stehen in der Bodenmaske und bleiben.

In Kleingärten, auf Sportplätzen und auf den Elbwiesen bleibt die Klasse 0, dort bauen allotments.gd, sports.gd und der
Bewuchs den Boden selbst. In Wiesen, Parks, Friedhöfen und Wäldern entsteht nie eine befestigte Fläche, eingetragene Wege
stehen in der Bodenmaske und sind davon nicht berührt. Vor Garagen, unter geparkten Autos und auf Garagenhöfen liegt immer
Belag. --tabelle schreibt je Kachel, wie viel Belag die Regeln aus dem Grün genommen haben und wie viel noch darin liegt.

<nutzung.json>: Overpass-Antwort ("out tags geom") mit way und relation zu landuse, leisure und natural, Schlüsselwerte
siehe ARTEN. Daten: (c) OpenStreetMap-Mitwirkende, ODbL.
<bahnsteige>: Overpass-Antwort mit railway, public_transport oder highway = platform. Wo die Bodenmaske dort keinen Belag hat,
liegt Pflaster, sonst was surface nennt. Ist nur eine Linie eingetragen, gilt sie als 3 m breit (Annahme).
<bahn>: Overpass-Antwort mit landuse = railway. Zwischen und neben den Gleisen liegt dort Schotter, wo sonst Asphalt stünde. Unter
geparkten Autos und dicht an Gebäuden (Ladestraßen, Rampen) bleibt es beim Belag.
<bilder>: je Kachel <kachel>_luft.png, _s1.png und _s2.png mit 2000 Punkten (Luftbild, splat1, splat2 aus den Kacheldaten).
Braucht numpy, scipy und Pillow.
"""
import base64
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

_s = importlib.util.spec_from_file_location("wegebelag", Path(__file__).resolve().parent / "wegebelag.py")
wb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(wb)

OUT = Path(__file__).resolve().parent.parent / "godot" / "assets" / "strasse" / "belag"
N = 2000
RASEN, PFLASTER, ASPHALT, SPLITT, WALDBODEN = wb.G_RASEN, wb.G_PFLASTER, wb.G_ASPHALT, wb.G_SPLITT, wb.G_WALD
HANG = 15.0             # Grad, ab hier Gehölz statt Belag
E0, N0 = 411000.0, 5656200.0


# Nutzung der Karte, spätere Arten gewinnen, wo sich Flächen überdecken
WIESE, PARK, WALD, FRIEDHOF, UFER, SPORT, GARTEN, GARAGEN, BAHN = range(1, 10)
NAMEN = {GARTEN: "Kleingarten", WIESE: "Wiese", PARK: "Park", FRIEDHOF: "Friedhof", WALD: "Wald", UFER: "Ufer"}
ARTEN = {
    "landuse": {"grass": WIESE, "meadow": WIESE, "village_green": WIESE, "recreation_ground": WIESE, "orchard": WIESE, "farmland": WIESE,
                "flowerbed": WIESE, "vineyard": WIESE, "plant_nursery": WIESE, "forest": WALD, "cemetery": FRIEDHOF, "allotments": GARTEN,
                "garages": GARAGEN},
    "leisure": {"park": PARK, "garden": PARK, "golf_course": PARK, "common": WIESE, "dog_park": WIESE, "playground": PARK, "pitch": SPORT,
                "track": SPORT},
    "natural": {"grassland": WIESE, "heath": WIESE, "wood": WALD, "scrub": WALD, "shrubbery": WALD, "wetland": UFER, "sand": UFER,
                "beach": UFER, "shingle": UFER},
    "amenity": {"grave_yard": FRIEDHOF},
}
AUE = OUT.parent.parent / "models" / "vegetation" / "elbwiesen.json"
HAEUSER = OUT.parent.parent / "models" / "facade" / "lod2_parts"
GARAGE = ("garage", "garages", "carport", "parking")


def ringe(wege):
    """Teilstücke einer Relation zu geschlossenen Ringen verbinden"""
    offen, fertig = [list(w) for w in wege if len(w) > 1], []
    while offen:
        r = offen.pop()
        weiter = True
        while r[0] != r[-1] and weiter:
            weiter = False
            for i, w in enumerate(offen):
                if w[0] == r[-1] or w[-1] == r[-1]:
                    r += (w if w[0] == r[-1] else w[::-1])[1:]
                    offen.pop(i)
                    weiter = True
                    break
        if len(r) > 3 and r[0] == r[-1]:
            fertig.append(r)
    return fertig


def nutzung(datei, arten=ARTEN):
    """[(Art, äußere Ringe, innere Ringe, Rahmen)] in Spielkoordinaten"""
    res = []
    for el in json.load(open(datei))["elements"]:
        t = el.get("tags", {})
        art = next((arten[a][t[a]] for a in arten if t.get(a) in arten[a]), 0)
        if not art:
            continue
        if el["type"] == "way":
            aussen, innen = [[(p["lat"], p["lon"]) for p in el.get("geometry", [])]], []
            if len(aussen[0]) < 4 or aussen[0][0] != aussen[0][-1]:
                continue
        else:
            m = [(q.get("role"), [(p["lat"], p["lon"]) for p in q.get("geometry", []) if p]) for q in el.get("members", []) if q["type"] == "way"]
            aussen, innen = ringe([g for r, g in m if r != "inner"]), ringe([g for r, g in m if r == "inner"])
        if not aussen:
            continue
        aussen, innen = ([[wb.local(*p) for p in r] for r in q] for q in (aussen, innen))
        x, z = [p[0] for r in aussen for p in r], [p[1] for r in aussen for p in r]
        res.append((art, aussen, innen, (min(x), min(z), max(x), max(z))))
    return sorted(res, key=lambda q: q[0])


def bahnsteige(datei):
    """Bahnsteige der Karte: (Klasse, geschlossener Umriss?, Punkte)"""
    res = []
    for el in json.load(open(datei))["elements"]:
        t = el.get("tags", {})
        if "platform" not in (t.get("railway"), t.get("public_transport"), t.get("highway")) or t.get("location") == "underground" or t.get("tunnel"):
            continue
        if t.get("layer", "0").startswith("-"):
            continue
        wege = [el] if el["type"] == "way" else [m for m in el.get("members", []) if m["type"] == "way" and m.get("role") != "inner"]
        kl = {"asphalt": ASPHALT, "compacted": SPLITT, "fine_gravel": SPLITT, "gravel": SPLITT, "unpaved": SPLITT}.get(t.get("surface"), PFLASTER)
        for w in wege:
            q = [wb.local(p["lat"], p["lon"]) for p in w.get("geometry", []) if p]
            if len(q) > 1:
                res.append((kl, len(q) > 3 and q[0] == q[-1], q))
    return res


def nutzungsbild(flaechen, k, city):
    """Art der Nutzung je Punkt, 0 = keine Angabe"""
    e, n = map(int, k.split("_"))
    ox, oz = e * 1000 - E0, N0 - (n + 2) * 1000
    im = Image.new("L", (N, N))
    d = ImageDraw.Draw(im)
    px = lambda r: [(p[0] - ox - 0.5, p[1] - oz - 0.5) for p in r]
    for art, aussen, innen, b in flaechen:
        if b[0] > ox + N or b[2] < ox or b[1] > oz + N or b[3] < oz:
            continue
        if innen:
            m = Image.new("L", (N, N))
            for v, ring in [(255, r) for r in aussen] + [(0, r) for r in innen]:
                ImageDraw.Draw(m).polygon(px(ring), fill=v)
            im.paste(art, (0, 0, N, N), m)
        else:
            for r in aussen:
                d.polygon(px(r), fill=art)
    # Lauben, Beete und Gewächshäuser stehen vereinzelt auch außerhalb der eingetragenen Anlagen
    a = city.get("allotments") or {}
    for h in a.get("huts", []) + a.get("beds", []) + a.get("glass", []):
        d.rectangle((h[0] - ox - 11, h[1] - oz - 11, h[0] - ox + 11, h[1] - oz + 11), fill=GARTEN)
    art = np.array(im)
    if AUE.exists():
        w = json.load(open(AUE)).get(k)
        if w:
            w = Image.open(io.BytesIO(base64.b64decode(w))).convert("RGB").resize((N, N), Image.NEAREST)
            art[np.asarray(w)[..., 0] > 127] = UFER
    return art


def stellflaechen(k, city, haus, s0, s1):
    """Belag, den Autos brauchen: vor Garagen samt Zufahrt und unter geparkten Wagen"""
    e, n = map(int, k.split("_"))
    ox, oz = e * 1000 - E0, N0 - (n + 2) * 1000
    im = Image.new("L", (N, N))
    d = ImageDraw.Draw(im)
    for p in city.get("parked", []):
        x, z = p[0] - ox - 0.5, p[1] - oz - 0.5
        d.ellipse((x - 3.2, z - 3.2, x + 3.2, z + 3.2), fill=1)
    weg = (s0[..., :3].max(-1) >= 0.5) | (s1[..., 2] >= 0.5)
    _, idx = nd.distance_transform_edt(~weg, return_indices=True)
    vor = Image.new("L", (N, N))
    v = ImageDraw.Draw(vor)
    for g in city["buildings"]:
        if g["kind"] not in GARAGE:
            continue
        q = [(p[0] - ox - 0.5, p[1] - oz - 0.5) for p in g["rings"][0]]
        if len(q) < 3:
            continue
        v.polygon(q, fill=1)
        x, z = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)
        if not (0 <= x < N and 0 <= z < N):
            continue
        zz, xx = (int(i[int(z), int(x)]) for i in idx)
        lang = np.hypot(xx - x, zz - z)
        if lang < 45:                                             # gerade Zufahrt, wenn kein anderes Haus im Weg steht
            t = np.linspace(0, 1, int(lang) + 2)
            lx, lz = (x + (xx - x) * t).astype(int), (z + (zz - z) * t).astype(int)
            im_haus = haus[lz.clip(0, N - 1), lx.clip(0, N - 1)]
            if np.count_nonzero(np.diff(im_haus.astype(np.int8)) != 0) <= 1:
                d.line((x, z, xx, zz), fill=1, width=4)
    return (np.asarray(im) > 0) | nd.binary_dilation(np.asarray(vor) > 0, iterations=5)


def lesen(tiles, bilder, k):
    d = tiles / k
    luft = np.asarray(Image.open(bilder / (k + "_luft.png")).convert("RGB"), np.float32) / 255
    s1 = np.asarray(Image.open(bilder / (k + "_s1.png")).convert("RGBA"), np.float32) / 255
    s2 = np.asarray(Image.open(bilder / (k + "_s2.png")).convert("RGB"), np.float32) / 255
    s0 = np.asarray(Image.open(d / "splat0.png").convert("RGBA"), np.float32) / 255
    f = s0.shape[0] // N
    if f > 1:
        s0 = s0.reshape(N, f, N, f, 4).mean((1, 3))
    return luft, s0, s1, s2, json.load(open(d / "city.json"))


def ergaenzte(k, haus):
    """Häuser, die den Kacheldaten fehlen und als Bauteile nachgeliefert sind (Feld "boden": je Haus Außenring und Höfe)"""
    fn = HAEUSER / (k + ".json")
    if not fn.exists():
        return haus, 0
    e, n = map(int, k.split("_"))
    ox, oz = e * 1000 - E0, N0 - (n + 2) * 1000
    haus, zahl = haus.copy(), 0
    for ringe_ in json.load(open(fn)).get("boden", []):
        r = [[(p[0] - ox - 0.5, p[1] - oz - 0.5) for p in q] for q in ringe_ if len(q) > 2]
        if not r:
            continue
        x0, x1 = max(int(min(p[0] for p in r[0])) - 1, 0), min(int(max(p[0] for p in r[0])) + 2, N)
        z0, z1 = max(int(min(p[1] for p in r[0])) - 1, 0), min(int(max(p[1] for p in r[0])) + 2, N)
        if x0 >= x1 or z0 >= z1:
            continue
        im = Image.new("L", (x1 - x0, z1 - z0))                   # je Haus ein eigenes Bild: Ein Hof darf kein anderes Haus löschen
        for j, q in enumerate(r):
            ImageDraw.Draw(im).polygon([(x - x0, z - z0) for x, z in q], fill=0 if j else 1)
        haus[z0:z1, x0:x1] |= np.asarray(im) > 0
        zahl += 1
    return haus, zahl


def zeichne(k, city):
    """Gebäude und Bahngleise als Maske"""
    e, n = map(int, k.split("_"))
    ox, oz = e * 1000 - E0, N0 - (n + 2) * 1000
    im, gl = Image.new("L", (N, N)), Image.new("L", (N, N))
    a, b = ImageDraw.Draw(im), ImageDraw.Draw(gl)
    for g in city["buildings"]:
        if float(g.get("min_h", 0.0)) > 2.0:
            continue
        for j, ring in enumerate(g["rings"]):
            q = [(p[0] - ox - 0.5, p[1] - oz - 0.5) for p in ring]
            if len(q) > 2:
                a.polygon(q, fill=0 if j else 1)              # weitere Ringe sind Höfe
    for r in city.get("rails", []):
        if r["kind"] != "tram":
            b.line([(p[0] - ox, p[1] - oz) for p in r["pts"]], fill=1, width=7)
    return np.asarray(im) > 0, np.asarray(gl) > 0


def glatt(x, m, sig):
    """Mittel über die Umgebung, nur innerhalb der Maske"""
    z = nd.gaussian_filter(np.where(m, x, 0).astype(np.float32), sig)
    return z / np.maximum(nd.gaussian_filter(m.astype(np.float32), sig), 1e-3)


def kleine(maske, grenze):
    """Inseln der Maske unter grenze Quadratmetern"""
    lab, n = nd.label(maske)
    gr = np.bincount(lab.ravel(), minlength=n + 1)
    weg = gr < grenze
    weg[0] = False
    return weg[lab]


def steil(ordner):
    """Hänge ab HANG Grad. Gerechnet auf 3 m geglättet und ohne schmale Streifen: Mauern und Bordkanten sind keine Hänge"""
    h = np.fromfile(ordner / "terrain.f32", "<f4").reshape(N, N)
    gz, gx = np.gradient(nd.gaussian_filter(h, 3.0))
    m = nd.binary_opening(np.hypot(gx, gz) > np.tan(np.radians(HANG)), np.ones((3, 3), bool), iterations=3)
    return m & ~kleine(m, 300)


def einteilen(luft, s0, s1, s2, haus, bahn, art, auto, hang, gleisfeld):
    lin = np.where(luft <= 0.04045, luft / 12.92, ((luft + 0.055) / 1.055) ** 2.4).astype(np.float32)
    frei = (s0.max(-1) < 0.5) & (s1[..., 1:3].max(-1) < 0.5) & (s1[..., 3] < 0.4) & ~haus
    # Große, geschlossene Wiesen behalten ihre Kartenkante (Klasse 0). Einzelne Wiesenpunkte in Gärten und Höfen stammen
    # aus demselben Luftbild wie der Rest und werden neu eingeteilt
    wiese = s1[..., 0] > 0.5
    fest = nd.binary_opening(wiese, np.ones((5, 5), bool))
    fest &= ~kleine(fest, 400)
    ohne = np.isin(art, (GARTEN, UFER, SPORT))
    gruen = np.isin(art, (WIESE, PARK, FRIEDHOF, WALD))
    grund = frei & ~fest
    alles = grund                                                 # für den Nachweis: auch was gleich ausgenommen wird
    grund = grund & ~ohne
    grund &= ~kleine(grund, 16)                                   # Baumscheiben im Gehweg bleiben, wie sie sind
    # Überschuss an Grün gegen Rot und Blau, bezogen auf die Helligkeit. Der Abstand zum größten Kanal trennt schlechter,
    # weil Schlagschatten blau sind (Trennschärfe an bekannten Wiesen und Belägen 0,87 gegen 0,72)
    r, g, b = (nd.gaussian_filter(lin[..., c], 1.0) for c in range(3))
    ex = (2 * g - r - b) / (r + g + b + 0.02)
    hell = (r + g + b) / 3
    belag = s0[..., :3].max(-1) > 0.95
    mw = float(np.median(ex[s1[..., 0] > 0.95])) if (s1[..., 0] > 0.95).sum() > 5000 else 0.15
    mb = float(np.median(ex[belag])) if belag.sum() > 5000 else 0.03
    mw = max(mw, mb + 0.06)
    p = np.clip((ex - mb) / (mw - mb) - 0.05, 0, 1)
    sonne = np.percentile(hell[belag], 60) if belag.any() else 0.2
    # Aussagekraft: Grün zählt immer, Grau nur in der Sonne. Schatten und kahle Baumkronen sagen nichts über den Boden
    kraft = np.maximum(np.clip(p * 1.6 - 0.4, 0, 1), np.clip(hell / sonne * 1.6 - 0.6, 0, 1)) + 0.02
    dicht = nd.gaussian_filter(haus.astype(np.float32), 40)
    vorgabe = np.interp(dicht, (0.20, 0.42), (0.80, 0.15)).astype(np.float32)
    quelle = grund | fest
    z = np.where(quelle, kraft, 0)
    zp = z * np.where(fest, 1, p)
    weit = (nd.gaussian_filter(zp, 15) + 0.10 * vorgabe) / (nd.gaussian_filter(z, 15) + 0.10)
    z = np.where(grund, kraft, 0)
    # Schmale Streifen an der Hauswand sind außerhalb der dichten Viertel Vorgärten. Das Luftbild zeigt dort Hecken, Schatten
    # und Dachüberstand, deshalb zählt die Vorgabe mehr
    vorgarten = grund & ~nd.binary_opening(grund, np.ones((9, 9), bool)) & nd.binary_dilation(haus, iterations=9) & (dicht < 0.3)
    halt = np.where(vorgarten, 0.45, 0.10).astype(np.float32)
    weit = np.where(vorgarten, np.maximum(weit, vorgabe), weit)
    wert = (nd.gaussian_filter(z * p, 2.5) + halt * weit) / (nd.gaussian_filter(z, 2.5) + halt)
    rasen = grund & (wert > 0.45)
    # Was durch Wege, Straßen und Häuser abgeteilt und klein ist, bekommt einen einzigen Belag
    lab, n = nd.label(grund)
    gr = np.bincount(lab.ravel(), minlength=n + 1)
    ant = np.bincount(lab.ravel(), weights=wert.ravel(), minlength=n + 1) / np.maximum(gr, 1)
    klein = gr < 200
    klein[0] = False
    rasen = np.where(klein[lab], ant[lab] > 0.45, rasen) & grund
    # schmale Zungen und kleine Inseln; geglättet wird nur innerhalb der Fläche, der Rand am Weg bleibt gerade
    for _ in range(3):
        rasen = grund & (glatt(rasen, grund, 2.0) > 0.5)
    rest = grund & ~rasen
    rasen |= kleine(rest, 90) & (weit > 0.3)
    rasen &= ~(kleine(rasen | fest, 50) & ~klein[lab])
    vorher = grund & ~rasen
    rasen = (rasen & ~auto & (art != GARAGEN)) | (grund & gruen)
    rest = grund & ~rasen
    kl = np.zeros((N, N), np.uint8)
    kl[rasen] = RASEN
    lab, n = nd.label(rest)
    gr = np.bincount(lab.ravel(), minlength=n + 1)
    alt = np.bincount(lab.ravel(), weights=(s2[..., 2] < 0.3).ravel(), minlength=n + 1) / np.maximum(gr, 1)
    belagart = np.full(n + 1, ASPHALT, np.uint8)
    belagart[(alt > 0.5) & (gr < 900)] = PFLASTER                       # kleine Höfe der alten Viertel
    kl[rest] = belagart[lab][rest]
    kl[rest & nd.binary_dilation(bahn, iterations=4)] = SPLITT
    if gleisfeld is not None:
        kl[(kl == ASPHALT) & gleisfeld & ~auto & ~nd.binary_dilation(haus, iterations=8)] = SPLITT
    kl[grund & hang & (art != FRIEDHOF) & ((kl > RASEN) | (wert < 0.6))] = WALDBODEN
    # Randpunkte unter Weg, Bordstein und Hauswand übernehmen die Klasse daneben, sonst mischt der Shader dort Unbekanntes ein
    ab, idx = nd.distance_transform_edt(kl == 0, return_indices=True)
    saum = (kl == 0) & (ab <= 2.3) & ~fest & ~ohne
    kl[saum] = kl[tuple(i[saum] for i in idx)]
    hart = (kl > RASEN) & (kl != WALDBODEN)
    kl[gruen & alles & hart] = RASEN
    kl[gruen & (hart | (kl == WALDBODEN)) & (s1[..., :2].max(-1) >= 0.5)] = 0   # Saum am Rand von Wiese und Wald bleibt bei der Karte
    return kl, alles, fest, vorher


def hofrasen(lage):
    """Rasenfelder des Zwingerhofs ohne Splittlinien und Rundbeete, aus dem Hofplan des Modells (in Vierteln je Pixel gemittelt)"""
    q = 4
    im = Image.new("L", (N * q, N * q))
    d = ImageDraw.Draw(im)
    felder = json.load(open(Path(__file__).parent / "zwingerhof_rasen.json"))["felder"]
    for art, farbe in (("umriss", 1), ("aussparungen", 0)):
        for f in felder:
            for ring in ([f[art]] if art == "umriss" else f[art]):
                d.polygon([((x + 0.5) * q - 0.5, (z + 0.5) * q - 0.5) for x, z in lage([p[:2] for p in ring])], fill=farbe)
    return np.asarray(im).reshape(N, q, N, q).mean((1, 3)) > 0.5


def belegt(k, s0):
    """Fahrbahn, Gleis, Gehweg und Platz mit 1 m je Pixel, Wege und Plätze nach tools/wegraender.py, wo es die Kachel gibt"""
    m = s0.max(-1) > 0.3
    fn = OUT.parent / "wege" / (k + ".json")
    if fn.exists():
        w = np.array(Image.open(io.BytesIO(base64.b64decode(json.load(open(fn))["webp"]))).convert("RGBA"))
        m = np.where(w[..., 3] > 0, (w[..., 1:3].max(-1) > 0.3 * 252) | (s0[..., 0] > 0.3) | (s0[..., 3] > 0.3), m)
    return m


def saeume(kl, weg, haus):
    """Schmale Pflasterreste zwischen Gehweg und Rasen werden Rasen. Das Luftbild hält den hellen Rand eines Gehwegs für Pflaster,
    im Bild ist das ein Fleck aus anderem Pflaster und die Rasenkante läuft in Wellen. Was breiter als 3 m ist, weiter als 3 m vom
    Gehweg wegführt (Hauszugang) oder an ein Haus stößt, bleibt. Gibt die umgebuchte Fläche in m² zurück"""
    frei = (kl == PFLASTER) & ~weg
    schmal = frei & ~nd.binary_opening(frei, np.ones((4, 4), bool))
    lb, zahl = nd.label(schmal, np.ones((3, 3), bool))
    if not zahl:
        return 0
    nr = range(1, zahl + 1)
    ab = nd.distance_transform_edt(~weg)
    wand = nd.binary_dilation(haus, np.ones((3, 3), bool))
    rasen = nd.binary_dilation((kl == RASEN) & ~weg, np.ones((3, 3), bool))
    fern = nd.maximum(ab, lb, nr)
    gut = (nd.minimum(ab, lb, nr) < 1.5) & (fern <= 3.0) & (nd.maximum(wand, lb, nr) < 1) & (nd.maximum(rasen, lb, nr) > 0)
    gut &= nd.sum(schmal, lb, nr) <= 80                                    # größere Streifen sind auf dem Luftbild oft wirklich befestigt
    m = np.r_[False, gut][lb]
    kl[m] = RASEN
    kl[nd.binary_dilation(m, np.ones((3, 3), bool)) & weg & (kl == PFLASTER)] = RASEN      # sonst bleiben an der Gehwegkante einzelne Zähne
    return int(m.sum())


def main():
    global AUE, HAEUSER
    args = sys.argv[1:]
    if "--elbwiesen" in args:
        i = args.index("--elbwiesen")
        AUE = Path(args[i + 1])
        if not AUE.exists():
            sys.exit("Elbwiesen fehlen: %s" % AUE)
        del args[i:i + 2]
    if "--haeuser" in args:
        i = args.index("--haeuser")
        HAEUSER = Path(args[i + 1])
        del args[i:i + 2]
    zeig = None
    if "--bild" in args:
        i = args.index("--bild")
        zeig = Path(args[i + 1])
        del args[i:i + 2]
    steige = []
    if "--bahnsteige" in args:
        i = args.index("--bahnsteige")
        steige = bahnsteige(args[i + 1])
        del args[i:i + 2]
    gleisfelder = []
    if "--bahn" in args:
        i = args.index("--bahn")
        gleisfelder = nutzung(args[i + 1], {"landuse": {"railway": BAHN}})
        del args[i:i + 2]
    tabelle = None
    if "--tabelle" in args:
        i = args.index("--tabelle")
        tabelle = Path(args[i + 1])
        del args[i:i + 2]
    gaerten = [r for f in sorted(Path(__file__).resolve().parent.glob("**/parkflaechen.json")) for r in json.load(open(f)).get("gruen", [])]
    tiles, bilder, flaechen = Path(args[0]), Path(args[1]), nutzung(args[2])
    for k in args[3:] or sorted(p.name[:-9] for p in bilder.glob("*_luft.png")):
        luft, s0, s1, s2, city = lesen(tiles, bilder, k)
        haus, bahn = zeichne(k, city)
        haus, dazu = ergaenzte(k, haus)
        art = nutzungsbild(flaechen, k, city)
        kl, grund, fest, vorher = einteilen(luft, s0, s1, s2, haus, bahn, art, stellflaechen(k, city, haus, s0, s1), steil(tiles / k),
                                         nutzungsbild(gleisfelder, k, {}) == BAHN if gleisfelder else None)
        e, nn = map(int, k.split("_"))
        lage = lambda ring: [(x - e * 1000 + E0 - 0.5, z - N0 + (nn + 2) * 1000 - 0.5) for x, z in ring]
        # Zwingerhof: Darüber liegt das Modell. Ohne das Modell wäre es dieselbe wassergebundene Fläche. Die Durchgänge sind
        # gepflastert, wo sie in den Hof reichen, gilt der Hof
        tore = Image.new("L", (N, N))
        for ring in wb.ZWINGER_TORE:
            ImageDraw.Draw(tore).polygon(lage(ring), fill=1)
        hof = Image.new("L", (N, N))
        ImageDraw.Draw(hof).polygon(lage(wb.zwingerhof()), fill=1)
        kl[(np.asarray(tore) > 0) & (np.asarray(hof) == 0)] = PFLASTER
        # Das Luftbild zeigt den Hof als Baustelle, grün sind dort nur Gebäudeschatten. Rasen liegt, wo ihn der Hofplan hat.
        # Der ganze Ring bekommt eine Klasse, sonst entscheidet am Gebäuderand doch wieder das Luftbild
        hof = np.asarray(hof) > 0
        kl[hof] = SPLITT
        kl[hof & hofrasen(lage)] = RASEN
        im = Image.fromarray(kl)
        for klasse, zu, q in steige:
            q = lage(q)
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > N or max(p[1] for p in q) < 0 or min(p[1] for p in q) > N:
                continue
            ImageDraw.Draw(im).polygon(q, fill=klasse) if zu else ImageDraw.Draw(im).line(q, fill=klasse, width=3)
        im = Image.fromarray(np.where(grund, np.asarray(im), kl))
        for ring in gaerten:                                      # vermessener Rasen, wo die Karte Gehweg führt: Dort hat das Luftbild keine Klasse gesetzt
            ImageDraw.Draw(im).polygon(lage(ring), fill=RASEN)
        for klasse, ring in wb.GRUND:                             # von Hand gesetzte Flächen gelten vor dem Luftbild
            ImageDraw.Draw(im).polygon(lage(ring), fill=klasse)
        kl = np.array(im)
        rand = saeume(kl, belegt(k, s0), haus)
        if tabelle:
            hart = grund & (kl > RASEN) & (kl != WALDBODEN)
            with open(tabelle, "a") as f:
                f.write(";".join([k] + ["%s;%d" % ("" if a in (GARTEN, UFER) else (vorher & (art == a)).sum(), (hart & (art == a)).sum()) for a in NAMEN]) + "\n")
        lin = np.where(luft <= 0.04045, luft / 12.92, ((luft + 0.055) / 1.055) ** 2.4)
        veg = np.clip((lin[..., 1] - np.maximum(lin[..., 0], lin[..., 2]) - 0.012) / 0.063, 0, 1)
        veg = np.maximum(veg * veg * (3 - 2 * veg), s1[..., 0])
        n = grund.sum()
        inseln = [nd.label(m)[1] for m in (grund & (veg > 0.3), grund & (kl == RASEN))]
        print("%s Grundfläche %.0f ha, Rasen %.0f %% (bisher %.0f %%), Pflaster %.0f %%, Asphalt %.0f %%, Splitt %.0f %%, Waldboden %.0f %%, Rasenflächen %d (bisher %d), ergänzte Häuser %d, Pflastersäume %d m²" % (
            k, n / 1e4, 100 * (kl[grund] == RASEN).mean(), 100 * (veg[grund] > 0.3).mean(), *(100 * (kl[grund] == c).mean() for c in (PFLASTER, ASPHALT, SPLITT, WALDBODEN)), inseln[1], inseln[0], dazu, rand))
        if zeig:
            f = np.array([[0, 0, 0], [70, 140, 50], [190, 150, 120], [110, 110, 115], [170, 160, 140], [90, 60, 30]], np.uint8)
            b = f[np.where(grund, kl, 0)]
            b[fest] = (40, 100, 30)
            b[s1[..., 1] > 0.5] = (20, 60, 20)
            b[s0[..., :3].max(-1) > 0.5] = (230, 230, 230)
            b[haus] = (150, 40, 40)
            Image.fromarray(b).save(zeig / (k + "_klasse.png"))
            continue
        fn = OUT / (k + ".json")
        js = json.load(open(fn)) if fn.exists() else {}
        rgb = np.array(Image.open(io.BytesIO(base64.b64decode(js["png"]))).convert("RGB")) if "png" in js else np.zeros((N, N, 3), np.uint8)
        rgb[..., 0] = 4 * kl
        buf = io.BytesIO()
        Image.fromarray(rgb).save(buf, "PNG", optimize=True)
        fn.write_text(json.dumps({"png": base64.b64encode(buf.getvalue()).decode()}))


if __name__ == "__main__":
    main()
