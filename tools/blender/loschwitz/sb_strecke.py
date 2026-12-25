"""Schwebebahn, freie Strecke: 26 Joche, zwei Kastenträger mit Schiene, Seilrollen, Zugseile, Leitschienen, Fundamente.

Aufruf: python sb_strecke.py [ausgabeordner]. Maße aus schwebebahn.json (sb_masse.py), Jochform nach Fotos von 2006 bis 2022.
Nullpunkt der Modelle: Weltpunkt (6104.17, 0, -279.06), Achsen wie im Spiel.
"""
import json
import os
import sys

import numpy as np

from bau import hoehenschild
from lib import GITTER, KNOTEN, SCHWEISS, Netz, eins, h_profil, kasten_profil, schreibe, v

ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../../../godot/assets/models/loschwitz")
D = json.load(open(os.path.join(os.path.dirname(__file__), "../../../godot/assets/models/loschwitz/schwebebahn.json")))
NULL = v(6104.17, 0, -279.06)
ACHSE = np.array(D["achse"]) - NULL
T0, AB = D["t0"], D["abstand"]
UP = v(0, 1, 0)
STAHL, SCHIENE, SEIL, ZINK, BETON, STEIN = "Stahl", "Schiene", "Seil", "Zink", "Beton", "Stein"
TR_H, TR_B = 0.70, 0.40          # Kastenträger
FERN, WEITE = "StahlFern", "StahlWeit"          # dunkler, weil die Stäbe breiter als in Wirklichkeit sind
GRUBE = -5.45                     # höher darf unter den Wagen nichts Festes stehen, das Spiel senkt das Gelände auf -5,60
SCH = 0.15                       # Schiene samt Rippenplatte über dem Träger


def lage(t):
    """Punkt auf Schienenoberkante der Achse, waagerechte Richtung bergwärts, Querrichtung nach rechts"""
    a = np.clip(t - T0, 0, len(ACHSE) - 1.001)
    i = int(a)
    p = ACHSE[i] * (1 - (a - i)) + ACHSE[i + 1] * (a - i)
    j, k = max(i - 1, 0), min(i + 2, len(ACHSE) - 1)
    f = (ACHSE[k] - ACHSE[j]) * v(1, 0, 1)
    f = eins(f)
    return p, f, np.cross(f, UP)


def bahn(t, q, h=0.0):
    p, f, n = lage(t)
    return p + n * q + UP * h


class Joch:
    """Zeichenhilfe in der Jochebene: q quer, y unter Schienenoberkante"""

    def __init__(self, netz, t, stufe, fern=False):
        self.n, self.stufe, self.fern, self.t = netz, stufe, fern, float(t)
        self.p, self.f, self.q = lage(t)

    def w(self, q, y, f=0.0):
        return self.p + self.q * q + UP * y + self.f * f

    def stab(self, a, b, br=0.24, tiefe=0.30, h=True, mat=None):
        if self.stufe == 0 and h:
            prof = h_profil(br, tiefe, 0.018, 0.012)
        else:
            prof = kasten_profil(br, tiefe)
        if self.stufe == 2 and self.fern:          # ab 300 m: Stäbe breiter, dafür dunkler, sonst zerfallen sie in einzelne Bildpunkte
            prof = kasten_profil(max(br * 1.8, 0.36), max(tiefe * 1.3, 0.36))
        self.n.stab(mat or (FERN if self.fern else STAHL), self.w(*a), self.w(*b), prof, self.f, enden=self.stufe == 0)

    def blech(self, umriss, tiefe=0.30):
        if self.stufe == 0:
            for s in (-1, 1):
                self.n.platte(STAHL, umriss, self.w(0, 0, s * (tiefe / 2 + 0.008)), self.q, UP, 0.016, rueck=False)
        elif self.stufe == 1:
            self.n.platte(STAHL, umriss, self.w(0, 0), self.q, UP, tiefe + 0.02, rand=False)

    def spiegel(self, umriss, tiefe=0.30):
        self.blech(umriss, tiefe)
        self.blech([(-x, y) for x, y in umriss], tiefe)


def krone(j):
    """Kopf mit den beiden Auslegern"""
    s = j.stufe
    for z in (-1, 1):
        if s < 2:
            j.stab((z * 2.52, -0.44), (z * 0.70, -0.33), 0.20, 0.26)
            j.stab((z * 0.70, -0.33), (0, -0.28), 0.20, 0.26)
            j.stab((z * 0.78, -1.22), (z * 2.30, -0.66), 0.20, 0.24)
        else:
            j.stab((z * 2.52, -0.52), (0, -0.36), 0.36, 0.26)
            j.stab((z * 0.70, -1.22), (z * 2.45, -0.62), 0.24, 0.24)
        j.blech([(z * 2.54, -0.32), (z * 2.54, -0.86), (z * 2.36, -0.82), (z * 1.92, -0.62), (z * 1.72, -0.40)], 0.24)
        j.blech([(z * 0.27, -0.50), (z * 0.55, -0.52), (z * 0.74, -0.62), (z * 1.00, -0.96), (z * 0.98, -1.12), (z * 0.78, -1.40), (z * 0.44, -1.40), (z * 0.27, -1.12)])
    j.blech([(-0.36, -0.20), (0.36, -0.20), (0.33, -0.46), (0.17, -0.66), (-0.17, -0.66), (-0.33, -0.46)])
    if s < 2:
        j.stab((-0.5, -1.14), (0.5, -1.14), 0.14, 0.20)
        j.blech([(-0.17, -1.02), (0.17, -1.02), (0.14, -1.33), (-0.14, -1.33)])
        for z in (-1, 1):
            # Laufbleche für die Wartung
            j.n.quader(ZINK, j.w(z * 1.08, -1.72), (0.64, 0.05, 0.34), j.q, UP)


def raute(j, y0, y1):
    """Ausfachung des Schafts: Diagonalen von der Mitte zu den Pfosten und zurück, Riegel auf halber Höhe"""
    m = (y0 + y1) / 2
    if j.stufe == 2:
        return
    for z in (-1, 1):
        j.stab((z * 0.07, y0 - 0.10), (z * 0.52, m + 0.12), 0.11, 0.18)
        j.stab((z * 0.52, m - 0.12), (z * 0.07, y1 + 0.18), 0.11, 0.18)
    j.stab((-0.52, m), (0.52, m), 0.14, 0.20)
    j.stab((-0.52, y1), (0.52, y1), 0.14, 0.20)
    j.blech([(-0.18, y1 + 0.30), (0.18, y1 + 0.30), (0.18, y1 - 0.06), (-0.18, y1 - 0.06)])


def leiter(j, oben, unten):
    if j.stufe:
        return
    for q in (-0.34, 0.02):
        j.n.stab(ZINK, j.w(q, oben, -0.20), j.w(q, unten, -0.20), kasten_profil(0.035, 0.02), j.f, GITTER, enden=False)
    for y in np.arange(oben - 0.2, unten, -0.30):
        j.n.stab(ZINK, j.w(-0.34, y, -0.20), j.w(0.02, y, -0.20), kasten_profil(0.022, 0.022), UP, GITTER, enden=False)


# Stützmauer am Veilchenweg: Die Karte hat links und rechts der Bahn eine Mauer, darunter fehlt sie. Punkte (Bahnweg, quer), Krone je Abschnitt
MAUER = [(-13.1, -5.9), (-10.9, -3.1), (-8.75, -0.35), (-6.4, 2.6), (-4.6, 4.9)]
# Höhenbeschränkung 2,6 m am Veilchenweg (Einbahnstraße bergab): Standort in der Karte, Boden, Fahrtrichtung
SCHILDER = [((6098.52, 17.95, -271.40), (-24.7, -15.4))]
KRONE = [19.25, 19.45, 19.45, 19.70]
WEG_HOCH = lambda q: 17.30 + 0.09 * q          # noqa: E731  Gelände vor der Mauer
SOCKEL = {}                       # Oberkanten für die Anschüttung im Spiel: Bahnweg -> [Mitte quer, halbe Breite quer, halbe Länge, Höhe]


def mauer(n, stufe):
    """Sandsteinquader mit Abdeckplatte, unter dem Stützenfuß eine Vorlage, dahinter ein Kiesstreifen bis ans gewachsene Gelände"""
    hoch = lambda p, y: v(bahn(p[0], p[1])[0], y, bahn(p[0], p[1])[2])          # noqa: E731
    for a, b, k in zip(MAUER[:-1], MAUER[1:], KRONE):
        A, B = hoch(a, 0), hoch(b, 0)
        e = eins(B - A)
        r = np.cross(e, UP)                                        # vom Weg weg oder zum Weg hin, je nach Umlauf
        if np.dot(r, hoch((a[0] + 1, a[1]), 0) - A) < 0:
            r = -r
        L = np.linalg.norm(B - A)
        u = min(WEG_HOCH(a[1]), WEG_HOCH(b[1])) - 0.7
        m = (A + B) / 2
        n.quader("Quader", v(m[0], (u + k - 0.14) / 2, m[2]), (L, k - 0.14 - u, 0.56), e, UP, (1, 1, 0.62, 1), ohne=("-y",))
        n.quader("Werkstein", v(m[0], k - 0.07, m[2]) - r * 0.02, (L + 0.06, 0.14, 0.70), e, UP, (1, 0, 0.6, 1))
        if stufe < 2:
            c = m + r * 0.95
            n.quader(BETON, v(c[0], k - 0.42, c[2]), (L, 0.4, 1.4), e, UP, (0.9, 0, 0.7, 1), ohne=("-y",))
    c, f, q = lage(-8.62)
    c = hoch((-8.62, -0.62), 0)
    u, k = WEG_HOCH(-1.5) - 0.7, KRONE[1]
    n.quader("Quader", v(c[0], (u + k - 0.02) / 2, c[2]), (1.16, k - 0.02 - u, 1.7), f, UP, (1, 1, 0.62, 1), ohne=("-y",))
    n.quader("Werkstein", v(c[0], k - 0.01, c[2]), (1.32, 0.16, 1.86), f, UP, (1, 0, 0.6, 1))


def fundament(j, q0, q1, boden, breit=0.64, mat=BETON, hoch=0.10, bauen=True):
    """Streifen unter den Füßen: Oberkante knapp über dem gezeichneten Gelände, unten 0,6 m im Boden"""
    qs = np.linspace(q0, q1, 13)
    g = [[np.interp(q, np.arange(-5.5, 5.51, 0.5), boden[k]) for q in qs] for k in ("hoch", "tief")]
    # An einer Böschungskante zählt die Höhe unter dem Fuß, sonst stünde der Sockel talseits über einen Meter frei
    o = max(g[0]) if max(g[0]) - min(g[0]) < 0.6 or q1 - q0 > 1.2 else g[0][6] + 0.1
    top = min(o + hoch - j.p[1], GRUBE)
    if not bauen:
        return top
    unt = min(min(g[1]) - 0.6 - j.p[1], top - 0.7)
    if j.t > 0:
        SOCKEL[(round(j.t, 2), round((q0 + q1) / 2, 2))] = [round(j.t, 2), round((q0 + q1) / 2, 2), round((q1 - q0) / 2, 2), round(breit / 2, 2), round(float(top + j.p[1]), 2)]
    j.n.quader(mat, j.w((q0 + q1) / 2, (top + unt) / 2), (q1 - q0, top - unt, breit), j.q, UP, (0.9, 0.0, 0.55, 1), ohne=("-y",))
    return top


def querfall(boden, q0, q1):
    """Höhenunterschied des Geländes quer zur Bahn unter dem Streifen"""
    y = np.interp(np.linspace(q0, q1, 13), np.arange(-5.5, 5.51, 0.5), boden["hoch"])
    return y.max() - y.min()


def schuh(j, q, y, z):
    j.blech([(q - 0.30, y), (q + 0.30, y), (q + 0.30, y + 0.10), (q - z * 0.02 + 0.10, y + 0.42), (q - z * 0.32 - 0.02, y + 0.42), (q - 0.30, y + 0.12)] if z > 0 else
            [(q - 0.30, y), (q + 0.30, y), (q + 0.30, y + 0.12), (q + 0.34, y + 0.42), (q - 0.08, y + 0.42), (q - 0.30, y + 0.10)], 0.30)
    if j.stufe == 0:
        j.n.quader(STAHL, j.w(q, y - 0.03), (0.66, 0.06, 0.46), j.q, UP, (1, 0, 0.3, 1))


def joch_weit(netz, t, boden):
    """Ab 700 m: Schaft, Beine und Ausleger als breite Flächen in der mittleren Helligkeit des Fachwerks"""
    j = Joch(netz, t, 2, True)
    y = lambda q: float(np.interp(q, np.arange(-5.5, 5.51, 0.5), boden["hoch"])) - j.p[1]          # noqa: E731
    H = -y(0.0)
    w = lambda a, b, br, ti: netz.stab(WEITE, j.w(*a), j.w(*b), kasten_profil(br, ti), j.f)          # noqa: E731
    w((-2.6, -0.62), (2.6, -0.62), 0.62, 0.5)
    if t < -22:
        for z in (-1, 1):
            w((z * 1.335, -0.6), (z * 1.335, y(z * 1.335)), 0.62, 0.6)
        return
    k1 = -2.95 if H < 7.0 else -4.62
    w((0, -0.6), (0, k1), 1.15, 0.6)
    a, b = (-4.0, -0.62) if t == -8.6 else (-1.9, 1.9) if t == -19.0 else (-1.5, 1.5) if H < 7.0 else (-3.9 - 0.06 * max(H - 8, 0), 3.9 + 0.06 * max(H - 8, 0))
    for z, q in ((-1, a), (1, b)):
        w((z * 0.40, k1 + 0.2), (q, y(q)), 0.72, 0.6)
    if H > 9.0:
        w((-2.2, (k1 + y(0)) / 2 - 0.3), (2.2, (k1 + y(0)) / 2 - 0.3), 0.55, 0.4)


def joch(netz, t, boden, stufe, nr, fern=False):
    if stufe == 3:
        return joch_weit(netz, t, boden)
    j = Joch(netz, t, stufe, fern)
    S = j.p[1]
    H = S - boden["boden"][5]
    if t < -22:
        # Portalrahmen am unteren Bogen: zwei Pfosten im Abstand 2,67 m, Obergurt als flaches Vieleck mit Sprengwerk
        portal(j, fundament(j, -2.0, 2.0, boden))
        return
    krone(j)
    if H < 7.0:
        k1, wf = -2.95, 1.75 if H > 5.6 else 1.30
    else:
        k1, wf = -4.62, 3.9 + 0.06 * max(H - 8.0, 0)
    fuss = [(-wf, -1), (wf, 1)]
    pfosten = [-0.62, 0.62]
    if t == -19.0:
        fuss = [(-1.9, -1), (1.9, 1)]
    if t == -8.6:
        fuss = [(-4.0, -1), (-0.62, 1)]         # rechts liegt der Veilchenweg: das rechte Bein steht unter dem linken Pfosten
    fest = nr == 24
    # Am Querhang bekommt jedes Bein seinen eigenen Sockel, das talseitige läuft in seiner Flucht weiter nach unten
    einzeln = querfall(boden, fuss[0][0] - 0.55, fuss[1][0] + 0.55) > 0.42
    if einzeln:
        top = max(np.interp(q, np.arange(-5.5, 5.51, 0.5), boden["hoch"]) for q, _ in fuss) + 0.10 - S
    else:
        top = fundament(j, min(f[0] for f in fuss) - 0.55, max(f[0] for f in fuss) + 0.55, boden, 2.6 if fest else 0.64, BETON, 0.30 if fest else 0.10)
    for q in pfosten:
        j.stab((q, -0.36), (q, k1), 0.24, 0.30)
    if k1 < -4:
        raute(j, -1.14, k1 + 0.06)
    else:
        if stufe < 2:
            j.stab((-0.5, k1 + 0.05), (0.5, k1 + 0.05), 0.16, 0.20)
            for z in (-1, 1):
                j.stab((z * 0.07, -1.28), (z * 0.50, k1 + 0.25), 0.11, 0.18)
    ya = k1 - 0.10
    unten = top + 0.10
    Hl = ya - unten
    n = 1 if Hl < 2.3 else 2 if Hl < 5.0 else 3 if Hl < 8.0 else 4
    g = 1.22 ** np.arange(n)
    ys = ya - Hl * np.r_[0, np.cumsum(g)] / g.sum()
    qa = lambda z, y: z * 0.64 + (dict((b, a) for a, b in fuss)[z] - z * 0.64) * (ya - y) / Hl          # noqa: E731
    fuesse = {}
    for z in (-1, 1):
        fy = unten
        if einzeln:
            for _ in range(3):
                q = qa(z, fy) if t != -8.6 or z < 0 else -0.62
                fy = fundament(j, q - 0.55, q + 0.55, boden, bauen=False) + 0.10
            fundament(j, q - 0.55, q + 0.55, boden)
        fuesse[z] = fy
        j.stab((z * 0.64, ya + 0.08), (qa(z, fy), fy), 0.24, 0.30)
        q1 = qa(z, k1 - 0.55)
        ri = np.sign(q1 - z * 0.64) or z
        j.blech([(z * 0.40, k1 + 0.34), (z * 0.78, k1 + 0.40), (z * 0.82, k1 - 0.02), (q1 + ri * 0.13, k1 - 0.48), (q1 - ri * 0.10, k1 - 0.55), (z * 0.44, k1 - 0.42), (z * 0.36, k1 - 0.05)]
                if t != -8.6 or z < 0 else [(0.40, k1 + 0.34), (0.78, k1 + 0.40), (0.80, k1 - 0.10), (0.62, k1 - 0.50), (0.30, k1 - 0.42), (0.36, k1)])
        schuh(j, qa(z, fy), fy - 0.02, z)
    if t == -8.6:
        j.stab((-0.62, ya + 0.08), (-0.62, fuesse[1]), 0.24, 0.30)
        if stufe < 2:
            j.stab((-3.8, unten + 0.12), (-0.7, unten + 0.12), 0.14, 0.18)
            j.stab((-0.62, ya - 0.2), (-2.35, (ya + unten) / 2), 0.12, 0.18)
        leiter(j, -1.4, unten)
        return
    for i in range(n):
        y0, y1 = ys[i], ys[i + 1] + (0.14 if i == n - 1 else 0)
        a, b = qa(1, y0), qa(1, y1)
        if stufe < 2:
            for z in (-1, 1):
                j.stab((z * (a - 0.08), y0 - 0.12), (z * 0.10, y1 + 0.16), 0.16 if i == 0 else 0.12, 0.20)
                if i < n - 1:
                    d = 0.24
                    k = (b - a) / max(y0 - y1, 0.1)
                    j.blech([(z * (b - 0.36), y1 + 0.10), (z * (b - k * d + 0.10), y1 + d + 0.04), (z * (b + 0.17), y1 + 0.02), (z * (b + k * d + 0.14), y1 - d), (z * (b + k * d - 0.16), y1 - d - 0.02), (z * (b - 0.36), y1 - 0.10)])
            j.stab((-b + 0.06, y1), (b - 0.06, y1), 0.13, 0.18)
            j.blech([(-0.22, y1 + 0.32), (0.22, y1 + 0.32), (0.22, y1 - 0.08), (-0.22, y1 - 0.08)])
        elif i < n - 1:
            j.stab((-b, y1), (b, y1), 0.16, 0.16)
    leiter(j, -1.4, unten)


def portal(j, unten, br=1.335):
    """Rahmen mit zwei Pfosten: am unteren Bogen und in beiden Hallen"""
    s = j.stufe
    for z in (-1, 1):
        j.stab((z * br, -0.45), (z * br, unten), 0.34, 0.32)
        j.stab((z * 2.52, -0.62), (z * br, -0.38), 0.22, 0.26)
        j.stab((z * br, -0.38), (z * 0.0, -0.24), 0.22, 0.26)
        j.stab((z * br, -1.18), (z * 2.45, -0.72), 0.22, 0.24)
        if s < 2:
            j.stab((z * (br - 0.1), -1.05), (z * 0.24, -0.42), 0.16, 0.20)
            j.blech([(z * 2.54, -0.46), (z * 2.54, -0.94), (z * 2.30, -0.90), (z * 1.95, -0.72), (z * 1.95, -0.50)], 0.26)
            j.blech([(z * (br - 0.42), -1.06), (z * (br - 0.16), -0.88), (z * (br + 0.16), -0.88), (z * (br + 0.40), -0.96), (z * (br + 0.36), -1.20), (z * (br + 0.18), -1.36), (z * (br - 0.18), -1.36), (z * (br - 0.42), -1.26)])
            j.blech([(z * (br - 0.30), -0.28), (z * (br + 0.24), -0.34), (z * (br + 0.18), -0.60), (z * (br - 0.18), -0.60)])
            j.n.quader(STAHL, j.w(z * br, unten + 0.04), (0.60, 0.08, 0.52), j.q, UP, (1, 0, 0.3, 1))
    j.stab((-br, -1.16), (br, -1.16), 0.20, 0.24)
    if s < 2:
        j.blech([(-0.32, -0.14), (0.32, -0.14), (0.28, -0.44), (-0.28, -0.44)])


def traeger(netz, t0, t1, stufe, joche):
    """Kastenträger mit Gurten, Schiene auf Rippenplatten, Stoßlaschen an den Jochen"""
    n = max(2, int(np.ceil((t1 - t0) / (1.6 if stufe == 0 and t0 < 0 else 2.7 if stufe < 2 else 9.0))))
    ts = np.linspace(t0, t1, n + 1)
    for s in (-1, 1):
        q = s * AB
        quer = [lage(t)[2] for t in ts]
        o = lambda h: [bahn(t, q, h) for t in ts]          # noqa: E731
        m = -SCH - TR_H / 2
        if stufe >= 2:
            netz.zug(WEITE if stufe == 3 else STAHL, o(m + 0.05), kasten_profil(TR_B + (stufe - 2) * 0.15, TR_H + 0.1 + (stufe - 2) * 0.1), quer=quer)
            continue
        netz.zug(STAHL, o(m), kasten_profil(TR_B - 0.06, TR_H - 0.05), quer=quer, enden=False)
        netz.zug(STAHL, o(-SCH - 0.015), kasten_profil(TR_B + 0.06, 0.03), quer=quer)
        netz.zug(STAHL, o(-SCH - TR_H + 0.015), kasten_profil(TR_B + 0.02, 0.03), quer=quer)
        netz.zug(SCHIENE, o(-0.06), kasten_profil(0.07, 0.12), quer=quer)
        netz.zug(SCHIENE, o(-SCH + 0.015), kasten_profil(0.20, 0.03), quer=quer)
        if stufe == 0:
            for t in np.arange(t0 + 0.35, t1, 0.72):
                p, f, nn = lage(t)
                d = eins(bahn(t + 0.5, q) - bahn(t - 0.5, q))
                netz.quader(STAHL, bahn(t, q, -SCH + 0.02), (0.20, 0.035, TR_B + 0.03), d, np.cross(nn, d), (1, 0, 0.1, 1), ohne=("-y",))
            for t in joche:
                if t0 <= t < t1:
                    d = eins(bahn(t + 0.5, q) - bahn(t - 0.5, q))
                    u = np.cross(lage(t)[2], d)
                    for z in (-1, 1):
                        netz.platte(STAHL, [(-0.34, -0.31), (0.34, -0.31), (0.34, 0.31), (-0.34, 0.31)], bahn(t, q + z * (TR_B / 2 - 0.022), m), d, u, 0.018, rueck=False if z < 0 else True)
        # Rollenträger des Zugseils: am Joch ein nach außen spitzer Kragarm, dazwischen ein Bügel an der Innenseite
        for i, t in enumerate(joche):
            if not t0 <= t < t1:
                continue
            p, f, nn = lage(t)
            unten = -SCH - TR_H
            netz.platte(STAHL, [(-0.20, 0.0), (0.26, 0.0), (0.45, 0.14), (0.50, 0.05), (0.30, -0.34), (-0.20, -0.30)], bahn(t, q, unten - 0.02), nn * s, UP, 0.34, SCHWEISS)
            tm = t + 4.1
            if tm < t1:
                for z in (-1, 1):
                    a = bahn(tm + z * 0.42, q - s * (TR_B / 2 + 0.03), unten + 0.42)
                    b = bahn(tm + z * 0.12, q - s * (TR_B / 2 + 0.16), unten - 0.34)
                    netz.stab(STAHL, a, b, kasten_profil(0.14, 0.05), nn, enden=False)
                netz.platte(STAHL, [(-0.12, 0), (0.44, 0.02), (0.50, 0.16), (0.36, 0.14), (0.30, 0.10), (-0.12, 0.10)], bahn(tm, q - s * (TR_B / 2 + 0.05), unten - 0.42), -nn * s, UP, 0.30, SCHWEISS)
            if stufe == 0:
                for tr in (t, tm):
                    if tr < t1:
                        c = bahn(tr, q - s * (TR_B / 2 + 0.24), unten - 0.22)
                        netz.rohr(SEIL, [c - nn * 0.05, c + nn * 0.05], 0.13, 10)
        if stufe == 0:
            netz.rohr(SEIL, [bahn(t, q - s * (TR_B / 2 + 0.24), -SCH - TR_H - 0.07) for t in ts], 0.022, 5, enden=False)


def leitschiene(netz, t0, t1, stufe, trichter_oben, trichter_unten, boden):
    """Leitschienenpaar am Boden unter jedem Wagen: U-Profile mit Querstegen auf Betonsockeln, am Einlauf gespreizt"""
    if stufe >= 2:
        return
    for s in (-1, 1):
        q, y = s * AB, -4.98
        ts = np.arange(t0, t1 + 0.01, 1.6)
        for z in (-1, 1):
            w = []
            for t in ts:
                sp = 0.17
                if trichter_oben and t > t1 - 1.7:
                    sp = 0.17 + 0.42 * (t - (t1 - 1.7)) / 1.7
                if trichter_unten and t < t0 + 1.7:
                    sp = 0.17 + 0.42 * (t0 + 1.7 - t) / 1.7
                w.append(bahn(t, q + z * sp, y))
            netz.zug(ZINK, w, kasten_profil(0.09, 0.16) if stufe else [(-0.05, -0.09), (0.05, -0.09), (0.05, 0.09), (0.02, 0.09), (0.02, -0.05), (-0.02, -0.05), (-0.02, 0.09), (-0.05, 0.09)], enden=False)
        if stufe == 0:
            for t in np.arange(t0 + 1.8, t1 - 1.8, 0.62):
                netz.stab(ZINK, bahn(t, q - 0.24, y - 0.02), bahn(t + 0.12, q + 0.24, y - 0.02), kasten_profil(0.05, 0.04), art=GITTER)
        for t in np.arange(t0 + 0.7, t1, 4.1):
            p, f, nn = lage(t)
            c = bahn(t, q, y - 0.10)
            g = min(boden(t) - 0.9, c[1] - 1.6)          # talseitig fällt der Hang weiter ab, die Karte kennt die Fahrgrube nicht, dort liegt ihr Gelände höher als der Sockel
            netz.quader(BETON, v(c[0], (c[1] + g) / 2, c[2]), (0.8, c[1] - g, 1.6), f, UP, (0.9, 0, 0.55, 1), ohne=("-y",))


def kollision(netz, t, boden, nr):
    j = Joch(netz, t, 2)
    joch(netz, t, boden, 2, nr)
    return j


def main():
    J = [(j["t"], j) for j in D["joche"]]
    for t, j in J:
        if t == -8.6:          # beide Füße stehen auf Höhe der Mauerkrone, das Geländemodell verschleift die Kante
            j["hoch"] = [max(h, KRONE[1] - 0.10) if -5.0 <= -5.5 + 0.5 * i <= 0.5 else h for i, h in enumerate(j["hoch"])]
    T = [t for t, _ in J]
    bod = lambda t: float(np.interp(t, T, [b["boden"][5] for _, b in J]))          # noqa: E731
    knoten = {}
    for k, (a, b) in enumerate(((-41.0, 21.0), (21.0, 78.0), (78.0, 135.2), (135.2, 178.5))):
        for stufe, nm in enumerate(("nah", "mittel", "fern", "weit")):
            m = Netz()
            traeger(m, a, b, stufe, T)
            for i, (t, g) in enumerate(J):
                if a <= t < b:
                    joch(m, t, g, stufe, i + 5, stufe == 2)
            if k == 0:
                mauer(m, stufe)
                for ort, blick in SCHILDER:
                    hoehenschild(m, v(*ort) - NULL, blick, "2,6m", stufe)
                leitschiene(m, -41.0, -21.6, stufe, True, False, bod)
            if k == 3:
                leitschiene(m, 147.0, 171.3, stufe, True, True, bod)          # der Steinweg (t 172 bis 177) bleibt frei
            knoten["strecke%d_%s" % (k + 1, nm)] = m
        m = Netz()
        for i, (t, g) in enumerate(J):
            if a <= t < b:
                joch(m, t, g, 2, i + 5)
        if k == 0:
            mauer(m, 2)
        knoten["strecke%d_kollision" % (k + 1)] = m
    schreibe(os.path.join(ZIEL, "sb_strecke.glb"), knoten)
    datei = os.path.join(ZIEL, "schwebebahn.json")
    d = json.load(open(datei))
    d["sockel"] = [SOCKEL[k] for k in sorted(SOCKEL)]
    d["mauer"] = {"linie": MAUER, "krone": KRONE, "weg": [17.30, 0.09]}
    # Lichtpunkte für den Betrieb: [x, y, z, Reichweite, Stärke], je drei in den Hallen, dazu Vorhalle und Straßenlampe der Talstation
    d["lichter"] = [[round(float(x), 2) for x in bahn(t, 0, -0.9) + NULL] + [11.0, 1.5] for t in (-64.0, -55.0, -46.0, 181.0, 187.5, 194.0)]
    d["lichter"] += [[6045.84, 6.4, -237.12, 7.0, 1.0], [6043.9, 11.6, -234.84, 11.0, 1.2, 1]]          # sechster Wert: brennt die ganze Nacht
    d["wagenlicht"] = -2.75
    json.dump(d, open(datei, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main()
