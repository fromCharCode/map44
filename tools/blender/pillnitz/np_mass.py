"""Neues Palais: gemeinsame Maße. Hauskoordinaten: Ursprung in der Mitte der Front zum Lustgarten, +z blickt in den Lustgarten, x nach
rechts vom Fliederhof aus gesehen links. Achse durch Spiegelung der Dachform im DOM1 bestimmt, Wandfluchten aus dem Kataster, Dachprofile
als Medianschnitte aus dem DOM1. Dessen Raster nimmt je Meter den höchsten Punkt und schiebt Traufen um rund 0,6 m nach außen: Die
Dachkanten kommen deshalb aus Frontalfotos, ebenso Fenster und Gesimse (am Grundriss geeicht)"""
from pillib import *

NEU = dict(x=9795.97, z=4835.66, yaw=-133.3713, boden=.1)
SAAL, HOF = 4.45, .65                                            # Fußboden hinter der Gartenfront, Hof auf der Rückseite 2,4 m unter dem Lustgarten
XB = 12.6                                                        # halbe Breite des Mittelbaus
ZR = -19.25                                                      # Rückfront des Mittelbaus
ZWV, ZWH, XE = -3.85, -16.9, 29.6                                # Zwischentrakte: vorn, hinten, Kante am Eckpavillon
XI, XA = 28.2, 41.3                                              # Seitenflügel: Hofwand, Außenwand
PUTZ, FUGE, STEIN = 'PiWeiss', 'PiGrauNut', 'PiSandGrau'
# Dachprofile als (Einzug, Höhe) ab Traufe
D_MITTE = [(0, 12.90), (.3, 13.02), (.65, 13.22), (1.0, 13.50), (1.4, 13.90), (1.8, 14.38), (2.25, 14.93), (2.75, 15.45), (3.25, 16.08), (3.75, 16.87), (4.25, 17.76), (4.75, 18.75), (5.2, 19.70), (5.55, 20.45)]
D_NIEDER = [(0, 10.22), (.4, 10.36), (.8, 10.56), (1.2, 10.82), (1.65, 11.12), (2.15, 11.45), (2.65, 11.80), (3.15, 12.20), (3.65, 12.65), (4.15, 13.15), (4.65, 13.75), (5.15, 14.45), (5.6, 15.08)]


D_ECK = [(0, 12.90), (.4, 13.06), (.85, 13.35), (1.3, 13.72), (1.8, 14.20), (2.3, 14.75), (2.8, 15.30), (3.3, 16.0), (3.8, 16.9), (4.3, 17.9), (4.75, 18.7), (5.05, 19.15)]
D_HOCH = [(0, 13.05), (.4, 13.20), (.9, 13.46), (1.4, 13.80), (2.0, 14.16), (2.6, 14.56), (3.1, 14.95), (3.6, 15.36), (4.1, 15.92), (4.6, 16.62), (5.1, 17.42), (5.55, 18.10)]


def hoch(prof, e):
    return float(np.interp(e, [p[0] for p in prof], [p[1] for p in prof]))


def einzug(prof, y):
    return np.interp(y, [p[1] for p in prof], [p[0] for p in prof])


def faecher(g, w, s, y, r, d, n=7):
    """strahlenförmige Sprossen im Halbkreis über dem Kämpfer"""
    if lmlib.GROB:
        return
    m = dict(age=0, ash=0)
    for i in range(1, n):
        a = math.pi * i / n
        P = [(s + k * math.cos(a), y + k * math.sin(a)) for k in (r * .34, r)]
        n_ = np.array([-math.sin(a), math.cos(a)]) * .022
        S = np.array([P[0][0] + n_[0], P[1][0] + n_[0], P[1][0] - n_[0], P[0][0] - n_[0]])
        Y = np.array([P[0][1] + n_[1], P[1][1] + n_[1], P[1][1] - n_[1], P[0][1] - n_[1]])
        V, N = w.map(S, Y, np.full(4, d), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add('PiRahmenHell', V, N, np.zeros((4, 2)), [(0, 2, 1), (0, 3, 2)], **m)
    g.sweep('PiRahmenHell', [(s - r * .36 * math.cos(t), y + r * .36 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], [(.025, d - .02), (.025, d), (-.025, d), (-.025, d - .02)], w=w, plane='v', **m)


def bogenfenster(g, w, s, br, y0, y1, dep, tuer=False, cols=4, rows=5, bank=False):
    """Rundbogenfenster mit Fächer; als Tür zweiflügelig mit großen Scheiben über einem Sockelfeld"""
    o = fenster(g, w, s, br, y0, y1, 'arch', fasche=(STEIN, .18), rows=3 if tuer else rows, cols=2 if tuer else cols, bank=bank, holz='PiRahmenHell', kaempfer=y1, dep=dep)
    faecher(g, w, s, y1, br / 2 - .05, -dep + .055)
    if tuer and not lmlib.FLACH:
        g.box(w, s - br / 2 + .05, s + br / 2 - .05, y0, y0 + .52, -dep, -dep + .06, 'PiRahmenHell', faces='ft', **N0)
        g.box(w, s - .075, s + .075, y0 + .5, y1, -dep, -dep + .07, 'PiRahmenHell', faces='flr', **N0)
    return o


def verdachung(g, w, s, br, y, giebel=False):
    """gerade Verdachung über den Fenstern zum Hof, an den Mittelachsen der hohen Teile mit flachem Giebel"""
    a, b = s - br / 2, s + br / 2
    P = [(.0, y - .16), (.05, y - .14), (.09, y - .05), (.22, y), (.22, y + .07), (.0, y + .12)]
    g.sweep(STEIN, [(a, 0), (b, 0)], P, w=w, caps=True, age=.45, ash=0)
    if giebel:
        h = .42
        g.between(w, np.array([a + .1, s, b - .1]), np.full(3, y + .05), np.array([y + .06, y + h, y + .06]), .04, PUTZ, age=.3, ash=0)
        g.sweep(STEIN, [(a - .02, y + .06), (s, y + h + .02), (b + .02, y + .06)], [(.12, 0), (.12, .20), (.05, .22), (0, .10), (0, .04)], w=w, plane='v', caps=True, age=.45, ash=0)


def hofwand(g, w, achsen, y_trauf, tuer=(), giebel=(), a=0.0, b=None, ober=None, durch=None, extra=()):
    """zweigeschossige Front zum Fliederhof: Steinsockel, genutetes Erdgeschoss, Steinband, Rechteckfenster mit Verdachung"""
    b = w.L if b is None else b
    unten, oben = [], []
    for i, s in enumerate(list(achsen) + list(extra)):               # extra: Türen in eigener Achse ohne Fenster darüber
        if i == durch:                                           # Durchgang in den Park, Wände und Decke setzt das Modul
            o = Op(s, 2.0, .30, 3.30)
            g.fenster(w, o, .24, frame=[(.18, 0), (.18, .05), (0, .05)], mat=STEIN, glas=None, sill=False, age=.4, ash=0)
            o.flach = False
            unten.append(o)
        elif i in tuer or i >= len(achsen):
            o = Op(s, 1.25, HOF + .12, 3.25)
            g.fenster(w, o, .22, frame=[(.15, 0), (.15, .04), (0, .04)], mat=STEIN, glas=None, age=.35, ash=0)
            if not lmlib.FLACH:
                tuerblatt(g, w, o, -.18, 'PiRahmenHell', kaempfer=o.y1)
            else:
                o.flach = True
                g.rect(w, o.a, o.b, o.y0, o.y1, .05, 'PiRahmenHell', **N0)
            unten.append(o)
        else:
            unten.append(fenster(g, w, s, .98, 1.72, 3.30, fasche=(STEIN, .12), cols=4, rows=4, holz='PiRahmenHell', dep=.2))
        if i >= len(achsen):
            continue
        oben.append(fenster(g, w, s, 1.2, 5.10, 7.05, fasche=(STEIN, .15), cols=2, rows=4, holz='PiRahmenHell', dep=.22))
        verdachung(g, w, s, 2.45, 7.72, i in giebel)
        if ober:
            oben.append(fenster(g, w, s, .92, ober[0], ober[1], fasche=(STEIN, .12), cols=2, rows=2, holz='PiRahmenHell', dep=.2))
    lochwand(g, w, a, b, .3, 4.05, unten, mat=FUGE, age=.35, ash=0)
    L = [(a, 0), (b, 0)]
    teile = [(a, b)] if durch is None else [(a, achsen[durch] - 1.18), (achsen[durch] + 1.18, b)]
    lochwand(g, w, a, b, 4.05, y_trauf, oben, mat=PUTZ, age=.3, ash=0)
    for p, q in teile:
        g.sweep('PiStein', [(p, 0), (q, 0)], [(.07, .3), (.07, 1.28), (.02, 1.34), (0, 1.34)], w=w, caps=durch is not None, age=.55, ash=0)
    g.box(w, a, b, 4.05, 4.98, 0, .035, STEIN, faces='ftb', age=.4, ash=0)
    g.sweep(STEIN, L, [(.035, 4.90), (.09, 4.95), (.09, 5.02), (0, 5.06)], w=w, age=.45, ash=0)
    return unten + oben


def kranzgesims(g, path, y, aus, closed=False, tief=.05):
    """Gesims aus Sandstein unter der Traufe; y = Unterkante der Rinne"""
    g.sweep(STEIN, path, [(-tief, y - .52), (.05, y - .50), (.07, y - .36), (aus * .45, y - .22), (aus * .82, y - .10), (aus, y - .06), (aus, y)], closed=closed, age=.5, ash=0)
    traufe(g, path, y, aus, closed=closed)


def _luke(g):
    """kleine Dachluke mit rundem Fenster, Front bei z = 0"""
    b, h = .40, .86
    w = Wand([(-b, 0), (b, 0)])
    g.rect(w, 0, 2 * b, -.4, h, 0, 'PiHell', age=.35, ash=0)
    g.scheibe(w, b, .46, [(.30, 0), (.30, .05), (.22, .06), (.20, .02)], 16, 'PiHell', age=.3, ash=0)
    g.scheibe(w, b, .46, [(.21, .012), (0, .013)], 16, 'BlechDunkel', **N0)
    if not lmlib.GROB:
        for q in ((b - .02, b + .02, .26, .66), (b - .20, b + .20, .44, .48)):
            g.box(w, *q, .012, .04, 'PiRahmenHell', faces='flrtb', **N0)
    for x in (-b, b):
        v = Wand([(x, -1.4), (x, 0)]) if x < 0 else Wand([(x, 0), (x, -1.4)])
        g.rect(v, 0, v.L, -.4, h, 0, 'PiSchiefer', age=.3, ash=0)
    f = b + .16
    P = [(0, h - .02), (f * .35, h + .07), (f * .7, h + .22), (f, h + .44)]
    vl, vr = np.array([(-f + e, y, .16 - e) for e, y in P]), np.array([(f - e, y, .16 - e) for e, y in P])
    hl, hr = np.array([(-f + e, y, -1.6) for e, y in P]), np.array([(f - e, y, -1.6) for e, y in P])
    for A, B in ((vl, vr), (hl, vl), (vr, hr)):
        haut(g, A, B, 'PiSchiefer', .35, m=1)
    kugel(g, 0, h + .42, -b, .07, 'stab', mat='BlechDunkel')


def luke(g, x, y, z, grad):
    setze(g, teil('luke', _luke), x, y, z, grad)


def dunkle_spitzen(g):
    """Am Neuen Palais sind Gaubenfenster weiß und die Spitzen der Gauben und Türmchen dunkel, vergoldet ist nur die Fahne des Uhrturms"""
    umfaerben(g, {'PiRahmen': 'PiRahmenHell'}, lambda V, n: True)
    return umfaerben(g, {'Gold': 'BlechDunkel'}, lambda V, n: V[:, 1].max() < 24)
