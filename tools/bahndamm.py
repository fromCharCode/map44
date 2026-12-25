#!/usr/bin/env python3
"""Bahndamm des Rangierbahnhofs Friedrichstadt an der Weißeritz: fehlender Dammkörper für das Spiel.

Die Karte führt das Gleis auf dem Damm (Weg 1085552201 und Anschlüsse) ohne Brücke über Weißeritz und Flügelweg. Der Kartenbau
glättete die Schienenhöhe deshalb bis auf den Wasserspiegel hinunter und schnitt auf 560 m einen bis zu 16 m tiefen Graben in
den Damm. Beide Durchlässe sind im Geländemodell offene Einschnitte.

Aus den unversehrten Querschnitten entsteht hier der Dammkörper, wie er im Luftbild steht (Krone rund 14,5 m über Spielnull,
Böschungen 1 : 1,5). Ausgabe godot/assets/bruecken/bahndamm.json:
  "krone"   [[x, y], ...]            Schienenhöhe nach Ostwert
  "gelaende" [[z, x, [cm, ...]], ...] neue Geländehöhen je Rasterzeile (Zellmitte x + 0,5, z + 0,5)
  "decken"  je Durchlass [Reihen, Punkte je Reihe, [x, y, z in cm, ...]] Oberfläche über dem Gewölbe
Aufruf: python3 tools/bahndamm.py <Kachelordner der Kartendaten>"""
import array, json, math, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
KRONE = [(-3160, 14.55), (-3000, 14.5), (-2890, 14.6), (-2850, 14.2), (-2830, 13.8), (-2800, 13.4), (-2770, 13.0), (-2740, 12.7), (-2700, 12.3), (-2655, 11.9)]
KETTE = [1085552201, 1085564462, 1085564461, 125009196]
AST = [[1085552199, 125009192], [1087477917, 1087477918]]
# Durchlässe: Mitte der Portale Nord und Süd (Lage der Überdeckung aus der Karte), halbe lichte Weite. Muss zu rail_dam.gd passen
LOECHER = [((-2925.5, -1021.0), (-2929.2, -975.5), 8.3), ((-2855.1, -977.4), (-2866.5, -935.3), 7.8)]
SOHLE = [(-3.7, -3.7), (-3.09, -0.99)]      # Höhe des Flussbetts und der Fahrbahn am Nord- und Südportal
PORTAL = (0.895, 0.446)      # Portale laufen gleich mit den Gleisen
RAND = 2.2                   # Dicke der Widerlager


def lies(ordner):
    F, R = {}, {}
    for k in ("406_5656", "408_5656"):
        a = array.array("f")
        a.frombytes(open(os.path.join(ordner, k, "terrain.f32"), "rb").read())
        e, n = map(int, k.split("_"))
        F[k] = (a, e * 1000 - 411000, 5656200 - (n * 1000 + 2000))
        for r in json.load(open(os.path.join(ordner, k, "city.json")))["rails"]:
            R.setdefault(r["id"], []).append([p[:3] for p in r["pts"]])
    return F, R


def linie(R, ids):
    P = []
    for i in ids:
        for w in sorted((sorted(w) for w in R[i]), key=lambda w: w[0][0]):
            P += [p for p in w if not P or p[0] > P[-1][0] + 0.01]
    return P


def stueckweise(T, x):
    if x <= T[0][0]:
        return T[0][1]
    for (a, u), (b, v) in zip(T, T[1:]):
        if x <= b:
            return u + (v - u) * (x - a) / (b - a)
    return T[-1][1]


class Damm:
    def __init__(self, ordner):
        self.F, self.R = lies(ordner)
        self.ketten = [linie(self.R, KETTE)] + [linie(self.R, a) for a in AST]
        self.seg = []
        for n, P in enumerate(self.ketten):
            s = 0.0
            for a, b in zip(P, P[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                self.seg.append((n, s, a, b, L, ((b[0] - a[0]) / L, (b[1] - a[1]) / L)))
                s += L
        self.kante = self._suedkante()

    def h(self, x, z):
        a, x0, z0 = self.F["406_5656" if x < -3000 else "408_5656"]
        return a[int(math.floor(z - z0)) * 2000 + int(math.floor(x - x0))]

    def krone(self, x):
        return stueckweise(KRONE, x)

    def lage(self, x, z):
        """nächste Kette: (Kette, Weglänge, Abstand nach Süden, Fußpunkt, Richtung)"""
        best = None
        for n, s, a, b, L, t in self.seg:
            u = max(0.0, min(L, (x - a[0]) * t[0] + (z - a[1]) * t[1]))
            f = (a[0] + t[0] * u, a[1] + t[1] * u)
            d = math.hypot(x - f[0], z - f[1])
            if best is None or d < best[0]:
                best = (d, n, s + u, (z - f[1]) * t[0] - (x - f[0]) * t[1], f, t)
        return best[1:]

    def loch(self, x, z, mehr=0.0):
        """im Durchlass oder in dessen Verlängerung: (Nummer, quer, zwischen den Portalen)"""
        for i, (n, s, hw) in enumerate(LOECHER):
            L = math.hypot(n[0] - s[0], n[1] - s[1])
            d = ((n[0] - s[0]) / L, (n[1] - s[1]) / L)
            m = ((n[0] + s[0]) / 2, (n[1] + s[1]) / 2)
            w = (x - m[0]) * -d[1] + (z - m[1]) * d[0]
            if abs(w) > hw + RAND + mehr:
                continue
            q = (-PORTAL[1], PORTAL[0])                 # nach Süden
            f = lambda p: (x - p[0]) * q[0] + (z - p[1]) * q[1]
            if f(n) > -40 and f(s) < 40:
                return i, w, f(n) > 0 and f(s) < 0
        return None

    def _suedkante(self):
        """Abstand der südlichen Kronenkante vom Gleis je Weglänge, gemessen an der Böschung außerhalb des Grabens"""
        T = []
        for n, s, a, b, L, t in self.seg:
            if n:
                continue
            for u in range(0, int(L) + 1, 2):
                x, z = a[0] + t[0] * u, a[1] + t[1] * u
                if x < -3135 or x > -2834 or any(self.loch(x - t[1] * v, z + t[0] * v, 5.0) for v in (0, 8, 16, 24)):
                    continue
                e = [v - (self.krone(x) - self.h(x - t[1] * v, z + t[0] * v)) / 0.76 for v in (16, 18, 20)]
                T.append((s + u, sorted(e)[1]))
        # geglättet über 20 m
        return [(s, sum(q for p, q in T if abs(p - s) <= 10) / sum(1 for p, q in T if abs(p - s) <= 10)) for s, _ in T]

    def soll(self, x, z):
        """Dammoberfläche an der Hauptkette; None, wo der Damm in die Gleisharfe übergeht"""
        n, s, v, f, t = self.lage(x, z)
        k = self.krone(f[0])
        if f[0] < -3140 or f[0] > -2834:
            return None
        if n:
            v += 0.0
            _, s, v, f, t = 0, *self._haupt(x, z)
        if v < 0:
            return min(k, k - (-v - 19.4) * 0.67)
        return min(k, k - (v - stueckweise(self.kante, s)) * 0.76)

    def _haupt(self, x, z):
        best = None
        for n, s, a, b, L, t in self.seg:
            if n:
                continue
            u = max(0.0, min(L, (x - a[0]) * t[0] + (z - a[1]) * t[1]))
            f = (a[0] + t[0] * u, a[1] + t[1] * u)
            d = math.hypot(x - f[0], z - f[1])
            if best is None or d < best[0]:
                best = (d, s + u, (z - f[1]) * t[0] - (x - f[0]) * t[1], f, t)
        return best[1:]

    def zwickel(self, x, z):
        """zwischen den beiden auseinanderlaufenden Gleisen am Ostende"""
        def z_auf(P):
            for a, b in zip(P, P[1:]):
                if a[0] <= x <= b[0]:
                    return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
        if not -2822 < x < -2745:
            return False
        o = z_auf(self.ketten[0])
        u = z_auf(self.ketten[1]) or z_auf(self.ketten[2])
        return u is not None and o < z < u

    def fuell(self, x, z):
        """Geländehöhe der Zelle nach dem Schließen des Grabens"""
        alt = self.h(x, z)
        n, s, v, f, t = self.lage(x, z)
        lo = self.loch(x, z)
        if lo:
            # Sohle zwischen den Portalen: Das Gelände folgte auch hier der falschen Schienenhöhe
            if not lo[2] or abs(lo[1]) > LOECHER[lo[0]][2] + 1.0:
                return alt
            n, s, _ = LOECHER[lo[0]]
            q = (-PORTAL[1], PORTAL[0])
            u = ((x - n[0]) * q[0] + (z - n[1]) * q[1]) / ((s[0] - n[0]) * q[0] + (s[1] - n[1]) * q[1])
            return SOHLE[lo[0]][0] * (1 - u) + SOHLE[lo[0]][1] * u if lo[0] else min(alt, SOHLE[0][0])
        k = self.krone(f[0])
        neu = alt
        nah = self.loch(x, z, 9.0)
        so = self.soll(x, z)
        if so is not None and (-34 < v < 30 if nah and nah[2] else -17 < v < 15):
            neu = max(neu, so)
        elif self.zwickel(x, z):
            neu = max(neu, k)
        elif abs(v) <= 20:
            # Gleisharfe: bis zum niedrigeren der beiden Grabenränder füllen
            r = []
            for q in (-1, 1):
                r.append(max(self.h(f[0] - t[1] * q * d, f[1] + t[0] * q * d) for d in range(int(abs(v)) if v * q > 0 else 0, 24)))
            neu = max(neu, min(r[0], r[1], k))
        return neu


def main():
    d = Damm(sys.argv[1])
    neu = {}
    for z in range(-1160, -835):
        for x in range(-3160, -2650):
            n, s, v, f, t = d.lage(x + .5, z + .5)
            if abs(v) > 34 or math.hypot(x + .5 - f[0], z + .5 - f[1]) > 35:
                continue
            y = d.fuell(x + .5, z + .5)
            if abs(y - d.h(x + .5, z + .5)) > 0.04:
                neu[x, z] = y
    # Übergänge glätten: nur geänderte Zellen, Mittel mit den Nachbarn
    alt = lambda x, z: neu.get((x, z), d.h(x + .5, z + .5))
    for _ in range(2):
        neu = {(x, z): (y if d.loch(x + .5, z + .5, 3.0) else sum(alt(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9) for (x, z), y in neu.items()}
    zeilen = []
    for z in sorted({q[1] for q in neu}):
        xs = sorted(q[0] for q in neu if q[1] == z)
        start = 0
        for i in range(1, len(xs) + 1):
            if i == len(xs) or xs[i] != xs[i - 1] + 1:
                zeilen.append([z, xs[start], [round(neu[x, z] * 100) for x in xs[start:i]]])
                start = i
    decken = []
    for n, s, hw in LOECHER:
        L = math.hypot(n[0] - s[0], n[1] - s[1])
        r = ((n[0] - s[0]) / L, (n[1] - s[1]) / L)
        w1 = hw + RAND + 4.0
        nw, nl = round(2 * w1), round(L / 1.25)
        P = []
        for j in range(nl + 1):
            for i in range(nw + 1):
                w = -w1 + 2 * w1 * i / nw
                # Portallinie: Punkt mit Querabstand w auf der Geraden durch die Portalmitte
                def auf(p):
                    q = (-r[1], r[0])
                    c = w / (PORTAL[0] * q[0] + PORTAL[1] * q[1])
                    return p[0] + PORTAL[0] * c, p[1] + PORTAL[1] * c
                a, b = auf(s), auf(n)
                x = a[0] + (b[0] - a[0]) * j / nl
                z = a[1] + (b[1] - a[1]) * j / nl
                y = d.soll(x, z)
                P += [round(x * 100), round((y if y is not None else d.krone(x)) * 100), round(z * 100)]
        decken.append([nl + 1, nw + 1, P])
    aus = {"v": 1, "krone": KRONE, "gelaende": zeilen, "decken": decken}
    ziel = os.path.join(HIER, "..", "godot", "assets", "bruecken", "bahndamm.json")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    json.dump(aus, open(ziel, "w"), separators=(",", ":"))
    print("Zellen", len(neu), "Höhe bis", round(max(neu.values()), 2), "größte Auffüllung", round(max(y - d.h(x + .5, z + .5) for (x, z), y in neu.items()), 1),
          "Zeilenstücke", len(zeilen), "Bytes", os.path.getsize(ziel))
    print("Südkante", [(round(s), round(e, 1)) for s, e in d.kante[::12]])
    return d, neu


if __name__ == "__main__":
    main()
