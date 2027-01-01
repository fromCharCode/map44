"""Gerechnete Oberfläche für Verblendklinker: gleichmäßige Steine im Läuferverband mit dunklen Fugen, keine Bilddaten aus Fotos.

Ergebnis: godot/assets/models/trachenberge/klinker_alb.png und klinker_nrh.png, je ein Texturfeld mit einer Schicht für godot/shaders/facade_trim.gdshader.
Der Werkstoff nimmt je Kachel 1,4 m (Schicht 4) und liest Farbe mal 2,5 als Faktor auf die Hausfarbe. 6 Steine zu 23,3 cm und 18 Schichten zu 7,8 cm gehen darin auf.
Aufruf: python klinker_textur.py
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "models", "trachenberge")
P, LANG, HOCH, KACHEL, FUGE = 1024, 6, 18, 1.4, 0.008


def main():
    r = np.random.default_rng(23)
    y, x = (np.mgrid[0:P, 0:P] + 0.5) / P
    reihe = np.floor(y * HOCH).astype(int)
    u = (x * LANG + 0.5 * (reihe % 2)) % LANG
    stein = np.floor(u).astype(int)
    dx, dy = (0.5 - abs(u % 1 - 0.5)) * KACHEL / LANG, (0.5 - abs(y * HOCH % 1 - 0.5)) * KACHEL / HOCH     # Abstand zur Mitte der Fuge in Metern
    rand = np.minimum(dx, dy)
    voll = np.clip((rand - FUGE / 2) / 0.0022 + 0.5, 0, 1)
    hell = 1.0 + r.normal(0, 0.045, (HOCH, LANG))[reihe, stein] + 0.022 * ndimage.gaussian_filter(r.normal(0, 1, (P, P)), 1.2, mode="wrap") * 3
    warm = r.normal(0, 0.022, (HOCH, LANG))[reihe, stein]
    ziegel = hell[..., None] * np.stack([1 + warm, np.ones_like(warm), 1 - 1.5 * warm], -1)
    fuge = np.array([0.34, 0.45, 0.78]) * (1 + 0.05 * ndimage.gaussian_filter(r.normal(0, 1, (P, P)), 2, mode="wrap")[..., None])       # mal Honiggelb ein dunkles Graubraun
    a = (fuge * (1 - voll[..., None]) + ziegel * voll[..., None]) / 2.5
    print("Mittel als Faktor", (a.mean((0, 1)) * 2.5).round(3))
    Image.fromarray((np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - 0.055) * 255).round().clip(0, 255).astype(np.uint8)).save(os.path.join(ZIEL, "klinker_alb.png"), optimize=True)
    h = ndimage.gaussian_filter(np.clip((rand - FUGE / 2) / 0.004 + 0.5, 0, 1), 1.0, mode="wrap")
    nx, ny = (-(np.roll(h, -1, k) - np.roll(h, 1, k)) * 2.2 for k in (1, 0))
    n = np.stack([np.clip(nx, -0.8, 0.8) * 0.5 + 0.5, np.clip(ny, -0.8, 0.8) * 0.5 + 0.5, 0.92 - 0.24 * voll], -1)
    Image.fromarray((n * 255).round().astype(np.uint8)).save(os.path.join(ZIEL, "klinker_nrh.png"), optimize=True)


if __name__ == "__main__":
    main()
