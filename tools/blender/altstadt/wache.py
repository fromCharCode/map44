"""Altstädter Wache (Schinkelwache): ionischer Säulenvorbau zur Sophienstraße, zwei niedrige Flügel, Tempelgiebel nach allen vier Seiten.

Grundriss LoD2 und Plan von 1878, Höhen aus vier gelösten Fotos. Örtliches Netz: a läuft entlang der Schauseite von Süd nach Nord,
b steht senkrecht darauf und zeigt zum Schloss; der Nullpunkt liegt in der Mitte der Rückwand des Säulenvorbaus.
"""
import lmlib
from stadtlib import *
from terrassenlib import balken, schirm, tisch, kuebelbaum
from kanzleihaus import wandlaterne

OX, OZ, OY = 391.0, -295.6, 0.0
INFO = {"file": "wache.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 20.0, "zelle": 24.0, "boden": .4,
        "notes": "Altstädter Wache: Grundriss LoD2 und Plan von 1878, Höhen aus vier gelösten Fotos, Zustand mit Rampe von 2022."}
EA, EB = np.array([.59497344, -.80374536]), np.array([.80374536, .59497344])
M, BF, BR = 9.40, 4.40, -12.13                                     # Hauptbau: halbe Breite, Vorderkante, Rückwand
AW, WF, WR = 20.20, 3.38, -11.10                                   # Flügel
FUSS = -1.15                                                       # Mauerfuß unter dem Gelände
YA, YG = 8.10, 10.15                                               # Unterkante Architrav, Oberkante Geison
NEI, NEF = .215, .130                                              # Dachneigung Hauptbau, Flügel
FA_ = 6.82                                                         # Oberkante Geison der Flügel
SX = (-6.575, -3.945, -1.315, 1.315, 3.945, 6.575)                 # Säulenachsen
SB = 3.86
BM = (WF + WR) / 2                                                 # Firstlinie der Flügel
KW, KP, KG, KS = dict(age=.42, ash=1.0), dict(age=.30, ash=0), dict(age=.52, ash=0), dict(age=.50, ash=1.0)
KG2 = dict(age=.74, ash=0)                                         # Sima und Dachkanten: schwarz verwittert
ST = 'Stone'
rng = np.random.default_rng(1832)


def E(a, b):
    p = EA * a + EB * b
    return (float(p[0]), float(p[1]))


def H(a, b, y):
    x, z = E(a, b)
    return (x, y, z)


ANSICHTEN = {
    'foto40': ((415.8, 1.0, -277.8), (395.0, 6.4, -292.6), 41, (150, 42)), 'foto20': ((375.4, .6, -230.0), (388.5, 5.2, -296), 22, (170, 40)), 'foto17': ((326.7, 1.6, -334.8), (384.5, 5.6, -299.4), 26, (265, 35)),
    'foto16': ((380.6, .9, -360.7), (390.5, 5.0, -308), 31, (285, 40)), 'kapitell': ((402, 6.2, -284.5), (396.0, 7.9, -291.6), 42, (150, 42)), 'fenster': ((373, 2.2, -276.5), (377.5, 3.4, -286), 60, (190, 40)),
    'saxonia': ((409, 10.2, -282), (394.6, 11.2, -293.0), 17, (150, 45)), 'mars': ((366, 10.5, -310), (381.6, 11.2, -302.6), 17, (285, 40)), 'halle': ((398.5, 1.5, -296.5), (388.6, 3.6, -293.6), 80, (150, 35)),
    'rampe': ((393, 2.2, -272), (390.5, .6, -285.5), 56, (170, 40)), 'rueck': ((370, 1.7, -309), (383, 4.0, -300), 62, (270, 40)), 'luft': ((424, 38, -262), (391, 3, -296), 44, (150, 45)),
    'akro_v': ((410, 9.0, -278), (401.5, 10.4, -299.7), 9, (150, 45)), 'akro_l': ((410, 9.0, -278), (390.5, 10.4, -284.5), 9, (150, 45)), 'akro_s': ((372, 6, -262), (381.5, 7.2, -276.6), 9, (190, 45)),
    'cafe': ((391, 1.7, -331), (391.5, 2.6, -311), 62, (290, 40)), 'eck': ((371, 3.0, -272), (378.5, 7.6, -281), 40, (190, 40)),
}
# Wände, von außen gesehen links nach rechts
VS, VN = Wand([E(-AW, WF), E(-M, WF)]), Wand([E(M, WF), E(AW, WF)])
SE_, NE_ = Wand([E(-AW, WR), E(-AW, WF)]), Wand([E(AW, WF), E(AW, WR)])
RN, RS = Wand([E(AW, WR), E(M, WR)]), Wand([E(-M, WR), E(-AW, WR)])
HR = Wand([E(M, BR), E(-M, BR)])
HV = Wand([E(-M, BF), E(M, BF)])
HN, HS = Wand([E(M, BF), E(M, BR)]), Wand([E(-M, BR), E(-M, BF)])
PR = Wand([E(-M + .90, -.06), E(M - .90, -.06)])                   # Rückwand der Säulenhalle
PL, PN = Wand([E(-M + .90, BF), E(-M + .90, -.06)]), Wand([E(M - .90, -.06), E(M - .90, BF)])
RING = [E(-M, BF), E(M, BF), E(M, BR), E(-M, BR)]


# ---------------------------------------------------------------- gereihter Schmuck
def reihe(g, w, s0, s1, y0, y1, teilung, form, mat=ST, d=0.0, enden=.5, lehne=0.0, **k):
    """kleine Zierform (V in Teilungsbreiten, Meter hoch, Meter tief; F) entlang einer Geraden von (s0, y0) nach (s1, y1) wiederholen"""
    V, F = form
    V = V + np.stack([V[:, 0] * 0, V[:, 1] * 0, V[:, 1] * lehne], 1)      # lehne: Vorneigung einer Sima
    L = math.hypot(s1 - s0, y1 - y0)
    n = max(1, int(round(L / teilung)))
    t, st = np.array([s1 - s0, y1 - y0]) / L, L / n
    o = (np.arange(n) + enden) * st
    S = s0 + t[0] * (o[:, None] + V[:, 0] * st) - t[1] * V[:, 1]
    Y = y0 + t[1] * (o[:, None] + V[:, 0] * st) + t[0] * V[:, 1]
    D = np.repeat(d + V[None, :, 2], n, 0)
    W = np.stack([V[:, 0] * st, V[:, 1], V[:, 2]], 1)
    Q = W[F]
    N = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
    N = N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
    kehr = N[:, 2] < 0
    Q[kehr] = Q[kehr][:, ::-1]
    N[kehr] *= -1
    f = F.copy()
    f[kehr] = f[kehr][:, ::-1]
    S, Y, D = S[:, f].reshape(-1), Y[:, f].reshape(-1), D[:, f].reshape(-1)
    nn = np.repeat(N, 3, 0)
    nn = np.stack([nn[:, 0] * t[0] - nn[:, 1] * t[1], nn[:, 0] * t[1] + nn[:, 1] * t[0], nn[:, 2]], 1)
    P, N3 = w.map(S, Y, D, np.tile(nn, (n, 1)))
    vor, g.grp = g.grp, 'nah'
    g.add(mat, P, N3, np.stack([S, Y], -1), np.arange(len(S)).reshape(-1, 3), **k)
    g.grp = vor


def _facher(blatt):
    """Form aus Blättern (Fuß x, y, Winkel, Länge, Breite, Dicke): je Blatt ein flacher Rücken aus vier Dreiecken"""
    V, F = [], []
    for x, y, a, l, b, h in blatt:
        r = np.array([math.sin(a), math.cos(a)])
        q = np.array([r[1], -r[0]])
        o = np.array([x, y])
        i = len(V)
        for u, v, z in ((0, 0, 0), (.62, -.5, 0), (1, 0, 0), (.62, .5, 0), (.58, 0, h)):
            p = o + r * u * l + q * v * b
            V.append((p[0], p[1], z))
        F += [(i, i + 1, i + 4), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 4), (i + 3, i, i + 4)]
    return V, F


def ei(h, tief, unten=.0):
    """Eierstab: ein Ei mit Schale und Pfeil je Teilung"""
    V = [(-.36, h, 0), (.36, h, 0), (.26, h * .38, 0), (0, h * .06, 0), (-.26, h * .38, 0), (0, h * .66, tief), (.40, h, 0), (.60, h, 0), (.50, h * .02, 0), (.50, h * .55, tief * .7)]
    F = [(0, 5, 1), (1, 5, 2), (2, 5, 3), (3, 5, 4), (4, 5, 0), (6, 9, 7), (7, 9, 8), (8, 9, 6)]
    return np.array(V, float), np.array(F, int)


def palmettenband(h, st):
    """Palmette und Lotus im Wechsel, unten durch Spiralen verbunden; Teilung = ein Paar"""
    m = lambda x: x / st
    B = [(-.25, h * .24, w, h * (.70 - .20 * abs(w) ** 1.3), h * .15, h * .15) for w in np.linspace(-1.35, 1.35, 7)]
    B += [(.25, h * .16, w, h * l, h * .14, h * .14) for w, l in ((-.62, .74), (-.30, .72), (0, .70), (.30, .72), (.62, .74))]
    V, F = _facher([(x * st, y, w, l, b, z) for x, y, w, l, b, z in B])
    V = [(m(x), y, z) for x, y, z in V]
    for x in (-.40, -.10, .10, .40):
        i = len(V)
        r = h * .115
        for j in range(6):
            V.append((x + m(r * math.cos(j * math.pi / 3)), h * .15 + r * math.sin(j * math.pi / 3), 0))
        V.append((x, h * .15, h * .10))
        F += [(i + j, i + (j + 1) % 6, i + 6) for j in range(6)]
    return np.array(V, float), np.array(F, int)


def zahnschnitt(g, w, s0, s1, y0, y1, d0, d1, teilung, k, anteil=.62):
    n = max(1, int(round((s1 - s0) / teilung)))
    st = (s1 - s0) / n
    for i in range(n):
        c = s0 + st * (i + .5)
        g.box(w, c - st * anteil / 2, c + st * anteil / 2, y0, y1, d0, d1, ST, faces='flrb', **k)


# ---------------------------------------------------------------- Gebälk
def haupt_gebaelk(g):
    """dreifach gestufter Architrav, glatter Fries, Eierstäbe, Zahnschnitt und Hängeplatte rund um den Hauptbau"""
    k = dict(age=.36, ash=0)
    a, f = YA, YA + .76
    g.sweep(ST, RING, [(-.02, a), (.0, a), (.0, a + .17), (.022, a + .175), (.022, a + .37), (.044, a + .375), (.044, a + .59), (.06, a + .60), (.085, a + .66), (.13, a + .71), (.13, f), (0, f + .015)], closed=True, **k)
    g.sweep(ST, RING, [(0, f), (0, f + .58)], closed=True, age=.34, ash=0)
    e = f + .58
    g.sweep(ST, RING, [(0, e), (.02, e), (.05, e + .06), (.10, e + .13), (.11, e + .15), (.11, e + .37), (.24, e + .37), (.27, e + .42), (.33, e + .47), (.34, e + .50), (.74, e + .53), (.74, e + .505), (.79, e + .505), (.79, YG), (.0, YG + .05)], closed=True, **KG)
    for w in (HV, HR, HN, HS):
        zahnschnitt(g, w, -.24, w.L + .24, e + .165, e + .365, .11, .24, .215, dict(age=.40, ash=0))
        reihe(g, w, -.05, w.L + .05, e + .01, e + .01, .115, ei(.135, .035), d=.045, age=.55, ash=0)
        reihe(g, w, -.28, w.L + .28, e + .375, e + .375, .105, ei(.115, .030), d=.275, age=.50, ash=0)
        reihe(g, w, -.06, w.L + .06, f - .155, f - .155, .085, ei(.095, .022), d=.075, age=.45, ash=0)
    # Unterseite über den Säulen und innere Gebälkseite der Halle
    P = [H(-M + .9, BF - .02, a), H(M - .9, BF - .02, a), H(M - .9, SB - .40, a), H(-M + .9, SB - .40, a)]
    g.poly(ST, P, n=(0, -1, 0), age=.45, ash=0)
    wi = Wand([E(M - .9, SB - .40), E(-M + .9, SB - .40)])
    g.rect(wi, 0, wi.L, a, 8.75, 0, ST, age=.4, ash=0)


def schraeggesims(g, w, mitte, halb, y, neig, prof, innen, ein, k, eier=None, band=None):
    """ansteigendes Giebelgesims; Linie = Oberkante der Hängeplatte. eier = (h, tief, Lage), band = (h, Lage, d) für die Palmetten.
    innen = Gesimsteil an der Giebelwand, er taucht erst ab der Strecke ein aus der waagerechten Hängeplatte auf"""
    f = y + neig * halb
    g.sweep(ST, [(mitte - halb, y), (mitte, f), (mitte + halb, y)], prof, w=w, plane='v', caps=True, **k)
    c = math.cos(math.atan(neig))
    g.sweep(ST, [(mitte - halb + ein, y + neig * ein), (mitte, f), (mitte + halb - ein, y + neig * ein)], innen, w=w, plane='v', **k)
    for q in (-1, 1):
        A, B = (mitte - halb, y), (mitte, f)
        if q > 0:
            A, B = B, (mitte + halb, y)
        t = np.array([B[0] - A[0], B[1] - A[1]]) / math.hypot(B[0] - A[0], B[1] - A[1])
        n = np.array([-t[1], t[0]])
        if eier:
            h, ti, u, d = eier
            v = t * ein / c
            P, Q = np.array(A) + n * u + (v if q < 0 else 0), np.array(B) + n * u - (v if q > 0 else 0)
            reihe(g, w, P[0], Q[0], P[1], Q[1], .115, ei(h, ti), d=d, age=.6, ash=0)
        if band:
            h, u, d, st = band
            P, Q = np.array(A) + n * u, np.array(B) + n * u
            reihe(g, w, P[0], Q[0], P[1], Q[1], st, palmettenband(h, st), d=d, lehne=.36, age=.62, ash=0)


SIMA = [(.275, .55), (.275, .945), (.255, .95), (.225, .915), (.12, .885), (.045, .85), (.035, .82), (0, .82)]
PRG = SIMA + [(0, .80), (-.18, .80), (-.18, .765), (-.15, .75), (-.15, -.02)]
PRI = [(-.14, .17), (-.155, .155), (-.20, .10), (-.27, .045), (-.29, .03), (-.29, -.02)]


def haupt_giebel(g):
    L = M + .84
    for w, m in ((HV, M), (HR, M)):
        schraeggesims(g, w, m, L, YG, NEI, PRG, PRI, 1.45, KG, eier=(.13, .032, -.285, .055), band=(.20, .035, .850, .475))
        f = YG + NEI * L
        g.poly(ST, [(*[w.xz(m - M, 0)[0]], YG, w.xz(m - M, 0)[1]), (w.xz(m + M, 0)[0], YG, w.xz(m + M, 0)[1]), (w.xz(m, 0)[0], f - .20, w.xz(m, 0)[1])], n=(w.n[0][0], 0, w.n[0][1]), age=.40, ash=1.0)
    # Sima der Traufseiten
    for w in (HN, HS):
        g.sweep(ST, [(-.94, 0), (w.L + .94, 0)], [(.79, YG), (.82, YG), (.82, YG + .035), (.85, YG + .045), (.885, YG + .12), (.915, YG + .225), (.95, YG + .255), (.945, YG + .275), (.70, YG + .275)], w=w, caps=True, **KG2)
        reihe(g, w, -.94, w.L + .94, YG + .035, YG + .035, .475, palmettenband(.20, .475), d=.850, lehne=.33, age=.70, ash=0)
    # Bauplastik
    for w, nm in ((HV, 'wa_saxonia'), (HR, 'wa_mars')):
        x, z = w.xz(M, .02)
        g.fig(nm, x, YG + .04, z, w.yaw(M), 1.0)
        f = YG + NEI * L + .275
        x, z = w.xz(M, .28)
        # Sockel des Akroters sitzt auf dem First auf, unten der Dachneigung angepasst
        g.box(w, M - .70, M + .70, f - .20, f + .10, -.10, .70, ST, faces='flrtb', age=.62, ash=0)
        g.sweep(ST, [(M - .70, -.10), (M - .70, .70), (M + .70, .70), (M + .70, -.10)], [(0, f + .09), (0, f + .16), (.03, f + .17), (.03, f + .24), (-.02, f + .245)], w=w, **KG2)
        g.box(w, M - .70, M + .70, f + .10, f + .245, -.10, .70, ST, faces='tb', **KG2)
        g.fig('wa_akroter', x, f + .235, z, w.yaw(M), 1.08)
    for a in (-1, 1):
        for b, vorn in ((BF, 1), (BR, -1)):
            eckakroter(g, a * (M + .80), b + vorn * .80, a, vorn, YG + .30, 1.0)


def eckakroter(g, a, b, qa, qb, y, s):
    """gefaltete Palmette, Kante außen in der Gebäudeecke; die Hälften laufen zurück nach innen"""
    x, z = E(a, b)
    # lokale +x-Achse entlang der Schauseite nach innen, +z in die Tiefe: Gier so wählen, dass (+x, +z) auf (-qa·EA, -qb·EB) fällt
    X, Z = -qa * EA, -qb * EB
    if X[0] * Z[1] - X[1] * Z[0] < 0:
        X, Z = Z, X                                                   # Form ist zur Diagonale spiegelgleich
    g.fig('wa_eck', x, y, z, YAWP(X), s)


def YAWP(X):
    """Gier einer Figur, deren +x-Achse in Weltrichtung X zeigen soll"""
    e = Wand([(0, 0), (1, 0)])                                        # Wand mit Normale +z: Figurenblick -z zeigt nach außen
    return math.atan2(-X[1], X[0]) + YAW0


YAW0 = 0.0


def fluegel_gebaelk(g, q):
    """niedriges Gebälk des Flügels q = 1 Nord, -1 Süd: Kopfleiste, Fries, Zahnschnitt, Hängeplatte, Sima an den Traufen, Giebel an der Stirn"""
    P = [E(M, WF), E(AW, WF), E(AW, WR), E(M, WR)] if q > 0 else [E(-M, WR), E(-AW, WR), E(-AW, WF), E(-M, WF)]
    y = 5.97
    g.sweep(ST, P, [(0, y - .01), (.02, y), (.045, y + .035), (.045, y + .055), (0, y + .06)], **KP)
    g.sweep(ST, P, [(0, y + .05), (0, 6.33)], age=.40, ash=0)
    g.sweep(ST, P, [(0, 6.32), (.02, 6.325), (.06, 6.38), (.07, 6.395), (.07, 6.56), (.17, 6.56), (.20, 6.60), (.235, 6.625), (.52, 6.65), (.52, 6.632), (.56, 6.632), (.56, FA_), (0, FA_ + .04)], **KG)
    W = (VN, NE_, RN) if q > 0 else (RS, SE_, VS)
    for i, w in enumerate(W):
        a, b = (-.17 if i else 0), w.L + (.17 if i < 2 else 0)
        zahnschnitt(g, w, a, b, 6.405, 6.555, .07, .17, .170, dict(age=.42, ash=0))
    # Sima der beiden Traufen, Schräggesims der Stirn
    s = [(.56, FA_), (.58, FA_), (.60, FA_ + .03), (.625, FA_ + .10), (.655, FA_ + .17), (.655, FA_ + .20), (.42, FA_ + .20)]
    for w, a, b in ((W[0], 0 if q > 0 else -.62, W[0].L + (.62 if q > 0 else 0)), (W[2], -.62 if q > 0 else 0, W[2].L + (0 if q > 0 else .62))):
        g.sweep(ST, [(a, 0), (b, 0)], s, w=w, caps=True, **KG2)
    w, m = W[1], W[1].L / 2
    L = m + .60
    pr = [(.20, .38), (.20, .655), (.17, .655), (.10, .625), (.03, .60), (0, .58), (0, .565), (-.13, .565), (-.13, .54), (-.115, .53), (-.115, -.02)]
    pi = [(-.10, .12), (-.12, .09), (-.17, .03), (-.18, .02), (-.18, -.02)]
    schraeggesims(g, w, m, L, FA_, NEF, pr, pi, 1.7, KG, eier=(.075, .022, -.175, .035))
    f = FA_ + NEF * L
    A, B, C = _p(w, 0, FA_), _p(w, w.L, FA_), _p(w, m, f - .10)
    g.poly(ST, [A, B, C], n=(w.n[0][0], 0, w.n[0][1]), age=.45, ash=1.0)
    x, z = w.xz(m, .015)
    g.fig('wa_kranz', x, FA_ + .46, z, w.yaw(m), .84)
    x, z = w.xz(m, .36)
    g.box(w, m - .42, m + .42, f + .08, f + .24, .18, .54, ST, faces='flrtb', **KG2)
    g.fig('wa_palmette', x, f + .23, z, w.yaw(m), .92)
    for b, vorn in ((WF, 1), (WR, -1)):
        eckakroter(g, q * (AW + .55), b + vorn * .55, q, vorn, FA_ + .22, .80)


def _p(w, s, y, d=0.0):
    x, z = w.xz(s, d)
    return (x, y, z)


# ---------------------------------------------------------------- dreigeteilte Öffnungen
def pfosten(g, w, s, br, y0, y1, d0, d1, k=KP):
    """flacher Pfeiler mit Fuß und Kopfleiste"""
    g.box(w, s - br / 2, s + br / 2, y0, y1, d0, d1, ST, faces='flr', **k)
    P = [(s - br / 2, d0), (s - br / 2, d1), (s + br / 2, d1), (s + br / 2, d0)]
    g.sweep(ST, P, [(0, y1 - .14), (.012, y1 - .13), (.012, y1 - .105), (0, y1 - .10), (.0, y1 - .085), (.03, y1 - .05), (.035, y1)], w=w, **k)
    g.sweep(ST, P, [(.025, y0), (.025, y0 + .09), (.0, y0 + .12)], w=w, **k)


def oeffnung(g, w, s, B, yb, k0, k1, yt, b, mp, k=KP, tuer=None, raum=0, holz='FensterBraun', fas=.38, sims=False, ohr=.07, T=.34, unten=True):
    """Fenster aus vier Lichtern: Pfeiler, Zwischengebälk zwischen k0 und k1, Rahmen mit Ohren. b = Breite eines Lichts, mp = Mittelpfeiler.
    tuer = (Werkstoff, Breite, Höhe) ersetzt die unteren Lichter durch eine Tür mit Oberlicht"""
    o = Op(s, B, yb, yt)
    g.fenster(w, o, T, d=0, frame=None, mat=ST, glas=None, **k)
    x = (b + mp) / 2
    oben = [Op(s + q * x, b, k1 + .06, yt - .17) for q in (-1, 1)]
    if tuer:
        mat, tb, th = tuer
        unten_ = [Op(s, tb, yb, k0)]
    else:
        unten_ = [Op(s + q * x, b, yb + .05, k0) for q in (-1, 1)]
    g.panel(w, s - B / 2, s + B / 2, yb, (k0 + k1) / 2, unten_, d=-T, mat=ST, **k)
    g.panel(w, s - B / 2, s + B / 2, (k0 + k1) / 2, yt, oben, d=-T, mat=ST, **k)
    vor, g.raum = g.raum, raum
    for f in oben:
        g.fenster(w, f, .20, d=-T, frame=None, mat=ST, cols=2, rows=2, bar=.028, rahmen=.055, glas='GlasHaus', holz=holz, **k)
    if tuer:
        f = unten_[0]
        g.fenster(w, f, .24, d=-T, frame=None, mat=ST, glas=None, **k)
        ob = Op(s, tb, yb + th + .10, k0)
        g.fenster(w, ob, .0, d=-T - .20, frame=None, mat=ST, cols=4, rows=2, bar=.03, rahmen=.06, glas='GlasHaus', holz=mat, **k)
        g.box(w, s - tb / 2, s + tb / 2, yb + th, yb + th + .10, -T - .24, -T - .12, mat, faces='ftb', **N0)
        fluegeltuer(g, w, s, tb, yb, yb + th, -T - .20, mat)
    else:
        for f in unten_:
            h = f.y1 - f.y0
            g.fenster(w, f, .20, d=-T, frame=None, mat=ST, cols=2, rows=max(3, int(round(h / .58))), bar=.024, rahmen=.055, glas='GlasHaus', holz=holz, **k)
            y = f.y1 - h * .34                                        # Kämpfer des Fensterflügels
            g.box(w, f.a, f.b, y - .05, y + .05, -T - .19, -T - .10, holz, faces='ftb', **N0)
    g.raum = vor
    # Pfeiler stehen vor der inneren Ebene
    rand = (B - (2 * b + mp)) / 2
    for y0, y1, tt in ((yb, k0, tuer), (k1 + .06, yt - .17, None)):
        Q = [(-B / 2 + rand / 2, rand), (B / 2 - rand / 2, rand)] + ([] if tt else [(0, mp)])
        if tt:
            u = (B - tt[1]) / 2
            Q = [(-B / 2 + u / 2, u), (B / 2 - u / 2, u)]
        for u, br in Q:
            if br > .05:
                pfosten(g, w, s + u, br - .03, y0, y1, -T, -T + .055, k)
    # Zwischengebälk
    h = k1 - k0
    g.sweep(ST, [(s - B / 2, 0), (s + B / 2, 0)], [(-T, k0), (-T + .07, k0), (-T + .07, k0 + h * .30), (-T + .085, k0 + h * .31), (-T + .085, k0 + h * .56), (-T + .11, k0 + h * .60), (-T + .15, k0 + h * .72), (-T + .17, k0 + h * .76), (-T + .17, k0 + h * .86), (-T + .06, k0 + h * .92), (-T + .06, k1 + .06), (-T, k1 + .065)], w=w, **k)
    g.sweep(ST, [(s - B / 2, 0), (s + B / 2, 0)], [(-T, yt - .17), (-T + .07, yt - .17), (-T + .07, yt)], w=w, **k)
    # Rahmen mit zwei Bändern und Randleiste; oben mit Ohren
    a, c = s - B / 2, s + B / 2
    g.sweep(ST, [(a, yb), (a, yt), (c, yt), (c, yb)], [(fas, -.02), (fas, .075), (fas - .05, .085), (fas - .075, .060), (fas - .09, .050), (fas * .48, .050), (fas * .46, .034), (.012, .034), (0, .022), (0, -.02)], w=w, plane='v', caps=True, **k)
    if ohr:
        yo = yt - .52
        for q in (-1, 1):
            u0, u1 = sorted((s + q * (B / 2 + fas - .012), s + q * (B / 2 + fas + ohr)))
            g.box(w, u0, u1, yo, yt + fas, -.01, .075, ST, faces='flrtb', **k)
            m = s + q * (B / 2 + fas + ohr - .035)
            g.box(w, m - .035, m + .035, yo, yt + fas, .07, .088, ST, faces='flrtb', **k)
    if sims:
        y = yt + fas
        u = B / 2 + fas + ohr
        g.box(w, s - u + .02, s + u - .02, y, y + .10, 0, .06, ST, faces='flr', **k)
        g.sweep(ST, [(s - u, 0), (s - u, .06), (s + u, .06), (s + u, 0)], [(0, y + .09), (.03, y + .11), (.07, y + .16), (.08, y + .17), (.20, y + .185), (.20, y + .27), (.235, y + .30), (.25, y + .355), (.0, y + .40)], w=w, **KG2)
    if unten:
        return Op(s, B, yb, yt)
    return o


def fluegeltuer(g, w, s, br, y0, y1, d, mat, glas=True):
    """zweiflügelige Tür: unten Füllung, oben verglast mit Sprossen"""
    H_, b = y1 - y0, br / 2
    g.rect(w, s - b, s + b, y0, y1, d, mat, **N0)
    for q in (0, 1):
        a = s - b + b * q
        for y, z, art in ((y0 + .14, y0 + H_ * .30, 0), (y0 + H_ * .30 + .10, y1 - .14, 1)):
            R = [(a + .12, y), (a + .12, z), (a + b - .12, z), (a + b - .12, y)]
            g.sweep(mat, R, [(.0, d), (0, d + .045), (-.03, d + .045), (-.05, d + .012)], w=w, plane='v', closed=True, **N0)
            if art and glas:
                f = Op(a + b / 2, b - .32, y + .04, z - .04)
                g.between(w, f.ss(1), f.lo(f.ss(1)), f.hi(f.ss(1)), d + .012, 'GlasHaus', age=0, ash=0)
                g.box(w, a + b / 2 - .014, a + b / 2 + .014, y, z, d + .012, d + .035, mat, faces='flr', **N0)
                for i in range(1, 4):
                    u = y + (z - y) * i / 4
                    g.box(w, a + .16, a + b - .16, u - .014, u + .014, d + .012, d + .035, mat, faces='ftb', **N0)
    g.box(w, s - .035, s + .035, y0, y1, d, d + .07, mat, faces='flr', **N0)
    for q in (-.10, .10):
        g.box(w, s + q - .012, s + q + .012, y0 + .95, y0 + 1.35, d + .08, d + .105, 'Messing', faces='flrtb', **N0)


# ---------------------------------------------------------------- Sockel und Wände
SOCK = [(.20, FUSS), (.20, -.03), (.185, 0), (.20, .02), (.21, .06), (.20, .10), (.16, .13), (.13, .15), (.12, .19), (.09, .25), (.06, .30), (.055, .33), (0, .34)]


def sockel(g, w, s0, s1, luecken=(), k=KS):
    """profilierter Mauerfuß, an Türen und bodentiefen Fenstern unterbrochen: (von, bis, ganz)"""
    E_ = [s0]
    for a, b, tief in sorted(luecken):
        E_ += [a, b]
        g.sweep(ST, [(a, 0), (b, 0)], [(.20, FUSS), (.20, -.01), (0, 0)] if not tief else [(.0, FUSS), (.0, .0)], w=w, **k)
    E_.append(s1)
    for a, b in zip(E_[::2], E_[1::2]):
        g.sweep(ST, [(a, 0), (b, 0)], SOCK, w=w, caps=True, age=k['age'], ash=0)


def sockelzug(g, W, luecken, alt=.62):
    """Sockel und Brüstungsband über Eck um drei Wände W, unterbrochen an den Türen: luecken = {Wandnummer: [(von, bis)]}"""
    zug, zuege = [W[0].xz(0)], []
    for i, w in enumerate(W):
        for a, b in sorted(luecken.get(i, [])):
            zuege.append(zug + [w.xz(a)])
            zug = [w.xz(b)]
            g.sweep(ST, [(a, 0), (b, 0)], [(.0, FUSS), (.0, .0)], w=w, **KS)
        zug = zug + [w.xz(w.L)]
    zuege.append(zug)
    for z in zuege:
        g.sweep(ST, z, SOCK, caps=True, age=alt, ash=0)
        g.sweep(ST, z, [(.03, .33), (.03, 1.13), (.048, 1.14), (.048, 1.18), (0, 1.20)], caps=True, age=alt * .7, ash=0)


FX = (2.02, 5.27, 8.52)                                            # Fensterachsen der Flügel, vom Hauptbau aus
SX_ = (BM - 3.60, BM, BM + 3.60)                                   # Achsen der Stirnseiten (b)
FENSTER = dict(B=1.72, yb=1.20, k0=3.62, k1=4.29, yt=5.59, b=.60, mp=.22)
TUER = dict(B=2.00, yb=.0, k0=3.55, k1=4.29, yt=5.59, b=.60, mp=.42)


def wand_fluegel(g, w, achsen, k, raum, tueren={}):
    ops, lu = [], []
    for s in achsen:
        t = tueren.get(s)
        if t:
            ops.append(oeffnung(g, w, s, tuer=t, raum=raum, k=dict(KP, age=k['age'] * .7), fas=.40, T=.40, **TUER))
            lu.append((s - 1.42, s + 1.42, True))
        else:
            ops.append(oeffnung(g, w, s, raum=raum, k=dict(KP, age=k['age'] * .7), **FENSTER))
    T = [o for o in ops if o.y0 < .5]
    # Türen reichen unter die Fensterbank: Wand in senkrechte Abschnitte teilen
    grenz = [0.0]
    for o in sorted(ops, key=lambda o: o.c):
        if o in T:
            grenz += [o.a - .42, o.b + .42]
    grenz.append(w.L)
    for a, b in zip(grenz[:-1], grenz[1:]):
        if b - a > .01:
            lochwand(g, w, a, b, 0, 6.05, [o for o in ops if a < o.c < b], mat=ST, d=0, **k)
    return [(a, b) for a, b, _ in lu]


def fluegel(g):
    kv, ks, kr, kn = dict(age=.50, ash=1.0), dict(age=.66, ash=1.0), dict(age=.46, ash=1.0), dict(age=.44, ash=1.0)
    nord, sued = {}, {}
    sued[2] = wand_fluegel(g, VS, [VS.L - s for s in FX], kv, 0)
    nord[0] = wand_fluegel(g, VN, list(FX), kn, 4)
    sued[0] = wand_fluegel(g, RS, list(FX), kr, 0)
    m = RN.L - FX[0]
    nord[2] = wand_fluegel(g, RN, [RN.L - s for s in FX], dict(age=.52, ash=1.0), 4, {m: ('Tuer', 1.55, 2.62)})
    X = [b - WR for b in SX_]
    sued[1] = wand_fluegel(g, SE_, X, ks, 0, {X[1]: ('TuerDunkel', 1.60, 2.62)})
    X = [WF - b for b in SX_]
    nord[1] = wand_fluegel(g, NE_, X, kn, 4, {X[1]: ('Tuer', 1.60, 2.62)})
    sockelzug(g, (VN, NE_, RN), nord, .55)
    sockelzug(g, (RS, SE_, VS), sued, .64)
    for q in (-1, 1):
        fluegel_gebaelk(g, q)
        # Fallrohr in der Kehle zum Säulenvorbau
        rohr(g, HS if q < 0 else HN, HS.L - 1.12 if q < 0 else 1.12, -.6, 6.5, d=.08, r=.05, mat='RohrBraun')
        # Dach: zwei flache Blechbahnen, dem Giebel angeschlossen
        a0, a1, y = q * M, q * (AW + .50), FA_ + .16
        f = y + NEF * (WF - BM + .56)
        for b in (WF + .56, WR - .56):
            g.dach('ZinkDach', [H(a0, b, y), H(a1, b, y), H(a1, BM, f), H(a0, BM, f)], age=.42, ash=0)
        balken(g, H(a0, BM, f + .02), H(a1, BM, f + .02), .16, .07, 'Zink')


def antenkapitell(g, w, P, y1):
    """Kopf der Eckpfeiler: Palmettenband, Eierstab, Kehle und Deckplatte; P = Weg um den Pfeiler"""
    k = dict(age=.40, ash=0)
    g.sweep(ST, P, [(0, y1 - .58), (.018, y1 - .57), (.022, y1 - .545), (.006, y1 - .53), (.012, y1 - .30), (.030, y1 - .285), (.030, y1 - .265), (.045, y1 - .25), (.075, y1 - .17), (.08, y1 - .155), (.10, y1 - .14), (.135, y1 - .065), (.16, y1 - .055), (.16, y1)], w=w, **k)
    for (s0, d0), (s1, d1) in zip(P[:-1], P[1:]):
        if abs(s1 - s0) > .2:
            v = Wand([w.xz(s0, d0), w.xz(s1, d1)])
            n = max(2, round(v.L / .24))
            reihe(g, v, 0, v.L, y1 - .515, y1 - .515, v.L / n, palmettenband(.20, v.L / n), d=.010, age=.5, ash=0)
            reihe(g, v, 0, v.L, y1 - .245, y1 - .245, .075, ei(.075, .020), d=.055, age=.5, ash=0)
            reihe(g, v, 0, v.L, y1 - .135, y1 - .135, .055, ei(.06, .012), d=.115, age=.5, ash=0)


def eckpfeiler(g):
    """Pfeiler an den vier Ecken des Hauptbaus, vorn frei vor den Flügeln stehend"""
    k = dict(age=.36, ash=1.0)
    b_, v = .97, .05
    for w, s0, s1 in ((HV, 0, b_), (HV, w_l(HV) - b_, w_l(HV)), (HR, 0, b_), (HR, w_l(HR) - b_, w_l(HR))):
        links = s0 < 1
        vorn = w is HV
        t = BF - WF if vorn else WR - BR
        # Schaft mit Fuß; die Außenseite läuft bis zum Flügel zurück
        A, B = (s0 - v, -t - .02), (s1, 0)
        if links:
            P = [(s0 - v, -t - .02), (s0 - v, v), (s1, v), (s1, -.0 if not vorn else -.90)]
        else:
            P = [(s0, -.0 if not vorn else -.90), (s0, v), (s1 + v, v), (s1 + v, -t - .02)]
        g.sweep(ST, P, [(.17, FUSS), (.17, -.03), (.155, 0), (.17, .02), (.18, .06), (.17, .10), (.13, .13), (.10, .15), (.09, .19), (.06, .25), (.03, .30), (.0, .34)], w=w, age=.46, ash=0)
        g.sweep(ST, P, [(0, .33), (0, YA - .57)], w=w, smooth=False, **k)
        antenkapitell(g, w, P, YA)


def w_l(w):
    return float(w.L)


def hauptbau(g):
    # Rückseite: drei bodentiefe Fenster mit Gesims
    X = [HR.L / 2 + q * 5.08 for q in (-1, 0, 1)]
    gr = dict(B=2.78, yb=.02, k0=3.90, k1=4.55, yt=5.92, b=1.00, mp=.36, fas=.42, sims=True, ohr=.09, T=.36)
    k = dict(age=.44, ash=1.0)
    ops = [oeffnung(g, HR, s, raum=4, k=dict(KP, age=.32), **gr) for s in X]
    g.panel(HR, .90, HR.L - .90, 0, YA, ops, d=0, mat=ST, **k)
    sockel(g, HR, .90, HR.L - .90, [(s - 1.82, s + 1.82, False) for s in X], dict(KS, age=.5))
    # Längsseiten: nur über den Flügeldächern und in den Kehlen sichtbar
    for w, a, b in ((HN, BF - WF, BF - WR), (HS, WR - BR, WF - BR)):
        g.rect(w, 0, w.L, 6.6, YA, 0, ST, age=.42, ash=1.0)
    # Säulenhalle
    kh = dict(age=.24, ash=1.0)
    m = PR.L / 2
    tm = [oeffnung(g, PR, m + q * 5.08, raum=4, k=dict(KP, age=.22), tuer=('FensterBraun', 2.36, 3.0) if q == 0 else None, **gr) for q in (-1, 0, 1)]
    g.panel(PR, 0, PR.L, 0, 8.75, tm, d=0, mat=ST, **kh)
    for a, b in ((0, m - 5.08 - 1.82), (m - 5.08 + 1.82, m - 1.82), (m + 1.82, m + 5.08 - 1.82), (m + 5.08 + 1.82, PR.L)):
        g.sweep(ST, [(a, 0), (b, 0)], [(.06, 0), (.06, .22), (.04, .27), (0, .30)], w=PR, caps=True, age=.3, ash=0)
    for q in (-1, 1):
        wandlaterne(g, PR, m + q * 2.60, 4.15)
    for w in (PL, PN):
        s = (BF - 1.90) if w is PL else (1.90 + .06)
        o = Op(s, 1.10, 0, 2.78)
        g.fenster(w, o, .26, d=0, frame=[(.20, 0), (.20, .05), (.15, .06), (.08, .035), (.0, .02)], mat=ST, glas=None, age=.22, ash=0)
        g.raum = 2
        fluegeltuer(g, w, s, 1.10, 0, 2.78, -.24, 'FensterBraun')
        g.raum = 0
        g.panel(w, 0, w.L, 0, 8.75, [o], d=0, mat=ST, **kh)
        for a, b in ((.10, o.a - .22), (o.b + .22, w.L - .10)):
            g.sweep(ST, [(a, 0), (b, 0)], [(.05, 0), (.05, .22), (.03, .27), (0, .30)], w=w, age=.3, ash=0)
    # Decke mit Balken über jeder Säule
    P = [H(-M + .9, SB - .40, 8.75), H(M - .9, SB - .40, 8.75), H(M - .9, -.06, 8.75), H(-M + .9, -.06, 8.75)]
    g.poly(ST, P, n=(0, -1, 0), age=.30, ash=0)
    for a in SX:
        w = Wand([E(a - .24, SB - .38), E(a + .24, SB - .38)])
        A, B = E(a, SB - .42), E(a, -.06)
        for q in (-1, 1):
            u = Wand([E(a + q * .24, SB - .40), E(a + q * .24, -.06)][::q])
            g.rect(u, 0, u.L, 8.42, 8.75, 0, ST, age=.30, ash=0)
        g.poly(ST, [H(a - .24, SB - .40, 8.42), H(a + .24, SB - .40, 8.42), H(a + .24, -.06, 8.42), H(a - .24, -.06, 8.42)], n=(0, -1, 0), age=.30, ash=0)
    # Dach: dunkles Blech in Stehfalzbahnen
    y = YG + .23
    f = y + NEI * (M + .76)
    for q in (-1, 1):
        A = [H(q * (M + .76), BF + .56, y), H(q * (M + .76), BR - .56, y), H(0, BR - .56, f), H(0, BF + .56, f)]
        g.dach('RoofMetal', A, age=.50, ash=0)
        vor, g.grp = g.grp, 'nah'
        for b in np.arange(BR + .1, BF, .62):
            balken(g, H(q * (M + .74), b, y + .012), H(0, b, f + .012), .022, .034, 'Zink')
        g.grp = vor
    balken(g, H(0, BR - .54, f + .02), H(0, BF + .54, f + .02), .18, .08, 'Zink')


# ---------------------------------------------------------------- Säulen
def saeule(g, a):
    """kannelierte ionische Säule nach dem Vorbild des Erechtheions: Halsband mit Palmetten, Polster quer zur Front"""
    c = E(a, SB)
    w = Wand([E(a - 1, SB), E(a + 1, SB)])                             # s = 1 ist die Säulenmitte, d = 0 die Achse
    ru, ro = .43, .372
    k = dict(age=.40, ash=0)
    g.box(w, 1 - .62, 1 + .62, -.02, .085, -.62, .62, ST, faces='flrt', age=.80, ash=0)      # dunkle Plinthe
    B = [(.60, .08), (.615, .11), (.625, .155), (.61, .20), (.585, .225), (.545, .235), (.52, .25), (.505, .285), (.51, .325), (.525, .335), (.545, .345), (.56, .375), (.545, .41), (.515, .43), (.47, .44), (.455, .47), (ru, .52)]
    g.lathe(ST, c, B, 28, age=.55, ash=0)
    g.box(w, 1 - .62, 1 + .62, .0, .0, -.62, .62, ST, faces='t', **k)
    yh = YA - .62                                                      # Unterkante des Halsbands
    # Kanneluren: 24 Stege und Kehlen als Netz, oben und unten rund ausgerundet (Fernstufe: glatter Schaft)
    n = 24
    phi, tief = [], []
    for i in range(n):
        for u, t in ((0, 0), (.16, 0), (.30, .60), (.58, 1.0), (.86, .60)):
            phi.append((i + u) / n * 2 * math.pi)
            tief.append(t)
    phi, tief = np.array(phi + [2 * math.pi]), np.array(tief + [0.0])
    ys = np.array([.52, .60, .68, 1.6, 2.8, 4.0, 5.2, 6.3, yh - .14, yh - .06, yh])
    if lmlib.GROB:
        phi = np.linspace(0, 2 * math.pi, 9 if lmlib.FLACH else 13)
        tief, ys = np.full(len(phi), .5), ys[[0, 4, 7, 10]]
    r = ru - (ru - ro) * np.clip((ys - .52) / (yh - .52), 0, 1) ** 1.7
    ein = np.array([0, 1, 1, 0]) if lmlib.GROB else np.array([0, .72, 1, 1, 1, 1, 1, 1, 1, .70, 0])
    R = r[None] - .036 * tief[:, None] * ein[None]
    P, Y = np.meshgrid(phi, ys, indexing='ij')
    V = np.stack([c[0] + R * np.cos(P), Y, c[1] + R * np.sin(P)], -1)
    du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1)
    N = np.cross(dv, du)
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    N[(N[..., 0] * np.cos(P) + N[..., 2] * np.sin(P)) < 0] *= -1
    old, g.tr_ = g.uvs, getattr(g, 'tr_', 0) + 1
    g.grid(ST, V, N, np.stack([P * .42 + g.tr_ * 5.3, Y * .36 + g.tr_ * .7], -1), age=.48 + .10 * math.sin(a * 5), ash=0)
    # Halsband, Perlstab, Eierstab
    g.lathe(ST, c, [(ro, yh - .005), (ro + .022, yh + .01), (ro + .026, yh + .03), (ro + .010, yh + .048), (ro + .004, yh + .06), (ro + .016, yh + .255), (ro + .034, yh + .265), (ro + .036, yh + .29), (ro + .05, yh + .305), (ro + .10, yh + .375), (ro + .07, yh + .40)], 28, **k)
    vor, g.grp = g.grp, 'nah'
    Vp, Fp = palmettenband(.18, .30)
    zahl = 8
    U = np.concatenate([(Vp[:, 0] + i + .5) / zahl * 2 * math.pi for i in range(zahl)])
    Yy, Dd = np.tile(Vp[:, 1], zahl) + yh + .068, np.tile(Vp[:, 2], zahl)
    Rr = ro + .012 + Dd
    Q = np.stack([c[0] + Rr * np.cos(U), Yy, c[1] + Rr * np.sin(U)], 1)
    F = np.concatenate([Fp + i * len(Vp) for i in range(zahl)])
    T = Q[F]
    Nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    Nn /= np.maximum(1e-9, np.linalg.norm(Nn, axis=1, keepdims=True))
    au = T.mean(1) - np.array([c[0], 0, c[1]])
    kehr = (Nn[:, 0] * au[:, 0] + Nn[:, 2] * au[:, 2]) < 0
    T[kehr], Nn[kehr] = T[kehr][:, ::-1], -Nn[kehr]
    g.add(ST, T.reshape(-1, 3), np.repeat(Nn, 3, 0), T.reshape(-1, 3)[:, :2], np.arange(len(T) * 3).reshape(-1, 3), age=.5, ash=0)
    g.grp = vor
    # Kapitell: Schneckenpaare vorn und hinten, dazwischen die eingeschnürten Polster
    yo = YA - .07
    rv, xv, yv, t = .185, .385, yo - .155, .40
    for q in (-1, 1):
        # Polster als Drehkörper um eine Achse in Tiefenrichtung
        s = 1 + q * xv
        D = np.linspace(-t, t, 13)
        prof = [(rv * (.70 + .30 * abs(d / t) ** 2.2), d) for d in D]
        polster(g, w, s, yv, prof, k)
        for v in (-1, 1):
            u = Wand([E(a - 1, SB), E(a + 1, SB)]) if v > 0 else Wand([E(a + 1, SB), E(a - 1, SB)])
            schnecke(g, u, 1 + q * xv * v, yv, rv, t, -q * v, k)
    for v in (-1, 1):
        u = Wand([E(a - 1, SB), E(a + 1, SB)]) if v > 0 else Wand([E(a + 1, SB), E(a - 1, SB)])
        # durchhängendes Band zwischen den Schnecken
        X = np.linspace(-xv, xv, 11)
        L = [(1 + float(x), yo - .004 - .034 * math.cos(x / xv * math.pi / 2)) for x in X]
        g.sweep(ST, L, [(0, t - .10), (0, t + .012), (-.018, t + .022), (-.032, t + .004), (-.090, t + .004), (-.104, t + .020), (-.122, t + .010), (-.122, t - .10)], w=u, plane='v', **k)
        reihe(g, u, 1 - .24, 1 + .24, yh + .300, yh + .300, .115, ei(.10, .034), d=ro + .012, age=.5, ash=0)
    g.box(w, 1 - .40, 1 + .40, yh + .36, yo, -t + .02, t - .02, ST, faces='flrb', **k)
    # Deckplatte mit Blattwelle
    P = [w.xz(1 - .455, .455), w.xz(1 + .455, .455), w.xz(1 + .455, -.455), w.xz(1 - .455, -.455)]
    g.sweep(ST, P, [(-.06, yo - .012), (-.045, yo - .01), (-.03, yo + .015), (0, yo + .05), (0, YA), (-.2, YA)], closed=True, **k)


def polster(g, w, s, y, prof, k):
    if lmlib.FLACH:
        return
    th = np.linspace(0, 2 * math.pi, 8 if lmlib.GROB else 21)
    pr = np.array(prof[::3] if lmlib.GROB else prof)
    R, T = np.meshgrid(pr[:, 0], th, indexing='ij')
    D = np.repeat(pr[:, 1][:, None], len(th), 1)
    N = np.stack([np.cos(T), np.sin(T), -np.repeat(np.gradient(pr[:, 0], pr[:, 1])[:, None], len(th), 1)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    V, N = w.map(s + R * np.cos(T), y + R * np.sin(T), D, N)
    g.grid(ST, V, N, np.stack([D, T * .18], -1), **k)


def schnecke(g, w, s, y, r, d, q, k):
    """Volute: Scheibe mit zwei Umgängen eines gerundeten Bandes und einem Auge"""
    g.scheibe(w, s, y, [(r, d - .03), (r, d + .004), (0, d + .004)], 22, ST, **k)
    vor, g.grp = g.grp, 'nah'
    n = 38
    P = []
    for i in range(n + 1):
        u = i / n
        a = math.pi / 2 - q * u * 2 * math.pi * 2.35
        ra = (r - .010) * (1 - u) ** .95 + .040 * u
        x, z = w.xz(s + ra * math.cos(a), d + .006)
        P.append((x, y + ra * math.sin(a), z))
    g.tube(ST, P, list(np.linspace(.015, .008, n + 1)), 4, **k)
    g.scheibe(w, s, y, [(.040, d), (.036, d + .022), (0, d + .030)], 10, ST, **k)
    g.grp = vor


# ---------------------------------------------------------------- Vorplatz
def stufen(g, ringe, y, h=.14, k=dict(age=.72, ash=0), mat='Granit'):
    """Blockstufen: ringe = Grundrisse (offene Wege) von oben nach unten, h Steigung"""
    for i, P in enumerate(ringe):
        y1 = y - h * i
        g.sweep(mat, P, [(0, y1 - h - (1.0 if i == len(ringe) - 1 else .02)), (0, y1 - .02), (-.012, y1 - .004), (-.03, y1), (-.42, y1)], **k)


def vorplatz(g):
    # Podest der Halle, dunkler Sandstein
    a, t = 10.05, 4.95
    W = lambda i: [E(-a - .34 * i, WF + .15), E(-a - .34 * i, t + .34 * i), E(a + .34 * i, t + .34 * i), E(a + .34 * i, WF + .15)]
    stufen(g, [W(i) for i in range(4)], 0, .14, dict(age=.60, ash=0), ST)
    g.poly('Platten', [H(-M + .9, -.06, .002), H(M - .9, -.06, .002), H(M - .9, BF - .9, .002), H(-M + .9, BF - .9, .002)], n=(0, 1, 0), age=.55, ash=1.0)
    g.poly('Platten', [H(-a + .02, BF - .9, .002), H(a - .02, BF - .9, .002), H(a - .02, t - .02, .002), H(-a + .02, t - .02, .002)], n=(0, 1, 0), age=.62, ash=1.0)
    # Stufen vor den Türen: Südstirn, Nordstirn (Café), Rückseite des Nordflügels
    for w, s, br, n, tr in ((SE_, SE_.L / 2, 1.55, 4, .33), (NE_, NE_.L / 2, 1.75, 5, .36), (RN, RN.L - FX[0], 1.35, 4, .32)):
        R = [[w.xz(s - br - tr * i, .0), w.xz(s - br - tr * i, .95 + tr * i), w.xz(s + br + tr * i, .95 + tr * i), w.xz(s + br + tr * i, .0)] for i in range(n)]
        stufen(g, R, 0, .15, dict(age=.75, ash=0), ST)
        g.poly(ST, [(*w.xz(s - br + .02, -.62), 0), (*w.xz(s + br - .02, -.62), 0), (*w.xz(s + br - .02, .93), 0), (*w.xz(s - br + .02, .93), 0)] and [_p(w, s - 1.0, .003, -.62), _p(w, s + 1.0, .003, -.62), _p(w, s + 1.0, .003, .02), _p(w, s - 1.0, .003, .02)], n=(0, 1, 0), age=.7, ash=0)
        g.poly(ST, [_p(w, s - br + .02, .002), _p(w, s + br - .02, .002), _p(w, s + br - .02, .002, .93), _p(w, s - br + .02, .002, .93)], n=(0, 1, 0), age=.7, ash=0)
        g.kol([w.xz(s - br, 0), w.xz(s - br, .95), w.xz(s + br, .95), w.xz(s + br, 0)], -1.2, 0)
        for i in range(1, n):
            g.kol([w.xz(s - br - tr * i, 0), w.xz(s - br - tr * i, .95 + tr * i), w.xz(s + br + tr * i, .95 + tr * i), w.xz(s + br + tr * i, 0)], -1.3, -.15 * i)
    rampe(g)


def rampe(g):
    """Stahlrampe von 2022 vor dem Südflügel: Lauf mit Wangen, Podest über dem Stufenende, Geländer"""
    ST_, k = 'RostEisen', dict(age=.4, ash=0)
    b0, b1 = 3.80, 5.32
    A0, A1, A2 = -19.6, -10.3, -5.75
    y0, y1 = -.66, .015
    vo, hi = Wand([E(A0, b1), E(A2, b1)]), Wand([E(A0, b0 - .10), E(-10.02, b0 - .10)])
    yr = lambda a: float(np.interp(a, [A0, A1], [y0, y1]))
    # Laufplatte und Podest
    g.poly('Granit', [H(A0, b0, y0), H(A0, b1, y0), H(A1, b1, y1), H(A1, b0, y1)], age=.4, ash=0)
    g.poly('Granit', [H(A1, b0, y1), H(A1, b1, y1), H(A2, b1, y1), H(A2, 4.7, y1), H(-10.0, 4.7, y1), H(-10.0, b0, y1)], n=(0, 1, 0), age=.4, ash=0)
    # Wangen: vorn mit dem Lauf steigend, hinten waagerecht vor der Wand
    n = np.array([EB[0], 0, EB[1]])
    V = [H(A0, b1 + .02, -1.1), H(A2, b1 + .02, -1.1), H(A2, b1 + .02, y1 + .03), H(A1, b1 + .02, y1 + .03), H(A0, b1 + .02, y0 + .03)]
    g.poly(ST_, V, n=n, **k)
    balken(g, H(A0, b1, y0 + .015), H(A1, b1, y1 + .015), .05, .035, ST_)
    balken(g, H(A1, b1, y1 + .015), H(A2, b1, y1 + .015), .05, .035, ST_)
    g.poly(ST_, [H(A2, 4.7, -1.1), H(A2, b1 + .02, -1.1), H(A2, b1 + .02, y1 + .03), H(A2, 4.7, y1 + .03)], n=(EA[0], 0, EA[1]), **k)
    g.box(hi, 0, hi.L, -1.1, y1 + .05, -.02, .03, ST_, faces='flrtb', **k)
    g.poly(ST_, [H(A0, b0, -1.1), H(A0, b1, -1.1), H(A0, b1, y0), H(A0, b0, y0)], n=(-EA[0], 0, -EA[1]), **k)
    # Geländer: Vierkantpfosten mit doppeltem Handlauf, vorn ab dem oberen Drittel, hinten am Podest
    def zug(P, b_ende=None):
        for (a, b, y), (c, d, z) in zip(P[:-1], P[1:]):
            m = max(1, round(math.hypot(c - a, d - b) / 1.15))
            for i in range(m + 1):
                u = i / m
                balken(g, H(a + (c - a) * u, b + (d - b) * u, y + (z - y) * u), H(a + (c - a) * u + 1e-4, b + (d - b) * u, y + (z - y) * u + .92), .035, .035, 'Eisen')
            for h, r in ((.90, .021), (.68, .016)):
                g.tube('Eisen', [H(a, b, y + h), H(c, d, z + h)], r, 6, **N0)
    zug([(-17.6, b1 - .04, yr(-17.6)), (A1, b1 - .04, y1), (A2, b1 - .04, y1), (A2, 4.75, y1)])
    zug([(-17.6, b0 + .04, yr(-17.6)), (A1, b0 + .04, y1)])
    # Physik: schiefe Ebene und Podest
    P = [H(A0, b0, y0), H(A0, b1, y0), H(A1, b1, y1), H(A1, b0, y1)]
    g.col += [P[0], P[1], P[2], P[0], P[2], P[3]]
    g.boden([E(A1, b0), E(A1, b1), E(A2, b1), E(A2, 4.7), E(-10.0, 4.7), E(-10.0, b0)], y1)


def cafe(g):
    """Terrasse des Cafés vor der Nordwestseite: fünf große Schirme, Tische und Lorbeerkübel am Eingang"""
    vor, g.grp = g.grp, 'nah'
    import gelaende
    ho = lambda x, z: float(gelaende.hoehe(x + OX, z + OZ))
    for a, b in ((18.9, -15.9), (15.6, -15.1), (13.0, -16.5), (10.6, -14.8), (8.4, -16.3)):
        x, z = E(a, b)
        schirm(g, x, z, ho(x, z), 1.95, mat='SchirmHell')
        for u, v in ((-.95, -.75), (.95, .8)):
            tx, tz = E(a + u, b + v)
            tisch(g, tx, tz, ho(tx, tz), rng)
    for q in (-1, 1):
        x, z = NE_.xz(NE_.L / 2 + q * 2.95, .75)
        kuebelbaum(g, x, z, ho(x, z), rng, h=1.9, r=.42)
    g.grp = vor


def kollision(g):
    g.kol([E(-AW, WR), E(-AW, WF), E(-M, WF), E(-M, WR)], -3, 7)
    g.kol([E(M, WR), E(M, WF), E(AW, WF), E(AW, WR)], -3, 7)
    g.kol([E(-M, BR), E(-M, -.06), E(M, -.06), E(M, BR)], -3, 10.4)
    for q in (-1, 1):
        g.kol([E(q * M, -.06), E(q * M, BF), E(q * (M - .9), BF), E(q * (M - .9), -.06)][::q], -3, 8.2)
    for a in SX:
        g.kol([E(a - .45, SB - .45), E(a - .45, SB + .45), E(a + .45, SB + .45), E(a + .45, SB - .45)], -.2, 8.1)
    for i in range(4):
        r = 10.05 + .34 * i
        g.kol([E(-r, 0), E(-r, 4.95 + .34 * i), E(r, 4.95 + .34 * i), E(r, 0)], -1.5, -.14 * i)


TEILE = [fluegel, hauptbau, eckpfeiler, haupt_gebaelk, haupt_giebel, lambda g: [saeule(g, a) for a in SX], vorplatz, cafe, kollision]


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(.5, 0), (8.0, .17)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    for f in TEILE:
        f(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts leuchten die beiden Laternen in der Halle, die Front selbst liegt nur im Streulicht des Schlosses"""
    out = []
    for q in (-1, 1):
        x, z = PR.xz(PR.L / 2 + q * 2.60, .75)
        out.append(((x, 4.0, z), 60))
    return out
