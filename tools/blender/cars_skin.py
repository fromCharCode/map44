"""Karosserieflächen für die Pkw-Modelle: stetige Flächenfunktionen statt eines groben Gitters.

Grundgedanke
------------
Jede Karosseriehälfte besteht aus wenigen Flächen, die als Funktion zweier Parameter vorliegen:

    wall    Bug, Flanke und Heck als ein umlaufendes Band (a = Umfangsmaß ab Bugmitte, z = Höhe)
    deck_f  Haube (x, d)                       deck_r  Heckdeckel bzw. Heckklappenkante (x, d)
    side    Fensterband mit Säulen (d, z)      cab     Scheiben und Dach (x, Bogenlänge längs)

In der Parameterebene werden Fugen, Leuchten, Scheiben, Grill usw. als Polygone eingezeichnet und mit einer
bedingten Delaunay-Triangulierung exakt ausgeschnitten. Die Normalen kommen aus der Flächenfunktion selbst, nicht
aus dem Netz: Spiegelungen laufen dadurch ruhig über die Karosserie, egal wie die Dreiecke liegen. Jede Region hat
eine Tiefe; an ihren Grenzen entstehen echte Kanten (Spaltmaße, vertiefte Leuchten, Lufteinlässe).

Koordinaten der Flächen: (x nach rechts, d ab Fahrzeugspitze nach hinten, z nach oben), nur die Hälfte x >= 0;
gespiegelt wird beim Einsammeln. Blender: +Y vorn, Ursprung am Boden mittig zwischen den Achsen.
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

# Teilnummern für das gemeinsame Material „CarDetail“ (UV.x), gleiche Reihenfolge wie in car_detail.gdshader
PART = {n: i for i, n in enumerate((
    "PlasticBlack", "BlackGloss", "Chrome", "Plate", "PlateBlue", "Interior", "InteriorSeat", "Rim", "BrakeDisc",
    "Rubber", "Liner", "Reflector", "ReflexRed", "Satin", "InteriorLight", "Mirror", "Caliper", "LampBlack", "RimDark",
    "Exhaust", "Leather", "Display", "Cluster", "DoorTrim",
    "ReflexTape", "BoxSkin", "Chassis", "Tarp",             # Nutzfahrzeuge (lkw_*.py)
    "Wicker"))}                                               # Fahrräder (rad_build.py): Korbgeflecht
# Teile des Innenraums mit eigener Zeichnung tragen ihre Lage im Bauteil: Nachkommateil von UV.x quer, UV.y hoch (0,02..0,98),
# ganzzahliger Anteil von UV.y = Bauart (SEAT bzw. LEATHER)
SEAT = {"back": 0, "cushion": 1, "bench_back": 2, "bench_cushion": 3, "head": 4}
LEATHER = {"plain": 0, "dash": 1, "wheel": 2, "wing": 3}
TAPE = {"white": 0, "yellow": 1, "red": 2}                   # Farbe der Konturmarkierung, ganzzahliger Anteil von UV.y
PART_NAMES = list(PART)
# Leuchtenarten (UV.x im Knoten „Lights“)
LAMP = {n: i for i, n in enumerate((
    "HeadlightEmit", "IndicatorEmit", "TaillightEmit", "BrakeLightEmit", "DaylightEmit", "ReverseEmit", "TaxiSignEmit",
    "WellEmit", "MarkerEmit"))}                               # 7 gehört den Bussen und Bahnen
MARKER = {"side": 0.0, "front": 0.5, "rear": 0.9}            # Farbe der Umrissleuchten als UV.y: gelb, weiß, rot
# Glasarten (UV.x im Knoten „Glass“)
GLASS = {n: i for i, n in enumerate(("Window", "LensClear", "LensRed", "WindowDark", "WindowRear"))}


# --------------------------------------------------------------------------------------------------
# Eindimensionale Helfer
# --------------------------------------------------------------------------------------------------
def sm(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def table(pts, lo, hi, sigma=0.05, step=0.005):
    """Stützpunkte -> monotone kubische Kurve, geglättet, als schnelle Nachschlagetabelle."""
    from cars_lib import pchip
    f = pchip(pts)
    pad = 4 * sigma + step
    xs = np.arange(lo - pad, hi + pad, step)
    p = sorted(pts)
    ys = np.array([f(min(max(x, p[0][0]), p[-1][0])) for x in xs])
    # Enden geradlinig fortsetzen, damit die Glättung dort nichts verbiegt
    e = 0.02
    sl0 = (f(p[0][0] + e) - f(p[0][0])) / e if len(p) > 1 else 0.0
    sl1 = (f(p[-1][0]) - f(p[-1][0] - e)) / e if len(p) > 1 else 0.0
    ys = np.where(xs < p[0][0], ys + (xs - p[0][0]) * (sl0 if p[0][0] <= lo + 1e-6 else 0.0), ys)
    ys = np.where(xs > p[-1][0], ys + (xs - p[-1][0]) * (sl1 if p[-1][0] >= hi - 1e-6 else 0.0), ys)
    if sigma > 0:
        ys = smooth(ys, sigma / step)
    return lambda x: np.interp(x, xs, ys)


def smooth(ys, s):
    n = int(math.ceil(3.5 * s))
    if n < 1:
        return ys
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    left = 2 * ys[0] - ys[1:n + 1][::-1]
    right = 2 * ys[-1] - ys[-n - 1:-1][::-1]
    return np.convolve(np.concatenate([left, ys, right]), k, mode="valid")


# --------------------------------------------------------------------------------------------------
# Polygone in der Parameterebene
# --------------------------------------------------------------------------------------------------
def P2(pts):
    return np.array([(float(p[0]), float(p[1])) for p in pts])


def resample(pts, seg, closed=False):
    pts = P2(pts)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        n = max(1, int(math.ceil(L / seg - 1e-6)))
        for k in range(1, n + 1):
            out.append(a + (b - a) * k / n)
    out = np.array(out)
    return out[:-1] if closed else out


def area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def ccw(p):
    p = P2(p)
    return p if area(p) > 0 else p[::-1]


def rounded(poly, r, n=4):
    """Ecken eines geschlossenen Polygons ausrunden; r als Zahl oder Liste je Ecke."""
    p = P2(poly)
    m = len(p)
    rs = [r] * m if np.isscalar(r) else list(r)
    out = []
    for i in range(m):
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]
        v1, v2 = a - b, c - b
        l1, l2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if l1 < 1e-6 or l2 < 1e-6:
            continue
        v1, v2 = v1 / l1, v2 / l2
        co = float(np.clip(v1 @ v2, -1, 1))
        ang = math.acos(co)
        if rs[i] <= 0 or ang > math.radians(172):
            out.append(b)
            continue
        t = min(rs[i] / math.tan(ang / 2), 0.46 * l1, 0.46 * l2)
        for k in range(n + 1):
            s = k / n
            out.append((1 - s) ** 2 * (b + v1 * t) + 2 * s * (1 - s) * b + s * s * (b + v2 * t))
    return np.array(out)


def offset(poly, w):
    """Geschlossenes Polygon um w nach außen versetzen (negativ = nach innen)."""
    p = ccw(poly)
    a, b, c = np.roll(p, 1, 0), p, np.roll(p, -1, 0)
    e1, e2 = b - a, c - b
    n1 = np.stack([e1[:, 1], -e1[:, 0]], 1) / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9)
    n2 = np.stack([e2[:, 1], -e2[:, 0]], 1) / np.maximum(np.linalg.norm(e2, axis=1, keepdims=True), 1e-9)
    m = n1 + n2
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    d = np.maximum(np.sum(m * n1, 1, keepdims=True), 0.5)
    return p + m * w / d


def ribbon(pts, w, closed=False):
    """Linienzug -> schmales Polygon der Breite w (offen) bzw. (außen, innen) bei geschlossenem Zug."""
    p = P2(pts)
    if closed:
        return offset(p, w / 2), offset(p, -w / 2)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2
    return np.vstack([p + n, (p - n)[::-1]])


def curve(pts, n=24):
    """Glatte Kurve (Catmull-Rom, zentripetal) durch die Punkte."""
    p = P2(pts)
    if len(p) < 3:
        return resample(p, np.linalg.norm(p[-1] - p[0]) / n)
    ext = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1:i + 3]
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0), 1e-6) ** 0.5
        t2 = t1 + max(np.linalg.norm(p2 - p1), 1e-6) ** 0.5
        t3 = t2 + max(np.linalg.norm(p3 - p2), 1e-6) ** 0.5
        k = max(2, int(n / (len(p) - 1)))
        for q in range(k):
            t = t1 + (t2 - t1) * q / k
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(p[-1])
    return np.array(out)


def inside(poly, q):
    """Punkt-in-Polygon für viele Punkte (gerade/ungerade)."""
    p = np.asarray(poly)
    x, y = q[:, 0], q[:, 1]
    r = np.zeros(len(q), bool)
    lo, hi = p.min(0), p.max(0)
    cand = (x >= lo[0]) & (x <= hi[0]) & (y >= lo[1]) & (y <= hi[1])
    if not cand.any():
        return r
    xc, yc = x[cand], y[cand]
    rc = np.zeros(len(xc), bool)
    a, b = p, np.roll(p, -1, 0)
    for (ax, ay), (bx, by) in zip(a, b):
        if ay == by:
            continue
        c = (ay > yc) != (by > yc)
        rc ^= c & (xc < (bx - ax) * (yc - ay) / (by - ay) + ax)
    r[cand] = rc
    return r


def seg_dist(q, A, B, chunk=1500):
    """Kleinster Abstand der Punkte q zu den Strecken A[i]-B[i]."""
    out = np.full(len(q), 1e9)
    if len(A) == 0:
        return out
    ab = B - A
    L2 = np.maximum((ab ** 2).sum(1), 1e-18)
    for i in range(0, len(q), chunk):
        p = q[i:i + chunk, None, :]
        t = np.clip(((p - A[None]) * ab[None]).sum(2) / L2[None], 0, 1)
        d = p - (A[None] + t[..., None] * ab[None])
        out[i:i + chunk] = np.sqrt((d ** 2).sum(2)).min(1)
    return out


class Region:
    """Ausgeschnittene Fläche. mat = None lässt ein Loch (nur die Laibung wird gebaut)."""
    __slots__ = ("poly", "mat", "depth", "node", "wall", "kind", "holes", "back", "v")

    def __init__(self, poly, mat, depth=0.0, wall=None, kind=0, holes=(), back=None, v=None):
        self.poly, self.mat, self.depth, self.wall, self.kind = P2(poly), mat, depth, wall, kind
        self.holes = [P2(h) for h in holes]
        self.back = back
        self.v = v                      # Funktion uv -> freier Wert je Ecke (UV.y), z. B. Abstand vom Scheibenrand


class Sheet:
    def __init__(self, name, func, refn, boundary, mat="CarPaint", du=0.07, dv=0.035, holes=()):
        self.name, self.func, self.refn = name, func, refn
        self.boundary, self.mat = P2(boundary), mat
        self.holes = [P2(h) for h in holes]
        self.du, self.dv = du, dv
        self.regions = []
        self.lines = []                 # (Punkte, Knick?)
        self.rows = None                # ausgerichtete Punktreihen in engen Rundungen, dort entfällt das Raster
        self.band = None                # Funktion uv -> bool: liegt der Punkt in einer solchen Rundung?

    def add(self, *a, **k):
        r = Region(*a, **k)
        self.regions.append(r)
        return r

    def line(self, pts, crease=False):
        self.lines.append((P2(pts), crease))

    def normal(self, uv, toward=None, eps=0.0008):
        """Flächennormale; toward = Richtung in der Parameterebene für einseitige Ableitung an Knicken."""
        f = self.func
        if toward is None:
            p, h = uv, eps
        else:
            p, h = uv + toward * eps * 2.0, eps * 0.9
        du = f(p + [h, 0]) - f(p - [h, 0])
        dv = f(p + [0, h]) - f(p - [0, h])
        n = np.cross(du, dv)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        ref = self.refn(uv)
        s = np.sign((n * ref).sum(1, keepdims=True))
        s[s == 0] = 1
        return n * s


def grid_points(lo, hi, du, dv):
    nu = max(1, int(round((hi[0] - lo[0]) / du)))
    nv = max(1, int(round((hi[1] - lo[1]) / dv)))
    us = lo[0] + (np.arange(nu + 1)) * (hi[0] - lo[0]) / nu
    vs = lo[1] + (np.arange(nv + 1)) * (hi[1] - lo[1]) / nv
    U, V = np.meshgrid(us, vs, indexing="ij")
    V = V.copy()
    V[1::2] += 0.5 * (hi[1] - lo[1]) / nv        # versetzt: gleichmäßigere Dreiecke
    return np.stack([U.ravel(), V.ravel()], 1)


def relax(uv, tr, N, fixed, passes=24):
    """Diagonalen so drehen, dass Kanten Punkte ähnlicher Normale verbinden. Delaunay kennt nur Abstände: An engen
    Rundungen laufen die Kanten dann quer zur Krümmung, und das Glanzlicht bekommt Sägezähne."""
    a2 = lambda i, j, k: (uv[j, 0] - uv[i, 0]) * (uv[k, 1] - uv[i, 1]) - (uv[j, 1] - uv[i, 1]) * (uv[k, 0] - uv[i, 0])
    tr = tr.copy()
    neg = a2(tr[:, 0], tr[:, 1], tr[:, 2]) < 0
    tr[neg] = tr[neg][:, ::-1]
    n, m = len(uv), len(tr)
    fx = np.unique(np.minimum(fixed[:, 0], fixed[:, 1]) * n + np.maximum(fixed[:, 0], fixed[:, 1])) if len(fixed) else np.zeros(0, int)
    for _ in range(passes):
        e = np.concatenate([tr[:, [0, 1]], tr[:, [1, 2]], tr[:, [2, 0]]])
        op = np.concatenate([tr[:, 2], tr[:, 0], tr[:, 1]])
        ti = np.tile(np.arange(m), 3)
        key = e.min(1) * n + e.max(1)
        o = np.argsort(key, kind="stable")
        k = np.nonzero(key[o][:-1] == key[o][1:])[0]
        i, j = o[k], o[k + 1]
        free = ~np.isin(key[i], fx)
        i, j = i[free], j[free]
        a, b, c, d = e[i, 0], e[i, 1], op[i], op[j]
        A1, A2 = a2(a, d, c), a2(d, b, c)
        old = np.minimum(a2(a, b, c), a2(b, a, d))
        dn = np.linalg.norm(N[a] - N[b], axis=1) - np.linalg.norm(N[c] - N[d], axis=1)
        L0, L1 = np.linalg.norm(uv[a] - uv[b], axis=1), np.linalg.norm(uv[c] - uv[d], axis=1)
        gain = np.where((np.minimum(A1, A2) > 0.12 * old) & (np.minimum(A1, A2) > 1e-9) & (L1 < 4.0 * L0 + 0.02) & (dn > 0.006), dn, 0.0)
        best = np.zeros(m)
        np.maximum.at(best, ti[i], gain)
        np.maximum.at(best, ti[j], gain)
        go = (gain > 0) & (gain >= best[ti[i]]) & (gain >= best[ti[j]])
        q = np.nonzero(go)[0]
        used, keep = set(), []
        for x in q:
            u, w = ti[i[x]], ti[j[x]]
            if u in used or w in used:
                continue
            used.update((u, w))
            keep.append(x)
        if not keep:
            break
        x = np.array(keep)
        tr[ti[i[x]]] = np.stack([a[x], d[x], c[x]], 1)
        tr[ti[j[x]]] = np.stack([d[x], b[x], c[x]], 1)
    return tr


def triangulate(sh, seg=0.035, extra=None, keep_all=False):
    """-> (uv, tris, region je Dreieck (-1 = Grundfläche), Knickpunkt je Ecke)"""
    rim = sh.boundary
    if sh.rows is not None:
        # Reihen, die auf dem Rand enden (Fahrzeugmitte), bekommen dort eigene Randpunkte, sonst bleibt eine Kerbe
        a, b = rim, np.roll(rim, -1, 0)
        q = sh.rows[seg_dist(sh.rows, a, b) < 2e-4]
        out = []
        for u, w in zip(a, b):
            L = np.linalg.norm(w - u)
            out.append(u[None])
            if len(q) and L > 1e-6:
                t = ((q - u) @ (w - u)) / L ** 2
                on = (np.linalg.norm(q - u - t[:, None] * (w - u), axis=1) < 2e-4) & (t * L > 0.002) & (t * L < L - 0.002)
                t = np.unique(np.round(t[on], 6))
                if len(t):
                    t = t[np.concatenate([[True], np.diff(t) * L > 0.0015])]
                    out.append(u + t[:, None] * (w - u))
        rim = np.concatenate(out)
    loops = [rim] + sh.holes + [r.poly for r in sh.regions] + [h for r in sh.regions for h in r.holes]
    loops = [resample(p, seg, True) for p in loops]
    lines = [(resample(p, seg), c) for p, c in sh.lines if len(p) > 1]
    pts, edges, idx = [], [], {}

    def vid(p):
        k = (round(p[0], 5), round(p[1], 5))
        if k not in idx:
            idx[k] = len(pts)
            pts.append(k)
        return idx[k]

    for lp in loops:
        ids = [vid(p) for p in lp]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            if a != b:
                edges.append((a, b))
    creases = []
    for lp, c in lines:
        ids = [vid(p) for p in lp]
        for a, b in zip(ids[:-1], ids[1:]):
            if a != b:
                edges.append((a, b))
                if c:
                    creases.append((pts[a], pts[b]))
    P = np.array(pts)
    A, B = P[[e[0] for e in edges]], P[[e[1] for e in edges]]
    g = grid_points(sh.boundary.min(0), sh.boundary.max(0), sh.du, sh.dv) if extra is None else extra
    m = min(sh.du, sh.dv)

    def usable(q, gap):
        keep = inside(sh.boundary, q)
        for h in sh.holes:
            keep &= ~inside(h, q)
        q = q[keep]
        # keine Rasterpunkte dicht an Zwangskanten: sonst entstehen Nadeldreiecke
        return q[seg_dist(q, A, B) > gap]

    if sh.band is not None:
        g = g[~sh.band(g)]
    g = usable(g, 0.42 * m)
    if sh.rows is not None:
        g = np.vstack([g, usable(sh.rows, 0.0032)])
    allp = [Vector((x, y)) for x, y in np.vstack([P, g])]
    v, _e, f, _ov, oe, _of = delaunay_2d_cdt(allp, sorted(set(tuple(sorted(e)) for e in edges)), [], 0, 1e-6)
    uv = np.array([(p.x, p.y) for p in v])
    tr = np.array([t for t in f if len(t) == 3], int)
    tr = relax(uv, tr, sh.normal(uv), np.array([e for e, q in zip(_e, oe) if len(q)], int).reshape(-1, 2))
    c = uv[tr].mean(1)
    ok = inside(sh.boundary, c)
    for h in sh.holes:
        ok &= ~inside(h, c)
    a2 = np.abs(np.cross(uv[tr[:, 1]] - uv[tr[:, 0]], uv[tr[:, 2]] - uv[tr[:, 0]]))
    ok &= a2 > 1e-9
    tr, c = tr[ok], c[ok]
    reg = np.full(len(tr), -1)
    for i, r in enumerate(sh.regions):
        q = inside(r.poly, c)
        for h in r.holes:
            q &= ~inside(h, c)
        reg[q] = i
    if creases:
        ca, cb = np.array([x[0] for x in creases]), np.array([x[1] for x in creases])
        cr = seg_dist(uv, ca, cb) < 4e-5
    else:
        cr = np.zeros(len(uv), bool)
    return uv, tr, reg, cr


# --------------------------------------------------------------------------------------------------
# Netzsammler
# --------------------------------------------------------------------------------------------------
class Bag:
    """Sammelt Dreiecke je Knoten und Material: Lage, Normale, UV (Teilnummer, freier Wert), UV2 (Verdeckung)."""

    def __init__(self, yf):
        self.yf = yf
        self.d = {}

    def add(self, node, mat, P, N, kind=0.0, v=0.0, mirror=True, space="car"):
        """P, N: (T, 3, 3) Dreiecksecken. space='car': (x, d, z), 'bl': Blender-Koordinaten."""
        P, N = np.asarray(P, float), np.asarray(N, float)
        if len(P) == 0:
            return
        if space == "car":
            P = np.stack([P[..., 0], self.yf - P[..., 1], P[..., 2]], -1)
            N = np.stack([N[..., 0], -N[..., 1], N[..., 2]], -1)
        kind = np.broadcast_to(np.asarray(kind, float), P.shape[:2])
        v = np.broadcast_to(np.asarray(v, float), P.shape[:2])
        # Umlaufsinn an die Normale anpassen
        fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        flip = (fn * N.sum(1)).sum(1) < 0
        P, N, kind, v = P.copy(), N.copy(), kind.copy(), v.copy()
        for q in (P, N, kind, v):
            q[flip] = q[flip][:, ::-1]
        out = [(P, N, kind, v)]
        if mirror:
            s = np.array([-1.0, 1.0, 1.0])
            out.append(((P * s)[:, ::-1], (N * s)[:, ::-1], kind[:, ::-1], v[:, ::-1]))
        key = (node, mat)
        self.d.setdefault(key, []).extend(out)

    def poly(self, node, mat, pts, n=None, kind=0.0, v=0.0, mirror=True, space="car"):
        """Ebenes Vieleck als Fächer."""
        p = np.array([tuple(q) for q in pts], float)
        t = np.array([(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)])
        if n is None:
            n = np.cross(p[1] - p[0], p[2] - p[0])
        n = np.array(tuple(n), float)
        n /= max(np.linalg.norm(n), 1e-9)
        self.add(node, mat, t, np.broadcast_to(n, t.shape), kind, v, mirror, space)

    def grid(self, node, mat, G, kind=0.0, v=0.0, mirror=True, space="bl", closed_u=False, closed_v=False, out=None,
             flat=False):
        """Punktraster G[i][j] mit weichen Normalen; out = Bezugspunkt innen (Normalen zeigen davon weg)."""
        G = np.asarray(G, float)
        if closed_u:
            G = np.concatenate([G, G[:1]], 0)
        if closed_v:
            G = np.concatenate([G, G[:, :1]], 1)
        du = np.gradient(G, axis=0)
        dv = np.gradient(G, axis=1)
        if closed_u:
            du[0] = du[-1] = G[1] - G[-2]
        if closed_v:
            dv[:, 0] = dv[:, -1] = G[:, 1] - G[:, -2]
        N = np.cross(du, dv)
        ln = np.linalg.norm(N, axis=2, keepdims=True)
        bad = ln[..., 0] < 1e-12
        N = N / np.maximum(ln, 1e-12)
        if bad.any():                                            # Pole: Mittel der Nachbarreihe
            for i, j in zip(*np.nonzero(bad)):
                ii = i + 1 if i == 0 else i - 1
                N[i, j] = N[ii].mean(0)
                N[i, j] /= max(np.linalg.norm(N[i, j]), 1e-9)
        if out is not None:
            c = np.asarray(out, float)
            s = np.sum(N * (G - c), axis=2).mean()
            if s < 0:
                N = -N
        a, b, c_, d = (slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None)), (slice(None, -1), slice(1, None))
        T, M = [], []
        for q in ((a, b, c_), (a, c_, d)):
            T.append(np.stack([G[k].reshape(-1, 3) for k in q], 1))
            M.append(np.stack([N[k].reshape(-1, 3) for k in q], 1))
        T, M = np.concatenate(T), np.concatenate(M)
        ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10
        T, M = T[ok], M[ok]
        if flat:
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            n *= np.sign((n * M.sum(1)).sum(1, keepdims=True))
            M = np.repeat(n[:, None], 3, 1)
        self.add(node, mat, T, M, kind, v, mirror, space)

    def tris(self, node=None):
        return sum(len(p[0]) for (n, _m), l in self.d.items() if node in (None, n) for p in l)

    def arrays(self, node):
        """{Material: (P, N, kind, v)} eines Knotens"""
        r = {}
        for (n, m), l in self.d.items():
            if n == node:
                r[m] = tuple(np.concatenate([q[i] for q in l]) for i in range(4))
        return r

    def nodes(self):
        return sorted(set(k[0] for k in self.d))


def emit_sheet(bag, sh, seg=0.035, lip=0.0, base_depth=0.0, mirror=True, extra=None, node="Body", nodes=None):
    """Fläche triangulieren und samt Laibungen einsammeln. lip = Neigung (rad) der Normalen an tiefen Kanten."""
    uv, tr, reg, cr = triangulate(sh, seg, extra)
    pos = sh.func(uv)
    nrm = sh.normal(uv)
    depth = np.array([r.depth for r in sh.regions] + [base_depth])       # reg = -1 -> letzter Eintrag
    mats = [(r.mat, r.kind) for r in sh.regions] + [(sh.mat, 0)]
    # Kanten mit Tiefensprung
    em = {}
    for ti, t in enumerate(tr):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            em.setdefault((min(a, b), max(a, b)), []).append(ti)
    tilt = {}
    walls = {}
    for (a, b), ts in em.items():
        if len(ts) != 2:
            continue
        r0, r1 = reg[ts[0]], reg[ts[1]]
        if r0 == r1:
            continue
        d0, d1 = depth[r0], depth[r1]
        if abs(d0 - d1) < 0.0004:
            continue
        hi, lo, tlo = (r0, r1, ts[1]) if d0 < d1 else (r1, r0, ts[0])
        # Richtung in der Fläche von der hohen zur tiefen Seite
        c = uv[tr[tlo]].mean(0)
        e = uv[b] - uv[a]
        m2 = np.array([-e[1], e[0]])
        if (c - uv[a]) @ m2 < 0:
            m2 = -m2
        m2 = m2 / max(np.linalg.norm(m2), 1e-9)
        mid = 0.5 * (uv[a] + uv[b])
        q = sh.func(np.array([mid + m2 * 0.001, mid]))
        m3 = q[0] - q[1]
        m3 /= max(np.linalg.norm(m3), 1e-12)
        if lip > 0 and abs(d0 - d1) > 0.0015:
            for vtx in (a, b):
                tilt.setdefault((vtx, hi), []).append(m3)
        rl = sh.regions[lo] if lo >= 0 else None
        rh = sh.regions[hi] if hi >= 0 else None
        if rl is not None and rl.wall == "none":
            continue
        wm = (rl.wall if rl is not None and rl.wall else None) or (mats[hi][0] if mats[hi][0] else mats[lo][0])
        dl, dh = max(d0, d1), min(d0, d1)
        A0, B0 = pos[a] - nrm[a] * dh, pos[b] - nrm[b] * dh
        A1, B1 = pos[a] - nrm[a] * dl, pos[b] - nrm[b] * dl
        walls.setdefault(wm, []).append((A0, B0, B1, A1, m3))
    reglist = sorted(set(reg))
    for r in reglist:
        mat, kind = mats[r]
        if mat is None:
            continue
        T = tr[reg == r]
        corner = T.reshape(-1)
        n = nrm[corner].copy()
        k = np.nonzero(cr[corner])[0]
        if len(k):                                               # Knickkanten: Ableitung auf der eigenen Seite
            cen = np.repeat(uv[T].mean(1), 3, 0)[k]
            tw = cen - uv[corner[k]]
            tw /= np.maximum(np.linalg.norm(tw, axis=1, keepdims=True), 1e-9)
            n[k] = sh.normal(uv[corner[k]], tw)
        if lip > 0:
            tl = math.tan(lip)
            for i, vtx in enumerate(corner):
                g = tilt.get((vtx, r))
                if g is not None:
                    m = np.mean(g, 0)
                    q = n[i] + m / max(np.linalg.norm(m), 1e-9) * tl
                    n[i] = q / np.linalg.norm(q)
        P = pos[corner] - nrm[corner] * depth[r]
        nd, mt, kd = resolve(mat, kind)
        nd = (nodes or {}).get(nd, nd) if nd != "Body" else node
        free = sh.regions[r].v if r >= 0 else None
        val = 0.0 if free is None else np.asarray(free(uv[corner]), float).reshape(-1, 3)
        bag.add(nd, mt, P.reshape(-1, 3, 3), n.reshape(-1, 3, 3), kd, val, mirror)
    for wm, qs in walls.items():
        Q = np.array([(a, b, c, a, c, d) for a, b, c, d, _ in qs]).reshape(-1, 3, 3)
        # Laibung zeigt zur tiefen Seite hin offen
        N = np.repeat(np.array([m for *_x, m in qs]), 2, 0)
        nd, mt, kd = resolve(wm, 0)
        nd = node if nd in ("Body", "Glass") else (nodes or {}).get(nd, nd)
        if mt == "Glass":
            mt, kd = "CarDetail", PART["PlasticBlack"]
        bag.add(nd, mt, Q, np.repeat(N[:, None], 3, 1), kd, 0.0, mirror)
    return uv, tr, reg


def resolve(mat, kind=0):
    """Materialname der Entwürfe -> (Knoten, glTF-Material, Teilnummer)"""
    if mat == "CarPaint":
        return "Body", "CarPaint", kind
    if mat in PART:
        return "Body", "CarDetail", PART[mat]
    if mat in LAMP:
        return "Lights", "LampEmit", LAMP[mat]
    if mat in GLASS:
        return "Glass", "Glass", GLASS[mat]
    raise KeyError(mat)


# --------------------------------------------------------------------------------------------------
# Verdeckung (Umgebungslicht) je Ecke
# --------------------------------------------------------------------------------------------------
def bake_ao(P, N, bvh, nray=20, dist=0.7, ground=True, seed=1):
    """Anteil des freien Halbraums (0..1) für Punkte P mit Normalen N; Boden zählt gemildert."""
    rng = np.random.default_rng(seed)
    u1, u2 = (np.arange(nray) + 0.5) / nray, np.mod(np.arange(nray) * 0.6180339887, 1.0)
    r, ph = np.sqrt(u1), 2 * math.pi * u2
    loc = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u1)], 1)
    out = np.ones(len(P))
    rc = bvh.ray_cast
    rot = rng.random(len(P)) * 2 * math.pi
    for i in range(len(P)):
        n = N[i]
        t = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        b1 = np.cross(t, n)
        b1 /= max(np.linalg.norm(b1), 1e-9)
        b2 = np.cross(n, b1)
        ca, sa = math.cos(rot[i]), math.sin(rot[i])
        c1, c2 = b1 * ca + b2 * sa, b2 * ca - b1 * sa
        D = loc[:, :1] * c1 + loc[:, 1:2] * c2 + loc[:, 2:] * n
        o = Vector(P[i] + n * 0.005)             # über aufgesetzte Leisten hinweg
        s = 0.0
        for d in D:
            hit = rc(o, Vector(d), dist)
            if hit[0] is not None:
                s += min(1.0, 0.15 + 0.6 * (hit[3] / dist))
                continue
            if ground and d[2] < -0.05:
                g = (P[i][2]) / -d[2]
                s += 0.35 + 0.65 * min(1.0, g / 0.9)
                continue
            s += 1.0
        out[i] = s / nray
    return out
