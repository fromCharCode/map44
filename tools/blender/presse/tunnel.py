"""Blick in den Personentunnel des Bahnhofs Mitte (Bogen 31), gerechnet: gerader Gang mit flachem Gewölbe, zwei Leuchtenbändern, Türen zu den Treppen und
hellem Ausgang. Das Bild sitzt 5 m hinter der Mauerflucht, der Gang davor ist gebaut.

  python tunnel.py  ->  godot/assets/models/presse/tunnel.webp
"""
from pathlib import Path

import numpy as np
from PIL import Image

B, K, H = 4.3, 1.95, 2.5                                                  # Breite, Kämpfer, Scheitel
LANG = 41.0
W, HH = 768, 448
AUGE = np.array([0.0, 1.6, -9.0])

x, y = np.meshgrid((np.arange(2 * W) + 0.5) / (2 * W) * B - B / 2, H - (np.arange(2 * HH) + 0.5) / (2 * HH) * H)
r = np.stack([x - AUGE[0], y - AUGE[1], np.full_like(x, -AUGE[2])], -1)
rad = (B * B / 4 + (H - K) ** 2) / (2 * (H - K))
t = np.full(x.shape, (LANG - AUGE[2]) / -AUGE[2])                          # Ausgang
art = np.zeros(x.shape, int)
with np.errstate(divide="ignore", invalid="ignore"):
    for i, s in ((1, np.where(r[..., 1] < 0, -AUGE[1] / r[..., 1], np.inf)), (2, np.where(r[..., 0] < 0, (-B / 2) / r[..., 0], np.inf)), (3, np.where(r[..., 0] > 0, (B / 2) / r[..., 0], np.inf))):
        n = s < t
        t, art = np.where(n, s, t), np.where(n, i, art)
    a, b = r[..., 0] ** 2 + r[..., 1] ** 2, r[..., 1] * (AUGE[1] - (H - rad))   # Gewölbe: liegender Zylinder
    c = (AUGE[1] - (H - rad)) ** 2 - rad * rad
    s = (-b + np.sqrt(np.maximum(b * b - a * c, 0))) / a
    n = (s < t) & (AUGE[1] + s * r[..., 1] > K)
    t, art = np.where(n, s, t), np.where(n, 4, art)
p = AUGE + r * t[..., None]
tief = np.clip(p[..., 2], 0, LANG)
licht = 0.30 + 0.35 * np.exp(-tief / 5.0) + 0.45 * np.exp(-(LANG - tief) / 4.0) + 0.06 * np.cos(tief * 2.1)
farbe = np.zeros(x.shape + (3,))
for i, f in ((0, (0.80, 0.84, 0.82)), (1, (0.20, 0.19, 0.18)), (2, (0.66, 0.66, 0.63)), (3, (0.64, 0.64, 0.62)), (4, (0.52, 0.51, 0.48))):
    farbe[art == i] = f
farbe *= np.where(art == 0, 1.0, licht)[..., None]
zug = (art == 2) & ((np.abs(tief - 6.5) < 2.2) | (np.abs(tief - 24.0) < 2.2)) & (p[..., 1] < 2.1)        # Treppenaufgänge
farbe[zug] *= 0.45
farbe[(art == 3) & (np.abs(tief - 9.0) < 1.3) & (np.abs(p[..., 1] - 1.45) < 0.55)] *= 0.35                # Schaukasten
band = (art == 4) & (np.abs(np.abs(p[..., 0]) - 1.72) < 0.07) & (np.mod(tief, 3.2) < 2.5)
farbe[band] = (0.95, 0.92, 0.74)
gruen = (art == 0) & (y < 1.55)
farbe[gruen] = (0.42, 0.46, 0.34)
farbe = farbe.reshape(HH, 2, W, 2, 3).mean((1, 3))
srgb = np.where(farbe <= 0.0031308, farbe * 12.92, 1.055 * np.clip(farbe, 0, None) ** (1 / 2.4) - 0.055)
Image.fromarray((srgb * 255).clip(0, 255).round().astype(np.uint8)).save(Path(__file__).resolve().parents[3] / "godot/assets/models/presse/tunnel.webp", quality=90, method=6)
