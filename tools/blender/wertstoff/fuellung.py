"""Füllungen der Mulden: je ein Netz von 1,64 x 3,45 m, Oberfläche um y = 0. Im Abrollcontainer liegen zwei davon hintereinander."""
import numpy as np

from satz import FEST, LACK, MATT, ROH, Teil, drehung, eins, farbe, feld, v  # noqa: F401

FB, FL = 1.64, 3.45


def _wellen(saat, hub, buckel=.16):
    z = np.random.default_rng(saat)
    k = [(z.uniform(1.2, 5.5), z.uniform(1.2, 5.5), z.uniform(0, 6.3), z.uniform(.3, 1)) for _ in range(9)]
    s = sum(a[3] for a in k)

    def h(x, zz):
        y = sum(a[3] * np.sin(a[0] * x + a[1] * zz * (1 if i % 2 else -1) + a[2]) for i, a in enumerate(k)) / s * hub
        rand = min(1.0, (FB / 2 - abs(x)) / .35, (FL / 2 - abs(zz)) / .45)
        return y + buckel * max(rand, 0) - .06
    return h


def gruen(fein=True):
    t, h, z = Teil(), _wellen(3, .22, .22), np.random.default_rng(11)
    ton = [(.060, .085, .026), (.095, .105, .036), (.120, .090, .045), (.045, .070, .020), (.150, .125, .062)]
    feld(t, FB, FL, *((10, 20) if fein else (4, 8)), h, lambda x, zz, y: np.array(ton[int(abs(np.sin(x * 9.1 + zz * 5.7)) * 4.99)]) * (.35 + 1.6 * np.clip(y + .12, 0, .4)))
    if fein:
        for k in range(620):                                    # Zweige und Halme
            x, zz = z.uniform(-FB / 2 + .05, FB / 2 - .05), z.uniform(-FL / 2 + .05, FL / 2 - .05)
            d = eins(v(z.normal(), z.uniform(-.1, .9), z.normal()))
            l, b = z.uniform(.12, .55), z.uniform(.006, .016)
            q = eins(np.cross(d, z.normal(size=3))) * b
            m = v(x, h(x, zz) - .01, zz)
            c = farbe(np.array(ton[z.integers(5)]) * z.uniform(.7, 1.6), MATT)
            t.eck([m - q, m + q, m + d * l + q * .4, m + d * l - q * .4], c, doppelt=True)
        for k in range(900):                                    # Blätter in Büscheln
            x, zz = z.uniform(-FB / 2 + .04, FB / 2 - .04), z.uniform(-FL / 2 + .04, FL / 2 - .04)
            R = drehung(z) * z.uniform(.05, .11)
            m = v(x, h(x, zz) + z.uniform(.0, .07), zz)
            c = farbe(np.array(ton[z.integers(5)]) * z.uniform(.8, 1.9), MATT)
            t.eck([m - R[0], m + R[1] * .45, m + R[0], m - R[1] * .45], c, doppelt=True)
    return t


def _bretter(t, z, h, zahl, toene, laenge, breite, dicke, art=MATT, kipp=.22):
    for k in range(zahl):
        x, zz = z.uniform(-FB / 2 + .25, FB / 2 - .25), z.uniform(-FL / 2 + .45, FL / 2 - .45)
        l, b, d = z.uniform(*laenge), z.uniform(*breite), z.uniform(*dicke)
        w = z.choice([0, np.pi / 2], p=[.72, .28]) + z.normal() * .35
        if abs(np.sin(w)) > .5:
            l = min(l, 1.45)
        zz = np.clip(zz, -FL / 2 + l * .45 * abs(np.cos(w)) + .05, FL / 2 - l * .45 * abs(np.cos(w)) - .05)
        x = np.clip(x, -FB / 2 + l * .45 * abs(np.sin(w)) + b * .4, FB / 2 - l * .45 * abs(np.sin(w)) - b * .4)
        ux = eins(v(np.sin(w), z.normal() * kipp, np.cos(w)))
        uy = eins(np.cross(np.cross(ux, (z.normal() * kipp, 1, z.normal() * kipp)), ux))
        t.kiste((x, h(x, zz) + .02 + .16 * z.random(), zz), (l, d, b), farbe(np.array(toene[z.integers(len(toene))]) * z.uniform(.75, 1.2), art), ux, uy)


def holz(fein=True):
    t, h, z = Teil(), _wellen(8, .12, .16), np.random.default_rng(21)
    ton = [(.34, .22, .12), (.42, .30, .17), (.22, .125, .065), (.50, .47, .41), (.13, .075, .042), (.36, .31, .24), (.44, .27, .13)]
    feld(t, FB, FL, *((6, 12) if fein else (3, 6)), h, lambda x, zz, y: np.array(ton[int(abs(np.sin(x * 7.3 + zz * 4.1)) * 6.99)]) * .35)
    _bretter(t, z, h, 74 if fein else 16, ton, (.6, 2.3) if fein else (1.0, 2.4), (.07, .34) if fein else (.25, .5), (.016, .05))
    if fein:                                                    # eine zerlegte Palette obenauf
        o = v(.10, .30, -.55)
        for k in range(6):
            t.kiste(o + v(0, .03, -.5 + k * .2), (.80, .022, .10), farbe((.40, .29, .17), MATT), eins((1, .12, 0)), eins((-.12, 1, 0)))
        for x in (-.34, 0, .34):
            t.kiste(o + v(x, x * .12 - .03, 0), (.10, .09, 1.15), farbe((.33, .23, .13), MATT), eins((1, .12, 0)), eins((-.12, 1, 0)))
    return t


def schrott(fein=True):
    t, h, z = Teil(), _wellen(14, .14, .12), np.random.default_rng(33)
    ton = [(.30, .30, .31), (.15, .068, .034), (.42, .42, .42), (.085, .042, .026), (.55, .55, .53), (.10, .14, .20), (.20, .095, .045)]
    feld(t, FB, FL, *((6, 12) if fein else (3, 6)), h, lambda x, zz, y: np.array(ton[int(abs(np.sin(x * 6.3 + zz * 5.9)) * 6.99)]) * .30, ROH)
    _bretter(t, z, h, 46 if fein else 12, ton, (.35, 1.7), (.08, .6), (.004, .05), ROH, .40)
    if fein:
        for k in range(38):
            x, zz = z.uniform(-.55, .55), z.uniform(-1.3, 1.3)
            d = eins(v(z.normal() * .6, z.normal() * .28, z.normal()))
            l = z.uniform(.3, .85)
            m = v(x * .5, h(x, zz) + z.uniform(.04, .22), zz * .7)
            t.walze(m - d * l, m + d * l, z.uniform(.011, .032), farbe(ton[z.integers(7)], ROH), 6)
        for m, a in ((v(.25, .27, .75), .5), (v(-.35, .24, -.95), -.7)):          # zwei Fahrradfelgen
            e1, e2 = eins(v(np.cos(a), .25, np.sin(a))), eins(v(-np.sin(a), .5, np.cos(a)))
            p = [m + .33 * (np.cos(w) * e1 + np.sin(w) * e2) for w in np.linspace(0, 2 * np.pi, 19)]
            for i in range(18):
                t.walze(p[i], p[i + 1], .014, farbe((.05, .05, .05), FEST), 5, False)
            for i in range(0, 18, 3):
                t.walze(p[i], m, .004, farbe((.5, .5, .5), ROH), 4, False)
        t.kiste((-.25, .24, .35), (.62, .62, .58), farbe((.58, .58, .56), FEST), eins((1, .15, .3)), eins((-.15, 1, .05)))          # Waschmaschine
    return t


def pappe(fein=True):
    t, h, z = Teil(), _wellen(5, .14, .10), np.random.default_rng(45)
    ton = [(.33, .215, .125), (.28, .175, .098), (.38, .26, .155), (.52, .50, .46), (.25, .155, .085)]
    feld(t, FB, FL, *((6, 12) if fein else (3, 6)), h, lambda x, zz, y: np.array(ton[int(abs(np.sin(x * 6.3 + zz * 5.9)) * 4.99)]) * .45)
    _bretter(t, z, h, 62 if fein else 16, ton, (.4, 1.25), (.3, .8), (.006, .02), MATT, .34)
    for k in range(13 if fein else 5):
        x, zz, g = z.uniform(-.5, .5), z.uniform(-1.4, 1.4), z.uniform(.22, .55, 3)
        w = z.uniform(0, 3)
        t.kiste((x, h(x, zz) + .16, zz), g, farbe(ton[k % 5], MATT), eins((np.cos(w), z.normal() * .25, np.sin(w))), eins((z.normal() * .25, 1, 0)))
    return t


def schutt(fein=True):
    t, h, z = Teil(), _wellen(19, .10, .20), np.random.default_rng(57)
    ton = [(.32, .30, .27), (.26, .115, .070), (.42, .40, .36), (.22, .21, .20), (.30, .14, .085), (.50, .48, .44)]
    feld(t, FB, FL, *((8, 16) if fein else (4, 8)), h, lambda x, zz, y: np.array(ton[int(abs(np.sin(x * 9.3 + zz * 7.9)) * 2.99)]) * (.45 + 1.2 * np.clip(y + .1, 0, .3)))
    for k in range(210 if fein else 30):
        x, zz = z.uniform(-FB / 2 + .08, FB / 2 - .08), z.uniform(-FL / 2 + .08, FL / 2 - .08)
        c = farbe(np.array(ton[z.integers(6)]) * z.uniform(.7, 1.15), MATT)
        m = v(x, h(x, zz) + .01, zz)
        R = drehung(z)
        if z.random() < .35:                                    # ganze und halbe Ziegel
            t.kiste(m, (z.choice([.24, .12]), .07, .115), farbe((.30, .125, .075), MATT), R[0], R[1])
            continue
        r = z.uniform(.04, .15) if fein else z.uniform(.12, .22)
        p = [m + R[i] * s * r * z.uniform(.6, 1.1) for i in range(3) for s in (1, -1)]
        for a in (0, 1):
            for b in (2, 3):
                for e in (4, 5):
                    q = [p[a], p[b], p[e]]
                    if np.cross(q[1] - q[0], q[2] - q[0]) @ (sum(q) / 3 - m) < 0:
                        q = q[::-1]
                    t.eck(q, c)
    return t


def sperr(fein=True):
    t, h, z = Teil(), _wellen(23, .12, .08), np.random.default_rng(69)
    holzton = [(.45, .40, .33), (.20, .12, .07), (.55, .54, .51), (.33, .22, .13)]
    stoff = [(.10, .12, .17), (.30, .25, .19), (.20, .05, .05), (.42, .41, .38), (.07, .10, .08)]
    feld(t, FB, FL, *((6, 12) if fein else (3, 6)), h, lambda x, zz, y: np.array((stoff + holzton)[int(abs(np.sin(x * 5.3 + zz * 6.9)) * 8.99)]) * .35)
    _bretter(t, z, h, 30 if fein else 8, holzton, (.6, 1.8), (.25, .6), (.016, .03), MATT, .30)
    # Matratze, Sessel, Polster, Teppichrolle
    t.kiste((.18, .28, -.75), (.92, .17, 1.75), farbe((.50, .49, .46), MATT), eins((1, .22, .1)), eins((-.22, 1, .05)))
    t.kiste((-.35, .22, .75), (.75, .30, .78), farbe(stoff[0], MATT), eins((1, 0, .4)))
    t.kiste((-.62, .46, .58), (.20, .55, .80), farbe(stoff[0], MATT, .85), eins((1, 0, .4)))
    t.kiste((.42, .24, .95), (.62, .22, .60), farbe(stoff[2], MATT), eins((1, .3, -.5)), eins((-.3, 1, .1)))
    t.walze((-.55, .34, -1.5), (-.15, .40, .25), .13, farbe(stoff[1], MATT), 10 if fein else 6)
    if fein:
        for k in range(16):
            x, zz = z.uniform(-.6, .6), z.uniform(-1.5, 1.5)
            w = z.uniform(0, 3)
            t.kiste((x, h(x, zz) + .12, zz), z.uniform(.12, .42, 3), farbe((stoff + holzton)[z.integers(9)], FEST if k % 4 == 0 else MATT), eins((np.cos(w), z.normal() * .3, np.sin(w))), eins((z.normal() * .3, 1, 0)))
        for k in range(7):
            x, zz = z.uniform(-.6, .6), z.uniform(-1.4, 1.4)
            d = eins(v(z.normal(), .25 * z.normal(), z.normal())) * .55
            t.walze(v(x, .26, zz) * v(.5, 1, .7) - d, v(x, .26, zz) * v(.5, 1, .7) + d, .018, farbe((.35, .23, .14), MATT), 6)
    return t
