"""Gemeinsame Bauteile der eigenen Häuser in Trachenberge, aufbauend auf dem Baukasten in tools/loebtau/nord"""
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "loebtau", "nord"))
sys.path.insert(0, os.path.join(HIER, ".."))
from haus import R0, UP, flaeche, kiste, oeffnung, rahmen, scheibe  # noqa: E402  setzt den Pfad zu bau und lib
from bau import leibung, st, wand  # noqa: E402


def blechgaube(h, s, f, m, b, y0, y1, steig, fenster, fb=0.9, stein="Fensterweiss", wange="Schiefer", dach="Blechgrau", tuer=False, t=0.12):
    """Stehende Gaube vor einer steilen Dachfläche: gerade Stirn, Wangen im Dachstoff, flach geneigtes Blechdach. steig: Anstieg der Dachfläche je Meter Tiefe, y0 und y1 über dem Hausfuß"""
    n, R = h.netze[s], rahmen(h, f)
    a, c, T = m - b / 2, m + b / 2, h.traufe
    hinten = lambda y: max((y - T) / steig, t) + 0.10                                              # noqa: E731  so tief läuft die Gaube bei der Höhe y in das Dach
    lo = [oeffnung(x, fb, y0 + (0.06 if tuer else 0.34), y1 - 0.24) for x in fenster]
    wand(n, stein, R, [(a, y0 - 0.25), (c, y0 - 0.25)], [(a, y1), (c, y1)], lo, st(0.45, 0.0), t)
    y2 = y1 + 0.20
    for vz, x in ((-1, a), (1, c)):
        flaeche(n, wange, [R.p(x, y0 - 0.25, t), R.p(x, y1 - 0.02, t), R.p(x, y2, hinten(y2)), R.p(x, y0 - 0.25, hinten(y0 - 0.25))], st(0.42, 1.0), R.u * vz)
    u, v0, v1 = 0.14, t - 0.20, hinten(y2) + 0.05
    flaeche(n, dach, [R.p(a - u, y1, v0), R.p(c + u, y1, v0), R.p(c + u, y2 + 0.02, v1), R.p(a - u, y2 + 0.02, v1)], st(0.4, 0.0), UP)
    if s < 2:
        kiste(n, stein, R, a - u + 0.02, c + u - 0.02, y1 - 0.14, y1 - 0.01, v0 + 0.02, t + 0.02)
        for vz, x in ((-1, a - u), (1, c + u)):
            flaeche(n, dach, [R.p(x, y1 - 0.10, v0), R.p(x, y1, v0), R.p(x, y2 + 0.02, v1), R.p(x, y2 - 0.10, v1)], st(0.4, 0.0), R.u * vz)
        for x in fenster:
            if not tuer:
                kiste(n, stein, R, x - fb / 2 - 0.06, x + fb / 2 + 0.06, y0 + 0.26, y0 + 0.34, t - 0.08, t + 0.01)
    for i, o in enumerate(lo):
        if s < 2:
            leibung(n, stein, R, o, 0.10, st(0.4, 0.0, 0.8), t)
        scheibe(n, R0(R, t), o, s, "Fensterweiss", (i, round(m, 1), h.ort[0]), "T", tief=0.10 if s < 2 else -0.004)


def klotz(n, stoff, R, x0, x1, y0, y1, t0, t1, f=st(0.45, 0.0)):
    """Freistehender Körper: Kiste mit geschlossener Rückseite"""
    kiste(n, stoff, R, x0, x1, y0, y1, t0, t1, f)
    flaeche(n, stoff, [R.p(x0, y0, t1), R.p(x1, y0, t1), R.p(x1, y1, t1), R.p(x0, y1, t1)], f, -R.a)


def dachfenster_eben(h, s, f, ort, y, b, l):
    """Aufgesetztes Dachfenster auf einem ebenen Dach, längs zur Front f ausgerichtet"""
    if s == 2:
        return
    R, p = rahmen(h, f), h.lokal(ort)
    q = np.array([p[0], 0.0, p[1]]) - R.p(0, 0, 0)
    x, t = float(q @ R.u), float(-(q @ R.a))
    kiste(h.netze[s], "Blechgrau", R, x - b / 2, x + b / 2, y - 0.05, y + 0.16, t - l / 2, t + l / 2)
    g = 0.09
    flaeche(h.netze[s], "GlasHaus", [R.p(x + i * (b / 2 - g), y + 0.175, t + j * (l / 2 - g)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], st(0.5, 0.0), UP)


def balkonturm(h, s, f, x0, x1, t, boeden, brust="Diele", platte="Putzgrau", stiel="Gittergrau", hoch=0.98):
    """Vorgestellter Balkonturm: Platten auf vier Stützen, Brüstung aus Brettern mit Handlauf. boeden: Oberkanten der Platten, die letzte ist die oberste"""
    n, R = h.netze[s], rahmen(h, f)
    fuss = h.grund(*f) - 0.2
    for y in boeden:
        kiste(n, platte, R, x0, x1, y - 0.16, y, -t, -0.02)
        for a, c, u, w in ((x0 + 0.03, x1 - 0.03, -t + 0.03, -t + 0.07), (x0 + 0.03, x0 + 0.07, -t + 0.07, -0.02), (x1 - 0.07, x1 - 0.03, -t + 0.07, -0.02)):
            if s == 0:                            # drei Bretter mit Fugen
                for i in range(4):
                    kiste(n, brust, R, a, c, y + 0.10 + i * 0.205, y + 0.29 + i * 0.205, u, w)
            else:
                kiste(n, brust, R, a, c, y + 0.10, y + 0.90, u, w)
        if s < 2:
            for a, c, u, w in ((x0 - 0.01, x1 + 0.01, -t - 0.01, -t + 0.09), (x0 - 0.01, x0 + 0.09, -t + 0.09, -0.02), (x1 - 0.09, x1 + 0.01, -t + 0.09, -0.02)):
                kiste(n, brust, R, a, c, y + hoch - 0.05, y + hoch, u, w)
    if s < 2:
        for x in (x0 + 0.13, x1 - 0.13):
            for v_ in (-t + 0.13, -0.14):
                n.rohr(stiel, [R.p(x, fuss, v_), R.p(x, boeden[-1] - 0.1, v_)], 0.055, 6, enden=False)
    if s == 0 and boeden[0] - fuss < 2.3:         # unterster Balkon in Kopfhöhe: nicht hindurchlaufen
        for (a, u), (c, w) in (((x0, -t), (x1, -t)), ((x0, 0.0), (x0, -t)), ((x1, -t), (x1, 0.0))):
            h.kollision.vieleck("Putz", [R.p(a, fuss, u), R.p(c, fuss, w), R.p(c, boeden[0] + hoch, w), R.p(a, boeden[0] + hoch, u)], doppelt=True)


def innenpunkt(f, x, tief):
    """Punkt tief Meter hinter der Front f bei x Metern"""
    u = np.subtract(f[1], f[0]) / np.hypot(*np.subtract(f[1], f[0]))
    return tuple(np.asarray(f[0]) + u * x + np.array([u[1], -u[0]]) * tief)


def richtung(f):
    return float(np.degrees(np.arctan2(-(f[1][1] - f[0][1]), f[1][0] - f[0][0])))


def strich(n, stoff, R, p, q, b, t=-0.005):
    """Flacher Streifen der Breite b von p nach q (x, y) in der Ebene t: Fuge, Schattenkante oder Zierlinie"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    w = (q - p) / np.hypot(*(q - p)) @ np.array([[0.0, 1.0], [-1.0, 0.0]]) * b / 2
    flaeche(n, stoff, [R.p(*k, t) for k in (p - w, q - w, q + w, p + w)], st(0.4, 0.0), R.a)


def rahmenlinie(n, stoff, R, x0, x1, y0, y1, b, t=-0.005):
    """Rechteck aus vier Strichen, die Linie liegt außen an den angegebenen Kanten"""
    k = b / 2
    for p, q in (((x0 - b, y0 - k), (x1 + b, y0 - k)), ((x0 - b, y1 + k), (x1 + b, y1 + k)), ((x0 - k, y0), (x0 - k, y1)), ((x1 + k, y0), (x1 + k, y1))):
        strich(n, stoff, R, p, q, b, t)


def schattenkante(n, R, x0, x1, y, t=-0.005, hoch=0.085, kern="Schatten", saum="Fuge"):
    """Verschattung unter einem Vorsprung mit der Unterkante y. Im Schatten der Straßenseite wirft die Sonne keine Kante, ohne diesen Saum verschwinden Sohlbänke und Gesimse in der Wand"""
    strich(n, kern, R, (x0, y - hoch * 0.22), (x1, y - hoch * 0.22), hoch * 0.44, t)
    strich(n, saum, R, (x0, y - hoch * 0.72), (x1, y - hoch * 0.72), hoch * 0.56, t)


def kellergitter(h, s, f, xs, y, b, hoch, stein="Sandstein", stab="Gittergrau"):
    """Kellerfenster: dunkle Öffnung mit Steinrahmen, davor senkrechte Stäbe"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    for x in xs:
        a, c = x - b / 2, x + b / 2
        flaeche(n, "Kellerloch", [R.p(a, y, -0.006), R.p(c, y, -0.006), R.p(c, y + hoch, -0.006), R.p(a, y + hoch, -0.006)], st(0.4, 0.0), R.a)
        for x0, x1, y0, y1 in ((a - 0.07, a, y, y + hoch), (c, c + 0.07, y, y + hoch), (a - 0.07, c + 0.07, y + hoch, y + hoch + 0.07)):
            kiste(n, stein, R, x0, x1, y0, y1, -0.055, 0.0)
        if s == 0:
            for i in range(5):
                u = a + b * (i + 0.5) / 5
                kiste(n, stab, R, u - 0.011, u + 0.011, y, y + hoch, -0.040, -0.018)
            kiste(n, stab, R, a, c, y + hoch / 2 - 0.011, y + hoch / 2 + 0.011, -0.046, -0.018)


def ziegelbaender(h, s, f, hoehen, luecken, stoff="KlinkerOrange", hoch=0.17, x0=0.0, x1=None, vor=0.008):
    """Bänder aus Klinker oder Werkstein zwischen den Fenstern, bündig oder mit vor Metern Vorsprung und Schattenkante. luecken: [(von, bis, unten, oben)] der Fenster mit Gewände"""
    if s == 2:
        return
    R, L = rahmen(h, f), float(np.hypot(*np.subtract(f[1], f[0])))
    for y in hoehen:
        x = x0
        for a, b in sorted((a, b) for a, b, u, o in luecken if u < y + hoch and o > y) + [(x1 or L, 99.0)]:
            if a - x > 0.08:
                if vor > 0.01:
                    kiste(h.netze[s], stoff, R, x, a, y, y + hoch, -vor, 0.0)
                    strich(h.netze[s], "Schatten", R, (x, y - 0.014), (a, y - 0.014), 0.028)
                else:
                    flaeche(h.netze[s], stoff, [R.p(x, y, -vor), R.p(a, y, -vor), R.p(a, y + hoch, -vor), R.p(x, y + hoch, -vor)], st(0.4), R.a)
            x = max(x, b)


def fassade(netze, tafel):
    """Wandflächen auf den gemeinsamen Putz- und Steinwerkstoff des Fassadenbaus umstellen (godot/shaders/facade_trim.gdshader), ein Netz statt eines je Stoff.
    tafel {Stoff: (Farbe sRGB, Schicht im Texturfeld[, Netz])}: 0 Rauputz, 1 Glattputz, 2 Quader, 4 Ziegel, 7 feiner Sandstein. Netz "FassadeKlinker": derselbe
    Werkstoff mit der gerechneten Klinkertextur aus klinker_textur.py, denn die Ziegel des Texturfelds sind bunte Altziegel mit hellen Fugen.
    Grund: landmark_stone.gdshader kennt die Rückstrahlung vom besonnten Pflaster nicht und dunkelt bei Nässe doppelt so stark ab. Zwischen Häusern des
    Fassadenbaus standen Wände daraus im Schatten grau neben cremefarbenen Nachbarn, bei gleicher Farbe."""
    for netz in netze.values():
        neu = {}
        for stoff in [k for k in netz.teile if k in tafel]:
            hexa, schicht, ziel = (*tafel[stoff], "Fassade")[:3]
            c = np.array([int(hexa[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
            lin = np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
            for P, N, U, C in netz.teile.pop(stoff):
                P, N, C = P.copy(), N.copy(), C.copy()
                D = P.reshape(-1, 3, 3)           # der Werkstoff zeigt nur Vorderseiten, der Umlauf muss zur Normalen passen
                falsch = np.einsum("ij,ij->i", np.cross(D[:, 1] - D[:, 0], D[:, 2] - D[:, 0]), N.reshape(-1, 3, 3)[:, 0]) < 0
                for A in (P, N, C, U):
                    B = A.reshape(-1, 3, A.shape[1])
                    B[falsch] = B[falsch][:, ::-1]
                ecke = 0.72 + 0.28 * np.clip((C[:, :1] - 0.05) / 0.7, 0.0, 1.0)             # Ruß in den Ecken steckt in der Farbe, eine Verdeckung kennt der Werkstoff nicht
                neu.setdefault(ziel, []).append((P, N, U, np.hstack([(lin[None] * ecke) ** (1 / 2.2), np.full((len(C), 1), (schicht + 0.5) / 8.0)]).astype(np.float32)))
        netz.teile.update(neu)
