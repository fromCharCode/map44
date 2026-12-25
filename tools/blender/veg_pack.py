"""Rindentexturen angleichen und alle Vegetationstexturen als rohe Mip-Ketten ablegen (Eingabe für
godot/scripts/dev/veg_pack.gd, das daraus komprimierte Texture2DArrays macht).

Mip-Stufen der Laubkarten behalten den Flächenanteil über der Alphaschwelle: ohne das werden Kronen mit der
Entfernung löchrig und verschwinden, weil gemittelte Alphawerte unter 0,5 fallen.

Aufruf:  python tools/blender/veg_pack.py <quellen> <karten> <ausgabe>
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veg_sprays as VS  # noqa: E402
import veg_trees as VT  # noqa: E402

# Rindenschicht -> Quelle (ambientCG), Zielfarbe linear, Farbigkeit der Quelle. Auf die Helligkeit trockener Rinde hebt sie erst
# RINDE in veg.gdshaderinc. Wer hier hellere Werte einträgt, muss den Faktor dort senken
BARK = {
    "furche": ("Bark007", (0.112, 0.098, 0.080), .55),
    "schuppe": ("Bark004", (0.128, 0.115, 0.098), .8),
    "platane": ("Bark009", (0.255, 0.235, 0.165), .9),
    "eiche": ("Bark012", (0.098, 0.082, 0.063), .55),
    "birke": (None, (0.40, 0.385, 0.35), 1.0),
    "kiefer": ("Bark014", (0.120, 0.078, 0.052), .9),
    "glatt": ("Bark003", (0.115, 0.107, 0.090), .5),
}


def down(x):
    h, w = x.shape[:2]
    return x.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))


def mips_plain(img, srgb):
    x = img.astype(np.float32)
    if srgb:
        x[..., :3] = VS.srgb2lin(x[..., :3])
    out = []
    while True:
        y = x.copy()
        if srgb:
            y[..., :3] = VS.lin2srgb(y[..., :3])
        out.append((np.clip(y, 0, 1) * 255 + .5).astype(np.uint8))
        if x.shape[0] == 1:
            return out
        x = down(x)


def mips_leaf(img):
    """Farbe alphagewichtet mitteln, Alpha je Stufe so strecken, dass die Deckung bei 0,5 gleich bleibt"""
    a = img[..., 3].astype(np.float32)
    lin = VS.srgb2lin(img[..., :3].astype(np.float32))
    cov = (a > .5).mean()
    w = np.maximum(a, .02)[..., None]
    acc, wa, al = lin * w, w, a[..., None]
    out = []
    while True:
        c = VS.lin2srgb(acc / wa)
        s = al[..., 0]
        if s.shape[0] > 4 and len(out):
            lo, hi = 1.0, 6.0
            for _ in range(18):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if (s * m > .5).mean() < cov else (lo, m)
            s = s * hi
        out.append((np.clip(np.dstack([c, s]), 0, 1) * 255 + .5).astype(np.uint8))
        if a.shape[0] >> len(out) == 0:
            return out
        acc, wa, al = down(acc), down(wa), down(al)


def tile_noise(n, beta, sx, sy, seed):
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.normal(size=(n, n)))
    fy, fx = np.meshgrid(np.fft.fftfreq(n) * n * sy, np.fft.fftfreq(n) * n * sx, indexing="ij")
    k = np.hypot(fx, fy)
    k[0, 0] = 1e9
    x = np.fft.ifft2(f / np.maximum(k, 1.5) ** (beta / 2)).real
    return (x - x.mean()) / x.std()


def square(x):
    """hochkante Quellen (512 x 1024) nebeneinanderlegen, sie kacheln waagerecht"""
    h, w = x.shape[:2]
    return np.concatenate([x] * (h // w), 1) if h > w else x


def birch(src):
    """weiße Ringelborke mit waagerechten Lentizellen und dunklen, rissigen Stellen (Risse aus Bark001)"""
    n = 1024
    d = VS.fetch_1k(src, "Bark001")
    dark = square(VS.srgb2lin(VS.read(f"{d}/Bark001_1K-JPG_Color.jpg", "RGB")))
    dn = square(VS.read(f"{d}/Bark001_1K-JPG_NormalGL.jpg", "RGB"))
    big = tile_noise(n, 2.6, 1.0, 1.9, 1) + .35 * tile_noise(n, 1.8, .6, 2.6, 2)
    m = VS_smooth(1.15, 1.75, big)[..., None]
    fine = tile_noise(n, 1.5, .18, 2.2, 3)
    wht = np.array([.47, .455, .42]) * (1 + .10 * fine[..., None]) * (1 + .10 * tile_noise(n, 2.2, 1, 1, 4)[..., None])
    len_ = VS_smooth(2.0, 2.7, tile_noise(n, 1.1, .16, 1.7, 5) + .3 * tile_noise(n, 2.2, 1, 1, 6))[..., None]
    wht = wht * (1 - .72 * len_) + np.array([.16, .12, .09]) * len_ * .5
    col = wht * (1 - m) + dark / dark.mean() * .055 * m
    h = -len_[..., 0] * .6 + fine * .10
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2, mode="wrap"))
    nr = np.dstack([-gx * 2.0, gy * 2.0, np.ones((n, n))])
    nr /= np.linalg.norm(nr, axis=2, keepdims=True)
    return col, (nr * .5 + .5) * (1 - m) + dn * m


def VS_smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    src, cards, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    arrays = {}

    def put(arr, layer, kind, mips):
        fn = f"{arr}_{layer}.raw"
        with open(f"{out}/{fn}", "wb") as f:
            for m in mips:
                f.write(m.tobytes())
        arrays.setdefault(arr, dict(size=mips[0].shape[0], kind=kind, layers=[]))["layers"].append(fn)

    def rgba(x):
        return np.dstack([x, np.ones(x.shape[:2], x.dtype)]) if x.shape[2] == 3 else x
    for i, nm in enumerate(VT.LEAF):
        c = VS.read(f"{cards}/{nm}_col.png", "RGBA")
        put("veg_leaf_col", i, "bc3", mips_leaf(c))
        n = np.asarray(Image.open(f"{cards}/{nm}_nrm.png").convert("RGB").resize((512, 512), Image.BOX), np.float32) / 255
        put("veg_leaf_nrm", i, "bc5", mips_plain(rgba(n), False))
    for i, nm in enumerate(VT.BARK):
        s, tgt, sat = BARK[nm]
        if s is None:
            col, nr = birch(src)
        else:
            d = VS.fetch_1k(src, s)
            col, nr = square(VS.srgb2lin(VS.read(f"{d}/{s}_1K-JPG_Color.jpg", "RGB"))), square(VS.read(f"{d}/{s}_1K-JPG_NormalGL.jpg", "RGB"))
        lum = col @ [.2126, .7152, .0722]
        mean = col.mean((0, 1))
        hue = col / np.maximum(lum, 1e-3)[..., None] / (mean / lum.mean())
        l = (lum / lum.mean()) ** .9
        col = np.array(tgt) * (l / l.mean())[..., None] * np.clip(hue, .5, 2) ** sat
        put("veg_bark_col", i, "bc1", mips_plain(rgba(VS.lin2srgb(col).astype(np.float32)), True))
        put("veg_bark_nrm", i, "bc5", mips_plain(rgba(nr.astype(np.float32)), False))
        Image.fromarray((np.clip(VS.lin2srgb(col), 0, 1) * 255).astype(np.uint8)).save(f"{out}/bark_{nm}.png")
    json.dump(arrays, open(f"{out}/pack.json", "w"), indent=1)
    print({k: (v["size"], len(v["layers"])) for k, v in arrays.items()})


if __name__ == "__main__":
    main()
