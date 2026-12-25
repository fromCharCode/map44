"""Bauplastik des Cholerabrunnens: vier Heilige, Schalenträger, Echsen, Wasserspeier, gotische Zierformen.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links. Heilige in Einheitshöhe 1, alles andere in
Metern, abgegriffen aus den Fotos.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, grat, kasten, rot_x, rot_y, rot_z
from figuren_fein import kopf, hand, falte, straehne
from figuren_nm import R_, linie, spirale, blattwerk
from figuren_co import blatt
from figuren_ku import _teil
from figuren_wa import _loewenhaupt, _kette

PI = math.pi
_g = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def T_(lo, hi, f, tris):
    """Teil mit eigener Dreieckszahl: kleine, oft wiederholte Zierformen brauchen weniger als die Staffel nach Größe"""
    t = R_(lo, hi, f)
    t.tris = tris
    return t


# ---------------------------------------------------------------- Heilige
def _kreuz(p, c, r, l, quer, b=.0085):
    """lateinisches Kreuz am Punkt c, Achse r (nach oben), Länge l"""
    r = V3(*r) / np.linalg.norm(r)
    q = np.cross(r, V3(0, 0, 1))
    q = q / np.linalg.norm(q)
    n = np.cross(q, r)
    L = np.stack([(p - V3(*c)) @ q, (p - V3(*c)) @ r, (p - V3(*c)) @ n], 1)
    d = kasten(L, V3(0, l * .5 - .03, 0), (b, l * .5, .006), .001)
    return np.minimum(d, kasten(L, V3(0, l * .70 - .03, 0), (quer, b, .006), .001))


def _rock(p, ph, y0, y1, a0, a1, tief=1.0, s=1, vorn=0.0):
    """Gewand von der Hüfte y1 (Halbmesser a1) bis zum Saum y0 (a0) in Röhrenfalten"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    t = np.clip((y1 - y) / (y1 - y0), 0, 1)
    rx, rz = a1[0] + (a0[0] - a1[0]) * t, a1[1] + (a0[1] - a1[1]) * t
    zz = z - vorn * np.sin(t * PI) * -1
    w = np.arctan2(x / rx, -zz / rz)
    f = falte(w * 11 + 1.6 * np.sin(y * 13 + ph[0]) + s * 5 * t + ph[1]) * .60 + falte(w * 19 - 1.2 * np.sin(y * 21 + ph[2]) + ph[3]) * .40
    d = (np.hypot(x / rx, zz / rz) - 1) * np.minimum(rx, rz) - f * .0105 * tief * (.25 + .75 * t)
    return np.maximum(d * .8, np.maximum(y0 + .008 * np.sin(w * 9 + ph[4]) - y, y - y1))


class Heiliger_:
    """stehende Gewandfigur, der Umriss kommt aus der Beigabenfunktion"""

    def __init__(self, seed, art, neig=.0, dreh=.0, rechts=None, links=None, gewand=None):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        self.art, self.neig, self.dreh, self.gewand = art, neig, dreh, gewand
        self.arm = {1: rechts, -1: links}
        self.lo, self.hi = V3(-.30, -.01, -.27), V3(.30, 1.08, .20)
        self.tris = 6000

    def __call__(self, p):
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = ell(p, V3(0, .555, .004), V3(.094, .080, .076))
        d = smin(d, ell(p, V3(0, .640, .0), V3(.080, .090, .062)), .04)
        d = smin(d, ell(p, V3(0, .735, -.002), V3(.096, .095, .070)), .04)
        d = smin(d, kapsel(m, V3(.02, .820, .008), V3(.096, .795, .008), .034, .036), .035)
        d = smin(d, kapsel(p, V3(0, .80, .004), V3(0, .880, -.006), .032, .029), .016)
        g, ueber = self.gewand(p, ph, self)
        d = smin(d, g, .012)
        for sx in (1, -1):
            el, ha, ri, ru, gr, weit = self.arm[sx]
            sh = V3(sx * .103, .788, .008)
            q = np.clip((p - sh) @ (el - sh) / ((el - sh) @ (el - sh)), 0, 1)
            d = smin(d, kapsel(p, sh, el, .040 + weit * .3, .034 + weit * .6) - falte(q * 14 + 4 * np.sin(x * 40 + z * 45) + ph[5]) * .0038 * _g(.2, .9, q), .016)
            un = ha + (el - ha) * .14
            q = np.clip((p - el) @ (un - el) / ((un - el) @ (un - el)), 0, 1)
            d = smin(d, kapsel(p, el, un, .033 + weit * .6, .023 + weit) - falte(q * 15 + 3 * np.sin(y * 60 + x * 30) + ph[6]) * .0030 * _g(.95, .1, q), .008)
            d = np.minimum(d, hand(p, ha, ri, ru, sx, gr))
        hk = V3(0, .925, -.014 - .03 * self.neig)
        h = rot_x(rot_y(p - hk, self.dreh), self.neig)
        d = smin(d, kopf(h, self.art, ph[0]), .006)
        d = np.minimum(d, ueber(p, h))
        return np.maximum(d, -y)


def _fuesse(p, d, y=.030, schuh=False, dx=.050):
    for sx in (-1, 1):
        a = V3(sx * dx, y + .016, -.010 - .018 * (sx > 0))
        b = smin(ell(p, a + V3(sx * .010, -.020, -.040), V3(.024, .019, .052)), kapsel(p, a, a + V3(0, .14, .02), .021, .030), .014)
        if not schuh:
            for i in range(4):
                b = smin(b, ell(p, a + V3(sx * (.010 - .017 + .0115 * i), -.027, -.088 + .004 * abs(i - 1)), V3(.0065, .0085, .013)), .003)
        d = np.minimum(d, b)
    return d


def _elisabeth(p, ph, f):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # Untergewand, darüber die gerafft gehaltene Schürze mit Schüsselfalten
    g = _rock(p, ph, .012, .600, (.158, .120), (.088, .070), 1.0, 1)
    m = np.stack([np.abs(x), y, z], 1)
    for sx in (-1, 1):
        g = smin(g, ell(p, V3(sx * .040, .735, -.050), V3(.038, .040, .028)), .030)
    g = smin(g, np.maximum(np.abs(np.hypot(x / .092, z / .073) - 1) * .075 - .006, np.abs(y - .600) - .010), .005)            # Gürtel
    kr = np.maximum(np.abs(np.hypot(x / .080, (z + .004) / .062) - 1) * .06 - .008, np.abs(y - .800 + .5 * np.abs(z + .02)) - .010)
    g = smin(g, kr - .003 * np.sin(np.arctan2(x, -z) * 22), .006)
    u = x + .01
    g = g - falte(x * 120 - 60 * np.abs(x) * (y - .6) * 6 + ph[8]) * .0028 * _g(.60, .63, y) * _g(.80, .72, y)
    unten = .235 + .55 * np.maximum(0, u) + 1.7 * np.maximum(0, -u - .02)
    bo = falte(120 * (y - 3.4 * u * u - .25 * u) + 1.5 * np.sin(u * 25 + ph[7]))
    rx, rz = .135 + .02 * _g(.5, .3, y), .098 + .035 * _g(.55, .40, y)
    s = np.abs(np.hypot(u / rx, (z - .004) / rz) - 1) * .10 - .010 - bo * .0060
    s = np.maximum(np.maximum(s, z - .02), np.maximum(unten - y, y - .545 + .5 * np.abs(u) * (np.abs(u) < .10)))
    g = smin(g, s * .8, .010)
    zi = kapsel(p, V3(.150, .53, -.055), V3(.135, .26, -.045), .020, .034) - falte(x * 190 + 20 * y + ph[2]) * .007
    g = smin(g, zi, .016)
    zi = kapsel(p, V3(-.120, .52, -.080), V3(-.115, .20, -.070), .018, .032) - falte(x * 190 + 24 * y + ph[3]) * .007
    g = smin(g, zi, .016)

    def ueber(p, h):
        # Krone, langes Haar, Korb mit Rosen und Brot am linken Arm
        a = np.arctan2(h[:, 0], -h[:, 2] + .012)
        lo = straehne(13 * a + 5 * np.sin(h[:, 1] * 50)) * .0032
        d = np.maximum(ell(h, V3(0, -.006, .018), V3(.060, .078, .058)) - lo, -(h[:, 2] + .012))
        hm = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        d = smin(d, kapsel(hm, V3(.046, -.01, .012), V3(.058, -.105, .004), .017, .013) - lo, .01)
        d = smin(d, kapsel(h, V3(0, -.03, .045), V3(0, -.16, .062), .045, .035) - lo * 1.4, .015)
        R = np.hypot(h[:, 0] / .95, h[:, 2] - .010)
        ak = np.arctan2(h[:, 0], -(h[:, 2] - .010))
        kr = np.maximum(np.abs(R - .0585) - .0045, np.maximum(.040 - h[:, 1], h[:, 1] - .058 - .026 * np.abs(np.cos(ak * 4)) ** 3))
        d = np.minimum(d, np.maximum(kr, np.abs(h[:, 1] - .06) - .03) * .8)
        c = V3(-.192, .470, -.060)
        q = p - c
        w = np.arctan2(q[:, 0], q[:, 2])
        k = np.maximum(ell(q, V3(0, .02, 0), V3(.066, .062, .058)), q[:, 1] - .020) - .0022 * np.sin(w * 26) * np.sin(q[:, 1] * 420)
        k = smin(k, np.maximum(np.abs(np.hypot(q[:, 0] / .068, q[:, 2] / .060) - 1) * .06 - .006, np.abs(q[:, 1] - .020) - .006), .003)
        k = np.minimum(k, np.maximum(np.abs(np.hypot(q[:, 0] / .062, (q[:, 1] - .02) / .100) - 1) * .06 - .0045, np.maximum(np.abs(q[:, 2]) - .0045, -q[:, 1])))
        for i in range(7):
            b = V3(.036 * math.cos(i * 1.05), .026 + .012 * (i % 2), .032 * math.sin(i * 1.05)) * (0.2 if i == 6 else 1)
            k = np.minimum(k, np.linalg.norm(q - b, axis=1) - .019 + .003 * np.sin(np.arctan2(q[:, 0] - b[0], q[:, 1] - b[1]) * 5))
        return np.minimum(d, k)
    return np.maximum(g, -y), ueber


def _wittekind(p, ph, f):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # knielanger Rock mit Borte, darunter Stiefel; bestickter Mantel mit Schließe
    g = _rock(p, ph, .135, .620, (.138, .108), (.090, .072), .85, -1)
    b = np.abs(np.hypot(x / .139, z / .109) - 1) * .115
    w = np.arctan2(x, -z)
    g = smin(g, np.maximum(b - .010 - .0025 * np.sign(np.sin(w * 26)) * (np.abs(y - .170) < .012), np.abs(y - .170) - .022), .004)
    g = np.minimum(g, np.maximum(np.abs(np.hypot(x / .094, z / .076) - 1) * .08 - .006, np.abs(y - .600) - .010))
    g = _fuesse(p, g, .018, True, .052)
    # Mantel: Schulterkragen vorn offen, hinten bis zum Boden
    t = np.clip((.82 - y) / .80, 0, 1)
    rx, rz = .122 + .050 * t, .090 + .026 * t
    f_ = falte(w * 13 + 2 * np.sin(y * 11 + ph[4]) + ph[5])
    muster = .0022 * np.sin(x * 150) * np.sin(y * 130 + 2 * np.sin(x * 60)) * (y > .5)
    e = np.hypot(x / rx, (z - .012) / rz) - 1
    ma = np.where(z > .012, e, np.abs(e)) * .11 - .010 - f_ * .008 * _g(.75, .4, y) - muster
    vorn = .018 + .62 * np.maximum(0, .80 - y)                                 # Öffnung vorn wird nach unten breiter
    ma = np.maximum(ma, np.maximum(np.where(z < .02, vorn - np.abs(x), -9.0), np.maximum(y - .848 + 3.4 * x * x, .020 - y)))
    g = smin(g, ma * .8, .006)
    g = smin(g, np.maximum(np.abs(np.hypot(x / .078, (z - .004) / .062) - 1) * .06 - .010, np.abs(y - .838 + .4 * (z < 0) * np.abs(z)) - .012), .006)
    g = np.minimum(g, ell(p, V3(0, .790, -.092), V3(.016, .016, .010)))

    def ueber(p, h):
        # kronenartige Haube mit Bügeln, halblanges Haar, Schild an der linken Seite, Kreuz in der Rechten
        a = np.arctan2(h[:, 0], -h[:, 2] + .012)
        lo = straehne(15 * a + 4 * np.sin(h[:, 1] * 50)) * .0030
        d = np.maximum(ell(h, V3(0, -.012, .012), V3(.062, .066, .064)) - lo, -(h[:, 2] + .018))
        k = np.maximum(ell(h, V3(0, .040, .006), V3(.060, .064, .066)), .036 - h[:, 1])
        k = smin(k, np.maximum(np.abs(ell(h, V3(0, .040, .006), V3(.063, .067, .069))) - .003, np.minimum(np.abs(h[:, 0]) - .010, np.abs(h[:, 1] - .044) - .010)), .003)
        d = np.minimum(d, np.maximum(k, .032 - h[:, 1]))
        d = np.minimum(d, _kreuz(p, f.arm[1][1] + V3(.004, -.05, -.030), (.05, 1, .05), .215, .042))
        q = rot_y(p - V3(-.195, .235, -.020), -.95)
        s = np.maximum(np.hypot(q[:, 0] / .100, q[:, 1] / .235) - 1, -9) * .09
        s = np.maximum(s, np.abs(q[:, 2] - 2.2 * q[:, 0] ** 2) - .010)
        s = smin(s, np.maximum(np.abs(np.hypot(q[:, 0] / .096, q[:, 1] / .230) - 1) * .09 - .007, np.abs(q[:, 2] - 2.2 * q[:, 0] ** 2) - .016), .004)
        return np.minimum(d, s)
    return np.maximum(g, -y), ueber


def _winfried(p, ph, f):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # Mönchskutte mit Strick, Schultermantel, der nach hinten fällt
    g = _rock(p, ph, .014, .625, (.140, .115), (.088, .070), 1.05, 1)
    g = np.minimum(g, np.maximum(np.abs(np.hypot(x / .092, z / .074) - 1) * .08 - .007 - .002 * np.sin(np.arctan2(x, -z) * 40 + y * 300), np.abs(y - .612) - .008))
    g = np.minimum(g, kapsel(p, V3(.018, .61, -.078), V3(.024, .40, -.098), .0065, .0075))
    g = _fuesse(p, g, .010, False, .046)
    w = np.arctan2(x, -z)
    t = np.clip((.84 - y) / .82, 0, 1)
    rx, rz = .116 + .062 * t, .084 + .034 * t
    f_ = falte(w * 15 + 2 * np.sin(y * 9 + ph[4]) + ph[5]) * .6 + falte(w * 8 + 9 * y) * .4
    e = np.hypot(x / rx, (z - .016) / rz) - 1
    ma = np.where(z > .016, e, np.abs(e)) * .11 - .009 - f_ * .009 * _g(.80, .5, y)
    vorn = .010 + .95 * np.maximum(0, .815 - y)
    ma = np.maximum(ma, np.maximum(np.where(z < .03, vorn - np.abs(x), -9.0), np.maximum(y - .855 + 3.4 * x * x, .030 - y)))
    g = smin(g, ma * .8, .006)
    ka = np.maximum(np.abs(np.hypot(x / .074, (z - .010) / .066) - 1) * .06 - .016 - falte(w * 7) * .003, np.abs(y - .838 + .5 * (z < 0) * np.abs(z)) - .018)
    g = smin(g, ka, .010)
    g = np.minimum(g, ell(p, V3(0, .800, -.088), V3(.013, .013, .009)))

    def ueber(p, h):
        # Halbglatze mit Haarkranz und Bart (Kopf), Axt am Eichenstumpf, Kreuz in der erhobenen Linken
        d = np.maximum(ell(h, V3(0, .002, .016), V3(.056, .040, .056)) - straehne(h[:, 0] * 260 + h[:, 2] * 220) * .002, -(h[:, 2] + .008))
        d = np.minimum(d, _kreuz(p, f.arm[-1][1] + V3(-.004, .0, -.028), (.10, 1, -.05), .165, .040))
        o, u = f.arm[1][1] + V3(.0, -.01, -.028), V3(.150, .090, -.125)
        d = np.minimum(d, kapsel(p, o + (o - u) * .07, u, .011, .013))
        q = p - V3(.150, .110, -.125)
        kl = np.maximum(np.maximum(np.hypot(q[:, 0] - .020, q[:, 1] * .9) - .085, -(np.hypot(q[:, 0] + .030, q[:, 1] - .105) - .085)), np.abs(q[:, 2]) - .004 - .10 * np.clip(.085 - np.abs(q[:, 0]), 0, .1))
        d = np.minimum(d, np.maximum(kl, -q[:, 0] - .02))
        st = np.hypot(p[:, 0] - .150, p[:, 2] + .105) - .062 - .010 * np.sin(np.arctan2(p[:, 0] - .15, p[:, 2] + .105) * 7) - .25 * np.clip(.06 - p[:, 1], 0, .06)
        d = np.minimum(d, np.maximum(st * .7, p[:, 1] - .052))
        for i in range(5):
            b = np.array([.150 + .055 * math.cos(i * 1.2), .055])
            d = smin(d, blatt(p, b, b + .055 * np.array([math.cos(i * 1.3), .5 + .4 * math.sin(i)]), .018, -.165 + .01 * i, .008, 3), .004)
        return d
    return np.maximum(g, -y), ueber


def _johannes(p, ph, f):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    # zottiges Fell bis zum Schienbein, darüber der schräg gelegte Mantel
    g = _rock(p, ph, .115, .620, (.112, .092), (.088, .070), .55, 1)
    zott = straehne(x * 120 + 4 * np.sin(y * 60 + ph[1])) * np.sin(y * 105 + 3 * np.sin(x * 55)) * .0055
    g = g - zott * _g(.42, .30, y)
    g = _fuesse(p, g, .010, False, .045)
    w = np.arctan2(x, -z)
    t = np.clip((.80 - y) / .80, 0, 1)
    rx, rz = .122 + .035 * t, .092 + .022 * t
    zug = falte(105 * (y - .55 * x - 1.6 * x * x) + 1.6 * np.sin(x * 24 + ph[4])) * .6 + falte(62 * (y - .75 * x) + ph[5]) * .4
    ma = (np.hypot(x / rx, (z - .006) / rz) - 1) * .095 - zug * .0075
    unten = .30 - .60 * x + 1.2 * x * x
    oben = .600 + .10 * x + .9 * np.maximum(0, -x - .01)
    ma = np.maximum(ma, np.maximum(unten - y, y - oben))
    g = smin(g, ma * .75, .008)
    # über der linken Schulter hängende Bahn, hinten und seitlich bis zu den Waden
    g = smin(g, kapsel(p, V3(-.100, .815, .0), V3(-.080, .58, -.055), .040, .050) - falte(x * 170 + 30 * y + ph[6]) * .006, .020)
    for sx, u in ((-1, .19), (1, .30)):
        g = smin(g, kapsel(p, V3(sx * .120, .60, .025), V3(sx * .122, u, .030), .040, .030) - falte(z * 150 + 26 * y + x * 60 + ph[7]) * .009, .020)
    g = smin(g, np.maximum(np.abs(np.hypot(x / .064, (z - .002) / .054) - 1) * .05 - .007, np.abs(y - .822 + .8 * (z < 0) * np.abs(z)) - .010), .008)

    def ueber(p, h):
        a = np.arctan2(h[:, 0], -h[:, 2] + .012)
        lo = straehne(12 * a + 5 * np.sin(h[:, 1] * 55)) * .0036
        hm = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        d = np.maximum(ell(h, V3(0, .008, .014), V3(.060, .066, .062)) - lo, -(h[:, 2] + .020 + .5 * np.clip(.035 - h[:, 1], -.05, .1)))
        d = smin(d, kapsel(hm, V3(.046, -.01, .010), V3(.052, -.088, .006), .017, .014) - lo, .01)
        return np.minimum(d, _kreuz(p, f.arm[1][1] + V3(.020, -.055, -.040), (-.62, 1, 0), .185, .038))
    return np.maximum(g, -y), ueber


HEILIGE = {
    'ch_elisabeth': Heiliger_(11, 'nymphe', .10, .12, (V3(.166, .640, .010), V3(.150, .535, -.070), V3(-.1, -1, -.3), V3(1, 0, -.4), .5, .004),
                              (V3(-.168, .640, .012), V3(-.130, .555, -.090), V3(.6, -.5, -.7), V3(-.3, .6, -1), .45, .004), _elisabeth),
    'ch_wittekind': Heiliger_(12, 'moliere', -.04, .10, (V3(.168, .640, -.010), V3(.180, .620, -.130), V3(-.3, .2, -1), V3(1, .2, -.2), .95, .006),
                              (V3(-.168, .630, .012), V3(-.175, .490, -.080), V3(-.1, -1, -.3), V3(-1, 0, -.3), .6, .006), _wittekind),
    'ch_winfried': Heiliger_(13, 'sophokles', .02, -.08, (V3(.168, .640, .000), V3(.165, .515, -.095), V3(-.1, -.4, -1), V3(.4, 1, -.3), .8, .012),
                             (V3(-.165, .690, -.030), V3(-.155, .790, -.125), V3(.1, .9, -.3), V3(-.4, .2, -1), .95, .014), _winfried),
    'ch_johannes': Heiliger_(14, 'euripides', .0, .22, (V3(.165, .640, .010), V3(.085, .685, -.110), V3(-1, .3, -.2), V3(.0, .3, -1), .9, .010),
                             (V3(-.166, .630, .014), V3(-.165, .490, -.035), V3(.1, -1, -.25), V3(-1, 0, -.4), .25, .010), _johannes),
}


# ---------------------------------------------------------------- Schalenträger
class Traeger:
    """kniender Alter unter der Brunnenschale, eine Hand stützt die Schale, die andere liegt auf dem Knie; 0,82 m hoch"""

    def __init__(self, seed, s, helm):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 8)
        self.s, self.helm = s, helm
        self.lo, self.hi = V3(-.40, -.01, -.40), V3(.40, .90, .30)
        self.tris = 6000

    def __call__(self, p):
        p = p * V3(self.s, 1, 1)
        ph = self.ph
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        # aufgestelltes Bein auf der +x-Seite, das andere kniet
        hu, br = V3(.0, .275, .085), V3(-.005, .520, -.020)
        d = ell(p, hu, V3(.150, .110, .130))
        d = smin(d, kapsel(p, hu + V3(0, .05, 0), br, .130, .135), .06)
        d = smin(d, kapsel(p, br + V3(-.13, .03, .02), br + V3(.13, .02, .02), .085, .085), .06)
        kn, fu = V3(.105, .330, -.215), V3(.085, .060, -.180)
        d = smin(d, kapsel(p, hu + V3(.07, .0, -.03), kn, .090, .066), .04)
        d = smin(d, ell(p, kn + V3(0, .008, -.012), V3(.060, .062, .056)), .02)
        d = smin(d, kapsel(p, kn, fu, .056, .036), .025)
        d = smin(d, ell(p, kn * .6 + fu * .4 + V3(.004, 0, .026), V3(.050, .100, .052)), .02)
        d = smin(d, ell(p, fu + V3(0, -.036, -.052), V3(.042, .026, .085)), .020)
        for i in range(5):
            d = smin(d, ell(p, fu + V3(-.030 + .016 * i, -.045, -.140 + .008 * abs(i - 1)), V3(.0095, .013, .019)), .004)
        k2, f2 = V3(-.135, .075, -.110), V3(-.110, .050, .200)
        d = smin(d, kapsel(p, hu + V3(-.07, -.02, -.02), k2, .092, .070), .04)
        d = smin(d, kapsel(p, k2, f2, .062, .040), .03)
        d = smin(d, ell(p, f2 + V3(0, -.010, .04), V3(.045, .040, .060)), .02)
        # Kittel mit Gürtel, Zipfel zwischen den Knien
        f = falte(np.arctan2(x, -(z - .08)) * 13 + 14 * y + ph[0]) * .6 + falte(x * 90 - 40 * y + ph[1]) * .4
        t = kapsel(p, hu + V3(.05, .02, -.02), kn * .62 + hu * .38 + V3(0, .02, 0), .118, .102) - f * .010
        t = smin(t, kapsel(p, hu + V3(-.05, .0, -.02), k2 * .70 + hu * .30 + V3(0, .02, 0), .120, .104) - f * .010, .05)
        t = smin(t, kapsel(p, V3(-.015, .27, -.09), V3(-.030, .085, -.165), .075, .050) - falte(x * 130 + ph[2]) * .011, .04)
        d = smin(d, t, .010)
        g = np.maximum(np.abs(ell(p, V3(.0, .345, .055), V3(.158, .30, .150))) - .016 - .006 * falte(np.arctan2(x, -z) * 20 + 30 * y), np.abs(y - .355 - .15 * (z - .05)) - .024)
        d = smin(d, g, .008)
        oben = falte(x * 60 + 50 * np.abs(x) * (y - .4) * 4 + ph[3]) * .006 * _g(.36, .46, y) * _g(.56, .46, y)
        d = d - oben
        # Arme: Hand auf dem Knie, Hand an der Schale
        sr, er, hr = V3(.180, .540, .005), V3(.300, .420, -.060), V3(.165, .395, -.200)
        d = smin(d, ell(p, sr, V3(.075, .080, .075)), .035)
        d = smin(d, kapsel(p, sr, er, .064, .050), .025)
        d = smin(d, kapsel(p, er, hr, .050, .031), .016)
        sl, el, hl = V3(-.180, .555, .005), V3(-.300, .625, -.080), V3(-.225, .765, -.130)
        d = smin(d, ell(p, sl, V3(.075, .078, .075)), .035)
        d = smin(d, kapsel(p, sl, el, .064, .052), .025)
        d = smin(d, kapsel(p, el, hl, .052, .032), .016)
        q = p / 1.95
        d = np.minimum(d, hand(q, hr / 1.95, V3(-.7, -.35, -.5), V3(.2, 1, -.4), 1, .35) * 1.95)
        d = np.minimum(d, hand(q, hl / 1.95, V3(.35, .8, -.25), V3(-.3, .3, -1), -1, .35) * 1.95)
        # Kopf unter die Schale geduckt
        sc = 1.95
        h = rot_x(rot_y((p - V3(.0, .610, -.165)) / sc, -.10), .30)
        d = smin(d, kapsel(p, br + V3(0, .06, -.02), V3(.0, .580, -.130), .080, .075), .03)
        k = kopf(h, 'sophokles', ph[4])
        a = np.arctan2(h[:, 0], -h[:, 2])
        lo = straehne(12 * a + 6 * np.sin(h[:, 1] * 50 + ph[5])) * .0045
        hm = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
        n = kapsel(hm, V3(.050, .0, .006), V3(.062, -.066, .004), .022, .020) - lo
        n = smin(n, kapsel(h, V3(0, .0, .045), V3(0, -.05, .05), .040, .036) - lo, .015)
        k = smin(k, n, .005)
        if self.helm == 'spitz':
            r = np.hypot(h[:, 0] / .96, h[:, 2] - .004)
            H = np.maximum(r - .066 * np.sqrt(np.clip((.128 - h[:, 1]) / .100, 0, 1)), .024 - h[:, 1]) * .8
            H = smin(H, np.maximum(np.abs(r - .066) - .006, np.abs(h[:, 1] - .030) - .006), .003)
            H = np.minimum(H, np.maximum(np.maximum(np.abs(h[:, 0]) - .006, r - .072 * np.sqrt(np.clip((.133 - h[:, 1]) / .100, 0, 1))), .024 - h[:, 1]) * .8)
        else:
            r = np.hypot(h[:, 0] / .96, h[:, 2] - .004)
            H = np.maximum(ell(h, V3(0, .030, .004), V3(.064, .064, .070)), .026 - h[:, 1])
            H = smin(H, np.maximum(r - .094, np.abs(h[:, 1] - .030 + .5 * (r - .064)) - .0055), .006)
            H = smin(H, np.maximum(np.abs(r - .067) - .004, np.abs(h[:, 1] - .040) - .007), .003)
        k = np.minimum(k, H)
        k = smin(k, ell(h, V3(0, -.070, -.036), V3(.036, .050, .028)) - straehne(h[:, 0] * 260 + 8 * np.sin(h[:, 1] * 55)) * .0035, .010)
        return np.maximum(smin(d, k * sc, .010), -y)


# ---------------------------------------------------------------- Echsen aus Bronze
def _echse(p, P, R, beine, kopfr, seed=0.0):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = _kette(p, P, R, .012)
    e, v = V3(*P[-1]), V3(*P[-1]) - V3(*P[-2])
    v = v / np.linalg.norm(v)
    d = smin(d, kapsel(p, e, e + v * .050, .026, .014), .012)
    q = np.cross(v, V3(1, 0, 0))
    for sx in (-1, 1):
        d = smin(d, np.linalg.norm(p - (e + v * .012 + V3(sx * .016, 0, 0) + q * .016), axis=1) - .009, .004)
    d = smax(d, -kapsel(p, e + v * .030 - q * .004, e + v * .075 - q * .006, .004, .009), .003)
    for (a, k, f) in beine:
        for sx in (-1, 1):
            s = V3(sx, 1, 1)
            A, K, F = V3(*a) * s, V3(*k) * s, V3(*f) * s
            d = smin(d, kapsel(p, A, K, .015, .011), .010)
            d = smin(d, kapsel(p, K, F, .011, .008), .006)
            for i in (-1, 0, 1):
                r = (F - K) / np.linalg.norm(F - K)
                d = smin(d, kapsel(p, F, F + (r * .8 + V3(i * .55, 0, 0)) * .024, .006, .004), .004)
    return d - .0008 * np.sin(x * 260 + seed) * np.sin(y * 240) * np.sin(z * 250)


_E1 = lambda p: _echse(p, [(-.070, .012, .200), (-.050, .016, .130), (-.010, .030, .070), (.0, .042, .010), (.0, .030, -.040), (.0, -.035, -.070), (.0, -.085, -.095)],
                       [.007, .015, .026, .034, .034, .028, .026],
                       [((.022, .034, .060), (.072, .050, .050), (.082, .010, .010)), ((.022, .022, -.045), (.075, .030, -.040), (.078, -.030, -.055))], .03)
_E2 = lambda p: _echse(p, [(.045, -.130, -.012), (.030, -.085, -.018), (.0, -.035, -.032), (.0, .040, -.038), (.0, .105, -.040), (.0, .145, -.058), (.0, .158, -.095)],
                       [.007, .014, .028, .036, .032, .026, .026],
                       [((.020, -.030, -.034), (.075, -.010, -.040), (.070, -.075, -.014)), ((.022, .095, -.038), (.078, .070, -.050), (.074, .125, -.014))], .03, 1.0)


# ---------------------------------------------------------------- gotische Zierformen
def _krabbe(p):
    """Krabbe am Grat: Stängel wächst waagerecht nach vorn (-z) und rollt sich zur Knolle auf; 0,1 m"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = _kette(p, [(0, -.030, .02), (0, -.010, -.030), (0, .012, -.062)], [.016, .015, .018], .010)
    d = smin(d, ell(p, V3(0, .020, -.078), V3(.030, .026, .026)), .012)
    d = smin(d, ell(m, V3(.026, .006, -.070), V3(.018, .016, .018)), .008)
    return smin(d, ell(p, V3(0, -.002, -.094), V3(.020, .015, .014)), .008)


def _knolle(p, c, r):
    """Blattknolle: Buckel mit eingerollten Lappen"""
    q = p - V3(*c)
    a, b = np.arctan2(q[:, 0], q[:, 2]), np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2]))
    return np.linalg.norm(q, axis=1) - r * (1 + .13 * np.cos(4 * a) * np.cos(b) ** 2 + .05 * np.sin(6 * b))


def _kreuzblume(p):
    """zweireihige Kreuzblume des Helms, 0,95 breit, 1,15 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, z)
    Y = [-.02, .04, .07, .10, .14, .22, .55, .70, .80, .95, 1.02, 1.10, 1.15]
    R = [.115, .150, .165, .150, .085, .075, .090, .080, .060, .055, .090, .085, .03]
    d = np.maximum((r * (1 + .03 * np.cos(np.arctan2(x, z) * 8)) - np.interp(y, Y, R)) * .8, np.maximum(-.02 - y, y - 1.15))
    # Vierfachsymmetrie: Arme auf den Achsen und Diagonalblätter dazwischen
    ax, az = np.maximum(np.abs(x), np.abs(z)), np.minimum(np.abs(x), np.abs(z))
    q = np.stack([ax, y, az], 1)
    for yy, l, k in ((.40, .350, .140), (.80, .195, .108)):
        d = smin(d, _kette(q, [(.05, yy - k * 1.9, 0), (l * .55, yy - k * 1.1, 0), (l * .92, yy, 0)], [k * .62, k * .58, k * .60], .02), .02)
        d = smin(d, _knolle(q, (l, yy + k * .25, 0), k), .015)
        d = smin(d, _knolle(q, (l * .72, yy + k * .55, k * .95), k * .62), .012)
        d = smin(d, _knolle(q, (l * .55, yy + k * .75, 0), k * .70), .012)
        d = smin(d, _knolle(q, (l * .42, yy - k * .1, l * .42), k * .66), .014)
    return d


def _fiale(p):
    """Fiale: Schaft 0,16 breit mit Blendmaßwerk, vier Wimperge, Riese mit Krabben und Kreuzblume; 1,0 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    b, c = np.maximum(np.abs(x), np.abs(z)), np.minimum(np.abs(x), np.abs(z))
    d = np.maximum(b - .066, np.maximum(-y, y - .50))
    # vertieftes Feld mit Spitzbogen je Seite
    sp = np.maximum(np.hypot(c + .050, np.maximum(0, y - .36)) - .090, .05 - y)
    d = np.maximum(d, -np.maximum(sp, .056 - b))
    d = np.minimum(d, np.maximum(b - .078, np.abs(y - .018) - .018))
    # Wimperg: Dreieck vor jeder Seite, darauf Krabben
    gi = np.maximum((c * 1.0 + (y - .57) * .52) * .88, .42 - y)
    d = np.minimum(d, np.maximum(gi, np.maximum(b - .082, .050 - b)))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(gi + .010) - .009, .42 - y), np.maximum(b - .094, .05 - b)))
    d = smin(d, np.linalg.norm(np.stack([b - .080, y - .59, c], 1), axis=1) - .022, .008)
    # Riese
    rx = .060 * np.clip((.93 - y) / .46, 0, 1) + .008
    d = np.minimum(d, np.maximum(b - rx, np.maximum(.47 - y, y - .95)) * .97)
    for i in range(5):
        yy = .60 + .062 * i
        r = .060 * (.93 - yy) / .46 + .008
        d = smin(d, np.linalg.norm(np.stack([b - r - .010, y - yy, c - r - .010], 1), axis=1) - .0165, .006)
    d = smin(d, np.linalg.norm(np.stack([b - .034, (y - .948), c], 1), axis=1) - .021, .010)
    return np.minimum(d, np.maximum(np.hypot(x, z) - .014, np.abs(y - .96) - .045))


def _spitzbogen(x, y, w, h):
    """Abstand zum Spitzbogen (innen negativ): halbe Weite w, Stich h über y = 0, unten offen"""
    R = (w * w + h * h) / (2 * w)
    return np.where(y > 0, np.hypot(np.abs(x) + R - w, np.maximum(y, 0)) - R, np.abs(x) - w)


def _wimperg(p):
    """Blendgiebel mit Krabben und Kreuzblume vor der Wand; Fußbreite 1, Spitze 1,25, Kreuzblume bis 1,55"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    m = np.stack([ax, y, z], 1)
    g = (ax - .50 + y * .40) * .928
    d = np.maximum(np.maximum(g, -y), np.abs(z + .02) - .06)
    d = np.maximum(d, -np.maximum(np.maximum(g + .075, .02 - y), z + .048))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(g + .030) - .030, -y), np.abs(z + .06) - .07))
    # Bogenstück mit Nasen am Fuß, Dreipass darüber
    s = _spitzbogen(x, y + .10, .36, .62)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(s) - .028, np.maximum(g, -y)), np.abs(z + .05) - .05))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(np.hypot(x, y - .74) - .085) - .020, g), np.abs(z + .05) - .045))
    for i in range(4):
        t = .10 + .25 * i
        d = smin(d, _knolle(m, (.50 - .40 * t * 1.25 + .055, t * 1.25 + .03, -.075), .062), .02)
    d = smin(d, kapsel(p, V3(0, 1.18, -.06), V3(0, 1.44, -.06), .045, .040), .02)
    for c in ((.115, 1.40, -.06), (0, 1.52, -.06), (0, 1.40, -.17)):
        d = smin(d, _knolle(m, c, .068), .02)
    return np.maximum(d, z - .04)


def _masswerk(p):
    """Maßwerk des Hauptfensters: zwei Lanzetten mit Nasen, darüber der Vierpass; lichte Weite 0,58, Ursprung in Kämpferhöhe"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    s = _spitzbogen(x, y, .29, .72)
    feld = np.maximum(s - .015, -.06 - y)
    l = _spitzbogen(ax - .148, y, .122, .235)
    v = np.hypot(x, y - .455)
    a = np.arctan2(x, y - .455)
    yq = np.abs(y - .455)
    pass4 = np.minimum(np.hypot(np.minimum(ax, yq), np.maximum(ax, yq) - .070) - .040, np.maximum(ax, yq) - .036)
    d = np.maximum(np.maximum(feld, -np.minimum(np.minimum(l, pass4 - .006), np.maximum(v - .118, np.abs(z) - 9) + 9)), np.abs(z) - .024)
    # Stabwerk: Lanzettbögen, Kreis, Mittelpfosten, Randbogen
    for q, r in ((l, .018), (v - .150, .020), (s + .010, .016)):
        d = smin(d, np.maximum(np.hypot(q, z + .040) - r, -.06 - y), .004)
        d = smin(d, np.maximum(np.hypot(q, z - .040) - r, -.06 - y), .004)
    # Nasen in den Lanzetten
    n = np.linalg.norm(np.stack([np.abs(ax - .148) - .088, y - .075, z * .4], 1), axis=1) - .026
    d = smin(d, np.maximum(n, np.abs(z) - .035), .010)
    d = np.minimum(d, np.maximum(np.hypot(x, z) - .030 - .012 * _g(-.03, .02, y) * (y < .03), np.maximum(-.075 - y, y - .10)))
    return d


def _giebel(p):
    """Hauptgiebel: Spitzbogen mit hängendem Nasenkranz, Vierpässe im Feld, Krabben, Kreuzblume. Fußbreite 1,24, Spitze 2,16 über dem
    Bogenanfang, Ursprung in Kämpferhöhe an der Wandflucht"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    m = np.stack([ax, y, z], 1)
    g = (ax - .62 + (y - .42) * .356) * .942                                        # Giebelschräge
    s = _spitzbogen(x, y, .505, 1.10)
    d = np.maximum(np.maximum(g, -s), np.maximum(.10 - y, np.abs(z + .03) - .07))
    d = np.maximum(d, -np.maximum(np.maximum(g + .085, .085 - s), z + .060))          # vertieftes Feld
    d = np.minimum(d, np.maximum(np.hypot(np.minimum(np.abs(g + .030), np.abs(g + .062)), (z + .105) * .8) - .024, .10 - y))
    for r, t, k in ((.020, .110, .026), (.062, .088, .018)):
        d = np.minimum(d, np.maximum(np.hypot(s - r, z + t) - k, np.maximum(-y, g)))
    # durchbrochener Nasenkranz unter dem Bogen
    R = (.505 ** 2 + 1.10 ** 2) / (2 * .505)
    w = np.arctan2(np.maximum(y, 0), ax + R - .505) * R
    n = np.abs(np.mod(w, .150) - .075)
    kr = np.maximum(np.abs(np.hypot(n, s + .010) - .062) - .014, s)
    kr = np.minimum(kr, np.hypot(n - .075, s + .078) - .024)
    d = smin(d, np.maximum(np.maximum(kr, -y + .02), np.abs(z + .085) - .028), .006)
    # Vierpässe und Fischblase im Giebelfeld
    for cx, cy, r in ((0, 1.62, .062), (.120, 1.36, .072), (.215, 1.14, .050), (0, 1.36, .040)):
        q = np.hypot(ax - cx, y - cy)
        a = np.arctan2(ax - cx, y - cy)
        d = np.minimum(d, np.maximum(np.abs(q - r * (1 + .20 * np.cos(4 * a))) - .013, np.abs(z + .072) - .020))
    # Krabben auf den Schrägen, Kreuzblume
    for i in range(6):
        yy = .62 + .255 * i
        d = smin(d, _knolle(m, (.62 - (yy - .42) * .356 + .050, yy + .02, -.075), .066), .025)
    d = smin(d, _kette(p, [(0, 2.05, -.05), (0, 2.42, -.05)], [.070, .055], .01), .02)
    q = np.stack([ax, y, np.abs(z + .05)], 1)
    for c, r in (((.150, 2.46, 0), .078), ((0, 2.46, .150), .078), ((.105, 2.52, .105), .055), ((0, 2.58, 0), .075), ((.07, 2.38, .07), .055)):
        d = smin(d, _knolle(q, c, r), .02)
    return np.maximum(d, z - .10)


def _schirm(p):
    """Maßwerkbrüstung mit Baldachin über den Heiligen: Breite 0,86, Ursprung in der Mitte der Querstange"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    m = np.stack([ax, y, z], 1)
    d = np.minimum(kasten(p, V3(0, 0, 0), (.43, .024, .038), .004), kasten(p, V3(0, .020, -.01), (.43, .008, .052), .003))
    # unter der Stange je ein genaster Spitzbogen, darüber ein Kamm aus zwei kleinen Bögen mit Knollen
    u = _spitzbogen(ax - .235, y + .235, .165, .185)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(u - .010) - .016, np.maximum(-.42 - y, y)), np.abs(z) - .026))
    d = np.minimum(d, np.maximum(np.hypot(np.abs(ax - .235) - .128, y + .175) - .034, np.abs(z) - .020))
    d = np.minimum(d, np.maximum(np.maximum(np.maximum(-u + .012, np.abs(ax - .235) - .185), np.maximum(-.17 - y, y)), np.abs(z) - .012))
    for c in (.170, .335):
        o = _spitzbogen(ax - c, y - .055, .070, .085)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(o) - .013, np.maximum(-y, y - .19)), np.abs(z) - .022))
        d = np.minimum(d, np.maximum(np.hypot(np.abs(ax - c) - .056, y - .062) - .018, np.abs(z) - .016))
    d = np.minimum(d, kapsel(m, V3(.253, .10, 0), V3(.253, .215, 0), .014, .012))
    d = smin(d, _knolle(m, (.253, .235, 0), .036), .010)
    d = np.minimum(d, kapsel(m, V3(.415, .0, 0), V3(.415, .11, 0), .016, .014))
    # Baldachin: Sechseckkörper mit Wimpergen, oben Zinnenplatte
    q = np.stack([x, y, z + .13], 1)
    a = np.arctan2(q[:, 0], -q[:, 2])
    k = (a + PI / 6) % (PI / 3) - PI / 6
    R = np.hypot(q[:, 0], q[:, 2])
    n, t = R * np.cos(k), R * np.sin(k)
    ho = np.where(q[:, 2] > .10, 9.0, 0.0)
    b = np.maximum(n - .115, np.maximum(.10 - y, y - .46))
    b = np.maximum(b, -np.maximum(R - .085, y - .24))
    o = _spitzbogen(t, y - .075, .046, .070)
    b = np.maximum(b, -np.maximum(o, .06 - n))
    d = np.minimum(d, b)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(t) - .062 + (y - .13) * .42) - .011, np.abs(n - .125) - .018), np.maximum(.13 - y, y - .285)))
    d = np.minimum(d, np.maximum(np.linalg.norm(np.stack([n - .135, y - .305, t], 1), axis=1) - .026, ho))
    d = np.minimum(d, np.maximum(np.linalg.norm(np.stack([n - .110, y - .285, np.abs(t) - .066], 1), axis=1) - .024, ho))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(t) - .066) - .012, np.abs(n - .118) - .012), np.maximum(.09 - y, y - .27)))
    return np.minimum(d, np.maximum(n - .135, np.abs(y - .455) - .018))


def _speier(p):
    """Wasserspeier: Hund mit langem Hals, streckt sich nach -z aus der Wand; 0,42 lang"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = _kette(p, [(0, -.055, .04), (0, -.030, -.10), (0, .010, -.22), (0, .030, -.31)], [.052, .062, .040, .040], .02)
    d = smin(d, kapsel(p, V3(0, .034, -.32), V3(0, .014, -.415), .036, .024), .015)
    d = smax(d, -kapsel(p, V3(0, .006, -.38), V3(0, .000, -.45), .008, .014), .006)
    d = smin(d, kapsel(m, V3(.026, .058, -.300), V3(.046, .078, -.262), .014, .007), .008)
    d = smin(d, kapsel(m, V3(.040, -.05, -.06), V3(.060, -.105, -.10), .030, .018), .015)
    d = smin(d, kapsel(m, V3(.060, -.105, -.10), V3(.050, -.150, -.02), .018, .014), .010)
    return smin(d, kapsel(m, V3(.040, -.03, -.17), V3(.058, -.095, -.20), .020, .014), .012) - .003 * falte(p[:, 2] * 120 + 40 * p[:, 1])


def _laub(p):
    """Laubstab: gewellte Ranke mit Blättern, 0,60 lang und an den Enden anschließend, 0,12 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = np.hypot(y - .030 * np.sin(x * PI / .15), z + .010) - .017
    for i in range(4):
        c = -.225 + .15 * i
        s = 1 if i % 2 == 0 else -1
        d = smin(d, blattwerk(p, (c, s * .004), .090, s * PI / 2 - .5, 5, -.026), .006)
        d = smin(d, np.linalg.norm(p - V3(c + .075, -s * .034, -.030), axis=1) - .022, .008)
    return np.maximum(d, np.abs(x) - .30)


def _wappen(p):
    """Wappen des Stifters: geteilter Schild, zwei Bügelhelme, Helmdecken; 0,64 breit, 0,86 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    m = np.stack([ax, y, z], 1)
    b = .150 * np.sqrt(np.clip((y + .400) / .16, 0, 1))
    s = np.maximum(ax - b, np.maximum(-.400 - y, y + .030))
    d = np.maximum(s, np.abs(z + .02) - .055 + .5 * x * x)
    d = np.minimum(d, np.maximum(np.abs(s + .012) - .010, np.abs(z + .02) - .070 + .5 * x * x))
    for i in range(3):
        d = np.minimum(d, np.maximum(np.maximum(np.abs(y + .285 + .036 * i - .008 * np.sin(x * 60)) - .008, s + .02), np.abs(z + .02) - .066 + .5 * x * x))
    d = np.minimum(d, np.maximum(linie(p, [(-.075, -.13), (.0, -.20), (.085, -.09), (.03, -.08)], .016, .010, -.075), s))
    for sx in (-1, 1):
        q = p - V3(sx * .105, .085, -.045)
        h = smin(ell(q, V3(0, .010, 0), V3(.068, .078, .062)), ell(q, V3(0, -.075, 0), V3(.082, .050, .055)), .015)
        h = np.maximum(h, -np.maximum(np.maximum(np.abs(np.sin(q[:, 0] * 200)) * .004 - .0020, np.abs(q[:, 1] - .005) - .032), q[:, 2] + .035))
        d = np.minimum(d, h)
        d = smin(d, _kette(p, [(sx * .070, .165, -.05), (sx * .140, .165, -.05)], [.017, .017]), .006)
    d = smin(d, linie(m, [(.105, .18), (.135, .27), (.095, .36), (.060, .39)], .032, .014, -.045), .010)
    d = smin(d, np.maximum(np.abs(np.hypot(x, y - .30) - .075) - .022, np.abs(z + .05) - .028), .012)
    d = smin(d, _knolle(p, (0, .40, -.05), .036), .010)
    d = np.minimum(d, np.maximum(np.maximum(np.hypot(x / .27, (y - .02) / .42) - 1, 0 * x - 1) * .25, np.abs(z) - .016))
    for P, r in (([(.17, .14), (.25, .22), (.27, .34), (.21, .39)], .030), ([(.18, .06), (.27, .06), (.29, .15)], .026), ([(.17, -.02), (.26, -.06), (.28, .02)], .026),
                 ([(.17, -.10), (.25, -.18), (.28, -.10)], .026), ([(.16, -.20), (.23, -.31), (.27, -.24)], .024), ([(.12, -.33), (.19, -.40), (.24, -.36)], .020)):
        r *= 1.55
        d = smin(d, linie(m, P, r, r * .6, -.030, .9) - .004 * falte(m[:, 0] * 90 + m[:, 1] * 70), .010)
        d = smin(d, blattwerk(m, P[-1], r * 2.3, 2.2, 5, -.045), .008)
    return np.maximum(d, z - .012)


def _lilie(p):
    """Lilie im Gitterfries, 0,15 hoch, Bandeisen"""
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    d = linie(m, [(.062, .078), (.060, .025), (.038, -.005), (.012, .012), (.008, .070)], .0065, .0055)
    d = np.minimum(d, linie(m, [(.012, .0), (.030, -.030), (.044, -.018), (.036, -.006)], .0065, .008))
    d = np.minimum(d, np.maximum(np.abs(p[:, 0]) * 1.2 + np.abs(p[:, 1] + .045) * .55 - .020, np.abs(p[:, 2]) - .006))
    return np.minimum(d, kasten(p, V3(0, .008, 0), (.018, .008, .010), .002))


def _bluete(p):
    """geschmiedete Blüte auf den Gitterstäben, 0,07 groß"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    a = np.arctan2(x, y)
    r = np.hypot(x, y)
    d = np.maximum(r - .034 * (1 + .16 * np.cos(6 * a)), np.abs(z) - .020 + .25 * r)
    return smin(d, np.linalg.norm(p * V3(1, 1, .9), axis=1) - .020, .005)


FIG = {
    **HEILIGE,
    'ch_traeger_a': Traeger(21, 1, 'spitz'), 'ch_traeger_b': Traeger(22, -1, 'krempe'),
    'ch_echse': T_((-.15, -.17, -.17), (.15, .11, .23), _E1, 700), 'ch_echse_k': T_((-.14, -.16, -.18), (.14, .21, .02), _E2, 600),
    'ch_loewe': T_((-.34, -.36, -.32), (.34, .34, .06), _loewenhaupt, 520),
    'ch_krabbe': T_((-.06, -.06, -.12), (.06, .06, .04), _krabbe, 90), 'ch_kreuzblume': T_((-.56, -.03, -.56), (.56, 1.18, .56), _kreuzblume, 3600),
    'ch_fiale': T_((-.12, -.01, -.12), (.12, 1.03, .12), _fiale, 520), 'ch_wimperg': T_((-.62, -.02, -.28), (.62, 1.62, .05), _wimperg, 480),
    'ch_masswerk': T_((-.33, -.08, -.08), (.33, .76, .08), _masswerk, 2200), 'ch_giebel': T_((-.76, -.02, -.32), (.76, 2.70, .12), _giebel, 5200),
    'ch_schirm': T_((-.45, -.44, -.31), (.45, .50, .06), _schirm, 2800), 'ch_speier': T_((-.12, -.18, -.44), (.12, .11, .10), _speier, 700),
    'ch_laub': T_((-.31, -.09, -.08), (.31, .09, .02), _laub, 380), 'ch_wappen': T_((-.36, -.44, -.14), (.36, .46, .02), _wappen, 4000),
    'ch_lilie': T_((-.08, -.08, -.02), (.08, .09, .02), _lilie, 72), 'ch_bluete': T_((-.045, -.045, -.03), (.045, .045, .03), _bluete, 40),
}
