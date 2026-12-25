"""Werkzeuge der Pkw-Entwürfe: Fugen, Leuchten, Grill, Scheiben, Radhäuser, Räder, Spiegel, Innenraum.
Zeichnet auf die Flächen aus cars_shape.py; hi = Nahmodell, sonst vereinfachtes Fernmodell (Knoten „Far“)."""
from __future__ import annotations

import math

import numpy as np

import cars_skin as K
from cars_skin import P2, PART, LAMP, curve, offset, resample, ribbon, rounded, sm


def lerp(a, b, t):
    return a + (b - a) * t


def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis], float)


def clip_half(poly, axis, val, keep_less):
    """Polygon an einer achsparallelen Geraden abschneiden."""
    if len(poly) < 3:
        return np.zeros((0, 2))
    p = P2(poly)
    out = []
    ins = (p[:, axis] <= val) if keep_less else (p[:, axis] >= val)
    for i in range(len(p)):
        a, b, ia, ib = p[i], p[(i + 1) % len(p)], ins[i], ins[(i + 1) % len(p)]
        if ia:
            out.append(a)
        if ia != ib:
            t = (val - a[axis]) / (b[axis] - a[axis])
            out.append(a + (b - a) * t)
    return np.array(out) if len(out) > 2 else np.zeros((0, 2))


def ev(poly, t):
    p = P2(poly)
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return np.stack([np.interp(np.asarray(t) * c[-1], c, p[:, i]) for i in (0, 1)], -1)


class Builder:
    def __init__(self, sh, bag, hi=True):
        self.s, self.bag, self.hi = sh, bag, hi
        self.k = sh.Wn / 1.88
        self.late = []                     # Einbauten hinter Leuchtengläsern: (Fläche, Polygon, Tiefe, Teile)

    # ---- Grundwerkzeuge ----------------------------------------------------------------------------
    def region(self, where, pts, mat, depth=0.0, wall=None, r=0.0, ring=0.0, half=True):
        """Geschlossene Fläche; r = Eckenrundung. Flächen über die Fahrzeugmitte hinweg werden halbiert."""
        nm, p = self.s.uv(where, pts)
        sh = self.s.sheets[nm]
        if r:
            p = rounded(p, r, 5 if self.hi else 2)
        if half:
            if nm == "wall":
                p = clip_half(clip_half(p, 0, 0.0, False), 0, self.s.A, True)
            else:
                p = clip_half(p, 0, 0.0, False) if nm in ("deck_f", "deck_r", "cab") else p
        if len(p) < 3:
            return None
        if not self.hi:
            depth = max(min(depth, 0.02), 0.0)
        g = sh.add(p, mat, depth, wall)
        # Hilfslinie dicht außen: begrenzt die gekippten Normalen der Kantenrundung auf wenige Millimeter
        if self.hi and (ring or abs(depth) > 0.0015):
            self._ring(sh, nm, p, ring or 0.003)
        return g

    def _ring(self, sh, nm, p, w):
        q = offset(p, w)
        if nm == "wall":
            q = clip_half(clip_half(q, 0, 0.0, False), 0, self.s.A, True)
        elif nm in ("deck_f", "deck_r", "cab"):
            q = clip_half(q, 0, 0.0, False)
        sh.line(np.vstack([q, q[:1]]))

    def gap(self, where, pts, w=0.0045, smooth=True, closed=False, depth=0.009, wall="CarPaint"):
        """Fuge zwischen zwei Blechen: schmaler, tiefer Spalt mit gerundeten Kanten."""
        nm, p = self.s.uv(where, pts)
        sh = self.s.sheets[nm]
        if smooth and len(p) > 2 and not closed:
            p = curve(p, max(24, int(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)) / 0.03)))
        if not self.hi:
            if closed:
                return
            sh.add(ribbon(resample(p, 0.16), 0.006), "PlasticBlack", 0.0)
            return
        if closed:
            o, i = ribbon(p, w, True)
            sh.add(o, "PlasticBlack", depth, wall, holes=[i])
            for q in (offset(p, w / 2 + 0.0028), offset(p, -w / 2 - 0.0028)):
                sh.line(np.vstack([q, q[:1]]))
            return
        p = resample(p, 0.042)
        sh.add(ribbon(p, w), "PlasticBlack", depth, wall)
        q = ribbon(p, w + 0.0056)
        n = len(p)
        sh.line(q[:n])
        sh.line(q[n:])

    def crease_lines(self):
        """Lichtkanten als Zwangskanten ins Netz, damit der Knick genau auf Dreieckskanten liegt"""
        s = self.s
        for c in (s.crease or ()):
            d = s.crease_d(c) if self.hi else np.linspace(c["d0"], c["d1"], 16)
            s.sheets["wall"].line(np.stack([s.a_of_d(d), c["f"](d)], 1), True)
        if s.dome:
            d = np.linspace(0.16, s.d_cowl - 0.10, 30 if self.hi else 8)
            s.sheets["deck_f"].line(np.stack([s.xdome(d), d], 1), True)

    # ---- Leuchten ----------------------------------------------------------------------------------
    @staticmethod
    def sub(top, bot, s0, s1, v0, v1, n=8):
        t = np.linspace(s0, s1, n + 1)
        a, b = ev(top, t), ev(bot, t)
        return np.vstack([a + (b - a) * v0, (a + (b - a) * v1)[::-1]])

    def lamp(self, where, top, bot, parts, lens="LensClear", housing="LampBlack", depth=0.050, r=0.012, gap=True):
        """Leuchte: vertieftes Gehäuse, darin Module, darüber Streuglas. parts:
        ("bar", Material, s0, s1, v0, v1, Tiefe)   Lichtleiter/Leuchtfeld
        ("proj", s, v, radius)                     Projektionsmodul mit Linse und Blende
        ("bowl", s0, s1, v0, v1)                   Reflektorschale mit Leuchtmittel"""
        top, bot = curve(top, 28), curve(bot, 28)
        poly = np.vstack([top, bot[::-1]])
        nm, p = self.s.uv(where, poly)
        sh = self.s.sheets[nm]
        p = rounded(p, r, 4) if self.hi else resample(rounded(p, r, 1), 0.10, True)
        if not self.hi:
            # Fernmodell: Leuchtfelder flach auf dunklem Grund, das Glas entfällt
            sh.add(p, "LampBlack" if lens == "LensClear" else "ReflexRed", 0.0)
            for q in parts:
                if q[0] == "bar":
                    sh.add(self.s.uv(where, self.sub(top, bot, *q[2:6], n=3))[1], q[1], 0.0)
                elif q[0] == "proj":
                    w = q[3] / max(np.linalg.norm(top[-1] - top[0]), 0.05)
                    sh.add(self.s.uv(where, self.sub(top, bot, q[1] - w, q[1] + w, 0.2, 0.8, n=1))[1], "HeadlightEmit", 0.0)
                elif q[0] == "bowl":
                    sh.add(self.s.uv(where, self.sub(top, bot, *q[1:5], n=1))[1], "HeadlightEmit", 0.0)
            return
        if gap:
            o = offset(p, 0.0035)
            sh.add(o, "PlasticBlack", 0.007, "CarPaint")
            q = offset(p, 0.0065)
            sh.line(np.vstack([q, q[:1]]))
        sh.add(p, None, depth, "LampBlack")
        self.late.append((where, sh, p, top, bot, parts, lens, housing, depth))

    def _lamp_inserts(self):
        s = self.s
        for where, sh, p, top, bot, parts, lens, housing, depth in self.late:
            # Streuglas
            g = K.Sheet("lens", sh.func, sh.refn, p, lens, du=0.045, dv=0.025)
            K.emit_sheet(self.bag, g, 0.02, base_depth=0.0008)
            # Gehäuseboden mit Leuchtfeldern
            h = K.Sheet("house", sh.func, sh.refn, p, housing, du=0.05, dv=0.03)
            for q in parts:
                if q[0] == "bar":
                    poly = s.uv(where, self.sub(top, bot, *q[2:6]))[1]
                    poly = rounded(poly, min(0.006, 0.4 * self._thin(poly)), 3)
                    poly = self._inner(poly, p)
                    if len(poly) > 2:
                        h.add(poly, q[1], q[6] if len(q) > 6 else 0.012, q[1] if q[1] != "Reflector" else "Reflector")
                elif q[0] == "field":
                    poly = self._inner(s.uv(where, self.sub(top, bot, *q[2:6]))[1], p)
                    h.add(poly, q[1], q[6] if len(q) > 6 else 0.03, q[1])
            K.emit_sheet(self.bag, h, 0.02, base_depth=depth)
            for q in parts:
                if q[0] in ("proj", "bowl"):
                    self._module(where, top, bot, q, depth)

    @staticmethod
    def _thin(poly):
        return abs(K.area(P2(poly))) / max(0.5 * np.sum(np.linalg.norm(np.diff(P2(poly), axis=0), axis=1)), 1e-6)

    def _inner(self, poly, p):
        """Teil des Leuchtfelds, der innerhalb des Glases liegt (Ränder werden hereingezogen)"""
        q = P2(poly)
        lim = offset(p, -0.003)
        ok = K.inside(lim, q)
        if ok.all():
            return q
        c = q[ok].mean(0) if ok.any() else q.mean(0)
        out = []
        for a, o in zip(q, ok):
            if not o:
                for t in np.linspace(0.04, 1.0, 40):
                    b = a + (c - a) * t
                    if K.inside(lim, b[None])[0]:
                        a = b
                        break
            out.append(a)
        return np.array(out)

    def _module(self, where, top, bot, q, depth):
        s0 = q[1] if q[0] == "proj" else 0.5 * (q[1] + q[2])
        v0 = q[2] if q[0] == "proj" else 0.5 * (q[3] + q[4])
        a, b = ev(top, s0), ev(bot, s0)
        c = a + (b - a) * v0
        p, n = self.s.at(where, c[0], c[1])
        # Module strahlen geradeaus, nicht entlang der schrägen Außenhaut
        f = np.array([0, 1.0, 0]) if where == "front" else np.array([0, -1.0, 0])
        ax = f * 0.8 + n * 0.2
        ax /= np.linalg.norm(ax)
        r = q[3] if q[0] == "proj" else 0.42 * np.linalg.norm(b - a) * (q[4] - q[3])
        o = p - n * (depth * 0.5)
        rx = np.cross([0, 0, 1.0], ax)
        rx /= np.linalg.norm(rx)
        up = np.cross(ax, rx)
        ph = np.linspace(0, 2 * math.pi, 25)[:-1]

        def lathe(prof, mat):
            G = [[o + ax * h + (rx * math.cos(t) + up * math.sin(t)) * rr for t in ph] for rr, h in prof]
            nd, mt, kd = K.resolve(mat)
            self.bag.grid(nd, mt, G, kd, closed_v=True, out=o - ax * 0.10)      # Vorderseite zum Betrachter

        if q[0] == "proj":
            lathe([(r * 1.30, -0.030), (r * 1.30, 0.004), (r * 1.24, 0.009), (r * 1.12, 0.006), (r * 1.02, -0.004)], "Satin")
            lathe([(r * 1.02, -0.004), (r * 1.0, 0.0), (r * 0.80, 0.008), (r * 0.45, 0.0135), (r * 0.001, 0.0155)], "HeadlightEmit")
        else:
            lathe([(r * 1.0, 0.016), (r * 0.92, -0.002), (r * 0.70, -0.016), (r * 0.40, -0.024), (r * 0.18, -0.026)], "Reflector")
            lathe([(r * 0.18, -0.026), (r * 0.17, -0.012), (r * 0.10, -0.006), (0.0005, -0.005)], "HeadlightEmit")

    # ---- Grill und Lufteinlässe --------------------------------------------------------------------
    def grille(self, top, bot, bars=0, vbars=0, bar="BlackGloss", frame=None, depth=0.042, r=0.02, w=0.012, fw=0.012,
               where="front", mesh=False, bar_depth=0.010):
        top, bot = P2(top), P2(bot)
        poly = np.vstack([top, bot[::-1]])
        nm, p = self.s.uv(where, poly)
        p = rounded(p, r, 5 if self.hi else 2)
        sh = self.s.sheets[nm]
        cl = lambda q: clip_half(clip_half(q, 0, 0.0, False), 0, self.s.A, True)
        if frame:
            sh.add(cl(offset(p, fw)), frame, -0.004 if self.hi else 0.0, frame)
        # Rückwand tief und schwarz: durch einen echten Grill sieht man nur ins Dunkle
        sh.add(cl(p), "LampBlack", max(depth, 0.070) if self.hi else 0.015, "LampBlack")
        if self.hi:
            self._ring(sh, nm, p, (fw if frame else 0.0) + 0.003)
        n = 12 if self.hi else 3
        inner = offset(p, -0.004)
        if self.hi:
            for k in range(1, bars + 1):
                self._slat(where, top, bot, k / (bars + 1), True, w, bar, depth)
            for k in range(1, vbars + 1):
                self._slat(where, top, bot, k / (vbars + 1), False, w, bar, depth)
            return
        for k in range(1, bars + 1):
            v = k / (bars + 1)
            hh = w / max(np.linalg.norm(ev(top, 0.5) - ev(bot, 0.5)), 0.03)
            q = self.s.uv(where, self.sub(top, bot, 0.015, 0.985, v - hh / 2, v + hh / 2, n))[1]
            q = cl(self._inner(resample(q, 0.05, True), inner)) if self.hi else cl(q)
            if len(q) > 2:
                sh.add(q, bar, bar_depth if self.hi else 0.0, bar)
        for k in range(1, vbars + 1):
            t = k / (vbars + 1)
            a, b = ev(top, t), ev(bot, t)
            q = np.array([[a[0] - w / 2, a[1] - 0.008], [a[0] + w / 2, a[1] - 0.008], [b[0] + w / 2, b[1] + 0.008], [b[0] - w / 2, b[1] + 0.008]])
            q = cl(self._inner(self.s.uv(where, q)[1], inner))
            if len(q) > 2:
                sh.add(q, bar, bar_depth if self.hi else 0.0, bar)

    def _slat(self, where, top, bot, v, across, w, mat, depth):
        """Grillstab als gewölbtes Profil in der Öffnung: fängt Licht wie eine echte Lamelle, statt flach darin zu liegen"""
        n = 12 if across else 6
        P, D, U = [], [], []
        for i in range(n + 1):
            t = i / n
            a, b = (ev(top, 0.008 + 0.984 * t), ev(bot, 0.008 + 0.984 * t)) if across else (ev(top, v), ev(bot, v))
            c = a + (b - a) * (v if across else 0.02 + 0.96 * t)
            if where in ("front", "rear") and c[0] < 0.0:
                continue
            P.append(c)
        # Stäbe über die Mitte hinweg enden genau in der Mitte, die andere Hälfte kommt aus der Spiegelung
        if across and where in ("front", "rear") and min(top[:, 0].min(), bot[:, 0].min()) < 0 and P:
            P.insert(0, np.array([0.0, P[0][1]]))
        if len(P) < 2:
            return
        fr = [self.s.at(where, max(float(c[0]), 1e-4), float(c[1])) for c in P]
        C = np.array([p - m * min(0.35 * depth, 0.013) for p, m in fr])
        t = np.gradient(C, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        G = []
        for c, tt, (p, m) in zip(C, t, fr):
            s = np.cross(tt, m)
            s /= max(np.linalg.norm(s), 1e-9)
            f = np.cross(s, tt)
            f *= np.sign(f @ m) or 1.0
            G.append([c + s * (w * 0.5 * math.cos(q) * (1.0 - 0.25 * max(-math.sin(q), 0.0))) + f * (0.0065 * math.sin(q) if math.sin(q) > 0 else 0.017 * math.sin(q))
                      for q in 2 * math.pi * np.arange(8) / 8])
        nd, mt, kd = K.resolve(mat)
        self._tube(nd, mt, kd, G, cap=False)

    def trim(self, where, pts, w, mat="Chrome", depth=-0.003, closed=False, smooth=True):
        """Zierleiste entlang eines Linienzugs"""
        nm, p = self.s.uv(where, pts)
        if smooth and not closed and len(p) > 2:
            p = curve(p, 30)
        p = resample(p, 0.04 if self.hi else 0.15)
        q = ribbon(p, w)
        if nm == "wall":
            q = clip_half(clip_half(q, 0, 0.0, False), 0, self.s.A, True)
        elif nm != "side":
            q = clip_half(q, 0, 0.0, False)
        if len(q) > 2:
            self.s.sheets[nm].add(q, mat, depth if self.hi else 0.0, mat)
            if self.hi:                                          # sonst läuft die Verdeckung der Kante weit ins Blech aus
                self._ring(self.s.sheets[nm], nm, q, 0.004)

    # ---- Scheiben ----------------------------------------------------------------------------------
    def glass(self):
        s, hi = self.s, self.hi
        sh = s.sheets["side"]
        zt = lambda q: np.interp(q, s.cq, s.cze)
        zb = lambda q: np.interp(q, s.cq, s.czb)
        q0, q1 = s.sw[0][0], s.sw[-1][1]
        tilt = getattr(s, "dlo_tilt", 0.06)
        n = 40 if hi else 12
        q = np.linspace(q0, q1 - tilt, n)
        up = np.stack([q, np.maximum(zt(q) - 0.040, zb(q) + 0.030)], 1)
        qb = np.linspace(q0 - 0.03, q1 + 0.4 * tilt, n)
        lo = np.stack([qb, zb(qb) + 0.018], 1)
        dlo = np.vstack([lo, up[::-1]])
        rs = np.zeros(len(dlo))
        rs[0], rs[n - 1], rs[n], rs[-1] = 0.006, 0.030, 0.045, 0.004
        dlo = rounded(dlo, rs, 5 if hi else 2)
        trim = "Chrome" if s.chrome_trim else "BlackGloss"
        if s.roof_black:
            sh.mat = "BlackGloss"
            sh.add(np.array([[s.d_cowl - 0.1, 0.2], [s.d_bl + 0.1, 0.2], *np.stack([qq := np.linspace(s.d_bl + 0.1, s.d_cowl - 0.1, 30), zb(qq) + 0.010], 1)]), "CarPaint", 0.0)
        sh.add(offset(dlo, 0.011), trim, -0.0025 if hi else 0.0, trim)
        if s.chrome_trim:                                       # oben schwarz, nur die Brüstungsleiste glänzt
            top = offset(dlo, 0.0115)
            sh.add(clip_poly_above(top, lambda x: zb(np.clip(x, s.d_cowl, s.d_bl)) + 0.024), "BlackGloss", -0.0024 if hi else 0.0, "BlackGloss")
        sh.add(dlo, "BlackGloss", 0.0025, "PlasticBlack")
        for i, (a, b) in enumerate(s.sw):
            pane = dlo
            pane = offset(pane, -0.0065)
            if i > 0:
                pane = clip_half(pane, 0, a, False)
            if i < len(s.sw) - 1:
                pane = clip_half(pane, 0, b, True)
            if len(pane) < 3:
                continue
            pane = K.ccw(pane)
            if hi:
                sh.add(offset(pane, 0.004), "PlasticBlack", 0.005, "PlasticBlack")
            sh.add(pane, "Window" if i == 0 else getattr(s, "rear_tint", "Window"), 0.004 if hi else 0.0, "PlasticBlack")
        if hi:
            # Fuge zwischen den Türen in der B-Säule und Türrahmenfuge unter dem Dachholm
            for i in range(len(s.sw) - 1):
                if i > 0 and len(s.sw) > 2:
                    continue
                m = 0.5 * (s.sw[i][1] + s.sw[i + 1][0])
                sh.add(ribbon(np.array([[m, zb(m) - 0.02], [m, zt(m) - 0.012]]), 0.005), "PlasticBlack", 0.010, "BlackGloss")
            qq = np.linspace(s.d_cowl + 0.22, min(s.sw[-1][1] + 0.02, s.d_bl - 0.1), 50)
            zz = zt(qq) - 0.013
            ok = zz - zb(qq) > 0.06
            pts = np.stack([qq[ok], zz[ok]], 1)
            sh.add(ribbon(pts, 0.0035), "PlasticBlack", 0.006, "CarPaint")
        # Frontscheibe
        cab = s.sheets["cab"]
        if s.roof_black:
            cab.mat = "BlackGloss"
        xe = lambda l: np.interp(l, s.cl, s.cxe)

        # Scheibenränder auf denselben Stützstellen wie die Punktreihen am Dachholm, sonst wird die schmale Säule zackig
        la = s.l_of_q(s.qa)

        def along(l0, l1, r):
            q = la[(la > l0 + 1.3 * r) & (la < l1 - 1.3 * r)]
            return np.concatenate([[l0], q, [l1]])

        def screen(l0, l1, side, kind, fr, frb, frt, r, v=None):
            l = along(l0, l1, r) if hi else np.linspace(l0, l1, 8)
            o = np.vstack([np.stack([xe(l) - side, l], 1), [[0, l1], [0, l0]]])
            nn = len(l)
            rs = np.zeros(len(o))
            rs[0], rs[nn - 1] = r, r
            o = rounded(o, rs, 6 if hi else 2)
            if hi:
                g = offset(o, 0.004)
                g = clip_half(g, 0, 0.0, False)
                cab.add(g, "PlasticBlack", 0.005, "CarPaint")
                # Stützlinien beiderseits der Fuge: Sonst laufen die gekippten Kantennormalen über den ganzen Schwarzrand
                # und in die Dachkante, die Spiegelung zeichnet dort eine Zickzacklinie
                wide = o.copy()
                wide[wide[:, 0] < 1e-6, 0] = -0.1
                for w in (-0.0036, 0.0076):
                    q = clip_half(offset(wide, w), 0, 0.0, False)
                    cab.line(np.vstack([q, q[:1]]))
            cab.add(clip_half(o, 0, 0.0, False), "BlackGloss", 0.0015 if hi else 0.0, "PlasticBlack")
            l = along(l0 + frb, l1 - frt, r) if hi else np.linspace(l0 + frb, l1 - frt, 6)
            i = np.vstack([np.stack([xe(l) - side - fr, l], 1), [[0, l1 - frt], [0, l0 + frb]]])
            rs = np.zeros(len(i))
            rs[0], rs[len(l) - 1] = r * 0.8, r * 0.8
            i = rounded(i, rs, 6 if hi else 2)
            cab.add(clip_half(i, 0, 0.0, False), kind, 0.0015 if hi else 0.0, "BlackGloss", v=v)

        lh, lr = float(s.l_of_q(s.d_head)), float(s.l_of_q(s.d_rend))
        # Blendstreifen: car_glass.gdshader liest den Abstand zur Oberkante der Frontscheibe aus UV.y (1 = Kante, je m um 1 weniger)
        screen(0.012, lh - 0.02, 0.030, "Window", 0.022, 0.050, 0.035, 0.05, lambda q: np.clip(1.0 - (lh - 0.055 - q[:, 1]), 0.0, 1.0))
        if hi:                                                   # Sensorfeld hinter dem Innenspiegel
            cab.add([[0, lh - 0.05], [0.075, lh - 0.05], [0.055, lh - 0.17], [0, lh - 0.17]], "BlackGloss", 0.0015, "BlackGloss")
        if s.rear_glass:
            screen(lr + getattr(s, "rg_top", 0.05), s.CL - 0.020, getattr(s, "rg_side", 0.035), getattr(s, "rear_tint", "Window") if not hi else "WindowRear", 0.020, 0.03, 0.03, 0.06)
        # Dachleisten in den Blechfalzen
        if not s.cargo and hi:
            l = along(lh + 0.03, lr - 0.02, 0.01)
            cab.add(ribbon(np.stack([xe(l) - 0.062, l], 1), 0.013), "PlasticBlack", 0.003, "CarPaint" if not s.roof_black else "BlackGloss")
            for w in (-0.0101, 0.0101):                       # Stützlinien wie am Scheibenrand
                cab.line(np.stack([xe(l) - 0.062 + w, l], 1))
        if s.pano:
            a, b = float(s.l_of_q(s.pano[0])), float(s.l_of_q(s.pano[1]))
            x = float(xe(0.5 * (a + b))) - 0.115
            p = rounded([[0, a], [x, a], [x, b], [0, b]], [0, 0.05, 0.05, 0], 6)
            if hi:
                cab.add(clip_half(offset(p, 0.004), 0, 0.0, False), "PlasticBlack", 0.005, "CarPaint")
                wide = p.copy()
                wide[wide[:, 0] < 1e-6, 0] = -0.1
                for w in (-0.0036, 0.0076):
                    q = clip_half(offset(wide, w), 0, 0.0, False)
                    cab.line(np.vstack([q, q[:1]]))
            cab.add(clip_half(p, 0, 0.0, False), "BlackGloss", 0.001 if hi else 0.0, "PlasticBlack")
        # Wasserkasten zwischen Haube und Scheibe
        x = np.linspace(0, 1, 20)
        back = np.stack([x * (s.xc0 - 0.02), s.d_cowl - s.ws_bow * (1 - x ** 2.2) + 0.02], 1)
        fr = np.stack([x * (s.xc0 - 0.045), s.d_cowl - s.ws_bow * (1 - x ** 2.2) - 0.075], 1)
        s.sheets["deck_f"].add(np.vstack([fr, back[::-1]]), "PlasticBlack", 0.026 if hi else 0.0, "CarPaint")
        if hi:
            s.sheets["deck_f"].line(fr - [0.0, 0.0036])           # hält die gekippten Normalen an der Haubenkante

    def hood(self, e=0.045, d_front=None):
        """Haubenfuge: folgt der Haubenkante im Abstand e um den Bug"""
        s = self.s
        m = s._seam[: len(s._seam) // 2]
        m = m[m[:, 1] < s.d_cowl - 0.02]
        t = np.gradient(m, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        q = m + np.stack([-t[:, 1], t[:, 0]], 1) * e
        q[0, 0] = 0.0
        q = q[(q[:, 0] >= 0)]
        q = np.vstack([[0.0, q[0, 1]], q[2:], [q[-1, 0] - 0.012, s.d_cowl - 0.03]])
        self.gap("top", q, smooth=False)

    # ---- Türen -------------------------------------------------------------------------------------
    def doors(self, handle="CarPaint", flush=False):
        s = self.s
        zs = float(s.f_low(s.L * 0.45)) + 0.075
        d1 = max(s.axles[0] + s.Ra + 0.06, s.d_cowl - 0.16)
        zb = lambda d: float(s.zb(s.a_of_d(d))) - 0.001
        dB = (s.sw[0][1] + s.sw[1][0]) / 2 if len(s.sw) > 1 else s.sw[0][1] + 0.04
        dc, R = s.axles[1], s.Ra + 0.050
        # Vordertür vorn: leicht geschwungen
        self.gap("side", [(d1 + 0.030, zb(d1)), (d1 + 0.004, zb(d1) - 0.12), (d1, lerp(zb(d1), zs, 0.55)), (d1 + 0.02, zs + 0.05), (d1 + 0.05, zs)])
        self.gap("side", [(dB, zb(dB)), (dB - 0.004, lerp(zb(dB), zs, 0.5)), (dB - 0.012, zs)])
        d_end = s.door_end
        z0 = zb(d_end)
        ph1 = math.acos(np.clip((dc - d_end) / R, -1, 1)) if d_end > dc - R else None
        pts = [(d_end + 0.01, z0)]
        if ph1 is not None:
            ph0 = math.asin(np.clip((zs - s.zca) / R, -1, 1))
            for ph in np.linspace(ph1, ph0, 10):
                q = (dc - R * math.cos(ph), s.zca + R * math.sin(ph))
                if q[1] < z0 - 0.05:
                    pts.append(q)
        else:
            pts += [(d_end, lerp(z0, zs, 0.5)), (d_end - 0.01, zs)]
        self.gap("side", pts)
        self.gap("side", [(d1 + 0.05, zs), (pts[-1][0], zs)], smooth=False)
        if self.hi:
            f = getattr(s, "handle_z", 0.115)
            for d, fr in ((dB - 0.135, 0), (min(d_end, dc - R * 0.25) - 0.165, 1)):
                self.handle(d, float(s.zb(s.a_of_d(d))) - f, handle, flush)
        else:
            f = getattr(s, "handle_z", 0.115)
            for d in (dB - 0.135, min(d_end, dc - R * 0.25) - 0.165):
                z = float(s.zb(s.a_of_d(d))) - f
                self.region("side", [(d - 0.09, z + 0.011), (d + 0.09, z + 0.011), (d + 0.09, z - 0.011), (d - 0.09, z - 0.011)], handle if handle != "CarPaint" else "PlasticBlack")

    def handle(self, d, z, mat, flush=False):
        s, bag = self.s, self.bag
        if flush:
            nm, p = s.uv("side", rounded([(d - 0.10, z + 0.014), (d + 0.10, z + 0.014), (d + 0.10, z - 0.014), (d - 0.10, z - 0.014)], 0.013, 5))
            self.gap("side", rounded([(d - 0.10, z + 0.014), (d + 0.10, z + 0.014), (d + 0.10, z - 0.014), (d - 0.10, z - 0.014)], 0.013, 5), 0.003, closed=True, depth=0.006)
            return
        # Griffmulde
        t = np.linspace(0, 2 * math.pi, 29)[:-1]
        mu = np.stack([d - 0.005 + 0.062 * np.cos(t), z + 0.030 * np.sin(t)], 1)
        mu = s.uv("side", mu)[1]
        s.sheets["wall"].add(mu, "CarPaint", 0.012, "CarPaint")
        self._ring(s.sheets["wall"], "wall", mu, 0.004)
        self._ring(s.sheets["wall"], "wall", mu, -0.005)
        # Bügel
        n, m = 14, 10
        G = []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            p, nn = s.at("side", d + u * 0.098, z + 0.004 * (1 - u * u))
            up = np.array([0, 0, 1.0]) - nn * nn[2]
            up /= np.linalg.norm(up)
            lift = 0.026 * (1 - abs(u) ** 5) + 0.001
            hh = 0.0125 * (1 - 0.45 * abs(u) ** 3)
            th = 0.0075 * (1 - 0.3 * abs(u) ** 4)
            if abs(u) > 0.999:
                hh *= 0.35
                lift = 0.0
            ring = []
            for j in range(m):
                a = 2 * math.pi * j / m
                ca, sa = math.cos(a), math.sin(a)
                ring.append(p + nn * (lift + th * np.sign(ca) * abs(ca) ** 0.7) + up * hh * np.sign(sa) * abs(sa) ** 0.7)
            G.append(ring)
        G = np.array(G)
        nd, mt, kd = K.resolve(mat)
        for i in range(1):
            c = G.mean((0, 1))
        self._tube(nd, mt, kd, G)

    def _tube(self, nd, mt, kd, G, mirror=True, cap=True, uv=None):
        """Rohr aus Ringen; Normalen zeigen von der Ringmitte weg. uv = Lage im Bauteil je Punkt (Ring, Punkt, 2) in 0..1."""
        G = np.asarray(G, float)
        A = []
        c = G.mean(1, keepdims=True)
        N = np.zeros_like(G)
        gg = np.concatenate([G, G[:, :1]], 1)
        dv = np.empty_like(G)
        dv[:, 1:-1] = gg[:, 2:-1] - gg[:, :-3]
        dv[:, 0] = G[:, 1] - G[:, -1]
        dv[:, -1] = G[:, 0] - G[:, -2]
        du = np.gradient(G, axis=0) if len(G) > 1 else np.zeros_like(G)
        N = np.cross(du, dv)
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
        s = np.sign(np.sum(N * (G - c)))
        N *= s if s else 1
        T, M = [], []
        m = G.shape[1]
        for i in range(len(G) - 1):
            for j in range(m):
                k = (j + 1) % m
                T += [(G[i, j], G[i + 1, j], G[i + 1, k]), (G[i, j], G[i + 1, k], G[i, k])]
                M += [(N[i, j], N[i + 1, j], N[i + 1, k]), (N[i, j], N[i + 1, k], N[i, k])]
                if uv is not None:
                    A += [(uv[i, j], uv[i + 1, j], uv[i + 1, k]), (uv[i, j], uv[i + 1, k], uv[i, k])]
        if cap:
            for i, sg in ((0, -1), (len(G) - 1, 1)):
                ax = (c[1, 0] - c[0, 0]) if i == 0 else (c[-1, 0] - c[-2, 0])
                nn = sg * ax / max(np.linalg.norm(ax), 1e-9)
                for j in range(1, m - 1):
                    T.append((G[i, 0], G[i, j], G[i, j + 1]))
                    M.append((nn, nn, nn))
                    if uv is not None:
                        A.append((uv[i, 0], uv[i, j], uv[i, j + 1]))
        # Umlaufsinn aus der Lage zur Rohrmitte bestimmen und Eckennormalen, die von der Fläche wegzeigen, zu ihr ziehen:
        # an scharfen Kanten kippte sonst je Viereck ein Dreieck weg (Wischerblatt aus Fahrersicht als Sägezahn)
        T, M = np.array(T), np.array(M)
        seg = np.repeat(np.arange(len(G) - 1), 2 * m)
        k = len(seg)
        f = np.cross(T[:k, 1] - T[:k, 0], T[:k, 2] - T[:k, 0])
        f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
        f *= np.where(np.sum(f * (T[:k].mean(1) - 0.5 * (c[seg, 0] + c[seg + 1, 0])), axis=1, keepdims=True) < 0, -1.0, 1.0)
        d = np.sum(M[:k] * f[:, None], axis=2, keepdims=True)
        q = M[:k] + f[:, None] * np.maximum(0.25 - d, 0.0)
        M[:k] = q / np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-12)
        v = 0.0
        if uv is not None:
            A = np.clip(np.array(A), 0.0, 1.0)
            kd, v = kd + 0.02 + 0.45 * A[..., 0], np.floor(uv[0, 0, 2]) + 0.02 + 0.96 * A[..., 1]
        self.bag.add(nd, mt, T, M, kd, v, mirror, "bl")

    def rbox(self, mat, c, size, R=None, r=0.35, n=(6, 12), mirror=False, taper=(1, 1), bend=0.0, node=None, face=None, ends=None, crown=0.0):
        """Weicher Quader (Superellipsoid-Schnitte): c Mitte, size Kantenlängen, taper oben (x, y).
        face = (Achse quer, Achse hoch, Bauart): Lage im Bauteil für die Zeichnung im Shader mitgeben.
        ends: Ohne Angabe verteilt sich die Rundung der beiden Enden über die ganze Höhe, mit wenigen Schnitten laufen schlanke
        Teile dadurch spitz zu. True rundet nur die Kanten, der Körper dazwischen behält seine Breite und die Stirnflächen
        bleiben eben. (Länge in m, Anteil) verjüngt die Enden auf dieser Länge um den Anteil der Breite.
        crown: Wölbung der oberen Stirnfläche in m, nur zusammen mit ends."""
        sx, sy, sz = [q / 2 for q in size]
        nz, m = n
        ex = 2.0 / r if r < 1 else 2.0
        G = []
        cuts = []                                                # je Schnitt: Höhe −1..1, Anteil der Breite in x und y
        if ends is None:
            for i in range(nz + 1):
                u = -1 + 2 * i / nz
                u = math.copysign(abs(u) ** 0.75, u)
                k = max(max(1 - abs(u) ** ex, 0.0) ** (1 / ex), 0.02)
                cuts.append((u, k, k))
        else:
            if ends is True:
                h = min(r * math.sqrt(sx * sy), 0.62 * sz, 0.055)
                wx, wy = min(r, 1.3 * h / sx), min(r, 1.3 * h / sy)
            else:
                h, wx = min(ends[0], 0.98 * sz), ends[1]
                wy = wx
            arc = [(1 - h * (1 - math.cos(t)) / sz, 1 - wx * (1 - math.sin(t)), 1 - wy * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, max(1, nz // 2) + 1)]
            cuts = [(-u, kx, ky) for u, kx, ky in arc] + arc[::-1]
            if crown > 0:
                cuts += [(1 + crown / sz * (1 - q * q), arc[0][1] * q, arc[0][2] * q) for q in (0.65, 0.25)]
        for u, kx, ky in cuts:
            tx, ty = lerp(1, taper[0], (u + 1) / 2), lerp(1, taper[1], (u + 1) / 2)
            ring = []
            for j in range(m):
                a = 2 * math.pi * (j + 0.5) / m
                ca, sa = math.cos(a), math.sin(a)
                ring.append((sx * kx * tx * math.copysign(abs(ca) ** (2 / ex), ca), sy * ky * ty * math.copysign(abs(sa) ** (2 / ex), sa) + bend * (1 - u * u), sz * u))
            G.append(ring)
        G = np.array(G)
        uv = None
        if face is not None:
            uv = np.stack([G[..., face[0]] / size[face[0]] + 0.5, G[..., face[1]] / size[face[1]] + 0.5, np.full(G.shape[:2], float(face[2]))], -1)
        if R is not None:
            G = G @ np.asarray(R).T
        G = G + np.asarray(c)
        nd, mt, kd = K.resolve(mat)
        self._tube(node or nd, mt, kd, G, mirror, uv=uv)

    # ---- Radhäuser, Unterboden ---------------------------------------------------------------------
    def wells(self):
        s, bag, hi = self.s, self.bag, self.hi
        node = "Body"
        n = 36 if hi else 12
        for dc in s.axles:
            lo = float(s.f_low(dc))
            ph0 = math.asin(np.clip((lo - s.zca) / s.Ra, -1, 1))
            ph = np.linspace(ph0, math.pi - ph0, n)
            d, z = dc - s.Ra * np.cos(ph), s.zca + s.Ra * np.sin(ph)
            W = s.wall(np.stack([s.a_of_d(d), z], 1))
            edge = np.stack([W[:, 0], d, z], 1)
            # umgelegte Blechkante, dann Radhausschale
            fl = edge + np.stack([np.full(n, -0.022), np.zeros(n), np.zeros(n)], 1)
            rad = np.stack([np.zeros(n), -np.cos(ph), np.sin(ph)], 1)
            G1 = [edge, fl]
            nd = "PlasticBlack" if s.clad > 0 else "CarPaint"
            _, mt, kd = K.resolve(nd)
            N = -rad
            self._strip(node, mt, kd, G1, N)
            sh = [fl, fl + rad * 0.018 + [-0.004, 0, 0], np.stack([np.full(n, s.x_well), d, z], 1) + rad * 0.022]
            self._strip(node, "CarDetail", PART["Liner"], sh[:2], np.tile([-1.0, 0, 0], (n, 1)))
            self._strip(node, "CarDetail", PART["Liner"], sh[1:], N)
            c = np.array([s.x_well, dc, s.zca - 0.05])
            T = np.array([(sh[2][i], sh[2][i + 1], c) for i in range(n - 1)])
            bag.add(node, "CarDetail", T, np.tile([1.0, 0, 0], T.shape[:2] + (1,)), PART["Liner"])
        # Schwellerunterseite und Boden
        aa = np.linspace(0, s.A, 150 if hi else 50)
        d = s.d_of_a(aa)
        W = s.wall(np.stack([aa, s.zl(aa)], 1))
        x, _dd, nx, ndd = s.P(aa)
        free = np.ones(len(aa), bool)
        for dc in s.axles:
            free &= np.abs(d - dc) > s.Ra - 0.01
        inn = W + np.stack([-nx * 0.05, -ndd * 0.05, np.full(len(aa), 0.012)], 1)
        inn[:, 0] = np.maximum(inn[:, 0], 0)
        T, _ = [], 0
        for i in range(len(aa) - 1):
            if free[i] and free[i + 1]:
                T += [(W[i], W[i + 1], inn[i + 1]), (W[i], inn[i + 1], inn[i])]
        T = np.array(T)
        bag.add(node, "CarDetail", T, np.tile([0.0, 0, -1.0], T.shape[:2] + (1,)), PART["PlasticBlack"])
        # Boden als Streifen quer
        ds = np.unique(np.concatenate([np.linspace(0.06, s.L - 0.06, 40 if hi else 14)] + [[dc - s.Ra, dc - s.Ra + 1e-3, dc + s.Ra - 1e-3, dc + s.Ra] for dc in s.axles]))
        T = []
        fx = lambda q: float(np.interp(q, inn[:, 1][np.argsort(inn[:, 1])], inn[:, 0][np.argsort(inn[:, 1])]))
        P = []
        for q in ds:
            xw = fx(q)
            if any(abs(q - dc) < s.Ra - 5e-4 for dc in s.axles):
                xw = min(xw, s.x_well)
            P.append((xw, q, float(s.f_low(q)) + 0.012))
        for (x0, q0, z0), (x1, q1, z1) in zip(P[:-1], P[1:]):
            T += [((0, q0, z0), (x0, q0, z0), (x1, q1, z1)), ((0, q0, z0), (x1, q1, z1), (0, q1, z1))]
        T = np.array(T)
        bag.add(node, "CarDetail", T, np.tile([0.0, 0, -1.0], T.shape[:2] + (1,)), PART["Liner"])

    def _strip(self, node, mat, kind, rows, N):
        A, B = np.asarray(rows[0]), np.asarray(rows[1])
        T, M = [], []
        for i in range(len(A) - 1):
            T += [(A[i], A[i + 1], B[i + 1]), (A[i], B[i + 1], B[i])]
            M += [(N[i], N[i + 1], N[i + 1]), (N[i], N[i + 1], N[i])]
        self.bag.add(node, mat, np.array(T), np.array(M), kind)

    def cladding(self, w=0.055):
        """Kunststoffverkleidung an Radläufen und Schwellern (SUV)"""
        s = self.s
        wall = s.sheets["wall"]
        for dc in s.axles:
            ph = np.linspace(-0.5, math.pi + 0.5, 60 if self.hi else 18)
            o = np.stack([s.a_of_d(dc - (s.Ra + w) * np.cos(ph)), s.zca + (s.Ra + w) * np.sin(ph)], 1)
            i = np.stack([s.a_of_d(dc - (s.Ra - 0.05) * np.cos(ph)), s.zca + (s.Ra - 0.05) * np.sin(ph)], 1)
            wall.add(np.vstack([o, i[::-1]]), "PlasticBlack", -0.006 if self.hi else 0.0, "PlasticBlack")
        a0, a1 = s.a_of_d(s.axles[0] + s.Ra), s.a_of_d(s.axles[1] - s.Ra)
        zl = float(s.f_low(s.L * 0.45))
        wall.add([[a0, zl - 0.1], [a1, zl - 0.1], [a1, zl + s.clad], [a0, zl + s.clad]], "PlasticBlack", -0.006 if self.hi else 0.0, "PlasticBlack")

    # ---- Anbauteile --------------------------------------------------------------------------------
    def mirrors(self, cap="CarPaint", scale=1.0):
        s = self.s
        s.mirror_scale = scale                                   # braucht der Schattenkörper (cars_shade.py)
        d = s.d_cowl + s.ws_bow + 0.13
        p, n = s.at("glass", d, float(np.interp(d, s.cq, s.czb)) + 0.012)
        c = p + np.array([0.122, 0.0, 0.066]) * scale
        W, H, D = 0.118 * scale, 0.070 * scale, 0.080 * scale
        m = 8
        # Kappe: Schnitte entlang y (vorn klein, hinten voller Rahmen)
        prof = [(1.012, 0.001), (1.0, 0.10), (0.94, 0.42), (0.78, 0.70), (0.50, 0.90), (0.15, 1.0), (-0.12, 1.0), (-0.20, 0.975)]
        if not self.hi:
            prof = [(1.0, 0.15), (0.6, 0.85), (-0.2, 1.0)]

        # Fuge zwischen lackierter Kappe und Unterschale: außen und innen knapp unter der Mitte, vorn laufen beide Seiten zusammen
        fu = 0.30
        up = np.linspace(-fu, math.pi + fu, 19)
        lo = np.linspace(math.pi + fu, 2 * math.pi - fu, 12)
        full = np.concatenate([up[:-1], lo[:-1]]) if self.hi else 2 * math.pi * np.arange(m) / m

        def pt(y, k, a, push=0.0):
            """Punkt der Schale: y = Tiefe, k = Größe des Schnitts, a = Winkel; push = Abstand nach außen (m)"""
            ca, sa = math.cos(a), math.sin(a)
            # Außen höher als innen, Unterkante flacher
            x = math.copysign(abs(ca) ** 0.72, ca) * W * k
            z = math.copysign(abs(sa) ** 0.80, sa) * H * k * (1.0 + 0.10 * ca) * (1.0 if sa > 0 else 0.92)
            q = np.array([x + 0.02 * (1 - k), y * D, z])
            if push:
                q = q + push * q / max(np.linalg.norm(q), 1e-9)
            return c + q

        def ring(y, k):
            return [pt(y, k, a) for a in full]

        nd, mt, kd = K.resolve(cap)
        if self.hi:
            bag, dark = self.bag, PART["PlasticBlack"]
            g = 0.0016 / W                                       # halbe Fugenbreite als Winkel
            bag.grid(nd, mt, [[pt(y, k, a) for a in np.concatenate([[up[0] + g], up[1:-1], [up[-1] - g]])] for y, k in prof], kd, out=c)
            bag.grid("Body", "CarDetail", [[pt(y, k, a) for a in np.concatenate([[lo[0] + g], lo[1:-1], [lo[-1] - g]])] for y, k in prof], dark, out=c)
            for a in (-fu, math.pi + fu):                        # Fuge: 3 mm breit, 4 mm tief
                bag.grid("Body", "CarDetail", [[pt(y, k, a - g), pt(y, k, a, -0.004), pt(y, k, a + g)] for y, k in prof], PART["LampBlack"], out=c)
            self._tube("Body", "CarDetail", dark, [ring(-0.20, 0.975), ring(-0.22, 0.93), ring(-0.10, 0.90)], cap=False)
            bag.poly("Body", "CarDetail", ring(-0.12, 0.905)[::-1], (0.05, -1, 0.02), PART["Mirror"], space="bl")
            # Blinkleiste über der Fuge, von vorn um die Außenseite herum, in schwarzer Einfassung; v = 1 kennzeichnet das getönte Glas
            rows = [(lerp(prof[3][0], prof[2][0], 0.3), lerp(prof[3][1], prof[2][1], 0.3)), prof[3], prof[4], prof[5], (0.02, 1.0)]
            strip = lambda r, a0, a1, push: [[pt(y, k, a, push) for a in np.linspace(a0 - fu, a1 - fu, 3)] for y, k in r]
            bag.grid("Body", "CarDetail", strip(rows, 0.016, 0.150, 0.0004), PART["LampBlack"], out=c)
            bag.grid("Lights", "LampEmit", strip(rows[:-1] + [(0.05, 1.0)], 0.030, 0.125, 0.0009), LAMP["IndicatorEmit"], v=1.0, out=c)
        else:
            self._tube(nd, mt, kd, [ring(y, k) for y, k in prof], cap=False)
            self.bag.poly("Body", "CarDetail", ring(-0.2, 1.0)[::-1], (0.05, -1, 0.02), PART["Mirror"], space="bl")
        # Fuß
        a = p + np.array([-0.010, 0.02, -0.006])
        b = c + np.array([-0.060 * scale, 0.010, -0.050 * scale])
        t = 8 if self.hi else 4
        G = []
        for k, (q, w, h) in enumerate(((a, 0.050, 0.020), (lerp(a, b, 0.5), 0.036, 0.013), (b, 0.034, 0.013))):
            G.append([q + np.array([0, w * math.cos(2 * math.pi * j / t), h * math.sin(2 * math.pi * j / t)]) for j in range(t)])
        self._tube("Body", "CarDetail", PART["PlasticBlack"], G)

    def plate(self, where, z, recess=True):
        """Kennzeichen 520 x 110 mm; Beschriftung kommt aus dem Schilderatlas des Shaders (UV2.y = 1, UV = Lage)"""
        s = self.s
        p, r, up, n = s.frame(where, 0.0, z)
        n = np.array([0, n[1], n[2] * 0.6])
        n /= np.linalg.norm(n)
        r = np.array([1.0, 0, 0]) if where == "rear" else np.array([-1.0, 0, 0])
        up = np.cross(n, r)
        # an der Außenkante des Schilds messen, damit es auf gewölbten Flächen nicht eintaucht
        k = self.k
        e, _ = s.at(where, 0.27 / k, z)
        o = p + n * 0.012
        w, h = 0.52, 0.11

        def q(x0, x1, y0, y1, off):
            b = o + n * off
            return [b + r * x0 + up * y0, b + r * x1 + up * y0, b + r * x1 + up * y1, b + r * x0 + up * y1]

        bag = self.bag
        # Halter mit Tiefe
        fr = q(-w / 2 - 0.010, w / 2 + 0.010, -h / 2 - 0.012, h / 2 + 0.010, 0.0)
        bk = q(-w / 2 - 0.010, w / 2 + 0.010, -h / 2 - 0.012, h / 2 + 0.010, -0.05)
        bag.poly("Body", "CarDetail", fr, n, PART["PlasticBlack"], mirror=False, space="bl")
        if self.hi:
            for i in range(4):
                j = (i + 1) % 4
                m = (fr[i] + fr[j]) / 2 - (o)
                bag.poly("Body", "CarDetail", [fr[i], fr[j], bk[j], bk[i]], m - n * (m @ n), PART["PlasticBlack"], mirror=False, space="bl")
        c = q(-w / 2, w / 2, -h / 2, h / 2, 0.002)
        T = np.array([(c[0], c[1], c[2]), (c[0], c[2], c[3])])
        # v trägt die Lage im Schild: Teilnummer + Spalte/Zeile getrennt über kind (3.x) und v
        u = np.array([(0, 1, 1), (0, 1, 0)], float)
        v = np.array([(0, 0, 1), (0, 1, 1)], float)
        self.bag.add("Body", "CarDetail", T, np.broadcast_to(n, T.shape), PART["Plate"] + 0.02 + 0.45 * u, v, False, "bl")
        if where == "rear" and self.hi:
            pass

    def wipers(self):
        if not self.hi:
            return
        s = self.s
        lb = 0.020
        for x0, x1, l1 in ((-0.52, 0.10, 0.10), (0.02, 0.60, 0.09)):
            k = self.k
            pts = []
            for t in np.linspace(0, 1, 12):
                x = lerp(x0, x1, t) * k
                l = lb + 0.03 + l1 * t * 0.6
                q = s.cab(np.array([[abs(x), l]]))[0]
                n = s.sheets["cab"].normal(np.array([[abs(x), l]]))[0]
                sg = 1 if x >= 0 else -1
                pts.append((np.array([sg * q[0], s.yf - q[1], q[2]]), np.array([sg * n[0], -n[1], n[2]])))
            G = []
            for (p, n), t in zip(pts, np.linspace(0, 1, 12)):
                up = np.array([0, 0.5, 0.85])
                w = 0.007
                G.append([p + n * 0.002 - up * 0.002, p + n * 0.006 - up * w, p + n * 0.016 - up * w * 0.6, p + n * 0.016 + up * w * 0.6, p + n * 0.006 + up * w])
            self._tube("Body", "CarDetail", PART["PlasticBlack"], G, False)
            # Arm vom Drehpunkt zur Blattmitte
            a = pts[1][0] + np.array([0.04, 0.05, -0.012])
            b = pts[6][0] + pts[6][1] * 0.020
            G = []
            for t in np.linspace(0, 1, 6):
                p = lerp(a, b, t) + pts[3][1] * 0.02 * math.sin(math.pi * t)
                w, h = lerp(0.011, 0.006, t), lerp(0.008, 0.004, t)
                G.append([p + np.array([0, w * ca, 0]) + pts[3][1] * h * sa for ca, sa in ((1, 0), (0.7, 0.7), (-0.7, 0.7), (-1, 0), (0, -0.7))])
            self._tube("Body", "CarDetail", PART["PlasticBlack"], G, False)

    def rails(self):
        s = self.s
        q = np.linspace(s.d_head + 0.10, s.d_rend - 0.08, 26 if self.hi else 7)
        G = []
        m = 8 if self.hi else 4
        for i, qq in enumerate(q):
            l = float(s.l_of_q(qq))
            x = float(np.interp(l, s.cl, s.cxe)) - 0.045
            p = s.cab(np.array([[x, l]]))[0]
            t = i / (len(q) - 1)
            e = min(t, 1 - t) / 0.06
            lift = 0.034 * float(sm(0, 1, e)) + 0.004
            c = np.array([p[0], s.yf - p[1], p[2] + lift])
            G.append([c + np.array([0.013 * math.cos(a), 0, 0.010 * math.sin(a)]) for a in 2 * math.pi * (np.arange(m) + 0.5) / m])
        self._tube("Body", "CarDetail", PART["Satin"], G)

    def fin(self, mat="CarPaint"):
        s = self.s
        l = float(s.l_of_q(s.d_rend - 0.16))
        p = s.cab(np.array([[0.0, l]]))[0]
        o = np.array([0, s.yf - p[1], p[2] - 0.003])
        n, m = (8, 9) if self.hi else (3, 4)
        G = []
        for i in range(n + 1):
            t = i / n                                            # 0 vorn .. 1 hinten
            h = 0.056 * (1 - (1 - t) ** 2.0) + 0.002
            w = 0.021 * math.sin(math.pi * min(0.15 + 0.62 * t, 1.0))
            y = 0.085 - 0.165 * t
            G.append([o + np.array([w * math.cos(a) * (1 - 0.65 * math.sin(a)), y - 0.045 * t * math.sin(a), h * math.sin(a)]) for a in np.linspace(0, math.pi, m)])
        nd, mt, kd = K.resolve(mat)
        self.bag.grid(nd, mt, G, kd, mirror=False, out=o + [0, 0, 0.01])
        self.bag.poly(nd, mt, G[-1][::-1], (0, -1, 0.1), kd, mirror=False, space="bl")

    def exhaust(self, u, z, r=0.036, w=1.0, mat="Exhaust"):
        """Endrohr im Heckstoßfänger"""
        if not self.hi:
            return
        p, _n = self.s.at("rear", u, z)
        ph = np.linspace(0, 2 * math.pi, 25)[:-1]
        prof = [(1.0, -0.10), (1.0, 0.012), (0.96, 0.016), (0.90, 0.012), (0.88, -0.09)]
        G = [[p + np.array([r * k * w * math.cos(a), -y, r * k * math.sin(a)]) for a in ph] for k, y in prof]
        self.bag.grid("Body", "CarDetail", G, PART[mat], closed_v=True, out=p + [0, 0.10, 0])
        self.bag.poly("Body", "CarDetail", G[-1], (0, -1, 0), PART["LampBlack"], space="bl")

    def third_brake(self):
        s = self.s
        l = float(s.l_of_q(s.d_rend)) + 0.018
        p, h = np.array([[0.0, l]]), 0.007
        self.s.sheets["cab"].add([[0, l - h], [0.17, l - h], [0.175, l + h], [0, l + h]], "BrakeLightEmit", 0.002 if self.hi else 0.0, "PlasticBlack")

    # ---- alles ausgeben ----------------------------------------------------------------------------
    def emit(self, node="Body"):
        self.crease_lines()
        for nm, sh in self.s.sheets.items():
            K.emit_sheet(self.bag, sh, 0.042 if self.hi else 0.16, lip=0.75 if self.hi else 0.0)
        if self.hi:
            self._lamp_inserts()


def clip_poly_above(poly, f, step=0.05):
    """Polygon oberhalb der Kurve z = f(q) (für die schwarze obere Fensterleiste)"""
    p = resample(P2(poly), step, True)
    z = f(p[:, 0])
    q = p.copy()
    q[:, 1] = np.maximum(q[:, 1], z)
    return q
