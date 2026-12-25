"""Belag der Fußwege, Plätze und Grünflächen je Kachel für den Bodenshader (shaders/terrain.gdshader).

Die Bodenmasken der Kacheln kennen nur "Gehweg" und "Platz". Ob ein Weg wassergebunden, asphaltiert oder gepflastert
ist, steht in OpenStreetMap (surface). Dieses Skript zeichnet die Angabe mit 1 m je Pixel in ein Bild je Kachel und legt es
als godot/assets/strasse/belag/<kachel>.json ab (PNG in Base64: *.json wird unverändert in das exportierte Spiel übernommen).
Terrain._surface_image lädt es und zeichnet die Fahrbahnen darüber.

Danach tools/grundflaechen.py laufen lassen, es füllt den Rotkanal (Klasse der Grundflächen) auf.

Aufruf: python3 wegebelag.py <kacheldaten> <osm.json> [<osm.json> ...] [-k <kachel>,<kachel>]
osm.json: Overpass-Antworten ("out tags geom") mit
  way[highway~"footway|path|cycleway|track|pedestrian|bridleway|steps"][surface], way[highway][area=yes],
  way[landuse~"grass|flowerbed|village_green"], way[leisure~"garden|park"], way[natural~"shrubbery|scrub"]
Daten: (c) OpenStreetMap-Mitwirkende, ODbL. Braucht Pillow und numpy.
"""
import base64
import io
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None

OUT = Path(__file__).resolve().parent.parent / "godot" / "assets" / "strasse" / "belag"
E0, N0 = 411000.0, 5656200.0          # Nullpunkt des Spiels (UTM 33)
SS = 2                                # gezeichnet wird mit 0,5 m, gespeichert mit 1 m

# Kennzahlen, wie sie der Shader liest (gespeichert als 128 + 4 * Kennzahl im Grünkanal)
WASSERGEBUNDEN, KIES, ERDE, ASPHALT, KLEINPFLASTER, PLATTEN, RASEN, HOFFLAECHE, KOPFSTEIN, BETON, HELLER_ASPHALT, BEET, ROTER_STEIN = range(1, 14)
SURFACE = {
    "compacted": WASSERGEBUNDEN, "fine_gravel": WASSERGEBUNDEN, "gravel": KIES, "pebblestone": KIES,
    "dirt": ERDE, "ground": ERDE, "earth": ERDE, "mud": ERDE, "sand": ERDE, "woodchips": ERDE, "unpaved": ERDE, "grass": ERDE,
    "asphalt": ASPHALT, "sett": KLEINPFLASTER, "paving_stones": PLATTEN, "unhewn_cobblestone": KOPFSTEIN, "cobblestone": KOPFSTEIN,
    "concrete": BETON, "concrete:plates": BETON, "concrete:lanes": BETON,
}
WIDTH = {"footway": 2.0, "path": 1.5, "pedestrian": 5.0, "cycleway": 2.0, "steps": 2.0, "bridleway": 2.0, "track": 3.0}
# Reihenfolge beim Zeichnen: an Kreuzungen gewinnt der spätere (durchgehende Asphaltwege vor Pflaster, wassergebunden zuletzt)
RANK = {PLATTEN: 0, BETON: 1, KLEINPFLASTER: 2, KOPFSTEIN: 3, ERDE: 4, WASSERGEBUNDEN: 5, KIES: 6, ASPHALT: 7, HELLER_ASPHALT: 8}
# Hauptallee im Großen Garten: 2023 fotografiert mit hellem, beigegrauem Asphalt
LIGHT = {"Hauptallee"}
# Zwingerhof (Ring aus landmarks.gd HOF, Modellkoordinaten) ist nach Fotos von 2016 bis 2025 eine durchgehende,
# rötlich braune wassergebundene Fläche; die Achsen sind in OSM als Asphalt erfasst
ZWINGER = (280.0, -240.0, -150.4, [[27.4, -4.0], [64.2, -4.5], [64.2, 100.8], [29.0, 102.0], [29.6, 134.0], [21.6, 146.1], [6.8, 143.6],
           [-8.0, 146.5], [-16.4, 135.6], [-17.5, 103.8], [-62.9, 105.3], [-63.0, -0.2], [-20.7, -1.4], [-21.4, -35.5], [-13.0, -47.3],
           [2.7, -45.6], [18.9, -48.0], [27.3, -37.0]])
# Durchgänge in den Hof (Spielkoordinaten): Wallpavillon, Glockenspielpavillon, Kronentor. Die Bauten bringen eigene Böden mit
ZWINGER_TORE = [[(214.0, -363.5), (195.9, -353.2), (189.3, -364.9), (207.4, -375.2)],
                [(318.3, -190.0), (298.6, -178.8), (289.6, -194.8), (309.2, -206.0)],
                [(205.5, -243.7), (194.5, -237.4), (186.4, -251.7), (197.4, -257.9)]]

# Grundflächen, für die die Kacheldaten keine Maske haben (gespeichert als 4 * Klasse im Rotkanal)
G_RASEN, G_PFLASTER, G_ASPHALT, G_SPLITT, G_WALD = 1, 2, 3, 4, 5


def kreis(x, z, r, n=48):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# Brühlsche Terrasse zwischen Freitreppe und Münzgasse, vermessen am Luftbild des GeoSN (20 cm) und an Fotos. Die Karte kennt
# dort nur schmale Wege. Reihenfolge = Zeichenreihenfolge. tools/wegraender.py ergänzt für dieselben Flächen die Platzmaske
TERRASSE_HOCH = 3.0                    # Gelände darüber gehört zur Terrasse, darunter zu den Gassen, die unter ihr hindurchführen
TERRASSE = [
    (PLATTEN, [[634.3, -354.6], [660, -350], [685.5, -347.1], [705, -343.4], [730, -337.7], [734.5, -337.8], [738.6, -335],
               [740.8, -330], [742.4, -324.6], [760, -321.3], [775, -319.7], [791, -317], [818, -313], [860, -307.2], [895, -302],
               [893, -284], [791, -296.5], [791, -299.3], [762, -300.5], [700, -314], [698.2, -311.2], [688.4, -312.7],
               [680.9, -314.2], [680.9, -317.4], [672, -320.3], [648.1, -326.4], [643.4, -325.6], [641.8, -322.9], [634.4, -324.4]]),
    # Kopf der Freitreppe und Gasse am Ständehaus
    (KLEINPFLASTER, [[618.8, -350], [630.8, -347], [634.6, -354.2], [641.8, -351.6], [637.7, -334.6], [659.5, -329.3],
                     [660, -327.3], [672.9, -324.2], [674.3, -325.8], [687.9, -322.5], [686.9, -317.3], [648.2, -326.6],
                     [643.9, -325.9], [641.6, -323.4], [634.4, -324.8], [631.8, -333], [622, -335.5]]),
    # Westecke der Sekundogenitur
    (KLEINPFLASTER, [[694.6, -344.8], [704.4, -342.9], [700.6, -322.5], [697.6, -311.9], [688.6, -313.3], [690.2, -325],
                     [694.3, -340]]),
    # Kopf der Münzgassentreppe
    (KLEINPFLASTER, [[776.3, -319], [788.3, -317], [788, -303.3], [776.3, -304.2]]),
    # unter den Linden
    (WASSERGEBUNDEN, [[642.5, -351], [663.1, -346.7], [661.2, -339.1], [640.8, -344]]),
    (WASSERGEBUNDEN, [[640.2, -341.2], [660.6, -336.3], [659.1, -330.4], [638.7, -335.3]]),
    (WASSERGEBUNDEN, [[678.5, -343.8], [692.8, -341.2], [690, -332.2], [676.5, -335.4]]),
    (WASSERGEBUNDEN, [[675.8, -332.6], [689.2, -329.4], [687.7, -323.5], [674.4, -326.7]]),
]

# Wege, die in der Karte fehlen: Belag, halbe Breite, Mittellinie. Unter und neben ihnen liegt nur Grundfläche, darum stehen sie auch in GRUND
STREIFEN = [
    # Roter Gehweg südlich der Nossener Brücke, 2,3 m breit, aus dem städtischen Luftbild vom März 2026 (auf 0,5 m genau)
    (ROTER_STEIN, 1.15, [(-1472.3, 1084), (-1465.7, 1087), (-1459.7, 1090.7), (-1455.7, 1094), (-1453, 1098), (-1451, 1102.7), (-1450.3, 1108), (-1450.7, 1113.3)]),
]


def band(pts, hw):
    """Umriss eines Streifens um eine Mittellinie"""
    li, re = [], []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        d = math.dist(a, b)
        n = (-(b[1] - a[1]) / d * hw, (b[0] - a[0]) / d * hw)
        li.append((p[0] - n[0], p[1] - n[1]))
        re.append((p[0] + n[0], p[1] + n[1]))
    return li + re[::-1]


GRUND = [
    # Albertplatz: rings um beide Brunnen durchgehend gepflastert, die Karte kennt nur einen 2 m breiten Ringweg
    (G_PFLASTER, kreis(1117.75, -1377.92, 17.0)), (G_PFLASTER, kreis(1162.5, -1347.54, 17.0)),
    # Großer Schlosshof: Pflaster wie das Hofmodell (schloss_hof.glb), das knapp darüber liegt
    (G_PFLASTER, [(446.2, -276.3), (516.0, -267.6), (501.9, -226.5), (440.6, -235.3)]),
    # Schloss, West- und Südseite bis an die Wandfüße. Umrisse aus dem Luftbild des GeoSN (20 cm); auch der Streifen im Schatten der Westfront
    # ist befestigt (Verhältnis Grün zu Blau 0,70 wie die Straße daneben, Rasen läge bei 0,87). Art des Pflasters angenommen
    (G_PFLASTER, [(422, -297), (429, -294.5), (474, -288.5), (474, -285), (429, -290), (417.8, -226), (437.5, -223), (436, -212), (457.5, -209),
                  (457.5, -188), (418, -188), (400, -203), (391, -225), (391, -250), (400, -272), (415, -289)]),
    (G_RASEN, [(413, -272), (409, -272), (405, -269.4), (400.5, -263), (397.5, -255.6), (395, -250), (394.2, -244), (394.5, -235), (395.8, -228),
               (398, -221.5), (400.5, -217.5), (403.9, -215.9), (407.8, -219), (403.5, -223.8), (403, -228.6), (405, -232.5), (405.9, -237.3),
               (407.8, -244.4), (411.8, -250.4), (412.5, -254), (412.5, -262)]),
    (G_RASEN, [(419.6, -289), (414.5, -284.5), (414.7, -283), (419.6, -283)]),
    (G_RASEN, [(419.6, -281.5), (416, -281.8), (411.5, -278), (411, -274.5), (413, -272.8), (419.6, -272.8)]),
    (G_RASEN, [(404, -271.5), (410.5, -278.5), (410.8, -275), (408.5, -273)]),
    (G_RASEN, [(417.8, -207.3), (421.5, -204.7), (426, -203), (432, -202), (437, -202.3), (442, -204), (448.5, -203.5), (448.5, -188), (418, -188)]),
] + [(G_SPLITT if art == WASSERGEBUNDEN else G_PFLASTER, ring) for art, ring in TERRASSE] + [(G_PFLASTER, band(p, hw)) for _, hw, p in STREIFEN]


def local(lat, lon):
    """ETRS89 -> UTM 33N -> Spielkoordinaten (x Ost, z Süd), Reihenentwicklung nach Krüger, unter 1 mm genau"""
    a, f, k0 = 6378137.0, 1 / 298.257222101, 0.9996
    n = f / (2 - f)
    la, dl = math.radians(lat), math.radians(lon - 15)
    A = a / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64)
    al = (n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16, 13 * n ** 2 / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    s, c = math.sin(la), 2 * math.sqrt(n) / (1 + n)
    t = math.sinh(math.atanh(s) - c * math.atanh(c * s))
    xi, et = math.atan2(t, math.cos(dl)), math.atanh(math.sin(dl) / math.sqrt(1 + t * t))
    E = 500000 + k0 * A * (et + sum(al[j] * math.cos(2 * (j + 1) * xi) * math.sinh(2 * (j + 1) * et) for j in range(3)))
    N = k0 * A * (xi + sum(al[j] * math.sin(2 * (j + 1) * xi) * math.cosh(2 * (j + 1) * et) for j in range(3)))
    return E - E0, N0 - N


# Gehweg je Straßenseite: Platten und Betonpflaster zeichnet der Shader nach dem Viertel (0 = Regelaufbau)
SIDE = {"paving_stones": 0, "paved": 0, "asphalt": ASPHALT, "sett": KLEINPFLASTER, "cobblestone": KOPFSTEIN, "unhewn_cobblestone": KOPFSTEIN,
        "compacted": WASSERGEBUNDEN, "fine_gravel": WASSERGEBUNDEN, "gravel": KIES, "ground": ERDE, "dirt": ERDE, "unpaved": ERDE,
        "concrete": BETON, "concrete:plates": BETON, "asphalt;paving_stones": 0}
# Gehwege, deren Angabe in OSM überholt ist: {Weg: (links, rechts)}, None = Angabe gilt. Grumbacher Straße zwischen Gohliser Straße und
# Burgkstraße: Die Nordseite steht als wassergebunden darin, im städtischen Luftbild vom März 2026 ist sie grau befestigt wie die Südseite
SEITE_NEU = {163406903: (0, None), 852025130: (0, None)}


def sides(files):
    """Gehwegbelag aus den Straßen: {Weg: (Kennzahl links, Kennzahl rechts)}, None = keine Angabe. Für wegraender.py"""
    out = {}
    for fn in files:
        for w in json.load(open(fn))["elements"]:
            t = w.get("tags", {})
            if w["type"] != "way" or "highway" not in t:
                continue
            q = [SIDE.get(t.get("sidewalk:" + s + ":surface", t.get("sidewalk:both:surface"))) for s in ("left", "right")]
            q = [b if n is None else n for b, n in zip(q, SEITE_NEU.get(w["id"], (None, None)))]
            if q != [None, None]:
                out[w["id"]] = q
    return out


def zwingerhof():
    x, z, yaw, ring = ZWINGER
    w = math.radians(yaw)
    return [(x + a * math.cos(w) + b * math.sin(w), z - a * math.sin(w) + b * math.cos(w)) for a, b in ring]


def items(files):
    """(Rang, Kennzahl, halbe Breite oder None für Flächen, Punkte)"""
    out, seen = [], set()
    for fn in files:
        for w in json.load(open(fn))["elements"]:
            if w["type"] != "way" or w["id"] in seen or len(w.get("geometry", [])) < 2:
                continue
            seen.add(w["id"])
            t = w["tags"]
            if t.get("tunnel") in ("yes", "building_passage") or t.get("indoor") == "yes":
                continue
            g = w["geometry"]
            closed = len(g) > 3 and g[0] == g[-1]
            cls = None
            if "highway" in t:
                cls = SURFACE.get(t.get("surface", ""))
                if cls == ASPHALT and t.get("name") in LIGHT:
                    cls = HELLER_ASPHALT
                if cls is None:
                    continue
                area = closed and t.get("area") == "yes"
                if t["highway"] not in WIDTH and not area:
                    continue                   # Fahrbahnen zeichnet das Spiel selbst (city.json, surf)
                if cls == PLATTEN and not area and t["highway"] != "pedestrian":
                    continue                   # Gehwegplatten: Regelaufbau je Viertel (splat2.b) ist genauer
                try:
                    wd = max(1.0, min(float(str(t.get("width", "")).replace(",", ".").split(" ")[0]), 30.0))
                except ValueError:
                    wd = WIDTH.get(t["highway"], 2.0)
                hw = None if area else wd / 2 + 0.9
                rank = 10 + RANK[cls] - (5 if area else 0)
            elif closed and (t.get("landuse") in ("grass", "flowerbed", "village_green") or t.get("leisure") in ("park", "garden")):
                cls, hw, rank = RASEN, None, 0 if t.get("leisure") == "park" else 1
            elif closed and t.get("natural") in ("scrub", "shrubbery"):
                cls, hw, rank = BEET, None, 2
            else:
                continue
            out.append((rank, cls, hw, [local(p["lat"], p["lon"]) for p in g]))
    out.append((99, HOFFLAECHE, None, zwingerhof()))
    out += [(100 + i, art, None, ring) for i, (art, ring) in enumerate(TERRASSE)] + [(200, *s) for s in STREIFEN]
    out.sort(key=lambda q: q[0])
    return out


def main():
    args, only = sys.argv[1:], None
    if "-k" in args:
        i = args.index("-k")
        only = set(args[i + 1].split(","))
        del args[i:i + 2]
    tiles, todo = Path(args[0]), items(args[1:])
    boxes = [(min(p[0] for p in q[3]) - 20, min(p[1] for p in q[3]) - 20, max(p[0] for p in q[3]) + 20, max(p[1] for p in q[3]) + 20) for q in todo]
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for d in sorted(tiles.iterdir()):
        if not (d / "terrain.json").exists() or (only and d.name not in only):
            continue
        b = json.load(open(d / "terrain.json"))["bbox_utm"]
        ox, oz, size = b[0] - E0, N0 - b[3], int(b[2] - b[0])
        im = Image.new("L", (size * SS, size * SS), 0)
        dr = ImageDraw.Draw(im)
        n = 0
        for (rank, cls, hw, pts), bx in zip(todo, boxes):
            if bx[0] > ox + size or bx[2] < ox or bx[1] > oz + size or bx[3] < oz:
                continue
            q = [((p[0] - ox) * SS, (p[1] - oz) * SS) for p in pts]
            v = 128 + 4 * cls
            if hw is None:
                dr.polygon(q, fill=v)
            else:
                r = hw * SS
                dr.line(q, fill=v, width=max(1, round(2 * r)))
                for c in q:
                    dr.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=v)
            n += 1
        g = np.asarray(im)[1::SS, 1::SS]
        rgb = np.zeros((size, size, 3), np.uint8)
        rgb[..., 1] = g
        im = Image.new("L", (size * SS, size * SS), 0)
        for kl, ring in GRUND:
            ImageDraw.Draw(im).polygon([((x - ox) * SS, (z - oz) * SS) for x, z in ring], fill=4 * kl)
        rgb[..., 0] = np.asarray(im)[1::SS, 1::SS]
        buf = io.BytesIO()
        Image.fromarray(rgb).save(buf, "PNG", optimize=True)
        (OUT / (d.name + ".json")).write_text(json.dumps({"png": base64.b64encode(buf.getvalue()).decode()}))
        total += buf.tell()
        print(d.name, n, "Einträge", buf.tell() // 1024, "KB", {int(k): int(c) for k, c in zip(*np.unique(g, return_counts=True)) if k})
    print("gesamt", total // 1024, "KB")


if __name__ == "__main__":
    main()
