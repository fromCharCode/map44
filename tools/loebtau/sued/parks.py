"""Löbtau Süd: Spielgeräte, Einzelstücke, Tischtennisplatten und Hecken der Parks für scripts/loebtau_sued.gd.

  parks.py <osm.json> <karte/tiles> <ausgabeordner>

Ergebnis parks_<kachel>.json: "geraete" [Modell, x, z, Gier] oder [Modell, x, z, Gier, feste Höhe, Maßstab], "platten" [x, z, Gier], "hecken" im
Format von ParkGardens.hecken(), "boden" [Rasterpunkt, Höhe] (Gelände, das unter den Sitzstufen am Ebertplatz tiefer liegen muss: Das 1-m-Raster
zieht die Stufen zu einer Schräge zusammen) und "mauer_weg" [x, z] (Anfangspunkte von Mauern der Karte, die in Wahrheit etwas anderes sind),
"halt_weg" [x, z] (Wartehäuschen der Karte, an deren Stelle ein eigenes Dach steht).
"moebel" im Format von life.furniture.
Für den Haltepunkt Plauen (Umbau bis 2024): "kappen" (Flächen mit Höchsthöhe für Gelände und Kollision, Feld height_caps), "mauer_neu" (ersetzt die Mauer
der Karte mit demselben Anfangspunkt) und "bahnsteig" im Format von stops.gd. Die Karte führt dort noch die Böschung des alten Bahndamms, im DOM1 von 2024 steht eine 7 m hohe Stützmauer.
Lage und Art stammen aus OSM, die Liste EINZELN aus Luftbild und DOM1. ANNAHME: Drehung der Geräte (zur Mitte ihres Spielplatzes) und Tafeln (zum
nächsten Weg), Höhe und Breite der Hecken, wo nichts angegeben ist.
Quellen: © OpenStreetMap-Mitwirkende, ODbL 1.0; © GeoSN, Luftbild und DOM1, dl-de/by-2-0.
"""
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stufen  # noqa: E402

BEREICH = (-2420, 330, -1640, 3150)            # westlich davon baut Löbtau Nord
MODELL = {"swing": "sp_schaukel", "basketswing": "sp_schaukel", "slide": "sp_rutsche", "seesaw": "sp_wippe", "springy": "sp_feder", "roundabout": "sp_karussell",
          "spinner": "sp_karussell", "climbingframe": "sp_klettern", "climbingframe;sandpit": "sp_klettern", "structure": "sp_turm", "playhouse": "sp_schiff",
          "balancebeam": "sp_balken", "sandpit": "sp_sandkasten", "climbingwall": "pk_kletterfels", "trampoline": "pk_trampolin", "activitypanel": "pk_tafel"}
# Grundfläche in Metern (halbe Länge, halbe Breite), damit nichts ineinander steht
MASS = {"sp_schaukel": 2.2, "sp_rutsche": 2.4, "sp_wippe": 1.7, "sp_feder": 0.6, "sp_karussell": 1.0, "sp_klettern": 1.9, "sp_turm": 2.6, "sp_schiff": 1.9, "sp_balken": 1.7,
        "sp_sandkasten": 2.5, "sp_tisch": 1.1, "pk_kletterfels": 1.0, "pk_findling": 0.4, "pk_tafel": 0.4, "pk_fitness": 0.8, "pk_trampolin": 1.6}

# Stücke mit gemessener Lage: Modell, x, z, Richtung der Vorderseite [dx, dz], dazu nach Bedarf feste Höhe und Maßstab
RINNE = (-0.62, 0.78)                          # Richtung des freigelegten Mühlgrabens im Pulvermühlenpark
EINZELN = [("pk_stufen", *stufen.MITTE, (0, -1), stufen.VORPLATZ),
           ("pk_muehlrad", -1690.7, 1081.8, (-RINNE[1], RINNE[0]), 9.15), ("pk_muehlrad", -1696.2, 1086.0, (-RINNE[1], RINNE[0]), 9.0, 0.92),
           ("pk_muehlstein", -1701.27, 1099.6, (0.6, -0.8)),
           # Maschinen der früheren Fabrik im Volksbadgarten. ANNAHME: welche Bauart an welcher Stelle steht
           ("pk_maschine_lang", -2235.5, 1288.2, (-0.34, -0.94)), ("pk_maschine_hoch", -2229.3, 1292.3, (-0.34, -0.94)), ("pk_maschine_lang", -2243.2, 1297.5, (-0.34, -0.94)),
           ("pk_maschine_lang", -2232.6, 1297.0, (0.34, 0.94)), ("pk_maschine_hoch", -2237.2, 1293.8, (0.34, 0.94)),
           ("pk_pumpe", -2236.6, 1267.3, (-0.4, -0.92)), ("pk_pumpe", -1813.96, 564.48, (0.3, 0.95)),
           ("pk_uhr", -1871.4, 840.7, (-0.9, -0.44)), ("pk_nadel", -1842.8, 848.5, (0, -1)), ("pk_calisthenics", -1850.0, 850.6, (0.94, 0.34)), ("pk_trampolin", -1863.7, 840.9, (1, 0.05)),
           ("pk_kuh", -1857.4, 1724.6, (0.35, 0.94)), ("pk_buecherzelle", -2200.9, 863.3, (0.7, 0.7)), ("pk_stele", -2237.13, 798.45, (0.07, 1.0)),
           # Spielplatz Tharandter/Oederaner Straße: blaue Bänke und Schutzdach, Lage aus den Luftbildern 2015 und 2018. Schaukel der Kita Bünaustraße
           ("pk_bank_blau", -1756.7, 1140.7, (-1.0, 0.18)), ("pk_bank_blau", -1753.8, 1153.1, (-1.0, 0.18)), ("pk_unterstand", -1761.9, 1169.6, (-0.24, -0.97)),
           ("sp_schaukel", -2233.9, 1153.4, (1.0, 0.0)), ("bau_speicher", -2289.7, 1148.8, (1.0, 0.0)),
           ("pk_beet", -1843.3, 1717.3, (0.97, -0.22), 14.86), ("pk_beet", -1845.8, 1723.8, (0.97, -0.22), 14.86), ("pk_beet", -1847.9, 1730.3, (0.97, -0.22), 14.95)]
# Straßenraum: Dächer der Haltestelle Tharandter Straße (Dachrand im DOM1 15,65 und 15,3 m), Schornsteine, kleine Schutzdächer, Paketstationen
EINZELN += [("pk_haltedach", -1924.1, 706.1, (-0.0575, 0.998), 11.7), ("pk_haltedach", -1894.65, 720.6, (0.0575, -0.998), 11.35),
            ("pk_schlot_rund", -2154.4, 1929.0, (0, 1), 22.04), ("pk_schlot_bund", -2155.9, 1940.5, (0, 1), 23.02), ("pk_schlot_ziegel", -2058.9, 1373.0, (0, 1), 17.55),
            ("pk_zeltdach", -2158.65, 1591.4, (-0.44, 0.898)), ("pk_carport", -2078.9, 1055.85, (0.067, 0.998)), ("pk_wagendach", -1853.6, 1391.2, (0, 1)),
            ("pk_packstation", -1963.4, 1948.1, (0.87, 0.5)), ("pk_packstation", -1725.6, 1459.7, (0, -1)), ("pk_packstation", -2160.3, 669.1, (-0.14, -0.99))]
# Mobilitätspunkt und Ladesäulen an der Reisewitzer Straße, zwei weitere Ladesäulen, Tischfußball auf dem Bonhoefferplatz, Umlaufsperren an Parkwegen (Ort aus OSM)
EINZELN += [("pk_mobistele", -2054.5, 771.6, (-1, 0.07)), ("pk_ladesaeule", -2054.6, 779.4, (-1, 0.07)), ("pk_ladesaeule", -2054.3, 786.9, (-1, 0.07)), ("pk_ladesaeule", -2053.8, 793.7, (-1, 0.07)),
            # Spielplatz unter den Bäumen östlich der Reisewitzer Straße (z 1096 bis 1124). ANNAHME: Federtier, Turm und Geräteart nach Umriss und Schatten
            ("sp_feder", -1991.1, 1099.3, (-0.4, 0.9)), ("sp_turm", -1998.6, 1117.2, (1, 0)), ("sp_balken", -1993.6, 1117.3, (1, 0.05)),
            ("pk_ladesaeule", -1992.5, 1993.7, (1, 0)), ("pk_ladesaeule", -1760.0, 1678.2, (-0.5, -0.87)), ("pk_kicker", -2077.74, 1285.0, (1, -0.04)), ("pk_grill", -1800.74, 570.12, (0, 1)),
            ("pk_umlauf", -2101.87, 1268.9, (-1, 0.04)), ("pk_umlauf", -2200.48, 1228.16, (-0.97, 0.26)), ("pk_umlauf", -1871.41, 2295.56, (0.76, 0.65)),
            ("pk_umlauf", -1918.64, 2967.77, (-0.31, 0.95)), ("pk_umlauf", -1925.86, 2983.54, (-0.46, 0.89)), ("pk_umlauf", -2291.58, 2624.92, (0.99, -0.17))]
# Möbel im Format der Karte (life.furniture): Art, x, z, Richtung der Vorderseite, Ausführung. Leihräder am Mobilitätspunkt (ANNAHME: drei von fünf
# Plätzen belegt), Sitzgelegenheit am Sandfeld östlich der Reisewitzer Straße (im Bild ein 5,7 m langer Balken), Werbetafel zwischen Reisewitzer und Tharandter Straße (Ort aus OSM, ANNAHME: Richtung)
MOEBEL = [("bicycle", -2055.05, 770.6, (1, -0.07), 2), ("bicycle", -2055.1, 769.9, (1, -0.07), 2), ("bicycle", -2055.2, 768.5, (1, -0.07), 2), ("billboard", -2001.42, 1898.89, (0.45, -0.89), 0),
          ("bench", -1995.7, 1109.35, (0.05, -1), 3), ("bench", -1993.0, 1109.15, (0.05, -1), 3)]
# Spielplätze, die OSM nur als Fläche führt. Lage nach dem Luftbild der Stadt (13.03.2026, Schulhöfe auch 2021). ANNAHME: welches Gerät es ist, nach
# Umriss und Schatten; die Stadt nennt für die Reisewitzer Straße 18 "Klettern / Geräte, Sand"
EINZELN += [("sp_feder", -2097.0, 766.4, (0.5, 0.87)), ("sp_feder", -2095.1, 765.1, (-0.3, 0.95)), ("sp_klettern", -2091.6, 765.4, (0, 1)), ("sp_rutsche", -2086.9, 768.3, (0.75, -0.66)),
            ("sp_turm", -2087.4, 772.6, (0.2, -0.98)), ("sp_balken", -2101.9, 768.6, (0.45, 0.89)), ("sp_balken", -2103.0, 773.0, (0.25, 0.97)), ("sp_wippe", -2098.9, 775.4, (0.4, 0.92)),
            ("sp_tisch", -2084.0, 762.9, (0, 1)),
            ("sp_klettern", -2256.8, 919.2, (0.2, 0.98)), ("sp_turm", -2256.6, 923.6, (0, 1)), ("sp_schaukel", -2307.9, 906.4, (1, 0)),
            ("sp_rutsche", -2315.6, 1319.7, (0.7, 0.7)), ("sp_klettern", -2316.2, 1324.0, (0.9, 0.4))]
# Wartehäuschen der Karte unter den beiden großen Dächern
HALT_WEG = {"408_5654": [[-1925.26, 719.44], [-1895.91, 721.42], [-1894.42, 707.59], [-1923.93, 705.94]]}
# Mauer der Karte: Sitzstufen am Ebertplatz (stünde 1,9 m hoch auf der Wiese) und Verbau der Baugrube Tharandter Straße, die inzwischen bebaut ist
MAUER_WEG = {"408_5654": [[-2389.4, 1345.8], [-1711.6, 990.7], [-1863.1, 602.7], [-1856.9, 650.8], [-1854.5, 601.7], [-1859.5, 648.0], [-1868.65, 984.76]]}

# Bauzäune, die nicht mehr stehen [x0, z0, x1, z1]: Der Wohnblock an der Löbtauer Straße ist auf einem Foto vom August 2026 fertig
BAUZAUN_WEG = {"408_5654": [[-1884.0, 601.0, -1783.0, 684.0], [-1866.0, 593.5, -1783.0, 602.0]]}
# Infotafeln, die loebtau_weisseritz.gd nach Foto baut
TAFEL_WEG = [(-1681.4, 539.77), (-1711.81, 1614.19)]


# Haltepunkt Dresden-Plauen: Stützmauer (OSM 1104136953, im DOM1 6 m weiter nach Süden sichtbar), Höhe des Mauerfußes nach z, Bahnsteigkanten (OSM 1117216620)
MAUER = [(-1940.6, 2248.6), (-1959.0, 2276.9), (-1986.3, 2317.3), (-1990.6, 2323.7)]
FUSS = ([2268, 2311, 2316, 2319, 2322, 2326], [18.3, 18.3, 19.0, 21.2, 23.0, 24.6])
KANTE_W = [(-2022.6, 2395.0), (-2007.0, 2364.8), (-1992.3, 2339.8), (-1976.9, 2315.6), (-1949.8, 2272.1), (-1940.2, 2258.2)]
KANTE_O = [(-2018.7, 2397.2), (-2002.2, 2367.1), (-1985.8, 2341.1), (-1969.9, 2316.0), (-1944.0, 2276.0), (-1935.6, 2261.1)]
STEIG = 25.9                                   # Oberkante im DOM1, auf ganzer Länge gleich
EINZELN.append(("pk_bahnsteigdach", -1955.8, 2288.6, (-0.545, 0.838), STEIG))


# Kunstwerke, für die es ein eigenes Modell gibt: die Karte stellt dort sonst zusätzlich eine allgemeine Skulptur auf (Weißerspitz, Quality Time, Löbte)
KUNST_WEG = {"408_5654": [[-1842.77, 848.53], [-1871.4, 840.7], [-1855.46, 1726.34]]}
# Verputzte Straßenmauer vor Erlweins Straßenbahnerheim, Bünaustraße 6 und 8 (Lage Luftbild 2025, Höhe nach Foto geschätzt), Lücke am Hoftor
# Verlauf der Stützmauer des Bushofs an der Lübecker Straße nach dem Höhensprung im Geländeraster (x, z), Anfang und Ende wie in der Karte
BUSHOF = [(-1944.38, 575.08), (-1948.3, 572.2), (-1950.4, 568.5), (-1953.6, 560.0), (-1957.0, 549.5), (-1962.0, 536.0), (-1969.0, 515.0), (-1975.0, 499.0), (-1974.29, 488.51)]
# Tiefgaragenrampen (mauern.py): Nummer der Straße in OSM -> Breite zwischen den Seitenwänden und Verlauf bis vor das Tor
STRASSEN = {"238946092": [5.9, [[-2165.9, 1676.7], [-2165.7, 1667.5], [-2164.9, 1643.2]]], "269373435": [6.3, [[-2138.2, 633.6], [-2136.0, 638.5], [-2134.2, 643.5], [-2132.5, 649.0], [-2130.9, 654.5], [-2130.1, 658.3]]]}
# Das Haus über der Rampe Mohorner Straße 12 hat keine ebenerdige Durchfahrt
DURCHFAHRT_WEG = ["DESNATPU1000Iqs8"]
HEIM_MAUER = [[(-2232.9, 781.0), (-2232.3, 798.9)], [(-2232.1, 803.0), (-2230.6, 821.4)]]
# Gartenmauer zwischen dem Spielplatz Tharandter/Oederaner Straße und Haus 19 (Lage Luftbild 2018), ANNAHME: Höhe 1,9 m
SPIEL_MAUER = [(-1782.9, 1179.5), (-1749.4, 1166.8)]
# Bänke der Karte, an deren Stelle ein eigenes Modell steht
# Sandflächen, die sport.py mit ihrem Umriss anlegt, dort steht kein Sandkasten
SANDFELD = [(-2245.7, 1255.9), (-1812.2, 477.1)]
BANK_WEG = {"408_5654": [[-1757.11, 1140.25], [-1753.23, 1153.13]]}


def haltepunkt(tiles):
    a = np.fromfile(os.path.join(tiles, "408_5652", "terrain.f32"), "<f4").reshape(2000, 2000)
    mauer = LineString(MAUER)
    west = lambda w: list(mauer.offset_curve(w).coords)                    # noqa: E731  Süden liegt in Laufrichtung, Westen also rechts
    seite = 1 if mauer.offset_curve(1.0).centroid.x < mauer.centroid.x else -1
    band = {w: Polygon(west(0.35 * seite) + west(w * seite)[::-1]).buffer(0) for w in (5.0, 15.0)}
    kappen = []
    for z0, z1, w in [(2270.0, 2311.0, 15.0)] + [(float(z), z + 1.0, 5.0) for z in range(2311, 2325)]:
        teil = band[w].intersection(box(-2100, z0, -1900, z1))
        for g in getattr(teil, "geoms", [teil]):
            if g.area > 0.3:
                kappen.append([[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]] + [round(float(np.interp((z0 + z1) / 2, *FUSS)), 2)])
    tief = {}
    for *ring, h in kappen:
        f = Polygon(ring)
        x0, z0, x1, z1 = f.bounds
        for j in range(int(z0 - 2200) - 1, int(z1 - 2200) + 2):
            for i in range(int(x0 + 3000) - 1, int(x1 + 3000) + 2):
                if f.contains(Point(i - 2999.5, j + 2200.5)) and a[j, i] > h + 0.05:
                    tief[(i, j)] = float(a[j, i]) - h
    print("Haltepunkt Plauen: vor der Stützmauer", len(tief), "m² gesenkt, höchstens", round(max(tief.values()), 2), "m,", len(kappen), "Flächen")
    mitte = [[(p[0] + q[0]) / 2, (p[1] + q[1]) / 2] for p, q in zip(KANTE_W, KANTE_O)]
    n = len(KANTE_W)
    tris = [t for i in range(n - 1) for t in (i, i + 1, 2 * n - 2 - i, i, 2 * n - 2 - i, 2 * n - 1 - i)]
    # Zwei Hälften, damit jede ihre eigene Kante mit Leitstreifen bekommt
    steig = [{"pts": [[round(x, 2), round(z, 2), STEIG] for x, z in list(k) + mitte[::-1]], "tris": tris, "edge": list(range(n)), "h": 0.9, "kind": "rail", "tactile": "rille"}
             for k in (KANTE_W, KANTE_O)]
    return {"kappen": kappen, "bahnsteig": steig,
            "mauer_neu": [{"kind": "retaining_wall", "h": None, "mat": "", "bridge": False, "pts": [list(q) for q in MAUER], "top": 25.5, "bot": 17.9, "thick": 0.55}]}


def kachel(x, z):
    return f"{math.floor((x + 411000) / 2000) * 2}_{math.floor((5656200 - z) / 2000) * 2}"


def boden(tiles):
    """Rasterpunkte unter den Sitzstufen mit der Höhe, die das Gelände dort höchstens haben darf"""
    a = np.fromfile(os.path.join(tiles, "408_5654", "terrain.f32"), "<f4").reshape(2000, 2000)
    linie = stufen.kurve(stufen.KANTE)
    hinten, vorn = LineString(linie), LineString(stufen.versatz(linie, 4.0))
    feld = Polygon(stufen.versatz(linie, 0.55) + stufen.versatz(linie, 4.0)[::-1]).buffer(0)
    aus = []
    x0, z0, x1, z1 = feld.bounds
    for j in range(int(z0 - 200), int(z1 - 200) + 1):
        for i in range(int(x0 + 3000), int(x1 + 3000) + 1):
            p = Point(i - 2999.5, j + 200.5)                               # Rasterpunkte liegen in der Mitte ihres Meters
            if feld.contains(p):
                q = vorn.interpolate(vorn.project(p))
                h = min(float(a[int(q.y - 200), int(q.x + 3000)]), stufen.VORPLATZ + 0.35)
                if a[j, i] > h + 0.02:
                    aus.append([j * 2000 + i, round(h, 2)])
    print("Gelände unter den Stufen:", len(aus), "Punkte, höchstens", round(max(float(a[k // 2000, k % 2000]) - h for k, h in aus), 2), "m tiefer, hinten", round(hinten.length), "m")
    return aus


def main():
    osm, tiles, out = sys.argv[1:4]
    d = json.load(open(osm, encoding="utf-8"))
    drin = lambda x, z: BEREICH[0] < x < BEREICH[2] and BEREICH[1] < z < BEREICH[3]      # noqa: E731
    plaetze = [Polygon(w["p"]).buffer(0) for w in d["wege"] if w["t"].get("leisure") == "playground" and len(w["p"]) > 3]
    haus = []
    for key in ("408_5654", "408_5652"):
        haus += [Polygon(b["rings"][0]).buffer(0) for b in json.load(open(os.path.join(tiles, key, "city.json"), encoding="utf-8"))["buildings"] if len(b["rings"][0]) > 2]
        haus += [Polygon(b["rings"][0]).buffer(0) for b in json.load(open(os.path.join(out, key + ".json"), encoding="utf-8"))["teile"]]
    from shapely.strtree import STRtree
    baum = STRtree(haus)
    res, belegt, weg = {}, [], []

    def gier(x, z):
        nah = min(plaetze, key=lambda p: p.distance(Point(x, z)), default=None)
        if nah is None or nah.distance(Point(x, z)) > 15:
            return round((abs(x * 12.9898 + z * 78.233) % 1.0) * math.tau, 3)
        c = nah.centroid
        return round(math.atan2(-(c.x - x), -(c.y - z)), 3)                    # Vorderseite (-Z) zur Platzmitte

    wege = [LineString(w["p"]) for w in d["wege"] if w["t"].get("highway") in ("footway", "path", "cycleway", "pedestrian", "service", "residential", "living_street") and len(w["p"]) > 1 and drin(*w["p"][0])]

    def zum_weg(x, z):
        w = min(wege, key=lambda q: q.distance(Point(x, z)))
        q = w.interpolate(w.project(Point(x, z)))
        return round(math.atan2(-(q.x - x), -(q.y - z)), 3)

    def setzen(modell, x, z, was, dreh=None):
        p = Point(x, z).buffer(MASS[modell])
        if any(haus[i].intersects(p) for i in baum.query(p)):
            weg.append((was, round(x), round(z), "Haus"))
            return
        if any(p.intersection(q).area > 0.35 * min(p.area, q.area) for q, m in belegt if m != "sp_sandkasten" and modell != "sp_sandkasten"):
            weg.append((was, round(x), round(z), "Platz belegt"))
            return
        belegt.append((p, modell))
        res.setdefault(kachel(x, z), {}).setdefault("geraete", []).append([modell, round(x, 2), round(z, 2), gier(x, z) if dreh is None else dreh])
    for modell, x, z, (dx, dz), *rest in EINZELN:                          # zuerst, sie gehen vor
        belegt.append((Point(x, z).buffer(0.8), modell))
        res.setdefault(kachel(x, z), {}).setdefault("geraete", []).append([modell, x, z, round(math.atan2(-dx, -dz), 3), *rest])
    eintraege = [(q["t"], *q["p"]) for q in d["punkte"]]
    eintraege += [(w["t"], *(Polygon(w["p"]).centroid.coords[0] if len(w["p"]) > 3 else LineString(w["p"]).centroid.coords[0])) for w in d["wege"] if "playground" in w["t"]]
    for t, x, z in eintraege:
        if not drin(x, z) or t.get("access") == "private":
            continue
        if any(math.dist((x, z), q) < 3.0 for q in SANDFELD):
            continue
        art = t.get("playground")
        if art in MODELL:
            setzen(MODELL[art], x, z, art)
        elif art:
            weg.append((art, round(x), round(z), "kein Modell"))
        elif t.get("natural") == "stone" and "name" not in t:
            setzen("pk_findling", x, z, "stone", round((abs(x * 12.9898 + z * 78.233) % 1.0) * math.tau, 3))
        elif t.get("information") == "board" and t.get("board_type") in ("history", "nature", "notice") and t.get("support") != "wall" and "Hauswand" not in t.get("description", ""):
            if not any(math.dist((x, z), q) < 1.0 for q in TAFEL_WEG):
                setzen("pk_tafel", x, z, "board", zum_weg(x, z))
        elif t.get("leisure") == "fitness_station" and t.get("sport") == "fitness" and x < -2200:
            setzen("pk_fitness", x, z, "fitness_station")
        elif t.get("leisure") == "picnic_table":
            setzen("sp_tisch", x, z, "picnic_table")
        elif t.get("sport") == "table_tennis":
            res.setdefault(kachel(x, z), {}).setdefault("platten", []).append([round(x, 2), round(z, 2), gier(x, z)])
    for w in d["wege"]:
        t, p = w["t"], w["p"]
        if t.get("barrier") != "hedge" or len(p) < 2 or not drin(*p[0]):
            continue
        l = LineString(p)
        nah = [haus[i] for i in baum.query(l.buffer(0.6))]
        rest = l.difference(unary_union(nah).buffer(0.6)) if nah else l
        hoch = min(max(float(t.get("height", "1.2").split()[0].replace(",", ".")), 0.5), 3.0)
        for s in getattr(rest, "geoms", [rest]):
            if s.length > 1.0:
                c = s.centroid
                res.setdefault(kachel(c.x, c.y), {}).setdefault("hecken", []).append({"art": "schnitt", "hoehe": hoch, "breite": 0.7, "punkte": [[round(a, 2), round(b, 2)] for a, b in s.coords]})
    for key, r in sorted(res.items()):
        r = {k: r.get(k, []) for k in ("geraete", "platten", "hecken")}
        r["mauer_weg"] = MAUER_WEG.get(key, [])
        r["bauzaun_weg"] = BAUZAUN_WEG.get(key, [])
        r["halt_weg"] = HALT_WEG.get(key, [])
        r["kunst_weg"] = KUNST_WEG.get(key, [])
        r["bank_weg"] = BANK_WEG.get(key, [])
        a = np.fromfile(os.path.join(tiles, key, "terrain.f32"), "<f4").reshape(2000, 2000)
        ost, nord = int(key[:3]) * 1000 - 411000, 5656200 - (int(key[4:]) + 2) * 1000          # linke obere Ecke der Kachel
        r["moebel"] = [[m, x, z, round(math.atan2(-dx, -dz), 3), round(float(a[int(z - nord), int(x - ost)]), 2), v] for m, x, z, (dx, dz), v in MOEBEL if kachel(x, z) == key]
        if key == "408_5654":
            r["mauer_neu"] = [{"kind": "wall", "h": 1.25, "mat": "", "bridge": False, "pts": [list(q) for q in m], "thick": 0.3} for m in HEIM_MAUER]
            r["mauer_neu"].append({"kind": "wall", "h": 1.9, "mat": "", "bridge": False, "pts": [list(q) for q in SPIEL_MAUER], "thick": 0.4})
            # Zaun der 35. Oberschule: Straßenseite und Tor sind eigene Modelle (bauten.py), der Rest der Linie bleibt
            with open(os.path.join(tiles, key, "city.json"), encoding="utf-8") as f:
                mauern = json.load(f)["barriers"]
            schule = next(b for b in mauern if b["pts"] and math.dist(b["pts"][0][:2], (-2389.4, 1345.8)) < 0.3)
            # Stützmauer des Bushofs an der Lübecker Straße: Die Karte führt sie bis zu 5 m vor dem Geländesprung, hier folgt sie ihm
            hof = next(b for b in mauern if b["pts"] and math.dist(b["pts"][0][:2], BUSHOF[0]) < 0.3)
            r["mauer_neu"].append(hof | {"pts": [list(q) for q in BUSHOF]})
            # Hofmauer nördlich der Stadtvillen (OSM 141655331): im Luftbild 2 m weiter nördlich als in der Karte
            r["mauer_neu"].append({"kind": "wall", "h": None, "mat": "", "bridge": False, "pts": [[-1821.6, 991.2], [-1860.6, 1004.3], [-1868.65, 984.76]]})
            r["mauer_neu"].append(schule | {"pts": [q for i, q in enumerate(schule["pts"]) if i >= next(j for j, p in enumerate(schule["pts"]) if p[0] > -2347.0)]})
            r["strassen"], r["durchfahrt_weg"] = STRASSEN, DURCHFAHRT_WEG
        r["boden"] = boden(tiles) if key == "408_5654" else []
        if key == "408_5652":
            r.update(haltepunkt(tiles))
        json.dump(r, open(os.path.join(out, f"parks_{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(key, {k: len(v) for k, v in r.items()}, "Hecken m", round(sum(LineString(h["punkte"]).length for h in r["hecken"])))
    print("ausgelassen", weg)


if __name__ == "__main__":
    main()
