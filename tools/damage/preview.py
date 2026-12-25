"""Einfache Vorschau ohne Grafikkarte: Dreiecke werden dicht mit Punkten belegt und mit Tiefenpuffer gezeichnet, je Bauteil eine Farbe."""
import colorsys
import struct
import zlib

import numpy as np


np.seterr(all="ignore")                                         # Accelerate meldet bei Matrixprodukten Scheinfehler


def png(path, img):
    h, w, _ = img.shape
    raw = b"".join(b"\0" + img[y].tobytes() for y in range(h))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))


def render(P, N, col, eye, tgt, fov=35.0, size=(1100, 620), step=0.0035):
    P, N = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3)
    ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    n = np.maximum(1, np.ceil(ar / step ** 2 * 1.6)).astype(int)
    i = np.repeat(np.arange(len(P)), n)
    r = np.random.default_rng(1).random((len(i), 2))
    f = r.sum(1) > 1
    r[f] = 1 - r[f]
    b = np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1)[..., None]
    q, m, c = (P[i] * b).sum(1), (N[i] * b).sum(1), col[i]
    eye, tgt = np.array(eye, float), np.array(tgt, float)
    d = tgt - eye
    d /= np.linalg.norm(d)
    rt = np.cross(d, [0, 1, 0])
    rt /= np.linalg.norm(rt)
    up = np.cross(rt, d)
    v = q - eye
    z = v @ d
    w, h = size
    k = h / 2 / np.tan(np.radians(fov / 2))
    x, y = (v @ rt / z * k + w / 2).astype(int), (h / 2 - v @ up / z * k).astype(int)
    face = -(m * v).sum(1) > 0
    ok = (z > 0.05) & (x >= 0) & (x < w) & (y >= 0) & (y < h) & face
    x, y, z, m, c = x[ok], y[ok], z[ok], m[ok], c[ok]
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    s = 0.35 + 0.65 * np.clip(m @ np.array([0.4, 0.8, -0.45]), 0, 1)
    o = np.argsort(-z)
    img = np.full((h, w, 3), 235, np.uint8)
    img[y[o], x[o]] = np.clip(c[o] * s[o, None] * 255, 0, 255).astype(np.uint8)
    return img


def palette(k):
    return np.array(colorsys.hsv_to_rgb((k * 0.381) % 1.0, 0.65 if k else 0.0, 0.95 if k else 0.6))


def sheet(car, base, hide=(), only=None, name="teile", views=None):
    P, N, C = [], [], []
    for nd in ("Body", "Glass", "Lights", "Interior"):
        for mt, s in car.out[nd].items():
            m = ~np.isin(s.part, hide)
            if only is not None:
                m &= np.isin(s.part, only)
            P.append(s.P[m])
            N.append(s.N[m])
            pal = np.array([palette(k) for k in range(40)])
            c = pal[s.part[m]]
            c = np.where((s.typ[m] == 1)[:, None], c * 0.75, c)
            if mt == "CarDetail":
                c = c * 0.7
            if nd == "Glass":
                c = 0.5 * c + 0.5
            C.append(c)
    P, N, C = np.concatenate(P), np.concatenate(N), np.concatenate(C)
    views = views or [((-4.6, 2.0, -5.0), (0, 0.65, -0.2)), ((4.6, 2.2, 5.2), (0, 0.65, 0.3)), ((-5.2, 1.0, 0.2), (0, 0.7, 0.1)), ((0.5, 5.6, -2.6), (0, 0.6, -0.4))]
    im = [render(P, N, C, e, t) for e, t in views]
    png(base + "_" + name + ".png", np.vstack([np.hstack(im[:2]), np.hstack(im[2:4])]) if len(im) >= 4 else np.hstack(im))
