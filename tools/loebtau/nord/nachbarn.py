"""Häuser der Burgkstraße und an Altlöbtau, die auf den Fotos ihrer Nachbarn angeschnitten sind (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Belegt sind jeweils Werkstoff, Geschosse, Fensterform und Achsabstand am sichtbaren Rand, dazu Dach, Gauben und Zwerchhäuser aus Orthophotos 2018 bis 2025 und dem DOM1.
Höhen: Kamera des Fotos aus den waagerechten Gesimsen zurückgerechnet. Was darüber hinausgeht, ist im Text des Hauses als ANNAHME genannt.
"""
import math

import numpy as np

from haus import d, e, oeffnung, prisma, rahmen, verteile


def dachknoten(h, von, bis, neu):
    """Dachknoten des Hauptteils, die zwischen von und bis Metern liegen, auf eine Höhe setzen (straßenseitige Traufe, wo das LoD2 sie falsch führt)"""
    b = h.haupt
    b["roof"] = [neu if i % 3 == 1 and von < y < bis else y for i, y in enumerate(b["roof"])]
    b["gables"] = [neu if i % 11 in (3, 6, 9) and von < y < bis else y for i, y in enumerate(b["gables"] or [])]


def fallrohre(h, s, f, xs, oben, aus=-0.10):
    if s < 2:
        R = rahmen(h, f)
        for x in xs:
            h.netze[s].rohr("Rinne", [R.p(x, oben - 0.3, aus), R.p(x, 0.0, aus)], 0.05, 6 if s == 0 else 4, enden=False)


def gelb(dy, T, rahmen_, tuer):
    """Straßenfront wie Nr. 19 (gemeinsame Gesimshöhen, dy: Unterschied der Hausfüße), gelber Klinker über Sandsteinerdgeschoss"""
    K = "KlinkerHonig"
    return dict(sockel=0.9 + dy, stein="Sandstein", rahmen=rahmen_, tuer=tuer, b=0.86, oben=T, baender=[(4.74 + dy, 0.42, 0.13), (9.46 + dy, 0.13, 0.03), (12.98 + dy, 0.13, 0.03), (15.12 + dy, T - 15.12 - dy, 0.03)], reihen=[
        dict(y=0.9 + dy, stoff="Quaderstein", br=0.85, fh=1.95, gewaende=None), dict(y=5.2 + dy, stoff=K, br=0.65, fh=1.87, dach="gerade"),
        dict(y=9.0 + dy, stoff=K, br=0.65, fh=1.78, dach="gerade"), dict(y=12.6 + dy, stoff=K, br=0.58, fh=1.72)])


def gelbes_haus(h, F1, F2, F3, xs1, xs3, A, T):
    """Drei Abschnitte, der mittlere tritt 0,4 m vor (Kataster)"""
    m = math.dist(*F2) / 2
    h.front(*F1, {**A, "achsen": [e(x) for x in xs1]})
    h.front(*F2, {**A, "achsen": [e(m, je={0: dict(art="tuer", b=1.3, bis=A["reihen"][0]["y"] + 2.8)})]})
    h.front(*F3, {**A, "achsen": [e(x) for x in xs3]})

    def oben(h, s):
        for f in (F1, F2, F3):
            h.traufgesims(s, f, T)
        fallrohre(h, s, F1, (0.12,), T)
        fallrohre(h, s, F3, (math.dist(*F3) - 0.12,), T)
    return oben


def burgk21(h):
    """Burgkstraße 21. Foto Burgkstr19-DD.jpg (2013, rechter Rand mit zwei Achsen): gelber Klinker, Sandstein im Erdgeschoss, grüne Fenster, gerade Verdachungen, Gesimse auf Höhe von Nr. 19. Schieferdach nach dem
    Orthophoto 2025, Mittelvorsprung nach dem Kataster. ANNAHME: Achsen der rechten Hälfte, Tür in der Mitte, Rückseite"""
    T = 15.85
    F = [(-2310.76, 374.99), (-2312.12, 369.12)], [(-2311.76, 369.03), (-2312.32, 366.63)], [(-2312.68, 366.71), (-2313.92, 361.41)]
    dachknoten(h, 15.7, 16.2, T)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.6, 4.85, 8.65, 12.25), zutaten=[gelbes_haus(h, *F, (1.25, 3.0, 4.75), (1.15, 2.75, 4.35), gelb(-0.35, T, "Fenstergruen", "Tuergruen"), T)])


def burgk27(h):
    """Burgkstraße 27. Foto von Nr. 29 (Commons, 2009, linker Rand mit der nördlichen Achse): Erdgeschoss Sandstein, 1. und 2. Obergeschoss roter Klinker, 3. Obergeschoss hell, breite weiße Fenster. Dunkles Satteldach
    ohne Aufbauten nach dem Orthophoto 2025. ANNAHME: fünf gleiche Achsen, Tür in der Mitte, Rückseite"""
    T, K, W = h.traufe, "KlinkerDunkel", "Werkstein"
    O = [(-2326.90, 304.97), (-2330.13, 291.29)]
    L = math.dist(*O)
    xs = [1.8 + i * (L - 3.6) / 4 for i in range(5)]
    A = dict(sockel=0.88, sockelstoff=W, stein="Sandstein", rahmen="Fensterweiss", tuer="Holztuer", b=1.38, teilung="T", oben=T, baender=[(4.20, 0.18, 0.08), (10.76, 0.10, 0.03)], reihen=[
        dict(y=0.88, stoff=W, br=0.95, fh=1.63, gw=0.20), dict(y=4.38, stoff=K, br=0.77, fh=1.69, gw=0.21), dict(y=7.7, stoff=K, br=0.75, fh=1.62, gw=0.21), dict(y=10.8, stoff="Putz39", br=1.10, fh=1.18, gw=0.06)])
    h.front(*O, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.35, bis=3.45)} if i == 2 else {}) for i, x in enumerate(xs)]})
    for a in h.fronten[-1][2]["achsen"]:          # oben schmale Fenster
        a.setdefault("je", {})[3] = dict(b=0.92, gewaende=None)

    def oben(h, s):
        h.traufgesims(s, O, T, stein=W)
        fallrohre(h, s, O, (0.12, L - 0.12), T)
        if s < 2:
            # je Achse zwei Kellerfenster mit hellem Gitter, Sohlbänke im obersten Geschoss, Kielbogen im Sturz des ersten Obergeschosses
            h.pilaster(s, *O, [(x + a, x + a + 0.47, 0.10, 0.50) for i, x in enumerate(xs) if i != 2 for a in (-0.55, 0.09)], "Gittercreme", 0.012)
            h.pilaster(s, *O, [(x - 0.52, x + 0.52, 11.82, 11.90) for x in xs], W, 0.07)
            for x in xs:
                h.netze[s].rohr("Sockelstein", [rahmen(h, O).p(x + a, 6.84 + b, -0.062) for a, b in ((-0.52, 0.02), (-0.22, 0.03), (-0.09, 0.08), (0.0, 0.17), (0.09, 0.08), (0.22, 0.03), (0.52, 0.02))], 0.020, 3, enden=False)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.9, 4.4, 7.7, 10.8), zutaten=[oben])


def burgk31(h):
    """Burgkstraße 31. Foto von Nr. 29 (Commons, 2009, rechter Rand mit der südlichen Achse) und Burgkstr33-DD.jpg (2013, nördliche Achse): Erdgeschoss glatter Sandstein, zwei Geschosse roter Klinker, Schiefermansarde mit
    steinernen Rundbogengauben über jeder Achse, dunkelrote Fenster. Fünf Gauben im Orthophoto 2025. ANNAHME: Tür in der Mitte, Rückseite"""
    T, K, W = 10.85, "KlinkerDunkel", "Werkstein"
    O = [(-2334.11, 274.91), (-2337.01, 261.28)]
    L = math.dist(*O)
    xs = [2.13 + i * (L - 4.26) / 4 for i in range(5)]
    A = dict(sockel=0.92, sockelstoff=W, stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=1.36, teilung="drei", oben=T, baender=[(3.52, 0.18, 0.07)], reihen=[
        dict(y=0.92, stoff=W, br=0.06, fh=1.83, gewaende=None), dict(y=3.7, stoff=K, br=0.77, fh=1.72, gw=0.20), dict(y=7.2, stoff=K, br=0.74, fh=1.71, gw=0.20)])
    h.front(*O, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.35, bis=3.1)} if i == 2 else {}) for i, x in enumerate(xs)]})

    def oben(h, s):
        h.traufgesims(s, O, T, stein=W)
        fallrohre(h, s, O, (0.12, L - 0.12), T)
        for x in xs:                              # Gaube mit gerundetem Kopf aus Sandstein
            bg = [(x - 0.86, 0.0), (x - 0.80, 1.35)] + [(x + 0.76 * math.cos(math.pi - i * math.pi / 6), 1.45 + 0.42 * math.sin(i * math.pi / 6)) for i in range(7)] + [(x + 0.80, 1.35), (x + 0.86, 0.0)]
            h.giebel(s, *O, bg, "Sandstein", [(x, 1.0, T + 0.35, T + 1.55)], t=-0.05, dicke=0.3, tiefe=1.7, first=(x, 1.75), rahmen="Fensterrot", kante=0.10, unter=0.0)
    return dict(traufe=T, dach="Schiefer", rueckreihen=(0.9, 3.7, 7.2, 10.3), zutaten=[oben])


def schwesterhaus(h, O, T, rahmen_, hoch, obere=False):
    """Burgkstraße 37 und 41: roter Klinker über Sandsteinerdgeschoss, an beiden Enden ein Risalit mit Zwillingsfenstern, zwei Balkonen und Zwerchhaus mit steinernem Dreiecksgiebel, dazwischen fünf Achsen mit Gauben"""
    K, L, B = "KlinkerDunkel", math.dist(*O), 3.4
    xs = verteile(B, L - B, 5)
    A = dict(sockel=1.0, stein="Sandstein", rahmen=rahmen_, tuer="Holzrot", b=0.92, oben=T, baender=[(4.02, 0.32, 0.12), (7.55, 0.12, 0.03)], reihen=[
        dict(y=1.0, stoff="Quaderstein", br=0.70, fh=1.85, gewaende=None), dict(y=4.36, stoff=K, br=0.72, fh=1.75), dict(y=7.72, stoff=K, br=0.75, fh=1.65)])
    bal = {1: dict(art="balkon", bb=2.75, bt=0.95), 2: dict(art="balkon", bb=2.75, bt=0.95, dach="gerade")}
    m = (B / 2 + 0.02, L - B / 2 - 0.02)
    gerade = {2: dict(dach="gerade"), 1: dict(dach="gerade")}
    tuer = {0: dict(art="tuer", b=1.3, bis=3.55), **gerade}
    h.front(*O, {**A, "achsen": [d(m[0], b=0.70, je=bal)] + [e(x, je=tuer if i == 2 else gerade) for i, x in enumerate(xs)] + [d(m[1], b=0.70, je=bal)]})

    def oben(h, s):
        h.traufgesims(s, O, T)
        n, R = h.netze[s], rahmen(h, O)
        for x in m:
            h.giebel(s, *O, [(x - 1.62, 0.0), (x - 1.62, 2.4), (x, 4.45), (x + 1.62, 2.4), (x + 1.62, 0.0)], K, [(x + vz * 0.42, 0.62, T + 0.28, T + 1.85) for vz in (-1, 1)], first=(x, 4.2), tiefe=5.0, rahmen=rahmen_)
            prisma(n, "Sandstein", R, [(x - 1.62, T + 2.4), (x + 1.62, T + 2.4), (x, T + 4.45)], -0.05, 0.0)
            if s < 2:
                h.pilaster(s, *O, [(x - 1.80, x + 1.80, T + 2.32, T + 2.48)], vor_=0.16)
                h.pilaster(s, *O, [(x - 0.95, x - 0.75, T + 0.2, T + 2.05), (x + 0.75, x + 0.95, T + 0.2, T + 2.05), (x - 0.11, x + 0.11, T + 0.2, T + 1.9), (x - 0.95, x + 0.95, T + 1.87, T + 2.08)], vor_=0.05)
        for x in xs:
            h.gaube(s, *O, x, T + 0.32, 0.88, 1.42, t=0.0, giebel=False, rahmen=rahmen_, tief=1.8)
            if obere:                             # zweite Reihe im oberen Dach (Orthophotos 2018 bis 2025)
                h.gaube(s, *O, x, hoch, 0.95, 0.72, t=2.75, stein="Blechgrau", stoff="Blechgrau", giebel=False, rahmen="Fensterdunkel", tief=1.5)
        fallrohre(h, s, O, (0.12, L - 0.12), T)
    return oben


def burgk37(h):
    """Burgkstraße 37. Foto BraunsdorferStr6-DD.jpg (2013, rechter Rand: südlicher Risalit und zwei Achsen): Klinker, Zwillingstüren mit Balkonen, Zwerchhaus, Sandsteingauben. Zweites Zwerchhaus und fünf Gauben nach den
    Orthophotos 2018 bis 2025. ANNAHME: Tür in der Mittelachse, Rückseite"""
    T = 11.45
    return dict(traufe=T, dach="Schiefer", rueckwand="Putz", neben=[dict(bei=(-2360.0, 205.07), achsen=0), dict(bei=(-2353.5, 203.6), achsen=0)], rueckreihen=(1.0, 4.36, 7.72, 10.8), zutaten=[schwesterhaus(h, [(-2350.28, 202.87), (-2354.40, 185.18)], T, "Fensterrot", 0.0)])


def burgk41(h):
    """Burgkstraße 41. Foto PennricherStr1-DD.jpg (2013, linker Rand: nördlicher Risalit und zwei Achsen): Klinker, Zwillingsfenster mit Balkonen, Zwerchhaus, Sandsteingauben, weiße Fenster. Zweites Zwerchhaus, fünf Gauben und
    die obere Reihe kleiner Dachaufbauten nach den Orthophotos 2018 bis 2025. ANNAHME: Tür in der Mittelachse, Rückseite"""
    T = 11.25
    return dict(traufe=T, dach="Schiefer", rueckwand="Putz", rueckreihen=(1.0, 4.36, 7.72, 10.8), zutaten=[schwesterhaus(h, [(-2358.92, 165.80), (-2362.95, 148.24)], T, "Fensterweiss", 16.45, True)])


def altloebtau20(h):
    """Altlöbtau 20. Fotos Altlöbtau22-DD.jpg (2013, rechter Rand) und 17.6.2.40-040299 vom 21.04.2022 (östlicher Risalit und Brandwand), Orthophoto 2025/26 (ganze Südfront): gelber Klinker, Erdgeschoss Sandstein, in beiden
    Seitenrisaliten je drei Loggien unter Segmentbögen, dazwischen vier Achsen, mittig ein niedriges Zwerchhaus. ANNAHME: Lage der Haustür, Fenster des Zwerchhauses, Nordseite"""
    T, K = 14.25, "KlinkerHonig"
    F1, F2, F3 = [(-2268.77, 385.12), (-2265.78, 384.28)], [(-2265.86, 384.02), (-2258.22, 381.88)], [(-2258.14, 382.14), (-2255.21, 381.31)]
    A = dict(sockel=0.8, stein="Sandstein", rahmen="Fensterweiss", tuer="Holzdunkel", b=0.95, oben=T, baender=[(3.62, 0.24, 0.10)], reihen=[
        dict(y=0.8, stoff="Quaderstein", br=0.75, fh=1.85, gewaende=None), dict(y=3.95, stoff=K, br=0.80, fh=1.85), dict(y=7.4, stoff=K, br=0.80, fh=1.85), dict(y=10.85, stoff=K, br=0.75, fh=1.75)])
    bis = {1: 2.75, 2: 2.75, 3: 2.65}
    log = {g: dict(art="loggia", b=0.80, bb=2.15, bt=0.80, bis=o, gitter="Gittercreme", brust="gefuellt") for g, o in bis.items()}
    for f in (F1, F3):
        h.front(*f, {**A, "achsen": [d(math.dist(*f) / 2, b=0.72, je=log)]})
    L2 = math.dist(*F2)
    xs = verteile(0.05, L2 - 0.05, 4)
    h.front(*F2, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.2, bis=3.2)} if i == 2 else {}) for i, x in enumerate(xs)]})

    def oben(h, s):
        for f in (F1, F2, F3):
            h.traufgesims(s, f, T, vor_=0.36)
        for f in (F1, F3):
            m = math.dist(*f) / 2
            for g, o in bis.items():
                y = A["reihen"][g]["y"]
                q = oeffnung(m, 2.15, y + 0.02, y + o, "korb")["oben"]
                c = np.array([m, y + o - 1.6])
                r = [tuple(np.asarray(p) + (np.asarray(p) - c) / np.linalg.norm(np.asarray(p) - c) * 0.24) for p in q]
                if s < 2:
                    h.feld(s, *f, (q, r), "KlinkerZiegel", 0.012)
                    h.pilaster(s, *f, [(m - 0.12, m + 0.12, y + o - 0.02, y + o + 0.30), (m - 1.33, m - 1.08, q[0][1] - 0.18, q[0][1] + 0.10), (m + 1.08, m + 1.33, q[0][1] - 0.18, q[0][1] + 0.10)], vor_=0.05)
        m = L2 / 2
        h.giebel(s, *F2, [(m - 1.35, 0.0), (m - 1.35, 0.95), (m - 0.80, 1.30), (m + 0.80, 1.30), (m + 1.35, 0.95), (m + 1.35, 0.0)], K, [(m + vz * 0.45, 0.60, T + 0.22, T + 0.88) for vz in (-1, 1)], first=(m, 1.9), tiefe=4.0, kante=0.14)
        fallrohre(h, s, F2, (0.12, L2 - 0.12), T)
    return dict(traufe=T, dach="Biberschwanz", rueckwand="Putz", giebelstoff="Putz39", neben=[dict(bei=(-2257.0, 374.2), stoff="Putz39", achsen=0)], rueckreihen=(0.8, 3.95, 7.4, 10.8), zutaten=[oben])


NACHBARN = {"HAKg": (["HAKg"], "408_5654", burgk21), "JQlI": (["JQlI"], "408_5654", burgk27), "FgPJ": (["FgPJ"], "408_5654", burgk31),
            "C71v": (["C71v"], "408_5656", burgk37), "DDLD": (["DDLD"], "408_5656", burgk41), "GT5g": (["GT5g"], "408_5654", altloebtau20)}
