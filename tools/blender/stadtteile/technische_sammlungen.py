"""Technische Sammlungen Dresden (Ernemannbau, 1916 bis 1923): vier Flügel um einen Hof, Eckbau mit Rundturm, Übergang über die Junghansstraße.

    python technische_sammlungen.py <city.json der Kachel 414_5654>

Grundriss und Fensterachsen: LoD2 (© GeoSN, dl-de/by-2-0), jede Lisene steht dort im Umriss. Höhen: Oberflächenmodell DOM1 2024 (© GeoSN, dl-de/by-2-0),
denn das LoD2 setzt den Flügel an der Schandauer Straße 3,5 m und den Turm 2,6 m zu niedrig an. Teilungen und Farben an freien Fotos abgelesen
(Wikimedia Commons, 2014 bis 2022). Nicht belegt und schlicht gehalten: der Giebel an der Südostecke.
"""
import json
import os
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bau import UP, Rahmen, bogen, dreh, eck, fenster, gelaender, glasgelaender, leibung, schrift, st, umlauf, oval, wand, zwischen  # noqa: E402
from lib import Netz, eins, kasten_profil, schreibe, v  # noqa: E402
from zier import kuppel, koerper, laterne, stein  # noqa: E402
NULL = np.array([4700.0, 1000.0])
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/models/stadtteile/technische_sammlungen.glb")
GESCHOSS = 3.77
C_TURM, C_SCH, C_JUN = 23.6, 19.83, 16.06          # Oberkante der Hauptgesimse, je ein Geschoss Unterschied
UNTEN = -2.4
STREIFEN = 0.2                                           # so weit liegen die Streifen neben dem runden Kern einer Lisene zurück
# Fenster am Foto Junghansstraße 1 (29.11.2022) mit eingemessener Kamera abgelesen: Oberkanten der Reihen, Höhe 2,45 m, sie füllen die Achse zwischen den Lisenen ganz aus
REIHEN, FENSTERHOCH = (23.0, 19.06, 15.12, 11.2, 7.26, 3.35), 2.45
EINGANG = (np.array([22.5, 8.0]), np.array([19.1, 5.9]))      # Museumseingang an der Schandauer Straße: zweite und dritte Achse, bodentief offen
MITTE = np.array([15.5, 14.95])
PORTAL = np.array([8.3, 11.0])
HOF = shapely.Polygon([(12, 25), (18, 27), (46, 42), (20, 82), (-9, 65)])


def ring_lesen(city, gid, teil):
    b = next(b for b in city["buildings"] if b["id"] == "%s_%d" % (gid, teil))
    return shapely.Polygon([(p[0] - NULL[0], p[1] - NULL[1]) for p in b["rings"][0]])


def links(p):
    """Eckpunkte so herum, dass jede Kante von außen gesehen von links nach rechts läuft"""
    c = np.array(p.exterior.coords)[:-1]
    f = np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    return c if f < 0 else c[::-1]


def versatz(pfad, a):
    """Linienzug um a nach außen verschieben, an den Knicken auf Gehrung"""
    P = [np.asarray(p, float) for p in pfad]
    n = [np.array([-d[1], d[0]]) / np.hypot(*d) for d in (P[i + 1] - P[i] for i in range(len(P) - 1))]
    return [p + a * (n[0] if i == 0 else n[-1] if i == len(P) - 1 else (n[i - 1] + n[i]) / (1 + n[i - 1] @ n[i])) for i, p in enumerate(P)]


def schneide(p, d, q, e):
    t = np.linalg.solve(np.array([d, -np.asarray(e)]).T, np.asarray(q) - np.asarray(p))
    return np.asarray(p) + np.asarray(d) * t[0]


def vorziehen(E, soll=0.32):
    """Der Umriss setzt die Fensterachsen 0,64 bis 0,79 m (am Turm 0,95 m) hinter die Lisenen, auf den Fotos sind es rund 0,3 m: Wandfelder nach vorn holen"""
    E = [np.array(p) for p in E]
    k, zurueck = len(E), []
    neu = [p.copy() for p in E]
    for i in range(k):
        o, p, q, r = E[i - 1], E[i], E[(i + 1) % k], E[(i + 2) % k]
        d = (q - p) / np.hypot(*(q - p))
        a, b = p - o, r - q
        if np.hypot(*(q - p)) > 1.9 and all(0.5 < np.hypot(*x) < 1.15 and abs(x @ d) < 0.25 for x in (a, b)) and a @ b < 0:
            neu[i], neu[(i + 1) % k] = p - a * (1 - soll / np.hypot(*a)), q + b * (1 - soll / np.hypot(*b))
    # Vor die Fläche der Lisene tritt nur ihr runder Kern, die Streifen daneben liegen 0,2 m tiefer
    for i in range(k):
        j = (i + 1) % k
        a, b = neu[i - 1] - neu[i], neu[(i + 2) % k] - neu[j]
        d = neu[j] - neu[i]
        if 0.8 < np.hypot(*d) < 1.15 and all(abs(np.hypot(*x) - soll) < 0.03 and abs(x @ d) < 0.12 * np.hypot(*d) for x in (a, b)) and a @ b > 0:
            zurueck.append((i, a / np.hypot(*a) * STREIFEN, b / np.hypot(*b) * STREIFEN))
    for i, a, b in zurueck:
        neu[i], neu[(i + 1) % k] = neu[i] + a, neu[(i + 1) % k] + b
    return neu


def dreh_kartusche(n, R, x, y, t, stufe):
    """Ovales Feld über der Tür"""
    if stufe == 0:
        w = np.linspace(0, 2 * np.pi, 21)[:-1]
        P = [R.p(x + 0.36 * np.cos(a), y + 0.5 * np.sin(a), t) for a in w]
        for a, b in zip(P, P[1:] + P[:1]):
            n.stab("Steinputz", a, b, kasten_profil(0.1, 0.08), R.a, farbe=st(0.3, 0.0), enden=False)


class Bau:
    def __init__(self, stufe):
        self.n, self.s, self.z = Netz(), stufe, 0

    def sprossen(self, R, x0, x1, y0, y1, spalten, waag=(0.24, 0.48, 0.72), tiefe=0.16, mat="Putz", rahmen="Fensterweiss", loch=None, raum=0):
        """Stahlsprossenfenster in einer Öffnung, dazu die Laibung"""
        o = loch or eck(x0, x1, y0, y1)
        senk, dick = [i / spalten for i in range(1, spalten)], ()
        if waag is None:                                    # Werkfenster: breite Pfosten und Kämpfer, dazwischen feine Sprossen
            waag = (0.224, 0.41, 0.597, 0.784)
            dick = senk[1::2] + [(waag[0] if self.s == 2 else y0 + (y1 - y0) * waag[0]), (waag[3] if self.s == 2 else y0 + (y1 - y0) * waag[3])]
        self.z += 1
        licht = (self.z * 37 % 101) / 101.0
        if raum == 4:                                       # ein Werksaal reicht über mehrere Achsen: Fenster gleicher Höhe und Gegend leuchten gemeinsam
            m = R.p((x0 + x1) / 2, 0)
            licht = ((int(y0 // 3.7) * 29 + int((m[0] + 60) // 17) * 43 + int((m[2] + 20) // 19) * 61) % 101) / 101.0
        if self.s == 2:
            return fenster(self.n, R, o, -0.02, rahmen, "GlasHaus", senk, waag, br=0.08, spr=0.042, stufe=2, licht=licht, raum=raum, rb=7.0 if raum == 4 else None, dick=dick)
        leibung(self.n, mat, R, o, tiefe, st(0.4, 0.0, 0.75))
        fenster(self.n, R, o, tiefe - 0.02, rahmen, "GlasHaus", senk, [y0 + (y1 - y0) * w for w in waag], br=0.08, spr=0.042, stufe=self.s, licht=licht, raum=raum, rb=7.0 if raum == 4 else None, dick=dick)

    def feld(self, R, L, y0, y1, fen, mat, farbe=st(0.4, 0.0), laib=None, raum=0, loecher=(), waag=(0.24, 0.48, 0.72)):
        """Wandstück mit Fenstern [(x0, x1, y0, y1, Spalten)]"""
        wand(self.n, mat, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], [eck(*f[:4]) for f in fen] + list(loecher) if self.s < 2 else [], farbe)
        for a, b, c, d, k in fen:
            self.sprossen(R, a, b, c, d, k, waag=waag, mat=laib or mat, raum=raum)

    # ---- Schaufassaden mit Lisenen, Achse für Achse aus dem Umriss ----
    def fassaden(self, teile):
        u = shapely.union_all([p.buffer(0.12, join_style="mitre") for p, _ in teile]).buffer(-0.12, join_style="mitre").simplify(0.03)
        E = vorziehen(links(u))
        for i in range(len(E)):
            p, q = E[i], E[(i + 1) % len(E)]
            R, L = zwischen(p, q)
            if L < 0.05:
                continue
            m = (p + q) / 2
            teil = int(np.argmin([t.exterior.distance(shapely.Point(m)) + (0.0 if t.distance(shapely.Point(m)) < 0.3 else 5.0) for t, _ in teile]))
            c = teile[teil][1]
            if L > 12:                                      # Giebel, eigener Aufbau
                continue
            hof = HOF.buffer(2.2).contains(shapely.Point(m))
            lisene = L < 1.9
            mat = ("Hofbeton" if lisene else "Hofziegel") if hof else "Steinputz" if teil == 0 else "Fluegelputz"       # die Flügel sind auf den Fotos brauner als der Eckbau
            if lisene:
                o, e = E[i - 1], E[(i + 2) % len(E)]
                frei = all(np.cross(np.append(x, 0), np.append(y, 0))[2] < -0.02 for x, y in ((p - o, q - p), (q - p, e - q)))
                if frei and not hof and 0.45 < L and self.s < 2:
                    d = (q - p) / L                         # am Eck sitzt der Rundpfeiler neben der Fensterachse, sonst mittig
                    links_feld, rechts_feld = (abs(x @ d) < 0.25 * np.hypot(*x) for x in (p - o, e - q))
                    self.pfeiler(R, L, c, L / 2 if links_feld == rechts_feld else min(L / 2, 0.29) if links_feld else max(L / 2, L - 0.29), "Pfeilerputz" if teil == 0 else mat)
                self.feld(R, L, UNTEN, c, [], "Pfeilerputz" if not hof and teil == 0 else mat, st(0.35 if L > 0.6 else 0.45, 0.0))
                continue
            k = 1 if L < 4.8 else 2
            fen = []
            offen = min(np.hypot(*(m - x)) for x in EINGANG) < 1.2
            for j in range(k):
                a, b = L * j / k + 0.06, L * (j + 1) / k - 0.06
                for y in REIHEN:
                    if c - 0.55 > y > (8.0 if np.hypot(*(m - PORTAL)) < 1.2 else 4.0 if offen else 3.0):       # über den Eingängen erst ab dem Vordach
                        fen.append((a, b, 1.4 if y < 4.0 else y - FENSTERHOCH, y, 2 * max(2, round((b - a) / 0.68))))
            if hof:
                self.hofachse(R, L, c, fen)
            else:
                self.feld(R, L, UNTEN, c, fen, mat, st(0.45, 0.0), raum=4, loecher=[eck(0.1, L - 0.1, 1.12, 3.5)] if offen else (), waag=None)
                if offen:
                    self.eingang(R, L)
                if self.s < 2:
                    for y in sorted({f[3] for f in fen if f[3] < c - 0.8}):   # Tropfkante über den Fenstern, darüber sammelt sich der Ruß
                        self.n.quader(mat, R.p(L / 2, y + 0.09, -0.035), (L, 0.16, 0.07), R.u, UP, st(0.7, 0.0), ohne=("-z",))
                    if self.s == 0 and np.hypot(*(m - MITTE)) < 17:                    # Gitter vor den unteren Fenstern des Eckbaus
                        for a, b, y0, y1, _ in fen:
                            if y0 < 2.0:
                                k2 = int((b - a) / 0.15)
                                for g in range(k2 + 1):
                                    x = a + (b - a) * g / k2
                                    self.n.zug("Fensterweiss", [R.p(x, y0 - 0.1, -0.12), R.p(x, y1 - 0.25, -0.12), R.p(x, y1 + 0.05, -0.24)], kasten_profil(0.018, 0.018), R.u, enden=False)
                                for y in (y0 + 0.05, y1 - 0.35):
                                    self.n.stab("Fensterweiss", R.p(a - 0.05, y, -0.12), R.p(b + 0.05, y, -0.12), kasten_profil(0.02, 0.03), UP)
                    for a, b, y0, _, _ in fen:              # durchlaufende Sohlbank
                        self.n.quader(mat, R.p((a + b) / 2, y0 - 0.07, -0.03), (b - a + 0.1, 0.14, 0.1), R.u, UP, st(0.55, 0.0), ohne=("-z",))

    def eingang(self, R, L):
        """Bodentiefer Eingang zwischen zwei Lisenen, die Glastür sitzt einen Meter tief, darüber der Kasten der Markise"""
        n, o = self.n, eck(0.1, L - 0.1, 1.12, 3.5)
        t = 1.0 if self.s < 2 else -0.02
        if self.s < 2:
            leibung(n, "Steinputz", R, o, t, st(0.55, 0.0, 0.6))
        fenster(n, R, o, t - 0.02, "Eisengrau", "GlasHaus", (0.25, 0.5, 0.75), (1.12 + 2.1,), br=0.05, spr=0.05, stufe=self.s, licht=0.1, raum=4)
        n.quader("Blech", R.p(L / 2, 4.14, -0.16), (L + 0.3, 0.2, 0.32), R.u, UP, st(0.3, 0.0), ohne=("-z",))

    def pfeiler(self, R, L, c, mitte, mat):
        """Halbrund vortretender Pfeiler über alle Geschosse, unten auf einem ausgestellten Fuß"""
        n, k = self.n, 8 if self.s == 0 else 4
        w, tief = min(0.28, L * 0.4), min(0.27, L * 0.42) + (STREIFEN if abs(mitte - L / 2) < 0.01 and 0.8 < L < 1.15 else 0.0)   # am Foto rund 0,55 m breit
        a = np.linspace(0, np.pi, k + 1)
        prof = [(1.16, UNTEN), (1.16, 1.30), (1.0, 1.62), (1.0, c - 0.14)]
        P = lambda g, y, x: R.p(mitte - np.cos(x) * w * g, y, -np.sin(x) * tief * g)  # noqa: E731
        N = lambda x: eins(-R.u * np.cos(x) * tief + R.a * np.sin(x) * w)  # noqa: E731
        for (g0, y0), (g1, y1) in zip(prof[:-1], prof[1:]):
            for x, z in zip(a[:-1], a[1:]):
                n.vieleck(mat, [P(g0, y0, x), P(g0, y0, z), P(g1, y1, z), P(g1, y1, x)], [st(0.55, 0.0) if y0 < 1.5 else st(0.32, 0.0)] * 2 + [st(0.55, 0.0)] * 2, [(x * w, y0), (z * w, y0), (z * w, y1), (x * w, y1)], np.array([N(x), N(z), N(z), N(x)]))
        n.vieleck(mat, [P(1.0, c - 0.14, x) for x in a], st(0.7, 0.0), None, UP)

    def hofachse(self, R, L, c, fen):
        """Hofseite: Betonskelett mit Ziegelbrüstungen"""
        self.feld(R, L, UNTEN, c, fen, "Hofbeton", st(0.4, 0.0), raum=4, waag=None)
        for a, b, y0, _, _ in fen:
            if y0 > 2.0:
                self.n.vieleck("Hofziegel", [R.p(x, y, -0.015) for x, y in ((a, y0 - 0.95), (b, y0 - 0.95), (b, y0 - 0.12), (a, y0 - 0.12))], st(0.35, 1.0), None, R.a)

    # ---- Dachgeschosse der Flügel: Gesims, Umgang, erstes Dachgeschoss, Pultdach, Fensterband, flaches Dach zum First ----
    def dachseite(self, pfad, c, tief, hof=False):
        n = self.n
        umlauf(n, "Steinputz", pfad, [(0.0, c - 0.55), (0.14, c - 0.5), (0.2, c - 0.24), (0.5, c - 0.12), (0.5, c + 0.04)], st(0.45, 0.0), offen=True)
        umlauf(n, "Blech", pfad, [(0.5, c + 0.04), (-1.25, c + 0.08)], st(0.4, 1.0), offen=True)
        a1, a2 = versatz(pfad, -1.2), versatz(pfad, -4.1)
        for i in range(len(pfad) - 1):
            for l, y0, y1, h0, h1, br, sp in ((a1, c, c + 2.45, 0.75, 2.05, 2.5, 6), (a2, c + 3.3, c + 5.1, 0.45, 1.25, 1.9, 6)):
                R, L = zwischen(l[i], l[i + 1])
                k = max(1, int(round(L / 3.42)))
                fen = [(L * (j + 0.5) / k - br / 2, L * (j + 0.5) / k + br / 2, y0 + h0, y0 + h1, sp) for j in range(k)]
                wand(n, "PutzHell", R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], [eck(*f[:4]) for f in fen] if self.s < 2 else [], st(0.35, 0.0))
                for a, b, u, o, m in fen:
                    self.sprossen(R, a, b, u, o, m, (0.62,), 0.12, "PutzHell", raum=4)
        for p in ([(-1.0, c + 2.32), (-0.92, c + 2.45), (-4.1, c + 3.5)], [(-3.9, c + 4.98), (-3.82, c + 5.1), (-tief / 2, c + 6.85)]):
            umlauf(n, "Blech", pfad, p, st(0.45, 1.0), offen=True)
            umlauf(n, "PutzHell", pfad, [(p[0][0] - 0.25, p[0][1]), p[0]], st(0.5, 0.0, 0.6), offen=True)
        if self.s < 2:
            g = versatz(pfad, 0.36)
            g = [v(q[0], c + 0.05, q[1]) for q in g]
            if hof:
                gelaender(n, "Eisengrau", g, 1.05, 2.0, 0.16, self.s, r=0.018)
            else:                                           # Straßenseiten: Glas
                glasgelaender(n, "Eisengrau", "Gelaenderglas", g, 1.05, 1.9, self.s)

    def giebel(self, p, q, c, tief, reklame):
        """Giebel über die ganze Tiefe eines Flügels, Umriss nach den Dachstufen"""
        n = self.n
        R, L = zwischen(p, q)
        k = L / tief
        l = [(0.0, c + 0.05), (1.2, c + 0.05), (1.21, c + 2.42), (4.1, c + 3.45), (4.11, c + 5.08), (tief / 2, c + 6.8)]
        l = [(x * k, y) for x, y in l]
        oben = l + [(L - x, y) for x, y in l[-2::-1]]
        fen = [(8.6, 10.3, y, y + 1.75, 4) for y in (4.4, 8.2, 12.0, 15.8)] + ([(8.6, 10.3, 20.6, 22.35, 4), (12.1, 13.8, 2.9, 4.8, 4)] if reklame else [])
        if not reklame:
            fen = [f for f in fen if f[3] < c - 0.5]
        fen.append((L / 2 - 0.55, L / 2 + 0.55, c + 4.2, c + 5.4, 4))
        wand(n, "Giebelputz", R, [(0, UNTEN), (L, UNTEN)], oben, [eck(*f[:4]) for f in fen] if self.s < 2 else [], st(0.3, 0.0))
        for a, b, y0, y1, m in fen:
            self.sprossen(R, a, b, y0, y1, m, (0.33, 0.66), 0.14, "Giebelputz", raum=4)
        f = st(0.5, 0.0)
        for y in np.arange(c, 2.0, -GESCHOSS):             # Geschossbänder und Eckstreifen aus dunklerem Putz
            n.quader("Steinputz", R.p(L / 2, y - 0.15, -0.02), (L, 0.34, 0.08), R.u, UP, f, ohne=("-z",))
        for x in (0.28, L - 0.28):
            n.quader("Steinputz", R.p(x, (UNTEN + c) / 2, -0.02), (0.56, c - UNTEN, 0.08), R.u, UP, f, ohne=("-z", "-y"))
        for a, b in zip(oben[:-1], oben[1:]):              # Ortgang
            if abs(a[0] - b[0]) > 0.5:
                n.stab("Blech", R.p(a[0], a[1] + 0.04, -0.08), R.p(b[0], b[1] + 0.04, -0.08), kasten_profil(0.34, 0.12), UP, farbe=st(0.5, 0.0))
        if not reklame:
            return
        tuer = [y + 0.05 for y in np.arange(c, 3.0, -GESCHOSS)] + [1.05]
        for i, y in enumerate(tuer):
            n.quader("Eisengrau", R.p(1.95, y + 1.05, -0.02), (1.0, 2.1, 0.08), R.u, UP, st(), ohne=("-z",))
        if self.s < 2:
            self.fluchttreppe(R, tuer)
            for text, x0, x1, y0, y1, m, d in (("PHOTO", 10.6, 14.9, 16.75, 18.25, "Reklamebraun", 0.26), ("KINO", 11.2, 14.6, 14.2, 15.75, "Reklamebraun", 0.27)):
                schrift(n, m, R, text, x0, x1, y0, y1, -0.008, d, 0.012)
            # Firmenname und gemalter Turm darüber haben einen eigenen Werkstoff: FIRMENNAMEN in stadtteilbauten.gd blendet sie aus
            for text, x0, x1, y0, y1, d in (("ZEISS", 11.3, 14.4, 20.35, 21.35, 0.17), ("IKON", 11.7, 13.8, 19.2, 19.95, 0.13)):
                schrift(n, "Firmenname", R, text, x0, x1, y0, y1, -0.008, d, 0.012)
            for w, y0, y1 in ((1.6, 21.6, 22.5), (1.2, 22.5, 23.3), (0.8, 23.3, 24.2)):
                n.vieleck("Firmenname", [R.p(12.85 + a, b, -0.008) for a, b in ((-w / 2, y0), (w / 2, y0), (w / 2 * 0.94, y1), (-w / 2 * 0.94, y1))], (1, 0, 0.5, 1), None, R.a)
            for q in ([(10.85, 20.2), (14.85, 20.2), (14.85, 21.25), (13.9, 21.6), (11.8, 21.6), (10.85, 21.25)], [(10.85, 19.0), (14.85, 19.0), (14.85, 20.08), (10.85, 20.08)]):
                n.vieleck("Reklamehell", [R.p(12.85 + (a - 12.85) * 1.04, 20.3 + (b - 20.3) * 1.06, -0.004) for a, b in q], (1, 0, 0.5, 1), None, R.a)
                n.vieleck("Reklamebraun", [R.p(a, b, -0.008) for a, b in q], (1, 0, 0.5, 1), None, R.a)

    def fluchttreppe(self, R, tuer):
        """Stahltreppe vor dem Ostgiebel: je Geschoss zwei Läufe mit Zwischenpodest"""
        n, m = self.n, "Eisengrau"
        x0, x1, t0, t1 = 2.9, 6.9, -0.25, -1.45
        for i, y in enumerate(tuer[:-1]):
            unten, zw = tuer[i + 1], (tuer[i + 1] + y) / 2
            n.quader(m, R.p((x0 + 1.2) / 2, y - 0.05, (t0 + t1) / 2), (x0 - 1.2 + 0.1, 0.09, 1.25), R.u, UP, st())
            n.quader(m, R.p((x1 + 8.3) / 2, zw - 0.05, (t0 + t1) / 2), (1.45, 0.09, 1.25), R.u, UP, st())
            for (a, ya), (b, yb), t in (((x0, unten), (x1, zw), -0.55), ((x1, zw), (x0, y), -1.15)):
                k = 11 if self.s == 0 else 0
                for w in (-0.28, 0.28):
                    n.stab(m, R.p(a, ya - 0.05, t + w), R.p(b, yb - 0.05, t + w), kasten_profil(0.05, 0.22), UP)
                for j in range(k):
                    n.quader(m, R.p(a + (b - a) * (j + 0.5) / k, ya + (yb - ya) * (j + 0.5) / k, t), (0.27, 0.03, 0.56), R.u, UP, st())
                gelaender(n, m, [R.p(a, ya, t - 0.3), R.p(b, yb, t - 0.3)], 1.0, 1.4, 0.16, self.s, r=0.017)
            gelaender(n, m, [R.p(1.2, y, t0), R.p(1.2, y, t1), R.p(x0, y, t1)], 1.0, 1.4, 0.16, self.s, r=0.017)
            gelaender(n, m, [R.p(x1, zw, t1), R.p(8.3, zw, t1), R.p(8.3, zw, t0)], 1.0, 1.4, 0.16, self.s, r=0.017)
        for x in (x0, x1):
            for t in (t1,):
                n.stab(m, R.p(x, UNTEN, t), R.p(x, tuer[0] + 0.1, t), kasten_profil(0.16, 0.16), R.u)

    # ---- Eckbau, Staffelgeschoss und Rundturm ----
    def eckbau(self, T, staffel):
        n = self.n
        umlauf(n, "Steinputz", T, [(-0.3, C_TURM - 0.6), (0.12, C_TURM - 0.52), (0.18, C_TURM - 0.24), (0.42, C_TURM - 0.12), (0.42, C_TURM + 0.05)], st(0.45, 0.0), deckel="Blech")
        # über den Flügeln stehen die beiden Hofseiten frei: heller Putz
        for i in (0, 1):
            R, L = zwischen(T[i], T[(i + 1) % 4])
            fen = [(L - 1.7, L - 0.7, y, y + 1.9, 2) for y in (17.0, 20.6)] if i == 0 else [(0.6, 1.4, y, y + 1.7, 2) for y in (17.2, 20.8)] + [(1.9, 2.7, y, y + 1.7, 2) for y in (17.2, 20.8)]
            self.feld(R, L, 15.4, C_TURM - 0.5, fen, "PutzHell", st(0.3, 0.0))
        y1 = 27.3
        for i in range(4):
            R, L = zwischen(staffel[i], staffel[(i + 1) % 4])
            k = 5 if L > 14.5 else 4
            fen = [(L * (j + 0.5) / k - 1.0, L * (j + 0.5) / k + 1.0, C_TURM + 0.85, C_TURM + 2.75, 4) for j in range(k)] if i in (2, 3) else [(L * (j + 0.5) / 4 - 0.8, L * (j + 0.5) / 4 + 0.8, C_TURM + 0.95, C_TURM + 2.6, 4) for j in range(4)]
            self.feld(R, L, C_TURM, y1 - 0.4, fen, "PutzHell", st(0.3, 0.0))
            for j in range(k + 1):
                n.quader("PutzHell", R.p(min(max(L * j / k, 0.3), L - 0.3), (C_TURM + y1 - 0.4) / 2, -0.06), (0.6, y1 - 0.4 - C_TURM, 0.16), R.u, UP, st(0.3, 0.0), ohne=("-z", "+y", "-y"))
        umlauf(n, "PutzHell", staffel, [(0.0, y1 - 0.5), (0.2, y1 - 0.42), (0.28, y1 - 0.2), (0.6, y1 - 0.12), (0.6, y1)], st(0.4, 0.0), deckel="Blech")
        if self.s < 2:
            for l, a, y in ((T, 0.3, C_TURM + 0.05), (staffel, 0.46, y1)):
                g = versatz([l[-1]] + list(l) + [l[0], l[1]], a)[1:6]
                glasgelaender(n, "Eisengrau", "Gelaenderglas", [v(q[0], y, q[1]) for q in g], 1.05, 1.9, self.s)
        # Treppenköpfe auf der Dachterrasse
        d = eins(np.append(T[1] - T[0], 0))[:2]
        w = np.array([-d[1], d[0]])
        for m, a, b, y0, y2, y3 in (((14.0, 23.9), 1.9, 1.75, C_TURM, 29.35, 30.35), ((21.7, 18.3), 1.7, 1.35, C_TURM, 29.75, 30.75)):
            r = [np.array(m) + d * sx * a + w * sz * b for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
            for i in range(4):
                R, L = zwischen(r[i], r[(i + 1) % 4])
                self.feld(R, L, y0, y2, [(L / 2 - 0.3, L / 2 + 0.3, y2 - 1.35, y2 - 0.45, 2)], "PutzHell", st(0.3, 0.0))
                n.vieleck("Blech", [R.p(-0.2, y2 - 0.02, -0.2), R.p(L + 0.2, y2 - 0.02, -0.2), v(m[0], y3, m[1])], st(0.5, 1.0))
            umlauf(n, "PutzHell", r, [(0.0, y2 - 0.12), (0.2, y2 - 0.06), (0.2, y2 - 0.02)], st(0.4, 0.0))
        self.rundturm(y1)

    def trommel(self, r, y0, y1, zahl, reihen, b, h, bogig, lis, tiefe):
        """Zylinder als Vieleck, je Seite ein Fenster, an den Knicken Lisenen"""
        n = self.n
        w = np.arange(zahl + 1) * 2 * np.pi / zahl + np.pi / zahl
        P = [MITTE + r / np.cos(np.pi / zahl) * np.array([np.cos(a), -np.sin(a)]) for a in w]
        for p, q, a in zip(P[:-1], P[1:], w[:-1]):
            R, L = zwischen(p, q)
            loch = [oval(L / 2, b, y - h, y, n=8 if self.s == 0 else 4) if bogig else eck(L / 2 - b / 2, L / 2 + b / 2, y - h, y) for y in reihen]
            wand(n, "PutzHell", R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], loch if self.s < 2 else [], st(0.3, 0.0))
            for y, o in zip(reihen, loch):
                self.sprossen(R, L / 2 - b / 2, L / 2 + b / 2, y - h, y, 3 if b > 0.6 else 2, (0.3, 0.6) if self.s == 0 else (0.6,), tiefe, "PutzHell", loch=o)
            if self.s < 2:
                n.quader("PutzHell", v(p[0], (y0 + y1) / 2, p[1]) + v(np.cos(a), 0, -np.sin(a)) * 0.02, (lis, y1 - y0, 0.18), v(-np.sin(a), 0, -np.cos(a)), UP, st(0.35, 0.0), ohne=("+y", "-y", "-z"))

    def rundturm(self, y0):
        n, s = self.n, self.s
        seg = (48, 32, 16)[s]
        self.trommel(5.62, y0 - 0.1, 36.95, 16, (30.0, 33.2, 36.4), 0.95, 1.75, True, 0.56, 0.24)      # Halbmesser aus DOM1 und Foto
        dreh(n, "PutzHell", MITTE, [(5.62, 36.6), (5.84, 36.72), (5.94, 36.95), (5.94, 37.06)], seg, st(0.4, 0.0))
        dreh(n, "Reklamerot", MITTE, [(5.48, 37.06), (5.48, 38.2)], seg, (1, 0, 0.5, 1))          # umlaufendes Schriftband
        dreh(n, "Eisengrau", MITTE, [(5.48, 38.2), (5.38, 38.2), (5.38, 37.3)], seg, st())
        dreh(n, "Blech", MITTE, [(5.94, 37.06), (0.0, 37.3)], seg, st(0.4, 0.0))
        if s < 2:
            wort = "ERLEBNISLAND"
            for start in (-0.37, -0.37 + np.pi):                                                     # zweimal ringsum
                for i, c in enumerate(wort):
                    a = start + np.pi + (i + 0.5) * 2.57 / len(wort)
                    m = MITTE + 5.50 * np.array([np.sin(a), np.cos(a)])
                    t = np.array([np.cos(a), -np.sin(a)])
                    R, L = zwischen(m - t * 0.42, m + t * 0.42)
                    schrift(n, "Reklameweiss", R, c, 0.0, L, 37.28, 37.98, 0.0, 0.13, 0.02)
        self.trommel(2.68, 37.2, 43.55, 16, (40.35, 42.45), 0.52, 1.05, False, 0.3, 0.14)
        dreh(n, "PutzHell", MITTE, [(2.68, 43.0), (2.84, 43.12), (2.94, 43.4), (3.08, 43.56), (3.08, 43.72)], seg, st(0.45, 0.0))
        a = np.linspace(0, np.pi / 2, 9 if s == 0 else 6)
        dreh(n, "Kuppelblech", MITTE, [(3.08, 43.72), (2.72, 43.8)] + [(2.66 * np.cos(x), 43.82 + 2.63 * np.sin(x)) for x in a[:-1]] + [(0.0, 46.45)], seg, st(0.45, 0.0))
        if s == 0:
            for k in range(24):
                w = k * np.pi / 12
                n.rohr("Kuppelblech", [v(MITTE[0] + 2.68 * np.cos(x) * np.cos(w), 43.82 + 2.65 * np.sin(x), MITTE[1] + 2.68 * np.cos(x) * np.sin(w)) for x in a[:-1]], 0.028, 4, enden=False, farbe=st(0.5, 0.0))

    def portal(self, T):
        """Haupteingang an der Junghansstraße in der mittleren Achse: Vordach mit flachem Giebel, zweiflügelige Tür, Freitreppe"""
        n = self.n
        R, L = zwischen(T[3], T[0])
        x = L * 0.515
        wt = 0.24                                                              # Ebene des Wandfelds
        n.quader("Holztuer", R.p(x, 3.15, wt - 0.14), (1.5, 3.1, 0.1), R.u, UP, st(0.4, 0.0), ohne=("-z",))
        if self.s == 0:                                                        # Kassettentür mit Kämpfer und Griffen
            for a in (-0.375, 0.375):
                for y0, y1 in ((1.72, 2.25), (2.33, 3.05), (3.13, 3.6), (3.95, 4.55)):
                    stein(n, "Holztuer", R, x + a - 0.29, x + a + 0.29, y0, y1, wt - 0.19, 0.045, 0.05, st(0.5, 0.0))
            n.quader("Holztuer", R.p(x, 3.77, wt - 0.21), (1.5, 0.14, 0.08), R.u, UP, st(0.5, 0.0), ohne=("-z",))
            n.quader("Eisengrau", R.p(x + 0.07, 2.75, wt - 0.27), (0.04, 0.34, 0.05), R.u, UP, st())
        # Türrahmen mit kleinem Giebel und Rundfeld, darüber der hohe Bogen
        nische = bogen(x, 1.5, 6.15, 5.55, n=10 if self.s == 0 else 6)
        wand(n, "Steinputz", R, [(x - 1.0, 4.72), (x + 1.0, 4.72)], [(x - 1.0, 7.42), (x + 1.0, 7.42)], [nische], st(0.45, 0.0), t=wt - 0.32)
        leibung(n, "Steinputz", R, nische, 0.2, st(0.5, 0.0, 0.7), t=wt - 0.32)
        fenster(n, R, nische, wt - 0.13, "Fensterweiss", "GlasHaus", (1 / 3, 2 / 3), (6.15,), br=0.05, spr=0.04, stufe=self.s, licht=0.05, raum=4)
        for s in (-1, 1):
            n.quader("Steinputz", R.p(x + s * 0.86, 3.2, wt - 0.2), (0.24, 3.1, 0.24), R.u, UP, st(0.35, 0.0), ohne=("-z", "-y"))
        n.quader("Steinputz", R.p(x, 4.82, wt - 0.26), (2.1, 0.2, 0.36), R.u, UP, st(0.5, 0.0), ohne=("-z",))
        g = [(x - 1.05, 4.92), (x + 1.05, 4.92), (x, 5.5)]
        n.vieleck("Steinputz", [R.p(a, b, wt - 0.34) for a, b in g], st(0.4, 0.0), None, R.a)
        for a, b in ((g[0], g[2]), (g[2], g[1])):
            n.stab("Steinputz", R.p(*a, wt - 0.3), R.p(*b, wt - 0.3), kasten_profil(0.36, 0.12), UP, farbe=st(0.55, 0.0))
        if self.s == 0:
            kuppel(n, "Pfeilerputz", R, x, 5.13, wt - 0.34, 0.2, 0.08, st(0.3, 0.0), 14)
            kuppel(n, "Steinputz", R, x, 5.13, wt - 0.41, 0.11, 0.05, st(0.5, 0.0), 10)
        for s in (-1, 1):
            n.quader("Pfeilerputz", R.p(x + s * 1.22, 4.3, wt - 0.32), (0.5, 6.0, 0.64), R.u, UP, st(0.35, 0.0))
            Q = Rahmen(R.p(x + s * 1.22, 0, wt - 0.64), R.a)                   # geschwungene Konsole, x zählt von der Wand weg
            w = np.linspace(0, np.pi / 2, 10 if self.s == 0 else 4)
            koerper(n, "Pfeilerputz", Q, shapely.Polygon([(-0.05, 7.42), (1.08, 7.42), (1.08, 7.2)] + [(1.06 - 1.0 * np.sin(a), 7.18 - 1.9 * (1 - np.cos(a))) for a in w] + [(0.06, 5.0), (-0.05, 5.0)]), -0.2, 0.2, st(0.4, 0.0))
            if self.s == 0:
                laterne(n, R, x + s * 1.22, 3.55, wt - 0.64, 0, "Eisengrau", weit=0.2, g=0.8)
        t0, t1, y = -1.55, wt, 7.42
        f = [(x - 2.1, y), (x + 2.1, y), (x + 2.1, y + 0.24), (x, y + 0.98), (x - 2.1, y + 0.24)]
        n.vieleck("Steinputz", [R.p(a, b, t0) for a, b in f], st(0.45, 0.0), None, R.a)
        for (a, ya), (b, yb), m in ((f[4], f[3], "Blech"), (f[3], f[2], "Blech"), (f[0], f[1], "Steinputz"), (f[1], f[2], "Steinputz"), (f[4], f[0], "Steinputz")):
            q = [R.p(a, ya, t0), R.p(b, yb, t0), R.p(b, yb, t1), R.p(a, ya, t1)]
            n.vieleck(m, q if m == "Blech" else q[::-1], st(0.5, 0.0))
        for a, b in ((f[4], f[3]), (f[3], f[2])):                              # Sima am flachen Giebel
            n.stab("Steinputz", R.p(*a, t0 - 0.04), R.p(*b, t0 - 0.04), kasten_profil(0.2, 0.14), UP, farbe=st(0.6, 0.0))
        for i in range(4):
            n.quader("Stufe", R.p(x, 1.52 - i * 0.16, -0.25 - i * 0.17), (3.2 + i * 0.34, 0.16, 1.5 + i * 0.34), R.u, UP, st(0.4, 0.0), ohne=("-y",))

    # ---- Übergang über die Junghansstraße ----
    def uebergang(self):
        n = self.n
        P, Q, B = np.array([3.3, 21.2]), np.array([-20.7, 4.75]), 3.0          # Achse vom Museum zum Haus gegenüber
        d = (Q - P) / np.hypot(*(Q - P))
        w = np.array([-d[1], d[0]])
        L = float(np.hypot(*(Q - P)))
        a, b = P + w * B / 2, P - w * B / 2
        for p, q in ((a, a + d * L), (b + d * L, b)):
            R, l = zwischen(p, q)
            k = 8
            fen = [(l * (j + 0.5) / k - 1.25, l * (j + 0.5) / k + 1.25, 8.75, 10.45, 6) for j in range(k)]
            # Unterkante: seitlich gerade, über der Fahrbahn ein flacher Bogen, der tief an den Rahmenstielen ansetzt
            w = np.linspace(0, np.pi / 2, 9 if self.s == 0 else 5 if self.s == 1 else 3)
            bg = [(4.601 + 5.4 * (1 - np.cos(e)), 4.7 + 2.45 * np.sin(e)) for e in w]
            u = [(0, 6.3), (4.6, 6.3)] + bg + [(l - x, y) for x, y in bg[::-1]] + [(l - 4.6, 6.3), (l, 6.3)]
            wand(n, "Brueckenputz", R, u, [(0, 11.3), (l, 11.3)], [eck(*f[:4]) for f in fen] if self.s < 2 else [], lambda x, y: st(0.75 if y < 8 or y > 10.4 else 0.45, 0.0))
            n.vieleck("PutzHell", [R.p(x, y, -0.02) for x, y in ((0, 10.72), (l, 10.72), (l, 11.3), (0, 11.3))], st(0.55, 0.0), None, R.a)
            if self.s == 0:                                                    # Lüftungsschlitze, Schneefang, Fallrohr
                for f in fen:
                    n.vieleck("Schildschwarz", [R.p(x, y, -0.03) for x, y in ((f[0] + 0.6, 10.95), (f[1] - 0.6, 10.95), (f[1] - 0.6, 11.05), (f[0] + 0.6, 11.05))], st(), None, R.a)
                gelaender(n, "Rinne", [R.p(0.1, 11.33, -0.2), R.p(l - 0.1, 11.33, -0.2)], 0.22, 1.2, 0, 0, r=0.012)
                n.rohr("Rinne", [R.p(l - 0.3, 11.2, -0.1), R.p(l - 0.3, 6.4, -0.1)], 0.05, 6, enden=False)
            for x0, x1, y0, y1, m in fen:
                self.sprossen(R, x0, x1, y0, y1, m, (0.62,), 0.14, "Brueckenputz")
            n.vieleck("Ziegeldach", [R.p(-0.0, 11.25, -0.35), R.p(l, 11.25, -0.35), R.p(l, 12.35, B / 2), R.p(0, 12.35, B / 2)], st(0.4, 1.0))
            n.rohr("Rinne", [R.p(0, 11.24, -0.38), R.p(l, 11.24, -0.38)], 0.07, 6 if self.s == 0 else 4, enden=False)
            n.vieleck("Beton", [R.p(0, 11.25, 0), R.p(l, 11.25, 0), R.p(l, 11.25, -0.35), R.p(0, 11.25, -0.35)], st(0.6, 0.0, 0.6))
            for (xa, ya), (xb, yb) in zip(u[:-1], u[1:]):
                if p is a:
                    n.vieleck("Brueckenputz", [R.p(xb, yb, 0), R.p(xa, ya, 0), R.p(xa, ya, B), R.p(xb, yb, B)], st(0.6, 0.0, 0.55))
        for x in (4.2, L - 4.2):                                               # Rahmenstiele an den Gehwegkanten
            m = P + d * x
            n.quader("Brueckenputz", v(m[0], (UNTEN + 6.35) / 2, m[1]), (0.8, 6.35 - UNTEN, B), v(d[0], 0, d[1]), UP, st(0.55, 0.0), ohne=("-y", "+y"))


def kollision(T, staffel, ringe, giebel):
    n = Netz()
    f = (1, 1, 1, 1)

    def saeule(r, y0, y1):
        r = [np.asarray(p, float) for p in r]
        for i in range(len(r)):
            p, q = r[i], r[(i + 1) % len(r)]
            n.vieleck("Kollision", [v(p[0], y0, p[1]), v(q[0], y0, q[1]), v(q[0], y1, q[1]), v(p[0], y1, p[1])], f)
        n.vieleck("Kollision", [v(p[0], y1, p[1]) for p in r], f, None, UP)
        n.vieleck("Kollision", [v(p[0], y0, p[1]) for p in r[::-1]], f, None, -UP)
    saeule(T, UNTEN, C_TURM)
    saeule(staffel, C_TURM, 27.3)
    a = np.arange(12) * np.pi / 6
    for r, y0, y1 in ((5.8, 27.3, 38.0), (2.8, 38.0, 45.5)):
        saeule([MITTE + r * np.array([np.cos(x), -np.sin(x)]) for x in a], y0, y1)
    for r, c in ringe:
        saeule(r, UNTEN, c + 2.5)
    P, Q = np.array([3.3, 21.2]), np.array([-20.7, 4.75])
    d = (Q - P) / np.hypot(*(Q - P))
    w = np.array([-d[1], d[0]]) * 1.5
    L = float(np.hypot(*(Q - P)))
    saeule([P + w, P + w + d * L, P - w + d * L, P - w], 6.3, 12.0)
    for x in (4.2, L - 4.2):
        m = P + d * x
        saeule([m + w - d * 0.4, m + w + d * 0.4, m - w + d * 0.4, m - w - d * 0.4], UNTEN, 6.3)
    return n


def main():
    city = json.load(open(sys.argv[1], encoding="utf-8"))
    r = lambda g, t: ring_lesen(city, "DESNATPU1000" + g, t)  # noqa: E731
    luecke = next(b for b in city["buildings"] if b["gid"] == "DESNATP1aL000037")
    luecke = shapely.Polygon([(p[0] - NULL[0], p[1] - NULL[1]) for p in luecke["rings"][0]])
    turm, sch = r("CNKc", 0), r("CNKc", 1)
    jun = shapely.union_all([p.buffer(0.35, join_style="mitre") for p in (r("Boys", 0), luecke, r("FeOq", 3), r("FeOq", 0))]).buffer(-0.35, join_style="mitre")
    # Umrisslinien über die Lisenen hinweg, im Umlaufsinn von außen gesehen links nach rechts
    T = [np.array(p) for p in ((3.42, 19.38), (17.4, 28.82), (27.95, 10.95), (13.5, 2.05))]
    staffel = links(r("CNKc", 3))
    k = int(np.argmin(np.hypot(*(staffel - T[0]).T)))
    staffel = [staffel[(k + i) % 4] for i in range(4)]
    A = (np.array([-22.1, 57.9]), np.array([3.6, 19.5]))                      # Junghansstraße, Vorderkante der Lisenen
    S = (np.array([-27.1, 73.4]), np.array([10.0, 94.5]))                     # Südfront
    HJ = (np.array([2.8, 50.7]), np.array([15.8, 31.3]))                      # Hofseite Junghansflügel
    HS = (np.array([18.2, 79.7]), np.array([-1.6, 68.4]))                     # Hofseite Südflügel
    aussen = [A[1], schneide(A[0], A[1] - A[0], S[0], S[1] - S[0]), S[1] + 0.02]
    hofe = schneide(HJ[0], HJ[1] - HJ[0], HS[0], HS[1] - HS[0])
    innen = [np.array([18.35, 80.05]), hofe, HJ[1] + (HJ[1] - HJ[0]) * 0.16]
    tief = lambda l, p: abs(np.cross(np.append(eins(np.append(l[1] - l[0], 0))[:2], 0), np.append(p - l[0], 0))[2])  # noqa: E731
    tj = tief(A, HJ[0])
    ts = tief(S, HS[0])
    ST = (np.array([52.8, 26.0]), np.array([28.0, 11.35]))                    # Schandauer Straße
    SH = (np.array([19.2, 25.9]), np.array([44.5, 40.75]))
    tw = tief(ST, SH[0])
    print("Tiefen", round(tj, 2), round(ts, 2), round(tw, 2), "Ecke außen", aussen[1].round(1), "Ecke innen", hofe.round(1))
    knoten = {}
    for stufe, name in enumerate(("nah", "mittel", "fern")):
        b = Bau(stufe)
        b.fassaden([(turm, C_TURM), (sch, C_SCH), (jun, C_JUN)])
        b.dachseite(aussen, C_JUN, (tj + ts) / 2)
        b.dachseite(innen, C_JUN, (tj + ts) / 2, hof=True)
        b.dachseite(list(ST), C_SCH, tw)
        b.dachseite(list(SH), C_SCH, tw, hof=True)
        b.giebel(SH[1], ST[0], C_SCH, tw, True)
        b.giebel(aussen[2], innen[0], C_JUN, ts, False)
        b.eckbau(T, staffel)
        if stufe < 2:
            b.portal(T)
        b.uebergang()
        knoten["ts_" + name] = b.n
    rj = [aussen[0], aussen[1], aussen[2], innen[0], innen[1], innen[2]]
    knoten["ts_kollision"] = kollision(T, staffel, [(rj[::1], C_JUN), ([ST[1], *SH, ST[0]], C_SCH)], None)
    schreibe(ZIEL, knoten)


if __name__ == "__main__":
    main()
