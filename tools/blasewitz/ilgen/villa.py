"""Villa Ilgen, Loschwitzer Straße 37 in Dresden-Blasewitz (1891): baut villa_ilgen.glb mit drei Stufen und Kollision.

Aufruf: python villa.py [Zielordner]. Maße: Kamerabestimmung aus Fotos, LoD2 und Orthophotos des Landesamts (siehe MANIFEST).
Hausraster: x längs der Gartenfront nach Osten (0 bis 21,43), y über dem Fußboden der Vorhalle, z nach Süden zur Loschwitzer Straße."""
import os
import sys

import bauteile
import bildwerk as bw
from bauteile import *  # noqa: F401,F403
from saeule import KAP, _umlauf, pilaster, saeule

L, B = 21.43, 18.91
OST = (5.58, 13.65, 0.50)                      # Ostrisalit: von, bis (ab Südecke), Vorsprung
XM = 10.715                                    # Mitte des Portikus
WM = 9.22                                      # Mitte der Veranda, von der Nordecke gezählt
UNTEN = -2.7                                   # so tief reichen Wände in den Boden
ORT = (4852.63, 3.20, -216.88)                 # Nullpunkt in der Spielwelt, Fußboden der Vorhalle
LAUF = (0.97321, 0.22992)                      # Richtung der Gartenfront (x, z)
RS, RW = Rahmen((0, 0), (1, 0)), Rahmen((0, -B), (0, 1))
RS.name, RW.name = "S", "W"                      # Seiten mit eigenem Feld in der Bildkarte
RN, RO = Rahmen((L, -B), (-1, 0)), Rahmen((L, 0), (0, -1))
ROR = Rahmen((L + OST[2], 0), (0, -1))         # Ebene des Risalits
ZF, FW = 2.95, 4.33                            # Friesebene des Portikus: Abstand von der Wand, halbe Breite
ZW, FWW = 0.80, 3.97                           # dasselbe an der Prellerstraße
SPITZE, SPITZE_W = 7.27, 7.06
TREPPE = (13, 0.28, 0.13, 3.72)                # Auftritte, Tiefe, Höhe, halbe Breite
TRAUFE, NEIG = 5.33, 0.378                     # Höhe der Dachkante bei Ausladung UE, Dachneigung
UE = 0.60
DO = (6.45, 14.95, -12.50, -6.40)              # Rahmen des Oberlichts: x0, x1, z0, z1

RING = [(0, -B), (0, 0), (L, 0), (L, -OST[0]), (L + OST[2], -OST[0]), (L + OST[2], -OST[1]), (L, -OST[1]), (L, -B)]


# Zufallswerte der Scheiben (Farbkanal in 255steln), nach denen shaders/haus_glas.gdshader keine Vorhänge bzw. seitliche Schals zeigt
OHNE = [q / 255 for q in (37, 184, 108, 80, 155, 51, 209, 123, 228, 59, 174, 104)]
SCHAL = [q / 255 for q in (62, 171, 114)]


def waende(n, s):
    """Putzwände mit Öffnungen, Fenster"""
    P = st(0.35, 0.0)
    oben, unten = 4.80, UNTEN
    w_ = lambda R, l, x0, x1, ao=1.0, y0=unten, y1=oben: wand(n, PUTZ, R, [(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], [o for o in l if o and x0 < o["oben"][0][0] < x1 and y0 < o["yb"] + 0.05 < y1], st(0.35, 0.0, ao))          # noqa: E731

    def w(R, l, x0=0.0, x1=0.0, halle=None):
        # Feld unter einem Vorbau mit fester Verdeckung, sonst zöge sie sich über die langen Dreiecke der Wand
        if halle is None:
            return w_(R, l, x0, x1)
        a, b, ao = halle
        w_(R, l, x0, a)
        w_(R, l, a, b, 1.0, unten, 0.0)
        w_(R, l, a, b, ao, 0.0, oben)
        w_(R, l, b, x1)
    # Gartenfront
    l = []
    for i, d in enumerate((-8.78, -6.33, 6.33, 8.78)):
        l.append(prunkfenster(n, RS, XM + d, s, licht=OHNE[i]))
        l.append(kellerfenster(n, RS, XM + d, -1.70, -0.95, 0.43, s))
    for i, d in enumerate((-2.72, 2.72)):
        l.append(prunkfenster(n, RS, XM + d, s, "gerade", licht=OHNE[4 + i]))
    l.append(tuer(n, RS, XM, s))
    w(RS, l, 0, L, (XM - FW, XM + FW, 0.62))
    # Prellerstraße
    l = []
    for x in (2.62, B - 2.85):
        l += [prunkfenster(n, RW, x, s, licht=OHNE[int(x) % 5 + 6]), kellerfenster(n, RW, x, -1.75, -1.00, 0.43, s)]
    for i, (d, b) in enumerate(((-2.54, 0.60), (0, 0.72), (2.54, 0.60))):
        l.append(prunkfenster(n, RW, WM + d, s, "gerade", False, b, SCHAL[i], y0=0.55))
    w(RW, l, 0, B, (WM - FWW, WM + FWW, 0.80))
    # Osten: Südstück, Risalit, Nordstück
    for R, x0, x1, xs in ((RO, 0, OST[0], (2.95,)), (ROR, OST[0], OST[1], (7.28, 9.62, 11.96)), (RO, OST[1], B, (16.30,))):
        l = []
        for x in xs:
            l += [prunkfenster(n, R, x, s, licht=OHNE[int(x) % 12]), kellerfenster(n, R, x, -1.70, -0.95, 0.43, s)]
        w(R, l, x0, x1)
    for z, d in ((OST[0], 1), (OST[1], -1)):
        R = Rahmen((L if d > 0 else L + OST[2], -z), (d, 0))
        w(R, [], 0, OST[2])
    # Norden: schlichte Rahmen, in der Mitte die Eingangsgruppe an der Auffahrt
    l = [schlichtfenster(n, RN, x, s, licht=OHNE[int(x) % 11]) for x in (2.50, 4.98, 15.25, 18.60)]
    l += [schlichtfenster(n, RN, x, s, 0.33, 0.98, 2.36, None, 0.13, OHNE[int(x) % 7]) for x in (7.20, 8.42, 12.20, 13.42)]
    l += [kellerfenster(n, RN, x, -1.35, -0.60, 0.43, s) for x in (2.50, 4.98, 15.25, 18.60)]
    l.append(eingang(n, 10.31, s))
    w(RN, l, 0, L)


def eingang(n, x, s):
    """Tür zur Auffahrt: zwei verglaste Flügel unter breitem Oberlicht"""
    b, y1 = 0.72, 2.885
    if s == 2:
        return fernfenster(n, RN, x, b, 0.0, y1, 0.145, 0.4, unten=0.0)
    o = eck(x - b, x + b, 0.0, y1)
    leibung(n, STEIN, RN, o, 0.19, st(0.3, 0.0), 0.0, False)
    fenster(n, RN, eck(x - b, x + b, 2.18, y1), 0.15, HOLZ, GLAS, (), (), 0.04, 0.04, s, OHNE[2], 0, x, 1.8, y1)
    fenster(n, RN, eck(x - b, x + b, 0.0, 2.12), 0.15, HOLZ, GLAS, (0.5,), (0.75,), 0.05, 0.05, s, OHNE[2], 0, x, 1.8, y1, (0.5,))
    block(n, HOLZ, RN, x - b, x + b, 2.10, 2.20, 0.03, st(0.05, 0.0), 0.15, ohne="lr")
    block(n, HOLZ, RN, x - b, x + b, 0.0, 0.70, 0.022, st(0.05, 0.0), 0.15, ohne="lr")
    gewaende(n, RN, x, b, 0.0, y1, 0.145, s, False)
    return o


def gesimse(n, s):
    """Umlaufende Bänder: Steinsockel, Band in Fußbodenhöhe, Architravband, Kranzgesims, Rinne"""
    f = st(0.45, 0.0)
    sockel(n, s)
    gl = [(0.0, -0.135), (0.045, -0.125), (0.045, -0.040)] + karnies((0.050, -0.036), (0.085, 0.004), 2) + [(0.085, 0.022), (0.0, 0.050)] if s == 0 else [(0, -0.135), (0.045, -0.125), (0.085, 0.0), (0.085, 0.022), (0, 0.05)]
    ba = [(0.0, 4.150), (0.026, 4.152), (0.026, 4.235), (0.036, 4.240), (0.036, 4.310)] + karnies((0.040, 4.316), (0.078, 4.362), 3) + [(0.080, 4.382), (0.0, 4.400)] if s == 0 else [(0, 4.15), (0.03, 4.155), (0.036, 4.31), (0.08, 4.365), (0.08, 4.382), (0, 4.4)]
    k1 = [(0.0, 4.735)] + karnies((0.006, 4.737), (0.085, 4.815), 3) + [(0.090, 4.820), (0.090, 4.900), (0.105, 4.905)] + mulde((0.108, 4.907), (0.165, 4.955), 3) if s == 0 else [(0, 4.735), (0.09, 4.82), (0.09, 4.9), (0.165, 4.955)]
    k2 = [(0.165, 4.955), (0.385, 4.968), (0.385, 4.956), (0.398, 4.956), (0.398, 5.110)]
    k3 = [(0.398, 5.110), (0.408, 5.116)] + karnies((0.410, 5.118), (0.470, 5.185), 3) + [(0.475, 5.190), (0.475, 5.215), (0.40, 5.225)] if s == 0 else [(0.398, 5.11), (0.475, 5.19), (0.475, 5.215), (0.4, 5.225)]
    if s == 2:
        ring(n, STEIN, RING, [(0.07, -0.13), (0.07, 0.04)], f)
        ring(n, STEIN, RING, [(0.02, 4.15), (0.08, 4.36), (0, 4.4)], f)
        ring(n, STEIN, RING, [(0, 4.735), (0.10, 4.9), (0.165, 4.955)], f)
        ring(n, STEIN, RING, [(0.165, 4.955), (0.398, 4.962), (0.46, 5.215)], FD)
    else:
        for q, farbe in ((gl, st(0.55, 0.0)), (ba, f), (k1, f), (k2, FD), (k3, st(0.8, 0.0))):
            ring(n, STEIN, RING, q, farbe)
    # Halbrunde Zinkrinne vor der Traufe, an den Vorbauten unterbrochen
    a = [(0.475, 5.215), (0.500, 5.200), (0.545, 5.190), (0.590, 5.205), (0.620, 5.245), (0.628, 5.300), (0.628, 5.320), (0.600, 5.320), (0.560, 5.250)]
    if s:
        a = [a[i] for i in (0, 2, 5, 7)]
    if s == 2:
        a = [(0.46, 5.215), (0.62, 5.24), (0.62, 5.33)]
    for zug in rinnen():
        ring(n, ZINK, zug, a, st(0.4, 0.0), True)
        for i, k in ((0, 1), (-1, -2)):                      # Boden am freien Ende
            p, d = np.array(zug[i], float), np.array(zug[i], float) - np.array(zug[k], float)
            d = d / np.linalg.norm(d)
            q = np.array([-d[1], d[0]]) * (1 if i else -1)
            r = [v(p[0] + q[0] * e, y, p[1] + q[1] * e) for e, y in a[:7 if s == 0 else 3]]
            w = np.cross(r[1] - r[0], r[2] - r[0])
            n.vieleck(ZINK, r if w @ v(d[0], 0, d[1]) > 0 else r[::-1], st(0.4, 0.0))


KELLER = {"S": [XM - 8.78, XM - 6.33, XM + 6.33, XM + 8.78], "W": [2.62, B - 2.85], "O": [2.95], "R": [7.28, 9.62, 11.96], "N": [16.30], "H": [2.50, 4.98, 15.25, 18.60]}      # Achsen der Kellerfenster je Wand


def sockel(n, s):
    """Steinsockel, an Kellerfenstern, Treppe und Vorbau unterbrochen"""
    pr = lambda y: [(0.075, UNTEN), (0.075, y - 0.17)] + (karnies((0.075, y - 0.165), (0.035, y - 0.08), 3) + [(0.035, y - 0.065)] + mulde((0.035, y - 0.06), (0.0, y), 3) if s == 0 else [(0.0, y)])          # noqa: E731
    g = 0.43 + 0.12
    zug, zuege = [], []
    for R, x0, x1, l in ((RW, 0, B, [(x - g, x + g) for x in KELLER["W"]] + [(WM - 4.0, WM + 4.0)]), (RS, 0, L, [(x - g, x + g) for x in KELLER["S"]] + [(XM - 4.5, XM + 4.5)]), (RO, 0, OST[0], [(x - g, x + g) for x in KELLER["O"]]),
                         (ROR, OST[0], OST[1], [(x - g, x + g) for x in KELLER["R"]]), (RO, OST[1], B, [(x - g, x + g) for x in KELLER["N"]]), (RN, 0, L, [(x - g, x + g) for x in KELLER["H"]])):
        p = lambda x, R=R: tuple(R.p(x, 0)[[0, 2]])          # noqa: E731
        if not zug or np.hypot(*(np.array(zug[-1]) - p(x0))) > 1e-6:
            zug.append(p(x0))
        for a, b in sorted(l):
            zuege.append(zug + [p(a)])
            zug = [p(b)]
        zug.append(p(x1))
    zuege[0] = zug[:-1] + zuege[0]                          # Anfang und Ende treffen sich an der Nordwestecke
    for q in zuege:
        ring(n, STEIN, q, pr(-1.39), st(0.62, 0.0), True)
    xs = [-4.01] + [d + e * g for d in (-2.54, 0, 2.54) for e in (-1, 1)] + [4.01]
    p = lambda x, t: tuple(RW.p(WM + x, 0, -t)[[0, 2]])      # noqa: E731
    for i in range(0, 8, 2):
        q = [p(xs[i], 0.84), p(xs[i + 1], 0.84)]
        q = [p(-4.01, 0)] + q if i == 0 else q + [p(4.01, 0)] if i == 6 else q
        ring(n, STEIN, q, pr(-1.88), st(0.72, 0.0), True)


def rinnen():
    a, b = XM - FW - 0.32, XM + FW + 0.32
    zn, zs = -B + WM - FWW - 0.32, -B + WM + FWW + 0.32
    return [[(0, zs), (0, 0), (a, 0)], [(b, 0), (L, 0), (L, -OST[0]), (L + OST[2], -OST[0]), (L + OST[2], -OST[1]), (L, -OST[1]), (L, -B), (0, -B), (0, zn)]]


def rohr(n, R, x, s, y1=5.18, y0=UNTEN, aus=0.55, von=0.10, mat=ZINK):
    """Fallrohr: Schwanenhals von der Rinne an die Wand, Schellen"""
    k = 8 if s == 0 else 5
    P = [R.p(x, y1, -aus), R.p(x, y1 - 0.10, -aus), R.p(x, y1 - 0.24, -aus * 0.72), R.p(x, y1 - 0.40, -aus * 0.36), R.p(x, y1 - 0.55, -von), R.p(x, y1 - 0.70, -von), R.p(x, y0, -von)]
    n.rohr(mat, P, 0.052, k, farbe=st(0.4, 0.0), enden=False)
    if s == 0:
        for y in (3.3, 1.6, -0.2, -1.2):
            n.rohr(mat, [R.p(x, y - 0.02, -von), R.p(x, y + 0.02, -von)], 0.062, k, farbe=st(0.4, 0.0))


def portikus(n, s):
    """Vorhalle zum Garten: Boden, Säulen, Pilaster, Gebälk mit Giebel, Kassettendecke"""
    steig, yl, c, hoch = giebel(n, RS, XM, FW, ZF, SPITZE, s)
    for i in range(4):
        x = XM + (i - 1.5) * 2.74
        saeule(n, (x, 0, 2.73), 4.19, s, SCHAFT)
        pilaster(n, RS, x, 4.185, s, STEIN)
    if s == 2:
        n.vieleck(STEIN, [RS.p(XM + a * FW, 4.19, -z) for a, z in ((-1, 0), (1, 0), (1, ZF), (-1, ZF))], st(0.4, 0, 0.45), None, -UP)
    else:
        decke(n, s)
    # Boden aus Sandsteinplatten, umlaufend dunkle Blockstufe
    w = 4.51
    n.vieleck(STEIN, [(XM - w, 0, 3.30), (XM + w, 0, 3.30), (XM + w, 0, 0), (XM - w, 0, 0)], st(0.62, 0.0), None, UP)
    dach_vorbau(n, RS, XM, FW, ZF, SPITZE, steig, -4.55, s)


def decke(n, s):
    """Drei Kassettenfelder zwischen den Balken, die Säulen und Pilaster verbinden"""
    bb, y = 0.185, 4.19
    z0, z1 = 0.12, ZF - 0.40                                # Kassetten zwischen Wandbalken und Architrav
    F_ = st(0.32, 0.0)
    xs = [XM + (i - 1.5) * 2.74 for i in range(4)]
    grenzen = [XM - FW] + [q for x in xs for q in (x - bb, x + bb)][1:-1] + [XM + FW]        # Balken, Feld, Balken und so fort
    oben = 4.74
    # Untersichten
    n.vieleck(STEIN, [(XM - FW, y, z1), (XM + FW, y, z1), (XM + FW, y, ZF), (XM - FW, y, ZF)][::-1], F_, None, -UP)
    n.vieleck(STEIN, [(XM - FW, y, 0), (XM + FW, y, 0), (XM + FW, y, z0), (XM - FW, y, z0)][::-1], F_, None, -UP)
    for x0, x1 in zip(grenzen[::2], grenzen[1::2]):
        n.vieleck(STEIN, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)][::-1], F_, None, -UP)
        if s == 0 and x1 - x0 < 0.5:
            Q = Rahmen(v(x0 + 0.05, 0, z0 + 0.1), v(1, 0, 0))
            Q.u, Q.a = v(1, 0, 0), -UP                      # Spiegelfeld unter dem Balken
            Q.p = lambda a, b, t=0.0, x0=x0: v(x0 + a, y + t, b)
            spiegel(n, STEIN, Q, 0.06, x1 - x0 - 0.06, z0 + 0.12, z1 - 0.12, 0.02, 0.014, 0.0, F_)
    for x0, x1 in zip(grenzen[1::2], grenzen[2::2]):
        ringp = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        # Balkenseite, Zahnschnitt, Kehle, Rahmen, Spiegel. Einzug nach innen
        pr = [(0.0, 4.19), (0.0, 4.300), (0.010, 4.304), (0.010, 4.395)] + mulde((0.014, 4.40), (0.050, 4.430), 2) + [(0.052, 4.436), (0.052, 4.500), (0.100, 4.506)] + mulde((0.102, 4.508), (0.170, 4.575), 3) + [(0.180, 4.578), (0.180, 4.600), (0.330, 4.600), (0.330, 4.625), (0.350, 4.640), (0.350, oben)]
        if s:
            pr = [(0, 4.19), (0.01, 4.395), (0.052, 4.436), (0.052, 4.5), (0.18, 4.578), (0.18, 4.6), (0.33, 4.6), (0.35, oben)]
        G = []
        for a, h in pr:
            G.append([(x0 + a, h, z0 + a), (x1 - a, h, z0 + a), (x1 - a, h, z1 - a), (x0 + a, h, z1 - a), (x0 + a, h, z0 + a)])
        m = v((x0 + x1) / 2, 4.0, (z0 + z1) / 2)
        G = np.array(G)
        gitter(n, STEIN, G, F_, False, 28.0, aussen=2 * (G[1:, 1:] + G[:-1, :-1]) / 2 - m)
        a = 0.35
        n.vieleck("Putz#d3bbae", [(x0 + a, oben, z0 + a), (x0 + a, oben, z1 - a), (x1 - a, oben, z1 - a), (x1 - a, oben, z0 + a)][::-1], st(0.2, 0.0), None, -UP)
        if s == 0:
            d = 0.052
            e = [v(x0 + d, 4.440, z0 + d), v(x1 - d, 4.440, z0 + d), v(x1 - d, 4.440, z1 - d), v(x0 + d, 4.440, z1 - d)]
            for i, q in enumerate((v(0, 0, 1), v(-1, 0, 0), v(0, 0, -1), v(1, 0, 0))):
                p0, p1 = e[i], e[(i + 1) % 4]
                zahnschnitt(n, STEIN, p1, p0, q, 0.056, 0.042, 0.030, 0.040, F_)
            Q = Rahmen(m, v(1, 0, 0))
            Q.p = lambda x, y_, t=0.0, m=m: v(m[0] + x, oben + t, m[2] + y_)
            Q.a = -UP
            Q.u = v(1, 0, 0)
            for i in range(10):                             # Blattkranz der Leuchte
                w = TAU * i / 10
                d_, q_ = v(math.cos(w), 0, math.sin(w)), v(-math.sin(w), 0, math.cos(w))
                ellips(n, STEIN, v(m[0], oben, m[2]) + d_ * 0.17, d_ * 0.10, q_ * 0.045, -UP * 0.030, 6, 3, True, F_)
            drehk(n, STEIN, (m[0], oben - 0.17, m[2]), [(0.0, 0.0), (0.022, 0.012), (0.026, 0.03), (0.012, 0.05), (0.012, 0.11), (0.05, 0.14), (0.055, 0.17)], 8, farbe=F_)


def dach_vorbau(n, R, x, fw, zf, spitze, steig, innen, s):
    """Satteldach eines Vorbaus bis in das Hauptdach, dazu Seitentraufe. innen: Tiefe (negativ, hinter der Wand), an der der First das Hauptdach trifft"""
    w, y = fw + 0.44, spitze + 0.005
    yt = y - steig * w
    v0 = zf + 0.40
    f = st(0.4, 1.0)
    # an der Traufe trifft der Vorbau das Hauptdach weiter vorn als am First
    zt = -((yt - TRAUFE) / NEIG - UE)
    for sg in (-1, 1):
        a, b = R.p(x + sg * w, yt, -v0), R.p(x + sg * w, yt, -min(zt, UE))
        c, d = R.p(x, y, -innen), R.p(x, y, -v0)
        q = [d, a, b, c] if sg < 0 else [a, d, c, b]
        nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
        if nn[1] < 0:
            q, nn = q[::-1], -nn
        n.vieleck(SCHIEFER, q, f, None, nn)
        if s < 2:                                           # Blechstreifen am Ortgang
            e = [R.p(x + sg * (w + 0.01), yt + 0.012, -v0 - 0.045), R.p(x, y + 0.016, -v0 - 0.045), R.p(x, y + 0.016, -v0 + 0.20), R.p(x + sg * (w + 0.01), yt + 0.012, -v0 + 0.20)]
            nn = np.cross(e[1] - e[0], e[2] - e[0])
            n.vieleck(ZINK, e if nn[1] > 0 else e[::-1], st(0.5, 0.0))
            n.rohr(ZINK, [R.p(x + sg * w, yt - 0.03, -UE), R.p(x + sg * w, yt - 0.03, -v0 + 0.05)], 0.055, 6 if s == 0 else 4, farbe=st(0.5, 0.0))
    if s < 2:
        n.rohr(ZINK, [R.p(x, y + 0.01, -innen), R.p(x, y + 0.01, -v0 + 0.20)], 0.045, 6 if s == 0 else 4, farbe=st(0.5, 0.0))


def treppe(n, s):
    """Freitreppe aus dunkel verwitterten Blockstufen zwischen dreifach abgestuften Wangen"""
    k, d, h, w = TREPPE
    z0 = 3.30
    f = st(0.6, 0.0)
    if s < 2:
        for i in range(k + 1):
            y, za = -h * i, z0 + d * i
            # Blöcke mit versetzten Stoßfugen, leicht unterschiedlich gesetzt
            fug = [-w] + ([(-0.36 + 0.10 * math.sin(i * 2.4)) * w, (0.34 + 0.12 * math.sin(i * 1.7 + 1)) * w] if s == 0 else []) + [w]
            for j, (a, b) in enumerate(zip(fug[:-1], fug[1:])):
                dy = 0.004 * math.sin(i * 5.1 + j * 2.3) if s == 0 and i else 0
                g = 0.003 if s == 0 else 0
                pr = [(0.0, -h - 0.02), (0.0, -0.062), (0.026, -0.052), (0.036, -0.034), (0.034, -0.012), (0.022, 0.0), (-d - 0.04, 0.0)] if s == 0 else [(0.0, -h - 0.02), (0.03, -0.05), (0.03, 0.0), (-d - 0.04, 0.0)]
                G = np.array([[(XM + q, y + e + dy, za + t) for q in (a + g, b - g)] for t, e in pr])
                gitter(n, STUFE, G, st(0.55 + 0.12 * math.sin(i * 3.3 + j * 5), 0.0), False, 50, flip=1.0)
    else:
        G = np.array([[(XM + q, y, z) for q in (-w, w)] for y, z in ((-1.95, z0 + d * k + 0.02), (-1.82, z0 + d * k), (0, z0))])
        gitter(n, STUFE, G, f, False, 30)
    # Wangen
    for sg in (-1, 1):
        a, b = sorted((XM + sg * w, XM + sg * 4.51))
        zv = 0.0
        for i, (y, z) in enumerate(((0.0, 4.36), (-0.56, 5.66), (-1.11, 6.98))):
            um = [(a, zv - 0.02), (a, z), (b, z), (b, zv - 0.02)]
            if s == 2:
                _umlauf(n, PUTZ, RS, um, [(0, UNTEN), (0, y - 0.10)], st(0.45, 0.0))
                _umlauf(n, STUFE, RS, um, [(0.05, y - 0.11), (0.05, y), (-0.5, y)], st(0.45, 0.0))
                n.vieleck(STUFE, [(a, y, z - 0.2), (b, y, z - 0.2), (b, y, max(zv - 0.02, 0)), (a, y, max(zv - 0.02, 0))], st(0.4, 0.0), None, UP)
                zv = z
                continue
            _umlauf(n, PUTZ, RS, um, [(0, UNTEN), (0, y - 0.10)], st(0.45, 0.0))
            _umlauf(n, STEIN, RS, um, [(0.03, UNTEN), (0.03, -1.60), (0.0, -1.58)], st(0.75, 0.0))
            pr = [(0.0, y - 0.115), (0.045, y - 0.110), (0.062, y - 0.095), (0.062, y - 0.015), (0.052, y - 0.002), (0.02, y)] if s == 0 else [(0, y - 0.115), (0.062, y - 0.10), (0.062, y)]
            _umlauf(n, STUFE, RS, um, pr, st(0.45, 0.0))
            e = 0.02 if s == 0 else 0.062
            n.vieleck(STUFE, [(a - e, y, z + e), (b + e, y, z + e), (b + e, y, max(zv - 0.02, 0)), (a - e, y, max(zv - 0.02, 0))] if i else [(a - e, y + 0.001, z + e), (b + e, y + 0.001, z + e), (b + e, y + 0.001, 3.30), (a - e, y + 0.001, 3.30)], st(0.4, 0.0), None, UP)
            zv = z


def kuebel(n, s):
    """Blau glasierte Pflanzschalen auf den Wangen"""
    for sg in (-1, 1):
        for i, (y, z, r) in enumerate(((0.0, 3.92, 0.235), (-0.56, 5.18, 0.225), (-1.11, 6.42, 0.300))):
            o = (XM + sg * 4.115, y, z)
            pr = [(0.55, 0.0), (0.60, 0.05), (0.80, 0.30), (0.95, 0.70), (0.98, 0.92), (1.06, 0.95), (1.08, 1.02), (1.04, 1.06), (0.94, 1.05), (0.90, 0.92)]
            if s == 2:
                drehk(n, "Glatt#33477f", o, [(0.6 * r, 0.0), (1.05 * r, 0.98 * r), (0.0, 0.95 * r)], 5, farbe=st(0.2, 0.0), knick=50)
                continue
            drehk(n, "Glatt#33477f", o, [(r * a, r * 1.02 * b) for a, b in (pr if s == 0 else [pr[0], pr[3], pr[6], pr[9]])], 16 if s == 0 else 8, farbe=st(0.2, 0.0), knick=50)
            n.vieleck("Glatt#3a2d22", [(o[0] + 0.9 * r * math.cos(a), y + 0.94 * r, z - 0.9 * r * math.sin(a)) for a in np.arange(10) * TAU / 10], st(), None, UP)


def veranda(n, s):
    """Vorbau an der Prellerstraße: Säulen auf Postamenten, Balustrade, Giebel"""
    R = RW
    steig, yl, c, hoch = giebel(n, R, WM, FWW, ZW, SPITZE_W, s, alt=0.50, sims=0.34)
    xs = [WM + a for a in (-3.77, -1.305, 1.305, 3.77)]
    ys = 0.50
    v0 = 0.87                                              # Vorderkante des Unterbaus
    for x in xs:
        k = Netz()
        saeule(k, (0, 0, 0), 4.19 - ys, s, STEIN, ALT)
        p = R.p(x, ys, -0.575)
        n.fuege(k, None, p)
        block(n, STEIN, R, x - 0.315, x + 0.315, 0.44, ys, v0 + 0.02, st(0.7, 0.0)) if s < 2 else None
        pfosten(n, R, x - 0.27, x + 0.27, -0.27, 0.44, v0, 0.0, s)
    # Boden, Untersicht des Gebälks
    n.vieleck(STEIN, [R.p(WM - 4.04, -0.26, -v0), R.p(WM + 4.04, -0.26, -v0), R.p(WM + 4.04, -0.26, 0), R.p(WM - 4.04, -0.26, 0)], st(0.7, 0.0), None, UP)
    n.vieleck(STEIN, [R.p(WM - FWW, 4.19, 0), R.p(WM + FWW, 4.19, 0), R.p(WM + FWW, 4.19, -ZW), R.p(WM - FWW, 4.19, -ZW)], st(0.5, 0.0), None, -UP)
    # Balustrade zwischen den Postamenten und an den Schmalseiten
    for i, (a, b) in enumerate(zip([x + 0.27 for x in xs[:-1]], [x - 0.27 for x in xs[1:]])):
        for y0, y1, vor, mat in ((-0.27, -0.11, 0.80, STEIN), (0.33, 0.44, 0.82, ALT)):
            Q = Rahmen(R.p(0, 0, -(vor - 0.24)), R.u)
            block(n, mat, Q, a, b, y0, y1, 0.24, st(0.6, 0.0), fase=0.015 if s == 0 else 0, ohne="lr")
            if y1 > 0:
                n.vieleck(mat, [Q.p(a, y1, 0), Q.p(a, y1, -0.24), Q.p(b, y1, -0.24), Q.p(b, y1, 0)][::1], st(0.6, 0.0), None, UP)
                n.vieleck(mat, [Q.p(b, y0, 0), Q.p(a, y0, 0), Q.p(a, y1, 0), Q.p(b, y1, 0)], st(0.6, 0.0), None, -R.a)
                n.vieleck(mat, [Q.p(a, y0, 0), Q.p(b, y0, 0), Q.p(b, y0, -0.24), Q.p(a, y0, -0.24)], st(0.6, 0.0), None, -UP)
        k = 8 if i == 1 else 7
        for j in range(k):
            x = a + (b - a) * (j + 0.5) / k
            if s < 2:
                docke(n, R.p(x, 0, -0.69), -0.11, 0.33, 0.082, s)
            else:
                n.vieleck(ALT, [R.p(x - 0.07, -0.11, -0.70), R.p(x + 0.07, -0.11, -0.70), R.p(x + 0.07, 0.33, -0.70), R.p(x - 0.07, 0.33, -0.70)], st(0.6, 0.0), None, R.a)
    for sg in (-1, 1):
        a, b = sorted((WM + sg * 3.90, WM + sg * 4.02))
        block(n, STEIN, Rahmen(R.p(0, 0), R.u), a, b, -0.27, 0.44, 0.62, st(0.6, 0.0))
    # Unterbau: Gesims, Putzwand mit Kellerfenstern, Steinsockel
    um = [(WM - 4.04, 0), (WM - 4.04, v0), (WM + 4.04, v0), (WM + 4.04, 0)]
    pr = [(-0.02, -0.52)] + karnies((-0.015, -0.515), (0.035, -0.46), 3) + [(0.065, -0.455), (0.065, -0.375), (0.09, -0.365), (0.10, -0.33), (0.10, -0.29), (0.02, -0.262)] if s == 0 else [(-0.02, -0.52), (0.065, -0.455), (0.10, -0.33), (0.10, -0.29), (0.02, -0.262)]
    _umlauf(n, STEIN, R, um, pr, st(0.72, 0.0))
    # Fußplatten unter den Postamenten schließen an
    V = Rahmen(R.p(0, 0, -v0 + 0.03), R.u)
    l = [kellerfenster(n, V, WM + d, -1.91, -1.38, 0.43, s) for d in (-2.54, 0, 2.54)]
    wand(n, PUTZ, V, [(WM - 4.01, UNTEN), (WM + 4.01, UNTEN)], [(WM - 4.01, -0.50), (WM + 4.01, -0.50)], [o for o in l if o], st(0.45, 0.0))
    for sg in (-1, 1):
        q = [R.p(WM + sg * 4.01, y, -t) for t, y in ((0, UNTEN), (v0 - 0.03, UNTEN), (v0 - 0.03, -0.50), (0, -0.50))]
        n.vieleck(PUTZ, q if sg < 0 else q[::-1], st(0.45, 0.0), None, R.u * sg)
    dach_vorbau(n, R, WM, FWW, ZW, SPITZE_W, steig, -4.05, s)


def dach(n, s):
    """Walmdach mit Schiefer, Oberlicht, Attikageschoss, Gauben, Dachfenster, Schornstein"""
    x0, x1, z0, z1 = -UE, L + UE, -B - UE, UE
    a, b, c, d = DO
    yo = TRAUFE + NEIG * (a - x0)
    f = st(0.4, 1.0)
    A = [v(x0, TRAUFE, z1), v(x1, TRAUFE, z1), v(x1, TRAUFE, z0), v(x0, TRAUFE, z0)]
    I = [v(a, yo, d), v(b, yo, d), v(b, yo, c), v(a, yo, c)]
    for i in range(4):
        j = (i + 1) % 4
        n.vieleck(SCHIEFER, [A[i], A[j], I[j], I[i]], f)
        if s < 2:                                           # Grate in Schiefer, Traufblech
            n.rohr("Schiefergrat", [A[i], I[i]], 0.05, 5 if s == 0 else 3, farbe=st(0.4, 0.0), enden=False)
    # Flaches Dach mit dünner Blechkante, darauf zurückgesetzt der Kranz mit dem Glaswalm
    ya, yg = yo + 0.075, 8.43
    dk = "Glatt#3f4549"
    ring(n, ZINK, [(a, c), (a, d), (b, d), (b, c)], [(0.0, yo - 0.02), (0.11, yo - 0.015), (0.11, ya)] if s < 2 else [(0.0, yo - 0.05), (0.10, ya)], st(0.4, 0.0))
    n.vieleck(dk, [v(a - 0.11, ya, d + 0.11), v(b + 0.11, ya, d + 0.11), v(b + 0.11, ya, c - 0.11), v(a - 0.11, ya, c - 0.11)], st(0.4, 0.0), None, UP)
    e = 0.98
    ring(n, dk, [(a + e, c + e), (a + e, d - e), (b - e, d - e), (b - e, c + e)], [(0.10, ya), (0.10, yg - 0.10), (0.06, yg)], st(0.4, 0.0))
    g = [v(a + e, yg, d - e), v(b - e, yg, d - e), v(b - e, yg, c + e), v(a + e, yg, c + e)]
    zm, r = (c + d) / 2, (d - c) / 2 - e
    yf = 9.47
    fa, fb = v(a + e + r, yf, zm), v(b - e - r, yf, zm)
    for q in ([g[0], g[1], fb, fa], [g[1], g[2], fb], [g[2], g[3], fa, fb], [g[3], g[0], fa]):
        n.vieleck("Oberlichtglas", q, (1, 0, 0.2, 1))
    if s < 2:
        spr = lambda p, q, r_=0.024: n.stab("Glatt#7e8f8c", p + UP * 0.018, q + UP * 0.018, kasten_profil(0.045, 0.05), farbe=st(0.2, 0.0), enden=False)          # noqa: E731
        spr(fa, fb)
        for p, q in ((g[0], fa), (g[3], fa), (g[1], fb), (g[2], fb)):
            spr(p, q)
        if s == 0:
            k = 11
            for i in range(1, k):
                x = g[0][0] + (g[1][0] - g[0][0]) * i / k
                for z_, vz in ((d - e, 1), (c + e, -1)):
                    t = min(1.0, (x - g[0][0]) / r, (g[1][0] - x) / r)
                    spr(v(x, yg, z_), v(x, yg + (yf - yg) * t, z_ + (zm - z_) * t))
            for i in range(1, 6):
                z_ = d - e + (c + e - d + e) * i / 6
                t = 1 - abs(z_ - zm) / r
                spr(v(a + e, yg, z_), v(a + e + r * t, yg + (yf - yg) * t, z_))
                spr(v(b - e, yg, z_), v(b - e - r * t, yg + (yf - yg) * t, z_))
        ring(n, "Glatt#7e8f8c", [(a + e, c + e), (a + e, d - e), (b - e, d - e), (b - e, c + e)], [(0.03, yg - 0.02), (0.03, yg + 0.05), (-0.04, yg + 0.06)], st(0.2, 0.0))
    attika(n, s)
    gauben(n, s)
    dachfenster(n, s)
    # Schornstein aus dunkelroten Klinkern
    m = v(16.25, 0, -15.55)
    n.quader("KlinkerDunkel", m + UP * 8.05, (0.66, 3.1, 0.52), farbe=st(0.55, 1.0), ohne=("-y",))
    if s < 2:
        n.quader("KlinkerDunkel", m + UP * 9.52, (0.76, 0.12, 0.62), farbe=st(0.7, 1.0))
        n.quader("Glatt#5b5a57", m + UP * 9.61, (0.70, 0.06, 0.56), farbe=st())
        ring(n, ZINK, [(m[0] - 0.33, m[2] - 0.26), (m[0] - 0.33, m[2] + 0.26), (m[0] + 0.33, m[2] + 0.26), (m[0] + 0.33, m[2] - 0.26)], [(0.12, 6.75), (0.012, 7.25)], st(0.4, 0.0))


def dachhoehe(x, z):
    """Höhe des Hauptdachs"""
    return TRAUFE + NEIG * min(x + UE, L + UE - x, z + B + UE, UE - z)


def attika(n, s):
    """Attikageschoss über dem Ostrisalit: Putzwände mit drei Fenstern, eigenes Gesims, Blechdach, Vasen"""
    P = st(0.35, 0.0)
    z0, z1, xa = OST[0] + 0.06, OST[1] - 0.06, L + OST[2] - 0.05
    R = Rahmen((xa, 0), (0, -1))
    l = []
    for x in (7.28, 9.62, 11.96):
        l.append(schlichtfenster(n, R, x, s, 0.31, 5.52, 6.84, None, 0.095, OHNE[3]))
    wand(n, PUTZ, R, [(z0, 5.1), (z1, 5.1)], [(z0, 7.16), (z1, 7.16)], [o for o in l if o], P)
    xi = 16.35
    for z, nn in ((-z0, 1), (-z1, -1)):
        q = [v(xi, 7.16, z), v(xi, dachhoehe(xi, z) - 0.05, z), v(xa, 5.1, z), v(xa, 7.16, z)]
        n.vieleck(PUTZ, q if nn > 0 else q[::-1], P, None, v(0, 0, nn))
    zug = [(xi - 1.0, -z0), (xa, -z0), (xa, -z1), (xi - 1.0, -z1)]
    pr = [(0.0, 7.08), (0.03, 7.085), (0.03, 7.15)] + karnies((0.034, 7.155), (0.10, 7.215), 3) + [(0.24, 7.225), (0.24, 7.32)] + karnies((0.25, 7.325), (0.30, 7.38), 2) + [(0.30, 7.40), (0.05, 7.42)] if s == 0 else [(0, 7.08), (0.10, 7.215), (0.24, 7.225), (0.24, 7.32), (0.30, 7.38), (0.05, 7.42)] if s == 1 else [(0, 7.08), (0.24, 7.23), (0.30, 7.40), (0, 7.42)]
    ring(n, STEIN, zug, pr, st(0.55, 0.0), True)
    # Blechdach, fast eben; es trifft die Ostseite des Walmdachs entlang der Grate
    f = st(0.35, 0.0)
    ya = 7.42
    xr, y1 = xa + 0.33, dachhoehe(14.95, -9)
    k = lambda z: L + UE - (UE - z) if z > -9 else L + UE - (z + B + UE)          # noqa: E731
    zs, zn = -z0 + 0.33, -z1 - 0.33
    ys = ya + 0.10
    n.vieleck(BLECH, [(xr, ya, zs), (xr, ya, zn), (16.0, ys, zn), (16.0, ys, zs)], f, None, eins(np.cross(v(0, 0, zn - zs), v(16.0 - xr, ys - ya, 0))))
    n.vieleck(BLECH, [(16.0, ys, zs), (16.0, ys, zn), (14.93, y1 + 0.02, DO[2]), (14.93, y1 + 0.02, DO[3])], f, None, eins(v(0.3, 1, 0)))
    for z, vz in ((zs, 1), (zn, -1)):                       # Rand über dem Walmdach
        q = [v(16.0, ys, z), v(16.0, dachhoehe(16.0, z) - 0.1, z), v(xr - 0.3, ya - 0.1, z), v(xr, ya, z)]
        n.vieleck(BLECH, q if vz > 0 else q[::-1], f, None, v(0, 0, vz))
    ring(n, ZINK, [(16.0, -z0), (xa, -z0), (xa, -z1), (16.0, -z1)], [(0.30, 7.34), (0.36, 7.33), (0.41, 7.37), (0.42, 7.44), (0.33, 7.43)] if s == 0 else [(0.30, 7.34), (0.42, 7.36), (0.42, 7.44), (0.33, 7.43)], st(0.4, 0.0), True)
    if s < 2:
        rohr(n, Rahmen((xa, 0), (0, -1)), z0 + 0.10, s, 7.33, 5.30, 0.34, 0.08)
    for z in (-z0 - 0.02, -z1 + 0.02):
        vase(n, v(xa - 0.16, 7.42, z), s)
    rolle(n, v(xa - 0.12, 7.42, -(z0 + z1) / 2), s)


def vase(n, o, s):
    """Sandsteinvase auf Sockel: Fuß, bauchiger Körper mit Blattkranz, Deckel mit Knauf"""
    f = st(0.8, 0.0)
    k = 0.23
    n.quader(ALT, o + UP * 0.09, (2 * k + 0.08, 0.18, 2 * k + 0.08), farbe=f, ohne=("-y",))
    n.quader(ALT, o + UP * 0.21, (2 * k - 0.06, 0.08, 2 * k - 0.06), farbe=f, ohne=("-y",))
    pr = [(0.13, 0.25), (0.13, 0.28), (0.07, 0.32), (0.055, 0.37), (0.075, 0.41), (0.15, 0.48), (0.205, 0.58), (0.215, 0.68), (0.19, 0.76), (0.15, 0.80), (0.155, 0.83), (0.185, 0.845), (0.185, 0.87), (0.13, 0.90), (0.10, 0.95), (0.05, 0.98), (0.045, 1.00), (0.065, 1.03), (0.06, 1.07), (0.0, 1.10)]
    if s:
        pr = [pr[i] for i in ((0, 3, 6, 7, 9, 11, 14, 17, 19) if s == 1 else (0, 3, 7, 11, 19))]
    drehk(n, ALT, o, pr, (18, 9, 5)[s], farbe=f, knick=50)
    if s == 0:
        for i in range(10):
            a = TAU * i / 10
            d = v(math.cos(a), 0, math.sin(a))
            akanthus(n, ALT, o + d * 0.10 + UP * 0.43, v(-d[2], 0, d[0]), UP + d * 0.75, d, 0.22, 0.11, 0.05, 2, 0.008, 5, 5, f, False)


def rolle(n, o, s):
    """liegende Volute mitten auf der Ostseite der Attika"""
    if s == 2:
        return
    f = st(0.8, 0.0)
    for x, r in ((-0.20, 0.17), (0.22, 0.12)):
        R = Rahmen(o + v(0.10, 0, 0) - v(0, 0, x) + UP * (r + 0.02), v(0, 0, -1))
        um = [(r * math.cos(a), r * math.sin(a)) for a in np.arange(12 if s == 0 else 6) * TAU / (12 if s == 0 else 6)]
        scheibe(n, ALT, R, um, 0.13, 0.26, f, hinten=True)
        if s == 0:
            ranke(n, ALT, R, spirale((0, 0), r - 0.012, 1.5, 1.6, 0.2, 14), np.linspace(0.016, 0.009, 14), 0.008, -0.13, 4, 1.0, f)
    n.quader(ALT, o + UP * 0.05, (0.26, 0.10, 0.62), farbe=f, ohne=("-y",))


def gauben(n, s):
    """Zwei Giebelgauben zum Hof mit Fenstern, Schieferwangen"""
    P = st(0.35, 0.0)
    for x in (L - 13.60, L - 7.90):                         # von der Nordostecke gezählt
        x = L - x
        zv, b, yt, yf = -B + 0.42, 1.02, 6.36, 7.18
        yu = dachhoehe(10, zv)
        R = Rahmen((x, zv), (-1, 0))
        o = eck(-0.44, 0.44, yu + 0.18, 6.30)
        fenster(n, R, o, 0.06, HOLZ, GLAS, (0.5,), (), 0.045, 0.05, s, 0.4, 0, 0, 1.2, 6.3, (0.5,))
        wand(n, "Glatt#8f8b81", R, [(-0.92, yu - 0.1), (0.92, yu - 0.1)], [(-0.92, yt - 0.02), (0, yf - 0.10), (0.92, yt - 0.02)], [o], P)
        if s == 0:
            for q in (-0.88, -0.52, 0.52, 0.88):            # Holzpfosten und Riegel
                block(n, HOLZ, R, q - 0.05, q + 0.05, yu, 6.36, 0.04, P)
            block(n, HOLZ, R, -0.94, 0.94, 6.30, 6.42, 0.05, P)
        for sg in (-1, 1):
            zi = -B - UE + (yt - TRAUFE) / NEIG
            q = [v(x + sg * 0.92, yu - 0.02, zv), v(x + sg * 0.92, yt, zv), v(x + sg * 0.92, yt, zi)]
            n.vieleck(SCHIEFER, q if sg < 0 else q[::-1], st(0.4, 1.0), None, v(sg, 0, 0))
            zf = -B - UE + (yf - TRAUFE) / NEIG
            yk = yt - 0.08
            zk = -B - UE + (yk - TRAUFE) / NEIG
            q = [v(x + sg * (b + 0.10), yk, zv - 0.28), v(x, yf, zv - 0.28), v(x, yf, zf), v(x + sg * (b + 0.10), yk, zk)]
            nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
            n.vieleck(SCHIEFER, q if nn[1] > 0 else q[::-1], st(0.4, 1.0))
            n.vieleck("Glatt#8f8b81", [q[1] - UP * 0.03, q[0] - UP * 0.03, q[3] - UP * 0.03, q[2] - UP * 0.03] if nn[1] > 0 else [q[0] - UP * 0.03, q[1] - UP * 0.03, q[2] - UP * 0.03, q[3] - UP * 0.03], P)
            if s < 2:                                      # Ortgangbrett
                n.stab(HOLZ, q[0] - UP * 0.05, q[1] - UP * 0.05, kasten_profil(0.05, 0.13), farbe=st(0.3, 0.0))


def dachfenster(n, s):
    """Liegende Dachfenster: je ein Paar neben dem Portikusdach, zwei Paare zur Prellerstraße, kleine Luken zum Hof"""
    def eins_(R, x, q, b, h):
        # R: Wandebene, q: waagerechter Abstand der Unterkante hinter der Traufe
        c = math.cos(math.atan(NEIG))
        p = lambda a, t, d=0.0: R.p(a, TRAUFE + NEIG * t + d / c, t - UE)          # noqa: E731
        t1 = q + h * c
        A = [p(x - b / 2, q, 0.09), p(x + b / 2, q, 0.09), p(x + b / 2, t1, 0.09), p(x - b / 2, t1, 0.09)]
        nn = eins(np.cross(A[1] - A[0], A[2] - A[0]))
        n.vieleck("Oberlichtglas", [a - nn * 0.012 for a in A], (1, 0, 0.2, 1), None, nn)
        if s == 2:
            return
        m = sum(A) / 4
        for i in range(4):
            j = (i + 1) % 4
            innen = [A[i] + eins(m - A[i]) * 0.10, A[j] + eins(m - A[j]) * 0.10]
            n.vieleck("Glatt#7e8f8c", [A[i], A[j], innen[1], innen[0]], st(0.2, 0.0), None, nn)
            n.vieleck("Glatt#7e8f8c", [A[i] - nn * 0.11, A[j] - nn * 0.11, A[j], A[i]], st(0.2, 0.0))
    for x in (5.24, 6.15, L - 6.15, L - 5.24):
        for q in (0.93, 2.13):
            eins_(RS, x, q, 0.78, 1.22)
    for x in (4.70, 5.61, 13.60, 14.51):
        for q in (1.30, 2.50):
            eins_(RW, x, q, 0.78, 1.22)
    for x in (3.2, 9.9, 16.0, 19.4) if s == 0 else ():
        eins_(RN, x, 1.30, 0.50, 0.60)


def rohre(n, s):
    if s == 2:
        return
    rohr(n, RO, OST[0] - 0.09, s)
    rohr(n, RN, 1.42, s)
    rohr(n, RN, L - 1.45, s)


def villa(s):
    n = Netz()
    waende(n, s)
    gesimse(n, s)
    portikus(n, s)
    treppe(n, s)
    kuebel(n, s)
    veranda(n, s)
    dach(n, s)
    rohre(n, s)
    bildwerk(n, s)
    return n


def kollision():
    """Schlichte Körper: Haus, Vorhalle mit Schräge statt Stufen, Wangen, Säulen"""
    n = Netz()
    f = (1, 0, 0, 1)
    k = lambda x0, x1, y0, y1, z0, z1: n.quader("Kollision", ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), farbe=f)          # noqa: E731
    k(0, L, UNTEN, 5.3, -B, 0)
    k(L, L + OST[2], UNTEN, 7.3, -OST[1], -OST[0])
    k(XM - 4.51, XM + 4.51, UNTEN, 0, 0, 3.30)
    zt = 3.30 + TREPPE[0] * TREPPE[1]
    w = TREPPE[3]
    a = [v(XM - w, 0, 3.30), v(XM + w, 0, 3.30), v(XM + w, -1.95, zt + 0.28), v(XM - w, -1.95, zt + 0.28)]
    n.vieleck("Kollision", [a[3], a[2], a[1], a[0]], f)
    for sg in (-1, 1):
        x0, x1 = sorted((XM + sg * w, XM + sg * 4.51))
        for y, z0, z1 in ((0, 3.30, 4.36), (-0.56, 4.36, 5.66), (-1.11, 5.66, 6.98)):
            k(x0, x1, UNTEN, y, z0, z1)
    for i in range(4):
        x = XM + (i - 1.5) * 2.74
        k(x - 0.24, x + 0.24, 0, 4.19, 2.49, 2.97)
    k(XM - FW, XM + FW, 4.19, 5.2, 0, ZF)
    y0 = -B + WM
    k(-0.87, 0, UNTEN, 0.44, y0 - 4.04, y0 + 4.04)
    a, b, c, d = DO
    x0, x1, z0, z1 = -UE, L + UE, -B - UE, UE
    yo = TRAUFE + NEIG * (a - x0)
    A = [v(x0, TRAUFE, z1), v(x1, TRAUFE, z1), v(x1, TRAUFE, z0), v(x0, TRAUFE, z0)]
    I = [v(a, yo, d), v(b, yo, d), v(b, yo, c), v(a, yo, c)]
    for i in range(4):
        n.vieleck("Kollision", [A[i], A[(i + 1) % 4], I[(i + 1) % 4], I[i]], f)
    n.vieleck("Kollision", I, f)
    return n


def drehung():
    """Hausraster in Spielrichtung; der Nullpunkt bleibt die Südwestecke"""
    u = v(LAUF[0], 0, LAUF[1])
    return np.c_[u, UP, np.cross(u, UP)]


def welt(n):
    o = Netz()
    o.fuege(n, drehung())
    return o


def bildwerk(n, s):
    """Krönungen und Greifen auf den beiden Giebeln, jeder Greif auf einem Zinksockel"""
    B_ = bauteile.BILDWERK
    for R, w, x, zf, fw, sp, ab, y in ((RS, "S", XM, ZF, FW, SPITZE, 3.80, 5.89), (RW, "W", WM, ZW, FWW, SPITZE_W, 3.31, 5.70)):
        B_.giebelkrone(n, R, w, x, sp - 0.215, -zf - 0.02, s, *((0.42, GEBAELK, "IlgenRelief") if w == "S" else (0.6, "Altstein#3b3834", "IlgenSchwarz")))
        tz = -zf + 0.02
        steig = (sp - 5.215) / (fw + 0.44)
        dach = lambda d: sp - steig * d - 0.12          # noqa: E731    knapp unter der Dachfläche des Giebels, d: Abstand von der Mitte
        for sg in (-1, 1):
            for aus, h, u, o in ((ab + (0.605 if w == "S" else 0.67), 0.30, y - 0.15, y), (ab + 0.555, 0.25, 0.0, y - 0.15))[:2 if s < 2 else 1]:
                Q = [((sp - 0.12 - o) / steig, o), (aus, o), (aus, max(u, dach(aus)))] + ([((sp - 0.12 - u) / steig, u)] if u > dach(aus) else [])
                V_, H_ = ([R.p(x + sg * d, yy, tz + t) for d, yy in Q] for t in (-h, h))
                n.vieleck(bw.ZINK, V_[::-1] if sg > 0 else V_, st(0.4, 0.0), None, R.a)
                n.vieleck(bw.ZINK, H_ if sg > 0 else H_[::-1], st(0.4, 0.0), None, -R.a)
                for i in range(len(Q) - 1):
                    q = [V_[i], V_[i + 1], H_[i + 1], H_[i]]
                    n.vieleck(bw.ZINK, q if sg > 0 else q[::-1], st(0.4, 0.0))
        B_.greifen(n, R, w, x, ab, y, tz, s)


def verwittern(n):
    """Schmutz sitzt, wo der Regen nicht hinkommt: Unterseiten, Kehlen, Kapitelle. In der Vorhalle ist der Stein geschützt und sauber"""
    for mat in (STEIN, GEBAELK, SCHAFT, ALT):
        l = n.teile.get(mat, [])
        for i, (P, N, U_, C_) in enumerate(l):
            C_ = C_.copy()
            halle = (np.abs(P[:, 0] - XM) < FW - 0.05) & (P[:, 1] > 0.02) & (P[:, 1] < 4.7) & (P[:, 2] > -0.1) & (P[:, 2] < ZF - 0.62)
            C_[:, 2] = np.clip(C_[:, 2] + (0.62 * (1 - C_[:, 0]) + 0.20 * np.clip(-N[:, 1], 0, 1)) * np.where(halle, 0.15, 1.0), 0, 1)
            l[i] = (P, N, U_, C_)


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", "ilgen")
    os.makedirs(ziel, exist_ok=True)
    kn = {}
    bauteile.BILDWERK = bw.Bildwerk(drehung())
    for s, nm in enumerate(("nah", "mittel", "fern")):
        n = villa(s)
        verdeckung(n, (24, 20, 16)[s], 2.2, ("GlasHaus", "Oberlichtglas"), fest=(PUTZ, "IlgenRelief", "IlgenReliefW", "IlgenGreif", "IlgenSchwarz"))
        verwittern(n)
        kn["ilgen_" + nm] = welt(n)
    kn["ilgen_kollision"] = welt(kollision())
    schreibe(os.path.join(ziel, "villa_ilgen.glb"), kn)
    bauteile.BILDWERK.schreiben(os.path.join(ziel, "relief.png"))


if __name__ == "__main__":
    main()
