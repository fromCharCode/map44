#!/usr/bin/env python3
"""Segmentbogenpflaster (ground/setts_fan) für den Blick in die Ferne aufbereiten.

  python3 tools/segmentpflaster.py [<ordner setts_fan>]

Läuft einmal nach make_ground_textures.py. Die Höhenkarte der Vorlage ist großflächig uneben: Ganze Steine lagen so tief
wie Fugen, wurden im Shader als Fuge abgedunkelt und standen ab 10 m als braune Flecken im Platz. Hier wird jeder Stein auf
seine eigene Oberkante bezogen, die Fugen bekommen einen einheitlichen hellen Sandton, und die Unterschiede zwischen den
Steinen werden gedämpft. Dann tragen die Fugen das Bogenmuster bis in die unteren Mip-Stufen.
Der Blaukanal von rh.jpg (sonst 0) steht danach auf 255 und verhindert einen zweiten Durchlauf. Braucht numpy und Pillow.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "godot/assets/textures/ground/setts_fan"
FUGE = 0.205            # Rückwurf der Fugen, linear
DAEMPFUNG = 0.45        # Anteil, um den die Unterschiede zwischen den Steinen schrumpfen
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)

rh = np.asarray(Image.open(D / "rh.jpg").convert("RGB"), dtype=np.float32) / 255
if rh[..., 2].mean() > 0.5:
    sys.exit("schon aufbereitet: " + str(D))
s = np.asarray(Image.open(D / "albedo.jpg").convert("RGB"), dtype=np.float32) / 255
a = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).astype(np.float32)
N = a.shape[0]
K = N / 1024            # Weiten unten in Bildpunkten einer 1024er-Kachel (5,3 mm)


def weich(x, sig):
    """Gaußfilter auf dem Ring, die Kachel wiederholt sich"""
    f = np.fft.fftfreq(N)
    g = np.exp(-2 * (np.pi * sig * K) ** 2 * (f[:, None] ** 2 + f[None] ** 2))
    return np.fft.ifft2(np.fft.fft2(x) * g).real.astype(np.float32)


def stufe(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


# Oberkante des Steins: Maximum in 5 cm Umkreis, in halber Auflösung genau genug
rand = 32
h = weich(rh[..., 1], 0.6)
klein = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.BOX)
m = Image.fromarray(np.pad(np.asarray(klein), rand, mode="wrap"))
for _ in range(3):
    m = m.filter(ImageFilter.MaxFilter(7))
m = m.filter(ImageFilter.GaussianBlur(3)).crop((rand, rand, rand + 1024, rand + 1024)).resize((N, N), Image.BICUBIC)
oben = np.maximum(np.asarray(m, dtype=np.float32) / 255, 0.08)
hn = np.clip(rh[..., 1] / oben, 0, 1)

# Fuge: tief gegen die Oberkante, oder heller als die Umgebung und dabei nicht oben
l = a @ LUM
hell = stufe(1.12, 1.45, l / np.maximum(weich(l, 9), 1e-3))
fuge = np.clip(np.maximum(1 - stufe(0.38, 0.62, hn), hell * (1 - stufe(0.55, 0.9, hn))), 0, 1)
stein = 1 - fuge

mittel = float((l * stein).sum() / stein.sum())
je_stein = weich(l * stein, 4) / np.maximum(weich(stein, 4), 0.05)
c_stein = a * ((mittel / np.maximum(je_stein, 0.02)) ** DAEMPFUNG)[..., None]
je_fuge = np.clip(weich(l * fuge, 6) / np.maximum(weich(fuge, 6), 0.03), 0.05, 0.6)
c_fuge = a * ((FUGE / je_fuge) ** 0.8)[..., None]
sand = (c_fuge @ LUM)[..., None] * np.array([1.06, 1.0, 0.90], np.float32)
c_fuge = 0.4 * c_fuge + 0.6 * sand
c = c_stein * stein[..., None] + c_fuge * fuge[..., None]

hoehe = hn * stein + np.minimum(hn, 0.25) * fuge
srgb = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - 0.055)
Image.fromarray((np.clip(srgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(D / "albedo.jpg", quality=91, subsampling=0)
aus = np.stack([rh[..., 0], hoehe, np.ones_like(hoehe)], -1)
Image.fromarray((np.clip(aus, 0, 1) * 255 + 0.5).astype(np.uint8)).save(D / "rh.jpg", quality=92, subsampling=0)
print("Steine %.3f, Fugen %.3f, Fugenanteil %.2f, Mittel %.3f; Höhe 5/50/95 %%: %.2f %.2f %.2f"
      % (mittel, float((c @ LUM * fuge).sum() / fuge.sum()), fuge.mean(), float((c @ LUM).mean()), *np.percentile(hoehe, [5, 50, 95])))
