"""Turm der katholischen Kirche St. Josef, Rehefelder Straße 59. Das LoD2 führt ihn nicht, das Schiff der Karte bleibt stehen.

Belegt: Grundriss (LoD2 und DOM1), Höhe des Helms etwa 38 m über der Straße (DOM1, größter Rasterwert 35,8 m über dem Hausfuß der Karte), Gliederung nach dem freien Foto
  „Dresden, Rehefelder Straße 61, Katholische Kirche St. Josef“ (Reihe 17.6.2.40, 2022, Wikimedia Commons): Gesimsbänder, Fenstergruppen, Schallöffnungen, Uhren, Blechhelm, Kugel.
ANNAHME: West- und Südseite wie Ost- und Nordseite, Maße der Öffnungen aus dem Bild geschätzt.
"""
import math

import numpy as np

import grundlage  # noqa: F401
from bau import dreh, leibung, st, wand
from haus import R0, UP, flaeche, kiste, oeffnung, rahmen, scheibe
from lib import Netz, v

MITTE, HALB, U = np.array([-631.5, -3731.7]), 2.85, np.array([0.9930, 0.1190])
PUTZ, BAND, BLECH = "PutzJosef", "Sandsteingrau", "Turmblech"


class Turm:
    def __init__(self, ref):
        self.ort, self.ref, self.netze, self.kollision = np.round(MITTE, 1), ref, [Netz() for _ in range(3)], Netz()

    def lokal(self, p):
        return np.asarray(p, float) - self.ort


def scheibe_rund(n, R, x, y, r, t, stoff, k=20):
    flaeche(n, stoff, [R.p(x + r * math.cos(i * 2 * math.pi / k), y + r * math.sin(i * 2 * math.pi / k), t) for i in range(k)], st(0.4, 0.0), R.a)


def uhr(n, R, x, y, r, t, s, hell):
    """Zifferblatt mit Strichen und Zeigern"""
    blatt, strich = ("Fensterweiss", "Eisengrau") if hell else ("Eisengrau", "Gold")
    if s < 2:
        scheibe_rund(n, R, x, y, r + 0.12, t - 0.03, "Sandsteingrau")
    scheibe_rund(n, R, x, y, r, t - 0.05, blatt, 20 if s < 2 else 10)
    if s == 2:
        return
    def balken(w, r0, r1, b):
        c, q = np.array([math.sin(w), math.cos(w)]), np.array([math.cos(w), -math.sin(w)])
        flaeche(n, strich, [R.p(x + p[0], y + p[1], t - 0.07) for p in (c * r0 - q * b, c * r0 + q * b, c * r1 + q * b, c * r1 - q * b)], st(0.4, 0.0), R.a)
    for i in range(12):
        balken(i * math.pi / 6, r * 0.78, r * 0.94, 0.045)
    balken(math.radians(300), -0.12, r * 0.52, 0.05)
    balken(math.radians(60), -0.15, r * 0.80, 0.035)


def bauen(ref, boden):
    h = Turm(ref)
    q = np.array([-U[1], U[0]])                                     # zeigt nach Süden
    ecke = lambda a, b, r=HALB: tuple(MITTE + U * a * r + q * b * r)          # noqa: E731
    seiten = {"o": (ecke(1, 1), ecke(1, -1)), "n": (ecke(1, -1), ecke(-1, -1)), "w": (ecke(-1, -1), ecke(-1, 1)), "s": (ecke(-1, 1), ecke(1, 1))}
    fuss = min(boden(*ecke(a, b)) for a in (-1, 1) for b in (-1, 1)) - ref - 0.6
    B, M = 2 * HALB, HALB
    T0, T1, T2 = 25.2, 30.2, 33.8                                   # Fuß des Helms, Knick, zweiter Knick
    for s in range(3):
        n = h.netze[s]
        for name, f in seiten.items():
            R = rahmen(h, f)
            form = "rund" if s < 2 else "gerade"
            lo = [oeffnung(M + x, 0.55, y, y + 1.35, form) for y in (11.0, 15.4) for x in (-0.42, 0.42)] + [oeffnung(M + x, 0.55, 19.5, 20.85, form) for x in (-0.85, 0.0, 0.85)]
            schall = [oeffnung(M + x, 0.66, 21.7, 25.0, form) for x in (-0.95, 0.0, 0.95)]
            wand(n, PUTZ, R, [(0.0, fuss), (B, fuss)], [(0.0, T0), (B, T0)], lo + schall, st(0.42))
            for i, o in enumerate(lo):
                if s < 2:
                    leibung(n, PUTZ, R, o, 0.22, st(0.4, 0.0, 0.7))
                scheibe(n, R, o, s, "Eisengrau", (i, M, h.ort[0]), "einfach", tief=0.22 if s < 2 else -0.004)
            for o in schall:                                         # Schallöffnungen: dunkle Lamellen
                x0, x1 = o["oben"][0][0], o["oben"][-1][0]
                if s < 2:
                    leibung(n, PUTZ, R, o, 0.34, st(0.4, 0.0, 0.6))
                flaeche(n, "Eisengrau", [R.p(x, y, 0.34 if s < 2 else -0.004) for x, y in [(x0, 21.7), (x1, 21.7)] + list(o["oben"])[::-1]], st(0.4, 0.0, 0.5), R.a)
                if s == 0:
                    for k in range(8 if s == 0 else 0):
                        kiste(n, "Eisengrau", R, x0, x1, 21.95 + k * 0.30, 22.03 + k * 0.30, 0.16, 0.33)
            for y, hoch, vor in ((1.1, 0.22, 0.14), (10.4, 0.20, 0.07), (14.8, 0.20, 0.07), (19.15, 0.20, 0.07), (T0 - 0.22, 0.22, 0.26)):
                kiste(n, BAND, R, -vor, B + vor, y, y + hoch, -vor, 0.0)
            if s < 2:                                               # Ziegelabdeckung der Eckabsätze unter dem Glockengeschoss
                for x0, x1 in ((-0.22, 0.95), (B - 0.95, B + 0.22)):
                    flaeche(n, "Biberschwanz", [R.p(x0, 20.95, -0.22), R.p(x1, 20.95, -0.22), R.p(x1, 21.45, 0.02), R.p(x0, 21.45, 0.02)], st(0.42, 1.0), R.a + UP)
                    flaeche(n, PUTZ, [R.p(x0, 20.70, 0.0), R.p(x1, 20.70, 0.0), R.p(x1, 20.95, -0.22), R.p(x0, 20.95, -0.22)], st(0.42, 0.0, 0.7), R.a - UP)
            # Helm: r0 bis r3 Abstand der Fläche von der Achse
            r0, r1, r2 = HALB + 0.26, HALB - 0.12, 1.35
            P = lambda x, y, r: R.p(M + x, y, HALB - r)             # noqa: E731
            putz = name in "ow"                                     # Ost und West: verputzte Stirn bis zum Knick, Nord und Süd: Blech mit Uhrengiebel
            flaeche(n, PUTZ if putz else BLECH, [P(-r0, T0, r0), P(r0, T0, r0), P(r1, T1, r1), P(-r1, T1, r1)], st(0.42), R.a)
            flaeche(n, BLECH, [P(-r1 - 0.06, T1, r1 + 0.06), P(r1 + 0.06, T1, r1 + 0.06), P(r2, T2, r2), P(-r2, T2, r2)], st(0.42), R.a + UP)
            flaeche(n, BLECH, [P(-r2, T2, r2), P(r2, T2, r2), P(0.16, 35.5, 0.16), P(-0.16, 35.5, 0.16)], st(0.42), R.a + UP)
            if putz:
                neig = (r0 - r1) / (T1 - T0)
                tief = lambda y: HALB - (r0 - neig * (y - T0))      # noqa: E731
                uhr(n, R, M, 27.3, 0.98, tief(27.3) - 0.06, s, True)
                for x in (-0.62, 0.0, 0.62):
                    flaeche(n, "Eisengrau", [R.p(M + x + a, y, tief(y) - 0.02) for a, y in ((-0.16, 29.0), (0.16, 29.0), (0.16, 29.75), (-0.16, 29.75))], st(0.4, 0.0), R.a)
            else:
                g, t = 1.45, HALB - r0 - 0.06                       # Uhrengiebel bündig mit dem Helmfuß
                k = [(M - g, T0), (M + g, T0), (M + g, 28.3), (M, 29.8), (M - g, 28.3)]
                flaeche(n, PUTZ, [R.p(x, y, t) for x, y in k], st(0.42), R.a)
                uhr(n, R, M, 27.1, 0.98, t - 0.02, s, False)
                for vz in (-1, 1):
                    flaeche(n, PUTZ, [R.p(M + vz * g, y, w) for y, w in ((T0, t), (28.3, t), (28.3, t + 0.9), (T0, t + 0.3))], st(0.42), R.u * vz)
                    flaeche(n, BLECH, [R.p(M + vz * (g + 0.16), 28.2, t - 0.14), R.p(M, 29.94, t - 0.14), R.p(M, 29.94, t + 1.0), R.p(M + vz * (g + 0.16), 28.2, t + 0.9)][::vz], st(0.42), UP + R.u * vz)
        o = h.lokal(MITTE)
        dreh(n, "Turmblech", (o[0], o[1]), [(0.24, 35.4), (0.10, 35.8)], 8 if s == 0 else 5)
        dreh(n, "Gold", (o[0], o[1]), [(0.02, 35.75), (0.30, 35.9), (0.42, 36.2), (0.30, 36.5), (0.03, 36.64), (0.03, 37.5)], 10 if s == 0 else 6)
    for f in seiten.values():
        a, b = h.lokal(f[0]), h.lokal(f[1])
        h.kollision.vieleck("Putz", [v(a[0], fuss, a[1]), v(b[0], fuss, b[1]), v(b[0], T0, b[1]), v(a[0], T0, a[1])], doppelt=True)
    return h.netze, h.kollision, h.ort
