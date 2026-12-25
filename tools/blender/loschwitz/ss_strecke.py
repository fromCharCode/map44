"""Standseilbahn, freie Strecke: Meterspur mit Abtscher Ausweiche, Viadukt mit stählernen Jochen, Hang- und Stützmauern, zwei Tunnel.

Aufruf: python ss_strecke.py. Maße aus standseilbahn.json und ss_bau.json, Formen nach Fotos von 2010 bis 2026, Viadukt nach einem
Photochrom um 1900 (Stahljoche mit Kreuzverbänden zwischen zwei gemauerten Widerlagern).
"""
import os

import numpy as np

from bau import Rahmen, UP, bogen, gelaender, leibung, st, wand
from lib import GITTER, Netz, eins, kasten_profil, schreibe, v
from sb_tal import kranz, laengsmauer, streifen, winkel
from ss_achse import TUNNEL, VIADUKT, WEG, ZIEL, ausweiche, bahn, boden, im_tunnel, lage, offen, seite, so

STAHL = "StahlViadukt"
SPUR = 0.53          # halber Abstand der Schienenmitten
TEILE = [("tal", -2.0, 17.0), ("tunnel1", 17.0, 100.8), ("hang1", 100.8, 155.0), ("hang2", 155.0, 211.0), ("viadukt1", 211.0, 275.0), ("viadukt2", 275.0, 336.0),
         ("hang3", 336.0, 404.0), ("hang4", 404.0, 471.5), ("tunnel2", 471.5, 519.3), ("berg", 519.3, 551.0)]
JOCHE = [241.5, 250.0, 258.2, 266.4, 274.6, 282.8, 291.0, 299.2, 307.4, 315.6, 324.0]


def raster(a, b, d):
    n = max(1, int(np.ceil((b - a) / d - 1e-6)))
    return np.linspace(a, b, n + 1)


def breite(t):
    """Halbe Breite des Brückenbelags"""
    return 1.85 + 0.95 * ausweiche(t)


# --- Gleis ------------------------------------------------------------------------------------------------------------

def gleis(n, a, b, stufe):
    ts = raster(a, b, (2.0, 4.0, 11.0)[stufe])
    pr = kasten_profil(0.066 if stufe < 2 else 0.10, 0.13)
    for s in (-1, 1):
        n.zug("Schiene", [bahn(t, s * (ausweiche(t) + SPUR), -0.065) for t in ts], pr, enden=False)
        zwei = [t for t in ts if ausweiche(t) > 0.0]
        if zwei:
            # Innenschienen: an den Weichen kreuzen sie sich im Herzstück und laufen in die Außenschiene des anderen Gleises
            l = [t for t in ts if zwei[0] - (ts[1] - ts[0]) - 1e-6 <= t <= zwei[-1] + (ts[1] - ts[0]) + 1e-6]
            n.zug("Schiene", [bahn(t, s * (ausweiche(t) - SPUR), -0.067) for t in l], pr, enden=False)
    if stufe == 2:
        return
    bruecke = lambda t: VIADUKT[0] < t < VIADUKT[1] or WEG[0] < t < WEG[1]          # noqa: E731
    for t in np.arange(np.ceil(a / 0.8) * 0.8, b, 0.8 if stufe == 0 else 1.6):
        w = ausweiche(t)
        p, f, q = lage(t)
        d = eins(bahn(t + 0.5, 0) - bahn(t - 0.5, 0))
        gr = [(0.0, 2 * w + 1.72)] if w < 0.9 else [(-w, 1.72), (w, 1.72)]
        for m, br in gr:
            n.quader("Schwelle", bahn(t, m, -0.20), (br, 0.14, 0.23), q, np.cross(q, d), (1, 0, 0.4, 1), ohne=("-y",) if stufe == 0 and not bruecke(t) else ("-y", "+x", "-x"))
    if stufe == 0:
        # Tragrollen des Zugseils auf Blechen quer im Gleis, dazu das Seil
        for t in np.arange(np.ceil(a / 4.0) * 4.0 + 0.4, b, 4.0):
            w = ausweiche(t)
            p, f, q = lage(t)
            d = eins(bahn(t + 0.5, 0) - bahn(t - 0.5, 0))
            for m in ([-w, w] if w > 0.3 else [0.0]):
                for z in (-0.21, 0.21):
                    n.quader("Zink", bahn(t, m + z, -0.055), (0.30, 0.02, 0.24), q, np.cross(q, d), ohne=("-y",))
                n.rohr("Seil", [bahn(t, m - 0.06, -0.07), bahn(t, m + 0.06, -0.07)], 0.055, 10)
    for s in (-1, 1):
        n.rohr("Seil", [bahn(t, s * max(ausweiche(t), 0.035), 0.0) for t in raster(a, b, 4.0)], 0.017, 5 if stufe == 0 else 3, enden=False)


def bett(n, a, b, stufe):
    """Schotter zwischen niedrigen Schultern, in Stationen und Tunneln eine Betonplatte"""
    ts = raster(a, b, (2.0, 4.0, 11.0)[stufe])
    if im_tunnel((a + b) / 2) or b <= 17.0 or a >= 519.0:
        streifen(n, "Beton", ts, -1.9, 1.9, lambda t: so(t) - 0.17, (0.85, 0, 0.55, 1))
        return
    streifen(n, "Bettung", ts, -1.55, 1.55, lambda t: so(t) - 0.16, st(0.4, 0.0))
    for s in (-1, 1):
        for x, y in zip(ts[:-1], ts[1:]):
            q = [bahn(x, s * 1.55, -0.16), bahn(y, s * 1.55, -0.16), bahn(y, s * 2.15, -0.52), bahn(x, s * 2.15, -0.52)]
            nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
            n.vieleck("Bettung", q if nn[1] > 0 else q[::-1], st(0.5, 0.0))


# --- Mauern -----------------------------------------------------------------------------------------------------------

def abschnitte(a, b, s, wahr, d=4.0):
    """Zusammenhängende Strecken, auf denen wahr(t, s) gilt"""
    ts, aus, lauf = raster(a, b, d), [], None
    for x, y in zip(ts[:-1], ts[1:]):
        if wahr((x + y) / 2, s):
            lauf = [lauf[0], y] if lauf else [x, y]
        elif lauf:
            aus.append(lauf)
            lauf = None
    return aus + ([lauf] if lauf else [])


def schraegmauer(n, mat, ts, q, dick, y0, y1, farbe, platte=None):
    """Mauer längs der Bahn, deren Krone der Steigung folgt"""
    for a, b in zip(ts[:-1], ts[1:]):
        P = {(t, z, h): winkel(t, q + z * dick / 2, y) for t in (a, b) for z in (-1, 1) for h, y in ((0, y0(t)), (1, y1(t)))}
        L = b - a
        for z in (-1, 1):
            l = [P[a, z, 0], P[b, z, 0], P[b, z, 1], P[a, z, 1]]
            uv = [(a, l[0][1]), (b, l[1][1]), (b, l[2][1]), (a, l[3][1])]
            nn = eins(np.cross(l[1] - l[0], l[3] - l[0]))
            if nn @ lage(a)[2] * z < 0:
                l, uv, nn = l[::-1], uv[::-1], -nn
            n.vieleck(mat, l, farbe, uv, nn)
        for t, vz in ((a, -1), (b, 1)):
            if t in (ts[0], ts[-1]):
                l = [P[t, -1, 0], P[t, 1, 0], P[t, 1, 1], P[t, -1, 1]]
                nn = eins(np.cross(l[1] - l[0], l[3] - l[0]))
                n.vieleck(mat, l if nn @ lage(t)[1] * vz > 0 else l[::-1], farbe)
        c = [winkel(t, q, y1(t) + 0.02) for t in (a, b)]
        if platte:
            n.stab(platte, c[0] - (c[1] - c[0]) * 0.01, c[1], kasten_profil(dick + 0.12, 0.13), UP, farbe=st(0.6, 0.0))
        else:
            l = [P[a, -1, 1], P[a, 1, 1], P[b, 1, 1], P[b, -1, 1]]
            nn = np.cross(l[1] - l[0], l[3] - l[0])
            n.vieleck(mat, l if nn[1] > 0 else l[::-1], farbe)


def krone(t, s):
    """Mauerkrone am Hang: Gelände dahinter, in Stufen von 0,3 m"""
    return so(t) + np.ceil((max(seite(t, s), 0.9) + 0.12) / 0.3) * 0.3


def erdstreifen(n, innen, aussen):
    """Geneigter Streifen von der Mauerkrone zum gewachsenen Hang, an beiden Enden geschlossen"""
    for i in range(len(innen) - 1):
        l = [innen[i], innen[i + 1], aussen[i + 1], aussen[i]]
        for d in ([l[0], l[1], l[2]], [l[0], l[2], l[3]]):
            n.vieleck("Erde", d if np.cross(d[1] - d[0], d[2] - d[0])[1] > 0 else d[::-1], st(0.5, 0.0))
    for i, k in ((0, 1), (-1, -2)):
        l = [innen[i], aussen[i], innen[i] - UP * 1.6]
        l = l if np.cross(l[1] - l[0], l[2] - l[0]) @ (innen[i] - innen[k]) > 0 else l[::-1]
        n.vieleck("Erde", l, st(0.6, 0.0))


def mauern(n, a, b, stufe):
    frei = lambda t: offen(t) and 17.0 < t < 534.0          # noqa: E731
    for s in (-1, 1):
        for x, y in abschnitte(a, b, s, lambda t, s: frei(t) and seite(t, s) > 0.6):
            ts = raster(x, y, (4.0, 4.0, 12.0)[stufe])
            laengsmauer(n, "Bruchstein", ts, s * 2.2, 0.5, lambda t: so(t) - 0.9, lambda t, s=s: krone(t, s), st(0.62), "Werkstein" if stufe < 2 else None)
            if stufe < 2:
                m = [(p + q) / 2 for p, q in zip(ts[:-1], ts[1:])]
                k = [min(krone(x, s) for x in m[max(i - 1, 0):i + 1]) - 0.06 for i in range(len(ts))]
                erdstreifen(n, [winkel(t, s * 2.4, y) for t, y in zip(ts, k)], [winkel(t, s * 4.6, boden(t, s * 4.6) - 0.15) for t in ts])
        for x, y in abschnitte(a, b, s, lambda t, s: (offen(t) or VIADUKT[0] - 8 < t < VIADUKT[0]) and 17.0 < t < 471.0 and seite(t, s) < -0.7):
            ts = raster(x, y, (4.0, 4.0, 12.0)[stufe])
            fuss = lambda t, s=s: min(boden(t + d, s * k) for d in (-2, 0, 2) for k in (2.4, 3.2)) - 0.7          # noqa: E731
            schraegmauer(n, "Bruchstein", ts, s * 2.0, 0.5, fuss, lambda t: so(t) - 0.12, st(0.62), "Werkstein" if stufe < 2 else None)
            if stufe < 2:
                gelaender(n, STAHL, [bahn(t, s * 2.0, 0.0) for t in raster(x, y, 4.0)], 1.02, 2.0, 0, stufe, (1.0, 0.66, 0.33))


# --- Brücken ----------------------------------------------------------------------------------------------------------

def widerlager(n, t, dicke, s, stufe):
    """Gemauerter Block unter dem Überbau, s: Richtung der Öffnung (1 bergwärts)"""
    b = breite(t) + 0.25
    p, f, q = lage(t)
    m = t - s * dicke / 2
    u = min(boden(m, x) for x in (-b, 0, b)) - 0.8
    o = so(m) - 0.98
    n.quader("Bruchstein", winkel(m, 0, (u + o) / 2), (2 * b, o - u, dicke), q, UP, st(0.6), ohne=("-y",))
    n.quader("Werkstein", winkel(m, 0, o + 0.06), (2 * b + 0.16, 0.16, dicke + 0.12), q, UP, st(0.6, 0.0))
    r = t - s * (dicke - 0.3)
    n.quader("Bruchstein", winkel(r, 0, so(r) - 0.62), (2 * b, 1.0, 0.6), q, UP, st(0.6), ohne=("-y",))


def ueberbau(n, a, b, stufe):
    """Gitterrost auf Querträgern über zwei Blechträgern, beiderseits Geländer"""
    ts = raster(a, b, (2.0, 4.0, 8.0)[stufe])
    for x, y in zip(ts[:-1], ts[1:]):
        bx, by = breite(x), breite(y)
        q = [bahn(x, -bx, -0.15), bahn(x, bx, -0.15), bahn(y, by, -0.15), bahn(y, -by, -0.15)]
        uv = [(x, -bx), (x, bx), (y, by), (y, -by)]
        nn = eins(np.cross(q[1] - q[0], q[2] - q[0]))
        if nn[1] < 0:
            q, uv, nn = q[::-1], uv[::-1], -nn
        n.vieleck("Rost", q, (1, 0, 0.5, 1), uv, nn)
        n.vieleck("Rost", [p - nn * 0.05 for p in q[::-1]], (0.6, 0, 0.5, 1), uv[::-1], -nn)
    for s in (-1, 1):
        n.zug(STAHL, [bahn(t, s * (breite(t) + 0.03), -0.25) for t in ts], kasten_profil(0.08, 0.26))
        n.zug(STAHL, [bahn(t, s * (0.80 + 0.80 * ausweiche(t)), -0.62) for t in ts], kasten_profil(0.26 if stufe else 0.03, 0.62))
        if stufe == 0:
            for h in (-0.32, -0.92):
                n.zug(STAHL, [bahn(t, s * (0.80 + 0.80 * ausweiche(t)), h) for t in ts], kasten_profil(0.28, 0.03))
        if stufe < 2:
            gelaender(n, STAHL, [bahn(t, s * (breite(t) - 0.04), -0.15) for t in raster(a, b, 2.0 if stufe == 0 else 4.0)], 1.08, 2.0, 0, stufe, (1.0, 0.66, 0.33))
        else:
            n.zug(STAHL, [bahn(t, s * breite(t), 0.45) for t in ts], kasten_profil(0.05, 0.35))
    if stufe < 2:
        for t in np.arange(a + 0.7, b, 2.05 if stufe == 0 else 4.1):
            n.stab(STAHL, bahn(t, -breite(t), -0.27), bahn(t, breite(t), -0.27), kasten_profil(0.10, 0.17), UP, enden=False)


def fuss(t, q):
    return bahn(t, q, 0)[[0, 2]], boden(t, q)


def stahljoch(n, t, stufe, partner=None):
    """Zwei leicht gespreizte Stiele mit Kreuzverband. partner: Nachbarjoch, mit dem es einen Turm bildet"""
    o = so(t) - 0.98
    qo = 0.80 + 0.80 * ausweiche(t)
    unt = {}
    for s in (-1, 1):
        q = s * qo
        for _ in range(3):
            y = boden_hell(t, q)
            q = s * (qo + (o - y) * 0.09)
        unt[s] = (q, y)
        n.stab(STAHL, winkel(t, q, y - 0.1), winkel(t, s * qo, o + 0.05), kasten_profil(0.24, 0.24), lage(t)[1], enden=False)
        if stufe < 2:
            # Sockel mit Abdeckplatte, gegründet bis unter die tiefste Ecke des Hangs
            u = min(boden_hell(t + d, q + e) for d in (-0.6, 0.6) for e in (-0.6, 0.6)) - 0.3
            n.quader("Bruchstein", winkel(t, q, (y + 0.18 + u) / 2), (1.05, y + 0.18 - u, 1.05), lage(t)[2], UP, st(0.6), ohne=("-y",))
            n.quader("Werkstein", winkel(t, q, y + 0.24), (1.17, 0.14, 1.17), lage(t)[2], UP, st(0.6, 0.0), ohne=("-y",))
    n.stab(STAHL, winkel(t, -qo - 0.35, o), winkel(t, qo + 0.35, o), kasten_profil(0.22, 0.26), lage(t)[1])
    H = o - max(unt[-1][1], unt[1][1])
    k = 1 if H < 5.5 else 2 if H < 9.5 else 3
    pkt = lambda s, a: winkel(t, unt[s][0] + (s * qo - unt[s][0]) * a, unt[s][1] + (o - unt[s][1]) * a)          # noqa: E731
    for i in range(k):
        a, b = 0.08 + 0.92 * i / k, 0.08 + 0.92 * (i + 1) / k
        if stufe < 2 or i == k - 1:
            for s in (-1, 1):
                n.stab(STAHL, pkt(s, a), pkt(-s, b), kasten_profil(0.10, 0.10), lage(t)[1], GITTER, enden=False)
            n.stab(STAHL, pkt(-1, a), pkt(1, a), kasten_profil(0.12, 0.12), lage(t)[1], GITTER, enden=False)
    return unt, o, qo


def boden_hell(t, q):
    """Gelände unter dem Viadukt; der Graben der Karte unter der Bahnachse wird im Spiel aufgefüllt"""
    if 318 < t < 337 and abs(q) < 5:
        a = (q + 5) / 10
        return boden(t, -5) * (1 - a) + boden(t, 5) * a
    return boden(t, q)


def viadukt(n, a, b, stufe):
    for x, y in ((WEG[0], WEG[1]), (VIADUKT[0], VIADUKT[1])):
        x, y = max(x, a), min(y, b)
        if y > x:
            ueberbau(n, x, y, stufe)
    for t, d, s in ((WEG[0] + 0.3, 1.6, 1), (WEG[1] - 0.3, 1.6, -1), (VIADUKT[0] + 1.2, 2.4, 1), (VIADUKT[1] - 1.0, 3.0, -1)):
        if a <= t < b:
            widerlager(n, t, d, s, stufe)
    for i, t in enumerate(JOCHE):
        if not a <= t < b:
            continue
        unt, o, qo = stahljoch(n, t, stufe)
        if i % 2 == 0 and i + 1 < len(JOCHE) and stufe < 2:
            # Je zwei Joche bilden mit Längskreuzen einen Turm
            t2 = JOCHE[i + 1]
            o2, qo2 = so(t2) - 0.98, 0.80 + 0.80 * ausweiche(t2)
            for s in (-1, 1):
                y2 = boden_hell(t2, s * (qo2 + 0.5))
                q, y = unt[s]
                q2 = s * (qo2 + (o2 - y2) * 0.09)
                A, B, C, E = winkel(t, q, y + 0.5), winkel(t, s * qo, o - 0.2), winkel(t2, q2, y2 + 0.5), winkel(t2, s * qo2, o2 - 0.2)
                for g, h in ((A, E), (C, B)):
                    n.stab(STAHL, g, h, kasten_profil(0.11, 0.11), UP, GITTER, enden=False)


# --- Tunnel -----------------------------------------------------------------------------------------------------------

RX, KAEMPFER, STICH = 1.78, 1.45, 2.30


def roehre(n, a, b, stufe):
    """Innenseite: Sandstein bis zum Kämpfer, darüber Klinkergewölbe"""
    ts = raster(a, b, (4.0, 8.0, 50.0)[stufe])
    w = np.linspace(0, np.pi, 13 if stufe == 0 else 7)
    r, h = RX + 0.02, STICH + 0.02
    prof = [(-r, -0.2), (-r, KAEMPFER)] + [(-r * np.cos(x), KAEMPFER + h * np.sin(x)) for x in w[1:-1]] + [(r, KAEMPFER), (r, -0.2)]
    ao = lambda t: float(0.28 + 0.6 * np.exp(-min(t - a, b - t) / 3.5))          # noqa: E731
    for x, y in zip(ts[:-1], ts[1:]):
        l = 0.0
        for (q0, h0), (q1, h1) in zip(prof[:-1], prof[1:]):
            s = float(np.hypot(q1 - q0, h1 - h0))
            p = [bahn(x, q0, h0), bahn(x, q1, h1), bahn(y, q1, h1), bahn(y, q0, h0)]
            uv = [(x, l), (x, l + s), (y, l + s), (y, l)]
            m = bahn((x + y) / 2, 0, 1.5) - (p[0] + p[2]) / 2
            nn = np.cross(p[1] - p[0], p[3] - p[0])
            if nn @ m < 0:
                p, uv = p[::-1], uv[::-1]
            k = [ao(z) for z in ((x, x, y, y) if nn @ m >= 0 else (y, y, x, x))]
            n.vieleck("Bruchstein" if max(h0, h1) <= KAEMPFER + 1e-6 else "Klinker", p, [(c, 1.0, 0.55, 1.0) for c in k], uv, eins(nn if nn @ m >= 0 else -nn))
            l += s
    if stufe == 2:
        return
    for t in np.arange(a + 3.0, b - 1.0, 6.0):
        n.quader("T_Leuchte", bahn(t, -RX + 0.10, 2.25), (0.08, 0.10, 0.5), lage(t)[2], UP, st(0.2, 0.0))
    if stufe == 0:
        streifen(n, "Rost", raster(a, b, 4.0), 0.98, 1.70, lambda t: so(t) + 0.22, (0.5, 0, 0.5, 1))
        n.zug("Zink", [bahn(t, 1.68, 1.15) for t in raster(a, b, 6.0)], kasten_profil(0.04, 0.04))


def portal(n, t, s, links, rechts, stufe, hoehe=None, ballen=False):
    """Stirnmauer eines Tunnelmunds. s: 1 = Blick bergwärts auf den Mund (unteres Ende), -1 = oberes Ende. links, rechts: Ausdehnung quer"""
    p, f, q = lage(t)
    R = Rahmen(winkel(t, 0, 0), q * s)
    x0, x1 = (links, rechts) if s > 0 else (-rechts, -links)
    y = so(t)
    o = bogen(0.0, 2 * RX, y + KAEMPFER, y - 0.25, STICH, 12 if stufe == 0 else 6)
    dahinter = [max(boden(t + s * d, x * s) for d in (1.2, 2.2)) for x in np.linspace(x0, x1, 7)]
    yo = max(y + 5.2, min(max(dahinter) + 0.25, y + 7.6)) if hoehe is None else hoehe
    yu = min(boden(t - s * 1.0, x * s) for x in np.linspace(x0, x1, 7)) - 0.8
    farbe = lambda x, h: st(0.45 + 0.25 * np.clip((h - yo + 1.5) / 1.5, 0, 1))          # noqa: E731
    wand(n, "Bruchstein", R, [(x0, min(yu, y - 0.5)), (x1, min(yu, y - 0.5))], [(x0, yo), (x1, yo)], [o] if stufe < 2 else [], farbe)
    if stufe == 2:
        n.vieleck("Dunkel", [R.p(a, b, -0.03) for a, b in [(-RX, y - 0.2), (RX, y - 0.2)] + o["oben"][::-1]], st(0.3, 0.0, 0.4), None, R.a)
    else:
        leibung(n, "Werkstein", R, o, 0.62, sohle=False)
        kranz(n, R, o, 0.62, 0.07, stufe)
    # Rückseite, Seiten und Abdeckung der 0,6 m dicken Mauer
    for a, b in ((x0, 0.3), (x1, -0.3)):
        n.quader("Bruchstein", R.p(a + b, (yo + yu) / 2, 0.31), (0.6, yo - yu, 0.6), R.u, UP, st(0.55), ohne=("+z", "-z", "-y", "+x" if b > 0 else "-x"))
    n.quader("Werkstein", R.p((x0 + x1) / 2, yo + 0.10, 0.25), (x1 - x0 + 0.16, 0.20, 0.80), R.u, UP, st(0.7, 0.0))
    if stufe < 2:
        # Erdstreifen hinter der Mauer, dahinter schließt das Gelände an
        xs = np.linspace(x0 + 0.05, x1 - 0.05, 7)
        hinten = lambda x: max(boden(t + s * 2.6, x * s), y + 5.3 if abs(x) < 5.0 else -99)          # noqa: E731
        erdstreifen(n, [R.p(x, yo + 0.05, 0.35) for x in xs], [R.p(x, hinten(x) - 0.15, 2.6) for x in xs])
    if ballen and stufe < 2:
        # Sandsteinbalustrade der Straße über dem oberen Mund
        m = int((x1 - x0) / 0.32)
        for i in range(m + 1):
            x = x0 + 0.1 + (x1 - x0 - 0.2) * i / m
            dick = 0.34 if i % 9 == 0 or i == m else 0.15
            n.quader("Werkstein", R.p(x, yo + 0.58, 0.25), (dick, 0.78, dick), R.u, UP, st(0.55, 0.0), ohne=("+y", "-y"))
        n.quader("Werkstein", R.p((x0 + x1) / 2, yo + 1.05, 0.25), (x1 - x0, 0.17, 0.42), R.u, UP, st(0.7, 0.0))
    return yo


PORTALE = [(17.0, 1, -4.4, 5.2, None, False), (100.8, -1, -5.5, 4.2, None, False), (471.5, 1, -5.0, 5.0, None, False), (519.3, -1, -5.4, 5.4, None, True)]


def masten(n, a, b, stufe):
    """Lampenmasten mit Glockenleuchte entlang der offenen Strecke"""
    if stufe == 2:
        return
    for i, t in enumerate(np.arange(108.0, 471.0, 24.0)):
        if not a <= t < b:
            continue
        s = 1 if i % 2 else -1
        if offen(t) and seite(t, s) > 0.6:
            s = -s
        x = s * (breite(t) + 0.12 if VIADUKT[0] < t < VIADUKT[1] else 1.78 if seite(t, s) > 0.6 else 2.0)
        c = bahn(t, x, 0)
        q = lage(t)[2] * -s
        n.rohr(STAHL, [c - UP * 0.5, c + UP * 4.3], 0.055, 8 if stufe == 0 else 5)
        n.rohr(STAHL, [c + UP * 3.7, c + UP * 3.75 + q * 0.5], 0.028, 5)
        k = c + UP * 3.72 + q * 0.62
        n.rohr(STAHL, [k + UP * 0.16, k + UP * 0.02], 0.13, 10 if stufe == 0 else 6)
        n.rohr("S_Leuchte", [k + UP * 0.02, k - UP * 0.24], 0.095, 10 if stufe == 0 else 6)


def teil(nm, a, b, stufe):
    n = Netz()
    if nm.startswith("viadukt"):
        x = [(WEG[1], VIADUKT[0])] if a < WEG[1] < b else [(VIADUKT[1], b)] if a < VIADUKT[1] < b else []
        for c, d in x:
            bett(n, c, d, stufe)
        viadukt(n, a, b, stufe)
    else:
        bett(n, a, b, stufe)
    gleis(n, a, b, stufe)
    if nm.startswith("tunnel"):
        roehre(n, a + 0.45, b - 0.45, stufe)
        for t, s, l, r, h, bal in PORTALE:
            if a - 0.1 <= t <= b + 0.1:
                portal(n, t, s, l, r, stufe, h, bal)
    else:
        mauern(n, a, b, stufe)
        masten(n, a, b, stufe)
    return n


def main():
    k = {}
    for nm, a, b in TEILE:
        for stufe, st_ in enumerate(("nah", "mittel", "fern")):
            k["ss%s_%s" % (nm, st_)] = teil(nm, a, b, stufe)
        m = Netz()
        if nm.startswith("viadukt"):
            viadukt(m, a, b, 2)
        elif nm.startswith("tunnel"):
            for t, s, l, r, h, bal in PORTALE:
                if a - 0.1 <= t <= b + 0.1:
                    portal(m, t, s, l, r, 2, h, bal)
        else:
            bett(m, a, b, 2)
        mauern(m, a, b, 2)
        k["ss%s_kollision" % nm] = m
    schreibe(os.path.join(ZIEL, "ss_strecke.glb"), k)


if __name__ == "__main__":
    main()
