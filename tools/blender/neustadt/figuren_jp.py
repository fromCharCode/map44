"""Bauplastik des Japanischen Palais als Abstandsfelder: Hermen des Hofs, Pagodendach, Konsolköpfe, Türmaske, Reliefs, Attikafiguren.

Bauweise wie tools/blender/altstadt/figuren_*.py: Maße in Metern (Attikafiguren 1 hoch), Blick nach -z, +x liegt vom Betrachter aus links,
die Wand liegt bei z = 0. Vorbilder sind Fotos der erhaltenen Stücke; frei ergänzt ist, was dort im Schatten liegt.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z, grat, Heiliger
from figuren_alt import kopf_, Sitzfigur, Akt
from figuren_nm import linie, spirale, blattwerk, R_, Kind, Harnisch, Profil
from figuren_co import glatt, blatt, traube, laub, bogen, _spiegel
from figuren_ku import _teil, _tuch, _pfeile
from figuren_wa import _kette, _hand, _falten

PI = math.pi
_m = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _platt(p, umriss, z):
    return np.maximum(umriss, np.abs(p[:, 2]) + z) * .9


def _muschel(p, c, r, z, n=9, auf=1, tief=.35, dick=.03):
    """Kammmuschel: Schloss bei c, Fächer nach oben (auf = 1) oder unten, zum Rand hin nach vorn gewölbt"""
    x, y = p[:, 0] - c[0], (p[:, 1] - c[1]) * auf
    R, a = np.hypot(x, y), np.arctan2(x, y)
    w = np.cos(a * n * 1.2)
    rand = r * (.95 + .05 * w) * np.clip(1.30 - .42 * np.abs(a) ** 1.6, .15, 1)
    return np.maximum(np.maximum(R - rand, -.12 * r - y) * .75, np.abs(p[:, 2] - z + tief * R * (1 - .45 * R / r)) - dick - .16 * r * .30 * w * np.clip(R / r, 0, 1)) * .8


def _quaste(p, x, y, l, z, r=.028):
    """Troddel: Kugel, Kopf und Fransen"""
    d = np.linalg.norm(p - V3(x, y, z), axis=1) - r
    k = np.hypot(p[:, 0] - x, p[:, 2] - z)
    t = np.clip((y - p[:, 1]) / l, 0, 1)
    return smin(d, np.maximum(k - r * (.55 + .75 * t) - .004 * np.cos(np.arctan2(p[:, 0] - x, p[:, 2] - z) * 7), np.maximum(p[:, 1] - y, y - l - p[:, 1])) * .8, .008)


# ---------------------------------------------------------------- Hermen des Hofs
GK = 1.32                                                     # die Köpfe sind auf Untersicht überlebensgroß gearbeitet


class Herme:
    """Chinese als Gebälkträger: nackter Oberkörper mit Hängebauch, Tuch um die Hüften, Hut und Bart, darunter Gehänge auf dem Schaft.
    y = 0 liegt am unteren Ende des Gehänges, die Schaftfläche bei z = -.41"""

    def __init__(self, hut, arme=(1, 1), bart=0, dreh=0.0, neig=.30, roll=0.0, tuch=1, zier=0, seed=0):
        self.hut, self.arme, self.bart, self.dreh, self.neig, self.roll, self.tuch, self.zier = hut, arme, bart, dreh, neig, roll, tuch, zier
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.lo, self.hi = V3(-.84, -.05, -1.24), V3(.84, 3.34, -.05)
        self.tris, self.nz = 4500, 150

    def __call__(self, p):
        d = np.full(len(p), 9.0)
        d = _teil(d, p, (-.44, -.05, -.56), (.44, 1.42, -.30), self.gehaenge, .004)
        return _teil(d, p, (-.84, .92, -1.24), (.84, 3.34, -.05), self.koerper, .012)

    def koerper(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = _m(p)
        k = ell(p, V3(0, 1.57, -.60), V3(.315, .280, .290))                                     # Bauch
        k = smin(k, ell(p, V3(0, 1.97, -.53), V3(.340, .330, .225)), .09)
        k = smin(k, ell(m, V3(.160, 1.925, -.690), V3(.135, .115, .090)), .030)                  # schlaffe Brust
        k = smin(k, ell(m, V3(.170, 1.890, -.778), V3(.024, .024, .018)), .012)
        k = smin(k, kapsel(p, V3(-.31, 2.27, -.48), V3(.31, 2.27, -.48), .125, .125), .07)
        k = smax(k, -ell(p, V3(0, 1.56, -.895), V3(.030, .036, .045)), .022)                    # Nabel
        k = smin(k, kapsel(m, V3(.03, 2.24, -.66), V3(.27, 2.31, -.58), .035, .040), .030)       # Schlüsselbeine
        k = k - .006 * np.cos((y - 1.78) * 34) * np.exp(-((y - 1.78) / .10) ** 2) * (np.abs(x) < .24)
        # Arme: 1 = stützt, 0 = in die Hüfte gestemmt
        for sx, a in zip((1, -1), self.arme):
            sch = V3(sx * .385, 2.26, -.48)
            if a:
                el, ha = V3(sx * (.655 + .03 * math.sin(ph[0] + sx)), 2.66 + .07 * math.sin(ph[1] * sx), -.60), V3(sx * (.235 + .03 * math.sin(ph[3] + sx)), 3.03 + .06 * math.sin(ph[2] + sx), -.60)
                v = (-sx * .35, 1, -.10)
            else:
                el, ha = V3(sx * .680, 1.98, -.42), V3(sx * .345, 1.62, -.66)
                v = (-sx * 1, -.25, -.4)
            k = smin(k, kapsel(p, sch, el, .140, .112), .05)
            k = smin(k, kapsel(p, el, ha, .104, .060), .025)
            k = smin(k, ell(p, el * .72 + ha * .28, V3(.104, .108, .104)), .03)
            k = smin(k, _hand(p, tuple(ha), v, (1, 0, .1) if a else (0, 1, .2), 3.0, not a), .015)
            # weiter Ärmel: fällt vom Oberarm in Falten herab, am Ende ausgezipfelt
            if not a or self.tuch:
                u = sch * .42 + el * .58
                e1 = V3(sx * (.60 if a else .56), 2.05 if a else 1.72, -.46)
                e2 = V3(sx * (.545 + .03 * math.sin(ph[5] + sx)), (1.66 if a else 1.42) + .08 * math.sin(ph[6] + sx), -.42)
                fa = _falten(x * .55 - z * .45 + .12 * sx * (y - 2), y, .022)
                k = smin(k, _kette(p, [tuple(sch), tuple(u), tuple(e1), tuple(e2)], [.150, .160, .120, .055], .06) - fa * np.clip((2.62 - y) * 3, 0, 1), .025)
        # Mantelbahnen neben dem Leib, schmiegen sich an und laufen im Hüfttuch aus
        if self.tuch:
            for sx in (-1, 1):
                w = .03 * math.sin(ph[3] + sx)
                f = _falten(x * .8 + z * .4 + .15 * sx * y, y, .020)
                k = smin(k, _kette(p, [(sx * .27, 2.34, -.55), (sx * (.345 + w), 2.02, -.60), (sx * .385, 1.68, -.58), (sx * (.36 - w), 1.34, -.56)], [.085, .098, .105, .120], .05) - f, .022)
        # Hüfttuch: gewickelte Falten vor dem Bauch, darunter ausgezipfelter Saum
        yy = y - 1.30 - .30 * m[:, 0] ** 2 * 3
        for i, (o, r) in enumerate(((.10, .055), (.0, .070), (-.12, .075), (-.23, .062))):
            q = np.hypot((np.hypot(x / 1.08, (z + .54) / .92) - .265 + .05 * (i == 3)) * .95, yy - o - .035 * np.sin(x * 9 + ph[4] + i)) - r
            k = smin(k, q + .010 * grat((yy - o) * 38 + x * 6 + i), .025)
        sa = np.maximum(np.hypot(x / 1.05, (z + .52) / .90) - .235 - .015 * np.cos(np.arctan2(x, -z - .52) * 9 + ph[5]), np.maximum(y - 1.25, 1.02 + .05 * np.cos(np.arctan2(x, -z - .52) * 5 + ph[5]) - y)) * .8
        k = smin(k, sa - .012 * grat(np.arctan2(x, -z - .52) * 14), .03)
        kn = V3(.20 * math.sin(ph[6]), 1.22, -.80)
        k = smin(k, ell(p, kn, V3(.070, .060, .055)) - .006 * grat(x * 60 + y * 20), .02)
        for w in (-.35, .30):
            k = smin(k, kapsel(p, kn, kn + V3(w * .35, -.26, .02), .034, .060) - .008 * grat(x * 60), .015)
        # Kopf
        hk = V3(.03 * math.sin(ph[7]), 2.625, -.700)
        k = smin(k, kapsel(p, V3(0, 2.30, -.54), hk + V3(0, -.10, .04), .150, .135), .04)
        k = smin(k, kopf_(p, hk, self.neig, self.dreh, self.roll, '', ph[0], 2.75 * GK, 1.1), .02)
        k = k / GK
        h = rot_y(rot_x(rot_z(p - hk, self.roll), self.neig), self.dreh) / GK
        hm = _m(h)
        k = smin(k, ell(hm, V3(.072, -.030, -.118), V3(.042, .034, .034)), .018)                   # Wangen
        k = smin(k, kapsel(hm, V3(.018, .052, -.140), V3(.085, .066, -.112), .015, .011), .010)    # Brauen
        k = smin(k, ell(hm, V3(.140, .0, .010), V3(.022, .050, .034)), .010)
        st = .008 * grat(h[:, 0] * 70 + 8 * np.sin(h[:, 1] * 14))
        k = smin(k, kapsel(hm, V3(.012, -.058, -.158), V3(.095, -.170, -.150), .020, .010) - st * .4, .010)        # Schnurrbart
        L = (.33, .24, .20)[self.bart]
        ba = kapsel(h, V3(0, -.115, -.135), V3(.015, -.115 - L, -.150 - .03 * self.bart), .062, .020) - st
        if self.bart == 1:
            ba = np.minimum(kapsel(hm, V3(.022, -.110, -.140), V3(.075, -.110 - L, -.150), .048, .016) - st, ba)
        k = smin(k, ba, .015)
        k = smin(k, ell(h, V3(0, -.012, -.166), V3(.034, .044, .036)), .010)                       # breite Nase
        k = smin(k, np.maximum(ell(h, V3(0, .0, .045), V3(.150, .185, .150)), -h[:, 2] - .02) - st, .02)
        return np.minimum(k, self.hut_(h - V3(0, .085, .010))) * GK

    def hut_(self, h):
        x, y, z = h[:, 0], h[:, 1], h[:, 2]
        r, a = np.hypot(x, z), np.arctan2(x, -z)
        rs = lambda R, y0, dy, dick, w=0.0: np.maximum(r - R, np.abs(y - y0 - dy * np.clip(r / R, 0, 1) ** 2 - w) - dick)
        if self.hut == 0:                                           # aufgebogene Krempe mit Spitze, ein Vogel am Rand
            d = rs(.320, .030, .085, .024, .05 * np.cos(a * 2) * np.clip(r / .33, 0, 1) ** 2)
            d = smin(d, np.maximum(r - np.interp(y, [.0, .10, .22, .40], [.185, .165, .085, .008]), np.maximum(-y, y - .40)) * .8, .03)
            v = V3(-.16, .19, -.20)
            d = smin(d, smin(ell(h, v, V3(.055, .040, .080)), kapsel(h, v + V3(0, .02, -.05), v + V3(-.02, .10, -.11), .026, .020), .015), .01)
        elif self.hut == 1:                                         # flacher breiter Hut, darüber ein Polster mit Platte
            d = rs(.335, .055, -.035, .024)
            d = smin(d, ell(h, V3(0, .060, 0), V3(.205, .120, .200)), .02)
            d = smin(d, np.linalg.norm(h - V3(0, .185, 0), axis=1) - .030, .01)
            d = np.minimum(d, kasten(h, V3(.0, .255, .06), (.25, .030, .16), .012))
            d = np.minimum(d, kasten(h, V3(.0, .205, .08), (.20, .040, .13), .02))
        elif self.hut == 2:                                         # Muschelkrempe, geringelter Kegel
            w = .012 * np.cos(a * 14) * np.clip(r / .28, 0, 1)
            d = rs(.290 + .010 * np.cos(a * 14), .055, -.075, .024, w)
            for i in range(6):
                R = .150 - .023 * i
                d = smin(d, np.hypot(r - R * .72, y - .085 - .048 * i) - .036 + .003 * i, .010)
            d = smin(d, np.linalg.norm(h - V3(0, .385, 0), axis=1) - .034, .01)
        elif self.hut == 3:                                         # Kappe mit spitzem Schirm und Aufsatz
            d = ell(h, V3(0, .035, .0), V3(.185, .150, .190))
            s = np.maximum(np.abs(x) - .20 * np.sqrt(np.clip((z + .40) / .30, 0, 1)), np.maximum(-.40 - z, z + .05))
            d = smin(d, np.maximum(s * .8, np.abs(y - .020 + .10 * np.clip(-z - .1, 0, .3) + .7 * x * x) - .024), .015)
            d = smin(d, kasten(h, V3(0, .205, -.02), (.080, .060, .070), .015), .015)
            d = smin(d, np.maximum(np.abs(r - .19) - .016, np.abs(y - .035) - .026), .01)
            d = smin(d, np.maximum(ell(h, V3(0, -.12, .12), V3(.23, .22, .10)), -.03 - z) - .010 * grat(a * 18), .02)
        elif self.hut == 4:                                         # Turban mit Agraffe und Feder
            d = ell(h, V3(0, .090, .0), V3(.150, .130, .150))
            for i, (R, yy, q) in enumerate(((.175, .025, .066), (.160, .100, .062), (.120, .170, .055))):
                d = smin(d, np.hypot(r - R, y - yy - .025 * np.sin(a + i * 2)) - q + .008 * grat(a * 11 + y * 60 + i), .015)
            d = smin(d, ell(h, V3(0, .075, -.240), V3(.040, .050, .025)), .01)
            for w in (-.3, 0, .3):
                d = smin(d, kapsel(h, V3(0, .10, -.23), V3(w * .4, .36 - abs(w) * .2, -.20), .020, .036) - .005 * grat(x * 90 + y * 40), .01)
        else:                                                       # Zipfeldach mit aufgebogenen Ecken und Knauf
            q = np.maximum(np.abs(x), np.abs(z))
            e = np.minimum(np.abs(x), np.abs(z)) / np.maximum(q, 1e-3)
            hb = .20 * np.clip(1 - q / .30, 0, 1) ** 1.6 + .085 * e ** 3 * np.clip(q / .29, 0, 1) ** 3
            d = np.maximum(q - .285, np.abs(y - .035 - hb) - .027) * .7
            d = smin(d, np.linalg.norm(h - V3(0, .285, 0), axis=1) - .048, .02)
            d = smin(d, np.maximum(r - .175, np.abs(y - .02) - .05), .01)
        return d

    def gehaenge(self, p):
        """flaches Relief auf dem Schaft"""
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = _m(p)
        zf = -.405 - .022 * y                                             # Schaftfläche steigt nach vorn an
        q = np.stack([x, y, z - zf], 1)
        n = _m(q)
        d = np.full(len(p), 9.0)
        for i in (-1, 0, 1):                                               # Lambrequin aus drei Zungen
            c, l = i * .185, (.40 if i == 0 else .28)
            u = np.clip((1.16 - y) / l, 0, 1)
            d = np.minimum(d, np.maximum(np.maximum(np.abs(x - c) - .088 * np.sqrt(np.clip(1 - u ** 4, 0, 1)), np.abs(y - 1.16 + l / 2) - l / 2) * .8, np.abs(q[:, 2]) - .030 - .008 * (np.abs(np.abs(x - c) - .062) < .010)))
            d = smin(d, _quaste(q, c, 1.16 - l - .02, .085, -.025, .022), .006)
        for sx in (-1, 1):
            d = smin(d, _quaste(q, sx * .295, .86, .11, -.025, .024), .006)
            d = smin(d, linie(q, [(sx * .295, 1.16), (sx * .290, .88)], .010, .010, -.015), .006)
        if self.zier == 0:
            d = smin(d, linie(n, glatt([(.0, .70), (.10, .64), (.17, .52), (.10, .42), (.0, .40)]), .020, .014, -.018), .01)
            d = smin(d, blattwerk(q, (0, .52), .14, PI / 2, 5, -.025), .01)
            d = smin(d, _muschel(q, (0, .34), .20, .0, 9, -1, .20, .020), .01)
        elif self.zier == 1:                                               # Trommel, Flöten, Becken
            for a in (-.75, .75):
                t = rot_z(q - V3(0, .50, -.020), a)
                d = smin(d, np.maximum(np.hypot(t[:, 0], t[:, 2]) - .018 - .010 * np.clip(t[:, 1] / .25, 0, 1), np.abs(t[:, 1]) - .24), .006)
            r = np.hypot(x, y - .13)
            d = smin(d, np.maximum(r - .120, np.abs(q[:, 2]) - .034 - .010 * (r > .095) + .10 * np.maximum(0, .06 - r)), .006)
            d = smin(d, linie(n, glatt([(.0, .70), (.08, .60), (.16, .30), (.11, .18)]), .010, .008, -.015), .006)
        elif self.zier == 2:                                               # zwei Schilde, gekreuzte Stäbe
            for sx in (-1, 1):
                r = np.hypot((x - sx * .085) / .9, y - .36)
                d = smin(d, np.maximum(r - .098, np.abs(q[:, 2]) - .030 - .010 * (r > .080)), .006)
                d = smin(d, linie(q, [(-sx * .13, .02), (sx * .13, .20)], .013, .013, -.018), .005)
            d = smin(d, linie(n, glatt([(.0, .60), (.13, .56), (.17, .45)]), .018, .014, -.020), .008)
            d = smin(d, blattwerk(q, (0, .56), .11, PI / 2, 5, -.022), .008)
        else:                                                              # Band mit Schleife und Glocke
            A = glatt([(.0, .66), (.12, .74), (.17, .64), (.08, .58), (.0, .62)])
            d = smin(d, linie(n, A, .022, .020, -.018) - .003 * grat(n[:, 0] * 60), .008)
            d = smin(d, linie(n, glatt([(.02, .60), (.07, .46), (.05, .34)]), .020, .016, -.016), .008)
            t = np.clip((.36 - y) / .24, 0, 1)
            d = smin(d, np.maximum(np.abs(x) - .045 - .13 * t ** 1.6, np.maximum(np.abs(y - .22) - .13, np.abs(q[:, 2]) - .040 + .16 * np.abs(x)) ) * .8, .01)
            d = smin(d, _quaste(q, 0, .09, .11, -.018, .022), .006)
        return d


# ---------------------------------------------------------------- Fenster des Obergeschosses
def _pagode(p):
    """Pagodendach über dem Mittelfenster der Eckpavillons: 2,6 breit, von y = ,55 bis 2,05; drei Stufen, unten Zungenbehang"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r, a = np.hypot(x, z / .36), np.arctan2(x, -z / .36)
    d = np.full(len(p), 9.0)
    ri = np.abs(np.cos(a * 7))                                         # Rippen und Zungen
    # Behang: gebogene Bahn aus Zungen
    unt = .585 + .15 * (1 - ri ** .7)
    R = 1.17 + .06 * np.clip((.95 - y) / .35, 0, 1)
    be = np.maximum(np.abs(r - R) * .40 - .024 - .010 * (ri > .82) * (y < .84) - .012 * (np.abs(y - unt - .035) < .020), np.maximum(unt - y, y - .97) * .8)
    d = np.minimum(d, be)
    ro = np.hypot(np.sin(a * 7) * .16, y - .80)                        # Rosetten auf den Zungen
    d = np.minimum(d, np.maximum(np.abs(r - R) * .40 - .046, ro - .036))
    wand = np.maximum((r - np.interp(y, [.60, 1.0, 1.02, 1.12], [1.10, 1.12, 1.03, 1.00])) * .36, np.maximum(.78 - y, y - 1.13))
    d = smin(d, wand, .01)
    # Dächer: Blattziegel mit gewellter Traufe
    for y0, y1, r0, r1, n in ((1.06, 1.50, 1.17, .36, 7), (1.46, 1.80, .64, .13, 5)):
        H = y1 - y0
        t = np.clip((y - y0) / H, 0, 1)
        dach = r0 + (r1 - r0) * t ** .50                               # geschweifte Dachfläche, unten flach
        g = np.maximum((r - dach) * .32, np.maximum(y0 + .03 - y, y - y1))
        for j, u in enumerate((.0, .24, .50)):                         # Reihen aus Blattziegeln, unten abstehend und gerundet
            c = np.abs(np.cos(a * n + PI / 2 * (j % 2)))
            yu = y0 + u * H + .050 * (1 - c ** .6)
            v = np.clip((y - yu) / (.42 * H), 0, 1)
            k = r0 + (r1 - r0) * np.clip((yu - y0) / H, 0, 1) ** .50 * (1 - v) + (r1 - r0) * t ** .50 * v
            k = np.maximum(dach, dach * v + (1 - v) * (dach + .075)) + .020 * c * (1 - v)
            g = smin(g, np.maximum((r - k) * .32, np.maximum(yu - y, y - yu - .42 * H)), .006)
        d = smin(d, g, .008)
    m = _m(p)
    for A, r0 in ((glatt([(1.02, 1.12), (1.16, 1.10), (1.26, 1.16), (1.26, 1.25), (1.18, 1.26), (1.17, 1.19)]), .046), (glatt([(.52, 1.46), (.62, 1.45), (.69, 1.50), (.68, 1.57), (.62, 1.56)]), .036)):
        d = smin(d, linie(m, A, r0, r0 * .6, -.10), .015)
    for i in range(4):                                                 # Lotosknauf
        w = i * PI / 3 - PI / 2
        d = smin(d, ell(rot_y(p - V3(0, 1.86, -.03), w), V3(0, .02, -.055), V3(.050, .085, .035)), .010)
    d = smin(d, ell(p, V3(0, 1.965, -.05), V3(.060, .085, .055)), .015)
    d = smin(d, np.maximum(np.abs(r * .5 - .055) - .018, np.abs(y - 1.80) - .020), .008)
    return np.maximum(d, z - .02)


def _dachranke(p):
    """Blumengehänge auf der Stichbogenfasche: 2,0 breit, Mitte bei y = ,42 bis ,88, Enden rollen sich ein"""
    m = _m(p)
    A = [(0, .60), (.25, .585), (.50, .525), (.72, .420), (.88, .290)]
    d = linie(m, A, .115, .060, .015, .75) - .008 * np.sin(m[:, 0] * 42) * np.sin(p[:, 1] * 38)
    d = smin(d, traube(m, A, .125, 11, -.065, 1.1), .012)
    d = smin(d, traube(m, [(.05, .70), (.30, .665), (.55, .60), (.74, .50)], .085, 12, -.045, 1.1), .010)
    d = smin(d, blattwerk(p, (0, .62), .26, PI / 2, 7, -.090), .012)
    d = smin(d, ell(p, V3(0, .62, -.10), V3(.085, .080, .055)) - .008 * grat(np.arctan2(p[:, 0], p[:, 1] - .62) * 6), .015)
    d = smin(d, linie(m, glatt([(.84, .34), (.96, .22), (1.00, .12), (.95, .05), (.90, .10), (.93, .15)]), .046, .022, -.045), .012)
    d = smin(d, laub(m, [(.30, .60), (.92, .28)], .17, .045, 23, -.045, n=8), .010)
    d = smin(d, linie(m, glatt([(.0, .46), (.30, .47), (.55, .39), (.80, .25)]), .034, .026, -.025), .012)
    return np.maximum(d, p[:, 2] - .015)


def _delphine(p):
    """Muschel zwischen zwei Delphinen über den Rundbogenfenstern des Balkons: 2,3 breit, 1,1 hoch; y = 0 am Ende der Schwänze"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = _muschel(p, (0, .50), .56, -.05, 9, 1, .16, .040)
    r = np.hypot(x, y - .52)
    d = smin(d, np.maximum(np.abs(r - .10) - .035, np.abs(z + .07) - .055), .015)
    d = smin(d, linie(m, spirale(.27, 1.02, .085, 2.6, -5.2, 14), .036, .016, -.07), .012)
    A = glatt([(.44, .72), (.60, .66), (.76, .56), (.90, .42), (1.00, .24), (1.06, .08)])
    k = linie(m, A, .140, .040, -.060, .8)
    k = smin(k, ell(m, V3(.43, .73, -.085), V3(.155, .130, .090)), .03)                       # Kopf mit Maul und Auge
    k = smin(k, ell(m, V3(.30, .66, -.085), V3(.070, .036, .050)), .015)
    k = smin(k, ell(m, V3(.32, .755, -.085), V3(.060, .034, .050)), .015)
    k = smin(k, ell(m, V3(.415, .785, -.150), V3(.028, .028, .020)), .006)
    k = k - .006 * np.cos((m[:, 0] - m[:, 1]) * 60) * (m[:, 0] > .52)
    for a, e, b in (((.62, .72), (.86, .82), .070), ((.70, .52), (.62, .34), .055), ((1.00, .14), (1.17, .12), .060), ((1.02, .12), (.90, -.02), .055), ((.86, .54), (1.05, .60), .050)):
        k = smin(k, blatt(m, a, e, b, -.050, .026, 4), .010)
    d = smin(d, k, .010)
    d = smin(d, linie(m, glatt([(.90, .10), (.86, .22), (.76, .24), (.74, .15), (.81, .14)]), .028, .014, -.04), .010)
    d = smin(d, linie(m, glatt([(.14, .46), (.32, .52), (.52, .46), (.72, .30)]), .034, .022, -.03), .012)
    return np.maximum(d, z - .015)


def _konsolkopf(p):
    """bärtiger Kopf mit Kappe an den Balkonkonsolen, 1 hoch; Nullpunkt an der Kinnspitze der Mitte"""
    c = V3(0, .52, -.10)
    d = kopf_(p, c, .10, 0, 0, '', 1.0, 4.3, 1.15)
    h = p - c
    m = _m(h)
    st = .012 * grat(h[:, 0] * 45 + 6 * np.sin(h[:, 1] * 9))
    d = smin(d, ell(m, V3(.115, -.040, -.175), V3(.070, .055, .055)), .03)
    d = smin(d, kapsel(m, V3(.025, .085, -.215), V3(.150, .105, -.165), .026, .020), .015)
    d = smin(d, kapsel(m, V3(.020, -.095, -.245), V3(.185, -.250, -.190), .034, .016) - st * .5, .015)
    d = smin(d, kapsel(m, V3(.035, -.190, -.200), V3(.075, -.520, -.160), .095, .030) - st, .03)
    d = smin(d, linie(m, glatt([(.20, .10), (.27, -.05), (.24, -.20), (.30, -.30)]), .060, .030, .03) - st, .02)
    r = np.hypot(h[:, 0], h[:, 2])
    d = smin(d, np.maximum(ell(h, V3(0, .16, .02), V3(.250, .230, .240)), .10 - h[:, 1]), .015)
    d = smin(d, np.hypot(r - .235, h[:, 1] - .130 - .05 * np.cos(np.arctan2(h[:, 0], -h[:, 2]) * 2)) - .050 + .008 * grat(np.arctan2(h[:, 0], -h[:, 2]) * 9), .015)
    d = smin(d, linie(m, spirale(.22, .30, .085, 3.4, -4.6, 12), .040, .020, -.06), .015)
    return np.maximum(d, p[:, 2] - .16)


def _tropfmuschel(p):
    """hängende Muschel mit Perlen unter den Konsolen, 1 hoch; Nullpunkt unten"""
    d = _muschel(p, (0, .92), .72, -.03, 7, -1, .26, .050)
    m = _m(p)
    d = smin(d, linie(m, spirale(.16, .93, .11, 3.0, 4.6, 12), .055, .026, -.11), .02)
    d = smin(d, ell(p, V3(0, .90, -.13), V3(.11, .10, .08)), .02)
    d = smin(d, linie(m, glatt([(.30, .62), (.44, .40), (.34, .20), (.26, .28)]), .050, .024, -.06), .02)
    return np.maximum(d, p[:, 2] - .02)


# ---------------------------------------------------------------- Hof
def _hoftrophaee(p):
    """Feld zwischen den gekuppelten Hermen: Sonnenschirm, Scheibe mit Strahlen, Band, unten Rollwerk; ,9 breit, 3,2 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = linie(p, [(0, .55), (0, 3.02)], .020, .018, -.03)
    a = np.arctan2(x, -z * 1.6 + .02)                                    # Schirm
    k = np.interp(y, [2.62, 2.72, 2.86, 2.98, 3.06], [.40, .37, .26, .10, .02])
    s = np.maximum(np.hypot(x, z * 1.7) - k - .015 * np.abs(np.cos(a * 5)), np.maximum(2.62 + .07 * np.abs(np.sin(a * 5)) - y, y - 3.06)) * .7
    d = smin(d, s, .008)
    d = smin(d, np.linalg.norm(p - V3(0, 3.10, -.04), axis=1) - .040, .01)
    for sx in (-1, 0, 1):
        d = smin(d, _quaste(p, sx * .30, 2.58, .13, -.08, .026), .006)
    r, w = np.hypot(x / .93, y - 1.62), np.arctan2(x, y - 1.62)            # Scheibe
    d = smin(d, np.maximum(r - .385, np.abs(z + .02) - .030 - .020 * (np.abs(r - .355) < .024) - .014 * np.clip(np.cos(w * 12) * 2, -1, 1) * np.clip((r - .06) * 12, 0, 1) * (r < .335)), .006)
    d = smin(d, ell(p, V3(0, 1.62, -.05), V3(.055, .055, .035)), .008)
    for sx in (-1, 1):
        d = smin(d, np.maximum(np.hypot(x - sx * .30, y - 1.32) - .13, np.abs(z + .015) - .022), .008)
    d = smin(d, linie(p, glatt([(.0, 1.20), (.05, 1.05), (-.04, .92), (.05, .78), (-.02, .62), (.10, .52)]), .034, .024, -.03, .8) - .006 * grat(y * 40 + x * 30), .010)
    d = smin(d, linie(p, glatt([(-.02, 1.05), (-.10, .95), (-.12, .80)]), .024, .010, -.025), .008)
    for A, r0, r1 in ((glatt([(.0, .08), (.16, .08), (.32, .13), (.40, .26), (.34, .38), (.27, .33)]), .052, .028), (glatt([(.02, .18), (.14, .22), (.24, .16)]), .028, .016)):
        d = smin(d, linie(m, A, r0, r1, -.035), .010)
    d = smin(d, blattwerk(p, (0, .10), .17, PI / 2, 7, -.05), .010)
    return np.maximum(d, z - .015)


def _tafel(p):
    """Trophäenrelief der Hofattika, erste Fassung: ovaler Schild zwischen Voluten, Schleife darüber, Zweige darunter; ,95 breit, 1,05 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    e = np.hypot(x / .200, (y - .52) / .270)
    d = np.maximum((e - 1) * .20, np.abs(z + .04) - .035 - .050 * np.clip(1 - e * e, 0, 1) - .018 * (np.abs(e - .88) < .10))
    d = smin(d, ell(p, V3(0, .52, -.10), V3(.075, .110, .040)) - .008 * np.sin(x * 60) * np.sin(y * 52), .015)
    for A, r0, r1 in ((glatt([(.12, .82), (.26, .84), (.33, .70), (.25, .60), (.23, .46), (.31, .34), (.38, .42), (.33, .48)]), .040, .022),
                      (glatt([(.04, .22), (.18, .18), (.30, .24), (.33, .16), (.27, .11)]), .036, .018),
                      (glatt([(.02, .88), (.14, .96), (.24, .95), (.20, .87), (.08, .88)]), .024, .016)):
        d = smin(d, linie(m, A, r0, r1, -.045) - .004 * grat(m[:, 1] * 60), .010)
    for w, l in ((.95, .34), (.45, .30), (-.70, .32)):                      # Waffen und Zweige hinter dem Schild
        A = np.array([.20, .60 if w > 0 else .36])
        d = smin(d, blatt(m, A, A + l * np.array([math.cos(w), math.sin(w)]), .055, -.03, .022, 5), .008)
    d = smin(d, traube(p, [(0, .20), (0, .06)], .075, 31, -.05), .010)
    return np.maximum(np.maximum(d, z - .015), .01 - y)


def _tafel_b(p):
    """zweite Fassung: Köcher, Bogen und Keule mit Bändern verschnürt"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = _kette(p, [(-.20, .16, -.05), (.10, .62, -.06), (.24, .86, -.05)], [.040, .062, .078])
    d = smin(d, _pfeilbund(p, (.24, .86), .95), .008)
    d = np.minimum(d, _kette(p, [(.26, .14, -.07), (.02, .54, -.09), (-.18, .88, -.07)], [.052, .034, .020]) - .006 * np.sin(x * 60) * np.sin(y * 55))
    d = smin(d, linie(p, glatt([(-.34, .28), (-.40, .42), (-.33, .56), (-.36, .66), (-.24, .80), (-.10, .84)]), .026, .020, -.045), .008)
    for A in (glatt([(.0, .55), (.16, .50), (.32, .56), (.38, .46), (.30, .38), (.24, .44)]), glatt([(-.02, .52), (-.16, .42), (-.22, .28), (-.34, .20), (-.38, .10)]), glatt([(.02, .50), (.10, .34), (.24, .28), (.38, .30), (.42, .20)])):
        d = smin(d, linie(p, A, .030, .020, -.05, .8) - .006 * grat(x * 50 + y * 40), .010)
    d = smin(d, ell(p, V3(.01, .54, -.12), V3(.085, .070, .040)) - .006 * grat(x * 70), .012)
    d = smin(d, traube(p, [(-.10, .10), (.12, .08)], .080, 33, -.04), .010)
    return np.maximum(np.maximum(d, z - .015), .01 - y)


def _pfeilbund(p, c, w):
    d = np.full(len(p), 9.0)
    for i in range(4):
        a = w + (i - 1.5) * .16
        E = (c[0] + .17 * math.cos(a), c[1] + .17 * math.sin(a))
        d = np.minimum(d, linie(p, [c, E], .012, .012, -.05 - .012 * (i % 2)))
        d = np.minimum(d, blatt(p, ((c[0] + E[0]) / 2, (c[1] + E[1]) / 2), E, .024, -.05, .012, 8))
    return d


def _behang(p):
    """Gehänge am verjüngten Schaft der Hermenpfeiler: Muschelmaske, zwei Volutenpaare, Blütenzapfen; ,60 breit, hängt von 0 bis -1,30"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = blattwerk(p, (0, -.10), .21, -PI / 2, 7, -.05)
    d = smin(d, ell(p, V3(0, -.12, -.07), V3(.085, .100, .055)), .020)
    for A, r0, r1 in ((glatt([(.05, -.06), (.18, -.04), (.25, -.14), (.21, -.26), (.12, -.34), (.10, -.46), (.18, -.52), (.23, -.45), (.18, -.41)]), .038, .020),
                      (glatt([(.03, -.52), (.13, -.58), (.17, -.70), (.10, -.80), (.03, -.76), (.05, -.70)]), .034, .018),
                      (glatt([(.10, -.62), (.23, -.62), (.26, -.72), (.20, -.75)]), .022, .014)):
        d = smin(d, linie(m, A, r0, r1, -.045) - .004 * grat(m[:, 1] * 70), .010)
    for a, e in (((.05, -.30), (.16, -.12)), ((.03, -.56), (.13, -.40)), ((.04, -.82), (.18, -.95)), ((.02, -.86), (.10, -1.06))):
        d = smin(d, blatt(m, a, e, .050, -.05, .022, 4), .008)
    for yy, r in ((-.42, .070), (-.64, .060), (-.88, .070), (-1.02, .060), (-1.14, .048), (-1.24, .032)):
        d = smin(d, ell(p, V3(0, yy, -.055), V3(r, r * .95, .045)) - .006 * np.cos(np.arctan2(x, y - yy) * 6), .012)
    return np.maximum(d, z - .015)


def _voegel(p):
    """Relief über dem rechten Hoffenster: zwei Vögel mit gespreizten Schwingen beiderseits einer hohen Vase; Nullpunkt im Bogenscheitel, 2,75 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    h = np.hypot(x, z + .02)                                               # Vase
    k = np.interp(y, [.08, .13, .17, .24, .34, .40, .46, .74, .84, .90, .98, 1.03], [.17, .17, .10, .09, .17, .19, .16, .19, .17, .12, .15, .19])
    d = np.maximum(h - k - .010 * np.cos(np.arctan2(x, -z) * 14) * (y < .42), np.maximum(.08 - y, y - 1.03)) * .8
    d = smin(d, linie(m, glatt([(.16, .72), (.26, .80), (.27, .94), (.18, .97), (.15, .92)]), .028, .020, -.05), .008)
    d = smin(d, linie(p, [(-.12, .44), (.12, .44)], .030, .030, -.14), .010)
    # Leib, Hals und Kopf wenden sich zur Vase
    lb = _kette(m, [(.68, .30, -.06), (.52, .50, -.10), (.46, .66, -.11)], [.110, .150, .100], .06)
    lb = smin(lb, _kette(m, [(.46, .66, -.11), (.50, .84, -.12), (.40, .92, -.13), (.33, .86, -.14)], [.090, .060, .056, .024], .03), .03)
    sp = grat(m[:, 0] * 70 + 14 * np.sin(m[:, 1] * 40)) * np.abs(np.sin(m[:, 1] * 44)) * .012
    d = smin(d, lb - sp, .012)
    for q in ((.56, .30), (.70, .24)):                                      # Füße auf dem Bogen
        d = smin(d, linie(m, [q, (q[0] - .06, q[1] - .20)], .024, .020, -.06), .012)
    # Schwinge: Bug oben, vier Lagen Schwungfedern nach außen unten
    d = smin(d, _kette(m, [(.52, .74, -.05), (.74, .98, -.08), (1.00, .88, -.07), (1.14, .74, -.05)], [.070, .085, .080, .050], .04) - .008 * np.sin(m[:, 0] * 60) * np.sin(m[:, 1] * 50), .015)
    for i in range(9):
        u = i / 8
        A = np.array([.66 + .46 * u, .88 - .12 * u ** 2])
        w = -1.30 + .30 * u
        l = .34 + .16 * u
        d = smin(d, blatt(m, A, A + l * np.array([math.cos(w), math.sin(w)]), .052, -.045 - .012 * (i % 2), .020, 1), .005)
    # Schwanz folgt dem Bogen nach unten
    for i in range(6):
        A = np.array([.72 + .02 * i, .30 - .02 * i])
        E = np.array([1.26 - .035 * i, -.12 - .085 * i])
        d = smin(d, blatt(m, A, E, .058, -.040 - .012 * (i % 2), .020, 1), .005)
        d = smin(d, ell(m, V3(E[0] - .03, E[1] + .02, -.055), V3(.045, .045, .022)), .01)
    return np.maximum(d, z - .015)


def _drache(p):
    """Speier am Hofbrunnen: Drachenkopf auf Felsen, Schwanz als Ring darüber; ,95 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = kasten(p, V3(0, .06, -.02), (.52, .06, .28), .012)
    rng = np.random.default_rng(5)
    for i in range(18):
        c = V3(rng.uniform(-.40, .40), rng.uniform(.14, .42), rng.uniform(-.16, .12))
        c[1] *= 1.15 - abs(c[0])
        d = smin(d, ell(rot_z(p - c, rng.uniform(-.8, .8)), V3(0, 0, 0), V3(rng.uniform(.08, .15), rng.uniform(.07, .14), rng.uniform(.08, .14))) - .010 * grat(x * 40 + y * 22 + i), .025)
    k = ell(p, V3(0, .48, -.12), V3(.215, .200, .220))
    k = smin(k, ell(p, V3(0, .38, -.30), V3(.130, .085, .110)), .04)
    k = smin(k, ell(m, V3(.055, .425, -.385), V3(.040, .032, .034)), .015)
    k = smax(k, -ell(p, V3(0, .335, -.42), V3(.075, .032, .085)), .012)
    k = smin(k, ell(p, V3(0, .290, -.33), V3(.090, .034, .075)), .015)
    k = smin(k, ell(m, V3(.105, .530, -.285), V3(.050, .050, .045)), .012)
    k = smin(k, _kette(m, [(.09, .60, -.24), (.19, .63, -.18), (.25, .56, -.10)], [.034, .030, .016]), .015)
    k = smin(k, linie(m, glatt([(.12, .36), (.22, .30), (.30, .36), (.28, .44)]), .030, .012, -.24), .012)
    d = smin(d, k - .006 * np.cos(x * 60) * np.cos(y * 60) * (z > -.20), .02)
    A = [(.02 - .20 * math.sin(w), .76 + .13 * math.cos(w), .02 - .03 * math.cos(w)) for w in np.linspace(-1.9, 1.9, 12)]
    d = smin(d, _kette(p, A, list(np.linspace(.085, .045, 12))) - .005 * np.cos(x * 70), .02)
    d = smin(d, _kette(p, [A[-1], (-.24, .78, -.06), (-.30, .72, -.10)], [.045, .055, .020]), .015)
    return np.maximum(np.maximum(d, z - .30), -y)


# ---------------------------------------------------------------- Gartenseite
def _tuermaske(p):
    """Schlussstein der Gartentür: lachender Chinese mit rundem Hut, Rollen beiderseits, geriefter Bart auf dem Keilstein; 1,6 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    w = .17 + .05 * np.clip(y / .5, 0, 1)
    d = np.maximum(np.maximum(np.abs(x) - w, np.abs(z + .10) - .14 - .10 * np.clip(y / .6, 0, 1)), np.maximum(.0 - y, y - .62)) * .9
    d = d - .010 * np.cos(y * 62 + 9 * x * x) * (np.abs(x) < .085) - .014 * (np.abs(np.abs(x) - w + .03) < .025)
    c = V3(0, .90, -.30)
    k = kopf_(p, c, -.16, 0, 0, '', 1.0, 4.0, 1.1) / 1.14
    h = rot_x(p - c, -.16) / 1.14
    n = _m(h)
    k = smin(k, ell(n, V3(.095, -.030, -.150), V3(.065, .055, .050)), .025)
    k = smin(k, ell(n, V3(.175, .0, .020), V3(.030, .070, .045)), .012)
    k = smin(k, kapsel(n, V3(.02, .070, -.180), V3(.115, .095, -.140), .018, .014), .012)
    k = smax(k, -ell(h, V3(0, -.098, -.195), V3(.055, .012, .040)), .008)
    st = .009 * grat(h[:, 0] * 60 + 5 * np.sin(h[:, 1] * 12))
    k = smin(k, kapsel(n, V3(.015, -.078, -.200), V3(.150, -.225, -.160), .024, .012) - st * .4, .010)
    k = smin(k, kapsel(h, V3(0, -.150, -.170), V3(0, -.400, -.120), .085, .050) - st, .02)
    r, a = np.hypot(h[:, 0], h[:, 2]), np.arctan2(h[:, 0], -h[:, 2])
    hu = np.maximum(r - .325, np.abs(h[:, 1] - .165 - .06 * np.clip(r / .32, 0, 1) ** 2) - .028)
    hu = smin(hu, np.hypot(r - .315, h[:, 1] - .225) - .034, .01)
    hu = smin(hu, ell(h, V3(0, .20, .02), V3(.215, .150, .210)), .02)
    d = smin(d, np.minimum(k, hu) * 1.14, .02)
    d = smin(d, _muschel(p, (0, 1.16), .30, -.12, 7, 1, .10, .055), .03)
    for A, r0, r1 in ((glatt([(.20, .62), (.34, .70), (.44, .86), (.42, 1.04), (.32, 1.08), (.29, .98), (.35, .95)]), .070, .036), (glatt([(.12, .58), (.22, .50), (.30, .54), (.27, .62)]), .050, .026)):
        d = smin(d, linie(m, A, r0, r1, -.12) - .004 * grat(m[:, 1] * 40), .020)
    d = smin(d, blatt(m, (.36, .66), (.80, .60), .085, -.05, .034, 5), .012)
    return np.maximum(d, z - .02)


def _krone_(p, c, R, H, bauch=.34, dick=.100):
    """Bügelkrone: Reif mit Steinen, Blattzacken, acht Bügel, Reichsapfel mit Kreuz; R Reifhalbmesser, H Gesamthöhe"""
    q = (p - c) / R
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    r, a = np.hypot(x, z), np.arctan2(x, -z)
    h = H / R
    d = np.maximum(np.abs(r - 1.0) - .10, np.abs(y - .20) - .18)
    for yy in (.05, .36):
        d = smin(d, np.hypot(r - 1.06, y - yy) - .065, .02)
    s = np.arctan2(np.sin(a * 8), np.cos(a * 8)) / 8
    d = smin(d, np.sqrt((s * 1.1) ** 2 + (y - .20) ** 2 + (r - 1.12) ** 2) - .085, .02)
    t = np.clip((y - .38) / .45, 0, 1)                                    # Blattzacken lehnen sich nach außen
    zw = .30 * (1 - t) + .16 * np.sin(t * PI) ** 2
    d = smin(d, np.maximum(np.maximum(np.abs(np.arctan2(np.sin(a * 8), np.cos(a * 8)) / 8 * 1.1) - zw * .62, np.abs(r - 1.02 - .22 * t) - .07), np.maximum(.36 - y, y - .86)) * .8, .02)
    b = np.arctan2(np.sin(a * 8 + PI), np.cos(a * 8 + PI)) / 8
    u = np.linspace(0, 1, 12)
    P = [(1.0 + bauch * math.sin(v * PI * .72) - (.70 + .73 * bauch) * v ** 2.6, .40 + (h - 1.05) * math.sin(v * PI * .5) ** .9) for v in u]
    e = np.full(len(p), 9.0)
    for (r0, y0), (r1, y1) in zip(P[:-1], P[1:]):
        o, f = np.array([r0, y0]), np.array([r1 - r0, y1 - y0])
        w = np.clip(((r - r0) * f[0] + (y - y0) * f[1]) / (f @ f), 0, 1)
        e = np.minimum(e, np.sqrt((r - r0 - w * f[0]) ** 2 + (y - y0 - w * f[1]) ** 2 + (b * np.maximum(r, .05)) ** 2) - dick)
    e = e - .3 * dick * np.cos((y * 1.0 + r * .6) * 17)
    d = smin(d, e, .03)
    top = .40 + (h - 1.05)
    d = smin(d, np.linalg.norm(q - V3(0, top + .17, 0), axis=1) - .20, .02)
    kr = np.minimum(np.maximum(np.abs(x) - .055, np.abs(y - top - .52) - .20), np.maximum(np.abs(x) - .17, np.abs(y - top - .56) - .055))
    d = np.minimum(d, np.maximum(kr, np.abs(z) - .05))
    d = smin(d, np.maximum(ell(q, V3(0, .30, 0), V3(.90, .62, .90)), .1 - y), .02)       # Futter
    return d * R


def _medaillon(p):
    """Bildnis Augusts des Starken im Oval, Königskrone darüber, Palmen und Eichenlaub auf dem Fensterbogen, unten Ordenskartusche; 2,3 breit, 2,45 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    e = np.hypot(x / .61, (y - 1.13) / .645)
    d = np.maximum((e - 1) * .6, np.abs(z + .04) - .060 + .050 * (e < .72))
    d = smin(d, np.maximum(np.abs(e - .72) * .6 - .020, np.abs(z + .075) - .050), .006)
    # Brustbild im Profil nach rechts (Betrachter), Allongeperücke
    q = p - V3(-.02, 1.20, -.055)
    f = smin(ell(q, V3(-.03, .06, 0), V3(.105, .150, .050)), ell(q, V3(-.085, -.01, 0), V3(.060, .075, .040)), .02)
    f = smin(f, linie(q, [(-.120, .105), (-.150, .040), (-.128, .025)], .018, .014, -.01), .010)
    f = smin(f, linie(q, [(-.118, -.010), (-.135, -.020)], .014, .012, -.01), .008)
    f = smin(f, linie(q, [(-.02, -.06), (.03, -.20)], .060, .075, .0, .8), .02)
    lk = .012 * np.sin(q[:, 0] * 75 + 9 * np.sin(q[:, 1] * 18)) * np.sin(q[:, 1] * 62)
    f = smin(f, linie(q, glatt([(-.04, .20), (.07, .17), (.115, .03), (.135, -.12), (.205, -.24)]), .072, .062, -.004, .8) - lk, .012)
    f = smin(f, np.maximum(ell(q, V3(.02, -.36, .0), V3(.250, .165, .070)), -.43 - q[:, 1]) - .008 * grat(q[:, 0] * 34 - q[:, 1] * 30), .02)
    d = smin(d, np.maximum(f, (e - .70) * .6), .008)
    d = np.minimum(d, np.maximum(_krone_(p, V3(0, 1.80, -.02), .285, .62), z + -.02))
    # Palmwedel und Eichenlaub
    for i, (a0, l) in enumerate(((.95, .66), (.72, .74), (.48, .78), (.24, .72), (.02, .58))):
        A = np.array([.42, .40])
        E = A + l * np.array([math.cos(a0) * .95, math.sin(a0)])
        d = smin(d, linie(m, glatt([tuple(A), tuple((A + E) / 2 + np.array([-.04, .10])), tuple(E), tuple(E + np.array([.06, -.07]))]), .066, .034, -.05 - .010 * i) - .007 * grat((m[:, 0] * math.sin(a0) - m[:, 1] * math.cos(a0)) * 70), .008)
    d = smin(d, linie(m, glatt([(.24, .28), (.42, .34), (.56, .62), (.58, .86)]), .042, .020, -.075), .012)
    d = smin(d, laub(m, [(.36, .30), (.66, .22), (.92, .06), (1.04, -.08)], .22, .060, 13, -.045, n=11), .010)
    d = smin(d, traube(m, [(.88, .22), (1.02, .10)], .085, 7, -.05), .010)
    # Ordenskartusche mit Rollen
    b = np.interp(y, [.0, .08, .22, .40, .48], [.02, .13, .17, .20, .24])
    d = smin(d, np.maximum(np.maximum(np.abs(x) - b, np.maximum(-y, y - .48)) * .8, np.abs(z + .10) - .075), .012)
    st = np.hypot(x, y - .22)
    d = smin(d, np.maximum(st - .055 - .040 * np.abs(np.cos(np.arctan2(x, y - .22) * 2)) ** .5, np.abs(z + .17) - .030), .006)
    d = smin(d, linie(m, glatt([(.24, .46), (.32, .40), (.30, .30), (.22, .20), (.26, .06), (.33, .0)]), .036, .024, -.09), .010)
    d = smin(d, _muschel(p, (0, .47), .20, -.12, 7, 1, .10, .025), .010)
    for sx in (-1, 1):
        t = np.stack([(x * sx - .44) * .94 + (y - .13) * .34, (y - .13) * .94 - (x * sx - .44) * .34, z + .07], 1)
        d = smin(d, np.maximum(np.abs(np.hypot(t[:, 1], t[:, 2]) - .055) - .016, np.abs(t[:, 0]) - .15), .010)
    return np.maximum(d, z - .015)


def _gartenkrone(p):
    """bekrönte Wappenkartusche der Gartenattika: 5,5 breit, 3,6 hoch; Ovalschild in Volutenrahmen, Füllhörner mit Früchten und Federn"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    e = np.hypot(x / .52, (y - .98) / .62)
    d = np.maximum((e - 1) * .5, np.abs(z + .16 + .10 * np.clip(1 - e * e, 0, 1)) - .12)
    re = .5 * np.sin(x * 26 + 2.2 * np.sin(y * 9)) * np.sin(y * 21) + .5 * np.sin(x * 13 - y * 17)       # Wappenfelder als Relief
    d = d - .022 * re * (e < .86) - .035 * (np.abs(e - .95) < .055)
    h = np.maximum(np.maximum(np.abs(x) - .15, np.abs(y - 1.02) - .20), np.abs(z + .30) - .055)
    d = smin(d, h, .01)
    d = smin(d, _platt(p, np.maximum((np.hypot(x / .92, (y - .92) / .98) - 1) * .9, -y), -.10), .02)
    for A, r0, r1, zz in ((glatt([(.0, 1.76), (.30, 1.78), (.62, 1.72), (.86, 1.52), (.84, 1.24), (.62, 1.16), (.52, 1.32), (.64, 1.42)]), .105, .050, -.24),
                          (glatt([(.80, 1.24), (.92, .96), (.90, .62), (.72, .46), (.56, .56), (.62, .72)]), .100, .050, -.24),
                          (glatt([(.88, .56), (1.02, .30), (.86, .08), (.60, .10), (.40, .20), (.10, .16)]), .095, .060, -.20)):
        d = smin(d, linie(m, A, r0, r1, zz) - .010 * grat(m[:, 1] * 22), .025)
    d = smin(d, blattwerk(p, (0, .16), .32, PI / 2, 7, -.24), .02)
    d = smin(d, _teil(np.full(len(p), 9.0), m, (.80, .0, -.45), (2.75, 1.75, .06), _gk_seite, .01), .02)
    # Lambrequin und Kissen, Krone
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .28 - .06 * np.cos((y - 1.9) * 9), np.maximum(1.66 - y, y - 2.10)), np.abs(z + .20) - .18) * .9 - .012 * np.cos(x * 30 + y * 30) * np.cos(x * 30 - y * 30), .02)
    d = smin(d, linie(m, spirale(.42, 2.02, .12, 3.3, -5.0, 14), .070, .036, -.22), .02)
    d = np.minimum(d, _krone_(p, V3(0, 2.14, -.20), .46, 1.22, .50, .135))
    return np.maximum(np.maximum(d, z - .10), -y - .02)


def _gk_seite(m):
    """rechte Hälfte des Beiwerks der Gartenkartusche"""
    d = _platt(m, np.maximum(np.maximum(m[:, 1] - .10 - np.interp(m[:, 0], [.8, 1.6, 2.7], [1.10, .85, .02]), m[:, 0] - 2.70), -m[:, 1]) * .8, -.04)
    d = smin(d, traube(m, [(.98, 1.22), (1.14, 1.02), (1.24, .76), (1.18, .52)], .20, 61, -.18, 1.5), .02)
    k = _kette(m, [(1.02, .12, -.16), (1.30, .20, -.18), (1.52, .46, -.18), (1.60, .80, -.17)], [.07, .11, .16, .20]) - .016 * np.cos(m[:, 1] * 34 + m[:, 0] * 16)
    d = smin(d, k, .03)
    for i, (w, l) in enumerate(((1.85, .60), (1.45, .86), (1.10, .92), (.75, .88), (.42, .80), (.10, .66))):       # Straußenfedern, Spitzen überfallend
        A = np.array([1.55, .74])
        t = np.array([math.cos(w), math.sin(w)])
        E = A + l * t
        s = np.array([t[1], -t[0]]) if w < 1.6 else np.array([-t[1], t[0]])
        d = smin(d, linie(m, glatt([tuple(A), tuple(A + .55 * l * t - .05 * s), tuple(E), tuple(E + .15 * s - .04 * t), tuple(E + .16 * s - .16 * t)]), .085, .050, -.12 - .02 * (i % 2)) - .010 * grat((m[:, 0] * t[1] - m[:, 1] * t[0]) * 46), .012)
    d = smin(d, laub(m, [(1.10, .36), (1.60, .42), (2.10, .26), (2.60, .06)], .40, .11, 67, -.12, n=12), .015)
    return d


class Rock:
    """Trophäe der Gartenattika in Metern: Schuppenpanzer mit Helm, Arme als leere Ärmel, Schild, Fahnen, Trommel; 1,9 breit, 1,65 hoch"""

    def __init__(self, s=1):
        self.s = s
        self.lo, self.hi = V3(-1.26, -.03, -.56), V3(1.26, 1.78, .42)
        self.tris = 5200

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = _m(p)
        r, a = np.hypot(x / 1.12, (z + .02) / .82), np.arctan2(x, -z - .02)
        k = np.interp(y, [.30, .42, .56, .78, .98, 1.10, 1.18], [.36, .31, .27, .31, .33, .24, .13])
        d = np.maximum((r - k) * .8, np.maximum(.30 - y, y - 1.18))
        d = d - .012 * np.abs(np.sin(a * 11 + PI / 2 * np.floor(y * 16))) * (y > .52) * (y < 1.05)              # Schuppen
        for y0, y1, r0 in ((.26, .50, .335), (.04, .34, .375)):
            st = np.abs(np.sin(a * 8 + y0 * 9))
            d = smin(d, np.maximum(np.abs(r - r0 - .30 * np.clip(y1 - y, 0, 1)) - .020 - .012 * (st > .25), np.maximum(y0 + .03 * (st < .25) - y, y - y1)) * .85, .01)
        d = smin(d, np.maximum(np.abs(r - .285) - .026, np.abs(y - .53) - .035), .012)
        d = smin(d, _kette(m, [(.34, 1.02, .0), (.50, .82, -.06), (.52, .62, -.14)], [.125, .115, .125]) - _falten(y * .8, x, .014), .03)
        d = smin(d, ell(m, V3(.34, 1.05, -.02), V3(.135, .110, .130)) - .010 * grat(m[:, 0] * 40 + z * 30), .02)
        # Helm: offen, dunkle Höhlung, Kamm
        c = V3(0, 1.36, -.02)
        h = p - c
        he = ell(h, V3(0, .02, .02), V3(.175, .215, .205))
        he = smax(he, -np.maximum(ell(h, V3(0, -.06, -.16), V3(.115, .145, .19)), -.4 - h[:, 2]), .012)
        he = np.minimum(he, np.maximum(np.maximum(np.abs(np.hypot(h[:, 1] + .02, h[:, 2] - .02) - .225) - .034, np.abs(h[:, 0]) - .018), .02 - h[:, 1] - .8 * np.maximum(h[:, 2], 0)))
        he = smin(he, np.maximum(np.abs(np.hypot(h[:, 0], h[:, 2] - .02) - .175) - .024, np.abs(h[:, 1] + .165) - .040), .01)
        d = smin(d, he, .012)
        # Fahnen und Schild
        for i, (w, l) in enumerate(((-.95, 1.05), (-.55, 1.30), (.52, 1.32), (.92, 1.08))):
            o = V3(math.sin(w) * .10, .42, .14)
            e = o + V3(math.sin(w) * l * .88, math.cos(w) * l * .90, .06)
            d = np.minimum(d, kapsel(p, o, e, .024, .020))
            f = rot_z(p - (o * .35 + e * .65), -w)
            sg = 1 if w > 0 else -1
            tu = np.maximum(np.maximum(np.abs(f[:, 0] + sg * -.13) - .17 - .03 * np.sin(f[:, 1] * 9 + i), np.abs(f[:, 1]) - .33 - .03 * np.sin(f[:, 0] * 22)), np.abs(f[:, 2] - .02 - .035 * np.sin(f[:, 0] * 26 + 3 * f[:, 1])) - .028) * .8
            d = smin(d, tu, .015)
        q = rot_y(rot_z(p - V3(-.66, .42, -.16), .15), .45)
        e = np.hypot(q[:, 0] / .30, q[:, 1] / .42)
        s = np.maximum((e - 1) * .30, np.abs(q[:, 2] - .10 * e * e) - .026 - .020 * (np.abs(e - .92) < .07))
        d = np.minimum(d, smin(s, ell(q, V3(0, 0, -.02), V3(.09, .11, .06)) - .008 * grat(np.arctan2(q[:, 0], q[:, 1]) * 6), .015))
        t = rot_z(p - V3(.66, .24, -.12), .35)
        rr = np.hypot(t[:, 0], t[:, 2])
        d = np.minimum(d, np.maximum(rr - .215 - .022 * (np.abs(np.abs(t[:, 1]) - .17) < .03) - .006 * np.abs(np.sin(np.arctan2(t[:, 0], t[:, 2]) * 6)), np.abs(t[:, 1]) - .21))
        d = np.minimum(d, _pfeile(p - V3(.0, .0, .02), (.36, .22), (.86, .92), .080, -.02, 5))
        return np.minimum(np.maximum(d, -y), kasten(p, V3(0, .02, -.04), (.94, .03, .34), .008))


# ---------------------------------------------------------------- Portikus
def _feston(p):
    """Maske mit Muschel und Blumengehänge über den Bögen der Durchfahrt; Nullpunkt .52 unter dem Scheitel eines 2,78 breiten Bogens, 2,8 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    d = _muschel(p, (0, 1.00), .40, -.05, 9, 1, .12, .034)
    k = kopf_(p, V3(0, .98, -.10), .05, 0, 0, 'lang', 2.0, 1.75)
    d = smin(d, k, .02)
    d = smin(d, linie(m, spirale(.27, .92, .115, 2.4, -5.0, 14), .046, .020, -.07), .015)
    d = smin(d, linie(m, glatt([(.0, .72), (.12, .74), (.22, .82)]), .050, .036, -.06), .015)
    d = smin(d, traube(m, [(.34, .88), (.58, .72), (.84, .66), (1.06, .74), (1.20, .86)], .125, 17, -.060, 1.1), .012)
    d = smin(d, _schleife_(m, 1.22, .88), .010)
    d = smin(d, linie(m, glatt([(.20, .94), (.58, .72), (.84, .66), (1.06, .74), (1.22, .84), (1.25, .40), (1.23, .02)]), .070, .050, .0, .8), .015)
    d = smin(d, traube(m, [(1.24, .80), (1.26, .54), (1.24, .28), (1.23, .06)], .105, 19, -.050, 1.0), .012)
    d = smin(d, blatt(m, (1.23, .08), (1.23, -.14), .050, -.03, .024, 4), .008)
    return np.maximum(d, z - .015)


def _schleife_(m, cx, cy):
    q = m - V3(cx, cy, 0)
    d = ell(q, V3(0, 0, -.05), V3(.040, .040, .035))
    for sx in (-1, 1):
        d = smin(d, linie(q, glatt([(0, 0), (sx * .08, .08), (sx * .15, .05), (sx * .10, -.02), (0, 0)]), .022, .020, -.035), .010)
    return d


def _palaiskartusche(p):
    """Wappenkartusche über dem Loggiabogen: Schild in Rollwerk, Königskrone, Rosengehänge auf dem Bogen; Nullpunkt .49 unter dem Scheitel, 3,7 breit, 2,45 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    b = np.interp(y, [.74, .84, 1.05, 1.35, 1.66, 1.82], [.03, .24, .37, .40, .37, .42])
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(.74 - y, y - 1.82)) * .8, np.abs(z + .10) - .13 + .25 * x * x)
    fe = np.minimum(np.abs(x), np.abs(y - 1.36))                           # vier Felder und Herzschild
    d = d - .012 * np.clip(1 - fe / .020, 0, 1) * (np.abs(x) < b - .03)
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .12, np.abs(y - 1.36) - .16), np.abs(z + .22) - .035), .008)
    d = d - .012 * np.sin(np.abs(x) * 38 + 3 * np.sin(y * 13 + np.sign(x))) * np.sin(y * 23 + 2 * np.sin(x * 21)) * (np.abs(x) < b - .05)
    for A, r0, r1, zz in ((glatt([(.42, 1.84), (.56, 1.78), (.62, 1.58), (.54, 1.34), (.56, 1.12), (.72, .98), (.84, 1.06), (.78, 1.18)]), .070, .034, -.12),
                          (glatt([(.10, .80), (.28, .84), (.44, 1.00), (.52, 1.22)]), .060, .040, -.14),
                          (glatt([(.44, 1.86), (.72, 1.92), (.96, 1.82), (1.14, 1.92), (1.16, 2.08), (1.06, 2.08)]), .056, .026, -.08)):
        d = smin(d, linie(m, A, r0, r1, zz) - .006 * grat(m[:, 1] * 30), .015)
    d = smin(d, traube(m, [(.62, 1.86), (.84, 1.78), (1.02, 1.80)], .085, 29, -.10), .010)
    for i, (w, l) in enumerate(((.95, .46), (.55, .56), (.12, .56), (-.30, .46))):       # Fahnen und Palmen seitlich des Schildes
        A = np.array([.70, 1.02])
        d = smin(d, blatt(m, A, A + l * np.array([math.cos(w), math.sin(w)]), .115, -.05 - .012 * i, .030, 6), .010)
    r = np.hypot(m[:, 0] - 1.08, m[:, 1] - 1.12)                              # Rundschilde
    d = smin(d, np.maximum(r - .235, np.abs(z + .03) - .035 - .020 * (np.abs(r - .20) < .03) - .10 * np.clip(.12 - r, 0, 1)), .010)
    d = smin(d, linie(m, glatt([(.0, .92), (.52, .82), (.96, .60), (1.36, .26), (1.64, -.08), (1.76, -.36)]), .110, .050, .0, .7), .015)
    d = smin(d, traube(m, [(.05, .92), (.52, .84), (.96, .62), (1.36, .28), (1.62, -.04)], .165, 37, -.090, 1.2), .015)
    d = smin(d, traube(m, [(1.62, .10), (1.72, -.16), (1.76, -.36)], .115, 39, -.060), .012)
    d = np.minimum(d, np.maximum(_krone_(p, V3(0, 1.86, -.06), .27, .60), z - .02))
    return np.maximum(d, z - .015)


def _seitenwappen(p):
    """Trophäenrelief über dem Seitenbogen der Loggia: Ovalschild zwischen Harnischteilen, Flügeln und Köchern; Nullpunkt .08 unter dem Bogenscheitel; 3,5 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    e = np.hypot(x / .44, (y - 1.18) / .56)
    d = np.maximum((e - 1) * .42, np.abs(z + .06) - .075 - .05 * np.clip(1 - e * e, 0, 1) - .030 * (np.abs(e - .92) < .07))
    d = d - .014 * np.cos(x * 16 + 1.0) * np.cos(y * 13) * (e < .80)
    for A, r0, r1 in ((glatt([(.0, .60), (.28, .64), (.52, .86), (.58, 1.18), (.48, 1.50), (.36, 1.52), (.40, 1.40)]), .062, .030), (glatt([(.05, 1.80), (.26, 1.78), (.40, 1.66)]), .055, .030)):
        d = smin(d, linie(m, A, r0, r1, -.09) - .005 * grat(m[:, 1] * 32), .012)
    for i, (w, l) in enumerate(((1.10, .70), (.80, .80), (.50, .84), (.20, .80), (-.10, .70))):       # Schwingen
        A = np.array([.56, 1.05])
        d = smin(d, blatt(m, A, A + l * np.array([math.cos(w), math.sin(w)]), .105, -.045 - .010 * (i % 2), .030, 8), .010)
    k = _kette(m, [(.70, .70, -.05), (.98, .62, -.07), (1.16, .36, -.06)], [.13, .17, .12]) - .010 * np.abs(np.sin(m[:, 0] * 26 + m[:, 1] * 9))
    d = smin(d, k, .015)
    d = smin(d, _pfeile(m, (1.02, .30), (1.44, .98), .095, -.06, 5), .010)
    d = smin(d, _kette(m, [(1.18, .20, -.05), (1.42, .0, -.06), (1.56, -.34, -.05), (1.52, -.62, -.04)], [.11, .12, .09, .04]) - .009 * grat(m[:, 1] * 24 + m[:, 0] * 14), .015)
    d = smin(d, laub(m, [(.95, .16), (1.30, -.16), (1.44, -.70)], .22, .06, 53, -.03, n=8), .010)
    return np.maximum(np.maximum(d, z - .015), y - 1.96)


class Relief:
    """Figurengruppe vor einer Wand: Tiefe gestaucht, Rückseite an der Wand abgeschnitten; dazu ein eigenes Beiwerk"""

    def __init__(self, lo, hi, teile, beiwerk, flach=.72, tris=30000, nz=190):
        self.lo, self.hi, self.t, self.b, self.f, self.tris, self.nz = V3(*lo), V3(*hi), teile, beiwerk, flach, tris, nz

    def __call__(self, p):
        d = self.b(p)
        s = p / V3(1, 1, self.f)
        for f, o, a, g in self.t:
            q = rot_y(s - V3(*o), a) / g
            nah = np.all((q > f.lo - .04) & (q < f.hi + .04), 1)
            if nah.any():
                e = np.full(len(p), 9.0)
                e[nah] = f(q[nah]) * g * self.f
                d = smin(d, e, .02)
        return np.maximum(d, p[:, 2] - .02)


class Bekleidet(Sitzfigur):
    """Sitzfigur in geschlossenem Obergewand; der Umhang läuft von der Schulter quer über den Leib auf den Schoß"""

    def __init__(self, *a, um=1, **k):
        super().__init__(*a, **k)
        self.um = um
        self.lo, self.hi = np.minimum(self.lo, V3(-.36, -.01, -.44)), np.maximum(self.hi, V3(.36, 1.08, .32))

    def __call__(self, p):
        d = super().__call__(p)
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        br, u, ph = V3(0, .665, .05 + self.lehne * .3), self.um, self.ph
        f = (grat(x * 58 + 34 * np.abs(x) * (y - .5) * 8 + 9 * np.sin(y * 16) + ph[0]) * .6 + grat(x * 36 - 30 * y + ph[1]) * .4) * .013
        d = smin(d, smin(ell(p, br + V3(0, .01, -.012), V3(.126, .112, .108)), kapsel(p, V3(0, .50, .035), V3(0, .61, .035), .112, .112), .04) - f, .035)
        d = smin(d, _kette(p, [(-.045, .775, -.01), (.0, .745, -.055), (.045, .775, -.01)], [.022, .026, .022], .02) - f * .5, .02)
        g = grat(38 * (y - u * .75 * x) + 16 * np.sin(x * 9 + ph[2])) * .014
        d = smin(d, _kette(p, [(-u * .135, .740, .03), (-u * .075, .650, -.075), (u * .045, .560, -.090), (u * .150, .500, -.06), (u * .185, .455, -.13)], [.052, .050, .056, .066, .060], .05) - g, .025)
        d = smin(d, _kette(p, [(-.16, .475, -.18), (.0, .455, -.215), (.16, .480, -.18)], [.060, .054, .060], .05) - grat(y * 46 - 40 * np.abs(x) + ph[4]) * .013, .035)
        for sx, e in ((1, self.r[0]), (-1, self.l[0])):                             # bauschige Ärmel bis zum Ellbogen
            a = br + V3(sx * .125, .065, .012)
            d = smin(d, kapsel(p, a, a * .25 + e * .75, .060, .062) - grat(y * 70 + sx * x * 90 + ph[5]) * .011, .02)
        return d


def _wedel(p, P, br, z, n):
    """Palmwedel: Rippe entlang P, davon beiderseits lange, zur Spitze geneigte Fiedern wie ein Kamm"""
    P = np.asarray(P, float)
    x, y = p[:, 0], p[:, 1]
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    b, t = np.full(len(p), 1e9), np.zeros(len(p))
    for i in range(len(P) - 1):
        e = P[i + 1] - P[i]
        q = np.clip(((x - P[i, 0]) * e[0] + (y - P[i, 1]) * e[1]) / (e @ e), 0, 1)
        s = np.hypot(x - P[i, 0] - q * e[0], y - P[i, 1] - q * e[1])
        m = s < b
        b[m], t[m] = s[m], (L[i] + q * (L[i + 1] - L[i]))[m] / L[-1]
    w = br * np.sin(PI * np.clip(.10 + .88 * t, 0, 1)) ** .7
    c = np.cos(2 * PI * n * (t - .55 * b / L[-1]))
    r = np.clip(b / np.maximum(w, .01), 0, 1)
    d = np.maximum((b - w * (.80 + .20 * c)) * .7, np.abs(p[:, 2] - z + .05 * r) - .022 - .016 * c * np.clip(r * 3, 0, 1))
    d = np.maximum(d, (-.35 - c) * .03 * (r > .35))
    return np.minimum(d, np.maximum(b - .022, np.abs(p[:, 2] - z) - .045))


def _palme(p, c, l, n, w0, w1, z, seed=0, dach=None, breit=.24):
    """Palmkrone oder Staude: überhängende gefiederte Wedel. dach = (Scheitelhöhe, Steigung): Wedel enden unter der Giebelschräge"""
    d = np.full(len(p), 9.0)
    for i in range(n):
        w = w0 + (w1 - w0) * i / max(1, n - 1)
        t = np.array([math.cos(w), math.sin(w)])
        A = np.array(c)
        g = l * (1 - .14 * (i % 2))
        if dach:                                                               # kürzen, bis Spitze und Bogen frei unter der Schräge liegen
            while g > .3 and any((A + k * g * t)[1] + .16 * g * k > dach[0] - dach[1] * abs((A + k * g * t)[0]) for k in (.6, .9)):
                g *= .95
        E = A + g * t + np.array([0, -.42 * g * abs(t[0])])
        M = A + .55 * g * t + np.array([0, .10 * g])
        P = np.array(glatt([tuple(A), tuple(M), tuple(E)], 6))
        lo, hi = P.min(0) - .28 * l, P.max(0) + .28 * l
        nah = (p[:, 0] > lo[0]) & (p[:, 0] < hi[0]) & (p[:, 1] > lo[1]) & (p[:, 1] < hi[1])
        if nah.any():
            d[nah] = np.minimum(d[nah], _wedel(p[nah], P, breit * min(l, g * 1.25), z - .035 * (i % 3), 9))
    return d


def _vase(p, c, g, rillen=.012):
    """bauchiges Deckelgefäß, Höhe g"""
    q = (p - V3(*c)) / g
    r = np.hypot(q[:, 0], q[:, 2])
    k = np.interp(q[:, 1], [0, .06, .12, .40, .66, .78, .84, .90, .96, 1.0], [.17, .17, .11, .27, .29, .17, .13, .20, .08, .03])
    return np.maximum(r - k - rillen * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 11) * (q[:, 1] < .74), np.maximum(-q[:, 1], q[:, 1] - 1)) * .75 * g


def _schale(p, c, r, seed=0):
    """flache Schale mit Früchten oder Porzellan, in Brusthöhe getragen"""
    q = p - V3(*c)
    h = np.hypot(q[:, 0], q[:, 2] * 1.25)
    d = np.maximum(h - r * np.interp(q[:, 1] / r, [-.34, -.20, .0, .06], [.45, .80, 1.0, 1.04]), np.maximum(-.34 * r - q[:, 1], q[:, 1] - .06 * r)) * .8
    for i in range(6):
        a = i * 2.4 + seed
        d = np.minimum(d, ell(q, V3(.55 * r * math.cos(a), .16 * r + .10 * r * (i % 3), -.25 * r - .30 * r * math.sin(a)), V3(.26, .24 + .10 * (i % 2), .26) * r))
    return d


def _kegelhut(p, c, r, neig=0.0):
    q = rot_z(p - V3(*c), neig)
    h = np.hypot(q[:, 0], q[:, 2])
    return np.maximum(h - r * np.interp(q[:, 1] / r, [-.12, .0, .12, 1.0, 1.35], [1.05, 1.0, .72, .16, .03]), np.maximum(-.12 * r - q[:, 1], q[:, 1] - 1.35 * r)) * .7


def _giebelgrund(p):
    """Felsboden, Tisch mit Porzellan, Gefäße, Palmen und Pflanzen des Giebelreliefs"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    h = np.interp(np.abs(x), [0, 1.2, 2.6, 3.8, 5.2, 6.6, 7.6], [.44, .42, .38, .32, .18, .08, .02]) + .035 * np.sin(x * 5.1) + .025 * np.sin(x * 11.3 + 1)
    tief = .10 + .36 * np.clip(1 - y / np.maximum(h, .02), 0, 1) ** .6 + .06 * np.sin(x * 7 + y * 9)
    d = np.maximum(np.maximum(y - h, -.02 - y), -z - tief) * .7
    d = np.maximum(d, np.abs(x) - 7.5) - .016 * grat(x * 7 + y * 16 + 2 * np.sin(x * 2))
    # Tisch vor dem Thron: Platte, Zarge, Fußgesims
    for b, y0, y1, t in ((.74, .40, .50, .46), (.66, .48, .82, .38), (.72, .80, .86, .43), (.78, .85, .93, .47)):
        d = np.minimum(d, kasten(p, V3(-.01, (y0 + y1) / 2, -.02), (b, (y1 - y0) / 2, t), .010))
    d = np.minimum(d, _schale(p, (-.12, .99, -.30), .19, 1.0))
    d = smin(d, np.maximum(np.hypot((x - .02) / .55, (y - 1.62) / .80) - 1, np.abs(z) - .16 - .05 * np.sin(x * 9 + 3 * np.sin(y * 6))) * .5 - .014 * grat(x * 14 - y * 5), .02)      # Thronsitz mit Behang
    # Palme mit überhängender Krone über der Thronenden, kleinere links davon
    d = np.minimum(d, _teil(np.full(len(p), 9.0), p, (.70, .4, -.24), (1.15, 2.3, .05), lambda q: kapsel(q, V3(.92, .5, -.05), V3(1.02, 2.15, -.07), .075, .050) - .010 * np.cos(q[:, 1] * 46), .01))
    d = np.minimum(d, _palme(p, (1.12, 2.24), .72, 7, 3.1, -.05, -.10, 0, (3.62, .438)))
    d = np.minimum(d, _palme(p, (.10, 2.80), 1.42, 11, 3.45, -.31, -.17, 0, (3.62, .438), .27))
    # Gefäße
    for c, g in (((.84, .36, -.40), .68), ((.44, .42, -.44), .24), ((-.42, .42, -.46), .26), ((-.84, .42, -.36), .34), ((-2.10, 1.34, -.50), .60), ((-3.96, .34, -.28), .34), ((-4.16, .30, -.12), .52), ((2.44, .36, -.44), .26), ((1.94, .36, -.50), .20)):
        d = np.minimum(d, _vase(p, c, g))
    for c, r in (((2.94, 1.36, -.50), .36), ((1.74, 1.84, -.42), .29), ((.98, 1.36, -.52), .30), ((-3.44, 1.12, -.46), .17), ((.72, 1.62, -.40), .16)):
        d = np.minimum(d, _schale(p, c, r, c[0]))
    d = np.minimum(d, _kegelhut(p, (3.76, 1.50, -.24), .185, -.30))
    d = np.minimum(d, np.maximum(np.hypot(np.hypot(x - 2.16, z + .24) * .8, (y - 2.24) * 2.1) - .170, 2.21 - y) * .5)          # breiter flacher Hut
    r = np.hypot(x + 4.52, y - .33)                                          # liegender Krug des Flussgottes, das Wasser läuft über den Fels
    d = smin(d, np.maximum(np.abs(r - .20) - .050, np.abs(z + .22) - .17), .02)
    d = smin(d, np.maximum(r - .21, np.abs(z + .10) - .08), .02)
    d = np.minimum(d, _teil(np.full(len(p), 9.0), p, (-5.7, .2, -.44), (-5.2, 1.3, .0), lambda q: smin(kapsel(q, V3(-5.36, 1.18, -.24), V3(-5.50, .50, -.30), .028, .034), ell(q, V3(-5.53, .40, -.31), V3(.085, .15, .035)), .01), .01))
    # Stauden: Palmen am Flussgott, Schilf hinter der Liegenden, Kraut in den Zwickeln
    for cx, y0, l, n in ((-4.06, .66, .46, 5), (-4.42, .74, .62, 7), (6.02, .44, .56, 6), (6.36, .22, .44, 5), (-5.86, .34, .46, 5), (-6.30, .12, .38, 5), (-6.80, .05, .26, 4), (6.86, .05, .30, 5), (7.18, .02, .20, 4), (4.30, .34, .44, 5)):
        d = np.minimum(d, _palme(p, (cx, y0), l, n, 2.75, .40, -.08, 0))
    # flaches Relief einer Stadt hinter der Liegenden
    for cx, b, y1 in ((4.74, .18, 1.16), (4.44, .11, 1.36), (4.20, .15, 1.06)):
        d = np.minimum(d, kasten(p, V3(cx, y1 / 2, .0), (b, y1 / 2, .055), .01))
    return d


def _giebel():
    """„Sachsen empfängt die Gaben Chinas“: thronende Saxonia unter Palmen, links Chinesen mit Porzellan, rechts Minerva und die Künste, außen Flussgötter.
    Stand und Größe der Figuren nach den beiden Frontaufnahmen des Giebels, die Köpfe reichen bis dicht unter die Schräge"""
    H = Heiliger
    traegt = dict(armr=(V3(.19, .62, -.06), V3(.12, .66, -.20)), arml=(V3(-.19, .62, -.06), V3(-.12, .66, -.20)))
    st = lambda f, x, kopf, y0, z, a: (f, (x, y0, z), a, (kopf - y0) / .925)           # Stehende nach gemessener Kopfhöhe
    si = lambda f, x, kopf, y0, z, a: (f, (x, y0, z), a, (kopf - y0) / .90)
    nimmt = dict(armr=(V3(.20, .60, -.10), V3(.12, .58, -.30)), arml=(V3(-.20, .60, -.10), V3(-.10, .60, -.30)))
    T = [si(Bekleidet(301, um=1, haar='lang', armr=(V3(.21, .60, -.02), V3(.15, .48, -.20)), arml=(V3(-.25, .60, -.04), V3(-.38, .50, -.20)), dreh=-.15, neig=.16, fels=False), .02, 2.62, .92, -.30, -.12),
         st(H(300, 1, kopf='locken', mantel=1, dreh=-.4, **traegt), .52, 2.18, .88, -.14, -.35),
         # links vom Betrachter (+x): der Zug der Chinesen, vorn drei Träger, dahinter die Köpfe der zweiten Reihe
         st(H(302, 1, kopf='bart', mantel=1, dreh=-.45, **traegt), 2.86, 2.04, .34, -.14, -.45),
         st(H(303, -1, kopf='bart', mantel=-1, dreh=-.35, **traegt), 2.14, 2.20, .36, -.14, -.50),
         si(Sitzfigur(304, haar='bart', frau=False, dreh=-.40, neig=.25, knie=(.10, -.05), **nimmt), 1.46, 1.62, .36, -.26, -.75),
         st(H(305, 1, kopf='schleier', mantel=1, dreh=-.3, **traegt), 1.36, 1.92, .42, .0, -.35),
         st(H(323, -1, kopf='locken', mantel=1, dreh=-.5, **traegt), .96, 1.86, .42, -.02, -.55),
         st(H(308, 1, kopf='bart', mantel=-1, dreh=-.5), 1.72, 2.02, .40, .03, -.45),
         st(H(309, -1, kopf='kahl', mantel=1, dreh=-.4, **traegt), 2.50, 1.96, .34, .04, -.50),
         st(H(324, 1, kopf='schleier', mantel=-1, dreh=-.3), 3.22, 1.72, .32, .04, -.40),
         si(Sitzfigur(306, haar='', frau=False, dreh=-.35, neig=.35, armr=(V3(.20, .54, -.10), V3(.16, .40, -.28)), arml=(V3(-.18, .56, -.14), V3(-.06, .46, -.32))), 3.74, 1.42, .26, -.14, -.70),
         (Liegend_(307, -1, 'lang'), (5.50, .10, -.12), .10, 1.52),
         # rechts vom Betrachter (-x): Minerva, die Künste, ein Träger mit bloßem Oberkörper
         st(H(311, -1, kopf='helm', mantel=-1, dreh=.35, armr=(V3(.19, .63, -.06), V3(.10, .62, -.18)), arml=(V3(-.19, .60, .0), V3(-.17, .47, -.10))), -1.34, 2.34, .42, -.18, .40),
         st(H(312, 1, kopf='locken', mantel=1, dreh=.30, **traegt), -1.74, 2.20, .44, .0, .30),
         st(H(318, 1, kopf='schleier', mantel=1, dreh=.4, **traegt), -1.98, 2.12, .44, -.06, .45),
         st(H(313, -1, kopf='bart', mantel=1, dreh=.45), -2.36, 2.10, .44, .04, .50),
         si(Sitzfigur(319, nackt=True, haar='locken', frau=False, dreh=.5, neig=.45, armr=(V3(.20, .60, -.10), V3(.14, .66, -.28)), arml=(V3(-.18, .58, -.12), V3(-.02, .62, -.30)), knie=(.14, .0)), -2.20, 1.48, .32, -.28, .85),
         st(Akt(314, 1, armr=(V3(.20, .64, .06), V3(.17, .58, .18)), arml=(V3(-.20, .64, .04), V3(-.10, .60, .18)), neig=.30, dreh=-.4, tuch=1), -2.78, 1.94, .34, -.20, 2.55),
         st(H(316, -1, kopf='schleier', mantel=-1, dreh=.3), -3.16, 1.74, .36, .03, .35),
         si(Bekleidet(320, um=-1, haar='lang', dreh=.4, neig=.25, **nimmt), -3.58, 1.56, .30, -.14, .55),
         (Liegend_(317, 1, 'bart'), (-5.44, .08, -.14), -.10, 1.44)]
    return Relief((-7.60, -.02, -.82), (7.60, 3.66, .03), T, _giebelgrund, .78, 42000, 200)


def Liegend_(seed, s, haar):
    from figuren_alt import Liegend
    return Liegend(seed, s, haar, haar == 'bart', '')


# ---------------------------------------------------------------- Figuren auf der Attika des Portikus (1 hoch)
def _schild(p, c, a, b, roll, dreh, kopf=False):
    q = rot_y(rot_z(p - V3(*c), roll), dreh)
    e = np.hypot(q[:, 0] / a, q[:, 1] / b)
    s = np.maximum((e - 1) * a, np.abs(q[:, 2] + .035 - .05 * e * e) - .016 - .010 * (np.abs(e - .92) < .07))
    return smin(s, kopf_(q, V3(0, .02, -.040), 0, 0, 0, 'locken', 3.0, .95), .01) if kopf else s - .008 * np.cos(q[:, 0] * 40) * np.cos(q[:, 1] * 34) * (e < .8)


class Streck:
    """macht aus einer Sitzenden eine an den Fels Gelehnte: der Teil unter der Hüfte wird um k gestreckt, die Knie rücken zurück; insgesamt wieder 1 hoch"""

    def __init__(self, f, k=1.5, h=.43, tief=.72):
        self.f, self.k, self.h, self.t, self.g = f, k, h, tief, 1 + (k - 1) * h
        lo, hi = f.lo.copy(), f.hi.copy()
        lo[1], hi[1] = lo[1] * k, hi[1] + (k - 1) * h
        self.lo, self.hi = lo / self.g, hi / self.g

    def __call__(self, p):
        q = p * self.g
        y = np.where(q[:, 1] < self.h * self.k, q[:, 1] / self.k, q[:, 1] - (self.k - 1) * self.h)
        u = np.clip((self.h * self.k - q[:, 1]) / .25, 0, 1)
        return self.f(np.stack([q[:, 0], y, q[:, 2] / (1 - u * (1 - self.t))], 1)) * .8 / self.g


def _saxoniazier(p):
    """Beiwerk der linken Attikafigur: Mauerkrone mit Federbusch, Turm im linken Arm, Stab in der Rechten, ovaler Schild zu Füßen, schwerer Mantel"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x + .215 + .06 * y, z + .02)
    k = np.interp(y, [.10, .40, .64, .84, .855, .875, .94, .945], [.082, .070, .060, .056, .074, .080, .080, .074]) - .005 * (np.abs(np.cos(y * 48)) > .96)
    d = np.maximum(r - k - .012 * np.sign(np.cos(np.arctan2(x + .27, z + .02) * 5)) * (y > .905), np.maximum(.08 - y, y - .945)) * .7
    h = p - V3(.0, .965, .004)                                                     # Mauerkrone
    r, a = np.hypot(h[:, 0], h[:, 2]), np.arctan2(h[:, 0], -h[:, 2])
    d = np.minimum(d, np.maximum(np.abs(r - .046 - .22 * np.clip(h[:, 1], 0, 1)) - .010, np.maximum(-h[:, 1], h[:, 1] - .030 - .014 * np.sign(np.cos(a * 7)))) * .8)
    d = smin(d, _kette(p, [(.0, .985, .01), (-.012, 1.035, .01), (-.040, 1.070, -.02)], [.032, .038, .022], .03) - .006 * np.cos(y * 150 + x * 90), .012)
    d = np.minimum(d, _kette(p, [(.36, .575, -.09), (.29, .515, -.13), (.20, .470, -.15)], [.026, .013, .013]))      # Stab
    d = np.minimum(d, _schild(p, (-.27, .20, -.10), .120, .205, -.30, -.25))
    f = grat(x * 60 + 14 * y) * .012                                               # Mantel über dem rechten Arm, fällt hinter der Hüfte bis auf den Fels
    d = smin(d, _kette(p, [(.16, .72, .06), (.21, .56, .06), (.23, .34, .06), (.26, .10, .04)], [.070, .085, .085, .110], .06) - f, .03)
    return smin(d, _kette(p, [(-.10, .70, .07), (-.12, .45, .08), (-.12, .12, .08)], [.080, .100, .120], .06) - f, .03)


def _minervazier(p):
    """Beiwerk der stehenden Minerva: Federbusch auf dem Helm, aufgerichteter Ovalschild unter der linken Hand, wehender Mantel, Rüstung und Fels rechts von ihr"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = _kette(p, [(-.01, .990, -.070), (-.01, 1.040, -.035), (-.01, 1.045, .025), (-.01, .970, .080), (-.01, .880, .090)], [.018, .034, .040, .032, .020], .03) - .006 * np.cos(z * 120 + y * 60)
    d = np.minimum(d, _schild(p, (-.270, .270, -.07), .100, .270, -.10, -.50, True))
    f = grat(x * 55 - 40 * y) * .013
    d = smin(d, _kette(p, [(-.03, .60, -.105), (.10, .575, -.075), (.19, .55, -.01), (.25, .50, .0), (.27, .47, -.02)], [.040, .058, .066, .048, .020], .05) - f, .02)      # Bausch über der rechten Hüfte
    d = smin(d, _kette(p, [(-.12, .74, .05), (-.20, .66, .04), (-.24, .52, .05), (-.22, .32, .06)], [.055, .068, .056, .050], .05) - f, .02)
    d = smin(d, _kette(p, [(.06, .70, .07), (.13, .45, .08), (.15, .12, .08)], [.070, .110, .130], .06) - f, .03)
    t = _kette(p, [(.20, .34, -.02), (.25, .22, -.06), (.29, .08, -.10)], [.050, .080, .095], .05)                  # Rüstungsstück und Trophäe am Fels
    return smin(d, t - .014 * np.sin(x * 48) * np.sin(y * 41 + 1) * np.sin(z * 39), .03)


def _attikafiguren():
    fels = lambda a, b: R_((-.42, -.01, -.30), (.42, .30, .30), lambda p: np.maximum(smin(ell(p, V3(a, .02, .02), V3(.33, .15, .26)), ell(p, V3(b, .05, -.04), V3(.13, .17, .15)), .05) - .016 * np.sin(p[:, 0] * 33) * np.sin(p[:, 1] * 29 + 1) * np.sin(p[:, 2] * 31), -p[:, 1]))
    sax = Streck(Bekleidet(321, um=1, haar='lang', armr=(V3(.27, .57, -.02), V3(.42, .47, -.10)), arml=(V3(-.20, .62, -.08), V3(-.22, .70, -.10)), dreh=.05, neig=.15, knie=(.04, -.03)), 1.45)
    mi = Heiliger(322, -1, kopf='helm', mantel=-1, armr=(V3(.22, .66, .0), V3(.29, .82, -.05)), arml=(V3(-.21, .63, -.01), V3(-.255, .53, -.07)), dreh=.08)
    from figuren_alt import Gruppe
    a = Gruppe([(sax, (0, .02, 0), .08, 1.0), (R_((-.46, .0, -.32), (.46, 1.13, .26), _saxoniazier), (0, .02, 0), 0, 1.0), (fels(0, .22), (0, 0, 0), 0, 1)], platte=(.40, .04, .30))
    b = Gruppe([(mi, (0, .04, 0), -.06, 1.0), (R_((-.48, .0, -.32), (.46, 1.13, .26), _minervazier), (0, .02, 0), 0, 1.0), (fels(0, .27), (0, 0, 0), 0, 1)], platte=(.40, .04, .30))
    a.tris = b.tris = 8000
    return a, b


_ROCK = Rock(1)
SAX, MIN = _attikafiguren()
FIG = {
    'jp_h1': Herme(0, (1, 1), 0, .15, .32, .08, 1, 0, 1), 'jp_h2': Herme(1, (1, 1), 0, -.05, .28, -.05, 1, 2, 2), 'jp_h3': Herme(2, (1, 1), 1, .05, .24, .0, 1, 1, 3),
    'jp_h4': Herme(3, (1, 0), 2, -.20, .26, -.06, 1, 3, 4), 'jp_h5': Herme(4, (0, 1), 0, .25, .22, .10, 1, 1, 5), 'jp_h6': Herme(5, (1, 1), 1, -.18, .30, .05, 1, 0, 6),
    'jp_baldachin': R_((-1.36, .52, -.56), (1.36, 2.09, .03), _pagode), 'jp_ranke': R_((-1.12, -.02, -.22), (1.12, .92, .03), _dachranke),
    'jp_muschel': R_((-1.24, -.08, -.30), (1.24, 1.16, .03), _delphine), 'jp_kopf': R_((-.44, -.06, -.50), (.44, 1.00, .17), _konsolkopf), 'jp_blatt': R_((-.72, .10, -.44), (.72, 1.12, .03), _tropfmuschel),
    'jp_hoftrophaee': R_((-.48, .0, -.30), (.48, 3.16, .03), _hoftrophaee), 'jp_tafel': R_((-.52, .0, -.22), (.52, 1.06, .03), _tafel), 'jp_tafel_b': R_((-.52, .0, -.22), (.52, 1.12, .03), _tafel_b), 'jp_behang': R_((-.34, -1.32, -.18), (.34, .10, .03), _behang),
    'jp_voegel': R_((-1.42, -.66, -.30), (1.42, 1.08, .03), _voegel), 'jp_drache': R_((-.56, -.01, -.52), (.56, .98, .32), _drache),
    'jp_tuermaske': R_((-.86, -.02, -.68), (.86, 1.58, .03), _tuermaske), 'jp_medaillon': R_((-1.36, -.26, -.46), (1.36, 2.52, .03), _medaillon),
    'jp_krone': R_((-2.98, -.03, -.90), (2.98, 3.52, .50), _gartenkrone), 'jp_trophaee_l': Rock(1), 'jp_trophaee_r': Rock(-1),
    'jp_feston': R_((-1.42, -.18, -.28), (1.42, 1.44, .03), _feston), 'jp_palaiskartusche': R_((-1.92, -.50, -.42), (1.92, 2.50, .03), _palaiskartusche),
    'jp_seitenwappen': R_((-1.74, -.96, -.26), (1.74, 1.98, .03), _seitenwappen), 'jp_giebel': _giebel(), 'jp_saxonia': SAX, 'jp_minerva': MIN,
}
for _n, _t in (('jp_krone', 10000), ('jp_medaillon', 8500), ('jp_palaiskartusche', 9000), ('jp_seitenwappen', 6500), ('jp_baldachin', 3400), ('jp_muschel', 3200), ('jp_ranke', 1900), ('jp_feston', 4200), ('jp_tafel', 1800), ('jp_tafel_b', 1800), ('jp_behang', 1100), ('jp_voegel', 6500), ('jp_tuermaske', 5000), ('jp_hoftrophaee', 3000)):
    FIG[_n].tris = _t
