"""Figur aus Feldern (peds_field.py): Kopf mit Gesicht, Hände mit Fingern, Schuhe, Kleidung als eigene Hüllen, Haare, Zubehör.

Arme und Oberteil entstehen mit abgespreizten Armen (A-Haltung), damit Achsel und Schulter sauber zusammenwachsen, und
werden danach mit denselben Gewichten, die auch die Animation benutzt, in die hängende Ruhelage gedreht.
"""
from __future__ import annotations

import math

import numpy as np

from peds_field import Field, cone, ell, noise, rbox, ridge, sm, smin, tube, wire

SKIN, HAIR, TOP, BOTTOM, SHOES, ACC, NEUT, TOP2 = range(8)
PHI = 0.78                                   # Spreizwinkel der Arme beim Bau
EYE = np.array([0.0315, 0.0705, 0.1185])     # Augapfel im Kopfmaß (Kinn = 0, Höhe 0,235)


def seg(z, nodes):
    """Stückweise lineare Gewichte: nodes = [(Lage, Knochen)] -> {Knochen: Feld}"""
    ns = sorted(nodes, key=lambda n: n[0])
    xs = np.array([n[0] for n in ns]) + np.arange(len(ns)) * 1e-6
    out = {}
    for i, (_, b) in enumerate(ns):
        y = np.zeros(len(ns))
        y[i] = 1.0
        out[b] = out.get(b, 0.0) + np.interp(z, xs, y)
    return out


def capped(fn, p, d):
    p, d = np.asarray(p, float), np.asarray(d, float)
    d = d / np.linalg.norm(d)

    def f(x, y, z):
        return np.maximum(fn(x, y, z), (x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2])
    f.lo, f.hi = fn.lo, fn.hi
    return f


class Body:
    def __init__(self, fig):
        self.g = fig
        self.sp = fig.spec
        self.k, self.kw, self.H = fig.k, fig.kw, fig.H
        self.fem = fig.sex == "f"
        self.kid = fig.kind == "k"
        self.old = fig.kind == "a"
        self.rng = np.random.default_rng(sum(ord(c) * (i + 3) for i, c in enumerate(fig.name)))
        self.names = [b[0] for b in fig.bones()]
        self.stub = None                     # Haaransatz und Bartschatten je Ecke der Kopfhaut
        self.parts = []                      # (P, N, T, Teil, Helligkeit je Dreieck, Gewichte)
        self.fa = (0.88 if self.fem else 1.0) * (0.86 if self.kid else 1.0) * self.kw
        self._joints()

    # ---- Grundlagen --------------------------------------------------------------------------------
    def _joints(self):
        g = self.g
        self.J = np.array([g.shx, 0.0, g.zSh])
        self.E = np.array([g.xEl, 0.004 * g.k, g.zEl])
        self.Wr = np.array([g.xWr, g.yWr, g.zWr])
        self.JA, self.EA, self.WA = self.J, self.swing(self.E[None], 1.0, 1)[0], self.swing(self.Wr[None], 1.0, 1)[0]

    def swing(self, p, m, sx, a=PHI):
        """Drehung um die Schulterachse (y) nach außen, m = Anteil je Punkt, sx = Seite"""
        j = self.J * [sx, 1, 1]
        d = p - j
        w = a * m * sx
        c, s = np.cos(w), np.sin(w)
        return np.stack([j[0] + d[:, 0] * c - d[:, 2] * s, p[:, 1], j[2] + d[:, 2] * c + d[:, 0] * s], 1)

    def put(self, V, N, T, part, W, shade=0.5):
        A = np.zeros((len(V), len(self.names)))
        for b, w in W.items():
            A[:, self.names.index(b)] = w
        s = A.sum(1, keepdims=True)
        A /= np.maximum(s, 1e-9)
        sh = np.broadcast_to(np.asarray(shade, float), (len(T),))
        self.parts.append((V, N, T, part, sh, A))

    def w_torso(self, z):
        g = self.g
        return seg(z, [(g.zHips, "Hips"), ((g.zS1 + g.zS2) * 0.5, "Spine1"), ((g.zS2 + g.zC) * 0.5, "Spine2"),
                       (g.zC + 0.03 * g.H, "Chest"), (g.zN - 0.005, "Chest"), (g.zN + 0.03 * g.H, "Neck")])

    def w_skirt(self, P):
        g = self.g
        w = self.w_torso(P[:, 2])
        t = np.clip((g.zHipJ + 0.02 - P[:, 2]) / (g.zHipJ - g.zKnee), 0, 1)
        leg = 0.90 * t ** 0.62
        r = sm(-g.hx * 1.2, g.hx * 1.2, P[:, 0])
        w = {b: v * (1 - leg) for b, v in w.items()}
        w["UpperLeg_R"], w["UpperLeg_L"] = leg * r, leg * (1 - r)
        return w

    def w_leg(self, P):
        g, H = self.g, self.H
        out = {}
        r = sm(-0.004, 0.004, P[:, 0]) if False else (P[:, 0] > 0).astype(float)
        # oberhalb des Schritts weicher Übergang zwischen beiden Beinen
        up = sm(g.zHipJ - 0.06 * H, g.zHipJ + 0.01 * H, P[:, 2])
        r = r * (1 - up) + up * sm(-g.hx, g.hx, P[:, 0])
        for s, q in (("R", r), ("L", 1 - r)):
            w = seg(P[:, 2], [(g.zHipJ + 0.045 * H, "Hips"), (g.zHipJ - 0.045 * H, "UpperLeg_" + s), (g.zKnee + 0.045 * H, "UpperLeg_" + s),
                              (g.zKnee - 0.045 * H, "LowerLeg_" + s), (g.zAnk + 0.03 * H, "LowerLeg_" + s), (g.zAnk - 0.015 * H, "Foot_" + s)])
            for b, v in w.items():
                out[b] = out.get(b, 0.0) + v * q
        return out

    def arm_nodes(self, s):
        a, b = np.linalg.norm(self.E - self.J), np.linalg.norm(self.Wr - self.E)
        H = self.H
        return [(a - 0.030 * H, "UpperArm_" + s), (a + 0.030 * H, "LowerArm_" + s), (a + b - 0.020 * H, "LowerArm_" + s), (a + b + 0.012 * H, "Hand_" + s)]

    def arm_share(self, P, sx):
        """Anteil des Arms (0 Rumpf .. 1 Arm) und Lage entlang des Arms, in A-Haltung"""
        j, e, w = self.JA * [sx, 1, 1], self.EA * [sx, 1, 1], self.WA * [sx, 1, 1]
        d = (e - j) / np.linalg.norm(e - j)
        t = (P - j) @ d
        perp = np.linalg.norm(P - j - np.outer(t, d), axis=1)
        m = sm(-0.050 * self.k, 0.075 * self.k, t) * (1 - sm(0.078 * self.k, 0.125 * self.k, perp))
        a = np.linalg.norm(e - j)
        d2 = (w - e) / np.linalg.norm(w - e)
        t2 = (P - e) @ d2
        return np.where((t > a * 0.5) & (perp < 0.12 * self.k), 1.0, m) * (P[:, 0] * sx > 0), np.where(t < a, t, a + np.maximum(t2, 0))

    # ---- Grundkörper mit Zugabe e --------------------------------------------------------------------
    def torso_rows(self, e):
        g, H = self.g, self.H
        t = [list(r) for r in g.torso]
        f = [1, 1, 1, 1, 1, 1, 0.97, 0.86, 0.92, 1.0]
        # n = 2,3 trägt an den Ecken auf, deshalb etwas schmaler
        rows = []
        for (z, rx, rf, rb), q in zip(t, f):
            cy = -0.006 * self.k if z > g.zC else 0.0
            rows.append((z, 0.0, cy, rx * q * 0.985 + e, rf + e, rb + e))
        rows[-1] = (rows[-1][0] + 0.02 * H, 0, -0.012 * self.k, rows[-1][3] - 0.006, rows[-1][4] - 0.004, rows[-1][5] - 0.004)
        return rows

    def trunk(self, e, low=None):
        """Rumpf ohne Arme als Liste (Funktionen, Weichheit)"""
        g, H, k, kw = self.g, self.H, self.k, self.kw
        rows = self.torso_rows(e)
        if low:
            rows = low + [r for r in rows if r[0] > low[-1][0] + 0.01]
        q = [(tube(rows, 2.3), 0.0)]
        s = []
        for sx in (-1, 1):
            s.append(cone((sx * 0.028 * k, -0.020 * k, g.zN + 0.010 * H), (sx * g.shx * 0.86, -0.010 * k, g.zSh - 0.005 * H), 0.028 * k + e, 0.030 * kw + e))
            s.append(ell((sx * 0.076 * kw, -0.066 * kw, 0.752 * H if not self.kid else g.zSh - 0.05 * H), (0.066 * kw + e, 0.040 * kw + e, 0.075 * k + e)))
            if self.fem and not self.kid:
                s.append(ell((sx * 0.062 * kw, 0.072 * kw, 0.727 * H), (0.062 * kw + e, 0.046 * kw + e, 0.056 * k + e)))
        if not self.fem and not self.kid:                     # Brustkorb: eine Fläche, unter Stoff zeichnen sich keine zwei Hälften ab
            s.append(ell((0, 0.052 * kw, 0.742 * H), (0.135 * kw + e, 0.052 * kw + e, 0.085 * k + e)))
        q.append((s, 0.040))
        return q

    def arm(self, e, cuff, sleeve=None):
        """Arm in A-Haltung; cuff = Länge ab Schulter, sleeve = (oben, Ellbogen, Saum) feste Ärmelweite"""
        j, el, w = self.JA, self.EA, self.WA
        a, b = np.linalg.norm(el - j), np.linalg.norm(w - el)
        f = self.fa
        r = [0.046 * f + e, 0.038 * f + e, 0.040 * f + e, 0.028 * f + e]
        if sleeve:
            r = [max(r[0], sleeve[0] * f), max(r[1], sleeve[1] * f), max(r[2], sleeve[1] * f), max(r[3], sleeve[2] * f)]
        d1, d2 = (el - j) / a, (w - el) / b
        fn = []
        for sx in (-1, 1):
            m = np.array([sx, 1, 1])
            mid = el + d2 * b * 0.28
            end = j + d1 * cuff if cuff < a else el + d2 * (cuff - a)
            segs = [(j + d1 * 0.030 * self.k, el, r[0] * 0.97, r[1]), (el, mid, r[1], r[2]), (mid, w + d2 * 0.02, r[2], r[3])]
            ec = d1 if cuff < a else d2
            for p, q, ra, rb in segs:
                fn.append(capped(cone(p * m, q * m, ra, rb), end * m, ec * m))
            fn.append(ell((j + np.array([0.000, 0, -0.021]) * self.k) * m, np.array([0.042, 0.048, 0.042]) * f + e))
        return fn

    # ---- Falten --------------------------------------------------------------------------------------
    def folds_top(self, amp, seed):
        g, H = self.g, self.H
        a = np.linalg.norm(self.E - self.J)

        def fn(p):
            n1 = noise(p * 9.0, seed)
            out = np.zeros(len(p))
            tot = np.zeros(len(p))
            for sx in (-1, 1):
                m, t = self.arm_share(p, sx)
                # Ärmel: Stauchung am Ellbogen und über dem Bündchen
                bell = np.exp(-((t - a) / (0.050 * H)) ** 2) + 0.55 * np.exp(-((t - a * 1.72) / (0.030 * H)) ** 2) + 0.25
                q = np.stack([t * 30.0 + 2.2 * n1, p[:, 1] * 11.0, p[:, 0] * 4.0 - p[:, 2] * 4.0], 1)
                out += m * bell * (ridge(noise(q, seed + sx)) ** 2 - 0.25)
                tot += m
            z = p[:, 2] / H
            bell = 0.9 * np.exp(-((z - 0.60) / 0.045) ** 2) + 0.55 * np.exp(-((z - 0.72) / 0.05) ** 2) * sm(0.03, 0.12, np.abs(p[:, 0])) + 0.22
            q = np.stack([p[:, 0] * 9.0 + p[:, 2] * 7.0 * np.sign(p[:, 0]), p[:, 1] * 9.0, p[:, 2] * 22.0 + 2.0 * n1], 1)
            out += (1 - np.clip(tot, 0, 1)) * bell * (ridge(noise(q, seed + 5)) ** 2 - 0.25)
            return amp * out + 0.003 * (noise(p * 5.0, seed + 9) - 0.5)
        return fn

    def folds_leg(self, amp, seed, slim=False):
        g, H = self.g, self.H

        def fn(p):
            z = p[:, 2] / H
            n1 = noise(p * 8.0, seed)
            back = 0.6 + 0.6 * sm(0.02, -0.03, p[:, 1])
            bell = 0.85 * np.exp(-((z - 0.285) / 0.035) ** 2) * back + 1.1 * np.exp(-((z - 0.075) / 0.035) ** 2) + 0.7 * np.exp(-((z - 0.50) / 0.03) ** 2) + (0.20 if not slim else 0.12)
            q = np.stack([p[:, 0] * 10.0, p[:, 1] * 10.0, p[:, 2] * 27.0 + 2.4 * n1 + np.abs(p[:, 0]) * 14.0], 1)
            # Bügelfalte bzw. Zug vom Knie nach unten
            return amp * bell * (ridge(noise(q, seed + 3)) ** 2 - 0.25) + 0.004 * (noise(p * 6.0, seed + 7) - 0.5)
        return fn

    def folds_skirt(self, n, amp, z0, z1, seed):
        def fn(p):
            t = np.clip((z0 - p[:, 2]) / (z0 - z1), 0, 1)
            a = np.arctan2(p[:, 1], p[:, 0])
            w = np.sin(a * n + 2.0 * noise(np.stack([np.cos(a) * 1.6, np.sin(a) * 1.6, p[:, 2] * 1.5], 1), seed))
            return amp * t * w
        return fn

    # ---- Kleidung ------------------------------------------------------------------------------------
    def build_top(self):
        g, sp, H, k, kw = self.g, self.sp, self.H, self.k, self.kw
        top = sp["top"]
        e = {"tshirt": 0.006, "pulli": 0.010, "hoodie": 0.013, "jacke": 0.016, "mantel": 0.019, "kleid": 0.006}[top] * k
        hem = {"tshirt": -0.030, "pulli": -0.032, "hoodie": -0.040, "jacke": -0.050, "mantel": 0.0, "kleid": 0.0}[top] * H
        zh = g.zBelt + hem
        low = None
        if top == "mantel":
            zh = g.zKnee + (0.015 if sp.get("langmantel") else 0.075) * H
        if top == "kleid":
            zh = g.zKnee + sp.get("rock_len", 0.035) * H
        rh = self.torso_rows(e)[1]
        if top in ("mantel", "kleid"):
            fl = sp.get("rock_weite", 0.25) if top == "kleid" else 0.13
            d = g.zHipJ - zh
            low = [(zh - 0.02, 0, 0, rh[3] + fl * d * 0.9, rh[4] + fl * d * 0.8, rh[5] + fl * d * 0.7), (g.zHipJ, 0, 0, rh[3] + 0.004, rh[4] + 0.004, rh[5] + 0.004)]
        elif zh < g.zHipJ - 0.045 * H + 0.02:
            zh = g.zHipJ - 0.020 * H
        L = np.linalg.norm(self.E - self.J) + np.linalg.norm(self.Wr - self.E)
        short = top == "tshirt" or sp.get("kurzarm")
        cuff = 0.115 * H if short else L + 0.006 * H
        sleeve = {"tshirt": (0.053, 0.060, 0.058), "kleid": (0.053, 0.056, 0.052), "pulli": (0.051, 0.046, 0.034), "hoodie": (0.054, 0.049, 0.037),
                  "jacke": (0.056, 0.051, 0.043), "mantel": (0.057, 0.053, 0.046)}[top]
        x = max(self.WA[0] + 0.07, rh[3] + 0.16)
        F = Field((-x, -0.30 * k - 0.06, zh - 0.03), (x, 0.26 * k + sp.get("belly", 0) + 0.05, g.zN + 0.075 * H), 0.0055)
        for fn, q in self.trunk(e, low):
            F.add(fn, q)
        F.add(self.arm(e, cuff, sleeve), 0.022)
        amp = {"tshirt": 0.013, "pulli": 0.016, "hoodie": 0.019, "jacke": 0.020, "mantel": 0.016, "kleid": 0.010}[top] * k
        F.displace(self.folds_top(amp, self.rng.integers(100)))
        if low:
            F.displace(self.folds_skirt(7 if top == "kleid" else 5, 0.014 if top == "kleid" else 0.007, g.zHipJ, zh, 3))
        if top in ("pulli", "hoodie"):                             # Bündchen zieht den Saum ein, darüber staut sich der Stoff
            F.displace(lambda p: 0.010 * k * (np.exp(-((p[:, 2] - zh - 0.075 * k) / (0.030 * k)) ** 2) - 1.1 * (1 - sm(0.030, 0.050, (p[:, 2] - zh) / k))) * (np.abs(p[:, 0]) < 0.24 * k))
        # Außenkante der Schulter: Beim Absenken der Arme schiebt sich hier Stoff zu einem Höcker auf, deshalb vorher abtragen
        up = np.array([math.cos(PHI), 0.0, math.sin(PHI)])

        def shoulder(p):
            o = np.zeros(len(p))
            for sx in (-1, 1):
                c = (self.JA + up * 0.048 * self.fa) * [sx, 1, 1]
                o += np.exp(-(((p - c) / (0.050 * k)) ** 2).sum(1))
            return -0.013 * k * o
        F.displace(shoulder)
        self.under = F.copy()                                   # Hülle ohne Saum: Hose und Rock bleiben darunter
        F.clip(lambda X, Y, Z: zh - Z + 0.004 * np.sin(X * 40.0) * k)
        rn = (0.049 if self.fem else 0.057) * kw * (0.9 if self.kid else 1.0)
        nc = lambda r: cone((0, -0.016 * k, g.zN - 0.03 * H), (0, 0.004 * k, g.zN + 0.08 * H), r, r)
        slope = 0.42
        zc = g.zN + 0.010 * H
        lift = {"tshirt": -0.004, "kleid": -0.012, "pulli": 0.004, "hoodie": 0.0, "jacke": 0.004, "mantel": 0.002}[top] * H
        F.clip(lambda X, Y, Z: np.where(np.abs(X) < 0.14 * k, Z - (zc + lift - slope * (Y + 0.02 * k)), -1.0))
        ring = lambda r, th, up: self._ring(rn + r, th, zc + lift + up, slope)
        F.cut(nc(rn + 0.004 * k), 0.003)
        inner = top in ("jacke", "mantel")
        if top in ("tshirt", "pulli", "kleid"):
            F.add(ring(0.011 * k, 0.0055 * k, 0.000), 0.004)
        elif top == "hoodie":
            F.add([ell((0, -0.082 * k, g.zN + 0.004 * H), (0.098 * k, 0.050 * k, 0.062 * k)), ring(0.030 * k, 0.019 * k, 0.004)], 0.022)
            F.cut(ell((0, -0.050 * k, g.zN + 0.045 * H), (0.070 * k, 0.040 * k, 0.050 * k)), 0.012)
        else:
            # Stehkragen, vorn offen
            hc = (0.048 if top == "jacke" else 0.040) * k
            C = F.like()
            C.add(cone((0, -0.016 * k, g.zN - 0.03 * H), (0, -0.004 * k, g.zN + 0.08 * H), rn + 0.026 * k, rn + 0.030 * k))
            C.cut(nc(rn + 0.017 * k))
            C.clip(lambda X, Y, Z: np.maximum(Z - (zc + hc - 0.55 * (Y + 0.02 * k)), g.zN - 0.03 * H - Z), 0.004)
            F.f = smin(F.f, C.f, 0.008)
        if inner:
            w0, w1 = (0.006, sp.get("offen", 0.040)) if top == "jacke" else (0.004, 0.034)
            zt = g.zN - 0.03 * H
            z0 = zh if sp.get("weit_offen") else 0.66 * H
            wd = lambda Z: (w0 + (w1 - w0) * sm(z0, zt, Z)) * k
            F.clip(lambda X, Y, Z: np.where(Y > 0.0, wd(Z) - np.abs(X - 0.006 * k), -1.0) if sp.get("weit_offen") or top == "jacke" else
                   np.where((Y > 0.0) & (Z > z0), wd(Z) - np.abs(X - 0.006 * k), -1.0), 0.003)
            if not sp.get("weit_offen"):                           # Untertritt: eine Seite liegt über der anderen
                F.displace(lambda p: 0.0045 * k * sm(0.006, 0.009, p[:, 0] / k) * (1 - sm(0.030, 0.060, p[:, 0] / k)) * (p[:, 1] > 0))
        V, N, T = F.mesh(6400 if low is None else 7400)
        self._dressed(V, N, T, TOP, top in ("mantel", "kleid"))
        if inner:                                                  # Hemd darunter, nur im Ausschnitt sichtbar
            G = Field((-0.13 * k, -0.02, zh + 0.02 if sp.get("weit_offen") else 0.62 * H), (0.13 * k, 0.24 * k + sp.get("belly", 0), g.zN + 0.05 * H), 0.006)
            for fn, q in self.trunk(0.006 * k):
                G.add(fn, q)
            G.clip(lambda X, Y, Z: Z - (zc + 0.004 * H - 0.55 * (Y + 0.02 * k)))
            G.cut(nc(rn + 0.003 * k), 0.003)
            G.add(self._ring(rn + 0.009 * k, 0.0060 * k, zc + 0.004 * H, 0.55), 0.004)
            V, N, T = G.mesh(700, keep=lambda p: (p[:, 1] > 0.02) & (np.abs(p[:, 0]) < 0.10 * k))
            self.put(V, N, T, TOP2, self.w_torso(V[:, 2]))
        self.zh, self.e = zh, e
        self.top_field = F

    def _ring(self, R, r, z0, slope):
        """Wulst um den Hals, vorn tiefer"""
        k = self.k

        def f(x, y, z):
            d = np.sqrt(x * x + ((y + 0.012 * k) / 1.02) ** 2) - R
            return np.sqrt(d * d + (z - (z0 - slope * (y + 0.02 * k))) ** 2) - r
        m = R + r
        f.lo, f.hi = np.array([-m, -m - 0.012 * k, z0 - slope * (m + 0.02 * k) - r]), np.array([m, m, z0 + slope * m + r])
        return f

    def _dressed(self, V, N, T, part, skirt, shade=0.5):
        """Gewichte in A-Haltung bestimmen, dann Arme in die Ruhelage drehen"""
        w = self.w_skirt(V) if skirt else self.w_torso(V[:, 2])
        if not skirt:                                             # Saum über der Hüfte geht mit dem Bein mit
            hip = w.pop("Hips")
            for b, v in self.w_leg(V).items():
                w[b] = w.get(b, 0.0) + hip * v
        tot = np.zeros(len(V))
        W = {}
        P, M = V, N
        for sx, s in ((-1, "L"), (1, "R")):
            m, t = self.arm_share(V, sx)
            for b, v in seg(t, self.arm_nodes(s)).items():
                W[b] = v * m
            tot += m
            q = self.swing(P, -m, sx)
            M = self.swing(self.J * [sx, 1, 1] + M, -m, sx) - self.J * [sx, 1, 1]
            P = q
        for b, v in w.items():
            W[b] = W.get(b, 0.0) + v * (1 - tot)
        self.put(P, M, T, part, W, shade)

    def leg_rows(self, kind):
        g, H, k, kw = self.g, self.H, self.k, self.kw
        f = 0.96 if self.fem else 1.0
        mid = 0.40 * H if not self.kid else (g.zHipJ + g.zKnee) * 0.5
        z = [g.zAnk - 0.012 * H, g.zAnk + 0.012 * H, 0.115 * H, 0.205 * H, g.zKnee - 0.02 * H, g.zKnee + 0.025 * H, mid, g.zHipJ - 0.04 * H, g.zHipJ + 0.03 * H]
        cy = [0, 0, -0.004, -0.012, 0.000, 0.005, 0.002, 0, -0.004]
        skin = [0.037, 0.036, 0.043, 0.058, 0.052, 0.058, 0.073, 0.087, 0.086]
        r = {"skin": skin, "slim": [0.047, 0.047, 0.050, 0.064, 0.061, 0.066, 0.081, 0.095, 0.092],
             "hose": [0.062, 0.060, 0.057, 0.061, 0.062, 0.067, 0.081, 0.094, 0.092]}[kind]
        return [(zz, 0.0, c * k, q * f * kw, q * f * kw * 1.06, q * f * kw * 1.06) for zz, c, q in zip(z, cy, r)]

    def build_bottom(self):
        g, sp, H, k, kw = self.g, self.sp, self.H, self.k, self.kw
        b = sp["bottom"]
        x = 0.24 * kw + 0.05
        long_top = sp["top"] in ("mantel", "kleid")
        pelvis = lambda e: [tube([(z, 0, 0, rx + e, rf + e, rb + e) for z, _, _, rx, rf, rb in self.torso_rows(0.0)[:4]], 2.2)]
        glut = lambda e: [ell((sx * 0.074 * kw, -0.060 * kw, g.zHipJ + 0.004 * H), (0.080 * kw + e, 0.062 * kw + e, 0.082 * k + e)) for sx in (-1, 1)]
        shift = lambda rows, sx: [(r[0], sx * g.hx + sx * 0.006 * k * sm(g.zKnee, g.zHipJ, r[0]), *r[2:]) for r in rows]
        if b in ("hose", "shorts"):
            zt = g.zBelt + 0.03 * H
            kind = "slim" if sp.get("hose_eng") else "hose"
            rows = self.leg_rows(kind)
            z0 = g.zAnk - 0.014 * H
            if b == "shorts":
                z0 = g.zKnee + 0.035 * H
                rows = [(z0 - 0.02, 0, 0.002, 0.086 * kw, 0.088 * kw, 0.088 * kw)] + [r for r in rows if r[0] > z0 + 0.06 * H]
            F = Field((-x, -0.24 * kw - 0.03, z0 - 0.02), (x, 0.22 * kw + sp.get("belly", 0) + 0.03, zt + 0.02), 0.0055)
            F.add([tube(shift(rows, sx), 2.1) for sx in (-1, 1)], 0.006)
            F.add(pelvis(0.007 * k), 0.030)
            F.add(glut(0.004 * k), 0.030)
            F.displace(self.folds_leg((0.012 if kind == "slim" else 0.019) * k, self.rng.integers(100), kind == "slim"))
            self._tuck(F, 0.020 if long_top else 0.006)
            F.clip(lambda X, Y, Z: np.maximum(z0 - Z - 0.10 * np.minimum(Y, 0.0), Z - zt))
            # unter Mantel oder Kleid entfällt die Hose: beim Gehen sticht sonst der Oberschenkel durch den Stoff
            cover = self.zh + 0.040 * H if long_top else 9.0
            V, N, T = F.mesh(3600 if b == "hose" else 1900, keep=lambda p: p[:, 2] < cover)
            self.put(V, N, T, BOTTOM, self.w_leg(V))
        if b in ("rock",):
            z0, z1 = g.zBelt + 0.015 * H, g.zKnee + sp.get("rock_len", 0.035) * H
            fl = sp.get("rock_weite", 0.25)
            r1 = self.torso_rows(0.010 * k)
            d = g.zHipJ - z1
            rows = [(z1 - 0.02, 0, 0, r1[1][3] + fl * d, r1[1][4] + fl * d * 0.85, r1[1][5] + fl * d * 0.8), (g.zHipJ, 0, 0, *r1[1][3:]), (z0 + 0.02, 0, 0, *r1[2][3:])]
            m = rows[0][3] + 0.04
            F = Field((-m, -m, z1 - 0.03), (m, m, z0 + 0.03), 0.006)
            F.add(tube(rows, 2.1))
            F.displace(self.folds_skirt(9 if fl > 0.2 else 5, 0.016 if fl > 0.2 else 0.006, g.zHipJ + 0.02, z1, 5), 0.05)
            self._tuck(F)
            F.clip(lambda X, Y, Z: np.maximum(z1 - Z, Z - z0))
            V, N, T = F.mesh(1900)
            self.put(V, N, T, BOTTOM, self.w_skirt(V))
        if b != "hose":
            zt = {"shorts": g.zKnee + 0.08 * H}.get(b, g.zKnee + 0.12 * H)
            F = Field((-x, -0.13 * kw - 0.02, g.zAnk - 0.03 * H), (x, 0.12 * kw + 0.02, zt), 0.0045)
            F.add([tube(shift(self.leg_rows("skin"), sx), 2.0) for sx in (-1, 1)])
            for sx in (-1, 1):                                    # Kniescheibe, Wade
                F.add(ell((sx * g.hx, 0.034 * kw, g.zKnee + 0.004 * H), (0.030 * kw, 0.024 * kw, 0.034 * k)), 0.022)
                F.add(ell((sx * (g.hx + 0.006 * k), -0.030 * kw, 0.215 * H), (0.040 * kw, 0.036 * kw, 0.075 * k)), 0.025)
            V, N, T = F.mesh(1700)
            self.put(V, N, T, TOP2 if sp.get("strumpf") or b == "kleid" and sp.get("strumpf") else SKIN, self.w_leg(V))

    def _tuck(self, F, gap=0.006):
        U, zh = self.under, self.zh
        P = np.stack(np.meshgrid(*[F.lo[i] + np.arange(F.n[i]) * F.h for i in range(3)], indexing="ij"), -1)
        m = (P[..., 2] > zh - 0.004) & (P[..., 2] < zh + 0.16)
        d = U.at(P[m]) + gap
        ok = np.all((P[m] > U.lo) & (P[m] < U.lo + (np.array(U.n) - 1) * U.h), axis=1)
        f = F.f[m]
        F.f[m] = np.where(ok, np.maximum(f, d), f)

    def build_shoes(self):
        g, sp = self.g, self.sp
        s = self.k * (0.93 if self.fem else 1.0) * (0.95 if self.kid else 1.0)
        boot = sp.get("stiefel", False)
        sport = sp.get("sohle", 0) > 0.5
        F = Field((-0.075, -0.115, -0.004), (0.075, 0.225, 0.30 if boot else 0.135), 0.0036)
        w = 1.0 if not self.fem else 0.92
        F.add([cone((0, -0.050, 0.044), (0.002, 0.070, 0.038), 0.036 * w, 0.040 * w, (1.0, 1.0)), cone((0.002, 0.070, 0.038), (-0.004, 0.150, 0.029), 0.042 * w, 0.032 * w)], 0.02)
        F.add(cone((-0.006, 0.120, 0.026), (-0.010, 0.166, 0.024), 0.032 * w, 0.024 * w), 0.02)
        F.add(cone((0, -0.036, 0.055), (0, -0.030, 0.26 if boot else 0.098), 0.041, 0.046 if boot else 0.040), 0.025)
        F.add(cone((0, 0.000, 0.080), (0, 0.075, 0.056), 0.028, 0.026), 0.025)                     # Rist mit Zunge
        F.displace(lambda p: 0.0022 * (ridge(noise(np.stack([p[:, 0] * 9, p[:, 1] * 60, p[:, 2] * 9], 1), 4)) ** 2) * np.exp(-((p[:, 1] - 0.078) / 0.025) ** 2), 0.02)
        zt = 0.245 if boot else 0.098
        F.clip(lambda X, Y, Z: np.maximum(0.016 - Z, Z - (zt - 0.18 * (Y + 0.03) * (0 if boot else 1))), 0.004)
        if not boot:
            F.cut(cone((0, -0.034, 0.088), (0, -0.030, 0.14), 0.030, 0.034), 0.004)
        U = F.mesh(1000 if boot else 850)
        G = Field((-0.075, -0.115, -0.004), (0.075, 0.225, 0.05), 0.0036)
        b = 0.004 if sport else 0.0025
        o = [(0, -0.050, 0.036), (0.002, 0.070, 0.042), (-0.005, 0.140, 0.033), (-0.010, 0.166, 0.025)]
        for a, c in zip(o[:-1], o[1:]):
            q = cone((a[0], a[1], 0.0), (c[0], c[1], 0.0), a[2] * w + b, c[2] * w + b)
            flat = lambda x, y, z, q=q: q(x, y, np.zeros_like(z))
            flat.lo, flat.hi = q.lo * [1, 1, 0], q.hi * [1, 1, 0] + [0, 0, 0.05]
            G.add(flat, 0.012)
        ht = (0.030, 0.022) if sport else (0.024, 0.017)
        G.clip(lambda X, Y, Z: np.maximum(-Z + 0.012 * sm(0.13, 0.20, Y), Z - (ht[1] + (ht[0] - ht[1]) * sm(0.02, -0.04, Y) + 0.010 * sm(0.12, 0.19, Y))), 0.003)
        B = G.mesh(420)
        for sx, side in ((-1, "L"), (1, "R")):
            for (V, N, T), part, sh in ((U, SHOES, 0.5), (B, NEUT, sp.get("sohle", 0.10))):
                a = -0.10 * sx                                    # Fußspitzen leicht nach außen
                P = V * s * [sx, 1, 1]
                M = N * [sx, 1, 1]
                R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
                P, M = P @ R.T, M @ R.T
                P[:, 0] += sx * g.hx
                W = seg(P[:, 2], [(g.zAnk + 0.045 * self.H, "LowerLeg_" + side), (g.zAnk + 0.004 * self.H, "Foot_" + side)])
                self.put(P, M, T if sx > 0 else T[:, ::-1], part, W, sh)

    # ---- Hände, Unterarme ----------------------------------------------------------------------------
    def build_hands(self):
        g = self.g
        q = (0.90 if self.fem else 1.0) * self.k * (0.86 if self.kid else 1.0)
        fn = [cone((0, 0, 0.030), (0, 0, -0.014), 0.027, 0.0255, (0.80, 1.05))]
        F = Field((-0.075, -0.060, -0.20), (0.045, 0.085, 0.045), 0.0024)
        F.add(fn)
        F.add(rbox((-0.001, 0.000, -0.046), (0.0135, 0.039, 0.044), 0.0125), 0.012)
        F.add(cone((-0.006, 0.022, -0.016), (-0.011, 0.040, -0.048), 0.0145, 0.0125), 0.010)
        for y, L, r, c in ((0.0290, 0.068, 0.0086, 0.16), (0.0095, 0.077, 0.0089, 0.20), (-0.0105, 0.071, 0.0085, 0.26), (-0.0290, 0.054, 0.0076, 0.32)):
            p = np.array([0.001, y * 0.97, -0.082])
            a = c * 0.6
            for f, ra, rb in ((0.45, 1.0, 0.95), (0.30, 0.95, 0.90), (0.25, 0.90, 0.80)):
                n = p + L * f * np.array([-math.sin(a), y * 0.12, -math.cos(a)])
                F.add(cone(p, n, r * ra, r * rb), 0.004 if f < 0.4 else 0.006)
                p, a = n, a + c * 1.3
        for a, b, ra, rb in (((-0.010, 0.036, -0.040), (-0.016, 0.055, -0.074), 0.0115, 0.0098), ((-0.016, 0.055, -0.074), (-0.021, 0.060, -0.100), 0.0098, 0.0078)):
            F.add(cone(a, b, ra, rb), 0.006)
        short = self.sp["top"] == "tshirt" or self.sp.get("kurzarm")
        F.clip(lambda X, Y, Z: Z - (0.018 if short else 0.034))
        V, N, T = F.mesh(1000)
        for sx, s in ((-1, "L"), (1, "R")):
            m = np.array([sx, 1, 1])
            P = V * q * m + self.Wr * m
            a = np.linalg.norm(self.Wr - self.E)
            W = seg(self.Wr[2] - P[:, 2], [(-0.020 * self.H, "LowerArm_" + s), (0.012 * self.H, "Hand_" + s)])
            self.put(P, N * m, T if sx > 0 else T[:, ::-1], SKIN, W)
        if short:
            f = self.fa
            G = Field(np.minimum(self.J, self.Wr) - 0.075, np.maximum(self.J, self.Wr) + 0.075, 0.0045)
            j, e, w = self.J, self.E, self.Wr
            mid = e + (w - e) * 0.28
            G.add([cone(j, e, 0.042 * f, 0.038 * f), cone(e, mid, 0.040 * f, 0.043 * f), cone(mid, w + (e - w) * 0.25, 0.043 * f, 0.029 * q), cone(w + [0, 0, 0.055 * q], w, 0.0285 * q, 0.0262 * q, (0.80, 1.05))], 0.016)
            G.add(ell(j + (e - j) * 0.55 + [0, 0.005, 0], (0.034 * f, 0.038 * f, 0.075 * self.k)), 0.02)
            z1 = self.J[2] - 0.098 * self.H
            G.clip(lambda X, Y, Z: np.maximum(Z - z1, self.Wr[2] + 0.017 * q - Z))
            V, N, T = G.mesh(700)
            for sx, s in ((-1, "L"), (1, "R")):
                m = np.array([sx, 1, 1])
                t = np.where(V[:, 2] > e[2], (V - j) @ ((e - j) / np.linalg.norm(e - j)), np.linalg.norm(e - j) + (V - e) @ ((w - e) / np.linalg.norm(w - e)))
                self.put(V * m, N * m, T if sx > 0 else T[:, ::-1], SKIN, seg(t, self.arm_nodes(s)))

    # ---- Kopf ----------------------------------------------------------------------------------------
    def _warp(self, fn):
        """Kinder: Gesichtszüge tiefer, Stirn höher; Kopfmaß bleibt"""
        if not self.kid:
            return fn
        zs, zt = np.array([-0.2, 0.0, 0.1055, 0.235, 0.4]), np.array([-0.2, 0.0, 0.1185, 0.235, 0.4])

        def f(x, y, z):
            return fn(x, y, np.interp(z.ravel(), zs, zt).reshape(z.shape))
        f.lo, f.hi = fn.lo - [0, 0, 0.014], fn.hi
        return f

    def face_params(self):
        r = self.rng.uniform
        f, kd = self.fem, self.kid
        return dict(jaw=(0.048 if f else 0.053) * r(0.96, 1.05), gon=0.0 if f or kd else r(0.7, 1.15), nose=(0.90 if f else 1.0) * r(0.92, 1.10) * (0.72 if kd else 1.0),
                    nw=r(0.92, 1.12) * (0.92 if f else 1.0), brow=0.35 if f else (0.1 if kd else r(0.8, 1.15)), lip=(1.25 if f else 1.0) * r(0.88, 1.12),
                    cheek=r(0.9, 1.1) * (1.10 if kd else 1.0), chin=r(0.92, 1.08), wide=r(0.97, 1.03))

    def head_base(self, F):
        """Schädel, Gesichtsflächen und Hals ohne Einzelheiten; darauf sitzen auch Haare und Mützen"""
        q, w = self.q, self._warp
        wd = q["wide"]
        F.add(w(ell((0, -0.006, 0.150), (0.0755 * wd, 0.096, 0.084))))
        F.add(w(ell((0, 0.028, 0.158), (0.063 * wd, 0.061, 0.052))), 0.02)
        F.add(w(ell((0, 0.028, 0.100), (0.0625 * wd, 0.061, 0.072))), 0.02)
        F.add(w(ell((0, 0.026, 0.050), (q["jaw"], 0.054, 0.047))), 0.022)
        if q["gon"]:
            F.add([w(ell((sx * 0.042 * wd, 0.006, 0.050), (0.013 * q["gon"], 0.022, 0.024))) for sx in (-1, 1)], 0.022)
        F.add(w(ell((0, 0.070, 0.0145), (0.021 * q["chin"], 0.017, 0.0145))), 0.018)
        F.add([w(ell((sx * 0.043 * q["cheek"], 0.050, 0.094), (0.0195, 0.025, 0.018))) for sx in (-1, 1)], 0.022)
        F.add([w(ell((sx * 0.035 * q["cheek"], 0.046, 0.062), (0.0215, 0.027, 0.027))) for sx in (-1, 1)], 0.022)
        rn = (0.046 if self.fem else 0.054) * (0.86 if self.kid else 1.0)
        F.add(cone((0, -0.018, 0.070), (0, -0.032, -0.10), rn, rn * 1.04), 0.022)
        return F

    def build_head(self):
        g = self.g
        self.q = q = self.face_params()
        w = self._warp
        kh = g.hh / 0.235
        O = np.array([0, 0.012 * self.k, g.zChin])
        self.O, self.kh = O, kh
        F = Field((-0.098, -0.118, -0.095), (0.098, 0.138, 0.243), 0.0020)
        self.head_base(F)
        rn = (0.046 if self.fem else 0.054) * (0.86 if self.kid else 1.0)
        F.add([cone((sx * 0.052, -0.014, 0.060), (sx * 0.013, 0.008, -0.082), 0.0085, 0.0075) for sx in (-1, 1)], 0.020)
        if not self.fem and not self.kid:
            F.add(ell((0, 0.030, -0.022), (0.009, 0.010, 0.013)), 0.014)
        # Brauenwulst, Augenhöhlen
        if q["brow"] > 0.2:
            F.add([w(cone((sx * 0.010, 0.0845, 0.1345), (sx * 0.044, 0.0690, 0.1375), 0.0075 * (0.75 + 0.3 * q["brow"]), 0.0065)) for sx in (-1, 1)], 0.012)
        F.cut([w(ell((sx * 0.0325, 0.0955, 0.1185), (0.0195, 0.0155, 0.0125))) for sx in (-1, 1)], 0.011)
        # Lider: Kugelschale um den Augapfel, Spalt dazwischen
        for sx in (-1, 1):
            c = EYE * [sx, 1, 1]

            def lids(x, y, z, c=c):
                d = np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2)
                u = np.clip(np.abs(x - c[0]) / 0.0150, 0, 1) ** 2
                op = np.maximum(z - (c[2] + 0.0037 * (1 - u) + 0.0002), (c[2] - 0.0034 * (1 - u)) - z)
                return np.maximum(d - 0.0136, -np.maximum(op, -(y - c[1])) - 0.0002)
            lids.lo, lids.hi = c - 0.0136, c + 0.0136
            F.add(w(lids), 0.0035)

            def slit(x, y, z, c=c):
                d = np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2)
                u = np.clip(np.abs(x - c[0]) / 0.0150, 0, 1) ** 2
                op = np.maximum(z - (c[2] + 0.0037 * (1 - u)), (c[2] - 0.0034 * (1 - u)) - z)
                return np.maximum(np.maximum(op, d - 0.020), c[1] + 0.002 - y)
            slit.lo, slit.hi = c - 0.020, c + 0.020
            F.cut(w(slit), 0.0008)
        # Nase
        nl, nw = q["nose"], q["nw"]
        tip = np.array([0, 0.086 + 0.0235 * nl, 0.0835])
        F.add(w(cone((0, 0.0835, 0.1235), tip, 0.0062, 0.0092 * nw)), 0.011)
        F.add([w(ell((sx * 0.0112 * nw, 0.0950, 0.0800), (0.0064 * nw, 0.0098, 0.0066))) for sx in (-1, 1)], 0.007)
        F.add(w(ell((0, 0.0990, 0.0765), (0.0048, 0.0085, 0.0045))), 0.004)
        F.cut([w(ell((sx * 0.0062 * nw, 0.1005, 0.0735), (0.0031, 0.0048, 0.0036))) for sx in (-1, 1)], 0.003)
        # Mundpartie und Lippen
        lp = q["lip"]
        F.add(w(ell((0, 0.066, 0.0530), (0.033, 0.0280, 0.0240))), 0.022)
        up = [(-0.0245, 0.0792, 0.0497), (-0.0065, 0.0942, 0.0535), (0, 0.0944, 0.0526), (0.0065, 0.0942, 0.0535), (0.0245, 0.0792, 0.0497)]
        lo = [(-0.0228, 0.0797, 0.0491), (-0.0080, 0.0932, 0.0452), (0.0080, 0.0932, 0.0452), (0.0228, 0.0797, 0.0491)]
        L = F.like()
        L.add([w(cone(a, b, ra * lp, rb * lp)) for a, b, ra, rb in zip(up[:-1], up[1:], (0.0012, 0.0036, 0.0033, 0.0036), (0.0036, 0.0033, 0.0036, 0.0012))], 0.002, 0.02)
        L.add([w(cone(a, b, ra * lp, rb * lp)) for a, b, ra, rb in zip(lo[:-1], lo[1:], (0.0012, 0.0046, 0.0046), (0.0046, 0.0046, 0.0012))], 0.0015, 0.02)
        F.f = smin(F.f, L.f, 0.0045)
        ml = [(-0.0250, 0.0815, 0.0495), (-0.009, 0.0968, 0.0494), (0.009, 0.0968, 0.0494), (0.0250, 0.0815, 0.0495)]
        F.cut([w(cone(a, b, 0.0011, 0.0011)) for a, b in zip(ml[:-1], ml[1:])], 0.0022)
        F.cut(w(ell((0, 0.0985, 0.0365), (0.016, 0.0085, 0.0050))), 0.008)                         # Grübchen über dem Kinn
        # Ohren
        for sx in (-1, 1):
            if self.sp["hair"] == "kopftuch":
                continue
            c = (sx * 0.0725 * q["wide"], -0.008, 0.104)
            F.add(w(ell(c, (0.0070, 0.0160, 0.0275), ("z", -0.26 * sx))), 0.007)
            F.cut(w(ell((c[0] + sx * 0.0065, c[1] + 0.002, c[2] + 0.002), (0.0055, 0.0095, 0.0160), ("z", -0.26 * sx))), 0.004)
        if self.old:                                                # weichere Wangen, Tränensäcke
            F.add([w(ell((sx * 0.030, 0.058, 0.030), (0.016, 0.018, 0.018))) for sx in (-1, 1)], 0.02)
            F.displace(lambda p: -0.0016 * np.exp(-((np.abs(p[:, 0]) - 0.026 - (0.072 - p[:, 2]) * 0.35) / 0.004) ** 2) * sm(0.040, 0.05, p[:, 2]) * (1 - sm(0.070, 0.082, p[:, 2])) * (p[:, 1] > 0.05), 0.01)
        # Halsausschnitt unten
        F.clip(lambda X, Y, Z: -0.088 - Z)
        self.face = F
        V, N, T = F.mesh(5600)
        zz = V[:, 2] * kh + 0.9 * np.maximum(V[:, 1] + 0.004, 0) * kh
        nn = [(g.zN - 0.012 - O[2], "Chest"), (g.zN + 0.012 * self.H - O[2], "Neck"), (0.020 * kh, "Neck"), (0.058 * kh, "Head")]
        self.put(V * kh + O, N, T, SKIN, seg(zz, nn))
        # Augäpfel
        for sx in (-1, 1):
            c = EYE * [sx, 1, 1]
            if self.kid:
                c = c * [1, 1, 0] + [0, 0, 0.1055]
            V, T = [], []
            nu, nv = 12, 6
            for i in range(nv + 1):
                a = 0.5 * math.pi * i / nv
                for j in range(nu):
                    b = 2 * math.pi * j / nu
                    V.append((math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)))
            for i in range(nv):
                for j in range(nu):
                    a, b = i * nu + j, i * nu + (j + 1) % nu
                    T += [(a, a + nu, b + nu), (a, b + nu, b)]
            V, T = np.array(V), np.array(T)
            fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
            fl = (fn * V[T].sum(1)).sum(1) < 0
            T[fl] = T[fl][:, ::-1]
            self.put((V * 0.0122 + c) * kh + O, V, T, NEUT, {"Head": np.ones(len(V))}, 0.86)

    def _put_head(self, m, part, shade=0.5, nodes=None):
        V, N, T = m
        if not len(V):
            return
        W = {"Head": np.ones(len(V))} if nodes is None else seg(V[:, 2], nodes)
        self.put(V * self.kh + self.O, N, T, part, W, shade)

    def _stubble(self, F, reach):
        """Haut dicht am Haar dunkelt ein, damit der Ansatz nicht wie eine Helmkante steht"""
        P = (self.parts[0][0] - self.O) / self.kh
        ok = np.all((P > F.lo) & (P < F.lo + (np.array(F.n) - 1) * F.h), axis=1)
        s = np.where(ok, 1 - sm(-0.001, reach, F.at(P)), 0.0)
        self.stub = s if self.stub is None else np.maximum(self.stub, s)

    def _cull_skin(self, M):
        V, N, T, part, sh, A = self.parts[0]
        inside = M.at((V - self.O) / self.kh) < -0.002
        keep = ~inside[T].all(1)
        self.parts[0] = (V, N, T[keep], part, sh[keep], A)

    def build_hair(self):
        sp, st = self.sp, self.sp["hair"]
        kh = self.kh
        hat = st in ("muetze", "kappe", "hut")
        # Haaransatz: Höhe je Tiefe y (vorn Stirn, vor dem Ohr Koteletten, hinter dem Ohr Nacken)
        ys = [-0.12, -0.045, -0.024, -0.014, 0.012, 0.020, 0.040, 0.062, 0.080, 0.12]
        zs = [0.040, 0.042, 0.080, 0.136, 0.138, 0.112, 0.150, 0.176, 0.187, 0.190]
        if self.fem:
            zs = [0.030, 0.034, 0.076, 0.134, 0.136, 0.106, 0.146, 0.172, 0.182, 0.185]
        F = Field((-0.135, -0.165, -0.20 if st == "lang" else -0.06), (0.135, 0.135, 0.300), 0.0030)
        self.head_base(F)
        B = F.copy()
        line = lambda p: np.interp(p[:, 1], ys, zs) + 0.006 * sm(0.030, 0.052, np.abs(p[:, 0])) * (p[:, 1] > 0.03)
        T0 = {"kurz": (0.008, 0.017), "kurz2": (0.009, 0.030), "kranz": (0.008, 0.0), "glatze": (0.004, 0.0), "bob": (0.018, 0.020), "lang": (0.014, 0.018),
              "locken": (0.032, 0.040), "zopf": (0.007, 0.010), "dutt": (0.007, 0.010), "dutt_tief": (0.008, 0.012), "zoepfe": (0.007, 0.010),
              "muetze": (0.006, 0.004), "kappe": (0.008, 0.004), "hut": (0.008, 0.004), "kopftuch": (0.0, 0.0)}[st]
        if st != "kopftuch":
            curl = st == "locken"
            sleek = st in ("zopf", "dutt", "dutt_tief", "zoepfe", "bob", "lang")

            def grow(p):
                zl = line(p)
                a = sm(0.0, 0.034 if st in ("kurz", "kurz2") else 0.024, p[:, 2] - zl + 0.011 * (noise(np.stack([p[:, 0] * 210.0, p[:, 1] * 210.0, p[:, 2] * 25.0], 1), 2) - 0.5))
                up = sm(0.165, 0.222, p[:, 2])
                t = T0[0] * (1 - up) + T0[1] * up
                if st == "kurz2":                                  # Schopf nach vorn oben
                    t = t * (0.75 + 0.55 * sm(-0.04, 0.06, p[:, 1]))
                if st in ("kranz", "glatze"):
                    a = a * (1 - sm(0.150, 0.172, p[:, 2]))
                ph = np.arctan2(p[:, 0], p[:, 1])
                if curl:
                    s = 0.008 * (noise(p * 55.0, 3) - 0.35) + 0.005 * (noise(p * 120.0, 4) - 0.5)
                else:                                              # Strähnen: seitlich nach unten, oben nach hinten
                    q = np.stack([p[:, 0] * 150.0, p[:, 1] * 26.0, p[:, 2] * 26.0], 1) * up[:, None] + np.stack([ph * 14.0, ph * 0.0, p[:, 2] * 16.0 + p[:, 1] * 10.0], 1) * (1 - up[:, None])
                    s = (0.0022 if sleek else 0.0042) * (noise(q, 5) - 0.4)
                return -0.004 + a * (t + 0.004 + s)
            F.displace(grow, 0.05)
            drop = None
            if st in ("bob", "lang"):
                zb = 0.012 if st == "bob" else -0.16
                C = F.like()
                C.add(ell((0, -0.016, 0.105), (0.090, 0.098, 0.128)))
                if st == "bob":
                    C.add([cone((sx * 0.068, -0.010, 0.11), (sx * 0.066, 0.000, 0.0), 0.024, 0.022) for sx in (-1, 1)], 0.03)
                    C.add(cone((0, -0.062, 0.10), (0, -0.060, 0.0), 0.050, 0.044, (1.35, 1.0)), 0.03)
                else:
                    C.add([cone((sx * 0.066, -0.020, 0.10), (sx * 0.074, -0.042, -0.02), 0.024, 0.026) for sx in (-1, 1)], 0.03)
                    C.add([cone((sx * 0.066, -0.040, 0.00), (sx * 0.058, -0.068, -0.15), 0.030, 0.022) for sx in (-1, 1)], 0.03)
                    C.add(cone((0, -0.066, 0.10), (0, -0.092, -0.15), 0.052, 0.024, (1.5, 1.0)), 0.035)
                C.displace(lambda p: 0.0042 * (noise(np.stack([np.arctan2(p[:, 0], p[:, 1] + 0.02) * 15.0, p[:, 2] * 9.0, p[:, 1] * 3.0], 1), 6) - 0.4), 0.02)
                # Gesicht frei: vordere Kante läuft von der Schläfe schräg nach unten
                C.clip(lambda X, Y, Z: np.maximum(Y - np.interp(Z.ravel(), [-0.2, 0.0, 0.10, 0.17, 0.21, 0.3], [0.0, 0.030, 0.030, 0.050, 0.10, 0.12]).reshape(Z.shape), zb + 0.004 * np.sin(X * 260.0) - Z), 0.006)
                C.cut(ell((0, 0.075, 0.095), (0.058, 0.070, 0.085)), 0.008)
                C.cut(cone((0, 0.046, 0.070), (0, 0.046, -0.24), 0.058, 0.066), 0.010)      # Hals und Kinn bleiben vorn frei
                F.f = smin(F.f, C.f, 0.010)
            if st == "zopf":
                p = [(0, -0.088, 0.180), (0, -0.128, 0.176), (0, -0.142, 0.120), (0, -0.134, 0.050), (0, -0.126, -0.020)]
                F.add([cone(a, b, ra, rb) for a, b, ra, rb in zip(p[:-1], p[1:], (0.013, 0.021, 0.024, 0.019), (0.021, 0.024, 0.019, 0.007))], 0.008)
            elif st in ("dutt", "dutt_tief"):
                c = (0, -0.070, 0.232) if st == "dutt" else (0, -0.112, 0.110)
                F.add(ell(c, (0.034, 0.032, 0.030)), 0.008)
                F.displace(lambda p: 0.0016 * np.sin(np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) * 4 + 90 * np.linalg.norm(p - c, axis=1)) * (np.linalg.norm(p - c, axis=1) < 0.045), 0.01)
            elif st == "zoepfe":
                for sx in (-1, 1):
                    p = [(sx * 0.076, -0.030, 0.105), (sx * 0.092, -0.026, 0.080), (sx * 0.094, -0.020, 0.030), (sx * 0.090, -0.014, -0.030)]
                    F.add([cone(a, b, ra, rb) for a, b, ra, rb in zip(p[:-1], p[1:], (0.010, 0.016, 0.014), (0.016, 0.014, 0.007))], 0.006)
                F.displace(lambda p: 0.0028 * np.sin(p[:, 2] * 210.0) * (np.abs(p[:, 0]) > 0.082) * (p[:, 2] < 0.09), 0.01)
            if hat:
                F.clip(lambda X, Y, Z: Z - 0.172)
            V, N, T = F.mesh({"lang": 2600, "bob": 2200, "locken": 3000}.get(st, 2400), keep=lambda p: B.at(p) > -0.0022)
            nn = None
            if st == "lang":
                g, O = self.g, self.O
                nn = [(-0.15, "Chest"), ((g.zN - O[2]) / kh, "Neck"), (0.055, "Head")]
            self._put_head((V, N, T), HAIR, 0.5, nn)
            self._stubble(F, 0.008)
        if sp.get("bart"):
            G = self.face.copy()

            def beard(p):
                ax = np.abs(p[:, 0])
                m = 1 - sm(0.058, 0.070, p[:, 2] - 0.045 * sm(0.040, 0.066, ax))
                ear = np.sqrt(((ax - 0.0755) / 0.016) ** 2 + ((p[:, 1] + 0.006) / 0.024) ** 2 + ((p[:, 2] - 0.104) / 0.036) ** 2)
                m = m * sm(1.0, 1.4, ear) * (1 - 0.25 * sm(0.045, 0.066, ax)) * sm(-0.004, 0.012, p[:, 1]) * sm(-0.030, -0.012, p[:, 2] + 0.25 * (p[:, 1] - 0.06))
                lip = np.sqrt((ax / 0.027) ** 2 + ((p[:, 2] - 0.0490) / 0.0095) ** 2)
                m = m * sm(0.85, 1.25, lip)
                return -0.004 + m * (0.0080 + 0.004 * (noise(np.stack([p[:, 0] * 260, p[:, 1] * 120, p[:, 2] * 60], 1), 8) - 0.5))
            G.displace(beard, 0.02)
            V, N, T = G.mesh(900, keep=lambda p: self.face.at(p) > -0.0018)
            self._put_head((V, N, T), HAIR, 0.46)
            self._stubble(G, 0.0036)
        # Kopfbedeckungen: Abstand zum Schädel, dann Schnitt
        if st == "muetze":
            M = B.copy()
            cut = lambda y: np.interp(y, [-0.12, -0.02, 0.05, 0.10], [0.098, 0.112, 0.158, 0.168])
            M.displace(lambda p: 0.011 + 0.006 * (1 - sm(0.030, 0.036, p[:, 2] - cut(p[:, 1]))) + 0.010 * sm(0.20, 0.235, p[:, 2]) + 0.0012 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 62.0), 0.05)
            M.clip(lambda X, Y, Z: np.interp(Y.ravel(), [-0.12, -0.02, 0.05, 0.10], [0.098, 0.112, 0.158, 0.168]).reshape(Y.shape) - Z, 0.004)
            self._put_head(M.mesh(1500, keep=lambda p: B.at(p) > 0.002), ACC)
        elif st == "kappe":
            M = B.copy()
            M.displace(lambda p: 0.012 + 0.006 * sm(0.18, 0.22, p[:, 2]) + 0.0009 * np.cos(np.arctan2(p[:, 0], p[:, 1] + 0.005) * 3.0) ** 40, 0.05)
            M.clip(lambda X, Y, Z: 0.150 + 0.16 * np.clip(Y, -0.1, 0.1) - Z, 0.003)
            sh = Field((-0.085, 0.03, 0.12), (0.085, 0.18, 0.20), 0.0024)
            brim = lambda x, y, z: np.maximum((np.sqrt((x / 0.072) ** 2 + ((y - 0.075) / 0.088) ** 2) - 1.0) * 0.075, np.abs(z - 0.166 + 2.6 * x * x + 0.16 * (y - 0.08)) - 0.0028)
            brim.lo, brim.hi = np.array([-0.075, 0.03, 0.12]), np.array([0.075, 0.166, 0.19])
            sh.add(brim)
            sh.clip(lambda X, Y, Z: 0.072 - 5.0 * X * X - Y, 0.001)
            self._put_head(sh.mesh(420), ACC, 0.44)
            self._put_head(M.mesh(1100, keep=lambda p: B.at(p) > 0.002), ACC)
        elif st == "hut":
            M = Field((-0.16, -0.18, 0.12), (0.16, 0.18, 0.30), 0.0036)
            M.add(ell((0, -0.004, 0.180), (0.092, 0.112, 0.092)))
            M.displace(lambda p: -0.014 * np.exp(-(p[:, 0] / 0.020) ** 2) * sm(0.225, 0.262, p[:, 2]), 0.04)
            M.clip(lambda X, Y, Z: 0.166 - Z)
            rim = lambda x, y, z: np.maximum(np.sqrt((x / 0.134) ** 2 + ((y + 0.002) / 0.152) ** 2) * 0.14 - 0.14, np.abs(z - 0.166 - 1.6 * x * x + 0.5 * y * np.abs(y)) - 0.0026)
            rim.lo, rim.hi = np.array([-0.14, -0.16, 0.14]), np.array([0.14, 0.155, 0.21])
            M.add(rim, 0.006)
            V, N, T = M.mesh(1500)
            c = V[T].mean(1)
            self._put_head((V, N, T), ACC, 0.47)            # 0,47 kennzeichnet den Hut: das Band zeichnet der Shader
        elif st == "kopftuch":
            M = B.copy()
            M.displace(lambda p: 0.013 + 0.004 * ridge(noise(np.stack([p[:, 0] * 14, p[:, 1] * 14, p[:, 2] * 34], 1), 9)) ** 2, 0.05)
            M.add([cone((0, -0.020, 0.03), (0, -0.030, -0.055), 0.070, 0.092, (1.05, 0.9)), cone((0, 0.050, 0.000), (0, 0.040, -0.055), 0.036, 0.052)], 0.03)
            M.displace(lambda p: 0.005 * (ridge(noise(np.stack([p[:, 0] * 12, p[:, 1] * 12, p[:, 2] * 42 + 20 * np.abs(p[:, 0])], 1), 11)) ** 2 - 0.3) * (p[:, 2] < 0.03), 0.03)
            M.cut(ell((0, 0.100, 0.098), (0.051, 0.060, 0.080)), 0.006)
            M.clip(lambda X, Y, Z: -0.052 - Z)
            self._cull_skin(M)
            nn = [(-0.05, "Chest"), (-0.01, "Neck"), (0.05, "Head")]
            self._put_head(M.mesh(2400, keep=lambda p: (B.at(p) > 0.002) | (p[:, 2] < 0.0)), ACC, 0.5, nn)
        if sp.get("brille"):
            hw = lambda V: {"Head": np.ones(len(V))}
            y0 = 0.0985
            for sx in (-1, 1):
                a = np.linspace(0, 2 * math.pi, 22, endpoint=False)
                c, s = np.cos(a), np.sin(a)
                x = sx * 0.0325 + 0.0225 * np.sign(c) * np.abs(c) ** 0.75
                z = 0.1155 + 0.0165 * np.sign(s) * np.abs(s) ** 0.80
                self._put_head(wire(np.stack([x, y0 - 5.0 * (np.abs(x) - 0.01) ** 2, z], 1), 0.0013, 5, True), NEUT, 0.05)
                p = [(sx * 0.055, y0 - 0.0101, 0.121), (sx * 0.070, 0.075, 0.121), (sx * 0.0795, 0.040, 0.121), (sx * 0.0815, 0.002, 0.121), (sx * 0.080, -0.014, 0.112)]
                self._put_head(wire(p, 0.0013, 5), NEUT, 0.05)
            self._put_head(wire([(-0.0105, y0, 0.119), (0, y0 + 0.0025, 0.1205), (0.0105, y0, 0.119)], 0.0012, 5), NEUT, 0.05)

    # ---- Zubehör -------------------------------------------------------------------------------------
    def _strap(self, dist, w, e, clip=None):
        """Gurt, der dem Oberteil folgt: Haut über der Kleidung, geschnitten mit einer Scheibe |dist(p)| < w"""
        F = self.top_field.copy()
        F.f = F.f - e
        F.clip(lambda X, Y, Z: np.abs(dist(X, Y, Z)) - w, 0.002)
        if clip:
            F.clip(clip)
        U = self.top_field
        V, N, T = F.mesh(1000, keep=lambda p: U.at(p) > -0.007)
        return V, N, T

    def build_acc(self):
        g, sp, H, k = self.g, self.sp, self.H, self.k
        for a in sp.get("acc", []):
            if a == "rucksack":
                rb = g.torso_at(g.zC)[2] + self.e
                s = 0.86 if self.kid else 1.0
                c = np.array([0, -rb - 0.068 * k * s, g.zC - 0.005 * H])
                F = Field(c - np.array([0.20, 0.13, 0.27]) * k, c + np.array([0.20, 0.10, 0.27]) * k, 0.0060)
                F.add(rbox(c, np.array([0.142, 0.072, 0.205]) * k * s, 0.050 * k))
                F.add(rbox(c + np.array([0, -0.058, -0.075]) * k * s, np.array([0.110, 0.038, 0.095]) * k * s, 0.030 * k), 0.012)
                F.cut([rbox(c + np.array([0, -0.02, 0.082]) * k * s, np.array([0.150, 0.075, 0.0025]) * k * s, 0.001)], 0.004)
                F.displace(lambda p: 0.007 * k * (noise(p * 13.0, 3) - 0.5) + 0.003 * ridge(noise(p * [9, 9, 26], 4)) ** 2)
                V, N, T = F.mesh(1300)
                self.put(V, N, T, ACC, {"Chest": np.full(len(V), 0.6), "Spine2": np.full(len(V), 0.4)})
                x0 = 0.088 * k * s
                m = self._strap(lambda X, Y, Z: np.abs(X) - x0 - 0.035 * k * sm(g.zSh, g.zC, Z) * (Y > 0), 0.019 * k * s, 0.010 * k,
                                lambda X, Y, Z: np.where(Y > -0.02 * k, g.zC - 0.045 * H - Z, g.zSh - 0.02 * H - Z))
                self._dressed(*m, ACC, False, 0.40)
            elif a == "umhaengetasche":
                rx = g.torso_at(g.zHipJ + 0.02 * H)[0] + self.e
                c = np.array([rx + 0.050 * k, 0.005, g.zHipJ + 0.02 * H])
                F = Field(c - np.array([0.09, 0.19, 0.16]) * k, c + np.array([0.09, 0.19, 0.16]) * k, 0.0060)
                F.add(rbox(c, np.array([0.042, 0.145, 0.105]) * k, 0.022 * k))
                F.add(rbox(c + np.array([0.010, 0, 0.030]) * k, np.array([0.040, 0.149, 0.078]) * k, 0.018 * k), 0.003)
                F.displace(lambda p: 0.005 * k * (noise(p * 12.0, 5) - 0.5))
                V, N, T = F.mesh(900)
                self.put(V, N, T, ACC, {"Hips": np.full(len(V), 0.75), "Spine1": np.full(len(V), 0.25)})
                n = np.array([1.0, 0.0, 0.62])
                n /= np.linalg.norm(n)
                q = np.array([-g.shx * 0.42, 0, g.zSh + 0.01 * H])
                t = np.array([g.zHipJ + 0.10 * H, rx])
                d = np.array([t[1] - q[0], t[0] - q[2]])
                d /= np.linalg.norm(d)
                m = self._strap(lambda X, Y, Z: (X - q[0]) * -d[1] + (Z - q[2]) * d[0], 0.017 * k, 0.007 * k, lambda X, Y, Z: np.maximum(g.zHipJ + 0.09 * H - Z, -X - g.shx * 0.75))
                self._dressed(*m, ACC, False, 0.40)
            elif a in ("tuete", "aktentasche", "handtasche"):
                x, y = self.Wr[0] + 0.004 * k, self.Wr[1]
                zf = g.zHe + 0.030 * k                              # Griff liegt in den gekrümmten Fingern
                wh = lambda V: {"Hand_R": np.ones(len(V))}
                if a == "tuete":
                    c = np.array([x, y, zf - 0.215 * k])
                    F = Field(c - np.array([0.09, 0.17, 0.20]) * k, c + np.array([0.09, 0.17, 0.20]) * k, 0.0060)
                    F.add(rbox(c, np.array([0.048, 0.145, 0.165]) * k, 0.010 * k))
                    F.displace(lambda p: 0.008 * k * (ridge(noise(p * [11, 9, 7], 6)) - 0.55) - 0.030 * k * sm(c[2] + 0.02 * k, c[2] + 0.165 * k, p[:, 2]) * (np.abs(p[:, 0] - c[0]) > 0.02 * k), 0.05)
                    top, sp_, r = c[2] + 0.160 * k, 0.050, 0.0045
                elif a == "aktentasche":
                    c = np.array([x, y, zf - 0.185 * k])
                    F = Field(c - np.array([0.08, 0.22, 0.16]) * k, c + np.array([0.08, 0.22, 0.16]) * k, 0.0060)
                    F.add(rbox(c, np.array([0.040, 0.195, 0.135]) * k, 0.016 * k))
                    F.add(rbox(c + np.array([0.004, 0, 0.050]) * k, np.array([0.040, 0.198, 0.086]) * k, 0.012 * k), 0.002)
                    top, sp_, r = c[2] + 0.132 * k, 0.055, 0.0060
                else:
                    c = np.array([x, y, zf - 0.175 * k])
                    F = Field(c - np.array([0.09, 0.17, 0.15]) * k, c + np.array([0.09, 0.17, 0.15]) * k, 0.0060)
                    F.add(rbox(c, np.array([0.048, 0.135, 0.098]) * k, 0.030 * k))
                    F.displace(lambda p: 0.006 * k * (noise(p * 11.0, 7) - 0.5) - 0.018 * k * sm(c[2], c[2] + 0.098 * k, p[:, 2]) * sm(0.01 * k, 0.04 * k, np.abs(p[:, 0] - c[0])))
                    top, sp_, r = c[2] + 0.090 * k, 0.060, 0.0050
                V, N, T = F.mesh(900)
                self.put(V, N, T, ACC, wh(V))
                for dx in (-0.012, 0.012) if a != "aktentasche" else (0.0,):
                    t = np.linspace(0, math.pi, 11)
                    h = np.stack([np.full(11, x + dx * k), y - sp_ * k * np.cos(t), top - 0.01 * k + (zf - top + 0.01 * k) * np.sin(t) ** 0.7], 1)
                    V, N, T = wire(h, r * k, 6)
                    self.put(V, N, T, ACC, wh(V), 0.40)
            elif a == "schal":
                rn = (0.049 if self.fem else 0.057) * self.kw
                F = self.top_field.like()
                z0 = g.zN + 0.020 * H
                F.add([self._ring(rn + 0.026 * k, 0.021 * k, z0, 0.35), self._ring(rn + 0.032 * k, 0.018 * k, z0 - 0.026 * k, 0.40)], 0.010)
                S = self.top_field.copy()
                S.f = S.f - 0.013 * k
                S.clip(lambda X, Y, Z: np.maximum(np.maximum(np.abs(X - 0.040 * k - 0.05 * (g.zN - Z)) - 0.042 * k, -Y), np.maximum(g.zC - 0.05 * H - Z, Z - g.zN + 0.004 * H)), 0.010)
                F.f = smin(F.f, S.f, 0.014)
                F.displace(lambda p: 0.007 * k * (ridge(noise(np.stack([p[:, 0] * 14, p[:, 1] * 14, p[:, 2] * 48 + 6 * np.arctan2(p[:, 0], p[:, 1])], 1), 12)) ** 2 - 0.3) * sm(g.zN - 0.05 * H, g.zN, p[:, 2]))
                U = self.top_field
                V, N, T = F.mesh(2600, keep=lambda p: (U.at(p) > -0.007))      # Rand taucht in den Mantel ein, sonst franst er aus
                self.put(V, N, T, ACC, self.w_torso(V[:, 2]))

    def build(self):
        for f in (self.build_head, self.build_hair, self.build_top, self.build_bottom, self.build_shoes, self.build_hands, self.build_acc):
            f()
        return self.parts
