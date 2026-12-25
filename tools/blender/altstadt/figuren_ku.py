"""Bauplastik des Kurländer Palais: Giebelfeld mit Palme und Rüstungen, drei Trophäen der Fenster, Faunsmaske in der Muschel, Helme der Balkonkonsolen.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Alle Maße in Metern.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, kasten, grat, maske
from figuren_nm import linie, spirale, blattwerk, R_
from figuren_co import bogen, glatt, blatt, traube, laub

PI = math.pi
_spieg = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _teil(d, p, lo, hi, f, k=.01):
    """Bauteil f nur dort auswerten, wo es liegt: hält das Vernetzen großer Reliefs kurz"""
    lo, hi = V3(*lo) - .06, V3(*hi) + .06
    nah = np.all((p > lo) & (p < hi), 1)
    e = np.full(len(p), 9.0)
    if nah.any():
        e[nah] = f(p[nah])
    return smin(d, e, k)


def _platte(p, z, dick, umriss):
    """flache Platte mit gegebenem Umrissabstand"""
    return np.maximum(umriss, np.abs(p[:, 2] - z) - dick)


def _eichenblatt(p, a, e, br, z, dick=.020):
    """Eichenblatt: runde Lappen, Mittelrippe"""
    a, e = np.array(a, float), np.array(e, float)
    l = np.linalg.norm(e - a)
    t = (e - a) / l
    u, v = (p[:, 0] - a[0]) * t[0] + (p[:, 1] - a[1]) * t[1], -(p[:, 0] - a[0]) * t[1] + (p[:, 1] - a[1]) * t[0]
    k = np.clip(u / l, 0, 1)
    rand = br * np.sqrt(np.clip(k * (1.05 - k) * 3.6, 0, 1)) * (.62 + .38 * np.sqrt(np.abs(np.sin(k * PI * 3.5))))
    rippe = .012 * np.exp(-(v / .010) ** 2)
    return np.maximum(np.maximum(np.abs(v) - rand, np.maximum(-u, u - l)) * .6, np.abs(p[:, 2] - z + .14 * l * k * (1 - k) - .35 * np.abs(v)) - dick - rippe)


def _eichenlaub(d, p, zweige, l, br, z):
    for i, (A, w) in enumerate(zweige):
        E = (A[0] + l * math.cos(w), A[1] + l * math.sin(w))
        d = smin(d, _eichenblatt(p, A, E, br, z - .012 * (i % 3)), .006)
    return d


def _pfeile(p, a, e, r, z, n=5):
    """Köcher mit Pfeilen: a Fuß, e Mündung, die Federn stehen über"""
    a, e = np.array(a, float), np.array(e, float)
    t = (e - a) / np.linalg.norm(e - a)
    u = (p[:, 0] - a[0]) * t[0] + (p[:, 1] - a[1]) * t[1]
    v = -(p[:, 0] - a[0]) * t[1] + (p[:, 1] - a[1]) * t[0]
    L = np.linalg.norm(e - a)
    w = p[:, 2] - z
    h = np.hypot(v, w)
    d = np.maximum(h - r * (.80 + .20 * u / L), np.maximum(-u, u - L)) * .9
    for q in (.02, .30, .62, .98):
        d = np.minimum(d, np.maximum(h - r * (.95 + .20 * q), np.abs(u - q * L) - .012))
    d = d - .005 * np.maximum(0, np.cos(v / r * 6)) * np.maximum(0, np.cos(u * 70))
    for i in range(n):
        q = (i - (n - 1) / 2) / n * 1.7 * r
        f = L + .04 + .035 * (i % 2)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(v - q) - .017 - .10 * np.clip(u - f, 0, .10), np.abs(w + .02 * (i % 2)) - .024), np.maximum(L - .02 - u, u - f - .15)) - .003 * np.cos(u * 150))
    return d


def _tuch(p, P, z, seed):
    """herabhängendes Tuch: P = [(y, x links, x rechts)] von oben nach unten, tiefe Röhrenfalten"""
    x, y = p[:, 0], p[:, 1]
    P = np.array(P[::-1], float)
    a, b = np.interp(y, P[:, 0], P[:, 1]), np.interp(y, P[:, 0], P[:, 2])
    u = np.clip((x - a) / np.maximum(b - a, .02), 0, 1)
    rng = np.random.default_rng(seed)
    f = rng.uniform(0, 6)
    fal = .55 * np.abs(np.sin(u * 9 + f + .8 * np.sin(y * 4))) + .45 * np.abs(np.sin(u * 15 + 2 * f + y * 3))
    return np.maximum(np.maximum(np.maximum(a - x, x - b), np.maximum(P[0, 0] + .04 * np.sin(u * 14 + f) - y, y - P[-1, 0])) * .7, np.abs(p[:, 2] - z) - .028 - .055 * fal) * .8


def _helm(q, feder=1.0, offen=True, busch=6):
    """Helm von vorn, Mitte im Nullpunkt, 0,30 breit: Glocke, aufgeklapptes Visier, Kinnreff, Federkranz"""
    d = ell(q, V3(0, .03, .0), V3(.140, .175, .155))
    if offen:
        d = smax(d, -np.maximum(ell(q, V3(0, -.055, -.10), V3(.098, .105, .16)), -.30 - q[:, 2]), .010)
    o = np.hypot(q[:, 0] / .125, (q[:, 1] + .055) / .135)
    d = smin(d, np.maximum(np.maximum(np.abs((o - 1) * .125) - .016, np.abs(q[:, 2] + .115) - .036), q[:, 1] - .03), .008)
    d = smin(d, np.maximum(np.abs(q[:, 1] - .030 + .45 * (q[:, 2] + .15) - .6 * q[:, 0] ** 2) - .017, ell(q, V3(0, .02, -.02), V3(.158, .19, .18))), .006)
    d = smin(d, blattwerk(rot_x(q - V3(0, .11, -.155), -.35), (0, 0), .085, PI / 2, 5, 0), .008)
    m = _spieg(q)
    d = smin(d, ell(m, V3(.140, -.015, -.045), V3(.022, .032, .032)), .006)
    for i in range(busch):
        a = -1.45 + 2.9 * i / (busch - 1)
        c = V3(.205 * math.sin(a) * feder, .035 + .195 * math.cos(a) * feder, -.02)
        e = c + V3(.055 * math.sin(a) * feder, .035 * feder * math.cos(a) - .03, -.055)
        d = smin(d, np.minimum(ell(q, c, V3(.056, .052, .062)), ell(q, e, V3(.040, .036, .042))) - .008 * np.sin(np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]) * 130), .012)
    return d


def _helmkonsole(art):
    """Helm an der Stirn einer Balkonkonsole; Mitte im Nullpunkt, leicht gesenkt"""
    def f(p):
        q = rot_x(p - V3(0, .02, -.10), -.12) / 1.22
        d = _helm(q, 1.0 if art else .92, True, 7 if art else 6)
        if not art:                                                  # Federn liegen als Schweif über der Glocke
            for i in range(5):
                x = -.12 + .06 * i
                d = smin(d, linie(q, glatt([(x * .4, .17), (x, .25 - .3 * abs(x)), (x * 1.9 + .02, .20 - .5 * abs(x))]), .026, .034, -.05) - .006 * grat(q[:, 0] * 90 + i), .010)
        else:                                                        # Lorbeerreif
            m = _spieg(q)
            for i in range(4):
                w = .35 + .28 * i
                c = (.150 * math.sin(w + .5), .02 + .150 * math.cos(w + .5))
                d = smin(d, blatt(m, c, (c[0] + .05 * math.sin(w - .7), c[1] + .06 * math.cos(w - .7)), .018, -.10, .018, 1), .005)
        d = d * 1.22
        return np.maximum(d, p[:, 2] - .03)
    return f


def _faun(p):
    """schreiende Faunsmaske mit Hörnern vor doppelter Muschel, Eichenzweige zu beiden Seiten; Nullpunkt Kinn, 1,7 breit, 1,05 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _spieg(p)
    d = np.full(len(p), 9.0)
    for r0, n, zz, neig in ((.595, 15, -.030, .16), (.335, 11, -.085, .24)):                         # Muschelschalen
        a, r = np.arctan2(x, y - .50), np.hypot(x, y - .50)
        w = np.cos(a * n)
        rand = r0 * (1 + .030 * w)
        s = np.maximum(np.maximum(r - rand, .30 - y - .1 * (r0 > .4)) * .8, np.abs(z - zz + neig * r) - .030 - .020 * w * np.clip(r / r0, 0, 1))
        s = np.minimum(s, np.maximum(np.maximum(np.abs(r - rand) - .014, .32 - y), np.abs(z - zz + neig * r) - .042))
        d = smin(d, s, .008)
    # Gesicht: Grundform vom Maskaron, dazu Brauen, offener Mund, Backen, geteilter Bart
    h = .56
    q = p - V3(0, .02, -.10)
    f = maske(q / 1.0, h)
    g = q / h
    gm = _spieg(g)
    f = np.maximum(f, -.08 - q[:, 1])
    k = ell(g, V3(0, .52, -.12), V3(.255, .37, .29))
    k = smin(k, kapsel(g, V3(0, .62, -.38), V3(0, .455, -.455), .036, .056), .03)
    k = smin(k, ell(gm, V3(.048, .455, -.42), V3(.034, .028, .036)), .015)
    k = smin(k, kapsel(gm, V3(.03, .650, -.40), V3(.205, .715, -.28), .036, .026), .025)
    k = smin(k, ell(gm, V3(.135, .455, -.30), V3(.080, .070, .065)), .03)
    k = smax(k, -ell(gm, V3(.110, .590, -.385), V3(.056, .036, .046)), .012)
    k = np.minimum(k, ell(gm, V3(.108, .590, -.352), V3(.036, .030, .032)))
    k = smax(k, -ell(g, V3(0, .315, -.395), V3(.078, .062, .11)), .010)
    k = smin(k, np.maximum(np.abs(np.hypot(g[:, 0] / .095, (g[:, 1] - .315) / .078) - 1) * .080 - .016, np.abs(g[:, 2] + .375) - .035), .010)
    k = smin(k, np.maximum(np.abs(g[:, 0]) - .055, np.maximum(np.abs(g[:, 1] - .368) - .014, np.abs(g[:, 2] + .37) - .03)), .004)
    st = np.sin(g[:, 0] * 58 + 2.2 * np.sin(g[:, 1] * 16)) * .016
    for A, B, r0, r1 in (((.05, .36, -.36), (.20, .30, -.30), .040, .046), ((.18, .34, -.28), (.17, .02, -.26), .075, .040), ((.07, .20, -.34), (.09, -.06, -.28), .062, .030), ((.24, .48, -.18), (.26, .16, -.16), .060, .040)):
        k = smin(k, kapsel(gm, V3(*A), V3(*B), r0, r1) - st, .02)
    for i in range(7):                                                                               # Stirnlocken
        a = -1.05 + .35 * i
        k = smin(k, linie(g, glatt([(.20 * math.sin(a), .80 + .02 * math.cos(a)), (.30 * math.sin(a) + .03, .92 + .04 * math.cos(2 * a)), (.33 * math.sin(a) - .04, 1.02 + .02 * (i % 2))]), .046, .014, -.27), .018)
    d = smin(d, k * h, .012)
    # Widderhörner, seitlich nach unten gerollt
    H = glatt([(.10, .54), (.20, .60), (.28, .56), (.30, .46), (.25, .40), (.20, .44)])
    ho = linie(m, H, .056, .022, -.17)
    d = smin(d, ho - .007 * np.sin(np.arctan2(m[:, 1] - .48, m[:, 0] - .22) * 14), .010)
    # Eichenzweige
    A = glatt([(.18, .30), (.42, .27), (.62, .19), (.84, .06)])
    d = smin(d, linie(m, A, .024, .014, -.13), .008)
    Z = [((.30, .30), .9), ((.34, .27), -.9), ((.44, .29), .55), ((.48, .25), -1.0), ((.56, .24), .55), ((.60, .19), -1.25), ((.68, .18), .25), ((.70, .13), -.95), ((.24, .30), -.5), ((.38, .30), .1), ((.52, .24), -.3), ((.66, .15), -.55)]
    d = _teil(d, m, (.16, -.16, -.26), (.95, .52, .02), lambda s: _eichenlaub(np.full(len(s), 9.0), s, Z, .20, .058, -.150), .006)
    for c in ((.40, .33), (.55, .15), (.64, .25), (.47, .20), (.74, .07)):
        d = np.minimum(d, np.minimum(ell(m, V3(*c, -.175), V3(.020, .028, .020)), ell(m, V3(c[0], c[1] + .018, -.175), V3(.025, .014, .025))))
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Trophäen über den Mittelfenstern
def _trophaee_l(p):
    """Helm mit Löwenkopf, Köcher, gekrümmtes Horn, Quasten; 1,15 breit, Nullpunkt Mitte (vom Betrachter aus links)"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = np.maximum(np.hypot((x + .05) / .30, (y + .01) / .235) - 1, np.abs(z + .02) - .035) * .23                      # Schild dahinter
    d = np.maximum(d, z + .0)
    d = np.minimum(d, _pfeile(p, (-.38, -.24), (.36, .16), .062, -.075))
    q = rot_z(p - V3(-.02, .03, -.09), .35)
    d = smin(d, _helm(q / .82, .85, False, 5) * .82, .010)
    d = smin(d, linie(p, glatt([(-.14, -.10), (-.26, .02), (-.30, .16), (-.24, .23), (-.17, .20), (-.20, .15)]), .040, .022, -.08), .010)     # Drachenschweif
    d = np.minimum(d, linie(p, glatt([(-.34, -.05), (-.44, .06), (-.46, .15), (-.52, .19)]), .016, .034, -.06))
    d = smin(d, _tuch(p, [(.05, .05, .15), (-.10, .04, .17), (-.24, .07, .16)], -.07, 3), .008)                          # Quaste
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x - .115) - .045, np.abs(y + .26) - .045), np.abs(z + .07) - .035) - .004 * np.cos(x * 230))
    d = np.minimum(d, kapsel(p, V3(.50, -.16, -.04), V3(-.44, .02, -.04), .012))
    d = smin(d, linie(p, glatt([(.42, -.20), (.34, -.17), (.36, -.25), (.24, -.25), (.10, -.22)]), .018, .014, -.06), .006)
    for A, E in (((.24, -.10), (.44, -.02)), ((-.16, -.18), (-.30, -.06)), ((.30, .02), (.46, .06))):
        d = smin(d, blatt(p, A, E, .045, -.05, .02, 4), .006)
    return np.maximum(d, z - .02)


def _trophaee_r(p):
    """Rundschild mit Netzgrund, Streitkolben, Beil, Eichenkranz; 1,15 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    c = p - V3(-.10, -.03, 0)
    r = np.hypot(c[:, 0] / 1.25, c[:, 1])
    netz = .007 * np.maximum(np.cos((c[:, 0] + c[:, 1]) * 62), np.cos((c[:, 0] - c[:, 1]) * 62))
    d = np.maximum(r - .245, np.abs(z + .02) - .035 - netz * (r < .21))
    d = np.minimum(d, np.maximum(np.abs(r - .232) - .014, np.abs(z + .035) - .038))
    s = p - V3(.24, .02, 0)
    r = np.hypot(s[:, 0] / 1.1, s[:, 1])
    d = np.minimum(d, np.maximum(r - .235, np.abs(z + .03) - .032 - netz * (r < .20)))
    d = np.minimum(d, np.maximum(np.abs(r - .222) - .014, np.abs(z + .045) - .038))
    d = np.minimum(d, kapsel(p, V3(.40, -.27, -.09), V3(-.36, .20, -.09), .026, .030))                                  # Streitkolben
    d = np.minimum(d, _pfeile(p, (.02, .02), (-.30, .235), .050, -.115, 0))
    k = p - V3(-.46, .17, -.09)
    a = np.arctan2(k[:, 1], k[:, 0])
    d = smin(d, (np.linalg.norm(k, axis=1) - .070 - .022 * np.cos(a * 5)) * .7, .01)
    q = rot_z(p - V3(.42, -.19, -.06), .05)
    d = np.minimum(d, np.maximum(np.maximum(np.abs(q[:, 1]) - .035 - .25 * np.clip(q[:, 0], 0, .2), np.abs(q[:, 0] - .02) - .12), np.abs(q[:, 2]) - .025))
    rng = np.random.default_rng(5)
    Z = [((.02 + .15 * math.cos(w), -.06 + .13 * math.sin(w)), w + rng.uniform(.3, 1.2)) for w in np.linspace(0, 2 * PI, 13, endpoint=False)]
    d = _eichenlaub(d, p, Z, .155, .045, -.115)
    return np.maximum(d, z - .02)


def _trophaee_m(p):
    """über dem Mittelbogen: Helm mit offenem Visier zwischen Federn, darunter gekreuzte Fahnen, Schwert, Buch und Laub; Nullpunkt unten Mitte (Scheitel des Bogens), 1,45 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _spieg(p)
    d = _helm((p - V3(0, .80, -.12)) / 1.05, 1.0, True, 7) * 1.05
    o = np.hypot(x / .34, (y - .36) / .27)
    d = smin(d, np.maximum((o - 1) * .27, np.abs(z + .03) - .055 - .03 * np.clip(1 - o, 0, 1)), .010)
    for A, E, r in (((.20, .28), (.62, .56), .020), ((.16, .42), (.52, .66), .018), ((.22, .16), (.68, .34), .018)):
        d = np.minimum(d, kapsel(m, V3(*A, -.05), V3(*E, -.05), r))
    d = np.minimum(d, _pfeile(p, (.06, .30), (-.56, .60), .044, -.07))
    b = rot_z(p - V3(.46, .58, -.06), -.55)                                                                             # Beil
    d = np.minimum(d, np.maximum(np.maximum(np.abs(b[:, 0]) - .035 - .35 * np.abs(b[:, 1]), np.abs(b[:, 1]) - .085), np.abs(b[:, 2]) - .022))
    d = np.minimum(d, _pfeile(p, (-.44, .06), (.06, .42), .050, -.125, 3))
    d = np.minimum(d, kapsel(p, V3(0, .16, -.13), V3(0, .60, -.13), .024))                                              # Schwertgriff mit Schleife
    d = np.minimum(d, kapsel(p, V3(-.10, .47, -.13), V3(.10, .47, -.13), .018))
    for s in (-1, 1):
        d = smin(d, linie(p, [(0, .36), (s * .08, .41), (s * .12, .36), (s * .02, .33)], .020, .016, -.135), .008)
    for P, sd, l in (([(.20, .20), (.44, .22), (.66, .30)], 81, .17), ([(.16, .10), (.42, .06), (.60, -.06)], 82, .16), ([(.26, .34), (.48, .38), (.70, .48)], 83, .15)):
        d = _teil(d, m, (.10, -.22, -.18), (.86, .66, .02), lambda s, P=P, sd=sd, l=l: np.minimum(laub(s, P, l, .036, sd, -.055, n=7), linie(s, P, .012, .009, -.05)), .008)
    q = rot_z(p - V3(.58, .02, -.06), -.45)                                                                             # aufgeschlagenes Buch
    d = np.minimum(d, np.maximum(np.maximum(np.abs(q[:, 0]) - .13, np.abs(q[:, 1]) - .090), np.abs(q[:, 2] - .25 * np.abs(q[:, 0])) - .026) - .003 * np.cos(q[:, 1] * 120))
    d = _teil(d, m, (.02, -.12, -.2), (.72, .34, .02), lambda s: traube(s, [(.08, .16), (.26, .10), (.46, .00)], .050, 84, -.06), .008)
    r = np.hypot(x, y + 1.22)                                                                                          # unten dem Bogen folgen
    return np.maximum(np.maximum(d, z - .02), 1.225 - r)


# ---------------------------------------------------------------- Giebelfeld
def _panzer(q, art):
    """Muskelpanzer mit Achselstücken, Fransenärmeln und Lederstreifen, darüber der Helm; Nullpunkt Leibmitte unten, Schultern bei 0,66"""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    m = _spieg(q)
    b = np.interp(y, [0, .10, .22, .36, .50, .60, .66, .71], [.245, .215, .205, .250, .290, .275, .200, .100])
    t = np.interp(y, [0, .10, .22, .36, .50, .60, .66, .71], [.150, .140, .135, .155, .175, .160, .120, .080])
    d = np.maximum((np.hypot(x / b, z / t) - 1) * t, np.maximum(-.02 - y, y - .71)) * .9
    d = smin(d, ell(m, V3(.112, .475, -.105), V3(.118, .088, .075)), .025)                                     # Brust
    for i, (yy, w) in enumerate(((.335, .058), (.245, .054), (.155, .050))):                                     # Bauchmuskeln
        d = smin(d, ell(m, V3(.055, yy, -.118), V3(w, .044, .034)), .012)
    d = smin(d, ell(m, V3(.165, .23, -.070), V3(.050, .130, .060)), .030)
    d = smin(d, ell(m, V3(.110, .475, -.186), V3(.012, .012, .010)), .006)
    d = smax(d, -(np.maximum(np.abs(x) - .006, np.maximum(np.abs(z + .165) - .03, np.abs(y - .36) - .25))), .012)
    d = np.minimum(d, np.maximum(np.abs(np.hypot(x / 1.25, (z) / .95) - .105) - .018, np.abs(y - .705 + .12 * np.abs(x)) - .020))      # Halsrand
    if art:                                                                                                    # Zierschürze auf der Brust
        for i in range(-2, 3):
            d = np.minimum(d, ell(q, V3(i * .062, .400 + .006 * i * i, -.190 + .012 * i * i), V3(.036, .040, .020)))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .15, np.abs(y - .445) - .016), np.abs(z + .180 - .6 * x * x) - .022))
    # Lederstreifen am unteren Rand
    a = np.arctan2(x / .25, -z / .17)
    for y0, y1, r0, dr, n in ((-.13, .06, 1.02, 1.0, 8), (-.24, -.04, 1.10, 1.0, 7)):
        o = np.hypot(x / .245, z / .165)
        st = np.abs(np.sin(a * n))
        d = smin(d, np.maximum((np.abs(o - r0 - dr * np.clip(y1 - y, 0, 1)) - .10 - .06 * (st > .3)) * .16, np.maximum(y0 + .02 * (st < .3) - y, y - y1)), .008)
    # Achselstücke und Ärmel mit Fransen
    d = smin(d, ell(m, V3(.285, .575, .0), V3(.100, .095, .105)) - .007 * grat(m[:, 0] * 70 + z * 40), .02)
    A, B = V3(.300, .56, .0), V3(.390, .27, -.03)
    ar = kapsel(m, A, B, .085, .108)
    w = np.arctan2(m[:, 0] - .36, -z)
    d = smin(d, np.maximum(ar - .012 * grat(w * 7), np.maximum(.33 - y, y - .60)), .012)
    d = np.minimum(d, np.maximum(ar - .020 - .014 * grat(w * 9), np.abs(y - .305) - .050 + .012 * grat(w * 9)))
    d = np.minimum(d, np.maximum(ar - .030, np.abs(y - .365) - .014))
    d = smax(d, -(np.maximum(ar + .035, y - .32)), .006)
    # Helm, zur Seite gedreht und gesenkt
    h = rot_x(rot_y(q - V3(.045, .90, -.03), -.80), .20) / 1.18
    e = _helm(h, 1.0, True, 6) * 1.18
    if art:                                                                                                    # Kamm mit wehendem Rosshaar
        e = smin(e, linie(np.stack([h[:, 2], h[:, 1], h[:, 0]], 1), glatt([(-.10, .20), (.02, .27), (.14, .22), (.22, .08), (.30, .06)]), .040, .050, 0) * 1.18 - .010 * grat(h[:, 1] * 60 + h[:, 2] * 50), .012)
    d = smin(d, e, .008)
    return smin(d, kapsel(q, V3(0, .66, 0), V3(.03, .82, 0), .080, .070), .02)


def _giebel(p):
    """Trophäengruppe im Dreiecksgiebel, 5,3 breit und 1,86 hoch, Nullpunkt unten Mitte"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _spieg(p)
    # Mittelschild mit Rand
    o = np.hypot(x / .44, (y - .76) / .52)
    d = np.maximum((o - 1) * .44, np.abs(z + .04) - .06 - .05 * np.clip(1 - o, 0, 1))
    d = np.minimum(d, np.maximum(np.abs((o - .93) * .44) - .024, np.abs(z + .10) - .045))
    # Palme: geschuppter Stamm, überhängende Wedel in zwei Lagen
    r = np.hypot(x, z + .10)
    d = np.minimum(d, np.maximum(r - .075 - .018 * np.abs(np.sin(y * 34)), np.abs(y - 1.36) - .16))

    def wedel(s):
        """jeder Wedel ist ein gekrümmter, der Länge nach geriefter Streifen, der am Ende herabhängt"""
        e = np.full(len(s), 9.0)
        for i, (w, l, f, zz) in enumerate(((1.50, .34, .30, -.17), (1.12, .46, .62, -.19), (.78, .56, .95, -.18), (.45, .62, 1.05, -.16), (.12, .62, .95, -.14), (1.30, .30, 1.6, -.25), (.95, .40, 1.9, -.26), (.58, .46, 1.9, -.25), (.22, .48, 1.7, -.22), (-.18, .42, 1.3, -.18))):
            t = np.linspace(0, 1, 13)
            P = np.stack([.02 + l * t * math.cos(w), 1.46 + l * t * math.sin(w) - f * (l * t) ** 2], 1)
            q = s[:, :2]
            best, uu, vv = np.full(len(s), 9.0), np.zeros(len(s)), np.zeros(len(s))
            for j, (A, B) in enumerate(zip(P[:-1], P[1:])):
                g = B - A
                k = np.clip(((q - A) @ g) / (g @ g), 0, 1)
                h = q - A - k[:, None] * g
                r = np.hypot(h[:, 0], h[:, 1])
                n = r < best
                best[n], uu[n], vv[n] = r[n], ((j + k) / 12)[n], np.sign(h[:, 0] * g[1] - h[:, 1] * g[0])[n] * r[n]
            br = .062 * np.sqrt(np.clip(uu * 5 + .15, 0, 1)) * np.clip(1.15 - uu ** 3, .12, 1)
            st = np.abs(np.sin(vv / .062 * 5.2 + uu * 3))
            e = smin(e, np.maximum(best - br * (1 - .10 * (1 - st) * uu), np.abs(s[:, 2] - zz + .25 * np.abs(vv)) - .020 - .012 * st) * .85, .005)
        return e
    d = _teil(d, m, (-.02, .95, -.34), (.72, 1.86, .0), wedel, .008)
    # Köcher schräg über dem Schild, Schwert mit Schleife, Horn, Lorbeer
    d = np.minimum(d, _pfeile(p, (-.40, .22), (.34, 1.12), .088, -.18))
    d = np.minimum(d, kapsel(p, V3(0, .52, -.21), V3(0, 1.24, -.18), .030))
    d = np.minimum(d, kasten(p, V3(0, 1.02, -.21), (.12, .026, .030), .008))
    for s in (-1, 1):
        d = smin(d, linie(p, glatt([(0, .90), (s * .09, .97), (s * .15, .93), (s * .10, .87), (0, .89)]), .024, .018, -.27), .008)
        d = smin(d, linie(p, glatt([(0, .88), (s * .05, .78), (s * .12, .72)]), .020, .012, -.26), .008)
    d = smin(d, linie(p, glatt([(-.10, .84), (-.24, .86), (-.35, .98), (-.32, 1.12), (-.22, 1.14)]), .030, .060, -.15), .010)
    d = _teil(d, p, (-.06, .22, -.30), (.60, .82, .02), lambda s: np.minimum(laub(s, [(.50, .30), (.26, .46), (.04, .66)], .17, .034, 91, -.15, n=9), linie(s, [(.50, .30), (.26, .46), (.04, .66)], .014, .012, -.14)), .008)
    # Fahnen zu beiden Seiten
    for a, b in (((.58, .20), (.66, 1.30)), ((.86, .26), (.52, 1.24))):
        d = np.minimum(d, kapsel(m, V3(*a, -.05), V3(*b, -.05), .020))
        d = np.minimum(d, blatt(m, b, (b[0] + .06 * (b[0] - a[0]), b[1] + .16), .034, -.05, .018, 1))
    d = _teil(d, p, (.34, .15, -.2), (1.0, 1.24, .02), lambda s: np.minimum(_tuch(s, [(1.20, .56, .64), (.90, .44, .72), (.50, .42, .84), (.22, .50, .98)], -.05, 7), _tuch(s, [(1.12, .62, .70), (.70, .66, .90), (.34, .74, 1.02)], -.09, 8)), .01)
    d = _teil(d, p, (-1.0, .15, -.2), (-.34, 1.24, .02), lambda s: np.minimum(_tuch(s, [(1.20, -.64, -.56), (.90, -.74, -.44), (.50, -.86, -.42), (.22, -.96, -.50)], -.05, 9), _tuch(s, [(1.12, -.72, -.62), (.70, -.94, -.68), (.34, -1.04, -.78)], -.09, 10)), .01)
    # Rüstungen, nach außen gewendet
    for X, s_, k, art in ((1.24, 1, .13, 1), (-1.36, -1, .10, 0)):
        def ruest(s, X=X, s_=s_, k=k, art=art):
            q = (s - V3(X, .16, -.06)) * V3(s_, 1, 1)
            return _panzer(rot_y(rot_z(q, k), .30), art)
        d = _teil(d, p, (X - .62, -.02, -.46), (X + .62, 1.36, .10), ruest, .012)
    # Kriegsgerät in den Zwickeln
    for cx, cy, rr, zz in ((1.86, .24, .27, -.05), (-1.98, .29, .30, -.05), (1.98, .46, .12, -.03)):
        c = np.hypot(x - cx, (y - cy) / (1.0 if cx > 0 else 1.12))
        d = np.minimum(d, np.maximum(c - rr, np.abs(z - zz + .25 * c * c / rr) - .032))
        d = np.minimum(d, np.maximum(np.abs(c - rr * .90) - .018, np.abs(z - zz) - .052))
        d = smin(d, ell(p, V3(cx, cy, zz - .03), V3(rr * .22, rr * .22, .04)), .01)
    d = np.minimum(d, kapsel(p, V3(1.70, .10, -.06), V3(2.34, .22, -.06), .030, .046))                                  # Trompete
    g = p - V3(2.36, .225, -.06)
    d = np.minimum(d, np.maximum(np.abs(np.hypot(g[:, 1], g[:, 2]) - .075 - .5 * np.clip(g[:, 0], 0, .1)) - .016, np.abs(g[:, 0] - .02) - .07))
    d = np.minimum(d, _pfeile(p, (-1.80, .06), (-2.36, .14), .055, -.06))
    d = np.minimum(d, kapsel(p, V3(-1.80, .10, -.04), V3(-2.28, .34, -.04), .022))
    d = smin(d, blatt(p, (-2.20, .26), (-2.32, .44), .06, -.04, .022, 1), .006)
    d = np.minimum(d, kapsel(p, V3(1.8, .05, -.05), V3(2.62, .06, -.05), .026, .018))
    d = _teil(d, p, (2.0, -.02, -.2), (2.68, .30, .02), lambda s: laub(s, [(2.10, .06), (2.36, .07), (2.60, .05)], .13, .034, 93, -.04), .008)
    # unten: Muschel, Früchte, Blätter
    d = smin(d, blattwerk(p, (0, .06), .26, PI / 2, 9, -.12), .012)
    for s in (-1, 1):
        d = smin(d, linie(p, spirale(s * .22, .10, .085, PI / 2 - s * 1.2, -s * 5.2), .034, .018, -.13), .01)
    d = _teil(d, p, (-1.0, -.02, -.26), (-.40, .34, .02), lambda s: traube(s, [(-.50, .10), (-.66, .16), (-.82, .10)], .085, 94, -.10, 1.4), .01)
    d = _teil(d, p, (.36, -.02, -.26), (1.02, .36, .02), lambda s: np.minimum(laub(s, [(.40, .12), (.62, .10), (.90, .20)], .20, .055, 95, -.09, n=11), linie(s, [(.36, .12), (.62, .10), (.94, .22)], .020, .014, -.08)), .01)
    return np.maximum(np.maximum(d, z - .02), -y)


FIG = {
    'ku_giebel': R_((-2.75, -.01, -.52), (2.75, 1.90, .05), _giebel), 'ku_faun': R_((-.98, -.14, -.42), (.98, 1.14, .04), _faun),
    'ku_troph_l': R_((-.60, -.34, -.26), (.60, .34, .04), _trophaee_l), 'ku_troph_r': R_((-.60, -.34, -.26), (.60, .34, .04), _trophaee_r), 'ku_troph_m': R_((-.86, -.24, -.36), (.86, 1.14, .04), _trophaee_m),
    'ku_helm_a': R_((-.42, -.34, -.46), (.42, .44, .06), _helmkonsole(1)), 'ku_helm_b': R_((-.42, -.34, -.46), (.42, .44, .06), _helmkonsole(0)),
}
