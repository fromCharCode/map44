"""Zeichnet die Chinoiserien der Pillnitzer Palais und das Muster der Eisengeländer, beides eigene Entwürfe im Stil des 18. Jahrhunderts.

  python malerei.py <zielordner>

chinoiserie.png (4096 x 2048): R = Figur, G = helle Binnenzeichnung, B = Boden und Wolken. Die Farben setzt der Werkstoff im Spiel, deshalb
reicht ein Bogen für Dunkelrot, Ocker und die hellen Wandfelder. gitter.png (1024 x 512): R = Vergoldung, G und B = Richtung der
Oberfläche quer und hoch, A = Eisen. Die Felder in FELD lesen auch die Modelle.
"""
import math
import os
import sys

BREITE, HOEHE = 4096, 2048
FRIES_M = 16.0                          # Länge eines Friesstreifens in Metern, danach wiederholt er sich
GITTER_M = 2.2                          # Breite des Gittermusters in Metern
# name: (x, y, Breite, Höhe) in Bildpunkten, Ursprung oben links
FELD = {'fries_a': (0, 4, 4096, 332), 'fries_b': (0, 344, 4096, 332)}
for _i in range(4):
    FELD['himmel_%d' % _i] = (4 + 552 * _i, 684, 544, 1360)                  # hohe Felder zwischen den Türen, 1,4 x 3,5 m
for _i in range(6):
    FELD['szene_%d' % _i] = (2212 + 628 * (_i % 3), 684 + 684 * (_i // 3), 620, 676)     # Felder im Obergeschoss, 1,4 x 1,5 m


def uv(name):
    """Feld als (u links, v oben, u rechts, v unten)"""
    x, y, b, h = FELD[name]
    return x / BREITE, y / HOEHE, (x + b) / BREITE, (y + h) / HOEHE


class Stift:
    """Zeichnet in Figurenmaßen: Ursprung am Fußpunkt, y nach oben, Höhe 1 = Größe der Figur"""

    def __init__(self, blatt, x, y, gr, dreh=1):
        self.b, self.x, self.y, self.gr, self.dreh = blatt, x, y, gr, dreh

    def p(self, q):
        return [(self.x + a * self.gr * self.dreh, self.y - b * self.gr) for a, b in q]

    def form(self, q, ebene=0, ton=255, rund=True):
        self.b.vieleck(self.p(glatt(q, True) if rund else q), ebene, ton)

    def zug(self, q, w0, w1=None, ebene=0, ton=255, rund=True):
        P = self.p(glatt(q) if rund and len(q) > 2 else q)
        w1 = w0 if w1 is None else w1
        n = len(P)
        L, R = [], []
        for i, (a, b) in enumerate(P):
            c, d = P[max(0, i - 1)], P[min(n - 1, i + 1)]
            tx, ty = d[0] - c[0], d[1] - c[1]
            l = math.hypot(tx, ty) or 1
            w = (w0 + (w1 - w0) * i / (n - 1)) * self.gr / 2
            L.append((a - ty / l * w, b + tx / l * w))
            R.append((a + ty / l * w, b - tx / l * w))
        self.b.vieleck(L + R[::-1], ebene, ton)

    def oval(self, a, b, ra, rb, ebene=0, ton=255):
        self.form([(a + ra * math.cos(t * math.pi / 9), b + rb * math.sin(t * math.pi / 9)) for t in range(18)], ebene, ton, False)


def glatt(q, zu=False, n=5):
    """Kurve durch die Punkte (Catmull und Rom)"""
    k = len(q)
    P = (lambda i: q[i % k]) if zu else (lambda i: q[min(k - 1, max(0, i))])
    out = []
    for i in range(k if zu else k - 1):
        a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2)
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out if zu else out + [q[-1]]


# ---------------------------------------------------------------- Motive
def mensch(s, r, hut='kegel', haelt=None, zopf=False):
    """Gestalt im langen Gewand"""
    b = r.uniform(.9, 1.1)
    s.form([(-.17 * b, 0), (-.15 * b, .22), (-.10 * b, .45), (-.10, .66), (-.055, .775), (.05, .78), (.095, .68), (.085, .46), (.13 * b, .22), (.20 * b, .0), (.02, -.012)])
    s.oval(.012, .845, .045, .058)
    if hut == 'kegel':
        s.form([(-.13, .875), (-.02, .985), (.012, 1.02), (.045, .985), (.155, .875), (.01, .892)], rund=False)
    elif hut == 'kappe':
        s.form([(-.05, .875), (-.04, .94), (.012, .965), (.065, .94), (.075, .875)])
        s.zug([(.012, .96), (.012, 1.01)], .02)
    else:
        s.oval(.0, .915, .04, .035)
        s.oval(-.04, .93, .025, .025)
    if zopf:
        s.zug([(-.03, .84), (-.09, .74), (-.10, .58)], .022, .010)
    h = .62 + r.uniform(-.05, .12)
    s.zug([(.03, .71), (.15, .60), (.25, h)], .085, .045)
    s.zug([(-.04, .70), (-.13, .56), (-.05, .47)], .085, .05)
    if haelt == 'schirm':
        s.zug([(.25, h - .22), (.235, 1.17)], .016)
        s.form([(-.03, 1.10), (.05, 1.19), (.235, 1.27), (.42, 1.19), (.50, 1.10), (.36, 1.125), (.235, 1.10), (.11, 1.125)], rund=False)
        for a in (.05, .15, .32, .42):
            s.zug([(.235, 1.255), (a, 1.125)], .008, ebene=1)
    elif haelt == 'stab':
        s.zug([(.27, .0), (.25, 1.12)], .018)
        s.oval(.25, 1.13, .035, .035)
    elif haelt == 'faecher':
        s.form([(.24, h), (.30, h + .14), (.38, h + .13), (.43, h + .07), (.42, h - .01)], rund=False)
        for a in ((.31, h + .13), (.37, h + .11), (.42, h + .05)):
            s.zug([(.25, h + .01), a], .007, ebene=1)
    elif haelt == 'fahne':
        s.zug([(.25, h - .30), (.25, 1.30)], .014)
        s.form([(.25, 1.28), (.40, 1.31), (.52, 1.22), (.44, 1.14), (.25, 1.10)])
    elif haelt == 'vogel':
        kranich(Stift(s.b, s.x + s.gr * .30 * s.dreh, s.y - s.gr * h, s.gr * .32, s.dreh), r, False)
    # Falten, Gürtel, Saum
    s.zug([(-.10, .52), (.085, .53)], .016, ebene=1)
    for a, c in ((-.05, -.10), (.02, .03), (.06, .12)):
        s.zug([(a, .50), (a * .8 + c * .2, .30), (c, .03)], .012, .006, ebene=1)
    s.zug([(-.155 * b, .035), (.0, .02), (.18 * b, .035)], .012, ebene=1)
    s.zug([(-.02, .76), (.03, .66), (.0, .55)], .010, ebene=1)


def palme(s, r):
    k = r.uniform(-.12, .12)
    s.zug([(0, 0), (k * .5, .35), (k, .74)], .070, .035)
    for i in range(6):
        y = .06 + .11 * i
        s.zug([(k * y * 1.2 - .03, y), (k * y * 1.2 + .03, y + .012)], .010, ebene=1)
    for i in range(9):
        a = math.radians(-28 + 236 * i / 8 + r.uniform(-7, 7))
        l = r.uniform(.30, .40)
        x, y = l * math.cos(a), l * math.sin(a)
        m = (k + x * .55, .76 + y * .60 + .07)
        e = (k + x, .76 + y * .72 - .06)
        s.zug([(k, .75), m, e], .062, .008)
        s.zug([(k, .755), m, e], .010, .004, ebene=1)
    for i in range(3):
        s.oval(k - .05 + .05 * i, .72, .026, .030)


def staude(s, r, n=7):
    """Agave oder Schilfbüschel"""
    for i in range(n):
        a = math.radians(24 + 132 * i / (n - 1) + r.uniform(-6, 6))
        l = r.uniform(.7, 1.0)
        x, y = l * math.cos(a) * .7, l * math.sin(a)
        s.zug([(x * .08, 0), (x * .42, y * .62), (x, y * r.uniform(.72, 1.0))], .10, .010)
        s.zug([(x * .10, .05), (x * .42, y * .62), (x * .9, y * .78)], .012, .004, ebene=1)


def bluete(s, r):
    for i in range(r.choice((2, 3))):
        k = r.uniform(-.34, .34)
        h = r.uniform(.62, 1.0)
        s.zug([(0, 0), (k * .3, h * .5), (k, h)], .030, .015)
        for j in range(4):
            t = .22 + .19 * j
            q = -1 if j % 2 else 1
            x, y = k * t * t, h * t
            s.form([(x, y), (x + q * .09, y + .075), (x + q * .19, y + .07), (x + q * .12, y - .005)])
        for j in range(6):
            a = j * math.pi / 3
            s.oval(k + .062 * math.cos(a), h + .062 * math.sin(a), .046, .046)
        s.oval(k, h, .030, .030, 1)


def baum(s, r):
    """gewundener Baum mit Laubballen"""
    s.zug([(0, 0), (.06, .22), (-.05, .42), (.05, .66)], .085, .035)
    s.zug([(-.02, .38), (-.16, .52), (-.25, .56)], .040, .018)
    s.zug([(.02, .54), (.17, .62), (.24, .70)], .035, .015)
    for a, b, q in ((-.27, .60, .13), (.05, .78, .17), (.26, .74, .12), (-.10, .70, .11), (.14, .90, .10)):
        for j in range(8):
            t = j * math.pi / 4 + q
            s.oval(a + q * .66 * math.cos(t), b + q * .42 * math.sin(t), q * .46, q * .34)
        s.zug([(a - q * .7, b), (a, b + q * .28), (a + q * .7, b)], .010, ebene=1)
        s.zug([(a - q * .5, b - q * .3), (a, b - q * .06), (a + q * .5, b - q * .3)], .008, ebene=1)


def pagode(s, r):
    y, b = 0, .30
    s.form([(-.40, 0), (-.40, .035), (.40, .035), (.40, 0)], rund=False)
    for i in range(3):
        h = .20 - .03 * i
        s.form([(-b * .72, y), (-b * .72, y + h), (b * .72, y + h), (b * .72, y)], rund=False)
        for a in (-.42, 0, .42):
            s.form([(a * b - .028, y + .02), (a * b - .028, y + h * .62), (a * b, y + h * .76), (a * b + .028, y + h * .62), (a * b + .028, y + .02)], 1, rund=False)
        z = y + h
        s.form([(-b * 1.32, z + .045), (-b * 1.16, z - .004), (b * 1.16, z - .004), (b * 1.32, z + .045), (b * .95, z + .045), (b * .55, z + .10), (-b * .55, z + .10), (-b * .95, z + .045)], rund=False)
        s.zug([(-b * 1.1, z + .018), (b * 1.1, z + .018)], .008, ebene=1)
        y, b = z + .10, b * .72
    s.zug([(0, y), (0, y + .14)], .026, .008)


def vase(s, r):
    s.form([(-.10, 0), (-.08, .05), (-.20, .22), (-.17, .38), (-.07, .46), (-.10, .53), (.10, .53), (.07, .46), (.17, .38), (.20, .22), (.08, .05), (.10, 0)])
    s.zug([(-.17, .22), (0, .19), (.17, .22)], .016, ebene=1)
    s.zug([(-.15, .35), (0, .32), (.15, .35)], .012, ebene=1)
    for i in range(5):
        a = math.radians(40 + 25 * i)
        x, y = .36 * math.cos(a), .52 + .42 * math.sin(a)
        s.zug([(0, .52), (x * .5, y * .88), (x, y)], .020, .010)
        for j in range(5):
            t = j * 1.2566
            s.oval(x + .045 * math.cos(t), y + .045 * math.sin(t), .036, .036)
        s.oval(x, y, .020, .020, 1)


def kamel(s, r):
    s.form([(-.42, .52), (-.30, .66), (-.18, .84), (-.07, .68), (.04, .86), (.17, .68), (.30, .60), (.36, .46), (.20, .40), (-.26, .40)])
    s.zug([(.30, .55), (.46, .48), (.52, .68), (.55, .86)], .13, .07)
    s.form([(.49, .84), (.51, .93), (.60, .93), (.72, .85), (.70, .80), (.57, .81)])
    for a, c in ((-.33, -.36), (-.20, -.17), (.15, .13), (.27, .33)):
        s.zug([(a, .46), (c, .22), (c - .01, 0)], .085, .040)
    s.zug([(-.41, .54), (-.48, .40), (-.47, .28)], .026, .014)
    s.zug([(-.20, .66), (-.10, .52), (.02, .66)], .014, ebene=1)
    s.zug([(-.30, .46), (.24, .46)], .012, ebene=1)


def kranich(s, r, flug=True):
    if not flug:
        s.form([(-.36, .50), (-.12, .62), (.16, .60), (.26, .52), (.10, .42), (-.14, .42)])
        s.zug([(.20, .56), (.36, .70), (.26, .86), (.34, .96)], .075, .035)
        s.zug([(.33, .965), (.50, .92)], .035, .008)
        for a in (-.02, .07):
            s.zug([(a, .44), (a + .03, .22), (a, 0)], .024, .016)
        s.zug([(-.24, .53), (0, .54), (.14, .53)], .014, ebene=1)
        return
    s.form([(-.46, .02), (-.18, .10), (.14, .10), (.30, .05), (.14, -.03), (-.18, -.03)])
    s.zug([(.24, .06), (.46, .14), (.60, .08), (.72, .10)], .060, .022)
    s.zug([(.70, .10), (.88, .07)], .026, .006)
    s.form([(-.16, .08), (-.36, .42), (-.30, .62), (-.12, .48), (.02, .36), (.12, .10)])
    s.form([(-.02, .04), (-.20, -.26), (-.10, -.44), (.04, -.30), (.12, -.14), (.14, .02)])
    s.zug([(-.44, .01), (-.70, -.05)], .024, .010)
    for a, c in ((-.28, .50), (-.18, .46), (-.06, .38)):
        s.zug([(.02, .14), (a, c)], .012, .006, ebene=1)


def wolke(s, r, ebene=0):
    n = r.randint(4, 6)
    for i in range(n):
        x = -.5 + i / (n - 1)
        q = .13 * (1 - abs(x) * 1.1) + .05
        s.oval(x, q * .5, .17, q, ebene)
    s.zug([(-.66, .02), (0, -.03), (.68, .03)], .05, .01, ebene=ebene)
    s.zug([(-.36, .03), (-.10, .09), (.04, .02), (.24, .08), (.42, .02)], .016, .008, ebene=1)


def boot(s, r):
    """Drachenbarke mit Baldachin"""
    s.form([(-.62, .22), (-.44, .06), (0, .0), (.42, .05), (.62, .24), (.44, .20), (0, .16), (-.44, .19)])
    s.zug([(.56, .20), (.70, .38), (.60, .52), (.72, .62)], .085, .045)
    s.form([(.66, .58), (.70, .70), (.80, .69), (.93, .62), (.82, .59), (.90, .54), (.76, .54)])
    s.zug([(-.58, .20), (-.74, .36), (-.66, .52)], .06, .012)
    for a in (-.26, .18):
        s.zug([(a, .15), (a, .56)], .022)
    s.form([(-.42, .56), (-.30, .60), (-.04, .76), (.22, .60), (.34, .56), (-.04, .585)], rund=False)
    mensch(Stift(s.b, s.x - .04 * s.gr * s.dreh, s.y - .14 * s.gr, s.gr * .42, s.dreh), r, 'kappe')
    s.zug([(-.50, .13), (0, .08), (.50, .13)], .012, ebene=1)
    for i in range(7):
        s.zug([(-.36 + .12 * i, .09), (-.33 + .12 * i, .15)], .010, ebene=1)


def karren(s, r):
    s.zug([(-.10, .42), (.30, .36), (.62, .52)], .030, .020)
    for k in range(20):
        a = k * math.pi / 10
        s.zug([(.0 + .20 * math.cos(a), .20 + .20 * math.sin(a)), (.0 + .20 * math.cos(a + .33), .20 + .20 * math.sin(a + .33))], .034)
    for k in range(4):
        a = k * math.pi / 4
        s.zug([(-.18 * math.cos(a), .20 - .18 * math.sin(a)), (.18 * math.cos(a), .20 + .18 * math.sin(a))], .014)
    s.form([(-.24, .42), (-.30, .62), (-.06, .74), (.20, .62), (.16, .42)])
    s.zug([(-.24, .56), (.16, .56)], .014, ebene=1)
    mensch(Stift(s.b, s.x + .72 * s.gr * s.dreh, s.y, s.gr * .92, s.dreh), r, 'kegel')


def zaun(s, r):
    for i in range(6):
        s.zug([(.17 * i, 0), (.17 * i, .52)], .030)
    for y in (.10, .30, .50):
        s.zug([(-.05, y), (.90, y)], .024)
    for i in range(5):
        s.zug([(.17 * i, .10), (.17 * i + .17, .30)], .014)
        s.zug([(.17 * i, .30), (.17 * i + .17, .10)], .014)


def fels(s, r, ebene=0):
    s.form([(-.5, 0), (-.38, .24), (-.20, .30), (-.10, .56), (.08, .50), (.16, .28), (.36, .22), (.50, 0)], ebene)
    s.zug([(-.12, .50), (-.16, .24), (-.05, .06)], .014, .006, ebene=1)
    s.zug([(.10, .44), (.12, .22), (.26, .06)], .012, .006, ebene=1)


class Blatt:
    """Teil des Bogens, vierfach überabgetastet gezeichnet"""

    def __init__(self, b, h, um=False, fein=3):
        from PIL import Image, ImageDraw
        self.b, self.h, self.um, self.f = b, h, um, fein
        self.e = [Image.new('L', (b * fein, h * fein)) for _ in range(3)]
        self.d = [ImageDraw.Draw(i) for i in self.e]

    def vieleck(self, P, ebene, ton):
        f = self.f
        for v in ((-self.b, 0, self.b) if self.um else (0,)):                 # Streifen laufen nahtlos um
            Q = [((x + v) * f, y * f) for x, y in P]
            if max(q[0] for q in Q) < 0 or min(q[0] for q in Q) > self.b * f:
                continue
            self.d[ebene].polygon(Q, fill=ton)

    def fertig(self):
        from PIL import Image
        return [i.resize((self.b, self.h), Image.LANCZOS) for i in self.e]


def fries(nr):
    import random
    r = random.Random(1720 + nr)
    _, _, b, h = FELD['fries_a']
    B = Blatt(b, h, True)
    boden = h - 40
    # welliger Boden
    P = [(x, boden + 5 * math.sin(x / b * 2 * math.pi * 9) + 4 * math.sin(x / b * 2 * math.pi * 23 + 1)) for x in range(0, b + 1, 16)]
    B.vieleck([(-1, h + 1)] + P + [(b + 1, h + 1)], 2, 255)
    grund = lambda x: boden + 5 * math.sin(x / b * 2 * math.pi * 9) + 4 * math.sin(x / b * 2 * math.pi * 23 + 1) + 3
    folge = (['mensch', 'palme', 'mensch', 'staude', 'pagode', 'bluete', 'mensch', 'mensch', 'baum', 'boot', 'staude', 'mensch', 'vase', 'mensch', 'palme', 'kamel', 'mensch', 'bluete', 'zaun', 'mensch',
              'pagode', 'staude', 'mensch', 'karren', 'baum', 'mensch', 'kranich', 'palme', 'mensch', 'vase', 'mensch', 'bluete', 'boot', 'staude'] if nr == 0 else
             ['mensch', 'staude', 'mensch', 'bluete', 'karren', 'staude', 'mensch', 'palme', 'mensch', 'bluete', 'kamel', 'mensch', 'staude', 'vase', 'mensch', 'mensch', 'palme', 'staude', 'kranich', 'mensch',
              'zaun', 'bluete', 'mensch', 'karren', 'staude', 'mensch', 'baum', 'mensch', 'bluete', 'staude'])
    hut = ('kegel', 'kappe', 'knoten', 'kegel')
    hat = (None, 'schirm', 'faecher', 'stab', None, 'fahne', 'vogel')
    breite = {'mensch': 1.0, 'palme': 1.05, 'staude': .85, 'pagode': 1.4, 'bluete': .75, 'baum': 1.1, 'boot': 1.9, 'vase': .85, 'kamel': 1.45, 'zaun': 1.3, 'karren': 1.7, 'kranich': .9}
    ges = sum(breite[m] for m in folge)
    x = 0
    for i, m in enumerate(folge):
        w = breite[m] / ges * b
        c = x + w / 2
        gr = {'mensch': 158, 'palme': 218, 'staude': 88, 'pagode': 205, 'bluete': 118, 'baum': 210, 'boot': 150, 'vase': 122, 'kamel': 150, 'zaun': 110, 'karren': 150, 'kranich': 125}[m] * r.uniform(.94, 1.06)
        s = Stift(B, c - (gr * .4 if m == 'zaun' else gr * .3 if m == 'karren' else 0), grund(c), gr, 1 if m in ('zaun', 'karren') else r.choice((-1, 1)))
        if m == 'mensch':
            mensch(s, r, hut[i % 4], hat[(i * 3 + nr) % 7], i % 3 == 0)
        else:
            globals()[m](s, r)
        x += w
    # Wolken und Vögel im oberen Teil der Kehle
    for i in range(13):
        c = b * (i + .5) / 13 + r.uniform(-60, 60)
        if i % 3 == 1:
            kranich(Stift(B, c, r.uniform(52, 82), r.uniform(58, 76), r.choice((-1, 1))), r)
        else:
            wolke(Stift(B, c, r.uniform(38, 70), r.uniform(110, 190), 1), r)
    return B.fertig()


def himmel(nr):
    """hohes Feld: Kraniche vor Wolken, unten Ufer mit Bambus"""
    import random
    r = random.Random(40 + nr)
    _, _, b, h = FELD['himmel_0']
    B = Blatt(b, h)
    B.vieleck([(-1, h + 1), (-1, h - 150), (b * .3, h - 190), (b * .7, h - 140), (b + 1, h - 175), (b + 1, h + 1)], 2, 150)
    for i in range(7):
        wolke(Stift(B, b * r.uniform(.12, .88), 90 + i * 150 + r.uniform(-30, 30), r.uniform(190, 330), 1), r, 2)
    for i, (x, y, q) in enumerate(((.34, .19, 210), (.66, .38, 240), (.36, .60, 200))):
        kranich(Stift(B, b * (x if nr % 2 else 1 - x), h * (y + r.uniform(-.03, .03)), q, 1 if (i + nr) % 2 else -1), r)
    fels(Stift(B, b * (.30 if nr % 2 else .70), h - 60, 300, 1), r)
    if nr in (0, 3):
        kranich(Stift(B, b * (.70 if nr % 2 else .30), h - 70, 270, -1 if nr % 2 else 1), r, False)
    else:
        palme(Stift(B, b * (.72 if nr % 2 else .28), h - 60, 420, 1), r)
    staude(Stift(B, b * .5, h - 50, 130), r)
    return B.fertig()


def szene(nr):
    import random
    r = random.Random(90 + nr)
    _, _, b, h = FELD['szene_0']
    B = Blatt(b, h)
    B.vieleck([(-1, h + 1), (-1, h - 82), (b * .35, h - 104), (b * .75, h - 76), (b + 1, h - 96), (b + 1, h + 1)], 2, 170)
    wolke(Stift(B, b * .30, 90, 230, 1), r, 2)
    wolke(Stift(B, b * .74, 160, 200, 1), r, 2)
    y = h - 70
    if nr % 3 == 0:
        mensch(Stift(B, b * .34, y, 330, 1), r, 'kegel', 'schirm')
        mensch(Stift(B, b * .72, y, 290, -1), r, 'knoten', 'faecher')
        staude(Stift(B, b * .90, y, 110), r)
    elif nr % 3 == 1:
        baum(Stift(B, b * .30, y, 460, 1), r)
        mensch(Stift(B, b * .68, y, 320, -1), r, 'kappe', 'vogel')
        bluete(Stift(B, b * .90, y, 170), r)
    else:
        pagode(Stift(B, b * .32, y, 400, 1), r)
        mensch(Stift(B, b * .74, y, 310, -1), r, 'kegel', 'stab')
        staude(Stift(B, b * .56, y, 110), r)
    return B.fertig()


def gitter():
    """Geländer: Stäbe mit C-Schwüngen und vergoldeten Blüten, vier Felder je Bild"""
    from PIL import Image, ImageFilter
    import numpy as np
    b, h, f = 1024, 512, 3
    eisen, gold = Blatt(b, h, True, f), Blatt(b, h, True, f)
    m = b / GITTER_M                                    # Punkte je Meter, Bildhöhe entspricht 1,1 m
    n = 4
    w = GITTER_M / n
    for i in range(n):
        s = Stift(eisen, i * w * m, h, m, 1)
        s.zug([(0, 0), (0, 1.1)], .026, rund=False)                                      # Stab an der Feldgrenze
        for y in (.085, .965):
            s.zug([(0, y), (w, y)], .020, rund=False)
        c = w / 2
        for q in (-1, 1):
            K = lambda P: [(c + q * a, y) for a, y in P]
            s.zug(K([(.030, .12), (.115, .17), (.165, .30), (.115, .42), (.045, .40), (.050, .33), (.095, .33)]), .020, .014)          # unterer Schwung
            s.zug(K([(.030, .93), (.120, .89), (.170, .76), (.120, .63), (.045, .65), (.050, .72), (.095, .72)]), .020, .014)          # oberer Schwung
            s.zug(K([(.165, .30), (.215, .44), (.205, .53), (.215, .62), (.170, .76)]), .018)
            s.zug(K([(.0, .45), (.070, .525), (.0, .60)]), .016)
            s.zug(K([(.235, .13), (.262, .22), (.225, .27)]), .014)
            s.zug(K([(.235, .92), (.262, .83), (.225, .78)]), .014)
        s.zug([(c, .09), (c, .42)], .016, rund=False)
        s.zug([(c, .62), (c, .96)], .016, rund=False)
        t = Stift(gold, i * w * m, h, m, 1)
        for y in (.525,):
            for j in range(4):
                a = math.radians(45 + 90 * j)
                t.oval(c + .038 * math.cos(a), y + .044 * math.sin(a), .030, .034)
            t.oval(c, y, .020, .022)
        for q in (-1, 1):
            for x, y in ((.115, .42), (.115, .63)):
                t.form([(c + q * x, y - .045), (c + q * (x + .034), y), (c + q * x, y + .045), (c + q * (x - .034), y)])
        t.form([(c, .33), (c + .024, .37), (c, .43), (c - .024, .37)])
        t.form([(c, .62), (c + .024, .68), (c, .73), (c - .024, .68)])
    e = np.asarray(eisen.fertig()[0], float) / 255
    o = np.asarray(gold.fertig()[0], float) / 255
    a = np.maximum(e, o)
    # gerundete Oberfläche: Höhe aus dem weichgezeichneten Umriss
    q = Image.fromarray((np.concatenate([a, a, a], 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3.2))
    H = np.asarray(q, float)[:, b:2 * b] / 255
    gy, gx = np.gradient(H)
    k = 5.0
    out = np.stack([np.where(o > .5, 1, 0), np.clip(.5 - gx * k, 0, 1), np.clip(.5 + gy * k, 0, 1), a], -1)
    # Farbe der Ränder in die Lücken ziehen, sonst entstehen dunkle Säume beim Verkleinern
    out[..., 0] = np.asarray(Image.fromarray((o * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7)), float) / 255
    return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('uint8'), 'RGBA')


def bogen_zeichnen():
    from PIL import Image
    out = [Image.new('L', (BREITE, HOEHE)) for _ in range(3)]
    for nm, (x, y, b, h) in FELD.items():
        nr = int(nm[-1]) if nm[-1].isdigit() else 0
        E = fries(0 if nm == 'fries_a' else 1) if nm.startswith('fries') else himmel(nr) if nm.startswith('himmel') else szene(nr)
        for i in range(3):
            out[i].paste(E[i], (x, y))
    return Image.merge('RGB', out)


if __name__ == '__main__':
    ziel = sys.argv[1]
    os.makedirs(ziel, exist_ok=True)
    bogen_zeichnen().save(os.path.join(ziel, 'chinoiserie.png'), optimize=True)
    gitter().save(os.path.join(ziel, 'gitter.png'), optimize=True)
