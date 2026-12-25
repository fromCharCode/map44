"""Werkzeuge und Bauteile der Nutzfahrzeuge: Fahrerhaus, Fahrgestell, Räder, Kofferaufbau, Innenraum.

Setzt auf dem Baukasten der Pkw auf (cars_parts.Builder, cars_inner, cars_skin). Maße der Bauteile stehen als (x, d, z):
x nach rechts, d ab Fahrzeugspitze nach hinten, z nach oben. hi = Nahmodell, sonst vereinfachtes Fernmodell.
"""
from __future__ import annotations

import math

import numpy as np

import cars_inner as I
import cars_skin as K
from cars_parts import Builder, clip_half, lerp, rot
from cars_skin import LEATHER, MARKER, PART, SEAT, TAPE, offset, rounded


def ecken(pts, r, n=4):
    """Räumlicher Linienzug mit ausgerundeten Ecken (Rohrbiegungen)"""
    p = np.array(pts, float)
    out = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        l1, l2 = np.linalg.norm(a - b), np.linalg.norm(c - b)
        t = min(r, 0.45 * l1, 0.45 * l2)
        u, w = b + (a - b) / l1 * t, b + (c - b) / l2 * t
        out += [(1 - s) ** 2 * u + 2 * s * (1 - s) * b + s * s * w for s in np.linspace(0, 1, n + 1)]
    out.append(p[-1])
    return np.array(out)


class Bau(Builder):
    """Builder mit den einfachen Körpern, aus denen Fahrgestell und Aufbau bestehen"""

    def P(self, x, d, z):
        return np.array([x, self.s.yf - d, z], float)

    # ---- Körper ------------------------------------------------------------------------------------
    def quader(self, mat, lo, hi, axis=1, r=0.006, n=1, mirror=False, node=None):
        """Quader mit gebrochenen Kanten zwischen den Ecken lo und hi; axis = Richtung der Längskanten"""
        nd, mt, kd = K.resolve(mat)
        nd = node or nd
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
        if not self.hi or r <= 0:
            self.kiste(nd, mt, kd, lo, hi, mirror)
            return
        u, w = [i for i in range(3) if i != axis]
        c, h = 0.5 * (lo + hi), 0.5 * (hi - lo)
        r = min(r, 0.48 * h[u], 0.48 * h[w])
        f = min(0.6 * r, 0.35 * h[axis])                         # Fase an den Stirnseiten
        G = []
        for t, e in ((lo[axis], f), (lo[axis] + f, 0.0), (hi[axis] - f, 0.0), (hi[axis], f)):
            ring = []
            for su, sw, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
                for k in range(n + 1):
                    a = math.radians(a0 + 90.0 * k / n)
                    q = np.zeros(3)
                    q[axis] = t
                    q[u] = c[u] + su * (h[u] - r) + (r - e) * math.cos(a)
                    q[w] = c[w] + sw * (h[w] - r) + (r - e) * math.sin(a)
                    ring.append(self.P(*q))
            G.append(ring)
        self._tube(nd, mt, kd, G, mirror)

    def kiste(self, nd, mt, kd, lo, hi, mirror=False):
        """Glatter Quader aus sechs Rechtecken"""
        for ax in range(3):
            u, w = [i for i in range(3) if i != ax]
            for sg, val in ((-1.0, lo[ax]), (1.0, hi[ax])):
                q = np.zeros((4, 3))
                q[:, ax] = val
                q[:, u] = [lo[u], hi[u], hi[u], lo[u]]
                q[:, w] = [lo[w], lo[w], hi[w], hi[w]]
                nn = np.zeros(3)
                nn[ax] = sg
                self.bag.poly(nd, mt, q, nn, kd, mirror=mirror)

    def tafel(self, mat, o, eu, ev, n, nu=1, nv=1, mirror=False, node=None, v=0.0):
        """Ebene Fläche ab der Ecke o über die Kanten eu und ev, unterteilt, damit die Verdeckung nur am Rand dunkelt"""
        nd, mt, kd = K.resolve(mat)
        o, eu, ev = (np.asarray(q, float) for q in (o, eu, ev))
        if not self.hi:
            nu, nv = max(1, nu // 4), max(1, nv // 4)
        i, j = (q.ravel() for q in np.meshgrid(np.arange(nu), np.arange(nv), indexing="ij"))
        q = lambda a, b: o + eu * (a / nu)[:, None] + ev * (b / nv)[:, None]
        A, B, C, D = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)
        T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
        self.bag.add(node or nd, mt, T, np.broadcast_to(np.asarray(n, float), T.shape), kd, v, mirror)

    def rohr(self, mat, pts, r, m=10, mirror=False, node=None, bend=0.0, cap=True):
        """Rundes Rohr entlang eines Linienzugs; bend = Biegeradius an den Ecken"""
        nd, mt, kd = K.resolve(mat)
        if bend > 0 and self.hi:
            pts = ecken(pts, bend)
        p = np.array([self.P(*q) for q in pts])
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        u = np.cross([0, 0, 1.0] if abs(t[0][2]) < 0.9 else [1.0, 0, 0], t[0])
        m = m if self.hi else 4
        G = []
        for c, e in zip(p, t):
            u = u - e * (u @ e)
            u /= np.linalg.norm(u)
            w = np.cross(e, u)
            G.append([c + r * (u * math.cos(a) + w * math.sin(a)) for a in 2 * math.pi * np.arange(m) / m])
        self._tube(node or nd, mt, kd, G, mirror, cap)

    def dreh(self, mat, c, axis, prof, n=20, mirror=False, node=None):
        """Drehkörper um die Achse axis durch c. prof = [(Lage längs der Achse, Halbmesser)]"""
        nd, mt, kd = K.resolve(mat)
        ax = np.asarray(axis, float)
        ax /= np.linalg.norm(ax)
        u = np.cross(ax, [0, 0, 1.0] if abs(ax[2]) < 0.9 else [1.0, 0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        n = n if self.hi else 6
        c = np.asarray(c, float)
        G = [[self.P(*(c + ax * h + (u * math.cos(a) + w * math.sin(a)) * q)) for a in 2 * math.pi * np.arange(n) / n] for h, q in prof]
        self._tube(node or nd, mt, kd, G, mirror)

    def haut(self, mat, G, face, mirror=True, node=None):
        """Offene Fläche aus einem Punktraster (Blender-Koordinaten), sichtbar von der Seite face"""
        nd, mt, kd = K.resolve(mat)
        G = np.asarray(G, float)
        self.bag.grid(node or nd, mt, G, kd, mirror=mirror, out=G.mean((0, 1)) - 4.0 * np.asarray(face, float))

    def radblech(self, dc, zc, R, ph0, ph1, x0, x1, th=0.010, lip=0.035, mat="PlasticBlack"):
        """Kotflügel: Kreisbogen von ph0 bis ph1 (0 = hinten, 90 = oben) mit umgelegter Außenkante"""
        nd, mt, kd = K.resolve(mat)
        G = []
        for a in np.radians(np.linspace(ph0, ph1, 22 if self.hi else 6)):
            e = np.array([0.0, math.cos(a), math.sin(a)])
            o = np.array([0.0, dc, zc])
            X = np.array([1.0, 0, 0])
            ring = [o + e * R + X * x0, o + e * R + X * (x1 - 0.006), o + e * (R - 0.006) + X * x1, o + e * (R - lip) + X * x1,
                    o + e * (R - lip) + X * (x1 - th), o + e * (R - th) + X * (x1 - th), o + e * (R - th) + X * x0]
            G.append([self.P(*q) for q in ring])
        self._tube(nd, mt, kd, G, True)

    # ---- Leuchten, Schilder ------------------------------------------------------------------------
    def feld(self, mat, u0, u1, z0, z1, at, n, r=0.008, v=0.0, mirror=True):
        """Ebenes Feld mit runden Ecken. n = Blickrichtung (x, d): quer zum Wagen (0, ±1) oder zur Seite (1, 0);
        u = x bzw. d, at = Lage der Ebene"""
        nd, mt, kd = K.resolve(mat)
        q = np.array([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], float)
        if self.hi and r > 0:
            q = rounded(q, r, 3)
        side = abs(n[0]) > 0.5
        self.bag.poly(nd, mt, [(at, a, z) if side else (a, at, z) for a, z in q], (n[0], n[1], 0.0), kd, v, mirror)

    def umriss(self, u, z, at, n, farbe, w=0.055, h=0.020, mirror=True):
        """Umriss- oder Seitenmarkierungsleuchte auf schwarzem Sockel"""
        side = abs(n[0]) > 0.5
        s = n[0] if side else n[1]
        if self.hi:
            a, b = at - 0.004 * s, at + 0.013 * s
            lo, hi = ((a, u - w - 0.006, z - h - 0.005), (b, u + w + 0.006, z + h + 0.005)) if side else ((u - w - 0.006, a, z - h - 0.005), (u + w + 0.006, b, z + h + 0.005))
            self.quader("PlasticBlack", lo, hi, 1 if side else 0, 0.005, mirror=mirror)
        self.feld("MarkerEmit", u - w, u + w, z - h, z + h, at + (0.0142 if self.hi else 0.002) * s, n, 0.010, MARKER[farbe], mirror)

    def folie(self, farbe, u0, u1, z0, z1, at, n, mirror=True):
        """Streifen der Konturmarkierung"""
        self.feld("ReflexTape", u0, u1, z0, z1, at, n, 0.0, TAPE[farbe] + 0.5, mirror)

    # ---- Fahrerhaus --------------------------------------------------------------------------------
    def einsatz(self, where, poly, r, mat, seal=0.005, frame=0.0, depth=0.0015):
        """Scheibe: Dichtfuge, Schwarzrand der Breite frame und Glas. Stützlinien halten die gekippten Normalen am Rand."""
        nm, p = self.s.uv(where, poly)
        sh = self.s.sheets[nm]
        p = rounded(p, r, 6 if self.hi else 2)
        cl = (lambda q: q) if p[:, 0].min() > 0 else (lambda q: self._halb(q))
        if self.hi:
            sh.add(cl(offset(p, seal)), "PlasticBlack", 0.006, "CarPaint")
            for w in (seal + 0.003, -0.0036):
                q = cl(offset(p, w))
                sh.line(np.vstack([q, q[:1]]))
        if frame > 0:
            sh.add(cl(p), "BlackGloss", depth if self.hi else 0.0, "PlasticBlack")
            p = rounded(offset(self.s.uv(where, poly)[1], -frame), r * 0.8, 6 if self.hi else 2)
        sh.add(cl(p), mat, depth if self.hi else 0.0, "BlackGloss")

    def _halb(self, q):
        """Hälfte rechts der Fahrzeugmitte"""
        return clip_half(q, 0, 0.0, False)

    def kabine(self):
        """Alles am Fahrerhaus, was jeder Lkw hat"""
        self.scheiben()
        self.tueren()
        self.wischer()
        self.blende()
        self.spiegel()
        self.unterseite()

    def scheiben(self):
        s = self.s
        a = s.a_front + 0.24
        z0, z1 = s.z_ws
        self.einsatz("front", [(-a, z0), (a, z0), (a - 0.012, z1), (-a + 0.012, z1)], 0.075, "Window", 0.005, 0.048)
        d0, d1 = s.door
        zu, zo = s.z_win
        # Fensterunterkante vorn tiefer: Blick auf Radfahrer neben dem Fahrerhaus
        self.einsatz("skin", [(d0 + 0.045, zu - 0.115), (lerp(d0, d1, 0.33), zu - 0.115), (lerp(d0, d1, 0.45), zu), (d1 - 0.075, zu), (d1 - 0.075, zo), (d0 + 0.045, zo)],
                     0.038, "Window", 0.004, 0.018, 0.003)

    def tueren(self):
        s = self.s
        d0, d1 = s.door
        zt = getattr(s, "door_top", s.z1 - 0.015)
        self.gap("skin", rounded([(d0, s.floor + 0.045), (d1, s.floor + 0.045), (d1, zt), (d0, zt)], [0.05, 0.03, 0.05, 0.03], 5), 0.0055, closed=True)
        if self.hi:
            self.handle(d1 - 0.13, s.z_win[0] - 0.235, "PlasticBlack")
        # Trittkasten mit Stufen vor dem Radlauf, der hintere Rand folgt dem Radlauf
        R = s.Ra + 0.065
        ph = np.linspace(math.asin((s.step_low + 0.04 - s.zca) / R), math.asin((s.floor - 0.055 - s.zca) / R), 7)
        ar = [(s.fo - R * math.cos(q), s.zca + R * math.sin(q)) for q in ph]
        x0 = s.a_corner_d + 0.035
        well = [(x0, s.step_low + 0.04)] + ar + [(x0, s.floor - 0.055)]
        self.region("side", well, "PlasticBlack", 0.17, "PlasticBlack", r=0.03)
        if self.hi:
            x = s.W / 2
            for z in getattr(s, "steps", (s.step_low + 0.045, lerp(s.step_low, s.floor, 0.53))):
                d2 = s.fo - math.sqrt(max(R * R - (z - s.zca) ** 2, 0.0)) - 0.02
                self.quader("Satin", (x - 0.170, x0 + 0.012, z), (x - 0.022, d2, z + 0.022), 1, 0.005, mirror=True)
                for q in np.arange(x0 + 0.035, d2 - 0.02, 0.030):    # Riffelung gegen Abrutschen
                    self.quader("LampBlack", (x - 0.160, q, z + 0.021), (x - 0.032, q + 0.010, z + 0.0235), 0, 0.0, mirror=True)

    def wischer(self):
        if not self.hi:
            return
        s = self.s
        z0 = s.z_ws[0]
        bk = PART["PlasticBlack"]
        for a0, a1 in getattr(s, "wipers", ((-0.84, -0.08), (-0.02, 0.74))):
            pts = [s.at("front", lerp(a0, a1, t), z0 + 0.075 + 0.040 * t) for t in np.linspace(0, 1, 14)]
            C = np.array([p for p, _ in pts])
            T = np.gradient(C, axis=0)
            G = []
            for (p, n), t in zip(pts, T):
                up = np.cross(t / np.linalg.norm(t), n) * -1.0
                up *= 1.0 if up[2] > 0 else -1.0
                w = 0.008
                G.append([p + n * 0.002 - up * 0.002, p + n * 0.007 - up * w, p + n * 0.018 - up * w * 0.6, p + n * 0.018 + up * w * 0.6, p + n * 0.007 + up * w])
            self._tube("Body", "CarDetail", bk, G, False)
            # Arm vom Drehpunkt im Wasserkasten zur Blattmitte
            q, nq = s.at("front", lerp(a0, a1, 0.12), z0 - 0.045)
            a, b = q + nq * 0.012, pts[7][0] + pts[7][1] * 0.026
            G = []
            for t in np.linspace(0, 1, 9):
                p = lerp(a, b, t) + nq * 0.024 * math.sin(math.pi * t)
                w, h = lerp(0.015, 0.008, t), lerp(0.009, 0.005, t)
                G.append([p + np.array([0, 0, w * ca]) + nq * h * sa for ca, sa in ((1, 0), (0.7, 0.7), (-0.7, 0.7), (-1, 0), (0, -0.7))])
            self._tube("Body", "CarDetail", bk, G, False)
            self.dreh("PlasticBlack", (q[0], s.yf - q[1], q[2]), (nq[0], -nq[1], nq[2]), [(-0.01, 0.024), (0.018, 0.022), (0.024, 0.014)], 14)

    def blende(self):
        """Getönte Sonnenblende über der Frontscheibe"""
        s = self.s
        a1 = s.a_front + 0.13
        z = s.z_ws[1]
        R, S = [], []
        for a in np.linspace(0, a1, 22 if self.hi else 6):
            e = 1.0 - 0.55 * (a / a1) ** 5
            p, n = s.at("front", a, z + 0.070)
            q, m = s.at("front", a, z - 0.075)
            b = np.array([p + n * 0.030, lerp(p, q, 0.5) + n * (0.030 + 0.075 * e), q + m * (0.030 + 0.100 * e)])
            R.append(b)
            S.append(b - np.array([0, 0, 0.006]) - n * 0.003)
        self.haut("BlackGloss", R, (0, 1, 0.6))
        self.haut("BlackGloss", S, (0, -1, -0.6))
        if self.hi:
            R, S = np.array(R), np.array(S)
            self.haut("BlackGloss", np.stack([R[:, -1], S[:, -1]], 1), (0, 0.5, -1))
            self.haut("BlackGloss", np.stack([R[:, 0], S[:, 0]], 1), (0, -0.4, 1))
            self.haut("BlackGloss", np.stack([R[-1], S[-1]], 1), (1, 0, 0))
            for a in (0.28, 0.78):
                p, n = s.at("front", a, z + 0.045)
                self.rbox("PlasticBlack", p + n * 0.020, (0.040, 0.050, 0.030), r=0.4, n=(3, 10), mirror=True)

    def spoiler(self, d0, d1, top, w0=0.82, w1=0.92):
        """Windabweiser auf dem Dach bis zur Oberkante des Aufbaus, hinten offen"""
        s = self.s
        base = s.ztop - 0.012
        nd, nj = (18, 20) if self.hi else (4, 5)
        G = []
        for i in range(nd + 1):
            t = i / nd
            h = 0.028 + (top - base - 0.028) * math.sin(0.5 * math.pi * t) ** 1.25
            w = lerp(w0, w1, float(K.sm(0, 1, t)))           # bleibt auf dem ebenen Teil des Dachs
            row = []
            for q in np.linspace(math.pi / 2, 0, nj + 1):
                row.append(self.P(w * max(math.cos(q), 0.0) ** 0.34, lerp(d0, d1, t) + 0.10 * (1 - t) * math.cos(q) ** 4, base + h * max(math.sin(q), 0.0) ** 0.34))
            G.append(row)
        self.haut("CarPaint", G, (0.0, 0.5, 1.0))
        G = np.array(G)
        self.bag.poly("Body", "CarDetail", np.vstack([G[-1], [[0.0, G[-1, 0, 1], base]]]), (0, -1, 0), PART["LampBlack"], space="bl")
        if self.hi:                                              # Dichtlippe am Dach
            G = [[p + np.array([0.004 * c, 0, 0.008 * q]) for c, q in ((-1, 0), (0, 1), (1.6, 0.6), (1.6, -0.6))] for p in G[:, -1]]
            self._tube("Body", "CarDetail", PART["Rubber"], G)

    def spiegel(self):
        """Hauptspiegel mit Weitwinkelspiegel an zwei Auslegern, rechts zusätzlich der Rampenspiegel über der Tür"""
        s = self.s
        half = s.W / 2
        c = self.P(min(half + 0.225, 1.420), s.a_corner_d + 0.075, lerp(s.z_win[0], s.z_win[1], 0.52))
        W, H, D = 0.112, 0.335, 0.085
        m = 28 if self.hi else 8
        prof = [(1.0, 0.30), (0.95, 0.62), (0.72, 0.88), (0.35, 0.985), (-0.15, 1.0), (-0.62, 1.0), (-0.70, 0.972)] if self.hi else [(0.95, 0.6), (0.3, 1.0), (-0.70, 1.0)]

        def ring(y, k, dy=0.0):
            r = []
            for a in 2 * math.pi * (np.arange(m) + 0.5) / m:
                ca, sa = math.cos(a), math.sin(a)
                r.append(c + np.array([W * k * math.copysign(abs(ca) ** 0.55, ca), D * y + dy, (H - W * (1 - k)) * math.copysign(abs(sa) ** 0.32, sa)]))
            return r

        self._tube("Body", "CarDetail", PART["PlasticBlack"], [ring(y, k) for y, k in prof])
        yb = -0.70 * D - 0.0012
        g = lambda z0, z1: [c + np.array([x, yb, z]) for x, z in (rounded([(-W * 0.86, z0), (W * 0.86, z0), (W * 0.86, z1), (-W * 0.86, z1)], 0.022, 4 if self.hi else 1))]
        for z0, z1 in ((-0.055, H * 0.93), (-H * 0.93, -0.085)):
            self.bag.poly("Body", "CarDetail", g(z0, z1), (-0.05, -1, 0.02), PART["Mirror"], space="bl")
        for z, z2 in ((c[2] + H * 0.72, s.z_win[1] + 0.045), (c[2] - H * 0.78, s.z_win[0] - 0.115)):
            q, n = s.at("skin", s.door[0] - 0.030, z2)
            a = np.array([q[0] - n[0] * 0.01, s.yf - q[1], q[2]])
            self.rohr("PlasticBlack", [a, (half + 0.09, s.yf - c[1] - 0.030, lerp(z2, z, 0.6)), (c[0] - W * 0.6, s.yf - c[1] - 0.010, z)], 0.018, 10, True, bend=0.05)
            if self.hi:
                self.rbox("PlasticBlack", q + n * 0.006, (0.026, 0.085, 0.070), r=0.45, n=(3, 12), mirror=True)
        if self.hi:
            q, n = s.at("skin", lerp(s.door[0], s.door[1], 0.42), s.z_win[1] + 0.055)
            e = q + np.array([0.175, 0.0, 0.075])
            self.rbox("PlasticBlack", e, (0.17, 0.15, 0.055), R=rot("y", 14), r=0.5, n=(4, 16))
            self.rohr("PlasticBlack", [(q[0] - 0.01, s.yf - q[1], q[2]), (q[0] + 0.07, s.yf - q[1], q[2] + 0.055), (e[0] - 0.05, s.yf - e[1], e[2])], 0.013, 8, bend=0.03)
            self.bag.poly("Body", "CarDetail", [e + rot("y", 14) @ np.array([x, y, -0.0286]) for x, y in ((-0.065, -0.055), (0.065, -0.055), (0.065, 0.055), (-0.065, 0.055))],
                          rot("y", 14) @ np.array([0, 0, -1.0]), PART["Mirror"], mirror=False, space="bl")
        s.mirror_box = (c, np.array([W, D, H]))

    def unterseite(self):
        """Umgelegte Blechkante, Radhaus und Boden des Fahrerhauses"""
        s, bag = self.s, self.bag
        LI, BL = PART["Liner"], PART["LampBlack"]
        W = s.wall(s.rim_low)
        n = s.sheets["wall"].normal(s.rim_low)
        inn = W - np.stack([n[:, 0], n[:, 1], np.zeros(len(n))], 1) * 0.040
        inn[:, 0] = np.maximum(inn[:, 0], 0.0)
        r = np.stack([np.zeros(len(W)), s.fo - W[:, 1], s.zca - W[:, 2]], 1)
        ln = np.linalg.norm(r, axis=1)
        arc = np.abs(ln - s.Ra) < 0.004
        N = np.where(arc[:, None], r / np.maximum(ln, 1e-6)[:, None], [0.0, 0.0, -1.0])
        self._strip("Body", "CarDetail", PART["PlasticBlack"], [W, inn], N)
        # Radhausschale mit Innenwand am Rahmen
        R, xi, x1 = s.Ra + 0.012, s.x_well, s.W / 2 - 0.035
        ph = np.linspace(math.asin(np.clip((s.step_low - 0.05 - s.zca) / R, -1, 1)), math.pi / 2 + 0.12, 26 if self.hi else 7)
        A = np.stack([np.full(len(ph), x1), s.fo - R * np.cos(ph), s.zca + R * np.sin(ph)], 1)
        B = A * [0, 1, 1] + [xi, 0, 0]
        self._strip("Body", "CarDetail", LI, [A, B], np.stack([np.zeros(len(ph)), np.cos(ph), -np.sin(ph)], 1))
        z0 = s.step_low - 0.05
        c = np.array([xi, s.fo, z0])
        T = np.array([(B[i], B[i + 1], c) for i in range(len(B) - 1)])
        bag.add("Body", "CarDetail", T, np.tile([1.0, 0, 0], T.shape[:2] + (1,)), LI)
        # Unterseite des Stoßfängers und Stirnwand zum Motorraum
        db = float(A[0, 1])
        m = (~arc) & (W[:, 1] < db)
        rim = inn[m]
        rim = rim[np.concatenate([[True], np.diff(np.arctan2(rim[:, 0], db - rim[:, 1])) > 1e-6])]
        bag.poly("Body", "CarDetail", np.vstack([[[0.0, db, z0]], rim, [[rim[-1, 0], db, z0]]]), (0, 0, -1), PART["PlasticBlack"])
        bag.poly("Body", "CarDetail", [(0, db, z0), (xi, db, z0), (xi, db, s.floor), (0, db, s.floor)], (0, 1, 0), BL)
        bag.poly("Body", "CarDetail", [(0, db, s.floor - 0.004), (xi, db, s.floor - 0.004), (xi, s.Lc - 0.05, s.floor - 0.004), (0, s.Lc - 0.05, s.floor - 0.004)], (0, 0, -1), BL)
        bag.poly("Body", "CarDetail", [(xi, float(B[-1, 1]), s.floor - 0.004), (x1, float(A[-1, 1]), s.floor - 0.004), (x1, s.Lc - 0.05, s.floor - 0.004), (xi, s.Lc - 0.05, s.floor - 0.004)], (0, 0, -1), LI)
        # hintere Hälfte des Radkastens als eigenes Kunststoffteil
        self.radblech(s.fo, s.zca, s.Ra - 0.004, -4, 84, xi + 0.04, s.W / 2 - 0.004)

    # ---- Fahrgestell -------------------------------------------------------------------------------
    def rahmen(self, d0, d1, z1, h=0.243, cross=(), sub=None):
        """Leiterrahmen aus U-Trägern mit Querträgern; sub = (d0, d1, Höhe) des Hilfsrahmens"""
        for x0, x1, a, b in ((0.424, 0.432, z1 - h, z1), (0.362, 0.426, z1 - 0.008, z1), (0.362, 0.426, z1 - h, z1 - h + 0.008)) if self.hi else ((0.362, 0.432, z1 - h, z1),):
            self.quader("Chassis", (x0, d0, a), (x1, d1, b), 1, 0.002, mirror=True)
        for d in cross:
            self.quader("Chassis", (-0.42, d - 0.05, z1 - h + 0.03), (0.42, d + 0.05, z1 - 0.03), 0, 0.004)
        if sub:
            self.quader("Chassis", (0.366, sub[0], z1), (0.430, sub[1], z1 + sub[2]), 1, 0.003, mirror=True)
        if self.hi:                                              # Nietköpfe an den Querträgern
            for d in cross:
                for z in (z1 - h + 0.05, z1 - 0.05):
                    for e in (-0.03, 0.03):
                        self.dreh("Chassis", (0.430, d + e, z), (1, 0, 0), [(0.0, 0.011), (0.006, 0.0095), (0.010, 0.005)], 8, True)

    def hinterachse(self, dc, track, r, dx=0.0):
        """Angetriebene Achse mit Luftfederung. dx schiebt die Federn nach innen, breite Zwillingsreifen brauchen den Platz."""
        self.rohr("Chassis", [(-track / 2 + 0.17, dc, r), (track / 2 - 0.17, dc, r)], 0.072, 14)
        self.rbox("Chassis", self.P(0, dc - 0.02, r), (0.38, 0.40, 0.40), r=0.75, n=(8, 18) if self.hi else (3, 6))
        self.quader("Chassis", (0.44 - dx, dc - 0.58, r + 0.075), (0.52 - dx, dc + 0.52, r + 0.115), 1, 0.006, mirror=True)
        if self.hi:
            for e in (-0.44, 0.40):
                self.dreh("Rubber", (0.525 - dx, dc + e, r + 0.12), (0, 0, 1), [(0.0, 0.055), (0.03, 0.078), (0.075, 0.084), (0.105, 0.070), (0.125, 0.073), (0.17, 0.084), (0.22, 0.074), (0.23, 0.052)], 20, True)
                self.quader("Chassis", (0.44 - dx, dc + e - 0.09, r + 0.345), (0.61 - dx, dc + e + 0.09, r + 0.365), 1, 0.004, mirror=True)
            self.rohr("LampBlack", [(0.575 - dx, dc + 0.19, r - 0.02), (0.475 - 0.5 * dx, dc + 0.25, r + 0.40)], 0.028, 10, True)
            self.dreh("Chassis", (0.505 - dx, dc - 0.13, r - 0.03), (0.0, -1, 0.1), [(0.0, 0.055), (0.015, 0.082), (0.11, 0.082), (0.13, 0.055)], 16, True)

    def vorderachse(self, dc, r):
        self.quader("Chassis", (-0.80, dc - 0.05, r - 0.10), (0.80, dc + 0.05, r + 0.01), 0, 0.012)
        for e, z in ((0.0, 0.0), (0.0, 0.028)) if self.hi else ():
            self.quader("Chassis", (0.40, dc - 0.62 + 3 * z, r + 0.03 + z), (0.48, dc + 0.60 - 3 * z, r + 0.052 + z), 1, 0.003, mirror=True)
        # Motor und Getriebe als dunkler Körper unter dem Fahrerhaus
        self.quader("LampBlack", (-0.33, dc - 0.50, r + 0.04), (0.33, dc + 0.52, self.s.floor - 0.01), 1, 0.05, 2)

    def tank(self, side, d0, d1, x0, x1, z0, z1, mat="Satin"):
        """Kraftstofftank mit Spannbändern, Tritt und Deckel; side = -1 links, 1 rechts"""
        a, b = sorted((side * x0, side * x1))
        self.quader(mat, (a, d0, z0), (b, d1, z1), 1, 0.085, 5)
        if not self.hi:
            return
        for t in (0.18, 0.50, 0.82):
            d = lerp(d0, d1, t)
            self.quader("LampBlack", (a - 0.004, d - 0.024, z0 - 0.004), (b + 0.004, d + 0.024, z1 + 0.004), 1, 0.088, 5)
        self.dreh("LampBlack", (side * (x1 - 0.13), d0 + 0.13, z1 - 0.004), (0, 0, 1), [(0.0, 0.055), (0.030, 0.053), (0.036, 0.046)], 20)
        for d in (lerp(d0, d1, 0.18), lerp(d0, d1, 0.82)):       # Halter am Rahmen
            c, e = sorted((side * 0.43, side * (x0 + 0.03)))
            self.quader("Chassis", (c, d - 0.035, z0 + 0.10), (e, d + 0.035, z1 - 0.06), 0, 0.006)

    def kasten(self, side, d0, d1, x0, x1, z0, z1, mat="PlasticBlack", rib=0):
        """Batterie-, Schalldämpfer- oder Staukasten mit Rippen und Verschlüssen"""
        a, b = sorted((side * x0, side * x1))
        self.quader(mat, (a, d0, z0), (b, d1, z1), 1, 0.022, 3)
        if self.hi:
            o = side * x1
            for k in range(rib):
                z = lerp(z0, z1, (k + 1) / (rib + 1))
                p, q = sorted((o - side * 0.004, o + side * 0.008))
                self.quader(mat, (p, d0 + 0.04, z - 0.010), (q, d1 - 0.04, z + 0.010), 1, 0.006)

    def seitenschutz(self, side, d0, d1, x, zs, zt):
        """Seitliche Schutzleisten aus Aluminium an Pfosten"""
        a, b = sorted((side * (x - 0.030), side * x))
        for z in zs:
            self.quader("Satin", (a, d0, z - 0.050), (b, d1, z + 0.050), 1, 0.010, 2)
            if self.hi:                                          # Hohlkammerprofil: eine Rille in der Mitte
                p, q = sorted((side * (x - 0.001), side * (x + 0.0006)))
                self.quader("LampBlack", (p, d0 + 0.01, z - 0.004), (q, d1 - 0.01, z + 0.004), 1, 0.0)
        a, b = sorted((side * (x - 0.075), side * (x - 0.030)))
        for d in np.linspace(d0 + 0.18, d1 - 0.18, 3 if d1 - d0 > 1.4 else 2) if self.hi else ():
            self.quader("Chassis", (a, d - 0.03, zs[0] - 0.05), (b, d + 0.03, zt), 2, 0.005)

    def heckleuchten(self, d, z, x0=0.72, x1=1.17):
        """Mehrkammerleuchten: außen Blinker, daneben Schluss- und Bremslicht, innen Rückfahrlicht und Nebelschlussleuchte"""
        self.quader("PlasticBlack", (x0 - 0.012, d - 0.075, z - 0.082), (x1 + 0.012, d, z + 0.082), 0, 0.016, 3, True)
        w = x1 - x0
        for mat, u0, u1, v0, v1 in (("IndicatorEmit", 0.79, 1.0, -1, 1), ("TaillightEmit", 0.44, 0.77, 0.06, 1), ("BrakeLightEmit", 0.44, 0.77, -1, -0.06),
                                    ("ReverseEmit", 0.20, 0.42, -1, 1), ("ReflexRed", 0.0, 0.18, -1, 1)):
            self.feld(mat, x0 + w * u0, x0 + w * u1, z + 0.068 * v0, z + 0.068 * v1, d + 0.0015, (0, 1), 0.010)

    def unterfahrschutz(self, d, z, x=1.16, zf=0.9):
        self.quader("Satin", (-x, d - 0.06, z - 0.06), (x, d, z + 0.06), 0, 0.014, 2)
        self.quader("Chassis", (0.37, d - 0.10, z - 0.05), (0.43, d - 0.055, zf), 2, 0.004, mirror=True)

    # ---- Kofferaufbau ------------------------------------------------------------------------------
    def heckportal(self, d1, x, z0, z1):
        """Heckrahmen mit zwei Flügeltüren, Drehstangen, Scharnieren, Anfahrpuffern, roter Umrissfolie und Leuchten"""
        hi, zw = self.hi, z0 + 0.135
        self.quader("Satin", (x - 0.108, d1 - 0.10, z0 - 0.015), (x, d1, z1), 2, 0.010, 2, True)
        self.quader("Satin", (-x + 0.10, d1 - 0.10, z1 - 0.155), (x - 0.10, d1, z1), 0, 0.010, 2)
        self.quader("Satin", (-x + 0.10, d1 - 0.12, z0 - 0.015), (x - 0.10, d1, zw - 0.004), 0, 0.010, 2)
        xt, zt = x - 0.114, z1 - 0.166
        self.quader("Rubber", (0.0, d1 - 0.050, zw - 0.002), (x - 0.106, d1 - 0.016, z1 - 0.153), 2, 0.0, mirror=True)
        self.tafel("BoxSkin", (0.008, d1 - 0.008, zw + 0.010), (xt - 0.016, 0, 0), (0, 0, zt - zw - 0.012), (0, 1, 0), 4, max(2, int((z1 - z0) / 0.42)), True)
        for a, b, z, w in ((0.008, xt - 0.008, zw + 0.010, -1), (0.008, xt - 0.008, zt - 0.002, 1)):
            self.bag.poly("Body", "CarDetail", [(a, d1 - 0.018, z), (b, d1 - 0.018, z), (b, d1 - 0.008, z), (a, d1 - 0.008, z)], (0, 0, w), PART["BoxSkin"])
        for q, w in ((0.008, -1), (xt - 0.008, 1)):
            self.bag.poly("Body", "CarDetail", [(q, d1 - 0.018, zw + 0.01), (q, d1 - 0.008, zw + 0.01), (q, d1 - 0.008, zt - 0.002), (q, d1 - 0.018, zt - 0.002)], (w, 0, 0), PART["BoxSkin"])
        for q in (0.105, 0.70):                                  # Drehstangen
            self.rohr("Satin", [(q, d1 + 0.020, z0 + 0.03), (q, d1 + 0.020, z1 - 0.045)], 0.0135, 12, True)
            if not hi:
                continue
            for z in np.linspace(zw + 0.16, zt - 0.16, 4):
                self.quader("Satin", (q - 0.045, d1 - 0.010, z - 0.022), (q + 0.045, d1 + 0.037, z + 0.022), 0, 0.007, 2, True)
            for z in (z0 + 0.055, z1 - 0.075):                   # Nocken in den Schließböcken
                self.quader("Satin", (q - 0.050, d1 - 0.002, z - 0.032), (q + 0.050, d1 + 0.012, z + 0.032), 0, 0.004, 1, True)
                self.quader("Satin", (q - 0.022, d1 + 0.010, z - 0.020), (q + 0.030, d1 + 0.040, z + 0.020), 0, 0.008, 2, True)
            zh = zw + 0.42 + (0.10 if q > 0.4 else 0.0)
            e = -1 if q > 0.4 else 1
            a, b = sorted((q - e * 0.01, q + e * 0.40))
            self.quader("Satin", (a, d1 + 0.012, zh - 0.017), (b, d1 + 0.024, zh + 0.017), 0, 0.005, 2, True)
            a, b = sorted((q + e * 0.30, q + e * 0.385))
            self.quader("PlasticBlack", (a, d1 - 0.009, zh - 0.036), (b, d1 + 0.034, zh + 0.036), 0, 0.010, 2, True)
        if hi:
            for z in np.linspace(zw + 0.14, zt - 0.14, 5):       # Scharniere
                self.quader("Satin", (x - 0.19, d1 - 0.009, z - 0.030), (x - 0.02, d1 + 0.006, z + 0.030), 0, 0.004, 1, True)
                self.rohr("Satin", [(x - 0.104, d1 + 0.008, z - 0.045), (x - 0.104, d1 + 0.008, z + 0.045)], 0.012, 10, True)
            self.quader("Rubber", (x - 0.24, d1, z0 - 0.005), (x - 0.13, d1 + 0.075, z0 + 0.085), 2, 0.018, 3, True)
        t, w, dr = 0.050, d1 - 0.0070, (0, 1)
        self.folie("red", xt - 0.075, xt - 0.075 + t, zw + 0.10, zt - 0.09, w, dr)
        self.folie("red", 0.14, 0.66, zw + 0.04, zw + 0.04 + t, w, dr)
        self.folie("red", 0.74, xt - 0.085, zw + 0.04, zw + 0.04 + t, w, dr)
        self.folie("red", 0.14, 0.66, zt - 0.08, zt - 0.08 + t, w, dr)
        self.folie("red", 0.74, xt - 0.085, zt - 0.08, zt - 0.08 + t, w, dr)
        self.umriss(x - 0.20, z1 - 0.078, d1, (0, 1), "rear", 0.055, 0.018)

    def koffer(self, d0, d1, x, z0, z1):
        """Kofferaufbau: Wände, Eckprofile, Heckportal mit Türen und Drehstangen, Querträger, Konturmarkierung"""
        hi = self.hi
        n = lambda l: max(2, int(l / 0.42))
        zw, L, H = z0 + 0.135, d1 - d0, z1 - z0
        xi = x - 0.013
        self.tafel("BoxSkin", (xi, d0 + 0.05, zw), (0, L - 0.13, 0), (0, 0, z1 - 0.07 - zw), (1, 0, 0), n(L), n(H), True)
        self.tafel("BoxSkin", (0, d0 + 0.012, z0), (x - 0.06, 0, 0), (0, 0, H - 0.06), (0, -1, 0), 4, n(H), True)
        self.tafel("BoxSkin", (0, d0 + 0.05, z1 - 0.010), (x - 0.06, 0, 0), (0, L - 0.12, 0), (0, 0, 1), 4, n(L), True)
        self.tafel("LampBlack", (0, d0 + 0.02, z0 + 0.045), (x - 0.02, 0, 0), (0, L - 0.04, 0), (0, 0, -1), 4, n(L), True)
        # Profile: oben und an den vorderen Ecken gerundet, unten Schwelle
        self.quader("Satin", (x - 0.072, d0, z1 - 0.078), (x, d1 - 0.08, z1), 1, 0.034, 4, True)
        self.quader("Satin", (x - 0.072, d0, z0), (x, d0 + 0.072, z1 - 0.030), 2, 0.034, 4, True)
        self.quader("Satin", (-x + 0.05, d0, z1 - 0.078), (x - 0.05, d0 + 0.072, z1), 0, 0.034, 4)
        self.quader("Satin", (x - 0.050, d0, z0 - 0.015), (x, d1 - 0.06, zw + 0.004), 1, 0.008, 2, True)
        self.heckportal(d1, x, z0, z1)
        if hi:
            for d in np.arange(d0 + 0.22, d1 - 0.15, 0.40):      # Querträger des Bodens
                self.quader("Chassis", (-x + 0.045, d - 0.028, z0 - 0.045), (x - 0.045, d + 0.028, z0 + 0.044), 0, 0.0)
        # Konturmarkierung: seitlich gelbe Linie mit Eckwinkeln oben
        t = 0.050
        s = xi + 0.0008
        m = int((L - 0.30) / 1.0)
        for i in range(m):
            a = d0 + 0.14 + (L - 0.28) * i / m
            self.folie("yellow", a, a + (L - 0.28) / m - 0.018, zw + 0.022, zw + 0.022 + t, s, (1, 0))
        for a, e in ((d0 + 0.12, 1), (d1 - 0.13, -1)):
            p, q = sorted((a, a + e * 0.30))
            self.folie("yellow", p, q, z1 - 0.150, z1 - 0.100, s, (1, 0))
            p, q = sorted((a, a + e * t))
            self.folie("yellow", p, q, z1 - 0.400, z1 - 0.155, s, (1, 0))
        # Umrissleuchten
        for d in np.linspace(d0 + 0.75, d1 - 0.55, max(2, int(L / 2.6) + 1)):
            self.umriss(float(d), z0 + 0.060, x, (1, 0), "side", 0.050, 0.016)
        self.umriss(x - 0.18, z1 - 0.040, d0, (0, -1), "front", 0.045, 0.014)


# --------------------------------------------------------------------------------------------------
# Räder: Achse = lokale x-Achse, Außenseite = +x, Ursprung in der Nabe. Der Bag muss mit yf = 0 angelegt sein.
# --------------------------------------------------------------------------------------------------
def reifen(bag, r, tw, rr, x0=0.0, hi=True, drive=False):
    """Lkw-Reifen: hohe Flanke, vier Längsrillen; drive = Antriebsprofil mit Querrillen"""
    h, sw, g = tw / 2, r - rr, 0.013
    if not hi:
        prof = [(h * 0.80, rr), (h, rr + 0.46 * sw), (h * 0.92, r - 0.010), (h * 0.80, r), (-h * 0.80, r), (-h * 0.92, r - 0.010), (-h, rr + 0.46 * sw), (-h * 0.8, rr)]
        I.lathe(bag, "Tire", "Rubber", [(x + x0, y) for x, y in prof], 16)
        return
    side = [(h * 0.79, rr - 0.004), (h * 0.90, rr + 0.007), (h * 0.945, rr + 0.13 * sw), (h * 0.975, rr + 0.24 * sw), (h * 0.985, rr + 0.27 * sw), (h * 1.0, rr + 0.45 * sw),
            (h * 0.990, rr + 0.64 * sw), (h * 0.965, rr + 0.80 * sw), (h * 0.940, rr + 0.92 * sw), (h * 0.885, r - 0.004)]
    tread = [(h * 0.84, r), (h * 0.57, r + 0.001), (h * 0.560, r - g), (h * 0.475, r - g), (h * 0.465, r + 0.0015), (h * 0.215, r + 0.002), (h * 0.205, r - g),
             (h * 0.125, r - g), (h * 0.115, r + 0.002)]
    tread += [(-x, y) for x, y in tread[::-1]]
    prof = side + tread + [(-x, y) for x, y in side[::-1]]
    k0 = len(side)
    I.lathe(bag, "Tire", "Rubber", [(x + x0, y) for x, y in prof], 72, sharp=[k0 + i for i in range(1, len(tread) - 1)])
    # Querrillen: am Antriebsrad breit über alle Rippen, sonst nur feine Schnitte an der Schulter
    m, da = (48, 0.0075 / r) if drive else (90, 0.0022 / r)
    rows = [[(0.60, 0.0018), (0.84, 0.0012), (0.905, -0.014)]] + ([[(0.225, 0.0030), (0.455, 0.0026)], [(-0.105, 0.0030), (0.105, 0.0030)]] if drive else [])
    for sg in (1, -1):
        T, M = [], []
        for i in range(m):
            for j, row in enumerate(rows):
                if j == 2 and sg < 0:
                    continue
                a = 2 * math.pi * (i + 0.5 * (j % 2) + 0.25 * (sg < 0)) / m
                q = [np.array([sg * x * h + x0, (r + y) * math.cos(a + d), (r + y) * math.sin(a + d)]) for x, y in row for d in (-da, da)]
                nn = np.array([0.10 * sg, math.cos(a), math.sin(a)])
                for k in range(len(row) - 1):
                    for t in ((0, 1, 3), (0, 3, 2)):
                        T.append([q[2 * k + b] for b in t])
                        M.append([nn] * 3)
        bag.add("Tire", "CarDetail", np.array(T), np.array(M), PART["LampBlack"], 0.0, False, "bl")


def lochscheibe(bag, prof, holes, rh, mat="Rim"):
    """Kegelige Radscheibe mit echten Löchern: prof = [(x, r)] von außen nach innen, holes = Anzahl, rh = Halbmesser der Löcher"""
    c = K.curve(prof, 40)
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    rm = float(np.interp(l[-1] * 0.47, l, c[:, 1]))
    U = 2 * math.pi * rm

    def f(uv):
        x, r = np.interp(uv[:, 1], l, c[:, 0]), np.interp(uv[:, 1], l, c[:, 1])
        return np.stack([x, -r * np.cos(uv[:, 0] / rm), r * np.sin(uv[:, 0] / rm)], 1)

    sh = K.Sheet("disc", f, lambda uv: np.tile([1.0, 0, 0], (len(uv), 1)), [(0, 0), (U, 0), (U, l[-1]), (0, l[-1])], mat, du=0.030, dv=0.012)
    for i in range(holes):
        o = np.array([U * (i + 0.5) / holes, l[-1] * 0.47])
        t = 2 * math.pi * np.arange(20) / 20
        q = o + np.stack([np.cos(t), np.sin(t)], 1) * rh
        sh.add(q, None, 0.011, mat)
        for w in (0.0030, 0.0065):
            p = offset(q, w)
            sh.line(np.vstack([p, p[:1]]))
    K.emit_sheet(bag, sh, 0.030, lip=0.7, mirror=False, node="Rim")


def muttern(bag, x, r, n, s=0.0155, h=0.021):
    """Radmuttern mit Bolzenende"""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c = np.array([x, r * math.cos(a), r * math.sin(a)])
        for m, prof, flat in ((6, [(0.0, s), (h * 0.85, s), (h, s * 0.82), (h, 0.0002)], True), (8, [(h, 0.0095), (h + 0.012, 0.0090), (h + 0.013, 0.0002)], False)):
            ph = np.linspace(0, 2 * math.pi, m + 1)
            bag.grid("Rim", "CarDetail", [[c + np.array([e, q * math.cos(p), q * math.sin(p)]) for p in ph] for e, q in prof], PART["Satin"], mirror=False, out=c - [0.02, 0, 0], flat=flat)


def rad(bag, r, tw, rr, twin=0.0, hi=True, drive=False, bolts=8, holes=8):
    """Rad des Lkw. twin = Mittenabstand der Zwillingsreifen (0 = Einzelrad mit nach außen gewölbter Scheibe)"""
    h, xt = tw / 2, twin / 2
    for x0 in ((xt, -xt) if twin else (0.0,)):
        reifen(bag, r, tw, rr, x0, hi, drive)
    L = lambda mat, prof, n=40, **k: I.lathe(bag, "Rim", mat, prof, n if hi else 12, **k)
    xo = xt + h * 0.80
    xb = -xt - h * 0.62
    k = rr / 0.256
    if not hi:
        L("Rim", [(xo + 0.004, rr + 0.002), (xo - 0.010, rr - 0.018)])
        if twin:
            L("RimDark", [(xo - 0.010, rr - 0.018), (0.040, rr - 0.040), (0.010, 0.155 * k)])
            L("Rim", [(0.010, 0.155 * k), (0.010, 0.105 * k)])
            L("Chassis", [(0.010, 0.105 * k), (0.155, 0.100 * k), (0.165, 0.001)])
        else:
            L("RimDark", [(xo - 0.010, rr - 0.018), (0.012, rr - 0.036)])
            L("Rim", [(0.012, rr - 0.036), (0.095, 0.160 * k), (0.096, 0.100 * k), (0.145, 0.085 * k), (0.150, 0.001)])
        L("LampBlack", [(xb, rr - 0.01), (xb, 0.001)], turn=1.0)
        return
    L("Rim", [(xo + 0.002, rr + 0.004), (xo + 0.008, rr + 0.001), (xo + 0.007, rr - 0.008), (xo - 0.004, rr - 0.013), (xo - 0.022, rr - 0.018)], 60)
    if twin:
        L("LampBlack", [(0.040, rr - 0.030), (-0.040, rr - 0.030)], 24, turn=1.0)          # Felgenbett zwischen den Reifen
        L("Rim", [(xo - 0.022, rr - 0.018), (xo - 0.070, rr - 0.030), (0.075, rr - 0.034), (0.050, rr - 0.035)], 48)
        lochscheibe(bag, [(0.050, rr - 0.035), (0.034, 0.206 * k), (0.016, 0.180 * k), (0.008, 0.160 * k)], holes, 0.0185)
        xf, rh = 0.008, 0.112 * k
        L("Rim", [(xf, 0.160 * k), (xf, rh)])
        L("Chassis", [(xf, rh), (0.140, rh - 0.006), (0.152, rh - 0.012), (0.156, 0.075), (0.156, 0.052), (0.170, 0.046), (0.172, 0.0005)], 36, sharp=[3, 4])
        for i in range(8):                                       # Flanschschrauben der Steckachse
            a = 2 * math.pi * i / 8
            c = np.array([0.155, 0.078 * math.cos(a), 0.078 * math.sin(a)])
            ph = np.linspace(0, 2 * math.pi, 7)
            bag.grid("Rim", "CarDetail", [[c + np.array([e, q * math.cos(p), q * math.sin(p)]) for p in ph] for e, q in ((0.0, 0.010), (0.010, 0.010), (0.010, 0.0002))], PART["Satin"], mirror=False, out=c - [0.02, 0, 0], flat=True)
    else:
        L("Rim", [(xo - 0.022, rr - 0.018), (0.050, rr - 0.030), (0.010, rr - 0.034)], 48)
        lochscheibe(bag, [(0.010, rr - 0.034), (0.042, 0.205 * k), (0.078, 0.178 * k), (0.0955, 0.160 * k)], holes, 0.0185)
        xf, rh = 0.0955, 0.104 * k
        L("Rim", [(xf, 0.160 * k), (xf, rh)])
        L("Satin", [(xf, rh), (0.104, rh - 0.003), (0.140, 0.090), (0.150, 0.083), (0.153, 0.062), (0.154, 0.0005)], 36, sharp=[1])
    muttern(bag, xf, 0.1375 * k, bolts)
    # Bremstrommel hinter den Löchern und Rückseite
    L("Chassis", [(xf - 0.055, rr - 0.040), (xf - 0.055, 0.06)], 32)
    L("Chassis", [(xb + 0.005, rr - 0.006), (xb + 0.040, rr - 0.030), (xb + 0.040, 0.205 * k), (xb - 0.010, 0.200 * k), (xb - 0.015, 0.05)], 32, turn=1.0, sharp=[2, 3])


# --------------------------------------------------------------------------------------------------
# Innenraum
# --------------------------------------------------------------------------------------------------
def innenraum(b, node="Interior"):
    """Fahrerhaus innen: Armaturentafel, Fahrersitz, Verkleidungen, Ablage über der Scheibe; daneben eine Doppelsitzbank oder
    im Fernverkehrshaus (s.sleeper) ein zweiter Einzelsitz und dahinter die Liegen"""
    s, bag, hi = b.s, b.bag, b.hi
    IN, LT, LE = PART["Interior"], PART["InteriorLight"], PART["Leather"]
    zf, zu, zo = s.zf, s.z_win[0], s.z_win[1]
    d0, d1 = s.door
    xw, dr, ds = s.xw, s.Lc - 0.060, s.shelf
    zr = s.ztop - 0.13
    q = lambda k, pts, n: bag.poly(node, "CarDetail", pts, n, k)
    # Boden, Rückwand, Dachhimmel mit Schräge über der Frontscheibe
    q(IN, [(0, 0.30, zf), (xw, 0.30, zf), (xw, dr, zf), (0, dr, zf)], (0, 0, 1))
    b.tafel("InteriorLight", (0, dr, zf), (xw, 0, 0), (0, 0, zr - zf), (0, -1, 0), 4, 6, True, node)
    b.tafel("InteriorLight", (0, 0.62, zr), (xw, 0, 0), (0, dr - 0.62, 0), (0, 0, -1), 4, 4, True, node)
    # Türverkleidung, Säule dahinter und Streifen über dem Fenster
    y = lambda d: s.yf - d
    dd = np.linspace(d0 + 0.03, d1 + 0.01, 10 if hi else 3)
    zz = np.linspace(0, 1, 6 if hi else 3)
    G = np.array([[(xw + 0.02 * float(K.sm(0.55, 1.0, t)) - 0.022 * math.exp(-((t - 0.62) / 0.12) ** 2), y(d), lerp(zf, zu - 0.10, t)) for t in zz] for d in dd])
    I.grid_uv(bag, node, G, PART["DoorTrim"], np.linspace(0, 0.499, len(dd))[:, None] * np.ones(len(zz)), np.ones((len(dd), 1)) * zz, out=[0, y(1.0), 1.5])
    I.flip_last(bag, node)
    b.tafel("InteriorLight", (xw, d1 - 0.075, zu - 0.10), (0, dr - d1 + 0.075, 0), (0, 0, zr - zu + 0.10), (-1, 0, 0), 2, 4, True, node)
    b.tafel("Interior", (xw, d1, zf), (0, dr - d1, 0), (0, 0, zu - 0.10 - zf), (-1, 0, 0), 2, 3, True, node)
    b.tafel("InteriorLight", (xw, d0, zo), (0, d1 - d0, 0), (-0.06, 0, zr - zo), (-0.96, 0, -0.28), 4, 1, True, node)
    # A-Säule von innen, folgt der Außenhaut
    a = np.linspace(s.a_front + 0.20, float(s.a_of_D(d0 + 0.05)), 7 if hi else 3)
    R = []
    for z in np.linspace(zu - 0.12, zo + 0.02, 7 if hi else 3):
        R.append([(lambda p, n: p - n * 0.032)(*s.at("front", float(t), float(z))) for t in a])
    bag.grid(node, "CarDetail", R, LT, out=[3.0, y(-1.0), 1.9])
    # Ablage über der Scheibe
    z = s.z_ws[1] + 0.015
    b.quader("Interior", (-xw + 0.10, ds, z), (xw - 0.10, 0.78, zr - 0.01), 0, 0.035, 3, node=node)
    b.tafel("InteriorLight", (0, 0.29, z - 0.004), (xw - 0.12, 0, 0), (0, 0.16, 0), (0, 0, -1), 2, 1, True, node)
    if hi:
        for x in (-0.66, 0.0, 0.66):                             # Klappen der Ablagefächer
            b.quader("BlackGloss", (x - 0.27, 0.778, z + 0.055), (x + 0.27, 0.783, zr - 0.075), 0, 0.0, node=node)
            b.quader("Interior", (x - 0.262, 0.780, z + 0.063), (x + 0.262, 0.790, zr - 0.083), 0, 0.006, 2, node=node)
        for x in (-0.50, 0.50):                                  # Sonnenblenden
            b.quader("InteriorLight", (x - 0.33, 0.30, z - 0.012), (x + 0.33, 0.44, z + 0.010), 0, 0.008, 2, node=node)
    # Armaturentafel: Vorderkante folgt der Scheibe, Schnitt von vorn oben nach hinten unten
    zd = zu - 0.045
    aa = np.linspace(0, s.a_corner, 200)
    pw = s.wall(np.stack([aa, np.full(200, float(s.v_of_z(zd)))], 1))
    n = 18 if hi else 5
    prof = [(0.0, 0.0), (0.42, 0.028), (0.560, 0.026), (0.640, 0.004), (0.668, -0.030), (0.664, -0.060), (0.660, -0.064), (0.656, -0.115), (0.664, -0.120), (0.640, -0.210), (0.60, -0.30), (0.54, zf + 0.05 - zd)]
    if not hi:
        prof = [prof[0], prof[2], prof[4], prof[9], prof[11]]
    G = []
    for i in range(n + 1):
        x = (xw - 0.012) * i / n
        f = float(np.interp(x, pw[:, 0], pw[:, 1])) + 0.045
        wrap = 0.10 * (x / xw) ** 4                              # außen zieht sich die Tafel zu den Türen herum
        G.append([(x, y(f if j == 0 else max(p[0] + wrap * (j < 9), f + 0.05)), zd + p[1]) for j, p in enumerate(prof)])
    G = np.array(G)
    ctr = [0, y(0.35), zd - 0.35]
    if hi:
        U = np.linspace(0, 1, n + 1)[:, None]
        I.grid_uv(bag, node, G[:, :6], LE, U * np.ones(6), np.ones((n + 1, 1)) * np.array([0.0, 0.42, 0.72, 0.86, 0.94, 1.0]), LEATHER["dash"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 5:7], PART["LampBlack"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 6:8], PART["Satin"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 7:9], PART["LampBlack"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 8:], IN, out=ctr)
    else:
        bag.grid(node, "CarDetail", G, IN, out=ctr)
    xs = 0.62                                                    # Fahrerplatz links
    if hi:
        tl = rot("x", -16)
        hc = b.P(-xs, 0.575, zd + 0.070)
        I.inner(b, node, "Leather", hc + [0, 0.045, 0.040], (0.50, 0.24, 0.045), r=0.5, n=(4, 18), face=(0, 1, LEATHER["plain"]))
        I.inner(b, node, "LampBlack", hc + [0, 0.045, -0.012], (0.47, 0.18, 0.110), r=0.4, n=(4, 14))
        I.panel(bag, node, PART["BlackGloss"], hc + [0, -0.052, -0.006], tl, 0.430, 0.122)
        I.panel(bag, node, PART["Cluster"], hc + [0, -0.0536, -0.006], tl, 0.400, 0.112, uv=True)
        # Mittelteil zum Fahrer gedreht: Bildschirm, darunter Schalterreihen und Luftdüsen
        tm = rot("z", -24) @ rot("x", -10)
        mc = b.P(-0.10, 0.640, zd + 0.020)
        I.inner(b, node, "Interior", mc + tm @ np.array([0, 0.055, -0.050]), (0.40, 0.14, 0.34), R=tm, r=0.35, n=(5, 16))
        I.inner(b, node, "BlackGloss", mc + tm @ np.array([0, -0.012, 0.035]), (0.292, 0.014, 0.158), R=tm, r=0.2, n=(4, 12))
        I.panel(bag, node, PART["Display"], mc + tm @ np.array([0, -0.0202, 0.035]), tm, 0.272, 0.138, uv=True)
        for r in range(2):
            for k in range(6):
                I.inner(b, node, "BlackGloss" if (r + k) % 5 else "Satin", mc + tm @ np.array([-0.125 + 0.050 * k, -0.018, -0.085 - 0.052 * r]), (0.040, 0.010, 0.036), R=tm, r=0.4, n=(2, 8))
        for vx in (-xw + 0.13, -0.34, 0.34, xw - 0.13):
            yv = y(0.664 + 0.10 * (vx / xw) ** 4) - 0.004
            I.panel(bag, node, PART["LampBlack"], (vx, yv, zd - 0.090), rot("x", 0), 0.150, 0.044)
            for dz in (-0.012, 0.0, 0.012):
                I.inner(b, node, "BlackGloss" if dz else "Satin", (vx, yv, zd - 0.090 + dz), (0.142, 0.010, 0.0035), r=0.8, n=(2, 6))
        b.quader("LampBlack", (0.34, 0.652, zd - 0.225), (xw - 0.08, 0.668, zd - 0.140), 0, 0.006, node=node)     # Ablage vor dem Beifahrer
    # Lenkrad flacher als im Pkw, Lenksäule bis zum Boden
    c = b.P(-xs, 0.835, zd + 0.095)
    I.steering(b, node, c, rot("x", 50), 0.222, "nutz")
    I.inner(b, node, "Interior", c + np.array([0, 0.155, -0.235]), (0.13, 0.13, 0.40), R=rot("x", 32), r=0.4, n=(3, 10) if hi else (1, 4))
    # Sitze: Fahrer auf Faltenbalg, daneben Doppelsitzbank oder zweiter Einzelsitz
    zs, ys = zf + 0.315, y(1.255)
    I.seat(b, node, -xs, ys, zs, 0.52, 0.66, 11, (0.0,))
    pl = (-xs, xs) if s.sleeper else (-xs,)
    if s.sleeper:
        I.seat(b, node, xs, ys, zs, 0.52, 0.66, 11, (0.0,))
    else:
        I.seat(b, node, 0.42, ys, zs, 0.94, 0.62, 11, (-0.23, 0.23), True)
    for x in pl:
        for k in range(4 if hi else 1):
            I.inner(b, node, "LampBlack", (x, ys, zf + (0.045 + 0.060 * k if hi else 0.13)), (0.40 - 0.02 * (k % 2), 0.42, 0.075 if hi else 0.25), r=0.35, n=(3, 14) if hi else (1, 4))
    if s.sleeper:
        liegen(b, node, zf, xw, dr)
    else:
        b.quader("Interior", (0.0, 1.03, zf), (0.88, 1.49, zs - 0.06), 0, 0.03, 2, node=node)
        b.quader("Interior", (-0.30, 0.95, zf), (-0.06, 1.55, zf + 0.30), 1, 0.04, 3, node=node)  # Motortunnel mit Ablage
    if hi:
        # Gurt über der Lehne, Handlauf an der A-Säule
        g = np.array([-xs - 0.21, ys - 0.355, zs + 0.70])
        e = np.array([-xs + 0.20, ys - 0.185, zs + 0.10])
        w = np.array([0.010, 0, 0.022])
        nn = np.cross(e - g, w)
        bag.poly(node, "CarDetail", [g - w, g + w, e + w, e - w], nn * (1.0 if nn[1] > 0 else -1.0), PART["LampBlack"], mirror=False, space="bl")
        b.rohr("PlasticBlack", [(xw - 0.012, d0 + 0.060, zu - 0.02), (xw - 0.060, d0 + 0.085, zu + 0.03), (xw - 0.075, d0 + 0.150, zu + 0.50), (xw - 0.035, d0 + 0.155, zu + 0.55)], 0.013, 8, True, node, 0.04)


def liegen(b, node, zf, xw, dr):
    """Schlafplatz hinter den Sitzen: untere Liege auf Staukästen, hochgeklappte obere Liege, geraffter Vorhang, Kühlfach"""
    s, hi = b.s, b.hi
    d0 = dr - 0.61
    b.quader("Interior", (-xw + 0.02, d0 + 0.02, zf), (xw - 0.02, dr - 0.005, zf + 0.43), 0, 0.02, 2, node=node)
    I.inner(b, node, "InteriorSeat", b.P(0, 0.5 * (d0 + dr) - 0.005, zf + 0.50), (2 * xw - 0.06, 0.60, 0.15), r=0.35, n=(6, 24) if hi else (1, 6), face=(0, 1, SEAT["bench_cushion"]))
    b.quader("InteriorLight", (-xw + 0.10, dr - 0.17, zf + 1.02), (xw - 0.10, dr - 0.010, zf + 1.62), 0, 0.045, 3, node=node)
    b.quader("Interior", (-0.24, 1.02, zf), (0.24, 1.56, zf + 0.27), 1, 0.03, 3, node=node)
    if not hi:
        return
    I.inner(b, node, "InteriorLight", b.P(-xw + 0.32, 0.5 * (d0 + dr) + 0.02, zf + 0.615), (0.46, 0.40, 0.11), r=0.7, n=(6, 20))
    for x in (-0.55, 0.55):                                      # Klappen der Staukästen, Gurte der oberen Liege
        b.quader("LampBlack", (x - 0.38, d0 + 0.017, zf + 0.06), (x + 0.38, d0 + 0.021, zf + 0.37), 0, 0.0, node=node)
        b.quader("Interior", (x - 0.372, d0 + 0.010, zf + 0.068), (x + 0.372, d0 + 0.019, zf + 0.362), 0, 0.006, 2, node=node)
        b.quader("LampBlack", (x - 0.025, dr - 0.174, zf + 1.05), (x + 0.025, dr - 0.168, zf + 1.60), 2, 0.0, node=node)
    b.quader("LampBlack", (-0.20, 1.555, zf + 0.05), (0.20, 1.563, zf + 0.22), 0, 0.0, node=node)
    # Vorhang hinter der Tür, in Falten zusammengeschoben
    n, zt = 36, s.ztop - 0.20
    G = []
    for z in np.linspace(zf + 0.60, zt, 6):
        k = 1.0 - 0.18 * math.exp(-((z - zf - 0.95) / 0.16) ** 2)     # vom Halteband gerafft
        G.append([b.P(xw - 0.055 + 0.030 * math.sin(2 * math.pi * 6 * i / n), d0 - 0.10 + (i / n - 0.5) * 0.26 * k, z) for i in range(n + 1)])
    G = np.array(G)
    for f in (-1.0, 1.0):
        b.haut("Interior", G, (f, 0, 0), node=node)
