"""Schadensfassungen der Pkw-Modelle: aus <name>.glb entsteht damage/<name>.glb mit denselben Flächen, aber
  - in Bauteile zerlegt (Haube, Türen, Stoßfänger, …; Nummern siehe PARTS),
  - an den Knautschzonen feiner vernetzt,
  - mit Blechinnenseiten, Türlaibungen und einem Unterbau (Motor, Kühler, Querträger, Kofferwanne), der erst sichtbar
    wird, wenn Teile aufspringen oder fehlen,
  - und je Bauteil ein eigenes Netz „Part_<Nr>“ für abgefallene Teile.
Das heile Auto benutzt weiter das Ausgangsmodell; CarDamage tauscht erst beim ersten Treffer.

  <python mit numpy> tools/damage/build.py [Namen …] [--ziel <Ordner>] [--bild <Ordner>]

TEXCOORD_2 = (Bauteil, Scheibe/Leuchte), TEXCOORD_3 = (Abstand zum Blechrand in m, Art: 0 Außenhaut, 1 Blechinnenseite,
2 Unterbau). In Godot kommen beide als CUSTOM0 an. Maße, Scharniere und Scheiben stehen in <name>.json daneben.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshlib as M  # noqa: E402
import part_points  # noqa: E402
import precheck  # noqa: E402
from meshlib import Soup  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CARS = os.environ.get("CARS_DIR") or os.path.abspath(os.path.join(HERE, "..", "..", "godot", "assets", "models", "cars"))
MODELS = ["taxi_limousine", "limousine_ober", "kombi_nord", "suv_kompakt", "suv_gross", "kompakt_modern", "kleinwagen_modern", "elektro_limo", "transporter_modern"]

PARTS = ["Zelle", "Haube", "Heckklappe", "Tuer_VL", "Tuer_VR", "Tuer_HL", "Tuer_HR", "Stossfaenger_V", "Stossfaenger_H", "Kotfluegel_L", "Kotfluegel_R",
         "Seitenwand_L", "Seitenwand_R", "Spiegel_L", "Spiegel_R", "Schild_V", "Schild_H", "Grill", "Leuchte_VL", "Leuchte_VR", "Leuchte_HL", "Leuchte_HR",
         "Unterbau_V", "Unterbau_H", "Wischer", "Antenne", "Dachschild", "Auspuff", "Motor"]
ID = {n: i for i, n in enumerate(PARTS)}
KIND = {n: i for i, n in enumerate("PlasticBlack BlackGloss Chrome Plate PlateBlue Interior InteriorSeat Rim BrakeDisc Rubber Liner Reflector ReflexRed Satin InteriorLight Mirror Caliper LampBlack RimDark Exhaust Leather Display Cluster DoorTrim".split())}
# Scheiben und Leuchten: 0 Front, 1 Heck, 2/3 vorn l/r, 4/5 hinten l/r, 6/7 Dreieck l/r, 8..11 Leuchten VL VR HL HR, 12 dritte Bremsleuchte, 13 Dachschild
LOOSE = ("Haube", "Heckklappe", "Tuer_VL", "Tuer_VR", "Tuer_HL", "Tuer_HR", "Stossfaenger_V", "Stossfaenger_H", "Kotfluegel_L", "Kotfluegel_R", "Spiegel_L", "Spiegel_R",
         "Schild_V", "Schild_H", "Grill", "Dachschild")


def curve_of(pts, key, val, step, lo, hi, agg):
    """Hüllkurve val(key) aus Punkten, in Stufen gesammelt und dazwischen interpoliert"""
    k = np.floor((pts[:, key] - lo) / step).astype(int)
    xs, ys = [], []
    for i in range(int(np.ceil((hi - lo) / step))):
        q = pts[k == i]
        if len(q):
            xs.append(q[:, key].mean())
            ys.append(agg(q[:, val]))
    return np.array(xs), np.array(ys)


class Car:
    def __init__(self, name, src):
        self.name = name
        self.src = src
        self.raw, self.wheels = M.read_glb(src)
        self.meta = {}
        q = np.concatenate([v["P"] for k, v in self.raw.items() if k[0] == "Body"])
        self.body_box = [q.min(0).round(4).tolist(), q.max(0).round(4).tolist()]      # Kennzeichen des Ausgangsmodells, das Spiel vergleicht es
        self.paint = Soup.of(self.raw[("Body", "CarPaint")])
        self.detail = Soup.of(self.raw[("Body", "CarDetail")])
        self.glass = Soup.of(self.raw[("Glass", "Glass")])
        self.lights = Soup.of(self.raw[("Lights", "LampEmit")])
        self.inner = Soup.of(self.raw[("Interior", "CarDetail")])
        p = self.paint.P.reshape(-1, 3)
        self.zf, self.zr = p[:, 2].min(), p[:, 2].max()
        self.zwf, self.zwr = self.wheels["FL"][2], self.wheels["RL"][2]
        self.rw = self.wheels["FL"][1]
        q = p[(p[:, 1] > 0.3) & (p[:, 1] < 0.8)]
        self.hw = float(np.abs(q[:, 0]).max())
        self.find_lines()

    # ---- Fugen ---------------------------------------------------------------------------------------
    def find_lines(self):
        d = self.detail
        bl = d.take(d.kind() == KIND["PlasticBlack"])
        cc = M.components(bl.P)
        self.lines = {}
        info = []
        for u in range(cc.max() + 1):
            q = bl.P[cc == u].reshape(-1, 3)
            info.append((u, q.min(0), q.max(0), q))
        W = np.abs(self.paint.P[..., 0]).max()
        # Türfugen: schmale Bänder an der Flanke zwischen den Achsen, die bis zum Schweller reichen
        side = [i for i in info if i[1][0] > 0.4 and i[2][1] - i[1][1] > 0.45 and i[1][1] < 0.60 * i[2][1] and i[1][2] > self.zwf and i[2][2] < self.zwr + 0.4
                and i[2][0] > 0.8 * W and i[1][1] > 0.12]
        q = np.concatenate([i[3] for i in side])
        q = q.reshape(-1, 3, 3)
        q = q[q[..., 0].min(1) > 0.5].reshape(-1, 3)
        self.sill = q[:, 1].min() + 0.0022
        self.belt = q[:, 1].max()
        ys = np.arange(self.sill + 0.016, self.belt, 0.012)
        rows = []
        for y in ys:
            z = np.sort(self.dense(q, y))
            if len(z):
                rows.append((y, [g.mean() for g in np.split(z, np.nonzero(np.diff(z) > 0.12)[0] + 1)]))
        # nur Höhen, auf denen alle Fugen da sind: die vordere endet ein paar Zentimeter unter der Brüstung
        full = max(set(len(g) for _, g in rows), key=[len(g) for _, g in rows].count)
        rows = [(y, g) for y, g in rows if len(g) == full]
        F, R = [(y, g[0]) for y, g in rows], [(y, g[-1]) for y, g in rows]
        B = [(y, g[1]) for y, g in rows] if full >= 3 else []
        self.fr, self.ba, self.re = np.array(F), np.array(B) if len(B) else None, np.array(R)
        # genauer: Mittellinie aus den beiden Bandkanten
        gf = lambda c, y: np.interp(y, c[:, 0], c[:, 1])
        self.z_front = lambda y: gf(self.fr, y)
        self.z_mid = lambda y: gf(self.ba, y)
        self.z_rear = lambda y: gf(self.re, y)
        self.info = info
        print("  Tür: Schweller %.3f Brüstung %.3f vorn %.2f..%.2f Mitte %s hinten %.2f..%.2f" % (self.sill, self.belt, self.fr[:, 1].min(), self.fr[:, 1].max(),
              "%.2f" % self.ba[:, 1].mean() if self.ba is not None else "-", self.re[:, 1].min(), self.re[:, 1].max()))

    @staticmethod
    def dense(q, y):
        """z-Werte der Bandkanten auf Höhe y; Kanten liegen bis 42 mm auseinander, deshalb werden sie geschnitten"""
        t = q.reshape(-1, 3, 3)
        a, b = t, t[:, [1, 2, 0]]
        d = b[..., 1] - a[..., 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            f = (y - a[..., 1]) / d
        m = (np.abs(d) > 1e-6) & (f >= 0) & (f <= 1)
        return (a[..., 2] + f * (b[..., 2] - a[..., 2]))[m]

    def strip(self, test):
        """Punkte aller schwarzen Bänder, die test(lo, hi) erfüllen"""
        q = [i[3] for i in self.info if test(i[1], i[2])]
        return np.concatenate(q) if q else np.zeros((0, 3))

    # ---- Außenhaut einteilen -------------------------------------------------------------------------
    def split_paint(self):
        s = self.paint
        zfb = float(self.z_front(self.sill))
        # Haube: eigene Fläche, von der Fuge ganz umschlossen
        s = self._door_cuts(s)
        wall = self.gap_walls(s)
        c, fn = s.c, s.fn()
        ar = np.linalg.norm(fn, axis=1) / 2
        n = fn / np.maximum(2 * ar[:, None], 1e-12)
        if self.ba is None:
            # Kastenwagen: Seitenwand bis unter die Dachrundung, hinten Flügeltüren über die ganze Höhe
            self.van_top = self.roof() - 0.14
            s, _ = M.clip(s, s.P[..., 1] - self.van_top, np.abs(s.c[:, 1] - self.van_top) < 0.3)
            wall = self.gap_walls(s)
            c, fn = s.c, s.fn()
            ar = np.linalg.norm(fn, axis=1) / 2
            n = fn / np.maximum(2 * ar[:, None], 1e-12)
        part = np.zeros(len(s), int)
        lab = self.flood(s, ~wall)
        best, hood = 0, None
        for u in np.unique(lab[~wall]):
            m = (lab == u) & ~wall
            A = ar[m].sum()
            z = c[m][:, 2]
            up = (n[m][:, 1] * ar[m]).sum() / A
            if up > 0.8 and z.min() < self.zwf and z.max() < 0.2 and A > best:
                best, hood = A, m
        assert hood is not None and best > 0.5, "Haube nicht gefunden"
        part[hood] = ID["Haube"]
        hb = s.P[hood].reshape(-1, 3)
        self.hood = (hb.min(0), hb.max(0))
        L = c[:, 0] < 0
        lr = lambda a, b: np.where(c[:, 0] < 0, ID[a], ID[b])
        free = part == 0
        door = self.door_of(c, s.N.mean(1))
        m = free & (door > 0)
        part[m] = door[m]
        free = part == 0
        # Heckklappe und hinterer Stoßfänger
        self.tail_lines()
        # Die Fuge endet vor dem Radlauf: dort auf gleicher Höhe gerade weiterschneiden
        y1 = float(self.tail_y[-1])
        q = (np.abs(s.c[:, 0]) > self.tail_x[-1] - 0.05) & (s.c[:, 2] > self.zwr + 0.2) & (np.abs(s.c[:, 1] - y1) < 0.1)
        s.part = part
        s, _ = M.clip(s, s.P[..., 1] - y1, q)
        if self.hatch and self.ba is not None:
            # Oberkante der Klappe quer durchs Dach schneiden, dort liegen große Dreiecke
            zt = self.hatch_top[0]
            q = (s.c[:, 1] > self.belt + 0.12) & (np.abs(s.c[:, 0]) < self.hatch_x[1].max() + 0.05) & (np.abs(s.c[:, 2] - zt) < 0.6)
            s, _ = M.clip(s, s.P[..., 2] - zt, q)
        part, c, fn = s.part.copy(), s.c, s.fn()
        ar = np.linalg.norm(fn, axis=1) / 2
        n = fn / np.maximum(2 * ar[:, None], 1e-12)
        L = c[:, 0] < 0
        wall = self.gap_walls(s)
        free = part == 0
        rear_zone = free & (c[:, 2] > self.zwr + 0.2)
        ax = np.abs(c[:, 0])
        yb = np.interp(ax, self.tail_x, self.tail_y)
        bump = rear_zone & (c[:, 1] < yb) & (c[:, 2] > self.zwr + self.rw * 0.9)
        part[bump] = ID["Stossfaenger_H"]
        lid = free & ~bump & self.is_lid(c, n)
        part[lid] = ID["Heckklappe"]
        # vordere Stoßstange und Kotflügel
        free = part == 0
        fz = free & (c[:, 2] < zfb)
        zb = self.bump_line(c)
        fb = fz & (c[:, 2] < zb)
        part[fb] = ID["Stossfaenger_V"]
        fe = fz & ~fb & (np.abs(c[:, 0]) > 0.35) & (c[:, 1] < self.belt + 0.10)
        part[fe] = lr("Kotfluegel_L", "Kotfluegel_R")[fe]
        free = part == 0
        qt = free & (c[:, 2] > self.z_rear(np.clip(c[:, 1], self.sill, self.belt))) & (np.abs(c[:, 0]) > 0.45) & (c[:, 1] < (self.van_top if self.ba is None else self.belt + 0.05))
        part[qt] = lr("Seitenwand_L", "Seitenwand_R")[qt]
        # Kleinteile (Griffe, Spiegelgehäuse, Tankklappe, Antenne)
        cc = M.components(s.P)
        for u in np.unique(cc):
            m = cc == u
            q = s.P[m].reshape(-1, 3)
            lo, hi = q.min(0), q.max(0)
            # Außenspiegel eines Kastenwagens sind größer als die übrigen Kleinteile
            if self.ba is None and ar[m].sum() < 0.6 and max(abs(lo[0]), abs(hi[0])) > self.width() * 0.5 + 0.08 and lo[1] > self.belt - 0.25 and lo[0] * hi[0] > 0:
                part[m] = ID["Spiegel_L"] if lo[0] < 0 else ID["Spiegel_R"]
                continue
            if ar[m].sum() > 0.10:
                continue
            if min(abs(lo[0]), abs(hi[0])) > self.width() * 0.5 - 0.07 and hi[1] > self.belt - 0.03 and hi[1] - lo[1] > 0.08 and hi[2] < 0.2:
                part[m] = ID["Spiegel_L"] if lo[0] < 0 else ID["Spiegel_R"]
            elif lo[1] > self.belt + 0.25 and hi[0] - lo[0] < 0.12 and hi[1] > self.roof() - 0.03:
                part[m] = ID["Antenne"]
            elif hi[2] - lo[2] < 0.25 and hi[1] - lo[1] < 0.06:
                dd = self.door_of(q.mean(0)[None], np.array([[np.sign(q[:, 0].mean()), 0, 0]]))[0]
                part[m] = dd
        s.part = part
        # Laibungen gehören zu dem Blech, an dem sie hängen
        self.assign_walls(s, wall)
        self.paint = s

    def width(self):
        q = self.paint.P.reshape(-1, 3)
        m = (q[:, 1] < self.belt - 0.08)
        return 2 * np.abs(q[m][:, 0]).max()

    def roof(self):
        return self.paint.P[..., 1].max()

    def gap_walls(self, s):
        """Laibungen der Fugen: Lackdreiecke, die eine Kante mit einem Anbauteil teilen"""
        w = M.weld_ids(np.concatenate([s.P.reshape(-1, 3), self.detail.P.reshape(-1, 3)]))
        d = np.zeros(w.max() + 1, bool)
        d[w[len(s) * 3:]] = True
        t = d[w[: len(s) * 3]].reshape(-1, 3).sum(1)
        fn = s.fn()
        ln = np.linalg.norm(fn, axis=1)
        flat = np.abs((fn * s.N.mean(1)).sum(1)) / np.maximum(ln, 1e-12)
        L = np.linalg.norm(s.P - s.P[:, [1, 2, 0]], axis=2)
        return (t >= 2) & ((L.min(1) < 0.0125) | (flat < 0.7)) | (t >= 1) & (L.min(1) < 0.0125) & (ln < 6e-4) & (self.wallish(s))

    @staticmethod
    def wallish(s):
        fn = s.fn()
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        r = s.c.copy()
        out = np.stack([np.sign(r[:, 0]), np.zeros(len(r)), np.zeros(len(r))], 1)
        return np.abs((fn * out).sum(1)) < 0.4

    def flood(self, s, ok):
        T = M.weld_ids(s.P).reshape(-1, 3)
        n, m = T.max() + 1, len(T)
        e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
        k, ti = e[:, 0] * n + e[:, 1], np.tile(np.arange(m), 3)
        g = ok[ti]
        k, ti = k[g], ti[g]
        o = np.argsort(k, kind="stable")
        k, ti = k[o], ti[o]
        j = np.nonzero(k[1:] == k[:-1])[0]
        a, b = ti[j], ti[j + 1]
        lab = np.arange(m)
        while True:
            mn = np.minimum(lab[a], lab[b])
            new = lab.copy()
            np.minimum.at(new, a, mn)
            np.minimum.at(new, b, mn)
            new = new[new]
            if (new == lab).all():
                return lab
            lab = new

    def assign_walls(self, s, wall):
        """Laibung und Außenhaut teilen am Fugenrand die Kante: Nummer von dort übernehmen"""
        T = M.weld_ids(s.P).reshape(-1, 3)
        n = T.max() + 1
        for _ in range(3):
            e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
            k = e[:, 0] * n + e[:, 1]
            ti = np.tile(np.arange(len(T)), 3)
            src = ~wall[ti]
            ks, ps = k[src], s.part[ti[src]]
            o = np.argsort(ks, kind="stable")
            ks, ps = ks[o], ps[o]
            i = np.clip(np.searchsorted(ks, k), 0, len(ks) - 1)
            hit = (ks[i] == k) & wall[ti]
            s.part[ti[hit]] = ps[i[hit]]
            wall = wall.copy()
            wall[ti[hit]] = False

    # ---- Türen ---------------------------------------------------------------------------------------
    def top_front(self, y):
        """Vorderkante der Tür oberhalb der Brüstung: Umriss der Seitenscheiben"""
        return np.interp(y, self.dlo[0], self.dlo[1])

    def _dlo(self):
        d = self.detail
        k = d.kind()
        m = (k == KIND["BlackGloss"]) | (k == KIND["Chrome"]) | (k == KIND["PlasticBlack"])
        c, n = d.c, d.N.mean(1)
        m &= (c[:, 0] > 0.45) & (np.abs(n[:, 0]) > 0.55) & (c[:, 1] > self.belt + 0.01) & (np.abs(c[:, 0]) < self.width() / 2 + 0.01)
        q = d.P[m].reshape(-1, 3)
        q = q[(q[:, 2] > self.z_front(self.belt) - 0.3) & (q[:, 1] > self.belt + 0.005)]
        # Oberkante und Seitenlage kommen von den Seitenscheiben: Dachkante und Spoiler lägen sonst mit im Fensterband
        g = self.glass
        cg = M.components(g.P)
        sg = [g.P[cg == u].reshape(-1, 3) for u in range(cg.max() + 1) if np.abs(g.N[cg == u][..., 0].mean()) > 0.6 and g.P[cg == u][..., 0].min() > 0.4]
        sg = np.concatenate([v for v in sg if v[:, 1].max() > self.belt + 0.15])
        self.dlo_top = float(sg[:, 1].max()) + 0.045
        self.pane_x = curve_of(sg, 1, 0, 0.03, sg[:, 1].min(), sg[:, 1].max() + 0.01, np.max)
        q = q[q[:, 1] < self.dlo_top]
        ys, zs = curve_of(q, 1, 2, 0.02, self.belt, q[:, 1].max() + 1e-4, np.min)
        self.dlo = (ys, np.maximum.accumulate(zs))

    def z_rear_top(self, y):
        """Hinterkante der Fondtür im Fensterband: senkrecht über der Fuge an der Brüstung, höchstens bis zum Ende der Fondscheibe"""
        return np.full(np.shape(y), self.zrt)

    def _door_cuts(self, s):
        self._dlo()
        self.zrt = float(self.z_rear(self.belt))
        # Fondscheibe, die zur Tür gehört, liegt ganz vor der Türhinterkante; Kante auf die Lücke zur Dreiecksscheibe legen
        g = self.glass
        cg = M.components(g.P)
        ends = []
        for u in range(cg.max() + 1):
            q = g.P[cg == u].reshape(-1, 3)
            if q[:, 0].min() > 0.4 and np.abs(g.N[cg == u].reshape(-1, 3).mean(0)[0]) > 0.6:
                ends.append((q[:, 2].min(), q[:, 2].max()))
        ends.sort()
        for a, b in zip(ends[:-1], ends[1:]):
            if abs(0.5 * (a[1] + b[0]) - self.zrt) < 0.12:
                self.zrt = 0.5 * (a[1] + b[0])
        self.zmt = float(self.z_mid(self.belt)) if self.ba is not None else None
        for z in [self.zrt] + ([self.zmt] if self.zmt is not None else []):
            for nm in ("paint", "detail"):
                q = s if nm == "paint" else getattr(self, nm)
                m = (np.abs(q.c[:, 0]) > 0.45) & (q.c[:, 1] > self.belt - 0.03) & (q.c[:, 1] < self.dlo_top + 0.015) & (np.abs(q.c[:, 2] - z) < 0.6)
                q, _ = M.clip(q, q.P[..., 2] - z, m)
                if nm == "paint":
                    s = q
                else:
                    setattr(self, nm, q)
        return s

    def door_of(self, c, n):
        r = np.zeros(len(c), int)
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        yy = np.clip(y, self.sill, self.belt)
        low = (y > self.sill) & (y <= self.belt) & (x > 0.55)
        # nach der Lage, nicht nach der Normalen: sonst blieben Ober- und Stirnseiten der Rahmen in der Luft stehen
        up = (y > self.belt) & (y < self.dlo_top - 0.002) & (x > np.interp(y, *self.pane_x) - 0.050)
        z0 = np.where(low, self.z_front(yy), self.top_front(y) - 0.002)
        z2 = np.where(low, self.z_rear(yy), self.zrt)
        zm = np.where(low, self.z_mid(yy), self.zmt) if self.ba is not None else z2
        ok = (low | up) & (z > z0) & (z < z2)
        L = c[:, 0] < 0
        fr = ok & (z < zm)
        re = ok & (z >= zm)
        r[fr] = np.where(L, ID["Tuer_VL"], ID["Tuer_VR"])[fr]
        r[re] = np.where(L, ID["Tuer_HL"], ID["Tuer_HR"])[re]
        return r

    # ---- Heck ----------------------------------------------------------------------------------------
    def tail_lines(self):
        q = self.strip(lambda lo, hi: hi[2] > self.zr - 0.12 and hi[1] - lo[1] > 0.2 and hi[0] - lo[0] > 1.0 and lo[0] < -0.5)
        q = np.abs(q * [1, 0, 0]) + q * [0, 1, 1]
        ymin = np.median(q[q[:, 0] < 0.3][:, 1])
        low = q[q[:, 1] < ymin + 0.06]
        xs, ys = curve_of(low, 0, 1, 0.05, 0.0, low[:, 0].max() + 0.01, np.median)
        self.tail_x, self.tail_y = xs, ys
        up = q[q[:, 1] > ymin + 0.07]
        ly, lx = curve_of(up, 1, 0, 0.03, ymin, up[:, 1].max() + 0.01, np.median)
        self.lid_y, self.lid_x = ly, lx
        g = self.glass
        k = np.floor(g.U[:, 0, 0] + 0.01).astype(int)
        rg = (g.c[:, 2] > 0.5) & (np.abs(g.N.mean(1)[:, 0]) < 0.4) & np.isin(k, (0, 3, 4))
        gq = g.P[rg].reshape(-1, 3)
        self.rear_glass = (gq.min(0), gq.max(0)) if len(gq) else None
        self.hatch = bool(len(gq) and gq[:, 2].max() > self.zr - 0.40)
        if self.ba is None and len(gq):
            x = float(np.abs(gq[:, 0]).max()) + 0.06
            self.lid_y, self.lid_x = np.array([ymin, self.roof()]), np.array([x, x])
            self.tail_y = np.full(len(self.tail_y), ymin + 0.13)
        dq = self.strip(lambda lo, hi: lo[1] > self.belt - 0.12 and hi[1] - lo[1] < 0.12 and lo[2] > self.zwr + 0.3 and lo[0] > 0.45 and hi[2] - lo[2] > 0.25)
        self.deck = curve_of(dq, 2, 0, 0.05, dq[:, 2].min(), dq[:, 2].max() + 0.01, np.median) if len(dq) else None
        if self.hatch:
            # Kante der Klappe neben der Scheibe
            zs, xs = [], []
            side = gq[gq[:, 0] > 0]
            ys2, xs2 = curve_of(side, 1, 0, 0.03, side[:, 1].min(), side[:, 1].max() + 0.01, np.max)
            self.hatch_x = (ys2, xs2 + 0.045)
            top = gq[gq[:, 1] > gq[:, 1].max() - 0.02]
            self.hatch_top = (float(top[:, 2].min()) - 0.05, float(gq[:, 1].max()) + 0.03)
        print("  Heck: Stoßfänger bis %.2f, Klappe x %.2f, %s" % (ys.mean(), np.median(lx), "Heckklappe" if self.hatch else "Kofferdeckel"))

    def is_lid(self, c, n):
        ax, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        yb = np.interp(ax, self.tail_x, self.tail_y)
        back = (z > self.zr - 0.45) & (y >= yb) & (y < self.belt + 0.10) & (ax < np.interp(y, self.lid_y, self.lid_x))
        if self.ba is None:
            return (z > self.zr - 0.30) & (y >= yb) & (y < self.roof() - 0.10) & (ax < self.lid_x[0]) & (n[:, 2] > 0.1)
        if self.hatch:
            hx = np.interp(y, *self.hatch_x)
            top = (y >= self.belt + 0.02) & (z > self.hatch_top[0]) & (ax < hx) & (z > np.interp(y, [self.belt, self.hatch_top[1]], [self.zr - 0.45, self.hatch_top[0]]))
            return back & (n[:, 2] > 0.1) | top
        if self.deck is not None:
            zg = self.rear_glass[1][2]
            back |= (z > zg - 0.015) & (n[:, 1] > 0.5) & (ax < np.interp(z, *self.deck)) & (y > self.belt - 0.12)
        return back & ((n[:, 2] > 0.1) | (n[:, 1] > 0.5))

    # ---- Bug -----------------------------------------------------------------------------------------
    def bump_line(self, c):
        """z der Trennung Stoßfänger/Kotflügel je Höhe: Fuge an der Seite, darunter der Radlauf, darüber die Leuchte"""
        if not hasattr(self, "bl"):
            q = self.strip(lambda lo, hi: lo[0] > 0.6 and hi[2] < self.zwf - self.rw + 0.12 and hi[2] - lo[2] < 0.45 and hi[1] - lo[1] < 0.4 and lo[1] > 0.38 and hi[1] - lo[1] > 0.08)
            if len(q) == 0:
                q = np.array([[0.8, 0.5, self.zwf - self.rw - 0.05], [0.8, 0.7, self.zwf - self.rw - 0.2]])
            self.bl = curve_of(q, 1, 2, 0.02, q[:, 1].min(), q[:, 1].max() + 0.01, np.mean)
        y = c[:, 1]
        ys, zs = self.bl
        r = np.interp(y, ys, zs)
        r = np.where(y < ys[0], self.zwf - 0.25, r)
        # oberhalb der Fuge: alles vor der Haubenkante gehört zur Bugmaske
        return np.where(y > ys[-1] + 0.005, self.hood[0][2] + 0.10 + np.maximum(0, np.abs(c[:, 0]) - 0.4) * 0.35, r)

    # ---- Anbauteile, Glas, Leuchten, Innenraum -------------------------------------------------------
    def by_skin(self, c, exclude=()):
        """Nummer des nächstgelegenen Außenblechs"""
        if not hasattr(self, "_ref"):
            m = (self.paint.typ == 0) & (self.paint.part >= 0)
            self._ref = self.paint.c[m][::2], self.paint.part[m][::2]
        return self._ref[1][M.nearest(c, self._ref[0])]

    def lamp_of(self, q):
        L = q[0] < 0
        return (18 if L else 19) if q[2] < 0 else (20 if L else 21)

    def split_rest(self):
        # Leuchten zuerst, ihre Gehäuse werden darüber gefunden
        g = self.glass
        cg = M.components(g.P)
        k = np.floor(g.U[:, 0, 0] + 0.01).astype(int)
        panes = {}
        self.lampbox = {}
        for u in range(cg.max() + 1):
            m = cg == u
            q = g.P[m].reshape(-1, 3)
            ctr, nn = q.mean(0), g.N[m].reshape(-1, 3).mean(0)
            if k[m][0] in (1, 2):
                pid = self.lamp_of(ctr)
                g.part[m], g.pane[m] = pid, pid - 10
                lo, hi = q.min(0), q.max(0)
                b = self.lampbox.get(pid)
                self.lampbox[pid] = (lo, hi) if b is None else (np.minimum(b[0], lo), np.maximum(b[1], hi))
                panes.setdefault(pid - 10, []).append(m)
                continue
            if abs(nn[0]) < 0.45:
                pn = 0 if ctr[2] < 0.3 else 1
                g.pane[m] = pn
                g.part[m] = ID["Heckklappe"] if pn == 1 and self.hatch else 0
            else:
                L = ctr[0] < 0
                dd = self.door_of(ctr[None], np.array([[np.sign(ctr[0]), 0, 0]]))[0]
                g.part[m] = dd
                pn = {3: 2, 4: 3, 5: 4, 6: 5}.get(dd, 6 if L else 7)
                if dd == 0:
                    g.part[m] = ID["Seitenwand_L"] if L else ID["Seitenwand_R"]
                g.pane[m] = pn
            panes.setdefault(int(g.pane[m][0]), []).append(m)
        self.panes = {}
        for pn, ms in panes.items():
            m = np.any(ms, 0)
            q = g.P[m].reshape(-1, 3)
            e, _ = M.boundary(g.P[m])
            g.E[m] = M.seg_dist(q, e[:, 0], e[:, 1]).reshape(-1, 3)
            nn = g.N[m].reshape(-1, 3).mean(0)
            self.panes[pn] = dict(c=((q.min(0) + q.max(0)) / 2).round(3).tolist(), s=(q.max(0) - q.min(0)).round(3).tolist(), n=(nn / np.linalg.norm(nn)).round(3).tolist(),
                                  part=int(g.part[m][0]), area=round(float(np.linalg.norm(g.take(m).fn(), axis=1).sum() / 2), 3))
        l = self.lights
        cl = M.components(l.P)
        kl = np.floor(l.U[:, 0, 0] + 0.01).astype(int)
        for u in range(cl.max() + 1):
            m = cl == u
            q = l.P[m].reshape(-1, 3)
            ctr = q.mean(0)
            if kl[m][0] == 6:
                l.part[m], l.pane[m] = ID["Dachschild"], 13
            elif abs(ctr[0]) < 0.25 and ctr[2] > 0 and q[:, 0].max() - q[:, 0].min() > 0.12:
                l.part[m], l.pane[m] = (ID["Heckklappe"] if self.hatch else 0), 12
            else:
                near = [p for p, b in self.lampbox.items() if (ctr > b[0] - 0.12).all() and (ctr < b[1] + 0.12).all()]
                if near:
                    l.part[m], l.pane[m] = near[0], near[0] - 10
                else:
                    pid = self.lamp_of(ctr)
                    dd = self.by_skin(ctr[None])[0]
                    # der Blinker im Außenspiegel hängt an keinem Scheinwerfer
                    l.part[m], l.pane[m] = dd, -1 if dd in (ID["Spiegel_L"], ID["Spiegel_R"]) else pid - 10
        # Anbauteile
        d = self.detail
        if self.hatch and self.ba is not None:
            # schwarzes Dach: gleiche Oberkante der Klappe wie im Lack
            zt = self.hatch_top[0]
            q = (d.c[:, 1] > self.belt + 0.25) & (np.abs(d.c[:, 0]) < self.hatch_x[1].max() + 0.05) & (np.abs(d.c[:, 2] - zt) < 0.8) & (np.linalg.norm(d.P - d.P[:, [1, 2, 0]], axis=2).max(1) > 0.05)
            d, _ = M.clip(d, d.P[..., 2] - zt, q)
        kd = d.kind()
        c, n = d.c, d.N.mean(1)
        cd = np.zeros(len(d), int)
        off = 0
        for kk in np.unique(kd):
            m = kd == kk
            q = M.components(d.P[m])
            cd[m] = q + off
            off += q.max() + 1
        near = self.by_skin(c)
        gapw = None
        for u in range(off):
            m = cd == u
            if not m.any():
                continue
            q = d.P[m].reshape(-1, 3)
            lo, hi, ctr, kk = q.min(0), q.max(0), q.mean(0), kd[m][0]
            sz = hi - lo
            p = None
            for pid, b in self.lampbox.items():
                if (lo > b[0] - [0.03, 0.03, 0.12]).all() and (hi < b[1] + [0.03, 0.03, 0.12]).all():
                    p = pid
            if p is None and kk in (KIND["LampBlack"], KIND["Reflector"], KIND["Satin"]) and self.lampbox:
                for pid, b in self.lampbox.items():
                    if (ctr > b[0] - 0.04).all() and (ctr < b[1] + 0.04).all() and sz[0] < 0.9:
                        p = pid
            if p is None and kk in (KIND["Plate"], KIND["PlateBlue"]):
                p = ID["Schild_V"] if ctr[2] < 0 else ID["Schild_H"]
            elif p is None and kk == KIND["PlasticBlack"] and sz[0] < 0.62 and sz[0] > 0.45 and sz[1] < 0.18 and abs(ctr[0]) < 0.02 and (ctr[2] < self.zf + 0.1 or ctr[2] > self.zr - 0.1):
                p = ID["Schild_V"] if ctr[2] < 0 else ID["Schild_H"]
            elif p is None and kk == KIND["Mirror"] or p is None and min(abs(lo[0]), abs(hi[0])) > self.width() / 2 - 0.09 and hi[1] > self.belt - 0.02 and hi[2] < 0.1 and lo[2] > -1.2 and sz[2] < 0.25 and hi[1] < self.belt + 0.25:
                p = ID["Spiegel_L"] if ctr[0] < 0 else ID["Spiegel_R"]
            elif p is None and kk == KIND["Liner"] or p is None and kk == KIND["Caliper"]:
                p = 0
            elif p is None and kk == KIND["Exhaust"] or p is None and kk == KIND["LampBlack"] and ctr[2] > self.zr - 0.35 and sz[0] < 0.14:
                p = ID["Auspuff"]
            elif p is None and lo[1] > self.roof() - 0.14 and abs(ctr[0]) < 0.05 and sz[0] < 0.6 and sz[1] < 0.2 and ("taxi" in self.name) and ctr[2] < 0.8:
                p = ID["Dachschild"]
            elif p is None and ctr[2] < self.hood[0][2] + 0.10 and abs(ctr[0]) < 0.03 and lo[1] < self.hood[0][1] and sz[2] < 0.30 and sz[1] < 0.45 and hi[1] < self.hood[0][1] + 0.03 and kk != KIND["PlasticBlack"]:
                p = ID["Grill"] if hi[1] > self.bl[0].min() - 0.12 else ID["Stossfaenger_V"]
            elif p is None and self.is_wiper(lo, hi, kk):
                p = ID["Wischer"]
            if p is not None:
                d.part[m] = p
                continue
            # Fugenböden und lange Leisten: Dreieck für Dreieck; Böden bleiben am festen Nachbarn
            d.part[m] = near[m]
        # Fensterrahmen und Dichtungen der Türen
        dd = self.door_of(c, n)
        frame = (c[:, 1] > self.belt - 0.03) & (dd > 0) & np.isin(kd, (0, 1, 2)) & ~np.isin(d.part, (ID["Spiegel_L"], ID["Spiegel_R"], ID["Wischer"]))
        d.part[frame] = dd[frame]
        nd = (c[:, 1] > self.belt - 0.03) & (dd == 0) & (np.abs(n[:, 0]) > 0.4) & np.isin(d.part, (3, 4, 5, 6))
        d.part[nd] = 0
        # Fugenböden zwischen den Blechen: gehören der Zelle bzw. dem festen Nachbarn, sonst flögen Fugen mit davon
        floor = (kd == 0) & self.is_floor(d) & (c[:, 1] < self.belt + 0.02)
        fx = d.part.copy()
        fx[floor & np.isin(fx, (3, 4, 5, 6))] = 0
        hoodfl = floor & (fx == 1)
        fx[hoodfl] = np.where(c[:, 0] < 0, ID["Kotfluegel_L"], ID["Kotfluegel_R"])[hoodfl]
        fx[floor & (fx == 2)] = 0
        d.part = fx
        # schwarzes Dach und Dachleisten: nie Teil einer Tür
        rf = (c[:, 1] > self.dlo_top - 0.004) & np.isin(d.part, (1, 3, 4, 5, 6, 9, 10, 11, 12))
        d.part[rf] = 0
        # Scheibenrahmen vorn und hinten
        for pn in (0, 1):
            if pn in self.panes:
                b = self.panes[pn]
                lo, hi = np.array(b["c"]) - np.array(b["s"]) / 2 - 0.08, np.array(b["c"]) + np.array(b["s"]) / 2 + 0.08
                m = (kd <= 1) & (c > lo).all(1) & (c < hi).all(1) & (np.abs(n[:, 0]) < 0.45) & ~np.isin(d.part, (ID["Wischer"],))
                d.part[m] = b["part"]
        if self.hatch and self.ba is not None:
            d.part[(d.part == ID["Heckklappe"]) & (c[:, 2] < self.hatch_top[0]) & (c[:, 1] > self.belt + 0.12)] = 0
        self.detail = d
        # Innenraum: Türverkleidung geht mit der Tür
        it = self.inner
        ys = it.c[:, 1]
        if self.ba is not None:
            planes = [float(self.z_front(self.belt - 0.1)) + 0.03, self.zmt, float(self.z_rear(self.belt - 0.02)) - 0.01]
        else:
            planes = [float(self.z_front(self.belt - 0.1)) + 0.03, float(self.z_rear(self.belt - 0.02)) - 0.01]
        for z in planes:
            m = (np.abs(it.c[:, 0]) > 0.5) & (np.abs(it.N.mean(1)[:, 0]) > 0.35)
            it, _ = M.clip(it, it.P[..., 2] - z, m)
        c, n = it.c, it.N.mean(1)
        ax = np.abs(c[:, 0])
        ci = M.components(it.P)
        big = np.zeros(len(it), bool)
        for u in range(ci.max() + 1):
            m = ci == u
            if np.ptp(it.P[m][..., 2]) > 1.2 and np.abs(it.P[m][..., 0]).min() > 0.4:
                big[m] = True
        lin = (big | (it.kind() == KIND["DoorTrim"])) & (c[:, 1] < self.belt + 0.02)
        L = c[:, 0] < 0
        a = lin & (c[:, 2] > planes[0]) & (c[:, 2] < planes[1])
        it.part[a] = np.where(L, ID["Tuer_VL"], ID["Tuer_VR"])[a]
        if self.ba is not None:
            a = lin & (c[:, 2] >= planes[1]) & (c[:, 2] < planes[2])
            it.part[a] = np.where(L, ID["Tuer_HL"], ID["Tuer_HR"])[a]
        # Verkleidungsteile dicht hinter der Scheibe; die hellen Säulenverkleidungen bleiben an der Karosserie
        xi = np.interp(np.clip(c[:, 1], self.belt, None), *self.pane_x) - 0.11
        a = (it.part == 0) & (ax > xi) & (c[:, 1] > self.sill + 0.05) & (c[:, 1] < self.dlo_top - 0.01) & (it.kind() != KIND["InteriorLight"])
        dd = self.door_of(np.stack([np.sign(c[:, 0]) * (ax + 0.12), c[:, 1], c[:, 2]], 1), n)
        it.part[a] = dd[a]
        self.planes = planes
        self.inner = it

    def is_wiper(self, lo, hi, kk):
        w = self.panes.get(0)
        sz = hi - lo
        return w is not None and hi[2] < w["c"][2] and lo[1] > self.hood[1][1] - 0.02 and hi[1] < self.belt + 0.22 and sz[1] < 0.12 and sz[2] < 0.14 and sz[0] < 0.75 and lo[2] > self.hood[1][2] - 0.10

    def is_floor(self, d):
        """schmale Bänder: kürzeste Kante um 4,5 mm"""
        L = np.linalg.norm(d.P - d.P[:, [1, 2, 0]], axis=2)
        return L.min(1) < 0.0075

    # ---- Blechinnenseiten, Laibungen, Unterbau -------------------------------------------------------
    def edges_of(self, pid):
        s = self.paint
        m = (s.part == pid) & (s.typ == 0) & ~self.wall
        return s.take(m), M.boundary(s.P[m])[0] if m.any() else np.zeros((0, 2, 3))

    def edge_distance(self):
        s = self.paint
        self.wall = self.gap_walls(s)
        for pid in np.unique(s.part):
            sk, e = self.edges_of(pid)
            m = s.part == pid
            if len(e) == 0:
                continue
            # Randkanten an Leuchten und Grillöffnungen zählen mit: auch dort reißt Kunststoff
            s.E[m] = np.minimum(M.seg_dist(s.P[m].reshape(-1, 3), e[:, 0], e[:, 1]), 0.5).reshape(-1, 3)
        s.E[self.wall] = 0.0

    def shells(self):
        """Innenseite je losem Blech: die Außenhaut nach innen versetzt; Hauben mit eingeprägtem Rahmen"""
        out, det = [], []
        for nm in ("Haube", "Heckklappe", "Kotfluegel_L", "Kotfluegel_R", "Stossfaenger_V", "Stossfaenger_H", "Seitenwand_L", "Seitenwand_R", "Zelle"):
            pid = ID[nm]
            sk, _ = self.edges_of(pid)
            if len(sk) == 0:
                continue
            if nm in ("Seitenwand_L", "Seitenwand_R", "Zelle"):  # nur was bei offener Klappe oder fehlendem Rad sichtbar wird
                c = sk.c
                sk = sk.take((c[:, 1] < self.belt - 0.02) if nm != "Zelle" else (c[:, 1] < self.sill + 0.05) & (np.abs(c[:, 0]) > 0.5))
                if len(sk) == 0:
                    continue
            else:
                sk = M.subdivide(sk, lambda q: np.full(len(q), 0.060))
            P, E = sk.P.reshape(-1, 3), sk.E.reshape(-1)
            if nm in ("Haube", "Heckklappe"):
                t = self.stamping(P, E)
            else:
                t = np.minimum(0.004 + 0.0 * E, 0.004)
            N = sk.N.reshape(-1, 3)
            Q = P - N * t[:, None]
            # Normalen aus der versetzten Fläche, an gemeinsamen Punkten gemittelt
            T = Q.reshape(-1, 3, 3)
            fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            w = M.weld_ids(P)
            acc = np.zeros((w.max() + 1, 3))
            np.add.at(acc, w, np.repeat(fn, 3, 0))
            nn = acc[w]
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
            q = Soup(T, nn.reshape(-1, 3, 3), sk.U, 0.55, pid, -1, 1, E.reshape(-1, 3)).flipped()
            if nm.startswith("Stoss"):
                q.U[:] = [KIND["PlasticBlack"] + 0.02, 0]
                det.append(q)
            else:
                out.append(q)
        return out, det

    def stamping(self, P, E):
        """Tiefe des Innenblechs: umlaufender Rahmen und V-förmige Rippen hoch, Taschen dazwischen tief"""
        x, z = P[:, 0], P[:, 2]
        lo, hi = P.min(0), P.max(0)
        u, v = np.abs(x) / max(hi[0], 1e-6), (z - lo[2]) / (hi[2] - lo[2])
        rim = 1 - M_sm(0.055, 0.085, E)
        rib = 1 - M_sm(0.030, 0.050, np.abs(np.abs(x) - (0.10 + 0.42 * v)) * 0.92)
        rib = np.maximum(rib, 1 - M_sm(0.028, 0.045, np.abs(z - (lo[2] + 0.52 * (hi[2] - lo[2]) + 0.10 * u * u))))
        h = np.maximum(rim, rib)
        edge = M_sm(0.0, 0.016, E)
        return 0.0022 + edge * (0.006 + 0.022 * h)

    def door_bands(self):
        """Falz der Tür (Blechdicke bis zur Verkleidung) und die feste Laibung mit Schweller und Säulen"""
        out = []
        W = self.width() / 2
        for nm in ("Tuer_VL", "Tuer_VR", "Tuer_HL", "Tuer_HR"):
            pid = ID[nm]
            sk, e = self.edges_of(pid)
            if len(e) == 0:
                continue
            sx = -1.0 if nm.endswith("VL") or nm.endswith("HL") else 1.0
            low = e[:, :, 1].max(1) < self.belt - 0.004
            e = e[low]
            L = np.linalg.norm(e[:, 0] - e[:, 1], axis=1)
            e = e[L > 1e-4]
            ctr = np.array([0, 0.5 * (self.sill + self.belt), 0.5 * (e[..., 2].min() + e[..., 2].max())])
            for depth0, depth1, inset, owner in ((0.002, 0.070, 0.006, pid), (0.012, 0.235, -0.004, 0)):
                a, b = e[:, 0].copy(), e[:, 1].copy()

                def off(p, dx, ins):
                    q = p.copy()
                    q[:, 0] -= sx * dx
                    r = (ctr - p) * [0, 1, 1]
                    r /= np.maximum(np.abs(r).max(1, keepdims=True), 1e-6)
                    return q + r * ins

                A0, B0, A1, B1 = off(a, depth0, 0.0 if owner else inset), off(b, depth0, 0.0 if owner else inset), off(a, depth1, inset), off(b, depth1, inset)
                T = np.concatenate([np.stack([A0, B0, B1], 1), np.stack([A0, B1, A1], 1)])
                inw = (ctr - T.mean(1)) * [0, 1, 1]
                inw /= np.maximum(np.linalg.norm(inw, axis=1, keepdims=True), 1e-9)
                fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
                fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
                want = -inw if owner else inw
                fn *= np.sign((fn * want).sum(1, keepdims=True) + 1e-9)
                T, N = M.fix(T, np.repeat(fn[:, None], 3, 1))
                out.append(Soup(T, N, [0.0, 0.0], 0.45 if owner == 0 else 0.6, owner, -1, 1))
        # B-Säule: Kasten zwischen den Türen
        if self.ba is not None:
            for sx in (-1, 1):
                ys = np.linspace(self.sill + 0.01, self.belt + 0.33, 7)
                G = []
                for y in ys:
                    zz = float(self.z_mid(min(y, self.belt))) if y < self.belt else self.zmt
                    x = np.interp(y, [self.sill, self.belt, self.belt + 0.33], [W - 0.075, W - 0.085, W - 0.235])
                    G.append([[sx * (x - 0.10), y, zz - 0.055], [sx * x, y, zz - 0.055], [sx * x, y, zz + 0.055], [sx * (x - 0.10), y, zz + 0.055]])
                G = np.array(G)
                for i, o in ((0, (0, 0, -1)), (1, (sx, 0, 0)), (2, (0, 0, 1))):
                    T, N = M.grid(G[:, i:i + 2], o)
                    out.append(Soup(T, N, [0.0, 0.0], 0.5, 0, -1, 1))
        return out

    def underbody(self):
        """Vorderbau mit Motor, Heckträger und Kofferwanne. Maße folgen dem jeweiligen Modell."""
        P, D = [], []                                            # Lack (Blech in Wagenfarbe), Anbauteile
        h0, h1 = self.hood
        yh = float(h0[1])                                        # Haubenvorderkante
        yb = float(h1[1])
        W = self.width() / 2
        zf, zw = self.zf, self.zwf
        el = "elektro" in self.name

        def det(kind, tn, part="Unterbau_V", ao=0.55, v=0.0):
            T, N = tn
            D.append(Soup(T, N, [KIND[kind] + 0.02, v], ao, ID[part], -1, 2))

        def body(tn, part="Unterbau_V", ao=0.5):
            T, N = tn
            P.append(Soup(T, N, [0.0, 0.0], ao, ID[part], -1, 1))

        bx = lambda *a, **k: M.box(*a, **k)
        # Querträger hinter dem Stoßfänger, leicht gepfeilt, mit Aufprallelementen und Längsträgern
        yt = 0.44 if yh < 0.95 else 0.52
        n = 12
        xs = np.linspace(-0.60, 0.60, n + 1) * W / 0.94
        zc = zf + 0.115 + 0.13 * np.abs(xs / xs[-1]) ** 2.2
        for y0, h in ((yt + 0.035, 0.05), (yt - 0.035, 0.05)):
            G = [[[x, y0 + a * h / 2, z + b * 0.028] for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))] for x, z in zip(xs, zc)]
            G = np.array(G)
            for i, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1))):
                det("Rim", M.grid(G[:, i:i + 2], o), ao=0.7)
        det("Rim", bx((0, yt, zf + 0.128), (1.0 * W, 0.034, 0.02)), ao=0.6)
        for sx in (-1, 1):
            zb = float(np.interp(0.47, xs, zc)) + 0.03
            det("Caliper", bx((sx * 0.47, yt, zb + 0.085), (0.088, 0.105, 0.17)))
            for k in range(3):
                det("Caliper", bx((sx * 0.47, yt, zb + 0.03 + 0.05 * k), (0.098, 0.115, 0.012)))
            det("Caliper", bx((sx * 0.47, yt, zb + 0.18), (0.15, 0.16, 0.012)))
            body(bx((sx * 0.47, yt, 0.5 * (zb + 0.19 + self.hood[1][2] + 0.1)), (0.075, 0.13, self.hood[1][2] + 0.1 - zb - 0.19)))
        # schwarzer Schaumkörper zwischen Träger und Haut
        G = np.array([[[x * 1.04, yt + a * 0.045, z - 0.058 + b * 0.024] for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))] for x, z in zip(xs, zc)])
        for i, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1))):
            det("LampBlack", M.grid(G[:, i:i + 2], o), ao=0.5)
        # Kühlerpaket mit Lamellen, Zarge und Lüfterringen
        zk = zf + 0.30
        y0, y1 = 0.25 + (0.05 if yh > 0.95 else 0.0), yh - 0.12
        kw = 0.37 * W / 0.94
        det("LampBlack", bx((0, (y0 + y1) / 2, zk + 0.012), (2 * kw, y1 - y0, 0.022)), ao=0.6)
        m = 34
        for i in range(m):
            y = y0 + (y1 - y0) * (i + 0.5) / m
            det("Satin", bx((0, y, zk - 0.004), (2 * kw - 0.02, 0.0035, 0.014), 0.001), ao=0.55)
        for sx in (-1, 1):
            det("PlasticBlack", bx((sx * (kw + 0.018), (y0 + y1) / 2, zk + 0.005), (0.045, y1 - y0 + 0.02, 0.06), 0.012))
        det("PlasticBlack", bx((0, (y0 + y1) / 2, zk + 0.075), (2 * kw - 0.01, y1 - y0 - 0.02, 0.055), 0.015))
        det("LampBlack", M.lathe((0, (y0 + y1) / 2, zk + 0.10), (0, (y0 + y1) / 2, zk + 0.16), [(0.0, 0.185), (0.028, 0.185), (0.028, 0.17), (0.006, 0.165)]))
        for i in range(7):
            a = 2 * np.pi * i / 7
            R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])
            T, N = bx((0, 0.09, 0), (0.055, 0.15, 0.007), 0.002, R=np.array([[0.92, 0, 0.39], [0, 1, 0], [-0.39, 0, 0.92]]))
            det("PlasticBlack", (T @ R.T + [0, (y0 + y1) / 2, zk + 0.118], N @ R.T))
        # Schlossträger oben mit Schloss
        yl = yh - 0.055
        G = []
        for x in np.linspace(-0.66, 0.66, 13) * W / 0.94:
            z = h0[2] + 0.075 + 0.24 * abs(x / (0.66 * W / 0.94)) ** 2.4
            G.append([[x, yl - 0.05, z - 0.045], [x, yl, z - 0.035], [x, yl + 0.004, z + 0.04], [x, yl - 0.05, z + 0.05]])
        det("PlasticBlack", M.grid(np.array(G), (0, 1, 0)), ao=0.7)
        det("Caliper", bx((0, yl + 0.012, h0[2] + 0.085), (0.075, 0.03, 0.06)))
        det("Satin", M.tube([(0, yl + 0.02, h0[2] + 0.07), (0, yl + 0.045, h0[2] + 0.07), (0, yl + 0.045, h0[2] + 0.10), (0, yl + 0.02, h0[2] + 0.10)], 0.004, 6))
        # Radhäuser innen, Federbeindome, Stirnwand, Boden
        zc1 = h1[2] + 0.06
        q = self.paint.P[(self.paint.part == ID["Haube"]) & (self.paint.typ == 0)].reshape(-1, 3)
        q = q[q[:, 0] > 0.3]
        hz, hx = curve_of(q, 2, 0, 0.08, q[:, 2].min(), q[:, 2].max() + 0.01, np.max)
        hy = np.array([q[np.abs(q[:, 2] - z) < 0.06][:, 1].min() for z in hz])
        zz = np.linspace(h0[2] + 0.18, zc1, 16)
        for sx in (-1, 1):
            G = []
            for z in zz:
                xe, ye = float(np.interp(z, hz, hx)), float(np.interp(z, hz, hy))
                xi = min(xe - 0.07, 0.60 * W / 0.94)
                arch = max(0.0, 1 - ((z - zw) / (self.rw + 0.10)) ** 2) ** 0.5
                G.append([[sx * (xe + 0.012), ye - 0.022, z], [sx * (xe - 0.022), ye - 0.030, z], [sx * (xe - 0.030), ye - 0.055, z], [sx * (xi + 0.02), ye - 0.075, z],
                          [sx * xi, ye - 0.12, z], [sx * (xi - 0.02), 0.50, z], [sx * (xi - 0.05 - 0.02 * arch), 0.30, z]])
            body(M.grid(np.array(G), (-sx, 0.6, 0)), ao=0.55)
            xd, yd = 0.555 * W / 0.94, float(np.interp(zw, hz, hy)) - 0.075
            body(M.lathe((sx * xd, yd - 0.16, zw), (sx * xd, yd + 0.06, zw), [(0.0, 0.135), (0.15, 0.118), (0.175, 0.095), (0.180, 0.045), (0.180, 0.0)], 28), ao=0.7)
            det("Satin", M.lathe((sx * xd, yd + 0.01, zw), (sx * xd, yd + 0.06, zw), [(0.0, 0.040), (0.016, 0.040), (0.022, 0.014), (0.040, 0.013), (0.040, 0.0)], 16))
            for a in (0.6, 2.7, 4.8):
                b = np.array([sx * xd + 0.072 * np.cos(a), yd + 0.012, zw + 0.072 * np.sin(a)])
                det("Satin", M.lathe(b, b + [0, 0.02, 0], [(0.0, 0.010), (0.010, 0.010), (0.011, 0.005), (0.019, 0.0045), (0.019, 0.0)], 8))
        det("Liner", bx((0, 0.5 * (0.26 + yb - 0.06), zc1 + 0.01), (1.36 * W / 0.94, yb - 0.06 - 0.26, 0.03), 0.01), ao=0.45)
        det("PlasticBlack", bx((0, 0.215, 0.5 * (zf + 0.25 + zc1)), (1.24 * W / 0.94, 0.012, zc1 - zf - 0.25)), ao=0.35)
        # Motor bzw. beim Elektroauto Vorderwagenablage mit Leistungselektronik
        top = float(np.interp(zw + 0.05, hz, hy)) - 0.075
        ez = zw + 0.13
        eng = lambda k, t, ao=0.6: det(k, t, "Motor", ao)
        if el:
            eng("Satin", bx((0, top - 0.17, ez), (0.62, 0.24, 0.46), 0.03))
            eng("PlasticBlack", bx((0, top - 0.035, ez - 0.05), (0.86, 0.05, 0.66), 0.022), 0.8)
            for sx in (-1, 1):
                eng("PlasticBlack", bx((sx * 0.22, top - 0.004, ez - 0.05), (0.30, 0.016, 0.50), 0.007), 0.85)
        else:
            eng("Caliper", bx((0.02, top - 0.27, ez), (0.40, 0.36, 0.52), 0.03), 0.4)
            eng("Satin", bx((0.02, top - 0.115, ez), (0.34, 0.09, 0.50), 0.02), 0.6)
            cx = 0.02
            eng("PlasticBlack", bx((cx, top - 0.028, ez + 0.02), (0.40, 0.055, 0.50), 0.022), 0.85)
            for i in range(5):
                eng("PlasticBlack", bx((cx, top + 0.003, ez - 0.13 + 0.075 * i), (0.30, 0.012, 0.022), 0.005), 0.9)
            eng("Satin", bx((cx, top + 0.004, ez - 0.19), (0.16, 0.008, 0.035), 0.003), 0.9)
            eng("PlasticBlack", M.lathe((cx + 0.13, top - 0.01, ez + 0.20), (cx + 0.13, top + 0.03, ez + 0.20), [(0.0, 0.034), (0.022, 0.034), (0.026, 0.030), (0.026, 0.0)], 18), 0.9)
            for i in range(4):                                   # Ansaugrohre
                z = ez - 0.17 + 0.105 * i
                eng("Satin", M.tube([(cx - 0.17, top - 0.10, z), (cx - 0.24, top - 0.065, z), (cx - 0.30, top - 0.09, z), (cx - 0.315, top - 0.17, z)], 0.023, 10), 0.6)
            eng("PlasticBlack", M.tube([(cx - 0.315, top - 0.18, ez - 0.21), (cx - 0.315, top - 0.18, ez + 0.19)], 0.048, 12), 0.5)
            # Riementrieb vorn am Motor
            for px, py, r in ((0.02, -0.30, 0.075), (0.15, -0.17, 0.045), (-0.12, -0.19, 0.050), (0.13, -0.36, 0.040)):
                a = np.array([px, top + py, ez - 0.262])
                eng("Caliper", M.lathe(a, a + [0, 0, -0.045], [(0.0, 0.020), (0.012, r), (0.036, r), (0.036, r * 0.55), (0.024, r * 0.5), (0.024, 0.0)], 20), 0.5)
            eng("Satin", M.lathe((0.17, top - 0.17, ez - 0.25), (0.17, top - 0.17, ez - 0.10), [(0.0, 0.062), (0.10, 0.066), (0.12, 0.045), (0.12, 0.0)], 18), 0.5)
            eng("Rubber", M.tube([(0.14, top - 0.05, zk + 0.10), (0.16, top - 0.03, zk + 0.18), (0.13, top - 0.05, ez - 0.30), (0.10, top - 0.10, ez - 0.24)], 0.021, 10), 0.6)
        # Batterie, Luftfilter, Ausgleichsbehälter, Sicherungskasten, Leitungen
        ym = float(np.interp(zc1 - 0.2, hz, hy)) - 0.10
        det("LampBlack", bx((-0.44, ym - 0.10, zc1 - 0.18), (0.18, 0.19, 0.26), 0.012), ao=0.6)
        det("PlasticBlack", bx((-0.44, ym - 0.005, zc1 - 0.18), (0.186, 0.02, 0.266), 0.006), ao=0.8)
        for z, k in ((-0.08, "ReflexRed"), (0.08, "LampBlack")):
            det(k, bx((-0.40, ym + 0.012, zc1 - 0.18 + z), (0.05, 0.022, 0.045), 0.008), ao=0.85)
        ya = float(np.interp(zw - 0.32, hz, hy)) - 0.11
        det("PlasticBlack", bx((0.43, ya - 0.075, zw - 0.30), (0.22, 0.16, 0.26), 0.025), ao=0.7)
        det("PlasticBlack", bx((0.43, ya + 0.008, zw - 0.30), (0.19, 0.012, 0.22), 0.005), ao=0.8)
        det("Rubber", M.tube([(0.36, ya - 0.04, zw - 0.18), (0.30, ya - 0.01, zw - 0.08), (0.22, ya - 0.02, zw + 0.06), (0.16, ya - 0.06, zw + 0.16)], 0.034, 12), ao=0.7)
        det("InteriorLight", bx((0.47, ym - 0.05, zc1 - 0.16), (0.17, 0.13, 0.17), 0.04), ao=0.8)
        det("PlasticBlack", M.lathe((0.47, ym + 0.014, zc1 - 0.18), (0.47, ym + 0.05, zc1 - 0.18), [(0.0, 0.036), (0.026, 0.036), (0.030, 0.030), (0.030, 0.0)], 16), ao=0.9)
        det("PlasticBlack", bx((-0.45, ya - 0.05, zw - 0.28), (0.15, 0.10, 0.22), 0.015), ao=0.75)
        for a in ([(-0.38, ya - 0.02, zw - 0.18), (-0.36, ym - 0.03, zw + 0.05), (-0.40, ym + 0.02, zc1 - 0.30)], [(-0.38, ym - 0.0, zc1 - 0.06), (-0.15, ym - 0.02, zc1 - 0.04), (0.38, ym - 0.03, zc1 - 0.05)],
                  [(0.40, ym - 0.10, zc1 - 0.2), (0.30, ym - 0.12, zw + 0.0), (0.28, top - 0.12, zw - 0.35), (0.20, y1 - 0.02, zk + 0.10)]):
            det("Rubber", M.tube(a, 0.010, 8), ao=0.6)
        # Heck: Querträger, Rückwand, Wanne
        zr = self.zr
        yr = 0.47 if yh < 0.95 else 0.58
        xs = np.linspace(-0.62, 0.62, 11) * W / 0.94
        zc = zr - 0.115 - 0.10 * np.abs(xs / xs[-1]) ** 2.2
        G = np.array([[[x, yr + a * 0.055, z + b * 0.03] for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))] for x, z in zip(xs, zc)])
        for i, o in enumerate(((0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1))):
            det("Caliper", M.grid(G[:, i:i + 2], o), "Unterbau_H", 0.7)
        yo = float(np.median(self.tail_y))                       # Ladekante
        xl = float(np.median(self.lid_x)) if len(self.lid_x) else 0.6
        zp = zr - 0.20
        X = np.linspace(-1, 1, 9)
        G = np.array([[[x * (W - 0.13), y, zp + 0.05 * (1 - x * x) + dz] for y, dz in ((0.32, -0.02), (yo - 0.05, 0.0), (yo - 0.012, 0.012), (yo - 0.006, 0.05), (yo - 0.012, 0.075))] for x in X])
        body(M.grid(G, (0, 0.3, 1)), "Unterbau_H", 0.5)
        z0 = self.zwr + 0.02 if not self.hatch else self.zwr - 0.25
        yfl = min(yo - 0.12, 0.62 if yh > 0.95 else 0.50)
        det("Interior", bx((0, yfl, 0.5 * (z0 + zp)), (1.50 * W / 0.94, 0.02, zp - z0 + 0.03), 0.004), "Unterbau_H", 0.4)
        # Radhäuser engen die Wanne ein, dahinter weitet sie sich
        xw = lambda z: (0.52 + 0.20 * float(M_sm(self.zwr + self.rw + 0.02, self.zwr + self.rw + 0.12, z))) * W / 0.94
        for sx in (-1, 1):
            G = np.array([[[sx * xw(z), yfl, z], [sx * (xw(z) + 0.03), yfl + 0.22, z], [sx * max(xl + 0.03, xw(z) + 0.03), self.belt - 0.06, z]] for z in np.linspace(z0, zp + 0.07, 9)])
            det("Interior", M.grid(G, (-sx, 0, 0)), "Unterbau_H", 0.35)
        G = np.array([[[x, yfl, zp - 0.005], [x, yo - 0.02, zp + 0.012]] for x in np.linspace(-0.76, 0.76, 5) * W / 0.94])
        det("Interior", M.grid(G, (0, 0, -1)), "Unterbau_H", 0.4)
        if not self.hatch:
            G = np.array([[[x, yfl, z0], [x, self.belt - 0.10, z0 + 0.02]] for x in np.linspace(-0.6, 0.6, 5)])
            det("Interior", M.grid(G, (0, 0, 1)), "Unterbau_H", 0.3)
        det("Exhaust", M.tube([(0.30, 0.27, zr - 0.46), (-0.30, 0.27, zr - 0.46)], [0.10, 0.10], 18), "Unterbau_H", 0.5)
        return P, D

    # ---- Zusammensetzen ------------------------------------------------------------------------------
    def lmax(self, q):
        """zulässige Kantenlänge: fein an Bug, Heck und Türen, grob an Dach und Schweller"""
        z = q[:, 2]
        r = np.full(len(q), 0.055)
        r[(z < self.zwf + 0.55)] = 0.040
        r[(z > self.zwr - 0.1)] = 0.044
        r[q[:, 1] > self.belt + 0.12] = 0.090
        return r

    def build(self):
        self.split_paint()
        self.split_rest()
        self.edge_distance()
        sh, shd = self.shells()
        P, D = self.underbody()
        bands = self.door_bands()
        paint = M.subdivide(self.paint, self.lmax)
        near = lambda q: np.maximum(self.lmax(q) * 1.8, 0.070)
        detail = M.subdivide(self.detail, near)
        # Kühler, Träger, Bodenblech und Wannen entstehen als Kästen mit Ecken nur an den Enden. Ein Mast drückte sie als Ganzes nach
        # hinten, statt sie zu knicken: Verschoben werden nur Ecken
        under = lambda q: np.where((q[:, 2] < self.zwf + 0.45) | (q[:, 2] > self.zwr + 0.10), 0.075, 0.20)
        P = [M.subdivide(s, under, 7) for s in P]
        D = [M.subdivide(s, under, 7) for s in D]
        paint = Soup.join([paint] + sh + P + bands)
        detail = Soup.join([detail] + shd + D)
        gl = lambda q: np.full(len(q), 0.060)
        self.glass = M.subdivide(self.glass, gl)
        # Verkleidungen fein genug teilen, dass sie einer Beule folgen, und wie den Unterbau zurückweichen lassen (Art 2)
        self.inner = M.subdivide(self.inner, lambda q: np.where(np.abs(q[:, 0]) > self.width() * 0.33, 0.10, 0.30))
        self.inner.typ[:] = 2
        self.out = {"Body": {"CarPaint": paint, "CarDetail": detail}, "Glass": {"Glass": self.glass}, "Interior": {"CarDetail": self.inner}, "Lights": {"LampEmit": self.lights}}
        # Fernmodell: Nummern vom nächsten Teil des Nahmodells
        far = {}
        for (nd, mt), d in self.raw.items():
            if nd != "Far":
                continue
            s = Soup.of(d)
            ref = {"CarPaint": paint, "CarDetail": detail, "Glass": self.glass, "LampEmit": self.lights}[mt]
            m = ref.typ == 0
            i = M.nearest(s.c.astype(np.float32), ref.c[m][:: (2 if m.sum() > 20000 else 1)].astype(np.float32))
            s.part = ref.part[m][:: (2 if m.sum() > 20000 else 1)][i].copy()
            s.pane = ref.pane[m][:: (2 if m.sum() > 20000 else 1)][i].copy()
            if mt == "CarDetail":                                # Räder stecken im Fernmodell fest
                k = s.kind()
                wh = np.isin(k, (KIND["Rubber"], KIND["Rim"], KIND["RimDark"], KIND["BrakeDisc"]))
                s.part[wh] = 0
            far[mt] = s
        self.out["Far"] = far
        for nm in LOOSE:
            pid = ID[nm]
            q = {}
            for nd in ("Body", "Glass", "Lights", "Interior"):
                for mt, s in self.out[nd].items():
                    m = s.part == pid
                    if m.any():
                        q[mt] = Soup.join([q[mt], s.take(m)]) if mt in q else s.take(m)
            if q:
                self.out["Part_%d" % pid] = q
        self.make_meta()
        return self.out

    def hull(self):
        """Hüllkarten der heilen Karosserie: Lage der Außenhaut je Ansicht auf einem groben Raster. Der Verformungsrechner
        braucht sie, um zu wissen, wie weit hinter der Oberfläche ein Gitterpunkt liegt."""
        P = np.concatenate([s.P[(s.typ == 0) & ~np.isin(s.part, (13, 14, 24, 25, 26))].reshape(-1, 3) for s in list(self.out["Body"].values()) + [self.glass]])
        lo, hi = P.min(0), P.max(0)
        out = {}
        for nm, a, sg, u, v, nu, nv in (("front", 2, 1, 0, 1, 20, 10), ("rear", 2, -1, 0, 1, 20, 10), ("left", 0, 1, 2, 1, 40, 10), ("right", 0, -1, 2, 1, 40, 10), ("top", 1, -1, 2, 0, 40, 12)):
            g = np.full((nv, nu), np.nan)
            i = np.clip(((P[:, u] - lo[u]) / (hi[u] - lo[u]) * nu).astype(int), 0, nu - 1)
            j = np.clip(((P[:, v] - lo[v]) / (hi[v] - lo[v]) * nv).astype(int), 0, nv - 1)
            f = np.full((nv, nu), np.inf)
            np.minimum.at(f, (j, i), P[:, a] * sg)
            g[np.isfinite(f)] = f[np.isfinite(f)]
            while np.isnan(g).any():                             # Lücken aus den Nachbarn füllen
                q = np.pad(g, 1, constant_values=np.nan)
                nb = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]])
                with np.errstate(all="ignore"):
                    import warnings
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        m = np.nanmean(nb, 0)
                g = np.where(np.isnan(g), m, g)
            out[nm] = dict(nu=nu, nv=nv, u0=round(float(lo[u]), 3), u1=round(float(hi[u]), 3), v0=round(float(lo[v]), 3), v1=round(float(hi[v]), 3), d=np.round(g * sg, 3).reshape(-1).tolist())
        return out

    def make_meta(self):
        parts = {}
        for pid, nm in enumerate(PARTS):
            q = [s.P[s.part == pid].reshape(-1, 3) for nd in ("Body", "Glass", "Lights", "Interior") for s in self.out[nd].values() if (s.part == pid).any()]
            if not q:
                continue
            q = np.concatenate(q)
            parts[str(pid)] = dict(name=nm, lo=q.min(0).round(3).tolist(), hi=q.max(0).round(3).tolist(), tris=len(q) // 3)
        q = np.concatenate([s.P.reshape(-1, 3) for s in self.out["Body"].values()])
        self.meta = dict(body=self.body_box, source=hashlib.sha1(open(self.src, "rb").read()).hexdigest(), lo=q.min(0).round(3).tolist(), hi=q.max(0).round(3).tolist(), half_width=round(self.width() / 2, 3),
                         belt=round(float(self.belt), 3), sill=round(float(self.sill), 3), hood_front=round(float(self.hood[0][2]), 3), hood_rear=round(float(self.hood[1][2]), 3),
                         hood_y0=round(float(self.hood[0][1]), 3), hood_y1=round(float(self.hood[1][1]), 3), hatch=self.hatch, door_front=round(float(self.fr[:, 1].min()), 3),
                         door_mid=None if self.zmt is None else round(self.zmt, 3), door_rear=round(self.zrt, 3), axle_f=round(float(self.zwf), 3), axle_r=round(float(self.zwr), 3),
                         wheel_r=round(float(self.rw), 3), parts=parts, panes={str(k): v for k, v in self.panes.items()}, hull=self.hull())


def M_sm(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    av = sys.argv[1:]
    opt = {}
    for k in ("--ziel", "--bild"):
        if k in av:
            i = av.index(k)
            opt[k] = av[i + 1]
            del av[i:i + 2]
    out = opt.get("--ziel", os.path.join(CARS, "damage"))
    os.makedirs(out, exist_ok=True)
    # erst alle prüfen, dann bauen: Was der Bau nicht kennt, ließe er sonst ohne Meldung weg
    wrong = 0
    for nm in av or MODELS:
        src = os.path.join(CARS, nm + ".glb")
        for text in precheck.check(src) if os.path.exists(src) else []:
            print("FALSCH %s: %s" % (nm, text))
            wrong += 1
    if wrong:
        sys.exit(1)
    for nm in av or MODELS:
        src = os.path.join(CARS, nm + ".glb")
        if not os.path.exists(src):
            print("fehlt:", src)
            continue
        print(nm)
        t0, c0 = time.time(), time.process_time()
        c = Car(nm, src)
        c.build()
        st = M.write_glb(os.path.join(out, nm + ".glb"), c.out, dict(source=c.meta["source"]))
        json.dump(c.meta, open(os.path.join(out, nm + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))
        part_points.add(out, nm)
        print("  %.1f MB" % (os.path.getsize(os.path.join(out, nm + ".glb")) / 1e6), {k: v for k, v in st.items() if not k.startswith("Part")})
        print("  %.0f s, davon %.0f s gerechnet" % (time.time() - t0, time.process_time() - c0))       # der Rest ist Bremse oder Pause
        print("  Teile:", {v["name"]: v["tris"] for v in c.meta["parts"].values()})
        if "--bild" in opt:
            import preview
            b = os.path.join(opt["--bild"], nm)
            preview.sheet(c, b)
            preview.sheet(c, b, hide=[ID[k] for k in LOOSE], name="offen", views=[((-3.4, 2.4, -4.4), (0, 0.6, -0.9)), ((3.6, 2.2, 4.4), (0, 0.65, 0.6)), ((-4.6, 1.5, 0.4), (0, 0.7, 0.1)), ((0.01, 4.4, -2.6), (0, 0.6, -1.5))])


if __name__ == "__main__":
    main()
