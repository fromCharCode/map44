#!/usr/bin/env python3
"""Wellenneigungen für das Flusswasser als kachelbare Bilder (godot/assets/water/waves_*.png).

Aus einem Windwellenspektrum wird per inverser FFT die Neigung in x und z berechnet: R, G = Neigung,
B = Wellenhöhe, jeweils auf 3,2 Standardabweichungen um 0,5 normiert. Anders als Perlinrauschen haben
echte Wellen spitze Kämme, eine Vorzugsrichtung und ein durchgehendes Spektrum.

    ripple  Kräuselung, Kachel 4 m, Wellenlängen 0,08 bis 1 m, fast ungerichtet
    chop    Windwellen, Kachel 26 m, Wellenlängen 0,8 bis 7 m, gerichtet
Aufruf: python3 tools/bridge_water_waves.py <zielordner>   (nur Standardbibliothek, etwa 10 s)
"""
import cmath, math, random, struct, sys, zlib

N = 512


def ifft(a):
    n = len(a)
    a = list(a)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    size = 2
    while size <= n:
        half = size // 2
        tw = [cmath.exp(2j * math.pi * k / size) for k in range(half)]
        for s in range(0, n, size):
            for k in range(half):
                u = a[s + k]
                v = a[s + k + half] * tw[k]
                a[s + k] = u + v
                a[s + k + half] = u - v
        size *= 2
    return a


def ifft2(m):
    rows = [ifft(r) for r in m]
    cols = [ifft(c) for c in zip(*rows)]
    return [list(r) for r in zip(*cols)]


def spectrum(tile, lmin, lmax, spread, seed):
    rnd = random.Random(seed)
    h = [[0j] * N for _ in range(N)]
    for iz in range(N):
        kz = (iz if iz < N // 2 else iz - N) * 2 * math.pi / tile
        for ix in range(N):
            kx = (ix if ix < N // 2 else ix - N) * 2 * math.pi / tile
            k = math.hypot(kx, kz)
            if k < 1e-6:
                continue
            lam = 2 * math.pi / k
            if lam < lmin or lam > lmax * 2.0:
                continue
            c = kx / k
            # Höhenspektrum ~ k^-4 (Phillips), unten durch die kurze Windstrecke des Flusses begrenzt
            amp = k ** -2.0 * math.exp(-0.5 * (lam / lmax) ** 4) * math.exp(-0.5 * (lmin * 1.3 / lam) ** 2)
            amp *= (1.0 - spread) + spread * c * c
            h[iz][ix] = complex(rnd.gauss(0, 1), rnd.gauss(0, 1)) * amp
    return h


def write(path, tile, lmin, lmax, spread, seed):
    h = spectrum(tile, lmin, lmax, spread, seed)
    f = [2 * math.pi / tile * (i if i < N // 2 else i - N) for i in range(N)]
    # Realteil genügt: entspricht der hermiteschen Ergänzung
    sx = ifft2([[1j * f[ix] * h[iz][ix] for ix in range(N)] for iz in range(N)])
    sz = ifft2([[1j * f[iz] * h[iz][ix] for ix in range(N)] for iz in range(N)])
    hh = ifft2(h)
    out = []
    for m in (sx, sz, hh):
        v = [c.real for r in m for c in r]
        out.append(v)
    s_slope = math.sqrt(sum(a * a + b * b for a, b in zip(out[0], out[1])) / (2 * N * N))
    s_h = math.sqrt(sum(a * a for a in out[2]) / (N * N))
    q = lambda x, s: max(0, min(255, int(round((x / (3.2 * s) * 0.5 + 0.5) * 255))))
    raw = bytearray()
    for y in range(N):
        raw.append(0)
        for x in range(N):
            i = y * N + x
            raw += bytes((q(out[0][i], s_slope), q(out[1][i], s_slope), q(out[2][i], s_h)))
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as fp:
        fp.write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
                 + ch(b"IDAT", zlib.compress(bytes(raw), 9)) + ch(b"IEND", b""))


if __name__ == "__main__":
    ziel = sys.argv[1]
    write(ziel + "/waves_ripple.png", 4.0, 0.08, 0.9, 0.35, 11)
    write(ziel + "/waves_chop.png", 26.0, 0.8, 6.0, 0.80, 29)
