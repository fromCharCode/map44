"""Stützmauern, die in den Kartendaten fehlen -> godot/assets/models/loebtau/sued/bau_rathauskeller.glb, bau_gartenmauer.glb, bau_hofmauer.glb,
bau_terrassenmauer.glb, bau_gartenterrasse.glb, bau_tiefhof.glb, bau_zufahrtsmauer.glb, bau_villenmauer.glb, bau_schuppenmauer.glb,
bau_rampe_mohorner.glb, bau_rampe_parkhof.glb und mauern.json

  python3 mauern.py messen <kachelordner>          Höhen beiderseits der Mauern aus dem Geländeraster -> mauern_dgm.json
  python3 mauern.py koerper <ausgabeordner>        Kollisionskörper und Geländekappen -> mauern.json, ohne Blender
  blender -b -P tools/loebtau/sued/mauern.py [-- name ...]

bau_rathauskeller: Der Bolzplatz im Rathauspark liegt 3 m tief im Keller des früheren Löbtauer Rathauses. Seine alten Wände im Westen und Norden sind auf den
Luftbildern von 2018 und 2025 zu sehen (hell verputzt, stellenweise ziegelrot), ebenso die Kellerwand an der Tharandter Straße. Der Winkel im Nordosten fehlt 2018;
die Broschüre "Löbtau" der Stadt nennt Winkelbetonelemente, die im Herbst 2020 gesetzt wurden.
bau_gartenmauer: Anton-Weck-Straße 2, Mauer am Gehweg der Tharandter Straße und um die Ecke. Putz, Platte, Pfeiler und Eisenzaun nach zwei Fotos bei Wikimedia
Commons (TharandterStr12 DD, AWeckStr2 DD, nur angesehen), Pfeiler alle 7,1 m nach den Köpfen auf den Luftbildern 2015, 2018, 2021.
bau_hofmauer: Anton-Weck-Straße 1 und 3 mit Straßenmauer, Südgrenze und innerer Terrassenmauer.
bau_terrassenmauer: Rasenterrasse der Stadtvillen über der Weißeritz. bau_gartenterrasse: erhöhter Garten einer Wohnanlage über dem Gewerbehof. bau_tiefhof: Höfe
hinter der Tharandter Straße 12. bau_zufahrtsmauer: Garten über einer Hofzufahrt. bau_villenmauer: Garagenrampe und Gewerbehof hinter zwei Würfelhäusern.
bau_schuppenmauer: Parkgrundstück über einer Schuppenreihe. Bei diesen sechs sind Verlauf, Kronenbreite und Kronenfarbe auf dem Luftbild von 2018 zu sehen, die
Höhen stammen aus DOM1 und Geländeraster.
bau_rampe_mohorner, bau_rampe_parkhof: Tiefgaragenrampen an der Mohorner Straße 12 und am Parkhof bei (-2133, 650). Das Geländeraster ist dort eben. Umriss der
Seitenwände nach dem Luftbild von 2018, Tiefe 3 m aus der Schattenbreite (1,3 m gegenüber 2,2 m an der 4,9 m hohen Gartenterrasse). ANNAHME: Rolltor.
ANNAHME bei allen acht: Bauart und Farbe der senkrechten Flächen (kein Foto), Geländer fehlen, weil keine belegt sind.
Lage nach Luftbild und Höhensprung im Geländeraster, beide passen auf 0,3 m. ANNAHME: Brüche im Putz der Kellerwände, Bauart der Hofmauer (Putz wie gegenüber),
Westwand des Kellers ohne Geländer, Verlauf der Kellerwand an der Straße unter den Bäumen (nur Höhenraster).

Jeder Zug wird so durchlaufen, dass die tiefe Seite rechts liegt. Das Raster ist 1 m weit: Punkte bis 0,8 m hinter der Achse werden auf die Höhe vor der Mauer
gesenkt, ein Bodenstreifen deckt den Rest dahinter zu.
"""
import json
import math
import os
import random
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
VORN, HINTEN, STREIF, TIEF = 0.25, 0.2, 2.3, 0.8                             # Vorderseite und Rückseite ab der Achse, Hinterkante des Bodenstreifens, Absenkung hinter der Achse
# Name -> (Ursprung, Züge); ein Zug: Punkte (x, z, Krone über Null) und die Art jedes Abschnitts
ZUEGE = {
    "bau_rathauskeller": ((-1866.0, 868.0), [
        ([(-1874.9, 871.2, 11.7), (-1872.75, 867.1, 13.05), (-1868.25, 869.35, 13.35), (-1862.35, 856.95, 13.35), (-1854.3, 860.75, 12.65), (-1853.2, 858.95, 12.45), (-1844.4, 862.65, 12.2)],
         ["alt", "alt", "alt", "alt", "winkel", "winkel"]),
        ([(-1881.6, 897.5, 12.0), (-1885.1, 897.6, 12.7), (-1882.0, 875.6, 12.65)], ["alt", "alt"])]),
    "bau_gartenmauer": ((-1896.0, 972.0), [
        ([(-1909.3, 1000.7, 14.3), (-1897.4, 999.3, 14.2), (-1890.8, 997.4, 14.05), (-1883.75, 991.75, 13.75), (-1888.95, 979.2, 13.85), (-1893.9, 966.2, 14.6), (-1901.9, 945.75, 14.8), (-1905.7, 946.9, 14.9)],
         ["putz"] * 7)]),
    "bau_hofmauer": ((-1874.0, 1030.0), [
        ([(-1879.6, 1047.7, 14.25), (-1868.6, 1045.9, 14.25), (-1862.9, 1045.0, 12.5), (-1873.5, 1017.7, 12.95), (-1876.0, 1014.6, 13.15), (-1879.9, 1012.8, 13.25), (-1889.3, 1011.1, 13.45), (-1896.0, 1011.3, 13.6)],
         ["putz"] * 7),
        ([(-1868.9, 1044.6, 14.25), (-1877.9, 1022.7, 14.3), (-1884.0, 1023.4, 14.3)], ["putz"] * 2)]),
    "bau_terrassenmauer": ((-1818.0, 1020.0), [
        ([(-1807.6, 1048.5, 11.85), (-1819.0, 1018.0, 11.9), (-1828.2, 995.4, 11.9), (-1838.0, 998.8, 11.9)], ["winkel"] * 3)]),
    "bau_gartenterrasse": ((-1896.0, 1230.0), [
        ([(-1901.3, 1237.6, 15.85), (-1890.7, 1236.0, 15.9), (-1893.4, 1218.9, 15.9)], ["weiss"] * 2),
        ([(-1900.6, 1247.0, 14.5), (-1900.8, 1238.0, 15.6)], ["putz"])]),
    "bau_tiefhof": ((-1928.0, 942.0), [
        ([(-1916.0, 952.2, 16.6), (-1921.0, 952.2, 16.7), (-1921.4, 949.8, 16.7), (-1928.0, 950.2, 16.75), (-1935.5, 951.1, 16.85), (-1936.9, 932.0, 16.95)], ["putz"] * 5)]),
    "bau_zufahrtsmauer": ((-2184.0, 1806.0), [
        ([(-2182.2, 1824.0, 21.5), (-2185.6, 1818.2, 23.8), (-2185.9, 1812.6, 25.0), (-2184.2, 1811.5, 25.05), (-2181.4, 1788.5, 25.05)], ["putz", "putz", "weiss", "weiss"])]),
    "bau_villenmauer": ((-1888.0, 1290.0), [
        ([(-1866.5, 1281.8, 13.1), (-1871.0, 1282.2, 13.1), (-1881.5, 1283.2, 13.1), (-1888.7, 1284.0, 13.1), (-1888.3, 1305.0, 13.3)], ["putz"] * 4),
        ([(-1909.8, 1291.0, 13.6), (-1909.8, 1286.8, 15.1), (-1897.6, 1286.8, 14.6), (-1898.0, 1284.3, 14.0), (-1898.3, 1275.0, 14.2)], ["putz"] * 4)]),
    "bau_schuppenmauer": ((-1868.0, 1118.0), [
        ([(-1868.2, 1136.0, 14.6), (-1868.2, 1118.0, 14.25), (-1868.2, 1100.6, 13.95)], ["putz"] * 2)]),
}
ZUEGE |= {
    "bau_rampe_mohorner": ((-2165.0, 1655.0), [
        ([(-2169.5, 1667.5, 18.95), (-2168.1, 1642.7, 18.7), (-2161.6, 1642.2, 18.7), (-2162.6, 1667.0, 18.95)], ["putz", "tor", "putz"])]),
    "bau_rampe_parkhof": ((-2133.0, 648.0), [
        ([(-2132.4, 637.0, 14.45), (-2130.4, 641.0, 14.5), (-2128.9, 647.0, 14.5), (-2127.2, 654.0, 14.55), (-2126.1, 658.4, 14.6), (-2133.8, 659.5, 14.6), (-2134.4, 656.0, 14.5),
          (-2136.2, 650.0, 14.5), (-2137.6, 645.0, 14.45), (-2139.4, 640.5, 14.45), (-2140.6, 638.0, 14.4)], ["putz"] * 4 + ["tor"] + ["putz"] * 5)]),
}
# Rampen: Fahrbahnhöhe oben und unten mit dem Ort (z), Breite des Tors
RAMPEN = {"bau_rampe_mohorner": ((1667.5, 18.75), (1645.0, 15.55), 5.2), "bau_rampe_parkhof": ((637.5, 14.15), (655.0, 11.2), 6.2)}


def rampe(name, z):
    """Höhe der Fahrbahn auf der Rampe an der Stelle z"""
    (z0, h0), (z1, h1), _ = RAMPEN[name]
    return h0 + (h1 - h0) * min(max((z - z0) / (z1 - z0), 0.0), 1.0)


# Abschnitte, vor denen das Geländeraster falsch geglättet ist: (Modell, Zug, Abschnitt) -> Höhe vor der Mauer, Breite der Absenkung.
# Gartenterrasse: Der Schatten ist über dem Grünstreifen so breit wie über dem Pflaster nördlich davon, beide liegen also gleich tief.
FEST = {("bau_gartenterrasse", 0, 0): (11.0, 2.2), ("bau_gartenterrasse", 0, 1): (11.0, 3.4)}
# Breite des Bodenstreifens, wo das Raster hinter der Mauer erst nach mehr als 2 m die volle Höhe erreicht
BREITER = {"bau_zufahrtsmauer": 3.9}
# Boden hinter der Krone je Zug: die Bodentexturen des Geländes (scripts/loebtau_sued.gd, BODEN)
STREIFEN = {"bau_rathauskeller": ["SuedLaub", "SuedLaub"], "bau_gartenmauer": ["SuedRasen"], "bau_hofmauer": ["SuedWildgras", "SuedSchotter"],
            "bau_terrassenmauer": ["SuedRasen"], "bau_gartenterrasse": ["SuedRasen", "SuedLaub"], "bau_tiefhof": ["SuedRasen"], "bau_zufahrtsmauer": ["SuedRasen"],
            "bau_villenmauer": ["SuedRasen", "SuedRasen"], "bau_schuppenmauer": ["SuedLaub"],
            "bau_rampe_mohorner": ["SuedRasen"], "bau_rampe_parkhof": ["SuedWildgras"]}
# Pfeiler der Gartenmauer: Köpfe aus dem Luftbild von 2018
PFEILER = [(-1901.9, 945.75), (-1899.3, 952.9), (-1896.7, 959.5), (-1893.9, 966.2), (-1891.3, 972.8), (-1888.95, 979.2), (-1886.3, 985.4), (-1883.75, 991.75), (-1890.8, 997.4), (-1897.4, 999.3), (-1909.0, 1000.65)]


def lot(a, b):
    """Einheitsvektor a -> b und die Richtung zur tiefen Seite (rechts)"""
    d = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(*d)
    return (d[0] / n, d[1] / n), (-d[1] / n, d[0] / n), n


def versetzt(p, i, w):
    """Punkt i des Zugs um w zur tiefen Seite versetzt, an Ecken auf Gehrung"""
    n = [lot(p[k], p[k + 1])[1] for k in (i - 1, i) if 0 <= k < len(p) - 1]
    m = (sum(v[0] for v in n), sum(v[1] for v in n))
    k = w * len(n) / max(m[0] ** 2 + m[1] ** 2, 0.4)
    return (p[i][0] + m[0] * k, p[i][1] + m[1] * k)


def stationen(p, i, schritt=1.0):
    """Stellen des Abschnitts i: Anteil 0 bis 1"""
    n = max(1, round(lot(p[i], p[i + 1])[2] / schritt))
    return [k / n for k in range(n + 1)]


def messen(kacheln):
    import numpy as np
    a = np.fromfile(os.path.join(kacheln, "408_5654", "terrain.f32"), "<f4").reshape(2000, 2000)

    def h(x, z):
        u, v = x + 2999.5, z - 200.5
        i, j = int(u), int(v)
        f, g = u - i, v - j
        return float((a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g)
    aus = {}
    for name, (_, zuege) in ZUEGE.items():
        aus[name] = []
        streif = BREITER.get(name, STREIF)
        for nr, (p, _) in enumerate(zuege):
            zug = []
            for i in range(len(p) - 1):
                _, r, _ = lot(p[i], p[i + 1])
                werte = []
                for t in stationen(p, i):
                    x, z = (p[i][k] + (p[i + 1][k] - p[i][k]) * t for k in (0, 1))
                    vorn = min(h(x + r[0] * w, z + r[1] * w) for w in (1.0, 1.4, 1.8))
                    werte.append([FEST.get((name, nr, i), (round(vorn, 2),))[0], round(h(x - r[0] * streif, z - r[1] * streif), 2)])
                if name in RAMPEN:
                    zug.append([[round(rampe(name, p[i][1] + (p[i + 1][1] - p[i][1]) * t), 2), w[1]] for t, w in zip(stationen(p, i), werte)])
                    continue
                # glätten: je Seite der mittlere von drei Werten
                # an Ecken läge der Messpunkt auf der Innenseite schon hinter der Nachbarmauer: dort gilt der nächste Wert mit 2,2 m Abstand, freie Enden bleiben
                st, lang = stationen(p, i), lot(p[i], p[i + 1])[2]

                def innen(k):
                    """0: die tiefe Seite liegt an der Ecke k innen, 1: die hohe, None: freies Ende"""
                    if not 0 < k < len(p) - 1:
                        return None
                    r1, d2 = lot(p[k - 1], p[k])[1], lot(p[k], p[k + 1])[0]                      # noqa: B023
                    return 0 if r1[0] * d2[0] + r1[1] * d2[1] > 0 else 1
                neu = []
                for s in (0, 1):
                    von, bis = 2.2 if innen(i) == s else 0.0, lang - (2.2 if innen(i + 1) == s else 0.0)
                    gut = [k for k, t in enumerate(st) if von - 1e-6 <= t * lang <= bis + 1e-6] or [len(st) // 2]
                    neu.append([werte[min(gut, key=lambda q: abs(q - k))][s] for k in range(len(st))])          # noqa: B023
                werte = [list(v) for v in zip(*neu)]
                werte = [[sorted(werte[max(0, min(len(werte) - 1, k + d))][s] for d in (-1, 0, 1))[1] for s in (0, 1)] for k in range(len(werte))]
                zug.append(werte)
            for u, v in zip(zug, zug[1:]):                                     # gemeinsame Ecke: vorn der tiefere Wert, hinten der höhere
                ecke = [min(u[-1][0], v[0][0]), max(u[-1][1], v[0][1])]
                u[-1], v[0] = ecke, list(ecke)
            aus[name].append(zug)
    json.dump(aus, open(os.path.join(HIER, "mauern_dgm.json"), "w", encoding="utf-8"), separators=(",", ":"))
    for name, z in aus.items():
        print(name, [[(min(w[0] for w in s), max(w[1] for w in s)) for s in zug] for zug in z])


if len(sys.argv) > 2 and sys.argv[1] == "messen":
    messen(sys.argv[2])
    sys.exit()
DGM = json.load(open(os.path.join(HIER, "mauern_dgm.json"), encoding="utf-8"))


def abschnitte(name):
    """Je Abschnitt: Zug, Nummer, Art, Stationen als (Anteil, Krone, vorn, hinten)"""
    for (p, arten), werte in zip(ZUEGE[name][1], DGM[name]):
        for i, art in enumerate(arten):
            t = stationen(p, i)
            yield p, i, art, [(s, p[i][2] + (p[i + 1][2] - p[i][2]) * s, w[0], min(w[1], p[i][2] + (p[i + 1][2] - p[i][2]) * s - 0.05)) for s, w in zip(t, werte[i])]


def entlang(p, i, s, w):
    a, b = versetzt(p, i, w), versetzt(p, i + 1, w)
    return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)


def koerper(ordner):
    leib, kappen = {}, []
    for name, ((ox, oz), _) in ZUEGE.items():
        prismen = []

        def prisma(r, u, o):
            for d in ((r[0], r[1], r[2]), (r[0], r[2], r[3])):
                prismen.append([[round(q[0] - ox, 2), round(q[1] - oz, 2)] for q in d] + [round(u - 20.0, 2), round(o - 20.0, 2)])
        streif = BREITER.get(name, STREIF)
        for p, i, _, st in abschnitte(name):
            weit = FEST.get((name, [z[0] for z in ZUEGE[name][1]].index(p), i), (0, 1.7))[1]
            for k in range(0, len(st) - 1, 3):
                a, b = st[k], st[min(k + 3, len(st) - 1)]
                tief = min(a[2], b[2]) - 0.6
                prisma([entlang(p, i, a[0], VORN), entlang(p, i, b[0], VORN), entlang(p, i, b[0], -HINTEN), entlang(p, i, a[0], -HINTEN)], tief, (a[1] + b[1]) / 2)
                prisma([entlang(p, i, a[0], -HINTEN), entlang(p, i, b[0], -HINTEN), entlang(p, i, b[0], -streif), entlang(p, i, a[0], -streif)], tief, min(a[1] + b[1] - 0.2, a[3] + b[3] + 0.3) / 2)
            _, r, _ = lot(p[i], p[i + 1])
            if name in RAMPEN:
                continue
            for a, b in zip(st, st[1:]):
                q = [[p[i][k] + (p[i + 1][k] - p[i][k]) * s + r[k] * w for k in (0, 1)] for s, w in ((a[0], -TIEF), (b[0], -TIEF), (b[0], weit), (a[0], weit))]
                kappen.append([[round(v, 2) for v in e] for e in q] + [round(min(a[2], b[2]) + 0.02, 2)])
        if name in RAMPEN:                                                     # zeilenweise zwischen den Wänden, die Rasterpunkte liegen bei z + 0,5
            p = ZUEGE[name][1][0][0]
            rand = [versetzt(p, i, -TIEF) for i in range(len(p))]
            for z in range(math.floor(min(q[1] for q in rand)), math.ceil(max(q[1] for q in rand))):
                m = z + 0.5
                x = sorted(a[0] + (b[0] - a[0]) * (m - a[1]) / (b[1] - a[1]) for a, b in zip(rand, rand[1:] + rand[:1]) if (a[1] <= m) != (b[1] <= m))
                if len(x) == 2:
                    kappen.append([[round(v, 2) for v in q] for q in ((x[0], z), (x[1], z), (x[1], z + 1), (x[0], z + 1))] + [round(rampe(name, m), 2)])
        leib[name] = {"prismen": prismen, "waende": []}
    with open(os.path.join(ordner, "mauern.json"), "w", encoding="utf-8") as f:
        json.dump({"koerper": leib, "kappen": {"408_5654": kappen}}, f, separators=(",", ":"))
    print({k: len(v["prismen"]) for k, v in leib.items()}, "Kappen", len(kappen))


if len(sys.argv) > 2 and sys.argv[1] == "koerper":
    koerper(sys.argv[2])
    sys.exit()

sys.path.insert(0, HIER)
import knoten  # noqa: E402
from knoten import NULL, L, Front, Soup, box, build, dreiecke, flaeche, mat  # noqa: E402

bauten, MODELLE = knoten.bauten, {}
PUTZ, ZIEGEL, WINKEL, MAUER, HELL, KRONE, WEISS = "SuedKellerputz", "SuedBacksteinbraun", "SuedWinkelbeton", "SuedMauerputz", "SuedMauerhell", "SuedDeck", "SuedWeiss"


def stoffe():
    knoten.stoffe()
    mat(PUTZ, "#b3a899", 0.93)
    mat(WINKEL, "#a19f98", 0.9)
    mat(MAUER, "#8b8474", 0.94)
    mat(HELL, "#a9a394", 0.92)
    mat("SuedTor", "#6f7375", 0.55, 0.3)
    for name, farbe in (("SuedLaub", "#54452f"), ("SuedRasen", "#4b5a2a"), ("SuedWildgras", "#6d6440"), ("SuedSchotter", "#77736b")):
        mat(name, farbe, 0.97)


def eben(s, ort, punkte, m, nach):
    """Ebenes oder schwach verwundenes Viereck aus (x, z, Höhe), Vorderseite in Richtung nach (Ost, Süd, oben)"""
    v = [L.V((q[0] - ort[0], ort[1] - q[1], q[2] - NULL)) for q in punkte]
    n = (v[1] - v[0]).cross(v[2] - v[0]) + (v[2] - v[0]).cross(v[3] - v[0])
    if n.x * nach[0] - n.y * nach[1] + n.z * nach[2] < 0:
        v = v[::-1]
    s.face([s.vert(q) for q in v], m, None)


def putzflaeche(f, fuss, krone, zufall):
    """Putz 2,5 cm vor dem Ziegel über die ganze Wand, oben und am Fuß unregelmäßig ausgebrochen; fuss und krone geben die Höhe an der Stelle s"""
    n = max(4, round(f.l / 0.42))
    brueche = [(zufall.uniform(0, f.l), zufall.uniform(0.35, 1.3), zufall.uniform(0.3, 1.5)) for _ in range(max(1, round(f.l / 3.6)))]
    oben, unten = [], []
    for k in range(n + 1):
        s = f.l * k / n
        weg = max(tief * max(0.0, 1 - (abs(s - wo) / breit) ** 2) for wo, breit, tief in brueche)
        rand = 0 if k in (0, n) else zufall.uniform(-0.09, 0.09)
        oben.append((s + rand, krone(s) - 0.13 - zufall.uniform(0, 0.09) - weg))
        unten.append((s + rand * 0.8, fuss(s) + max(0.0, zufall.uniform(-0.3, 0.3))))
    r = unten + oben[::-1]
    y = 0.025
    for d in dreiecke(r):
        q = [(-s, y, h) for s, h in d]
        flaeche(f.g, q if (d[1][0] - d[0][0]) * (d[2][1] - d[0][1]) - (d[1][1] - d[0][1]) * (d[2][0] - d[0][0]) > 0 else q[::-1], PUTZ)
    for (s0, h0), (s1, h1) in zip(r, r[1:] + r[:1]):                           # Bruchkanten
        flaeche(f.g, [(-s0, y, h0), (-s0, 0.0, h0), (-s1, 0.0, h1), (-s1, y, h1)], PUTZ)


def torwand(f, fuss, oben, breit, hoch=2.4, tief=0.2):
    """Stirnwand einer Rampe mit Rolltor: Pfeiler, Sturz, Laibung und Torblatt aus waagerechten Lamellen"""
    a, b, o = (f.l - breit) / 2, (f.l + breit) / 2, fuss + hoch
    for c, d, u, v in ((0.0, a, fuss - 0.6, oben), (b, f.l, fuss - 0.6, oben), (a, b, o, oben)):
        flaeche(f.g, [(-d, 0.0, u), (-d, 0.0, v), (-c, 0.0, v), (-c, 0.0, u)], MAUER)
    flaeche(f.g, [(-a, -tief, fuss - 0.6), (-a, -tief, o), (-a, 0.0, o), (-a, 0.0, fuss - 0.6)], MAUER)
    flaeche(f.g, [(-b, 0.0, fuss - 0.6), (-b, 0.0, o), (-b, -tief, o), (-b, -tief, fuss - 0.6)], MAUER)
    flaeche(f.g, [(-b, 0.0, o), (-b, -tief, o), (-a, -tief, o), (-a, 0.0, o)], MAUER)
    n = 16
    for k in range(n):                                                         # Lamellen: jede kippt um 1,5 cm, so bleibt die Teilung im Streiflicht sichtbar
        u, v = fuss - 0.1 + (hoch + 0.1) * k / n, fuss - 0.1 + (hoch + 0.1) * (k + 1) / n
        flaeche(f.g, [(-b, -tief, u), (-b, -tief + 0.015, v), (-a, -tief + 0.015, v), (-a, -tief, u)], "SuedTor")
        flaeche(f.g, [(-b, -tief + 0.015, v), (-b, -tief, v), (-a, -tief, v), (-a, -tief + 0.015, v)], "SuedTor")


def mauerzug(name):
    s, ort, streif = Soup(), ZUEGE[name][0], BREITER.get(name, STREIF)
    zufall = random.Random(12)
    for p, i, art, st in abschnitte(name):
        boden = STREIFEN[name][[z[0] for z in ZUEGE[name][1]].index(p)]
        a, b = versetzt(p, i, VORN), versetzt(p, i + 1, VORN)
        f = Front(s, ort, a, b)
        _, rechts, _ = lot(p[i], p[i + 1])
        links = (-rechts[0], -rechts[1])
        wert = lambda x, k: next(u[k] + (v[k] - u[k]) * min(max((x / f.l - u[0]) / (v[0] - u[0]), 0.0), 1.0) for u, v in zip(st, st[1:]) if x / f.l <= v[0] + 1e-6)      # noqa: E731, B023
        kern = {"alt": ZIEGEL, "winkel": "SuedDunkel", "putz": MAUER, "weiss": WEISS, "tor": MAUER}[art]
        zurueck = -0.02 if art == "winkel" else 0.0
        dick, kante = {"alt": (0.12, 0.05), "winkel": (0.0, 0.0), "putz": (0.17, 0.03), "weiss": (0.1, 0.04), "tor": (0.17, 0.03)}[art]
        if art == "tor":
            torwand(f, st[0][2], st[0][1] - dick, RAMPEN[name][2])
        for u, v in zip(st, st[1:]) if art != "tor" else ():
            c, d = u[0] * f.l, v[0] * f.l
            flaeche(f.g, [(-d, zurueck, v[2] - 0.6), (-d, zurueck, v[1] - dick), (-c, zurueck, u[1] - dick), (-c, zurueck, u[2] - 0.6)], kern)
        if art == "alt":
            putzflaeche(f, lambda x: wert(x, 2) - 0.12, lambda x: wert(x, 1), zufall)
        elif art == "winkel":                                                  # Fertigteile von 1 m mit offener Fuge
            n = max(1, round(f.l))
            for k in range(n):
                c, d = f.l * k / n + 0.008, f.l * (k + 1) / n - 0.008
                flaeche(f.g, [(-d, 0.0, wert(d, 2) - 0.6), (-d, 0.0, wert(d, 1)), (-c, 0.0, wert(c, 1)), (-c, 0.0, wert(c, 2) - 0.6)], WINKEL)
        f.fertig()
        # Krone: beim alten Mauerwerk und den Gartenmauern eine überstehende Platte, die Winkelelemente enden glatt
        krone = {"winkel": WINKEL, "putz": HELL, "weiss": WEISS, "tor": HELL}.get(art, KRONE)
        r0, r1 = VORN + kante, -HINTEN - (0.02 if dick else -0.27)             # Winkelelemente sind oben nur 18 cm stark
        e = [[(*versetzt(p, k, w), p[k][2] - (0.0 if oben else dick)) for w in (r0, r1) for oben in (True, False)] for k in (i, i + 1)]
        eben(s, ort, [e[0][0], e[1][0], e[1][2], e[0][2]], krone, (0, 0, 1))
        if dick:
            eben(s, ort, [e[0][0], e[1][0], e[1][1], e[0][1]], krone, (*rechts, 0))
            eben(s, ort, [e[0][2], e[1][2], e[1][3], e[0][3]], krone, (*links, 0))
            ohne = [(*versetzt(p, k, VORN), p[k][2] - dick) for k in (i, i + 1)]
            eben(s, ort, [e[0][1], e[1][1], ohne[1], ohne[0]], krone, (0, 0, -1))
        hinten = r1 + (0.02 if dick else 0.0)
        streifen(s, ort, p, i, st, hinten, links, boden, krone, streif)
        for k, ende in ((i, i == 0), (i + 1, i == len(p) - 2)):                # Stirnseiten der Zugenden
            if ende:
                nach = (p[i][0] - p[i + 1][0], p[i][1] - p[i + 1][1]) if k == i else (p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
                fuss = st[0 if k == i else -1][2] - 0.6
                q = [versetzt(p, k, VORN), versetzt(p, k, hinten)]
                eben(s, ort, [(*q[0], fuss), (*q[1], fuss), (*q[1], p[k][2]), (*q[0], p[k][2])], kern if art != "winkel" else WINKEL, (*nach, 0))
                if dick:                                                       # Kopf der Abdeckplatte
                    c = e[0 if k == i else 1]
                    eben(s, ort, [c[0], c[2], c[3], c[1]], krone, (*nach, 0))
                u = st[0 if k == i else -1]
                q = [versetzt(p, k, hinten), versetzt(p, k, -streif)]
                eben(s, ort, [(*q[0], u[1] - 0.1), (*q[1], u[3] + 0.04), (*q[1], u[3] - 1.4), (*q[0], fuss)], boden, (*nach, 0))
    return s


def streifen(s, ort, p, i, st, innen, links, boden, krone, streif):
    """Bodenstreifen von der Mauer bis auf das gewachsene Gelände, mit Schürze an der Hinterkante"""
    for u, v in zip(st, st[1:]):
        q = [(*entlang(p, i, u[0], innen), u[1] - 0.1), (*entlang(p, i, v[0], innen), v[1] - 0.1), (*entlang(p, i, v[0], -streif), v[3] + 0.04), (*entlang(p, i, u[0], -streif), u[3] + 0.04)]
        eben(s, ort, q, boden, (0, 0, 1))
        eben(s, ort, [q[3], q[2], (*q[2][:2], v[3] - 1.4), (*q[3][:2], u[3] - 1.4)], boden, (*links, 0))
        # Rückseite der Mauer über dem Streifen
        eben(s, ort, [(*q[0][:2], u[1]), (*q[1][:2], v[1]), (*q[1][:2], v[1] - 0.3), (*q[0][:2], u[1] - 0.3)], krone, (*links, 0))


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


@modell
def bau_rathauskeller():
    """Alte Kellerwände des Löbtauer Rathauses um den Bolzplatz im Rathauspark, im Nordosten Winkelelemente von 2020"""
    return mauerzug("bau_rathauskeller")


@modell
def bau_gartenmauer():
    """Gartenmauer Anton-Weck-Straße 2 am Gehweg der Tharandter Straße, mit Pfeilern und Eisenzaun"""
    s, name = mauerzug("bau_gartenmauer"), "bau_gartenmauer"
    ort, zuege = ZUEGE[name]
    p = zuege[0][0]
    folge = []
    for x, z in PFEILER:
        i, t = min(((i, min(max(((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / math.dist(a[:2], b[:2]) ** 2, 0), 1)) for i, (a, b) in enumerate(zip(p, p[1:]))),
                   key=lambda q: math.dist((x, z), [p[q[0]][k] + (p[q[0] + 1][k] - p[q[0]][k]) * q[1] for k in (0, 1)]))
        u, r, _ = lot(p[i], p[i + 1])
        x, z, krone = (p[i][k] + (p[i + 1][k] - p[i][k]) * t for k in (0, 1, 2))
        folge.append((i + t, x, z, krone))
        for halb, y0, y1 in ((0.27, krone - 0.12, krone + 0.86), (0.32, krone + 0.86, krone + 0.94)):
            f = Front(s, ort, (x - u[0] * halb + r[0] * halb, z - u[1] * halb + r[1] * halb), (x + u[0] * halb + r[0] * halb, z + u[1] * halb + r[1] * halb))
            f.kasten(0, 2 * halb, y0, y1, -2 * halb, 0, HELL, hinten=True)
            if halb > 0.3:                                                     # flache Schräge auf der Deckplatte
                e = [(-2 * halb, -2 * halb), (0.0, -2 * halb), (0.0, 0.0), (-2 * halb, 0.0)]
                for (a, b), (c, d) in zip(e, e[1:] + e[:1]):
                    flaeche(f.g, [(a, b, y1), (c, d, y1), (-halb, -halb, y1 + 0.07)], HELL)
            f.fertig()
    folge.sort()
    for (_, x0, z0, h0), (_, x1, z1, h1) in zip(folge, folge[1:]):
        eisenfeld(s, ort, (x0, z0, h0), (x1, z1, h1))
    return s


def eisenfeld(s, ort, a, b, m="Gusseisen"):
    """Eisenzaun zwischen zwei Pfeilern: Stäbe mit Spitzen alle 14 cm, drei Gurte, Bögen im oberen Feld, Zwischenpfosten nach höchstens 2,5 m"""
    f = Front(s, ort, a[:2], b[:2])
    c, d = 0.27, f.l - 0.27
    hoch = lambda q, h: a[2] + (b[2] - a[2]) * q / f.l + h                      # noqa: E731
    for h in (0.07, 0.66, 0.84):
        f.rohr([(c, 0.0, hoch(c, h)), (d, 0.0, hoch(d, h))], 0.014, m, 4)
    felder = max(1, math.ceil((d - c) / 2.5))
    for k in range(1, felder):
        q = c + (d - c) * k / felder
        f.kasten(q - 0.028, q + 0.028, hoch(q, -0.02), hoch(q, 1.02), -0.028, 0.028, m, hinten=True)
    n = 2 * round((d - c) / 0.28)
    r = (d - c) / n
    for k in range(1, n):
        q = c + r * k
        if min(abs(q - c - (d - c) * j / felder) for j in range(1, felder + 1)) < 0.05:
            continue
        f.g.add(box(-q - 0.008, -0.008, hoch(q, 0.0), -q + 0.008, 0.008, hoch(q, 0.86), m, skip=("nz", "pz")))
        bauten.spitze(f.g, -q, 0.0, hoch(q, 0.86), 0.024, 0.14)
        if k % 2:                                                              # Bogen zwischen den beiden oberen Gurten, nach unten offen
            f.g.add(L.tube([(-q + r * 0.92 * math.cos(w), 0.0, hoch(q, 0.68) + 0.14 * math.sin(w)) for w in (math.pi * j / 4 for j in range(5))], 0.007, 3, m, caps=False))
    f.fertig()


@modell
def bau_hofmauer():
    """Grundstück südlich der Seitenstraße: Straßenmauer, Südgrenze und Terrassenmauer"""
    return mauerzug("bau_hofmauer")


@modell
def bau_terrassenmauer():
    """Stützmauer der Rasenterrasse vor den Stadtvillen über der Weißeritz, Tharandter Straße"""
    return mauerzug("bau_terrassenmauer")


@modell
def bau_gartenterrasse():
    """Erhöhter Garten einer Wohnanlage zwischen Tharandter und Reisewitzer Straße"""
    return mauerzug("bau_gartenterrasse")


@modell
def bau_tiefhof():
    """Stützmauern um den tiefliegenden Hof hinter der Tharandter Straße 12"""
    return mauerzug("bau_tiefhof")


@modell
def bau_zufahrtsmauer():
    """Stützmauer eines Gartens über der Hofzufahrt"""
    return mauerzug("bau_zufahrtsmauer")


@modell
def bau_villenmauer():
    """Stützmauern an der Garagenrampe und am Gewerbehof hinter zwei Würfelhäusern"""
    return mauerzug("bau_villenmauer")


@modell
def bau_rampe_mohorner():
    """Tiefgaragenrampe an der Seniorenresidenz Mohorner Straße 12"""
    return mauerzug("bau_rampe_mohorner")


@modell
def bau_rampe_parkhof():
    """Tiefgaragenrampe am Parkhof nördlich der Kesselsdorfer Straße"""
    return mauerzug("bau_rampe_parkhof")


@modell
def bau_schuppenmauer():
    """Stützmauer hinter der Schuppenreihe an der Tharandter Straße"""
    return mauerzug("bau_schuppenmauer")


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
