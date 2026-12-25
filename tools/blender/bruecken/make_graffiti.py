"""Motivbogen für Bemalung an Brückenpfeilern: einzelne Schriftzüge mit Freirand, jeder für sich zu setzen, dazu grau
überrollte Stellen. Frei erfundene Buchstabenfolgen aus eigenen Strichskeletten (keine Schriftdatei, keine Fotovorlage).
Aufruf: python make_graffiti.py <bogen.png> <motive.json> [Bildpunkte je Meter]
motive.json: Name -> [u0, v0, u1, v1, Breite m, Höhe m], v von oben. Das erste Zeichen des Namens ist die Art:
P überrollte Stelle, S Silberbuchstaben, B farbiges Stück, W schneller Zweifarbiger, K Kürzel."""
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PX = float(sys.argv[3]) if len(sys.argv) > 3 else 150.0
BOGEN = (round(4096 * PX / 150), round(2048 * PX / 150))
SS = 2
K = PX * SS                                         # Zeichenpunkte je Meter
rnd = random.Random(4711)

# Skelette im Einheitskasten (x nach rechts, y nach unten)
A = {
    "A": [[(0, 1), (.5, 0), (1, 1)], [(.22, .62), (.78, .62)]], "B": [[(0, 0), (0, 1), (.7, 1), (.95, .75), (.6, .5), (0, .5)], [(0, 0), (.6, 0), (.85, .24), (.6, .5)]],
    "D": [[(0, 0), (0, 1), (.55, 1), (1, .6), (.9, .2), (.5, 0), (0, 0)]], "E": [[(1, 0), (0, .05), (0, .95), (1, 1)], [(0, .5), (.8, .48)]], "F": [[(1, 0), (0, .04), (0, 1)], [(0, .48), (.75, .46)]],
    "G": [[(1, .15), (.5, 0), (0, .4), (.1, .85), (.55, 1), (1, .85), (1, .55), (.6, .55)]], "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .52), (1, .48)]], "I": [[(.5, 0), (.5, 1)]],
    "K": [[(0, 0), (0, 1)], [(1, 0), (.1, .52), (1, 1)]], "L": [[(0, 0), (0, 1), (.95, 1)]], "M": [[(0, 1), (.05, 0), (.5, .6), (.95, 0), (1, 1)]], "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "O": [[(.5, 0), (.05, .25), (.05, .75), (.5, 1), (.95, .75), (.95, .25), (.5, 0)]], "P": [[(0, 1), (0, 0), (.7, 0), (1, .28), (.65, .55), (0, .55)]],
    "R": [[(0, 1), (0, 0), (.7, 0), (.95, .26), (.65, .5), (0, .5)], [(.45, .5), (1, 1)]], "S": [[(1, .12), (.5, 0), (.05, .2), (.25, .46), (.8, .55), (.95, .82), (.5, 1), (0, .88)]],
    "T": [[(0, .03), (1, 0)], [(.5, 0), (.5, 1)]], "U": [[(0, 0), (.03, .75), (.5, 1), (.97, .75), (1, 0)]], "V": [[(0, 0), (.5, 1), (1, 0)]], "X": [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    "Y": [[(0, 0), (.5, .5), (1, 0)], [(.5, .5), (.5, 1)]], "Z": [[(0, 0), (1, .03), (0, .97), (1, 1)]],
}


def smooth(p, n=10):
    """Catmull-Rom durch die Stützpunkte"""
    if len(p) < 3:
        return p
    q = [p[0]] + list(p) + [p[-1]]
    if p[0] == p[-1]:
        q = [p[-2]] + list(p) + [p[1]]
    o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = (np.array(v, float) for v in q[i - 1:i + 3])
        for k in range(n):
            t = k / n
            o.append(tuple(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    o.append(p[-1])
    return o


def stroke(d, pts, w, v=255):
    d.line(pts, fill=v, width=max(int(w), 1), joint="curve")
    for x, y in pts:
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=v)


def kante(d, p, w):
    """Strich mit eckigen Enden, an den Knicken gerundet"""
    zu = p[0] == p[-1]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(p[:-1], p[1:])):
        n = max(math.hypot(x1 - x0, y1 - y0), 1e-6)
        u, v = (x1 - x0) / n * w / 2, (y1 - y0) / n * w / 2
        if i == 0 and not zu:
            x0, y0 = x0 - u, y0 - v
        if i == len(p) - 2 and not zu:
            x1, y1 = x1 + u, y1 + v
        d.polygon([(x0 - v, y0 + u), (x1 - v, y1 + u), (x1 + v, y1 - u), (x0 + v, y0 - u)], fill=255)
    for x, y in (p if zu else p[1:-1]):             # Knicke füllen
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)


class Blatt:
    """Zeichenfläche eines Motivs, Maße in Metern"""
    def __init__(self, w, h):
        self.size = (int(w * K), int(h * K))
        self.im = Image.new("RGBA", self.size, (0, 0, 0, 0))

    def mask(self):
        m = Image.new("L", self.size, 0)
        return m, ImageDraw.Draw(m)

    def put(self, m, col, alpha=1.0):
        bb = m.getbbox()
        if bb is None:
            return
        ma = np.asarray(m.crop(bb), np.float32)[..., None] / 255 * alpha
        c = np.array(col, np.float32) / 255 if isinstance(col, tuple) else np.asarray(col.crop(bb), np.float32) / 255
        a0 = np.asarray(self.im.crop(bb), np.float32) / 255
        a = ma + a0[..., 3:] * (1 - ma)
        rgb = (c * ma + a0[..., :3] * a0[..., 3:] * (1 - ma)) / np.maximum(a, 1e-4)
        self.im.paste(Image.fromarray((np.concatenate([rgb, a], 2) * 255 + .5).astype(np.uint8), "RGBA"), bb[:2])


def blur(m, r):
    bb = m.getbbox()
    if bb is None:
        return m
    q = int(r * 3)
    bb = (max(bb[0] - q, 0), max(bb[1] - q, 0), min(bb[2] + q, m.width), min(bb[3] + q, m.height))
    m.paste(m.crop(bb).filter(ImageFilter.GaussianBlur(r)), bb[:2])
    return m


def dick(m, r):
    """Maske rundum um r Zeichenpunkte verbreitern"""
    return blur(m.copy(), r).point(lambda v: min(255, max(0, (v - 12) * 9)))


def verlauf(size, c0, c1, y0, y1, wolken=.7):
    """Verlauf von oben nach unten mit Farbwolken"""
    g = np.random.default_rng(rnd.randrange(99999))
    n = np.asarray(Image.fromarray((g.random((7, max(size[0] // 90, 3))) * 255).astype(np.uint8)).resize(size, Image.BICUBIC), np.float32) / 255
    y = np.clip((np.arange(size[1])[:, None] - y0) / max(y1 - y0, 1) + (n - .5) * wolken, 0, 1)[..., None]
    return Image.fromarray((np.array(c0) * (1 - y) + np.array(c1) * y).astype(np.uint8), "RGB")


def striche(ch, x, y0, w, h, dreh, rund, scher=0.0):
    o = []
    for s in A[ch]:
        p = [((q[0] - .5) * w - (q[1] - .5) * h * scher, (q[1] - .5) * h) for q in s]
        p = [(x + w / 2 + u * math.cos(dreh) - v * math.sin(dreh), y0 + u * math.sin(dreh) + v * math.cos(dreh)) for u, v in p]
        o.append(smooth(p) if rund else p)
    return o


def laeufer(b, x0, x1, y, n, col, lang=.35, w=.012):
    """Farbnasen"""
    for i in range(n):
        m, d = b.mask()
        x, l = rnd.uniform(x0, x1), rnd.uniform(.05, lang) * K
        stroke(d, [(x, y), (x, y + l)], w * K * rnd.uniform(.7, 1.3))
        b.put(m, col, .85)


def silber(word, h=2.2, rand=(20, 20, 24), breit=.95, fett=.34, schatten=.07, halo=None, welle=.05, risse=True, farbe=((208, 211, 208), (176, 181, 180)), deckt=1.0):
    """Silberne Blockbuchstaben, ineinander geschoben, mit dunklem Rand; Ober- und Unterkante laufen leicht unruhig"""
    b = Blatt(len(word) * h * (breit + .12) + 1.2, h + 1.0)
    H, f = h * K, fett * h * K
    x, yc = .5 * K, .45 * K + H / 2
    B = []
    for i, ch in enumerate(word):
        w = H * (breit if ch != "I" else .36) * rnd.uniform(.90, 1.12)
        hi, dy, lean = H * rnd.uniform(.92, 1.06), rnd.uniform(-welle, welle) * H, rnd.uniform(-.07, .07)
        m, d = b.mask()
        for s in A[ch]:
            if ch in "OGSU":
                s = smooth(s, 6)
            kante(d, [(x + f / 2 + q[0] * (w - f) - (q[1] - .5) * lean * H, yc + dy + (q[1] - .5) * (hi - f * .84)) for q in s], f)
        d.rectangle([0, 0, m.width, yc + dy - hi / 2], fill=0)
        d.rectangle([0, yc + dy + hi / 2, m.width, m.height], fill=0)
        B.append((m, yc + dy - hi / 2, yc + dy + hi / 2, x, x + w))
        x += w - f * rnd.uniform(.02, .20)
    if halo:                                        # äußere Linie um das ganze Stück
        ms, _ = b.mask()
        for m, *_ in B:
            ms.paste(255, (0, 0), m)
        b.put(dick(ms, H * .062), halo, .92)
    for m, y0, y1, xa, xb in B:
        if schatten:
            ms, _ = b.mask()
            for q in np.linspace(.15, 1, 7):
                ms.paste(255, (int(H * schatten * q), int(H * schatten * .8 * q)), m)
            b.put(dick(ms, H * .020), (22, 22, 26), .96 * deckt)
        b.put(dick(m, H * .030), rand, .96 * deckt)
        b.put(m, verlauf(b.size, *farbe, y0, y1, .9), .97 * deckt)
        ma, d = b.mask()                            # Glanzstriche und Risslinien in der Fläche
        for i in range(rnd.randrange(2, 4)):
            u, v = rnd.uniform(xa + f * .4, xb - f * .4), rnd.uniform(y0 + H * .12, y1 - H * .15)
            stroke(d, [(u, v), (u + H * rnd.uniform(-.04, .04), v + H * rnd.uniform(.08, .20))], H * .016)
        inn = Image.new("L", b.size, 0)
        inn.paste(ma, (0, 0), dick(m, 1).point(lambda v: v))
        b.put(inn, (240, 242, 240) if rnd.random() < .5 or not risse else (40, 40, 46), .8)
    laeufer(b, .6 * K, x - .2 * K, yc + H / 2, rnd.randrange(3, 7), (40, 40, 44))
    return b


def bunt(word, h, ton, wolke, linie=(18, 18, 24), aussen=(236, 238, 234)):
    """Farbiges Stück: Farbwolke, Außenlinie, Schlagschatten, runde Buchstaben mit Verlauf und Glanz"""
    b = Blatt(len(word) * h * .98 + 1.4, h + 1.3)
    H, f = h * K, .25 * h * K
    x, yc, L = .7 * K, .6 * K + H / 2, []
    for ch in word:
        w = H * (.66 if ch != "I" else .22) * rnd.uniform(.92, 1.14)
        L.append(striche(ch, x + f * .5, yc + rnd.uniform(-.06, .06) * H, w, H * rnd.uniform(.86, 1.02), rnd.uniform(-.13, .13), True, rnd.uniform(-.1, .1)))
        x += w + f * rnd.uniform(.55, .80)
    x += f * .5
    m, d = b.mask()
    for i in range(int(8 * len(word))):             # Wolke hinter dem Stück, an den Enden kleiner
        q = rnd.random()
        r = H * rnd.uniform(.16, .34) * (1 - .45 * abs(2 * q - 1))
        u, v = .7 * K + q * (x - .7 * K), yc + rnd.uniform(-.44, .44) * H * (1 - .3 * abs(2 * q - 1))
        d.ellipse([u - r, v - r, u + r, v + r], fill=255)
    b.put(blur(m, .008 * K), wolke, .88)
    alle = lambda dx, dy, w: [stroke(d, [(a + dx, c + dy) for a, c in p], w) for s in L for p in s]
    m, d = b.mask()
    alle(H * .035, H * .035, f * 1.95)
    b.put(blur(m, .004 * K), aussen, .92)
    m, d = b.mask()
    for q in np.linspace(.2, 1, 4):
        alle(H * .085 * q, H * .075 * q, f * 1.36)
    b.put(m, linie, .96)
    voll = verlauf(b.size, ton[0], ton[1], yc - H / 2, yc + H / 2)
    for s in L:
        m, d = b.mask()
        for p in s:
            stroke(d, p, f * 1.36)
        b.put(m, linie)
        m, d = b.mask()
        for p in s:
            stroke(d, p, f)
        b.put(m, voll, .98)
        m, d = b.mask()
        for p in s:
            q = p[len(p) // 6: len(p) // 3 + 1]
            if len(q) > 1:
                stroke(d, [(a - f * .24, c - f * .24) for a, c in q], f * .13)
        b.put(m, (246, 247, 244), .9)
    laeufer(b, .9 * K, x, yc + H * .55, rnd.randrange(3, 8), linie, .4, .010)
    return b


def wurf(word, h, voll, linie, scher=.18):
    """Schneller Schriftzug: dicke runde Buchstaben, eine Füllfarbe, eine Linie, die Füllung reicht nicht überall hin"""
    b = Blatt(len(word) * h * 1.0 + 1.2, h + 1.1)
    H, f = h * K, .36 * h * K
    x, yc, L = .6 * K, .5 * K + H / 2, []
    for ch in word:
        w = H * (.62 if ch != "I" else .16) * rnd.uniform(.9, 1.15)
        L.append(striche(ch, x + f * .5, yc + rnd.uniform(-.07, .07) * H, w, H * rnd.uniform(.72, .84), rnd.uniform(-.12, .12), True, scher))
        x += w + f * rnd.uniform(.35, .55)
    for s in L:
        m, d = b.mask()
        for p in s:
            stroke(d, p, f * 1.18)
        b.put(m, linie, .97)
        m, d = b.mask()
        for p in s:
            stroke(d, [(a + H * .012, c + H * .015) for a, c in p], f * .94)
        b.put(blur(m, .006 * K), verlauf(b.size, voll, tuple(int(v * .86) for v in voll), yc - H / 2, yc + H / 2), .93)
    laeufer(b, .8 * K, x, yc + H * .5, rnd.randrange(2, 6), linie, .5, .010)
    return b


def kuerzel(word, h, col, dicke=.075, strich=True):
    """Unterschrift in einem Zug, geneigt, mit Unterstrich"""
    b = Blatt(len(word) * h * .95 + 1.0, h + .8)
    H, x, yc = h * K, .4 * K, .35 * K + h * K / 2
    m, d = b.mask()
    for ch in word:
        w = H * (.6 if ch != "I" else .15) * rnd.uniform(.85, 1.2)
        for p in striche(ch, x, yc + rnd.uniform(-.08, .08) * H, w, H * rnd.uniform(.8, 1.1), rnd.uniform(-.15, .15), rnd.random() < .7, .28):
            stroke(d, p, H * dicke * rnd.uniform(.85, 1.15))
        x += w * rnd.uniform(.98, 1.18)
    if strich:
        stroke(d, smooth([(.35 * K, yc + H * .78), (x * .5, yc + H * .66), (x, yc + H * .74), (x + H * .25, yc + H * .58)]), H * dicke * .8)
    b.put(blur(m, .004 * K), col, .94)
    laeufer(b, .5 * K, x, yc + H * .45, rnd.randrange(0, 3), col, .25, .007)
    return b


def putz(w, h, col, geist=None):
    """Grau überrollte Stelle: Bahnen einer Farbrolle mit ungleich langen Enden, darunter schimmert der alte Schriftzug"""
    b = Blatt(w + .4, h + .4)
    m, d = b.mask()
    x = .2 * K
    while x < (w + .08) * K:
        r = rnd.uniform(.20, .27) * K
        y0, y1 = (.2 + rnd.uniform(0, .22)) * K, (.2 + h - rnd.uniform(0, .20)) * K
        d.polygon([(x, y0 + rnd.uniform(-.03, .03) * K), (x + r, y0 + rnd.uniform(-.03, .03) * K), (x + r, y1), (x, y1 + rnd.uniform(-.04, .04) * K)], fill=int(rnd.uniform(222, 255)))
        x += r * rnd.uniform(.80, .95)
    b.put(blur(m, .012 * K), verlauf(b.size, col, tuple(int(v * .93) for v in col), 0, b.size[1], 1.6), .93)
    if geist:
        g = wurf(geist, h * .62, (0, 0, 0), (0, 0, 0)).im.getchannel("A")
        ms, _ = b.mask()
        ms.paste(g.point(lambda v: v // 7), (int(.15 * K), int((h * .5 + .2) * K) - g.height // 2))
        b.put(ms, tuple(int(v * .6) for v in col), 1.0)
    return b


def motive():
    SW, WS = (18, 18, 22), (236, 238, 234)
    M = {
        # große Silberbuchstaben (Autobahnbrücke, Eisenbahnbrücke, zweite Reihe der Flügelwegbrücke)
        "S1": silber("RAKO", 2.15, fett=.36, breit=1.02), "S2": silber("VELT", 2.05, rand=(44, 92, 168), fett=.29, breit=.98, schatten=0),
        "S3": silber("DUN", 2.10, fett=.37, breit=1.12, halo=(198, 200, 196)), "S4": silber("ZAPE", 1.75, fett=.33, breit=.92, schatten=.10),
        "S5": silber("HEX", 2.00, rand=(44, 92, 168), fett=.30, breit=1.0, schatten=0), "S6": silber("MOV", 1.45, fett=.35, breit=1.08, schatten=.05), "S7": silber("GRIK", 1.60, fett=.31, breit=.88, halo=(150, 52, 60)),
        # ausgeblichene Großbuchstaben
        "S8": silber("BEKO", 1.9, rand=(122, 104, 96), fett=.30, breit=1.0, schatten=0, farbe=((186, 190, 168), (164, 172, 158)), deckt=.62, risse=False),
        "S9": silber("LUR", 2.0, rand=(104, 116, 104), fett=.33, breit=1.02, schatten=0, farbe=((178, 184, 176), (150, 160, 152)), deckt=.55, risse=False),
        "S0": silber("TIRUN", 2.1, rand=(58, 56, 54), fett=.25, breit=1.05, schatten=0, farbe=((172, 166, 154), (160, 154, 143)), deckt=.50, risse=False),
        # eine Zeile aus einem Guss (Strompfeiler der Eisenbahnbrücke Niederwartha)
        "SA": silber("NEBELUX", 1.15, rand=(34, 34, 38), fett=.25, breit=1.08, schatten=0, welle=.02),
        # farbige Stücke
        "B1": bunt("SIMU", 1.25, ((38, 84, 166), (128, 190, 232)), (196, 206, 214)), "B2": bunt("KLIX", 1.15, ((196, 48, 60), (244, 176, 62)), (74, 40, 50), aussen=(244, 214, 120)),
        "B3": bunt("NOKS", 1.35, ((40, 126, 84), (176, 216, 104)), (40, 62, 74)), "B4": bunt("TUFE", 1.10, ((124, 52, 142), (232, 134, 190)), (206, 190, 214)),
        "B5": bunt("PYR", 1.30, ((224, 116, 40), (250, 220, 130)), (110, 34, 40), aussen=(30, 30, 34)), "B6": bunt("LUMB", 1.05, ((30, 140, 160), (196, 234, 232)), (150, 160, 164)),
        # schnelle Zweifarbige
        "W1": wurf("OBO", 1.0, (214, 218, 70), SW), "W2": wurf("FOZ", .95, (222, 224, 220), SW), "W3": wurf("BEK", 1.05, (206, 210, 208), (150, 34, 44)),
        "W4": wurf("RUK", .9, (120, 186, 220), (24, 40, 92)), "W5": wurf("GOP", .85, (176, 40, 44), SW),
        # Kürzel
        "K1": kuerzel("RAKO", .42, SW), "K2": kuerzel("ZEX", .55, SW, .09), "K3": kuerzel("SIMU", .34, (170, 34, 44)), "K4": kuerzel("NOK", .46, (36, 66, 150), .085),
        "K5": kuerzel("VLT", .60, SW, .07, False), "K6": kuerzel("HEXO", .30, (60, 60, 66)), "K7": kuerzel("MOVA", .40, WS, .085), "K8": kuerzel("DUB", .50, (120, 40, 110)),
        "K9": kuerzel("PYRA", .36, SW, .08, False), "K0": kuerzel("GRK", .48, WS, .075), "KG": kuerzel("SOFU", .50, (38, 112, 74), .085),
    }
    P = {"P1": putz(3.2, 1.7, (158, 154, 146), "OBO"), "P2": putz(2.3, 1.3, (134, 131, 126)), "P3": putz(4.4, 1.9, (174, 170, 160), "RAKO"), "P4": putz(1.7, 1.1, (142, 129, 109), "ZEX"), "P5": putz(2.8, 1.0, (186, 183, 175))}
    return M, P


def schnitt(im):
    """auf den Inhalt beschneiden"""
    bb = im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    return im.crop(bb)


def main():
    M, P = motive()
    Z = {}
    for n, b in M.items():
        q = schnitt(b.im)
        Z[n] = (q.resize((max(q.width // SS, 1), max(q.height // SS, 1)), Image.LANCZOS), q.width / K, q.height / K)
    for n, b in P.items():                          # weiche Flächen brauchen weniger Auflösung
        q = schnitt(b.im)
        Z[n] = (q.resize((int(q.width / SS * .45), int(q.height / SS * .45)), Image.LANCZOS), q.width / K, q.height / K)
    rand = max(round(.12 * PX), 4)                  # Freirand zwischen den Motiven, damit die Mip-Stufen nicht ineinander laufen
    bogen = Image.new("RGBA", BOGEN, (0, 0, 0, 0))
    x = y = rand
    zeile, L, belegt = 0, {}, 0
    for n, (q, w, h) in sorted(Z.items(), key=lambda v: -v[1][0].height):
        if x + q.width + rand > BOGEN[0]:
            x, y, zeile = rand, y + zeile + rand, 0
        assert y + q.height + rand <= BOGEN[1], "Bogen voll bei " + n
        bogen.paste(q, (x, y))
        L[n] = [round(v, 6) for v in (x / BOGEN[0], y / BOGEN[1], (x + q.width) / BOGEN[0], (y + q.height) / BOGEN[1], w, h)]
        belegt += q.width * q.height
        x, zeile = x + q.width + rand, max(zeile, q.height)
    print("Motive", len(L), "belegt %.0f %%" % (100 * belegt / BOGEN[0] / BOGEN[1]), "Unterkante", y + zeile, "von", BOGEN[1])
    im = np.asarray(bogen, np.float32)
    # Abwitterung: Poren, ausgeblichen
    W, H = BOGEN
    g = np.random.default_rng(7)
    n = np.asarray(Image.fromarray((g.random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    gross = np.asarray(Image.fromarray((g.random((H // 70, W // 70)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    a = im[..., 3] / 255 * np.clip(1.08 - .30 * (n > .76) * (gross > .45) - .38 * (g.random((H, W)) > .972) - .22 * np.clip(gross - .62, 0, 1), 0, 1)
    rgb = im[..., :3]
    grau = rgb.mean(2, keepdims=True)
    rgb = (grau + (rgb - grau) * .84) * .92 + 8
    # Randfarbe unter durchsichtige Stellen ziehen, sonst entstehen dunkle Säume in den Mip-Stufen
    out = Image.fromarray(np.concatenate([rgb.clip(0, 255), (a * 255)[..., None]], 2).astype(np.uint8), "RGBA")
    bl = out.convert("RGBa").filter(ImageFilter.GaussianBlur(max(PX * .07, 2))).convert("RGBA").convert("RGB")
    fertig = Image.composite(out.convert("RGB"), bl, out.getchannel("A").point(lambda v: 255 if v > 8 else 0))
    fertig.putalpha(out.getchannel("A"))
    fertig.save(sys.argv[1], optimize=True)
    json.dump(L, open(sys.argv[2], "w"), indent=0, sort_keys=True)


if __name__ == "__main__":
    main()
