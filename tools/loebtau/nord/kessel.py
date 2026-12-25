"""Prägende Häuser der Kesselsdorfer Straße nach Fotos (Wikimedia Commons, nur angesehen). Aufruf über haeuser.py.

Höhen und Achsen: Kamera des jeweiligen Fotos aus den waagerechten Gesimsen zurückgerechnet, Traufe und First am DOM1 geprüft. Keine Ladennamen.
"""
import math

import numpy as np

from fotos22 import bogenfeld, versetzt
from haus import UP, Rahmen, auf, bogen, d, e, flaeche, kiste, leibung, rahmen, st, verteile, wand
from nachbarn import fallrohre


def innen(f, x, tief):
    """Punkt tief Meter hinter der Front f bei x Metern"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    return tuple(np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * tief)


def schornstein(h, s, f, x, tief, y0, y1, b=0.9, t=0.5, stoff="KlinkerZiegel"):
    kiste(h.netze[s], stoff, rahmen(h, f), x - b / 2, x + b / 2, y0, y1, tief - t / 2, tief + t / 2)
    c = rahmen(h, f)
    flaeche(h.netze[s], "Eisengrau", [c.p(a, y1 + 0.03, w) for a, w in ((x - b / 2, tief - t / 2), (x + b / 2, tief - t / 2), (x + b / 2, tief + t / 2), (x - b / 2, tief + t / 2))], st(0.4), UP)      # über der Oberseite des Schafts, sonst flimmert sie
    flaeche(h.netze[s], stoff, [c.p(a, y, tief + t / 2) for a, y in ((x - b / 2, y0), (x + b / 2, y0), (x + b / 2, y1), (x - b / 2, y1))], st(0.4), -c.a)


def dachflaechen(h, f, vielecke):
    """Dach des Hauptteils neu setzen, wo das LoD2 es falsch führt: Vielecke aus (x längs der Front, Tiefe, Höhe über dem Hausfuß)"""
    D = []
    for V in vielecke:
        P = [(*innen(f, x, t), y) for x, t, y in V]
        for i in range(1, len(P) - 1):
            D += [w for x, z, y in (P[0], P[i], P[i + 1]) for w in (x, y, z)]
    h.haupt["roof"], h.haupt["gables"] = D, []


def bogenkranz(h, s, ort, y, halb, hoch, drehung, stoff, seiten=8):
    """Offene Laterne mit einem Rundbogen je Seite, halb: Abstand der Seiten von der Mitte"""
    n, c = h.netze[s], h.lokal(ort)
    w = [math.radians(drehung) + math.pi / seiten + i * 2 * math.pi / seiten for i in range(seiten)]
    r, L, t = halb / math.cos(math.pi / seiten), 2 * halb * math.tan(math.pi / seiten), 0.13
    E = [np.array([c[0] + r * math.cos(a), c[1] - r * math.sin(a)]) for a in w]
    for p, q in zip(E, E[1:] + E[:1]):
        R = Rahmen(p, q - p)
        o = bogen(L / 2, L * 0.66, y + hoch * 0.90 - L * 0.33, y + 0.12, None, (8, 4, 2)[s])
        wand(n, stoff, R, [(0, y), (L, y)], [(0, y + hoch), (L, y + hoch)], [o], st(0.45, 0.0))
        wand(n, stoff, Rahmen(R.p(L, 0, 0), -R.u), [(0, y), (L, y)], [(0, y + hoch), (L, y + hoch)], [o], st(0.35, 0.0, 0.7), -t)
        if s < 2:
            leibung(n, stoff, R, o, t, st(0.4, 0.0, 0.85))
            P = R.p(0, 0, 0)
            n.rohr(stoff, [P + UP * (y + 0.05), P + UP * (y + hoch - 0.05)], 0.09, 6 if s == 0 else 4, enden=False)


def zwiebelturm(h, s, ort, y, f, stoff="Blechgrau"):
    """Achteckiger Dachturm mit offener Laterne, Zwiebelhaube und Knauf aus hellem Blech. y: Fuß des Turmhalses"""
    w = math.degrees(math.atan2(-(f[1][1] - f[0][1]), f[1][0] - f[0][0]))
    k = dict(seiten=8, drehung=w, stoff=stoff, grat=False)
    h.helm(s, ort, y, [(1.90, 0.0), (1.80, 0.7), (1.66, 1.5), (1.60, 2.55), (1.78, 2.62), (1.78, 2.78), (1.62, 2.86)], **k)
    bogenkranz(h, s, ort, y + 2.86, 1.50, 1.75, w, stoff)
    h.helm(s, ort, y + 4.55, [(1.55, 0.0), (1.90, 0.10), (1.90, 0.28), (1.68, 0.36), (1.80, 0.72), (1.74, 1.10), (1.50, 1.50), (1.02, 1.86), (0.62, 2.06), (0.40, 2.36), (0.25, 2.95), (0.13, 3.80), (0.05, 4.55)], spitze=1.0, **k)
    if s < 2:
        n, c = h.netze[s], h.lokal(ort)
        P = np.array([c[0], y + 9.12, c[1]])
        n.quader(stoff, P, (0.30, 0.30, 0.30), np.array([1.0, 0.0, 1.0]) / math.sqrt(2))


def lisenenfeld(h, s, f, xs, y0, y1, stoff, vor_=0.05):
    """Senkrechte Klinkerstreifen zwischen den Fensterachsen; die Fenster liegen in den Feldern dazwischen"""
    if s < 2:
        h.pilaster(s, *f, [(a, b, y0, y1) for a, b in xs], stoff, vor_)


def eckrisalit(h, s, f, m, T, K):
    """Risalit mit gemauertem Blendbogen und geschweiftem Giebel (Nr. 23): Schultern, zwei Pilaster, Rundfenster, runder Kopf"""
    k = [(-2.40, 0.0), (-2.40, 0.55), (-2.05, 0.72), (-1.72, 1.10), (-1.42, 1.70), (-1.25, 2.02), (-1.25, 3.05), (-0.98, 3.22), (-0.70, 3.65), (-0.58, 4.15), (-0.52, 4.55), (-0.28, 4.80)]
    h.giebel(s, *f, [(m + a, b) for a, b in k] + [(m, 4.90)] + [(m - a, b) for a, b in k[::-1]], K, [(m, 0.72, T + 1.08, T + 1.80, "auge")], first=(m, 4.0), tiefe=2.2, kante=0.15, rahmen="Fensterrot", unter=0.0,
             kappe=((m - 2.25, 0.62, "kugel"), (m + 2.25, 0.62, "kugel")))
    if s < 2:
        h.pilaster(s, *f, [(m - 1.28, m - 1.06, T + 0.62, T + 3.10), (m + 1.06, m + 1.28, T + 0.62, T + 3.10), (m - 1.36, m + 1.36, T + 2.98, T + 3.14), (m - 2.48, m - 1.0, T + 0.46, T + 0.60), (m + 1.0, m + 2.48, T + 0.46, T + 0.60)], vor_=0.09)
    bogenfeld(h, s, f, m, 2.15, T - 1.12, 0.62, K, K, 0.26)


def kesselsdorfer23(h):
    """Kesselsdorfer Straße 23 mit dem Eckturm und dem zweigeschossigen Anbau nach Westen. Fotos Kesselsdorfer Straße 23 DD.jpg und Kesselsdorfer21-23 dresden.jpg (Commons, um 2010): Nordseite vollständig.
    Turm, Dach, First, Anbau nach DOM1 und Orthophotos 2021 und 2025. ANNAHME: Westseite (nach der Nordseite und dem gleichartigen Eckhaus Bünaustraße 2), Teilung der Schaufenster im Anbau, Hofseite"""
    T, K, P = 13.95, "KlinkerHonig", "Putzocker"
    N, V, A2 = [(-2271.21, 749.51), (-2286.34, 751.71)], [(-2286.34, 751.71), (-2284.26, 764.47)], [(-2286.34, 751.71), (-2293.27, 752.72)]
    LN, LW, LA = (math.dist(*f) for f in (N, V, A2))
    A = dict(sockel=0.35, sockelstoff=P, stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.98, oben=T, baender=[(3.98, 0.30, 0.16), (6.72, 0.25, 0.14), (10.02, 0.25, 0.07), (T - 0.62, 0.62, 0.04)], reihen=[
        dict(y=0.35, stoff=P, br=0.8, fh=1.9, gewaende=None), dict(y=4.28, stoff=P, br=0.16, fh=1.72, gewaende=None), dict(y=6.97, stoff=K, br=0.86, fh=1.65, form="segment", gewaende=None), dict(y=10.27, stoff=K, br=0.75, fh=1.64, form="segment", gewaende=None)])
    ohne, m = {0: dict(art="-")}, 12.80
    xs = (1.22, 3.30, 5.35, 7.40, 9.43)
    lad = lambda x, b, bis=3.15: e(x, je={0: dict(art="laden", b=b, ab=0.32, bis=bis), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})                       # noqa: E731
    eck_ = lambda x: d(x, b=0.95, je={0: dict(art="-"), 1: dict(b=1.98, doppel=False, teilung="laden"), 2: dict(art="balkon", bb=3.1, bt=0.95, gitter="Gittergrau"), 3: dict(gewaende="Sandstein"), })          # noqa: E731
    h.front(*N, {**A, "achsen": [e(x, je=ohne) for x in xs] + [eck_(m), lad(2.35, 3.3), lad(5.05, 1.6), lad(7.85, 2.5), lad(10.55, 2.5), lad(13.2, 2.45)], "frei": [(10.35, LN)]})
    h.front(*A2, {**A, "oben": 7.15, "rahmen": "Fensterweiss", "baender": [(3.98, 0.24, 0.12), (6.90, 0.25, 0.10)], "reihen": A["reihen"][:2], "achsen": [e(x, je=ohne) for x in (1.31, 3.04, 4.80, 6.35)]
                  + [e(x, je={0: dict(art="laden", b=b, ab=0.32, bis=3.10), 1: dict(art="-")}) for x, b in ((1.95, 3.1), (5.2, 2.8))]})
    # Das LoD2 führt nach Westen einen Giebel. Foto, DOM1 und Orthophotos zeigen dort einen Walm.
    E1, E2, W1, W2, F1, F2 = (0.0, 0.0, T), (0.0, 12.72, 13.5), (LN, 0.0, T), (LN - 0.21, 12.93, 13.5), (0.0, 5.7, 21.2), (8.9, 5.9, 21.2)
    dachflaechen(h, N, [[E1, W1, F2, F1], [W1, W2, F2], [W2, E2, F1, F2]])
    w, leer = LN - m, {0: dict(art="-"), 1: dict(art="-")}
    h.front(*V, {**A, "achsen": [d(w, b=0.95, je=leer)] + [e(x, je=leer) for x in verteile(5.3, LW - 0.3, 3)], "frei": [(0.0, 4.96)]})

    def oben(h, s):
        h.traufgesims(s, [N[0], auf(N, 10.35)], T)
        h.traufgesims(s, [auf(V, 4.96), V[1]], T)
        lisenenfeld(h, s, N, [(0.0, 0.52)] + [(a + 0.68, b - 0.68) for a, b in zip(xs, xs[1:])] + [(10.05, 10.75), (LN - 0.40, LN)], 6.97, T - 0.62, K)
        eckrisalit(h, s, N, m, T, K)
        eckrisalit(h, s, V, w, T, K)
        zwiebelturm(h, s, innen(N, 12.25, 2.0), 15.0, N)
        for x in xs:                              # Schlusssteine und Sohlbänke
            if s < 2:
                h.pilaster(s, *N, [(x - 0.12, x + 0.12, y, y + 0.36) for y in (9.40, 12.62)] + [(x - 0.60, x + 0.60, y - 0.12, y) for y in (7.83, 11.02)], vor_=0.08)
        fallrohre(h, s, N, (0.12, 6.38), T)
        schornstein(h, s, N, 7.0, 5.4, 19.5, 22.2)
        R = rahmen(h, A2)
        kiste(h.netze[s], "Blechgrau", R, 0.0, LA, 7.08, 7.24, -0.18, 0.0)
        west = [A2[1], (-2291.17, 765.58)]        # die Aussparung unter dem Eckturm nimmt auch das Flachdach davor weg
        flaeche(h.netze[s], "Dachbahn", [np.array([*h.lokal(q)[:1], 7.41, h.lokal(q)[1]]) for q in (V[0], auf(V, 5.4), auf(west, 5.4), west[0])], st(0.35), UP)
        flaeche(h.netze[s], "Blechgrau", [R.p(0.0, 7.24, -0.18), R.p(LA, 7.24, -0.18), R.p(LA, 7.24, 0.4), R.p(0.0, 7.24, 0.4)], st(0.4), UP)
    return dict(traufe=T, dach="Biberschwanz", flachstoff="Dachbahn", mansarde=False, neben=[dict(bei=(-2292.2, 759.15), achsen=0)], dachloch=[(N, 10.38, LN + 1.0, 1.0), (V, -1.0, 4.96, 1.0)], rueckwand="PutzHell", rueckreihen=(0.6, 4.2, 7.2, 10.2), zutaten=[oben])


def kesselsdorfer21(h):
    """Kesselsdorfer Straße 21. Foto Kesselsdorfer Straße 21 DD.jpg (Commons, um 2010): ganze Straßenfront. Das Haus heute noch in denselben Umrissen (Orthophotos 2021 und 2025). ANNAHME: Hofseite; der Ruß auf dem Klinker bleibt weg"""
    T, K = 15.40, "KlinkerHonig"
    N = [(-2258.64, 747.68), (-2271.21, 749.51)]
    L, Z = math.dist(*N), 16.90
    A = dict(sockel=0.35, sockelstoff="PutzHell", stein="Sandstein", rahmen="Fensterrot", tuer="Holzdunkel", b=0.94, oben=T, baender=[(4.72, 0.28, 0.14), (7.36, 0.26, 0.16), (10.60, 0.22, 0.06)], reihen=[
        dict(y=0.35, stoff="PutzHell", br=0.8, fh=1.9, gewaende=None), dict(y=5.0, stoff=K, br=0.12, fh=1.60, form="segment", gewaende=None), dict(y=7.62, stoff=K, br=0.75, fh=1.65, form="segment", gewaende=None),
        dict(y=10.80, stoff=K, br=0.66, fh=1.61, form="segment", gewaende=None)])
    m1, m2, xs, ohne = L - 11.10, 11.10, (4.52, 6.48, 8.46), {0: dict(art="-")}
    ris = lambda x: d(x, b=0.92, je={0: dict(art="-"), 1: dict(doppel=False, b=1.26, form="rund", fh=1.75), 2: dict(art="balkon", bb=3.35, bt=0.95, brust="baluster"), 3: dict(gewaende="Sandstein")})             # noqa: E731
    lad = lambda x, b, bis, ab=0.32: e(x, je={0: dict(art="laden", b=b, ab=ab, bis=bis), 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})                      # noqa: E731
    nur = {1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")}
    h.front(*N, {**A, "achsen": [ris(m1), ris(m2)] + [e(x, je=ohne) for x in xs] + [lad(2.05, 2.3, 3.3), lad(4.15, 1.45, 3.3), lad(8.55, 0.9, 3.55, 0.25), lad(10.55, 2.6, 3.55, 0.6), e(6.27, je={0: dict(art="tuer", b=1.35, ab=0.12, bis=3.30, form="rund"), **nur})],
                 "frei": [(4.04, 8.96)]})

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, N)
        a, b = 4.04, 8.96
        for f in ([N[0], auf(N, a)], [auf(N, b), N[1]]):
            h.traufgesims(s, f, T)
        lisenenfeld(h, s, N, [(0.0, 0.30), (3.42, 3.80), (5.18, 5.82), (7.14, 7.80), (9.12, 9.42), (L - 0.30, L)], 7.62, T - 0.35, K)
        # Zwerchhaus in der Mitte: Mauer mit Doppelbogenfenster, flacher geneigtes Dach bis ins Hauptdach, verschieferte Wangen
        h.giebel(s, *N, [(a, 0.0), (a, Z - T), (b, Z - T), (b, 0.0)], K, [(6.55 + vz * 0.42, 0.62, 14.58, 16.28, "rund") for vz in (-1, 1)], kante=0.07, rahmen="Fensterrot", unter=0.0)
        t1 = 2.1
        for x, vz in ((a, -1), (b, 1)):
            flaeche(n, "Schieferschuppen" if s < 2 else "Schiefer", [R.p(x, T - 0.1, 0.3), R.p(x, T + 1.33 * t1, t1), R.p(x, Z, 0.3)], st(0.42), R.u * vz)
        flaeche(n, "Biberschwanz", [R.p(a - 0.15, Z - 0.02, -0.28), R.p(b + 0.15, Z - 0.02, -0.28), R.p(b + 0.15, T + 1.33 * t1 + 0.12, t1 + 0.1), R.p(a - 0.15, T + 1.33 * t1 + 0.12, t1 + 0.1)], st(0.45), UP - R.a * 0.3)
        kiste(n, "Rinne", R, a - 0.15, b + 0.15, Z - 0.10, Z + 0.02, -0.38, -0.24)
        for x in (m1, m2):
            bogenfeld(h, s, N, x, 2.15, T - 2.36, 0.62, K, K, 0.26)
            h.gaube(s, *N, x, T + 0.12, 1.45, 0.98, t=0.12, stein="Fensterweiss", stoff="Blechgrau", giebel=False, rahmen="Fensterrot", tief=1.6)
        for x in xs if s < 2 else ():
            h.pilaster(s, *N, [(x - 0.12, x + 0.12, y, y + 0.34) for y in (6.66, 9.98, 13.02)] + [(x - 0.58, x + 0.58, y - 0.12, y) for y in (8.37, 11.46)], vor_=0.08)
        fallrohre(h, s, N, (0.10, L - 0.10), T)
        schornstein(h, s, N, 10.4, 5.6, 20.5, 23.6)
    return dict(traufe=T, dach="Biberschwanz", mansarde=False, dachloch=[(N, 4.04, 8.96, 1.4)], rueckwand="PutzHell", rueckreihen=(0.6, 4.9, 7.6, 10.8), zutaten=[oben])


def faecher(h, ring, y, spitze):
    """Zeltdach über dem ganzen Grundriss: ring [(x, z)] in Spielkoordinaten auf der Höhe y, Spitze (x, z, Höhe)"""
    D = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        D += [a[0], y, a[1], b[0], y, b[1], spitze[0], spitze[2], spitze[1]]
    h.haupt["roof"], h.haupt["gables"] = D, []


def mittelaufbau(h, s, F, T, Z, K, anstieg=0.30, tief=1.45, vor_=0.34):
    """Aufgesetztes Geschoss über dem Mittelteil einer Front: Wangen, Dachplatte bis ins Hauptdach, Gesimse unten und oben. Die Mauer selbst ist die Front mit oben=Z"""
    n, R, L = h.netze[s], rahmen(h, F), math.dist(*F)
    for x, vz in ((0.0, -1), (L, 1)):
        flaeche(n, K, [R.p(x, T - 0.4, 0.0), R.p(x, Z, 0.0), R.p(x, Z + anstieg * tief, tief), R.p(x, T - 0.4, tief)], st(0.42), R.u * vz)
    flaeche(n, "Schiefer", [R.p(-0.12, Z + 0.10, -vor_), R.p(L + 0.12, Z + 0.10, -vor_), R.p(L + 0.12, Z + anstieg * tief + 0.05, tief + 0.1), R.p(-0.12, Z + anstieg * tief + 0.05, tief + 0.1)], st(0.42), UP)
    h.traufgesims(s, F, T, rinne=False, vor_=0.36)
    h.traufgesims(s, F, Z, vor_=vor_)


def quader(L, y0, y1, b=0.72, links=True, rechts=True):
    """Ecklisenen aus Sandstein an den Enden einer Front"""
    return [(0.0, b, y0, y1)] * links + [(L - b, L, y0, y1)] * rechts


def laden(x, b, bis, ab=0.30, art="laden", **k):
    """Öffnung nur im Erdgeschoss"""
    return e(x, je={0: {"art": art, "b": b, "ab": ab, "bis": bis, "form": "gerade", **k}, 1: dict(art="-"), 2: dict(art="-"), 3: dict(art="-")})


OHNE_EG = {0: dict(art="-")}


def kesselsdorfer40(h):
    """Kesselsdorfer Straße 40 (1895), freistehendes Würfelhaus. Fotos Kesselsdorfer Straße 40 DD.jpg und 40 Dresden.jpg (Commons, 2010 und 2015): Straßenfront, West- und Ostseite; ohne Aufschriften, Markisen und Laternen.
    Mansarde, aufgesetztes Mittelgeschoss und Dach nach DOM1 und Orthophotos 2021 und 2025. ANNAHME: Nordseite"""
    h.decke = 0.75
    T, Z, K = 11.9, 14.35, "KlinkerApricot"
    O = [(-2421.09, 741.76), (-2403.71, 739.25)]
    S1, S2, S3 = versetzt(O, 0.0, 3.24), [(-2417.85, 741.53), (-2406.87, 739.92)], versetzt(O, math.dist(*O) - 3.22, math.dist(*O))
    E, N1, N2, V = [(-2403.71, 739.25), (-2406.37, 722.50)], [(-2406.37, 722.50), (-2416.20, 724.02)], [(-2416.29, 723.40), (-2423.55, 724.47)], [(-2423.55, 724.47), (-2421.09, 741.76)]
    L1, L2, L3, LE, LV = (math.dist(*f) for f in (S1, S2, S3, E, V))
    band = [(4.20, 0.35, 0.18), (5.27, 0.17, 0.04), (7.42, 0.14, 0.02), (8.72, 0.16, 0.04), (11.10, T - 11.10, 0.04)]
    A = dict(sockel=0.45, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.90, oben=T, baender=band, reihen=[
        dict(y=0.45, stoff="Quaderstein", br=0.85, fh=2.0, gewaende=None), dict(y=4.55, stoff=K, br=0.92, fh=1.83, gw=0.19), dict(y=8.10, stoff=K, br=0.94, fh=1.61, gw=0.19)])
    g, dr = {1: dict(dach="gerade")}, {1: dict(dach="dreieck")}
    mitte, xs = L2 / 2, (1.10, 3.00, 8.10, 10.00)
    h.front(*S1, {**A, "achsen": [e(1.97, je={**OHNE_EG, **g}), laden(1.97, 2.0, 3.55)], "lisenen": quader(L1, 4.55, T, rechts=False)})
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.36, fh=1.28, b=0.72, gw=0.17)]}
    h.front(*S2, {**B, "baender": band + [(13.72, 0.12, 0.03)], "achsen": [e(x, je={**OHNE_EG, **dr, 3: dict(b=0.72)}) for x in xs] + [e(mitte, je={**OHNE_EG, 1: dict(dach="segment"), 2: dict(dach="dreieck"), 3: dict(doppel=True, b=0.62)})]
                  + [laden(1.12, 0.9, 3.55), laden(3.52, 1.72, 3.55), laden(mitte + 0.05, 1.40, 3.40, 0.12, "tuer"), laden(8.10, 1.65, 3.55), laden(10.12, 0.9, 3.55)],
                  "lisenen": [(a, a + 0.32, T + 0.25, Z - 0.65) for a in (0.12, 1.92, 4.02, L2 - 4.34, L2 - 2.24, L2 - 0.44)]})
    h.front(*S3, {**A, "achsen": [e(1.25, je={**OHNE_EG, **g}), laden(1.60, 1.65, 3.55)], "lisenen": quader(L3, 4.55, T, links=False)})
    ost, west = (6.35, 8.70, 11.05), tuple(LV - x for x in (6.4, 8.1, 10.8, 12.9))
    h.front(*E, {**A, "achsen": [e(x, je=g) for x in ost], "lisenen": quader(LE, 4.55, T, rechts=False) + [(5.28, 5.78, 4.55, T)]})
    for f, k in ((N1, 3), (N2, 2)):
        h.front(*f, {**A, "achsen": [e(x) for x in verteile(0.5, math.dist(*f) - 0.5, k)]})
    h.front(*V, {**A, "achsen": [e(x, je=g) for x in sorted(west)], "lisenen": quader(LV, 4.55, T, links=False)})

    def oben(h, s):
        h.traufgesims(s, [S3[0], S3[1], N1[0], N1[1]], T)
        h.traufgesims(s, [N2[0], V[0], V[1], S1[1]], T)
        mittelaufbau(h, s, S2, T, Z, K, 0.40)
        kopf = [(-1.02, 0.0), (-1.02, 1.22), (-0.95, 1.40), (-0.70, 1.66), (-0.36, 1.82), (0.0, 1.88)]
        h.giebel(s, *S2, [(mitte + a, b) for a, b in kopf] + [(mitte - a, b) for a, b in kopf[-2::-1]], "Sandstein", [(mitte, 0.46, Z + 0.42, Z + 0.88, "auge")], y=Z, first=(mitte, 1.5), tiefe=2.6, kante=0.10, rahmen="Fensterdunkel", unter=0.0)
        if s < 2:
            h.pilaster(s, *S2, [(mitte - 1.18, mitte + 1.18, Z + 1.16, Z + 1.30), (mitte - 0.98, mitte - 0.72, Z + 0.1, Z + 1.16), (mitte + 0.72, mitte + 0.98, Z + 0.1, Z + 1.16)], vor_=0.12)
            for f, L in ((E, LE), (V, LV)):       # Werksteinbänder im Erdgeschoss, Spiegelquader in den fensterlosen Feldern
                h.pilaster(s, *f, [(a, b, y, y + 0.16) for y in (1.55, 2.45, 3.35) for a, b in (((0.0, 5.75), (12.0, L)) if f is E else ((0.0, 3.9), (LV - 5.75, L)))], "Quaderstein", 0.07)
        for f, x in ((S1, 1.97), (S3, 1.25), *((E, x) for x in ost), *((V, x) for x in west), (N1, 2.2), (N1, 7.4), (N2, 3.6)):
            h.gaube(s, *f, x, T + 0.22, 0.74, 1.22, t=0.05, giebel=False, rahmen="Fensterrot", tief=1.5)
        for f, x in ((S1, L1 - 0.05), (S3, 0.05), (E, LE - 1.4), (V, 5.3)):
            fallrohre(h, s, f, (x,), T)
        schornstein(h, s, E, 9.6, 6.6, 15.0, 18.4, 0.8, 0.6)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, dachloch=[(S2, 0.0, L2, 1.45)], rueckreihen=(0.45, 4.55, 8.1), zutaten=[oben])


def kesselsdorfer42(h):
    """Kesselsdorfer Straße 42 (1900), freistehendes Würfelhaus. Foto Kesselsdorfer Straße 42 DD.jpg (Commons, um 2010): Straßenfront und Westseite, ohne Aufschriften und Markisen; Reliefs nur als glatte Felder.
    Dach nach DOM1 und Orthophotos 2021 und 2025. ANNAHME: Ostseite (gespiegelt nach der Westseite), Nordseite"""
    h.decke = 0.75
    T, Z, K = 12.0, 14.10, "KlinkerOrange"
    O = [(-2445.75, 745.59), (-2429.75, 743.23)]
    L = math.dist(*O)
    a, b = 2.92, L - 2.92
    S1, S2, S3 = versetzt(O, 0.0, a), versetzt(O, a, b, 0.14), versetzt(O, b, L)
    W = [(-2448.10, 729.60), (-2445.75, 745.59)]
    V1, V2, V3 = versetzt(W, 0.0, 4.52), [(-2448.09, 734.17), (-2447.11, 740.82)], versetzt(W, 11.25, math.dist(*W))
    E, EV, N = [(-2429.75, 743.23), (-2432.09, 727.26)], [(-2429.66, 738.28), (-2430.62, 731.69)], [(-2432.09, 727.26), (-2448.10, 729.60)]
    band = [(4.15, 0.28, 0.20), (8.62, 0.15, 0.04), (11.50, 0.10, 0.04)]
    A = dict(sockel=0.60, sockelstoff="Quaderstein", stein="Sandstein", rahmen="Fensterrot", tuer="Holzrot", b=0.88, oben=T, baender=band, reihen=[
        dict(y=0.60, stoff="Quaderstein", br=0.75, fh=1.9, gewaende=None), dict(y=4.43, stoff=K, br=0.92, fh=1.88, gw=0.20), dict(y=8.0, stoff=K, br=0.77, fh=1.73, gw=0.20)])
    ger, eck_ = {1: dict(dach="gerade"), 2: dict(dach="gerade")}, {1: dict(dach="dreieck"), 2: dict(dach="segment")}
    m = (b - a) / 2
    xs = (m - 4.10, m - 2.05, m, m + 2.05, m + 4.10)
    h.front(*S1, {**A, "achsen": [e(1.74, je={**OHNE_EG, **eck_}), laden(1.80, 1.80, 3.40, 0.88)]})
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.18, fh=1.32, form="rund", gw=0.18)]}
    h.front(*S2, {**B, "baender": band[:2], "achsen": [e(x, je={**OHNE_EG, **ger, **({1: dict(dach="dreieck"), 2: dict(dach="dreieck")} if x == m else {}), 3: dict(b=0.66)}) for x in xs]
                  + [laden(1.18, 1.28, 3.40, 0.88), laden(3.21, 1.20, 3.40, 0.15), laden(5.28, 1.55, 3.40, 0.88), laden(7.42, 1.20, 3.40, 0.15), laden(9.48, 1.20, 3.40, 0.15)],
                  "lisenen": [(x - 0.13, x + 0.13, T - 0.30, Z - 0.62) for x in (m - 5.0, m - 3.07, m - 1.02, m + 1.02, m + 3.07, m + 5.0)]})
    h.front(*S3, {**A, "achsen": [e(2.92 - 1.74, je={**OHNE_EG, **eck_}), laden(1.12, 1.80, 3.40, 0.88)]})
    LE = math.dist(*E)
    h.front(*E, {**A, "achsen": [e(2.4, je=eck_), e(LE - 2.3, je=eck_)]})
    h.front(*N, {**A, "achsen": [e(x) for x in verteile(0.4, math.dist(*N) - 0.4, 6)]})
    dreier = [e(1.35, je=ger), e(3.36, je=eck_), e(5.37, je=ger)]
    h.front(*V1, {**A, "achsen": [e(2.26, je=eck_)]})
    h.front(*V2, {**A, "achsen": dreier})
    h.front(*V3, {**A, "achsen": [e(2.40, je=eck_)]})
    h.front(*EV, {**A, "achsen": dreier})

    def oben(h, s):
        h.traufgesims(s, [S3[0], S3[1], N[0], N[1], V1[1]], T)
        h.traufgesims(s, V2, T)
        h.traufgesims(s, EV, T)
        h.traufgesims(s, [V3[0], V3[1], S1[1]], T)
        mittelaufbau(h, s, S2, T, Z, K, 0.46)
        n, R = h.netze[s], rahmen(h, O)
        # Brüstung über dem Ladengesims mit Reliefplatten, vier Pfeiler mit spitzen Aufsätzen
        kiste(n, "Sandstein", R, 0.0, L, 4.43, 5.24, -0.30, 0.0)
        flaeche(n, "Sandstein", [R.p(0.0, 5.24, -0.30), R.p(L, 5.24, -0.30), R.p(L, 5.24, 0.0), R.p(0.0, 5.24, 0.0)], st(0.5), UP)
        if s < 2:
            h.pilaster(s, *O, [(0.75, 2.62, 4.52, 5.12), (L - 2.62, L - 0.75, 4.52, 5.12), (0.0, L, 5.14, 5.28)], vor_=0.36)
            for x in (0.45, 2.90, L - 2.90, L - 0.45):
                kiste(n, "Sandstein", R, x - 0.17, x + 0.17, 4.43, 5.52, -0.42, -0.06)
                sp = R.p(x, 6.20, -0.24)
                q = [R.p(x - 0.15, 5.52, -0.40), R.p(x + 0.15, 5.52, -0.40), R.p(x + 0.15, 5.52, -0.08), R.p(x - 0.15, 5.52, -0.08)]
                for c, d_ in zip(q, q[1:] + q[:1]):
                    flaeche(n, "Sandstein", [c, d_, sp], st(0.5), (c + d_) / 2 - (q[0] + q[2]) / 2 + UP * 0.05)
            h.pilaster(s, *S2, [(x - 0.17, x + 0.17, 0.60, 4.15) for x in (0.28, 2.22, 4.18, 6.45, 8.45)], vor_=0.10)              # Ladenpfeiler
            for f in (V2, EV):
                h.pilaster(s, *f, [(x - 0.55, x + 0.55, 4.55, 5.15) for x in (1.35, 3.36, 5.37)], vor_=0.04)
        kopf = [(-1.28, 0.0), (-1.28, 1.05), (-0.92, 1.08), (-0.62, 1.24), (-0.42, 1.55), (-0.32, 1.80), (0.0, 1.88)]
        h.giebel(s, *S2, [(m + x, y) for x, y in kopf] + [(m - x, y) for x, y in kopf[-2::-1]], "Sandstein", y=Z, first=(m, 1.0), tiefe=2.2, kante=0.10, unter=0.0, kappe=((m - 1.12, 1.05, "kugel"), (m + 1.12, 1.05, "kugel")))
        if s < 2:
            h.pilaster(s, *S2, [(m - 1.42, m + 1.42, Z + 0.98, Z + 1.10), (m - 0.85, m + 0.85, Z + 0.22, Z + 0.85)], vor_=0.12)
        for f, x in ((S1, 1.70), (S3, 1.22), (V3, 2.40), (V1, 2.26), (E, 2.4), (E, LE - 2.3), (N, 3.0), (N, 8.0), (N, 13.0)):
            h.gaube(s, *f, x, T + 0.12, 0.74, 1.20, t=0.05, giebel=f not in (N,), rahmen="Fensterrot", tief=1.5)
        for f in (V2, EV):                        # breite Schleppgaube über dem Seitenrisalit
            h.gaube(s, *f, 3.36, T + 0.12, 3.6, 1.15, t=0.05, giebel=False, stein="Schiefer", rahmen="Fensterdunkel", doppel=True, tief=1.6)
        fallrohre(h, s, V3, (0.10,), T)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, dachloch=[(S2, 0.0, b - a, 1.45)], rueckreihen=(0.6, 4.43, 8.0), zutaten=[oben])


def kesselsdorfer46(h):
    """Kesselsdorfer Straße 46, freistehendes Würfelhaus. Foto Kesselsdorfer Straße 46 DD.jpg (Commons, um 2010): ganze Straßenfront, ohne Aufschriften; das große verputzte Dachhaus ist eine neuere Zutat.
    Dach, Dachhaus und Seitenrisalite nach DOM1 und Orthophotos 2021 und 2025. ANNAHME: Fenster der West-, Ost- und Nordseite"""
    h.decke = 1.30
    T, Z, K = 12.6, 14.85, "KlinkerApricot"
    O, P, W = [(-2496.14, 753.05), (-2479.32, 750.17)], [(-2479.32, 750.17), (-2482.13, 733.66)], [(-2498.91, 736.49), (-2496.14, 753.05)]
    LO, LP, LW = (math.dist(*f) for f in (O, P, W))
    S1, S2, S3 = versetzt(O, 0.0, 2.82), [(-2493.29, 752.98), (-2482.15, 751.07)], versetzt(O, LO - 2.94, LO)
    E1, E2, E3 = versetzt(P, 0.0, 5.53), [(-2479.54, 744.60), (-2480.70, 737.79)], versetzt(P, LP - 4.31, LP)
    N, NV = [(-2482.13, 733.66), (-2498.91, 736.49)], [(-2487.38, 733.29), (-2493.27, 734.29)]
    V1, V2, V3 = versetzt(W, 0.0, 4.44), [(-2498.80, 740.98), (-2497.68, 747.63)], versetzt(W, LW - 5.60, LW)
    ringe = [S1, S2, S3, E1, E2, E3, N, V1, V2, V3]
    faecher(h, [p for f in ringe for p in f], 14.95, (-2489.1, 743.2, 17.9))
    band = [(4.72, 0.24, 0.16), (5.74, 0.14, 0.04), (7.98, 0.13, 0.02), (9.25, 0.14, 0.04), (11.72, 0.12, 0.02)]
    A = dict(sockel=1.05, sockelstoff="Quaderstein", stein="Werkstein", rahmen="Fenstergruen", tuer="Tuergruen", b=0.93, oben=T, baender=band, reihen=[
        dict(y=1.05, stoff=K, br=0.6, fh=2.0, gewaende=None), dict(y=4.96, stoff=K, br=0.96, fh=1.90, gw=0.18), dict(y=8.45, stoff=K, br=0.95, fh=1.70, gw=0.18)])
    dr, sg = {1: dict(dach="dreieck")}, {1: dict(dach="segment")}
    L2 = math.dist(*S2)
    m = L2 / 2
    xs = (m - 4.17, m - 2.08, m, m + 2.08, m + 4.17)
    h.front(*S1, {**A, "achsen": [e(1.43, je={**OHNE_EG, **dr}), laden(1.45, 1.12, 4.15, 0.15)]})
    B = {**A, "oben": Z, "reihen": [*A["reihen"], dict(y=T + 0.05, stoff=K, br=0.28, fh=1.10, gw=0.15)]}
    h.front(*S2, {**B, "baender": band + [(14.22, 0.10, 0.02)], "achsen": [e(x, je={**OHNE_EG, **(dr if x == m else sg), 3: dict(art="-")}) for x in xs] + [laden(x, 1.14, 4.15, 0.18) for x in xs]
                  + [e(x, je={**OHNE_EG, 1: dict(art="-"), 2: dict(art="-"), 3: dict(b=0.72)}) for x in (m - 3.55, m - 2.32, m, m + 2.32, m + 3.55)],
                  "lisenen": [(m - 1.42, m - 0.92, T + 0.05, Z - 0.45), (m + 0.92, m + 1.42, T + 0.05, Z - 0.45), (0.0, 0.40, T + 0.05, Z - 0.35), (L2 - 0.40, L2, T + 0.05, Z - 0.35)]})
    h.front(*S3, {**A, "achsen": [e(1.47, je={**OHNE_EG, **dr}), laden(1.50, 1.08, 4.15, 0.15)]})
    eins_, drei = (lambda f: [e(math.dist(*f) / 2)]), (lambda f: [e(x) for x in verteile(0.35, math.dist(*f) - 0.35, 3)])                                          # noqa: E731
    for f in (E1, E2, E3):
        h.front(*f, {**A, "achsen": drei(f) if f is E2 else eins_(f)})
    LN = math.dist(*N)
    h.front(*N, {**A, "achsen": [e(x) for x in (1.4, 3.7, LN - 3.7, LN - 1.4)]})
    for f in (V1, V2, V3):
        h.front(*f, {**A, "achsen": drei(f) if f is V2 else eins_(f)})

    def oben(h, s):
        R, LT = rahmen(h, NV), math.dist(*NV)     # flach geneigtes Dach des Treppenhauses
        flaeche(h.netze[s], "Dachbahn", [R.p(-0.12, 14.98, -0.15), R.p(LT + 0.12, 14.98, -0.15), R.p(LT + 0.12, 15.25, 2.0), R.p(-0.12, 15.25, 2.0)], st(0.35), UP)
        for z in ([S3[0], S3[1], E1[1]], E2, [E3[0], N[0], N[1], V1[1]], V2, [V3[0], V3[1], S1[1]]):
            h.traufgesims(s, z, T, stein="Werkstein")
        mittelaufbau(h, s, S2, T, Z, K, 0.40)
        n, R = h.netze[s], rahmen(h, S2)
        for f, x in [(S1, 1.43), (S3, 1.47)] + [(S2, x) for x in xs]:
            if s < 2:                             # Brüstungsfelder unter dem 1. Obergeschoss, Schlusssteinplatten über dem 2.
                h.pilaster(s, *f, [(x - 0.68, x + 0.68, 5.02, 5.74)], "Werkstein", 0.05)
                h.feld(s, *f, ([(x - 0.24, 11.33), (x + 0.24, 11.33)], [(x - 0.42, 11.95), (x + 0.42, 11.95)]), "Werkstein", 0.07)
        if s < 2:                                 # rotes Ziegelband im Erdgeschoss
            for f, frei_ in ((S1, [1.45]), (S2, list(xs)), (S3, [1.50])):
                L, g = math.dist(*f), [0.0] + [w for x in frei_ for w in (x - 0.60, x + 0.60)] + [math.dist(*f)]
                h.pilaster(s, *f, [(p, q, 3.12, 3.26) for p, q in zip(g[::2], g[1::2])], "KlinkerDunkel", 0.012)
                h.pilaster(s, *f, [(p, q, 1.95, 2.10) for p, q in zip(g[::2], g[1::2])], "Werkstein", 0.03)
        # Dachhaus: verputzter Giebel über dem Mittelteil, Wangen und flaches Satteldach bis hinter die Dachmitte
        a, b, y0, y1, y2, t0, t1 = m - 2.35, m + 2.35, Z + 0.10, 17.05, 17.80, 0.55, 9.2
        h.giebel(s, *S2, [(a, y0 - Z), (a, y1 - Z), (m, y2 - Z), (b, y1 - Z), (b, y0 - Z)], "Putzlachs", [(m + vz * 0.56, 1.04, 15.30, 16.75) for vz in (-1, 1)], y=Z, t=t0, kante=0.06, rahmen="Fenstergruen", unter=0.0)
        for x, vz in ((a, -1), (b, 1)):
            flaeche(n, "Schiefer", [R.p(x, y0 - 0.2, t0 + 0.02), R.p(x, y1, t0 + 0.02), R.p(x, y1, t1), R.p(x, y0 - 0.2, t1)], st(0.42), R.u * vz)
            flaeche(n, "Dachbahn", [R.p(x + vz * 0.18, y1 - 0.02, t0 - 0.22), R.p(m, y2 + 0.05, t0 - 0.22), R.p(m, y2 + 0.05, t1), R.p(x + vz * 0.18, y1 - 0.02, t1)], st(0.42), UP)
        flaeche(n, "Schiefer", [R.p(a, y0, t1), R.p(b, y0, t1), R.p(b, y1, t1), R.p(m, y2, t1), R.p(a, y1, t1)], st(0.42), -R.a)
        if s < 2:                                 # Gitter vor den Fenstern des Dachhauses
            for y in (15.36, 15.95):
                kiste(n, "Eisengrau", R, m - 1.06, m + 1.06, y, y + 0.04, t0 - 0.10, t0 - 0.06)
        for f, x in ((E1, 2.7), (E3, 2.1), (V1, 2.2), (V3, 2.8), (N, 1.6), (N, LN - 1.6)):
            h.gaube(s, *f, x, T + 0.30, 0.80, 1.15, t=0.08, stein="Schiefer", giebel=False, rahmen="Fenstergruen", tief=1.4)
        for f, x in ((S2, 0.08), (S3, math.dist(*S3) - 0.10)):
            fallrohre(h, s, f, (x,), T)
        schornstein(h, s, S2, 1.9, 9.6, 15.5, 18.6, 0.8, 0.6)
    return dict(traufe=T, dach="Schiefer", rueckwand=K, dachloch=[(S2, 0.0, L2, 1.45)], rueckreihen=(1.05, 4.96, 8.45), zutaten=[oben])


KESSEL = {"Ggv4": (["Ggv4"], "408_5654", kesselsdorfer23), "BPkF": (["BPkF"], "408_5654", kesselsdorfer21), "HSfn": (["HSfn"], "408_5654", kesselsdorfer40),
          "J9HY": (["J9HY"], "408_5654", kesselsdorfer42), "GezF": (["GezF"], "408_5654", kesselsdorfer46)}
