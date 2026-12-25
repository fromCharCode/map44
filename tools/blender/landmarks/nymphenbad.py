"""Nymphenbad hinter dem Französischen Pavillon des Zwingers: Hof mit Muschelnischen und Nymphen, Schweifbecken, Grottenkaskade
aus dem Wall, zwei Bogentreppen, oberes Brunnenbecken und der Terrassenflügel zur Gemäldegalerie.

Grundriss nach den Kartendaten (Becken, Treppen, Mauern), gemittelt über die Symmetrieachse. Der Hof liegt ebenerdig mit dem
Erdgeschoss des Französischen Pavillons, also rund 3 m über dem Zwingerhof: Das zeigen das Höhenmodell am Nordende und Fotos mit
Personen vor der Wand. Tor, Ecken, Brunnenwände, Kaskade und Beckenrand sind aus drei Fotos mit gelöster Kamera bestimmt und
mit dem amtlichen Oberflächenmodell verglichen: Das Tor steht fast quer zur Stirnwand und blickt zur Mitte des Hofs.

Eigenes Achsensystem (u, v): u = 0 Mittelachse, u > 0 zur Bogengalerie, v wie z im Zwinger-Raster; um 1,9° gegen das Raster gedreht.
"""
import math

import numpy as np

import figuren_fein  # noqa: F401  (trägt Nymphen und Gruppen ein)
from grotte import *
from lmlib import *
from zwinger import BAL, BODEN, E0, E1, TER, Zwinger
from zwinger_terrassen import muschel, steigbruestung, wand_kol, zug
from zwingerhof import _schrumpf, _umlauf, flaeche

INFO = {"file": "nymphenbad.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 60.0,
        "notes": "Nymphenbad: Hof mit Nischenfiguren, Schweifbecken, Kaskade, Bogentreppen, Terrassenflügel zur Gemäldegalerie."}
YB = 2.90                                   # Hofboden, eine flache Stufe unter dem Erdgeschoss des Pavillons
YK, YG = 7.74, 8.30                         # Kämpfer der Kapitelle, Unterkante des Hauptgesimses
YB2 = 9.26                                  # Oberkante der schwarzen Sockelbank, darauf stehen Balustrade und Vasen
WU, VS, VN = 10.95, 115.6, 135.3            # halbe Hofbreite, Wandfuß am Pavillon, Ende der geraden Längswand
CO, SI = math.cos(math.radians(1.92)), math.sin(math.radians(1.92))
# Stirnseite, Hälfte u > 0: gerundete Ecke mit zwei Nischen, Tor zur Bogentreppe, Brunnenwand bis zum Säulenpaar an der Kaskade
ECK = [(WU, VN), (10.88, 135.95), (10.6, 136.65), (10.15, 137.25), (9.6, 137.65), (8.9, 137.85), (8.0, 137.95), (6.75, 137.95)]
TOR_A, TOR_B = (6.75, 137.95), (5.85, 140.65)
FRONT = [TOR_B, (5.35, 141.1), (4.72, 141.62), (4.2, 142.05), (3.75, 142.4), (3.2, 142.5), (2.6, 142.35), (2.0, 142.15)]
S_E, S_F = (2.44, 141.68), (3.47, 142.05)   # Säulenpaar neben der Kaskade
LAUF = [(6.30, 139.30), (7.15, 139.62), (7.9, 140.4), (8.15, 141.6), (7.85, 142.9), (6.9, 144.1), (5.6, 144.95), (4.3, 145.45), (3.5, 146.15), (3.38, 147.3), (3.9, 148.4), (5.0, 149.3)]
OBEN = [(1.62, 147.0), (2.3, 148.6), (4.15, 150.4), (4.05, 151.9), (2.6, 153.4), (.9, 153.95)]     # Rand des oberen Beckens
UNTEN_B = [(5.3, 139.9), (3.95, 139.3), (3.45, 138.4), (3.35, 137.4), (3.42, 136.8), (2.65, 136.5), (1.2, 136.2)]
MITTE_B = [(5.25, 127.9), (5.85, 127.95), (6.25, 128.45), (6.25, 131.2), (4.6, 133.35), (2.75, 133.35), (2.15, 132.5)]
SUED_B = [(2.15, 120.2), (2.75, 119.45), (4.6, 119.45), (6.25, 121.3), (6.25, 124.05), (5.85, 124.55), (5.25, 124.6)]
TB = 2.0
WASSER_O = BODEN + .48                       # Spiegel des oberen Beckens, er läuft vorn über die Schwelle auf die Schräge


def P(u, v):
    v -= 135.0
    return (-37.9 + u * CO + v * SI, 135.0 - u * SI + v * CO)


def U(x, z):
    x, z = x + 37.9, z - 135.0
    return (x * CO - z * SI, 135.0 + x * SI + z * CO)


def pp(ps, q=1):
    return [P(q * u, v) for u, v in ps]


GEBAELK = [(0, YK), (.05, YK), (.05, 7.90), (.09, 7.93), (.10, 8.00), (.02, 8.04), (.01, 8.28), (.07, YG), (.13, 8.38), (.40, 8.42), (.40, 8.53), (.48, 8.61), (.50, 8.67), (.43, 8.69)]
BANK = [(.43, 8.69), (.32, 8.72), (.22, 8.80), (.17, 8.92), (.16, 9.00), (.20, 9.03), (.20, YB2 - .02), (.17, YB2), (-.55, YB2 + .01)]
ZB = -.20                                   # Achse der Balustrade hinter der Wandflucht


def kranz(g, w, stellen, vor=()):
    """Balustrade auf der Sockelbank: Pfosten an den Stellen mit Vasen, Putten und Gruppen; vor = Vasen auf den Gesimsblöcken davor"""
    for i, (s, br, nm, h) in enumerate(stellen):
        g.pfosten(w, s, br, YB2, BAL - YB2, .56, d=ZB, age=.74)
        x, z = w.xz(s, ZB)
        if nm == 'vase':
            urne(g, x, z, BAL, h)
        elif nm:
            g.fig(nm, x, BAL, z, w.yaw(s) + (.35 if i % 2 else -.25 if nm.startswith('putto') else 0), h)
    for a, b in zip(stellen[:-1], stellen[1:]):
        s0, s1 = a[0] + a[1] / 2, b[0] - b[1] / 2
        if s1 - s0 > .3:
            g.balustrade(w, s0, s1, YB2, BAL - YB2, .34, d=ZB, step=.30, r=.10, age=.72)
    for s, d, h in vor:
        x, z = w.xz(s, d)
        g.box(w, s - .25, s + .25, YB2 - .02, YB2 + .10, d - .25, d + .25, 'Stone', faces='flrtb', c=.02, age=.8, ash=0)
        urne(g, x, z, YB2 + .10, h)


def urne(g, x, z, y, h):
    """hohe Deckelurne mit hängendem Tropfstein, die Vasenform des Nymphenbads"""
    k = h / 1.15
    pr = [(.21, 0), (.21, .06), (.13, .10), (.09, .17), (.13, .22), (.20, .34), (.24, .50), (.25, .62), (.20, .67), (.20, .72), (.235, .74), (.225, .80), (.15, .88), (.10, .93), (.085, .97), (.10, 1.02), (.07, 1.10), (0, 1.15)]
    g.lathe('Stone', (x, z), [(a * k, y + b * k) for a, b in pr], 14, age=.5, ash=0)
    a = np.linspace(0, 2 * math.pi, 23)
    n = np.column_stack([np.cos(a), np.sin(a)])
    for i, (rr, u, o) in enumerate(((.245, .42, .68), (.20, .74, .86))):
        zapfenband(g, np.array([x, z]) + n * rr * k, n, y + u * k, y + o * k, .075 * k, x * 3 + i, 'Stone', age=.45)


def friesblock(g, w, s, wd, vor, ph=0.0):
    """Tropfstein über Säulen und Pfeilern zwischen Architrav und Gesims"""
    P = np.array([w.xz(s + a, vor + .01) for a in np.linspace(-wd / 2, wd / 2, 9)])
    n = np.array(w.xz(s, 1.0)) - np.array(w.xz(s, 0.0))
    zapfenband(g, P, np.repeat([n], 9, 0), 8.05, 8.27, .05, ph)


def simszug(g, ps):
    """Gebälk und schwarz bewachsene Sockelbank über einen ganzen Wandzug, Ecken auf Gehrung"""
    g.sweep('Stone', ps, GEBAELK, age=.52, ash=0)
    g.sweep('Stone', ps, BANK, age=.98, ash=0)


def gebaelk(g, w, vor):
    simszug(g, kropf(w, vor))


def sockel(g, w, vor):
    g.sweep('Stone', kropf(w, [(s, b + .10, p + .05) for s, b, p in vor]), [(.10, YB - .6), (.10, YB + .20), (.05, YB + .28), (-.1, YB + .30)], age=.60, ash=0)


def figurennische(g, w, s, br, figur, h, seed=0, kante=.13):
    """Muschelnische mit Nymphe auf geschweiftem Postament, darüber Kartusche und Gehänge"""
    o = Op(s, br, YB + .16, YB + 4.33 - br / 2, 'arch', n=18)       # Scheitel liegen auf einer Höhe, schmale Bögen sind gestelzt
    muschelnische(g, w, o, br * .42)
    g.sweep('Stone', o.contour(), [(.20, 0), (.20, .05), (.15, .08), (.05, .07), (0, .02)], w=w, plane='v', caps=True, age=.42, ash=0)
    for q in (-1, 1):
        a = s + q * (br / 2 + kante / 2 + .01)
        g.box(w, a - kante / 2 - .02, a + kante / 2, YB + 3.12, YB + 3.29, 0, .10, 'Stone', faces='flrtb', c=.01, age=.5, ash=0)
    x, z = w.xz(s, -.12)
    g.box(w, s - br * .36, s + br * .36, YB + .16, YB + .42, -.62, .12, 'Stone', faces='flrt', c=.02, age=.6, ash=0)
    g.lathe('Stone', (s, -.20), [(.42, YB + .42), (.44, YB + .52), (.33, YB + .62), (.28, YB + .85), (.36, YB + 1.12), (.42, YB + 1.22), (.42, YB + 1.32), (0, YB + 1.33)], 12, w=w, sq=(1.12, .85), age=.5, ash=0)
    x, z = w.xz(s, .10)
    g.fig('maske', x, YB + .62, z, w.yaw(s), .52)
    x, z = w.xz(s, -.20)
    g.fig(figur, x, YB + 1.32, z, w.yaw(s), h)
    y = o.top
    x, z = w.xz(s, .05)
    g.fig('kartusche', x, y - .06, z, w.yaw(s), .62)
    # geflügelte Maske im Fries
    x, z = w.xz(s, .03)
    g.fig('maske', x, 8.02, z, w.yaw(s), .34)
    for q in (-1, 1):
        t = np.linspace(0, 1, 7)
        g.tube('Stone', w.map(s + q * (.12 + .42 * t), 8.13 + .10 * np.sin(t * 5.0), np.full(7, .04)), [.03, .06, .075, .07, .055, .04, .02], 5, age=.45, ash=0)
    for q in (-1, 1):
        t = np.linspace(0, 1, 6)
        V = w.map(s + q * (.20 + br * .42 * t), y + .18 - .30 * np.sin(t * math.pi) - .20 * t, np.full(6, .06))
        g.tube('Stone', V, [.03, .055, .065, .06, .045, .03], 5, age=.45, ash=0)
    return o


def seitenwand(g, w, n, folge):
    """Längswand: sieben Nischen zwischen Tropfsteinpfeilern"""
    p = w.L / n
    ops = [figurennische(g, w, (i + .5) * p, 1.92, folge[i % len(folge)], 1.92, seed=i, kante=.06) for i in range(n)]
    g.panel(w, 0, w.L, YB - .6, YG + .05, ops, ash=1, age=.30)
    vor, st = [], []
    for i in range(n + 1):
        s = min(w.L - .36, max(.36, i * p))
        ringpfeiler(g, w, s, .66, .17, YB, YK, ph=i * 2.3)
        friesblock(g, w, s, .60, .17, i)
        vor.append((s, .74, .17))
        st.append((s, .66, ('vase', 'putto_a', 'vase', 'nymphe_c', 'vase', 'putto_b', 'vase', 'nymphe_a')[i % 8], (1.25, 1.5, 1.25, 1.85, 1.25, 1.5, 1.25, 1.85)[i % 8]))
    sockel(g, w, vor)
    gebaelk(g, w, vor)
    kranz(g, w, st)


def brunnennische(g, w, s):
    """Nische mit speiender Muschelmaske, Schale auf Delphinen und Fels"""
    o = Op(s, 1.76, YB - .1, YB + 4.52 - .88, 'arch', n=18)
    muschelnische(g, w, o, .74)
    g.sweep('Stone', o.contour(), [(.20, 0), (.20, .05), (.15, .08), (.05, .07), (0, .02)], w=w, plane='v', caps=True, age=.5, ash=0)
    for q in (-1, 1):
        a = s + q * .96
        g.box(w, a - .11, a + .11, YB + 3.20, YB + 3.38, 0, .10, 'Stone', faces='flrtb', c=.01, age=.5, ash=0)
    x, z = w.xz(s, -.46)
    g.fig('maske', x, YB + 3.02, z, w.yaw(s), 1.05)
    muschel(g, w, s, -.42, YB + 2.38, .82)
    g.sweep('Stone', [w.xz(s + .80 * -math.cos(a), -.42 + .80 * math.sin(a)) for a in np.linspace(0, math.pi, 15)], [(-.02, YB + 2.30), (.05, YB + 2.32), (.06, YB + 2.43), (0, YB + 2.47), (-.06, YB + 2.39)], age=.9, ash=0)
    flaeche(g, 'Beckenwasser', _umlauf([w.xz(s + .72 * -math.cos(a), -.42 + .72 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]), YB + 2.40, age=0, ash=0)
    # Schaft aus verschlungenen Leibern
    for q in (-1, 1):
        t = np.linspace(0, 1, 12)
        V = w.map(s + q * (.10 + .30 * np.sin(t * math.pi * 1.4)) * (1 - .3 * t), YB + .25 + 1.75 * t, -.36 + .22 * np.cos(t * 5))
        g.tube('Stone', V, list(.17 - .07 * np.abs(t - .4)), 9, age=.6, ash=0)
    for i, (a, b, r, y) in enumerate(((-.42, -.05, .42, .12), (.40, .10, .46, .10), (.0, .22, .40, .02), (.05, -.42, .44, .55), (-.18, -.38, .40, .95), (.16, -.40, .36, 1.35), (-.02, -.40, .34, 1.72))):
        x, z = w.xz(s + a, b)
        fels(g, (x, YB + y, z), (r, r * .7, r), 40 + i, age=.8)
    old, g.grp = g.grp, 'nah'
    vorhang(g, [w.xz(s + .78 * -math.cos(a), -.40 + .80 * math.sin(a)) for a in np.linspace(.5, 2.6, 9)], YB + .30, YB + 2.33, 0, .55, 5)
    x, z = w.xz(s, -.22)
    g.tube('Fontaene', [(x, YB + 3.28, z), (x, YB + 2.9, z), (x, YB + 2.41, z)], [.05, .07, .10], 6, age=0, ash=0)
    g.grp = old
    return o


def block(w, s, d, b=.34):
    """vier Punkte um einen verkröpften Gebälkblock über einer frei stehenden Säule"""
    return [w.xz(s - b, 0), w.xz(s - b, d + b), w.xz(s + b, d + b), w.xz(s + b, 0)]


def nordwand(g, q):
    """eine Hälfte der Stirnseite: gerundete Ecke mit zwei Nischen, Treppentor, Brunnenwand mit Säulenpaar neben der Kaskade.
    Alle Strecken sind für u > 0 beschrieben; bei q < 0 läuft die Wand rückwärts, T rechnet die Stelle um"""
    lauf = lambda ps: pp(ps, q) if q > 0 else pp(ps, q)[::-1]
    dreh = lambda ps: ps if q > 0 else ps[::-1]
    # ----- Ecke: Nische an der Längswand, gefalteter Pfeiler, Nische an der Stirnwand, breiter Pfeiler am Tor
    e = Wand(weich(lauf(ECK), 8), True, .22)
    T = (lambda s: s) if q > 0 else (lambda s: e.L - s)
    st = lambda u, v: s_bei(e, *P(q * u, v))
    sl, sd, sk, sc = st(10.55, 136.72), st(9.83, 137.5), st(8.6, 137.9), st(7.17, 137.95)
    ops = [figurennische(g, e, sl, 1.16, 'nymphe_b', 1.85, 3, .09), figurennische(g, e, sk, 1.42, 'nymphe_c' if q > 0 else 'nymphe_a', 1.88, 4)]
    g.panel(e, 0, e.L, YB - .6, YK + .05, sorted(ops, key=lambda o: o.c), ash=1, age=.32)
    vor = sorted([(sd, .84, .15), (sc, .84, .17)])
    for s, b, d in vor:
        ringpfeiler(g, e, s, b - .08, d, YB, YK, ph=s)
        friesblock(g, e, s, b - .14, d, s)
    sockel(g, e, vor)
    # ----- Tor zur Bogentreppe, es blickt zur Mitte des Hofs
    w = Wand(lauf([TOR_A, TOR_B]))
    W = (lambda s: s) if q > 0 else (lambda s: w.L - s)
    o = Op(w.L / 2, 1.75, YB - .5, YB + 4.28 - .875, 'arch', n=18)
    g.sweep('Stone', o.contour(), [(.24, 0), (.24, .06), (.17, .10), (.04, .08), (0, .02), (0, -.90)], w=w, plane='v', age=.46, ash=0)
    for k in (-1, 1):
        a = o.c + k * .99
        g.box(w, a - .12, a + .12, YB + 3.18, YB + 3.36, 0, .12, 'Stone', faces='flrtb', c=.01, age=.5, ash=0)
    g.panel(w, 0, w.L, YB - .6, YK + .05, [o], ash=1, age=.34)
    rk = Wand([w.xz(w.L, -.90), w.xz(0, -.90)])
    g.panel(rk, 0, rk.L, YB - .6, BODEN, [Op(rk.L / 2, 1.75, YB - .5, YB + 4.28 - .875, 'arch', n=18)], ash=1, age=.5)
    x, z = w.xz(o.c, .08)
    g.fig('kartusche', x, o.top - .06, z, w.yaw(o.c), .62)
    x, z = w.xz(o.c, .03)
    g.fig('maske', x, 8.02, z, w.yaw(o.c), .34)
    sb, sa = W(.27), W(w.L - .27)
    for s in (sb, sa):
        ringsaeule(g, w, s, .42, .235, YB, YK, ph=3 * s)
        friesblock(g, w, s, .50, .42 + .34, s)
        g.box(w, max(0, s - .27), min(w.L, s + .27), YB, YK, 0, .08, 'Stone', faces='flr', age=.4, ash=0)
    # ----- Brunnenwand
    f = Wand(weich(lauf(FRONT), 8), True, .3)
    F = lambda u, v: s_bei(f, *P(q * u, v))
    sn = F(4.72, 141.62)
    o = brunnennische(g, f, sn)
    g.panel(f, 0, f.L, YB - .6, YK + .05, [o], ash=1, age=.38)
    # Säulenpaar: eigene Flucht, die innere Säule steht weiter vorn; dahinter ein bänderter Mauerkern
    pw = Wand(lauf([S_F, S_E]))
    for s in (0, pw.L):
        ringsaeule(g, pw, s, 0, .24, YB, YK, ph=s + 1)
        friesblock(g, pw, s, .50, .36, s)
    kern = Wand([pw.xz(-.30, -.22), pw.xz(pw.L + .30, -.22)])
    g.panel(kern, 0, kern.L, YB - .6, YK + .05, [], ash=1, age=.55)
    ringpfeiler(g, kern, kern.L / 2, .46, .05, YB, YK, ph=5.0)
    for a, b in ((pw.xz(pw.L + .30, -.22), pw.xz(pw.L + .30, -1.5)), (pw.xz(-.30, -1.5), pw.xz(-.30, -.22))):
        k_ = Wand([a, b])
        g.panel(k_, 0, k_.L, YB - .6, YK + .05, [], ash=1, age=.6)
    # ----- ein Gebälkzug über alles
    pr = pw.L + .36
    zugp = kropf(e, vor)
    tor_ = [block(w, s, .42) for s in dreh([sb, sa])]
    paar = [pw.xz(-.36, -.55), pw.xz(-.36, .36), pw.xz(pr, .36), pw.xz(pr, -1.4)] if q > 0 else [pw.xz(-.36, -1.4), pw.xz(-.36, .36), pw.xz(pr, .36), pw.xz(pr, -.55)]
    wand_f = [f.xz(s) for s in np.linspace(*sorted((F(5.30, 141.14), F(3.95, 142.25))), 10)]
    # der Block am Tor stößt vor den Pfeiler: Schnittpunkt seiner Flanke mit der Pfeilerflucht statt eines Rücksprungs
    if q > 0:
        while abs(math.dist(zugp[-1], e.xz(e.L))) < .10:
            zugp.pop()
        zugp = zugp + tor_[0][1:] + tor_[1][:3] + wand_f + paar
    else:
        while abs(math.dist(zugp[0], e.xz(0))) < .10:
            zugp.pop(0)
        zugp = paar + wand_f + tor_[0][1:] + tor_[1][:3] + zugp
    simszug(g, zugp)
    # Deckel der Gesimsblöcke
    for w_, s, d in ((w, sb, .42), (w, sa, .42)):
        g.poly('Stone', [(x, YB2 + .008, z) for x, z in (w_.xz(s - .5, -.3), w_.xz(s - .5, d + .1), w_.xz(s + .5, d + .1), w_.xz(s + .5, -.3))], n=(0, 1, 0), age=.95, ash=0)
    g.poly('Stone', [(x, YB2 + .008, z) for x, z in (pw.xz(-.2, -1.2), pw.xz(-.2, .2), pw.xz(pw.L + .2, .2), pw.xz(pw.L + .2, -1.2))], n=(0, 1, 0), age=.95, ash=0)
    # ----- Balustrade: Figuren auf den Pfosten, Vasen auf den Blöcken davor
    pf = [(.05, .3, None, 0), (sd, .74, 'putto_a' if q > 0 else 'putto_b', 1.6), (sc, .74, 'putto_b' if q > 0 else 'putto_a', 1.6)]
    if q < 0:
        pf[0] = (e.L - .05, .3, None, 0)
    kranz(g, e, sorted(pf, key=lambda a: a[0]))
    kranz(g, w, sorted([(W(.12), .2, None, 0), (W(w.L - .25), .56, 'putto_a' if q > 0 else 'putto_b', 1.45)], key=lambda a: a[0]), [(sb, .42, 1.12), (sa, .42, 1.12)])
    kranz(g, f, sorted([(F(5.55, 140.95), .2, None, 0), (F(3.75, 142.4), .44, 'vase', 1.12)], key=lambda a: a[0]))
    g.pfosten(pw, pw.L / 2, 1.05, YB2, BAL - YB2 - .10, .95, d=-.42, age=.74)
    x, z = pw.xz(pw.L / 2, -.42)
    g.fig('paar_b' if q > 0 else 'paar_a', x, BAL - .10, z, pw.yaw(pw.L / 2), 1.95)
    for s in (0, pw.L):
        x, z = pw.xz(s, .02)
        g.box(pw, s - .25, s + .25, YB2 - .02, YB2 + .10, -.23, .27, 'Stone', faces='flrtb', c=.02, age=.8, ash=0)
        urne(g, x, z, YB2 + .10, 1.12)
    # Nymphe auf dem Fels im Becken, zwischen den Säulen
    x, z = pw.xz(pw.L / 2, .42)
    fels(g, (x, YB + .15, z), (.50, .36, .42), 11 + (q < 0), age=.75)
    g.fig('nymphe_a' if q > 0 else 'nymphe_b', x, YB + .46, z, pw.yaw(pw.L / 2), 1.9)
    return e, w, f, kern


def lippe(g, v, y, h, tief, seed):
    """Tropfkante der Kaskade: Felsplatte mit hängenden Zapfen, darunter zurückspringend Fels und der Wasserschleier"""
    n = 15
    kan = [(h * t, v - .34 * (1 - t * t)) for t in np.linspace(1, -1, n)]
    Q = pp(kan)
    w = Wand(Q, True, .3)
    flaeche(g, 'Beckenwasser', _umlauf(Q + pp([(-h, v + .9), (h, v + .9)])), y + .03, age=0, ash=0)
    A = np.array([w.xz(s) for s in np.linspace(0, w.L, 60)])
    N = np.array([np.array(w.xz(s, 1.0)) - np.array(w.xz(s)) for s in np.linspace(0, w.L, 60)])
    zapfenband(g, A, N, y - .34, y + .05, .10, seed, age=.92)
    r = Wand(pp([(u * .94, b + .42) for u, b in kan]), True, .3)
    g.panel(r, 0, r.L, y - tief - .2, y, [], 0, 'Bossen', ash=1, age=.95)
    rnd = np.random.default_rng(seed)
    for i in range(int(h * 5)):
        u = h * (-.92 + 1.84 * (i + .5) / int(h * 5)) + float(rnd.uniform(-.1, .1))
        s = float(rnd.uniform(.26, .48))
        x, z = P(u, v + .30 - .30 * (1 - (u / h) ** 2))
        fels(g, (x, y - tief * float(rnd.uniform(.45, .95)), z), (s, s * .8, s * .8), seed * 31 + i, age=.94)
    old, g.grp = g.grp, 'nah'
    vorhang(g, [w.xz(s, .10) for s in np.linspace(.1, w.L - .1, 20)], y - tief, y - .12, .10, .22, seed)
    g.grp = old


def kaskade(g):
    """Grotte: schräge Wasserwand aus dem oberen Becken, zwei Tropfkanten, Felsmassen mit blasenden Tritonen, Findlinge im Becken"""
    ya, yb, va, vb = WASSER_O + .01, 6.20, 146.98, 143.30
    ha, hb = .92, 1.22
    V = np.array([[(*P(h * t, v), y) for v, y, h in ((va + (vb - va) * k, ya + (yb - ya) * k, ha + (hb - ha) * k) for k in np.linspace(0, 1, 9))] for t in np.linspace(1, -1, 9)])
    V = V[..., [0, 2, 1]]
    auf = np.array([0, .65, -.75])
    gitter(g, 'Bossen', V, auf, age=.93, ash=1)
    gitter(g, 'Fontaene', V + np.array([0, .035, -.035]), auf, age=0, ash=0)
    rnd = np.random.default_rng(3)
    for i in range(7):
        for j in range(3 if i % 2 else 2):
            k = (i + .6) / 7.2
            u = (ha + (hb - ha) * k) * ((j - 1) * .58 if i % 2 else (j - .5) * .60) + float(rnd.uniform(-.12, .12))
            x, z = P(u, va + (vb - va) * k)
            fels(g, (x, ya + (yb - ya) * k + .02, z), (.17, .13, .20), 200 + i * 5 + j, n=10, fein=.55, age=1)
    lippe(g, 142.75, 6.15, 1.28, 1.60, 5)
    lippe(g, 141.50, 4.58, 1.42, 1.45, 9)
    # Findlinge vor der unteren Kante
    for i, (u, v, r, y) in enumerate(((0, 141.5, .85, .15), (-1.15, 142.0, .62, .10), (1.05, 141.9, .70, .12), (.35, 140.7, .38, .05), (-2.35, 142.2, .75, .3), (2.35, 142.2, .75, .3), (-2.0, 141.2, .45, .05), (2.1, 141.1, .42, .05))):
        x, z = P(u * .72, v - 1.35)
        fels(g, (x, YB + y, z), (r * .85, r * .55, r * .72), 60 + i, age=.88)
    for q in (-1, 1):
        # Felswand neben der Schräge, sie wächst über die Balustrade hinaus
        massen = [(2.55, 143.55, .85, 4.0), (2.65, 144.1, .90, 5.2), (2.55, 144.7, .85, 6.2), (2.45, 145.2, .85, 7.0), (2.35, 145.8, .85, 7.7), (2.25, 146.4, .80, 8.4), (2.15, 146.9, .70, 9.0), (3.05, 144.9, .75, 6.6), (2.85, 145.6, .75, 8.2),
                  (2.5, 145.4, .60, 8.6), (2.35, 146.2, .55, 9.35), (2.75, 143.1, .75, 3.4), (2.15, 143.9, .55, 4.9), (2.05, 144.8, .50, 6.3), (1.95, 145.6, .48, 7.3), (1.82, 146.4, .45, 8.2),
                  (3.0, 144.3, .8, 7.9), (2.95, 145.0, .7, 9.1), (2.6, 146.6, .6, 9.5), (2.15, 147.2, .5, 9.5), (1.95, 145.1, .4, 6.9), (1.9, 146.0, .4, 7.9)]
        for i, (u, v, r, y) in enumerate(massen):
            x, z = P(q * (1.12 + (u - 1.8) * .62 + float(rnd.uniform(-.06, .06))), 142.55 + (v - 143.1) * 1.12)
            fels(g, (x, y, z), (r * .74, r * float(rnd.uniform(1.0, 1.5)), r * .95), 100 + i + 40 * (q > 0), n=30, fein=1.15, age=.60 + .38 * float(rnd.random()))
        for i, (u, v, r_, y) in enumerate(((1.50, 141.05, .50, 3.2), (1.72, 141.5, .46, 3.7), (1.42, 141.7, .50, 4.3), (1.66, 141.95, .46, 4.9), (1.38, 142.2, .46, 5.4), (1.75, 142.5, .45, 5.7), (1.95, 141.2, .34, 3.0), (1.30, 140.6, .36, 3.0))):
            x, z = P(q * u, v)
            fels(g, (x, y, z), (r_, r_ * 1.15, r_), 700 + i + 40 * (q > 0), n=30, fein=1.0, age=.9)
        # Kern, damit zwischen den Blöcken nichts durchscheint
        for a, b in ((1.36, 142.3), (1.70, 142.6)):
            pts = pp([(q * a, b), (q * a, 147.6)])
            for seite in (pts, pts[::-1]):
                w = Wand(seite)
                g.panel(w, 0, w.L, YB, 7.2, [], 0, 'Bossen', ash=0, age=.95)
        x, z = P(q * 1.62, 142.30)
        w = Wand(pp([(3, 142.3), (-3, 142.3)]))
        g.fig('triton_a' if q < 0 else 'triton_b', x, 5.45, z, w.yaw(1) + q * .35, 2.25)
        # Strahl aus dem Muschelhorn, weit in die Schräge hinein, dazu die flachen Bögen aus dem Fels
        old, g.grp = g.grp, 'nah'
        a, b = P(q * 1.12, 142.05), P(q * -.40, 142.2)
        strahlbogen(g, (a[0], 7.10, a[1]), (b[0], 6.10, b[1]), .35)
        a, b = P(q * .95, 141.15), P(q * 2.25, 139.6)
        strahlbogen(g, (a[0], 4.75, a[1]), (b[0], YB + .32, b[1]), .75, .03, .07)
        strahlbogen(g, (a[0], 4.75, a[1]), (b[0] + .10, YB + .32, b[1] + .15), .60, .02, .05)
        g.grp = old


def felsrand(g, ps, y, zu=False, seed=0):
    """Beckenrand der Kaskade: Bruchsteine, darauf ein dicker Wulst mit Tropfsteinzapfen"""
    w = Wand(ps, True, .3)
    n = max(8, int(w.L / .16))
    S = np.linspace(0, w.L, n)
    A = np.array([w.xz(s) for s in S])
    N = np.array([np.array(w.xz(s, 1.0)) - np.array(w.xz(s)) for s in S])
    g.sweep('Stone', [tuple(a) for a in A], [(.02, y - .4), (.02, y + .22)], age=.8, ash=0)
    zapfenband(g, A, N, y + .23, y + .50, .11, seed, age=.95)
    we = .02 * np.sin(np.arange(n) * 1.9)
    V = np.stack([np.column_stack([A[:, 0] + N[:, 0] * a, y + .49 + b + we * c, A[:, 1] + N[:, 1] * a]) for a, b, c in ((.02, 0, 0), (-.06, .055, 1), (-.22, .065, 1), (-.36, .02, .5), (-.40, -.12, 0), (-.38, -.35, 0))], 1)
    gitter(g, 'Bossen', V, np.array([0, 1.0, 0]) - np.stack([np.column_stack([N[:, 0], 0 * S, N[:, 1]]) * k for k in (-.5, 0, 0, .8, 3, 9)], 1), age=.88, ash=0)
    rnd = np.random.default_rng(seed)
    s = .2
    i = 0
    while s < w.L - .1:
        r = float(rnd.uniform(.15, .25))
        x, z = w.xz(min(w.L, s + r * .8), .05)
        fels(g, (x, y + .10, z), (r, .15, .13), seed * 50 + i, n=10, fein=.55, age=float(rnd.uniform(.35, .8)))
        s += r * 1.75
        i += 1
    return w


def rand(g, ps, y, hoehe=.50, zu=True, **k):
    """profilierte Beckenbrüstung aus Werkstein, ps ist die Außenkante"""
    # Stoßfugen je Werkstück; die Höhe als zweite Bildachse hält die Deckplatte frei von Lagerfugen
    k.setdefault('age', .86)
    g.sweep('Stone', ps, [(.16, y - .4), (.16, y + .11), (.13, y + .13), (.04, y + .15), (.02, y + .20), (.02, y + hoehe - .20), (.07, y + hoehe - .13), (.10, y + hoehe - .05), (.07, y + hoehe),
                          (-.36, y + hoehe), (-.40, y + hoehe - .05), (-.36, y + hoehe - .14), (-.34, y - .1)], closed=zu, caps=not zu, uvy=True, ash=1, **k)


def sprudel(g, c, y, h, r=.10):
    """niedriger schäumender Strahl"""
    old, g.grp = g.grp, 'nah'
    g.lathe('Fontaene', c, [(r * 1.6, y), (r * 1.1, y + h * .3), (r, y + h * .65), (r * .7, y + h * .9), (0, y + h)], 9, age=0, ash=0)
    g.lathe('Fontaene', c, [(r * .8, y), (r * .5, y + h * .6), (0, y + h * .92)], 7, age=0, ash=0)
    g.grp = old


def parterrebecken(g):
    ost = SUED_B + MITTE_B
    ring = pp(ost) + pp(ost[::-1], -1)
    ring = _umlauf(ring)
    rand(g, ring, YB)
    y = YB + .30
    flaeche(g, 'Beckenwasser', _schrumpf(ring, .2), y, age=0, ash=0)
    g.kol(ring, YB - .5, YB + .50)
    # Tropfstein hängt über die Schulterflächen, an denen der Rand vor- und zurückspringt
    for i, (a, b) in enumerate((((5.32, 127.86), (6.22, 128.36)), ((2.72, 133.38), (2.16, 132.60)), ((5.32, 124.64), (6.22, 124.14)), ((2.72, 119.42), (2.16, 120.12)))):
        for q in (-1, 1):
            A, B = np.array(P(q * a[0], a[1])), np.array(P(q * b[0], b[1]))
            n = np.array([B[1] - A[1], A[0] - B[0]])
            n = n / np.linalg.norm(n)
            n = n if n @ ((A + B) / 2 - np.array(P(q * 4.3, 126.25 + (5.2 if a[1] > 126 else -5.2)))) > 0 else -n
            t = np.linspace(.04, .96, 14)[:, None]
            zapfenband(g, A + (B - A) * t + n * .06, np.repeat([n], 14, 0), YB + .12, YB + .44, .07, i * 3 + q, age=.97)
    # Felsbrunnen in der Mitte mit Strahlenkranz
    c = P(0, 126.3)
    for i in range(7):
        a = i * 2 * math.pi / 7
        fels(g, (c[0] + .62 * math.cos(a), y + .02, c[1] + .62 * math.sin(a)), (.40, .26, .34), 300 + i, age=.95)
    fels(g, (c[0], y + .22, c[1]), (.72, .42, .72), 310, age=1)
    g.lathe('Bossen', c, [(.52, y + .45), (.60, y + .56), (.58, y + .66), (.44, y + .62), (0, y + .60)], 14, age=1, ash=0)
    old, g.grp = g.grp, 'nah'
    for i in range(10):
        a = i * 2 * math.pi / 10 + .2
        strahlbogen(g, (c[0] + .14 * math.cos(a), y + .62, c[1] + .14 * math.sin(a)), (c[0] + 1.05 * math.cos(a), y, c[1] + 1.05 * math.sin(a)), .95, .015, .03, 9)
    g.grp = old
    sprudel(g, c, y + .6, .95, .12)
    for u, v in ((3.7, 122.4), (3.7, 130.2)):
        for q in (-1, 1):
            sprudel(g, P(q * u, v), y, .52, .10)


def oberes_becken(g):
    ring = _umlauf(pp(OBEN) + pp(OBEN[::-1], -1))
    y = BODEN + .02
    # Brüstung und Stufen laufen um das Becken herum und lassen die Schwelle zur Kaskade offen
    k = max(range(len(ring)), key=lambda i: math.dist(ring[i], ring[(i + 1) % len(ring)]) if ring[i][1] + ring[(i + 1) % len(ring)][1] < 2 * P(0, 147.6)[1] else 0)
    offen_ = lambda ps: ps[k + 1:] + ps[:k + 1]
    for a, h in ((.62, .14), (.32, .28)):
        g.sweep('Stone', offen_(_schrumpf(ring, -a)), [(0, y - .2), (0, y + h - .03), (-.02, y + h), (-.40, y + h)], age=.6, ash=0)
    rand(g, offen_(ring), y + .24, .42, False)
    flaeche(g, 'Beckenwasser', _umlauf(_schrumpf(offen_(ring), .2)[1:-1] + [offen_(ring)[-1], offen_(ring)[0]]), WASSER_O, age=0, ash=0)
    g.kol(ring, BODEN - 1, BODEN + .66)
    # Schalenbrunnen: Felssockel mit Figuren, große Muschelschale, zweite Schale auf kurzem Schaft
    c = P(0, 151.0)
    y += .40
    fels(g, (c[0], y + .1, c[1]), (.85, .40, .85), 400, age=.9)
    for i in range(3):
        a = i * 2 * math.pi / 3 + .5
        g.fig('putto_a' if i % 2 else 'putto_b', c[0] + .30 * math.cos(a), y + .35, c[1] + .30 * math.sin(a), math.pi / 2 - a + math.pi, .95)
    g.lathe('Stone', c, [(.26, y + .3), (.20, y + .7), (.17, y + 1.1), (.28, y + 1.28)], 14, age=.8, ash=0)

    def schale(r, y0, h):
        a = np.linspace(0, 2 * math.pi, 49)
        reihen = [(.22, 0), (.55, h * .22), (.86, h * .62), (1.0, h), (1.0, h + .04), (.90, h + .01), (.6, h * .62), (0, h * .5)]
        V = np.stack([np.column_stack([c[0] + r * k * (1 + .045 * np.cos(a * 14) * (k > .5)) * np.cos(a), np.full(49, y0 + b), c[1] + r * k * (1 + .045 * np.cos(a * 14) * (k > .5)) * np.sin(a)]) for k, b in reihen], 1)
        rad = np.stack([np.column_stack([np.cos(a), np.full(49, u), np.sin(a)]) for u in (-1, -1.2, -.6, 0, 1, 2, 2, 4)], 1)
        gitter(g, 'Stone', V, rad, age=.9, ash=0)
        g.lathe('Beckenwasser', c, [(r * .88, y0 + h - .01), (0, y0 + h)], 20, age=0, ash=0)
        old, g.grp = g.grp, 'nah'
        k = np.linspace(0, 2 * math.pi, 33)
        vorhang(g, [(c[0] + r * 1.03 * math.cos(-b), c[1] + r * 1.03 * math.sin(-b)) for b in k], y0 - 1.1, y0 + h, .05, .62, int(r * 10))
        g.grp = old
    schale(.86, y + 1.24, .30)
    g.lathe('Stone', c, [(.28, y + 1.42), (.16, y + 1.58), (.23, y + 1.72), (.26, y + 1.80), (.13, y + 1.90), (.20, y + 2.02)], 14, age=.85, ash=0)
    schale(.58, y + 1.98, .24)
    g.lathe('Stone', c, [(.12, y + 2.12), (.07, y + 2.42), (.10, y + 2.49), (0, y + 2.53)], 9, age=.8, ash=0)
    sprudel(g, c, y + 2.52, .55, .05)
    # zwei Delphine speien zur Kaskade
    for q in (-1, 1):
        t = np.linspace(0, 1, 13)
        pt = [P(q * (2.0 + .55 * math.sin(k * 4.2)), 149.9 + 1.5 * k) for k in t]
        yy = y + .12 + .22 * np.sin(t * 5.2) + .30 * t ** 3
        g.tube('Stone', [(a, float(b), z) for (a, z), b in zip(pt, yy)], list(np.interp(t, [0, .06, .22, .5, .85, 1], [.05, .16, .25, .21, .09, .04])), 9, age=.8, ash=0)
        x, z = pt[-1]
        for k in (-1, 1):
            fels(g, (x + k * .16, float(yy[-1]) + .06, z), (.17, .05, .12), 420 + k, age=.8)
        old, g.grp = g.grp, 'nah'
        a, b = P(q * 2.0, 149.75), P(q * .7, 147.9)
        strahlbogen(g, (a[0], y + .22, a[1]), (b[0], y + .06, b[1]), .55, .018, .035)
        g.grp = old


def treppe(g, q):
    """Bogentreppe vom Hof hinter der Brunnenwand hinauf auf den Wall; gibt innere und äußere Kante zurück"""
    w = Wand(weich(pp(LAUF, q), 8), True, .3)
    n = 36
    dy = (BODEN + .02 - YB) / n
    # die Außennormale der Laufrichtung liegt rechts: bei q > 0 zeigt sie nach außen
    vz = -1 if np.dot(np.array(w.xz(w.L * .4, 1)) - np.array(w.xz(w.L * .4)), np.array(P(q * 12, 141)) - np.array(P(q * 5, 141))) < 0 else 1
    inn = [w.xz(w.L * i / n, -vz * TB / 2) for i in range(n + 1)]
    aus = [w.xz(w.L * i / n, vz * TB / 2) for i in range(n + 1)]
    for i in range(n):
        y = YB + dy * (i + 1)
        a, b, c, d = inn[i], inn[i + 1], aus[i + 1], aus[i]
        t = np.array(w.xz(w.L * i / n)) - np.array(w.xz(w.L * (i + 1) / n))
        t = t / np.linalg.norm(t)
        # Trittstufe mit vorstehender, gerundeter Kante
        vo = lambda p: (p[0] + t[0] * .03, p[1] + t[1] * .03)
        g.poly('Stone', [(vo(a)[0], y, vo(a)[1]), (b[0], y, b[1]), (c[0], y, c[1]), (vo(d)[0], y, vo(d)[1])], n=(0, 1, 0), age=.42, ash=0)
        g.poly('Stone', [(vo(a)[0], y - .05, vo(a)[1]), (vo(d)[0], y - .05, vo(d)[1]), (vo(d)[0], y, vo(d)[1]), (vo(a)[0], y, vo(a)[1])], n=(t[0], 0, t[1]), age=.5, ash=0)
        g.poly('Stone', [(a[0], y - dy, a[1]), (d[0], y - dy, d[1]), (d[0], y - .04, d[1]), (a[0], y - .04, a[1])], n=(t[0], 0, t[1]), age=.66, ash=0)
        if i % 4 == 0:
            e = min(n, i + 4)
            A, B, C, D = ((p[0], YB + dy * k, p[1]) for p, k in ((inn[i], i), (inn[e], e), (aus[e], e), (aus[i], i)))
            g.col += [A, B, C, A, C, D, A, C, B, A, D, C]
    # Wangenmauern mit Handlauf
    for ps in (inn, aus):
        rechts = np.array(w.xz(w.L / 2)) - np.array(ps[n // 2])
        ws = Wand(ps)
        nn = np.array(ws.xz(ws.L / 2, 1)) - np.array(ws.xz(ws.L / 2))
        gl = ps if nn @ rechts > 0 else ps[::-1]
        ww = Wand(gl, True, .4)
        g.panel(ww, 0, ww.L, YB - .5, BODEN + .02, [], ash=1, age=.48)
        wand_kol(g, ps[::4], YB - 1, BODEN + 1.0 if ps is aus else BODEN)
        yy = [YB + dy * i + .92 for i in range(n + 1)]
        ver = np.array(rechts) / np.linalg.norm(rechts) * .05
        L = [(p[0] + ver[0], min(y, BODEN + .8), p[1] + ver[1]) for p, y in zip(ps[1:-6:3], yy[1:-6:3])]
        zug(g, 'Stone', L, [(-.06, -.06), (.06, -.06), (.07, .0), (.05, .06), (-.05, .06), (-.07, .0)], age=.6, ash=0)
    # Brüstung oben an der Außenseite
    ws = Wand(aus[4:], True, .4) if q > 0 else Wand(aus[4:][::-1], True, .4)
    k = max(1, round(ws.L / 2.4))
    st = [(min(ws.L - .3, max(.3, ws.L * i / k)), .54, ('vase', 'putto_a', 'vase', 'putto_b')[i % 4], (1.15, 1.4)[i % 2]) for i in range(k + 1)]
    kranz(g, ws, st)
    return inn, aus


def leiste(g, A, B, y, n=40, **k):
    """Fläche zwischen zwei Linien gleicher Laufrichtung"""
    def teil(ps):
        ps = np.array(ps, float)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ps, axis=0), axis=1))])
        t = np.linspace(0, L[-1], n)
        return np.column_stack([np.interp(t, L, ps[:, 0]), np.interp(t, L, ps[:, 1])])
    A, B = teil(A), teil(B)
    V = np.stack([np.insert(A, 1, y, 1), np.insert(B, 1, y, 1)], 1)
    g.grid('Stone', V, np.broadcast_to([0, 1.0, 0], V.shape).copy(), V[..., [0, 2]], **k)
    for i in range(0, n - 1, 3):
        j = min(n - 1, i + 3)
        a, b, c, d = V[i, 0], V[j, 0], V[j, 1], V[i, 1]
        g.col += [tuple(p) for p in (a, b, c, a, c, d, a, c, b, a, d, c)]


def bau():
    z = Zwinger()
    g = z.g
    L = lambda *p: (list(p), False)
    # Terrassenflügel zwischen Nymphenbad und Gemäldegalerie, seine Hofseite steckt hinter den Nischen
    a, b = P(-WU - 1.15, 137.6), P(-WU - 1.15, 116.0)
    z.galerie([L((-63.7, 138.0), a), L(a, b), L(b, (-64.0, 116.2)), L((-64.0, 116.2), (-63.7, 138.0))], [(5, 'wall'), (0, 'zu'), (0, 'zu'), (7, 'graben')])
    ny = ['nymphe_a', 'nymphe_c', 'nymphe_b']
    seitenwand(g, Wand([P(WU, VS), P(WU, VN)]), 7, ny)
    seitenwand(g, Wand([P(-WU, VN), P(-WU, VS)]), 7, ny[::-1])
    for q in (-1, 1):
        ecke, tor, brunnen, kern = nordwand(g, q)
        inn, aus = treppe(g, q)
        # hinter der Torwand beginnt die offene Treppe
        m_, n_ = np.array(tor.xz(tor.L / 2, -.92)), np.array(tor.xz(0, -1.0)) - np.array(tor.xz(0, 0))
        i0, i1 = (next(i for i in range(len(l)) if (np.array(l[i]) - m_) @ n_ > .02) for l in (inn, aus))
        ek = [ecke.xz(s) for s in np.linspace(0, ecke.L, 26)][::q]
        fr = [brunnen.xz(s) for s in np.linspace(0, brunnen.L, 26)][::q]
        ta, tb = tor.xz(0 if q > 0 else tor.L, -.92), tor.xz(tor.L if q > 0 else 0, -.92)
        # Mauerkrone zwischen Brunnenwand und Treppe, danach der schmale Rücken neben dem oberen Becken
        kr = fr + pp([(1.75, 143.2), (1.70, 145.4), (1.68, 147.0), (2.38, 148.5), (4.0, 150.2)], q) + inn[:i0 - 1:-1] + [tb]
        flaeche(g, 'Stone', _umlauf(kr), BODEN + .012, age=.7, ash=1)
        g.kol(_umlauf(kr), BODEN - .3, BODEN)
        tk = [tor.xz(0), tor.xz(tor.L), tor.xz(tor.L, -.92), tor.xz(0, -.92)]
        flaeche(g, 'Stone', _umlauf(tk), BODEN + .012, age=.7, ash=1)
        g.kol(_umlauf(tk), YB + 4.4, BODEN)
        # Wallkrone außen herum
        if q > 0:
            gal = [U(*p) for p in ((-25.7, 136.0), (-24.8, 140.5), (-22.1, 145.8), (-20.0, 149.0))]
            aussen = [(5.6, 155.0), (gal[-1][0], 155.0)] + gal[::-1] + [(12.3, 135.9)]
        else:
            aussen = [(5.6, 155.0), (13.6, 155.0), (13.2, 137.75), (12.3, 135.9)]
        ps = aus[i1:] + pp(aussen, q) + ek + [ta]
        flaeche(g, 'Splitt', _umlauf(ps), BODEN, age=.4, ash=0)
        g.kol(_umlauf(ps), BODEN - .3, BODEN)
        e_i, e_a = inn[-1], aus[-1]
        ps = [e_a, e_i] + pp([(4.55, 150.6), (4.45, 152.1), (2.9, 153.8), (0, 154.4), (0, 155.0), (5.6, 155.0)], q)
        flaeche(g, 'Splitt', _umlauf(ps), BODEN, age=.4, ash=0)
        g.kol(_umlauf(ps), BODEN - .3, BODEN)
        # Seitenwände und Terrassenstreifen dahinter
        A, B = pp([(WU, VS), (WU, VN)], q), pp([(WU + 1.35, VS), (WU + 1.35, VN + .6)], q)
        leiste(g, A, B, BODEN + .012, 8, age=.6, ash=1)
        g.kol(_umlauf(A + B[::-1]), YB - 1, BODEN)
        wand_kol(g, A, BODEN, BAL)
        for a_, b_ in ((0, .55), (tor.L - .55, tor.L)):
            wand_kol(g, [tor.xz(a_), tor.xz(b_)], YB - 1, BODEN)
        for s in (.27, tor.L - .27):
            wand_kol(g, [tor.xz(s - .3, 0), tor.xz(s - .3, .72), tor.xz(s + .3, .72), tor.xz(s + .3, 0)], YB - 1, YK)
        wand_kol(g, ek[::2] + [ek[-1]], YB - 1, BAL)
        wand_kol(g, fr[::4] + [fr[-1]], YB - 1, BAL)
    kaskade(g)
    # ----- unteres Becken
    ps = weich(pp(UNTEN_B), 5) + weich(pp(UNTEN_B[::-1], -1), 5)
    felsrand(g, ps, YB, seed=7)
    flaeche(g, 'Beckenwasser', _umlauf(ps + pp([(-5.55, 141.0), (-4.7, 142.0), (-3.5, 142.7), (-2.0, 142.9), (2.0, 142.9), (3.5, 142.7), (4.7, 142.0), (5.55, 141.0)])), YB + .32, age=0, ash=0)
    wand_kol(g, ps[::3] + [ps[-1]], YB - .5, YB + .55)
    parterrebecken(g)
    oberes_becken(g)
    # ----- Hofboden aus Sandsteinplatten, Schwelle am Pavillon
    boden = [(WU, VS - .3)] + ECK + [(7.75, 138.28), (6.85, 140.98), TOR_B, (4.6, 141.8), (2.5, 142.7)]
    flaeche(g, 'Platten', _umlauf(pp(boden) + pp(boden[::-1], -1)), YB, age=.45, ash=1)
    g.boden(_umlauf(pp(boden) + pp(boden[::-1], -1)), YB)              # das Gelände liegt sechs Zentimeter tiefer
    return g


def strahler():
    L = []
    for q in (-1, 1):
        for v in (118.6, 124.7, 130.8, 135.5):
            x, z = P(q * 8.6, v)
            L.append(((x, YB + .3, z), 420.0))
        for u, v, y, p in ((3.0, 140.4, .5, 300.0), (1.2, 139.4, .5, 320.0), (7.0, 139.6, 1.6, 60.0), (4.6, 140.6, .5, 180.0)):
            x, z = P(q * u, v)
            L.append(((x, YB + y, z), p))
        x, z = P(q * 3.2, 149.4)
        L.append(((x, BODEN + .6, z), 90.0))
    for z in range(118, 138, 5):
        L.append(((-70.0, .4, float(z)), 1600.0))
    return L
