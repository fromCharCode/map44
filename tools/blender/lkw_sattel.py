"""Sattelzug: Zugmaschine mit Fernverkehrsfahrerhaus und dreiachsiger Planenauflieger, dazu beide Schattenkörper.

Alle Längen d zählen ab der Spitze des gestreckten Zuges, auch am Auflieger. Der dreht im Spiel um den Königszapfen
(KNICK); sein Knoten „Rear“ hat dort den Ursprung. Bis 60 Grad Knick darf nichts ineinanderfahren. Dafür zählen Kreise um
den Zapfen: Die vorderen Ecken des Aufliegers laufen auf 2,10 m, das Heck der Zugmaschine auf 1,96 m.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np

import cars_shade
import cars_skin as K
from cars_parts import lerp
from cars_shade import INSET
from cars_skin import PART, rounded
from lkw_parts import Bau, rad
from lkw_schatten import kabine_schatten
from lkw_shape import Kabine

KNICK = 4.490                                                    # Königszapfen, 0,575 m vor der Hinterachse
LEITUNG = 1.720                                                  # Höhe der Druckluft- und Stromanschlüsse
TRAEGER, STECKER = 0.650, 0.300                                  # deren Querlage an Zugmaschine und Auflieger: in der Mitte ist es zu eng


def spec_sattel():
    """Zweiachsige Zugmaschine mit hohem Fernverkehrshaus, Auflieger 13,6 m"""
    return {
        "klass": "Sattelzug 40 t, Planenauflieger", "paint": "#7d2b22",
        "L": 16.490, "wb": 3.700, "fo": 1.365, "W": 2.500, "H": 3.462, "Lc": 2.372, "width": 2.55, "height": 4.00,
        "rw": 0.538, "tw": 0.315, "rim_r": 0.2858, "bolts": 10, "track": 2.055, "track_r": 1.820, "twin": 0.350, "arch_gap": 0.105, "x_well": 0.60,
        "rf": 0.25, "rr": 0.06, "bow": 0.060, "low": 0.30, "step_low": 0.42, "crown": 0.018, "z1": 3.02, "roof": (0.52, 0.19, 0.05),
        "front": [(0.30, 0.045), (0.42, 0.010), (0.60, 0.0), (1.00, 0.0), (1.40, 0.010), (1.75, 0.030), (1.90, 0.045), (2.30, 0.095), (2.80, 0.175), (3.05, 0.225), (3.50, 0.330)],
        "tum": [(0.30, 0.985), (0.60, 0.996), (1.00, 1.0), (1.70, 1.0), (2.30, 0.990), (2.80, 0.978), (3.05, 0.972), (3.50, 0.962)],
        "z_ws": (1.89, 2.80), "door": (0.335, 1.545), "door_top": 2.90, "z_win": (2.02, 2.80), "steps": (0.465, 0.700, 0.935),
        "wipers": ((-1.02, -0.38), (-0.33, 0.31), (0.36, 1.00)), "zf": 1.50, "trim": 0.115, "shelf": 0.47, "sleeper": True, "d_plate": 6.062,
        "design": design_zug, "schatten": schatten_zug, "auflieger": spec_auflieger, "beweglich": leitungen,
    }


def spec_auflieger():
    return {"yf": KNICK, "d0": 2.822, "d1": 16.490, "x": 1.275, "z0": 1.150, "z1": 4.000, "axles": (10.810, 12.120, 13.430),
            "rw": 0.536, "tw": 0.385, "rim_r": 0.2858, "bolts": 10, "track": 2.040, "d_plate": 16.440}


# --------------------------------------------------------------------------------------------------
# Zugmaschine
# --------------------------------------------------------------------------------------------------
def front_fern(D):
    """Bug des Fernverkehrshauses: großer Grill mit zwei schmalen Schlitzen darüber, Leuchten außen im hohen Stoßfänger"""
    s = D.s
    zf, af = s.z_ws[0], s.a_front
    D.region("front", [(-af - 0.20, zf - 0.085), (af + 0.20, zf - 0.085), (af + 0.22, zf - 0.018), (-af - 0.22, zf - 0.018)], "PlasticBlack", 0.010, r=0.015)
    # Wartungsklappe
    D.gap("front", rounded([(-1.02, 1.030), (1.02, 1.030), (1.02, zf - 0.105), (-1.02, zf - 0.105)], 0.060, 5), 0.0055, closed=True)
    D.grille([(-0.900, 1.400), (0.900, 1.400)], [(-0.840, 1.085), (0.840, 1.085)], bars=4, bar="PlasticBlack", frame="BlackGloss", depth=0.060, r=0.050, w=0.040, fw=0.016)
    for a, b, z0, z1 in ((0.800, 0.780, 1.475, 1.545), (0.700, 0.685, 1.600, 1.660)):
        D.grille([(-a, z1), (a, z1)], [(-b, z0), (b, z0)], bars=1, bar="PlasticBlack", depth=0.050, r=0.022, w=0.014)
    # Stoßfänger: Fuge zur Klappe, Eckverkleidung, Leuchten, Lufteinlass, Kennzeichen
    e = s.fo - math.sqrt(s.Ra ** 2 - (0.960 - s.zca) ** 2)
    D.gap("wall", [(0.0, 0.960), (float(s.uv("side", [(e, 0.960)])[1][0, 0]) - 0.004, 0.960)], 0.0055, smooth=False)
    D.gap("wall", [(af + 0.290, 0.960), (af + 0.290, zf - 0.030)], 0.0050, smooth=False)
    D.lamp("front", [(0.800, 0.898), (1.030, 0.914), (1.270, 0.898)], [(0.845, 0.690), (1.040, 0.672), (1.245, 0.690)],
           [("bar", "DaylightEmit", 0.05, 0.74, 0.86, 0.95, 0.012), ("bar", "DaylightEmit", 0.02, 0.055, 0.14, 0.95, 0.012), ("proj", 0.25, 0.45, 0.050),
            ("proj", 0.54, 0.45, 0.050), ("bar", "IndicatorEmit", 0.78, 0.96, 0.10, 0.90, 0.016)], depth=0.065, r=0.028)
    D.grille([(-0.660, 0.620), (0.660, 0.620)], [(-0.600, 0.430), (0.600, 0.430)], bars=3, bar="PlasticBlack", depth=0.050, r=0.035, w=0.024)
    D.lamp("front", [(0.800, 0.602), (1.050, 0.602)], [(0.815, 0.516), (1.035, 0.516)], [("bar", "Reflector", 0.08, 0.92, 0.14, 0.86, 0.022)], depth=0.035, r=0.022)
    D.region("front", [(-0.300, 0.735), (0.300, 0.735), (0.300, 0.875), (-0.300, 0.875)], "PlasticBlack", 0.004, r=0.012)
    D.plate("front", 0.805)
    # Seitenblinker, Klappe des Stauraums unter der Liege
    D.region("skin", [(1.575, 1.275), (1.645, 1.275), (1.645, 1.245), (1.575, 1.245)], "IndicatorEmit", -0.003 if D.hi else 0.0, "PlasticBlack", r=0.010)
    D.gap("side", rounded([(1.690, 1.300), (2.260, 1.300), (2.260, 1.860), (1.690, 1.860)], 0.040, 4), 0.0050, closed=True)


def klappen(D, schatten=False):
    """Seitliche Windleitklappen hinter dem Fahrerhaus. Der Auflieger schwenkt beim Knicken frei hinter ihnen vorbei."""
    s = D.s
    d0, d1 = s.Lc - 0.045, s.Lc + 0.300
    zz = np.linspace(1.280, 2.980, 14 if D.hi else 4)
    tt = np.linspace(0, 1, 6 if D.hi else 2)
    if schatten:
        d1, zz = d1 - 0.012, np.linspace(1.295, 2.965, 4)
    A = []
    for z in zz:
        x0 = float(s.at("side", s.Lc - 0.10, z)[0][0]) + 0.003
        A.append([D.P(lerp(x0, 1.262, float(K.sm(-0.2, 1.1, t))), lerp(d0, d1, t), z) for t in tt])
    A = np.array(A)
    if schatten:
        D.haut("CarPaint", A - [0.011, 0, 0], (1, 0, 0))
        return
    B = A - [0.022, 0, 0]
    D.haut("CarPaint", A, (1, 0, 0))
    D.haut("PlasticBlack", B, (-1, 0, 0))
    for i, f in ((0, -1), (-1, 1)):
        D.haut("CarPaint", np.stack([A[i], B[i]]), (0, 0, f))
    # Gummilippe an der Hinterkante
    G = [[p + np.array(q) for q in ((0.001, 0.002, 0), (-0.006, -0.036, 0), (-0.014, -0.036, 0), (-0.023, 0.002, 0))] for p in A[:, -1]]
    D._tube("Body", "CarDetail", PART["Rubber"], G)


def vieleck(D, mat, pts, z0, z1):
    """Waagerechte Platte aus einem halben Umriss (x, d) ab der Fahrzeugmitte, gespiegelt. Alle Ecken sind vom ersten Punkt aus zu sehen."""
    nd, mt, kd = K.resolve(mat)
    p = np.array(pts, float)
    for z, f in ((z0, -1), (z1, 1)):
        D.bag.poly(nd, mt, [(a, b, z) for a, b in p], (0, 0, f), kd)
    f = 1.0 if K.area(p) > 0 else -1.0                           # Umlaufsinn: Normalen zeigen aus der Fläche heraus
    for a, b in zip(p, np.roll(p, -1, 0)):
        if a[0] > 1e-6 or b[0] > 1e-6:                           # die Kante auf der Fahrzeugmitte entfällt
            D.bag.poly(nd, mt, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (f * (b[1] - a[1]), f * (a[0] - b[0]), 0), kd)


def balken(D, mat, x0, x1, unten, oben, mirror=True):
    """Balken mit senkrechten Wangen zwischen zwei Linienzügen (d, z) mit gleichen Stützstellen"""
    nd, mt, kd = K.resolve(mat)
    q = lambda x, p: (x, p[0], p[1])
    for u, v, o, w in zip(unten[:-1], unten[1:], oben[:-1], oben[1:]):
        for x, f in ((x0, -1), (x1, 1)):
            D.bag.poly(nd, mt, [q(x, u), q(x, v), q(x, w), q(x, o)], (f, 0, 0), kd, mirror=mirror)
        for a, b, f in ((u, v, -1), (o, w, 1)):
            D.bag.poly(nd, mt, [q(x0, a), q(x0, b), q(x1, b), q(x1, a)], (0, f * -(b[1] - a[1]), f * (b[0] - a[0])), kd, mirror=mirror)
    for u, o, f in ((unten[0], oben[0], -1), (unten[-1], oben[-1], 1)):
        D.bag.poly(nd, mt, [q(x0, u), q(x1, u), q(x1, o), q(x0, o)], (0, f, 0), kd, mirror=mirror)


def design_zug(D):
    s, hi = D.s, D.hi
    front_fern(D)
    D.kabine()
    Lc, da, zr = s.Lc, s.fo + s.wb, 0.986
    D.spoiler(0.92, Lc - 0.01, 3.930, 0.88, 0.98)
    klappen(D)
    for sx in (0.66,):                                           # Umrissleuchten über der Sonnenblende
        p, n = s.at("front", sx, 2.950)
        D.rbox("PlasticBlack", p + n * 0.008, (0.115, 0.050, 0.030), r=0.5, n=(3, 14), mirror=True)
        D.umriss(sx, float(p[2]), float(s.yf - p[1]) - 0.030, (0, -1), "front", 0.040, 0.010)
    # Fahrgestell
    D.rahmen(1.10, 6.03, zr, cross=(2.30, 3.45, 5.92))
    D.vorderachse(s.fo, s.rw)
    D.hinterachse(da, s.track_r, s.rw, 0.04)
    if hi:
        D.rohr("Chassis", [(0.0, 1.80, 0.70), (0.0, da - 0.20, s.rw + 0.02)], 0.045, 12)
        for dd in (2.72, 3.00, 3.80):                            # Druckluftbehälter quer im Rahmen
            D.dreh("Chassis", (-0.33, dd, zr - 0.126), (1, 0, 0), [(0.0, 0.05), (0.03, 0.115), (0.06, 0.120), (0.60, 0.120), (0.63, 0.115), (0.66, 0.05)], 18)
    D.kasten(-1, 2.06, 2.41, 0.62, 1.180, 0.430, 0.950)
    D.tank(-1, 2.46, 4.36, 0.53, 1.190, 0.360, 0.965)
    D.kasten(1, 2.06, 2.92, 0.50, 1.190, 0.370, 0.955, "Satin", rib=5)
    D.tank(1, 2.98, 4.36, 0.53, 1.190, 0.360, 0.965)
    D.radblech(da, s.rw, 0.585, 20, 160, 0.585, 1.250)
    D.quader("Rubber", (0.60, da + 0.545, 0.20), (1.24, da + 0.555, 0.74), 2, 0.0, mirror=True)
    D.quader("Rubber", (0.62, s.fo + s.Ra - 0.010, 0.18), (1.17, s.fo + s.Ra, 0.46), 2, 0.0, mirror=True)
    # Trittblech zwischen Fahrerhaus und Sattelkupplung
    D.quader("Satin", (-0.88, 2.440, zr + 0.004), (0.88, 3.180, zr + 0.026), 0, 0.004)
    if hi:
        for d in np.arange(2.475, 3.150, 0.045):
            D.quader("LampBlack", (-0.86, d, zr + 0.0255), (0.86, d + 0.012, zr + 0.0275), 0, 0.0)
        for d in (2.60, 3.02):
            D.quader("Chassis", (0.42, d - 0.03, zr - 0.05), (0.86, d + 0.03, zr + 0.004), 0, 0.004, mirror=True)
    # Sattelkupplung: Platte mit Einführschlitz auf zwei Lagerböcken
    D.quader("Chassis", (-0.47, KNICK - 0.35, zr), (0.47, KNICK + 0.35, zr + 0.020), 0, 0.004)
    D.quader("Chassis", (0.36, KNICK - 0.085, zr + 0.018), (0.50, KNICK + 0.085, 1.102), 0, 0.012, 2, True)
    P = [(0, -0.440), (0.20, -0.425), (0.36, -0.340), (0.455, -0.180), (0.470, 0.0), (0.470, 0.180), (0.370, 0.450), (0.220, 0.450), (0.050, 0.100), (0.028, 0.020), (0, -0.030)]
    vieleck(D, "Chassis", [(x, KNICK + e) for x, e in P], 1.098, 1.147)
    # Rückwand: Ansaugkamin, Handlauf, Leitungsträger, Lager des Fahrerhauses
    D.quader("PlasticBlack", (-1.130, Lc - 0.006, 1.300), (-0.860, Lc + 0.150, 3.050), 2, 0.035, 3)
    D.quader("Chassis", (TRAEGER - 0.160, Lc - 0.006, LEITUNG - 0.075), (TRAEGER + 0.160, Lc + 0.030, LEITUNG + 0.075), 0, 0.006)
    D.quader("Chassis", (-0.560, Lc - 0.170, zr), (0.560, Lc - 0.070, zr + 0.090), 0, 0.010)
    if hi:
        for z in np.arange(2.30, 2.98, 0.060):                   # Lamellen des Kamins
            D.quader("LampBlack", (-1.100, Lc + 0.1495, z), (-0.890, Lc + 0.1515, z + 0.034), 0, 0.0)
        D.rohr("Satin", [(0.950, Lc - 0.004, 1.450), (0.950, Lc + 0.065, 1.450), (0.950, Lc + 0.065, 2.350), (0.950, Lc - 0.004, 2.350)], 0.014, 10, bend=0.030)
        D.dreh("Rubber", (0.490, Lc - 0.120, zr + 0.088), (0, 0, 1), [(0.0, 0.050), (0.020, 0.066), (0.060, 0.058), (0.110, 0.064)], 18, True)
        for x in (-0.11, 0.0, 0.11):
            D.dreh("Satin", (TRAEGER + x, Lc + 0.028, LEITUNG), (0, 1, 0), [(0.0, 0.030), (0.010, 0.030), (0.012, 0.022), (0.030, 0.020)], 16)
    # Rahmenende
    D.quader("Chassis", (-1.040, 5.945, 0.760), (1.040, 5.985, 0.850), 0, 0.006)
    D.heckleuchten(6.055, 0.800, 0.620, 1.020)
    D.quader("PlasticBlack", (-0.290, 5.980, 0.725), (0.290, 6.058, 0.875), 0, 0.006)
    D.plate("rear", 0.800)


def leitungen(hi=True):
    """Druckluft- und Stromleitungen als Wendel, eigener Knoten „Hoses“: Ursprung am Leitungsträger der Zugmaschine, lokale Achse nach
    hinten, Länge bis zum Stecker am gestreckten Zug. Im Spiel dreht und streckt sich der Knoten zum Knoten „HosePlug“ des Aufliegers
    -> (Bag, Ort, Drehung um die Hochachse, Ort des Steckers)"""
    s, u = spec_sattel(), spec_auflieger()
    yf = s["wb"] / 2 + s["fo"]
    a = np.array([TRAEGER, yf - s["Lc"] - 0.055, LEITUNG])
    b = np.array([STECKER, yf - u["d0"] + 0.050, LEITUNG])
    L = float(np.linalg.norm(b - a))
    bag = K.Bag(0.0)
    D = Bau(SimpleNamespace(yf=0.0, Wn=1.88), bag, hi)
    turns, per = 12, 7
    n = turns * per
    for x, sag in ((-0.11, 0.46), (0.0, 0.40), (0.11, 0.50)):
        P = []
        for i in range(n + 1):
            t = i / n
            w = 2 * math.pi * turns * t
            r = 0.034 * min(1.0, 8.0 * t, 8.0 * (1.0 - t))       # läuft an beiden Enden gerade aus
            P.append((x + r * math.cos(w), L * t, -4.0 * sag * t * (1.0 - t) + r * math.sin(w)))
        D.rohr("Rubber", P, 0.0075, 5, node="Hoses")
    return bag, a, math.atan2(b[0] - a[0], a[1] - b[1]), b + [0.0, KNICK - yf, 0.0]


# --------------------------------------------------------------------------------------------------
# Auflieger
# --------------------------------------------------------------------------------------------------
class Auflieger:
    """Beschreibung des Aufliegers mit den Angaben, die Bau abfragt. Er hat keine durchgehende Außenhaut wie ein Fahrerhaus."""
    Wn = 1.88

    def __init__(self, spec):
        self.__dict__.update(spec)
        self.sheets = {}

    def at(self, where, u, v):
        return np.array([u, self.yf - self.d_plate, v]), np.array([0.0, -1.0, 0.0])

    frame = Kabine.frame


def unterzug(e=0.0):
    """Unterkante der Längsträger: vorn flach über der Sattelkupplung, dahinter tief. Der Übergang liegt hinter dem Schwenkkreis
    der Zugmaschine."""
    return [(2.950, 1.150 + e), (5.950, 1.150 + e), (6.760, 0.800 + e), (15.700, 0.800 + e), (16.300, 0.960 + e)]


def plane(D, d0, d1, xs, zu, zo):
    """Seitenplane: straff über den Rungen, zwischen den Spanngurten unten leicht gebaucht"""
    n = max(2, round((d1 - d0) / 0.57))
    p = (d1 - d0) / n
    posts = np.linspace(d0, d1, 6)

    def x(d, z):
        low = math.exp(-(z - zu) / 0.55)
        post = max(math.exp(-((d - q) / 0.13) ** 2) for q in posts)
        return xs + 0.010 * low * math.sin(math.pi * (d - d0) / p) ** 2 + 0.006 * post * (1.0 - low)

    if not D.hi:
        D.tafel("Tarp", (xs + 0.004, d0, zu), (0, d1 - d0, 0), (0, 0, zo - zu), (1, 0, 0), 4, 4, True)
        return
    zz = zu + (zo - zu) * np.linspace(0, 1, 14) ** 1.5
    D.haut("Tarp", [[D.P(x(d, z), d, z) for z in zz] for d in np.linspace(d0, d1, 4 * n + 1)], (1, 0, 0))
    # Saum mit Spanngurten, Ratschen und Haken unter dem Außenrahmen
    D.haut("Tarp", [[D.P(x(d, zu) - q, d, zu) for q in (0.0, 0.004)] for d in np.linspace(d0, d1, 2 * n + 1)], (0, 0, -1))
    for k in range(n):
        d = d0 + p * (k + 0.5) if k in (0, n - 1) else d0 + p * k
        zg = [1.150, zu + 0.01, zu + 0.14, zu + 0.30, zu + 0.46]
        D.haut("Rubber", [[D.P(x(d, max(z, zu)) + 0.0035, d + q, z) for z in zg] for q in (-0.023, 0.023)], (1, 0, 0))
        D.quader("Satin", (xs + 0.002, d - 0.029, zu + 0.060), (xs + 0.017, d + 0.029, zu + 0.150), 2, 0.004, 1, True)
        D.quader("Satin", (xs - 0.020, d - 0.013, 1.128), (xs + 0.008, d + 0.013, 1.160), 2, 0.004, 1, True)


def design_auflieger(D):
    s, hi = D.s, D.hi
    d0, d1, x, z0, z1 = s.d0, s.d1, s.x, s.z0, s.z1
    zw, L, r, xr, xs = z0 + 0.135, d1 - d0, s.rw, x - 0.017, x - 0.013
    n = max(2, int(L / 0.60))
    # Aufbau
    D.tafel("BoxSkin", (0, d0 + 0.012, z0), (x - 0.06, 0, 0), (0, 0, z1 - z0 - 0.06), (0, -1, 0), 4, 6, True)
    D.tafel("Tarp", (0, d0 + 0.05, z1 - 0.010), (x - 0.06, 0, 0), (0, L - 0.12, 0), (0, 0, 1), 4, n, True)
    D.tafel("LampBlack", (0, d0 + 0.02, zw - 0.013), (x - 0.03, 0, 0), (0, L - 0.04, 0), (0, 0, -1), 4, n, True)
    D.quader("Satin", (x - 0.072, d0, z1 - 0.078), (x, d1 - 0.08, z1), 1, 0.034, 4, True)
    D.quader("Satin", (x - 0.072, d0, z0), (x, d0 + 0.072, z1 - 0.030), 2, 0.034, 4, True)
    D.quader("Satin", (-x + 0.05, d0, z1 - 0.078), (x - 0.05, d0 + 0.072, z1), 0, 0.034, 4)
    D.quader("Chassis", (-x + 0.05, d0 + 0.004, z0), (x - 0.05, d0 + 0.050, z0 + 0.150), 0, 0.010, 2)
    D.quader("Chassis", (xr - 0.050, d0 + 0.030, z0 - 0.015), (xr, d1 - 0.06, zw - 0.012), 1, 0.006, 1, True)
    plane(D, d0 + 0.064, d1 - 0.096, xs, 1.246, z1 - 0.060)
    D.heckportal(d1, x, z0, z1)
    # Anschlüsse der Leitungen an der Stirnwand
    D.quader("PlasticBlack", (STECKER - 0.170, d0 - 0.026, LEITUNG - 0.085), (STECKER + 0.170, d0 + 0.014, LEITUNG + 0.085), 0, 0.010, 2)
    for q in (-0.11, 0.0, 0.11) if hi else ():
        D.dreh("Satin", (STECKER + q, d0 - 0.025, LEITUNG), (0, -1, 0), [(0.0, 0.030), (0.010, 0.030), (0.012, 0.022), (0.027, 0.020)], 16)
    # Fahrgestell: zwei Längsträger, Querträger, Aufsattelplatte
    b0 = unterzug()
    if hi:
        balken(D, "Chassis", 0.646, 0.654, b0, [(d, zw - 0.013) for d, _ in b0])
        balken(D, "Chassis", 0.580, 0.720, b0, unterzug(0.014))
        for d in np.arange(d0 + 0.35, d1 - 0.20, 0.55):
            D.quader("Chassis", (-xr + 0.045, d - 0.030, 1.166), (xr - 0.045, d + 0.030, zw - 0.012), 0, 0.0)
        for d in (6.90, 7.95, 9.00, 10.25, 11.56, 12.87, 14.30, 15.60):  # tiefe Querträger zwischen den Längsträgern
            D.quader("Chassis", (-0.648, d - 0.040, 0.850), (0.648, d + 0.040, 1.100), 0, 0.0)
    else:
        balken(D, "Chassis", 0.600, 0.700, b0, [(d, zw - 0.013) for d, _ in b0])
    D.quader("Chassis", (-0.582, 3.300, 1.150), (0.582, 5.600, 1.160), 1, 0.0)
    # Stützwinden, eingefahren
    D.quader("Chassis", (0.790, 6.840, 0.520), (0.910, 6.960, 1.240), 2, 0.010, 2, True)
    D.quader("Satin", (0.806, 6.856, 0.335), (0.894, 6.944, 0.530), 2, 0.006, 1, True)
    D.quader("Chassis", (0.740, 6.790, 0.312), (0.960, 7.010, 0.337), 0, 0.006, 1, True)
    D.quader("Chassis", (0.650, 6.820, 0.880), (0.792, 6.980, 1.150), 0, 0.006, 1, True)
    if hi:
        D.rohr("Chassis", [(-0.800, 6.900, 0.760), (0.800, 6.900, 0.760)], 0.022, 10)
        D.rohr("Chassis", [(0.850, 6.950, 0.600), (0.660, 7.600, 0.810)], 0.020, 8, True)
        D.quader("Chassis", (0.905, 6.850, 0.840), (0.975, 6.950, 0.960), 0, 0.012, 2)
        D.rohr("Satin", [(0.970, 6.900, 0.900), (1.120, 6.900, 0.900), (1.120, 6.900, 0.680), (1.210, 6.900, 0.680)], 0.011, 8, bend=0.020)
    # Achsen mit Längslenkern und Luftfedern, Kotflügel
    for dc in s.axles:
        D.rohr("Chassis", [(-0.800, dc, r), (0.800, dc, r)], 0.066, 14)
        D.quader("Chassis", (0.600, dc - 0.500, r + 0.050), (0.700, dc + 0.420, r + 0.086), 1, 0.008, 1, True)
        D.quader("Chassis", (0.585, dc - 0.560, r - 0.020), (0.715, dc - 0.430, 0.810), 2, 0.006, 1, True)
        D.radblech(dc, r, 0.585, 28, 152, 0.820, 1.225)
        if hi:
            D.dreh("Rubber", (0.650, dc + 0.300, r + 0.084), (0, 0, 1), [(0.0, 0.085), (0.020, 0.118), (0.060, 0.128), (0.100, 0.126), (0.145, 0.108), (0.180, 0.080)], 22, True)
            D.rohr("LampBlack", [(0.745, dc - 0.440, 0.780), (0.745, dc - 0.060, r + 0.030)], 0.026, 10, True)
            D.dreh("Chassis", (0.545, dc + 0.120, r + 0.030), (0, 1, 0.12), [(0.0, 0.050), (0.015, 0.078), (0.100, 0.078), (0.120, 0.045)], 16, True)
            D.quader("Chassis", (0.700, dc - 0.020, r + 0.560), (0.840, dc + 0.020, r + 0.578), 0, 0.0, mirror=True)
    de = s.axles[-1] + 0.530
    D.quader("Rubber", (0.840, de, 0.200), (1.215, de + 0.010, 0.800), 2, 0.0, mirror=True)
    # Schutzleisten, Kästen, Luftbehälter
    for sg in (-1, 1):
        D.seitenschutz(sg, 7.350, 10.130, 1.245, (0.500, 0.820), z0)
    D.kasten(1, 8.900, 9.700, 0.780, 1.200, 0.540, 1.040, rib=1)
    D.kasten(-1, 14.150, 14.520, 0.860, 1.200, 0.520, 0.980)
    if hi:
        for a, b, d in ((0.780, 1.200, 9.000), (0.780, 1.200, 9.600)):
            D.quader("Chassis", (a, d - 0.02, 1.040), (b, d + 0.02, 1.166), 0, 0.0)
        D.quader("Chassis", (-1.200, 14.315, 0.980), (-0.860, 14.355, 1.166), 0, 0.0)
        for d in (7.520, 8.450):
            D.dreh("Chassis", (-0.400, d, 0.930), (1, 0, 0), [(0.0, 0.05), (0.03, 0.130), (0.06, 0.138), (0.74, 0.138), (0.77, 0.130), (0.80, 0.05)], 18)
    # Heck unter dem Aufbau: Leuchtenträger, Unterfahrschutz, Kennzeichen, dreieckige Rückstrahler für Anhänger
    D.unterfahrschutz(16.400, 0.500, 1.200, z0)
    D.quader("Chassis", (-1.220, 16.330, 0.850), (1.220, 16.370, 1.030), 0, 0.006)
    D.quader("Chassis", (0.590, 16.290, 0.860), (0.660, 16.345, z0), 2, 0.004, mirror=True)
    D.heckleuchten(16.445, 0.940, 0.740, 1.210)
    D.quader("PlasticBlack", (-0.290, 16.365, 0.862), (0.290, 16.436, 1.010), 0, 0.006)
    D.plate("rear", 0.935)
    D.bag.poly("Body", "CarDetail", [(0.425, 16.3712, 0.876), (0.575, 16.3712, 0.876), (0.500, 16.3712, 1.006)], (0, 1, 0), PART["ReflexRed"])
    # Konturmarkierung auf dem Außenrahmen, Eckwinkel oben auf der Plane
    t, a0, m = 0.050, xr + 0.0008, int((L - 0.30) / 1.0)
    for i in range(m):
        a = d0 + 0.14 + (L - 0.28) * i / m
        D.folie("yellow", a, a + (L - 0.28) / m - 0.018, z0 + 0.014, z0 + 0.014 + t, a0, (1, 0))
    a0 = xs + 0.0085
    for a, e in ((d0 + 0.12, 1), (d1 - 0.15, -1)):
        p, q = sorted((a, a + e * 0.30))
        D.folie("yellow", p, q, z1 - 0.180, z1 - 0.130, a0, (1, 0))
        p, q = sorted((a, a + e * t))
        D.folie("yellow", p, q, z1 - 0.430, z1 - 0.185, a0, (1, 0))
    # Seitenmarkierungsleuchten an Haltern unter dem Außenrahmen, Umrissleuchten vorn
    for d in (3.350, 5.950, 8.250, 10.150, 14.800, 16.050):
        if hi:
            D.quader("Chassis", (1.170, d - 0.030, 1.098), (xr - 0.004, d + 0.030, z0 - 0.012), 1, 0.0, mirror=True)
        D.umriss(d, 1.114, xr - 0.004, (1, 0), "side", 0.045, 0.014)
    D.umriss(x - 0.18, z1 - 0.040, d0, (0, -1), "front", 0.045, 0.014)


# --------------------------------------------------------------------------------------------------
# Schattenkörper
# --------------------------------------------------------------------------------------------------
def _kisten(b):
    return lambda lo, hi, mirror=False: b.kiste("Shade", "CarDetail", 0, np.array(lo, float), np.array(hi, float), mirror)


def schatten_zug(b):
    parts, loose = [], {}
    kabine_schatten(b, parts, loose)
    s, box = b.s, _kisten(b)
    Lc, da = s.Lc, s.fo + s.wb
    klappen(b, True)
    b.spoiler(0.96, Lc - 0.03, 3.910, 0.86, 0.96)
    box((0.370, 1.150, 0.765), (0.420, 5.980, 0.970), True)
    box((-0.300, 0.900, 0.590), (0.300, 1.850, 1.150))
    box((-1.170, 2.080, 0.450), (-0.640, 2.400, 0.930))
    for sg, a in ((-1, 2.480), (1, 2.080)):
        p, q = sorted((sg * 0.560, sg * 1.165))
        box((p, a, 0.390), (q, 4.340, 0.935))
    box((-0.860, 2.460, 0.993), (0.860, 3.160, 1.006))
    box((-0.440, KNICK - 0.320, 1.000), (0.440, KNICK + 0.400, 1.135))
    box((-1.110, Lc, 1.320), (-0.880, Lc + 0.130, 3.030))
    box((-1.000, 5.960, 0.740), (1.000, 6.045, 0.860))
    box((0.620, da + 0.546, 0.210), (1.225, da + 0.554, 0.730), True)
    b.radblech(da, s.rw, 0.578, 22, 158, 0.600, 1.238, 0.008, 0.02)
    parts += [q[0] for l in b.bag.d.values() for q in l]
    return cars_shade.finish(parts, loose)


def schatten_auflieger(b):
    s, box, e = b.s, _kisten(b), INSET
    x, r = s.x, s.rw
    box((-x + 0.032, s.d0 + e, s.z0 + 0.002), (x - 0.032, s.d1 - e - 0.012, s.z1 - e))
    u = unterzug(0.012)
    balken(b, "Chassis", 0.600, 0.700, u, [(d, 1.200) for d, _ in u])
    box((0.805, 6.855, 0.345), (0.895, 6.945, 1.200), True)
    box((0.760, 6.805, 0.318), (0.945, 6.995, 0.332), True)
    for dc in s.axles:
        b.radblech(dc, r, 0.578, 30, 150, 0.835, 1.213, 0.008, 0.02)
        box((0.605, dc - 0.545, r), (0.695, dc + 0.400, 0.810), True)
    de = s.axles[-1] + 0.530
    box((0.855, de + 0.001, 0.215), (1.200, de + 0.009, 0.785), True)
    for z in (0.500, 0.820):
        box((1.220, 7.365, z - 0.042), (1.237, 10.115, z + 0.042), True)
    box((0.800, 8.915, 0.555), (1.185, 9.685, 1.100))
    box((-1.185, 14.165, 0.535), (-0.875, 14.505, 1.100))
    box((-1.185, 16.348, 0.450), (1.185, 16.392, 0.550))
    box((-1.200, 16.340, 0.862), (1.200, 16.430, 1.020))
    return cars_shade.finish([q[0] for l in b.bag.d.values() for q in l], {})


def auflieger(hi):
    """-> (Beschreibung, Bag, {Achse: Rad}, Radplätze); Lage bezogen auf den Königszapfen"""
    s = Auflieger(spec_auflieger())
    bag = K.Bag(s.yf)
    design_auflieger(Bau(s, bag, hi))
    w = K.Bag(0.0)
    rad(w, s.rw, s.tw, s.rim_r, 0.0, hi, bolts=s.bolts)
    pl = [("T%d%s" % (i + 1, sd), "T", sg, np.array([sg * s.track / 2, s.yf - dc, s.rw])) for i, dc in enumerate(s.axles) for sd, sg in (("L", -1), ("R", 1))]
    return s, bag, {"T": w}, pl
