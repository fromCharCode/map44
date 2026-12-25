"""Befestigte Flächen in den Parks von Löbtau Süd als Umrisse für die Bodenmaske (tools/wegraender.py, tools/wegebelag.py).

Die Bodenmaske zeichnet jeden Parkweg 2 m breit und kennt keine Plätze in Parks. Am Bonhoefferplatz sind die Wege gut 3 m breit,
um die vier Rondelle liegt ein Ring, und der Spielplatz West ist eine große befestigte Fläche. Mittellinien: OpenStreetMap,
Breiten, Ringe und Platzflächen: am Luftbild gemessen (20 cm, Lagegenauigkeit etwa 0,4 m).

Aufruf: python3 parkflaechen.py <osm.json> <Ziel.json> [<Rasenumrisse.json>], braucht shapely. Ergebnis: {"frei": [ring], "flaechen": [{"name", "belag", "ring",
"loecher"}], "gruen": [ring]}. In "gruen" führt die Karte befestigte Plätze, wo Rasen liegt. In "frei" gelten nur diese Flächen, die gerasterten Wege der Karte entfallen dort. Punkte in Weltmetern [x, z],
Belag wie das Merkmal surface in OpenStreetMap.
"""
import json
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import stufen

# Bonhoefferplatz: Wege der beiden Hälften, Breite in m
WEGE = {24525658: 3.3, 24525659: 3.3, 24525660: 3.3, 24525661: 3.3, 24525663: 3.3, 24525664: 3.3, 24525665: 3.3, 24525666: 3.3,
        24525667: 3.0, 24525669: 3.3, 24525670: 3.3, 24525672: 3.3, 23626043: 3.3, 30167831: 3.3, 84473918: 3.0, 158533254: 3.6,
        158533255: 3.6, 176049481: 2.6}
# Rondelle: Mitte des Beets, Radius des Grüns, Mitte und Radius der Wegfläche
RONDELLE = [((-2069.3, 1238.7), 4.8, (-2068.4, 1237.6), 8.0), ((-1986.9, 1232.7), 4.5, (-1987.0, 1232.4), 8.1),
            ((-1982.8, 1293.3), 4.2, (-1982.8, 1293.0), 7.4), ((-2064.9, 1298.4), 4.5, (-2064.5, 1297.8), 8.1)]
SPIELPLATZ_WEST = [(-2094.2, 1236.0), (-2090.5, 1237.8), (-2084.4, 1239.4), (-2081.2, 1246.5), (-2075.8, 1252.0), (-2071.4, 1254.5),
                   (-2070.6, 1264.6), (-2064.5, 1265.6), (-2061.8, 1259.4), (-2055.0, 1260.3), (-2054.6, 1276.6), (-2058.6, 1278.0),
                   (-2071.6, 1278.4), (-2076.4, 1284.0), (-2080.2, 1293.0), (-2080.0, 1300.4), (-2088.6, 1301.0), (-2089.2, 1282.0),
                   (-2091.6, 1276.0), (-2093.6, 1262.0), (-2093.0, 1250.0)]

ZUGAENGE = [[(-2097.2, 1268.6), (-2092.7, 1268.6), (-2090.2, 1280.0), (-2091.8, 1279.3), (-2093.4, 1272.7), (-2097.2, 1271.4)],
            [(-2090.4, 1299.5), (-2086.9, 1299.5), (-2085.9, 1312.7), (-2088.8, 1317.7), (-2090.2, 1309.1)]]
SAND = {"Bonhoefferplatz Spielplatz Nordost": [(-1977.0, 1229.5), (-1968.8, 1223.8), (-1964.7, 1222.7), (-1960.6, 1227.3), (-1958.8, 1238.2),
                                               (-1961.1, 1243.6), (-1964.7, 1245.9), (-1970.2, 1242.7), (-1972.9, 1236.4), (-1977.6, 1232.7)],
        "Bonhoefferplatz Spielplatz Südost": [(-1962.9, 1277.3), (-1957.5, 1276.8), (-1955.2, 1281.8), (-1955.5, 1290.0), (-1957.5, 1291.4),
                                              (-1967.5, 1294.5), (-1974.7, 1290.9), (-1972.9, 1287.7), (-1966.5, 1282.3)]}
# Spielplatz Tharandter Straße/Oederaner Straße: Sandfläche aus verschmolzenen Kreisen [x, z, Radius] in einer Asphaltfläche. ANNAHME: Südteil
# ab z 1165, im Luftbild verschattet
OEDERANER_SAND = [(-1765.3, 1140.2, 4.8), (-1763.8, 1150.2, 4.9), (-1771.6, 1153.0, 5.4), (-1766.2, 1158.6, 4.2), (-1774.4, 1161.8, 1.9),
                  (-1780.4, 1163.2, 1.6)]
OEDERANER = [(-1786.2, 1161.7), (-1784.2, 1158.3), (-1780.0, 1156.0), (-1776.2, 1155.8), (-1772.9, 1157.9), (-1769.2, 1160.0), (-1761.7, 1159.2),
             (-1758.3, 1153.3), (-1759.6, 1140.8), (-1765.0, 1127.5), (-1762.1, 1125.0), (-1759.6, 1130.8), (-1755.0, 1150.0), (-1755.0, 1155.8),
             (-1758.3, 1161.7), (-1765.0, 1166.7), (-1765.8, 1171.7), (-1764.2, 1180.0), (-1780.8, 1180.0), (-1781.7, 1166.7), (-1790.0, 1166.7)]
# Spielplatz Reisewitzer Straße 18: helle Fläche mit Fallschutzsand in der Mitte. Dölzschener Straße: Weg mit Sandfläche
REISEWITZER = [(-2105.2, 763.5), (-2076.1, 760.4), (-2075.5, 771.2), (-2074.0, 785.0), (-2087.5, 785.8), (-2088.0, 781.2), (-2094.8, 780.8),
               (-2098.6, 778.3), (-2102.3, 778.2), (-2104.4, 775.0)]
REISEWITZER_SAND = [(-2100.2, 764.3), (-2088.6, 762.9), (-2086.5, 766.8), (-2088.3, 770.0), (-2094.0, 771.8), (-2098.6, 770.0)]
DOELZSCHENER = [(-2335.5, 1432.1), (-2333.0, 1431.2), (-2324.7, 1432.1), (-2317.2, 1429.6), (-2309.7, 1431.2), (-2308.0, 1439.2), (-2308.8,
                1444.2), (-2310.7, 1443.3), (-2316.3, 1441.7), (-2319.7, 1443.8), (-2321.8, 1440.0), (-2320.5, 1435.4), (-2325.5, 1433.8),
                (-2333.0, 1433.5)]
# Die beiden Grünhälften, außerhalb davon liegen Gehwege und Fahrbahnen der Karte
HAELFTEN = [[(-2099.0, 1214.5), (-2039.0, 1211.0), (-2032.0, 1318.0), (-2094.0, 1322.0)],
            [(-2019.5, 1207.5), (-1957.0, 1204.0), (-1948.5, 1311.0), (-2012.5, 1318.0)]]

# Vorplatz im Rathauspark mit dem Streifen an der Ufermauer, darin ein Rasenstück
RATHAUSPARK = ([(-1877.7, 845.9), (-1875.5, 837.1), (-1872.9, 834.8), (-1845.2, 833.2), (-1844.1, 827.3), (-1842.7, 820.2), (-1837.3, 800.0),
                (-1835.0, 800.0), (-1839.1, 822.7), (-1840.9, 843.6), (-1841.8, 844.1), (-1843.5, 865.0), (-1853.6, 859.5), (-1859.1, 854.5),
                (-1874.5, 845.9)],
               [(-1855.6, 836.5), (-1844.7, 835.9), (-1844.5, 842.7), (-1855.5, 843.5)])
# Fallschutz unter Trampolinen und Klimmzuganlage (Luftbild: beige, Broschüre zur Stadterneuerung 2025)
RATHAUSPARK_FALLSCHUTZ = [(-1866.6, 837.4), (-1857.2, 836.9), (-1856.9, 845.6), (-1862.5, 846.6), (-1866.4, 844.8)]

# Weitere Parks: Wege mit Breite in m und Belag, dazu Flächen, deren Umriss die Karte schon genau führt. Breiten am Luftbild
PARKWEGE = {
    "Pulvermühlenpark": {307445854: (2.8, "asphalt"), 307445859: (2.8, "asphalt"), 307445855: (2.8, "asphalt"), 112607891: (3.0, "asphalt"),
                         1306893104: (2.6, "asphalt"), 307445853: (2.2, "compacted"), 307445856: (2.0, "sett")},
    "Volksbadgarten": {528755449: (2.5, "paving_stones"), 326925986: (3.0, "paving_stones"), 326925994: (3.3, "paving_stones"), 528755450: (3.0, "concrete"),
                       640991966: (2.5, "paving_stones")},
}
PARKPLAETZE = {
    "Pulvermühlenpark": {308480053: "compacted", 308480052: "compacted", 308480051: "sett"},
    "Volksbadgarten": {1211222495: "asphalt", 936640497: "sand"},
}
# Erdfläche der Fahrradrunde im Pulvermühlenpark, im Luftbild hell und ohne Bewuchs
PULVERMUEHLE_RUND = [(-1658.8, 1010.0), (-1650.0, 1007.5), (-1637.5, 1010.0), (-1628.8, 1012.5), (-1626.9, 1016.9), (-1632.5, 1022.5), (-1641.3, 1025.6),
                     (-1647.5, 1023.8), (-1652.5, 1016.3)]
# Terrasse an der Weißeritz, Würzburger Straße: helle Betonfläche zwischen Rasen und Ufermauer
TERRASSE = [(-1845.6, 1710.0), (-1838.0, 1713.2), (-1843.2, 1734.0), (-1855.0, 1730.8), (-1857.3, 1728.3), (-1853.0, 1724.8), (-1850.0, 1720.5), (-1847.9, 1716.0)]


def main(osm, ziel, rasen=None):
    wege = {w["id"]: w["p"] for w in json.load(open(osm))["wege"]}
    aus = []

    def dazu(name, belag, g):
        for q in (g.geoms if hasattr(g, "geoms") else [g]):
            if q.area < 2.0:
                continue
            r = lambda k: [[round(x, 2), round(z, 2)] for x, z in k.coords[:-1]]
            aus.append({"name": name, "belag": belag, "ring": r(q.exterior), "loecher": [r(i) for i in q.interiors if Polygon(i).area > 1.0]})

    netz = [LineString(wege[i]).buffer(b / 2, quad_segs=3) for i, b in WEGE.items() if i in wege]
    netz += [Point(m).buffer(r, quad_segs=6) for _, _, m, r in RONDELLE]
    gruen = unary_union([Point(m).buffer(r, quad_segs=6) for m, r, _, _ in RONDELLE])
    platz = unary_union([Polygon(h) for h in HAELFTEN])
    spiel = unary_union([Polygon(SPIELPLATZ_WEST).buffer(0)] + [Polygon(z).buffer(0) for z in ZUGAENGE]).intersection(platz)
    dazu("Bonhoefferplatz Wege", "compacted", unary_union(netz).intersection(platz).difference(gruen).difference(spiel).simplify(0.08))
    dazu("Bonhoefferplatz Spielplatz West", "compacted", spiel)
    for name, ring in SAND.items():
        dazu(name, "sand", Polygon(ring).difference(unary_union(netz)))
    kreise = unary_union([Point(x, z).buffer(r, quad_segs=5) for x, z, r in OEDERANER_SAND]).buffer(1.2, quad_segs=3).buffer(-1.2, quad_segs=3)
    dazu("Spielplatz Oederaner Straße Sand", "sand", kreise)
    dazu("Spielplatz Oederaner Straße", "asphalt", Polygon(OEDERANER).buffer(0).difference(kreise))
    dazu("Spielplatz Reisewitzer Straße Sand", "sand", Polygon(REISEWITZER_SAND))
    dazu("Spielplatz Reisewitzer Straße", "compacted", Polygon(REISEWITZER, [REISEWITZER_SAND]))
    dazu("Spielplatz Dölzschener Straße", "compacted", Polygon(DOELZSCHENER).buffer(0))
    dazu("Rathauspark Vorplatz", "paving_stones", Polygon(RATHAUSPARK[0], [RATHAUSPARK[1]]))
    dazu("Rathauspark Fallschutz", "compacted", Polygon(RATHAUSPARK_FALLSCHUTZ))
    dazu("Pulvermühlenpark Fahrradrunde", "compacted", Polygon(PULVERMUEHLE_RUND))
    for park, liste in PARKWEGE.items():
        plaetze = {b: unary_union([Polygon(wege[i]).buffer(0) for i, c in PARKPLAETZE[park].items() if c == b]) for b in dict.fromkeys(PARKPLAETZE[park].values())}
        belegt = unary_union(list(plaetze.values()))
        if "sand" in plaetze:                     # der Sandkasten liegt im Asphaltplatz
            plaetze = {b: g if b == "sand" else g.difference(plaetze["sand"]) for b, g in plaetze.items()}
        for b, g in plaetze.items():
            dazu(f"{park} Platz", b, g)
        for b in dict.fromkeys(q for _, q in liste.values()):
            g = unary_union([LineString(wege[i]).buffer(w / 2, quad_segs=3) for i, (w, q) in liste.items() if q == b]).difference(belegt)
            dazu(f"{park} Wege", b, g.simplify(0.08))
            belegt = belegt.union(g)
    dazu("Terrasse an der Weißeritz", "concrete", Polygon(TERRASSE))
    innen = [p for p in stufen.versatz(stufen.kurve(stufen.KANTE), stufen.REIHEN[-1][0]) if 949.0 <= p[1] <= 972.0]
    dazu("Ebertplatz vor den Sitzstufen", "paving_stones", Polygon(innen).buffer(0))
    # Rasen, den die Karte als befestigten Platz führt: am Luftbild als grün erkannt (Farbindex), als Umriss
    gruen = [[[round(x, 1), round(z, 1)] for x, z in q] for q in json.load(open(rasen))] if rasen else []
    json.dump({"quelle": "Mittellinien (c) OpenStreetMap-Mitwirkende, ODbL; Breiten und Flächen am Luftbild gemessen (GeoSN, dl-de/by-2.0)",
               "frei": [[[round(x, 1), round(z, 1)] for x, z in Polygon(h).buffer(-2.0, join_style=2).exterior.coords[:-1]] for h in HAELFTEN], "gruen": gruen, "flaechen": aus}, open(ziel, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(aus), "Flächen", [(a["name"], len(a["ring"]), len(a["loecher"])) for a in aus])


if __name__ == "__main__":
    main(*sys.argv[1:4])
