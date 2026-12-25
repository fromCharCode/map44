"""Bauplastik der Dreikönigskirche als Abstandsfelder: Giebelreliefs, Portalschild, Kartusche, Konsolen, die drei Könige und die Evangelisten.

Bauweise wie figuren_jp.py: Maße in Metern (stehende Figuren rund 1 hoch), Blick nach -z, +x liegt vom Betrachter aus links, die Wand liegt bei z = 0.
"""
import math
import numpy as np
from figuren import V3, smin, smax, kapsel, ell, kasten, rot_x, rot_y, rot_z, grat, Heiliger
from figuren_alt import kopf_
from figuren_nm import linie, spirale, blattwerk, R_
from figuren_co import glatt, blatt, traube, laub
from figuren_ku import _teil
from figuren_jp import Relief, _muschel, _platt, _m, _wedel

PI = math.pi


# ---------------------------------------------------------------- Bausteine
def feder(p, a, e, br, z, dick=.02):
    """einzelne Schwungfeder in der Ebene z: abgerundete Zunge mit Kiel"""
    a, e = np.array(a, float), np.array(e, float)
    t = e - a
    l = np.linalg.norm(t)
    t = t / l
    u = (p[:, 0] - a[0]) * t[0] + (p[:, 1] - a[1]) * t[1]
    v = -(p[:, 0] - a[0]) * t[1] + (p[:, 1] - a[1]) * t[0]
    k = np.clip(u, 0, l - br)
    d2 = np.hypot(u - k, v) - br * (.72 + .28 * np.clip(u / l * 2, 0, 1))
    return np.maximum(d2 * .9, np.abs(p[:, 2] - z + .35 * np.abs(v) - .05 * u / l) - dick)


def schwinge(p, B, w0, w1, l0, l1, z, n=11, br=.062, decken=True):
    """Flügel: Knochen B [(x, y)] vom Ansatz zur Spitze, Schwungfedern im Winkel w0 bis w1, davor kürzere Deckfedern"""
    B = np.array(B, float)
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))])
    c /= c[-1]
    d = np.full(len(p), 9.0)
    for k, (f, zz, m, b) in enumerate(((1.0, z, n, 1.0), (.62, z - .045, n, .95), (.34, z - .085, max(4, n - 2), .85)) if decken else ((1.0, z, n, 1.0),)):
        for i in range(m):
            t = (i + .5) / m
            a = np.array([np.interp(t, c, B[:, 0]), np.interp(t, c, B[:, 1])])
            w = w0 + (w1 - w0) * t
            l = (l0 + (l1 - l0) * t) * f
            e = a + l * np.array([math.cos(w), math.sin(w)])
            r = br * b * (1 + .15 * (i % 2))
            zi = zz - .010 * (i % 2)
            lo, hi = np.minimum(a, e) - r, np.maximum(a, e) + r
            d = _teil(d, p, (lo[0], lo[1], zi - .16), (hi[0], hi[1], zi + .10), lambda q, a=a, e=e, r=r, zi=zi: feder(q, a, e, r, zi), .006)
    K = [V3(x, y, z - .10) for x, y in B]
    for a, b in zip(K[:-1], K[1:]):
        d = smin(d, kapsel(p, a, b, .052, .045), .04)
    return d


def wolke(p, L, seed=0):
    """Wolkenbank aus Ballen L = [(x, y, z, r)] mit eingerollten Rändern"""
    d = np.full(len(p), 9.0)
    for i, (x, y, z, r) in enumerate(L):
        def f(q, x=x, y=y, z=z, r=r, i=i):
            h = np.hypot(q[:, 0] - x, (q[:, 1] - y) * 1.15)
            a = np.arctan2(q[:, 1] - y, q[:, 0] - x)
            return ell(q, V3(x, y, z), V3(r, r * .85, r * .62)) - .045 * r * np.sin(h / r * 9 + a + i)
        d = _teil(d, p, (x - r, y - r, z - r), (x + r, y + r, z + r), f, .05)
    return d


def cherub(p, c, g, neig=.1, dreh=0.0, roll=0.0, ph=0.0):
    """Engelskopf mit vollen Backen; g = Größe gegenüber einem lebensgroßen Kopf von .13"""
    q = (p - V3(*c)) / g
    d = kopf_(q, V3(0, 0, 0), neig, dreh, roll, 'locken', ph, 1.0, 1.0)
    h = rot_y(rot_x(rot_z(q, roll), neig), dreh)
    m = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    d = smin(d, ell(m, V3(.022, -.020, -.036), V3(.022, .022, .018)), .012)            # Backen
    d = smin(d, np.maximum(ell(h, V3(0, .020, .014), V3(.064, .066, .062)), -(h[:, 2] + .030)) - .007 * np.sin(h[:, 0] * 105 + ph) * np.sin(h[:, 1] * 95 + ph) * np.sin(h[:, 2] * 90), .008)
    return d * g


# ---------------------------------------------------------------- Ostgiebel
def _ostgrund(p):
    """Wolken, großer Cherub mit ausgebreiteten Schwingen über dem Dreieck, Engelsköpfe am Fuß"""
    z = p[:, 2]
    d = wolke(p, [(-3.45, .12, -.10, .26), (-3.05, .20, -.14, .34), (-2.6, .22, -.16, .40), (-2.1, .26, -.16, .44), (2.05, .24, -.16, .44), (2.55, .20, -.14, .38), (3.0, .16, -.12, .32), (3.4, .10, -.08, .24),
                  (-.95, .26, -.18, .42), (.95, .26, -.18, .42), (-.35, .16, -.18, .40), (.35, .16, -.18, .40), (.0, 2.02, -.10, .40), (-.55, 1.86, -.10, .38), (.60, 1.84, -.10, .36), (-1.10, 1.52, -.10, .34),
                  (1.12, 1.50, -.10, .34), (-1.75, .50, -.12, .40), (1.80, .50, -.12, .40), (-1.35, .10, -.55, .24), (1.45, .12, -.55, .26), (1.05, .06, -.52, .20), (-1.0, .05, -.52, .18)])
    for s in (1, -1):
        q = p * V3(s, 1, 1)
        d = _teil(d, q, (.08, .42, -.62), (1.62, 2.02, .02), lambda r: schwinge(r, [(.14, 1.62), (.52, 1.76), (.96, 1.62), (1.26, 1.36)], -2.25, -1.25, .62, .66, -.26, 13, .070), .01)
    d = smin(d, cherub(p, (0, 1.80, -.44), 2.8, .22, 0, .05, .4), .02)
    for x, y, zz, g, dr, ro, ph in ((1.00, .36, -.46, 2.45, .5, .1, 1.0), (.30, .24, -.50, 2.05, .1, -.15, 2.2), (-.30, .20, -.50, 2.0, -.2, .2, 3.1), (-.78, .50, -.46, 2.45, -.4, -.1, 4.0)):
        d = smin(d, cherub(p, (x, y, zz), g, .05, dr, ro, ph), .015)
        for s in (1, -1):
            d = _teil(d, p, (x - .42, y - .36, -.52), (x + .42, y + .16, -.05), lambda r, s=s, x=x, y=y: schwinge(r, [(x + s * .06, y - .06), (x + s * .24, y + .02)], -PI / 2 - s * .1, -PI / 2 + s * .75, .22, .26, -.26, 5, .038, False), .01)
    return np.maximum(d, z - .02)


def _engel(seed, s):
    """kniender Engel in weitem Gewand; s = 1 betet mit erhobenen Händen, -1 kreuzt die Arme vor der Brust"""
    if s > 0:
        return Heiliger(seed, 1, kopf='locken', mantel=1, armr=(V3(.150, .665, -.135), V3(.045, .845, -.190)), arml=(V3(-.150, .665, -.135), V3(-.015, .845, -.190)), schritt=.12, dreh=.10)
    return Heiliger(seed, -1, kopf='locken', mantel=-1, armr=(V3(.165, .60, -.10), V3(-.045, .700, -.165)), arml=(V3(-.165, .60, -.10), V3(.050, .665, -.175)), schritt=.14, dreh=-.10)


def _ostbeiwerk(p):
    d = _ostgrund(p)
    # Schwingen der beiden Engel, nach außen gestreckt
    d = _teil(d, p, (1.45, .05, -.55), (3.35, 1.45, .0), lambda r: schwinge(r, [(1.80, .92), (2.12, 1.22), (2.48, 1.10), (2.85, .74)], -1.15, -.55, .66, .62, -.24, 11, .068), .01)
    q = p * V3(-1, 1, 1)
    d = _teil(d, q, (1.45, .05, -.55), (3.35, 1.45, .0), lambda r: schwinge(r, [(1.78, .94), (2.08, 1.24), (2.48, 1.04), (2.82, .66)], -1.20, -.50, .66, .62, -.24, 11, .068), .01)
    return d


OSTGIEBEL = Relief((-3.72, .0, -.96), (3.72, 2.44, .03), [(_engel(31, 1), (1.66, -1.44, -.82), .50, 2.75), (_engel(32, -1), (-1.56, -1.40, -.82), -.55, 2.75)], _ostbeiwerk, .55, 42000, 200)


# ---------------------------------------------------------------- Westgiebel
def _westgiebel(p):
    """Rollwerkschild mit Engelskopf, Gesetzestafeln, Bibel und Akanthusranken; Schildfläche bleibt für die Inschrift glatt"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    b = np.interp(y, [.05, .22, .50, .95, 1.45, 1.80, 1.98], [.10, .42, .62, .66, .60, .66, .50])
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(.05 - y, y - 1.98)) * .8, np.abs(z + .16) - .16 + .10 * x * x)
    # doppelter Rahmen aus Rollwerk
    I = glatt([(.10, .16), (.40, .22), (.64, .52), (.69, .95), (.63, 1.42), (.72, 1.78), (.58, 2.00), (.34, 1.94), (.26, 1.78)])
    d = smin(d, linie(m, I, .075, .050, -.30), .012)
    A = glatt([(.18, .04), (.62, .10), (.88, .42), (.92, .90), (.98, 1.42), (1.22, 1.72), (1.20, 1.98), (1.00, 2.02), (.94, 1.86)])
    d = smin(d, linie(m, A, .115, .070, -.20, 1.3) - .012 * grat(m[:, 1] * 16 + m[:, 0] * 9), .015)
    d = smin(d, linie(m, spirale(1.04, 1.90, .17, .3, 7.0), .060, .030, -.30), .012)
    d = smin(d, linie(m, spirale(.42, .14, .15, 2.4, -6.5), .060, .030, -.28), .012)
    d = smin(d, _muschel(p, (0, 1.96), .30, -.32, 9, 1), .012)
    # Engelskopf mit zwei Flügelpaaren
    d = smin(d, ell(p, V3(0, 2.32, -.22), V3(.30, .20, .17)), .05)
    d = smin(d, cherub(p, (0, 2.64, -.42), 3.0, .10, .08, .0, .7), .02)
    for s in (1, -1):
        q = p * V3(s, 1, 1)
        d = _teil(d, q, (.02, 1.75, -.62), (1.35, 2.90, .02), lambda r: schwinge(r, [(.16, 2.44), (.52, 2.62), (.92, 2.46)], -1.75, -.80, .46, .40, -.20, 10, .060), .01)
        d = _teil(d, q, (.0, 1.75, -.62), (.75, 2.5, .02), lambda r: schwinge(r, [(.08, 2.34), (.26, 2.30)], -1.9, -1.3, .42, .38, -.36, 5, .050, False), .01)
    # Tafeln vom Betrachter aus links, Buch rechts
    q = rot_z(p - V3(1.62, 1.10, -.14), -.34)
    for a in (-.25, .25):
        d = np.minimum(d, np.maximum(np.maximum(np.abs(q[:, 0] - a) - .235, np.maximum(-.52 - q[:, 1], np.where(q[:, 1] > .30, np.hypot(q[:, 0] - a, q[:, 1] - .30) - .235, -1))), np.abs(q[:, 2]) - .075))
    q = rot_z(p - V3(-1.66, 1.02, -.16), .42)
    buch = np.minimum(kasten(q, V3(0, 0, -.07), (.36, .50, .016), .008), kasten(q, V3(.02, 0, 0), (.33, .47, .065), .005) + .004 * np.sin(q[:, 2] * 260))
    d = np.minimum(d, np.minimum(buch, kasten(q, V3(0, 0, .07), (.36, .50, .016), .008)))
    # Akanthus beiderseits, zur Giebelecke hin auslaufend
    R1 = glatt([(.55, .16), (1.15, .30), (1.75, .52), (2.35, .55), (2.95, .46), (3.45, .62)])
    d = smin(d, linie(m, R1, .085, .035, -.08), .015)
    for i, (P, br, n) in enumerate((([(1.00, .25), (1.45, .72), (1.92, 1.10), (2.32, 1.22), (2.50, 1.08)], .27, 6), ([(1.45, .22), (2.10, .52), (2.62, .86), (2.98, .92), (3.12, .76)], .25, 6),
                                   ([(1.95, .18), (2.60, .30), (3.12, .52), (3.46, .56), (3.58, .42)], .20, 6), ([(1.05, .15), (1.50, .10), (1.95, .12), (2.30, .06)], .15, 5), ([(2.30, .16), (2.85, .10), (3.35, .16)], .13, 5))):
        P = np.array(glatt(P, 5))
        lo, hi = P.min(0) - br, P.max(0) + br
        zz = -.17 + .04 * (i % 3)
        d = _teil(d, m, (lo[0], lo[1], -.36), (hi[0], hi[1], .02), lambda q, P=P, br=br, n=n, zz=zz: np.minimum(_wedel(q, P, br, zz, n), np.maximum(linie(q, P, br * .62, br * .10, 0, 9.0), np.abs(q[:, 2] - zz * .5) + zz * .5)), .012)
    d = smin(d, blattwerk(m, (1.40, .34), .30, .9, 7, -.24), .012)
    d = smin(d, blattwerk(m, (2.05, .34), .26, .7, 7, -.22), .012)
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Ostportal
def _portalschild(p):
    """Schild mit strahlendem Auge zwischen zwei Engelsköpfen, Schuppenmuschel, Rollwerk und Akanthusranken; 3,4 breit"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    b = np.interp(y, [.62, .74, .95, 1.30, 1.56], [.02, .28, .41, .41, .45])
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(.62 - y, y - 1.56 - .05 * np.cos(x * 7))) * .8, np.abs(z + .20) - .10 + .22 * x * x)
    r, a = np.hypot(x, y - 1.17), np.arctan2(y - 1.17, x)
    d = d - .020 * np.clip(np.cos(a * 26), 0, 1) * np.clip((r - .10) * 9, 0, 1) * np.clip(6 - r * 12, 0, 1)
    d = smin(d, ell(p, V3(0, 1.17, -.31), V3(.115, .062, .05)), .010)
    d = smin(d, np.linalg.norm(p - V3(0, 1.165, -.35), axis=1) - .032, .004)
    d = smin(d, linie(p, [(-.10, 1.20), (0, 1.245), (.10, 1.20)], .018, None, -.33), .008)
    d = smin(d, linie(m, glatt([(.02, .62), (.24, .66), (.40, .84), (.44, 1.10), (.41, 1.34), (.47, 1.58)]), .040, .030, -.25) - .010 * np.sin(m[:, 1] * 46), .010)
    # Schuppenmuschel mit Hörnern
    q = np.maximum(np.hypot(x / .22, (y - 1.72) / .20) - 1, 0) * .2
    sch = np.maximum(np.hypot(x / .22, (y - 1.72) / .20) * .2 - .2, np.abs(z + .24) - .10 - .10 * np.clip(1 - (np.hypot(x / .22, (y - 1.72) / .20)) ** 2, 0, 1))
    d = smin(d, sch - .010 * np.maximum(np.cos(x * 52 + PI * np.floor((y - 1.5) * 16)), 0) * np.sin((y - 1.5) * 16 * PI) ** 2, .010)
    d = smin(d, linie(m, glatt([(.20, 1.62), (.26, 1.80), (.40, 1.84), (.58, 1.78), (.66, 1.70)]), .060, .030, -.24) - .006 * grat(m[:, 0] * 40), .012)
    d = smin(d, linie(m, spirale(.30, 1.66, .10, 1.2, 6.5), .040, .022, -.30), .008)
    # Engelsköpfe mit je zwei Flügeln
    for s, ph in ((1, .4), (-1, 2.0)):
        q = p * V3(s, 1, 1)
        d = smin(d, cherub(q, (.82, 1.50, -.36), 2.45, .10, -.55, .08, ph), .015)
        d = _teil(d, q, (.64, .78, -.45), (1.22, 1.42, .02), lambda r: schwinge(r, [(.82, 1.32), (1.06, 1.36)], -1.85, -1.15, .52, .46, -.22, 6, .052), .01)
        d = _teil(d, q, (.42, 1.10, -.45), (.80, 1.62, .02), lambda r: schwinge(r, [(.72, 1.40), (.56, 1.54)], -2.2, -2.9, .24, .20, -.24, 5, .036), .01)
    # Riemenwerk seitlich des Schildes
    for P, r0, r1, zz in ((glatt([(.50, 1.24), (.62, 1.34), (.70, 1.22), (.62, 1.02), (.50, .92), (.58, .78), (.80, .72), (.96, .60)]), .088, .070, -.24), (glatt([(.98, .84), (1.02, .68), (.92, .56), (.80, .62)]), .092, .050, -.22),
                          (glatt([(.10, .62), (.30, .56), (.44, .44), (.40, .30), (.28, .32)]), .078, .040, -.24), (glatt([(.10, .60), (.16, .36), (.20, .20), (.32, .16)]), .044, .024, -.20)):
        d = smin(d, linie(m, P, r0, r1, zz, 1.4) - .008 * grat(m[:, 1] * 34), .010)
    d = smin(d, np.maximum(np.maximum(np.abs(x) - .10 + .10 * (.62 - y), np.maximum(.26 - y, y - .66)), np.abs(z + .16) - .10) - .010 * np.sin(y * 60), .012)
    for i in range(3):                                         # Kettchen
        d = np.minimum(d, np.hypot(np.hypot(x, (y - .36 + .075 * i) * .8) - .030, z + .26) - .012)
    # Akanthusranken
    A = glatt([(.92, .60), (1.20, .66), (1.45, .52), (1.62, .24), (1.70, .10)])
    d = smin(d, linie(m, A, .050, .020, -.07), .012)
    for i, (t, w, l) in enumerate(((.05, 1.35, .30), (.18, 1.15, .34), (.32, .75, .34), (.46, .40, .32), (.60, .05, .30), (.74, -.35, .28), (.88, -.8, .22), (.22, -1.9, .22), (.38, -2.1, .26), (.55, -2.3, .26), (.72, -2.4, .22))):
        k = t * (len(A) - 1)
        j = int(k)
        c = np.array(A[j]) + (np.array(A[min(j + 1, len(A) - 1)]) - np.array(A[j])) * (k - j)
        e = c + 1.25 * l * np.array([math.cos(w), math.sin(w)])
        lo, hi = np.minimum(c, e) - .12, np.maximum(c, e) + .12
        d = _teil(d, m, (lo[0], lo[1], -.24), (hi[0], hi[1], .02), lambda q, c=c, e=e, i=i: blatt(q, c, e, .098, -.07 - .016 * (i % 2), .030, 5), .010)
    return np.maximum(d, z - .02)


def _ranke(p):
    """Volutenkonsole neben der Archivolte: S-Schwung mit Akanthusblatt, oben die eingerollte Schnecke; Seite vom Betrachter aus links"""
    z = p[:, 2]
    S_ = glatt([(-.04, .02), (.02, .40), (.02, .78), (-.02, 1.12), (.06, 1.38), (.20, 1.46)])
    d = linie(p, S_, .045, .075, -.10, 1.6)
    d = smin(d, linie(p, spirale(.20, 1.30, .19, 1.45, 8.6, 24), .070, .035, -.16, 1.5), .010)
    d = smin(d, np.maximum(np.hypot(p[:, 0] - .20, p[:, 1] - 1.30) - .15, np.abs(z + .10) - .11), .01)
    d = smin(d, ell(p, V3(.20, 1.30, -.27), V3(.05, .05, .05)), .01)
    for i, (y, w, l) in enumerate(((.10, 2.35, .24), (.26, 2.30, .30), (.44, 2.25, .34), (.62, 2.20, .34), (.80, 2.10, .32), (.98, 1.95, .28), (.18, .95, .14), (.42, .95, .15), (.68, 1.0, .15), (.92, 1.05, .14))):
        c = np.array([np.interp(y, [.0, .4, .8, 1.1], [-.04, .02, .02, -.02]), y])
        e = c + l * np.array([math.cos(w), math.sin(w)])
        d = smin(d, blatt(p, c, e, .088, -.09 - .012 * (i % 2), .032, 4), .010)
    d = np.minimum(d, kasten(p, V3(-.02, .0, -.07), (.10, .05, .07), .01))
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Westportal
def _konsole(p):
    """dreifach gewulstete Konsole mit seitlichen Schnecken und Troddeln über einer Zahnleiste; .80 breit, 1,15 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    b = .335
    P = [(-.20, 1.00), (-.33, .96), (-.40, .84), (-.38, .70), (-.27, .58), (-.17, .46), (-.13, .36)]
    # S-Schwung im Schnitt (z, y), quer in drei Wülste geteilt
    q = np.stack([z, y, np.zeros_like(x)], 1)
    w = .035 * np.abs(np.cos(x / b * PI * 1.5)) ** .7
    s = np.full(len(p), 9.0)
    for a, e in zip(P[:-1], P[1:]):
        s = np.minimum(s, kapsel(q, V3(a[0], a[1], 0), V3(e[0], e[1], 0), .10))
    koerper = np.minimum(s, np.maximum(np.maximum(np.interp(y, [.30, .45, .60, .85, 1.05], [-.12, -.15, -.26, -.38, -.30]) - z, y - 1.08), .28 - y))
    d = np.maximum(koerper - w, np.abs(x) - b)
    for sx in (-1, 1):                                         # Schnecken an den Wangen
        c = np.hypot(y - .85, z + .26)
        a = np.arctan2(y - .85, z + .26)
        d = smin(d, np.maximum(c - .205, np.abs(x * sx - b) - .045 + .018 * np.cos(c * 70 - a)), .008)
    rol = np.hypot(y - .27, z + .13) - .085 - .010 * np.cos(x * 40)
    d = smin(d, np.maximum(rol, np.abs(x) - .37), .012)
    for sx in (-1, 1):
        d = smin(d, np.maximum(np.hypot(y - .27, z + .13) - .10, np.abs(x * sx - .36) - .030), .008)
    for sx in (-1, 0, 1):                                      # Troddeln in den Kehlen
        d = smin(d, ell(p, V3(sx * .17, .56, -.30), V3(.045, .075, .050)), .012)
        d = smin(d, ell(p, V3(sx * .17, .45, -.25), V3(.032, .060, .040)) - .006 * np.sin(x * 170), .008)
    d = np.minimum(d, kasten(p, V3(0, .155, -.11), (.38, .030, .13), .008))
    d = np.minimum(d, kasten(p, V3(0, 1.10, -.20), (.38, .04, .22), .010))
    zahn = np.maximum(np.maximum(np.abs(((x + .36) % .103) - .0515) - (y - .02) * .5, np.abs(y - .075) - .055), np.maximum(np.abs(x) - .36, np.abs(z + .10) - .11))
    return np.maximum(np.minimum(d, zahn), z - .02)


def _westkartusche(p):
    """Kartusche über dem Westportal: dreifach gekehlter Schlussstein, ovaler Durchblick, Riemenwerk, Schneckenbaldachin und Deckelvase; 4,07 hoch"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = _m(p)
    # Schlussstein: unten schmal und flach, oben ausladend
    b = np.interp(y, [.0, .35, .75, 1.08, 1.22], [.33, .35, .42, .62, .66])
    t = np.interp(y, [.0, .30, .70, 1.05, 1.20], [.40, .36, .40, .62, .66])
    kehl = .060 * np.abs(np.sin(np.clip(np.abs(x) / b, 0, 1) * PI * 1.25 + PI * .25))
    d = np.maximum(np.maximum(np.abs(x) - b, np.maximum(-y, y - 1.20)) * .8, np.abs(z) - t + .06 - kehl)
    d = smin(d, linie(m, glatt([(.40, .06), (.38, .40), (.42, .74), (.56, .98), (.72, 1.04)]), .055, .070, -.40, 1.2), .012)
    d = smin(d, np.maximum(np.hypot(m[:, 0] - .40, y - .14) - .13, np.abs(z + .24) - .20 + .02 * np.cos(np.hypot(m[:, 0] - .40, y - .14) * 90)), .008)
    d = smin(d, blattwerk(m, (.40, .46), .30, .7, 5, -.24), .010)
    # Schild mit ovalem Loch
    e = np.hypot(x / .46, (y - 2.04) / .68)
    aus = np.interp(y, [1.10, 1.30, 1.60, 2.10, 2.60, 2.95, 3.20], [.52, .72, .66, .66, .74, .66, .50])
    sch = np.maximum(np.maximum(np.abs(x) - aus, np.maximum(1.08 - y, y - 3.18)) * .8, np.abs(z + .34) - .34 + .10 * (x / .7) ** 2)
    ring = np.abs(e - 1.16) * .5
    d = smin(d, sch - .045 * np.clip(1 - ring / .06, 0, 1), .02)
    # Riemen: Schnecken unten, hängende Bänder seitlich, Schnecken oben
    d = smin(d, linie(m, spirale(.80, 1.26, .19, 2.6, 7.0), .078, .040, -.42, 1.6), .010)
    d = smin(d, linie(m, glatt([(.62, 1.50), (.70, 1.34), (.84, 1.40)]), .06, .05, -.40, 1.5), .012)
    d = smin(d, linie(m, spirale(.92, 2.86, .18, -1.2, 7.4), .080, .040, -.46, 1.7), .010)
    d = smin(d, linie(m, glatt([(.70, 3.06), (.82, 3.02), (.92, 2.98)]), .06, .06, -.44, 1.5), .012)
    for a, k in ((2.62, .15), (2.36, .13), (2.12, .115)):      # ineinandergesteckte Hülsen
        r = np.hypot(m[:, 0] - .86, z + .40)
        d = smin(d, np.maximum(r - k + .10 * (a - y), np.abs(y - a) - .15), .012)
    d = smin(d, ell(m, V3(.84, 1.92, -.40), V3(.075, .11, .08)), .012)
    # Baldachin mit Zungenrand und zwei Schnecken
    rr = np.hypot(x / .74, (z + .10) / .62)
    bal = np.maximum(rr * .62 - .62 + .10 * np.clip((y - 3.02) / .34, 0, 1), np.abs(y - 3.18 - .10 * np.cos(x * 4.2)) - .11 - .030 * np.abs(np.cos(np.arctan2(x, -z - .10) * 6)))
    d = smin(d, bal * .85, .02)
    d = smin(d, linie(m, spirale(.46, 3.28, .12, .2, 6.6), .050, .028, -.60, 1.4), .010)
    d = smin(d, linie(m, glatt([(.56, 3.28), (.80, 3.10), (1.02, 3.06)]), .070, .035, -.16, 1.5), .014)
    # Deckelvase
    q = p - V3(0, 3.34, -.34)
    r = np.hypot(q[:, 0], q[:, 2])
    k = np.interp(q[:, 1], [0, .06, .10, .20, .34, .42, .46, .52, .60, .64, .73], [.24, .24, .20, .32, .33, .29, .33, .24, .09, .07, .02])
    d = smin(d, np.maximum(r - k - .016 * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 16) * (q[:, 1] < .42) * (q[:, 1] > .10), np.maximum(-q[:, 1], q[:, 1] - .73)) * .75, .01)
    d = np.maximum(d, -(e - 1) * .44)                          # Durchblick
    return np.maximum(d, z - .02)


# ---------------------------------------------------------------- Turm: Könige und Evangelisten
class Koenig(Heiliger):
    """einer der drei Weisen: Gewandfigur mit Kapuze oder Turban und Gabe, die Schultern breit im Umhang"""

    def __init__(self, seed, kopf_art, gabe, **k):
        super().__init__(seed, **k)
        self.art, self.gabe = kopf_art, gabe
        self.lo, self.hi = np.minimum(self.lo, V3(-.30, -.005, -.32)), np.maximum(self.hi, V3(.30, 1.06, .20))
        self.tris, self.nz = 7000, 150

    def __call__(self, p):
        d = super().__call__(p)
        s, ph = self.s, self.ph
        c = V3(s * .018, .925, -.012)
        h = p - c
        # Umhang über beide Schultern, hinten bis zu den Füßen
        y = p[:, 1]
        t = np.clip(y / .80, 0, 1)
        th = np.arctan2(p[:, 0], -(p[:, 2] - .02))
        rm = np.hypot(p[:, 0] / (.205 - .045 * t), (p[:, 2] - .02) / (.150 - .025 * t))
        f = grat(6 * th + ph[0] + 1.4 * np.sin(y * 5 + ph[1])) * .022 * np.clip(1.15 - t, .15, 1)
        man = np.maximum((rm - 1) * .13 - f, np.maximum(.035 - y, y - .80))
        man = smax(man, -.055 * (1 - t) - p[:, 2] - .025 + .02 * np.sin(y * 9 + ph[3]), .03)      # vorn offen, hinten voll
        d = smin(d, man, .012)
        d = smin(d, ell(p, V3(s * .02, .770, .005), V3(.168, .062, .098)) - grat(p[:, 0] * 46 + 20 * y + ph[2]) * .006, .025)
        if self.art == 'kapuze':
            k = ell(h, V3(0, .008, .016), V3(.070, .092, .070))
            k = np.maximum(k, -ell(h, V3(0, -.012, -.050), V3(.044, .068, .050)))
            d = smin(d, k - grat(np.arctan2(h[:, 0], h[:, 1]) * 7) * .003, .008)
            d = smin(d, kapsel(p, c + V3(0, -.05, .03), V3(0, .76, .03), .062, .085), .03)
        else:
            for i in range(3):
                q = rot_z(h - V3(0, .030 + .017 * i, .004), .10 * (i - 1))
                r = np.hypot(np.hypot(q[:, 0], q[:, 2]) - .050 + .008 * i, q[:, 1]) - .019
                d = smin(d, r - .003 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 14 + q[:, 1] * 160), .006)
            d = smin(d, ell(h, V3(0, .070, .004), V3(.030, .022, .030)), .008)
            d = smin(d, _strang(p, [c + V3(-.045, .02, .03), c + V3(-.062, -.06, .02), V3(-.070, .78, -.02)], .020), .012)
        art, o = self.gabe
        q = p - o
        if art == 'schrein':
            d = np.minimum(d, np.minimum(kasten(q, V3(0, 0, 0), (.062, .030, .036), .004), np.maximum(np.hypot(q[:, 1] - .022, q[:, 2]) - .036, np.abs(q[:, 0]) - .060)))
        elif art == 'schale':
            r = np.hypot(q[:, 0], q[:, 2])
            d = np.minimum(d, np.maximum(np.abs(r - np.interp(q[:, 1], [-.03, .0, .035], [.022, .046, .056])) - .006, np.abs(q[:, 1]) - .035))
            d = np.minimum(d, ell(q, V3(0, .012, 0), V3(.046, .024, .046)) - .004 * np.sin(q[:, 0] * 160) * np.sin(q[:, 2] * 160))
        else:                                                  # Kelch
            r = np.hypot(q[:, 0], q[:, 2])
            d = np.minimum(d, np.maximum(r - np.interp(q[:, 1], [-.085, -.075, -.055, -.020, .0, .045, .075, .082], [.030, .030, .010, .012, .032, .046, .052, .058]), np.maximum(-.085 - q[:, 1], q[:, 1] - .082)) * .8)
        return d


def _strang(p, P, r):
    d = np.full(len(p), 9.0)
    for a, b in zip(P[:-1], P[1:]):
        d = np.minimum(d, kapsel(p, a, b, r))
    return d


class Evangelist(Heiliger):
    """Evangelist mit aufgeschlagenem Buch, auf Fernwirkung vereinfacht und für die Untersicht gestreckt"""
    BR, TI = .84, .92                                        # Breite und Tiefe gegenüber der Höhe

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.tris, self.nz = 5000, 140
        m = V3(self.BR, 1, self.TI)
        self.lo, self.hi = self.lo * m, self.hi * m

    def __call__(self, p):
        return super().__call__(p / V3(self.BR, 1, self.TI)) * self.BR


KOENIGE = {
    'dk_koenig_a': Koenig(61, 'kapuze', ('schrein', V3(.060, .600, -.175)), seite=1, kopf='bart', mantel=1, armr=(V3(.180, .60, -.04), V3(.095, .575, -.170)), arml=(V3(-.175, .61, -.05), V3(.000, .610, -.175)), dreh=.10),
    'dk_koenig_b': Koenig(62, 'kapuze', ('schale', V3(.185, .660, -.165)), seite=-1, kopf='bart', mantel=-1, armr=(V3(.195, .62, -.03), V3(.180, .615, -.155)), arml=(V3(-.175, .60, -.05), V3(-.040, .770, -.130)), dreh=-.08),
    'dk_koenig_c': Koenig(63, 'turban', ('kelch', V3(.215, .830, -.150)), seite=1, kopf='jung', mantel=1, armr=(V3(.205, .64, -.02), V3(.215, .750, -.150)), arml=(V3(-.175, .59, -.04), V3(.030, .600, -.165)), dreh=.06),
}
EVANGELISTEN = {
    'dk_ev_a': Evangelist(71, 1, kopf='bart', mantel=1, buch=V3(.145, .735, -.170), armr=(V3(.190, .62, -.03), V3(.165, .700, -.160)), arml=(V3(-.185, .60, .0), V3(-.165, .480, -.110)), dreh=.18),
    'dk_ev_b': Evangelist(72, -1, kopf='locken', mantel=-1, buch=V3(-.120, .560, -.160), armr=(V3(.185, .64, -.02), V3(.090, .720, -.150)), dreh=-.12),
    'dk_ev_c': Evangelist(73, 1, kopf='kahl', mantel=-1, buch=V3(-.130, .600, -.165), armr=(V3(.185, .60, .0), V3(.170, .470, -.110)), dreh=.10),
    'dk_ev_d': Evangelist(74, -1, kopf='bart', mantel=1, buch=V3(.120, .560, -.165), arml=(V3(-.190, .66, -.02), V3(-.205, .840, -.110)), dreh=-.15),
}
_KU = {
    'dk_westgiebel': (R_((-3.72, .0, -.72), (3.72, 3.05, .03), _westgiebel), 40000, 220),
    'dk_portalschild': (R_((-1.88, .0, -.56), (1.88, 2.00, .03), _portalschild), 26000, 200),
    'dk_ranke_l': (R_((-.24, -.06, -.34), (.46, 1.56, .03), _ranke), 5000, 130),
    'dk_konsole': (R_((-.44, .0, -.56), (.44, 1.16, .03), _konsole), 6000, 120),
    'dk_westkartusche': (R_((-1.14, .0, -.78), (1.14, 4.10, .03), _westkartusche), 22000, 230),
}
FIG = {'dk_ostgiebel': OSTGIEBEL, **KOENIGE, **EVANGELISTEN}
for _n, (_f, _t, _z) in _KU.items():
    _f.tris, _f.nz = _t, _z
    FIG[_n] = _f
_r = R_((-.46, -.06, -.34), (.24, 1.56, .03), lambda p: _ranke(p * V3(-1, 1, 1)))
_r.tris, _r.nz = 5000, 130
FIG['dk_ranke_r'] = _r
