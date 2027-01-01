"""Nacharbeit an den Fahrgasträumen von Bahn und Bus, ohne sie neu zu bauen: ändert nur Zahlen in den vorhandenen Puffern.

- Bahn: Haltestangen sind Acht- und Sechsecke mit flachen Seiten. Ihre Normalen zeigen danach von der Achse weg, die Stange wirkt rund.
- Bahn und Bus: Die einfachen Sitze bekommen eine Marke in UV.x. Der Shader lässt sie verschwinden, wenn scripts/fahrgaeste.gd die
  ausgearbeiteten Sitze (sitz.py) an ihre Stelle setzt. Bahn: Teilnummer + 0,75 statt + 0,5. Bus: -40, die Verkleidung trägt keine Textur.

Aufruf: python glaetten.py (mehrfach ohne Schaden). Nach jedem Neubau der Wagen wieder nötig.
"""
import json
import os
import struct

import numpy as np

MODELLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../godot/assets/models")
STOFF, SCHALE, STANGE, DUNKEL = 2, 3, 4, 6


class Glb:
    def __init__(self, pfad):
        self.pfad = pfad
        self.d = bytearray(open(pfad, "rb").read())
        n = struct.unpack("<I", self.d[12:16])[0]
        self.j = json.loads(self.d[20:20 + n])
        self.b = 28 + n

    def feld(self, a):
        """Sicht auf einen Puffer, Schreiben ändert die Datei"""
        a = self.j["accessors"][a]
        v = self.j["bufferViews"][a["bufferView"]]
        art = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        assert v.get("byteStride") in (None, np.dtype(art).itemsize * k)
        o = self.b + v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(self.d, art, a["count"] * k, o).reshape(-1, k)

    def flaechen(self, werkstoff):
        for n in self.j["nodes"]:
            if "mesh" in n:
                for p in self.j["meshes"][n["mesh"]]["primitives"]:
                    if self.j["materials"][p["material"]]["name"] == werkstoff:
                        q = p["attributes"]
                        yield n["name"], self.feld(q["POSITION"]), self.feld(q["NORMAL"]), self.feld(q["TEXCOORD_0"]), self.feld(p["indices"]).ravel(), q["TEXCOORD_0"]

    def grenzen(self, akz, feld):
        """min und max des Felds nachführen, falls angegeben"""
        a = self.j["accessors"][akz]
        if "min" in a:
            a["min"], a["max"] = feld.min(0).tolist(), feld.max(0).tolist()

    def sichern(self):
        open(self.pfad, "wb").write(self.d)


def koerper(P, I):
    """Zusammenhängende Teile: gleiche Lage gilt als ein Punkt"""
    _, k = np.unique(np.round(P * 5000).astype(np.int64), axis=0, return_inverse=True)
    k = k.ravel()
    vor = np.arange(k.max() + 1)

    def wurzel(a):
        while vor[a] != a:
            vor[a] = vor[vor[a]]
            a = vor[a]
        return a
    for a, b, c in I.reshape(-1, 3):
        r = wurzel(k[a])
        vor[wurzel(k[b])] = r
        vor[wurzel(k[c])] = wurzel(r)
    w = np.array([wurzel(x) for x in k])
    reihe = np.argsort(w, kind="stable")
    return np.split(reihe, np.nonzero(np.diff(w[reihe]))[0] + 1)


def bahn(datei):
    g = Glb(os.path.join(MODELLE, "props", datei))
    sitze = stangen = 0
    for _name, P, N, U, I, _ in g.flaechen("TramInner"):
        for k in koerper(P, I):
            teil = np.floor(U[k, 0]).astype(int)
            X = P[k]
            if STOFF in teil and SCHALE in teil and np.ptp(X[:, 1]) > 0.5:
                U[k, 0] = teil + 0.75
                sitze += 1
                continue
            if not np.all((teil == STANGE) | (teil == DUNKEL)):
                continue
            ecken = np.unique(np.round(X, 4), axis=0)
            if len(ecken) not in (12, 16):
                continue
            m = ecken.mean(0)
            achse = np.linalg.svd(ecken - m)[2][0]
            ab = ecken - m
            r = np.linalg.norm(ab - np.outer(ab @ achse, achse), axis=1)
            if np.ptp(r) > 0.001 or r.max() > 0.03:
                continue
            ab = X - m
            quer = ab - np.outer(ab @ achse, achse)
            seite = np.abs(N[k] @ achse) < 0.5
            N[k[seite]] = (quer / np.linalg.norm(quer, axis=1, keepdims=True))[seite]
            stangen += 1
            if len(ecken) == 12 and abs(achse[0]) > 0.99 and np.ptp(X[:, 0]) < 0.21 and np.all(teil == STANGE):
                U[k, 0] = STANGE + 0.75                       # Griff an der Lehne, der neue Sitz bringt seinen eigenen mit
    g.sichern()
    print("%-22s %3d Sitze markiert, %3d Stangen geglättet" % (datei, sitze, stangen))


def bus(datei):
    g = Glb(os.path.join(MODELLE, "cars", datei))
    for name, P, _N, U, I, _ in g.flaechen("Interior"):
        n = 0
        for k in koerper(P, I):
            q = np.ptp(P[k], axis=0)
            if 0.50 < q[1] < 0.60 and 0.42 < q[0] < 0.56 and 0.10 < q[2] < 0.20:
                U[k, 0] = -40.0
                n += 1
        assert np.sum(U[:, 0] < -30) < 40 * n
        print("%-22s %-15s %3d Lehnen markiert" % (datei, name, n))
    for name, P, _N, _U, I, _ in g.flaechen("InteriorSeat"):
        mitte = [(P[k].min(0) + P[k].max(0)) / 2 for k in koerper(P, I) if np.ptp(P[k][:, 1]) < 0.1]
        print("   Sitzkissen:", " ".join("(%.2f %.2f %.3f)" % (m[0], m[1] + 0.035, m[2]) for m in sorted(mitte, key=lambda m: (round(m[2], 2), m[0]))))
    g.sichern()


if __name__ == "__main__":
    for d in ("tram_sections.glb", "tram_dxdd.glb"):
        bahn(d)
    for d in ("bus_solo.glb", "bus_articulated.glb"):
        bus(d)
