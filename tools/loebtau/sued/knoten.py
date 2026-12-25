"""Geschäftshäuser am Knoten Kesselsdorfer, Tharandter und Freiberger Straße -> godot/assets/models/loebtau/sued/bau_*.glb

  blender -b -P tools/loebtau/sued/knoten.py [-- name ...]
  python3 knoten.py koerper <ausgabeordner>        (nur Kollisionskörper, ohne Blender)

bau_passage: Einkaufszentrum Kesselsdorfer Straße 1 mit Parkdeck. bau_kaiserhof: Kesselsdorfer Straße 2 bis 6. bau_kes8: Kesselsdorfer Straße 8.
bau_loebtauer: Wohnblock von 2026 an der Löbtauer Straße, Umriss aus OpenStreetMap; Fronten nach einem Foto vom August 2026.
Umrisse aus den Hausumringen, Höhen aus dem DOM1. Die Fronten zu Kesselsdorfer, Tharandter und Gröbelstraße sind aus Fotos bei Wikimedia Commons entzerrt
(nur angesehen, Quellen in LICENSES.md); die Kameras passen auf 0 bis 6 Bildpunkte zu Umriss und DOM1. Farben des Kaiserhofs nach Fotos vom April und
August 2026. Ohne Firmennamen, Schilder bleiben leer. ANNAHME: Rückseiten, Ladenfront der Passage hinter dem Haltestellendach, türkise
Südostecke, beim Wohnblock die Nordosthälfte und das Westende.
Gerechnet wird in Spielkoordinaten (x, z nach Süden) und Höhen über Null der Karte; Ursprung der Modelle: ORT, Höhe NULL.
"""
import json
import math
import os
import sys

NULL = 20.0
ORT = {"bau_passage": (-1912.0, 770.0), "bau_kaiserhof": (-1870.0, 682.0), "bau_kes8": (-1932.0, 684.0), "bau_loebtauer": (-1822.0, 636.0),
       "bau_schule12": (-2298.0, 871.0), "bau_anbau12": (-2236.0, 929.0),               # 35. Grundschule, Modelle in schule12.py
       "bau_rw78": (-2026.0, 1666.0), "bau_rw80": (-2045.0, 1704.0), "bau_th74": (-2039.0, 1997.0), "bau_rw72": (-2023.0, 1594.0),
       "bau_rw68": (-2025.0, 1550.0), "bau_rw5": (-2070.0, 631.0), "bau_th13": (-1812.0, 1076.0)}      # Modelle in haeuser22.py

# ------------------------------------------------------------------ Umrisse
C0, NW, OST, SUED = (-1862.78, 730.38), (-1962.69, 724.92), (-1857.73, 753.34), (-1889.54, 817.66)
P_N, P_S, P_NI, P_SI, P_E = (-1859.73, 737.65), (-1858.01, 745.5), (-1862.62, 738.35), (-1860.92, 746.14), (-1860.65, 747.38)
RAMPE = [(-1953.35, 784.45), (-1952.5, 789.0), (-1949.0, 793.5), (-1944.0, 796.6), (-1936.0, 797.3), (-1915.0, 798.2), (-1908.0, 800.0), (-1886.09, 810.68)]
KANTE = [(-1880.6, 799.57), (-1898.0, 794.2), (-1918.0, 791.6), (-1935.0, 791.6), (-1939.5, 786.6), (-1953.2, 786.0)]
DECK = [NW, C0, (-1862.85, 737.33), P_NI, P_SI, P_E, OST, KANTE[0], *KANTE[1:], (-1953.35, 784.45), (-1952.96, 776.83), (-1960.86, 776.37), (-1960.65, 772.52), (-1964.09, 772.32), (-1963.46, 741.92)]
SPEICHER = [(-1965.37, 778.05), (-1960.14, 778.27), (-1959.0, 784.17), (-1954.9, 784.4), (-1954.4, 807.82), (-1966.43, 807.56)]
HOFDACH = [(-1954.9, 784.4), (-1953.35, 784.45), *RAMPE[1:7], (-1893.0, 807.3), (-1893.0, 815.9), (-1913.75, 805.9), (-1919.82, 810.49), (-1942.7, 812.35), (-1947.4, 808.2), (-1954.4, 807.82)]
TOR = [(-1893.0, 807.3), (-1886.09, 810.68), SUED, (-1893.0, 815.9)]

SW, SO, NO = (-1901.61, 699.89), (-1853.66, 702.16), (-1840.27, 684.84)
RIEGEL = [SW, SO, NO, (-1842.0, 684.75), (-1842.0, 683.2), (-1900.6, 683.2)]
FLUEGEL = [(-1842.0, 683.2), (-1840.04, 682.94), (-1864.2, 658.32), (-1874.91, 668.82), (-1868.5, 675.5), (-1868.5, 683.2)]
HALLE = [(-1868.5, 683.2), (-1868.5, 675.5), (-1874.91, 668.82), (-1880.59, 663.06), (-1881.99, 664.28), (-1884.16, 662.19), (-1892.5, 665.04), (-1893.5, 683.2)]
STREIF = [(-1893.5, 683.2), (-1892.5, 665.04), (-1899.84, 667.54), (-1896.55, 678.03), (-1900.1, 677.47), (-1900.6, 683.2)]
DACHHAUS = [(-1892.6, 698.0), (-1855.0, 699.7), (-1845.6, 687.4), (-1845.6, 684.6), (-1892.6, 684.6)]

A8, B8, C8, D8 = (-1964.55, 676.39), (-1958.91, 697.35), (-1907.06, 699.8), SW
HAUPT8 = [A8, B8, C8, D8, (-1900.6, 681.6), (-1949.6, 681.0), (-1949.65, 672.64), (-1962.8, 676.08)]
NIEDER8 = [(-1945.9, 681.0), (-1900.6, 681.6), (-1900.1, 677.47), (-1899.0, 674.2), (-1945.2, 675.2)]
FLACH8 = [(-1943.22, 675.2), (-1899.0, 674.2), (-1899.84, 667.54), (-1914.58, 666.99), (-1943.22, 674.47)]
DACH8 = [(-1956.9, 695.6), (-1904.2, 698.0), (-1903.6, 682.0), (-1960.0, 681.3)]
# ohne die zurückliegende Nordwestecke mit den Balkonen: 18,5 m Front ab der Ecke, 1,78 m Rücksprung
T8 = tuple(B8[i] + (A8[i] - B8[i]) * 18.5 / 21.70 for i in (0, 1))
T8I = (T8[0] + 1.78 * 0.9659, T8[1] - 1.78 * 0.2600)
VOLL8 = [T8, *HAUPT8[1:], T8I]

# Wohnblock Löbtauer Straße: S Südecke, E Ostecke, W Westecke; pu, pw: Punkte ab S längs der Front, d m dahinter
S7, E7, W7 = (-1827.1, 677.1), (-1785.7, 625.6), (-1863.7, 641.4)
K7, J7 = (-1829.5, 646.7), (-1807.8, 618.4)                                    # Hofecken
U7 = tuple((E7[i] - S7[i]) / 66.08 for i in (0, 1))
V7 = tuple((W7[i] - S7[i]) / 51.13 for i in (0, 1))


def pu(s, d=0.0):
    return (S7[0] + U7[0] * s + U7[1] * d, S7[1] + U7[1] * s - U7[0] * d)


def pw(s, d=0.0):
    return (S7[0] + V7[0] * s - V7[1] * d, S7[1] + V7[1] * s + V7[0] * d)


ECK7 = [pw(20.3), S7, pu(23.6), K7]
MITTE7 = [pu(23.6), pu(47.2), pu(47.2, 21.3), K7]
NORD7 = [pu(47.2), E7, (-1788.1, 594.1), (-1810.2, 596.7), J7, pu(47.2, 21.3)]
WEST7 = [W7, pw(20.3), K7, (-1852.8, 625.5), (-1866.0, 639.1)]

KOERPER = {"bau_passage": [(DECK, 9.5, 21.2), (SPEICHER, 9.5, 19.0), (HOFDACH, 9.5, 16.2), (TOR, 9.5, 18.2)],
           "bau_kaiserhof": [(RIEGEL, 6.0, 30.0), (DACHHAUS, 30.0, 33.4), (FLUEGEL, 6.0, 26.7), (HALLE, 6.0, 22.9), (STREIF, 6.0, 19.2)],
           "bau_kes8": [(HAUPT8, 7.5, 30.2), (DACH8, 30.2, 33.2), (NIEDER8, 7.5, 21.4), (FLACH8, 7.5, 16.6)],
           "bau_loebtauer": [(ECK7, 5.0, 26.9), (MITTE7, 5.0, 24.3), (NORD7, 5.0, 26.5), (WEST7, 5.0, 26.8)],
           "bau_schule12": [([(-2288.3, 888.9), (-2291.1, 851.5), (-2309.4, 852.1), (-2306.6, 890.2)], 15.5, 32.0), ([(-2292.5, 884.0), (-2294.6, 856.5), (-2307.5, 857.0), (-2305.6, 884.5)], 32.0, 36.5),
                            ([(-2287.81, 879.33), (-2288.2, 874.15), (-2290.5, 874.3), (-2290.1, 879.5)], 15.5, 32.4), ([(-2288.85, 865.47), (-2289.24, 860.28), (-2291.5, 860.4), (-2291.1, 865.6)], 15.5, 32.4),
                            ([(-2296.88, 893.5), (-2297.2, 889.2), (-2299.95, 889.3), (-2299.72, 893.72)], 15.5, 35.0)],
           "bau_anbau12": [([(-2228.43, 914.59), (-2243.21, 915.72), (-2241.12, 943.37), (-2226.34, 942.26)], 19.6, 25.0), ([(-2241.85, 933.66), (-2246.77, 934.03), (-2246.03, 943.74), (-2241.12, 943.37)], 19.6, 25.0),
                           ([(-2228.43, 914.59), (-2241.8, 915.6), (-2239.7, 943.26), (-2226.34, 942.26)], 15.5, 19.6)],
           # Reisewitzer Straße 78 und 80, Tharandter Straße 74 (haeuser22.py)
           "bau_rw78": [([(-2014.21, 1677.86), (-2041.29, 1675.48), (-2040.27, 1663.93), (-2028.32, 1664.98), (-2028.58, 1654.37), (-2014.07, 1653.95), (-2013.5, 1664.3), (-2013.52, 1667.8)], 18.72, 27.96),
                        ([(-2015.6, 1676.3), (-2037.0, 1674.4), (-2036.2, 1665.8), (-2028.32, 1666.5), (-2028.58, 1654.37), (-2014.07, 1653.95), (-2013.5, 1664.3), (-2014.75, 1667.8)], 15.0, 18.72),
                        ([(-2016.2, 1675.8), (-2037.0, 1673.9), (-2036.4, 1666.2), (-2026.5, 1666.9), (-2026.7, 1656.2), (-2016.0, 1655.9), (-2015.5, 1666.5)], 27.96, 30.9)],
           "bau_rw80": [([(-2014.46, 1700.65), (-2015.83, 1719.85), (-2029.60, 1718.79), (-2028.13, 1699.70)], 15.0, 33.5), ([(-2033.1, 1695.1), (-2034.2, 1710.5), (-2062.9, 1708.6), (-2088.1, 1706.9), (-2100.4, 1706.5), (-2099.8, 1689.9)], 15.0, 29.1),
                        *((r, 15.0, 19.45) for r in ([(-2027.11, 1699.77), (-2026.79, 1694.99), (-2022.33, 1695.29), (-2022.69, 1700.08)], [(-2022.50, 1697.56), (-2019.89, 1697.81), (-2020.04, 1700.26), (-2022.69, 1700.08)], [(-2033.53, 1707.15), (-2032.95, 1699.64), (-2028.13, 1699.70), (-2028.73, 1707.52)]))],
           "bau_th74": [([(-2029.53, 1975.22), (-2031.70, 1990.25), (-2035.53, 1991.55), (-2033.97, 1995.90), (-2037.47, 2019.81), (-2048.75, 2018.15), (-2047.92, 2012.44), (-2046.47, 2012.64), (-2044.18, 1997.06), (-2041.90, 1996.33), (-2042.72, 1994.02), (-2045.01, 1994.81), (-2049.38, 1982.03)], 21.04, 31.0),
                        ([(-2031.4, 1975.86), (-2033.97, 1995.90), (-2037.47, 2019.81), (-2048.75, 2018.15), (-2047.92, 2012.44), (-2046.47, 2012.64), (-2044.18, 1997.06), (-2041.90, 1996.33), (-2042.72, 1994.02), (-2045.01, 1994.81), (-2049.38, 1982.03)], 17.5, 21.04),
                        ([(-2029.53, 1975.22), (-2031.70, 1990.25), (-2035.53, 1991.55), (-2033.97, 1995.90), (-2036.88, 2015.81), (-2046.8, 2014.3), (-2042.8, 1997.26), (-2041.90, 1996.33), (-2042.72, 1994.02), (-2043.69, 1994.36), (-2047.89, 1981.52)], 31.0, 34.1),
                        ([(-2030.8, 1976.7), (-2032.9, 1989.6), (-2036.6, 1991.2), (-2035.0, 1995.9), (-2037.5, 2012.6), (-2044.8, 2011.6), (-2042.7, 1997.3), (-2046.3, 1981.9)], 34.1, 36.5)],
           "bau_rw72": [([(-2017.38, 1587.21), (-2030.5, 1587.75), (-2029.88, 1601.35), (-2016.76, 1600.9)], 14.9, 26.95), ([(-2016.65, 1590.45), (-2017.38, 1590.45), (-2017.0, 1596.76), (-2016.36, 1596.73)], 14.9, 31.0),
                        ([(-2018.6, 1588.5), (-2029.2, 1589.0), (-2028.6, 1600.1), (-2018.0, 1599.7)], 26.95, 31.0)],
           "bau_rw68": [([(-2019.41, 1542.25), (-2018.64, 1557.16), (-2030.17, 1557.74), (-2030.95, 1542.84)], 14.6, 26.6)],
           "bau_rw5": [([(-2083.57, 617.57), (-2082.71, 620.44), (-2068.24, 616.13), (-2069.10, 613.25)], 13.4, 25.1), ([(-2082.71, 620.44), (-2075.74, 643.83), (-2061.84, 639.68), (-2068.82, 616.30)], 13.4, 31.2),
                       ([(-2079.95, 622.02), (-2074.32, 640.90), (-2064.06, 637.84), (-2069.69, 618.96)], 31.2, 33.8), ([(-2078.10, 625.24), (-2070.92, 649.59), (-2052.39, 645.45), (-2060.0, 619.87)], 13.4, 18.1)],
           "bau_th13": [([(-1834.19, 1056.72), (-1828.27, 1071.78), (-1825.16, 1074.9), (-1814.01, 1070.58), (-1815.7, 1066.31), (-1810.34, 1064.19), (-1816.0, 1049.88)], 9.0, 25.4),
                        ([(-1826.97, 1075.61), (-1821.34, 1089.97), (-1817.9, 1093.68), (-1806.17, 1091.24), (-1804.97, 1092.18), (-1795.38, 1079.96), (-1794.36, 1074.0), (-1798.18, 1064.33), (-1814.01, 1070.58)], 9.0, 25.4),
                        ([(-1819.71, 1094.39), (-1818.07, 1097.45), (-1815.2, 1099.2), (-1811.9, 1099.2), (-1809.1, 1097.6), (-1807.75, 1095.58), (-1808.89, 1094.7), (-1806.17, 1091.24), (-1817.9, 1093.68)], 9.0, 25.4),
                        ([(-1829.2, 1064.6), (-1818.0, 1093.7), (-1813.5, 1097.7), (-1808.9, 1094.6), (-1796.0, 1078.0), (-1796.0, 1074.6), (-1799.8, 1065.3), (-1814.01, 1070.58), (-1815.7, 1066.31)], 25.4, 28.2)]}
# Brüstungen des Parkdecks als dünne Quader: von, nach, Unter- und Oberkante
BRUESTUNG = [(C0, (-1878.79, 729.51), 21.2, 27.4), ((-1878.79, 729.51), NW, 21.2, 25.6), (NW, (-1963.46, 741.92), 21.2, 25.6), ((-1963.46, 741.92), (-1964.09, 772.32), 21.2, 25.6),
             (C0, (-1862.85, 737.33), 21.2, 27.4), (P_NI, P_SI, 21.2, 27.4), (OST, P_E, 21.2, 27.4), (OST, SUED, 9.5, 25.4), (P_N, P_S, 9.5, 25.6), (P_N, P_NI, 9.5, 25.6), (P_S, P_SI, 9.5, 25.6)]


def inhalt(r):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2


def dreiecke(r):
    """Ohren abschneiden: Dreiecke eines einfachen Vielecks"""
    r = list(r) if inhalt(r) > 0 else list(r)[::-1]
    kreuz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])      # noqa: E731
    aus = []
    while len(r) > 3:
        for i in range(len(r)):
            a, b, c = r[i - 1], r[i], r[(i + 1) % len(r)]
            if kreuz(a, b, c) <= 1e-9:
                continue
            if any(kreuz(a, b, p) > -1e-9 and kreuz(b, c, p) > -1e-9 and kreuz(c, a, p) > -1e-9 for p in r if p not in (a, b, c)):
                continue
            aus.append((a, b, c))
            r.pop(i)
            break
        else:
            r.pop(min(range(len(r)), key=lambda i: abs(kreuz(r[i - 1], r[i], r[(i + 1) % len(r)]))))      # Punkt auf einer Geraden
    return aus + [tuple(r)]


def koerper(ordner):
    aus = {}
    for name, teile in KOERPER.items():
        x, z = ORT[name]
        aus[name] = {"prismen": [[[round(p[0] - x, 2), round(p[1] - z, 2)] for p in d] + [round(u - NULL, 2), round(o - NULL, 2)] for r, u, o in teile for d in dreiecke(r)],
                     "waende": [[round(p[0] - x, 2), round(p[1] - z, 2), round(q[0] - x, 2), round(q[1] - z, 2), round(u - NULL, 2), round(o - NULL, 2)] for p, q, u, o in (BRUESTUNG if name == "bau_passage" else [])]}
    with open(os.path.join(ordner, "knoten.json"), "w", encoding="utf-8") as f:
        json.dump(aus, f, separators=(",", ":"))
    print({k: (len(v["prismen"]), len(v["waende"])) for k, v in aus.items()})


if len(sys.argv) > 2 and sys.argv[1] == "koerper":
    koerper(sys.argv[2])
    sys.exit()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bauten  # noqa: E402
from bauten import L, Soup, box, build, flaeche, loft, mat  # noqa: E402

MODELLE = {}


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


def stoffe():
    bauten.stoffe()
    mat("SuedStein", "#93887a", 0.8)
    mat("SuedPortal", "#6c7a77", 0.7)
    mat("SuedLamelle", "#3c3d42", 0.6, 0.2)
    mat("SuedDunkel", "#141517", 0.9)
    mat("SuedPfosten", "#8d9193", 0.5, 0.3)
    mat("SuedDeck", "#7d7a70", 0.95)
    mat("SuedMarke", "#c6c5bf", 0.9)
    mat("SuedPutzhell", "#d3d0c9", 0.92)
    mat("SuedPutzmatt", "#aeaba3", 0.93)
    mat("SuedGruendach", "#5b5a38", 0.97)
    mat("SuedKies", "#8f897c", 0.97)
    mat("SuedSchild", "#cfcdc7", 0.6)
    mat("SuedSchildrot", "#8f2128", 0.6)
    mat("SuedSchildblau", "#22406f", 0.6)
    mat("SuedTuerkis", "#628c85", 0.92)
    mat("SuedGrauputz", "#a9a7a5", 0.92)
    mat("SuedGrausockel", "#74777c", 0.88)
    mat("SuedBlech", "#a4a8ac", 0.5, 0.4)
    mat("SuedRahmen", "#b3b6b8", 0.5, 0.3)
    mat("SuedWeiss", "#e0ddd7", 0.92)
    mat("SuedSockelbraun", "#5f5b58", 0.88)
    mat("SuedLaden", "#6d6a67", 0.7)
    mat("SuedHellblau", "#9db0c4", 0.92)
    mat("SuedBacksteinbraun", "#745043", 0.9)
    mat("SuedBacksteingrau", "#9b9187", 0.9)
    mat("SuedBronze", "#6b5632", 0.55, 0.3)
    mat("SuedBronzedunkel", "#3f362a", 0.55, 0.3)
    mat("SuedBalkonbraun", "#5d564a", 0.7)
    mat("SuedBalkonbeige", "#c5b9ab", 0.8)
    mat("SuedBalkonblau", "#aebdc8", 0.35)
    mat("SuedCreme", "#d6d0b9", 0.92)
    mat("SuedCremedunkel", "#b8ad92", 0.92)
    mat("SuedLilagrau", "#c6bfbd", 0.92)
    mat("SuedTaupe", "#9c908a", 0.92)
    mat("SuedDachstein", "#43464b", 0.7)
    mat("SuedBlechdach", "#6d7577", 0.5, 0.35)


class Front:
    """Wand von p nach q, von außen gesehen von links nach rechts. s längs der Wand ab p, h über Null, y nach außen"""

    def __init__(self, ziel, ort, p, q):
        self.ziel, self.g = ziel, Soup()
        self.p = (p[0] - ort[0], ort[1] - p[1])
        d = (q[0] - p[0], p[1] - q[1])
        self.l = math.hypot(*d)
        self.u = (d[0] / self.l, d[1] / self.l)

    def fertig(self):
        u, p = self.u, self.p
        for i, (idx, m, uv) in enumerate(self.g.f):              # UV in Metern längs der Wand, Klinker und Tafeln bleiben auf schrägen Fronten maßhaltig
            if uv is None:
                q = [self.g.v[j] for j in idx]
                n = (q[1] - q[0]).cross(q[2] - q[1])
                k = max(range(3), key=lambda a: abs(n[a]))
                self.g.f[i] = (idx, m, [((v[1], v[2]), (-v[0], v[2]), (-v[0], v[1]))[k] for v in q])
        self.g.v = [L.V((p[0] - u[0] * v[0] + u[1] * v[1], p[1] - u[1] * v[0] - u[0] * v[1], v[2] - NULL)) for v in self.g.v]
        self.ziel.add(self.g)

    def feld(self, a, b, u, o, y, m, glas=False, innen=False):
        r = [(-b, y, u), (-b, y, o), (-a, y, o), (-a, y, u)]
        flaeche(self.g, r[::-1] if innen else r, m, glas)

    def kasten(self, a, b, u, o, y0, y1, m, hinten=False):
        self.g.add(box(-b, y0, u, -a, y1, o, m, skip=() if hinten else ("ny",)))

    def rohr(self, punkte, r, m, n=6):
        self.g.add(L.tube([(-s, y, h) for s, y, h in punkte], r, n, m))

    def wand(self, a, b, u, o, loecher, m, y=0.0, innen=False):
        """Wandfläche mit Öffnungen (s0, s1, h0, h1) in möglichst wenigen Rechtecken"""
        hs = sorted({u, o, *[v for q in loecher for v in q[2:4] if u < v < o]})
        for u1, o1 in zip(hs, hs[1:]):
            s = a
            for c, d in sorted((q[0], q[1]) for q in loecher if q[2] <= u1 + 1e-6 and q[3] >= o1 - 1e-6 and q[1] > a and q[0] < b) + [(b, b)]:
                if c > s + 1e-4:
                    self.feld(s, c, u1, o1, y, m, innen=innen)
                s = max(s, d)

    def tafeln(self, a, b, u, o, loecher, m, breit=2.29, hoch=0.68, null=11.13, f=0.007):
        """Fassadentafeln mit offenen Fugen vor dunklem Grund"""
        self.wand(a, b, u, o, loecher, "SuedFuge", -0.035)
        lagen = [u] + [null + hoch * i for i in range(60) if u + 0.05 < null + hoch * i < o - 0.05] + [o]
        for u1, o1 in zip(lagen, lagen[1:]):
            hs = sorted({u1 + f, o1 - f, *[v for q in loecher for v in q[2:4] if u1 + 0.02 < v < o1 - 0.02]})
            for u2, o2 in zip(hs, hs[1:]):
                s, m2 = a, (u2 + o2) / 2
                for c, d in sorted((q[0], q[1]) for q in loecher if q[2] < m2 < q[3] and q[1] > a and q[0] < b) + [(b, b)]:
                    if c > s + 1e-3:
                        stoss = [s] + [breit * i for i in range(60) if s + 0.12 < breit * i < c - 0.12] + [c]
                        for s0, s1 in zip(stoss, stoss[1:]):
                            self.feld(s0 + (f if s0 > s else 0), s1 - (f if s1 < c else 0), u2, o2, 0.0, m)
                    s = max(s, d)

    def laibung(self, a, b, u, o, t, m, y=0.0):
        for r in ([(-a, y - t, u), (-a, y - t, o), (-a, y, o), (-a, y, u)], [(-b, y, u), (-b, y, o), (-b, y - t, o), (-b, y - t, u)],
                  [(-b, y - t, u), (-a, y - t, u), (-a, y, u), (-b, y, u)], [(-b, y, o), (-a, y, o), (-a, y - t, o), (-b, y - t, o)]):
            flaeche(self.g, r, m)

    def fenster(self, a, b, u, o, m, t=0.16, teile=1, riegel=(), rahmen="SuedRahmen", r=0.06, bank=False, leibung=True):
        """Fenster mit Laibung, Rahmen, Pfosten und Riegeln (Höhen über Null); eine Scheibe hinter allem"""
        if leibung:
            self.laibung(a, b, u, o, t, m)
        self.feld(a, b, u, o, -t, "GlasHaus", True)
        y0, y1 = -t - 0.01, -t + 0.05
        for q in ((a, b, u, u + r), (a, b, o - r, o), (a, a + r, u + r, o - r), (b - r, b, u + r, o - r)):
            self.kasten(*q, y0, y1, rahmen)
        for i in range(1, teile):
            s = a + (b - a) * i / teile
            self.kasten(s - r * 0.55, s + r * 0.55, u + r, o - r, y0, y1 - 0.004, rahmen)
        for h in riegel:
            self.kasten(a + r, b - r, h - r * 0.5, h + r * 0.5, y0, y1 - 0.008, rahmen)
        if bank:
            self.kasten(a - 0.04, b + 0.04, u - 0.05, u, -0.02, 0.05, rahmen)

    def lamellen(self, a, b, u, o, y=-0.05, schritt=0.2, m="SuedLamelle"):
        self.feld(a, b, u, o, y - 0.05, m)
        n = max(1, round((o - u) / schritt))
        for i in range(n):
            h = u + (o - u) * (i + 0.35) / n
            for q in ([(-b, y, h), (-b, y - 0.045, h + 0.07), (-a, y - 0.045, h + 0.07), (-a, y, h)], [(-b, y - 0.045, h - 0.015), (-b, y, h), (-a, y, h), (-a, y - 0.045, h - 0.015)]):
                flaeche(self.g, q, m)


def ring(ort, r, h):
    return [(x - ort[0], ort[1] - z, h - NULL) for x, z in r]


def deckel(s, ort, r, h, m):
    """Waagerechte Fläche über dem Umriss, Oberseite sichtbar"""
    for d in dreiecke(r):
        s.poly([L.V(p) for p in ring(ort, d[::-1], h)], m)


def mantel(s, ort, r, u, o, m, dach=None):
    """Senkrechte Wände um den Umriss, ohne Öffnungen"""
    r = r if inhalt(r) > 0 else r[::-1]                       # z zeigt nach Süden: so liegt außen immer rechts der Kante q -> p
    for p, q in zip(r, r[1:] + r[:1]):
        f = Front(s, ort, q, p)
        f.feld(0, f.l, u, o, 0.0, m)
        f.fertig()
    if dach:
        deckel(s, ort, r, o, dach)


def innen(r, d):
    """Umriss um d nach innen gerückt (Gehrung an den Ecken)"""
    if inhalt(r) < 0:
        r = r[::-1]
    n, aus = len(r), []
    for i in range(n):
        a, b, c = r[i - 1], r[i], r[(i + 1) % n]
        e, f = [(q[0] - p[0], q[1] - p[1]) for p, q in ((a, b), (b, c))]
        e, f = [(v[0] / math.hypot(*v), v[1] / math.hypot(*v)) for v in (e, f)]
        n1, n2 = (-e[1], e[0]), (-f[1], f[0])
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        k = d / max(k, 0.35)
        aus.append((b[0] + (n1[0] + n2[0]) * k, b[1] + (n1[1] + n2[1]) * k))
    return aus


def attika(f, a, b, h, t, m="SuedAnthrazit", hoch=0.09):
    f.g.add(box(-b, -t - 0.03, h, -a, 0.05, h + hoch, m))


def klotz(s, ort, x0, z0, x1, z1, u, o, m, dach="SuedKies"):
    """Achsparalleler Aufbau auf einem Dach"""
    s.add(box(x0 - ort[0], ort[1] - z1, u - NULL, x1 - ort[0], ort[1] - z0, o - NULL, m, mats={"pz": dach}, skip=("nz",)))


# ------------------------------------------------------------------ Löbtau-Passage
def oeffnung(f, a, b, oben, offen, u=17.25, o=24.05, teilung=0.93):
    """Hohe Öffnung der Passage: unten Lamellen, dann das offene Parkgeschoss mit hellen Pfosten, darüber Lamellen und über dem Deck ein Gitter.
    oben: Wandhöhe dort, offen: das obere Feld ist frei, sonst Lamellen"""
    d = (u - 17.25, 0.0)[u < 18]
    k = [u, 18.22 + d, 19.85 + d, 21.22]
    n = max(2, round((b - a) / teilung))
    f.laibung(a, b, u, o, 0.32, "SuedFuge")
    f.lamellen(a + 0.07, b - 0.07, k[0], k[1])
    f.lamellen(a + 0.07, b - 0.07, k[2], k[3])
    f.kasten(a, b, k[1] - 0.05, k[1] + 0.02, -0.12, 0.03, "SuedPfosten")
    f.feld(a, b, k[1], k[2], -0.3, "SuedDunkel")
    for i in range(1, n):
        s = a + (b - a) * i / n
        f.kasten(s - 0.045, s + 0.045, k[1], k[2], -0.16, -0.05, "SuedPfosten")
    for s in (a, b - 0.07):
        f.kasten(s, s + 0.07, u, o, -0.2, 0.0, "SuedAnthrazit")
    f.kasten(a, b, u - 0.06, u, -0.1, 0.04, "SuedPfosten")
    if offen:
        for i in range(1, n):
            s = a + (b - a) * i / n
            f.kasten(s - 0.05, s + 0.05, k[3], o, -0.2, -0.08, "SuedAnthrazit", True)
        for h in (k[3] + 0.04, 22.0, o - 0.05):
            f.kasten(a, b, h - 0.05, h + 0.05, -0.19, -0.09, "SuedAnthrazit", True)
    else:
        f.lamellen(a + 0.07, b - 0.07, k[3], o)
        f.feld(a, b, k[3], o, -0.3, "SuedPutzmatt", innen=True)


def laden(f, a, b, u, o=15.15, teile=None, tuer=None, m="SuedStein", rahmen="SuedAnthrazit"):
    """Schaufenster bis zum Boden mit Oberlicht, tuer: Lage einer Griffstange"""
    f.fenster(a, b, u, o, m, 0.24, teile or max(1, round((b - a) / 1.15)), (13.75 if o > 14.6 else o - 0.9,), rahmen, 0.07)
    f.kasten(a, b, u - 0.3, u + 0.12, -0.22, -0.1, "SuedAnthrazit")
    if tuer:
        f.kasten(tuer - 0.02, tuer + 0.02, u + 0.75, u + 1.75, -0.14, -0.08, "Rinne")


def deckwand(f, a, b, o, loecher, stein="SuedStein", unten=9.8, t=0.32):
    """Wand der Passage: Tafeln außen, Putz zum Parkdeck, Blech auf der Krone"""
    f.tafeln(a, b, unten, o, loecher, stein)
    f.wand(a, b, 21.15, o, [q for q in loecher if len(q) > 4 and q[4]], "SuedPutzmatt", -t, True)
    attika(f, a, b, o, t)


def stirn(f, s, u, o, t, nach_links, m):
    """Schmalseite an einem Höhensprung der Brüstung"""
    r = [(-s, 0.0, u), (-s, 0.0, o), (-s, -t, o), (-s, -t, u)]
    flaeche(f.g, r if nach_links else r[::-1], m)


@modell
def bau_passage():
    """Einkaufszentrum am Beginn der Kesselsdorfer Straße: Steintafeln, hohe Lamellenfelder, grüngrauer Eingang an der Ecke, Parkdeck in 21,2 m"""
    s, ort = Soup(), ORT["bau_passage"]
    boden = lambda v: 10.95 + 1.45 * v / 100.0                                                   # noqa: E731
    # ---- Kesselsdorfer Straße, s ab der Nordostecke nach Westen
    f = Front(s, ort, C0, NW)
    hoch = [(2.05, 4.05, True), (5.1, 12.45, True), (14.65, 29.95, True), (32.2, 39.6, False), (40.8, 43.4, False), (62.6, 66.3, False), (67.7, 73.7, False), (74.7, 78.0, False)]
    laeden = [(5.05, 8.35, 3), (8.95, 12.35, 3), (14.5, 17.6, 3), (18.2, 25.3, 5), (26.6, 34.7, 7), (36.0, 43.6, 7), (57.2, 61.0, 3), (62.3, 66.4, 4), (67.6, 73.0, 5), (74.0, 78.0, 3)]
    klein = [(59.4, 60.3, 19.7, 21.6), (59.4, 60.3, 17.2, 18.15)]
    tor2 = (46.6, 54.6)
    loecher = [(a, b, 17.25, 24.05, o) for a, b, o in hoch] + [(a, b, boden(a), 15.15) for a, b, _ in laeden] + [(52.4, 53.5, 17.5, 23.9), (47.2, 53.6, boden(47), 15.2)] + klein
    teil = lambda a, b: [(max(q[0], a), min(q[1], b), *q[2:]) for q in loecher if q[1] > a and q[0] < b]      # noqa: E731
    deckwand(f, 0.0, 16.03, 27.36, teil(0.0, 16.03))
    deckwand(f, 16.03, 75.0, 25.55, teil(16.03, 75.0))
    stirn(f, 16.03, 25.55, 27.4, 0.32, False, "SuedStein")
    f.tafeln(75.0, 78.4, 9.8, 25.1, teil(75.0, 78.4), "SuedStein")
    for a, b, o in hoch:
        oeffnung(f, a, b, 25.55, o)
    for a, b, n in laeden:
        laden(f, a, b, boden(a), teile=n, tuer=a + (b - a) * 0.52)
    for q in klein:
        f.fenster(*q, "SuedStein", 0.2, rahmen="SuedAnthrazit")
    f.fenster(52.4, 53.5, 17.5, 23.9, "SuedStein", 0.2, 1, (19.6, 21.7), "SuedAnthrazit")
    laden(f, 47.2, 53.6, boden(47), 15.2, 4, 50.4)
    f.kasten(8.9, 13.0, 13.72, 13.82, -0.1, 0.95, "SuedPfosten")
    # vorgesetzter Rahmen des zweiten Eingangs
    for a, b, u, o in ((45.0, 46.1, 10.4, 25.1), (54.6, 55.8, 10.4, 25.1), (46.1, 54.6, 23.95, 25.1), (46.1, 54.6, 15.5, 17.2)):
        f.kasten(a, b, u, o, -0.05, 0.9, "SuedPortal")
    for a, b, u, o, m in ((9.4, 12.5, 15.6, 16.4, "SuedSchild"), (14.9, 17.6, 15.65, 16.25, "SuedSchild"), (20.0, 23.2, 15.5, 16.25, "SuedSchild"), (23.7, 29.8, 15.55, 16.1, "SuedSchild"),
                          (49.4, 53.4, 18.95, 20.0, "SuedSchildrot"), (37.5, 42.5, 15.5, 16.0, "SuedSchild")):
        f.kasten(a, b, u, o, 0.0, 0.16, m)
    # heller Westteil mit Raster aus Lamellenfeldern
    raster = [(80.0, 83.1), (84.6, 87.7), (89.3, 92.4), (93.9, 97.0), (98.2, 99.6)]
    w = [(a, b, 25.2, 28.3) for a, b in raster] + [(a, b, 17.35, 23.5) for a, b in raster]
    gl = [(79.8, 83.3, 3), (84.4, 92.6, 7), (93.8, 99.4, 5)]
    f.wand(78.4, f.l, 9.8, 29.4, w + [(a, b, boden(a), 15.2) for a, b, _ in gl], "SuedPutzhell")
    f.wand(75.0, 78.4, 25.1, 29.4, [], "SuedPutzhell")
    f.feld(75.0, 99.7, 21.2, 29.4, -0.32, "SuedPutzmatt", innen=True)
    stirn(f, 75.0, 25.55, 29.4, 0.32, True, "SuedPutzhell")
    attika(f, 75.0, f.l, 29.4, 0.32)
    for a, b, u, o in w:
        f.laibung(a, b, u, o, 0.25, "SuedPutzhell")
        if u > 20:
            f.lamellen(a, b, u, o, -0.12)
        else:
            f.lamellen(a, b, 19.3, o, -0.12)
            f.feld(a, b, u, 19.3, -0.24, "SuedDunkel")
            for i in range(1, 4):
                f.kasten(a + (b - a) * i / 4 - 0.045, a + (b - a) * i / 4 + 0.045, u, 19.3, -0.2, -0.1, "SuedPfosten")
    for a, b, n in gl:
        laden(f, a, b, boden(a), 15.2, n, a + (b - a) * 0.45, "SuedPutzhell")
    f.fertig()
    # ---- Ecke zum Knoten: zwei Tafelwände und der Eingang dazwischen
    f = Front(s, ort, (-1862.85, 737.33), C0)
    q = [(2.0, 5.0, 17.25, 24.0, True), (2.1, 4.9, 11.1, 15.2)]
    deckwand(f, 0.0, f.l, 27.36, q)
    oeffnung(f, 2.0, 5.0, 27.36, True, teilung=1.0)
    laden(f, 2.1, 4.9, 11.1, 15.2, 3)
    f.kasten(2.6, 4.6, 15.5, 16.5, 0.0, 0.14, "SuedSchild")
    f.fertig()
    f = Front(s, ort, OST, P_E)
    q = [(1.9, 4.9, 17.25, 24.05), (1.95, 4.9, 11.95, 15.2)]
    deckwand(f, 0.0, f.l, 27.36, q)
    f.fenster(1.9, 4.9, 17.25, 24.05, "SuedStein", 0.14, 3, (19.7, 21.95), "SuedAnthrazit", 0.08)
    f.fenster(1.95, 4.9, 11.95, 15.2, "SuedStein", 0.14, 3, (14.25,), "SuedAnthrazit", 0.08)
    f.kasten(0.3, 1.7, 12.0, 14.0, 0.0, 0.12, "SuedAnthrazit")
    f.fertig()
    for p, q in ((P_E, P_SI), (P_NI, (-1862.85, 737.33)), (P_SI, P_NI)):
        f = Front(s, ort, p, q)
        deckwand(f, 0.0, f.l, 27.36, [], unten=9.8 if f.l < 3 else 21.2)
        f.fertig()
    for p, q, front in ((P_S, P_N, True), (P_N, P_NI, False), (P_SI, P_S, False)):
        f = Front(s, ort, p, q)
        a, b = (1.05, f.l - 1.1) if front else ((1.0, f.l) if p == P_N else (0.0, f.l - 1.0))
        m = "SuedPortal"
        f.wand(0.0, f.l, 9.8, 25.5, [(a, b, 17.25, 24.4), (a, b, 11.0, 15.7)], m)
        attika(f, 0.0, f.l, 25.5, 0.4, "SuedAnthrazit", 0.07)
        f.laibung(a, b, 17.25, 24.4, 0.4, m)
        f.laibung(a, b, 11.0, 15.7, 0.4, m)
        f.wand(0.0, f.l, 21.2, 25.5, [(a, b, 17.25, 24.4)], m, -0.4, True)
        n = 5 if front else 2
        f.lamellen(a, b, 17.25, 18.2, -0.15)
        f.lamellen(a, b, 19.8, 20.25, -0.15)
        f.feld(a, b, 18.2, 19.8, -0.35, "SuedDunkel")
        f.feld(a, b, 20.25, 21.35, -0.15, m)
        f.lamellen(a, b, 23.1, 24.4, -0.15)
        f.feld(a, b, 23.1, 24.4, -0.25, m, innen=True)
        for i in range(n + 1):
            c = a + 0.05 + (b - a - 0.1) * i / n
            f.kasten(c - 0.045, c + 0.045, 18.2, 19.8, -0.28, -0.16, "SuedPfosten")
            f.kasten(c - 0.05, c + 0.05, 21.35, 23.1, -0.28, -0.16, "SuedAnthrazit", True)
        f.kasten(a, b, 22.15, 22.35, -0.27, -0.17, "SuedAnthrazit", True)
        if front:
            f.kasten(1.95, 5.95, 20.32, 21.32, -0.15, 0.12, "SuedSchildrot")
            f.feld(a, b, 11.0, 15.7, -2.7, "SuedDunkel")
            f.fenster(2.1, b, 11.05, 15.0, m, 2.6, 4, (13.7,), "SuedAnthrazit", 0.08, leibung=False)
            f.kasten(a, 2.1, 11.0, 15.7, -1.2, -0.3, "SuedStein")
            f.kasten(2.1, b, 15.0, 15.7, -1.2, -0.3, "SuedPortal")
        f.fertig()
    s.poly([L.V(p) for p in ring(ort, [P_N, P_NI, P_SI, P_S], 21.2)], "SuedDeck")
    s.poly([L.V(p) for p in ring(ort, [P_S, P_SI, P_NI, P_N], 15.7)], "SuedPortal")
    # ---- Tharandter Straße, gemessen ab der Ecke nach Süden; hinten im Foto 7,5 Prozent zu kurz, am DOM1 berichtigt
    f = Front(s, ort, SUED, OST)
    x = lambda v: f.l - (v if v < 18 else 18 + (v - 18) * 1.075)                                  # noqa: E731
    sp = lambda a, b, *r: (x(b), x(a), *r)                                                       # noqa: E731
    grund = lambda v: 11.0 + 0.95 * v / 60.0                                                     # noqa: E731
    hoch = [(8.75, 14.95), (16.95, 25.15), (27.2, 34.8), (37.5, 45.2), (47.3, 52.4)]
    kl = [(1.9, 2.9, 21.8, 23.75), (1.9, 2.9, 18.3, 20.3), (1.9, 2.9, 14.9, 16.9)]
    gl = [(16.65, 18.6, 2), (19.0, 22.35, 3), (22.9, 25.0, 2), (26.85, 28.95, 2), (29.5, 32.3, 3), (32.9, 34.9, 2), (36.95, 39.0, 2), (39.6, 42.5, 3), (43.0, 45.0, 2)]
    loecher = [sp(a, b, 17.35, 24.05, i < 2) for i, (a, b) in enumerate(hoch)] + [sp(53.6, 58.9, 18.75, 23.85)] + [sp(*q) for q in kl] + [sp(1.1, 3.1, 11.05, 13.2)]
    loecher += [sp(a, b, grund(a) + 0.1, 15.35) for a, b, _ in gl] + [sp(53.0, 64.9, 12.0, 16.7)]
    ende = x(61.0)
    teil = lambda a, b: [(max(q[0], a), min(q[1], b), *q[2:]) for q in loecher if q[1] > a and q[0] < b]      # noqa: E731
    deckwand(f, x(18.05), f.l, 27.36, teil(x(18.05), f.l))
    deckwand(f, x(44.8), x(18.05), 25.55, teil(x(44.8), x(18.05)))
    deckwand(f, ende, x(44.8), 26.25, teil(ende, x(44.8)))
    stirn(f, x(18.05), 25.55, 27.4, 0.32, True, "SuedStein")
    stirn(f, x(44.8), 25.55, 26.3, 0.32, False, "SuedStein")
    stirn(f, ende, 18.65, 26.3, 0.32, True, "SuedStein")
    f.tafeln(0.0, ende, 9.8, 18.65, teil(0.0, ende), "SuedStein")
    attika(f, 0.0, ende, 18.65, 0.32)
    for i, (a, b) in enumerate(hoch):
        c, d = x(b), x(a)
        oeffnung(f, c, d, 25.55, i < 2, 17.35)
    c, d = x(58.9), x(53.6)
    f.laibung(c, d, 18.75, 23.85, 0.3, "SuedFuge")
    f.lamellen(c, d, 18.75, 19.7)
    f.lamellen(c, d, 21.15, 23.85)
    f.feld(c, d, 19.7, 21.15, -0.3, "SuedDunkel")
    f.feld(c, d, 21.15, 23.85, -0.3, "SuedPutzmatt", innen=True)
    for i in range(1, 6):
        f.kasten(c + (d - c) * i / 6 - 0.045, c + (d - c) * i / 6 + 0.045, 19.7, 21.15, -0.16, -0.05, "SuedPfosten")
    for a, b, u, o in kl:
        f.fenster(x(b), x(a), u, o, "SuedStein", 0.18, 1, (), "SuedAnthrazit", bank=True)
    f.fenster(x(3.1), x(1.1), 11.05, 13.2, "SuedStein", 0.2, 2, (12.0,), "SuedAnthrazit", 0.07)
    for a, b, n in gl:
        laden(f, x(b), x(a), grund(a) + 0.1, 15.35, n, x(b) + 0.6)
    f.kasten(x(14.1), x(9.95), 12.75, 15.6, 0.0, 0.3, "SuedAnthrazit")
    f.feld(x(14.0), x(10.05), 12.85, 15.5, 0.305, "SuedSchild")
    f.kasten(x(33.6), x(29.3), 15.95, 16.9, 0.0, 0.2, "SuedSchildrot")
    f.kasten(x(24.4), x(18.1), 15.95, 16.45, 0.0, 0.14, "SuedSchild")
    f.kasten(x(57.0), x(53.2), 16.0, 17.2, 0.0, 0.18, "SuedSchildblau")
    f.feld(0.0, 7.8, 16.0, 18.65, -0.32, "SuedPutzmatt", innen=True)
    f.feld(7.8, 13.9, 17.0, 21.2, -0.34, "SuedPutzmatt", innen=True)          # Innenseite über dem Fuß der Rampe
    # Einfahrt ins Parkhaus
    c, d = x(64.9), x(53.0)
    f.laibung(c, d, 12.0, 16.7, 0.4, "SuedStein")
    f.feld(c, d, 10.5, 16.7, -5.5, "SuedDunkel")
    f.g.add(box(-d, -5.5, 16.68, -c, -0.4, 16.72, "Beton"))
    f.kasten(c, d, 14.95, 15.35, -0.6, -0.3, "SuedSchild")
    f.fertig()
    # ---- West- und Rückseite. ANNAHME: heller Putz, im Norden das Raster der Straßenseite
    f = Front(s, ort, NW, (-1963.46, 741.92))
    w = [(a, a + 3.1, u, o) for a in (1.2, 5.8) for u, o in ((25.2, 28.3), (17.35, 23.5))] + [(11.0, 15.5, 17.35, 23.5)]
    f.wand(0.0, 10.2, 9.8, 29.4, w[:4], "SuedPutzhell")
    f.wand(10.2, f.l, 9.8, 25.6, w[4:], "SuedPutzhell")
    f.feld(0.3, 10.2, 21.2, 29.4, -0.32, "SuedPutzmatt", innen=True)
    f.feld(10.2, f.l, 21.2, 25.6, -0.32, "SuedPutzmatt", innen=True)
    stirn(f, 10.2, 25.6, 29.4, 0.32, False, "SuedPutzhell")
    attika(f, 0.0, 10.2, 29.4, 0.32)
    attika(f, 10.2, f.l, 25.6, 0.32)
    for q in w:
        f.laibung(*q, 0.2, "SuedPutzhell")
        f.lamellen(*q, -0.12)
    f.fertig()
    f = Front(s, ort, (-1963.46, 741.92), (-1964.09, 772.32))
    w = [(a, a + 5.0, 17.35, 20.0) for a in (1.5, 8.7, 15.9, 23.1)]
    f.wand(0.0, f.l, 9.8, 25.6, w, "SuedPutzhell")
    f.feld(0.0, f.l, 21.2, 25.6, -0.32, "SuedPutzmatt", innen=True)
    attika(f, 0.0, f.l, 25.6, 0.32)
    for q in w:
        f.laibung(*q, 0.2, "SuedPutzhell")
        f.lamellen(*q, -0.12)
    f.fertig()
    for p, q, u, o in (((-1964.09, 772.32), (-1960.65, 772.52), 9.8, 24.8), ((-1960.65, 772.52), (-1960.86, 776.37), 9.8, 24.8), ((-1960.86, 776.37), (-1952.96, 776.83), 9.8, 24.8),
                       ((-1952.96, 776.83), (-1953.35, 784.45), 9.8, 22.3)):
        f = Front(s, ort, p, q)
        f.feld(0.0, f.l, u, o, 0.0, "SuedPutzhell")
        f.feld(0.0, f.l, 21.2, o, -0.3, "SuedPutzmatt", innen=True)
        attika(f, 0.0, f.l, o, 0.3, "SuedPfosten", 0.05)
        f.fertig()
    # ---- Parkdeck mit Stellplätzen, Leuchten und Technikhäusern
    deckel(s, ort, innen(DECK, 0.29), 21.2, "SuedDeck")
    for x0, z1 in ((-1948.0, 784.0), (-1931.0, 784.0), (-1914.0, 784.0), (-1897.5, 784.0), (-1880.5, 779.0)):
        z = 737.0
        while z <= z1:
            s.add(box(x0 - 4.9 - ort[0], ort[1] - z - 0.06, 1.2, x0 + 4.9 - ort[0], ort[1] - z + 0.06, 1.225, "SuedMarke", skip=("nz", "nx", "px", "ny", "py")))
            z += 2.5
        s.add(box(x0 - 0.06 - ort[0], ort[1] - z1, 1.2, x0 + 0.06 - ort[0], ort[1] - 737.0, 1.22, "SuedMarke", skip=("nz", "nx", "px", "ny", "py")))
        for z in (739.5, 750.0, 760.5, 771.0):
            if z < z1:
                s.add(L.tube([(x0 - ort[0], ort[1] - z, 1.2), (x0 - ort[0], ort[1] - z, 6.0)], 0.06, 6, "Rinne"))
                s.add(box(x0 - 0.55 - ort[0], ort[1] - z - 0.09, 5.98, x0 + 0.55 - ort[0], ort[1] - z + 0.09, 6.08, "Rinne"))
    for q in ((-1923.6, 728.0, -1915.4, 736.0, 25.35), (-1920.2, 786.3, -1905.4, 792.3, 24.75), (-1960.6, 771.6, -1953.2, 776.7, 24.85)):
        klotz(s, ort, *q[:4], 21.2, q[4], "SuedPutzhell")
    for q in ((-1942.0, 727.4, -1939.6, 731.8, 23.8), (-1937.6, 728.0, -1925.6, 730.9, 25.5), (-1933.0, 786.4, -1921.5, 788.8, 23.1), (-1900.4, 790.0, -1894.0, 792.4, 24.0)):
        klotz(s, ort, *q[:4], 21.2, q[4], "SuedStahlmantel", "SuedBlech")
    p = [(-1866.6, 750.9), (-1859.6, 749.5), (-1858.2, 753.4), (-1861.3, 760.0), (-1868.4, 756.4)]
    mantel(s, ort, p, 21.2, 25.45, "SuedPutzmatt", "SuedKies")
    # ---- Rampe vom Deck nach Osten hinab, 21,2 auf 17,2 m, mit Betonwand nach Süden
    fall = lambda q: 21.2 + (17.2 - 21.2) * min(max((q[0] + 1936.0) / 52.0, 0.0), 1.0)             # noqa: E731
    west = [KANTE[5], (-1953.35, 784.45), *RAMPE[1:5], KANTE[3], KANTE[4]]
    deckel(s, ort, west, 17.2, "Beton")
    a = [KANTE[3], KANTE[2], KANTE[1], (-1889.0, 797.0), KANTE[0]]
    b = [RAMPE[4], RAMPE[5], RAMPE[6], (-1897.0, 805.35), RAMPE[7]]
    for i in range(4):
        r = [a[i], b[i], b[i + 1], a[i + 1]]
        s.poly([L.V((q[0] - ort[0], ort[1] - q[1], fall(q) - NULL)) for q in r], "Beton")
        f = Front(s, ort, a[i], a[i + 1])
        hs = [fall(a[i]), fall(a[i + 1])]
        flaeche(f.g, [(-f.l, 0.0, hs[1] - 0.1), (-f.l, 0.0, 22.2), (0.0, 0.0, 22.2), (0.0, 0.0, hs[0] - 0.1)][::1], "Beton")
        f.feld(0.0, f.l, 21.1, 22.2, -0.3, "Beton", innen=True)
        attika(f, 0.0, f.l, 22.2, 0.3, "SuedPfosten", 0.04)
        f.fertig()
    for p, q in zip(KANTE[3:], KANTE[4:]):
        f = Front(s, ort, q, p)
        f.feld(0.0, f.l, 17.1, 22.2, 0.0, "Beton")
        f.feld(0.0, f.l, 21.1, 22.2, -0.3, "Beton", innen=True)
        attika(f, 0.0, f.l, 22.2, 0.3, "SuedPfosten", 0.04)
        f.fertig()
    f = Front(s, ort, b[0], a[0])
    f.feld(0.0, f.l, 17.1, 21.2, 0.0, "Beton", innen=True)
    f.fertig()
    for p, q in zip(RAMPE, RAMPE[1:]):
        o = 25.6 if p[0] > -1937 else 22.4 + 3.2 * max(0.0, (p[0] + 1953.4) / 17.4)
        f = Front(s, ort, p, q)
        f.feld(0.0, f.l, 9.8, o, 0.0, "Beton")
        f.feld(0.0, f.l, 17.1, o, -0.3, "Beton", innen=True)
        attika(f, 0.0, f.l, o, 0.3, "SuedPfosten", 0.05)
        f.fertig()
    # ---- niedrige Anbauten im Süden
    mantel(s, ort, SPEICHER, 9.8, 19.0, "SuedPutzhell", "SuedKies")
    mantel(s, ort, HOFDACH, 9.8, 16.2, "SuedPutzmatt", "SuedGruendach")
    mantel(s, ort, TOR, 9.8, 18.2, "SuedPutzmatt", "SuedGruendach")
    for x0 in (-1942.0, -1934.5, -1927.5):
        klotz(s, ort, x0 - 0.9, 800.2, x0 + 0.9, 802.0, 16.2, 16.75, "SuedPutzhell", "SuedKuppel")
    # dunkler Kern hinter Fugen und Öffnungen
    mantel(s, ort, innen(DECK, 0.42), 9.8, 21.1, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Drei-Kaiser-Hof
def gelaender(f, a, b, h, y=-0.12, hoch=1.0, stab=1.5, m="SuedBlech"):
    n = max(1, round((b - a) / stab))
    for i in range(n + 1):
        c = a + (b - a) * i / n
        f.kasten(c - 0.02, c + 0.02, h, h + hoch, y - 0.02, y + 0.02, m, True)
    for v in (0.35, 0.67, 1.0):
        f.kasten(a, b, h + hoch * v - 0.02, h + hoch * v + 0.02, y - 0.02, y + 0.02, m, True)


def sonnendach(s, ort, r, kanten, h, breit, steg=2.4, m="SuedBlech"):
    """Auskragende Lamellen rings um ein Dachgeschoss, kanten: Nummern der Seiten"""
    r = r if inhalt(r) > 0 else r[::-1]
    for i in kanten:
        f = Front(s, ort, r[(i + 1) % len(r)], r[i])
        for k in range(6):
            y = 0.2 + (breit - 0.2) * k / 5
            f.kasten(-y, f.l + y, h, h + 0.05, y - 0.07, y + 0.07, m, True)
        n = max(2, round(f.l / steg))
        for k in range(n + 1):
            f.kasten(f.l * k / n - 0.03, f.l * k / n + 0.03, h - 0.12, h, 0.0, breit, m, True)
        f.fertig()


@modell
def bau_kaiserhof():
    """Bürohaus an der Ecke Kesselsdorfer und Freiberger Straße: graue und türkise Putzfront, verglaster Rundvorbau über dem Eingang, Dachgeschoss mit Sonnendach"""
    s, ort = Soup(), ORT["bau_kaiserhof"]
    P, T, K = "SuedGrauputz", "SuedTuerkis", "SuedGrausockel"
    # ---- Kesselsdorfer Straße, s ab der Westecke
    f = Front(s, ort, SW, SO)
    grund = lambda v: 11.75 - 0.75 * v / 48.0                                                    # noqa: E731
    gruppen = [(1.35, 5.1, 3), (10.1, 20.65, 8), (25.2, 31.8, 5), (40.9, 46.1, 4)]
    fen = []
    for a, b, n in gruppen:
        w, t = 0.96 if n < 8 else 0.88, (b - a)
        for i in range(n):
            c = a + (t - w) * i / (n - 1)
            fen += [(c, c + w, 27.35, 29.15), (c, c + w, 23.72, 25.88)]
    lang = [(7.35, 8.4, 22.95, 29.15), (22.4, 23.5, 22.95, 29.15)]
    klein = [(7.35, 8.4, 18.85, 21.4), (14.85, 15.9, 18.85, 21.4), (22.45, 23.5, 18.85, 21.4), (41.1, 42.1, 19.0, 21.5)]
    achse = [(1.1, 3.4, 2), (3.8, 5.95, 2), (6.5, 9.65, 3), (10.25, 13.4, 3), (13.95, 17.1, 3), (17.7, 20.9, 3), (21.55, 24.8, 3), (25.25, 28.45, 3), (29.1, 31.3, 2), (40.95, 43.0, 2), (44.4, 46.3, 2)]
    unten = [(a, b, grund(a) + 0.12, 14.1) for a, b, _ in achse]
    mitte = [(a, b, 15.05, 17.8) for a, b, _ in achse]
    ein = (34.0, 39.2, 11.05, 17.95)
    loecher = fen + lang + klein + unten + mitte + [ein]
    teil = lambda a, b: [q for q in loecher if q[1] > a and q[0] < b]                            # noqa: E731
    f.wand(0.0, 33.0, 17.95, 30.25, teil(0.0, 33.0), P)
    f.wand(0.0, 33.0, 9.5, 17.95, teil(0.0, 33.0), K)
    f.wand(33.0, f.l, 17.95, 30.25, teil(33.0, f.l), T)
    f.wand(33.0, f.l, 9.5, 17.95, teil(33.0, f.l), K)
    for a, b, u, o in fen:
        f.fenster(a, b, u, o, P if a < 33 else T, 0.14, 1, (o - 0.5,) if u > 26 else (o - 0.5, u + 0.45), bank=True)
    for a, b, u, o in lang:
        f.fenster(a, b, u, o, P, 0.14, 1, (24.0, 25.9, 27.35), bank=True)
    for a, b, u, o in klein:
        f.fenster(a, b, u, o, P if a < 33 else T, 0.14, 1, (u + 1.1,), bank=True)
    for (a, b, u, o), (_, _, n) in zip(mitte, achse):
        f.fenster(a, b, u, o, K, 0.2, n, (15.95, 17.5))
    for (a, b, u, o), (_, _, n) in zip(unten, achse):
        laden(f, a, b, u, o, n, a + (b - a) / n + 0.12, K, "SuedRahmen")
    # Vordach und Rohre im Westteil, Blechband im Osten
    f.kasten(0.8, 32.6, 14.28, 14.33, 0.0, 1.25, "SuedBlech", True)
    for i in range(10):
        c = 0.95 + 31.4 * i / 9
        f.kasten(c - 0.03, c + 0.03, 14.14, 14.28, 0.0, 1.25, "SuedAnthrazit")
        f.rohr([(c, 0.02, 15.2), (c, 1.15, 14.33)], 0.015, "SuedBlech", 4)
    for h in (14.62, 14.82, 15.0):
        f.kasten(0.8, 32.6, h - 0.025, h + 0.025, 0.09, 0.14, "SuedBlech", True)
    f.kasten(39.4, f.l + 0.12, 14.5, 15.0, 0.0, 0.12, "SuedBlech")
    # Eingang unter dem Rundvorbau
    a, b, u, o = ein
    f.laibung(a, b, u, o, 1.4, K)
    f.feld(a, b, u, o, -1.4, "GlasHaus", True)
    for i in range(7):
        c = a + (b - a) * i / 6
        f.kasten(c - 0.05, c + 0.05, u, o, -1.4, -1.33, "SuedRahmen")
    for h in (13.6, 15.6):
        f.kasten(a, b, h - 0.06, h + 0.06, -1.4, -1.34, "SuedRahmen")
    for c in (35.15, 38.05):
        f.rohr([(c, -0.3, u - 0.6), (c, -0.3, 18.3)], 0.17, "SuedSchildblau", 12)
    # Rundvorbau: Bogen mit 5,5 m Sehne und 1,55 m Stich
    m, r = 36.4, 3.21
    al = math.asin(2.75 / r)
    bog = [(m + r * math.sin(-al + 2 * al * i / 8), 1.55 - r + r * math.cos(-al + 2 * al * i / 8)) for i in range(9)]
    stufen = [18.45, 19.25, 20.25, 21.65, 22.85, 24.05, 25.9, 26.85, 27.85, 29.35]
    for (c, y0), (d, y1) in zip(bog, bog[1:]):
        flaeche(f.g, [(-d, y1, 18.45), (-d, y1, 29.35), (-c, y0, 29.35), (-c, y0, 18.45)], "GlasHaus", True)
        for h in stufen:
            f.rohr([(c, y0, h), (d, y1, h)], 0.045, "SuedRahmen", 4)
    for c, y0 in bog:
        f.rohr([(c, y0, 18.4), (c, y0, 29.4)], 0.05, "SuedRahmen", 4)
    rnd = [(-c, y) for c, y in bog]
    f.g.add(loft([[(x * 1.0, y, h) for x, y in [(rnd[0][0], -0.02)] + [((x + m) * k - m, y * k) for x, y in rnd] + [(rnd[-1][0], -0.02)]] for h, k in ((18.18, 0.97), (18.42, 1.03))], "SuedRahmen"))
    f.g.add(loft([[(x * 1.0, y, h) for x, y in [(rnd[0][0], -0.02)] + [((x + m) * k - m, y * k) for x, y in rnd] + [(rnd[-1][0], -0.02)]] for h, k in ((29.35, 1.06), (29.5, 1.1), (29.75, 0.75))], "SuedRahmen"))
    f.kasten(-0.02, f.l + 0.05, 30.25, 30.36, -0.3, 0.06, "SuedAnthrazit")
    gelaender(f, 0.2, f.l - 0.1, 30.36)
    f.fertig()
    # ---- Freiberger Straße, s ab der Südostecke
    f = Front(s, ort, SO, NO)
    spalten = [2.4, 3.82, 6.3, 7.7, 9.1, 11.72, 13.1, 14.5, 16.95, 18.3]
    fen = [(c, c + 1.03, u, o) for c in spalten for u, o in ((27.35, 29.15), (23.72, 25.88))]
    achse = [(1.5, 4.8), (5.4, 8.65), (9.2, 12.4), (13.05, 16.25), (16.8, 20.0)]
    mitte = [(a, b, 15.25, 17.8) for a, b in achse]
    unten = [(a, b, 10.9 - 0.12 * a, 14.42) for a, b in achse]
    gross = (7.0, 14.95, 18.95, 22.15)
    f.wand(0.0, f.l, 17.95, 30.25, fen + [gross], T)
    f.wand(0.0, f.l, 6.2, 17.95, mitte + unten, K)
    for a, b, u, o in fen:
        f.fenster(a, b, u, o, T, 0.14, 1, (o - 0.5,) if u > 26 else (o - 0.5, u + 0.45), bank=True)
    f.fenster(*gross, T, 0.05, 7, (21.55, 20.0), r=0.09)
    for a, b in ((4.8, 5.9), (5.92, 7.0), (14.95, 15.95), (15.97, 17.05)):
        f.kasten(a, b, 18.9, 22.2, 0.0, 0.07, "SuedBlech")
    f.kasten(7.0, 14.95, 18.85, 18.95, 0.0, 0.1, "SuedRahmen")
    for a, b, u, o in mitte:
        f.fenster(a, b, u, o, K, 0.2, 3, (16.05,), r=0.075)
    for a, b, u, o in unten:
        f.fenster(a, b, u, o, K, 0.2, 3, (13.65, 12.1), r=0.075)
    f.kasten(-0.12, f.l, 14.52, 15.15, 0.0, 0.14, "SuedBlech")
    f.kasten(-0.05, f.l + 0.05, 30.25, 30.36, -0.3, 0.06, "SuedAnthrazit")
    gelaender(f, 0.1, f.l - 0.3, 30.36)
    f.fertig()
    # ---- Rückseiten. ANNAHME: Fensterreihen in gleichem Abstand
    def reihe(p, q, u, o, zeilen, m, breit=1.05, pitch=2.9, fuss=None):
        f = Front(s, ort, p, q)
        n = max(1, int((f.l - 0.8) / pitch))
        w = [(f.l * (i + 0.5) / n - breit / 2, f.l * (i + 0.5) / n + breit / 2, a, b) for i in range(n) for a, b in zeilen] if zeilen else []
        f.wand(0.0, f.l, u, o, w, m)
        for q2 in w:
            f.fenster(*q2, m, 0.14, 1, (q2[3] - 0.5,), bank=True)
        f.kasten(0.0, f.l, o, o + 0.1, -0.3, 0.05, "SuedAnthrazit")
        f.fertig()
    reihe((-1842.0, 683.2), (-1900.6, 683.2), 19.0, 30.25, [(27.35, 29.15), (23.72, 25.88)], P)
    reihe((-1900.6, 683.2), SW, 6.2, 30.25, [], P)
    reihe(NO, (-1842.0, 684.75), 6.2, 30.25, [], T)
    reihe((-1842.0, 684.75), (-1842.0, 683.2), 6.2, 30.25, [], T)
    stock = [(23.7, 25.6), (19.9, 21.8), (16.1, 18.0), (12.3, 14.2), (8.7, 10.7)]
    reihe((-1842.0, 683.2), (-1840.04, 682.94), 6.2, 26.7, [], P)
    reihe((-1840.04, 682.94), (-1864.2, 658.32), 6.2, 26.7, stock, P)
    reihe((-1864.2, 658.32), (-1874.91, 668.82), 6.2, 26.7, stock, P)
    reihe((-1874.91, 668.82), (-1868.5, 675.5), 22.0, 26.7, [], P)
    reihe((-1868.5, 675.5), (-1868.5, 683.2), 22.0, 26.7, [], P)
    deckel(s, ort, FLUEGEL, 26.69, "SuedKies")
    klotz(s, ort, -1861.5, 666.0, -1858.0, 668.4, 26.5, 28.3, "SuedStahlmantel", "SuedBlech")
    # Halle mit Glasdach zwischen Riegel und Flügel, Galerie zum Hof
    hof = [(-1874.91, 668.82), (-1880.59, 663.06), (-1881.99, 664.28), (-1884.16, 662.19), (-1892.5, 665.04), (-1899.84, 667.54), (-1896.55, 678.03), (-1900.1, 677.47), (-1900.6, 683.2)]
    for i, (p, q) in enumerate(zip(hof, hof[1:])):
        f = Front(s, ort, p, q)
        o = 22.9 if i < 4 else 19.2
        w = [(0.4, f.l - 0.4, 12.4, 18.2)] if f.l > 7 else []
        f.wand(0.0, f.l, 6.2, o, w, P)
        for q2 in w:
            f.fenster(*q2, P, 0.15, round(f.l / 1.3), (14.4, 16.3))
        f.kasten(0.0, f.l, o, o + 0.1, -0.3, 0.05, "SuedAnthrazit")
        f.fertig()
    f = Front(s, ort, (-1892.5, 665.04), (-1893.5, 683.2))
    f.feld(0.0, f.l, 19.0, 22.9, 0.0, P)
    f.fertig()
    for d in dreiecke(HALLE):
        flaeche(s, ring(ort, d[::-1], 22.86), "GlasHaus", True)
    for i in range(12):
        x0 = -1892.6 + 2.0 * i - ort[0]
        z0 = 665.2 if i < 7 else 668.0 + max(0.0, (i - 8) * 1.9)
        s.add(box(x0 - 0.05, ort[1] - 683.2, 2.84, x0 + 0.05, ort[1] - z0, 2.95, "SuedRahmen", skip=("nz",)))
    for z0 in (669.5, 673.0, 676.5, 680.0):
        s.add(box(-1892.9 - ort[0], ort[1] - z0 - 0.05, 2.84, -1869.0 - (4.5 if z0 < 673 else 0) - ort[0], ort[1] - z0 + 0.05, 2.94, "SuedRahmen", skip=("nz",)))
    deckel(s, ort, STREIF, 19.19, "SuedGruendach")
    # ---- Dach, zurückgesetztes Dachgeschoss, Technik und Funkmast
    deckel(s, ort, RIEGEL, 30.24, "SuedKies")
    d = DACHHAUS if inhalt(DACHHAUS) > 0 else DACHHAUS[::-1]
    for p, q in zip(d, d[1:] + d[:1]):
        f = Front(s, ort, q, p)
        n = max(1, round(f.l / 1.25))
        f.feld(0.0, f.l, 30.1, 33.15, 0.0, "SuedBlech")
        if p[1] > 686 or q[1] > 686:
            f.feld(0.15, f.l - 0.15, 30.45, 32.75, 0.02, "GlasHaus", True)
            for i in range(n + 1):
                c = 0.15 + (f.l - 0.3) * i / n
                f.kasten(c - 0.05, c + 0.05, 30.45, 32.75, 0.0, 0.07, "SuedRahmen")
            f.kasten(0.15, f.l - 0.15, 31.35, 31.43, 0.0, 0.06, "SuedRahmen")
        f.kasten(-0.25, f.l + 0.25, 33.15, 33.4, -0.4, 0.25, "SuedBlech")
        f.fertig()
    deckel(s, ort, d, 33.38, "SuedKies")
    kanten = [i for i, (p, q) in enumerate(zip(d, d[1:] + d[:1])) if (p in DACHHAUS[:3]) and (q in DACHHAUS[:3])]
    sonnendach(s, ort, d, kanten, 32.98, 1.75)
    for x0, z0, x1, z1, o, m in ((-1886.6, 690.0, -1882.6, 695.2, 36.6, "SuedPutzhell"), (-1876.6, 686.0, -1872.8, 688.4, 35.9, "SuedStahlmantel"), (-1872.4, 685.2, -1859.0, 687.0, 34.3, "SuedStahlmantel"),
                                 (-1868.0, 694.0, -1862.0, 696.0, 34.6, "SuedStahlmantel")):
        klotz(s, ort, x0, z0, x1, z1, 33.3, o, m, "SuedBlech")
    x0, y0 = -1884.6 - ort[0], ort[1] - 695.7
    s.add(L.tube([(x0, y0, 13.3), (x0, y0, 22.6)], 0.09, 8, "Rinne"))
    for h, w in ((20.6, 0.0), (20.6, 2.1), (20.6, 4.2)):
        x1, y1 = x0 + 0.32 * math.cos(w), y0 + 0.32 * math.sin(w)
        s.add(box(x1 - 0.08, y1 - 0.08, h, x1 + 0.08, y1 + 0.08, h + 1.9, "SuedPutzhell"))
    mantel(s, ort, innen(RIEGEL, 1.6), 9.5, 30.0, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Kesselsdorfer Straße 8
def klappladen(f, a, b, u, o):
    """Schiebeladen aus grauen Lamellen vor der Wand"""
    f.kasten(a, b, u, o, 0.03, 0.06, "SuedLaden")
    n = round((o - u) / 0.2)
    for i in range(n):
        h = u + (o - u) * (i + 0.4) / n
        for q in ([(-b, 0.1, h), (-b, 0.06, h + 0.07), (-a, 0.06, h + 0.07), (-a, 0.1, h)], [(-b, 0.06, h - 0.01), (-b, 0.1, h), (-a, 0.1, h), (-a, 0.06, h - 0.01)]):
            flaeche(f.g, q, "SuedLaden")


@modell
def bau_kes8():
    """Wohn- und Geschäftshaus Kesselsdorfer Straße 8, Ecke Gröbelstraße: graubrauner Sockel, weißer Putz mit Schiebeläden, Dachgeschoss mit Sonnendach"""
    s, ort = Soup(), ORT["bau_kes8"]
    W, K = "SuedWeiss", "SuedSockelbraun"
    grund = lambda v: 12.3 - 0.55 * v / 57.0                                                     # noqa: E731
    zeilen = [(27.05, 29.35), (24.05, 26.4), (21.1, 23.4)]
    # ---- Kesselsdorfer Straße, s ab der Ecke Gröbelstraße
    for p, q, null in ((B8, C8, 0.0), (C8, D8, 51.91)):
        f = Front(s, ort, p, q)
        v = lambda a: a - null                                                                   # noqa: E731
        spalten = [(5.2, 6.25), (7.7, 10.0), (11.2, 13.4), (14.9, 17.2), (18.35, 20.4), (22.85, 24.85), (25.5, 27.75), (29.0, 31.15), (32.4, 34.3), (35.9, 38.0), (39.2, 41.4), (42.6, 44.7), (45.75, 48.2), (50.0, 51.6), (53.4, 55.4)]
        laden_ = [[(5.2, 5.95), (7.65, 8.7), (11.15, 12.9), (15.6, 17.25), (18.4, 20.0), (23.0, 24.4), (25.5, 27.2), (29.0, 30.2), (32.35, 33.8), (35.85, 37.9), (39.2, 40.6), (42.6, 44.1), (45.75, 47.1)],
                  [(5.65, 6.3), (8.4, 10.05), (12.75, 13.6), (14.8, 15.9), (18.3, 20.3), (23.6, 24.85), (25.45, 27.4), (29.8, 31.2), (32.4, 33.8), (36.6, 38.0), (40.6, 41.75), (43.3, 44.6), (47.3, 48.45)],
                  [(5.2, 6.05), (8.3, 10.05), (11.15, 12.9), (14.75, 15.9), (18.4, 20.0), (23.0, 24.5), (27.0, 28.0), (28.95, 31.1), (32.35, 33.8), (36.6, 38.0), (39.2, 41.0), (43.3, 44.5), (45.8, 47.8)]]
        schlitze = [(8.1, 8.8), (10.1, 10.5), (10.95, 11.35), (12.2, 12.9), (13.7, 14.4), (15.6, 16.0), (17.75, 18.1), (18.7, 19.35), (19.95, 20.35), (21.7, 22.05), (24.65, 25.0), (27.55, 28.35), (29.0, 29.4), (29.75, 30.1),
                    (31.15, 31.85), (32.6, 33.0), (33.5, 34.3), (36.2, 36.6), (37.3, 38.0), (38.6, 39.0), (40.1, 40.8), (41.3, 42.0), (43.0, 43.4), (44.3, 44.8), (45.3, 45.95), (46.5, 46.9), (47.4, 47.8), (49.1, 51.4), (53.4, 55.4)]
        gl = [(0.12, 6.55, 5), (6.9, 11.8, 4), (12.15, 15.9, 3), (16.35, 20.6, 4), (21.0, 25.4, 4), (25.9, 30.2, 4), (30.7, 35.0, 4), (35.5, 39.8, 4), (40.3, 44.6, 4), (45.1, 48.6, 3), (49.1, 51.4, 2), (52.6, 56.6, 3)]
        drin = lambda r: [q2 for q2 in r if null <= q2[0] and q2[1] <= null + f.l + 0.01]         # noqa: E731
        w = [(v(a), v(b), u, o) for a, b in drin(spalten) for u, o in zeilen]
        ecke = [(0.0, 2.65, u + 0.05, o) for u, o in zeilen] if null == 0 else []
        ob = [(v(a), v(b), 16.8, 19.45) for a, b in drin(schlitze)] + ([(0.0, 6.4, 16.75, 19.5)] if null == 0 else [])
        un = [(v(a), v(b), grund(a), 15.3) for a, b, _ in drin(gl)]
        f.wand(0.0, f.l, 20.2, 30.4, w + ecke, W)
        f.wand(0.0, f.l, 8.5, 20.2, ob + un, K)
        f.kasten(0.0, f.l, 20.15, 20.25, 0.0, 0.03, "SuedAnthrazit")
        for a, b, u, o in w:
            f.fenster(a, b, u, o, W, 0.16, 2 if b - a > 1.4 else 1, (u + 1.0,) if a + null > 49 else (), "Fensterweiss")
            f.kasten(a - 0.45, b + 0.3, o, o + 0.06, 0.0, 0.11, "SuedLaden")
            f.kasten(a - 0.3, b + 0.3, u - 0.06, u, 0.0, 0.11, "SuedLaden")
        for i, zeile in enumerate(laden_):
            for a, b in drin(zeile):
                klappladen(f, v(a), v(b), *zeilen[i])
        for a, b, u, o in ecke:
            f.fenster(a, b, u, o, W, 0.03, 2, (), "Fensterweiss", 0.07)
        for i, (a, b, u, o) in enumerate(ob):
            f.fenster(a, b, u, o, K, 0.03 if b - a > 6 else 0.16, 4 if b - a > 6 else 2 if b - a > 1.5 else 1, (), "SuedAnthrazit", 0.05)
        for (a, b, u, o), (_, _, n) in zip(un, drin(gl)):
            laden(f, a, b, u, o, n, a + (b - a) * 0.4, K)
        if null == 0:                                                        # Sonnendach über den Läden, an Stangen abgehängt
            for k in range(6):
                f.kasten(-0.2 - 0.24 * k, 14.2, 15.78, 15.83, 0.18 + 0.24 * k, 0.32 + 0.24 * k, "SuedBlech", True)
            for c in (0.3, 1.8, 3.3, 4.85, 6.4, 8.9, 11.4, 13.9):
                f.kasten(c - 0.03, c + 0.03, 15.66, 15.78, 0.0, 1.5, "SuedBlech")
                f.rohr([(c, 0.02, 17.2 if c > 7 else 18.0), (c, 1.4, 15.8)], 0.016, "SuedBlech", 4)
        attika(f, 0.0, f.l, 30.4, 0.3)
        gelaender(f, 0.15, f.l, 30.45, stab=1.6)
        f.fertig()
    # ---- Gröbelstraße: gemessen ab der Ecke nach Norden
    f = Front(s, ort, A8, B8)
    x = lambda a, b, *r: (f.l - b, f.l - a, *r)                                                  # noqa: E731
    ecke = [x(0.0, 1.55, u + 0.05, o) for u, o in zeilen]
    w = [x(2.75, 3.5, *z) for z in zeilen] + [x(5.85, 7.9, *z) for z in zeilen] + [x(9.1, 10.9, *z) for z in zeilen]
    treppe = [x(13.1, 16.4, u, o + 0.15) for u, o in zeilen]
    ob = [x(0.0, 5.6, 16.75, 19.5), x(6.35, 7.25, 16.8, 19.5), x(8.5, 8.9, 16.8, 19.5), x(9.2, 9.6, 16.8, 19.5), x(10.5, 11.4, 16.8, 19.5), x(13.1, 16.4, 16.8, 19.55), x(19.5, 21.0, 16.85, 19.55)]
    un = [x(0.15, 5.6, 12.4, 15.35), x(6.35, 11.6, 12.45, 15.35), x(13.1, 16.6, 12.6, 15.35)]
    tor = x(18.5, 21.2, 12.6, 15.75)
    balkon = f.l - 18.5
    f.wand(balkon, f.l, 20.2, 30.4, ecke + w + treppe, W)
    f.wand(0.0, f.l, 8.5, 20.2, ob + un + [tor], K)
    f.kasten(0.0, f.l, 20.15, 20.25, 0.0, 0.03, "SuedAnthrazit")
    f.kasten(0.0, balkon, 20.2, 30.42, -1.98, -1.78, W, True)                                     # zurückliegende Wand hinter den Balkonen
    flaeche(f.g, [(-balkon, -1.9, 20.2), (-balkon, -1.9, 30.4), (-balkon, 0.0, 30.4), (-balkon, 0.0, 20.2)][::-1], W)
    for u, o in zeilen:
        f.kasten(0.0, balkon, u - 0.35 if u > 22 else 20.2, u - 0.1, -1.8, 0.25, W, True)
        f.feld(1.0, 2.6, u, o - 0.15, -1.76, "GlasHaus", True)
        for a, b in ((0.95, 1.03), (1.76, 1.84), (2.57, 2.65)):
            f.kasten(a, b, u, o - 0.15, -1.78, -1.72, "Fensterweiss")
        for h in (u + 0.1, u + 0.45, u + 0.93):
            f.kasten(0.01, 0.05, h - 0.02, h + 0.02, -1.78, 0.2, "SuedBlech", True)
        gelaender(f, 0.03, balkon - 0.03, u - 0.1, 0.2, 1.05, 0.14, "SuedBlech")
    for a, b, u, o in ecke:
        f.fenster(a, b, u, o, W, 0.03, 1, (), "Fensterweiss", 0.07)
    for i, (a, b, u, o) in enumerate(w):
        f.fenster(a, b, u, o, W, 0.16, 2 if b - a > 1.4 else 1, (), "Fensterweiss")
        f.kasten(a - 0.3, b + 0.75, o, o + 0.06, 0.0, 0.11, "SuedLaden")
        f.kasten(a - 0.3, b + 0.75, u - 0.06, u, 0.0, 0.11, "SuedLaden")
    for i, r in enumerate(([(2.45, 3.5), (6.3, 8.2), (9.15, 10.95)], [(2.5, 3.45), (5.85, 7.65), (10.9, 11.85)], [(2.5, 3.45), (5.5, 7.35), (10.95, 11.85)])):
        for a, b in r:
            klappladen(f, f.l - b, f.l - a, *zeilen[i])
    for a, b, u, o in treppe:
        f.fenster(a, b, u, o, W, 0.16, 2, (u + 1.0, u + 1.75), "Fensterweiss", bank=True)
    for a, b, u, o in ob:
        breit = b - a > 5
        f.fenster(a, b, u, o, K, 0.03 if breit else 0.16, 3 if breit else 2 if b - a > 1.3 else 1, (18.15,) if 1.3 < b - a < 4 else (), "SuedAnthrazit", 0.05)
    laden(f, *un[0], 5, un[0][0] + 1.6, K)
    laden(f, *un[1], 5, un[1][0] + 2.1, K)
    f.fenster(*un[2], K, 0.2, 3, (14.75,), "SuedLaden", 0.07)
    f.laibung(*tor, 3.0, "SuedPutzhell")
    f.feld(*tor, -3.0, "SuedDunkel")
    for k in range(6):
        f.kasten(f.l - 12.8, f.l + 0.2 + 0.24 * k, 15.78, 15.83, 0.18 + 0.24 * k, 0.32 + 0.24 * k, "SuedBlech", True)
    for c in (0.4, 1.9, 3.7, 5.5, 8.0, 10.4, 12.6):
        f.kasten(f.l - c - 0.03, f.l - c + 0.03, 15.66, 15.78, 0.0, 1.5, "SuedBlech")
        f.rohr([(f.l - c, 0.02, 17.2 if c > 6 else 18.0), (f.l - c, 1.4, 15.8)], 0.016, "SuedBlech", 4)
    attika(f, balkon, f.l, 30.4, 0.3)
    gelaender(f, f.l - 12.6, f.l - 0.1, 30.45, stab=1.6)
    f.fertig()
    # ---- Rückseiten. ANNAHME: Fenster in gleichem Abstand
    def rueck(p, q, u, o, w_z, m, pitch=3.6, breit=1.5):
        f = Front(s, ort, p, q)
        n = max(1, int((f.l - 0.8) / pitch))
        r = [(f.l * (i + 0.5) / n - breit / 2, f.l * (i + 0.5) / n + breit / 2, a, b) for i in range(n) for a, b in w_z]
        f.wand(0.0, f.l, u, o, r, m)
        for q2 in r:
            f.fenster(*q2, m, 0.16, 2, (), "Fensterweiss", bank=True)
        f.kasten(0.0, f.l, o, o + 0.09, -0.3, 0.05, "SuedAnthrazit")
        f.fertig()
    rueck(D8, (-1900.6, 681.6), 8.5, 30.4, [], W)
    rueck((-1900.6, 681.6), (-1949.6, 681.0), 15.0, 30.4, zeilen, W)
    rueck((-1949.6, 681.0), (-1949.65, 672.64), 8.5, 30.4, [], W)
    rueck((-1949.65, 672.64), (-1962.8, 676.08), 8.5, 30.4, zeilen + [(16.8, 19.0), (13.2, 15.4)], W)
    rueck((-1962.8, 676.08), A8, 8.5, 20.2, [], K)
    mantel(s, ort, NIEDER8, 7.5, 21.4, "SuedPutzhell", "SuedGruendach")
    mantel(s, ort, FLACH8, 7.5, 16.6, "SuedPutzhell", "SuedGruendach")
    deckel(s, ort, VOLL8, 30.38, "SuedKies")
    # ---- Dachgeschoss
    d = DACH8 if inhalt(DACH8) > 0 else DACH8[::-1]
    for p, q in zip(d, d[1:] + d[:1]):
        f = Front(s, ort, q, p)
        n = max(1, round(f.l / 3.7))
        r = [(f.l * (i + 0.5) / n - 0.95, f.l * (i + 0.5) / n + 0.95, 30.35, 32.6) for i in range(n)]
        f.wand(0.0, f.l, 30.2, 33.0, r, W)
        for i, q2 in enumerate(r):
            f.fenster(*q2, W, 0.14, 2, (), "Fensterweiss")
            if i % 3 != 1:
                klappladen(f, q2[0] - 0.55, q2[0] + 0.45, 30.35, 32.6)
        f.kasten(-0.12, f.l + 0.12, 33.0, 33.2, -0.4, 0.12, "SuedBlech")
        f.fertig()
    deckel(s, ort, d, 33.18, "SuedGruendach")
    kanten = [i for i, (p, q) in enumerate(zip(d, d[1:] + d[:1])) if (p, q) in ((DACH8[0], DACH8[1]), (DACH8[1], DACH8[0]), (DACH8[0], DACH8[3]), (DACH8[3], DACH8[0]))]
    sonnendach(s, ort, d, kanten, 33.02, 1.75, 1.8)
    for x0 in (-1950.0, -1936.0, -1922.0, -1909.0):
        klotz(s, ort, x0 - 1.3, 684.6, x0 + 1.3, 687.2, 33.1, 34.7, "SuedPutzhell", "SuedBlech")
    mantel(s, ort, innen(VOLL8, 0.6), 8.5, 30.1, "SuedDunkel")
    return s


# ------------------------------------------------------------------ Wohnblock Löbtauer Straße
def bodenfenster(f, a, b, u, o, m, glas=None, tief=0.18, gitter=1.0, rahmen="SuedBronzedunkel", fein=True):
    """Bodentiefes Fenster, glas: Ende der Scheibe, daneben eine bronzefarbene Tafel; unten Brüstung aus Glas mit Handlauf"""
    c = glas or b
    f.laibung(a, b, u, o, tief, m)
    f.feld(a, c, u, o, -tief, "GlasHaus", True)
    y0, y1 = -tief - 0.01, -tief + 0.05
    for q in ((a, c, u, u + 0.07), (a, c, o - 0.07, o), (a, a + 0.07, u + 0.07, o - 0.07), (c - 0.07, c, u + 0.07, o - 0.07)):
        if fein:
            f.kasten(*q, y0, y1, rahmen)
        else:
            f.feld(*q, -tief + 0.02, rahmen)
    if c < b:
        f.kasten(c, b, u, o, -tief, -0.03, "SuedBronze")
    elif b - a > 1.15:
        f.kasten((a + b) / 2 - 0.05, (a + b) / 2 + 0.05, u + 0.07, o - 0.07, y0, y1 - 0.004, rahmen)
    if gitter:
        f.kasten(a, c, u + gitter - 0.03, u + gitter, -0.05, -0.02, "SuedBlech", True)
    f.kasten(a - 0.05, b + 0.05, u - 0.06, u, -0.02, 0.05, "SuedBronzedunkel")


def balkon(f, a, b, h, tief, platte, mitte=None, offen=0.0, hoch=1.15, m="Beton"):
    """Balkon mit Betonplatte in Höhe h; Brüstung aus Tafeln, offen: Länge des Stabgitters an der linken Seite, mitte: helle Tafel (s0, s1)"""
    f.kasten(a, b, h - 0.2, h, 0.0, tief, m, True)
    f.kasten(a, b, h - 0.02, h + hoch, tief - 0.04, tief, platte, True)
    if mitte:
        f.kasten(*mitte, h - 0.01, h + hoch - 0.01, tief - 0.03, tief + 0.012, "SuedBalkonbeige")
    for s in (a, b - 0.04):
        if offen and s == a:
            f.kasten(s, s + 0.04, h - 0.1, h + 0.3, 0.0, tief, "SuedBronzedunkel", True)
            f.kasten(s, s + 0.04, h + hoch - 0.04, h + hoch, 0.0, tief, "SuedBronzedunkel", True)
            for i in range(9):
                y = tief * (i + 0.5) / 9
                f.kasten(s + 0.01, s + 0.03, h + 0.3, h + hoch - 0.04, y - 0.012, y + 0.012, "SuedBronzedunkel", True)
        else:
            f.kasten(s, s + 0.04, h - 0.02, h + hoch, 0.0, tief - 0.04, platte, True)


def loggia(f, a, b, u, o, tief, m, tuer=0.5):
    """Zurückspringender Teil der Front mit durchgehender Rückwand; Türen je Geschoss setzt der Aufrufer nicht einzeln"""
    f.laibung(a, b, u, o, tief, m)
    f.feld(a, b, u, o, -tief, m)


@modell
def bau_loebtauer():
    """Wohnblock an der Löbtauer Straße: Ecke hellblau über zwei Klinkergeschossen, Mitte cremefarben mit Staffelgeschoss, im Nordosten graue Putzfront mit Kopfbau"""
    s, ort = Soup(), ORT["bau_loebtauer"]
    H, Z, C, D, G, T = "SuedHellblau", "SuedBacksteinbraun", "SuedCreme", "SuedCremedunkel", "SuedLilagrau", "SuedTaupe"
    boden = 5.0
    ober = [(14.4, 16.85), (17.5, 19.9), (20.55, 22.95)]
    TR = 24.32
    # ---- Südostfront zur Löbtauer Straße, s ab der Südecke
    f = Front(s, ort, S7, E7)
    spalten = [(1.75, 3.2, 2.5), (4.0, 5.4, 4.75), (6.2, 7.55, 6.9), (8.35, 9.75, 9.0), (11.1, 12.45, 11.8), (21.0, 22.35, 21.65)]
    blau = [(a, b, u, o, c) for a, b, c in spalten for u, o in ober] + [(a, b, 23.68, 26.1, c) for a, b, c in spalten[1:4]]
    zieg = [(a - 0.1, b - 0.1, u, o, None) for a, b, c in spalten for u, o in ((7.15, 9.75), (10.8, 13.6))]
    log = (13.75, 19.7, 10.6, 23.2)
    tor = (13.9, 19.6, 6.4, 9.8)
    f.wand(0.0, 23.6, 13.66, TR, blau + [log], H)
    f.wand(3.4, 11.3, TR, 27.0, blau, H)
    f.wand(0.0, 23.6, boden, 13.66, zieg + [log, tor], Z)
    for a, b, u, o, c in blau:
        bodenfenster(f, a, b, u, o, H, c)
    for a, b, u, o, c in zieg:
        bodenfenster(f, a, b, u, o, Z, None, 0.2)
    loggia(f, *log, 2.0, H)
    for u in (10.62, 14.1, 17.2, 20.3):
        for a, b in ((14.0, 14.9), (15.2, 17.0), (17.6, 18.8)):
            f.kasten(a, b, u, u + 2.35, -2.0, -1.93, "SuedBronzedunkel")
            f.feld(a + 0.08, b - 0.08, u + 0.08, u + 2.27, -1.92, "GlasHaus", True)
        f.kasten(16.65, 16.75, u, u + 2.5, -1.9, 0.0, "SuedBalkonbeige", True)
    for h in (14.15, 17.25, 20.35):
        balkon(f, 13.75, 19.7, h, 0.35, "SuedBalkonbraun", (16.3, 17.2), hoch=1.3)
        f.kasten(13.75, 19.7, h - 0.2, h, -2.0, 0.0, "Beton", True)
    f.kasten(13.75, 19.7, 10.6, 11.75, -0.06, 0.0, "SuedBalkonbraun", True)
    f.kasten(16.2, 17.1, 10.62, 11.73, -0.05, 0.012, "SuedBalkonbeige")
    f.laibung(*tor, 2.4, Z)
    f.feld(*tor, -2.4, Z)
    f.kasten(14.1, 16.0, 7.0, 9.6, -2.4, -2.33, "SuedBronzedunkel")
    f.feld(14.2, 15.9, 7.1, 9.5, -2.32, "GlasHaus", True)
    f.kasten(17.2, 18.4, 6.8, 9.2, -2.4, -2.33, "SuedBronzedunkel")
    # Mitte
    fen, tueren = [], []
    for i, (u, o) in enumerate(((10.55, 13.55), (14.4, 16.8), (17.5, 19.88), (20.6, 23.0))):
        fen += [(39.7, 40.9, u, o), (41.9, 42.6, u, o)]
        tueren += [(24.6, 25.7, u - 0.1, o), (26.6, 27.35, u - 0.1, o), (43.6, 44.3, u - 0.1, o), (45.2, 46.3, u - 0.1, o)]
        k = o - 1.7 if i == 0 else o - 1.3
        fen += [(28.2, 28.95, k, o), (29.9, 31.0, k, o)]
    nische = [(33.95, 36.8, 11.2, 13.95), (33.95, 36.8, 14.95, 17.1), (33.95, 36.8, 18.05, 20.2), (33.95, 36.8, 21.15, 23.3)]
    eg = [(25.0, 26.2, 7.15, 9.7), (27.1, 29.5, 7.15, 9.7), (30.4, 31.6, 7.15, 9.7), (40.5, 41.7, 7.15, 9.65), (42.6, 45.0, 7.15, 9.65), (45.9, 47.0, 7.15, 9.65)]
    ein = (34.5, 37.3, 6.4, 9.3)
    f.wand(23.6, 47.2, 10.65, 24.3, fen + tueren + nische, C)
    f.wand(23.6, 47.2, boden, 10.65, eg + [ein] + [q for q in fen + tueren if q[2] < 10.65], D)
    for q in fen + tueren:
        bodenfenster(f, *q, C, None, 0.16, 1.05 if q in fen and q[3] - q[2] > 2.0 else 0)
        if q in fen and q[3] - q[2] > 2.0:
            f.kasten(q[0], q[1], q[2], q[2] + 0.55, -0.06, -0.02, "SuedBronze")
    for q in eg:
        bodenfenster(f, *q, D, None, 0.2, 0)
    for a, b, u, o in nische:
        loggia(f, a, b, u, o, 1.5, C)
        f.feld(a + 0.1, b - 0.9, u, o - 0.15, -1.48, "GlasHaus", True)
        f.kasten(a, b, u, u + 0.6, -0.06, -0.02, "SuedBronze", True)
        f.kasten(a, b, u + 1.02, u + 1.06, -0.06, -0.02, "SuedBronzedunkel", True)
    f.laibung(*ein, 1.6, D)
    f.feld(*ein, -1.6, "SuedBronzedunkel")
    f.feld(35.2, 36.3, 6.9, 9.0, -1.58, "GlasHaus", True)
    for a, b in ((24.4, 28.8), (43.3, 47.1)):
        for h in (10.5, 14.35, 17.45, 20.5):
            balkon(f, a, b, h, 1.55, "SuedBalkonblau", None, 1.5)
            f.kasten((a + b) / 2 - 0.01, (a + b) / 2 + 0.01, h, h + 1.15, 1.55, 1.553, "SuedBronzedunkel")
    # Fallrohre an den Nähten
    for c, m_o in ((13.45, 23.9), (23.35, 23.9), (24.0, 23.7), (33.75, 23.6), (47.5, 23.0)):
        f.rohr([(c, 0.07, 7.0), (c, 0.07, m_o)], 0.05, "Rinne", 6)
    # Nordosten: Putzfront und Kopfbau
    TN = 23.4
    fen = [(50.1, 51.0, u + 0.05, o - 0.35) for u, o in ober] + [(52.0, 52.9, u + 0.05, o - 0.35) for u, o in ober] + [(54.9, 55.8, u + 0.9, o - 0.35) for u, o in ober]
    fen += [(50.1, 51.1, 10.1, 13.05), (52.2, 53.2, 10.1, 13.05), (55.0, 56.1, 10.1, 13.05)]
    eg = [(50.6, 53.5, 6.75, 8.85), (55.6, 56.7, 6.3, 8.85)]
    f.wand(47.2, 57.6, 10.05, TN, fen, G)
    f.wand(47.2, 57.6, 8.9, 10.05, [], T)
    f.wand(47.2, 57.6, boden, 8.9, eg, "SuedBacksteingrau")
    for q in fen:
        bodenfenster(f, *q, G, None, 0.16, 0)
    for q in eg:
        bodenfenster(f, *q, "SuedBacksteingrau", None, 0.2, 0)
    for h in (13.75, 17.0, 20.4):
        balkon(f, 49.6, 54.2, h, 1.3, "SuedBronze", None, hoch=1.1)
    kf = [(a, b, u, o) for a, b in ((59.6, 60.7), (62.6, 63.7)) for u, o in ((10.05, 13.15), (13.9, 16.5), (17.25, 19.85), (20.55, 23.1), (23.85, 26.3))]
    y = 0.6
    f.wand(57.6, f.l, 10.0, 27.25, kf, G, y)
    f.kasten(57.6, f.l, 9.1, 10.0, -0.1, y, T, True)
    f.feld(57.6, f.l, boden, 9.1, -1.4, "SuedBacksteingrau")
    f.feld(59.4, 60.4, 6.6, 8.9, -1.38, "GlasHaus", True)
    f.feld(62.0, 63.0, 6.6, 8.9, -1.38, "GlasHaus", True)
    f.kasten(65.2, f.l - 0.05, boden, 9.1, -0.7, y - 0.05, "SuedBacksteingrau")
    flaeche(f.g, [(-57.6, 0.0, 10.0), (-57.6, 0.0, 27.25), (-57.6, y, 27.25), (-57.6, y, 10.0)][::-1], G)
    flaeche(f.g, [(-57.6, -1.4, boden), (-57.6, -1.4, 9.1), (-57.6, 0.0, 9.1), (-57.6, 0.0, boden)], "SuedBacksteingrau")
    flaeche(f.g, [(-f.l + 0.02, 0.0, boden), (-f.l + 0.02, 0.0, 9.1), (-f.l + 0.02, -1.4, 9.1), (-f.l + 0.02, -1.4, boden)], "SuedBacksteingrau")
    flaeche(f.g, [(-f.l, y, 9.1), (-f.l, y, 27.25), (-f.l, 0.0, 27.25), (-f.l, 0.0, 9.1)][::-1], G)
    for a, b, u, o in kf:
        f.laibung(a, b, u, o, 0.16, G, y)
        f.feld(a, a + 0.62, u, o, y - 0.16, "GlasHaus", True)
        f.kasten(a, a + 0.62, u, u + 1.05, y - 0.1, y - 0.05, "SuedBronze")
        f.kasten(a + 0.62, b, u, o, y - 0.16, y - 0.03, "SuedTaupe")
        f.kasten(a - 0.05, b + 0.05, u - 0.06, u, y - 0.02, y + 0.05, "SuedBronzedunkel")
    f.g.add(box(-f.l - 0.1, -4.0, 27.2, -57.5, y + 0.15, 27.36, "SuedAnthrazit"))
    f.feld(57.6, f.l, TN, 27.25, -4.0, G, innen=True)
    flaeche(f.g, [(-57.6, -4.0, TN), (-57.6, -4.0, 27.25), (-57.6, 0.0, 27.25), (-57.6, 0.0, TN)][::-1], G)
    flaeche(f.g, [(-f.l, -4.0, TN), (-f.l, -4.0, 27.25), (-f.l, 0.0, 27.25), (-f.l, 0.0, TN)], G)
    # Dach der Ecke: Schräge an der Front, eingeschnittene Terrasse, Giebelstück mit drei Achsen
    def schraege(f, a, b, a2, b2, u, o, m, t=2.4):
        flaeche(f.g, [(-b2, -t, o), (-a2, -t, o), (-a, 0.0, u), (-b, 0.0, u)], m)
        f.kasten(a, b, u - 0.1, u + 0.02, -0.05, 0.14, "Rinne", True)
    ecke = 2.4 / math.tan(math.radians(42.25))                                                   # Gehrung an der Südecke, 84,5 Grad
    schraege(f, 0.0, 13.75, ecke, 13.75, TR, 26.9, "SuedDachstein")
    schraege(f, 19.7, 23.6, 19.7, 23.6, TR, 26.9, "SuedDachstein")
    f.kasten(13.75, 19.7, TR - 0.12, TR + 0.02, -2.4, 0.06, "SuedAnthrazit", True)
    f.wand(13.75, 19.7, TR, 26.4, [(14.0, 15.0, TR, 26.0), (17.3, 18.6, TR, 26.0)], H, -2.2)
    for a, b in ((14.0, 15.0), (17.3, 18.6)):
        f.feld(a, b, TR, 26.0, -2.3, "GlasHaus", True)
    f.kasten(13.75, 19.7, 26.4, 26.92, -2.6, -1.7, "SuedAnthrazit", True)
    for q in ([(-13.75, 0.0, TR), (-13.75, -2.4, TR), (-13.75, -2.4, 26.9)], [(-19.7, -2.4, 26.9), (-19.7, -2.4, TR), (-19.7, 0.0, TR)]):
        flaeche(f.g, q, H)
    gelaender(f, 13.8, 19.65, TR, -0.05, 0.45, 0.5, "SuedBronzedunkel")
    for a, b in ((3.4, 11.3),):
        flaeche(f.g, [(-a, 0.0, TR), (-a, 0.0, 27.0), (-a, -2.6, 27.0), (-a, -2.6, TR)], "SuedAnthrazit")
        flaeche(f.g, [(-b, 0.0, TR), (-b, 0.0, 27.0), (-b, -2.6, 27.0), (-b, -2.6, TR)][::-1], "SuedAnthrazit")
        f.g.add(box(-b - 0.08, -2.7, 26.98, -a + 0.08, 0.12, 27.1, "SuedAnthrazit"))
    flaeche(f.g, [(-23.6, 0.0, TR - 0.1), (-23.6, -2.4, TR - 0.1), (-23.6, -2.4, 26.9)], H)
    # Staffelgeschoss der Mitte
    f.kasten(23.6, 47.2, 24.3, 24.38, -0.25, 0.05, "SuedBronzedunkel", True)
    gelaender(f, 23.7, 47.1, 24.35, -0.1, 0.5, 0.45, "SuedBronze")
    f.g.add(box(-47.2, -21.2, 24.1, -23.6, 0.0, 24.25, "SuedKies", skip=("nz",)))
    for a, b, t in ((23.6, 30.6, 3.0), (30.6, 37.0, 1.9), (37.0, 44.4, 1.9), (44.4, 47.2, 3.0)):
        w = [(a + 1.0, a + 2.0, TR, 26.6), (a + 3.2, min(a + 5.6, b - 0.4), TR, 26.6)] if b - a > 4 else []
        f.wand(a, b, 24.2, 27.4, w, D, -t)
        for q in w:
            f.feld(*q, -t - 0.12, "GlasHaus", True)
            f.laibung(*q, 0.12, D, -t)
        f.g.add(box(-b - 0.05, -19.5, 27.4, -a + 0.05, -t + 0.08, 27.52, "SuedAnthrazit", mats={"pz": "SuedKies"}))
    f.kasten(23.6, 47.2, 24.2, 27.4, -19.45, -3.2, D, True)
    for a, t0, t1, r in ((30.6, 1.9, 3.0, False), (44.4, 1.9, 3.0, True)):
        q = [(-a, -t1, 24.2), (-a, -t1, 27.4), (-a, -t0, 27.4), (-a, -t0, 24.2)]
        flaeche(f.g, q if r else q[::-1], D)
    # Dach im Nordosten: steile Schräge mit Terrasse und Gaube
    schraege(f, 47.2, 57.6, 47.2, 57.6, TN, 26.3, "SuedDachstein", 2.2)
    f.kasten(49.6, 53.4, TN + 0.05, TN + 1.15, -0.2, -0.12, "SuedBronze", True)
    f.kasten(49.6, 53.4, TN + 1.1, 26.35, -1.75, -0.9, "SuedLilagrau", True)
    f.feld(50.2, 52.6, TN + 1.15, 26.0, -0.88, "GlasHaus", True)
    f.kasten(54.6, 56.2, TN + 0.4, 26.4, -2.2, -0.35, "SuedAnthrazit")
    f.feld(54.95, 55.85, TN + 0.6, 26.0, -0.34, "GlasHaus", True)
    f.fertig()
    # ---- Südwestseite, s ab dem Westende (Foto zeigt nur die ersten 20 m ab der Südecke)
    f = Front(s, ort, W7, S7)
    n = f.l
    x = lambda a, b, *r: (n - b, n - a, *r)                                                      # noqa: E731
    fb = [x(3.3, 4.5, u, o) for u, o in ober] + [x(13.1, 13.9, u + 0.9, o) for u, o in ober] + [x(a, a + 1.25, u, o) for a in (14.9, 17.6) for u, o in ober + [(23.68, 26.1)]]
    fz = [x(a, a + 0.95, u, o) for a in (1.6, 3.9, 13.6, 15.2, 17.8) for u, o in ((7.15, 9.75), (10.8, 13.6))]
    log = x(6.4, 12.7, 10.6, 23.2)
    f.wand(n - 20.3, n, 13.66, TR, fb + [log], H)
    f.wand(n - 20.3, n - 14.2, TR, 27.0, fb, H)
    f.wand(n - 20.3, n, boden, 13.66, fz + [log], Z)
    for q in fb:
        bodenfenster(f, *q, H, q[0] + (q[1] - q[0]) * 0.5 if q[1] - q[0] > 1.0 else None, gitter=1.0 if q[3] - q[2] > 2 else 0)
    for q in fz:
        bodenfenster(f, *q, Z, None, 0.2)
    loggia(f, *log, 2.0, H)
    for u in (10.62, 14.1, 17.2, 20.3):
        for a, b in ((7.0, 8.6), (9.9, 11.2)):
            f.kasten(n - b, n - a, u, u + 2.35, -2.0, -1.93, "SuedBronzedunkel")
            f.feld(n - b + 0.08, n - a - 0.08, u + 0.08, u + 2.27, -1.92, "GlasHaus", True)
    for h in (14.15, 17.25, 20.35):
        balkon(f, n - 12.7, n - 6.4, h, 0.35, "SuedBalkonbraun", (n - 10.0, n - 9.1), hoch=1.3)
        f.kasten(n - 12.7, n - 6.4, h - 0.2, h, -2.0, 0.0, "Beton", True)
    f.kasten(n - 12.7, n - 6.4, 10.6, 11.75, -0.06, 0.0, "SuedBalkonbraun", True)
    schraege(f, n - 14.2, n, n - 14.2, n - ecke, TR, 26.9, "SuedDachstein")
    for a, r in ((n - 20.3, False), (n - 14.2, True)):
        q = [(-a, 0.0, TR), (-a, 0.0, 27.0), (-a, -2.6, 27.0), (-a, -2.6, TR)]
        flaeche(f.g, q[::-1] if r else q, "SuedAnthrazit")
    f.g.add(box(-(n - 14.1), -2.7, 26.98, -(n - 20.4), 0.12, 27.1, "SuedAnthrazit"))
    for c in (n - 6.2, n - 13.0, n - 20.1):
        f.rohr([(c, 0.07, 7.0), (c, 0.07, 23.9)], 0.05, "Rinne", 6)
    # Westteil. ANNAHME: Achsen und Balkone wie in der Mitte der Südostfront
    a1 = n - 20.3
    fen, tueren = [], []
    for i, (u, o) in enumerate(((10.55, 13.55), (14.4, 16.8), (17.5, 19.88), (20.6, 23.0))):
        for a in (1.6, 12.0, 21.0, 27.6):
            fen.append((a, a + 1.15, u, o))
        for a in (5.6, 16.0):
            tueren += [(a, a + 1.1, u - 0.1, o), (a + 2.0, a + 2.8, u - 0.1, o)]
    eg = [(a, a + 1.8, 7.15, 9.7) for a in (1.6, 6.0, 11.4, 16.4, 21.0, 26.0)]
    f.wand(0.0, a1, 10.65, TR, fen + tueren, C)
    f.wand(0.0, a1, boden, 10.65, eg + [q for q in fen + tueren if q[2] < 10.65], D)
    for q in fen + tueren:
        bodenfenster(f, *q, C, None, 0.16, 1.05 if q in fen else 0, fein=False)
    for q in eg:
        bodenfenster(f, *q, D, None, 0.2, 0)
    for a in (5.3, 15.7):
        for h in (10.5, 14.35, 17.45, 20.5):
            balkon(f, a, a + 4.2, h, 1.55, "SuedBalkonblau", None, 1.5)
    f.fertig()
    # ---- übrige Seiten. ANNAHME: Fenster in gleichem Abstand
    def reihe(p, q, m, m_u, trauf, pitch=3.0, breit=1.15):
        f = Front(s, ort, p, q)
        n = max(1, int((f.l - 0.8) / pitch))
        w = [(f.l * (i + 0.5) / n - breit / 2, f.l * (i + 0.5) / n + breit / 2, u, o) for i in range(n) for u, o in ((7.4, 9.6), (11.2, 13.5), (14.5, 16.8), (17.6, 19.9), (20.6, 22.9))]
        f.wand(0.0, f.l, 10.3, trauf, w, m)
        f.wand(0.0, f.l, boden, 10.3, w, m_u)
        for q2 in w:
            bodenfenster(f, *q2, m if q2[2] > 10 else m_u, None, 0.16, 0, fein=False)
        f.kasten(0.0, f.l, trauf - 0.12, trauf + 0.04, -0.3, 0.14, "Rinne", True)
        f.fertig()
    reihe(E7, (-1788.1, 594.1), G, T, TN)
    reihe((-1788.1, 594.1), (-1810.2, 596.7), G, T, TN)
    reihe((-1810.2, 596.7), J7, C, D, TN)
    reihe(J7, pu(47.2, 21.3), C, D, TN)
    reihe(pu(47.2, 21.3), K7, C, D, 24.25)
    reihe(K7, (-1852.8, 625.5), C, D, TR)
    reihe((-1852.8, 625.5), (-1866.0, 639.1), C, D, TR)
    reihe((-1866.0, 639.1), W7, C, D, TR, 9.0)
    # ---- Dächer: Blechdach auf den beiden Flügeln, Flachdach über der Ecke
    def blechdach(r, stufen, ohne=()):
        r = r if inhalt(r) > 0 else r[::-1]
        ringe = [(ring(ort, innen(r, d) if d else r, h)) for d, h in stufen]
        for stufe, (a, b) in enumerate(zip(ringe, ringe[1:])):
            for i in range(len(r)):
                j = (i + 1) % len(r)
                if stufe == 0 and ohne and r[i] in ohne and r[j] in ohne:
                    continue
                s.poly([L.V(p) for p in (a[j], a[i], b[i], b[j])], "SuedBlechdach")
        deckel(s, ort, innen(r, stufen[-1][0]), stufen[-1][1], "SuedBlechdach")
    blechdach(NORD7, ((0.0, TN + 0.02), (2.2, 26.3), (7.5, 28.6)), (pu(47.2), E7))                   # vorn liegt dort die Schräge mit Gaube
    blechdach([(-1866.0, 639.1), pw(20.3), K7, (-1852.8, 625.5)], ((0.0, TR), (2.0, 26.2), (7.6, 28.7)))
    flach = [pw(20.3, 2.4), pu(ecke, 2.4), pu(23.6, 2.4), K7]
    deckel(s, ort, flach, 26.88, "SuedKies")
    mantel(s, ort, [pw(20.3, 2.4), pu(ecke, 2.4), pu(23.6, 2.4), K7], 24.2, 26.88, H)
    for q in ((9.0, 6.0, 4.6, 3.4, 29.6, "SuedPutzhell"), (14.0, 7.5, 3.0, 2.6, 28.6, "SuedStahlmantel")):
        g = Front(s, ort, pu(q[0], q[1]), pu(q[0] + q[2], q[1]))
        g.g.add(box(-g.l, -q[3], 26.85, 0.0, 0.0, q[4], q[5], mats={"pz": "SuedBlech"}, skip=("nz",)))
        g.fertig()
    g = Front(s, ort, pu(34.0, 8.0), pu(40.0, 8.0))
    g.g.add(box(-3.5, -3.0, 27.5, 0.0, 0.0, 30.3, "SuedPutzhell", mats={"pz": "SuedBlech"}, skip=("nz",)))
    g.g.add(box(-6.0, -2.6, 27.5, -4.2, 0.0, 28.7, "SuedStahlmantel", skip=("nz",)))
    g.fertig()
    for r in (ECK7, MITTE7, NORD7, WEST7):
        mantel(s, ort, innen(r, 2.5), boden, 23.2, "SuedDunkel")
    return s


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        L.finish(name, [build(fn(), name, smooth_angle=30)], fn.__doc__.strip())


if __name__ == "__main__":
    main()
