"""Simmel-Center am Albertplatz: Hochhaus von 1929 und der Neubau mit Lamellenfassade (2015).

python simmel.py <zielordner> [teil ...]
Maße: LoD2 und DOM1 (GeoSN), Orthophoto der Stadt Dresden, Geschosse und Fenster nach freien Fotos (Commons, Panoramax).
x = a entlang der Antonstraße nach Osten, z = b zur Antonstraße hin nach Süden, y = Spielhöhe. Nordseite und Turnerweg sind ohne Foto: schlicht gehalten.
"""
import math
import sys

import teile
from teile import (UP, Stufe, Wand, bauen, krone, kugel, lamellen, sims, sprossen, waende, zufall)

EG, UNTEN, DACH = 0.45, -0.8, 10.9


def laden(*a, **w):
    """Läden im Erdgeschoss mit denselben beleuchteten Auslagen wie in der Halle des Elbeparks (einkauf_innen.gdshader). Der Eingang des Hochhauses behält
    das Büroglas. Das Hochhaus hat niedrigere Scheiben, der Fußboden dahinter liegt entsprechend höher"""
    teile.laden(*a, glas="Bueroglas" if w.get("art", 1) != 1 else ("Schaufenster" if a[4] - a[3] > 3.75 else "Schaufensterturm"), **w)


def _h11(p):
    p = p * 0.1031 % 1.0
    p *= p + 33.33
    p *= p + p
    return p % 1.0


# wtc_glas.gdshader schaltet das Licht eines Raums über dessen Zufallswert. Diese Werte brennen auch spät am Abend (lit_frac 0,22)
HELL = sorted({q for q in (zufall(5, i) for i in range(4000)) if _h11(q * 57.0 + 1.3) < 0.085})


def abends(seed, nr, y):
    """Zufallswert für ein Fenster des Hochhauses: gut ein Viertel der Räume ist abends hell, in unterschiedlich warmem Licht"""
    return HELL[int(zufall(seed, nr, y, 2) * 997) % len(HELL)] if zufall(seed, nr, y, 1) < 0.27 else zufall(seed, nr, y)
T = (4.60, 8.35, 11.40, 12.80)
L = (4.60, 8.35, 11.25)                        # Zwischenstücke ohne Attikageschoss
# Alle Höhen des Hochhauses aus DOM und Fotos: Brüstung je Geschoss
SOHLEN = (6.35, 9.65, 12.95, 16.20, 19.45, 22.75, 25.85)


def sockel(w, u0, u1, d=0.0):
    w.recht("Pfeiler", u0, u1, UNTEN, EG, d, (0.8, 0, 0.5, 0))


def attika(st, P, kanten, y=12.62, dach="Kies"):
    """Kiesdach eines Kastens, Innenseiten der Attika und die Rückwände über dem Hauptdach"""
    st.flaeche(dach, P, y - 0.45, (0.9, 0, 0.5, 0))
    m = len(P)
    for i in range(m):
        a, b = P[i], P[(i + 1) % m]
        if i in kanten:
            Wand(st, a, b).recht("Pfeiler", 0, math.dist(a, b), DACH - 0.1, 12.8)
        if st.s < 2:
            Wand(st, b, a).recht("Pfeiler", 0, math.dist(a, b), y - 0.45, 12.8, 0.28, (0.8, 0, 0.5, 0))
    if st.s < 2:                                # Abdeckung der Attika
        for i in range(m):
            a, b = P[i], P[(i + 1) % m]
            Wand(st, a, b).lage("Creme", 0, math.dist(a, b), 12.81, -0.30, 0.22, True)


def turm(st):
    K = [(109.6, 4.9), (125.3, 4.9), (125.3, -4.9), (109.6, -4.9)]
    S = [(109.6, 6.0), (123.4, 6.0), (123.4, 4.9), (109.6, 4.9)]
    O = [(125.3, 3.0), (126.3, 3.0), (126.3, -4.9), (125.3, -4.9)]
    U = [(109.6, 6.0), (123.4, 6.0), (123.4, 4.9), (125.3, 4.9), (125.3, 3.0), (126.3, 3.0), (126.3, -4.9), (109.6, -4.9)]
    sued = [1.35 + 1.85 * i for i in range(7)]
    ost = [1.25 + 1.80 * i for i in range(4)]

    def wand(a, e, y0, y1, reihen, nr=0):
        w = Wand(st, a, e)
        f = [(m - b / 2, m + b / 2, y, y + h) for y, h, M, b in reihen for m in M]
        w.flaeche("Turmputz", y0, y1, f)
        for i, o in enumerate(f):
            sprossen(w, *o, nr + i, z=abends(w.seed, nr + i, int(o[2] * 10)))
        return w

    reihen = [(y, 1.85, sued, 1.18) for y in SOHLEN]
    wand(S[0], S[1], 5.1, 29.1, reihen)
    wand(S[1], S[2], 5.1, 29.1, [])
    wand(O[0], O[1], 5.1, 29.1, [])
    wand(O[1], O[2], 5.1, 29.1, [(y, 1.85, ost, 1.16) for y in SOHLEN])
    wand(O[2], O[3], 5.1, 29.1, [])
    wand((123.4, 4.9), (125.3, 4.9), UNTEN, 29.1, [])
    wand((125.3, 4.9), (125.3, 3.0), UNTEN, 29.1, [])
    # Nordseite: zwei Achsen nach Osten, Treppenhaus mit hohen Fenstern im Westen
    n = [(y, 1.55, (2.3, 4.2), 1.15) for y in SOHLEN[2:]] + [(29.25, 1.45, (2.3, 4.2, 6.1), 1.15), (32.05, 1.70, (2.3, 4.2, 6.1), 1.15)]
    w = Wand(st, K[2], K[3])
    f = [(m - b / 2, m + b / 2, y, y + h) for y, h, M, b in n for m in M]
    tr = [(11.0, 13.8, 14.3 + 3.25 * i, 16.9 + 3.25 * i) for i in range(6)]
    w.flaeche("Turmputz", UNTEN, 34.6, f + tr)
    for i, o in enumerate(f):
        sprossen(w, *o, 200 + i, z=abends(w.seed, 200 + i, int(o[2] * 10)))
    for i, (a, e, y0, y1) in enumerate(tr):
        if st.s == 2:
            w.scheibe("Bueroglas", a, e, y0, y1, 0.06, (a + e) / 2, 1.9, 2, zufall(7, i))
            continue
        w.leibung("Turmputz", a, e, y0, y1, 0.16)
        w.scheibe("Bueroglas", a, e, y0, y1, -0.14, (a + e) / 2, 1.9, 2, zufall(7, i))
        for k in range(6):
            w.recht("Fensterweiss", a, e, y0 + k * (y1 - y0) / 5 - 0.04, y0 + k * (y1 - y0) / 5 + 0.04, -0.09, (0.85, 0, 0.5, 0))
        for u in (a + 0.04, (a + e) / 2, e - 0.04):
            w.recht("Fensterweiss", u - 0.04, u + 0.04, y0, y1, -0.085, (0.85, 0, 0.5, 0))
    # Westseite über dem Neubau: zwei Achsen nahe der Südecke
    wand((109.6, -4.9), (109.6, 6.0), 10.0, 29.1, [(y, 1.55, (5.6, 7.5), 1.10) for y in SOHLEN[2:]], 300)
    wand((109.6, -4.9), (109.6, 4.9), 29.1, 34.6, [(29.25, 1.45, (5.6, 7.5), 1.10), (32.05, 1.70, (5.6, 7.5), 1.10)], 340)
    # Oberteil: zwei Reihen in den Achsen der Erker
    wand(K[0], K[1], 29.1, 34.6, [(29.25, 1.45, sued, 1.18), (32.05, 1.75, sued, 1.18)], 400)
    wand(K[1], K[2], 29.1, 34.6, [(29.25, 1.45, [1.9 + q for q in ost], 1.16), (32.05, 1.75, [1.9 + q for q in ost], 1.16)], 440)
    st.flaeche("Turmsims", U, 29.18, (0.8, 0, 0.5, 0))
    sims(st, "Turmsims", U, [(0, 28.50), (0.12, 28.64), (0.12, 28.76), (0.44, 28.92), (0.44, 29.10), (0, 29.19)])
    sims(st, "Turmsims", K, [(0, 34.55), (0.12, 34.70), (0.12, 34.88), (0.70, 35.25), (0.70, 35.62), (0.62, 35.76), (-0.25, 35.92)])
    for y in SOHLEN:
        for P, k in ((S, (0, 1, 3)), (O, (0, 1, 2))):
            if st.s < 2:
                sims(st, "Turmsims", P, [(0, y - 0.38), (0.13, y - 0.27), (0.13, y - 0.14), (0, y - 0.08)], k)
    # Attikageschoss mit niedrigen Schlitzfenstern
    A = [(109.85, 4.65), (125.05, 4.65), (125.05, -4.65), (109.85, -4.65)]
    for i in range(4):
        w = Wand(st, A[i], A[(i + 1) % 4])
        k = 5 if i % 2 == 0 else 3
        f = [] if i == 3 else [((j + 0.5) * w.L / k - 0.75, (j + 0.5) * w.L / k + 0.75, 36.30, 36.75) for j in range(k)]
        w.flaeche("Turmputz", 35.90, 37.05, f)
        for j, o in enumerate(f):
            if st.s < 2:
                w.leibung("Turmputz", *o, 0.12)
            w.scheibe("Bueroglas", *o, 0.06 if st.s == 2 else -0.10, (o[0] + o[1]) / 2, 1.0, 0, zufall(9, i, j))
    sims(st, "Turmsims", A, [(0, 36.98), (0.24, 37.08), (0.24, 37.26), (-0.3, 37.32)])
    st.flaeche("Kies", A, 37.20, (0.95, 0, 0.5, 0))
    if st.s < 2:
        for x, z, h in ((111.0, 3.8, 3.6), (113.2, -3.6, 2.8), (118.0, -2.0, 4.2), (123.8, 3.4, 3.0)):
            st.stab("Stahl", (x, 37.2, z), (x, 37.2 + h, z), 0.035, 5)
        st.kasten("Graublech", 115.5, 119.5, 37.2, 38.4, -2.6, 0.4)
    # Untersicht der Erker und Konsolen
    for P in (S, O):
        st.flaeche("Turmputz", P, 5.1, (0.55, 0, 0.5, 0.12), oben=False)
    ws, wo = Wand(st, (109.6, 4.9), (123.4, 4.9)), Wand(st, (125.3, 3.0), (125.3, -4.9))
    for w, stellen, vor in ((ws, (0.35, 4.75, 9.05, 13.45), 1.1), (wo, (0.35, 7.55), 1.0)):
        for u in stellen:
            if st.s == 2:
                continue
            q = [(0.0, 3.55), (0.25, 3.75), (vor * 0.55, 4.35), (vor - 0.04, 4.75), (vor - 0.04, 5.1)]
            for (d0, y0), (d1, y1) in zip(q[:-1], q[1:]):
                st.eck("Turmputz", [w.p(u - 0.28, y0, d0), w.p(u + 0.28, y0, d0), w.p(u + 0.28, y1, d1), w.p(u - 0.28, y1, d1)], (0.85, 0, 0.5, 0))
            for s, k in ((-0.28, 1), (0.28, -1)):
                st.eck("Turmputz", [w.p(u + s, y, d) for d, y in ([(0.0, 5.1)] + q)][::k], (0.75, 0, 0.5, 0))
    # Erdgeschoss: drei Felder zur Antonstraße, ein breites Feld zur Königsbrücker Straße
    f = [(0.85, 4.20), (5.30, 8.50), (9.60, 12.95)]
    ws.flaeche("Turmputz", UNTEN, 5.1, [(a, e, EG, 4.15) for a, e in f])
    for i, (a, e) in enumerate(f):
        laden(ws, a, e, EG, 4.15, 1.65, -0.45, tuer=[(a + e) / 2] if i == 1 else None, art=2 if i == 1 else 1, nr=10 * i, mat="Turmputz")
    wo.flaeche("Turmputz", UNTEN, 5.1, [(0.9, 7.0, EG, 4.15)])
    laden(wo, 0.9, 7.0, EG, 4.15, 1.52, -0.45, nr=50, mat="Turmputz")


def brunnenhaus(st, x, z):
    """Artesischer Brunnen: erhaltenes Brunnenhaus mit steilem grauem Dach, steht offen unter dem Kasten an der Platzecke"""
    st.kasten("Beton", x - 2.0, x + 2.0, UNTEN, 1.9, z - 2.0, z + 2.0)
    q = [(x - 2.25, z + 2.25), (x + 2.25, z + 2.25), (x + 2.25, z - 2.25), (x - 2.25, z - 2.25)]
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]
        st.eck("Graublech", [(a[0], 1.85, a[1]), (b[0], 1.85, b[1]), (x, 4.45, z)], (0.55, 0, 0.5, 0))
    st.flaeche("Dunkel", q, 1.86, oben=False)


def mitte(st):
    """Kasten C und D an der Antonstraße mit der gläsernen Lücke"""
    w = Wand(st, (71.0, 4.8), (86.0, 4.8))                            # C zur Antonstraße
    lamellen(st, w, 0, 15.0, T, fenster=[(12.2, 0), (14.0, 0)])
    lamellen(st, w, 10.6, 15.0, (EG, 4.60))
    sockel(w, 10.6, 15.0)
    w.leiste("Creme", 0, 0.9, UNTEN, 4.6, -0.9, 0.2, "lr")
    w = Wand(st, (86.0, 4.8), (86.0, 0.0))
    lamellen(st, w, 0, w.L, T)
    lamellen(st, w, 0, w.L, (EG, 4.60))
    sockel(w, 0, w.L)
    w = Wand(st, (71.0, -9.05), (71.0, 4.8))                          # C zum Platz, mit offenem Gitterfeld
    lamellen(st, w, 0, w.L, T, offen=[(2.2, 9.6, 0)])
    lamellen(st, w, 0, 2.1, (EG, 4.60))
    lamellen(st, w, 4.7, 7.4, (EG, 4.60))
    sockel(w, 0, 7.4)
    laden(w, 2.1, 4.7, EG, 4.60, 1.3, -0.4, nr=4, tuer=[3.4])
    w.leiste("Creme", 12.95, 13.85, UNTEN, 4.6, -0.9, 0.2, "lr")
    # offene Ecke: Rückwände, Decke mit Einbauleuchten, Boden, Brunnenhaus
    st.flaeche("Decke", [(71.0, 4.8), (81.6, 4.8), (81.6, -1.65), (71.0, -1.65)], 4.55, (0.4, 0, 0.5, 0.45), oben=False)
    st.flaeche("Plattenweg", [(71.0, 4.8), (81.6, 4.8), (81.6, -1.65), (71.0, -1.65)], EG + 0.02, (0.7, 1, 0.5, 0))
    w = Wand(st, (81.6, -1.65), (81.6, 4.8))
    w.recht("Pfeiler", 0, w.L, EG, 4.6, 0, (0.55, 0, 0.5, 0.3))
    w = Wand(st, (71.0, -1.65), (81.6, -1.65))
    laden(w, 0.6, 10.0, EG, 4.55, 1.9, -0.05, nr=14, tuer=[6.2])
    w.recht("Pfeiler", 0, 0.6, EG, 4.6, 0, (0.55, 0, 0.5, 0.3))
    w.recht("Pfeiler", 10.0, 10.6, EG, 4.6, 0, (0.55, 0, 0.5, 0.3))
    brunnenhaus(st, 76.6, 1.6)
    if st.s == 0:
        for x in (73.0, 76.5, 80.0):
            for z in (-0.4, 3.9):
                st.kasten("Leuchte", x - 0.09, x + 0.09, 4.52, 4.56, z - 0.09, z + 0.09, (1, 0, 0.5, 1), True)
    attika(st, [(71.0, 4.8), (86.0, 4.8), (86.0, -17.0), (71.0, -17.0)], (1, 2, 3))
    # gläserne Fuge zwischen C und D
    w = Wand(st, (86.0, 0.0), (95.8, 0.0))
    sockel(w, 0, w.L)
    w.glasfeld(0, w.L, [EG, 3.4, 4.5, 7.9, 10.7], 1.63, -0.1, 0, "Bueroglas", 2, 30, arten=[1, 0, 0, 0], riegel=[4.5])
    w.leiste("Bronze", 0, w.L, 10.7, 11.25, -0.1, 0.12, "ou")
    # Kasten D
    w = Wand(st, (95.8, 4.9), (109.6, 4.9))
    lamellen(st, w, 0, w.L, T, fenster=[(u, r) for u in (8.4, 10.5, 12.6) for r in (0, 1)])
    for a, e in ((0, 1.0), (6.4, 7.6), (12.9, 13.8)):
        lamellen(st, w, a, e, (EG, 4.60))
    sockel(w, 0, w.L)
    laden(w, 1.0, 6.4, EG, 4.60, 1.8, -0.35, nr=40, tuer=[2.0])
    laden(w, 7.6, 12.9, EG, 4.60, 1.77, -0.35, nr=46, tuer=[11.8])
    w = Wand(st, (95.8, 0.0), (95.8, 4.9))
    lamellen(st, w, 0, w.L, T)
    lamellen(st, w, 0, w.L, (EG, 4.60))
    sockel(w, 0, w.L)
    attika(st, [(95.8, 4.9), (109.6, 4.9), (109.6, -12.0), (95.8, -12.0)], (2, 3))
    st.flaeche("Extensivdach", [(71.0, -17.0), (71.0, -1.0), (86.0, -1.0), (86.0, 0.0), (109.6, 0.0), (109.6, -17.0)], DACH, (0.9, 0, 0.5, 0))
    if st.s < 2:
        for x, z, a, b, h in ((76.0, -9.0, 5.0, 2.4, 1.6), (82.4, -11.0, 2.4, 3.6, 1.9), (74.5, -2.0, 2.6, 6.0, 0.5), (100.5, -5.0, 3.0, 2.0, 1.3)):
            st.kasten("Graublech", x - a / 2, x + a / 2, 12.15, 12.15 + h, z - b / 2, z + b / 2)


def ost(st):
    """Seite zur Königsbrücker Straße: leicht gebogener Kasten, Lücke, Kasten über der Zufahrt"""
    a, b, c = (125.3, -4.9), (124.6, -12.0), (119.3, -29.4)
    w = Wand(st, a, b)
    lamellen(st, w, 0, w.L, T, fenster=[(u, r) for u in (1.7, 4.4) for r in (0, 1)])
    sockel(w, 0, w.L)
    for p, q in ((0, 0.9), (5.2, 6.2)):
        w.recht("Pfeiler", p, q, EG, 4.6)
    laden(w, 0.9, 5.2, EG, 4.60, 2.1, -0.35, nr=4)
    w.recht("Pfeiler", 6.2, w.L, EG, 4.6)
    w = Wand(st, b, c)
    lamellen(st, w, 0, w.L, T, fenster=[(1.0, 0), (1.0, 1), (3.2, 0), (3.2, 1), (8.4, 0), (10.2, 0), (12.0, 0), (13.8, 0)])
    sockel(w, 0, 4.6)
    sockel(w, 16.9, w.L)
    w.recht("Pfeiler", 3.9, 4.6, EG, 4.6)
    w.recht("Pfeiler", 16.9, w.L, EG, 4.6)
    laden(w, 0, 3.9, EG, 4.60, 1.95, -0.35, nr=10)
    # Nische des Haupteingangs: drei Stufen, Rampe mit Geländer, dahinter Glasfront mit Türen
    tief = 3.2
    w.seite("Pfeiler", 4.6, UNTEN, 4.6, -tief, 0, True, (0.55, 0, 0.5, 0.35))
    w.seite("Pfeiler", 16.9, UNTEN, 4.6, -tief, 0, False, (0.55, 0, 0.5, 0.35))
    w.lage("Decke", 4.6, 16.9, 4.58, -tief, 0, False, (0.45, 0, 0.5, 0.6))
    boden = EG + 0.02
    w.lage("Plattenweg", 4.6, 16.9, boden, -tief, -0.95, True, (0.7, 1, 0.5, 0.2))
    for i in range(3):
        y = boden - 0.14 * i
        w.recht("Betonhell", 4.6, 16.9, y - 0.14, y, -0.95 + 0.32 * i, (0.8, 0, 0.5, 0))
        w.lage("Betonhell", 4.6, 16.9, y - 0.14, -0.95 + 0.32 * i, -0.63 + 0.32 * i, True, (0.85, 0, 0.5, 0))
    w.glasfeld(4.6, 16.9, [boden, 3.1, 4.58], 1.54, -tief, 2, "Bueroglas", 2, 20, riegel=[3.1])
    if st.s < 2:
        for t in (8.0, 11.1):
            w.leiste("Rahmen", t - 1.5, t + 1.5, boden + 2.3, boden + 2.5, -tief, -tief + 0.3, "ou")
            for q in (-1.5, -0.75, 0.0, 0.75, 1.5):
                w.leiste("Stahl", t + q - 0.03, t + q + 0.03, boden, boden + 2.3, -tief, -tief + 0.12, "lr")
        for u in (4.9, 12.9, 16.6):
            st.stab("Stahl", w.p(u, EG - 0.3, -0.1), w.p(u, EG + 1.0, -0.1), 0.02, 6)
            st.stab("Stahl", w.p(u, EG, -1.0), w.p(u, EG + 1.0, -1.0), 0.02, 6)
            st.stab("Stahl", w.p(u, EG + 1.0, -0.1), w.p(u, EG + 1.0, -1.0), 0.02, 6)
        for u in (6.0, 8.1, 10.2, 12.3, 14.4):
            w.lage("Leuchte", u - 0.1, u + 0.1, 4.56, -1.7, -1.5, False, (1, 0, 0.5, 1))
    for u in (8.5, 12.8):                                            # Stützen in der Front
        w.leiste("Pfeiler", u - 0.3, u + 0.3, UNTEN, 4.6, -0.6, 0.0, "lr")
        w.recht("Pfeiler", u - 0.3, u + 0.3, UNTEN, 4.6, 0.0)
    w = Wand(st, c, (113.5, -29.4))
    lamellen(st, w, 0, w.L, T)
    lamellen(st, w, 0, w.L, (EG, 4.60))
    sockel(w, 0, w.L)
    attika(st, [(109.6, -4.9), a, b, c, (100.0, -29.4), (100.0, -12.0), (109.6, -12.0)], (3, 4, 5, 6))
    # Lücke mit zurückliegendem Glas
    w = Wand(st, (113.5, -29.4), (113.5, -39.1))
    sockel(w, 0, w.L)
    w.glasfeld(0, w.L, [EG, 3.4, 4.5, 7.9, 10.7], 1.62, -0.1, 0, "Bueroglas", 2, 30, arten=[2, 0, 0, 0], riegel=[4.5])
    w.leiste("Bronze", 0, w.L, 10.7, 11.25, -0.1, 0.12, "ou")
    # Kasten über Zufahrt und Anlieferung
    c, d, e, f = (113.5, -39.1), (116.3, -39.1), (111.5, -55.1), (96.3, -55.1)
    lamellen(st, Wand(st, c, d), 0, 2.8, T)
    w = Wand(st, d, e)
    lamellen(st, w, 0, w.L, T, fenster=[(u, 0) for u in (5.7, 7.4, 9.1, 10.8, 12.5, 14.2)])
    for p, q in ((0, 1.3), (8.0, 9.0), (w.L - 1.3, w.L)):
        w.leiste("Pfeiler", p, q, UNTEN, 4.6, -1.0, 0, "lr")
    st.flaeche("Dunkel", [(103.5, -39.1), d, e, (103.5, -55.1)], 4.58, (0.5, 0, 0.5, 0), oben=False)
    Wand(st, c, d).recht("Pfeiler", 0, 2.8, UNTEN, 4.6)
    w = Wand(st, (103.5, -39.1), (103.5, -55.1))                     # Rückwand der Zufahrt mit Rolltoren
    w.recht("Pfeiler", 0, w.L, UNTEN, 4.6, 0, (0.4, 0, 0.5, 0.25))
    for p, q in ((1.5, 6.5), (8.2, 14.2)):
        w.recht("Graublech", p, q, UNTEN, 4.1, 0.05, (0.4, 1, 0.5, 0.25))
    Wand(st, (116.3, -39.1), (103.5, -39.1)).recht("Pfeiler", 0, 12.8, UNTEN, 4.6, 0, (0.45, 0, 0.5, 0.25))
    Wand(st, (103.5, -55.1), (111.5, -55.1)).recht("Pfeiler", 0, 8.0, UNTEN, 4.6, 0, (0.45, 0, 0.5, 0.25))
    if st.s < 2:
        for x in (106.0, 109.5):
            for z in (-43.0, -47.0, -51.0):
                st.kasten("Leuchte", x - 0.12, x + 0.12, 4.54, 4.585, z - 0.12, z + 0.12, (1, 0, 0.5, 1), True)
    attika(st, [(96.3, -39.1), d, e, f], (0, 3))
    w = Wand(st, e, (86.0, -55.1))
    lamellen(st, w, 0, 15.2, T)
    lamellen(st, w, 15.2, w.L, L)
    w.recht("Pfeiler", 0, w.L, UNTEN, 4.6)
    st.flaeche("Extensivdach", [(86.0, -17.0), (109.6, -17.0), (113.5, -29.4), (113.5, -39.1), (103.0, -55.1), (86.0, -55.1)], DACH, (0.9, 0, 0.5, 0))
    if st.s < 2:
        for x, z, a, b, h in ((106.5, -45.0, 5.0, 4.0, 2.0), (100.5, -50.5, 2.5, 2.5, 1.6)):
            st.kasten("Graublech", x - a / 2, x + a / 2, 12.15, 12.15 + h, z - b / 2, z + b / 2)
        st.stab("Stahl", (108.0, 12.1, -41.5), (108.0, 16.6, -41.5), 0.45, 10)      # Abluftrohr wie auf dem Foto von 2016


def west(st):
    """Kasten A und B, Platzfront des Marktes, Turnerweg und Nordseite"""
    for x0, x1, fen in ((-3.2, 11.8, [(3.0, 0), (4.9, 0), (6.8, 0)]), (21.6, 36.6, [])):
        w = Wand(st, (x0, 3.1), (x1, 3.1))
        lamellen(st, w, 0, 15.0, T, fenster=fen)
        sockel(w, 0, 15.0)
        for a, e in ((0, 0.9), (5.1, 5.8), (9.6, 10.3), (14.1, 15.0)):
            lamellen(st, w, a, e, (EG, 4.60))
        for i, (a, e) in enumerate(((0.9, 5.1), (5.8, 9.6), (10.3, 14.1))):
            laden(w, a, e, EG, 4.60, 1.9, -0.35, nr=10 * i + 2, tuer=[(a + e) / 2] if i == 1 else None)
        attika(st, [(x0, 3.1), (x1, 3.1), (x1, -16.5), (x0, -16.5)], (1, 2, 3))
    for x, z0, z1 in ((11.8, 3.1, 0.0), (36.6, 3.1, -9.05)):          # Ostseiten der Kästen
        w = Wand(st, (x, z0), (x, z1))
        lamellen(st, w, 0, w.L, T)
        lamellen(st, w, 0, w.L if w.L < 4 else 2.0, (EG, 4.60))
        sockel(w, 0, w.L)
        if w.L > 4:
            laden(w, 2.0, 6.2, EG, 4.60, 2.1, -0.35, nr=3)
            lamellen(st, w, 6.2, 7.2, (EG, 4.60))
            laden(w, 7.2, 11.2, EG, 4.60, 2.0, -0.35, nr=6)
            lamellen(st, w, 11.2, w.L, (EG, 4.60))
    w = Wand(st, (21.6, 0.0), (21.6, 3.1))
    lamellen(st, w, 0, w.L, T)
    lamellen(st, w, 0, w.L, (EG, 4.60))
    sockel(w, 0, w.L)
    w = Wand(st, (11.8, 0.0), (21.6, 0.0))
    sockel(w, 0, w.L)
    w.glasfeld(0, w.L, [EG, 3.4, 4.5, 7.9, 10.7], 1.63, -0.1, 0, "Bueroglas", 2, 30, arten=[1, 0, 0, 0], riegel=[4.5])
    w.leiste("Bronze", 0, w.L, 10.7, 11.25, -0.1, 0.12, "ou")
    # Platzfront: Läden, bronzefarbenes Band, Obergeschoss mit Blechstäben, hoher Blechfries
    w = Wand(st, (36.6, -9.05), (71.0, -9.05))
    sockel(w, 0, w.L)
    laden(w, 0, w.L, EG, 4.30, 1.72, -0.5, nr=60, tuer=[8.6, 12.0, 25.8], mat="Bronze", je=3)
    w.leiste("Bronze", 0, w.L, 4.30, 5.05, -0.5, 0.35, "ou")
    w.lage("Leuchte", 0, w.L, 4.28, 0.18, 0.28, False, (1, 0, 0.5, 0.55))
    w.glasfeld(0, w.L, [5.05, 8.20], 1.72, -0.25, 0, "Bueroglas", 3, 90)
    w.leiste("Bronze", 0, w.L, 8.20, 11.30, -0.25, 0.45, "ou", (0.95, 1, 0.5, 0))
    w.lage("Bronze", 0, w.L, 11.31, -0.6, 0.45, True)
    if st.s == 0:
        for k in range(44):
            u = 17.4 + k * 0.385
            w.leiste("Bronze", u - 0.03, u + 0.03, 5.05, 8.20, 0.05, 0.22, "lr")
    elif st.s == 1:
        w.recht("Bronze", 17.3, 34.3, 7.9, 8.2, 0.1)
    # Turnerweg und Nordseite: kein Foto, deshalb nur Lamellen über geschlossenem Erdgeschoss
    for a, e, h in (((-5.6, -59.7), (-5.6, -39.0), T), ((-5.6, -39.0), (0.0, -39.0), T), ((0.0, -39.0), (0.0, -16.5), L), ((0.0, -16.5), (-3.2, -16.5), T), ((-3.2, -16.5), (-3.2, 3.1), T)):
        w = Wand(st, a, e)
        lamellen(st, w, 0, w.L, h)
        w.recht("Pfeiler", 0, w.L, UNTEN, 4.6)
    attika(st, [(-5.6, -39.0), (11.0, -39.0), (11.0, -58.7), (-5.6, -59.7)], (1,))
    w = Wand(st, (86.0, -55.1), (71.0, -55.1))
    lamellen(st, w, 0, 15.0, T)
    w.recht("Pfeiler", 0, 15.0, UNTEN, 4.6)
    attika(st, [(71.0, -42.0), (86.0, -42.0), (86.0, -55.1), (71.0, -55.1)], (0, 1, 3))
    w = Wand(st, (71.0, -55.1), (-5.6, -59.7))
    for a, e, h in ((0, 10.0, L), (10.0, 25.1, T), (25.1, 34.1, L), (34.1, 49.6, T), (49.6, 60.1, L), (60.1, w.L, T)):
        lamellen(st, w, a, e, h)
        if h is T and a < 50:
            p, q = w.p(a, 0), w.p(e, 0)
            attika(st, [(q[0], -45.0), (p[0], -45.0), (p[0], p[2]), (q[0], q[2])], (0, 1, 3))
    w.recht("Pfeiler", 0, w.L, UNTEN, 4.6)
    st.flaeche("Extensivdach", [(0.0, -39.0), (0.0, 0.0), (36.6, 0.0), (36.6, -9.3), (71.0, -9.3), (71.0, -17.0), (86.0, -17.0), (86.0, -55.1), (71.0, -55.1), (-5.6, -59.7), (-5.6, -39.0)], DACH, (0.9, 0, 0.5, 0))
    # ovales Oberlicht mit sechs Kuppeln
    n = 24 if st.s == 0 else 12
    E = [(54.0 + 8.0 * math.cos(-k * 2 * math.pi / n), -21.5 + 6.5 * math.sin(-k * 2 * math.pi / n)) for k in range(n)]
    waende(st, E, DACH, 11.75, "Weissblech")
    st.flaeche("Weissblech", E, 11.75, (0.95, 0, 0.5, 0))
    for x, z in ((49.5, -23.6), (54.0, -24.4), (58.5, -23.6), (49.5, -19.4), (54.0, -18.6), (58.5, -19.4)):
        if st.s < 2:
            kugel(st, "Milchglas", (x, 11.7, z), (1.35, 0.75, 1.35), 12, 6, (1, 0, 0.5, 0.7))
    if st.s < 2:
        for x, z, a, b, h in ((2.5, -7.0, 3.6, 7.0, 1.4), (28.5, -5.5, 5.0, 6.5, 1.2), (28.0, -14.0, 2.4, 2.0, 2.0), (5.0, -50.0, 5.0, 3.0, 1.8)):
            st.kasten("Graublech", x - a / 2, x + a / 2, 12.15, 12.15 + h, z - b / 2, z + b / 2)


def platz(st):
    """Ausstattung des Vorplatzes: Pflanztröge mit Kugelbäumen, Lichtstelen, Sandsteinquader, Fahrradbügel"""
    nr = 0
    for x in (46.0, 61.0):
        for z in (-4.0, 0.0, 4.0):
            nr += 1
            x0, x1, z0, z1, y = x - 1.5, x + 1.5, z - 1.15, z + 1.15, EG + 0.50
            st.kasten("Betonhell", x0, x1, EG - 0.5, y, z0, z1)
            for a, b, c, d in ((x0 - 0.04, x1 + 0.04, z0 - 0.04, z0 + 0.38), (x0 - 0.04, x1 + 0.04, z1 - 0.38, z1 + 0.04), (x0 - 0.04, x0 + 0.38, z0 + 0.38, z1 - 0.38), (x1 - 0.38, x1 + 0.04, z0 + 0.38, z1 - 0.38)):
                st.kasten("Sandsteinquader" if st.s == 2 else "Bronzeholz", a, b, y, y + 0.07, c, d)
            st.quad("Erde", [(x0 + 0.3, y + 0.02, z1 - 0.3), (x1 - 0.3, y + 0.02, z1 - 0.3), (x1 - 0.3, y + 0.02, z0 + 0.3), (x0 + 0.3, y + 0.02, z0 + 0.3)], UP)
            h = 3.45 + 0.25 * zufall(nr, 5)
            st.stab("Stamm", (x, y, z), (x, h, z), 0.065, 7 if st.s == 0 else 4)
            if st.s == 0:                              # Baumpfähle mit Querholz
                for a, b in ((-0.55, -0.3), (0.55, -0.3), (0.0, 0.6)):
                    st.stab("Holz", (x + a, y, z + b), (x + a, y + 1.75, z + b), 0.045, 6)
                for a, b in (((-0.55, -0.3), (0.55, -0.3)), ((0.55, -0.3), (0.0, 0.6)), ((0.0, 0.6), (-0.55, -0.3))):
                    st.stab("Holz", (x + a[0], y + 1.65, z + a[1]), (x + b[0], y + 1.65, z + b[1]), 0.035, 5)
            krone(st, (x, h + 0.75, z), 1.12 + 0.12 * zufall(nr, 8), 30 + nr)
    for x, z in ((41.5, -5.6), (53.5, -5.6), (67.3, -5.6), (41.5, 5.8), (53.5, 5.8), (67.3, 5.8)):      # Lichtstelen
        st.kasten("Bronze", x - 0.12, x + 0.12, EG - 0.4, 4.45, z - 0.12, z + 0.12)
        st.kasten("Leuchte", x - 0.10, x + 0.10, 4.45, 4.95, z - 0.10, z + 0.10, (1, 0, 0.5, 1))
        st.kasten("Bronze", x - 0.12, x + 0.12, 4.95, 5.02, z - 0.12, z + 0.12, boden=True)
    if st.s == 2:
        return
    for i, (x, z) in enumerate(((50.5, 6.9), (55.5, 6.9), (64.4, 6.9), (67.4, 6.9), (70.0, 6.9))):
        a, b = 0.42 + 0.06 * zufall(i, 1), 0.28
        st.kasten("Sandsteinquader", x - a, x + a, EG - 0.3, EG + 0.44, z - b, z + b, (1, 0, 0.5, 0))
    for i in range(7):                                # Fahrradbügel am Westrand
        x, z = 38.6, -2.0 + i * 1.05
        for q in (-0.4, 0.4):
            st.stab("Stahl", (x + q, EG - 0.3, z), (x + q, EG + 0.80, z), 0.024, 6)
        st.stab("Stahl", (x - 0.4, EG + 0.80, z), (x + 0.4, EG + 0.80, z), 0.024, 6)
    for x in (88.3, 91.0, 93.6):                      # Kugelbäume vor der Glasfuge
        st.kasten("Betonhell", x - 0.55, x + 0.55, EG - 0.5, EG + 0.45, 2.45, 3.55)
        st.stab("Stamm", (x, EG + 0.4, 3.0), (x, 3.2, 3.0), 0.05, 6)
        krone(st, (x, 3.7, 3.0), 0.92, int(x))


# ---------------------------------------------------------------- Kollision

def k_turm(k):
    for P, y1 in (([(109.6, 4.9), (125.3, 4.9), (125.3, -4.9), (109.6, -4.9)], 37.2),):
        waende(k, P, UNTEN, y1)
        k.flaeche("K", P, y1)
    waende(k, [(109.6, 6.0), (123.4, 6.0), (123.4, 4.9), (109.6, 4.9)], 5.1, 29.1)
    waende(k, [(125.3, 3.0), (126.3, 3.0), (126.3, -4.9), (125.3, -4.9)], 5.1, 29.1)


def k_mitte(k):
    aussen = [(71.0, -1.65), (81.6, -1.65), (81.6, 4.8), (86.0, 4.8), (86.0, 0.0), (95.8, 0.0), (95.8, 4.9), (109.6, 4.9)]
    waende(k, [(71.0, -9.05)] + aussen, UNTEN, 11.2, zu=False)
    waende(k, [(71.0, -9.05), (71.0, 4.8), (81.6, 4.8)], 4.6, 12.8, zu=False)
    k.flaeche("K", [(71.0, 4.8), (86.0, 4.8), (86.0, -17.0), (71.0, -17.0)], 12.2)
    k.flaeche("K", [(71.0, 4.8), (81.6, 4.8), (81.6, -1.65), (71.0, -1.65)], EG + 0.02)
    k.flaeche("K", [(86.0, 0.0), (109.6, 0.0), (109.6, -17.0), (86.0, -17.0)], DACH)
    k.kasten("K", 74.6, 78.6, UNTEN, 2.4, -0.4, 3.6)
    for x, z in ((71.45, 4.35), (71.45, 3.9)):
        k.kasten("K", x - 0.45, x + 0.45, UNTEN, 4.6, z - 0.45, z + 0.45)


def k_ost(k):
    b, c = (124.6, -12.0), (119.3, -29.4)
    w = Wand(k, b, c)
    p, q = w.p(4.6, 0), w.p(16.9, 0)
    p2, q2 = w.p(4.6, 0, -3.2), w.p(16.9, 0, -3.2)
    P = [(125.3, -4.9), b] + [(r[0], r[2]) for r in (p, p2, q2, q)] + [c, (113.5, -29.4), (113.5, -39.1), (116.3, -39.1)]
    waende(k, P, UNTEN, 11.2, zu=False)
    k.eck("K", [(p2[0], EG + 0.02, p2[2]), (q2[0], EG + 0.02, q2[2]), (q[0], UNTEN + 0.9, q[2]), (p[0], UNTEN + 0.9, p[2])][::-1])
    w.recht("K", 4.6, 16.9, 4.6, 12.8)
    waende(k, [(103.5, -39.1), (103.5, -55.1)], UNTEN, 4.6, zu=False)
    waende(k, [(116.3, -39.1), (103.5, -39.1)], UNTEN, 4.6, zu=False)
    waende(k, [(111.5, -55.1), (86.0, -55.1)], UNTEN, 12.8, zu=False)
    waende(k, [(116.3, -39.1), (111.5, -55.1)], 4.6, 12.8, zu=False)
    k.flaeche("K", [(86.0, -17.0), (109.6, -4.9), (125.3, -4.9), b, c, (116.3, -39.1), (111.5, -55.1), (86.0, -55.1)], DACH)


def k_west(k):
    P = [(-3.2, 3.1), (11.8, 3.1), (11.8, 0.0), (21.6, 0.0), (21.6, 3.1), (36.6, 3.1), (36.6, -9.05), (71.0, -9.05)]
    N = [(86.0, -55.1), (71.0, -55.1), (-5.6, -59.7), (-5.6, -39.0), (0.0, -39.0), (0.0, -16.5), (-3.2, -16.5), (-3.2, 3.1)]
    waende(k, P, UNTEN, 11.5, zu=False)
    waende(k, N, UNTEN, 11.5, zu=False)
    k.flaeche("K", N[:-1] + P + [(71.0, -17.0), (86.0, -17.0)], 11.0)


def k_platz(k):
    for x in (46.0, 61.0):
        for z in (-4.0, 0.0, 4.0):
            k.kasten("K", x - 1.5, x + 1.5, EG - 0.5, EG + 0.57, z - 1.15, z + 1.15)
            k.kasten("K", x - 0.08, x + 0.08, EG + 0.5, 3.6, z - 0.08, z + 0.08)
    for x, z in ((41.5, -5.6), (53.5, -5.6), (67.3, -5.6), (41.5, 5.8), (53.5, 5.8), (67.3, 5.8)):
        k.kasten("K", x - 0.12, x + 0.12, EG - 0.4, 5.0, z - 0.12, z + 0.12)
    for x in (50.5, 55.5, 64.4, 67.4, 70.0):
        k.kasten("K", x - 0.45, x + 0.45, EG - 0.3, EG + 0.44, 6.62, 7.18)
    k.kasten("K", 38.15, 39.05, EG - 0.3, EG + 0.8, -2.0, 4.3)


if __name__ == "__main__":
    bauen(sys.argv[1], {"simmel_turm": turm, "simmel_mitte": mitte, "simmel_ost": ost, "simmel_west": west, "simmel_platz": platz},
          {"simmel_turm": k_turm, "simmel_mitte": k_mitte, "simmel_ost": k_ost, "simmel_west": k_west, "simmel_platz": k_platz}, sys.argv[2:])
