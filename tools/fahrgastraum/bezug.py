"""Sitzbezüge der Dresdner Bahnen und Busse, nach Fotos selbst gezeichnet (keine Bildausschnitte).

Aufruf: python bezug.py, schreibt godot/assets/textures/bezug_punkte.png, bezug_loewe.png und bezug_bus.png.
Ausmessen ließ sich der Stoff an der Breite des Polsters (42 cm). Alpha = Flor (1 = hoch, 0 = platt), daraus macht der Shader Relief und Glanz.

- punkte (NGT D12DD, ebenso NGT6DD und NGT8DD): dunkle Punkte im versetzten Raster von 20 mm, auf Gelb 6 mm groß, zur anderen Sitzseite hin
  wachsend bis zum Schachbrett auf Graubeige. 42 x 21 cm, links liegt an der Fuge zwischen zwei Sitzen.
- loewe (NGT DX DD): steigende Löwen, abwechselnd gespiegelt, auf Violettschwarz mit hellen Querrippen alle 5,3 mm. 84 x 96 cm, ein Sitzpaar.
- bus: dunkel geflammter Grund mit Blättern, ockergelben Umrissen und schrägen Strichgruppen, 70 x 70 cm. Den Schriftzug des Originals
  lässt der Nachbau weg, Markenzeichen kommen im Spiel nicht vor (THIRD_PARTY.md).
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../godot/assets/textures")


def weich(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rauschen(w, h, zellen_x, zellen_y, saat):
    """Kachelbares weiches Rauschen 0..1"""
    g = np.random.default_rng(saat).random((zellen_y, zellen_x))
    x, y = np.arange(w) / w * zellen_x, np.arange(h) / h * zellen_y
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, (y - j)[:, None]
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i2, j2 = (i + 1) % zellen_x, (j + 1) % zellen_y
    return (g[j][:, i] * (1 - u) + g[j][:, i2] * u) * (1 - v) + (g[j2][:, i] * (1 - u) + g[j2][:, i2] * u) * v


def sichern(name, rgb, flor):
    b = np.dstack([np.clip(rgb, 0, 255), np.clip(flor, 0, 1) * 255]).round().astype(np.uint8)
    Image.fromarray(b, "RGBA").save(os.path.join(ZIEL, name), optimize=True)
    print(name, b.shape)


def punkte():
    W, H = 1024, 512
    x = (np.arange(W) + 0.5) / W * 0.42
    y = ((np.arange(H) + 0.5) / H * 0.21)[:, None]
    u = x / 0.42
    # Rasterpunkt wie im Druck: cos mal cos hat seine Gipfel im versetzten Raster, die Schwelle 0 ergibt das Schachbrett
    f = np.cos(2 * np.pi * (x - 0.004) / 0.020) * np.cos(2 * np.pi * y / 0.021)
    wachs = weich(0.04, 0.84, u)
    schwelle = 0.62 * (1 - wachs) ** 0.9 + 0.01
    # Die Fäden fransen den Rand leicht aus
    f = f + (rauschen(W, H, 420, 210, 1) - 0.5) * 0.10
    punkt = weich(-0.05, 0.05, f - schwelle)
    gelb, grau, dunkel = np.array((226, 172, 22.0)), np.array((158, 151, 144.0)), np.array((36, 34, 40.0))
    # Der Wechsel von Gelb zu Grau geschieht in einzelnen Fäden
    faden = rauschen(W, H, 300, 26, 2) * 0.5 + 0.5 * (np.sin(2 * np.pi * (x + y * 0.95) / 0.0052) * 0.5 + 0.5)
    k = weich(-0.10, 0.10, (u - 0.53) * 2.6 - (faden - 0.5) * 0.55)[..., None]
    grund = gelb * (1 - k) + grau * k
    grund = grund * (0.94 + 0.12 * rauschen(W, H, 512, 64, 3))[..., None]
    rgb = grund * (1 - punkt[..., None]) + dunkel * (0.9 + 0.2 * rauschen(W, H, 256, 256, 4))[..., None] * punkt[..., None]
    sichern("bezug_punkte.png", rgb, 0.45 + 0.45 * (1 - punkt) + 0.2 * (rauschen(W, H, 512, 256, 5) - 0.5))


# Löwe nach rechts, Einheit 0,755 mm, Ursprung oben links
KOERPER = [(150, 168), (232, 165), (247, 182), (292, 185), (290, 240), (268, 250), (240, 262), (235, 277), (268, 281), (250, 300), (221, 310), (223, 320), (300, 325), (305, 333), (332, 308),
           (360, 265), (379, 236), (371, 207), (367, 182), (396, 186), (412, 188), (440, 171), (471, 171), (469, 205), (461, 224), (476, 240), (470, 276), (440, 272), (414, 268), (405, 300), (400, 350),
           (385, 386), (364, 375), (334, 367), (331, 408), (345, 440), (366, 450), (378, 430), (396, 420), (415, 409), (429, 430), (433, 455), (451, 475), (466, 496), (445, 515), (420, 522), (410, 545),
           (390, 569), (371, 545), (364, 520), (340, 526), (315, 512), (294, 515), (268, 530), (243, 551), (227, 580), (234, 604), (256, 615), (290, 604), (310, 584), (330, 570), (352, 571), (370, 590),
           (377, 620), (364, 650), (340, 666), (320, 690), (312, 730), (326, 745), (345, 730), (361, 724), (373, 745), (360, 770), (363, 796), (350, 813), (320, 809), (290, 815), (270, 823), (244, 820),
           (262, 786), (240, 765), (219, 740), (211, 710), (240, 690), (241, 680), (205, 684), (208, 742), (232, 800), (262, 838), (310, 862), (352, 901), (280, 889), (199, 891), (194, 868), (206, 840),
           (121, 806), (94, 774), (140, 779), (180, 774), (150, 735), (124, 715), (75, 715), (54, 704), (45, 680), (43, 560), (46, 424), (70, 428), (108, 455), (126, 440), (152, 418), (160, 330), (152, 240)]
SCHWANZ = [(104, 130), (150, 127), (143, 160), (139, 240), (146, 330), (140, 400), (122, 432), (94, 425), (65, 376), (47, 326), (40, 255), (45, 205), (64, 170), (94, 146)]
LOCH = [(112, 462), (156, 440), (154, 466), (131, 545), (112, 605), (121, 665), (115, 690), (86, 690), (82, 645), (95, 605), (119, 527), (124, 496)]
ZUNGE = [(248, 264), (300, 262), (324, 241), (319, 217), (303, 206), (322, 204), (341, 220), (346, 246), (331, 266), (300, 273), (248, 275)]
AUGE = [(206, 188), (222, 190), (230, 197), (214, 197)]


def rund(p):
    """Ecken einmal brechen, der gewebte Umriss ist nicht messerscharf"""
    p = np.array(p, float)
    q = np.roll(p, -1, 0)
    return np.stack([p * 0.8 + q * 0.2, p * 0.2 + q * 0.8], 1).reshape(-1, 2)


def loewe():
    W, H, F = 1024, 1024, 4
    bild = Image.new("L", (W * F, H * F), 0)
    z = ImageDraw.Draw(bild)
    mx, my = W * F / 0.84, H * F / 0.96

    def setze(x0, y0, links):
        for teil, wert in ((KOERPER, 255), (SCHWANZ, 255), (ZUNGE, 255), (LOCH, 0), (AUGE, 0)):
            p = (rund(teil) - (255, 510)) * 0.000755 * ((-1, 1) if links else (1, 1)) + (x0, y0)
            for dx in (-0.84, 0, 0.84):
                for dy in (-0.96, 0, 0.96):
                    z.polygon([((a + dx) * mx, (b + dy) * my) for a, b in p], fill=wert)
    # Ein Löwe je Sitz, der zweite gespiegelt und tiefer: Kopf in der Lehne, Hinterpfoten auf der Sitzfläche
    setze(0.20, 0.385, False)
    setze(0.655, 0.535, True)
    m = np.asarray(bild.resize((W, H), Image.LANCZOS)).astype(float) / 255
    y = ((np.arange(H) + 0.5) / H)[:, None]
    rippe = weich(0.25, 0.75, 0.5 + 0.5 * np.cos(2 * np.pi * y * 180)) * np.ones((1, W))
    korn = rauschen(W, H, 512, 180, 7)
    dunkel = np.array((39, 33, 43.0)) * (1 - rippe[..., None]) + np.array((92, 88, 90.0)) * rippe[..., None]
    gelb = np.array((178, 130, 24.0)) * (1 - rippe[..., None]) + np.array((212, 164, 44.0)) * rippe[..., None]
    rgb = (dunkel * (1 - m[..., None]) + gelb * m[..., None]) * (0.90 + 0.20 * korn)[..., None]
    sichern("bezug_loewe.png", rgb, 0.40 + 0.35 * rippe + 0.25 * (korn - 0.5) + 0.1 * m)


def bus():
    W = 1024
    F = 2
    n = rauschen(W, W, 9, 9, 11) * 0.5 + rauschen(W, W, 24, 24, 12) * 0.3 + rauschen(W, W, 70, 70, 13) * 0.2
    fetzen = rauschen(W, W, 14, 11, 14) * 0.55 + rauschen(W, W, 60, 60, 15) * 0.45
    rgb = np.ones((W, W, 1)) * np.array((74, 74, 84.0))
    for lo, hi, farbe, wer in ((0.54, 0.60, (44, 43, 50), n), (0.64, 0.68, (30, 29, 33), fetzen), (0.30, 0.25, (98, 96, 102), n), (0.27, 0.23, (122, 96, 44), fetzen)):
        k = weich(0, 1, (wer - lo) / (hi - lo))[..., None] * 0.85
        rgb = rgb * (1 - k) + np.array(farbe, float) * k
    ebene = Image.fromarray(rgb.round().astype(np.uint8)).resize((W * F, W * F))
    z = ImageDraw.Draw(ebene)
    px = W * F / 0.70
    rng = np.random.default_rng(21)

    def poly(p, farbe, zu=True, breit=0):
        for dx in (-0.7, 0, 0.7):
            for dy in (-0.7, 0, 0.7):
                q = [((a + dx) * px, (b + dy) * px) for a, b in p]
                if zu:
                    z.polygon(q, fill=farbe)
                else:
                    z.line(q, fill=farbe, width=max(1, int(breit * px)), joint="curve")

    ocker, blass, schwarz, mitte = (196, 148, 30), (150, 132, 88), (27, 26, 30), (60, 60, 70)
    for k in range(13):                                                                       # Blätter, rund 13 x 7 cm
        o, w = np.array((rng.random() * 0.7, rng.random() * 0.7)), rng.random() * np.pi * 2
        l, b = rng.uniform(0.050, 0.072), rng.uniform(0.020, 0.034)
        e, f = np.array((np.cos(w), np.sin(w))), np.array((-np.sin(w), np.cos(w)))
        t = np.linspace(-1, 1, 24)
        bauch = b * (1 - t * t) ** 0.8 * (1 + 0.25 * t)
        rand = np.concatenate([o + np.outer(t * l, e) + np.outer(bauch, f), (o + np.outer(t * l, e) - np.outer(bauch, f))[::-1]])
        poly(rand, mitte if k % 3 else schwarz)
        # Der Umriss ist nur auf einer Seite gewebt, innen zwei dunkle Rippen
        poly(rand[2:22], ocker if k % 2 else blass, False, 0.0022)
        for s in (-0.35, 0.3):
            poly(o + np.outer(t[4:20] * l * 0.8, e) + np.outer(bauch[4:20] * s, f), schwarz if k % 3 else blass, False, 0.0045)
    for k, (x, y, farbe, dreh) in enumerate(((0.10, 0.10, ocker, 0), (0.42, 0.03, schwarz, 0), (0.30, 0.30, schwarz, np.pi), (0.55, 0.24, ocker, 0), (0.07, 0.47, ocker, 0), (0.40, 0.55, schwarz, np.pi), (0.60, 0.60, ocker, 0))):
        for j in range(4):                                                                    # schräge Strichgruppen
            d = np.array([(-0.004 + j * 0.0105, 0.021), (0.0015 + j * 0.0105, 0.021), (0.0125 + j * 0.0105, -0.021), (0.007 + j * 0.0105, -0.021)])
            d[:, 0] *= 1 if j else 0.9
            c, s = np.cos(dreh - 0.10), np.sin(dreh - 0.10)
            poly(d @ np.array(((c, s), (-s, c))) + (x, y), farbe)
    for k in range(46):                                                                       # ockergelbe Fetzen
        o, r = np.array((rng.random() * 0.7, rng.random() * 0.7)), rng.uniform(0.003, 0.011)
        w = np.sort(rng.random(7)) * np.pi * 2
        poly(o + np.stack([np.cos(w) * r * 1.6, np.sin(w) * r], 1) * rng.uniform(0.5, 1.1, (7, 1)), (150, 112, 30) if k % 2 else (92, 84, 66))
    rgb = np.asarray(ebene.filter(ImageFilter.GaussianBlur(1.2)).resize((W, W), Image.LANCZOS)).astype(float)
    korn = rauschen(W, W, 512, 512, 16)
    rgb = rgb * (0.86 + 0.28 * korn)[..., None]
    sichern("bezug_bus.png", rgb, 0.45 + 0.5 * korn)


if __name__ == "__main__":
    punkte()
    loewe()
    bus()
