"""Die vier Figurengruppen der Carolabrücke mit Sockeln, geformt nach alten Aufnahmen, alle Personen in Gewändern.

  ELBE    Flussgott der Elbe, Bronze 1899, Gruppenpfeiler unterstrom
  DRESDA  Dresda mit dem Bildnis der Königin Carola, Bronze 1899, Gruppenpfeiler oberstrom
  WILD    Bewegte Elbe, Sandstein 1907, Altstädter Kopf, Westseite
  RUHE    Ruhige Elbe, Sandstein 1907, Altstädter Kopf, Ostseite

Koordinaten der Gruppe: Meter, y = 0 Oberkante Sockel, Schauseite nach -z, +x liegt vom Betrachter aus links.
Aufruf: python gruppen.py -- [--nur=ELBE,WILD] [--grob=2] [--bild=<Ordner>] [--ablegen], danach python gruppen.py -- --export=<Zielordner mit carola.json>
"""
import ctypes as ct
import math
import os
import sys
import time

import numpy as np

import strahl
strahl.ersatz()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bruecken"))
from kit import Kit                                                                              # noqa: E402
import gestalt as g                                                                              # noqa: E402
from gestalt import (V3, Form, dazu, Lage, Meerross, Person, bahn, blaetter, ein, ell, falte, fels, figuren, flussbart, gewinde, kapsel, kasten, kette, kopf,   # noqa: E402
                     laubkern, locken, person, rot_x, rot_y, rot_z, schweif, smax, smin, straehne, tuch, woge)
from figuren_fein import blatt, krone, spirale                                                   # noqa: E402

BRONZE, STEIN, BILD = "bronze", "elbstein", "figurstein"       # Bronze und Bildhauerstein tragen ihr Muster im Raum, der Sockel hat Fugen
STUFE = {"n": 1.0, "m": .22, "f": .055}
STUFE_PERSON = {"n": 1.0, "m": .45, "f": .18}


def grund(d, p, y=0.0):
    return np.maximum(d, y - p[:, 1])


def mensch(H, seed, becken, brust, arme, beine, haupt, art, **kw):
    """Person mit Gelenken in Metern im Raum der Gruppe"""
    f = lambda v: tuple((V3(*v) / H).tolist())
    arme = {s: (f(a[0]), f(a[1]), a[2], a[3], a[4]) for s, a in arme.items()}
    beine = {s: (f(a[0]), f(a[1]), a[2]) for s, a in beine.items()}
    return Lage(Person(seed, f(becken), f(brust), arme, beine, f(haupt), art, **kw), (0, 0, 0), 0, H)


KIND = dict(k=1.22, kopfmass=1.72, kurz=.92, saum=.10, weit=.012, aermel=.75, mehr=locken)


# ------------------------------------------------------------------------------------------------------------------ Flussgott der Elbe
def rahmen_oval(p, a, b, z, r, ph, n=40):
    """geschweifter Muschelrand um ein Oval"""
    x, y = p[:, 0], p[:, 1]
    w = np.arctan2(x / a, y / b)
    q = (np.hypot(x / a, y / b) - 1) * min(a, b)
    return np.hypot(q, p[:, 2] - z) - r - .16 * r * np.cos(w * n + 2.5 * q / r + ph) - .18 * r * np.cos(w * 6 + ph)


def schild(p):
    """Wappenschild mit drei senkrechten Bändern, Rollwerk, Hals und Fuß; Mitte im Ursprung, Rückseite bei z = 0"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    d = ell(p, V3(0, 0, -.03), V3(.50, .68, .19))
    r = np.hypot(x / .44, y / .61)
    for i in (-1, 0, 1):
        b = np.abs(x - .20 * i)
        d = d - .016 * np.clip((.055 - b) / .012, 0, 1) * np.clip((.97 - r) / .05, 0, 1) - .022 * np.sqrt(np.clip(1 - (np.hypot(b, np.mod(y, .15) - .075) / .050) ** 2, 0, 1)) * (r < .93)
    d = smin(d, ell(p, V3(0, 0, .02), V3(.66, .86, .10)), .02)
    d = smin(d, rahmen_oval(p, .535, .73, -.13, .070, .4), .02)
    for c, R, anf, sinn, zm, t in (((.52, .74), .25, 2.3, -1, -.12, .075), ((.23, 1.03), .20, 2.5, -1, -.16, .070), ((.46, -.80), .24, -2.3, 1, -.14, .070), ((.72, .10), .17, 1.2, -1, -.09, .050), ((.70, -.34), .19, -1.9, 1, -.10, .055)):
        d = smin(d, spirale(m, c, R, .16, 9.0, anf, sinn, zm, t), .03)
    for A in (((.36, .86, -.10), (.62, .92, -.20), (.86, .66, -.12), .065), ((.12, -.92, -.10), (.36, -1.02, -.22), (.64, -.98, -.12), .065)):
        d = smin(d, blatt(m, *A), .03)
    d = smin(d, kasten(p, V3(0, 1.02, -.06), (.17, .26, .12), .04), .05)
    d = smin(d, ell(p, V3(0, .84, -.16), V3(.13, .12, .10)) - .012 * np.cos(np.arctan2(x, y - .74) * 11), .02)
    # Fuß: geschweifte Konsole
    b = np.interp(y, [-1.75, -1.55, -1.25, -1.0, -.8], [.62, .56, .34, .30, .40])
    d = smin(d, np.maximum(np.maximum(np.abs(x) - b, np.abs(z + .02) - .24), np.abs(y + 1.25) - .52) * .85 - .02 - .010 * np.cos(x * 48) * (y < -1.05), .04)
    # Bügelhelm auf Schulterstück
    h = p - V3(0, 1.58, -.10)
    a = np.arctan2(h[:, 0], -h[:, 2])
    k = ell(h, V3(0, 0, 0), V3(.215, .235, .235))
    git = (h[:, 1] < .085) & (h[:, 1] > -.12) & (np.abs(a) < 1.05)
    k = np.where(git, k + .030 * (np.abs(np.sin(a * 7.5)) < .55), k)
    k = smin(k, np.hypot(np.hypot(h[:, 0], h[:, 2]) - .222, h[:, 1] - .098) - .022, .008)
    k = smin(k, np.hypot(np.hypot(h[:, 0], h[:, 2]) - .205, h[:, 1] + .135) - .026, .008)
    k = smin(k, kapsel(h, V3(0, .10, -.21), V3(0, .24, .0), .018), .01)
    k = smin(k, smax(ell(h, V3(0, -.24, .0), V3(.27, .16, .22)), h[:, 1] + .15, .02), .02)
    mh = np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1)
    k = smin(k, np.linalg.norm(mh - V3(.235, .01, 0), axis=1) - .045, .01)
    return smin(d, k, .03)


def fisch(p):
    """Karpfen, das Maul über der Sockelkante"""
    P = [(1.66, .30, -1.00), (1.55, .46, -.72), (1.28, .66, -.34), (1.02, .78, .10), (.80, .80, .50)]
    a, b = V3(*P[0]), V3(*P[2])
    t = ein(b - a)
    q = ein(np.cross(t, V3(0, 1, 0)))                               # quer
    o = np.cross(q, t)                                              # Rücken
    o = o if o[1] > 0 else -o
    L = np.stack([(p - a) @ q, (p - a) @ o, (p - a) @ t], 1)
    m = np.stack([np.abs(L[:, 0]), L[:, 1], L[:, 2]], 1)
    d = kette(p - ((p - a) @ q)[:, None] * q * -.18, P, (.150, .275, .310, .215, .08), .10)
    u, w = g.laengs(p, a, b)
    z = u * 9
    ro = np.floor(z)
    sc = np.abs(np.mod(w * 2.4 + .5 * np.mod(ro, 2), 1) - .5) * 2
    d = d - .020 * np.clip(1.2 * np.mod(z, 1) - .8 * sc ** 2, 0, 1) * g.glatt(.44, .50, u)
    kie = .40 + .10 * np.cos(np.arctan2(m[:, 0], L[:, 1] + .02) * 1.3)                         # Kiemendeckel: angehobener Rand, dahinter Kerbe
    d = d - .022 * np.exp(-((u - kie + .035) / .045) ** 2) + .030 * np.exp(-((u - kie - .012) / .016) ** 2)
    for r in (.055, .036, .018):                                   # Auge mit Ring
        d = smin(d, np.hypot(np.linalg.norm(m - V3(.205, .105, .20), axis=1) - r, 0 * u) - .010, .008)
    d = smin(d, np.linalg.norm(m - V3(.200, .105, .20), axis=1) - .040, .006)
    # wulstige Lippen um das offene Maul, Barteln
    ri = np.hypot(m[:, 0] / 1.25, L[:, 1] + .015)
    d = smin(d, np.hypot(ri - .078, L[:, 2] + .135) - .034, .025)
    d = smax(d, -kapsel(L * V3(.8, 1, 1), V3(0, -.015, -.30), V3(0, -.015, .02), .058, .040), .015)
    d = smin(d, kette(m, ((.090, -.07, -.10), (.150, -.15, -.12), (.165, -.24, -.08)), (.020, .014, .007), .01), .01)
    return smin(d, kapsel(m, V3(.035, .105, -.10), V3(.040, .120, -.04), .014), .01)


def ruder(p):
    a, b = V3(2.30, 3.66, -.46), V3(1.70, 1.02, -.60)
    d = kapsel(p, a, b, .042, .046)
    t = ein(b - a)
    q = ein(np.cross(t, V3(0, 0, 1)))
    n = np.cross(t, q)
    l, x, y = (p - b) @ t, (p - b) @ q, (p - b) @ n
    w = np.interp(l, [-.42, -.28, .15, .55], [.045, .13, .165, .175])
    bl = np.maximum(np.maximum(np.abs(x) - w, np.abs(y) - .030 + .06 * np.abs(x)), np.abs(l - .06) - .48) - .008
    return smin(smin(d, bl, .02), np.linalg.norm(p - a, axis=1) - .055, .02)


def elbe():
    gott = mensch(3.4, 11, (.50, 1.24, .20), (.62, 2.00, .14),
                  {1: ((1.58, 1.98, -.10), (1.93, 2.40, -.38), (.10, .15, -1), (1, .1, .2), 1.0), -1: ((-.06, 1.86, .06), (.02, 1.74, -.48), (.25, -.35, -1), (-.2, 1, -.35), .35)},
                  {1: ((.42, 1.36, -.66), (-.10, .52, -.98), (-.35, -.18, -1)), -1: ((-.30, 1.56, -.36), (.40, 1.10, -.80), (.75, -.25, -.45))},
                  (.66, 2.73, -.02), "sophokles", quer=(1, -.05, -.12), k=1.12, saum=.78, weit=.012, sitzt=True, aermel=.80, mehr=flussbart, blick=(.05, -.42, .05))
    putte = Lage(Person(12, (0, .47, 0), (.012, .640, -.012), {1: ((.215, .600, -.110), (.150, .590, -.255), (-.2, .1, -1), (.3, 1, .1), .6), -1: ((-.200, .560, -.060), (-.120, .490, -.200), (.3, .1, -1), (-.3, 1, .1), .6)},
                        {1: ((.078, .265, -.055), (.080, .055, .015), (.1, 0, -1)), -1: ((-.075, .260, .020), (-.095, .055, .080), (-.2, 0, -1))}, (.0, .862, -.020), "juengling", blick=(-.10, -.15, 0), **KIND), (-1.72, .10, -.10), .85, 2.05)

    def boden(p):
        d = fels(p, (.10, .22, .20), (1.75, .62, .95), 3)
        d = smin(d, fels(p, (.55, .62, .35), (.85, .62, .62), 4), .08)
        d = smin(d, fels(p, (-.12, .28, -.80), (.42, .26, .36), 5), .06)
        # Wasser rinnt vom Fels
        d = smin(d, bahn(p, ((1.45, .55, -.40), (1.15, .30, -.85), (.95, .06, -1.12)), (.12, .15, .13), 6, .14, 2), .06)
        return smax(d, -.02 - p[:, 1], .03)

    def mantel(p):
        """Mantel hinter dem Rücken herab, vorn liegt er als Tuch auf"""
        d = bahn(p, ((1.02, 2.30, .34), (.62, 2.42, .42), (.24, 2.34, .32)), (.11, .14, .13), 4, .20, 1)
        return smin(d, bahn(p, ((.62, 2.30, .46), (.62, 1.70, .60), (.60, 1.05, .70)), (.22, .30, .34), 7, .16, 3), .08)
    W = Lage(Form(schild, (-1.0, -1.78, -.36), (1.0, 1.88, .20)), (-.20, 2.72, .52), .22, 1.0)
    T = person(gott, .0135, 15000, 4500) + [(Form(mantel, (-.2, .6, .1), (1.35, 2.65, 1.1)), .0170, 1800), (Form(boden, (-1.75, -.55, -1.60), (1.95, 1.45, 1.20)), .021, 6000), *person(putte, .0105, 5500, 2600), (W, .0120, 12000),
         (Form(fisch, (.6, -.1, -1.4), (2.1, 1.2, .7)), .0115, 4500), (Form(ruder, (1.4, .4, -.8), (2.45, 3.8, -.3)), .012, 700)]
    GL = ((.22, 3.48, .30), (.62, 3.30, .26), (.98, 2.92, .42), (1.26, 2.36, .56), (1.42, 1.70, .52), (1.50, 1.05, .40)), (.09, .15, .18, .19, .17, .07)
    GR = ((-.72, 3.42, .34), (-1.05, 2.98, .26), (-1.26, 2.42, .18), (-1.36, 1.85, .16), (-1.34, 1.25, .20), (-1.26, .60, .24)), (.10, .16, .19, .19, .16, .07)
    T.append((Form(lambda p: smin(laubkern(p, *GL), laubkern(p, *GR), .02), (-1.65, .4, -.1), (1.8, 3.7, .85)), .022, 2200))
    L = lambda f, a: [gewinde(*GL, 1, 140 * f, .185 * a), gewinde(*GR, 2, 140 * f, .185 * a), papier(f),
                      gewinde([V3(.66, 2.86, .02) + V3(.27 * math.sin(w), .05 * math.cos(w), -.28 * math.cos(w)) for w in np.linspace(-2.8, 2.8, 9)], [.035] * 9, 3, 100 * f, .14 * a, -.25),
                      # Mantel von der linken Schulter über die Brust und in weitem Bogen über den Schoß
                      tuch(((.30, 2.50, .34), (.20, 2.50, .10), (.22, 2.24, -.20), (.40, 1.88, -.26), (.74, 1.58, -.24), (1.08, 1.36, .02), (1.22, 1.16, .28)), (.14, .20, .20, .19, .22, .24, .16), ((-.2, .8, .6), (-.3, 1, -.3), (-.3, .3, -1), (-.1, .2, -1), (.3, .3, -1), (.9, .3, -.6), (1, .3, 0)), f, 4, .050, 1.7, .05, (38, 22)),
                      tuch(((1.12, 1.18, .10), (1.00, 1.50, -.30), (.62, 1.66, -.60), (.16, 1.72, -.72), (-.24, 1.60, -.82), (-.52, 1.22, -.86)), (.22, .30, .34, .34, .30, .20), ((.8, .5, -.5), (.4, .8, -.5), (.1, .8, -.7), (0, .8, -.7), (-.2, .7, -.8), (-.4, .4, -.9)), f, 4.6, .050, .4, .08, (38, 28)),
                      # Gewand über beiden Knien, fällt bis auf die Knöchel
                      tuch(((.08, 1.60, -.36), (.05, 1.64, -.74), (.03, 1.44, -1.06), (.04, 1.02, -1.17), (.06, .60, -1.16)), (.40, .50, .54, .54, .52), ((0, 1, -.2), (0, 1, -.5), (0, .6, -1), (0, .1, -1), (0, 0, -1)), f, 7, .070, 1.3, .07, (36, 40), auf=.5),
                      # Tuch unter dem Sitz: Bahnen über den Fels bis über die Sockelkante
                      tuch(((1.02, 1.12, .10), (1.05, .92, -.42), (.80, .56, -.86), (.52, .20, -1.12), (.42, -.06, -1.30), (.40, -.42, -1.36)), (.30, .42, .48, .46, .40, .26), ((.3, 1, -.2), (.4, .9, -.5), (.2, .7, -.8), (0, .6, -.9), (0, .4, -1), (0, 0, -1)), f, 4.4, .095, 1.0, .10),
                      tuch(((-.02, 1.22, -.30), (-.16, .92, -.62), (-.34, .52, -.84), (-.52, .16, -1.02), (-.60, .02, -1.22)), (.26, .36, .42, .40, .28), ((0, 1, -.4), (0, .7, -.8), (-.1, .6, -.9), (-.1, .7, -.7), (0, 1, -.3)), f, 3.6, .090, 2.3, .10),
                      helmlaub(W, f, a), schwingen(W, f, a), fluegel(putte, 5, a), flossen(a)]
    return T, L, BRONZE


def papier(f):
    """Blatt mit dem Lauf der Elbe zwischen dem Flussgott und dem Kind"""
    n = 13 if f == 1 else 7 if f > .3 else 4
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    a = V3(-.42, 1.62, -.62) + (V3(-1.38, 1.30, -.52) - V3(-.42, 1.62, -.62)) * u[..., None]
    b = V3(-.52, .72, -.72) + (V3(-1.30, .42, -.66) - V3(-.52, .72, -.72)) * u[..., None]
    G = a + (b - a) * v[..., None]
    G[..., 2] += -.16 * np.sin(u * 3.1) * (1 - .5 * v) + .07 * np.sin(v * 6.5) + .05 * np.sin(u * 7 + v * 3)
    G[..., 1] -= .14 * np.sin(u * 3.1) * (1 - v)
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    return g.netzflaeche(G, N if N[..., 2].mean() < 0 else -N, .020)


def helmlaub(W, f, a):
    """Helmdecke als Akanthusblätter"""
    z = max(int(26 * f), 8)
    w = np.linspace(-2.6, 2.6, z)
    r = np.random.default_rng(4)
    O = np.stack([.14 * np.sin(w), np.full(z, 1.36), -.08 - .14 * np.cos(w)], 1)
    D = np.stack([np.sin(w), r.uniform(-.55, .25, z), -.75 * np.cos(w)], 1)
    P, N = blaetter(O, D, np.stack([.3 * np.sin(w), np.ones(z), -.6 * np.cos(w)], 1), r.uniform(.26, .40, z) * a ** .5, .075 * a, .35, .16)
    return drehen(W, P, N)


def schwingen(W, f, a):
    """zwei erhobene Adlerflügel als Helmzier"""
    O, D, L, B = [], [], [], []
    n = max(int(11 * f), 5)
    for s in (-1, 1):
        for reihe, (l0, l1, z) in enumerate(((.34, .66, 0.0), (.20, .34, -.030), (.12, .20, -.055))):
            for i in range(n):
                u = i / (n - 1)
                O.append((s * (.06 + .17 * u), 1.80 + .24 * u, -.09 + z))
                w = 1.45 - 1.25 * u
                D.append((s * math.sin(w), math.cos(w), .10))
                L.append(l0 + (l1 - l0) * u)
                B.append(.042 * a)
    P, N = blaetter(np.array(O), np.array(D), np.tile(V3(0, 0, -1), (len(O), 1)), np.array(L), np.array(B), -.05, .05, .06)
    return drehen(W, P, N)


def fluegel(K, n, a, m=1.0):
    """kleine Kinderflügel im Rücken"""
    O, D, L = [], [], []
    for s in (-1, 1):
        for z in (0, 1):
            for i in range(n):
                u = i / (n - 1)
                O.append((s * (.035 + .070 * u), .70 + .055 * u, .095 + .035 * u + .012 * z))
                w = 2.0 - 1.35 * u
                D.append((s * math.sin(w), math.cos(w), .45))
                L.append((.15 + .07 * u) * (1 - .4 * z))
    P, N = blaetter(np.array(O), np.array(D), np.tile(V3(0, 0, 1), (len(O), 1)), np.array(L), .022 * a, .08, .05, .08)
    return drehen(K, P, N)


def flossen(a):
    """Rücken- und Schwanzflosse des Karpfens"""
    O, D, L = [], [], []
    for i in range(6):
        u = i / 5
        O.append((1.42 - .42 * u, .84 + .08 * u, -.42 + .40 * u))
        D.append((-.25 - .2 * u, .9, .55))
        L.append(.26 - .12 * abs(u - .3))
    for i in range(6):
        u = i / 5 - .5
        O.append((1.72, .52, -.30))
        D.append((.9, .15 + 1.3 * u, .1))
        L.append(.46)
    return blaetter(np.array(O), np.array(D), np.tile(V3(.3, .1, -1), (12, 1)), np.array(L), .050 * a, .05, .06, .06)


def drehen(T, P, N):
    """Laub aus dem Raum eines Teils in den der Gruppe"""
    s = P.shape
    return rot_y(P.reshape(-1, 3) * T.m, -T.a).reshape(s) + T.o, rot_y(N.reshape(-1, 3), -T.a).reshape(s)


# ----------------------------------------------------------------------------------------------------- Dresda und das Bildnis der Königin
def bildnis(p):
    """Rundbild der Königin Carola im Muschelrahmen auf Volutenfuß; Mitte im Ursprung, Rückseite bei z = 0"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    m = np.stack([np.abs(x), y, z], 1)
    d = np.maximum((np.hypot(x / .50, y / .66) - 1) * .5, np.abs(z + .02) - .055)
    d = smin(d, ell(p, V3(0, 0, .02), V3(.72, .92, .10)), .02)
    d = smin(d, rahmen_oval(p, .575, .765, -.12, .085, 1.1, 34), .02)
    d = smin(d, np.hypot((np.hypot(x / .485, y / .645) - 1) * .55, z + .075) - .022, .008)
    for c, R, anf, sinn, zm, t in (((.62, .70), .22, 2.2, -1, -.12, .070), ((.40, 1.00), .18, .8, 1, -.14, .060), ((.50, -.86), .26, -2.3, 1, -.15, .080), ((.76, -.18), .15, 1.2, -1, -.08, .045)):
        d = smin(d, spirale(m, c, R, .16, 9.0, anf, sinn, zm, t), .03)
    # Muschel im Scheitel
    w = np.arctan2(x, y - .80)
    d = smin(d, np.maximum(np.hypot(x * .85, y - .80) - .24 - .025 * np.cos(w * 11), np.abs(z + .10) - .085 - .030 * np.cos(w * 11)) * .8, .02)
    for A in (((.50, .40, -.08), (.78, .52, -.20), (.92, .30, -.10), .060), ((.20, -.90, -.10), (.42, -1.06, -.22), (.74, -1.10, -.12), .065)):
        d = smin(d, blatt(m, *A), .03)
    b = np.interp(y, [-1.45, -1.25, -1.05, -.85], [.52, .44, .30, .36])
    d = smin(d, np.maximum(np.maximum(np.abs(x) - b, np.abs(z + .02) - .24), np.abs(y + 1.12) - .34) * .85 - .02 - .010 * np.cos(x * 44), .04)
    # Hals, Kissen mit Quasten, Krone
    d = smin(d, np.maximum(np.maximum(np.abs(x) - np.interp(y, [.9, 1.05, 1.2], [.20, .15, .22]), np.abs(z + .04) - .15), np.abs(y - 1.05) - .17) * .9 - .015, .03)
    ki = kasten(p, V3(0, 1.27, -.05), (.31, .075, .25), .07) + .020 * np.clip(np.abs(x) / .31 * np.abs(z + .05) / .25, 0, 1) - .006 * np.cos(x * 30)
    d = smin(d, ki, .01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            o = V3(sx * .32, 1.26, -.05 + sz * .26)
            d = smin(d, kapsel(p, o, o + V3(sx * .02, -.16, sz * .01), .022, .038) - .004 * np.cos(np.arctan2(z - o[2], x - o[0]) * 9), .01)
    d = smin(d, krone(p, (0, 1.35, -.05), .205, .42), .008)
    for b in ((0, 2.40, -.05), (.23, 1.92, -.12), (-.25, 1.90, -.10), (-.39, 1.67, -.14)):
        d = smin(d, kapsel(p, V3(0, 1.62, -.07), V3(*b), .016, .009), .01)
    return d


def koenigin(p):
    """Königin Carola im Profil nach links, halb erhaben: hochgestecktes gelocktes Haar, Kleid mit Stehkragen und Halskrause"""
    q = (p - V3(-.02, .14, -.075)) * V3(1, 1, 1.45)
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    d = kopf(rot_y(q, -math.pi / 2) / 3.9, "nymphe", 1.0) * 3.9
    lo = smin(ell(q, V3(-.045, .150, 0), V3(.185, .165, .20)), ell(q, V3(-.150, .115, 0), V3(.125, .135, .17)), .05)
    lo = lo - .013 * np.sin(x * 62 + 10 * y) * np.sin(y * 58 + 4 * x) * np.cos(z * 26) - .006 * straehne(np.arctan2(y - .10, x + .06) * 24)
    lo = smax(lo, x - .115 - .55 * (y - .10), .015)
    lo = smax(lo, .02 - y - .5 * np.clip(-x - .02, 0, .2), .015)
    d = smin(d, lo, .010)
    ha = kapsel(q, V3(-.050, -.10, 0), V3(-.080, -.33, 0), .080, .100) - .007 * np.cos(y * 170)
    d = smin(d, ha, .015)
    kr = np.hypot(np.hypot(x + .055, z) - .090, y + .165) - .020 - .007 * np.cos(np.arctan2(x + .055, z) * 16)
    d = smin(d, kr, .008)
    bu = ell(q, V3(-.06, -.60, 0), V3(.37, .26, .25)) - .010 * falte(np.arctan2(x + .06, y + .22) * 20) - .006 * np.cos((x - .10) * 90) * (np.abs(x - .10) < .035)
    d = smin(d, bu, .03)
    return smax(d / 1.45, (np.hypot(p[:, 0] / .47, p[:, 1] / .625) - 1) * .4, .01)


def dresda():
    frau = mensch(3.4, 21, (-1.02, 1.62, .22), (-.95, 2.37, .14),
                  {1: ((-.52, 2.12, -.10), (-.98, 1.98, -.44), (-1, -.05, -.45), (.1, 1, -.3), .55), -1: ((-1.62, 2.14, -.14), (-1.62, 1.62, -.44), (.1, -.65, -.8), (-.35, .6, -.7), .20)},
                  {1: ((-.38, 1.62, -.58), (-.16, .72, -.86), (.2, -.1, -1)), -1: ((-.84, 1.50, -.72), (-.74, .62, -1.00), (-.1, -.1, -1))},
                  (-.80, 3.09, .02), "frau", quer=(.90, -.06, .42), querb=(.94, 0, .34), k=1.08, saum=1.62, weit=.045, sitzt=True, frau=True, aermel=.72, blick=(-.12, -.80, .0), bein=False)
    kind = Lage(Person(22, (.0, .47, .02), (-.015, .640, -.035), {1: ((.205, .575, .035), (.245, .455, -.060), (.1, -.5, -.8), (.9, .2, .2), .8), -1: ((-.165, .800, -.150), (-.120, .960, -.225), (.1, .9, -.4), (-.4, .2, .8), .7)},
                       {1: ((.075, .262, -.030), (.080, .055, .055), (.1, 0, -1)), -1: ((-.078, .270, -.080), (-.080, .070, -.030), (-.1, 0, -1))}, (-.02, .858, -.060), "nymphe", blick=(-.25, .1, 0), **KIND), (1.66, .20, -.15), -.95, 2.05)

    def boden(p):
        d = kasten(p, V3(.02, .92, .42), (.62, .92, .46), .03)
        d = smin(d, kasten(p, V3(.02, 1.82, .42), (.70, .07, .54), .03), .02)
        d = smin(d, kasten(p, V3(-1.25, .72, .40), (.95, .74, .62), .06), .02)
        d = smin(d, kasten(p, V3(-1.35, .22, .10), (1.02, .24, .85), .08) - .012 * np.sin(p[:, 0] * 9) * np.sin(p[:, 2] * 8), .03)
        d = smin(d, fels(p, (1.45, .06, -.05), (.75, .24, .62), 6), .05)
        return smax(d, -.02 - p[:, 1], .02)

    def schal(p):
        k = ell(p, V3(-.82, 3.24, .10), V3(.27, .24, .26)) - .012 * falte(p[:, 0] * 40 + p[:, 1] * 30)
        k = smax(k, -(p[:, 2] + .06 + .55 * (p[:, 0] + .82) * -1.2), .02)
        # Achseltuch und Bausch an den Ärmeln
        b = bahn(p, ((-.60, 2.72, .20), (-.86, 2.70, -.16), (-1.18, 2.72, -.06), (-1.42, 2.62, .12)), (.09, .10, .11, .09), 4, .25, 1)
        return smin(k, b, .03)

    def buch(p):
        q = rot_z(rot_x(p - V3(-1.58, 1.50, -.62), -.28), .12)
        d = np.minimum(kasten(q, V3(0, 0, 0), (.36, .035, .24), .006), kasten(q, V3(0, -.034, 0), (.38, .010, .26), .004))
        return np.minimum(smax(d, -kapsel(q, V3(0, .055, -.3), V3(0, .055, .3), .030), .01), kapsel(p, V3(-1.16, 1.86, -.62), V3(-1.02, 2.30, -.52), .012, .020))
    B = Lage(Form(bildnis, (-1.0, -1.50, -.42), (1.0, 2.44, .22)), (.02, 3.18, .55), .10, 1.0)
    T = person(frau, .0135, 13000, 4500) + [(Form(boden, (-2.45, -.05, -.85), (2.25, 1.95, 1.10)), .024, 2500), *person(kind, .0105, 5500, 2600), (B, .0120, 12000), (Lage(Form(koenigin, (-.5, -.66, -.34), (.5, .66, -.02)), (.02, 3.18, .55), .10, 1.0), .0062, 6500),
         (Form(schal, (-1.65, 2.4, -.35), (-.4, 3.6, .5)), .0125, 3500), (Form(buch, (-2.05, 1.25, -.95), (-.9, 2.4, -.3)), .011, 500)]
    GL = ((.46, 4.14, .38), (.84, 3.84, .30), (1.08, 3.36, .22), (1.18, 2.84, .10), (1.02, 2.40, .18), (.92, 1.92, .22)), (.10, .18, .22, .22, .19, .10)
    GU = ((1.05, 1.72, .30), (1.38, 1.36, .40), (1.80, 1.30, .36), (2.12, 1.06, .20), (2.22, .72, .10)), (.12, .19, .20, .18, .06)
    GR = ((-.46, 4.06, .38), (-.80, 3.96, .34), (-1.02, 3.70, .40), (-1.10, 3.46, .44)), (.09, .17, .18, .08)
    T.append((Form(lambda p: smin(smin(laubkern(p, *GL), laubkern(p, *GU), .02), laubkern(p, *GR), .02), (-1.4, .5, -.2), (2.5, 4.4, .75)), .022, 2600))
    L = lambda f, a: [gewinde(*GL, 7, 145 * f, .195 * a), gewinde(*GU, 8, 145 * f, .195 * a), gewinde(*GR, 9, 145 * f, .195 * a), zweig(f, a),
                      # Prachtgewand: vom Schoß nach vorn über die Sockelkante, links über den Altar, rechts über die Bank
                      tuch(((-.42, 1.80, -.10), (-.12, 1.72, -.62), (.04, 1.22, -.98), (.10, .66, -1.14), (.10, .14, -1.26), (.06, -.22, -1.40)), (.38, .46, .54, .60, .62, .46), ((0, 1, -.1), (0, .9, -.6), (0, .3, -1), (0, .25, -1), (0, .3, -1), (0, 0, -1)), f, 7, .080, .6, .16, (44, 40), auf=.5),
                      tuch(((-.30, 1.86, .16), (.18, 1.84, -.16), (.50, 1.44, -.50), (.72, .86, -.76), (1.00, .34, -.96), (1.30, .08, -1.12)), (.34, .42, .48, .50, .46, .30), ((.2, 1, -.2), (.4, 1, -.5), (.5, .6, -.8), (.4, .4, -.9), (.3, .8, -.7), (.2, 1, -.4)), f, 6, .085, 2.0, .16, auf=.4),
                      tuch(((-.78, 1.72, -.34), (-.72, 1.50, -.90), (-.66, 1.00, -1.14), (-.66, .46, -1.22), (-.72, .04, -1.32)), (.34, .42, .48, .52, .50), ((-.1, 1, -.3), (-.1, .7, -.8), (-.1, .2, -1), (-.1, .2, -1), (-.1, .5, -1)), f, 7, .080, 3.1, .16, auf=.5),
                      tuch(((-1.30, 1.44, .0), (-1.52, 1.02, -.46), (-1.74, .56, -.76), (-1.98, .16, -.86), (-2.20, .02, -.96)), (.34, .44, .46, .40, .24), ((-.2, 1, -.3), (-.3, .7, -.7), (-.3, .5, -.8), (-.3, .9, -.5), (0, 1, -.3)), f, 6, .080, 4.0, .14, auf=.3),
                      # Fahnentuch am Boden links
                      tuch(((.92, .52, -.66), (1.32, .30, -.92), (1.74, .16, -1.02), (2.10, .02, -1.06), (2.30, -.16, -1.02)), (.34, .40, .36, .30, .14), ((.1, 1, -.5), (.1, .9, -.6), (.2, .9, -.6), (.4, .8, -.5), (.9, .3, -.3)), f, 5, .095, 5.2, .12),
                      # Kopftuch im Wind
                      tuch(((-.86, 3.36, .10), (-1.08, 3.26, .24), (-1.38, 3.20, .22), (-1.66, 3.08, .16), (-1.90, 3.18, .10), (-2.06, 3.12, .08)), (.10, .15, .15, .13, .12, .07), ((0, .4, -1), (0, .5, -1), (0, .6, -1), (0, .5, -1), (0, .7, -1), (0, .5, -1)), f, 4, .040, 1.2, .02, (30, 16))]
    return T, L, BRONZE


def zweig(f, a):
    """Lorbeerzweige in und auf der Krone"""
    r = np.random.default_rng(3)
    P = []
    for b, n in ((V3(.02, 5.60, .50), 20), (V3(.26, 5.12, .42), 9), (V3(-.24, 5.10, .44), 9), (V3(-.38, 4.86, .40), 6)):
        n = max(int(n * f), 4)
        o = V3(.02, 4.80, .48)
        u = np.linspace(.35, 1, n)
        w = r.uniform(0, 6.28, n)
        t = ein(b - o)
        D = np.stack([np.cos(w), np.zeros(n), np.sin(w)], 1) * .75 + t
        P.append(blaetter(o + (b - o) * u[:, None], D, np.stack([-np.cos(w), np.full(n, 1.5), -np.sin(w)], 1), r.uniform(.12, .19, n) * a ** .5, .026 * a, .12))
    return np.concatenate([x[0] for x in P]), np.concatenate([x[1] for x in P])


# ---------------------------------------------------------------------------------------------------------------- Sandsteingruppen von 1907
def wild():
    ross = Lage(Meerross(31, dict(kruppe=(0, .62, .50), bauch=(0, .98, .14), brust=(0, 1.50, -.24), hals=[(0, 1.86, -.20), (0, 2.38, -.06), (0, 2.74, -.06)], ganasche=(0, 2.60, -.24), maul=(0, 2.78, -.78), ohr=(0, 3.00, .10),
                                  vr=[(.24, 1.52, -.46), (.27, 1.86, -1.18), (.26, 1.08, -1.46), (.26, .80, -1.38)], vl=[(-.24, 1.44, -.48), (-.27, 1.66, -1.16), (-.26, .90, -1.32), (-.26, .64, -1.20)]), 1.0), (.10, 0, .30), math.pi / 2 - .12, 1.0)
    mann = mensch(3.05, 32, (-.56, .98, -.22), (-.62, 1.66, -.26),
                  {1: ((-.12, 2.26, -.34), (-.52, 2.58, -.40), (-.85, .25, .1), (.1, .8, -.6), 1.0), -1: ((-1.22, 2.02, -.26), (-1.02, 2.48, -.42), (.9, .3, .1), (-.1, .8, -.6), 1.0)},
                  {1: ((-.26, .72, -.86), (-.34, .05, -.62), (0, 0, -1)), -1: ((-.92, .66, -.84), (-1.05, .0, -.50), (0, 0, -1))},
                  (-.68, 2.30, -.36), "sophokles", quer=(1, .10, -.10), k=1.14, saum=.72, weit=.02, sitzt=True, aermel=.62, mehr=flussbart, blick=(.05, -.40, -.10), bein=False)

    def keule(p):
        d = kapsel(p, V3(-.44, 2.58, -.46), V3(-1.62, 2.74, .10), .052, .125)
        t, a = g.laengs(p, (-.44, 2.58, -.46), (-1.62, 2.74, .10))
        return d - .020 * np.clip(np.sin(t * 21 + 2 * np.sin(a * 2)) * np.sin(a * 3 + t * 5), 0, 1)

    def wasser(p):
        d = fels(p, (-.05, .28, .10), (1.55, .52, .78), 9, 1.0)
        d = smin(d, woge(p, (.66, .60, .0), .60, 1.25, 1, .4), .06)
        d = smin(d, bahn(p, ((-.10, 1.02, .25), (.30, .62, -.10), (.18, .30, -.55), (-.22, .10, -.80)), (.30, .30, .26, .16), 7, .13, 1), .08)
        d = smin(d, bahn(p, ((-.40, 1.05, .45), (-.95, .72, .42), (-1.35, .34, .20), (-1.52, .06, -.10)), (.28, .32, .28, .14), 7, .13, 3), .08)
        d = smin(d, bahn(p, ((-.60, .62, -.55), (-.52, .32, -.84), (-.30, .06, -.98)), (.20, .22, .16), 6, .15, 4), .06)
        for P, r0, z in ((((-.30, .62, -.70), (-.62, .24, -.92), (-1.10, .12, -.86), (-1.52, .30, -.62), (-1.78, .62, -.52)), .19, 1), (((-.95, .56, -.66), (-1.30, .30, -.30), (-1.62, .20, .20), (-1.78, .46, .55)), .18, 2)):
            d = smin(d, schweif(p, P, r0, z, .52), .04)
        return smax(d, -.02 - p[:, 1], .02)

    B = lambda f, a: [  # Rock fällt vom Gürtel über beide Knie bis auf die Woge
        tuch(((-.58, 1.12, -.50), (-.58, 1.10, -.80), (-.58, .92, -1.10), (-.60, .52, -1.19), (-.66, .16, -1.12)), (.36, .46, .54, .58, .60), ((0, 1, -.3), (0, 1, -.6), (0, .5, -1), (0, .1, -1), (0, .1, -1)), f, 8, .075, 1.9, .07, (36, 44), auf=.5),
        # Mantel über der Schulter, im Sturm nach hinten geweht; ein Ende um die Hüfte
        tuch(((-.30, 1.98, -.44), (-.42, 2.10, -.10), (-.74, 1.98, .12), (-1.10, 1.74, .30), (-1.44, 1.62, .34), (-1.78, 1.80, .30), (-2.00, 1.72, .26)), (.14, .20, .27, .33, .36, .30, .14), ((.2, .4, -1), (0, 1, 0), (-.3, .5, .8), (-.5, .7, -.6), (-.2, .7, -.8), (.2, .7, -.8), (0, .8, -.7)), f, 5, .075, 1.1, .05, (44, 28)),
        tuch(((-.16, 1.06, -.36), (-.28, 1.16, -.62), (-.60, 1.14, -.76), (-.94, 1.06, -.66), (-1.20, .80, -.44), (-1.36, .44, -.34)), (.18, .22, .23, .24, .26, .16), ((.8, .4, -.6), (.3, .6, -.9), (0, .6, -.9), (-.3, .6, -.8), (-.9, .5, -.5), (-1, .3, -.3)), f, 4, .055, 2.6, .05, (38, 22))]
    return [(ross, .0140, 15000), *person(mann, .0120, 12000, 4500), (Form(wasser, (-2.3, -.05, -1.30), (1.75, 1.60, 1.10)), .0175, 9000), (Form(keule, (-1.9, 2.4, -.7), (-.3, 2.95, .35)), .012, 900)], B, BILD


def ruhe():
    ross = Lage(Meerross(41, dict(kruppe=(0, .72, .62), bauch=(0, .98, .12), brust=(0, 1.42, -.48), hals=[(0, 1.80, -.42), (0, 2.34, -.34), (0, 2.68, -.42)], ganasche=(0, 2.50, -.56), maul=(0, 2.26, -1.02), ohr=(0, 3.04, -.46),
                                  vr=[(.24, 1.36, -.72), (.27, 1.50, -1.42), (.26, .82, -1.62), (.26, .56, -1.52)], vl=[(-.24, 1.30, -.72), (-.27, 1.36, -1.36), (-.26, .70, -1.46), (-.26, .46, -1.34)])), (-.05, 0, .28), -math.pi / 2 + .10, 1.0)
    frau = mensch(2.95, 42, (.52, 1.28, -.20), (.58, 1.93, -.20),
                  {1: ((1.06, 1.80, -.14), (1.30, 1.42, -.30), (.35, -.8, -.4), (.8, .3, -.3), .55), -1: ((.12, 1.86, -.44), (.10, 1.62, -.82), (-.45, .2, -.9), (-.2, 1, .1), .45)},
                  {1: ((.62, 1.18, -.92), (.86, .46, -.86), (.3, -.45, -1)), -1: ((.24, 1.22, -.90), (.50, .50, -.98), (.2, -.45, -1))},
                  (.56, 2.56, -.26), "nymphe", quer=(.98, -.05, -.05), k=1.04, saum=.80, weit=.018, sitzt=True, frau=True, aermel=.55, blick=(.14, .28, -.08))

    def wasser(p):
        d = fels(p, (.10, .20, .10), (1.60, .42, .78), 12)
        d = smin(d, bahn(p, ((.50, .95, .45), (.92, .66, .35), (1.30, .30, .12), (1.52, .05, -.12)), (.34, .34, .28, .14), 7, .13, 1), .08)
        # Schilf und fallendes Wasser unter der Brust tragen die Vorderbeine
        r = np.random.default_rng(5)
        for i in range(24):
            u = i / 23
            x, z = -.26 - 1.20 * u + r.uniform(-.05, .05), -.36 + .62 * r.uniform(0, 1) - .10 * u
            h = np.interp(u, [0, .5, 1], [1.05, .98, .62]) * r.uniform(.8, 1.05)
            A = [(x + .10, h, z), (x + .02, h * .6, z - .05), (x - .02, h * .25, z - .03), (x, .02, z)]
            d = dazu(d, p, A, .09, .03, lambda e: kette(e, A, [.045, .062, .070, .085], .03) - .010 * falte(e[:, 0] * 70 + 9 * e[:, 1] + i))
        for i in range(7):
            x = -.55 - .15 * i
            d = smin(d, kapsel(p * V3(1, 1, 2.2), V3(x, .10, -.50 * 2.2), V3(x - .16 * math.sin(i * 1.9), .72 + .12 * math.cos(i * 2.3), -.52 * 2.2), .050, .012) / 1.6, .02)
        for P, r0, z in ((((.86, .52, -.62), (1.02, .22, -.86), (1.46, .12, -.84), (1.92, .24, -.62), (2.16, .50, -.50)), .19, 3), (((.40, .55, -.70), (.62, .20, -.96), (.98, .08, -1.02), (1.30, .02, -1.00)), .15, 4)):
            d = smin(d, schweif(p, P, r0, z, .52), .04)
        return smax(d, -.02 - p[:, 1], .02)

    def horn(p):
        """Füllhorn mit Früchten und Blüten vor dem Hals des Pferdes"""
        P = ((.46, 1.16, -.92), (.30, 1.22, -1.02), (.10, 1.42, -1.00), (-.08, 1.66, -.88))
        d = kette(p, P, (.030, .075, .125, .185), .04)
        u, a = g.laengs(p, P[1], P[3])
        d = d - .012 * np.cos(u * 26 + a)
        o = V3(-.12, 1.72, -.86)
        r = np.random.default_rng(8)
        for i in range(24):
            v = r.normal(size=3) + V3(-.4, .7, -.4)
            c = o + ein(v) * r.uniform(.10, .19)
            q = p - c
            s = float(r.uniform(.045, .075))
            e = np.linalg.norm(q, axis=1) - s
            if i % 3 == 0:
                e = e - .012 * np.cos(5 * np.arctan2(q[:, 0], q[:, 1]) + i)
            d = smin(d, e, .008)
        return d
    B = lambda f, a: [  # weites Tuch vom Rücken über den Arm in tiefem Bogen bis zum Schweif, dazu die Bahn über den Knien
        tuch(((.22, 2.14, -.10), (.44, 2.24, .02), (.80, 2.20, .04), (1.16, 1.94, .00), (1.42, 1.50, -.14), (1.42, 1.02, -.34), (1.20, .62, -.62), (.98, .34, -.86)), (.14, .20, .24, .28, .32, .34, .28, .14), ((0, .9, .3), (0, 1, .2), (.2, .9, -.3), (.7, .6, -.5), (.9, .3, -.6), (.7, .3, -.8), (.4, .6, -.8), (.2, .7, -.7)), f, 5, .075, .9, .05, (48, 28)),
        tuch(((1.36, 1.36, -.36), (1.10, 1.26, -.66), (.78, 1.30, -.94), (.44, 1.34, -1.02), (.16, 1.22, -.92), (.04, .96, -.70)), (.16, .24, .28, .28, .24, .14), ((.6, .5, -.7), (.3, .6, -.8), (.1, .7, -.8), (0, .6, -.9), (-.4, .5, -.8), (-.8, .3, -.5)), f, 4, .055, 2.2, .06, (38, 24)),
        gewinde([V3(.555, 2.68, -.22) + V3(.20 * math.sin(w), .03 * math.cos(3 * w), -.21 * math.cos(w)) for w in np.linspace(-3.0, 3.0, 9)], [.030] * 9, 13, 95 * f, .115 * a, -.5)]
    return [(ross, .0140, 15000), *person(frau, .0118, 12000, 4500), (Form(wasser, (-1.75, -.05, -1.35), (2.65, 1.40, 1.05)), .0175, 8500), (Form(horn, (-.42, 1.0, -1.25), (.6, 2.1, -.55)), .0100, 3500)], B, BILD


# ------------------------------------------------------------------------------------------------------------------------------ Sockel
def schrift(zeilen, hoehe, sperr=.12, schnitt="NotoSerif-SemiBold.ttf"):
    """Zeilen als Abstandsfeld: liefert f(x, y) in Metern, innen negativ; Mitte im Nullpunkt, vom Betrachter (bei -z) aus lesbar"""
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import distance_transform_edt, map_coordinates
    art = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "godot", "assets", "fonts", schnitt), 64)
    zeilen = [(z, h) if h else (z, 1.0) for z, h in ((z if isinstance(z, tuple) else (z, 1.0)) for z in zeilen)]
    px = hoehe / 46                                                 # Versalhöhe bei 64 Punkt rund 46 Bildpunkte
    M, y = [], 40
    for z, h in zeilen:
        x, B = 0, []
        for c in z:
            B.append((c, x))
            x += art.getlength(c) + 64 * sperr
        im = Image.new("L", (int(x) + 20, 96))
        d = ImageDraw.Draw(im)
        for c, u in B:
            d.text((u + 6, 6), c, 255, art)
        im = im.resize((max(int(im.width * h), 1), max(int(im.height * h), 1)), Image.LANCZOS)
        M.append((im, y))
        y += int(74 * h)
    w = max(m.width for m, _ in M) + 80
    I = Image.new("L", (w, y + 60))
    for m, v in M:
        I.paste(m, ((w - m.width) // 2, v - int(14 * m.height / 96)))
    A = np.asarray(I) > 127
    F = (distance_transform_edt(~A) - distance_transform_edt(A)) * px

    def f(x, y):
        # +x liegt für den Betrachter links
        return map_coordinates(F, [A.shape[0] / 2 - y / px, A.shape[1] / 2 - x / px], order=1, mode="nearest")
    f.breite, f.hoehe = A.shape[1] * px, A.shape[0] * px
    return f


def tafel(o, zeilen, hoehe, b, h, blick=0.0):
    """Bronzetafel mit erhabener Schrift, Rahmen und vier Rosetten; o Mitte der Rückseite"""
    t = schrift(zeilen, hoehe)

    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        d = kasten(p, V3(0, 0, -.012), (b, h, .014), .004)
        ra = np.abs(np.maximum(np.abs(x) - b + .030, np.abs(y) - h + .030)) - .012
        d = smin(d, np.maximum(ra, np.abs(z + .030) - .009), .005)
        d = np.minimum(d, np.maximum(t(x, y), np.abs(z + .030) - .008))
        m = np.stack([np.abs(x), np.abs(y), z], 1)
        return smin(d, ell(m, V3(b - .070, h - .070, -.026), V3(.022, .022, .018)), .004)
    return Lage(Form(f, (-b - .02, -h - .02, -.05), (b + .02, h + .02, .01)), o, blick, 1.0)


def umriss_pfeiler():
    """Grundriss des Bronzesockels in der Kanzel: gewölbte Mitte, Rücklagen, eingezogene Flügel; hinten der Halbkreis der Kanzel"""
    b = np.linspace(0, 1, 11)[:, None]
    A, B, C = (np.array(v) for v in ((3.12, -.62), (2.30, -.40), (1.52, -.80)))
    fl = (1 - b) ** 2 * A + 2 * b * (1 - b) * B + b ** 2 * C
    w = np.linspace(-1, 1, 25)
    tr = np.stack([-1.18 * w, -1.08 - .38 * (1 - w ** 2)], 1)
    l = np.concatenate([fl, [(1.52, -.95), (1.18, -.95)], tr])
    r_ = np.concatenate([fl, [(1.52, -.95), (1.18, -.95)]])[::-1] * (-1, 1)
    h = [(-3.12 * math.cos(a), -.25 + 3.12 * math.sin(a)) for a in np.linspace(0, math.pi, 41)]
    return np.concatenate([l, r_, h])


def umriss_block(a, b, vor=.0, br=.42):
    """Rechteck mit vorgezogenen Ecklisenen"""
    P = [(a + vor, -b - vor), (a - br, -b - vor), (a - br, -b), (-a + br, -b), (-a + br, -b - vor), (-a - vor, -b - vor),
         (-a - vor, -b + br), (-a, -b + br), (-a, b - br), (-a - vor, b - br), (-a - vor, b + vor), (-a + br, b + vor), (-a + br, b), (a - br, b), (a - br, b + vor), (a + vor, b + vor),
         (a + vor, b - br), (a, b - br), (a, -b + br), (a + vor, -b + br)]
    return np.array(P)


def ziehen(P, prof, nur=None):
    """Profil (d nach außen, y) um den Grundriss P (x, z) führen, Gehrung an den Ecken; gibt Ecken, Normalen und UV zurück. nur: Gewicht der Ausladung je Punkt"""
    n = len(P)
    e = np.roll(P, -1, 0) - P
    e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    no = np.stack([e[:, 1], -e[:, 0]], 1)
    fl = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    no = no if fl > 0 else -no
    m = no + np.roll(no, 1, 0)
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    g_ = np.maximum((m * no).sum(1), .35)[:, None]
    if nur is not None:
        g_ = g_ / np.maximum(nur, 1e-3)[:, None]
    R = [np.stack([P[:, 0] + m[:, 0] * d / g_[:, 0], np.full(n, y), P[:, 1] + m[:, 1] * d / g_[:, 0]], 1) for d, y in prof]
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    E, N, U = [], [], []
    for a, b in zip(R[:-1], R[1:]):
        for i in range(n):
            j = (i + 1) % n
            q = [a[i], a[j], b[j], b[i]]
            f = np.cross(q[2] - q[0], q[3] - q[1])
            l = np.linalg.norm(f)
            if l < 1e-9:
                continue
            f = f / l
            f = f if f[0] * no[i][0] + f[2] * no[i][1] + f[1] * .3 * np.sign(b[i][1] - a[i][1] + 1e-9) * 0 > -1e-6 else -f
            # weiche Rundung, wo die Nachbarkante nur leicht abbiegt
            ni, nj = f.copy(), f.copy()
            for k, z in ((i, ni), (j, nj)):
                if (no[k] * no[k - 1]).sum() > .93:
                    h = math.hypot(f[0], f[2])
                    z[0], z[2] = m[k] * h
            v = [(u[i], a[i][1]), (u[i + 1], a[j][1]), (u[i + 1], b[j][1]), (u[i], b[i][1])]
            for c in ((0, 1, 2), (0, 2, 3)):
                E.append([q[x] for x in c])
                N.append([(ni, nj, nj, ni)[x] for x in c])
                U.append([v[x] for x in c])
    return np.array(E), np.array(N), np.array(U), R[-1]


def deckel(P, y):
    """ebene Oberseite eines Umrisses (x, z)"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "landmarks"))
    from lmlib import ear_clip
    T = np.array(ear_clip([tuple(v) for v in P[:, [0, 2]]]))
    E = P[T].copy()
    E[..., 1] = y
    N = np.zeros_like(E)
    N[..., 1] = 1
    return E, N, np.stack([E[..., 0], E[..., 2]], 2)


def sockel_pfeiler(f):
    P = umriss_pfeiler()
    if f < 1:
        P = P[np.unique(np.r_[np.arange(0, len(P), 3 if f > .3 else 6), 10, 11, 12, 13, 25, 37, 38, 39, 48, 49, 89])]
    vorn = np.clip((-.30 - P[:, 1]) / .2, 0, 1)
    w = [(.07, -1.72), (.07, -1.54), (.03, -1.49), (0, -1.46), (0, -.66), (.03, -.62), (.05, -.56), (.10, -.53), (.13, -.50), (.13, -.42), (.10, -.395), (-.02, -.385)]
    o = [(-.10, -.385), (-.10, -.060), (-.12, -.018), (-.17, 0)]
    if f < .3:
        w, o = [(.05, -1.72), (.0, -1.5), (0, -.62), (.12, -.50), (.12, -.40), (-.02, -.385)], [(-.10, -.385), (-.12, 0)]
    a, b, c, R = ziehen(P, w, vorn)
    d, e, g_, Q = ziehen(P, o, np.maximum(vorn, .3))
    h, i, j = deckel(Q, 0.0)
    k, l, m = deckel(R, -.385)
    return [(a, b, c), (d, e, g_), (h, i, j), (k, l, m)]


def sockel_block(f):
    P = umriss_block(1.80, 1.08, .05, .44)
    w = [(.10, -2.45), (.10, -1.50), (.06, -1.46), (.0, -1.42), (.0, -1.12), (.03, -1.09), (.05, -1.05), (.10, -1.01), (.15, -.98), (.15, -.91), (.12, -.885), (.02, -.86), (-.20, -.80)]
    o = [(.10, -.80), (.10, -.72), (.06, -.70), (-.05, -.695)]
    if f < .3:
        w, o = [(.10, -2.45), (.10, -1.48), (0, -1.42), (0, -1.10), (.14, -.98), (.14, -.90), (-.20, -.80)], [(.08, -.80), (.08, -.70), (-.05, -.695)]
    a, b, c, R = ziehen(P, w)
    d, e, g_, Q = ziehen(umriss_block(1.50, .80, 0, .4)[[0, 5, 10, 15]], o)
    return [(a, b, c), (d, e, g_), deckel(R, -.80), deckel(Q, -.695)]


def tropfstein(p):
    """oberer Sockelblock: Kanten gerundet, von oben hängt Tropfstein über die Ansichten"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    d = kasten(p, V3(0, -.35, 0), (1.46, .37, .76), .05)
    seite = np.abs(z) / .76 > np.abs(x) / 1.46
    u = np.where(seite, x + np.sign(z) * 7, z + np.sign(x) * 17)
    d_ = np.zeros(len(p))
    for w, l, ph in ((.105, .30, 0.0), (.062, .20, 1.7)):
        c = u / w + ph
        i = np.floor(c)
        la = .06 + l * (.5 + .5 * np.sin(i * 2.39 + 1.3 * ph)) * (.55 + .45 * np.sin(i * .7))
        q = np.abs(c - i - .5) * 2
        t = np.clip((y + la) / .10, 0, 1)
        d_ = np.maximum(d_, .050 * np.sqrt(np.clip(1 - (q / (.25 + .75 * t)) ** 2, 0, 1)) * (y > -la) * np.minimum(1, (y + la) / .03))
    return d - d_ * (y < -.02)


def wassermaske(p):
    """bärtiger Flussgott als Maske über dem Wasserbecken"""
    h = p / 2.9
    m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
    k = flussbart(h, kopf(h, "sophokles", 1.0), [.3, .8, 1.5, 2.0]) * 2.9
    for i in range(5):
        w = .35 + .42 * i
        k = smin(k, kette(p, [(sx * .13 * math.sin(w), .05 + .15 * math.cos(w), .02) for sx in (1,)] + [(.27 * math.sin(w), .05 + .27 * math.cos(w), -.04), (.33 * math.sin(w + .25), .05 + .31 * math.cos(w + .25), -.09)], (.050, .042, .012), .02), .015)
        k = smin(k, kette(p, [(-.13 * math.sin(w), .05 + .15 * math.cos(w), .02), (-.27 * math.sin(w), .05 + .27 * math.cos(w), -.04), (-.33 * math.sin(w + .25), .05 + .31 * math.cos(w + .25), -.09)], (.050, .042, .012), .02), .015)
    return smin(k, ell(m, V3(0, -.02, .06), V3(.24, .30, .12)), .03)


def namensschild():
    t = schrift((("KÖNIGIN", .8), "CAROLA-", "BRÜCKE"), .086, .06)

    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        m = np.stack([np.abs(x), y, z], 1)
        d = ell(p, V3(0, 0, 0), V3(.42, .29, .070))
        d = smin(d, np.maximum(t(x, y - .005), d - .013), .003)
        d = smin(d, rahmen_oval(p, .44, .31, -.045, .036, .7, 36), .012)
        for c, R, anf, sinn, zm, w in (((.40, .20), .11, 2.3, -1, -.05, .034), ((.38, -.24), .12, -2.3, 1, -.06, .036)):
            d = smin(d, spirale(m, c, R, .16, 9.0, anf, sinn, zm, w), .015)
        d = smin(d, blatt(m, (.05, -.30, -.04), (.20, -.38, -.09), (.36, -.40, -.05), .034), .015)
        return smin(d, krone(p * V3(1, 1, 1), (0, .335, -.02), .150, .26), .012)
    return Form(f, (-.62, -.52, -.20), (.62, .68, .02))


def muscheln(p):
    """Muschelbögen über den Ecklisenen, vorn und hinten"""
    m = np.stack([np.abs(p[:, 0]) - 1.60, p[:, 1] + .885, -np.abs(p[:, 2]) + 1.00], 1)
    x, y, z = m[:, 0], m[:, 1], m[:, 2]
    w = np.arctan2(x, y + .02)
    r = np.hypot(x, y + .02)
    d = np.maximum(r - .235 - .010 * np.cos(w * 13), np.abs(z) - .070 - .030 * np.cos(w * 13) * np.clip(r / .2, 0, 1))
    d = smin(d, np.hypot(r - .255, z + .02) - .034, .01)
    return np.maximum(d, -y) * .85


def sockel_teile(n):
    """Sockelschmuck: (Funktion, Zelle, Dreiecke, Stoff) und die gezogenen Teile"""
    if mat_hoch(n):
        v = lambda p: spirale(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2] + .30], 1), (2.62, -.185), .215, .17, 9.5, -1.5, 1, -.40, .080)
        return [(Form(v, (2.2, -.42, -.90), (2.95, .12, -.22)), .012, 1100, BILD), (Form(v, (-2.95, -.42, -.90), (-2.2, .12, -.22)), .012, 1100, BILD)], sockel_pfeiler
    titel = "BEWEGTE" if n == "WILD" else "RUHIGE"
    return [(Form(tropfstein, (-1.56, -.76, -.86), (1.56, .03, .86)), .0170, 5500, BILD), (Form(muscheln, (1.28, -.92, -1.12), (1.90, -.60, -.88)), .011, 900, BILD), (Form(muscheln, (-1.90, -.92, -1.12), (-1.28, -.60, -.88)), .011, 900, BILD),
            (Form(muscheln, (1.28, -.92, .88), (1.90, -.60, 1.12)), .015, 500, BILD), (Form(muscheln, (-1.90, -.92, .88), (-1.28, -.60, 1.12)), .015, 500, BILD),
            (Lage(namensschild(), (0, -.42, -.80), .0, 1.0), .0072, 7000, BILD), (Lage(Form(wassermaske, (-.42, -.55, -.30), (.42, .45, .20)), (0, -1.20, -1.10), 0, .78), .0085, 3500, BILD),
            (tafel((.84, -1.265, -1.085), (titel, "ELBE"), .062, .36, .135), .0062, 3600, BRONZE), (tafel((-.84, -1.265, -1.085), ("OFFERMANN", ("1907", .9)), .050, .36, .135), .0062, 3600, BRONZE)], sockel_block


GRUPPEN = {"ELBE": elbe, "DRESDA": dresda, "WILD": wild, "RUHE": ruhe}


# ------------------------------------------------------------------------------------------------------------------------------- Bauen
def netz(fn, h):
    """Surface Nets ohne Normalen; die rechnet bauen() erst nach dem Ausdünnen"""
    alt, figuren.normalen = figuren.normalen, lambda f, V, e=.004: _richtung(f, V)
    try:
        V, _, F = figuren.netz(fn, int(math.ceil((fn.hi[1] - fn.lo[1]) / h)))
    finally:
        figuren.normalen = alt
    return V, F


def _richtung(f, V):
    """grobe Außenrichtung aus drei statt sechs Auswertungen, sie dient nur dem Umlaufsinn"""
    e = .01
    a = figuren.werte(f, V)
    return np.stack([figuren.werte(f, V + np.eye(3)[i] * e) - a for i in range(3)], 1)


def duenn(V, F, ziel):
    L = strahl.laden("stufen.c")
    v, t = np.ascontiguousarray(V, float), np.ascontiguousarray(F, np.int32).copy()
    neu = np.zeros(len(v), np.int32)
    n = L.verringere(v.ctypes.data_as(ct.c_void_p), len(v), t.ctypes.data_as(ct.c_void_p), len(t), int(min(ziel, len(t))), ct.c_double(1e9), ct.c_double(1.0), neu.ctypes.data_as(ct.c_void_p))
    return v, t[:n].copy()


def rein(k, mat, P, N, teil=0, U=None):
    """Dreiecke (n, 3, 3) der Gruppe in ein Kit; Umlauf nach der Normalen gerichtet"""
    P, N = np.asarray(P, float).copy(), np.asarray(N, float).copy()
    c = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    f = np.einsum("ij,ij->i", c, N.sum(1)) < 0
    P[f], N[f] = P[f][:, [0, 2, 1]], N[f][:, [0, 2, 1]]
    if U is not None:
        U = np.array(U, float)
        U[f] = U[f][:, [0, 2, 1]]
    p, n = P.reshape(-1, 3), N.reshape(-1, 3)
    q = np.stack([-p[:, 2], p[:, 0], p[:, 1]], 1)
    m = len(q)
    neu = {"p": q, "n": np.stack([-n[:, 2], n[:, 0], n[:, 1]], 1), "uv": U.reshape(-1, 2) if U is not None else np.stack([.675 + np.clip((p[:, 0] + .7 * p[:, 2]) * .12, -.42, .42), p[:, 1] + .3 * p[:, 2]], 1), "uv2": np.stack([np.maximum(-p[:, 1], .0) + 1.0, p[:, 1] + 1.75], 1),
           "c": np.tile(V3(1, 4 / 16, 0)[None].tolist()[0] + [0.0], (m, 1))}
    b = k._bucket(mat, teil * k.chunk)
    for s, x in neu.items():
        x = np.asarray(x, np.float32)
        b[s] = x if not len(b[s]) else np.concatenate([b[s], x])


def bauen(n, grob=1.0, t0=0.0, stufen_="nmf"):
    T, laub, mat = GRUPPEN[n]()
    K = {s: Kit(1000.0) for s in stufen_}
    S, zug = sockel_teile(n)
    roh = 0
    for i, (fn, zelle, ziel, *m) in enumerate([(*x, mat, i // 5) for i, x in enumerate(T)] + [(*x, 7) for x in S]):
        zelle *= grob
        m, teil = m
        for s in stufen_:
            # jede Stufe mit eigener Zellgröße; grob gerastert blähen sich dünne Glieder um einen Teil der Zelle, sonst rissen sie ab
            # Personen behalten mehr Dreiecke, damit Hemd und Gürtel auch aus der Ferne als Kleidung zu lesen sind
            mensch_ = isinstance(fn, Lage) and isinstance(fn.fn, Person)
            h = zelle * {"n": 1.0, "m": 1.4 if mensch_ else 2.0, "f": 2.0 if mensch_ else 3.6}[s]
            auf = 0.0 if mensch_ else {"n": 0.0, "m": .10, "f": .22}[s] * h
            fs = Form(lambda p: fn(p) - auf, fn.lo - auf, fn.hi + auf) if auf else fn
            V, F = netz(fs, h)
            if not len(F):
                continue
            if s == "n":
                roh = len(F)
            v, f = duenn(V, F, ziel * (STUFE_PERSON if mensch_ else STUFE)[s])
            i_, f = np.unique(f, return_inverse=True)
            v, f = v[i_], f.reshape(-1, 3)
            N = figuren.normalen(fn, v, {"n": .006, "m": .009 if mensch_ else .014, "f": .014 if mensch_ else .035}[s])
            rein(K[s], m, v[f], N[f], teil)
        print("  %s %d: %d -> %d Dreiecke, zuletzt %d, %.0f s" % (n, i, roh, ziel, len(f), time.time() - t0), flush=True)
    for s in stufen_:
        if laub:
            f, a = {"n": (1.0, 1.0), "m": (.42, 1.45), "f": (.13, 2.4)}[s]
            for P, N in laub(f, a):
                rein(K[s], mat, P, N, 2)
        for P, N, U in zug({"n": 1.0, "m": .42, "f": .13}[s]):
            rein(K[s], STEIN, P, N, 6, U)
    return K


def ablage(n):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "__pycache__", "gruppe_%s.pkl" % n)


def plaetze():
    """Einbauorte im Modellsystem [s, t, y, Grad, 1, 0]; Grad ist die Richtung der Schauseite. Sandsteingruppen am heutigen Standort"""
    import achse as A
    import bau as C
    L = {}

    def setzen(n, P, y, s):
        q = C.W(s, 0, 0) - P
        L[n] = [round(float(v), 4) for v in (P[0], P[1], y, math.degrees(math.atan2(q[1], q[0])), 1, 0)]
    for n, sg in (("ELBE", -1), ("DRESDA", 1)):
        setzen(n, C.W(445.38, sg * 9.45, 0), C.F(445.38) + C.GEH + 1.70, 445.38)
    for n, x, z in (("WILD", 1195.3, -136.8), ("RUHE", 1212.3, -135.9)):
        dx, dz = x - C.MX, z - C.MZ
        P = V3(dx * math.sin(C.MA) - dz * math.cos(C.MA), dx * math.cos(C.MA) + dz * math.sin(C.MA), 0)
        s = min(np.arange(-6, 6, .05), key=lambda s: np.linalg.norm((C.W(s, 0, 0) - P)[:2]))
        setzen(n, P, C.F(s) + C.GEH + 1.80, s)
    return L


def ausgeben(ziel):
    """figuren.glb aus den abgelegten Netzen und die Plätze in carola.json"""
    import json
    import pickle
    import mats
    netze = []
    for n in GRUPPEN:
        netze += [("%s_%s_" % (n, s), k) for s, k in pickle.load(open(ablage(n), "rb")).items()]
    strahl.glb(os.path.join(ziel, "figuren.glb"), netze, mats.MATS, {"n": .05, "m": .2, "f": 1.0}, ohne_uv=(BRONZE, BILD))
    d = os.path.join(ziel, "carola.json")
    J = json.load(open(d))
    J["plaetze"].update(plaetze())
    json.dump(J, open(d, "w"), separators=(",", ":"))
    print(plaetze())


def main():
    import mats
    t0 = time.time()
    arg = sys.argv[sys.argv.index("--") + 1:]
    wahl = lambda w, sonst: next((a.split("=", 1)[1] for a in arg if a.startswith("--%s=" % w)), sonst)
    if wahl("export", ""):
        return ausgeben(wahl("export", ""))
    figuren._straenge = __import__("concurrent.futures").futures.ThreadPoolExecutor(1)
    for n in wahl("nur", ",".join(GRUPPEN)).split(","):
        st = wahl("stufen", "nmf")
        K = bauen(n, float(wahl("grob", 1)), t0, st)
        for s, k in K.items():
            strahl.verdeckung(k, 16, 1.8)
        print(n, {s: k.tris() for s, k in K.items()}, "%.0f s" % (time.time() - t0), flush=True)
        if "--ablegen" in arg:
            import pickle
            pickle.dump(K, open(ablage(n), "wb"), protocol=5)
        bild = wahl("bild", "")
        if bild:
            from PIL import Image
            for s, k in K.items():
                z = strahl.Szene([strahl.felder(k), strahl.ebene("gehwegplatten", -8, 8, -8, 8, -1.70)], mats.MATS)
                for i, (von, nach, w) in enumerate((((8.8, .4, .2), (0, 0, 1.55 if mat_hoch(n) else .55), 0), ((6.4, 6.0, .8), (0, 0, 1.4 if mat_hoch(n) else .55), 0), ((6.4, -6.0, .8), (0, 0, 1.4 if mat_hoch(n) else .55), 0), ((4.2, .3, 2.6), (0, .3, 2.75), 28), ((4.2, -.6, 2.4), (0, -.9, 2.5), 28), ((4.0, 1.2, 1.3), (0, 1.2, 1.0), 34))):
                    if str(i) in wahl("sicht", "012"):
                        kam = {"from": von, "to": nach, "fov": w or (46 if mat_hoch(n) else 34), "size": [1100, 1100], "sun": [float(wahl("sonne", 40)), 48], "himmel": 1.0, "licht": 1.5 if mat_hoch(n) else .8}
                        Image.fromarray(z.bild(kam, 5, float(wahl("faktor", 1)))).save(os.path.join(bild, "%s_%s%d.jpg" % (n.lower(), s, i)), quality=88)
            print("Bilder %.0f s" % (time.time() - t0), flush=True)


def mat_hoch(n):
    return n in ("ELBE", "DRESDA")


if __name__ == "__main__":
    main()
