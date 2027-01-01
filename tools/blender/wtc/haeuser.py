"""Einzelne Häuser der Freiberger Straße nach freien Fotos: Kopfbau des Wohnparks Elsa Fenske (Nr. 18) mit den drei hohen Bogenfenstern,
Nr. 59 (ersetzt den Baukörper aus lod2_parts), Nr. 89 mit dem Anbau der früheren Färberei, der gläserne Eckturm von Nr. 57, dazu die Geländer der Haltestelle am World Trade Center.

Grundrisse und Höhen aus LoD2, Gliederung abgezählt an Fotos auf Wikimedia Commons (2007 bis 2023).
Aufruf: python haeuser.py <Ausgabeordner>
"""
import math
import sys

import numpy as np

from wandbau import FERN, UP, Stufe, Wand, schreibe, schrift, zufall

FERN.update({
    "Fenskeputz": (0.560, 0.430, 0.265), "Lisene": (0.470, 0.345, 0.245), "Rustika": (0.105, 0.078, 0.055), "Dachziegel": (0.300, 0.075, 0.040),
    "Fensterholz": (0.085, 0.030, 0.022), "Zink": (0.230, 0.245, 0.255), "Gewaende": (0.430, 0.360, 0.255), "Graubraun": (0.235, 0.190, 0.145),
    "Altputz": (0.270, 0.255, 0.225), "Fasche": (0.520, 0.480, 0.390), "Bruchstein": (0.250, 0.190, 0.120), "Teerpappe": (0.050, 0.050, 0.052),
    "Schornstein": (0.160, 0.085, 0.060), "Rollladen": (0.430, 0.410, 0.360), "Torblau": (0.040, 0.110, 0.260), "Torrot": (0.400, 0.045, 0.035),
    "Gelaender": (0.014, 0.015, 0.017), "Cremeputz": (0.590, 0.520, 0.340), "Altstein": (0.235, 0.185, 0.130), "Hellgrau": (0.480, 0.485, 0.480), "Eckputz": (0.560, 0.560, 0.540), "Schwarz": (0.012, 0.012, 0.013),
})
OHNE = (1, 0, 0.5, 0)


def bogenfenster(w, uc, r, y0, yt, glas_z, rahmen=0.16, tief=0.30, mitte=0.26, tafel=None, putz="Fenskeputz"):
    """Rundbogenfenster. Die Öffnung in der Wand ist das Rechteck bis zum Scheitel yt, die Zwickel schließt diese Funktion"""
    st, ys = w.st, yt - r
    n = {0: 14, 1: 8, 2: 6}[st.s]
    W = np.linspace(math.pi, 0, n + 1)
    B = [(uc + r * math.cos(a), ys + r * math.sin(a)) for a in W]
    d = 0.05 if st.s == 2 else -tief
    hb = r + 0.6
    w.scheibe("Bueroglas", uc - r, uc + r, y0, ys, d, uc, hb, 2, glas_z)
    P = [(uc - r, ys)] + B[1:-1] + [(uc + r, ys)]
    st.quad("Bueroglas", [w.p(a, b, d) for a, b in P[::-1]], w.n, [(a - uc, b - ys) for a, b in P[::-1]], (1, 2 / 16.0, glas_z, hb / 8.0))
    if st.s == 2:
        return
    for (a, b), (c, e) in zip(B[:-1], B[1:]):
        st.quad(putz, [w.p(a, b), w.p(c, e), w.p(c, yt), w.p(a, yt)], w.n, [(a, b), (c, e), (c, yt), (a, yt)], OHNE)          # Zwickel
        m = np.array([uc - (a + c) / 2, ys - (b + e) / 2])
        m /= np.hypot(*m)
        st.quad("Gewaende", [w.p(c, e), w.p(a, b), w.p(a, b, -tief), w.p(c, e, -tief)], w.u * m[0] + UP * m[1], None, (0.65, 0, 0.5, 0))
    w.seite("Gewaende", uc - r, y0, ys, -tief, 0, True, (0.75, 0, 0.5, 0))
    w.seite("Gewaende", uc + r, y0, ys, -tief, 0, False, (0.75, 0, 0.5, 0))
    w.lage("Gewaende", uc - r, uc + r, y0, -tief, 0, True, (0.9, 0, 0.5, 0))
    if rahmen:                                # Gewände als vorstehendes Band
        R = r + rahmen
        A = [(uc + R * math.cos(a), ys + R * math.sin(a)) for a in W]
        for i in range(n):
            st.quad("Gewaende", [w.p(*B[i], 0.05), w.p(*B[i + 1], 0.05), w.p(*A[i + 1], 0.05), w.p(*A[i], 0.05)], w.n, None, OHNE)
            if st.s == 0:
                m = np.array([math.cos((W[i] + W[i + 1]) / 2), math.sin((W[i] + W[i + 1]) / 2)])
                st.quad("Gewaende", [w.p(*A[i], 0.05), w.p(*A[i + 1], 0.05), w.p(*A[i + 1]), w.p(*A[i])], w.u * m[0] + UP * m[1], None, OHNE)
        w.leiste("Gewaende", uc - R, uc - r, y0, ys, 0, 0.05, "l", OHNE)
        w.leiste("Gewaende", uc + r, uc + R, y0, ys, 0, 0.05, "r", OHNE)
        w.leiste("Gewaende", uc - 0.13, uc + 0.13, yt - 0.04, yt + rahmen + 0.14, 0, 0.09, "lrou", OHNE)          # Schlussstein
    z = -tief + 0.06
    if mitte:
        w.leiste("Gewaende", uc - mitte / 2, uc + mitte / 2, y0, yt - 0.02, -tief, -0.06, "lr", (0.9, 0, 0.5, 0))
    F = [(uc - r, uc - mitte / 2), (uc + mitte / 2, uc + r)] if mitte else [(uc - r, uc + r)]
    for a, b in F:
        if tafel:
            w.recht("Rotbraun", a, b, tafel[0], tafel[1], z + 0.012, OHNE)
        for x in (a + 0.035, (a + b) / 2, b - 0.035) if st.s == 0 else ((a + b) / 2,):
            o = ys + math.sqrt(max(r * r - (x - uc) ** 2, 0.0))
            w.recht("Fensterholz", x - 0.035, x + 0.035, y0, o, z, OHNE)
        k = 0
        y = y0 + 0.04
        while y < yt - 0.15:
            e = a if y < ys else max(a, uc - math.sqrt(max(r * r - (y - ys) ** 2, 0.0)))
            f = b if y < ys else min(b, uc + math.sqrt(max(r * r - (y - ys) ** 2, 0.0)))
            h = 0.045 if k % 3 == 0 else 0.022
            if st.s == 0 or k % 3 == 0:
                w.recht("Fensterholz", e, f, y - h, y + h, z + 0.004, OHNE)
            y += 0.60
            k += 1


def holzfenster(w, a, b, y0, y1, z, holz="Fensterholz", stein="Gewaende", band=0.14, tief=0.20, teile=2, kaempfer=0.68, hut=0.0, zu=None, art=0):
    """Rechteckiges Fenster mit Gewände, Kämpfer und Sohlbank. hut = Höhe der geraden Verdachung, zu = Werkstoff des geschlossenen Rollladens"""
    st = w.st
    if st.s == 2:
        if zu:
            w.recht(zu, a, b, y0, y1, 0.04, OHNE)
        else:
            w.scheibe("Bueroglas", a, b, y0, y1, 0.05, (a + b) / 2, (b - a) / 2 + 0.8, art, z)
        return
    w.leibung(stein, a, b, y0, y1, tief)
    if zu:
        w.recht(zu, a, b, y0, y1, -tief * 0.6, (0.85, 1, 0.5, 0))
    else:
        w.scheibe("Bueroglas", a, b, y0, y1, -tief + 0.015, (a + b) / 2, (b - a) / 2 + 0.8, art, z)
        t = -tief + 0.05
        for k in range(teile + 1):
            x = a + (b - a) * k / teile
            x = min(max(x, a + 0.035), b - 0.035)
            w.recht(holz, x - 0.04, x + 0.04, y0, y1, t, OHNE)
        for y in (y0 + 0.04, y0 + (y1 - y0) * kaempfer, y1 - 0.04):
            w.recht(holz, a, b, y - 0.04, y + 0.04, t + 0.004, OHNE)
    if st.s == 0:
        for x0, x1, h0, h1 in ((a - band, a, y0, y1 + band), (b, b + band, y0, y1 + band), (a, b, y1, y1 + band)):
            w.leiste(stein, x0, x1, h0, h1, 0, 0.035, "lrou", OHNE)
        w.leiste(stein, a - band - 0.06, b + band + 0.06, y0 - 0.11, y0, 0, 0.10, "lrou", OHNE)
        if hut:
            w.leiste(stein, a - band - 0.10, b + band + 0.10, y1 + band + 0.08, y1 + band + 0.08 + hut, 0, 0.15, "lrou", OHNE)
    else:
        w.recht(stein, a - band, b + band, y1, y1 + band, 0.03, OHNE)


def linie(w, *R):
    """Weiße Putzfaschen als schmale Rechteckrahmen (u0, u1, y0, y1)"""
    if w.st.s:
        return
    for a, b, c, d in R:
        for x0, x1, y0, y1 in ((a, a + 0.06, c, d), (b - 0.06, b, c, d), (a + 0.06, b - 0.06, c, c + 0.06), (a + 0.06, b - 0.06, d - 0.06, d)):
            w.recht("Weiss", x0, x1, y0, y1, 0.012, OHNE)


def rustika(w, a, b, y0, y1, links):
    """Eckquader aus dunklem Sandstein: abwechselnd lange und kurze Lagen mit tiefen Fugen"""
    st = w.st
    if st.s == 2:
        w.recht("Rustika", a, b, y0, y1, 0.03, OHNE)
        return
    n = max(2, int(round((y1 - y0) / 0.36)))
    h = (y1 - y0) / n
    for k in range(n):
        e = 0.0 if k % 2 else 0.22
        x0, x1 = (a, b - e) if links else (a + e, b)
        if st.s == 0:
            w.leiste("Rustika", x0, x1, y0 + k * h + 0.03, y0 + (k + 1) * h - 0.03, 0, 0.10, "lrou", (0.9 + 0.1 * zufall(k, 5), 0, 0.5, 0))
        else:
            w.recht("Rustika", x0, x1, y0 + k * h, y0 + (k + 1) * h, 0.07, OHNE)
    w.recht("Rustika", a, b, y0, y1, 0.015, (0.5, 0, 0.5, 0))


def lisene(w, a, b, y0, y1):
    """Gebänderte Ecklisene im Obergeschoss"""
    st = w.st
    w.leiste("Lisene", a, b, y0, y1, 0, 0.05, "lr", OHNE)
    if st.s == 0:
        y = y0 + 0.3
        while y < y1 - 0.1:
            w.recht("Lisene", a, b, y, y + 0.045, 0.053, (0.1, 0, 0.5, 0))
            y += 0.36


# ---------------------------------------------------------------- Kopfbau Elsa Fenske, Ursprung (-652, 0, 70)

EO = np.array([-652.0, 70.0])
EG, EE = 1.75, 14.45                         # Gelände, Traufe
EF, EQ = 19.6, 18.5                        # Firste von Hauptgiebel und Querbau
GURT = EG + 6.15


def eo(*p):
    return [np.array(q, float) - EO for q in p]


E2, E1, E0, E83, E82, E81, E80, E79, E78, E3 = eo((-658.41, 58.68), (-665.04, 67.75), (-662.15, 69.98), (-664.4, 73.1), (-652.3, 81.8), (-650.05, 78.86),
                                                  (-647.0, 81.0), (-640.42, 72.05), (-641.0, 71.6), (-657.92, 59.05))


def sockel_gurt(w, a=0.0, b=None):
    b = w.L if b is None else b
    w.leiste("Gewaende", a, b, EG - 1.2, EG + 0.72, 0, 0.12, "lro", (0.8, 1, 0.5, 0))
    w.leiste("Gewaende", a, b, GURT, GURT + 0.24, 0, 0.14, "lrou", OHNE)
    if w.st.s == 0:
        w.leiste("Gewaende", a, b, GURT - 0.12, GURT, 0, 0.07, "lru", OHNE)


def traufgesims(w, a=0.0, b=None):
    b = w.L if b is None else b
    w.leiste("Lisene", a, b, EE - 0.42, EE - 0.16, 0, 0.18, "lru", OHNE)
    w.leiste("Zink", a, b, EE - 0.16, EE + 0.02, 0, 0.36, "lrou", OHNE)


def giebel(w, y1, loch, fern):
    """Giebeldreieck über der ganzen Wand mit Zinkabdeckung und heller Kante. loch = [(u0, u1, y0, y1)] der Giebelfenster"""
    st, L = w.st, w.L
    hoehe = lambda u: EE + (y1 - EE) * (1 - abs(u - L / 2) / (L / 2))          # noqa: E731
    c = OHNE
    if st.s == 2 or not loch:
        st.quad("Fenskeputz", [w.p(0, EE), w.p(L, EE), w.p(L / 2, y1)], w.n, None, c)
    else:
        a, b, y0, yo = loch
        for u0, u1 in ((0, a), (b, L)):
            K = [(u0, EE), (u1, EE), (u1, hoehe(u1)), (u0, hoehe(u0))]
            K = [q for i, q in enumerate(K) if i == 0 or abs(q[0] - K[i - 1][0]) + abs(q[1] - K[i - 1][1]) > 1e-4]
            if abs(K[-1][1] - K[0][1]) < 1e-4:
                K = K[:-1]
            st.quad("Fenskeputz", [w.p(*q) for q in K], w.n, None, c)
        w.recht("Fenskeputz", a, b, EE, y0, 0, c)
        st.quad("Fenskeputz", [w.p(a, yo), w.p(b, yo), w.p(b, hoehe(b)), w.p(L / 2, y1), w.p(a, hoehe(a))], w.n, None, c)
    k = (y1 - EE) / (L / 2)
    f = math.hypot(1, k)
    for s in (-1, 1):                         # Zinkkante liegt auf dem Giebel und steht vor
        e = lambda t, v, d: w.p(L / 2 + s * (L / 2 + 0.36) * t, y1 - k * (L / 2 + 0.36) * t + v, d)          # noqa: E731
        for v0, v1, d, mat in ((0.02, 0.17, 0.26, "Zink"), (-0.20 * f, 0.02, 0.10, "Weiss")):
            P = [e(0, v0, d), e(1, v0, d), e(1, v1, d), e(0, v1, d)]
            st.quad(mat, P if s > 0 else P[::-1], w.n, None, c)
        P = [e(0, 0.17, 0.26), e(1, 0.17, 0.26), e(1, 0.17, -0.35), e(0, 0.17, -0.35)]
        st.eck("Zink", P if s > 0 else P[::-1], c)
        P = [e(0, 0.02, 0.26), e(1, 0.02, 0.26), e(1, 0.02, 0.0), e(0, 0.02, 0.0)]
        st.eck("Zink", P[::-1] if s > 0 else P, (0.6, 0, 0.5, 0))


def dachflaeche(st, P, mat="Dachziegel"):
    """Geneigte Fläche, UV laufen waagerecht und in Falllinie"""
    P = [np.asarray(p, float) for p in P]
    n = np.cross(P[1] - P[0], P[2] - P[0])
    n /= np.linalg.norm(n)
    if n[1] < 0:
        P, n = P[::-1], -n
    r = np.cross(UP, n)
    r /= np.linalg.norm(r)
    g = np.cross(n, r)
    st.quad(mat, P, n, [((q - P[0]) @ r, (q - P[0]) @ g) for q in P], (1, 1, 0.5, 0))


def elsa(st):
    # Hauptgiebel zur Kreuzung: unten drei Zwillingsfenster, darüber die hohen Bogenfenster des Saals
    w = Wand(st, E83, E82, 51000)
    M = [3.05, 7.45, 11.85]
    unten = [(m - 0.78, m + 0.78, EG + 2.75, EG + 4.85) for m in M]
    y0, yt = GURT + 0.30, EE - 0.62
    r = 0.90
    w.flaeche("Fenskeputz", EG - 1.2, EE, unten + [(m - r, m + r, y0, yt) for m in M], col=OHNE)
    for k, m in enumerate(M):
        for a, b in ((m - 0.78, m - 0.12), (m + 0.12, m + 0.78)):
            holzfenster(w, a, b, EG + 2.75, EG + 4.85, zufall(k, 7), teile=2, band=0.0001)
        if st.s < 2:
            w.leiste("Gewaende", m - 0.12, m + 0.12, EG + 2.75, EG + 4.85, -0.20, 0.02, "lr", OHNE)
            for x0, x1, h0, h1 in ((m - 0.96, m - 0.78, EG + 2.75, EG + 5.03), (m + 0.78, m + 0.96, EG + 2.75, EG + 5.03), (m - 0.78, m + 0.78, EG + 4.85, EG + 5.03)):
                w.leiste("Gewaende", x0, x1, h0, h1, 0, 0.05, "lrou", OHNE)
            w.leiste("Gewaende", m - 1.05, m + 1.05, EG + 2.62, EG + 2.75, 0, 0.12, "lrou", OHNE)
            w.leiste("Gewaende", m - 1.05, m + 1.05, EG + 5.12, EG + 5.24, 0, 0.12, "lrou", OHNE)
        bogenfenster(w, m, r, y0, yt, 0.17 + 0.3 * k, tafel=(EG + 8.55, EG + 9.35))
    linie(w, *[(m - 1.45, m + 1.45, y0 + 0.02, EE - 0.50) for m in M], *[(m - 1.45, m + 1.45, EG + 0.95, GURT - 0.2) for m in M])
    for a, b, li in ((0, 1.2, True), (w.L - 1.2, w.L, False)):
        rustika(w, a, b, EG + 0.72, GURT - 0.12, li)
        lisene(w, a, b - 0.1 if li else b, GURT + 0.24, EE - 0.42) if li else lisene(w, a + 0.1, b, GURT + 0.24, EE - 0.42)
    sockel_gurt(w)
    traufgesims(w, -0.3, w.L + 0.3)
    if st.s == 0:
        for u in (3.05, 9.6):                 # Kellerfenster
            w.recht("Gelaender", u - 0.35, u + 0.35, EG + 0.15, EG + 0.55, 0.125, OHNE)
    c = w.L / 2
    giebel(w, EF, (c - 1.05, c + 1.05, EE + 0.75, EE + 2.75), False)
    for s in (-1, 1):                         # Zwillingsfenster im Giebel
        bogenfenster(w, c + s * 0.55, 0.42, EE + 0.75, EE + 2.35, 0.1, rahmen=0.0, mitte=0.0, tief=0.2)
    if st.s < 2:
        w.recht("Fenskeputz", c - 0.13, c + 0.13, EE + 0.75, EE + 2.75, 0, OHNE)
        for a, b in ((c - 1.05, c - 0.97), (c + 0.97, c + 1.05)):
            w.recht("Fenskeputz", a, b, EE + 0.75, EE + 2.75, 0, OHNE)
        w.recht("Fenskeputz", c - 0.97, c + 0.97, EE + 2.35, EE + 2.75, 0, OHNE)
        w.leiste("Gewaende", c - 1.15, c + 1.15, EE + 0.62, EE + 0.75, 0, 0.10, "lrou", OHNE)
    # kurze Seiten des Hauptbaus und die Rücksprünge zum Querbau
    for A, B, s in ((E0, E83, 1), (E82, E81, 2), (E1, E0, 3), (E81, E80, 4)):
        w = Wand(st, A, B, 51100 + s)
        w.recht("Fenskeputz", 0, w.L, EG - 1.2, EE, 0, OHNE)
        if s < 3:
            a, b = (w.L - 1.2, w.L) if s == 1 else (0, 1.2)
            rustika(w, a, b, EG + 0.72, GURT - 0.12, s == 2)
            lisene(w, a, b, GURT + 0.24, EE - 0.42)
            linie(w, (0.25, w.L - 1.4, GURT + 0.34, EE - 0.5) if s == 1 else (1.4, w.L - 0.25, GURT + 0.34, EE - 0.5))
        else:
            a, b = (0, 1.0) if s == 3 else (w.L - 1.0, w.L)
            rustika(w, a, b, EG + 0.72, GURT - 0.12, s == 3)
            lisene(w, a, b, GURT + 0.24, EE - 0.42)
        sockel_gurt(w)
        traufgesims(w)
    # Giebelseiten des Querbaus: drei Achsen, drei Geschosse
    for A, B, s in ((E2, E1, 5), (E80, E79, 6)):
        w = Wand(st, A, B, 51100 + s)
        m0 = [2.6, w.L / 2, w.L - 2.6]
        F = [(m - 0.55, m + 0.55, a, b) for m in m0 for a, b in ((EG + 2.75, EG + 4.85), (GURT + 0.95, GURT + 3.05), (GURT + 3.95, GURT + 5.75))]
        w.flaeche("Fenskeputz", EG - 1.2, EE, F, col=OHNE)
        for k, (a, b, c0, c1) in enumerate(F):
            holzfenster(w, a, b, c0, c1, zufall(s, k), hut=0.10 if k % 3 == 1 else 0.0)
        for a, b, li in ((0, 1.0, True), (w.L - 1.0, w.L, False)):
            rustika(w, a, b, EG + 0.72, GURT - 0.12, li)
            lisene(w, a, b, GURT + 0.24, EE - 0.42)
        sockel_gurt(w)
        traufgesims(w)
        c = w.L / 2
        giebel(w, EQ, (c - 0.45, c + 0.45, EE + 1.0, EE + 2.5), False)
        holzfenster(w, c - 0.45, c + 0.45, EE + 1.0, EE + 2.5, 0.3)
    w = Wand(st, E79, E78)
    w.recht("Fenskeputz", 0, w.L, EG - 1.2, EE, 0, OHNE)
    # Dächer: Satteldach des Hauptbaus läuft in das Querdach
    y = lambda p, h: (p[0], h, p[1])          # noqa: E731
    A = (E83 + E82) / 2
    v = (E81 - E82) / np.hypot(*(E81 - E82))  # nach hinten
    q = (E82 - E83) / np.hypot(*(E82 - E83))
    k = (EF - EE) / (np.hypot(*(E82 - E83)) / 2)
    for s, c in ((-1, E83), (1, E82)):
        a = c + q * s * 0.36
        h = EE - k * 0.36 + 0.06
        dachflaeche(st, [y(a - v * 0.2, h), y(a + v * 7.2, h), y(A + v * 10.5, EF + 0.06), y(A - v * 0.2, EF + 0.06)])
    m1, m2 = (E2 + E1) / 2, (E80 + E79) / 2
    g = (m2 - m1) / np.hypot(*(m2 - m1))
    b = (E1 - E2) / np.hypot(*(E1 - E2))
    h = EE - (EQ - EE) / 5.6 * 0.36 + 0.06
    for s, c0, c1 in ((1, E1, E80), (-1, E2, E79)):
        dachflaeche(st, [y(c0 + b * s * 0.36 - g * 0.2, h), y(c1 + b * s * 0.36 + g * 0.2, h), y(m2 + g * 0.2, EQ + 0.06), y(m1 - g * 0.2, EQ + 0.06)])
    if st.s == 0:
        for A0, B0, z in ((A - v * 0.2, A + v * 10.5, EF), (m1 - g * 0.2, m2 + g * 0.2, EQ)):          # Firstziegel
            st.stab("Dachziegel", y(A0, z + 0.05), y(B0, z + 0.05), 0.12, 6)
    # Dachreiter aus dunklem Holz mit Ziegelhaube und Wetterfahne
    o = eo((-648.3, 64.0))[0]
    K = [o + 1.15 * np.array([math.cos(t), math.sin(t)]) for t in (np.arange(8) + 0.5) * math.pi / 4][::-1]
    for i in range(8):
        w = Wand(st, K[i], K[(i + 1) % 8])
        if (w.n[[0, 2]] @ ((K[i] + K[(i + 1) % 8]) / 2 - o)) < 0:
            w = Wand(st, K[(i + 1) % 8], K[i])
        w.recht("Zink", 0, w.L, 20.0, 23.0, 0, OHNE)
        if st.s < 2:
            w.recht("Fensterholz", 0, w.L, 23.0, 23.55, 0.02, OHNE)
            w.recht("Fensterholz", 0, w.L, 24.75, 25.05, 0.02, OHNE)
            st.stab("Fensterholz", y(K[i], 23.0), y(K[i], 25.0), 0.085, 5)
        else:
            w.recht("Fensterholz", 0, w.L, 23.0, 25.0, 0, (0.4, 0, 0.5, 0))
        a, b2 = o + (K[i] - o) * 1.42, o + (K[(i + 1) % 8] - o) * 1.42
        dachflaeche(st, [y(a, 25.0), y(b2, 25.0), y(o, 26.05)])
        st.eck("Fensterholz", [y(a, 24.99), y(b2, 24.99), y(o, 25.0)] if ((b2 - o)[0] * (a - o)[1] - (b2 - o)[1] * (a - o)[0]) < 0
               else [y(b2, 24.99), y(a, 24.99), y(o, 25.0)], (0.5, 0, 0.5, 0))
    if st.s == 0:
        st.flaeche("Zink", [tuple(p) for p in K], 23.02, OHNE)
        st.stab("Zink", y(o, 26.0), y(o, 27.5), 0.025, 5)
        st.eck("Zink", [(o[0], 27.15, o[1]), (o[0] + 0.5, 27.2, o[1]), (o[0] + 0.5, 27.45, o[1]), (o[0], 27.4, o[1])], OHNE)
        st.eck("Zink", [(o[0], 27.15, o[1]), (o[0] + 0.5, 27.2, o[1]), (o[0] + 0.5, 27.45, o[1]), (o[0], 27.4, o[1])][::-1], OHNE)


def elsa_koll():
    st = Stufe(0)
    U = [E2, E1, E0, E83, E82, E81, E80, E79, E78]
    for a, b in zip(U[:-1], U[1:]):
        Wand(st, a, b).recht("K", -0.1, float(np.hypot(*(b - a))) + 0.1, EG - 1.2, EE, 0.11)
    st.flaeche("K", [tuple(p) for p in U], EE)
    return st


# ---------------------------------------------------------------- Nr. 89: x entlang der Straßenseite nach Südwesten, z zur Straße, y = 0 am Gelände

H89, F89 = 10.6, 13.1                       # Traufe und First des Haupthauses über Gelände
L89, T89 = 11.2, 9.15
AX, AZ, AH, AF = 6.85, 5.0, 3.85, 4.95       # Anbau


def ziegeldach(st, x0, x1, za, zb, h, f, ueber, ort, mat="Teerpappe", dick=0.14):
    """Satteldach mit First entlang x. za, zb = Traufkanten (hinten, vorn), ueber = Dachüberstand, ort = Überstand an den Giebeln"""
    m = (za + zb) / 2
    k = (f - h) / ((zb - za) / 2)
    for s, z in ((1, zb), (-1, za)):
        y = h - k * ueber
        z2 = z + s * ueber
        P = [(x0 - ort, y + dick, z2), (x1 + ort, y + dick, z2), (x1 + ort, f + dick, m), (x0 - ort, f + dick, m)]
        dachflaeche(st, P, mat)
        Q = [(a, b - dick, c) for a, b, c in P]
        st.eck("Fensterholz", Q[::-1] if s > 0 else Q, (0.5, 0, 0.5, 0))
        w = Wand(st, (x0 - ort, z2), (x1 + ort, z2)) if s > 0 else Wand(st, (x1 + ort, z2), (x0 - ort, z2))
        w.recht("Zink", 0, w.L, y, y + dick, 0, OHNE)
        if st.s == 0:
            w.leiste("Zink", 0, w.L, y + 0.01, y + dick, 0, 0.13, "lrou", OHNE)
        for x, v in ((x0 - ort, -1), (x1 + ort, 1)):          # helle Blechkante am Ortgang
            R = [(x, y, z2), (x, f, m), (x, f + dick + 0.05, m), (x, y + dick + 0.05, z2)]
            n = np.cross(np.subtract(R[1], R[0]), np.subtract(R[2], R[0]))
            st.eck("Zink", R if n[0] * v > 0 else R[::-1], OHNE)


def nr89(st):
    L, T = L89, T89
    V = Wand(st, (0, 0), (L, 0), 8900)
    N = Wand(st, (0, -T), (0, 0), 8901)
    S = Wand(st, (L, 0), (L, -T), 8902)
    R = Wand(st, (L, -T), (0, -T), 8903)
    og = [(4.35, 6.25, 0.10), (7.75, 9.35, 0.0)]          # Obergeschosse: Brüstung, Sturz, Verdachung
    fV = [(x - 0.5, x + 0.5, a, b) for x in (2.1, 4.3, 6.4, 9.75) for a, b, _ in og] + [(9.2, 10.2, 1.05, 2.85)]
    fN = [(x - 0.5, x + 0.5, a, b) for x in (3.4, 6.1) for a, b in ((1.05, 2.85), og[0][:2], og[1][:2])]
    fR = [(x - 0.5, x + 0.5, a, b) for x in (1.9, 4.4, 6.9, 9.4) for a, b, _ in og]
    for w, F in ((V, fV), (N, fN), (S, fN), (R, fR)):
        w.flaeche("Graubraun", 0.9, H89, F, col=OHNE)
        w.leiste("Altputz", 0, w.L, -0.9, 0.9, 0, 0.05, "lro", (0.55, 0, 0.5, 0))
        for k, (a, b, c, d) in enumerate(F):
            zu = "Rollladen" if zufall(w.seed, k) > 0.72 else None
            holzfenster(w, a, b, c, d, zufall(w.seed, k, 3), "Weiss", "Fasche", teile=2, kaempfer=0.70, hut=0.09 if 4 < c < 5 else 0.0, zu=zu)
    for w in (N, S):                          # Giebel mit zwei kleinen Bogenfenstern
        m = T / 2
        yo = F89 - 0.1
        if st.s == 2:
            st.quad("Graubraun", [w.p(0, H89), w.p(T, H89), w.p(m, yo)], w.n, None, OHNE)
            continue
        k = (yo - H89) / m
        f = [(m - 0.62, m - 0.22), (m + 0.22, m + 0.62)]
        a, b = H89 - 0.02, H89 + 0.78
        X = [0.0] + [x for q in f for x in q] + [T]
        o = lambda x: yo - k * abs(x - m)          # noqa: E731
        for i in range(5):
            x0, x1 = X[i], X[i + 1]
            u = b if i in (1, 3) else H89
            K = [(x0, min(u, o(x0))), (x1, min(u, o(x1))), (x1, o(x1))] + ([(m, yo)] if i == 2 else []) + [(x0, o(x0))]
            K = [q for j, q in enumerate(K) if abs(q[0] - K[j - 1][0]) + abs(q[1] - K[j - 1][1]) > 1e-4]
            st.quad("Graubraun", [w.p(*q) for q in K], w.n, None, OHNE)
        for x0, x1 in f:
            bogenfenster(w, (x0 + x1) / 2, 0.2, a + 0.02, b, 0.2, rahmen=0.0, mitte=0.0, tief=0.15, putz="Graubraun")
    ziegeldach(st, 0, L, -T, 0, H89, F89, 0.55, 0.5)
    # runder Ziegelschornstein auf dem First
    P = [(3.9 + 0.40 * math.cos(t), -T / 2 + 0.40 * math.sin(t)) for t in np.arange(8 if st.s else 12) * 2 * math.pi / (8 if st.s else 12)]
    for (a, b), r0 in zip(((F89 - 0.3, F89 + 1.0), (F89 + 1.0, F89 + 1.16), (F89 + 1.16, F89 + 1.35)), (1.0, 1.14, 1.02)):
        K = [((x - 3.9) * r0 + 3.9, (z + T / 2) * r0 - T / 2) for x, z in P]
        for i in range(len(K)):
            p, q = K[(i + 1) % len(K)], K[i]
            Wand(st, p, q).recht("Schornstein", 0, math.dist(p, q), a, b)
        st.flaeche("Schornstein", K, b, (0.6, 0, 0.5, 0))
    # Anbau der früheren Färberei: Giebel zur Straße, Rollläden zu
    v = Wand(st, (0, AZ), (AX, AZ), 8910)
    l, r = Wand(st, (0, 0), (0, AZ), 8911), Wand(st, (AX, AZ), (AX, 0), 8912)
    F = [(1.50, 2.62, 0.95, 2.65), (3.60, 4.55, 0.12, 2.62), (5.20, 6.20, 0.95, 2.65)]
    v.flaeche("Altputz", 0.80, AH, F, col=OHNE)
    v.leiste("Altputz", 0, F[1][0] - 0.16, -0.9, 0.80, 0, 0.04, "lro", (0.45, 0, 0.5, 0))
    v.recht("Altputz", F[1][0], F[1][1], -0.9, 0.12, 0, (0.45, 0, 0.5, 0))
    for a, b in ((F[1][0] - 0.16, F[1][0]), (F[1][1], F[1][1] + 0.16)):          # Wand neben der Tür, dort endet der vorstehende Sockel an der Fasche
        v.recht("Altputz", a, b, -0.9, 0.80, 0, (0.6, 0, 0.5, 0))
    v.leiste("Altputz", F[1][1] + 0.16, AX, -0.9, 0.80, 0, 0.04, "lro", (0.45, 0, 0.5, 0))
    v.leiste("Gewaende", F[1][0] - 0.25, F[1][1] + 0.25, -0.5, 0.11, 0, 0.42, "lro", (0.9, 0, 0.5, 0))
    for a, b, c, d in F:
        holzfenster(v, a, b, c, d, 0.5, "Weiss", "Fasche", zu="Rollladen", band=0.16)
    st.quad("Altputz", [v.p(0, AH), v.p(AX, AH), v.p(AX / 2, AF)], v.n, None, OHNE)
    for w in (l, r):
        w.recht("Altputz", 0, AZ, -0.9, AH + 0.25, 0, OHNE)
    m = AX / 2
    k = (AF - AH) / m
    for s in (-1, 1):                         # Dach mit First quer zur Straße
        x, h = m + s * (m + 0.42), AH - k * 0.42
        P = [(x, h + 0.12, AZ + 0.45), (x, h + 0.12, -0.02), (m, AF + 0.12, -0.02), (m, AF + 0.12, AZ + 0.45)]
        dachflaeche(st, P, "Teerpappe")
        Q = [(a, b - 0.12, c) for a, b, c in P]
        st.eck("Fensterholz", Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] < 0 else Q[::-1], (0.5, 0, 0.5, 0))
        e = [(x, h - 0.02, AZ + 0.46), (m, AF - 0.02, AZ + 0.46), (m, AF + 0.19, AZ + 0.46), (x, h + 0.19, AZ + 0.46)]
        st.quad("Hellgrau", e if s < 0 else e[::-1], np.array([0, 0, 1.0]), None, OHNE)
        w = Wand(st, (x, -0.02), (x, AZ + 0.45)) if s < 0 else Wand(st, (x, AZ + 0.45), (x, -0.02))
        w.recht("Zink", 0, w.L, h, h + 0.12, 0, OHNE)
    if st.s < 2:                              # Schild ohne Firmennamen in der alten Form
        S0 = [(1.35, 2.98), (5.5, 2.98), (5.5, 3.48), (AX / 2, 4.30), (1.35, 3.48)]
        st.quad("Weiss", [v.p(*q, 0.10) for q in S0], v.n, None, OHNE)
        for i in range(5):
            a, b = S0[i], S0[(i + 1) % 5]
            P = [v.p(*a, 0.10), v.p(*a, 0.0), v.p(*b, 0.0), v.p(*b, 0.10)]
            n = np.cross(P[1] - P[0], P[2] - P[0])
            c = v.p((a[0] + b[0]) / 2 - AX / 2, (a[1] + b[1]) / 2 - 3.5) - v.p(0, 0)
            st.eck("Rahmen", P if n @ c > 0 else P[::-1], OHNE)
    if st.s == 0:
        schrift(st, "Torrot", lambda x, h: (v.p(1.62 + x * 1.12, 3.10 + h, 0.106), v.n), "FÄRBEREI & REINIGUNG", 0.27)
        for x, y0, y1, z in ((8.35, 0.0, H89 - 0.25, 0.10), (AX + 0.08, 0.0, AH, AZ - 0.35)):          # Fallrohre
            st.stab("Zink", (x, y0, z), (x, y1, z), 0.05, 6)
        st.stab("Zink", (8.35, H89 - 0.25, 0.10), (8.35, H89 - 0.06, 0.55), 0.05, 6)
    # Blechtor und Mauer zur Straße
    g0, g1, zm = -3.3, -0.05, AZ - 0.1
    for a, b in ((g0, (g0 + g1) / 2 - 0.02), ((g0 + g1) / 2 + 0.02, g1)):
        for w in (Wand(st, (a, zm), (b, zm)), Wand(st, (b, zm), (a, zm))):
            w.recht("Hellgrau", 0, w.L, 0.55, 1.75, 0.01, OHNE)
            w.recht("Torrot", 0, w.L, 0.10, 0.50, 0.01, (0.55, 0, 0.5, 0))
            if st.s < 2:
                for y in (0.08, 0.50, 1.72):
                    w.leiste("Torrot" if y < 0.6 else "Torblau", 0, w.L, y, y + 0.06, 0, 0.035, "ou", OHNE)
                n = 8 if st.s == 0 else 2
                for i in range(n + 1):
                    u = min(max(w.L * i / n, 0.03), w.L - 0.03)
                    w.leiste("Torblau", u - 0.025, u + 0.025, 0.50, 1.78, 0, 0.03, "lr", OHNE)
    st.kasten("Bruchstein", -3.85, g0, -0.9, 2.05, zm - 0.28, zm + 0.28)
    st.kasten("Gewaende", -3.90, g0 + 0.05, 2.05, 2.17, zm - 0.33, zm + 0.33, OHNE, True)
    st.kasten("Bruchstein", -12.8, -3.85, -0.9, 1.80, zm - 0.18, zm + 0.18)
    st.kasten("Gewaende", -12.8, -3.85, 1.80, 1.90, zm - 0.24, zm + 0.24, OHNE, True)
    if st.s < 2:                              # Lebensbaumhecke hinter der Mauer
        n = 12 if st.s == 0 else 5
        for i in range(n):
            x0, x1 = -12.6 + 8.4 * i / n, -12.6 + 8.4 * (i + 1) / n
            h = 2.45 + 0.35 * zufall(i, 9)
            d = 0.10 * zufall(i, 4)
            st.kasten("Laub", x0, x1, 0.0, h, zm - 1.25 - d, zm - 0.35 + d, (0.85, 0, 0.5, 0))


def nr89_koll():
    st = Stufe(0)
    st.kasten("K", 0, L89, -0.9, H89, -T89, 0)
    st.kasten("K", 0, AX, -0.9, AH, 0, AZ)
    st.kasten("K", 3.35, 4.8, -0.9, 0.12, AZ, AZ + 0.42)
    st.kasten("K", -3.85, 0, -0.9, 2.0, AZ - 0.28, AZ + 0.08)
    st.kasten("K", -12.8, -3.85, -0.9, 1.9, AZ - 1.3, AZ + 0.1)
    return st


# ---------------------------------------------------------------- Nr. 57: gläserner Eckturm, x entlang der Freiberger Straße nach Südwesten, y = 0 am Gelände

def eck57(st):
    t, v = 3.25, 0.32
    oben = 20.6
    A, B, C = (-v, -t), (-v, v), (t, v)
    seiten = [Wand(st, A, B, 5700), Wand(st, B, C, 5701)]
    zu = [Wand(st, (t, v), (t, -t), 5702), Wand(st, (t, -t), (-v, -t), 5703)]
    for w in seiten:
        m = w.L / 2
        F = [(m - 1.12, m + 1.12, 4.75 + 3.05 * k, 7.15 + 3.05 * k) for k in range(5)]
        w.flaeche("Eckputz", 3.75, oben, F, col=OHNE)
        w.flaeche("Sandstein", -0.8, 3.75, [(m - 1.15, m + 1.15, 0.35, 3.0)])
        w.leiste("Gewaende", 0, w.L, 3.65, 3.80, 0, 0.06, "lrou", OHNE)
        for k, (a, b, c, d) in enumerate(F):
            holzfenster(w, a, b, c, d, zufall(w.seed, k), "Weiss", "Eckputz", band=0.02, teile=3, kaempfer=0.70, tief=0.12)
        holzfenster(w, m - 1.15, m + 1.15, 0.35, 3.0, 0.8, "Rahmen", "Sandstein", band=0.02, teile=2, kaempfer=0.80, art=1)
    for w in zu:
        w.recht("Eckputz", 0, w.L, 14.0, oben, 0, OHNE)
        if st.s < 2:
            w.recht("Eckputz", 0, 0.40, -0.8, 14.0, 0, OHNE)
            w.recht("Eckputz", w.L - 0.40, w.L, -0.8, 14.0, 0, OHNE)
    st.kasten("Zink", -v - 0.55, t + 0.35, oben, oben + 0.16, -t - 0.35, v + 0.55, OHNE, True)
    K = [(-v - 0.5, -t - 0.3), (-v - 0.5, v + 0.5), (t + 0.3, v + 0.5), (t + 0.3, -t - 0.3)]
    s = ((t - v) / 2, oben + 0.95, (v - t) / 2)
    for i in range(4):
        a, b = K[i], K[(i + 1) % 4]
        dachflaeche(st, [(a[0], oben + 0.16, a[1]), (b[0], oben + 0.16, b[1]), s], "Zink")


def eck57_koll():
    st = Stufe(0)
    st.kasten("K", -0.32, 3.25, -0.8, 20.6, -3.25, 0.32)
    return st


# ---------------------------------------------------------------- Nr. 59: x entlang der Freiberger Straße nach Westen, z zur Straße, y = 0 am Gelände
# Das Haus liegt auf der Kachelgrenze: In city.json steht es nicht, FacadeParts ergänzt es beim Laden aus lod2_parts/410_5654.json. Dieses Modell
# tritt an dessen Stelle (DESNATPU1000Dtv8). Grundriss und First aus LoD2, Gliederung nach den Fotos: sieben Achsen, zwei Balkone in der Mitte,
# Mansarde mit vier Gaubenfenstern. Die Höhen hier sind an den Fotos abgegriffen, hoch59() streckt sie auf den vermessenen First

B59, T59 = 14.94, 13.3
WAND59, KNICK59, FIRST59 = 15.6, 18.1, 21.7
GEMESSEN59 = 23.0
ACHSE59 = [B59 * (i + 0.5) / 7 for i in range(7)]


def hoch59(st):
    """Alles über dem Gelände auf die vermessene Firsthöhe strecken"""
    k = GEMESSEN59 / FIRST59
    for l in st.n.teile.values():
        for i, (P, n, u, c) in enumerate(l):
            P = np.array(P, float)
            P[..., 1] = np.where(P[..., 1] > 0, P[..., 1] * k, P[..., 1])
            l[i] = (P, n, u, c)


def haus59(st):
    w = Wand(st, (0, 0), (B59, 0), 5900)
    hof = Wand(st, (B59, -T59), (0, -T59), 5901)
    tuer = (6.92, 8.02, 0.18, 3.05)
    bogen = [(4.30, 1.18, 0.35), (10.64, 1.08, 0.35)]
    rand = [(0.72, 1.72, 1.25, 3.20), (B59 - 1.72, B59 - 0.72, 1.25, 3.20)]
    geschosse = [(4.95, 7.10, 0.12), (8.60, 10.75, 0.12), (12.35, 14.05, 0.0)]
    F = [(x - 0.53, x + 0.53, a - (0.55 if i == 3 and k < 2 else 0.0), b, h) for k, (a, b, h) in enumerate(geschosse) for i, x in enumerate(ACHSE59)]
    w.flaeche("Cremeputz", 0.55, WAND59, [f[:4] for f in F] + rand + [(tuer[0], tuer[1], 0.55, tuer[3])] + [(m - r, m + r, 0.55, 3.35) for m, r, _ in bogen], col=OHNE)
    u = 0.0                                   # Sockel, von Türen und Ladenbogen unterbrochen
    for a, b in ((bogen[0][0] - 1.18, bogen[0][0] + 1.18), (tuer[0] - 0.20, tuer[1] + 0.20), (bogen[1][0] - 1.08, bogen[1][0] + 1.08), (B59, B59)):
        w.leiste("Altputz", u, a, -0.8, 0.55, -0.03, 0.05, "lro", (0.7, 0, 0.5, 0))
        if b > a:
            w.recht("Altputz", a, b, -0.8, 0.55 if abs(a - tuer[0]) > 0.3 else 0.18, -0.02, (0.6, 0, 0.5, 0))
        u = b
    for k, (a, b, c, d) in enumerate(rand):
        holzfenster(w, a, b, c, d, zufall(59, k), "Weiss", "Altstein", kaempfer=0.72)
    for m, r, _ in bogen:                     # Ladenbögen, der rechte ist mit Rollladen verschlossen
        bogenfenster(w, m, r, 0.56, 3.35, 0.35 if m < 7 else 0.8, rahmen=0.20, mitte=0.0, tief=0.28, putz="Cremeputz")
        if m > 7:
            w.recht("Rollladen", m - r, m + r, 0.56, 2.30, -0.20 if st.s < 2 else 0.07, (0.85, 1, 0.5, 0))
        elif st.s < 2:
            w.recht("Weiss", m - r, m + r, 2.10, 2.22, -0.20, OHNE)
            w.recht("Weiss", m + 0.38, m + 0.46, 0.56, 2.10, -0.20, OHNE)
    w.leibung("Altstein", tuer[0], tuer[1], tuer[2], tuer[3], 0.35)
    w.recht("Fensterholz", tuer[0], tuer[1], tuer[2], 2.45, -0.34 if st.s < 2 else 0.03, (0.7, 0, 0.5, 0))
    w.scheibe("Bueroglas", tuer[0], tuer[1], 2.52, tuer[3], -0.34 if st.s < 2 else 0.03, 7.47, 1.3, 2, 0.15)
    if st.s < 2:
        w.recht("Fensterholz", tuer[0], tuer[1], 2.45, 2.52, -0.33, OHNE)
        for a, b in ((tuer[0] - 0.20, tuer[0]), (tuer[1], tuer[1] + 0.20)):
            w.leiste("Altstein", a, b, 0.0, 3.25, 0, 0.07, "lro", OHNE)
        w.leiste("Altstein", tuer[0], tuer[1], 3.05, 3.25, 0, 0.07, "u", OHNE)
        w.leiste("Altstein", tuer[0] - 0.1, tuer[1] + 0.1, -0.5, 0.17, 0, 0.32, "lro", OHNE)
    # Gesimse: über dem Erdgeschoss, unter dem dritten Obergeschoss, Hauptgesims mit Fries
    for y0, y1, d in ((3.98, 4.20, 0.16), (12.00, 12.22, 0.14), (14.62, 14.86, 0.20)):
        w.leiste("Altstein", 0, B59, y0, y1, 0, d, "lrou", OHNE)
        if st.s == 0:
            w.leiste("Altstein", 0, B59, y0 - 0.12, y0, 0, d * 0.5, "lru", OHNE)
    w.leiste("Zink", 0, B59, WAND59 - 0.14, WAND59, 0, 0.34, "lrou", OHNE)
    for k, (a, b, c, d, hut) in enumerate(F):
        holzfenster(w, a, b, c, d, zufall(5900, k), "Weiss", "Altstein", band=0.17, kaempfer=0.72, hut=hut)
    for y in (4.34, 7.99):                    # Balkone auf Steinkonsolen mit schmiedeeisernem Geländer
        x0, x1, t = 5.80, 9.14, 1.05
        w.leiste("Altstein", x0, x1, y - 0.24, y, 0, t, "lrou", OHNE)
        for a in (x0 + 0.35, x1 - 0.67):
            w.leiste("Altstein", a, a + 0.32, y - 0.52, y - 0.24, 0, 0.80, "lru", OHNE)
            w.leiste("Altstein", a, a + 0.32, y - 0.95, y - 0.52, 0, 0.42, "lru", OHNE)
        if st.s == 2:
            continue
        for h in (0.06, 0.93):
            w.leiste("Gelaender", x0 + 0.05, x1 - 0.05, y + h, y + h + 0.05, t - 0.10, t - 0.05, "lrou", OHNE)
            for a in (x0 + 0.05, x1 - 0.10):
                w.leiste("Gelaender", a, a + 0.05, y + h, y + h + 0.05, 0, t - 0.10, "lrou", OHNE)
        n = 26 if st.s == 0 else 9
        for i in range(n + 1):
            x = x0 + 0.06 + (x1 - x0 - 0.15) * i / n
            w.leiste("Gelaender", x, x + 0.022, y, y + 0.93, t - 0.09, t - 0.06, "lr", OHNE)
        for i in range(8 if st.s == 0 else 3):
            z = (t - 0.1) * i / (8 if st.s == 0 else 3)
            for x in (x0 + 0.06, x1 - 0.09):
                w.leiste("Gelaender", x, x + 0.022, y, y + 0.93, z, z + 0.025, "lr", OHNE)
    # Hofseite
    G = [(x - 0.5, x + 0.5, a, b) for x in ACHSE59[::2] for a, b in ((1.3, 3.0), (5.0, 6.9), (8.6, 10.5), (12.3, 14.0))]
    hof.flaeche("Cremeputz", -0.8, WAND59, G, col=OHNE)
    for k, (a, b, c, d) in enumerate(G):
        holzfenster(hof, a, b, c, d, zufall(5901, k), "Weiss", "Cremeputz", band=0.02)
    # Brandwände bis unter das Dach
    e = 1.0
    prof = [(0, -0.8), (0, WAND59), (-e, KNICK59), (-T59 / 2, FIRST59), (-T59 + e, KNICK59), (-T59, WAND59), (-T59, -0.8)]
    for x, v in ((0, -1), (B59, 1)):
        for P in ([prof[0], prof[1], prof[5], prof[6]], [prof[1], prof[2], prof[4], prof[5]], [prof[2], prof[3], prof[4]]):
            Q = [(x, y, z) for z, y in P]
            n = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
            st.eck("Graubraun", Q if n[0] * v > 0 else Q[::-1], OHNE)
    # Mansarde mit Gauben über der ersten, dritten und vierten, sechsten Achse
    for z0, z1, zf in ((0.30, -e, -T59 / 2), (-T59 - 0.30, -T59 + e, -T59 / 2)):
        dachflaeche(st, [(0, WAND59, z0), (B59, WAND59, z0), (B59, KNICK59, z1), (0, KNICK59, z1)])
        dachflaeche(st, [(0, KNICK59, z1), (B59, KNICK59, z1), (B59, FIRST59, zf), (0, FIRST59, zf)], "Teerpappe")
    w.lage("Altstein", 0, B59, WAND59 - 0.01, 0, 0.30, False, (0.5, 0, 0.5, 0))
    hof.leiste("Zink", 0, B59, WAND59 - 0.12, WAND59 + 0.02, 0, 0.34, "lrou", OHNE)
    w.leiste("Zink", 0, B59, KNICK59 - 0.04, KNICK59 + 0.10, -e, -e + 0.16, "lrou", OHNE)
    for x0, x1, teile in ((ACHSE59[1] - 0.62, ACHSE59[1] + 0.62, 1), (ACHSE59[3] - 0.95, ACHSE59[3] + 1.25, 2), (ACHSE59[5] - 0.42, ACHSE59[5] + 0.82, 1)):
        g = Wand(st, (x0, -0.12), (x1, -0.12), int(5950 + x0))
        b = (x1 - x0) / teile
        f = [(b * i + 0.14, b * (i + 1) - 0.14, 16.25, 17.90) for i in range(teile)]
        g.flaeche("Altstein", WAND59 + 0.02, 18.10, f, col=OHNE)
        for k, q in enumerate(f):
            holzfenster(g, *q, zufall(5950, k, int(x0)), "Weiss", "Altstein", band=0.0001, tief=0.12)
        for u, re in ((0.0, False), (x1 - x0, True)):
            g.seite("Zink", u, WAND59 + 0.3, 18.10, -1.05, 0, re, (0.7, 0, 0.5, 0))
        g.leiste("Zink", -0.12, x1 - x0 + 0.12, 18.10, 18.24, -1.6, 0.16, "lrou", OHNE)
    for x in (0.9, B59 - 1.3):                # Schornsteine an den Brandwänden
        st.kasten("Schornstein", x, x + 0.55, FIRST59 - 0.6, FIRST59 + 0.9, -T59 / 2 - 0.45, -T59 / 2 + 0.45)
    if st.s == 0:
        for x in (0.16, B59 - 0.16):
            st.stab("Zink", (x, 0.0, 0.12), (x, WAND59 - 0.1, 0.12), 0.055, 6)
    hoch59(st)


def haus59_koll():
    st = Stufe(0)
    st.kasten("K", 0, B59, -0.8, WAND59, -T59, 0)
    for y in (4.34, 7.99):
        st.kasten("K", 5.80, 9.14, y - 0.24, y + 0.9, 0, 1.05, boden=True)
    hoch59(st)
    return st


# ---------------------------------------------------------------- Haltestelle S-Bf. Freiberger Straße vor dem World Trade Center: Geländer hinter den Steigen
# x entlang der Gleise nach Westen ab (-589.68, 78.98), z nach Norden. y folgt dem Gelände. Die Geländer stehen hinter den Baumreihen am Rand der Fahrbahnen

STEIG = [(lambda x: 2.85 + 0.012 * x, [1.03, 1.07, 1.20, 1.31, 1.37, 1.43, 1.50, 1.57, 1.62, 1.66]),
         (lambda x: -7.14, [1.2, 1.25, 1.35, 1.44, 1.5, 1.56, 1.62, 1.68, 1.72, 1.76])]


def steig(st):
    for z, H in STEIG:
        h = lambda x: float(np.interp(x, np.arange(10) * 6.0, H))          # noqa: E731
        n = 17
        for i in range(n):
            a, b = 7.0 + 2.45 * i, 7.0 + 2.45 * (i + 1)
            ya, yb = h(a), h(b)
            for v in (1, -1):
                p, q = (a, b) if v > 0 else (b, a)
                w = Wand(st, (p, z(p)), (q, z(q)))
                y0, y1 = (ya, yb) if v > 0 else (yb, ya)
                f = lambda u0, u1, o0, o1, d, mat: st.quad(mat, [w.p(u0, y0 + (y1 - y0) * u0 / w.L + o0, d), w.p(u1, y0 + (y1 - y0) * u1 / w.L + o0, d),          # noqa: E731
                                                                w.p(u1, y0 + (y1 - y0) * u1 / w.L + o1, d), w.p(u0, y0 + (y1 - y0) * u0 / w.L + o1, d)], w.n, None, OHNE)
                f(0.10, w.L - 0.10, 0.16, 0.92, 0.012, "Hellgrau")
                if st.s < 2:
                    f(0.05, w.L - 0.05, 0.92, 0.97, 0.02, "Gelaender")
                    f(0.05, w.L - 0.05, 0.11, 0.16, 0.02, "Gelaender")
            if st.s < 2:
                st.stab("Gelaender", (a, ya + 1.08, z(a)), (b, yb + 1.08, z(b)), 0.030, 6 if st.s == 0 else 4)
                st.kasten("Gelaender", a - 0.035, a + 0.035, ya - 0.3, ya + 1.08, z(a) - 0.035, z(a) + 0.035, OHNE)
        if st.s < 2:
            e = 7.0 + 2.45 * n
            st.kasten("Gelaender", e - 0.035, e + 0.035, h(e) - 0.3, h(e) + 1.08, z(e) - 0.035, z(e) + 0.035, OHNE)


def steig_koll():
    st = Stufe(0)
    for z, H in STEIG:
        for a, b in ((7.0, 27.0), (27.0, 48.65)):
            m = z((a + b) / 2)
            st.kasten("K", a, b, 0.7, 2.75, m - 0.13, m + 0.13)
    return st


BAUTEN = {"elsa": (elsa, elsa_koll), "nr89": (nr89, nr89_koll), "eck57": (eck57, eck57_koll), "haus59": (haus59, haus59_koll), "steig": (steig, steig_koll)}


def main(ziel, nur=None):
    for name, (bau, koll) in BAUTEN.items():
        if nur and name not in nur:
            continue
        knoten = {}
        for i, s in enumerate(("nah", "mittel", "fern")):
            st = Stufe(i)
            bau(st)
            knoten["x_" + s] = st.n
        k = koll().n
        k.teile = {"K": [q for l in k.teile.values() for q in l]}
        knoten["x_kollision"] = k
        schreibe("%s/%s.glb" % (ziel, name), knoten)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
