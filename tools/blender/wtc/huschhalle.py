"""Huschhalle am Dreikaiserhof in Löbtau, Tharandter Straße 1: frühere Wartehalle der Straßenbahn, heute Imbiss und Kneipe.

Achsen: x entlang der Straßenfront von Nord nach Süd, y Höhe über dem Boden des Laubengangs, z zur Tharandter Straße hin. Der Nullpunkt liegt an
der Nordwestecke des geschlossenen Raums. Der Umriss der Karte (13,6 x 7,3 m) ist nur dieser Raum, das Dach deckt davor noch den offenen
Laubengang. Dachkante und First stammen aus dem Orthophoto und dem LoD2, Höhen und Teilung der Front aus freien Fotos von 2020 und 2022.
Aufruf: python tools/blender/wtc/huschhalle.py godot/assets/models/wtc
"""
import math
import sys

import numpy as np

from wandbau import FERN, UP, VORN, Stufe, Wand, schreibe, schrift, zeile, zufall

LX, LZ = 13.6, 7.28                          # geschlossener Raum
GANG = 2.30                                  # Tiefe des Laubengangs bis zur Außenkante der Pfeiler
TR = (-0.75, 14.35, -7.85, 2.95)             # Dachkante: x0, x1, z0, z1
FX, FZ, FH = (4.40, 9.20), -2.45, 5.85       # First
TH = 3.44                                    # Oberkante der Traufe
KNICK = 0.70                                 # ab hier läuft das Dach flacher aus
BALKEN, DECKE = 3.02, 3.16
PF = 0.54                                    # Sandsteinpfeiler an den Ecken
SAEULEN = [PF / 2 + k * (LX - PF) / 6 for k in range(1, 6)]
SZ = GANG - 0.27                             # Achse der Säulen

FERN.update({
    "Gratblech": (0.270, 0.275, 0.270), "Waschbeton": (0.190, 0.175, 0.155), "Markisenweiss": (0.480, 0.450, 0.385), "Gardine": (0.470, 0.440, 0.370),
    "Messing": (0.420, 0.270, 0.080),
    "Zink": (0.230, 0.245, 0.255),
    "Schiefer": (0.040, 0.042, 0.047), "Putzcreme": (0.540, 0.390, 0.255), "Sockelgruen": (0.028, 0.140, 0.102), "Saeulengruen": (0.100, 0.285, 0.222),
    "Holzbraun": (0.058, 0.033, 0.021), "Tischholz": (0.400, 0.245, 0.120), "Markisengelb": (0.610, 0.350, 0.085), "Bannergruen": (0.012, 0.085, 0.072),
    "Schildweiss": (0.640, 0.650, 0.640), "Schildrot": (0.400, 0.022, 0.018), "Rotglas": (0.480, 0.020, 0.014), "Tuergruen": (0.012, 0.050, 0.040),
    "Pfeilerstein": (0.345, 0.290, 0.205), "Terrazzo": (0.165, 0.160, 0.150), "Speisekarte": (0.600, 0.530, 0.330), "Schwarz": (0.012, 0.012, 0.013),
})
VORN["Kneipenglas"] = 0.11

# Lichter bei Nacht: Ort, Stärke. Sie beleuchten nur die Eckpunkte dieses Modells. Wie auf dem Nachtfoto kommt das Licht von Schriftzug, Aushang,
# Speisetafel und Ausgabe; von den Wandlaternen brennt nur die am Eingang
LAMPEN = [((10.08, 2.72, 0.32), 0.55), ((9.0, 1.8, 0.32), 0.16), ((12.35, 1.65, 0.35), 0.42), ((2.43, 2.72, 0.34), 0.24), ((10.1, 1.6, 0.25), 0.16),
          ((-0.45, 2.7, -4.9), 0.32)]


def schein(p, n):
    """Kunstlicht an einem Punkt als COLOR.a. Der Shader quadriert den Wert, deshalb hier die Wurzel"""
    e = 0.0
    for o, k in LAMPEN:
        d = np.array(o) - p
        r2 = float(d @ d)
        c = float(d @ n) / math.sqrt(r2 + 1e-6)
        e += k * max(0.35 * c + 0.18, c, 0.0) / (r2 + 0.16)
    return float(np.clip(math.sqrt(e), 0.0, 1.0))


class Bau(Stufe):
    """Wie Stufe, aber Flächen im Laubengang werden fein geteilt und tragen das gerechnete Lampenlicht"""
    fest = False                             # an = COLOR.a unverändert übernehmen (Leuchtkästen)

    def quad(self, mat, p, n, uv=None, col=(1, 1, 0.5, 0)):
        p = np.asarray(p, float)
        if self.s == 2 or self.fest or mat in VORN or len(p) not in (3, 4):
            return super().quad(mat, p, n, uv, col)
        n = np.asarray(n, float)
        n = np.repeat(n[None], len(p), 0) if n.ndim == 1 else n
        c = np.asarray(col, float)
        c = np.repeat(c[None], len(p), 0) if c.ndim == 1 else c.copy()
        uv = np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float)
        m = p.mean(0)
        nah = (-0.3 < m[2] < 4.6 and -0.3 < m[0] < 14.2 and m[1] < 3.3) or (m[0] < 0.02 and m[2] < 0 and m[1] < 3.3)
        if not nah:
            return super().quad(mat, p, n, uv, c)
        schritt = 0.42 if self.s == 0 else 1.1
        a = max(1, math.ceil(max(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[-2] - p[-1])) / schritt)) if len(p) == 4 else 1
        b = max(1, math.ceil(max(np.linalg.norm(p[-1] - p[0]), np.linalg.norm(p[2] - p[1])) / schritt)) if len(p) == 4 else 1
        if a * b == 1:
            c[:, 3] = [schein(q, w) for q, w in zip(p, n)]
            return super().quad(mat, p, n, uv, c)

        def bei(f, i, j):
            s, t = i / a, j / b
            return (f[0] * (1 - s) + f[1] * s) * (1 - t) + (f[3] * (1 - s) + f[2] * s) * t

        for i in range(a):
            for j in range(b):
                E = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                P, K, U, C = [np.array([bei(f, *e) for e in E]) for f in (p, n, uv, c)]
                C[:, 3] = [schein(q, w) for q, w in zip(P, K)]
                super().quad(mat, P, K, U, C)

    def leuchte(self, mat, p, n, col=(1, 0, 0.5, 1)):
        self.fest = True
        self.quad(mat, p, n, None, col)
        self.fest = False


def dach(st):
    x0, x1, z0, z1 = TR
    a = (FH - TH) / (KNICK + (1 - KNICK) * 0.62)          # Abfall auf voller Breite, unten flacher
    kh = FH - a * KNICK
    k = lambda f, e: f + (e - f) * KNICK          # noqa: E731
    F = [np.array([FX[0], FH, FZ]), np.array([FX[1], FH, FZ])]
    K = [np.array([k(FX[i], (x0, x1)[i]), kh, k(FZ, (z0, z1)[j])]) for i, j in ((0, 1), (1, 1), (1, 0), (0, 0))]          # NW, SW, SO, NO
    T = [np.array([(x0, x1)[i], TH, (z0, z1)[j]]) for i, j in ((0, 1), (1, 1), (1, 0), (0, 0))]
    for i, (f, g) in enumerate(((0, 1), (1, 1), (1, 0), (0, 0))):
        j = (i + 1) % 4
        r = (T[j] - T[i]) / np.linalg.norm(T[j] - T[i])

        def feld(P):
            n = np.cross(P[1] - P[0], P[-1] - P[0])
            n /= np.linalg.norm(n)
            h = np.cross(n, r)                # Falllinie: Schindelreihen laufen waagerecht
            st.quad("Schiefer", P, n, [((q - T[i]) @ r, (q - T[i]) @ h) for q in P], (1, 1, 0.5, 0))

        feld([T[i], T[j], K[j], K[i]])
        o = [K[i], K[j], F[g], F[f]]
        feld(o if f != g else o[:3])
        # Rinne und Traufbrett
        w = Wand(st, (T[i][0], T[i][2]), (T[j][0], T[j][2]))
        w.recht("Rahmen", 0, w.L, TH - 0.17, TH, 0.0, (0.9, 0, 0.5, 0))
        if st.s == 0:
            w.leiste("Rahmen", -0.06, w.L + 0.06, TH - 0.13, TH - 0.02, 0.0, 0.11, "lrou", (0.85, 0, 0.5, 0))
    st.quad("Putzcreme", [(x0, TH - 0.17, z0), (x1, TH - 0.17, z0), (x1, TH - 0.17, z1), (x0, TH - 0.17, z1)], -UP, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (0.62, 0, 0.5, 0))
    if st.s == 2:
        return
    # Grate und First mit heller Blechabdeckung, auf den Fotos weiß gestrichen und nachgedunkelt
    L = [(F[0], K[0], T[0]), (F[0], K[3], T[3]), (F[1], K[1], T[1]), (F[1], K[2], T[2])]
    for zug in L:
        for p, q in zip(zug[:-1], zug[1:]):
            d = (q - p) / np.linalg.norm(q - p)
            s = np.cross(UP, d)
            s /= np.linalg.norm(s)
            for v in (-1, 1):                 # zwei Schenkel, je Dachseite einer
                u = s * v * 0.11 - UP * 0.040
                P = [p + UP * 0.035, q + UP * 0.035, q + u + UP * 0.035, p + u + UP * 0.035]
                oben = np.cross(P[1] - P[0], P[2] - P[0])[1] > 0
                st.eck("Gratblech", P if oben else P[::-1], (1, 0, 0.5, 0))
    for v in (-1, 1):
        P = [F[0] + UP * 0.04, F[1] + UP * 0.04, F[1] + [0, -0.03, 0.11 * v], F[0] + [0, -0.03, 0.11 * v]]
        st.eck("Gratblech", P if np.cross(P[1] - P[0], P[2] - P[0])[1] > 0 else P[::-1], (1, 0, 0.5, 0))
    # Schornstein, mit Schiefer verkleidet
    st.kasten("Schiefer", 8.62, 9.30, 5.3, 6.24, FZ - 0.30, FZ + 0.30)
    st.kasten("Beton", 8.56, 9.36, 6.24, 6.31, FZ - 0.36, FZ + 0.36, (1, 0, 0.5, 0), True)
    st.kasten("Rahmen", 8.80, 9.12, 6.31, 6.37, FZ - 0.14, FZ + 0.14, (0.7, 0, 0.5, 0))

    def hoch(x, z):                           # Dachhöhe über einem Punkt der West- oder Nordseite
        f = max((z - FZ) / (z1 - FZ), (FX[0] - x) / (FX[0] - x0), 0.0)
        return FH - a * min(f, KNICK) - a * 0.62 * max(f - KNICK, 0.0)

    for x, z in ((7.45, -1.55), (1.9, -3.6)):          # Entlüftungen
        h = hoch(x, z)
        st.stab("Rahmen", (x, h - 0.05, z), (x, h + 0.34, z), 0.055, 8)
        st.stab("Rahmen", (x, h + 0.34, z), (x, h + 0.40, z), 0.085, 8)
        st.flaeche("Rahmen", [(x + 0.085 * math.cos(w), z + 0.085 * math.sin(w)) for w in np.arange(8) * math.pi / 4], h + 0.40, (1, 0, 0.5, 0))
    if st.s:
        return
    for x in (5.43, 6.93, 8.43):              # Dachtritte
        h = hoch(x, 0.35)
        st.stab("Rahmen", (x, h, 0.35), (x, h + 0.30, 0.52), 0.014, 4)
        st.stab("Rahmen", (x, h + 0.30, 0.52), (x, hoch(x, 0.66), 0.66), 0.014, 4)
        st.kasten("Rahmen", x - 0.11, x + 0.11, h + 0.28, h + 0.305, 0.44, 0.56, (1, 0, 0.5, 0), True)
    # Schneefanggitter über der Traufe
    e = 0.30
    R = [(x0 + e, z1 - e), (x1 - e, z1 - e), (x1 - e, z0 + e), (x0 + e, z0 + e)]
    th = TH + a * 0.62 * e / (z1 - FZ)
    for i in range(4):
        w = Wand(st, R[i], R[(i + 1) % 4])
        w2 = Wand(st, R[(i + 1) % 4], R[i])
        for y in (0.06, 0.24):
            for q in (w, w2):
                q.recht("Stahl", 0, w.L, th + y, th + y + 0.018, 0.008, (1, 0, 0.5, 0))
            w.lage("Stahl", 0, w.L, th + y + 0.018, -0.008, 0.008, True)
        m = int(w.L / 0.10)
        for k2 in range(m + 1):
            u = w.L * k2 / m
            for q, o in ((w, u), (w2, w.L - u)):
                q.recht("Stahl", o - 0.006, o + 0.006, th + 0.06, th + 0.24, 0.006, (1, 0, 0.5, 0))
        for k2 in range(int(w.L / 0.85) + 1):
            p = w.p(min(k2 * 0.85 + 0.1, w.L), th)
            st.stab("Stahl", p - UP * 0.03, p + UP * 0.26, 0.012, 4)
            st.stab("Stahl", p + UP * 0.24, p - w.n * 0.24 + UP * 0.06, 0.010, 4)


def zaun(st, a, b, y0=0.11, y1=0.95, doppelt=True):
    """Lattenzaun mit gerundeten Köpfen zwischen zwei Punkten (x, z)"""
    w, w2 = Wand(st, a, b), Wand(st, b, a)
    if st.s:
        for q in (w, w2):
            q.recht("Holzbraun", 0, w.L, y0, y1 - 0.03, 0.01, (0.8, 0, 0.5, 0))
        return
    m = max(2, int(round(w.L / 0.122)))
    for k in range(m):
        u = w.L * (k + 0.5) / m
        b2 = 0.046
        t = 0.55 + 0.45 * ((k * 37) % 11) / 10.0
        kopf = [(-b2, y0), (b2, y0), (b2, y1 - 0.05), (b2 * 0.55, y1 - 0.008), (0, y1), (-b2 * 0.55, y1 - 0.008), (-b2, y1 - 0.05)]
        for q, o in ((w, u), (w2, w.L - u)):
            P = [q.p(o + x, y, 0.012) for x, y in kopf]
            st.fest = False
            c = np.array([(t, 0, 0.5, schein(x, q.n)) for x in P])
            Stufe.quad(st, "Holzbraun", P, q.n, [(x, y) for x, y in kopf], c)
            q.seite("Holzbraun", o + b2, y0, y1 - 0.05, -0.012, 0.012, True, (t * 0.8, 0, 0.5, 0))
    for y in (0.24, 0.74):
        for q in (w, w2):
            q.leiste("Holzbraun", 0, w.L, y, y + 0.07, 0.0, 0.006, "ou", (0.6, 0, 0.5, 0))


def saeule(st, x):
    n = 14 if st.s == 0 else 7
    # Fuß, leicht verjüngter Schaft, Kelch mit Blattkranz, Deckplatte
    prof = [(0.0, 0.150), (0.05, 0.150), (0.07, 0.135), (2.62, 0.116), (2.64, 0.135), (2.68, 0.135), (2.70, 0.122), (2.80, 0.138), (2.93, 0.195), (2.95, 0.205)]
    if st.s:
        prof = [prof[0], prof[3], prof[-1]]
    W = np.arange(n + 1) * 2 * math.pi / n
    for (y0, r0), (y1, r1) in zip(prof[:-1], prof[1:]):
        h = (r0 - r1) / max(y1 - y0, 1e-3)
        st2 = [np.array([math.cos(q), 0, -math.sin(q)]) for q in W]
        for k in range(n):
            A, B = st2[k], st2[k + 1]
            N = [v / np.linalg.norm(v) for v in (A + UP * h, B + UP * h)]
            o = np.array([x, 0, SZ])
            st.quad("Saeulengruen", [o + A * r0 + UP * y0, o + B * r0 + UP * y0, o + B * r1 + UP * y1, o + A * r1 + UP * y1], [N[0], N[1], N[1], N[0]],
                    [(W[k] * r0, y0), (W[k + 1] * r0, y0), (W[k + 1] * r1, y1), (W[k] * r1, y1)], (0.95, 0, 0.5, 0))
    if st.s == 0:                             # Rippen am Kelch
        for q in W[:-1]:
            d = np.array([math.cos(q), 0, -math.sin(q)])
            o = np.array([x, 0, SZ])
            st.stab("Saeulengruen", o + d * 0.126 + UP * 2.71, o + d * 0.198 + UP * 2.94, 0.016, 4)
    st.kasten("Saeulengruen", x - 0.215, x + 0.215, 2.95, BALKEN, SZ - 0.215, SZ + 0.215, (0.95, 0, 0.5, 0), True)


def laterne(st, o, n, glas="Leuchte", an=1.0):
    """Kleine Wandlaterne mit Ausleger. o: Punkt an der Wand, n: Wandnormale"""
    o, n = np.array(o, float), np.array(n, float)
    m = o + n * 0.19 - UP * 0.10
    s = np.cross(UP, n)
    if st.s == 0:
        st.stab("Rahmen", o + UP * 0.12, o + n * 0.19 + UP * 0.16, 0.010, 4)
        st.stab("Rahmen", o + n * 0.19 + UP * 0.16, m + UP * 0.17, 0.008, 4)
    E = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for i in range(4):
        (a, b), (c, d) = E[i], E[(i + 1) % 4]
        r0, r1 = 0.045, 0.075
        P = [m + (s * a + n * b) * r0 - UP * 0.11, m + (s * c + n * d) * r0 - UP * 0.11, m + (s * c + n * d) * r1 + UP * 0.08, m + (s * a + n * b) * r1 + UP * 0.08]
        N = np.cross(P[1] - P[0], P[3] - P[0])
        if N @ (P[0] + P[1] - 2 * m) * 1.0 < 0:
            P, N = P[::-1], -N
        st.leuchte(glas, P, N / np.linalg.norm(N), (1, 0, 0.5, an))
        if st.s == 0:
            st.stab("Rahmen", m + (s * a + n * b) * (r0 + 0.004) - UP * 0.11, m + (s * a + n * b) * (r1 + 0.004) + UP * 0.08, 0.006, 4)
            Q = [m + (s * a + n * b) * 0.095 + UP * 0.08, m + (s * c + n * d) * 0.095 + UP * 0.08, m + UP * 0.17]
            k = np.cross(Q[1] - Q[0], Q[2] - Q[0])
            st.eck("Rahmen", Q if k[1] > 0 else Q[::-1], (0.9, 0, 0.5, 0))


def markise(st, u0, u1, aus):
    """Gestreifte Markise am Balken. aus: weit ausgefahren, sonst nur Kasten und Volant"""
    z0, y0 = GANG + 0.05, 3.16
    z1, y1 = (4.40, 2.44) if aus else (GANG + 0.26, 3.04)
    vol = 0.21
    n = int(round((u1 - u0) / 0.095))
    b = (u1 - u0) / n
    N = np.array([0, z1 - z0, y0 - y1])
    N /= np.linalg.norm(N)
    if st.s:
        n, b = 6, (u1 - u0) / 6
    for k in range(n):
        a, e = u0 + k * b, u0 + (k + 1) * b
        mat = "Markisengelb" if k % 2 else "Markisenweiss"
        P = [(a, y1, z1), (e, y1, z1), (e, y0, z0), (a, y0, z0)]
        st.quad(mat, P, N, None, (0.95, 0, 0.5, 0))
        st.quad(mat, P[::-1], -N, None, (0.55, 0, 0.5, 0))
        t = [0.0, 0.5, 1.0] if st.s == 0 else [0.0, 1.0]          # Volant mit Bogenkante: je zwei Streifen ein Bogen
        tief = lambda u: vol - 0.055 * abs(math.cos(math.pi * (u - u0) / (2 * b)))          # noqa: E731
        q = [(a + (e - a) * f, y1 - (tief(a + (e - a) * f) if st.s == 0 else vol - 0.02), z1 + 0.01) for f in t] + [(e, y1, z1 + 0.01), (a, y1, z1 + 0.01)]
        for P2, nn in ((q, (0, 0, 1)), (q[::-1], (0, 0, -1))):
            Stufe.quad(st, mat, P2, np.array(nn, float), None, [(0.95, 0, 0.5, schein(np.array(x), np.array(nn, float))) for x in P2])
    w = Wand(st, (u0 - 0.04, z0), (u1 + 0.04, z0))
    w.leiste("Weiss", 0, w.L, y0 - 0.06, y0 + 0.07, -0.06, 0.07, "lrou")
    if aus and st.s == 0:
        w = Wand(st, (u0, z1), (u1, z1))
        w.leiste("Weiss", 0, w.L, y1 - 0.02, y1 + 0.03, -0.05, 0.015, "lrou")
        for x, r in ((u0 + 0.25, 1), (u1 - 0.25, -1)):          # Gelenkarme
            st.stab("Stahl", (x, 3.02, z0 + 0.02), (x + 0.62 * r, 2.70, (z0 + z1) / 2), 0.020, 5)
            st.stab("Stahl", (x + 0.62 * r, 2.70, (z0 + z1) / 2), (x + 0.1 * r, y1 - 0.045, z1 - 0.04), 0.017, 5)


def fenster(w, u0, u1, y0, y1, teile, glas="Bueroglas", art=1, kaempfer=None, z=0.3, gardine=False):
    """Holzfenster, hell gestrichen. teile = Zahl der Flügel, kaempfer = Höhe des Querriegels für die Oberlichter"""
    st, t, b = w.st, 0.14, 0.07
    um, hb = (u0 + u1) / 2, (u1 - u0) / 2 + 1.3
    if st.s == 2:
        w.scheibe(glas, u0, u1, y0, y1, 0.05, um, hb, art, z)
        return
    w.leibung("Putzcreme", u0, u1, y0, y1, t)
    w.scheibe(glas, u0, u1, y0, y1, -t + 0.015, um, hb, art, z)
    c = (0.9, 0, 0.5, 0)
    for a, e in ((u0, u0 + b), (u1 - b, u1)):
        w.leiste("Weiss", a, e, y0, y1, -t + 0.01, -t + 0.07, "lr", c)
    for a, e in ((y0, y0 + b), (y1 - b, y1)):
        w.leiste("Weiss", u0 + b, u1 - b, a, e, -t + 0.01, -t + 0.07, "ou", c)
    for k in range(1, teile):
        m = u0 + (u1 - u0) * k / teile
        w.leiste("Weiss", m - 0.055, m + 0.055, y0 + b, y1 - b, -t + 0.01, -t + 0.08, "lr", c)
    if gardine and st.s == 0:                 # Scheibengardine in Falten bis zur halben Höhe, dahinter scheint bei Nacht Licht
        st.fest, n = True, max(6, int((u1 - u0) / 0.07))
        yg = y0 + (y1 - y0) * 0.50
        for k in range(n):
            x0, x1 = u0 + b + (u1 - u0 - 2 * b) * k / n, u0 + b + (u1 - u0 - 2 * b) * (k + 1) / n
            d0, d1 = (-t + 0.022, -t + 0.042) if k % 2 else (-t + 0.042, -t + 0.022)
            st.eck("Gardine", [w.p(x0, y0 + b, d0), w.p(x1, y0 + b, d1), w.p(x1, yg, d1), w.p(x0, yg, d0)], (0.9 if k % 2 else 0.6, 0, 0.5, 0.42))
        st.fest = False
        w.leiste("Messing", u0 + b, u1 - b, yg, yg + 0.015, -t + 0.02, -t + 0.05, "ou", c)
    if kaempfer:
        w.leiste("Weiss", u0 + b, u1 - b, kaempfer - 0.045, kaempfer + 0.045, -t + 0.01, -t + 0.085, "ou", c)
    if st.s == 0:
        w.leiste("Putzcreme", u0 - 0.10, u1 + 0.10, y1, y1 + 0.09, 0.0, 0.03, "lrou", (1, 0, 0.5, 0))          # Putzfasche
        for a, e in ((u0 - 0.10, u0), (u1, u1 + 0.10)):
            w.leiste("Putzcreme", a, e, y0, y1, 0.0, 0.03, "lr", (1, 0, 0.5, 0))
        w.leiste("Weiss", u0 - 0.12, u1 + 0.12, y0 - 0.05, y0, -0.02, 0.09, "lrou", c)


def tafel(w, u0, u1, y0, y1, mat, d=0.05, an=0.0, rand="Rahmen"):
    """Schild oder Leuchtkasten. an = Kunstlicht der Vorderseite"""
    st = w.st
    w.leiste(rand, u0, u1, y0, y1, 0.0, d, "lrou", (0.9, 0, 0.5, 0))
    e = 0.025
    st.fest = True
    w.recht(mat, u0 + e, u1 - e, y0 + e, y1 - e, d + 0.006, (1, 0, 0.5, an))
    st.fest = False


def ausgabe(w, u0, u1, y0, y1, offen=True):
    """Ausgabefenster der Kneipe: Oberlicht verglast, links eine feste Scheibe, rechts ist der Flügel zur Seite geschoben. Dahinter liegt eine kleine
    beleuchtete Theke als echter Raum, damit man beim Herantreten hineinsieht. offen = False: geschlossenes Nachbarfenster derselben Theke.
    COLOR.g = 0,25 kennzeichnet den Innenraum, dort brennt das Licht auch am Tag (wtc_platte.gdshader)"""
    st, t, b, yk, tief = w.st, 0.14, 0.06, 1.98, 1.25
    m = u0 + (u1 - u0) * 0.36
    w.leibung("Putzcreme", u0, u1, y0, y1, t)
    st.fest = True
    z0, z1 = -tief, -t - 0.01                 # Raum hinter dem Fenster, Kanten etwas breiter als die Öffnung
    a, e, yb, yo = u0 - 0.25, u1 + 0.25, 0.60, 2.55
    hell = 0.72
    w.recht("Putzcreme", a, e, yb, yo, z0, (0.8, 0.25, 0.5, hell))
    w.seite("Putzcreme", a, yb, yo, z0, z1, True, (0.7, 0.25, 0.5, hell * 0.8))
    w.seite("Putzcreme", e, yb, yo, z0, z1, False, (0.7, 0.25, 0.5, hell * 0.8))
    w.lage("Weiss", a, e, yo, z0, z1, False, (0.8, 0.25, 0.5, 0.9))
    w.lage("Holzbraun", a, e, yb, z0, z1, True, (0.5, 0.25, 0.5, 0.4))
    w.leiste("Leuchte", a + 0.25, e - 0.25, yo - 0.05, yo - 0.005, -0.75, -0.66, "lru", (1, 0.25, 0.5, 0.95))
    c = (0.9, 0.25, 0.5, hell)
    w.leiste("Tischholz", u0 - 0.02, u1 + 0.02, 1.00, 1.05, -0.62, z1, "u", c)          # Thekenplatte, oben eigene Fläche
    w.lage("Tischholz", a, e, 1.05, -0.62, z1, True, c)
    w.recht("Holzbraun", a, e, yb, 1.00, -0.60, (0.6, 0.25, 0.5, 0.5))
    for y in (1.42, 1.80, 2.16):              # Regal an der Rückwand mit Flaschen und Gläsern
        w.leiste("Tischholz", a + 0.05, e - 0.05, y - 0.025, y, z0, z0 + 0.22, "lrou", c)
        n = 15
        for k in range(n):
            x = a + 0.12 + (e - a - 0.24) * k / (n - 1)
            q = zufall(int(y * 100), k)
            if q < 0.16:
                continue
            mat = ("Gruenblech", "Rotbraun", "Markisengelb", "Weiss", "Holzbraun", "Bannergruen")[int(q * 97) % 6]
            h = 0.12 + 0.13 * zufall(k, int(y * 10))
            st.stab(mat, w.p(x, y, z0 + 0.11), w.p(x, y + h, z0 + 0.11), 0.032, 6, c)
            if h > 0.17:
                st.stab(mat, w.p(x, y + h, z0 + 0.11), w.p(x, y + h + 0.07, z0 + 0.11), 0.013, 5, c)
    if offen:
        # Auf der Theke: Zapfhahn, Kaffeemaschine, Becherstapel und ein Korb mit Brötchen
        w.leiste("Stahl", u1 - 0.34, u1 - 0.02, 1.05, 1.44, -0.60, -0.32, "lro", c)
        w.leiste("Schwarz", u1 - 0.32, u1 - 0.04, 1.14, 1.30, -0.32, -0.315, "", c)
        st.stab("Messing", w.p(m + 0.20, 1.05, -0.42), w.p(m + 0.20, 1.40, -0.42), 0.030, 8, c)
        st.stab("Messing", w.p(m + 0.20, 1.34, -0.42), w.p(m + 0.20, 1.34, -0.28), 0.014, 6, c)
        st.stab("Schwarz", w.p(m + 0.20, 1.40, -0.42), w.p(m + 0.20, 1.50, -0.38), 0.014, 6, c)
        for k, h in enumerate((0.20, 0.14)):
            st.stab("Weiss", w.p(u0 + 0.12 + 0.11 * k, 1.05, -0.36), w.p(u0 + 0.12 + 0.11 * k, 1.05 + h, -0.36), 0.040, 8, c)
        w.leiste("Holzbraun", m - 0.16, m + 0.10, 1.05, 1.12, -0.52, -0.34, "lro", c)
        for k in range(5):
            x, d = m - 0.10 + 0.065 * (k % 3) + 0.02 * (k // 3), -0.47 + 0.08 * (k // 3)
            st.stab("Ziegelorange", w.p(x - 0.03, 1.135, d), w.p(x + 0.03, 1.135, d), 0.030, 6, c)
    else:                                     # Gläser und ein Aufsteller mit Zeitungen
        for q in range(6):
            x = u0 + 0.16 + 0.085 * q
            st.stab("Glasstein", w.p(x, 1.05, -0.34 - 0.07 * (q % 2)), w.p(x, 1.19, -0.34 - 0.07 * (q % 2)), 0.032, 7, c)
        w.leiste("Holzbraun", u1 - 0.52, u1 - 0.14, 1.05, 1.16, -0.52, -0.30, "lro", c)
        for q in range(4):
            w.leiste(("Weiss", "Speisekarte")[q % 2], u1 - 0.49 + 0.085 * q, u1 - 0.42 + 0.085 * q, 1.10, 1.36 - 0.03 * (q % 3), -0.47, -0.45, "lro", c)
    st.fest = False
    # Rahmen und Scheiben
    f = (0.9, 0, 0.5, 0)
    for p, q in ((u0, u0 + b), (u1 - b, u1)):
        w.leiste("Weiss", p, q, y0, y1, -t - 0.01, -t + 0.07, "lr", f)
    for p, q in ((y0, y0 + b), (yk - 0.045, yk + 0.045), (y1 - b, y1)):
        w.leiste("Weiss", u0 + b, u1 - b, p, q, -t - 0.01, -t + 0.07, "ou", f)
    for x in (m, m - 0.05) if offen else ((u0 + u1) / 2,):          # fester Flügel und der dahinter geschobene
        w.leiste("Weiss", x - 0.03, x + 0.03, y0 + b, yk - 0.045, -t - (0.06 if x == m - 0.05 else 0.01), -t + (0.0 if x == m - 0.05 else 0.05), "lr", f)
    for k in (1, 2):
        x = u0 + (u1 - u0) * k / 3
        w.leiste("Weiss", x - 0.03, x + 0.03, yk + 0.045, y1 - b, -t - 0.01, -t + 0.05, "lr", f)
    w.leiste("Putzcreme", u0 - 0.10, u1 + 0.10, y1, y1 + 0.09, 0.0, 0.03, "lrou", (1, 0, 0.5, 0))
    for p, q in ((u0 - 0.10, u0), (u1, u1 + 0.10)):
        w.leiste("Putzcreme", p, q, y0, y1, 0.0, 0.03, "lr", (1, 0, 0.5, 0))


def front(st):
    w = Wand(st, (0, 0), (LX, 0))
    F = [(0.82, 2.04, 1.10, 2.72), (2.78, 4.37, 0.0, 2.98), (5.05, 6.49, 1.10, 2.72), (7.33, 8.66, 1.12, 2.34), (9.45, 10.78, 1.08, 2.32)]
    w.flaeche("Putzcreme", 1.03, DECKE, F)
    w.flaeche("Sockelgruen", 0.24, 1.03, [F[1]])
    w.flaeche("Pfeilerstein", 0.0, 0.24, [F[1]])
    fenster(w, *F[0], 2, kaempfer=2.24, z=0.16, gardine=True)
    fenster(w, *F[2], 2, "Kneipenglas", 1, 2.24, z=0.48)
    if st.s == 0:
        ausgabe(w, *F[3], False)
    else:
        fenster(w, *F[3], 2, kaempfer=None, z=0.56)
    if st.s == 0:
        ausgabe(w, *F[4])
    else:
        fenster(w, *F[4], 3, kaempfer=1.98, z=0.80)
    # Eingang: zweiflügelige grüne Brettertür mit Kämpferfeld
    a, b, y0, y1 = F[1]
    if st.s < 2:
        w.leibung("Putzcreme", a, b, y0, y1, 0.30)
    w.recht("Tuergruen", a, b, y0, y1, -0.29 if st.s < 2 else 0.03, (0.85, 0, 0.5, 0))
    if st.s == 0:
        m = (a + b) / 2
        for q, r in ((a, m), (m, b)):
            w.leiste("Tuergruen", q + 0.04, r - 0.02, 0.03, 2.12, -0.29, -0.245, "lrou", (1, 0, 0.5, 0))
            for h0, h1 in ((0.16, 0.92), (1.04, 2.00)):
                w.leiste("Tuergruen", q + 0.14, r - 0.12, h0, h1, -0.245, -0.228, "lrou", (0.75, 0, 0.5, 0))
        w.leiste("Tuergruen", a, b, 2.14, 2.24, -0.29, -0.22, "ou", (1, 0, 0.5, 0))
        w.leiste("Stahl", m + 0.05, m + 0.075, 0.98, 1.20, -0.245, -0.20, "lrou")
        tafel(Wand(st, (a, -0.245), (b, -0.245)), 0.95, 1.33, 1.42, 1.98, "Weiss", 0.02, 0.0, "Weiss")
        # Bänke mit Rückenbrett unter den beiden Gastfenstern
        for q, r in ((0.60, 2.45), (4.75, 6.80)):
            w.leiste("Holzbraun", q, r, 0.44, 1.04, 0.02, 0.06, "lrou", (0.9, 0, 0.5, 0))
            w.leiste("Holzbraun", q, r, 0.42, 0.47, 0.04, 0.42, "lrou", (1, 0, 0.5, 0))
            for x in (q + 0.1, (q + r) / 2, r - 0.1):
                st.kasten("Holzbraun", x - 0.03, x + 0.03, 0, 0.42, 0.30, 0.38, (0.8, 0, 0.5, 0))
        for q, r in ((7.33, 8.66), (9.45, 10.78)):          # Rollladenkästen, Tresenbrett der Ausgabe
            w.leiste("Rahmen", q - 0.04, r + 0.04, 2.328, 2.47, 0.0, 0.09, "lrou", (0.9, 0, 0.5, 0))
        w.leiste("Stahl", 9.38, 10.85, 0.995, 1.038, 0.0, 0.26, "lrou")
    if st.s < 2:
        tafel(w, 9.08, 11.08, 2.50, 2.95, "Schildweiss", 0.14, 1.0)
        tafel(w, 11.78, 12.88, 2.54, 2.94, "Schildrot", 0.12, 0.34)
        tafel(w, 7.45, 8.45, 2.54, 2.94, "Schildrot", 0.12, 0.14)
        tafel(w, 8.76, 9.34, 1.26, 2.33, "Schildweiss", 0.12, 0.8)
        tafel(w, 11.66, 13.05, 0.98, 2.30, "Speisekarte", 0.03, 1.0, "Weiss")
    if st.s == 0:
        st.fest = True
        for d in (-0.008, 0.008):             # schmale, fette Grotesk: gestaucht und zweimal leicht versetzt
            schrift(st, "Schwarz", lambda x, h, d=d: (w.p(9.155 + d + x * 0.80, 2.60 + h, 0.150), w.n), "Am Dreikaiserhof", 0.235)
        for k, (x, mat) in enumerate(((11.80, "Ziegelorange"), (12.12, "Rotbraun"), (12.44, "Markisengelb"), (12.76, "Ziegelorange"))):          # Bilder der Gerichte
            K = [(x + 0.12 + 0.125 * math.cos(q), 2.17 + 0.065 * math.sin(q)) for q in np.arange(10) * math.pi / 5]
            st.quad("Weiss", [w.p(a, y, 0.040) for a, y in K], w.n, None, (1, 0, 0.5, 0.9))
            st.quad(mat, [w.p(x + 0.12 + (a - x - 0.12) * 0.66, 2.17 + (y - 2.17) * 0.66, 0.043) for a, y in K], w.n, None, (1, 0, 0.5, 0.9))
        for k in range(17):                   # Flaschenreihe am unteren Rand
            x = 11.74 + k * 0.075
            h = 0.11 + 0.03 * ((k * 7) % 3)
            w.recht(("Gruenblech", "Rotbraun", "Markisengelb", "Weiss", "Holzbraun")[(k * 3) % 5], x, x + 0.030, 1.02, 1.02 + h, 0.041, (1, 0, 0.5, 0.7))
            w.recht(("Gruenblech", "Rotbraun", "Markisengelb", "Weiss", "Holzbraun")[(k * 3) % 5], x + 0.010, x + 0.020, 1.02 + h, 1.06 + h, 0.041, (1, 0, 0.5, 0.7))
        zeile(st, "Schildweiss", lambda x, h: (w.p(12.33 + x, 2.655 + h, 0.130), w.n), "IMBISS", 0.17, "m", 0.55)
        zeile(st, "Schildweiss", lambda x, h: (w.p(7.95 + x, 2.665 + h, 0.130), w.n), "GETRÄNKE", 0.15, "m", 0.30)
        st.fest = False
        for x, an in ((2.43, 1.0), (6.90, 0.0), (11.28, 0.0)):
            laterne(st, (x, 2.72, 0.0), (0, 0, 1), an=an)


def seiten(st):
    """Nord-, Ost- und Südseite. Davon gibt es kein Foto: ruhige Putzwände im selben Aufbau, an der Nordseite die zweite Ausgabe laut Karte"""
    N = Wand(st, (0, -LZ), (0, 0))
    O = Wand(st, (LX, -LZ), (0, -LZ))
    S = Wand(st, (LX, 0), (LX, -LZ))
    fN = [(1.25, 3.45, 1.08, 2.32), (5.35, 6.35, 1.25, 2.45)]
    fO = [(2.0, 2.8, 1.6, 2.4), (5.2, 6.2, 0.0, 2.1), (8.6, 9.4, 1.6, 2.4), (10.6, 11.4, 1.6, 2.4)]
    fS = [(1.5, 2.7, 1.10, 2.45), (4.6, 5.6, 1.25, 2.45)]
    for w, f in ((N, fN), (O, fO), (S, fS)):
        w.flaeche("Putzcreme", 1.03, TH - 0.17, f)
        w.flaeche("Sockelgruen", 0.24, 1.03, [q for q in f if q[2] < 1.03])
        w.flaeche("Pfeilerstein", -0.7, 0.24, [(q[0], q[1], -0.05, q[3]) for q in f if q[2] < 0.1])
        for k, q in enumerate(f):
            if q[2] > 0.1:
                fenster(w, *q, 3 if q[1] - q[0] > 2 else (2 if q[1] - q[0] > 1.1 else 1), art=1, z=(0.28, 0.48, 0.76, 0.88)[k], gardine=w is not N or k > 0)
    if st.s < 2:
        O.leibung("Putzcreme", 5.2, 6.2, -0.05, 2.1, 0.12)
    O.recht("Stahl", 5.2, 6.2, -0.05, 2.1, -0.11 if st.s < 2 else 0.03, (0.8, 0, 0.5, 0))
    O.recht("Pfeilerstein", 5.2, 6.2, -0.7, -0.05, 0.0)
    if st.s < 2:
        tafel(N, 1.35, 3.35, 2.52, 2.90, "Schildweiss", 0.12, 0.9)
        if st.s == 0:
            st.fest = True
            zeile(st, "Schwarz", lambda x, h: (N.p(2.35 + x, 2.63 + h, 0.130), N.n), "Kneipe & Imbiss", 0.17, "m")
            st.fest = False
        N.leiste("Stahl", 1.15, 3.55, 1.02, 1.06, 0.0, 0.28, "lrou")
    if st.s == 0:
        st.kasten("Stahl", -0.24, -0.01, 0.35, 1.45, -2.9, -2.45, (0.9, 0, 0.5, 0))          # Zählerkästen
        st.stab("Rahmen", (-0.07, -0.4, 0.3 - LZ), (-0.07, 3.0, 0.3 - LZ), 0.045, 7)          # Fallrohr hinten, vorn zeigt kein Foto eines
        st.stab("Rahmen", (-0.07, 3.0, 0.3 - LZ), (-0.62, 3.28, -0.1 - LZ), 0.045, 7)


def gang(st):
    # Boden mit Steinkante, Decke, Balken auf Pfeilern und Säulen
    P = [(0, 0.0), (0, GANG + 0.03), (LX, GANG + 0.03), (LX, 0.0)]
    st.quad("Terrazzo", [(0, 0, GANG + 0.03), (LX, 0, GANG + 0.03), (LX, 0, 0), (0, 0, 0)], UP, [(0, GANG), (LX, GANG), (LX, 0), (0, 0)], (0.85, 1, 0.5, 0))
    for a, b in zip(P[:-1], P[1:]):
        w = Wand(st, a, b)
        w.recht("Pfeilerstein", 0, w.L, -0.55, 0.0, 0.0, (0.9, 1, 0.5, 0))
    st.quad("Putzcreme", [(0, DECKE, 0), (LX, DECKE, 0), (LX, DECKE, GANG), (0, DECKE, GANG)], -UP, [(0, 0), (LX, 0), (LX, GANG), (0, GANG)], (0.75, 0, 0.5, 0))
    yt = TH - 0.17
    bz = GANG - 0.46
    c = (0.9, 0, 0.5, 0)
    Wand(st, (0, GANG), (LX, GANG)).recht("Putzcreme", 0, LX, BALKEN, yt, 0, c)
    st.quad("Putzcreme", [(0, BALKEN, bz), (LX, BALKEN, bz), (LX, BALKEN, GANG), (0, BALKEN, GANG)], -UP, [(0, 0), (LX, 0), (LX, 0.46), (0, 0.46)], (0.7, 0, 0.5, 0))
    Wand(st, (LX, bz), (0, bz)).recht("Putzcreme", 0, LX, BALKEN, DECKE, 0, (0.7, 0, 0.5, 0))
    for x, s in ((0.0, 1), (LX, -1)):         # Querbalken zur Wand
        a, b = Wand(st, (x, 0), (x, GANG)), Wand(st, (x, GANG), (x, 0))
        (a if s > 0 else b).recht("Putzcreme", 0, GANG, BALKEN, yt, 0, c)
        i = x + s * 0.40
        a, b = Wand(st, (i, 0), (i, bz)), Wand(st, (i, bz), (i, 0))
        (b if s > 0 else a).recht("Putzcreme", 0, bz, BALKEN, DECKE, 0, (0.7, 0, 0.5, 0))
        q = sorted((x, i))
        st.quad("Putzcreme", [(q[0], BALKEN, 0), (q[1], BALKEN, 0), (q[1], BALKEN, bz), (q[0], BALKEN, bz)], -UP, None, (0.7, 0, 0.5, 0))
    for x in (0.0, LX - PF):
        st.kasten("Pfeilerstein", x - 0.012, x + PF + 0.012, -0.55, BALKEN, GANG - PF - 0.012, GANG + 0.012)
        if st.s == 0:
            st.kasten("Pfeilerstein", x - 0.05, x + PF + 0.05, BALKEN - 0.13, BALKEN, GANG - PF - 0.05, GANG + 0.05, (1, 0, 0.5, 0), True)
    if st.s == 2:
        for x in SAEULEN:
            st.kasten("Saeulengruen", x - 0.12, x + 0.12, 0, BALKEN, SZ - 0.12, SZ + 0.12)
        for a, b in ((PF, SAEULEN[0]), (SAEULEN[1], SAEULEN[3]), (SAEULEN[4], LX - PF)):
            Wand(st, (a, SZ), (b, SZ)).recht("Holzbraun", 0, b - a, 0.1, 0.92)
        for a, b in ((3.82, 6.67), (6.83, 9.74)):
            st.eck("Markisengelb", [(a, 2.45, 4.4), (b, 2.45, 4.4), (b, 3.16, GANG), (a, 3.16, GANG)])
        return
    for x in SAEULEN:
        saeule(st, x)
    K = [PF] + SAEULEN + [LX - PF]
    for i in (0, 2, 3, 5):                    # offen bleiben die Felder vor Tür und Ausgabe
        zaun(st, (K[i] + (0.14 if i else 0.02), SZ), (K[i + 1] - (0.14 if i < 5 else 0.02), SZ))
    markise(st, 3.82, 6.67, True)
    markise(st, 6.83, 9.74, True)
    markise(st, 9.87, 12.75, False)           # eingefahren, damit der Schriftzug über der Ausgabe zu lesen ist
    laterne(st, (PF / 2, 2.66, GANG + 0.012), (0, 0, 1), "Gruenblech", 0.0)
    laterne(st, (LX - PF / 2, 2.66, GANG + 0.012), (0, 0, 1), "Rotglas")
    if st.s:
        return
    st.fest = False
    # Kasten am Nordwestpfeiler, ohne Aufschrift
    st.kasten("Rahmen", -0.62, -0.02, 2.36, 2.90, GANG - 0.20, GANG - 0.08, (1, 0, 0.5, 0), True)
    st.leuchte("Schildrot", [(-0.60, 2.38, GANG - 0.074), (-0.04, 2.38, GANG - 0.074), (-0.04, 2.60, GANG - 0.074), (-0.60, 2.60, GANG - 0.074)], np.array([0, 0, 1.0]), (1, 0, 0.5, 0.6))
    # Stehtische: im ersten Feld rund, sonst eckig
    R = [(1.45 + 0.42 * math.cos(q), 1.30 - 0.42 * math.sin(q)) for q in np.arange(20) * math.pi / 10]
    st.flaeche("Tischholz", R, 1.06, (1, 0, 0.5, 0))
    for a, b in zip(R, R[1:] + R[:1]):
        Wand(st, a, b).recht("Tischholz", 0, math.dist(a, b), 1.025, 1.06)
    st.stab("Rahmen", (1.45, 0, 1.30), (1.45, 1.03, 1.30), 0.035, 7)
    st.kasten("Rahmen", 1.2, 1.7, 0.0, 0.03, 1.05, 1.55, (1, 0, 0.5, 0))
    for x, mat in ((5.55, "Tischholz"), (7.95, "Rotbraun"), (12.30, "Rotbraun")):
        st.kasten(mat, x - 0.55, x + 0.55, 1.02, 1.06, 1.24, 1.86, (1, 0, 0.5, 0), True)
        for q in (x - 0.45, x + 0.45):
            for z in (1.32, 1.78):
                st.stab("Rahmen", (q, 0, z), (q, 1.02, z), 0.018, 4)


def pavillon(st):
    """Überdachter Sitzplatz am Südende mit Banner"""
    x0, x1, z0, z1, h, sp = 14.42, 18.05, -0.38, 3.12, 2.16, 2.88
    m = np.array([(x0 + x1) / 2, sp, (z0 + z1) / 2])
    T = [np.array(q) for q in ((x0, h, z1), (x1, h, z1), (x1, h, z0), (x0, h, z0))]
    for i in range(4):
        a, b = T[i], T[(i + 1) % 4]
        r = (b - a) / np.linalg.norm(b - a)
        n = np.cross(b - a, m - a)
        n /= np.linalg.norm(n)
        g = np.cross(n, r)
        st.quad("Schiefer", [a, b, m], n, [((q - a) @ r, (q - a) @ g) for q in (a, b, m)])
        st.eck("Holzbraun", [m - UP * 0.05, b - UP * 0.05, a - UP * 0.05], (0.6, 0, 0.5, 0))
        Wand(st, (a[0], a[2]), (b[0], b[2])).recht("Holzbraun", 0, math.dist(a, b), h - 0.10, h + 0.005, 0, (0.9, 0, 0.5, 0))
    p0, p1, q0, q1 = x0 + 0.34, x1 - 0.42, z0 + 0.28, z1 - 0.28
    for x in (p0, p1):
        for z in (q0, q1):
            st.kasten("Holzbraun", x - 0.05, x + 0.05, -0.35, h - 0.02, z - 0.05, z + 0.05, (0.9, 0, 0.5, 0))
    v, r = Wand(st, (p0, q1 + 0.06), (p1, q1 + 0.06)), Wand(st, (p1, q1 + 0.05), (p0, q1 + 0.05))
    for q in (v, r):                          # Banner
        q.recht("Bannergruen", -0.02, v.L + 0.02, 1.34, 2.03, 0.0, (1 if q is v else 0.6, 0, 0.5, 0))
    for a, b in (((p0 + 0.03, q1 + 0.07), (p1 - 0.03, q1 + 0.07)), ((p1, q1), (p1, q0)), ((p1, q0), (p0, q0))):
        zaun(st, a, b, 0.05, 0.98)
    if st.s:
        return
    st.fest = True
    schrift(st, "Weiss", lambda x, h: (v.p(0.13 + x, 1.60 + h, 0.008), v.n), "Herzlich Willkommen", 0.168)
    st.fest = False
    for a, b in (((p0, q1), (p1, q1)), ((p1, q1), (p1, q0)), ((p1, q0), (p0, q0))):
        st.stab("Holzbraun", (a[0], 1.05, a[1]), (b[0], 1.05, b[1]), 0.035, 4)
    for x, s in ((p0, 1), (p1, -1)):          # Kopfbänder
        for z, t in ((q0, 1), (q1, -1)):
            st.stab("Holzbraun", (x, 1.62, z), (x, 2.04, z + 0.42 * t), 0.032, 4)
            if z == q0:
                st.stab("Holzbraun", (x, 1.62, z), (x + 0.42 * s, 2.04, z), 0.032, 4)
    st.kasten("Tischholz", 15.35, 17.05, 0.84, 0.89, 0.95, 1.70, (0.8, 0, 0.5, 0), True)
    for x in (15.5, 16.9):
        st.kasten("Holzbraun", x - 0.04, x + 0.04, -0.2, 0.84, 1.0, 1.65, (0.8, 0, 0.5, 0))
    for z in (0.35, 2.15):
        st.kasten("Holzbraun", 15.25, 17.15, 0.50, 0.55, z - 0.17, z + 0.17, (0.8, 0, 0.5, 0), True)
        for x in (15.5, 16.9):
            st.kasten("Holzbraun", x - 0.04, x + 0.04, -0.2, 0.50, z - 0.14, z + 0.14, (0.7, 0, 0.5, 0))
    # Fahrradhalter und Betonkübel vor dem Zaun
    zf = q1 + 0.42
    for x in (14.95, 16.95):
        st.stab("Stahl", (x - 0.02, 0.10, zf - 0.13), (x - 0.02, 0.10, zf + 0.13), 0.014, 4)
    for y, z in ((0.09, zf - 0.13), (0.09, zf + 0.13)):
        st.stab("Stahl", (14.8, y, z), (17.1, y, z), 0.014, 5)
    for k in range(5):
        for s in (-0.045, 0.045):
            x = 15.0 + k * 0.46 + s
            B = [np.array([x, 0.09 + 0.27 * math.sin(q), zf + 0.13 * math.cos(q)]) for q in np.linspace(0, math.pi, 7)]
            for a, b in zip(B[:-1], B[1:]):
                st.stab("Stahl", a, b, 0.011, 4)
    # Papierkorb aus Waschbeton, auf dem Foto von 2020 neben dem Banner zu sehen: runder Mantel, dicker Rand, dunkler Einsatz
    mx, mz, seiten = 17.95, q1 + 0.35, 18
    ring = lambda r: [(mx + r * math.cos(q), mz - r * math.sin(q)) for q in np.arange(seiten) * 2 * math.pi / seiten]          # noqa: E731
    for r, y0, y1, mat, v in ((0.235, -0.2, 0.06, "Waschbeton", 0.6), (0.255, 0.06, 0.68, "Waschbeton", 1.0), (0.275, 0.68, 0.76, "Beton", 1.0)):
        K = ring(r)
        for a, b in zip(K, K[1:] + K[:1]):
            m = np.array([(a[0] + b[0]) / 2 - mx, 0, (a[1] + b[1]) / 2 - mz])
            m /= np.linalg.norm(m)
            na, nb = [np.array([c[0] - mx, 0, c[1] - mz]) / r for c in (a, b)]
            st.quad(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [na, nb, nb, na], [(0, y0), (0.09, y0), (0.09, y1), (0, y1)], (v, 0, 0.5, 0))
    A, B = ring(0.275), ring(0.185)
    for i in range(seiten):
        j = (i + 1) % seiten
        st.eck("Beton", [(A[i][0], 0.76, A[i][1]), (A[j][0], 0.76, A[j][1]), (B[j][0], 0.76, B[j][1]), (B[i][0], 0.76, B[i][1])], (1, 0, 0.5, 0))
        st.eck("Schwarz", [(B[j][0], 0.76, B[j][1]), (B[j][0], 0.45, B[j][1]), (B[i][0], 0.45, B[i][1]), (B[i][0], 0.76, B[i][1])], (0.6, 0, 0.5, 0))
    st.flaeche("Schwarz", B, 0.45, (0.4, 0, 0.5, 0))


SPEISEN = (("Vom Grill", ("Bratwurst im Brötchen", "3,80"), ("Currywurst", "4,20"), ("Steak im Brötchen", "5,90"), ("Boulette mit Brot", "3,90"), ("Pommes frites", "3,50"),
            "Aus dem Topf", ("Soljanka mit Brot", "5,50"), ("Kesselgulasch", "6,90"), ("Linseneintopf", "5,20")),
           ("Flaschenbier 0,5 l", ("Pils", "2,80"), ("Schwarzbier", "2,90"), ("Radler", "2,80"), ("Weizen", "3,20"),
            "Alkoholfrei", ("Limonade 0,3 l", "2,50"), ("Apfelschorle 0,3 l", "2,50"), ("Mineralwasser", "2,00"), ("Kaffee, Tee", "2,20")))


def texte():
    """Kleine Schrift auf Speisetafel und Aushang, im Spiel ein eigenes Netz, das nur aus der Nähe gezeichnet wird. Texte und Preise sind erfunden"""
    st = Bau(0)
    st.fest = True
    w = Wand(st, (0, 0), (LX, 0))
    auf = lambda u, y, d: (lambda x, h: (w.p(u + x, y + h, d), w.n))          # noqa: E731
    zeile(st, "Schwarz", auf(12.355, 2.025, 0.041), "SPEISEN & GETRÄNKE", 0.046, "m")
    for sp, (a, b) in enumerate(((11.71, 12.33), (12.42, 13.00))):
        for i, e in enumerate(SPEISEN[sp]):
            y = 1.935 - 0.0685 * i
            if isinstance(e, str):
                zeile(st, "Rotbraun", auf(a, y, 0.041), e, 0.034)
                w.recht("Rotbraun", a, b, y - 0.014, y - 0.010, 0.041, (1, 0, 0.5, 0))
            else:
                zeile(st, "Schwarz", auf(a, y, 0.041), e[0], 0.029)
                zeile(st, "Schwarz", auf(b, y, 0.041), e[1], 0.029, "r")
    zeile(st, "Rotbraun", auf(9.05, 2.19, 0.128), "Tageskarte", 0.058, "m")
    w.recht("Rotbraun", 8.82, 9.28, 2.160, 2.166, 0.128, (1, 0, 0.5, 0))
    for y, links, rechts in ((2.075, "Kartoffelsuppe", ""), (2.015, "mit Würstchen", "5,50"), (1.925, "Nudeln mit", ""), (1.865, "Tomatensoße", "5,20"),
                             (1.775, "Kartoffelsalat,", ""), (1.715, "hausgemacht", "3,80"), (1.625, "Fischbrötchen", "4,20")):
        zeile(st, "Schwarz", auf(8.81, y, 0.128), links, 0.035)
        if rechts:
            zeile(st, "Schwarz", auf(9.29, y, 0.128), rechts, 0.035, "r")
    for y, t in ((1.50, "Bitte hier"), (1.43, "bestellen")):
        zeile(st, "Bannergruen", auf(9.05, y, 0.128), t, 0.046, "m")
    a, b = 2.78, 4.37                         # Zettel an der Eingangstür (Öffnung F[1] in front())
    t = Wand(st, (a, -0.245), (b, -0.245))
    for y, z, h, mat in ((1.80, "Bitte Tür", 0.042, "Schwarz"), (1.73, "schließen", 0.042, "Schwarz"), (1.60, "Eingang zum", 0.034, "Bannergruen"), (1.545, "Gastraum", 0.034, "Bannergruen")):
        zeile(st, mat, lambda x, v, y=y: (t.p(1.14 + x, y + v, 0.028), t.n), z, h, "m")
    return st


def bau(st):
    dach(st)
    front(st)
    seiten(st)
    gang(st)
    pavillon(st)


def kollision():
    st = Stufe(0)
    q = lambda x0, x1, y0, y1, z0, z1: st.kasten("K", x0, x1, y0, y1, z0, z1)          # noqa: E731
    q(0, LX, -0.7, 3.3, -LZ, 0)
    st.flaeche("K", [(0, 0), (0, GANG + 0.03), (LX, GANG + 0.03), (LX, 0)], 0.0)
    for a, b in (((0, 0), (0, GANG + 0.03)), ((0, GANG + 0.03), (LX, GANG + 0.03)), ((LX, GANG + 0.03), (LX, 0))):
        Wand(st, a, b).recht("K", 0, math.dist(a, b), -0.5, 0.0)
    for x in (0, LX - PF):
        q(x, x + PF, -0.5, 3.1, GANG - PF, GANG)
    for x in SAEULEN:
        q(x - 0.13, x + 0.13, 0, 3.1, SZ - 0.13, SZ + 0.13)
    for a, b in ((PF, SAEULEN[0]), (SAEULEN[1], SAEULEN[3]), (SAEULEN[4], LX - PF)):
        q(a, b, 0, 1.0, SZ - 0.03, SZ + 0.03)
    for x0, x1, z0, z1 in ((0.6, 2.45, 0, 0.36), (4.75, 6.8, 0, 0.36), (1.1, 1.8, 0.95, 1.65), (5.05, 6.05, 1.32, 2.0), (7.45, 8.45, 1.32, 2.0), (11.8, 12.8, 1.32, 2.0)):
        q(x0, x1, 0, 1.05, z0, z1)
    q(14.76, 17.63, -0.4, 1.05, 2.82, 2.94)
    q(17.58, 17.68, -0.4, 2.0, -0.1, 2.9)
    q(14.76, 17.63, -0.4, 1.05, -0.14, -0.06)
    q(15.25, 17.15, -0.3, 0.9, 0.2, 2.3)
    q(17.68, 18.22, -0.3, 0.72, 2.92, 3.46)
    st.flaeche("K", [(TR[0], TR[2]), (TR[0], TR[3]), (TR[1], TR[3]), (TR[1], TR[2])], TH)
    return st


def main(ziel):
    knoten = {}
    for i, s in enumerate(("nah", "mittel", "fern")):
        st = Bau(i)
        bau(st)
        knoten["x_" + s] = st.n
    knoten["x_fein"] = texte().n
    k = kollision().n
    k.teile = {"K": [q for l in k.teile.values() for q in l]}
    knoten["x_kollision"] = k
    schreibe("%s/huschhalle.glb" % ziel, knoten)


if __name__ == "__main__":
    main(sys.argv[1])
