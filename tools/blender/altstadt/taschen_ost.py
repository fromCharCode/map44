"""Taschenbergpalais, Ostteil: Osthof, Flügel an der Schloßstraße, Südbau an der Kleinen Brüdergasse mit dem weißen Risalit zum Innenhof."""
from taschenlib import *
from landhauslib import _r
from kanzleihaus import wandlaterne

INFO = {"file": "taschen_ost.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 24.0, "boden": -1.5,
        "notes": "Taschenbergpalais, Ostflügel und Südbau: Grundriss LoD2, Achsen und Höhen aus Fotos, Dächer nach Luftbild."}
P_ = AUSSEN
NF, HO = W_(P_[18], P_[19]), W_(P_[19], (-43.27, -12.95))
SU, NO = W_(P_[16], P_[17]), W_(P_[17], P_[18])
SG = [W_(P_[i], P_[i + 1]) for i in (12, 13, 14, 15)]
WG = W_(P_[11], P_[12])
IW = W_((-16.9, -18.0), (-18.44, -33.6))
YT, YL, KL = 12.80, 16.85, 24.60                                   # niedrige Hoftraufe, Knick und First des Südbaus
ML = ([.60, .14, -.32, -2.05], [12.86, 13.16, 13.78, YL])


def _ecke(a, m, b, n=7):
    return [tuple((1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(m) + t * t * np.array(b)) for t in np.linspace(0, 1, n)]


# niedrige Hofwand von der Nordostecke um den Hof bis zur Nordwestecke, Ecken ausgerundet
E0, E1 = _ecke((-18.62, -40.0), (-18.7, -42.8), (-15.9, -42.82)), _ecke((12.9, -43.07), (15.7, -43.1), (16.10, -40.3))
HOF = [(-18.44, -33.6)] + E0 + E1 + [(17.1, -34.5)]
WH = Wand([E_(*p) for p in HOF], True)
_c = WH.c
S0, S1, S2, S3 = _c[1], _c[7], _c[8], _c[14]                       # Beginn und Ende der beiden Rundungen
WS = W_((-15.9, -42.82), (12.9, -43.07))
MS = WS.L / 2                                                      # Mitte des Risalits

ANSICHTEN = {
    'osthof': ((435.5, .6, -190.5), (431.5, 7.5, -165), 64, (330, 45)), 'innen': ((383.9, 4.0, -164.6), (389.45, 8.6, -140.2), 66, (330, 50)), 'risalit': ((391.4, 3.5, -157.5), (387.0, 9.6, -140.8), 62, (330, 50)),
    'ecke_w': ((396.8, 3.0, -151.6), (370.3, 9.5, -149.0), 66, (60, 50)),
    'nah_r': ((390.3, 6.0, -152.5), (387.0, 11.6, -140.8), 56, (330, 50)), 'ecke': ((387.2, 3.0, -154.3), (403.2, 9.5, -137.3), 70, (300, 50)), 'gasse': ((393, .8, -112), (425, 9.5, -127), 62, (200, 45)), 'gasse_o': ((462, .8, -110), (440, 9, -124), 70, (150, 45)),
    'ost': ((476, 1.0, -186), (458, 9, -160), 66, (80, 40)), 'nordost': ((468, 1, -206), (452, 9, -176), 58, (60, 42)), 'luft': ((470, 50, -190), (425, 8, -150), 52, (90, 45)), 'luft_n': ((398, 42, -196), (414, 8, -142), 52, (0, 50)),
    'luft_s': ((420, 48, -86), (420, 10, -140), 52, (190, 50)),
}


def osthof(g):
    w, m, r, mr = hoffront(g, -43.22, -16.16, -24.585, -16.1, -12.95, -12.89, -16.12, False)
    return r, mr


def fluegel(g):
    """Ostflügel: Kopfbau am Taschenberg, Hofseite und die lange Front zur Schloßstraße"""
    X = [2.02, 4.60, 7.20, 9.80, 12.38]
    schlicht(g, NF, 0, NF.L, X, fas=.22)
    for a, b, e in ((0, .62, (1, 0)), (NF.L - .62, NF.L, (0, 1))):
        eckquader(g, NF, a, b, 0, ecke=e)
    fallrohr(g, NF, .95)
    fallrohr(g, NF, NF.L - .95)
    wandlaterne(g, NF, NF.L - 1.3, 1.75)
    schlicht(g, HO, 0, HO.L, [2.35 + 2.2 * i for i in range(5)], fas=.18)
    eckquader(g, HO, 0, .62, 0, ecke=(1, 0))
    fallrohr(g, HO, HO.L - .28)
    # Schloßstraße: die Wand läuft von Süden nach Norden
    n = lambda b: NO.L + .96 + b
    Y = [n(b) for b in (-3.22, -5.46, -7.72, -9.97, -12.2, -14.42, -16.62, -18.75)]
    schlicht(g, NO, 0, NO.L, Y, eg='ffffrfff', fas=.20)
    eckquader(g, NO, NO.L - .48, NO.L, 0, ecke=(0, 1))
    s = lambda b: SU.L + 20.91 + b
    B = [-22.0, -24.05] + [-26.8 - 1.945 * i for i in range(12)] + [-50.95, -53.0]
    schlicht(g, SU, 0, SU.L, [s(b) + .1 for b in B], eg='ftfhffffffffffff', felder=False, fas=.20, faecher=False)
    fallrohr(g, SU, SU.L - .02)
    fallrohr(g, SU, .35)
    for b in (-7.0, -16.0):
        wandlaterne(g, NO, n(b) + .45, 1.70)
    wandlaterne(g, SU, s(-25.4) + .1, 1.70)


def gasse(g):
    """lange Südfront an der Kleinen Brüdergasse, im Westteil oben Rundbogenfenster"""
    eg = ('fffthfffffffffhfffffff', 'fffhfff', 'ffhff', 'fffhff')
    for k, w in enumerate(SG):
        n = max(3, round((w.L - .3) / 2.06))
        X = [(i + .5) * w.L / n for i in range(n)]
        schlicht(g, w, 0, w.L, X, eg=(eg[k] + 'f' * n)[:n], felder=False, fas=.19, faecher=False, br=1.08, bogen3=range(12) if k == 0 else ())
    eckquader(g, SG[0], 0, .6, 0, ecke=(1, 0))
    fallrohr(g, SG[0], .9)
    for k in (1, 3):
        fallrohr(g, SG[k], .02)
    for s in (9.2, 25.8):
        wandlaterne(g, SG[0], s, 1.70)
    # Westgiebel zum Lieferhof
    w = WG
    schlicht(g, w, 0, w.L, [2.0 + 2.72 * i for i in range(8)], fas=.20, faecher=False, felder=False)
    eckquader(g, w, w.L - .6, w.L, 0, ecke=(0, 1))


def risalit(g):
    """weißer Mittelrisalit der Hofseite: drei Bogenachsen in gelben Feldern zwischen Lisenen, goldene Gitter, Stuck nach Fotos"""
    w, m, rb, rt = WS, MS, 6.35, .32
    X = (m - 3.23, m, m + 3.23)
    s0, s1 = m - rb, m + rb
    U, V = [], []
    for i, s in enumerate(X):
        V.append(bogen(g, w, s, 1.49, 3.52, 6.70, rt, gitter=.80))
        V.append(bogen(g, w, s, 1.49, 7.86, 10.95, rt, gitter=.60))
        U.append(bogen(g, w, s, 1.60, FUSS + .15, 1.62, rt, raum=4, bank=False, ohren=False))
        for y in (6.70 - .745, 10.95 - .745):
            figur(g, 'lh_bogen', w, s, y, rt + .02, 1.0)
        figur(g, 'ta_kart_muschel' if i != 1 else 'ku_troph_m', w, s, 6.80 if i != 1 else 7.06, rt + .05, .60 if i != 1 else .62)
        figur(g, 'ku_troph_m' if i == 1 else ('ku_troph_l', 'ku_troph_m', 'ku_troph_r')[i], w, s, 11.20, rt + .05, .58)
        figur(g, 'ta_maske_a', w, s, 1.80, rt + .05, .62)
        leiste(g, w, s - 1.12, s + 1.12, 7.40, 7.58, .16, rt)
        for q in (-1, 1):                                          # Konsolen unter der Sohlbank des zweiten Obergeschosses
            flaeche(g, w, s + q * .92 - .11, s + q * .92 + .11, 6.98, 7.40, rt, rt + .11, KP, 'flrb', CR)
    lochwand(g, w, s0, s1, FUSS, G1, [ab(o, FUSS + .002) for o in U], d=rt, mat='PutzQuader', **KF)
    lochwand(g, w, s0, s1, G1, YT, V, d=rt, mat=GB, **KW)
    yo = 11.68
    for q in (-1, 1):
        for e0, e1, mt, vor, k in ((rb - .32, rb, 'PutzQuader', .05, KF), (rb - 1.02, rb - .34, CR, .07, KP), (rb - 1.87, rb - 1.18, CR, .07, KP)):
            a, b = sorted((m + q * e0, m + q * e1))
            flaeche(g, w, a, b, G1 + .03, yo, rt, rt + vor, k, 'flr', mt)
        flaeche(g, w, m + q * 1.615 - .33, m + q * 1.615 + .33, G1 + .03, yo, rt, rt + .07, KP, 'flr', CR)
    flaeche(g, w, s0, s1, yo, 12.30, rt, rt + .07, KP, 'flrb', CR)
    for q in (-1, 1):
        x = m + q * rb
        P = [w.xz(x, 0), w.xz(x, rt)]
        g.rect(Wand(P if q < 0 else P[::-1]), 0, rt, FUSS, YT, 0, CR, **KW)
        fallrohr(g, w, x + q * .14, 0, YT - .3, gurte=(G1,))


def hofwand(g):
    """gelbe Hofseiten beiderseits des Risalits mit geschweiften Verdachungen und ausgerundeten Ecken"""
    w, m = WS, MS
    ops = []
    for q in (-1, 1):
        for i in range(4):
            s = m + q * (7.28 + 2.12 * i)
            achse(g, w, s, ops)
    lochwand2(g, w, 0, m - 6.35, ops)
    lochwand2(g, w, m + 6.35, w.L, ops)
    # Rundungen und die beiden kurzen Seiten
    o2 = []
    for q, a, b, e0, e1 in ((-1, S0, S1, 0, S0), (1, S2, S3, S3, WH.L)):
        s = (a + b) / 2
        for y0, y1, f in ((-.70, 1.62, 0), (3.70, 6.50, 1), (7.95, 10.65, 2)):
            o2.append(bogen(g, WH, s, .82, y0, y1, 0, fas=.17, raum=4 if f == 0 else 3))
            if f:
                figur(g, 'ta_ranke', WH, s, y1 + .16, .03, .56)
        n = 2
        for i in range(n):
            achse(g, WH, e0 + (e1 - e0) * (i + .5) / n, o2)
        lochwand2(g, WH, *((0, S1) if q < 0 else (S2, WH.L)), o2)
    # Gesimse: Gurt über dem Erdgeschoss, Architrav und Kranz unter der niedrigen Traufe
    rb, rt = 6.35, .32
    Z = [(S1 + MS - rb, 0), (S1 + MS - rb, rt), (S1 + MS + rb, rt), (S1 + MS + rb, 0)]
    Q = [(float(s), 0) for s in WH.c[:8]] + Z + [(float(s), 0) for s in WH.c[8:]]
    y = YT + .05
    KR = [(0, y - .66), (.05, y - .64), (.07, y - .56), (.16, y - .50), (.18, y - .44), (.38, y - .41), (.40, y - .24), (.45, y - .20), (.49, y - .12), (.56, y - .04), (.57, y + .03), (0, y + .08)]
    AR = [(0, 11.62), (.03, 11.63), (.03, 11.73), (.06, 11.74), (.06, 11.86), (.11, 11.92), (.13, 11.99), (0, 12.02)]
    g.sweep(CR, Q, GURT(G1), w=WH, caps=True, **KG)
    for a, b in ((0, 8), (12, len(Q))):
        g.sweep(CR, Q[a:b], AR, w=WH, caps=True, **KG)
    g.sweep(CR, Q, KR, w=WH, caps=True, **KG)
    vor, g.grp = g.grp, 'nah'
    for i in range(24):
        x = MS - rb + .16 + (2 * rb - .32) * i / 23
        g.box(WS, x - .105, x + .105, 12.24, 12.42, rt, rt + .32, CR, faces='flrb', **KG)
    g.grp = vor
    sockelband(g, WH, 0, S1 + MS - rb, 0)
    sockelband(g, WH, S1 + MS + rb, WH.L, 0)


def achse(g, w, s, ops):
    ops += [rahmenfen(g, w, s, 0, 0, 1.08, fas=.18, ohren=False, raum=4), rahmenfen(g, w, s, 1, 0, 1.08, fas=.18, ohren=False), rahmenfen(g, w, s, 2, 0, 1.08, fas=.18, ohren=False)]
    bogendach(g, w, s, .44, 6.52, 6.74, .13, 0, .24)
    leiste(g, w, s - .70, s + .70, 10.72, 10.92, .16, 0)
    flaeche(g, w, s - .56, s + .56, 10.42, 10.72, 0, .03, KP, 'flrb')
    for u, v in ((G1, 11.5),):
        for e in (-.98, .98):
            linien(g, w, s + e - .001, s + e + .001, u + .15, v, 0, False)


def lochwand2(g, w, a, b, ops):
    for u, v, mt in ((FUSS, G1, GBN), (G1, YT, GB)):
        lochwand(g, w, a, b, u, v, [o for o in ops if a < o.c < b and u < o.y0 < v], d=0, mat=mt, **(KF if mt == GBN else KW))


def suedwand(g):
    """Rückwände der hohen Trakte über dem niedrigen Hofdach"""
    for a, b in (((-18.44, -33.6), (-27.5, -33.6)),):
        w = W_(a, b)
        g.rect(w, 0, w.L, YT - .6, 16.7, 0, GB, **KW)


def hofdach(g):
    """Dach des Südbaus zum Hof: niedrige Mansarde, steiles Oberdach mit Rundgauben, First mit weißen Schornsteinen"""
    D, Y = ML
    lang = lambda e: versatz([(-18.44 + .10, -31.0)] + HOF[1:-1] + [(17.42, -31.9)], e)
    R = [versatz(HOF, e) for e in D[:2]]
    for (A, y), (B, z), m in ((((R[0]), Y[0]), ((R[1]), Y[1]), 1), (((R[1]), Y[1]), (versatz(HOF, D[2]), Y[2]), 1)):
        for i in range(len(A) - 1):
            patch(g, h_(*A[i], y), h_(*A[i + 1], y), h_(*B[i], z), h_(*B[i + 1], z), m=m, alt=.36)
    F = -7.0
    ZUG = [(lang(D[2]), Y[2]), (lang(D[3]), Y[3]), (lang(F), KL)]
    for (A, y), (B, z), m in zip(ZUG, ZUG[1:], (3, 6)):
        for i in range(len(A) - 1):
            patch(g, h_(*A[i], y), h_(*A[i + 1], y), h_(*B[i], z), h_(*B[i + 1], z), m=m, alt=.36)
    k = ZUG[2][0]
    for p, q in zip(k, k[1:]):
        if math.hypot(q[0] - p[0], q[1] - p[1]) > .5:
            first(g, h_(*p, KL + .02), h_(*q, KL + .02))
    # Rückseite des Firsts zum Blechdach, im Westen kürzer
    n = len(k)
    G = [tuple((1 - t) * np.array(p) + t * np.array(q)) for p, q, t in zip(lang(-10.9), lang(-9.6), np.linspace(0, 1, n))]
    for i in range(n - 1):
        patch(g, h_(*G[i + 1], 23.47), h_(*G[i], 23.47), h_(*k[i + 1], KL), h_(*k[i], KL), m=2, alt=.36)
    Q = [E_(*p) for p in HOF]
    g.sweep('Zink', Q, [(.52, 12.82), (.64, 12.82), (.71, 12.88), (.73, 12.97), (.69, 12.97), (.64, 12.90), (.54, 12.92)], caps=True, **N0)
    g.sweep(CR, [E_(*p) for p in versatz(HOF, D[3])], [(-.05, YL - .30), (.05, YL - .28), (.07, YL - .18), (.16, YL - .12), (.18, YL - .02), (.24, YL + .05), (.03, YL + .13), (-.20, YL + .20)], caps=True, **KG)
    ml = lambda y: float(np.interp(y, Y, D))
    for q in (-1, 1):
        for s in (3.07, 7.05, 9.30, 11.42, 13.54):
            hgaube(g, WS, MS + q * s, -.30 if s > 4 else -.12, ml)
    for s in (S0 * .5, WH.L - (WH.L - S3) * .5):
        hgaube(g, WH, s, -.30, ml)
    for s in ((S0 + S1) / 2, (S2 + S3) / 2):
        hgaube(g, WH, s, -.30, ml, .72)
    for i in range(-4, 4):
        lh.rundgaube(g, WS, MS + (i + .5) * 3.5, -3.55, 19.35, 1.9, CR)
    for a in (22.0, 18.0, 14.0, 10.0, 6.0, 2.0, -2.0, -12.0):
        b = float(np.interp(a, [p[0] for p in k], [p[1] for p in k]))
        kamin(g, a, b if a < 21 else -48.2, 23.6, 26.6)


def hgaube(g, w, s, d, ml, br=.98):
    """Gaube des Hofdachs: dieselbe Form wie auf den Flügeln, nur auf der niedrigen Traufe"""
    import taschenlib as tl
    vor = tl.md
    tl.md = ml
    try:
        tl.gaube(g, w, s, d, 13.72, br, 1.55)
    finally:
        tl.md = vor


def attika(g):
    """Figurengruppe über dem Risalit: Ochsenauge mit Vase und Putten, seitlich Mars und Minerva"""
    w, m, rt = WS, MS, .32
    y = YT + .10
    g.box(w, m - 6.15, m + 6.15, y - .06, y + .24, rt - .72, rt - .04, CR, faces='flrt', **KT)
    lh.ovalgaube(g, w, m, rt - .10, y, 2.4, False, 1.20)
    figur(g, 'co_vase', w, m, y + 2.44, rt - .20, 1.30)
    figur(g, 'ta_giebel', w, m, y + .02, rt - .06, 1.0)
    figur(g, 'ta_giebel_r', w, m, y + .02, rt - .06, 1.0)
    for q, n in ((-1, 'ta_mars'), (1, 'ta_minerva')):
        c = m + q * 5.05
        g.box(w, c - .86, c + .86, y + .22, y + .36, rt - .98, rt + .02, CR, faces='flrt', **KT)
        figur(g, n, w, c, y + .34, rt - .46, 2.15)
    a, b = _r(w, m + 4.05, y + 3.55, rt + .10), _r(w, m + 5.15, y + 1.25, rt + .18)      # Lanze der Minerva aus Kupfer
    g.tube('Kupfer', [a, b], .022, 7, **N0)
    a = np.array(a)
    e = (a - np.array(b)) / np.linalg.norm(a - np.array(b))
    g.tube('Kupfer', [tuple(a), tuple(a + e * .24)], .036, 6, **N0)


def dach(g):
    mansarde(g, P_, [17, 18, 19], auf=False)
    mansarde(g, P_, [11, 12, 13, 14, 15, 16, 20], knick=False)
    RI = [(16.1, -18.0), (-16.9, -18.0), (-18.44, -33.6), (-30.0, -33.6), (-30.0, 5.0)]
    mansarde(g, RI, [1, 2], knick=False)
    walmdach(g, [(-45.83, -3.38), (-45.70, -18.60), (-55.02, -18.75), (-55.32, -3.52)], (-50.55, -8.2), (-50.45, -13.4))
    k = versatz([(-18.34, -31.0)] + HOF[1:-1] + [(17.42, -31.9)], -6.8)
    verflacht(g, [(-19.6, -15.1), (-21.8, -15.1), (-21.8, -18.85), (-45.6, -18.85), (-45.6, -18.4), (-55.1, -18.5), (-55.0, -21), (-54.35, -51.7), (-43.7, -52.35), (-33.2, -53.1), (-16.9, -54.05), (25.5, -54.8), (25.78, -31.95)]
              + k[::-1] + [(-21.0, -31.0)], loecher=[LICHT])
    # Lichthof mit Ziegelschürze
    n = len(LICHT)
    u0 = [h_(*p, 23.47) for p in LICHT]
    q = versatz(LICHT, 1.0, True)
    if abs(q[0][0] - q[2][0]) > abs(LICHT[0][0] - LICHT[2][0]):
        q = versatz(LICHT, -1.0, True)
    u1 = [h_(*p, 21.2) for p in q]
    for i in range(n):
        j = (i + 1) % n
        patch(g, u1[i], u1[j], u0[i], u0[j], m=2, alt=.36)
        w = W_(q[i], q[j])
        w = w if (w.n[0] @ (np.mean([E_(*p) for p in q], 0) - w.p[0])) > 0 else W_(q[j], q[i])
        O = [rahmenfen(g, w, w.L * f, 0, 0, 1.1, fas=.14, ohren=False, yy=(yy, yy + 1.7)) for f in (.28, .72) for yy in (13.6, 17.8)]
        lochwand(g, w, 0, w.L, 11.5, 21.3, O, d=0, mat=GB, **KW)
    g.poly('Blechdeck', [h_(*p, 11.6) for p in q], n=(0, 1, 0), **KT)
    for a in (2.06 + .9, NF.L / 2, NF.L - 2.96):
        gaube(g, NF, a, -.42)
    for s in (3.4, 7.0, 10.4):
        gaube(g, HO, s, -.42)
    for b in (-4.4, -7.85, -11.2, -14.4, -17.6):
        gaube(g, NO, NO.L + .96 + b, -.42)
    b = -22.4
    while b > -52.5:
        gaube(g, SU, SU.L + 20.91 + b, -.42)
        b -= 2.9
    for k_, w in enumerate(SG):
        n = max(1, round(w.L / 2.6))
        for i in range(n):
            gaube(g, w, (i + .5) * w.L / n, -.42)
    for s in (4.5, 11.0, 17.5):
        gaube(g, WG, s, -.42)
    r = W_((-43.22, -16.12), (-24.585, -16.1))
    m = r.L / 2
    for s in (m - 6.0, m - 3.55, m + 3.55, m + 6.0):
        gaube(g, r, s, -.42)
    gaube(g, r, m, -.10, y0=18.35, br=1.16, h=1.85, art='prunk')
    for i in range(6):
        gaube(g, IW, 1.7 + 2.45 * i, -.42)
    for a in (-28.5, -33.9, -39.3):
        kamin(g, a, -19.3, 23.3, 26.4)
    for b_ in (-9.2, -12.4):
        kamin(g, -50.5, b_, 27.4, 30.9)


def gesimse(g):
    zugsimse(g, P_[11:20][:-1] + [P_[19], (-43.27, -12.95)])
    zugsimse(g, [(-16.9, -18.0), (-18.44, -33.6), (-26.5, -33.6)], False)


def kollision(g):
    ring = lambda *P: [E_(*p) for p in P]
    g.kol(ring((-43.43, -.72), (-43.2, -18.0), (-57.5, -21.0), (-57.9, -.96))[::-1], -2.2, 17.4)
    g.kol(ring((-18.44, -18.0), (-18.7, -43.0), (-57.2, -43.0), (-57.5, -18.0)), -2.2, 17.4)
    g.kol(ring((28.35, -34.54), (17.1, -34.54), (15.8, -43.1), (-57.1, -43.0), *[P_[i] for i in (16, 15, 14, 13, 12)]), -2.2, 17.4)
    g.kol(ring((-43.27, -12.95), (-41.2, -13.4), (-39.4, -15.0), (-38.4, -18.0), (-43.2, -18.0)), -2.2, 12.2)
    g.kol(ring((-24.585, -12.89), (-24.585, -18.0), (-29.3, -18.0), (-28.4, -15.0), (-26.6, -13.4)), -2.2, 12.2)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.3, 0), (18.0, -.45), (23.8, -.95), (28.2, -2.1)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    osthof(g)
    fluegel(g)
    gasse(g)
    risalit(g)
    hofwand(g)
    suedwand(g)
    schlicht(g, IW, 0, IW.L, [1.7 + 2.45 * i for i in range(6)], felder=False, faecher=False)
    attika(g)
    hofdach(g)
    dach(g)
    gesimse(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """im Innenhof stehen Bodenstrahler vor dem weißen Risalit"""
    out = []
    for q in (-2, -1, 0, 1, 2):
        x, z = WS.xz(MS + q * 2.9, 3.4)
        out.append(((x, -1.2, z), 200.0))
    return out
