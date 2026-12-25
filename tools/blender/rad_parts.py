"""Bauteile der Fahrräder: Rahmen, Gabel mit Lenker, Laufräder, Kurbel, Pedale, Gepäckträger, Helm.

Setzt auf dem Baukasten der Pkw auf (cars_parts.Builder über lkw_parts.Bau). Alle Orte stehen hier wie im Spiel: x rechts, y oben,
z hinten, Ursprung am Boden mittig zwischen den Radachsen. Die Maße kommen aus tools/bikes/haltung.py, damit Sattel, Pedale und
Griffe genau dort liegen, wo die Figur sitzt, tritt und greift.

hi = Nahmodell, sonst vereinfacht für Ferne und Schatten. dick = Faktor auf alle Rohrhalbmesser: Der Schattenkörper ist dünner,
damit er unter dem Lack bleibt.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np

import cars_inner as I
import cars_skin as K
from cars_skin import PART, TAPE, offset, rounded
from haltung import GRIFF_R, PEDAL_H, PEDAL_X, kante as unterkante          # tools/bikes, Suchpfad setzt rad_build.py
from lkw_parts import Bau, ecken


def V(*p):
    return np.array(p if len(p) > 1 else p[0], float)


def B(p):
    """Spiel -> Bauteilkoordinaten (x, d, z) mit yf = 0"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], p[..., 2], p[..., 1]], -1)


def pol(c, R, th, x=0.0):
    """Punkt auf dem Kreis um c in der Längsebene; th ab hinten über oben nach vorn (Grad)"""
    a = np.radians(th)
    return np.stack([np.full(np.shape(a), c[0] + x), c[1] + R * np.sin(a), c[2] + R * np.cos(a)], -1)


class RadBau(Bau):
    def __init__(self, bag, hi=True, dick=1.0):
        super().__init__(SimpleNamespace(yf=0.0, Wn=1.88, W=0.6), bag, hi)
        self.dick = dick

    # ---- Körper in Spielkoordinaten ----------------------------------------------------------------
    def stab(self, mat, pts, r, m=12, bend=0.0, mirror=False, cap=True, flach=1.0, quer=(1.0, 0.0, 0.0)):
        """Rohr entlang pts. r = Halbmesser oder Folge von Halbmessern gleichmäßig über die Länge; flach = Verhältnis der Dicke
        in Richtung quer zur anderen (Kettenstreben, Tretkurbeln und Bremshebel sind keine runden Rohre)"""
        nd, mt, kd = K.resolve(mat)
        pts = np.asarray(pts, float)
        if bend > 0:
            pts = ecken(pts, bend, 5 if self.hi else 1)
        p = B(pts) * [1.0, -1.0, 1.0]
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        rr = np.interp(l / l[-1], np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(np.asarray(r, float))) * self.dick
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        u = np.array([quer[0], -quer[2], quer[1]], float)
        m = m if self.hi else 4
        G = []
        for c, e, q in zip(p, t, rr):
            u = u - e * (u @ e)
            if np.linalg.norm(u) < 1e-3:
                u = np.cross(e, [0.0, 0.0, 1.0] if abs(e[2]) < 0.9 else [0.0, 1.0, 0.0])
            u = u / np.linalg.norm(u)
            w = np.cross(e, u)
            G.append([c + q * (u * flach * math.cos(a) + w * math.sin(a)) for a in 2 * math.pi * (np.arange(m) + 0.5) / m])
        self._tube(nd, mt, kd, G, mirror, cap)

    def rund(self, mat, c, axis, prof, n=24, mirror=False):
        """Drehkörper, Achse in Spielkoordinaten"""
        self.dreh(mat, B(c), B(axis), [(h, q * self.dick) for h, q in prof], n, mirror)

    def klotz(self, mat, lo, hi, axis=1, r=0.004, mirror=False):
        """Quader zwischen zwei Ecken; axis wie im Spiel (0 quer, 1 hoch, 2 längs)"""
        self.quader(mat, B(lo), B(hi), {0: 0, 1: 2, 2: 1}[axis], r, 2, mirror)

    def platte(self, mat, pts, x0, x1, r=0.0, mirror=False):
        """Senkrechtes Blech in der Längsebene: Umriss pts = [(y, z)] von x0 bis x1"""
        nd, mt, kd = K.resolve(mat)
        q = np.array(pts, float)
        if r > 0 and self.hi:
            q = rounded(q, r, 4)
        q = K.ccw(q)
        ring = lambda x: np.array([(x, -z, y) for y, z in q])
        tri = K_earcut(q)
        for x, sg in ((x0, -1.0), (x1, 1.0)):
            T = ring(x)[tri]
            self.bag.add(nd, mt, T, np.broadcast_to([sg, 0.0, 0.0], T.shape), kd, 0.0, mirror, "bl")
        a, b = ring(x0), ring(x1)
        c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
        n = np.cross(c - a, b - a)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        cen = a.mean(0)
        if np.sum(n * (0.5 * (a + c) - cen)) < 0:
            n = -n
        for T in (np.stack([a, c, d], 1), np.stack([a, d, b], 1)):
            self.bag.add(nd, mt, T, np.repeat(n[:, None], 3, 1), kd, 0.0, mirror, "bl")

    def scheibe(self, mat, c, n, r, v=0.0, m=18):
        """Kreisfläche mit Blickrichtung n (Leuchten, Rückstrahler)"""
        nd, mt, kd = K.resolve(mat)
        n = V(n) / np.linalg.norm(n)
        u = np.cross(n, [0, 1.0, 0] if abs(n[1]) < 0.9 else [1.0, 0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        m = m if self.hi else 6
        q = [V(c) + r * (u * math.cos(a) + w * math.sin(a)) for a in 2 * math.pi * np.arange(m) / m]
        self.bag.poly(nd, mt, [B(p) for p in q], B(n), kd, v, False)

    def schild(self, mat, c, n, w, h, v=0.0, r=0.004):
        """Aufrechtes Rechteck mit Blickrichtung n in der Längs- oder Querebene"""
        n = V(n)
        side = abs(n[0]) > 0.5
        u = c[2] if side else c[0]
        self.feld(mat, u - w / 2, u + w / 2, c[1] - h / 2, c[1] + h / 2, c[0] if side else c[2], (n[0], n[2]), r, v, False)

    def schutzblech(self, c, R, th0, th1, w=0.046, mat="PlasticBlack"):
        """Gewölbtes Schutzblech um die Achse c"""
        nd, mt, kd = K.resolve(mat)
        n = 5 if self.hi else 2
        x = np.linspace(-w / 2, w / 2, n)
        hoch = 0.010 * (1.0 - (2 * x / w) ** 2)
        G = []
        th = np.linspace(th0, th1, 34 if self.hi else 8)
        for k, a in enumerate(th):
            e = 0.35 if k in (0, len(th) - 1) else 1.0            # Enden schmaler, das ergibt runde Ecken
            ring = [pol(c, R + q, a, s * (0.72 + 0.28 * e)) for s, q in zip(x, hoch)] + [pol(c, R + q - 0.0018, a, s * (0.72 + 0.28 * e)) for s, q in zip(x[::-1], hoch[::-1])]
            G.append(B(np.array(ring)) * [1.0, -1.0, 1.0])
        self._tube(nd, mt, kd, G, False)


def K_earcut(q):
    """Einfaches Vieleck (gegen den Uhrzeigersinn) in Dreiecke zerlegen"""
    idx, out = list(range(len(q))), []
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1
        best = None
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = q[i], q[j], q[l]
            s = cr(a, b, c)
            if s <= 1e-12:
                continue
            if any(cr(a, b, q[o]) > -1e-12 and cr(b, c, q[o]) > -1e-12 and cr(c, a, q[o]) > -1e-12 for o in idx if o not in (i, j, l)):
                continue
            d = np.linalg.norm(c - a)
            if best is None or d < best[0]:
                best = (d, k, (i, j, l))
        if best is None:                                         # fast entartet: Ecke ohne Fläche entfernen
            idx.pop(min(range(len(idx)), key=lambda k: abs(cr(q[idx[k - 1]], q[idx[k]], q[idx[(k + 1) % len(idx)]]))))
            continue
        out.append(best[2])
        idx.pop(best[1])
    out.append(tuple(idx))
    return np.array(out)


# ---------------------------------------------------------------------------------------------- Laufrad
FELGE = 0.311                        # Halbmesser am Felgenhorn (622 mm)


def speichen(bag, xf, rf, rr=0.297, xr=0.004, n=48):
    """Zwei flache Kegel vom Nabenflansch zur Felge. Die Speichen zeichnet bike_spokes.gdshader, UV = Lage zur Nabe (y, z)"""
    a = np.linspace(0, 2 * math.pi, n + 1)
    for sg in (1.0, -1.0):
        P = np.array([[(sg * x, -r * math.sin(q), r * math.cos(q)) for q in a] for x, r in ((xf, rf), (xr, rr))])
        T = np.concatenate([np.stack([P[0, :-1], P[1, :-1], P[1, 1:]], 1), np.stack([P[0, :-1], P[1, 1:], P[0, 1:]], 1)])
        N = np.broadcast_to([sg, 0.0, 0.0], T.shape)
        bag.add("Wheel", "Spokes", T, N, T[..., 2], -T[..., 1], False, "bl")


def laufrad(D, r, tw, hinten, schaltung, ritzel=18):
    """Laufrad um die eigene Nabe"""
    bag, hi = D.bag, D.hi
    n = 64 if hi else 18
    L = lambda mat, prof, turn=1.0, nn=None, **k: I.lathe(bag, "Wheel", mat, prof, nn or n, turn=turn, **k)
    h = tw / 2
    rc = FELGE + 0.5 * (r - FELGE)                               # Mitte des Reifenquerschnitts
    ry = 0.5 * (r - FELGE) + 0.001
    if not hi:
        L("Rubber", [(0.012, FELGE), (h, rc), (0.55 * h, r - 0.004), (-0.55 * h, r - 0.004), (-h, rc), (-0.012, FELGE)])
        L("Rim", [(0.0125, FELGE), (0.010, 0.292), (-0.010, 0.292), (-0.0125, FELGE)], -1.0)
        return
    # Reifen: Flanken rund, Lauffläche mit zwei Rillen
    q = [math.radians(a) for a in (-58, -40, -22, -4, 14, 30, 43)]
    side = [(h * math.cos(a), rc + ry * math.sin(a)) for a in q]
    tread = [(h * 0.60, r - 0.0065), (h * 0.58, r - 0.0078), (h * 0.50, r - 0.0066), (h * 0.47, r - 0.0045), (h * 0.24, r - 0.0012), (h * 0.21, r - 0.0030), (h * 0.12, r - 0.0030), (h * 0.09, r - 0.0004)]
    prof = side + tread + [(-x, y) for x, y in tread[::-1]] + [(-x, y) for x, y in side[::-1]]
    k0 = len(side)
    L("Rubber", prof, sharp=[k0 + 1, k0 + 2, k0 + 4, k0 + 6, len(prof) - k0 - 7, len(prof) - k0 - 5, len(prof) - k0 - 3, len(prof) - k0 - 2])
    # Reflexstreifen auf beiden Flanken
    a0, a1 = math.radians(-13), math.radians(1)
    for sg in (1.0, -1.0):
        st = [(sg * (h * math.cos(a) + 0.0005), rc + ry * math.sin(a)) for a in np.linspace(a0, a1, 3)]
        L("ReflexTape", st if sg > 0 else st[::-1], v=TAPE["white"] + 0.5)
    # Felge: Hohlkammer mit Bremsflanke
    ro = [(0.0110, FELGE + 0.004), (0.0125, FELGE + 0.003), (0.0125, FELGE - 0.0085), (0.0112, FELGE - 0.0105), (0.0075, 0.2935), (0.0, 0.2915)]
    L("Rim", ro + [(-x, y) for x, y in ro[-2::-1]], -1.0, sharp=[2, 3, 7, 8])
    # Ventil
    D.rund("Satin", (0.0, -0.291, 0.0), (0.0, 1.0, 0.0), [(0.0, 0.0030), (0.022, 0.0030), (0.023, 0.0021), (0.034, 0.0021), (0.035, 0.0004)], 8)
    # Nabe: vorn mit Dynamo, hinten mit Schaltnabe oder Ritzelpaket
    if hinten:
        xf, rf, rb = (0.029, 0.034, 0.031) if not schaltung else (0.026, 0.028, 0.017)
    else:
        xf, rf, rb = 0.026, 0.035, 0.033
    body = [(xf + 0.0125, 0.012), (xf + 0.010, rb * 0.62), (xf + 0.0022, rf * 0.80), (xf + 0.0018, rf), (xf - 0.0014, rf), (xf - 0.0020, rb)]
    L("Satin", body + [(-x, y) for x, y in body[::-1]], nn=36, sharp=[2, 3, 4, 5, 6, 7, 8, 9])
    speichen(bag, xf, rf - 0.003)
    if hinten:
        teeth = [(0.0440, ritzel)] if not schaltung else [(0.0335 + 0.0038 * i, z) for i, z in enumerate((30, 26, 23, 20, 17, 15, 13, 11))]
        for x, z in teeth:
            zahnkranz(D, x, z, 0.0021, "RimDark", 0.012, node="Wheel")
        L("RimDark", [(teeth[-1][0] + 0.005, 0.006), (teeth[-1][0] + 0.004, 0.0155), (0.033, 0.0215)], nn=20)


def zahnkranz(D, x, z, th, mat, ri, node=None):
    """Kettenblatt oder Ritzel: Scheibe mit z Zähnen, Halbzoll-Teilung"""
    nd, mt, kd = K.resolve(mat)
    R = 0.0127 / (2 * math.sin(math.pi / z))
    m = 4 * z if D.hi else 14
    a = 2 * math.pi * np.arange(m + 1) / m
    ro = np.where((np.arange(m + 1) % 4) < 2, R + 0.0030, R - 0.0032) if D.hi else np.full(m + 1, R)
    ring = lambda r, xx: np.stack([np.full(m + 1, xx), np.cos(a) * r, np.sin(a) * r], 1)
    for sg in (1.0, -1.0):
        o, i = ring(ro, x + sg * th / 2), ring(np.full(m + 1, ri), x + sg * th / 2)
        T = np.concatenate([np.stack([i[:-1], o[:-1], o[1:]], 1), np.stack([i[:-1], o[1:], i[1:]], 1)])
        D.bag.add(node or nd, mt, T, np.broadcast_to([sg, 0.0, 0.0], T.shape), kd, 0.0, False, "bl")
    if D.hi:
        p, q = ring(ro, x - th / 2), ring(ro, x + th / 2)
        n = np.cross(q[:-1] - p[:-1], p[1:] - p[:-1])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        n *= np.sign(np.sum(n * (p[:-1] + p[1:]) * [0, 1, 1], axis=1, keepdims=True))
        T = np.concatenate([np.stack([p[:-1], q[:-1], q[1:]], 1), np.stack([p[:-1], q[1:], p[1:]], 1)])
        D.bag.add(node or nd, mt, T, np.repeat(np.concatenate([n, n])[:, None], 3, 1), kd, 0.0, False, "bl")


# ---------------------------------------------------------------------------------------------- Rahmen
def rahmen(D, R):
    """Rahmen mit Sattel, Schutzblech, Gepäckträger, Kette und Hinterradbremse"""
    S = lambda s: V(R.tret) + V(R.sitzrohr) * s                  # Punkt auf dem Sitzrohr
    L = lambda t: V(R.lenk0) + V(R.achse) * t                    # Punkt auf der Lenkachse
    bb, ra, k = V(R.tret), V(R.hinten), D.hi
    t0, t1 = R.kopf
    lack = lambda pts, r, **q: D.stab("CarPaint", pts, r, **{"m": 14, "cap": False, **q})
    st = R.sattel_s - R.stuetze                                   # Oberkante des Sitzrohrs
    lack([S(0.0), S(st)], 0.0165)
    lack([L(t0), L(t1)], (0.0220, 0.0195, 0.0195, 0.0215), m=18, cap=True)
    if R.rahmen == "tief":
        # Zentralrohr mit tiefem Durchstieg
        a, b = L(0.5 * (t0 + t1)), bb + V(0, 0.055, -0.012)
        q = [a, a + V(0, -0.105, 0.075), V(0, bb[1] + 0.115, bb[2] - 0.235), V(0, bb[1] + 0.065, bb[2] - 0.090), b]
        lack(K_kurve(q, 22 if k else 7), (0.025, 0.027, 0.028, 0.026), m=18)
        ob = 0.44
        lack([V(0, bb[1] + 0.082, bb[2] - 0.130), S(0.235)], 0.0125)       # kleine Strebe zum Sitzrohr
    else:
        lack([bb, L(t0 + 0.028)], (0.0205, 0.0205, 0.0185), m=18)
        ob = st - 0.030 if R.rahmen == "diamant" else 0.62 * st
        lack([S(ob), L(t1 - 0.026)], 0.0160)
        if R.rahmen == "trapez":
            lack([S(ob - 0.105), L(t1 - 0.026) * 0.55 + S(ob - 0.105) * 0.45 + V(0, -0.028, 0)], 0.0100)
    D.rund("CarPaint", bb, (1, 0, 0), [(-0.0365, 0.0190), (-0.0350, 0.0212), (0.0350, 0.0212), (0.0365, 0.0190)], 24)
    for x, z in ((0.0375, 0.0165), (-0.0375, 0.0165)):
        D.rund("RimDark", bb + V(x, 0, 0), (1, 0, 0), [(-0.003, z), (0.003, z), (0.0035, 0.009)], 18)
    # Hinterbau
    xe = 0.0695
    lack([bb + V(0.030, 0, 0.014), bb + V(0.035, 0.010, 0.085), V(0.047, ra[1] - 0.045, ra[2] - 0.290), V(xe, ra[1] - 0.006, ra[2] - 0.028)], (0.0110, 0.0105, 0.0085), bend=0.06, mirror=True, flach=0.82)
    lack([S(ob) + V(0.014, -0.012, 0.012), V(0.040, *_auf(S(ob), ra, 0.36)), V(xe, ra[1] + 0.028, ra[2] - 0.010)], (0.0090, 0.0082, 0.0070), bend=0.07, mirror=True)
    D.platte("CarPaint", [(ra[1] - 0.018, ra[2] - 0.040), (ra[1] - 0.020, ra[2] + 0.012), (ra[1] + 0.012, ra[2] + 0.020), (ra[1] + 0.044, ra[2] + 0.002), (ra[1] + 0.036, ra[2] - 0.016), (ra[1] + 0.006, ra[2] - 0.030)],
             xe - 0.003, xe + 0.003, 0.006, True)
    if k:
        D.rund("Satin", ra + V(xe, 0, 0), (1, 0, 0), [(0.003, 0.0115), (0.0060, 0.0115), (0.0065, 0.0095), (0.0135, 0.0095), (0.0145, 0.0060), (0.018, 0.0050), (0.0185, 0.0005)], 12, True)
        # Steuersatz und Sattelklemme
        for t, w in ((t0, -1.0), (t1, 1.0)):
            D.rund("RimDark", L(t), V(R.achse) * w, [(-0.004, 0.0226), (0.006, 0.0232), (0.010, 0.0200), (0.011, 0.0120)], 24)
        D.rund("RimDark", S(st), R.sitzrohr, [(-0.014, 0.0200), (-0.0135, 0.0206), (-0.001, 0.0206), (0.0, 0.0195), (0.001, 0.0140)], 24)
        D.rund("RimDark", S(st - 0.007) + V(0, 0, 0.022), (1, 0, 0), [(-0.013, 0.0045), (0.013, 0.0045)], 10)
        D.stab("RimDark", [S(st - 0.007) + V(-0.015, 0, 0.022), S(st - 0.007) + V(-0.021, 0.004, 0.006), S(st - 0.007) + V(-0.022, 0.006, -0.030)], (0.0045, 0.0035), bend=0.01, m=8, flach=0.6)
    D.stab("Satin", [S(st - 0.02), S(R.sattel_s - 0.052)], 0.0136, m=16)
    sattel(D, R)
    kette(D, R)
    # Schutzblech mit Streben
    if R.schutz:
        D.schutzblech(ra, R.r + 0.017, -8.0, 172.0)
        if k:
            for th in (8.0, 38.0):
                p = pol(ra, R.r + 0.016, th)
                D.stab("Satin", [p + V(0.023, 0, 0), ra + V(xe + 0.004, 0.020, 0.012)], 0.0017, m=6, mirror=True)
    traeger(D, R)
    # Hinterradbremse an den Sitzstreben
    bremse(D, ra, math.degrees(math.atan2(S(ob)[1] - ra[1], S(ob)[2] - ra[2])), 0.014)
    # Seitenständer, eingeklappt an der linken Kettenstrebe
    a = V(-0.052, bb[1] - 0.006, bb[2] + 0.075)
    D.klotz("PlasticBlack", a + V(-0.016, -0.012, -0.018), a + V(0.030, 0.014, 0.020), 0, 0.005)
    D.stab("PlasticBlack", [a, a + V(-0.030, 0.010, 0.060), a + V(-0.034, 0.028, 0.285)], (0.0085, 0.0070), bend=0.04, m=8)
    D.stab("PlasticBlack", [a + V(-0.034, 0.028, 0.283), a + V(-0.036, 0.026, 0.312)], (0.0095, 0.0110), m=8)
    if not k:
        return
    if R.name != "rad_stadt":                                    # Flasche im Halter am Unterrohr
        e = L(t0 + 0.028) - bb
        e = e / np.linalg.norm(e)
        up = np.cross([1.0, 0, 0], e)
        up = up if up[1] > 0 else -up
        o = bb + e * 0.115 + up * 0.060
        D.rund("ReflexRed" if R.name == "rad_trapez" else "Satin", o, e, [(0.0, 0.0300), (0.004, 0.0355), (0.080, 0.0360), (0.086, 0.0335), (0.094, 0.0335), (0.100, 0.0360), (0.138, 0.0355), (0.150, 0.0300)], 24)
        D.rund("PlasticBlack", o, e, [(0.150, 0.0290), (0.166, 0.0285), (0.170, 0.0140), (0.186, 0.0130), (0.190, 0.0060)], 18)
        for h in (0.020, 0.095):
            ring = [o + e * h + 0.0385 * (up * math.cos(q) + V(1, 0, 0) * math.sin(q)) for q in np.linspace(math.radians(40), math.radians(320), 15)]
            D.stab("PlasticBlack", ring, 0.0028, m=6)
        D.stab("PlasticBlack", [o - up * 0.040 - e * 0.004, o - up * 0.040 + e * 0.130], 0.0055, m=6, flach=2.0)
    else:                                                        # Rahmenschloss an den Sitzstreben
        a = _auf(S(ob), ra, 0.36)
        c = V(0.0, a[0], a[1])
        e = V(ra - S(ob)) / np.linalg.norm(ra - S(ob))
        w = np.cross([1.0, 0, 0], e)
        w = w if w[2] > 0 else -w
        D.stab("PlasticBlack", [c + w * (0.020 + 0.050 * math.cos(q)) + V(0.056, 0, 0) * math.sin(q) for q in np.linspace(math.radians(-150), math.radians(150), 21)], 0.0105, m=8)
        D.klotz("PlasticBlack", c + V(-0.075, -0.030, -0.006), c + V(-0.045, 0.030, 0.034), 1, 0.008)


def _auf(a, b, t):
    """(y, z) auf der Strecke a-b"""
    return a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t


def K_kurve(pts, n):
    """Catmull-Rom durch räumliche Punkte"""
    p = np.array(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    m = len(p) - 3
    for s in np.linspace(0, m, n):
        i = min(int(s), m - 1)
        t = s - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def sattel(D, R):
    """Sattel: Nase vorn, Sitzfläche hinten. Die Decke liegt im Sitzpunkt genau auf der Höhe aus haltung.py"""
    nd, mt, kd = K.resolve("PlasticBlack")
    o = V(R.sattel)
    breit = 0.105 if R.name == "rad_stadt" else 0.080
    #        z       halbe Breite     Höhe über dem Sitzpunkt, Dicke
    form = [(-0.160, 0.010, 0.000, 0.012), (-0.153, 0.019, 0.007, 0.024), (-0.120, 0.022, 0.010, 0.032), (-0.070, 0.027, 0.007, 0.036), (-0.030, 0.42 * breit, 0.003, 0.038),
            (0.010, 0.68 * breit, 0.000, 0.042), (0.050, 0.93 * breit, 0.004, 0.048), (0.080, breit, 0.010, 0.050), (0.103, 0.90 * breit, 0.013, 0.042), (0.116, 0.62 * breit, 0.008, 0.026)]
    a = np.array(form)
    z = np.linspace(a[0, 0], a[-1, 0], 18 if D.hi else 6)
    from cars_lib import pchip
    kurven = [pchip([(p[0], p[i]) for p in form]) for i in (1, 2, 3)]
    w, h, d = (np.array([f(float(q)) for q in z]) for f in kurven)
    G = []
    m = 20 if D.hi else 8
    for zz, ww, hh, dd in zip(z, w, h, d):
        ring = []
        for q in 2 * math.pi * (np.arange(m) + 0.5) / m:
            c, s = math.cos(q), math.sin(q)
            x = ww * math.copysign(abs(c) ** 0.80, c)
            y = hh - 0.30 * dd * (x / max(ww, 1e-6)) ** 2 if s > 0 else hh - dd * (0.30 + 0.70 * abs(s) ** 0.6 * (1.0 if ww > 0.03 else 0.8))
            if s > 0:
                y -= 0.004 * math.exp(-(x / 0.010) ** 2)          # Entlastungsmulde in der Mitte
            ring.append((o[0] + x * D.dick, -(o[2] + zz), o[1] + y))
        G.append(ring)
    D._tube(nd, mt, kd, G, False)
    if D.hi:
        # Streben, Klemmkopf und Naht am Rand
        for sg in (1.0, -1.0):
            D.stab("Satin", [o + V(sg * 0.012, -0.030, -0.125), o + V(sg * 0.022, -0.046, -0.070), o + V(sg * 0.022, -0.047, 0.030), o + V(sg * 0.040, -0.028, 0.085)], 0.0035, m=8, bend=0.03)
        c = o + V(0, -0.050, 0.0)
        D.klotz("RimDark", c + V(-0.028, -0.012, -0.020), c + V(0.028, 0.010, 0.020), 0, 0.006)
        D.schild("ReflexRed", o + V(0, -0.050, 0.108), (0, 0, 1), 0.050, 0.022)


def kette(D, R):
    """Kette über Kettenblatt und Ritzel, dazu Schaltwerk oder Kettenschutz"""
    bb, ra = V(R.tret), V(R.hinten)
    x = 0.0445
    r1 = 0.0127 / (2 * math.sin(math.pi / R.zaehne))
    r2 = 0.0127 / (2 * math.sin(math.pi / R.ritzel))
    n = 12 if D.hi else 4
    top = [pol(bb, r1, a, x) for a in np.linspace(268, 96, n)]     # vorn um das Kettenblatt von unten nach oben
    back = [pol(ra, r2, a, x) for a in np.linspace(94, -80, n // 2 + 2)]
    if R.schaltung and D.hi:
        j1, j2 = ra + V(x, -0.070, 0.012), ra + V(x, -0.128, -0.012)
        low = [j1 + V(0, 0.004, 0.019), j1 + V(0, -0.016, 0.004), j2 + V(0, 0.018, -0.012), j2 + V(0, -0.006, -0.018), j2 + V(0, -0.019, 0.002)]
        back = [pol(ra, r2, a, x) for a in np.linspace(94, -20, 7)]
        for j in (j1, j2):
            D.rund("LampBlack", j, (1, 0, 0), [(-0.0035, 0.0165), (0.0035, 0.0165), (0.0040, 0.006)], 16)
        D.platte("RimDark", [(j1[1] + 0.012, j1[2] - 0.010), (j1[1] + 0.012, j1[2] + 0.012), (j2[1] - 0.010, j2[2] + 0.012), (j2[1] - 0.012, j2[2] - 0.010)], x + 0.006, x + 0.009, 0.008)
        D.klotz("RimDark", ra + V(x + 0.004, -0.070, 0.004), ra + V(x + 0.028, -0.026, 0.034), 1, 0.008)
        top = [bb + V(x, -r1, 0.0)] + top[1:]
        # die Kette läuft vom unteren Röllchen nach vorn zurück
        loop = top + back + low
    else:
        loop = top + back
    loop = np.array(loop + [loop[0]])
    D.stab("RimDark", loop, 0.0046, m=6 if D.hi else 4, cap=False, flach=0.75)
    if R.schaltung:
        return
    # Kettenschutz: halbhohe Schale außen neben der Kette
    q = [pol(bb, r1 + 0.024, a, 0.0) for a in np.linspace(-14 + 180, 96, 9)] + [pol(ra, r2 + 0.022, a, 0.0) for a in np.linspace(92, 10, 5)]
    q += [ra + V(0, -0.010, 0.030), ra + V(0, 0.000, -0.060), bb + V(0, 0.020, 0.130), bb + V(0, 0.012, -r1 - 0.010)]
    D.platte("PlasticBlack", [(p[1], p[2]) for p in q], 0.0535, 0.0570)


def bremse(D, c, th, vor):
    """Felgenbremse: zwei Arme neben der Felge, Beläge, Zug darüber. th = Winkel der Streben um die Achse c"""
    if not D.hi:
        return
    e = pol((0, 0, 0), 1.0, th)
    w = np.cross([1.0, 0, 0], e)                                  # vor die Streben
    w = w * (1.0 if vor > 0 else -1.0)
    p = lambda x, r, q=0.0: c + e * r + w * (abs(vor) + q) + V(x, 0, 0)
    for sg in (1.0, -1.0):
        D.rund("Satin", p(sg * 0.040, 0.276, -0.012), w, [(0.0, 0.0075), (0.024, 0.0075), (0.026, 0.0050), (0.029, 0.0045)], 10)
        D.stab("Satin", [p(sg * 0.040, 0.270), p(sg * 0.041, 0.310), p(sg * 0.036, 0.375)], (0.0075, 0.0065, 0.0050), m=8, bend=0.02, flach=0.7)
        a, b = p(sg * 0.0205, 0.3055, -0.006), w * 0.030
        D.stab("PlasticBlack", [a - b, a + b], 0.0058, m=8, flach=0.75)
        D.stab("Satin", [p(sg * 0.021, 0.3055), p(sg * 0.046, 0.3055)], 0.0032, m=6)
    D.stab("Satin", [p(0.036, 0.372), p(-0.036, 0.372)], 0.0011, m=4)


def traeger(D, R):
    """Gepäckträger mit Rücklicht, am Tourenrad mit Seitentaschen"""
    ra = V(R.hinten)
    y, z0, z1, xr = ra[1] + R.r + 0.050, ra[2] - 0.170, ra[2] + 0.215, 0.058
    D.stab("PlasticBlack", [V(0.030, y - 0.004, z0 - 0.055), V(xr, y, z0), V(xr, y, z1), V(0.030, y, z1 + 0.020), V(-0.030, y, z1 + 0.020), V(-xr, y, z1), V(-xr, y, z0), V(-0.030, y - 0.004, z0 - 0.055)], 0.0052, m=8, bend=0.03)
    for z in np.linspace(z0, z1 - 0.02, 4 if D.hi else 2):
        D.stab("PlasticBlack", [V(xr, y, z), V(-xr, y, z)], 0.0042, m=6)
    if D.hi:
        for x in (-0.020, 0.020):
            D.stab("PlasticBlack", [V(x, y + 0.001, z0 - 0.052), V(x, y + 0.001, z1 + 0.020)], 0.0038, m=6)
    foot = ra + V(0.078, 0.026, 0.004)
    for z in (ra[2] + 0.015, ra[2] + 0.165):
        D.stab("PlasticBlack", [V(xr, y, z), foot], 0.0048, m=8, mirror=True)
    # Rücklicht mit Rückstrahler unter dem hinteren Bügel
    c = V(0, y - 0.022, z1 + 0.026)
    D.klotz("PlasticBlack", c + V(-0.042, -0.019, -0.014), c + V(0.042, 0.021, 0.004), 0, 0.006)
    D.schild("ReflexRed", c + V(0, -0.006, 0.0045), (0, 0, 1), 0.078, 0.022)
    D.schild("TaillightEmit", c + V(0, 0.012, 0.0047), (0, 0, 1), 0.070, 0.012)
    if not R.taschen:
        return
    for sg in (1.0, -1.0):
        m = V(sg * (xr + 0.074), y - 0.150, ra[2] + 0.060)
        D.rbox("Tarp", B(m) * [1, -1, 1], (0.125 * D.dick, 0.290 * D.dick, 0.330 * D.dick), r=0.42, n=(10, 24) if D.hi else (3, 8), taper=(0.92, 1.10))
        if not D.hi:
            continue
        # Rollverschluss, Schnallenriemen, Rückstrahler
        D.stab("Tarp", [m + V(0, 0.172, -0.150), m + V(0, 0.180, 0.0), m + V(0, 0.172, 0.150)], (0.013, 0.018, 0.013), m=10, flach=1.35)
        for z in (-0.085, 0.085):
            D.stab("PlasticBlack", [m + V(sg * 0.010, 0.190, z), m + V(sg * 0.052, 0.140, z), m + V(sg * 0.0635, 0.060, z), m + V(sg * 0.0640, -0.030, z)], 0.0105, m=6, bend=0.03, flach=0.16)
            D.klotz("PlasticBlack", m + V(sg * 0.0600, 0.028, z - 0.014), m + V(sg * 0.0720, 0.064, z + 0.014), 1, 0.003)
        D.schild("ReflexTape", m + V(sg * 0.0665, -0.075, 0.0), (sg, 0, 0), 0.100, 0.045, TAPE["white"] + 0.5, 0.006)


# ---------------------------------------------------------------------------------------------- Gabel, Lenker
def gabel(D, R):
    """Alles, was sich mit dem Lenker dreht, außer dem Vorderrad"""
    L = lambda t: V(R.lenk0) + V(R.achse) * t
    va, k = V(R.vorn), D.hi
    t0, t1 = R.kopf
    ach = V(R.achse)
    fwd = np.cross([1.0, 0, 0], ach)
    fwd = fwd if fwd[2] < 0 else -fwd                             # quer zur Lenkachse nach vorn
    # Gabelkopf und Scheiden, unten nach vorn gebogen
    tc = t0 - 0.017
    D.stab("CarPaint", [L(tc) + V(-0.050, -0.010, 0), L(tc) + V(-0.030, 0.004, 0), L(tc) + V(0.030, 0.004, 0), L(tc) + V(0.050, -0.010, 0)], (0.0130, 0.0165, 0.0165, 0.0130), m=14, bend=0.02)
    xe = 0.0515
    D.stab("CarPaint", [L(tc) + V(0.047, 0, 0), L(0.20) + V(0.049, 0, 0), L(0.075) + V(xe, 0, 0) + fwd * 0.012, va + V(xe, 0.016, 0.004)], (0.0135, 0.0130, 0.0095, 0.0080), m=12, bend=0.10, mirror=True, flach=0.80, cap=True)
    D.platte("CarPaint", [(va[1] - 0.015, va[2] - 0.012), (va[1] - 0.015, va[2] + 0.012), (va[1] + 0.024, va[2] + 0.012), (va[1] + 0.024, va[2] - 0.010)], xe - 0.003, xe + 0.003, 0.007, True)
    if k:
        D.rund("Satin", va + V(xe, 0, 0), (1, 0, 0), [(0.003, 0.0110), (0.0060, 0.0110), (0.0065, 0.0090), (0.0130, 0.0090), (0.0140, 0.0055), (0.017, 0.0045), (0.0175, 0.0005)], 12, True)
    # Schaft, Vorbau
    tv = R.vorbau
    C = V(R.klemme)
    D.stab("RimDark" if R.lenker == "flach" else "Satin", [L(t1 + 0.004), L(tv - 0.016)], 0.0172 if R.lenker == "flach" else 0.0125, m=18)
    D.rund("Satin", L(tv), ach, [(-0.021, 0.0165), (-0.019, 0.0190), (0.019, 0.0190), (0.021, 0.0165), (0.0215, 0.0040), (0.0200, 0.0005)], 24)
    D.stab("Satin", [L(tv), C], (0.0165, 0.0145, 0.0165), m=14, cap=False)
    D.rund("Satin", C, (1, 0, 0), [(-0.0215, 0.0185), (-0.020, 0.0200), (0.020, 0.0200), (0.0215, 0.0185), (0.0215, 0.0120)], 20)
    # Lenker
    g = {sd: V(R.griff[0] * (1 if sd == "R" else -1), R.griff[1], R.griff[2]) for sd in "LR"}
    ax = {sd: V(R.griffachse(sd)) for sd in "LR"}
    halb = 0.066
    if R.lenker == "flach":
        q = lambda sd: [g[sd] - ax[sd] * halb, g[sd] + ax[sd] * (halb + 0.030), C + V(0.060 if sd == "R" else -0.060, 0, 0)]
    else:
        s = lambda sd: 1.0 if sd == "R" else -1.0
        q = lambda sd: [g[sd] - ax[sd] * halb, g[sd] + ax[sd] * (halb + 0.035), C + V(0.150 * s(sd), 0.012, -0.022), C + V(0.050 * s(sd), 0, 0)]
    D.stab("Satin", q("L") + q("R")[::-1], 0.0111, m=14, bend=0.055)
    for sd, sg in (("L", -1.0), ("R", 1.0)):
        o, a = g[sd], ax[sd]
        # Griff: weicher Gummi mit Bund innen, Endkappe außen
        D.rund("PlasticBlack", o, a, [(-halb - 0.004, 0.0100), (-halb - 0.003, GRIFF_R + 0.0005), (-halb + 0.004, GRIFF_R + 0.0010), (-halb + 0.010, GRIFF_R - 0.0005), (0.0, GRIFF_R), (halb - 0.010, GRIFF_R - 0.0005),
                                       (halb - 0.002, GRIFF_R + 0.0025), (halb, GRIFF_R + 0.0015), (halb + 0.001, 0.0112)], 20)
        if not k:
            continue
        # Bremsgriff: Schelle, Gehäuse, Hebel vor und unter den Fingern
        down = V(0, -1.0, 0) - a * (-a[1])
        vor = np.cross(a, V(0, 1.0, 0))
        vor = vor if vor[2] < 0 else -vor
        h = o + a * (halb + 0.022)
        D.rund("RimDark", h, a, [(-0.007, 0.0135), (-0.006, 0.0150), (0.006, 0.0150), (0.007, 0.0135)], 16)
        p = h + vor * 0.024 + down * 0.008
        D.stab("RimDark", [h + vor * 0.012, p, p + a * 0.026 + vor * 0.004], (0.0085, 0.0085, 0.0060), m=10, bend=0.008)
        D.stab("RimDark", [p + vor * 0.004, p - a * 0.030 + vor * 0.018 + down * 0.006, p - a * 0.075 + vor * 0.022 + down * 0.012, p - a * 0.112 + vor * 0.024 + down * 0.013], (0.0070, 0.0060, 0.0050, 0.0062), m=10, bend=0.02, flach=0.62, quer=tuple(down))
        # Schalter rechts, Klingel links
        s = o + a * (halb + 0.044)
        if sg > 0:
            D.rund("PlasticBlack", s, a, [(-0.012, 0.0130), (-0.010, 0.0165), (0.010, 0.0165), (0.012, 0.0130)], 16)
            D.klotz("PlasticBlack", s + V(-0.016, 0.008, -0.030), s + V(0.016, 0.027, 0.004), 0, 0.005)
        else:
            D.rund("PlasticBlack", s, a, [(-0.006, 0.0130), (-0.005, 0.0140), (0.005, 0.0140), (0.006, 0.0130)], 12)
            D.rund("RimDark", s + V(0, 0.013, 0), (0, 1, 0), [(0.0, 0.0220), (0.004, 0.0235), (0.012, 0.0215), (0.019, 0.0140), (0.022, 0.0040), (0.023, 0.0004)], 20)
        # Züge: weiter Bogen vor dem Steuerrohr
        z = p + a * 0.026 + vor * 0.004
        D.stab("LampBlack", K_kurve([z, z + a * 0.050 + vor * 0.022, V(sg * 0.050, C[1] - 0.030, C[2] - 0.055), L(t1 - 0.02) + fwd * 0.060 + V(sg * 0.014, 0, 0), L(t0 + 0.055) + fwd * 0.031 + V(-sg * 0.008, 0, 0)], 20), 0.0024, m=6)
    bremse(D, va, math.degrees(math.atan2(L(tc)[1] - va[1], L(tc)[2] - va[2])), -0.020)
    if R.schutz:
        D.schutzblech(va, R.r + 0.017, -18.0, 104.0)
        if k:
            for th in (-8.0, 24.0):
                D.stab("Satin", [pol(va, R.r + 0.016, th) + V(0.023, 0, 0), va + V(xe + 0.004, 0.016, 0.004)], 0.0017, m=6, mirror=True)
    # Scheinwerfer am Gabelkopf mit weißem Rückstrahler darunter
    c = L(tc) + fwd * 0.075 + V(0, 0.040, 0)
    D.stab("RimDark", [L(tc) + fwd * 0.014, L(tc) + fwd * 0.045 + V(0, 0.006, 0), c + V(0, -0.018, 0.012)], 0.0040, m=6, bend=0.015, flach=2.0)
    D.rund("PlasticBlack", c, (0, 0, -1), [(-0.030, 0.0080), (-0.026, 0.0180), (-0.010, 0.0250), (0.014, 0.0275), (0.018, 0.0275), (0.0185, 0.0245)], 24)
    D.scheibe("HeadlightEmit", c + V(0, 0, -0.0190), (0, 0.02, -1), 0.0245)
    D.scheibe("Reflector", c + V(0, -0.036, -0.0120), (0, 0, -1), 0.0130, m=12)
    if R.korb:
        korb(D, C + V(0, -0.055, -0.185))


def korb(D, o):
    """Weidenkorb am Lenker: geflochtene Wand, dicker Rand, Boden"""
    nd, mt, kd = K.resolve("Wicker")
    w, l, h = 0.170, 0.125, 0.115
    m = 40 if D.hi else 8

    def ring(t, e=0.0):
        s = (0.84 + 0.16 * t)
        r = []
        for a in 2 * math.pi * (np.arange(m) + 0.5) / m:
            c, q = math.cos(a), math.sin(a)
            r.append((o[0] + (w * s - e) * math.copysign(abs(c) ** 0.55, c), -(o[2] + (l * s - e) * math.copysign(abs(q) ** 0.55, q)), o[1] - h + 2 * h * t))
        return r

    n = 6 if D.hi else 2
    hoehe = [*np.linspace(0, 1, n), 1.0, *np.linspace(1, 0.05, n)]
    G = [ring(t) for t in np.linspace(0, 1, n)] + [ring(1.0, 0.012)] + [ring(t, 0.012) for t in np.linspace(1, 0.05, n)]
    # außen und innen in einem Zug, unten innen geschlossen: so sieht man von oben in den Korb
    P = np.array(G)
    c = P.mean(1, keepdims=True)
    um = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P[n - 1], P[n - 1][:1]]), axis=0), axis=1))])
    T, M, U, W = [], [], [], []
    for i in range(len(P) - 1):
        innen = i >= n
        for j in range(m):
            k = (j + 1) % m
            a, b, d, e = P[i, j], P[i + 1, j], P[i + 1, k], P[i, k]
            f = np.cross(b - a, d - a)
            f /= max(np.linalg.norm(f), 1e-9)
            ref = np.array([0, 0, 1.0]) if i == n - 1 else (c[i, 0] - a) * (1.0 if innen else -1.0)
            if f @ ref < 0:
                f = -f
            T += [(a, b, d), (a, d, e)]
            M += [(f, f, f)] * 2
            U += [(hoehe[i], hoehe[i + 1], hoehe[i + 1]), (hoehe[i], hoehe[i + 1], hoehe[i])]
            W += [(um[j], um[j], um[j + 1]), (um[j], um[j + 1], um[j + 1])]
    D.bag.add(nd, mt, np.array(T), np.array(M), kd + 0.02 + 0.45 * np.array(U), np.array(W), False, "bl")
    for p, s in ((P[-1], 1.0), (P[0], -1.0)):
        t = np.array([(p[0], p[i], p[i + 1]) for i in range(1, m - 1)])
        D.bag.add(nd, mt, t, np.broadcast_to([0, 0, s], t.shape), kd, 0.0, False, "bl")
    if D.hi:                                                     # umflochtener Rand und Halter
        r = P[n - 1] * [1.0, -1.0, 1.0]
        r = r[:, [0, 2, 1]]
        D.stab("Wicker", np.vstack([r, r[:2]]) + V(0, 0.002, 0), 0.0095, m=8, cap=False)
        for sg in (1.0, -1.0):
            D.stab("RimDark", [o + V(sg * 0.055, h - 0.030, l - 0.004), o + V(sg * 0.055, h - 0.035, l + 0.050)], 0.0050, m=6)


# ---------------------------------------------------------------------------------------------- Kurbel, Pedale
def kurbel(D, R):
    """Kurbelsatz um das Tretlager, rechte Kurbel nach oben. Orte relativ zum Tretlager"""
    for sg in (1.0, -1.0):
        x = sg * 0.0700
        q = [V(x - sg * 0.006, 0, 0), V(x, sg * R.kurbel * 0.5, 0), V(x + sg * 0.004, sg * R.kurbel, 0)]
        D.stab("Satin", [q[0] - V(0, sg * 0.010, 0)] + q + [q[2] + V(0, sg * 0.012, 0)], (0.0165, 0.0170, 0.0130, 0.0125, 0.0105), m=14, flach=0.48)
        D.rund("RimDark", V(sg * 0.036, 0, 0), (sg, 0, 0), [(0.0, 0.0120), (0.0365, 0.0120), (0.0380, 0.0100), (0.0385, 0.0004)], 16)
        D.rund("Satin", q[2] + V(-sg * 0.006, 0, 0), (sg, 0, 0), [(0.0, 0.0110), (0.018, 0.0110), (0.0185, 0.0060)], 14)
    if D.hi:
        r = 0.0127 / (2 * math.sin(math.pi / R.zaehne))
        zahnkranz(D, 0.0445, R.zaehne, 0.0032, "RimDark" if R.schaltung else "Satin", r - 0.013)
        for i in range(5):                                       # Arme des Sterns
            a = 2 * math.pi * (i + 0.5) / 5
            e = V(0, math.cos(a), math.sin(a))
            D.stab("Satin", [V(0.054, 0, 0) + e * 0.010, V(0.0485, 0, 0) + e * (r - 0.009)], (0.0125, 0.0085), m=8, flach=0.42)
            D.rund("RimDark", V(0.0465, 0, 0) + e * (r - 0.012), (1, 0, 0), [(0.0, 0.0050), (0.0055, 0.0050), (0.0060, 0.0030)], 8)


def pedal(D, sg):
    """Pedal um seine Achse, Trittfläche waagerecht; Ursprung in der Mitte der Trittfläche"""
    w, l, h = 0.0475, 0.0340, PEDAL_H
    D.stab("Satin", [V(-sg * (PEDAL_X - 0.082), 0, 0), V(sg * 0.030, 0, 0)], (0.0070, 0.0055), m=10)
    if not D.hi:
        D.klotz("PlasticBlack", V(-w, -h, -l), V(w, h, l), 0, 0.0)
        return
    D.klotz("PlasticBlack", V(-w + 0.006, -h * 0.75, -0.013), V(w - 0.004, h * 0.75, 0.013), 0, 0.005)
    for s in (1.0, -1.0):
        D.klotz("PlasticBlack", V(-w, -h, s * l - (0.010 if s > 0 else 0.0)), V(w, h, s * l + (0.0 if s > 0 else 0.010)), 0, 0.003)
        D.klotz("PlasticBlack", V(s * w - (0.009 if s > 0 else 0.0), -h * 0.9, -l + 0.004), V(s * w + (0.0 if s > 0 else 0.009), h * 0.9, l - 0.004), 2, 0.003)
        D.schild("ReflexTape", V(0, 0, s * (l + 0.0006)), (0, 0, s), 0.070, 0.015, TAPE["yellow"] + 0.5, 0.003)
    for x in (-0.024, 0.0, 0.024):                               # Stege mit Riffelung
        D.klotz("PlasticBlack", V(x - 0.0025, -h * 0.98, -l + 0.008), V(x + 0.0025, h * 0.98, l - 0.008), 2, 0.001)


# ---------------------------------------------------------------------------------------------- Helm
def helm(bag, fig, zopf):
    """Helm um den Schädel der Figur, Orte relativ zum Kopfgelenk. zopf = hinten höher geschnitten"""
    c, a = fig.schaedel()
    c, a = V(c), V(a)
    kante = lambda az: unterkante(az, zopf)
    dick = lambda el: 0.017 + 0.011 * np.clip(np.sin(np.radians(el)), 0, 1)

    def ort(uv, d=None):
        """uv = flächentreue Lage um den Scheitel: Länge = Winkel vom Scheitel (rad), Richtung = Seitenwinkel"""
        uv = np.asarray(uv, float)
        rho = np.maximum(np.linalg.norm(uv, axis=1), 1e-9)
        el = 90.0 - np.degrees(rho)
        s = np.stack([uv[:, 0] / rho, -uv[:, 1] / rho], 1)         # u rechts, v vorn
        ce, se = np.cos(np.radians(el)), np.sin(np.radians(el))
        e = np.stack([ce * s[:, 0], se, ce * s[:, 1]], 1)
        # leicht nach hinten gestreckt und mit flachen Rippen zwischen den Öffnungen
        r = a + (dick(el)[:, None] if d is None else d) * np.stack([np.ones(len(e)), np.ones(len(e)), 1.0 + 0.30 * np.maximum(e[:, 2], 0)], 1)
        return c + e * r

    f = lambda uv: B(ort(uv))
    ref = lambda uv: B(ort(uv) - c)
    az = np.linspace(0, 180, 40)
    rand = np.array([(math.radians(90 - kante(q)) * math.sin(math.radians(q)), math.radians(90 - kante(q)) * math.cos(math.radians(q))) for q in az])
    sh = K.Sheet("helm", f, ref, rand, "CarPaint", du=0.16, dv=0.16)
    # Lüftungsöffnungen: Mittelreihe und zwei Bahnen je Seite, nach hinten breiter
    for u0, u1, w0, w1, stuecke in ((0.0, 0.0, 0.085, 0.10, ((1.02, 0.52), (0.36, -0.20), (-0.42, -0.98))), (0.36, 0.40, 0.085, 0.105, ((1.02, 0.50), (0.32, -0.28), (-0.50, -1.02))),
                                    (0.72, 0.76, 0.070, 0.095, ((0.78, 0.30), (0.12, -0.42), (-0.62, -0.95)))):
        for v0, v1 in stuecke:
            u = lambda v: K_lerp(u0, u1, (1.0 - v) / 2)
            w = lambda v: 0.5 * K_lerp(w0, w1, (1.0 - v) / 2)
            v0, v1 = max(v0, v1), min(v0, v1)
            if u0 == 0.0:
                p = [(0.0, v0), (0.0, v1), (w(v1), v1 + 0.03), (w(v0), v0 - 0.06)]
            else:
                p = [(u(v0) - 0.6 * w(v0), v0 - 0.02), (u(v1) - w(v1), v1 + 0.02), (u(v1) + w(v1), v1), (u(v0) + 0.6 * w(v0), v0)]
            p = rounded(np.array(p), [0.0, 0.0, 0.028, 0.028] if u0 == 0.0 else 0.028, 4)
            sh.add(p, "LampBlack", 0.015, "PlasticBlack")
            q = offset(p, 0.012)
            q[:, 0] = np.maximum(q[:, 0], 0.0)
            sh.line(np.vstack([q, q[:1]]))
    K.emit_sheet(bag, sh, 0.05, lip=0.7, node="Helm")
    # Kante: Schale nach innen umgelegt, darunter dunkler Schaum
    nd, mt, kd = K.resolve("PlasticBlack")
    aussen = ort(rand)
    innen = ort(rand * 1.012, 0.0)
    tief = ort(rand * 0.62, -0.001)
    G = np.stack([B(aussen), B(aussen * 0.35 + innen * 0.65), B(innen), B(tief)], 0) * [1.0, -1.0, 1.0]
    bag.grid("Helm", mt, G[:2], kd, out=G[2:].mean((0, 1)))
    bag.grid("Helm", mt, G[1:], kd, out=G.mean((0, 1)) + (G.mean((0, 1)) - B(c) * [1.0, -1.0, 1.0]) * 9.0)      # Bezugspunkt außerhalb: sichtbar von innen
    # Riemen: von der Kante vor und hinter dem Ohr über die Wange unter das Kinn
    o = c + V(0, -0.012, 0)
    for vz in (-0.30, 0.34):
        pts = []
        for ph in np.linspace(4, 88, 15):
            q = math.radians(ph)
            t = ph / 88.0
            d = V(math.cos(q), -math.sin(q), K_lerp(vz, -0.46, min(1.0, t * 1.15)) * (0.75 + 0.25 * t))
            d /= np.linalg.norm(d)
            s = fig.haut(tuple(o), tuple(d))
            if s is not None:
                pts.append(o + d * (s + 0.0028))
        if len(pts) < 4:
            continue
        p = np.array(pts)
        p[1:-1] = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]     # Hautunebenheiten überspannt der Riemen
        q = math.degrees(math.atan2(p[0][0] - c[0], -(p[0][2] - c[2])))
        el = math.radians(kante(q) + 3.0)
        start = c + V(math.cos(el) * math.sin(math.radians(q)), math.sin(el), -math.cos(el) * math.cos(math.radians(q))) * (a + 0.003)
        p = np.vstack([start, p])
        riemen(bag, p, c, 0.0075)


def helm_fern(D, R):
    """Helm als Halbschale am Kopf der Haltung mit rechter Kurbel vorn"""
    c, a = (V(q) for q in R.f.schaedel())
    M_, o = R.pose(90.0)[0]["Head"]
    M_, a = np.array(M_), a + 0.022
    az = np.linspace(0, 2 * math.pi, 11)
    G = []
    for t in (0.0, 0.5, 1.0):
        ring = []
        for q in az:
            g = math.degrees(math.acos(math.cos(q)))
            el = math.radians(K_lerp(unterkante(g, R.figur == "frau1"), 89.0, t))
            ring.append(M_ @ (c + a * V(math.cos(el) * math.sin(q), math.sin(el), -math.cos(el) * math.cos(q))) + V(o))
        G.append(ring)
    G = B(np.array(G)) * [1.0, -1.0, 1.0]
    D.bag.grid("Body", "CarPaint", G, 0.0, mirror=False, out=G[0].mean(0))


def K_lerp(a, b, t):
    return a + (b - a) * t


def riemen(bag, p, c, w):
    """Flaches Band entlang p, vom Punkt c weg gerichtet"""
    nd, mt, kd = K.resolve("PlasticBlack")
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = p - c
    n -= t * np.sum(n * t, axis=1, keepdims=True)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    s = np.cross(t, n)
    G = [np.stack([q - m * w, q - m * w * 0.9 + k * 0.0013, q + m * w * 0.9 + k * 0.0013, q + m * w]) for q, m, k in zip(p, s, n)]
    bag.grid("Helm", mt, B(np.array(G)) * [1.0, -1.0, 1.0], kd, mirror=True, out=B(c) * [1.0, -1.0, 1.0])
