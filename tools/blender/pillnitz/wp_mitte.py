"""Wasserpalais, Mittelbau: Festsaal mit Balkon zur Elbe, Portikus zum Lustgarten, Zwischenbauten, Elbgeschoss mit Bögen und Treppenläufen"""
from pillib import *

INFO = info('wp_mitte.glb', 'Mittelbau des Wasserpalais mit Zwischenbauten, Portikus, Podest und den beiden geschwungenen Treppen zur Elbterrasse', flut=.5)
VT, HT = ZV + 1.31, ZH - 1.31                               # Dachkante zur Elbe und zum Garten
XT = XM + 1.31
PZ = -20.38                                                 # Front des Portikus
PX = 6.28
UNTEN = [(0, 12.67), (.35, 12.93), (.7, 13.25), (1.2, 13.8), (1.7, 14.5), (2.2, 15.35), (2.7, 16.45), (3.12, 17.35)]
OBEN = [(2.95, 17.55), (3.3, 17.72), (3.7, 17.97), (4.2, 18.30), (4.7, 18.70), (5.2, 19.15), (5.7, 19.70), (6.2, 20.28), (6.7, 20.86), (7.07, 21.25)]
FIRST = -9.37                                               # First nach DOM1, 0,25 m näher zur Elbe als die Hausmitte
FV, FH = (VT - FIRST) / 7.07, (FIRST - HT) / 7.07           # Einzug je Dachseite
P_UNTEN = [(0, 0, 12.67), (.4, .6, 12.93), (1.0, 1.3, 13.45), (1.6, 2.1, 14.1), (2.3, 3.0, 15.1), (2.9, 3.7, 16.2), (3.3, 4.2, 17.3)]
P_OBEN = [(3.1, 4.0, 17.52), (3.9, 4.9, 17.92), (4.7, 5.7, 18.42), (5.5, 6.4, 19.12), (6.4, 7.1, 20.12), (7.1, 7.6, 20.92), (7.59, 7.9, 21.25)]
ZW = [(0, 12.40), (.5, 12.6), (1.1, 12.95), (2.1, 13.7), (3.1, 14.5), (4.1, 15.35), (5.0, 16.15), (5.31, 16.38)]
PAV = [(0, 12.36), (.6, 12.65), (1.67, 13.3), (2.6, 14.0), (3.55, 15.0), (4.25, 15.9), (4.75, 16.75), (5.1, 17.5), (5.5, 18.4)]      # nur für den Anschluss, Dach in wp_pavillons
TREPPE_UNTEN = -.18


def elbfront(g):
    w = Wand([(-XM, ZV), (XM, ZV)])
    s = lambda x: x + XM
    ops = []
    FO = ('PiFasche', .20)
    for x in (-11.05, -8.4, -3.7, 0, 3.7, 8.4, 11.05):
        m = abs(x) < 5
        ops.append(fenster(g, w, s(x), 1.56 if x == 0 else 1.32 if m else 1.22, PO + .06, 7.18 if m else 7.34, 'seg' if m else 'rect', .24 if m else None, FO if m else ('PiFasche', .13), laden='offen', innen='PiLadenCreme', rows=4, kaempfer=6.35, bank=False, blatt=.72 if m else .57, auf=.12))
        if abs(x) > 11:
            ops.append(fenster(g, w, s(x), 1.15, BO + .02, 10.82, fasche=('PiFasche', .13), laden='offen', innen='PiLadenCreme', rows=3, bank=False, blatt=.55, auf=.12))
        elif abs(x) > 8:
            ops.append(fenster(g, w, s(x), 1.25, 9.35, 10.82, fasche=('PiFasche', .13), laden='offen', innen='PiLadenCreme', rows=2, blatt=.50, auf=.12))
        else:
            ops.append(fenster(g, w, s(x), 1.75 if x == 0 else 1.35, 9.35, 10.72 if x == 0 else 10.82, 'seg' if x == 0 else 'rect', .28 if x == 0 else None, FO, rows=2, cols=3 if x == 0 else 2))
    # Obergeschoss außen auf cremefarbenem Grund, sonst orange
    oben, k = [o for o in ops if o.y0 > 8], (0, XM - 12.41, XM - 7.35, XM + 7.35, XM + 12.41, 2 * XM)
    lochwand(g, w, 0, w.L, PO, 8.45, [o for o in ops if o.y0 < 8], mat='PiOrange', age=.3, ash=0)
    for a, b, mat in zip(k[:-1], k[1:], ('PiOrange', 'PiCreme', 'PiRot', 'PiCreme', 'PiOrange')):
        lochwand(g, w, a, b, 8.45, 11.4, [o for o in oben if a < o.c < b], mat=mat, age=.3, ash=0)
    # gemalte Quaderlisenen und Bildfelder
    for x, b in ((12.72, .62), (9.73, .56), (7.05, .60)):
        for q in (-1, 1):
            for y0, y1 in ((PO, 7.45), (BO, 11.18)):
                g.box(w, s(q * x) - b / 2, s(q * x) + b / 2, y0, y1, 0, .03, 'PiOrangeNut', faces='flr', age=.3, ash=0)
                nuten(g, w, s(q * x) - b / 2, s(q * x) + b / 2, y0, y1, .03)
    for i, (a, b) in enumerate(((-6.28, -4.95), (-2.72, -1.32), (1.32, 2.72), (4.95, 6.28))):
        bildfeld(g, w, s(a), s(b), PO + .12, 7.3, 'himmel_%d' % i, br=.16)
        bildfeld(g, w, s(a), s(b), 9.3, 10.85, 'szene_%d' % i, br=.04)
    balkon(g)


def balkon(g):
    """Schmalseiten, die beiden bemalten Hohlkehlen, Traufe und der durchgehende Balkon vor dem Obergeschoss"""
    P = [(-XM, ZZ), (-XM, ZV), (XM, ZV), (XM, ZZ)]
    for q in (-1, 1):
        x = q * XM
        v = Wand([(x, ZV), (x, ZZ)] if q > 0 else [(x, ZZ), (x, ZV)])
        g.rect(v, 0, v.L, PO, 11.4, 0, 'PiOrangeNut', age=.3, ash=0)
    hohlkehle(g, P, 7.62, BU, 1.42)
    hohlkehle(g, P, 11.38, TR - .1, 1.15, versatz=5.3)
    traufe(g, P, TR - .1, 1.15)
    R = [(-14.48, ZV + 1.42), (14.48, ZV + 1.42), (14.48, ZZ), (-14.48, ZZ)]
    platte(g, R, BU, BO, .12)
    g.poly('PiPlatten', [(x, BO + .012, z) for x, z in R], n=(0, 1, 0), age=.6, ash=1)
    g.boden(R, BO + .01)
    v = Wand([(-14.42, ZZ + .05), (-14.42, ZV + 1.36), (14.42, ZV + 1.36), (14.42, ZZ + .05)])
    gelaender(g, v, 0, v.L, BO + .02)
    # dünne Eisenstützen unter der Balkonkante
    for x in (-13.6, -7.2, 7.2, 13.6):
        g.tube('PiEisen', [(x, PO + .9, ZV + .03), (x, PO + 2.6, ZV + .10), (x, BU - .45, ZV + .85), (x, BU, ZV + 1.32)], .02, 5, **N0)


def zwischen(g, ost, laden=None, berg=False):
    """rechter Zwischenbau; im Westen stehen die Läden offen, im Osten sind sie geschlossen"""
    w = Wand([(XM, ZZ), (XZ, ZZ)])
    c = 15.35 - XM
    F = (GR, .20)
    o1 = fenster(g, w, c, 1.70, PO + .06, 6.62, 'arch', fasche=F, laden=laden or ('zu' if ost else 'offen'), aussen='PiTuer', innen='PiLadenGelb', rows=4, bank=False, kaempfer=6.62, blatt=.78, auf=.20)
    o2 = fenster(g, w, c, 1.55, 9.25, 10.62, 'seg', .28, F, laden='offen', innen='PiLadenOcker', aussen='PiLadenBlau', rows=3, cols=4, seiten=(1,) if ost else (-1, 1), blatt=.68, auf=.18)
    lochwand(g, w, 0, w.L, PO, 11.3, [o1, o2], mat='PiOrangeNut', age=.3, ash=0)
    nuten(g, w, 0, w.L, PO, 8.2, 0, [o1])
    nuten(g, w, 0, w.L, 8.55, 11.1, 0, [o2])
    g.sweep(GR, [(XM, ZZ), (XZ, ZZ)], [(0, 8.18), (.04, 8.2), (.10, 8.34), (.12, 8.42), (.12, 8.48), (0, 8.55)], age=.5, ash=0)
    P = [(XM, ZZ), (XZ, ZZ)]
    hohlkehle(g, P, 11.25, 12.2, 1.05, 'PiFriesOcker', 'fries_b', versatz=2.0)
    traufe(g, P, 12.2, 1.05)
    v, h = ZZ + 1.21, -12.33 - 1.21
    e = np.array(ZW)
    xl = XT - np.interp(e[:, 1], [q[1] for q in UNTEN], [q[0] for q in UNTEN]) - .5
    xr = XZ - 1.21 + np.interp(e[:, 1], [q[1] for q in PAV], [q[0] for q in PAV]) + .5
    k = (v - h) / 2 / e[-1, 0]
    haut(g, np.stack([xl, e[:, 1], v - e[:, 0] * k], 1), np.stack([xr, e[:, 1], v - e[:, 0] * k], 1), 'PiSchiefer', .3)
    haut(g, np.stack([xr, e[:, 1], h + e[:, 0] * k], 1), np.stack([xl, e[:, 1], h + e[:, 0] * k], 1), 'PiSchiefer', .3)
    m = (v + h) / 2
    linie(g, 'PiBlech', [(xl[-1], 16.40, m), (xr[-1], 16.40, m)], .07)
    gaube(g, 15.2, 13.35, v - 1.60, 0, 1.12, 1.12, 2.3, 'rund', wange='PiOckerHell')
    gaube(g, 15.2, 13.35, h + 1.60, 180, 1.12, 1.12, 2.3, 'rund', wange='PiOckerHell')
    turm(g, 15.2, 16.28, m, .72, .48, .78, 'spitz')
    rohr_(g, XZ - .02, ZZ, PO, 12.35, -.35, 1.0)
    # Gartenseite: unten Bogentür, darüber Bogenfenster hinter der Galerie
    z = -12.33
    w = Wand([(XZ, z), (XM, z)])
    c = XZ - 15.35
    # Breite 1,72 und Scheitel 7,78 aus beiden Gartenfotos; am Bergpalais ist die östliche Tür geöffnet, die Läden sind gelb
    o1 = fenster(g, w, c, 1.72, PO + .06, 6.92, 'arch', fasche=F, laden='offen' if berg and ost else 'zu', aussen='PiTuer', innen='PiLadenGelb', rows=5, cols=4, bank=False, kaempfer=6.92, blatt=.80, auf=.20)
    o2 = fenster(g, w, c, 1.6, BO + .1, 10.55, 'seg', .30, F, rows=3, cols=3, bank=False)
    lochwand(g, w, 0, w.L, 2.6, 11.3, [o1, o2], mat='PiOrangeNut', age=.3, ash=0)
    nuten(g, w, 0, w.L, PO, 11.1, 0, [o1, o2])
    P = [(XZ, z), (XM, z)]
    hohlkehle(g, P, 11.25, 12.2, 1.05, 'PiFriesOcker', 'fries_b', versatz=9.0)
    traufe(g, P, 12.2, 1.05)


def gartenfront(g, berg=False):
    """rechte Hälfte der Gartenseite neben dem Portikus. Am Bergpalais Einfassungen ocker, Felder heller rot, Läden cremefarben und offen"""
    w = Wand([(XM, ZH), (PX, ZH)])
    s = lambda x: XM - x
    F = ('PiOcker' if berg else 'PiFasche', .20)
    L = dict(laden='offen', innen='PiLadenCreme', blatt=.52) if berg else dict(laden='zu', aussen='PiTuer')
    ops = []
    for i, x in enumerate((11.05, 8.25)):
        ops.append(fenster(g, w, s(x), 1.25, 4.9, 7.4, fasche=F, rows=4, **L))
        ops.append(fenster(g, w, s(x), 1.25, 9.45, 10.9, fasche=F, rows=2))
    lochwand(g, w, 0, w.L, PO - .1, 11.4, ops, mat='PiCreme', age=.3, ash=0)
    for i, x in enumerate((11.05, 8.25)):
        bildfeld(g, w, s(x) - .72, s(x) + .72, 7.98, 8.86, 'szene_%d' % (2 * i), 'PiBildRot' if berg else 'PiFriesRot', F[0], .02, .06)
    for x, b in ((12.78, .52), (6.72, .62)):
        g.box(w, s(x) - b / 2, s(x) + b / 2, PO, 11.22, 0, .03, 'PiOrangeNut', faces='flr', age=.3, ash=0)
        nuten(g, w, s(x) - b / 2, s(x) + b / 2, PO + .42, 11.22, .03)
    g.sweep('PiStein', [(XM, -12.33), (XM, ZH), (PX, ZH)], [(.10, PO - .1), (.10, PO + .36), (.03, PO + .42), (0, PO + .42)], age=.5, ash=0)
    v = Wand([(XM, -12.33), (XM, ZH)])
    o = fenster(g, v, v.L / 2 + .2, 1.15, 4.9, 7.4, fasche=F, rows=4, **L)
    lochwand(g, v, 0, v.L, PO - .1, 11.4, [o], mat='PiOrangeNut', age=.3, ash=0)
    nuten(g, v, 0, v.L, PO + .42, 11.2, 0, [o])


def portikus(g, wand='PiGruen', berg=False):
    """Loggia. Am Bergpalais (Foto von Süden) stehen die Türläden offen und decken die unteren Wandfelder, Einfassungen hell, Bilder auf Creme"""
    w = Wand([(PX, ZH), (-PX, ZH)])
    s = lambda x: PX - x
    F = ('PiWeiss', .20) if berg else ('PiFasche', .24)
    L = lambda m: dict(laden='offen', innen='PiLadenCreme', blatt=.84 if m else .74) if berg else dict(laden='zu', aussen='PiTuer')
    B, R = ('PiBildCreme', 'PiWeiss') if berg else ('PiBildGruen', 'PiGruenRand')
    ops = []
    for x in (-3.65, 0, 3.65):
        m = x == 0
        ops.append(fenster(g, w, s(x), 1.7 if m else 1.5, PO + .05, 7.2 if m else 6.95, 'seg', .55 if m else .42, F, rows=5, cols=4, dep=.32, bank=False, kaempfer=6.3, **L(m)))
        ops.append(fenster(g, w, s(x), 1.75 if m else 1.35, 9.45, 10.6 if m else 10.78, 'seg' if m else 'rect', .24, F, rows=2, cols=4 if m else 3))
        if not m:                                            # über den Seitentüren ein gemaltes Feld
            continue
        # geschweifte Verdachung über der Mitteltür
        b, y = 1.32, 8.02
        q = [(s(x) - b, y), (s(x) - b * .55, y + .05), (s(x) - b * .28, y + .26), (s(x), y + .34), (s(x) + b * .28, y + .26), (s(x) + b * .55, y + .05), (s(x) + b, y)]
        g.sweep(F[0], [tuple(p) for p in weich(q, 3)], [(.16, 0), (.16, .20), (.10, .24), (.04, .10), (-.05, .06), (-.05, 0)], w=w, plane='v', caps=True, age=.45, ash=0)
    lochwand(g, w, 0, w.L, PO - .1, 11.45, ops, mat=wand, age=.3, ash=0)
    for i, (a, b) in enumerate(((4.75, 5.62), (1.28, 2.48), (-2.48, -1.28), (-5.62, -4.75))):
        if not berg:
            bildfeld(g, w, s(b), s(a), PO + .35, 7.35, 'himmel_%d' % i, B, R)
        bildfeld(g, w, s(b), s(a), 9.3, 10.85, 'szene_%d' % (5 - i), B, R)
    for i, x in enumerate((-3.65, 3.65)):
        bildfeld(g, w, s(x) - .78, s(x) + .78, 7.78, 9.02, 'szene_%d' % (1 + 2 * i), B, R)
    if berg:                                                 # rotes Schild mit eingezogenen Seiten über der Mitteltür
        q = [(.70, 8.46), (.70, 8.54), (.62, 8.60), (.57, 8.72), (.57, 8.90), (.62, 9.02), (.70, 9.08), (.70, 9.17)]
        q = q + [(-a, y) for a, y in q[::-1]]
        T = [w.xz(w.L / 2 + a, .02 + (.03 if lmlib.FLACH else 0)) for a, y in q]
        g.poly('PiRotFeld', [(t[0], y, t[1]) for t, (a, y) in zip(T, q)], n=(0, 0, -1), age=.3, ash=0)
    # Säulen: marmorierte Schäfte, reiche Kapitelle
    f = Wand([(PX, PZ), (-PX, PZ)])
    d = -.50
    for x in (5.82, 1.97, -1.97, -5.82):
        c = (s(x), d)
        g.box(f, c[0] - .56, c[0] + .56, PO - .04, PO + .16, d - .56, d + .56, 'PiStein', age=.5, ash=0)
        g.column(c, .41, PO + .16, 11.12, w=f, mat='PiMarmor', hb=.42, hc=1.12, segs=20, cap=False, trommel=9.0, age=.3, ash=0)
        g.capital(f, c[0], 10.0, 1.12, .72, d, 'PiKapitell', full=True, rund=True, age=.35)
        if not lmlib.GROB:
            r = Wand([f.xz(c[0] + 1, d), f.xz(c[0] - 1, d)])                     # Rückseite des Kapitells
            g.capital(r, 1, 10.0, 1.12, .72, 0, 'PiKapitell', full=False, rund=True, age=.4)
    for x in (5.82, -5.82):
        g.pilaster(w, s(x) + (.06 if x < 0 else -.06), .62, .16, PO - .04, 11.12, hc=1.12, mat='PiMarmor', full=False, age=.3, ash=0)
    # Gebälk
    A = [(PX, ZH), (PX, PZ), (-PX, PZ), (-PX, ZH)]
    g.sweep('PiGruenRand', A, [(-.92, 11.12), (0, 11.12), (0, 11.4)], age=.35, ash=0)
    B = [(PX - .92, ZH), (PX - .92, PZ + .92), (-PX + .92, PZ + .92), (-PX + .92, ZH)]
    v = Wand(B[::-1])
    g.rect(v, 0, v.L, 11.12, 11.46, 0, 'PiGruenRand', age=.4, ash=0)
    g.poly('PiGruen', [(x, 11.46, z) for x, z in B], n=(0, -1, 0), age=.4, ash=0)


def gebaelk_garten(g):
    """Hohlkehle und Traufe laufen von Zwischenbau zu Zwischenbau um den Portikus herum"""
    P = [(XM, -12.33), (XM, ZH), (PX, ZH), (PX, PZ), (-PX, PZ), (-PX, ZH), (-XM, ZH), (-XM, -12.33)]
    hohlkehle(g, P, 11.38, TR - .1, 1.15, versatz=1.0)
    traufe(g, P, TR - .1, 1.15)


def dach(g):
    f = lambda pr: [(e, e * FV, y, e * FH) for e, y in pr]
    zeltdach(g, -XT, HT, XT, VT, f(UNTEN), 'PiSchiefer', .3)
    zeltdach(g, -XT, HT, XT, VT, f(OBEN), 'PiSchiefer', .3)
    m = FIRST
    R = lambda e: [(-XT + e, VT - e * FV), (XT - e, VT - e * FV), (XT - e, HT + e * FH), (-XT + e, HT + e * FH)]
    # helles Gesimsband am Knick
    band = [(0, 17.26), (.07, 17.30), (.10, 17.40), (.22, 17.50), (.22, 17.55), (0, 17.60)]
    g.sweep('PiHell', R(3.12), band, closed=True, age=.4, ash=0)
    linie(g, 'PiBlech', [(-7.3, 21.27, m), (7.3, 21.27, m)], .085)
    # Dach des Portikus, läuft in das Hauptdach
    vz = PZ - 1.31
    x = PX + 1.31
    H = np.array(UNTEN + OBEN[1:])
    tief = lambda y: HT + np.interp(y, H[:, 1], H[:, 0]) * FH + .35
    for pr in (P_UNTEN, P_OBEN):
        ex, ez, y = np.array(pr).T
        t = np.minimum(tief(y), m)
        vl, vr = np.stack([-x + ex, y, vz + ez], 1), np.stack([x - ex, y, vz + ez], 1)
        hl, hr = np.stack([-x + ex, y, t], 1), np.stack([x - ex, y, t], 1)
        haut(g, vr, vl, 'PiSchiefer', .3)
        haut(g, hl, vl, 'PiSchiefer', .3)
        haut(g, vr, hr, 'PiSchiefer', .3)
        if not lmlib.FLACH:
            for K in (vl, vr):
                g.tube('PiSchiefer', [(q[0], q[1] + .015, q[2]) for q in K], .055, 5, age=.45, ash=0)
    q, z = x - 3.22, vz + 4.1
    g.sweep('PiHell', [(q, HT + 2.2), (q, z), (-q, z), (-q, HT + 2.2)], band, age=.4, ash=0)
    linie(g, 'PiBlech', [(0, 21.27, vz + 7.9), (0, 21.27, m)], .085)
    for a in (-9.4, -3.8, 0, 3.8, 9.4):
        gaube(g, a, 13.85, VT - 1.22 * FV, 0, 1.07, 1.33, 2.0)
    for a in (-9.75, -5.5, 5.5, 9.75):
        gaube(g, a, 13.85, HT + 1.22 * FH, 180, 1.07, 1.33, 2.0)
    gaube(g, 0, 13.85, vz + 1.80, 180, 1.12, 1.38, 2.4)
    if not lmlib.GROB:
        # kleine Ausstiege mit Kupferdeckel über den Gauben der Elbseite
        for a in (-7.2, -2.2, 1.8, 6.6):
            e = 2.80
            y = float(np.interp(e, [q[0] for q in UNTEN], [q[1] for q in UNTEN]))
            u = Wand([(a - .28, VT - e * FV + .12), (a + .28, VT - e * FV + .12)])
            g.box(u, 0, .56, y - .30, y + .24, -.5, .05, 'PiKupferAlt', faces='flrt', age=.4, ash=0)
    turm(g, -7.0, 21.15, m, .98, .55, 1.15, gold='hoch')
    turm(g, 7.0, 21.15, m, .98, .55, 1.15, gold='hoch')
    turm(g, 0, 21.15, m, 1.36, 1.10, 1.48, 'haube')
    for a in (-1, 1):
        for z in (VT - .30, HT + .30):
            kugel(g, a * (XT - .30), 12.95, z, .11, 'hahn')
        for z in (VT - 3.05, HT + 3.05):
            kugel(g, a * (XT - 2.95), 17.76, z, .16, 'hahn')
        kugel(g, a * (x - .30), 12.95, vz + .35, .11, 'hahn', 90)
        kugel(g, a * (x - 3.05), 17.74, vz + 4.0, .15, 'hahn', 90)


def bogenhalle(g):
    """drei Korbbögen unter dem Podest und die gewölbte Durchfahrt dahinter"""
    w = Wand([(-5.4, .75), (5.4, .75)])
    ops = []
    for c, b, y in ((1.6, 2.15, 2.12), (5.4, 2.7, 2.12), (9.2, 2.15, 2.12)):
        o = Op(c, b, -.6, y, 'arch')
        o.rise = .86 if b < 2.5 else .95
        o.top = y + o.rise
        ops.append(o)
        g.sweep('PiSockel', o.contour(), [(.20, 0), (.20, .06), (.12, .09), (.04, .05), (0, .05), (0, -.75)], w=w, plane='v', age=.45, ash=0)
        schlussstein(g, w, c, o.top - .10, 3.42, .55, .34, .26, .5, 'PiStein')
        if not lmlib.FLACH:
            girlande(g, w, c - .85, c - .24, o.top + .20, .14, .10, .10)
            girlande(g, w, c + .24, c + .85, o.top + .20, .14, .10, .10)
    g.panel(w, 0, w.L, -.6, 3.55, ops, 0, 'PiSockel', age=.4, ash=0)
    for q in (-1, 1):
        P = [(5.4, .75), (5.4, 0)]
        v = Wand(P if q > 0 else spiegel(P))
        g.rect(v, 0, v.L, -.6, 3.55, 0, 'PiSockel', age=.4, ash=0)
        for x, b in ((5.12, .46), (2.04, .62)):
            g.box(w, 5.4 + q * x - b / 2, 5.4 + q * x + b / 2, -.6, .18, 0, .15, 'PiSockel', age=.6, ash=0)
            g.box(w, 5.4 + q * x - b / 2 + .04, 5.4 + q * x + b / 2 - .04, .18, 2.75, 0, .10, 'PiSockel', faces='flr', age=.35, ash=0)
            konsole_(g, w, 5.4 + q * x, 2.75, 3.55, b * .8, .34)
            if not lmlib.FLACH:
                girlande(g, w, 5.4 + q * x - b * .3, 5.4 + q * x + b * .3, 2.78, .30, .12, .11)
    # Halle
    hx, hz = 5.25, -5.2
    B = Wand([(-hx, hz), (hx, hz)])
    ops = []
    for x in (-3.8, 0, 3.8):
        o = Op(hx + x, 1.5, -.15, 2.35, 'rect')
        g.fenster(B, o, .2, frame=FA, mat='PiStein', glas=None, age=.4, ash=0)
        tuerblatt(g, B, o, -.18)
        ops.append(o)
        o.flach = False
    g.panel(B, 0, B.L, -.4, 3.45, ops, 0, 'PiWeiss', age=.55, ash=0)
    for q in (-1, 1):
        v = Wand([(hx, hz), (hx, .02)]) if q > 0 else Wand([(-hx, .02), (-hx, hz)])
        g.rect(v, 0, v.L, -.4, 3.45, 0, 'PiWeiss', age=.55, ash=0)
        for z in (-1.4, -3.6):
            u = Wand([(q * 1.95 - 1, z), (q * 1.95 + 1, z)])
            g.box(u, .72, 1.28, -.2, .0, -.28, .28, 'PiStein', age=.5, ash=0)
            g.lathe('PiStein', (q * 1.95, z), [(.27, 0), (.27, .06), (.22, .12), (.215, 1.2), (.19, 2.35), (.22, 2.38), (.22, 2.44), (.27, 2.55)], 14, age=.45, ash=0)
            g.box(u, .70, 1.30, 2.55, 3.45, -.30, .30, 'PiWeiss', faces='flrtb', age=.5, ash=0)
    g.poly('PiWeiss', [(-hx, 3.45, hz), (hx, 3.45, hz), (hx, 3.45, .75), (-hx, 3.45, .75)], n=(0, -1, 0), age=.6, ash=0)
    g.poly('PiPlatten', [(-hx, -.165, hz), (hx, -.165, hz), (hx, -.165, .8), (-hx, -.165, .8)], n=(0, 1, 0), age=.6, ash=1)
    g.boden([(-hx, hz), (hx, hz), (hx, .9), (-hx, .9)], -.165)


def podest(g):
    w = Wand([(-18.06, 0), (18.06, 0)])
    ops = []
    for x in (-11.3, -8.4, 8.4, 11.3):
        ops.append(fen(g, w, x + 18.06, 1.1, 2.28, 3.30, dep=.35, frame=None, cols=2, rows=2, gitter=True, bank=False, alt=.4, holz='PiRahmen'))
    for a, b in ((0, 12.66), (23.46, 36.12)):
        g.panel(w, a, b, -.6, 3.55, [o for o in ops if a < o.c < b], 0, 'PiSockel', age=.35, ash=1)
    for q in (-1, 1):
        P = [(18.06, 0), (18.06, ZV)]
        v = Wand(P if q > 0 else spiegel(P))
        o = Op(v.L * .55, 1.15, -.35, 1.95)
        g.fenster(v, o, .3, frame=None, mat='PiStein', glas=None, age=.5, ash=0)
        tuerblatt(g, v, o, -.28)
        o.flach = False
        g.panel(v, 0, v.L, -.6, 3.55, [o], 0, 'PiWeiss', age=.4, ash=0)
    D = [(-18.06, 0), (-5.4, 0), (-5.4, .75), (5.4, .75), (5.4, 0), (18.06, 0)] + [(18.06, ZV), (XZ, ZV), (XZ, ZZ), (XM, ZZ), (XM, ZV), (-XM, ZV), (-XM, ZZ), (-XZ, ZZ), (-XZ, ZV), (-18.06, ZV)]
    platte(g, D, 3.52, PO, .17)
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in D], n=(0, 1, 0), age=.65, ash=1)
    g.boden([(-18.2, .1), (-5.4, .1), (-5.4, .85), (5.4, .85), (5.4, .1), (18.2, .1), (18.2, ZV - .6), (-18.2, ZV - .6)], PO + .012)
    # Hochwassermarken neben dem Portal
    if not lmlib.GROB:
        for i, y in enumerate((1.05, 1.30, 1.62, 1.95, 2.35, 2.72)):
            g.scheibe(w, 18.06 + 6.15 + .22 * (i % 2), y, [(.11, 0), (.11, .02), (0, .022)], 12, 'BlechDunkel', sq=(1, .42), **N0)
    # Geländer mit dunklen Postamenten; zwischen 12,7 und 17,9 münden die Treppen
    for q in (-1, 1):
        for x, z, b in ((12.72, -.20, .42), (17.86, -.20, .42), (5.32, .52, .42), (2.1, .52, .95)):
            v = Wand([(q * x - 1, z), (q * x + 1, z)])
            g.pfosten(v, 1, b, PO, 1.12, .42, 0, 'PiMauerDunkel', age=.55)
        for A, B in (((12.5, -.16), (5.32, -.16)), ((5.32, -.02), (5.32, .32)), ((5.1, .56), (2.6, .56)), ((17.9, -.42), (17.9, ZV + .05))):
            P = [(q * A[0], A[1]), (q * B[0], B[1])]
            if abs(A[0] - B[0]) > .1:
                P = sorted(P)
            v = Wand(P)
            gelaender(g, v, 0, v.L, PO)
    v = Wand([(-1.6, .56), (1.6, .56)])
    gelaender(g, v, 0, v.L, PO)


AUSSEN = weich([(4.55, 4.75), (8, 4.98), (11, 5.0), (14, 4.55), (16.1, 3.2), (17.35, 1.5), (17.80, .02)], 6)
STUFEN = 23


def stufenkanten():
    """Vorderkanten der Stufen als (innen, außen) der rechten Treppe, unten beginnend: neun Stufen, Zwischenpodest, acht Stufen, Wendelung"""
    O = np.array(AUSSEN)
    out = []
    for i in range(17):
        x = 4.85 + .362 * i if i < 9 else 10.1 + .3625 * (i - 9)
        z = float(np.interp(x, O[:, 0], O[:, 1]))
        out.append(((x, .78 if x < 5.45 else .01), (x, z)))
    c = (13.0, .12)
    for j in range(7):
        a = math.radians(15 * j)
        u = np.array([math.sin(a), math.cos(a)])
        P = O[O[:, 0] > 12.0] - c
        k = P @ np.array([u[1], -u[0]])                        # Seite des Strahls
        i = int(np.nonzero(k[1:] * k[:-1] <= 0)[0][0]) if (k[1:] * k[:-1] <= 0).any() else len(P) - 2
        t = k[i] / (k[i] - k[i + 1])
        q = P[i] + (P[i + 1] - P[i]) * min(1, max(0, t))
        out.append(((c[0] + u[0] * .08, c[1] + u[1] * .08), (float(c[0] + q[0]), float(c[1] + q[1]))))
    return out


def treppe(g):
    """rechter Treppenlauf mit Wange, Geländer und Laterne"""
    K = stufenkanten()
    h = (PO - TREPPE_UNTEN) / STUFEN
    O = np.array(AUSSEN)
    w = Wand(AUSSEN, True, .8)
    def ab(p):                                                 # Lauflänge des Lots auf die Außenlinie
        d = w.p[1:] - w.p[:-1]
        f = np.clip(((np.array(p) - w.p[:-1]) * d).sum(1) / (d ** 2).sum(1), 0, 1)
        e = np.hypot(*(w.p[:-1] + d * f[:, None] - p).T)
        i = int(np.argmin(e))
        return float(w.c[i] + f[i] * (w.c[i + 1] - w.c[i]))
    Sk = [ab(k[1]) for k in K]
    for i in range(STUFEN):
        a, b = K[i]
        y0, y1 = TREPPE_UNTEN + h * i, TREPPE_UNTEN + h * (i + 1)
        g.sweep('PiStein', [a, b], [(0, y0 - (.4 if i == 0 else .01)), (0, y1 - .065), (.035, y1 - .055), (.045, y1 - .03), (.032, y1), (0, y1)], age=.55 + .1 * (i % 3 == 0), ash=0)
        c, d = K[i + 1]
        zw = [w.xz(s) for s in w.c if Sk[i] + .02 < s < Sk[i + 1] - .02]
        R = [a, b] + zw + [d, c]
        if math.hypot(a[0] - c[0], a[1] - c[1]) < .03:
            R = R[:-1]
        g.poly('PiStein', [(p[0], y1, p[1]) for p in R], n=(0, 1, 0), age=.55, ash=0)
        for t in ear_clip(R):
            g.col += [(R[j][0], y1 - h / 2, R[j][1]) for j in t]
    # Wange mit Abdeckung
    S = np.array(sorted(set([0.0, w.L]) | set(Sk) | set(np.arange(.5, w.L, .8))))
    ys = np.interp(S, [0.0] + Sk[:9] + [Sk[9] - .01] + Sk[9:], [TREPPE_UNTEN + h * .8] + [TREPPE_UNTEN + h * (i + 1) for i in range(9)] + [TREPPE_UNTEN + h * 9] + [TREPPE_UNTEN + h * min(STUFEN, i + 1) for i in range(9, 24)])
    balken(g, 'PiWeiss', w, S, ys, -.32, 0, np.minimum(-.6 - ys, -.3), .22, 'vi', age=.35, ash=0)
    balken(g, 'PiStein', w, S, ys, -.38, .07, .20, .33, 'voiu', age=.65, ash=0)
    if not lmlib.GROB:
        # Medaillon auf der Rundung, dahinter ein liegendes Feld: Putzprofile
        m = w.L - 3.3
        for r, d in ((1.0, .05), (.80, .04)):
            q = [(m + .98 * r * math.sin(a), 1.62 + 1.38 * r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
            g.sweep('PiWeiss', q, [(.07, 0), (.045, d), (-.02, d), (-.05, 0)], w=w, plane='v', closed=True, age=.35, ash=0)
        a, b = float(np.interp(1.9, ys, S)) + .2, m - 1.35
        t = [(q, float(np.interp(q, S, ys)) - .62) for q in np.linspace(b, a, 8)]
        g.sweep('PiWeiss', [(a, .62)] + t[::-1] + [(b, .62)], [(.06, 0), (.04, .04), (-.02, .04), (-.05, 0)], w=w, plane='v', closed=True, age=.35, ash=0)
        # Putzspiegel auf der Wange und Sockelstreifen
        u = S[(S > .9) & (S < w.L - .6)]
        yu = np.interp(u, S, ys)
        balken(g, 'PiGrau', w, u, yu, 0, .012, -.22, -.16, 'vou', age=.4, ash=0)
        balken(g, 'PiGrau', w, u, yu * 0 + .32, 0, .012, 0, .06, 'vou', age=.4, ash=0)
    balken(g, 'PiStein', w, S, S * 0, 0, .05, -.6, .14, 'vo', age=.6, ash=0)
    q = Wand([w.xz(0, -.38), w.xz(0, .07)])
    g.rect(q, 0, q.L, -.6, float(ys[0]) + .33, 0, 'PiStein', age=.6, ash=0)
    f = lambda s: float(np.interp(s, S, ys)) + .32
    gelaender(g, w, .30, w.L - .1, f, -.16)
    # Postament mit Laterne am Fuß
    x, z = w.xz(0, -.16)
    v = Wand([(x - 1, z), (x + 1, z)])
    g.pfosten(v, 1 - .12, .62, -.4, 1.75, .62, 0, 'PiMauerDunkel', age=.55)
    laterne(g, x - .12, 1.35, z)
    for a, b in zip(S[:-1], S[1:]):                            # Wange als Hindernis
        p, r = w.xz(a, 0), w.xz(b, 0)
        y = float(max(np.interp([a, b], S, ys))) + 1.3
        T = [(p[0], -.6, p[1]), (r[0], -.6, r[1]), (r[0], y, r[1]), (p[0], y, p[1])]
        g.col += [T[0], T[1], T[2], T[0], T[2], T[3]]


def gartenpodest(g):
    zv, zp, zs = -20.55, -21.15, -17.4
    V_ = [(16.9, -12.3), (16.9, zs), (13.9, zs), (13.9, zv), (6.95, zv), (6.95, zp)]
    R = V_ + spiegel(V_)
    w = Wand(R)
    g.rect(w, 0, w.L, 2.4, PO - .13, 0, 'PiStein', age=.5, ash=1)
    platte(g, R, PO - .16, PO, .08)
    D = R + [(-XM, -12.3), (-XM, ZH), (XM, ZH), (XM, -12.3)]
    g.poly('PiPlatten', [(x, PO + .012, z) for x, z in D], n=(0, 1, 0), age=.5, ash=1)
    g.boden(D, PO + .012)
    n = 5
    for i in range(1, n):
        a = .36 * i
        y = PO - .17 * i
        Q = [(6.95 + a * .0, zp), (6.95 + a * .0, zp - a), (-6.95 - a * .0, zp - a), (-6.95 - a * .0, zp)]
        g.sweep('PiStein', Q, [(0, y - .20), (0, y - .05), (.03, y - .03), (.02, y), (0, y)], age=.5, ash=0)
        g.poly('PiStein', [(-6.95, y, zp - a), (6.95, y, zp - a), (6.95, y, zp - a + .36), (-6.95, y, zp - a + .36)], n=(0, 1, 0), age=.5, ash=0)
    k = [(-6.95, zp), (6.95, zp), (6.95, zp - .36 * n), (-6.95, zp - .36 * n)]
    P = [(k[0][0], PO, zp), (k[1][0], PO, zp), (k[2][0], PO - .17 * n, k[2][1]), (k[3][0], PO - .17 * n, k[3][1])]
    g.col += [P[0], P[2], P[1], P[0], P[3], P[2], P[0], P[1], P[2], P[0], P[2], P[3]]
    for q in (-1, 1):
        L = [(16.8, -15.95), (16.8, zs + .1), (13.8, zs + .1), (13.8, zv + .1), (7.05, zv + .1)]
        v = Wand(L if q > 0 else spiegel(L))
        gelaender(g, v, 0, v.L, PO)


def kollision(g):
    g.kol([(-XM, ZV), (XM, ZV), (XM, ZH), (-XM, ZH)], PO - .4, 12.6)
    for q in (-1, 1):
        g.kol([(q * XM, ZZ), (q * XZ, ZZ), (q * XZ, -12.33), (q * XM, -12.33)], PO - .4, 12.4)
        g.kol([(q * 5.25, 0), (q * 18.06, 0), (q * 18.06, -5.2), (q * 5.25, -5.2)], -.6, PO - .05)
        for a, b in ((4.875, 5.4), (1.35, 2.725)):
            g.kol([(q * a, .75), (q * b, .75), (q * b, 0), (q * a, 0)], -.6, 3.5)
    g.kol([(-5.25, -5.2), (5.25, -5.2), (5.25, -6), (-5.25, -6)], -.6, PO - .05)
    for x in (5.82, 1.97, -1.97, -5.82):
        g.kol([(x - .45, PZ + .95), (x + .45, PZ + .95), (x + .45, PZ + .05), (x - .45, PZ + .05)], PO, 11)


def bau():
    g = Geo()
    g.raum = MUSEUM
    elbfront(g)
    portikus(g)
    gebaelk_garten(g)
    dach(g)
    bogenhalle(g)
    podest(g)
    gartenpodest(g)
    h = Geo()
    h.raum = MUSEUM
    gartenfront(h)
    treppe(h)
    dazu(g, h)
    spiegeln(g, h)
    for ost in (True, False):
        h = Geo()
        h.raum = MUSEUM
        zwischen(h, ost)
        (dazu if ost else spiegeln)(g, h)
    kollision(g)
    return entdoppeln(g)


def strahler():
    """Nachts streift warmes Licht von der Elbterrasse und aus dem Garten an den Fronten hinauf"""
    out = [((x, 4.4, 1.0), 260) for x in (-10, -3.3, 3.3, 10)]
    return out + [((x, 4.3, -21.5), 260) for x in (-9.5, -3, 3, 9.5)]
