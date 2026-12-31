"""Sammelblatt der Zeichen in Straßentunneln (godot/assets/textures/tunnel/zeichen.png), gezeichnet nach StVO und ASR A1.3.

  python tools/tunnel_zeichen.py

4 × 4 Felder zu 256 px, Reihenfolge wie ZEICHEN in godot/scripts/tunnel_netz.gd.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ZIEL = Path(__file__).resolve().parent.parent / "godot" / "assets" / "textures" / "tunnel" / "zeichen.png"
K = 4                                   # vierfach gezeichnet, dann verkleinert
F = 256 * K
blatt = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))


def schrift(px):
    for n in ("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(n).exists():
            return ImageFont.truetype(n, px)
    return ImageFont.load_default()


def feld(i):
    im = Image.new("RGBA", (F, F), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def setze(i, im):
    blatt.paste(im, ((i % 4) * F, (i // 4) * F))


def s(*v):
    return [x * F for x in v]


def text(d, x, y, t, px, farbe):
    d.text((x * F, y * F), t, font=schrift(int(px * F)), fill=farbe, anchor="mm")


BLAU, WEISS, ROT, GRUEN, SCHWARZ = (0, 74, 153, 255), (240, 240, 238, 255), (190, 22, 30, 255), (0, 122, 72, 255), (12, 12, 13, 255)

# 0 Zeichen 327 Tunnel: blaues Quadrat, weiße Einfahrt mit schwarzem Tunnelmund
im, d = feld(0)
d.rounded_rectangle(s(0.01, 0.01, 0.99, 0.99), 0.07 * F, WEISS)
d.rounded_rectangle(s(0.035, 0.035, 0.965, 0.965), 0.05 * F, BLAU)
d.pieslice(s(0.20, 0.16, 0.80, 0.76), 180, 360, WEISS)
d.rectangle(s(0.20, 0.45, 0.80, 0.84), WEISS)
d.pieslice(s(0.27, 0.23, 0.73, 0.69), 180, 360, SCHWARZ)
d.rectangle(s(0.27, 0.455, 0.73, 0.84), SCHWARZ)
d.polygon(s(0.33, 0.84, 0.46, 0.50, 0.54, 0.50, 0.67, 0.84), WEISS)
setze(0, im)


def tafel():
    im, d = feld(0)
    d.rounded_rectangle(s(0.0, 0.0, 1.0, 1.0), 0.05 * F, SCHWARZ)
    return im, d


# 1 grüner Pfeil nach unten, 2 rotes gekreuztes Zeichen: Leuchtpunkte auf schwarzer Tafel
for i, linien, farbe in ((1, [((0.5, 0.16), (0.5, 0.80)), ((0.5, 0.82), (0.24, 0.55)), ((0.5, 0.82), (0.76, 0.55))], (60, 255, 120, 255)),
                         (2, [((0.2, 0.2), (0.8, 0.8)), ((0.8, 0.2), (0.2, 0.8))], (255, 40, 30, 255))):
    im, d = tafel()
    for (x0, y0), (x1, y1) in linien:
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 0.045) + 1
        for k in range(n + 1):
            for v in (-0.028, 0.028):
                x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
                x, y = (x + v, y) if abs(y1 - y0) >= abs(x1 - x0) else (x, y + v)
                r = 0.019
                d.ellipse(s(x - r, y - r, x + r, y + r), farbe)
    setze(i, im)

# 3 Notruf: weißer Hörer und SOS auf blauem Grund
im, d = feld(3)
d.rectangle(s(0, 0, 1, 1), BLAU)
d.rectangle(s(0.08, 0.06, 0.92, 0.66), WEISS)
text(d, 0.5, 0.24, "SOS", 0.30, BLAU)
d.arc(s(0.28, 0.40, 0.72, 0.80), 200, 340, BLAU, int(0.075 * F))
d.ellipse(s(0.24, 0.48, 0.40, 0.61), BLAU)
d.ellipse(s(0.60, 0.48, 0.76, 0.61), BLAU)
setze(3, im)


def laeufer(d, spiegel):
    m = (lambda x: 1.0 - x) if spiegel else (lambda x: x)
    w = int(0.055 * F)

    def l(*pp):
        d.line([(m(x) * F, y * F) for x, y in pp], WEISS, w, joint="curve")
    d.ellipse([min(m(0.335), m(0.425)) * F, 0.27 * F, max(m(0.335), m(0.425)) * F, 0.36 * F], WEISS)
    l((0.36, 0.40), (0.30, 0.54))
    l((0.35, 0.41), (0.45, 0.47), (0.52, 0.43))
    l((0.35, 0.41), (0.25, 0.43), (0.20, 0.51))
    l((0.30, 0.54), (0.41, 0.60), (0.40, 0.72))
    l((0.30, 0.54), (0.25, 0.65), (0.13, 0.67))
    d.polygon([(m(0.60) * F, 0.44 * F), (m(0.76) * F, 0.44 * F), (m(0.76) * F, 0.36 * F), (m(0.92) * F, 0.50 * F), (m(0.76) * F, 0.64 * F),
               (m(0.76) * F, 0.56 * F), (m(0.60) * F, 0.56 * F)], WEISS)


# 4 Rettungsweg nach rechts, 5 nach links (genutzt wird der mittlere Streifen 0,25 bis 0,75)
for i, sp in ((4, False), (5, True)):
    im, d = feld(i)
    d.rectangle(s(0, 0, 1, 1), GRUEN)
    laeufer(d, sp)
    setze(i, im)

# 6 Löschschlauch
im, d = feld(6)
d.rectangle(s(0, 0, 1, 1), ROT)
d.ellipse(s(0.18, 0.18, 0.66, 0.66), WEISS)
d.ellipse(s(0.25, 0.25, 0.59, 0.59), ROT)
d.ellipse(s(0.34, 0.34, 0.50, 0.50), WEISS)
d.line(s(0.62, 0.42, 0.62, 0.78, 0.80, 0.78), WEISS, int(0.06 * F))
d.polygon(s(0.78, 0.72, 0.90, 0.76, 0.90, 0.80, 0.78, 0.84), WEISS)
setze(6, im)

# 7 Fluchttür: grün, Türblatt mit Drücker, Rettungszeichen in Augenhöhe
im, d = feld(7)
d.rectangle(s(0, 0, 1, 1), (28, 106, 70, 255))
d.rectangle(s(0.0, 0.0, 1.0, 1.0), None, (170, 172, 168, 255), int(0.035 * F))
d.line(s(0.5, 0.03, 0.5, 1.0), (18, 60, 42, 255), int(0.012 * F))
d.rectangle(s(0.42, 0.50, 0.58, 0.53), (200, 200, 198, 255))
d.rectangle(s(0.12, 0.10, 0.88, 0.32), GRUEN, WEISS, int(0.012 * F))
kl, _ = feld(7)
kd = ImageDraw.Draw(kl)
laeufer(kd, False)
kl = kl.crop((int(0.1 * F), int(0.24 * F), int(0.95 * F), int(0.76 * F))).resize((int(0.34 * F), int(0.20 * F)))
im.alpha_composite(kl, (int(0.33 * F), int(0.11 * F)))
setze(7, im)

# 8 absolutes Haltverbot (Zeichen 283)
im, d = feld(8)
d.ellipse(s(0.02, 0.02, 0.98, 0.98), WEISS)
d.ellipse(s(0.035, 0.035, 0.965, 0.965), ROT)
d.ellipse(s(0.14, 0.14, 0.86, 0.86), BLAU)
for a in (((0.24, 0.24), (0.76, 0.76)), ((0.76, 0.24), (0.24, 0.76))):
    d.line([(x * F, y * F) for x, y in a], ROT, int(0.095 * F))
setze(8, im)

# 9 bis 11 Lichtzeichen am Portal: rund, hell in der Mitte (grün, gelb, rot)
for i, c in ((9, (70, 255, 170)), (10, (255, 190, 40)), (11, (255, 45, 30))):
    im, d = feld(i)
    for k in range(40):
        r = 0.48 * (1 - k / 40)
        h = 0.55 + 0.45 * k / 40
        d.ellipse(s(0.5 - r, 0.5 - r, 0.5 + r, 0.5 + r), tuple(int(v * h) for v in c) + (255,))
    setze(i, im)

# 12 Notrufkabine: rote Doppeltür mit Fenstern (Foto aus dem Dölzschener Tunnel)
im, d = feld(12)
d.rectangle(s(0, 0, 1, 1), (188, 34, 24, 255))
d.rectangle(s(0, 0, 1, 1), None, (120, 20, 15, 255), int(0.03 * F))
d.line(s(0.60, 0.0, 0.60, 1.0), (110, 18, 14, 255), int(0.014 * F))
d.line(s(0.60, 0.55, 1.0, 0.55), (110, 18, 14, 255), int(0.014 * F))
d.rounded_rectangle(s(0.11, 0.10, 0.50, 0.74), 0.07 * F, (205, 212, 216, 255), (20, 20, 20, 255), int(0.018 * F))
d.rounded_rectangle(s(0.70, 0.10, 0.90, 0.46), 0.05 * F, (190, 198, 202, 255), (20, 20, 20, 255), int(0.018 * F))
text(d, 0.305, 0.24, "NOTRUF", 0.10, (30, 40, 70, 255))
text(d, 0.305, 0.36, "SOS", 0.17, ROT)
setze(12, im)

# 13 Lüftergitter
im, d = feld(13)
d.ellipse(s(0.0, 0.0, 1.0, 1.0), (150, 152, 154, 255))
d.ellipse(s(0.07, 0.07, 0.93, 0.93), (22, 23, 25, 255))
import math
for k in range(12):
    a = math.tau * k / 12
    d.line(s(0.5, 0.5, 0.5 + 0.43 * math.cos(a), 0.5 + 0.43 * math.sin(a)), (92, 95, 98, 255), int(0.035 * F))
for r in (0.14, 0.24, 0.34):
    d.ellipse(s(0.5 - r, 0.5 - r, 0.5 + r, 0.5 + r), None, (120, 122, 124, 255), int(0.012 * F))
d.ellipse(s(0.40, 0.40, 0.60, 0.60), (96, 98, 100, 255))
setze(13, im)

# 14 weiße Leuchtfläche, 15 Schaltschrank
im, d = feld(14)
d.rectangle(s(0, 0, 1, 1), (255, 255, 255, 255))
setze(14, im)
im, d = feld(15)
d.rectangle(s(0, 0, 1, 1), (132, 136, 134, 255), (84, 87, 86, 255), int(0.02 * F))
d.line(s(0.5, 0.0, 0.5, 1.0), (84, 87, 86, 255), int(0.014 * F))
for k in range(5):
    y = 0.72 + 0.04 * k
    d.line(s(0.10, y, 0.40, y), (70, 72, 71, 255), int(0.014 * F))
    d.line(s(0.60, y, 0.90, y), (70, 72, 71, 255), int(0.014 * F))
setze(15, im)

ZIEL.parent.mkdir(parents=True, exist_ok=True)
blatt.resize((1024, 1024), Image.LANCZOS).save(ZIEL, optimize=True)
print(ZIEL, ZIEL.stat().st_size // 1024, "KB")
