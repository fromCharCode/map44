"""Coselpalais, Seitenflügel mit Dachterrassen und Rüstungen, Torpfeiler mit Kindergruppen, Gitter und Ehrenhof.

Grundriss der Flügel LoD2, Stand der Pfeiler nach der Karte und Fotos, Höhen aus Fotos (Gurt und Fenster schließen an den Hauptbau an).
s läuft je Seite von links nach rechts, von außen gesehen; d nach außen; y Meter über der Spielnull.
"""
import math
import numpy as np
from lmlib import *
from stadtlib import *
from akademielib import schrift
from terrassenlib import schirm, tisch, kuebelbaum, stab
from kanzleihaus import wandlaterne
import coselpalais as H
from coselpalais import OX, OZ, E_, _r, fenster, eg_fenster, docken, postament, PU, NU, SH, KP, KS, KD, FUSS, G1

OY = 0.0
INFO = {"file": "cosel_ehrenhof.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 16.0, "boden": -.9,
        "notes": "Coselpalais, Seitenflügel und Ehrenhof mit Torpfeilern: Grundriss LoD2, Gliederung aus Fotos."}
HO = .66                                                          # Hofpflaster
SI, DE, BA = 8.20, 8.24, 9.20                                     # Hauptsims, Dachterrasse, Oberkante der Balustrade
# Flügel als Züge aus drei Seiten (Straße, Platz, Hof) in der Laufrichtung der Wände
NF = [E_(855.30, -189.24), E_(841.60, -188.75), E_(841.73, -181.53), E_(855.46, -181.78)]
SF = [E_(855.75, -168.10), E_(842.72, -167.62), E_(843.02, -160.40), E_(856.02, -160.91)]
OG = (5.05, 7.12)
PFEILER = dict(a0=(841.10, -181.05), a=(839.28, -181.40), b=(837.86, -179.40), c=(837.57, -176.55), d=(837.71, -172.13), e=(838.12, -169.25), f=(839.35, -167.55), f0=(842.10, -168.05))
ANSICHTEN = {
    'foto3': ((815, 1.6, -174.6), (845, 6, -174.6), 52, (250, 38)), 'foto46': ((826, 1.6, -193), (841, 5.2, -184), 62, (280, 40)), 'foto50': ((821, 1.6, -160), (842, 5, -170), 66, (250, 38)),
    'foto1': ((820, 1.6, -198), (846, 5.5, -181), 58, (280, 40)), 'foto16': ((835.4, 1.8, -204.5), (852, 5.5, -188), 62, (300, 40)), 'tor': ((831, 1.6, -176.5), (838, 3.4, -172.5), 72, (250, 40)),
    'ruestung': ((834, 9.6, -188), (841.8, 9.6, -185.1), 34, (270, 40)), 'hof': ((841, 1.6, -178.4), (853, 4.6, -169), 78, (290, 45)), 'oben': ((836, 17, -196), (848, 7, -183), 50, (270, 45)),
    'gitter': ((833.5, 1.6, -180.6), (838, 2.2, -178.4), 56, (250, 40)), 'luft': ((818, 34, -140), (850, 4, -175), 46, (230, 42)), 'front': ((812, 1.6, -178), (856, 11, -175), 40, (250, 38)),
}


def strasse(g, w, sign):
    """lange Außenseite mit fünf Achsen (Salzgasse und An der Frauenkirche)"""
    return [1.75 + (w.L - 3.5) * i / 4 for i in range(5)]


def seite(g, w, X, br_o, br_e, mitte=False, tueren=()):
    """zweigeschossige Flügelseite: genutetes Erdgeschoss, Putzfelder zwischen Lisenen im Obergeschoss"""
    o1, o2 = [], []
    v = .10 if mitte else 0.0                                     # Vorsprung der Mittelachse am Platz
    T = [(0, X[1] - 1.18, 0.0), (X[1] - 1.18, X[1] + 1.18, v), (X[1] + 1.18, w.L, 0.0)] if mitte else [(0, w.L, 0.0)]
    dt = lambda s: next(d for a, b, d in T if a - 1e-6 <= s <= b + 1e-6)
    for i, s in enumerate(X):
        o1.append(eg_fenster(g, w, s, dt(s), br_e))
        o2.append(fenster(g, w, s, br_o, *OG, dt(s), fas=.15, raum=4))
    for i, (a, b, d) in enumerate(T):
        g.panel(w, a, b, .84, G1 - .23, [o for o in o1 if a < o.c < b], d, NU, **dict(KP, ash=1.0))
        g.panel(w, a, b, G1, 7.82, [o for o in o2 if a < o.c < b], d, PU, **KP)
        if d > 0:
            for y0, y1, m in ((.84, G1 - .23, NU), (G1, 7.82, PU)):
                wangen(g, w, a, b, y0, y1, 0, d, m, **KP)
    f = br_o / 2 + .15 + .16
    kanten = [0.0] + [q for s in X for q in (s - f, s + f)] + [w.L]
    for a, b in zip(kanten[::2], kanten[1::2]):
        teile = [(a, b)] if not mitte else [(max(a, u), min(b, z)) for u, z, _ in T if min(b, z) - max(a, u) > .05]
        for u, z in teile:
            g.box(w, u, z, G1, 7.82, dt((u + z) / 2), dt((u + z) / 2) + .045, PU, faces='flr', **KP)
    return T


def kellerluke(g, w, s, d, y0, y1):
    k = dict(age=.66, ash=0)
    c = [(s - .42, y0), (s - .42, y1), (s + .42, y1), (s + .42, y0)]
    g.sweep('Stone', c, [(.05, d + .005), (.05, d + .03), (0, d + .03), (0, d + .005)], w=w, plane='v', closed=True, **k)
    g.rect(w, s - .42, s + .42, y0, y1, d + .006, 'Eisen', **N0)
    for i in range(1, 8):
        x = s - .42 + .105 * i
        g.box(w, x - .008, x + .008, y0, y1, d + .006, d + .022, 'Zink', faces='flr', **N0)


def segmentgiebel(g, w, s, v):
    """Bogenverdachung über der Mittelachse mit Palmzweigen, Sockel und Rüstungspaar"""
    b, yb, h = 1.60, 8.07, .80
    R = (b * b + h * h) / (2 * h)
    S = np.linspace(-b, b, 17)
    bo = [(s + u, yb + h - R + math.sqrt(R * R - u * u)) for u in S]
    d = v
    g.sweep(SH, bo, [(.26, d - .55), (.26, d + .44), (.19, d + .43), (.14, d + .30), (.07, d + .24), (.02, d + .12), (0, d + .10), (0, d)], w=w, plane='v', caps=True, **KS)
    ss = np.array([p[0] for p in bo])
    g.between(w, ss, np.full(len(ss), yb - .18), np.array([p[1] + .02 for p in bo]), d + .02, PU, **KP)      # reicht bis auf das kleine Gesims darunter
    r = Wand([w.xz(s + b + .2, d - .53), w.xz(s - b - .2, d - .53)])                                  # Rückseite zur Terrasse
    sr = np.array([r.L / 2 - (p - s) for p in ss])[::-1]
    g.between(r, sr, np.full(len(sr), DE - .1), np.array([p[1] + .24 for p in bo])[::-1], 0, PU, **KP)
    x, z = w.xz(s, d + .03)
    g.fig('co_palmzweig', x, yb + .10, z, w.yaw(s), 1.02, SH)
    x, z = w.xz(s, d + .05)
    g.fig('co_bluetenkart', x, 7.18, z, w.yaw(s), 1.0, SH)
    yo = yb + h + .21
    postament(g, w, s, d + .16, 2.10, yo - .34, yo + .10, .78)
    x, z = w.xz(s, d - .22)
    g.fig('co_ruestung', x, yo + .09, z, w.yaw(s), 1.60, SH)


def fluegel(g, P, nord):
    A = [Wand([P[i], P[i + 1]]) for i in range(3)]
    platz = A[1]
    X = [platz.L / 2 + q for q in (-2.05, 0, 2.05)]
    T = seite(g, platz, X, 1.22, 1.12, True)
    lang, hof_ = (A[0], A[2]) if nord else (A[2], A[0])
    XL = [1.75 + (lang.L - 3.5) * i / 4 for i in range(5)]
    seite(g, lang, XL, 1.16, 1.06)
    XH = [1.60 + (hof_.L - 3.4) * i / 4 for i in range(5)]
    if not nord:
        XH = [hof_.L - x for x in XH][::-1]
    seite(g, hof_, XH, .84, .84)
    # Sockel, Gurt, Hauptsims als durchlaufende Züge mit der vorspringenden Mitte
    U = [P[0], P[1], platz.xz(T[1][0], 0), platz.xz(T[1][0], T[1][2]), platz.xz(T[1][1], T[1][2]), platz.xz(T[1][1], 0), P[2], P[3]]
    g.sweep('Stone', U, [(.08, FUSS), (.08, .74), (.03, .82), (0, .85)], age=.56, ash=.8, caps=True)
    g.sweep(SH, U, [(0, 3.96), (.05, 4.00), (.09, 4.08), (.10, 4.16), (0, 4.21)], caps=True, **KS)
    # der Hauptsims setzt unter dem Bogengiebel aus
    ga, gb = X[1] - 1.62, X[1] + 1.62
    pr = [(0, 7.80), (.05, 7.84), (.09, 7.92), (.20, 7.96), (.30, 8.02), (.40, 8.05), (.43, 8.14), (.46, SI), (.40, SI + .03), (-.06, SI + .05)]
    for Z in ([P[0], P[1], platz.xz(T[1][0], 0), platz.xz(T[1][0], T[1][2]), platz.xz(ga if ga > T[1][0] else T[1][0] + .02, T[1][2])], [platz.xz(T[1][1] - .02, T[1][2]), platz.xz(T[1][1], T[1][2]), platz.xz(T[1][1], 0), P[2], P[3]]):
        g.sweep(SH, Z, pr, caps=True, **KS)
    for s in np.linspace(T[1][0], T[1][1], 2)[:1]:
        g.sweep(SH, [(T[1][0], T[1][2]), (T[1][1], T[1][2])], [(0, 7.80), (.04, 7.83), (.06, 7.90), (0, 7.94)], w=platz, caps=True, **KS)
    # Dachterrasse mit Balustrade
    g.poly('Platten', [(x, DE, z) for x, z in P], n=(0, 1, 0), age=.45, ash=1.0)
    y0 = DE + .02
    for w, S in ((A[0], None), (A[1], 'platz'), (A[2], None)):
        if S:
            felder = [(.26, ga - .32), (gb + .32, w.L - .26)]
        else:
            n = 5
            e0, e1 = (.10, w.L - .26) if w is A[0] else (.26, w.L - .10)
            q = np.linspace(e0, e1, n + 1)
            felder = [(a + (.22 if i else 0), b - (.22 if i < n - 1 else 0)) for i, (a, b) in enumerate(zip(q, q[1:]))]
            for s in q[1:-1]:
                postament(g, w, float(s), .04, .44, y0, BA, .28)
        for a, b in felder:
            docken(g, w, a, b, y0, .0, BA - y0)
        if S:
            for s in (ga - .12, gb + .12):
                postament(g, w, s, .04, .40, y0, BA, .30)
    for c, w, s in ((P[1], A[1], .24), (P[2], A[1], A[1].L - .24)):
        postament(g, w, s, .04, .52, y0, BA, .52)
    segmentgiebel(g, platz, X[1], T[1][2])
    # Kellerluken, Laternen, Schrift
    for s in X:
        kellerluke(g, platz, s, dict(zip(X, (0, T[1][2], 0)))[s] + .08, -.02 if nord else .74 - .42 + .02, .42 if nord else .70) if nord else None
    schrift(g, lang, XL[2] + (.4 if nord else -.4), 3.50, .25, 'GRAND CAFE . RESTAURANT', .05, 'Eisen')
    s = XL[3] if nord else XL[1]
    wandlaterne(g, lang, (XL[3] + XL[4]) / 2 if nord else (XL[0] + XL[1]) / 2, 3.62)
    # Straßenschild
    a = lang.L - .95 if nord else .95
    g.box(lang, a - .52, a + .52, 3.52, 3.70, .0, .03, 'TafelBlau', faces='flrtb', **N0)
    g.panel(lang, a - .50, a + .50, 3.535, 3.55, [], .032, 'PutzWeiss', **N0)
    g.panel(lang, a - .50, a + .50, 3.67, 3.685, [], .032, 'PutzWeiss', **N0)
    schrift(g, lang, a, 3.575, .07, 'AN DER FRAUENKIRCHE' if nord else 'SALZGASSE', .034, 'PutzWeiss', dick=.18)
    rohr(g, lang, .25 if nord else lang.L - .25, -.45 if nord else .4, 7.60, .13)
    # Kollision: geschlossener Körper, oben begehbar bleibt er nicht
    R = [P[0], P[1], P[2], P[3]]
    g.kol(R if flaeche2(R) < 0 else R[::-1], -2.0, BA)


# ---------- Torpfeiler und Gitter
def pfeilerring(c, t, l, b, stufe=0.0):
    """Grundriss: l entlang der Torlinie, b quer; stufe = Rücksprung in der Mitte der Doppelpfeiler"""
    n = (-t[1], t[0])
    q = lambda u, v: (c[0] + t[0] * u + n[0] * v, c[1] + t[1] * u + n[1] * v)
    if stufe:
        P = [q(-l / 2, -b / 2), q(l * .02, -b / 2), q(l * .02, -b / 2 + stufe), q(l / 2, -b / 2 + stufe), q(l / 2, b / 2), q(-l * .02, b / 2), q(-l * .02, b / 2 - stufe), q(-l / 2, b / 2 - stufe)]
    else:
        P = [q(-l / 2, -b / 2), q(l / 2, -b / 2), q(l / 2, b / 2), q(-l / 2, b / 2)]
    return P if flaeche2(P) < 0 else P[::-1]


def torpfeiler(g, c, t, l, b, hoch=4.36, stufe=0.0):
    P = pfeilerring(c, t, l, b, stufe)
    k = dict(closed=True, age=.44, ash=0)
    g.sweep('Stone', P, [(.09, HO - .5), (.09, HO + .30), (.12, HO + .32), (.12, HO + .42), (.05, HO + .50), (0, HO + .54)], closed=True, age=.60, ash=0)
    g.sweep('Stone', P, [(0, HO + .54), (0, hoch - .50), (.03, hoch - .48), (.03, hoch - .42), (0, hoch - .40), (0, hoch - .30)], **k)
    g.sweep('Stone', P, [(0, hoch - .30), (.05, hoch - .26), (.08, hoch - .18), (.17, hoch - .14), (.20, hoch - .11), (.21, hoch - .03), (.17, hoch), (-.10, hoch + .06), (-.30, hoch + .08)], closed=True, age=.62, ash=0)
    I = gehrung(P, -.12)
    g.poly('Stone', [(x, hoch + .055, z) for x, z in I], n=(0, 1, 0), age=.7, ash=0)
    # eingetiefter Spiegel auf den Schaftseiten
    if not stufe:
        for i in range(4):
            w = Wand([P[i], P[(i + 1) % 4]])
            r = [(.15, HO + .72), (.15, hoch - .66), (w.L - .15, hoch - .66), (w.L - .15, HO + .72)]
            g.sweep('Stone', r, [(.02, 0), (.02, .018), (0, .018), (-.015, 0)], w=w, plane='v', closed=True, age=.46, ash=0)
    g.kol(P, HO - 1.0, hoch)


def figurensockel(g, c, t, y, l=.92, b=.62):
    P = pfeilerring(c, t, l, b)
    g.sweep('Stone', P, [(0, y), (0, y + .17), (-.28, y + .175)], closed=True, age=.74, ash=0)


def lanzengitter(g, a, b, y0=HO, tor=False, steil=0.0):
    """Schmiedegitter: Stäbe mit Lanzenspitzen, Ringband unten; a, b = Endpunkte im Grundriss"""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    t = (b - a) / L
    q = lambda s, y: (a[0] + t[0] * s, y, a[1] + t[1] * s)
    f = y0 + (.08 if tor else .52)
    if not tor:
        n = np.array([-t[1], t[0]])
        R = [tuple(a - n * .17), tuple(b - n * .17), tuple(b + n * .17), tuple(a + n * .17)]
        R = R if flaeche2(R) < 0 else R[::-1]
        g.sweep('Stone', R, [(0, y0 - .5), (0, y0 + .38), (.05, y0 + .41), (.05, y0 + .48), (-.12, y0 + .53)], closed=True, age=.62, ash=0)
        g.poly('Stone', [(x, y0 + .52, z) for x, z in gehrung(R, -.10)], n=(0, 1, 0), age=.7, ash=0)
        g.kol(R, y0 - 1.0, y0 + 2.6)
    k = max(3, int(round(L / .155)))
    oben = y0 + 2.42
    for y, r in ((f + .04, .020), (f + .34, .014), (oben - .34, .014), (oben, .020)):
        stab(g, q(0, y), q(L, y), r)
    vor = g.grp
    for i in range(k + 1):
        s = L * i / k
        lang = i % 2 == 0
        sp = oben + (.30 if lang else .10)
        stab(g, q(s, f), q(s, sp), .0105)
        if lang:                                                 # Lanzenblatt mit Wulst
            x, _, z = q(s, 0)
            g.lathe('Eisen', (x, z), [(.012, sp - .03), (.024, sp), (.014, sp + .02), (.034, sp + .08), (.022, sp + .16), (0, sp + .27)], 4, **N0)
    g.grp = 'nah'
    for i in range(k):
        s = L * (i + .5) / k
        th = np.linspace(0, 2 * math.pi, 9)
        for y, r in ((f + .19, .062), (oben - .17, .055)):
            g.tube('Eisen', [q(s + r * math.cos(v), y + r * math.sin(v)) for v in th], .0075, 3, **N0)
    g.grp = vor


def tor(g):
    p = {k: np.array(E_(*v)) for k, v in PFEILER.items()}
    folge = ['a0', 'a', 'b', 'c', 'd', 'e', 'f', 'f0']
    masse = dict(a0=(.80, .80), a=(.98, .98), b=(1.92, 1.06), c=(1.02, 1.02), d=(1.02, 1.02), e=(1.92, 1.06), f=(.98, .98), f0=(.80, .80))
    richt = dict(a0=(-1, 0), a=(-.86, .51), b=(-.30, .954), c=(0, 1), d=(0, 1), e=(.34, .94), f=(.72, .694), f0=(1, 0))
    for k in folge:
        c, t = p[k], np.array(richt[k], float)
        t = t / np.linalg.norm(t)
        l, b = masse[k]
        h = 4.20 if k.endswith('0') else 4.36
        torpfeiler(g, c, t, l, b, h, .10 if k in 'be' else 0)
        n = np.array([-t[1], t[0]])
        aus = n if n @ (np.array([-1.0, 0])) > 0 else -n         # zum Platz
        yaw = math.atan2(-aus[0], -aus[1])
        y = h + .055
        G = {'a0': [('jo_putto_kruke', 0, 1.18)], 'a': [('co_fackel', 0, 1.42)], 'b': [('co_helmkind', -.44, 1.36), ('co_buendel', .46, 1.42)], 'c': [('co_laterne', 0, 1.46)],
             'd': [('co_laterne_r', 0, 1.46)], 'e': [('co_koecher', -.46, 1.42), ('co_helmkind', .46, 1.36)], 'f': [('co_fackel_r', 0, 1.42)], 'f0': [('jo_putto_hut', 0, 1.18)]}[k]
        for nm, u, m in G:
            q = c + t * u
            figurensockel(g, q, t, y - .02, .94 if len(G) > 1 else .92 if not k.endswith('0') else .52, .66 if not k.endswith('0') else .50)
            g.fig(nm, float(q[0]), y + .15, float(q[1]), yaw, m)
    # Gitterfelder zwischen den Pfeilern
    halb = lambda k, r: (masse[k][0] / 2) if k not in ('a', 'f') else .52
    for u, v in (('a0', 'a'), ('a', 'b'), ('b', 'c'), ('d', 'e'), ('e', 'f'), ('f', 'f0')):
        e = p[v] - p[u]
        L = np.linalg.norm(e)
        e = e / L
        lanzengitter(g, p[u] + e * (halb(u, 0) - .02), p[v] - e * (halb(v, 0) - .02))
    # offene Torflügel, nach innen geschlagen
    for k, q in (('c', 1), ('d', -1)):
        a = p[k] + np.array([.22, q * .56])
        lanzengitter(g, a, a + np.array([1.52, q * .10]), HO, tor=True)
        for y in (HO + .35, HO + 2.1):
            stab(g, (a[0], y, a[1]), (a[0] - .10, y, a[1] - q * .08), .018)
    # Lampenpoller neben der Einfahrt und Absperrpfosten
    for x, z in ((836.75, -175.55), (836.90, -173.05)):
        x, z = E_(x, z)
        g.lathe('Eisen', (x, z), [(.075, HO - .1), (.075, HO + .05), (.045, HO + .08), (.04, HO + 1.18), (.085, HO + 1.22)], 8, **N0)
        g.lathe('Milchglas', (x, z), [(.085, HO + 1.22), (.125, HO + 1.52)], 4, **N0)
        g.lathe('Eisen', (x, z), [(.15, HO + 1.52), (.15, HO + 1.54), (.05, HO + 1.66), (.02, HO + 1.72), (0, HO + 1.76)], 4, **N0)
    x, z = E_(836.45, -174.30)
    g.lathe('Eisen', (x, z), [(.05, HO - .1), (.05, HO + .82), (.062, HO + .84), (.062, HO + .90), (.02, HO + .95), (0, HO + .96)], 8, **N0)


def gastgarten(g):
    """Tische und Schirme des Cafés im Ehrenhof, Kübelbäume am Tor"""
    rng = np.random.default_rng(1764)
    for x, z in ((845.2, -178.7), (850.4, -178.3), (845.4, -171.0), (850.6, -170.7)):
        x, z = E_(x, z)
        schirm(g, x, z, HO, 1.9, False, 'SchirmHell')
        for u, v in ((-1.0, -.6), (1.05, .5)):
            tisch(g, x + u, z + v, HO, rng)
    for x, z in ((836.35, -177.9), (836.55, -170.75), (853.9, -180.6), (854.0, -169.3)):
        x, z = E_(x, z)
        kuebelbaum(g, x, z, HO - .02, rng, 2.2, .52)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.66, 0), (8.24, .83), (9.2, .9)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    fluegel(g, NF, True)
    fluegel(g, SF, False)
    tor(g)
    gastgarten(g)
    return g


@gehoben(HOEHEN)
def strahler():
    out = []
    for x, z, watt in ((846, -175, 500), (836, -174.3, 260)):
        x, z = E_(x, z)
        out.append(((x, .9, z), watt))
    return out
