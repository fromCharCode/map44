"""Grundform des Rudolf-Harbig-Stadions: ein Rundweg an der Vorderwand der Ränge, von dem alles andere nach außen abgetragen wird.

Achsen wie im Spiel: x längs des Spielfelds nach Südsüdwest, z quer dazu nach Westnordwest, y Höhe über Spielnull, Nullpunkt in der Feldmitte.
+z Westtribüne, +x Südtribüne, -x Nordtribüne (Stehplätze), -z Haupttribüne an der Lennéstraße. Lage und Drehung setzt scripts/dynamo.gd.

Maße: Dach aus dem Oberflächenmodell des Freistaats (DOM1, 2024), Grundriss aus den Luftbildern, Reihenzahl nach Beyer Architekten, Höhen der Ränge und
Fassaden aus Fotos gegen das Dach gerechnet. Der Rundweg läuft West, Südwest, Süd, Südost, Haupttribüne, Nordost, Nord, Nordwest.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../stadtteile"))
from lib import Netz, eins, schreibe, v  # noqa: E402,F401

HX, HZ, R0 = 51.0, 31.6, 9.2             # Mittelpunkte der Ecken und Eckradius der Vorderwand (r = 0)
W, SW, S, SO, H, NO, N, NW = range(8)
UP = v(0, 1, 0)
_N = [v(0, 0, 1), v(1, 0, 0), v(0, 0, -1), v(-1, 0, 0)]
LANG = {W: 2 * HX, S: 2 * HZ, H: 2 * HX, N: 2 * HZ}
_START = {W: v(-HX, 0, HZ + R0), S: v(HX + R0, 0, HZ), H: v(HX, 0, -HZ - R0), N: v(-HX - R0, 0, -HZ)}
_MITTE = {SW: v(HX, 0, HZ), SO: v(HX, 0, -HZ), NO: v(-HX, 0, -HZ), NW: v(-HX, 0, HZ)}


def ort(teil, q, r):
    """Punkt und Außenrichtung. q: Meter auf den Geraden, Bogenmaß in den Ecken; r: Abstand hinter der Vorderwand"""
    n0 = _N[teil // 2]
    if teil % 2 == 0:
        return _START[teil] + np.cross(UP, n0) * q + n0 * r, n0
    n = n0 * np.cos(q) + _N[(teil // 2 + 1) % 4] * np.sin(q)
    return _MITTE[teil] + n * (R0 + r), n


class G:
    """Grenze quer durch den Rang: Stelle auf dem Rundweg, dazu ein fester seitlicher Abstand (Gänge bleiben so überall gleich breit)"""

    def __init__(self, teil, q, d=0.0):
        self.teil, self.q, self.d = teil, float(q), float(d)

    def at(self, r):
        return self.q + self.d if self.teil % 2 == 0 else self.q + float(np.arcsin(self.d / (R0 + r)))

    def p(self, r, y):
        return ort(self.teil, self.at(r), r)[0] + UP * y

    def plus(self, d):
        return G(self.teil, self.q, self.d + d)

    def quer(self, r=16.0):
        n = ort(self.teil, self.q, r)[1]
        return np.cross(UP, n)


class GX(G):
    """Grenze in einer Ecke, die parallel zur Haupt- oder Westtribüne läuft: |x| bleibt gleich (Portale auf Feldhöhe)"""

    def __init__(self, teil, x):
        self.teil, self.x = teil, abs(x)
        self.q, self.d = self.at(16.0), 0.0

    def at(self, r):
        c = min((self.x - HX) / (R0 + r), 1.0)
        return float(np.arcsin(c)) if self.teil in (SW, NO) else float(np.arccos(c))

    def plus(self, d):
        # Laufrichtung: In Südwest und Nordost wächst |x| mit dem Weg, in den beiden anderen Ecken fällt es
        return GX(self.teil, self.x + (d if self.teil in (SW, NO) else -d))


def _stuecke(a, b):
    """Teile des Rundwegs zwischen zwei Grenzen mit fester Unterteilung, unabhängig vom Abstand r"""
    t, l = a.teil, []
    while True:
        l.append((t, a if t == a.teil and not l else None, None))
        if t == b.teil and not (len(l) == 1 and a.at(16.0) > b.at(16.0) + 1e-9):
            l[-1] = (t, l[-1][1], b)
            break
        t = (t + 1) % 8
    aus = []
    for t, x, y in l:
        ende = LANG[t] if t % 2 == 0 else np.pi / 2
        q0, q1 = (x.at(16.0) if x else 0.0), (y.at(16.0) if y else ende)
        if q1 - q0 < 1e-6:
            continue
        aus.append((t, x, y, 1 if t % 2 == 0 else max(1, int(np.ceil((q1 - q0) / np.radians(7.6)))), ende))
    return aus


def zug(a, b, r):
    """Punkte, Außenrichtungen und Weglängen von Grenze a nach Grenze b im Abstand r"""
    P, R, L, weg = [], [], [], 0.0
    for t, x, y, n, ende in _stuecke(a, b):
        q0, q1 = (x.at(r) if x else 0.0), (y.at(r) if y else ende)
        m = 1.0 if t % 2 == 0 else R0 + r
        for k in range(n + 1):
            q = q0 + (q1 - q0) * k / n
            p, nn = ort(t, q, r)
            if P and k == 0:
                continue
            P.append(p)
            R.append(nn)
            L.append(weg + (q - q0) * m)
        weg += (q1 - q0) * m
    return np.array(P), np.array(R), np.array(L)


# --- Farben und Bauarten ------------------------------------------------------------------------------------------------------------------------------
# Alles Feste liegt in einem Werkstoff (shaders/dynamo_bau.gdshader). COLOR.rgb Farbe (sRGB), COLOR.a = (Bauart * 16 + Anteil Flutlicht) / 255
LACK, DACH, BETON, TRAPEZ, STUFE, PLATTEN, LEUCHTE, FENSTER, TAFELN, ASPHALT, LAMELLE, TUCH, ROST = range(13)


def f(rgb, art=LACK, flut=0):
    c = np.asarray(rgb, float)
    s = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-9), 1 / 2.4) - 0.055)
    return (*np.clip(s, 0, 1), (art * 16 + flut) / 255.0)


GELB, GELBSTUFE = (0.66, 0.35, 0.012), (0.52, 0.355, 0.014)
SCHWARZ, ROT, WEISS = (0.018, 0.018, 0.020), (0.30, 0.018, 0.020), (0.62, 0.62, 0.60)
B_HELL, B_MITTEL, B_DUNKEL = (0.305, 0.294, 0.27), (0.25, 0.242, 0.225), (0.17, 0.165, 0.155)
STAHL, ZINK, ANTHRAZIT, BLAUGRAU = (0.36, 0.345, 0.30), (0.40, 0.41, 0.41), (0.035, 0.034, 0.038), (0.085, 0.105, 0.135)
MAT, SCHRIFT, STAB, MASCHE, NETZ = "DynamoBau", "DynamoSchrift", "DynamoStab", "DynamoMasche", "DynamoNetz"


def fl(n, mat, pts, farbe, hin, uv=None):
    """Ebene Fläche, Vorderseite in Richtung hin"""
    p = np.asarray(pts, float)
    nn = np.zeros(3)
    for i in range(1, len(p) - 1):
        nn = nn + np.cross(p[i] - p[0], p[i + 1] - p[0])
    if np.linalg.norm(nn) < 1e-9:
        return
    if nn @ np.asarray(hin, float) < 0:
        p = p[::-1]
        uv = None if uv is None else list(uv)[::-1]
    n.vieleck(mat, p, farbe, uv)


def band(n, a, b, p0, p1, farbe, seite=1, mat=MAT, koll=None, uv0=0.0):
    """Streifen längs des Rundwegs zwischen (r, y) p0 und p1. seite 1: von p0 nach p1 = nach außen heißt Oberseite, nach oben heißt Blick zum Feld"""
    A, _, La = zug(a, b, p0[0])
    B, _, Lb = zug(a, b, p1[0])
    A, B = A + UP * p0[1], B + UP * p1[1]
    h = float(np.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    for i in range(len(A) - 1):
        q = [A[i], B[i], B[i + 1], A[i + 1]]
        u = [(La[i], uv0), (Lb[i], uv0 + h), (Lb[i + 1], uv0 + h), (La[i + 1], uv0)]
        # Die Vierecke der Ecken sind leicht verwunden, zwei Dreiecke mit eigener Normale fallen dort nicht auf
        if seite < 0:
            q, u = q[::-1], u[::-1]
        if n is not None:
            n.vieleck(mat, q, farbe, u)
        if koll is not None:
            koll.vieleck("Kollision", q)


def kasten(n, a, b, r0, r1, y0, y1, farbe, koll=None, unten=False, enden=False):
    """Mauer oder Brüstung längs des Rundwegs mit rechteckigem Querschnitt"""
    band(n, a, b, (r0, y0), (r0, y1), farbe, 1, koll=koll)
    band(n, a, b, (r0, y1), (r1, y1), farbe, 1, koll=koll)
    band(n, a, b, (r1, y0), (r1, y1), farbe, -1, koll=koll)
    if unten:
        band(n, a, b, (r0, y0), (r1, y0), farbe, -1)
    if enden:
        for g, vz in ((a, -1), (b, 1)):
            fl(n, MAT, [g.p(r0, y0), g.p(r1, y0), g.p(r1, y1), g.p(r0, y1)], farbe, g.quer((r0 + r1) / 2) * vz)


def wange(n, a, b, umriss, farbe, koll=None):
    """Scheibe quer zum Rundweg zwischen zwei nahen Grenzen, Umriss in (r, y)"""
    A, B = np.array([a.p(r, y) for r, y in umriss]), np.array([b.p(r, y) for r, y in umriss])
    t = eins((B - A).sum(0))
    m = (A.mean(0) + B.mean(0)) / 2
    for q, hin in ((A, -t), (B, t)):
        fl(n, MAT, q, farbe, hin)
        if koll is not None:
            koll.vieleck("Kollision", q)
    for i in range(len(A)):
        j = (i + 1) % len(A)
        q = [A[i], A[j], B[j], B[i]]
        hin = np.cross(A[j] - A[i], t)
        mitte = (A[i] + A[j] + B[i] + B[j]) / 4
        if hin @ (mitte - m) < 0:
            hin = -hin
        fl(n, MAT, q, farbe, hin)


def rohr(n, punkte, r, farbe, k=4):
    n.rohr(MAT, punkte, r, k, enden=False, farbe=farbe)


def saeule(n, punkte, r, farbe, k=12):
    """Rundstütze: wie rohr, aber die Textur läuft hochkant, damit Regenfahnen senkrecht hängen"""
    t = Netz()
    t.rohr(MAT, punkte, r, k, enden=False, farbe=farbe)
    for p, nn, uv, c in t.teile[MAT]:
        n._rein(MAT, p, nn, uv[:, ::-1], c)


def balken(n, a, b, breit, hoch, farbe, oben=UP):
    """Gerader Balken ohne Stirnflächen"""
    n.stab(MAT, a, b, [(-breit / 2, -hoch / 2), (breit / 2, -hoch / 2), (breit / 2, hoch / 2), (-breit / 2, hoch / 2)], oben, enden=False, farbe=farbe)


def quader(n, mitte, gr, farbe, ux=(1, 0, 0), ohne=(), mat=MAT):
    n.quader(mat, mitte, gr, ux, UP, farbe, ohne)


# --- Schrift -----------------------------------------------------------------------------------------------------------------------------------------
ZEICHEN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-:/."
SPALTEN, ZELLE, KEGEL = 8, 128, 92
_breite = {}


def schriftbild(datei, schrift):
    """Zeichentafel aus der Schrift des Spiels (Noto Sans, OFL): 8 x 5 Zellen, weiß auf schwarz"""
    from PIL import Image, ImageDraw, ImageFont
    fo = ImageFont.truetype(schrift, KEGEL)
    im = Image.new("L", (SPALTEN * ZELLE, 5 * ZELLE), 0)
    d = ImageDraw.Draw(im)
    for i, z in enumerate(ZEICHEN):
        x, y = (i % SPALTEN) * ZELLE, (i // SPALTEN) * ZELLE
        b = d.textlength(z, font=fo)
        _breite[z] = b
        d.text((x + (ZELLE - b) / 2, y + 100), z, fill=255, font=fo, anchor="ls")
    _breite["GROSS"] = -fo.getbbox("H", anchor="ls")[1]
    im.save(datei)


def text(n, wort, o, rechts, hoch, gross, farbe=(1, 1, 1), leucht=0.0, breite=None, mitte=False):
    """Schriftzug ab o (Grundlinie links), je Zeichen ein Viereck. gross: Höhe der Großbuchstaben, breite: auf diese Länge gestreckt"""
    k = gross / _breite["GROSS"]
    l = sum(_breite.get(z, KEGEL * 0.25) for z in wort) * k
    sx = 1.0 if breite is None else breite / l
    rechts, hoch, o = eins(rechts), eins(hoch), np.asarray(o, float)
    x = -l * sx / 2 if mitte else 0.0
    c = f(farbe)[:3] + (leucht,)
    for z in wort:
        b = _breite.get(z, KEGEL * 0.25) * k * sx
        if z in ZEICHEN:
            i = ZEICHEN.index(z)
            u0, v0 = (i % SPALTEN) / SPALTEN, (i // SPALTEN) / 5.0
            hb = ZELLE * k * sx / 2
            m = x + b / 2
            q = [o + rechts * (m - hb) + hoch * (100 - ZELLE) * k, o + rechts * (m + hb) + hoch * (100 - ZELLE) * k, o + rechts * (m + hb) + hoch * 100 * k, o + rechts * (m - hb) + hoch * 100 * k]
            n.vieleck(SCHRIFT, q, c, [(u0, v0 + 0.2), (u0 + 1 / SPALTEN, v0 + 0.2), (u0 + 1 / SPALTEN, v0), (u0, v0)])
        x += b
