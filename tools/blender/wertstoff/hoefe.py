"""Die acht Wertstoffhöfe der Stadt: Lage jedes Behälters, feste Bauten, Zäune, Bodenbelag.

Abgelesen aus dem Luftbild der Landeshauptstadt Dresden (Flug 2025/26, 10 cm) und dem DOP20 des GeoSN (Reick, Leuben, Loschwitz), Höhen aus DOM1
minus DGM1 des GeoSN, Grundstücke und Zäune aus OpenStreetMap. Aussehen nach Straßenfotos (Panoramax, CC BY-SA) und Fotos aus Wikimedia Commons.
Kein Hof hat eine Rampe: Alle Flächen sind eben, die Mulden stehen auf dem Boden.

Aufruf: venv/bin/python tools/blender/wertstoff/hoefe.py
Ausgabe: godot/assets/models/wertstoff/hof_<name>.glb (feste Bauten) und hoefe.json (Behälter, Zäune, Autos, Leute).

Richtungen sind Kompasswinkel der Längsachse (0 Nord, 90 Ost), Orte x Ost, z Süd in Spielkoordinaten.
Stück: (Art, x, z, Richtung, Farbe, Füllung)
"""
import json
import os

import numpy as np

from fuellung import _bretter  # noqa: F401
from lib import schreibe
from satz import BETON, FEST, GLAS, MATT, Teil, drehung, eins, farbe, v

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "..", "..", "..", "godot", "assets", "models", "wertstoff")
KACHELN = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles")
MITTE = {"hammerweg": (880, -4395), "friedrichstadt": (-1545, 125), "johannstadt": (2957, -610), "reick": (4312, 3993), "plauen": (-1718, 4332), "leuben": (7145, 5915),
         "kaditz": (-3225, -2325), "loschwitz": (7373, -738)}
KACHEL = {"hammerweg": "410_5660", "friedrichstadt": "408_5656", "johannstadt": "412_5656", "reick": "414_5652", "plauen": "408_5650", "leuben": "418_5650", "kaditz": "406_5658",
          "loschwitz": "418_5656"}
# Wege der Karte (OSM-Kennung), auf denen Mulden, Boxen oder Autos stehen: dort fährt kein Verkehr. Die Durchfahrt am Hammerweg ist frei
WEGE = {"friedrichstadt": [28362924], "johannstadt": [166518334, 1567383615, 1569360540], "reick": [221361442], "plauen": [238965522, 1386583028, 1386583029], "leuben": [800142741], "kaditz": [1485101671]}
# linear, an den Fotos gemessen und auf höchstens 0,7 begrenzt
FARBEN = {"orange": (.66, .165, .014), "orange_alt": (.46, .125, .020), "gruen": (.045, .27, .075), "dunkelgruen": (.018, .085, .035), "rot": (.38, .032, .026), "rostrot": (.24, .060, .038),
          "blau": (.028, .075, .26), "grau": (.24, .25, .26), "weiss": (.60, .60, .56), "beige": (.46, .385, .27), "schwarz": (.017, .018, .019), "gelb": (.60, .38, .025), "dunkel": (.06, .055, .05), "braun": (.150, .078, .050), "anthrazit": (.030, .034, .036), "hellgelb": (.62, .44, .17)}
TAFEL = {"gruen": 0, "holz": 1, "sperr": 2, "schrott": 3, "pappe": 4, "schutt": 6}

_gelaende = {}


def hoehe(name, x, z):
    k = KACHEL[name]
    if k not in _gelaende:
        _gelaende[k] = np.fromfile(os.path.join(KACHELN, k, "terrain.f32"), np.float32).reshape(2000, 2000)
    e, n = [int(q) for q in k.split("_")]
    fx, fz = x - (e * 1000 - 411000) - .5, z - (5656200 - (n + 2) * 1000) - .5
    i, j = int(np.floor(fz)), int(np.floor(fx))
    a, b, g = fz - i, fx - j, _gelaende[k]
    return float((g[i, j] * (1 - b) + g[i, j + 1] * b) * (1 - a) + (g[i + 1, j] * (1 - b) + g[i + 1, j + 1] * b) * a)


def reihe(art, a, b, n, ri, farben, fuell=("",)):
    """n Stück gleichmäßig von a nach b"""
    fr = farben if isinstance(farben, (list, tuple)) else [farben]
    return [(art, a[0] + (b[0] - a[0]) * i / max(n - 1, 1), a[1] + (b[1] - a[1]) * i / max(n - 1, 1), ri, fr[i % len(fr)], fuell[i % len(fuell)]) for i in range(n)]


def mulden(orte, ri, fuell, farben="orange"):
    fr = farben if isinstance(farben, (list, tuple)) else [farben]
    w = ri if isinstance(ri, (list, tuple)) else [ri] * len(orte)
    return [("mulde", x, z, w[i], fr[i % len(fr)], fuell[i % len(fuell)]) for i, (x, z) in enumerate(orte)]


def feld(art, ecken, laengs, farbe_, pa=1.42, pb=1.13, saat=1):
    """Dicht gestellte Behälter: füllt ein Vieleck mit einem Raster. laengs: Peilung der Breitseite, pa und pb Abstand längs und quer dazu"""
    z = np.random.default_rng(saat)
    w = np.radians(laengs)
    a, b = np.array((np.sin(w), -np.cos(w))), np.array((np.cos(w), np.sin(w)))
    E = np.array(ecken, float)
    drin = lambda p: sum(((E[i][1] > p[1]) != (E[i - 1][1] > p[1])) and p[0] < (E[i - 1][0] - E[i][0]) * (p[1] - E[i][1]) / (E[i - 1][1] - E[i][1]) + E[i][0] for i in range(len(E))) % 2          # noqa: E731
    m, aus = E.mean(0), []
    for i in range(-40, 41):
        for j in range(-40, 41):
            p = m + a * i * pa + b * j * pb
            if drin(p):
                p = p + z.normal(size=2) * .025
                aus.append((art, p[0], p[1], laengs + 90, farbe_, ""))
    return aus


OR = ["orange", "orange", "orange_alt"]


class Bau(Teil):
    """Feste Bauten eines Hofs, Nullpunkt in der Hofmitte auf Geländehöhe"""

    def __init__(self, name):
        super().__init__()
        self.name, self.o = name, MITTE[name]
        self.y0 = hoehe(name, *self.o)
        self.fest = []          # Kollision: [x, y, z, Länge, Höhe, Breite, Richtung in Grad]
        self.umriss = []        # Grundrisse der Häuser, darin wächst nichts
        self.boden = Teil()     # Platten und Markierungen: y ist der Abstand zum Boden, wertstoff.gd legt sie auf das fertige Gelände

    def p(self, x, z, y=0.0, grund=None):
        return v(x - self.o[0], (hoehe(self.name, x, z) if grund is None else grund) - self.y0 + y, z - self.o[1])

    def grund(self, ecken):
        return [hoehe(self.name, *q) for q in ecken]

    def sperre(self, a, b, h, d, g):
        a, b = np.array(a, float), np.array(b, float)
        m, l = (a + b) / 2, float(np.hypot(*(b - a)))
        self.fest.append([round(float(q), 3) for q in (m[0] - self.o[0], g - self.y0 + h / 2 - .2, m[1] - self.o[1], l, h + .4, d, np.degrees(np.arctan2(-(b - a)[1], (b - a)[0])))])

    def wand(self, a, b, h, d=.8, mat="Block", sperre=True):
        """Gerade Wand der Dicke d von a nach b, Oberkante waagerecht"""
        g = max(self.grund([a, b]))
        t = min(self.grund([a, b])) - .4
        pa, pb = self.p(*a, grund=0), self.p(*b, grund=0)
        u = eins(v(pb[0] - pa[0], 0, pb[2] - pa[2]))
        q = v(-u[2], 0, u[0]) * d / 2
        y0, y1 = t - self.y0, g + h - self.y0
        L = float(np.hypot(pb[0] - pa[0], pb[2] - pa[2]))
        for s in (-1, 1):
            e = [pa * v(1, 0, 1) + q * s, pb * v(1, 0, 1) + q * s]
            uv = [(0, -.4), (L, -.4), (L, h), (0, h)]
            e = e if s > 0 else e[::-1]
            self.vieleck(mat, [e[0] + v(0, y0, 0), e[1] + v(0, y0, 0), e[1] + v(0, y1, 0), e[0] + v(0, y1, 0)], [(.7, 1, .6, 1), (.7, 1, .6, 1), (1, 1, .35, 1), (1, 1, .35, 1)], uv)
        for k, s in ((pa, 1), (pb, -1)):
            e = [k * v(1, 0, 1) - q * s, k * v(1, 0, 1) + q * s]
            self.vieleck(mat, [e[0] + v(0, y0, 0), e[1] + v(0, y0, 0), e[1] + v(0, y1, 0), e[0] + v(0, y1, 0)], (.9, 1, .4, 1), [(0, -.4), (d, -.4), (d, h), (0, h)])
        e = [pa * v(1, 0, 1) + q, pb * v(1, 0, 1) + q, pb * v(1, 0, 1) - q, pa * v(1, 0, 1) - q]
        self.vieleck(mat, [x + v(0, y1, 0) for x in e], (1, 1, .6, 1), [(0, 0), (L, 0), (L, d), (0, d)])
        if sperre:
            self.sperre(a, b, h, d, g)

    def haus(self, ecken, h, mat="Blechweiss", dach=(.33, .33, .31), rand=.18, oeffnung=(), blende=.30, blendfarbe=(.30, .31, .32), pult=0.0):
        """Flachbau über einem Viereck. Ecken im Uhrzeigersinn von oben. oeffnung: (Seite, von, bis, unten, oben, Art), Art "f", "t" oder "tor" """
        g = max(self.grund(ecken))
        u = min(self.grund(ecken)) - .3 - self.y0
        n = len(ecken)
        self.umriss.append([round(float(q), 2) for e in ecken for q in e])
        P = [self.p(x, z, grund=0) * v(1, 0, 1) for x, z in ecken]
        m = sum(P) / n
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            L = float(np.linalg.norm(b - a))
            r = eins(b - a)
            au = v(-r[2], 0, r[0])
            if au @ (m - a) > 0:
                au = -au
            links, rechts = (a, b) if np.cross(r, (0, 1, 0)) @ au > 0 else (b, a)
            d = eins(rechts - links)
            o = g - self.y0
            self.vieleck(mat, [links + v(0, u, 0), rechts + v(0, u, 0), rechts + v(0, o + h, 0), links + v(0, o + h, 0)], [(.65, 0, .6, 1), (.65, 0, .6, 1), (.95, 0, .3, 1), (.95, 0, .3, 1)], [(0, u - o), (L, u - o), (L, h), (0, h)])
            if blende:
                self.kiste((a + b) / 2 + au * .03 + v(0, o + h - blende / 2 + .06, 0), (L + .12, blende, .08), farbe(blendfarbe, FEST), d, (0, 1, 0))
            for s, x0, x1, y0, y1, art in oeffnung:
                if s != i:
                    continue
                if art == "f":
                    self.fenster(links + d * (x0 + x1) / 2 + v(0, o + (y0 + y1) / 2, 0), d, x1 - x0, y1 - y0, int(x0 * 7 + i * 3) % 4)
                    continue
                e = links + d * (x0 + x1) / 2 + au * .02 + v(0, o + (y0 + y1) / 2, 0)
                b2, h2 = d * (x1 - x0) / 2, v(0, (y1 - y0) / 2, 0)
                c = {"t": (.34, .35, .35), "tor": (.40, .41, .40)}[art]
                self.eck([e - b2 - h2, e + b2 - h2, e + b2 + h2, e - b2 + h2], farbe(c, FEST))
                rf = farbe((.62, .62, .60) if art != "tor" else (.22, .23, .24), FEST)
                for k in (-1, 1):
                    self.kiste(e + b2 * k, (.07, y1 - y0 + .07, .07), rf, d, (0, 1, 0))
                    self.kiste(e + h2 * k, (x1 - x0, .07, .07), rf, d, (0, 1, 0))
                if art == "tor":
                    for k in range(1, int((y1 - y0) / .5)):
                        self.kiste(e - h2 + v(0, k * .5, 0), (x1 - x0, .025, .03), farbe((.28, .29, .29), FEST), d, (0, 1, 0))
            self.sperre((a[0] + self.o[0], a[2] + self.o[1]), (b[0] + self.o[0], b[2] + self.o[1]), h, .3, g)
        if dach is None:
            return g
        oben = [q + eins(q - m) * rand + v(0, g - self.y0 + h + .05, 0) for q in P]
        if np.cross(oben[1] - oben[0], oben[2] - oben[1])[1] < 0:
            oben = oben[::-1]
        self.eck(oben, farbe(dach, MATT))
        return g

    def satteldach(self, ecken, g, h, first, mat, dach, rand=.22):
        """Blechdach über einem Viereck, First von der Mitte der Seite 1 zur Mitte der Seite 3, dazu die beiden Giebel"""
        o = g - self.y0
        P = [self.p(x, z, grund=0) * v(1, 0, 1) for x, z in ecken]
        F = [(P[1] + P[2]) / 2, (P[3] + P[0]) / 2]
        for (a, b), f in (((P[1], P[2]), F[0]), ((P[3], P[0]), F[1])):
            L = float(np.linalg.norm(b - a))
            p, uv = [a + v(0, o + h, 0), b + v(0, o + h, 0), f + v(0, o + first, 0)], [(0, h), (L, h), (L / 2, first)]
            if np.cross(p[1] - p[0], p[2] - p[0]) @ (f - (F[0] + F[1]) / 2) < 0:
                p, uv = [p[1], p[0], p[2]], [uv[1], uv[0], uv[2]]
            self.vieleck(mat, p, (.95, 0, .3, 1), uv)
        l = eins(F[1] - F[0])
        for a, b in ((P[1], P[0]), (P[2], P[3])):
            q = eins((a - F[0]) - l * ((a - F[0]) @ l))
            n = (first - h) / float((a - F[0]) @ q)
            t = lambda w, s, r=0.0: w + l * s + q * r + v(0, o - r * n, 0)          # noqa: E731
            p = [t(F[0], -rand) + v(0, first + .06, 0), t(F[1], rand) + v(0, first + .06, 0), t(b, rand, rand) + v(0, h + .06, 0), t(a, -rand, rand) + v(0, h + .06, 0)]
            unten = [w - v(0, .09, 0) for w in p]
            if np.cross(p[1] - p[0], p[3] - p[0])[1] < 0:
                p, unten = p[::-1], unten[::-1]
            self.eck(p, farbe(dach, FEST))
            self.eck(unten[::-1], farbe((.30, .31, .31), FEST))
            L = float(np.linalg.norm(F[1] - F[0]))
            for k in range(int(L / .75) + 1):                                     # Stehfalze vom First zur Traufe
                s = min(1.0, k * .75 / L)
                x0, x1 = F[0] + (F[1] - F[0]) * s + v(0, o + first + .08, 0), a + (b - a) * s + q * rand + v(0, o + h - rand * n + .08, 0)
                self.kiste((x0 + x1) / 2, (float(np.linalg.norm(x1 - x0)), .05, .035), farbe(dach, FEST), eins(x1 - x0), np.cross(l, eins(x1 - x0)) * np.sign(np.cross(l, eins(x1 - x0))[1]))
            x0, x1 = a - l * rand + q * (rand + .05) + v(0, o + h - rand * n, 0), b + l * rand + q * (rand + .05) + v(0, o + h - rand * n, 0)
            self.walze(x0, x1, .075, farbe((.34, .35, .36), FEST), 8)            # Rinne
            for w in (a, b):
                self.walze(w + q * .09 + l * (.3 if w is a else -.3) + v(0, o + h - .2, 0), w + q * .09 + l * (.3 if w is a else -.3) + v(0, o - .1, 0), .05, farbe((.34, .35, .36), FEST), 6)
        self.walze(F[0] - l * rand + v(0, o + first + .06, 0), F[1] + l * rand + v(0, o + first + .06, 0), .09, farbe(dach, FEST), 8)

    def solar(self, p0, du, dv, nu, nv, luft=.03):
        """Solarmodule im Raster: p0 Ecke, du und dv die Kanten des ganzen Felds von oben gegen den Uhrzeigersinn"""
        p0, du, dv = (np.asarray(x, float) for x in (p0, du, dv))
        eu, ev = du / np.linalg.norm(du) * luft, dv / np.linalg.norm(dv) * luft
        hoch = np.cross(du, dv)
        hoch = hoch / np.linalg.norm(hoch)
        self.eck([p0, p0 + du, p0 + du + dv, p0 + dv], farbe((.34, .35, .36), FEST))
        for i in range(nu):
            for j in range(nv):
                a = p0 + du * i / nu + dv * j / nv + eu + ev + hoch * .012
                u, w = du / nu - 2 * eu, dv / nv - 2 * ev
                self.eck([a, a + u, a + u + w, a + w], farbe((.012, .016, .028), GLAS))

    def tank(self, a, b, r, y):
        """Liegender Behälter mit gewölbten Böden auf Sätteln"""
        A, B = self.p(*a, y), self.p(*b, y)
        B = v(B[0], A[1], B[2])
        d = eins(B - A)
        f = farbe((.58, .59, .57), FEST)
        self.walze(A, B, r, f, 20)
        for e, s in ((A, -1), (B, 1)):
            self.walze(e, e + d * s * .16, r * .88, f, 20)
            self.walze(e + d * s * .16, e + d * s * .27, r * .60, f, 16)
        L = float(np.linalg.norm(B - A))
        for k in (.15, .5, .85):
            m = A + (B - A) * k
            self.kiste(v(m[0], m[1] - r * .75 - (y - r * .5) / 2 + .1, m[2]), (.28, y - r * .5 + .1, r * 1.5), farbe((.30, .30, .29), MATT), d)
            self.walze(m - d * .03, m + d * .03, r + .015, farbe((.36, .37, .37), FEST), 20)
        self.walze(A + d * L * .5 + v(0, r - .02, 0), A + d * L * .5 + v(0, r + .16, 0), .28, farbe((.40, .41, .41), FEST), 12)          # Mannloch
        self.sperre(a, b, y + r, 2 * r, self.y0 + A[1] - y)

    def schleppdach(self, a, b, tief, vorn, hinten, felder):
        """Offenes Dach auf Stützen: Traufe vorn von a nach b, tief Meter nach links der Laufrichtung, hinten geschlossen"""
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.hypot(*(b - a)))
        d = (b - a) / L
        q = np.array([d[1], -d[0]])
        g = max(self.grund([a, b])) - self.y0
        e = lambda s, t, y: v(*(lambda w: (w[0] - self.o[0], g + y, w[1] - self.o[1]))(a + d * s + q * t))          # noqa: E731
        st = farbe((.34, .35, .36), FEST)
        h = lambda t: vorn + (hinten - vorn) * t / tief          # noqa: E731
        for i in range(felder + 1):
            s = .15 + (L - .3) * i / felder
            for t in (2.65, tief - .15):
                self.kiste((e(s, t, -.3) + e(s, t, h(t) - .2)) / 2, (.14, h(t) + .1, .14), st)
                self.sperre(a + d * (s - .1) + q * t, a + d * (s + .1) + q * t, vorn, .2, g + self.y0)
            self.walze(e(s, .1, h(.1) - .12), e(s, tief, h(tief) - .12), .07, st, 6)
        for t in (.1, tief * .35, tief * .68, tief - .1):
            self.walze(e(-.2, t, h(t) - .03), e(L + .2, t, h(t) - .03), .05, st, 6)
        for y, vz in ((.06, 1), (.02, -1)):                                     # Blech oben und unten
            p = [e(-.3, -.3, h(-.3) + y), e(L + .3, -.3, h(-.3) + y), e(L + .3, tief + .2, h(tief + .2) + y), e(-.3, tief + .2, h(tief + .2) + y)]
            uv = [(0, 0), (L + .6, 0), (L + .6, tief + .5), (0, tief + .5)]
            if (np.cross(p[1] - p[0], p[3] - p[0])[1] > 0) != (vz > 0):
                p, uv = p[::-1], uv[::-1]
            self.vieleck("Blechgrau", p, (1 if vz > 0 else .45, 0, .5, 1), uv)
        for z, vz in ((tief, 1), (tief - .05, -1)):
            p = [e(0, z, -.3), e(L, z, -.3), e(L, z, h(tief)), e(0, z, h(tief))]
            uv = [(0, 0), (L, 0), (L, h(tief)), (0, h(tief))]
            if (np.cross(p[1] - p[0], p[3] - p[0]) @ v(q[0], 0, q[1]) > 0) != (vz > 0):
                p, uv = p[::-1], uv[::-1]
            self.vieleck("Blechgrau", p, (.9 if vz > 0 else .5, 0, .5, 1), uv)
        self.sperre(a + q * tief, b + q * tief, hinten, .15, g + self.y0)

    def lage(self, x, z, y):
        return v(x - self.o[0], y, z - self.o[1])

    def streifen(self, pts, b, c, y=.020, art=MATT, strich=0.0, luecke=0.0):
        """Bodenmarkierung, je Meter ans Gelände gelegt"""
        s = 0.0
        for a, e in zip(pts[:-1], pts[1:]):
            a, e = np.array(a, float), np.array(e, float)
            L = float(np.hypot(*(e - a)))
            d = (e - a) / L
            q = np.array([-d[1], d[0]]) * b / 2
            n = max(1, int(round(L)))
            for k in range(n):
                if strich and (s + k) % (strich + luecke) >= strich:
                    continue
                p0, p1 = a + d * L * k / n, a + d * L * (k + 1) / n
                self.boden.eck([self.lage(*(p0 + q), y), self.lage(*(p1 + q), y), self.lage(*(p1 - q), y), self.lage(*(p0 - q), y)], farbe(c, art), n=v(0, 1, 0))
            s += L

    def platte(self, a, b, breite, c=(.131, .129, .112), y=.03, rahmen=False):
        """Betonplatte von a nach b, liegt knapp über dem Gelände. Zum Rand hin dunkler (Erde und Abrieb), Fugen und Reifenspuren kommen aus dem Shader"""
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.hypot(*(b - a)))
        d = (b - a) / L
        q = np.array([-d[1], d[0]]) * breite / 2
        teile = lambda w: [0.0, .06, w - .06, w] if w < .8 else [0.0, .06, .30, *np.linspace(.30, w - .30, max(2, int(round((w - .6) / .9)) + 1))[1:-1], w - .30, w - .06, w]          # noqa: E731
        S, T = teile(L), teile(breite)
        rand = lambda s, t: min(s, L - s, t, breite - t)          # noqa: E731
        ton = lambda s, t: .45 if rand(s, t) < .01 else .80 if rand(s, t) < .2 else 1.0          # noqa: E731
        for s0, s1 in zip(S[:-1], S[1:]):
            for t0, t1 in zip(T[:-1], T[1:]):
                k = [(s0, t0), (s0, t1), (s1, t1), (s1, t0)]
                e = [self.lage(*(a + d * s + q * (2 * t / breite - 1)), y) for s, t in k]
                if np.cross(e[1] - e[0], e[3] - e[0])[1] < 0:
                    e, k = e[::-1], k[::-1]
                self.boden.eck(e, farbe(c, BETON), [ton(*w) for w in k], [(s, t - breite / 2) for s, t in k], v(0, 1, 0))
        if rahmen:
            for s in (-1, 1):
                self.streifen([a + q * s, b + q * s], .12, (.05, .05, .05), y + .006, FEST)
                self.streifen([a + d * (L / 2 + s * L / 2) - q, a + d * (L / 2 + s * L / 2) + q], .12, (.05, .05, .05), y + .006, FEST)

    def rohr(self, pts, r, y, c=(.40, .41, .42), stuetze=8.0):
        P = [self.p(x, z, y) for x, z in pts]
        for a, b in zip(P[:-1], P[1:]):
            self.walze(a, b, r, farbe(c, FEST), 12, False)
            L = np.linalg.norm(b - a)
            for k in range(int(L / stuetze) + 1):
                m = a + (b - a) * min(k * stuetze / L, 1)
                self.kiste(m - v(0, (y + .3) / 2, 0), (.35, y + .3, .35), farbe((.26, .25, .23), MATT))
            for k in range(int(L / 4)):
                m = a + (b - a) * (k + .5) * 4 / L
                self.walze(m, m + eins(b - a) * .06, r + .012, farbe((.24, .25, .26), FEST), 12, False)

    def haufen(self, x, z, rx, rz, h, toene, art="brett", zahl=120, ri=0.0, saat=1):
        """Schüttgut: Buckel mit losen Teilen. rx, rz halbe Ausdehnung, ri Drehung der Längsachse z"""
        g = np.random.default_rng(saat)
        w = np.radians(ri)
        dr = np.array([[np.cos(w), -np.sin(w)], [np.sin(w), np.cos(w)]])
        k = [(g.uniform(.5, 2.0), g.uniform(.5, 2.0), g.uniform(0, 6.3)) for _ in range(5)]

        def y(a, b):
            r = np.hypot(a / rx, b / rz)
            return h * max(0.0, 1 - r ** 1.7) * (1 + .10 * sum(np.sin(q[0] * a + q[1] * b + q[2]) for q in k) / 2 + .07 * np.sin(9.1 * a + 5.3 * b) * np.cos(7.7 * b - 3.1 * a)) - .05

        def ort(a, b, dy=0.0):
            e = dr @ np.array([a, b])
            return self.p(x + e[0], z + e[1], y(a, b) + dy)
        nx, nz = max(8, int(rx * 4)), max(8, int(rz * 4))
        A, B = np.linspace(-rx, rx, nx + 1), np.linspace(-rz, rz, nz + 1)
        for i in range(nz):
            for j in range(nx):
                e = [ort(A[j], B[i + 1]), ort(A[j + 1], B[i + 1]), ort(A[j + 1], B[i]), ort(A[j], B[i])]
                for q in ((0, 1, 2), (0, 2, 3)):
                    self.eck([e[c] for c in q], farbe(np.array(toene[int(abs(np.sin(i * 7.1 + j * 3.7)) * (len(toene) - .01))]) * .55, MATT))
        for _ in range(int(zahl * 1.5)):
            a, b = g.uniform(-.92, .92), g.uniform(-.92, .92)
            if a * a + b * b > .95:
                continue
            m = ort(a * rx, b * rz, .05)
            c = farbe(np.array(toene[g.integers(len(toene))]) * g.uniform(.75, 1.2), MATT)
            R = drehung(g)
            if art == "brett":
                ux = eins(v(g.normal(), g.normal() * .25, g.normal()))
                self.kiste(m, (g.uniform(.6, 2.4), g.uniform(.02, .05), g.uniform(.1, .5)), c, ux, eins(np.cross(np.cross(ux, (0, 1, 0)), ux) + g.normal(size=3) * .2))
            elif art == "sack":
                self.kiste(m, g.uniform(.25, .75, 3) * v(1, .6, 1), c, R[0], R[1])
            else:
                self.kiste(m, g.uniform(.06, .28, 3), c, R[0], R[1])
        self.fest.append([round(float(q), 3) for q in (x - self.o[0], hoehe(self.name, x, z) - self.y0 + h * .3, z - self.o[1], rx * 1.3, h * .6, rz * 1.3, -ri)])


WEISS, GELB = (.50, .50, .48), (.52, .36, .03)


def lager(b, k):
    """Behälterlager der Stadtreinigung nördlich des Hofs (Luftbild 2025/26): Lage und Farbe aus dem Luftbild, Höhen der Bauten aus dem DOM1"""
    rb, tn = "rollbehaelter", "tonne"
    # Flachbau mit Solarmodulen, heller Anbau, liegender Tank. Wände angenommen, zu sehen sind nur die Dächer
    u, w = np.array((-.36, .933)), np.array((.933, .36))
    n = np.array((825.3, -4474.1))
    ecken = [n, n + w * 7.8, n + w * 7.8 + u * 12.3, n + u * 12.3]
    g = b.haus([tuple(q) for q in ecken], 4.05, "Blechgrau", dach=(.150, .105, .085), rand=.10, blendfarbe=(.33, .34, .33), oeffnung=[(2, 2.0, 5.8, .05, 3.3, "tor")])
    for s, t in ((1.55, .55), (4.0, .45), (6.35, .45), (8.7, .45), (1.0, 4.6), (3.4, 5.2), (5.75, 5.1), (8.1, 5.0), (10.35, .6), (10.3, 4.3)):
        p = n + u * s + w * t
        q = lambda x, y=0.0: v(x[0] - b.o[0], g - b.y0 + 4.16 + y, x[1] - b.o[1])          # noqa: E731
        b.solar(q(p + u * 1.75), q(p + u * 1.75 + w * 2.3) - q(p + u * 1.75), q(p, .30) - q(p + u * 1.75), 2, 1)
    n2 = n + w * 8.5 + u * .9
    b.haus([tuple(q) for q in (n2, n2 + w * 3.2, n2 + w * 3.2 + u * 9.0, n2 + u * 9.0)], 3.30, "Blechgrau", dach=(.30, .32, .34), rand=.12, blende=.16, oeffnung=[(1, 1.0, 3.6, .05, 2.7, "tor"), (1, 5.2, 7.8, .05, 2.7, "tor")])
    b.tank((817.9, -4460.0), (826.7, -4455.9), 1.28, 1.68)
    # Haus an der Zufahrt mit oranger Blende, davor eine Betonplatte
    d, q = np.array((.897, .441)), np.array((-.441, .897))
    m = np.array((831.6, -4447.2))
    b.haus([tuple(x) for x in (m, m + d * 12.4, m + d * 12.4 + q * 2.8, m + q * 2.8)], 2.60, "Blechweiss", dach=(.33, .34, .34), rand=.16, blende=.34, blendfarbe=(.58, .150, .020),
           oeffnung=[(2, 1.0, 2.6, .95, 2.05, "f"), (2, 3.4, 5.0, .95, 2.05, "f"), (2, 5.6, 6.6, .05, 2.1, "t"), (2, 7.4, 9.0, .95, 2.05, "f"), (2, 9.8, 11.4, .95, 2.05, "f")])
    k.platte(tuple(m + q * 5.5 - d * .5), tuple(m + q * 5.5 + d * 15.0), 5.2, y=.045)
    # Die Karte führt am Südrand einen Fahrweg über das Lager. Dort liegt in Wirklichkeit derselbe Beton wie ringsum
    for i, (a, e) in enumerate((((859.0, -4432.2), (865.3, -4434.7)), ((864.7, -4434.55), (897.2, -4441.0)), ((896.4, -4440.85), (906.0, -4441.55)))):
        k.platte(a, e, 4.3, (.112, .111, .093), .028 + .004 * i)
    # Einfassung zwischen Beton und Asphalt
    for zug in ([(814.0, -4451.5), (829.0, -4444.0)], [(844.5, -4437.9), (850.5, -4435.3), (866.0, -4428.8), (872.0, -4431.0), (888.5, -4434.9), (895.0, -4436.5), (905.0, -4439.8), (907.0, -4444.0), (926.0, -4449.0)]):
        for a, e in zip(zug[:-1], zug[1:]):
            k.platte(a, e, .55, (.145, .143, .125), .050)
    k.platte((872.5, -4431.0), (877.2, -4420.8), 1.1)                          # Gehweg vom Lager zum Eingang der Verwaltung
    for zug in ([(850.5, -4435.6), (861.2, -4457.4), (871.8, -4465.1), (885.8, -4464.6), (895.8, -4444.4), (896.5, -4440.2)], [(843.1, -4454.8), (840.8, -4449.0)], [(829.0, -4453.0), (852.8, -4444.4)], [(858.6, -4434.2), (868.6, -4441.4)]):
        k.streifen(zug, .16, (.030, .030, .029), .056)                                # Entwässerungsrinnen
    # Solarmodule auf dem Anbau der Verwaltung: First und Traufe aus LoD2 (Bezug 31,37 m)
    f0, f1 = np.array((895.9, 4.14, -4424.1)), np.array((900.6, 4.15, -4414.7))
    for t0, t1 in ((np.array((894.15, 3.16, -4419.4)), np.array((897.35, 3.16, -4413.0))), (np.array((901.0, 3.16, -4422.7)), np.array((904.0, 3.16, -4416.6)))):
        o = v(-b.o[0], 31.37 - b.y0 + .07, -b.o[1])
        l = eins((f1 - f0) * v(1, 0, 1))
        h = f0 + l * float((t0 - f0) @ l)
        tief = (t0 - h) * .86
        p0, laenge = h + (t0 - h) * .06 + o, l * 6.3
        if np.cross(laenge, tief)[1] > 0:
            b.solar(p0, laenge, tief, 6, 2)
        else:
            b.solar(p0 + tief, laenge, -tief, 6, 2)
    st = feld(rb, [(845.6, -4461.3), (848.0, -4465.8), (852.0, -4469.0), (855.6, -4470.6), (857.0, -4469.4), (860.5, -4467.7), (862.3, -4466.9), (860.2, -4462.5), (858.8, -4460.7), (856.3, -4460.5), (850.2, -4461.4)], 23, "anthrazit", saat=1)
    st += feld(rb, [(856.3, -4470.7), (857.6, -4472.5), (860.8, -4474.3), (862.8, -4475.1), (866.3, -4475.1), (868.7, -4474.0), (869.6, -4472.6), (868.2, -4469.8), (866.3, -4467.5), (862.6, -4467.3), (859.6, -4468.5), (857.3, -4469.8)], 23, "blau", saat=2)
    st += reihe("rollbehaelter_gelb", (846.2, -4460.5), (849.5, -4459.2), 4, 113, "schwarz") + reihe(rb, (850.8, -4459.5), (858.9, -4456.5), 8, 113, "anthrazit") + reihe(rb, (845.5, -4459.0), (855.2, -4455.2), 10, 113, "blau")
    st += reihe(tn, (844.2, -4457.3), (846.2, -4456.6), 4, 20, "blau") + reihe(tn, (843.9, -4456.2), (846.0, -4455.4), 4, 20, "braun") + [(rb, 861.3, -4461.7, 95, "anthrazit", "")]
    for i, (x0, x1) in enumerate(((871.9, 873.3), (872.0, 876.1), (872.4, 880.9), (873.6, 882.1), (873.8, 882.2), (875.0, 882.1), (875.4, 882.2), (879.3, 882.0))):
        z0 = -4474.3 + i * 1.23
        st += reihe("rollbehaelter_gelb", (x0, z0), (x1, z0 + .05 * (x1 - x0)), int(round((x1 - x0) / 1.42)) + 1, 3, "schwarz")
    st += reihe(rb, (847.4, -4477.9), (851.9, -4479.5), 4, 340, "blau") + reihe(rb, (847.9, -4476.7), (852.3, -4478.3), 4, 340, "blau") + reihe(rb, (848.6, -4475.5), (851.2, -4476.4), 3, 340, "blau")
    st += feld(tn, [(841.6, -4476.6), (846.6, -4478.0), (847.0, -4474.6), (842.2, -4473.9)], 70, "grau", .66, .92, 5)
    st += feld(rb, [(872.2, -4488.0), (877.0, -4487.0), (877.2, -4484.2), (875.8, -4482.4), (872.2, -4484.2)], 98, "gelb", saat=6)
    st += feld(rb, [(878.0, -4487.0), (886.2, -4485.6), (886.2, -4484.7), (880.6, -4484.7), (880.3, -4482.2), (878.2, -4483.0)], 98, "blau", saat=7)
    st += feld(rb, [(880.7, -4484.5), (886.2, -4484.1), (885.6, -4480.6), (882.5, -4480.6), (880.7, -4482.0)], 98, "dunkelgruen", saat=8)
    st += reihe(rb, (848.2, -4446.1), (851.9, -4444.5), 4, 22, ["blau", "anthrazit", "anthrazit", "anthrazit"]) + [(rb, 852.9, -4445.7, 110, "gelb", ""), (rb, 852.5, -4444.1, 110, "gelb", ""), (rb, 853.3, -4442.6, 22, "blau", "")]
    # Tonnen in der Mitte des Platzes
    for ecken, c in (([(865.9, -4445.6), (867.2, -4446.9), (870.3, -4443.6), (868.9, -4441.9)], "braun"), ([(868.9, -4441.8), (870.3, -4443.4), (871.0, -4442.2), (869.7, -4440.6)], "anthrazit"), ([(869.7, -4444.5), (871.3, -4446.2), (872.5, -4444.9), (870.9, -4443.2)], "anthrazit"),
                     ([(871.4, -4446.7), (873.0, -4448.4), (874.6, -4447.1), (873.0, -4445.4)], "braun"), ([(871.2, -4442.9), (872.6, -4444.3), (874.4, -4441.9), (872.9, -4440.5)], "braun"), ([(872.8, -4444.9), (874.6, -4446.5), (876.7, -4443.9), (874.5, -4442.2)], "gelb"),
                     ([(875.1, -4446.7), (877.2, -4448.2), (879.4, -4443.2), (877.2, -4441.6)], "blau"), ([(872.9, -4448.8), (875.0, -4451.1), (877.2, -4448.9), (874.9, -4447.3)], "anthrazit"), ([(877.6, -4449.0), (880.0, -4451.5), (882.0, -4449.6), (880.2, -4446.5)], "anthrazit")):
        st += feld(tn, ecken, 60, c, .62, .80, len(st))
    # Ostrand: schwarze Rollbehälter, davor Reihen in Blau, Gelb und Braun
    st += feld(rb, [(910.4, -4467.6), (914.7, -4471.1), (916.2, -4469.4), (919.4, -4463.2), (912.3, -4460.7)], 340, "anthrazit", saat=9)
    st += reihe(rb, (912.5, -4459.4), (917.9, -4461.6), 4, 340, "blau") + reihe(rb, (913.2, -4458.2), (918.6, -4460.3), 4, 340, ["grau", "blau", "blau", "gelb"]) + reihe(tn, (915.8, -4458.1), (918.8, -4459.2), 5, 340, "dunkelgruen")
    st += reihe(rb, (912.7, -4456.6), (919.5, -4459.0), 1, 340, "anthrazit") + reihe(rb, (915.9, -4456.8), (920.0, -4458.3), 4, 340, "anthrazit") + reihe(tn, (913.3, -4453.7), (920.0, -4456.4), 11, 340, "braun") + reihe(tn, (916.7, -4453.6), (919.5, -4454.7), 5, 340, "weiss")
    st += feld(tn, [(906.6, -4463.9), (908.3, -4465.1), (910.2, -4461.8), (908.6, -4460.9)], 60, "anthrazit", .66, .90, 11)
    # Mulden in Reihen, die meisten mit Deckel
    st += [("mulde_deckel", x, z, 42, c, "") for x, z, c in ((901.9, -4477.3, "orange"), (898.3, -4473.5, "orange"), (894.9, -4469.9, "orange"), (903.5, -4474.4, "orange"), (900.0, -4471.0, "orange"), (896.6, -4467.6, "orange"), (906.2, -4472.6, "orange"), (903.0, -4469.4, "orange"),
                                                             (899.9, -4466.4, "orange"), (896.9, -4464.3, "hellgelb"), (906.0, -4465.5, "hellgelb"), (902.5, -4462.6, "orange"), (903.9, -4459.9, "hellgelb"))]
    st += [("mulde", x, z, r, c, f) for x, z, r, c, f in ((908.0, -4470.2, 42, "orange_alt", ""), (904.7, -4467.3, 42, "orange_alt", ""), (901.4, -4464.5, 42, "orange_alt", ""), (898.5, -4462.0, 42, "orange_alt", ""), (906.9, -4458.4, 65, "orange", ""), (906.2, -4451.9, 60, "orange", ""),
                                                          (908.9, -4446.4, 340, "orange_alt", "holz"), (911.4, -4446.7, 340, "grau", "sperr"), (913.9, -4447.3, 340, "orange_alt", "holz"), (916.7, -4447.6, 340, "grau", "schrott"), (919.2, -4448.3, 340, "orange_alt", "schrott"),
                                                          (887.5, -4481.9, 4, "orange_alt", ""), (890.3, -4481.8, 4, "orange_alt", ""))]
    st += [("mulde_deckel", 908.4, -4449.5, 62, "orange", ""), ("mulde_deckel", 893.5, -4481.7, 6, "orange", ""), ("abroll", 921.9, -4450.4, 340, "rostrot", "schutt"), ("abroll", 924.9, -4451.6, 336, "grau", ""), ("sammelwagen", 895.7, -4475.9, 227, "orange", "")]
    return st


def hammerweg():
    b, k = Bau("hammerweg"), Bau("hammerweg")
    # Anmeldung mit Waage: Flachbau mit Vordach, davor die Brücke
    b.haus([(867.4, -4413.6), (869.7, -4416.7), (876.8, -4411.5), (874.4, -4408.4)], 2.75, dach=(.38, .38, .36), rand=.35, blendfarbe=(.56, .56, .54),
           oeffnung=[(3, .7, 2.3, 1.0, 2.1, "f"), (3, 2.9, 3.8, .05, 2.1, "t"), (3, 4.5, 6.1, 1.0, 2.1, "f"), (3, 6.6, 8.1, 1.0, 2.1, "f"), (0, 1.0, 2.6, 1.0, 2.1, "f"), (2, 1.2, 2.7, 1.0, 2.1, "f")])
    k.platte((864.2, -4411.6), (874.6, -4405.0), 3.1, rahmen=True, y=.035)
    for a, e in (((862.6, -4410.6), (866.4, -4415.3)), ((873.2, -4403.0), (876.2, -4407.4))):
        k.platte(a, e, 1.3)
    # Annahme für Schadstoffe am Ostrand
    b.haus([(916.4, -4401.8), (922.5, -4400.1), (921.7, -4397.4), (915.6, -4399.2)], 2.70, dach=(.25, .26, .27), rand=.25, blendfarbe=(.52, .38, .04), oeffnung=[(2, .7, 1.7, .05, 2.1, "t"), (2, 2.3, 4.0, .9, 2.1, "f"), (2, 4.5, 5.8, .9, 2.1, "f")])
    k.platte((871.5, -4421.0), (884.0, -4409.3), 3.0)                       # Plattenweg vor dem Verwaltungsbau
    k.platte((917.6, -4386.6), (922.0, -4379.6), 3.2)                       # Betonfläche neben dem Büro
    k.platte((887.0, -4405.5), (890.2, -4402.6), 3.2)
    k.streifen([(911.7, -4395.1), (918.6, -4392.8)], .14, WEISS)
    k.streifen([(912.0, -4397.0), (911.7, -4395.1)], .14, WEISS)
    st = mulden([(811.3, -4441.5), (817.0, -4436.0), (822.8, -4431.8), (827.2, -4428.8), (831.0, -4425.0), (834.5, -4422.5), (837.6, -4419.8), (840.4, -4417.5), (842.9, -4415.7), (845.4, -4413.6), (847.7, -4411.5),
                 (850.2, -4409.6), (852.8, -4407.8)], [-28, -25, -25, -22, -18, -16, -6, -3, -4, -3, -2, -4, -8], ["gruen"] * 12 + ["holz"], ["orange_alt", "orange", "orange_alt", "orange"])
    st += [("mulde", 860.1, -4400.8, 92, "orange", ""), ("mulde", 862.6, -4397.8, 76, "orange", "pappe"), ("mulde", 866.0, -4395.5, 68, "orange", "sperr"), ("mulde", 869.1, -4393.7, 34, "orange", "sperr"),
           ("mulde", 871.0, -4391.9, 34, "orange", "holz"), ("mulde", 873.0, -4389.8, 34, "orange", "pappe")]
    for d in (-1.25, 0, 1.25):
        st += [("kleider", 856.0 + d * .57, -4403.4 - d * .82, 125, "rot", ""), ("kleider", 857.3 + d * .57, -4402.5 - d * .82, 125, "rot", "")]
    st += reihe("rollbehaelter_gelb", (873.9, -4387.1), (877.3, -4383.9), 3, 50, "schwarz") + reihe("rollbehaelter_gelb", (875.9, -4387.9), (878.6, -4385.2), 2, 50, "schwarz")
    st += [("mulde_deckel", 883.1, -4380.8, -38, "orange", ""), ("presse", 886.0, -4382.1, -42, "rostrot", ""), ("abroll", 888.6, -4384.7, -42, "blau", "schrott")]
    st += reihe("rollbehaelter_gelb", (886.2, -4377.0), (888.6, -4374.7), 3, 50, "schwarz") + reihe("rollbehaelter_gelb", (887.0, -4378.0), (888.2, -4376.9), 2, 50, "schwarz")
    st += [("mulde_deckel", 891.1, -4375.5, 54, "orange", ""), ("mulde_kunst", 893.0, -4373.1, 47, "orange", ""), ("mulde", 895.2, -4371.1, 40, "orange_alt", "gruen")]
    st += mulden([(896.4, -4396.2), (895.1, -4393.8), (893.7, -4391.5), (892.2, -4389.3), (890.5, -4387.0)], [-64, -62, -62, -60, -60], ["holz", "pappe", "sperr", "sperr", "schrott"])
    st += reihe("rollbehaelter_gelb", (900.9, -4394.4), (903.3, -4392.9), 3, 30, "schwarz") + reihe("rollbehaelter_gelb", (900.2, -4392.5), (902.7, -4390.8), 3, 210, "schwarz")
    st += [("mulde_deckel", 906.1, -4373.6, 4, "orange", ""), ("mulde", 869.8, -4402.8, 125, "gruen", "gruen"), ("absetzkipper", 899.1, -4380.2, 216, "orange", ""), ("anhaenger", 888.4, -4392.6, 30, "grau", "gruen")]
    u, w = np.array((.864, -.503)), np.array((-.503, -.864))
    for i in range(4):
        m = np.array((913.1, -4371.4)) + u * (1.22 + 2.44 * i) + w * 3.05
        st.append(("buero", m[0], m[1], -30.2 if i else 149.8, "weiss", ""))
    st += reihe("rollbehaelter", (904.3, -4367.6), (910.6, -4371.4), 6, 212, ["schwarz", "schwarz", "schwarz", "blau"])
    st += lager(b, k)
    return {"bau": b, "klein": k, "stuecke": st,
            "zaun": [[2.4, [(797, -4449), (812, -4438.6), (836, -4416.2), (846, -4409.0), (853.4, -4403.7), (862, -4396.6), (872.3, -4386.3), (881, -4378.7), (890, -4371.4), (900.6, -4362.9), (912, -4369.8), (926.4, -4378.2)]],
                     [2.4, [(926.4, -4378.2), (924.0, -4382.4)]], [2.4, [(935.8, -4383.7), (938.1, -4379.6)]]],
            "boden": [[7, [(797, -4449), (836, -4416), (853.5, -4403.5), (872.5, -4386), (900.6, -4363), (937, -4384.6), (930.7, -4390), (922.8, -4395.5), (914, -4397.5), (909, -4403), (903, -4411), (880, -4414), (876, -4424), (868, -4437), (845, -4440), (815, -4452)]],
                      [3, [(814.0, -4451.5), (817.0, -4457.5), (821.0, -4463.0), (832.5, -4472.5), (840.0, -4474.5), (853.0, -4480.5), (870.0, -4487.5), (886.0, -4487.5), (897.0, -4484.0), (911.0, -4472.0), (921.0, -4461.0), (926.0, -4449.0), (907.0, -4444.0), (905.0, -4439.8), (895.0, -4436.5), (888.5, -4434.9), (872.0, -4431.0), (866.0, -4428.8), (850.5, -4435.3), (829.0, -4444.0)]],
                      # um die Verwaltung: Stellplätze, Umfahrung im Norden und Osten, Besucherparkplatz aus Pflaster, Rasenstücke
                      [7, [(872.0, -4431.0), (888.5, -4434.9), (895.0, -4436.5), (905.0, -4440.0), (907.0, -4444.0), (926.0, -4449.0), (936.0, -4440.0), (930.0, -4439.0), (915.5, -4440.0), (908.0, -4438.0), (877.0, -4421.5)]],
                      [2, [(891.0, -4407.6), (902.5, -4412.5), (905.6, -4411.4), (909.6, -4399.8), (905.0, -4399.0), (893.5, -4404.0)]],
                      [2, [(882.6, -4415.6), (890.6, -4412.6), (895.6, -4415.2), (891.0, -4419.6)]],
                      [1, [(864.6, -4428.8), (871.9, -4430.7), (876.4, -4421.2), (873.6, -4420.2), (869.6, -4422.6)]],
                      [1, [(881.6, -4433.6), (885.8, -4434.6), (886.8, -4431.6), (882.5, -4430.6)]],
                      [1, [(888.0, -4434.9), (894.8, -4436.2), (893.3, -4432.0), (889.0, -4431.6)]],
                      [1, [(907.6, -4438.0), (915.5, -4438.4), (916.5, -4433.5), (914.5, -4431.0), (910.5, -4429.4)]],
                      [1, [(891.2, -4412.6), (894.6, -4414.6), (897.0, -4411.0), (891.6, -4408.2)]]],
            "dach": {"DESNATPU1000H2Da": "#783d2e"},                            # rotes Ziegeldach der Verwaltung, in der Karte grau
            "tafeln": [(842.0, -4420.4, 340, 0), (854.9, -4409.6, 330, 1), (864.6, -4395.2, 40, 2), (875.2, -4391.2, 50, 4), (893.6, -4396.6, 300, 1), (889.7, -4388.6, 300, 3), (866.6, -4399.2, 60, 8), (884.6, -4385.8, 320, 3), (904.6, -4395.4, 30, 13)],
            "hoftafel": [(938.9, -4386.9, 90, 0)], "autos": [(823.1, -4452.9, 205, 17), (896.1, -4408.6, 326, 33), (905.2, -4409.2, 350, 11), (907.4, -4403.0, 337, 28), (878.7, -4427.6, 332, 5), (881.8, -4429.0, 332, 46), (890.9, -4396.0, 30, 3), (881.0, -4389.5, 124, 9), (886.5, -4395.7, 30, 65), (875.3, -4394.6, 358, 24), (869.4, -4398.6, 132, 41), (913.6, -4383.9, 82, 12), (898.2, -4385.3, 74, 57)],
            "leute": [(884.9, -4393.8, 320, 0), (889.9, -4391.6, 60, 0), (876.6, -4396.2, 200, 1), (872.4, -4393.9, 225, 0), (864.9, -4404.2, 60, 1), (900.6, -4388.6, 250, 1), (879.9, -4392.2, 320, 0)],
            "leuchten": [(905.6, -4384.4), (876.4, -4390.2), (864.8, -4401.0), (829.7, -4446.3), (846.6, -4438.4), (862.6, -4434.0), (879.3, -4452.3)]}


def friedrichstadt():
    b, k = Bau("friedrichstadt"), Bau("friedrichstadt")
    b.haus([(-1573.4, 98.5), (-1573.0, 91.1), (-1566.8, 91.4), (-1567.1, 98.8)], 2.75, "Blechgrau", dach=(.34, .33, .30), oeffnung=[(3, .8, 5.4, .05, 2.5, "tor")])
    b.haus([(-1556.0, 88.1), (-1556.0, 83.3), (-1550.2, 83.3), (-1550.2, 88.0)], 2.75, "Blechgrau", dach=(.34, .33, .30), oeffnung=[(3, .8, 4.8, .05, 2.5, "tor")])
    for s in (-.42, .42):                                                     # Fernwärmeleitung am Westrand, aufgeständert
        b.rohr([(-1583.6 + s, 86), (-1579.4 + s, 110), (-1575.4 + s, 138), (-1573.0 + s, 155), (-1568.4 + s, 176)], .33, 1.05)
    b.wand((-1585.2, 80.5), (-1549.6, 81.6), 1.9, .30, "Mauer")
    b.wand((-1539.6, 81.9), (-1502.2, 83.1), 1.9, .30, "Mauer")
    k.streifen([(-1548.3, 92), (-1548.3, 126)], .12, WEISS, strich=3, luecke=3)
    st = [("mulde_deckel", -1573.6, 104.4, 90, "orange", ""), ("mulde_deckel", -1573.6, 107.3, 90, "orange", "")] + reihe("rollbehaelter", (-1574.6, 110.8), (-1574.6, 112.5), 2, 90, "blau") + reihe("rollbehaelter", (-1573.1, 110.8), (-1573.1, 112.5), 2, 90, "blau")
    st += mulden([(-1573.3, 115.2), (-1572.9, 117.6), (-1572.5, 119.8), (-1571.8, 121.9)], [84, 78, 76, 76], ["sperr", "schrott", "schrott", ""])
    st += reihe("kleider", (-1572.7, 129.4), (-1572.7, 134.2), 5, 90, "weiss") + [("kleider", -1572.6, 136.7, 90, "weiss", ""), ("kleider", -1572.3, 139.2, 90, "weiss", ""), ("kleider", -1571.9, 141.6, 88, "weiss", ""), ("kleider", -1571.5, 144.2, 86, "weiss", "")]
    st += [("mulde_kunst", x, 100.9, 0, "grau", "") for x in (-1560.4, -1557.8, -1555.2)] + [("mulde_deckel", -1564.3, 100.9, 0, "grau", "")]
    st += [("buero", -1550.9, 94.0, 0, "weiss", "")] + reihe("rollbehaelter_gelb", (-1551.9, 99.6), (-1551.9, 102.3), 3, 90, "dunkelgruen") + reihe("rollbehaelter", (-1548.6, 99.4), (-1548.6, 102.6), 3, 90, ["orange", "schwarz"])
    st += [("presse", -1560.3, 123.0, 0, "weiss", ""), ("abroll", -1557.3, 123.1, 0, "grau", "schrott"), ("mulde_deckel", -1554.1, 121.5, 0, "orange_alt", ""), ("mulde_deckel", -1551.5, 121.7, 0, "orange", ""), ("mulde", -1548.9, 121.6, 0, "orange_alt", "holz")]
    st += [("mulde_deckel", -1552.9, 129.6, 90, "orange", ""), ("mulde_deckel", -1552.9, 132.1, 90, "orange", "")]
    st += mulden([(-1551.5, 138.7), (-1551.2, 142.1), (-1551.3, 144.6), (-1551.6, 150.7), (-1551.5, 153.1)], [90, 90, 90, 92, 90], ["sperr", "holz", "schrott", "", "schrott"])
    st += mulden([(-1558.6, 138.3), (-1559.3, 142.7), (-1559.3, 147.0), (-1559.2, 150.8), (-1559.7, 154.2), (-1559.0, 159.0)], [-46, -46, -46, -46, -42, -48], ["", "gruen", "gruen", "", "schutt", ""], ["orange_alt", "orange_alt", "orange"])
    st += mulden([(-1570.3, 151.4), (-1568.7, 161.5), (-1566.2, 176.8), (-1563.3, 176.8), (-1559.7, 176.6)], [22, 12, 0, 0, -12], ["holz", "", "", "", "gruen"], ["orange_alt", "orange"])
    st += reihe("rollbehaelter_gelb", (-1540.7, 108.6), (-1540.7, 118.8), 7, 270, "dunkelgruen") + reihe("rollbehaelter_gelb", (-1539.2, 108.6), (-1539.2, 118.8), 7, 90, "dunkelgruen")
    st += mulden([(-1531.6, 106.0), (-1532.1, 108.6), (-1532.3, 111.2), (-1532.3, 113.8), (-1532.5, 116.4), (-1532.7, 118.9), (-1532.7, 121.3)], [93, 93, 92, 94, 93, 93, 94], ["", "", "gruen", "", "", "schutt", ""], OR)
    st += [("mulde_deckel", -1535.0, 124.0, 90, "orange", ""), ("mulde_deckel", -1535.0, 126.5, 90, "orange", ""), ("abroll", -1538.2, 129.3, 90, "blau", "schrott"), ("abroll", -1538.3, 132.1, 90, "rostrot", "")]
    st += mulden([(-1510.5, 94.5), (-1510.4, 97.0), (-1510.4, 99.3), (-1510.4, 104.2), (-1510.4, 107.0), (-1510.5, 109.8), (-1510.7, 112.5), (-1511.0, 115.4), (-1511.0, 118.0), (-1511.0, 120.7), (-1511.0, 123.3), (-1511.5, 136.6), (-1511.3, 139.6)],
                 90, ["", "", "schutt", "", "", "", "sperr", "", "", "", "", "sperr", "schrott"], ["orange_alt", "orange_alt", "orange"])
    st += mulden([(-1538.6, 159.4), (-1533.9, 160.4)], [3, 2], [""])
    st += [("absetzkipper", -1543.2, 148.4, 90, "orange", ""), ("absetzkipper", -1517.2, 146.7, 268, "orange", ""), ("mulde", -1516.3, 146.7, 268, "orange", "", 1.12)]
    k.haufen(-1508.8, 90.6, 1.7, 1.3, .9, [(.42, .30, .15), (.36, .24, .11), (.46, .36, .22)], zahl=40, saat=4)
    return {"bau": b, "klein": k, "stuecke": st, "weg": ["DESNATPU1000JenH", "DESNATPU1000DCj8"], "zaun": [[2.0, [(-1502.0, 83.2), (-1493.6, 89.2), (-1493.9, 131.4), (-1510.5, 167.0), (-1542.2, 166.3)]], [2.0, [(-1549.9, 166.1), (-1556.0, 166.1), (-1556.0, 180.0), (-1572.4, 179.0), (-1577.4, 151.0), (-1585.2, 82.0)]],
                                                     [1.8, [(-1549.9, 166.1), (-1549.4, 162.4)]], [1.8, [(-1542.2, 166.3), (-1542.5, 162.6)]]],
            "boden": [[2, [(-1576.5, 100.5), (-1548.8, 100.5), (-1548.8, 158), (-1557, 162), (-1556.5, 178.5), (-1568, 178), (-1574, 150)]], [3, [(-1548.8, 80.5), (-1541.3, 80.8), (-1541.3, 166.5), (-1549.5, 166.5), (-1557, 162), (-1548.8, 157)]],
                      [4, [(-1541.3, 99), (-1530, 97), (-1517, 92), (-1512, 96), (-1512, 128), (-1514, 150), (-1517, 155), (-1541.3, 155)]], [1, [(-1583, 83), (-1549.5, 83.5), (-1549.5, 90), (-1554, 100), (-1576, 100)]], [1, [(-1541, 84), (-1504, 85), (-1513, 95), (-1530, 96.5), (-1541, 98.5)]],
                      [1, [(-1541, 155.5), (-1512, 155.5), (-1512, 165), (-1541, 165)]]],
            "tafeln": [(-1570.8, 106.0, 90, 14), (-1569.9, 115.4, 90, 2), (-1569.4, 119.4, 90, 3), (-1555.7, 138.4, 45, 0), (-1556.4, 143.6, 45, 0), (-1557.0, 156.9, 45, 6), (-1549.0, 139.6, 90, 1), (-1542.4, 113.4, 270, 13), (-1559.0, 103.4, 180, 12), (-1552.0, 125.0, 180, 1)],
            "hoftafel": [(-1551.9, 79.2, 0, 0)], "autos": [(-1546.1, 82.9, 184, 24), (-1546.0, 93.8, 180, 12), (-1554.9, 105.1, 96, 20), (-1550.2, 109.4, 238, 30), (-1568.1, 138.9, 182, 42), (-1561.1, 137.5, 168, 14), (-1532.1, 92.1, 180, 31), (-1526.6, 93.0, 176, 9), (-1525.8, 114.6, 160, 67),
                                                            (-1543.7, 170.5, 184, 14), (-1541.1, 170.4, 184, 5), (-1538.0, 170.4, 188, 33), (-1534.9, 170.4, 189, 7), (-1531.9, 170.6, 189, 48), (-1527.7, 170.7, 198, 17)],
            "leute": [(-1569.2, 117.9, 270, 0), (-1566.4, 137.9, 300, 0), (-1562.9, 139.6, 90, 0), (-1552.4, 104.5, 180, 1), (-1547.2, 141.0, 200, 1), (-1550.4, 112.6, 220, 0), (-1556.6, 145.4, 270, 0), (-1528.4, 113.6, 90, 1)],
            "leuchten": [(-1554.0, 112.0), (-1566.0, 140.2), (-1550.0, 127.2), (-1527.0, 125.5)]}


def johannstadt():
    b, k = Bau("johannstadt"), Bau("johannstadt")
    b.haus([(2960.1, -622.9), (2960.1, -626.7), (2969.2, -626.8), (2969.2, -622.9)], 2.70, "Blechgrau", dach=(.085, .115, .050), oeffnung=[(3, .8, 1.7, .05, 2.1, "t"), (3, 2.4, 4.2, .95, 2.1, "f"), (3, 5.2, 7.0, .95, 2.1, "f"), (3, 7.6, 8.5, .05, 2.1, "t")])
    b.haus([(2969.3, -624.3), (2969.3, -626.8), (2975.3, -626.8), (2975.3, -624.3)], 2.70, "Blechweiss", dach=(.22, .24, .26), oeffnung=[(3, .5, 2.0, .95, 2.1, "f")])
    b.haus([(2971.9, -622.2), (2971.9, -624.3), (2975.0, -624.3), (2975.0, -622.2)], 2.55, "Blechweiss", dach=(.38, .38, .36), oeffnung=[(3, .4, 1.3, .05, 2.1, "t"), (3, 1.6, 2.7, .95, 2.0, "f"), (2, .5, 1.6, .95, 2.0, "f")])
    b.haus([(2970.0, -628.8), (2969.9, -634.8), (2975.0, -635.0), (2975.2, -628.8)], 2.45, "Blechgrau", dach=(.32, .33, .33), oeffnung=[(3, .8, 4.4, .05, 2.3, "tor")])
    for x, z in ((2952.3, -577.4), (2964.5, -577.8)):                          # Soletanks des Winterdienstes
        o = b.p(x, z)
        b.walze(o - v(0, .2, 0), o + v(0, 4.1, 0), 1.58, farbe((.36, .060, .030), FEST), 24, False)
        b.walze(o + v(0, 4.1, 0), o + v(0, 4.7, 0), 1.58, farbe((.36, .060, .030), FEST), 24, True, .45)
        b.fest.append([round(float(q), 3) for q in (o[0], o[1] + 2.3, o[2], 2.7, 4.8, 2.7, 0)])
    b.schleppdach((2938.4, -596.5), (2937.9, -614.6), 5.6, 3.9, 4.6, 5)            # offenes Blechdach am Westrand, ersetzt den Block der Karte
    k.streifen([(2970.9, -621.9), (2970.9, -617.3)], .12, GELB)
    for i in range(5):                                                         # Sperrfläche am Betriebshof
        k.streifen([(2911.6 + i * .1, -613.4 + i * 1.9), (2915.6, -617.6 + i * 1.9)], .30, WEISS)
    k.streifen([(2914.3, -611.5), (2916.6, -611.5), (2916.6, -600.7), (2914.3, -600.7), (2914.3, -611.5)], .12, WEISS)
    k.platte((2958.2, -593.0), (2972.0, -593.0), 4.6)
    st = mulden([(2940.3, -600.4), (2943.8, -600.6), (2947.1, -600.4), (2950.1, -600.6), (2952.7, -600.6), (2955.2, -600.6), (2957.6, -600.7), (2960.1, -600.7)], [27, 13, 3, 0, 0, 0, 0, 0], ["", "gruen", "holz", "sperr", "sperr", "pappe", "holz", "holz"], OR)
    st += [("mulde_deckel", 2962.8, -600.5, 0, "orange", "")] + mulden([(2937.6, -610.0), (2937.9, -607.4), (2938.1, -604.9), (2938.3, -602.6)], 90, ["pappe", "", "schrott", ""])
    st += mulden([(2973.1, -613.8), (2973.3, -611.1), (2973.6, -608.4), (2973.8, -605.7)], [90, 90, 91, 99], ["", "schutt", "holz", "gruen"], OR) + [("mulde", 2968.3, -601.9, 0, "orange", "sperr"), ("mulde", 2971.0, -602.2, 4, "dunkel", "")]
    st += reihe("rollbehaelter_gelb", (2975.2, -602.7), (2975.2, -601.1), 2, 270, "dunkelgruen") + reihe("rollbehaelter", (2976.8, -612.0), (2977.0, -603.0), 6, 270, "schwarz")
    st += [("mulde_deckel", 2940.6, -624.6, -60, "orange", "")] + reihe("rollbehaelter_gelb", (2944.7, -626.0), (2944.7, -624.9), 1, 180, "dunkelgruen") + reihe("rollbehaelter_gelb", (2946.2, -626.0), (2946.2, -624.9), 1, 180, "dunkelgruen")
    st += [("mulde_deckel", x, -625.3, 0, "orange", "") for x in (2948.5, 2950.9, 2953.3)] + [("mulde_kunst", 2956.8, -625.9, 90, "grau", "")]
    st += reihe("kleider", (2937.1, -623.0), (2937.1, -617.2), 5, 90, "weiss") + [("presse", 2942.9, -614.9, 90, "grau", ""), ("abroll", 2943.0, -612.1, 90, "dunkel", "schrott")]
    # Betriebshof der Stadtreinigung ringsum
    st += mulden([(2931.6, -645.9), (2952.4, -645.9), (2954.7, -646.5)], [-6, 0, 0], [""], OR) + [("mulde_deckel", 2937.3, -645.5, 0, "orange", ""), ("mulde_deckel", 2957.4, -646.1, 0, "gelb", ""), ("mulde_deckel", 2960.5, -646.8, -3, "orange", "")]
    st += [("mulde_deckel", 2974.6, -646.2, 90, "orange", ""), ("mulde", 2974.8, -643.9, 90, "orange_alt", "holz"), ("mulde", 2975.0, -641.6, 90, "orange_alt", "schrott"), ("mulde_deckel", 2975.1, -639.3, 92, "orange_alt", "")]
    st += [("sammelwagen", 2920.0, -615.0, 180, "orange", ""), ("sammelwagen", 2914.8, -606.8, 180, "orange", ""), ("sammelwagen", 2923.6, -606.9, 180, "orange", ""), ("sammelwagen", 2919.2, -637.4, 90, "orange", ""), ("absetzkipper", 2919.4, -641.0, 90, "orange", "")]
    st += [("abroll", 2956.1, -596.1, 90, "beige", ""), ("radlader", 2917.0, -624.8, 90, "orange", ""), ("radlader", 2942.1, -645.9, 180, "gelb", ""), ("silo", 2959.9, -577.7, 180, "grau", ""), ("silo", 2976.5, -593.7, 270, "grau", ""), ("silo", 2977.0, -587.3, 270, "grau", ""), ("silo", 2939.8, -630.7, 0, "weiss", "")]
    st += mulden([(2945.0, -584.0), (2947.8, -585.6), (2951.2, -586.0)], [-50, -46, -44], [""], ["orange_alt"])
    for i in range(18):
        st.append(("ibc", 2967.3 + i % 3 * 1.35, -580.2 + i // 3 * 1.55 + (i // 9) * .8, 0, "weiss", ""))
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [], "weg": ["DESNATPU1000Aybp"],
            "boden": [[3, [(2905, -648.5), (2977, -651), (2979, -598), (2979.5, -582), (2979, -567), (2926, -566.5), (2917, -560), (2913, -565), (2905, -590)]]],
            "tafeln": [(2945.4, -603.5, 0, 0), (2948.6, -603.3, 0, 1), (2953.9, -603.3, 0, 2), (2958.8, -603.4, 0, 4), (2970.2, -612.4, 270, 6), (2970.5, -607.0, 270, 1), (2964.6, -603.2, 0, 11), (2947.2, -611.0, 90, 3), (2940.2, -619.9, 90, 7)],
            "hoftafel": [(2980.2, -621.6, 90, 1)], "autos": [(2963.6, -606.6, 98, 30), (2955.6, -607.6, 284, 42), (2965.8, -619.6, 84, 7)],
            "leute": [(2958.9, -604.4, 200, 0), (2957.0, -604.9, 160, 0), (2952.0, -604.1, 180, 0), (2962.9, -621.6, 190, 1), (2948.0, -617.9, 90, 1)], "leuchten": [(2963.0, -611.2), (2939.9, -595.2), (2962.5, -640.6)]}


def reick():
    b, k = Bau("reick"), Bau("reick")
    b.wand((4331.3, 4006.6), (4347.9, 4011.4), 3.2)                              # Geviert aus Betonblöcken an der Straße
    b.wand((4347.9, 4011.4), (4340.7, 4035.3), 3.2)
    b.wand((4340.7, 4035.3), (4323.8, 4030.1), 3.2)
    b.haus([(4308.5, 3993.2), (4308.8, 3990.2), (4311.2, 3990.3), (4310.9, 3993.4)], 2.60, dach=(.40, .40, .38), rand=.55, oeffnung=[(3, .4, 2.0, 1.0, 2.1, "f"), (0, .5, 1.3, .05, 2.05, "t"), (2, .7, 2.2, 1.0, 2.1, "f")])
    k.streifen([(4312.6, 3994.0), (4318, 3997.2), (4324, 4000.0), (4329.6, 4001.6)], .24, (.50, .44, .20), .05, strich=1, luecke=1)
    for x, z in ((4311.5, 3998.5), (4318.2, 4001.4)):
        k.streifen([(x, z), (x + 3.4, z + 1.6)], .15, WEISS)
    reihe_n = [(4301.4, 3957.5), (4303.6, 3959.0), (4305.8, 3960.6), (4308.1, 3962.2), (4310.2, 3963.7), (4312.3, 3965.0), (4314.5, 3966.4), (4316.7, 3967.8), (4318.9, 3969.3), (4322.3, 3972.4), (4324.5, 3973.8), (4326.8, 3975.4), (4329.0, 3976.9), (4331.1, 3978.4), (4333.3, 3980.0),
               (4335.6, 3981.5), (4338.0, 3983.0)]
    st = mulden(reihe_n, 30, ["", "holz", "holz", "holz", "gruen", "holz", "pappe", "sperr", "schrott", "pappe", "sperr", "sperr", "gruen", "holz", "holz", "", "schrott"], OR)
    st += [("mulde_deckel", 4340.6, 3984.9, 58, "orange", ""), ("mulde_deckel", 4342.8, 3986.9, 60, "orange", ""), ("mulde_deckel", 4294.3, 3956.6, -36, "orange", ""), ("mulde_deckel", 4296.6, 3954.9, -16, "orange", "")]
    st += mulden([(4292.7, 3960.9), (4291.1, 3963.3), (4289.5, 3965.6), (4288.0, 3968.0), (4286.4, 3970.4), (4284.8, 3972.8), (4283.3, 3975.3), (4282.2, 3978.2)], [-58, -58, -56, -56, -56, -57, -60, -72], ["", "gruen", "schrott", "schrott", "holz", "gruen", "schutt", "schutt"], OR)
    st += [("presse", 4295.3, 4000.9, -56, "orange", ""), ("abroll", 4293.5, 4003.7, -56, "grau", "schrott"), ("presse", 4291.1, 4007.9, -56, "rostrot", ""), ("abroll", 4288.9, 4010.6, -56, "grau", "pappe")]
    st += [("mulde_deckel", 4296.9, 4016.4, 26, "orange_alt", ""), ("mulde", 4300.8, 4019.0, 26, "orange_alt", "gruen"), ("mulde", 4303.7, 4020.4, 48, "orange_alt", "holz")]
    st += mulden([(4306.8, 4021.1), (4308.9, 4022.5), (4311.0, 4023.9), (4313.1, 4025.3), (4315.3, 4026.8), (4317.5, 4028.3)], 30, ["", "", "schutt", "", "", ""], ["orange_alt", "orange"])
    st += [("absetzkipper", 4322.0, 4022.8, 16, "orange", "")] + reihe("rollbehaelter", (4303.3, 3987.4), (4303.3, 3992.9), 5, 270, "schwarz") + reihe("rollbehaelter", (4304.8, 3987.4), (4304.8, 3992.9), 5, 90, "schwarz")
    st += [("rollbehaelter_gelb", 4293.7, 3984.3, 320, "schwarz", ""), ("rollbehaelter_gelb", 4296.3, 3984.3, 40, "schwarz", ""), ("rollbehaelter_gelb", 4293.7, 3986.4, 220, "schwarz", ""), ("rollbehaelter_gelb", 4296.3, 3986.4, 140, "schwarz", "")]
    st += reihe("kleider", (4324.6, 3992.0), (4329.2, 3992.6), 4, 350, "weiss") + reihe("gitterbox", (4330.9, 3992.8), (4333.6, 3993.3), 3, 80, "grau") + [("weissgeraete", 4321.5, 3992.2, 355, "grau", "")]
    st += reihe("rollbehaelter_gelb", (4334.2, 3995.9), (4338.6, 3997.3), 4, 342, "dunkelgruen") + reihe("rollbehaelter_gelb", (4340.5, 3990.2), (4339.6, 3993.8), 3, 255, "dunkelgruen")
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [],
            "boden": [[3, [(4294.5, 3952.2), (4356, 3992), (4352, 4006), (4331.3, 4006.6), (4323.8, 4030.1), (4319, 4031), (4295, 4016), (4284, 4010), (4281, 3996), (4272, 3992), (4281, 3974)]], [4, [(4332, 4007.4), (4347, 4011.8), (4340.3, 4034.5), (4324.8, 4029.6)]]],
            "tafeln": [(4304.0, 3962.2, 210, 1), (4309.0, 3965.9, 210, 0), (4315.3, 3969.8, 210, 2), (4321.0, 3974.9, 210, 4), (4329.9, 3980.7, 210, 1), (4336.8, 3985.6, 210, 3), (4293.9, 3963.6, 120, 0), (4290.5, 3969.0, 120, 3), (4285.9, 3976.9, 120, 6), (4298.8, 4004.6, 120, 3), (4331.7, 3995.3, 170, 5)],
            "hoftafel": [(4354.4, 3996.6, 105, 0)], "autos": [(4296.5, 3966.9, 122, 17), (4316.1, 3972.7, 126, 12), (4287.3, 3979.4, 178, 37), (4327.4, 3982.3, 150, 24), (4317.1, 3992.6, 132, 14), (4306.6, 3969.2, 300, 3)],
            "anhaenger_an": [(4306.6, 3969.2, 300, "gruen")],
            "leute": [(4298.9, 3965.1, 300, 0), (4313.4, 3970.7, 30, 0), (4324.7, 3979.6, 30, 0), (4329.9, 3983.3, 60, 0), (4307.5, 3995.2, 200, 1), (4289.8, 3977.1, 300, 1), (4312.6, 3974.4, 200, 0), (4323.9, 3995.1, 340, 1)], "leuchten": [(4295.0, 3985.3), (4321.0, 3988.9), (4303.0, 4004.5), (4328.0, 4000.4)]}


def plauen():
    b, k = Bau("plauen"), Bau("plauen")
    b.haus([(-1766.2, 4324.0), (-1766.2, 4308.9), (-1758.6, 4308.9), (-1758.0, 4324.2)], 5.45, "Blechweiss", dach=(.42, .42, .40), rand=.10, oeffnung=[(2, 1.0, 5.0, .05, 4.3, "tor"), (2, 5.8, 9.8, .05, 4.3, "tor"), (2, 10.6, 14.6, .05, 4.3, "tor")])
    b.haus([(-1765.5, 4335.0), (-1765.5, 4328.8), (-1758.6, 4328.8), (-1758.6, 4335.0)], 2.95, "Blechweiss", dach=(.44, .46, .47), oeffnung=[(2, .8, 2.6, .9, 2.2, "f"), (2, 3.4, 4.4, .05, 2.1, "t")])
    # Sortierhalle: Umriss, Traufe und First nach LoD2, grünes Blechdach und weiße Südseite nach dem Luftbild, Tor und Tür angenommen
    halle = [(-1714.59, 4342.5), (-1716.18, 4319.32), (-1706.49, 4318.84), (-1705.14, 4342.34)]
    g = b.haus(halle, 5.85, "Blechweiss", dach=None, blende=0, oeffnung=[(3, 2.4, 7.0, .05, 4.6, "tor"), (2, 1.2, 2.2, .05, 2.1, "t")])
    b.satteldach(halle, g, 5.85, 10.35, "Blechweiss", (.034, .088, .078))
    k.platte((-1750.0, 4355.7), (-1732.0, 4355.2), 3.4, rahmen=True, y=.035)
    b.wand((-1703.5, 4358.3), (-1669.3, 4355.5), 2.4)                            # Schüttboxen aus Betonblöcken
    for x, z0, z1 in ((-1697.3, 4347.2, 4357.4), (-1692.4, 4346.8, 4356.9), (-1680.8, 4346.2, 4356.0), (-1669.6, 4348.0, 4355.1)):
        b.wand((x, z0), (x, z1), 2.4)
    b.wand((-1671.3, 4335.4), (-1661.0, 4334.9), 2.4)
    b.wand((-1668.0, 4342.9), (-1659.6, 4343.2), 2.4)
    b.wand((-1704.2, 4316.0), (-1684.6, 4325.0), 1.6)
    b.wand((-1684.6, 4325.0), (-1665.6, 4333.6), 1.6)
    k.haufen(-1700.6, 4353.2, 2.5, 4.2, 2.1, [(.22, .25, .29), (.30, .32, .35), (.16, .18, .21)], "sack", 90, saat=2)
    k.haufen(-1687.0, 4350.2, 4.7, 5.6, 2.3, [(.42, .36, .29), (.34, .28, .21), (.48, .44, .38), (.28, .20, .13)], "brett", 260, saat=3)
    k.haufen(-1674.6, 4352.4, 4.3, 3.0, 2.0, [(.10, .14, .24), (.34, .36, .38), (.46, .12, .05), (.42, .41, .38), (.08, .09, .12)], "sack", 170, saat=5)
    k.haufen(-1664.4, 4338.9, 3.5, 3.2, 2.9, [(.36, .24, .13), (.44, .31, .18), (.24, .14, .075), (.48, .42, .34)], "brett", 240, saat=6)
    k.haufen(-1702.8, 4329.4, 2.7, 4.8, 2.6, [(.46, .45, .42), (.38, .30, .22), (.46, .07, .05), (.52, .51, .48), (.14, .17, .24)], "sack", 230, saat=7)
    k.streifen([(-1746.5, 4332.4), (-1746.5, 4337.0)], .16, WEISS)
    for i in range(4):
        k.streifen([(-1762.5 + i * 2.4, 4347.0), (-1754.5 + i * 1.1, 4354.2)], .16, WEISS)
    k.streifen([(-1766.0, 4347.0), (-1753.0, 4355.4)], .16, WEISS)
    st = mulden([(-1755.7, 4318.2), (-1755.5, 4320.9), (-1755.4, 4323.7), (-1755.5, 4326.6), (-1755.2, 4329.7), (-1754.5, 4332.2), (-1754.4, 4334.9)], [92, 92, 88, 92, 92, 92, 92], ["holz", "", "schutt", "holz", "gruen", "", "sperr"], OR)
    st += reihe("rollbehaelter", (-1755.2, 4337.3), (-1753.7, 4337.4), 2, 180, "schwarz") + [("presse", -1734.0, 4317.6, 90, "beige", ""), ("presse", -1734.0, 4320.7, 90, "rot", ""), ("abroll", -1733.2, 4326.2, 88, "gruen", "schrott"), ("abroll", -1732.6, 4331.6, 86, "beige", "pappe"), ("presse", -1732.2, 4334.5, 86, "gruen", "")]
    st += [("mulde_deckel", -1734.4, 4340.3, 86, "gruen", ""), ("mulde", -1729.9, 4338.5, 0, "dunkel", "schrott"), ("abroll", -1724.9, 4311.7, 4, "gruen", "pappe"), ("abroll", -1722.3, 4312.2, 4, "gruen", "")]
    st += mulden([(-1752.4, 4309.6), (-1747.4, 4309.4), (-1745.1, 4308.9), (-1762.3, 4290.7), (-1765.0, 4295.3), (-1744.4, 4298.8), (-1734.7, 4303.2)], [-4, -4, -4, -64, -70, -14, -8], ["sperr", "sperr", "pappe", "", "", "holz", "schrott"], ["beige", "grau", "rostrot", "beige", "rostrot"])
    st += [("mulde_deckel", -1752.3, 4295.1, -34, "gruen", ""), ("mulde_deckel", -1741.3, 4300.0, -14, "gruen", ""), ("mulde_deckel", -1764.8, 4300.9, 82, "gruen", "")]
    for dx in (-1.22, 1.22):                                                     # Anmeldung an der Waage: zwei Container nebeneinander, zwei Geschosse
        for y in (0.0, 2.8):
            st.append(("buero", -1748.4 + dx, 4350.9, 0 if dx > 0 else 180, "weiss", "", y))
    st += [("abroll", -1740.3, 4351.0, 90, "weiss", "sperr"), ("presse", -1735.6, 4349.8, 0, "gruen", ""), ("abroll", -1708.3, 4357.9, 88, "gruen", "pappe"), ("abroll", -1681.1, 4329.5, -60, "gruen", ""), ("mulde", -1686.9, 4326.7, -14, "gruen", "pappe"), ("abroll", -1672.4, 4333.0, 86, "gruen", "holz"),
           ("abroll", -1702.9, 4319.9, -66, "weiss", "sperr")]
    st += [("bagger", -1714.6, 4352.6, 96, "grau", "")]
    st += reihe("ibc", (-1723.2, 4359.6), (-1716.4, 4359.0), 5, 90, "weiss") + reihe("rollbehaelter_gelb", (-1745.0, 4340.5), (-1740.6, 4341.0), 3, 175, "schwarz")
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [], "weg": ["DESNATP1Ry0000t9"],
            "boden": [[3, [(-1777.5, 4346), (-1766, 4342.5), (-1757.5, 4341), (-1758.5, 4311), (-1730, 4309.5), (-1722, 4307), (-1704, 4317), (-1666, 4334.5), (-1655, 4346), (-1668, 4356), (-1703, 4359), (-1731, 4362), (-1757, 4364), (-1777.5, 4361)]],
                      [4, [(-1767, 4288), (-1757, 4287.5), (-1740, 4297), (-1728, 4307), (-1758.5, 4311), (-1759, 4300)]]],
            "tafeln": [(-1752.9, 4319.6, 90, 1), (-1752.8, 4325.1, 90, 6), (-1752.6, 4331.0, 90, 0), (-1752.0, 4336.2, 90, 2), (-1738.6, 4324.4, 270, 3), (-1738.2, 4330.0, 270, 4), (-1750.1, 4312.6, 180, 2)],
            "hoftafel": [(-1778.9, 4341.8, 275, 1)], "autos": [(-1755.1, 4315.2, 92, 24), (-1758.0, 4361.3, 128, 21), (-1767.6, 4358.9, 226, 33), (-1744.6, 4322.4, 182, 9)],
            "leute": [(-1751.1, 4321.2, 270, 0), (-1746.5, 4319.6, 250, 0), (-1751.6, 4344.9, 320, 1), (-1743.4, 4342.9, 120, 1), (-1749.9, 4328.6, 270, 0)], "leuchten": [(-1740.0, 4330.4), (-1692.4, 4345.2), (-1731.4, 4362.0), (-1757.4, 4339.6)]}


def leuben():
    b, k = Bau("leuben"), Bau("leuben")
    b.wand((7185.5, 5891.9), (7138.8, 5941.0), 4.8)
    for a, e, h in (((7165.3, 5914.3), (7172.6, 5923.0), 3.2), ((7157.6, 5921.6), (7166.0, 5930.6), 3.2), ((7152.4, 5927.9), (7161.6, 5937.0), 2.4)):
        b.wand(a, e, h)
    b.haus([(7112.1, 5942.1), (7116.7, 5937.3), (7122.9, 5943.2), (7118.3, 5948.0)], 3.05, "Blechgrau", dach=(.33, .34, .34), oeffnung=[(1, .8, 2.6, .9, 2.1, "f"), (1, 3.3, 4.3, .05, 2.1, "t"), (1, 5.2, 7.4, .9, 2.1, "f"), (2, 1.2, 2.8, .9, 2.1, "f"), (0, 1.5, 4.5, .9, 2.1, "f")])
    k.platte((7167.0, 5903.2), (7135.0, 5937.0), 6.4)                          # heller Betonstreifen vor der Wand
    st = mulden([(7153.1, 5887.3), (7156.4, 5888.3), (7158.9, 5890.0), (7160.9, 5891.7), (7162.9, 5893.3), (7168.1, 5891.8), (7169.6, 5894.0), (7171.1, 5896.0), (7172.8, 5898.2)], [32, 34, 46, 50, 54, 60, 60, 58, 56], ["gruen", "", "holz", "", "schrott", "", "", "holz", ""], ["orange_alt", "orange", "orange_alt"])
    st += [("abroll", 7150.2, 5905.9, -16, "orange_alt", "holz"), ("abroll", 7147.1, 5909.0, -16, "grau", "pappe"), ("abroll", 7143.8, 5911.6, -15, "rot", ""), ("abroll", 7140.7, 5914.6, -12, "rot", "holz"), ("abroll", 7137.9, 5915.2, -12, "weiss", "pappe"), ("presse", 7135.6, 5920.5, -12, "grau", "")]
    st += [("mulde_deckel", 7106.9, 5927.0, -40, "orange", ""), ("mulde", 7109.3, 5924.6, -36, "orange", "pappe"), ("mulde_deckel", 7112.9, 5920.8, -36, "orange", ""), ("mulde", 7116.2, 5917.8, -10, "grau", "sperr"), ("mulde", 7118.5, 5916.4, -8, "dunkel", "")]
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [], "weg": ["DESNATosm800142744"], "boden": [[3, [(7151, 5883.8), (7184, 5893), (7138.5, 5940.3), (7130, 5942), (7124.5, 5953.3), (7104, 5934)]]],
            "tafeln": [(7155.5, 5891.9, 212, 0), (7160.4, 5895.4, 226, 1), (7166.3, 5897.4, 240, 3), (7148.6, 5902.0, 345, 1), (7145.2, 5905.1, 345, 4), (7142.2, 5907.6, 345, 2), (7118.9, 5919.6, 170, 2)], "hoftafel": [(7109.4, 5942.4, 225, 1)],
            "autos": [(7130.2, 5928.5, 168, 12), (7126.1, 5921.6, 40, 37), (7150.8, 5896.9, 110, 9)], "leute": [(7147.0, 5900.9, 170, 0), (7153.6, 5895.3, 30, 0), (7121.3, 5936.3, 20, 1), (7131.8, 5925.0, 60, 0)], "leuchten": [(7127.4, 5935.9), (7141.0, 5906.5)]}


def kaditz():
    b, k = Bau("kaditz"), Bau("kaditz")
    k.streifen([(-3223.6, -2290.2), (-3218.4, -2284.5)], .16, GELB)
    k.streifen([(-3227.2, -2290.0), (-3223.0, -2285.4)], .14, GELB, strich=2, luecke=1)
    k.streifen([(-3227.2, -2290.0), (-3225.2, -2291.6)], .14, WEISS)
    st = mulden([(-3260.4, -2312.4), (-3258.3, -2309.6), (-3256.1, -2307.0), (-3253.8, -2304.7), (-3251.7, -2302.5), (-3249.7, -2300.7)], [82, 82, 76, 70, 66, 64], ["pappe", "", "schrott", "holz", "", "schrott"], OR)
    st += [("mulde_deckel", -3247.8, -2297.7, 50, "orange", ""), ("mulde_deckel", -3246.0, -2295.9, 50, "orange", ""), ("rollbehaelter_gelb", -3244.1, -2293.6, 50, "dunkelgruen", ""), ("mulde", -3242.5, -2291.6, 52, "orange_alt", "holz"), ("mulde_deckel", -3240.8, -2289.4, 50, "orange", "")]
    st += mulden([(-3266.4, -2319.2), (-3264.7, -2321.7), (-3262.9, -2323.5), (-3260.7, -2325.3), (-3258.2, -2327.3)], [-66, -38, -36, -34, -14], ["gruen", "", "gruen", "pappe", "schutt"], OR)
    st += reihe("kleider", (-3250.6, -2320.3), (-3248.3, -2317.8), 3, 228, "weiss") + [("presse", -3249.6, -2335.6, 62, "rostrot", ""), ("abroll", -3242.1, -2341.0, 74, "dunkel", "schrott"), ("abroll", -3235.8, -2346.9, 74, "grau", "schrott"), ("abroll", -3230.7, -2351.9, 74, "dunkel", ""), ("abroll", -3222.2, -2359.5, 54, "rostrot", "")]
    for i in range(30):                                                        # Gitterboxen mit Elektrogeräten im Nordosten
        x, z = i % 3, i // 3
        u, w = np.array((.64, .77)), np.array((-.77, .64))
        m = np.array((-3206.6, -2371.9)) + u * z * 1.62 + w * x * 1.35
        st.append(("gitterbox", m[0], m[1], 50, "grau", ""))
    for i in range(20):
        m = np.array((-3200.6, -2349.0)) + np.array((.74, -.67)) * (i % 5) * 1.30 + np.array((.67, .74)) * (i // 5) * 1.10
        st.append(("gitterbox" if i % 3 else "ibc", m[0], m[1], 48, "grau", ""))
    st += [("weissgeraete", -3189.3, -2322.6, 320, "grau", ""), ("weissgeraete", -3193.1, -2321.3, 140, "grau", "")]
    k.haufen(-3216.6, -2363.4, 2.0, 3.2, 1.2, [(.16, .15, .14), (.22, .12, .07), (.30, .30, .31)], "brett", 90, 50, 9)
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [],
            "boden": [[3, [(-3228, -2275.5), (-3236, -2282.5), (-3268.8, -2319), (-3222, -2363.6), (-3208, -2377), (-3180, -2348), (-3157, -2322), (-3164, -2317), (-3190, -2332), (-3219, -2280.5)]], [1, [(-3217.5, -2292.5), (-3190.5, -2318.5), (-3176, -2311.5), (-3164, -2314), (-3214.5, -2283.5)]]],
            "tafeln": [(-3257.0, -2311.6, 50, 4), (-3254.3, -2308.2, 50, 3), (-3250.8, -2304.0, 50, 1), (-3262.0, -2319.5, 130, 0), (-3259.6, -2322.0, 150, 0), (-3256.4, -2324.2, 160, 6), (-3240.3, -2294.2, 50, 1), (-3203.6, -2364.6, 230, 5)],
            "hoftafel": [(-3222.8, -2277.0, 150, 1)], "autos": [(-3238.4, -2305.4, 318, 31), (-3247.9, -2312.6, 140, 9), (-3232.6, -2299.2, 138, 20)],
            "leute": [(-3251.1, -2306.9, 230, 0), (-3253.5, -2317.9, 320, 0), (-3241.3, -2308.0, 240, 0), (-3205.8, -2356.8, 40, 1), (-3236.3, -2295.0, 300, 1)], "leuchten": [(-3245.3, -2305.9), (-3252.1, -2315.2), (-3205.0, -2357.3)]}


def loschwitz():
    b, k = Bau("loschwitz"), Bau("loschwitz")
    b.haus([(7356.6, -745.6), (7359.9, -750.1), (7361.6, -748.6), (7358.1, -744.2)], 2.70, "Blechgrau", dach=(.28, .31, .31), oeffnung=[(2, .8, 1.8, .05, 2.05, "t"), (2, 2.5, 4.2, .95, 2.05, "f")])
    st = [("mulde_deckel", 7367.9, -750.1, 12, "rot", ""), ("mulde_deckel", 7369.6, -748.1, 18, "weiss", ""), ("mulde_deckel", 7371.9, -746.5, 20, "rot", ""), ("mulde", 7379.7, -739.5, -42, "rot", "holz"), ("mulde", 7377.9, -742.3, 50, "rostrot", "schrott"), ("presse", 7373.8, -727.7, -56, "rostrot", ""), ("mulde_deckel", 7379.6, -723.1, 30, "rot", "")]
    st += mulden([(7361.3, -740.4), (7362.1, -738.4), (7363.3, -736.2), (7364.6, -734.2), (7366.9, -732.0)], [80, 82, 80, 76, 78], ["pappe", "gruen", "sperr", "schrott", "holz"], ["grau", "dunkelgruen", "grau", "rostrot", "beige"])
    st += reihe("rollbehaelter_gelb", (7375.3, -739.1), (7377.7, -737.8), 3, 30, "dunkelgruen") + [("ibc", 7380.9, -721.2, 30, "weiss", ""), ("ibc", 7378.7, -718.5, 30, "weiss", "")]
    return {"bau": b, "klein": k, "stuecke": st, "zaun": [], "boden": [[4, [(7359, -762), (7365, -760), (7375, -746), (7391, -733), (7388, -719), (7380, -717.5), (7372, -722), (7361, -736), (7357, -743)]]],
            "tafeln": [(7364.6, -740.9, 90, 4), (7365.6, -737.0, 90, 2), (7368.1, -733.8, 80, 1), (7377.6, -745.6, 220, 3)], "hoftafel": [(7365.9, -757.6, 340, 1)], "autos": [(7385.0, -733.8, 48, 24), (7388.7, -727.1, 74, 33), (7369.5, -743.6, 142, 17)],
            "leute": [(7366.6, -742.0, 260, 0), (7362.6, -745.3, 60, 1), (7374.6, -736.6, 40, 0)], "leuchten": [(7372.0, -740.3)]}


FUELLHOEHE = {"mulde": 1.34, "abroll": 2.02}


def freistellen(name, h):
    """Behälter, die in einen Zaun der Karte ragen (der liegt dort bis 0,8 m neben dem Luftbild), vom Zaun weg in den Hof rücken"""
    with open(os.path.join(KACHELN, KACHEL[name], "city.json")) as f:
        zaeune = [w["pts"] for w in json.load(f)["barriers"]]
    mitte = np.array(MITTE[name], float)
    aus = []
    for e in h["stuecke"]:
        halb = {"mulde": (.9, 1.88), "mulde_deckel": (.95, 1.95), "mulde_kunst": (.95, 1.95), "abroll": (1.28, 3.35), "presse": (1.28, 3.35)}.get(e[0])
        o = np.array(e[1:3], float)
        if halb and np.hypot(*(o - mitte)) < 90:
            r = np.radians(e[3])
            lg, br = np.array((np.sin(r), -np.cos(r))) * halb[1], np.array((np.cos(r), np.sin(r))) * halb[0]
            for p in zaeune:
                for a, b in zip(p[:-1], p[1:]):
                    a, b = np.array(a[:2], float), np.array(b[:2], float)
                    L = np.hypot(*(b - a))
                    if L < .5:
                        continue
                    d = (b - a) / L
                    n = np.array((-d[1], d[0]))
                    if (mitte - a) @ n < 0:
                        n = -n
                    if not -.5 < (o - a) @ d < L + .5:
                        continue
                    fehlt = abs(lg @ n) + abs(br @ n) + .12 - (o - a) @ n
                    if 0 < fehlt < 1.6 and (o - a) @ n > -.2:
                        o = o + n * fehlt
                        print("   %s %s bei %.1f %.1f um %.2f m vom Zaun gerückt" % (name, e[0], *o, fehlt))
        aus.append((e[0], float(o[0]), float(o[1]), *e[3:]))
    h["stuecke"] = aus


def daten(name, h):
    """Stücke samt Füllungen, Tafeln und Anhängern in die Form der Laufzeit: [Art, x, z, Gier, Farbe, Nummer, dy, sx, sy, sz]"""
    z = np.random.default_rng(len(name) * 7 + 3)
    aus = []

    def dazu(art, x, zz, ri, fb="grau", nr=0, dy=0.0, sk=(1, 1, 1), streu=.0):
        c = np.array(FARBEN[fb]) * (1 + streu * z.uniform(-1, 1))
        aus.append([art, round(x, 2), round(zz, 2), round(float(np.radians(-ri)), 4), [round(float(q), 4) for q in c], int(nr), round(dy, 3), *[round(float(q), 3) for q in sk]])
    alle = list(h["stuecke"]) + [("anhaenger", x - 3.95 * np.sin(np.radians(r)), zz + 3.95 * np.cos(np.radians(r)), r, "grau", f) for x, zz, r, f in h.get("anhaenger_an", [])]
    for e in alle:
        art, x, zz, ri, fb, f = e[:6]
        dy = e[6] if len(e) > 6 else 0.0
        dazu(art, x, zz, ri + (z.normal() * 1.2 if art in ("mulde", "rollbehaelter", "rollbehaelter_gelb", "gitterbox", "tonne") else 0), fb, z.integers(16), dy, streu=.10)
        if not f:
            continue
        r = np.radians(ri)
        laengs = np.array((np.sin(r), -np.cos(r)))
        if art == "mulde":
            dazu("f_" + f, x, zz, ri + 180 * z.integers(2), dy=dy + FUELLHOEHE["mulde"] - z.uniform(0, .22), sk=(.94, 1, .98))
        elif art == "abroll":
            for s in (-1, 1):
                dazu("f_" + f, x + laengs[0] * 1.58 * s, zz + laengs[1] * 1.58 * s, ri + 180 * z.integers(2), dy=dy + FUELLHOEHE["abroll"] - z.uniform(0, .2), sk=(1.40, 1.25, .93))
        elif art == "anhaenger":
            dazu("f_" + f, x, zz, ri, dy=.84, sk=(.70, .9, .59))
    for x, zz, ri, nr in h["tafeln"]:
        dazu("tafel", x, zz, ri, nr=nr)
    for x, zz, ri, nr in h["hoftafel"]:
        dazu("hoftafel2" if nr else "hoftafel", x, zz, ri)
    return aus


def main():
    alle = {}
    for name, bau in (("hammerweg", hammerweg), ("friedrichstadt", friedrichstadt), ("johannstadt", johannstadt), ("reick", reick), ("plauen", plauen), ("leuben", leuben), ("kaditz", kaditz), ("loschwitz", loschwitz)):
        h = bau()
        freistellen(name, h)
        b, k = h["bau"], h["klein"]
        assert not b.boden.teile
        knoten = {nm: t for nm, t in (("bau", b), ("klein", k), ("boden", k.boden)) if t.teile}
        if knoten:
            schreibe(os.path.join(ZIEL, "hof_%s.glb" % name), knoten)
        gier = lambda l: [[x, z, round(float(np.radians(-r)), 4), *rest] for x, z, r, *rest in l]          # noqa: E731
        alle[name] = {"kachel": [int(q) for q in KACHEL[name].split("_")], "mitte": [b.o[0], round(b.y0, 3), b.o[1]], "modell": bool(knoten), "weg": h.get("weg", []), "dach": h.get("dach", {}), "wege": WEGE.get(name, []), "stuecke": daten(name, h), "fest": b.fest + k.fest, "haus": b.umriss + k.umriss, "zaun": [[hh, [q for p in pts for q in p]] for hh, pts in h["zaun"]],
                      "boden": [[kl, [q for p in pts for q in p]] for kl, pts in h["boden"]], "autos": gier(h["autos"]), "leute": [list(q) for q in h["leute"]], "leuchten": [list(q) for q in h["leuchten"]]}
        print("%-16s %3d Stücke" % (name, len(alle[name]["stuecke"])))
    with open(os.path.join(ZIEL, "hoefe.json"), "w") as f:
        json.dump(alle, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
