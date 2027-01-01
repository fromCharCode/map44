"""JOYNEXT Arena (Eissport- und Ballspielhalle Dresden): Hülle und große Eishalle zum Betreten.
Aufruf: python eishalle.py <ausgabeordner>

Eigenes Achsenkreuz: s nach Osten entlang der Südwand, t nach Süden, y = Spielhöhe. Im Spiel um 29,31 Grad gedreht bei (-535, -1321).
Umriss und Dachhöhen aus dem Oberflächenmodell (GeoSN), Fassade, Loggia, Ränge und Technik nach Fotos auf Wikimedia Commons. Nicht belegt und
deshalb schlicht angenommen: Lage der Aufgänge, Zahl der Reihen je Block, Vorraum im Erdgeschoss, Rundung der Ränge in den Ecken.
"""
import json
import sys

import numpy as np

from netz import Netz, eins, festkoerper, schreibe

B, U = 0.05, 2.95          # Hallenboden und Umgang (gleich hoch wie die Loggia)
TM = 26.0                  # Mitte der Eisfläche
SW, SO, TN, TS = -29.3, 29.3, -18.3, 70.3          # Wände der Arena
DACH = 16.1
S0, S1, T0, T1 = -37.0, 37.0, -77.6, 78.0
RH, RT = 0.3625, 0.85      # Unterrang: Stufenhöhe und Tiefe
YG, OH = 5.90, 0.42        # Quergang des Oberrangs, Stufenhöhe
D1, D8 = 1.7, 1.7 + 8 * RT
FELD = 6.93

BETON, WEISS, GRAU, STAHL = (0.60, 0.585, 0.55), (0.80, 0.80, 0.79), (0.52, 0.53, 0.54), (0.66, 0.67, 0.68)
BLAU, DUNKEL, ROT, GELB = (0.06, 0.24, 0.56), (0.16, 0.165, 0.18), (0.72, 0.10, 0.09), (0.93, 0.70, 0.10)

GLATT = (0.56, 0.55, 0.52)      # Stützen und Treppen: Beton ohne Schaltafelfugen (Schwelle in sport_innen.gdshader)
LAMPEN = np.array([(s, 13.0, TM + k * FELD) for s in (-16.0, -9.6, -3.2, 3.2, 9.6, 16.0) for k in range(-4, 5)])


def licht(P, N, zone):
    """Lampenlicht: 0 Halle mit 54 Strahlern, 1 Umgang unter dem Oberrang, 2 Vorraum"""
    if zone == 2:
        return 0.42 - 0.12 * (N[:, 1] < -0.5) - 0.06 * (P[:, 1] < 0.4)
    E = np.zeros(len(P))
    for q in LAMPEN:
        v = q - P
        r2 = (v * v).sum(1) + 0.5
        r = np.sqrt(r2)
        E += np.clip((v * N).sum(1) / r, 0, 1) * np.clip(v[:, 1] / r, 0, 1) ** 0.6 / r2
    E = E * 2.55 + 0.20 - 0.05 * N[:, 1] * (N[:, 1] < 0) + 0.10 * (N[:, 1] < -0.3) * np.clip(1.2 - P[:, 1] / 16, 0, 1)
    d = tiefe(P)
    unter = np.clip((d - 8.7) / 0.6, 0, 1) * (P[:, 1] < YG - 0.2)
    U_ = 0.30 + 0.30 * np.exp(-np.clip(d - 8.7, 0, 9) / 2.2) - 0.08 * (np.abs(N[:, 1]) < 0.5)
    if zone == 1:
        unter = np.maximum(unter, 1.0)
    return E * (1 - unter) + U_ * unter


def tiefe(P):
    """Abstand von der Bande nach außen"""
    x, z = np.abs(P[:, 0]) - 6.5, np.abs(P[:, 2] - TM) - 21.5
    return np.hypot(np.maximum(x, 0), np.maximum(z, 0)) + np.minimum(np.maximum(x, z), 0) - 8.5


# --- Ring um die Eisfläche: Stützstellen mit Grundpunkt auf der Bande und Normale nach außen -----------------------------------------
# Schlitze [Seite, von, bis] in Metern entlang der Geraden (Ost und West nach t - 26, Nord und Süd nach s)
GANG_L, GANG_K = [-20.9, -7.0, 7.0, 20.9], [-5.9, 5.9]
SCHLITZE = {"S": [("flur", 3.0, 5.2)], "N": [("eismaschine", -2.0, 2.0)], "W": [("mannschaft", -1.2, 1.2)], "O": []}
TREPPEN = {"O": [-14.0, 14.0], "W": [-14.0, 14.0], "S": [0.0], "N": [0.0]}
BREIT = 0.6


def stellen():
    aus = []
    def gerade(seite, von, bis):
        halb = 21.5 if seite in "OW" else 6.5
        w = {-halb, halb}
        for g in (GANG_L if seite in "OW" else GANG_K):
            w |= {max(g - BREIT, -halb), min(g + BREIT, halb)}
        for _, a, b in SCHLITZE[seite]:
            w |= {a, b}
        for g in TREPPEN[seite]:
            w |= {g - 0.75, g + 0.75}
        w = sorted(w)
        voll = [w[0]]
        for a, b in zip(w, w[1:]):
            n = max(1, int(np.ceil((b - a) / 2.6)))
            voll += [a + (b - a) * (i + 1) / n for i in range(n)]
        for v in (voll if von < bis else voll[::-1]):
            p, n = {"O": ((15.0, v), (1, 0)), "W": ((-15.0, v), (-1, 0)), "S": ((v, 30.0), (0, 1)), "N": ((v, -30.0), (0, -1))}[seite]
            aus.append((p, n, seite, v))
    def ecke(mx, mz, w0):
        for i in range(1, 10):
            a = np.radians(w0 + 9 * i)
            n = (np.cos(a), np.sin(a))
            aus.append(((mx + 8.5 * n[0], mz + 8.5 * n[1]), n, "", 0.0))
    gerade("O", -1, 1); ecke(6.5, 21.5, 0); gerade("S", 1, -1); ecke(-6.5, 21.5, 90)
    gerade("W", 1, -1); ecke(-6.5, -21.5, 180); gerade("N", -1, 1); ecke(6.5, -21.5, 270)
    return aus


ST = stellen()
BP = np.array([s[0] for s in ST]) + [0, TM]
NN = np.array([s[1] for s in ST], float)
M = len(ST)
J, K = np.arange(M), (np.arange(M) + 1) % M


def art_des_felds(j):
    """Was zwischen Stelle j und j + 1 liegt: Seite und Mitte"""
    a, b = ST[j], ST[(j + 1) % M]
    if a[2] and a[2] == b[2]:
        return a[2], (a[3] + b[3]) / 2
    return "", 0.0


FELDER = [art_des_felds(j) for j in range(M)]
GANG = np.array([bool(s) and any(abs(m - g) < BREIT + 0.01 for g in (GANG_L if s in "OW" else GANG_K)) for s, m in FELDER])
SCHLITZ = [next((n for n, a, b in SCHLITZE.get(s, []) if a < m < b), "") if s else "" for s, m in FELDER]
OFFEN = np.array([bool(x) for x in SCHLITZ])
TREPPE = np.array([bool(s) and any(abs(m - g) < 0.74 for g in TREPPEN[s]) for s, m in FELDER])


def pt(j, d, y):
    p = BP[j] + NN[j] * np.reshape(d, (-1, 1))
    return np.c_[p[:, 0], np.broadcast_to(y, len(p)), p[:, 1]]


def rand(j):
    """Abstand von der Bande bis zur Hallenwand entlang der Normalen"""
    p, n = BP[j], NN[j]
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(n[:, 0] > 1e-9, (SO - p[:, 0]) / n[:, 0], np.where(n[:, 0] < -1e-9, (SW - p[:, 0]) / n[:, 0], 1e9))
        b = np.where(n[:, 1] > 1e-9, (TS - p[:, 1]) / n[:, 1], np.where(n[:, 1] < -1e-9, (TN - p[:, 1]) / n[:, 1], 1e9))
    return np.minimum(a, b)


def boden(n, w, d0, y0, d1, y1, farbe, art, unten=False, **k):
    """Fläche zwischen zwei Abständen, Vorderseite oben (oder unten)"""
    j = J[w]
    if not len(j):
        return
    a, b = (np.full(len(j), d0) if np.ndim(d0) == 0 else d0[j]), (np.full(len(j), d0) if np.ndim(d0) == 0 else d0[K[j]])
    c, e = (np.full(len(j), d1) if np.ndim(d1) == 0 else d1[j]), (np.full(len(j), d1) if np.ndim(d1) == 0 else d1[K[j]])
    Q = np.stack([pt(j, a, y0), pt(K[j], b, y0), pt(K[j], e, y1), pt(j, c, y1)], 1)
    n.viele(Q[:, ::-1] if unten else Q, farbe, art, **k)


def steig(n, w, d, y0, y1, farbe, art, aussen=False, **k):
    """Senkrechte Fläche im Abstand d, Vorderseite zum Eis (oder nach außen)"""
    j = J[w]
    if not len(j):
        return
    Q = np.stack([pt(j, d, y0), pt(K[j], d, y0), pt(K[j], d, y1), pt(j, d, y1)], 1)
    n.viele(Q[:, ::-1] if aussen else Q, farbe, art, **k)


def wange(n, j, d0, d1, u0, u1, o0, o1, farbe=BETON, dick=0.16, vz=0):
    """Betonwange quer zum Rang an Stelle j: Unterkante u0..u1, Oberkante o0..o1. vz schiebt sie zu einer Seite"""
    q = np.array([-NN[j][1], NN[j][0]])
    def p(d, y, s):
        r = BP[j] + NN[j] * d + q * (s * dick + vz * dick / 2 - dick / 2)
        return (r[0], y, r[1])
    e = [[p(d0, u0, s), p(d1, u1, s), p(d1, o1, s), p(d0, o0, s)] for s in (0, 1)]
    f = [e[0], e[1][::-1], [e[0][3], e[0][2], e[1][2], e[1][3]], [e[0][0], e[0][3], e[1][3], e[1][0]], [e[1][1], e[1][2], e[0][2], e[0][1]]]
    f = [w if np.dot(np.cross(np.subtract(w[2], w[0]), np.subtract(w[3], w[1])), np.mean(w, 0) - np.mean(np.concatenate(e), 0)) > 0 else w[::-1] for w in f]
    n.viele(f, farbe, 3, koll=True, teil=2.5)


def gelaender(n, punkte, hoehe=1.0, farbe=STAHL, pfosten=1.4, holme=(1.0, 0.55), dick=0.022, zu=True, koll=True):
    """Rohrgeländer entlang eines Linienzugs"""
    p = np.asarray(punkte, float)
    for h in holme:
        n.rohr(p[:-1] + [0, h * hoehe, 0], p[1:] + [0, h * hoehe, 0], dick, farbe, 15, n=5)
    for a, b in zip(p, p[1:]):
        k = max(1, int(round(np.linalg.norm(b - a) / pfosten)))
        q = a + (b - a) * (np.arange(k + 1) / k)[:, None]
        n.rohr(q, q + [0, hoehe, 0], dick * 0.9, farbe, 15, n=5)
        if koll:
            n.fest.append(np.array([a, b, b + [0, hoehe, 0], a, b + [0, hoehe, 0], a + [0, hoehe, 0]]))


# --- Innenraum ---------------------------------------------------------------------------------------------------------------------
def innen():
    n, g, sitze = Netz(licht), Netz(), []
    g.mat = "Klar"
    alle = np.ones(M, bool)
    # Eis: ein Netz aus Quadraten in der Rundung wäre unnötig, der Ring schließt an ein Rechteck an. UV = Feldlage, Linien zeichnet der Shader
    ye = B + 0.03
    mitte = np.array([0.0, TM])
    Q, V = [], []
    for j in range(M):
        a, b = BP[j], BP[(j + 1) % M]
        for f0, f1 in ((0.0, 0.34), (0.34, 0.67), (0.67, 1.0)):
            w = [mitte + (a - mitte) * f0, mitte + (b - mitte) * f0, mitte + (b - mitte) * f1, mitte + (a - mitte) * f1]
            Q.append([(x, ye, z) for x, z in w])
            V.append([(x, z - TM) for x, z in w])
    n.viele(Q, (0.90, 0.93, 0.96), 1, uv=V, koll=True)
    # Boden rings um die Bande
    boden(n, alle, 0.0, B, D1, B, DUNKEL, 9, koll=True)
    # Bande: weiß, blauer Handlauf, gelbe Fußleiste. Offen an Mannschafts- und Maschinentor, damit man aufs Eis kommt
    tor = np.array([(s == "N" and abs(m) < 2.0) or (s == "W" and abs(abs(m) - 7.0) < BREIT) or (s == "S" and 3.0 < m < 5.2) for s, m in FELDER])
    zu = ~tor
    steig(n, zu, 0.0, ye, ye + 0.20, GELB, 0, teil=2.0)
    steig(n, zu, 0.0, ye + 0.20, 1.10, (0.88, 0.89, 0.90), 14, koll=True)
    steig(n, zu, 0.12, B, 1.10, (0.60, 0.62, 0.65), 0, aussen=True, koll=True)
    boden(n, zu, -0.01, 1.13, 0.14, 1.13, BLAU, 14)
    steig(n, zu, -0.01, 1.08, 1.13, BLAU, 14)
    steig(n, zu, 0.14, 1.08, 1.13, BLAU, 14, aussen=True)
    boden(n, tor, 0.0, ye - 0.005, 0.12, ye - 0.005, GELB, 0)
    for j in np.nonzero(tor != np.roll(tor, 1))[0]:
        n.balken(pt([j], 0.06, B)[0], pt([j], 0.06, 2.6)[0], 0.13, 0.13, STAHL, 15, enden=True)
    # Plexiglas mit Alupfosten, hinter den Toren höher
    kopf = np.array([(ST[j][0][1] > 23.5) or (ST[j][0][1] < -23.5) for j in range(M)]) & np.array([(ST[k][0][1] > 23.5) or (ST[k][0][1] < -23.5) for k in K])
    bank = np.array([(s == "W" and 1.0 < abs(m) < 12.5) for s, m in FELDER])          # vor den Spielerbänken steht kein Glas
    for w, h in ((zu & kopf, 3.45), (zu & ~kopf & ~bank, 2.95)):
        j = J[w]
        g.viele(np.stack([pt(j, 0.06, 1.13), pt(K[j], 0.06, 1.13), pt(K[j], 0.06, h), pt(j, 0.06, h)], 1), (0.9, 0.95, 0.96), 0, licht=0.8, koll=True)
        n.balken(pt(j, 0.06, h), pt(K[j], 0.06, h), 0.03, 0.03, STAHL, 15)
    q = pt(J, 0.07, 0)[zu & ~bank]
    n.balken(q + [0, 1.1, 0], np.c_[q[:, 0], np.where(kopf, 3.45, 2.95)[zu & ~bank], q[:, 2]], 0.05, 0.07, STAHL, 15)
    j = J[zu]
    g.fest.append(np.stack([pt(j, 0.06, 1.1), pt(K[j], 0.06, 1.1), pt(K[j], 0.06, 2.4), pt(j, 0.06, 1.1), pt(K[j], 0.06, 2.4), pt(j, 0.06, 2.4)], 1).reshape(-1, 3))
    # Schutznetze hinter den Toren bis unter die Binder
    j = J[kopf]
    g.viele(np.stack([pt(j, 0.10, 3.45), pt(K[j], 0.10, 3.45), pt(K[j], 0.10, 11.8), pt(j, 0.10, 11.8)], 1), (0.06, 0.06, 0.07), 1, licht=0.6,
            uv=np.stack([np.c_[laenge()[j], np.full(len(j), 3.4)], np.c_[laenge()[j + 1], np.full(len(j), 3.4)], np.c_[laenge()[j + 1], np.full(len(j), 11.8)], np.c_[laenge()[j], np.full(len(j), 11.8)]], 1))
    n.balken(pt(j, 0.10, 11.8), pt(K[j], 0.10, 11.8), 0.05, 0.05, DUNKEL, 15)

    unterrang(n, g, sitze)
    oberrang(n, g, sitze)
    waende(n, g)
    baenke(n, g)
    dach(n)
    wuerfel(n)
    vorraum(n, g)
    for e in (-1, 1):
        eistor(n, g, TM + e * 26.0, e)
    return n, g, sitze


def laenge():
    return np.r_[0, np.cumsum(np.linalg.norm(BP[K] - BP[J], axis=1))]


def unterrang(n, g, sitze):
    stufen = ~OFFEN & ~GANG
    # Stehplätze hinter dem Südtor: Stufen ohne Sitze, dafür Wellenbrecher
    sued = np.array([s == "S" or (s == "" and BP[j][1] > TM + 22 and BP[(j + 1) % M][1] > TM + 22) for j, (s, m) in enumerate(FELDER)])
    hell, dunkler = (0.60, 0.585, 0.55), (0.52, 0.505, 0.475)
    for i in range(8):
        d, y = D1 + i * RT, B + RH * (i + 1)
        steig(n, stufen, d, y - RH, y, dunkler, 3, koll=True, ao=[0.62, 0.62, 1, 1])
        boden(n, stufen, d, y, d + RT, y, hell, 3, koll=True, ao=[1, 1, 0.7, 0.7])
        # Aufgänge mit Halbstufen, Vorderkante gelb
        steig(n, GANG, d, y - RH, y - RH / 2, dunkler, 3, koll=True)
        boden(n, GANG, d, y - RH / 2, d + RT / 2, y - RH / 2, hell, 3, koll=True)
        steig(n, GANG, d + RT / 2, y - RH / 2, y, dunkler, 3, koll=True)
        boden(n, GANG, d + RT / 2, y, d + RT, y, hell, 3, koll=True)
        for a, b in ((d, y - RH / 2), (d + RT / 2, y)):
            boden(n, GANG, a - 0.005, b + 0.004, a + 0.05, b + 0.004, GELB, 0)
        for j in J[stufen & ~sued]:
            reihe(sitze, j, d + RT * 0.60, y, i, 0)
    # Wellenbrecher
    for j in J[stufen & sued]:
        for i in (1, 4):
            y = B + RH * (i + 1)
            a, b = pt([j], D1 + (i + 0.35) * RT, y)[0], pt([(j + 1) % M], D1 + (i + 0.35) * RT, y)[0]
            v = (b - a) * 0.14
            gelaender(n, [a + v, b - v], 1.05, STAHL, 1.6, holme=(1.0, 0.6), dick=0.026)
    # Schlitze: Wangen und Rückwand
    for j in range(M):
        vor, nach = SCHLITZ[j - 1], SCHLITZ[j]
        if bool(vor) != bool(nach):
            wange(n, j, D1, D8, B, B, B + RH + 0.95, U + 0.95, vz=1 if vor else -1)
    boden(n, OFFEN, D1, B, D8, B, DUNKEL, 9, koll=True)
    ohne_flur = np.array([x in ("eismaschine", "mannschaft") for x in SCHLITZ])
    steig(n, ohne_flur, D8, B, 2.65, (0.50, 0.54, 0.60), 4, koll=True)
    steig(n, OFFEN, D8, 2.65, U + 0.12, BETON, 3)
    j = J[OFFEN]
    for a in j:
        gelaender(n, [pt([a], D8 + 0.08, U)[0], pt([(a + 1) % M], D8 + 0.08, U)[0]])
    # Geländer am Umgang über den Sitzen, offen an den Aufgängen
    for a in J[~OFFEN & ~GANG]:
        gelaender(n, [pt([a], D8 + 0.08, U)[0], pt([(a + 1) % M], D8 + 0.08, U)[0]], pfosten=2.6)
    # Handläufe in den Aufgängen
    for a in J[GANG]:
        if GANG[a - 1]:
            continue
        gelaender(n, [pt([a], D1 + RT * 1.2, B + RH * 1.7)[0], pt([a], D8, U)[0]], 0.92, holme=(1.0,), pfosten=2.0, koll=False)


def reihe(sitze, j, d, y, i, rang):
    """Sitze einer Reihe zwischen zwei Stellen, Abstand rund 0,5 m"""
    a, b = pt([j], d, y)[0], pt([(j + 1) % M], d, y)[0]
    l = np.linalg.norm(b - a)
    k = int(l / 0.49)
    if k < 1:
        return
    na, nb = NN[j], NN[(j + 1) % M]
    for q in range(k):
        f = (q + 0.5) / k
        p, nn = a + (b - a) * f, na + (nb - na) * f
        sitze.append((p[0], p[1], p[2], float(np.arctan2(nn[0], nn[1])), rang, FELDER[j][0] or "E"))


def oberrang(n, g, sitze):
    dv = 8.8
    hell, dunkler = (0.60, 0.585, 0.55), (0.52, 0.505, 0.475)
    alle = np.ones(M, bool)
    auf = np.array([bool(s) and any(abs(m - g_) < BREIT + 0.01 for g_ in (GANG_L if s in "OW" else GANG_K)) for s, m in FELDER])
    boden(n, alle, dv, YG, 10.0, YG, hell, 3, koll=True)
    for i in range(5):
        d, y = 10.0 + i * RT, YG + OH * (i + 1)
        w = ~auf & ~(TREPPE if i < 2 else np.zeros(M, bool))
        steig(n, w, d, y - OH, y, dunkler, 3, koll=True, ao=[0.62, 0.62, 1, 1])
        boden(n, w, d, y, d + RT, y, hell, 3, koll=True, ao=[1, 1, 0.7, 0.7])
        steig(n, auf, d, y - OH, y - OH / 2, dunkler, 3, koll=True)
        boden(n, auf, d, y - OH / 2, d + RT / 2, y - OH / 2, hell, 3, koll=True)
        steig(n, auf, d + RT / 2, y - OH / 2, y, dunkler, 3, koll=True)
        boden(n, auf, d + RT / 2, y, d + RT, y, hell, 3, koll=True)
        boden(n, auf, d - 0.005, y - OH / 2 + 0.004, d + 0.05, y - OH / 2 + 0.004, GELB, 0)
        for j in J[w]:
            reihe(sitze, j, d + RT * 0.60, y, i, 1)
    ya = YG + OH * 5
    r = rand(J)
    boden(n, alle, 10.0 + 5 * RT, ya, r, ya, hell, 3, koll=True)
    # Treppenloch: Wangen, Rückwand über der zweiten Reihe
    for j in range(M):
        if TREPPE[j - 1] != TREPPE[j]:
            wange(n, j, 10.0, 10.0 + 2 * RT, YG - 0.3, YG - 0.3, YG + 1.0, YG + 2 * OH + 0.95, vz=1 if TREPPE[j - 1] else -1)
    for j in J[TREPPE]:
        steig(n, J == j, 10.0 + 2 * RT, YG + 0.1, YG + 3 * OH, dunkler, 3)
        gelaender(n, [pt([j], 10.0 + 2 * RT + 0.05, YG + 3 * OH)[0], pt([(j + 1) % M], 10.0 + 2 * RT + 0.05, YG + 3 * OH)[0]])
    # Untersicht: Decke des Umgangs
    n.zone = 1
    boden(n, alle, dv, YG - 0.42, 10.0, YG - 0.42, (0.55, 0.54, 0.51), 3, unten=True)
    w = ~TREPPE
    boden(n, w, 10.0, YG - 0.42, 14.25, ya - 0.42, (0.55, 0.54, 0.51), 3, unten=True)
    boden(n, TREPPE, 11.7, YG + 0.45, 14.25, ya - 0.42, (0.55, 0.54, 0.51), 3, unten=True)
    boden(n, alle, 14.25, ya - 0.42, r + 0.01, ya - 0.42, (0.55, 0.54, 0.51), 3, unten=True)
    n.zone = 0
    # Brüstung: Leuchtband (ohne Werbung), darüber Geländer
    steig(n, alle, dv, YG - 0.42, YG - 0.34, BETON, 3)
    steig(n, alle, dv - 0.12, YG - 0.34, YG + 0.42, (0.05, 0.22, 0.62), 11, uv=None)
    boden(n, alle, dv - 0.12, YG + 0.42, dv + 0.06, YG + 0.42, DUNKEL, 15)
    boden(n, alle, dv - 0.12, YG - 0.34, dv, YG - 0.34, DUNKEL, 15, unten=True)
    steig(n, alle, dv + 0.06, YG, YG + 0.42, GRAU, 0, aussen=True)
    for j in J:
        gelaender(n, [pt([j], dv, YG + 0.40)[0], pt([(j + 1) % M], dv, YG + 0.40)[0]], 0.68, holme=(1.0, 0.5), pfosten=2.6)
    # Umgang: Boden, Stützen, Treppen zum Oberrang
    boden(n, alle, D8, U, r, U, (0.36, 0.37, 0.39), 9, koll=True, teil=3.0)
    for seite in "OW":
        vz = 1 if seite == "O" else -1
        for k in range(-3, 4):
            t = TM + k * FELD
            if any(abs(t - TM - q) < 1.2 for q in TREPPEN[seite]):
                t += 1.6
            n.kasten((vz * (15 + 9.7) - 0.25, U, t - 0.25), (vz * (15 + 9.7) + 0.25, YG - 0.4, t + 0.25), GLATT, 3, "yY", koll=True)
    for seite in ("N", "S"):
        vz = 1 if seite == "S" else -1
        for s in (-10.4, -3.5, 3.5, 10.4):
            n.kasten((s - 0.25, U, TM + vz * (30 + 9.7) - 0.25), (s + 0.25, YG - 0.4, TM + vz * (30 + 9.7) + 0.25), GLATT, 3, "yY", koll=True)
    k = 17
    for j in J[TREPPE]:
        for i in range(k):
            y = U + (YG - U) * (i + 1) / k
            d0 = 14.15 - (14.15 - 10.0) * i / k
            d1 = d0 - (14.15 - 10.0) / k
            w = J == j
            n.zone = 1
            steig(n, w, d0, y - (YG - U) / k, y, dunkler, 3, aussen=True, koll=True)
            boden(n, w, d1, y, d0, y, hell, 3, koll=True)
            boden(n, w, d0 - 0.05, y + 0.003, d0, y + 0.003, GELB, 0)
        for e, vz in ((j, -1), ((j + 1) % M, 1)):
            wange(n, e, 10.0, 14.15, U, U, YG + 0.1, U + 0.3, vz=vz)
            gelaender(n, [pt([e], 14.0, U + 0.25)[0], pt([e], 10.0, YG)[0]], 0.95, holme=(1.0,), pfosten=1.6, koll=False)
        n.zone = 0


TUEREN_OST = [-1.7, 26.0, 53.7]          # Mitte der offenen Türen zwischen Loggia und Umgang (t)


def waende(n, g):
    ya = YG + OH * 5
    n.zone = 1
    putz = (0.70, 0.70, 0.68)
    ost = [(t - TN - 1.5, t - TN + 1.5, U, U + 2.45) for t in TUEREN_OST]
    n.wand((SO, TN), (0, 1), TS - TN, U, ya - 0.42, ost, putz, 13, teil=3.0, koll=True)          # Blick nach Westen
    n.wand((SW, TS), (0, -1), TS - TN, U, ya - 0.42, [], putz, 13, teil=3.0, koll=True)
    n.wand((SW, TN), (1, 0), SO - SW, U, ya - 0.42, [], putz, 13, teil=3.0, koll=True)
    n.wand((SO, TS), (-1, 0), SO - SW, U, ya - 0.42, [(SO - 11.0, SO - 8.5, U, U + 2.45)], putz, 13, teil=3.0, koll=True)
    # Sockelstreifen in Blau, Türen und Ausgabetheken
    for o, u, l, frei in (((SO - 0.01, TN), (0, 1), TS - TN, [(a, b) for a, b, _, _ in ost]), ((SW + 0.01, TS), (0, -1), TS - TN, []), ((SW, TN + 0.01), (1, 0), SO - SW, []), ((SO, TS - 0.01), (-1, 0), SO - SW, [(SO - 11.0, SO - 8.5)])):
        n.lochwand(o, u, l, U, U + 1.15, [(a, b, 0, 9) for a, b in frei], (0.10, 0.30, 0.56), 13, teil=3.0)
    theke = [("O", 19.0), ("O", 33.0), ("W", 5.0), ("W", 26.0), ("W", 47.0)]
    for seite, t in theke:
        vz, w = (1, SO) if seite == "O" else (-1, SW)
        x = w - vz * 0.05
        q = [(x, U + 1.05, t - 2.2), (x, U + 1.05, t + 2.2), (x, U + 2.35, t + 2.2), (x, U + 2.35, t - 2.2)]
        n.viele([q if vz > 0 else q[::-1]], (0.95, 0.86, 0.68), 6, licht=0.35)
        n.kasten((w - vz * 0.75, U, t - 2.5), (w, U + 1.05, t + 2.5), (0.30, 0.31, 0.33), 0, "y", koll=True)
        n.kasten((w - vz * 0.85, U + 1.05, t - 2.6), (w, U + 1.10, t + 2.6), (0.68, 0.68, 0.66), 15, "")
        n.kasten((w - vz * 0.12, U + 2.35, t - 2.5), (w, U + 2.75, t + 2.5), (0.08, 0.26, 0.54), 0, "")
    for seite, t in [("W", -8.0), ("W", 15.5), ("W", 36.5), ("W", 60.0), ("O", 8.0), ("O", 44.5), ("O", 64.0)]:
        vz, w = (1, SO) if seite == "O" else (-1, SW)
        n.kasten((w - vz * 0.06, U, t - 0.55), (w, U + 2.12, t + 0.55), (0.42, 0.45, 0.48), 0, "y")
        n.kasten((w - vz * 0.09, U + 1.0, t + 0.36), (w - vz * 0.06, U + 1.05, t + 0.48), STAHL, 15, "y")
        n.kasten((w - vz * 0.10, U + 2.22, t - 0.30), (w, U + 2.42, t + 0.30), (0.05, 0.62, 0.28), 6, "", licht=0.5)
    # Leuchten unter dem Oberrang
    for vz in (-1, 1):
        for k in range(-4, 5):
            t = TM + k * FELD * 0.72
            n.kasten((vz * (15 + 11.0) - 0.08, YG - 0.17, t - 0.75), (vz * (15 + 11.0) + 0.08, YG - 0.09, t + 0.75), (1.0, 0.98, 0.94), 6, "", licht=0.8)
        for s in (-12, -6, 6, 12):
            n.kasten((s - 0.75, YG - 0.17, TM + vz * (30 + 11.0) - 0.08), (s + 0.75, YG - 0.09, TM + vz * (30 + 11.0) + 0.08), (1.0, 0.98, 0.94), 6, "", licht=0.8)
    n.zone = 0
    # Hallenwände über den Rängen: waagerecht profiliertes Blech zwischen Betonstützen
    blech = (0.47, 0.475, 0.48)
    yo = [(8.95, 11.9)]
    loge = (TM - 21.0, TM + 21.0)
    n.lochwand((SO, TN), (0, 1), TS - TN, ya, DACH, [(loge[0] - TN, loge[1] - TN, *yo[0])], blech, 5, teil=4.0, koll=True)
    n.lochwand((SW, TS), (0, -1), TS - TN, ya, DACH, [], blech, 5, teil=4.0, koll=True)
    n.lochwand((SW, TN), (1, 0), SO - SW, ya, DACH, [], blech, 5, teil=4.0, koll=True)
    n.lochwand((SO, TS), (-1, 0), SO - SW, ya, DACH, [], blech, 5, teil=4.0, koll=True)
    tt = [T1 - k * FELD for k in range(1, 14)]
    for t in tt:
        for x, vz in ((SO, -1), (SW, 1)):
            if vz < 0 and loge[0] < t < loge[1]:
                continue
            n.kasten((x, ya, t - 0.32), (x + vz * 0.38, DACH, t + 0.32), GLATT, 3, "yY", teil=3.0)
    for s in np.arange(-22.5, 23, 7.5):
        for z, vz in ((TS, -1), (TN, 1)):
            n.kasten((s - 0.32, ya, z), (s + 0.32, DACH, z + vz * 0.38), GLATT, 3, "yY", teil=3.0)
    # Logen im Osten: verglaste Front mit Pfosten und Balkonbrüstung
    x = SO
    for a in np.arange(loge[0], loge[1] - 0.1, 3.5):
        n.viele([[(x + 0.25, 8.95, a), (x + 0.25, 8.95, a + 3.5), (x + 0.25, 11.9, a + 3.5), (x + 0.25, 11.9, a)]], (0.75, 0.66, 0.50), 12, licht=0.5, uv=[[0, 0], [3.5, 0], [3.5, 2.95], [0, 2.95]])
        n.kasten((x - 0.02, 8.95, a - 0.06), (x + 0.25, 11.9, a + 0.06), DUNKEL, 15, "yYX")
    n.kasten((x - 0.05, 8.75, loge[0]), (x + 0.25, 8.95, loge[1]), DUNKEL, 15, "X")
    n.kasten((x - 0.05, 11.9, loge[0]), (x + 0.25, 12.1, loge[1]), DUNKEL, 15, "X")


def baenke(n, g):
    """Spielerbänke im Westen, Strafbänke mit Kampfgericht im Osten"""
    for a, b, vz in ((-12.2, -1.4, -1), (1.4, 12.2, -1), (-6.8, -2.4, 1), (2.4, 6.8, 1), (-2.0, 2.0, 1)):
        x0, x1 = vz * 15.16, vz * 16.62
        t0, t1 = TM + a, TM + b
        gericht = a == -2.0
        tore = [-7.0, 7.0] if vz < 0 else []
        n.kasten((x0, B, t0), (x1, B + 0.15, t1), DUNKEL, 9, "y", koll=True)
        if gericht:
            n.kasten((vz * 15.35, B + 0.15, t0 + 0.2), (vz * 15.85, B + 0.92, t1 - 0.2), (0.75, 0.76, 0.78), 0, "y", koll=True)
        else:
            n.kasten((vz * 16.15, B + 0.55, t0 + 0.15), (vz * 16.50, B + 0.61, t1 - 0.15), (0.62, 0.46, 0.28), 8, "", koll=True)
            m = int((t1 - t0) / 1.8)
            for i in range(m + 1):
                z = t0 + 0.3 + (t1 - t0 - 0.6) * i / m
                n.kasten((vz * 16.2, B + 0.15, z - 0.03), (vz * 16.45, B + 0.55, z + 0.03), STAHL, 15, "yY")
        n.kasten((vz * 16.56, B + 0.15, t0), (vz * 16.64, B + 1.35, t1), (0.86, 0.87, 0.88), 14, "y", koll=True)
        n.kasten((vz * 16.54, B + 1.35, t0), (vz * 16.66, B + 1.40, t1), BLAU, 14, "y")
        q = [(vz * 16.6, B + 1.4, t0), (vz * 16.6, B + 1.4, t1), (vz * 16.6, B + 2.6, t1), (vz * 16.6, B + 2.6, t0)]
        g.viele([q], (0.9, 0.95, 0.96), 0, licht=0.8)
        for z in (t0, t1):
            n.kasten((x0, B + 0.15, z - 0.04), (x1, B + 1.35, z + 0.04), (0.86, 0.87, 0.88), 14, "y", koll=True)
            g.viele([[(x0, B + 1.35, z), (x1, B + 1.35, z), (x1, B + 2.6, z), (x0, B + 2.6, z)]], (0.9, 0.95, 0.96), 0, licht=0.8)


def eistor(n, g, t, e):
    """Eishockeytor 1,83 x 1,22 m, Netzraum hinten 1,12 m tief. e: Richtung hinter das Tor"""
    r = 0.03
    y0 = B + 0.03
    a, b = -0.915, 0.915
    n.rohr([(a, y0, t), (b, y0, t)], [(a, y0 + 1.22, t), (b, y0 + 1.22, t)], r, ROT, 14, n=8)
    n.rohr([(a - r, y0 + 1.22, t)], [(b + r, y0 + 1.22, t)], r, ROT, 14, n=8)
    ti = t + e * 1.05
    um = [(a, t), (a - 0.12, t + e * 0.55), (a + 0.35, ti), (b - 0.35, ti), (b + 0.12, t + e * 0.55), (b, t)]
    p = np.array([(x, y0 + 0.04, z) for x, z in um])
    n.rohr(p[:-1], p[1:], 0.025, WEISS, 14, n=6)
    ob = np.array([(a, y0 + 1.22, t), (a + 0.10, y0 + 1.20, t + e * 0.35), (a + 0.40, y0 + 1.17, t + e * 0.55), (b - 0.40, y0 + 1.17, t + e * 0.55), (b - 0.10, y0 + 1.20, t + e * 0.35), (b, y0 + 1.22, t)])
    n.rohr(ob[:-1], ob[1:], 0.02, WEISS, 14, n=6)
    Q = [[p[i], p[i + 1], ob[i + 1], ob[i]] for i in range(5)] + [[ob[0], ob[1], ob[4], ob[5]], [ob[1], ob[2], ob[3], ob[4]]]
    g.viele(Q, (0.92, 0.92, 0.90), 2, licht=0.9)
    n.fest.append(np.array([q for w in Q[:5] for q in (w[0], w[1], w[2], w[0], w[2], w[3])]))


def dach(n):
    """Trapezblech auf Stahlfachwerken, Lüftungsrohre, Strahler"""
    n.zone = 0
    y = DACH
    xs = np.linspace(SW, SO, 9)
    zs = np.linspace(TN, TS, 13)
    Q = [[(a, y, d), (a, y, c), (b, y, c), (b, y, d)][::-1] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])]
    n.viele([q if np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))[1] < 0 else q[::-1] for q in Q], (0.60, 0.61, 0.62), 4, licht=0.30, koll=True)
    farbe, l = (0.55, 0.56, 0.575), 0.36
    m = 16
    x = np.linspace(SW + 0.4, SO - 0.4, m + 1)
    uy, oy = 13.35, 15.55
    for k in range(1, 14):
        t = T1 - k * FELD
        n.balken([(x[0], oy, t)], [(x[-1], oy, t)], 0.26, 0.24, farbe, 15, licht=l)
        n.balken([(x[1], uy, t)], [(x[-2], uy, t)], 0.24, 0.24, farbe, 15, licht=l)
        p, q = [], []
        for i in range(m):
            a = (x[i], oy if i % 2 == 0 else uy, t)
            b = (x[i + 1], uy if i % 2 == 0 else oy, t)
            p.append(a), q.append(b)
        n.rohr(p, q, 0.075, farbe, 15, n=6, licht=l)
        n.rohr([(x[i], uy, t) for i in range(1, m, 2)], [(x[i], oy, t) for i in range(1, m, 2)], 0.05, farbe, 15, n=5, licht=l)
    # Pfetten und Verbände längs
    xp = np.linspace(SW + 1.8, SO - 1.8, 15)
    n.balken([(a, 15.86, TN) for a in xp], [(a, 15.86, TS) for a in xp], 0.14, 0.34, farbe, 15, licht=0.30)
    for a in (-14.6, 0.0, 14.6):
        n.rohr([(a, uy + 0.1, TN)], [(a, uy + 0.1, TS)], 0.05, farbe, 15, n=5, licht=l)
    # Lüftung: zwei Rohre längs mit Auslässen
    for a in (-20.5, 20.5):
        n.rohr([(a, 14.45, TN + 1)], [(a, 14.45, TS - 1)], 0.48, (0.66, 0.67, 0.68), 15, n=12, licht=0.42)
        for t in np.arange(TN + 5, TS - 3, FELD):
            n.kasten((a - 0.28, 13.82, t - 0.45), (a + 0.28, 14.02, t + 0.45), (0.5, 0.51, 0.52), 15, "Y", licht=0.42)
    # Strahler
    for s, y, t in LAMPEN:
        n.kasten((s - 0.62, y - 0.02, t - 0.21), (s + 0.62, y + 0.10, t + 0.21), (0.30, 0.31, 0.32), 15, "y", licht=0.4)
        n.viele([[(s - 0.60, y - 0.03, t - 0.19), (s + 0.60, y - 0.03, t - 0.19), (s + 0.60, y - 0.03, t + 0.19), (s - 0.60, y - 0.03, t + 0.19)]], (1.0, 0.985, 0.96), 6, licht=2.6)
        n.balken([(s - 0.5, y + 0.1, t), (s + 0.5, y + 0.1, t)], [(s - 0.5, uy, t), (s + 0.5, uy, t)], 0.02, 0.02, DUNKEL, 15)


def wuerfel(n):
    """Videowürfel: vier Bildschirme, schwarze Ecken, Leuchtring darunter, Traverse darüber"""
    c = np.array([0.0, TM])
    h, e = 2.45, 1.15          # halbe Breite eines Bildschirms, Eckschnitt
    a = h + e
    y0, y1 = 8.6, 11.35
    um = [(a, -h), (a, h), (h, a), (-h, a), (-a, h), (-a, -h), (-h, -a), (h, -a)]
    for i in range(8):
        p, q = np.array(um[i]) + c, np.array(um[(i + 1) % 8]) + c
        Q = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]
        nn = np.cross(np.subtract(Q[2], Q[0]), np.subtract(Q[3], Q[1]))
        if nn[0] * (p[0] + q[0]) + nn[2] * (p[1] + q[1] - 2 * TM) < 0:
            Q = [Q[1], Q[0], Q[3], Q[2]]
        if i % 2 == 0:
            n.viele([Q], (0.05, 0.05, 0.06), 7, licht=1.0, uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
        else:
            n.viele([Q], (0.05, 0.05, 0.055), 0)
    n.prisma([np.array(u) + c for u in um], y0 - 0.12, y0, DUNKEL, 15, unten=True)
    n.prisma([np.array(u) + c for u in um], y1, y1 + 0.12, DUNKEL, 15, unten=False)
    w = np.linspace(0, 2 * np.pi, 25)
    ring = np.c_[np.cos(w), np.sin(w)] * 2.35 + c
    Q = [[(ring[i][0], 7.65, ring[i][1]), (ring[i + 1][0], 7.65, ring[i + 1][1]), (ring[i + 1][0], 8.15, ring[i + 1][1]), (ring[i][0], 8.15, ring[i][1])] for i in range(24)]
    n.viele([q[::-1] for q in Q], (0.05, 0.22, 0.62), 11)
    n.viele(Q, DUNKEL, 0)
    for i in range(0, 24, 6):
        n.rohr([(ring[i][0], 8.1, ring[i][1])], [(ring[i][0] * 0.95 + c[0] * 0.05, y0, ring[i][1] * 0.95 + c[1] * 0.05)], 0.03, DUNKEL, 15, n=5)
    # Alutraverse 5 x 5 m, vier Gurte je Seite vereinfacht als zwei Rohre mit Streben
    tr, yt = 2.9, 12.2
    ec = [np.array(q) + c for q in ((-tr, -tr), (tr, -tr), (tr, tr), (-tr, tr))]
    for i in range(4):
        p, q = ec[i], ec[(i + 1) % 4]
        P0, Q0 = np.array([p[0], yt, p[1]]), np.array([q[0], yt, q[1]])
        for dy in (0.0, 0.4):
            n.rohr([P0 + [0, dy, 0]], [Q0 + [0, dy, 0]], 0.03, STAHL, 15, n=5)
        f = np.linspace(0, 1, 13)[:, None]
        L = P0 + (Q0 - P0) * f
        n.rohr(L[:-1] + [[0, 0.4 * (i_ % 2), 0] for i_ in range(12)], L[1:] + [[0, 0.4 * ((i_ + 1) % 2), 0] for i_ in range(12)], 0.015, STAHL, 15, n=4)
        n.rohr([P0 + [0, 0.4, 0]], [P0 + [0, 13.4 - yt, 0]], 0.012, DUNKEL, 15, n=4)
        n.rohr([P0], [np.array([ec[i][0] * 0.9 + c[0] * 0.1, y1, ec[i][1] * 0.9 + c[1] * 0.1])], 0.012, DUNKEL, 15, n=4)


def vorraum(n, g):
    """Ebenerdiger Zugang im Süden: Vorraum, Flur unter dem Rang zur Eisfläche, Treppe hinauf in den Umgang"""
    n.zone = 2
    s0, s1, t0, t1, de = 3.0, 27.0, TS, 76.8, 2.65
    boden_, putz, blau = (0.38, 0.385, 0.40), (0.72, 0.72, 0.70), (0.10, 0.30, 0.56)
    n.viele([[(s0, B, t1), (s1, B, t1), (s1, B, t0), (s0, B, t0)], [(3.0, B, t0), (5.2, B, t0), (5.2, B, TM + 30 + D8), (3.0, B, TM + 30 + D8)]], boden_, 9, koll=True, teil=2.5)
    # Decke mit Loch über der Treppe (s 11..16, t 74,2..76,6)
    lo = (10.9, 74.2, 16.2, 76.7)
    for a, b, c, d in ((s0, t0, s1, lo[1]), (s0, lo[1], lo[0], t1), (lo[2], lo[1], s1, t1), (lo[0], lo[3], lo[2], t1), (3.0, TM + 30 + D8, 5.2, t0)):
        n.viele([[(a, de, b), (c, de, b), (c, de, d), (a, de, d)]], (0.80, 0.80, 0.79), 10, koll=True, teil=2.5)
    n.wand((s1, t0), (0, 1), t1 - t0, B, de, [], putz, 13, teil=2.5, koll=True)
    n.wand((s0, t1), (0, -1), t1 - t0, B, de, [], putz, 13, teil=2.5, koll=True)
    n.wand((s0, t0), (1, 0), s1 - s0, B, de, [(0.0, 2.2, B, de)], putz, 13, teil=2.5, koll=True)
    n.wand((s1, t1), (-1, 0), s1 - s0, B, de, [(s1 - 25.0, s1 - 19.0, B, 2.35)], putz, 13, teil=2.5, koll=True)
    n.wand((3.0, t0), (0, -1), t0 - (TM + 30 + D8), B, de, [], putz, 13, teil=2.5, koll=True)
    n.wand((5.2, TM + 30 + D8), (0, 1), t0 - (TM + 30 + D8), B, de, [], putz, 13, teil=2.5, koll=True)
    n.lochwand((s0 + 2.2, t0 + 0.01), (1, 0), s1 - s0 - 2.2, B, B + 1.15, [], blau, 13, teil=2.5)
    # Treppe nach Westen hinauf, Podest im Obergeschoss mit Durchgang zum Umgang
    k = 17
    for i in range(k):
        x1 = 16.0 - 5.0 * i / k
        x0 = 16.0 - 5.0 * (i + 1) / k
        y = B + (U - B) * (i + 1) / k
        n.kasten((x0, B, 74.3), (x1, y, 76.6), GLATT, 3, "yx" if i < k - 1 else "y", koll=True)
        n.kasten((x1 - 0.05, y, 74.32), (x1, y + 0.004, 76.58), GELB, 0, "yxXzZ")
    gelaender(n, [(16.0, B, 74.25), (11.0, U, 74.25)], 0.95, holme=(1.0, 0.5))
    gelaender(n, [(16.2, B, 76.7), (11.0, U, 76.7)], 0.95, holme=(1.0,), koll=False)
    n.zone = 1
    o0, o1, oy = 8.0, 17.0, 5.55
    for a, b, c, d in ((o0, t0, o1, lo[1]), (o0, lo[1], lo[0], t1), (lo[2], lo[1], o1, t1), (lo[0], lo[3], lo[2], t1)):
        n.viele([[(a, U, d), (c, U, d), (c, U, b), (a, U, b)]], boden_, 9, koll=True, teil=2.5)
    n.viele([[(o0, oy, t0), (o1, oy, t0), (o1, oy, t1), (o0, oy, t1)]], (0.80, 0.80, 0.79), 10, koll=True, teil=2.5)
    n.wand((o1, t0), (0, 1), t1 - t0, U, oy, [], putz, 13, teil=2.5, koll=True)
    n.wand((o0, t1), (0, -1), t1 - t0, U, oy, [], putz, 13, teil=2.5, koll=True)
    n.wand((o1, t1), (-1, 0), o1 - o0, U, oy, [], putz, 13, teil=2.5, koll=True)
    n.wand((o0, t0), (1, 0), o1 - o0, U, oy, [(0.5, 3.0, U, U + 2.45)], putz, 13, teil=2.5, koll=True)
    for q in ([(lo[0], U, lo[1]), (lo[2], U, lo[1])], [(lo[2], U, lo[1]), (lo[2], U, lo[3])]):
        gelaender(n, q)
    # Deckenrand am Treppenloch
    n.lochwand((lo[0], lo[1]), (1, 0), lo[2] - lo[0], de, U, [], BETON, 3)
    n.lochwand((lo[2], lo[3]), (-1, 0), lo[2] - lo[0], de, U, [], BETON, 3)
    n.lochwand((lo[2], lo[1]), (0, 1), lo[3] - lo[1], de, U, [], BETON, 3)
    n.zone = 2
    for s in (7.0, 21.0):
        for t in (72.2, 75.2):
            n.viele([[(s - 0.6, de - 0.005, t - 0.15), (s + 0.6, de - 0.005, t - 0.15), (s + 0.6, de - 0.005, t + 0.15), (s - 0.6, de - 0.005, t + 0.15)]], (1, 0.98, 0.94), 6, licht=0.9)
    n.viele([[(3.95, de - 0.005, 66.5), (4.25, de - 0.005, 66.5), (4.25, de - 0.005, 68.5), (3.95, de - 0.005, 68.5)]], (1, 0.98, 0.94), 6, licht=0.9)
    # Kassentresen gegenüber dem Eingang
    n.kasten((18.0, B, 71.0), (24.5, B + 1.08, 71.7), (0.30, 0.31, 0.33), 0, "y", koll=True)
    n.kasten((17.9, B + 1.08, 70.95), (24.6, B + 1.13, 71.78), (0.68, 0.68, 0.66), 15, "")
    n.zone = 0


# --- Hülle -------------------------------------------------------------------------------------------------------------------------
STEIN, LAMELLE, HIMMELBLAU, TIEFBLAU = (0.33, 0.33, 0.345), (0.575, 0.56, 0.535), (0.35, 0.67, 0.84), (0.13, 0.36, 0.55)
ATTIKA = 17.0
LB = 8.70                    # Untersicht der Loggia
LN = -20.0                   # hier endet die hohe Loggia


def huelle(fein):
    n, k = Netz(), Netz()
    n.mat = "Huelle"
    fu = -1.6
    ein = (19.0, 25.0, -1.0, 2.35)
    # Süd, West, Nord
    n.lochwand((S0, T1), (1, 0), SO - S0, fu, U, [(ein[0] - S0, ein[1] - S0, fu, ein[3])], STEIN, 3, koll=True)
    n.lochwand((S0, T1), (1, 0), S1 - S0, U, ATTIKA, [(SO - S0, 99, U, LB)], LAMELLE, 2, koll=True)
    n.lochwand((S0, T0), (0, 1), T1 - T0, fu, U, [], STEIN, 3, koll=True)
    n.lochwand((S0, T0), (0, 1), T1 - T0, U, ATTIKA, [], LAMELLE, 2, koll=True)
    n.lochwand((S1, T0), (-1, 0), S1 - S0, fu, U, [], STEIN, 3, koll=True)
    n.lochwand((S1, T0), (-1, 0), S1 - S0, U, ATTIKA, [], LAMELLE, 2, koll=True)
    # Ost: Sockel, Loggia, Fensterband
    yn = 6.3
    band = (76.4, -27.0, 9.9, 12.0)
    n.lochwand((S1, T1), (0, -1), T1 - T0, fu, U, [], STEIN, 3, koll=True)
    n.lochwand((S1, T1), (0, -1), T1 - T0, U, ATTIKA, [(0, T1 - LN, U, LB), (T1 - LN, T1 - T0 - 2.0, U, yn), (T1 - band[0], T1 - band[1], band[2], band[3])], LAMELLE, 2, koll=True)
    # Brüstung der Loggia steht 0,35 m hinter der Flucht: Mauerkrone
    n.kasten((S1 - 0.45, U - 0.4, T0 + 2), (S1, U, T1), STEIN, 3, "yX", koll=False)
    # Loggia: Boden, Rückwand, Untersicht
    n.viele([[(SO, U, TS), (S1 - 0.45, U, TS), (S1 - 0.45, U, LN), (SO, U, LN)]], (0.56, 0.55, 0.53), 8, koll=True, teil=8.0)
    loch = [(t - LN - 1.5, t - LN + 1.5, U, U + 2.45) for t in TUEREN_OST]
    n.lochwand((SO + 0.12, T1), (0, -1), T1 - LN, U - 3.6, LB, [(T1 - LN - b, T1 - LN - a, c, d) for a, b, c, d in loch], HIMMELBLAU, 11, licht=0.9, koll=True, teil=7.0)
    n.viele([[(SO, LB, LN), (S1, LB, LN), (S1, LB, T1), (SO, LB, T1)]], TIEFBLAU, 11, licht=0.55, teil=8.0)
    n.viele([[(S1, U, LN), (SO, U, LN), (SO, LB, LN), (S1, LB, LN)][::-1]], HIMMELBLAU, 11, licht=0.7, koll=True)
    # niedriger Teil nach Norden, 2,6 m tief
    xi = S1 - 2.6
    n.viele([[(xi, U, LN), (S1 - 0.45, U, LN), (S1 - 0.45, U, T0 + 2), (xi, U, T0 + 2)]], (0.56, 0.55, 0.53), 8, koll=True)
    n.lochwand((xi, LN), (0, -1), LN - T0 - 2, U, yn, [], TIEFBLAU, 11, licht=0.35, koll=True)
    n.viele([[(xi, yn, T0 + 2), (S1, yn, T0 + 2), (S1, yn, LN), (xi, yn, LN)]], (0.30, 0.31, 0.32), 0)
    n.viele([[(S1, U, T0 + 2), (xi, U, T0 + 2), (xi, yn, T0 + 2), (S1, yn, T0 + 2)][::-1]], LAMELLE, 2)
    n.viele([[(xi, U, LN), (S1, U, LN), (S1, yn, LN), (xi, yn, LN)][::-1]], HIMMELBLAU, 11, licht=0.4)
    # Betonstützen
    t = T1 - 0.45
    i = 0
    while t > T0 + 3:
        n.kasten((S1 - 0.72, U, t - 0.30), (S1 - 0.06, LB if t > LN else yn, t + 0.30), (0.63, 0.62, 0.59), 5, "yY", koll=True)
        i += 1
        t = T1 - 0.45 - i * FELD
    # Fenster: Band im Osten, einzelne Öffnungen im Süden
    fenster(n, (S1 - 0.18, band[0]), (0, -1), band[0] - band[1], band[2], band[3], 1.48, 3 / 16)
    for a in (band[2], band[3]):
        n.kasten((S1 - 0.2, a - 0.05, band[1]), (S1 + 0.03, a + 0.05, band[0]), (0.42, 0.42, 0.41), 0, "x")
    # Freitreppe: 20 Stufen, Seitenwand im Westen (blaue Wand reicht hinab), Handläufe
    st = 20
    ug = -0.47
    for i in range(st):
        y = ug + (U - ug) * (i + 1) / st
        z1 = T1 - (T1 - TS) * i / st
        z0 = T1 - (T1 - TS) * (i + 1) / st
        n.kasten((SO + 0.12, y - 0.5, z0), (S1 - 0.45, y, z1), (0.60, 0.59, 0.57), 8, "yzxX", koll=True)
    n.viele([[(S1 - 0.45, fu, T1), (S1 - 0.45, fu, TS), (S1 - 0.45, U, TS), (S1 - 0.45, U, T1)]], STEIN, 3, koll=True)
    n.viele([[(S1 - 0.45, fu, T1), (S1, fu, T1), (S1, U, T1), (S1 - 0.45, U, T1)]], STEIN, 3, koll=True)
    if fein:
        for s in (SO + 0.5, 31.6, 33.9, S1 - 0.85):
            a, b = np.array([s, ug, T1 - 0.1]), np.array([s, U, TS])
            gelaender(n, [a, b], 0.95, (0.36, 0.37, 0.38), 1.6, holme=(1.0,), koll=False)
        # Glasgeländer der Loggia mit Handlauf
        z = np.arange(T1 - 0.45, T0 + 3, -FELD)
        for a, b in zip(z, z[1:]):
            k.viele([[(S1 - 0.38, U + 0.08, a - 0.3), (S1 - 0.38, U + 0.08, b + 0.3), (S1 - 0.38, U + 1.02, b + 0.3), (S1 - 0.38, U + 1.02, a - 0.3)]], (0.85, 0.92, 0.94), 0, licht=0.0)
            n.kasten((S1 - 0.42, U + 1.02, b + 0.3), (S1 - 0.34, U + 1.07, a - 0.3), (0.62, 0.63, 0.64), 0, "")
    k.mat = "Klar"
    n.fest.append(np.array([(S1 - 0.38, U, T1), (S1 - 0.38, U, T0 + 2), (S1 - 0.38, U + 1.05, T0 + 2), (S1 - 0.38, U, T1), (S1 - 0.38, U + 1.05, T0 + 2), (S1 - 0.38, U + 1.05, T1)]))
    # Leuchten in der Untersicht: Reihen schräger Stäbe wie auf den Nachtbildern
    if fein:
        rng = np.random.default_rng(7)
        for t in np.arange(LN + 3, T1 - 3, 4.6):
            for s in (31.0, 33.2, 35.4):
                w = rng.uniform(-0.5, 0.5)
                a, b = np.array([s - np.cos(w) * 0.6, LB - 0.05, t - np.sin(w) * 0.6]), np.array([s + np.cos(w) * 0.6, LB - 0.05, t + np.sin(w) * 0.6])
                n.balken([a], [b], 0.13, 0.08, (1.0, 0.97, 0.92), 9, licht=3.0)
    # Eingang im Süden: Nische 1,2 m tief, Glaswand mit offener Mitteltür
    a, b, _, h = ein
    zt = T1 - 1.2
    n.viele([[(a, h, zt), (b, h, zt), (b, h, T1), (a, h, T1)]], (0.62, 0.62, 0.60), 0, licht=0.7)
    n.viele([[(a, fu, T1), (a, fu, zt), (a, h, zt), (a, h, T1)], [(b, fu, zt), (b, fu, T1), (b, h, T1), (b, h, zt)]], STEIN, 3, koll=True)
    n.viele([[(a - 0.0, B, T1 - 0.0), (b, B, T1), (b, B, zt - 0.05), (a, B, zt - 0.05)]], (0.50, 0.50, 0.49), 8, koll=True)
    # Vorplatz als flache Rampe auf Türhöhe
    n.viele([[(a - 1.5, -0.55, T1 + 7.0), (b + 1.5, -0.55, T1 + 7.0), (b, B, T1), (a, B, T1)], [(a - 1.5, -0.55, T1 + 7.0), (a, B, T1), (a, -0.6, T1), (a - 1.4, -0.6, T1 + 6.9)],
             [(b, B, T1), (b + 1.5, -0.55, T1 + 7.0), (b + 1.4, -0.6, T1 + 6.9), (b, -0.6, T1)]], (0.47, 0.465, 0.45), 8, koll=True)
    tuer = (21.1, 22.9)
    for c, d in ((a, tuer[0]), (tuer[1], b)):
        n.viele([[(c, B, zt), (d, B, zt), (d, h, zt), (c, h, zt)]], (0.05, 0.06, 0.065), 10, koll=True)
        n.viele([[(d, B, zt - 0.04), (c, B, zt - 0.04), (c, h, zt - 0.04), (d, h, zt - 0.04)]], (0.05, 0.06, 0.065), 10)
    n.viele([[(tuer[0], 2.15, zt), (tuer[1], 2.15, zt), (tuer[1], h, zt), (tuer[0], h, zt)]], (0.05, 0.06, 0.065), 10)
    for s in (a + 0.03, 20.05, tuer[0], tuer[1], 23.95, b - 0.03):
        n.kasten((s - 0.035, B, zt - 0.05), (s + 0.035, h, zt + 0.06), (0.10, 0.10, 0.11), 0, "yY")
    n.kasten((a, 2.11, zt - 0.05), (b, 2.18, zt + 0.06), (0.10, 0.10, 0.11), 0, "")
    # Türflügel stehen offen nach innen
    for s, w in ((tuer[0], 1), (tuer[1], -1)):
        n.kasten((s - 0.03, B + 0.02, zt - 0.95), (s + 0.03, 2.1, zt - 0.05), (0.06, 0.07, 0.075), 10, "y", koll=True)
    # Türen der Loggia: Rahmen in der Wandstärke und offene Flügel an der Wand
    for t in TUEREN_OST:
        for z in (t - 1.5, t + 1.5):
            n.kasten((SO - 0.02, U, z - 0.06), (SO + 0.20, U + 2.45, z + 0.06), (0.30, 0.32, 0.34), 0, "yY", koll=True)
            n.kasten((SO + 0.14, U + 0.02, z - 0.75 + (0.75 if z > t else -0.75)), (SO + 0.20, U + 2.35, z + 0.75 + (0.75 if z > t else -0.75)), (0.42, 0.45, 0.48), 0, "y")
        n.kasten((SO - 0.02, U + 2.40, t - 1.5), (SO + 0.20, U + 2.52, t + 1.5), (0.30, 0.32, 0.34), 0, "")
    # Tore, Türen und Lüftungsgitter im Sockel
    if fein:
        for o, u, liste in (((S0, T1 + 0.03), (1, 0), [(16, 1.1, 2.1, 0), (18, 1.1, 2.1, 0), (30, 2.0, 2.3, 0), (32.5, 1.1, 2.1, 0), (8, 3.0, 1.0, 1), (43, 4.6, 0.8, 1)]),
                            ((S0 - 0.03, T0), (0, 1), [(20, 4.0, 3.2, 0), (62, 1.1, 2.1, 0), (80, 4.0, 3.2, 0), (118, 1.1, 2.1, 0), (100, 3.6, 0.9, 1)]),
                            ((S1 + 0.03, T1), (0, -1), [(24, 1.1, 2.1, 0), (47, 2.0, 2.2, 0), (75, 1.1, 2.1, 0), (104, 2.4, 2.4, 0), (34, 3.4, 0.9, 1), (39, 3.4, 0.9, 1)])):
            o, u = np.array(o, float), np.array(u, float)
            for a, b, h_, gitter in liste:
                y0 = 1.3 if gitter else -0.42
                p, q = o + u * a, o + u * (a + b)
                n.viele([[(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + h_, q[1]), (p[0], y0 + h_, p[1])]], (0.13, 0.135, 0.145), 12 if gitter else 0)
        for s in (-26.0, -21.5, -17.0, -12.5):
            n.rohr([(s, -0.6, T1 + 9.0)], [(s, 9.5, T1 + 9.0)], 0.06, (0.78, 0.79, 0.80), 0, n=8, r2=0.035)
        # Pollerleuchten vor Süd- und Ostseite
        for x, z in [(s, T1 + 4.5) for s in (-30.0, -18.0, -6.0, 6.0, 16.0)] + [(S1 + 3.0, t) for t in np.arange(66, -60, -18.0)]:
            n.kasten((x - 0.07, -0.7, z - 0.07), (x + 0.07, 0.25, z + 0.07), (0.20, 0.20, 0.21), 0, "yY")
            n.kasten((x - 0.07, 0.25, z - 0.07), (x + 0.07, 0.48, z + 0.07), (1.0, 0.84, 0.58), 9, "y", licht=1.4)
    # Dach
    fl = lambda s: 16.75 + 1.0 * (1 - abs(s - 3.0) / (40.0 if s < 3 else 34.0))
    A = 0.35
    for x0, x1 in ((S0 + A, 3.0), (3.0, S1 - A)):
        n.viele([[(x0, fl(x0), T1 - A), (x1, fl(x1), T1 - A), (x1, fl(x1), -26.0), (x0, fl(x0), -26.0)]], (0.66, 0.67, 0.68), 1, koll=True)
        n.viele([[(x0, 17.3, -26.0), (x1, 17.3, -26.0), (x1, 16.7, T0 + A), (x0, 16.7, T0 + A)]], (0.66, 0.67, 0.68), 1, koll=True)
    n.kasten((S0 + A, 16.5, -26.15), (S1 - A, 17.85, -25.85), (0.60, 0.60, 0.59), 0, "y")          # Brandwand zwischen beiden Hallendächern
    for a, b in (((S0, T1 - A), (S1, T1)), ((S0, T0), (S1, T0 + A)), ((S0, T0 + A), (S0 + A, T1 - A)), ((S1 - A, T0 + A), (S1, T1 - A))):
        n.kasten((a[0], 16.5, a[1]), (b[0], ATTIKA, b[1]), (0.60, 0.60, 0.59), 0, "y")
    for s in (-28, -14, 0, 14, 28):
        for t in np.arange(68, -20, -14.0):
            y = fl(s)
            if fein:
                n.rohr([(s, y - 0.1, t)], [(s, y + 0.55, t)], 0.42, (0.70, 0.71, 0.72), 0, n=10)
                n.rohr([(s, y + 0.55, t)], [(s, y + 0.95, t)], 0.62, (0.70, 0.71, 0.72), 0, n=10, deckel=True)
            else:
                n.kasten((s - 0.5, y - 0.1, t - 0.5), (s + 0.5, y + 0.95, t + 0.5), (0.70, 0.71, 0.72), 0, "y")
    for s in (-22, 0, 22):
        for t in (-34, -43, -52, -61, -70):
            n.kasten((s - 2.4, 16.7, t - 0.9), (s + 2.4, 17.65, t + 0.9), (0.80, 0.83, 0.85), 7, "y")
    for s, t, a, b, h in ((-16, -24, 3.2, 1.5, 2.0), (10, -23.5, 2.6, 1.6, 2.2), (22, -28, 1.4, 1.4, 1.5)):
        n.kasten((s - a, 16.7, t - b), (s + a, 17.4 + h, t + b), (0.58, 0.59, 0.60), 0, "y")
    return n, k


def fenster(n, o, u, laenge, y0, y1, breite, art):
    """Fensterband für shaders/haus_glas.gdshader: je Scheibe ein Raum dahinter"""
    m = int(round(laenge / breite))
    o, u = np.asarray(o, float), eins(np.asarray(u, float))
    Q, V, C = [], [], []
    rng = np.random.default_rng(3)
    w = laenge / m
    for i in range(m):
        a, b = o + u * (i * w), o + u * ((i + 1) * w)
        Q.append([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])])
        raum = i % 4
        x = (raum - 2) * w
        V.append([(x, y0 - y1), (x + w, y0 - y1), (x + w, 0), (x, 0)])
        if raum == 0:
            z = rng.uniform()
        C.append((0.7, art, z, min(2 * w / 8, 1)))
        p = o + u * (i * w) + np.array([u[1], -u[0]]) * -0.03
        n.balken([(p[0], y0, p[1])], [(p[0], y1, p[1])], 0.07, 0.07, (0.42, 0.42, 0.41), 0)
    n.roh("Fenster", Q, C, V)


if __name__ == "__main__":
    aus = sys.argv[1]
    i, g, sitze = innen()
    h, hk = huelle(True)
    f, _ = huelle(False)
    fest = Netz()
    fest.fest = i.fest + g.fest + h.fest
    kl = Netz()
    kl.dazu(g)
    i.dazu(kl)
    h.dazu(hk)
    schreibe(aus + "/eishalle.glb", {"innen": i, "nah": h, "fern": f, "kollision": festkoerper(fest)})
    P = np.array([s[:3] for s in sitze]) + [0, 0.5, 0]
    l = licht(P, np.tile([0.0, 1, 0], (len(P), 1)), 0)
    json.dump({"sitze": [[round(v, 3) for v in s[:4]] + [s[4], "OSWNE".index(s[5]), 0, round(float(x), 3)] for s, x in zip(sitze, l)]}, open(aus + "/eishalle_sitze.json", "w"), separators=(",", ":"))
    print("Sitze", len(sitze), "Kollision", sum(len(p) for p in fest.fest) // 3)
