"""Farbfeld für die Westseite des Kulturpalasts: Mosaik aus Betonplatten mit farbigen Glassplittern.

  python wandbild.py            schreibt godot/assets/models/moderne/wandbild.jpg

Bewusst ohne Motiv: Das echte Wandbild ist urheberrechtlich geschützt. Hier entstehen nur Farbklang (Sand, Rotbraun,
Graubraun) und die Körnung, die Flächen folgen einem Zufallsmuster aus gebrochenen Schollen. Fester Startwert, damit das Bild gleich bleibt.
"""
import os
import numpy as np
from PIL import Image

B, H = 3072, 1064
TON = np.array([[178, 150, 116], [160, 133, 104], [124, 62, 44], [98, 46, 35], [98, 86, 76], [66, 57, 52], [44, 39, 38], [192, 169, 138]], float)
# Anteile der Töne von Nord (links) nach Süd: überall viel Sand, zur Mitte hin mehr Rotbraun
GEW = np.array([[.38, .22, .10, .07, .09, .08, .03, .03], [.28, .15, .19, .13, .09, .10, .03, .03], [.32, .18, .14, .10, .10, .10, .03, .03]])


def rauschen(z, zellen, b, h):
    """weiches Rauschen aus einem kleinen Zufallsgitter"""
    n = int(np.ceil(zellen * h / b)) + 3
    g = Image.fromarray(z.random((n, zellen + 3)).astype(np.float32), 'F')
    s = b / zellen
    return np.asarray(g.resize((int((zellen + 3) * s), int(n * s)), Image.BICUBIC))[:h, :b] - .5


def schollen(z, anzahl, X, Y, streck, winkel):
    """Voronoi-Felder, gestreckt und überwiegend steil stehend: kantige Splitter statt runder Flecken"""
    P = np.stack([z.random(anzahl) * B, z.random(anzahl) * H], 1)
    a = z.choice(winkel, anzahl) + z.normal(0, .10, anzahl)
    best, wer = np.full(X.shape, 1e18, np.float32), np.zeros(X.shape, np.int32)
    for i, ((px, py), w) in enumerate(zip(P, a)):
        dx, dy = X - px, Y - py
        u, v = dx * np.cos(w) + dy * np.sin(w), -dx * np.sin(w) + dy * np.cos(w)
        d = np.abs(u) / streck + np.abs(v) * streck      # Betragsabstand gibt gerade Kanten
        m = d < best
        best[m], wer[m] = d[m], i
    return wer, P


def bild():
    z = np.random.default_rng(1969)
    k = 2
    x, y = np.meshgrid(np.arange(0, B, k, dtype=np.float32), np.arange(0, H, k, dtype=np.float32))
    x = x + 30 * rauschen(z, 6, *x.shape[::-1])
    y = y + 30 * rauschen(z, 6, *y.shape[::-1])
    steil = [1.35, 1.57, 1.80, 1.1, 2.05]
    lagen = [schollen(z, 46, x, y, 1.5, [.2, 1.2, 1.57, 2.2]), schollen(z, 330, x, y, 1.9, steil), schollen(z, 1500, x, y, 2.1, steil + [.1])]

    def toene(P, hell):
        t = np.clip(P[:, 0] / B * 2, 0, 1.999)
        i = t.astype(int)
        W = GEW[i] * (1 - (t - i))[:, None] + GEW[i + 1] * (t - i)[:, None]
        W = W * np.array([hell, hell, 1, 1, 1, 1, 1, hell])
        return np.array([z.choice(8, p=w / w.sum()) for w in W])
    # Die kleinen Lagen sammeln sich in Gruppen, dazwischen bleibt der sandfarbene Grund ruhig stehen
    dichte = rauschen(z, 11, *x.shape[::-1]) + .5
    ton = toene(lagen[0][1], 3.0)[lagen[0][0]]
    for (wer, P), hell, anteil in ((lagen[1], .55, .60), (lagen[2], .9, .55)):
        ix = np.clip((P / k).astype(int), 0, [x.shape[1] - 1, x.shape[0] - 1])
        auf = z.random(len(P)) < anteil * np.clip(dichte[ix[:, 1], ix[:, 0]] * 2.2 - .35, 0, 1.6)
        ton = np.where(auf[wer], toene(P, hell)[wer], ton)
    ton = np.repeat(np.repeat(ton, k, 0), k, 1)[:H, :B]
    # Splitter: Kanten springen um ein, zwei Steinchen, jedes Steinchen hat eigene Helligkeit
    s = 3
    n, m = H // s + 1, B // s + 1
    jy, jx = (np.repeat(np.repeat(z.integers(-3, 4, (n, m)), s, 0), s, 1)[:H, :B] for _ in range(2))
    yy, xx = np.mgrid[0:H, 0:B]
    ton = ton[np.clip(yy + jy, 0, H - 1), np.clip(xx + jx, 0, B - 1)]
    C = TON[ton]
    fremd = np.repeat(np.repeat(z.random((n, m)), s, 0), s, 1)[:H, :B] < .10
    C[fremd] = C[fremd] * .55 + TON[z.integers(0, 8, int(fremd.sum()))] * .45
    korn = np.repeat(np.repeat(z.normal(1, .13, (n, m)), s, 0), s, 1)[:H, :B]
    platte = np.repeat(np.repeat(z.normal(1, .025, (14, 33)), 76, 0), 94, 1)[:H, :B]
    C = C * korn[..., None] * platte[..., None] * (1 + .10 * rauschen(z, 14, B, H))[..., None]
    return Image.fromarray(np.clip(C, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'godot', 'assets', 'models', 'moderne', 'wandbild.jpg')
    bild().save(ziel, quality=82, subsampling=1)
    print(os.path.getsize(ziel) // 1024, 'kB')
