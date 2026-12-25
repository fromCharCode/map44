#!/usr/bin/env python3
"""Lagepläne der beiden Annenfriedhöfe: Heckenreihen, Grabsteine, Grabbeete und Splittwege.

  python3 tools/loebtau/kirchen/friedhof.py            schreibt godot/assets/models/loebtau/kirchen/annen_{neu,alt}.json

Lage der Felder und Reihen am Luftbild GeoSN gemessen (DOP20, Reihen am Neuen Friedhof parallel zu den Hallen, 5,0 Grad), Höhe der Hecken aus DOM1.
Belegt sind Felder, Reihen, Splittwege und die einzelnen Steine im Rasen. Angenommen sind Form, Maß und Farbe jedes Steins: Sie folgen
aus einem Zufallswert der Lage, sind also bei jedem Lauf gleich. Es gibt weder Namen noch lesbare Inschriften.
Was in Mauern oder in den gebauten Einfassungen stünde, fällt weg; deren Maße liest das Skript aus alt_hof.py und annen_hof.py.
Spielkoordinaten: x = Ost, z = Süd, Meter. Braucht nur Python.
"""
import ast
import json
import math
import random
from pathlib import Path

HIER = Path(__file__).resolve().parent
ZIEL = HIER.parents[2] / "godot" / "assets" / "models" / "loebtau" / "kirchen"
W = math.radians(5.0)
U = (math.cos(W), -math.sin(W))         # längs der Reihen nach Osten
V = (math.sin(W), math.cos(W))          # quer dazu nach Süden

# Formen, siehe grabsteine.py: Anteil je Feldart
FORMEN = ["stele", "bogen", "schulter", "breit", "pult", "fels", "kreuz", "platte", "saeule", "wand", "obelisk", "holz"]
MISCHUNG = {
    "reihe": {"stele": 5, "bogen": 4, "schulter": 4, "breit": 4, "pult": 3, "fels": 3, "kreuz": .5, "saeule": 1},
    "urne": {"stele": 3, "bogen": 2, "schulter": 2, "pult": 5, "fels": 3, "platte": 4, "saeule": 1.5},
    "familie": {"breit": 6, "wand": 3, "stele": 3, "schulter": 2, "fels": 1, "obelisk": .4},
    "rasen": {"platte": 4, "pult": 4, "stele": 2, "bogen": 2, "schulter": 2, "fels": 2, "kreuz": .7, "breit": 1},
}
# Breite, Höhe, Dicke: kleinster und größter Wert in Metern
MASS = {"stele": ((.42, .60), (.85, 1.35), (.14, .20)), "bogen": ((.48, .70), (.75, 1.15), (.14, .20)), "schulter": ((.50, .75), (.75, 1.15), (.14, .20)),
        "breit": ((.95, 1.55), (.75, 1.05), (.16, .22)), "pult": ((.38, .55), (.22, .38), (.30, .42)), "fels": ((.45, .85), (.55, 1.05), (.25, .40)),
        "kreuz": ((.50, .70), (.95, 1.45), (.12, .16)), "platte": ((.38, .55), (.05, .09), (.38, .50)), "saeule": ((.24, .34), (.80, 1.25), (.24, .34)),
        "wand": ((1.9, 3.0), (1.5, 2.2), (.28, .42)), "obelisk": ((.50, .70), (1.8, 2.7), (.50, .70)), "holz": ((.55, .60), (1.0, 1.2), (.06, .07))}
# Gestein: 0 schwarzer Granit, 1 grauer Granit, 2 rötlicher Granit, 3 Sandstein, 4 heller Marmor, 5 Holz
STEIN = {"alt": (3, 3, 3, 0, 1, 4), "neu": (0, 0, 1, 1, 2, 3, 3)}


def ort(p, u, v):
    return p[0] + u * U[0] + v * V[0], p[1] + u * U[1] + v * V[1]


class Plan:
    def __init__(self):
        self.steine, self.beete, self.hecken, self.splitt, self.felder = [], [], [], [], []

    def stein(self, x, z, blick, feld, alter="neu"):
        """blick: Richtung der Schauseite in Grad, 0 = Süden, 90 = Osten"""
        r = random.Random(int(round(x * 20)) * 100003 + int(round(z * 20)))
        m = MISCHUNG[feld]
        f = r.choices(list(m), m.values())[0]
        b, h, d = (r.uniform(*q) for q in MASS[f])
        s = 5 if f == "holz" else r.choice(STEIN[alter])
        # Setzung: Die Steine stehen nie ganz gerade, alte stärker geneigt
        k = 2.6 if alter == "alt" else 1.0
        self.steine.append([round(x, 2), round(z, 2), round(blick + r.gauss(0, 1.6), 1), FORMEN.index(f), round(b, 2), round(h, 2), round(d, 2), s,
                            round(r.gauss(0, .9 * k), 1), round(r.gauss(0, .7 * k), 1), round(r.random(), 2)])
        return f, b, d

    def beet(self, x, z, blick, breit, lang, art):
        self.beete.append([round(x, 2), round(z, 2), round(blick, 1), round(breit, 2), round(lang, 2), art])

    def hecke(self, a, b, hoch, breit):
        self.hecken.append([round(q, 2) for q in (*a, *b, hoch, breit)])

    def reihe(self, mitte, u0, u1, teil, feld, tiefe, hecke=None, leer=.08, alter="neu"):
        """Reihe von Gräbern, Schauseite nach Süden: Hecke hinten, davor Stein, davor das Beet"""
        if hecke:
            self.hecke(ort(mitte, u0, 0), ort(mitte, u1, 0), *hecke)
        n = int((u1 - u0 - .5) / teil)
        for i in range(n):
            u = u0 + (u1 - u0 - n * teil) / 2 + (i + .5) * teil
            x, z = ort(mitte, u, .55 if hecke else 0)
            r = random.Random(int(x * 50) * 7919 + int(z * 50))
            if r.random() < leer:
                continue                     # aufgelassene Stelle
            x += r.gauss(0, .04)
            z += r.gauss(0, .04)
            f, b, d = self.stein(x, z, W * 57.2958, feld, alter)
            if f != "platte":
                bx, bz = x + V[0] * (tiefe / 2 + d / 2), z + V[1] * (tiefe / 2 + d / 2)
                self.beet(bx, bz, 5.0, min(teil - .22, max(b, .6) + r.uniform(0, .25)), tiefe * r.uniform(.9, 1.0), r.choice((0, 0, 1, 1, 2, 3)))


def abstand(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def innen(R, x, z):
    r = False
    for a, b in zip(R, R[1:] + R[:1]):
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            r = not r
    return r


def neu(d):
    p = Plan()
    feld = lambda *q: p.felder.append([(x, z) for x, z in q])
    # Urnenreihen hinter Hecken westlich der Mittelachse, je Reihe die gemessene Lage der Hecke in der Feldmitte
    for z in (964.0, 968.4, 972.1, 975.8, 979.5, 983.5, 987.5, 991.4, 994.9, 998.2, 1002.2, 1005.9):
        p.reihe((-2493.5 + (z - 985) * .087, z), -8.3, 8.0, 1.0, "urne", 1.0, (1.0, .55))
    for z in (962.4, 966.5, 970.0, 974.0, 977.7, 981.6, 985.5, 989.7, 992.8, 996.3, 1000.5, 1004.2, 1008.3):
        p.reihe((-2472.0 + (z - 985) * .087, z), -8.2, 8.2, 1.0, "urne", 1.0, (1.0, .55))
    for i, z in enumerate((1012.0, 1015.8, 1020.0, 1024.1, 1028.2, 1032.0, 1036.4, 1040.5)):
        links = -2495.0 + i * 3.6                            # der Hufeisenweg schneidet das Feld im Westen schräg ab
        p.reihe(((links - 2462.5) / 2, z), -(-2462.5 - links) / 2, (-2462.5 - links) / 2, 1.0, "urne", 1.0, (1.0, .55))
    feld((-2503, 960), (-2463, 957), (-2459, 1046), (-2468, 1047), (-2498, 1012))
    # Familiengräber westlich des Fahrwegs: je zwei Reihen Rücken an Rücken, dazwischen Hecke, davor rote Splittwege alle 7,4 m
    for i in range(18):
        z = 868.4 + i * 7.4
        c = (-2523.9 + (z - 942) * .109, z)       # gemessen am Rand des Fahrwegs
        p.splitt.append([[round(q, 2) for q in ort(c, *k)] for k in ((-4.6, -.65), (5.2, -.65), (5.2, .65), (-4.6, .65))])
        m = ort(c, 0, 3.7)
        p.hecke(ort(m, -4.4, 0), ort(m, 4.4, 0), 1.0, .5)
        for u in (-3.0, 0.0, 3.0):
            for s in (-1, 1):
                x, z1 = ort(m, u, s * .6)
                if random.Random(int(x * 9) * 31 + int(z1 * 9)).random() < .16:
                    continue
                p.stein(x, z1, 5.0 + (0 if s > 0 else 180), "familie", "neu")
                p.beet(*ort(m, u, s * 1.75), 5.0, 2.5, 1.9, 1 + (i + int(u)) % 3)
    feld((-2540, 862), (-2524, 861), (-2511, 1003), (-2527, 1003))
    # Alte Familiengräber dahinter, Schauseite nach Osten, breite Wände
    for i in range(27):
        z = 870.0 + i * 6.4
        x = -2538.4 + (z - 942) * .087
        r = random.Random(i * 77 + 5)
        if r.random() < .22:
            continue
        p.stein(x, z, 95.0, "familie", "alt")
        p.beet(x + 1.45, z - .13, 95.0, 3.2, 2.2, r.choice((2, 2, 3)))
    # Osthälfte: Familiengräber mit Splittwegen, darunter das schräge Feld und die Heckenreihen
    for z in (979.1, 990.2, 996.7, 1005.5, 1014.2):
        p.reihe((-2373.4 + (z - 995) * .087, z), -5.0, 5.0, 1.55, "familie", 1.6, (.9, .5))
    for z in (983.6, 995.0, 1001.6, 1010.8, 1018.0):
        c = (-2373.4 + (z - 995) * .087, z)
        p.splitt.append([[round(q, 2) for q in ort(c, *k)] for k in ((-5.4, -.6), (6.0, -.6), (6.0, .6), (-5.4, .6))])
    for i in range(9):                                       # Reihen quer zur Diagonale
        a, t = (-2375.6 + i * 1.75, 1022.0 + i * .2), max(3, 11 - i)
        for k in range(t):
            x, z = a[0] + k * .78 * .6, a[1] + k * .78 * 1.15 - i * .55
            if innen([(-2377.5, 1019), (-2358, 1016.5), (-2361, 1023), (-2375.5, 1037)], x, z):
                p.stein(x, z, 50.0, "urne")
                p.beet(x + .5, z + .42, 50.0, .62, .75, k % 3)
    for z in (1027.1, 1030.7, 1034.2, 1037.7, 1041.2, 1044.5):
        p.reihe((-2331.5 + (z - 1035) * .087, z), -10.2, 10.2, 1.0, "urne", 1.0, (1.0, .55))
    for k, z in enumerate((1006.0, 1008.4, 1010.8, 1013.2, 1015.6, 1018.0, 1020.6, 1023.2)):
        b = min(9.8, 2.2 + k * 1.15)
        p.reihe((-2334.5 + (z - 1015) * .087, z), -b * .55, b, .95, "urne", .9)
    for i in range(7):                                       # Spalten in Nord-Süd-Richtung am Weg
        for k in range(16 - max(0, 5 - i) * 2):
            x, z = -2352.6 + i * 1.45, 1047.2 - k * 1.15
            p.stein(x, z, 95.0, "urne")
            p.beet(x + .55, z, 95.0, .6, .7, (i + k) % 3)
    for i in range(15):                                      # Bogenreihe um das kleine Rondell
        a = math.radians(-62 + i * 9.6)
        p.stein(-2351.5 + 7.2 * math.cos(a), 962.5 + 7.2 * math.sin(a), 270 - math.degrees(a), "urne")
    feld((-2381, 974), (-2356, 972), (-2357, 1019), (-2376, 1040))
    feld((-2356, 1026), (-2345, 1003), (-2317, 1003), (-2319, 1047), (-2355, 1050))
    feld((-2362, 950), (-2341, 948), (-2341, 972), (-2362, 972))
    return p, rasen(p, d, lambda x, z, a: z > 862 and (5.0 if x > -2540 else 95.0, "rasen", "alt" if a > .45 or z > 1050 else "neu"))


def rasen(p, d, art):
    """Einzelne Steine im Rasen aus dem Luftbild, ohne Wegränder und ohne die schon belegten Felder. art(x, z, Fläche) gibt
    (Blick, Feldart, Alter) oder nichts"""
    zahl = 0
    for x, z, a in d["rasensteine"]:
        k = art(x, z, a)
        if not k or any(innen(f, x, z) for f in p.felder):
            continue
        if any(abstand((x, z), q, s) < b / 2 + 1.1 for _, b, w in d["wege"] for q, s in zip(w, w[1:])):
            continue
        if any(abs(x - s[0]) + abs(z - s[1]) < .75 for s in p.steine[-400:]):
            continue
        zahl += 1
        p.stein(x, z, *k)
    return zahl


def alt(d):
    """Alter Annenfriedhof an der Chemnitzer Straße: Die Reihen laufen parallel zur Nordostmauer, rund 50 Grad gegen Ost"""
    p = Plan()
    w = math.radians(50)
    u, v = (math.cos(w), -math.sin(w)), (math.sin(w), math.cos(w))
    # Vier dicht belegte Urnenfelder in der Nordecke, Umrisse am Luftbild abgelesen
    for f in ([(-1230, 1507.5), (-1224.5, 1514), (-1230, 1521), (-1234.5, 1516)], [(-1205, 1512.5), (-1201.5, 1516), (-1207.5, 1526.5), (-1211.5, 1523)],
              [(-1216, 1526.5), (-1211.5, 1530), (-1220, 1539), (-1224, 1536)], [(-1212, 1538.5), (-1206.5, 1542), (-1208.5, 1549), (-1219, 1543)]):
        m = (sum(q[0] for q in f) / 4, sum(q[1] for q in f) / 4)
        for i in range(-8, 9):
            for k in range(-14, 15):
                x, z = m[0] + v[0] * i * 1.5 + u[0] * k * .85, m[1] + v[1] * i * 1.5 + u[1] * k * .85
                if innen(f, x, z) and random.Random(i * 97 + k + int(m[0])).random() > .1:
                    p.stein(x, z, 50.0, "urne")
                    p.beet(x + v[0] * .5, z + v[1] * .5, 50.0, .62, .7, (i + k) % 3)
        p.felder.append(f)
    # Im Westen des Mittelwegs liegen größere, eingefasste Familiengräber
    gross = [(-1302, 1532), (-1278, 1545), (-1280, 1572), (-1302, 1590)]
    zahl = rasen(p, d, lambda x, z, a: (50.0, "familie" if innen(gross, x, z) and a > .14 else "rasen", "alt" if x < -1245 or a > .4 else "neu"))
    for s in list(p.steine):
        if innen(gross, s[0], s[1]) and FORMEN[s[3]] in ("breit", "stele", "schulter", "wand") and s[10] < .7:
            p.beet(s[0] + v[0] * 1.15, s[1] + v[1] * 1.15, 50.0, max(1.5, s[4] + .3), 1.9, int(s[10] * 9) % 3)
    return p, zahl


def festwerte(datei, *namen):
    """Konstanten eines Bauskripts, ohne es (und NumPy) zu laden"""
    werte = {}
    for n in ast.parse((HIER / datei).read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign):
            ziele = [q.id for t in n.targets for q in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(q, ast.Name)]
            if set(ziele) & set(namen):
                exec(compile(ast.Module([n], []), datei, "exec"), werte)
    return [werte[n] for n in namen]


def verbaut(name):
    """Prüfung, ob ein Punkt mit dem Halbmaß r in einer Mauer, einer Einfassung oder einem gebauten Grabmal liegt"""
    zuege, kaesten, kreise = [], [], []
    if name == "alt":
        mauern, trenn, stuetze, _, _, _, _, _, fest, felder, (a, b, _), kupfer = festwerte(
            "alt_hof.py", "MAUERN", "TRENN", "STUETZE", "MITTE", "NW1", "NW2", "ST", "NO", "FEST", "FELDER", "REIHE", "KUPFER")
        zuege = mauern + trenn + [stuetze]
        kaesten = [(f[0], f[1], f[2] / 2, f[3] / 2) for f in felder]
        kaesten.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] - a[0], b[1] - a[1]), math.dist(a, b) / 2, 2.3))
        kreise = [(k[0], 1.8) for k in kupfer] + [(f[0], 2.2) for f in fest]
    else:
        ost, west, kante, nordwest = festwerte("annen_hof.py", "OSTMAUER", "WEST", "WESTKANTE", "NORDWEST")
        zuege = [ost, kante, nordwest] + west

    def pruefe(x, z, r):
        if any(abstand((x, z), a, b) < .2 + r for L in zuege for a, b in zip(L, L[1:])) or any(math.dist((x, z), m) < k for m, k in kreise):
            return True
        for m, t, l, b in kaesten:
            c, s = t[0] / math.hypot(*t), t[1] / math.hypot(*t)
            u, v = (x - m[0]) * c + (z - m[1]) * s, (z - m[1]) * c - (x - m[0]) * s
            if abs(u) < l + .3 and abs(v) < b + .3:
                return True
        return False
    return pruefe


def main():
    d = json.load(open(HIER / "daten" / "friedhoefe.json"))
    ZIEL.mkdir(parents=True, exist_ok=True)
    for name, bau in (("neu", neu), ("alt", alt)):
        p, zahl = bau(d[name])
        fehler = [s for s in p.steine if any(abstand(s[:2], a, b) < w / 2 for _, w, L in d[name]["wege"] for a, b in zip(L, L[1:]))]
        besetzt = verbaut(name)
        weg = [s for s in p.steine if s not in fehler and besetzt(s[0], s[1], max(s[4], s[6]) / 2)]
        p.steine = [s for s in p.steine if s not in fehler and s not in weg]
        beete = len(p.beete)
        p.beete = [b for b in p.beete if not besetzt(b[0], b[1], max(b[3], b[4]) / 2)]
        aus = {"formen": FORMEN, "steine": p.steine, "beete": p.beete, "hecken": p.hecken, "splitt": p.splitt}
        (ZIEL / f"annen_{name}.json").write_text(json.dumps(aus, separators=(",", ":")))
        print(f"{name}: Steine {len(p.steine)} (davon im Rasen {zahl}), auf Wegen verworfen {len(fehler)}, in Mauern und Einfassungen {len(weg)} und {beete - len(p.beete)} Beete, Beete {len(p.beete)}, Hecken {len(p.hecken)}, Splittwege {len(p.splitt)}")


if __name__ == "__main__":
    main()
