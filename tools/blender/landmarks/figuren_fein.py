"""Figuren, vor denen man auf Augenhöhe steht: die sitzenden Dichter der Semperoper (Goethe und Schiller von Ernst Rietschel am
Portal, Shakespeare, Sophokles, Molière und Euripides von Ernst Hähnel in den Nischen) und die Nymphen des Nymphenbads.

Feiner gerastert als figuren.py: Gesicht mit Brauen, Lidern und Lippen, Hände mit Fingern, Mantel mit Falten, die vom Knie fallen.
Maß: Körpergröße 1, Blick nach -z, Standfläche y = 0. Haltung und Tracht sind nach der Beschreibung der Bildwerke gesetzt.
"""
import math

import numpy as np

import figuren
from figuren import V3, ell, grat, kapsel, kasten, maske, rot_x, rot_y, rot_z, smax, smin


def glatt(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def falte(x):
    """Stofffalte: schmaler runder Rücken, weite Mulde"""
    return 1 - 2 * np.sqrt(np.sin(x * .5) ** 2 + .025)


def straehne(x):
    """Haarsträhne: runder Rücken, enge Tiefe"""
    return np.abs(np.sin(x * .5)) ** .7 * 2 - 1


def kopf(p, art, ph=0.0):
    """Kopf um den Nullpunkt (Ohrhöhe), Gesicht nach -z; Kopfhöhe etwa 0,135"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = ell(p, V3(0, .018, .006), V3(.0475, .053, .060))
    d = smin(d, ell(p, V3(0, -.022, -.018), V3(.036, .042, .038)), .020)            # Kiefer
    d = smin(d, ell(p, V3(0, -.054, -.040), V3(.015, .010, .013)), .010)            # Kinn
    d = smin(d, kapsel(m, V3(.006, .0145, -.0535), V3(.033, .0125, -.0425), .0055, .0045), .007)   # Brauen
    d = smin(d, kapsel(p, V3(0, .010, -.055), V3(0, -.0135, -.0675), .0045, .0068), .006)          # Nase
    d = smin(d, ell(m, V3(.0062, -.0145, -.0600), V3(.0052, .0045, .0062)), .003)
    d = smin(d, ell(m, V3(.028, -.012, -.036), V3(.014, .015, .011)), .018)         # Wangen
    d = smax(d, -ell(m, V3(.0185, .0015, -.0560), V3(.0110, .0070, .0085)), .004)   # Augenhöhlen
    d = smin(d, ell(m, V3(.0180, .0010, -.0445), V3(.0088, .0072, .0072)), .0015)
    d = smin(d, kapsel(m, V3(.0095, .0052, -.0505), V3(.0270, .0045, -.0455), .0021, .0016), .0015)   # Oberlid
    d = smax(d, -kapsel(m, V3(0, -.0310, -.0600), V3(.0140, -.0318, -.0530), .0018), .002)            # Mund
    d = smin(d, kapsel(m, V3(.002, -.0275, -.0570), V3(.011, -.0290, -.0520), .0034, .0022), .003)
    d = smin(d, kapsel(m, V3(0, -.0360, -.0555), V3(.009, -.0350, -.0510), .0038, .0024), .003)
    d = smin(d, ell(m, V3(.0485, -.002, .006), V3(.0055, .0170, .0105)), .003)      # Ohren
    # Haar: Strähnen laufen vom Wirbel nach außen
    a = np.arctan2(x, -z)
    lock = straehne(17 * a + 5 * np.sin(y * 70 + ph) + 3 * np.sin(z * 60 + ph)) * .0030 + straehne(y * 210 + 6 * a + 4 * np.sin(a * 5 + ph)) * .0018
    if art == 'august':
        # Allongeperücke: am Scheitel glatte Wellen, die senkrecht fallen, erst unter dem Ohr eingerollte Locken
        tief = np.clip((.010 - y) / .05, 0, 1)
        lock = straehne(15 * a + 2.6 * np.sin(y * 62 + ph)) * (.0013 + .0013 * tief) + straehne(y * 165 + 3.5 * np.sin(a * 7 + ph)) * .0017 * tief
    vorn = {'goethe': .040, 'schiller': .034, 'shakespeare': .050, 'moliere': .030, 'sophokles': .032, 'euripides': .036, 'nymphe': .028, 'august': .040, 'johann': .036,
            'apostel': .036, 'juengling': .030, 'frau': .026, 'kahl': .052}[art]
    kappe = ell(p, V3(0, .024, .012), V3(.0555, .0585, .0640)) - lock
    kappe = smax(kappe, -(z + .040 + np.clip(vorn - y, -.03, .08) * .95), .006)
    if art in ('shakespeare', 'kahl'):
        kappe = smax(kappe, y - .034 + .25 * (z + .01), .006)                       # kahle Stirn bis zum Wirbel
    kappe = smax(kappe, -(y + .030), .006)
    d = smin(d, kappe, .005)
    if art in ('goethe', 'schiller', 'shakespeare', 'euripides', 'apostel', 'juengling', 'frau'):
        l = {'goethe': .052, 'schiller': .080, 'shakespeare': .066, 'euripides': .055, 'apostel': .078, 'juengling': .070, 'frau': .085}[art]
        n = kapsel(m, V3(.036, -.012, .022), V3(.038, -l, .024), .024, .017) - lock * 1.3
        n = smin(n, kapsel(p, V3(0, -.010, .046), V3(0, -l, .040), .030, .022) - lock * 1.3, .012)
        d = smin(d, n, .006)
    if art == 'johann':                                                             # kurzes Haar mit Backenbart
        n = kapsel(m, V3(.045, -.004, .004), V3(.043, -.030, -.006), .0085, .0060) - lock * .5
        n = smin(n, ell(p, V3(0, -.022, .040), V3(.040, .030, .022)) - lock * .8, .010)
        d = smin(d, n, .005)
    if art in ('moliere', 'august'):                                                # Lockenperücke bis über die Schultern
        n = kapsel(m, V3(.047, .015, .010), V3(.066, -.120, -.012), .030, .032) - lock * 2.4
        n = smin(n, kapsel(p, V3(0, .010, .046), V3(0, -.120, .055), .044, .050) - lock * 2.0, .015)
        d = smin(d, n, .006)
    if art == 'nymphe':
        n = ell(p, V3(0, .000, .066), V3(.026, .024, .024)) - lock * 1.4            # Haarknoten
        n = smin(n, kapsel(m, V3(.042, -.010, .020), V3(.034, -.075, -.004), .012, .007) - lock, .008)
        d = smin(d, n, .006)
        d = np.minimum(d, np.maximum(np.abs(np.hypot(np.hypot(x / .95, z - .012), y - .034) - .0605) - .0022, np.abs(y - .040 - .2 * z) - .0035))
    if art in ('shakespeare', 'sophokles', 'euripides', 'moliere', 'apostel', 'kahl'):
        bl = straehne(x * 330 + 9 * np.sin(y * 60 + ph)) * .0022
        d = smin(d, kapsel(m, V3(.003, -.0240, -.0605), V3(.019, -.0320, -.0500), .0042, .0022) - bl * .6, .003)      # Schnurrbart
        if art == 'shakespeare':
            d = smin(d, ell(p, V3(0, -.062, -.046), V3(.014, .020, .012)) - bl, .006)
        elif art != 'moliere':
            q = ell(p, V3(0, -.058, -.034), V3(.032, .040, .026)) - bl * 1.7
            q = smin(q, kapsel(m, V3(.041, -.006, -.010), V3(.030, -.048, -.026), .011, .015) - bl * 1.4, .010)
            d = smin(d, smax(q, -ell(p, V3(0, -.0325, -.060), V3(.012, .0035, .012)), .003), .005)
    if art in ('sophokles', 'euripides'):                                           # Binde
        d = np.minimum(d, np.maximum(np.abs(ell(p, V3(0, .024, .012), V3(.0565, .0595, .0650))) - .0028, np.abs(y - .036 - .15 * z) - .0042))
    return d


def hand(p, g, r, n, sx, griff=0.0):
    """Hand am Gelenk g, Finger in Richtung r, Handrücken n, sx = +1 rechte Hand; griff 0 gestreckt bis 1 Faust"""
    r = r / np.linalg.norm(r)
    n = n - r * (n @ r)
    n = n / np.linalg.norm(n)
    q = np.cross(n, r) * sx
    L = np.stack([(p - g) @ q, (p - g) @ n, (p - g) @ r], 1)
    d = ell(L, V3(0, 0, .024), V3(.0215, .0105, .030))
    d = smin(d, kapsel(L, V3(0, 0, -.012), V3(0, 0, .010), .0145, .0150), .008)
    for i in range(4):
        x0 = -.0155 + .0103 * i
        l = (.030, .034, .033, .026)[i]
        k1, k2 = griff * 1.15, griff * 2.4
        a = V3(x0, 0, .046)
        b = a + V3(x0 * .10, -math.sin(k1) * l * .55, math.cos(k1) * l * .55)
        c = b + V3(x0 * .06, -math.sin(k2) * l * .55, math.cos(k2) * l * .55)
        f = np.minimum(kapsel(L, a, b, .0060, .0054), kapsel(L, b, c, .0054, .0044))
        d = smin(d, f, .0022)
    a = V3(-.0190, -.003, .014)
    b = a + V3(-.0130, -.006 - .010 * griff, .017)
    d = smin(d, np.minimum(kapsel(L, a, b, .0078, .0064), kapsel(L, b, b + V3(-.001, -.004 - .010 * griff, .018), .0064, .0048)), .004)
    return d


class Dichter:
    """sitzende Figur auf einem antiken Stuhl, der Mantel liegt über einer Schulter und den Knien"""

    nz, tris = 250, 24000

    def __init__(self, art, seed, seite=1, fuss=(-.265, -.165), blick=0.0, neig=0.0, rechts=None, links=None, beigabe=None, rock=True):
        self.art, self.s, self.blick, self.neig, self.beigabe, self.rock = art, seite, blick, neig, beigabe, rock
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        self.fuss = fuss                                                            # z der Knöchel rechts, links
        # Arme: Ellbogen, Handgelenk, Fingerrichtung, Handrücken, Griff
        self.arm = {1: rechts or (V3(.170, .420, .000), V3(.105, .345, -.120), V3(-.25, -.15, -1), V3(.1, 1, -.1), .25),
                    -1: links or (V3(-.180, .425, .030), V3(-.135, .372, -.095), V3(.1, -.25, -1), V3(-.1, 1, -.2), .35)}
        self.lo, self.hi = V3(-.27, -.012, -.37), V3(.27, .80, .25)
        for a in self.arm.values():
            self.lo = np.minimum(self.lo, np.minimum(a[0], a[1]) - .08)
            self.hi = np.maximum(self.hi, np.maximum(a[0], a[1]) + .08)

    def __call__(self, p):
        ph, s = self.ph, self.s
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        # Stuhl mit geschweiften Beinen und Lehne auf profilierter Platte
        st = kasten(p, V3(0, .238, .055), (.150, .016, .135), .006)
        st = np.minimum(st, kasten(p, V3(0, .120, .070), (.118, .110, .100), .008))
        for a, b in ((V3(.135, .23, .165), V3(.150, .012, .205)), (V3(.135, .23, -.060), V3(.148, .012, -.085))):
            st = smin(st, kapsel(m, a, b, .017, .012), .012)
        lehne = np.maximum(np.abs(np.hypot(x, z + .02) - .205) - .012, np.maximum(np.abs(y - .375) - .135, -(z - .10)))
        st = np.minimum(st, np.minimum(lehne, np.maximum(np.abs(np.hypot(x, z + .02) - .205) - .018, np.maximum(np.abs(y - .495) - .018, -(z - .095)))))
        # Beine
        fx = (.078, -.078)
        kn = [V3(.088, .298, -.205 - .10 * (.215 + self.fuss[0])), V3(-.088, .292, -.205 - .10 * (.215 + self.fuss[1]))]
        an = [V3(fx[0], .048, self.fuss[0]), V3(fx[1], .048, self.fuss[1])]
        bein = 1e3
        for i, sx in enumerate((1, -1)):
            b = kapsel(p, V3(sx * .056, .305, .035), kn[i], .064, .047)
            b = smin(b, smin(kapsel(p, kn[i], an[i] + V3(0, .07, .012), .043, .036), kapsel(p, an[i] + V3(0, .09, .010), an[i], .034, .021), .02), .018)
            f = smin(ell(p, an[i] + V3(sx * .003, -.026, -.030), V3(.022, .018, .052)), kasten(p, an[i] + V3(0, -.034, -.022), (.020, .012, .054), .008), .008)
            bein = np.minimum(bein, smin(b, f, .012))
        # Rumpf im Rock, leicht gedreht und geneigt
        t = rot_x(p - V3(0, .30, .045), self.neig)
        t = rot_y(t, self.blick * .35)
        tm = np.stack([np.abs(t[:, 0]), t[:, 1], t[:, 2]], 1)
        r = ell(t, V3(0, .030, 0), V3(.094, .090, .076))
        r = smin(r, ell(t, V3(0, .180, -.004), V3(.106, .130, .078)), .05)
        r = smin(r, kapsel(tm, V3(.03, .268, .006), V3(.108, .252, .004), .040, .040), .035)
        zug = falte(tm[:, 0] * 70 - t[:, 1] * 95 + ph[0] + 2 * np.sin(t[:, 1] * 30)) * .0035 * glatt(.20, .05, t[:, 1])
        r = r - zug
        if self.rock:
            # Rock: Revers, Knopfleiste, Halstuch
            fl = np.abs(tm[:, 0] - (.012 + .20 * np.clip(t[:, 1] - .10, 0, .16)))
            r = r - .0065 * (glatt(.020, .012, fl)) * glatt(.06, .09, t[:, 1]) * (t[:, 2] < 0)
            kr = np.maximum(np.abs(np.hypot(t[:, 0], (t[:, 2] - .004) * 1.05) - .050 - .10 * np.clip(.305 - t[:, 1], 0, .05)) - .008, np.abs(t[:, 1] - .300) - .024)
            r = smin(r, kr, .008)
            hals = ell(t, V3(0, .292, -.034), V3(.030, .026, .024)) - falte(t[:, 1] * 330 + 5 * np.cos(t[:, 0] * 60)) * .0024
            hals = smin(hals, ell(t, V3(0, .250, -.066), V3(.020, .032, .016)) - falte(t[:, 0] * 420 + ph[2]) * .0026, .008)
            r = smin(r, hals, .005)
        else:
            # antikes Gewand: Stoff hängt in Bögen vom Hals
            r = r - falte(155 * np.hypot(t[:, 0] * .8, t[:, 1] - .36) + ph[1] + 1.5 * np.sin(t[:, 0] * 40)) * .0050 * glatt(.02, .10, t[:, 1]) * (t[:, 2] < .02)
        r = smin(r, kapsel(t, V3(0, .27, .004), V3(0, .345, -.006), .033, .031), .018)
        d = smin(r, bein, .02)
        # Mantel: über den Knien gespannt, fällt vor den Schienbeinen in Röhrenfalten bis über die Knöchel
        k0, k1 = kn
        ma = smin(kapsel(p, V3(.056, .310, .03), k0 + V3(0, .004, 0), .078, .060), kapsel(p, V3(-.056, .310, .03), k1 + V3(0, .004, 0), .078, .060), .075)
        for i in (0, 1):
            ma = smin(ma, kapsel(p, kn[i] + V3(0, -.01, .004), an[i] + V3((-1, 1)[i] * .010, .035, .020), .054, .054), .055)
        ma = smin(ma, kasten(p, V3(0, .160, -.150), (.085, .130, .050), .03), .05)
        warp = .5 * np.sin(y * 19 + ph[3]) + .35 * np.sin(y * 43 + x * 20 + ph[4])
        # Falten laufen von den Knien fächerförmig nach unten, dazu einige tiefe Züge vom hohen Knie zum anderen Fuß
        fae = x * (1 - .9 * np.clip(.30 - y, 0, .3))
        roehre = falte(fae * 205 + s * 30 * (y - .3) + warp * 2.2 + ph[5]) * .45 + falte(fae * 118 - s * 52 * (y - .3) + warp + ph[6]) * .55
        a = np.arctan2(x - s * .15, -(z - .10))
        ueber = falte(a * 34 + 40 * y + 2.2 * np.sin(z * 30 + ph[7]) + 1.2 * np.sin(x * 50)) * .55 + falte(a * 19 - z * 55 + 2 * np.sin(x * 24 + ph[8])) * .45
        bogen = falte(210 * (y + 3.2 * x * x) + 2.5 * np.sin(x * 22 + ph[9]))         # Schüsselfalten zwischen den Knien
        zw = np.exp(-(x / .050) ** 2) * glatt(.12, .20, y) * glatt(.31, .27, y) * (z < -.10)
        tief = glatt(.285, .215, y)
        ma = ma - (roehre * .0125 * (.50 + .50 * glatt(.24, .06, y)) * (1 - zw) + bogen * .0085 * zw) * tief - ueber * .0068 * (1 - tief)
        saum = .052 + .020 * np.sin(x * 21 + ph[10]) + .012 * np.sin(x * 55 + ph[11]) - s * .10 * x
        ma = smax(ma, saum - y, .006)
        ma = smax(ma, y - .400 - s * .30 * x, .010)
        # Zipfel über Hüfte und Stuhlkante
        zi = kapsel(p, V3(-s * .125, .315, .015), V3(-s * .152, .085, -.010), .036, .044) - falte(z * 210 + 25 * y + ph[2]) * .010
        ma = smin(ma, smax(zi, .075 + .35 * np.abs(z) - y, .006), .02)
        # Bahn über Schulter und Rücken
        sch = smin(kapsel(p, V3(-s * .112, .556, .045), V3(-s * .150, .400, .075), .052, .050), kapsel(p, V3(-s * .112, .556, .045), V3(s * .02, .470, .110), .046, .048), .06)
        sch = smin(sch, kapsel(p, V3(-s * .082, .560, .000), V3(-s * .070, .340, -.050), .036, .036), .05)
        sch = smin(sch, kapsel(p, V3(-s * .070, .340, -.050), V3(s * .060, .335, -.030), .034, .036), .05)     # Bausch über dem Schoß
        am = np.arctan2(-(z - .045), -(x * s + .02))
        sch = sch - (falte(am * 26 + 24 * y + 2.0 * np.sin(y * 34 + ph[1])) * .55 + falte(am * 15 - 40 * y + 1.5 * np.sin(y * 52 + ph[3])) * .45) * .0085
        ma = smin(ma, sch, .02)
        d = smin(d, ma, .006)
        # Arme
        tb = -self.blick * .35
        for sx in (1, -1):
            el, ha, ri, ru, gr = self.arm[sx]
            sh = rot_y(V3(sx * .118, .250, .004)[None], tb)[0]
            sh = rot_x(sh[None], -self.neig)[0] + V3(0, .30, .045)
            q = (p - sh) @ (el - sh) / ((el - sh) @ (el - sh))
            f1 = falte(q * 15 + 4 * np.sin(x * 40 + z * 45) + ph[3]) * .0038 * glatt(.25, .9, q)
            d = smin(d, kapsel(p, sh, el, .0400, .0330) - f1, .016)
            q = (p - el) @ (ha - el) / ((ha - el) @ (ha - el))
            f2 = falte(q * 17 + 3 * np.sin(y * 60 + x * 30) + ph[4]) * .0030 * glatt(.9, .1, q)
            un = ha + (el - ha) * .16
            d = smin(d, kapsel(p, el, un, .0325, .0245) - f2, .008)
            d = np.minimum(d, np.maximum(kapsel(p, un + (el - un) * .10, un, .0285, .0285), 0 * x - 1e3) if self.rock else d)      # Aufschlag
            d = np.minimum(d, hand(p, ha, ri, ru, sx, gr))
        # Kopf
        hk = V3(0, .30, .045) + rot_x(rot_y(V3(0, .392, -.012)[None], tb), -self.neig)[0]
        h = rot_x(rot_y(p - hk, self.blick), self.neig * .3)
        d = smin(d, kopf(h, self.art, ph[0]), .006)
        d = np.minimum(d, st)
        if self.beigabe == 'rolle':                                                 # Schriftrolle in der Rechten
            g = self.arm[1][1] + V3(-.006, -.012, -.042)
            d = np.minimum(d, kapsel(p, g + V3(-.075, .008, .020), g + V3(.075, -.006, -.018), .0135))
        elif self.beigabe == 'buch':
            b = rot_x(rot_y(p - self.arm[-1][1] - V3(.012, -.022, -.045), .25), .35)
            d = np.minimum(d, kasten(b, V3(0, 0, 0), (.046, .013, .062), .003))
            d = np.minimum(d, kasten(b, V3(0, 0, 0), (.049, .0025, .065), .001) + 0 * x)
        elif self.beigabe == 'maske':                                               # Theatermaske auf dem Knie
            d = np.minimum(d, figuren.maske(rot_x(p - V3(self.s * .10, .335, -.150), -.5), .115))
        return np.minimum(d, np.maximum(kasten(p, V3(0, .002, -.055), (.215, .014, .285), .004), -.02 - y))


class Nymphe:
    """stehende Quellnymphe im gegürteten Gewand, ein Tuch um die Hüfte, mit Krug, Muschel oder gerafftem Stoff"""

    nz, tris = 240, 15000

    def __init__(self, seed, seite=1, blick=0.0, rechts=None, links=None, beigabe=None):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        self.s, self.blick, self.beigabe = seite, blick, beigabe
        self.arm = {1: rechts, -1: links}
        self.lo, self.hi = V3(-.21, -.012, -.21), V3(.21, 1.02, .19)
        for a in self.arm.values():
            self.lo = np.minimum(self.lo, np.minimum(a[0], a[1]) - .10)
            self.hi = np.maximum(self.hi, np.maximum(a[0], a[1]) + .10)

    def __call__(self, p):
        s, ph = self.s, self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Standbein unter der ausgestellten Hüfte, das Spielbein drückt durch den Stoff
        hue = s * .030 * np.exp(-((y - .52) / .22) ** 2)
        q = np.stack([x - hue, y, z], 1)
        m = np.stack([np.abs(q[:, 0]), y, z], 1)
        stand = smin(kapsel(q, V3(s * .045, .50, .005), V3(s * .038, .27, -.005), .072, .056), kapsel(q, V3(s * .038, .27, -.005), V3(s * .040, .03, .008), .056, .058), .05)
        kn = V3(-s * .060, .285, -.070)
        spiel = smin(kapsel(q, V3(-s * .045, .50, .000), kn, .070, .050), kapsel(q, kn, V3(-s * .078, .035, .010), .047, .040), .02)
        rock = smin(smin(stand, spiel, .055), ell(q, V3(0, .505, .012), V3(.098, .080, .080)), .05)
        rock = smin(rock, kapsel(q, V3(0, .45, .015), V3(0, .02, .030), .070, .088), .05)
        a = np.arctan2(q[:, 0], -(z - .01))
        w = np.sin(y * 13 + ph[0]) + .5 * np.sin(y * 31 + 3 * a + ph[1])
        f = falte(a * 21 + 1.1 * w + ph[2]) * .5 + falte(a * 12 - s * 9 * y + .7 * w + ph[3]) * .5
        ruhig = np.exp(-(((q[:, 0] - kn[0]) / .042) ** 2 + ((y - .32) / .13) ** 2)) * (z < 0)          # Spielbein bleibt glatt
        rock = rock - f * (.0045 + .0105 * glatt(.46, .06, y)) * (1 - .85 * ruhig)
        rock = smax(smax(rock, .012 + .006 * np.sin(a * 9 + ph[4]) - y, .004), y - .600, .01)
        # Oberkörper mit Bausch über dem Gürtel
        r = smin(ell(q, V3(0, .600, .002), V3(.078, .085, .060)), ell(q, V3(-s * .006, .715, -.002), V3(.093, .100, .066)), .05)
        r = smin(r, kapsel(np.stack([np.abs(q[:, 0] + s * .010), y + s * .10 * q[:, 0], z], 1), V3(.02, .800, .006), V3(.088, .787, .006), .036, .033), .035)
        r = smin(r, ell(m, V3(.040, .722, -.046), V3(.036, .038, .030)), .025)
        fo = falte(q[:, 0] * 250 * (1 + .8 * (y - .7)) + 3 * np.sin(y * 30 + ph[5])) * .0034 * glatt(.80, .70, y)
        fo = fo + falte(210 * np.hypot(q[:, 0] * .75, y - .86) + ph[6]) * .0036 * glatt(.70, .77, y) * (z < 0)
        r = r - fo
        d = smin(r, rock, .012)
        bau = np.hypot(np.hypot(q[:, 0] / .088, (z - .002) / .070) * .078 - .078, (y - .588 - .008 * np.sin(a * 5 + ph[7])) * .8) - .014 - falte(a * 24 + ph[8]) * .0045
        d = smin(d, bau, .012)
        d = smin(d, np.maximum(np.abs(np.hypot(q[:, 0] / .083, z / .066) * .075 - .075) - .006, np.abs(y - .625) - .007), .004)
        # Tuch schräg um die Hüfte, Zipfel fällt an der Seite des Standbeins
        y0 = .475 + s * .55 * q[:, 0] * .45
        tu = np.hypot(q[:, 0] / .112, (z - .008) / .098) * .105 - .105
        tu = np.maximum(np.abs(tu) - .012, np.abs(y - y0) - .052) - (falte(150 * (y - y0) + 2.0 * np.sin(a * 3 + ph[9])) * .6 + falte(a * 13 + 60 * y) * .4) * .0075
        zi = kapsel(q, V3(s * .108, .490, -.030), V3(s * .118, .150, -.020), .022, .038) - falte((z + .3 * q[:, 0]) * 260 + 14 * y + ph[10]) * .0085
        tu = smin(tu, smax(zi, .13 + .5 * np.abs(z + .02) - y, .005), .02)
        d = smin(d, tu, .006)
        # Arme mit kurzem Ärmel
        for sx in (1, -1):
            el, ha, ri, ru, gr = self.arm[sx]
            sh = V3(sx * .100 - s * .010, .785 - s * sx * .009, .006)
            d = smin(d, kapsel(p, sh, el, .0320, .0250), .018)
            d = smin(d, kapsel(p, sh, sh + (el - sh) * .38, .0370, .0390) - falte(((p - sh) @ (el - sh)) * 900 + 5 * z * 20 + ph[11]) * .0022, .006)
            d = smin(d, kapsel(p, el, ha, .0255, .0155), .006)
            d = smin(d, hand(p, ha, ri, ru, sx, gr), .003)
        # Hals, Kopf
        hk = V3(-s * .004, .932, -.012)
        d = smin(d, kapsel(p, V3(-s * .008, .800, .006), hk + V3(0, -.03, .008), .029, .026), .02)
        d = smin(d, kopf(rot_y(p - hk, self.blick), 'nymphe', ph[0]), .005)
        # Füße
        for c, l in ((V3(s * .055, .016, -.060), .046), (V3(-s * .088, .016, -.080), .046)):
            d = smin(d, ell(p, c, V3(.020, .016, l)), .008)
        if self.beigabe == 'krug':                                                  # Quellkrug, auf die Hand gestützt
            c = self.arm[s][1] + V3(s * .010, -.105, -.020)
            k = p - c
            rr = np.hypot(k[:, 0], k[:, 2])
            kr = smin(ell(k, V3(0, .005, 0), V3(.058, .068, .058)), kasten(np.stack([rr, k[:, 1], 0 * rr], 1), V3(0, .080, 0), (.024, .030, .1), .004), .022)
            kr = np.minimum(kr, np.hypot(rr - .027, k[:, 1] - .108) - .0065)
            kr = smin(kr, np.hypot(np.hypot(k[:, 0] + s * .050, k[:, 1] - .065) - .030, k[:, 2]) - .0065, .006)
            d = np.minimum(d, kr)
            # Felsblock als Stütze, sonst brächte das Gewicht des Krugs den Arm zum Brechen
            fe = kapsel(p, c + V3(0, -.105, .005), V3(c[0] + s * .012, .03, c[2] + .030), .040, .062) - .010 * np.sin(x * 62 + ph[0]) * np.sin(y * 48 + ph[1]) * np.sin(z * 58)
            d = np.minimum(d, fe)
        elif self.beigabe == 'muschel':
            c = (self.arm[1][1] + self.arm[-1][1]) / 2 + V3(0, .008, -.045)
            k = rot_x(p - c, -.35)
            th = np.arctan2(k[:, 0], k[:, 2] - .045)
            sch = np.abs(ell(k, V3(0, .034, 0), V3(.078, .044, .060))) - .0045 - .0022 * np.cos(th * 22)
            d = np.minimum(d, np.maximum(sch, k[:, 1] - .020))
        d = np.minimum(d, np.maximum(ell(p, V3(0, .0, -.015), V3(.175, .030, .145)), y - .014))
        return np.maximum(d, -.010 - y)


R = lambda *a: V3(*a)
figuren.FIGUREN.update({
    'goethe': Dichter('goethe', 31, 1, (-.275, -.175), .22, .03, beigabe='rolle',
                      rechts=(R(.175, .415, .010), R(.120, .378, -.120), R(-.55, -.1, -1), R(.2, 1, -.1), .75)),
    'schiller': Dichter('schiller', 32, -1, (-.165, -.270), -.30, -.05, beigabe='buch',
                        rechts=(R(.190, .440, .005), R(.150, .520, -.115), R(-.2, .75, -.7), R(.75, .3, .4), .35),
                        links=(R(-.180, .420, .010), R(-.110, .372, -.105), R(.35, -.1, -1), R(-.1, 1, -.2), .3)),
    'shakespeare': Dichter('shakespeare', 33, 1, (-.260, -.190), -.18, .06, beigabe='buch',
                           rechts=(R(.170, .425, .000), R(.085, .490, -.085), R(-.55, .75, -.25), R(.4, .4, -.8), .55)),
    'moliere': Dichter('moliere', 34, -1, (-.180, -.275), .25, .02, beigabe='maske'),
    'sophokles': Dichter('sophokles', 35, 1, (-.270, -.180), .12, .03, beigabe='rolle', rock=False,
                         rechts=(R(.175, .415, .010), R(.120, .375, -.120), R(-.5, -.1, -1), R(.2, 1, -.1), .75)),
    'euripides': Dichter('euripides', 36, -1, (-.175, -.265), -.20, .10, beigabe='maske', rock=False,
                         links=(R(-.175, .425, .000), R(-.075, .500, -.080), R(.5, .8, -.2), R(-.4, .4, -.8), .5)),
    'nymphe_a': Nymphe(41, 1, .30, beigabe='krug', rechts=(R(.170, .645, .015), R(.168, .520, -.055), R(.05, -.75, -.6), R(.9, .2, -.2), .55),
                       links=(R(-.150, .650, -.010), R(-.055, .690, -.105), R(.75, .45, -.35), R(-.3, .5, -.8), .30)),
    'nymphe_b': Nymphe(42, -1, -.25, beigabe='muschel', rechts=(R(.150, .640, -.005), R(.062, .610, -.110), R(-.45, .1, -.9), R(.3, -1, 0), .15),
                       links=(R(-.150, .640, -.005), R(-.062, .610, -.110), R(.45, .1, -.9), R(-.3, -1, 0), .15)),
    'nymphe_c': Nymphe(43, 1, -.35, rechts=(R(.190, .830, -.010), R(.105, .930, -.020), R(-.75, .55, .1), R(.3, .4, -.8), .45),
                       links=(R(-.158, .640, .010), R(-.150, .500, -.060), R(.05, -.9, -.35), R(-.9, 0, -.3), .60)),
})


class Herme:
    """bärtiger Satyr als Gebälkträger: der Leib wächst aus einem behängten, nach unten verjüngten Schaft (Wall- und
    Glockenspielpavillon, Werkstatt Permoser). Anteile nach einem Schrägfoto: Kissen .08, Leib bis .34, Gehänge bis .82 der Höhe.
    Maße in Metern, Höhe 5; seite 1 stützt mit einem Arm und greift mit dem anderen über den Kopf, seite -1 kreuzt die Arme vor dem Bart"""

    nz, tris = 300, 12000

    def __init__(self, seed, seite=1):
        r = np.random.default_rng(seed)
        self.ph, self.s = r.uniform(0, 6.28, 8), seite
        self.lo, self.hi = V3(-.84, -.02, -.86), V3(.84, 5.06, .42)
        # Gehänge aus Trauben, Äpfeln und Blättern: oben breit gebündelt, unten in eine Spitze auslaufend
        self.frucht = []
        for i in range(46):
            f = (i + .5) / 46
            br = .235 * (1 - f) ** .8 + .02
            a = br * math.sin(i * 2.4 + r.uniform(-.3, .3))
            self.frucht.append((V3(a, 2.86 - 1.95 * f, -.19 - .13 * (1 - f) * math.sqrt(max(0, 1 - (a / br) ** 2))), r.uniform(.075, .105) * (1 - .35 * f), i % 3 == 0))

    def gehaenge(self, p, d):
        n = np.flatnonzero((p[:, 1] > .70) & (p[:, 1] < 3.1) & (p[:, 2] < .0) & (np.abs(p[:, 0]) < .45))
        if not len(n):
            return d
        q = p[n]
        # Blattwerk als Unterlage, damit zwischen den Früchten nicht der glatte Schaft durchscheint
        e = kapsel(q * V3(1, 1, 1.25), V3(0, 2.86, -.20), V3(0, 1.0, -.18), .20, .035)
        e = e - .022 * np.sin(q[:, 0] * 47 + self.ph[1]) * np.sin(q[:, 1] * 41 + self.ph[2]) - .010 * falte(q[:, 1] * 60 + 50 * np.abs(q[:, 0]))
        e = smin(d[n], e, .01)
        for i, (c, r, blatt) in enumerate(self.frucht):
            if blatt:
                a = .6 * math.sin(self.ph[0] + i * 2.3)
                h = rot_z(q - c, a)
                k = ell(h, V3(0, -.05, -.01), V3(r * 1.15, r * 1.9, .040)) - .010 * falte(np.arctan2(h[:, 0], h[:, 1] + .22) * 16)
            else:
                k = np.linalg.norm(q - c, axis=1) - r
            e = smin(e, k, .012)
        d[n] = e
        return d

    def __call__(self, p):
        s, ph = self.s, self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Schaft, oben breiter, vorn mit eingetieftem Feld
        b = .215 + .125 * np.clip(y / 2.9, 0, 1)
        d = np.maximum(np.maximum(np.abs(x) - b, np.abs(z - .10) - .27), np.maximum(-y, y - 2.95)) * .95 - .02
        feld = np.maximum(np.maximum(np.abs(x) - b + .06, z + .165), .14 - y)
        d = np.maximum(d, -feld)
        d = self.gehaenge(p, d)
        # Tuch um die Hüfte: durchhängende Querfalten, an der Seite geknotet mit fallendem Zipfel
        quer = y + .55 * x * x - .10 * s * x
        tuch = ell(p, V3(0, 3.06, -.01), V3(.44, .27, .37)) - .034 * falte(quer * 44 + 1.2 * np.sin(x * 6 + ph[5])) - .010 * falte(quer * 97 + ph[6])
        d = smin(d, tuch, .04)
        kn = V3(-s * .40, 3.12, -.10)
        d = smin(d, np.linalg.norm(p - kn, axis=1) - .10 - .012 * falte(np.arctan2(y - kn[1], z - kn[2]) * 7), .03)
        d = smin(d, kapsel(p, kn, kn + V3(-s * .03, -.62, .02), .065, .115) - .016 * falte(x * 62 + 9 * y), .03)
        # Leib: Becken, Bauchmuskeln, Brustkorb, zur Seite geneigt
        ax = s * .08 * np.sin((y - 3.0) * 1.7)
        q = np.stack([(x - ax) / 1.20, y, (z + .03) / 1.12], 1)
        m = np.stack([np.abs(q[:, 0]), y, q[:, 2]], 1)
        t = smin(ell(q, V3(0, 3.26, .02), V3(.30, .26, .23)), ell(q, V3(0, 3.74, .00), V3(.37, .40, .27)), .14)
        t = smin(t, kapsel(m, V3(.05, 4.00, .04), V3(.35, 3.98, .04), .175, .16), .09)
        t = smin(t, ell(m, V3(.160, 3.88, -.190), V3(.165, .115, .095)), .030)      # Brust
        for i in range(3):
            t = smin(t, ell(m, V3(.064, 3.62 - .135 * i, -.248 + .012 * i), V3(.066, .066, .034)), .028)
        t = smin(t, ell(m, V3(.27, 3.60, -.09), V3(.080, .21, .13)), .04)          # Flanken
        for i in range(3):
            t = smin(t, kapsel(m, V3(.20, 3.72 - .085 * i, -.215), V3(.33, 3.76 - .085 * i, -.08), .024, .020), .035)
        t = smax(t, -kapsel(q, V3(0, 4.00, -.305), V3(0, 3.32, -.292), .014), .03)
        d = smin(d, t, .035)
        # Kopf gesenkt unter dem Kissen, wild gelockt, mit langem geteiltem Bart
        c = V3(s * .10, 4.40, -.20)
        h = rot_x(rot_z(p - c, s * .16), -.26)
        k = kopf(rot_y(h, s * .30) / 2.85, 'sophokles', ph[0]) * 2.85
        d = smin(d, kapsel(p, V3(s * .07, 4.02, .02), c, .16, .14), .05)
        ba = smin(kapsel(h, V3(-.045, -.17, -.12), V3(-.10, -.50, -.13), .095, .034), kapsel(h, V3(.045, -.17, -.12), V3(.075, -.55, -.12), .095, .030), .04)
        ba = ba - .018 * straehne(h[:, 0] * 66 + 5 * np.sin(h[:, 1] * 24 + ph[1]))
        ha = ell(h, V3(0, .05, .06), V3(.255, .235, .22))
        ha = ha - .034 * np.sin(h[:, 0] * 36 + ph[2]) * np.sin(h[:, 1] * 33 + ph[3]) * np.sin(h[:, 2] * 34 + ph[4]) - .012 * falte(h[:, 0] * 70 + 40 * h[:, 1])
        ha = smax(ha, -(h[:, 2] + .09), .03)
        k = smin(smin(k, ba, .02), ha, .02)
        d = smin(d, k, .015)
        # Pfeilerkern hinter dem Kopf, er trägt das Kissen
        d = smin(d, kasten(p, V3(0, 4.40, .16), (.25, .42, .15), .02), .03)
        for sx in (-1, 1):
            sh = V3(sx * .47 + s * .07, 4.02, .02)
            if s < 0:
                # verschränkte Arme: die Unterarme liegen vor dem Bart, die Hände fassen die Gegenschulter
                el, hd = V3(sx * .50, 3.93, -.40), V3(-sx * .20, 4.10 + .10 * (sx > 0), -.52 - .06 * (sx > 0))
                ri, zu = V3(-sx, .35, .15), V3(0, 0, 1.0)
            elif sx == s:
                el, hd = V3(sx * .66, 4.44, -.10), V3(sx * .36, 4.80, -.22)
                ri, zu = V3(-sx * .5, .55, -.1), V3(0, -.5, -.8)
            else:
                el, hd = V3(sx * .54, 4.36, -.36), V3(sx * .10, 4.70, -.46)
                ri, zu = V3(-sx, .25, .1), V3(0, -.4, .9)
            d = smin(d, ell(p, sh + V3(sx * .02, .02, 0), V3(.165, .165, .155)), .04)
            d = smin(d, kapsel(p, sh, el, .135, .098), .03)
            mi = (sh + el) / 2
            d = smin(d, ell(p, mi + V3(0, .02, -.05), V3(.105, .12, .11)), .03)
            d = smin(d, kapsel(p, el, el + (hd - el) * .45, .100, .098), .02)
            d = smin(d, kapsel(p, el + (hd - el) * .4, hd, .098, .058), .02)
            d = smin(d, hand(p / 2.6, hd / 2.6, ri, zu, sx, .5) * 2.6, .015)
        # gerippter Wulst und Deckplatte unter dem Gebälk
        a = np.arctan2(x / .46, -(z + .02) / .36)
        rr = np.hypot(x / .46, (z + .02) / .36)
        ki = np.hypot(np.maximum(rr - .72, 0) * .40, y - 4.82) - .115 - .022 * falte(a * 13 + ph[3])
        d = smin(d, np.maximum(ki, np.abs(y - 4.82) - .15), .015)
        return np.minimum(d, kasten(p, V3(0, 5.0, -.02), (.44, .05, .36), .015))


figuren.FIGUREN.update({'herme_a': Herme(51, 1), 'herme_b': Herme(52, -1)})


def leib(p, s=1):
    """kräftiger nackter Oberkörper, Einheit Körpergröße 1, Becken bei .53, leicht zur Seite s geneigt"""
    q = p * V3(2.85, 2.5, 2.6) + V3(0, 1.895, 0)
    y = q[:, 1]
    q = np.stack([q[:, 0] - s * .07 * np.sin((y - 3.0) * 1.7), y, q[:, 2] + .03], 1)
    m = np.stack([np.abs(q[:, 0]), y, q[:, 2]], 1)
    t = smin(ell(q, V3(0, 3.22, .02), V3(.30, .26, .23)), ell(q, V3(0, 3.72, .00), V3(.37, .40, .27)), .16)
    t = smin(t, kapsel(m, V3(.05, 3.98, .04), V3(.34, 3.98, .04), .17, .15), .10)
    t = smin(t, ell(m, V3(.155, 3.86, -.185), V3(.165, .115, .085)), .035)
    for i in range(3):
        t = smin(t, ell(m, V3(.062, 3.60 - .13 * i, -.245 + .012 * i), V3(.062, .062, .040)), .018)
    t = smax(t, -kapsel(q, V3(0, 3.98, -.30), V3(0, 3.30, -.29), .012), .03)
    return t / 2.85


def haupt(p, c, dreh, ph):
    """bärtiger Kopf mit nassem, zurückgestrichenem Haar; dreh = Neigung um x, y, z"""
    h = rot_y(rot_x(rot_z(p - c, dreh[2]), dreh[0]), dreh[1]) / 1.12
    k = kopf(h, 'sophokles', ph)
    ba = smin(kapsel(h, V3(-.014, -.055, -.040), V3(-.026, -.135, -.050), .029, .012), kapsel(h, V3(.014, -.055, -.040), V3(.018, -.145, -.045), .029, .011), .016)
    ba = ba - .005 * straehne(h[:, 0] * 210 + 5 * np.sin(h[:, 1] * 60 + ph))
    ha = ell(h, V3(0, .020, .018), V3(.070, .072, .072)) - .009 * straehne(h[:, 0] * 120 + ph) * np.sin(h[:, 1] * 95)
    # Haaransatz: über der Stirn weit vorn, an den Schläfen hinter dem Ohr
    ha = smax(ha, -(h[:, 2] + .012 + .75 * (h[:, 1] - .030)), .010)
    return smin(smin(k, ba, .008), ha, .010) * 1.12


def fischschwanz(p, P, r0, ph, d0=1e9):
    """schuppiger Schweif entlang der Punkte P mit zweiteiliger Flosse"""
    d = np.full(len(p), 1e9)
    n = len(P) - 1
    for i in range(n):
        a, b = P[i], P[i + 1]
        ra, rb = r0 * (1 - .78 * i / n), r0 * (1 - .78 * (i + 1) / n)
        d = smin(d, kapsel(p, a, b, ra, rb), .02)
    d = d - .0055 * np.abs(np.sin(p[:, 0] * 95 + ph) * np.sin(p[:, 1] * 95) * np.sin(p[:, 2] * 95 + ph))
    e, t = P[-1], P[-1] - P[-2]
    t = t / np.linalg.norm(t)
    q = np.cross(t, V3(0, 0, 1.0))
    q /= max(np.linalg.norm(q), 1e-6)
    for s in (-1, 1):
        f = e + t * .075 + q * s * .055
        x = (p - f) @ (t * .75 + q * s * .65)
        fl = np.linalg.norm(p - f, axis=1)
        z = (p - f) @ np.cross(t, q)
        d = smin(d, np.maximum(fl - .085, np.abs(z) - .014 - .006 * np.sin(x * 160 + ph)), .012)
    return d


class Triton:
    """auf dem Fels sitzender Triton, bläst in das Muschelhorn, zwei Fischschweife legen sich um den Stein. Höhe rund 1"""

    nz, tris = 230, 15000

    def __init__(self, seed, seite=1):
        self.ph, self.s = np.random.default_rng(seed).uniform(0, 6.28, 6), seite
        self.lo, self.hi = V3(-.46, -.42, -.48), V3(.46, .66, .34)

    def __call__(self, p):
        s, ph = self.s, self.ph
        q = p + V3(0, .50, 0)                                   # Becken bei null
        d = leib(rot_y(q, s * .25), s)
        # Hüftschurz aus Tang
        a = np.arctan2(p[:, 0], -p[:, 2])
        tang = (np.hypot(p[:, 0] / .150, p[:, 2] / .125) - 1) * .125 - .014 * falte(a * 11 + p[:, 1] * 25 + ph[0])
        d = smin(d, np.maximum(tang, np.abs(p[:, 1] - .01 + .025 * np.cos(a * 6)) - .065), .02)
        for sx in (-1, 1):
            P = [V3(sx * .065, .01, -.03), V3(sx * .150, -.03, -.20), V3(sx * .235, -.16, -.24), V3(sx * .250, -.29, -.12), V3(sx * .330, -.32, -.02), V3(sx * .390, -.24, .02)]
            d = smin(d, fischschwanz(p, P, .095, ph[1] + sx), .03)
        # Kopf zur Seite gewandt, Horn am Mund
        c = V3(-s * .015, .405, -.045)
        d = smin(d, kapsel(p, V3(0, .29, .0), c, .048, .044), .02)
        d = smin(d, haupt(p, c, (.10, -s * .75, s * .10), ph[2]), .008)
        mund = c + V3(s * .055, -.025, -.050)
        ende = mund + V3(s * .165, .085, -.110)
        ax = (ende - mund) / np.linalg.norm(ende - mund)
        t = (p - mund) @ ax
        rad = np.linalg.norm(p - mund - t[:, None] * ax, axis=1)
        horn = np.maximum(rad - (.010 + .30 * np.clip(t, 0, 1) ** 1.1) - .006 * np.sin(t * 150), np.maximum(-t, t - .235)) * .8
        horn = np.maximum(horn, -(np.maximum(rad - .055, .19 - t)))
        d = np.minimum(d, horn)
        for sx in (-1, 1):
            sh = V3(sx * .150, .300, .010)
            if sx == s:
                el, ha = V3(sx * .285, .235, -.085), mund + ax * .125 + V3(0, -.035, 0)
            else:
                el, ha = V3(sx * .255, .150, -.060), V3(sx * .150, .045, -.185)
            d = smin(d, kapsel(p, sh, el, .046, .034), .018)
            d = smin(d, kapsel(p, el, ha, .036, .021), .010)
            d = smin(d, hand(p, ha, V3(-sx * .5, .3, -.6), V3(0, .8, -.4), sx, .5), .006)
        # Fels unter dem Sitz
        fe = ell(p, V3(0, -.24, .06), V3(.27, .25, .24)) - .035 * np.sin(p[:, 0] * 23 + ph[3]) * np.sin(p[:, 1] * 19 + ph[4]) * np.sin(p[:, 2] * 21) - .022 * np.abs(np.sin(p[:, 0] * 27 + 17 * p[:, 1] + ph[5])) - .012 * np.abs(np.sin(p[:, 1] * 52 + 25 * p[:, 2]))
        return smin(d, fe, .012)


class Meerpaar:
    """Neptun mit Amphitrite oder Triton mit Nereide unter dem geblähten Segeltuch, Höhe rund 1.15"""

    nz, tris = 250, 20000

    def __init__(self, seed, seite=1, dreizack=True):
        self.ph, self.s, self.dz = np.random.default_rng(seed).uniform(0, 6.28, 6), seite, dreizack
        self.frau = Nymphe(seed + 1, -seite, .35 * seite, rechts=(V3(.165, .700, -.030), V3(.190, .610, -.120), V3(.2, .2, -1), V3(0, 1, 0), .3),
                           links=(V3(-.165, .700, -.030), V3(-.190, .610, -.120), V3(-.2, .2, -1), V3(0, 1, 0), .3))
        self.lo, self.hi = V3(-.50, -.012, -.40), V3(.50, 1.24, .40)

    def __call__(self, p):
        s, ph = self.s, self.ph
        # Mann hinten auf dem Fels, ein Bein höher gestellt
        o = V3(s * .115, .150, .070)
        q = p - o
        d = leib(q, -s)
        for sx, kn, fu in ((s, V3(s * .105, .300, -.120), V3(s * .120, .070, -.060)), (-s, V3(-s * .070, .280, -.030), V3(-s * .080, .010, .030))):
            hf = V3(sx * .060, .500, 0)
            d = smin(d, kapsel(q, hf, kn, .076, .052), .03)
            d = smin(d, kapsel(q, kn, fu, .050, .030), .012)
            d = smin(d, ell(q, fu + V3(0, -.012, -.045), V3(.028, .022, .062)), .012)
        a = np.arctan2(q[:, 0], -q[:, 2])
        tu = (np.hypot(q[:, 0] / .150, q[:, 2] / .125) - 1) * .125 - .012 * falte(a * 9 + q[:, 1] * 34 + ph[0])
        d = smin(d, smax(tu, np.abs(q[:, 1] - .470 - .030 * np.sin(a * 2 + ph[4])) - .085 - .012 * np.cos(a * 9 + ph[0]), .012), .02)
        c = V3(s * .010, .935, -.020)
        d = smin(d, kapsel(q, V3(0, .82, 0), c, .046, .042), .02)
        d = smin(d, haupt(q, c, (.08, s * .35, -s * .10), ph[1]), .008)
        ha = V3(s * .275, .830, -.110)
        for sh, el, h in ((V3(s * .150, .830, .010), V3(s * .270, .735, -.020), ha), (V3(-s * .150, .830, .010), V3(-s * .255, .745, -.090), V3(-s * .215, .640, -.190))):
            d = smin(d, kapsel(q, sh, el, .046, .034), .018)
            d = smin(d, kapsel(q, el, h, .036, .022), .010)
            d = smin(d, hand(q, h, V3(0, .6, -.6), V3(0, .3, -1), 1 if h[0] > 0 else -1, .6), .006)
        if self.dz:
            st = V3(s * .290, .10, -.130)
            sp = V3(s * .262, 1.02, -.100)
            d = np.minimum(d, kapsel(q, st, sp, .011))
            for k in (-1, 0, 1):
                d = np.minimum(d, kapsel(q, sp + V3(k * .040, -.02 if k == 0 else .01, 0), sp + V3(k * .046, .085, 0), .009, .005))
            d = np.minimum(d, kapsel(q, sp + V3(-.042, .008, 0), sp + V3(.042, .008, 0), .010))
        # Frau vorn auf der anderen Seite, an ihn gelehnt
        f = rot_z(p - V3(-s * .135, .075, -.105), -s * .14)
        d = smin(d, self.frau(f / .86) * .86, .006)
        # Tuch bläht sich hinter beiden über die Köpfe
        m = V3(-s * .05, .76, .20)
        k = p - m
        an = np.arctan2(k[:, 0], k[:, 1])
        r = np.hypot(k[:, 0] / .39, k[:, 1] / .45)
        seg = np.abs(r - 1 + .10 * np.clip(-k[:, 2] / .12, -1, 1)) * .38 - .017 - .010 * falte(an * 7 + 40 * k[:, 2] + ph[2])
        seg = np.maximum(seg, np.abs(k[:, 2] - .02) - .125 - .02 * np.sin(an * 5 + ph[3]))
        seg = np.maximum(seg, -(k[:, 1] + .10 + .35 * s * k[:, 0]))
        d = smin(d, seg * .8, .012)
        # Felssockel mit Delphinkopf
        fe = ell(p, V3(0, .05, .02), V3(.36, .17, .28)) - .026 * np.sin(p[:, 0] * 25 + ph[4]) * np.sin(p[:, 1] * 23) * np.sin(p[:, 2] * 22 + ph[5]) - .018 * np.abs(np.sin(p[:, 0] * 31 + 20 * p[:, 2] + ph[1])) - .012 * np.abs(np.sin(p[:, 1] * 60 + 30 * p[:, 0]))
        d = smin(d, fe, .015)
        d = smin(d, ell(p, V3(s * .20, .10, -.24), V3(.085, .070, .120)), .03)
        return np.maximum(d, -.010 - p[:, 1])


figuren.FIGUREN.update({'triton_a': Triton(61, 1), 'triton_b': Triton(62, -1), 'paar_a': Meerpaar(71, 1), 'paar_b': Meerpaar(72, -1, False)})


# ----- Prunkkartuschen, Kapitelle und Herkules der beiden großen Zwingerpavillons. Maße in Metern, Rückseite bei z = 0
def spirale(p, c, R, k, umlauf, anf, sinn, zm, t):
    """eingerollte Volute: Wulst entlang einer logarithmischen Spirale um c, außen Radius R, Stärke t"""
    x, y = p[:, 0] - c[0], p[:, 1] - c[1]
    r = np.maximum(np.hypot(x, y), 1e-6)
    a = (sinn * np.arctan2(y, x) - anf) % (2 * math.pi)
    n = np.round((np.log(R / r) / k - a) / (2 * math.pi))
    th = np.clip(a + 2 * math.pi * np.clip(n, 0, None), 0, umlauf)
    q = R * np.exp(-k * th)
    b = anf + th
    dx, dy = x - q * np.cos(b), y - sinn * q * np.sin(b)
    s = t * (.45 + .55 * np.exp(-k * th))
    zz = zm - .5 * t * (1 - np.exp(-k * th)) * 2
    # nach hinten durchgezogen, sonst schwebte das Rollwerk vor der Wand
    dz = p[:, 2] - np.clip(p[:, 2], zz, 0)
    d = np.sqrt(dx * dx + dy * dy + dz * dz * .7) - s
    dz = p[:, 2] - np.clip(p[:, 2], zm - .4 * t, 0)
    return smin(d, np.sqrt(x * x + y * y + dz * dz) - s * 1.25, .02)


def wulst(p, a, b, r0, r1):
    """Kapsel, die nach hinten bis zur Wand (z = 0) durchgezogen ist"""
    e = (b - a)[:2]
    h = np.clip(((p[:, 0] - a[0]) * e[0] + (p[:, 1] - a[1]) * e[1]) / (e @ e), 0, 1)
    zc = a[2] + h * (b[2] - a[2])
    dz = p[:, 2] - np.clip(p[:, 2], zc, 0)
    return np.sqrt((p[:, 0] - a[0] - h * e[0]) ** 2 + (p[:, 1] - a[1] - h * e[1]) ** 2 + dz * dz) - (r0 + (r1 - r0) * h)


def blatt(p, a, m, b, r):
    """Akanthusblatt: Bogen von a über m nach b, gekerbter Rand, Spitze nach vorn gerollt"""
    a, m, b = V3(*a), V3(*m), V3(*b)
    d = smin(wulst(p, a, m, r * .75, r), wulst(p, m, b, r, r * .35), r * .6)
    t = b - a
    l = (p - a) @ (t / np.linalg.norm(t))
    return d - r * .22 * np.abs(np.sin(l / r * 2.1)) + r * .10


def krone(p, c, r, h):
    """Königskrone mit Bügeln, Reif und Kugel"""
    q = p - V3(*c)
    rr, a, y = np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 0], -q[:, 2]), q[:, 1] / h
    form = r * (1 + .28 * np.sin(np.clip(y, 0, 1) * 2.3))
    ob = np.sqrt(np.clip(1 - np.clip((y - .45) / .42, 0, 1) ** 2, 0, 1))
    d = np.maximum(np.abs(rr - form * ob) - .11 * r, np.abs(np.sin(a * 4)) * rr * .25 - .13 * r) * .8
    d = np.maximum(d, np.maximum(q[:, 1] - .92 * h, -q[:, 1]))
    reif = np.maximum(np.abs(rr - r) - .09 * r, np.abs(q[:, 1] - .09 * h) - .09 * h)
    lil = np.maximum(np.abs(rr - r * 1.12) - .06 * r, np.abs(q[:, 1] - .30 * h) - .16 * h * (.4 + .6 * np.abs(np.cos(a * 4))))
    kis = ell(q, V3(0, .40 * h, 0), V3(.92 * r, .42 * h, .92 * r))
    d = smin(smin(d, reif, .02), smin(lil, kis, .02), .02)
    return smin(d, np.linalg.norm(q - V3(0, .95 * h, 0), axis=1) - .11 * h, .02)


class Fama:
    """geflügelte Ruhmesgöttin mit Posaune, schräg auf einer Wolke am Giebel; Körperhöhe 1"""

    nz, tris = 250, 8000

    def __init__(self, seed, seite, neig):
        s = self.s = seite
        self.w = neig
        hoch, tief = (V3(s * .185, .845, -.060), V3(s * .120, .905, -.175), V3(-s * .3, .5, -.6), V3(0, 1, 0), .6), (V3(-s * .165, .660, -.020), V3(-s * .100, .560, -.115), V3(s * .2, -.4, -1), V3(0, 1, 0), .4)
        self.k = Nymphe(seed, s, .60 * s, rechts=hoch if s > 0 else tief, links=tief if s > 0 else hoch)
        self.lo, self.hi = V3(-.74, -.10, -.42), V3(.74, 1.42, .24)

    def __call__(self, p):
        s = self.s
        q = rot_z(p, self.w)
        d = self.k(q)
        for sx, w, l in ((1, .50, 1.0), (-1, .62, .92)):
            # Flügel: Deckfedern am Bug, die Schwungfedern werden nach außen länger
            o = V3(sx * .045, .765, .075)
            bug = V3(sx * (.20 + .10 * w), 1.02, .110)
            d = smin(d, kapsel(q, o, bug, .040, .032), .02)
            for i in range(9):
                a = 1.25 - .21 * i
                f = o + (bug - o) * (1 - i / 10)
                e = f + V3(sx * math.sin(1.9 - a) * (.37 - .018 * i), math.cos(1.9 - a) * (.37 - .018 * i), .030 - .010 * (i % 2)) * l
                # flache Feder mit Kiel, jede liegt halb über der nächsten
                fe = kapsel(q * V3(1, 1, 2.6), f * V3(1, 1, 2.6), e * V3(1, 1, 2.6), .052, .034) * .6
                d = smin(d, smin(fe, kapsel(q, f, e, .010, .005) - .006, .006), .004)
        a, b = V3(s * .045, .925, -.100), V3(s * .52, 1.05, -.30)
        d = np.minimum(d, kapsel(q, a, b, .013, .017))
        d = np.minimum(d, kapsel(q, a + (b - a) * .86, b, .014, .058))
        wo = ell(p, V3(-s * .02, .02, .04), V3(.26, .11, .20)) - .030 * np.sin(p[:, 0] * 22 + 1) * np.sin(p[:, 1] * 24) * np.sin(p[:, 2] * 21)
        return smin(d, wo, .04)


class Prunkwappen:
    """Giebelgruppe: bekrönte Kartusche im Lorbeerkranz, Rollwerk und Akanthus, Volutenkonsole als Schlussstein (die Famen stehen einzeln davor).
    Breite 5,2, Höhe 5,5; y = 0 liegt am Scheitel der Bogenleibung"""

    nz, tris = 270, 16000

    def __init__(self, seed=5, schwerter=False):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.schw = schwerter
        self.lo, self.hi = V3(-2.75, -.62, -1.30), V3(2.75, 5.55, .10)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        ax = np.abs(x)
        m = np.stack([ax, y, z], 1)
        # Schild mit Relief: Wappen in zwei Reihen oder gekreuzte Kurschwerter
        c = V3(0, 2.62, -.18)
        d = ell(p, c, V3(.62, .86, .36))
        r = np.hypot(x / .50, (y - 2.62) / .70)
        if self.schw:
            for s in (-1, 1):
                d = smin(d, kapsel(p, V3(-s * .30, 2.12, -.44), V3(s * .30, 3.18, -.44), .042, .030), .015)
                d = smin(d, kapsel(p, V3(-s * .30, 2.36, -.50), V3(-s * .10, 2.24, -.52), .030), .012)
        else:
            # Quadriertes Schild: Adler und Reiter über Kreuz, in der Mitte der sächsische Herzschild mit Rautenkranz
            d = smin(d, np.maximum(np.minimum(np.abs(x), np.abs(y - 2.62)) - .018, np.maximum(r - 1, 0) * .5 + np.abs(z + .53 - .10 * r * r) - .035), .012)
            for sx, sy, ad in ((-1, 1, True), (1, -1, True), (1, 1, False), (-1, -1, False)):
                o = V3(sx * .225, 2.62 + sy * .33, -.50)
                if ad:
                    T = ((0, 0, .035, .15), (0, .16, .035, .045), (-.10, .04, .05, .12), (.10, .04, .05, .12), (0, -.17, .07, .05))
                else:
                    T = ((0, -.02, .12, .06), (.10, .07, .04, .07), (-.02, .12, .045, .08), (-.09, -.14, .025, .09), (.08, -.14, .025, .09))
                for u, v, a0, b0 in T:
                    d = smin(d, ell(p, o + V3(u, v, -.02 + .07 * (abs(sx * .225 + u) > .25)), V3(a0 * 1.25, b0 * 1.2, .085)), .008)
            he = ell(p, V3(0, 2.62, -.53), V3(.17, .22, .10)) - .014 * np.sin(y * 70)
            d = np.minimum(d, he)
        # Lorbeerkranz
        a = np.arctan2(x / .74, -(y - 2.62) / 1.0)
        kr = np.hypot((np.hypot(x / .74, (y - 2.62) / 1.0) - 1) * .82, z + .34) - .085 - .045 * np.abs(np.sin(a * 17)) - .015 * np.sin(a * 34 + 9 * z)
        d = smin(d, kr, .03)
        d = smin(d, krone(p, (0, 4.16, -.40), .44, .92), .04)
        d = smin(d, kapsel(m, V3(0, 4.06, -.34), V3(.42, 4.10, -.30), .15, .12), .06)
        # Rollwerk: große C-Bögen oben, an den Flanken und unter dem Schild
        for cx, cy, R, anf, sinn, zm, t in ((.98, 3.72, .40, 2.6, -1, -.36, .115), (1.22, 2.62, .36, 1.2, -1, -.30, .10), (1.05, 1.72, .42, -2.4, 1, -.36, .12), (.52, 1.18, .30, .8, 1, -.42, .10), (.56, .28, .44, 2.2, -1, -.40, .13)):
            d = smin(d, spirale(m, (cx, cy), R, .16, 9.0, anf, sinn, zm, t), .04)
        for A in (((.62, 3.55, -.2), (.95, 3.35, -.30), (1.42, 3.05, -.2), .12), ((.70, 1.9, -.2), (.98, 2.15, -.30), (1.30, 2.35, -.2), .12)):
            d = smin(d, blatt(m, *A), .06)
        # Konsole mit Pfeifen als Schlussstein, sie greift über den Bogenrand hinab
        # Grundplatte hält das Ornament zusammen
        th = np.arctan2(x, y - 3.9)
        mu = np.maximum(np.hypot(x * .92, y - 3.9) - 1.42 - .07 * np.cos(th * 15), 3.6 - y)
        d = smin(d, np.maximum(mu, np.abs(z + .02) - .14 - .06 * np.cos(th * 15)) * .8, .05)
        gp = np.maximum((np.hypot(x / 1.45, (y - 2.55) / 1.75) - 1) * 1.4 - .05 * np.cos(np.arctan2(x, y - 2.55) * 14), np.abs(z + .02) - .13)
        d = smin(d, gp, .05)
        ko = np.maximum(np.maximum(ax - .20 - .04 * np.cos(y * 3), np.abs(z + .24 + .10 * np.sin(y * 2.2)) - .34), np.maximum(-.16 - y, y - 1.35)) - .035 * np.cos(x * 62)
        d = smin(d, ko, .05)
        # Federbusch und Palmwedel oben links, darunter Akanthus auf beiden Seiten
        for i in range(6):
            w = 2.05 + .20 * i
            e = V3(-.95 + 1.02 * math.cos(w), 3.30 + 1.02 * math.sin(w), -.42 - .05 * (i % 2))
            d = smin(d, blatt(p, (-.95, 3.30, -.18), (-.95 + .62 * math.cos(w - .12), 3.30 + .62 * math.sin(w - .12), -.32), e, .115), .02)
        for i in range(4):
            w = -.35 + .33 * i
            e = V3(.90 + .80 * math.cos(w), 3.95 + .80 * math.sin(w), -.34)
            d = smin(d, blatt(p, (.90, 3.95, -.15), (.90 + .5 * math.cos(w - .1), 3.95 + .5 * math.sin(w - .1), -.26), e, .10), .02)
        for sx in (-1, 1):
            for i in range(4):
                a0 = (sx * (.95 + .33 * i), .62 - .20 * i, -.16)
                d = smin(d, blatt(p, a0, (sx * (1.16 + .33 * i), .92 - .22 * i, -.30), (sx * (1.42 + .30 * i), .74 - .30 * i, -.34), .115), .03)
        d = d + .010 * np.sin(x * 21 + self.ph[2]) * np.sin(y * 19 + self.ph[3])
        return np.maximum(d, z - .06)


class Bogenkartusche:
    """breite Kartusche über einem Bogen: Schild mit Krone, Schwingen, Fruchtgehänge bis auf die Kapitelle; Breite 3,9, Höhe 2,35"""

    nz, tris = 170, 8000

    def __init__(self, seed=6, gesicht=False, schmal=False):
        self.ph, self.g, self.schmal = np.random.default_rng(seed).uniform(0, 6.28, 6), gesicht, schmal
        b = 1.42 if schmal else 2.05
        self.lo, self.hi = V3(-b, -.42 if schmal else -.12, -.80), V3(b, 2.42, .08)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        c = V3(0, .98, -.14)
        if self.g:
            d = maske(p - V3(0, .50, -.10), 1.02)
        else:
            d = ell(p, c, V3(.40, .52, .30))
            for u, v, a0, b0 in ((0, -.02, .07, .22), (.03, .26, .06, .07), (-.15, .08, .09, .20), (.15, .08, .09, .20), (0, -.28, .13, .08)):
                d = smin(d, ell(p, c + V3(u, v, -.29 + .05 * abs(u) / .14), V3(a0, b0, .09)), .010)
        r = np.hypot(x / .50, (y - .98) / .64)
        d = smin(d, np.hypot((r - 1) * .56, z + .20) - .075 - .02 * np.abs(np.sin(np.arctan2(x, y - .98) * 12)), .03)
        d = smin(d, krone(p, (0, 1.72, -.28), .27, .60), .03)
        for cx, cy, R, anf, sinn, zm, t in ((.62, 1.55, .25, 2.6, -1, -.26, .075), (.74, .92, .24, 1.0, -1, -.24, .07), (.50, .34, .27, -2.2, 1, -.26, .08)):
            d = smin(d, spirale(m, (cx, cy), R, .16, 8.5, anf, sinn, zm, t), .03)
        if self.schmal:
            # Seitengiebel: große C-Bögen und Muschelwerk statt der Schwingen, das Gehänge schmiegt sich an den Fensterbogen
            for cx, cy, R, anf, sinn, zm, t in ((.98, 1.28, .34, 2.2, -1, -.22, .09), (1.02, .42, .32, -1.6, 1, -.22, .085)):
                d = smin(d, spirale(m, (cx, cy), R, .15, 9.0, anf, sinn, zm, t), .03)
            th = np.arctan2(x, y - 1.55)
            mu = np.maximum(np.hypot(x, y - 1.55) - .74 - .035 * np.cos(th * 18), 1.45 - y)
            d = smin(d, np.maximum(mu, np.abs(z + .02) - .14 - .05 * np.cos(th * 18)) * .8, .03)
            gp = np.maximum(np.hypot(x / 1.15, (y - .95) / .95) - 1, np.abs(z + .02) - .10) * .9
            d = smin(d, gp, .04)
        for i in range(0 if self.schmal else 6):
            w = .95 - .24 * i
            e = V3(.70 + 1.10 * math.cos(w), 1.12 + .86 * math.sin(w), -.34 - .04 * (i % 2))
            d = smin(d, blatt(m, (.62, 1.10, -.14), (.70 + .66 * math.cos(w + .10), 1.12 + .56 * math.sin(w + .10), -.27), e, .085), .018)
        # Fruchtgehänge folgt dem Bogen
        t = np.clip((ax - .45) / 1.45, 0, 1)
        ym = .62 - .62 * t ** 1.8 - .10 * np.sin(t * math.pi * 2)
        if self.schmal:
            ym = .30 - .75 * np.clip((ax - .3) / 1.1, 0, 1) ** 1.6
        g = np.sqrt((y - ym) ** 2 + (z + .20) ** 2) - (.10 + .055 * np.sin(t * math.pi)) - .034 * np.sin(x * 29 + y * 13 + self.ph[2]) * np.sin(y * 31 - x * 11 + self.ph[3]) - .014 * np.sin(x * 57 - y * 23)
        g = np.maximum(g, np.maximum(.40 - ax, ax - (1.32 if self.schmal else 1.94))) * .8
        d = smin(d, g, .03)
        return np.maximum(d, z - .05)


class Zierkapitell:
    """Pilasterkopf des Pöppelmannbaus: zwei Voluten, Maske, darunter ein Tuch mit Blättern und Früchten; Breite 0,8, Höhe 1,7"""

    nz, tris = 150, 2600

    def __init__(self, seed):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 6)
        self.lo, self.hi = V3(-.46, -.03, -.36), V3(.46, 1.72, .06)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = kasten(p, V3(0, 1.655, -.09), (.42, .045, .15), .012)
        d = smin(d, spirale(m, (.27, 1.46), .15, .17, 9.0, 1.2, -1, -.17, .045), .02)
        d = smin(d, maske(p - V3(0, 1.06, -.05), .52), .02)
        for i in range(3):
            d = smin(d, blatt(m, (.05 + .10 * i, 1.10, -.05), (.10 + .12 * i, 1.24, -.13), (.16 + .12 * i, 1.16 - .03 * i, -.18), .052), .015)
        # Tuch mit Früchten, nach unten schmaler
        t = np.clip(y / 1.1, 0, 1)
        b = .045 + .21 * t ** .8
        g = np.hypot(x / b, (z + .03) / (.07 + .10 * t)) - 1
        g = g * .5 * (b + .05) - .030 * np.sin(x * 38 + self.ph[0]) * np.sin(y * 34 + self.ph[1]) * (.4 + .6 * t) - .016 * falte(x * 60 + 3 * np.sin(y * 9 + self.ph[2]))
        d = smin(d, np.maximum(g, np.maximum(-y, y - 1.12)) * .75, .03)
        for i in range(4):
            d = smin(d, blatt(p, (0, .95 - .24 * i, -.10), ((-1) ** i * .11, .86 - .24 * i, -.20), ((-1) ** i * .20 * (1 - .18 * i), .70 - .24 * i, -.18), .058 - .007 * i), .015)
        return np.maximum(d, z - .04)


class Blumenvase:
    """Korbvase mit hohem Blumenkegel (Attika, Giebel und Brüstungen der Pavillons); Höhe 1"""

    nz, tris = 130, 2600

    def __init__(self, seed):
        r = np.random.default_rng(seed)
        self.B = []
        for i in range(46):
            h = (i + .5) / 46
            a = i * 2.39996
            q = .235 * (1 - h) ** .62 + .012
            self.B.append((V3(q * math.cos(a), .50 + .44 * h, q * math.sin(a)), .066 - .022 * h + r.uniform(-.008, .008)))
        self.lo, self.hi = V3(-.42, -.01, -.34), V3(.42, 1.03, .34)

    def __call__(self, p):
        rr, a, y = np.hypot(p[:, 0], p[:, 2]), np.arctan2(p[:, 0], p[:, 2]), p[:, 1]
        R = np.interp(y, [0, .05, .07, .12, .17, .24, .34, .44, .50, .53], [.17, .17, .12, .075, .11, .18, .20, .235, .30, .29])
        d = np.maximum((rr - R - .014 * np.cos(a * 11) * ((y > .17) & (y < .49))) * .7, np.maximum(-y, y - .53))
        d = smin(d, kapsel(p, V3(0, .45, 0), V3(0, .92, 0), .17, .02), .03)
        for c, r in self.B:
            q = p - c
            k = np.linalg.norm(q, axis=1)
            d = np.minimum(d, k - r - .008 * np.sin(q[:, 0] * 90) * np.sin(q[:, 1] * 90 + 1) * (k < r * 1.6))
        for s in (-1, 1):
            q = p - V3(s * .27, .38, 0)
            d = smin(d, np.hypot(np.hypot(q[:, 0], q[:, 1]) - .075, q[:, 2]) - .024, .02)
        return d


class Herkules:
    """Hercules Saxonicus trägt kniend die Himmelskugel, Steinsockel wie Fels, ein Fell um die Hüften; Körpermaß 1, Gesamthöhe 1,62"""

    nz, tris = 260, 18000

    def __init__(self, seed=9):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 6)
        self.lo, self.hi = V3(-.38, -.01, -.36), V3(.38, 1.64, .38)

    def __call__(self, p):
        ph = self.ph
        q = p - V3(0, -.10, .02)
        d = leib(rot_x(q - V3(0, .53, 0), .16) + V3(0, .53, 0), 1)
        # rechtes Bein aufgestellt, linkes kniet auf dem Fels
        for a, b, c in ((V3(.065, .50, 0), V3(.120, .43, -.205), V3(.110, .19, -.150)), (V3(-.065, .50, 0), V3(-.095, .27, -.115), V3(-.090, .22, .095))):
            d = smin(d, kapsel(q, a, b, .078, .055), .03)
            d = smin(d, kapsel(q, b, c, .052, .032), .012)
            d = smin(d, ell(q, c + V3(0, -.012, -.040), V3(.028, .024, .060)), .012)
        a = np.arctan2(q[:, 0], -q[:, 2])
        f = (np.hypot(q[:, 0] / .155, (q[:, 2] - .01) / .130) - 1) * .13 - .012 * falte(a * 8 + q[:, 1] * 30 + ph[0])
        d = smin(d, smax(f, np.abs(q[:, 1] - .485 - .03 * np.sin(a * 2)) - .085, .012), .02)
        d = smin(d, kapsel(q, V3(.13, .47, .04), V3(.17, .22, .05), .045, .065) - .010 * falte(q[:, 0] * 130 + ph[1]), .03)
        c = V3(-.045, .925, -.115)
        d = smin(d, kapsel(q, V3(0, .80, -.03), c, .050, .046), .02)
        d = smin(d, haupt(q, c, (.35, .45, .20), ph[2]), .008)
        K = V3(.03, 1.405, .03)
        for sx in (-1, 1):
            sh, el, h = V3(sx * .150, .815, -.035), V3(sx * .270, .955, -.055), V3(sx * .205 + .03, 1.200, -.105)
            d = smin(d, ell(q, sh, V3(.060, .060, .058)), .025)
            d = smin(d, kapsel(q, sh, el, .050, .037), .018)
            d = smin(d, kapsel(q, el, h, .039, .024), .010)
            d = smin(d, hand(q, h, V3(-sx * .4, .8, .3), V3(-sx * .8, .2, .3), sx, .2), .006)
        d = np.minimum(d, np.linalg.norm(q - K, axis=1) - .295)
        fe = smin(kapsel(p, V3(0, .02, .02), V3(0, .22, .06), .24, .14), kapsel(p, V3(.05, .02, .04), V3(-.02, .42, .06), .15, .10), .06)
        fe = fe - .020 * np.sin(p[:, 0] * 27 + ph[3]) * np.sin(p[:, 1] * 25) * np.sin(p[:, 2] * 26 + ph[4]) - .010 * np.abs(np.sin(p[:, 1] * 50 + 20 * p[:, 0]))
        d = smin(d, fe, .015)
        return np.maximum(d, -.008 - p[:, 1])


figuren.FIGUREN.update({'prunk_a': Prunkwappen(5), 'prunk_b': Prunkwappen(7, True), 'bogen_a': Bogenkartusche(6), 'bogen_b': Bogenkartusche(8, True, True),
                        'blumen': Blumenvase(95),
                        'kapitell_a': Zierkapitell(91), 'kapitell_b': Zierkapitell(92), 'herkules': Herkules(),
                        'fama_l': Fama(81, -1, -.32), 'fama_r': Fama(82, 1, .28)})


# ----- Kronentor: vergoldete Kuppelzier und Bildhauerschmuck der Giebel. Maße in Metern
KUPPEL = [(3.30, 21.15), (3.42, 21.45), (3.50, 21.85), (3.50, 22.25), (3.38, 22.65), (3.08, 23.05), (2.58, 23.38), (1.95, 23.60), (1.42, 23.74)]
KUPPEL_ECKE = .53       # Das Achteck der Kuppel ist ein Quadrat mit gekappten Ecken: halbe Breite der vier großen Seiten im Verhältnis zu ihrem Achsabstand


class Rippe:
    """vergoldete Akanthusranke auf einem Kuppelgrat; Ursprung in der Turmachse auf Höhe 0, der Grat liegt bei -z"""

    nz, tris = 200, 5000
    # Lappen je Blatthälfte nach dem Frontfoto: Fuß am Grat, Scheitel des Bogens (Abstand, Lage), Spitze (Abstand, Lage), Halbmesser
    LAPPEN = ((3.15, .18, 2.26, .77, 2.40, .120), (3.17, .26, 2.52, .66, 2.63, .090), (3.20, .24, 2.80, .46, 2.92, .070),
              (2.62, .14, 1.93, .42, 2.03, .085), (2.40, .20, 1.42, .60, 1.57, .105), (2.25, .22, 1.66, .50, 1.79, .075),
              (1.90, .20, 1.02, .59, 1.20, .100), (1.62, .17, .58, .74, .84, .120), (1.30, .10, .40, .50, .50, .105), (1.00, .02, .42, .22, .40, .090))

    def __init__(self, seite=1):
        self.seite = seite          # auf dieser Seite des Grats liegt die große Kuppelfläche, sie fällt steiler ab
        k = math.hypot(1, KUPPEL_ECKE)
        self.C = np.array([(r * k, y) for r, y in KUPPEL])[::-1]
        self.L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.C, axis=0), axis=1))])
        self.lo, self.hi = V3(-1.02, 21.10, -4.28), V3(1.02, 24.06, -1.50)

    def __call__(self, p):
        # Abwicklung: u läuft auf dem Grat von oben nach unten, w ist der Abstand von der Kupferhaut
        r, y = -p[:, 2], p[:, 1]
        best, u, w = np.full(len(p), 1e9), np.zeros(len(p)), np.zeros(len(p))
        for i in range(len(self.C) - 1):
            a, e = self.C[i], self.C[i + 1] - self.C[i]
            l = np.linalg.norm(e)
            t = ((r - a[0]) * e[0] + (y - a[1]) * e[1]) / (l * l)
            t = np.clip(t, 0 if i else -1, 1 if i < len(self.C) - 2 else 2)
            dx, dy = r - a[0] - t * e[0], y - a[1] - t * e[1]
            d = np.hypot(dx, dy)
            m = d < best
            best = np.where(m, d, best)
            u = np.where(m, self.L[i] + t * l, u)
            w = np.where(m, d * np.sign(dx * -e[1] + dy * e[0]), w)
        ax = np.abs(p[:, 0])
        fall = np.where(p[:, 0] * self.seite > 0, .50, .29) * ax
        q = np.stack([ax, u, -(w + fall)], 1)                 # die Kuppelflächen fallen vom Grat nach beiden Seiten ab
        # Das Blatt wächst von unten: Lappen steigen vom Grat auf, biegen nach außen und rollen an der Spitze zur Kuppel zurück.
        # Zwei tiefe Buchten gliedern sie in drei Gruppen, dort liegt das dunkle Kupfer frei
        k = np.array([1, 1, 1.8])                               # Lappen sind flach wie getriebenes Blech
        d = kapsel(q, V3(0, .55, -.10), V3(0, 3.20, -.10), .035, .060)
        d = smin(d, kapsel(q * k, V3(0, .80, -.05), V3(0, 2.90, -.05), .17, .13) * .7, .03)
        for u0, x1, u1, x2, u2, r in self.LAPPEN:
            A, M, E = V3(.03, u0, -.05), V3(x1, u1, -.17), V3(x2, u2, -.07)
            P = [A * (1 - s) ** 2 + M * 2 * s * (1 - s) + E * s * s for s in (0, .28, .52, .76, 1)]
            R = [r * f for f in (.35, .80, 1.0, .85, .40)]
            l = np.full(len(q), 1e9)
            for j in range(4):
                l = np.minimum(l, kapsel(q * k, P[j] * k, P[j + 1] * k, R[j], R[j + 1]) * .7)
                # Mittelrippe jedes Lappens als feiner Grat
                l = smin(l, kapsel(q, P[j] - V3(0, 0, R[j] * .52), P[j + 1] - V3(0, 0, R[j + 1] * .52), .014, .010), .012)
            d = smin(d, l, .010)
        # unten teilen sich die Stiele in zwei Voluten mit Kugeln an den Enden, dazwischen eine Perlenreihe
        S = [V3(*c) for c in ((.05, 2.70, -.07), (.075, 3.20, -.08), (.10, 3.52, -.08), (.19, 3.71, -.08), (.31, 3.72, -.08), (.40, 3.60, -.09))]
        for A, E in zip(S, S[1:]):
            d = smin(d, kapsel(q, A, E, .055, .050), .02)
        d = smin(d, np.linalg.norm(q - V3(.405, 3.56, -.10), axis=1) - .080, .01)
        for u, r in ((3.24, .026), (3.33, .034), (3.44, .044), (3.58, .062)):
            d = np.minimum(d, np.linalg.norm(q - V3(0, u, -.06), axis=1) - r)
        return np.maximum(d, -(w + fall) - .05)


class Palmette:
    """vergoldete Muschel mit sieben Strahlen, Breite 1, Höhe 0,85"""

    nz, tris = 70, 1500

    def __init__(self):
        self.lo, self.hi = V3(-.56, -.10, -.26), V3(.56, .90, .05)

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        d = wulst(p, V3(0, .05, -.06), V3(0, .72, -.12), .05, .085)
        for a in (.42, .84, 1.24):
            d = smin(d, wulst(m, V3(.02, .05, -.06), V3(.66 * math.sin(a) * .74, .05 + .66 * math.cos(a), -.12), .05, .082), .012)
        d = smin(d, spirale(m, (.13, .02), .10, .18, 7.0, 1.0, -1, -.08, .035), .02)
        return np.maximum(d, p[:, 2] - .03)


class Goldkrone:
    """Königskrone auf dem Kronentor: Reif mit Steinen, Lilien, acht Perlbügel, Reichsapfel mit Kreuz; Reifradius 0,62, Höhe 2,1"""

    nz, tris = 190, 8000

    def __init__(self):
        self.lo, self.hi = V3(-1.02, -.05, -1.02), V3(1.02, 2.14, 1.02)

    def __call__(self, p):
        rr, y = np.hypot(p[:, 0], p[:, 2]), p[:, 1]
        a = np.arctan2(p[:, 0], -p[:, 2])
        a8 = (a + math.pi / 8) % (math.pi / 4) - math.pi / 8              # auf einen Bügel gefaltet
        q = np.stack([rr * np.sin(a8), y, -rr * np.cos(a8)], 1)
        a8b = a % (math.pi / 4) - math.pi / 8
        l = np.stack([np.abs(rr * np.sin(a8b)), y, -rr * np.cos(a8b)], 1)
        d = np.maximum(np.abs(rr - .62 - .03 * np.cos(y * 26)) - .055, np.abs(y - .17) - .17)
        d = smin(d, np.linalg.norm(q - V3(0, .17, -.69), axis=1) - .060, .015)
        d = smin(d, ell(l, V3(0, .17, -.68), V3(.075, .045, .045)), .015)
        P = [(.66, .34), (.84, .62), (.93, .92), (.86, 1.18), (.62, 1.36), (.32, 1.42), (.0, 1.38)]
        for (r0, y0), (r1, y1) in zip(P, P[1:]):
            d = smin(d, kapsel(q, V3(0, y0, -r0), V3(0, y1, -r1), .058, .058), .02)
        for r0, y0 in [(.74, .48), (.89, .77), (.92, 1.06), (.76, 1.29), (.48, 1.41)] + P[1:-1]:
            d = smin(d, np.linalg.norm(q - V3(0, y0 + .03, -r0 - .05), axis=1) - .066, .008)
        # Blattwerk am Fuß der Bügel, Lilien dazwischen
        d = smin(d, blatt(np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2] + .66], 1), (.0, .36, -.02), (.12, .50, -.10), (.19, .66, -.18), .055), .015)
        for A in (((0, .32), (0, .74), .055, .075), ((.02, .46), (.15, .58), .045, .05)):
            d = smin(d, kapsel(l, V3(A[0][0], A[0][1], -.67), V3(A[1][0], A[1][1], -.74), A[2], A[3]), .02)
        d = smin(d, np.linalg.norm(p - V3(0, 1.55, 0), axis=1) - .17, .03)
        d = smin(d, np.maximum(np.abs(rr - .175) - .02, np.abs(y - 1.55) - .03), .01)
        d = smin(d, kapsel(p, V3(0, 1.68, 0), V3(0, 2.08, 0), .042, .042), .01)
        return smin(d, kapsel(np.stack([np.abs(p[:, 0]), y, p[:, 2]], 1), V3(0, 1.92, 0), V3(.13, 1.92, 0), .042, .05), .01)


class Wappenadler:
    """Adler mit steil erhobenen, gefiederten Schwingen (vier davon tragen die Krone); Höhe 1,3, Spannweite 1,7"""

    nz, tris = 170, 5000

    def __init__(self):
        self.lo, self.hi = V3(-.98, -.02, -.52), V3(.98, 1.44, .30)

    def __call__(self, p):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        # Brust mit schuppig versetzten Federreihen
        y = p[:, 1]
        r = np.floor(y / .062)
        a = np.arctan2(p[:, 0], -p[:, 2] + .03)
        s = np.abs(np.mod(a * 3.2 + .5 * np.mod(r, 2), 1) - .5) * 2
        f = np.mod(y / .062, 1)
        d = ell(rot_x(p - V3(0, .42, -.04), .12), V3(0, 0, 0), V3(.21, .33, .19)) - .016 * np.clip((1 - f) * 1.3 - .6 * s ** 2, 0, 1) * np.clip((.74 - y) * 8, 0, 1)
        d = smin(d, kapsel(p, V3(0, .62, -.07), V3(0, .84, -.13), .125, .075), .05) - .006 * np.abs(np.sin(p[:, 1] * 38 + 5 * np.cos(a * 4)))
        d = smin(d, ell(p, V3(0, .90, -.18), V3(.078, .070, .110)), .025)
        d = smin(d, kapsel(m, V3(.030, .935, -.20), V3(.050, .925, -.27), .026, .014), .01)
        d = smin(d, kapsel(p, V3(0, .89, -.27), V3(0, .875, -.34), .042, .030), .01)
        d = smin(d, kapsel(p, V3(0, .875, -.34), V3(0, .80, -.365), .030, .008), .008)
        # Fänge und Schwanz
        d = smin(d, kapsel(m, V3(.11, .22, -.06), V3(.14, .02, -.12), .085, .045), .03)
        for a in (-.5, 0, .5):
            d = smin(d, kapsel(m, V3(.14, .03, -.12), V3(.14 + .12 * math.sin(a), .0, -.12 - .14 * math.cos(a)), .030, .018), .01)
        d = smin(d, blatt(m, (.0, .24, .06), (.06, .10, .10), (.12, .0, .12), .10), .03)
        # Schwingen: der Bug steigt im Bogen nach außen, neun Schwungfedern fächern auf, darüber zwei Reihen Deckfedern
        B = lambda f: V3(.13 + .40 * f, .52 + .30 * math.sin(f * 1.9), .03 - .10 * f)
        for f in np.linspace(0, .9, 6):
            d = smin(d, kapsel(m, B(f), B(f + .16), .075 - .03 * f, .070 - .03 * f), .03)
        k = V3(1, 1, 2.1)
        for i in range(9):
            f = i / 8
            w = 2.15 - 1.95 * f
            o = B(f)
            l = .30 + .26 * f + .05 * math.sin(f * 3)
            e = o + V3(l * math.sin(w), l * math.cos(w), .06)
            d = smin(d, kapsel(m * k, o * k, e * k, .064, .078) * .62, .004)
            d = smin(d, kapsel(m, o + V3(0, 0, -.03), e + V3(0, 0, -.036), .012, .008), .006)
            for l, r, z in ((.25, .066, -.045), (.14, .056, -.075)):
                e = o + V3(l * math.sin(w), l * math.cos(w), z)
                d = smin(d, kapsel(m * k, (o + V3(0, 0, z)) * k, e * k, r, r * .72) * .62, .005)
        return np.maximum(d, -.015 - p[:, 1])


class Kronschild:
    """Kartusche der oberen Giebel: Schild mit Namenszug AR, Rollwerk, zwei Konsolen für Vasen, Frauenkopf mit Federbusch; Breite 3,7, Höhe 4,9"""

    nz, tris = 250, 14000

    def __init__(self):
        self.lo, self.hi = V3(-1.98, -.45, -1.05), V3(1.98, 4.98, .10)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        # Rückwand im Umriss der Kartusche, oben eingezogen
        b = .05 * np.cos(y * 9.5) + np.interp(y, [-.4, .2, .9, 1.7, 2.5, 3.0, 3.4, 3.9, 4.3], [.9, 1.25, 1.30, 1.45, 1.40, 1.62, 1.10, .62, .30])
        d = np.maximum((ax - b) * .8, np.abs(z) - .16)
        d = np.maximum(d, np.maximum(-.3 - y, y - 4.2))
        d = np.maximum(d, 1.86 - np.hypot(x, y + 1.37))                          # gibt den Bogen frei
        s = ell(p, V3(0, 1.88, -.12), V3(.66, .86, .36))
        for a, e in (((-.30, 1.42, -.47), (-.02, 2.36, -.45)), ((-.02, 2.36, -.45), (.26, 1.42, -.47)), ((-.18, 1.78, -.52), (.14, 1.78, -.52)), ((.10, 1.42, -.49), (.10, 2.34, -.45)), ((.10, 2.32, -.46), (.34, 2.14, -.46)), ((.34, 2.14, -.46), (.12, 1.94, -.51)), ((.12, 1.94, -.51), (.38, 1.42, -.45))):
            s = smin(s, kapsel(p * V3(-1, 1, 1), V3(*a), V3(*e), .034), .012)        # von vorn gesehen liegt +x links
        d = smin(d, s, .03)
        r = np.hypot(x / .80, (y - 1.88) / 1.02)
        d = smin(d, np.hypot((r - 1) * .88, z + .28) - .085, .04)
        for cx, cy, R, anf, sinn, zm, t in ((1.10, 2.66, .50, 2.4, -1, -.40, .13), (1.28, 1.66, .40, 1.1, -1, -.34, .11), (1.02, .78, .46, -2.3, 1, -.40, .13), (.40, .18, .42, 2.2, -1, -.46, .13), (.62, 3.02, .30, .6, 1, -.44, .09), (1.42, .10, .30, .4, -1, -.26, .09)):
            d = smin(d, spirale(m, (cx, cy), R, .155, 9.0, anf, sinn, zm, t), .04)
        for A in (((.70, 1.0, -.25), (1.05, 1.18, -.42), (1.50, 1.10, -.36), .12), ((.75, 2.15, -.25), (1.15, 2.15, -.40), (1.62, 2.30, -.32), .12), ((.55, .45, -.25), (.95, .28, -.42), (1.40, -.12, -.36), .13), ((.85, .40, -.2), (1.30, .42, -.34), (1.78, .02, -.30), .12)):
            d = smin(d, blatt(m, *A), .05)
        ko = np.maximum(np.maximum(ax - .17, np.abs(z + .26) - .36), np.maximum(-.40 - y, y - .85)) - .03 * np.cos(x * 60)
        d = smin(d, ko, .05)
        # Konsolen der Blumenvasen
        d = smin(d, kasten(m, V3(1.42, 3.06, -.10), (.34, .11, .34), .03), .05)
        # Kopf mit Locken, Halstuch und Federbusch
        c = V3(0, 3.50, -.50)
        k = kopf(rot_x(p - c, .12) / 4.4, 'nymphe', .7) * 4.4
        d = smin(d, kapsel(p, V3(0, 2.92, -.22), c + V3(0, -.12, .08), .24, .14), .06)
        d = smin(d, k, .02)
        for i in range(3):
            d = smin(d, blatt(m, (.10 + .12 * i, 3.34 - .10 * i, -.30), (.30 + .13 * i, 3.18 - .10 * i, -.48), (.42 + .14 * i, 2.88 - .04 * i, -.46), .085), .02)
        # drei dichte Straußenfedern nach oben, außen kürzere, die Spitzen rollen nach vorn
        for a, l in ((0, 1.02), (.42, .90), (.86, .66)):
            o = V3(.10 * math.sin(a), 3.70, -.36)
            e = V3(o[0] + l * math.sin(a), o[1] + l * math.cos(a), -.58)
            d = smin(d, blatt(m, tuple(o), (o[0] + .60 * l * math.sin(a * .8), o[1] + .66 * l * math.cos(a * .8), -.44), tuple(e), .20), .02)
            d = smin(d, ell(m, e + V3(.02 * math.sin(a), -.06, -.10), V3(.15, .12, .13)) - .012 * np.sin(m[:, 1] * 50) * np.sin(m[:, 0] * 46), .03)
        d = d + .008 * np.sin(x * 23 + 1) * np.sin(y * 21)
        return np.maximum(d, z - .06)


class Torschmuck:
    """Schlussstein des unteren Torbogens: behelmter Kopf, geraffte Tücher bis auf die Kapitelle, zwei Adlerschwingen; Breite 3,7, Höhe 2,7"""

    nz, tris = 170, 9000

    def __init__(self):
        self.lo, self.hi = V3(-1.98, -.30, -1.05), V3(1.98, 2.78, .10)

    def __call__(self, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        ax = m[:, 0]
        ko = np.maximum(np.maximum(ax - .24 - .05 * np.cos(y * 3), np.abs(z + .22) - .38), np.maximum(-.25 - y, y - 1.3)) - .035 * np.cos(x * 48)
        d = ko
        for cx, cy, R, anf, sinn, zm, t in ((.44, .24, .36, 2.2, -1, -.42, .11), (.52, 1.04, .30, .8, 1, -.42, .10)):
            d = smin(d, spirale(m, (cx, cy), R, .155, 9.0, anf, sinn, zm, t), .04)
        c = V3(0, 1.86, -.52)
        h = rot_x(p - c, .10)
        k = haupt(h / 4.0, V3(0, 0, 0), (0, 0, 0), .4) * 4.0
        he = smax(ell(h, V3(0, .13, .05), V3(.31, .33, .35)), -(h[:, 1] - .10 + .35 * (h[:, 2] + .1)), .02)
        d = smin(d, smin(k, he, .015), .04)
        # Tücher: drei nebeneinander fallende Bahnen mit Falten
        for i in range(3):
            P = [V3(.30, 1.72 - .20 * i, -.28), V3(.72 + .06 * i, 1.40 - .20 * i, -.44), V3(1.18 + .04 * i, .96 - .17 * i, -.42), V3(1.62, .42 - .12 * i, -.30), V3(1.80 - .06 * i, -.10 - .03 * i, -.22)]
            for a, b in zip(P, P[1:]):
                d = smin(d, wulst(m, a, b, .135, .125) - .022 * falte(26 * (y + .8 * ax) + 2 * i), .035)
        # Schwingen
        for i in range(6):
            w = .62 - .19 * i
            o = V3(.42, 1.66, -.18)
            e = o + V3(1.05 * math.cos(w), .78 * math.sin(w), -.20 - .06 * (i % 2))
            d = smin(d, blatt(m, tuple(o), tuple(o + (e - o) * V3(.55, .68, 1)), tuple(e), .135), .015)
        return np.maximum(d, z - .06)


figuren.FIGUREN.update({'rippe': Rippe(), 'rippe_b': Rippe(-1), 'palmette': Palmette(), 'goldkrone': Goldkrone(), 'kronschild': Kronschild(), 'torschmuck': Torschmuck(), 'wappenadler': Wappenadler()})
