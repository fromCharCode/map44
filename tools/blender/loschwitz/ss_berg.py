"""Bergstation der Standseilbahn am Weißen Hirsch: Empfangshaus aus rotem Klinker mit Fachwerkgiebeln und Dachreiter, dahinter die Bahnsteighalle.

Aufruf: python ss_berg.py. Grundriss aus LoD2, Höhen aus DOM1 (First 110,3 m, Traufe 106,6 m), Fassade nach Fotos von 2022 und 2024.
"""
import os

import numpy as np

from bau import Rahmen, UP, bogen, eck, dreh, fenster, gelaender, leibung, leuchten, schrift, st, umlauf, wand, zwischen
from lib import Netz, eins, kasten_profil, schreibe, v
from sb_tal import kranz, laengsmauer, streifen, winkel
from ss_achse import ZIEL, boden, lage, so
from ss_strecke import schraegmauer
from haus import balken, dachflaeche, eckquader, feldrahmen, fries

FB = 102.55                                     # Fußboden
FIRST, STEIL, UEBER = 110.30, 0.97, 0.80
XZ = lambda t, q: winkel(t, q, 0)[[0, 2]]          # noqa: E731
# Ecken im Uhrzeigersinn von oben, von außen links nach rechts gezählt: vorn links (bergseitig), vorn rechts, hinten rechts, hinten links
E_ = [XZ(555.6, -14.8), XZ(545.0, -9.9), XZ(547.5, -4.4), XZ(558.2, -9.3)]
VORN, L = zwischen(E_[0], E_[1])
TIEF = float(np.hypot(*(E_[2] - E_[1])))
WAND = FIRST - STEIL * TIEF / 2                 # Mauerkrone
SOCKEL = FB - 0.05
R0, R1, RV = 0.95, 7.35, 0.35                   # Mittelrisalit: von, bis, Vorsprung
RS, RF = 0.50, 108.45                           # Giebelneigung und First des Risalits


def ziegel(x, y):
    return st(0.30 + 0.25 * np.clip((SOCKEL + 1.0 - y), 0, 1))


def oeffnung(n, R, o, stufe, i, tuer=False):
    if stufe == 2:
        l = [(o["oben"][-1][0], o["yb"])] + o["oben"][::-1] + [(o["oben"][0][0], o["yb"])]
        n.vieleck("Braunrot" if tuer else "GlasGardine", [R.p(x, y, -0.02) for x, y in l], (1, 0, 0.3, 1), None, R.a)
        return
    leibung(n, "Werkstein", R, o, 0.24)
    kranz(n, R, o, 0.22, 0.05, stufe)
    x0, x1, yk = o["oben"][0][0], o["oben"][-1][0], o["oben"][0][1]
    for x, s in ((x0, -1), (x1, 1)):
        n.quader("Werkstein", R.p(x + s * 0.11, (o["yb"] + yk) / 2, 0.0), (0.22, yk - o["yb"], 0.10), R.u, UP, st(0.32, 0.0), ohne=("+y", "-y"))
    fenster(n, R, o, 0.20, "Fensterbraun", "GlasGardine" if not tuer else "GlasHaus", (0.5,), (yk,), br=0.07, spr=0.05, stufe=stufe, licht=0.15 + 0.13 * i)
    if tuer:
        m = (x0 + x1) / 2
        for s in (-1, 1):
            b = (x1 - x0) / 2 - 0.06
            n.quader("Fensterbraun", R.p(m + s * (b / 2 + 0.02), o["yb"] + 0.50, 0.17), (b, 1.0, 0.06), R.u, UP, st(0.3, 0.0))
            for x in (m + s * 0.09, m + s * (b - 0.05)):
                n.quader("Fensterbraun", R.p(x, (o["yb"] + yk) / 2, 0.17), (0.11, yk - o["yb"], 0.06), R.u, UP, st(0.3, 0.0))
    else:
        n.quader("Werkstein", R.p((x0 + x1) / 2, o["yb"] - 0.07, -0.05), (x1 - x0 + 0.6, 0.14, 0.24), R.u, UP, st(0.45, 0.0))


def giebel(n, R, x0, x1, yb, spitze, neig, stufe):
    """Fachwerk im Giebeldreieck"""
    if stufe == 2:
        return
    m = (x0 + x1) / 2
    h = lambda x: spitze - neig * abs(x - m) - 0.12          # noqa: E731
    balken(n, R, (x0 + 0.1, yb), (x1 - 0.1, yb))
    for s in (-1, 1):
        balken(n, R, (m + s * (x1 - x0) / 2 * 0.98, h(m + s * (x1 - x0) / 2 * 0.98)), (m, h(m)), 0.18)
    ym = (yb + spitze) / 2
    w = (spitze - ym - 0.12) / neig
    balken(n, R, (m - w, ym), (m + w, ym))
    for f in (-0.55, -0.2, 0.2, 0.55):
        x = m + f * (x1 - x0) / 2
        balken(n, R, (x, yb), (x, h(x)))
    for s in (-1, 1):
        balken(n, R, (m + s * 0.55 * (x1 - x0) / 2, yb), (m + s * 0.24 * (x1 - x0) / 2, ym))
    if stufe == 0:
        q = 0.2 * (x1 - x0) / 2
        feldrahmen(n, R, m - q + 0.14, m + q - 0.14, yb + 0.16, ym - 0.16)
        for s in (-1, 1):
            a, b = m + s * (q + 0.14), m + s * (0.55 * (x1 - x0) / 2 - 0.14)
            feldrahmen(n, R, min(a, b), max(a, b), yb + 0.16, min(ym, h(m + s * 0.55 * (x1 - x0) / 2)) - 0.16)


def haus(n, stufe):
    B = 10 if stufe == 0 else 6 if stufe == 1 else 4
    H = TIEF / 2
    yu = min(boden(t, q) for t, q in ((555.6, -14.8), (545, -9.9), (547.5, -4.9), (550, -13))) - 0.9
    wb = WAND - 0.95                             # Unterkante des Fachwerkbands
    # Sockel aus Sandstein
    umlauf(n, "Bruchstein", E_, [(0.06, yu), (0.06, SOCKEL - 0.18)], st(0.55))
    umlauf(n, "Werkstein", E_, [(0.06, SOCKEL - 0.18), (0.10, SOCKEL - 0.14), (0.10, SOCKEL - 0.02), (0.0, SOCKEL + 0.04)], st(0.5, 0.0))
    # Vorderfront neben dem Risalit
    f1 = bogen(9.55, 1.15, FB + 2.05, FB + 0.85, None, B)
    wand(n, "Klinker", VORN, [(0, SOCKEL), (R0, SOCKEL)], [(0, WAND), (R0, WAND)], (), ziegel)
    wand(n, "Klinker", VORN, [(R1, SOCKEL), (L, SOCKEL)], [(R1, WAND), (L, WAND)], [f1] if stufe < 2 else [], ziegel)
    oeffnung(n, VORN, f1, stufe, 1)
    fries(n, VORN, R1 + 0.1, L - 0.1, wb, WAND - 0.12, 5, stufe)
    eckquader(n, VORN, L, -1, SOCKEL, wb, stufe)
    eckquader(n, VORN, 0, 1, SOCKEL, wb, stufe)
    # Risalit mit zwei Türen
    RI = Rahmen(VORN.p(0, 0, -RV), VORN.u)
    m = (R0 + R1) / 2
    d = [bogen(m + s * 1.12, 1.62, FB + 2.05, FB - 0.02, None, B) for s in (-1, 1)]
    rt = lambda x: RF - RS * abs(x - m)          # noqa: E731
    wand(n, "Klinker", RI, [(R0, SOCKEL), (R1, SOCKEL)], [(R0, rt(R0)), (m, RF), (R1, rt(R1))], d if stufe < 2 else [], ziegel)
    n.quader("Werkstein", RI.p(m, SOCKEL - 0.30, RV / 2 + 0.02), (R1 - R0 + 0.1, 0.7, RV + 0.06), RI.u, UP, st(0.5, 0.0), ohne=("+z",))
    n.quader("Bruchstein", RI.p(m, (yu + SOCKEL - 0.6) / 2, RV / 2 + 0.02), (R1 - R0 + 0.1, SOCKEL - 0.6 - yu, RV + 0.06), RI.u, UP, st(0.55), ohne=("+z", "-y"))
    for x, w in ((R0, -1), (R1, 1)):
        R = Rahmen(RI.p(x, 0, RV if w < 0 else 0), RI.a * -w)
        R = Rahmen(RI.p(x, 0, RV), RI.a) if w < 0 else Rahmen(RI.p(x, 0, 0), -RI.a)
        wand(n, "Klinker", R, [(0, SOCKEL), (RV, SOCKEL)], [(0, rt(x)), (RV, rt(x))], (), ziegel)
    for i, o in enumerate(d):
        oeffnung(n, RI, o, stufe, i, True)
    eckquader(n, RI, R0, 1, SOCKEL, 105.75, stufe)
    eckquader(n, RI, R1, -1, SOCKEL, 105.75, stufe)
    fries(n, RI, R0 + 0.1, R1 - 0.1, 105.80, 106.45, 7, stufe)
    giebel(n, RI, R0, R1, 106.55, RF, RS, stufe)
    if stufe < 2:
        n.quader("PutzHell", RI.p(m, 105.72, -0.09), (4.3, 0.66, 0.06), RI.u, UP, st(0.1, 0.0))
        n.quader("Schwarz", RI.p(m, 105.72, -0.07), (4.42, 0.78, 0.05), RI.u, UP)
        schrift(n, "Schwarz", Rahmen(RI.p(0, 0, -0.12), RI.u), "STANDSEILBAHN", m - 2.0, m + 2.0, 105.54, 105.92, dick=0.055, vor=0.012)
        n.quader("PutzHell", RI.p(m, 105.14, -0.07), (1.35, 0.30, 0.05), RI.u, UP, st(0.1, 0.0))
        schrift(n, "Schwarz", Rahmen(RI.p(0, 0, -0.095), RI.u), "EINGANG", m - 0.58, m + 0.58, 105.05, 105.23, dick=0.028, vor=0.012)
    # Giebelseiten und Rückfront
    for i, (a, b) in enumerate(((E_[1], E_[2]), (E_[2], E_[3]), (E_[3], E_[0]))):
        R, l = zwischen(a, b)
        if i == 1:
            o = [bogen(x, 1.0, FB + 2.05, FB + 0.85, None, B) for x in (1.6, 10.0)] + [bogen(x, 1.7, FB + 2.05, FB - 0.02, None, B) for x in (4.6, 7.0)]
            wand(n, "Klinker", R, [(0, SOCKEL), (l, SOCKEL)], [(0, WAND), (l, WAND)], o if stufe < 2 else [], ziegel)
            fries(n, R, 0.1, l - 0.1, wb, WAND - 0.12, 11, stufe)
        else:
            o = [bogen(x, 0.80, FB + 2.05, FB + 0.75, None, B) for x in (1.75, 4.25)]
            wand(n, "Klinker", R, [(0, SOCKEL), (l, SOCKEL)], [(0, WAND), (l / 2, FIRST), (l, WAND)], o if stufe < 2 else [], ziegel)
            fries(n, R, 0.1, l - 0.1, wb, WAND - 0.12, 6, stufe)
            giebel(n, R, 0, l, WAND, FIRST, STEIL, stufe)
        for j, x in enumerate(o):
            oeffnung(n, R, x, stufe, j + 2, i == 1 and j > 1)
        eckquader(n, R, 0, 1, SOCKEL, wb, stufe)
        eckquader(n, R, l, -1, SOCKEL, wb, stufe)
    # Dach
    ue = 0.75
    y = lambda t: FIRST + 0.16 - STEIL * abs(t - H)          # noqa: E731
    P = lambda x, t, h=0.0: VORN.p(x, y(t) + h, t)          # noqa: E731
    dachflaeche(n, "Schiefer", [P(L + ue, TIEF + UEBER), P(-ue, TIEF + UEBER), P(-ue, H), P(L + ue, H)])
    # Risalitdach: läuft in die vordere Dachfläche, Kehle dort, wo beide gleich hoch sind
    ry = lambda x: RF + 0.16 - RS * abs(x - m)          # noqa: E731
    tk = lambda h: H - (FIRST + 0.16 - h) / STEIL          # noqa: E731
    kx = (RF + 0.16 - y(-UEBER)) / RS          # so weit neben der Mitte trifft die Kehle auf die Traufe
    dachflaeche(n, "Schiefer", [P(-ue, -UEBER), P(m - kx, -UEBER), P(m, tk(ry(m))), P(m + kx, -UEBER), P(L + ue, -UEBER), P(L + ue, H), P(-ue, H)])
    for x in (R0 - 0.75, R1 + 0.75):
        dachflaeche(n, "Schiefer", [VORN.p(m, ry(m), -RV - 0.75), VORN.p(x, ry(x), -RV - 0.75), VORN.p(x, ry(x), tk(ry(x)) + 0.05), VORN.p(m, ry(m), tk(ry(m)) + 0.05)])
    n.zug("Zink", [P(-ue, H, 0.03), P(L + ue, H, 0.03)], kasten_profil(0.22, 0.06))
    if stufe < 2:
        for t, x0, x1 in ((-UEBER - 0.06, -ue, m - kx), (-UEBER - 0.06, m + kx, L + ue), (TIEF + UEBER + 0.06, -ue, L + ue)):
            n.zug("Zink", [P(x0, t, -0.06), P(x1, t, -0.06)], kasten_profil(0.14, 0.12))
        for x, t, yy in ((-ue, H, FIRST), (L + ue, H, FIRST), (m, -RV - 0.70, RF)):          # Spieße auf den Giebeln
            c = VORN.p(x, 0, t)
            dreh(n, "Braunholz", (c[0], c[2]), [(0.09, yy - 0.35), (0.09, yy + 0.35), (0.13, yy + 0.42), (0.05, yy + 0.52), (0.06, yy + 0.75), (0.0, yy + 1.05)], 8, st(0.4, 0.0))
        # Hängewerk vor den Giebeln
        for a, b, c in ((VORN.p(-ue + 0.1, 0, 0), VORN.p(-ue + 0.1, 0, TIEF), FIRST), (VORN.p(L + ue - 0.1, 0, 0), VORN.p(L + ue - 0.1, 0, TIEF), FIRST)):
            k, w = c - 1.35, (1.35 - 0.05) / STEIL
            mi = (a + b) / 2
            r = eins(b - a)
            n.stab("Braunholz", mi - r * w + UP * k, mi + r * w + UP * k, kasten_profil(0.12, 0.14), UP)
            n.stab("Braunholz", mi + UP * (k - 0.35), mi + UP * (c + 0.05), kasten_profil(0.12, 0.12), r)
        k = RF - 0.95
        for g, h in (((m - 1.9, k), (m + 1.9, k)), ((m, k - 0.35), (m, RF + 0.05)), ((m - 1.1, k), (m, RF - 0.35)), ((m + 1.1, k), (m, RF - 0.35))):
            n.stab("Braunholz", VORN.p(*g, -RV - 0.62), VORN.p(*h, -RV - 0.62), kasten_profil(0.11, 0.11), VORN.a)
        c = VORN.p(m, 0, 0)
        for x in (R0 + 0.05, R1 - 0.05):          # Kopfbänder der Flugpfetten
            n.stab("Braunholz", RI.p(x, 105.2, 0.0), RI.p(x, ry(x) - 0.25, -0.70), kasten_profil(0.12, 0.12), RI.u, enden=False)
    # Dachreiter
    c = VORN.p(L * 0.52, 0, H)
    ring = lambda r: [(c + VORN.u * a * r + VORN.a * b * r)[[0, 2]] for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]          # noqa: E731
    umlauf(n, "Braunholz", ring(0.62), [(0.0, FIRST - 0.75), (0.0, FIRST + 0.55), (0.10, FIRST + 0.60), (0.10, FIRST + 0.70), (0.0, FIRST + 0.72)], st(0.4, 0.0), deckel=True)
    for a in (-1, 1):
        for b in (-1, 1):
            q = c + VORN.u * a * 0.46 + VORN.a * b * 0.46
            n.stab("Braunholz", q + UP * (FIRST + 0.70), q + UP * (FIRST + 1.75), kasten_profil(0.16, 0.16), VORN.a, enden=False)
    umlauf(n, "ZinkDach", ring(0.62), [(-0.62, FIRST + 1.74), (0.30, FIRST + 1.72), (0.30, FIRST + 1.80), (-0.10, FIRST + 2.12), (-0.33, FIRST + 2.55), (-0.47, FIRST + 3.10), (-0.55, FIRST + 3.75)], st(0.35, 0.0), deckel=True)
    dreh(n, "ZinkDach", (c[0], c[2]), [(0.05, FIRST + 3.7), (0.13, FIRST + 3.85), (0.03, FIRST + 4.0), (0.02, FIRST + 5.6)], 6, st(0.3, 0.0))
    if stufe < 2:
        w = c + UP * (FIRST + 5.25)
        n.quader("ZinkDach", w, (1.0, 0.24, 0.02), VORN.u, UP, st(0.3, 0.0))
        for r in (VORN.u, VORN.a):
            n.stab("ZinkDach", c + UP * (FIRST + 4.6) - r * 0.35, c + UP * (FIRST + 4.6) + r * 0.35, kasten_profil(0.03, 0.03), UP)
    # Vorplatz und Freitreppe
    n.quader("Granit", RI.p(m, FB - 0.12, -1.4), (7.4, 0.14, 2.8), RI.u, UP, st(0.45, 1.0))
    n.quader("Bruchstein", RI.p(m, (yu + FB - 0.19) / 2, -1.35), (7.2, FB - 0.19 - yu, 2.7), RI.u, UP, st(0.55), ohne=("-y", "+y"))
    if stufe < 2:
        for i in range(6):
            n.quader("Granit", RI.p(m, FB - 0.12 - 0.155 * (i + 1), -2.8 - 0.34 * (i + 0.5)), (5.6, 0.155 + 0.6, 0.36), RI.u, UP, st(0.5, 0.0), ohne=("-y",))
        for s in (-1, 1):
            gelaender(n, "Gruen", [RI.p(m + s * 3.6, FB - 0.05, -0.1), RI.p(m + s * 3.6, FB - 0.05, -2.75)], 0.95, 1.3, 0.14, stufe)


# --- Halle ------------------------------------------------------------------------------------------------------------

H0, H1 = 535.0, 561.0
QL, QM, QR = -4.75, -1.0, 2.75
PF_L, PF_R = [535.35, 539.6, 543.8], [535.35, 539.6]


def steig(t):
    return min(so(min(t, 549.0)) + 0.46, FB)


def first(t):
    return 106.35 + 0.168 * (min(t, 555.5) - 538.5)


def halle(n, stufe):
    traufe = lambda t: first(t) - 0.72 * 3.75          # noqa: E731
    # Bahnsteig in Stufen, hinter dem Gleisende die ebene Diele
    a, b = 533.6, 549.2
    k = 20
    if stufe < 2:
        for i in range(k):
            x, y = a + (b - a) * i / k, a + (b - a) * (i + 1) / k
            h = steig((x + y) / 2)
            n.quader("Bahnsteig", winkel((x + y) / 2, (QL - 1.32) / 2, h - 0.6), (-1.32 - QL, 1.2, y - x + 0.01), lage((x + y) / 2)[2], UP, st(0.45, 0.0), ohne=("-y", "-z"))
            if stufe == 0:
                n.quader("PutzHell", winkel(x + 0.03, (QL - 1.32) / 2, h + 0.003), (-1.36 - QL, 0.008, 0.05), lage(x)[2], UP, st(0.1, 0.0), ohne=("-y",))
    else:
        streifen(n, "Bahnsteig", [a, b], QL, -1.32, steig, st(0.45, 0.0))
    streifen(n, "Bahnsteig", [b, 555.0, H1 - 0.1], QL, QR, lambda t: FB, st(0.45, 0.0))
    n.quader("Beton", winkel(b, 0.7, (FB + so(b)) / 2 - 0.4), (4.05, FB - so(b) + 0.78, 0.25), lage(b)[2], UP, st(0.5, 0.0), ohne=("-y",))
    streifen(n, "Bahnsteig", [533.6, 541.0, b], 1.32, QR, lambda t: so(t) + 0.42, st(0.45, 0.0))
    schraegmauer(n, "Beton", np.linspace(533.6, b, 5 if stufe < 2 else 3), 1.42, 0.18, lambda t: so(t) - 0.4, lambda t: so(t) + 0.36, st(0.4, 0.0), None)
    # Rechte Wand: unten Bruchstein über dem tiefen Hang, oben heller Putz mit Fenstern
    w = np.linspace(533.0, H1, 8 if stufe < 2 else 4)
    schraegmauer(n, "Bruchstein", w, QR + 0.15, 0.4, lambda t: min(boden(min(t, 560.0), 4.0), so(min(t, 552.0)) - 0.5) - 0.8, lambda t: min(so(t), so(b)) + 0.45, st(0.5), None)
    ws = np.linspace(540.0, H1, 6)
    for i, (x, y) in enumerate(zip(ws[:-1], ws[1:])):
        for s in (1, -1):
            A, B = (XZ(y, QR + 0.25), XZ(x, QR + 0.25)) if s > 0 else (XZ(x, QR - 0.02), XZ(y, QR - 0.02))
            R, l = zwischen(A, B)
            tl = (y, x) if s > 0 else (x, y)
            u, o = [min(so(t), so(b)) + 0.40 for t in tl], [traufe(t) + 0.15 for t in tl]
            yk = min(o) - 0.45
            f = [eck(l / 2 - 0.65, l / 2 + 0.65, yk - 1.25, yk)] if stufe < 2 else []
            wand(n, "PutzHell", R, [(0, u[0]), (l, u[1])], [(0, o[0]), (l, o[1])], f, st(0.3, 0.0))
            for q in f:
                leibung(n, "PutzHell", R, q, 0.12)
                fenster(n, R, q, 0.12, "Braunrot", "GlasHaus", (0.33, 0.67), (yk - 0.6,), br=0.05, spr=0.04, stufe=stufe, licht=0.1)
    # Rückwand am bergseitigen Ende
    for s in (1, -1):
        t = H1 if s > 0 else H1 - 0.2
        A, B = (XZ(t, QL), XZ(t, QR + 0.2)) if s > 0 else (XZ(t, QR + 0.2), XZ(t, QL))
        R, l = zwischen(A, B)
        if R.a @ lage(t)[1] * s < 0:
            R, l = zwischen(B, A)
        g = traufe(t) + 0.1
        wand(n, "PutzHell", R, [(0, FB - 3.0 if s > 0 else FB), (l, FB - 3.0 if s > 0 else FB)], [(0, g), (l / 2, first(t) - 0.12), (l, g)], (), st(0.35, 0.0))
    # Mauer zum höheren Vorgelände, mit Öffnung zum Ausgang
    for x, y in ((533.0, 540.4), (543.4, 547.0)):
        laengsmauer(n, "Bruchstein", np.linspace(x, y, 4 if stufe < 2 else 2), QL - 0.15, 0.4, lambda t: so(t) - 0.6, lambda t: max(boden(t, -5.8), steig(t)) + 0.25, st(0.5), "Werkstein" if stufe < 2 else None)
    # Gelbe Pfeiler
    for q, l in ((QL + 0.25, PF_L), (QR - 0.15, PF_R)):
        for t in l:
            u, o = steig(t) - 0.5, traufe(t) - 0.05
            n.quader("PutzGelb", winkel(t, q, (u + o) / 2), (0.52, o - u, 0.52), lage(t)[2], UP, st(0.3, 0.0), ohne=("-y",))
            if stufe < 2:
                n.quader("PutzGelb", winkel(t, q, o - 0.14), (0.64, 0.22, 0.64), lage(t)[2], UP, st(0.3, 0.0))
    # Dach: helles Blech, innen weiße Bretter auf braunen Bindern
    ts = [H0 - 0.6, 544.0, 555.5, H1 + 0.4]
    for x, y in zip(ts[:-1], ts[1:]):
        for s in (-1, 1):
            e = 4.35 if s > 0 or x < 543 else 3.9          # am Empfangshaus endet das Dach an dessen Wand
            q = [winkel(x, QM, first(x)), winkel(y, QM, first(y)), winkel(y, QM + s * e, first(y) - 0.72 * e), winkel(x, QM + s * e, first(x) - 0.72 * e)]
            nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
            uv = [(x, 0), (y, 0), (y, e * 1.23), (x, e * 1.23)]
            if nn[1] < 0:
                q, uv, nn = q[::-1], uv[::-1], -nn
            n.vieleck("Wellblech", q, st(0.25, 0.0), uv, nn)
            n.vieleck("Bretter", [p - UP * 0.10 for p in q[::-1]], st(0.2, 1.0, 0.75), uv[::-1], -nn)
            r = [winkel(t, QM + s * e, first(t) - 0.72 * e - 0.05) for t in (x, y)]
            n.stab("Zink", r[0], r[1], kasten_profil(0.12, 0.14), UP)
    b_ = [H0 - 0.4, 539.6, 543.9, 548.2, 552.5, 556.8]
    for i, t in enumerate(b_):
        c = lambda q, h, t=t: winkel(t, q, first(t) - 0.20 - 0.72 * abs(q - QM) + h)          # noqa: E731
        g = first(t) - 0.72 * 3.75 - 0.12
        z = lambda q, y, t=t: winkel(t, q, y)          # noqa: E731
        for s in (-1, 1):
            n.stab("Rotbraunholz", c(QM, 0), c(QM + s * 3.9, 0), kasten_profil(0.16, 0.18), UP, enden=False)
        n.stab("Rotbraunholz", z(QL, g), z(QR, g), kasten_profil(0.16, 0.20), UP)
        if stufe < 2:
            n.stab("Rotbraunholz", z(QM, g), c(QM, 0), kasten_profil(0.10, 0.10), lage(t)[1], enden=False)
            for s in (-1, 1):
                n.stab("Rotbraunholz", z(QM, g + 0.55), c(QM + s * 1.9, 0), kasten_profil(0.08, 0.08), lage(t)[1], enden=False)
                n.stab("Rotbraunholz", z(QM, g + 0.55), z(QM + s * 3.6, g + 0.05), kasten_profil(0.06, 0.06), lage(t)[1], enden=False)
        if i == 0:
            # Bretterschalung im talseitigen Giebel
            d = [z(QL + 0.05, g), z(QR - 0.05, g), c(QM + 3.7, 0.05), c(QM, 0.05), c(QM - 3.7, 0.05)]
            nn = eins(np.cross(d[1] - d[0], d[2] - d[0]))
            f = lage(t)[1]
            for vz in (-1, 1):
                l = [p + f * (0.03 * vz + 0.06) for p in d]
                n.vieleck("Bretter", l if nn @ f * vz > 0 else l[::-1], st(0.2, 1.0, 0.9), None, f * vz)
    if stufe < 2:
        for t in (537.6, 541.9, 546.2, 550.5, 554.8):
            c = winkel(t, QM - 1.0, first(t) - 1.55)
            n.quader("Leuchte", c, (1.3, 0.06, 0.13), eins(winkel(t + 0.5, 0, first(t + 0.5)) - winkel(t - 0.5, 0, first(t - 0.5))), UP, st(0.2, 0.0))
            n.rohr("Eisen", [c, c + UP * 0.9], 0.012, 4, enden=False)
        gelaender(n, "Gruen", [winkel(533.7, q, steig(533.7)) for q in (QL + 0.1, -1.45)], 1.05, 1.3, 0.13, stufe)
        gelaender(n, "Gruen", [winkel(b + 0.1, q, FB) for q in (-1.3, QR - 0.1)], 1.05, 1.3, 0.13, stufe)
        for s in (-1, 1):
            n.quader("StahlDunkel", winkel(548.75, s * 0.55, so(548.75) + 0.30), (0.28, 0.45, 0.4), lage(548.75)[2], UP)


def main():
    k = {}
    for stufe, nm in enumerate(("nah", "mittel", "fern")):
        for teil, f in (("sshaus_berg", haus), ("sshalle_berg", halle)):
            n = Netz()
            f(n, stufe)
            k["%s_%s" % (teil, nm)] = n
    for teil, f in (("sshaus_berg", haus), ("sshalle_berg", halle)):
        n = Netz()
        f(n, 2)
        k[teil + "_kollision"] = n
    schreibe(os.path.join(ZIEL, "ss_berg.glb"), k)


if __name__ == "__main__":
    main()
