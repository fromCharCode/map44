"""Schilderatlas für die Fahrzeuge: 120 Dresdner Kennzeichen und das Taxi-Dachzeichen (4096 x 2048, 8 x 16 Felder).

  Blender -b -P tools/blender/cars_plates.py

Ausgabe: godot/assets/textures/cars/plates.png und livery.png (Schriftzüge der Einsatzfahrzeuge). Die Schrift ist eine eigene Strichschrift (Linien und Bögen fester
Breite), die Nummern sind ausgewürfelt. Plaketten sind neutrale Farbkreise ohne Wappen.
"""
from __future__ import annotations

import math
import os
import random

import bpy
import numpy as np

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "textures", "cars", "plates.png"))
W, H, NX, NY = 4096, 2048, 8, 16
CW, CH = W // NX, H // NY
PW, PH = 520.0, 110.0                 # Schild in mm


def arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(lerp(a0, a1, i / n))), cy + ry * math.sin(math.radians(lerp(a0, a1, i / n)))) for i in range(n + 1)]


def lerp(a, b, t):
    return a + (b - a) * t


# Zeichen im Kasten 0..1 x 0..1 (y nach oben), als Linienzüge
G = {
    "0": [arc(.5, .70, .5, .30, 0, 180) + arc(.5, .30, .5, .30, 180, 360) + [(1, .70)]],
    "1": [[(.12, .76), (.62, 1), (.62, 0)]],
    "2": [arc(.5, .70, .47, .30, 165, -25) + [(.03, 0), (1, 0)]],
    "3": [[(.04, 1), (.94, 1), (.46, .60)] + arc(.46, .30, .52, .30, 85, -160)],
    "4": [[(.55, 1), (.02, .28), (1, .28)], [(.74, .50), (.74, 0)]],
    "5": [[(.92, 1), (.14, 1), (.08, .55)] + arc(.47, .32, .51, .32, 125, -155)],
    "6": [[(.72, 1), (.10, .48)] + arc(.5, .31, .5, .31, 160, 520)],
    "7": [[(.02, 1), (.98, 1), (.36, 0)]],
    "8": [arc(.5, .77, .42, .23, 0, 360, 24), arc(.5, .28, .5, .28, 0, 360, 24)],
    "9": [[(.28, 0), (.90, .52)] + arc(.5, .69, .5, .31, -20, 340)],
    "A": [[(0, 0), (.5, 1), (1, 0)], [(.17, .32), (.83, .32)]],
    "B": [[(.02, 0), (.02, 1), (.52, 1)] + arc(.56, .77, .36, .23, 90, -90) + [(.04, .54)], arc(.58, .27, .42, .27, 90, -90) + [(.02, 0)]],
    "C": [arc(.52, .66, .52, .34, 25, 180) + arc(.52, .34, .52, .34, 180, 335)],
    "D": [[(.02, 0), (.02, 1), (.45, 1)] + arc(.45, .66, .55, .34, 90, 0) + arc(.45, .34, .55, .34, 0, -90) + [(.02, 0)]],
    "E": [[(.98, 1), (.04, 1), (.04, 0), (.98, 0)], [(.04, .52), (.80, .52)]],
    "F": [[(.98, 1), (.04, 1), (.04, 0)], [(.04, .50), (.80, .50)]],
    "G": [arc(.52, .66, .52, .34, 25, 180) + arc(.52, .34, .52, .34, 180, 360) + [(1.0, .48), (.58, .48)]],
    "H": [[(.03, 0), (.03, 1)], [(.97, 0), (.97, 1)], [(.03, .52), (.97, .52)]],
    "J": [[(.30, 1), (.88, 1), (.88, .32)] + arc(.45, .32, .43, .32, 0, -160)],
    "K": [[(.03, 0), (.03, 1)], [(.95, 1), (.05, .40)], [(.36, .60), (1, 0)]],
    "L": [[(.05, 1), (.05, 0), (.98, 0)]],
    "M": [[(0, 0), (.02, 1), (.5, .36), (.98, 1), (1, 0)]],
    "N": [[(.02, 0), (.02, 1), (.98, 0), (.98, 1)]],
    "P": [[(.03, 0), (.03, 1), (.55, 1)] + arc(.58, .73, .40, .27, 90, -90) + [(.03, .46)]],
    "R": [[(.03, 0), (.03, 1), (.55, 1)] + arc(.58, .74, .38, .26, 90, -90) + [(.03, .48)], [(.50, .48), (1, 0)]],
    "S": [arc(.5, .75, .46, .25, 20, 250) + arc(.5, .27, .48, .27, 75, -160)],
    "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
    "U": [[(.02, 1), (.02, .34)] + arc(.5, .34, .48, .34, 180, 360) + [(.98, 1)]],
    "V": [[(0, 1), (.5, 0), (1, 1)]],
    "W": [[(0, 1), (.22, 0), (.5, .66), (.78, 0), (1, 1)]],
    "X": [[(0, 0), (1, 1)], [(0, 1), (1, 0)]],
    "Y": [[(0, 1), (.5, .46), (1, 1)], [(.5, .46), (.5, 0)]],
    "Z": [[(.02, 1), (.98, 1), (.02, 0), (.98, 0)]],
    "I": [[(.5, 0), (.5, 1)]],
}


def seg_dist(X, Y, lines):
    d = np.full(X.shape, 1e9)
    for l in lines:
        for (x0, y0), (x1, y1) in zip(l[:-1], l[1:]):
            dx, dy = x1 - x0, y1 - y0
            q = dx * dx + dy * dy
            t = np.clip(((X - x0) * dx + (Y - y0) * dy) / max(q, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return d


def glyph(ch, x, y, w, h):
    return [[(x + a * w, y + b * h) for a, b in l] for l in G[ch]]


def rrect(X, Y, x0, y0, x1, y1, r):
    """vorzeichenbehafteter Abstand zu einem runden Rechteck"""
    qx = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r
    qy = np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def mix(img, d, col, aa):
    a = np.clip(0.5 - d / aa, 0, 1)[..., None]
    img[:] = img * (1 - a) + np.array(col) * a


def plate(rnd):
    ss = 2                                                      # doppelt gerastert, dann gemittelt
    n, m = CW * ss, CH * ss
    X, Y = np.meshgrid((np.arange(n) + 0.5) / n * PW, (np.arange(m) + 0.5) / m * PH)
    aa = PW / n * 1.4
    img = np.full((m, n, 3), 0.045)
    mix(img, rrect(X, Y, 0, 0, PW, PH, 10), (0.05, 0.05, 0.05), aa)
    mix(img, rrect(X, Y, 3.6, 3.6, PW - 3.6, PH - 3.6, 7.5), (0.86, 0.865, 0.85), aa)
    # blaues Feld links
    d = np.maximum(rrect(X, Y, 3.6, 3.6, PW - 3.6, PH - 3.6, 7.5), X - 45)
    mix(img, d, (0.03, 0.14, 0.50), aa)
    for i in range(12):
        a = 2 * math.pi * i / 12
        mix(img, np.hypot(X - 24.5 - 12.5 * math.cos(a), Y - 73 - 12.5 * math.sin(a)) - 2.1, (0.95, 0.80, 0.10), aa)
    mix(img, seg_dist(X, Y, glyph("D", 17, 14, 15, 23)) - 2.2, (0.92, 0.92, 0.92), aa)
    text = rnd.choice("ABCEFGHKLMNPRSTUVWXYZ") + (rnd.choice("ABCDEFGHJKLMNPRSTUVWXYZ") if rnd.random() < 0.86 else "")
    while text in ("SS", "SA", "HJ", "KZ", "NS"):               # nicht vergebene Kombinationen
        text = rnd.choice("BCEFGLMPRTUVWXYZ") + rnd.choice("BCEFGLMPRTUVWXYZ")
    num = str(rnd.randint(1, 9)) + "".join(str(rnd.randint(0, 9)) for _ in range(rnd.choice([1, 2, 2, 3, 3, 3])))
    ink = (0.035, 0.035, 0.04)
    y0, hh, lw = 17.5 + 5.2, 75 - 10.4, 5.4
    wl, wd, gap = 47.5 - 10.4, 44.5 - 10.4, 18.0
    total = 2 * (wl + gap) + 58 + len(text) * (wl + gap) + 16 + len(num) * (wd + gap)
    k = min(1.0, (PW - 45 - 22) / total)
    x = 45 + (PW - 45 - total * k) / 2 + 10 * k
    L = []
    for c in "DD":
        L += glyph(c, x, y0, wl * k, hh)
        x += (wl + gap) * k
    xs = x + 14 * k
    x += 58 * k - 6 * k
    for c in text:
        L += glyph(c, x, y0, wl * k, hh)
        x += (wl + gap) * k
    x += 16 * k
    for c in num:
        L += glyph(c, x, y0, wd * k, hh)
        x += (wd + gap) * k
    mix(img, seg_dist(X, Y, L) - lw, ink, aa)
    # Plaketten: oben Prüfplakette, unten silbernes Siegel (ohne Wappen)
    col = rnd.choice([(0.85, 0.38, 0.05), (0.10, 0.35, 0.62), (0.80, 0.70, 0.08), (0.45, 0.26, 0.12), (0.72, 0.28, 0.42), (0.12, 0.45, 0.18)])
    r1 = np.hypot(X - xs, Y - 78)
    mix(img, r1 - 17.0, (0.05, 0.05, 0.05), aa)
    mix(img, r1 - 16.0, col, aa)
    mix(img, r1 - 6.5, (0.88, 0.88, 0.86), aa)
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.3
        mix(img, np.hypot(X - xs - 11.3 * math.cos(a), Y - 78 - 11.3 * math.sin(a)) - 1.5, (0.05, 0.05, 0.05), aa)
    r2 = np.hypot(X - xs, Y - 32)
    mix(img, r2 - 18.0, (0.60, 0.62, 0.63), aa)
    mix(img, np.abs(r2 - 15.6) - 0.6, (0.20, 0.21, 0.22), aa)
    mix(img, np.abs(r2 - 9.0) - 2.2, (0.36, 0.40, 0.38), aa)
    return img.reshape(m // ss, ss, n // ss, ss, 3).mean((1, 3))


def taxi():
    n, m = CW * 2, CH * 2
    w, h = 370.0, 120.0
    X, Y = np.meshgrid((np.arange(n) + 0.5) / n * w, (np.arange(m) + 0.5) / m * h)
    img = np.full((m, n, 3), 0.0)
    img[:] = (0.93, 0.70, 0.10)
    L, x = [], 62.0
    for c in "TAXI":
        ww = 48.0 if c != "I" else 14.0
        L += glyph(c, x, 30, ww, 60)
        x += ww + 27
    mix(img, seg_dist(X, Y, L) - 7.5, (0.03, 0.03, 0.03), 1.4)
    return img.reshape(m // 2, 2, n // 2, 2, 3).mean((1, 3))


def lettering(text, w=1024, h=128):
    """weiße Schrift auf Schwarz für die Beklebung der Einsatzfahrzeuge (nur Maske, Farbe setzt der Lack-Shader)"""
    n, m = w * 2, h * 2
    X, Y = np.meshgrid((np.arange(n) + 0.5) / 2, (np.arange(m) + 0.5) / 2)
    ws = [14.0 if c == "I" else (0.0 if c == " " else 50.0) for c in text]
    tot = sum(ws) + 26 * (len(text) - 1)
    k = min(1.0, (w - 40) / tot)
    x, L = (w - tot * k) / 2, []
    for c, q in zip(text, ws):
        if c != " ":
            L += glyph("0" if c == "O" else c, x, 26, q * k, h - 52)
        x += (q + 26) * k
    a = np.clip(0.5 - (seg_dist(X, Y, L) - 9.5) / 1.4, 0, 1)
    return a.reshape(h, 2, w, 2).mean((1, 3))


def save(name, A):
    h, w = A.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.pixels.foreach_set(A.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(os.path.dirname(OUT), name + ".png")
    im.file_format = "PNG"
    im.save()
    print("[plates]", im.filepath_raw)


def main():
    B = np.ones((512, 1024, 4))
    for i, t in enumerate(("POLIZEI", "RETTUNGSDIENST", "FEUERWEHR", "112")):
        B[512 - (i + 1) * 128:512 - i * 128, :, :3] = lettering(t)[..., None]
    save("livery", B)
    rnd = random.Random(351)
    A = np.zeros((H, W, 4), np.float32)
    A[..., 3] = 1
    for i in range(NX * (NY - 1)):
        r, c = divmod(i, NX)
        A[H - (r + 1) * CH:H - r * CH, c * CW:(c + 1) * CW, :3] = plate(rnd)
    A[:CH, :CW, :3] = taxi()
    A[:CH, CW:, :3] = (0.93, 0.70, 0.10)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    save("plates", A)


main()
