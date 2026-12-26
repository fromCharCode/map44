"""Einfriedung und Garten der Villa Ilgen: baut zaun_*.glb, mauern.glb und garten.json.

Eisenzaun auf Sandsteinsockel an beiden Straßen, Tor mit Pforte, Mauerstück mit Tafel, Hoftor an der Prellerstraße, Stützmauer der Auffahrt.
garten.json hält Wege, Bäume und Sträucher, gesetzt von scripts/blasewitz_ilgen.gd auf dem Gelände des Spiels.
Vorlagen: Aufnahmen der Commons-Kategorie "Villa Ilgen", Lage nach DOP 2009 und 2025, Höhen nach DGM1. Weltachsen, Nullpunkt ORT."""
import json
import math
import os
import sys

from bauteile import *  # noqa: F401,F403

ORT = np.array([4850.0, 0.0, -220.0])
EISEN, ROST = "Glatt#7e8482", "Glatt#6d5a4c"
SOCKEL, HELL, KAPPE, KALK, BRUCH = "Stein#786a57", "Stein#cdb994", "Altstein#5f574a", "Stein#cdc5b2", "Sockel#94815f"
F0 = st(0.4, 0.0)
KACHEL = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/414_5656/terrain.f32")
_g = np.fromfile(KACHEL, "<f4").reshape(2000, 2000)
_roh = _g.copy()

LOSCHWITZER = np.array([(4830.16, -205.38), (4882.77, -193.23)])
# Im Luftbild steht der Zaun an der Ecke 1,5 m weiter außen. Die Fahrbahn der Karte reicht dort aber zu weit an das Grundstück, die Fußgänger brauchen 2,3 m
PRELLER = np.array([(4825.93, -208.65), (4866.08, -256.67)])
ECKE = np.array([(4830.16, -205.38), (4826.65, -206.19), (4825.93, -208.65)])            # abgeschrägte Ecke mit heller Einfassung (DOP 2009, 2012, 2015, 2025)
HOCH = 1.40                                                 # oberer Riegel über dem Sockel


def h(x, z, g=None):
    """Gelände, zwischen den Metern gemittelt"""
    a, b = x - 3000.5, z + 1800 - 0.5                       # erste Zelle der Kachel: Ost 414000, Nord 5658000
    i, j = int(math.floor(b)), int(math.floor(a))
    u, w = b - i, a - j
    g = _g if g is None else g
    return float((g[i, j] * (1 - w) + g[i, j + 1] * w) * (1 - u) + (g[i + 1, j] * (1 - w) + g[i + 1, j + 1] * w) * u)


def punkt(P, s):
    """Lage und Richtung nach s Metern auf dem Linienzug"""
    P = np.asarray(P, float)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    i = int(min(max(np.searchsorted(l, s, "right") - 1, 0), len(P) - 2))
    d = (P[i + 1] - P[i]) / (l[i + 1] - l[i])
    return P[i] + d * (s - l[i]), d


def _grenze(x, z):
    """Höchste erlaubte Geländehöhe am Zaun oder None: Der Hügel an der Straßenecke läuft im Höhenmodell unter dem Zaun hindurch bis auf den Gehweg.
    Davor liegt der Boden auf Gehweghöhe, dahinter steigt er mit 32 Grad an"""
    P = np.array([(4838.0, -203.57), ECKE[1], ECKE[2], PRELLER[0] + (PRELLER[1] - PRELLER[0]) * 0.72])
    p, best = np.array([x, z]), None
    for i in range(3):
        d = P[i + 1] - P[i]
        a = float((p - P[i]) @ d / (d @ d))
        if (i == 0 and a < 0) or (i == 2 and a > 1):
            continue
        q = P[i] + d * min(max(a, 0.0), 1.0)
        n = np.array([d[1], -d[0]]) / np.linalg.norm(d)                 # nach außen
        l = float(np.linalg.norm(p - q))
        if best is None or l < best[0] - 1e-6:
            best = l, float((p - q) @ n), q, n
    if best is None or best[0] > 3.6 or (best[1] > 0 and best[0] > 2.6):
        return None
    l, seite, q, n = best
    fuss = h(*(q + n * 2.0), _roh)
    return fuss + 0.02 if seite > 0 or l < 0.6 else fuss + 0.05 + (l - 0.6) * 0.62


def absenken():
    """[x, z, Höhe] für das sichtbare Raster (Zellmitten) und das Kollisionsraster (Zellecken), nur wo das Gelände höher liegt"""
    aus = []
    for o in (0.5, 0.0):
        L = []
        for x in np.arange(4820 + o, 4862):
            for z in np.arange(-248 + o, -198):
                y = _grenze(x, z)
                if y is not None and h(x, z, _roh) > y + 0.01:
                    L.append([float(x), float(z), round(y, 3)])
        aus.append(L)
    for x, z, y in aus[0]:
        _g[int(z + 1800), int(x - 3000)] = y
    return aus


def laenge(P):
    return float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())


def gehweg(p, d, aussen):
    """geglättete Höhe des Gehwegs vor dem Zaun; aussen: +1, wenn die Straße links der Laufrichtung liegt"""
    q = np.array([d[1], -d[0]]) * aussen
    return float(np.mean([h(*(p + q * a + d * b)) for a in (0.9, 1.5) for b in (-3, -1.5, 0, 1.5, 3)]))


def ort(p, y):
    return v(p[0] - ORT[0], y, p[1] - ORT[2])


def leiste(n, mat, p, q, hoehe, breite, farbe=F0, ohne=""):
    """gerader Riegel von p nach q, Unterkante auf p und q"""
    d = q - p
    s = E(np.cross(UP, d)) * breite / 2
    o = UP * hoehe
    A, B = [p - s, p + s, p + s + o, p - s + o], [q - s, q + s, q + s + o, q - s + o]
    for i, k in enumerate("ulor"):
        if k not in ohne:
            j = (i + 1) % 4
            n.vieleck(mat, [A[i], A[j], B[j], B[i]], farbe)
    if "e" not in ohne:
        n.vieleck(mat, A[::-1], farbe)
        n.vieleck(mat, B, farbe)


def stab(s, oben=HOCH, krumm=0.0, unten=-0.03):
    """Rundstab mit Ring und Lanzenspitze; krumm: Neigung der verbogenen Spitze im Bogenmaß"""
    n = Netz()
    if s:
        r = 0.0095
        A = [(r * math.cos(a), r * math.sin(a)) for a in (0.5, 2.6, 4.7)]
        for i in range(3):
            (a, b), (c, d) = A[i], A[(i + 1) % 3]
            n.vieleck(EISEN, [v(c, unten, d), v(a, unten, b), v(a, oben + 0.03, b), v(c, oben + 0.03, d)], F0)
            n.vieleck(EISEN, [v(2 * c, oben + 0.03, 2 * d), v(2 * a, oben + 0.03, 2 * b), v(0, oben + 0.26, 0)], F0)
        return n
    r = 0.0085
    if not krumm:
        drehk(n, EISEN, (0, 0, 0), [(r, unten), (r, oben + 0.015), (0.024, oben + 0.045), (0.011, oben + 0.075), (0.018, oben + 0.105), (0.0, oben + 0.275)], 5, farbe=F0, knick=50)
        return n
    k = [(0, unten), (0, oben - 0.25)] + [(0.10 * (1 - math.cos(krumm * f)) / 0.6, oben - 0.25 + 0.10 / 0.6 * math.sin(krumm * f)) for f in (0.33, 0.66, 1.0)]
    d = np.array([math.sin(krumm), math.cos(krumm)])
    k += [tuple(np.array(k[-1]) + d * q) for q in (0.09, 0.12, 0.15, 0.18, 0.35)]
    rundstab(n, EISEN, [v(0, y, z) for z, y in k], [r] * 6 + [0.024, 0.011, 0.018, 0.001], 5, F0, kappen=False, knick=50)
    return n


ABSENKEN = absenken()


def pfosten(s, strebe):
    """Zaunpfosten mit Kugel und vier Schnecken, Strebe zum Garten (+z)"""
    n = Netz()
    if s:
        n.quader(EISEN, (0, HOCH / 2 + 0.05, 0), (0.05, HOCH + 0.16, 0.05), farbe=F0, ohne=("-y",))
        if s == 1:
            n.quader(EISEN, (0, HOCH + 0.20, 0), (0.07, 0.10, 0.07), farbe=F0)
            for x in (-1, 1):
                for y in (HOCH + 0.10, HOCH - 0.32):
                    n.vieleck(EISEN, [v(x * 0.03, y - 0.05, 0), v(x * 0.15, y - 0.05, 0), v(x * 0.15, y + 0.05, 0), v(x * 0.03, y + 0.05, 0)][::x], F0)
                    n.vieleck(EISEN, [v(x * 0.03, y - 0.05, 0), v(x * 0.15, y - 0.05, 0), v(x * 0.15, y + 0.05, 0), v(x * 0.03, y + 0.05, 0)][::-x], F0)
        return n
    drehk(n, EISEN, (0, 0, 0), [(0.036, -0.03), (0.036, 0.06), (0.024, 0.08), (0.024, HOCH - 0.05), (0.034, HOCH - 0.03), (0.034, HOCH + 0.06), (0.022, HOCH + 0.09), (0.022, HOCH + 0.17),
                                (0.036, HOCH + 0.180), (0.036, HOCH + 0.192), (0.024, HOCH + 0.198)], 7, farbe=F0, knick=48)
    kugel = [(0.058 * math.sin(w), HOCH + 0.254 - 0.063 * math.cos(w)) for w in np.linspace(0.35, math.pi, 11)]
    drehk(n, EISEN, (0, 0, 0), kugel, 16, farbe=F0, knick=70)                # Kugelknauf, aus der Nähe rund
    for x in (-1, 1):
        for y, a0, um in ((HOCH + 0.095, -2.2, 1.25), (HOCH - 0.31, 2.2, -1.25)):
            sp = spirale((0.095, y), 0.070, a0, um, 0.30, 11)
            sp = np.r_[[(0.022, y - 0.10 * np.sign(um))], sp]
            rundstab(n, EISEN, [v(x * a, b, 0) for a, b in sp], np.linspace(0.011, 0.008, len(sp)), 4, F0, kappen=False, n0=(0, 0, 1), knick=60)
    if strebe:
        rundstab(n, EISEN, [v(0, 0.95, 0.02), v(0, 0.45, 0.20), v(0, -0.45, 0.50)], 0.012, 5, F0, kappen=False)
    return n


def dreh(d, innen):
    """Achsen eines Zaunteils: x längs, z zum Garten"""
    z = np.array([-d[1], d[0]]) * innen
    x = np.array([z[1], -z[0]])
    return np.c_[v(x[0], 0, x[1]), UP, v(z[0], 0, z[1])]


def zaun(n, kol, s, P, aussen, a, b, sockel=0.38, feld=3.6, krumm=(), enden=(True, True), stein=None):
    """Zaun auf dem Linienzug P zwischen a und b Metern"""
    k = max(1, round((b - a) / feld))
    S = np.linspace(a, b, k + 1)
    ho = []
    for q in S:
        p, d = punkt(P, q)
        ho.append(max(gehweg(p, d, aussen) + sockel, h(*(p - np.array([d[1], -d[0]]) * aussen * 0.35)) + 0.10))
    ho = np.array(ho)
    y = lambda q: float(np.interp(q, S, ho))          # noqa: E731
    um = {}
    for f in range(k):
        # Sockel: Werkstücke mit offener Stoßfuge, in Bögen unterteilt
        gerade = np.linalg.norm(punkt(P, S[f])[1] - punkt(P, S[f + 1])[1]) < 1e-6
        Q = np.linspace(S[f], S[f + 1], 2 if gerade else 3 if s == 2 else 6)
        for i in range(len(Q) - 1):
            p0, d0 = punkt(P, Q[i] + (0.010 if i == 0 and s == 0 else 0))
            p1, d1 = punkt(P, Q[i + 1] - (0.010 if i == len(Q) - 2 and s == 0 else 0))
            ton = 0.42 + 0.38 * abs(math.sin(S[f] * 5.1 + P[0][0]))                # jeder Block anders verwittert, die Oberkante dunkel
            kante = 0.045 if s == 0 else 0.0
            stein, deck, breit = stein or SOCKEL, st(0.35, 0.0, 0.9) if stein == HELL else st(1.0, 0.0, 0.8), 0.36 if stein == HELL else 0.30
            leiste(n, stein, ort(p0, y(Q[i]) - 1.2), ort(p1, y(Q[i + 1]) - 1.2), 1.2 - kante, 0.30, st(ton, 0.0), "uo" if s == 0 else "ue")
            if s == 0:
                leiste(n, stein, ort(p0, y(Q[i]) - kante), ort(p1, y(Q[i + 1]) - kante), kante, breit, deck, "u")
            if kol is not None:
                leiste(kol, "Kollision", ort(p0, y(Q[i]) - 1.2), ort(p1, y(Q[i + 1]) - 1.2), 2.85, 0.16, (1, 0, 0, 1))
            for ry, rh in ((0.125, 0.030), (HOCH - 0.015, 0.030), (HOCH - 0.225, 0.030))[:3 if s < 2 else 2]:
                leiste(n, EISEN, ort(p0, y(Q[i]) + ry), ort(p1, y(Q[i + 1]) + ry), rh, 0.014, F0, "e")
        if s < 2:
            m = round((S[f + 1] - S[f]) / 0.13)
            for i in range(1, m):
                q = S[f] + (S[f + 1] - S[f]) * i / m
                p, d = punkt(P, q)
                w = 0.0
                for k0, k1 in krumm:
                    if k0 < q < k1:
                        w = 0.35 + 1.0 * abs(math.sin(q * 7.3))
                w = round(w * 4) / 4
                if (s, w) not in um:
                    um[(s, w)] = stab(s, krumm=w if s == 0 else 0.0)
                n.fuege(um[(s, w)], dreh(d, aussen), ort(p, y(q)))
    for i, q in enumerate(S):
        if (i == 0 and not enden[0]) or (i == k and not enden[1]) or s == 2:
            continue
        p, d = punkt(P, q)
        n.fuege(pfosten(s, True), dreh(d, aussen), ort(p, y(q)))
        if stein != HELL:                                   # eigener Stein unter jedem Pfosten, etwas vor der Flucht und über der Oberkante
            k = Netz()
            k.quader(SOCKEL, (0, -0.58, 0), (0.32, 1.24, 0.36), farbe=st(0.75, 0.0), ohne=("-y",))
            n.fuege(k, dreh(d, aussen), ort(p, y(q)))


def ecke(n, kol, s):
    """Abgeschrägte Straßenecke: helle Einfassung zwischen zwei Ecksteinen, danach der Zaun der Prellerstraße"""
    zaun(n, kol, s, ECKE[:2], 1, 0.0, laenge(ECKE[:2]), enden=(False, False))
    zaun(n, kol, s, ECKE[1:], 1, 0.0, laenge(ECKE[1:]), stein=HELL)
    zaun(n, kol, s, PRELLER, 1, 0.0, 22.6, enden=(False, True))
    d = (ECKE[2] - ECKE[1]) / np.linalg.norm(ECKE[2] - ECKE[1])
    for p in ECKE[1:]:
        k = Netz()
        k.quader(HELL, (0, -0.57, 0), (0.44, 1.26, 0.44), farbe=st(0.5, 0.0), ohne=("-y",))
        n.fuege(k, dreh(d, 1), ort(p, max(gehweg(p, d, 1) + 0.38, h(p[0] + 0.35, p[1] - 0.1) + 0.10)))


def pfeiler(n, kol, s, m, d, y0, b=0.44, hoch=2.20):
    """Torpfeiler aus Sandstein mit Sockel, Hals mit Knöpfen, Gesims und geschweifter Haube"""
    k = Netz()
    q = lambda a: [(-a, a), (a, a), (a, -a), (-a, -a)]          # noqa: E731
    a = b / 2
    ring(k, HELL, q(a), [(0.03, -0.8), (0.03, 0.42), (0.0, 0.45), (0.0, hoch)] if s == 0 else [(0.0, -0.8), (0.0, hoch)], st(0.5, 0.0))
    if s == 0:
        ring(k, HELL, q(a), [(0.0, hoch), (0.025, hoch + 0.015), (0.025, hoch + 0.04), (0.005, hoch + 0.055), (0.005, hoch + 0.25), (0.03, hoch + 0.28)], st(0.5, 0.0))
        for i in range(4):
            c, z = (1, 0, -1, 0)[i], (0, 1, 0, -1)[i]
            R = Rahmen((z * (a + 0.005), c * (a + 0.005)), (c, -z))
            for x in (-a * 0.55, a * 0.55):
                scheibe(k, HELL, R, [(x + 0.040 * math.cos(w), hoch + 0.155 + 0.040 * math.sin(w)) for w in np.arange(8) * TAU / 8], 0.0, 0.028, st(0.5, 0.0))
        ring(k, KAPPE, q(a), [(0.03, hoch + 0.28), (0.09, hoch + 0.33), (0.10, hoch + 0.385), (0.055, hoch + 0.40), (0.02, hoch + 0.44), (-0.03, hoch + 0.52), (-0.06, hoch + 0.56), (-0.22, hoch + 0.58)], st(0.9, 0.0))
        for z in (-1, 1):                                   # eingerollte Enden der Haube
            for x in (-1, 1):
                rundstab(k, KAPPE, [v(x * (a - 0.01), hoch + 0.45, z * (a + 0.02)), v(x * (a - 0.01), hoch + 0.45, z * (a - 0.10))], 0.042, 8, st(0.9, 0.0), n0=(0, 1, 0))
    else:
        ring(k, KAPPE, q(a), [(0.0, hoch + 0.25), (0.10, hoch + 0.35), (0.10, hoch + 0.40), (-0.05, hoch + 0.56), (-0.21, hoch + 0.58)], st(0.9, 0.0))
        ring(k, HELL, q(a), [(0.0, hoch), (0.0, hoch + 0.25)], st(0.5, 0.0))
    n.fuege(k, dreh(d, 1), ort(m, y0))
    if kol is not None:
        t = Netz()
        t.quader("Kollision", (0, 1.0, 0), (b + 0.06, 3.6, b + 0.06), farbe=(1, 0, 0, 1))
        kol.fuege(t, dreh(d, 1), ort(m, y0))


def fluegel(s, breite, zier=True, griff=1):
    """Torflügel von x = 0 (Angel) bis breite, Unterkante auf y = 0, z zum Garten"""
    n = Netz()
    hb = 0.30
    n.quader(EISEN, (breite / 2, 0.06 + hb / 2, 0), (breite, hb, 0.012), farbe=F0)
    yo = 1.72
    for y, r in ((0.06 + hb, 0.03), (0.52, 0.026), (yo - 0.22, 0.026), (yo, 0.03)):
        leiste(n, EISEN, v(0, y, 0), v(breite, y, 0), r, 0.016, F0, "e")
    for x in (0.0, breite):
        n.quader(EISEN, (x, 0.06 + (yo + 0.05) / 2, 0), (0.035, yo + 0.05, 0.035), farbe=F0)
        if s == 0:
            drehk(n, EISEN, (x, yo + 0.10, 0), [(0.018, 0), (0.034, 0.03), (0.034, 0.055), (0.0, 0.09)], 6, farbe=F0)
    m = round(breite / 0.125)
    mitte = breite / 2
    for i in range(1, m):
        x = breite * i / m
        if s < 2 and not (zier and abs(x - mitte) < 0.13):
            n.fuege(stab(s, yo, unten=0.36), None, v(x, 0, 0))
        elif s < 2:                                         # Stäbe in der Mitte enden über und unter der Zier
            k = stab(s, yo, unten=1.42)
            n.fuege(k, None, v(x, 0, 0))
            leiste(n, EISEN, v(x - 0.008, 0.36, 0), v(x + 0.008, 0.36, 0), 0.32, 0.016, F0, "e")
    if zier and s == 0:
        o = (mitte, 1.05)
        kreis = [v(o[0] + 0.095 * math.cos(w), o[1] + 0.145 * math.sin(w), 0) for w in np.linspace(0, TAU, 19)]
        rundstab(n, EISEN, kreis, 0.011, 5, F0, kappen=False, n0=(0, 0, 1))
        for sy in (-1, 1):
            rundstab(n, EISEN, [v(o[0], o[1] + sy * a, 0) for a in (0.145, 0.24, 0.32, 0.375)], [0.010, 0.012, 0.018, 0.001], 5, F0, kappen=False, n0=(0, 0, 1))
            for sx in (-1, 1):
                for r, oy, ox, um in ((0.058, 0.235, 0.075, 1.2), (0.040, 0.105, 0.150, 1.1)):
                    sp = np.r_[[(0.01, oy - 0.085)], spirale((ox, oy), r, -2.0, um, 0.3, 11)]
                    rundstab(n, EISEN, [v(o[0] + sx * a, o[1] + sy * b, 0) for a, b in sp], np.linspace(0.010, 0.007, len(sp)), 4, F0, kappen=False, n0=(0, 0, 1), knick=60)
    if griff and s == 0:
        x = breite - 0.05
        n.quader(EISEN, (x, 1.03, 0), (0.07, 0.17, 0.05), farbe=F0)
        rundstab(n, ROST, [v(x, 1.06, -0.03), v(x, 1.06, -0.075), v(x - 0.12, 1.06, -0.075)], 0.010, 5, F0)
    return n


def tor(n, kol, s, m, d, x, y0, breite, winkel, richtung, zier=True, griff=1):
    """setzt einen Flügel: Angel bei x auf der Torlinie, winkel öffnet zum Garten, richtung +1 schlägt nach +x"""
    f = fluegel(s, breite, zier, griff)
    M = dreh(d, 1)
    w = winkel * richtung
    c, si = math.cos(w), math.sin(w)
    D = np.array([[c, 0, -si], [0, 1, 0], [si, 0, c]])
    if richtung < 0:
        D = D @ np.diag([-1.0, 1.0, -1.0])
    n.fuege(f, M @ D, ort(np.asarray(m) + np.array([M[0, 0], M[2, 0]]) * x, y0))
    if kol is not None:
        t = Netz()
        t.quader("Kollision", (breite / 2, 0.95, 0), (breite, 1.8, 0.05), farbe=(1, 0, 0, 1))
        kol.fuege(t, M @ D, ort(np.asarray(m) + np.array([M[0, 0], M[2, 0]]) * x, y0))


def mauer(n, kol, s, P, unten, oben, dicke, mat, decke, ueber=0.05, dh=0.10, farbe=None, fuge=1.0):
    """freie Mauer längs P (beide Seiten sichtbar) mit Abdeckplatte; oben: Höhe je Punkt"""
    P = np.asarray(P, float)
    T = E(np.gradient(P, axis=0))
    q = np.c_[-T[:, 1], T[:, 0]]
    farbe = farbe or st(0.6, fuge)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for sg in (-1, 1):
        A = P + q * sg * dicke / 2
        B = P + q * sg * (dicke / 2 + ueber)
        for i in range(len(P) - 1):
            j = i + 1
            w = [ort(A[i], unten), ort(A[j], unten), ort(A[j], oben[j] - dh), ort(A[i], oben[i] - dh)]
            uv = np.array([(l[i], unten), (l[j], unten), (l[j], oben[j]), (l[i], oben[i])]) * (2.6 if mat == BRUCH else 1.0)
            aussen = v(q[i][0], 0, q[i][1]) * sg
            for F, m_, u_, a_ in ((w, mat, uv, aussen), ([ort(B[i], oben[i] - dh), ort(B[j], oben[j] - dh), ort(B[j], oben[j]), ort(B[i], oben[i])], decke, None, aussen),
                                  ([ort(A[i], oben[i] - dh), ort(A[j], oben[j] - dh), ort(B[j], oben[j] - dh), ort(B[i], oben[i] - dh)], decke, None, -UP)):
                if np.dot(np.cross(F[1] - F[0], F[2] - F[0]), a_) < 0:
                    F, u_ = F[::-1], None if u_ is None else u_[::-1]
                n.vieleck(m_, F, farbe if m_ == mat else st(0.7, 0.0), u_)
    for i in range(len(P) - 1):
        a, b = (P + q * (dicke / 2 + ueber)), (P - q * (dicke / 2 + ueber))
        F = [ort(a[i], oben[i]), ort(a[i + 1], oben[i + 1]), ort(b[i + 1], oben[i + 1]), ort(b[i], oben[i])]
        n.vieleck(decke, F if np.cross(F[1] - F[0], F[2] - F[0])[1] > 0 else F[::-1], st(0.7, 0.0))
        if kol is not None:
            leiste(kol, "Kollision", ort(P[i], unten), ort(P[i + 1], unten), (oben[i] + oben[i + 1]) / 2 - unten, dicke, (1, 0, 0, 1))
    for i, sg in ((0, -1), (-1, 1)):
        a, b = P[i] + q[i] * dicke / 2, P[i] - q[i] * dicke / 2
        F = [ort(a, unten), ort(b, unten), ort(b, oben[i]), ort(a, oben[i])]
        w = v(T[i][0], 0, T[i][1]) * sg
        n.vieleck(mat, F if np.dot(np.cross(F[1] - F[0], F[2] - F[0]), w) > 0 else F[::-1], farbe)


# Tor an der Loschwitzer Straße: Pfeilermitten in Metern ab dem Anfang der Zauntrasse
def lo(x):
    return (x - LOSCHWITZER[0][0]) / punkt(LOSCHWITZER, 1)[1][0]


PF = [lo(4870.00), lo(4871.62), lo(4875.05)]
MA = [lo(4879.20), lo(4883.75)]


def teil_loschwitzer(s, kol, n, west):
    L = LOSCHWITZER
    if west:
        zaun(n, kol, s, L, -1, 0.0, PF[0] - 0.22, enden=(True, False))
        return
    zaun(n, kol, s, L, -1, PF[2] + 0.22, MA[0], enden=(False, False), sockel=0.34)


def teil_tor(s, kol, n):
    L = LOSCHWITZER
    d = punkt(L, 1)[1]
    yb = [gehweg(punkt(L, q)[0], d, -1) for q in PF]
    e = -d                                                  # dreh(e, 1): x nach Westen, z zum Garten
    for q, y, b in zip(PF, yb, (0.44, 0.50, 0.46)):
        pfeiler(n, kol, s, punkt(L, q)[0], e, y, b)
    x = lambda q: PF[1] - q          # noqa: E731
    m = punkt(L, PF[1])[0]
    a0, a1 = x(PF[0]) - 0.24, 0.27
    tor(n, kol, s, m, e, a0, yb[0], a0 - a1, 1.48, -1, zier=False)                       # Pforte, steht offen
    b0, b1 = -0.27, x(PF[2]) + 0.25
    w = (b0 - b1) / 2 - 0.01
    tor(n, kol, s, m, e, b0, yb[1], w, 0.0, -1, griff=0)
    tor(n, kol, s, m, e, b1, yb[1], w, 0.0, 1)


def teil_mauer(s, kol, n):
    """geschlossenes Mauerstück aus hellen Platten mit fünf Nuten und Bronzetafel, daneben der dunkle Pfeiler des Nachbarn"""
    L = LOSCHWITZER
    d = punkt(L, 1)[1]
    p, q = punkt(L, MA[0])[0], punkt(L, MA[1])[0]
    y = gehweg((p + q) / 2, d, -1)
    R = Rahmen(tuple(ort(p, 0)[[0, 2]]), tuple(d))
    b = MA[1] - MA[0]
    f = st(0.45, 0.0)
    block(n, KALK, R, 0, b, y + 0.42, y + 1.93, 0.15, f, 0.0, ohne="o")
    block(n, SOCKEL, R, 0, b, y - 0.8, y + 0.42, 0.17, st(0.7, 0.0))
    R2 = Rahmen(tuple(ort(q, 0)[[0, 2]]), tuple(-d))        # Gartenseite
    block(n, KALK, R2, 0, b, y - 0.8, y + 1.93, 0.15, f, 0.0, ohne="o")
    um = [tuple(ort(a, 0)[[0, 2]]) for a in (p, q)]
    nn = np.array([-d[1], d[0]])
    e = [np.array(um[0]) + nn * 0.15, np.array(um[1]) + nn * 0.15, np.array(um[1]) - nn * 0.15, np.array(um[0]) - nn * 0.15]
    ring(n, "Altstein#8b8069", e, [(0.0, y + 1.93), (0.05, y + 1.95), (0.06, y + 1.99), (0.09, y + 2.01), (0.09, y + 2.07), (0.0, y + 2.10), (-0.149, y + 2.105)] if s == 0 else [(0.0, y + 1.93), (0.09, y + 2.0), (0.09, y + 2.07), (-0.149, y + 2.10)], st(0.7, 0.0))
    if s == 0:
        for i in range(5):
            x = b * (i + 1) / 6
            n.vieleck("Altstein#9a7f55", [R.p(x - 0.014, y + 0.60, -0.153), R.p(x + 0.014, y + 0.60, -0.153), R.p(x + 0.014, y + 1.80, -0.153), R.p(x - 0.014, y + 1.80, -0.153)], F0, None, R.a)
        x = b * 2 / 6
        block(n, "Glatt#3a332c", R, x - 0.27, x + 0.27, y + 1.32, y + 1.62, 0.022, F0, -0.15, 0.006)
        for i, (w, z) in enumerate(((0.21, 1.565), (0.22, 1.505), (0.21, 1.445), (0.21, 1.405))):       # Zeilen nur als Streifen, ohne lesbaren Text
            block(n, "Glatt#8d7a55", R, x - w, x + w, y + z - (0.012 if i == 1 else 0.007), y + z + (0.012 if i == 1 else 0.007), 0.003, F0, -0.172)
    if kol is not None:
        leiste(kol, "Kollision", ort(p, y - 0.8), ort(q, y - 0.8), 2.9, 0.34, (1, 0, 0, 1))
    m = punkt(L, MA[0] - 1.3)[0] - nn * 1.3                 # Fahnenmast hinter dem Zaun
    drehk(n, "Glatt#c4c7c6", ort(m, h(*m) - 0.3), [(0.055, 0), (0.05, 3.0), (0.032, 9.0), (0.06, 9.04), (0.06, 9.12), (0.0, 9.16)], (8, 5, 3)[s], farbe=F0)
    m = punkt(L, MA[1] + 0.32)[0]
    k = Netz()
    ring(k, "Altstein#7a6a51", [(-0.30, 0.24), (0.30, 0.24), (0.30, -0.24), (-0.30, -0.24)], [(0.02, -0.8), (0.02, 0.45), (0.0, 0.46), (0.0, 1.05), (0.012, 1.07), (0.0, 1.09), (0.0, 1.62), (0.05, 1.66), (0.05, 1.98), (0.0, 2.10), (-0.23, 2.12)], st(0.9, 0.0))
    n.fuege(k, dreh(-d, 1), ort(m, y))
    if kol is not None:
        t = Netz()
        t.quader("Kollision", (0, 0.65, 0), (0.62, 2.9, 0.5), farbe=(1, 0, 0, 1))
        kol.fuege(t, dreh(-d, 1), ort(m, y))


HOF = [np.array((4866.35, -256.98)), np.array((4868.85, -259.97))]
TAFELN = [np.array((4869.05, -260.21)), np.array((4871.25, -262.84))]
STUECK = np.array([(4871.35, -262.96), (4875.42, -268.95)])


def teil_hof(s, kol, n):
    """Hoftor an der Prellerstraße mit offenen Flügeln, helle Wandtafeln und das Zaunstück bis zum Podest des Pavillons"""
    d = E(HOF[1] - HOF[0])
    y = [gehweg(p, d, 1) for p in HOF]
    for p, yy in zip(HOF, y):
        pfeiler(n, kol, s, p, d, yy, 0.46, 2.05)
    b = float(np.linalg.norm(HOF[1] - HOF[0])) - 0.5
    tor(n, kol, s, HOF[0], d, 0.25, y[0], b / 2, 1.75, 1)
    tor(n, kol, s, HOF[1], d, -0.25, y[1], b / 2, 1.60, -1)
    if s == 0:                                              # Laterne auf dem Pfeiler
        o = ort(HOF[0], y[0] + 2.05 + 0.57)
        drehk(n, "Glatt#3c3f3e", o, [(0.06, 0), (0.03, 0.05), (0.03, 0.10)], 8, farbe=F0)
        ellips(n, "Glatt#c9c6b8", o + UP * 0.20, v(0.11, 0, 0), v(0, 0.11, 0), v(0, 0, 0.11), 10, 6, False, F0)
    k = 3
    for i in range(k):
        a, c = TAFELN[0] + (TAFELN[1] - TAFELN[0]) * i / k, TAFELN[0] + (TAFELN[1] - TAFELN[0]) * (i + 1) / k - d * 0.012
        yy = gehweg((a + c) / 2, d, 1)
        leiste(n, "Stein#b9b6ac", ort(a, yy - 0.5), ort(c, yy - 0.5), 1.62, 0.12, st(0.2, 0.0), "u")
        if kol is not None:
            leiste(kol, "Kollision", ort(a, yy - 0.5), ort(c, yy - 0.5), 1.62, 0.14, (1, 0, 0, 1))
    zaun(n, kol, s, STUECK, 1, 0.0, laenge(STUECK), feld=3.4, enden=(True, True))


AUFFAHRT_N = kurve([(4882.0, -238.7), (4878.0, -239.25), (4874.5, -239.6), (4872.4, -239.35), (4870.75, -238.45)], 4)
RONDELL = [(4868.45 + 1.75 * math.cos(w), -239.55 - 1.75 * math.sin(w)) for w in np.linspace(-0.45, math.pi + 0.15, 15)]
AUFFAHRT_W = kurve([(4866.6, -239.3), (4865.0, -239.9), (4864.1, -241.4), (4863.9, -243.4), (4864.0, -245.4)], 4)
AUFFAHRT_S = kurve([(4860.9, -239.2), (4862.2, -237.3), (4863.6, -236.1), (4865.3, -235.3), (4867.0, -234.95)], 4)


def fahrbahn(p):
    """Höhe der Auffahrt neben der Mauer: die höchste Stelle im Umkreis"""
    return max(h(p[0] + a, p[1] + b) for a in (-0.8, 0, 0.8) for b in (-0.8, 0, 0.8))


def teil_auffahrt(s, kol, n):
    for P, zu in ((AUFFAHRT_N, 0.16), (AUFFAHRT_W, 0.16), (AUFFAHRT_S, 0.14)):
        P = P if s == 0 else P[[0, len(P) // 2, -1]] if s == 2 else P[::2] if len(P) % 2 else np.r_[P[::2], P[-1:]]
        o = np.array([fahrbahn(p) + zu for p in P])
        o = np.convolve(np.r_[o[:1], o[:1], o, o[-1:], o[-1:]], np.ones(5) / 5, "valid")
        mauer(n, kol, s, P, 0.4, o, 0.34, BRUCH, "Altstein#a39a86")
    P = np.array(RONDELL[::(1, 2, 7)[s]])
    mauer(n, kol, s, P, 0.4, np.full(len(P), 2.72), 0.34, BRUCH, "Altstein#a39a86")


TEILE = {
    "zaun_a": lambda s, k, n: teil_loschwitzer(s, k, n, True),
    "zaun_b": lambda s, k, n: ecke(n, k, s),
    "zaun_c": lambda s, k, n: zaun(n, k, s, PRELLER, 1, 22.6, 42.6, krumm=((27.6, 28.9), (30.6, 34.1)), enden=(False, True)),
    "zaun_d": lambda s, k, n: zaun(n, k, s, PRELLER, 1, 42.6, laenge(PRELLER) - 0.05, enden=(False, False)),
    "tor": lambda s, k, n: (teil_tor(s, k, n), teil_loschwitzer(s, k, n, False), teil_mauer(s, k, n)),
    "hof": teil_hof,
    "auffahrt": teil_auffahrt,
}

# Wege: Art, Breite, Mittellinie
_lx, _lz = np.array([0.97321, 0.22992]), np.array([-0.22992, 0.97321])


def _hof(l, t):
    """Punkt vor dem Haus: l Meter längs der Gartenfront, t Meter davor"""
    return tuple(np.round(np.array([4852.63, -216.88]) + _lx * l + _lz * t, 2).tolist())


_tm, _tn = (HOF[0] + HOF[1]) / 2, np.array([0.763, 0.646])                # Mitte des Hoftors, einwärts
WEGE = [
    ("kies", 1.5, [_hof(-17.0, 7.9), _hof(0.0, 7.9), _hof(23.4, 7.9)]),       # gerade vor der Freitreppe entlang
    ("kies", 1.5, [(4870.55, -196.1), (4871.1, -197.2), (4872.4, -199.2), (4873.8, -205), _hof(23.0, 1.0), _hof(23.1, -6.0), _hof(23.1, -14.0), _hof(22.7, -20.0), (4880.2, -236.5)]),
    ("kies", 2.6, [(4873.15, -195.55), (4873.5, -199.5), (4873.8, -204)]),
    ("kies", 1.2, [_hof(-2.6, 7.6), (4848.6, -215), (4850.2, -224), (4852.6, -235), (4855.6, -242.4)]),
    ("kies", 3.2, [(4855.2, -244.4), (4858.6, -243.6), (4861.6, -241.6), (4863.6, -238.4), (4867.0, -237.0), (4871.0, -236.6), (4875.0, -237.2), (4879.0, -237.4), (4884.0, -238.0)]),
    ("pflaster", 3.0, [tuple(_tm - _tn * 0.22), tuple(_tm + _tn * 1.6), (4873.0, -256.9), (4877.0, -254.6), (4883.0, -249.6), (4887.6, -244.6), (4887.0, -240.0), (4883.0, -237.8)]),
]
_te = np.array([0.646, -0.763])                                       # Richtung der Prellerstraße
FLAECHEN = [("kies", [_hof(6.0, 6.3), _hof(15.4, 6.3), _hof(15.4, 8.65), _hof(6.0, 8.65)]),                   # Vorplatz der Freitreppe
            ("pflaster", [tuple(_tm + _tn * a + _te * b) for a, b in ((-0.95, -1.72), (1.9, -1.72), (1.9, 1.72), (-0.95, 1.72))])]      # Durchfahrt bis an den Gehweg

# Efeubeet hinter dem Zaun der Prellerstraße und der Ecke (Luftbilder: durchgehend dunkles Grün)
_pd = (PRELLER[1] - PRELLER[0]) / np.linalg.norm(PRELLER[1] - PRELLER[0])
_pn = np.array([-_pd[1], _pd[0]])                                                       # zum Garten
_beet = lambda s: 1.60 - 0.50 * s / 46.0                                                # noqa: E731
BEET = [[tuple(PRELLER[0] + _pd * a + _pn * 0.13), tuple(PRELLER[0] + _pd * b + _pn * 0.13), tuple(PRELLER[0] + _pd * b + _pn * _beet(b)), tuple(PRELLER[0] + _pd * a + _pn * _beet(a))]
        for a, b in ((0.2, 23.0), (23.0, 46.0))]
_ed = (ECKE[1] - ECKE[2]) / np.linalg.norm(ECKE[1] - ECKE[2])
_en = np.array([_ed[1], -_ed[0]])
BEET.append([tuple(ECKE[2] + _ed * a + _en * t) for a, t in ((0.2, 0.15), (2.4, 0.15), (2.4, 1.7), (0.2, 1.7))])
FLAECHEN += [("beet", q) for q in BEET]


def _im(q, x, z):
    c = False
    for (ax, az), (bx, bz) in zip(q, q[1:] + q[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            c = not c
    return c


# x, z, Drehung, Größe
EFEU = [(x, z, (i * 2.399 + k * 1.1) % 6.283, 0.95 + 0.35 * ((i * 7 + k * 3) % 5) / 4) for i in range(80) for k in range(90)
        for x, z in [(4824.0 + 0.62 * i + 0.2 * (k % 2), -205.5 - 0.62 * k)]
        if (any(_im(q, x, z) for q in BEET) or ((x - 4829.6) / 3.6) ** 2 + ((z + 208.6) / 2.6) ** 2 < 1)
        and all((np.array([x, z]) - o) @ q > 0.65 for o, q in ((PRELLER[0], _pn), (ECKE[2], _en), (ECKE[1], np.array([0.225, -0.975]))))]      # Ranken bleiben hinter dem Sockel

# Bäume: x, z, Höhe, Nadelbaum, Kronenhalbmesser, Modell
BAEUME = [
    (4868.3, -198.7, 15.5, 1, 4.0, "kiefer_a"), (4834.2, -207.2, 4.8, 0, 2.3, "obst_a"), (4868.5, -239.6, 11.0, 0, 4.2, "ahorn_b"), (4879.4, -204.6, 6.0, 0, 2.2, "ahorn_b"),
    (4843.4, -213.8, 13.0, 0, 4.0, "linde_a"), (4852.5, -239.3, 9.5, 0, 3.6, "ahorn_b"), (4869.7, -255.2, 17.3, 0, 5.8, "linde_a"),
    (4866.6, -246.0, 6.0, 0, 2.6, "obst_a"), (4883.4, -250.6, 9.5, 1, 3.0, "fichte_a"), (4887.0, -210.5, 12.5, 1, 3.4, "fichte_a"), (4885.5, -221.0, 11.0, 0, 4.0, "ahorn_b"),
    (4832.2, -214.9, 8.5, 0, 3.0, "linde_b")]
BEHALTEN = [(4883.5, -195.5), (4895.5, -199.5), (4874.5, -263.5), (4891.5, -218.5), (4896.5, -233.5), (4884.5, -260.5), (4891.5, -228.5)]

# Sträucher: Modell, x, z, Breite, Höhe
STRAEUCHER = [
    ("strauch_b", 4837.0, -205.2, 2.4, 1.9), ("strauch_b", 4839.2, -204.6, 2.3, 1.7), ("strauch_b", 4841.6, -204.2, 2.4, 1.8), ("strauch_b", 4844.2, -203.6, 2.2, 1.6), ("buchs_a", 4846.4, -203.0, 1.7, 1.4),
    ("strauch_b", 4832.0, -209.4, 2.4, 2.0), ("strauch_a", 4830.7, -211.8, 3.0, 2.8), ("strauch_a", 4833.4, -214.8, 3.0, 2.6),
    ("strauch_b", 4877.6, -199.4, 2.3, 1.9), ("strauch_b", 4880.3, -199.0, 2.5, 2.1), ("strauch_a", 4882.6, -200.6, 3.2, 3.0), ("strauch_a", 4884.8, -204.0, 3.2, 3.0), ("strauch_b", 4871.6, -210.6, 1.9, 1.5),
    ("strauch_a", 4838.6, -221.0, 3.0, 2.8), ("strauch_b", 4841.8, -224.9, 2.2, 1.1), ("strauch_b", 4845.2, -227.6, 2.0, 1.0), 
    ("strauch_a", 4872.4, -262.0, 2.6, 2.4), ("strauch_b", 4880.8, -245.0, 2.6, 2.2), ("strauch_a", 4884.4, -243.6, 3.0, 2.8), ("strauch_b", 4866.8, -242.0, 1.6, 1.2), ("strauch_b", 4871.6, -241.0, 1.7, 1.2)]
STRAEUCHER += [("hecke_a", 4870.0 + 0.62 * i, -260.6 - 0.74 * i, 1.0, 1.35) for i in range(4)]
# Rhododendren am vorderen Rand des Wegs, vor den Thujen
STRAEUCHER += [("strauch_b", *_hof(l, t), b, c) for l, t, b, c in ((-5.2, 10.3, 2.4, 1.7), (-3.1, 10.7, 2.5, 1.8), (-1.0, 10.2, 2.3, 1.6), (1.1, 10.6, 2.5, 1.7), (3.1, 10.2, 2.2, 1.5), (17.2, 10.3, 2.4, 1.6), (19.2, 10.7, 2.5, 1.7), (21.0, 10.2, 2.2, 1.5))]
# Thujen: x, z, Breite, Höhe, je Seite der Freitreppe eine große. Dicht belaubte Kugeln übereinander, nach oben schmaler; die sechste Zahl hebt sie über den Boden
THUJEN = [(*_hof(1.6, 4.7), 3.5, 7.0), (*_hof(17.4, 4.4), 3.3, 7.0), (*_hof(21.4, 4.2), 2.6, 5.4)]
# Eiben beidseits der Front zur Prellerstraße, die Mitte bleibt frei (Foto 1613); bis zum Boden belaubt
EIBEN = [(4849.2, -232.9, 3.4, 7.2), (4846.3, -217.4, 3.5, 6.6)]
STRAEUCHER += [("strauch_b", x + a * b, z + e * b, b * f, c * 0.40, c * g) for x, z, b, c in EIBEN
               for a, e, f, g in ((0, 0, 1.0, 0.0), (0.12, -0.10, 0.96, 0.16), (-0.10, 0.08, 0.86, 0.32), (0.06, 0.05, 0.66, 0.48), (0, 0, 0.42, 0.62))]
# Hügel an der Straßenecke: Rhododendren, darunter Efeu (Foto 200, siehe EFEU)
STRAEUCHER += [("strauch_b", x, z, b, c) for x, z, b, c in ((4829.0, -207.6, 2.3, 1.7), (4831.2, -207.0, 2.5, 1.8), (4829.4, -210.0, 2.4, 1.8), (4831.8, -209.9, 2.6, 2.0), (4833.6, -211.6, 2.2, 1.6), (4836.2, -208.2, 2.2, 1.5))]
STRAEUCHER += [("buchs_a", x + 0.05 * i * b, z - 0.04 * i * b, b * (0.94, 1.0, 0.95, 0.80, 0.54)[i], c * 0.36, c * (0.0, 0.15, 0.32, 0.48, 0.63)[i]) for x, z, b, c in THUJEN for i in range(5)]
# Bepflanzung der blauen Schalen auf den Treppenwangen: Modell, x, y, z, Breite, Höhe
SCHALEN = [(a, *(np.array([4852.63, -216.88]) + _lx * (10.715 + sg * 4.115) + _lz * z), 3.20 + y, b, c) for sg in (-1, 1)
           for y, z, l in ((0.21, 3.92, (("buchs_a", 0.50, 0.50),)), (-0.36, 5.18, (("grass_tall", 0.62, 0.85), ("polster_rot", 0.42, 0.26))), (-0.83, 6.42, (("polster_rot", 0.56, 0.36), ("grass_tall", 0.50, 0.62)))) for a, b, c in l]
UMRISS = [(4826.0, -208.6), (4826.7, -206.1), (4883.6, -192.3), (4888, -212), (4891.5, -232), (4891, -246), (4876.2, -268.2), (4866.4, -256.6)]


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WURZEL, "godot", "assets", "models", "blasewitz", "ilgen")
    for name, f in TEILE.items():
        kn, kol = {}, Netz()
        for s, nm in enumerate(("nah", "mittel", "fern")):
            n = Netz()
            f(s, kol if s == 0 else None, n)
            if s < 2 and not name.startswith("zaun"):
                verdeckung(n, (16, 12)[s], 1.2)
            kn[f"{name}_{nm}"] = n
        kn[f"{name}_kollision"] = kol
        schreibe(os.path.join(ziel, name + ".glb"), kn)
    r = lambda P: [[round(float(a), 2) for a in p] for p in P]          # noqa: E731
    with open(os.path.join(ziel, "garten.json"), "w") as f:
        json.dump({"414_5656": {"umriss": r(UMRISS), "behalten": r(BEHALTEN), "wege": [[a, b, r(kurve(P, 4))] for a, b, P in WEGE], "flaechen": [[a, r(P)] for a, P in FLAECHEN], "baeume": [list(b) for b in BAEUME],
                                "straeucher": [[q[0], *(round(float(w), 2) for w in q[1:])] for q in STRAEUCHER], "absenken": ABSENKEN, "efeu": [[round(float(w), 2) for w in q] for q in EFEU], "schalen": [[q[0], *(round(float(w), 2) for w in q[1:])] for q in SCHALEN]}}, f, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
