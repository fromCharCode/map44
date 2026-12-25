"""Löbtau Süd: Sportplätze und Spielflächen mit farbigem Belag für scripts/loebtau_sport.gd.

  sport.py <ausgabeordner>

Die Karte zeichnet Bolzplätze als Rasen mit Mähstreifen. An der Turnhalle Bünaustraße, auf dem Schulhof bei (-2295, 919) und im Rathauspark liegt
Kunststoff, dazu kommen Laufbahnen, Ballfangzäune, Tore und Körbe. Lage, Farben und Linien: gemessen an den Orthophotos der Landeshauptstadt Dresden
2021 und 2025/2026 (Laufbahnen: Mittellinien aus OpenStreetMap). Zaunhöhen: Schattenlänge und DOM1. Der Spielplatz Reisewitzer Straße 18 ist nach 2021
neu angelegt, seine Beläge stammen aus dem Bild vom 13.03.2026.
ANNAHMEN: Lage der Zauntore, Tiefe der Fußballtore, Zahl der Sprintbahnen auf dem Schulhof, Farbwerte (Bilder überbelichtet).

Ergebnis sport_<kachel>.json: "weg" [x, z] (Plätze der Karte, die entfallen), "flaechen" und "linien" {"art", "farbe" linear, "p": Dreiecke [x, z, ...]},
"kahl" [Spalte, Zeile] (2-m-Zellen des Bewuchsbilds unter den Belägen, dort darf kein Gras wachsen),
"plaetze" {"mitte", "zaun" [x0, z0, x1, z1, Höhe], "tore" [x, z, Gier nach außen, Breite, Höhe], "koerbe" [x, z, Gier ins Feld], "netze"}.
Quellen: © Landeshauptstadt Dresden, Orthophotos (nur ausgemessen); © OpenStreetMap-Mitwirkende, ODbL 1.0; © GeoSN, DOM1, dl-de/by-2-0.
"""
import json
import math
import os
import sys

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROT, ROT_ALT, GRUEN = [0.256, 0.055, 0.045], [0.19, 0.063, 0.05], [0.058, 0.112, 0.024]
ROT_BAHN = [0.17, 0.042, 0.032]                  # Laufbahn neben dem Platz, auf dem Foto von 2022 deutlich dunkler als der Platz
BLAU, SAND, HELL, ERDE, BETON = [0.134, 0.227, 0.249], [0.42, 0.30, 0.163], [0.42, 0.36, 0.28], [0.22, 0.16, 0.105], [0.33, 0.32, 0.30]
ASPHALT, EPDM = [0.062, 0.062, 0.064], [0.40, 0.33, 0.235]
WEISS, GELB, DUNKEL = [0.62, 0.62, 0.60], [0.52, 0.36, 0.04], [0.05, 0.03, 0.03]
RASTER = 1.0                                   # Dreiecke im Raster des Geländes, sonst stößt an Kuppen der Boden durch

flaechen, linien, plaetze, weg, formen = [], {}, [], [], []


def dreiecke(form):
    aus = []
    x0, z0, x1, z1 = form.bounds
    for i in range(math.floor(x0 / RASTER), math.ceil(x1 / RASTER)):
        for j in range(math.floor(z0 / RASTER), math.ceil(z1 / RASTER)):
            teil = form.intersection(box(i * RASTER, j * RASTER, (i + 1) * RASTER, (j + 1) * RASTER))
            for g in getattr(teil, "geoms", [teil]):
                if g.geom_type != "Polygon" or g.area < 0.0005:
                    continue
                for t in constrained_delaunay_triangles(g).geoms:
                    p = list(t.exterior.coords)[:3]
                    if (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1]) < 0:
                        p = p[::-1]                                        # von oben im Uhrzeigersinn, das ist in Godot die Vorderseite
                    aus += [round(v, 3) for q in p for v in q]
    return aus


def flaeche(art, farbe, form):
    formen.append(form)
    flaechen.append({"art": art, "farbe": farbe, "p": dreiecke(form)})


def strich(farbe, punkte, breite=0.05):
    linien.setdefault(tuple(farbe), []).append(LineString(punkte).buffer(breite / 2, cap_style="flat", join_style="mitre"))


class Feld:
    """Rechteckiges Feld aus vier gemessenen Ecken (NW, NO, SO, SW): u läuft in m von der Mitte nach Osten, v nach Süden"""

    def __init__(self, ecken):
        self.e = np.array(ecken, float)
        self.m = self.e.mean(0)
        u = (self.e[1] + self.e[2] - self.e[0] - self.e[3]) / 2
        v = (self.e[2] + self.e[3] - self.e[0] - self.e[1]) / 2
        self.l, self.b = float(np.hypot(*u)), float(np.hypot(*v))
        self.u, self.v = u / self.l, v / self.b
        self.ring = Polygon(self.e)

    def p(self, u, v):
        return tuple(self.m + self.u * u + self.v * v)

    def linie(self, farbe, pkt, breite=0.05):
        strich(farbe, [self.p(*q) for q in pkt], breite)

    def rechteck(self, farbe, a, b, c, d, breite=0.05):
        self.linie(farbe, [(a, b), (c, b), (c, d), (a, d), (a, b)], breite)

    def bogen(self, farbe, u, v, r, w0, w1, breite=0.05, teile=0):
        """Kreisbogen, Winkel in Grad ab der u-Achse; teile > 0: gestrichelt"""
        n = max(6, int(abs(w1 - w0) * math.pi / 180 * r / 0.4))
        k = [self.p(u + r * math.cos(math.radians(w0 + (w1 - w0) * i / n)), v + r * math.sin(math.radians(w0 + (w1 - w0) * i / n))) for i in range(n + 1)]
        if not teile:
            return strich(farbe, k, breite)
        for i in range(0, n, 2 * teile):
            strich(farbe, k[i:i + teile + 1], breite)

    def gier(self, u, v):
        d = self.u * u + self.v * v
        return round(math.atan2(-d[0], -d[1]), 4)


def zaun(punkte):
    """Zug aus [x, z, Höhe bis zum nächsten Punkt oder None für ein offenes Tor]; Höhe als Paar: Oberkante und Unterkante über einer Tür"""
    return [[round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), *(a[2] if isinstance(a[2], tuple) else (a[2],))] for a, b in zip(punkte, punkte[1:]) if a[2]]


def korb_feld(f, um, vm, lang, quer, farbe):
    """Basketballfeld, das in v-Richtung liegt"""
    h, q = lang / 2, quer / 2
    f.rechteck(farbe, um - q, vm - h, um + q, vm + h)
    f.linie(farbe, [(um - q, vm), (um + q, vm)])
    f.bogen(farbe, um, vm, 1.8, 0, 360)
    for s in (-1, 1):
        f.rechteck(farbe, um - 2.45, vm + s * h, um + 2.45, vm + s * (h - 5.8))
        f.bogen(farbe, um, vm + s * (h - 5.8), 1.8, 0, -180 * s)
        f.bogen(farbe, um, vm + s * (h - 1.575), 6.75, 0, -180 * s)


def buenaustrasse():
    platz = Feld([(-2264.3, 1173.9), (-2220.2, 1171.1), (-2218.6, 1197.5), (-2262.8, 1200.0)])
    flaeche("kunststoff", ROT, platz.ring)
    hand = Feld([(-2261.9, 1177.1), (-2222.1, 1174.7), (-2220.75, 1194.5), (-2260.75, 1196.9)])
    hand.rechteck(GELB, -20, -10, 20, 10)
    hand.linie(GELB, [(0, -10), (0, 10)])
    for s in (-1, 1):
        for r, t in ((6.0, 0), (9.0, 1)):                                  # Torraum und gestrichelte Freiwurflinie
            a = math.degrees(math.asin(min(1.0, 8.5 / r)))                 # der Kreis um den Pfosten endet an der Seitenlinie
            for w in (-1, 1):
                hand.bogen(GELB, s * 20, w * 1.5, r, w * (a if s < 0 else 180 - a), 0 if s < 0 else 180 * w, teile=t)
            hand.linie(GELB, [(s * (20 - r), -1.5), (s * (20 - r), 1.5)])
        hand.linie(GELB, [(s * 13, -0.5), (s * 13, 0.5)])
    ku, kv = (np.array([-2241.7, 1185.7]) - hand.m) @ hand.u, (np.array([-2241.7, 1185.7]) - hand.m) @ hand.v
    korb_feld(hand, ku, kv, 23.4, 14.6, DUNKEL)
    p = platz.p
    l, b = platz.l / 2, platz.b / 2
    plaetze.append({
        "mitte": [round(v, 2) for v in platz.m],
        # Stirnseiten und die ersten 6,3 bzw. 4,8 m der Längsseiten 6,2 m hoch, dazwischen 4,1 m. Stahlnetz und zweiflügelige Tür im hohen Teil der Südseite
        # nach dem Foto des Stadtarchivs 17.6.2.40-040076. ANNAHME: eine gleiche Tür in der Nordostecke
        "netzzaun": 1,
        "tueren": [[*(round(v, 2) for q in (p(s * (l - 6.3), -s * b), p(s * (l - 3.15), -s * b)) for v in q), 2.1] for s in (-1, 1)],
        "zaun": zaun([(*p(-l, -b), 6.2), (*p(-l + 6.3, -b), 4.1), (*p(l - 6.3, -b), (6.2, 2.15)), (*p(l - 3.15, -b), 6.2), (*p(l, -b), 6.2), (*p(l, b), 6.2), (*p(l - 4.8, b), 4.1),
                      (*p(-l + 6.3, b), (6.2, 2.15)), (*p(-l + 3.15, b), 6.2), (*p(-l, b), 6.2), (*p(-l, -b), 0)]),
        "tore": [[*(round(v, 2) for v in hand.p(s * 20, 0)), hand.gier(s, 0), 3.0, 2.0] for s in (-1, 1)],
        "koerbe": [[*(round(v, 2) for v in hand.p(ku, kv + s * 12.4)), hand.gier(0, -s)] for s in (-1, 1)]})
    # Rundbahn (zwei Bahnen), Sprintbahn (vier Bahnen) und Anlauf der Weitsprunggrube gehen ineinander über
    ring = [(-2258.6, 1208.55), (-2262.54, 1205.56), (-2264.51, 1203.21), (-2265.72, 1199.33), (-2267.45, 1174.27), (-2266.68, 1171.62), (-2264.87, 1169.17), (-2261.94, 1167.53),
            (-2225.45, 1165.21), (-2222.25, 1166.23), (-2219.3, 1168.13), (-2217.25, 1170.57), (-2216.09, 1173.16), (-2214.7, 1195.02), (-2215.48, 1197.58), (-2216.81, 1199.34),
            (-2219.12, 1201.33)]
    sprint = [(-2321.42, 1227.52), (-2273.89, 1217.04), (-2207.67, 1202.46), (-2208.75, 1197.57), (-2216.81, 1199.34), (-2258.6, 1208.55), (-2277.28, 1212.67), (-2322.5, 1222.62)]
    anlauf = [(-2270.42, 1183.62), (-2268.93, 1209.9)]
    halle = box(-2297, 1181, -2272.0, 1212)
    rund = LineString(ring)
    bahn = unary_union([rund.buffer(1.35, cap_style="flat"), Polygon(sprint), LineString(anlauf).buffer(1.95, cap_style="flat")]).difference(platz.ring.buffer(0.6, join_style="mitre")).difference(halle)
    flaeche("kunststoff", ROT_BAHN, bahn)
    flaeche("beton", BETON, platz.ring.buffer(0.55, join_style="mitre").difference(platz.ring))
    strich(WEISS, ring)
    a0, a1 = np.array([-2321.96, 1225.07]), np.array([-2208.2, 1200.0])
    d = (a1 - a0) / np.hypot(*(a1 - a0))
    q = np.array([-d[1], d[0]])
    for k in range(-2, 3):
        strich(WEISS, [a0 + d * 2.7 + q * 1.21 * k, a1 - d * 8.4 + q * 1.21 * k])
    for s in (2.7, 52.7, 63.0, 77.7, 102.7):                               # Start, Marken und Ziel, wie im Bild
        strich(WEISS, [a0 + d * s - q * 2.42, a0 + d * s + q * 2.42])
    n = np.array([0.9984, -0.0567])
    for k in (-1.9, 0.0, 1.9):
        strich(WEISS, [np.array(anlauf[0]) + n * k, np.array(anlauf[1]) + n * k])
    weg.append([-2241.08, 1186.03])


def schulhof():
    f = Feld([(-2304.7, 902.6), (-2288.4, 901.75), (-2285.75, 935.9), (-2303.1, 936.9)])
    l, b = f.l / 2, f.b / 2                                                # hier liegt die lange Seite in v-Richtung
    flaeche("kunststoff", ROT, f.ring)
    f.rechteck(WEISS, -l + 0.5, -b + 1.6, l - 0.5, b - 1.6)
    f.linie(WEISS, [(-l + 0.5, 0), (l - 0.5, 0)])
    f.bogen(WEISS, 0, 0, 1.45, 0, 360)
    for s in (-1, 1):
        f.rechteck(WEISS, -4.6, s * (b - 1.6), 4.6, s * (b - 7.2))
    p = f.p
    plaetze.append({
        "mitte": [round(v, 2) for v in f.m],
        "zaun": zaun([(*p(-l - 0.3, -b - 0.3), 4.9), (*p(l + 0.3, -b - 0.3), 4.9), (*p(l + 0.3, b - 2.0), None), (*p(l + 0.3, b - 0.6), 4.9), (*p(l + 0.3, b + 0.3), 4.9),
                      (*p(-l - 0.3, b + 0.3), 4.9), (*p(-l - 0.3, -b - 0.3), 0)]),
        "tore": [[*(round(v, 2) for v in p(-0.4, s * (b - 1.7))), f.gier(0, s), 3.0, 2.0] for s in (-1, 1)],
        "koerbe": [[-2304.1, 913.8, f.gier(1, 0)]]})
    bahn = Polygon([(-2254.21, 936.09), (-2284.59, 938.26), (-2300.53, 939.32), (-2300.14, 945.5), (-2253.74, 942.44)]).difference(f.ring.buffer(0.8))
    flaeche("kunststoff", ROT_ALT, bahn)
    for k in range(1, 5):
        w = k / 5
        strich(WEISS, [(-2300.0 + 0.39 * w, 939.36 + 6.1 * w), (-2254.6 + 0.47 * w, 936.13 + 6.3 * w)])
    # Spielfläche östlich davon, im Umriss wie im Luftbild 2021
    flaeche("sand", HELL, Polygon([(-2262.8, 917.5), (-2260.5, 915.6), (-2257.0, 914.9), (-2253.6, 916.3), (-2250.8, 920.3), (-2250.3, 925.0), (-2251.6, 928.6), (-2254.6, 929.9),
                                   (-2257.8, 928.4), (-2261.0, 924.6), (-2262.9, 921.0)]).buffer(0.6))
    weg.append([-2295.28, 919.18])


def rathauspark():
    f = Feld([(-1861.2, 856.9), (-1853.0, 860.8), (-1860.8, 877.5), (-1869.1, 873.6)])
    l, b = f.l / 2, f.b / 2
    flaeche("kunstrasen", GRUEN, f.ring)
    f.rechteck(WEISS, -l + 0.5, -b + 0.6, l - 0.5, b - 0.6, 0.08)
    f.linie(WEISS, [(-l + 0.5, 0), (l - 0.5, 0)], 0.08)
    for s in (-1, 1):
        f.rechteck(WEISS, -1.9, s * (b - 0.6), 1.9, s * (b - 2.7), 0.08)
    f.rechteck(GELB, -l + 1.6, -b + 3.4, l - 1.6, b - 3.4)
    p = f.p
    plaetze.append({"mitte": [round(v, 2) for v in f.m],
                    "zaun": zaun([(*p(-l, -b), 3.4), (*p(l, -b), 3.4), (*p(l, b), 3.4), (*p(-l, b), 3.4), (*p(-l, 1.0), None), (*p(-l, -0.4), 3.4), (*p(-l, -b), 0)]),
                    "tore": [[*(round(v, 2) for v in p(0, s * (b - 1.2))), f.gier(0, s), 2.4, 1.6] for s in (-1, 1)]})
    weg.append([-1861.02, 867.22])


def spielflaechen():
    # Reisewitzer Straße 18: blauer Fallschutzbelag im Westen, daneben Sand. Der Südteil liegt im Bild im Hausschatten, sein Rand ist unsicher
    grenze = [(-2099.4, 764.05), (-2099.5, 768.0), (-2098.1, 770.7), (-2096.8, 772.7), (-2096.3, 777.0), (-2097.7, 779.5)]
    flaeche("kunststoff", BLAU, Polygon(grenze + [(-2101.1, 778.3), (-2103.3, 776.7), (-2104.1, 773.0), (-2104.5, 764.2)]))
    flaeche("sand", SAND, Polygon(grenze + [(-2094.8, 780.7), (-2091.1, 781.8), (-2087.5, 780.0), (-2084.5, 777.3), (-2082.8, 773.7), (-2082.8, 771.0), (-2083.9, 768.3),
                                            (-2083.8, 766.7), (-2086.1, 763.7), (-2087.1, 763.0), (-2089.5, 763.3)]))
    # Hof an der Clara-Zetkin-Straße: Kunstrasen, zwei Sandflächen am Baum
    flaeche("kunstrasen", GRUEN, Polygon([(-2316.6, 1305.0), (-2303.0, 1304.0), (-2302.4, 1311.4), (-2316.0, 1312.0)]))
    flaeche("sand", SAND, Polygon([(-2318.8, 1318.4), (-2316.6, 1317.8), (-2311.4, 1318.0), (-2310.8, 1320.0), (-2312.0, 1322.0), (-2315.0, 1321.8), (-2318.6, 1320.6)]))
    flaeche("sand", SAND, Point(-2316.2, 1324.0).buffer(1.9))
    # Volksbadgarten und Spielplatz an der Columbusstraße: Sandfelder nach dem Umriss aus OpenStreetMap, der am Volksbad mit dem Bild von 2021 übereinstimmt
    flaeche("sand", SAND, Polygon([(-2251.3, 1250.1), (-2244.5, 1264.0), (-2240.3, 1262.5), (-2246.3, 1248.0)]))
    flaeche("sand", SAND, Polygon([(-1817.3, 474.4), (-1814.5, 480.2), (-1809.9, 480.4), (-1806.9, 477.2), (-1811.0, 473.9)]))
    # Spielplatz unter den Bäumen östlich der Reisewitzer Straße: tropfenförmiges Sandfeld mit Bohlenrand im Norden und Süden, weiter südlich zwei ausgetretene Sandstellen
    flaeche("sand", SAND, Polygon([(-1991.2, 1096.2), (-1992.4, 1096.8), (-1994.4, 1098.7), (-1995.9, 1101.2), (-1996.5, 1104.2), (-1996.2, 1106.9), (-1994.8, 1108.1), (-1992.9, 1108.7), (-1991.5, 1108.1),
                                   (-1990.4, 1107.0), (-1988.9, 1105.0), (-1989.3, 1102.5), (-1990.1, 1100.0), (-1990.2, 1096.8)]))
    flaeche("sand", ERDE, Polygon([(-1999.8, 1121.4), (-1997.2, 1120.8), (-1996.9, 1123.6), (-1998.0, 1124.4), (-1999.2, 1123.8)]))
    flaeche("sand", ERDE, Polygon([(-1991.0, 1115.8), (-1989.8, 1115.4), (-1989.4, 1118.2), (-1990.6, 1119.2), (-1992.4, 1120.6), (-1992.2, 1119.2), (-1990.9, 1117.6)]))
    # Columbusstraße: Volleyballfeld in der Wiese, ausgetreten sind nur zwei Stellen. Die Karte legt dort eine rote Platte an
    for r in ([(-2.8, -2.2), (0.4, -2.9), (2.9, -2.4), (3.1, 1.9), (0.6, 2.8), (-2.6, 2.5)],):
        for x, s in ((-1765.6, 1), (-1758.9, -1)):
            flaeche("sand", ERDE, Polygon([(x + a * s, 522.3 + b) for a, b in r]).buffer(0.5))
    plaetze.append({"mitte": [-1762.0, 522.9], "netze": [[-1762.2, 518.1, -1761.6, 527.8, 2.35]]})
    weg.append([-1761.85, 521.41])


def oederaner():
    """Spielplatz Tharandter/Oederaner Straße: Asphaltfeld, darauf eine Wolke aus sandfarbenem Fallschutzbelag mit den vier Kletterfelsen und Inseln.
    Umrisse aus dem Bild von 2018, in dem der Hausschatten kürzer ist als 2025"""
    def welt(*q):
        return [(round(-1805 + a / 14, 2), round(1118 + b / 14, 2)) for a, b in q]

    def weich(form):
        return form.buffer(0.6).buffer(-1.2).buffer(0.6)
    wolke = weich(Polygon(welt((545, 247), (570, 249), (597, 265), (613, 290), (619, 320), (615, 352), (601, 385), (620, 395), (638, 420), (646, 455), (641, 492), (622, 514), (600, 521), (580, 517),
                               (568, 523), (580, 540), (596, 562), (603, 588), (596, 612), (575, 630), (548, 638), (520, 635), (497, 620), (478, 597), (462, 573), (440, 552), (412, 535), (392, 525),
                               (397, 500), (410, 475), (432, 457), (458, 450), (490, 450), (512, 455), (526, 440), (532, 415), (530, 390), (512, 372), (502, 345), (500, 310), (510, 275), (525, 255))))
    inseln = [weich(Polygon(welt((349, 604), (362, 620), (369, 640), (364, 660), (347, 671), (331, 660), (325, 640), (334, 618)))), Point(*welt((430, 616))[0]).buffer(1.85), Point(*welt((661, 640))[0]).buffer(0.9),
              Point(*welt((187, 722))[0]).buffer(1.7)]
    hell = unary_union([wolke, *inseln])
    feld = Polygon(welt((600, 205), (636, 190), (648, 226), (662, 300), (676, 380), (690, 470), (699, 545), (692, 590), (655, 640), (650, 690), (560, 712), (470, 762), (365, 800), (290, 806), (190, 806), (163, 742),
                        (133, 668), (165, 640), (230, 612), (285, 592), (318, 556), (360, 528), (400, 525), (440, 480), (520, 460), (536, 420), (535, 385), (506, 350), (505, 300), (530, 252)))
    flaeche("asphalt", ASPHALT, weich(feld).difference(hell.buffer(0.01)))
    flaeche("kunststoff", EPDM, hell)


def kahl():
    alles = unary_union(formen)
    zellen = set()
    for g in getattr(alles, "geoms", [alles]):
        x0, z0, x1, z1 = g.bounds
        for i in range(int((x0 + 3000) // 2), int((x1 + 3000) // 2) + 1):
            for j in range(int((z0 - 200) // 2), int((z1 - 200) // 2) + 1):
                if g.intersection(box(i * 2 - 3000, j * 2 + 200, i * 2 - 2998, j * 2 + 202)).area > 0.15:
                    zellen.add((i, j))
    return [list(q) for q in sorted(zellen)]


def main():
    out = sys.argv[1]
    for f in (buenaustrasse, schulhof, rathauspark, spielflaechen, oederaner):
        f()
    res = {"weg": weg, "plaetze": plaetze, "flaechen": flaechen, "kahl": kahl(),
           "linien": [{"farbe": list(k), "p": [v for t in unary_union(g).geoms for v in dreiecke(t)]} for k, g in linien.items()]}
    with open(os.path.join(out, "sport_408_5654.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    print("Flächen", [(f["art"], len(f["p"]) // 6) for f in flaechen], "Linien", [len(f["p"]) // 6 for f in res["linien"]], "Zaun m",
          [round(sum(math.dist(z[:2], z[2:4]) for z in p.get("zaun", []))) for p in plaetze])


if __name__ == "__main__":
    main()
