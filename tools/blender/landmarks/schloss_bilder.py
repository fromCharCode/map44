"""Eigene Bildtexturen des Residenzschlosses: Sgraffito und Inschriften des Großen Schlosshofs, Malerei der Loggia, Reliefs.

  python3 -B tools/blender/landmarks/schloss_bilder.py [vorschau]   schreibt nach godot/assets/textures/landmarks/

Alles frei gezeichnet: Figuren kommen aus den eigenen 3D-Figuren (figuren.py), Ranken, Beschlagwerk und Kartuschen aus
Höhenfeldern. Ein Höhenfeld dient zweimal, als Relief (Normale und Vertiefung) und als Kratzputz (Schraffur nach Lichteinfall),
so sehen Stein- und Putzdekor aus wie von einer Hand. Braucht numpy, scipy und Pillow.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import figuren
from schloss_masse import TAFEL, SG, SG_B, SG_PX, SCHRIFT, SCHRIFT_PXM, SCHRIFT_H, RE, RE_B, RE_PX, FR, FR_B, FR_PX, FR_OBEN, MARMOR_BILD

ZIEL = os.path.join(HIER, '..', '..', '..', 'godot', 'assets', 'textures', 'landmarks')
R = np.random.default_rng(1548)
DUNKEL, HELL = np.array([90, 91, 95.]), np.array([224, 222, 214.])       # Putzgrund und Kalktünche, sRGB
_kar = {}


# ---------- Höhenfelder: a[y, x] in Metern über Grund, PX Bildpunkte je Meter
class Feld:
    def __init__(self, b, h, px):
        self.px, self.b, self.h = px, b, h
        self.a = np.zeros((int(round(h * px)), int(round(b * px))), np.float32)
        self.t = np.full_like(self.a, np.nan)          # gezeichnete Schattierung der Figuren

    def _form(self, malen, hoehe, stufen=6, rund=1.0):
        """Form in Stufen aufbauen: malen(zeichner, schrumpf) mit schrumpf 0..1"""
        lagen = np.zeros_like(self.a)
        for k in range(stufen):
            q = k / stufen
            im = Image.new('L', (self.a.shape[1], self.a.shape[0]), 0)
            malen(ImageDraw.Draw(im), q)
            m = np.asarray(im) > 127
            lagen[m] = hoehe * math.sqrt(1 - (1 - (k + 1) / stufen) ** 2) * rund + hoehe * (1 - rund)
        self.a = np.maximum(self.a, lagen)

    def linie(self, pts, r, hoehe):
        """Wulst entlang einer Linie; r Zahl oder Liste je Punkt"""
        P = [(x * self.px, (self.h - y) * self.px) for x, y in pts]
        rr = [r] * len(P) if np.isscalar(r) else list(r)

        def malen(d, q):
            for i in range(len(P) - 1):
                w = (rr[i] + rr[i + 1]) * self.px * (1 - q)
                d.line([P[i], P[i + 1]], fill=255, width=max(1, int(round(w))))
                d.ellipse([P[i][0] - w / 2, P[i][1] - w / 2, P[i][0] + w / 2, P[i][1] + w / 2], fill=255)
        self._form(malen, hoehe, 5)

    def flaeche(self, pts, hoehe, rund=.8):
        P = np.array([(x * self.px, (self.h - y) * self.px) for x, y in pts])
        m = P.mean(0)
        self._form(lambda d, q: d.polygon([tuple(p) for p in m + (P - m) * (1 - q * .85)], fill=255), hoehe, 6, rund)

    def scheibe(self, x, y, r, hoehe, sq=1.0):
        c, rr = (x * self.px, (self.h - y) * self.px), r * self.px
        self._form(lambda d, q: d.ellipse([c[0] - rr * (1 - q), c[1] - rr * sq * (1 - q), c[0] + rr * (1 - q), c[1] + rr * sq * (1 - q)], fill=255), hoehe)

    def ring(self, x, y, r, b, hoehe, sq=1.0):
        t = np.linspace(0, 2 * math.pi, 40)
        self.linie([(x + r * math.cos(a), y + r * sq * math.sin(a)) for a in t], b, hoehe)

    def blatt(self, x, y, w, l, b, hoehe, krumm=.35):
        """gelapptes Akanthusblatt: Fuß x, y, Richtung w, Länge l, Breite b"""
        t = np.linspace(0, 1, 9)
        ri = w + krumm * t * 1.6
        mx = x + np.cumsum(np.cos(ri)) * l / 9
        my = y + np.cumsum(np.sin(ri)) * l / 9
        br = b * .5 * np.sin(np.pi * np.clip(t * .82 + .12, 0, 1)) * (1 + .28 * (np.arange(9) % 2))
        nx, ny = -np.sin(ri), np.cos(ri)
        self.flaeche([(a + n * c, e + o * c) for a, e, n, o, c in zip(mx, my, nx, ny, br)] +
                     [(a - n * c, e - o * c) for a, e, n, o, c in list(zip(mx, my, nx, ny, br))[::-1]], hoehe)
        self.linie(list(zip(mx, my)), b * .05, hoehe * 1.15)

    def spirale(self, x, y, rad, w0, dreh, r0, hoehe, gang=1.6, bl=True):
        """Rankenspirale um x, y, die bei Winkel w0 am Außenrand beginnt; dreh +1 gegen den Uhrzeiger"""
        t = np.linspace(0, 1, 34)
        rr = rad * (1 - t * .86)
        a = w0 + dreh * t * gang * 2 * math.pi
        P = [(x + q * math.cos(k), y + q * math.sin(k)) for q, k in zip(rr, a)]
        self.linie(P, list(r0 * (1 - .6 * t)), hoehe)
        if bl:
            for i in range(1, 27, 3):
                for sg in (-1, 1):
                    self.blatt(P[i][0], P[i][1], a[i] + dreh * math.pi / 2 - sg * dreh * .80, rad * (.56 if sg > 0 else .40) * (1 - t[i] * .5), rad * .36 * (1 - t[i] * .4), hoehe * .8, -.6 * sg * dreh)
        n = 6
        for k in range(n):
            self.blatt(x, y, k * 2 * math.pi / n, rad * .36, rad * .26, hoehe * .9, 0)
        self.scheibe(x, y, rad * .10, hoehe * 1.2)

    def setze(self, name, x, y, hoehe, yaw=0.0, tief=.05, spiegel=False):
        """Figur mit den Füßen bei x, y und der angegebenen Höhe als Flachrelief"""
        z, ton = karte(name, yaw)
        s = hoehe * self.px / KARTE
        im = Image.fromarray(np.where(z > 0, z, 0).astype(np.float32)).resize((max(1, int(z.shape[1] * s)), max(1, int(z.shape[0] * s))), Image.BILINEAR)
        q = np.asarray(im)
        q = q[:, ::-1] if spiegel else q
        qt = np.asarray(Image.fromarray(ton).resize(im.size, Image.BILINEAR))
        qt = qt[:, ::-1] if spiegel else qt
        q = q * tief
        x0, y0 = int(x * self.px - q.shape[1] / 2), int((self.h - y) * self.px - q.shape[0])
        a, b = max(0, y0), max(0, x0)
        e = self.a[a:y0 + q.shape[0], b:x0 + q.shape[1]]
        et = self.t[a:y0 + q.shape[0], b:x0 + q.shape[1]]
        qt = qt[a - y0:a - y0 + e.shape[0], b - x0:b - x0 + e.shape[1]]
        q = q[a - y0:a - y0 + e.shape[0], b - x0:b - x0 + e.shape[1]]
        m = q > tief * .12
        e[m] = q[m] + e[m] * .15
        et[m] = qt[m]


KARTE = 420


def karte(name, yaw):
    """Figur in Parallelprojektion von vorn: Tiefe 0..1 (0 = Hintergrund), Normalen; KARTE Bildpunkte Figurenhöhe"""
    k = (name, round(yaw, 2))
    if k in _kar:
        return _kar[k]
    if name not in _kar:
        _kar[name] = figuren.netz(figuren.FIGUREN[name], 120)
    V, N, F = _kar[name]
    c, s = math.cos(yaw), math.sin(yaw)
    M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    V, N = V @ M.T, N @ M.T
    ho = V[:, 1].max() - V[:, 1].min()
    sk = KARTE / ho
    x = (-V[:, 0] + V[:, 0].max()) * sk + 2          # Figuren blicken nach -z, von dort gesehen liegt +x links
    y = (V[:, 1].max() - V[:, 1]) * sk + 2
    z = -V[:, 2]
    z = (z - z.min()) / max(1e-6, z.max() - z.min()) * .75 + .25
    b, h = int(x.max()) + 4, int(y.max()) + 4
    nv = N[F].mean(1)
    vorn = nv[:, 2] < .15
    f = F[vorn]
    o = np.argsort(z[f].mean(1))
    im = Image.new('F', (b, h), 0.0)
    d = ImageDraw.Draw(im)
    zf = z[f].mean(1)
    X, Y = x[f], y[f]
    for i in o:
        d.polygon([(X[i, 0], Y[i, 0]), (X[i, 1], Y[i, 1]), (X[i, 2], Y[i, 2])], fill=float(zf[i]))
    a = nd.median_filter(np.asarray(im), 3)
    # Schattierung aus den Normalen, Falten durch Hochpass betont; dazu schräg fallende Gewandfalten, die dem Körper folgen
    li = np.array([.50, .55, -.67])
    to = nv[vorn] @ li
    im = Image.new('F', (b, h), 0.0)
    d = ImageDraw.Draw(im)
    for i in o:
        d.polygon([(X[i, 0], Y[i, 0]), (X[i, 1], Y[i, 1]), (X[i, 2], Y[i, 2])], fill=float(to[i]))
    t = nd.gaussian_filter(np.asarray(im), 1.0)
    m = a > 0
    g = np.random.default_rng(len(name) * 7 + int(yaw * 50) + ord(name[-1]))
    ra = nd.gaussian_filter(g.standard_normal(a.shape), (26, 4.2))
    ra = nd.map_coordinates(ra, np.meshgrid(np.arange(h), np.arange(b), indexing='ij') + np.stack([np.zeros((h, b)), 26 * a + 9 * np.sin(np.arange(h) / 47.0)[:, None] * np.ones(b)]), order=1, mode='wrap')
    ra /= ra.std() + 1e-9
    tuch = np.clip((np.arange(h) / h - .17) * 9, 0, 1)[:, None] * (0.0 if name in ('held', 'putto_a', 'putto_b', 'maske', 'bueste', 'vase', 'wappen', 'greif', 'adler') else 1.0)
    t = t + 1.9 * (t - nd.gaussian_filter(np.where(m, t, .3), 11)) + ra * .13 * tuch
    # Gesicht: Augen, Brauen, Nase und Bart als Striche
    _kar[k] = (a, np.where(m, t, 0).astype(np.float32))
    return _kar[k]


# ---------- Ornamente (zeichnen in ein Feld)
def ranke(f, y0, y1, teile, r=.022, hoehe=.04, putten=0):
    """Wellenranke über die ganze Breite, läuft an den Rändern nahtlos weiter"""
    h = y1 - y0
    m = (y0 + y1) / 2
    p = f.b / teile
    A = h * .22
    xs = np.linspace(-.3 * p, f.b + .3 * p, teile * 26)
    f.linie([(x, m + A * math.sin(math.pi * x / p)) for x in xs], r, hoehe)
    for i in range(-1, teile + 1):
        sg = 1 if i % 2 == 0 else -1
        x = (i + .5) * p
        # die Spirale füllt die Bucht unter dem Wellenberg
        f.spirale(x + .10 * p, m - sg * h * .10, min(h * .38, p * .44), math.pi / 2 * sg, -sg, r, hoehe)
        for k, q in enumerate((-.46, -.30, -.12, .08, .30, .46, .62)):
            xx = x + q * p
            f.blatt(xx, m + A * math.sin(math.pi * xx / p), sg * (1.25 - .34 * k), h * .30, h * .20, hoehe * .8, -.4 * sg)
            f.blatt(xx, m + A * math.sin(math.pi * xx / p), -sg * (.3 + .2 * k), h * .22, h * .14, hoehe * .7, .4 * sg)
        if putten and i % putten == 0:
            f.setze('putto_a' if i % (2 * putten) else 'putto_b', x + .56 * p, y0 + h * .06, h * .86, .4 * sg, hoehe * 1.8, sg < 0)


def kandelaber(f, x, b, y0, y1, r=.02, hoehe=.035, kopf=0):
    """symmetrische Pilasterfüllung: Vase, Blattkelche, gegenläufige Spiralen"""
    y = y0 + .02
    k = kopf
    f.linie([(x, y0), (x, y1)], b * .035, hoehe * .8)
    while y < y1 - b * .4:
        art = k % 4
        k += 1
        if art == 0:
            hh = b * .75
            for sg in (-1, 1):
                f.spirale(x + sg * b * .25, y + hh * .5, b * .20, math.pi / 2 + (0 if sg > 0 else 0), sg, b * .035, hoehe, 1.4)
                f.blatt(x, y + hh * .15, math.pi / 2 - sg * .95, b * .34, b * .16, hoehe, -.3 * sg)
        elif art == 1:
            hh = b * .62
            f.flaeche([(x - b * .10, y), (x + b * .10, y), (x + b * .24, y + hh * .5), (x + b * .15, y + hh * .8), (x + b * .22, y + hh * .9), (x - b * .22, y + hh * .9), (x - b * .15, y + hh * .8), (x - b * .24, y + hh * .5)], hoehe * 1.2)
        elif art == 2:
            hh = b * .8
            f.setze('maske' if (k // 4) % 2 else 'bueste', x, y, hh * .85, 0, hoehe * 1.7)
            for sg in (-1, 1):
                f.blatt(x + sg * b * .2, y + hh * .2, math.pi / 2 - sg * .6, b * .36, b * .14, hoehe, -.4 * sg)
        else:
            hh = b * .5
            for sg in (-1, 1):
                for q in (.3, .9, 1.4):
                    f.blatt(x, y, math.pi / 2 - sg * q, b * .42, b * .17, hoehe, -.3 * sg)
        y += hh


def kartusche(f, x, y, b, h, hoehe=.05, inhalt='wappen'):
    """Rollwerkkartusche mit Wappen, Kopf oder leerem Spiegel"""
    for sg in (-1, 1):
        for q in (-1, 1):
            f.spirale(x + sg * b * .36, y + q * h * .34, b * .13, math.pi / 2 * (1 - sg), sg * q, b * .035, hoehe, 1.3, False)
        f.linie([(x + sg * b * .30, y - h * .42), (x + sg * b * .46, y - h * .18), (x + sg * b * .40, y), (x + sg * b * .46, y + h * .18), (x + sg * b * .30, y + h * .42)], b * .035, hoehe)
        f.blatt(x + sg * b * .10, y + h * .40, math.pi / 2 - sg * .5, h * .16, b * .14, hoehe, -.5 * sg)
        f.blatt(x + sg * b * .10, y - h * .40, -math.pi / 2 + sg * .5, h * .14, b * .14, hoehe, .5 * sg)
    f.ring(x, y, b * .27, b * .03, hoehe * 1.1, h / b * 1.1)
    if inhalt == 'wappen':
        for i in range(5):
            f.linie([(x - b * .18, y + h * (.18 - .085 * i)), (x + b * .18, y + h * (.18 - .085 * i))], h * .018, hoehe * .8)
        f.linie([(x - b * .18, y + h * .2), (x + b * .18, y - h * .16)], h * .028, hoehe * 1.2)
    elif inhalt:
        f.setze(inhalt, x, y - h * .22, h * .46, 0, hoehe * 1.6)
    f.setze('maske', x, y + h * .40, h * .17, 0, hoehe * 1.6)


def trophaee(f, x, b, y0, y1, hoehe=.05):
    """Waffengehänge: Schild, Helm, gekreuzte Stangen mit Fahnen, Schnur"""
    h = y1 - y0
    m = (y0 + y1) / 2
    f.linie([(x, y1), (x, y0 + h * .1)], b * .02, hoehe * .5)
    for sg in (-1, 1):
        for w in (.5, .8):
            f.linie([(x - sg * b * .30 * w, m - h * .30), (x + sg * b * .42 * w, m + h * .34)], b * .018, hoehe * .7)
            f.flaeche([(x + sg * b * .42 * w, m + h * .34), (x + sg * b * .48, m + h * .22 * w), (x + sg * b * .34, m + h * .10), (x + sg * b * .26 * w, m + h * .20)], hoehe * .8)
    f.scheibe(x, m, b * .26, hoehe, 1.25)
    f.ring(x, m, b * .20, b * .02, hoehe * 1.25, 1.25)
    f.setze('maske', x, m - h * .07, h * .14, 0, hoehe * 1.8)
    f.scheibe(x, m + h * .20, b * .15, hoehe * 1.2, 1.1)
    for q in (-.5, 0, .5):
        f.blatt(x, m + h * .24, math.pi / 2 + q, h * .16, b * .13, hoehe, q)


def panel_figuren(f, wer, b, h, tief=.07):
    """Bildfeld zwischen den Fenstern: Boden, Rahmen, eine bis drei Figuren"""
    rb = .055
    n = len(wer)
    for i, (nm, yaw, sp, gr) in enumerate(wer):
        x = b * (.5 if n == 1 else (.30, .70)[i] if n == 2 else (.24, .74, .49)[i])
        f.setze(nm, x, .17 + (.05 if n == 3 and i == 2 else 0), h * gr, yaw, tief, sp)
    f.linie([(rb, .13), (b - rb, .13)], .03, .03)
    for i in range(int(b / .12)):
        x = .08 + i * .12 + float(R.uniform(-.03, .03))
        f.blatt(x, .13, math.pi / 2 + float(R.uniform(-.5, .5)), .10, .05, .02, .3)
    f.linie([(rb, rb), (b - rb, rb), (b - rb, h - rb), (rb, h - rb), (rb, rb)], .022, .045)


# ---------- Höhenfeld -> Kratzputz, Relief
def _licht(f, wx=-.55, wy=.55, k=9.0):
    gy, gx = np.gradient(nd.gaussian_filter(f.a, .8) * f.px)
    n = np.stack([-gx * k / 9, gy * k / 9, np.full(gx.shape, .55)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array([wx, wy, .63])
    return (n @ (l / np.linalg.norm(l))), n


def kratzputz(f, grund=0.0, dicht=.020):
    """Weiß stehen gebliebene Tünche auf dunklem Grund, Schatten als Schraffur, Umrisse als geritzte Linien; grund 0 dunkel, 1 hell"""
    t, _ = _licht(f)
    m = f.a > .004
    h, b = f.a.shape
    Y, X = np.mgrid[0:h, 0:b].astype(np.float32) / f.px
    wob = nd.gaussian_filter(R.standard_normal((h, b)).astype(np.float32), 18) * 26
    s1 = .5 + .5 * np.sin((X * .82 + Y * .57 + wob * .004) / dicht * 6.2832)
    s2 = .5 + .5 * np.sin((X * .57 - Y * .82 + wob * .004) / dicht * 6.2832)
    fig = np.isfinite(f.t)
    t = np.where(fig, np.nan_to_num(f.t) * .55 + .33, t)
    ton = np.clip((t - .30) / .42, 0, 1)
    w = np.where(m, 1.0, grund)
    w = np.where(m & (s1 > ton * 1.35 + .10), .22, w)
    w = np.where(m & (ton < .22) & (s2 > .55), .12, w)
    # Umriss: Höhensprung
    sprung = nd.maximum_filter(f.a, 3) - nd.minimum_filter(f.a, 3)
    w = np.where(m & (sprung > .012), .06, w)
    # Faltentäler als durchgezogene dunkle Linien
    tt = nd.gaussian_filter(t, 1.2)
    tal = nd.gaussian_laplace(tt, 2.2)
    w = np.where(m & fig & (tal > .030), .10, w)
    return nd.gaussian_filter(w.astype(np.float32), .55)


def faerben(w, streu=1.0):
    h, b = w.shape
    k = nd.zoom(R.standard_normal((h // 64 + 2, b // 64 + 2)), 64, order=1)[:h, :b]
    fein = nd.gaussian_filter(R.standard_normal((h, b)), .7)
    im = DUNKEL + (HELL - DUNKEL) * w[..., None]
    return np.clip(im + (k * 4 + fein * 6)[..., None] * streu, 0, 255)


def quaderung(b, h, px):
    """Diamantquader: weißer Rand, vier Flächen verschieden dicht schraffiert"""
    bh, bb = h / 8, b / 14
    H, B = int(h * px), int(b * px)
    Y, X = np.mgrid[0:H, 0:B].astype(np.float32) / px
    Y = h - Y
    rei = np.floor(Y / bh)
    xx = X + (rei % 2) * bb * .5 + .03 * np.sin(rei * 12.9)
    u, v = (xx % bb), (Y % bh)
    e = np.minimum(np.minimum(u, bb - u), np.minimum(v, bh - v))
    w = np.full((H, B), .02, np.float32)
    w[e > .022] = 1.0                                   # weißer Rand
    inn = e > .058
    w[inn] = .10
    dl, dr, du, do = u, bb - u, v, bh - v
    seite = np.argmin(np.stack([dl, dr, do, du]), 0)
    s1 = .5 + .5 * np.sin((X * .9 + Y * .43 + .010 * np.sin(Y * 31)) / .016 * 6.2832)
    s2 = .5 + .5 * np.sin((X - Y * .2) / .014 * 6.2832)
    hell = np.choose(seite, [.86, .42, .97, .24])
    st = np.where(np.isin(seite, (0, 2)), s1, s2)
    f = inn & (e > .066)
    w[f] = np.where(st > hell, .10, 1.0)[f]
    first = f & (np.abs(v - bh / 2) < .007) & (u > bh / 2) & (u < bb - bh / 2)
    w[first] = 1.0
    kante = (np.abs(np.minimum(dl, dr) - np.minimum(du, do)) < .006) & f
    w[kante] = 1.0
    return nd.gaussian_filter(w, .5)


FIG = ['heil_a', 'heil_b', 'heil_c', 'heil_d', 'heil_e', 'heil_f', 'heil_g', 'heil_h', 'bacchus', 'ariadne', 'held', 'engel']


def gruppe(n, k):
    out = []
    for i in range(n):
        nm = FIG[(k * 5 + i * 3) % len(FIG)]
        out.append((nm, float(R.uniform(-.7, .7)), bool(R.integers(2)), (.80, .76, .70)[i] if n > 1 else .84))
    return out


def ins(bild, y, teil, x=0):
    bild[y:y + teil.shape[0], x:x + teil.shape[1]] = teil


def sgraffito():
    px = SG_PX
    bild = np.zeros((4096, 4096, 3), np.float32) + DUNKEL
    oben = lambda n: SG[n][0]
    ins(bild, oben('quader'), faerben(quaderung(SG_B, SG['quader'][1], px)))
    for nr, n in enumerate(('og1', 'og2')):
        h = SG[n][1]
        for i in range(8):
            f = Feld(2.0, h, px)
            panel_figuren(f, gruppe((2, 1, 3, 2, 1, 2, 3, 1)[(i + nr * 3) % 8], i + nr * 8), 2.0, h)
            ins(bild, oben(n), faerben(kratzputz(f)), i * 2 * px)
    f = Feld(SG_B, SG['kassetten'][1], px)
    h = SG['kassetten'][1]
    for i in range(20):
        a = i * SG_B / 20
        b = SG_B / 20
        f.linie([(a + .05, .10), (a + b - .05, .10), (a + b - .05, h - .10), (a + .05, h - .10), (a + .05, .10)], .018, .03)
        if i % 2:
            f.spirale(a + b / 2, h / 2, .20, .3 * i, 1 if i % 4 == 1 else -1, .02, .03, 1.2)
        else:
            f.setze(('maske', 'adler', 'vase', 'wappen')[(i // 2) % 4], a + b / 2, .16, h - .32, 0, .05)
    for y in (.025, h - .025):
        f.linie([(0, y), (SG_B, y)], .02, .03)
    ins(bild, oben('kassetten'), faerben(kratzputz(f)))
    f = Feld(SG_B, SG['triton'][1], px)
    h = SG['triton'][1]
    ranke(f, .10, h - .10, 12, .022, .04, 2)
    for y in (.03, h - .03):
        f.linie([(0, y), (SG_B, y)], .025, .03)
    ins(bild, oben('triton'), faerben(kratzputz(f)))
    f = Feld(SG_B, SG['ranke'][1], px)
    h = SG['ranke'][1]
    ranke(f, .07, h - .07, 20, .016, .03)
    for y in (.025, h - .025):
        f.linie([(0, y), (SG_B, y)], .02, .03)
    ins(bild, oben('ranke'), faerben(kratzputz(f)))
    # senkrechte Füllungen, Kartuschen, farbige Wappen
    h = SG['hoch'][1]
    for i in range(6):
        f = Feld(.7, h, px)
        kandelaber(f, .35, .56, .08, h - .08, kopf=i)
        f.linie([(.03, .03), (.67, .03), (.67, h - .03), (.03, h - .03), (.03, .03)], .015, .03)
        ins(bild, oben('hoch'), faerben(kratzputz(f)), int(i * .7 * px))
    x = 4.2
    for i in range(4):
        f = Feld(1.4, h, px)
        if i < 2:
            kartusche(f, .7, h * .5, 1.25, h * .62, .05, None)
        else:
            f.setze(('held', 'engel')[i - 2], .7, .3, h * .78, .3, .07)
        t = faerben(kratzputz(f))
        if i < 2:
            wappenfarbe(t, .7 * px, h * .5 * px, .30 * px, h * .19 * px, i)
        ins(bild, oben('hoch'), t, int(x * px))
        x += 1.4
    # glatte Flächen: heller und dunkler Putz, 1,5 m breit, dann Fensterornament der Treppentürme
    for i, g in enumerate((1.0, 0.0)):
        ins(bild, oben('hoch'), faerben(np.full((int(h * px), int(1.6 * px)), g, np.float32)), int((9.8 + 1.6 * i) * px))
    f = Feld(3.0, h, px)
    for sg in (-1, 1):
        f.spirale(1.5 + sg * .8, h * .62, .34, math.pi / 2, sg, .03, .04)
        f.spirale(1.5 + sg * .75, h * .24, .28, -math.pi / 2, -sg, .03, .04)
        f.linie([(1.5 + sg * .25, h * .82), (1.5 + sg * .9, h * .62)], .03, .04)
    f.setze('maske', 1.5, h * .62, h * .26, 0, .08)
    f.setze('putto_a', 1.5, h * .08, h * .42, 0, .08)
    ins(bild, oben('hoch'), faerben(kratzputz(f)), int(13.0 * px))
    return bild


def wappenfarbe(t, x, y, b, h, art):
    im = Image.fromarray(t.astype(np.uint8))
    d = ImageDraw.Draw(im)
    P = [(x - b, y - h), (x + b, y - h), (x + b, y + h * .35), (x + b * .55, y + h * .85), (x, y + h * 1.05), (x - b * .55, y + h * .85), (x - b, y + h * .35)]
    ma = Image.new('L', im.size, 0)
    ImageDraw.Draw(ma).polygon(P, fill=255)
    lage = Image.new('RGB', im.size, (30, 28, 28))
    e = ImageDraw.Draw(lage)
    if art == 0:
        for i in range(5):
            e.rectangle([x - b, y - h + (2 * i + 1) * h * .2, x + b, y - h + (2 * i + 2) * h * .2], fill=(206, 164, 58))
        for i in range(9):          # Rautenkranz
            q = i / 8
            cx, cy = x - b + 2 * b * q, y - h * .8 + h * 1.5 * q
            e.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(66, 118, 70))
        e.line([(x - b, y - h * .8), (x + b, y + h * .7)], fill=(66, 118, 70), width=16)
    else:
        e.rectangle([x - b, y, x + b, y + h * 1.1], fill=(222, 218, 208))
        for sg in (-1, 1):
            e.line([(x - sg * b * .8, y + h * .75), (x + sg * b * .8, y - h * .75)], fill=(172, 44, 40), width=15)
            e.line([(x - sg * b * .75, y + h * .38), (x - sg * b * .38, y + h * .66)], fill=(172, 44, 40), width=10)
    im.paste(lage, (0, 0), ma)
    d.line(P + [P[0]], fill=(232, 230, 222), width=7)
    t[:] = np.asarray(im)


def schrift():
    """Titel des Kurfürsten Moritz, umlaufend unter der Traufe des Großen Schlosshofs, dazu die Bauinschriften der Giebel"""
    b, h = int(40 * SCHRIFT_PXM), int(SCHRIFT_H * SCHRIFT_PXM)
    im = Image.new('L', (4096, 1024), 0)
    d = ImageDraw.Draw(im)
    for pfad in ('/System/Library/Fonts/Supplemental/Times New Roman.ttf', '/System/Library/Fonts/Times.ttc', 'DejaVuSerif.ttf'):
        try:
            ImageFont.truetype(pfad, 20)
            break
        except OSError:
            continue
    for i, (text, breit, gr) in enumerate(SCHRIFT):
        f = ImageFont.truetype(pfad, int(gr * SCHRIFT_PXM * 1.38))
        n = sum(1 for c in text)
        ws = [d.textlength(c, font=f) * (1 if c != ' ' else 1.6) for c in text]
        luft = (breit * SCHRIFT_PXM - sum(ws)) / max(1, n - 1)
        x = 2.0
        for c, w in zip(text, ws):
            d.text((x, (i + .5) * h), c, font=f, fill=255, anchor='lm')
            x += w + luft
        if i > 6:
            continue
        for y in (i * h + 2, (i + 1) * h - 5):
            d.rectangle([0, y, 4096, y + 3], fill=200)
    # Tafel über dem Jagdtor: zwölf Zeilen gemeißelter Text, aus der Ferne nur als Zeilenbild lesbar
    x0, y0, b0, h0 = TAFEL
    f = ImageFont.truetype(pfad, 19)
    worte = 'ALTER STAMM SETZT SICH FORT IN NEUEM TRIEB TREU BEWAHRT WAS DIE VÄTER SCHUFEN DEN ENKELN ZUM GEDENKEN'.split()
    k = 0
    for z in range(11):
        t = ''
        while d.textlength(t + ' ' + worte[k % len(worte)], font=f) < b0 - 50:
            t += ' ' + worte[k % len(worte)]
            k += 1
        d.text((x0 + b0 / 2, y0 + 16 + z * 22.5), t.strip(), font=f, fill=255, anchor='mm')
    w = np.asarray(im).astype(np.float32) / 255
    aus = faerben(w * .97, .7)

    def faerbe(z, s, grund, buch):
        q = w[z, s][..., None]
        rausch = nd.gaussian_filter(R.standard_normal(q.shape[:2]), 1.2)[..., None] * 9
        aus[z, s] = np.clip(np.array(grund) * (1 - q) + np.array(buch) * q + rausch * (1 - q), 0, 255)
    e = lambda i: slice(i * h, (i + 1) * h)
    faerbe(e(7), slice(0, 1000), (62, 57, 50), (222, 172, 62))
    faerbe(e(8), slice(0, 1000), (168, 154, 131), (74, 66, 55))
    faerbe(e(9), slice(0, 1000), (120, 108, 90), (226, 178, 70))
    faerbe(slice(y0, y0 + h0), slice(x0, x0 + b0), (176, 162, 138), (92, 80, 60))
    return aus


def relief():
    px = RE_PX
    n = int(RE_B * px)
    F = Feld(RE_B, RE_B, px)
    g = lambda nm: (RE_B - RE[nm][0] / px - RE[nm][1], RE[nm][1])

    def leg(nm, f, x=0.0):
        y = RE[nm][0]
        ins(F.a, y, f.a, int(x * px))
    # Fries mit Putten und Ranken
    f = Feld(RE_B, RE['putten'][1], px)
    h = RE['putten'][1]
    ranke(f, .06, h - .06, 8, .022, .05)
    for i in range(9):
        f.setze(('putto_a', 'putto_b')[i % 2], (i + .5) * RE_B / 8, .05, h * .84, (-.5, .3, .7)[i % 3], .11, i % 4 < 2)
    leg('putten', f)
    f = Feld(RE_B, RE['ranke'][1], px)
    ranke(f, .04, RE['ranke'][1] - .04, 12, .016, .045)
    leg('ranke', f)
    h = RE['bruest'][1]
    for i in range(5):
        f = Feld(1.6, h, px)
        if i in (0, 3):
            for sg in (-1, 1):
                f.spirale(.8 + sg * .46, h * .5, .30, math.pi / 2, sg, .028, .05)
                f.setze('greif', .8 + sg * .30, .10, h * .66, 1.2 * sg, .10, sg > 0)
            f.setze('maske', .8, h * .30, h * .42, 0, .12)
        elif i == 1:
            kartusche(f, .8, h * .5, 1.3, h * .92, .06, 'wappen')
        elif i == 2:
            for sg in (-1, 1):
                f.setze('putto_b', .8 + sg * .50, .06, h * .84, .4 * sg, .12, sg > 0)
            kartusche(f, .8, h * .5, .74, h * .8, .06, 'bueste')
        else:
            ranke(f, .08, h - .08, 2, .026, .055)
        f.linie([(.02, .02), (1.58, .02), (1.58, h - .02), (.02, h - .02), (.02, .02)], .018, .05)
        leg('bruest', f, i * 1.6)
    h = RE['kart'][1]
    for i, was in enumerate(('wappen', 'bueste', 'adler', 'wappen', 'maske')):
        f = Feld(1.6, h, px)
        kartusche(f, .8, h * .5, 1.4, h * .92, .09, was)
        leg('kart', f, i * 1.6)
    h = RE['hoch'][1]
    for i in range(6):
        f = Feld(.5, h, px)
        kandelaber(f, .25, .40, .06, h - .06, hoehe=.045, kopf=i)
        f.linie([(.02, .02), (.48, .02), (.48, h - .02), (.02, h - .02), (.02, .02)], .014, .04)
        leg('hoch', f, i * .5)
    for i in range(3):
        f = Feld(1.6, h, px)
        if i < 2:
            trophaee(f, .8, 1.3, .08, h - .08, .08)
        else:
            f.setze('held', .8, .10, h * .84, .3, .16)
        leg('hoch', f, 3.0 + i * 1.6)
    # Relief aus Höhe: R Vertiefung (0,5 = Grund), G und B Neigung
    a = nd.gaussian_filter(F.a, .7)
    korn = nd.gaussian_filter(R.standard_normal(a.shape).astype(np.float32), 1.2) * .0016
    gy, gx = np.gradient((a + korn) * px)
    nx, ny = -gx * .9, gy * .9
    l = np.sqrt(nx * nx + ny * ny + 1)
    tief = np.clip(.5 + (a - nd.gaussian_filter(a, 9)) * 14 + (a - nd.gaussian_filter(a, 28)) * 5, 0, 1)
    out = np.stack([tief * 255, (nx / l * .5 + .5) * 255, (ny / l * .5 + .5) * 255], -1)
    return out[:n, :n]


def tupfen(im, m, farbe):
    """Farbe mit weicher Maske 0..1 auftragen"""
    m = np.clip(m, 0, 1)[..., None]
    im[:] = im * (1 - m) + np.asarray(farbe, float) * m


def ausschnitt(im, cx, cy, r):
    """Bildausschnitt um einen Punkt und seine Koordinaten in Einheiten von r (y nach unten)"""
    H, B = im.shape[:2]
    x0, x1, y0, y1 = max(0, int(cx - r)), min(B, int(cx + r) + 1), max(0, int(cy - r)), min(H, int(cy + r) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    return im[y0:y1, x0:x1], X - cx, Y - cy


def kopf_malen(im, cx, cy, r, blick, haut, haar, bart, schmuck, dunst, ton):
    """Kopf mit Gesicht, Haar, wahlweise Bart und Krone oder Tuch; blick -1..1 = Drehung des Gesichts zur Seite"""
    a = ausschnitt(im, cx, cy, r * 1.9)
    if a is None:
        return
    q, X, Y = a
    X, Y = X / r, Y / r
    k = r * .8                                            # Kantenschärfe: rund ein Bildpunkt
    H = lambda f: f * (1 - dunst) + ton * dunst
    ell = lambda x, y, a_, b_: (1 - np.sqrt(((X - x) / a_) ** 2 + ((Y - y) / b_) ** 2)) * min(a_, b_) * k + .5
    licht = np.clip(.88 - .20 * X - .10 * Y, .60, 1.12)[..., None]
    # Hals, Hinterkopf, Gesicht
    tupfen(q, ell(-.05 * blick, 1.05, .40, .62), H(haut * .74))
    tupfen(q, ell(-.10 * blick, -.14, .90, 1.02), H(haar * .85))
    g = ell(.10 * blick, .08, .68, .90)
    m = np.clip(g, 0, 1)[..., None]
    q[:] = q * (1 - m) + H(haut * licht) * m
    f = .34 * blick
    innen = np.clip(g, 0, 1)
    tupfen(q, ell(f + .30, .18, .20, .16) * innen * .35, H(haut * [.98, .74, .66]))
    tupfen(q, ell(f - .30, .18, .20, .16) * innen * .35, H(haut * [.98, .74, .66]))
    for s in (-1, 1):
        tupfen(q, ell(f + s * .29, -.08, .19, .11) * innen * .75, H(haut * .56))
        tupfen(q, ell(f + s * .29, -.06, .10, .065) * innen, H(np.array([46, 32, 26.])))
    tupfen(q, ell(f * 1.25 + .06, .16, .075, .26) * innen * .55, H(haut * .66))
    tupfen(q, ell(f * 1.15, .50, .19, .060) * innen * .85, H(np.array([140, 66, 56.])))
    if bart:
        b = np.minimum(ell(f * .5, .70, .62, .62), (Y - .42 + .35 * np.abs(X - f)) * k + .5)
        tupfen(q, np.maximum(b, 0) * .95, H(haar * 1.12))
        tupfen(q, ell(f * 1.15, .53, .13, .05) * .8, H(np.array([128, 62, 52.])))
    # Haaransatz über der Stirn und an den Schläfen
    s = np.minimum(ell(-.10 * blick, -.14, .90, 1.02), (-.42 + .55 * (X - f) ** 2 - Y) * k + .5)
    tupfen(q, s, H(haar * np.clip(.9 - .3 * X, .7, 1.2).mean()))
    if schmuck == 1:                                      # Krone
        z = np.minimum((np.abs(Y + .92) < .16 + .20 * np.abs(np.sin(X * 5.2))).astype(float), (np.abs(X) < .78).astype(float))
        tupfen(q, z, H(np.array([214, 170, 78.])))
    elif schmuck == 2:                                    # Kopftuch oder Turban
        tupfen(q, np.minimum(ell(0, -.62, 1.02, .56), (-.36 - Y) * k + .5), H(np.array([214, 200, 172.]) * (1 - .10 * np.abs(np.sin(X * 6 + Y * 4)).mean())))


# ---------- Malerei der Loggia nach dem Foto vom April 2025
_fein = {}


def figur3(name, yaw, ho):
    """Figur der Bibliothek von vorn, ho Bildpunkte hoch: Licht -1..1 (-9 = leer), dazu Lage am Körper (quer, hoch, tief) für die Farben"""
    k = (name, round(yaw, 2), ho)
    if k in _fein:
        return _fein[k]
    if 'npz' not in _fein:
        _fein['npz'] = np.load(os.path.join(HIER, 'figuren.npz'))
    d = _fein['npz']
    V, N, F = d['V_' + name].astype(float), d['N_' + name].astype(float), d['F_' + name].reshape(-1, 3)
    if np.abs(N).max() > 2:
        N = N / 127.0
    hoch = np.ptp(V[:, 1])
    L = np.stack([V[:, 0] / hoch, (V[:, 1] - V[:, 1].min()) / hoch, V[:, 2] / hoch], 1)
    c, s = math.cos(yaw), math.sin(yaw)
    M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    V, N = V @ M.T, N @ M.T
    sk = ho / hoch
    x, y, z = (-V[:, 0] + V[:, 0].max()) * sk + 2, (V[:, 1].max() - V[:, 1]) * sk + 2, -V[:, 2]
    b, h = int(x.max()) + 4, int(y.max()) + 4
    n = N[F].mean(1)
    vorn = n[:, 2] < .1
    f = F[vorn]
    o = np.argsort(z[f].mean(1))
    aus = []
    for w, leer in [(n[vorn] @ np.array([.62, .50, -.60]), -9.0)] + [(L[f][..., i].mean(1), 0.0) for i in range(3)]:
        im = Image.new('F', (b, h), leer)
        q = ImageDraw.Draw(im)
        for i in o:
            q.polygon([(x[f[i, j]], y[f[i, j]]) for j in range(3)], fill=float(w[i]))
        aus.append(np.asarray(im))
    kopf = V[(L[:, 1] > .87) & (np.abs(L[:, 0]) < .12)]
    mitte = ((-kopf[:, 0].mean() + V[:, 0].max()) * sk + 2) if len(kopf) else b / 2
    _fein[k] = (*aus, mitte)
    return _fein[k]


ROT, OCKER, GRUEN, WEISS, BLAU, PFLAUME, BRAUN, GOLD = (np.array(f, float) for f in (
    (166, 62, 44), (206, 138, 58), (78, 108, 84), (226, 214, 190), (92, 112, 150), (134, 86, 98), (136, 100, 68), (208, 162, 84)))
HAUT = [np.array(f, float) for f in ((226, 176, 138), (206, 150, 112), (128, 86, 62))]
HAAR = [np.array(f, float) for f in ((78, 54, 38), (52, 38, 32), (168, 160, 148))]


def faerben(name, q, h, t, a, b, haut, haar):
    """Farbe je Bildpunkt nach der Lage am Körper"""
    c = np.empty(q.shape + (3,))
    if name == 'georg':
        reiter = (h > .47) & (np.abs(t) < .17)
        c[:] = np.where(reiter[..., None], b, a)
        c[reiter & (h > .86)] = haut
        c[(h > .955)] = GOLD
        c[(~reiter) & (h < .10)] = BRAUN * .6
        return c
    if name[:4] in ('krie', 'reck', 'held'):
        c[:] = a
        c[(h > .46) & (h < .82)] = b
        c[(h < .36) | (np.abs(q) > .19)] = haut
        c[(t > .10)] = a * .8
        c[(h > .82) & (np.abs(q) < .12)] = haut
        c[(h > .90) & (np.abs(q) < .12)] = GOLD * .9
        c[h < (.13 if name[:4] == 'reck' else .025)] = BRAUN * .6
        return c
    c[:] = a
    c[(q + (h - .5) * .5) > .06] = b                      # Mantel über einer Schulter
    if name[:4] == 'sitz':
        c[(h < .30) & ((t > .06) | (np.abs(q) > .16))] = BRAUN * .62            # der Block, auf dem die Gestalt sitzt
    c[(h > .845) & (np.abs(q) < .12)] = haut
    c[(h > .945) | ((h > .87) & (t > .03) & (np.abs(q) < .12))] = haar
    c[(np.abs(q) > .235) & (h > .55)] = haut
    c[h < .02] = BRAUN * .6
    return c


def malen(im, name, cx, fuss, ho, yaw, a, b, dunst=0.0, ton=None, dreh=0.0, haut=0, haar=0, gesicht=True, mono=None):
    """eine Figur in das Bild setzen: cx, fuss in Bildpunkten, ho Höhe. dunst mischt mit ton. mono = einfarbig gemalt (Goldgrund)"""
    li, q, h, t, mitte = figur3(name, yaw, int(ho))
    m = li > -5
    s = np.where(m, li, .35)
    # weiche Modellierung mit betonten Falten, tiefe Schatten wie in der Vorlage
    s = nd.gaussian_filter(s, .7) + 1.1 * (s - nd.gaussian_filter(s, 5))
    s = np.clip(.40 + .78 * s, .20, 1.22)[..., None]
    hf, hh = HAUT[haut % 3], HAAR[haar % 3]
    c = faerben(name, q, h, t, a, b, hf, hh) if mono is None else np.broadcast_to(mono, li.shape + (3,)).astype(float)
    c = nd.gaussian_filter(c, (.6, .6, 0))
    c = c * s + np.array([70, 44, 26.]) * np.clip(.75 - s, 0, 1) * .8
    c = np.where(s > 1.05, c + (s - 1.05) * 90, c)
    if mono is None:                                      # Erdtöne: die Farben der Vorlage sind gebrochen
        c = c * .74 + c.mean(-1, keepdims=True) * np.array([1.06, .99, .88]) * .26
    if ton is not None:
        c = c * (1 - dunst) + ton * dunst
    if gesicht and name[:4] in ('heil', 'sitz', 'nymp') and ho > 120 and mono is None:
        r = ho * (.052 if name[:4] != 'sitz' else .072)
        kopf_malen(c, mitte, 2 + ho * (.075 if name[:4] != 'sitz' else .11), r, math.sin(yaw) * .9, hf * .92, hh, haar % 3 != 1 and name != 'nymphe_a', (0, 0, 2, 1)[haar % 4], dunst, ton if ton is not None else hf)
        y0 = max(0, int(2 + ho * .0 - r))
        m = m | (np.hypot((np.arange(m.shape[1])[None] - mitte) / (r * .92), (np.arange(m.shape[0])[:, None] - 2 - ho * (.075 if name[:4] != 'sitz' else .11)) / (r * 1.1)) < 1)
    mf = nd.gaussian_filter(m.astype(float), .6)
    rand = np.clip((nd.gaussian_filter(m.astype(float), 1.8) - .5) * 2.4, 0, 1)[..., None]
    c = c * (.55 + .45 * rand)                            # dunkle Kontur hebt die Gestalten voneinander ab
    if dreh:
        c = nd.rotate(c, dreh, axes=(0, 1), order=1, reshape=True, mode='nearest')
        mf = np.clip(nd.rotate(mf, dreh, order=1, reshape=True), 0, 1)
        z = np.nonzero(mf > .5)
        fuss_z = z[0].max()
    else:
        fuss_z = mf.shape[0] - 3
    x0, y0 = int(cx - mf.shape[1] / 2), int(fuss - fuss_z)
    # Schlagschatten am Boden
    Y, X = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    if mono is None and dunst < .4:
        w = mf.shape[1] * .42
        tupfen(im, (1 - np.hypot((X - cx - w * .35) / (w * 1.2), (Y - fuss) / (ho * .045))) * .75, np.array([44, 32, 24.]))
    u0, v0 = max(0, x0), max(0, y0)
    u1, v1 = min(im.shape[1], x0 + mf.shape[1]), min(im.shape[0], y0 + mf.shape[0])
    if u1 > u0 and v1 > v0:
        mm = mf[v0 - y0:v1 - y0, u0 - x0:u1 - x0, None]
        im[v0:v1, u0:u1] = im[v0:v1, u0:u1] * (1 - mm) + c[v0 - y0:v1 - y0, u0 - x0:u1 - x0] * mm


def himmel(H, B, horizont=.45, dunkel=1.0, glanz=None):
    """Gewitterhimmel in Wolkenbänken, am Horizont lachsrot; davor Hügel und brauner Grund"""
    Y = 1 - np.arange(H)[:, None] / H
    q = np.clip((Y - horizont) / (1 - horizont), 0, 1)
    im = np.zeros((H, B, 3))
    for f, w in (((214, 154, 120), np.clip(1 - q * 3.2, 0, 1)), ((132, 134, 146), np.clip(1 - np.abs(q - .36) * 2.6, 0, 1)), ((70, 76, 92), np.clip((q - .38) * 2.4, 0, 1))):
        im += np.array(f, float) * w[..., None]
    im /= sum(w for w in (np.clip(1 - q * 3.2, 0, 1), np.clip(1 - np.abs(q - .36) * 2.6, 0, 1), np.clip((q - .38) * 2.4, 0, 1)))[..., None] + 1e-6
    n = nd.gaussian_filter(R.standard_normal((H, B * 2)), (5, 34))[:, :B] + .6 * nd.gaussian_filter(R.standard_normal((H, B * 2)), (2.2, 12))[:, :B] * .5
    n = n / n.std()
    im = np.broadcast_to(im, (H, B, 3)) * (1 + .16 * np.clip(n, -1.6, 1.6))[..., None] * dunkel
    kante = np.clip(n - np.roll(n, 3, 0), -1, 1)
    im = im + np.clip(kante, 0, 1)[..., None] * np.array([70, 44, 30.]) * np.clip(1.2 - q, 0, 1)[..., None]
    if glanz:
        X = np.arange(B)[None] / B
        g = np.exp(-(((X - glanz[0]) / .20) ** 2 + ((Y - glanz[1]) / .12) ** 2))[..., None]
        im = im * (1 - g) + np.array([242, 206, 128.]) * g
    k = nd.gaussian_filter1d(R.standard_normal(B * 2), 22)[:B]
    k2 = nd.gaussian_filter1d(R.standard_normal(B * 2), 9)[:B]
    tupfen(im, (horizont + .05 + .05 * k / np.abs(k).max() - Y) * H * .5, np.array([104, 112, 104.]))
    tupfen(im, (horizont - .03 + .03 * k2 / np.abs(k2).max() - Y) * H * .5, np.array([112, 104, 70.]))
    g = np.clip((horizont - .06 - Y) / (horizont - .06), 0, 1)
    boden = np.array([168, 134, 92.]) * (1 - g[..., None]) + np.array([92, 68, 46.]) * g[..., None]
    n = nd.gaussian_filter(R.standard_normal((H, B)), (1.5, 6))
    tupfen_b = np.clip((horizont - .08 - Y) * H * .3, 0, 1)[..., None]
    return im * (1 - tupfen_b) + boden * (1 + .10 * n / n.std())[..., None] * tupfen_b


def strich(im, P, breite, farbe):
    m = Image.new('L', (im.shape[1] * 2, im.shape[0] * 2), 0)
    ImageDraw.Draw(m).line([(x * 2, y * 2) for x, y in P], fill=255, width=max(1, int(breite * 2)))
    tupfen(im, np.asarray(m.resize((im.shape[1], im.shape[0]), Image.BILINEAR)) / 255.0, farbe)


def vieleck(im, P, farbe):
    m = Image.new('L', (im.shape[1] * 2, im.shape[0] * 2), 0)
    ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in P], fill=255)
    tupfen(im, np.asarray(m.resize((im.shape[1], im.shape[0]), Image.BILINEAR)) / 255.0, farbe)


def menge(im, x0, x1, fuss, ho, n, speere, krieger=.5):
    """dichte hintere Reihen, in den Dunst gemischt; darüber Lanzen"""
    ton = np.array([112, 104, 100.])
    farben = [ROT, OCKER, GRUEN, WEISS, BLAU, PFLAUME, BRAUN, GOLD]
    for i in range(speere):
        x = x0 + (x1 - x0) * R.uniform(.05, .95)
        strich(im, [(x, fuss - ho * .5), (x + R.uniform(-9, 9), fuss - ho * R.uniform(1.25, 1.55))], 1.6, np.array([74, 58, 46.]))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5 + R.uniform(-.3, .3)) / n
        nm = ['recke_l', 'recke_r', 'held'][int(R.integers(3))] if R.random() < krieger else ['heil_a', 'heil_b', 'heil_c', 'heil_d', 'heil_f'][int(R.integers(5))]
        malen(im, nm, x, fuss + R.uniform(-.05, .02) * ho, ho * R.uniform(.92, 1.06), R.uniform(-1.0, 1.0), farben[int(R.integers(8))], farben[int(R.integers(8))], .42, ton, haut=int(R.integers(2)), haar=int(R.integers(3)))


def szene(H, B, nr):
    """die sechs Bogenbilder: unten Bekehrung des Paulus in drei Teilen, darüber die Anbetung der Könige"""
    x = lambda q: (.13 + .74 * q) * B                     # Bild liegt nur in der Bogenöffnung
    y = lambda q: H * (1 - q)
    im = himmel(H, B, *((.44, .86, None), (.40, .72, (.50, .80)), (.42, .80, None), (.46, .80, None), (.42, 1.0, None), (.44, .95, None))[nr])
    M = lambda nm, q, f, h, w, a, b, **k: malen(im, nm, x(q), y(f), h * H, w, a, b, **k)
    if nr == 0:
        menge(im, x(.0), x(1), y(.30), .36 * H, 7, 6, .8)
        M('georg', .58, .14, .70, 1.05, OCKER * .9, ROT)
        M('krieger_l', .16, .09, .56, .5, ROT, OCKER)
        M('recke_r', .90, .08, .50, -.6, GRUEN, WEISS)
        M('sitz_l', .52, .05, .28, .9, BLAU, WEISS, dreh=52)
    elif nr == 1:
        for i in range(9):
            strich(im, [(x(.50), y(.80)), (x(.50 + .10 * (i - 4)), y(.42))], 1.8, np.array([226, 190, 118.]))
        menge(im, x(.0), x(1), y(.28), .32 * H, 7, 3, .7)
        M('georg', .86, .10, .52, -1.2, WEISS, PFLAUME, dreh=-18)
        M('recke_l', .12, .10, .50, .7, OCKER, BRAUN)
        M('heil_b', .36, .12, .44, .9, ROT, OCKER, haar=1)
        M('held', .52, .06, .50, .2, ROT, GOLD, dreh=74)
        M('sitz_r', .30, .05, .27, -.6, GRUEN, WEISS, haar=2)
    elif nr == 2:
        menge(im, x(.0), x(1), y(.30), .36 * H, 7, 8, .9)
        vieleck(im, [(x(.34), y(.93)), (x(.86), y(.80)), (x(.44), y(.66))], np.array([156, 92, 84.]))
        strich(im, [(x(.33), y(.95)), (x(.47), y(.30))], 2.4, np.array([70, 52, 40.]))
        M('georg', .62, .13, .74, -.95, WEISS, ROT)
        M('recke_l', .18, .07, .58, .4, BRAUN, OCKER)
        M('krieger_r', .92, .09, .48, -.4, GRUEN, GOLD)
        M('sitz_r', .52, .04, .26, .2, OCKER, BLAU, dreh=-58)
    elif nr == 3:
        # Stall: Balkenwerk und Bretterdach vor dem Himmel
        vieleck(im, [(x(-.02), y(1)), (x(.80), y(1)), (x(.62), y(.74)), (x(-.02), y(.70))], np.array([74, 54, 40.]))
        for q in (.04, .30, .60):
            strich(im, [(x(q), y(.92)), (x(q), y(.30))], 9, np.array([96, 70, 50.]))
        strich(im, [(x(.0), y(.70)), (x(.66), y(.76))], 8, np.array([112, 82, 58.]))
        strich(im, [(x(.30), y(.58)), (x(.60), y(.78))], 6, np.array([88, 64, 46.]))
        menge(im, x(.45), x(1), y(.30), .34 * H, 5, 2, .3)
        M('heil_c', .52, .16, .47, .5, OCKER, BRAUN, haar=0)
        M('sitz_l', .23, .07, .42, -.5, ROT, BLAU, haar=1)
        M('putto_a', .33, .19, .15, -.4, WEISS, WEISS, gesicht=False)
        M('heil_g', .92, .10, .50, .8, GRUEN, ROT, haar=2)
        M('sitz_r', .70, .05, .34, .9, WEISS, BLAU, haar=2)
    elif nr == 4:
        for q, h in ((.92, .74), (.80, .66)):              # Palmen
            strich(im, [(x(q), y(.40)), (x(q - .02), y(h))], 3, np.array([92, 74, 52.]))
            for a in np.linspace(-2.9, -.2, 9):
                strich(im, [(x(q - .02), y(h)), (x(q - .02) + 24 * math.cos(a), y(h) + 15 * math.sin(a)), (x(q - .02) + 38 * math.cos(a), y(h) + 10 * math.sin(a) + 9)], 3, np.array([88, 112, 74.]))
        menge(im, x(.55), x(1), y(.30), .30 * H, 5, 0, .2)
        menge(im, x(.0), x(.24), y(.32), .28 * H, 2, 0, .2)
        M('heil_a', .30, .10, .58, .35, OCKER, GRUEN, haar=2)
        M('heil_d', .62, .09, .60, -.4, WEISS, PFLAUME * 1.25, haut=2, haar=2)
        M('sitz_r', .88, .06, .30, .5, ROT, OCKER, haar=1)
    else:
        menge(im, x(.10), x(1), y(.34), .38 * H, 8, 9, .6)
        vieleck(im, [(x(.76), y(.90)), (x(1.0), y(.86)), (x(.98), y(.68)), (x(.78), y(.72))], np.array([206, 160, 72.]))
        strich(im, [(x(.75), y(.92)), (x(.78), y(.34))], 2.2, np.array([70, 52, 40.]))
        M('georg', .22, .14, .70, .55, WEISS * .97, BLAU)
        M('heil_f', .52, .12, .52, -.3, ROT, PFLAUME, haar=2)
        M('krieger_r', .83, .08, .60, .5, WEISS, WEISS)
        M('sitz_l', .60, .04, .27, .7, OCKER, GRUEN, haar=0)
    return im


def stuck(h, farbe, tiefe=1.0):
    """Relief aus einem Höhenbild: Licht von links oben"""
    g = nd.gaussian_filter(h, .8)
    s = (g - np.roll(np.roll(g, 2, 0), 2, 1)) * -tiefe
    ao = nd.gaussian_filter(h, 5) - g
    return np.asarray(farbe, float) * np.clip(1 + s * .55 - np.clip(ao, 0, 1) * .45, .45, 1.16)[..., None]


def bogenrahmen(im, H, B):
    """weißes Bogenfeld mit Pfeilern um das Bild, Kämpfer und Zwickel"""
    Y, X = np.mgrid[0:H, 0:B].astype(float)
    r, m = .37 * B, B / 2
    yk = H * .03 + r                                      # Bogenmitte von oben
    d = np.where(Y < yk, np.hypot(X - m, Y - yk), np.abs(X - m))
    h = np.zeros((H, B))
    for a, b, w in ((0, 5, .9), (5, 11, .55), (11, 15, .8), (15, 17, .4)):
        h[(d >= r + a) & (d < r + b)] = w
    h[(np.abs(Y - yk) < 7) & (np.abs(X - m) > r)] = 1.0
    for s in (-1, 1):                                      # Pfeilerspiegel
        q = (np.abs(X - m - s * (B / 2 - 14)) < 9) & (Y > yk + 18) & (Y < H - 26)
        h[q] = -.3
        h[np.hypot(X - m - s * (B / 2 - 22), Y - 24) < 13] = .8
        h[np.hypot(X - m - s * (B / 2 - 22), Y - 24) < 8] = .3
    h[Y > H - 15] = .8
    w = stuck(h, (216, 210, 196))
    m_ = np.clip((d - r) + .5, 0, 1)[..., None]
    m_ = np.maximum(m_, (Y > H - 15)[..., None])
    # Laibungsschatten oben und links im Bild
    im = im * (1 - .42 * np.exp(-np.clip(r - d, 0, None) / 9.0))[..., None]
    return im * (1 - m_) + w * m_


def seitenfeld(H, B, ri, links):
    """Seitenjoch: heller Stuck mit Rankenwerk und Rundbild über der Tür, daneben eine in Goldtönen gemalte Gestalt in ihrer Nische"""
    Y, X = np.mgrid[0:H, 0:B].astype(float)
    m, cy, r = B / 2, H * .245, H * .115
    h = np.zeros((H, B))
    d = np.hypot(X - m, Y - cy)
    h[(np.abs(X - m) > B * .285) & (np.abs(X - m) < B * .30)] = .9
    h[Y < 9] = .9
    h[(Y > 13) & (Y < 16)] = .6
    bild_ = Image.new('F', (B * 2, H * 2), 0.0)
    z = ImageDraw.Draw(bild_)
    for s in (-1, 1):                                      # Voluten zu beiden Seiten des Rundbilds und darunter
        for x0, y0, r0, dr, ri_ in ((.205, .13, 25, 1, 1), (.215, .36, 27, -1, 1), (.10, .455, 20, 1, -1), (.225, .50, 15, -1, -1)):
            t = np.linspace(0, 4.6 * math.pi / 2, 40)
            q = r0 * (1 - t / t[-1] * .82)
            P = [((m + s * (x0 * B + ri_ * a * math.cos(u))) * 2, (y0 * H + dr * a * math.sin(u)) * 2) for a, u in zip(q, t)]
            z.line(P, fill=.9, width=9, joint='curve')
            for k in range(0, 26, 5):
                a = 9 - k * .2
                z.ellipse([P[k][0] - a, P[k][1] - a, P[k][0] + a, P[k][1] + a], fill=1.0)
    h = np.maximum(h, np.asarray(bild_.resize((B, H), Image.BILINEAR)) * (d > r + 13) * (np.abs(X - m) < B * .28))
    h[(d > r) & (d < r + 5)] = .9
    h[(d > r + 8) & (d < r + 12)] = .6
    nx = m + (1 if links else -1) * B * .395              # Nische innen neben dem Bogenbild
    ob = H * .30
    dn = np.where(Y < ob, np.hypot(X - nx, Y - ob), np.abs(X - nx))
    rn = B * .082
    nische_ = (dn < rn) & (Y < H * .93)
    h[(dn >= rn) & (dn < rn + 5) & (Y < H * .95)] = .8
    h[(Y >= H * .93) & (Y < H * .955) & (np.abs(X - nx) < rn + 7)] = 1.0
    im = stuck(h, (206, 197, 178), 1.1)
    n = nd.gaussian_filter(R.standard_normal((H, B)), 14)
    im *= (1 + .025 * n / n.std())[..., None]
    im[d < r] = (np.array([128, 98, 84.]) * (1 + .10 * (X - m) / r)[..., None])[d < r]
    # Wappenzeichen im Rundbild
    hell = np.array([214, 200, 178.])
    if ri:                                                 # Lilie
        for P in ([(0, -.72), (.17, -.30), (.08, .12), (-.08, .12), (-.17, -.30)], [(-.10, .12), (-.52, -.22), (-.60, .08), (-.40, .20), (-.36, .02), (-.10, .20)], [(.10, .12), (.52, -.22), (.60, .08), (.40, .20), (.36, .02), (.10, .20)],
                  [(-.30, .14), (.30, .14), (.30, .26), (-.30, .26)], [(-.08, .26), (.08, .26), (.18, .66), (0, .54), (-.18, .66)]):
            vieleck(im, [(m + a * r, cy + b * r) for a, b in P], hell)
    else:                                                  # Reichsapfel oder Adler
        if links:
            tupfen(im, (r * .40 - np.hypot(X - m, Y - cy - r * .18)) + .5, hell)
            strich(im, [(m - r * .4, cy + r * .18), (m + r * .4, cy + r * .18)], 3, np.array([128, 98, 84.]))
            strich(im, [(m, cy - r * .22), (m, cy - r * .72)], 5, hell)
            strich(im, [(m - r * .2, cy - r * .5), (m + r * .2, cy - r * .5)], 5, hell)
        else:
            for s in (-1, 1):
                for k in range(5):
                    a = -.75 + k * .36
                    strich(im, [(m + s * r * .10, cy - r * .1), (m + s * r * .72 * math.cos(a), cy + r * .72 * math.sin(a))], 5, hell)
            strich(im, [(m, cy - r * .68), (m, cy + r * .66)], 9, hell)
    tief = np.clip(1 - .5 * np.exp(-np.clip(rn - dn, 0, None) / 6), 0, 1)
    im[nische_] = (np.array([176, 160, 134.]) * tief[..., None])[nische_]
    malen(im, ('heil_a', 'heil_e', 'heil_c', 'heil_g')[ri * 2 + (0 if links else 1)], nx, H * .932, H * .60, (.35 if links else -.35), OCKER, OCKER, mono=np.array([216, 134, 38.]))
    return im


def marmor(H, B):
    """graublauer Marmor der Säulen, Adern steigen schraubenförmig auf; oben und unten nahtlos (Umfang)"""
    def wolke(s):
        n = nd.gaussian_filter(R.standard_normal((H, B)), s, mode=('wrap', 'nearest'))
        return n / n.std()
    Y, X = np.mgrid[0:H, 0:B].astype(float)
    im = np.array([152, 166, 192.]) * (1 + .07 * wolke((16, 30)) + .04 * wolke((5, 9)))[..., None]
    v = wolke((18, 30)) * .055 + wolke((5, 8)) * .012
    for gang, breite, farbe, st in ((3, .055, (96, 106, 130), .60), (5, .022, (214, 220, 228), .75), (4, .012, (70, 78, 98), .70), (7, .007, (226, 214, 170), .55)):
        f = np.mod(Y / H * 1.0 + X / B * gang * .62 + v * (1 + gang * .15) + gang * .13, 1.0 / max(1, gang // 2)) * max(1, gang // 2)
        ader = np.clip(1 - np.abs(f - .5) / (breite * (1 + .6 * wolke((9, 14)).clip(-1, 1))), 0, 1)
        im = im * (1 - ader[..., None] * st) + np.array(farbe, float) * ader[..., None] * st
    return np.clip(im, 0, 255)


def goldnische(H, B, name, yaw):
    """schmales Feld neben dem durchlaufenden Bild: Nische mit einer in Goldtönen gemalten Gestalt"""
    Y, X = np.mgrid[0:H, 0:B].astype(float)
    r, m, ob = B * .34, B / 2, B * .44
    d = np.where(Y < ob, np.hypot(X - m, Y - ob), np.abs(X - m))
    h = np.zeros((H, B))
    h[(d >= r) & (d < r + 5) & (Y < H * .94)] = .8
    h[(Y >= H * .94) | (np.abs(X - m) > B / 2 - 4)] = .9
    im = stuck(h, (206, 197, 178), 1.1)
    f = (d < r) & (Y < H * .94)
    im[f] = (np.array([176, 160, 134.]) * np.clip(1 - .5 * np.exp(-np.clip(r - d, 0, None) / 6), 0, 1)[..., None])[f]
    malen(im, name, m, H * .945, H * .76, yaw, OCKER, OCKER, mono=np.array([216, 134, 38.]))
    return im


def hermenfeld(H, B):
    """Seitenjoch des obersten Umgangs: zwei weiße Hermen mit Fruchtgehänge über einem Rundbogen auf grauem Grund"""
    Y, X = np.mgrid[0:H, 0:B].astype(float)
    m = B / 2
    d = np.hypot(X - m, (Y - H * 1.02))
    h = np.zeros((H, B))
    r = B * .27
    for a, b, w in ((0, 6, .9), (6, 12, .5), (12, 17, .8)):
        h[(d >= r + a) & (d < r + b)] = w
    h[Y < 10] = .9
    im = stuck(h, (150, 152, 156))
    hell = stuck(h, (212, 210, 204))
    im = np.where(((d >= r) & (d < r + 17) | (Y < 10))[..., None], hell, im)
    im[d < r] = np.array([196, 188, 172.])
    g = np.linspace(0, 1, 60)
    for s in (0, 1):
        x0, x1 = (B * .16, m) if s == 0 else (m, B * .84)
        for q in g:
            x, y = x0 + (x1 - x0) * q, H * .14 + H * .24 * math.sin(math.pi * q)
            b = 5 + 5 * math.sin(math.pi * q)
            tupfen(im, (b - np.hypot(X - x, Y - y)) * .8 + .2, np.array([214, 212, 206.]) * R.uniform(.62, 1.08))
    for s, nm in ((-1, 'herme_a'), (1, 'herme_b')):
        malen(im, nm, m + s * B * .39, H * .99, H * .93, s * .3, WEISS, WEISS, mono=np.array([222, 220, 214.]))
    return im


def fresko():
    """Wandbilder der Loggia: je Geschoss drei Bogenbilder in der Mitte und bemalte Seitenfelder, im obersten Umgang ein durchlaufender Zug
    (Königin von Saba), daneben Nischen mit goldenen Gestalten und das Hermenfeld. Gesehen wird das vom Hof aus 10 bis 15 m"""
    px = FR_PX
    bild = np.zeros((1024, 2048, 3), np.float32) + 200
    for ri in (0, 1):
        y0, h, bb, _ = FR[ri]
        H, B = int(h * px), int(bb * px)
        for fe in range(5):
            im = seitenfeld(H, B, ri, fe == 0) if fe in (0, 4) else bogenrahmen(szene(H, B, ri * 3 + fe - 1), H, B)
            ins(bild, int(y0 * px), np.clip(im, 0, 255), int(fe * bb * px))
    y0, h, _, _ = FR[2]
    H, B = int(h * px), FR_OBEN['zug'][1]
    im = himmel(H, B, .40, .9)
    # links der Thron unter dunklem Vorhang, davor die Königin mit Gefolge, rechts die Reittiere
    vieleck(im, [(0, 0), (B * .24, 0), (B * .20, H * .55), (B * .22, H), (0, H)], np.array([92, 40, 38.]))
    for i in range(8):
        strich(im, [(B * .026 * i + 6, 0), (B * .024 * i + 2, H * .9)], 5, np.array([66, 28, 30.]))
    for x in (B * .245, B * .315):
        strich(im, [(x, H * .02), (x, H * .72)], 13, np.array([150, 130, 104.]))
        strich(im, [(x - 3, H * .02), (x - 3, H * .72)], 4, np.array([184, 164, 134.]))
    menge(im, B * .24, B, H * .80, H * .52, 20, 18, .6)
    F = [ROT, OCKER, GRUEN, WEISS, BLAU, PFLAUME, GOLD, BRAUN]
    malen(im, 'sitz_l', B * .13, H * .90, H * .66, -.4, BLAU, GOLD, haar=1)
    malen(im, 'heil_d', B * .045, H * .96, H * .74, -.7, GRUEN, PFLAUME, haar=2)
    malen(im, 'heil_g', B * .215, H * .97, H * .68, .6, OCKER, ROT, haar=0)
    malen(im, 'nymphe_a', B * .40, H * .96, H * .76, .8, GOLD, ROT, haar=0)
    for i, (nm, q, f, ho, w) in enumerate((('sitz_r', .315, .98, .42, .9), ('recke_l', .475, .95, .66, .5), ('krieger_r', .55, .96, .70, -.3), ('georg', .70, .94, .90, .95), ('sitz_l', .60, .985, .40, .8),
                                           ('heil_b', .79, .97, .64, .4), ('georg', .91, .93, .84, .8), ('heil_a', .975, .97, .66, .7), ('sitz_r', .845, .985, .38, .6))):
        malen(im, nm, B * q, H * f, H * ho, w, F[(i * 3) % 8] if nm != 'georg' else (OCKER * .85, WEISS)[i % 2], F[(i * 5 + 2) % 8], haar=i % 3)
    ins(bild, int(y0 * px), np.clip(im, 0, 255))
    for nm, fi, w in (('gold_l', 'heil_b', .3), ('gold_r', 'heil_h', -.3)):
        a, b = FR_OBEN[nm]
        ins(bild, int(y0 * px), np.clip(goldnische(H, b - a, fi, w), 0, 255), a)
    a, b = FR_OBEN['herme']
    ins(bild, int(y0 * px), np.clip(hermenfeld(H, b - a), 0, 255), a)
    a, y0, b, y1 = MARMOR_BILD
    ins(bild, y0, marmor(y1 - y0, b - a), a)
    # Pinselstrich leicht, sonst gehen die Gesichter verloren
    bild += nd.gaussian_filter(R.standard_normal(bild.shape[:2]), .8)[..., None] * 5
    return bild


def main():
    L = {'schloss_sgraffito': sgraffito, 'schloss_schrift': schrift, 'schloss_relief': relief, 'schloss_fresko': fresko}
    nur = [a for a in sys.argv[1:] if a in L] or list(L)
    for nm in nur:
        a = L[nm]()
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(ZIEL, nm + '.png'), optimize=True)
        print(nm, a.shape)


if __name__ == '__main__':
    main()
