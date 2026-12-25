"""Heizkraftwerk Nossener Brücke: Kesselhalle mit Kreisbild, Büroflügel im Westen, Vorbauten im Süden und Osten, drei Schornsteine.

Grundriss aus dem Kataster (LoD2 DESNATPU1000DqeM), Höhen aus dem Laserscan (DOM1). Fassadenmaße an entzerrten Fotos genommen: Südost- und
Ostseite (2014 und später), West- und Nordwestseite (2017 bis 2023), Nord- und Ostseite von der Fabrikstraße. Passpunkte sind die
Gebäudeecken, Fehler im Bild 1,3 bis 4 Bildpunkte.
Angenommen, weil auf keinem Foto zu sehen: Wand hinter den Schornsteinen, die ersten sechs Meter der Wand am Pflasterhof, Dachflächen im Detail.
"""
import kwlib
from kwlib import *

MITTE = (-1545.0, 900.0)
INFO = dict(file='hkw.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=8.0, ao_weite=7.0, zelle=40.0, teilhoehe=24.5, notes='Heizkraftwerk Nossener Brücke, Hauptbau mit Schornsteinen')
kwlib.ORT[:] = MITTE

ERDE = 7.2                                           # Unterkante der Wände, das Gelände liegt zwischen 7,6 und 9,6
AT, DA = 23.10, 22.40                                # Mauerkrone und Dach der Vorbauten
UK, OK, HD = 25.65, 39.73, 38.60                     # Kesselhalle: Unterkante, Mauerkrone, Dach
SO_O, SO_W = 12.70, 10.50                            # Oberkante des Betonsteinsockels im Osten und Westen
R1 = 1.04                                            # Paneelreihe der Vorbauten

HN, HW, HX, HY, HZ, HS, HO = (-1556.2, 863.08), (-1575.09, 911.79), (-1566.35, 923.11), (-1553.4, 936.14), (-1535.76, 947.65), (-1526.31, 952.44), (-1497.64, 878.0)
HA, HB, HC, HD_ = (-1505.36, 875.11), (-1531.37, 865.37), (-1533.55, 871.08), (-1555.58, 862.6)
NC, WC = (-1583.3, 837.37), (-1614.19, 878.07)
WBOGEN = [WC, (-1605.7, 884.5), (-1597.27, 890.91), (-1591.42, 896.69), (-1587.16, 903.8), (-1584.21, 910.28), (-1580.35, 917.39), (-1575.74, 924.44), (-1572.7, 928.34)]
SA, SB, SC, SD, SE_ = (-1557.08, 943.24), (-1548.18, 949.15), (-1541.81, 953.01), (-1533.72, 957.46), (-1527.11, 954.52)
OE, ON, OW = (-1485.94, 847.63), (-1514.53, 836.63), (-1519.11, 848.69)
SCHLOTE = [(-1567.55, 928.45), (-1562.76, 933.21), (-1557.93, 937.74)]


# ---------- Kesselhalle
def halle(g):
    bild = wand(HW, HX, HY, HZ, HS, glatt=True)
    ost, nord1 = wand(HS, HO), wand(HO, HA, HB)
    nord2, west, nord3, nord4 = wand(HC, HD_), wand(HN, HW), wand(HB, HC), wand(HD_, HN)
    # Die Maße des Kreisbilds zählen ab der Ecke HX, die Wand beginnt eine Strecke davor
    v = float(np.hypot(HX[0] - HW[0], HX[1] - HW[1]))
    g.rect(bild, 0, bild.L, UK, OK, 0, 'KBild', uvo=(-v, 0), **N0)
    F = [(6.05, 15.25, 29.95, 37.35), (20.15, 76.45, 29.95, 37.35)]
    feld(g, ost, 0, ost.L, UK, OK, 'KHalle', ops=[loch(*f) for f in F])
    for f in F:
        lamellen(g, ost, *f, 'KLamelleS', .22, 'KBlech')
    for w in (nord1, nord3, nord4, west):
        feld(g, w, 0, w.L, UK, OK, 'KHalle')
    g.rect(nord2, 0, nord2.L, UK, OK, 0, 'KBildN', **N0)               # schräge Farbstreifen, im Shader gerechnet
    ring_ = [punkt(p) for p in (HO, HA, HB, HC, HD_, HN)] + bild.teil(0, bild.L)
    attika(g, np.array(ring_), OK, HD)
    g.dach('KDach', [(x, HD if not lmlib.FLACH else OK - .02, z) for x, z in ring_], **N0)
    # Schattenfuge zwischen Vorbauten und Halle: im Süden und Osten Lamellen, zum Büroflügel glatte Paneele
    t = .95
    if lmlib.FLACH:
        for w, m in ((bild, 'KLamelleB'), (ost, 'KLamelleB'), (west, 'KFuge'), (nord2, 'KLamelleB')):
            g.rect(w, 0, w.L, DA - 1.2, UK, -.05, m, **N0)
    else:
        g.sweep('KBlechG', ring_, [(-t, UK), (0, UK)], closed=True, smooth=False, **N0)
        g.rect(bild, 14.3, bild.L, DA - .3, UK, -t, 'KLamelleB', **N0)
        g.rect(bild, 0, 14.3, DA - 1.2, UK, -t, 'KFuge', **N0)
        g.rect(west, 0, west.L, DA - 1.2, UK, -t, 'KFuge', **N0)
        for w in (nord2, nord3, nord4):
            g.rect(w, 0, w.L, DA - 1.2, UK, -t, 'KLamelleB', **N0)
        g.rect(nord1, 0, nord1.L, DA - .3, UK, -t, 'KFuge', **N0)
        g.rect(ost, 0, 9.9, DA - .3, UK, -t, 'KLamelleB', **N0)
        g.rect(ost, 29.6, ost.L, DA - .3, UK, -t, 'KLamelleB', **N0)
        # verglaster Leitstand hinter blauen Rahmen
        g.box(ost, 9.9, 29.6, 25.35, UK, -t, .12, 'KRahmen', faces='flrb', **N0)
        n = 7
        for i in range(n):
            a, b = 9.9 + 19.7 * i / n, 9.9 + 19.7 * (i + 1) / n
            fenster(g, ost, a + .12, b - .12, 23.15, 25.3, .06, 1, 'KRahmenB', 4, .68, d=-.45)
            for s in (a, b):
                g.box(ost, s - .12, s + .12, DA - .3, 25.35, -.6, -.30, 'KRahmenB', faces='flr', **N0)
    if lmlib.FLACH:
        g.rect(ost, 9.9, 29.6, 23.1, 25.4, .0, 'KRahmenB', **N0)
    # Wand der Halle hinter den Schornsteinen bis zum Boden
    w = wand(HX, (-1559.88, 929.63), HY)
    feld(g, w, 0, w.L, SO_W, UK, 'KPaneel', d=-.02)
    feld(g, w, 0, w.L, ERDE, SO_W, 'KSockel', d=-.02)
    for p in HALLENRAND:
        fangstange(g, p, OK - .2, OK + 2.0)
    leiter(g, nord1, 21.0, 34.0, 41.2)
    leiter(g, nord1, 20.0, 26.6, 34.9)
    podest(g, nord1, 19.4, 21.6, 33.6)
    return bild


HALLENRAND = [(-1557.2, 866.2), (-1565.9, 888.6), (-1574.0, 911.0), (-1564.9, 922.8), (-1544.5, 941.5), (-1527.6, 950.6), (-1514.0, 917.8), (-1499.4, 879.6)]


def hallendach(g):
    ach = (HW[0] - HN[0], HW[1] - HN[1])
    oach = (HS[0] - HO[0], HS[1] - HO[1])
    for m, l in (((-1560.1, 884.2), 7.6), ((-1566.6, 901.6), 12.6), ((-1540.6, 886.4), 7.6), ((-1546.0, 903.6), 12.6)):
        tonne(g, m, ach, l, 4.6, HD, 40.25, 42.0)
        a = np.array(ach) / np.hypot(*ach)
        for s in (-l / 2 - .9, l / 2 + .9):
            fangstange(g, tuple(np.array(m) + a * s), HD, 43.4)
    # Lüfterlaterne über den Kesseln
    kasten(g, (-1531.0, 890.0), oach, 44.0, 5.8, HD, 39.35, 'KBlech', deckel=False)
    kasten(g, (-1531.0, 890.0), oach, 44.0, 5.6, 39.35, 40.45, 'KLamelleG', deckel=False)
    kasten(g, (-1531.0, 890.0), oach, 44.4, 6.4, 40.45, 40.90, 'KBlech')
    # Aufbauten an der Südostecke: Schacht und Treppenhaus mit schrägem Dach, dazwischen ein Mast mit Antennen
    r = (HZ[0] - HS[0], HZ[1] - HS[1])
    kasten(g, (-1536.6, 944.6), r, 3.9, 4.4, HD, 42.30, 'KPaneelH', 'KDach')
    keil(g, (-1531.9, 946.9), r, 5.6, 4.4, HD, 40.9, 42.2)
    kasten(g, (-1546.4, 933.0), (HY[0] - HZ[0], HY[1] - HZ[1]), 3.4, 2.6, HD, 41.0, 'KBlech')
    x, z = punkt((-1534.3, 944.4))
    if not lmlib.FLACH:
        stab(g, (x, HD, z), (x, 46.4, z), .09)
        for i, y in enumerate((44.0, 45.4)):
            for k in range(3):
                a = k * 2.094 + i * .5
                w = Wand([(x + .30 * math.cos(a) - .15 * math.sin(a), z + .30 * math.sin(a) + .15 * math.cos(a)), (x + .30 * math.cos(a) + .15 * math.sin(a), z + .30 * math.sin(a) - .15 * math.cos(a))])
                w = w if w.n[0] @ np.array([math.cos(a), math.sin(a)]) > 0 else Wand([tuple(w.p[1]), tuple(w.p[0])])
                g.box(w, 0, w.L, y - .62, y + .62, -.10, .06, 'KDunkel', **N0)
    # kleine Dunstrohre und Lüfter, Lage aus dem Laserscan
    for i, (px, pz, h, r) in enumerate(((-1556.0, 877.0, 1.8, .55), (-1553.0, 890.6, 2.0, .45), (-1551.5, 897.6, .95, .6), (-1564.0, 917.6, 2.5, .5), (-1572.0, 915.0, 1.9, .45),
                                         (-1557.6, 924.0, 1.9, .5), (-1551.6, 912.0, 2.0, .5), (-1514.0, 893.0, 1.5, .5), (-1509.0, 881.0, 1.2, .6), (-1520.0, 926.0, 1.6, .5), (-1537.5, 925.0, 1.4, .55))):
        x, z = punkt((px, pz))
        g.lathe('KStahl', (x, z), [(r, HD), (r, HD + h - .35), (r * 1.5, HD + h - .32), (r * 1.5, HD + h - .08), (r * .4, HD + h)], 14, **N0)


# ---------- Einfahrt am Büroflügel
def einfahrt(g, w):
    """Nordostwand am Pflasterhof mit Vordach, Glastür, Podest, Drehkreuz und Torflügel; am Foto der Einfahrt entzerrt (Fehler 1,2 Bildpunkte)"""
    S0, HOF = 11.66, 8.15                                               # Sockelkante, Pflaster
    mitte = [(11.70, 13.95, 13.76, 15.72), (19.05, 21.35, 13.76, 15.72), (24.0, 26.2, 13.76, 15.72)]
    oben = [(11.60, 13.90, 17.92, 19.95), (24.0, 26.2, 17.92, 19.95)]
    tuer = (11.95, 14.25, HOF + .15, 11.60)
    feld(g, w, 0, w.L, S0, AT, 'KPaneelO', ops=[loch(*f, tief=False) for f in mitte + oben])
    feld(g, w, 0, w.L, ERDE, S0, 'KSockelW', d=-.02, ops=[loch(*tuer, tief=False)])
    g.box(w, 0, 11.9, ERDE, 8.87, -.02, .03, 'KBeton', **N0)            # heller Fuß bis zum Podest
    for f in mitte + oben:
        fenster(g, w, *f, raum=0)
    for s, y in ((4.3, 15.97), (4.3, 20.12)):
        g.box(w, s, 26.9, y, y + .28, 0, .24, 'KBlende', **N0)          # Kasten des Sonnenschutzes, läuft über die geschlossenen Felder weiter
    if not lmlib.GROB:
        vor, g.grp = g.grp, 'nah'
        for a, b, y0, y1 in mitte + oben:
            for s in (a + .10, b + .22):
                g.box(w, s - .025, s + .025, y0 + .05, y1 + .3, .10, .16, 'KRahmen', faces='flrb', **N0)
        g.grp = vor
    # Vordach: flacher Blechkasten mit dunkler Untersicht
    g.box(w, 10.5, 26.9, 11.70, 12.40, 0, 2.6, 'KBlende', faces='flrt', **N0)
    E = [w.xz(s, d) for s, d in ((10.5, 0), (26.9, 0), (26.9, 2.6), (10.5, 2.6))]
    if not lmlib.FLACH:
        g.poly('KStahlD', [(x, 11.70, z) for x, z in E], n=(0, -1, 0), **N0)
    # zweiflügelige Glastür mit Oberlicht
    a, b, u, o = tuer
    e = -.16 if not lmlib.FLACH else .02
    laibung(g, w, a, b, u, o, .14, 'KRahmen')
    g.scheibe_raum(w, a, b, u, o, e, 0)
    if not lmlib.GROB:
        m = (a + b) / 2
        for s0, s1 in ((a, a + .09), (m - .08, m + .08), (b - .09, b)):
            g.box(w, s0, s1, u, 10.85 if s0 > a and s1 < b else o, e, e + .07, 'KRahmen', faces='flr', **N0)
        for y0, y1 in ((u, u + .16), (9.62, 9.78), (10.78, 10.92), (o - .08, o)):
            g.box(w, a + .09, b - .09, y0, y1, e, e + .065, 'KRahmen', faces='ftb', **N0)
        for s in (m - .16, m + .16):
            stab(g, (*w.xz(s, e + .12)[:1], 9.35, w.xz(s, e + .12)[1]), (*w.xz(s, e + .12)[:1], 10.15, w.xz(s, e + .12)[1]), .016, 'KStahl', 6)
    g.box(w, 11.0, 20.6, ERDE, HOF + .15, 0, 2.5, 'KBeton', faces='flrt', **N0)
    # Drehkreuz unter dem Vordach
    for s, d in ((18.5, .35), (18.5, 1.75), (20.0, .35), (20.0, 1.75)):
        x, z = w.xz(s, d)
        stab(g, (x, HOF, z), (x, 10.95, z), .06, 'KRahmen', 4)
    g.box(w, 18.4, 20.1, 10.80, 10.98, .25, 1.85, 'KRahmen', faces='flrtb', **N0)
    if not lmlib.GROB:
        x, z = w.xz(19.25, 1.05)
        stab(g, (x, HOF + .15, z), (x, 10.8, z), .05, 'KStahl', 8)
        for k in range(3):
            c = 2 * math.pi * k / 3 + .3
            for h in np.arange(.30, 2.1, .15):
                stab(g, (x, HOF + .15 + h, z), (x + .66 * math.cos(c), HOF + .15 + h, z + .66 * math.sin(c)), .019, 'KStahl', 5)
    # offener Torflügel mit Führungspfosten
    P, Q = w.xz(17.1, 2.62), w.xz(20.5, 3.05)
    f = Wand([P, Q])
    x, z = w.xz(16.56, 2.49)
    stab(g, (x, ERDE, z), (x, HOF + 2.0, z), .09, 'KRahmen', 4)
    for y in (HOF + .12, HOF + 1.0, HOF + 1.93):
        g.box(f, 0, f.L, y, y + .07, -.035, .035, 'KRahmen', faces='flrtb', **N0)
    if not lmlib.GROB:
        for s in np.linspace(.03, f.L - .03, 4):
            g.box(f, s - .035, s + .035, HOF + .19, HOF + 1.93, -.035, .035, 'KRahmen', faces='flr', **N0)
        for s in np.arange(.16, f.L - .1, .13):
            stab(g, (*f.xz(s, 0)[:1], HOF + .19, f.xz(s, 0)[1]), (*f.xz(s, 0)[:1], HOF + 1.93, f.xz(s, 0)[1]), .011, 'KRahmen', 4)


# ---------- Büroflügel im Westen
def westfluegel(g):
    nw, we, no = wand(NC, WC), wand(*WBOGEN, glatt=True), wand((-1561.19, 854.16), NC)
    ende = wand((-1572.7, 928.34), HX)
    paare = [(1.4, 3.4), (6.1, 8.1), (10.75, 12.75), (15.5, 17.5), (20.45, 22.55), (25.4, 27.5), (30.6, 32.65), (33.25, 35.35), (35.95, 38.0), (41.05, 43.3), (44.0, 46.1)]
    oben = [(a, b, 16.4, 18.5) for a, b in paare]
    mitte = [(a, b, 12.4, 14.5) for a, b in paare[:4]]
    erd = [(a, b, 8.0, 10.05) for a, b in paare[1:]]
    # Nordwestseite: Das Erdgeschoss trägt bis zum letzten Fenster ein Band aus Betonstein, darüber laufen Paneele
    ST = 9.40
    feld(g, nw, 0, nw.L, ST + .7, AT, 'KPaneel', ops=[loch(*f, tief=False) for f in oben + mitte])
    feld(g, nw, 0, nw.L, ERDE, ST + .7, 'KSockel', ops=[loch(*f, tief=False) for f in erd])
    feld(g, nw, 46.5, nw.L, ST, ST + .7, 'KPaneel', d=.01)
    for L, u, o in ((oben, 1.2, 46.4), (mitte, 1.2, 17.8), (erd, 5.9, 46.4)):
        for f in L:
            fenster(g, nw, *f, raum=0)
        y = L[0][3]
        g.box(nw, u, o, y + .02, y + .24, 0, .24, 'KBlende', **N0)      # Kasten des Sonnenschutzes über dem ganzen Band
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            for a, b, y0, y1 in L:                                      # Führungen stehen unter der Brüstung vor
                for s in (a - .06, b + .06):
                    g.box(nw, s - .025, s + .025, y0 - .45, y1, .02, .09, 'KRahmen', faces='flrb', **N0)
            g.grp = vor
    # Westseite: 25 Fenster als durchlaufendes Band, darunter fünf Gruppen, Sockel unter der Kante zurückgesetzt
    f = we.L / 66.5
    band = [((2.6 + 2.435 * i) * f, (2.6 + 2.435 * i + 2.14) * f, 16.35, 18.5) for i in range(25)]
    unten = [(a * f, b * f, 12.7, 14.75) for a, b in ((38.7, 40.8), (43.4, 45.5), (48.2, 50.3), (53.0, 54.95), (55.1, 57.05), (59.4, 61.3))]
    so = 2.4 * f
    feld(g, we, 0, we.L, SO_W, AT, 'KPaneel', ops=[loch(*q, tief=False) for q in band + unten])
    feld(g, we, 0, so, ST, SO_W, 'KPaneel')
    feld(g, we, 0, so, ERDE, ST, 'KSockel', d=-.02)
    feld(g, we, so, we.L, ERDE, SO_W, 'KSockel', d=-.45 if not lmlib.FLACH else 0)
    if not lmlib.GROB:
        S = np.linspace(so, we.L, 30)
        V, N = we.map(np.stack([S, S], 1), np.full((30, 2), SO_W), np.tile([-.45, 0], (30, 1)), np.tile([0, -1.0, 0], (30, 2, 1)))
        g.grid('KBlechG', V, N, np.stack([np.stack([S, S], 1), np.tile([0, .45], (30, 1))], -1), **N0)
        laibung(g, we, so, we.L, ERDE, SO_W, .45, 'KPaneel', 'l')
    for q in band + unten:
        fenster(g, we, *q, raum=0)
    for i in range(24):                                                 # hellblaue Felder zwischen den Fenstern des Bandes
        g.rect(we, band[i][1], band[i + 1][0], 16.35, 18.5, .015, 'KRahmen', **N0)
    g.box(we, 2.5 * f, 63.4 * f, 18.52, 18.76, 0, .22, 'KBlende', **N0)
    g.box(we, 38.5 * f, 61.5 * f, 14.77, 14.93, 0, .10, 'KBlende', **N0)
    feld(g, ende, 0, ende.L, SO_W, AT, 'KPaneel')
    feld(g, ende, 0, ende.L, ERDE, SO_W, 'KSockel', d=-.02)
    einfahrt(g, no)
    # Dach mit Lichthof
    rand = [punkt(NC)] + we.teil(0, we.L) + [punkt(p) for p in (HX, HW, HN, (-1558.49, 862.18), (-1562.48, 857.45), (-1561.19, 854.16))]
    d = 21.45 if not lmlib.FLACH else AT - .02
    ha, hq = np.array([-.361, .9325]), np.array([-.9325, -.361])
    hof = [tuple(np.array(punkt((-1572.6, 880.4))) + ha * a * 2.8 + hq * b * 4.6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if lmlib.GROB:
        g.dach('KDach', [(x, d, z) for x, z in rand], **N0)
    else:
        g.dach('KDach', [(x, d, z) for x, z in stadtlib.mit_loechern(rand, [hof])], **N0)
        for i in range(4):
            a, b = hof[i], hof[(i + 1) % 4]
            w = Wand([a, b])
            w = w if w.n[0] @ (np.mean(hof, 0) - np.array(w.xz(w.L / 2))) > 0 else Wand([b, a])
            g.rect(w, 0, w.L, 16.3, 21.45, 0, 'KPaneel', **N0)
            fenster(g, w, .4, w.L - .4, 17.2, 19.2, 0, 0, 'KRahmen', 3)
        g.poly('KDach', [(x, 16.3, z) for x, z in hof], n=(0, 1, 0), **N0)
    offen = [punkt((-1561.19, 854.16)), punkt(NC)] + we.teil(0, we.L) + [punkt(HX)]
    attika(g, np.array(offen), AT, 21.45, zu=False)
    # Staffelgeschoss mit weit ausladender weißer Dachplatte
    A, B_, C, D = (-1579.2, 842.6), (-1560.6, 856.6), (-1570.4, 876.4), (-1592.8, 858.6)
    wa = [wand(B_, A), wand(A, D), wand(D, C), wand(C, B_)]
    for i, w in enumerate(wa):
        g.rect(w, 0, w.L, 21.4, 26.0, 0, 'KCreme', **N0)
        if i in (1, 2) and not lmlib.FLACH:
            g.rect(w, 1.0, w.L - 1.0, 23.3, 25.2, .02, 'KGlasD', **N0)
            if not lmlib.GROB:
                for s in np.arange(1.0, w.L - .9, (w.L - 2.0) / round((w.L - 2.0) / 1.5)):
                    g.box(w, s - .04, s + .04, 23.3, 25.2, 0, .07, 'KRahmen', faces='flr', **N0)
    m = np.mean([A, B_, C, D], 0)
    P = []
    for q, a in ((A, .9), (D, 2.6), (C, 1.4), (B_, .5)):
        e = np.array(q) - m
        P.append(punkt(tuple(np.array(q) + e / np.hypot(*e) * a)))
    g.sweep('KWeiss', P, [(0, 26.05), (0, 26.62)], closed=True, smooth=False, **N0)
    g.poly('KWeiss', [(x, 26.62, z) for x, z in P], n=(0, 1, 0), **N0)
    if not lmlib.FLACH:
        g.poly('KCreme', [(x, 26.05, z) for x, z in P], n=(0, -1, 0), **N0)
    ach = (C[0] - D[0], C[1] - D[1])
    tonne(g, (-1580.4, 856.8), ach, 8.7, 2.2, 26.6, 26.95, 27.45)
    tonne(g, (-1573.6, 861.8), ach, 5.8, 2.2, 26.6, 26.95, 27.45)
    kasten(g, (-1576.6, 846.8), ach, 7.4, 4.2, 26.6, 28.10, 'KCreme', 'KDach')
    # Rückkühler hinter der Mauerkrone, zwei Reihen auf Stahlrahmen
    kz = (WC[0] - NC[0], WC[1] - NC[1])
    for i in range(7):
        t = np.array((-1590.4, 875.6)) + np.array([1.32, 2.72]) * i
        kasten(g, tuple(t), (1.32 * -2.72 + 6, 1.32), 5.0, 1.9, 22.1, 23.35, 'KLamelleG', 'KRost')
        if not lmlib.GROB:
            for q in (-2.0, 2.0):
                x, z = punkt((t[0] + q, t[1] + q * .3))
                stab(g, (x, 21.4, z), (x, 22.1, z), .05)


# ---------- Vorbauten im Süden und Osten
def vorbauten(g):
    sued, eck, ost = wand(SA, SB, SC, SD, glatt=True), wand(SD, SE_), wand(SE_, OE)
    nord, nordw, west = wand(OE, ON), wand(ON, OW), wand((-1552.69, 937.31), SA)
    # Südseite: ein Lamellenfeld, unten eine zurückgesetzte Zone aus Betonstützen, Platten und Lamellen
    f = sued.L / 27.36
    a, b, zo = 9.75 * f, 18.2 * f, 15.70
    z0, z1 = .55 * f, 26.3 * f
    feld(g, sued, 0, sued.L, zo, AT, 'KPaneel', ops=[loch(a, b, 17.75, 21.95)])
    lamellen(g, sued, a, b, 17.75, 21.95, 'KLamelleG')
    feld(g, sued, 0, z0, ERDE, zo, 'KPaneel')
    feld(g, sued, z1, sued.L, 12.4, zo, 'KPaneel')
    feld(g, sued, z1, sued.L, ERDE, 12.4, 'KSockel', d=-.02)
    t = .30 if not lmlib.FLACH else 0
    laibung(g, sued, z0, z1, ERDE, zo, .30, 'KBlechG', 'lrt')
    g.rect(sued, z0, z1, 12.42, zo, -t, 'KPlatte', **N0)
    g.rect(sued, z0, z1, 10.35 - (.12 if not lmlib.FLACH else 0), 12.42 + (.24 if not lmlib.FLACH else 0), -t - (.08 if not lmlib.FLACH else 0), 'KLamelleG', **N0)
    g.rect(sued, z0, z1, ERDE, 10.35, -t, 'KPlatte', **N0)
    n = 10
    for i in range(1, n):
        s = z0 + (z1 - z0) * i / n
        g.box(sued, s - .07, s + .07, ERDE, zo, -t, -t + .06, 'KPlatte', faces='flr', **N0)
    # Ecke zur Straße
    feld(g, eck, 0, eck.L, 12.4, AT, 'KPaneel', ops=[loch(.35, 6.75, 17.65, 21.85)])
    lamellen(g, eck, .35, 6.75, 17.65, 21.85, 'KLamelleG')
    feld(g, eck, 0, eck.L, ERDE, 12.4, 'KSockel', d=-.02)
    # Ostseite: drei gleiche Torfelder im Abstand von 22,3 m, dazwischen Rolltore im Sockel
    F = [(11.2, 23.1), (33.8, 45.0), (55.7, 66.4)]
    klein = [(26.0, 28.5, 20.1, 21.0), (47.8, 50.2, 20.1, 21.0), (57.8, 59.9, 20.1, 21.0), (73.7, 76.0, 20.1, 21.0), (9.3, 10.7, 14.7, 15.5), (77.0, 78.4, 15.4, 16.2)]
    tore = [(3.4, 6.7, 12.2), (9.1, 10.2, 12.2), (25.5, 29.4, 12.45), (47.5, 51.3, 12.45), (69.0, 72.6, 12.45), (78.2, 79.1, 12.45), (85.3, 86.1, 12.45)]
    lue = [(1.0, 2.7, 10.7, 12.3), (31.0, 32.6, 10.7, 12.3), (53.0, 55.0, 10.7, 12.3), (74.4, 75.8, 10.7, 12.3)]
    feld(g, ost, 0, ost.L, SO_O, AT, 'KPaneel', ops=[loch(p, q, SO_O, 17.85) for p, q in F] + [loch(87.7, 94.6, SO_O, 13.74), loch(99.9, 109.7, SO_O, 13.74)] + [loch(*k, tief=False) for k in klein])
    feld(g, ost, 0, ost.L, ERDE, SO_O, 'KSockel', ops=[loch(p, q, ERDE, SO_O) for p, q in F] + [loch(p, q, ERDE, o) for p, q, o in tore] + [loch(87.7, 94.6, ERDE, SO_O), loch(99.9, 109.7, 10.7, SO_O)] + [loch(*k, tief=False) for k in lue], d=-.02)
    for k in klein:
        lamellen(g, ost, *k, 'KLamelleG', .06)
    for k in lue:
        lamellen(g, ost, *k, 'KLamelleS', .12, 'KDunkel', d=-.02)
    for p, q, o in tore:
        tor(g, ost, p, q, ERDE, o, d=-.02)
    for p, q in F:
        t = .45 if not lmlib.FLACH else 0
        laibung(g, ost, p, q, ERDE, 17.85, .45, 'KBlech', 'lrt')
        k = (q - p) / 11.9
        fe = [(p + x0 * k, p + x1 * k, y0, y1) for y0, y1 in ((10.35, 12.45), (15.15, 17.55)) for x0, x1 in ((.15, 1.75), (2.0, 3.7), (4.05, 5.95), (7.35, 9.1), (9.4, 11.4))]
        feld(g, ost, p, q, ERDE, 17.85, 'KTafel', d=-t, ops=[loch(*e) for e in fe])
        for e in fe:
            lamellen(g, ost, *e, 'KLamelleT', .10, 'KTafel', d=-t)
    # Tor aus hellen Platten mit drei Lamellenfeldern, daneben ein breites Lüftungsfeld unter der Rohrbrücke
    laibung(g, ost, 87.7, 94.6, ERDE, 13.74, .20, 'KBlech', 'lrt')
    lf = [(88.0 + 2.2 * i, 90.0 + 2.2 * i, 10.35, 12.55) for i in range(3)]
    feld(g, ost, 87.7, 94.6, ERDE, 13.74, 'KPlatteT', d=-.20 if not lmlib.FLACH else 0, ops=[loch(*e) for e in lf])
    for e in lf:
        lamellen(g, ost, *e, 'KLamelleB', .10, 'KBlech', d=-.20 if not lmlib.FLACH else 0)
    lamellen(g, ost, 99.9, 109.7, 10.7, 13.74, 'KLamelleB', .16)
    # Strahler auf Auslegern über dem Hof
    if not lmlib.FLACH:
        for s in (8.6, 24.9, 47.2, 68.8, 86.4, 111.2):
            x0, z0_ = ost.xz(s, 0)
            x1, z1_ = ost.xz(s + .1, 1.55)
            stab(g, (x0, 14.15, z0_), (x1, 13.85, z1_), .045)
            g.box(ost, s - .22, s + .42, 13.72, 13.86, 1.35, 1.85, 'KStrahler', **N0)
    # Nordseite: Paneele im engeren Raster, über dem Sockel ein durchgehendes Lüftungsfeld
    feld(g, nord, 0, nord.L, SO_O, AT, 'KPaneelN', ops=[loch(6.6, 28.45, SO_O, 13.74)])
    feld(g, nord, 0, nord.L, ERDE, SO_O, 'KSockel', d=-.02, ops=[loch(6.6, 28.45, 10.7, SO_O)])
    lamellen(g, nord, 6.6, 28.45, 10.7, 13.74, 'KLamelleB', .16)
    # Wand unter der Halle im Winkel zum Büroflügel, die Farbstreifen laufen über die Schattenfuge hinweg weiter
    unten = wand(HC, HD_)
    g.rect(unten, 0, unten.L, SO_O, AT, 0, 'KBildU', **N0)
    feld(g, unten, 0, unten.L, ERDE, SO_O, 'KSockel', d=-.02)
    for w in (nordw, west, wand(HD_, (-1558.49, 862.18)), wand((-1558.49, 862.18), (-1562.48, 857.45), (-1561.19, 854.16))):
        feld(g, w, 0, w.L, SO_O, AT, 'KPaneelN')
        feld(g, w, 0, w.L, ERDE, SO_O, 'KSockel', d=-.02)
    rand = sued.teil(0, sued.L) + [punkt(p) for p in (SE_, OE, ON, OW, (-1531.37, 865.37), HC, (-1555.58, 862.6), HW, HX, (-1559.88, 929.63), HY, (-1552.69, 937.31))]
    d = DA if not lmlib.FLACH else AT - .02
    g.dach('KDach', [(x, d, z) for x, z in rand], **N0)
    offen = [punkt((-1552.69, 937.31))] + sued.teil(0, sued.L) + [punkt(p) for p in (SE_, OE, ON, OW)]
    attika(g, np.array(offen), AT, DA, zu=False)
    attika(g, np.array([punkt(p) for p in (HB, HC, HD_, (-1558.49, 862.18), (-1562.48, 857.45), (-1561.19, 854.16))]), AT, DA, zu=False)
    reling(g, sued, .3, sued.L - .1, AT, -.22)
    reling(g, eck, .1, eck.L - .1, AT, -.22)
    reling(g, nord, .1, nord.L - .1, AT, -.22, h=.42, pf=1.45, holme=(.42,))
    # höherer Teil im Hof: helle Platten über einem umlaufenden Lüftungsband
    hof = [(-1498.37, 856.45), (-1519.11, 848.69), (-1519.87, 850.7), (-1525.03, 848.75), (-1531.37, 865.37), (-1505.36, 875.11)]
    P = [punkt(p) for p in hof]
    t, HO_, HU = .22 if not lmlib.FLACH else 0, 28.25, 25.6
    for i in range(6):
        w = Wand([P[i], P[(i + 1) % 6]])
        if i == 4:                                                       # die Seite zur Halle ist verdeckt
            continue
        g.rect(w, 0, w.L, HU, HO_, 0, 'KBlock', **N0)
        g.rect(w, 0, w.L, DA - .2, HU, -t, 'KLamelleB', **N0)
        if i in (2, 3):
            feld(g, w, 0, w.L, SO_O, DA, 'KPaneelN')
            feld(g, w, 0, w.L, ERDE, SO_O, 'KSockel', d=-.02)
    if not lmlib.FLACH:
        g.sweep('KBlechG', P, [(-t, HU), (0, HU)], closed=True, smooth=False, **N0)
    attika(g, np.array(P), HO_, 26.6)
    g.dach('KDach', [(x, 26.6 if not lmlib.FLACH else HO_ - .02, z) for x, z in P], **N0)
    vorn, seite = Wand([P[0], P[1]]), Wand([P[5], P[0]])
    leiter(g, vorn, 12.2, 22.4, 29.4)
    leiter(g, seite, seite.L - 1.6, 22.4, 29.4)
    if not lmlib.GROB:                                                   # Schutzhauben der Ausstiege
        for w, s in ((vorn, 12.2), (seite, seite.L - 1.6)):
            reling(g, w, s - .7, s + .7, HO_, -.22)
    # Dunstrohr mit Winkel, flache Lüfter
    x, z = punkt((-1511.6, 854.0))
    g.tube('KTankD', [(x, 26.6, z), (x, 28.9, z), (x + .25, 29.35, z - .1), (x + .75, 29.55, z - .3), (x + 1.2, 29.3, z - .5)], .32, 10, **N0)
    for px, pz, y, r_ in ((-1502.0, 843.2, DA, .82), (-1508.6, 862.0, 26.6, .7), (-1516.5, 860.5, 26.6, .6)):
        g.lathe('KTankD', punkt((px, pz)), [(r_ * .8, y), (r_ * .8, y + .9), (r_, y + .95), (r_, y + 1.45), (r_ * .4, y + 1.65), (.02, y + 1.66)], 18, **N0)
    # Schornstein und Gerüst mit Schalldämpfern vor der Hallenwand, jünger als die Fotos, Maße aus dem Laserscan
    c = punkt((-1528.7, 860.7))
    n = 10 if lmlib.FLACH else 16 if lmlib.GROB else 36
    g.lathe('KStahl', c, [(1.55, y) for y in ((26.6, 43.3) if lmlib.GROB else np.linspace(26.6, 43.3, 7))], n, **N0)
    g.lathe('KDunkel', c, [(1.55, 43.3), (1.42, 43.32), (1.40, 42.4), (.02, 42.4)], n, **N0)
    kasten(g, (-1523.2, 861.6), (HB[0] - HC[0], HB[1] - HC[1]), 6.4, 3.4, 27.4, 32.4, 'KBlech')
    if not lmlib.GROB:
        for y in (30.0, 34.0, 38.0, 42.0):
            ringrohr(g, 'KStahl', c, 1.58, y, .05, 28)
    # freistehendes Abluftrohr vor der Nordwand, aus zwei Fotos eingemessen
    c = punkt((-1492.25, 842.68))
    g.lathe('KRohr', c, [(.95, y) for y in ((ERDE, 23.9) if lmlib.GROB else np.linspace(ERDE, 23.9, 14))], n, **N0)
    g.lathe('KDunkel', c, [(.86, 23.9), (.86, 24.3)], n, **N0)
    g.lathe('KRohr', c, [(.95, 24.3), (.95, 25.45), (.90, 25.5), (.02, 25.82)], n, **N0)
    if not lmlib.GROB:
        for k in range(10):
            a = 2 * math.pi * k / 10
            x, z = c[0] + .92 * math.cos(a), c[1] + .92 * math.sin(a)
            stab(g, (x, 23.85, z), (x, 24.35, z), .03, 'KRohr', 4)
        m = np.array(nord.xz(7.66)) - np.array(c)                        # Verstrebung zur Wand
        for q in (-1.5, 1.5):
            e = nord.xz(7.66 + q)
            stab(g, (c[0], 18.0, c[1]), (e[0], 17.8, e[1]), .05, 'KStahl', 5)


# ---------- Schornsteine
def schornsteine(g):
    n = 12 if lmlib.FLACH else 20 if lmlib.GROB else 56
    for i, p in enumerate(SCHLOTE):
        c = punkt(p)
        Y = [ERDE, 85.75] if lmlib.FLACH else list(np.linspace(ERDE, 85.75, 6 if lmlib.GROB else 27))
        g.lathe('KSchlot', c, [(2.85, y) for y in Y], n, **N0)
        g.lathe('KRing', c, [(2.85, 85.75), (3.0, 85.82), (3.52, 86.45), (3.52, 86.85)], n, **N0)
        g.lathe('KStahlB', c, [(3.52, 86.85), (2.95, 86.87), (2.95, 88.05), (3.02, 88.1), (3.02, 88.45), (2.45, 88.5)], n, **N0)
        g.lathe('KDunkel', c, [(2.45, 88.5), (2.40, 87.0), (.02, 87.0)], 12 if lmlib.GROB else 28, **N0)
        if not lmlib.GROB:
            for y in (87.42, 87.95):
                ringrohr(g, 'KStahlB', c, 3.44, y, .022, 40)
            for k in range(20):
                a = 2 * math.pi * k / 20
                x, z = c[0] + 3.44 * math.cos(a), c[1] + 3.44 * math.sin(a)
                stab(g, (x, 86.85, z), (x, 87.97, z), .020, 'KStahlB', 4)
            g.lathe('KBlechG', c, [(2.98, ERDE), (2.98, 8.9), (2.85, 9.0)], n, **N0)
    # Rauchgaskanäle zwischen Halle und Schornstein: heller Kasten, darunter die schräge Verkleidung
    bild = wand(HW, HX, HY, HZ, HS, glatt=True)
    L = np.linspace(0, bild.L, 400)
    pos, _ = bild.at(L)
    for p in SCHLOTE:
        c = np.array(punkt(p))
        s = float(L[np.argmin(np.hypot(*(pos - c).T))])
        ab = float(np.hypot(*(np.array(bild.xz(s)) - c)))
        g.box(bild, s - 1.35, s + 1.35, 30.6, 37.6, -.1, ab - 2.0, 'KBlech', faces='lrtb', **N0)


def bau():
    g = Geo()
    halle(g)
    hallendach(g)
    westfluegel(g)
    vorbauten(g)
    schornsteine(g)
    if not lmlib.GROB:
        we = wand(*WBOGEN, glatt=True)
        su = wand(SA, SB, SC, SD, glatt=True)
        duenn = lambda w: [w.xz(s) for s in np.linspace(0, w.L, 9)]
        g.kol([punkt((-1561.19, 854.16)), punkt(NC)] + duenn(we) + [punkt(HX), punkt(HW), punkt(HN)], ERDE, AT)
        g.kol([punkt((-1552.69, 937.31))] + duenn(su) + [punkt(p) for p in (SE_, OE, ON, OW, (-1525.03, 848.75), HB, HC, HN, HW, HX)], ERDE, AT)
        g.kol([punkt(p) for p in (HS, HO, HA, HB, HC, HN, HW, HX, HY, HZ)], AT, OK)
        for p in SCHLOTE:
            c = punkt(p)
            g.kol([(c[0] + 2.85 * math.cos(a), c[1] + 2.85 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], ERDE, 86.8)
    return g
