"""Bauteile für Simmel-Center und Elbepark: Lamellenfassade, Sprossenfenster, Gesimse, Läden, Bäume in Trögen.

Baukasten wie beim World Trade Center (tools/blender/wtc/wandbau.py): Stufen 0 nah, 1 mittel, 2 fern, außen liegt rechts der Laufrichtung.
Die Farben der Fernstufe stehen hier und müssen zu PLATTE in godot/scripts/einkauf.gd passen.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wtc"))
import wandbau  # noqa: E402
from wandbau import Netz, Stufe, UP, Wand, schreibe, versetzt, zufall  # noqa: E402,F401

wandbau.FERN.update({
    "Creme": (0.520, 0.460, 0.350), "FuellA": (0.300, 0.190, 0.090), "FuellB": (0.400, 0.310, 0.180), "FuellC": (0.170, 0.145, 0.115),
    "Lamellen": (0.415, 0.345, 0.240), "Pfeiler": (0.330, 0.290, 0.230), "Bronze": (0.085, 0.058, 0.038), "Turmputz": (0.470, 0.430, 0.350),
    "Turmsims": (0.400, 0.365, 0.300), "Dunkel": (0.030, 0.029, 0.028), "Fensterweiss": (0.600, 0.590, 0.560), "Sandsteinquader": (0.400, 0.290, 0.150),
    "Plattenweg": (0.205, 0.193, 0.175), "Stamm": (0.110, 0.085, 0.060), "Erde": (0.050, 0.038, 0.026), "Extensivdach": (0.118, 0.098, 0.055),
    "Blauportal": (0.030, 0.138, 0.240), "Elbeige": (0.400, 0.330, 0.225), "Kragdach": (0.300, 0.270, 0.230), "Blaublech": (0.006, 0.060, 0.250),
    "Gelbblech": (0.580, 0.240, 0.012), "Klinker": (0.130, 0.050, 0.035), "Weissblech": (0.560, 0.560, 0.545), "Rotblech": (0.330, 0.018, 0.018),
    "Violett": (0.030, 0.036, 0.145), "Kalkstein": (0.480, 0.400, 0.280), "Parkdeck": (0.160, 0.153, 0.142), "Betonhell": (0.340, 0.335, 0.320),
    "Graublech": (0.300, 0.305, 0.310), "Markierung": (0.620, 0.620, 0.600), "Pflasterrot": (0.220, 0.090, 0.065), "Pflaster": (0.170, 0.141, 0.107),
    "Solar": (0.012, 0.018, 0.040), "Hecke": (0.035, 0.055, 0.016), "Schildgrau": (0.420, 0.430, 0.440), "Schildblau": (0.010, 0.070, 0.240),
    "Fliese": (0.480, 0.455, 0.410), "Decke": (0.600, 0.580, 0.540), "Holz": (0.300, 0.170, 0.080), "Bronzeholz": (0.120, 0.080, 0.050), "Milchglas": (0.560, 0.580, 0.590), "Gitterkorb": (0.200, 0.210, 0.215), "Kleinpflaster": (0.200, 0.180, 0.155),
})
wandbau.VORN.update({"Bueroglas": 0.18, "Schaufenster": 0.10, "Schaufensterturm": 0.10, "Turmfenster": 0.18, "Blauglas": 0.30, "Klarglas": 0.12})


def staebe(w, u, y0, y1, tief):
    """Ein Stab: Die Seiten stehen dicht beieinander und bekommen weniger Himmel als die Vorderkante"""
    w.recht("Creme", u - 0.05, u + 0.05, y0, y1, tief, (1, 0, 0.5, 0))
    w.seite("Creme", u - 0.05, y0, y1, 0.0, tief, False, (0.5, 0, 0.5, 0))
    w.seite("Creme", u + 0.05, y0, y1, 0.0, tief, True, (0.5, 0, 0.5, 0))


def lamellen(st, w, u0, u1, hoehen=(4.60, 8.35, 11.40, 12.80), fenster=(), offen=(), raster=0.41, tief=0.20, seed=0):
    """Senkrechte Stäbe vor farbigen Füllungen, waagerechte Bänder an den Höhen. fenster: [(Mitte u, Reihe)], offen: [(u0, u1, Reihe)] Gitter ohne Füllung"""
    n = max(1, int(round((u1 - u0) / raster)))
    b = (u1 - u0) / n
    reihen = list(zip(hoehen[:-1], hoehen[1:]))
    fen = {}                                     # Reihe: [(erstes, letztes Feld)]
    for um, r in fenster:
        k = int(round((um - u0) / b - 1.5))
        fen.setdefault(r, []).append((max(k, 0), min(k + 3, n)))
    auf = {}
    for a, e, r in offen:
        auf.setdefault(r, []).append((int(round((a - u0) / b)), int(round((e - u0) / b))))
    if st.s:
        w.recht("Lamellen", u0, u1, hoehen[0], hoehen[-1], 0.0)
        if st.s == 1:
            for i, y in enumerate(hoehen):
                w.recht("Creme", u0, u1, y - (0.08 if i else 0), y + (0.08 if i < len(hoehen) - 1 else 0), 0.05)
        for r, l in auf.items():
            for a, e in l:
                w.recht("Dunkel", u0 + a * b, u0 + e * b, reihen[r][0] + 0.1, reihen[r][1] - 0.1, 0.05)
    else:
        for r, (ya, ye) in enumerate(reihen):
            for k in range(n):
                if any(a <= k < e for a, e in fen.get(r, [])):
                    continue
                if any(a <= k < e for a, e in auf.get(r, [])):
                    w.recht("Dunkel", u0 + k * b, u0 + (k + 1) * b, ya, ye, -0.9, (0.3, 0, 0.5, 0))
                    continue
                z = zufall(seed + 3, w.seed, (k + (r * 5) % 7) // 2, r) * 0.6 + zufall(seed + 5, w.seed, k, r) * 0.4
                m = "FuellA" if z < 0.38 else ("FuellB" if z < 0.66 else "FuellC")
                w.recht(m, u0 + k * b, u0 + (k + 1) * b, ya, ye, 0.0, (0.72, 0, 0.5, 0))
        for k in range(n + 1):
            u = min(max(u0 + k * b, u0 + 0.05), u1 - 0.05)
            y = hoehen[0]
            for r, (ya, ye) in enumerate(reihen):      # Stäbe laufen durch und sparen nur die Fenster aus
                if any(a < k < e for a, e in fen.get(r, [])):
                    if ya > y:
                        staebe(w, u, y, ya, tief)
                    y = ye
            if hoehen[-1] > y:
                staebe(w, u, y, hoehen[-1], tief)
        for i, y in enumerate(hoehen):
            a, e = (y, y + 0.14) if i == 0 else ((y - 0.20, y) if i == len(hoehen) - 1 else (y - 0.07, y + 0.07))
            w.leiste("Creme", u0, u1, a, e, 0.0, tief + 0.03, "ou")
    for r, l in fen.items():
        ya, ye = reihen[r]
        ya, ye = ya + 0.22, min(ye, ya + 3.3) - 0.17
        for i, (a, e) in enumerate(l):
            ua, ue = u0 + a * b + 0.02, u0 + e * b - 0.02
            um, hb, z = (ua + ue) / 2, 1.25, zufall(w.seed, int(ua * 10), r)
            if st.s == 2:
                w.scheibe("Bueroglas", ua, ue, ya, ye, 0.08, um, hb, 0, z)
                continue
            if st.s == 1:
                w.recht("Rahmen", ua, ue, ya, ye, 0.07)
                w.scheibe("Bueroglas", ua + 0.1, ue - 0.1, ya + 0.1, ye - 0.1, 0.10, um, hb, 0, z)
                continue
            for p, q in ((ua, ua + 0.09), (ue - 0.09, ue)):
                w.leiste("Rahmen", p, q, ya, ye, 0.0, tief + 0.10, "lrou", (0.9, 0, 0.5, 0))
            for p, q in ((ya, ya + 0.10), (ye - 0.10, ye)):
                w.leiste("Rahmen", ua + 0.09, ue - 0.09, p, q, 0.0, tief + 0.10, "ou", (0.9, 0, 0.5, 0))
            w.leiste("Rahmen", ua + 0.36, ua + 0.42, ya + 0.1, ye - 0.1, 0.02, 0.09, "lr", (0.8, 0, 0.5, 0))
            w.scheibe("Bueroglas", ua + 0.09, ue - 0.09, ya + 0.10, ye - 0.10, 0.03, um, hb, 0, z)
            w.recht("FuellC", ua - 0.02, ue + 0.02, reihen[r][0], ya, 0.0, (0.7, 0, 0.5, 0))
            w.recht("FuellC", ua - 0.02, ue + 0.02, ye, reihen[r][1], 0.0, (0.6, 0, 0.5, 0))


def sprossen(w, u0, u1, y0, y1, nr, putz="Turmputz", tief=0.16, art=0, z=None, glas="Turmfenster"):
    """Zweiflügeliges weißes Holzfenster mit Kämpfer, Leibung im Putz der Wand"""
    st, um = w.st, (u0 + u1) / 2
    hb = 1.5
    z = zufall(w.seed, nr, int(y0 * 10)) if z is None else z
    if st.s == 2:
        w.scheibe(glas, u0, u1, y0, y1, 0.06, um, hb, art, z)
        return
    w.leibung(putz, u0, u1, y0, y1, tief)
    w.scheibe(glas, u0, u1, y0, y1, -tief + 0.02, um, hb, art, z)
    c, f = (0.9, 0, 0.5, 0), "Fensterweiss"
    k = y0 + (y1 - y0) * 0.66
    if st.s == 1:
        w.recht(f, um - 0.06, um + 0.06, y0, y1, -tief + 0.05, c)
        w.recht(f, u0, u1, k - 0.05, k + 0.05, -tief + 0.05, c)
        for a, e in ((u0, u0 + 0.08), (u1 - 0.08, u1)):
            w.recht(f, a, e, y0, y1, -tief + 0.04, c)
        return
    d0, d1 = -tief + 0.02, -tief + 0.08
    for a, e in ((u0, u0 + 0.09), (um - 0.065, um + 0.065), (u1 - 0.09, u1)):
        w.leiste(f, a, e, y0, y1, d0, d1, "lr", c)
    for a, e in ((y0, y0 + 0.09), (k - 0.05, k + 0.05), (y1 - 0.09, y1)):
        for p, q in ((u0 + 0.09, um - 0.065), (um + 0.065, u1 - 0.09)):
            w.leiste(f, p, q, a, e, d0, d1 - 0.01, "ou", c)


def sims(st, mat, P, profil, kanten=None, col=(0.95, 0, 0.5, 0)):
    """Gesims um einen Umriss: profil = [(Vorsprung, Höhe)] von unten nach oben, an den Ecken auf Gehrung"""
    m = len(P)
    kanten = range(m) if kanten is None else kanten
    if st.s == 2:
        profil = [profil[0], max(profil, key=lambda q: q[0]), profil[-1]]
    for (d0, y0), (d1, y1) in zip(profil[:-1], profil[1:]):
        if abs(d0 - d1) < 1e-6 and abs(y0 - y1) < 1e-6:
            continue
        A, B = versetzt(P, [d0] * m), versetzt(P, [d1] * m)
        unten = y1 - y0 < abs(d1 - d0) * 0.4 and d1 > d0
        for i in kanten:
            j = (i + 1) % m
            st.eck(mat, [(A[i][0], y0, A[i][1]), (A[j][0], y0, A[j][1]), (B[j][0], y1, B[j][1]), (B[i][0], y1, B[i][1])],
                   (col[0] * (0.6 if unten else 1.0),) + tuple(col[1:]))


def laden(w, u0, u1, y0, y1, breite=1.8, d=-0.35, glas="Bueroglas", kaempfer=None, tuer=None, art=1, nr=0, je=2, boden="Granit", mat="Pfeiler"):
    """Ladenfront: Leibung, Pfosten und Riegel, Schaufenster mit Raum dahinter. tuer: Mitten zweiflügeliger Türen"""
    st = w.st
    if st.s < 2:
        for u, r in ((u0, True), (u1, False)):
            w.seite(mat, u, y0, y1, d, 0, r, (0.7, 0, 0.5, 0))
        w.lage(mat, u0, u1, y1, d, 0, False, (0.5, 0, 0.5, 0.25))
        w.lage(boden, u0, u1, y0, d, 0, True, (0.8, 1, 0.5, 0))
    k = y0 + 2.95 if kaempfer is None else kaempfer
    ys = [y0, k, y1] if y1 - k > 0.45 else [y0, y1]
    w.glasfeld(u0, u1, ys, breite, d, art, glas, je, nr, 0.07, 0.10, None, [k] if len(ys) == 3 else None)
    for t in tuer or ():
        if st.s == 2:
            continue
        for a, e in ((t - 1.0, t - 0.92), (t - 0.05, t + 0.05), (t + 0.92, t + 1.0)):
            w.leiste("Rahmen", a, e, y0, y0 + 2.35, d, d + 0.14, "lr")
        w.leiste("Rahmen", t - 1.0, t + 1.0, y0 + 2.28, y0 + 2.42, d, d + 0.14, "ou")
        w.leiste("Rahmen", t - 1.0, t + 1.0, y0, y0 + 0.14, d, d + 0.12, "o")
        if st.s == 0:
            for s in (-0.13, 0.13):
                st.stab("Stahl", w.p(t + s, y0 + 0.75, d + 0.19), w.p(t + s, y0 + 1.45, d + 0.19), 0.018, 6)


def kugel(st, mat, o, r, n=8, m=5, col=(1, 0, 0.5, 1)):
    p = lambda j, i: np.array([math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.cos(math.pi * j / m), -math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n)])          # noqa: E731
    for j in range(m):
        for i in range(n):
            N = [p(j + 1, i), p(j + 1, i + 1), p(j, i + 1), p(j, i)]
            st.quad(mat, [np.array(o) + np.asarray(r) * q for q in N], N, None, col)


def krone(st, o, r, seed, blaetter=260):
    """Geschnittene Kugelkrone. Nah: dunkler Kern, darüber Blattbüschel mit den Normalen der Kugel, sonst schimmert jedes Blatt anders"""
    rn = np.random.default_rng(seed)
    o = np.array(o, float)
    n, m = (9, 6) if st.s == 0 else ((8, 5) if st.s == 1 else (6, 4))
    f = 0.90 + 0.16 * rn.random((m + 1, n))
    rr = r * (0.84 if st.s == 0 else 1.0)

    def p(j, i):
        a, b = math.pi * j / m, 2 * math.pi * (i % n) / n
        d = np.array([math.sin(a) * math.cos(b), math.cos(a), -math.sin(a) * math.sin(b)])
        return o + rr * (1.0 if j in (0, m) else f[j][i % n]) * d, d

    for j in range(m):
        for i in range(n):
            e = [p(j + 1, i), p(j + 1, i + 1), p(j, i + 1), p(j, i)]
            e = e if 0 < j < m - 1 else (e[:3] if j == 0 else [e[0], e[2], e[3]])
            st.quad("Laub", [q[0] for q in e], [q[1] for q in e], None, (0.25 if st.s == 0 else 0.75 - 0.45 * j / m, 0, 0.5, 0))
    if st.s:
        return
    for k in range(blaetter):                      # gleichmäßig über die Kugel (goldener Winkel), etwas gestreut
        y = 1 - 2 * (k + 0.5) / blaetter
        w = k * 2.39996 + rn.random() * 0.5
        d = np.array([math.sqrt(1 - y * y) * math.cos(w), y, -math.sqrt(1 - y * y) * math.sin(w)])
        g = d + (rn.random(3) - 0.5) * 1.1       # Blattebene kippt gegen die Kugel
        g /= np.linalg.norm(g)
        u = np.cross(g, rn.random(3) - 0.5)
        u /= np.linalg.norm(u)
        v = np.cross(g, u)
        c = o + d * r * (0.86 + 0.17 * rn.random())
        l, b = (0.13 + 0.06 * rn.random()) * r, (0.07 + 0.03 * rn.random()) * r
        st.quad("Laub", [c - u * l, c - v * b, c + u * l, c + v * b], [d] * 4, None, (float(np.clip(0.45 + 0.35 * y + 0.4 * (rn.random() - 0.3), 0.1, 1.0)), 0, 0.5, 0))


def waende(st, P, y0, y1, mat="K", zu=True):
    for i in range(len(P) if zu else len(P) - 1):
        a, b = P[i], P[(i + 1) % len(P)]
        if math.dist(a, b) > 1e-3:
            Wand(st, a, b).recht(mat, 0, math.dist(a, b), y0, y1)


def bauen(ziel, teile, kollision, nur=None):
    for name, bau in teile.items():
        if nur and name not in nur:
            continue
        knoten = {}
        for i, s in enumerate(("nah", "mittel", "fern")):
            st = Stufe(i)
            bau(st)
            knoten["%s_%s" % (name, s)] = st.n
        k = Stufe(0)
        kollision[name](k)
        k.n.teile = {"K": [q for l in k.n.teile.values() for q in l]}
        knoten[name + "_kollision"] = k.n
        schreibe("%s/%s.glb" % (ziel, name), knoten)
        print(name, {s: sum(len(q[0]) for l in n.teile.values() for q in l) // 3 for s, n in knoten.items()}, "Werkstoffe", sorted(knoten[name + "_nah"].teile))
