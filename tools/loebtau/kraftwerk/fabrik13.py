"""Ehemalige Fleischfabrik Fabrikstraße 13 (Kurt Bärbig, 1927 bis 1931), Zustand nach der Sanierung von 2022.

Grundriss aus dem Kataster (LoD2 DESNATPU1000EjKm, Treppenturm IyWZ, Anbau F2DW), Höhen aus Laserscan und Fotos, Fassaden an vier eingemessenen Fotos aus dem Jahr 2022
(Hof, Fluchttreppe, Südwest, Südostecke). Straßenseite: durchlaufende Fensterbänder zwischen Betonbändern, die um die runde Ecke ziehen.
Hofseite: dieselben Bänder, von dunklen Pfeilern in Gruppen geteilt. Ostteil: Lamellen vor hellem Putz, zum Hof ein Raster aus Stahl.
Angenommen, weil auf keinem Foto zu sehen: Teilung der Ostseite nördlich des dritten Fensters, Räume im Erdgeschoss, Technik auf dem Dach.
"""
import kwlib
from kwlib import *

MITTE = (-1545.0, 1290.0)
INFO = dict(file='fabrik13.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=10.7, ao_weite=6.0, zelle=40.0, teilhoehe=400.0, notes='Fabrikstraße 13, frühere Fleischfabrik')
kwlib.ORT[:] = MITTE

ERDE = 10.0
KRONE, TERRASSE, DACH = 32.90, 32.45, 35.63          # Mauerkrone zur Straße, Dach vor dem Staffelgeschoss, Oberkante Staffelgeschoss
TURM_N = 45.05                                       # Treppenturm am Hof
NEU_D = 37.05                                        # Oberkante des Anbaus mit dem Glasraster
REIHEN = [(28.79, 30.80), (24.99, 27.04), (21.22, 23.32), (17.25, 19.48)]
ERD_W = (12.88, 15.40)                               # Fensterband im Erdgeschoss zur Fabrikstraße
STAFFEL = (32.35, 34.28)                             # oberste Fensterreihe zum Hof
RAMPE, VORDACH = 11.85, (15.35, 16.45)               # Ladebühne, Unter- und Oberkante des Betondachs
HOFDACH = (16.0, 16.6)                               # Vordach zum Hof

NW, SW, SO, ON = (-1576.45, 1256.14), (-1557.27, 1312.04), (-1514.67, 1319.98), (-1509.03, 1306.57)
IN, NO = (-1548.33, 1296.12), (-1559.82, 1250.57)
BOGEN_W = [NW, (-1570.36, 1275.18), (-1568.95, 1280.29), (-1567.74, 1285.44), (-1566.66, 1291.09), (-1565.82, 1296.78), (-1565.06, 1304.77), (-1564.85, 1311.64)]
RUND = [(-1564.65, 1312.56), (-1564.23, 1313.39), (-1563.48, 1314.23), (-1562.51, 1314.82), (-1561.42, 1315.09), (-1560.3, 1315.04), (-1559.24, 1314.67), (-1558.33, 1314.0), (-1557.66, 1313.1), SW]
HOFWAND = [IN, (-1549.72, 1286.7), (-1551.67, 1277.38), (-1555.07, 1265.07), NO]
TA, TB, TC, TD = (-1517.94, 1294.54), (-1524.54, 1291.77), (-1527.55, 1298.95), (-1520.95, 1301.72)     # Treppenturm: Nordost-, Nordwest-, Südwest-, Südostecke
NEU, NEU_S = (-1504.6, 1300.5), (-1507.45, 1307.24)  # Anbau: Nordost- und Südostecke
GITTER = (-1561.0, 1311.3)                           # Stahlgerüst auf der runden Ecke
LAMELLE_S = 32.6                                     # Beginn der Lamellen auf der Südseite

# Hofseite: Fenstergruppen vom Innenwinkel nach Norden, Schlitze des Treppenhauses
GRUPPEN = [(1.95 + 7.6 * i, 8.2 + 7.6 * i) for i in range(5)]
SCHLITZE = [(41.6, 42.3), (42.75, 43.4), (43.75, 44.45)]
HOF_S = (-1527.97, 1299.95)                          # Südflügel zum Hof beginnt an der Westseite des Treppenturms
SUEDHOF = [(.12, 1.75), (2.0, 7.85), (9.05, 14.3), (15.65, 20.6)]


def leiste(g, w, s0, s1, y0, y1, d, mat='KBand', enden=True):
    """Betonband vor der Wand, folgt auch gekrümmten Wänden"""
    P = w.teil(s0, s1)
    if lmlib.FLACH:
        g.rect(w, s0, s1, y0, y1, .025, mat, **N0)
        return
    g.sweep(mat, P, [(0, y0), (d, y0), (d, y1), (0, y1)], smooth=False, caps=enden, **N0)


def fensterband(g, w, s0, s1, y0, y1, feld_=.80, sprosse=.52, raum=0, t=.15):
    """weiße Stahlfenster dicht an dicht. sprosse = Höhe des Querholms als Anteil, 0 = keiner"""
    e = -t if not lmlib.FLACH else .02
    laibung(g, w, s0, s1, y0, y1, t, 'KBand')
    n = max(1, int(round((s1 - s0) / feld_)))
    S_ = np.linspace(s0, s1, n + 1)
    paar = 6 if lmlib.FLACH else 3 if lmlib.GROB else 2
    for i in range(0, n, paar):
        g.scheibe_raum(w, S_[i], S_[min(n, i + paar)], y0, y1, e, raum)
    m = y0 + (y1 - y0) * sprosse
    if lmlib.FLACH:
        return
    b = .045
    if lmlib.GROB:
        for i, s in enumerate(S_[1:-1]):
            if i % 2:
                g.rect(w, s - .07, s + .07, y0, y1, e + .03, 'KFensterW', **N0)
        return
    for s in S_:
        a, c = max(s0, s - b * 1.5), min(s1, s + b * 1.5)
        g.box(w, a, c, y0, y1, e, e + .085, 'KFensterW', faces='flr', **N0)
    for a, c in zip(S_[:-1], S_[1:]):
        L = [(y0, y0 + b * 1.6), (y1 - b * 1.6, y1)] + ([(m - b, m + b)] if sprosse else [])
        for u, o in L:
            g.box(w, a + b * 1.5, c - b * 1.5, u, o, e, e + .06, 'KFensterW', faces='ftb', **N0)


def baender(g, w, s0, s1, reihen, **k):
    """ununterbrochene Fensterbänder mit Sturz und Sohlbank"""
    for y0, y1 in reihen:
        fensterband(g, w, s0, s1, y0, y1, **k)
        leiste(g, w, s0 - .22, s1 + .02, y1, y1 + .30, .07)
        leiste(g, w, s0 - .22, s1 + .02, y0 - .24, y0, .11)
        if not lmlib.GROB:
            g.box(w, s0 - .22, s0, y0, y1, -.02, .06, 'KBand', faces='flr', **N0)


# ---------- Straßenseite
def strasse(g):
    w = wand(*BOGEN_W, *RUND, glatt=True)
    s0 = 1.55
    F = REIHEN + [ERD_W]
    feld(g, w, 0, w.L, ERDE, KRONE, 'KKlinker', ops=[loch(s0, w.L - .02, *q, tief=False) for q in F])
    baender(g, w, s0, w.L - .02, F)
    # Kellerfenster knapp über dem Gehweg
    if not lmlib.GROB:
        for s in (6.0, 8.4, 10.8, 30.0, 34.5, 39.0):
            g.box(w, s, s + 1.5, 10.95, 11.40, -.02, .03, 'KDunkel', faces='f', **N0)
    return w


def sued(g):
    w = wand(SW, SO)
    s1 = 29.95
    feld(g, w, 0, LAMELLE_S, VORDACH[1], KRONE, 'KKlinker', ops=[loch(.02, s1, *q, tief=False) for q in REIHEN])
    baender(g, w, .02, s1, REIHEN)
    if not lmlib.GROB:
        for y0, y1 in REIHEN:
            g.box(w, s1, s1 + .22, y0 - .24, y1 + .30, -.02, .07, 'KBand', faces='flr', **N0)
    # braunrote Lamellen vor dem östlichen Teil, dahinter heller Putz
    g.rect(w, LAMELLE_S, w.L, VORDACH[1], KRONE, 0, 'KPutzF', **N0)
    stabfeld(g, w, LAMELLE_S + .06, w.L - .04, VORDACH[1] + .05, KRONE - .05, .36, .09, .30, dicht=True)
    ladebuehne(g, w)
    return w


def stabfeld(g, w, s0, s1, y0, y1, teilung, breit, tief, riegel=(), dicht=False):
    """senkrechte Stäbe aus braunrotem Blech vor der Wand"""
    if lmlib.FLACH:
        g.rect(w, s0, s1, y0, y1, .20, 'KLamelleR' if dicht else 'KStabF', **N0)
        return
    n = max(1, int(round((s1 - s0) / teilung)))
    if lmlib.GROB:
        n = max(1, n // 2)
        breit *= 1.8
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        g.box(w, s - breit / 2, s + breit / 2, y0, y1, tief - .14, tief, 'KLamRot', faces='flr', **N0)
    for y in riegel:
        g.box(w, s0, s1, y - .07, y + .07, .02, tief - .14, 'KPutzF', faces='ftb', **N0)


def pfeilerwand(g, w, s0, s1, y0, y1, oeff, mat='KZiegelL'):
    """Erdgeschoss hinter der Ladebühne: gelber Klinker, große Glastore"""
    feld(g, w, s0, s1, y0, y1, mat, ops=[loch(a, b, u, o, tief=False) for a, b, u, o in oeff])
    for a, b, u, o in oeff:
        e = -.32 if not lmlib.FLACH else .02
        laibung(g, w, a, b, u, o, .32, mat, 'lrt')
        g.scheibe_raum(w, a, b, u, o, e, 4)
        if lmlib.GROB:
            continue
        n = max(2, int(round((b - a) / .95)))
        for i in range(n + 1):
            s = a + (b - a) * i / n
            g.box(w, max(a, s - .035), min(b, s + .035), u, o, e, e + .08, 'KStahlF', faces='flr', **N0)
        for y in (u + .04, u + 2.45, o - .05):
            g.box(w, a, b, y - .04, y + .04, e, e + .07, 'KStahlF', faces='ftb', **N0)


def ladebuehne(g, w):
    """Bühne und Betondach laufen an der Südseite entlang und um die Südostecke nach Norden"""
    ost = wand(SO, ON)
    a0 = 2.0                                                            # die runde Ecke steht davor
    oS = [(2.1, 5.3, RAMPE, 14.9)] + [(6.9 + 4.55 * i, 10.0 + 4.55 * i, RAMPE, 14.9) for i in range(8)]
    pfeilerwand(g, w, 0, w.L, ERDE, VORDACH[1], oS)
    oO = [(2.0, 6.2, RAMPE, 14.9), (7.9, 12.1, RAMPE, 14.9)]
    pfeilerwand(g, ost, 0, ost.L, ERDE, VORDACH[1], oO)
    T, D = 3.5, 5.0                                                     # Tiefe der Bühne und des Dachs
    A, B, C = np.array(punkt(SW)), np.array(punkt(SO)), np.array(punkt(ON))
    ts, to = (B - A) / np.hypot(*(B - A)), (C - B) / np.hypot(*(C - B))
    ns, no = np.array([-ts[1], ts[0]]), np.array([-to[1], to[0]])
    def ecke(d):                                                        # Schnitt der beiden verschobenen Fluchten
        M_ = np.array([ts, -to]).T
        l = np.linalg.solve(M_, (B + no * d) - (A + ns * d))
        return A + ns * d + ts * l[0]
    def rand(d, s=0.0):
        return [tuple(A + ts * (a0 + s) + ns * d), tuple(ecke(d)), tuple(C + no * d)]
    def plattform(d, y0, y1, mat, oben, unten=None):
        P, I = rand(d), rand(0.0)
        g.sweep(mat, [I[0]] + P + [I[2]], [(0, y0), (0, y1)], smooth=False, **N0)
        for a, b, c, e in ((I[0], I[1], P[1], P[0]), (I[1], I[2], P[2], P[1])):
            g.poly(oben, [(x, y1, z) for x, z in (a, b, c, e)], n=(0, 1, 0), **N0)
            if unten and not lmlib.FLACH:
                g.poly(unten, [(x, y0, z) for x, z in (a, b, c, e)], n=(0, -1, 0), **N0)
    plattform(T, ERDE, RAMPE, 'KPutzF', 'KBetonB')
    if not lmlib.GROB:
        P = rand(T)
        g.sweep('KStahl', [tuple(A + ts * a0)] + P + [tuple(C)], [(.02, RAMPE - .22), (.02, RAMPE + .01), (-.10, RAMPE + .01)], smooth=False, **N0)
        g.kol([rand(0)[0], rand(0)[1], rand(0)[2], P[2], P[1], P[0]], ERDE, RAMPE)
    plattform(D, VORDACH[1] - .22, VORDACH[1], 'KBetonB', 'KBetonB', 'KBetonB')
    if lmlib.FLACH:
        return
    # Randbalken, Kragbalken im Pfeilertakt und ein Längsbalken in der Mitte
    P = rand(D)
    g.sweep('KBetonB', P, [(0, VORDACH[0]), (0, VORDACH[1] - .2)], smooth=False, **N0)
    g.sweep('KBetonB', P, [(-.22, VORDACH[1] - .2), (-.22, VORDACH[0]), (0, VORDACH[0])], smooth=False, **N0)
    L = float(np.hypot(*(B - A)))
    bal = [(A + ts * s, ns) for s in np.arange(a0 + .6, L + .1, 4.55)] + [(B + to * s, no) for s in (1.6, 7.0, 12.6)]
    for p, n in bal:
        t = np.array([n[1], -n[0]])
        v = Wand([tuple(p - t * .16), tuple(p + t * .16)])
        v = v if v.n[0] @ n > 0 else Wand([tuple(p + t * .16), tuple(p - t * .16)])
        g.box(v, 0, v.L, VORDACH[0] - .25, VORDACH[1] - .2, 0, D - .2, 'KBetonB', faces='flrb', **N0)
    E_ = np.array(ecke(D - .15))                                        # Balken über Eck
    t_ = (E_ - B) / np.hypot(*(E_ - B))
    q_ = np.array([-t_[1], t_[0]])
    v = Wand([tuple(B + q_ * .16), tuple(B - q_ * .16)])
    v = v if v.n[0] @ t_ > 0 else Wand([tuple(B - q_ * .16), tuple(B + q_ * .16)])
    g.box(v, 0, v.L, VORDACH[0] - .25, VORDACH[1] - .2, 0, float(np.hypot(*(E_ - B))), 'KBetonB', faces='flrb', **N0)
    if lmlib.GROB:
        return
    M_ = rand(D * .52)
    for d in (.12, -.12):
        g.sweep('KBetonB', M_ if d > 0 else M_[::-1], [(.12, VORDACH[0] - .05), (.12, VORDACH[1] - .2)], smooth=False, **N0)
    # Glasbausteine im Dach zwischen den Balken, Leuchtstoffröhren am Längsbalken
    for i, s in enumerate(np.arange(a0 + .6, L - 4.6, 4.55)):
        for d0, d1 in ((.45, 2.2), (2.95, 4.5)):
            for u, o in ((.7, 2.15), (2.45, 3.9)):
                E = [A + ts * (s + q) + ns * d for q, d in ((u, d0), (o, d0), (o, d1), (u, d1))]
                g.poly('KGlasstein', [(p[0], VORDACH[1] - .235, p[1]) for p in E], n=(0, -1, 0), **N0)
                g.poly('KGlasstein', [(p[0], VORDACH[1] + .012, p[1]) for p in E], n=(0, 1, 0), **N0)
    # Treppe am Westende der Bühne
    for i in range(7):
        q = A + ts * (a0 - .28 * (i + 1)) + ns * 2.1
        kasten(g, (q[0] + MITTE[0] + ts[0] * .14, q[1] + MITTE[1] + ts[1] * .14), ts, .28, 1.5, ERDE, RAMPE - .165 * (i + 1), 'KRost')


# ---------- Ostteil
def ostseite(g):
    w = wand(SO, ON)
    F = []
    for y0, y1 in REIHEN:
        F += [(1.5, 6.68, y0 - .07, y1 + .08), (7.9, 13.08, y0 - .07, y1 + .08)]
    feld(g, w, 0, w.L, VORDACH[1], KRONE, 'KPutzF', ops=[loch(*q, tief=False) for q in F])
    for a, b, y0, y1 in F:
        e = -.14 if not lmlib.FLACH else .02
        laibung(g, w, a, b, y0, y1, .14, 'KPutzF')
        n = 7
        k = 7 if lmlib.FLACH else 1
        for i in range(0, n, k):
            g.scheibe_raum(w, a + (b - a) * i / n, a + (b - a) * (i + k) / n, y0, y1, e, 0)
        if lmlib.GROB:
            continue
        for i in range(n + 1):
            s = a + (b - a) * i / n
            g.box(w, max(a, s - .09), min(b, s + .09), y0, y1, e, e + .09, 'KPutzF', faces='flr', **N0)
        g.box(w, a, b, y0 + .72, y0 + .82, e, e + .07, 'KStahlF', faces='ftb', **N0)
    stabfeld(g, w, .05, w.L - .05, VORDACH[1] + .05, KRONE - .05, .36, .09, .30, [q[0] - 1.0 for q in REIHEN] + [KRONE - .5])


def neubau_hof(g):
    """Raster aus Stahl und Glas zwischen Nordostecke und Treppenturm"""
    w = wand(NEU, TA)
    y0, y1 = 15.4, NEU_D
    Y = [15.9, 20.1, 23.95, 27.9, 31.95, 36.35]
    felder = [(1.3, 7.1), (8.25, 13.9)]
    ops = [(a, b, u + .12, o - .12) for a, b in felder for u, o in zip(Y[:-1], Y[1:])]
    feld(g, w, 0, w.L, y0, NEU_D, 'KPutzF', ops=[loch(*q, tief=False) for q in ops])
    feld(g, w, 0, w.L, ERDE, y0, 'KPutzD')
    for a, b, u, o in ops:
        e = -.16 if not lmlib.FLACH else .02
        laibung(g, w, a, b, u, o, .16, 'KPutzF')
        n = 6
        k = 6 if lmlib.FLACH else 2
        for i in range(0, n, k):
            g.scheibe_raum(w, a + (b - a) * i / n, a + (b - a) * (i + k) / n, u, o, e, 0)
        if lmlib.GROB:
            continue
        for i in range(n + 1):
            s = a + (b - a) * i / n
            g.box(w, max(a, s - .05), min(b, s + .05), u, o, e, e + .08, 'KPutzF', faces='flr', **N0)
        g.box(w, a, b, u + (o - u) * .33 - .04, u + (o - u) * .33 + .04, e, e + .07, 'KPutzF', faces='ftb', **N0)
    if not lmlib.FLACH:
        for a, b in felder:                                             # dunkle Schwerter vor den Scheiben
            n = 5 if not lmlib.GROB else 3
            for i in range(n + 1):
                s = a + (b - a) * i / n
                g.box(w, s - .045, s + .045, y0 - .25, NEU_D - .35, .06, .30, 'KStahlF', faces='flr', **N0)
    if not lmlib.GROB:
        for s in (4.0, 9.2):
            g.box(w, s - .3, s + .3, 13.75, 13.85, 0, .35, 'KStahlF', **N0)


def anbau(g):
    """übrige Seiten und Dach des Anbaus: Osten mit Lamellen, Süden nur über dem Dach des Hauptbaus sichtbar"""
    ost, sued_, zw = wand(NEU_S, NEU), wand(TD, NEU_S), wand(ON, NEU_S)
    g.rect(ost, 0, ost.L, ERDE, 15.4, 0, 'KPutzD', **N0)
    g.rect(ost, 0, ost.L, 15.4, NEU_D, 0, 'KPutzF', **N0)
    g.rect(zw, 0, zw.L, ERDE, NEU_D, 0, 'KPutzF', **N0)
    g.rect(sued_, 0, sued_.L, TERRASSE, NEU_D, 0, 'KPutzF', **N0)
    stabfeld(g, ost, .1, ost.L - .1, 15.5, NEU_D - .05, .36, .09, .30, [q[0] - 1.0 for q in REIHEN] + [NEU_D - .5])
    P = [punkt(p) for p in (TD, NEU_S, NEU, TA)]
    g.sweep('KBlechG', P, [(.04, NEU_D - .12), (.04, NEU_D + .05), (-.30, NEU_D + .05)], closed=True, smooth=False, **N0)
    g.poly('KDachF', [(x, NEU_D + .04, z) for x, z in P], n=(0, 1, 0), **N0)
    w = wand(NEU, TA)
    reling(g, w, .3, w.L - .3, NEU_D, -.5)


def fluchttreppe(g):
    """Stahltreppe vor der Nordostecke, sechs Läufe mit gerundeten Podesten"""
    if lmlib.FLACH:
        return
    w = wand(NEU_S, NEU)
    YP = [RAMPE - .15, 16.1, 20.1, 23.9, 27.7, 31.0]
    # Stützen aus zwei Ansichten geschnitten: drei 4,65 m vor der Wand, eine an der Nordostecke
    d0, d1, sS, sL, sR = .35, 4.45, -.6, 2.7, 6.9
    st = 'KStahl'
    for s, d in ((sS, 4.65), (sL, 4.65), (sR + .25, 4.65), (sR - .1, .12)):
        x, z = w.xz(s, d)
        stab(g, (x, 10.4, z), (x, YP[-1] + 1.2, z), .11, st, 6)
    for i, y in enumerate(YP):
        g.box(w, sS, sL, y - .20, y, d0, d1, 'KRost', **N0)
        if i:                                                           # rundes Zwischenpodest auf halber Höhe
            m = (YP[i - 1] + y) / 2
            c = np.array(w.xz(sR, (d0 + d1) / 2))
            t, n = w.t[-1], w.n[-1]
            r = (d1 - d0) / 2
            K = [c + n * r * math.cos(a) + t * r * math.sin(a) for a in np.linspace(0, math.pi, 4 if lmlib.GROB else 10)]
            g.poly('KRost', [(p[0], m, p[1]) for p in K], n=(0, 1, 0), **N0)
            g.poly('KRost', [(p[0], m - .18, p[1]) for p in K], n=(0, -1, 0), **N0)
            for p, q in zip(K[:-1], K[1:]):                              # Randblech, sonst sieht man zwischen die beiden Flächen
                v = Wand([p, q])
                if v.n[0][0] * (p[0] - c[0]) + v.n[0][1] * (p[1] - c[1]) < 0:
                    v = Wand([q, p])
                g.rect(v, 0, v.L, m - .18, m, 0, 'KRost', **N0)
            if not lmlib.GROB:
                for h in (.35, .70, 1.05):
                    g.tube(st, [(p[0], m + h, p[1]) for p in K], .02, 4, **N0)
                for p in K[1:-1:2]:
                    stab(g, (p[0], m, p[1]), (p[0], m + 1.05, p[1]), .022, st, 4)
            for a, b, ya, yb in (((sL, d1 - .95), (sR, d1 - .95), YP[i - 1], m), ((sR, d0 + .95), (sL, d0 + .95), m, y)):
                nst = 12
                for q in (-.85, .85):
                    A_, B_ = w.xz(a[0], a[1] + q), w.xz(b[0], b[1] + q)
                    g.tube(st, [(A_[0], ya - .12, A_[1]), (B_[0], yb - .12, B_[1])], .07, 4, **N0)
                    if not lmlib.GROB:
                        for h in (.55, 1.0):
                            g.tube(st, [(A_[0], ya + h, A_[1]), (B_[0], yb + h, B_[1])], .02, 4, **N0)
                if lmlib.GROB:
                    continue
                for k in range(1, nst):
                    s = a[0] + (b[0] - a[0]) * k / nst
                    y_ = ya + (yb - ya) * k / nst
                    g.box(w, s - .14, s + .14, y_ - .04, y_, a[1] - .85, a[1] + .85, 'KRost', faces='flrtb', **N0)
        if not lmlib.GROB:
            E = [w.xz(sS, d0), w.xz(sS, d1), w.xz(sL, d1)]
            for h in (.35, .70, 1.05):
                g.tube(st, [(x, y + h, z) for x, z in E], .02, 4, **N0)


def treppenturm(g):
    """Ziegelturm zwischen Neubau und Hofseite des Südflügels, ragt über das Dach"""
    R_ = [TA, TB, TC, TD]
    fuss = [ERDE, ERDE, TERRASSE, NEU_D]
    for i in range(4):
        w = wand(R_[i], R_[(i + 1) % 4])
        # Westseite: ein durchgehender Schlitz, daneben je Geschoss ein kleines Fenster (auf den Fotos nur streifend zu sehen)
        F = [(4.5, 5.4, y0, y1) for y0, y1 in ([STAFFEL] + REIHEN)] + [(1.5, 2.2, 17.4, 43.2)] if i == 1 else []
        feld(g, w, 0, w.L, fuss[i], TURM_N, 'KKlinkerH', ops=[loch(*q, tief=False) for q in F])
        for q in F:
            fensterband(g, w, *q, .9)
        if i == 0:
            g.box(w, .55, 1.65, 10.6, 12.75, -.02, .04, 'KPutzD', faces='flrt', **N0)
    P = [punkt(p) for p in R_]
    g.sweep('KDachT', P, [(.06, TURM_N - .16), (.06, TURM_N + .06), (-.30, TURM_N + .06)], closed=True, smooth=False, **N0)
    g.poly('KDachF', [(x, TURM_N + .05, z) for x, z in P], n=(0, 1, 0), **N0)


# ---------- Hof und Nordgiebel
def hofseite(g):
    w = wand(*HOFWAND, glatt=True)
    v = wand(HOF_S, IN)
    alle = [STAFFEL] + REIHEN
    y0 = HOFDACH[0]
    for q, gr, e in ((w, GRUPPEN, SCHLITZE[0][0] - 2.2), (v, SUEDHOF, v.L)):
        ops = [loch(a, b, *r, tief=False) for a, b in gr for r in alle]
        if q is w:
            ops += [loch(a, b, 17.45, 34.5, tief=False) for a, b in SCHLITZE]
        feld(g, q, 0, q.L, y0, DACH, 'KKlinker', ops=ops)
        ende = gr[-1][1] + .25 if q is w else q.L
        for k, (u, o) in enumerate(alle):
            for a, b in gr:
                fensterband(g, q, a, b, u, o, .82, 0 if k == 0 else .50)
            leiste(g, q, 0, ende, o, o + .28, .07)
            leiste(g, q, 0, ende, u - .20, u, .10)
            # Pfeiler zwischen den Gruppen aus dunklem Klinker
            K = [0.0] + [x for a, b in gr for x in (a, b)] + [ende - .25 if q is w else q.L]
            for a, b in zip(K[::2], K[1::2]):
                if b - a > .3:
                    g.rect(q, a, b, u, o, .012 if not lmlib.FLACH else .03, 'KKlinkerD', **N0)
            if not lmlib.GROB and q is w:
                g.box(q, ende - .25, ende, u, o, -.02, .06, 'KBand', faces='flr', **N0)
    # drei Treppenhausschlitze mit Betonrahmen
    a, b = SCHLITZE[0][0], SCHLITZE[-1][1]
    for s0, s1 in SCHLITZE:
        laibung(g, w, s0, s1, 17.45, 34.5, .20, 'KBand')
        g.scheibe_raum(w, s0, s1, 17.45, 34.5, -.20 if not lmlib.FLACH else .02, 2)
        if not lmlib.GROB:
            for y in np.arange(18.2, 34.0, 1.95):
                g.box(w, s0, s1, y - .10, y + .10, -.20, -.10, 'KBand', faces='ftb', **N0)
    R_ = [a - .22] + [x for s0, s1 in SCHLITZE for x in (s0, s1)] + [b + .22]
    for u, o in zip(R_[::2], R_[1::2]):
        g.box(w, u, o, 17.2, 34.75, -.02, .07, 'KBand', faces='flrtb', **N0)
    # Erdgeschoss: dunkle Glasfront unter einem flachen Dach
    for q, l in ((w, NO), (v, IN)):
        e = -.30 if not lmlib.FLACH else 0
        n = int(round(q.L / 3.6))
        for i in range(n):
            s0, s1 = q.L * i / n, q.L * (i + 1) / n
            if i % 5 == 4:
                g.box(q, s0, s1, ERDE, y0, e, e + .1, 'KKlinkerD', faces='flr', **N0)
                continue
            g.rect(q, s0, s1, ERDE, 10.95, e + .05, 'KStahlF', **N0)
            g.scheibe_raum(q, s0, s1, *((10.95, y0 - .35) if lmlib.FLACH else (10.80, y0 - .20)), e, 4)
            g.rect(q, s0, s1, y0 - .35, y0, e + .05, 'KStahlF', **N0)
            if not lmlib.GROB:
                for s in (s0, (s0 * 2 + s1) / 3, (s0 + s1 * 2) / 3):
                    g.box(q, s, s + .08, 10.95, y0 - .35, e, e + .08, 'KStahlF', faces='flr', **N0)
    P = w.teil(0, w.L) if not lmlib.FLACH else [punkt(p) for p in HOFWAND]
    P = v.teil(0, v.L)[:-1] + [tuple(p) for p in P]
    t = 4.5                                                             # Tiefe des Vordachs aus dem Laserscan
    Q = np.array(P)
    if lmlib.FLACH:
        g.sweep('KBetonB', P, [(0, y0), (t, y0), (t, HOFDACH[1]), (0, HOFDACH[1])], smooth=False, **N0)
    else:
        g.sweep('KBetonB', P, [(-.36, y0), (0, y0), (t, y0 + .12), (t, HOFDACH[1]), (0, HOFDACH[1] + .08)], smooth=False, caps=True, **N0)
    return w, v


def giebel(g):
    w = wand(NO, NW)
    F = [(a, a + 2.55, y0, y1) for y0, y1 in REIHEN for a in (5.3, 9.55)]
    feld(g, w, 0, w.L, ERDE, KRONE, 'KKlinker', ops=[loch(*q, tief=False) for q in F])
    feld(g, w, 0, w.L - 2.4, KRONE, DACH, 'KKlinker')
    for q in F:
        fensterband(g, w, *q, .85)
    for y0, y1 in REIHEN:
        leiste(g, w, 4.65, 13.4, y1, y1 + .32, .14)
        leiste(g, w, 4.65, 13.4, y0 - .30, y0, .14)
    # Eingang: Betonrahmen mit Tür und hohem Sprossenfenster unter einem langen Vordach
    g.box(w, 4.1, w.L + .1, 15.55, 15.95, 0, 1.5, 'KBand', **N0)
    g.box(w, 7.35, 13.45, 10.6, 15.35, 0, .22, 'KBand', faces='flrt', **N0)
    e = .23
    g.scheibe_raum(w, 10.2, 12.9, 11.3, 14.6, e, 2)
    g.rect(w, 7.95, 9.35, 10.75, 14.6, e, 'KFensterW', **N0)
    if not lmlib.GROB:
        for s in np.linspace(10.2, 12.9, 6):
            g.box(w, s - .05, s + .05, 11.3, 14.6, e, e + .06, 'KFensterW', faces='flr', **N0)
        for y in (11.35, 13.6, 14.55):
            g.box(w, 10.2, 12.9, y - .05, y + .05, e, e + .05, 'KFensterW', faces='ftb', **N0)
        g.rect(w, 8.2, 9.1, 13.3, 14.4, e + .01, 'KGlasD', **N0)


# ---------- Dach
def dach(g):
    w = wand(*BOGEN_W, *RUND, glatt=True)
    aussen = w.teil(0, w.L) + [punkt(p) for p in (SO, ON)]
    # Betongesims mit Blech als Mauerkrone zur Straße und im Osten
    g.sweep('KBand', aussen, [(0, KRONE - .30), (.16, KRONE - .26), (.16, KRONE), (-.35, KRONE)], smooth=False, **N0)
    g.sweep('KDachT', aussen, [(.19, KRONE), (.19, KRONE + .09), (-.36, KRONE + .09), (-.36, TERRASSE)], smooth=False, **N0)
    ganz = w.teil(0, w.L) + [punkt(p) for p in (SO, ON, TD, TC, HOF_S, IN, *HOFWAND[1:])]
    g.dach('KDachF', [(x, TERRASSE, z) for x, z in ganz], **N0)
    # Staffelgeschoss: zur Straße 2,3 m zurück, im Osten 3,6 m, zum Hof bündig
    r = wand(*BOGEN_W[:-1], glatt=True)
    WS = r.teil(0, r.L - 1.0, -2.3)
    s = wand(SW, SO)
    n0, t0 = np.array(s.n[0]), np.array(s.t[0])
    SS = [tuple(np.array(s.xz(0, -1.9)) - t0 * 4.6), tuple(np.array(s.xz(0, -1.9)) + t0 * (s.L - 3.6))]
    west, sf = Wand(WS, glatt=True, ds=1.6), Wand(SS)
    m = Wand([WS[-1], SS[0]])
    # Ostkante: 3,6 m hinter der Wand nach Norden bis an den Anbau
    o, nd = wand(SO, ON), wand(TD, NEU_S)
    d = np.array(o.t[0])
    M_ = np.array([d, -np.array(nd.t[0])]).T
    k = np.linalg.solve(M_, np.array(nd.p[0]) - np.array(SS[1]))
    E_ = tuple(np.array(SS[1]) + d * k[0])
    ost = Wand([SS[1], E_])
    for q in (west, m, ost):
        g.rect(q, 0, q.L, TERRASSE, DACH, 0, 'KKlinker', **N0)
    schlitz = (33.15, 33.75)
    feld(g, sf, 0, sf.L, TERRASSE, DACH, 'KKlinker', ops=[loch(5.1, 40.5, *schlitz, tief=False)])
    fensterband(g, sf, 5.1, 40.5, *schlitz, 1.1, 0)
    leiste(g, sf, 4.8, 40.8, schlitz[1], schlitz[1] + .22, .08)
    ring_ = [tuple(p) for p in west.p] + [tuple(p) for p in SS] + [E_, punkt(TD), punkt(TC), punkt(HOF_S), punkt(IN)] + [punkt(p) for p in HOFWAND[1:]]
    ring_ = [p for i, p in enumerate(ring_) if i == 0 or np.hypot(*(np.array(p) - ring_[i - 1])) > .25]
    g.sweep('KDachT', ring_, [(.0, DACH - .10), (.28, DACH - .06), (.28, DACH + .10), (-.3, DACH + .12)], closed=True, smooth=False, **N0)
    g.dach('KDachF', [(x, DACH + .10, z) for x, z in ring_], **N0)
    # Zwei Aufbauten aus Klinker und der weiße Technikkasten, Lage und Höhe (39,0) nach dem Laserscan
    kasten(g, (-1555.18, 1294.37), (.85, 6.23), 6.3, 4.7, DACH, 39.0, 'KKlinkerH', 'KDachF')
    E2 = kasten(g, (-1528.85, 1305.44), (6.13, .87), 6.2, 3.9, DACH, 39.0, 'KKlinkerH', 'KDachF')
    kasten(g, (-1561.0, 1261.2), (NW[1] - SW[1], SW[0] - NW[0]), 5.8, 2.6, DACH, 39.0, 'KPutzW', 'KDachF')
    if not lmlib.GROB:
        for i in range(4):                                              # Fenster zur Straße hin, sonst geschlossen
            v = Wand([E2[i], E2[(i + 1) % 4]])
            if v.n[0][1] > .7:
                g.box(v, 2.2, 4.0, 36.7, 38.1, 0, .07, 'KBand', faces='flrtb', **N0)
                g.rect(v, 2.35, 3.85, 36.85, 37.95, .08, 'KGlasD', **N0)
    if not lmlib.GROB:
        for x, z in ((-1561.0, 1259.0), (-1556.5, 1265.2), (-1556.0, 1280.0), (-1538.0, 1306.0)):
            fangstange(g, (x, z), DACH, DACH + 3.2)


def gitterturm(g):
    """Stahlgerüst auf der runden Ecke: Betonkopf, acht Stiele mit Ringen, runde Scheibe, Mast"""
    x, z = punkt(GITTER)
    n = 10 if lmlib.FLACH else 16 if lmlib.GROB else 40
    g.lathe('KBand', (x, z), [(1.75, TERRASSE), (1.75, KRONE + .55), (0, KRONE + .56)], n, **N0)
    g.lathe('KPutzF', (x, z), [(1.25, KRONE + .5), (1.25, KRONE + 2.6), (0, KRONE + 2.61)], 8, **N0)
    r, y0, y1 = 1.60, KRONE + .4, 41.85
    m = 8
    P = [(x + r * math.cos(2 * math.pi * (i + .5) / m), z + r * math.sin(2 * math.pi * (i + .5) / m)) for i in range(m)]
    d = .075 if not lmlib.GROB else .10
    if lmlib.FLACH:
        g.lathe('KStahlG', (x, z), [(r, y0), (r, y1)], 8, **N0)
    else:
        for a, b in P:
            g.tube('KStahlF', [(a, y0, b), (a, y1, b)], d, 5, **N0)
        Y = np.linspace(y0 + .2, y1 - .1, 7)
        for y in Y:
            for i in range(m):
                a, b = P[i], P[(i + 1) % m]
                g.tube('KStahlF', [(a[0], y, a[1]), (b[0], y, b[1])], d * .75, 4, **N0)
        if not lmlib.GROB:
            for i in range(m):                                          # leichte Schrägstäbe in jedem zweiten Feld
                a, b = P[i], P[(i + 1) % m]
                for u, o in zip(Y[i % 2:-1:2], Y[1 + i % 2::2]):
                    g.tube('KStahlF', [(a[0], u, a[1]), (b[0], o, b[1])], .022, 4, **N0)
    g.lathe('KStahlF', (x, z), [(0, y1 - .25), (1.2, y1 - .25), (1.90, y1 + .10), (1.95, y1 + .36), (1.0, y1 + .56), (0, y1 + .60)], n, **N0)
    g.tube('KStahlF', [(x, y1 + .5, z), (x, 44.6, z), (x, 46.9, z)], [.06, .05, .025], 5, **N0)


def bau():
    g = Geo()
    strasse(g)
    sued(g)
    ostseite(g)
    neubau_hof(g)
    anbau(g)
    fluchttreppe(g)
    treppenturm(g)
    hofseite(g)
    giebel(g)
    dach(g)
    gitterturm(g)
    if not lmlib.GROB:
        r = [punkt(p) for p in (*BOGEN_W, *RUND, SO, ON, NEU_S, NEU, TA, TB, TC, HOF_S, IN, *HOFWAND[1:])]
        g.kol(r, ERDE, KRONE)
    return g
