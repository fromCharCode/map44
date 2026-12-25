"""Zweigkarten für Bäume, Hecken und Sträucher aus fotografierten Einzelblättern (ambientCG/Poly Haven, CC0).

Jede Karte zeigt einen Zweig von rund einem Meter Länge mit Blättern in wahrer Größe (Linde 8 cm, Birke 5 cm …).
Die Blätter werden als frei im Raum gedrehte Ebenen in Tiefenreihenfolge übereinandergelegt; Farbe, Alpha und
Normalen entstehen im selben Durchlauf, tiefer liegende Blätter bekommen den Schatten der darüberliegenden.

Aufruf (Python 3 mit numpy, scipy, Pillow):
  python tools/blender/veg_sprays.py <quellen> <ausgabe> [schicht ...]
<quellen>: Ordner mit den entpackten Archiven (LeafSet004/, …, pine_tree_01/). Fehlende werden geladen.
Ausgabe je Schicht: <name>_col.png (sRGB + Alpha), <name>_nrm.png (Tangentenraum, y nach oben), Atlas 2 x 2 Zweige.
Verpackt wird das Ergebnis mit veg_pack.py + godot/scripts/dev/veg_pack.gd.
"""
from __future__ import annotations

import io
import math
import os
import sys
import urllib.request
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

CELL = 1024          # Arbeitsauflösung je Zweig, Ausgabe wird halbiert
OUT_CELL = 512
UA = {"User-Agent": "asset-fetch/1.0"}
ACG = "https://ambientcg.com/get?file=%s_2K-PNG.zip"

# Schicht -> Zielfarbe (linear, Mittel über die Blattfläche), Blattquelle, Blattlänge in m, Aufbau
LAYERS = {
    "linde":    dict(src="LeafSet004", col=(0.047, 0.088, 0.022), leaf=0.085, kind="broad", node=0.024, side=0.062, fill=1.0),
    "ahorn":    dict(src="LeafSet010", col=(0.055, 0.100, 0.022), leaf=0.125, kind="broad", node=0.040, side=0.095, fill=1.0, opposite=True),
    "platane":  dict(src="LeafSet010", col=(0.066, 0.108, 0.032), leaf=0.150, kind="broad", node=0.046, side=0.105, fill=1.0),
    "kastanie": dict(src="LeafSet014", col=(0.040, 0.080, 0.018), leaf=0.230, kind="broad", node=0.085, side=0.170, fill=1.1, opposite=True, palm=True),
    "eiche":    dict(src="LeafSet016", col=(0.048, 0.082, 0.021), leaf=0.100, kind="broad", node=0.032, side=0.085, fill=1.0, tuft=True),
    "birke":    dict(src="LeafSet024", col=(0.064, 0.108, 0.028), leaf=0.052, kind="hang", node=0.021, side=0.060, fill=1.0),
    "pappel":   dict(src="LeafSet023", col=(0.056, 0.098, 0.030), leaf=0.075, kind="broad", node=0.024, side=0.066, fill=1.0, rot=-90),
    "kiefer":   dict(src="pine_tree_01", col=(0.038, 0.058, 0.026), leaf=0.185, kind="pine", node=0.07, side=0.085, fill=1.0),
    "fichte":   dict(src="LeafSet019", col=(0.024, 0.042, 0.019), leaf=0.280, kind="spruce", node=0.06, side=0.040, fill=1.0, rot=90),
    "obst":     dict(src="LeafSet024", col=(0.050, 0.088, 0.024), leaf=0.070, kind="broad", node=0.026, side=0.068, fill=1.0),
    "hecke":    dict(src="LeafSet014", col=(0.044, 0.086, 0.019), leaf=0.075, kind="broad", node=0.026, side=0.060, fill=1.15),
    "farn":     dict(frond=True),
}


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def fetch(root, name):
    d = os.path.join(root, name)
    if os.path.isdir(d):
        return d
    if name == "pine_tree_01":
        os.makedirs(d)
        base = "https://dl.polyhaven.org/file/ph-assets/Models/png/1k/pine_tree_01/pine_tree_01_twig_%s_1k.png"
        for k in ("diff", "alpha", "nor_gl"):
            b = urllib.request.urlopen(urllib.request.Request(base % k, headers=UA), timeout=120).read()
            open(os.path.join(d, "twig_%s.png" % k), "wb").write(b)
        return d
    b = urllib.request.urlopen(urllib.request.Request(ACG % name, headers=UA), timeout=300).read()
    zipfile.ZipFile(io.BytesIO(b)).extractall(d)
    return d


def fetch_1k(root, name):
    d = os.path.join(root, name)
    if not os.path.isdir(d):
        b = urllib.request.urlopen(urllib.request.Request("https://ambientcg.com/get?file=%s_1K-JPG.zip" % name, headers=UA), timeout=300).read()
        zipfile.ZipFile(io.BytesIO(b)).extractall(d)
    return d


def read(p, mode):
    return np.asarray(Image.open(p).convert(mode), dtype=np.float32) / 255.0


class Leaf:
    """Ein freigestelltes Blatt: lineare Farbe, Alpha, Normale; Stielansatz unten Mitte, Spitze oben."""

    def __init__(self, rgb, a, n):
        self.rgb, self.a, self.n = rgb, a, n
        h, w = a.shape
        ys, xs = np.nonzero(a > 0.5)
        foot = ys >= ys.max() - max(2, h * 0.02)
        self.base = (float(xs[foot].mean()), float(ys.max()))
        self.h = float(ys.max() - ys.min() + 1)
        self.cache = {}

    def scaled(self, px):
        """auf Blattlänge px verkleinert (Stufen von 12 %), damit die Affintransformation nicht flimmert"""
        k = int(round(math.log(max(px, 6.0)) / math.log(1.12)))
        if k not in self.cache:
            f = min(1.0, 1.12 ** k / self.h)
            W, H = max(3, int(round(self.a.shape[1] * f))), max(3, int(round(self.a.shape[0] * f)))
            # Farbe vormultipliziert skalieren, sonst zieht der Hintergrund Säume in die Blattkante
            pre = np.dstack([self.rgb * self.a[..., None], self.a, self.n])
            ch = [np.asarray(Image.fromarray(pre[..., i]).resize((W, H), Image.BOX if f < 0.5 else Image.LANCZOS)) for i in range(7)]
            self.cache[k] = (np.dstack(ch), f)
        return self.cache[k]


def load_leaves(root, spec):
    d = fetch(root, spec["src"])
    if spec["kind"] == "pine":
        col, al, nr = read(d + "/twig_diff.png", "RGB"), read(d + "/twig_alpha.png", "L"), read(d + "/twig_nor_gl.png", "RGB")
        # nur die beiden Nadelzweige; der Rest des Atlas sind Zapfen, Rinde und Einzelnadeln
        s = col.shape[0]
        boxes = [(int(.02 * s), int(.03 * s), int(.23 * s), int(.44 * s), 0), (int(.66 * s), int(.32 * s), int(.95 * s), int(.53 * s), 90)]
        raw = []
        for x0, y0, x1, y1, r in boxes:
            c, a, n = col[y0:y1, x0:x1], al[y0:y1, x0:x1], nr[y0:y1, x0:x1]
            lab, _ = ndimage.label(a > 0.25, np.ones((3, 3)))   # nur den Zweig, nicht die Nachbarteile im Ausschnitt
            big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
            raw.append((c, a * ndimage.binary_dilation(lab == big, iterations=2), n, r))
    else:
        f = [x for x in os.listdir(d) if x.endswith("_Color.png")][0][:-10]
        col, al, nr = read(f"{d}/{f}_Color.png", "RGB"), read(f"{d}/{f}_Opacity.png", "L"), read(f"{d}/{f}_NormalGL.png", "RGB")
        lab, cnt = ndimage.label(al > 0.4)
        raw = []
        for sl in ndimage.find_objects(lab):
            hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            if hh * ww < 0.004 * al.size:
                continue
            y0, y1, x0, x1 = max(sl[0].start - 3, 0), sl[0].stop + 3, max(sl[1].start - 3, 0), sl[1].stop + 3
            raw.append((col[y0:y1, x0:x1], al[y0:y1, x0:x1], nr[y0:y1, x0:x1], spec.get("rot", 0)))
    out = []
    for c, a, n, r in raw:
        n = n * 2.0 - 1.0
        if r:
            k = (r // 90) % 4
            c, a, n = np.rot90(c, k), np.rot90(a, k), np.rot90(n, k)
            for _ in range(k):                     # Normalen mitdrehen (90° gegen den Uhrzeigersinn)
                n = np.dstack([-n[..., 1], n[..., 0], n[..., 2]])
        out.append([srgb2lin(np.ascontiguousarray(c)), np.ascontiguousarray(a), np.ascontiguousarray(n)])
    # Farbe auf den Zielwert der Art bringen: Helligkeitsmuster (Adern, Flecken) bleibt, Farbton wird gedämpft
    m = np.concatenate([o[0][o[1] > 0.6] for o in out])
    mean = m.mean(axis=0)
    tgt = np.array(spec["col"])
    lum = np.array([0.2126, 0.7152, 0.0722])
    for o in out:
        l = (o[0] @ lum) / (mean @ lum)
        hue = o[0] / np.maximum(o[0] @ lum, 1e-4)[..., None] / (mean / (mean @ lum))
        l = np.clip(l, 0.25, 2.2) ** 0.85
        o[0] = tgt * l[..., None] * np.clip(hue, 0.6, 1.7) ** 0.45
        o[2][..., :2] *= 1.3
        o[2] /= np.maximum(np.linalg.norm(o[2], axis=2, keepdims=True), 1e-4)
    return [Leaf(*o) for o in out]


def rot3(yaw, tilt, roll):
    """Blattebene: erst Rollen um die Längsachse, dann Kippen der Spitze nach hinten/vorn, dann Drehen in der Bildebene"""
    cr, sr, ct, st, cy, sy = math.cos(roll), math.sin(roll), math.cos(tilt), math.sin(tilt), math.cos(yaw), math.sin(yaw)
    Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    Rx = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


class Canvas:
    def __init__(self, n):
        self.n = n
        self.rgb = np.zeros((n, n, 3), np.float32)      # vormultipliziert
        self.a = np.zeros((n, n), np.float32)
        self.nrm = np.zeros((n, n, 3), np.float32)

    def put(self, leaf, x, y, length, yaw, tilt, roll, gain=(1, 1, 1), shade=0.42, wide=1.0):
        """Blatt mit Stielansatz bei (x, y) [px, y nach unten], Spitze zeigt bei yaw = 0 nach oben"""
        src, f = leaf.scaled(length)
        sc = length / (leaf.h * f)
        R = rot3(yaw, tilt, roll)
        flip = R[2, 2] < 0
        # Bild-y zeigt nach unten: Vorzeichen in beiden Räumen drehen
        M = np.array([[R[0, 0], -R[0, 1]], [-R[1, 0], R[1, 1]]]) * sc @ np.diag([wide, 1.0])
        if abs(np.linalg.det(M)) < 0.05 * sc * sc:
            return
        h, w = src.shape[:2]
        bx, by = leaf.base[0] * f, leaf.base[1] * f
        cs = np.array([[0 - bx, 0 - by], [w - bx, 0 - by], [0 - bx, h - by], [w - bx, h - by]]) @ M.T + [x, y]
        x0, y0 = np.floor(cs.min(0)).astype(int) - 10
        x1, y1 = np.ceil(cs.max(0)).astype(int) + 10
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.n), min(y1, self.n)
        if x1 - x0 < 3 or y1 - y0 < 3:
            return
        Mi = np.linalg.inv(M)
        off = Mi @ np.array([x0 + 0.5 - x, y0 + 0.5 - y]) + [bx, by]
        co = (Mi[0, 0], Mi[0, 1], off[0], Mi[1, 0], Mi[1, 1], off[1])
        ch = [np.asarray(Image.fromarray(src[..., i]).transform((x1 - x0, y1 - y0), Image.AFFINE, co, Image.BILINEAR)) for i in range(7)]
        a = np.clip(ch[3], 0, 1)
        col = np.dstack(ch[:3]) * np.array(gain)
        n = np.dstack(ch[4:]) @ R.T
        if flip:
            n = -n
            col = col * [1.25, 1.18, 1.5]                # Blattunterseite: heller, matter
        w_ = (slice(y0, y1), slice(x0, x1))
        # Schatten des Blatts auf alles darunter, leicht nach unten versetzt
        sh = ndimage.gaussian_filter(np.roll(a, (5, 2), (0, 1)), 6.0)
        self.rgb[w_] *= (1 - shade * np.clip(sh, 0, 1))[..., None]
        ia = (1 - a)[..., None]
        self.rgb[w_] = self.rgb[w_] * ia + col
        self.nrm[w_] = self.nrm[w_] * ia + n * a[..., None]
        self.a[w_] = self.a[w_] * (1 - a) + a

    def stroke(self, p, q, r0, r1, col):
        """Zweigstück als schattierter Rundstab"""
        x0, x1 = int(min(p[0], q[0]) - r0 - 3), int(max(p[0], q[0]) + r0 + 4)
        y0, y1 = int(min(p[1], q[1]) - r0 - 3), int(max(p[1], q[1]) + r0 + 4)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.n), min(y1, self.n)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
        d = np.array(q, float) - p
        L = max(np.hypot(*d), 1e-3)
        t = np.clip(((xx - p[0]) * d[0] + (yy - p[1]) * d[1]) / (L * L), 0, 1)
        r = r0 + (r1 - r0) * t
        dx, dy = xx - p[0] - t * d[0], yy - p[1] - t * d[1]
        dist = np.hypot(dx, dy)
        a = np.clip(r - dist + 0.5, 0, 1)
        s = np.clip((dx * -d[1] + dy * d[0]) / L / np.maximum(r, 0.5), -1, 1)
        nx, ny = s * -d[1] / L, -s * d[0] / L
        n = np.dstack([nx, ny, np.sqrt(np.clip(1 - s * s, 0, 1))])
        w_ = (slice(y0, y1), slice(x0, x1))
        ia = (1 - a)[..., None]
        self.rgb[w_] = self.rgb[w_] * ia + np.array(col) * a[..., None] * (0.75 + 0.25 * n[..., 2:3])
        self.nrm[w_] = self.nrm[w_] * ia + n * a[..., None]
        self.a[w_] = self.a[w_] * (1 - a) + a


def compound(leaves, rng):
    """Rosskastanie: fünf bis sieben Fiederblättchen handförmig an einem Stiel"""
    N = 640
    cv = Canvas(N)
    k = rng.choice([5, 7, 7])
    c = (N * 0.5, N * 0.60)
    cv.stroke((N * 0.5, N - 8), c, 4, 3.5, (0.07, 0.10, 0.03))
    order = sorted(range(k), key=lambda i: -abs(i - (k - 1) / 2))
    for i in order:
        t = (i - (k - 1) / 2) / ((k - 1) / 2)
        L = N * 0.60 * (1.0 - 0.42 * abs(t) ** 1.4) * rng.uniform(0.94, 1.04)
        lf = leaves[rng.integers(len(leaves))]
        cv.put(lf, c[0], c[1], L, -t * 1.9 + rng.uniform(-.06, .06), rng.uniform(-.2, .35), rng.uniform(-.35, .35), shade=0.35, wide=0.62)
    a = np.maximum(cv.a, 1e-4)[..., None]
    n = cv.nrm / np.maximum(np.linalg.norm(cv.nrm, axis=2, keepdims=True), 1e-4)
    return Leaf((cv.rgb / a).astype(np.float32), cv.a, n.astype(np.float32))


def bez(p0, p1, p2, n):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2


def spray(spec, leaves, rng, variant):
    """ein Zweig auf CELL x CELL Pixel; 1 m Kartenhöhe = CELL"""
    cv = Canvas(CELL)
    P = CELL
    wood = np.array((0.060, 0.050, 0.034)) if spec["kind"] != "hang" else np.array((0.050, 0.032, 0.022))
    items = []                  # (Tiefe, Funktion)
    kind = spec["kind"]

    def leaf(x, y, L, yaw, z, droop=0.3):
        lf = leaves[rng.integers(len(leaves))]
        b = rng.normal(1.0, 0.10)
        w = rng.normal(0.0, 0.05)
        g = (b * (1 + w), b, b * (1 - w))
        tl, ro = rng.normal(droop, 0.35), rng.normal(0.0, 0.45)
        items.append((z, lambda: cv.put(lf, x, y, L * P, yaw, tl, ro, g)))

    def twig(p, q, r0, r1, z, bend=0.0):
        d = q - p
        mid = (p + q) / 2 + np.array([-d[1], d[0]]) * bend
        pts = bez(p, mid, q, max(4, int(np.hypot(*d) / 24)))
        for i in range(len(pts) - 1):
            a0, a1 = i / (len(pts) - 1), (i + 1) / (len(pts) - 1)
            items.append((z, lambda i=i, a0=a0, a1=a1: cv.stroke(pts[i], pts[i + 1], r0 + (r1 - r0) * a0, r0 + (r1 - r0) * a1, wood)))
        return pts

    def along(pts, s):
        seg = np.hypot(*np.diff(pts, axis=0).T)
        cs = np.concatenate([[0], np.cumsum(seg)])
        i = min(np.searchsorted(cs, s, side="right") - 1, len(seg) - 1)
        f = (s - cs[i]) / max(seg[i], 1e-3)
        d = (pts[i + 1] - pts[i]) / max(seg[i], 1e-3)
        return pts[i] + (pts[i + 1] - pts[i]) * f, math.atan2(-d[0], -d[1]), cs[-1]

    LL = spec["leaf"]
    if kind in ("broad", "pine", "spruce"):
        # Gabelzweig: zwei bis vier Triebe verschiedener Länge aus einem Fuß. Ein einzelner Leittrieb mit gleichmäßig
        # langen Seitentrieben ergäbe den Umriss eines großen Blatts, und die Krone sähe geschuppt aus.
        foot = np.array([P * 0.5, P * 0.995])
        twigs = []
        fan = {0: (-.52, .02, .50), 1: (-.30, .36), 2: (-.62, -.16, .30, .66), 3: (-.40, .10, .58)}[variant % 4]
        if kind == "spruce":
            fan = (0.0,)
        for fi, a0 in enumerate(fan):
            a0 = a0 + rng.uniform(-.07, .07)
            reach = (0.965 - LL * 0.62) * (1.0 - 0.42 * abs(a0)) * rng.uniform(0.74, 1.0)
            start = foot + np.array([0.0, -P * rng.uniform(0.0, 0.16)]) * (fi != len(fan) // 2)
            end = start + np.array([math.sin(a0), -math.cos(a0)]) * P * reach
            end = np.clip(end, P * (LL * .55 + .015), P * (1 - LL * .55 - .015))
            z0 = rng.uniform(-1, 1)
            main = twig(start, end, 4.2, 1.6, z0 - .03, rng.uniform(-.10, .10))
            total = along(main, 0)[2]
            twigs.append((main, total, z0))
            s, k = total * rng.uniform(.10, .22), rng.integers(2)
            while s < total * 0.93:
                t = s / total
                for sd in ((1, -1) if spec.get("opposite") or kind == "spruce" else ((1,) if k % 2 else (-1,))):
                    if kind != "spruce" and rng.uniform() < .14:
                        continue                                 # abgestorbener oder abgebrochener Seitentrieb
                    p, yaw, _ = along(main, s)
                    ang = yaw + sd * rng.uniform(0.6, 1.1) * (1.1 - 0.35 * t)
                    if kind == "spruce":
                        env = (math.sin(math.pi * min(1.0, 0.16 + 0.84 * t) ** 0.78)) ** 0.75
                        ln = P * (0.47 * env * rng.uniform(0.75, 1.08) - LL * 0.45)
                    else:
                        ln = P * (0.30 * (1.05 - t * .75) * rng.uniform(0.35, 1.15) - LL * 0.25)
                    if ln < P * 0.03:
                        continue
                    d = np.array([-math.sin(ang), -math.cos(ang)])
                    z = z0 + rng.uniform(-.5, .5)
                    q = np.clip(p + d * ln, P * (LL * .5 + .012), P * (1 - LL * .5 - .012))
                    ln = float(np.hypot(*(q - p)))
                    if ln < P * .02:
                        continue
                    twigs.append((twig(p, q, 2.4, 1.0, z - 0.02, -sd * rng.uniform(.02, .14)), ln, z))
                s += P * spec["side"] * rng.uniform(0.8, 1.25) * (2 if spec.get("opposite") else 1) * 0.55
                k += 1
        for pts, ln, z in twigs:
            if kind == "pine":
                # Kiefer: Nadelbüschel sitzen am Triebende, der innere Zweigteil ist kahl
                L = LL * rng.uniform(0.85, 1.15)
                p, yaw, tt = along(pts, max(0.0, ln - L * P * 0.55))
                leaf(p[0], p[1], L, yaw, z, 0.0)
                if tt > L * P * 1.1:
                    p, yaw, tt = along(pts, max(0.0, ln - L * P * 1.05))
                    leaf(p[0], p[1], L * 0.9, yaw + rng.uniform(-.3, .3), z - .1, 0.0)
                    leaf(p[0], p[1], L * 0.75, yaw + rng.choice([-1, 1]) * rng.uniform(.4, .7), z - .05, 0.0)
                continue
            if kind == "spruce":
                L = min(LL, ln / P * 1.15)
                p, yaw, tt = along(pts, max(0.0, ln - L * P * 0.85))
                leaf(p[0], p[1], L, yaw, z, 0.0)
                continue
            n = max(1, int(ln / (P * spec["node"]) * spec["fill"]))
            for i in range(n):
                p, yaw, _ = along(pts, ln * (i + rng.uniform(.2, .8)) / n)
                sd = 1 if (i % 2) else -1
                if ln > P * .45 and i < n * .12:
                    continue                                     # Fuß der Triebe ist kahl
                grow = 1.0 if ln < P * 0.4 else 0.85
                leaf(p[0], p[1], LL * rng.uniform(0.72, 1.12) * grow, yaw + sd * rng.uniform(0.55, 1.25), z + rng.uniform(-.25, .25))
            p, yaw, _ = along(pts, ln)
            for _ in range(3 if spec.get("tuft") else 1):  # Eiche: Blätter büschelig am Triebende
                leaf(p[0], p[1], LL * rng.uniform(0.85, 1.12), yaw + rng.uniform(-.35, .35) * (2.4 if spec.get("tuft") else 1), z + .3)
    else:
        # hängende Birkenzweige: mehrere dünne Ruten, die von der oberen Kante herabhängen (Karte steht kopf:
        # Zweigbasis bleibt unten im Bild, das Modell richtet die Karte nach unten aus)
        for i in range(16):
            x = P * (0.5 + (i - 7.5) * 0.016 + rng.uniform(-.02, .02))
            z = rng.uniform(-1, 1)
            ln = P * rng.uniform(0.55, 0.95)
            q = np.array([P * np.clip(0.5 + (i - 7.5) * 0.058 + rng.uniform(-.05, .05), .06, .94), P * 0.99 - ln])
            pts = twig(np.array([x, P * 0.995]), q, 2.2, 0.9, z - 0.02, rng.uniform(-.12, .12))
            tot = along(pts, 0)[2]
            n = int(tot / (P * spec["node"]))
            for j in range(n):
                if j < n * 0.10:
                    continue
                p, yaw, _ = along(pts, tot * (j + rng.uniform(.2, .8)) / n)
                leaf(p[0], p[1], LL * rng.uniform(0.7, 1.12), yaw + (1 if j % 2 else -1) * rng.uniform(.5, 1.2), z + rng.uniform(-.2, .2), 0.2)
            leaf(q[0], q[1], LL, along(pts, tot)[1], z, 0.1)
    items.sort(key=lambda it: it[0])
    for _, fn in items:
        fn()
    return cv


class Plain:
    """Zeichenfläche mit den Feldern, die finish() erwartet"""

    def __init__(self, a, rgb, nrm):
        self.a, self.rgb, self.nrm = a, rgb, nrm


def frond(rng, variant):
    """Wurmfarn, ein Wedel von unten nach oben: Fiederpaare an der Spindel, jede Fieder mit abgerundeten Fiederchen"""
    n = CELL
    im = Image.new("RGB", (n, n)); al = Image.new("L", (n, n)); nm = Image.new("RGB", (n, n), (128, 128, 255))
    di, da, dn = ImageDraw.Draw(im), ImageDraw.Draw(al), ImageDraw.Draw(nm)

    def poly(pts, lin, nrm):
        p = [(float(x), float(y)) for x, y in pts]
        c = tuple(int(v) for v in np.clip(lin2srgb(np.array(lin)) * 255, 0, 255))
        di.polygon(p, fill=c); da.polygon(p, fill=255)
        dn.polygon(p, fill=tuple(int(v) for v in (np.array(nrm) / np.linalg.norm(nrm) * .5 + .5) * 255))

    sway = rng.uniform(-.05, .05)
    def axis(t):
        return np.array([n * (.5 + sway * math.sin(t * 2.4)), n * (.985 - .955 * t)])
    pairs = 25 + variant
    green = np.array([.052, .092, .024]) * rng.uniform(.9, 1.12)
    for i in range(pairs):
        t = .17 + .81 * (i / (pairs - 1)) ** .93
        prof = min(1.0, .46 + (t - .17) * 1.9) * (1 - ((t - .17) / .83) ** 1.35) ** .95 + .012
        for side in (-1, 1):
            if rng.uniform() < .03:
                continue
            L = .235 * n * prof * rng.uniform(.93, 1.05)
            ang = math.radians(80 - 32 * t + rng.normal(0, 2.5))
            b = axis(t + side * .004)
            d = np.array([side * math.sin(ang), -math.cos(ang)])
            q = np.array([-d[1], d[0]])
            shade = green * rng.uniform(.82, 1.16) * np.array([rng.uniform(.92, 1.15), 1, rng.uniform(.9, 1.1)])
            k = max(4, int(L / (.0125 * n)))
            for j in range(k):
                s = (j + .5) / k
                c = b + d * L * s + np.array([0, -1]) * L * .10 * s * s
                w = (.0215 * n * (1 - s) ** .55 + .0015 * n) * (.45 + .55 * prof)
                h = L / k * .50
                for u in (-1, 1):
                    f = np.array([(0, -h), (.55 * w, -h * 1.02), (.88 * w, -h * .55), (w, 0.0), (.82 * w, h * .6), (.5 * w, h * .92), (0, h)])
                    lean = .42
                    pts = [c + q * u * x + d * (y + x * lean) for x, y in f]
                    lit = shade * (1.10 if u * side > 0 else .93) * rng.uniform(.93, 1.07)
                    poly(pts, lit, [q[0] * u * .30, -q[1] * u * .30, 1.0])
            e = b + d * L * .97 + np.array([0, -1]) * L * .09
            rib = q * .0011 * n
            poly([b - rib * 1.6, b + rib * 1.6, e + rib * .4, e - rib * .4], green * [1.5, 1.35, 1.5], [0, 0, 1])
    ts = np.linspace(0, 1, 24)
    mid = np.array([axis(t) for t in ts]); wd = np.interp(ts, [0, .2, 1], [.0075, .0052, .0012]) * n
    poly(np.concatenate([mid + np.c_[wd, wd * 0], (mid - np.c_[wd, wd * 0])[::-1]]), [.085, .088, .034], [0, 0, 1])
    a = (np.asarray(al, np.float32) / 255)[..., None]
    return Plain(a, srgb2lin(np.asarray(im, np.float32) / 255) * a, (np.asarray(nm, np.float32) / 255 * 2 - 1) * a)


def finish(cv):
    """auf OUT_CELL verkleinern; Farbe und Normale in den durchsichtigen Bereich fortsetzen (keine dunklen Säume)"""
    f = CELL // OUT_CELL
    def dn(x):
        return x.reshape(OUT_CELL, f, OUT_CELL, f, -1).mean((1, 3))
    a = dn(cv.a)[..., 0]
    rgb, n = dn(cv.rgb), dn(cv.nrm)
    # Rand der Karte freihalten, sonst laufen Nachbarzweige beim Verkleinern ineinander
    a[:3] = a[-1:] = 0
    a[:, :3] = a[:, -3:] = 0
    w = np.where(a > 0.35, a, 0.0)[..., None]
    c = rgb * (w > 0) ; m = n * (w > 0) ; wa = w.copy()
    acc_c, acc_n, acc_w = c.copy(), m.copy(), wa.copy()
    for s in (1, 2, 4, 8, 16, 32, 64):
        acc_c += ndimage.gaussian_filter(c, (s, s, 0)) * 0.05 ** (1 + math.log2(s) * 0.4)
        acc_n += ndimage.gaussian_filter(m, (s, s, 0)) * 0.05 ** (1 + math.log2(s) * 0.4)
        acc_w += ndimage.gaussian_filter(wa, (s, s, 0)) * 0.05 ** (1 + math.log2(s) * 0.4)
    mean = c.sum((0, 1)) / wa.sum()
    col = (acc_c + mean * 1e-7) / (acc_w + 1e-7)
    nn = acc_n + [0, 0, 1e-6]
    nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9)
    return col, a, nn


def main():
    src, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or list(LAYERS)
    os.makedirs(out, exist_ok=True)
    for nm in names:
        spec = LAYERS[nm]
        rng = np.random.default_rng(sum(map(ord, nm)) * 7)
        leaves = [] if spec.get("frond") else load_leaves(src, spec)
        if spec.get("palm"):
            leaves = [compound(leaves, rng) for _ in range(6)]
        col = np.zeros((OUT_CELL * 2, OUT_CELL * 2, 4), np.float32)
        nrm = np.zeros((OUT_CELL * 2, OUT_CELL * 2, 3), np.float32)
        cov = []
        for v in range(4):
            c, a, n = finish(frond(rng, v) if spec.get("frond") else spray(spec, leaves, rng, v))
            w_ = (slice((v // 2) * OUT_CELL, (v // 2 + 1) * OUT_CELL), slice((v % 2) * OUT_CELL, (v % 2 + 1) * OUT_CELL))
            col[w_] = np.dstack([lin2srgb(c), a])
            nrm[w_] = n * 0.5 + 0.5
            cov.append(float((a > .5).mean()))
        Image.fromarray((col * 255 + 0.5).astype(np.uint8)).save(f"{out}/{nm}_col.png")
        Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{out}/{nm}_nrm.png")
        m = col[..., 3] > .5
        print(nm, len(leaves), "Blattbilder, Deckung", [round(c, 2) for c in cov], "Mittel linear", np.round(srgb2lin(col[..., :3][m]).mean(0), 3), flush=True)


if __name__ == "__main__":
    main()
