"""Bogen mit zwölf gealterten Farbflächen für die Stützwände der Löbtauer Brücke: übermalte Stellen aus Rollerbahnen und Sprühnebel
in gedeckten Tönen, ohne Motive, Buchstaben oder Zeichen. Der Bau (build_loebtauer.py) setzt sie in wechselnder Größe.

Aufruf: python3 make_farbflaechen.py <ausgabe.png>
"""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

BOGEN, SPALTEN, ZEILEN = (2048, 1024), 4, 3
PX = 160                                                   # Bildpunkte je Meter
RAND = 14                                                  # Freirand je Feld, damit die Mip-Stufen nicht ineinander laufen
# Grundton, zweiter Ton, Anteil Sprühnebel. Verblasste Wand- und Restfarben
TOENE = [((158, 154, 146), (143, 139, 131), 0.0), ((186, 180, 168), (170, 163, 150), .15), ((134, 131, 126), (150, 146, 139), 0.0), ((150, 128, 96), (166, 146, 114), .25),
         ((146, 112, 104), (164, 134, 124), .35), ((112, 126, 136), (136, 146, 152), .30), ((124, 131, 112), (146, 150, 130), .20), ((172, 160, 138), (152, 141, 120), 0.0),
         ((98, 98, 98), (122, 120, 116), .10), ((168, 146, 98), (150, 138, 112), .40), ((126, 114, 122), (146, 136, 140), .30), ((194, 190, 181), (176, 170, 160), 0.0)]


def rauschen(g, h, w, zelle):
    """weiches Rauschen 0 bis 1 in drei Größenstufen, die gröbste ist zelle Bildpunkte groß"""
    o = np.zeros((h, w), np.float32)
    for i in range(3):
        z = max(zelle / 2.6 ** i, 2.0)
        n = zoom(g.random((int(h / z) + 5, int(w / z) + 5)), z, order=1)[:h, :w]
        o += gaussian_filter(n, z * .45) * .55 ** i
    a, b = np.percentile(o, (1, 99))
    return ((o - a) / max(b - a, 1e-6)).clip(0, 1)


def flaeche(g, w, h, a, b, nebel):
    """Farbe und Deckung eines Felds: senkrechte und waagerechte Rollerbahnen, ungleich lang, dazu Nebel am Rand"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    deck = np.zeros((h, w), np.float32)
    ton = np.zeros((h, w), np.float32)
    quer = g.random() < .4
    lang, breit = (w, h) if quer else (h, w)
    u, v = (x, y) if quer else (y, x)
    p = 0.0
    while p < breit:
        r = g.uniform(.20, .27) * PX                       # Rollenbreite 20 bis 27 cm
        o, e = g.uniform(0, .12) * lang, lang * (1 - g.uniform(0, .12))
        welle = (gaussian_filter(g.random(max(w, h)), 14, mode='wrap') - .5) * 60
        w_ = welle[np.clip((v if not quer else u).astype(int), 0, len(welle) - 1)]
        m = np.clip((u - o + w_) / 5, 0, 1) * np.clip((e - u + w_) / 5, 0, 1) * np.clip((v - p) / 3, 0, 1) * np.clip((p + r - v) / 3, 0, 1)
        k = g.uniform(.84, 1.0) * (1 - .25 * np.clip((u - o) / lang, 0, 1) * g.random())     # die Rolle wird zum Ende hin trocken
        ton = ton * (1 - m) + g.random() * m
        deck = np.maximum(deck, m * k)
        p += r * g.uniform(.72, .95)
    if nebel:
        d = np.minimum(np.minimum(x, w - x) / (w * .3), np.minimum(y, h - y) / (h * .3)).clip(0, 1)
        d = (d * d * (3 - 2 * d)) * (.55 + .45 * rauschen(g, h, w, 90))
        deck = deck * (1 - nebel) + d * nebel
        deck = np.maximum(deck, d * nebel * 1.4).clip(0, 1)
    wolke, korn, fein = rauschen(g, h, w, 110), rauschen(g, h, w, 13), g.random((h, w))
    f = (.55 * ton + .45 * wolke)[..., None]
    rgb = np.array(a, np.float32) * (1 - f) + np.array(b, np.float32) * f
    # Schmutzfahnen von oben, Ausbleichen
    fahne = gaussian_filter(np.repeat(g.random((1, w)), h, 0), (0, 5))
    fahne = (fahne - fahne.min()) / max(float(np.ptp(fahne)), 1e-6) * (1 - y / h) ** .7
    rgb *= (1 - .20 * np.clip(fahne - .45, 0, 1) * 2)[..., None] * (.95 + .10 * korn)[..., None]
    # Abplatzungen: große Stellen dort, wo grobes und feines Rauschen zusammenfallen
    ab = np.clip((korn - .74) * 9, 0, 1) * np.clip((rauschen(g, h, w, 75) - .58) * 6, 0, 1)
    deck = deck * (1 - .85 * ab) * (1 - .30 * (fein > .965)) * (.90 + .10 * wolke)
    return rgb, gaussian_filter(deck, .7)


def main():
    B, H = BOGEN
    fw, fh = B // SPALTEN, H // ZEILEN
    rgb, a = np.zeros((H, B, 3), np.float32), np.zeros((H, B), np.float32)
    for i, (t0, t1, nebel) in enumerate(TOENE):
        g = np.random.default_rng(411 + i)
        w, h = fw - 2 * RAND, fh - 2 * RAND
        c, d = flaeche(g, w, h, t0, t1, nebel)
        x, y = (i % SPALTEN) * fw, (i // SPALTEN) * fh
        rgb[y:y + fh, x:x + fw] = np.array(t0, np.float32)     # Grundton auch unter dem Durchsichtigen, sonst entstehen dunkle Säume
        rgb[y + RAND:y + RAND + h, x + RAND:x + RAND + w] = c
        a[y + RAND:y + RAND + h, x + RAND:x + RAND + w] = d
    Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(sys.argv[1], optimize=True)


if __name__ == "__main__":
    main()
