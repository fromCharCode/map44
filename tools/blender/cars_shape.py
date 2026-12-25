"""Pkw-Karosserie als stetige Flächen (siehe cars_skin.py): Grundform aus den Maßen der Entwürfe in cars_build.py
und die Werkzeuge der Entwürfe (Fugen, Leuchten, Grill, Scheiben, Anbauteile)."""
from __future__ import annotations

import math

import numpy as np

import cars_skin as K
from cars_skin import P2, curve, offset, resample, ribbon, rounded, sm

DEFAULTS = dict(
    gc=0.17, arch_gap=0.045, flare=0.018, rail_drop=0.075, rc=0.03, Rs=0.45, Rn=0.55, nn=2.8, Rt=0.5, nt=3.2,
    ws_pow=1.25, rw_pow=1.3, ws_bow=0.09, rw_bow=0.06, tuck=0.05, barrel=0.012, belt_in=0.035, bx=0.10, bz=0.07,
    nose_lean=((0.0, 0.085), (0.16, 0.022), (0.36, 0.0), (0.62, 0.004), (0.86, 0.022), (1.0, 0.045)),
    tail_lean=((0.0, 0.10), (0.18, 0.030), (0.40, 0.0), (0.62, 0.006), (0.86, 0.020), (1.0, 0.034)),
    nbx=0.17, nbz=0.075, tbx=0.075, tbz=0.05, crease=None, sill_line=None, bump_f=None, bump_r=None, dome=0.010,
    clad=0.0, pano=None, roof_black=False, chrome_trim=False, rear_glass=True, seat_rows=2, cargo=False, seat_lift=0.0, cabin="grund",
)
TH = math.radians(48.0)
ST, CT = math.sin(TH), math.cos(TH)


def bmp(s):
    """0 für s <= 0, Anstieg mit Knick, Höchstwert 1 bei s = 1, läuft weich aus: Lichtkante mit Hohlkehle darunter"""
    s = np.maximum(s, 0.0)
    return s * np.exp(1.0 - s)


class Shape:
    def __init__(self, spec, hi=True):
        self.__dict__.update(DEFAULTS)
        self.__dict__.update(spec)
        self.hi = hi
        self.Wn = self.W
        self.Wb = self.W - 2 * self.flare
        self.yf = self.wb / 2 + self.fo
        self.axles = (self.fo, self.fo + self.wb)
        self.Ra = self.rw + self.arch_gap
        self.zca = self.rw + 0.01
        L = self.L
        T = lambda p, s=0.06: K.table(p, 0.0, L, s)
        self.f_belt, self.f_roof, self.f_low = T(self.belt), T(self.roof, 0.05), T(self.low)
        self.f_taper, self.f_tum, self.f_cr = T(self.taper), T(self.tumble), T(self.crown)
        self._outline()
        self._cabin()
        self.x_well = self.track / 2 - self.tw / 2 - 0.09
        self.sheets = {}
        self._sheets()

    # ---- Grundriss --------------------------------------------------------------------------------
    def _outline(self):
        n = 240
        th = np.linspace(0, math.pi / 2, n)
        dn = self.Rn * (1 - np.cos(th) ** (2 / self.nn))
        dt = self.L - self.Rt * (1 - np.cos(th) ** (2 / self.nt))
        d = np.concatenate([dn, np.linspace(self.Rn, self.L - self.Rt, 600)[1:-1], dt[::-1]])
        t0 = np.clip(1 - d / self.Rn, 0, 1)
        t1 = np.clip(1 - (self.L - d) / self.Rt, 0, 1)
        pl = np.where(d < self.Rn, (1 - t0 ** self.nn) ** (1 / self.nn), np.where(d > self.L - self.Rt, np.maximum(1 - t1 ** self.nt, 0) ** (1 / self.nt), 1.0))
        x = 0.5 * self.Wb * self.f_taper(d) * pl
        x[0] = x[-1] = 0.0
        a = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(d)))])
        step = 0.004
        au = np.linspace(0, a[-1], int(a[-1] / step))
        xu, du = np.interp(au, a, x), np.interp(au, a, d)
        s = 0.02 / step
        # an der Mittelachse gespiegelt glätten, damit Bug und Heck ohne Spitze durchlaufen
        m = 60
        xe = np.concatenate([-xu[1:m][::-1], xu, -xu[-m:-1][::-1]])
        de = np.concatenate([du[1:m][::-1], du, du[-m:-1][::-1]])
        xu, du = K.smooth(xe, s)[m - 1:-(m - 1)], K.smooth(de, s)[m - 1:-(m - 1)]
        xu[0] = xu[-1] = 0.0
        a = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xu), np.diff(du)))])
        self.oa, self.ox, self.od = a, xu, du
        tx, td = np.gradient(xu, a), np.gradient(du, a)
        ln = np.hypot(tx, td)
        self.onx, self.ond = td / ln, -tx / ln
        self.onx[0] = self.onx[-1] = 0.0
        self.ond[0], self.ond[-1] = -1.0, 1.0
        self.A = a[-1]
        # Naht zwischen Band und Haube/Fensterband
        off = self._wall_off_top(a)
        self.sx = np.maximum(xu + self.onx * off, 0.0)
        self.sd = du + self.ond * off
        self.sz = self._deck_base(self.sx, self.sd)

    def P(self, a):
        g = lambda t: np.interp(a, self.oa, t)
        x, d, nx, nd = g(self.ox), g(self.od), g(self.onx), g(self.ond)
        ln = np.hypot(nx, nd)
        return x, d, nx / ln, nd / ln

    def weights(self, nd):
        wf, wr = sm(0.30, 0.92, -nd), sm(0.30, 0.92, nd)
        return 1 - wf - wr, wf, wr

    def a_of_d(self, d):
        return np.interp(d, self.od, self.oa)

    def d_of_a(self, a):
        return np.interp(a, self.oa, self.od)

    def zb(self, a):
        return np.interp(a, self.oa, self.sz)

    def zl(self, a):
        return self.f_low(self.d_of_a(a))

    # ---- umlaufendes Band --------------------------------------------------------------------------
    def _shoulder(self, a, nd):
        ws, wf, wr = self.weights(nd)
        return ws * self.bx + wf * self.nbx + wr * self.tbx, ws * self.bz + wf * self.nbz + wr * self.tbz

    def _lean(self, nd, t):
        ws, wf, wr = self.weights(nd)
        q = lambda pts: np.interp(t, *self._lt[pts])
        if not hasattr(self, "_lt"):
            self._lt = {}
        for nm in ("nose_lean", "tail_lean"):
            if nm not in self._lt:
                f = K.table(getattr(self, nm), 0.0, 1.0, 0.035, 0.004)
                xs = np.linspace(-0.2, 1.3, 400)
                self._lt[nm] = (xs, f(xs))
        return wf * q("nose_lean") + wr * q("tail_lean")

    def _wall_off_top(self, a):
        nd = np.interp(a, self.oa, self.ond)
        bx, _ = self._shoulder(a, nd)
        return -bx * (1 - CT) - self._lean(nd, 1.0)

    def wall(self, uv):
        a, z = uv[:, 0], uv[:, 1]
        # über die Mittelachse hinaus gespiegelt (für Ableitungen am Rand)
        sg = np.where(a < 0, -1.0, np.where(a > self.A, -1.0, 1.0))
        a = np.where(a < 0, -a, np.where(a > self.A, 2 * self.A - a, a))
        x, d, nx, nd = self.P(a)
        ws, wf, wr = self.weights(nd)
        zl, zb = self.f_low(d), self.zb(a)
        bx, bz = self._shoulder(a, nd)
        zs = zb - bz * ST
        t = (z - zl) / np.maximum(zb - zl, 0.05)
        zw = zl + 0.52 * (zs - zl)
        lowv = np.clip((zw - z) / np.maximum(zw - zl, 0.05), 0, 1.4)
        upv = np.clip((z - zw) / np.maximum(zs - zw, 0.05), 0, 1.6)
        side = -self.tuck * lowv ** 2.3 - self.barrel * upv ** 2
        off = ws * side - self._lean(nd, t)
        s = np.clip((z - zs) / bz, 0.0, 0.995)
        off -= bx * (1 - np.sqrt(1 - s * s))
        # Radläufe: weich ausgestellt, schmale Lippe an der Kante
        for dc in self.axles:
            rho = np.hypot(d - dc, z - self.zca)
            e = np.maximum(rho - self.Ra, 0.0)
            off += ws * self.flare * np.exp(-(e / 0.085) ** 2)
            if self.clad <= 0:
                off += ws * 0.0035 * (1 - sm(0.018, 0.026, e))
        # Lichtkanten
        for c in (self.crease or ()):
            zc = c["f"](d)
            env = sm(c["d0"], c["d0"] + c.get("fade", 0.35), d) * (1 - sm(c["d1"] - c.get("fade", 0.35), c["d1"], d))
            off -= 0.72 * c["t"] * bmp((zc - z) / c["h"]) * env * ws
        for w, b in ((wf, self.bump_f), (wr, self.bump_r)):
            for c in (b or ()):
                # Stoßfänger tritt unterhalb der Linie vor: Absatz mit kleinem Sims
                zc = c["z"] + c.get("rise", 0.0) * (x / (0.5 * self.Wb)) ** 2
                off += w * c["t"] * (1 - sm(-c["h"], c["h"], z - zc))
        return np.stack([(x + nx * off) * sg, d + nd * off, z], 1)

    # ---- Haube / Heckdeckel ------------------------------------------------------------------------
    def _deck_base(self, x, d):
        xw = 0.5 * self.Wb * self.f_taper(d) - self.belt_in
        return self.f_belt(d) + self.f_cr(d) * (1 - np.clip(np.abs(x) / xw, 0, 1) ** 2.3)

    def deck(self, uv):
        x, d = np.abs(uv[:, 0]), uv[:, 1]
        q = np.stack([x, d], 1)
        # Abstand zur Naht: die Schulterrundung läuft auf der Haube weiter
        A, B = self._seam[:-1], self._seam[1:]
        e = K.seg_dist(q, A, B)
        r2 = ((q[:, None] - self._seam_c[None]) ** 2).sum(2)
        bx = self._seam_b[np.argmin(r2, 1), 0]
        # Rundungshöhe nach Abstand gewichtet: Beim nächsten Nahtpunkt allein springt die Haube um über einen Zentimeter,
        # sobald statt der Nase die Seite näher liegt
        w = 1.0 / (r2 + 1e-7) ** 2
        bz = (w * self._seam_b[None, :, 1]).sum(1) / w.sum(1)
        ins = K.inside(self._deckpoly, q)
        e = np.where(ins, e, -e)
        c = np.clip(CT - e / bx, 0.0, 0.999)
        h = bz * (np.sqrt(1 - c * c) - ST)
        z = self._deck_base(x, d) + h
        if self.dome and self.dome > 0:                       # Sicken der Motorhaube
            t = np.clip((d - 0.12) / max(self.d_cowl - 0.12, 0.1), 0, 1)
            xc = self.xdome(d)
            z = z + self.dome * (1 - np.exp(-np.maximum(xc - x, 0) / 0.055)) * sm(0.05, 0.45, t) * (d < self.L / 2)
        return np.stack([uv[:, 0], d, z], 1)

    def xdome(self, d):
        t = np.clip((d - 0.12) / max(self.d_cowl - 0.12, 0.1), 0, 1)
        return self.Wn * (0.235 + 0.135 * t ** 0.8)

    # ---- Kabine ------------------------------------------------------------------------------------
    def _u(self, q):
        t = np.clip((q - self.d_cowl) / (self.d_head - self.d_cowl), 0, 1)
        a = 1 - (1 - t) ** self.ws_pow
        t = np.clip((self.d_bl - q) / (self.d_bl - self.d_rend), 0, 1)
        b = 1 - (1 - t) ** self.rw_pow
        return np.minimum(a, b)

    def _cabin(self):
        q = np.arange(self.d_cowl, self.d_bl + 1e-6, 0.004)
        st = 0.004
        u = self._u(q)
        a = self.a_of_d(q)
        xb = np.interp(q, self.sd[self._mono()], self.sx[self._mono()])
        zb = np.interp(q, self.sd[self._mono()], self.sz[self._mono()])
        rf = self.f_roof(q)
        xr = xb - self.f_tum(q) - 0.022
        zr = rf - self.rc - 0.028
        u = K.smooth(np.concatenate([-u[1:40][::-1], u, -u[-40:-1][::-1]]), 0.026 / st)[39:-39]
        self.cq, self.cu = q, u
        self.cxe = (1 - u) * (xb - 0.004) + u * xr
        self.cze = (1 - u) * (zb + 0.001) + u * zr
        self.cxb, self.czb = xb, zb
        # Scheitel: Dachmitte bzw. Haubenhöhe an der Scheibenwurzel
        self.czc = (1 - u) * (zb + self.f_cr(q) + 0.012) + u * rf
        self.cbow = self.ws_bow * (1 - sm(self.d_head, self.d_head + 0.45, q)) - self.rw_bow * sm(self.d_rend - 0.4, self.d_rend, q)
        dc = q - self.cbow
        self.cl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(dc), np.diff(self.czc)))])
        self.CL = self.cl[-1]

    def _mono(self):
        # Bereich der Naht, in dem d streng wächst
        return slice(np.argmin(np.abs(self.oa - 0.3)), np.argmin(np.abs(self.oa - (self.A - 0.3))))

    def l_of_q(self, q):
        return np.interp(q, self.cq, self.cl)

    def q_of_l(self, l):
        return np.interp(l, self.cl, self.cq)

    def cab(self, uv):
        x, l = np.abs(uv[:, 0]), uv[:, 1]
        lc = np.clip(l, 0, self.CL)
        g = lambda t: np.interp(lc, self.cl, t)
        q, xe, ze, zc, bow, u = self.q_of_l(lc), g(self.cxe), g(self.cze), g(self.czc), g(self.cbow), g(self.cu)
        # über die Enden hinaus geradlinig fortsetzen
        for sgn, e0, e1 in ((l < 0, 0, 1), (l > self.CL, -1, -2)):
            if np.any(sgn):
                k = (l[sgn] - lc[sgn]) / (self.cl[e0] - self.cl[e1]) * 1.0
                q[sgn] += k * (self.cq[e0] - self.cq[e1])
                ze[sgn] += k * (self.cze[e0] - self.cze[e1])
                zc[sgn] += k * (self.czc[e0] - self.czc[e1])
        s = np.clip(x / xe, 0, 1.2)
        # Rundung zum Dachholm: Viertelellipse ab 45°, danach flache Wölbung
        rx, rz = 0.075 * u + 0.02, 0.055 * u + 0.006
        e = np.maximum(xe - x, -0.3 * rx)
        c = np.clip(0.707 - e / rx, 0.0, 0.98)
        h = rz * (np.sqrt(1 - c * c) - 0.707)
        full = zc - ze - rz * 0.293
        z = ze + h + full * (1 - np.minimum(s, 1.0) ** 2.4)
        d = q - bow * (1 - np.minimum(s, 1.0) ** 2.2)
        return np.stack([uv[:, 0], d, z], 1)

    def side(self, uv):
        q, z = uv[:, 0], uv[:, 1]
        qc = np.clip(q, self.d_cowl, self.d_bl)
        g = lambda t: np.interp(qc, self.cq, t)
        xb, xe, zb, ze, u = g(self.cxb), g(self.cxe), g(self.czb), g(self.cze), g(self.cu)
        H = np.maximum(ze - zb, 0.004)
        v = np.clip((z - zb) / H, -0.2, 1.2)
        rh = np.minimum(0.055, 0.4 * H)
        rho = 0.026 * np.clip(H / 0.12, 0, 1)
        x = xb - (xb - xe - rho) * v - rho * np.clip((z - ze + rh) / rh, 0, 1.4) ** 2
        x = x + 0.014 * np.clip(H / 0.3, 0, 1) * 4 * np.clip(v, 0, 1) * (1 - np.clip(v, 0, 1))
        return np.stack([x, q, z], 1)

    # ---- Flächen mit Rändern -----------------------------------------------------------------------
    def _sheets(self):
        f = 1.0 if self.hi else 2.1
        A = self.A
        # gemeinsame Stützstellen der Nähte
        aa = np.unique(np.concatenate([np.linspace(0, A, int(A / (0.035 * f))), self.a_seam_keys()]))
        low = np.stack([aa, self.zl(aa)], 1)
        top = np.stack([aa, self.zb(aa)], 1)
        ref_w = lambda uv: np.stack([self.P(np.clip(uv[:, 0], 0, A))[2], self.P(np.clip(uv[:, 0], 0, A))[3], np.zeros(len(uv))], 1)
        up = lambda uv: np.tile([0.0, 0.0, 1.0], (len(uv), 1))
        w = K.Sheet("wall", self.wall, ref_w, np.vstack([low, top[::-1]]), du=0.075 * f, dv=0.030 * f)
        for dc in self.axles:
            ph = np.linspace(-0.6, math.pi + 0.6, 60 if self.hi else 26)
            c = np.stack([self.a_of_d(dc - self.Ra * np.cos(ph)), self.zca + self.Ra * np.sin(ph)], 1)
            lo = float(self.f_low(dc)) - 0.2
            c = np.vstack([c, [[c[-1, 0], lo], [c[0, 0], lo]]])
            w.holes.append(c)
        self.sheets["wall"] = w
        sx, sd = np.interp(aa, self.oa, self.sx), np.interp(aa, self.oa, self.sd)
        nda = np.interp(aa, self.oa, self.ond)
        fine = np.linspace(0, A, 700)
        self._seam = np.stack([np.interp(fine, self.oa, self.sx), np.interp(fine, self.oa, self.sd)], 1)
        self._seam_c = self._seam
        bx, bz = self._shoulder(fine, np.interp(fine, self.oa, self.ond))
        self._seam_b = np.stack([bx, bz], 1)
        self._deckpoly = self._seam
        # Haubenhinterkante / Heckscheibenwurzel folgen der Scheibenwölbung
        self.xc0, self.xc1 = float(self.cxe[0]), float(self.cxe[-1])
        i0 = np.nonzero(sd <= self.d_cowl + 1e-6)[0]
        i0 = i0[i0 < len(aa) // 2]
        xs = np.linspace(0, 1, 24)
        rear = np.stack([xs * self.xc0, self.d_cowl - self.ws_bow * (1 - xs ** 2.2)], 1)
        fr = np.stack([sx[i0], sd[i0]], 1)
        self.sheets["deck_f"] = K.Sheet("deck_f", self.deck, up, np.vstack([rear[:-1], [[float(self.cxb[0]), self.d_cowl]], fr[::-1]]), du=0.05 * f, dv=0.08 * f)
        i1 = np.nonzero(sd >= self.d_bl - 1e-6)[0]
        i1 = i1[i1 > len(aa) // 2]
        front = np.stack([xs * self.xc1, self.d_bl + self.rw_bow * (1 - xs ** 2.2)], 1)
        bk = np.stack([sx[i1], sd[i1]], 1)
        self.sheets["deck_r"] = K.Sheet("deck_r", self.deck, up, np.vstack([front[:-1], [[float(self.cxb[-1]), self.d_bl]], bk]), du=0.05 * f, dv=0.05 * f)
        # Fensterband und Dach
        qa = sd[(aa > 0.3) & (aa < A - 0.3)]
        qa = qa[(qa > self.d_cowl + 0.004) & (qa < self.d_bl - 0.004)]
        # an den Enden steigt die Säule steil: dort nach Bogenlänge statt nach Fahrzeuglänge teilen
        fine_q = self.q_of_l(np.arange(0.0, self.CL, 0.036 * f))
        fine_q = fine_q[(fine_q > self.d_cowl + 0.004) & (fine_q < self.d_bl - 0.004)]
        fine_q = np.array([q for q in fine_q if len(qa) == 0 or np.abs(qa - q).min() > 0.008])
        qa = np.unique(np.concatenate([[self.d_cowl], qa, fine_q, [self.d_bl]]))
        # an den Enden feiner, dort steigt die Säule steil
        lo = np.stack([qa, np.interp(qa, self.cq, self.czb)], 1)
        hi = np.stack([qa, np.interp(qa, self.cq, self.cze)], 1)
        ref_s = lambda uv: np.tile([1.0, 0.0, 0.2], (len(uv), 1))
        self.sheets["side"] = K.Sheet("side", self.side, ref_s, np.vstack([lo, hi[::-1]]), du=0.09 * f, dv=0.05 * f)
        la = self.l_of_q(qa)
        self.sheets["cab"] = K.Sheet("cab", self.cab, up, np.vstack([[[0, 0]], np.stack([np.interp(la, self.cl, self.cxe), la], 1), [[0, self.CL]]]), du=0.05 * f, dv=0.08 * f)
        self.qa = qa
        self._rows(aa, qa)

    def _rows(self, aa, qa):
        """Punktreihen entlang der engen Rundungen (Schulter, Haubenrand, Dachholm). Das gleichmäßige Raster trifft sie nur
        ein- bis zweimal und verbindet dann stark verschiedene Normalen kreuz und quer: Die Spiegelung wird wellig."""
        nd = np.interp(aa, self.oa, self.ond)
        bx, bz = self._shoulder(aa, nd)
        zb = self.zb(aa)
        zs = zb - bz * ST
        w = self.sheets["wall"]
        ss = (0.0, 0.18, 0.34, 0.49, 0.62) if self.hi else (0.05, 0.45)
        w.rows = np.concatenate([np.stack([aa, zs + bz * q], 1) for q in ss])
        # Absatz über dem Stoßfänger: der Sims ist nur wenige Zentimeter hoch
        wd = np.abs(self.wall(np.stack([aa, zs], 1))[:, 0]) / (0.5 * self.Wb)
        steps = []
        if self.hi:
            for front, b in ((True, self.bump_f), (False, self.bump_r)):
                sel = nd < -0.25 if front else nd > 0.25
                for c in (b or ()):
                    zc = c["z"] + c.get("rise", 0.0) * wd ** 2
                    w.rows = np.concatenate([w.rows] + [np.stack([aa, zc + c["h"] * q], 1)[sel] for q in (-1.05, -0.55, -0.18, 0.18, 0.55, 1.05)])
                    steps.append((front, zc, c["h"]))

        # Radläufe: Reihen im Bogen, sonst schneiden die Dreiecke die Ausstellung und die Verkleidung kreuz und quer
        arcs = []
        if self.hi:
            ph = np.linspace(-0.10, math.pi + 0.10, 46)
            for dc in self.axles:
                for e in (0.014, 0.032, 0.056, 0.086, 0.122):
                    q = np.stack([self.a_of_d(dc - (self.Ra + e) * np.cos(ph)), self.zca + (self.Ra + e) * np.sin(ph)], 1)
                    arcs.append(q[q[:, 1] < np.interp(q[:, 0], aa, zs) - 0.012])
            w.rows = np.concatenate([w.rows] + arcs)

        # Hohlkehle unter den seitlichen Lichtkanten
        folds = []
        if self.hi:
            for c in (self.crease or ()):
                d = self.crease_d(c)[1:-1]
                zc = c["f"](d)
                q = np.concatenate([np.stack([self.a_of_d(d), zc - c["h"] * k], 1) for k in (-1.2, 0.4, 0.95, 1.7, 2.9)])
                free = q[:, 1] < np.interp(q[:, 0], aa, zs) - 0.012
                for dc in self.axles:
                    free &= np.hypot(self.d_of_a(q[:, 0]) - dc, q[:, 1] - self.zca) > self.Ra + 0.14
                folds.append((c, q[free]))
            w.rows = np.concatenate([w.rows] + [q for _, q in folds])

        def band(uv):
            r = uv[:, 1] > np.interp(uv[:, 0], aa, zs) - 0.010
            for c, _ in folds:
                d = self.d_of_a(uv[:, 0])
                k = (c["f"](d) - uv[:, 1]) / c["h"]
                r |= (k > -1.6) & (k < 3.9) & (d > c["d0"]) & (d < c["d1"])
            if arcs:
                d = self.d_of_a(uv[:, 0])
                for dc in self.axles:
                    r |= (np.hypot(d - dc, uv[:, 1] - self.zca) < self.Ra + 0.138) & (uv[:, 1] > self.zca - 0.06)
            n = np.interp(uv[:, 0], aa, nd)
            for front, zc, h in steps:
                r |= (np.abs(uv[:, 1] - np.interp(uv[:, 0], aa, zc)) < h * 1.35) & (n < -0.25 if front else n > 0.25)
            return r

        w.band = band
        # Haube und Heckdeckel: gleiche Reihen auf der anderen Seite der Naht, Abstand e nach innen
        nx, nn = np.interp(aa, self.oa, self.onx), nd
        sx, sd = np.interp(aa, self.oa, self.sx), np.interp(aa, self.oa, self.sd)
        es = (0.14, 0.32, 0.54, 0.80) if self.hi else (0.45,)
        R = np.concatenate([np.stack([sx - nx * bx * CT * e, sd - nn * bx * CT * e], 1) for e in es])
        R = R[R[:, 0] > 0.004]
        reach = bx * CT * 0.92
        A, B = self._seam[:-1], self._seam[1:]
        for nm in ("deck_f", "deck_r"):
            sh = self.sheets[nm]
            sh.rows = R
            sh.band = lambda uv, r=float(np.median(reach)): K.seg_dist(uv, A, B) < r
        # Dachholm: auf dem Dach der Abstand zur Kante, am Fensterband die Höhe darunter
        la = self.l_of_q(qa)
        xe, u = np.interp(la, self.cl, self.cxe), np.interp(la, self.cl, self.cu)
        rx = 0.075 * u + 0.02
        c = self.sheets["cab"]
        c.rows = np.concatenate([np.stack([xe - rx * e, la], 1) for e in ((0.10, 0.23, 0.38, 0.55, 0.75) if self.hi else (0.4,))])
        c.band = lambda uv: uv[:, 0] > np.interp(uv[:, 1], la, xe - rx * 0.86)
        zb2, ze2 = np.interp(qa, self.cq, self.czb), np.interp(qa, self.cq, self.cze)
        rh = np.minimum(0.055, 0.4 * (ze2 - zb2))
        sd2 = self.sheets["side"]
        sd2.rows = np.concatenate([np.stack([qa, ze2 - rh * e], 1) for e in ((0.22, 0.46, 0.72, 1.0) if self.hi else (0.6,))])
        sd2.band = lambda uv: uv[:, 1] > np.interp(uv[:, 0], qa, ze2 - rh * 1.12)

    @staticmethod
    def crease_d(c):
        """Gemeinsame Stützstellen für Lichtkante und Reihen darunter: nur deckungsgleiche Spalten geben eine ruhige Kante"""
        return np.linspace(c["d0"], c["d1"], int((c["d1"] - c["d0"]) / 0.041) + 2)

    def a_seam_keys(self):
        return np.interp([self.d_cowl, self.d_bl], self.sd[self._mono()], self.oa[self._mono()])

    # ---- Umrechnung der Entwurfsmaße --------------------------------------------------------------
    def uv(self, where, pts):
        """Entwurfsmaße -> Parameterebene. front/rear: (Umfangsmaß ab Mitte bei 1,88 m Breite, Höhe),
        side: (d, Höhe) auf dem Band, glass: (d, Höhe) am Fensterband, top: (x, d) auf Haube/Heck,
        cab: (x, d) auf Scheiben und Dach."""
        p = P2(pts)
        k = self.Wn / 1.88
        if where == "front":
            return "wall", np.stack([p[:, 0] * k, p[:, 1]], 1)
        if where == "rear":
            return "wall", np.stack([self.A - p[:, 0] * k, p[:, 1]], 1)
        if where == "side":
            return "wall", np.stack([self.a_of_d(p[:, 0]), p[:, 1]], 1)
        if where == "glass":
            return "side", p
        if where == "top":
            return ("deck_f" if p[:, 1].mean() < self.L / 2 else "deck_r"), p
        if where == "cab":
            return "cab", np.stack([p[:, 0], self.l_of_q(p[:, 1])], 1)
        raise KeyError(where)

    def at(self, where, u, v):
        """Punkt und Normale (Blender-Koordinaten) an einer Entwurfsstelle"""
        nm, p = self.uv(where, [(u, v)])
        sh = self.sheets[nm]
        q, n = sh.func(p)[0], sh.normal(p)[0]
        return np.array([q[0], self.yf - q[1], q[2]]), np.array([n[0], -n[1], n[2]])

    def frame(self, where, u, v):
        p, n = self.at(where, u, v)
        h = np.array([n[0], n[1], 0.0])
        h /= max(np.linalg.norm(h), 1e-9)
        r = np.cross([0, 0, 1.0], n)
        r /= max(np.linalg.norm(r), 1e-9)
        up = np.cross(n, r)
        return p, r, up, n
