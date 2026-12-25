"""Feinstruktur der Schadensmaske: eine kachelbare Textur, deren Kanäle auf gleichverteilte Werte 0..1 gebracht sind.
Ein Schwellwert t im Shader legt dadurch genau den Flächenanteil 1 - t frei.
  R Kratzer (entlang u), G Abplatzer, B Wolken, A feine Beulen

Dazu damage_crumple.png: Knickmuster für zerknülltes Blech als kachelbarer Würfel (CR³ Punkte, als Bogen aus 12 x 8 Schichten).
Weiche Wellen mit wenigen scharfen, auslaufenden Knicken. RGB Steigung in Gitterkoordinaten
(-2..2), A Höhe (-1..1). Vorab gerechnet, weil dieselbe Rechnung im Shader jede Variante minutenlang übersetzen ließ.

  <python mit numpy> tools/damage/texture.py <zielordner> [nur_knicke]
"""
import struct
import sys
import zlib

import numpy as np

N = 512
rng = np.random.default_rng(7)


def noise(beta, stretch=(1.0, 1.0), lo=0.0, hi=1e9):
    f = np.fft.fftfreq(N) * N
    fy, fx = np.meshgrid(f * stretch[1], f * stretch[0], indexing="ij")
    r = np.hypot(fx, fy)
    r[0, 0] = 1
    a = np.where((r >= lo) & (r <= hi), r ** (-beta), 0)
    a[0, 0] = 0
    return np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * a).real


def rank(a):
    o = np.empty(a.size)
    o[np.argsort(a, axis=None, kind="stable")] = np.linspace(0, 1, a.size)
    return o.reshape(a.shape)


def scratches():
    img = np.zeros((N, N))
    y0, x0 = np.mgrid[0:N, 0:N]
    for _ in range(620):
        ln = int(rng.uniform(30, 420))
        x, y = rng.uniform(0, N, 2)
        sl = rng.normal(0, 0.035)
        cv = rng.normal(0, 0.00012)
        w = rng.choice([0.55, 0.8, 1.3, 2.4], p=[0.45, 0.3, 0.18, 0.07])
        h = rng.uniform(0.35, 1.0)
        t = np.arange(ln)
        yy = y + sl * t + cv * t * t
        env = np.minimum(1, np.minimum(t, ln - 1 - t) / 14.0) * h
        for k in range(-3, 4):
            yi = np.floor(yy).astype(int) + k
            c = np.clip(1.2 - np.abs(yi + 0.5 - yy) / w, 0, 1) * env
            np.maximum.at(img, (yi % N, ((x + t).astype(int)) % N), c)
    return img + 0.16 * rank(noise(0.6, (5.0, 1.0))) + 0.10 * rank(noise(1.6))


CN, CR, CW = 6, 96, 12              # Gitterzellen und Bildpunkte je Kante, Schichten je Bogenzeile


def swell(r, n, m):
    """Weiches kachelbares Rauschen auf m³ Punkten: n Zufallswerte je Kante, kubisch geglättet, Streuung 1"""
    t = np.arange(m) / m * n
    i = np.floor(t).astype(int)
    f = t - i
    w = np.zeros((m, n), np.float32)
    k = np.arange(m)
    for o, c in ((-1, (1 - f) ** 3 / 6), (0, (4 - 6 * f ** 2 + 3 * f ** 3) / 6), (1, (1 + 3 * f + 3 * f ** 2 - 3 * f ** 3) / 6), (2, f ** 3 / 6)):
        w[k, (i + o) % n] += c.astype(np.float32)
    a = r.standard_normal((n, n, n)).astype(np.float32)
    for _ in range(3):
        a = np.tensordot(a, w, (0, 1))                      # je Durchgang eine Achse, danach stehen sie wieder in Reihenfolge
    return (a - a.mean()) / a.std()


def step3(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def crumple():
    """Beulen mit wenigen Knicken: Blech legt sich in weiche, große Wellen. Scharf wird es nur dort, wo zwei Wellen gegen-
    einander drücken, und jeder Knick läuft nach beiden Seiten aus. Rückgabe: Steigung je Zelle (xyz) und Höhe, Achsen x, y, z"""
    r = np.random.default_rng(23)
    m = CR * 2
    h = 0.46 * swell(r, CN, m) + 0.10 * swell(r, CN * 2, m)
    for amp in (0.62, 0.50):
        c = swell(r, CN, m)
        run = step3(0.25, 1.15, swell(r, CN, m))            # wo der Knick steht und wie er ausläuft
        h += amp * run * (np.sqrt(c * c + 0.05 ** 2) - 0.8)
        del c, run
    h -= h.mean()
    g = np.stack([(np.roll(h, -1, k) - np.roll(h, 1, k)) * (m / CN * 0.5) for k in range(3)], -1)
    k = min(0.95 / np.abs(h).max(), 1.95 / np.quantile(np.abs(g), 0.9995))
    out = np.concatenate([g, h[..., None]], -1) * k
    print("Knickmuster: Höhe Streuung %.2f, Steigung Streuung %.2f, Spitze %.2f" % (out[..., 3].std(), out[..., :3].std(), np.abs(out[..., :3]).max()))
    return out.reshape(CR, 2, CR, 2, CR, 2, 4).mean((1, 3, 5))


def png(path, im):
    raw = b"".join(b"\0" + im[y].tobytes() for y in range(im.shape[0]))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", im.shape[1], im.shape[0], 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))


def main():
    if "nur_knicke" in sys.argv:
        return bow(crumple())
    r = rank(scratches())
    g = rank(rank(noise(1.35, lo=5)) + 0.45 * rank(noise(0.9, lo=30)))
    b = rank(noise(1.9, lo=2))
    a = rank(noise(1.2, lo=8, hi=60))
    im = np.clip(np.stack([r, g, b, a], -1) * 255 + 0.5, 0, 255).astype(np.uint8)
    png(sys.argv[1] + "/damage_detail.png", im)
    bow(crumple())


def bow(c):
    c = np.clip(np.concatenate([c[..., :3] / 4 + 0.5, c[..., 3:] / 2 + 0.5], -1) * 255 + 0.5, 0, 255).astype(np.uint8)
    c = c.transpose(2, 1, 0, 3)                             # Schicht z, Zeile y, Spalte x
    png(sys.argv[1] + "/damage_crumple.png", c.reshape(CR // CW, CW, CR, CR, 4).transpose(0, 2, 1, 3, 4).reshape(CR // CW * CR, CW * CR, 4))


if __name__ == "__main__":
    main()
