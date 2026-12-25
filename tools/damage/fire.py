"""Flammen als Bildfolge: eine kleine räumliche Strömungsrechnung (Auftrieb, Wirbel, Ausdehnung im Brandherd, Ruß) über einem
schmalen Spalt, von der Seite durchleuchtet. Ein Brand hängt dadurch zusammen und pulsiert, statt aus einzelnen Zungen
zu bestehen. Ergebnis damage_fire.png, 8 x 8 Bilder, nahtlos wiederholt mit 30 Bildern je Sekunde:
  R Leuchten der Flamme (mit Deckung vorvervielfacht), G Deckung aus Flamme und Ruß, BA Bewegung je Bild (Shader überblendet
  damit zwischen zwei Bildern ohne Doppelkonturen)

  <python mit numpy> tools/damage/fire.py <zielordner> [vorschau.png] [grob]
"""
import sys
import time

import numpy as np

from texture import png

GROB = "grob" in sys.argv
NX, NY, NZ = (48, 72, 28) if GROB else (88, 132, 48)        # breit, hoch, tief
W = 2.0                                                    # m, Breite des Rechengebiets
DX = W / NX
TILE_W, TILE_H = 128, 192                                  # Bildpunkte, 1,6 x 2,4 m
FRAMES, FADE, WARM = 64, 18, 24 if GROB else 40
DT = 1.0 / 60.0                                            # zwei Rechenschritte je Bild
MV_MAX = 0.10                                              # größte darstellbare Bewegung je Bild (Anteil der Kachel)

X, Y, Z = np.meshgrid((np.arange(NX, dtype=np.float32) + 0.5) * DX - W / 2, (np.arange(NY, dtype=np.float32) + 0.5) * DX, (np.arange(NZ, dtype=np.float32) + 0.5) * DX - NZ * DX / 2, indexing="ij")
IX, IY, IZ = (np.arange(n, dtype=np.float32).reshape(s) for n, s in ((NX, (-1, 1, 1)), (NY, (1, -1, 1)), (NZ, (1, 1, -1))))
TOP = NY * DX

kx, ky, kz = 2 * np.pi * np.fft.fftfreq(NX), 2 * np.pi * np.fft.fftfreq(NY), 2 * np.pi * np.fft.rfftfreq(NZ)
LAP = (2 * np.cos(kx) - 2)[:, None, None] + (2 * np.cos(ky) - 2)[None, :, None] + (2 * np.cos(kz) - 2)[None, None, :]
LAP[0, 0, 0] = 1.0

# Ränder schlucken die Bewegung, sonst käme oben Ausgetretenes unten wieder herein
SPONGE = np.clip((Y - (TOP - 0.38)) / 0.38, 0, 1) ** 2 + np.clip((0.06 - Y) / 0.06, 0, 1)
SIDE = np.clip((np.abs(X) - 0.86) / 0.14, 0, 1) ** 2


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def advect(fields, u, v, w, dt):
    k = dt / DX
    x, y, z = np.clip(IX - u * k, 0, NX - 1.001), np.clip(IY - v * k, 0, NY - 1.001), np.clip(IZ - w * k, 0, NZ - 1.001)
    i, j, l = x.astype(np.int32), y.astype(np.int32), z.astype(np.int32)
    x -= i
    y -= j
    z -= l
    a = (i * NY + j) * NZ + l
    sx, sy = NY * NZ, NZ
    out = []
    for f in fields:
        f = f.ravel()
        t = lambda o: f.take(a + o)
        c0 = t(0) + z * (t(1) - t(0))
        c1 = t(sy) + z * (t(sy + 1) - t(sy))
        d0 = t(sx) + z * (t(sx + 1) - t(sx))
        d1 = t(sx + sy) + z * (t(sx + sy + 1) - t(sx + sy))
        c0 += y * (c1 - c0)
        d0 += y * (d1 - d0)
        out.append((c0 + x * (d0 - c0)).astype(np.float32))
    return out


def project(u, v, w, div):
    d = np.roll(u, -1, 0) - u + np.roll(v, -1, 1) - v + np.roll(w, -1, 2) - w - div * DX
    q = np.fft.rfftn(d) / LAP
    q[0, 0, 0] = 0
    p = np.fft.irfftn(q, s=d.shape).astype(np.float32)
    return u - (p - np.roll(p, 1, 0)), v - (p - np.roll(p, 1, 1)), w - (p - np.roll(p, 1, 2))


def ddx(a, k):
    return (np.roll(a, -1, k) - np.roll(a, 1, k)) * (0.5 / DX)


def swirl(u, v, w, eps):
    """Verstärkt vorhandene Wirbel, die das grobe Gitter sonst verschluckt"""
    a, b, c = ddx(w, 1) - ddx(v, 2), ddx(u, 2) - ddx(w, 0), ddx(v, 0) - ddx(u, 1)
    m = np.sqrt(a * a + b * b + c * c)
    gx, gy, gz = ddx(m, 0), ddx(m, 1), ddx(m, 2)
    n = eps * DX / (np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-3)
    gx, gy, gz = gx * n, gy * n, gz * n
    return gy * c - gz * b, gz * a - gx * c, gx * b - gy * a


def source(t):
    """Spalt von 0,9 m Breite, aus dem es an wandernden Stellen verschieden stark brennt"""
    s = 0.62 + 0.30 * np.sin(X * 7.0 + 1.9 * t + 1.3 * np.sin(2.3 * t)) + 0.26 * np.sin(X * 15.0 - 3.1 * t + 0.6) + 0.20 * np.sin(5.3 * t + X * 3.0)
    return np.clip(s, 0, 1) * sm(0.50, 0.36, np.abs(X)) * sm(0.13, 0.07, np.abs(Z + 0.03 * np.sin(X * 9 + t * 2.0))) * sm(0.17, 0.11, Y)


def view(T, F, S, u, v):
    """Von vorn nach hinten durch die Tiefe: Leuchten, Deckung und mittlere Bewegung"""
    glow = sm(0.30, 1.0, T) ** 1.4
    ke = (17.0 * F * sm(0.25, 0.7, T) + 11.0 * S * (0.35 + 0.65 * glow)) * DX
    al = 1 - np.exp(-ke)
    tr = np.ones((NX, NY), np.float32)
    c, mu, mv, mw = (np.zeros((NX, NY), np.float32) for _ in range(4))
    for k in range(NZ):
        a = tr * al[:, :, k]
        c += a * glow[:, :, k]
        mu += a * u[:, :, k]
        mv += a * v[:, :, k]
        mw += a
        tr = tr * (1 - al[:, :, k])
    return np.stack([c, 1 - tr, mu / (mw + 1e-3), mv / (mw + 1e-3)], -1)


def tile(im):
    """Mitte 1,6 x 2,4 m kubisch auf die Kachel bringen, Zeile 0 oben"""
    def cub(n, x):
        i = np.floor(x).astype(int)
        f = x - i
        m = np.zeros((len(x), n), np.float32)
        r = np.arange(len(x))
        for o, c in ((-1, -0.5 * f + f ** 2 - 0.5 * f ** 3), (0, 1 - 2.5 * f ** 2 + 1.5 * f ** 3), (1, 0.5 * f + 2 * f ** 2 - 1.5 * f ** 3), (2, -0.5 * f ** 2 + 0.5 * f ** 3)):
            np.add.at(m, (r, np.clip(i + o, 0, n - 1)), c)
        return m
    x = ((np.arange(TILE_W) + 0.5) / TILE_W * 1.6 - 0.8 + W / 2) / DX - 0.5
    y = (0.06 + (1 - (np.arange(TILE_H) + 0.5) / TILE_H) * 2.4) / DX - 0.5
    return np.einsum("yj,xi,ijc->yxc", cub(NY, y), cub(NX, x), im)


def ramp(h):
    """Farbe der Flamme nach Glut, dieselbe Kurve wie damage_flame() im Shader"""
    pts = np.array([[0.0, 0.010, 0.009, 0.008], [0.22, 0.42, 0.045, 0.004], [0.48, 1.0, 0.20, 0.016], [0.76, 1.0, 0.42, 0.060], [1.0, 1.0, 0.62, 0.17]])
    return np.stack([np.interp(h, pts[:, 0], pts[:, k + 1]) for k in range(3)], -1)


def main():
    rng = np.random.default_rng(5)
    u, v, w, T, F, S = (np.zeros((NX, NY, NZ), np.float32) for _ in range(6))
    shots = []
    t0 = time.time()
    n = (WARM + FRAMES + FADE) * 2
    for i in range(n):
        t = i * DT
        q = source(t)
        F = np.maximum(F, q)
        T = np.maximum(T, 0.55 * q)
        burn = F > 0.04
        rate = np.where(burn, 1.75 + 1.1 * sm(0.5, 0.1, F), 0)             # am Rand mischt sich Luft ein, dort brennt es schneller aus
        F = np.maximum(F - DT * rate * (0.35 + F), 0)
        T += DT * 9.0 * np.clip(F * 3.0, 0, 1) * (1.0 - T)
        T = np.maximum(T - DT * (1.9 * T ** 4 + 0.55 * T), 0)
        S += DT * 2.6 * F * sm(0.75, 0.30, F)
        S *= 1 - DT * (0.42 + 6.0 * SPONGE)
        fx, fy, fz = swirl(u, v, w, 7.5)
        gust = 0.9 * np.sin(1.7 * t + Y * 2.1) + 0.6 * np.sin(4.1 * t - Y * 3.7 + 1.0)
        u = u + DT * (fx + gust * T)
        v = v + DT * (fy + 17.0 * T - 1.2 * S)
        w = w + DT * (fz + 0.7 * T * np.cos(2.3 * t + Y * 2.9))
        damp = 1 - np.clip(DT * (9.0 * SPONGE + 5.0 * SIDE), 0, 1)
        u, v, w = u * damp, v * damp, w * damp
        u, v, w = project(u, v, w, 2.6 * F * np.clip(1 - T, 0, 1) * 4.0)   # heißes Gas dehnt sich aus, die Flamme baucht sich
        u, v, w, T, F, S = advect([u, v, w, T, F, S], u, v, w, DT)
        if i % 2 == 1 and i >= WARM * 2:
            shots.append(tile(view(T, F, S, u, v)))
        if i in (9, n // 2, n - 1):
            print("Schritt %d von %d, %.0f s, schnellster Aufstieg %.1f m/s" % (i + 1, n, time.time() - t0, v.max()), flush=True)
    a = np.stack(shots)
    # nahtlos: die letzten Bilder gehen in die Zeit vor dem Anfang über
    out = a[FADE:FADE + FRAMES].copy()
    k = sm(0, 1, (np.arange(FADE) + 1) / (FADE + 1))[:, None, None, None]
    out[-FADE:] = out[-FADE:] * (1 - k) + a[:FADE] * k
    out[..., 2] *= 1 / 30 / 1.6 / MV_MAX * 0.5
    out[..., 3] *= -1 / 30 / 2.4 / MV_MAX * 0.5                               # nach oben heißt im Bild kleinere Zeile
    x = np.abs((np.arange(TILE_W) + 0.5) / TILE_W * 2 - 1)[None, None, :, None]
    y = ((np.arange(TILE_H) + 0.5) / TILE_H)[None, :, None, None]
    out[..., :2] *= sm(1.0, 0.86, x) * sm(0.0, 0.12, y)                       # Kacheln laufen zum Rand hin aus
    print("Leuchten Spitze %.2f, Deckung Spitze %.2f, Bewegung Spitze %.2f" % (out[..., 0].max(), out[..., 1].max(), np.abs(out[..., 2:]).max()))
    out[..., 2:] += 0.5
    im = (np.clip(out, 0, 1) * 255 + rng.uniform(0, 1, out.shape)).clip(0, 255).astype(np.uint8)
    im[..., :2][out[..., :2] < 1 / 255] = 0
    im = im.reshape(8, 8, TILE_H, TILE_W, 4).transpose(0, 2, 1, 3, 4).reshape(8 * TILE_H, 8 * TILE_W, 4)
    png(sys.argv[1] + "/damage_fire.png", im)
    if len(sys.argv) > 2 and sys.argv[2].endswith(".png"):
        p = out[[0, 5, 10, 15, 24, 33, 42, 51]]
        g = np.clip(p[..., 1:2], 0, 1)
        h = np.clip(p[..., 0] / np.maximum(p[..., 1], 1e-3), 0, 1)
        bg = np.concatenate([np.full((8, TILE_H // 2, TILE_W, 3), 0.55), np.full((8, TILE_H - TILE_H // 2, TILE_W, 3), 0.16)], 1)
        c = ramp(h) * g * 2.2 + bg * (1 - g)
        c = (1 - np.exp(-1.6 * c)) ** (1 / 2.2)
        c = c.transpose(1, 0, 2, 3).reshape(TILE_H, -1, 3).repeat(2, 0).repeat(2, 1)
        png(sys.argv[2], np.concatenate([(c * 255).astype(np.uint8), np.full(c.shape[:2] + (1,), 255, np.uint8)], -1))


if __name__ == "__main__":
    main()
