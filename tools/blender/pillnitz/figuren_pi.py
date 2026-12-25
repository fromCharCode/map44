"""Bauplastik in Pillnitz: liegende Sphinx der Freitreppe am Wasserpalais und geflügeltes Seepferd vom Uhrturm des Neuen Palais, je einmal rechts und links gewendet."""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y
from figuren_alt import kopf_                                     # zuerst laden, sonst beißen sich die gegenseitigen Einbindungen
from figuren_rh import T_


class Sphinx:
    """Löwenleib auf Felslager, Frauenbüste mit gefälteltem Kopftuch, eine Tatze auf der Kugel. Blick nach -z, der Kopf wendet sich
    zur Seite s und ist angehoben; die Kugel liegt auf der anderen Seite. Maße in Metern, das Felslager reicht bis y = -0,2."""
    lo, hi = V3(-.66, -.24, -1.12), V3(.66, 1.42, 1.10)
    nz = 190

    def __init__(self, s=1):
        self.s = s

    def __call__(self, p):
        p = p * np.array([self.s, 1.0, 1.0])                       # Grundform: Kopf nach +x gewendet, Kugel bei -x
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # Felslager mit überhängendem Fell
        w = .035 * np.sin(x * 9 + 1.3 * np.sin(z * 5)) * np.cos(z * 8 + 2 * x) + .018 * np.sin(z * 21 + x * 13) * np.sin(y * 19 + x * 7)
        u = 1 + .30 * y.clip(0, .4)                                # nach oben schmaler
        d = kasten(np.stack([x * u, y, z * u], 1), V3(0, .01, 0), (.50, .21, 1.0), .07) + w * .8
        for sx in (-1, 1):
            f = smax(ell(p, V3(sx * .46, .16, -.10), V3(.12, .20, .42)), -(y + .0), .01) - .010 * np.sin(z * 46 + 4 * np.sin(y * 9))
            d = smin(d, f, .05)
        # Hinterleib, Flanken, Schenkel
        k = ell(p, V3(0, .50, .30), V3(.25, .23, .58))
        k = smin(k, ell(p, V3(0, .55, .62), V3(.29, .25, .30)), .08)
        for sx in (-1, 1):
            k = smin(k, ell(p, V3(sx * .25, .46, .50), V3(.15, .25, .33)), .04)
            k = smin(k, kapsel(p, V3(sx * .34, .27, .72), V3(sx * .36, .26, .22), .075, .062), .03)
            k = smin(k, ell(p, V3(sx * .36, .255, .14), V3(.075, .055, .11)), .02)
        # Quastenschwanz über dem Schenkel
        k = smin(k, kapsel(p, V3(.05, .60, .90), V3(.36, .44, .84), .035), .02)
        k = smin(k, kapsel(p, V3(.36, .44, .84), V3(.42, .52, .62), .032), .015)
        k = smin(k, ell(p, V3(.41, .54, .55), V3(.045, .055, .09)), .015)
        # Brustkorb, Schultern und Büste
        k = smin(k, ell(p, V3(0, .66, -.22), V3(.25, .30, .27)), .10)
        k = smin(k, ell(p, V3(0, .82, -.28), V3(.27, .13, .15)), .05)
        for sx in (-1, 1):
            k = smin(k, ell(p, V3(sx * .105, .71, -.41), V3(.092, .10, .092)), .045)
        # Gewand in schrägen Falten um den Leib
        b = np.exp(-((z + .10 + .25 * (y - .6)) / .17) ** 2)
        k = k - .014 * b * np.sin((z * 1.0 + y * .55) * 58)
        # Arme: links aufgelegt, rechts auf der Kugel
        k = smin(k, smin(kapsel(p, V3(.25, .74, -.28), V3(.34, .40, -.30), .085, .070), kapsel(p, V3(.34, .40, -.30), V3(.26, .30, -.78), .066, .050), .03), .03)
        k = smin(k, ell(p, V3(.25, .29, -.86), V3(.080, .055, .12)), .02)
        k = smin(k, smin(kapsel(p, V3(-.25, .74, -.28), V3(-.35, .48, -.38), .085, .070), kapsel(p, V3(-.35, .48, -.38), V3(-.20, .57, -.76), .064, .048), .03), .03)
        kugel = ell(p, V3(-.19, .36, -.80), V3(.185, .185, .185))
        k = np.minimum(k, kugel)
        k = smin(k, ell(p, V3(-.19, .555, -.82), V3(.075, .040, .10)), .012)
        for q in (-.045, 0, .045):                                 # Krallen
            k = smin(k, kapsel(p, V3(-.19 + q, .56, -.86), V3(-.19 + q * 1.3, .50, -.965), .020, .014), .006)
            k = smin(k, kapsel(p, V3(.25 + q, .30, -.93), V3(.25 + q * 1.2, .255, -1.0), .021, .015), .006)
        # Hals und Kopf, zum Fluss gewendet und angehoben
        k = smin(k, kapsel(p, V3(0, .88, -.28), V3(.015, 1.08, -.33), .100, .082), .04)
        c = V3(.02, 1.205, -.34)
        dr, ne = -.95, -.26
        k = smin(k, kopf_(p, c, ne, dr, 0, 'glatt', 0, 2.05), .015)
        h = rot_y(rot_x(p - c, ne), dr)
        # gefälteltes Kopftuch: Schale um den Hinterkopf, nach unten in den Rücken auslaufend
        t = ell(h, V3(0, .012, .030), V3(.148, .160, .150))
        a = np.arctan2(h[:, 0], h[:, 2])
        t = np.maximum(t - .010 * np.cos(a * 15), -(h[:, 2] + .035 - .30 * h[:, 1]))
        k = smin(k, t, .008)
        n = kapsel(p, V3(-.01, 1.20, -.25), V3(-.03, .80, .02), .135, .175)
        a = np.arctan2(p[:, 0] + .02, p[:, 2] + .30 + .4 * (p[:, 1] - .9))
        n = np.maximum(n - .011 * np.cos(a * 16), -(p[:, 2] + .30 - .15 * (1.2 - p[:, 1])))
        k = smin(k, n, .02)
        for sx in (-1, 1):                                         # vordere Tuchenden auf den Schultern
            k = smin(k, kapsel(h, V3(sx * .112, .02, .01), V3(sx * .112, -.15, .035), .034, .036) - .006 * np.cos(h[:, 0] * 160), .012)
        return smin(d, k, .02)


class Seepferd:
    """geflügeltes Seepferd vom Uhrturm des Neuen Palais, aufgebäumt, der Fischschwanz ringelt sich unter dem Leib. Blick nach s * x"""
    lo, hi = V3(-.66, -.04, -.30), V3(.66, 1.66, .30)

    def __init__(self, s=1):
        self.s = s

    def __call__(self, p):
        p = p * np.array([self.s, 1.0, 1.0])
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, .03, 0), (.52, .05, .22), .02)
        # Rumpf, Hals, Kopf
        k = kapsel(p, V3(-.12, .40, 0), V3(.10, .82, 0), .155, .185)
        k = smin(k, kapsel(p, V3(.10, .88, 0), V3(.14, 1.18, 0), .145, .098), .06)
        k = smin(k, kapsel(p, V3(.14, 1.18, 0), V3(.23, 1.36, 0), .095, .082), .04)
        k = smin(k, kapsel(p, V3(.23, 1.37, 0), V3(.47, 1.20, 0), .082, .046), .03)
        for sz in (-1, 1):
            k = smin(k, kapsel(p, V3(.20, 1.42, sz * .045), V3(.17, 1.53, sz * .055), .024, .010), .012)
        m = kapsel(p, V3(.10, 1.44, 0), V3(-.04, .96, 0), .060, .075) - .016 * np.sin(y * 52 + x * 20)
        k = smin(k, m, .02)
        # Schwanz in Windungen, am Ende eine Flosse
        W = [(-.12, .40, .150), (-.34, .24, .125), (-.26, .13, .105), (.02, .13, .085), (.26, .17, .068), (.38, .30, .050), (.30, .43, .036)]
        for a, b in zip(W[:-1], W[1:]):
            k = smin(k, kapsel(p, V3(a[0], a[1], 0), V3(b[0], b[1], 0), a[2], b[2]), .03)
        k = k - .006 * np.sin(x * 60) * np.sin(y * 60) * (y < .55)
        k = smin(k, ell(p, V3(.25, .52, 0), V3(.10, .09, .025)), .02)
        # Vorderbeine mit Flossenhufen
        for sz in (-1, 1):
            k = smin(k, kapsel(p, V3(.18, .74, sz * .10), V3(.42, .80 + .06 * sz, sz * .11), .070, .045), .03)
            k = smin(k, kapsel(p, V3(.42, .80 + .06 * sz, sz * .11), V3(.50, .58 + .08 * sz, sz * .11), .042, .030), .015)
            k = smin(k, ell(p, V3(.52, .53 + .08 * sz, sz * .11), V3(.050, .045, .040)), .012)
            # Flügel: Fächer aus Schwungfedern
            for i in range(6):
                t = math.radians(100 + 15 * i)
                l = .62 - .045 * i
                q = p.copy()
                q[:, 2] = sz * .13 + (z - sz * (.13 + .10 * ((y - .85).clip(0, 1)))) * 1.9      # flach gedrückt
                k = smin(k, kapsel(q, V3(-.02, .86 - .03 * i, sz * .13), V3(-.02 + l * math.cos(t), .86 - .03 * i + l * math.sin(t), sz * .13), .060, .034), .008)
        return smin(d, k, .02)


FIG = {}
for _n, _s in (('pi_seepferd_r', 1), ('pi_seepferd_l', -1)):
    _f = Seepferd(_s)
    FIG[_n] = T_(tuple(_f.lo), tuple(_f.hi), _f, 2600)
    FIG[_n].nz = 110
for _n, _s in (('pi_sphinx_r', 1), ('pi_sphinx_l', -1)):
    _f = Sphinx(_s)
    FIG[_n] = T_(tuple(_f.lo), tuple(_f.hi), _f, 8000)
    FIG[_n].nz = 190
