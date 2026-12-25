"""Grundform der Lkw-Fahrerhäuser (Frontlenker) mit derselben Schnittstelle wie cars_shape.Shape.

Das Fahrerhaus ist eine einzige umlaufende Fläche „wall“ (a = Umfangsmaß ab Bugmitte über Ecke und Tür bis zur Mitte der
Rückwand, v = Bogenmaß nach oben, bis zum Dachansatz gleich der Höhe) und darauf das Dach „cab“ (x, d). Der Grundriss ist
stetig gekrümmt: Seine Richtung wird geglättet und dann aufsummiert, deshalb laufen Spiegelungen ohne Knick um die Ecken.
Dadurch bleiben Fugen, Leuchten, Grill, Kennzeichen und Verdeckung aus cars_parts.py und cars_skin.py unverändert nutzbar.

Koordinaten wie dort: (x nach rechts, d ab Fahrzeugspitze nach hinten, z nach oben), nur die Hälfte x >= 0.
"""
from __future__ import annotations

import math

import numpy as np

import cars_skin as K
from cars_skin import P2


class Kabine:
    """spec: W, H, Lc (Länge des Fahrerhauses), wb, fo, L, rw, rf/rr (Eckradien vorn und hinten), bow (Wölbung der Front in m),
    front = [(z, d)] Kontur der Bugmitte, tum = [(z, Faktor)] Einzug der Seiten, z1 (Dachansatz), roof = (vorn, Seite, hinten)
    Einzug der Dachrundung, low = Unterkante des Stoßfängers, step_low = unterste Stufe, arch_gap; wahlweise steps (Höhen der Stufen),
    door_top, wipers und die Vorgaben unten. floor wird berechnet: Unterkante hinter dem Radlauf."""

    # Bauteile, die Builder abfragt und die ein Lkw nicht hat
    crease, dome, clad, chrome_trim, roof_black = (), 0.0, 0.0, False, False
    # Innenraum: Bodenhöhe (sonst knapp über dem Radlauf), Abstand der Verkleidung zur Außenbreite, Vorderkante der Ablage
    # über der Scheibe, Schlafplatz
    zf, trim, shelf, sleeper = None, 0.070, 0.40, False

    def __init__(self, spec, hi=True):
        self.__dict__.update(spec)
        self.hi = hi
        self.Wn = 1.88                                           # Entwurfsmaße gelten unverkleinert
        self.yf = self.wb / 2 + self.fo
        self.axles = (self.fo, self.fo + self.wb)
        self.Ra = self.rw + self.arch_gap
        self.zca = self.rw + 0.01
        self.xw = self.W / 2 - self.trim
        self._outline()
        self._height()
        self.sheets = {}
        self._sheets()

    # ---- Grundriss ---------------------------------------------------------------------------------
    def _outline(self):
        """Grundriss in halber Höhe: Richtungswinkel über der Bogenlänge, geglättet und aufsummiert"""
        st, sig = 0.001, 0.022
        half = self.W / 2
        tb = 2.0 * self.bow / max(half - self.rf, 0.1)           # Endwinkel des flachen Frontbogens
        l0, l2, l4 = half - self.rf, self.Lc - self.rf - self.rr, half - self.rr
        c1, c3 = self.rf * (math.pi / 2 - tb), self.rr * math.pi / 2
        for _ in range(12):
            s1 = l0
            s2 = s1 + c1
            s3 = s2 + l2
            s4 = s3 + c3
            s5 = s4 + l4
            s = np.arange(-0.2, s5 + 0.2, st)
            th = np.interp(s, [-s1, 0, s1, s2, s3, s4, s5], [-tb, 0, tb, math.pi / 2, math.pi / 2, math.pi, math.pi])
            th = K.smooth(th, sig / st)
            x = np.cumsum(np.cos(th)) * st
            d = np.cumsum(np.sin(th)) * st
            i0 = int(np.argmin(np.abs(s)))
            x, d = x - x[i0], d - d[i0]
            wide, end = float(x.max()), float(d[s <= s5].max())
            back = float(np.interp(s5, s, x))
            l0 += half - wide
            l2 += self.Lc - end
            l4 += back
        self.A = s5
        self.a_front, self.a_corner, self.a_rear = s1, s2, s3    # Ende der Front, Anfang und Ende der Seite
        self._s, self._x, self._d = s, x, d
        self.a_corner_d = float(np.interp(s2, s, d))             # Tiefe, in der die gerade Seite beginnt
        m = (s >= 0) & (s <= s3 + 0.5 * c3)
        dd = np.maximum.accumulate(d[m]) + np.arange(m.sum()) * 1e-9
        self._ad, self._aa = dd, s[m]

    def a_of_D(self, D):
        """Umfangsmaß zu einer Tiefe im senkrechten Grundriss (ohne Neigung der Front)"""
        return np.interp(D, self._ad, self._aa)

    def plan(self, a):
        """Grundriss an der Stelle a -> (x, D), an beiden Enden gespiegelt fortgesetzt"""
        a = np.asarray(a, float)
        b = np.abs(a)
        over = b > self.A
        b = np.where(over, 2 * self.A - b, b)
        x, d = np.interp(b, self._s, self._x), np.interp(b, self._s, self._d)
        return np.where((a < 0) ^ over, -x, x), d

    # ---- Höhe --------------------------------------------------------------------------------------
    def _height(self):
        """v -> Höhe z, Einzug i (0..1) der Dachrundung; Front- und Seitenkontur über z"""
        st, sig = 0.001, 0.020
        rise = self.H - self.crown - self.z1
        n = rise * math.pi / 2
        for _ in range(10):
            v = np.arange(self.low - 0.4, self.z1 + n + 0.3, st)
            ph = np.clip((v - self.z1 - 2.5 * sig) / max(n - 5 * sig, 0.05), 0, 1) * math.pi / 2
            ph = K.smooth(ph, sig / st)
            z = np.cumsum(np.cos(ph)) * st
            z += self.low - np.interp(self.low, v, z)
            i = np.cumsum(np.sin(ph)) * st
            top = float(np.interp(self.z1 + n, v, z))
            n += (self.H - self.crown - top) * 1.2
        self.vmax = self.z1 + n
        i -= np.interp(self.z1, v, i)
        i = np.maximum(i, 0) / float(np.interp(self.vmax, v, i))
        self.ztop = self.H - self.crown
        self._v, self._z, self._i = v, z, i
        zz = [p[0] for p in self.front]
        self._f = K.table(self.front, min(zz), max(zz), 0.030)
        self._t = K.table(self.tum, self.tum[0][0], self.tum[-1][0], 0.040)

    def v_of_z(self, z):
        k = self._v <= self.vmax
        return np.interp(z, self._z[k], self._v[k])

    def levels(self, v):
        """-> z, Tiefe der Bugmitte, Tiefe der Rückwand, Breitenfaktor"""
        z, i = np.interp(v, self._v, self._z), np.interp(v, self._v, self._i)
        rf, rs, rr = self.roof
        zc = np.minimum(z, self.front[-1][0])
        return z, self._f(zc) + rf * i, self.Lc - rr * i, self._t(np.minimum(z, self.tum[-1][0])) - 2 * rs * i / self.W

    def wall(self, uv):
        uv = np.asarray(uv, float)
        x, D = self.plan(uv[:, 0])
        z, f, r, k = self.levels(uv[:, 1])
        return np.stack([x * k, f + (r - f) * D / self.Lc, z], 1)

    def cab(self, uv):
        uv = np.asarray(uv, float)
        d = K.seg_dist(np.stack([np.abs(uv[:, 0]), uv[:, 1]], 1), self._rim[:-1], self._rim[1:])
        ins = K.inside(self._rim_full, uv)
        return np.stack([uv[:, 0], uv[:, 1], self.ztop + self.crown * np.where(ins, K.sm(0.0, 0.45, d), 0.0)], 1)

    # ---- Flächen -----------------------------------------------------------------------------------
    def _stops(self):
        """Stützstellen am Umfang: an den Ecken eng, dazwischen höchstens eine Netzweite"""
        w, c = (0.040, 0.013) if self.hi else (0.150, 0.070)
        q = [np.linspace(0, self.a_front, int(self.a_front / w) + 2), np.linspace(self.a_front, self.a_corner, int((self.a_corner - self.a_front) / c) + 2),
             np.linspace(self.a_corner, self.a_rear, int((self.a_rear - self.a_corner) / w) + 2)]
        c3 = self.rr * math.pi / 2
        e = self.a_rear + c3
        q += [np.linspace(self.a_rear - 0.03, e + 0.03, 12 if self.hi else 4), np.linspace(e + 0.03, self.A, int((self.A - e) / w) + 2)]
        q = np.unique(np.round(np.concatenate(q), 5))
        return q[np.concatenate([[True], np.diff(q) > 0.003])]

    def arch(self, n=40):
        """Radlauf im Seitenblech, von vorn unten über den Scheitel bis zum waagerechten Rand -> (d, z)"""
        ph = np.linspace(math.asin(np.clip((self.step_low - self.zca) / self.Ra, -1, 1)), math.pi / 2, n)
        return np.stack([self.fo - self.Ra * np.cos(ph), self.zca + self.Ra * np.sin(ph)], 1)

    def _sheets(self):
        f = 1.0 if self.hi else 2.1
        aa = self._stops()
        top = np.stack([aa, np.full(len(aa), self.vmax)], 1)
        W = self.wall(top)
        W[0, 0] = W[-1, 0] = 0.0
        self._rim = W[:, :2]
        self._rim_full = np.vstack([W[:, :2], (W[:, :2] * [-1, 1])[::-1]])
        ar = self.arch(40 if self.hi else 9)
        a1 = float(self.uv("side", [ar[0]])[1][0, 0])
        lo = [[a, self.low] for a in aa if a < a1 - 0.05]
        # hinter der Stoßfängerecke bis zum Radlauf liegt die Unterkante auf Höhe der untersten Stufe
        lo = [[a, self.low + (self.step_low - self.low) * float(K.sm(self.a_front, self.a_corner, a))] for a, _ in lo]
        lo += [list(q) for q in self.uv("side", ar)[1]]
        fl = float(self.zca + self.Ra)
        self.floor = fl
        self.zf = self.zf or fl + 0.045
        lo += [[a, fl] for a in aa if a > lo[-1][0] + 0.02]
        self.rim_low = np.array(lo)
        ref = lambda uv: np.concatenate([(self.wall(uv)[:, :2] - [0.0, self.Lc / 2]) * [1.0, 1.0], np.interp(uv[:, 1], self._v, self._i)[:, None] * 2.0], 1)
        w = K.Sheet("wall", self.wall, ref, np.vstack([self.rim_low, top[::-1]]), du=0.085 * f, dv=0.055 * f)
        if self.hi:
            # Punktreihen in den engen Rundungen: vordere und hintere Ecke, Dachkante
            c3 = self.rr * math.pi / 2
            ca = aa[(aa > self.a_front - 0.02) & (aa < self.a_corner + 0.02)][::2]
            cb = aa[(aa > self.a_rear - 0.04) & (aa < self.a_rear + c3 + 0.04)]
            vv = np.arange(self.low + 0.01, self.vmax - 0.02, 0.055)
            vr = np.linspace(self.z1 + 0.02, self.vmax - 0.012, 11)
            R = [np.stack([np.repeat(q, len(vv)), np.tile(vv, len(q))], 1) for q in (ca, cb)]
            R = [q[q[:, 1] < self.z1] for q in R]
            R.append(np.stack([np.tile(aa, len(vr)), np.repeat(vr, len(aa))], 1))
            w.rows = np.concatenate(R)
            w.band = lambda uv: ((uv[:, 0] > self.a_front - 0.03) & (uv[:, 0] < self.a_corner + 0.03)) | (np.abs(uv[:, 0] - self.a_rear - c3 / 2) < c3 / 2 + 0.05) | (uv[:, 1] > self.z1)
        self.sheets["wall"] = w
        up = lambda uv: np.tile([0.0, 0.0, 1.0], (len(uv), 1))
        self.sheets["cab"] = K.Sheet("cab", self.cab, up, self._rim, du=0.09 * f, dv=0.09 * f)

    # ---- Entwurfsmaße ------------------------------------------------------------------------------
    def uv(self, where, pts):
        """front: (Umfangsmaß ab Mitte, z); skin: (Tiefe im Grundriss, z), folgt der Neigung der Front (Tür, A-Säule);
        side: (d, z) wahre Tiefe; back: (x, z) auf der Rückwand; top: (x, d) auf dem Dach; wall: unverändert."""
        p = P2(pts)
        if where == "wall":
            return "wall", p
        if where == "top":
            return "cab", p
        v = self.v_of_z(p[:, 1])
        if where == "front":
            return "wall", np.stack([p[:, 0], v], 1)
        if where == "skin":
            return "wall", np.stack([self.a_of_D(p[:, 0]), v], 1)
        if where == "side":
            _z, f, r, _k = self.levels(v)
            return "wall", np.stack([self.a_of_D((p[:, 0] - f) / (r - f) * self.Lc), v], 1)
        if where == "back":
            return "wall", np.stack([self.A - p[:, 0], v], 1)
        raise KeyError(where)

    def at(self, where, u, v):
        """Punkt und Normale (Blender-Koordinaten) an einer Entwurfsstelle; rear = Ebene des Kennzeichenträgers am Heck"""
        if where == "rear":
            return np.array([u, self.yf - self.d_plate, v]), np.array([0.0, -1.0, 0.0])
        nm, p = self.uv(where, [(u, v)])
        sh = self.sheets[nm]
        q, n = sh.func(p)[0], sh.normal(p)[0]
        return np.array([q[0], self.yf - q[1], q[2]]), np.array([n[0], -n[1], n[2]])

    def frame(self, where, u, v):
        p, n = self.at(where, u, v)
        r = np.cross([0, 0, 1.0], n)
        r /= max(np.linalg.norm(r), 1e-9)
        return p, r, np.cross(n, r), n
