"""Fahrgastraum der Straßenbahnen, sichtbar durch offene Türen: Boden, Wände mit Fensteröffnungen, Decke, Sitze, Stangen.

Die Außenhaut ist einseitig. Von innen fällt der Blick deshalb durch die Fensteröffnungen der Innenwand wirklich auf die
Straße, während von außen die Scheiben mit scheinbarem Innenraum (tram_window.gdshader) davorliegen. Spielseitig ist der
Raum nur zu sehen, solange eine Tür offen und die Kamera nah ist (tram_doors.gd).

Alles liegt in einem Material „TramInner“: UV.x = Teilnummer (Tabelle unten, tram_inner.gdshader), UV.y = Verdeckung.
Koordinaten wie build_tram2.py: x rechts, y vorn, z über Schienenoberkante. Längsmaße in Metern ab Bugspitze.
"""
import math

import tram_doors as D
import tram_details as T

WALL, FLOOR, FABRIC, SHELL, POLE, EDGE, DARK, LIGHT, CEIL, RED, SCREEN, MAP, VALID = range(13)

DIM = {
    # Boden niedrig/über den Drehgestellen, halbe Länge des hohen Bodens, Rampe (0 = Stufe), Wandoberkante, Decke,
    # Fensteröffnung innen, Fahrerraum bis, Sitze je Reihe links/rechts
    "d12dd": dict(low=0.350, high=0.585, reach=1.15, ramp=0.0, top=2.46, ceil=2.60, win=(1.27, 2.36), cab=2.10, seats=(2, 1), raised=None),
    "dxdd": dict(low=0.325, high=0.530, reach=1.35, ramp=0.60, top=2.36, ceil=2.50, win=(1.24, 2.28), cab=2.45, seats=(2, 2), raised=(0, 1, 3, 4)),
}


def code(part, ao):
    return (part + 0.5, ao)


class Raum:
    def __init__(self, G, mb, pane, x0, x1, head_f, head_r):
        self.G, self.mb, self.pane, self.xc = G, mb, pane, 0.5 * (x0 + x1)
        self.dim = DIM[G.TYPE]
        self.x0 = x0 + (self.dim["cab"] if head_f else 0.10)
        self.x1 = x1 - (self.dim["cab"] if head_r else 0.10)
        self.head_f, self.head_r = head_f, head_r
        self.places = []                # Sitzplätze für mitfahrende Gäste: x, Boden, z, Blick (+1 nach vorn)
        self.doors = [(D.clear(G, d), d) for d in D.doubles(G, x0, x1)]
        up = self.dim["raised"]
        self.high = [b for k, b in enumerate(G.S["bogies"]) if up is None or k in up]
        self.bogies = [b for b in self.high if x0 < b < x1]
        self.gear = [b for b in G.S["bogies"] if x0 < b < x1]

    # --- Grundformen -------------------------------------------------------------------------------------------
    def y(self, x):
        return self.xc - x

    def quad(self, pts, part, out, ao=1.0):
        aos = ao if isinstance(ao, (list, tuple)) else [ao] * len(pts)
        v = [self.mb.vert(p) for p in pts]
        for i, a in zip(v, aos):
            self.mb.uv[i] = code(part, a)
        self.mb.face(v, "inner", outward=out)

    def box(self, x, y, z, part, ao=0.8, skip=""):
        """Quader aus drei Bereichen (von, bis); skip = Seiten, die nicht zu sehen sind (x-, x+, y-, y+, z-, z+)."""
        for ax, sgn, nm in ((0, -1, "x-"), (0, 1, "x+"), (1, -1, "y-"), (1, 1, "y+"), (2, -1, "z-"), (2, 1, "z+")):
            if nm in skip.split():
                continue
            r = [x, y, z]
            c = r[ax][0 if sgn < 0 else 1]
            i, j = [k for k in range(3) if k != ax]
            pts = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0.0, 0.0, 0.0]
                p[ax], p[i], p[j] = c, r[i][a], r[j][b]
                pts.append(tuple(p))
            o = [0.0, 0.0, 0.0]
            o[ax] = sgn
            self.quad(pts, part, o, ao)

    def rod(self, a, b, r, part=POLE, n=8, ao=0.9):
        k = len(self.mb.v)
        T.rod(self.mb, a, b, r, "inner", n)
        for i in range(k, len(self.mb.v)):
            self.mb.uv[i] = code(part, ao)

    def wi(self, z):
        """Halbe Breite der Innenwand in Höhe z."""
        return self.G.hw_at(z) - D.INNER

    def floor_z(self, x):
        d = self.dim
        h = d["low"]
        for b in self.high:             # auch die der Nachbarn: im Gelenk laufen die Böden ineinander
            t = abs(x - b) - d["reach"]
            if t <= 0.0:
                return d["high"]
            if d["ramp"] > 0.0 and t < d["ramp"]:
                h = max(h, d["high"] + (d["low"] - d["high"]) * t / d["ramp"])
        return h

    # --- Boden --------------------------------------------------------------------------------------------------
    def floor(self):
        d = self.dim
        zones = [(c[0] - c[1] / 2, c[0] + c[1] / 2, c[2]) for c, _ in self.doors]
        cuts = {self.x0, self.x1}
        for b in self.bogies:
            for s in (-1, 1):
                cuts |= {b + s * d["reach"], b + s * (d["reach"] + d["ramp"])}
        for a, b, _ in zones:
            cuts |= {a, b}
        xs = sorted(c for c in cuts if self.x0 <= c <= self.x1)
        fine = [xs[0]]
        for a, b in zip(xs[:-1], xs[1:]):
            n = max(1, round((b - a) / 1.2))
            fine += [a + (b - a) * (k + 1) / n for k in range(n)]
        eps = 1e-4
        for a, b in zip(fine[:-1], fine[1:]):
            if b - a < 1e-4:
                continue
            za, zb = self.floor_z(a + eps), self.floor_z(b - eps)
            w = self.wi(min(za, zb))
            door = next((z for z in zones if z[0] - eps < a and b < z[1] + eps), None)
            lat = [(-w, 0.42), (-0.40, 0.80), (0.40, 0.80), (w, 0.42)]
            if door:
                lat = [(-w, 0.50), (-0.40, 0.85), (0.66, 0.95)]
            for (p, ap), (q, aq) in zip(lat[:-1], lat[1:]):
                self.quad([(p, self.y(a), za), (q, self.y(a), za), (q, self.y(b), zb), (p, self.y(b), zb)], FLOOR, (0, 0, 1), [ap, aq, aq, ap])
            if door:            # zur Tür hin leicht geneigt bis an die Trittkante
                xk = self.G.hw_at(door[2]) - 0.045 - D.PLATE
                xe = xk - 0.055
                self.quad([(0.66, self.y(a), za), (xe, self.y(a), door[2] + 0.001), (xe, self.y(b), door[2] + 0.001), (0.66, self.y(b), zb)],
                          FLOOR, (0, 0, 1), [0.95, 1.0, 1.0, 0.95])
                e = 0.045 if a < door[0] + 1e-3 else 0.0, 0.045 if b > door[1] - 1e-3 else 0.0
                self.quad([(xe, self.y(a - e[0]), door[2] + 0.001), (xk, self.y(a - e[0]), door[2] + 0.001), (xk, self.y(b + e[1]), door[2] + 0.001), (xe, self.y(b + e[1]), door[2] + 0.001)],
                          EDGE, (0, 0, 1), 1.0)
                for x, o in ((door[0], -1), (door[1], 1)):      # Zwickel zwischen Neigung und Boden daneben
                    if min(abs(x - a), abs(x - b)) < 1e-3:
                        y = self.y(x)
                        self.quad([(0.66, y, self.floor_z(x)), (xk, y, door[2]), (xk, y, self.floor_z(x) + 0.002)], DARK, (0, o, 0), 0.6)
        if d["ramp"] == 0.0:
            for b in self.bogies:
                for s in (-1, 1):
                    x = b + s * d["reach"]
                    if not self.x0 < x < self.x1:
                        continue
                    w, y = self.wi(d["high"]), self.y(x)
                    self.quad([(-w, y, d["low"]), (w, y, d["low"]), (w, y, d["high"]), (-w, y, d["high"])], DARK, (0, -s, 0), 0.5)
                    self.box((-w, w), tuple(sorted((y, y + s * 0.045))), (d["high"], d["high"] + 0.003), EDGE, 0.9, "z- x- x+")

    def housings(self):
        """Radkästen: Räder und Federn ragen über den Boden, darauf stehen die Sitze."""
        wb = self.G.S["wheelbase"]
        for b in self.gear:
            L, zt = wb / 2 + 0.42, 0.675
            for s in (-1, 1):
                f, w = self.dim["low"] - 0.05, self.wi(0.64)
                xs = tuple(sorted((s * 0.60, s * w)))
                self.box(xs, (self.y(b) - L, self.y(b) + L), (f, zt), WALL, 0.6, "z- " + ("x+" if s > 0 else "x-"))

    # --- Wände und Decke ----------------------------------------------------------------------------------------
    def windows(self, side):
        G = self.G
        if G.TYPE == "d12dd":
            w = list(G.S["panes"])
        else:
            w = [(a + 0.06, b - 0.06) for a, b in G.S["windows"]]
        if side < 0:
            w += [(d[0] + 0.10, d[1] - 0.10) for d in G.S["doors"]]
        return sorted((max(a, self.x0 + 0.05), min(b, self.x1 - 0.05)) for a, b in w if b > self.x0 + 0.2 and a < self.x1 - 0.2)

    def wall(self, side):
        g0, g1 = self.dim["win"]
        top = self.dim["top"]
        gaps = [(a, b, g0, g1, True) for a, b in self.windows(side)]
        if side > 0:            # Türen: nur die Verkleidung des Antriebs darüber
            gaps += [(c[0] - c[1] / 2, c[0] + c[1] / 2, 0.0, c[3], False) for c, _ in self.doors]
        gaps.sort()
        out = (-side, 0, 0)
        cur = self.x0

        def panel(a, b, rows):
            for (za, ka), (zb, kb) in zip(rows[:-1], rows[1:]):
                if zb - za < 1e-3 or b - a < 1e-3:
                    continue
                self.quad([(side * self.wi(za), self.y(a), za), (side * self.wi(za), self.y(b), za), (side * self.wi(zb), self.y(b), zb), (side * self.wi(zb), self.y(a), zb)],
                          WALL, out, [ka, ka, kb, kb])
        low = [(0.30, 0.35), (0.62, 0.55), (g0, 0.85)]
        for a, b, za, zb, glass in gaps + [(self.x1, self.x1, 0.0, 0.0, False)]:
            if a > cur:
                panel(cur, a, low + [(g1, 0.85), (top, 0.70)])
            if b <= a:
                break
            if glass:
                panel(a, b, low)
            panel(a, b, [(zb, 0.85), (top, 0.70)])
            if glass:
                self.opening(side, a, b, za, zb)
            cur = b

    def opening(self, side, a, b, za, zb):
        """Fensteröffnung: schwarze Laibung und getönte Scheibe, von innen gesehen."""
        ya, yb = self.y(a), self.y(b)
        xi, xo = (lambda z: side * self.wi(z)), (lambda z: side * (self.wi(z) + 0.045))
        c = [(ya, za), (yb, za), (yb, zb), (ya, zb)]
        for (y0, z0), (y1, z1) in zip(c, c[1:] + c[:1]):
            m = (0.0, 0.5 * (ya + yb) - 0.5 * (y0 + y1), 0.5 * (za + zb) - 0.5 * (z0 + z1))
            self.quad([(xi(z0), y0, z0), (xi(z1), y1, z1), (xo(z1), y1, z1), (xo(z0), y0, z0)], DARK, m, 0.8)
        v = [self.pane.vert((side * (self.wi(z) + 0.040), y, z)) for y, z in c]
        self.pane.face(v, "pane", outward=(-side, 0, 0))

    def ceiling(self):
        t, c = self.dim["top"], self.dim["ceil"]
        w = self.wi(t)
        half = [(w, t, 0.70), (w - 0.05, t + 0.07, 0.75), (w - 0.14, c - 0.025, 0.85), (w - 0.28, c, 0.9), (0.62, c, 1.0), (0.50, c, 1.0), (0.0, c, 0.95)]
        n = max(1, round((self.x1 - self.x0) / 2.0))
        ys = [self.y(self.x0 + (self.x1 - self.x0) * k / n) for k in range(n + 1)]
        for ya, yb in zip(ys[:-1], ys[1:]):
            for s in (-1, 1):
                for i, ((xa, za, ka), (xb, zb, kb)) in enumerate(zip(half[:-1], half[1:])):
                    lamp = i == 4
                    part = LIGHT if lamp else (CEIL if i > 3 else WALL)
                    dz = -0.006 if lamp else 0.0
                    self.quad([(s * xa, ya, za + dz), (s * xa, yb, za + dz), (s * xb, yb, zb + dz), (s * xb, ya, zb + dz)], part,
                              (-s * 0.6 if i < 3 else 0.0, 0, -1), [ka, ka, kb, kb])

    def ends(self, gap):
        """Stirnwände mit Durchgang; gap = Länge des Faltenbalgs hinter diesem Abschnitt (0 = keiner)."""
        t, c = self.dim["top"], self.dim["ceil"]
        for x, s, cab in ((self.x0, 1, self.head_f), (self.x1, -1, self.head_r)):
            y = self.y(x)
            f = self.floor_z(x + s * 1e-3)
            w, wt = self.wi(f), self.wi(1.2)
            o = (0, -s, 0)
            g = 0.36 if cab else 0.58
            gt = min(c - 0.12, f + 2.02)
            for k in (-1, 1):
                wm, zm = self.wi(0.64), 0.64
                self.quad([(k * w, y, f), (k * g, y, f), (k * g, y, zm), (k * wm, y, zm)], WALL, o, [0.4, 0.5, 0.6, 0.55])
                self.quad([(k * wm, y, zm), (k * g, y, zm), (k * g, y, 1.0), (k * wt, y, 1.0)], WALL, o, [0.55, 0.6, 0.8, 0.7])
                self.quad([(k * wt, y, 1.0), (k * g, y, 1.0), (k * g, y, gt), (k * self.wi(t), y, min(gt, t))], WALL, o, [0.7, 0.8, 0.8, 0.7])
            self.quad([(-g, y, gt), (g, y, gt), (g, y, c), (-g, y, c)], WALL, o, 0.8)
            for k in (-1, 1):
                self.quad([(k * g, y, gt), (k * self.wi(t), y, min(gt, t)), (k * (self.wi(t) - 0.14), y, c - 0.02), (k * g, y, c)], WALL, o, 0.75)
            if cab:             # Tür zum Fahrerraum: dunkle Scheibe über einer Füllung
                self.quad([(-g, y, f), (g, y, f), (g, y, 1.0), (-g, y, 1.0)], SHELL, o, 0.55)
                self.quad([(-g, y, 1.0), (g, y, 1.0), (g, y, gt), (-g, y, gt)], DARK, o, 0.9)
        if gap <= 0.0:
            return
        # Faltenbalg von innen: gezackter Tunnel bis zum nächsten Abschnitt
        n = 8
        y0, L = self.y(self.x1), gap + 0.20
        fl = lambda k: self.floor_z(self.x1 + L * k / n)
        ring = lambda k: [(-0.60 - 0.035 * (k % 2), fl(k)), (-0.60 - 0.035 * (k % 2), 2.22), (0.60 + 0.035 * (k % 2), 2.22), (0.60 + 0.035 * (k % 2), fl(k))]
        for k in range(n):
            ya, yb = y0 - L * k / n, y0 - L * (k + 1) / n
            A, B = ring(k), ring(k + 1)
            for i in range(3):
                m = 0.5 * (A[i][0] + A[i + 1][0]), 0.5 * (A[i][1] + A[i + 1][1])
                self.quad([(A[i][0], ya, A[i][1]), (A[i + 1][0], ya, A[i + 1][1]), (B[i + 1][0], yb, B[i + 1][1]), (B[i][0], yb, B[i][1])], DARK, (-m[0], 0, 1.3 - m[1]), 0.45)
            self.quad([(-0.64, ya, fl(k) + 0.004), (0.64, ya, fl(k) + 0.004), (0.64, yb, fl(k + 1) + 0.004), (-0.64, yb, fl(k + 1) + 0.004)], DARK, (0, 0, 1), 0.6)

    # --- Einrichtung --------------------------------------------------------------------------------------------
    SEAT = [((0.225, 0.405), (0.212, 0.372)), ((0.200, 0.450), (0.186, 0.362)), ((0.020, 0.455), (0.020, 0.368)), ((-0.150, 0.437), (-0.170, 0.362)),
            ((-0.192, 0.470), (-0.252, 0.415)), ((-0.217, 0.620), (-0.264, 0.600)), ((-0.250, 0.850), (-0.293, 0.845)), ((-0.274, 1.010), (-0.313, 1.010)),
            ((-0.296, 1.055), (-0.311, 1.045))]

    def seat(self, x, yc, z, face, wide=0.43):
        """Schalensitz mit Polster: Längsschnitt SEAT (Polsterseite, Schalenseite) über die Breite gezogen. face = +1 blickt nach vorn."""
        self.places += [round(x, 3), round(z, 3), round(-yc, 3), face]          # Godot-Achsen: x rechts, y oben, z nach hinten
        h = wide / 2
        rows = []
        for (ya, za), (yb, zb) in self.SEAT:
            ym, zm = 0.4 * ya + 0.6 * yb, 0.4 * za + 0.6 * zb
            rows.append([(x - h + 0.028, yc + face * ya, z + za), (x + h - 0.028, yc + face * ya, z + za), (x + h, yc + face * ym, z + zm),
                         (x + h - 0.02, yc + face * yb, z + zb), (x - h + 0.02, yc + face * yb, z + zb), (x - h, yc + face * ym, z + zm)])
        n = len(rows)
        for i in range(n - 1):
            a, b = rows[i], rows[i + 1]
            c = [sum(p[k] for p in a + b) / 12 for k in range(3)]
            for j in range(6):
                q = [a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]]
                m = [sum(p[k] for p in q) / 4 - c[k] for k in range(3)]
                self.quad(q, FABRIC if j == 0 else SHELL, m, 0.85 if j == 0 else (0.35 if i < 3 else 0.7))
        for r, s in ((rows[0], face), (rows[-1], -face)):
            self.quad(r, SHELL, (0, s, 0.3), 0.8)
        # Griff an der Lehne und Fuß
        self.rod((x - 0.10, yc - face * 0.305, z + 1.075), (x + 0.10, yc - face * 0.305, z + 1.075), 0.012, POLE, 6)
        self.box((x - 0.05, x + 0.05), (yc - 0.11, yc + 0.09), (z, z + 0.375), DARK, 0.4, "z- z+")

    def seats(self):
        """Sitzreihen in den freien Längen: rechts zwischen den Türen, links gegenüber der Tür bleibt der Stehplatz frei."""
        pitch = 0.79
        steps = [(b + s * self.dim["reach"]) for b in self.bogies for s in (-1, 1)]
        for side, count in ((-1, self.dim["seats"][0]), (1, self.dim["seats"][1])):
            block = [(c[0] - c[1] / 2 - (0.14 if side > 0 else -0.10), c[0] + c[1] / 2 + (0.14 if side > 0 else -0.10)) for c, _ in self.doors]
            lims = sorted(block) + [(self.x1, self.x1)]
            cur = self.x0
            for a, b in lims:
                # an Stufen und Rampen neu ansetzen, sonst steht ein Sitz halb in der Luft
                marks = [cur] + sorted(s for s in steps if cur + 0.05 < s < a - 0.05) + [a]
                for p, q in zip(marks[:-1], marks[1:]):
                    ramp = self.dim["ramp"]
                    if ramp > 0.0:
                        if any(abs(p - s) < 1e-6 for s in steps) and self.floor_z(p + 0.01) < self.dim["high"] - 1e-3:
                            p += ramp
                        if any(abs(q - s) < 1e-6 for s in steps) and self.floor_z(q - 0.01) < self.dim["high"] - 1e-3:
                            q -= ramp
                    n = int((q - p) / pitch)
                    for k in range(n):
                        xm = p + (q - p) * (k + 0.5) / n
                        face = 1 if k % 2 else -1
                        z = self.floor_z(xm)
                        w = self.wi(z + 0.35) - 0.03
                        for c in range(count):
                            self.seat(side * (w - 0.225 - 0.45 * c), self.y(xm) - face * 0.02, z, face)
                        if k % 2 == 0:
                            px = side * (w - 0.45 * count - 0.03)
                            yy = self.y(xm) + 0.30
                            self.rod((px, yy, z), (px, yy, self.dim["ceil"]), 0.017)
                cur = max(cur, b)

    def door_area(self, c, d):
        """Rund um die Tür: Trennscheiben, Stangen, Entwerter, Halt-Taster, Stehhilfe gegenüber, Bildschirm, Linienband."""
        cx, w, zf, zt = c
        lo, ceil = self.dim["low"], self.dim["ceil"]
        wa = self.wi(1.2)
        for s in (-1, 1):
            x = cx + s * (w / 2 + 0.035)
            y = self.y(x)
            f = self.floor_z(x)
            rows = [f, 0.62, 1.00]          # folgt unten dem Einzug der Seitenwand
            for za, zb in zip(rows[:-1], rows[1:]):
                for o in (-1, 1):
                    yy = y + o * 0.014
                    self.quad([(0.66, yy, za), (self.wi(za), yy, za), (self.wi(zb), yy, zb), (0.66, yy, zb)], WALL, (0, o, 0), 0.6 if za < 0.6 else 0.8)
            self.box((0.66, wa), (y - 0.016, y + 0.016), (1.86, 1.89), DARK, 0.8, "x+")
            for o in (-1, 1):
                v = [self.pane.vert((xx, y + o * 0.004, zz)) for xx, zz in ((0.66, 1.0), (wa, 1.0), (wa, 1.86), (0.66, 1.86))]
                self.pane.face(v, "pane", outward=(0, o, 0))
            self.rod((0.64, y, f), (0.64, y, ceil), 0.018)
        yk = self.y(cx - w / 2 - 0.035)
        self.box((0.585, 0.695), (yk - 0.075, yk - 0.022), (1.14, 1.40), VALID, 0.9)
        yl = self.y(cx + w / 2 + 0.035)
        self.box((0.61, 0.67), (yl + 0.020, yl + 0.045), (1.20, 1.30), DARK, 0.9)
        self.box((0.623, 0.657), (yl + 0.045, yl + 0.054), (1.225, 1.259), RED, 1.0, "y-")
        yc = self.y(cx)
        self.rod((0.64, yk, 1.98), (0.64, yl, 1.98), 0.016)
        self.rod((-0.42, yc + 0.8, 1.98), (-0.42, yc - 0.8, 1.98), 0.016)
        for yy in (yc + 0.62, yc - 0.62):
            self.rod((-0.42, yy, 1.98), (-0.42, yy, ceil), 0.012, POLE, 6)
        self.rod((-0.42, yc, lo), (-0.42, yc, ceil), 0.018)
        # Stehhilfe an der Gegenwand mit Stange davor
        xl = -self.wi(0.95)
        self.box((xl, xl + 0.045), (yc - 0.58, yc + 0.58), (0.80, 1.10), SHELL, 0.7, "x-")
        self.box((xl + 0.045, xl + 0.105), (yc - 0.55, yc + 0.55), (0.83, 1.07), FABRIC, 0.9, "x-")
        self.rod((xl + 0.10, yc - 0.62, 1.17), (xl + 0.10, yc + 0.62, 1.17), 0.016)
        for yy in (yc - 0.60, yc + 0.60):
            self.rod((xl - 0.005, yy, 1.17), (xl + 0.10, yy, 1.17), 0.012, POLE, 6)
        # Linienband über dem Fenster gegenüber und Doppelbildschirm unter der Decke
        zb = self.dim["win"][1] + 0.012
        self.quad([(xl + 0.004, yc - 0.60, zb), (xl + 0.004, yc + 0.60, zb), (xl + 0.004, yc + 0.60, self.dim["top"] - 0.012), (xl + 0.004, yc - 0.60, self.dim["top"] - 0.012)],
                  MAP, (1, 0, 0), 0.9)
        ys = self.y(cx - w / 2 - 0.45)
        zs = ceil - 0.36
        self.box((-0.36, 0.36), (ys - 0.035, ys + 0.035), (zs, zs + 0.27), DARK, 0.8)
        for o in (-1, 1):
            for x0, x1 in ((-0.335, -0.012), (0.012, 0.335)):
                yy = ys + o * 0.037
                self.quad([(x0, yy, zs + 0.03), (x1, yy, zs + 0.03), (x1, yy, zs + 0.24), (x0, yy, zs + 0.24)], SCREEN, (0, o, 0), 1.0)
        self.rod((-0.2, ys, zs + 0.26), (-0.2, ys, ceil), 0.012, DARK, 6)
        self.rod((0.2, ys, zs + 0.26), (0.2, ys, ceil), 0.012, DARK, 6)


def build(G, i, x0, x1, head_f, head_r, gap, parent):
    mb, pane = G.MB(), G.MB()
    r = Raum(G, mb, pane, x0, x1, head_f, head_r)
    r.floor()
    r.housings()
    for side in (-1, 1):
        r.wall(side)
    r.ceiling()
    r.ends(gap)
    r.seats()
    for c, d in r.doors:
        r.door_area(c, d)
    # Scheiben in dasselbe Netz: ein Knoten je Abschnitt
    off = len(mb.v)
    mb.v += pane.v
    mb.f += [tuple(k + off for k in f) for f in pane.f]
    mb.m += pane.m
    parent["seats"] = r.places
    return mb.build("Interior_%d" % i, parent, smooth_angle=32.0)
