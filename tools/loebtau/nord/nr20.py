"""Eckhäuser an der Kreuzung Grumbacher Straße / Burgkstraße -> godot/assets/models/loebtau/nord/haus_<kennung>.glb, modelle_ecke.json, manifest_ecke.json

  nr20.py <karte/tiles> [Kennung ...]

Grumbacher Straße 20 (Hse4): Grundriss aus dem LoD2, Höhen und Dachform aus dem Oberflächenmodell DOM1, Gliederung, Farben und Dachfenster aus den
Orthophotos der Stadt Dresden und des GeoSN (2003 bis 2026), Schieferdach und gelbe Wand dazu auf zwei Fotos bei Wikimedia Commons. Kein freies Foto zeigt
die Straßenfronten. Die Fensterachsen der Südseite und des Eckfelds sind aus Luftbildern gemessen. Fensterteilung, Gewände, Sockel, Haustür und die Achsen zur Burgkstraße sind ANNAHMEN (Liste in QUELLEN).
"""
import json
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.dirname(os.path.dirname(HIER)))
sys.path.insert(0, os.path.join(HIER, "..", "..", "blender", "stadtteile"))
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import lod2_parts as lp  # noqa: E402
from bau import UP, eck, gelaender, leibung, leiste, umlauf, wand  # noqa: E402
from haus import Haus, R0, Rahmen, flaeche, gewaende, kiste, oeffnung, scheibe, spann, st, verteile  # noqa: E402
from lib import eins, kasten_profil, schreibe, v  # noqa: E402
from neubau import karte  # noqa: E402

ZIEL = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "loebtau", "nord")
HAEUSER = {}


def haus(kurz, kachel="408_5654", **angaben):
    def nimm(fn):
        HAEUSER[kurz] = (kachel, angaben, fn)
        return fn
    return nimm


def e(x, **k):
    return {"x": x, **k}


def d(x, **k):
    return {"x": x, "doppel": True, **k}


# ---------------------------------------------------------------------------------------------------------------- Bauteile
def linie(p, q, aussen):
    """Gerade p-q um aussen Meter nach außen verschoben: (Punkt, Richtung)"""
    p, u = np.asarray(p, float), np.subtract(q, p) / math.dist(p, q)
    return p + np.array([-u[1], u[0]]) * aussen, u


def schnittpunkt(a, b):
    t = np.linalg.solve(np.array([a[1], -b[1]]).T, b[0] - a[0])
    return a[0] + a[1] * t[0]


def hoch(p, y):
    return v(p[0], y, p[1])


def kranz(h, s, zug, y, stein, vor_=0.42):
    """Traufgesims mit Rinne wie Haus.traufgesims, die freien Enden sind geschlossen"""
    h.traufgesims(s, zug, y, stein, vor_)
    if s == 2:
        return
    kopf = h.gesims_(y, vor_) if hasattr(h, "gesims_") else [(0.0, y - 0.62), (0.05, y - 0.60), (0.05, y - 0.34), (0.16, y - 0.26), (vor_ - 0.06, y - 0.17), (vor_, y - 0.04)]
    prof = [*kopf, (vor_ + 0.10, y + 0.02), (vor_ + 0.12, y + 0.12), (0.0, y + 0.12)]
    for p, u in ((zug[0], np.subtract(zug[1], zug[0])), (zug[-1], np.subtract(zug[-1], zug[-2]))):
        R = Rahmen(h.lokal(p), u)
        vz = -1 if p is zug[0] else 1
        flaeche(h.netze[s], stein, [R.p(0, b, -a) for a, b in prof], st(0.5, 0.0, 0.85), R.u * vz)


def fallrohr(h, s, p, q, x, y0, y1, vor_=0.11):
    """Regenfallrohr vor der Front p-q, oben zur Rinne gekröpft, unten mit Standrohr"""
    n, R, stoff = h.netze[s], Rahmen(h.lokal(p), np.subtract(q, p)), getattr(h, "rinne_", "Rinne")
    if s == 2:
        return
    oben = [R.p(x, y1 + 0.02, -0.46), R.p(x, y1 - 0.18, -0.44), R.p(x, y1 - 0.72, -vor_)] if s == 0 else [R.p(x, y1 - 0.6, -vor_)]
    n.rohr(stoff, [*oben, R.p(x, y0 + 1.1, -vor_)], 0.052, 8 if s == 0 else 4, enden=False)
    n.rohr("Eisengrau", [R.p(x, y0 + 1.2, -vor_), R.p(x, y0 - 0.3, -vor_)], 0.062, 8 if s == 0 else 4)
    if s == 0:
        for y in np.arange(y0 + 1.9, y1 - 1.0, 2.2):
            n.rohr(stoff, [R.p(x, y, -vor_), R.p(x, y + 0.05, -vor_)], 0.064, 8, enden=False)
            n.stab(stoff, R.p(x, y + 0.025, 0.0), R.p(x, y + 0.025, -vor_), kasten_profil(0.02, 0.02))


def dachfenster(n, s, m, u, w, b, l, ueber=0.07, key=0.5, stoff="Gittergrau"):
    """Liegendes Dachfenster: m Mitte auf der Dachfläche, u waagerecht, w bergauf, b x l außen"""
    m, u, w = np.asarray(m, float), eins(u), eins(w)
    a = np.cross(u, w)
    if s == 2:
        n.vieleck("GlasHaus", [m + a * 0.03 + u * i * b / 2 + w * j * l / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (1, 0, key, 0.2), [(0, 0), (b, 0), (b, l), (0, l)], a)
        return
    r = 0.09
    for i, j, x, y in ((0, -1, b, r), (0, 1, b, r), (-1, 0, r, l - 2 * r), (1, 0, r, l - 2 * r)):
        n.quader(stoff, m + a * (ueber / 2 - 0.05) + u * i * (b - r) / 2 + w * j * (l - r) / 2, (x, y, ueber + 0.10), u, w, st(0.35, 0.0), ohne=("-z",))
    bi, li = b / 2 - r, l / 2 - r
    n.vieleck("GlasHaus", [m + a * (ueber - 0.025) + u * i * bi + w * j * li for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (1, 0, key, 0.2), [(-bi, -2 * li), (bi, -2 * li), (bi, 0), (-bi, 0)], a)


def rundgaube(h, s, p, q, x, y0, b=1.10, fh=0.78, t=0.0, tief=1.3, putz="PutzHell", steig=0.50):
    """Niedrige Gaube mit flachem Bogen über der Front p-q, y0 = Brüstung über dem Hausfuß. Das Dach steigt nach hinten an und läuft im Eckdach aus"""
    n = h.netze[s]
    R = R0(Rahmen(h.lokal(p), np.subtract(q, p)), t)
    w, ks, oben, k = b / 2 + 0.25, y0 + fh * 0.45, y0 + fh + 0.16, (12, 6, 4)[s]
    kontur = [(x + w * math.cos(a), ks + (oben - ks) * math.sin(a)) for a in np.linspace(math.pi, 0, k + 1)]
    kontur[0], kontur[-1] = (x - w, ks), (x + w, ks)
    o = oeffnung(x, b, y0, y0 + fh, "korb")
    wand(n, putz, R, [(x - w, y0 - 0.35), (x + w, y0 - 0.35)], kontur, [o], st(0.42, 0.0))
    if s < 2:
        leibung(n, putz, R, o, 0.12, st(0.35, 0.0, 0.8))
        kiste(n, "Sandstein", R, x - b / 2 - 0.06, x + b / 2 + 0.06, y0 - 0.07, y0, -0.06, 0.0)
    scheibe(n, R, o, s, "Fensterweiss", (x, h.ort[0], y0), tief=0.12 if s < 2 else -0.003)
    auf = steig * (tief + 0.10)
    for vz in (-1, 1):
        flaeche(n, "Schiefer", [R.p(x + vz * w, y0 - 0.35, 0.0), R.p(x + vz * w, y0 - 0.35, tief), R.p(x + vz * w, ks + auf, tief), R.p(x + vz * w, ks, 0.0)], st(0.45, 0.0), R.u * vz)
    dach = [(x + (a - x) * 1.07, c + 0.05) for a, c in kontur]
    for (a, c), (e_, f) in zip(dach, dach[1:]):
        nn = R.u * (c - f) + UP * (e_ - a)
        flaeche(n, "Schiefer", [R.p(a, c, -0.10), R.p(e_, f, -0.10), R.p(e_, f + auf, tief), R.p(a, c + auf, tief)], st(0.4, 0.0), nn)
        if s < 2:
            flaeche(n, "Blechgrau", [R.p(a, c, -0.10), R.p(e_, f, -0.10), R.p(x + (e_ - x) * 0.93, f - 0.08, -0.10), R.p(x + (a - x) * 0.93, c - 0.08, -0.10)], st(0.4, 0.0), R.a)
            flaeche(n, "Blechgrau", [R.p(x + (a - x) * 0.93, c - 0.08, -0.10), R.p(x + (e_ - x) * 0.93, f - 0.08, -0.10), R.p(x + (e_ - x) * 0.93, f - 0.08, 0.0), R.p(x + (a - x) * 0.93, c - 0.08, 0.0)], st(0.4, 0.0, 0.7), -nn)


ZIFFERN = {"2": [(.12, .78), (.30, .98), (.70, .98), (.88, .76), (.80, .52), (.12, .02), (.90, .02)], "0": [(.5, .98), (.16, .80), (.10, .5), (.16, .20), (.5, .02), (.84, .20), (.90, .5), (.84, .80), (.5, .98)],
           "3": [(.12, .90), (.5, .99), (.85, .78), (.45, .53), (.88, .27), (.5, .01), (.10, .12)]}


def hausnummer(n, s, R, text, x, y, breit=0.24, hoch_=0.20):
    """Emailschild mit Ziffern"""
    if s == 2:
        return
    kiste(n, "Fensterweiss", R, x - breit / 2, x + breit / 2, y - hoch_ / 2, y + hoch_ / 2, -0.022, 0.0)
    if s:
        return
    z = 0.075
    for i, c in enumerate(text):
        x0 = x + (i - len(text) / 2) * (z + 0.022) + 0.011
        for (a, b), (c_, d_) in zip(ZIFFERN[c], ZIFFERN[c][1:]):
            n.stab("Schildschwarz", R.p(x0 + a * z, y - 0.062 + b * 0.124, -0.024), R.p(x0 + c_ * z, y - 0.062 + d_ * 0.124, -0.024), kasten_profil(0.017, 0.006), R.a)


def kellerfenster(h, s, p, q, achsen, y0=0.18, y1=0.50, b=0.62):
    """Kleine vergitterte Öffnungen im Sockel"""
    if s:
        return
    n, R = h.netze[s], Rahmen(h.lokal(p), np.subtract(q, p))
    for x in achsen:
        n.vieleck("Schildschwarz", [R.p(x - b / 2, y0, -0.004), R.p(x + b / 2, y0, -0.004), R.p(x + b / 2, y1, -0.004), R.p(x - b / 2, y1, -0.004)], st(0.5, 0.0), None, R.a)
        for a, c in (((x - b / 2, y0), (x + b / 2, y0)), ((x + b / 2, y0), (x + b / 2, y1)), ((x + b / 2, y1), (x - b / 2, y1)), ((x - b / 2, y1), (x - b / 2, y0))):
            leiste(n, "Sockelstein", R, a, c, 0.09, 0.0, 0.03, f=st(0.55, 0.0))
        for i in range(1, 6):
            n.stab("Gusseisen", R.p(x - b / 2 + b * i / 6, y0, -0.015), R.p(x - b / 2 + b * i / 6, y1, -0.015), kasten_profil(0.012, 0.012), enden=False)


# ---------------------------------------------------------------------------------------------------- Grumbacher Straße 20
# Grundriss (LoD2), von außen links nach rechts
HOF_N = [(-2338.18, 315.08), (-2342.74, 316.11)]
WEST = [(-2342.74, 316.11), (-2340.41, 326.46)]
SUED = [(-2340.41, 326.46), (-2328.31, 323.72)]
ECK_S = [(-2328.28, 323.86), (-2324.74, 323.10)]
SCHRAEGE = [(-2324.74, 323.10), (-2323.08, 320.12)]
ECK_O = [(-2323.08, 320.12), (-2323.86, 316.79)]
OST = [(-2324.10, 316.84), (-2326.02, 308.70)]
NORDFELD = [(-2325.64, 308.61), (-2326.53, 304.88)]
NORD = [(-2326.53, 304.88), (-2340.37, 308.25)]
HOF_W = [(-2339.85, 308.12), (-2338.18, 315.08)]
ERKER = [(-2324.62, 322.93), (-2323.68, 323.56), (-2322.09, 321.03), (-2323.26, 320.30)]

T20 = 14.66                                       # Traufe: Ausgleich aus DOM1 (Dachhaut über der Wand 15,1 bis 15,3) und Foto von 2019 mit eingepasster Kamera, das LoD2 mit 12,45 misst zu niedrig
STOCK = (0.80, 4.25, 7.60, 11.00)                 # Fußböden: aus den Fensterlagen der Luftbilder 2018 und 2025, Gurtgesims und oberstem Balkon
KNICK, FIRST = 18.0, 18.6                         # Ende des Steildachs und First des flachen Oberteils (DOM1)
FUSS = 14.70
SCHULTER = 15.15                                  # Über der Rinne liegt ein flacheres helles Blechband, erst darüber beginnt der steile Schiefer (Luftbilder 2015 bis 2025, Foto 2019)

# Achsen je Front in Metern von links. Süd: Luftbilder 2018 und 2025 (links ein breites Doppelfenster). West: Foto 2019 und Luftbild 2012. Ost ist ANNAHME nach dem Achsabstand der Südfront
FENSTER = {"sued": [2.3, 5.05, 7.1, 9.2, 11.3], "ost": verteile(0.1, 8.25, 4), "west": (7.15,), "breite": 1.02}
# ANNAHME: Haustür in der Schräge unter dem Erker. In den Eckfeldern daneben sitzen breite Fenster mit Brüstung, der Garten vor der Südwand hat keinen Weg


def flaechen20(h):
    """Eckpunkte des Dachs in lokalen Koordinaten"""
    L = lambda f, a: linie(h.lokal(f[0]), h.lokal(f[1]), a)                                  # noqa: E731
    aus, inn = 0.40, {"hn": 0.9, "w": 1.6, "s": 1.6, "o": 1.6, "hw": 2.2}
    ring = [("hn", HOF_N), ("w", WEST), ("s", SUED), ("o", OST), ("n", NORD), ("hw", HOF_W)]
    A = {k: L(f, {"n": 0.0, "hw": 0.78}.get(k, aus)) for k, f in ring}
    M = {k: L(f, -1.0 if k == "hw" else 0.0) for k, f in ring}                               # am Hofflügel liegt das Blech 1 m tief über dem Vorbau
    K = {k: L(f, 0.0 if k == "n" else -inn[k]) for k, f in ring}
    E = {}
    for (a, _), (b, _) in zip(ring, ring[1:] + ring[:1]):
        E[a + b] = (hoch(schnittpunkt(A[a], A[b]), FUSS), hoch(schnittpunkt(K[a], K[b]), KNICK), hoch(schnittpunkt(M[a], M[b]), SCHULTER))
    lot = lambda f, x, t: h.lokal(np.asarray(f[0]) + np.subtract(f[1], f[0]) / math.dist(*f) * x) + (L(f, t)[0] - L(f, 0)[0])  # noqa: E731
    P = {"s0": hoch(lot(SUED, math.dist(*SUED) - 0.02, aus), FUSS), "s1": hoch(lot(SUED, math.dist(*SUED) - 0.02, -inn["s"]), KNICK),
         "o0": hoch(lot(OST, 0.02, aus), FUSS), "o1": hoch(lot(OST, 0.35, -inn["o"]), KNICK), "s2": hoch(lot(SUED, math.dist(*SUED) - 0.02, 0.0), SCHULTER), "o2": hoch(lot(OST, 0.02, 0.0), SCHULTER)}
    x = (L(ECK_S, aus), L(SCHRAEGE, aus), L(ECK_O, aus))
    P["qa"], P["qb"], P["qc"], P["qd"] = (hoch(p, FUSS) for p in (lot(ECK_S, 0.0, aus), schnittpunkt(x[0], x[1]), schnittpunkt(x[1], x[2]), lot(ECK_O, math.dist(*ECK_O), aus)))
    # Eckdach: steiler Schieferkranz bis zum Knick, darüber eine flachere Blechpyramide (Knicklinie und Spitze aus den Luftbildern 2018 und 2025, Höhen aus dem DOM1)
    lo = math.dist(*ECK_O)
    m, k = (L(ECK_S, 0.0), L(SCHRAEGE, 0.0), L(ECK_O, 0.0)), (L(ECK_S, -1.1), L(SCHRAEGE, -1.1), L(ECK_O, -1.1))
    P["ma"], P["mb"], P["mc"], P["md"] = (hoch(p, SCHULTER) for p in (lot(ECK_S, 0.0, 0.0), schnittpunkt(m[0], m[1]), schnittpunkt(m[1], m[2]), lot(ECK_O, lo, 0.0)))
    P["ka"], P["kb"], P["kc"], P["kd"] = (hoch(p, 17.35) for p in (lot(ECK_S, 1.05, -1.1), schnittpunkt(k[0], k[1]), schnittpunkt(k[1], k[2]), lot(ECK_O, lo - 1.05, -1.1)))
    P["spitze"] = hoch(h.lokal((-2326.35, 320.5)), 19.5)
    P["b"] = hoch(h.lokal((-2328.3, 319.6)), 18.3)
    P["r1"], P["r2"] = hoch(h.lokal((-2336.4, 320.1)), FIRST), hoch(h.lokal((-2330.9, 318.85)), FIRST)
    P["r3"] = (E["on"][1] + E["nhw"][1]) / 2
    P["r3"][1] = FIRST
    return E, P


class Nr20(Haus):
    rinne_ = "Gittergrau"                         # helle Zinkrinne: Fotos von 2015 und 2019

    @staticmethod
    def gesims_(y, vor_):
        return [(0.0, y - 0.36), (0.05, y - 0.34), (0.05, y - 0.25), (vor_ - 0.06, y - 0.15), (vor_, y - 0.05)]

    def traufgesims(self, s, zug, y, stein="Sandstein", vor_=0.42, rinne=True):
        """Schlankes Kastengesims: Im Foto von 2019 beginnt die Wand keine 0,4 m unter der Rinne"""
        ring, g = [self.lokal(p) for p in zug], self.gesims_(y, vor_)
        prof = [*g, (vor_, y), (0.0, y + 0.06), (-0.4, y + 0.25)]
        umlauf(self.netze[s], stein, ring, prof if s < 2 else [prof[0], prof[2], prof[4], prof[6]], st(0.5, 0.0, 0.9), offen=True)
        if rinne and s < 2:
            umlauf(self.netze[s], self.rinne_, ring, [(vor_ - 0.02, y), (vor_ + 0.10, y + 0.02), (vor_ + 0.12, y + 0.12), (vor_ - 0.02, y + 0.12)], st(0.4, 0.0), offen=True)

    def _dach(self, s):
        n = self.netze[s]
        E, P = flaechen20(self)
        self.dach_ = []

        def stein(mat, *p, f=None):
            flaeche(n, mat, p, f or st(0.42, 1.0), UP)
            for i in range(1, len(p) - 1):
                self.dach_.append((p[0], p[i], p[i + 1]))
                if s == 0:
                    flaeche(self.kollision, "Putz", [p[0], p[i], p[i + 1]], st(), UP)

        # Blechband an der Traufe, darüber Steildach aus Schiefer
        SW, OA = (P["s0"], P["s1"], P["s2"]), (P["o0"], P["o1"], P["o2"])
        for a, b in ((E["hnw"], E["ws"]), (E["ws"], SW), (OA, E["on"]), (E["nhw"], E["hwhn"]), (E["hwhn"], E["hnw"])):
            stein("Blechgrau", a[0], b[0], b[2], a[2])
            stein("Schiefer", a[2], b[2], b[1], a[1])
        # Oberes Dach: Bahnen laufen gleich mit dem First
        for first, stuecke in (((P["r1"], P["r2"]), ((P["r1"], E["ws"][1], P["r2"]), (E["ws"][1], P["s1"], P["r2"]), (P["s1"], P["b"], P["r2"]), (P["r1"], P["r2"], E["hwhn"][1]), (P["r1"], E["hwhn"][1], E["hnw"][1]))),
                               ((P["r2"], P["r3"]), ((P["r2"], P["b"], P["o1"]), (P["r2"], P["o1"], E["on"][1]), (P["r2"], E["on"][1], P["r3"]), (P["r2"], P["r3"], E["nhw"][1]), (P["r2"], E["nhw"][1], E["hwhn"][1]))),
                               ((E["hnw"][1], E["ws"][1]), ((P["r1"], E["hnw"][1], E["ws"][1]),))):
            u = eins(first[1] - first[0])
            q = np.cross(UP, u)
            for p in stuecke:
                p = list(p)
                if np.cross(p[1] - p[0], p[2] - p[0])[1] < 0:
                    p = p[::-1]
                n.vieleck("Blech", p, st(0.45, 1.0), [(float(w @ q), float(w @ u)) for w in p])
                self.dach_.append(tuple(p))
                if s == 0:
                    flaeche(self.kollision, "Putz", p, st(), UP)
        # Eckdach
        for p in (("qa", "qb", "mb", "ma"), ("qb", "qc", "mc", "mb"), ("qc", "qd", "md", "mc"), ("ka", "kb", "spitze"), ("kb", "kc", "spitze"), ("kc", "kd", "spitze"), ("ka", "spitze", "s1"), ("kd", "o1", "spitze")):
            stein("Blechgrau", *(P[k] for k in p), f=st(0.35, 0.0))
        for p in (("ma", "mb", "kb", "ka"), ("mb", "mc", "kc", "kb"), ("mc", "md", "kd", "kc"), ("ma", "ka", "s1"), ("md", "o1", "kd")):
            stein("Schiefer", *(P[k] for k in p))
        for p in (("spitze", "b", "s1"), ("spitze", "o1", "b")):
            stein("Blech", *(P[k] for k in p), f=st(0.35, 0.0))
        for p, a in ((("s0", "qa", "ma", "s2"), v(-1, 0.3, 0)), (("s2", "ma", "s1"), v(-1, 0.3, 0)), (("o0", "qd", "md", "o2"), v(0, 0.3, -1)), (("o2", "md", "o1"), v(0, 0.3, -1))):
            flaeche(n, "Blechgrau", [P[k] for k in p], st(0.4, 0.0), a)
        # Brandwand zum Nachbarn
        ao, ko, kw, aw = E["on"][0], E["on"][1], E["nhw"][1], E["nhw"][0]
        N = np.cross(aw - ao, UP)
        wo, ww = self.lokal(NORD[0]), self.lokal(HOF_W[0])
        N, mo, mw = N if N[2] < 0 else -N, E["on"][2], E["nhw"][2]
        flaeche(n, "Putz", [hoch(wo, T20 + 0.06), hoch(ww, T20 + 0.06), aw, mw, mo, ao], st(0.55, 0.0), N)
        flaeche(n, "Putz", [mw, kw, P["r3"], ko, mo], st(0.55, 0.0), N)
        if s == 2:
            return
        # Grate, Knickabschluss, Ortgang
        for mat, z in (("Schiefergrat", (E["hnw"][2], E["hnw"][1])), ("Schiefergrat", (E["ws"][2], E["ws"][1])), ("Schiefergrat", (P["mb"], P["kb"])), ("Schiefergrat", (P["mc"], P["kc"])), ("Schiefergrat", (P["ma"], P["ka"])),
                       ("Schiefergrat", (P["md"], P["kd"])), ("Blechgrau", (P["ka"], P["kb"], P["kc"], P["kd"])), ("Blechgrau", (P["kb"], P["spitze"])), ("Blechgrau", (P["kc"], P["spitze"])), ("Blechgrau", (P["ka"], P["spitze"])), ("Blechgrau", (P["kd"], P["spitze"]))):
            for a, b in zip(z, z[1:]):
                n.rohr(mat, [a, b], 0.045, 6 if s == 0 else 4, enden=False)
        for z in ([E["hwhn"][1], E["hnw"][1], E["ws"][1], P["s1"]], [P["o1"], E["on"][1]], [E["nhw"][1], E["hwhn"][1]]):
            n.zug("Schiefergrat", z, kasten_profil(0.16, 0.09), UP, farbe=st(0.4, 0.0))
        n.zug("Gittergrau", [ao, mo, ko, P["r3"], kw, mw, aw], kasten_profil(0.30, 0.07), UP, farbe=st(0.4, 0.0))
        # Schneefang über der Rinne
        for a, b in ((E["hnw"][2:0:-1], E["ws"][2:0:-1]), (E["ws"][2:0:-1], SW[2:0:-1]), (OA[2:0:-1], E["on"][2:0:-1])):
            p, q = a[0] + (a[1] - a[0]) * 0.05, b[0] + (b[1] - b[0]) * 0.05
            u, w = eins(b[0] - a[0]), eins((a[1] - a[0]) - eins(b[0] - a[0]) * ((a[1] - a[0]) @ eins(b[0] - a[0])))
            m = np.cross(u, w)
            for y in ((0.10, 0.22) if s == 0 else (0.18,)):
                n.rohr("Eisengrau", [p + m * y, q + m * y], 0.016, 4, enden=False)
            if s == 0:
                k = max(2, int(np.linalg.norm(q - p) / 0.95))
                for i in range(k + 1):
                    c = p + (q - p) * i / k
                    n.stab("Eisengrau", c - m * 0.02, c + m * 0.26, kasten_profil(0.03, 0.012), u, enden=False)

    def dachhoehe(self, x, z):
        """Höhe der Dachhaut an einer Stelle in Spielkoordinaten"""
        q = self.lokal((x, z))
        best = None
        for a, b, c in self.dach_:
            M = np.array([[b[0] - a[0], c[0] - a[0]], [b[2] - a[2], c[2] - a[2]]])
            if abs(np.linalg.det(M)) < 1e-9:
                continue
            r, t = np.linalg.solve(M, q - np.array([a[0], a[2]]))
            if r > -1e-6 and t > -1e-6 and r + t < 1 + 1e-6:
                y = a[1] + r * (b[1] - a[1]) + t * (c[1] - a[1])
                best = y if best is None else max(best, y)
        return best


@haus("Hse4", hn="20", klasse=Nr20, traufe=T20, ring=[*HOF_N, *WEST[1:], SUED[1], *ECK_S, SCHRAEGE[1], *ECK_O[1:], *OST, *NORDFELD, (-2340.37, 308.25), (-2339.72, 310.93), (-2339.28, 311.72), (-2338.96, 311.65)])
def grumbacher20(h):
    """Grumbacher Straße 20, Ecke Burgkstraße: gelb verputztes Mietshaus um 1900 mit hell abgesetzter Ecke, Eckerker mit Austritt, Zeltdach über der Ecke und Schieferdach"""
    G, H = "PutzSonne", "PutzHell"
    A = dict(sockel=0.75, stein="Sandstein", rahmen="Fensterweiss", tuer="Holztuer", b=FENSTER["breite"], oben=T20, baender=[(3.98, 0.24, 0.10)], reihen=[
        dict(y=STOCK[0], stoff=H, br=0.90, fh=1.95, gw=0.15), dict(y=STOCK[1], stoff=G, br=0.78, fh=1.95, gw=0.15), dict(y=STOCK[2], stoff=G, br=0.78, fh=1.95, gw=0.15), dict(y=STOCK[3], stoff=G, br=0.72, fh=1.65, gw=0.13)])
    hell = {**A, "reihen": [{**r, "stoff": H} for r in A["reihen"]]}
    austritt = {g: dict(art="e", b=1.55, br=0.08, fh=2.45, gewaende=None) for g in (1, 2)} | {3: dict(b=1.55, br=0.08, fh=2.2, gewaende=None)}
    h.front(*HOF_N, {**hell, "baender": [], "achsen": [e(1.3), e(3.3)]})
    h.front(*WEST, {**A, "achsen": [e(2.95, je={**austritt}), *[e(x) for x in FENSTER["west"]]]})
    h.front(*SUED, {**A, "achsen": [d(FENSTER["sued"][0], b=0.78), *[e(x) for x in FENSTER["sued"][1:]]]})
    ls, lk, lo = math.dist(*ECK_S), math.dist(*SCHRAEGE), math.dist(*ECK_O)
    breit = lambda x: {0: dict(art="d", x=x, b=0.86, br=0.45, fh=2.2)}      # noqa: E731  breites Fenster im Erdgeschoss (Luftbilder 2018, 2025)
    h.front(*ECK_S, {**hell, "achsen": [e(1.5, b=1.15, je=breit(1.9))]})
    h.front(*SCHRAEGE, {**hell, "achsen": [e(lk / 2, je={0: dict(art="tuer", b=1.2, bis=2.95, gw=0.18), 1: dict(art="-"), 2: dict(art="-"), 3: dict(b=1.3, br=0.48, fh=1.92)})]})
    h.front(*ECK_O, {**hell, "achsen": [e(lo - 1.5, b=1.15, je=breit(lo - 1.9))]})
    h.front(*OST, {**A, "achsen": [e(x) for x in FENSTER["ost"]]})
    h.front(*NORDFELD, {**A, "achsen": [d(math.dist(*NORDFELD) / 2, b=0.78)]})

    def gesimse(h, s):
        kranz(h, s, [HOF_N[0], HOF_N[1], WEST[1], SUED[1]], T20, "Sandstein")
        kranz(h, s, [ECK_S[0], ECK_S[1], SCHRAEGE[1], ECK_O[1]], T20, "Sandstein")
        kranz(h, s, OST, T20, "Sandstein")
        kranz(h, s, NORDFELD, T20, "Sandstein")
        hof = [(-2340.37, 308.25), (-2338.67, 315.19)]                                    # gerade Traufe vor dem geknickten Hofflügel
        kranz(h, s, hof, T20 - 0.10, "Sandstein", 0.30)      # tiefer als die übrigen, das Blech fällt hier flach darüber hinweg
        n = h.netze[s]
        flaeche(n, H, [hoch(h.lokal(p), T20 - 0.45) for p in (*hof, HOF_N[0], (-2339.28, 311.72), (-2339.72, 310.93))], st(0.45, 0.0, 0.7), -UP)

    def erker(h, s):
        """Eckerker über dem Erdgeschoss, zwei Geschosse hoch, darauf der Austritt"""
        n, y0, y1 = h.netze[s], 3.72, 11.30
        B = [np.asarray(p, float) for p in ERKER]
        Z = list(zip(B, B[1:]))
        for i, (p, q) in enumerate(Z):
            R, L = Rahmen(h.lokal(p), q - p), math.dist(p, q)
            lo = [eck(L / 2 + k * 0.68 - 0.46, L / 2 + k * 0.68 + 0.46, STOCK[g] + 0.78, STOCK[g] + 2.8) for g in (1, 2) for k in (-1, 1)] if i == 1 else []
            wand(n, H, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], lo, st(0.36, 0.0))
            for j in (0, 2) if lo else ():
                gewaende(n, R, lo[j:j + 2], "Sandstein", s, 0.13)
            for o in lo:
                if s < 2:
                    leibung(n, "Sandstein", R, o, 0.20, st(0.35, 0.0, 0.78), -0.045)
                scheibe(n, R, o, s, "Fensterweiss", (round(spann(o)[0], 1), y0, o["yb"]), tief=0.155 if s < 2 else 0.0)
            # Kehle unter dem Erker: läuft schräg zur Hauswand zurück
            m = h.lokal((B[0] + B[3]) / 2)
            u0 = [h.lokal(p), h.lokal(q)]
            wa = np.subtract(h.lokal(B[3]), h.lokal(B[0])) / math.dist(B[0], B[3])
            unten = [m + wa * ((x - m) @ wa) * 0.86 for x in u0]
            k = 5 if s == 0 else 2
            for a in range(k if s < 2 else 1):
                f0, f1 = (a / k, (a + 1) / k) if s < 2 else (0.0, 1.0)
                r = [[u0[j] + (unten[j] - u0[j]) * math.sin(f * math.pi / 2) for j in (0, 1)] for f in (f0, f1)]
                y = [y0 - 0.62 * (1 - math.cos(f * math.pi / 2)) for f in (f0, f1)]
                flaeche(n, H, [hoch(r[0][0], y[0]), hoch(r[0][1], y[0]), hoch(r[1][1], y[1]), hoch(r[1][0], y[1])], st(0.45, 0.0, 0.7), R.a - UP)
        ring = [h.lokal(p) for p in B]
        gurt = [(0.0, 3.98), (0.10, 3.98), (0.10, 4.13), (0.17, 4.13), (0.17, 4.22), (0.0, 4.24)]
        kopf = [(0.0, 11.02), (0.06, 11.05), (0.06, 11.18), (0.18, 11.28), (0.18, 11.40), (0.0, 11.43)]
        for prof in (gurt, kopf):
            umlauf(n, "Sandstein", ring, prof if s < 2 else [prof[0], prof[2], prof[4], prof[5]], st(0.5, 0.0, 0.9), offen=True)
        flaeche(n, "Stufe", [hoch(p, 11.42) for p in ring], st(0.5, 0.0), UP)
        # Brüstung: im Luftbild dunkel bis braun. Gitter mit Sichtschutz (Bauart ANNAHME)
        inn = [ring[0], ring[1] + (ring[3] - ring[1]) * 0.03, ring[2] + (ring[0] - ring[2]) * 0.03, ring[3]]
        P = [hoch(p, 11.42) for p in inn]
        if s < 2:
            gelaender(n, "Gusseisen", P, 1.0, 1.5, 0.0, s, (1.0,), 0.02)
        for a, b in zip(P, P[1:]):
            for q in ([a, b], [b, a]):
                n.vieleck("Holzdunkel", [q[0] + UP * 0.14, q[1] + UP * 0.14, q[1] + UP * 0.93, q[0] + UP * 0.93], st(0.5, 0.0))
            if s == 0:
                k = int(np.linalg.norm(b - a) / 0.14)
                for i in range(k):
                    c = a + (b - a) * (i + 0.5) / k
                    n.quader("Holzdunkel", c + UP * 0.535, (0.115, 0.79, 0.035), eins(b - a), UP, st(0.5, 0.0))

    def dach(h, s):
        n = h.netze[s]
        # Liegende Fenster im Steildach (Luftbild ab 2024): Front, Achsen, Lage im Hang (0 Traufe, 1 Knick), Breite, Länge
        E, P = flaechen20(h)
        for f, (a, b), liste in ((SUED, (E["ws"][2:0:-1], (P["s2"], P["s1"])), [(x, 0.50, 0.70, 1.05) for x in (2.6, 5.7, 8.1, 10.6)]),
                                 (OST, ((P["o2"], P["o1"]), E["on"][2:0:-1]), [(x, 0.52, 0.80, 1.42) for x in (4.0, 7.1, 9.8)]),
                                 (WEST, (E["hnw"][2:0:-1], E["ws"][2:0:-1]), [(2.8, 0.52, 0.70, 1.05), (4.2, 0.52, 0.94, 1.42), (5.2, 0.52, 0.94, 1.42), (8.2, 0.52, 0.70, 1.05)])):
            u = eins(b[0] - a[0])
            w = a[1] - a[0]
            w = w - u * (w @ u)
            p0 = hoch(h.lokal(f[0]), 0)
            fu = a[0] + u * ((p0 - a[0]) @ u - 0.0)
            for i, (x, t, br, l) in enumerate(liste):
                dachfenster(n, s, fu + u * x + w * t, u, w, br, l, key=(0.3 + 0.37 * i) % 1.0)
        # Fenster im flachen Oberteil
        for f, x, z, br, l in ((OST, -2334.7, 310.0, 0.94, 1.18), (OST, -2334.4, 311.9, 0.94, 1.18), (OST, -2333.3, 316.0, 0.94, 1.18), (SUED, -2336.1, 319.0, 1.34, 1.18), (SUED, -2334.4, 318.6, 0.94, 1.18)):
            u = np.subtract(f[1], f[0]) / math.dist(*f)
            uu, q = v(u[0], 0, u[1]), np.array([-u[1], u[0]])
            y = [h.dachhoehe(x + q[0] * k, z + q[1] * k) for k in (-0.4, 0.4)]
            w = v(-q[0] * 0.8, y[0] - y[1], -q[1] * 0.8)
            dachfenster(n, s, hoch(h.lokal((x, z)), h.dachhoehe(x, z)), uu, w, br, l, 0.20, (x * 0.37) % 1.0)
        # Schornsteine
        ua = eins(v(*np.insert(np.subtract(OST[1], OST[0]), 1, 0.0)))
        for x, z, a, b, o in ((-2330.35, 317.7, 0.95, 0.55, 19.65), (-2333.1, 312.1, 0.62, 0.50, 18.85)):
            c = h.lokal((x, z))
            n.quader("Schiefergrat", hoch(c, (17.9 + o) / 2), (a, o - 17.9, b), ua, UP, st(0.5, 0.0), ohne=("-y",))
            if s < 2:
                n.quader("Sockelstein", hoch(c, o + 0.05), (a + 0.14, 0.10, b + 0.14), ua, UP, st(0.6, 0.0))
                for k in (-1, 1) if a > 0.8 else ():
                    n.rohr("Schildschwarz", [hoch(c, o + 0.08) + ua * k * 0.22, hoch(c, o + 0.26) + ua * k * 0.22], 0.09, 8 if s == 0 else 5)
        if s == 0:                                # Entlüftungen (Luftbild seit 2003)
            for x, z in ((-2329.2, 314.6), (-2335.2, 321.6), (-2337.0, 312.6 + 6.2)):
                n.rohr("Rinne", [hoch(h.lokal((x, z)), h.dachhoehe(x, z) + k) for k in (-0.05, 0.28)], 0.055, 8)
        for f in (ECK_S, SCHRAEGE, ECK_O):        # helle Aufbauten in den drei Flächen des Eckdachs
            rundgaube(h, s, *f, math.dist(*f) / 2, 15.42)

    def anbauten(h, s):
        n = h.netze[s]
        g = h.grund(*SUED)
        fallrohr(h, s, *SUED, math.dist(*SUED) - 0.16, g, T20)
        fallrohr(h, s, *OST, 0.18, h.grund(*OST), T20)
        fallrohr(h, s, *WEST, 0.25, h.grund(*WEST), T20)
        fallrohr(h, s, *HOF_N, 0.22, h.grund(*HOF_N), T20)
        kellerfenster(h, s, *SUED, FENSTER["sued"])
        kellerfenster(h, s, *OST, FENSTER["ost"])
        R = Rahmen(h.lokal(SCHRAEGE[0]), np.subtract(SCHRAEGE[1], SCHRAEGE[0]))
        hausnummer(n, s, R, "20", lk / 2 + 1.12, 2.25)
        if s == 0:                                # Klingeltafel
            kiste(n, "Eisengrau", R, lk / 2 + 1.04, lk / 2 + 1.20, 1.45, 1.75, -0.02, 0.0)
        # Balkonturm an der Westseite (Luftbild seit 2003): drei Ebenen
        R = Rahmen(h.lokal(WEST[0]), np.subtract(WEST[1], WEST[0]))
        x0, x1, t0, t1 = 0.95, 4.95, -0.06, -1.95
        gr = h.grund(*WEST)
        for y in STOCK[1:]:
            kiste(n, "Stufe", R, x0, x1, y - 0.16, y + 0.02, t1, t0)
            n.vieleck("Stufe", [R.p(x0, y - 0.16, t1), R.p(x0, y - 0.16, t0), R.p(x1, y - 0.16, t0), R.p(x1, y - 0.16, t1)][::-1], st(0.6, 0.0, 0.7), None, -UP)
            p = [R.p(x0 + 0.05, y, t0), R.p(x0 + 0.05, y, t1 + 0.05), R.p(x1 - 0.05, y, t1 + 0.05), R.p(x1 - 0.05, y, t0)]
            if s < 2:
                gelaender(n, "Gittergrau", p, 1.0, 1.95, 0.12 if s == 0 else 0.0, s, (1.0, 0.5) if s else (1.0,), 0.02)
            else:
                for a, b in zip(p, p[1:]):
                    for q in ([a, b], [b, a]):
                        n.vieleck("Gitterfern", [q[0], q[1], q[1] + UP, q[0] + UP], (1, 0, 0.5, 1), [(0, 0), (1, 0), (1, 1), (0, 1)])
        for x in (x0 + 0.05, x1 - 0.05):
            n.stab("Gittergrau", R.p(x, gr - 0.3, t1 + 0.05), R.p(x, STOCK[3] + 1.0, t1 + 0.05), kasten_profil(0.10, 0.10), R.u, farbe=st(0.4, 0.0))
            if s < 2:
                n.stab("Gittergrau", R.p(x, gr - 0.3, t0 - 0.06), R.p(x, STOCK[3], t0 - 0.06), kasten_profil(0.08, 0.08), R.u, farbe=st(0.4, 0.0))
    return dict(rueckwand=H, rueckreihen=STOCK, zutaten=[gesimse, erker, dach, anbauten])


# ------------------------------------------------------------------------------------------ Eckhaus gegenüber, Burgkstraße 23
def eckquader(h, s, p, q, links=True, rechts=True, y0=4.75, y1=15.2, stoff="Sandstein"):
    """Verzahnte Eckquader an den Enden der Front"""
    L, n = math.dist(p, q), 0
    felder = []
    for y in np.arange(y0, y1 - 0.2, 0.40):
        b = 0.62 if n % 2 == 0 else 0.38
        n += 1
        felder += ([(0.0, b, y + 0.01, min(y + 0.39, y1))] if links else []) + ([(L - b, L, y + 0.01, min(y + 0.39, y1))] if rechts else [])
    if s == 2:
        felder = ([(0.0, 0.5, y0, y1)] if links else []) + ([(L - 0.5, L, y0, y1)] if rechts else [])
    h.pilaster(s, p, q, felder, stoff, 0.045)


def ladentuer(n, s, R, x0, x1, y0, y1, tief=0.32):
    """Verglasung der weißen Ladentür nach dem Foto von 2013: Oberlicht mit drei Scheiben, eine große Scheibe, darunter drei kleine"""
    ol, t = y0 + min(2.25, (y1 - y0) * 0.78), tief - 0.014
    glas = lambda a, b, u, w: flaeche(n, "GlasHaus", [R.p(a, u, t), R.p(b, u, t), R.p(b, w, t), R.p(a, w, t)], st(0.35, 0.0), R.a)      # noqa: E731
    i0, i1 = x0 + 0.17, x1 - 0.17
    glas(i0, i1, y0 + 0.92, ol - 0.20)
    b = (i1 - i0 - 0.12) / 3
    for k in range(3):
        glas(i0 + k * (b + 0.06), i0 + k * (b + 0.06) + b, y0 + 0.24, y0 + 0.72)
    for k in (1, 2):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * k / 3
        leiste(n, "Fensterweiss", R, (x, ol + 0.07), (x, y1 - 0.07), 0.045, tief, 0.03)


@haus("G4oi", traufe=15.90, dach_dy=-0.45)
def burgk23(h):
    """Burgkstraße 23, Südwestecke der Kreuzung mit der Grumbacher Straße (1904): roter Klinker mit Sandstein, abgeschrägte Ecke mit Ladentür und Eisenbalkon. Foto von 2013 zeigt Ecke und Nordseite"""
    T, K = h.traufe, "KlinkerDunkel"
    # Das LoD2 walmt das Dach zum Nachbarn ab. DOM1 und Luftbild zeigen den First ohne Knick bis zur Brandwand, deshalb hier begradigt
    R1, R2, HE, B1, B2, S0 = (-2323.02, 20.75, 350.64), (-2320.36, 20.75, 362.90), (-2328.37, 16.36, 356.68), (-2327.53, 16.36, 360.40), (-2327.85, 16.36, 360.47), (-2326.95, 16.36, 364.44)
    ab = lambda q: (q[0], q[1] - 0.45, q[2])      # noqa: E731  wie dach_dy
    teile = []
    for b in h.teile:
        D, neu = b["roof"] or [], []
        for i in range(0, len(D) - 8, 9):
            t = [tuple(D[i + k:i + k + 3]) for k in (0, 3, 6)]
            if any(abs(q[1] - 17.26) < 0.02 for q in t):
                continue
            neu += [x for q in t for x in (ab(R2) if abs(q[0] + 2321.71) < 0.02 and abs(q[2] - 356.51) < 0.02 else q)]
        teile.append({**b, "roof": neu + [x for t in ((HE, B1, R2), (B1, B2, S0), (B1, S0, R2)) for q in t for x in ab(q)]})
    h.teile = teile
    N, S, O = [(-2319.39, 343.11), (-2335.58, 346.78)], [(-2317.71, 344.35), (-2319.39, 343.11)], [(-2313.92, 361.41), (-2317.71, 344.35)]
    ln, ls, lo = (math.dist(*f) for f in (N, S, O))
    A = dict(sockel=1.0, stein="Sandstein", rahmen="Fensterweiss", tuer="Holzrot", b=1.02, oben=T, baender=[(4.28, 0.34, 0.14), (11.90, 0.16, 0.05)], reihen=[
        dict(y=1.0, stoff="Werkstein", br=0.65, fh=2.25, form="segment", gewaende=None), dict(y=4.75, stoff=K, br=0.80, fh=2.10, gw=0.17, dach="gerade"),
        dict(y=8.45, stoff=K, br=0.80, fh=2.05, gw=0.17, dach="gerade"), dict(y=12.05, stoff=K, br=0.75, fh=1.85, gw=0.17)])
    xn, xo = verteile(0.35, ln - 0.25, 6), verteile(0.25, lo - 0.35, 7)
    h.front(*O, {**A, "achsen": [e(x, je={0: dict(art="tuer", b=1.45, bis=3.75, form="rund")} if i == 3 else {}) for i, x in enumerate(xo)]})
    h.front(*S, {**A, "achsen": [e(ls / 2, je={0: dict(art="tuer", b=1.15, ab=0.42, bis=3.35, form="gerade", tuer="Fensterweiss"), 1: dict(art="balkon", b=1.10, bb=1.95, bt=0.85, dach=None)})]})
    h.front(*N, {**A, "achsen": [e(x, je={0: dict(form="gerade", b=1.25, br=0.45, fh=2.45, teilung="laden")} if i == 0 else {}) for i, x in enumerate(xn)]})

    def zier(h, s):
        kranz(h, s, [O[0], O[1], N[0], N[1]], T, "Holzdunkel", 0.55)
        h.pilaster(s, *O, [(0.0, lo, T - 0.80, T - 0.60)], "Sandstein", 0.05)
        h.pilaster(s, *N, [(0.0, ln, T - 0.80, T - 0.60)], "Sandstein", 0.05)
        eckquader(h, s, *N, rechts=True)
        eckquader(h, s, *S)
        eckquader(h, s, *O)
        if s < 2:                                 # Brüstungsfelder aus Sandstein unter den Fenstern des ersten Obergeschosses
            for f, x in ((N, xn), (O, xo)):
                h.pilaster(s, *f, [(a - 0.62, a + 0.62, 4.86, 5.42) for a in x], "Sandstein", 0.03)
        R, n = Rahmen(h.lokal(S[0]), np.subtract(S[1], S[0])), h.netze[s]
        kiste(n, "Schildcreme", R, ls / 2 - 0.80, ls / 2 + 0.80, 3.46, 3.92, -0.06, 0.0)      # Ladenschild ohne Namen
        if s < 2:
            ladentuer(n, s, R, ls / 2 - 0.575, ls / 2 + 0.575, 0.42, 3.35)
        if s == 0:                                # zwei Wandlaternen neben der Tür
            for x in (ls / 2 - 0.84, ls / 2 + 0.84):
                kiste(n, "Eisengrau", R, x - 0.03, x + 0.03, 2.98, 3.04, -0.16, 0.0)
                kiste(n, "Fensterweiss", R, x - 0.07, x + 0.07, 2.70, 2.96, -0.20, -0.06)
        g = h.grund(*S)
        for i in range(2):
            kiste(n, "Stufe", R, 0.10 - 0.18 * i, ls - 0.10 + 0.18 * i, g - 0.3, 0.42 - 0.19 * (i + 1) + 0.19, -1.05 - 0.34 * i, 0.0)
        for f, x in ((N, ln - 0.30), (O, 0.35), (O, lo - 0.75)):
            fallrohr(h, s, *f, x, h.grund(*f), T)
        kellerfenster(h, s, *N, xn[1:], 0.30, 0.66)
        kellerfenster(h, s, *O, [x for i, x in enumerate(xo) if i != 3], 0.30, 0.66)
        hausnummer(n, s, Rahmen(h.lokal(O[0]), np.subtract(O[1], O[0])), "23", xo[3] + 1.15, 2.55)
        # Helle Grate, First und Kehle, dazu die Abdeckung der Brandwand (Luftbilder seit 2003)
        Z = [(L_(f, 0.50), L_(f, -0.30)) for f in ([O[0], O[1]], S, N) for L_ in (lambda f, a: linie(h.lokal(f[0]), h.lokal(f[1]), a),)]
        for k in (0, 1, 2):                       # Traufstreifen, sonst liegt das Gesims oben frei
            q = [schnittpunkt(Z[k - 1][i], Z[k][i]) if k else Z[k][i][0] for i in (0, 1)] + [schnittpunkt(Z[k][i], Z[k + 1][i]) if k < 2 else Z[k][i][1] for i in (1, 0)]
            flaeche(n, "Schiefer", [hoch(w, y) for w, y in zip(q, (15.98, 16.14, 16.14, 15.98))], st(0.4, 1.0), UP)
        H = lambda q, k=0.0: hoch(h.lokal((q[0], q[2])), q[1] - 0.45 + k)      # noqa: E731
        W, SW, NW, C1, C2 = (-2328.85, 20.13, 351.02), (-2333.09, 16.36, 357.75), (-2335.58, 16.36, 346.78), (-2319.39, 16.36, 343.11), (-2317.71, 16.36, 344.35)
        M, OE = (-2324.12, 20.13, 349.95), (-2313.92, 16.36, 361.41)
        a, b, c_ = H(OE), H(R2), H(S0)
        flaeche(n, "Putz", [a, b, c_], st(0.55, 0.0), v(0.23, 0, 0.97))
        if s < 2:
            for p, q, d_ in ((NW, W, 0.06), (W, M, 0.07), (M, R1, 0.06), (C1, R1, 0.05), (C2, R1, 0.05), (R1, R2, 0.06), (SW, W, 0.10), (HE, M, 0.09)):
                n.rohr("Gittergrau", [H(p, 0.02), H(q, 0.02)], d_, 6 if s == 0 else 4, enden=False)
            n.zug("Gittergrau", [H(OE, 0.08), H(R2, 0.08), H(S0, 0.08)], kasten_profil(0.30, 0.10), UP, farbe=st(0.5, 0.0))
        c = h.lokal((-2322.4, 352.0))             # Schornstein am First (DOM1, Luftbild)
        u = np.subtract(O[1], O[0]) / lo
        n.quader("KlinkerDunkel", hoch(c, 20.1), (1.1, 2.4, 0.6), v(u[0], 0, u[1]), UP, st(0.6, 1.0), ohne=("-y",))
        if s < 2:
            n.quader("Sockelstein", hoch(c, 21.35), (1.25, 0.12, 0.75), v(u[0], 0, u[1]), UP, st(0.6, 0.0))
    return dict(dach="Schiefer", rueckwand="Putz", rueckreihen=(1.0, 4.75, 8.45, 12.05), zutaten=[zier])


# ------------------------------------------------------------------------------------------------------------------------
QUELLEN = {"G4oi": ("Grundriss und Dachform: LoD2 © GeoSN, dl-de/by-2-0, Höhen am DOM1 © GeoSN geprüft. Schieferdach und Schornstein: Orthophotos © Landeshauptstadt Dresden und © GeoSN, nur ausgemessen. Ecke und Nordseite: ein Foto bei Wikimedia Commons (2013), nur angesehen. Keine Bilder enthalten",
                    "Ostseite zur Burgkstraße nach der Nordseite ergänzt, Lage der Haustür, Hofseite"),
           "Hse4": ("Grundriss: LoD2 © GeoSN, dl-de/by-2-0. Traufe, Dachneigung, First, Eckdach: DOM1 © GeoSN, dl-de/by-2-0. Gliederung, Fensterachsen Süd und Eckfeld, Farben, Traufblech, Eckdach mit Gauben, Dachfenster, Schornsteine, Balkonturm: Orthophotos © Landeshauptstadt Dresden und © GeoSN, 2003 bis 2026, nur ausgemessen. "
                    "Schieferdach, gelbe Westwand mit einer Fensterachse, helle Hofwand, schlankes Gesims, Höhe der Eckgauben: zwei Fotos von der Gohliser Straße (2015 bei Wikimedia Commons, 2019), nur ausgemessen. Keine Bilder enthalten",
                    "Fensterachsen zur Burgkstraße (nach dem Achsabstand der Südfront), Fensterteilung, Gewände, Sockel, Haustür in der Schräge unter dem Erker, Bauart der Brüstung auf dem Erker, Fenster West unterhalb des obersten Geschosses, Hofseite")}


def manifest():
    liste = []
    for kurz, (_, _, fn) in sorted(HAEUSER.items()):
        pfad = os.path.join(ZIEL, f"haus_{kurz}.glb")
        if not os.path.exists(pfad):
            continue
        with open(pfad, "rb") as f:
            kopf = f.read(20)
            g = json.loads(f.read(int.from_bytes(kopf[12:16], "little")))
        liste.append({"file": f"haus_{kurz}.glb", "bau": " ".join(fn.__doc__.split()), "tris": {m["name"].split("_")[-1]: sum(g["accessors"][q["indices"]]["count"] for q in m["primitives"]) // 3 for m in g["meshes"]},
                      "materials": sorted(m["name"] for m in g["materials"]), "script": "tools/loebtau/nord/nr20.py", "quellen": QUELLEN[kurz][0], "annahme": QUELLEN[kurz][1]})
    with open(os.path.join(ZIEL, "manifest_ecke.json"), "w") as f:
        json.dump(liste, f, indent=1, ensure_ascii=False)


def main():
    tiles, nur = sys.argv[1], sys.argv[2:]
    m = lp.Map(tiles)
    alle, pfad = {}, os.path.join(ZIEL, "modelle_ecke.json")
    verzeichnis = json.load(open(pfad)) if os.path.exists(pfad) else {}
    for kurz, (kachel, a, fn) in HAEUSER.items():
        if nur and kurz not in nur:
            continue
        if kachel not in alle:
            alle[kachel] = karte(tiles, kachel)
        gid = "DESNATPU1000" + kurz
        teil = {**next(b for b in alle[kachel] if b["gid"] == gid)}
        if "ring" in a:
            teil.update(rings=[[list(p) for p in a["ring"]]], roof=[], gables=[])
        if a.get("dach_dy"):
            teil["roof"] = [w + (a["dach_dy"] if i % 3 == 1 else 0.0) for i, w in enumerate(teil["roof"])]
        teil["eave"] = a.get("traufe", teil["eave"])
        h = a.get("klasse", Haus)([teil], lambda x, z: m.ground(x, z), {"traufe": teil["eave"]})
        bb = h.umriss.buffer(4).bounds
        h.a["nachbarn"] = unary_union([Polygon(b["rings"][0]).buffer(0) for b in alle[kachel] if b["gid"] != gid and b["eave"] > 7.0 and lp.cut(b["_bb"], bb)])
        h.a.update(fn(h))
        netze = h.bauen()
        ort = [float(h.ort[0]), round(h.ref, 3), float(h.ort[1])]
        schreibe(os.path.join(ZIEL, f"haus_{kurz}.glb"), netze, {"ort": ort, "gids": [gid], "kachel": kachel})
        print("   ", kurz, "Traufe %.2f" % h.traufe, "Ort", ort, {k: n.dreiecke() for k, n in netze.items()})
        verzeichnis[kachel] = [q for q in verzeichnis.get(kachel, []) if q["datei"] != f"haus_{kurz}"] + [{"datei": f"haus_{kurz}", "ort": ort, "weg": [gid]}]
    with open(pfad, "w") as f:
        json.dump({k: sorted(l, key=lambda q: q["datei"]) for k, l in sorted(verzeichnis.items())}, f, indent=1)
    manifest()


if __name__ == "__main__":
    main()
