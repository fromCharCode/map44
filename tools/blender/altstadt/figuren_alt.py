"""Figuren der weltlichen Altstadtbauten als Abstandsfelder, Bauweise wie tools/blender/landmarks/figuren.py.

Akt (Atlanten, Jünglinge), Liegende (Giebelgruppen), Löwenmaske, Saxonia, sächsisches Landeswappen. Höhe jeweils etwa 1, Blick nach -z.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, kasten, grat, maske, Heiliger


def kopf_(p, c, neig=0.0, dreh=0.0, roll=0.0, haar='locken', ph=0.0, gr=1.0, augen=1.0):
    """Kopf mit Gesicht und Haar um den Punkt c; neig nach vorn, roll zur Seite"""
    h = rot_y(rot_x(rot_z(p - c, roll), neig), dreh) / gr
    k = ell(h, V3(0, .004, 0), V3(.046, .062, .053))
    k = smin(k, ell(h, V3(0, -.028, -.018), V3(.032, .036, .034)), .02)
    k = smin(k, ell(h, V3(0, -.004, -.054), V3(.008, .017, .011)), .008)
    k = smin(k, ell(h, V3(0, .018, -.046), V3(.034, .007, .010)), .008)
    k = smin(k, ell(h, V3(0, -.034, -.047), V3(.015, .006, .008)), .006)
    for sx in (-1, 1):
        k = smax(k, -ell(h, V3(sx * .018, .006, -.056), V3(.011, .007, .010) * augen), .006)
    lo = .0050 * np.sin(h[:, 0] * 150 + ph) * np.sin(h[:, 1] * 140 + ph * 2) * np.sin(h[:, 2] * 130)
    if haar in ('locken', 'bart'):
        k = smin(k, np.maximum(ell(h, V3(0, .014, .010), V3(.056, .062, .060)), -(h[:, 2] + .030)) - lo, .010)
    if haar == 'bart':
        k = smin(k, ell(h, V3(0, -.060, -.036), V3(.030, .042, .026)) - lo, .012)
    if haar == 'lang':
        k = smin(k, np.maximum(ell(h, V3(0, .0, .014), V3(.060, .078, .062)), -(h[:, 2] + .024)) - lo * 1.3, .010)
        k = smin(k, ell(h, V3(0, -.03, .055), V3(.034, .045, .030)) - lo, .015)
    if haar == 'helm':
        k = np.minimum(k, np.maximum(ell(h, V3(0, .014, .002), V3(.060, .066, .068)), .010 - h[:, 1] - .25 * h[:, 2]))
        k = np.minimum(k, np.maximum(np.abs(np.hypot(h[:, 0] / .95, h[:, 2]) - .066) - .010, np.abs(h[:, 1] - .016) - .006))
    if haar == 'kamm':
        k = np.minimum(k, np.maximum(ell(h, V3(0, .014, .002), V3(.058, .064, .066)), .012 - h[:, 1] - .3 * h[:, 2]))
        r = np.hypot(h[:, 1] - .01, h[:, 2] - .01)
        k = np.minimum(k, np.maximum(np.maximum(np.abs(r - .085) - .024 - .003 * np.sin(np.arctan2(h[:, 1], h[:, 2]) * 40), np.abs(h[:, 0]) - .011), .0 - h[:, 1]))
    return k * gr


class Akt:
    """unbekleideter Jüngling im Kontrapost mit Tuch im Rücken; s = Seite des Standbeins, Arme als (Ellbogen, Hand)"""

    def __init__(self, seed=0, s=1, armr=None, arml=None, neig=.35, roll=.0, dreh=0.0, tuch=1, haar='locken', schurz=True):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.s, self.neig, self.roll, self.dreh, self.tuch, self.haar, self.schurz = s, neig, roll, dreh, tuch, haar, schurz
        self.r = armr or (V3(.185, .62, .02), V3(.15, .47, -.09))
        self.l = arml or (V3(-.185, .62, .02), V3(-.05, .70, -.13))
        self.lo, self.hi = V3(-.30, -.01, -.26), V3(.30, 1.05, .24)
        for a in (self.r, self.l):
            for q in a:
                self.lo = np.minimum(self.lo, q - .08)
                self.hi = np.maximum(self.hi, q + .08)

    def __call__(self, p):
        s, ph = self.s, self.ph
        # Becken kippt zur Spielbeinseite, der Brustkorb gegenläufig
        be, br = V3(s * .022, .515, .0), V3(-s * .004, .715, .004)
        d = ell(rot_z(p - be, s * .12), V3(0, 0, 0), V3(.094, .072, .072))
        d = smin(d, ell(rot_z(p - be, s * .12), V3(0, -.03, .03), V3(.082, .060, .062)), .03)
        bk = rot_z(p - br, -s * .10)
        d = smin(d, ell(p, V3(s * .010, .612, -.004), V3(.078, .095, .060)), .045)
        d = smin(d, ell(bk, V3(0, .005, -.002), V3(.108, .105, .074)), .045)
        d = smin(d, kapsel(bk, V3(-.105, .072, .012), V3(.105, .072, .012), .040), .045)
        for sx in (-1, 1):       # Brustmuskeln, Rippenbogen
            d = smin(d, ell(bk, V3(sx * .046, .030, -.056), V3(.050, .036, .024)), .016)
            d = smin(d, ell(p, V3(s * .012 + sx * .026, .60, -.050), V3(.022, .060, .016)), .014)
        d = smax(d, -kapsel(p, V3(s * .008, .69, -.082), V3(s * .014, .55, -.074), .006), .012)
        for sx in (-1, 1):
            st = sx == s
            hu = be + V3(sx * .050, -.03, .0)
            kn = V3(sx * .060 + s * .016, .285, -.015) if st else V3(sx * .078, .290, -.085)
            fu = V3(sx * .055 + s * .014, .045, .018) if st else V3(sx * .088, .045, .015)
            d = smin(d, kapsel(p, hu, kn, .070, .045), .035)
            d = smin(d, ell(p, (hu + kn) / 2 + V3(sx * .012, .0, -.014), V3(.050, .105, .050)), .03)
            d = smin(d, ell(p, kn + V3(0, .0, -.018), V3(.030, .036, .026)), .014)
            d = smin(d, kapsel(p, kn, fu, .040, .024), .02)
            d = smin(d, ell(p, kn * .62 + fu * .38 + V3(sx * .006, .0, .020), V3(.036, .072, .036)), .02)
            d = smin(d, ell(p, fu + V3(sx * .008, -.022, -.045), V3(.030, .020, .066)), .014)
        for sx, (el, ha) in ((1, self.r), (-1, self.l)):
            sh = V3(sx * .120, .782 + sx * s * .012, .010)
            d = smin(d, ell(p, sh, V3(.046, .048, .046)), .022)
            d = smin(d, kapsel(p, sh, el, .040, .031), .02)
            d = smin(d, kapsel(p, el, ha, .032, .020), .014)
            d = smin(d, ell(p, ha + (ha - el) * .10, V3(.026, .028, .024)), .012)
        d = smin(d, kapsel(p, V3(0, .80, .008), V3(s * .012, .888, -.012 - .05 * self.neig), .042, .036), .025)
        d = smin(d, kopf_(p, V3(s * .014 - self.roll * .05, .935 - .02 * self.neig, -.02 - .09 * self.neig), self.neig, self.dreh, self.roll, self.haar, ph[0], 1.06), .012)
        if self.schurz:
            th = np.arctan2(p[:, 0] - be[0], -p[:, 2])
            r = np.hypot((p[:, 0] - be[0]) / .112, (p[:, 2]) / .094)
            f = grat(4 * th + 90 * p[:, 1] + ph[2]) * .005
            m = .488 - .022 * np.cos(th) + .018 * np.sin(th + ph[3])
            d = smin(d, np.maximum(np.abs((r - 1) * .095) - .006 - f, np.abs(p[:, 1] - m) - .030), .022)
            d = smin(d, kapsel(p, V3(be[0] - .01, .475, -.085), V3(be[0] + .012, .385, -.080), .024, .012) - grat(p[:, 0] * 190 + ph[4]) * .004, .022)
        if self.tuch:
            # Mantel hinter dem Körper, fällt in Röhrenfalten bis zum Boden
            x = p[:, 0]
            f = (grat(46 * x + ph[5] + 3 * np.sin(5 * p[:, 1])) * .55 + grat(27 * x - 6 * p[:, 1] + ph[6]) * .45) * .022
            b = .150 + .030 * np.sin(4 * p[:, 1] + ph[7])
            tu = np.maximum(np.maximum(np.abs(p[:, 2] - .080 - .5 * x * x) - .030 - f, np.abs(x) - b), np.maximum(p[:, 1] - .80, -p[:, 1]))
            d = smin(d, tu, .022)
            d = smin(d, kapsel(p, V3(-self.tuch * .10, .80, .05), V3(-self.tuch * .155, .30, .03), .045, .040) - grat(70 * x + 20 * p[:, 1]) * .008, .03)
        return np.minimum(d, kasten(p, V3(0, .006, .02), (.17, .018, .16), .006))


class Liegend:
    """gelagerte Gewandfigur auf Giebel oder Attika, auf den linken Arm gestützt; Länge etwa 1,3, Blick nach -z; s spiegelt"""

    def __init__(self, seed=0, s=1, haar='lang', nackt=False, bei='garbe'):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.s, self.haar, self.nackt, self.bei = s, haar, nackt, bei
        self.lo, self.hi = V3(-.78, -.01, -.30), V3(.78, .98, .26)

    def __call__(self, p):
        p = p * np.array([self.s, 1, 1])
        ph = self.ph
        d = np.full(len(p), 9.0)
        be = V3(.18, .17, .0)
        # Rumpf schräg aufgerichtet, Schultern nach vorn gedreht
        d = smin(d, ell(p, be, V3(.13, .11, .11)), .02)
        ru = V3(.30, .42, .0)
        d = smin(d, kapsel(p, be + V3(.02, .05, 0), ru, .098, .105), .06)
        q = rot_z(p - V3(.325, .50, .0), -.28)
        d = smin(d, ell(q, V3(0, 0, 0), V3(.128, .115, .085)), .05)
        d = smin(d, kapsel(q, V3(-.125, .075, .0), V3(.125, .075, .0), .046), .05)
        if self.nackt:
            for sx in (-1, 1):
                d = smin(d, ell(q, V3(sx * .05, .025, -.066), V3(.054, .040, .026)), .016)
        else:
            for sx in (-1, 1):
                d = smin(d, ell(q, V3(sx * .052, .012, -.068), V3(.040, .038, .034)), .020)
            d = d - grat(p[:, 0] * 55 - 38 * p[:, 1] + ph[0]) * .007 * np.clip((.60 - p[:, 1]) / .1, 0, 1)
        # Beine: eins lang ausgestreckt, eins angewinkelt
        for hu, kn, fu in ((V3(.12, .16, -.05), V3(-.22, .20, -.10), V3(-.58, .055, -.10)), (V3(.12, .18, .03), V3(-.14, .36, -.02), V3(-.33, .06, .02))):
            d = smin(d, kapsel(p, hu, kn, .092, .064), .04)
            d = smin(d, kapsel(p, kn, fu, .058, .036), .025)
            d = smin(d, ell(p, fu + V3(-.045, -.012, -.01), V3(.070, .030, .034)), .018)
        # Gewand über Hüfte und Beinen
        # Falten ziehen von der Hüfte zum Knie und fallen dort senkrecht ab
        wa = p[:, 0] * 9 + 2.2 * np.sin(p[:, 1] * 9 + ph[1])
        f = grat(p[:, 1] * 62 + wa * 2.2 + ph[1]) * .5 + grat(p[:, 1] * 37 + wa * 3.4 + 12 * p[:, 2] + ph[2]) * .5
        fs = grat(p[:, 0] * 64 + 9 * p[:, 1] + ph[5]) * .6 + grat(p[:, 0] * 41 - 7 * p[:, 1] + ph[6]) * .4
        mi = np.clip((p[:, 0] + .22) / .25, 0, 1)
        f = f * mi + fs * (1 - mi)
        g = kapsel(p, V3(.16, .13, -.02), V3(-.28, .15, -.05), .150, .115) - .015 * f
        g = smin(g, kapsel(p, V3(-.10, .30, -.02), V3(-.30, .06, .0), .085, .10) - .013 * f, .05)
        d = smin(d, np.maximum(g, -p[:, 1]), .03)
        # Stützarm mit Fels, anderer Arm greift nach vorn
        d = smin(d, kapsel(p, V3(.46, .54, .0), V3(.575, .345, .03), .046, .038), .03)
        d = smin(d, kapsel(p, V3(.575, .345, .03), V3(.50, .24, -.12), .036, .024), .016)
        d = smin(d, kapsel(p, V3(.20, .60, -.01), V3(.03, .46, -.06), .046, .036), .03)
        d = smin(d, kapsel(p, V3(.03, .46, -.06), V3(-.16, .49, -.12), .034, .022), .016)
        d = smin(d, ell(p, V3(-.185, .495, -.125), V3(.034, .022, .026)), .012)
        fe = ell(p, V3(.56, .12, .04), V3(.19, .19, .16)) - .02 * np.sin(p[:, 0] * 31 + ph[3]) * np.sin(p[:, 1] * 27) * np.sin(p[:, 2] * 29)
        d = smin(d, np.maximum(fe, -p[:, 1]), .03)
        d = smin(d, kapsel(p, V3(.355, .62, .0), V3(.36, .70, -.01), .042, .036), .025)
        d = smin(d, kopf_(p, V3(.365, .765, -.02), .10, .35, -.08, self.haar, ph[4], 1.28), .012)
        if self.bei == 'garbe':          # Ährengarbe im Rücken
            for i in range(7):
                a = (i - 3) * .16
                b = V3(.62 + .30 * math.sin(a) * .6, .66 + .10 * math.cos(3 * a), .08 + .03 * (i % 2))
                d = smin(d, kapsel(p, V3(.58 + .012 * i, .26, .08), b, .018, .014), .012)
                e = b + (b - V3(.60, .26, .08)) * .22
                d = smin(d, kapsel(p, b, e, .026, .014) - .005 * np.sin(p[:, 1] * 190 + p[:, 0] * 90 * (1 if i % 2 else -1)), .010)
        elif self.bei == 'waffen':       # Rundschild und Fahnenbündel
            r = np.hypot(p[:, 0] - .60, p[:, 1] - .30)
            d = smin(d, np.maximum(r - .19, np.abs(p[:, 2] + .13 - .5 * r * r) - .018), .012)
            d = smin(d, ell(p, V3(.60, .30, -.15), V3(.05, .05, .035)), .015)
            for i in range(6):
                a = .15 + i * .21
                b = V3(.52 + .30 * math.sin(a), .52 + .34 * math.cos(a), .12 + .02 * (i % 2))
                d = smin(d, np.maximum(kapsel(p, V3(.50, .36, .12), b, .020, .050), np.abs(p[:, 2] - .12) - .035), .015)
        return np.minimum(d, kasten(p, V3(0, .004, .0), (.74, .016, .20), .004))


class Loewenmaske:
    """Löwenkopf als Schlussstein; Rückseite bei z = 0"""

    def __init__(self):
        self.lo, self.hi = V3(-.62, -.04, -.52), V3(.62, 1.06, .06)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = ell(p, V3(0, .56, -.12), V3(.24, .30, .24))
        d = smin(d, ell(p, V3(0, .44, -.33), V3(.115, .10, .13)), .05)
        d = smin(d, kapsel(p, V3(0, .68, -.31), V3(0, .50, -.44), .055, .060), .03)
        d = smin(d, ell(p, V3(0, .485, -.465), V3(.060, .036, .030)), .012)
        d = smin(d, ell(m, V3(.060, .405, -.42), V3(.066, .050, .050)), .015)
        d = smin(d, ell(p, V3(0, .315, -.36), V3(.062, .045, .055)), .02)
        d = smax(d, -kapsel(m, V3(0, .355, -.47), V3(.085, .345, -.40), .013), .012)
        d = smin(d, kapsel(m, V3(.055, .672, -.335), V3(.165, .705, -.250), .026, .022), .035)
        d = smax(d, -ell(m, V3(.105, .625, -.345), V3(.040, .022, .034)), .012)
        d = smin(d, ell(m, V3(.205, .800, -.12), V3(.065, .070, .040)), .02)
        a = np.arctan2(x, y - .52)
        r = np.hypot(x, (y - .52) * .92)
        # Mähne: zwei Lagen geschwungener Strähnen, unten länger
        rl = .43 + .07 * np.clip(.52 - y, -.3, .5) + .018 * np.sin(a * 9 + 1.3) + .012 * np.sin(a * 21)
        st = .55 * grat(a * 15 + 7 * r) + .45 * grat(a * 26 - 11 * r + 1)
        ma = np.maximum(r - rl, np.abs(z + .09 + .22 * np.clip(.42 - r, -.1, .3)) - .085 - .034 * st)
        d = smin(d, np.maximum(ma, .20 - r) * .8, .05)
        return np.maximum(d, z - .02)


class Saxonia(Heiliger):
    """vergoldete Turmfigur: Helm, Speer in der Rechten, hoher Schild mit Rautenkranz in der Linken"""

    def __init__(self):
        super().__init__(41, 1, kopf='', mantel=-1, armr=(V3(.20, .62, .0), V3(.235, .52, -.13)), arml=(V3(-.19, .63, -.02), V3(-.16, .60, -.16)), schritt=.07)
        self.lo, self.hi = V3(-.36, -.01, -.34), V3(.40, 1.12, .30)

    def __call__(self, p):
        d = Heiliger.__call__(self, p)
        d = smin(d, kopf_(p, V3(.018, .935, -.018), .10, .35, 0, 'helm', 1.0, 1.10), .010)
        d = np.minimum(d, kapsel(p, V3(.235, .03, -.20), V3(.250, 1.02, -.085), .011, .010))
        sp = p - V3(.252, 1.06, -.080)
        d = np.minimum(d, np.maximum(np.abs(sp[:, 0]) + .42 * np.abs(sp[:, 1]) - .024, np.abs(sp[:, 2]) - .008))
        q = rot_y(p - V3(-.125, .335, -.205), -.35)
        q = rot_z(q, .10)
        x, y = q[:, 0], q[:, 1]
        w = .135 * np.sqrt(np.clip((y + .30) / .34, 0, 1)) * np.where(y > .1, 1 - .12 * (y - .1) / .15, 1)
        z = q[:, 2] - 2.2 * x * x
        form = np.maximum(np.maximum(np.abs(x) - w, y - .255 - .3 * x * x), -.30 - y) * .8
        re = .0045 * np.sign(np.sin(y * 62)) * (np.abs(x) < w - .02) + .010 * (np.abs(x * .8 + y * .55 - .03) < .018)
        rand = .008 * ((np.abs(x) > w - .018) | (y > .24))
        return np.minimum(d, np.maximum(form, np.abs(z) - .012 - re - rand))


class Landeswappen:
    """großes sächsisches Wappen des Westgiebels: Schild mit Rautenkranz, zwei Löwen, Helmreihe, Spruchbänder, Orden; Rückseite z = 0"""

    def __init__(self):
        self.lo, self.hi = V3(-.44, -.02, -.24), V3(.44, 1.06, .05)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        ax = np.abs(x)
        m = np.stack([ax, y, z], 1)
        # Schild, unten in eine Spitze geschweift
        w = np.where(y > .40, .185, .185 * np.sqrt(np.clip((y - .305) / .095, 0, 1)))
        s = np.maximum(np.maximum(ax - w, y - .745), .30 - y)
        fel = .006 * np.sign(np.sin(x * 34)) * np.sign(np.sin((y - .3) * 30))
        ran = .010 * ((ax > w - .016) | (y > .728))
        d = np.maximum(s, np.abs(z + .035) - .042 - fel * (ax < w - .02) - ran)
        d = smin(d, np.maximum(np.abs(x * .75 + (y - .54) * .5) - .014, np.maximum(ax - .165, np.abs(z + .035) - .056)), .006)
        d = smin(d, ell(p, V3(0, .62, -.075), V3(.045, .055, .02)), .008)
        # Löwen als Schildhalter, aufgerichtet
        d = smin(d, kapsel(m, V3(.265, .42, -.05), V3(.245, .62, -.06), .050, .058), .02)
        d = smin(d, ell(m, V3(.235, .72, -.085), V3(.058, .066, .060)) - .009 * grat(70 * ax + 60 * y), .02)
        d = smin(d, ell(m, V3(.205, .715, -.135), V3(.030, .028, .036)), .015)
        d = smin(d, kapsel(m, V3(.255, .40, -.05), V3(.325, .30, -.06), .050, .036), .02)
        d = smin(d, kapsel(m, V3(.325, .30, -.06), V3(.285, .225, -.06), .032, .022), .015)
        d = smin(d, kapsel(m, V3(.235, .62, -.08), V3(.160, .66, -.105), .028, .020), .012)
        d = smin(d, kapsel(m, V3(.245, .56, -.08), V3(.165, .52, -.105), .026, .020), .012)
        T = [V3(.31, .36, -.03), V3(.375, .43, -.03), V3(.36, .53, -.03), V3(.395, .62, -.03)]
        for a, b in zip(T, T[1:]):
            d = smin(d, kapsel(m, a, b, .016, .014), .012)
        d = smin(d, ell(m, T[-1], V3(.028, .040, .024)), .012)
        # Helmreihe mit Helmzieren und Decken
        for i in range(-2, 3):
            c = V3(i * .092, .805 - .010 * abs(i), -.085)
            d = smin(d, ell(p, c, V3(.040, .050, .050)), .010)
            d = smin(d, np.maximum(kapsel(p, c + V3(0, .04, 0), c + V3(i * .012, .125, .01), .030, .042), np.abs(z + .075) - .030) - .006 * grat(120 * x + 40 * y), .012)
        d = smin(d, np.maximum(np.abs(y - .845 - .03 * np.sin(ax * 22)) - .050, np.maximum(ax - .30, np.abs(z + .03) - .030 - .010 * grat(48 * ax + 20 * y))), .02)
        # Spruchband, aufgerollte Enden, Fruchtgehänge, Orden
        by = .235 - .30 * ax * ax + .018 * np.sin(ax * 20)
        d = smin(d, np.maximum(np.abs(y - by) - .034, np.maximum(ax - .34, np.abs(z + .045 + .02 * np.sin(ax * 24)) - .016)), .008)
        for cx, cy, r in ((.355, .165, .050), (.315, .065, .036)):
            rr = np.hypot(ax - cx, y - cy)
            d = smin(d, np.maximum(np.abs(rr - r) - .014, np.abs(z + .05) - .040), .010)
        for i in range(6):
            t = i / 5
            d = smin(d, np.linalg.norm(m - V3(.31 - .20 * t, .155 - .065 * math.sin(t * math.pi), -.05), axis=1) - .032 - .006 * np.sin(ax * 150) * np.sin(y * 150), .010)
        st = np.hypot(x, y - .125)
        d = smin(d, np.maximum(st - .060 - .022 * np.cos(np.arctan2(x, y - .125) * 8), np.abs(z + .045) - .030), .010)
        d = smin(d, kapsel(m, V3(.02, .20, -.04), V3(.075, .03, -.04), .030, .022) - .005 * grat(130 * ax), .012)
        return np.maximum(d, z - .02)


class Trophaee:
    """Siegeszeichen: Harnisch mit Helm auf dem Pfahl, dahinter Fahnen und Lanzen, unten Schilde"""

    def __init__(self):
        self.lo, self.hi = V3(-.52, -.01, -.30), V3(.52, 1.10, .24)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = np.maximum(kasten(p, V3(0, .10, .0), (.20, .11, .13), .02), -y)
        r = np.hypot(x / 1.18, z / .92)
        yy = np.array([.18, .26, .36, .46, .58, .68, .74, .78])
        rr = np.array([.150, .135, .100, .112, .135, .125, .075, .045])
        d = smin(d, np.maximum((r - np.interp(y, yy, rr)) * .8, np.maximum(.20 - y, y - .78)), .015)
        for sx in (-1, 1):
            d = smin(d, ell(p, V3(sx * .062, .60, -.092), V3(.058, .044, .030)), .018)
        d = smin(d, np.maximum(np.abs(r - .150 - .02 * np.cos(np.arctan2(x, -z) * 12)) - .012, np.abs(y - .255) - .065), .012)       # Lederstreifen
        d = smin(d, ell(m, V3(.150, .690, .0), V3(.062, .056, .066)), .02)
        d = smin(d, kapsel(m, V3(.160, .66, 0), V3(.215, .50, -.02), .045, .034), .02)
        d = smin(d, kopf_(p, V3(0, .865, -.01), 0, .2, 0, 'kamm', 2.0, 1.25), .02)
        for i, a in enumerate((-.95, -.62, -.30, .34, .66, 1.0)):       # Lanzen und Fahnentücher
            s_, c_ = math.sin(a), math.cos(a)
            o = V3(s_ * .10, .34, .10)
            e = V3(s_ * .66 * .75, .34 + c_ * .70, .11)
            d = np.minimum(d, kapsel(p, o, e, .012, .010))
            d = smin(d, np.maximum(ell(p, e, V3(.020, .045, .012)), -1), .008)
            t = (p - o) @ (e - o) / ((e - o) @ (e - o))
            q = (x - o[0]) * c_ - (y - o[1]) * s_
            sg = 1 if a > 0 else -1
            tuch = np.maximum(np.maximum(.45 - t, t - .92), np.maximum(-q * sg - .01, q * sg - .16 - .03 * np.sin(t * 20 + i)))
            d = smin(d, np.maximum(tuch * .6, np.abs(z - .11 - .022 * np.sin(q * 60 + 5 * t)) - .014), .012)
        for sx in (-1, 1):
            c = V3(sx * .26, .20, -.09)
            q = rot_y(p - c, sx * .5)
            h = np.hypot(q[:, 0], q[:, 1] * .82)
            d = smin(d, np.maximum(h - .165, np.abs(q[:, 2] - 1.2 * h * h) - .016 - .008 * (np.abs(h - .145) < .02)), .010)
            d = smin(d, ell(q, V3(0, 0, -.015), V3(.045, .05, .03)), .01)
        return d



class Sitzfigur:
    """Sitzende auf einem Felsblock, Sitzhöhe etwa 0,36, Scheitel bei 1; bekleidet mit fallendem Rock oder als Akt mit Tuch"""

    def __init__(self, seed=0, nackt=False, haar='lang', armr=None, arml=None, neig=.3, dreh=0.0, roll=0.0, knie=(.0, .0), schleier=None, frau=True, lehne=0.0, fels=True):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 10)
        self.nackt, self.haar, self.neig, self.dreh, self.roll, self.knie, self.schleier, self.frau, self.lehne, self.fels = nackt, haar, neig, dreh, roll, knie, schleier, frau, lehne, fels
        self.r = armr or (V3(.21, .58, -.02), V3(.13, .47, -.20))
        self.l = arml or (V3(-.21, .58, -.02), V3(-.13, .47, -.20))
        self.lo, self.hi = V3(-.34, -.01, -.44), V3(.34, 1.06, .30)
        for a in (self.r, self.l) + ((self.schleier,) if schleier else ()):
            for q in a:
                self.lo, self.hi = np.minimum(self.lo, q - .09), np.maximum(self.hi, q + .09)

    def __call__(self, p):
        ph = self.ph
        be, br = V3(0, .43, .06), V3(0, .665, .05 + self.lehne * .3)
        d = ell(p, be, V3(.125, .095, .105))
        d = smin(d, kapsel(p, be + V3(0, .04, 0), br - V3(0, .06, 0), .088, .092), .05)
        d = smin(d, ell(p, br, V3(.118, .108, .082)), .04)
        d = smin(d, kapsel(p, br + V3(-.105, .078, .01), br + V3(.105, .078, .01), .044), .04)
        for sx in (-1, 1):
            if self.frau:
                d = smin(d, ell(p, br + V3(sx * .050, .012, -.072), V3(.042, .042, .038)), .018)
            else:
                d = smin(d, ell(p, br + V3(sx * .052, .034, -.062), V3(.056, .040, .026)), .016)
                d = smin(d, ell(p, V3(sx * .028, .565, -.028), V3(.026, .075, .020)), .014)
        if not self.nackt:
            d = d - (grat(p[:, 0] * 72 + 26 * np.abs(p[:, 0]) * (p[:, 1] - .5) * 10 + ph[0]) * .5 + grat(p[:, 0] * 41 - 18 * p[:, 1] + ph[1]) * .5) * .007
            d = smin(d, np.maximum(np.abs(np.hypot(p[:, 0] / 1.12, (p[:, 2] - .055)) - .098) - .010, np.abs(p[:, 1] - .555) - .012), .012)
        stoff = np.full(len(p), 9.0)
        for sx, kv in ((1, self.knie[0]), (-1, self.knie[1])):
            hu, kn = V3(sx * .068, .43, .02), V3(sx * .100, .435 + kv * .5, -.235 + abs(kv) * .10)
            fu = V3(sx * .085, .050 + max(0, kv) * .5, -.275 - kv * .30)
            g = .0 if self.nackt else .016
            d = smin(d, kapsel(p, hu, kn, .082 + g, .058 + g), .035)
            d = smin(d, kapsel(p, kn, fu, .053 + g * .6, .030), .022)
            d = smin(d, ell(p, kn * .62 + fu * .38 + V3(0, 0, .018), V3(.044, .080, .042)), .02)
            d = smin(d, ell(p, fu + V3(0, -.020, -.045), V3(.032, .024, .070)), .014)
        if not self.nackt:
            # Rock: fällt von den Knien in Röhrenfalten bis auf den Sockel, zwischen den Knien hängt er durch
            f = (grat(p[:, 0] * 62 + 7 * p[:, 1] + ph[2]) * .55 + grat(p[:, 0] * 37 - 9 * p[:, 1] + ph[3]) * .45) * .015
            zv = -.255 - .05 * (.43 - p[:, 1]) - .05 * np.cos(p[:, 0] * 14)
            stoff = np.maximum(np.maximum(zv - p[:, 2], p[:, 2] - .02), np.maximum(np.abs(p[:, 0]) - .165 - .06 * (.43 - p[:, 1]), np.maximum(p[:, 1] - .44, .035 - p[:, 1]))) - f
            d = smin(d, stoff, .035)
            quer = grat(p[:, 1] * 52 - 60 * np.abs(p[:, 0]) + 12 * p[:, 2] + ph[4]) * .008
            d = smin(d, kapsel(p, V3(-.10, .47, -.20), V3(.10, .47, -.20), .040, .040) - quer, .04)
        else:
            f = grat(p[:, 0] * 90 + 30 * p[:, 1] + ph[2]) * .006
            d = smin(d, np.maximum(np.maximum(np.abs(p[:, 2] + .06) - .16, np.abs(p[:, 0] - .01) - .115), np.abs(p[:, 1] - .475 - .05 * np.cos(p[:, 0] * 22)) - .040) - f, .025)
            d = smin(d, kapsel(p, V3(.02, .44, -.17), V3(.0, .20, -.19), .060, .030) - f, .03)
        for sx, (el, ha) in ((1, self.r), (-1, self.l)):
            sh = br + V3(sx * .132, .072, .012)
            d = smin(d, ell(p, sh, V3(.052, .054, .052)), .022)
            d = smin(d, kapsel(p, sh, el, .046, .036), .02)
            if not self.nackt:
                d = smin(d, kapsel(p, sh, sh * .45 + el * .55, .056, .054) - grat(p[:, 1] * 80 + p[:, 0] * 60 + ph[5]) * .006, .02)
            d = smin(d, kapsel(p, el, ha, .036, .023), .014)
            d = smin(d, ell(p, ha + (ha - el) * .12, V3(.030, .032, .026)), .012)
        hals = br + V3(0, .10, 0)
        ko = V3(-self.roll * .05, .900 - .02 * self.neig, .03 + self.lehne * .4 - .09 * self.neig)
        d = smin(d, kapsel(p, hals, ko - V3(0, .03, 0), .044, .038), .025)
        d = smin(d, kopf_(p, ko, self.neig, self.dreh, self.roll, self.haar, ph[6], 1.16), .012)
        if self.schleier:
            # Schleier: über den Scheitel gelegt, hinten herab, eine Bahn über den Arm
            h = p - ko
            kl = np.maximum(ell(h, V3(0, .012, .020), V3(.082, .088, .090)) - .004 * grat(h[:, 0] * 60 + ph[7]), -(h[:, 2] + .012 + .55 * np.maximum(0, h[:, 1] - .01) - .25 * np.maximum(0, -h[:, 1])))
            # Seitenbahnen neben den Wangen bis auf die Schultern
            for sx in (-1, 1):
                kl = smin(kl, kapsel(h, V3(sx * .070, .0, .012), V3(sx * .105, -.17, .035), .020, .034), .02)
            f = grat(p[:, 1] * 44 + p[:, 0] * 50 + ph[7]) * .008
            ru = np.maximum(np.maximum(np.abs(p[:, 2] - .135 - .25 * (.75 - p[:, 1]) * .4) - .020, np.abs(p[:, 0]) - .13 - .10 * (.95 - p[:, 1])), np.maximum(p[:, 1] - .93, .02 - p[:, 1])) - f
            d = np.minimum(d, smin(kl, ru, .03))
            a, b, c = ko + V3(.07, .04, .03), self.schleier[0], self.schleier[1]
            f2 = grat(p[:, 0] * 95 + p[:, 2] * 60 + 10 * p[:, 1] + ph[8]) * .006
            d = smin(d, smin(kapsel(p, a, b, .026, .042), kapsel(p, b, c, .050, .026), .03) * .8 - f2, .025)
        if self.fels:
            r = .012 * np.sin(p[:, 0] * 31 + ph[9]) * np.sin(p[:, 1] * 27) + .010 * np.sin(p[:, 2] * 40 + 9 * p[:, 1])
            d = np.minimum(d, kasten(p, V3(0, .18, .09), (.17, .185, .15), .04) - r)
        return d


class Kranz:
    """Blätterkranz als Ring aus kleinen Ellipsen, dazu frei gesetzte Kugeln (Früchte) und Stäbe"""

    def __init__(self, c=None, r=.075, ax=0, kugeln=(), staebe=()):
        self.c, self.r, self.ax, self.k, self.s = c, r, ax, kugeln, staebe
        P = ([c] if c is not None else []) + [V3(*q[0]) for q in kugeln] + [V3(*q[i]) for q in staebe for i in (0, 1)]
        self.lo, self.hi = np.min(P, 0) - .16, np.max(P, 0) + .16

    def __call__(self, p):
        d = np.full(len(p), 9.0)
        if self.c is not None:
            q = rot_y(p - self.c, self.ax)
            th = np.arctan2(q[:, 1], q[:, 0])
            d = np.hypot(np.hypot(q[:, 0], q[:, 1]) - self.r, q[:, 2]) - .016 - .012 * np.sin(th * 13) * np.sin(q[:, 2] * 90 + th * 5)
        for c, r in self.k:
            d = smin(d, ell(p, V3(*c), V3(r, r, r)), .008)
        for a, b, r in self.s:
            d = np.minimum(d, kapsel(p, V3(*a), V3(*b), r))
        return d


class Zweig:
    """Palmwedel oder Lorbeerzweig: Rippe mit schräg gestellten Fiedern in einer leicht gewölbten Ebene"""

    def __init__(self, a, b, breit=.07, n=14, quer=V3(1, 0, 0), biegung=.04):
        self.a, self.b, self.br, self.n, self.bi = a, b, breit, n, biegung
        e = b - a
        self.L = np.linalg.norm(e)
        self.e = e / self.L
        q = quer - self.e * (quer @ self.e)
        self.q = q / np.linalg.norm(q)
        self.m = np.cross(self.e, self.q)
        r = breit + biegung + .03
        self.lo, self.hi = np.minimum(a, b) - r, np.maximum(a, b) + r

    def __call__(self, p):
        r = p - self.a
        u = r @ self.e / self.L
        v = r @ self.q - self.bi * np.sin(np.clip(u, 0, 1) * math.pi)
        w = r @ self.m + 1.6 * v * v / max(self.br, .02) * .4
        uu = np.clip(u, 0, 1)
        b = self.br * np.sin(np.clip(uu * .9 + .08, 0, 1) * math.pi) ** .6
        fieder = grat((uu * self.n - np.abs(v) / self.br * 1.6) * 2 * math.pi)
        d = np.maximum(np.abs(v) - b * (.86 + .14 * fieder), np.abs(w) - .009 - .006 * fieder)
        d = np.maximum(d, np.maximum(-u, u - 1) * self.L) * .8
        return np.minimum(d, kapsel(p, self.a, self.a + self.e * self.L * .9 + self.q * self.bi * .3, .010, .006))


class Schwert:
    """breite Klinge mit Parierstange und Knauf; a = Knauf, b = Spitze"""

    def __init__(self, a, b, breit=.024, quer=V3(1, 0, 0)):
        self.a, self.b, self.br = a, b, breit
        e = b - a
        self.L = np.linalg.norm(e)
        self.e = e / self.L
        q = quer - self.e * (quer @ self.e)
        self.q = q / np.linalg.norm(q)
        self.m = np.cross(self.e, self.q)
        self.lo, self.hi = np.minimum(a, b) - .12, np.maximum(a, b) + .12

    def __call__(self, p):
        r = p - self.a
        u, v, w = r @ self.e, r @ self.q, r @ self.m
        b = self.br * np.clip((self.L - u) / .06, 0, 1) ** .7
        d = np.maximum(np.maximum(np.abs(v) - b, np.abs(w) - .010 + .006 * np.abs(v) / self.br), np.maximum(.13 - u, u - self.L))
        g = self.a
        d = np.minimum(d, kapsel(p, g, g + self.e * .13, .013, .015))
        d = np.minimum(d, ell(p, g, V3(.022, .022, .022)))
        return np.minimum(d, kapsel(p, g + self.e * .13 - self.q * .075, g + self.e * .13 + self.q * .075, .012, .014))


class Wehtuch:
    """Tuchbahn zwischen drei Punkten, in Falten durchhängend"""

    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c
        P = np.array([a, b, c])
        self.lo, self.hi = P.min(0) - .10, P.max(0) + .10

    def __call__(self, p):
        a, u, v = self.a, self.b - self.a, self.c - self.a
        n = np.cross(u, v)
        n = n / np.linalg.norm(n)
        M = np.linalg.inv(np.stack([u, v, n], 1))
        q = (p - a) @ M.T
        x, y = q[:, 0], q[:, 1]
        f = grat(x * 26 - 8 * y) * .012 * np.clip(x + y, 0, 1)
        kante = np.maximum(np.maximum(-x, -y), x + y - 1) * .16
        return smax(np.abs(q[:, 2] - f) - .010, kante, .01)


class Haarkranz:
    """Laub um den Scheitel"""

    def __init__(self):
        self.lo, self.hi = V3(-.12, -.06, -.12), V3(.12, .08, .12)

    def __call__(self, p):
        th = np.arctan2(p[:, 2], p[:, 0])
        q = p[:, 1] - .30 * p[:, 2]
        return np.hypot(np.hypot(p[:, 0], p[:, 2]) - .066, q) - .017 - .013 * np.sin(th * 11 + 60 * q) * np.cos(q * 70)


class Fluegel:
    """Insektenflügel des Traumgotts: dünne Platten mit Adern"""

    def __init__(self):
        self.lo, self.hi = V3(-.02, .30, -.02), V3(.40, .80, .16)

    def __call__(self, p):
        q = rot_z(p - V3(.03, .52, .07), .62)
        z = np.abs(q[:, 2] - .25 * q[:, 0] ** 2) - .007 - .003 * grat(q[:, 1] * 120)
        return np.maximum(np.hypot((q[:, 0] - .17) / .19, q[:, 1] / .075) * .075 - .075, z)


class Gruppe:
    """mehrere Figuren auf einer Platte: [(Figur, (x, y, z), Drehung, Maßstab)]"""

    def __init__(self, teile, platte=(.42, .045, .40)):
        self.t, self.pl = teile, platte
        self.lo, self.hi = V3(-platte[0], -.01, -platte[2]), V3(platte[0], .1, platte[2])
        for f, o, a, s in teile:
            for i in range(8):
                e = np.array([[(f.lo, f.hi)[i >> k & 1][k] for k in range(3)]])
                q = rot_y(e, -a)[0] * s + V3(*o)
                self.lo, self.hi = np.minimum(self.lo, q), np.maximum(self.hi, q)

    def __call__(self, p):
        b = self.pl
        d = kasten(p, V3(0, b[1] / 2, 0), (b[0], b[1] / 2, b[2]), .006)
        for f, o, a, s in self.t:
            q = rot_y(p - V3(*o), a) / s
            nah = np.all((q > f.lo - .05) & (q < f.hi + .05), 1)
            e = np.full(len(p), 9.0)
            if nah.any():
                e[nah] = f(q[nah]) * s
            d = smin(d, e, .008)
        return d


def _tageszeiten():
    A, S = Akt, Sitzfigur
    kind = .62
    return {
        # Mutter Nacht mit Schleier, schlafender Knabe zu Füßen, geflügelter Traum an der Schulter
        'nacht': Gruppe([
            (S(71, haar='lang', neig=.55, roll=.25, armr=(V3(.27, .60, .02), V3(.33, .50, -.10)), arml=(V3(-.20, .56, -.06), V3(-.04, .44, -.22)), schleier=(V3(.27, .74, .04), V3(.37, .30, -.06))), (.02, .03, .06), .0, .92),
            (S(72, nackt=True, haar='locken', frau=False, neig=.45, roll=.5, armr=(V3(.20, .56, .02), V3(.17, .36, .02)), arml=(V3(-.15, .62, -.12), V3(-.02, .66, -.20)), knie=(.0, .22), fels=False), (.20, .045, -.16), .25, .60),
            (A(73, -1, armr=(V3(.12, .66, -.12), V3(.03, .84, -.12)), arml=(V3(-.17, .62, .02), V3(-.12, .48, -.08)), neig=.35, dreh=-.5, tuch=0), (-.29, .03, .08), -.55, .74),
            (Fluegel(), (-.33, .02, .16), 2.6, .74)]),
        # Abend: bekränzter Sänger im Sitzen, links stehendes Mädchen mit Geige, rechts Lautenspielerin
        'abend': Gruppe([
            (S(74, nackt=True, haar='bart', frau=False, neig=.55, roll=-.2, armr=(V3(.18, .56, -.03), V3(.12, .47, -.20)), arml=(V3(-.26, .66, -.12), V3(-.09, .745, -.175)), knie=(.06, -.02)), (.0, .06, .06), .1, .95),
            (H_(75, 1, kopf='locken', mantel=1), (.29, .03, .02), .35, .76),
            (S(76, haar='lang', neig=.2, dreh=.4, roll=.2, armr=(V3(.17, .56, -.10), V3(.02, .55, -.18)), arml=(V3(-.23, .60, -.08), V3(-.21, .78, -.14)), fels=True), (-.25, .02, -.05), -.35, .66),
            (Kranz(None, kugeln=(((-.215, .365, -.215), .060), ((-.24, .395, -.212), .050)), staebe=(((-.24, .39, -.235), (-.385, .56, -.19), .013), ((-.385, .56, -.19), (-.395, .585, -.16), .020))), (0, 0, 0), 0, 1.0),
            (Haarkranz(), (.012, .945, .040), 0, 1.0)]),
        # Mittag: stehender Jüngling hebt den Kranz, links greift ein Knabe danach, rechts sitzt der Gärtner mit Spaten
        'mittag': Gruppe([
            (A(77, 1, armr=(V3(.20, .93, -.02), V3(.17, 1.10, -.05)), arml=(V3(-.22, .66, -.02), V3(-.33, .70, -.12)), neig=.05, tuch=1), (.02, .03, .05), .0, .84),
            (A(78, -1, armr=(V3(.17, .62, -.02), V3(.12, .52, -.12)), arml=(V3(-.14, .97, -.03), V3(-.10, 1.14, -.04)), neig=-.25, dreh=-.3, tuch=0), (.29, .03, -.02), -.2, .64),
            (S(79, nackt=True, haar='helm', frau=False, neig=.15, dreh=.5, armr=(V3(.19, .55, -.06), V3(.12, .46, -.20)), arml=(V3(-.18, .60, -.04), V3(-.10, .50, -.22))), (-.28, .02, .03), -.25, .63),
            (Kranz(V3(.17, .985, .0), .060, .3, kugeln=(((-.28, .66, -.06), .030), ((-.31, .69, -.05), .026), ((-.25, .68, -.07), .026), ((-.29, .71, -.06), .022), ((-.33, .66, -.07), .022)), staebe=(((-.17, .36, -.12), (-.33, .05, -.22), .012),)), (0, 0, 0), 0, 1.0)]),
        # Morgen: schreitende Frau mit wehendem Tuch, zwei Kinder, das rechte gießt Tau aus der Kanne
        'morgen': Gruppe([
            (H_(80, -1, kopf='locken', mantel=1, armr=(V3(.21, .70, .0), V3(.31, .80, -.04)), arml=(V3(-.22, .80, .02), V3(-.10, .93, .0))), (.0, .03, .05), .0, .96),
            (S(81, nackt=True, haar='lang', frau=False, neig=.1, dreh=-.2, knie=(.0, .16)), (.27, .02, -.06), .2, .60),
            (H_(82, 1, kopf='locken', mantel=-1, armr=(V3(.17, .60, -.05), V3(.05, .52, -.16))), (-.28, .03, -.02), -.25, .70),
            (Wehtuch(V3(.30, .80, .0), V3(.12, .74, .06), V3(.10, .42, .10)), (0, 0, 0), 0, 1.0),
            (Kranz(None, kugeln=(((-.30, .37, -.17), .040),), staebe=(((-.30, .37, -.17), (-.19, .33, -.19), .018),)), (0, 0, 0), 0, 1.0)]),
    }


class Schwinge:
    """aufgerichteter Vogelflügel mit Federreihen, Wurzel am Schulterblatt"""

    def __init__(self, seite=1, wurzel=V3(.05, .72, .13), spitze=V3(.36, 1.36, .24), breit=.26):
        self.s = seite
        self.a = wurzel * V3(seite, 1, 1)
        self.b = spitze * V3(seite, 1, 1)
        self.br = breit
        self.lo, self.hi = np.minimum(self.a, self.b) - V3(.24, .30, .08), np.maximum(self.a, self.b) + V3(.24, .10, .08)

    def __call__(self, p):
        e = self.b - self.a
        L = np.linalg.norm(e)
        e = e / L
        n = np.cross(e, V3(self.s, -.25, -.35))
        n = n / np.linalg.norm(n)
        f = np.cross(n, e)
        f = f if f[0] * self.s > 0 else -f              # zeigt zur Hinterkante, also nach außen unten
        q = p - self.a
        u, v, w = q @ e / L, q @ f, q @ n
        uu = np.clip(u, 0, 1)
        vorn = -.05 * np.sin(uu * math.pi) - .012
        hinten = self.br * (1 - uu ** 2.6) * (.62 + .38 * uu) + .018
        feder = grat((v * 60 + uu * 16)) * .0045 + grat(uu * 34 - v * 40) * .003
        d = np.maximum(np.abs(w - .10 * uu * uu + .3 * np.maximum(v, 0) ** 2) - .017 * (1.25 - uu) - .011 - feder, np.maximum(vorn - v, v - hinten) * .8)
        d = np.maximum(d, np.maximum(-u - .04, u - 1) * L * .8)
        # Flügelbug: kräftiger Wulst an der Vorderkante
        return smin(d, kapsel(p, self.a, self.a + e * L * .62, .030, .014), .02)


class Kopfaufsatz:
    """Giebelakroterion: Frauenkopf mit Haube vor einem Palmettenfächer, seitlich eingerollte Voluten"""

    def __init__(self):
        self.lo, self.hi = V3(-.46, -.01, -.34), V3(.46, 1.02, .30)

    def __call__(self, p):
        d = kasten(p, V3(0, .06, 0), (.36, .06, .22), .02)
        d = smin(d, kapsel(p, V3(0, .08, 0), V3(0, .40, -.02), .20, .12), .06)
        for sx in (-1, 1):
            q = p - V3(sx * .27, .25, -.02)
            r = np.hypot(q[:, 0], q[:, 1])
            th = np.arctan2(q[:, 1], q[:, 0] * sx)
            rolle = np.maximum(np.abs(q[:, 2]) - .16 + .05 * grat(r * 42 + th), r - .135)
            d = smin(d, rolle, .03)
        # Fächer hinter dem Kopf
        q = p - V3(0, .50, .06)
        r = np.hypot(q[:, 0], q[:, 1])
        th = np.arctan2(q[:, 0], q[:, 1])
        rand = .40 + .035 * np.cos(th * 11)
        d = smin(d, np.maximum(np.maximum(r - rand, np.abs(q[:, 2]) - .06 - .018 * np.cos(th * 11)), -q[:, 1] - .20) * .8, .02)
        d = smin(d, kopf_(p, V3(0, .60, -.10), .05, 0, 0, 'lang', 1.3, 3.1), .03)
        return d


class Schildkartusche:
    """Rollwerkkartusche über der Inschrift der Akademie, schwarz; Schild, Krone und Quasten sind eine eigene vergoldete Figur"""

    def __init__(self, gold=False):
        self.g = gold
        self.lo, self.hi = V3(-.50, -.02, -.24), V3(.50, 1.02, .14)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        ax = np.abs(x)
        if self.g:
            d = ell(p, V3(0, .50, -.09), V3(.130, .165, .085))
            for sx in (-1, 1):
                d = np.minimum(d, kapsel(p, V3(sx * .355, .28, -.05), V3(sx * .355, .16, -.05), .018, .042) - grat(x * 190) * .004)
                d = np.minimum(d, ell(p, V3(sx * .355, .30, -.05), V3(.030, .026, .030)))
            # Krone: Reif, fünf Bügelblätter mit Kugeln, Kreuzkugel
            q = p - V3(0, .835, -.03)
            r = np.hypot(q[:, 0], q[:, 2])
            d = np.minimum(d, np.maximum(np.abs(r - .150) - .014, np.abs(q[:, 1]) - .026))
            for i in range(8):
                a = i * math.pi / 4
                c = V3(math.cos(a) * .165, .075, math.sin(a) * .165)
                d = np.minimum(d, ell(q, c, V3(.030, .050, .030)))
                d = np.minimum(d, kapsel(q, c + V3(0, .02, 0), V3(math.cos(a) * .07, .135, math.sin(a) * .07), .013))
            return np.minimum(d, ell(q, V3(0, .150, 0), V3(.030, .034, .030)))
        k = p - V3(0, .50, 0)
        r = np.hypot(k[:, 0] * 1.05, k[:, 1] * .92)
        th = np.arctan2(k[:, 1], ax)
        d = np.maximum(np.abs(k[:, 2]) - .055 - .02 * np.cos(r * 30), r - .285 - .035 * np.cos(th * 6))
        d = np.minimum(d, np.hypot(np.hypot(k[:, 0], k[:, 1] * .82) - .165, k[:, 2] + .06) - .026)
        for sx in (-1, 1):
            for cx, cy, rr in ((.27, .73, .105), (.31, .40, .10), (.17, .16, .085), (.12, .86, .07)):
                q = p - V3(sx * cx, cy, -.01)
                rq = np.hypot(q[:, 0], q[:, 1])
                t = np.arctan2(q[:, 1], q[:, 0] * sx)
                d = smin(d, np.maximum(rq - rr, np.abs(q[:, 2]) - .085 + .035 * grat(rq * 62 + t)), .02)
            # Tuchgehänge zu den Quasten
            d = smin(d, kapsel(p, V3(sx * .30, .66, -.04), V3(sx * .355, .33, -.04), .040, .022) - grat(y * 70) * .004, .03)
        d = smin(d, kapsel(p, V3(0, .02, -.02), V3(0, .22, -.02), .04, .09), .04)
        return d


class Rundschild:
    """gewölbter Rundschild mit Randwulst und Medusenhaupt, schräg vor der Figur abgestellt"""

    def __init__(self, c, r=.17, dreh=0.0, neig=0.0):
        self.c, self.r, self.dr, self.ne = c, r, dreh, neig
        self.lo, self.hi = c - r - .05, c + r + .05

    def __call__(self, p):
        q = rot_x(rot_y(p - self.c, self.dr), self.ne)
        l = np.hypot(q[:, 0], q[:, 1])
        z = q[:, 2] + .045 * (1 - (l / self.r) ** 2)
        d = np.maximum(l - self.r, np.abs(z) - .010) * .85
        d = np.minimum(d, np.hypot(l - self.r + .008, q[:, 2]) - .013)
        th = np.arctan2(q[:, 1], q[:, 0])
        d = smin(d, ell(q, V3(0, 0, -.050), V3(.040, .048, .034)) - .004 * np.sin(th * 9), .008)
        return d


class Gehrock:
    """Bürgerliche Standfigur des 19. Jahrhunderts im offenen Gehrock: Gottfried Semper setzt den linken Fuß auf ein Kapitell und
    hält einen halb entrollten Bauplan zwischen beiden Händen"""

    def __init__(self, seed=0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.lo, self.hi = V3(-.30, -.005, -.36), V3(.32, 1.03, .20)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Beine in langen Hosen, rechts Standbein, links hoch aufgesetzt
        f = grat(y * 60 + 14 * x + ph[0]) * .003
        d = kapsel(p, V3(.055, .50, .005), V3(.062, .28, -.012), .064, .047)
        d = smin(d, kapsel(p, V3(.062, .28, -.012), V3(.068, .05, .012), .047, .037), .02) - f
        d = smin(d, ell(p, V3(.075, .034, -.045), V3(.032, .024, .072)), .012)
        b = kapsel(p, V3(-.055, .50, -.01), V3(-.125, .485, -.205), .066, .053)
        b = smin(b, kapsel(p, V3(-.125, .485, -.205), V3(-.130, .265, -.170), .052, .039), .02) - f
        b = smin(b, ell(p, V3(-.135, .238, -.222), V3(.031, .024, .070)), .012)
        d = smin(d, b, .025)
        # Rumpf mit Weste
        rumpf = ell(p, V3(0, .665, -.006), V3(.098, .175, .078))
        rumpf = smin(rumpf, kapsel(p, V3(-.100, .785, .006), V3(.100, .785, .006), .050), .05)
        kn = np.abs((y * 34) % 1 - .5) * .029
        rumpf = np.minimum(rumpf, np.maximum(np.hypot(np.hypot(x - .004, kn) - 0, 0) - .006, np.abs(z + .082) - .008))
        d = smin(d, rumpf, .03)
        # Gehrock: Schale um Rumpf und Hüfte, vorn offen, zu den Knien hin ausgestellt
        u = np.clip((.66 - y) / .34, 0, 1)
        th = np.arctan2(x, -z)
        rx, rz = .118 + .046 * u, .096 + .050 * u
        fa = (grat(7 * th + ph[1] + 3 * u) * .6 + grat(12 * th + ph[2]) * .4) * .014 * u
        rr = (np.hypot(x / rx, (z - .012) / rz) - 1) * rz - fa
        sch = np.abs(rr) - .013
        offen = .030 + .075 * np.clip((.80 - y) / .5, 0, 1) - np.abs(x + .012)
        sch = smax(sch, np.where(z < 0, offen, -1), .008)
        sch = np.maximum(sch, np.maximum(.315 + .03 * np.sin(th) - y, y - .81))
        d = smin(d, sch, .010)
        # der linke Schoß liegt über dem gehobenen Schenkel
        d = smin(d, np.maximum(kapsel(p, V3(-.07, .50, .0), V3(-.125, .488, -.13), .078, .070) - grat(z * 70 + ph[3]) * .004, .40 - y), .02)
        # Revers
        for sx in (-1, 1):
            q = rot_z(p - V3(sx * .055, .735, -.086), sx * .28)
            d = np.minimum(d, kasten(q, V3(0, 0, 0), (.024, .085, .008), .004))
        d = np.minimum(d, ell(p, V3(.012, .846, -.056), V3(.030, .012, .014)))
        d = smin(d, kapsel(p, V3(0, .80, .0), V3(.004, .905, -.010), .040, .035), .02)
        # Ärmel und Hände: die Rechte hält unten die Rolle, die Linke das Blatt an der Hüfte
        ha_r, ha_l = V3(.205, .515, -.150), V3(-.055, .640, -.155)
        for a, e, h in ((V3(.112, .775, .004), V3(.190, .620, .010), ha_r), (V3(-.112, .775, .004), V3(-.198, .625, -.030), ha_l)):
            fa = grat(((p - a) @ (e - a)) * 380 + ph[4] + 3 * x) * .0035
            d = smin(d, kapsel(p, a, e, .050, .042) - fa, .025)
            d = smin(d, kapsel(p, e, e + (h - e) * .82, .042, .034) - fa, .012)
            d = smin(d, ell(p, h, V3(.024, .022, .026)), .010)
        # Plan: an der rechten Hand aufgerollt, dann als gewölbtes Blatt zur linken Hand
        t = np.clip((ha_r[0] + .01 - x) / .275, 0, 1)
        ym = ha_r[1] - .012 + .150 * t - .035 * np.sin(math.pi * t)
        zm = -.188 - .015 * np.sin(math.pi * t)
        v = (z - zm) * .52 + (y - ym) * .85
        q = np.abs((y - ym) * .52 - (z - zm) * .85) - .010
        d = np.minimum(d, np.maximum(np.maximum(q, np.abs(v) - .085), np.maximum(x - ha_r[0] - .02, ha_r[0] - .285 - x)))
        r = V3(ha_r[0] + .018, ha_r[1] - .008, -.185)
        d = np.minimum(d, kapsel(p, r + V3(0, .072, .045), r - V3(0, .072, .045), .017))
        # Kopf: seitlich gescheiteltes, über die Ohren fallendes Haar, Schnurrbart
        c = V3(.006, .945, -.022)
        d = smin(d, kopf_(p, c, .20, .35, 0, 'lang', ph[5], augen=.72), .010)
        h = rot_y(rot_x(p - c, .20), .35)
        for sx in (-1, 1):
            d = smin(d, ell(rot_z(h - V3(sx * .014, -.021, -.054), -sx * .45), V3(0, 0, 0), V3(.018, .0065, .009)), .004)
        d = smin(d, ell(h, V3(0, -.056, -.040), V3(.012, .015, .010)), .006)
        # Kapitell unter dem linken Fuß, Plinthe
        k = p - V3(-.135, 0, -.190)
        w = .078 + .030 * np.clip((k[:, 1] - .10) / .09, 0, 1) ** 2
        kap = np.maximum(np.maximum(np.abs(k[:, 0]), np.abs(k[:, 2])) - w, np.maximum(-k[:, 1], k[:, 1] - .19)) - .006 * grat(k[:, 0] * 85) * (np.abs(k[:, 1] - .10) < .07)
        kap = np.minimum(kap * .8, kasten(k, V3(0, .200, 0), (.118, .012, .118), .003))
        d = np.minimum(d, kap)
        return np.minimum(d, kasten(p, V3(-.03, .008, -.075), (.215, .013, .215), .004))


def kette(p, P, R, k=.0):
    """verschmolzene Kegelstümpfe entlang eines Linienzugs"""
    d = np.full(len(p), 9.0)
    for a, b, r0, r1 in zip(P, P[1:], R, R[1:]):
        e = kapsel(p, V3(*a), V3(*b), r0, r1)
        d = smin(d, e, k) if k else np.minimum(d, e)
    return d


def schnecke_(cx, cy, z, r0, r1, a0, a1, n=12):
    """Spirale in der Ansichtsebene: Punkte von außen nach innen"""
    t = np.linspace(0, 1, n)
    a, r = a0 + (a1 - a0) * t, r0 + (r1 - r0) * t
    return [(cx + q * math.cos(w), cy + q * math.sin(w), z) for q, w in zip(r, a)]


class Delphin:
    """Delphin mit aufgerolltem Leib und Muschelschweif, zwei Volutenarme und Blattflammen auf der Brunnenschale"""

    def __init__(self):
        self.lo, self.hi = V3(-.72, -.02, -.42), V3(.72, 1.06, .32)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = ell(p, V3(0, .10, .02), V3(.17, .17, .16)) - .006 * grat(np.arctan2(x, -z) * 9)
        # Unterlippe des Mauls: breites, gewelltes Blatt, aus dem der Strahl fällt
        d = smin(d, ell(p, V3(0, .355, -.10), V3(.22, .032, .20)) - .008 * grat(x * 40), .03)
        d = smin(d, ell(p, V3(0, .30, .03), V3(.17, .09, .15)), .04)
        for s in (-1, 1):
            q = p * V3(s, 1, 1)
            v = kette(q, schnecke_(.26, .165, -.06, .135, .022, 2.5, -7.2, 16), np.linspace(.050, .024, 16))
            v = np.minimum(v, kette(q, [(.15, .245, -.03), (.25, .325, -.05), (.38, .30, -.06), (.47, .20, -.04), (.60, .13, -.02), (.70, .16, .02)], [.05, .055, .05, .05, .06, .04]))
            d = smin(d, v - .005 * grat((q[:, 0] + q[:, 1]) * 48), .015)
            for i, (a, h) in enumerate(((.20, .20), (.55, .24), (.95, .20), (1.35, .13))):      # Blattflammen
                o = V3(.27, .40, .03)
                e = o + V3(math.sin(a) * h, math.cos(a) * h, -.02 * i)
                d = smin(d, kapsel(q, o, e, .040, .010), .014)
        # Leib: vom eingerollten Haupt im Bogen nach oben, am Ende der Fächerschweif über dem Knaben
        d = np.minimum(d, kette(p, schnecke_(-.10, .47, -.02, .115, .02, -1.2, 6.8, 15), np.linspace(.062, .030, 15)))
        leib = kette(p, [(-.03, .40, .04), (-.15, .52, .08), (-.18, .66, .09), (-.13, .80, .06), (-.075, .90, .02), (-.03, .955, -.02)], [.13, .115, .095, .070, .050, .034], .03)
        d = smin(d, leib - .004 * grat(y * 70 + x * 40), .03)
        for i in range(7):
            a = -1.15 + i * .42
            d = smin(d, kapsel(p, V3(-.03, .955, -.02), V3(-.03 + math.sin(a) * .115, .955 + math.cos(a) * .070, -.05), .016, .024), .010)
        return d


class Sphinx:
    """liegende Sphinx mit Frauenbüste und Kopfputz, Blick nach -z; kugel = rechte Vorderpranke auf einer Kugel"""

    def __init__(self, seed=0, kugel=True, dreh=.0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 6)
        self.k, self.dreh = kugel, dreh
        self.lo, self.hi = V3(-.26, -.01, -.60), V3(.26, .70, .56)

    def __call__(self, p):
        d = ell(p, V3(0, .165, .30), V3(.150, .165, .20))
        d = smin(d, kapsel(p, V3(0, .19, .22), V3(0, .22, -.10), .125, .105), .08)
        for s in (-1, 1):                                # Hinterläufe, Tatzen
            d = smin(d, ell(p, V3(s * .125, .13, .30), V3(.062, .125, .150)), .03)
            d = smin(d, kapsel(p, V3(s * .150, .05, .36), V3(s * .175, .038, .13), .045, .034), .02)
            d = smin(d, ell(p, V3(s * .178, .034, .10), V3(.040, .032, .055)), .012)
        d = smin(d, kette(p, [(.05, .10, .48), (.16, .05, .50), (.21, .045, .36), (.215, .05, .22), (.20, .10, .16)], [.028, .024, .022, .022, .034], .01), .012)
        # Büste
        br = V3(0, .36, -.18)
        d = smin(d, kapsel(p, V3(0, .20, -.10), br, .108, .096), .06)
        d = smin(d, ell(p, br, V3(.122, .105, .085)), .03)
        for s in (-1, 1):
            d = smin(d, ell(p, br + V3(s * .056, -.030, -.070), V3(.048, .046, .044)), .018)
            sh = br + V3(s * .128, .060, .0)
            d = smin(d, ell(p, sh, V3(.056, .056, .056)), .025)
            if s > 0 and self.k:
                e, h = V3(.175, .20, -.23), V3(.115, .235, -.42)
            else:
                e, h = V3(s * .165, .075, -.23), V3(s * .120, .045, -.50)
            d = smin(d, kapsel(p, sh, e, .052, .046), .02)
            d = smin(d, kapsel(p, e, h, .046, .036), .018)
            for q in (-.022, 0, .022):
                d = smin(d, ell(p, h + V3(q, -.004, -.040), V3(.015, .024, .034)), .008)
        if self.k:
            d = np.minimum(d, np.linalg.norm(p - V3(.105, .115, -.43), axis=1) - .100)
        c = V3(0, .555, -.200)
        d = smin(d, kapsel(p, br + V3(0, .08, 0), c - V3(0, .04, 0), .046, .042), .025)
        d = smin(d, kopf_(p, c, .05, self.dreh, 0, 'lang', self.ph[0], 1.32, augen=.8), .012)
        # gefältelter Kopfputz, fällt hinter den Ohren auf die Schultern
        h = rot_y(p - c, self.dreh)
        a = np.arctan2(h[:, 1], h[:, 0])
        put = np.maximum(np.abs(np.hypot(h[:, 0] / .98, h[:, 1] - .012) - .112) - .020, np.abs(h[:, 2] - .035) - .030) - .010 * grat(a * 13)
        put = np.maximum(put, -.055 - h[:, 1])
        d = np.minimum(d, put * .8)
        for s in (-1, 1):
            d = smin(d, kapsel(h, V3(s * .100, -.04, .04), V3(s * .095, -.16, .02), .034, .026) - .004 * grat(h[:, 1] * 90), .01)
        # Decke auf dem Rücken
        f = grat(p[:, 2] * 60 + 20 * p[:, 0] + self.ph[1]) * .006
        d = smin(d, np.maximum(kapsel(p, V3(0, .20, .16), V3(0, .23, -.04), .140, .122) - f, .12 - p[:, 1]), .02)
        r = .010 * np.sin(p[:, 0] * 31) * np.sin(p[:, 2] * 27)
        return np.minimum(d, kasten(p, V3(0, .012, -.02), (.235, .022, .52), .012) - r)


class Profilbild:
    """Bildnis Johann Friedrich Böttgers im Profil als flaches Relief, Blick nach rechts vom Betrachter (-x)"""

    def __init__(self):
        self.lo, self.hi = V3(-.42, -.02, -.16), V3(.42, 1.02, .06)

    def __call__(self, p):
        q = p * V3(-1, 1, 2.4)
        k = ell(q, V3(.02, .70, 0), V3(.150, .185, .16))
        k = smin(k, ell(q, V3(.115, .60, 0), V3(.080, .100, .12)), .05)
        k = smin(k, kapsel(q, V3(.150, .735, 0), V3(.205, .665, 0), .022, .032), .02)      # Nase
        for y, r in ((.612, .022), (.585, .024), (.525, .036)):                          # Lippen, Kinn
            k = smin(k, ell(q, V3(.168, y, 0), V3(r * 1.3, r * .8, .09)), .012)
        k = smin(k, ell(q, V3(.135, .755, 0), V3(.060, .022, .15)), .015)
        k = smin(k, kapsel(q, V3(.0, .56, 0), V3(-.03, .36, 0), .085, .11), .05)
        rng = np.random.default_rng(3)
        for i in range(26):                              # Lockenperücke
            a, r = rng.uniform(.9, 4.1), rng.uniform(.10, .21)
            c = V3(-.03 + r * math.cos(a) * 1.0, .74 + r * math.sin(a) * 1.15, rng.uniform(-.10, -.02))
            k = smin(k, np.linalg.norm(q - c, axis=1) - rng.uniform(.034, .050), .008)
        for i in range(9):
            c = V3(-.15 + .02 * math.sin(i * 2.1), .56 - i * .030, -.04)
            k = smin(k, np.linalg.norm(q - c, axis=1) - .048, .008)
        f = grat(q[:, 0] * 26 + 22 * q[:, 1]) * .014
        k = smin(k, np.maximum(ell(q, V3(-.03, .17, 0), V3(.30, .25, .20)) - f, -q[:, 1]), .03)
        return np.maximum(k * .55, p[:, 2] - .02)


class Posaune:
    """lange Fanfare mit Schalltrichter von a nach b"""

    def __init__(self, a, b, r=.013, trichter=.055):
        self.a, self.b, self.r, self.t = a, b, r, trichter
        self.lo, self.hi = np.minimum(a, b) - .08, np.maximum(a, b) + .08

    def __call__(self, p):
        e = self.b - self.a
        L = np.linalg.norm(e)
        e = e / L
        u = (p - self.a) @ e
        l = np.linalg.norm(p - self.a - u[:, None] * e, axis=1)
        s = np.clip(u / L, 0, 1)
        w = self.r + self.t * np.clip((s - .72) / .28, 0, 1) ** 2.2
        return np.maximum(l - w, np.maximum(-u, u - L)) * .8


from figuren import Heiliger as H_

NEU = {
    'trophaee': Trophaee(),
    'atlant_l': Akt(51, -1, arml=(V3(-.195, .635, -.015), V3(-.245, .455, -.02)), armr=(V3(.195, .655, -.06), V3(.035, .735, -.135)), neig=.62, roll=.05, tuch=1),
    'atlant_r': Akt(52, 1, armr=(V3(.195, .64, .02), V3(.235, .47, .04)), arml=(V3(-.185, .63, -.03), V3(-.015, .50, -.135)), neig=.30, roll=-.32, tuch=-1, haar='bart'),
    'juengling': Akt(53, 1, armr=(V3(.185, .90, -.02), V3(.115, 1.03, -.06)), arml=(V3(-.20, .64, .0), V3(-.225, .49, -.06)), neig=.05, tuch=1),
    'mars': Liegend(61, 1, 'kamm', True, 'waffen'),
    'demeter': Liegend(62, -1, 'lang', False, 'garbe'),
    'loewe': Loewenmaske(),
    'saxonia': Saxonia(),
    'landeswappen': Landeswappen(),
}
NEU.update(_tageszeiten())
_S = Sitzfigur
NEU.update({
    # vergoldete Genien der Eckpavillons: sitzend, Flügel steil aufgerichtet, eine Hand hält den Kranz empor
    'genius_a': Gruppe([(_S(90, armr=(V3(.24, .86, -.02), V3(.20, 1.06, -.06)), arml=(V3(-.21, .56, -.04), V3(-.12, .48, -.20)), neig=.05, dreh=.2, knie=(.0, .10)), (0, .02, 0), 0, .96),
                        (Schwinge(1), (0, 0, 0), 0, 1), (Schwinge(-1), (0, 0, 0), 0, 1), (Kranz(V3(.19, 1.10, -.06), .062), (0, 0, 0), 0, 1)], platte=(.26, .04, .32)),
    'genius_b': Gruppe([(_S(91, armr=(V3(.22, .60, -.04), V3(.15, .50, -.22)), arml=(V3(-.24, .84, -.04), V3(-.26, 1.04, -.12)), neig=.1, dreh=-.2, knie=(.10, .0)), (0, .02, 0), 0, .96),
                        (Schwinge(1), (0, 0, 0), 0, 1), (Schwinge(-1), (0, 0, 0), 0, 1),
                        (Kranz(None, staebe=(((-.26, .74, -.10), (-.27, 1.22, -.14), .014),), kugeln=(((-.27, 1.24, -.14), .035),)), (0, 0, 0), 0, 1)], platte=(.26, .04, .32)),
    # sitzende Flügelknaben auf den Gebälkblöcken des Mittelbaus
    'fluegelknabe_a': Gruppe([(_S(92, nackt=True, frau=False, haar='locken', neig=.35, dreh=.3, knie=(.05, -.02)), (0, .02, 0), 0, 1), (Schwinge(1, spitze=V3(.42, .98, .30), breit=.20), (0, 0, 0), 0, 1), (Schwinge(-1, spitze=V3(.42, .98, .30), breit=.20), (0, 0, 0), 0, 1)], platte=(.24, .04, .34)),
    'fluegelknabe_b': Gruppe([(_S(93, nackt=True, frau=False, haar='locken', neig=.5, dreh=-.4, roll=.15, knie=(-.02, .08), armr=(V3(.20, .60, -.10), V3(.06, .74, -.16))), (0, .02, 0), 0, 1), (Schwinge(1, spitze=V3(.42, .98, .30), breit=.20), (0, 0, 0), 0, 1), (Schwinge(-1, spitze=V3(.42, .98, .30), breit=.20), (0, 0, 0), 0, 1)], platte=(.24, .04, .34)),
    # Pallas Athene auf dem Kopfbau: Helm mit Busch, Speer in der Rechten, der Rundschild hängt hoch am linken Arm
    'athena': Gruppe([(H_(71, 1, kopf='helm', mantel=-1, armr=(V3(.23, .70, .0), V3(.30, .84, -.10)), arml=(V3(-.22, .66, -.02), V3(-.27, .76, -.12)), schritt=.07, dreh=.1), (0, .02, 0), 0, 1),
                      (Kranz(None, staebe=((V3(.285, .02, -.16), V3(.315, 1.26, -.06), .010),), kugeln=(((.316, 1.29, -.058), .020),)), (0, 0, 0), 0, 1),
                      (Rundschild(V3(-.30, .70, -.15), .20, .45, .10), (0, 0, 0), 0, 1)], platte=(.24, .04, .24)),
    # Begleiter der Athena: Phantasos als bärtiger Mann mit einer kleinen Figur in den Händen, Eros mit Schwingen
    'phantasos': Gruppe([(_S(96, nackt=True, frau=False, haar='bart', neig=.25, dreh=.35, knie=(.06, -.04), armr=(V3(.22, .60, -.04), V3(.17, .56, -.22)), arml=(V3(-.17, .60, -.10), V3(.06, .62, -.26))), (0, .02, 0), 0, 1),
                         (Kranz(None, staebe=(((.12, .56, -.28), (.12, .80, -.29), .030),), kugeln=(((.12, .84, -.29), .032), ((.12, .70, -.29), .040))), (0, 0, 0), 0, 1)], platte=(.24, .04, .34)),
    'eros': Gruppe([(_S(97, nackt=True, frau=False, haar='locken', neig=.15, dreh=-.35, lehne=.1, knie=(-.04, .07), armr=(V3(.22, .56, .02), V3(.20, .42, .06)), arml=(V3(-.21, .62, -.08), V3(-.20, .50, -.24))), (0, .02, 0), 0, 1),
                    (Schwinge(1, spitze=V3(.40, 1.06, .30), breit=.22), (0, 0, 0), 0, 1), (Schwinge(-1, spitze=V3(.40, 1.06, .30), breit=.22), (0, 0, 0), 0, 1)], platte=(.24, .04, .34)),
    # Fama auf der Glaskuppel: im Lauf auf der Kugel, steile Schwingen, Fanfare in der Rechten, Kranz in der Linken
    'fama': Gruppe([(H_(72, 1, kopf='locken', mantel=1, armr=(V3(.215, .84, -.05), V3(.235, 1.00, -.16)), arml=(V3(-.225, .69, -.06), V3(-.36, .60, -.17)), schritt=.16, dreh=-.2), (0, .0, 0), 0, 1),
                    (Schwinge(1, spitze=V3(.40, 1.38, .30), breit=.24), (0, 0, 0), 0, 1), (Schwinge(-1, spitze=V3(.40, 1.38, .30), breit=.24), (0, 0, 0), 0, 1),
                    (Posaune(V3(.10, .93, -.10), V3(.40, 1.24, -.34)), (0, 0, 0), 0, 1), (Kranz(V3(-.40, .57, -.20), .070), (0, 0, 0), 0, 1)], platte=(.07, .02, .07)),
    'semper': Gehrock(101),
    'delphinknabe': Gruppe([(Delphin(), (0, 0, 0), 0, 1.0),
                            (Sitzfigur(111, nackt=True, haar='locken', frau=False, neig=.75, dreh=-.45, roll=-.15, armr=(V3(.20, .60, -.10), V3(-.02, .66, -.16)), arml=(V3(-.22, .60, -.04), V3(-.14, .76, -.06)), knie=(-.04, .10), fels=False), (.035, .315, -.03), -.35, .60)], platte=(.12, .02, .10)),
    'sphinx_a': Gruppe([(Sphinx(112, True, -.15), (0, 0, 0), 0, 1.0),
                        (Heiliger(113, 1, kopf='locken', mantel=1, arml=(V3(-.24, .82, -.02), V3(-.27, 1.02, -.05)), armr=(V3(.20, .62, -.02), V3(.12, .52, -.14))), (.165, .02, .06), 1.45, .82),
                        (Kranz(None, kugeln=tuple(((.105 + .010 * math.sin(i * 1.7) + .004 * i, .875 - i * .030, .285 + .010 * math.cos(i * 2.3)), .024 + .006 * math.sin(i * 2.9)) for i in range(18))), (0, 0, 0), 0, 1.0)], platte=(.235, .03, .54)),
    'sphinx_b': Gruppe([(Sphinx(114, False, .10), (0, 0, 0), 0, 1.0),
                        (Sitzfigur(115, nackt=True, haar='locken', frau=False, neig=.35, dreh=.3, armr=(V3(.21, .66, .02), V3(.24, .52, -.12)), arml=(V3(-.22, .58, -.02), V3(-.12, .47, -.20)), fels=False), (.075, .09, .06), 1.45, .84)], platte=(.235, .03, .54)),
    'boettger': Profilbild(),
    'kopfaufsatz': Kopfaufsatz(),
    'kartusche_ak': Schildkartusche(),
    'kartusche_gold': Schildkartusche(True),
    # Relieffiguren in den Bogenzwickeln des Portals: beugen sich zum Schlussstein
    'zwickel_l': Gruppe([(Akt(94, 1, armr=(V3(.20, .84, -.04), V3(.30, .93, -.06)), arml=(V3(-.18, .62, -.04), V3(-.10, .50, -.12)), neig=.35, roll=-.35, tuch=1, haar='lang'), (0, 0, 0), 0, 1), (Schwinge(-1, spitze=V3(.34, 1.02, .16), breit=.18), (0, 0, 0), 0, 1)], platte=(.10, .02, .10)),
    'zwickel_r': Gruppe([(Akt(95, -1, arml=(V3(-.20, .84, -.04), V3(-.30, .93, -.06)), armr=(V3(.18, .62, -.04), V3(.10, .50, -.12)), neig=.35, roll=.35, tuch=-1, haar='locken'), (0, 0, 0), 0, 1), (Schwinge(1, spitze=V3(.34, 1.02, .16), breit=.18), (0, 0, 0), 0, 1)], platte=(.10, .02, .10)),
})

class Lorbeerring:
    """dichter Lorbeerkranz mit umlaufenden Bandwicklungen, flach an der Wand; Außenradius 0,5, Mitte im Ursprung"""

    def __init__(self):
        self.lo, self.hi = V3(-.52, -.52, -.12), V3(.52, .52, .04)

    def __call__(self, p):
        th = np.arctan2(p[:, 1], p[:, 0])
        l = np.hypot(p[:, 0], p[:, 1]) - .415
        # beide Hälften wachsen von unten nach oben
        a = np.abs(((th + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi)
        ph = np.arctan2(p[:, 2] + .01, l)
        blatt = grat(a * 30 + 2.2 * np.cos(ph * 3)) * .5 + .5
        r = .046 + .030 * blatt
        d = (np.hypot(l, (p[:, 2] + .01) * 1.1) - r) * .62
        for m in (.0, 1.05, 2.1, math.pi):
            d = smin(d, np.maximum(np.hypot(l, p[:, 2] + .01) - .078, np.abs(a - m) * .415 - .022), .006)
        return np.maximum(d, p[:, 2] - .03)


# Bildwerke auf den Aufsätzen des Albertinums. Jede Figur ist ein eigenes Netz, weil eine ganze Gruppe im gemeinsamen
# Raster zu grob würde; zusammengesetzt werden sie in albertinumlib.gruppe.
NEU.update({
    # Saxonia: thronend mit Lorbeer im Haar, die Rechte schützend ausgestreckt, die Linke auf dem gesenkten Schwert
    'al_saxonia': Gruppe([(_S(120, haar='lang', neig=.12, dreh=.08, armr=(V3(.235, .675, -.03), V3(.385, .775, -.12)), arml=(V3(-.235, .575, -.03), V3(-.285, .605, -.165)), knie=(.05, -.02), schleier=(V3(.12, .76, .10), V3(.30, .46, .10), V3(.16, .10, .06))), (0, .02, 0), 0, 1),
                          (Haarkranz(), (0, .972, .035), 0, 1.0), (Wehtuch(V3(-.10, .76, .09), V3(-.27, .50, .10), V3(-.15, .10, .08)), (0, 0, 0), 0, 1),
                          (Schwert(V3(-.29, .675, -.175), V3(-.215, .035, -.27)), (0, 0, 0), 0, 1)], platte=(.32, .04, .36)),
    'al_putto_palme': Gruppe([(_S(121, nackt=True, frau=False, haar='locken', neig=.25, dreh=.45, armr=(V3(.21, .60, -.06), V3(.17, .50, -.22)), arml=(V3(-.20, .60, -.06), V3(-.02, .55, -.24)), knie=(.04, -.06)), (0, .02, 0), 0, 1),
                              (Zweig(V3(-.10, .30, -.27), V3(.36, .92, -.20), .105, 15, V3(.6, -.5, 0)), (0, 0, 0), 0, 1)], platte=(.26, .04, .34)),
    'al_putto_schild': Gruppe([(_S(122, nackt=True, frau=False, haar='locken', neig=.55, dreh=-.35, roll=.1, armr=(V3(.22, .62, -.06), V3(.26, .72, -.20)), arml=(V3(-.21, .56, -.06), V3(-.10, .44, -.24)), knie=(-.06, .05)), (0, .02, 0), 0, 1),
                               (Rundschild(V3(.27, .47, -.22), .27, .25, .16), (0, 0, 0), 0, 1), (Kranz(V3(.25, .80, -.20), .13), (0, 0, 0), 0, 1)], platte=(.30, .04, .34)),
    # Genius über der Stadtseite: Jüngling mit Schwingen, die Linke hebt einen Zweig, der Mantel fällt hinter ihm herab
    'al_genius_stadt': Gruppe([(Akt(123, 1, arml=(V3(-.225, .93, -.02), V3(-.30, 1.10, -.05)), armr=(V3(.195, .64, .0), V3(.155, .60, -.16)), neig=.08, dreh=.25, tuch=1, haar='lang', schurz=True), (0, .02, 0), 0, 1),
                               (Schwinge(1, wurzel=V3(.06, .74, .10), spitze=V3(.50, 1.00, .20), breit=.20), (0, 0, 0), 0, 1), (Schwinge(-1, wurzel=V3(.06, .74, .10), spitze=V3(.50, 1.02, .20), breit=.20), (0, 0, 0), 0, 1),
                               (Wehtuch(V3(.12, .80, .08), V3(.24, .52, .10), V3(.10, .06, .12)), (0, 0, 0), 0, 1), (Wehtuch(V3(-.12, .80, .08), V3(-.29, .74, .06), V3(-.12, .08, .12)), (0, 0, 0), 0, 1),
                               (Zweig(V3(-.29, 1.08, -.05), V3(-.12, 1.27, -.08), .045, 7), (0, 0, 0), 0, 1), (Zweig(V3(.14, .59, -.17), V3(.33, .62, -.20), .035, 6, V3(0, 1, 0)), (0, 0, 0), 0, 1)], platte=(.20, .04, .20)),
    'al_sitzende_a': Gruppe([(_S(124, haar='lang', neig=.45, dreh=-.35, armr=(V3(.21, .57, -.04), V3(.08, .60, -.20)), arml=(V3(-.21, .56, -.04), V3(-.06, .50, -.24)), knie=(.02, .05), lehne=.10), (0, .02, 0), 0, 1)], platte=(.30, .04, .36)),
    'al_sitzende_b': Gruppe([(_S(125, haar='lang', neig=.35, dreh=.4, armr=(V3(.22, .56, .0), V3(.17, .46, -.18)), arml=(V3(-.20, .58, -.06), V3(-.07, .66, -.18)), knie=(.06, .0), lehne=.12), (0, .02, 0), 0, 1), (Haarkranz(), (0, .965, .035), 0, .95),
                             (Zweig(V3(.17, .40, -.20), V3(.20, .95, -.16), .05, 9), (0, 0, 0), 0, 1)], platte=(.30, .04, .36)),
    # Genius über der Terrasse: bekleidet im Schritt, die Rechte steil erhoben
    'al_genius_elbe': Gruppe([(H_(126, 1, kopf='locken', mantel=1, armr=(V3(.20, .95, -.02), V3(.205, 1.15, -.05)), arml=(V3(-.225, .66, -.05), V3(-.30, .60, -.19)), schritt=.13, dreh=-.15), (0, .02, 0), 0, 1), (Haarkranz(), (0, .975, .012), 0, .95),
                              (Schwinge(1, wurzel=V3(.06, .74, .10), spitze=V3(.56, 1.02, .26), breit=.23), (0, 0, 0), 0, 1), (Schwinge(-1, wurzel=V3(.06, .74, .10), spitze=V3(.56, 1.02, .26), breit=.23), (0, 0, 0), 0, 1),
                              (Kranz(None, kugeln=(((.206, 1.19, -.055), .024), ((.206, 1.225, -.055), .016))), (0, 0, 0), 0, 1), (Kranz(V3(-.33, .58, -.22), .060), (0, 0, 0), 0, 1)], platte=(.20, .04, .20)),
    'al_begleiter_a': Gruppe([(Akt(127, 1, armr=(V3(.19, .66, -.05), V3(.09, .62, -.19)), arml=(V3(-.20, .64, .0), V3(-.17, .48, -.10)), neig=.45, dreh=-.4, tuch=1, haar='locken'), (0, .02, 0), 0, 1)], platte=(.20, .04, .20)),
    'al_begleiter_b': Gruppe([(Akt(128, -1, arml=(V3(-.195, .66, -.05), V3(-.06, .66, -.18)), armr=(V3(.20, .64, .02), V3(.22, .47, -.02)), neig=.15, dreh=.35, tuch=-1, haar='bart'), (0, .02, 0), 0, 1)], platte=(.20, .04, .20)),
    'al_lorbeer': Lorbeerring(),
})


# ---------------------------------------------------------------- Denkmal Friedrich August des Gerechten (Schloßplatz)
class Koenig:
    """König im Krönungsmantel auf dem Thron, 1 = Standfläche bis Scheitel: rechter Fuß zurückgesetzt, linker vorgestreckt, die Rechte hält das
    Zepter auf dem Schenkel, die Linke liegt auf dem hochkant gestellten Gesetzbuch. Thronlehne und Seitenwände kommen aus dem Bauwerk"""

    def __init__(self, seed=0):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 14)
        self.lo, self.hi = V3(-.40, -.01, -.64), V3(.40, 1.04, .36)

    def _loewe(self, p, sx):
        """geflügelter Löwe als Armstütze"""
        q = p * V3(sx, 1, 1) - V3(.232, 0, 0)
        d = kapsel(q, V3(0, .27, -.055), V3(0, .15, -.100), .052, .040)
        d = smin(d, kapsel(q, V3(0, .20, -.10), V3(.004, .035, -.128), .030, .021), .02)
        d = smin(d, ell(q, V3(0, .022, -.148), V3(.030, .022, .042)), .012)
        h = q - V3(0, .325, -.125)
        th = np.arctan2(h[:, 0], h[:, 1])
        k = ell(h, V3(0, 0, .012), V3(.052, .060, .050)) - .007 * grat(th * 11 + h[:, 2] * 40)
        k = smin(k, ell(h, V3(0, -.012, -.040), V3(.026, .026, .030)), .012)
        k = smax(k, -ell(h, V3(0, -.030, -.066), V3(.016, .008, .014)), .005)
        d = smin(d, k, .015)
        # Flügel legt sich an die Seitenwand des Throns
        u, v = q[:, 2] + .09, q[:, 1] - .20
        r = np.hypot(u - .03, v * .9 - .05)
        fl = np.maximum(np.maximum(r - .150, .02 - u), np.maximum(np.abs(q[:, 0] + .006) - .016, .06 - v * 1.2 - u * .7))
        fl = fl - .006 * grat(np.arctan2(v + .10, u) * 34) - .003 * grat(r * 150)
        return smin(d, fl, .012)

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Rumpf
        d = ell(p, V3(0, .50, .085), V3(.130, .110, .110))
        d = smin(d, kapsel(p, V3(0, .52, .085), V3(0, .64, .075), .100, .105), .05)
        d = smin(d, kapsel(p, V3(-.105, .725, .080), V3(.105, .725, .080), .052), .05)
        # Rock mit Gürtelschärpe, senkrechte Brustfalten
        d = d - (grat(x * 74 + 20 * np.abs(x) * (y - .5) * 10 + ph[0]) * .5 + grat(x * 43 - 14 * y + ph[1]) * .5) * .006
        d = smin(d, np.maximum(np.abs(np.hypot(x / 1.18, z - .082) - .108) - .010, np.abs(y - .545 - .10 * x) - .015) - .002 * grat(y * 300 + x * 30), .01)
        # Beine: rechts (vom König aus) steht senkrecht, links ist vorgestreckt
        hr, kr, fr = V3(.068, .43, .04), V3(.138, .468, -.205), V3(.150, .085, -.160)
        hl, kl, fl = V3(-.068, .43, .04), V3(-.098, .455, -.245), V3(-.040, .070, -.455)
        for h, k, f, w0, w1, am, n, o in ((hr, kr, fr, .074, .060, .010, 6, .4), (hl, kl, fl, .088, .092, .017, 7, 1.3)):
            d = smin(d, kapsel(p, h, k, .096, w0) - .006 * grat(((p - h) @ (k - h)) * 210 + 30 * x + o), .035)
            # Längsfalten laufen vom Knie zum Saum und werden nach unten tiefer; auf dem Schienbein liegt der Stoff glatt an
            e = (f - k) / np.linalg.norm(f - k)
            q = p - k
            u = np.clip(q @ e / np.linalg.norm(f - k), 0, 1)
            sx_ = q[:, 0] - (q @ e) * e[0]
            sz_ = q[:, 2] - (q @ e) * e[2]
            ph_ = np.arctan2(sx_, -sz_)
            fa = (grat(n * ph_ + 3.2 * np.sin(u * 2.2 + o) + ph[2]) * .6 + grat((n + 4) * ph_ - 4 * u + o) * .4) * am * (.25 + .75 * u) * (1 - .65 * np.exp(-(ph_ / .45) ** 2))
            d = smin(d, np.maximum(kapsel(p, k, f, w0, w1) - fa, .020 + .05 * (o < 1) - y), .026)
        # Untergewand fällt zwischen den Beinen bis auf die Platte
        t = np.clip(1 - y / .45, 0, 1.05)
        m = .5 - .5 * np.tanh((x - .055) * 20)
        zb = -.115 * (1 - m) - .435 * m
        f = (grat(x * 58 + 9 * y + 14 * t * (x + .1) + ph[3]) * .55 + grat(x * 33 - 11 * y + ph[4]) * .45) * (.012 + .018 * t)
        zf = -.215 + (zb + .215) * t ** 1.05 + .040 * np.sin(math.pi * np.clip((x + .06) / .20, 0, 1)) * (1 - .3 * t)
        br = .150 + .045 * t
        rock = np.maximum(np.maximum(zf - z, z - .05), np.maximum(np.abs(x + .008) - br, np.maximum(y - .455, .010 - y))) * .75 - f
        d = smin(d, rock, .028)
        # Stoff staut sich im Schoß in Querfalten
        quer = grat(y * 60 - 50 * np.abs(x - .02) + 14 * z + ph[5]) * .008
        d = smin(d, kapsel(p, V3(-.10, .485, -.19), V3(.10, .495, -.16), .040, .044) - quer, .04)
        # Mantelbahn fällt von der Brust über den Schoß zwischen die Knie
        for a, b, r0, r1 in ((V3(-.045, .640, -.050), V3(-.010, .500, -.150), .034, .046), (V3(-.010, .500, -.170), V3(.022, .300, -.285), .046, .036), (V3(.050, .505, -.150), V3(.062, .350, -.255), .036, .024)):
            d = smin(d, kapsel(p, a, b, r0, r1) - .009 * grat(x * 105 + 14 * y + ph[6]), .016)
        # Schuhe
        for f, r, w in ((V3(.152, .036, -.215), -.10, 0), (V3(-.036, .052, -.515), .24, .06)):
            q = rot_y(rot_x(p - f, r), w)
            s = smin(ell(q, V3(0, .004, .035), V3(.036, .034, .050)), ell(q, V3(0, -.006, -.030), V3(.031, .022, .062)), .02)
            s = np.minimum(s, np.maximum(ell(q, V3(0, 0, 0), V3(.036, .05, .096)), np.abs(q[:, 1] + .026) - .006))
            d = smin(d, s, .008)
        # Mantel: Schulterkragen, vorn quer über die Brust gezogen, zu beiden Seiten in schweren Bahnen herab
        q = p - V3(0, .655, .085)
        th = np.arctan2(q[:, 0], -q[:, 2])
        fm = grat(6 * th + 26 * q[:, 1] + ph[6]) * .5 + grat(11 * th - 9 * q[:, 1] + ph[7]) * .5
        kr_ = ell(q, V3(0, 0, 0), V3(.186, .150, .136)) - .019 * fm * np.clip((.13 - q[:, 1]) / .12, 0, 1)
        unten = np.where(q[:, 2] < 0, -.035 - .34 * q[:, 0] + .05 * np.cos(th * 2), -.22) - q[:, 1]
        d = smin(d, smax(kr_, unten, .012), .012)
        hang = grat(q[:, 1] * 46 + 30 * q[:, 0] + ph[8]) * .007
        d = smin(d, kapsel(p, V3(.125, .715, -.010), V3(-.150, .600, -.055), .030, .044) - hang, .02)
        ruecken = kasten(p, V3(0, .575, .195), (.120, .110, .012), .05) - .012 * grat(x * 62 + 6 * y + ph[9])
        d = smin(d, ruecken, .03)
        for sx, P in ((1, (V3(.170, .69, .07), V3(.268, .53, .06), V3(.298, .315, .045))), (-1, (V3(-.170, .70, .06), V3(-.300, .555, .055), V3(-.312, .250, .060)))):
            fb = (grat(z * 82 + 7 * y + ph[10]) * .6 + grat(z * 47 - 9 * y + 40 * x + ph[11]) * .4) * .013
            a = smin(kapsel(p, P[0], P[1], .055, .062), np.maximum(kasten(p, (P[1] + P[2]) / 2 + V3(0, 0, .02), (.028, abs(P[1][1] - P[2][1]) / 2 + .03, .085), .02), P[2][1] - .02 + .10 * (z - .05) - y), .04)
            d = smin(d, a - fb, .02)
        # Umlegekragen und Hals
        kg = np.maximum(np.abs(np.hypot(x / 1.05, z - .045 + .25 * (y - .78)) - .062 - .35 * (y - .765)) - .010, np.abs(y - .785 + .20 * (z - .04)) - .030)
        kg = np.maximum(kg, .016 + .5 * (y - .77) - np.abs(x) - 2 * np.maximum(z + .0, 0))
        d = smin(d, kg, .008)
        d = smin(d, kapsel(p, V3(0, .74, .055), V3(.008, .85, .005), .045, .042), .02)
        # Arme
        hd_r, hd_l = V3(.180, .575, -.135), V3(-.212, .640, -.125)
        for a, e, h, sx in ((V3(.150, .700, .070), V3(.218, .555, .035), hd_r, 1), (V3(-.150, .705, .070), V3(-.272, .590, .010), hd_l, -1)):
            fa = grat(((p - a) @ (e - a)) * 360 + ph[12] + 5 * x) * .004
            d = smin(d, kapsel(p, a, e, .056, .048) - fa, .02)
            d = smin(d, kapsel(p, e, e + (h - e) * .80, .046, .036) - fa, .014)
            u = e + (h - e) * .82
            d = np.minimum(d, np.maximum(kapsel(p, e, h, .043, .040), np.abs((p - u) @ ((h - e) / np.linalg.norm(h - e))) - .011))
            d = smin(d, ell(p, h, V3(.026, .022, .034)), .010)
            for i in range(4):
                o = h + V3((i - 1.5) * .0125, .000, -.026)
                d = smin(d, kapsel(p, o, o + V3(sx * -.004, -.020, -.014), .0078, .0065), .004)
        # Zepter mit Knauf
        a, b = V3(.232, .690, .175), V3(.150, .455, -.530)
        e = (b - a) / np.linalg.norm(b - a)
        u = (p - a) @ e
        d = np.minimum(d, kapsel(p, a, b, .0085, .0095) - .0025 * (np.abs(((u * 9) % 1) - .5) < .06))
        for c, r in ((b, .020), (b + e * .026, .013), (b - e * .030, .014), (a, .015), (a - e * .02, .009)):
            d = smin(d, ell(p, c, V3(r, r, r)), .004)
        # Gesetzbuch: Rücken mit Bünden nach vorn
        q = rot_x(p - V3(-.208, .500, -.120), -.05)
        bu = np.maximum(kasten(q, V3(0, 0, 0), (.034, .122, .078), .006), -kasten(q, V3(0, 0, .02), (.024, .13, .066), .002))
        bu = np.minimum(bu, kasten(q, V3(0, 0, .010), (.026, .113, .066), .002))
        bu = np.minimum(bu, np.maximum(kasten(q, V3(0, 0, -.004), (.037, .122, .078), .006), np.abs((q[:, 1] * 20) % 1 - .5) / 20 - .0045))
        d = np.minimum(d, bu)
        # Kopf: hohe Stirn, zurückgekämmtes Haar mit Seitenlocken, gebogene Nase
        c, gr = V3(.010, .908, -.020), 1.27
        d = smin(d, kopf_(p, c, .22, .06, 0, 'glatt', ph[13], gr, .9), .010)
        h = rot_y(rot_x(p - c, .22), .06) / gr
        lo = .0045 * np.sin(h[:, 0] * 120 + ph[0]) * np.sin(h[:, 1] * 130 + 60 * h[:, 2])
        haar = np.maximum(ell(h, V3(0, .008, .012), V3(.0535, .062, .059)), np.minimum(-(h[:, 2] + .002), .9) - .55 * np.maximum(h[:, 1] - .02, 0)) - lo
        for sx in (-1, 1):
            for i in range(3):
                haar = smin(haar, kapsel(h, V3(sx * .050, .016 - .019 * i, -.012 + .006 * i), V3(sx * .049, .014 - .019 * i, .022), .011) - lo * .4, .006)
            haar = smin(haar, ell(h, V3(sx * .0475, -.006, .000), V3(.006, .014, .010)), .003)
        haar = smin(haar, ell(h, V3(0, -.035, .046), V3(.030, .034, .022)) - lo, .012)
        d = smin(d, haar * gr, .006)
        d = smin(d, kapsel(h, V3(0, .012, -.052), V3(0, -.012, -.066), .0062, .0085) * gr, .006)
        # Löwen der Armstützen
        for sx in (-1, 1):
            d = np.minimum(d, self._loewe(p, sx))
        return d


class Gewandfigur:
    """Stehende Allegorie des Klassizismus: gegürteter Chiton mit tiefen Rockfalten, Mantel als Wulst um die Hüfte geschlungen, eine Bahn über
    den Arm. s Standbein, wickel Seite, zu der der Mantel hochgezogen ist (0 = ohne), kopf knoten/locken/schleier"""

    def __init__(self, seed=0, s=1, armr=None, arml=None, kopf='knoten', wickel=1, neig=.10, dreh=0.0, knie=.055, offen=(0, 0), bahn=True, diadem=False):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 14)
        self.s, self.kopf, self.w, self.neig, self.dreh, self.knie, self.offen, self.bahn, self.diadem = s, kopf, wickel, neig, dreh, knie, offen, bahn, diadem
        self.r = armr or (V3(.150, .640, .010), V3(.130, .520, -.090))
        self.l = arml or (V3(-.150, .640, .010), V3(-.130, .520, -.090))
        self.lo, self.hi = V3(-.21, -.005, -.24), V3(.21, 1.03, .20)
        for a in (self.r, self.l):
            for q in a:
                self.lo, self.hi = np.minimum(self.lo, q - .08), np.maximum(self.hi, q + .08)

    def __call__(self, p):
        s, ph, w = self.s, self.ph, self.w
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Schwerpunkt über dem Standbein, Schultern gegenläufig geneigt
        ax = s * .024 * np.sin(np.clip(y, 0, .85) / .85 * math.pi)
        cx = x - ax
        th = np.arctan2(cx, -z)
        be, br = V3(s * .024, .545, .0), V3(s * .010, .715, .004)
        d = ell(p, be, V3(.094, .080, .076))
        d = smin(d, kapsel(p, be + V3(0, .03, 0), br - V3(0, .03, 0), .062, .066), .05)
        d = smin(d, ell(p, br, V3(.084, .086, .064)), .03)
        for q in (-1, 1):
            d = smin(d, ell(p, br + V3(q * .037, .012, -.052), V3(.034, .034, .032)), .014)
            d = smin(d, kapsel(p, br + V3(q * .020, .118, .006), br + V3(q * .082, .094 - q * s * .006, .006), .026, .029), .022)
        # Chiton: feine Falten strahlen von den Schulterknöpfen aus und sammeln sich im Gürtel
        rad = np.clip((y - .640) / .12, 0, 1)
        fein = grat(cx * (120 - 40 * rad) + 5 * np.sin(y * 30 + ph[0]) + ph[1]) * .5 + grat(cx * 71 + 24 * (y - .7) * np.sign(cx) + ph[2]) * .5
        d = d - fein * .0055 * np.clip((.80 - y) / .05, 0, 1) * np.clip((y - .60) / .03, 0, 1)
        gu = np.hypot(np.hypot(cx / 1.10, z / .92) - .070, y - .652) - .0085
        d = smin(d, gu, .004)
        ba = np.maximum(np.abs(np.hypot(cx / 1.14, z) - .079) - .012 - .006 * grat(13 * th + ph[3]), np.abs(y - .627) - .020 - .007 * np.sin(5 * th + ph[4]))
        d = smin(d, ba, .012)
        # Rock
        t = np.clip((.63 - y) / .60, 0, 1.05)
        rx, rz = .082 + .062 * t ** .8, .068 + .058 * t ** .8
        sp = V3(-s * .050, 0, 0)
        hu, kn, fu = V3(-s * .040, .52, -.010), V3(-s * .056, .300, -.060 - self.knie), V3(-s * .068, .045, -.055 - self.knie * .35)
        bein = smin(kapsel(p, hu, kn, .060, .043), kapsel(p, kn, fu, .043, .036), .02)
        frei = np.clip(bein / .045, 0, 1)                    # auf dem Spielbein spannt der Stoff
        fa = grat(8 * th + 2.4 * np.sin(y * 5 + ph[5]) + ph[6]) * .5 + grat(13 * th - 3 * y + ph[7]) * .3 + grat(21 * th + 6 * y + ph[8]) * .2
        rock = (np.hypot(cx / rx, z / rz) - 1) * np.minimum(rx, rz) - fa * (.006 + .034 * t) * (.15 + .85 * frei)
        rock = np.maximum(rock, np.maximum(y - .64, .012 + .010 * np.sin(6 * th + ph[9]) - y)) * .8
        d = smin(d, rock, .02)
        d = smin(d, bein, .028)
        for q, o in ((-s, fu + V3(-s * .004, -.028, -.055)), (s, V3(s * .040, .017, -.128))):
            d = smin(d, ell(p, o, V3(.022, .016, .042)), .008)
        # Mantel um Hüfte und Beine
        if w:
            yo = .535 + .070 * w * np.sin(th) + .018 * np.cos(th)
            ro = np.hypot(cx / (.108 + .02 * t), z / (.094 + .02 * t))
            zopf = grat(th * 5 + (y - yo) * 95 * w + ph[10]) * .6 + grat(th * 9 + (y - yo) * 60 * w + ph[11]) * .4
            wu = np.hypot((ro - 1) * .094, (y - yo) * .80) - .021 - .009 * zopf
            d = smin(d, wu * .85, .008)
            yu = .235 - .110 * w * np.sin(th) + .020 * np.sin(3 * th + ph[12])
            haeng = grat(th * 3.4 * w + 26 * y + ph[10]) * .55 + grat(th * 6 * w + 17 * y + ph[13]) * .45
            ma = (np.hypot(cx / (rx + .012), z / (rz + .012)) - 1) * np.minimum(rx, rz) - haeng * (.007 + .012 * t) * (.35 + .65 * frei)
            ma = np.minimum(ma, bein - .010 - haeng * .004)
            ma = smax(ma, np.maximum(y - yo, yu - y), .008) * .8
            d = smin(d, ma, .006)
        # Arme: kurzer geknöpfter Ärmel, bloßer Unterarm, Hand mit Fingern
        for q, (el, ha), of in ((1, self.r, self.offen[0]), (-1, self.l, self.offen[1])):
            sh = br + V3(q * .088, .090 - q * s * .006, .006)
            v = (el - sh) / np.linalg.norm(el - sh)
            u = (p - sh) @ v / np.linalg.norm(el - sh)
            fb = grat(u * 15 + 150 * z + 60 * x + ph[3]) * .003
            d = smin(d, kapsel(p, sh, el, .031, .024), .016)
            d = smin(d, np.maximum(kapsel(p, sh, el, .036, .036) - fb, u - .86), .012)
            d = smin(d, kapsel(p, el, ha, .0225, .0135), .008)
            e = (ha - el) / np.linalg.norm(ha - el)
            n = np.cross(e, V3(0, 1, 0)) if abs(e[1]) < .9 else V3(1, 0, 0)
            n = n / np.linalg.norm(n)
            m = np.cross(n, e)
            c = ha + e * .020
            d = smin(d, ell(np.stack([(p - c) @ n, (p - c) @ m, (p - c) @ e], 1), V3(0, 0, 0), V3(.0165, .0095, .022)), .006)
            for i in range(4):
                a = c + n * (i - 1.5) * .0082 + e * .012
                b = a + e * (.026 if of else .010) - m * (.004 if of else .013)
                d = smin(d, kapsel(p, a, b, .0052, .0046), .003)
            d = smin(d, kapsel(p, c - n * q * .010, c - n * q * .019 + e * .016 - m * (.0 if of else .010), .0056, .0048), .003)
        # Mantelbahn über dem Unterarm der Wickelseite
        if w and self.bahn:
            el, ha = self.r if w > 0 else self.l
            o = el * .55 + ha * .45
            h = o[1] - .20
            q = p - V3(o[0] + w * .008, h, o[2])
            fb = grat(q[:, 2] * 150 + 9 * y + ph[4]) * .55 + grat(q[:, 2] * 84 - 7 * y + 40 * x + ph[5]) * .45
            ba = kasten(q, V3(0, 0, 0), (.012, .215, .042), .010) - .009 * fb
            ba = np.maximum(ba, h - .155 + 1.6 * np.abs(q[:, 2] - .012) - y)
            d = smin(d, ba * .8, .012)
        # Hals und Kopf
        hc = V3(s * .004, .930, -.010 - .02 * self.neig)
        d = smin(d, kapsel(p, br + V3(0, .10, .010), hc + V3(0, -.03, .010), .027, .025), .018)
        k = kopf_(p, hc, self.neig, self.dreh, 0, 'lang' if self.kopf == 'lang' else 'glatt', ph[6], .98, .95)
        h = rot_y(rot_x(p - hc, self.neig), self.dreh) / .98
        st = grat(np.arctan2(h[:, 0], h[:, 1] + .01) * 13 + 40 * h[:, 2] + ph[7]) * .0028
        if self.kopf in ('knoten', 'schleier'):
            # gescheiteltes, gewelltes Haar, im Nacken aufgesteckt
            ka = np.maximum(ell(h, V3(0, .008, .008), V3(.054, .064, .060)), -(h[:, 2] + .030 - .55 * np.abs(h[:, 0]) + .35 * np.minimum(h[:, 1], 0))) - st
            k = smin(k, ka, .005)
            k = smin(k, ell(h, V3(0, -.004, .066), V3(.026, .024, .024)) - st, .008)
        if self.kopf == 'locken':
            lo = .0075 * np.sin(h[:, 0] * 160 + ph[1]) * np.sin(h[:, 1] * 150 + ph[2]) * np.sin(h[:, 2] * 140)
            k = smin(k, np.maximum(ell(h, V3(0, .006, .012), V3(.064, .070, .064)), -(h[:, 2] + .026)) - lo, .008)
        if self.kopf == 'schleier':
            sl = np.maximum(ell(h, V3(0, .006, .012), V3(.066, .078, .074)), -(h[:, 2] + .030 + .25 * h[:, 1])) - .004 * grat(h[:, 0] * 85 + 20 * h[:, 1] + ph[8])
            for q in (-1, 1):
                sl = smin(sl, kapsel(h, V3(q * .056, -.02, .010), V3(q * .088, -.165, .030), .018, .034) - .004 * grat(h[:, 1] * 60 + 70 * h[:, 0] + ph[9]), .02)
            rk = np.maximum(np.maximum(np.abs(z - .066) - .014, np.abs(cx) - .085 - .05 * (.9 - y)), np.maximum(y - .92, .30 - y)) - .008 * grat(cx * 95 + ph[10])
            k = np.minimum(k, np.minimum(sl, smin(rk, sl, .03)) * .9)
        if self.diadem:
            k = np.minimum(k, np.maximum(np.maximum(np.abs(np.hypot(h[:, 0] / .95, h[:, 2] - .004) - .0585) - .004, np.abs(h[:, 1] - .040 + .28 * h[:, 2]) - .015 + .10 * np.abs(h[:, 0])), h[:, 2] - .012))
        d = smin(d, k * .98, .008)
        return np.minimum(d, kasten(p, V3(0, .006, -.012), (.150, .012, .150), .004))


class Tafel:
    """Gesetzestafel; c Mitte, h halbe Maße, neig nach hinten gekippt, dreh um die Hochachse"""

    def __init__(self, c, h=(.066, .118, .010), neig=.12, dreh=0.0, bild=True):
        self.c, self.h, self.n, self.d, self.bild = c, h, neig, dreh, bild
        self.lo, self.hi = c - .19, c + .19

    def __call__(self, p):
        q = rot_x(rot_y(p - self.c, self.d), self.n)
        b, h, t = self.h
        d = np.maximum(kasten(q, V3(0, 0, 0), (b, h, t), .003), -kasten(q, V3(0, 0, -t), (b - .009, h - .009, .003), .001))
        if not self.bild:
            return d
        # Waage zwischen zwei Schriftzeilen
        r = -t - .001
        w = kapsel(q, V3(0, .050, r), V3(0, -.045, r), .0032)
        w = np.minimum(w, kapsel(q, V3(-.040, .030, r), V3(.040, .030, r), .0030))
        for sx in (-1, 1):
            w = np.minimum(w, kapsel(q, V3(sx * .040, .030, r), V3(sx * .056, -.030, r), .0018))
            w = np.minimum(w, kapsel(q, V3(sx * .040, .030, r), V3(sx * .024, -.030, r), .0018))
            w = np.minimum(w, kapsel(q, V3(sx * .056, -.032, r), V3(sx * .024, -.032, r), .0036))
        for y0, n in ((.080, 7), (-.085, 5)):
            z = np.maximum(np.maximum(np.abs(q[:, 1] - y0) - .010, np.abs(q[:, 0]) - n * .0072), np.abs((q[:, 0] / .0144) % 1 - .5) * .0144 - .0042)
            w = np.minimum(w, np.maximum(z, np.abs(q[:, 2] - r) - .003))
        return np.minimum(d, w)


class Zottel:
    """von der Schulter fallende Mantelbahn in tiefen senkrechten Falten, unten spitz auslaufend"""

    def __init__(self, a, b, r=.036):
        self.a, self.b, self.r = a, b, r
        self.lo, self.hi = np.minimum(a, b) - .12, np.maximum(a, b) + .10

    def __call__(self, p):
        a, b = self.a, self.b
        t = np.clip((a[1] - p[:, 1]) / (a[1] - b[1]), 0, 1)
        q = p - (a + (b - a) * t[:, None] ** .8)
        br = self.r * (.8 + .9 * np.sin(np.clip(t * 1.25, 0, 1) * 2.4))
        f = grat(q[:, 0] * 105 + 60 * q[:, 2] + 5 * t) * .6 + grat(q[:, 0] * 60 - 95 * q[:, 2] - 4 * t) * .4
        d = np.hypot(q[:, 0] / 1.0, q[:, 2] / .55) - br - .010 * f
        return np.maximum(d * .55, np.maximum(b[1] + 1.3 * np.abs(q[:, 0]) - p[:, 1], p[:, 1] - a[1] - .02))


GF_ = Gewandfigur
NEU.update({
    'fag_koenig': Koenig(141),
    # Gerechtigkeit: Lockenkopf, das Schwert über die Schulter gelegt, die Tafel auf dem hochgestellten linken Knie
    'fag_gerecht': Gruppe([(GF_(142, 1, armr=(V3(.165, .650, .020), V3(.205, .585, -.110)), arml=(V3(-.165, .665, -.050), V3(-.045, .760, -.135)), kopf='locken', wickel=-1, dreh=-.15, knie=.085, bahn=False), (0, .02, 0), 0, 1),
                            (Tafel(V3(-.040, .655, -.142), dreh=-.10), (0, 0, 0), 0, 1), (Schwert(V3(.235, .545, -.185), V3(-.215, 1.000, .085), .015, V3(0, .3, 1)), (0, 0, 0), 0, 1),
                            (Kranz(None, staebe=(((-.068, .030, -.165), (-.068, .050, -.105), .034),)), (0, 0, 0), 0, 1)], platte=(.165, .035, .19)),
    # Milde: Diadem, die Rechte öffnet sich, die Linke hängt entspannt
    'fag_milde': Gruppe([(GF_(143, -1, armr=(V3(.150, .640, -.010), V3(.115, .590, -.155)), arml=(V3(-.150, .640, .020), V3(-.160, .485, -.030)), wickel=1, dreh=.22, offen=(1, 1), diadem=True, bahn=False), (0, .02, 0), 0, 1),
                          (Zottel(V3(.105, .800, .050), V3(.150, .40, .060)), (0, 0, 0), 0, 1)], platte=(.165, .035, .175)),
    # Frömmigkeit: hält das Kreuz mit beiden Händen vor sich
    'fag_fromm': Gruppe([(GF_(144, 1, armr=(V3(.140, .660, -.050), V3(.022, .775, -.120)), arml=(V3(-.135, .645, -.055), V3(-.005, .690, -.130)), wickel=1, neig=.22, dreh=-.15), (0, .02, 0), 0, 1),
                          (Kranz(None, staebe=(((.040, .400, -.165), (.004, 1.135, -.135), .0095), ((-.072, 1.055, -.137), (.088, 1.063, -.139), .0095))), (0, 0, 0), 0, 1),
                          (Zottel(V3(.100, .815, .040), V3(.165, .33, .040)), (0, 0, 0), 0, 1), (Zottel(V3(-.100, .815, .040), V3(-.155, .36, .050)), (0, 0, 0), 0, 1)], platte=(.165, .035, .175)),
    # Weisheit: verschleiert, offenes Buch an der Hüfte, in der erhobenen Linken der Griffel
    'fag_weise': Gruppe([(GF_(145, -1, armr=(V3(.150, .640, .000), V3(.150, .580, -.120)), arml=(V3(-.170, .690, -.030), V3(-.125, .830, -.090)), kopf='schleier', wickel=1, neig=.30, dreh=.35), (0, .02, 0), 0, 1),
                          (Kranz(None, staebe=(((-.118, .835, -.110), (-.130, 1.030, -.075), .0085),)), (0, 0, 0), 0, 1),
                          (Tafel(V3(.178, .625, -.158), (.052, .080, .007), .75, .95, False), (0, 0, 0), 0, 1), (Tafel(V3(.118, .608, -.185), (.052, .080, .007), .75, .15, False), (0, 0, 0), 0, 1)], platte=(.165, .035, .175)),
})


import figuren_nm  # noqa: E402  (braucht die Klassen oben)

NEU.update(figuren_nm.FIG)
import figuren_sh  # noqa: E402

NEU.update(figuren_sh.FIG)
import figuren_co  # noqa: E402

NEU.update(figuren_co.FIG)
import figuren_ku  # noqa: E402
import figuren_lh  # noqa: E402
NEU.update(figuren_ku.FIG)
NEU.update(figuren_lh.FIG)
import figuren_wa
NEU.update(figuren_wa.FIG)
import figuren_do
NEU.update(figuren_do.FIG)
import figuren_ta
NEU.update(figuren_ta.FIG)
import figuren_sc
NEU.update(figuren_sc.FIG)
import figuren_ch
NEU.update(figuren_ch.FIG)
import figuren_rh
NEU.update(figuren_rh.FIG)
import figuren_ba
NEU.update(figuren_ba.FIG)
import figuren_gw
NEU.update(figuren_gw.FIG)
import figuren_fa
NEU.update(figuren_fa.FIG)
import figuren_li
NEU.update(figuren_li.FIG)
import figuren_ab
NEU.update(figuren_ab.FIG)
import figuren_eck
NEU.update(figuren_eck.FIG)
import figuren_hs
NEU.update(figuren_hs.FIG)
import figuren_vi
NEU.update(figuren_vi.FIG)
import figuren_hy
NEU.update(figuren_hy.FIG)
import figuren_pg
NEU.update(figuren_pg.FIG)
