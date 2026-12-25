#!/usr/bin/env python3
"""Kurze Brücken über einer Kachelgrenze: Deck und Anschlusshöhen für die Nachbarkachel ablegen.

Die Kartendaten führen jedes Deck nur in einer Kachel. short_decks.gd lässt die Straße aber aus dem Gelände der jeweiligen Kachel
durchlaufen, die Nachbarkachel muss das Deck also auch kennen. Beide Seiten brauchen außerdem dieselben Anschlusshöhen an beiden
Enden, sonst entstünde an der Grenze eine Stufe.

Die Meixstraße an der Grenze 420_5652/420_5650 fehlt mit Absicht: Ihre Überfahrt ist 27,6 m lang und damit keine kurze Brücke.

Aufruf: python3 tools/randdecks.py <Ordner data/tiles>      schreibt godot/assets/bruecken/randdecks.json
"""
import json, math, os, struct, sys

DECKS = [("DESNATPU10001Paq", "416_5650", "418_5650"),        # Zufahrt an der Bahnhofstraße
         ("DESNATP14u0001fN", "424_5654", "426_5654")]        # Pirnaer Straße am Teichdamm
FUSS = {"footway", "path", "pedestrian", "cycleway", "steps", "track"}
DIP, JOIN = 0.12, 0.45                                         # wie in short_decks.gd


class Gelaende:
    def __init__(self, ordner, kacheln):
        self.f = {}
        for k in kacheln:
            e, n = map(int, k.split("_"))
            self.f[k] = (e * 1000 - 411000, 5656200 - (n * 1000 + 2000), open(os.path.join(ordner, k, "terrain.f32"), "rb"))

    def punkt(self, c, r):                                     # Rasterpunkt c + 0,5 / r + 0,5
        for x0, z0, f in self.f.values():
            if x0 <= c < x0 + 2000 and z0 <= r < z0 + 2000:
                f.seek(((r - z0) * 2000 + c - x0) * 4)
                return struct.unpack("f", f.read(4))[0]
        return None

    def hoehe(self, x, z):
        c, r = math.floor(x - .5), math.floor(z - .5)
        fx, fz = x - .5 - c, z - .5 - r
        a = [self.punkt(c + i, r + j) for j in (0, 1) for i in (0, 1)]
        if None in a:
            return None
        return (a[0] * (1 - fx) + a[1] * fx) * (1 - fz) + (a[2] * (1 - fx) + a[3] * fx) * fz


def flaeche(t, x, z):
    for i in range(0, len(t), 9):
        ax, ay, az, bx, by, bz, cx, cy, cz = t[i:i + 9]
        f = (bx - ax) * (cz - az) - (bz - az) * (cx - ax)
        if abs(f) < 1e-7:
            continue
        s = ((x - ax) * (cz - az) - (z - az) * (cx - ax)) / f
        u = ((bx - ax) * (z - az) - (bz - az) * (x - ax)) / f
        if s >= -1e-4 and u >= -1e-4 and s + u <= 1.0002:
            return ay + (by - ay) * s + (cy - ay) * u
    return None


def main(ordner):
    res = []
    for id_, eigen, nachbar in DECKS:
        karten = {k: json.load(open(os.path.join(ordner, k, "city.json"))) for k in (eigen, nachbar)}
        g = Gelaende(ordner, (eigen, nachbar))
        bm = next(b for b in karten[eigen]["bridge_meshes"] if b["id"] == id_)
        hub = float(bm.get("walk_raise", .15))
        t = list(bm["top"])
        for i in range(0, len(bm.get("top_walk") or []), 3):
            p = bm["top_walk"][i:i + 3]
            t += [p[0], p[1] - hub, p[2]]
        rand = []
        for c in karten.values():
            for w in c["roads"]:
                if w["cls"] in FUSS:
                    continue
                for a, b in zip(w["pts"], w["pts"][1:]):
                    l = math.dist(a[:2], b[:2])
                    if l < .05:
                        continue
                    d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
                    n = max(int(l * 2), 1)
                    auf = []
                    for j in range(n + 1):
                        x, z = a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n
                        y = flaeche(t, x, z)
                        if y is not None and abs(y - (a[2] + (b[2] - a[2]) * j / n)) < .8:
                            auf.append((x, z))
                    if len(auf) < 2:
                        continue
                    hw = w["width"] * .4
                    for (px, pz), s in ((auf[0], -1), (auf[-1], 1)):
                        ox, oz = d[0] * s, d[1] * s
                        for q in (-hw, 0, hw):
                            x, z, y, o = px - d[1] * q, pz + d[0] * q, None, 0
                            while o < 4:
                                v = flaeche(t, x, z)
                                if v is None:
                                    break
                                y, x, z, o = v, x + ox * .25, z + oz * .25, o + .25
                            if y is None or o >= 4:
                                continue
                            dy = None
                            for k in range(4):
                                h = g.hoehe(x + ox * (1.75 + k), z + oz * (1.75 + k))
                                if h is None:
                                    break
                                dy = h - y
                                if abs(dy + DIP) > .02:
                                    break
                            if dy is not None and abs(dy) < JOIN:
                                rand.append([round(x, 2), round(z, 2), round(dy, 3)])
        # Straßen der jeweils anderen Kachel: Ohne sie fehlte der Nachbarkachel die Achse, wenn nur der Deckrand hinüberragt
        x0, x1, z0, z1 = min(t[0::3]) - 12, max(t[0::3]) + 12, min(t[2::3]) - 12, max(t[2::3]) + 12
        wege = {}
        for k, c in karten.items():
            wege[k] = []
            for w in c["roads"]:
                if w["cls"] in FUSS:
                    continue
                p = w["pts"]
                nah = [i for i in range(len(p) - 1) if max(p[i][0], p[i + 1][0]) > x0 and min(p[i][0], p[i + 1][0]) < x1
                       and max(p[i][1], p[i + 1][1]) > z0 and min(p[i][1], p[i + 1][1]) < z1]
                if nah:
                    wege[k].append({**{a: w[a] for a in ("id", "name", "cls", "width", "bridge")}, "pts": p[nah[0]:nah[-1] + 2]})
        kopie = {k: [round(v, 3) for v in bm[k]] for k in ("top", "top_walk") if bm.get(k)}
        kopie.update(id=id_, walk_raise=hub)
        res.append({"id": id_, "kachel": eigen, "nachbar": nachbar, "deck": kopie, "rand": rand, "wege": wege})
        print(id_, eigen, nachbar, "Dreiecke", len(t) // 9, "Anschluss", len(rand), "Straßen", {k: len(v) for k, v in wege.items()})
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "assets", "bruecken", "randdecks.json")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    json.dump({"v": 1, "decks": res}, open(ziel, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
