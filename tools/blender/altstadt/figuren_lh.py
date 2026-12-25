"""Bauplastik des Landhauses: Giebelrelief mit Palmzweigen, Muscheln über den Fenstern, Festons der Bogenfenster, Vasen auf Attika und Portal.

Abstandsfunktionen wie in figuren.py: Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0. Alle Maße in Metern.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, grat
from figuren_nm import linie, spirale, blattwerk, R_
from figuren_co import bogen, glatt, blatt, traube, laub
from figuren_ku import _teil

PI = math.pi
_spieg = lambda p: np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)


def _akanthus(d, m, A, r0, r1, l, b, seed, z=-.060):
    """Ranke mit dichtem Akanthuslaub: Stängel A, beidseits breite, übereinanderliegende Blätter"""
    lo, hi = np.min(A, 0) - l * 1.1, np.max(A, 0) + l * 1.1
    return _teil(d, m, (lo[0], lo[1], -.24), (hi[0], hi[1], .02), lambda s: np.minimum(np.minimum(linie(s, A, r0, r1, z - .01), laub(s, A, l, b, seed, z)), laub(s, A, l * .72, b * .85, seed + 1, z - .030, seiten=(-1, 1))), .012)


def _giebel(p):
    """Blumengehänge unter dem Rundfenster, Akanthusranken und Palmzweige zu beiden Seiten; 4,1 breit, 1,6 hoch, Nullpunkt Fenstermitte"""
    m = _spieg(p)
    # Gehänge: von den Aufhängern neben dem Fenster in weitem Bogen unter dem Rahmen durch, zwei Lagen Blüten und Laub
    P = glatt([(1.02, .52), (.96, .18), (.80, -.28), (.52, -.66), (.18, -.90), (.0, -.94)])
    d = _teil(np.full(len(p), 9.0), m, (-.12, -1.10, -.26), (1.22, .70, .02), lambda s: smin(np.minimum(traube(s, P, .125, 201, -.085), traube(s, P, .100, 206, -.050)), laub(s, P, .20, .062, 207, -.030), .008), .01)
    d = _teil(d, m, (.76, .30, -.24), (1.34, .78, .02), lambda s: np.minimum(blattwerk(s, (1.02, .54), .20, PI / 2, 7, -.08), np.minimum(blatt(s, (1.04, .56), (1.28, .70), .07, -.06), blatt(s, (1.0, .56), (.82, .72), .06, -.06))), .01)
    # Akanthusstängel: laufen vom Feston nach außen und rollen sich ein
    d = _akanthus(d, m, glatt([(.10, -1.02), (.50, -.98), (.86, -.74), (1.22, -.58), (1.52, -.64), (1.74, -.84)]), .055, .030, .27, .070, 231)
    d = _akanthus(d, m, glatt([(.98, -.62), (1.16, -.30), (1.36, .00), (1.60, .11), (1.77, .0), (1.70, -.15), (1.58, -.10)]), .050, .026, .26, .070, 233)
    d = _akanthus(d, m, glatt([(1.10, -.48), (1.38, -.32), (1.60, -.36), (1.66, -.50), (1.56, -.52)]), .036, .022, .19, .055, 235)
    for a, e, b in (((1.02, -.50), (1.16, .02), .085), ((1.16, -.30), (1.12, .22), .080), ((1.26, -.14), (1.38, .32), .080), ((1.42, .04), (1.60, .34), .070), ((1.52, .10), (1.92, .20), .066)):
        d = _teil(d, m, (.9, -.7, -.24), (2.05, .45, .02), lambda s, a=a, e=e, b=b: blatt(s, a, e, b, -.085, .030, 6), .010)
    # Blütenschnur, die außen über das Gesims hängt
    Q = glatt([(1.26, -.60), (1.56, -.72), (1.82, -.88), (2.02, -1.04)])
    d = _teil(d, m, (1.12, -1.18, -.24), (2.16, -.42, .02), lambda s: np.minimum(traube(s, Q, .105, 202, -.090), laub(s, Q, .15, .045, 208, -.05)), .01)
    d = _teil(d, p, (-.26, -1.14, -.24), (.26, -.72, .02), lambda s: blattwerk(s, (0, -.98), .22, PI / 2, 7, -.10), .012)
    return np.maximum(np.maximum(d, p[:, 2] - .02), -1.06 - p[:, 1])


def _muschel(p):
    """Muschel in einer Kartusche aus Rollwerk, nach beiden Seiten fallende Blattschnüre; 1,8 breit, 0,66 hoch, Nullpunkt unten Mitte"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _spieg(p)
    a, r = np.arctan2(x, y - .13), np.hypot(x * .92, y - .13)
    w = np.cos(a * 11)
    s = np.maximum(np.maximum(r - .330 * (1 + .055 * w), .10 - y) * .8, np.abs(z + .030 - .16 * r) - .030 - .020 * w * np.clip(r / .33, 0, 1))
    d = smin(s, np.maximum(np.abs(np.hypot(x / 1.1, y - .10) - .075) - .022, np.abs(z + .06) - .040), .010)                 # Schloss der Muschel
    # Rollwerk: zwei C-Voluten fassen die Muschel ein
    for A, r0, r1 in ((glatt([(.02, -.02), (.16, .0), (.30, .07), (.37, .19), (.33, .30), (.25, .29), (.25, .22), (.30, .21)]), .036, .020),
                      (glatt([(.46, .40), (.37, .47), (.26, .47), (.12, .56), (.0, .60)]), .020, .034)):
        d = smin(d, linie(m, A, r0, r1, -.055) - .003 * grat(m[:, 1] * 70), .010)
    d = _teil(d, p, (-.20, .44, -.2), (.20, .72, .02), lambda s: blattwerk(s, (0, .55), .125, PI / 2, 5, -.07), .008)
    d = _teil(d, p, (-.20, -.16, -.2), (.20, .08, .02), lambda s: blattwerk(s, (0, .01), .115, -PI / 2, 5, -.07), .008)
    for A, E, b in (((.34, .30), (.52, .42), .045), ((.36, .22), (.56, .30), .045)):
        d = smin(d, blatt(m, A, E, b, -.05), .008)
    P = glatt([(.36, .16), (.48, .09), (.62, .12), (.76, .04), (.88, .03)])
    d = _teil(d, m, (.28, -.12, -.16), (1.0, .34, .02), lambda s: np.minimum(np.minimum(laub(s, P, .125, .040, 211, -.035, n=13), traube(s, P, .045, 212, -.055)), linie(s, P, .018, .012, -.035)), .006)
    return np.maximum(d, z - .015)


def _festbogen(r):
    """zwei Lorbeerfestons, die vom Schlussstein aus der Archivolte folgen; r = Halbmesser der Gehängelinie, Nullpunkt Bogenmitte"""
    def f(p):
        m = _spieg(p)
        d = np.full(len(p), 9.0)
        A = [(r * math.cos(w), r * math.sin(w) + .03 * math.sin((w - .35) / 1.1 * PI)) for w in np.linspace(1.44, .30, 15)]
        d = _teil(d, m, (.0, .1, -.16), (r + .16, r + .20, .02), lambda s: np.minimum(laub(s, A, .115, .034, 221, -.045, n=19), traube(s, A, .058, 222, -.05)), .006)
        d = smin(d, linie(m, [A[-1], (A[-1][0] + .01, A[-1][1] - .16)], .030, .012, -.04), .01)
        # Blattwerk am Schlussstein
        for y, k, w in ((r + .16, .13, PI / 2), (r + .02, .11, -PI / 2), (r + .08, .10, 0)):
            d = smin(d, blattwerk(p if w else m, (0, y), k, w, 5, -.10), .008)
        d = smin(d, ell(p, V3(0, r + .08, -.13), V3(.045, .055, .045)), .008)
        return np.maximum(d, p[:, 2] - .015)
    return f


def _dreh(p, P):
    """Drehkörper aus einem Halbmesserprofil [(y, r)]"""
    P = np.array(P, float)
    h = np.hypot(p[:, 0], p[:, 2])
    r = np.interp(p[:, 1], P[:, 0], P[:, 1])
    return np.maximum((h - r) * .72, np.maximum(P[0, 0] - p[:, 1], p[:, 1] - P[-1, 0]))


def _vase_attika(p):
    """bauchige Deckelvase mit umgelegtem Tuch, 1,95 hoch, Fuß im Nullpunkt"""
    d = _dreh(p, [(0, .25), (.07, .25), (.08, .20), (.14, .14), (.24, .10), (.30, .125), (.33, .125), (.36, .10), (.44, .17), (.62, .25), (.85, .325), (1.05, .36), (1.14, .345), (1.20, .29), (1.25, .25), (1.27, .29), (1.33, .30), (1.36, .25), (1.44, .19), (1.52, .165), (1.55, .19), (1.60, .19), (1.63, .13), (1.70, .105), (1.78, .12), (1.86, .10), (1.93, .04), (1.95, .0)])
    a, h = np.arctan2(p[:, 0], -p[:, 2]), np.hypot(p[:, 0], p[:, 2])
    d = d - .008 * np.maximum(0, np.cos(a * 12)) * ((p[:, 1] > .44) & (p[:, 1] < .80)) - .004 * np.maximum(0, np.cos(a * 16)) * (p[:, 1] > 1.40) * (p[:, 1] < 1.52)
    # Tuchgehänge zwischen vier Knoten
    b = (a + PI / 4) % (PI / 2) - PI / 4
    yb = 1.03 - .26 * np.cos(b * 2)
    rr = np.interp(p[:, 1], [.5, .85, 1.05, 1.14], [.20, .325, .36, .345])
    fal = .022 * np.cos((p[:, 1] - yb) * 62 + 6 * np.abs(b))
    d = smin(d, np.maximum(np.abs(p[:, 1] - yb) - .10 * np.cos(b * 1.4), np.abs(h - rr - .02) - .040 - fal) * .7, .012)
    for i in range(4):
        w = PI / 4 + i * PI / 2
        c = V3(.37 * math.sin(w), 1.08, -.37 * math.cos(w))
        d = smin(d, np.minimum(ell(p, c, V3(.062, .062, .062)), kapsel(p, c, c + V3(.03 * math.sin(w), -.34, -.03 * math.cos(w)), .040, .060)) - .008 * np.sin(np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2]) * 6), .012)
    return d


def _vase_portal(p):
    """Flammenvase mit Mäanderband und Widderköpfen als Henkel, 1,68 hoch, Fuß im Nullpunkt"""
    d = _dreh(p, [(0, .20), (.06, .20), (.07, .155), (.13, .11), (.19, .13), (.22, .10), (.26, .11), (.36, .20), (.52, .265), (.68, .285), (.74, .285), (.75, .305), (.79, .305), (.80, .27), (.98, .275), (.99, .335), (1.04, .345), (1.07, .30), (1.12, .22), (1.18, .17), (1.20, .16)])
    a, y, h = np.arctan2(p[:, 0], -p[:, 2]), p[:, 1], np.hypot(p[:, 0], p[:, 2])
    d = d - .010 * np.maximum(0, np.cos(a * 14)) * ((y > .28) & (y < .62)) * .9
    u = (a * 14 / (2 * PI)) % 1
    band = ((np.abs(y - .935) < .012) & (u < .72)) | ((np.abs(y - .85) < .012) & (u > .28)) | ((np.abs(u - .28) < .06) & (np.abs(y - .89) < .05)) | ((np.abs(u - .72) < .06) & (np.abs(y - .89) < .05))
    d = d - .012 * band
    m = _spieg(p)
    # Widderköpfe: Schädel, Schnauze, gerollte Hörner
    d = smin(d, ell(m, V3(.36, .90, -.0), V3(.075, .070, .065)), .02)
    d = smin(d, kapsel(m, V3(.40, .90, .0), V3(.47, .80, .0), .050, .030), .015)
    for q in (-1, 1):
        t = np.linspace(0, 1, 10)
        A = [V3(.355 + .075 * math.cos(2.2 - 4.6 * k), .895 + .085 * math.sin(2.2 - 4.6 * k) * (1 - .3 * k), q * (.055 + .04 * k)) for k in t]
        for i in range(9):
            d = smin(d, kapsel(m, A[i], A[i + 1], .030 - .017 * t[i], .030 - .017 * t[i + 1]), .004)
    # Flammen
    rng = np.random.default_rng(9)
    for i in range(9):
        w = i * 2.4
        r = .02 + .10 * (i % 3) / 2
        A, L = V3(r * math.sin(w), 1.12, -r * math.cos(w)), rng.uniform(.26, .50) * (1.15 - r * 3)
        B = A + V3(.07 * math.cos(w * 1.7), L * .55, .07 * math.sin(w * 1.3))
        C = A + V3(-.03 * math.cos(w), L, .05 * math.sin(w))
        d = smin(d, np.minimum(kapsel(p, A, B, .075, .050), kapsel(p, B, C, .050, .010)), .022)
    return d


FIG = {
    'lh_giebel': R_((-2.20, -1.10, -.32), (2.20, .82, .06), _giebel),
    'lh_muschel': R_((-1.02, -.16, -.20), (1.02, .74, .04), _muschel),
    'lh_bogen': R_((-1.24, .10, -.22), (1.24, 1.40, .04), _festbogen(1.02)),
    'lh_vase_a': R_((-.52, -.02, -.52), (.52, 1.98, .52), _vase_attika),
    'lh_vase_p': R_((-.56, -.02, -.42), (.56, 1.78, .42), _vase_portal),
}
