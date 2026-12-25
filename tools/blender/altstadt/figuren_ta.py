"""Bauplastik des Taschenbergpalais: Stuck der Prunkfelder, Kragsteine des Frieses, Portalkartuschen, Laternenkinder der Hoftore, Hermen.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Alle Maße in Metern,
nur die Kindergruppen sind 1 hoch.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, rot_x, rot_y, rot_z, grat
from figuren_alt import Gruppe, Sitzfigur
from figuren_nm import linie, spirale, blattwerk, R_, Kind, Frucht
from figuren_co import glatt, blatt, traube, laub, _facher, _spiegel
from figuren_ku import _teil, _tuch, _pfeile
from figuren_do import _haupt

PI = math.pi
_m = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _platt(p, umriss, z):
    """flache Grundplatte vor der Wand"""
    return np.maximum(umriss, np.abs(p[:, 2]) + z) * .9


def _schleife(p, y, w=.16, h=.09, z=-.035):
    """Bandschleife mit zwei Ösen und Knoten"""
    m = _m(p)
    A = glatt([(.0, y), (w * .45, y + h * .75), (w * .95, y + h * .45), (w * .85, y - h * .10), (.0, y - h * .02)])
    d = linie(m, A, .020, .017, z)
    return smin(d, ell(p, V3(0, y, z - .01), V3(.030, .030, .032)), .012)


def _band(p, P, r, z, seed=0):
    """flatterndes Band: schmaler Zug mit Längskehle"""
    d = linie(p, P, r, r * .7, z, .8)
    return d - .004 * np.sin(p[:, 1] * 60 + seed)


# ---------------------------------------------------------------- Fries und Verdachungen
def _konsole(kopf):
    """Kragstein des Frieses: Volutenrolle mit Akanthusblatt, an der Hofseite mit bärtigem Kopf; .40 breit, .82 hoch, Nullpunkt unten"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        t = np.interp(y, [0, .12, .45, .66, .82], [.07, .09, .13, .24, .27])
        d = np.maximum(np.maximum(np.abs(x) - .125, np.maximum(-y, y - .82)), -z - t) * .85
        d = np.maximum(d, z)
        rolle = np.maximum(np.hypot(y - .64, z + .21) - .085 + .010 * np.cos(np.arctan2(y - .64, z + .21) * 2), np.abs(x) - .185)
        d = smin(d, rolle, .02)
        for sx in (-1, 1):
            q = np.hypot(y - .64, z + .21)
            d = np.minimum(d, np.maximum(np.abs(q - .055) - .012, np.abs(x - sx * .195) - .016))
            d = np.minimum(d, ell(p, V3(sx * .20, .64, -.21), V3(.022, .022, .022)))
        if kopf:
            k = _haupt(p, V3(0, .52, -.27), .06, .0, .0, 'euripides', 1.3, 2.0)
            d = smin(d, k, .012)
            for sx in (-1, 1):
                d = smin(d, linie(p, glatt([(sx * .10, .60), (sx * .17, .48), (sx * .13, .34), (sx * .18, .24)]), .034, .018, -.15) - .004 * grat(y * 60), .012)
        for w, l, b in ((-PI / 2, .40, .085), (-PI / 2 - .38, .36, .070), (-PI / 2 + .38, .36, .070)):
            a = np.array([math.cos(w) * .02, .44])
            d = smin(d, blatt(p, a, a + l * np.array([math.cos(w), math.sin(w)]), b, -.165, .026, 6), .010)
        d = smin(d, _tropfen(p, 0, .78, -.24), .008)
        return np.maximum(d, z - .02)
    return f


def _tropfen(p, x, y, z):
    return ell(p, V3(x, y, z), V3(.045, .030, .030))


def _frieztuch(p):
    """durchhängendes Tuch zwischen zwei Kragsteinen: ,88 breit, Aufhängung oben bei y = 0"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    u = np.clip(np.abs(x) / .44, 0, 1)
    mitte = -.36 + .36 * u ** 2.2                                   # Unterkante
    ober = -.17 + .19 * u ** 2.0
    v = np.clip((y - mitte) / np.maximum(ober - mitte, .02), 0, 1)
    fal = np.abs(np.sin(v * PI * 3.5 + 1.2 * np.sin(x * 5) + .4))
    d = np.maximum(np.maximum(np.maximum(mitte - y, y - ober), np.abs(x) - .46) * .8, np.abs(z + .02) - .035 - .045 * fal * (1 - .4 * u))
    return np.maximum(d, z - .015) * .8


def _ranke(p):
    """Rocailleaufsatz der Fenster im dritten Obergeschoss: 1,62 breit, ,48 hoch"""
    m = _m(p)
    d = np.full(len(p), 9.0)
    for A, r0, r1 in ((glatt([(.02, .02), (.18, .06), (.34, .02), (.48, .08), (.46, .20), (.36, .20), (.37, .12)]), .034, .018),
                      (glatt([(.40, .05), (.56, .02), (.72, .05), (.79, .15), (.73, .24), (.65, .20), (.69, .14)]), .032, .018),
                      (glatt([(.05, .40), (.18, .43), (.30, .36), (.32, .26), (.24, .24), (.22, .30)]), .026, .014)):
        d = smin(d, linie(m, A, r0, r1, -.045) - .003 * grat(m[:, 0] * 50), .010)
    for a, e, b in (((.10, .10), (.10, .30), .06), ((.20, .12), (.30, .34), .055), ((.50, .14), (.60, .32), .05), ((.60, .08), (.48, .30), .04), ((.74, .24), (.80, .36), .035)):
        d = smin(d, blatt(m, a, e, b, -.045, .022, 4), .008)
    d = smin(d, blattwerk(p, (0, .20), .21, PI / 2, 7, -.075), .012)
    d = smin(d, blattwerk(p, (0, .06), .13, -PI / 2, 5, -.070), .010)
    d = smin(d, ell(p, V3(0, .15, -.09), V3(.060, .075, .045)), .015)
    return np.maximum(d, p[:, 2] - .015)


def _baldachin(p):
    """geschweifte Muschelbekrönung über dem Mittelfenster: 2,3 breit, ,72 hoch, wie ein Baldachin nach vorn gewölbt"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    a = np.abs(x)
    ob = .40 + .27 * np.exp(-(x / .30) ** 4) - .10 * np.clip((a - .62) / .5, 0, 1) ** 2 + .05 * np.exp(-((a - .62) / .16) ** 2)
    tief = .10 + .24 * np.clip((y - .12) / .45, 0, 1) * np.clip(1.25 - a / 1.25, .35, 1)
    rip = .020 * np.cos(x * 34) * np.clip(1 - a / 1.1, .3, 1)
    d = np.maximum(np.maximum(np.maximum(y - ob, .10 - y), a - 1.12) * .8, np.abs(z + tief - .035 + rip) - .035)
    rand = np.maximum(np.abs(y - ob) - .035, np.maximum(np.abs(z + tief * .55) - tief * .55 - .02, a - 1.14)) * .8
    d = smin(d, rand, .015)
    m = _m(p)
    for A, r0, r1 in ((glatt([(.0, .14), (.16, .10), (.30, .15), (.33, .25), (.24, .27), (.23, .20)]), .036, .018),
                      (glatt([(.34, .13), (.52, .09), (.68, .14), (.70, .24), (.61, .26), (.60, .19)]), .036, .018),
                      (glatt([(.72, .12), (.92, .06), (1.10, .10), (1.13, .24), (1.02, .27), (1.00, .19)]), .036, .018),
                      (glatt([(1.10, .16), (1.12, .02), (1.06, -.10), (1.10, -.24)]), .030, .014)):
        d = smin(d, linie(m, A, r0, r1, -.10) - .003 * grat(m[:, 0] * 45), .010)
    d = smin(d, blattwerk(p, (0, .16), .16, PI / 2, 7, -.17), .012)
    for a_, e, b in (((.42, .16), (.46, .32), .05), ((.82, .14), (.86, .30), .05), ((1.08, -.06), (1.02, -.20), .035)):
        d = smin(d, blatt(m, a_, e, b, -.12, .022, 4), .008)
    return np.maximum(d, z - .015)


def _maske(alt):
    """Kopf mit Tuchgehänge unter der geschweiften Verdachung: 1,15 breit, ,62 hoch, Nullpunkt unten Mitte"""
    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        k = _haupt(p, V3(0, .33, -.13), .08, .0, .0, 'nymphe' if not alt else 'euripides', 2.0 + alt, 1.95)
        d = smin(k, ell(p, V3(0, .27, -.05), V3(.15, .17, .07)), .03)
        m = _m(p)
        d = smin(d, linie(m, glatt([(.02, .54), (.11, .50), (.17, .40), (.15, .30)]), .040, .028, -.08) - .006 * grat(y * 50 + x * 30), .015)
        for u, (A, r) in enumerate((([(.06, .10), (.20, .05), (.34, .12), (.44, .26)], .040), ([(.08, .15), (.22, .11), (.34, .17), (.43, .27)], .030))):
            d = smin(d, linie(m, glatt(A), r, r * .8, -.045 - .012 * u) - .006 * np.sin(m[:, 0] * 30 + m[:, 1] * 44), .010)
        d = smin(d, _tuch(m, [(.29, .40, .47), (.14, .37, .52), (-.02, .35, .56)], -.03, 5) + .004, .012)
        d = smin(d, linie(m, glatt([(.13, .42), (.24, .46), (.32, .40), (.28, .33)]), .022, .012, -.04), .010)
        return np.maximum(d, z - .015)
    return f


def _kart_bogen(p):
    """ovaler Spiegel in Akanthusranken unter den Segmentverdachungen: 1,36 breit, ,86 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    h = np.hypot(x / .205, (y - .47) / .215)
    d = smin(np.maximum((h - 1) * .20, np.abs(z + .03) - .075 + .045 * h), np.maximum(np.abs(h - 1.10) * .20 - .026, np.abs(z + .06) - .050), .008)
    for A, r0, r1 in ((glatt([(.0, .08), (.13, .11), (.24, .22), (.34, .38), (.30, .55), (.22, .58), (.23, .50)]), .036, .020),
                      (glatt([(.10, .06), (.28, .06), (.44, .14), (.50, .28), (.42, .33), (.40, .25)]), .032, .016),
                      (glatt([(.02, .80), (.12, .80), (.21, .73), (.24, .64)]), .032, .018)):
        d = smin(d, linie(m, A, r0, r1, -.055) - .003 * grat(m[:, 1] * 60), .010)
    for a, e, b in (((.44, .16), (.62, .20), .055), ((.38, .12), (.56, .06), .050), ((.32, .42), (.46, .52), .050), ((.33, .34), (.52, .40), .050), ((.24, .60), (.36, .70), .045), ((.16, .08), (.24, -.02), .045)):
        d = smin(d, blatt(m, a, e, b, -.050, .024, 4), .008)
    for a, e, b in (((.30, .26), (.40, .44), .050), ((.27, .50), (.40, .60), .045), ((.12, .76), (.30, .78), .045), ((.20, .14), (.34, .02), .045), ((.05, .82), (.16, .90), .035), ((.24, .30), (.34, .20), .040)):
        d = smin(d, blatt(m, a, e, b, -.075, .024, 5), .008)
    d = smin(d, _platt(p, np.maximum(np.hypot(x / .30, (y - .46) / .34) - 1, -9) * .3, -.030), .012)
    d = smin(d, blattwerk(p, (0, .72), .16, PI / 2, 7, -.085), .010)
    d = smin(d, blattwerk(p, (0, .12), .18, -PI / 2, 7, -.075), .010)
    return np.maximum(d, z - .015)


def _kart_muschel(p):
    """Kartusche mit Muschel im gesprengten Giebel: 1,36 breit, 1,12 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    h = np.hypot(x / .155, (y - .50) / .20)
    d = smin(np.maximum((h - 1) * .16, np.abs(z + .06) - .10 + .06 * h), np.maximum(np.abs(h - 1.12) * .16 - .024, np.abs(z + .09) - .060), .010)
    for A, r0, r1 in ((glatt([(.02, .12), (.13, .17), (.23, .28), (.28, .44), (.25, .62), (.16, .66), (.17, .58)]), .042, .022),
                      (glatt([(.02, .82), (.13, .80), (.20, .72)]), .038, .022)):
        d = smin(d, linie(m, A, r0, r1, -.10) - .004 * grat(m[:, 1] * 50), .012)
    a, r = np.arctan2(x, y - .80), np.hypot(x, y - .80)             # Muschel
    w = np.cos(a * 9)
    d = smin(d, np.maximum(np.maximum(r - .28 * (1 + .06 * w), .80 - y - .06) * .8, np.abs(z + .06 + .30 * r) - .032 - .018 * w), .010)
    d = smin(d, _platt(p, (np.hypot(x / .27, (y - .46) / .36) - 1) * .27, -.040), .012)
    for a_, e, b in (((.24, .30), (.38, .44), .055), ((.25, .50), (.36, .64), .050), ((.16, .70), (.30, .78), .045), ((.12, .20), (.26, .10), .055)):
        d = smin(d, blatt(m, a_, e, b, -.11, .026, 5), .008)
    for i, (w0, l) in enumerate(((.10, .42), (.42, .44), (.74, .40), (1.04, .32))):      # Straußenfedern seitlich
        q = np.array([.24, .20 + .02 * i])
        d = smin(d, blatt(m, q, q + l * np.array([math.cos(w0), math.sin(w0)]), .075, -.07 - .012 * i, .026, 7), .010)
    d = smin(d, blattwerk(p, (0, .18), .22, -PI / 2, 7, -.10), .012)
    return np.maximum(d, z - .015)


def _kart_portal(p):
    """große Wappenkartusche über dem Fenster des Portalbalkons: 1,3 breit, 1,12 hoch, mit Maske oben"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    # Schildfläche mit geschweiftem Rand: unten spitz, oben eingezogen
    b = np.interp(y, [.18, .26, .40, .58, .70, .84, .92], [.02, .20, .31, .33, .28, .33, .24])
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(.18 - y, y - .92)) * .7, np.abs(z + .10) - .095 + .35 * (x * x + (y - .56) ** 2))
    d = smin(d, _platt(p, (np.hypot(x / .42, (y - .56) / .42) - 1) * .4, -.050), .015)
    for A, r0, r1 in ((glatt([(.0, .20), (.16, .20), (.32, .24), (.44, .36), (.43, .52), (.33, .52), (.35, .42)]), .055, .028),
                      (glatt([(.33, .56), (.42, .66), (.44, .80), (.35, .90), (.28, .84), (.34, .78)]), .050, .026),
                      (glatt([(.30, .90), (.20, .98), (.06, .98)]), .045, .035)):
        d = smin(d, linie(m, A, r0, r1, -.13) - .005 * grat(m[:, 1] * 45), .015)
    for a, e, g in (((.42, .34), (.62, .30), .075), ((.44, .44), (.64, .46), .070), ((.40, .28), (.54, .14), .065), ((.42, .80), (.58, .86), .060), ((.44, .58), (.60, .64), .065), ((.42, .70), (.60, .74), .060), ((.30, .22), (.40, .06), .065), ((.30, .94), (.46, 1.02), .055), ((.12, .98), (.26, 1.06), .050)):
        d = smin(d, blatt(m, a, e, g, -.09, .030, 5), .010)
    d = smin(d, _haupt(p, V3(0, 1.00, -.17), .12, 0, 0, 'nymphe', .8, 1.35), .02)
    d = smin(d, blattwerk(p, (0, .16), .22, -PI / 2, 7, -.12), .012)
    return np.maximum(d, z - .015)


# ---------------------------------------------------------------- Tafeln zwischen den Fenstern
def _blumentafel(p):
    """Blumengehänge an einer Schleife: ,5 breit, 1,72 hoch, Nullpunkt unten"""
    d = _schleife(p, 1.58, .20, .11)
    d = smin(d, linie(p, [(0, 1.55), (.01, 1.30)], .030, .050, -.03) - .006 * np.sin(p[:, 0] * 90), .012)
    d = smin(d, traube(p, glatt([(0, 1.36), (.03, 1.10), (-.03, .88), (.02, .66), (.0, .50)]), .120, 31, -.05), .010)
    d = smin(d, traube(p, glatt([(-.14, 1.08), (-.16, .84), (-.10, .62)]), .070, 32, -.035), .010)
    d = smin(d, traube(p, glatt([(.15, 1.12), (.17, .90), (.11, .70)]), .070, 33, -.035), .010)
    d = smin(d, laub(p, glatt([(.0, 1.20), (.02, .85), (0, .50)]), .20, .045, 34, -.025, n=12), .008)
    d = smin(d, _band(p, glatt([(.0, .52), (.05, .38), (-.04, .24), (.02, .06)]), .050, -.025), .012)
    return np.maximum(d, p[:, 2] - .012)


def _schildtafel(p):
    """Trophäe mit ovalem Schild, Pfeilen und Hörnern an einer Schleife: ,5 breit, 1,72 hoch"""
    d = _schleife(p, 1.58, .20, .11)
    d = smin(d, _band(p, glatt([(.0, 1.55), (.03, 1.42), (-.03, 1.28), (.0, 1.12)]), .046, -.03), .012)
    d = smin(d, blattwerk(p, (0, 1.10), .20, PI / 2, 7, -.05), .010)
    q = rot_z(p - V3(0, .86, -.05), .25)
    h = np.hypot(q[:, 0] / .185, q[:, 1] / .225)
    s = np.maximum((h - 1) * .19, np.abs(q[:, 2] - .02 * h * h) - .030)
    s = np.minimum(s, np.maximum(np.abs(h - .92) * .19 - .018, np.abs(q[:, 2]) - .050))
    d = smin(d, smin(s, ell(q, V3(0, 0, -.02), V3(.10, .12, .045)), .02), .006)
    for sx in (-1, 1):
        d = smin(d, _pfeile(p, (sx * .20, .42), (-sx * .16, 1.30), .012, -.030, 3), .006)
        d = smin(d, linie(p, glatt([(sx * .06, .62), (sx * .20, .54), (sx * .25, .68), (sx * .21, .80)]), .020, .036, -.035), .008)
    d = smin(d, _band(p, glatt([(.0, .62), (.05, .46), (-.05, .30), (.03, .08)]), .056, -.025), .012)
    return np.maximum(d, p[:, 2] - .012)


def _rundtafel(p):
    """Rundschild auf Köchern und Pfeilen neben dem Mittelfenster: ,95 breit, 1,28 hoch"""
    d = _schleife(p, 1.18, .17, .10)
    d = smin(d, _band(p, [(0, 1.14), (0, .98)], .050, -.03), .012)
    for a, e in (((-.36, .22), (.38, 1.00)), ((.36, .22), (-.38, 1.00))):
        d = smin(d, linie(p, [a, e], .032, .046, -.035) - .004 * np.sin(p[:, 1] * 70), .008)
        for i in (-1, 0, 1):
            n = np.array([e[1] - a[1], a[0] - e[0]])
            n = n / np.linalg.norm(n) * .045 * i
            s = (np.array(e) - np.array(a)) * .16
            d = smin(d, linie(p, [np.array(e) + n, np.array(e) + n * 1.8 + s], .012, .020, -.035), .005)
    h = np.hypot(p[:, 0] / .27, (p[:, 1] - .62) / .25)
    s = np.maximum((h - 1) * .25, np.abs(p[:, 2] + .06 - .03 * h * h) - .030)
    s = np.minimum(s, np.maximum(np.abs(h - .93) * .25 - .020, np.abs(p[:, 2] + .055) - .045))
    d = smin(d, smin(s, ell(p, V3(0, .62, -.07), V3(.17, .15, .055)), .02), .006)
    d = smin(d, blattwerk(p, (0, .38), .15, -PI / 2, 5, -.06), .010)
    d = smin(d, _band(p, glatt([(.0, .34), (.03, .20), (-.02, .06)]), .046, -.025), .012)
    return np.maximum(d, p[:, 2] - .012)


def _feston(tuch):
    """Gehänge der Brüstungsfelder: ,9 breit, ,34 hoch, Nullpunkt oben Mitte"""
    def f(p):
        m = _m(p)
        A = glatt([(.0, -.10) if tuch else (.0, -.24), (.16, -.24) if tuch else (.14, -.27), (.30, -.20), (.38, -.06)])
        d = _schleife(p, -.05, .11, .07) if tuch else blattwerk(p, (0, -.04), .10, -PI / 2, 5, -.03)
        if tuch:
            for i, r in enumerate((.034, .026, .022)):
                d = smin(d, linie(m, [(x, y + .040 * (i - 1)) for x, y in A], r, r * .8, -.022) - .003 * np.sin(m[:, 0] * 40), .008)
        else:
            d = smin(d, traube(m, A, .055, 41, -.028), .008)
        d = smin(d, _tuch(m, [(-.02, .36, .42), (-.16, .34, .45), (-.30, .33, .46)], -.015, 8) * .9 + .012, .010) if tuch else smin(d, laub(m, [(.40, -.03), (.42, -.28)], .10, .03, 43, -.02, n=6), .008)
        return np.maximum(d, p[:, 2] - .012)
    return f


def _glocke(p):
    """eine Glockenblüte der Gehänge auf den Lisenen: ,2 breit, ,21 hoch, Nullpunkt oben"""
    d = ell(p, V3(0, -.05, -.03), V3(.034, .050, .034))
    for w, l in ((-PI / 2, .19), (-PI / 2 - .62, .17), (-PI / 2 + .62, .17), (-PI / 2 - 1.25, .115), (-PI / 2 + 1.25, .115)):
        a = np.array([0, -.03])
        d = smin(d, blatt(p, a, a + l * np.array([math.cos(w), math.sin(w)]), .040, -.034, .016, 2), .008)
    return np.maximum(d, p[:, 2] - .012)


def _rosenknopf(p):
    d = traube(p, [(-.01, -.10), (.01, -.08)], .10, 51, -.03)
    return np.maximum(smin(d, blattwerk(p, (0, -.10), .13, -PI / 2, 6, -.02), .008), p[:, 2] - .012)


def _rankentafel(p):
    """dichtes Blatt- und Traubengehänge neben dem Schlussstein des Portals: 1,06 breit, ,62 hoch, Nullpunkt oben rechts"""
    P = glatt([(.02, -.16), (.22, -.30), (.46, -.34), (.72, -.24), (1.0, -.10)])
    d = traube(p, P, .075, 61, -.045)
    d = smin(d, laub(p, P, .20, .045, 62, -.025, n=20), .008)
    d = smin(d, laub(p, glatt([(.96, -.12), (.94, -.36), (.98, -.60)]), .15, .036, 63, -.025, n=12), .008)
    d = smin(d, linie(p, glatt([(.05, -.12), (.40, -.08), (.75, -.13), (1.0, -.05)]), .012, .010, -.02), .006)
    d = smin(d, laub(p, glatt([(.05, -.12), (.40, -.08), (.75, -.13), (1.0, -.05)]), .10, .030, 64, -.02, n=14), .006)
    return np.maximum(d, p[:, 2] - .012)


def _haubenmuschel(p):
    """Muschel mit Blattranken unter den geraden Verdachungen: 1,02 breit, ,30 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    a, r = np.arctan2(x, y - .02), np.hypot(x * .85, y - .02)
    w = np.cos(a * 9)
    d = np.maximum(np.maximum(r - .22 * (1 + .06 * w), .03 - y) * .8, np.abs(z + .03 + .12 * r) - .024 - .014 * w)
    for A, r0, r1 in ((glatt([(.04, .05), (.18, .03), (.30, .08), (.34, .17), (.27, .20), (.25, .13)]), .026, .014), (glatt([(.28, .06), (.40, .03), (.50, .08), (.49, .16), (.43, .15)]), .022, .012)):
        d = smin(d, linie(m, A, r0, r1, -.035), .008)
    for a_, e, b in (((.20, .06), (.30, .22), .04), ((.36, .06), (.42, .20), .035)):
        d = smin(d, blatt(m, a_, e, b, -.035, .018, 4), .006)
    return np.maximum(d, z - .012)


# ---------------------------------------------------------------- Vollplastik
def _strauss(p):
    """Blumenvase auf den mittleren Gauben: ,5 breit, ,95 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, z)
    d = np.maximum(r - np.interp(y, [0, .05, .06, .11, .15, .26, .34, .38, .40], [.13, .13, .07, .05, .06, .14, .15, .11, .13]), np.maximum(-y, y - .40)) * .7
    q = np.stack([x, y, z], 1)
    d = smin(d, ell(p, V3(0, .52, 0), V3(.13, .17, .13)) - .012 * np.sin(x * 50) * np.sin(y * 45) * np.sin(z * 52), .02)
    for i, (a, h, s) in enumerate(((0, .72, .0), (.9, .60, .11), (2.2, .58, .12), (3.3, .62, .11), (4.4, .56, .12), (5.5, .62, .10), (1.5, .74, .06), (4.0, .75, .06), (.2, .86, .02))):
        c = V3(s * math.cos(a), h, s * math.sin(a))
        g = np.linalg.norm(q - c, axis=1)
        d = smin(d, g - .085 - .012 * np.sin(x * 60 + i) * np.sin(y * 55) * np.sin(z * 58), .010)
    for sx in (-1, 1):
        d = smin(d, linie(p, glatt([(sx * .13, .30), (sx * .22, .34), (sx * .21, .22), (sx * .14, .18)]), .020, .016, 0), .010)
    return d


def _portalvase(p):
    """gedeckelte Vase mit Köpfen und Tuchgehängen auf den Ecken des Portalbalkons: ,56 breit, 1,12 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, z)
    Y = [0, .06, .07, .12, .20, .24, .40, .66, .70, .76, .80, .82, .90, .95, .98, 1.02, 1.07, 1.12]
    R = [.17, .17, .11, .08, .085, .16, .195, .215, .235, .235, .17, .20, .185, .10, .06, .075, .05, .0]
    d = np.maximum(r - np.interp(y, Y, R), np.maximum(-y, y - 1.12)) * .75
    a = np.arctan2(x, -z)
    d = smin(d, np.maximum(np.abs(y - .29) - .06, np.abs(r - .165) - .016 - .012 * np.cos(a * 14)), .008)
    for w in (-PI / 4 - PI / 8, PI / 4 + PI / 8, PI - .9, PI + .9):
        q = rot_y(p, w) if False else p
        c = V3(math.sin(w) * .215, .60, -math.cos(w) * .215)
        d = smin(d, ell(p, c, V3(.070, .095, .070)), .015)
        d = smin(d, ell(p, c * V3(1.18, 1, 1.18) + V3(0, -.015, 0), V3(.028, .034, .028)), .010)
    s = np.abs(np.sin(a * 2.0 + .0))
    d = smin(d, np.maximum(np.abs(y - .64 + .12 * s) - .035, np.abs(r - .215) - .040) - .004 * np.sin(a * 40), .010)
    return d


FEST = ((V3(.105, .15, -.16), V3(.10, .045, -.05)), (V3(-.100, .14, -.17), V3(-.14, .045, -.20)))
_LAT = lambda p: _laternenfuss(p)


def _laternenfuss(p):
    """umwundener Pfeilerstumpf mit profiliertem Kopf, auf dem die Hoflaterne steht"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, z)
    d = np.maximum(r - np.interp(y, [0, .55, .60, .66, .70, .76, .84, .86, .92], [.075, .062, .062, .095, .095, .064, .070, .112, .112]) + .007 * np.cos(np.arctan2(x, z) * 10) * (y > .74) * (y < .85), np.maximum(-y, y - .92)) * .8
    s = np.sin(np.arctan2(x, z) + y * 11)
    return smin(d, np.maximum(r - .092 - .014 * s, np.maximum(.16 - y, y - .56)) * .8, .02)


def _felsen(p):
    return np.maximum(ell(p, V3(0, -.05, .0), V3(.50, .16, .27)) - .014 * np.sin(p[:, 0] * 25) * np.sin(p[:, 2] * 27 + 1), -p[:, 1])


def _sitzstein(p):
    return np.maximum(ell(p, V3(0, .06, 0), V3(.155, .145, .135)) - .010 * np.sin(p[:, 0] * 40) * np.sin(p[:, 1] * 37) * np.sin(p[:, 2] * 41), .02 - p[:, 1])


_STEHT = Kind(91, 1, armr=(V3(.150, .60, -.09), V3(.215, .62, -.15)), arml=(V3(-.150, .55, -.08), V3(.08, .53, -.19)), neig=.02, dreh=.35, platte=False)
_SITZT = Kind(92, -1, armr=(V3(.170, .53, .02), V3(.215, .40, .02)), arml=(V3(-.155, .66, -.05), V3(-.12, .80, -.08)), neig=.30, dreh=-.45, beine=((V3(.105, .345, -.19), V3(.16, .19, -.10)), (V3(-.05, .335, -.20), V3(-.02, .165, -.24))), platte=False)
PAAR = Gruppe([(_STEHT, (.165, .055, -.03), .55, .88), (_SITZT, (-.165, -.09, -.10), -.30, .82), (R_((-.14, -.01, -.14), (.14, .94, .14), _laternenfuss), (-.02, .05, .06), 0, 1), (R_((-.56, -.02, -.32), (.56, .14, .32), _felsen), (0, 0, 0), 0, 1), (R_((-.18, -.02, -.16), (.18, .22, .16), _sitzstein), (-.18, .0, -.02), .2, 1)], platte=(.46, .03, .26))
_LIEGT = Kind(93, 1, armr=(V3(.185, .54, .03), V3(.245, .40, -.02)), arml=(V3(-.17, .58, -.06), V3(-.06, .66, -.14)), neig=.05, dreh=-.55, beine=((V3(.09, .36, -.20), V3(.05, .20, -.17)), (V3(-.07, .335, -.21), V3(-.15, .17, -.22))), umhang=True, platte=False)
SITZ = Gruppe([(_LIEGT, (.0, -.12, .02), -.30, .98), (R_((-.18, -.02, -.16), (.18, .22, .16), _sitzstein), (.0, .06, .05), .4, 1.15), (R_((-.56, -.02, -.32), (.56, .14, .32), _felsen), (0, 0, 0), 0, 1)], platte=(.50, .03, .26))


def _herme(p):
    """Doppelherme: zwei bärtige Oberkörper halten gemeinsam ein Gefäß über den Köpfen, unten zusammengewachsener Pfeilerschaft; 1 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    t = np.clip(y / .46, 0, 1)
    d = np.maximum(np.maximum(np.abs(m[:, 0] - .085) - .048 - .022 * t, np.abs(z + .10) - .06 - .02 * t), np.maximum(-y, y - .46)) * .85
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .19, np.abs(z + .10) - .11), np.abs(y - .02) - .022))
    for sx in (-1, 1):
        q = rot_y(p - V3(sx * .095, .46, -.11), sx * .35)
        k = ell(q, V3(0, .06, 0), V3(.075, .080, .058))
        k = smin(k, ell(q, V3(0, .17, -.004), V3(.082, .085, .060)), .04)
        k = smin(k, kapsel(q, V3(-.075, .215, .0), V3(.075, .215, .0), .032, .032), .03)
        k = smin(k, _haupt(q, V3(0, .315, -.018), .10, sx * .2, -sx * .12, 'euripides' if sx > 0 else 'nymphe', sx + 2, 1.12), .012)
        h1, h2 = V3(.10 * sx, .25, -.03), V3(-.06 * sx, .30, -.05)
        k = smin(k, kapsel(q, V3(sx * .080, .215, 0), h1 + V3(sx * .01, -.09, -.03), .030, .024), .015)
        k = smin(k, kapsel(q, h1 + V3(sx * .01, -.09, -.03), V3(-sx * .02, .20, -.10), .024, .017), .012)
        k = smin(k, kapsel(q, V3(-sx * .080, .215, 0), V3(-sx * .085, .36, -.02), .029, .021), .015)
        w = np.maximum(np.abs(q[:, 1] - .015) - .055, np.hypot(q[:, 0] / 1.25, q[:, 2]) - .070 - .008 * grat(q[:, 0] * 45 + q[:, 1] * 30)) * .8
        d = smin(d, smin(k, w, .015), .012)
    r = np.hypot(x, z + .11)
    v = np.maximum(r - np.interp(y, [.80, .84, .90, .93, .95], [.030, .050, .062, .050, .066]), np.maximum(.80 - y, y - .95)) * .8
    return smin(d, v, .008)


def _wappen(p):
    """Wappenkartusche mit Königskrone auf der Attika des Westhofs: 4,6 breit, 3,95 hoch, Nullpunkt unten Mitte"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    b = np.interp(y, [.50, .62, .95, 1.5, 2.1, 2.45, 2.55], [.10, .42, .62, .66, .60, .66, .50])
    w = .10 * (x * x + (y - 1.5) ** 2)
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(.50 - y, y - 2.55)) * .7, np.abs(z + .20) - .17 + w)
    # Feldteilung und Löwen als flaches Relief, Herzschild in der Mitte
    teil = np.minimum(np.abs(x), np.abs(y - 1.55)) - .012
    d = np.maximum(d, -np.maximum(teil, -z - .36 - .02 + w) - .012)
    for sx, sy, s in ((-1, 1, 3), (1, 1, 5), (-1, -1, 7), (1, -1, 9)):
        c = V3(sx * .31, 1.55 + sy * .42, -.355)
        q = p - c
        k = np.maximum(np.hypot(q[:, 0] + .05 * np.sin(q[:, 1] * 16 + s), q[:, 1] * .62) - .13 - .035 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 5 + s), np.abs(q[:, 2]) - .045)
        d = smin(d, k * .7, .012)
    h = np.maximum(np.maximum(np.abs(x) - .17, np.abs(y - 1.55) - .24) * .9, np.abs(z + .36) - .05)
    d = smin(d, h, .01)
    d = smin(d, _platt(p, (np.hypot(x / .95, (y - 1.5) / 1.15) - 1) * .9, -.13), .02)
    for A, r0, r1 in ((glatt([(.0, .44), (.30, .42), (.62, .58), (.84, .92), (.82, 1.30), (.62, 1.34), (.66, 1.12)]), .095, .050),
                      (glatt([(.64, 1.36), (.80, 1.62), (.86, 1.98), (.74, 2.26), (.58, 2.18), (.66, 2.02)]), .090, .048),
                      (glatt([(.62, 2.30), (.50, 2.66), (.30, 2.86), (.20, 2.76), (.30, 2.64)]), .085, .045)):
        d = smin(d, linie(m, A, r0, r1, -.26) - .008 * grat(m[:, 1] * 26), .025)
    for a, e, g in (((.80, .80), (1.16, .62), .13), ((.86, 1.10), (1.24, 1.10), .13), ((.84, 1.60), (1.22, 1.78), .12), ((.84, 1.90), (1.36, 2.36), .13), ((.80, 2.02), (1.12, 2.52), .11), ((.60, .56), (.86, .26), .12), ((.52, 2.56), (.82, 2.70), .10)):
        d = smin(d, blatt(m, a, e, g, -.20, .05, 6), .015)
    d = smin(d, blattwerk(p, (0, .46), .42, -PI / 2, 7, -.22), .02)
    d = smin(d, blattwerk(p, (0, 2.62), .30, PI / 2, 7, -.26), .02)
    P = glatt([(.98, 1.70), (1.30, 1.30), (1.62, 1.18), (1.92, 1.36), (2.16, 1.34), (2.20, .92)])
    d = smin(d, _teil(np.full(len(p), 9.0), m, (.8, .6, -.45), (2.42, 2.0, .05), lambda s: traube(s, P, .17, 71, -.16), .01), .015)
    # Bügelkrone
    r = np.hypot(x, z + .22)
    a = np.arctan2(x, -(z + .22))
    k = np.maximum(np.abs(r - .30 - .10 * np.clip((y - 2.95) / .4, 0, 1)) - .035, np.abs(y - 3.02) - .10) * .85
    k = np.minimum(k, np.maximum(np.abs(r - .33) - .03, np.maximum(3.08 - y, y - 3.40 + .20 * np.abs(np.sin(a * 2.5)))) * .7)
    for i in range(5):
        w_ = i * PI * .4
        for u in np.linspace(.1, 1, 5):
            k = smin(k, np.linalg.norm(p - V3(.36 * math.sin(w_) * math.cos(u * 1.5), 3.25 + .42 * math.sin(u * 1.5), -.22 - .36 * math.cos(w_) * math.cos(u * 1.5)), axis=1) - .055, .02)
    k = smin(k, ell(p, V3(0, 3.74, -.22), V3(.09, .09, .09)), .01)
    k = np.minimum(k, np.maximum(np.minimum(np.abs(x) - .025, np.abs(y - 3.88) - .025), np.maximum(np.hypot(x, y - 3.88) - .10, np.abs(z + .22) - .03)))
    k = smin(k, ell(p, V3(0, 3.20, -.22), V3(.27, .30, .27)), .02)
    return np.maximum(np.minimum(d, k), z - .02)


# ---------------------------------------------------------------- Attika der Hofseite
_HEBT = Kind(95, 1, armr=(V3(.175, .70, -.03), V3(.120, .855, -.06)), arml=(V3(-.165, .72, -.05), V3(-.290, .770, -.08)), neig=.12, dreh=.25, roll=.15, beine=((V3(.062, .205, -.045), V3(.050, .045, .030)), (V3(-.070, .225, -.080), V3(-.030, .060, .020))), umhang=False, platte=False)
_HOCKT = Kind(96, -1, armr=(V3(.165, .560, -.03), V3(.235, .500, -.07)), arml=(V3(-.165, .580, -.04), V3(-.260, .540, -.09)), neig=.15, dreh=-.15, beine=((V3(.080, .345, -.19), V3(.085, .130, -.205)), (V3(-.065, .350, -.19), V3(-.060, .140, -.225))), platte=False)
_GEHAENGE = (([(.42, 3.36), (.54, 2.98), (.64, 2.60), (.78, 2.34), (.90, 2.27)], 101), ([(1.02, 1.18), (1.16, .92), (1.38, .78), (1.62, .78)], 102), ([(2.20, .78), (2.32, .58), (2.32, .30), (2.26, .04)], 103))


def _giebelkinder(p):
    """linke Hälfte der Gruppe am Ochsenauge in Metern: oben ein Putto mit dem Gehänge der Vase, unten ein sitzendes; x zählt von der Fenstermitte"""
    d = np.full(len(p), 9.0)
    for f, o, a, s in ((_HEBT, V3(1.10, 1.10, -.06), -.25, 1.44), (_HOCKT, V3(1.92, -.10, .02), .15, 1.36)):
        d = _teil(d, p, V3(*o) + V3(-.62, .0, -.55), V3(*o) + V3(.62, 1.55, .45), lambda q: f(rot_y(q - o, a) / s) * s, .01)
    for P, seed in _GEHAENGE:
        A = np.array(P)
        d = _teil(d, p, (*(A.min(0) - .2), -.42), (*(A.max(0) + .2), .10), lambda q: traube(q, P, .185, seed, -.15, 1.25), .02)
    d = smin(d, np.maximum(np.maximum(np.abs(p[:, 0] - 1.92) - .30, np.abs(p[:, 1] - .16) - .17), np.abs(p[:, 2] - .02) - .20), .02)
    return d


def _schild(p, c, rx, ry, neig=0.0):
    """gewölbter Prunkschild mit Randwulst und Rocailleknauf"""
    q = rot_z(p - V3(*c), neig)
    e = np.hypot(q[:, 0] / rx, q[:, 1] / ry)
    z = q[:, 2] + .055 * np.clip(1 - e * e, 0, 1)
    d = np.maximum((e - 1) * min(rx, ry), np.abs(z) - .018)
    d = smin(d, np.hypot((e - .94) * min(rx, ry), z + .006) - .020, .008)
    b = np.arctan2(q[:, 1], q[:, 0])
    return smin(d, np.maximum((e - .52 - .10 * np.sin(b * 5 + 1.2)) * min(rx, ry) * .7, np.abs(z + .014) - .016), .01)


def _helmbusch(p):
    """Federkamm auf dem Helm der sitzenden Figuren"""
    a = np.arctan2(p[:, 1] - .925, p[:, 2] - .030)
    r = np.hypot(p[:, 1] - .925, p[:, 2] - .030)
    return np.maximum(np.maximum(np.abs(r - .108 - .010 * np.sin(a * 9)) - .026, np.abs(p[:, 0]) - .018), np.maximum(-(p[:, 1] - .925) - .55 * np.maximum(0, p[:, 2] - .05), -.02 - p[:, 2] - .04)) * .8


_KRIEGER = Sitzfigur(97, nackt=True, haar='helm', frau=False, neig=.10, dreh=-.35, armr=(V3(.215, .600, -.05), V3(.300, .500, -.16)), arml=(V3(-.215, .610, -.02), V3(-.250, .640, -.150)), knie=(.0, .04))
_GOETTIN = Sitzfigur(98, haar='helm', frau=True, neig=.05, dreh=.20, armr=(V3(.235, .640, -.03), V3(.175, .800, -.130)), arml=(V3(-.205, .590, -.05), V3(-.220, .500, -.170)))


def _marszier(p):
    """Beiwerk des Mars: hoher Ovalschild, Schwert, Mantel über Schulter und Schildrand"""
    d = _schild(p, (-.235, .335, -.155), .185, .325, -.05)
    k = kapsel(p, V3(.305, .555, -.175), V3(.215, .165, -.225), .016, .020)
    k = np.minimum(k, kapsel(p, V3(.345, .470, -.170), V3(.235, .492, -.200), .013, .013))
    d = np.minimum(d, smin(k, ell(p, V3(.309, .575, -.172), V3(.022, .022, .022)), .008))
    f = grat(p[:, 1] * 60 + 50 * p[:, 0] + 9 * p[:, 2]) * .007
    for a, b, r0, r1 in ((V3(.13, .745, .02), V3(-.12, .770, .03), .060, .070), (V3(-.12, .770, .03), V3(-.30, .640, -.05), .072, .066), (V3(-.30, .640, -.05), V3(-.385, .400, -.09), .066, .050), (V3(-.385, .40, -.09), V3(-.33, .08, -.06), .050, .070)):
        d = smin(d, (kapsel(p, a, b, r0, r1) - f) * .85, .025)
    return np.minimum(d, _helmbusch(p))


def _minervazier(p):
    """Beiwerk der Minerva: Schild mit übergeworfenem Tuch auf ihrem Knie, Eule"""
    d = _schild(p, (-.350, .300, -.120), .125, .265, .10)
    f = grat(p[:, 0] * 95 + 7 * p[:, 1]) * .008
    t = np.maximum(np.maximum(np.abs(p[:, 0] + .245) - .095, np.abs(p[:, 1] - .340) - .135), np.abs(p[:, 2] + .225 + .10 * (.47 - p[:, 1])) - .035) - f
    d = smin(d, t * .8, .02)
    d = smin(d, kapsel(p, V3(-.16, .475, -.20), V3(-.33, .465, -.17), .040, .034) - f * .6, .03)
    f2 = grat(p[:, 1] * 55 + 45 * p[:, 0]) * .007
    for a, b, r0, r1 in ((V3(.12, .77, .03), V3(.22, .60, .03), .055, .065), (V3(.22, .60, .03), V3(.25, .20, .02), .065, .085)):
        d = smin(d, (kapsel(p, a, b, r0, r1) - f2) * .85, .03)
    return np.minimum(d, _helmbusch(p))


# ---------------------------------------------------------------- Einfriedung der Höfe
def _eisenlaub(p):
    """Blattbüschel am Gitter: fünf gelappte Blätter nach unten und zur Seite, vorn eine Rosette"""
    d = np.full(len(p), 9.0)
    m = _m(p)
    for a, e, b in (((.02, .06), (.20, .16), .055), ((.02, .02), (.24, .0), .060), ((.02, -.02), (.17, -.17), .055), ((.0, -.02), (.0, -.26), .060)):
        d = smin(d, blatt(m, a, e, b, -.02, .022, 5), .006)
    d = smin(d, np.hypot(np.hypot(p[:, 0], p[:, 1]) - .045, p[:, 2] + .035) - .014, .008)
    return smin(d, ell(p, V3(0, 0, -.045), V3(.026, .026, .020)), .004)


def _eisenkrone(p):
    """Bekrönung des Gittermittelstücks: Muschelfächer, Seitenblätter und Spitze"""
    d = np.full(len(p), 9.0)
    m = _m(p)
    for w in (0.0, .42, .84, 1.22):
        d = smin(d, blatt(m, (.01, .02), (.01 + .21 * math.sin(w), .02 + (.27 - .05 * w) * math.cos(w)), .040, -.02, .020, 4), .006)
    d = smin(d, blatt(m, (.03, -.01), (.25, -.06), .045, -.02, .018, 5), .006)
    d = smin(d, linie(m, spirale(.13, .02, .055, 0, 1.1, 1), .012, .008, -.02), .006)
    d = smin(d, kapsel(p, V3(0, .24, -.01), V3(0, .40, -.01), .014, .004), .006)
    return smin(d, ell(p, V3(0, .02, -.03), V3(.040, .040, .026)), .006)


def _felswand(p, seed):
    """schräg geschichteter Tuffstein: Zellmuster aus gekippten Platten"""
    rng = np.random.default_rng(seed)
    d = np.full(len(p), 9.0)
    for i in range(46):
        s = rng.uniform(-1.05, 2.5)
        hoch = np.interp(s, [-1.05, -.8, .0, .75, 1.1, 1.8, 2.5], [1.75, 1.95, .62, 1.90, 1.45, .95, .30])
        y = rng.uniform(.05, max(.12, hoch))
        t = .12 + .30 * (1 - y / max(.3, hoch)) + .10 * rng.uniform()
        q = rot_z(p - V3(-s, y, -t * .8), rng.uniform(-.9, -.3) if s > .4 else rng.uniform(.2, .8))
        g = V3(rng.uniform(.10, .22), rng.uniform(.16, .34), rng.uniform(.10, .18))
        e = np.max(np.abs(q) / g, 1) * .55 + np.linalg.norm(q / g, axis=1) * .45
        d = smin(d, (e - 1) * g.min() * .8 - .012 * grat(q[:, 0] * 46 + q[:, 1] * 9 + i), .025)
    return d


_TRITON = Kind(107, 1, armr=(V3(.20, .60, -.10), V3(.26, .50, -.22)), arml=(V3(-.18, .62, -.10), V3(-.24, .74, -.20)), neig=.30, dreh=.3, roll=.2, beine=((V3(.10, .30, -.16), V3(.20, .16, -.10)), (V3(-.06, .28, -.17), V3(.06, .10, -.16))), platte=False)


def _grotte(p):
    """Grottenbrunnen in Metern: rechts und links Tuffstein, dazwischen Muschelschale, Triton mit Delphin, unten die dunkle Höhle; x zählt nach links"""
    d = _felswand(p, 21)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    a = np.arctan2(np.abs(x + .05), np.maximum(1e-3, 1.38 - y))
    r = np.hypot(x + .05, (y - 1.38) * 1.5)
    mu = np.maximum(np.abs(z + .30 + .22 * np.clip(1 - r / .62, 0, 1) ** .5 * -1) - .045 - .012 * np.cos(a * 16), np.maximum(r - .62 - .02 * np.cos(a * 16), y - 1.40)) * .6
    d = smin(d, mu, .03)
    d = _teil(d, p, (-.75, 1.25, -.70), (.65, 2.45, .10), lambda q: _TRITON((q - V3(-.05, 1.22, -.26)) / 1.12) * 1.12, .03)
    k = kapsel(p, V3(.34, 1.50, -.30), V3(.46, 1.80, -.26), .13, .10)
    for A, B, r0, r1 in (((.46, 1.80, -.26), (.36, 2.08, -.22), .10, .06), ((.36, 2.08, -.22), (.18, 2.22, -.20), .06, .035), ((.34, 1.50, -.30), (.24, 1.44, -.42), .11, .05)):
        k = smin(k, kapsel(p, V3(*A), V3(*B), r0, r1), .05)
    d = smin(d, k - .006 * grat(y * 60 + x * 20), .03)
    for s in (-1, 1):                                              # Muschelreihe unter der Schale
        for i in range(3):
            c = V3(-.05 + s * (.16 + .20 * i), 1.02 - .05 * i, -.40 + .05 * i)
            w = np.arctan2(p[:, 0] - c[0], -(p[:, 1] - c[1]))
            q = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
            d = smin(d, np.maximum(np.maximum(q - .115 - .008 * np.cos(w * 11), np.abs(z - c[2] - .25 * q) - .025), y - c[1] - .03) * .7, .012)
    hoehle = np.maximum(np.maximum(np.hypot((x + .05) / 1.25, (y - .35)) - .40, -.05 - y), z + .02)
    return np.maximum(np.maximum(d, -hoehle), z - .06)


FIG = {
    'ta_eisenlaub': R_((-.30, -.30, -.08), (.30, .24, .04), _eisenlaub), 'ta_eisenkrone': R_((-.30, -.12, -.08), (.30, .42, .04), _eisenkrone),
    'ta_grotte': R_((-2.75, -.02, -.95), (1.35, 2.55, .08), _grotte), 'ta_grotte_r': _spiegel(R_((-2.75, -.02, -.95), (1.35, 2.55, .08), _grotte)),
    'ta_giebel': R_((.20, -.02, -.52), (2.62, 3.58, .40), _giebelkinder), 'ta_giebel_r': _spiegel(R_((.20, -.02, -.52), (2.62, 3.58, .40), _giebelkinder)),
    'ta_mars': Gruppe([(_KRIEGER, (.02, .03, .02), .35, 1.0), (R_((-.48, -.01, -.30), (.38, 1.10, .20), _marszier), (.02, .03, .02), 0, 1)], platte=(.36, .04, .28)),
    'ta_minerva': Gruppe([(_GOETTIN, (.04, .03, .02), .10, 1.0), (R_((-.52, -.01, -.34), (.38, 1.10, .20), _minervazier), (.04, .03, .02), 0, 1)], platte=(.36, .04, .28)),
    'ta_wappen': R_((-2.42, -.02, -.66), (2.42, 4.02, .05), _wappen),
    'ta_konsole': R_((-.24, -.03, -.36), (.24, .84, .03), _konsole(False)), 'ta_kopfkons': R_((-.26, -.03, -.46), (.26, .84, .03), _konsole(True)),
    'ta_frieztuch': R_((-.47, -.40, -.13), (.47, .05, .03), _frieztuch),
    'ta_ranke': R_((-.84, -.12, -.14), (.84, .48, .03), _ranke), 'ta_baldachin': R_((-1.18, -.28, -.42), (1.18, .74, .03), _baldachin),
    'ta_maske_a': R_((-.60, -.06, -.36), (.60, .64, .03), _maske(0)), 'ta_maske_b': R_((-.60, -.06, -.36), (.60, .64, .03), _maske(1)),
    'ta_kart': R_((-.70, -.10, -.18), (.70, .92, .03), _kart_bogen), 'ta_kart_muschel': R_((-.72, -.08, -.26), (.72, 1.14, .03), _kart_muschel), 'ta_kart_portal': R_((-.70, -.10, -.34), (.70, 1.16, .03), _kart_portal),
    'ta_blumen': R_((-.29, -.02, -.16), (.29, 1.74, .03), _blumentafel), 'ta_schild': R_((-.29, -.02, -.15), (.29, 1.74, .03), _schildtafel), 'ta_rund': R_((-.50, -.02, -.17), (.50, 1.32, .03), _rundtafel),
    'ta_feston_t': R_((-.50, -.36, -.11), (.50, .06, .03), _feston(True)), 'ta_feston_b': R_((-.50, -.36, -.11), (.50, .08, .03), _feston(False)),
    'ta_glocke': R_((-.12, -.24, -.09), (.12, .02, .03), _glocke), 'ta_rose': R_((-.15, -.26, -.12), (.15, .04, .03), _rosenknopf),
    'ta_wein': R_((-.04, -.70, -.13), (1.10, .04, .03), _rankentafel), 'ta_muschel': R_((-.54, -.03, -.12), (.54, .28, .03), _haubenmuschel),
    'ta_strauss': R_((-.27, -.01, -.27), (.27, .97, .27), _strauss), 'ta_vase': R_((-.30, -.01, -.30), (.30, 1.13, .30), _portalvase),
    'ta_paar': PAAR, 'ta_paar_r': _spiegel(PAAR), 'ta_sitz': SITZ, 'ta_sitz_r': _spiegel(SITZ), 'ta_herme': R_((-.24, -.01, -.24), (.24, .97, .03), _herme),
}
