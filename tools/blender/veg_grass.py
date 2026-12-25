"""Graskarten (Rasen, Wiese, Rispen, Kräuter, Brennnessel, Ampfer, Waldgras) aus fotografierten Halmen und Blättern
(ambientCG Foliage001/002/003/004/006, Poly Haven nettle_plant, weed_plant_02, dandelion_01; alles CC0).

Jeder Halm ist ein Fotostreifen, der entlang einer gebogenen Mittellinie aufgetragen wird; hintere Halme zuerst und
dunkler. Blüten (Schafgarbe, Margerite, Flockenblume, Hahnenfuß, Gänseblümchen, Klee) werden gezeichnet.

Aufruf:  python tools/blender/veg_grass.py <quellen> <ausgabe>
Ergebnis: rohe Mip-Ketten + pack.json für godot/scripts/dev/veg_pack.gd (veg_grass_col), Vorschau g_<name>.png
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_pack as VP  # noqa: E402
import veg_sprays as VS  # noqa: E402

OUT = 512
SS = 4
N = OUT * SS
# Karte: Breite und Höhe in m (muss zu ground_cover.gd CARDS passen)
CARDS = {"rasen": (.36, .12), "klee": (.36, .12), "wiese": (.55, .55), "rispen": (.55, .75), "kraut": (.55, .70),
         "nessel": (.60, .85), "ampfer": (.42, .32), "waldgras": (.50, .32)}


def comps(col, al, minfrac=.0015, thr=.4):
    lab, _ = ndimage.label(ndimage.binary_dilation(al > thr, iterations=2))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == i + 1
        if m.sum() < minfrac * al.size:
            continue
        out.append((VS.srgb2lin(col[sl]), al[sl] * m))
    return out


def acg(root, n, **k):
    d = VS.fetch(root, n)
    p = f"{d}/{n}_2K-PNG_"
    return comps(VS.read(p + "Color.png", "RGB"), VS.read(p + "Opacity.png", "L"), **k)


def ph(root, n, boxes):
    """Ausschnitte (Anteile x0, y0, x1, y1, Drehung in 90°-Schritten); nur das größte zusammenhängende Teil"""
    c, a = VS.read(f"{root}/{n}/Diffuse.png", "RGB"), VS.read(f"{root}/{n}/Alpha.png", "L")
    s, out = c.shape[0], []
    for x0, y0, x1, y1, r in boxes:
        q = (slice(int(y0 * s), int(y1 * s)), slice(int(x0 * s), int(x1 * s)))
        m = ndimage.binary_opening(a[q] > .5, iterations=5)
        lab, k = ndimage.label(m)
        big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
        m = ndimage.binary_dilation(lab == big, iterations=6) * a[q]
        ys, xs = np.nonzero(m > .5)
        t = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        out.append((np.rot90(VS.srgb2lin(c[q])[t], r), np.rot90(m[t], r)))
    return out


class Card:
    def __init__(self, name):
        self.w, self.h = CARDS[name]
        self.rgb = np.zeros((N, N, 3), np.float32)
        self.a = np.zeros((N, N), np.float32)

    def px(self, x, y):
        return (x / self.w + .5) * N, (1 - y / self.h) * N

    def strip(self, src, base, ang, length, width, bend, shade=1.0, tint=(1, 1, 1), flip=False):
        """Streifen src (Fuß unten) entlang eines Bogens: ang = Neigung am Fuß, bend = zusätzliche Neigung zur Spitze"""
        rgb, al = src
        H, W = al.shape
        k = N / self.w
        nv = int(length * k * 1.5) + 4
        nu = int(width * k * 1.6) + 4
        v = np.linspace(0, 1, nv)
        th = ang + bend * v ** 1.6
        dl = length / nv
        cx = base[0] + np.cumsum(np.sin(th)) * dl
        cy = base[1] + np.cumsum(np.cos(th)) * dl
        u = np.linspace(-.5, .5, nu)
        X = cx[:, None] + np.cos(th)[:, None] * u * width
        Y = cy[:, None] - np.sin(th)[:, None] * u * width
        sx = np.clip(((-u if flip else u) + .5) * (W - 1), 0, W - 1).astype(int)
        sy = np.clip((1 - v) * (H - 1), 0, H - 1).astype(int)
        A = al[sy][:, sx] > .5
        C = rgb[sy][:, sx] * np.float32(tint) * shade
        px, py = self.px(X, Y)
        px, py = px.astype(int), py.astype(int)
        ok = A & (px >= 2) & (px < N - 2) & (py >= 2) & (py < N)
        self.rgb[py[ok], px[ok]] = C[ok]
        self.a[py[ok], px[ok]] = 1
        return cx[-1], cy[-1], th[-1]

    def blob(self, x, y, rx, ry, col, rot=0.0, soft=.25):
        """gefüllte Ellipse mit Helligkeitsabfall nach unten"""
        k = N / self.w
        R = int(max(rx, ry) * k * (self.w / self.h if self.h < self.w else 1.0)) + 2
        px, py = self.px(x, y)
        ys, xs = np.mgrid[int(py) - R:int(py) + R + 1, int(px) - R:int(px) + R + 1]
        dx, dy = (xs - px) / N * self.w, -(ys - py) / N * self.h
        c, s = np.cos(rot), np.sin(rot)
        a, b = (dx * c + dy * s) / rx, (-dx * s + dy * c) / ry
        ok = (a * a + b * b < 1) & (xs >= 2) & (xs < N - 2) & (ys >= 2) & (ys < N)
        sh = 1 + soft * b
        self.rgb[ys[ok], xs[ok]] = (np.float32(col) * sh[..., None])[ok]
        self.a[ys[ok], xs[ok]] = 1


def save(card, name, out):
    a = card.a.reshape(OUT, SS, OUT, SS).mean((1, 3))
    c = (card.rgb * card.a[..., None]).reshape(OUT, SS, OUT, SS, 3).mean((1, 3)) / np.maximum(a, 1e-4)[..., None]
    idx = ndimage.distance_transform_edt(a < .3, return_distances=False, return_indices=True)
    c = c[idx[0], idx[1]]
    # dünne Halme: Alpha anheben, damit die Schwelle 0,5 sie nicht zerhackt
    a = np.clip(a * 1.5, 0, 1)
    img = np.dstack([VS.lin2srgb(c), a]).astype(np.float32)
    Image.fromarray((img * 255 + .5).astype(np.uint8), "RGBA").save(f"{out}/g_{name}.png")
    open(f"{out}/veg_grass_{name}.raw", "wb").write(b"".join(m.tobytes() for m in VP.mips_leaf(img)))
    green = (a > .5)
    mean = c[green].mean(0)
    print(name, "Deckung %.2f" % green.mean(), "Mittel", np.round(mean, 3), flush=True)
    return [round(float(x), 4) for x in mean]


def norm(srcs, target):
    """Fotostreifen auf eine gemeinsame mittlere Farbe bringen, Zeichnung und Streuung bleiben"""
    m = np.mean([(r * a[..., None]).sum((0, 1)) / a.sum() for r, a in srcs], 0)
    g = np.float32(target) / m
    return [(np.clip(r * g, 0, 1), a) for r, a in srcs]


def main():
    root, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(11)
    U = rng.uniform
    tall = lambda l: [x for x in l if x[1].shape[0] > x[1].shape[1] * 3.5]
    b1 = norm(tall(acg(root, "Foliage001")), (.058, .092, .026))
    b6 = norm(tall(acg(root, "Foliage006")), (.062, .100, .024))
    blades = b1 + b6
    f2 = norm(tall(acg(root, "Foliage002")), (.135, .108, .062))
    f3 = norm(acg(root, "Foliage003", minfrac=.0008), (.105, .120, .052))
    f3 = [x for x in f3 if x[1].shape[0] > x[1].shape[1] * 1.4]
    f4 = norm(tall(acg(root, "Foliage004", minfrac=.0006)), (.125, .118, .066))
    nettle = norm(ph(root, "nettle_plant", [(.02, .06, .19, .24, 0), (.35, .14, .55, .34, 0), (.38, .62, .60, .84, 0), (.02, .26, .20, .46, 0)]), (.040, .072, .018))
    dock = norm(ph(root, "weed_plant_02", [(.25, .02, .68, .29, 3), (.15, .48, .68, .78, 1), (.38, .74, .92, .99, 1)]), (.052, .090, .024))
    dand = norm(ph(root, "dandelion_01", [(.02, .21, .17, .95, 0), (.31, .75, .88, .99, 1)]), (.060, .098, .024))
    mean = {}

    def grass(c, n, lo, hi, w, lean, bend, dry=.06, x=.46, tint=(1, 1, 1), dark=.45):
        for i in range(n):
            f = i / n                                        # hinten -> vorn
            s = blades[rng.integers(len(blades))]
            t = np.float32(tint) * U(.8, 1.22) * np.float32([U(.9, 1.15), 1, U(.85, 1.1)])
            if U() < dry:
                t = t * np.float32([2.3, 1.45, 1.7])
            px = np.clip(rng.normal(0, x * .55), -x, x) * c.w
            a = px / c.w * lean + rng.normal(0, lean * .35)
            c.strip(s, (px * .75, -.01), a, U(lo, hi) * c.h, U(.75, 1.25) * w, np.sign(a + 1e-6) * abs(rng.normal(0, bend)), dark + (1 - dark) * f, t, U() < .5)

    c = Card("rasen")
    grass(c, 190, .45, .98, .0034, .55, .7, dry=.05)
    mean["rasen"] = save(c, "rasen", out)

    c = Card("klee")
    grass(c, 90, .4, .95, .0034, .6, .7, dry=.04)
    for i in range(46):                                      # Weißklee: drei rundliche Blättchen mit hellem Winkel
        x, y, s, r0 = U(-.42, .42) * c.w, U(.12, .62) * c.h, U(.006, .0095), U(0, 6.28)
        g = np.float32([.040, .082, .022]) * U(.7, 1.25)
        for k in range(3):
            q = r0 + k * 2.094
            ex, ey = x + np.cos(q) * s * .85, y + np.sin(q) * s * .5
            c.blob(ex, ey, s * .8, s * .55, g * U(.9, 1.1), rot=q * .5)
            c.blob(x + np.cos(q) * s * .75, y + np.sin(q) * s * .42, s * .3, s * .1, g * 1.7, rot=q + 1.57)
    for i in range(5):                                       # Gänseblümchen, von schräg oben
        x, y = U(-.4, .4) * c.w, U(.6, .92) * c.h
        c.strip(blades[0], (x, 0), 0, y, .0012, 0, .8)
        for k in range(18):
            q = k / 18 * 6.283
            c.blob(x + np.cos(q) * .0062, y + np.sin(q) * .003, .0038, .0011, (.62, .61, .58), rot=np.arctan2(np.sin(q) * .5, np.cos(q)))
        c.blob(x, y + .0004, .0032, .0018, (.55, .36, .03))
    mean["klee"] = save(c, "klee", out)

    c = Card("wiese")
    grass(c, 150, .45, .97, .0052, .5, .85, dry=.13)
    mean["wiese"] = save(c, "wiese", out)

    c = Card("rispen")
    grass(c, 95, .3, .68, .005, .5, .8, dry=.18)
    for i in range(20):
        L = U(.62, .97) * c.h
        x = np.clip(rng.normal(0, .2), -.32, .32) * c.w
        lean, bend, sh = x / c.w * .5, rng.normal(0, .3), U(.75, 1.15)
        if i % 5 < 1:                                        # Knäuelgras/Reitgras: ganzer Halm mit Rispe
            s = f2[rng.integers(len(f2))]
            c.strip(s, (x, 0), lean, L, min(L * s[1].shape[1] / s[1].shape[0], .045), bend, sh, (1, 1, 1), U() < .5)
        else:                                                # Trespe, Rispengras: Ähre sitzt auf eigenem Halm
            s = (f4 if i % 5 < 4 else f3)[rng.integers(3)]
            e = U(.09, .15)
            ex, ey, th = c.strip(b1[1], (x, 0), lean, L - e, .0022, bend * .5, sh, (1.5, 1.15, 1.2))
            c.strip(s, (ex, ey - .01), th, e, e * min(s[1].shape[1] / s[1].shape[0], .5), bend * .8, sh, (1, 1, 1), U() < .5)
    grass(c, 40, .2, .5, .005, .5, .8, dry=.12, dark=.9)
    mean["rispen"] = save(c, "rispen", out)

    c = Card("kraut")
    grass(c, 80, .3, .7, .005, .5, .8, dry=.14)
    for i in range(13):
        kind = ["garbe", "garbe", "marg", "flocke", "hahn"][i % 5]
        x = np.clip(rng.normal(0, .22), -.36, .36) * c.w
        L = U(.6, .93) * c.h
        ex, ey, th = c.strip(b1[1], (x * .7, 0), x / c.w * .4, L, .0034, rng.normal(0, .15), .85, (1.1, 1.0, 1.0))
        for k in range(5):                                   # Stängelblätter
            f = U(.15, .75)
            c.strip(dand[rng.integers(2)], (x * .7 + (ex - x * .7) * f, ey * f), U(.5, 1.2) * rng.choice([-1, 1]), U(.03, .07), .010, .5, U(.6, .95), (.95, .95, 1.05))
        if kind == "garbe":
            for k in range(150):
                q, r = U(0, 6.283), np.sqrt(U()) * .034
                w = U(.72, 1.05)
                c.blob(ex + np.cos(q) * r, ey + np.sin(q) * r * .28 - (r / .034) ** 2 * .006, .0030, .0021, np.float32([.60, .58, .53]) * w, soft=.4)
        elif kind == "marg":
            for k in range(20):
                q = k / 20 * 6.283
                c.blob(ex + np.cos(q) * .015, ey + np.sin(q) * .0065, .0095, .0024, np.float32([.66, .66, .63]) * U(.85, 1.05), rot=np.arctan2(np.sin(q) * .43, np.cos(q)))
            c.blob(ex, ey + .001, .0075, .0042, (.56, .34, .02), soft=.4)
        elif kind == "flocke":
            c.blob(ex, ey - .006, .006, .008, (.05, .055, .025))
            for k in range(46):
                q = U(-1.4, 1.4)
                c.blob(ex + np.sin(q) * .011, ey + np.cos(q) * .010, .0011, .0065, np.float32([.27, .055, .30]) * U(.7, 1.3), rot=-q)
        else:
            for k in range(7):
                dx, dy = rng.normal(0, .03), U(-.05, .0)
                for m in range(5):
                    q = m / 5 * 6.283
                    c.blob(ex + dx + np.cos(q) * .0045, ey + dy + np.sin(q) * .0022, .0042, .0028, np.float32([.62, .44, .015]) * U(.85, 1.1), soft=.35)
    grass(c, 35, .2, .5, .005, .5, .8, dry=.10, dark=.9)
    mean["kraut"] = save(c, "kraut", out)

    c = Card("nessel")
    stems = sorted([(np.clip(rng.normal(0, .22), -.34, .34) * c.w, U(.5, .97) * c.h) for _ in range(12)], key=lambda q: -q[1])
    for i, (x, L) in enumerate(stems):
        sh = .42 + .58 * i / len(stems)
        lean = x / c.w * .5 + rng.normal(0, .08)
        top = L * np.cos(lean)
        c.strip(b1[1], (x * .8, 0), lean, L, .0045, 0, sh, (1.0, .85, .8))
        k = 0
        y = U(.10, .22)
        while y < top - .02:
            f = y / top
            size = .115 * (1 - .66 * f ** 1.8) * U(.8, 1.12)
            for side in (-1, 1):                              # kreuzgegenständig: jedes zweite Paar zeigt nach vorn
                front = k % 2 == 1
                a = side * (U(1.15, 1.75) if not front else U(1.9, 2.6))
                c.strip(nettle[rng.integers(4)], (x * .8 + np.tan(lean) * y, y), a, size * (1.0 if not front else .8), size * U(.42, .66), side * U(.2, .8), sh * U(.72, 1.25), (1, 1, 1), side < 0)
            y += (.062 - .030 * f) * U(.85, 1.2)
            k += 1
        for q in range(5):
            c.strip(nettle[q % 4], (x * .8 + np.tan(lean) * top, top - .012), (q - 2) * .55, .034, .019, 0, sh * 1.15)
    mean["nessel"] = save(c, "nessel", out)

    c = Card("ampfer")
    grass(c, 40, .3, .8, .0045, .6, .8, dry=.08)
    for i in range(15):
        s = (dock + dand)[rng.integers(5)]
        x = rng.normal(0, .13)
        L = U(.45, .9) * c.h
        c.strip(s, (np.clip(x, -.2, .2) * c.w, -.005), x * 3.4, L, L * U(.22, .34), np.sign(x) * U(.3, 1.0), .5 + .5 * i / 15, np.float32([1, 1, 1]) * U(.8, 1.2), U() < .5)
    mean["ampfer"] = save(c, "ampfer", out)

    c = Card("waldgras")
    grass(c, 70, .4, .97, .0034, .8, 1.1, dry=.10, tint=(.82, .9, .95))
    mean["waldgras"] = save(c, "waldgras", out)

    json.dump({"veg_grass_col": dict(size=OUT, kind="bc3", layers=[f"veg_grass_{n}.raw" for n in CARDS], meta=dict(mean=[mean[n] for n in CARDS]))},
              open(f"{out}/pack.json", "w"), indent=1)


if __name__ == "__main__":
    main()
