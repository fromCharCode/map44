"""Eigene Bildtexturen der Wahrzeichen (Mosaik der Semperoper-Exedra, Sgraffitoband, Zifferblätter, Yenidze-Kuppel), gezeichnet mit Pillow.

  python3 tools/blender/landmarks/bilder.py      schreibt nach godot/assets/textures/landmarks/
Alles frei gezeichnet, keine fremden Vorlagen im Bild. Gezeichnet wird doppelt so groß und danach verkleinert.
"""
import math
import os
import random

import numpy as np
import scipy.ndimage as nd
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'godot', 'assets', 'textures', 'landmarks')
R = random.Random(1878)


def koernung(im, a=18, px=5):
    """Mosaiksteinchen: kleine Kacheln mit zufälliger Helligkeit"""
    w, h = im.size
    n = Image.new('L', (w // px, h // px))
    n.putdata([128 + R.randint(-a, a) for _ in range(n.size[0] * n.size[1])])
    n = n.resize((w, h), Image.NEAREST).convert('RGB')
    return ImageChops.add(im, n, 1, -128)


def figurine(d, x, y, s, haut, tuch, blick=1):
    """kleine Gewandfigur, sitzend, aus wenigen Farbflächen"""
    d.ellipse([x - .11 * s, y - .62 * s, x + .11 * s, y - .36 * s], fill=haut)
    d.pieslice([x - .14 * s, y - .67 * s, x + .14 * s, y - .38 * s], 180, 360, fill=(70, 45, 30))
    d.polygon([(x - .22 * s, y - .30 * s), (x + .22 * s, y - .30 * s), (x + .16 * s, y + .10 * s), (x - .16 * s, y + .10 * s)], fill=haut)
    d.line([(x + blick * .2 * s, y - .25 * s), (x + blick * .42 * s, y - .02 * s), (x + blick * .30 * s, y + .18 * s)], fill=haut, width=int(.09 * s))
    d.line([(x - blick * .2 * s, y - .25 * s), (x - blick * .40 * s, y - .38 * s)], fill=haut, width=int(.09 * s))
    d.polygon([(x - .22 * s, y + .02 * s), (x + .24 * s, y - .02 * s), (x + blick * .46 * s, y + .24 * s), (x + blick * .36 * s, y + .62 * s), (x - .26 * s, y + .60 * s)], fill=tuch)
    for i in range(5):
        a = x - .2 * s + i * .1 * s
        d.line([(a, y + .06 * s), (a + blick * .10 * s, y + .58 * s)], fill=tuple(int(c * .72) for c in tuch), width=max(1, int(.02 * s)))


def gewandfigur(d, P, f, haut, tuch, haar, zweit=None, fluegel=None):
    """bekleidete Figur aus Gelenkpunkten P (kopf, hals, schulter l/r, ellbogen l/r, hand l/r, huefte, knie l/r, fuss l/r) in Bildpunkten,
    f = Körperhöhe. Licht von links oben, Falten als dunkle und helle Striche."""
    hell = lambda c, k: tuple(int(max(0, min(255, v * k))) for v in c)
    q = lambda n: P[n]

    def glied(a, b, ra, rb, c):
        n = 14
        for k, fa in ((1.0, hell(c, .72)), (.72, c), (.30, hell(c, 1.14))):
            for i in range(n + 1):
                t = i / n
                x, y, r = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (ra + (rb - ra) * t) * f * k
                v = (1 - k) * (ra + (rb - ra) * t) * f * .5
                d.ellipse([x - r - v, y - r - v, x + r - v, y + r - v], fill=fa)

    if fluegel:
        for s in (-1, 1):
            m = ((q('sl')[0] + q('sr')[0]) / 2, (q('sl')[1] + q('sr')[1]) / 2)
            for i in range(6):
                w = math.radians(200 + 18 * i) if s < 0 else math.radians(-20 - 18 * i)
                e = (m[0] + math.cos(w) * f * (.42 - .03 * i), m[1] + math.sin(w) * f * (.42 - .03 * i))
                d.line([m, e], fill=hell(fluegel, .8 + .06 * i), width=max(2, int(.055 * f)))
    # Beine unter dem Gewand, Füße frei
    for n in ('l', 'r'):
        glied(q('k' + n), q('f' + n), .050, .030, haut)
        glied(q('f' + n), (q('f' + n)[0] + .05 * f, q('f' + n)[1] + .02 * f), .028, .020, haut)
    hu = q('huefte')
    saum = [(q('kl')[0] * .35 + q('fl')[0] * .65, q('kl')[1] * .35 + q('fl')[1] * .65), (q('kr')[0] * .35 + q('fr')[0] * .65, q('kr')[1] * .35 + q('fr')[1] * .65)]
    saum.sort()
    ro = [(hu[0] - .10 * f, hu[1] - .03 * f), (hu[0] + .10 * f, hu[1] - .03 * f), (max(q('kl')[0], q('kr')[0]) + .07 * f, (q('kl')[1] + q('kr')[1]) / 2), (saum[1][0] + .07 * f, saum[1][1]),
          (saum[0][0] - .07 * f, saum[0][1]), (min(q('kl')[0], q('kr')[0]) - .07 * f, (q('kl')[1] + q('kr')[1]) / 2)]
    d.polygon(ro, fill=tuch)
    for i in range(9):
        t = i / 8
        a = (ro[0][0] + (ro[1][0] - ro[0][0]) * t, ro[0][1])
        m = (ro[5][0] + (ro[2][0] - ro[5][0]) * t, ro[2][1])
        e = (ro[4][0] + (ro[3][0] - ro[4][0]) * t, ro[4][1] + (ro[3][1] - ro[4][1]) * t)
        d.line([a, m, e], fill=hell(tuch, .66 if i % 2 else 1.22), width=max(1, int(.014 * f)))
    # Oberkörper im gegürteten Gewand
    d.polygon([q('sl'), q('sr'), (hu[0] + .10 * f, hu[1]), (hu[0] - .10 * f, hu[1])], fill=zweit or tuch)
    for n in ('sl', 'sr'):
        x, y = q(n)
        d.ellipse([x - .06 * f, y - .055 * f, x + .06 * f, y + .075 * f], fill=zweit or tuch)
    for i in range(5):
        t = (i + .5) / 5
        a = (q('sl')[0] + (q('sr')[0] - q('sl')[0]) * t, q('sl')[1] + (q('sr')[1] - q('sl')[1]) * t)
        d.line([a, (hu[0] + (t - .5) * .16 * f, hu[1])], fill=hell(zweit or tuch, .70 if i % 2 else 1.18), width=max(1, int(.012 * f)))
    d.line([(hu[0] - .10 * f, hu[1] - .02 * f), (hu[0] + .10 * f, hu[1] - .02 * f)], fill=hell(tuch, .55), width=max(2, int(.022 * f)))
    for n in ('l', 'r'):
        glied(q('s' + n), q('e' + n), .042, .034, haut)
        glied(q('e' + n), q('h' + n), .034, .022, haut)
    glied(q('hals'), ((q('sl')[0] + q('sr')[0]) / 2, (q('sl')[1] + q('sr')[1]) / 2), .032, .040, haut)
    x, y = q('kopf')
    d.ellipse([x - .068 * f, y - .080 * f, x + .068 * f, y + .062 * f], fill=haar)
    d.ellipse([x - .046 * f, y - .052 * f, x + .046 * f, y + .072 * f], fill=haut)
    d.ellipse([x - .040 * f, y - .046 * f, x + .012 * f, y + .040 * f], fill=hell(haut, 1.12))
    for s in (-1, 1):
        d.ellipse([x + s * .018 * f - .007 * f, y + .004 * f, x + s * .018 * f + .007 * f, y + .014 * f], fill=hell(haut, .35))
    d.line([(x - .012 * f, y + .046 * f), (x + .012 * f, y + .046 * f)], fill=(150, 62, 52), width=max(1, int(.008 * f)))


def mosaik():
    """Kalotte der Exedra nach Fotos des heutigen Zustands: drei weinrote Rundbilder mit Figuren, dazwischen dunkelgrüne Rautenfelder mit geflügelten
    Genien, Goldmosaik mit Masken und Fruchtgirlanden, oben die dunkelgrüne Muschel mit Sternen. Alle Figuren tragen Gewänder.

    Die Winkel (Azimut ab der Mitte, Höhe) sind aus einer Aufnahme mit gelöster Kamera zurückgerechnet."""
    W, H = 2048, 1024
    AZ = (np.arange(W) + .5) / W * 180 - 90
    EL = 88 - (np.arange(H) + .5) / H * 93.6                # am Kämpfer liegt das Bild 5,6 Grad tiefer als im Modell
    az, el = np.meshgrid(AZ, EL)
    a_, e_ = np.radians(az), np.radians(el)
    N = np.stack([np.sin(a_) * np.cos(e_), np.sin(e_), np.cos(a_) * np.cos(e_)], -1)
    r2 = np.random.default_rng(5)
    gold, creme, rot, gruen = np.array([206, 152, 48.]), np.array([214, 200, 168.]), np.array([92, 26, 30.]), np.array([22, 58, 58.])

    def rahmen(t):
        """weißgoldener Rahmen: creme, Goldfaden, creme"""
        return np.where((np.abs(t - .5) < .16)[..., None], gold * .9, creme)
    # Goldgrund aus Steinchen
    im = np.ones((H, W, 3)) * gold
    im = im * (1 - .0 * az[..., None])

    def vieleck(P):
        """vorzeichenbehafteter Abstand zu einem konvexen Vieleck in Grad (innen positiv), Punkte (az, el) gegen den Uhrzeigersinn"""
        s = np.full(az.shape, 1e9)
        k = np.cos(np.radians(np.mean([p[1] for p in P])))
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            dx, dy = (x1 - x0) * k, y1 - y0
            L = math.hypot(dx, dy)
            s = np.minimum(s, (dx * (el - y0) - dy * (az - x0) * k) / L)
        return s

    def karte(c0, e0, r):
        """Koordinaten in der Tangentialebene um (Azimut, Höhe), Einheit r Grad; y nach unten"""
        a, e = math.radians(c0), math.radians(e0)
        n = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        x = np.array([math.cos(a), 0, -math.sin(a)])
        y = np.cross(n, x)
        w = np.degrees(np.arccos(np.clip(N @ n, -1, 1)))
        X, Y = N @ x, N @ y
        l = np.maximum(np.hypot(X, Y), 1e-9)
        return X / l * w / r, -Y / l * w / r, w / r

    def einsetzen(bild, u, v, maske_):
        """Vignette (RGBA, Einheitsquadrat -1..1) über die Koordinaten u, v einblenden"""
        A = np.asarray(bild, float)
        h, w = A.shape[:2]
        c = [(v + 1) / 2 * h - .5, (u + 1) / 2 * w - .5]
        t = np.stack([nd.map_coordinates(A[..., i], c, order=1, cval=0) for i in range(4)], -1)
        al = (t[..., 3:] / 255) * maske_[..., None]
        im[:] = im * (1 - al) + t[..., :3] * al

    # Muschel mit Strahlen und Sternen
    m = el > 67
    im[m] = gruen * 1.05
    im[m & (np.abs((az / 7.5) % 1 - .5) < .05)] = gruen * 1.7
    im[(el > 65.6) & (el <= 67)] = creme
    for i in range(24):
        c0, e0 = -86 + 7.5 * i, 70 + 5 * (i % 3)
        u, v, w = karte(c0, e0, 1.0)
        im[w < .55 + .45 * np.abs(np.cos(2.5 * np.arctan2(u, v)))] = (240, 206, 96)
    # Rauten: unten zwischen den Rundbildern, oben gespiegelt darüber
    PER = 60.6
    felder = []
    for i in range(-2, 2):
        c0 = (i + .5) * PER
        felder.append((c0, 11, [(c0 - 14.2, 11), (c0, -3.4), (c0 + 14.2, 11), (c0, 25.6)], 10.5))
        felder.append((c0, 47, [(c0 - 13.0, 46), (c0 - 1.5, 33.6), (c0 + 1.5, 33.6), (c0 + 13.0, 46), (c0, 60)], 10.5))
    for c0, e0, P, r in felder:
        s = vieleck(P)
        m = (s > -1.7) & (s <= 0)
        im[m] = rahmen(np.clip(-s / 1.7, 0, 1))[m]
        im[s > 0] = gruen
    for i in (-1, 0, 1):
        # kleines Dreieck in Rot und Blau unter dem Rundbild
        s = vieleck([(i * PER - 9.5, 6.4), (i * PER, -4.0), (i * PER + 9.5, 6.4)])
        im[(s > -1.0) & (s <= 0)] = creme
        im[s > 0] = (112, 30, 34)
        u, v, w = karte(i * PER, 2.6, 3.2)
        im[(s > 0) & (np.abs(np.sin(3 * np.arctan2(u, v))) > w * .9)] = (52, 92, 140)
    # Rundbilder
    for i in (-1, 0, 1):
        u, v, w = karte(i * PER, 27.2, 16.6)
        m = w < 1.20
        im[m] = rahmen(np.clip((w - 1) / .20, 0, 1))[m]
        m = w < 1.0
        im[m] = (rot * (1.10 - .30 * (w * w)[..., None]))[m]
        B = Image.new('RGBA', (900, 900), (92, 26, 30, 0))
        d = ImageDraw.Draw(B)
        haut, haar = (168, 104, 78), (70, 34, 24)
        if i == 0:
            # drei Grazien in Gewändern: die Mitte thront, die Seiten wenden sich ihr zu
            d.polygon([(180, 700), (720, 700), (760, 800), (140, 800)], fill=(120, 60, 46, 255))
            L = [(dict(kopf=(285, 250), hals=(292, 300), sl=(240, 335), sr=(345, 335), el=(215, 450), er=(420, 400), hl=(280, 530), hr=(470, 330), huefte=(295, 510), kl=(250, 640), kr=(345, 640), fl=(255, 780), fr=(330, 775)), (150, 112, 84), (124, 76, 66)),
                 (dict(kopf=(620, 250), hals=(612, 300), sl=(560, 335), sr=(665, 335), el=(490, 410), er=(700, 440), hl=(455, 350), hr=(740, 560), huefte=(612, 510), kl=(565, 640), kr=(665, 640), fl=(580, 775), fr=(660, 780)), (134, 92, 88), (156, 124, 90)),
                 (dict(kopf=(452, 190), hals=(452, 245), sl=(392, 285), sr=(512, 285), el=(335, 210), er=(560, 390), hl=(420, 130), hr=(520, 500), huefte=(452, 480), kl=(395, 610), kr=(515, 600), fl=(410, 790), fr=(500, 790)), (150, 168, 172), (178, 158, 128))]
        elif i < 0:
            # sitzende Sängerin mit Leier
            d.polygon([(330, 600), (640, 600), (660, 760), (310, 760)], fill=(110, 52, 40, 255))
            d.arc([210, 330, 330, 560], 60, 300, fill=(190, 140, 60, 255), width=16)
            d.line([(230, 370), (330, 370)], fill=(190, 140, 60, 255), width=12)
            L = [(dict(kopf=(500, 220), hals=(490, 275), sl=(430, 315), sr=(550, 320), el=(360, 430), er=(610, 440), hl=(290, 420), hr=(500, 540), huefte=(480, 550), kl=(350, 590), kr=(400, 640), fl=(330, 790), fr=(420, 800)), (138, 96, 84), (122, 72, 62))]
        else:
            # gelagerter Knabe mit Flöte im langen Hemd
            d.polygon([(250, 640), (720, 600), (740, 760), (230, 770)], fill=(110, 52, 40, 255))
            d.line([(250, 330), (420, 300)], fill=(200, 160, 90, 255), width=12)
            L = [(dict(kopf=(470, 250), hals=(480, 300), sl=(430, 340), sr=(545, 345), el=(350, 400), er=(470, 430), hl=(330, 320), hr=(385, 312), huefte=(520, 560), kl=(380, 610), kr=(440, 660), fl=(300, 760), fr=(390, 790)), (150, 108, 74), (128, 82, 60))]
        for P, t, z in L:
            gewandfigur(d, P, 640, haut, t, haar, z)
        B = B.filter(ImageFilter.GaussianBlur(1.5))
        einsetzen(B, u * .86, v * .86 - .02, (w < .97).astype(float))
    # Genien in den Rauten: kleine geflügelte Gestalten im Hemd
    for k, (c0, e0, P, r) in enumerate(felder):
        s = vieleck(P)
        u, v, w = karte(c0, e0 - (0 if e0 < 30 else 1.5), r)
        B = Image.new('RGBA', (600, 600), (22, 58, 58, 0))
        d = ImageDraw.Draw(B)
        paar = ((230, 300), (375, 285)) if e0 < 30 else ((300, 300),)
        for j, (x, y) in enumerate(paar):
            sg = 1 if (j + k) % 2 else -1
            gewandfigur(d, dict(kopf=(x + sg * 8, y - 118), hals=(x + sg * 4, y - 88), sl=(x - 42, y - 62), sr=(x + 42, y - 62), el=(x - 78, y - 100 + 20 * j), er=(x + 82, y - 30), hl=(x - 70, y - 160 + 60 * j), hr=(x + 96, y - 95),
                                huefte=(x, y + 40), kl=(x - 26 - 12 * sg, y + 105), kr=(x + 30 - 12 * sg, y + 95), fl=(x - 40 - 30 * sg, y + 178), fr=(x + 44 - 34 * sg, y + 160)), 330,
                        (214, 150, 108), ((186, 84, 62), (150, 170, 176), (196, 160, 96))[(j + k) % 3], (120, 70, 36), None, (214, 200, 176))
        einsetzen(B, u, v, (s > .3).astype(float))
    # Girlanden aus Blättern und Früchten folgen den Rundbildern, oben Masken mit hellblauen Bändern
    for i in (-1, 0, 1):
        for sg in (-1, 1):
            for t in np.linspace(0, 1, 46):
                w0 = math.radians(8 + 104 * t)
                R0 = 21.6 + 1.6 * math.sin(t * 9)
                e0 = 27.2 + R0 * math.cos(w0)
                c0 = i * PER + sg * R0 * math.sin(w0) / max(.35, math.cos(math.radians(27.2 + .5 * (e0 - 27.2))))
                c0 += r2.uniform(-.9, .9)
                u, v, w = karte(c0, e0 + r2.uniform(-.8, .8), r2.uniform(.9, 1.7))
                f = [(46, 74, 34), (74, 96, 40), (150, 60, 34), (176, 104, 40), (38, 56, 34), (196, 96, 92)][r2.integers(0, 6)]
                m = (w < .75 + .25 * np.sin(5 * np.arctan2(u, v))) & (el < 64.5)
                im[m] = np.array(f) * (1.1 - .35 * w[m][:, None])
        u, v, w = karte(i * PER, 57.5, 6.4)
        for sg in (-1, 1):
            m = (np.abs(v + .12 - .18 * np.sin(u * 4.0 * sg)) < .10) & (u * sg > .55) & (u * sg < 1.9)
            im[m] = (92, 148, 176)
        m = np.hypot(u / .82, (v + .06) / .95) < 1 + .10 * np.sin(9 * np.arctan2(u, v))
        im[m] = (72, 34, 26)
        m = np.hypot(u / .48, (v - .08) / .66) < 1
        im[m] = (np.array([176, 112, 78]) * (1.12 - .4 * np.abs(u[m] + .15))[:, None])
        for x, y, rx, ry, c in ((-.18, -.05, .09, .05, (40, 22, 18)), (.18, -.05, .09, .05, (40, 22, 18)), (0, .42, .17, .08, (96, 28, 24))):
            im[np.hypot((u - x) / rx, (v - y) / ry) < 1] = c
        # Helme mit Busch in den Goldzwickeln beiderseits des kleinen Dreiecks
        for sg in (-1, 1):
            u, v, w = karte(i * PER + sg * 15.0, .6, 4.0)
            im[np.hypot(u / .62, (v - .1) / .55) < 1] = (172, 160, 142)
            im[np.hypot((u + .2) / .8, (v + .55) / .32) < 1] = (128, 44, 36)
            im[(np.abs(v - .62) < .10) & (np.abs(u) < 1.0)] = (92, 70, 46)
    # Rand am Kämpfer
    m = el < -4.3
    im[m] = creme
    im[m & (np.abs((az / 2.6) % 1 - .5) < .28) & (np.abs(el + 5.0) < .38)] = (150, 60, 44)
    b = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    b = koernung(b.filter(ImageFilter.GaussianBlur(.9)), 13, 4)
    b.transpose(Image.FLIP_TOP_BOTTOM).resize((1024, 512), Image.LANCZOS).save(os.path.join(ZIEL, 'oper_mosaik.png'))


def sgraffito():
    """Rankenwerk hell auf dunklem Putz, kachelt waagerecht (eine Kachel = 2,7 x 1,75 m)"""
    W, H = 1024, 664
    im = Image.new('RGB', (W, H), (74, 66, 58))
    d = ImageDraw.Draw(im)
    hell = (186, 172, 142)
    for x0, sg in ((W * .16, 1), (W * .84, -1)):
        for k, (cy, r, dr) in enumerate(((H * .30, 105, 1), (H * .68, 105, -1))):
            pts = []
            for i in range(70):
                t = i / 69
                a = dr * sg * t * 4.4 * math.pi + math.pi / 2 * dr
                q = r * (1 - t * .92)
                pts.append((x0 + math.cos(a) * q, cy + math.sin(a) * q))
            d.line(pts, fill=hell, width=11, joint='curve')
            for i in range(4, 60, 7):
                x, y = pts[i]
                a = math.atan2(y - cy, x - x0)
                e = (x + math.cos(a) * 34, y + math.sin(a) * 34)
                d.polygon([(x - 10 * math.sin(a), y + 10 * math.cos(a)), e, (x + 10 * math.sin(a), y - 10 * math.cos(a))], fill=hell)
            d.ellipse([x0 - 24, cy - 24, x0 + 24, cy + 24], fill=hell)
    d.rectangle([0, 0, W, 20], fill=hell); d.rectangle([0, H - 20, W, H], fill=hell)
    d.rectangle([0, 32, W, 38], fill=hell); d.rectangle([0, H - 38, W, H - 32], fill=hell)
    for y in range(60, H - 60, 44):
        d.ellipse([W * .325 - 9, y - 9, W * .325 + 9, y + 9], fill=hell)
        d.ellipse([W * .675 - 9, y - 9, W * .675 + 9, y + 9], fill=hell)
    koernung(im.filter(ImageFilter.GaussianBlur(1.0)), 9, 3).resize((512, 332), Image.LANCZOS).save(os.path.join(ZIEL, 'oper_sgraffito.png'))


def uhr():
    """Zifferblatt des Hausmannsturms: roter Ziffernring mit goldenen römischen Zahlen, hellblaue Mitte mit Strahlenkranz"""
    N = 1024
    im = Image.new('RGB', (N, N), (122, 44, 34))
    d = ImageDraw.Draw(im)
    c = N / 2
    gold = (214, 168, 74)
    k = lambda r, f: d.ellipse([c - r, c - r, c + r, c + r], fill=f)
    k(500, gold); k(484, (122, 44, 34)); k(322, gold); k(306, (138, 172, 196))
    for i in range(60):
        a = math.radians(i * 6)
        r0, b = (446, 7) if i % 5 == 0 else (464, 3)
        d.line([(c + math.sin(a) * r0, c - math.cos(a) * r0), (c + math.sin(a) * 480, c - math.cos(a) * 480)], fill=gold, width=b)
    # Strahlen in der Mitte
    for i in range(24):
        a, b = math.radians(i * 15), math.radians(3.2)
        q = 280 if i % 2 == 0 else 200
        d.polygon([(c + math.sin(a - b) * 90, c - math.cos(a - b) * 90), (c + math.sin(a) * q, c - math.cos(a) * q), (c + math.sin(a + b) * 90, c - math.cos(a + b) * 90)], fill=(206, 178, 110))
    k(88, gold); k(70, (170, 120, 46))
    roem = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    for i, z in enumerate(roem):
        t = Image.new('RGBA', (240, 130), (0, 0, 0, 0))
        q = ImageDraw.Draw(t)
        br = {'I': 26, 'V': 52, 'X': 52}
        x = 120 - sum(br[e] for e in z) / 2
        for e in z:
            m = x + br[e] / 2
            if e == 'I':
                q.rectangle([m - 7, 14, m + 7, 116], fill=gold + (255,))
            elif e == 'V':
                q.line([(m - 20, 14), (m, 116)], fill=gold + (255,), width=15); q.line([(m + 20, 14), (m, 116)], fill=gold + (255,), width=8)
            else:
                q.line([(m - 20, 14), (m + 20, 116)], fill=gold + (255,), width=15); q.line([(m + 20, 14), (m - 20, 116)], fill=gold + (255,), width=8)
            q.rectangle([m - br[e] / 2 + 3, 8, m + br[e] / 2 - 3, 17], fill=gold + (255,)); q.rectangle([m - br[e] / 2 + 3, 113, m + br[e] / 2 - 3, 122], fill=gold + (255,))
            x += br[e]
        t = t.rotate(-30 * i, expand=True, resample=Image.BICUBIC)
        a = math.radians(30 * i)
        im.paste(t, (int(c + math.sin(a) * 386 - t.size[0] / 2), int(c - math.cos(a) * 386 - t.size[1] / 2)), t)
    im.filter(ImageFilter.GaussianBlur(.8)).resize((512, 512), Image.LANCZOS).save(os.path.join(ZIEL, 'turmuhr.png'))


def yenidze():
    """Glashaut der Yenidze-Kuppel, ein Fünftel des Umfangs (11 m), von unten: Schriftring, Rosettenband, Schuppen bis zur Spitze.
    Tags dunkles Glas in Blei, nachts leuchtet die Kuppel gelb. Dazu die Fliesen der Portale."""
    W, H = 2048, 3072                       # Höhe entspricht rund 20,5 m Glashaut
    qm = H / 20.5
    tag = Image.new('RGB', (W, H), (34, 27, 22))
    nacht = Image.new('RGB', (W, H), (0, 0, 0))
    a, b = ImageDraw.Draw(tag), ImageDraw.Draw(nacht)
    y_ = lambda m: H - m * qm               # Meter über der Unterkante -> Bildzeile
    # Schuppen: spitzbogige Scheiben, je Reihe versetzt; nach oben werden sie mit dem Umfang schmaler
    n, hr = 16, .62
    for r in range(27, -1, -1):             # von oben nach unten, damit die Spitzen über der nächsten Reihe liegen
        m = 4.3 + hr * r
        for i in range(-1, n + 1):
            x0 = (i + .5 * (r % 2)) * W / n
            x1 = x0 + W / n
            u, o = y_(m), y_(m + hr * 1.75)
            t = R.random()
            f = tuple(int(c * (.75 + .6 * t)) for c in (46, 36, 28))
            P = [(x0, u), (x0, (u * .55 + o * .45)), ((x0 * .8 + x1 * .2), (u * .2 + o * .8)), ((x0 + x1) / 2, o), ((x0 * .2 + x1 * .8), (u * .2 + o * .8)), (x1, (u * .55 + o * .45)), (x1, u)]
            a.polygon(P, fill=f)
            a.line(P + [P[0]], fill=(92, 80, 66), width=7)
            g = .72 + .28 * R.random()
            b.polygon(P, fill=tuple(int(c * g) for c in (255, 208, 84)))
            b.line(P + [P[0]], fill=(70, 78, 70), width=12)
            q = ((x0 + x1) / 2, u * .55 + o * .45)
            b.ellipse([q[0] - 14, q[1] - 20, q[0] + 14, q[1] + 20], fill=(150, 176, 150))
    # Rosettenband: Quadratscheiben, abwechselnd grün, gelb und mit roter Rosette
    for r in range(4):
        for i in range(32):
            x0, x1 = i * W / 32, (i + 1) * W / 32
            u, o = y_(2.45 + r * .50), y_(2.45 + (r + 1) * .50)
            k = (i + 2 * r) % 4
            t = .7 + .5 * R.random()
            f = [(92, 52, 24), (44, 38, 26), (70, 60, 30), (44, 38, 26)][k]
            a.rectangle([x0, o, x1, u], fill=tuple(int(c * t) for c in f), outline=(100, 86, 66), width=6)
            f = [(255, 196, 60), (120, 200, 70), (255, 214, 96), (120, 200, 70)][k]
            b.rectangle([x0, o, x1, u], fill=tuple(int(c * (.7 + .3 * R.random())) for c in f), outline=(40, 46, 30), width=8)
    for i in range(8):
        for r in range(2):
            x, y = (i + .5 * r + .25) * W / 8, y_(2.95 + r)
            a.ellipse([x - 44, y - 50, x + 44, y + 50], fill=(110, 46, 24), outline=(150, 110, 60), width=7)
            b.ellipse([x - 48, y - 54, x + 48, y + 54], fill=(214, 34, 22), outline=(60, 20, 10), width=8)
    # Schriftring: weiße Buchstaben mit dunkler Gravur auf Lamellen
    a.rectangle([0, y_(2.45), W, H], fill=(26, 21, 18))
    b.rectangle([0, y_(2.45), W, H], fill=(5, 4, 3))
    for i in range(64):
        a.line([(i * W / 64, y_(2.45)), (i * W / 64, H)], fill=(52, 44, 36), width=5)
    for m in (.12, 2.33):
        a.line([(0, y_(m)), (W, y_(m))], fill=(120, 104, 84), width=12)
        b.line([(0, y_(m)), (W, y_(m))], fill=(60, 46, 20), width=10)
    # Buchstaben selbst gezeichnet: schmale Grotesk aus Balken, das Y mit gebogenem Arm wie am Bau
    bh, bb, st = 1.72 * qm, 150, 40
    oben, unten = y_(.36) - bh, y_(.36)
    L = {'Y': [[(0, 0), (.45, .52), (1, 0)], [(.45, .52), (.45, .82), (.1, 1)]], 'E': [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.8, .5)]],
         'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]], 'I': [[(.5, 0), (.5, 1)]], 'D': [[(0, 0), (.6, 0), (1, .25), (1, .75), (.6, 1), (0, 1), (0, 0)]], 'Z': [[(0, 0), (1, 0), (0, 1), (1, 1)]]}
    x = (W - 7 * bb - 6 * 62 + 90) / 2 - 60
    for z in 'YENIDZE':
        br = bb * (.45 if z == 'I' else 1)
        for d, c1, c2 in ((a, (226, 220, 204), (70, 60, 50)), (b, (150, 140, 112), (10, 8, 6))):
            for zug in L[z]:
                P = [(x + p * br, oben + q * bh) for p, q in zug]
                d.line(P, fill=c1, width=st, joint='curve')
                for q in (P[0], P[-1]):
                    d.rectangle([q[0] - st / 2, q[1] - st / 2, q[0] + st / 2, q[1] + st / 2], fill=c1)
            for zug in L[z]:
                P = [(x + p * br, oben + q * bh) for p, q in zug]
                d.line(P, fill=c2, width=9, joint='curve')
        x += br + 62
    for d, c in ((a, (226, 220, 204)), (b, (150, 140, 112))):
        d.rectangle([W - 92, (oben + unten) / 2 - 34, W - 28, (oben + unten) / 2 + 34], fill=c)
    for im, nm in ((tag, 'yenidze_kuppel.png'), (nacht, 'yenidze_kuppel_nacht.png')):
        im.filter(ImageFilter.GaussianBlur(1.2)).resize((1024, 1536), Image.LANCZOS).save(os.path.join(ZIEL, nm))
    # Portalfliesen: weiße und rosa Sterne auf Grün, vier mal vier Fliesen je 30 cm
    N = 1024
    im = Image.new('RGB', (N, N), (58, 92, 74))
    d = ImageDraw.Draw(im)
    k = N / 4
    for i in range(4):
        for j in range(4):
            cx, cy = (i + .5) * k, (j + .5) * k
            stern = lambda r0, r1, z, f, w0=0: d.polygon([(cx + (r0 if q % 2 == 0 else r1) * math.cos(w0 + q * math.pi / z), cy + (r0 if q % 2 == 0 else r1) * math.sin(w0 + q * math.pi / z)) for q in range(2 * z)], fill=f)
            stern(k * .47, k * .34, 8, (206, 200, 182))
            stern(k * .38, k * .26, 8, (84, 118, 96), .39)
            stern(k * .30, k * .20, 8, (222, 216, 200))
            d.ellipse([cx - k * .15, cy - k * .15, cx + k * .15, cy + k * .15], fill=(196, 140, 122))
            d.ellipse([cx - k * .06, cy - k * .06, cx + k * .06, cy + k * .06], fill=(190, 150, 60))
            for u, v in ((i * k, j * k),):
                d.ellipse([u - k * .13, v - k * .13, u + k * .13, v + k * .13], fill=(186, 128, 110))
            d.rectangle([i * k, j * k, (i + 1) * k, (j + 1) * k], outline=(150, 150, 136), width=5)
    im.filter(ImageFilter.GaussianBlur(1.0)).resize((512, 512), Image.LANCZOS).save(os.path.join(ZIEL, 'yenidze_fliesen.png'))



def yenidze_portal():
    """Schmuckfelder der Portale an der Weißeritzstraße, gezeichnet nach Fotos: Reliefkachel, Glasfenster, Mosaikbänder, Zwickel und Leibungsbild.
    Die Lage der Felder steht auch in yenidze.py (BILD)"""
    rg = np.random.default_rng(1909)
    F = 3                                                   # dreifach gezeichnet, dann verkleinert
    at = np.zeros((1024, 1024, 3), np.float32) + (150, 140, 120)
    GOLD, GRUEN, BLAU, BRAUN, HELL, ROT = (206, 166, 78), (28, 104, 72), (32, 48, 128), (150, 88, 48), (226, 216, 190), (150, 42, 38)

    def leer(b, h, f):
        im = Image.new('RGB', (b * F, h * F), f)
        return im, ImageDraw.Draw(im)

    def steinchen(im, k=5, streu=.20, fuge=.62):
        """Mosaik: jede Fläche in kleine Steinchen mit eigener Helligkeit und dunkler Fuge zerlegen"""
        a = np.asarray(im, np.float32)
        H, B = a.shape[:2]
        y, x = np.mgrid[0:H, 0:B]
        n = rg.uniform(-1, 1, (H // k + 2, B // k + 2))
        vy = (np.sin(x / 17.0) * 1.6).astype(int) + y
        vx = (np.sin(y / 13.0) * 1.6).astype(int) + x
        q = 1 + streu * n[np.clip(vy // k, 0, n.shape[0] - 1), np.clip(vx // k, 0, n.shape[1] - 1)]
        q = np.where((vy % k == 0) | (vx % k == 0), q * fuge, q)
        return Image.fromarray(np.clip(a * q[..., None], 0, 255).astype(np.uint8))

    def setzen(im, x0, y0):
        q = np.asarray(im.resize((im.width // F, im.height // F), Image.LANCZOS), np.float32)
        h, b = q.shape[:2]
        for r in range(4, -1, -1):                          # Rand nach außen fortsetzen, sonst sickern Nachbarfelder in die Verkleinerungen
            oy, ox = np.clip(np.arange(-r, h + r), 0, h - 1), np.clip(np.arange(-r, b + r), 0, b - 1)
            ya, xa = np.clip(np.arange(-r, h + r) + y0, 0, 1023), np.clip(np.arange(-r, b + r) + x0, 0, 1023)
            at[np.ix_(ya, xa)] = q[np.ix_(oy, ox)]

    # ----- Reliefkachel: Rosette aus hellem Stein auf grüner Glasur, acht Strahlen laufen zum Rand
    N = 256
    im, d = leer(N, N, GRUEN)
    c, R = N * F / 2, N * F
    gr = np.asarray(im, np.float32) * (1 + .35 * nd.gaussian_filter(rg.standard_normal((N * F, N * F)), 14)[..., None] * 24).clip(.55, 1.6)
    im = Image.fromarray(gr.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ho = Image.new('L', im.size, 0)                         # Höhen für die Schattierung
    e = ImageDraw.Draw(ho)
    P = lambda r, t: (c + R * r * math.cos(t), c + R * r * math.sin(t))
    for i in range(16):
        t = math.pi * i / 8 + math.pi / 16
        r = .5 / max(abs(math.cos(t)), abs(math.sin(t)))
        for z, f in ((d, (196, 184, 160)), (e, 120)):
            z.line([P(.40, t), P(r, t)], fill=f, width=int(R * .016))
    for z, f in ((d, (190, 178, 154)), (e, 150)):
        z.rectangle([0, 0, R - 1, R - 1], outline=f, width=int(R * .018))
    for i in range(8):                                      # goldene Tupfen zwischen den Blättern
        d.polygon([P(.44, math.pi * i / 4), P(.475, math.pi * i / 4 + .07), P(.475, math.pi * i / 4 - .07)], fill=GOLD)
    A = [P(.435 if i % 2 else .40, math.pi * i / 8 + math.pi / 8) for i in range(16)]
    d.polygon(A, fill=(208, 197, 172)); e.polygon(A, fill=150)
    for i in range(8):
        t = math.pi * i / 4 + math.pi / 8
        for r0, br, f, hh in ((.31, .082, (218, 207, 184), 215), (.32, .044, (196, 183, 156), 165)):
            q = [(r0 + .105 * (br / .082) * math.cos(u), br * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 24)]
            W = [(c + R * (x * math.cos(t) - y * math.sin(t)), c + R * (x * math.sin(t) + y * math.cos(t))) for x, y in q]
            d.polygon(W, fill=f); e.polygon(W, fill=hh)
        d.polygon([P(.215, t + math.pi / 8 - .10), P(.27, t + math.pi / 8), P(.215, t + math.pi / 8 + .10), P(.18, t + math.pi / 8)], fill=GOLD)
    for w0, f, hh in ((0, (214, 203, 180), 225), (math.pi / 8, (200, 188, 162), 190)):
        W = [P(.19 if i % 2 else .10, math.pi * i / 8 + w0) for i in range(16)]
        d.polygon(W, fill=f); e.polygon(W, fill=hh)
    d.ellipse([c - R * .035, c - R * .035, c + R * .035, c + R * .035], fill=GOLD)
    z = nd.gaussian_filter(np.asarray(ho, np.float32) / 255, 2.4)
    gy, gx = np.gradient(z)
    li = np.clip(1 - (gx + gy * 1.3) * -9.0, .55, 1.30) * (1 - .22 * np.clip(nd.gaussian_filter(z, 12) - z, 0, 1) * 2.2)
    setzen(Image.fromarray((np.asarray(im, np.float32) * li[..., None]).clip(0, 255).astype(np.uint8)), 0, 0)

    # ----- Rundfenster: gelbes Achteck, grüne und blaue Felder, rote Rauten in weißem Sprossenwerk
    N = 480
    BERN = (176, 118, 34)
    im, d = leer(N, N, BERN)
    X = lambda p, k: (N * F / 2 * (1 + (p[0] * math.cos(k * math.pi / 2) - p[1] * math.sin(k * math.pi / 2))), N * F / 2 * (1 - (p[0] * math.sin(k * math.pi / 2) + p[1] * math.cos(k * math.pi / 2))))
    acht = [(-.28, .45), (.28, .45), (.45, .28), (.45, -.28), (.28, -.45), (-.28, -.45), (-.45, -.28), (-.45, .28)]
    felder = [(acht, (190, 132, 30), 1)]
    for sp in (1, -1):
        s = lambda L, sp=sp: [(sp * x, y) for x, y in L]
        felder += [(s([(0, .45), (.28, .45), (.28, .70), (.13, .86), (0, .73)]), (18, 66, 48), 4), (s([(.28, .45), (.45, .28), (.70, .28), (.70, .70), (.28, .70)]), (38, 62, 168), 4)]
    felder += [([(0, .73), (.13, .86), (0, .99), (-.13, .86)], (110, 26, 34), 4)]
    for L, f, k in felder:
        for q in range(k):
            d.polygon([X(p, q) for p in L], fill=f)
    a = np.asarray(im, np.float32) * (1 + .16 * nd.gaussian_filter(rg.standard_normal((N * F, N * F)), 3.0)[..., None] * 9).clip(.7, 1.35)
    im = Image.fromarray((a * .70).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    WEISS, b = (222, 216, 204), int(N * F * .014)
    for L, f, k in felder:
        for q in range(k):
            d.line([X(p, q) for p in L + L[:1]], fill=WEISS, width=b, joint='curve')
    d.line([X((0, .73), 0), X((0, -.73), 0)], fill=WEISS, width=b)
    d.line([X((.73, 0), 0), X((-.73, 0), 0)], fill=WEISS, width=b)
    for q in range(4):
        for sp in (1, -1):
            d.line([X((sp * .13, .86), q), X((sp * .22, 1.02), q)], fill=WEISS, width=b)
    d.ellipse([b, b, N * F - b, N * F - b], outline=WEISS, width=int(b * 1.6))
    setzen(im, 264, 0)

    # ----- Mosaikband: zwei verschlungene braune Ranken bilden Mandeln mit Palmette, dazwischen goldene Blüten auf Blau und Grün
    def band(lang, breit, n, ecken):
        im, d = leer(lang, breit, BLAU)
        H, L = breit * F, lang * F
        rand = H * 1.0 if ecken else 0
        p = (L - 2 * rand) / n
        amp = H * .30
        kurve = lambda x, s, a=1.0: H / 2 + s * a * amp * abs(math.sin(math.pi * (x - rand) / p)) ** .8 * (1 if (x - rand) % p < p else 1)
        xs = np.linspace(rand, L - rand, 60 * n)
        for s in (-1, 1):                                   # grüner Grund in den Zwickeln
            d.polygon([(x, H / 2 + s * H * .42) for x in xs] + [(x, kurve(x, s, 1.15)) for x in xs[::-1]], fill=(28, 62, 100))
        for i in range(n):
            m = rand + (i + .5) * p
            q = np.linspace(-.5, .5, 30) * p
            d.polygon([(m + u, kurve(m + u, -1, .86)) for u in q] + [(m + u, kurve(m + u, 1, .86)) for u in q[::-1]], fill=(26, 92, 70))
            for r, f in ((.21, HELL), (.13, GOLD)):         # Palmette
                d.polygon([(m - p * r * 1.05, H / 2), (m - p * r * .25, H / 2 - H * r * .75), (m + p * r * .55, H / 2 - H * r * .35), (m + p * r * 1.05, H / 2), (m + p * r * .55, H / 2 + H * r * .35), (m - p * r * .25, H / 2 + H * r * .75)], fill=f)
            d.ellipse([m - H * .05, H / 2 - H * .035, m + H * .05, H / 2 + H * .035], fill=ROT)
        for s in (-1, 1):
            d.line([(x, kurve(x, s)) for x in xs], fill=BRAUN, width=int(H * .070))
            d.line([(x, kurve(x, s, .80)) for x in xs], fill=GOLD, width=int(H * .018))
        for i in range(n + 1):
            x = rand + i * p
            d.polygon([(x - H * .20, H / 2), (x, H / 2 - H * .10), (x + H * .20, H / 2), (x, H / 2 + H * .10)], fill=GOLD)
            d.ellipse([x - H * .05, H / 2 - H * .04, x + H * .05, H / 2 + H * .04], fill=ROT)
            for s in (-1, 1):
                for o in (-.16, .16):
                    r = H * .072
                    u, v = x + o * p, H / 2 + s * H * .33
                    if r < u < L - r:
                        for t in range(5):
                            d.ellipse([u + r * .7 * math.cos(t * 1.257) - r * .5, v + r * .7 * math.sin(t * 1.257) - r * .5, u + r * .7 * math.cos(t * 1.257) + r * .5, v + r * .7 * math.sin(t * 1.257) + r * .5], fill=GOLD)
        if ecken:
            for x in (H / 2, L - H / 2):
                for r, f in ((.38, BRAUN), (.31, (26, 92, 70)), (.20, GOLD), (.09, ROT)):
                    d.polygon([(x - H * r, H / 2), (x, H / 2 - H * r), (x + H * r, H / 2), (x, H / 2 + H * r)], fill=f)
        d.rectangle([0, 0, L - 1, H - 1], outline=GOLD, width=int(H * .030))
        return steinchen(im)
    setzen(band(712, 96, 4, False).transpose(Image.ROTATE_90), 896, 0)
    setzen(band(730, 100, 3, True), 0, 532)

    # ----- Zwickel: goldene Ranke auf Grün, der Bogen schneidet das Feld im Modell
    im, d = leer(256, 256, (26, 84, 66))
    q = 256 * F / 1.1                                       # Bildpunkte je Meter
    d.rectangle([0, 0, 256 * F, q * .035], fill=GOLD)
    d.rectangle([0, 0, q * .035, 256 * F], fill=GOLD)
    bo = lambda r: [(q * (1.66 - r * math.cos(t)), q * (1.63 - r * math.sin(t))) for t in np.linspace(0, math.pi / 2, 60)]
    d.line(bo(1.785), fill=GOLD, width=int(q * .035))
    d.line(bo(1.87), fill=BRAUN, width=int(q * .05))
    for r, f in ((.21, BRAUN), (.165, (30, 60, 110)), (.11, GOLD), (.05, HELL)):
        d.polygon([(q * (.27 + r * 1.25 * math.cos(t + .78) * (1 if k % 2 else .62)), q * (.27 + r * 1.25 * math.sin(t + .78) * (1 if k % 2 else .62))) for k, t in enumerate(np.linspace(0, 2 * math.pi, 9)[:-1])], fill=f)
    for u, v in ((.55, .10), (.78, .08), (.10, .55), (.08, .78), (.42, .16), (.16, .42)):
        d.ellipse([q * (u - .035), q * (v - .035), q * (u + .035), q * (v + .035)], fill=GOLD)
    setzen(steinchen(im), 0, 264)

    # ----- Leibung: dunkelblaues Teppichbild mit grüner Mandel
    im, d = leer(136, 520, (26, 34, 96))
    B, H = 136 * F, 520 * F
    d.rectangle([0, 0, B - 1, H - 1], outline=GOLD, width=int(B * .035))
    d.rectangle([B * .07, B * .07, B * .93, H - B * .07], outline=(60, 110, 60), width=int(B * .05))
    for a, h, f in ((.36, .26, (120, 120, 50)), (.31, .235, (30, 92, 62)), (.20, .15, (24, 70, 80)), (.10, .06, ROT)):
        d.polygon([(B * (.5 + a * math.sin(t) * abs(math.sin(t)) ** .3), H * (.5 - h * math.cos(t))) for t in np.linspace(0, 2 * math.pi, 60)], fill=f)
    for y in (.11, .19, .81, .89):
        for r, f in ((.17, (110, 100, 45)), (.10, (30, 92, 62))):
            d.polygon([(B * .5, H * y - B * r * 1.5), (B * (.5 + r), H * y), (B * .5, H * y + B * r * 1.5), (B * (.5 - r), H * y)], fill=f)
    for y in np.linspace(.08, .92, 13):
        for x in (.18, .82):
            d.ellipse([B * (x - .035), H * y - B * .035, B * (x + .035), H * y + B * .035], fill=GOLD)
    setzen(steinchen(im), 752, 0)
    Image.fromarray(at.clip(0, 255).astype(np.uint8)).save(os.path.join(ZIEL, 'yenidze_portal.png'), optimize=True)


if __name__ == '__main__':
    os.makedirs(ZIEL, exist_ok=True)
    mosaik()
    sgraffito()
    uhr()
    yenidze()
    yenidze_portal()
