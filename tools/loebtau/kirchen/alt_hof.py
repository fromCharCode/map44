"""Alter Annenfriedhof, Einfriedung und Denkmale: Putzmauer mit Abdeckung und Wandgräbern, Stele und Schriftkante des Gräberfelds von 2006,
Obelisk für die Opfer des Maiaufstands 1849, verhüllte Figur am Hauptweg.

Mauerzug aus OpenStreetMap, im Süden und Westen nach den städtischen Luftbildern 2009 bis 2025 berichtigt (bis 4 m), Höhe aus DOM1 (1,3 bis
2,0 m), Pfeiler der Straßenmauer alle 5 m. Nach Nordwesten steht der Friedhof auf einer rund 9,5 m hohen Stützmauer über
einem Parkplatz (DOM1); das Höhenraster der Kachel verschleift sie zur Böschung, loebtau_kirchhof.gd stellt dort die Kante her (STUETZE, gleiche
Regel in beiden Dateien). Aus denselben Luftbildern: eingefasste Grabstellen im Nordwesten und Nordosten (FELDER, REIHE), zwei Grabmale mit
Kupferdach in der Mauer (KUPFER), Strebepfeiler an der Stützmauer, Wandgräber an den Innenmauern (FEST). Stele und Schriftkante aus Luftbild und zwei Fotos,
Obelisk nach Foto.
Annahme: Form der einzelnen Wandgräber (nach Fotos vom selben Friedhof, ohne Namen), Höhe der Grabmale mit Kupferdach, Steinsatz der Stützmauer, Lage der Figur aus einem Foto geschätzt.
"""
from umfeld import *
from annen_ost import aedikula, tafel, bogengruft, gitter

# Oberkante der Stützmauer von Südwest nach Nordost, die Außenseite liegt links der Laufrichtung (Nordwesten)
STUETZE = [(-1383.3, 1588.7), (-1370.3, 1577.4), (-1356.1, 1572.9), (-1353.8, 1575.1), (-1282.2, 1504.9), (-1246.1, 1495.1), (-1231.8, 1489.8), (-1218.2, 1485.1)]


def stuetzlinie(x, z):
    """(Abstand, außen positiv; Lotpunkt; Normale nach außen) zur Stützmauer oder None"""
    best = None
    for a, b in zip(STUETZE[:-1], STUETZE[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz)
        f = ((x - a[0]) * dx + (z - a[1]) * dz) / L / L
        if (f < 0 and a == STUETZE[0]) or (f > 1 and b == STUETZE[-1]):
            continue
        f = min(max(f, 0), 1)
        q = (a[0] + dx * f, a[1] + dz * f)
        e = math.hypot(x - q[0], z - q[1])
        n = (dz / L, -dx / L)
        if best is None or e < abs(best[0]):
            best = (math.copysign(e, (x - q[0]) * n[0] + (z - q[1]) * n[1]), q, n)
    return best


class Kante(Ort):
    """Gelände mit hergestellter Mauerkante"""

    def h(self, q):
        s = stuetzlinie(*q)
        y = gelaende(*q)
        if s and -8 < s[0] < .8:
            y = max(y, gelaende(s[1][0] - s[2][0] * 8.5, s[1][1] - s[2][1] * 8.5))
        elif s and .8 <= s[0] < 9:
            y = min(y, gelaende(s[1][0] + s[2][0] * 9.5, s[1][1] + s[2][1] * 9.5))
        return y - self.y


O = Kante(-1250.0, 1600.0, 20.5)
INFO = {"file": "alt_hof.glb", "x": O.x, "z": O.z, "y": O.y, "yaw": 0.0, "teilhoehe": 40.0, "zelle": 60.0, "boden": None, "glied": .10,
        "notes": "Alter Annenfriedhof: Mauer mit Wandgräbern, Stele und Schriftkante 2006, Obelisk 1849, Figur am Hauptweg"}
HM = 1.80
MAUERN = [[(-1180.9, 1572.6), (-1151.8, 1538.2), (-1150.2, 1539.5)], [(-1147.1, 1542.1), (-1120.3, 1564.4)], [(-1117.2, 1566.9), (-1114.2, 1569.4), (-1155.5, 1626.0), (-1159.2, 1625.0), (-1164.4, 1627.0), (-1168.9, 1631.2)],
          [(-1171.5, 1634.3), (-1172.9, 1636.5), (-1175.6, 1643.8), (-1173.1, 1649.7)],
          [(-1173.1, 1649.7), (-1248.5, 1751.9), (-1283.3, 1710.5), (-1318.1, 1675.4), (-1353.2, 1639.8), (-1388.1, 1604.4), (-1383.3, 1588.7)], [(-1218.2, 1485.1), (-1151.8, 1538.2)]]
# Mauern im Inneren, sie trennen das Gräberfeld von 2006 und den Südteil ab
TRENN = [[(-1353.6, 1575.4), (-1331.8, 1596.6)], [(-1327.4, 1600.8), (-1283.9, 1643.3)], [(-1280.8, 1647.4), (-1260.3, 1666.4), (-1225.2, 1626.1)]]
# Erbbegräbnisse aus dem Luftbild: Lage an der Mauer, Blickpunkt (Seite), Form, Gitter
MITTE = (-1265.0, 1605.0)
FEST = [((-1349.0, 1580.0), (-1370, 1600), 1, 0), ((-1324.8, 1603.3), (-1300, 1590), 0, 1), ((-1321.5, 1606.6), (-1300, 1590), 3, 0), ((-1314.8, 1613.1), (-1300, 1590), 2, 0),
        ((-1305.6, 1622.1), (-1330, 1640), 1, 1), ((-1293.5, 1633.9), (-1330, 1660), 1, 1), ((-1289.5, 1637.8), (-1270, 1620), 1, 0), ((-1296.0, 1631.5), (-1270, 1620), 0, 1),
        ((-1250.4, 1655.4), (-1230, 1670), 1, 1), ((-1247.0, 1651.2), (-1230, 1670), 0, 1), ((-1254.0, 1659.5), (-1270, 1640), 3, 0),
        ((-1291.3, 1701.4), MITTE, 3, 0), ((-1354.4, 1639.6), MITTE, 5, 0)]
# Straßenmauern mit Pfeilern alle 5 m: Anfang, Ende, erster Pfeiler
PFEILER = [((-1173.1, 1649.7), (-1248.5, 1751.9), .7), ((-1114.2, 1569.4), (-1155.5, 1626.0), 2.0)]
# Eingefasste Grabstellen: Mitte, Richtung der Längsseite, Länge, Tiefe, Füllung, Steine (Lage längs, quer, Breite, Höhe, Werkstoff)
NW1, NW2, ST, NO = (13.0, -11.3), (14.2, -4.5), (71.6, -70.2), (66.4, 53.1)
FELDER = [((-1378.0, 1587.9), NW1, 2.7, 2.3, 'MulchDunkel', [(0, -.55, .80, .85, 'GrabDunkel')]),
          ((-1373.9, 1583.8), NW1, 3.2, 2.5, 'MulchDunkel', [(.2, -.6, .75, .80, 'GrabDunkel')]),
          ((-1367.8, 1579.3), NW2, 4.9, 3.0, 'SplittHell', [(i * .85 - 1.7, 0, .34, .30, 'SteleHell') for i in range(5)]),
          ((-1358.3, 1576.0), NW2, 5.0, 3.0, 'MulchDunkel', [(-.2, -.8, .55, .75, 'SteleHell'), (1.7, -.8, .50, .6, 'SandAnnen')]),
          ((-1318.3, 1542.6), ST, 5.0, 2.6, 'SplittHell', []), ((-1313.9, 1538.3), ST, 4.1, 2.6, 'SplittHell', [(.9, -.7, .6, .8, 'SandAnnen')]),
          ((-1272.2, 1503.8), (36.1, -9.8), 2.6, 2.2, 'MulchDunkel', [(0, -.6, .6, .9, 'SandAnnen')]),
          ((-1186.9, 1513.1), NO, 3.2, 2.2, 'SplittHell', [(0, -.6, .7, .9, 'GrabDunkel')]),
          ((-1184.4, 1515.0), NO, 1.6, 2.0, 'MulchDunkel', [(0, -.6, .6, .8, 'SandAnnen')]), ((-1183.0, 1516.1), NO, 1.6, 2.0, 'MulchDunkel', [(0, -.6, .6, .8, 'GrabDunkel')]),
          ((-1339.9, 1657.4), (-69.4, -72.0), 1.9, 1.5, 'MulchDunkel', [(0, -.4, .7, .7, 'GrabDunkel')])]
REIHE = ((-1195.6, 1504.7), (-1187.5, 1511.1), 6)             # sechs gleiche Grabstellen vor gemeinsamer Rückwand
KUPFER = [((-1319.3, 1541.2), MITTE, 2.4), ((-1171.7, 1523.0), (-1200, 1560), 2.4)]


def wandgrab(g, m, blick, art, gitt, form=None):
    """Grabmal vor der Mauerfläche; m: Punkt auf der Mauerlinie"""
    m = np.array(m, float)
    s = min(((abs((b[0] - a[0]) * (m[1] - a[1]) - (b[1] - a[1]) * (m[0] - a[0])) / math.dist(a, b), a, b) for P in MAUERN + TRENN + [STUETZE] for a, b in zip(P, P[1:])
             if -.05 < np.dot(m - a, np.subtract(b, a)) / math.dist(a, b) ** 2 < 1.05), key=lambda e: e[0])
    a, b = np.array(s[1]), np.array(s[2])
    t = (b - a) / np.linalg.norm(b - a)
    m = a + t * ((m - a) @ t)
    n = np.array([-t[1], t[0]])
    if n @ (np.array(blick) - m) < 0:
        t, n = -t, -n                                        # Vorderseite zum Betrachter
    w = Wand([O.p(m - t * 2 + n * .19), O.p(m + t * 2 + n * .19)])
    y = min(O.h(tuple(m + n * .4)), O.h(tuple(m + n * 1.4))) - .02
    if art == 0:
        aedikula(g, w, 2, y, 1.6, 2.7, mat='SandAnnen')
    elif art == 1:                                           # breites Erbbegräbnis: Rückwand, drei Tafeln, Giebel
        g.box(w, .35, 3.65, y, y + 2.15, -.1, .16, 'SandAnnen', faces='flr', **F)
        for q in (-1.1, 0, 1.1):
            g.box(w, 2 + q - .36, 2 + q + .36, y + .62, y + 1.72, .16, .19, 'GrabDunkel', faces='flrtb', **W)
        g.box(w, .2, 3.8, y + 2.15, y + 2.36, -.15, .26, 'SandAnnen', faces='flrtb', **W)
        giebelwand(g, w, [(1.2, y + 2.36), (2, y + 2.86), (2.8, y + 2.36)], y + 2.36, d=.20, mat='SandAnnen', **W)
        giebelkante(g, w, [(1.1, y + 2.36), (2, y + 2.92), (2.9, y + 2.36)], .10, .26, .2, 'SandAnnen', age=.45)
    elif art == 2:
        bogengruft(g, w, 2, y, 'SandAnnen')
    elif art == 3:
        g.box(w, 1.25, 2.75, y, y + 1.95, -.1, .12, 'SandAnnen', faces='flrt', **F)
        tafel(g, w, 2, y + .75, .72, .85, 'SandAnnen', kreuzchen=False)
    else:
        g.box(w, 1.55, 2.45, y + .55, y + 1.45, 0, .05, 'GrabDunkel' if art == 4 else 'SandAnnen', faces='flrtb', **W)
    if art < 3:                                              # die Rückseite ragt über die Mauer und ist von drüben zu sehen
        L = [[(1.2, 2.36), (2, 2.62), (2.8, 2.36)], [(.35, 2.36), (2, 2.86), (3.65, 2.36)],
             [(2 - 1.22 * math.cos(i * math.pi / 6), 1.95 + 1.22 * math.sin(i * math.pi / 6)) for i in range(7)]][art]
        a, b, top = L[0][0], L[-1][0], L[0][1]
        g.box(w, a, b, y + 1.0, y + top, -.34, .02, 'SandAnnen', faces='lr', **W)
        r = Wand([w.xz(4, -.34), w.xz(0, -.34)])
        giebelwand(g, r, [(4 - s, y + h) for s, h in L[::-1]], y + 1.0, d=0, mat='SandAnnen', **W)
        if art == 2:
            giebelwand(g, w, [(s, y + h) for s, h in L], y, d=0, mat='SandAnnen', **W)
        for (s0, h0), (s1, h1) in zip(L[:-1], L[1:]):        # Oberseite zwischen Vorder- und Rückseite
            A, B, C, D = w.xz(s0, .1), w.xz(s1, .1), w.xz(s1, -.34), w.xz(s0, -.34)
            viereck(g, 'SandAnnen', (A[0], y + h0, A[1]), (B[0], y + h1, B[1]), (C[0], y + h1, C[1]), (D[0], y + h0, D[1]), [(0, 0), (1, 0), (1, .5), (0, .5)], **W)
    if gitt:
        P = [tuple(np.array(w.xz(*q))) for q in ((.1, .1), (.1, 2.2), (3.9, 2.2), (3.9, .1))]
        for a, b in zip(P[:-1], P[1:]):                      # Steinkante unter dem Gitter
            v = Wand([a, b])
            g.box(v, -.09, v.L + .09, y - .4, y + .16, -.09, .09, 'KanteStein', faces='flrt', **W)
            v = Wand([b, a])
            g.rect(v, -.09, v.L + .09, y - .4, y + .16, .09, 'KanteStein', **W)
        gitter(g, P, y + .16, .70, 'RostEisen', teil=.19)


def stuetzmauer(g, schritt=6.0, kappe='KappeAnnen'):
    """gebößte Wand vom Parkplatz bis zum Friedhof, Absatz mit Abdeckplatte, darauf die Brüstungsmauer"""
    # Das Höhenraster fällt unter der Brüstung an wenigen Stellen bis 0,8 m ab, deshalb gründet sie tiefer als die übrigen Mauern
    mauer(g, O, STUETZE, 1.35, .40, 'PutzMauer', kappe, schritt=schritt, tief=1.0)
    S = teilen(STUETZE, schritt)
    ecken = [S[0][0]] + [b for _, b in S]
    n = []
    for i, q in enumerate(ecken):                            # Normale nach außen, an Knicken auf Gehrung
        r = [np.subtract(ecken[k + 1], ecken[k]) for k in (i - 1, i) if 0 <= k < len(ecken) - 1]
        r = [np.array([v[1], -v[0]]) / np.linalg.norm(v) for v in r]
        m = sum(r) / len(r)
        n.append(m / (m @ m))
    lauf = 0.0
    for i in range(len(ecken) - 1):
        q = []
        for j in (i, i + 1):
            p = np.array(O.p(ecken[j]))
            oben = O.h(tuple(np.array(ecken[j]) - n[j] * 1.0))
            unten = O.h(tuple(np.array(ecken[j]) + n[j] * 3.0)) - .4
            q.append([(p[0] + n[j][0] * d, y, p[1] + n[j][1] * d) for d, y in ((1.9, unten), (1.0, oben - .12), (1.08, oben - .12), (1.08, oben + .02), (.15, oben + .10))])
        L = math.dist(ecken[i], ecken[i + 1])
        a, b = q
        for k, mat in ((0, 'MauerStuetze'), (1, 'KappeAnnen'), (2, 'KappeAnnen'), (3, 'KappeAnnen')):
            v0, v1 = (a[k][1], a[k + 1][1]) if k != 3 else (0, .9)
            viereck(g, mat, b[k], a[k], a[k + 1], b[k + 1], [(lauf + L, v0), (lauf, v0), (lauf, v1), (lauf + L, v1)], **(F if k == 0 else W))
        if not lmlib.GROB:
            g.kol([(p[0], p[2]) for p in (a[0], b[0], b[4], a[4])], min(a[0][1], b[0][1]), min(a[3][1], b[3][1]))
        lauf += L


def wandgraeber(g):
    for m, blick, art, gitt in FEST:
        wandgrab(g, m, blick, art, gitt)


def rahmen(m, richt, blick):
    """Punkt, Längsrichtung und Tiefenrichtung; die Tiefe zeigt zum Betrachter"""
    t = np.array(richt, float) / np.linalg.norm(richt)
    n = np.array([-t[1], t[0]])
    if n @ (np.array(blick, float) - m) < 0:
        n = -n
    return np.array(m, float), t, n


def grabstein(g, q, t, n, br, ho, mat, dick=.16):
    """aufrechter Stein mit flachem Bogen; Schriftseite nach n"""
    a, b = O.p(tuple(q - t * br / 2)), O.p(tuple(q + t * br / 2))
    w = Wand([a, b])
    if w.n[0] @ n < 0:
        w = Wand([b, a])
    y = O.h(tuple(q))
    P = [(0, y + ho * .86)] + [(br * i / 6, y + ho * (.86 + .14 * math.sin(math.pi * i / 6))) for i in range(1, 6)] + [(br, y + ho * .86)]
    giebelwand(g, w, P, y - .25, d=dick / 2, mat=mat, **W)
    v = Wand([tuple(w.p[1]), tuple(w.p[0])])
    giebelwand(g, v, [(br - s, h) for s, h in P[::-1]], y - .25, d=dick / 2, mat=mat, **W)
    R = [(0, y - .25)] + P + [(br, y - .25)]
    for (s0, h0), (s1, h1) in zip(R[:-1], R[1:]):
        A, B, C, D = w.xz(s0, dick / 2), w.xz(s1, dick / 2), w.xz(s1, -dick / 2), w.xz(s0, -dick / 2)
        viereck(g, mat, (A[0], h0, A[1]), (B[0], h1, B[1]), (C[0], h1, C[1]), (D[0], h0, D[1]), [(0, 0), (.3, 0), (.3, dick), (0, dick)], **W)


def felder(g):
    for m, richt, l, b, erde, steine in FELDER:
        m, t, n = rahmen(m, richt, MITTE)
        beet(g, O, [tuple(m + t * l / 2 * i + n * b / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .16, .14, 'KanteStein', erde)
        for u, v, br, ho, mat in steine:
            grabstein(g, m + t * u + n * v, t, n, br, ho, mat)


def reihe(g):
    """Rückwand mit Abdeckung, davor gleich breite Grabstellen mit Steinkante, Platte und Tafel"""
    A, B, k = REIHE
    A, B = np.array(A), np.array(B)
    m, t, n = rahmen((A + B) / 2, B - A, MITTE)
    L = np.linalg.norm(B - A)
    mauer(g, O, [tuple(A), tuple(B)], 1.65, .30, 'SandAnnen', 'KappeHell', schritt=L)
    for i in range(k):
        c = A + t * L * (i + .5) / k + n * 1.25
        z = L / k / 2 - .07
        beet(g, O, [tuple(c + t * z * p + n * 1.05 * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .15, .12, 'KanteStein', 'MulchDunkel')
        a, b = O.p(tuple(c - n * 1.10 - t * .42)), O.p(tuple(c - n * 1.10 + t * .42))
        w = Wand([a, b])
        if w.n[0] @ n < 0:
            w = Wand([b, a])
        y = O.h(tuple(c))
        g.box(w, 0, w.L, y + .55, y + 1.30, -.02, .05, 'GrabDunkel' if i % 3 else 'SandAnnen', faces='flrtb', **W)
        P = [O.p(tuple(c + n * .1 + t * p * .40 + n * q * .62)) for p, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        if sum(P[j][0] * P[(j + 1) % 4][1] - P[(j + 1) % 4][0] * P[j][1] for j in range(4)) > 0:
            P = P[::-1]
        for v in seiten(P):
            g.rect(v, 0, v.L, y, y + .20, 0, 'GrabDunkel', **W)
        g.poly('GrabDunkel', [(x, y + .20, q) for x, q in P], n=(0, 1, 0), **W)


def kupfergrab(g, m, blick, br, fern=False):
    """Grabmal in der Mauer: Sandsteinkörper mit Pilastern und Schriftplatte, der hinten über die Mauer hinaussteht, darauf ein flaches Kupferdach"""
    a, b = min(((a, b) for P in MAUERN + [STUETZE] for a, b in zip(P, P[1:])), key=lambda e: math.dist(e[0], m) + math.dist(e[1], m) - math.dist(*e))
    m, t, n = rahmen(m, np.subtract(b, a), blick)
    y = O.h(tuple(m + n * .8)) - .02
    ho, h, v = 3.05, br / 2, .32                             # Vorderseite vor der Abdeckung der Mauer
    ring = lambda e: [O.p(tuple(m + t * (h + e) * p + n * q)) for p, q in ((-1, v + e), (1, v + e), (1, -.80 - e), (-1, -.80 - e))]
    R = ring(0)
    um = sum(R[j][0] * R[(j + 1) % 4][1] - R[(j + 1) % 4][0] * R[j][1] for j in range(4)) > 0
    R = R[::-1] if um else R
    for w in seiten(R):
        g.rect(w, 0, w.L, y - .3, y + ho, 0, 'SandAnnen', **F)
    if not fern:
        w = next(w for w in seiten(R) if w.n[0] @ n > .9)
        g.box(w, -.05, w.L + .05, y - .3, y + .45, 0, .16, 'SandAnnen', faces='flrt', **W)
        for s in (.22, w.L - .22):
            g.box(w, s - .15, s + .15, y + .45, y + ho - .42, 0, .10, 'SandAnnen', faces='flr', **W)
        tafel(g, w, w.L / 2, y + .85, 1.05, 1.15, 'SandAnnen', kreuzchen=False)
        g.sweep('SandAnnen', R, [(0, y + ho - .42), (.10, y + ho - .38), (.10, y + ho - .16), (.17, y + ho - .06), (.17, y + ho)], closed=True, smooth=False, **W)
    D_ = ring(.22)
    D_ = D_[::-1] if um else D_
    for w in seiten(D_):
        g.rect(w, 0, w.L, y + ho, y + ho + .07, 0, 'KupferGruen', ash=0, age=.4)
    g.poly('KupferGruen', [(x, y + ho, z) for x, z in D_], n=(0, -1, 0), ash=0, age=.7)
    E = [np.array(q) for q in D_]
    i = 0 if np.linalg.norm(E[1] - E[0]) > np.linalg.norm(E[2] - E[1]) else 1
    A, B, C, D = [E[(i + k) % 4] for k in range(4)]
    k = (A + D) / 2, (B + C) / 2
    f0, f1 = k[0] + (k[1] - k[0]) * .2, k[1] + (k[0] - k[1]) * .2
    yo, yu = y + ho + .42, y + ho + .07
    p = lambda q, h_: (q[0], h_, q[1])
    for P in ([p(A, yu), p(B, yu), p(f1, yo), p(f0, yo)], [p(C, yu), p(D, yu), p(f0, yo), p(f1, yo)], [p(B, yu), p(C, yu), p(f1, yo)], [p(D, yu), p(A, yu), p(f0, yo)]):
        N = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
        g.poly('KupferGruen', P if N[1] > 0 else P[::-1], n=tuple(N / np.linalg.norm(N) * np.sign(N[1])), ash=0, age=.4)
    if not (lmlib.GROB or fern):
        g.kol(R, y - .3, y + ho)


def strebepfeiler(g):
    """Vorlagen vor der Stützmauer, im Westen alle 3,8 m, an der langen Flucht alle 6,2 m (soweit die Luftbilder sie zeigen)"""
    for a, b, s0, teil, ende in ((STUETZE[0], STUETZE[1], 3.0, 3.8, 99), (STUETZE[1], STUETZE[2], 1.6, 3.8, 99), (STUETZE[3], STUETZE[4], 5.0, 6.2, 47)):
        a, b = np.array(a), np.array(b)
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        n = np.array([t[1], -t[0]])
        s = s0
        while s < min(L - 1, ende):
            q = a + t * s
            oben, unten = O.h(tuple(q - n)) - .55, O.h(tuple(q + n * 3.4)) - .4
            K = {(u, k): O.p(tuple(q + t * u * .45 + n * d)) for u in (-1, 1) for k, d in ((0, .9), (1, 1.75), (2, 2.7))}
            P = lambda u, k, y: (K[u, k][0], y, K[u, k][1])
            hoehe = oben - unten
            viereck(g, 'MauerStuetze', P(1, 2, unten), P(-1, 2, unten), P(-1, 1, oben), P(1, 1, oben), [(0, 0), (.9, 0), (.9, hoehe), (0, hoehe)], **F)
            for u in (1, -1):
                V = [P(u, 0, unten), P(u, 2, unten), P(u, 1, oben), P(u, 0, oben + .55)]
                viereck(g, 'MauerStuetze', *(V if u > 0 else V[::-1]), [(v[0] + v[2], v[1]) for v in (V if u > 0 else V[::-1])], **F)
            viereck(g, 'KappeAnnen', P(1, 1, oben), P(-1, 1, oben), P(-1, 0, oben + .55), P(1, 0, oben + .55), [(0, 0), (.9, 0), (.9, 1), (0, 1)], **W)
            s += teil


def denkmale(g):
    # Gräberfeld 2006: helle Stele, geneigte Schriftkante als Winkel
    x, z = O.p((-1351.6, 1613.6))
    y = O.h((-1351.6, 1613.6))
    a = math.radians(45)
    r = lambda b: [(x + b * math.sqrt(.5) * math.cos(a + i * math.pi / 2), z - b * math.sqrt(.5) * math.sin(a + i * math.pi / 2)) for i in range(4)]
    sock = r(.95)
    g.sweep('SteleHell', sock, [(0, y - .4), (0, y + .10), (-.14, y + .12)], closed=True, smooth=False, **W)
    P, Q = r(.64), r(.50)
    for i in range(4):
        j = (i + 1) % 4
        viereck(g, 'SteleHell', (P[i][0], y + .10, P[i][1]), (P[j][0], y + .10, P[j][1]), (Q[j][0], y + 2.80, Q[j][1]), (Q[i][0], y + 2.80, Q[i][1]), [(0, 0), (.6, 0), (.55, 2.7), (.05, 2.7)], **W)
        viereck(g, 'SteleHell', (Q[i][0], y + 2.80, Q[i][1]), (Q[j][0], y + 2.80, Q[j][1]), (x, y + 2.92, z), (x, y + 2.92, z), [(0, 0), (.5, 0), (.25, .3), (.25, .3)], **W)
    if not lmlib.GROB:
        g.kol(P, y, y + 2.8)
    K = [(-1358.6, 1602.8), (-1348.8, 1613.4), (-1357.2, 1621.2)]
    if sum((K[i + 1][0] - K[i][0]) * (K[i + 1][1] + K[i][1]) for i in range(2)) > 0:
        K = K[::-1]
    pts = [O.p(q) for q in K]
    w = Wand([pts[0], pts[1]])
    innen = np.array(O.p((-1354.5, 1612.5)))
    if w.n[0] @ (innen - np.array(pts[0])) > 0:
        pts, K = pts[::-1], K[::-1]
    h = [O.h(q) for q in K]
    y = sum(h) / 3
    g.sweep('SteleHell', pts, [(.05, y - .6), (.05, y + .12), (-.62, y + .50), (-.70, y + .50), (-.70, y - .6)], smooth=False, caps=True, ash=0, age=.4)
    # Obelisk 1849: dunkler Stein aus drei Trommeln, die Hecke darum setzt das Spiel
    x, z = O.p((-1245.79, 1516.95))
    y = O.h((-1245.79, 1516.95))
    g.sweep('QuaderAnnen', quadrat(x, z, .62, .62), [(.10, y - .4), (.10, y + .30), (0, y + .36), (0, y + 1.10), (.06, y + 1.16), (.06, y + 1.26), (-.12, y + 1.30)], closed=True, smooth=False, **W)
    q = [(.44, 1.28), (.40, 2.30), (.36, 3.30), (.325, 4.15), (0, 4.62)]
    for (b0, y0), (b1, y1) in zip(q[:-1], q[1:]):
        A, B = quadrat(x, z, b0, b0), quadrat(x, z, max(b1, .002), max(b1, .002))
        if b1 > 0 and not lmlib.GROB:
            A = quadrat(x, z, b0 - .012, b0 - .012)          # schmale Schattenfuge zwischen den Trommeln
        for i in range(4):
            j = (i + 1) % 4
            viereck(g, 'QuaderAnnen', (A[i][0], y + y0, A[i][1]), (A[j][0], y + y0, A[j][1]), (B[j][0], y + y1, B[j][1]), (B[i][0], y + y1, B[i][1]), [(0, y0), (.8, y0), (.75, y1), (.05, y1)], **W)
    # verhüllte Gestalt mit erhobenem Arm links des Hauptwegs
    q = (-1226.9, 1571.6)
    x, z = O.p(q)
    y = O.h(q)
    pfeiler(g, O, q, .52, .42, mat='SandAnnen', kappe='SandAnnen', dreh=40, spitz=.0, ueber=.03)
    if not lmlib.GROB:
        g.fig('lk_weisende', x, y + .50, z, math.radians(130), 1.42, 'KupferGruen')


def bau():
    g = Geo()
    for P in MAUERN:
        mauer(g, O, P, HM, .36, 'PutzMauer', 'KappeAnnen', schritt=4.0)
    for P in TRENN:
        mauer(g, O, P, 1.6, .34, 'PutzMauer', 'KappeHell', schritt=4.0)
    for a, b, s, in PFEILER:
        L, r_ = math.dist(a, b), math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        while s < L - .3:
            pfeiler(g, O, tuple(np.array(a) + np.subtract(b, a) * s / L), .44, HM + .10, .50, 'PutzMauer', 'KappeAnnen', dreh=r_, spitz=.05, fest=False)
            s += 5.0
    stuetzmauer(g)
    if not lmlib.FLACH:
        strebepfeiler(g)
    wandgraeber(g)
    felder(g)
    reihe(g)
    for e in KUPFER:
        kupfergrab(g, *e)
    denkmale(g)
    return g


def umriss():
    g = Geo()
    for P in MAUERN:
        mauer(g, O, P, HM + .1, .36, 'PutzMauer', None, schritt=24.0)
    for P in TRENN:
        mauer(g, O, P, 1.7, .34, 'PutzMauer', None, schritt=24.0)
    stuetzmauer(g, 12.0, None)
    for e in KUPFER:
        kupfergrab(g, *e, fern=True)
    denkmale(g)
    return g
