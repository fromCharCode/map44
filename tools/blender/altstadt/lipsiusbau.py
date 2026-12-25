"""Ausstellungsgebäude des Sächsischen Kunstvereins (Lipsiusbau) an der Brühlschen Terrasse: drei Triumphbogenfronten, Skulpturenhalle,
Säulenvorhalle zur Terrasse, Bogenfassade mit Freitreppe zum Georg-Treu-Platz und die gefaltete Glaskuppel mit Fama.

Grundriss nach LoD2, Achsen und Höhen aus Fotos: Ostfront entzerrt, Höhen aus zwei Luftbildern mit bestimmtem Kameraort
(Hauptgesims 18,1, Attika 24, Glasfuß 33,0, Kugelmitte 46,6).
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from terrassenlib import *
from akademielib import *

OX, OZ = 905.0, -236.0
INFO = {"file": "lipsiusbau.glb", "x": OX, "z": OZ, "yaw": 0.0, "teilhoehe": 19.5, "zelle": 26.0, "boden": -.45,
        "notes": "Lipsiusbau der Kunstakademie mit Glaskuppel: Grundriss LoD2, Gliederung aus entzerrten Fotos."}
PLATZ, TER = -.45, 4.72                                # Georg-Treu-Platz, Terrasse
YB, YS, YG, YK, YA = 5.44, 7.90, 16.40, 18.10, 24.0    # Sockelgesims, Säulenfuß, Gebälk unten/oben, Attika
KK = (YK - YG) / 1.9
RV = .77                                               # Vorsprung des Erdgeschosses
C = np.array((894.25 - OX, -228.5 - OZ))
# Hauptachse: s entlang der Ostfront nach Nordost, d nach außen (Südost)
O1, T1 = np.array((909.8 - OX, -213.0 - OZ)), np.array((.74158, -.67087))
O2, T2 = np.array((875.4 - OX, -209.5 - OZ)), np.array((.98899, .14801))
N1, N2 = np.array((-T1[1], T1[0])), np.array((-T2[1], T2[0]))
P = lambda s, d=0.0: tuple(O1 + T1 * s + N1 * d)
Q = lambda s, d=0.0: tuple(O2 + T2 * s + N2 * d)
S0, S1, S2, S3 = -.37, 15.23, 39.90, 55.50             # Südostpavillon, Halle, Kopfbau
MP, HB = 7.43, 7.80
DT = -25.9                                             # Tiefe des Kopfbaus
RA, RS = 16.25, 16.55                                  # Halbmesser der Trommel hinten, der Bogenfassade
HELL, OCKER, DUNKEL = .26, .52, .90
_w = lambda s, d, y: (P(s, d)[0] + OX, y, P(s, d)[1] + OZ)
_q = lambda s, d, y: (Q(s, d)[0] + OX, y, Q(s, d)[1] + OZ)
ANSICHTEN = {
    'ost': (_w(29, 44, 1.6), _w(27, 0, 11.5), 66, (150, 40)), 'pav': (_w(7, 27, 1.6), _w(7.4, 0, 12.5), 70, (150, 42)),
    'halle': (_w(27.5, 17, 1.6), _w(27.5, 0, 9.5), 78, (150, 42)), 'terrasse': (_w(92, 26, 6.4), _w(56, -12, 13), 46, (110, 35)),
    'portikus': (_w(84, -12, 6.4), _w(56, -13, 14), 62, (80, 40)), 'sued': ((905, 1.6, -168), (897, 13, -215), 62, (205, 42)),
    'treppe': ((902, 1.6, -193), (898, 6.5, -213), 72, (205, 42)), 'west': ((846, 1.6, -204), (882, 12, -221), 56, (235, 38)),
    'luft': ((797, 68, -156), (902, 12, -232), 44, (200, 45)), 'fluss': ((870, 46, -400), (905, 16, -245), 32, (320, 40)),
    'foto_no': ((997.9, 6.8, -284.7), (951.2, 10.5, -267.0), 34.9, (165, 40)), 'dach': ((880, 52, -262), (884, 23, -236), 50, (200, 45)),
    'bogen': (_w(7, 11, 1.8), _w(7.4, 0, 11.5), 80, (150, 42)), 'kuppel': ((930, 40, -190), (894.25, 37, -228.5), 40, (190, 40)),
}


def schnitt(p, t, r):
    """Weg von p in Richtung t bis zum Kreis um die Kuppelachse mit Halbmesser r (erster Treffer)"""
    p, t = np.array(p) - C, np.array(t)
    b = p @ t
    return -b - math.sqrt(b * b - (p @ p - r * r))


DW = schnitt(P(S0), -N1, RS)                           # Tiefe der freien Seitenwände neben der Bogenfassade
DE = schnitt(Q(S1), -N2, RS)
AW = lambda p: math.degrees(math.atan2(p[1] - C[1], p[0] - C[0]))
A0, A1 = AW(Q(S1, -DE)), AW(P(S0, -DW))                # Winkel der Bogenfassade
B0, B1 = AW(P(S1, -25.6)), AW(Q(S0, -21.4))            # Winkel der rückwärtigen Trommel
AM = (A0 + A1) / 2
kreis = lambda r, a0, a1, n=40: bogen(C[0], C[1], r, a0, a1, n)


# ---------------------------------------------------------------- Bauglieder
def brocken(g, w, pts, d0, d1, seed, mat='Stone', alt=.9, n=5, rau=.10):
    """roh gespitzter Quader der Zyklopenbögen: Viereck in der Wandebene [(s, y)] von links unten im Uhrzeigersinn, unregelmäßige Stirn"""
    rng = np.random.default_rng(seed)
    n = 2 if lmlib.FLACH else 3 if lmlib.GROB else n              # die Stirn verliert in der Ferne ihre Brüche
    a, b, c, e = [np.array(p, float) for p in pts]
    u = np.linspace(0, 1, n)
    U, V = np.meshgrid(u, u, indexing='ij')
    S = a[0] * (1 - U) * (1 - V) + b[0] * (1 - U) * V + c[0] * U * V + e[0] * U * (1 - V)
    Y = a[1] * (1 - U) * (1 - V) + b[1] * (1 - U) * V + c[1] * U * V + e[1] * U * (1 - V)
    rand = np.minimum(np.minimum(U, 1 - U), np.minimum(V, 1 - V))
    # Bruchmuscheln: grobe Buckel über den ganzen Stein, dazu flache kleine Schläge
    K = rng.uniform(-1, .7, (4, 4))
    ku_ = lambda x: np.stack([np.interp(x, np.linspace(0, 1, 4), np.eye(4)[i]) for i in range(4)], -1)
    s_ = lambda x: x * x * (3 - 2 * x)
    k_ = ku_(s_(u * 3 % 1) / 3 + np.floor(u * 3) / 3)
    D = d1 + rau * (.62 * (k_ @ K @ k_.T) + rng.uniform(-.16, .16, U.shape)) - (rand < .01) * rau * 1.1
    D[0, 0] = D[0, -1] = D[-1, 0] = D[-1, -1] = d1 - rau * 1.45
    # flach schattierte Bruchflächen, dazu die vier Seiten
    X = np.stack([S, Y, D], -1)
    F = []
    for i in range(n - 1):
        for j in range(n - 1):
            F += [(X[i, j], X[i, j + 1], X[i + 1, j + 1]), (X[i, j], X[i + 1, j + 1], X[i + 1, j])]
    for L in (X[0], X[:, -1], X[-1][::-1], X[::-1, 0]):
        for p, q in zip(L, L[1:]):
            p0, q0 = np.array([p[0], p[1], d0]), np.array([q[0], q[1], d0])
            F += [(p0, q0, q), (p0, q, p)]
    F = np.array(F)
    nn = np.cross(F[:, 2] - F[:, 0], F[:, 1] - F[:, 0])
    nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1))[:, None]
    m = np.array([(a + b + c + e)[0] / 4, (a + b + c + e)[1] / 4, d0])
    sg = np.sign((nn * (F.mean(1) - m)).sum(1))
    nn *= np.where(sg == 0, 1, sg)[:, None]
    f = F.reshape(-1, 3)
    # Stirn weich schattieren: gemittelte Flächennormalen, sonst zerfällt der Stein in Splitter
    v = np.repeat(nn, 3, 0)
    k = 6 * (n - 1) ** 2
    ecke = np.round(f[:k], 5)
    _, z = np.unique(ecke, axis=0, return_inverse=True)
    z = z.ravel()
    M = np.zeros((z.max() + 1, 3))
    np.add.at(M, z, v[:k])
    M /= np.maximum(1e-9, np.linalg.norm(M, axis=1))[:, None]
    v[:k] = M[z] * .8 + v[:k] * .2
    v /= np.linalg.norm(v, axis=1)[:, None]
    W, N = w.map(f[:, 0], f[:, 1], f[:, 2], v)
    g.add(mat, W, N, f[:, :2], np.arange(len(f)).reshape(-1, 3), age=alt, ash=0)


def konsole_attika(g, w, s, d, y0=20.0, h=2.45, b=.72):
    """Volutenkonsole der Attika mit Löwenmaske, Schuppenband und Pranke"""
    k = dict(age=.88, ash=0)
    g.sweep('Stone', [(s - b / 2, 0), (s + b / 2, 0)], [(d, y0), (d + .58, y0 + .02), (d + .70, y0 + .16), (d + .62, y0 + .42), (d + .36, y0 + .62), (d + .26, y0 + 1.1), (d + .24, y0 + h * .72), (d + .34, y0 + h * .86), (d + .30, y0 + h * .96), (d, y0 + h)], w=w, caps=True, **k)
    x, z = w.xz(s, d + .26)
    g.fig('loewe', x, y0 + h * .56, z, w.yaw(s), .78)
    vor, g.grp = g.grp, 'nah'
    for i in range(3):
        g.box(w, s - b / 2 + .04 + i * b * .31, s - b / 2 + .04 + i * b * .31 + b * .25, y0 - .02, y0 + .34, d + .55, d + .82, c=.05, **k)
    g.grp = vor


def palmette(g, w, s, d, y, b=.80, h=1.20, alt=.80):
    """Stirnziegel über der Attika: Palmette auf kleinem Block"""
    k = dict(age=alt, ash=0)
    g.box(w, s - b * .36, s + b * .36, y - .05, y + h * .26, d - .24, d + .24, faces='flrtb', **k)
    g.box(w, s - b * .30, s + b * .30, y + h * .24, y + h * .38, d - .20, d + .20, faces='flrt', c=.03, **k)
    _, n = w.at(np.array([s]))
    aus, tw = np.array([n[0, 0], 0, n[0, 1]]), np.array([n[0, 1], 0, -n[0, 0]])
    x, z = w.xz(s, d)
    for i in range(7):
        a = math.radians(12 + 26 * i)
        up = tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a)
        L = h * (.42 + .20 * math.sin(a))
        for e in (1, -1):
            g.leaf((x + aus[0] * e * .06, y + h * .40, z + aus[2] * e * .06), aus * e, up, L, .20, .10, 'Stone', nu=2, nv=3, lobes=False, **k)
    g.scheibe(w, s, y + h * .46, [(b * .26, d - .12), (b * .26, d + .12), (b * .16, d + .20), (0, d + .22)], 8, **k)


def aedikula_bogen(g, w, m, d=0.0, tuer_=False, alt=HELL, unten=YB, gemaelde=False):
    """Mittelfeld der Triumphbogenfront: Bogenfenster mit gekuppelter Kleinordnung, Archivolte, Zwickelfiguren, Porphyrtafel"""
    k = dict(age=alt, ash=0)
    r, yi = 1.68, 13.10
    o = Op(m, 2 * r, 6.75, yi, 'arch')
    g.raum = 5
    g.fenster(w, o, 1.05, d=d, frame=None, cols=5, rows=8, bar=.045, rahmen=.09, glas='GlasHaus', holz='Eisen', **k)
    if tuer_:
        # Holztür mit Segmentgiebel, füllt die Öffnung bis zum Kämpfer der Kleinordnung
        e = d - .92
        tuer(g, w, m, 2.3, 6.75, 9.55, e, 2, 3, 'TuerHolz')
        for q in (-1, 1):
            g.rect(w, m + q * 1.42 - .24, m + q * 1.42 + .24, 6.75, 9.55, e + .02, 'TuerHolz', **N0)
            g.rect(w, m + q * 1.42 - .15, m + q * 1.42 + .15, 7.55, 9.3, e + .035, 'GlasHaus', **N0)
            g.box(w, m + q * 1.17 - .06, m + q * 1.17 + .06, 6.75, 9.6, e, e + .12, 'TuerHolz', **N0)
        g.sweep('TuerHolz', w.teil(m - r, m + r), [(e, 9.55), (e + .10, 9.57), (e + .12, 9.72), (e + .22, 9.76), (e + .24, 9.86), (e, 9.9)], caps=True, **N0)
        haube(g, w, m, 9.86, 2.5, 'seg', .55, .14, .22, 'TuerHolz', **N0)
    # Kleinordnung: Postamente, glatte Säulen, verkröpftes Gebälk als Kämpfer
    for q in (-1, 1):
        x = m + q * 2.36
        g.box(w, x - .46, x + .46, unten, 7.02, d, d + .78, faces='flr', c=.02, **k)
        g.box(w, x - .52, x + .52, 7.02, 7.16, d, d + .84, c=.03, **k)
        g.column((x, d + .40), .285, 7.16, 11.95, w=w, hb=.30, hc=.62, segs=16, trommel=9, **k)
        g.pilaster(w, x, .60, .10, 7.16, 11.95, hb=.30, hc=.62, **k)
        # glattes Feld daneben mit Kannelurenfries
        a, b = sorted((m + q * 2.86, m + q * 3.66))
        g.box(w, a, b, 7.16, 11.25, d, d + .06, faces='flrtb', c=.015, **k)
        g.box(w, a, b, 11.32, 11.80, d, d + .09, faces='flrtb', **k)
        vor, g.grp = g.grp, 'nah'
        for i in range(6):
            t = a + (b - a) * (i + .5) / 6
            g.box(w, t - .035, t + .035, 11.38, 11.74, d + .09, d + .13, faces='flrt', **k)
        g.grp = vor
        L = kropf(w, [(x, 1.02, .76)], min(a, x - .64) if q > 0 else a, max(b, x + .64) if q < 0 else b, d)
        g.box(w, x - .77, x + .77, 11.95, 12.05, d, d + 1.03, faces='b', **k)
        # zur Öffnung hin läuft das Gebälk in die Laibung
        g.sweep('Stone', L, [(.02, 11.95), (.06, 11.95), (.06, 12.18), (.10, 12.21), (.04, 12.26), (.04, 12.60), (.12, 12.66), (.14, 12.76), (.26, 12.80), (.28, 12.96), (.34, 13.02), (.34, 13.08), (-.7, 13.12)], caps=True, **k)
    # Archivolte
    n = 27
    au = [(m - r * math.cos(math.pi * i / (n - 1)), yi + r * math.sin(math.pi * i / (n - 1))) for i in range(n)]
    g.sweep('Stone', au, [(.98, d), (.98, d + .20), (.90, d + .26), (.76, d + .24), (.70, d + .16), (.44, d + .16), (.40, d + .10), (.16, d + .10), (.12, d + .05), (0, d + .05), (0, d - .1)], w=w, plane='v', **k)
    # Fries, Rosetten, Porphyrtafel
    g.box(w, m - 2.1, m + 2.1, 15.98, 16.34, d, d + .05, 'TafelRot', **N0)
    g.sweep('Stone', [(m - 2.1, 15.98), (m - 2.1, 16.34), (m + 2.1, 16.34), (m + 2.1, 15.98)], [(.07, d), (.07, d + .08), (0, d + .08), (0, d + .04)], w=w, plane='v', closed=True, **k)
    for q in (-1, 1):
        x = m + q * 2.86
        g.scheibe(w, x, 16.02, [(.36, d), (.36, d + .06), (.30, d + .14), (.16, d + .10), (.10, d + .22), (0, d + .25)], 10, age=.72, ash=0)
        vor, g.grp = g.grp, 'nah'
        _, nn = w.at(np.array([x]))
        aus, tw = np.array([nn[0, 0], 0, nn[0, 1]]), np.array([nn[0, 1], 0, -nn[0, 0]])
        X = w.xz(x, d + .10)
        for i in range(8):
            a = math.tau * i / 8
            g.leaf((X[0], 16.02, X[1]), aus, tw * math.cos(a) + np.array([0, 1, 0]) * math.sin(a), .42, .22, .10, 'Stone', nu=2, nv=3, lobes=False, age=.72, ash=0)
        g.grp = vor
        X = w.xz(m + q * 2.62, d - .02)
        g.fig('zwickel_l' if q < 0 else 'zwickel_r', X[0], 13.16, X[1], w.yaw(m), 2.55)
    schlussstein(g, w, m, 14.75, 15.98, .82, .54, .42, .55, d0=d)
    X = w.xz(m, d + .40)
    g.fig('maske', X[0], 15.22, X[1], w.yaw(m), .74)
    return o


def erdgeschossfenster(g, w, m, d, br=3.5, rot=True, y0=1.15):
    """Stichbogenöffnung im Bossengeschoss mit roten Fenstertüren und Gitter davor"""
    g.raum = 0
    o = Op(m, br, y0, 3.65, 'seg', .62)
    g.fenster(w, o, 1.0, d=d, frame=None, cols=6, rows=1, bar=.07, rahmen=.12, glas='GlasHaus', holz='FensterRot', age=.8, ash=0)
    e = d - .92
    g.box(w, m - br / 2, m + br / 2, 2.95, 3.10, e, e + .16, 'FensterRot', **N0)
    for q in (-.5, .5):
        g.box(w, m + q * br * .34 - .08, m + q * br * .34 + .08, y0, 3.7, e, e + .18, 'FensterRot', **N0)
    g.box(w, m - br / 2, m + br / 2, y0, y0 + .55, e, e + .08, 'FensterRot', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(23):
        x = m - br / 2 + br * (i + .5) / 23
        g.box(w, x - .014, x + .014, y0 - .55, y0 + .62, d - .12, d - .09, 'Eisen', faces='flr', **N0)
    for y in (y0 - .45, y0 + .5):
        g.box(w, m - br / 2, m + br / 2, y, y + .035, d - .13, d - .08, 'Eisen', faces='ftb', **N0)
    g.grp = vor
    return o


SOCKELGESIMS = [(0, YB - .55), (.05, YB - .52), (.05, YB - .40), (.16, YB - .33), (.30, YB - .26), (.33, YB - .10), (.30, YB - .02), (-.45, YB + .02)]


def bossen(g, w, s0, s1, y0, y1, ops=(), d=0.0, alt=.72, mat='Bossen'):
    lochwand(g, w, s0, s1, y0, y1, list(ops), d=d, mat=mat, age=alt, ash=1.0)


def erdgeschoss(g, w, s0, s1, ops, d=RV, fuss=PLATZ, alt=.68):
    """Bossengeschoss mit dunklem Sockel"""
    bossen(g, w, s0, s1, 1.0, YB - .4, ops, d, alt)
    g.box(w, s0, s1, fuss - .8, 1.0, d - .02, d + .10, 'Stone', faces='lr', age=.96, ash=.8)      # mit Seiten: der Sockel tritt 10 cm vor
    g.sweep('Stone', w.teil(s0, s1), [(d + .10, .92), (d + .12, .98), (d + .02, 1.06), (d - .02, 1.08)], caps=True, age=.92, ash=0)


def inschrift(g, w, m, y, text, d, h=.42, breite=5.55):
    """Zeile der Attikatafel, lange Zeilen werden kleiner geschrieben, damit sie auf die Tafel passen"""
    b = sum(ABC[c][0] + .22 for c in text) - .22
    h = min(h, breite / b)
    schrift(g, w, m, y + (.42 - h) / 2, h, text, d, 'Stone', dick=.17, spat=.22, alt=.80)


def front(g, w, m, zeilen, mitte='fenster', hb=HB):
    """Triumphbogenfront; w = Oberwand (d = 0), m = Mitte, hb = halbe Breite"""
    a, b = m - hb, m + hb
    k = dict(age=DUNKEL, ash=0)
    MS = (m - 4.83, m + 4.83)
    # ---- Erdgeschoss: zwei vortretende Blöcke, dazwischen die Öffnung unter dem Balkon
    if mitte == 'fenster':
        oe = erdgeschossfenster(g, w, m, 1.02)
        erdgeschoss(g, w, a - RV, m - 7.15, [], RV)
        erdgeschoss(g, w, m + 7.15, b + RV, [], RV)
        for q in (-1, 1):
            c0, c1 = sorted((m + q * 3.18, m + q * 7.15))
            erdgeschoss(g, w, c0, c1, [], 1.55)
            for e in (c0, c1):
                x = w.xz(e, 1.55), w.xz(e, RV if abs(e - m) > 5 else 1.02)
                v = Wand([x[1], x[0]] if e == c0 else [x[0], x[1]])
                g.panel(v, 0, v.L, PLATZ - .8, YB - .4, [], mat='Bossen', age=.75, ash=1.0)
        lochwand(g, w, m - 3.18, m + 3.18, 1.0, YB - .4, [oe], d=1.02, mat='Bossen', age=.80, ash=1.0)
        g.panel(w, m - 3.18, m + 3.18, PLATZ - .8, 1.15, [], d=1.10, age=.96, ash=.8)
        # rauer Bogen aus Bruchquadern, Kartusche trägt den Balkon
        for i in range(7):
            t0, t1 = math.pi * (.16 + .68 * i / 7), math.pi * (.16 + .68 * (i + 1) / 7)
            f = lambda t, r: (m - r * 1.75 * math.cos(t) / math.cos(math.pi * .16), 2.55 + (1.72 * r) * math.sin(t))
            r1 = 1.36 if i % 2 else 1.56
            brocken(g, w, [f(t0, 1.0), f(t0, r1), f(t1, r1), f(t1, 1.0)], .98, 1.36 + .10 * (i % 2), 31 * i + int(m * 7), alt=.93)
        X = w.xz(m, 1.36)
        g.fig('kartusche_ak', X[0], 3.85, X[1], w.yaw(m), 1.55)
        # Sockelgesims: Blöcke verkröpft, in der Mitte schwingt es als Balkon vor
        n = 13
        bal = [(m - 2.75 + 5.5 * i / (n - 1), 1.10 + .80 * math.sin(math.pi * i / (n - 1))) for i in range(n)]
        L = [w.xz(a - RV, RV), w.xz(m - 7.15, RV), w.xz(m - 7.15, 1.55), w.xz(m - 3.18, 1.55), w.xz(m - 3.18, 1.10)] + [w.xz(*p) for p in bal] + [w.xz(m + 3.18, 1.10), w.xz(m + 3.18, 1.55), w.xz(m + 7.15, 1.55), w.xz(m + 7.15, RV), w.xz(b + RV, RV)]
        g.poly('Stone', [(x, YB, z) for x, z in [w.xz(a - RV, -.3)] + L + [w.xz(b + RV, -.3)]], n=(0, 1, 0), age=.9, ash=0)
        # Untersicht des Balkons
        g.poly('Stone', [(x, YB - .545, z) for x, z in [w.xz(m - 3.18, .9)] + [w.xz(m - 3.18, 1.10)] + [w.xz(*p) for p in bal] + [w.xz(m + 3.18, 1.10), w.xz(m + 3.18, .9)]], n=(0, -1, 0), age=.92, ash=0)
        wb = Wand([w.xz(s, d - .02) for s, d in bal], True, .35)
        g.balustrade(wb, .30, wb.L - .30, YB, 1.16, .30, -.16, .33, r=.10, age=.40)
        for s in (.12, wb.L - .12):
            g.pfosten(wb, s, .44, YB, 1.22, .44, -.16, age=.45)
        gesims_front(g, L)
    # ---- Obergeschoss
    oo = aedikula_bogen(g, w, m, 0.0, tuer_=mitte == 'tuer')
    bossen(g, w, a, m - 3.72, YS - .6, YG, [], 0, .84)
    bossen(g, w, m + 3.72, b, YS - .6, YG, [], 0, .84)
    g.panel(w, m - 3.72, m + 3.72, YB, YG, [oo], age=HELL, ash=.35)
    for q in (-1, 1):
        c0, c1 = sorted((m + q * 6.35, m + q * hb))
        g.box(w, c0, c1, 11.15, 11.72, 0, .07, faces='flrtb', age=.95, ash=0)
    # Postamente und Wandsockel
    g.sweep('Stone', kropf(w, [(MS[0], 2.95, 1.72)], a, m - 3.30), [(.12, YB - .07), (.12, YB + .20), (.05, YB + .34), (0, YB + .38), (0, YS - .62), (.05, YS - .56), (.05, YS - .46), (.16, YS - .34), (.18, YS - .14), (.12, YS - .04), (-.9, YS)], caps=True, **k)
    g.sweep('Stone', kropf(w, [(MS[1], 2.95, 1.72)], m + 3.30, b), [(.12, YB - .07), (.12, YB + .20), (.05, YB + .34), (0, YB + .38), (0, YS - .62), (.05, YS - .56), (.05, YS - .46), (.16, YS - .34), (.18, YS - .14), (.12, YS - .04), (-.9, YS)], caps=True, **k)
    for s in MS:
        for q in (-.775, .775):
            x = s + q
            g.box(w, x - .64, x + .64, YS, YS + .18, .36, 1.62, **k)
            g.column((x, .98), .45, YS + .18, YG, w=w, hb=.62, hc=1.12, segs=24, trommel=1.55, age=.66, ash=.9)
            g.lathe('Stone', (x, .98), [(.455, 10.75), (.49, 10.78), (.49, 10.90), (.455, 10.93)], 24, w=w, age=.75, ash=0)
            g.pilaster(w, x, .84, .14, YS, YG, hb=.62, hc=1.12, age=.80, ash=.8)
    # ---- Attika
    yw, F = YK + .04, .28
    g.sweep('Stone', kropf(w, [(s, 2.62, .72 + F) for s in MS], a + F, b - F, -F), [(.34, yw), (.34, yw + .55), (.22, yw + .66), (.20, yw + 1.10), (.08, yw + 1.22), (0, yw + 1.30), (0, 22.95)], age=.42, ash=.5)
    ta = 3.02
    c = [(m - ta, 20.42), (m - ta, 21.92), (m + ta, 21.92), (m + ta, 20.42)]
    g.sweep('Stone', c, [(.22, -F), (.22, -F + .10), (.12, -F + .14), (.06, -F + .10), (0, -F + .04)], w=w, plane='v', closed=True, age=.80, ash=0)
    g.rect(w, m - ta, m + ta, 20.42, 21.92, -F + .035, 'Stone', age=.12, ash=0)
    for i, z in enumerate(zeilen):
        inschrift(g, w, m, 21.24 - .60 * i, z, -F + .06)
    for s in MS:
        for q in (-.70, .70):
            konsole_attika(g, w, s + q, .44)
            palmette(g, w, s + q, .30, YA)


ATTIKAFUSS = [(.34, YK + .04), (.34, YK + .59), (.22, YK + .70), (.20, YK + 1.14), (.08, YK + 1.26), (0, YK + 1.34), (0, 22.95)]


def attikagesims(g, L, alt=.55, zu=True):
    g.sweep('Stone', L, [(0, 22.55), (.05, 22.58), (.05, 22.78), (.14, 22.86), (.14, 23.02), (.10, 23.10), (.10, 23.26), (.40, 23.36), (.42, 23.58), (.52, 23.70), (.54, 23.88), (.50, 23.98), (-.75, YA + .03)], closed=zu, age=alt, ash=0)


# ---------------------------------------------------------------- Skulpturenhalle zwischen den Pavillons
def halle(g):
    w = Wand([P(S1, -.35), P(S2, -.35)])
    L, c = w.L, w.L / 2
    AX = (c - 7.55, c, c + 7.55)
    PI = (c - 11.35, c - 3.775, c + 3.775, c + 11.35)
    ops, r = [], 2.2
    e = 1.05
    for i, m in enumerate(AX):
        y0 = PLATZ if i == 1 else .85
        o = Op(m, 2 * r, y0, 2.10, 'arch')
        g.raum = 5
        if i == 1:
            g.fenster(w, o, 1.1, d=e, frame=None, cols=2, rows=1, bar=.10, rahmen=.16, glas='TuerHolz', holz='TuerHolz', sill=False, age=.9, ash=0)
            f = e - 1.02
            tuer(g, w, m, 2.5, y0, 2.35, f, 2, 3, 'TuerHolz')
            for q in (-1, 1):
                g.box(w, m + q * 1.36 - .10, m + q * 1.36 + .10, y0, 3.7, f, f + .14, 'TuerHolz', **N0)
                g.rect(w, m + q * 1.75 - .22, m + q * 1.75 + .22, .9, 2.9, f + .05, 'GlasHaus', **N0)
                g.rect(w, m + q * .62 - .40, m + q * .62 + .40, 2.65, 3.75, f + .05, 'GlasHaus', **N0)
            g.box(w, m - 2.1, m + 2.1, 2.35, 2.58, f, f + .2, 'TuerHolz', **N0)
        else:
            g.fenster(w, o, 1.1, d=e, frame=None, cols=6, rows=3, bar=.06, rahmen=.12, glas='GlasHaus', holz='SprosseHell', age=.9, ash=0)
            f = e - 1.02
            x, z = w.xz(m, f + .02)
            for j in range(1, 7):
                a = math.pi * j / 7
                p, q = [w.xz(m + math.cos(a) * h, f + .03) for h in (.75, 2.1)]
                g.tube('SprosseHell', [(p[0], 2.10 + .75 * math.sin(a), p[1]), (q[0], 2.10 + 2.1 * math.sin(a), q[1])], .025, 4, **N0)
            g.tube('SprosseHell', [(w.xz(m + .75 * math.cos(math.pi * j / 10), f + .03)[0], 2.10 + .75 * math.sin(math.pi * j / 10), w.xz(m + .75 * math.cos(math.pi * j / 10), f + .03)[1]) for j in range(11)], .025, 4, **N0)
        ops.append(o)
        # Zyklopenbogen: raue Keilsteine, drei Schlusssteine wachsen über das Sockelgesims hinaus
        n = 11
        for j in range(n):
            a0, a1 = math.pi * j / n, math.pi * (j + 1) / n
            mitte = abs(j - n // 2) <= 1
            ra = 1.0 + (.62 if j % 2 else .44)
            d1 = e + (.62 if j == n // 2 else .50 if mitte else .24 + .10 * (j % 2))
            f = lambda a, h: (m - h * math.cos(a), 2.10 + h * math.sin(a))
            if mitte:
                y1 = 6.35 if j == n // 2 else 6.05
                k = lambda a: (y1 - 2.10) / math.sin(a)
                q = [f(a0, r), f(a0, k(a0)), f(a1, k(a1)), f(a1, r)]
            else:
                q = [f(a0, r), f(a0, r * ra), f(a1, r * ra), f(a1, r)]
            brocken(g, w, q, e - .05, d1, 100 * i + j, alt=.93, n=5, rau=.12)
        for q in (-1, 1):
            for j in range(3):
                y = PLATZ + 1.0 + j * .66
                x0, x1 = sorted((m + q * r, m + q * (r + (.95 if j % 2 else .62))))
                brocken(g, w, [(x0, y), (x0, y + .64), (x1, y + .64), (x1, y)], e - .05, e + .26, 100 * i + 40 + j * 2 + (q > 0), alt=.93, n=4, rau=.09)
    g.panel(w, 0, L, PLATZ - .8, YB - .4, ops, d=e, mat='Bossen', age=.86, ash=1.0)
    # Sockelgesims, von den Schlusssteinen unterbrochen
    g.sweep('Stone', w.teil(-.2, L + .2), [(e + a, y) for a, y in SOCKELGESIMS[:-1]] + [(-.3, YB + .02)], age=.95, ash=0)
    # Sitzfiguren auf rauen Postamenten zwischen den Bögen
    for i, s in enumerate((c - 3.775, c + 3.775)):
        for j in range(3):
            b = .98 - .05 * j
            y = PLATZ - .1 + j * .78
            brocken(g, w, [(s - b, y), (s - b, y + .77), (s + b, y + .77), (s + b, y)], e, e + 1.05 - .06 * j, 700 + 10 * i + j, alt=.95, n=5, rau=.07)
        g.box(w, s - 1.0, s + 1.0, 2.18, 2.40, e - .05, e + 1.12, c=.04, age=.95, ash=0)
        x, z = w.xz(s, e + .50)
        g.fig('sitz_l' if i == 0 else 'sitz_r', x, 2.38, z, w.yaw(s), 2.55, 'Patina')
    # Oberwand mit Kolossalpilastern
    nis = []
    for i, m in enumerate(AX):
        o = Op(m, 1.36, 7.55, 10.10, 'arch')
        g.nische(w, o, .62, age=.35, ash=0)
        nis.append(o)
        k = dict(age=.34, ash=0)
        # Aedikula: Rahmen, Konsolen, Segmentgiebel mit Muschel
        g.sweep('Stone', [(o.a, 7.55)] + o.contour()[1:-1] + [(o.b, 7.55)], [(.26, 0), (.26, .12), (.20, .16), (.10, .12), (.06, .06), (0, .06)], w=w, plane='v', **k)
        for q in (-1, 1):
            g.box(w, m + q * .84 - .20, m + q * .84 + .20, 9.94, 10.14, 0, .24, c=.02, **k)
            konsole(g, w, m + q * 1.18, 10.35, 11.62, .24, .34, **k)
            g.box(w, m + q * 1.18 - .10, m + q * 1.18 + .10, 7.75, 10.35, 0, .08, c=.02, **k)
        g.box(w, m - 1.40, m + 1.40, 11.60, 11.78, 0, .34, c=.03, **k)
        haube(g, w, m, 11.78, 3.05, 'seg', .62, .20, .42, age=.50, ash=0)
        g.scheibe(w, m, 12.45, [(.32, .20), (.32, .36), (.2, .44), (0, .48)], 10, age=.7, ash=0)
        schlussstein(g, w, m, 10.70, 11.30, .40, .28, .24, .4)
        g.lathe('Stone', (m, .10), [(.06, 6.55), (.16, 6.62), (.20, 6.80), (.42, 7.10), (.52, 7.32), (.62, 7.40), (.62, 7.55), (0, 7.56)], 14, w=w, **k)
        x, z = w.xz(m, -.02)
        g.fig(('heil_c', 'heil_d', 'heil_h')[i], x, 7.55, z, w.yaw(m), 2.95)
        # Relieffeld: Putten und Genien vor vertieftem Grund
        a, b, y0, y1 = m - 2.05, m + 2.05, 12.95, 14.72
        g.sweep('Stone', [(a, y0), (a, y1), (b, y1), (b, y0)], [(.24, 0), (.24, .08), (.16, .12), (.08, .08), (.03, -.02), (0, -.16)], w=w, plane='v', closed=True, age=.38, ash=0)
        g.rect(w, a, b, y0, y1, -.16, 'Stone', age=.88, ash=0)
        fig = (('zwickel_l', -1.55, 1.5), ('putto_a', -.98, 1.1), ('juengling', -.42, 1.45), ('putto_b', .15, 1.15), ('atlant_r', .72, 1.5), ('putto_a', 1.22, 1.05), ('zwickel_r', 1.62, 1.5))
        for j, (nm, x, h) in enumerate(fig[i:] + fig[:i]):
            x0, z0 = w.xz(m + fig[j][1], -.13)
            g.fig(nm, x0, y0 + .05, z0, w.yaw(m) + (.25 if j % 2 else -.25), h)
    FE = [Op(m, 4.10, 12.95, 14.72) for m in AX]
    g.panel(w, 0, L, YB, 12.6, nis, age=HELL, ash=.5)
    g.panel(w, 0, L, 12.6, YG, FE, age=HELL, ash=.4)
    for i, s in enumerate(PI):
        b = 1.62 if i in (1, 2) else 1.42
        g.sweep('Stone', kropf(w, [(s, b + .30, .42)], s - b / 2 - .16, s + b / 2 + .16), [(.10, YB), (.10, YB + .3), (0, YB + .42), (0, YS - .60), (.06, YS - .52), (.14, YS - .34), (.14, YS - .1), (-.3, YS)], age=.80, ash=0)
        g.pilaster(w, s, b, .30, YS, YG, hb=.55, hc=1.18, age=.58, ash=.9)
    for a, b in zip((0,) + tuple(s + .9 for s in PI), tuple(s - .9 for s in PI) + (L,)):
        if b > a + .1:
            g.sweep('Stone', w.teil(a, b), [(.10, YB), (.10, YB + .55), (.04, YB + .68), (0, YB + .72)], age=.55, ash=0)
    # Brüstung: Postamente über den Pilastern, dazwischen Docken
    b0 = YK + .02
    d = .05
    g.sweep('Stone', w.teil(0, L), [(d + .24, b0), (d + .24, b0 + .32), (d + .20, b0 + .36), (d - .3, b0 + .37)], age=.45, ash=0)
    KS = [(0, PI[0] + .85)] + [(s - .95, s + .95) for s in PI[1:3]] + [(PI[3] - .85, L)]
    for a, b in KS:
        schacht(g, w, a, b, b0 + .36, b0 + 1.86, d - .26, d + .20, age=.40, ash=0)
        g.sweep('Stone', w.teil(a, b), [(d + .20, b0 + 1.66), (d + .30, b0 + 1.72), (d + .32, b0 + 1.90), (d - .36, b0 + 1.94), (d - .36, b0 + 1.70), (d - .26, b0 + 1.66)], caps=True, age=.55, ash=0)
    for (_, a), (b, _) in zip(KS, KS[1:]):
        g.balustrade(w, a, b, b0 + .36, 1.42, .34, d, .40, r=.13, age=.45)
    # Fallrohre in den Ecken
    for s in (.28, L - .28):
        rohr(g, w, s, 5.6, YG - .2, .16, .07)
        rohr(g, w, s, PLATZ, 5.2, e + .16, .07)
    return w


# ---------------------------------------------------------------- Kopfbau an der Terrasse
def portikus(g):
    """Vorhalle mit vier Säulenpaaren, Giebelrelief und Pallas Athene"""
    w = Wand([P(S3, 0), P(S3, DT)])
    L, c = w.L, w.L / 2
    YP, YQ, YR = 7.44, YG, YK                          # Säulenfuß, Gebälk läuft in Höhe des Hauptgesimses durch
    D = 3.55
    PA = (c - 10.3, c - 3.8, c + 3.8, c + 10.3)
    k = dict(age=.42, ash=0)
    # Rückwand: Wandpfeiler, Seitennischen, Portal
    g.raum = 5
    np_ = [Op(c + q * 6.75, 1.5, 7.75, 10.30, 'arch') for q in (-1, 1)]
    med = [Op(c + q * 6.75, 2.6, 12.95, 14.75) for q in (-1, 1)]
    pt = Op(c, 2.94, 5.14, 11.33)
    g.panel(w, 0, L, TER - 1.0, 11.6, np_[:1] + [pt] + np_[1:], age=.40, ash=.8)
    g.panel(w, 0, L, 11.6, YG, med, age=.40, ash=.8)
    for s in (0.75, L - .75):
        g.box(w, s - .75, s + .75, TER - 1.0, YG, 0, .06, 'Bossen', faces='lr', age=.8, ash=1.0)
    for o, m, nm in zip(np_, med, ('heil_f', 'heil_h')):
        x0 = o.c
        g.nische(w, o, .70, age=.3, ash=0)
        g.sweep('Stone', [(o.a, 7.30)] + o.contour()[1:-1] + [(o.b, 7.30)], [(.50, 0), (.50, .10), (.42, .16), (.24, .16), (.20, .10), (.06, .10), (0, .05)], w=w, plane='v', age=.3, ash=0)
        schlussstein(g, w, x0, 10.95, 11.70, .46, .32, .26, .4)
        for q in (-1, 1):
            g.box(w, x0 + q * 1.0 - .30, x0 + q * 1.0 + .30, 10.13, 10.33, 0, .24, c=.02, **k)
        g.lathe('Stone', (x0, .12), [(.05, 6.65), (.14, 6.75), (.18, 6.9), (.48, 7.25), (.60, 7.50), (.72, 7.58), (.72, 7.75), (0, 7.76)], 14, w=w, **k)
        x, z = w.xz(x0, 0)
        g.fig(nm, x, 7.75, z, w.yaw(x0), 2.75)
        # Bildnismedaillon mit Genien in vertieftem Feld, Mäanderband darunter
        g.sweep('Stone', [(m.a, m.y0), (m.a, m.y1), (m.b, m.y1), (m.b, m.y0)], [(.22, 0), (.22, .08), (.12, .10), (0, -.12)], w=w, plane='v', closed=True, **k)
        g.rect(w, m.a, m.b, m.y0, m.y1, -.12, 'Stone', age=.55, ash=0)
        g.scheibe(w, x0 - .35, 13.85, [(.78, -.12), (.78, .02), (.67, .05), (.61, -.04), (0, -.04)], 20, **k)
        g.scheibe(w, x0 - .32, 13.92, [(.34, -.04), (.30, .10), (0, .15)], 10, sq=(.85, 1.1), **k)
        x, z = w.xz(x0 + .82, -.10)
        g.fig('zwickel_r', x, 13.0, z, w.yaw(x0), 1.6)
        g.box(w, x0 - 1.9, x0 + 1.9, 12.18, 12.56, 0, .05, faces='flrtb', **k)
        vor, g.grp = g.grp, 'nah'
        for i in range(15):
            s = x0 - 1.8 + i * .245
            g.box(w, s, s + .19, 12.44, 12.48, .05, .075, faces='ftb', **k)
            g.box(w, s, s + .035, 12.26, 12.46, .05, .075, faces='flr', **k)
            g.box(w, s, s + .12, 12.26, 12.30, .05, .075, faces='ftb', **k)
        g.grp = vor
    # Portal: Holztür mit Oberlicht, Ohrenrahmen, Relieftafel, Segmentgiebel
    g.fenster(w, pt, .55, frame=[(.36, 0), (.36, .12), (.28, .16), (.14, .12), (.05, .10), (0, .06)], cols=4, rows=1, bar=.05, rahmen=.1, glas='GlasHaus', holz='TuerHolz', sill=False, age=.35, ash=0)
    tuer(g, w, c, 2.84, 5.14, 9.90, -.48, 2, 6, 'TuerHolz')
    g.box(w, c - 1.47, c + 1.47, 9.86, 10.08, -.52, -.36, 'TuerHolz', **N0)
    g.box(w, c - 1.25, c + 1.25, 11.82, 13.16, 0, .20, c=.03, **k)
    g.box(w, c - .78, c + .78, 12.02, 12.96, .2, .26, c=.02, age=.3, ash=0)
    for q in (-1, 1):
        konsole(g, w, c + q * 1.62, 11.80, 13.14, .55, .55, **k)
    g.box(w, c - 2.05, c + 2.05, 13.14, 13.34, 0, .55, c=.03, **k)
    haube(g, w, c, 13.34, 4.4, 'seg', .85, .24, .55, age=.5, ash=0)
    x, z = w.xz(c, .42)
    g.fig('kartusche', x, 14.0, z, w.yaw(c), 1.25)
    # Säulenpaare auf hohen Postamenten, Wandpfeiler dahinter
    for m in PA:
        g.sweep('Stone', [w.xz(m - 1.52, D - 1.05), w.xz(m - 1.52, D + .82), w.xz(m + 1.52, D + .82), w.xz(m + 1.52, D - 1.05)],
                [(.16, TER - .6), (.16, TER + .42), (.05, TER + .55), (0, TER + .6), (0, YP - .42), (.06, YP - .34), (.14, YP - .22), (.14, YP - .06), (-.8, YP)], closed=True, age=.88, ash=0)
        for q in (-.78, .78):
            g.box(w, m + q - .63, m + q + .63, YP, YP + .18, D - .63, D + .63, age=.85, ash=0)
            g.column((m + q, D), .46, YP + .18, YQ, w=w, hb=.62, hc=1.12, segs=24, trommel=1.6, age=.66, ash=.9)
            g.pilaster(w, m + q, .86, .22, YP + .1, YQ, hb=.6, hc=1.12, age=.6, ash=.7)
    # Boden, Stufen, Brüstungen
    a, b = PA[0] - 1.6, PA[3] + 1.6
    yf = 5.14
    g.poly('Platten', [(*(lambda p: (p[0], yf, p[1]))(w.xz(s, d)),) for s, d in ((a, 0), (a, D + .3), (b, D + .3), (b, 0))], n=(0, 1, 0), age=.5, ash=0)
    for i in range(4):
        y1 = yf - .15 * i
        d1 = D + .3 + .34 * i
        g.box(w, PA[1] + 1.5, PA[2] - 1.5, TER - .7, y1, D - .2, d1 + .34, faces='flrt', age=.55, ash=0)
    for m0, m1 in ((PA[0], PA[1]), (PA[2], PA[3])):
        g.box(w, m0 + 1.5, m1 - 1.5, TER - .6, yf + .10, D - .3, D + .36, faces='flrt', age=.75, ash=0)
        g.balustrade(w, m0 + 1.65, m1 - 1.65, yf + .10, .92, .32, D, .36, r=.11, age=.40)
    # Decke und Gebälk
    ge = [w.xz(PA[0] - 1.42, 0), w.xz(PA[0] - 1.42, D + .58), w.xz(PA[3] + 1.42, D + .58), w.xz(PA[3] + 1.42, 0)]
    kq = (YR - YQ) / 1.9
    kranz(g, ge, YQ, alt=.50, k=kq)
    g.sweep('Stone', [w.xz(PA[3] + .3, D - .55), w.xz(PA[0] - .3, D - .55)], [(0, YQ), (.05, YQ), (.05, YQ + .4), (0, YQ + .45), (0, YQ + .8)], age=.6, ash=0)
    g.box(w, PA[0] - 1.40, PA[3] + 1.40, YQ, YQ + .02, D - .56, D + .56, faces='b', age=.7, ash=0)
    g.poly('Stone', [(x, YQ + .72, z) for x, z in (w.xz(PA[0] - 1.4, 0), w.xz(PA[0] - 1.4, D), w.xz(PA[3] + 1.4, D), w.xz(PA[3] + 1.4, 0))], n=(0, -1, 0), age=.7, ash=0)
    for m in PA:
        for q in (-.78, .78):
            g.box(w, m + q - .42, m + q + .42, YQ, YQ + .72, .1, D, faces='lrb', age=.65, ash=0)
    # Giebel
    gb, gh = (PA[3] - PA[0]) + 2 * 1.42 + .7, 4.25
    dg = D + .58
    giebelfeld(g, w, c, YR + .02, gb - .5, gh - .15, dg - .18, .62)
    r_ = [(c - gb / 2 - .45, YR), (c, YR + gh + .18), (c + gb / 2 + .45, YR)]
    g.sweep('Stone', r_, [(-.42, -.2), (-.42, dg + .16), (-.30, dg + .20), (-.26, dg + .56), (-.16, dg + .60), (0, dg + .72), (.02, dg + .70), (.02, -.2)], w=w, plane='v', caps=True, age=.50, ash=0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        for i in range(19):
            t = .06 + .90 * i / 19
            s, y = c + q * (gb / 2) * (1 - t), YR + gh * t - .32
            g.box(w, s - .11, s + .11, y - .16, y + .04, dg - .05, dg + .42, faces='flrb', age=.6, ash=0)
    g.grp = vor
    # Relief im Giebelfeld: thronende Mitte, zu den Ecken hin kleinere und liegende Figuren
    F_ = [('saxonia', 0, 3.15), ('heil_g', -1.55, 2.75), ('juengling', 1.5, 2.55), ('heil_c', -2.85, 2.45), ('atlant_r', 2.75, 2.35), ('sitz_l', -4.2, 2.15), ('sitz_r', 4.1, 2.15), ('zwickel_l', -5.45, 1.85), ('zwickel_r', 5.3, 1.85), ('heil_f', -2.2, 2.6), ('heil_a', 2.1, 2.55), ('atlant_l', -3.55, 2.15), ('juengling', 3.4, 2.05), ('sitz_r', -4.9, 1.75), ('sitz_l', 4.75, 1.75), ('sitz_l', -.75, 1.75), ('sitz_r', .8, 1.75),
          ('sitz_l', -6.4, 1.4), ('sitz_r', 6.3, 1.4), ('putto_a', -7.2, 1.15), ('putto_b', 7.1, 1.15), ('mars', -8.6, 1.15), ('demeter', 8.5, 1.15), ('putto_b', -3.5, 1.1), ('putto_a', 3.45, 1.05), ('putto_a', -.8, 1.1)]
    for nm, s, h in F_:
        x, z = w.xz(c + s, dg - .05)
        g.fig(nm, x, YR + .06, z, w.yaw(c), h)
    # Büste mit Strahlenkranz auf der Giebelspitze, Standbilder über den Ecken
    x, z = w.xz(c, dg - .1)
    g.box(w, c - .75, c + .75, YR + gh - .1, YR + gh + .48, dg - .7, dg + .5, c=.05, age=.8, ash=0)
    g.fig('bueste', x, YR + gh + .46, z, w.yaw(c), 1.85, 'Patina')
    for i in range(9):
        a_ = math.radians(10 + 20 * i)
        p = w.xz(c + .30 * math.cos(a_), dg - .1)
        q = w.xz(c + .72 * math.cos(a_), dg - .1)
        g.tube('Patina', [(p[0], YR + gh + 1.90 + .32 * math.sin(a_), p[1]), (q[0], YR + gh + 1.90 + .72 * math.sin(a_), q[1])], [.035, .008], 4, **N0)
    for q, fs in ((-1, ('heil_a', 'heil_h')), (1, ('heil_c', 'heil_d'))):
        s = c + q * 9.9
        g.box(w, s - 1.75, s + 1.75, YR - .1, YR + 2.80, -.26, 2.45, c=.04, age=.45, ash=0)
        g.sweep('Stone', kropf(w, [(s, 3.5, 2.45)], s - 1.76, s + 1.76), [(0, YR + 2.42), (.10, YR + 2.49), (.12, YR + 2.69), (-1.2, YR + 2.84)], age=.55, ash=0)
        for e, nm in zip((-.82, .82), fs):
            x, z = w.xz(s + e, 1.70)
            g.fig(nm, x, YR + 2.82, z, w.yaw(s), 3.0, 'Patina')
    # Dach der Vorhalle
    A, B, T = w.xz(c - gb / 2 - .4, 0), w.xz(c + gb / 2 + .4, 0), w.xz(c, 0)
    A2, B2, T2_ = w.xz(c - gb / 2 - .4, dg + .6), w.xz(c + gb / 2 + .4, dg + .6), w.xz(c, dg + .6)
    y0, y1 = YR + .08, YR + gh + .24
    g.dach('ZinkDach', [(A[0], y0, A[1]), (A2[0], y0, A2[1]), (T2_[0], y1, T2_[1]), (T[0], y1, T[1])])
    g.dach('ZinkDach', [(B2[0], y0, B2[1]), (B[0], y0, B[1]), (T[0], y1, T[1]), (T2_[0], y1, T2_[1])])
    aufsatz(g, w, c)
    g.kol([w.xz(a, 0), w.xz(a, D + .8), w.xz(b, D + .8), w.xz(b, 0)], YQ, YR + 3)
    for m in PA:
        g.kol([w.xz(m - 1.6, D - 1.1), w.xz(m - 1.6, D + .9), w.xz(m + 1.6, D + .9), w.xz(m + 1.6, D - 1.1)], TER - 1, YQ)
    g.col += quad(*[(*(lambda p: (p[0], y, p[1]))(w.xz(s, d)),) for s, d, y in ((a, 0, yf), (a, D + .4, yf), (b, D + .4, yf), (b, 0, yf))])
    g.col += quad(*[(*(lambda p: (p[0], y, p[1]))(w.xz(s, d)),) for s, d, y in ((PA[1], D + .3, yf), (PA[1], D + 1.75, TER - .12), (PA[2], D + 1.75, TER - .12), (PA[2], D + .3, yf))])


def aufsatz(g, w, c, va=-1.0):
    """Volutenaufsatz über der Attika: Sockel, geschweifter Hals, Segmentgiebel mit Einrollungen, darauf Athena zwischen Phantasos und Eros"""
    k = dict(age=.55, ash=0)
    VB, VH, HK = 25.5, 27.0, 3.15                       # Oberkante Sockel, Hals, halbe Halsbreite
    g.sweep('Stone', [w.xz(c - 4.37, va - 1.0), w.xz(c - 4.37, va + 1.0), w.xz(c + 4.37, va + 1.0), w.xz(c + 4.37, va - 1.0)], [(0, YA - .2), (0, VB - .12), (-.10, VB), (-.6, VB + .02)], closed=True, **k)
    u = [(-4.1, VB), (-3.65, VB + .16), (-3.32, VB + .55), (-HK, VH), (HK, VH), (3.32, VB + .55), (3.65, VB + .16), (4.1, VB)]
    for q in (va + .8, va - .8):
        V, N = w.map(np.array([c + p[0] for p in u]), np.array([p[1] for p in u]), np.full(8, q), np.repeat([[0, 0, 1.0 if q > va else -1.0]], 8, 0))
        g.add('Stone', V, N, np.array(u), [(0, 1, 6), (0, 6, 7), (1, 2, 5), (1, 5, 6), (2, 3, 4), (2, 4, 5)], **k)
    for p, q in list(zip(u, u[1:]))[:3] + list(zip(u, u[1:]))[4:]:
        X = [w.xz(c + p[0], va + .8), w.xz(c + p[0], va - .8), w.xz(c + q[0], va - .8), w.xz(c + q[0], va + .8)]
        g.dach('Stone', [(X[0][0], p[1], X[0][1]), (X[1][0], p[1], X[1][1]), (X[2][0], q[1], X[2][1]), (X[3][0], q[1], X[3][1])], **k)
    HW, Y0, ST = 3.72, 26.75, 2.68
    R = (HW ** 2 + ST ** 2) / (2 * ST)
    hy = lambda x: Y0 + ST - R + math.sqrt(R * R - x * x)
    bo = [(c + x, hy(x)) for x in np.linspace(-HW, HW, 21)]
    V = [(c - HW + .35, VH)] + [(x, max(VH, y - .25)) for x, y in bo[1:-1]] + [(c + HW - .35, VH)]
    for q, sg in ((va + .72, 1.0), (va - .72, -1.0)):
        X, N = w.map(np.array([p[0] for p in V]), np.array([p[1] for p in V]), np.full(len(V), q), np.repeat([[0, 0, sg]], len(V), 0))
        g.add('Stone', X, N, np.array(V), [(0, i, i + 1) for i in range(1, len(V) - 1)], **k)
    g.sweep('Stone', bo, [(-.38, va + .7), (-.38, va + .95), (-.24, va + 1.0), (-.05, va + 1.14), (.02, va + 1.12), (.02, va - 1.12), (-.05, va - 1.14), (-.38, va - .95), (-.38, va - .7)], w=w, plane='v', age=.6, ash=0)
    g.box(w, c - HK - .22, c + HK + .22, VH - .04, VH + .22, va - .95, va + .95, c=.03, age=.6, ash=0)
    for q in (-1, 1):
        g.scheibe(w, c + q * (HW + .02), Y0 - .16, [(.40, va - 1.05), (.40, va + 1.05), (.29, va + 1.14), (.15, va + 1.06), (0, va + 1.16)], 14, age=.7, ash=0)
        # Voluten am Mittelblock, dahinter Gehänge
        g.scheibe(w, c + q * .80, 28.82, [(.34, va), (.34, va + 1.18), (.24, va + 1.26), (.12, va + 1.18), (0, va + 1.28)], 14, age=.75, ash=0)
        girlande(g, w, c + min(0, q * .95), c + max(0, q * .95), 28.35, .42, va + .92, .15, .75)
        ranke(g, w, c + (.95 if q > 0 else -2.1), c + (2.1 if q > 0 else -.95), 27.35, 27.95, va + .74, .75)
    g.box(w, c - .62, c + .62, 28.2, 29.62, va - .95, va + 1.10, c=.05, age=.6, ash=0)
    g.box(w, c - 1.0, c + 1.0, 29.55, 29.80, va - 1.05, va + 1.16, c=.04, age=.7, ash=0)
    x, z = w.xz(c, va)
    g.fig('athena', x, 29.76, z, w.yaw(c), 3.95, 'Patina')
    # die Begleiter sitzen auf den Bogenschenkeln, der Sitzblock steckt in der Schräge
    for q, nm in ((-1, 'phantasos'), (1, 'eros')):
        x, z = w.xz(c + q * 2.45, va + .30)
        g.fig(nm, x, hy(2.45) - .62, z, w.yaw(c) - q * .75, 2.85, 'Patina')

VN = .26                                               # Vorsprung der Attikapfeiler an der Seite ohne Säulen


def kopfbau(g):
    ws = Wand([P(S2, 0), P(S3, 0)])
    wn = Wand([P(S3, DT), P(S2, DT)])
    m = HB
    front(g, ws, m, ('VOLLENDET', 'MDCCCLXXXXIII'))
    portikus(g)
    # Nordwestseite: Bossen mit Entlastungsbogen, Attika wie an den Fronten
    bossen(g, wn, 0, wn.L, YB - .06, YG, [], 0, .90)
    erdgeschoss(g, wn, -RV, wn.L + RV, [], RV, TER, .85)
    keilsteine(g, wn, Op(m, 7.4, 6, 11.6, 'arch'), 1.1, .10, 17, .10, 'Stone', 0.0, age=.92)
    attikaband(g, wn, m, ('BEGONNEN', 'MDCCCLXXXVII'))
    # kurze Rückwand über der Halle
    wr = Wand([P(S2, DT), P(S2, 0)])
    g.panel(wr, 0, wr.L, YG, YK + .1, [], d=-.28, age=.40, ash=.5)
    g.panel(wr, .28, wr.L - .28, YK + .1, 22.95, [], d=-.28, age=.40, ash=.5)          # oben nur bis an die eingerückte Attika der Fronten
    g.panel(Wand([wr.xz(wr.L), wr.xz(0)]), 0, wr.L, YA, 22.95, [], d=.36, age=.40, ash=.5)        # Rückseite über dem Dach des Kopfbaus
    for m_ in (4.6, wr.L - 4.6):
        for q in (-.7, .7):
            konsole_attika(g, wr, m_ + q, -.28)
            palmette(g, wr, m_ + q, -.1, YA)
    wo = Wand([P(S3, 0), P(S3, DT)])
    g.panel(wo, .28, wo.L - .28, YK, 22.95, [], d=-.28, age=.40, ash=.5)
    g.sweep('Stone', wo.teil(.28, wo.L - .28), [(.06, YK + .04), (.06, YK + .6), (-.06, YK + .7), (-.08, YK + 1.1), (-.28, YK + 1.3)], age=.45, ash=0)
    for m_ in (2.6, wo.L - 2.6):
        for q in (-.7, .7):
            konsole_attika(g, wo, m_ + q, -.28)
            palmette(g, wo, m_ + q, -.1, YA)
    F = .28
    # Umriss im Umlaufsinn der Wände: Südost, Nordost, Nordwest, Südwest
    att = kropf(ws, [(s, 2.62, .72 + F) for s in (m - 4.83, m + 4.83)], F, ws.L - F, -F) + kropf(wn, [(s, 2.62, VN + F) for s in (m - 4.83, m + 4.83)], F, wn.L - F, -F)
    attikagesims(g, att)
    # Dach: flaches Walmdach mit Oberlichtern
    R = [P(S2 + 1, -1), P(S3 - 1, -1), P(S3 - 1, DT + 1), P(S2 + 1, DT + 1)]
    deck(g, 'ZinkDach', att, YA - .01, age=.4, ash=0)
    walm(g, R, YA, 26.0, 7.2, glas=((.36, .62), (.66, .92)))
    g.kol([P(S2, 0), P(S3, 0), P(S3, DT), P(S2, DT)], PLATZ - 1, YA)


def attikaband(g, w, m, zeilen):
    """Attika einer Seite mit Inschrift und Konsolpaaren, ohne die Säulenordnung darunter. Die Pfeiler treten nur so weit vor, wie das
    Hauptgesims auslädt: Mit dem Vorsprung der Säulenfronten ständen sie hier über dessen Kante frei in der Luft"""
    F, yw = .28, YK + .04
    MS = (m - 4.83, m + 4.83)
    g.sweep('Stone', kropf(w, [(s, 2.62, VN + F) for s in MS], F, w.L - F, -F), [(.34, yw), (.34, yw + .55), (.22, yw + .66), (.20, yw + 1.10), (.08, yw + 1.22), (0, yw + 1.30), (0, 22.95)], age=.48, ash=.5)
    c = [(m - 3.02, 20.42), (m - 3.02, 21.92), (m + 3.02, 21.92), (m + 3.02, 20.42)]
    g.sweep('Stone', c, [(.22, -F), (.22, -F + .10), (.12, -F + .14), (.06, -F + .10), (0, -F + .04)], w=w, plane='v', closed=True, age=.7, ash=0)
    g.rect(w, m - 3.02, m + 3.02, 20.42, 21.92, -F + .035, 'Stone', age=.12, ash=0)
    for i, z in enumerate(zeilen):
        inschrift(g, w, m, 21.24 - .60 * i, z, -F + .06)
    for s in MS:
        for q in (-.70, .70):
            konsole_attika(g, w, s + q, VN - .28)
            palmette(g, w, s + q, VN - .42, YA)


def walm(g, R, y0, y1, ein, glas=()):
    """flaches Walmdach über einem Rechteck (Ecken im Umlaufsinn), First entlang der langen Seite; glas = Anteile mit Oberlicht"""
    R = [np.array(p) for p in R]
    a, b = np.linalg.norm(R[1] - R[0]), np.linalg.norm(R[2] - R[1])
    if a > b:
        R = R[1:] + R[:1]
        a, b = b, a
    f0 = (R[0] + R[1]) / 2 + (R[2] - R[1]) / b * ein
    f1 = (R[2] + R[3]) / 2 - (R[2] - R[1]) / b * ein
    h = lambda p, y: (p[0], y, p[1])
    g.dach('ZinkDach', [h(R[0], y0), h(R[1], y0), h(f0, y1)])
    g.dach('ZinkDach', [h(R[1], y0), h(R[2], y0), h(f1, y1), h(f0, y1)])
    g.dach('ZinkDach', [h(R[2], y0), h(R[3], y0), h(f1, y1)])
    g.dach('ZinkDach', [h(R[3], y0), h(R[0], y0), h(f0, y1), h(f1, y1)])
    g.tube('ZinkDach', [h(f0, y1 + .04), h(f1, y1 + .04)], .10, 6, age=.3, ash=0)
    for (p, q) in ((R[0], f0), (R[1], f0), (R[2], f1), (R[3], f1)):
        g.tube('ZinkDach', [h(p, y0 + .03), h(q, y1 + .03)], .07, 5, age=.3, ash=0)
    # Oberlichter: Glasfelder auf beiden Längsseiten, u entlang des Firsts
    for (A, B, C_, D) in ((R[1], R[2], f1, f0), (R[3], R[0], f0, f1)):
        for u0, u1 in glas:
            X = []
            for u, v in ((u0, .25), (u1, .25), (u1, .85), (u0, .85)):
                p = (A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C_ * u) * v
                X.append((p[0], y0 + (y1 - y0) * v + .10, p[1]))
            g.dach('GlasDach', X)
            n = 7
            for i in range(n + 1):
                p, q = [np.array(X[j]) * (1 - i / n) + np.array(X[k]) * i / n for j, k in ((0, 1), (3, 2))]
                g.tube('ZinkDach', [p, q], .035, 4, age=.3, ash=0)
            g.tube('ZinkDach', X + X[:1], .06, 4, age=.4, ash=0)


# ---------------------------------------------------------------- Kuppelbau: zwei Arme, Trommel, Bogenfassade
def nebenwand(g, w, alt=.84):
    """fensterlose Bossenwand neben der Bogenfassade"""
    bossen(g, w, 0, w.L, YB - .06, YG, [], 0, alt)
    g.box(w, 0, w.L, 11.15, 11.72, 0, .07, faces='flrtb', age=.95, ash=0)
    g.sweep('Stone', w.teil(0, w.L), [(.20, YB), (.20, YB + .3), (.06, YB + .42), (.04, YS - .55), (.14, YS - .35), (.14, YS - .1), (0, YS)], age=.9, ash=0)


def westseite(g):
    """Westwand des Südarms: Bossen, dazwischen ein heller Blendbau mit drei Fensternischen und Hermenpilastern"""
    w = Wand([Q(S0, -21.4), Q(S0, 0)])
    L = w.L
    c = L - 10.3
    a, b = c - 4.75, c + 4.75
    bossen(g, w, 0, a, YB - .06, YG, [], 0, .92)
    bossen(g, w, b, L, YB - .06, YG, [], 0, .90)
    for p, q in ((0, a), (b, L)):
        g.box(w, p, q, 11.15, 11.72, 0, .07, faces='flrtb', age=.95, ash=0)
        g.sweep('Stone', w.teil(p, q), [(.20, YB), (.20, YB + .3), (.06, YB + .42), (.04, YS - .55), (.14, YS - .35), (.14, YS - .1), (0, YS)], caps=True, age=.92, ash=0)
    k = dict(age=.40, ash=0)
    bl = [Op(c + i * 2.6, 1.72, 6.60, 11.35) for i in (-1, 0, 1)]
    g.panel(w, a, b, YB, YG, bl, age=.38, ash=.4)
    for o in bl:
        g.rect(w, o.a, o.b, o.y0, o.y1, -.28, 'Stone', age=.45, ash=.4)
        wangen(g, w, o.a, o.b, o.y0 - .01, o.y0, -.28, 0, faces='t', **k)
        wangen(g, w, o.a, o.b, o.y1, o.y1 + .01, -.28, 0, faces='b', **k)
        for x, q in ((o.a, 1), (o.b, -1)):
            p0, p1 = w.xz(x, -.28), w.xz(x, 0)
            v = Wand([p1, p0] if q > 0 else [p0, p1])
            g.panel(v, 0, v.L, o.y0, o.y1, [], **k)
    g.sweep('Stone', w.teil(c - 4.3, c + 4.3), [(0, 6.25), (.18, 6.30), (.24, 6.42), (.24, 6.56), (0, 6.60)], caps=True, age=.7, ash=0)
    for i in range(4):
        x = c - 3.9 + 2.6 * i
        g.box(w, x - .24, x + .24, 5.6, 6.3, 0, .20, faces='flr', c=.03, **k)
        g.sweep('Stone', [(x - .20, 0), (x + .20, 0)], [(.02, 6.6), (.26, 6.62), (.26, 6.86), (.16, 6.92), (.20, 8.5), (.30, 10.15), (.34, 10.3), (0, 10.36)], w=w, caps=True, **k)
        konsole(g, w, x, 10.36, 11.55, .44, .46, **k)
        X = w.xz(x, .30)
        g.fig('maske', X[0], 10.45, X[1], w.yaw(x), .52)
    L_ = kropf(w, [(c - 3.9, .7, .34), (c, 3.5, .30), (c + 3.9, .7, .34)], c - 4.4, c + 4.4)
    g.sweep('Stone', L_, [(-.28, 11.55), (.02, 11.55), (.10, 11.57), (.10, 11.80), (.05, 11.86), (.05, 12.10), (.30, 12.18), (.34, 12.36), (-.35, 12.42)], caps=True, age=.55, ash=0)
    haube(g, w, c, 12.38, 3.6, 'seg', .80, .22, .62, age=.6, ash=0)
    for s, nm, h in ((c, 'bueste', 1.15), (c - 3.9, 'putto_a', 1.0), (c + 3.9, 'putto_b', 1.0)):
        X = w.xz(s, .36)
        g.fig(nm, X[0], 13.0 if s == c else 12.40, X[1], w.yaw(s), h)
    g.sweep('Stone', [(c - 3.75, 13.45), (c - 3.75, 15.75), (c + 3.75, 15.75), (c + 3.75, 13.45)], [(.22, 0), (.22, .08), (.10, .12), (0, .02)], w=w, plane='v', closed=True, **k)
    g.rect(w, c - 3.75, c + 3.75, 13.45, 15.75, .02, 'Stone', age=.62, ash=.4)
    # Erdgeschoss mit kleinen Fenstern, die Schlusssteine tragen das Gesims
    ops = []
    g.raum = 0
    for i in range(4):
        s = 3.4 + i * (L - 6.8) / 3
        o = Op(s, 1.25, 2.0, 3.85)
        g.fenster(w, o, .5, d=RV, frame=None, cols=2, rows=2, bar=.05, rahmen=.08, glas='GlasHaus', holz='FensterRot', age=.85, ash=0)
        schlussstein(g, w, s, 3.80, YB - .45, .62, .46, .24, .9, d0=RV)
        ops.append(o)
    erdgeschoss(g, w, -1.0, L + RV, ops, RV, alt=.88)
    # Attika: vertiefte Felder, Rundscheibe, hinten das zweite Konsolpaar
    F, yw = .28, YK + .04
    g.sweep('Stone', w.teil(-.3, L - F), [(-F + .34, yw), (-F + .34, yw + .55), (-F + .22, yw + .66), (-F + .20, yw + 1.10), (-F + .08, yw + 1.22), (-F, yw + 1.30), (-F, 22.95)], age=.40, ash=.5)
    for p, q, al in ((L - 4.9, L - 1.8, .92), (L - 15.2, L - 5.2, .48), (L - 18.0, L - 15.5, .92)):
        r = [(p, 20.1), (p, 22.2), (q, 22.2), (q, 20.1)]
        g.sweep('Stone', r, [(.10, -F), (.10, -F + .07), (0, -F + .07), (0, -F + .01)], w=w, plane='v', closed=True, age=.45, ash=0)
        g.rect(w, p, q, 20.1, 22.2, -F + .012, 'Stone', age=al, ash=.6)
    g.scheibe(w, L - 10.3, 21.15, [(.92, -F), (.92, -F + .16), (.76, -F + .22), (.66, -F + .10), (0, -F + .08)], 26, age=.5, ash=0)
    for s in (L - 18.9, L - 20.6):
        konsole_attika(g, w, s, -F)
        palmette(g, w, s, -.10, YA)
    return w


def bogenfassade(g):
    """konvexe Front zwischen den Armen: großer Portalbogen, seitlich je ein Fenster mit Medaillon"""
    w = Wand(kreis(RS, A0, A1, 48), True, .5)
    L, c = w.L, w.L / 2
    o = aedikula_bogen(g, w, c, 0.0, tuer_=True)
    k = dict(age=.40, ash=0)
    fs = []
    g.raum = 5
    for q in (-1, 1):
        x = c + q * 6.05
        f = fen(g, w, x, 1.30, 7.05, 10.75, 'rect', .42, frame=[(.24, 0), (.24, .10), (.16, .14), (.05, .10), (0, .05)], cols=2, rows=3, bank=True, alt=.40, holz='FensterRot')
        fs.append(f)
        g.box(w, x - 1.0, x + 1.0, 11.02, 11.35, 0, .16, c=.02, **k)
        haube(g, w, x, 11.35, 2.3, 'drei', .62, .16, .34, age=.5, ash=0)
        g.sweep('Stone', w.teil(x - 1.25, x + 1.25), [(0, 12.42), (.12, 12.46), (.14, 12.62), (0, 12.68)], caps=True, **k)
        g.sweep('Stone', [(x - .98, 13.05), (x - .98, 15.35), (x + .98, 15.35), (x + .98, 13.05)], [(.14, 0), (.14, .07), (.04, .09), (0, .01)], w=w, plane='v', closed=True, **k)
        medaillon_gross(g, w, x, 14.2, .78, .02, .55, schild=False)
        for e, b in ((4.35, 1.05), (7.75, .80)):
            s = c + q * e
            g.sweep('Stone', kropf(w, [(s, b + .24, .34)], s - b / 2 - .13, s + b / 2 + .13), [(.10, YB), (.10, YB + .3), (0, YB + .42), (0, YS - .6), (.06, YS - .52), (.14, YS - .34), (.14, YS - .1), (-.3, YS)], age=.7, ash=0)
            g.pilaster(w, s, b, .24, YS, YG, hb=.5, hc=1.12, age=.58, ash=.9)
    fs.sort(key=lambda f: f.a)
    g.panel(w, 0, L, YB, YG, [fs[0], o, fs[1]], age=.30, ash=.5)
    # Brüstung
    b0, d = YK + .02, .05
    g.sweep('Stone', w.teil(0, L), [(d + .24, b0), (d + .24, b0 + .32), (d + .20, b0 + .36), (d - .3, b0 + .37)], age=.45, ash=0)
    for a, b in ((0, 3.9), (L - 3.9, L)):
        schacht(g, w, a, b, b0 + .36, b0 + 1.86, d - .26, d + .20, age=.40, ash=0)
        g.sweep('Stone', w.teil(a, b), [(d + .20, b0 + 1.66), (d + .30, b0 + 1.72), (d + .32, b0 + 1.90), (d - .36, b0 + 1.94), (d - .36, b0 + 1.70), (d - .26, b0 + 1.66)], caps=True, age=.55, ash=0)
    g.balustrade(w, 3.9, L - 3.9, b0 + .36, 1.42, .34, d, .42, r=.13, age=.45)
    g.poly('ZinkDach', [(x, YK + .25, z) for x, z in kreis(RS - .2, A0, A1, 24) + kreis(8.4, A1, A0, 24)], n=(0, 1, 0), age=.4, ash=0)
    # Erdgeschoss
    we = Wand(kreis(RS + RV, A0, A1, 48), True, .5)
    ce = we.L / 2
    g.raum = 0
    t = Op(ce, 1.75, .92, 4.05)
    g.fenster(we, t, .7, frame=None, cols=2, rows=3, bar=.06, rahmen=.10, glas='GlasHaus', holz='FensterRot', sill=False, age=.7, ash=0)
    g.box(we, t.a, t.b, .92, 1.75, -.66, -.58, 'FensterRot', **N0)
    erdgeschoss(g, we, 0, we.L, [t], 0.0)
    schlussstein(g, we, ce, 4.02, YB - .4, 1.0, .72, .30, .6)
    for q in (-1, 1):
        x = ce + q * 1.55
        g.box(we, x - .32, x + .32, .9, 4.0, 0, .34, faces='flr', c=.03, age=.6, ash=.5)
        X = we.xz(x, .34)
        g.fig('maske', X[0], 4.15, X[1], we.yaw(x), .80)
        konsole(g, we, x, 3.95, YB - .35, .62, .62, age=.7, ash=0)
    g.sweep('Stone', we.teil(0, we.L), SOCKELGESIMS[:-1] + [(-RV - .3, YB + .02)], age=.92, ash=0)
    return w, we


def freitreppe(g):
    """doppelläufige Treppe vor der Bogenfassade: Fächerstufen, zwei Außenläufe, Wendepodeste, zwei Innenläufe zum Portal"""
    a = math.radians(AM)
    n, t = np.array((math.cos(a), math.sin(a))), np.array((math.sin(a), -math.cos(a)))
    o = C + n * (RS + RV)
    H = lambda u, v: tuple(o + t * u + n * v)           # u nach rechts (von vorn), v nach vorn
    w = Wand([H(-7.2, 0), H(7.2, 0)])
    k = dict(age=.62, ash=0)
    Y0, Y1, Y2 = 1.02, 3.42, YB                         # unteres Podest, Wendepodest, Portal
    VI, VA = 2.05, 4.25                                 # Vorderkante Innenlauf, Außenlauf
    UL, UM, UE = 1.75, 5.15, 6.75                       # Laufbeginn, Wendepodest, Außenkante
    c = 7.2
    # Podest vor dem Portal
    g.box(w, c - UL, c + UL, Y2 - .55, Y2, -.3, VI + .12, faces='flrtb', c=.04, age=.6, ash=0)
    g.box(w, c - UL + .15, c + UL - .15, PLATZ - .3, Y0, 0, VA, faces='flrt', age=.9, ash=0)
    nI, nA = 12, 14
    for q in (-1, 1):
        # Innenlauf vom Wendepodest hinauf zum Portal
        for i in range(nI):
            y = Y1 + (Y2 - Y1) * (i + 1) / nI
            u0, u1 = UM - (UM - UL) * i / nI, UM - (UM - UL) * (i + 1) / nI
            p, r = sorted((c + q * u0, c + q * u1))
            g.box(w, p, r, y - (Y2 - Y1) / nI - .02, y, 0, VI, faces='flrt', age=.5, ash=0)
        # Außenlauf vom unteren Podest zum Wendepodest
        for i in range(nA):
            y = Y0 + (Y1 - Y0) * (i + 1) / nA
            u0, u1 = UL + (UM - UL) * i / nA, UL + (UM - UL) * (i + 1) / nA
            p, r = sorted((c + q * u0, c + q * u1))
            g.box(w, p, r, y - (Y1 - Y0) / nA - .02, y, VI + .1, VA, faces='flrt', age=.5, ash=0)
        p, r = sorted((c + q * UM, c + q * UE))
        g.box(w, p, r, Y1 - .3, Y1, 0, VA, faces='flrt', age=.5, ash=0)
        # Wangenmauern: vorn unter dem Außenlauf, dahinter unter dem Innenlauf
        def wange(v, uk, mat='Bossen', alt=.80):
            """uk: Oberkante über u"""
            us = [UL, UM, UE]
            P2 = [(c + q * u, uk(u)) for u in us]
            if q < 0:
                P2 = P2[::-1]
            F = [(P2[0][0], PLATZ - .4)] + P2 + [(P2[-1][0], PLATZ - .4)]
            V, N = w.map(np.array([f[0] for f in F]), np.array([f[1] for f in F]), np.full(len(F), v), np.repeat([[0, 0, 1.0]], len(F), 0))
            g.add(mat, V, N, np.array(F), [(0, 1, 2), (0, 2, 4), (4, 2, 3)], age=alt, ash=1.0)
        aussen = lambda u: float(np.interp(u, [UL, UM, UE], [Y0, Y1, Y1]))
        innen = lambda u: float(np.interp(u, [UL, UM, UE], [Y2, Y1, Y1]))
        wange(VA, aussen)
        wange(VI + .1, innen)
        # Seitenwand des Durchgangs unter dem Portalpodest: schließt den Hohlraum unter den Läufen
        v = Wand([H(q * UL, -.3), H(q * UL, VI + .1)] if q > 0 else [H(q * UL, VI + .1), H(q * UL, -.3)])
        if v.n[0] @ (np.array(H(0, 0)) - np.array(H(q * UL, 0))) < 0:
            v = Wand([tuple(v.p[1]), tuple(v.p[0])])
        g.panel(v, 0, v.L, PLATZ - .4, Y2 - .5, [], mat='Bossen', age=.85, ash=1.0)
        # freie Stirn am Außenrand
        v = Wand([H(q * UE, VA), H(q * UE, -.8)] if q > 0 else [H(q * UE, -.8), H(q * UE, VA)])
        g.panel(v, 0, v.L, PLATZ - .4, Y1, [], mat='Bossen', age=.85, ash=1.0)
        # Gurt und Geländer mit Docken, schräg mit dem Lauf
        for v_, uk, st in ((VA, aussen, 1), (VI + .1, innen, 0)):
            G = [(c + q * u, uk(u)) for u in (UL, UM)]
            lauf_gelaender(g, w, G if q > 0 else G[::-1], v_ - .16)
            g.sweep('Stone', (lambda M: M if q > 0 else M[::-1])([(c + q * u, uk(u) + .02) for u in (UL - .05, UM, UE)]), [(-.34, v_), (-.34, v_ + .05), (-.26, v_ + .12), (-.06, v_ + .14), (0, v_ + .10), (0, v_ - .3)], w=w, plane='v', age=.9, ash=0)
        p, r = sorted((c + q * (UM + .1), c + q * (UE - .2)))
        g.box(w, p, r, Y1, Y1 + 1.04, VA - .32, VA - .02, c=.03, age=.45, ash=0)
        g.sweep('Stone', w.teil(p - .05, r + .05), [(VA - .02, Y1 + .92), (VA + .06, Y1 + .96), (VA + .06, Y1 + 1.08), (VA - .36, Y1 + 1.10)], caps=True, age=.6, ash=0)
        for u, v_, y, h in ((UM + .05, VA - .17, Y1, 1.16), (UE - .2, VA - .17, Y1, 1.16), (UL, VI - .06, Y2, 1.16), (UM - .1, VI - .06, Y1 + .1, 1.16)):
            g.pfosten(w, c + q * u, .44, y, h, .44, v_, age=.5)
        # Antrittspfosten mit Fahnenmast
        g.box(w, c + q * (UL - .02) - .42, c + q * (UL - .02) + .42, PLATZ - .3, Y0 + .1, VA - .5, VA + .42, c=.05, age=.92, ash=0)
        g.box(w, c + q * (UL - .02) - .36, c + q * (UL - .02) + .36, Y0 + .1, Y0 + 1.15, VA - .42, VA + .32, c=.05, age=.45, ash=0)
        g.box(w, c + q * (UL - .02) - .44, c + q * (UL - .02) + .44, Y0 + 1.12, Y0 + 1.30, VA - .5, VA + .40, c=.05, age=.6, ash=0)
        X = H(q * (UL - .02), VA - .05)
        g.lathe('Eisen', X, [(.13, Y0 + 1.3), (.13, Y0 + 1.5), (.07, Y0 + 1.6), (.06, 9.5), (.05, 13.6), (.09, 13.65), (.09, 13.78), (0, 13.85)], 8, **N0)
        g.col += quad((*(lambda p: (p[0], Y0, p[1]))(H(q * UL, VI)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UM, VI)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UM, VA)),), (*(lambda p: (p[0], Y0, p[1]))(H(q * UL, VA)),))
        g.col += quad((*(lambda p: (p[0], Y2, p[1]))(H(q * UL, 0)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UM, 0)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UM, VI)),), (*(lambda p: (p[0], Y2, p[1]))(H(q * UL, VI)),))
        g.col += quad((*(lambda p: (p[0], Y1, p[1]))(H(q * UM, 0)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UE, 0)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UE, VA)),), (*(lambda p: (p[0], Y1, p[1]))(H(q * UM, VA)),))
        a_, b_ = H(q * UL, VA), H(q * UE, VA)
        g.col += quad((a_[0], PLATZ - 1, a_[1]), (b_[0], PLATZ - 1, b_[1]), (b_[0], Y1 + 1, b_[1]), (a_[0], Y0 + 1, a_[1]))
        a_, b_ = H(q * UL, VI), H(q * UM, VI)
        g.col += quad((a_[0], Y0, a_[1]), (b_[0], Y1, b_[1]), (b_[0], Y1 + 1, b_[1]), (a_[0], Y2 + 1, a_[1]))
    # Brüstung am Portalpodest
    g.balustrade(w, c - UL + .22, c + UL - .22, Y2, 1.12, .30, VI - .06, .34, r=.10, age=.42)
    # Fächerstufen
    m = 9
    for i in range(m):
        y = PLATZ + (Y0 - PLATZ) * (m - i) / m
        r = .25 + .33 * i
        u = UL - .45
        E = [H(-u - (r * .5 if i > 2 else 0), VA)] + [H(-u * math.cos(p) - r * .55 * math.cos(p), VA + .42 + r * math.sin(p) * 1.15) for p in np.linspace(0, math.pi, 17)] + [H(u + (r * .5 if i > 2 else 0), VA)]
        g.sweep('Stone', E, [(0, y - (Y0 - PLATZ) / m - .05), (0, y - .02), (-.02, y), (-.36, y + .002)], age=.75, ash=0)
        g.poly('Stone', [(x, y, z) for x, z in E], n=(0, 1, 0), age=.7, ash=0)
    E0, E1 = H(-UL + .5, VA), H(UL - .5, VA)
    f0, f1 = H(-UL + .5, VA + 3.4), H(UL - .5, VA + 3.4)
    g.col += quad((E0[0], Y0, E0[1]), (E1[0], Y0, E1[1]), (f1[0], PLATZ, f1[1]), (f0[0], PLATZ, f0[1]))
    p = [H(-UL, 0), H(UL, 0), H(UL, VA), H(-UL, VA)]
    g.col += quad(*[(x, Y0, z) for x, z in p])
    p = [H(-UL, 0), H(UL, 0), H(UL, VI), H(-UL, VI)]
    g.col += quad(*[(x, Y2, z) for x, z in p])
    a_, b_ = H(-UL, VI), H(UL, VI)
    g.col += quad((a_[0], Y2, a_[1]), (b_[0], Y2, b_[1]), (b_[0], Y2 + 1, b_[1]), (a_[0], Y2 + 1, a_[1]))


def lauf_gelaender(g, w, G, d, h=1.04):
    """schräge Balustrade zwischen zwei Punkten (s, y) der Wandebene"""
    (s0, y0), (s1, y1) = G
    k = dict(age=.42, ash=0)
    for a, b, o in ((.0, .17, .03), (h - .18, h, .06)):
        g.sweep('Stone', [(s0, y0 + b), (s1, y1 + b)], [(-(b - a), d - .16 - o), (-(b - a), d + .16 + o), (0, d + .16 + o), (0, d - .16 - o), (-(b - a), d - .16 - o)], w=w, plane='v', **k)
    if lmlib.FLACH:
        return fuellband(g, w, s0, s1, (y0 + .14, y1 + .14), (y0 + h - .16, y1 + h - .16), d, **k)
    n = max(1, int(round((s1 - s0) / .34)))
    vor = g.grp
    for i in range(n):
        s = s0 + (s1 - s0) * (i + .5) / n
        y = y0 + (y1 - y0) * (i + .5) / n
        x, z = w.xz(s, d)
        g.baluster(x, z, y + .14, h - .30, .10, 7, **k)
    g.grp = vor


def trommel(g):
    """rückwärtige Ziegelrundung des Kuppelbaus mit Bogenfenstern unter dem Gesims"""
    w = Wand(kreis(RA, B0, B1, 64), True, .55)
    L = w.L
    ops = []
    g.raum = 5
    for i in range(6):
        s = L * (i + .5) / 6
        ops.append(fen(g, w, s, 2.6, 19.4, 20.9, 'arch', .5, frame=[(.36, 0), (.36, .08), (.10, .10), (0, .04)], cols=4, rows=2, bank=True, alt=.4, holz='Eisen', d=-.28))
    g.panel(w, 0, L, -1.0, YG, [], mat='Ziegel', age=.45, ash=1.0)
    g.panel(w, 0, L, YK, 22.95, ops, d=-.28, mat='Ziegel', age=.45, ash=1.0)
    g.sweep('Stone', w.teil(0, L), [(0, YB - .46), (.20, YB - .4), (.24, YB - .2), (.24, YB), (0, YB + .08)], age=.8, ash=0)
    return w


def kuppelbau(g):
    ws, wq = Wand([P(S0, 0), P(S1, 0)]), Wand([Q(S0, 0), Q(S1, 0)])
    front(g, ws, HB, ('DEN BILDENDEN KUENSTEN', 'ZU NUTZ UND FROMMEN'))
    front(g, wq, HB, ('UNTER DER REGIERUNG', 'KOENIG ALBERTS ERBAUT'))
    wo, wl = Wand([Q(S1, 0), Q(S1, -DE)]), Wand([P(S0, -DW), P(S0, 0)])
    nebenwand(g, wo)
    nebenwand(g, wl)
    for v in (wo, wl):
        erdgeschoss(g, v, -RV if v is wo else 0, v.L + (0 if v is wo else RV), [], RV)
    westseite(g)
    w, we = bogenfassade(g)
    freitreppe(g)
    tr = trommel(g)
    F = .28
    # Attika: Seitenwände der Arme bis an den Tambour
    r = 9.0
    e1, e2 = schnitt(Q(S1 - F), -N2, r), schnitt(P(S0 + F), -N1, r)
    vo, vl, vn = Wand([Q(S1, 0), Q(S1, -e1)]), Wand([P(S0, -e2), P(S0, 0)]), Wand([P(S1, 0), P(S1, -25.6)])
    prof = lambda a: [(-F + .34, YK + .04), (-F + .34, YK + .59), (-F + .22, YK + .70), (-F + .20, YK + 1.14), (-F + .08, YK + 1.26), (-F, YK + 1.34), (-F, 22.95)]
    for v, a, b in ((vo, F, vo.L), (vl, 0, vl.L - F), (vn, F, vn.L)):
        g.sweep('Stone', v.teil(a, b), prof(0), age=.36, ash=.5)
    for u, s, v, t in ((wq, wq.L - F, vo, F), (vl, vl.L - F, ws, F), (ws, ws.L - F, vn, F)):
        eckstueck(g, u, s, v, t, ATTIKAFUSS, -F, age=.4, ash=.5)
    for s in (4.0, 5.4):
        konsole_attika(g, vn, s, -F)
        palmette(g, vn, s, -.10, YA)
    MS = (HB - 4.83, HB + 4.83)
    kr = lambda w: kropf(w, [(s, 2.62, .72 + F) for s in MS], F, w.L - F, -F)
    aw = lambda p: math.degrees(math.atan2(p[1] - C[1], p[0] - C[0]))
    a0, a1 = aw(vo.xz(vo.L, -F)), aw(vl.xz(0, -F))
    att = [vl.xz(0, -F)] + kr(ws) + [P(S1 - F, -25.3)] + kreis(RA - F, B0, B1, 40)[1:-1] + [Q(S0 + F, -21.2)] + kr(wq) + [vo.xz(vo.L, -F)]
    attikagesims(g, att, zu=False)
    # über der Bogenfassade läuft der Tambour glatt bis auf die Terrasse hinter der Brüstung
    vt = Wand(kreis(r, a0 - 2, a1 + 2, 40), True, .55)
    g.panel(vt, 0, vt.L, YK, 23.7, [], age=.34, ash=1.0)
    g.sweep('Stone', vt.teil(0, vt.L), [(.16, YK), (.16, YK + 1.2), (0, YK + 1.35)], age=.5, ash=0)
    deck(g, 'ZinkDach', att + kreis(r - .3, a0, a1, 10)[1:-1], YA - .01, age=.4, ash=0)
    # Dächer: Ringdach mit Glas hinter der Trommel, Walme über den Armen
    h = lambda p, y: (p[0], y, p[1])
    n = 40
    for r0, y0, r1, y1, mat in ((RA - .9, YA, 13.6, 24.45, 'ZinkDach'), (13.6, 24.45, 10.6, 25.25, 'GlasDach'), (10.6, 25.25, 8.5, 25.75, 'ZinkDach')):
        # die Enden laufen unter die Firste der Armdächer
        e0, e1 = AW(P(MP, -12)), AW(Q(MP, -12))
        e0, e1 = B0 + (e0 - B0) % 360, B1 - (B1 - e1) % 360
        if mat == 'GlasDach':
            e0, e1 = B0 + 6, B1 - 6
        A, B = kreis(r0, e0, e1, n), kreis(r1, e0, e1, n)
        for i in range(n):
            g.dach(mat, [h(A[i], y0), h(A[i + 1], y0), h(B[i + 1], y1), h(B[i], y1)])
            if mat == 'GlasDach':
                g.tube('ZinkDach', [h(A[i], y0 + .04), h(B[i], y1 + .04)], .03, 4, age=.3, ash=0)
        if mat == 'GlasDach':
            for q, y in ((A, y0), (B, y1)):
                g.tube('ZinkDach', [h(p, y + .04) for p in q], .06, 4, age=.4, ash=0)
    for fn in (P, Q):
        R = [fn(S0 + 1, -1), fn(S1 - 1, -1), fn(S1 - 1, -17.5), fn(S0 + 1, -17.5)]
        A, B, D_, E = [np.array(p) for p in R]
        f0, f1 = np.array(fn(MP, -7.8)), np.array(fn(MP, -17.5))
        y0, y1 = YA, 25.75
        g.dach('ZinkDach', [h(A, y0), h(B, y0), h(f0, y1)])
        for a_, b_, sg in ((B, D_, 1), (E, A, -1)):
            f_ = (f0, f1) if sg > 0 else (f1, f0)
            g.dach('ZinkDach', [h(a_, y0), h(b_, y0), h(f_[1], y1), h(f_[0], y1)])
            X = []
            p0, p1 = (a_, b_) if sg > 0 else (b_, a_)
            for u, v in ((.44, .2), (.98, .2), (.98, .88), (.44, .88)):
                p = (p0 * (1 - u) + p1 * u) * (1 - v) + (f0 * (1 - u) + f1 * u) * v
                X.append(h(p, y0 + (y1 - y0) * v + .10))
            g.dach('GlasDach', X)
            for i in range(9):
                p, q = [np.array(X[j]) * (1 - i / 8) + np.array(X[k_]) * i / 8 for j, k_ in ((0, 1), (3, 2))]
                g.tube('ZinkDach', [p, q], .035, 4, age=.3, ash=0)
            g.tube('ZinkDach', X + X[:1], .06, 4, age=.4, ash=0)
        for p in (A, B):
            g.tube('ZinkDach', [h(p, y0 + .03), h(f0, y1 + .03)], .07, 5, age=.3, ash=0)
        g.tube('ZinkDach', [h(f0, y1 + .05), h(f1, y1 + .05)], .11, 6, age=.3, ash=0)
    g.kol([P(S0, 0), P(S1, 0), P(S1, -25.6)] + kreis(RA, B0, B1, 12)[1:-1] + [Q(S0, -21.4), Q(S0, 0), Q(S1, 0), Q(S1, -DE)] + kreis(RS, A0, A1, 8)[1:-1] + [P(S0, -DW)], PLATZ - 1, YK)
    for m, f in ((ws, P), (wq, Q)):
        g.kol([m.xz(-RV, 0), m.xz(-RV, 1.6), m.xz(m.L + RV, 1.6), m.xz(m.L + RV, 0)], PLATZ - 1, YS)


def umlauf(g):
    """Hauptgesims rund um den ganzen Bau und Sockelgesims der Fronten"""
    ws, wh, wk = Wand([P(S0, 0), P(S1, 0)]), Wand([P(S1, -.35), P(S2, -.35)]), Wand([P(S2, 0), P(S3, 0)])
    wq = Wand([Q(S0, 0), Q(S1, 0)])
    MS = (HB - 4.83, HB + 4.83)
    kr = lambda w: kropf(w, [(s, 2.86, 1.50) for s in MS], 0, w.L)
    L = kr(ws) + [P(S1, -.35), P(S2, -.35)] + kr(wk) + [P(S3, DT), P(S2, DT), P(S2, -25.4)] + kreis(RA, B0, B1, 48) + [Q(S0, -21.4)] + kr(wq) + [Q(S1, -DE)] + kreis(RS, A0, A1, 28)[1:-1] + [P(S0, -DW)]
    kranz(g, L, YG, alt=.58, k=KK, closed=True)
    # Untersicht der Verkröpfungen: ohne sie sieht man von unten zwischen Kapitell und Wand in das hohle Gebälk
    for w in (ws, wk, wq):
        for s in MS:
            gebaelkkopf(g, w, [(s, 2.86, 1.5)], YG, KK)
    # Sockelgesims: Fronten mit Balkon liegen in front(), hier die übrigen Seiten
    v = RV
    for A in ([P(S3 + v, v), P(S3 + v, DT - v), P(S2 - v, DT - v), P(S2 - v, -25.4 - v), P(S1 - .3, -25.4 - v)],
              [Q(S0 - v, -21.4), Q(S0 - v, v)], [Q(S1 + v, v), Q(S1 + v, -DE - .2)], [P(S0 - v, -DW - .2), P(S0 - v, v)]):
        g.sweep('Stone', A, SOCKELGESIMS[:-1] + [(-v - .2, YB + .02)], caps=True, age=.93, ash=0)


def gesims_front(g, L):
    g.sweep('Stone', L, [(a, y) for a, y in SOCKELGESIMS[:-1]] + [(-.05, YB + .01)], caps=True, age=.93, ash=0)


def nordseite(g):
    """Rückseite der Halle zum Vorhof der Terrasse"""
    w = Wand([P(S2, -25.4), P(S1 - .62, -25.4)])                    # bis in die Ziegelrundung, sie beginnt einen halben Meter weiter westlich
    g.panel(Wand([P(S1 - .2, -25.4), P(S1 - .95, -25.4)]), 0, .75, YK, 22.95, [], mat='Ziegel', age=.45, ash=1.0)
    bossen(g, w, 0, w.L, YB, YG, [], 0, .88)
    erdgeschoss(g, w, 0, w.L, [], RV, TER, .85)
    for i in range(4):
        s = 1.2 + (w.L - 2.4) * i / 3
        g.pilaster(w, s, 1.4, .26, YS, YG, hb=.5, hc=1.12, age=.75, ash=.8)
    g.sweep('Stone', w.teil(0, w.L), [(.30, YK + .02), (.30, YK + .36), (.22, YK + .4), (.22, YK + 1.7), (.32, YK + 1.76), (.34, YK + 1.92), (-.3, YK + 1.96), (-.32, YK + 1.9), (-.32, YK + .7)], age=.5, ash=0)
    for p, q in ((P(S1, 0), P(S1, -.42)), (P(S2, -.42), P(S2, 0))):
        v = Wand([p, q])
        g.panel(v, 0, v.L, YB - .1, YG, [], mat='Bossen', age=.84, ash=1.0)
    # Rücksprung zwischen der Rückfront des Kopfbaus und der tiefer liegenden Hallenwand
    v = Wand([P(S2, DT), P(S2, -25.35)])
    g.panel(v, 0, v.L, TER - 1.0, YK + .1, [], mat='Bossen', age=.88, ash=1.0)
    for p, q in ((P(S1 + RV, RV), P(S1 + RV, .60)), (P(S2 - RV, .60), P(S2 - RV, RV))):
        v = Wand([p, q])
        g.panel(v, 0, v.L, PLATZ - .8, YB, [], mat='Bossen', age=.84, ash=1.0)
    # Hallendach: Glassattel hinter den Brüstungen
    y0, y1 = YK + 1.15, 21.9
    h = lambda p, y: (p[0], y, p[1])
    # Rinne zwischen Brüstung und Dachfuß
    g.poly('ZinkDach', [h(P(s, d), YK + .36) for s, d in ((S1 - .3, -.3), (S2 + .3, -.3), (S2 + .3, -.75), (S1 - .3, -.75))], n=(0, 1, 0), age=.5, ash=0)
    g.panel(Wand([P(S1 - .3, -.72), P(S2 + .3, -.72)]), 0, S2 - S1 + .6, YK + .3, y0 + .02, [], mat='ZinkDach', age=.5, ash=0)
    for d0, d1, u0, u1, mat in ((-.7, -6.0, 0, .42, 'ZinkDach'), (-6.0, -12.9, .42, 1, 'GlasDach'), (-25.1, -19.8, 0, .42, 'ZinkDach'), (-19.8, -12.9, .42, 1, 'GlasDach')):
        a, b = y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1
        X = [h(P(S1 - .3, d0), a), h(P(S2 + .3, d0), a), h(P(S2 + .3, d1), b), h(P(S1 - .3, d1), b)]
        g.dach(mat, X)
        if mat == 'GlasDach':
            for i in range(21):
                p, q = [np.array(X[j]) * (1 - i / 20) + np.array(X[k]) * i / 20 for j, k in ((0, 1), (3, 2))]
                g.tube('ZinkDach', [p + [0, .04, 0], q + [0, .04, 0]], .035, 4, age=.3, ash=0)
            g.tube('ZinkDach', [np.array(X[0]) + [0, .05, 0], np.array(X[1]) + [0, .05, 0]], .07, 4, age=.4, ash=0)
    g.tube('ZinkDach', [h(P(S1, -12.9), y1 + .05), h(P(S2, -12.9), y1 + .05)], .14, 6, age=.3, ash=0)
    g.kol([P(S1, -.35), P(S2, -.35), P(S2, -25.4), P(S1, -25.4)], PLATZ - 1, YK)
    v = [P(S1, .7), P(S2, .7), P(S2, -.4), P(S1, -.4)]
    g.kol(v, PLATZ - 1, YB)


# ---------------------------------------------------------------- Glaskuppel
def kuppel(g):
    """Tambour, gefaltete Glaskuppel mit 28 Falten, Laternenring, Kugel und Fama"""
    R = 8.45
    cx, cz = C
    w = Wand(kreis(R, 90, -270, 96), True, .55)
    K = dict(ash=0)
    g.lathe('Stone', C, [(R + .55, 23.6), (R + .55, 25.9), (R + .40, 26.05), (R + .15, 26.15), (R, 26.3)], 96, age=.35, **K)
    n, ops = 16, []
    for i in range(n):
        s = w.L * (i + .25) / n
        o = Op(s, 1.35, 28.45, 29.35)
        g.fenster(w, o, .35, frame=[(.14, 0), (.14, .07), (.04, .07), (0, .02)], glas='Kuebel', holz=None, age=.3, ash=0)
        for j in range(5):
            y = 28.50 + .165 * j
            g.box(w, o.a, o.b, y, y + .07, -.28, -.08, 'Eisen', faces='ftb', **N0)
        ops.append(o)
        a = w.L * (i + .5) / n - .02
        b = w.L * (i + 1) / n - .08
        g.sweep('Stone', [(a, 28.45), (a, 29.35), (b, 29.35), (b, 28.45)], [(.10, 0), (.10, .07), (0, .07), (0, .01)], w=w, plane='v', closed=True, age=.35, **K)
    g.panel(w, 0, w.L, 26.2, 28.0, [], age=.28, ash=1.0)
    g.panel(w, 0, w.L, 28.0, 30.2, ops, age=.30, ash=1.0)
    g.lathe('Stone', C, [(R, 27.75), (R + .12, 27.8), (R + .18, 27.98), (R + .18, 28.08), (R, 28.16)], 96, age=.45, **K)
    g.lathe('Stone', C, [(R + a, y) for a, y in profil_gebaelk(29.75, 31.05, .72)[:-1]], 96, age=.45, **K)
    g.lathe('ZinkDach', C, [(R + .74, 31.02), (R + .70, 31.14), (R + .42, 31.35), (R + .30, 31.45), (R + .30, 32.05), (R + .36, 32.1), (R + .36, 32.2), (R + .2, 32.3), (R + .12, 32.85), (R + .18, 32.9), (R + .10, 33.0), (R - .6, 33.05)], 96, age=.45, **K)
    N = 28
    pr = weich([(8.40, 33.0), (8.36, 34.1), (8.10, 35.7), (7.62, 37.4), (6.92, 39.05), (5.98, 40.6), (4.80, 41.95), (3.45, 43.0), (2.05, 43.62)], 2)
    if lmlib.GROB:
        pr = pr[::4 if lmlib.FLACH else 2] + ([] if (len(pr) - 1) % (4 if lmlib.FLACH else 2) == 0 else [pr[-1]])
    r, y = np.array([p[0] for p in pr]), np.array([p[1] for p in pr])
    tief = np.interp(np.linspace(0, 1, len(r)), [0, .06, .5, 1], [.30, .52, .52, .20])
    ln = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(y)))])
    tr, ty = np.gradient(r), np.gradient(y)
    q = np.hypot(tr, ty)
    nr, ny = ty / q, -tr / q
    F = lambda a, d: np.stack([cx + (r - nr * d) * math.cos(a), y - ny * d, cz + (r - nr * d) * math.sin(a)], 1)
    for i in range(N):
        a0, a1, a2 = [2 * math.pi * (i + f) / N for f in (0, .5, 1)]
        G, T, G2 = F(a0, 0), F(a1, tief), F(a2, 0)
        for A, B in ((G, T), (T, G2)):
            n_ = np.cross(np.gradient(A, axis=0), B - A)
            n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
            m = (A + B) / 2 - [cx, 0, cz]
            sg = np.sign((n_ * np.stack([m[:, 0], np.maximum(.1, m[:, 1] - 32), m[:, 2]], 1)).sum(1))[:, None]
            g.grid('GlasKuppel', np.stack([A, B]), np.stack([n_ * sg] * 2), np.stack([np.stack([np.zeros(len(r)), ln], 1), np.stack([np.ones(len(r)), ln], 1)]), **N0)
        g.tube('Zink', G + np.stack([nr * math.cos(a0), ny, nr * math.sin(a0)], 1) * .03, np.linspace(.095, .06, len(r)), 5, **N0)
        g.tube('Zink', T, .05, 4, **N0)
        # Traufzacke zwischen zwei Graten
        t0, t1, t2 = [(cx + 8.52 * math.cos(a), 33.04, cz + 8.52 * math.sin(a)) for a in (a0, a1, a2)]
        g.dach('ZinkDach', [t0, t1, tuple(T[1]), tuple(G[0])])
        g.dach('ZinkDach', [t1, t2, tuple(G2[0]), tuple(T[1])])
        vor, g.grp = g.grp, 'nah'
        for l in np.arange(.9, ln[-1] - .3, .98):
            z = lambda A: np.array([np.interp(l, ln, A[:, k]) for k in range(3)])
            o = np.array([math.cos(a1) * .02, .02, math.sin(a1) * .02])
            g.tube('Zink', [z(G) + o, z(T) + o], .03, 4, **N0)
            g.tube('Zink', [z(T) + o, z(G2) + o], .03, 4, **N0)
        g.grp = vor
    g.lathe('Zink', C, [(2.25, 43.35), (2.32, 43.6), (2.25, 43.8), (1.6, 43.98), (1.42, 44.1), (1.36, 44.45), (1.50, 44.6), (1.50, 44.75), (.95, 44.92), (.76, 45.1), (.74, 45.5), (.92, 45.62), (.92, 45.75), (.5, 45.88)], 32, **N0)
    g.lathe('Gold', C, [(.86 * math.cos(t), 46.6 + .86 * math.sin(t)) for t in np.linspace(-1.2, 1.5, 12)] + [(0, 47.46)], 24, **N0)
    # Fama blickt mit dem Kranz zur Elbe, die Posaune in der Rechten
    g.fig('fama', cx, 47.42, cz, math.atan2(-.55, -.83), 3.55, 'Gold')
    g.kol(kreis(R, 90, -270, 16)[:-1], 22, 36)


# Berichtigung der Höhen nach der amtlichen Befliegung: Die Hauptgeschosse stehen anderthalb Meter höher als aus den Fotos gerechnet, die
# Kuppel sitzt richtig, ihr Tambour steht also weniger weit aus dem Dach.
HOEHEN = [(4.75, 0), (24.0, 1.45), (25.8, 1.45), (33.0, 0), (43.0, -.30)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    kuppelbau(g)
    halle(g)
    nordseite(g)
    kopfbau(g)
    umlauf(g)
    kuppel(g)
    return g


@gehoben(HOEHEN)
def strahler():
    L = []
    for fn in (P, Q):
        for s in (1.5, 7.4, 13.3):
            x, z = fn(s, 7.0)
            L.append(((x, .3, z), 900.0))
    for s in (20, 27.6, 35, 42, 48, 54):
        x, z = P(s, 7.5)
        L.append(((x, .3, z), 850.0))
    for d in (-3, -13, -23):
        x, z = P(S3 + 9, d)
        L.append(((x, 5.2, z), 800.0))
    for i in range(12):
        a = math.tau * i / 12
        L.append(((C[0] + 13 * math.cos(a), 26.2, C[1] + 13 * math.sin(a)), 900.0))
        L.append(((C[0] + 9.6 * math.cos(a), 32.2, C[1] + 9.6 * math.sin(a)), 140.0))
    return L
