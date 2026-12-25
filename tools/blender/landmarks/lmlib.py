"""Baukasten für die Dresdner Wahrzeichen: Wände mit Öffnungen, Gesimse, Pilaster, Säulen, Balustraden, Dächer.

Reines numpy, läuft in Blender (Backen, Export über build.py) und ohne Blender (schnelle Vorschau).
Koordinaten wie im Spiel: x rechts, y oben, z zum Betrachter, Meter, Boden des Bauwerks bei y = 0.

Wandraum (s, y, d): s läuft vom Betrachter aus gesehen von links nach rechts, d zeigt aus der Wand heraus.
Damit lassen sich dieselben Bauglieder an gerade und an gekrümmte Wände setzen (Klasse Wand).

Vertexfarbe: R = Umgebungsverdeckung (gebacken), G = Quaderfugen 0/1, B = Alter/Patina 0..1, A = Anstrahlung (gebacken).
UV in Metern: u entlang der Wand, v nach oben.
"""
import json
import math
import struct
import numpy as np

QUADER = 0.46           # Schichthöhe, gleich dem Wert im Shader landmark_stone
CREASE = math.cos(math.radians(38.0))
GROB = 0.0              # > 0: Fernstufe bauen, Glieder unterhalb dieser Größe in Metern entfallen (setzt stufen.py)
FLACH = False           # Weitstufe: Fenster liegen als Felder auf der Wand, Gitter, Rosetten und Keilsteine entfallen (setzt stufen.py)
RASTER = 3.0            # größter Eckpunktabstand langer Flächen: Verdeckung und Anstrahlung liegen in den Eckpunkten


def ear_clip(P):
    """Dreiecke eines einfachen Polygons (Liste 2D-Punkte)."""
    n = len(P)
    if n < 3:
        return []
    area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    idx = list(range(n)) if area > 0 else list(range(n))[::-1]
    out = []

    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guard = 0
    while len(idx) > 3 and guard < 5000:
        guard += 1
        hit = False
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = P[i0], P[i1], P[i2]
            if cr(a, b, c) <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                q = P[j]
                if cr(a, b, q) >= -1e-12 and cr(b, c, q) >= -1e-12 and cr(c, a, q) >= -1e-12:
                    if (abs(q[0] - a[0]) + abs(q[1] - a[1]) > 1e-9 and abs(q[0] - b[0]) + abs(q[1] - b[1]) > 1e-9
                            and abs(q[0] - c[0]) + abs(q[1] - c[1]) > 1e-9):
                        ok = False
                        break
            if ok:
                out.append((i0, i1, i2))
                idx.pop(k)
                hit = True
                break
        if not hit:
            idx.pop(0)
    if len(idx) == 3:
        out.append(tuple(idx))
    return out


def _strecken(P, tol):
    """Linienzug auf die Punkte ausdünnen, die um mehr als tol von der Geraden abweichen (Douglas und Peucker)"""
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    halt = np.zeros(len(P), bool)
    halt[0] = halt[-1] = True
    offen = [(0, len(P) - 1)]
    while offen:
        a, b = offen.pop()
        if b - a < 2:
            continue
        t = P[b] - P[a]
        l = math.hypot(*t)
        q = P[a + 1:b] - P[a]
        d = np.abs(q[:, 0] * t[1] - q[:, 1] * t[0]) / l if l > 1e-6 else np.hypot(q[:, 0], q[:, 1])
        i = int(np.argmax(d))
        if d[i] > tol:
            halt[a + 1 + i] = True
            offen += [(a, a + 1 + i), (a + 1 + i, b)]
    return P[halt]


def _ecken(r, bogen_, hoechstens, tol):
    """so viele Seiten, dass ein Kreis mit Radius r höchstens um tol vom Vieleck abweicht"""
    bogen_ = abs(bogen_)
    n = math.pi / math.acos(max(-.2, 1 - tol / max(r, 1e-6)))
    return max(2 if bogen_ < 200 else 5, min(hoechstens, int(math.ceil(n * bogen_ / 360))))


class Wand:
    """Wandabschnitt entlang einer Linie im Grundriss [(x, z), ...]; glatt = gekrümmte Wand mit weichen Normalen."""

    def __init__(self, pts, glatt=False, ds=0.55):
        self.p = np.array(pts, float)
        seg = np.diff(self.p, axis=0)
        ln = np.hypot(seg[:, 0], seg[:, 1])
        self.c = np.concatenate([[0], np.cumsum(ln)])
        self.L = float(self.c[-1])
        t = seg / ln[:, None]
        self.t = t
        self.n = np.stack([-t[:, 1], t[:, 0]], 1)
        self.glatt = glatt
        self.ds = (2.2 if FLACH else max(ds, 1.1) if GROB else ds) if glatt else 1e9
        if glatt:
            vn = np.vstack([self.n[:1], self.n[:-1] + self.n[1:], self.n[-1:]])
            self.vn = vn / np.hypot(vn[:, 0], vn[:, 1])[:, None]

    def at(self, s):
        s = np.asarray(s, float)
        i = np.clip(np.searchsorted(self.c, s, side='right') - 1, 0, len(self.t) - 1)
        f = s - self.c[i]
        pos = self.p[i] + self.t[i] * f[..., None]
        if self.glatt:
            r = np.clip(f / (self.c[i + 1] - self.c[i]), 0, 1)[..., None]
            n = self.vn[i] * (1 - r) + self.vn[i + 1] * r
            n = n / np.hypot(n[..., 0], n[..., 1])[..., None]
        else:
            n = self.n[i]
        return pos, n

    def map(self, S, Y, D, N=None):
        pos, n = self.at(S)
        q = pos + n * np.asarray(D, float)[..., None]
        V = np.stack([q[..., 0], np.asarray(Y, float), q[..., 1]], -1)
        if N is None:
            return V
        t = np.stack([n[..., 1], -n[..., 0]], -1)
        W = np.stack([N[..., 0] * t[..., 0] + N[..., 2] * n[..., 0], N[..., 1],
                      N[..., 0] * t[..., 1] + N[..., 2] * n[..., 1]], -1)
        return V, W

    def xz(self, s, d=0.0):
        p, n = self.at(np.array([s], float))
        return (float(p[0, 0] + n[0, 0] * d), float(p[0, 1] + n[0, 1] * d))

    def yaw(self, s):
        """Drehung um y, mit der eine nach -z blickende Figur aus der Wand heraus schaut."""
        _, n = self.at(np.array([s], float))
        return math.atan2(-n[0, 0], -n[0, 1])

    def teil(self, s0, s1, d=0.0):
        """Grundrisslinie zwischen s0 und s1 im Abstand d (für umlaufende Gesimse)."""
        if self.glatt:
            k = max(1, int(math.ceil((s1 - s0) / self.ds)))
            ss = [s0 + (s1 - s0) * i / k for i in range(k + 1)]
        else:
            ss = [s0] + [c for c in self.c[1:-1] if s0 < c < s1] + [s1]
        return [self.xz(s, d) for s in ss]


def bogen(cx, cz, r, a0, a1, n=24, rz=None):
    """Punkte auf Kreis/Ellipse, Winkel in Grad (0 = +x, 90 = +z)."""
    rz = r if rz is None else rz
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def weich(pts, n=8):
    """Catmull-Rom-Kurve durch die Punkte."""
    P = [np.array(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    out.append(tuple(P[-2]))
    return out


class Op:
    """Öffnung in einer Wand: rect, arch (Halbkreis über y1), seg (Stichbogen), kiel (Kielbogen), oval."""

    def __init__(self, c, w, y0, y1, kind='rect', rise=None, n=None):
        self.c, self.w, self.y0, self.y1, self.kind = c, w, y0, y1, kind
        self.a, self.b = c - w / 2, c + w / 2
        h = w / 2
        self.rise = {'rect': 0.0, 'arch': h, 'oval': 0.0}.get(kind, rise if rise else w * (0.62 if kind == 'kiel' else 0.14))
        self.n = n or {'rect': 1, 'arch': 14, 'seg': 6, 'kiel': 10, 'oval': 18}[kind]
        self.top = y1 + self.rise

    def ss(self, ds=1e9):
        if self.kind in ('arch', 'oval', 'kiel'):
            # gerade Seitenzahl, damit der Scheitel ein Eckpunkt bleibt
            th = np.linspace(0, math.pi, (min(self.n, 2 * max(2, _ecken(self.w / 2, 90, 9, .03))) if GROB else self.n) + 1)
            return self.c - self.w / 2 * np.cos(th)
        k = max(self.n, int(math.ceil(self.w / ds)))
        return np.linspace(self.a, self.b, k + 1)

    def hi(self, s):
        x = np.asarray(s, float) - self.c
        h = self.w / 2
        if self.kind == 'rect':
            return np.full_like(x, self.y1)
        if self.kind == 'arch':
            return self.y1 + np.sqrt(np.maximum(0, h * h - x * x)) * (self.rise / h)
        if self.kind == 'kiel':
            q = np.minimum(1, np.abs(x) / h)
            return self.y1 + self.rise * (.80 * np.sqrt(np.maximum(0, 1 - q * q)) + .20 * (1 - q) ** 1.6)
        if self.kind == 'seg':
            r = (h * h + self.rise ** 2) / (2 * self.rise)
            return self.y1 + self.rise - r + np.sqrt(np.maximum(0, r * r - x * x))
        m = (self.y0 + self.y1) / 2
        return m + (self.y1 - self.y0) / 2 * np.sqrt(np.maximum(0, 1 - (x / h) ** 2))

    def lo(self, s):
        if self.kind == 'oval':
            return self.y0 + self.y1 - self.hi(s)
        return np.full_like(np.asarray(s, float), self.y0)

    def contour(self, ds=1e9):
        """Umriss von links unten über den Scheitel nach rechts unten; oval geschlossen."""
        s = self.ss(ds)
        if self.kind == 'oval':
            up = [(float(a), float(b)) for a, b in zip(s, self.hi(s))]
            dn = [(float(a), float(b)) for a, b in zip(s[::-1][1:-1], self.lo(s[::-1][1:-1]))]
            return up + dn
        up = [(float(a), float(b)) for a, b in zip(s, self.hi(s))]
        return [(self.a, self.y0)] + up + [(self.b, self.y0)] 

    def half(self, y):
        """halbe lichte Breite in Höhe y"""
        h = self.w / 2
        if self.kind == 'oval':
            m, b = (self.y0 + self.y1) / 2, (self.y1 - self.y0) / 2
            return h * math.sqrt(max(0, 1 - ((y - m) / b) ** 2))
        if y <= self.y1 or self.rise <= 0:
            return h
        if self.kind in ('arch', 'kiel'):
            return h * math.sqrt(max(0, 1 - ((y - self.y1) / self.rise) ** 2))
        r = (h * h + self.rise ** 2) / (2 * self.rise)
        return math.sqrt(max(0, r * r - (y - self.y1 - self.rise + r) ** 2))


def _clean(path, closed, eps=1e-4):
    out = [path[0]]
    for p in path[1:]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    if closed and len(out) > 2 and abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) < eps:
        out.pop()
    return np.array(out, float)


def _teilen(P, closed, weite):
    """lange Strecken eines Linienzugs unterteilen"""
    out = []
    for a, b in zip(P, np.roll(P, -1, 0)) if closed else zip(P[:-1], P[1:]):
        m = max(1, int(math.ceil(math.hypot(*(b - a)) / weite)))
        out += [a + (b - a) * i / m for i in range(m)]
    return np.array(out if closed else out + [P[-1]], float)


class Geo:
    vorhang = None        # True: Scheiben bekommen eine Kennung, ein Teil der Fenster Vorhänge; False: nur die Kennung (Kirchen, Türme)

    def __init__(self):
        self.ch = {}            # (gruppe, material) -> Liste von Teilnetzen
        self.inst = []          # (figur, pos, yaw, scale, gruppe)
        self.col = []           # Kollisionsdreiecke
        self.figmat = {}
        self.age, self.ash, self.grp = 0.35, 0.0, 'main'
        self.uvs = 1.0          # Maßstab der Quader (2 = halb so große Steine)

    # ---------- Grundlage
    def add(self, mat, V, N, UV, F, age=None, ash=None, uvo=(0, 0)):
        V, N, UV, F = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(UV, float).reshape(-1, 2), np.asarray(F, int).reshape(-1, 3)
        if not len(F):
            return
        C = np.empty((len(V), 4))
        C[:, 0] = 1.0
        C[:, 1] = self.ash if ash is None else ash
        C[:, 2] = self.age if age is None else age
        C[:, 3] = 1.0
        self.ch.setdefault((self.grp, mat), []).append((V, N, UV * self.uvs + np.array(uvo), C, F))

    def grid(self, mat, V, N, UV, **k):
        """regelmäßiges Netz [i, j]"""
        a, b = V.shape[:2]
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')
        q = (i * b + j).ravel()
        F = np.concatenate([np.stack([q, q + b, q + b + 1], 1), np.stack([q, q + b + 1, q + 1], 1)])
        self.add(mat, V, N, UV, F, **k)

    def poly(self, mat, pts, uv=None, n=None, **k):
        """ebenes Vieleck im Raum"""
        P = np.array(pts, float)
        if n is None:
            n = np.zeros(3)
            for i in range(len(P)):
                n += np.cross(P[i], P[(i + 1) % len(P)])
            n = n / (np.linalg.norm(n) + 1e-12)
        n = np.array(n, float)
        n = n / (np.linalg.norm(n) + 1e-12)
        ax = np.cross([0, 1, 0], n)
        ax = np.array([1.0, 0, 0]) if np.linalg.norm(ax) < 1e-3 else ax / np.linalg.norm(ax)
        ay = np.cross(n, ax)
        q = np.stack([P @ ax, P @ ay], 1)
        F = ear_clip([tuple(a) for a in q])
        self.add(mat, P, np.repeat(n[None], len(P), 0), q if uv is None else uv, F, **k)

    def dach(self, mat, pts, **k):
        """Dachfläche: wie poly, Normale immer nach oben, v läuft in Falllinie"""
        P = np.array(pts, float)
        n = np.zeros(3)
        for i in range(len(P)):
            n += np.cross(P[i], P[(i + 1) % len(P)])
        n = n / (np.linalg.norm(n) + 1e-12)
        self.poly(mat, pts, n=n if n[1] >= 0 else -n, **k)

    # ---------- Wandflächen
    def rect(self, w, s0, s1, y0, y1, d=0.0, mat='Stone', dy=1e9, **k):
        if s1 - s0 < 1e-4 or y1 - y0 < 1e-4:
            return
        a = max(1, int(math.ceil((s1 - s0) / min(w.ds, RASTER * (4 if FLACH else 1)))))
        b = max(1, int(math.ceil((y1 - y0) / min(dy, RASTER * (2 if FLACH else 1)))))
        S, Y = np.meshgrid(np.linspace(s0, s1, a + 1), np.linspace(y0, y1, b + 1), indexing='ij')
        N = np.zeros(S.shape + (3,))
        N[..., 2] = 1
        V, N = w.map(S, Y, np.full(S.shape, d), N)
        self.grid(mat, V, N, np.stack([S, Y], -1), **k)

    def between(self, w, s, ya, yb, d, mat='Stone', **k):
        """Fläche zwischen zwei Kurven ya(s) und yb(s)"""
        S = np.stack([s, s], 1)
        Y = np.stack([ya, yb], 1)
        N = np.zeros(S.shape + (3,))
        N[..., 2] = 1
        V, N = w.map(S, Y, np.full(S.shape, d), N)
        self.grid(mat, V, N, np.stack([S, Y], -1), **k)

    def panel(self, w, s0, s1, y0, y1, ops=(), d=0.0, mat='Stone', **k):
        if FLACH:
            # Fenster liegen als Felder auf der Wand (fenster), nur echte Durchgänge bleiben ausgeschnitten
            ops = [o for o in ops if not getattr(o, 'flach', False)]
        x = s0
        ops = sorted(ops, key=lambda o: o.a)
        if any(q.a < p.b - 1e-3 for p, q in zip(ops[:-1], ops[1:])):
            self._panel_gestapelt(w, s0, s1, y0, y1, ops, d, mat, **k)
            return
        for o in ops:
            self.rect(w, x, o.a, y0, y1, d, mat, **k)
            s = o.ss(w.ds)
            if o.y0 > y0 + 1e-4:
                self.between(w, s, np.full_like(s, y0), o.lo(s), d, mat, **k)
            self.between(w, s, o.hi(s), np.full_like(s, y1), d, mat, **k)
            x = o.b
        self.rect(w, x, s1, y0, y1, d, mat, **k)

    def _panel_gestapelt(self, w, s0, s1, y0, y1, ops, d, mat, **k):
        """Wandfläche mit Öffnungen übereinander: zwischen allen senkrechten Kanten eigene Streifen, darin Wand zwischen den Öffnungen.
        Ohne diesen Weg deckte die Wand der einen Öffnung die Fenster darüber und darunter zu (Treppentürme, Rathausturm)"""
        B = sorted({round(float(q), 5) for q in [s0, s1] + [e for o in ops for e in (o.a, o.b)] if s0 - 1e-6 <= q <= s1 + 1e-6})
        for u, v in zip(B[:-1], B[1:]):
            if v - u < 1e-4:
                continue
            da = sorted((o for o in ops if o.a <= u + 1e-4 and o.b >= v - 1e-4), key=lambda o: o.y0)
            if not da:
                self.rect(w, u, v, y0, y1, d, mat, **k)
                continue
            s = np.array(sorted({u, v} | {float(q) for o in da for q in o.ss(w.ds) if u + 1e-4 < q < v - 1e-4}))
            y = np.full_like(s, y0)
            for o in da:
                lo = np.maximum(o.lo(s), y)
                if (lo - y).max() > 1e-4:
                    self.between(w, s, y, lo, d, mat, **k)
                y = o.hi(s)
            if (y1 - y).max() > 1e-4:
                self.between(w, s, y, np.maximum(np.full_like(s, y1), y), d, mat, **k)

    # ---------- Profile ziehen
    def sweep(self, mat, path, prof, w=None, plane='h', closed=False, base=0.0, caps=False, smooth=True, uvk=None, uvy=False, **k):
        """Profil entlang einer Linie ziehen, Ecken auf Gehrung.
        plane 'h': Linie im Grundriss ((x, z) oder mit w: (s, d)), Profil (Ausladung, Höhe) von unten nach oben.
        plane 'v': Linie in der Wandebene (s, y), Profil (Abstand nach außen, d) von außen nach innen."""
        P = _clean(path, closed)
        if GROB:
            prof = _strecken(prof, GROB * .8)
            pq = np.asarray(prof, float)
            # schmale Leisten und Kleinteile sind aus der Ferne kleiner als ein Bildpunkt
            if np.hypot(*np.diff(pq, axis=0).T).sum() < GROB or np.ptp(P, axis=0).max() < GROB * 2:
                return
            if not closed and len(P) > 2:
                P = _strecken(P, GROB * .4)
            elif closed and len(P) > 6:
                P = np.vstack([_strecken(P[:len(P) // 2 + 1], GROB * .4)[:-1], _strecken(np.vstack([P[len(P) // 2:], P[:1]]), GROB * .4)[:-1]])
        if w is not None and w.glatt and plane == 'h':
            Q = [P[0]]
            pp = list(P) + ([P[0]] if closed else [])
            for a, b in zip(pp[:-1], pp[1:]):
                m = max(1, int(math.ceil(abs(b[0] - a[0]) / w.ds)))
                for i in range(1, m + 1):
                    Q.append(a + (b - a) * i / m)
            P = _clean(Q, closed)
        elif plane == 'h':
            P = _teilen(P, closed, RASTER * (4 if FLACH else 1.4))
        n = len(P)
        if n < 2:
            return
        segs = n if closed else n - 1
        A = P
        B = np.roll(P, -1, 0)
        t = (B - A)[:segs]
        ln = np.hypot(t[:, 0], t[:, 1])
        t = t / ln[:, None]
        nn = np.stack([-t[:, 1], t[:, 0]], 1)
        cum = np.concatenate([[0], np.cumsum(ln)])
        prev = np.array([nn[i - 1] if (closed or i > 0) else nn[0] for i in range(n)])
        nxt = np.array([nn[i] if i < segs else (nn[0] if closed else nn[-1]) for i in range(n)])
        dt = np.clip((prev * nxt).sum(1), -0.95, 1)
        m = (prev + nxt) / (1 + dt)[:, None]
        soft = dt > CREASE
        avg = prev + nxt
        avg = avg / np.maximum(1e-9, np.hypot(avg[:, 0], avg[:, 1]))[:, None]
        pr = np.array(prof, float)
        pt = np.diff(pr, axis=0)
        pl = np.hypot(pt[:, 0], pt[:, 1])
        ok = pl > 1e-6
        pn = np.stack([pt[:, 1], -pt[:, 0]], 1) / np.maximum(pl, 1e-9)[:, None]
        pc = np.concatenate([[0], np.cumsum(pl)])
        M = len(pt)
        VV, NN, UU, FF = [], [], [], []
        c = 0
        rad = np.stack([P[:, 0:1] + m[:, 0:1] * pr[None, :, 0], P[:, 1:2] + m[:, 1:2] * pr[None, :, 0]], -1)
        # springt das Profil weiter ein, als ein Vorsprung breit ist, kehrt sich die Kante um: auf einen Punkt zusammenziehen
        for _ in range(3):
            um = False
            for i in range(segs):
                i2 = (i + 1) % n
                r = ((rad[i2] - rad[i]) * t[i]).sum(1) < -1e-6
                if r.any():
                    um = True
                    rad[i, r] = rad[i2, r] = (rad[i, r] + rad[i2, r]) / 2
            if not um:
                break
        # Abdeckungen mit großem Rücksprung: an spitzen, verkröpften Ecken bleiben Punkte außerhalb der Grundlinie liegen und
        # ständen als Zipfel über dem Gesims. Solche Punkte auf die Grundlinie zurücksetzen
        if closed and plane == 'h' and n >= 3 and (pr[:, 0] < -.05).any():
            innen = float(((A - A.mean(0)) * nxt * ln[:, None]).sum()) > 0        # Normale zeigt nach außen
            for jj in np.nonzero(pr[:, 0] < -.05)[0]:
                q = rad[:, jj]
                x, y = q[:, 0:1], q[:, 1:2]
                kr = ((A[None, :, 1] > y) != (B[None, :, 1] > y))
                with np.errstate(divide='ignore', invalid='ignore'):
                    xs = A[None, :, 0] + (y - A[None, :, 1]) / (B[None, :, 1] - A[None, :, 1]) * (B[None, :, 0] - A[None, :, 0])
                drin = (kr & (x < xs)).sum(1) % 2 == 1
                weit = np.hypot(*(q - P).T) > 2.2 * abs(pr[jj, 0]) + .05
                weg = (drin != innen) | weit
                rad[weg, jj] = P[weg]
        for i in range(segs):
            i2 = (i + 1) % n
            na = avg[i] if soft[i] else nn[i]
            nb = avg[i2] if soft[i2] else nn[i]
            for j in range(M):
                if not ok[j]:
                    continue
                n0 = n1 = pn[j]
                if smooth:
                    if j > 0 and ok[j - 1] and pn[j] @ pn[j - 1] > CREASE:
                        n0 = pn[j] + pn[j - 1]
                        n0 = n0 / math.hypot(*n0)
                    if j < M - 1 and ok[j + 1] and pn[j] @ pn[j + 1] > CREASE:
                        n1 = pn[j] + pn[j + 1]
                        n1 = n1 / math.hypot(*n1)
                for (ii, un, uu) in ((i, na, cum[i]), (i2, nb, cum[i + 1])):
                    for (jj, q) in ((j, n0), (j + 1, n1)):
                        a, b = rad[ii, jj]
                        VV.append((a, b, pr[jj, 1]))
                        NN.append((un[0] * q[0], un[1] * q[0], q[1]))
                        UU.append((uu, base + pr[jj, 1] if uvy else base + pr[0, 1] + pc[jj] if uvk is None else uvk + pc[jj]))
                FF += [(c, c + 2, c + 3), (c, c + 3, c + 1)]
                c += 4
        if not VV:
            return
        VV, NN = np.array(VV), np.array(NN)
        if caps and not closed:
            tri = ear_clip([tuple(p) for p in pr])
            for ii, sgn in ((0, -1), (n - 1, 1)):
                tt = t[0] if ii == 0 else t[-1]
                b0 = len(VV)
                VV = np.vstack([VV, np.column_stack([rad[ii], pr[:, 1]])])
                NN = np.vstack([NN, np.repeat([[tt[0] * sgn, tt[1] * sgn, 0]], len(pr), 0)])
                UU += [(p[0], p[1]) for p in pr]
                FF += [(b0 + a, b0 + b, b0 + c2) for a, b, c2 in tri]
        if plane == 'h':
            if w is None:
                V = np.stack([VV[:, 0], VV[:, 2] + base, VV[:, 1]], 1)
                N = np.stack([NN[:, 0], NN[:, 2], NN[:, 1]], 1)
            else:
                V, N = w.map(VV[:, 0], VV[:, 2] + base, VV[:, 1], np.stack([NN[:, 0], NN[:, 2], NN[:, 1]], 1))
        else:
            V, N = w.map(VV[:, 0], VV[:, 1], VV[:, 2] + base, NN)
        self.add(mat, V, N, UU, FF, **k)

    # ---------- Körper
    def box(self, w, s0, s1, y0, y1, d0, d1, mat='Stone', faces='flrtb', c=0.0, **k):
        """Quader im Wandraum; c = Fase an den senkrechten Vorderkanten"""
        if s1 - s0 < 1e-4 or y1 - y0 < 1e-4:
            return
        if FLACH and mat == 'Gold' and max(s1 - s0, y1 - y0) > 1.2:
            # Turmkreuz: rundum geschlossen, auch wenn die Balken dünner als ein Bildpunkt sind
            q = [w.xz(s0, d1), w.xz(s1, d1), w.xz(s1, d0), w.xz(s0, d0)]
            for a, b in zip(q, q[1:] + q[:1]):
                v = Wand([a, b])
                self.rect(v, 0, v.L, y0, y1, 0, mat, **k)
            return
        if GROB and d1 - d0 < GROB:
            # Sprossen und flache Felder: nur die Ansichtsfläche
            if 'f' in faces and max(s1 - s0, y1 - y0) > GROB * 4 and not (FLACH and min(s1 - s0, y1 - y0) < GROB * .8):
                self.rect(w, s0, s1, y0, y1, d1, mat, **k)
            return
        c = c if c > GROB else 0.0
        pth = []
        if 'l' in faces:
            pth.append((s0, d0))
        if c > 0:
            pth += [(s0, d1 - c), (s0 + c, d1), (s1 - c, d1), (s1, d1 - c)]
        else:
            pth += [(s0, d1), (s1, d1)]
        if 'r' in faces:
            pth.append((s1, d0))
        self.sweep(mat, pth, [(0, y0), (0, y1)], w=w, smooth=False, **k)
        m = max(1, int(math.ceil((s1 - s0) / w.ds)))
        for f, y, ny in (('t', y1, 1), ('b', y0, -1)):
            if f in faces:
                S, D = np.meshgrid(np.linspace(s0, s1, m + 1), [d0, d1], indexing='ij')
                N = np.zeros(S.shape + (3,))
                N[..., 1] = ny
                V, N = w.map(S, np.full(S.shape, y), D, N)
                self.grid(mat, V, N, np.stack([S, D], -1), **k)

    def lathe(self, mat, c, prof, segs=16, a0=0.0, a1=360.0, w=None, y=0.0, sq=None, **k):
        """Drehkörper; c = (x, z) oder mit w (s, d). prof [(r, y)] von unten nach oben. sq = (sx, sz) Stauchung."""
        if GROB:
            rg = float(np.max(np.asarray(prof)[:, 0]))
            prof = _strecken(prof, GROB * .8)
            if not FLACH:
                rg = float(np.max(np.asarray(prof)[:, 0]))
            if max(rg * 2, float(np.ptp(np.asarray(prof)[:, 1]))) < GROB * 3 or rg < GROB * .2:
                return
            segs = _ecken(rg, a1 - a0, segs, GROB * .8)
        pr = np.array(prof, float)
        pt = np.diff(pr, axis=0)
        pl = np.maximum(1e-9, np.hypot(pt[:, 0], pt[:, 1]))
        pn = np.stack([pt[:, 1], -pt[:, 0]], 1) / pl[:, None]
        pc = np.concatenate([[0], np.cumsum(pl)])
        th = np.radians(np.linspace(a0, a1, segs + 1))
        cs, sn = np.cos(th), np.sin(th)
        sx, sz = sq or (1.0, 1.0)
        rm = max(0.05, float(np.max(pr[:, 0])))
        for j in range(len(pt)):
            if np.hypot(*pt[j]) < 1e-6:
                continue
            n0 = n1 = pn[j]
            if j > 0 and pn[j] @ pn[j - 1] > CREASE:
                n0 = pn[j] + pn[j - 1]
                n0 = n0 / math.hypot(*n0)
            if j < len(pt) - 1 and pn[j] @ pn[j + 1] > CREASE:
                n1 = pn[j] + pn[j + 1]
                n1 = n1 / math.hypot(*n1)
            R = pr[j:j + 2, 0]
            X = np.outer(cs, R) * sx
            Z = np.outer(sn, R) * sz
            Y = np.repeat(pr[j:j + 2, 1][None], segs + 1, 0) + y
            q = np.stack([n0, n1])
            N = np.stack([np.outer(cs, q[:, 0]) / sx, np.repeat(q[:, 1][None], segs + 1, 0), np.outer(sn, q[:, 0]) / sz], -1)
            N = N / np.linalg.norm(N, axis=-1, keepdims=True)
            UV = np.stack([np.repeat((th * rm)[:, None], 2, 1), np.repeat((pr[0, 1] + pc[j:j + 2])[None], segs + 1, 0) + y], -1)
            if w is None:
                V = np.stack([X + c[0], Y, Z + c[1]], -1)
            else:
                V, N = w.map(X + c[0], Y, Z + c[1], N)
            self.grid(mat, V, N, UV, **k)

    def scheibe(self, w, s, y, prof, segs=16, mat='Stone', sq=(1.0, 1.0), **k):
        """Drehkörper um die Wandnormale: prof [(r, d)] von außen nach innen (Rosetten, Voluten, Zifferblätter)."""
        if GROB:
            rg = float(np.max(np.asarray(prof, float)[:, 0]))
            if rg < GROB * 2:
                return
            prof = _strecken(prof, GROB * .8)
            segs = _ecken(rg, 360, segs, GROB * (.4 if FLACH else .8))
        pr = np.array(prof, float)
        th = np.linspace(0, 2 * math.pi, segs + 1)
        for j in range(len(pr) - 1):
            tq = pr[j + 1] - pr[j]
            l = math.hypot(*tq)
            if l < 1e-6:
                continue
            q = np.array([tq[1], -tq[0]]) / l
            S = s + np.outer(np.cos(th), pr[j:j + 2, 0]) * sq[0]
            Y = y + np.outer(np.sin(th), pr[j:j + 2, 0]) * sq[1]
            D = np.repeat(pr[j:j + 2, 1][None], segs + 1, 0)
            N = np.stack([np.repeat((np.cos(th) * q[0])[:, None], 2, 1), np.repeat((np.sin(th) * q[0])[:, None], 2, 1), np.full(S.shape, q[1])], -1)
            V, N = w.map(S, Y, D, N)
            self.grid(mat, V, N, np.stack([S, Y], -1), **k)

    def tube(self, mat, pts, r, segs=6, **k):
        """Rundstab entlang einer Raumlinie; r Zahl oder Liste"""
        P = np.array(pts, float)
        R = np.full(len(P), r, float) if np.isscalar(r) else np.array(r, float)
        # doppelte Punkte haben keine Richtung und ergäben ungültige Eckpunkte
        gut = np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])
        P, R = P[gut], R[gut]
        if GROB:
            # Vergoldete Stangen und Kreuze gehören zum Umriss gegen den Himmel, auch wenn sie dünner als ein Bildpunkt sind
            stange = len(P) > 1 and mat == 'Gold' and np.linalg.norm(P[-1] - P[0]) > 1.2
            if R.max() < GROB * .3 and not (FLACH and stange):
                return
            if FLACH and stange:
                R = np.maximum(R, .06)
            segs = 3
        n = len(P)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        ref = np.array([0, 1.0, 0]) if abs(T[0, 1]) < 0.9 else np.array([1.0, 0, 0])
        a = np.cross(ref, T[0])
        a /= np.linalg.norm(a)
        V, N, U = [], [], []
        cum = 0
        for i in range(n):
            a = a - T[i] * (a @ T[i])
            a /= np.linalg.norm(a)
            b = np.cross(T[i], a)
            if i:
                cum += np.linalg.norm(P[i] - P[i - 1])
            th = np.linspace(0, 2 * math.pi, segs + 1)
            nr = np.outer(np.cos(th), a) + np.outer(np.sin(th), b)
            V.append(P[i] + nr * R[i])
            N.append(nr)
            U.append(np.stack([th * R[i], np.full(segs + 1, cum)], 1))
        self.grid(mat, np.array(V), np.array(N), np.array(U), **k)

    # ---------- Bauglieder
    def leaf(self, o, out, up, h, wd, curl, mat='Stone', nu=5, nv=6, lobes=True, rueck=False, einfach=False, **k):
        """Akanthusblatt: o Fußpunkt, out/up Einheitsvektoren, Höhe h, Breite wd, Ausladung curl. rueck: auch die Rückseite bauen, für frei
        abstehende Blätter, die man von hinten oder unten sieht"""
        if GROB and not einfach:
            return
        o, out, up = np.array(o, float), np.array(out, float), np.array(up, float)
        side = np.cross(up, out)
        v = np.linspace(0, 1, nv)
        u = np.linspace(-1, 1, nu)
        U, W = np.meshgrid(u, v, indexing='ij')
        wid = wd * 0.5 * np.minimum(1.0, 0.75 + 0.5 * np.sin(np.clip(W, 0, 1) * math.pi * 0.9)) * np.where(W > 0.8, 1 - (W - 0.8) * 2.6, 1)
        if lobes:
            wid = wid * (1 - 0.16 * (np.abs(U) > 0.9) * (np.arange(nv) % 2))
        dep = curl * (0.12 + 0.88 * W ** 3.2) + curl * 0.22 * (1 - U * U)
        hh = h * np.where(W < 0.86, W, 0.86 - (W - 0.86) * 0.9)
        V = o + side * (U * wid)[..., None] + out * dep[..., None] + up * hh[..., None]
        gu = np.gradient(V, axis=0)
        gv = np.gradient(V, axis=1)
        N = np.cross(gu, gv)
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
        if (N[nu // 2, 1] @ out) < 0:
            N = -N
        self.grid(mat, V, N, np.stack([U * wd * .5, W * h], -1), **k)
        if rueck:
            self.grid(mat, V - N * .002, -N, np.stack([U * wd * .5, W * h], -1), **k)

    def capital(self, w, s, y0, h, wd, p, mat='Stone', full=True, rund=False, **k):
        """Kompositkapitell. Pilaster: Breite wd, Vorsprung p. rund: Dreiviertelsäule mit Radius wd/2, Achse bei d = p."""
        k.setdefault('ash', 0.0)
        if FLACH and max(wd, h) < 1.6:
            return
        r = wd / 2
        if rund:
            bell = [(r * 1.0, y0), (r * 1.10, y0 + .02 * h), (r * 1.10, y0 + .07 * h), (r * .98, y0 + .09 * h), (r * .98, y0 + .55 * h), (r * 1.18, y0 + .84 * h)]
            self.lathe(mat, (s, p), bell, 14, w=w, **k)
            front = p + r
        else:
            pth = [(s - r, 0), (s - r, p), (s + r, p), (s + r, 0)]
            self.sweep(mat, pth, [(0, y0), (.045 * wd, y0 + .02 * h), (.045 * wd, y0 + .07 * h), (-.01, y0 + .09 * h), (-.01, y0 + .55 * h), (.10 * wd, y0 + .84 * h)], w=w, **k)
            front = p
        e = wd * .17
        # Abakus mit eingezogener Vorderseite
        ya, yb = y0 + .86 * h, y0 + h
        q = [(s - r - e, 0 if not rund else p), (s - r - e, front + e), (s - r * .55, front + e * .55), (s, front + e * .42), (s + r * .55, front + e * .55), (s + r + e, front + e), (s + r + e, 0 if not rund else p)]
        if rund:
            q = [(s - r - e, p - r)] + q[1:-1] + [(s + r + e, p - r)]
        self.sweep(mat, q, [(-wd * .5, ya), (0, ya), (.0, ya + (yb - ya) * .45), (.03 * wd, ya + (yb - ya) * .55), (.03 * wd, yb), (-wd * .5, yb)], w=w, smooth=False, **k)
        if not full or (GROB and not getattr(self, 'blatt_grob', False)):
            return
        if GROB:
            # Auf Wunsch des Bauwerks: wenige schlichte Blätter und Schnecken, damit das Kapitell beim Stufenwechsel nicht kahl wird
            fr = p + r if rund else p
            for f, hh, cu in ((-.36, .40, .16), (0, .40, .16), (.36, .40, .16), (-.18, .64, .20), (.18, .64, .20)):
                pos, n = w.at(np.array([s + f * wd], float))
                n = n[0]
                pw = pos[0] + n * (p + math.sqrt(max(0.0, r * r - (f * wd) ** 2)) * .97 if rund else p)
                self.leaf((pw[0], y0 + .09 * h, pw[1]), np.array([n[0], 0, n[1]]), np.array([0, 1.0, 0]), h * hh, wd * .36, wd * cu, mat, nu=3, nv=4, lobes=False, einfach=True, **k)
            for sg in (-1, 1):
                m = s + sg * (r + e * .35)
                self.box(w, m - .13 * wd, m + .13 * wd, y0 + .60 * h, ya, fr - .10 * wd, fr + e * .6, mat, faces='flrb', **k)
            return
        # Blattkränze
        up = np.array([0, 1.0, 0])

        def put(ss, dd, os, od, hh, ww, cu, yy):
            pos, n = w.at(np.array([ss], float))
            n = n[0]
            t = np.array([n[1], -n[0]])
            out = np.array([t[0] * os + n[0] * od, 0, t[1] * os + n[1] * od])
            pw = pos[0] + n * dd
            self.leaf((pw[0], yy, pw[1]), out, up, hh, ww, cu, mat, **k)
        yl = y0 + .09 * h
        if rund:
            for ang in range(-80, 81, 40):
                a = math.radians(ang)
                put(s + math.sin(a) * r * .97, p + math.cos(a) * r * .97, math.sin(a), math.cos(a), h * .36, wd * .40, wd * .17, yl)
            for ang in range(-60, 61, 40):
                a = math.radians(ang)
                put(s + math.sin(a) * r * .97, p + math.cos(a) * r * .97, math.sin(a), math.cos(a), h * .60, wd * .36, wd * .20, yl)
        else:
            for f in (-.34, 0, .34):
                put(s + f * wd, p, 0, 1, h * .36, wd * .36, wd * .16, yl)
            for f in (-.5, -.17, .17, .5):
                put(s + f * wd * .98, p - (0.02 if abs(f) > .4 else 0), 0, 1, h * .60, wd * .34, wd * .19, yl)
            if p > .12:
                for sg in (-1, 1):
                    put(s + sg * r, p * .5, sg, 0, h * .45, min(p, wd * .4), wd * .15, yl)
        # Eckvoluten
        rv = wd * .17
        for sg in (-1, 1):
            cs, cy, cd = s + sg * (r + e * .35), y0 + .74 * h, front + e * .35
            self.scheibe(w, cs, cy, [(rv, cd - .14 * wd), (rv, cd + .02 * wd), (rv * .72, cd + .02 * wd), (rv * .6, cd - .02 * wd), (rv * .34, cd + .03 * wd), (0, cd + .05 * wd)], 12, mat, **k)
        self.scheibe(w, s, y0 + .92 * h, [(wd * .12, front), (wd * .11, front + e * .8), (0, front + e)], 8, mat, **k)

    BASE = [(.0, 0), (.13, 0), (.13, .26), (.115, .28), (.125, .36), (.125, .46), (.09, .54), (.055, .58), (.05, .68), (.075, .74), (.075, .86), (.035, .95), (0, 1)]

    def pilaster(self, w, s, wd, p, y0, y1, hb=None, hc=None, mat='Stone', cap=True, full=True, uv=1.0, **k):
        """Pilaster mit attischer Basis und Kompositkapitell"""
        hb = wd * .5 if hb is None else hb
        hc = wd * 1.15 if hc is None else hc
        r = wd / 2
        c = min(.03, wd * .04)
        pth = [(s - r, 0), (s - r, p), (s + r, p), (s + r, 0)]
        kb = dict(k)
        kb['ash'] = 0.0
        self.sweep(mat, pth, [(a * wd, y0 + b * hb) for a, b in self.BASE[1:]], w=w, **kb)
        pt2 = [(s - r, 0), (s - r, p - c), (s - r + c, p), (s + r - c, p), (s + r, p - c), (s + r, 0)]
        self.sweep(mat, pt2, [(0, y0 + hb), (0, y1 - hc)], w=w, **k)
        if cap:
            self.capital(w, s, y1 - hc, hc, wd, p, mat, full, **kb)

    def column(self, c, r, y0, y1, w=None, mat='Stone', hb=None, hc=None, segs=18, cap=True, full=True, trommel=1.15, a0=0.0, a1=360.0, **k):
        """Säule mit Entasis; c = (s, d) bei w, sonst (x, z) (dann runde Kapitelle ohne Blattwerk).
        kap = eigenes Alter des Kapitells, das am Zwinger schwarz verkrustet ist, während der Schaft hell bleibt"""
        kap = k.pop('kap', None)
        hb = r * 1.0 if hb is None else hb
        hc = r * 2.3 if hc is None else hc
        kb = dict(k)
        kb['ash'] = 0.0
        self.lathe(mat, c, [(r + a * 2 * r, y0 + b * hb) for a, b in self.BASE[1:]], segs, a0, a1, w=w, **kb)
        ys = np.linspace(0, 1, 7)
        H = y1 - hc - y0 - hb
        old = self.uvs
        prof = [(r * (1 - .14 * t ** 2.2), y0 + hb + H * t) for t in ys]
        self.uvs = old * QUADER / trommel       # Säulentrommeln statt Mauerquader
        self.tr = getattr(self, 'tr', 0) + 1
        k = dict(k, uvo=(self.tr * 3.7, self.tr * 11 * QUADER))    # jede Säule bekommt andere Steine
        self.lathe(mat, c, prof, segs, a0, a1, w=w, **k)
        self.uvs = old
        if not cap:
            return
        if w is not None:
            if kap is not None:
                kb['age'] = kap
            self.capital(w, c[0], y1 - hc, hc, r * 1.74, c[1], mat, full, rund=True, **kb)

    def baluster(self, x, z, y0, h, r=.10, segs=8, mat='Stone', **k):
        pr = [(.80, 0), (.80, .07), (.52, .12), (.92, .24), (1.0, .33), (.86, .45), (.50, .62), (.42, .74), (.60, .80), (.48, .85), (.80, .92), (.80, 1)]
        self.lathe(mat, (x, z), [(a * r, y0 + b * h) for a, b in pr], segs, **k)

    def balustrade(self, w, s0, s1, y0, h=1.05, dep=.34, d=0.0, step=.36, mat='Stone', r=.095, eck=7, **k):
        """Balustrade zwischen zwei Pfosten: Sockelband, Docken, Handlauf"""
        k.setdefault('ash', 0.0)
        if FLACH:
            # Docken verdecken rund die Hälfte des Felds: ein Band mit derselben Steinmenge, darüber frei der Handlauf
            for ya, yb in ((y0, y0 + h * .5), (y0 + h * .8, y0 + h)):
                self.rect(w, s0, s1, ya, yb, d + dep / 2, mat, **k)
                r_ = Wand([w.xz(s1, d - dep / 2), w.xz(s0, d - dep / 2)]) if not w.glatt else None
                if r_:
                    self.rect(r_, 0, r_.L, ya, yb, 0, mat, **k)
            return
        hb, ht = h * .16, h * .17
        a, b = d - dep / 2, d + dep / 2
        # Sockel und Handlauf als umlaufende Profile (vorn und hinten)
        for (ya, yb, o) in ((y0, y0 + hb, 0.0), (y0 + h - ht, y0 + h, .05)):
            pr = [(0, ya), (o, ya + (yb - ya) * .35), (o, yb - .02), (o - .02, yb)] if o else [(0, ya), (0, yb - .02), (-.02, yb)]
            self.sweep(mat, [(s0, b), (s1, b)], pr, w=w, **k)
            self.sweep(mat, [(s1, a), (s0, a)], pr, w=w, **k)
            self.box(w, s0, s1, ya, yb, a - o + .02, b + o - .02, mat, faces='tb', **k)
            for q, e in ((s0, -1), (s1, 1)):                # Stirnflächen, wo kein Pfosten anschließt
                x, z = w.xz(q, a - o)
                x2, z2 = w.xz(q, b + o)
                nx, nz = z2 - z, x - x2
                m = e * (1 if nx * (w.xz(s1)[0] - w.xz(s0)[0]) + nz * (w.xz(s1)[1] - w.xz(s0)[1]) > 0 else -1) / max(1e-9, math.hypot(nx, nz))
                self.poly(mat, [(x, ya, z), (x2, ya, z2), (x2, yb, z2), (x, yb, z)], n=(nx * m, 0, nz * m), **k)
        L = s1 - s0
        n = max(1, int(round(L / step)))
        g0 = self.grp
        for grp, sg in (('nah', eck), ('fern', 4)):
            self.grp = grp
            for i in range(n):
                x, z = w.xz(s0 + L * (i + .5) / n, d)
                if sg == 4:
                    self.lathe(mat, (x, z), [(r * .75, y0 + hb), (r * .85, y0 + h * .4), (r * .55, y0 + h - ht)], 4, **k)
                else:
                    self.baluster(x, z, y0 + hb, h - hb - ht, r, sg, mat, **k)
        self.grp = g0

    def pfosten(self, w, s, wd, y0, h=1.05, dep=.5, d=0.0, mat='Stone', **k):
        """Postament in der Balustrade, trägt oft eine Figur"""
        k.setdefault('ash', 0.0)
        a, b = s - wd / 2, s + wd / 2
        pth = [(a, d - dep / 2), (a, d + dep / 2), (b, d + dep / 2), (b, d - dep / 2)]
        self.sweep(mat, pth, [(.05, y0), (.05, y0 + h * .15), (.0, y0 + h * .19), (0, y0 + h * .80), (.05, y0 + h * .86), (.07, y0 + h * .97), (.05, y0 + h)], w=w, closed=True, **k)
        self.box(w, a - .05, b + .05, y0, y0 + h, d - dep / 2 - .05, d + dep / 2 + .05, mat, faces='tb', **k)

    def untersicht(self, w, vor, y, mat='Stone', oben=False, **k):
        """Unterseite weit vorspringender Verkröpfungen [(s, Breite, Vorsprung)], etwa über frei stehenden Säulen. Sonst sieht man ins Hohle.
        oben: stattdessen die Oberseite, wenn das Geschoss darüber zurückspringt"""
        k.setdefault('ash', 0.0)
        for s, b, d in vor:
            if d > .5:
                ss = np.linspace(max(0, s - b / 2), min(w.L, s + b / 2), 7 if w.glatt else 2)
                self.poly(mat, [(x, y, z) for x, z in [w.xz(q, -.05) for q in ss] + [w.xz(q, d) for q in ss[::-1]]], n=(0, 1 if oben else -1, 0), **k)

    def fig(self, name, x, y, z, yaw, scale=1.0, mat=None):
        if mat:
            self.figmat[len(self.inst)] = mat       # Werkstoff dieser Figur, sonst Sandstein
        self.inst.append((name, (x, y, z), yaw, scale))

    # ---------- Fenster
    def glasflaeche(self, w, op, s, d, glas):
        """Scheibe einer Öffnung. landmark_glas.gdshader liest daraus Fenster und Lage: Alter = Kennung (0 = keine, untere Hälfte ohne Vorhänge), Fugenwert = Höhe
        im Fenster von 0 bis 1. Andere Werkstoffe (Holztüren, bemalte Tafeln) bleiben ohne beides"""
        lo, hi = op.lo(s), op.hi(s)
        if self.vorhang is None or not str(glas).startswith('Glass'):
            self.between(w, s, lo, hi, d, glas, age=0, ash=0)
            return
        y0, h = float(np.min(lo)), max(float(np.max(hi) - np.min(lo)), .1)
        kenn = (.51 if self.vorhang else .02) + .46 * ((op.c * 7.31 + op.y0 * 3.17 + op.w * 1.7 + w.xz(op.c)[0] * 1.13) * .6180339 % 1.0)
        self.between(w, s, lo, hi, d, glas, age=kenn, ash=np.stack([(lo - y0) / h, (hi - y0) / h], 1).ravel())

    def fenster(self, w, op, dep=.45, d=0.0, frame=None, mat='Stone', glas='Glass', cols=3, rows=5, bar=.035, rahmen=.09, holz='Frame', sill=True, **k):
        """Laibung, Glas, Rahmen, Sprossen; frame = Faschenprofil [(o, d)] von außen nach innen"""
        cl = op.kind == 'oval'
        kk = dict(k)
        kk.setdefault('ash', 0.0)
        if FLACH and glas is None and op.w > 1.2:
            # Durchfahrten und offene Arkaden bleiben offen: dahinter liegen Himmel oder Schatten, eine glatte Wand fiele auf
            self.sweep(mat, op.contour(w.ds), [(0, d), (0, d - dep)], w=w, plane='v', closed=cl, **kk)
            return
        if FLACH:
            op.flach = True
            rand = max([q[0] for q in frame], default=0) if frame else 0
            if rand > .12:
                a = Op(op.c, op.w + 2 * rand, op.y0 - (rand if cl else 0), op.y1 + (0 if op.kind == 'arch' else rand), op.kind)
                s = a.ss(w.ds)
                self.between(w, s, a.lo(s), a.hi(s), d + .04, mat, **kk)
            if glas is not None:
                s = op.ss(w.ds)
                self.glasflaeche(w, op, s, d + .08, glas)
            return
        cn = op.contour(w.ds)
        if frame:
            self.sweep(mat, cn, list(frame) + [(0, -dep)], w=w, plane='v', closed=cl, base=d, caps=not cl, **kk)
        else:
            self.sweep(mat, cn, [(0, 0), (0, -dep)], w=w, plane='v', closed=cl, base=d, **kk)
        if not cl:
            S = np.linspace(op.a, op.b, max(2, int(math.ceil(op.w / w.ds)) + 1))
            SS, DD = np.meshgrid(S, [d, d - dep], indexing='ij')
            N = np.zeros(SS.shape + (3,))
            N[..., 1] = 1
            V, N = w.map(SS, np.full(SS.shape, op.y0), DD, N)
            self.grid(mat, V, N, np.stack([SS, DD], -1), **kk)
        if glas is None:
            return
        s = op.ss(w.ds)
        self.glasflaeche(w, op, s, d - dep + .02, glas)
        if holz is None:
            return
        zz = d - dep + .02
        self.sweep(holz, cn if cl else cn, [(0, .05), (-rahmen, .05), (-rahmen, 0)], w=w, plane='v', closed=cl, base=zz, age=0, ash=0)
        if not cl:
            self.box(w, op.a, op.b, op.y0, op.y0 + rahmen, zz, zz + .05, holz, faces='ft', age=0, ash=0)
        for i in range(1, cols):
            x = op.a + op.w * i / cols
            b2 = bar * (1.7 if cols % 2 == 0 and i == cols // 2 else 1)
            self.box(w, x - b2 / 2, x + b2 / 2, float(op.lo(x)), float(op.hi(x)), zz, zz + .035, holz, faces='flr', age=0, ash=0)
        y1 = op.top if op.kind != 'oval' else op.y1
        for j in range(1, rows):
            y = op.y0 + (y1 - op.y0) * j / rows
            hw = op.half(y)
            if hw > .1:
                self.box(w, op.c - hw, op.c + hw, y - bar / 2, y + bar / 2, zz, zz + .035, holz, faces='ftb', age=0, ash=0)

    def nische(self, w, op, dep, d=0.0, mat='Stone', segs=10, kalotte=None, **k):
        """halbrunde Nische mit Kalotte (op: arch)"""
        r = op.w / 2
        segs = min(segs, 5) if GROB else segs
        a = np.linspace(0, math.pi, segs + 1)
        S = op.c - r * np.cos(a)
        Dd = d - dep * np.sin(a)
        ns = np.stack([np.cos(a), np.zeros_like(a), np.sin(a)], 1)
        ys = np.array([op.y0, op.y1])
        SS = np.repeat(S[:, None], 2, 1)
        N = np.repeat(ns[:, None], 2, 1)
        V, N2 = w.map(SS, np.repeat(ys[None], segs + 1, 0), np.repeat(Dd[:, None], 2, 1), N)
        self.grid(mat, V, N2, np.stack([np.repeat((a * r)[:, None], 2, 1), np.repeat(ys[None], segs + 1, 0)], -1), **k)
        b = np.linspace(0, math.pi / 2, 4 if GROB else 7)
        A, B = np.meshgrid(a, b, indexing='ij')
        V, N2 = w.map(op.c - r * np.cos(A) * np.cos(B), op.y1 + r * np.sin(B), d - dep * np.sin(A) * np.cos(B),
                      np.stack([np.cos(A) * np.cos(B), -np.sin(B), np.sin(A) * np.cos(B)], -1))
        # kalotte: eigenes Material mit Bild über die ganze Wölbung (u 0..1 quer, v 0..1 zum Scheitel)
        self.grid(kalotte or mat, V, N2, np.stack([A / math.pi, B / (math.pi / 2)], -1) if kalotte else np.stack([A * r, op.y1 + B * r], -1), **k)
        self.poly(mat, [(x, op.y0, z) for x, z in [w.xz(s, dd) for s, dd in zip(S, Dd)]], n=(0, 1, 0), **k)

    # ---------- Kollision
    def kol(self, ring, y0, y1):
        """Kollisionswand entlang eines geschlossenen Grundrisses plus Deckel"""
        P = [tuple(p) for p in ring]
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
            self.col += [q[0], q[1], q[2], q[0], q[2], q[3]]
        for t in ear_clip(P):
            self.col += [(P[i][0], y1, P[i][1]) for i in t]

    def boden(self, ring, y):
        """begehbare ebene Fläche: Physik genau auf der sichtbaren Oberfläche"""
        P = [tuple(p) for p in ring]
        for t in ear_clip(P):
            self.col += [(P[i][0], y, P[i][1]) for i in t]

    def band(self, a, ya, b, yb):
        """Physikstreifen zwischen zwei gleich langen geschlossenen Ringen (Schrägen, Mauerkronen)"""
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            q = [(a[i][0], ya, a[i][1]), (a[j][0], ya, a[j][1]), (b[j][0], yb, b[j][1]), (b[i][0], yb, b[i][1])]
            self.col += [q[0], q[1], q[2], q[0], q[2], q[3]]

    # ---------- Abschluss
    def merge(self):
        """-> {(gruppe, material): (V, N, UV, C, F)} mit verschweißten Eckpunkten und einheitlichem Umlaufsinn"""
        out = {}
        for key, L in self.ch.items():
            off = 0
            Vs, Ns, Us, Cs, Fs = [], [], [], [], []
            for V, N, U, C, F in L:
                Vs.append(V); Ns.append(N); Us.append(U); Cs.append(C); Fs.append(F + off)
                off += len(V)
            V, N, U, C, F = map(np.concatenate, (Vs, Ns, Us, Cs, Fs))
            out[key] = weld(V, N, U, C, F)
        return out


def weld(V, N, U, C, F):
    N = N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
    k = np.concatenate([np.round(V * 2000), np.round(N * 60), np.round(U * 500), np.round(C * 100)], 1).astype(np.int64)
    kv = np.ascontiguousarray(k).view(np.dtype((np.void, k.dtype.itemsize * k.shape[1]))).ravel()
    _, first, inv = np.unique(kv, return_index=True, return_inverse=True)
    V, N, U, C, F = V[first], N[first], U[first], C[first], inv.reshape(-1)[F]
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    g = np.cross(b - a, c - a)
    ar = np.linalg.norm(g, axis=1)
    keep = (ar > 1e-8) & (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    F, g = F[keep], g[keep]
    s = np.einsum('ij,ij->i', g, N[F[:, 0]] + N[F[:, 1]] + N[F[:, 2]])
    fl = s < 0
    F[fl] = F[fl][:, [0, 2, 1]]
    return V, N, U, C, F


def chunks(V, N, U, C, F, key):
    """Netz nach einem Schlüssel je Dreieck aufteilen"""
    out = {}
    for q in np.unique(key):
        f = F[key == q]
        u, inv = np.unique(f, return_inverse=True)
        out[int(q)] = (V[u], N[u], U[u], C[u], inv.reshape(-1, 3))
    return out


def write_glb(path, nodes, meshes, extras=None, stoffe=None):
    """nodes: [(name, mesh, (x, y, z), yaw, scale)], meshes: {name: [(material, V, N, U, C, F)]}"""
    buf = bytearray()
    views, accs, mats, jm, mi = [], [], [], [], {}
    midx = {}

    def acc(a, ct, ty, target, norm=False):
        while len(buf) % 4:
            buf.append(0)
        b = a.tobytes()
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(b), "target": target})
        buf.extend(b)
        d = {"bufferView": len(views) - 1, "componentType": ct, "count": len(a) if ty != 'SCALAR' else a.size, "type": ty}
        if norm:
            d["normalized"] = True
        if ty == 'VEC3' and target == 34962 and a.dtype == np.float32:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(d)
        return len(accs) - 1
    for nm, surf in meshes.items():
        pr = []
        for m, V, N, U, C, F in surf:
            if m not in midx:
                midx[m] = len(mats)
                mats.append({"name": m, "pbrMetallicRoughness": (stoffe or {}).get(m) or {"baseColorFactor": [.6, .55, .45, 1], "metallicFactor": 0, "roughnessFactor": .9}})
            at = {"POSITION": acc(V.astype(np.float32), 5126, 'VEC3', 34962)}
            kurz = len(V) < 65535                          # halbiert die Eckenliste kleiner Stücke
            if N is not None:
                at["NORMAL"] = acc(N.astype(np.float32), 5126, 'VEC3', 34962)
                at["TEXCOORD_0"] = acc(U.astype(np.float32), 5126, 'VEC2', 34962)
                at["COLOR_0"] = acc(np.clip(np.round(C * 255), 0, 255).astype(np.uint8), 5121, 'VEC4', 34962, True)
            pr.append({"attributes": at, "indices": acc(F.astype(np.uint16 if kurz else np.uint32).ravel(), 5123 if kurz else 5125, 'SCALAR', 34963), "material": midx[m]})
        mi[nm] = len(jm)
        jm.append({"name": nm, "primitives": pr})
    jn = []
    for nm, me, p, yaw, sc in nodes:
        d = {"name": nm}
        if me is not None:                                 # ohne Netz: nur ein Platz, den das Spiel selbst besetzt
            d["mesh"] = mi[me]
        if any(abs(q) > 1e-6 for q in p):
            d["translation"] = [round(float(q), 4) for q in p]
        if abs(yaw) > 1e-6:
            d["rotation"] = [0, math.sin(yaw / 2), 0, math.cos(yaw / 2)]
        if abs(sc - 1) > 1e-6:
            d["scale"] = [sc] * 3
        jn.append(d)
    js = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(jn)))}], "nodes": jn, "meshes": jm,
          "materials": mats, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    if extras:
        js["asset"]["extras"] = extras
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    while len(buf) % 4:
        buf.append(0)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack('<II', len(j), 0x4E4F534A) + j)
        f.write(struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))


# ---------- gemeinsame Gliederung barocker Fassaden
def s_bei(w, x, z):
    """Lauflänge der Stelle auf der Wand, die (x, z) am nächsten liegt"""
    ss = np.linspace(0, w.L, 600)
    p, _ = w.at(ss)
    return float(ss[np.argmin((p[:, 0] - x) ** 2 + (p[:, 1] - z) ** 2)])


def spiegel(pts):
    """an der Längsachse gespiegelter Wandverlauf (Laufrichtung bleibt außen herum gleich)"""
    return [(-x, z) for x, z in reversed(pts)]


def kropf(w, vor, s0=0.0, s1=None, d=0.0):
    """Grundrisslinie der Wand mit Verkröpfungen vor = [(s Mitte, Breite, Vorsprung)] als Weltpunkte"""
    s1 = w.L if s1 is None else s1
    out, x = [], s0
    for s, wd, p in sorted(vor):
        a, b = max(s0, s - wd / 2), min(s1, s + wd / 2)
        if b <= a:
            continue
        if a > x + .02:
            out += w.teil(x, a, d)
        out += w.teil(a, b, d + p)
        x = b
    if x < s1 - .02:
        out += w.teil(x, s1, d)
    if vor and out:
        # Endet ein Teilstück fast genau an einer Vorlage, fehlte deren Seitenfläche: die Linie kehrt dort bis auf die Wand zurück
        v = sorted(vor)
        a, b = v[0][0] - v[0][1] / 2, v[-1][0] + v[-1][1] / 2
        if abs(s0) > 1e-6 and -1e-6 <= a - s0 <= .02:
            out = [w.xz(a, d)] + out
        if abs(s1 - w.L) > 1e-6 and -1e-6 <= s1 - b <= .02:
            out = out + [w.xz(b, d)]
    return out


def profil_gebaelk(y0, y1, aus, fries=True, sicht=.30):
    """Gebälk: Architrav (zwei Faszien), Fries, Kranzgesims mit Ausladung aus; sicht = Untersicht nach innen.
    Ohne sie sieht man an verkröpften Gebälken rund um die Kapitelle von unten ins Hohle"""
    h = y1 - y0
    a, f = y0 + .30 * h, y0 + .58 * h
    k = y1 - f
    return ([(-sicht, y0)] if sicht else []) + [(.0, y0), (.04, y0), (.04, y0 + .13 * h), (.09, y0 + .14 * h), (.09, a - .05 * h), (.17, a - .015 * h), (.17, a), (.03, a + .004 * h),
            (.03, f), (.10, f + .06 * k), (.14, f + .20 * k), (.30 * aus, f + .24 * k), (.36 * aus, f + .40 * k), (.78 * aus, f + .44 * k), (.78 * aus, f + .64 * k),
            (.86 * aus, f + .70 * k), (.96 * aus, f + .86 * k), (aus, f + .90 * k), (aus, y1 - .02), (aus - .04, y1), (-.3, y1 + .06)]


def haube(g, w, s, y, br, art='seg', rise=.38, dick=.30, aus=.42, mat='Stone', **k):
    """Verdachung über einem Fenster: Stichbogen, Dreieck oder gerade, mit seitlich abgekröpften Enden"""
    k.setdefault('ash', 0.0)
    a, b = s - br / 2, s + br / 2
    if art == 'seg':
        h = br / 2
        r = (h * h + rise * rise) / (2 * rise)
        xs = np.linspace(-h, h, 11)
        pth = [(s + x, y + rise - r + math.sqrt(r * r - x * x)) for x in xs]
    elif art == 'drei':
        pth = [(a, y), (s, y + rise), (b, y)]
    elif art == 'schweif':
        t = np.linspace(-1, 1, 17)
        pth = [(s + q * br / 2, y + rise * (math.cos(q * math.pi) * .5 + .5) ** 1.3) for q in t]
    else:
        pth = [(a, y), (b, y)]
    pr = [(dick, 0), (dick, aus), (dick * .72, aus), (dick * .60, aus * .80), (dick * .34, aus * .66), (dick * .30, aus * .34), (0, aus * .24), (0, 0)]
    g.sweep(mat, pth, pr, w=w, plane='v', caps=True, **k)
    # Oberseite schließt die Wand ab: liegt im Profil (erste Kante)


def konsole(g, w, s, y0, y1, br, aus, mat='Stone', **k):
    """Volutenkonsole unter Verdachungen und Balkonen"""
    if FLACH and max(y1 - y0, aus) < 1.2:
        return
    k.setdefault('ash', 0.0)
    h = y1 - y0
    pr = [(0, y0), (.25 * aus, y0 + .02 * h), (.42 * aus, y0 + .10 * h), (.40 * aus, y0 + .22 * h), (.30 * aus, y0 + .40 * h), (.42 * aus, y0 + .62 * h),
          (.82 * aus, y0 + .74 * h), (aus, y0 + .88 * h), (aus, y1), (0, y1)]
    a, b = s - br / 2, s + br / 2
    g.sweep(mat, [(a, 0), (b, 0)], pr, w=w, caps=True, **k)


def rustika(g, w, s, wd, y0, y1, d, tief=.05, mat='Bossen', h=QUADER, faces='lr', **k):
    """Wandvorlage aus Bossenquadern: Schichten im Raster der Shaderfugen, jede Schicht ringsum gefast"""
    a, b = s - wd / 2, s + wd / 2
    pth = ([(a, 0)] if 'l' in faces else []) + [(a, d), (b, d)] + ([(b, 0)] if 'r' in faces else [])
    k0 = int(math.floor(y0 / h + 1e-6))
    pr = []
    u = y0
    while u < y1 - .02:
        o = min(y1, (k0 + 1) * h)
        # zu schmale Reste gehören zur Nachbarschicht, sonst klafft oben oder unten ein Spalt
        o = y1 if y1 - o < .18 else o
        if o - u > .18 or o == y1:
            pr += [(-tief, u), (-tief, u + .018), (-.012, u + .05), (0, u + .085), (0, o - .085), (-.012, o - .05), (-tief, o - .018), (-tief, o)]
            u = o
        k0 += 1
    g.sweep(mat, pth, pr, w=w, uvy=True, ash=1.0, **k)


def keilsteine(g, w, op, breit=.7, d=.15, n=11, schluss=.25, mat='Bossen', d0=0.0, **k):
    """Bogen aus einzelnen Keilsteinen, der Schlussstein ragt um 'schluss' weiter hervor"""
    if FLACH and op.w < 5:
        return
    r = op.w / 2
    k.setdefault('ash', 0.0)
    for i in range(n):
        m = i == n // 2
        a0, a1 = math.pi * i / n + .012, math.pi * (i + 1) / n - .012
        ra, dd = r + breit * (1.28 if m else 1.0), d + (schluss if m else 0) + (.02 if i % 2 else 0)
        P = lambda f, q: (op.c - (r + (ra - r) * q) * math.cos(a0 + (a1 - a0) * f), op.y1 + (r + (ra - r) * q) * math.sin(a0 + (a1 - a0) * f))
        # im Uhrzeigersinn: außen von links nach rechts, innen zurück
        ring = [P(0, 0), P(0, 1), P(.5, 1), P(1, 1), P(1, 0), P(.5, 0)]
        g.sweep(mat, ring, [(0, d0 - .02), (0, d0 + dd - .05), (-.015, d0 + dd - .018), (-.05, d0 + dd)], w=w, plane='v', closed=True, **k)
        inn = [P(.5 + (f - .5) * (1 - .10 / max(.12, (a1 - a0) * (r + (ra - r) * q))), .5 + (q - .5) * (1 - .10 / (ra - r))) for f, q in ((0, 0), (0, 1), (.5, 1), (1, 1), (1, 0), (.5, 0))]
        V, N = w.map(np.array([p[0] for p in inn]), np.array([p[1] for p in inn]), np.full(6, d0 + dd), np.repeat([[0, 0, 1.0]], 6, 0))
        g.add(mat, V, N, np.array(inn), [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)], **k)


def strahl(P, a, c):
    """entferntester Schnitt des Strahls von c unter dem Winkel a (0 = +x, 90 Grad = +z) mit dem Vieleck P"""
    d, best = np.array([math.cos(a), math.sin(a)]), 0
    c = np.array(c, float)
    for i in range(len(P)):
        p, q = np.array(P[i]) - c, np.array(P[(i + 1) % len(P)]) - c
        e = q - p
        det = -d[0] * e[1] + d[1] * e[0]
        if abs(det) < 1e-9:
            continue
        t, u = (-p[0] * e[1] + p[1] * e[0]) / det, (d[0] * p[1] - d[1] * p[0]) / det
        if t > 0 and -1e-9 <= u <= 1 + 1e-9:
            best = max(best, t)
    return c + d * best


def strahlerring(ring, abstand=11.0, weite=9.0, y=.4, watt=9000.0, nah=3.2):
    """Bodenstrahler rund um einen geschlossenen Umriss: ein äußerer Kranz für die Fläche, ein innerer für das Streiflicht"""
    w = Wand(list(ring) + [ring[0]])
    out = []
    n = max(3, int(w.L / weite))
    for i in range(n):
        x, z = w.xz((i + .5) * w.L / n, abstand)
        out.append(((x, y, z), watt))
        if nah:
            x, z = w.xz(i * w.L / n, nah)
            out.append(((x, y, z), watt * .09))
    return out


# ---------- Türme
def achteck(a, b=None, c=(0.0, 0.0)):
    """Achteck mit Stirnseiten im Abstand a und halber Stirnbreite b (ohne b regelmäßig), Laufrichtung wie bei Wand"""
    b = a * math.tan(math.pi / 8) if b is None else b
    return [(c[0] + x, c[1] + z) for x, z in ((-b, a), (b, a), (a, b), (a, -b), (b, -a), (-b, -a), (-a, -b), (-a, b))]


def seiten(P):
    return [Wand([P[i], P[(i + 1) % len(P)]]) for i in range(len(P))]


def zifferblatt(g, w, s, y, R, d, blatt, ziffern, ring=None, zeit=(1.9, 7.4)):
    """plastisches Zifferblatt: Scheibe, Stundenstriche, Zeiger; zeit = Winkel der Zeiger in Grad/30 (Stunden)"""
    K = dict(age=0, ash=0)
    g.scheibe(w, s, y, [(R, d), (0, d + .001)], 40, blatt, **K)
    if ring:
        g.scheibe(w, s, y, [(R, d + .012), (R * .66, d + .013)], 40, ring, **K)
    g.scheibe(w, s, y, [(R + .10, d - .1), (R + .10, d + .06), (R + .02, d + .09), (R - .02, d + .02)], 40, ziffern, **K)

    def strich(a, r0, r1, b, dd):
        c, q = math.sin(a), math.cos(a)
        S = [s + c * r0 - q * b, s + c * r0 + q * b, s + c * r1 + q * b, s + c * r1 - q * b]
        Y = [y + q * r0 + c * b, y + q * r0 - c * b, y + q * r1 - c * b, y + q * r1 + c * b]
        V, N = w.map(np.array(S), np.array(Y), np.full(4, dd), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add(ziffern, V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **K)
    for i in range(12):
        strich(math.radians(30 * i), R * .74, R * .93, R * (.045 if i % 3 == 0 else .025), d + .03)
    strich(math.radians(30 * zeit[0]), -R * .12, R * .52, R * .045, d + .06)
    strich(math.radians(30 * zeit[1]), -R * .15, R * .80, R * .03, d + .08)
