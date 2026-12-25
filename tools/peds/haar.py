"""Haaransatz und Haarform der Fußgänger (Teil von build.py, reines Python 3).

Der Kopf wird von seiner Mitte aus als Karte in Winkeln abgetastet (Länge, Breite). Je Feld stehen darin der Halbmesser der Haut, der
Halbmesser der äußersten deckenden Haarkarte und der Abstand zum Haaransatz: außen positiv, unter dem Haar negativ.
"""
import math
import random

from koerper import add, cross, dot, mul, norm, smooth, sub, unit

W, H = 720, 360                                                    # halbes Grad, am Kopf rund 0,9 mm
REACH = 0.030                                                      # Haar weiter als 3 cm über der Haut (Pferdeschwanz) deckt nicht


class HeadMap:
    def __init__(self, center):
        self.c = center
        self.skin = [0.0] * (W * H)
        self.hair = [0.0] * (W * H)
        self.dist = None

    def angle(self, p):
        x, y, z = sub(p, self.c)
        r = math.sqrt(x * x + y * y + z * z)
        # Naht am Hinterkopf (+z), Stirn liegt in der Mitte der Karte
        return (math.atan2(x, -z) / math.pi * 0.5 + 0.5) * W, (math.asin(max(min(y / max(r, 1e-9), 1.0), -1.0)) / math.pi + 0.5) * H, r

    def _tri(self, tri, put, extra=None):
        q = [self.angle(p) for p in tri]
        if max(a[0] for a in q) - min(a[0] for a in q) > W / 2:    # über die Naht: beide Seiten füllen
            for s in (0, W):
                self._fill([(a[0] - W if a[0] > W / 2 else a[0]) + s for a in q], q, put, extra)
        else:
            self._fill([a[0] for a in q], q, put, extra)

    @staticmethod
    def _fill(X, q, put, extra):
        Y, R = [a[1] for a in q], [a[2] for a in q]
        d = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
        if abs(d) < 1e-9:
            return
        for y in range(max(int(min(Y)), 0), min(int(max(Y)) + 1, H - 1) + 1):
            for x in range(max(int(min(X)), 0), min(int(max(X)) + 1, W - 1) + 1):
                v = ((x + 0.5 - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (y + 0.5 - Y[0])) / d
                w = ((X[1] - X[0]) * (y + 0.5 - Y[0]) - (x + 0.5 - X[0]) * (Y[1] - Y[0])) / d
                if v < -0.02 or w < -0.02 or v + w > 1.02:
                    continue
                u = 1.0 - v - w
                put(y * W + x, u * R[0] + v * R[1] + w * R[2], None if extra is None else [u * a + v * b + w * c for a, b, c in zip(*extra)])

    def set_skin(self, part):
        def put(k, r, _):
            self.skin[k] = max(self.skin[k], r)
        for f in part.F:
            self._tri([part.P[i] for i in f[:3]], put)

    def set_hair(self, part, alpha):
        """alpha(uv) -> 0..255 aus der Haartextur"""
        self.hair = [0.0] * (W * H)

        def put(k, r, uv):
            if self.skin[k] and r - self.skin[k] < REACH and r > self.hair[k] and alpha(uv) > 110:
                self.hair[k] = r
        for f in part.F:
            self._tri([part.P[i] for i in f[:3]], put, [part.src[t] for t in f[3:6]])
        self._distance()

    def _distance(self):
        inside = [h > 0.0 for h in self.hair]
        out = []
        for want in (True, False):                                 # Abstand zum Haar, dann Abstand zur freien Haut
            D = [0.0 if a == want else 9.0 for a in inside]
            for rows, cols, s in ((range(H), range(W), -1), (range(H - 1, -1, -1), range(W - 1, -1, -1), 1)):
                for _ in range(2):                                 # zweimal, damit der Abstand auch über die Naht läuft
                    for y in rows:
                        cy = 0.105 * math.pi / H
                        cx = cy * max(math.cos(((y + 0.5) / H - 0.5) * math.pi), 0.05)
                        cd = math.hypot(cx, cy)
                        o = y * W
                        p = (y + s) * W if 0 <= y + s < H else -1
                        for x in cols:
                            v = min(D[o + x], D[o + (x + s) % W] + cx)
                            if p >= 0:
                                v = min(v, D[p + x] + cy, D[p + (x - 1) % W] + cd, D[p + (x + 1) % W] + cd)
                            D[o + x] = v
            out.append(D)
        self.dist = [a if a > 0.0 else -b for a, b in zip(*out)]

    def at(self, p):
        x, y, _ = self.angle(p)
        return self.dist[min(int(y), H - 1) * W + min(int(x), W - 1)]

    def point(self, x, y, r):
        a, b = (x / W - 0.5) * 2.0 * math.pi, (y / H - 0.5) * math.pi
        return add(self.c, (math.sin(a) * math.cos(b) * r, math.sin(b) * r, -math.cos(a) * math.cos(b) * r))


def volume(part, m, top, lift, rough, seed):
    """Haar vom Kopf abheben: am Ansatz nichts, zum Scheitel hin `lift` Meter; dazu eine leichte Unruhe der Oberfläche in Strähnenbreite"""
    rnd = random.Random(seed)
    ph = [rnd.random() * 6.28 for _ in range(6)]
    for i, p in enumerate(part.P):
        x, y, r = m.angle(p)
        k = min(int(y), H - 1) * W + min(int(x), W - 1)
        if not m.skin[k] or r - m.skin[k] > REACH:
            continue
        w = smooth(-m.dist[k], 0.004, 0.050)
        up = smooth(p[1], m.c[1] - 0.02, top)
        a = x / W * 6.283
        wave = math.sin(a * 9 + p[1] * 40 + ph[0]) * 0.5 + math.sin(a * 17 - p[1] * 65 + ph[1]) * 0.3 + math.sin(a * 5 + p[2] * 90 + ph[2]) * 0.4
        part.P[i] = add(p, mul(unit(sub(p, m.c)), w * (lift * (0.35 + 0.65 * up) + rough * wave)))


def fringe(part, m, atlas, area, seed, ear, back=False):
    """Kurze feine Strähnen über dem Haaransatz. Sie beginnen auf dem Haar und laufen auf der Haut aus. area = Feld in der Haartextur"""
    x0, y0, x1, y1 = area
    rnd = random.Random(seed)
    kinds = 8
    wd = (x1 - x0) // kinds
    hg = y1 - y0
    n = 1024
    for k in range(kinds):                                         # Strähnenbündel zeichnen: oben (Haar) dicht, unten (Haut) einzelne Spitzen
        for _ in range(13):
            x = rnd.uniform(8, wd - 8)
            start = hg * rnd.uniform(0.0, 0.42)                    # versetzt beginnen, sonst zeichnet sich die Kartenkante als Linie ab
            ln = (hg - start) * rnd.uniform(0.45, 0.98)
            bend = rnd.uniform(-10, 10)
            thick = rnd.uniform(0.7, 1.35)
            tone = rnd.uniform(96, 150)
            for s in range(int(start), int(start + ln)):
                t = (s - start) / ln
                cx = x + bend * t * t
                w = thick * min(t / 0.18, 1.0) * (1.0 - t) ** 0.6
                for px in range(int(cx - w - 1), int(cx + w + 2)):
                    if 1 <= px < wd - 1:
                        a = min(max(w + 0.5 - abs(px + 0.5 - cx), 0.0), 1.0) * 255
                        q = ((y0 + s) * n + x0 + k * wd + px) * 4
                        if a > atlas.p[q + 3]:
                            atlas.p[q:q + 4] = bytes((int(tone), int(tone), int(tone), int(a)))
                        atlas.set[q // 4] = 2
    edge = []
    for y in range(H // 3, H - 20):
        for x in range(2, W - 2):
            k = y * W + x
            if m.dist[k] < 0.0 and max(m.dist[k - 1], m.dist[k + 1], m.dist[k - W], m.dist[k + W]) > 0.0 and m.skin[k]:
                p = m.point(x + 0.5, y + 0.5, m.skin[k])
                # nur am äußeren Rand des Haars: Lücken zwischen den Karten am Oberkopf zählen nicht
                if (p[2] < m.c[2] + 0.012 or back) and p[1] - m.c[1] < 0.80 * m.skin[k] and not ear(p) and max(m.dist[min(max(y + j, 0), H - 1) * W + (x + i) % W] for i in range(-14, 15, 7) for j in range(-14, 15, 7)) > 0.009:
                    edge.append((x, y, p))
    rnd.shuffle(edge)
    used = []
    for x, y, p in edge:
        if any(norm(sub(p, q)) < 0.0046 for q in used):
            continue
        # Richtung nach außen: Gefälle des Abstands über einige Felder gemittelt
        gx = sum(m.dist[(y + j) * W + (x + i) % W] * i for i in range(-6, 7) for j in range(-6, 7) if 0 <= y + j < H)
        gy = sum(m.dist[(y + j) * W + (x + i) % W] * j for i in range(-6, 7) for j in range(-6, 7) if 0 <= y + j < H)
        c = math.cos(((y + 0.5) / H - 0.5) * math.pi)
        l = math.hypot(gx, gy)
        if l < 1e-6:
            continue
        used.append(p)
        sl = rnd.uniform(-0.30, 0.30)
        gx, gy = (gx * math.cos(sl) - gy * math.sin(sl)) / l, (gx * math.sin(sl) + gy * math.cos(sl)) / l
        cell = 0.105 * math.pi / H
        pts = []
        for d in (-0.015, -0.003, rnd.uniform(0.005, 0.010)):
            u, v = x + 0.5 + gx * d / cell / max(c, 0.2), y + 0.5 + gy * d / cell
            k = min(max(int(v), 0), H - 1) * W + int(u) % W
            r = max(m.skin[k] + 0.0008, (m.hair[k] + 0.0012) if m.hair[k] else 0.0)
            if not m.skin[k]:
                r = norm(sub(p, m.c)) + 0.001
            pts.append(m.point(u, v, r))
        side = unit(cross(sub(pts[2], pts[0]), sub(p, m.c)))
        hw = rnd.uniform(0.0045, 0.0065)
        k = rnd.randrange(kinds)
        flip = rnd.random() < 0.5
        base = len(part.P)
        for i, q in enumerate(pts):
            for s in (-1, 1):
                part.P.append(add(q, mul(side, s * hw * (1.0, 0.95, 0.75)[i])))
                part.G.append({"Head": 1.0})
                part.T.append((x0 + (k + (0.02 if (s < 0) != flip else 0.98)) * wd, y0 + (0.0, 0.40, 1.0)[i] * (hg - 1)))
        for i in (0, 2):
            a, b, c_, d_ = base + i, base + i + 1, base + i + 3, base + i + 2
            part.F += [(a, b, c_, a, b, c_), (a, c_, d_, a, c_, d_)]
    part.wt = [1.0] * len(part.P)
    return len(used)
