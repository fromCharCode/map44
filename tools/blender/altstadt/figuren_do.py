"""Bauplastik des Italienischen Dörfchens: Fruchtschalenträger und liegende Rossbändiger der Giebel, Genien der Bogenzwickel,
Köpfe der Schlusssteine, Bronzeknabe auf dem Truthahn, Delphin der Brunnennische.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Maße in Metern,
abgegriffen aus den entzerrten Fotos. Die Giebelfiguren tragen hier Lendentücher.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, grat, kasten, rot_x, rot_y, rot_z
from figuren_alt import kopf_, Akt, Delphin
from figuren_nm import R_
from figuren_co import laub, glatt
from figuren_ku import _teil
from figuren_wa import _kette, _hand, _falten
from figuren_fein import kopf as _feinkopf

PI = math.pi


def _haupt(p, c, neig, dreh, roll, art, ph, gr):
    """fein gezeichneter Kopf um den Punkt c, gr = Vergrößerung gegen eine 1 m hohe Figur"""
    h = rot_y(rot_x(rot_z(p - c, roll), neig), dreh) / gr
    return _feinkopf(h, art, ph) * gr


def _punkte(seed, n):
    return np.random.default_rng(seed).uniform(0, 1, (n, 4))


# ---------------------------------------------------------------- Giebelmitte
_mann = Akt(21, 1, armr=(V3(.225, .885, -.030), V3(.115, 1.045, -.075)), arml=(V3(-.190, .690, -.040), V3(-.165, .800, -.120)), neig=.10, roll=.10, dreh=.10, tuch=0, haar='locken')
_frau = Akt(33, -1, armr=(V3(.190, .690, -.040), V3(.165, .800, -.120)), arml=(V3(-.225, .885, -.030), V3(-.115, 1.045, -.075)), neig=.10, roll=-.10, dreh=-.10, tuch=0, haar='lang')
_obst = _punkte(4, 110)


def _traeger(p):
    """zwei Gestalten heben eine Fruchtschale, zwischen ihnen hängen Tücher und Weinlaub; Platte 1,30 breit, Höhe 2,36"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, .065, -.15), (.640, .065, .160), .008)
    g = 1.78
    for f, cx in ((_mann, .335), (_frau, -.335)):
        q = (p - V3(cx, .125, -.150)) / g
        k = f(q) * g
        if f is _frau:                                                   # schmales Gewand von der Brust bis über die Knie
            th = np.arctan2(q[:, 0], -q[:, 2])
            r = np.hypot(q[:, 0] / (.118 + .02 * np.clip(.62 - q[:, 1], -.2, .3)), q[:, 2] / .098)
            m = np.maximum((r - 1) * .095 - .010 * grat(7 * th + 9 * q[:, 1]), np.maximum(q[:, 1] - .760, .300 - q[:, 1]))
            k = smin(k, m * g * .8, .02)
        d = smin(d, k, .012)
    # Schale mit Fuß und Riefen
    th = np.arctan2(x, -(z + .17))
    r = np.hypot(x, (z + .17) * 1.35)
    s = np.maximum(np.hypot(r / .44, (y - 2.02) / .20) - 1, y - 2.02) * .19 - .006 * grat(th * 9)
    s = np.minimum(s, np.maximum(np.abs(r - .43) - .030, np.abs(y - 2.025) - .022))
    s = smin(s, np.maximum(r - .060 - .05 * np.clip((1.80 - y) / .10, 0, 1) ** 2, np.maximum(1.70 - y, y - 1.86)), .02)
    d = np.minimum(d, s)
    fr = np.maximum(ell(p, V3(0, 2.02, -.14), V3(.50, .285, .150)), 2.0 - y)
    for i, (a, b, c, e) in enumerate(_obst):
        w = (a - .5) * PI * .96
        ho = .06 + .235 * b
        q = V3(math.sin(w) * .48, 2.03 + math.cos(w) * ho, -.14 - .155 * math.sqrt(max(0, 1 - b * b * .9)) * (.75 + .25 * c))
        fr = np.minimum(fr, np.linalg.norm(p - q, axis=1) - (.036 + .030 * e))
    d = smin(d, fr, .008)
    d = smin(d, laub(p, glatt([(.52, 2.02), (.35, 2.24), (0, 2.33), (-.35, 2.24), (-.52, 2.02)], 5), .10, .035, 71, -.10, n=18), .008)
    # herabhängende Tücher und Reben
    for sx in (-1, 1):
        t = np.maximum(np.maximum(np.abs(x - sx * .105) - .070 - .02 * np.clip(1.6 - y, 0, .4), np.maximum(y - 1.66, 1.22 + sx * .03 - y)), np.abs(z + .13) - .055) - .020 * grat(x * 85 + 3 * np.sin(y * 5))
        d = smin(d, t * .8, .012)
    d = smin(d, laub(p, glatt([(-.22, 1.24), (-.08, 1.13), (.07, 1.17), (.22, 1.08)], 4), .085, .035, 72, -.08, n=9), .008)
    return np.maximum(d, p[:, 2] - .015)


# ---------------------------------------------------------------- Rossbändiger
def _ross(p, mann):
    """lagerndes Pferd, darauf eine liegende Gestalt; Platte 2,36 breit. Grundform: Pferdekopf rechts (-x)"""
    if mann:
        p = p * V3(-1, 1, 1)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, .050, -.14), (1.18, .050, .150), .008)
    # Pferd: Kruppe, Leib, Brust, Hals, Haupt
    k = ell(p, V3(.440, .270, -.120), V3(.200, .175, .150))
    k = smin(k, _kette(p, [(.40, .27, -.10), (.0, .30, -.10), (-.45, .37, -.11)], [.165, .185, .230]), .05)
    k = smin(k, ell(p, V3(-.700, .480, -.130), V3(.250, .330, .175)), .08)
    k = smin(k, _kette(p, [(-.66, .62, -.13), (-.62, .85, -.14), (-.66, 1.03, -.145)], [.215, .165, .115]), .06)
    k = smin(k, _kette(p, [(-.655, 1.060, -.150), (-.86, 1.045, -.165), (-1.085, .965, -.165)], [.112, .092, .060]), .04)      # Haupt
    k = smin(k, ell(p, V3(-.800, .975, -.170), V3(.100, .095, .080)), .03)                                                     # Ganasche
    k = smin(k, ell(p, V3(-1.150, .955, -.165), V3(.066, .058, .060)), .02)
    k = smax(k, -kapsel(p, V3(-1.225, .905, -.225), V3(-1.07, .915, -.235), .012), .008)                                       # Maulspalte
    k = smax(k, -ell(p, V3(-1.175, .975, -.225), V3(.018, .013, .020)), .008)
    k = smin(k, ell(p, V3(-.850, 1.080, -.240), V3(.030, .021, .020)), .006)
    k = smin(k, kapsel(p, V3(-.790, 1.120, -.225), V3(-.905, 1.095, -.235), .016, .012), .010)
    k = smin(k, kapsel(p, V3(-.640, 1.130, -.180), V3(-.600, 1.215, -.190), .036, .010), .014)
    mh = _kette(p, [(-.60, 1.13, -.14), (-.50, .98, -.13), (-.46, .80, -.12)], [.060, .072, .060]) - .012 * grat(y * 75 + 40 * x + 2 * np.sin(x * 20))
    k = smin(k, mh, .02)
    # Vorderbein untergeschlagen, zweites aufgestellt; Hinterbein angelegt
    k = smin(k, _kette(p, [(-.76, .30, -.23), (-1.08, .33, -.24), (-1.15, .24, -.24), (-.86, .145, -.24), (-.76, .135, -.24)], [.095, .058, .046, .036, .046]), .025)
    k = smin(k, _kette(p, [(-.70, .25, -.10), (-1.00, .20, -.14), (-1.10, .135, -.15)], [.09, .055, .045]), .03)
    k = smin(k, _kette(p, [(.44, .25, -.22), (.16, .20, -.265), (.30, .135, -.265), (.52, .130, -.260)], [.120, .062, .040, .044]), .03)
    k = smin(k, _kette(p, [(.62, .27, -.08), (.75, .20, -.08), (.88, .135, -.10)], [.050, .046, .020]) - .010 * grat(x * 60 + y * 60), .02)
    d = smin(d, k, .012)
    # Gestalt: Rücken an den Pferdehals gelehnt, Beine zum Zwickel gestreckt
    f = ell(p, V3(.170, .590, -.190), V3(.155, .125, .125))
    f = smin(f, _kette(p, [(.14, .60, -.19), (-.06, .690, -.195), (-.22, .800, -.190)], [.115, .100, .118]), .05)
    f = smin(f, _kette(p, [(-.135, .900, -.170), (-.300, .800, -.215)], [.060, .066]), .04)
    f = smin(f, _kette(p, [(.20, .59, -.17), (.535, .520, -.190), (.86, .325, -.170)], [.105, .072, .042]), .03)
    f = smin(f, _kette(p, [(.18, .56, -.24), (.50, .450, -.265), (.84, .260, -.235)], [.105, .072, .042]), .03)
    for a, b in (((.86, .325, -.17), (1.03, .300, -.18)), ((.84, .260, -.235), (1.01, .225, -.250))):
        f = smin(f, kapsel(p, V3(*a), V3(*b), .040, .024), .015)
    f = smin(f, _kette(p, [(-.23, .86, -.18), (-.30, .965, -.19)], [.056, .048]), .02)
    f = smin(f, _haupt(p, V3(-.330 if not mann else -.310, 1.060, -.205), .05, .55 if not mann else .40, .10, 'nymphe' if not mann else 'goethe', 2.0, 1.85), .012)
    if mann:
        f = smin(f, _kette(p, [(-.33, .800, -.22), (-.500, .600, -.270), (-.330, .400, -.300)], [.064, .050, .034]), .018)
        f = smin(f, _hand(p, (-.310, .360, -.305), (.25, -1, -.1), (1, .2, 0), 1.25, False), .010)
        f = smin(f, _kette(p, [(-.12, .900, -.17), (.06, .760, -.230), (.03, .925, -.270)], [.060, .046, .032]), .018)
        f = smin(f, _hand(p, (.025, .955, -.275), (-.1, .8, -.6), (1, .1, 0), 1.2), .008)
        zuegel = _kette(p, [(-1.12, .93, -.235), (-1.10, .72, -.30), (-.90, .60, -.330), (-.50, .60, -.345), (-.20, .74, -.330), (.02, .955, -.300)], [.013] * 6)
        d = np.minimum(d, zuegel)
    else:
        f = smin(f, _kette(p, [(-.33, .800, -.22), (-.500, .690, -.290), (-.430, .520, -.320)], [.058, .044, .030]), .018)
        f = smin(f, _hand(p, (-.415, .480, -.325), (.2, -1, -.1), (1, .2, 0), 1.15, False), .010)
        f = smin(f, _kette(p, [(-.12, .900, -.17), (.02, .780, -.22), (-.10, .700, -.29)], [.054, .042, .030]), .018)
        br = _kette(p, [(.10, .64, -.19), (-.08, .715, -.200), (-.21, .800, -.200)], [.118, .114, .124]) - .010 * _falten(y + .4 * x, x - .5 * y)
        f = smin(f, br, .02)
    tu = _kette(p, [(.04, .64, -.20), (.22, .575, -.205), (.42, .510, -.225)], [.112, .132, .105]) - .012 * _falten(x * .9 + .5 * y, y)
    f = smin(f, tu, .02)
    f = smin(f, _kette(p, [(.30, .50, -.29), (.33, .36, -.29), (.30, .22, -.285)], [.060, .058, .040]) - .010 * grat(x * 85 + 6 * y), .025)
    d = smin(d, f, .010)
    return np.maximum(d, p[:, 2] - .015)


# ---------------------------------------------------------------- Zwickel und Schlusssteine
def _genius(art):
    """Halbfigur im Bogenzwickel, Nullpunkt = obere äußere Ecke am Pilaster; das Füllhorn läuft waagerecht zum Schlussstein (-x),
    Gewand und Fruchtschnur hängen am Pilaster spitz bis 1,28 m herab"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        kc = V3(-.235, -.165, -.095)
        d = _haupt(p, kc, .10, .30 if art else -.25, .12, 'nymphe' if art else 'euripides', 1.5 + art, 1.75)
        d = smin(d, _kette(p, [(-.215, -.26, -.06), (-.185, -.36, -.06)], [.050, .062]), .02)
        d = smin(d, ell(p, V3(-.170, -.445, -.050), V3(.115, .130, .075)), .03)
        d = smin(d, _kette(p, [(-.080, -.375, -.05), (-.270, -.400, -.06)], [.048, .048]), .03)
        d = smin(d, _kette(p, [(-.285, -.400, -.065), (-.330, -.275, -.105), (-.440, -.200, -.105)], [.044, .034, .024]), .015)      # Arm zum Horn
        d = smin(d, _kette(p, [(-.075, -.375, -.05), (-.050, -.520, -.090), (-.150, -.560, -.115)], [.040, .032, .024]), .015)
        # Füllhorn mit Früchten
        h = _kette(p, [(-.400, -.230, -.075), (-.560, -.165, -.070), (-.730, -.135, -.060), (-.900, -.095, -.040)], [.026, .040, .036, .012]) - .006 * grat((x + y) * 80)
        d = smin(d, h, .010)
        d = smin(d, laub(p, glatt([(-.44, -.20), (-.60, -.115), (-.76, -.095), (-.92, -.070)], 4), .090, .036, 80 + art, -.05, n=11), .008)
        # Gewand läuft in eine Spitze aus, darüber die Fruchtschnur
        l = np.clip((-y - .42) / .84, 0, 1)
        mi = -.150 + .075 * l
        b = .118 * (1 - l) ** .75 + .018
        g = np.maximum(np.maximum(np.abs(x - mi) - b, np.maximum(y + .43, -1.27 - y)), np.abs(z + .02) - .055 * (1 - .4 * l)) - .013 * grat((x - mi) / b * 5.5 + 2 * np.sin(y * 7))
        d = smin(d, g * .75, .02)
        d = smin(d, laub(p, glatt([(-.150, -.62), (-.115, -.82), (-.090, -1.02), (-.070, -1.24)], 4), .075, .032, 84 + art, -.055, n=11), .008)
        for i, (a, b_, c, e) in enumerate(_punkte(9 + art, 12)):
            t = .55 + .60 * i / 12
            d = smin(d, np.linalg.norm(p - V3(-.150 + .075 * (t - .4) + .05 * (a - .5), -t, -.078 - .02 * b_), axis=1) - (.022 + .012 * c), .006)
        return np.maximum(d, z - .015)
    return f


def _genius_r(art):
    f = _genius(art)
    return lambda p: f(p * V3(-1, 1, 1))


def _schlusskopf(haar, ph, dreh):
    """Kopf auf keilförmigem Schlussstein, Nullpunkt = Mitte der Oberkante"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        b = .205 + .13 * np.clip(y, -.5, 0)
        d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(y, -.460 - y)), np.maximum(-.075 - .10 * np.clip(y + .46, 0, .5) - z, z)) * .9
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .225, np.abs(y + .020) - .022), np.maximum(-.150 - z, z)))
        k = _haupt(p, V3(0, -.225, -.160), .10, dreh, .0, haar, ph, 2.35)
        k = smin(k, kapsel(p, V3(0, -.33, -.10), V3(0, -.40, -.07), .075, .085), .03)
        if haar == 'nymphe':
            for sx in (-1, 1):
                k = smin(k, _kette(p, [(sx * .110, -.23, -.12), (sx * .130, -.34, -.10), (sx * .095, -.43, -.09)], [.040, .040, .022]) - .008 * grat(y * 70 + x * 40), .015)
        return smin(d, k, .010)
    return f


# ---------------------------------------------------------------- Bronze: Knabe auf dem Truthahn
_kind = None


def _truthahn(p):
    """Kind mit Lendentuch reitet auf einem Truthahn mit Radschweif; Platte 0,82 x 0,72, Höhe 1,08. Der Vogel blickt nach -z"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, .010, .03), (.410, .010, .360), .004)
    # Leib mit schuppig gelegten Federn
    c = V3(0, .330, -.030)
    q = rot_x(p - c, -.22)
    r = ell(q, V3(0, 0, 0), V3(.285, .245, .330))
    w, h = np.arctan2(q[:, 0], -q[:, 2]), np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2]))
    zl = h * 10 + .42 * np.abs(np.sin(w * 8 + .6 * np.sin(h * 10)))
    r = r - .016 * (1 - (zl - np.floor(zl))) ** 1.5
    k = r
    k = smin(k, kapsel(p, V3(0, .43, -.345), V3(0, .20, -.360), .018, .028) - .004 * grat(x * 200), .012)                          # Brustbart
    k = smin(k, _kette(p, [(0, .47, -.24), (.045, .600, -.285), (.070, .720, -.285)], [.115, .072, .052]) - .006 * np.sin(x * 120) * np.sin(y * 110) * np.sin(z * 120), .05)
    k = smin(k, ell(p, V3(.070, .765, -.300), V3(.046, .046, .062)), .02)
    k = smin(k, _kette(p, [(.070, .765, -.350), (.070, .735, -.395)], [.022, .008]), .008)
    k = smin(k, _kette(p, [(.070, .780, -.350), (.105, .735, -.380), (.105, .665, -.365)], [.012, .013, .010]), .006)               # Stirnzapfen
    for i, (a, b, c_, e) in enumerate(_punkte(12, 16)):                                                                             # Kehllappen
        k = smin(k, np.linalg.norm(p - V3(.035 + .10 * (a - .5), .470 + .13 * b, -.330 - .03 * c_), axis=1) - (.020 + .012 * e), .008)
    for sx in (-1, 1):
        k = smin(k, ell(p, V3(.070 + sx * .040, .775, -.320), V3(.009, .010, .010)), .003)
        # Schwingen schleifen bis zur Platte
        f = rot_z(p - V3(sx * .255, .30, .02), sx * -.20)
        fl = np.maximum(np.maximum(np.abs(f[:, 0]) - .030, np.maximum(f[:, 1] - .10, -.285 - f[:, 1])), np.abs(f[:, 2] - .10 * (f[:, 1] + .1)) - .170 + .14 * np.clip(f[:, 1] + .02, 0, .2)) - .008 * grat(f[:, 2] * 60)
        k = smin(k, fl, .025)
        for a in (-.05, .0, .05):                                                                                                    # Zehen
            k = smin(k, kapsel(p, V3(sx * .10, .040, -.16), V3(sx * .10 + a * 1.2, .028, -.255 + abs(a) * .6), .016, .010), .006)
        k = smin(k, kapsel(p, V3(sx * .10, .14, -.10), V3(sx * .10, .035, -.16), .030, .020), .015)
    # Rad
    a, ra = np.arctan2(x, y - .36), np.hypot(x, y - .36)
    rad = np.maximum(np.maximum(ra - .395 - .010 * np.abs(np.cos(a * 11)), np.abs(z - .255 - .16 * ra * ra) - .016 - .006 * grat(a * 11)), .045 - y)
    k = smin(k, np.maximum(rad, -(y - .20) - 1.4 * np.clip(.36 - np.abs(x), 0, 1)), .02)
    d = np.minimum(d, k)
    # Kind: sitzt rittlings, ein Arm angewinkelt nach vorn
    be = V3(.0, .610, .060)
    k = ell(p, be, V3(.108, .085, .092))
    k = smin(k, _kette(p, [(0, .64, .06), (0, .740, .045), (0, .815, .045)], [.092, .086, .082]), .04)
    k = smin(k, kapsel(p, V3(-.085, .845, .045), V3(.085, .845, .045), .040, .040), .035)
    for sx in (-1, 1):
        kn = V3(sx * .235, .610, -.140)
        fu = V3(sx * .285, .400, -.150)
        k = smin(k, _kette(p, [(sx * .055, .600, .03), kn, fu], [.072, .056, .036]), .025)
        k = smin(k, kapsel(p, fu, fu + V3(sx * .012, -.030, -.085), .034, .024), .012)
    k = smin(k, _kette(p, [(-.105, .845, .045), (-.205, .735, .030), (-.170, .725, -.080)], [.044, .036, .026]), .018)
    k = smin(k, _hand(p, (-.158, .726, -.105), (.2, 0, -1), (0, 1, .1), 1.0), .008)
    k = smin(k, _kette(p, [(.105, .845, .045), (.170, .730, -.01), (.120, .690, -.150)], [.044, .036, .026]), .018)
    k = smin(k, kapsel(p, V3(0, .86, .045), V3(0, .915, .040), .044, .044), .02)
    ko = V3(.004, .985, .030)
    k = smin(k, _haupt(p, ko, -.10, .12, .10, 'schiller', .6, 1.55), .012)
    for sx in (-1, 1):
        k = smin(k, ell(p, ko + V3(sx * .038, -.030, -.046), V3(.034, .034, .030)), .02)
    th = np.arctan2(p[:, 0], -(p[:, 2] - .06))
    lt = np.maximum(np.abs(np.hypot(p[:, 0] / .125, (p[:, 2] - .06) / .110) - 1) * .11 - .012 - .006 * grat(6 * th + 50 * y), np.abs(y - .610) - .045)
    k = smin(k, lt, .015)
    return smin(d, k, .006)


# ---------------------------------------------------------------- Wandbrunnen
_delphin = Delphin()


def _brunnen(p):
    """Delphin mit Muscheln in der Nische; Höhe 1,75, das Vorbild ist auf den Fotos nur als dunkle Masse zu erkennen"""
    g = 1.42
    q = (p - V3(0, .20, -.10)) / V3(1.05, g, 1.05)
    d = _delphin(q)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    f = ell(p, V3(0, .10, -.05), V3(.56, .24, .30)) - .03 * np.sin(x * 14 + 1) * np.sin(y * 17) * np.sin(z * 13 + 2)
    d = smin(d, np.maximum(f, -.02 - y), .04)
    return np.maximum(d, z - .12)


FIG = {
    'do_traeger': R_((-.70, -.02, -.42), (.70, 2.42, .04), _traeger),
    'do_ross_l': R_((-1.30, -.02, -.42), (1.22, 1.28, .04), lambda p: _ross(p, False)),
    'do_ross_r': R_((-1.22, -.02, -.42), (1.30, 1.28, .04), lambda p: _ross(p, True)),
    'do_genius_la': R_((-.98, -1.32, -.24), (.03, .02, .04), _genius(0)),
    'do_genius_lb': R_((-.98, -1.32, -.24), (.03, .02, .04), _genius(1)),
    'do_genius_ra': R_((-.03, -1.32, -.24), (.98, .02, .04), _genius_r(0)),
    'do_genius_rb': R_((-.03, -1.32, -.24), (.98, .02, .04), _genius_r(1)),
    'do_kopf_a': R_((-.26, -.50, -.36), (.26, .02, .04), _schlusskopf('goethe', .4, .10)),
    'do_kopf_b': R_((-.26, -.50, -.36), (.26, .02, .04), _schlusskopf('nymphe', 2.1, -.12)),
    'do_kopf_c': R_((-.26, -.50, -.36), (.26, .02, .04), _schlusskopf('euripides', 4.0, .0)),
    'do_truthahn': R_((-.46, -.02, -.46), (.46, 1.14, .42), _truthahn),
    'do_brunnen': R_((-.80, -.04, -.62), (.80, 1.78, .16), _brunnen),
}
