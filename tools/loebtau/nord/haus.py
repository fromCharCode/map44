"""Wohnhäuser der Gründerzeit für Löbtau: Baukörper und Dach aus dem LoD2, Straßenfronten nach Angaben je Haus (haeuser.py).

Höhen zählen ab dem Hausfuß (ref der Karte), Längen je Front von links nach rechts, von außen gesehen. Netzbau und Bauteile kommen aus
tools/blender/stadtteile (lib.py, bau.py), geschrieben wird GLB unmittelbar mit numpy. Drei Stufen: 0 nah, 1 mittel, 2 fern.
"""
import math
import os
import sys

import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "blender", "stadtteile"))
from bau import UP, Rahmen, bogen, eck, fenster, gelaender, leibung, leiste, st, umlauf, wand  # noqa: E402
from lib import Netz, eins, kasten_profil, v  # noqa: E402

GEWAENDE = 0.17                       # Breite der Fenstergewände
VOR = 0.045                           # so weit stehen sie vor der Wand
TIEF = 0.17                           # Scheibe hinter der Wandfläche


def zufall(*k):
    x = math.sin(sum((i + 1) * 12.9898 * float(a) for i, a in enumerate(k))) * 43758.5453
    return x - math.floor(x)


def oeffnung(x, b, y0, y1, form="gerade"):
    if form == "segment":
        return bogen(x, b, y1 - 0.13, y0, 0.13, 6)
    if form == "rund":
        return bogen(x, b, y1 - b / 2, y0, None, 10)
    if form == "korb":
        return bogen(x, b, y1 - b * 0.28, y0, b * 0.28, 8)
    if form == "auge":                            # Rundfenster: Die unteren Ecken der Öffnung deckt der Steinring aus auge() ab
        return {**bogen(x, b, y0 + b / 2, y0, None, 12), "auge": (x, y0 + b / 2, b / 2)}
    return eck(x - b / 2, x + b / 2, y0, y1)


def e(x, **k):
    """Fensterachse bei x Metern"""
    return {"x": x, **k}


def d(x, **k):
    """Achse mit Doppelfenster"""
    return {"x": x, "doppel": True, **k}


def auf(f, x):
    """Punkt der Front f bei x Metern"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    return tuple(np.asarray(f[0]) + u * x)


def rahmen(h, f):
    return Rahmen(h.lokal(f[0]), np.subtract(f[1], f[0]))


def spann(o):
    xs = [p[0] for p in o["oben"]]
    return min(xs), max(xs), o["yb"], max(p[1] for p in o["oben"])


def flaeche(n, mat, pts, f, soll):
    """Vieleck, dessen Vorderseite zur Richtung soll zeigt"""
    p = np.asarray(pts, float)
    nn = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
    n.vieleck(mat, p if nn @ soll >= 0 else p[::-1], f)


def kappen(p, ebenen):
    """Vieleck auf die Seite m @ x <= d aller Ebenen kürzen"""
    p = [np.asarray(x, float) for x in p]
    for m, d in ebenen:
        aus = []
        for a, b in zip(p, p[1:] + p[:1]):
            da, db = m @ a - d, m @ b - d
            if da <= 1e-6:
                aus.append(a)
            if (da < -1e-6 and db > 1e-6) or (da > 1e-6 and db < -1e-6):
                aus.append(a + (b - a) * da / (da - db))
        p = aus
        if len(p) < 3:
            return []
    return p


def prisma(n, mat, R, kontur, t0, t1, f=st(0.45, 0.0), boden=True):
    """Körper mit der Ansicht kontur [(x, y)] (gegen den Uhrzeigersinn) zwischen den Tiefen t0 (vorn) und t1 (hinten), Rückseite offen"""
    n.vieleck(mat, [R.p(x, y, t0) for x, y in kontur], f, [(x, y) for x, y in kontur], R.a)
    for (xa, ya), (xb, yb) in zip(kontur, kontur[1:] + kontur[:1]):
        if abs(xa - xb) + abs(ya - yb) < 1e-5 or not boden and yb == ya and xb > xa:
            continue
        n.vieleck(mat, [R.p(xa, ya, t0), R.p(xa, ya, t1), R.p(xb, yb, t1), R.p(xb, yb, t0)], f)


def kiste(n, mat, R, x0, x1, y0, y1, t0, t1, f=st(0.45, 0.0)):
    prisma(n, mat, R, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], t0, t1, f)


def verdachung(n, R, art, x0, x1, y, mat, s):
    """Fensterverdachung über der Oberkante y des Gewändes"""
    if s == 2 or not art:
        return
    a, b, m = x0 - 0.10, x1 + 0.10, (x0 + x1) / 2
    kiste(n, mat, R, x0, x1, y, y + 0.10, -VOR, 0.0)          # Fries zwischen Gewände und Gesims
    kiste(n, mat, R, a, b, y + 0.10, y + 0.20, -0.17, 0.0)
    if art == "dreieck":
        h = min(0.46, (b - a) * 0.27)
        prisma(n, mat, R, [(a, y + 0.20), (b, y + 0.20), (m, y + 0.20 + h)], -0.15, 0.0)
        if s == 0:
            for p, q in (((a - 0.03, y + 0.22), (m, y + 0.26 + h)), ((m, y + 0.26 + h), (b + 0.03, y + 0.22))):
                leiste(n, mat, R, q, p, 0.07, -0.16, 0.05, f=st(0.55, 0.0))
    elif art == "segment":
        h, k = min(0.36, (b - a) * 0.22), 8 if s == 0 else 4
        bg = [(b + (a - b) * i / k, y + 0.20 + h * math.sin(math.pi * i / k)) for i in range(k + 1)]
        prisma(n, mat, R, bg, -0.15, 0.0)


def gewaende(n, R, loecher, mat, s, gw=GEWAENDE, sohle=True, f=st(0.42, 0.0)):
    """Rahmen aus Werkstein um eine oder mehrere Öffnungen nebeneinander"""
    g = [spann(o) for o in loecher]
    x0, x1, y0, y1 = min(q[0] for q in g) - gw, max(q[1] for q in g) + gw, min(q[2] for q in g), max(q[3] for q in g) + gw
    vor = VOR if s < 2 else 0.015
    wand(n, mat, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], loecher, f, -vor)
    if s < 2:
        for p, q in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0))):
            n.vieleck(mat, [R.p(*p, 0.0), R.p(*q, 0.0), R.p(*q, -vor), R.p(*p, -vor)][::-1], f)
        if sohle:
            kiste(n, mat, R, x0 - 0.05, x1 + 0.05, y0 - 0.12, y0, -0.13, 0.0, st(0.6, 0.0))
    return x0, x1, y1


def scheibe(n, R, o, s, rahmen, key, art="kreuz", raum=0, tief=TIEF):
    """art: kreuz (zwei Flügel mit Oberlicht), T (Oberlicht ungeteilt), drei (drei Flügel mit Oberlicht), hoch (ein Flügel mit Oberlicht), unten (zwei Flügel über festen Feldern), laden, einfach"""
    x0, x1, y0, y1 = spann(o)
    licht = zufall(*key)
    kaempfer = y0 + (y1 - y0) * (0.35 if art == "unten" else 0.70)
    senk = {"kreuz": (0.5,), "drei": (0.33, 0.67), "laden": (0.33, 0.67) if x1 - x0 > 2.2 else (), "einfach": (), "hoch": ()}.get(art, (0.5,))
    waag = (kaempfer,) if art in ("kreuz", "T", "drei", "hoch", "unten") else ((y1 - 0.55,) if art == "laden" else ())
    fenster(n, R, o, tief, rahmen, "GlasHaus", senk, waag, 0.045 if s else 0.055, 0.04, s, licht, raum)


def gitter(n, R, x0, x1, y, tiefe, mat, s, hoch=0.95):
    """Balkongitter an drei Seiten: Handlauf, Füllstäbe, in der Mitte ein geschwungenes Feld (Jugendstil)"""
    t = -(tiefe - 0.07)
    pk = [R.p(x0 + 0.07, y, 0.0), R.p(x0 + 0.07, y, t), R.p(x1 - 0.07, y, t), R.p(x1 - 0.07, y, 0.0)]
    if s == 2:
        for a, b in zip(pk[:-1], pk[1:]):
            for q in ([a, b, b + UP * hoch, a + UP * hoch], [b, a, a + UP * hoch, b + UP * hoch]):
                n.vieleck("Gitterfern", q, (1, 0, 0.5, 1), [(0, 0), (1, 0), (1, 1), (0, 1)])
        return
    gelaender(n, mat, pk, hoch, 1.6, 0.115 if s == 0 else 0.0, s, (1.0, 0.72) if s == 0 else (1.0, 0.5), 0.017)
    if s == 0:
        m, k = (x0 + x1) / 2, 12
        for r in (0.24, 0.13):
            n.rohr(mat, [R.p(m + r * math.cos(a), y + hoch * 0.40 + r * math.sin(a), t - 0.012) for a in np.linspace(0, 2 * math.pi, k + 1)], 0.012, 4, enden=False)


def balkon(n, R, x, b, y, s, mat="Sandstein", gel="Gusseisen", tiefe=0.95, brust="gitter"):
    """Balkonplatte auf zwei Kragsteinen, y = Oberkante der Platte"""
    x0, x1 = x - b / 2, x + b / 2
    kiste(n, mat, R, x0, x1, y - 0.20, y, -tiefe, 0.0, st(0.55, 0.0))
    if s < 2:
        kiste(n, mat, R, x0 - 0.05, x1 + 0.05, y - 0.09, y - 0.01, -tiefe - 0.05, 0.0, st(0.6, 0.0))
        for c in (x0 + 0.30, x1 - 0.30):          # Kragstein: Viertelkehle von der Seite
            k = 6 if s == 0 else 3
            seite = [(0.0, y - 0.20 - 0.62)] + [(-(tiefe - 0.18) * math.sin(math.pi / 2 * i / k), y - 0.20 - 0.62 * math.cos(math.pi / 2 * i / k) ** 1.4) for i in range(1, k + 1)] + [(0.0, y - 0.20)]
            for vz in (-1, 1):
                flaeche(n, mat, [R.p(c + vz * 0.12, h, t) for t, h in seite], st(0.55, 0.0, 0.8), R.u * vz)
            for (ta, ha), (tb, hb) in zip(seite[:-2], seite[1:-1]):
                flaeche(n, mat, [R.p(c - 0.12, ha, ta), R.p(c + 0.12, ha, ta), R.p(c + 0.12, hb, tb), R.p(c - 0.12, hb, tb)], st(0.6, 0.0, 0.7), R.a - UP)
    if brust in ("gitter", "gefuellt"):
        gitter(n, R, x0, x1, y, tiefe, gel, s)
        if brust == "gefuellt":                   # geschlossene Füllung hinter dem Gitter
            for a in ((x0 + 0.09, x0 + 0.13), (x1 - 0.13, x1 - 0.09)):
                kiste(n, "Putzcreme", R, *a, y, y + 0.86, -tiefe + 0.13, 0.0)
            kiste(n, "Putzcreme", R, x0 + 0.09, x1 - 0.09, y, y + 0.86, -tiefe + 0.09, -tiefe + 0.13)
    elif brust == "baluster" and s == 0:          # steinerne Brüstung mit Balustern zwischen Eckpfosten
        for a in ((x0, x0 + 0.18), (x1 - 0.18, x1)):
            for t0, t1 in ((-tiefe, -tiefe + 0.18), (-0.14, 0.0)):
                kiste(n, mat, R, *a, y, y + 0.86, t0, t1)
        for u, o, v_ in ((0.0, 0.16, 0.0), (0.72, 0.86, 0.0), (0.86, 0.95, 0.04)):
            kiste(n, mat, R, x0 - v_, x1 + v_, y + u, y + o, -tiefe - v_, -tiefe + 0.16)
            for a, b_ in ((x0 - v_, x0 + 0.16), (x1 - 0.16, x1 + v_)):
                kiste(n, mat, R, a, b_, y + u, y + o, -tiefe + 0.16, 0.0)
        k = max(3, round((b - 0.36) / 0.27))
        for i in range(k):
            m = x0 + 0.18 + (b - 0.36) * (i + 0.5) / k
            kiste(n, mat, R, m - 0.065, m + 0.065, y + 0.16, y + 0.72, -tiefe + 0.03, -tiefe + 0.13)
        for a in (x0 + 0.03, x1 - 0.13):
            for i in range(3):
                t = -tiefe + 0.18 + (tiefe - 0.32) * (i + 0.5) / 3
                kiste(n, mat, R, a, a + 0.10, y + 0.16, y + 0.72, t - 0.06, t + 0.06)
    else:                                         # gemauerte Brüstung
        for a in ((x0, x0 + 0.16), (x1 - 0.16, x1)):
            kiste(n, mat, R, *a, y, y + 0.92, -tiefe, 0.0)
        kiste(n, mat, R, x0, x1, y, y + 0.92, -tiefe, -tiefe + 0.16)
        kiste(n, mat, R, x0 - 0.04, x1 + 0.04, y + 0.92, y + 1.0, -tiefe - 0.04, 0.0)


def tuer(n, R, o, s, mat, tief=0.32, glas=False):
    """Haustür mit Oberlicht; glas: verglaste obere Füllungen der beiden Flügel"""
    x0, x1, y0, y1 = spann(o)
    n.vieleck(mat, [R.p(x0, y0, tief), R.p(x1, y0, tief), R.p(x1, y1, tief), R.p(x0, y1, tief)], (1, 0, 0.3, 1), None, R.a)
    if s == 2:
        return
    ol = y0 + min(2.25, (y1 - y0) * 0.78)
    m = (x0 + x1) / 2
    n.vieleck("GlasHaus", [R.p(a, b, tief - 0.012) for a, b in ((x0 + 0.08, ol + 0.07), (x1 - 0.08, ol + 0.07), (x1 - 0.08, y1 - 0.07), (x0 + 0.08, y1 - 0.07))], (1, 0, 0.35, 0.2),
              [(a - m, b - y1) for a, b in ((x0 + 0.08, ol + 0.07), (x1 - 0.08, ol + 0.07), (x1 - 0.08, y1 - 0.07), (x0 + 0.08, y1 - 0.07))], R.a)
    leiste(n, mat, R, (x0, ol), (x1, ol), 0.12, tief, 0.06)
    if glas:
        for a, b in ((x0 + 0.20, m - 0.12), (m + 0.12, x1 - 0.20)):
            flaeche(n, "GlasHaus", [R.p(a, y0 + 0.98, tief - 0.012), R.p(b, y0 + 0.98, tief - 0.012), R.p(b, ol - 0.22, tief - 0.012), R.p(a, ol - 0.22, tief - 0.012)], st(0.35, 0.0), R.a)
    if s == 0:
        zwei = glas or x1 - x0 > 1.35
        for a, b in (((x0 + 0.06, m - 0.03), (m + 0.03, x1 - 0.06)) if zwei else ((x0 + 0.06, x1 - 0.06),)):
            for u, w in ((y0 + 0.12, y0 + 0.75), (y0 + 0.87, ol - 0.16)):       # Füllungen
                for p, q in (((a + 0.09, u), (b - 0.09, u)), ((b - 0.09, u), (b - 0.09, w)), ((b - 0.09, w), (a + 0.09, w)), ((a + 0.09, w), (a + 0.09, u))):
                    leiste(n, mat, R, p, q, 0.035, tief, 0.025)
        if zwei:
            leiste(n, mat, R, (m, y0), (m, ol), 0.07, tief, 0.035)
        n.quader("Eisengrau", R.p((m + 0.1) if zwei else x1 - 0.17, y0 + 1.05, tief - 0.05), (0.035, 0.2, 0.05), R.u)


class Haus:
    decke = 0.0                                   # Tiefe der Gesimsoberseite hinter der Wand, wenn das Dach an Risaliten erst weiter hinten beginnt
    def __init__(self, teile, boden, angaben):
        """teile: Bauteile im Kartenformat, boden(x, z): Gelände in Spielhöhe"""
        self.a = angaben
        self.teile = teile
        self.haupt = max(teile, key=lambda b: Polygon(b["rings"][0]).area)
        self.ref, self.traufe = self.haupt["ref"], angaben.get("traufe", self.haupt["eave"])
        u = unary_union([Polygon(b["rings"][0]).buffer(0.12, join_style=2) for b in teile if not b.get("stacked")]).buffer(-0.12, join_style=2)
        self.umriss = (max(u.geoms, key=lambda q: q.area) if u.geom_type == "MultiPolygon" else u).simplify(0.25)
        self.ort = np.round(np.array([self.umriss.centroid.x, self.umriss.centroid.y]), 1)
        self.boden = boden
        self.netze = [Netz() for _ in range(3)]
        self.kollision = Netz()
        self.fronten = []

    def lokal(self, p):
        return np.asarray(p, float) - self.ort

    def grund(self, p, q):
        k = max(2, int(math.dist(p, q)))
        g = [self.boden(p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k) for i in range(k + 1)]
        return min(x for x in g if x is not None) - self.ref

    def front(self, p, q, a):
        """Straßenfront von p nach q (Spielkoordinaten, links nach rechts von außen)"""
        self.fronten.append((np.asarray(p, float), np.asarray(q, float), a))

    def ecke(self, dx, dz):
        """Schräge Gebäudeecke, deren Außenseite nach (dx, dz) zeigt: linke Front, Ecke, rechte Front, je (Anfang, Ende) von außen links nach rechts"""
        ring = [tuple(p) for p in self.umriss.exterior.coords[:-1]]
        if not self.umriss.buffer(0.2).contains(Point(*self._innen(ring[0], ring[1]))):      # Umlauf so, dass (-dz, dx) nach außen zeigt
            ring = ring[::-1]
        k = list(zip(ring, ring[1:] + ring[:1]))
        l = math.hypot(dx, dz)
        best = max(range(len(k)), key=lambda i: (1.4 < math.dist(*k[i]) < 5.5) * ((-(k[i][1][1] - k[i][0][1]) * dx + (k[i][1][0] - k[i][0][0]) * dz) / l / max(math.dist(*k[i]), 1e-6)))

        def lang(i, vz):                          # Front über flache Vor- und Rücksprünge (bis 0,9 m) hinweg verlängern
            p, q = (np.asarray(w, float) for w in k[i % len(k)])
            u = (q - p) / np.linalg.norm(q - p)
            ende = q if vz > 0 else p
            for j in range(1, 7):
                a, c = (np.asarray(w, float) for w in k[(i + vz * j) % len(k)])
                L = np.linalg.norm(c - a)
                if (c - a) @ u / max(L, 1e-6) > 0.985:
                    ende = c if vz > 0 else a
                elif L > 0.9:
                    break
            return (tuple(p), tuple(p + u * ((ende - p) @ u))) if vz > 0 else (tuple(q + u * ((ende - q) @ u)), tuple(q))
        return lang(best - 1, -1), k[best], lang(best + 1, 1)

    def wand_nach(self, dx, dz):
        """Längste Außenkante, die nach (dx, dz) zeigt (höchstens 25 Grad daneben)"""
        ring = [tuple(p) for p in self.umriss.exterior.coords[:-1]]
        if not self.umriss.buffer(0.2).contains(Point(*self._innen(ring[0], ring[1]))):
            ring = ring[::-1]
        l = math.hypot(dx, dz)
        k = [(p, q) for p, q in zip(ring, ring[1:] + ring[:1]) if (-(q[1] - p[1]) * dx + (q[0] - p[0]) * dz) / l / max(math.dist(p, q), 1e-6) > 0.906]
        return max(k, key=lambda w: math.dist(*w))

    @staticmethod
    def _innen(p, q):
        L = math.dist(p, q)
        return (p[0] + q[0]) / 2 + (q[1] - p[1]) / L * 0.4, (p[1] + q[1]) / 2 - (q[0] - p[0]) / L * 0.4

    def turm(self, s, li, ecke, re, bl, br, hoch, stoff, dach="Biberschwanz", first=1.6, ueber=0.45, fenster=(), stein="Sandstein", rahmen="Fensterweiss", giebel=True):
        """Eckaufbau über der Traufe: ein Geschoss über der schrägen Ecke und je bl/br Metern der beiden Fronten, darüber ein Zeltdach.
        fenster: [(b, Sohle, Oberkante, Form[, Teilung])] für links, Ecke, rechts (Höhen über der Traufe). Liefert den Grundriss in Spielkoordinaten."""
        LL, T = math.dist(*li), self.traufe
        ul, ur = ((np.subtract(f[1], f[0])) / math.dist(*f) for f in (li, re))
        A, B = np.asarray(li[1]) - ul * bl, np.asarray(re[0]) + ur * br
        al, ar = np.array([-ul[1], ul[0]]), np.array([-ur[1], ur[0]])
        t = np.linalg.solve(np.array([-al, ar]).T, B - A)
        C = A - al * t[0]
        for (p, q), x0, x1, f in ((li, LL - bl, LL, fenster[0]), (ecke, 0.0, math.dist(*ecke), fenster[1]), (re, 0.0, br, fenster[2])):
            m = (x0 + x1) / 2
            self.giebel(s, p, q, [(x0, hoch), (x1, hoch)], stoff, [{**oeffnung(m, f[0], T + f[1], T + f[2], f[3]), "art": f[4] if len(f) > 4 else "kreuz"}] if f else [], stein=stein, rahmen=rahmen, kante=0.18)
        for p, q in ((B, C), (C, A)):             # Rückwände über dem Dach
            R = Rahmen(self.lokal(p), q - p)
            wand(self.netze[s], stoff, R, [(0, T - 0.1), (math.dist(p, q), T - 0.1)], [(0, T + hoch), (math.dist(p, q), T + hoch)], [], st(0.45, 1.0))
        grund = [A, np.asarray(ecke[0]), np.asarray(ecke[1]), B, C]
        if first:
            self.zelt(s, grund, T + hoch, first, dach, ueber)
        return grund

    def zelt(self, s, punkte, y, hoch, stoff="Biberschwanz", ueber=0.45, spitze=None):
        """Zeltdach über einem Vieleck in Spielkoordinaten, mit Überstand und Untersicht"""
        n, P = self.netze[s], [self.lokal(p) for p in punkte]
        m = np.mean(P, axis=0) if spitze is None else self.lokal(spitze)
        A = [p + (p - m) / np.linalg.norm(p - m) * ueber * 1.15 for p in P]
        for p, q, i, j in zip(A, A[1:] + A[:1], P, P[1:] + P[:1]):
            u = np.array([q[0] - p[0], q[1] - p[1]])
            aus = v(-u[1], 0, u[0])
            flaeche(n, stoff, [v(p[0], y, p[1]), v(q[0], y, q[1]), v(m[0], y + hoch, m[1])], st(0.42, 1.0), UP)
            flaeche(n, "Sandstein", [v(i[0], y, i[1]), v(j[0], y, j[1]), v(q[0], y - 0.02, q[1]), v(p[0], y - 0.02, p[1])], st(0.5, 0.0, 0.7), -UP)
            if s < 2:
                flaeche(n, "Rinne", [v(p[0], y - 0.02, p[1]), v(q[0], y - 0.02, q[1]), v(q[0], y + 0.1, q[1]), v(p[0], y + 0.1, p[1])], st(0.4, 0.0), aus)

    def zickzack(self, s, p, q, y, hoch=0.34, teil=0.62, stoff="Klinkergelb", x0=0.0, x1=None):
        """Zickzackfries aus hellen Ziegeln, bündig gemauert"""
        if s == 2:
            return
        R, L = Rahmen(self.lokal(p), np.subtract(q, p)), math.dist(p, q)
        x1 = L if x1 is None else x1
        k = max(2, int((x1 - x0) / teil) * 2)
        b, d = (x1 - x0) / k, 0.09
        for i in range(k):
            a, c = x0 + i * b, x0 + (i + 1) * b
            u, o = (y, y + hoch) if i % 2 == 0 else (y + hoch, y)
            flaeche(self.netze[s], stoff, [R.p(a, u - d, -0.008), R.p(c, o - d, -0.008), R.p(c, o + d, -0.008), R.p(a, u + d, -0.008)], st(0.4), R.a)

    def _fugen(self):
        """Rücksprünge zwischen aufeinanderfolgenden Fronten: [(Anfang, Ende, Angaben)]"""
        aus = []
        for (_, q, a), (p, _, b) in zip(self.fronten, self.fronten[1:] + self.fronten[:1]):
            if 0.02 < math.dist(q, p) < 1.6:
                aus.append((q, p, a))
        return aus

    def _fuge(self, s, p, q, a):
        R, L, top, reihen = Rahmen(self.lokal(p), q - p), math.dist(p, q), a.get("oben", self.traufe), a["reihen"]
        y = [self.grund(p, q) - 0.5, a.get("sockel", 0.9)] + [r["y"] for r in reihen[1:]] + [top]
        feld = (a.get("felder") or [(0, 0, {})])[-1][2]
        for i, (u, o) in enumerate(zip(y, y[1:])):
            stoff = feld.get("sockel", a.get("sockelstoff", "Sockelstein")) if i == 0 else feld.get(i - 1, feld.get("wand", reihen[i - 1]["stoff"]))
            wand(self.netze[s], stoff, R, [(0, u), (L, u)], [(0, o), (L, o)], [], st(0.36, 0.0, 0.9))

    # ------------------------------------------------------------------ Straßenfront
    def _front(self, s, p, q, a, nr):
        n = self.netze[s]
        R = Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p))
        L = math.dist(p, q)
        top = a.get("oben", self.traufe)
        fuss = self.grund(p, q) - 0.5
        reihen, felder = a["reihen"], a.get("felder") or [(0.0, L, {})]
        rahmen, stein = a.get("rahmen", "Fensterweiss"), a.get("stein", "Sandstein")
        # Öffnungen je Geschoss sammeln
        band = [[] for _ in reihen]
        offen = []                                # (Öffnung, Art, Geschoss, Schlüssel)
        for i, ax in enumerate(a["achsen"]):
            for g, r in enumerate(reihen):
                e = {**{k: w for k, w in ax.items() if k != "je"}, **r.get("fenster", {}), **ax.get("je", {}).get(g, {})}
                art = e.get("art", "e")
                if art == "-":
                    continue
                y0 = r["y"] + e.get("br", r.get("br", 0.85))
                y1 = y0 + e.get("fh", r.get("fh", 1.95))
                form, b, x = e.get("form", r.get("form", "gerade")), e.get("b", a.get("b", 1.08)), e.get("x", ax["x"])
                if art == "tuer":
                    y0, y1 = e.get("ab", self.grund(p, q) + 0.15), e.get("bis", r["y"] + 2.75)
                elif art == "laden":
                    y0, y1 = e.get("ab", r["y"] - 0.35), e.get("bis", r["y"] + 2.75)
                elif art == "balkon":
                    y0 = r["y"] + 0.06
                    y1 = r["y"] + r.get("br", 0.85) + r.get("fh", 1.95)
                if art == "loggia":
                    y0, y1 = r["y"] + e.get("ab", 0.02), r["y"] + e.get("bis", 3.0)
                    gr = [oeffnung(x, e["bb"], y0, y1, e.get("bogen", "korb"))]
                elif "o" in e:                   # fertige Öffnung, etwa Spitz- oder Korbbogen mit eigenem Stich
                    gr = [e["o"]]
                elif art == "nische":             # Fenster mit Steinrahmen in einer gemauerten Nische: nb, nbis Breite und Scheitel der Nische
                    gr = [oeffnung(x, e["nb"], y0, r["y"] + e["nbis"], e.get("nform", "segment"))]
                    e["licht"] = oeffnung(x, b, y0 + 0.06, y1, form)
                elif e.get("drilling") and art not in ("laden", "tuer"):
                    b2 = e.get("b2", b * 0.52)
                    c = b / 2 + b2 / 2 + e.get("luft", 0.17)
                    gr = [oeffnung(x - c, b2, y0, y1, form), oeffnung(x, b, y0, y1, form), oeffnung(x + c, b2, y0, y1, form)]
                elif art == "d" or (e.get("doppel") and art not in ("laden", "tuer")):
                    c = b * 0.5 + 0.11
                    gr = [oeffnung(x - c, b, y0, y1, form), oeffnung(x + c, b, y0, y1, form)]
                else:
                    gr = [oeffnung(x, b, y0, y1, form)]
                band[g] += gr
                offen.append((gr, art, e, g, (nr, i, g, self.ort[0]), r))
        # Wandflächen: Sockel, dann Geschoss für Geschoss, je Feld eigener Werkstoff
        sockel = a.get("sockel", 0.9)
        tief_o = [o for gr, art, w, *_ in offen for o in gr if art in ("tuer", "laden") or "o" in w]
        for x0, x1, stoff in felder:
            grenzen = [(fuss, sockel, stoff.get("sockel", a.get("sockelstoff", "Sockelstein")))]
            for g, r in enumerate(reihen):
                o = reihen[g + 1]["y"] if g + 1 < len(reihen) else top
                grenzen.append((sockel if g == 0 else r["y"], o, stoff.get(g, stoff.get("wand", r["stoff"]))))
            lo = [q_ for l in band for q_ in l if x0 - 1e-3 <= spann(q_)[0] and spann(q_)[1] <= x1 + 1e-3]
            for u, o, mat in grenzen:
                ls = [zu for zu in (schnitt(q_, u, o) for q_ in lo) if zu]
                zu_top = o == grenzen[-1][1]
                offen_ = any(u_ < (x0 + x1) / 2 < v_ for u_, v_ in a.get("frei", ()))        # Wand läuft in den Giebel weiter
                f = (lambda x, y, h=o, d=zu_top, w=offen_: st(0.36 + (0.12 if y < 2.0 else 0.0), 1.0, 1.0 - (0.0 if d and w else 0.30 if d else 0.12) * math.exp(-max(h - y, 0) / 0.45))) if s == 0 else st(0.38)
                wand(n, mat, R, [(x0, u), (x1, u)], [(x0, o), (x1, o)], ls, f)
        if s < 2:                                 # Sockelkante
            strecken = frei([(0.0, L)], [spann(o)[:2] for o in tief_o if spann(o)[2] < sockel])
            for x0, x1 in strecken:
                kiste(n, a.get("sockelstoff", "Sockelstein"), R, x0, x1, sockel - 0.12, sockel, -0.05, 0.0)
        # Gesimsbänder zwischen den Geschossen
        for y, hoch, vor_ in a.get("baender", []):
            strecken = frei([(0.0, L)], [spann(o)[:2] for gr, *_ in offen for o in gr if spann(o)[2] < y + hoch and spann(o)[3] > y])
            for x0, x1 in strecken:
                if s == 2:
                    n.vieleck(stein, [R.p(*w, -0.02) for w in ((x0, y), (x1, y), (x1, y + hoch), (x0, y + hoch))], st(0.45, 0.0), None, R.a)
                else:
                    kiste(n, stein, R, x0, x1, y, y + hoch, -vor_, 0.0)
                    if hoch > 0.2 and s == 0:
                        kiste(n, stein, R, x0, x1, y + hoch * 0.62, y + hoch, -vor_ - 0.07, -vor_)
        # Lisenen und Eckquader
        for x0, x1, y0, y1 in a.get("lisenen", []):
            kiste(n, stein, R, x0, x1, y0, y1, -0.05 if s < 2 else -0.015, 0.0)
        # Fenster, Türen, Balkone
        for gr, art, e, g, key, r in offen:
            if art == "loggia":
                self._loggia(s, R, gr[0], e, r, a, key)
                if e.get("platte", 1):            # platte=0: Nische hinter der Brüstung, kein Balkon davor
                    balkon(n, R, e["x"], e.get("platte", e["bb"] + 0.2), r["y"] + 0.02, s, stein, e.get("gitter", "Gusseisen"), e.get("bt", 0.7), e.get("brust", "gitter"))
                continue
            if art == "loch":                     # Öffnung ohne Fenster, den Inhalt baut bau(haus, s, R, Öffnung)
                e["bau"](self, s, R, gr[0])
                continue
            if art == "nische":
                self._nische(s, R, gr[0], e["licht"], r["stoff"], stein, e.get("rahmen", rahmen), key, e.get("nt", 0.14), e.get("teilung", a.get("teilung", "kreuz")))
                continue
            gs = e.get("gewaende", r.get("gewaende", stein))
            tief = TIEF
            if art == "tuer":
                tief = 0.32
            if gs and art != "laden":
                x0, x1, yo = gewaende(n, R, gr, gs, s, e.get("gw", r.get("gw", GEWAENDE)), art not in ("tuer", "balkon"))
                verdachung(n, R, e.get("dach", r.get("dach")), x0, x1, yo, stein, s)
            v0 = (VOR if s < 2 else 0.015) if gs and art != "laden" else 0.0
            for o in gr:
                if s < 2:
                    leibung(n, gs or r.get("leibung", r["stoff"]), R, o, tief + v0, st(0.35, 0.0, 0.78), -v0, art != "tuer")
                if art == "tuer":
                    tuer(n, R, o, s, e.get("tuer", a.get("tuer", "Holztuer")), tief if s < 2 else 0.0, e.get("tuerglas", a.get("tuerglas", False)))
                    if s < 2:
                        x0, x1, yb, _ = spann(o)
                        if yb - self.grund(p, q) < self.a.get("stufe_bis", 1e9):          # stufe_bis: höher liegende Türen (Balkon, Laube) ohne Stufenblock
                            kiste(n, "Sockelstein", R, x0 - 0.12, x1 + 0.12, yb - 0.75, yb, -0.32, 0.33)
                else:
                    scheibe(n, R, o, s, e.get("rahmen", rahmen), key + (round(spann(o)[0], 1),), "laden" if art == "laden" else e.get("teilung", a.get("teilung", "kreuz")), 1 if art == "laden" else 0, tief if s < 2 else 0.0)
            if art == "balkon":
                balkon(n, R, e.get("x", 0.0), e.get("bb", 2.3), r["y"] + 0.02, s, stein, e.get("gitter", "Gusseisen"), e.get("bt", 0.95), e.get("brust", "gitter"))
        for z in a.get("extra", []):
            z(self, n, R, s)

    def _nische(self, s, R, o, licht, stoff, stein, rahmen, key, tief, teilung):
        """Gemauerte Nische o, darin bündig ein Steinrahmen mit dem Fenster licht"""
        n, (x0, x1, y0, y1) = self.netze[s], spann(o)
        t = tief if s < 2 else 0.004
        if s < 2:
            leibung(n, stoff, R, o, tief, st(0.38, 0.0, 0.72))
        H = R0(R, t)
        wand(n, stein, H, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], [licht], st(0.42, 0.0, 0.92))
        if s < 2:
            leibung(n, stein, H, licht, 0.12, st(0.38, 0.0, 0.75))
        scheibe(n, H, licht, s, rahmen, key, teilung, 0, 0.12 if s < 2 else -0.003)

    def _loggia(self, s, R, o, e, r, a, key, tief=0.8):
        """Bogennische über dem Balkon: Leibung, Rückwand und Balkontüren dahinter"""
        n = self.netze[s]
        x0, x1, y0, y1 = spann(o)
        stoff, b = r["stoff"], e.get("b", 0.86)
        leibung(n, stoff, R, o, tief, st(0.38, 0.0, 0.72))
        c = b * 0.5 + 0.11
        lo = [oeffnung(e["x"] + vz * c, b, y0 + 0.05, r["y"] + r.get("br", 0.85) + r.get("fh", 1.95)) for vz in (-1, 1)]
        H = R0(R, tief)
        wand(n, stoff, H, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], lo, st(0.36, 0.0, 0.70))
        for i, q in enumerate(lo):
            if s < 2:
                leibung(n, stoff, H, q, 0.14, st(0.35, 0.0, 0.6))
            scheibe(n, H, q, s, a.get("rahmen", "Fensterweiss"), key + (i,), tief=0.14 if s < 2 else -0.003)

    # ------------------------------------------------------------------ Rest des Baukörpers
    @staticmethod
    def _abschnitte(p, q, andere):
        """Kante dort teilen, wo ein anderer Bauteil beginnt oder endet (Stücke unter 0,5 m bleiben beim vorigen)"""
        L = math.dist(p, q)
        if L < 1.0 or not andere:
            return [(p, q)]
        d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        k = int(L / 0.1)
        wer = [next((i for i, Q in enumerate(andere) if Q.contains(Point(p[0] + d[0] * (j + 0.5) * L / k - d[1] * 0.25, p[1] + d[1] * (j + 0.5) * L / k + d[0] * 0.25))), -1) for j in range(k)]
        grenzen = [0]
        for j in range(1, k):
            if wer[j] != wer[j - 1] and (j - grenzen[-1]) * L / k > 0.5 and (k - j) * L / k > 0.5:
                grenzen.append(j)
        w = [tuple(p)] + [(p[0] + d[0] * j * L / k, p[1] + d[1] * j * L / k) for j in grenzen[1:]] + [tuple(q)]
        return list(zip(w, w[1:]))

    def _rueck(self, s):
        """Alle übrigen Wände: Rückseite mit schlichten Fenstern (Annahme), Wände zum Nachbarn geschlossen.
        rueckwand/rueck_eg: Stoff der Obergeschosse und des Erdgeschosses. neben: belegte Abschnitte [{bei: Punkt auf der Wand, stoff, eg, achsen, oben}].
        Wo das LoD2 die Mansarde als senkrechte Wand führt, bekommt sie über der Traufe den mansardstoff."""
        n, a = self.netze[s], self.a
        polys = [(b, Polygon(b["rings"][0]).buffer(0)) for b in self.teile if not b.get("stacked")]
        nachbar = a["nachbarn"]
        for b, P in polys:
            ring = [tuple(x) for x in b["rings"][0]]
            if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring, ring[1:] + ring[:1])) > 0:       # Umlauf: außen links nach rechts
                ring = ring[::-1]
            dy, hoch = b["ref"] - self.ref, b["ref"] + b["eave"] - self.ref + 0.06
            for p, q in [w for k in zip(ring, ring[1:] + ring[:1]) for w in self._abschnitte(*k, [Q for c, Q in polys if c is not b])]:
                L, top = math.dist(p, q), hoch
                if L < 0.05 or self._auf_front(p, q):
                    continue
                d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
                aus = (-d[1], d[0])
                if L > 1.0 and P.distance(Point((p[0] + q[0]) / 2 - aus[0] * 0.08, (p[1] + q[1]) / 2 - aus[1] * 0.08)) > 0.03:
                    continue                      # Grat ohne Fläche: Das LoD2 führt manche Anbauten mit einem Strich an der Wand des Haupthauses
                m = ((p[0] + q[0]) / 2 + aus[0] * 0.25, (p[1] + q[1]) / 2 + aus[1] * 0.25)
                fuss, zu = self.grund(p, q) - 0.5, False
                for c, Q in polys:
                    if c is not b and Q.contains(Point(m)):
                        h = c["ref"] + c["eave"] - self.ref
                        zu, fuss = h >= top - 0.4, max(fuss, h - 0.3)
                if zu:
                    continue
                R = Rahmen(self.lokal(p), d)
                eng = nachbar.intersects(Point(m[0] + aus[0] * 0.7, m[1] + aus[1] * 0.7))
                lo, u_ = [], np.array(d)
                neben = next((w for w in a.get("neben", []) if abs((np.subtract(w["bei"], p)) @ np.array(aus)) < 0.5 and 0 < np.subtract(w["bei"], p) @ u_ < L), {})
                top = neben.get("oben", hoch)
                stoff, eg = neben.get("stoff", a.get("rueckwand", "Putz")), neben.get("eg", a.get("rueck_eg"))
                if top - fuss < 1.2:                  # Absatz zwischen zwei Dachflächen
                    stoff, eg = a.get("dach", "Schiefer"), None
                mans = a.get("mansardstoff") if top > self.traufe + 1.5 and fuss < self.traufe - 1.0 else None
                k = neben.get("achsen", max(1, int(L / 2.9)))
                if not eng and L > 2.2 and k:
                    for r in a["rueckreihen"]:
                        if r + 2.6 < (self.traufe + 0.3 if mans else top) and r > fuss + 0.6:
                            lo += [eck(L * (i + 0.5) / k - 0.55, L * (i + 0.5) / k + 0.55, r + 0.9, min(r + 2.55, top - 0.35)) for i in range(k)]
                y1, y2 = a["rueckreihen"][1] - 0.15, self.traufe if mans else top
                for u, o, w in ((fuss, y1 if eg and fuss < y1 - 1.0 else fuss, eg), (y1 if eg and fuss < y1 - 1.0 else fuss, y2, stoff), (y2, top, mans)):
                    if o - u > 0.05:
                        wand(n, w, R, [(0, u), (L, u)], [(0, o), (L, o)], [x for x in lo if u <= spann(x)[2] < o], st(0.45, 1.0))
                for i, o in enumerate(lo):
                    if s < 2:
                        leibung(n, stoff, R, o, 0.13, st(0.4, 0.0, 0.8))
                        x0, x1, y0, _ = spann(o)
                        kiste(n, "Sandstein", R, x0 - 0.06, x1 + 0.06, y0 - 0.09, y0, -0.06, 0.0)
                    scheibe(n, R, o, s, "Fensterweiss", (i, L, p[0]), tief=0.13 if s < 2 else -0.004)
            G = b.get("gables") or []
            for i in range(0, len(G) - 10, 11):
                nx, nz, *w = G[i:i + 11]
                if self._vor_giebel([(w[k], w[k + 2]) for k in (0, 3, 6)], max(w[1::3]) + dy):
                    continue
                P3 = [v(w[k] - self.ort[0], w[k + 1] + dy, w[k + 2] - self.ort[1]) for k in (0, 3, 6)]
                P3 = kappen(P3, [q_[:2] for q_ in self.steil()])
                if P3:
                    innen = self.umriss.exterior.distance(Point(np.mean([w[0::3], w[2::3]], axis=1))) > 0.8            # Absatz zwischen zwei Dachflächen
                    flaeche(n, a.get("dach", "Schiefer") if innen else a.get("giebelstoff") or a.get("rueckwand", "Putz"), P3, st(0.45, 1.0), v(nx, 0, nz))

    def _auf_front(self, p, q):
        for a, b, _ in self.fronten + self._fugen():
            d = (b - a) / np.hypot(*(b - a))
            nn = np.array([-d[1], d[0]])
            m = (np.asarray(p) + np.asarray(q)) / 2
            e = (np.asarray(q) - np.asarray(p)) / max(math.dist(p, q), 1e-6)
            if abs(e @ d) > 0.94 and abs((m - a) @ nn) < 0.55 and -0.3 < (m - a) @ d < np.hypot(*(b - a)) + 0.3:
                return True
        return False

    def _vor_giebel(self, P, hoch):
        """Liegt das Giebeldreieck in einer Front, die selbst über die Traufe hinaufreicht? Dann ersetzt sie es. Das gilt auch für den Wandstreifen zwischen
        der niedrigsten Traufe des Hauses und der Straßentraufe, den das LoD2 als Giebel führt."""
        hohe = [(p, q) for p, q, a in self.fronten if a.get("oben", self.traufe) > min(self.traufe + 0.5, hoch - 0.4)]
        for p, q in hohe:
            u = (q - p) / np.hypot(*(q - p))
            nn = np.array([-u[1], u[0]])
            # Risalite und Rücksprünge derselben Flucht zählen als eine Front
            lauf = [(w - p) @ u for z in hohe if abs((z[1] - z[0]) @ nn) < 0.05 * np.hypot(*(z[1] - z[0])) and abs((z[0] - p) @ nn) < 0.4 for w in z]
            if all(abs((np.asarray(x) - p) @ nn) < 0.4 and min(lauf) - 0.5 < (np.asarray(x) - p) @ u < max(lauf) + 0.5 for x in P):
                return True
        return False

    def steil(self):
        """Ebenen durch die Traufkanten der Fronten: Darüber ragt kein Dach. Wo das LoD2 eine Mansarde als senkrechte Wand führt, entsteht so ihre
        steile Unterseite. Mit mansarde=False bleibt das Dach unbeschnitten. Eine Front mit dachteile=(Nummern) schneidet nur diese Bauteile.
        steilbis=(x0, x1) begrenzt Schnitt und steile Fläche längs der Front, sonst laufen sie hinter einem höheren Risalit weiter und treten an der Ecke aus.
        [(Normale, Abstand, Fußpunkt, Laufrichtung, Außenrichtung, Länge, Bauteile, Grenzen)]"""
        aus = []
        if not self.a.get("mansarde", True):
            return aus
        steig = self.a.get("steigung", 2.7)
        for p, q, a in self.fronten:
            if a.get("steilbis") is False:        # schmale Rücksprünge schneiden das Dach nicht
                continue
            R, T = Rahmen(self.lokal(p), q - p), a.get("oben", self.traufe)
            m = eins(UP + R.a * steig)
            o = R.o + UP * T
            L = float(np.hypot(*(q - p)))
            if "steillang" in a:                  # Traufkante über die Front hinaus bis zur Hausecke führen, wenn die Nachbarfront daneben zurückspringt
                x0, x1 = a["steillang"]
                bis = a.get("steilbis")
                aus.append((m, m @ o, o + R.u * x0, R.u, R.a, x1 - x0, a.get("dachteile"), bis and (bis[0] - x0, bis[1] - x0)))
                continue
            for i, (m2, d2, o2, u2, a2, L2, t2, _) in enumerate(aus):          # Stücke derselben Traufkante zu einer Ebene zusammenfassen, sonst bleibt an der Ecke ein Spalt
                if t2 == a.get("dachteile") and "steilbis" not in a and np.linalg.norm(m2 - m) < 1e-5 and abs(d2 - m @ o) < 1e-4:
                    s0, s1 = min(0.0, (o - o2) @ u2), max(L2, (o - o2) @ u2 + L)
                    aus[i] = (m2, d2, o2 + u2 * s0, u2, a2, s1 - s0, t2, _)
                    break
            else:
                aus.append((m, m @ o, o, R.u, R.a, L, a.get("dachteile"), a.get("steilbis")))
        return aus

    def _dachloch(self, P):
        """Dachfläche hinter Zwerchhäusern und Giebeln aussparen: dachloch=[(Front, x0, x1, Tiefe)]. Sonst läuft sie vor den Scheiben des Giebels durch."""
        stuecke = [P]
        for f, x0, x1, tief in self.a.get("dachloch", []):
            R, aus = Rahmen(self.lokal(f[0]), np.subtract(f[1], f[0])), []
            a, b, t = R.u @ R.p(x0, 0, 0), R.u @ R.p(x1, 0, 0), -R.a @ R.p(0, 0, tief)
            for Q in stuecke:
                aus += [kappen(Q, [(R.u, a)]), kappen(Q, [(-R.u, -b)]), kappen(Q, [(-R.u, -a), (R.u, b), (R.a, -t)])]
            stuecke = [q for q in aus if q]
        return stuecke

    @staticmethod
    def _gekappt(P, schnitte):
        """Dachfläche an den steilen Ebenen kürzen; eine Ebene mit Grenzen schneidet nur in ihrem Streifen quer zur Front"""
        teile = [P]
        for m, d, o, u, _, _, _, bis in schnitte:
            neu = []
            for Q in teile:
                if not bis:
                    neu.append(kappen(Q, [(m, d)]))
                    continue
                a, b = u @ o + bis[0], u @ o + bis[1]
                neu += [kappen(Q, [(u, a)]), kappen(Q, [(-u, -b)]), kappen(Q, [(-u, -a), (u, b), (m, d)])]
            teile = [q for q in neu if q]
        return teile

    def _dach(self, s):
        n, mat = self.netze[s], self.a.get("dach", "Schiefer")
        E = self.steil()
        kanten = [[] for _ in E]
        for j, b in enumerate(self.teile):
            dy, D = b["ref"] - self.ref, b["roof"] or []
            schnitte = [e for e in E if e[6] is None or j in e[6]]
            stuecke = []
            for i in range(0, len(D) - 8, 9):
                stuecke += self._gekappt([v(D[i + k] - self.ort[0], D[i + k + 1] + dy, D[i + k + 2] - self.ort[1]) for k in (0, 3, 6)], schnitte)
            for P in stuecke:
                lot = np.cross(P[1] - P[0], P[2] - P[0])
                eben = abs(lot[1]) > 0.985 * np.linalg.norm(lot)          # Flachdach hinter steilen Rändern: Dachbahn oder Blech
                for Q in self._dachloch(P):
                    flaeche(n, self.a.get("flachstoff", mat) if eben else mat, Q, st(0.4, 1.0), UP)
                    if s == 0:
                        flaeche(self.kollision, "Putz", Q, st(), UP)
                for (m, d, *_), l in zip(E, kanten):
                    for x, y in zip(P, P[1:] + P[:1]):
                        if abs(m @ x - d) < 1e-4 and abs(m @ y - d) < 1e-4 and np.linalg.norm(x - y) > 1e-3:
                            l.append((x, y))
        for (m, d, o, u, a, L, _, bis), l in zip(E, kanten):          # steile Fläche zwischen Traufkante und Schnittlinie
            l = [(x, y) if (x - o) @ u < (y - o) @ u else (y, x) for x, y in l if max(x[1], y[1]) > o[1] + 0.3]
            if not l:
                continue
            stoff = self.a.get("mansardstoff", "Schiefer")
            if bis:
                kurz = []
                for x, y in l:
                    a0, a1 = (x - o) @ u, (y - o) @ u
                    b0, b1 = max(a0, bis[0]), min(a1, bis[1])
                    if b1 - b0 > 1e-3:
                        kurz.append((x + (y - x) * (b0 - a0) / (a1 - a0), x + (y - x) * (b1 - a0) / (a1 - a0)))
                l = kurz
                if not l:
                    continue
            for x, y in l:
                flaeche(n, stoff, [o + u * ((x - o) @ u), o + u * ((y - o) @ u), y, x], st(0.42, 1.0), m)
            for x, ecke in ((min((x for x, _ in l), key=lambda w: (w - o) @ u), 0.0), (max((y for _, y in l), key=lambda w: (w - o) @ u), L)):
                w = (x - o) @ u
                if abs(w - ecke) > 0.02:
                    flaeche(n, stoff, [o + u * ecke, o + u * w, x], st(0.42, 1.0), m)

    def traufgesims(self, s, zug, y, stein="Sandstein", vor_=0.42, rinne=True, ende=0.25, hoch=0.62):
        """Kranzgesims über einem Linienzug [(x, z)] in Spielkoordinaten; ende: Höhe des inneren Rands 0,4 m hinter der Wand, bei Dächern unter 32 Grad niedriger wählen; hoch: Höhe der Profile"""
        ring = [self.lokal(p) for p in zug]
        k = hoch / 0.62
        prof = [(0.0, y - 0.62 * k), (0.05, y - 0.60 * k), (0.05, y - 0.34 * k), (0.16, y - 0.26 * k), (vor_ - 0.06, y - 0.17 * k), (vor_, y - 0.04), (vor_, y), (0.0, y + 0.06), (-(self.decke or 0.4), y + ende)]      # Ende unter dem Dach, sonst bleibt über der Rinne ein Schlitz
        umlauf(self.netze[s], stein, ring, prof if s < 2 else [prof[0], prof[3], prof[5], prof[7]] + prof[8:] * bool(self.decke), st(0.5, 0.0, 0.9), offen=True)
        if rinne and s < 2:
            umlauf(self.netze[s], "Rinne", ring, [(vor_ - 0.02, y), (vor_ + 0.10, y + 0.02), (vor_ + 0.12, y + 0.12), (vor_ - 0.02, y + 0.12)], st(0.4, 0.0), offen=True)

    def giebel(self, s, p, q, kontur, stoff, loecher=(), dicke=0.36, stein="Sandstein", y=None, t=0.0, tiefe=4.0, first=None, rahmen="Fensterweiss", kante=0.16, kappe=(), unter=0.1, abdeckung=None):
        """Giebelwand über der Front p-q. kontur [(x, Höhe über y)] von links nach rechts; first: (x, Höhe) des Dachs dahinter"""
        n, y = self.netze[s], self.traufe if y is None else y
        R = Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p))
        k = [(a, y + h) for a, h in kontur]
        lo = [oeffnung(*l) if isinstance(l, tuple) else l for l in loecher]
        oben = [k[0]]
        for a, h in k[1:]:                        # senkrechte Sprünge minimal schräg stellen, sonst ist die Kontur nicht eindeutig
            oben.append((max(a, oben[-1][0] + 0.002), h))
        unten = [(oben[0][0], y - unter), (oben[-1][0], y - unter)]
        wand(n, stoff, R, unten, oben, lo, st(0.42), t)
        hinten = Rahmen(R.p(oben[-1][0], 0, 0), -R.u)
        W = oben[-1][0]
        wand(n, stoff, hinten, [(0.0, unten[0][1]), (W - oben[0][0], unten[0][1])], [(W - a, h) for a, h in oben[::-1]], (), st(0.5), -(t + dicke))
        rand = [R.p(a, h, t + dicke / 2) for a, h in oben]
        if s < 2:
            n.zug(abdeckung or stein, rand, kasten_profil(kante, dicke + 0.16), R.a, farbe=st(0.55, 0.0))
        else:
            for a, b in zip(oben[:-1], oben[1:]):
                n.vieleck(stein, [R.p(*a, t - 0.02), R.p(*b, t - 0.02), R.p(*b, t + dicke), R.p(*a, t + dicke)], st(0.5, 0.0))
        for i, o in enumerate(lo):
            if "auge" in o:
                auge(n, stein, R0(R, t), *o["auge"], s)
            else:
                gewaende(n, R0(R, t), [o], stein, s)
            if s < 2:
                leibung(n, stein, R, o, 0.16 + VOR, st(0.4, 0.0, 0.8), t - VOR)
            scheibe(n, R0(R, t), o, s, rahmen, (i, kontur[1][0], self.ort[1]), o.get("art", "kreuz"), tief=0.16 if s < 2 else -0.002)
        if first:
            xm, h = first
            a, b, y0 = oben[0][0] + 0.15, oben[-1][0] - 0.15, y - 0.2
            for l, r in (((a, y0), (xm, y + h)), ((xm, y + h), (b, y0))):
                n.vieleck(self.a.get("dach", "Schiefer"), [R.p(*l, t + dicke), R.p(*r, t + dicke), R.p(*r, t + tiefe), R.p(*l, t + tiefe)], st(0.4, 1.0))
        for x, h, form in kappe:                  # Aufsätze auf der Kontur
            aufsatz(n, stein, R, x, y + h, t + dicke / 2, form, s)

    def gaube(self, s, p, q, x, y, b=1.25, h=1.65, t=0.16, tief=2.6, stoff="Schiefer", stein="Sandstein", giebel=True, rahmen="Fensterweiss", doppel=False, kopf=0.22, gesims=False, teilung="kreuz"):
        """Stehende Gaube über der Front p-q, y = Brüstung über dem Hausfuß; kopf: Wand über dem Sturz, gesims: vortretende Verdachung"""
        n = self.netze[s]
        R = R0(Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p)), t)
        w = b / 2 + 0.2
        fb = (b - 0.16) / 2 if doppel else b
        lo = [eck(x - b / 2, x - b / 2 + fb, y, y + h), eck(x + b / 2 - fb, x + b / 2, y, y + h)] if doppel else [eck(x - b / 2, x + b / 2, y, y + h)]
        o_ = y + h + kopf
        oben = [(x - w, o_), (x, o_ + (0.53 if giebel else 0.0)), (x + w, o_)]
        wand(n, stein, R, [(x - w, y - 0.5), (x + w, y - 0.5)], oben, lo, st(0.45, 0.0))
        if gesims and s < 2:
            kiste(n, stein, R, x - w - 0.08, x + w + 0.08, o_ - 0.13, o_, -0.13, 0.0)
            if giebel:
                for vz in (-1, 1):
                    prisma(n, stein, R, [(x + vz * (w + 0.08), o_), (x, o_ + 0.55), (x, o_ + 0.41), (x + vz * (w - 0.18), o_)][::vz], -0.15, 0.0)
        for vz in (-1, 1):
            l = [R.p(x + vz * w, y - 0.5, 0), R.p(x + vz * w, y - 0.5, tief), R.p(x + vz * w, o_, tief), R.p(x + vz * w, o_, 0)]
            n.vieleck(stoff, l if vz > 0 else l[::-1], st(0.45, 1.0))
            o = [R.p(x + vz * (w + 0.13), o_ - 0.05, -0.16), R.p(x + vz * (w + 0.13), o_ - 0.05, tief), R.p(x, oben[1][1] + 0.06, tief + 0.4), R.p(x, oben[1][1] + 0.06, -0.16)]
            n.vieleck(stoff, o if vz > 0 else o[::-1], st(0.4, 1.0), doppelt=s < 2)
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, stein, R, o, 0.1, st(0.4, 0.0, 0.8))
            scheibe(n, R, o, s, rahmen, (i, x, self.ort[0]), teilung, tief=0.1 if s < 2 else -0.003)

    def erker(self, s, p, q, x, b, y0, y1, reihen, stoff, tiefe=0.75, dach="Biberschwanz", rahmen="Fensterweiss", stein="Sandstein"):
        """Kastenerker auf einer Kehle; reihen = [(Sohle, Oberkante)] der Fenster, y0 bis y1 der Körper"""
        n = self.netze[s]
        W = Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p))
        R = R0(W, -tiefe)
        lo = [eck(x - b * 0.27, x + b * 0.27, u, o) for u, o in reihen]
        wand(n, stoff, R, [(x - b / 2, y0), (x + b / 2, y0)], [(x - b / 2, y1), (x + b / 2, y1)], lo, st(0.35, 0.0))
        for vz in (-1, 1):
            flaeche(n, stoff, [W.p(x + vz * b / 2, h, t) for h, t in ((y0, 0.0), (y0, -tiefe), (y1, -tiefe), (y1, 0.0))], st(0.35, 0.0, 0.9), W.u * vz)
            flaeche(n, dach, [W.p(x + vz * (b / 2 + 0.18), y1 + 0.1, 0.0), W.p(x + vz * (b / 2 + 0.18), y1 + 0.1, -tiefe - 0.2), W.p(x + vz * b * 0.2, y1 + 0.75, 0.0)], st(0.4, 1.0), W.u * vz + UP)
        kiste(n, stein, W, x - b / 2 - 0.18, x + b / 2 + 0.18, y1 - 0.06, y1 + 0.1, -tiefe - 0.2, 0.0)
        flaeche(n, dach, [W.p(x - b / 2 - 0.18, y1 + 0.1, -tiefe - 0.2), W.p(x + b / 2 + 0.18, y1 + 0.1, -tiefe - 0.2), W.p(x + b * 0.2, y1 + 0.75, 0.0), W.p(x - b * 0.2, y1 + 0.75, 0.0)], st(0.4, 1.0), W.a + UP)
        flaeche(n, stoff, [W.p(x - b / 2, y0, -tiefe), W.p(x + b / 2, y0, -tiefe), W.p(x + b * 0.36, y0 - 0.5, 0.0), W.p(x - b * 0.36, y0 - 0.5, 0.0)], st(0.4, 0.0, 0.7), W.a - UP)
        for vz in (-1, 1):
            flaeche(n, stoff, [W.p(x + vz * b / 2, y0, 0.0), W.p(x + vz * b / 2, y0, -tiefe), W.p(x + vz * b * 0.36, y0 - 0.5, 0.0)], st(0.4, 0.0, 0.7), W.u * vz - UP)
        for i, o in enumerate(lo):
            if s < 2:
                leibung(n, stein, R, o, 0.14, st(0.35, 0.0, 0.8))
                kiste(n, stein, R, spann(o)[0] - 0.08, spann(o)[1] + 0.08, o["yb"] - 0.1, o["yb"], -0.08, 0.0)
            scheibe(n, R, o, s, rahmen, (i, x, self.ort[0]), tief=0.14 if s < 2 else -0.004)

    def helm(self, s, ort, y, profil, seiten=8, drehung=0.0, stoff="Schiefer", grat=True, spitze=0.0):
        """Turmhaube: Ringe mit n Ecken um den Punkt ort (Spielkoordinaten). profil [(halbe Breite über die Flächen, Höhe über y)]"""
        n = self.netze[s]
        c = self.lokal(ort)
        k = 1.0 / math.cos(math.pi / seiten)
        w = [math.radians(drehung) + math.pi / seiten + i * 2 * math.pi / seiten for i in range(seiten)]
        ringe = [[v(c[0] + r * k * math.cos(a), y + h, c[1] - r * k * math.sin(a)) for a in w] for r, h in profil]
        if s == 2 and len(ringe) > 5:
            ringe = ringe[::2] + ([ringe[-1]] if len(ringe) % 2 == 0 else [])
        for A, B in zip(ringe[:-1], ringe[1:]):
            for i in range(seiten):
                j = (i + 1) % seiten
                n.vieleck(stoff, [A[i], A[j], B[j], B[i]], st(0.42, 1.0))
        n.vieleck(stoff, ringe[-1], st(0.42, 0.0))
        if grat and s == 0:
            for i in range(seiten):
                n.rohr("Schiefergrat", [r[i] for r in ringe], 0.045, 4, enden=False)
        if spitze:
            m, o = v(c[0], 0, c[1]), y + profil[-1][1]
            n.rohr("Schiefergrat", [m + UP * (o - 0.1), m + UP * (o + spitze)], 0.035, 5)
            if s < 2:
                n.quader("Schiefergrat", m + UP * (o + spitze * 0.55), (0.24, 0.24, 0.24), eins(v(1, 0, 1)))

    def laterne(self, s, ort, y, halb, hoch, drehung=0.0, stoff="Schiefergrat"):
        """Offenes Türmchen: vier Seiten mit Rundbögen, innen und außen sichtbar"""
        n, c = self.netze[s], self.lokal(ort)
        w = [math.radians(drehung) + math.pi / 4 + i * math.pi / 2 for i in range(4)]
        E = [np.array([c[0] + halb * math.sqrt(2) * math.cos(a), c[1] - halb * math.sqrt(2) * math.sin(a)]) for a in w]
        for p, q in zip(E, E[1:] + E[:1]):
            R, L, d = Rahmen(p, q - p), 2 * halb, 0.14
            o = bogen(halb, L * 0.58, y + hoch * 0.88 - L * 0.29, y + 0.14, None, (8, 4, 2)[s])
            wand(n, stoff, R, [(0, y), (L, y)], [(0, y + hoch), (L, y + hoch)], [o], st(0.45, 0.0))
            innen = Rahmen(R.p(L, 0, 0), -R.u)
            wand(n, stoff, innen, [(0, y), (L, y)], [(0, y + hoch), (L, y + hoch)], [o], st(0.35, 0.0, 0.7), -d)
            if s < 2:
                leibung(n, stoff, R, o, d, st(0.4, 0.0, 0.85))
                P = R.p(0, 0, 0)
                n.rohr(stoff, [P + UP * (y + 0.05), P + UP * (y + hoch - 0.05)], 0.085, 6 if s == 0 else 4, enden=False)

    def pilaster(self, s, p, q, felder, stein="Sandstein", vor_=0.07):
        """Stehende und liegende Werksteinstreifen auf einer Wand: felder [(x0, x1, y0, y1)] über dem Hausfuß"""
        R = Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p))
        for x0, x1, y0, y1 in felder:
            kiste(self.netze[s], stein, R, x0, x1, y0, y1, -vor_ if s < 2 else -0.02, 0.0)

    def feld(self, s, p, q, kontur, stoff, vor_=0.012):
        """Flächiges Muster in anderem Stein auf einer Wand, kontur [(x, y)] gegen den Uhrzeigersinn"""
        R = Rahmen(self.lokal(p), np.asarray(q) - np.asarray(p))
        wand(self.netze[s], stoff, R, kontur[0], kontur[1], kontur[2] if len(kontur) > 2 else (), st(0.42), -vor_)

    # ------------------------------------------------------------------
    def bauen(self):
        for s in range(3):
            for i, (p, q, a) in enumerate(self.fronten):
                self._front(s, p, q, a, i)
            for p, q, a in self._fugen():
                self._fuge(s, p, q, a)
            self._rueck(s)
            self._dach(s)
            for z in self.a.get("zutaten", []):
                z(self, s)
        ring = list(self.umriss.exterior.coords)[:-1]
        if self.umriss.exterior.is_ccw:
            ring = ring[::-1]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            a, b, u = self.lokal(p), self.lokal(q), self.grund(p, q) - 0.5
            self.kollision.vieleck("Putz", [v(a[0], u, a[1]), v(b[0], u, b[1]), v(b[0], self.traufe, b[1]), v(a[0], self.traufe, a[1])], doppelt=True)
        return {"haus_nah": self.netze[0], "haus_mittel": self.netze[1], "haus_fern": self.netze[2], "haus_kollision": self.kollision}


def verteile(x0, x1, n):
    """n Achsen gleichmäßig zwischen x0 und x1"""
    return [x0 + (x1 - x0) * (i + 0.5) / n for i in range(n)]


def R0(R, t):
    """Derselbe Rahmen, um t nach hinten versetzt"""
    N = Rahmen(R.o - R.a * t, R.u)
    return N


def schnitt(o, u, h):
    """Teil einer Öffnung zwischen den Höhen u und h (Türen und Läden reichen durch den Sockel)"""
    x0, x1, y0, y1 = spann(o)
    if y1 <= u + 1e-3 or y0 >= h - 1e-3:
        return None
    if y0 >= u - 1e-3 and y1 <= h + 1e-3:
        return o
    return {"oben": [(x, min(y, h)) for x, y in o["oben"]], "yb": max(y0, u)}


def frei(strecken, weg):
    """Strecken abzüglich der Bereiche weg"""
    for a, b in weg:
        neu = []
        for x0, x1 in strecken:
            if b <= x0 or a >= x1:
                neu.append((x0, x1))
                continue
            if a - x0 > 0.03:
                neu.append((x0, a))
            if x1 - b > 0.03:
                neu.append((b, x1))
        strecken = neu
    return strecken


def auge(n, mat, R, x, y, r, s, vor=0.09):
    """Steinring mit vier Schlusssteinen um ein Rundfenster vom Halbmesser r"""
    k = (24, 12, 8)[s]
    w = [2 * math.pi * i / k for i in range(k + 1)]
    P = lambda q, a, t: R.p(x + q * math.cos(a), y + q * math.sin(a), t)  # noqa: E731
    a_ = r * 1.45
    for a, c in zip(w, w[1:]):
        n.vieleck(mat, [P(r, a, -vor), P(a_, a, -vor), P(a_, c, -vor), P(r, c, -vor)], st(0.5, 0.0), None, R.a)
        if s < 2:
            m = R.u * math.cos((a + c) / 2) + UP * math.sin((a + c) / 2)
            flaeche(n, mat, [P(a_, a, -vor), P(a_, a, 0.0), P(a_, c, 0.0), P(a_, c, -vor)], st(0.5, 0.0), m)
            flaeche(n, mat, [P(r, a, -vor), P(r, a, 0.12), P(r, c, 0.12), P(r, c, -vor)], st(0.4, 0.0, 0.8), -m)
    if s < 2:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q, h = r * 1.3, r * 0.3
            kiste(n, mat, R, x + dx * q - (h if dx == 0 else r * 0.38), x + dx * q + (h if dx == 0 else r * 0.38), y + dy * q - (h if dy == 0 else r * 0.38), y + dy * q + (h if dy == 0 else r * 0.38), -vor - 0.05, 0.0)


def adikula(n, mat, R, x, y, b, h, s, t0=-0.08, t1=0.42):
    """Steinerner Giebelaufsatz: Sockel, Körper mit Ecklisenen und Blendnische, Dreiecksgiebel, Zapfen"""
    hinten = Rahmen(R.p(x + b, 0, t1), -R.u)
    if s == 2:
        k = [(x - b / 2, y), (x + b / 2, y), (x + b / 2, y + h), (x + b / 2 + 0.15, y + h + 0.1), (x, y + h + 0.1 + b * 0.36), (x - b / 2 - 0.15, y + h + 0.1), (x - b / 2, y + h)]
        prisma(n, mat, R, k, t0, t1)
        n.vieleck(mat, [hinten.p(x + b - a, c, 0.0) for a, c in k[::-1]], st(0.5, 0.0), None, -R.a)
        return
    m = b / 2
    kiste(n, mat, R, x - m - 0.10, x + m + 0.10, y, y + 0.16, t0 - 0.10, t1 + 0.10)
    kiste(n, mat, R, x - m, x + m, y + 0.16, y + h, t0, t1)
    for vz in (-1, 1):
        kiste(n, mat, R, x + vz * (m - 0.11) - 0.11, x + vz * (m - 0.11) + 0.11, y + 0.16, y + h, t0 - 0.06, t0)
    o = bogen(x, b * 0.42, y + h * 0.62, y + 0.30, None, 8 if s == 0 else 4)
    l = [(o["oben"][0][0], o["yb"])] + list(o["oben"]) + [(o["oben"][-1][0], o["yb"])]
    n.vieleck(mat, [R.p(p, q, t0 - 0.004) for p, q in l[::-1]], st(0.6, 0.0, 0.55), None, R.a)
    if s == 0:
        for p, q in zip(l[1:-1], l[2:-1]):
            leiste(n, mat, R, q, p, 0.06, t0, 0.05, f=st(0.5, 0.0))
    w = m + 0.17
    kiste(n, mat, R, x - w, x + w, y + h, y + h + 0.12, t0 - 0.16, t1 + 0.12)
    g = [(x - w, y + h + 0.12), (x + w, y + h + 0.12), (x, y + h + 0.12 + w * 0.62)]
    prisma(n, mat, R, g, t0 - 0.10, t1 + 0.08)
    for p, q in ((g[1], g[2]), (g[2], g[0])):
        leiste(n, mat, R, p, q, 0.09, t0 - 0.10, 0.07, f=st(0.55, 0.0))
    for k, t in (([(x - w, y + h), (x + w, y + h), (x + w, y + h + 0.12), g[2], (x - w, y + h + 0.12)], 0.1), ([(x - m, y), (x + m, y), (x + m, y + h), (x - m, y + h)], 0.0)):
        n.vieleck(mat, [hinten.p(x + b - a, c, -t) for a, c in k[::-1]], st(0.5, 0.0), None, -R.a)
    aufsatz(n, mat, R, x, g[2][1] - 0.05, (t0 + t1) / 2, "zapfen", s)


def aufsatz(n, mat, R, x, y, t, form, s):
    """Bekrönung auf Giebeln: kugel, zapfen, haube (gerundeter Aufsatz) oder spitz"""
    if form in ("kugel", "zapfen"):
        if s < 2:
            from bau import dreh
            c = R.p(x, 0, t)
            prof = [(0.15, y), (0.10, y + 0.14), (0.19, y + 0.32), (0.13, y + 0.48), (0.0, y + 0.54)] if form == "kugel" else [(0.17, y), (0.08, y + 0.16), (0.17, y + 0.30), (0.19, y + 0.44), (0.12, y + 0.68), (0.0, y + 0.92)]
            dreh(n, mat, (c[0], c[2]), prof, 8 if s == 0 else 5)
        return
    b, h = (0.62, 0.95) if form == "haube" else (0.5, 0.8)
    k = 8 if s == 0 else 4
    if form == "haube":
        kontur = [(x - b, y), (x + b, y), (x + b, y + h * 0.35)] + [(x + (b - 0.08) * math.cos(a), y + h * 0.45 + h * 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, k + 1)] + [(x - b, y + h * 0.35)]
    else:
        kontur = [(x - b, y), (x + b, y), (x, y + h)]
    prisma(n, mat, R, kontur, t - 0.30, t + 0.30)
    hinten = Rahmen(R.p(x, 0, t + 0.30), -R.u)
    n.vieleck(mat, [hinten.p(x - a, h_, 0.0) for a, h_ in kontur[::-1]], st(0.5, 0.0), None, -R.a)
