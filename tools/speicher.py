#!/usr/bin/env python3
"""Erlweinspeicher (Hotel an der Devrientstraße): Baukörper aus Messwerten statt des einfachen Walmdachs der Vermessung.

Das LoD2-Modell kennt nur einen Klotz mit Walmdach. Das Oberflächenmodell (DOM1) und Bilder zeigen fünf Giebeltürme je Längsseite,
je einen an den Schmalseiten, dazwischen einen Rücksprung über dem fünften Geschoss, ein geknicktes Hauptdach und zwei Lüftungstürme.
Alle Maße unten sind im DOM1 abgelesen (Meter, Höhen über dem Kartennull). Ausgabe: tools/dom_fertig.json und die Kachel im Projekt;
dom_blocks.py übernimmt den Inhalt bei jedem neuen Bau.

Aufruf: python3 speicher.py <Kartenordner tiles>
"""
import json
import math
import os
import sys

KEY, GID = "410_5656", "DESNATPU1000Fu1U"
STRIP, SET = 17.6, 1.0                 # Traufe der Randstreifen zwischen den Türmen, Tiefe des Rücksprungs
EAVE, KNEE, KNEE_Z = 21.3, 3.3, 28.0   # Traufe des Hauptdachs, Knick (Abstand vom Rand, Höhe)
RIDGE, HIP = 38.2, 12.5                # Firsthöhe, Abstand der Firstenden von den Schmalseiten
OUT, CLIP = 0.25, 1.3                  # Vorsprung der Türme, halbe Breite des Krüppelwalms
SIDE = dict(step=12.8, half=4.7, eave=29.8, ridge=33.9)
END = dict(half=6.0, eave=29.7, ridge=34.8)
VENTS, VENT_Z = [19.0, 59.0], (36.4, 39.8, 41.3)


def store(key, gid, gone, parts):
    """Trägt den Baukörper in tools/dom_fertig.json ein (Quelle für dom_blocks.py) und gleich auch in die Kachel im Projekt"""
    here = os.path.dirname(os.path.abspath(__file__))
    ready = os.path.join(here, "dom_fertig.json")
    tile = os.path.join(here, "..", "godot", "assets", "models", "facade", "dom_blocks", key + ".json")

    def put(d):
        d["weg"] = [i for i in d.get("weg", []) if i != gid and not i.startswith(gid + "_")] + gone
        d["teile"] = [b for b in d.get("teile", []) if b["gid"] != gid] + parts
        return d

    def save(path, data):
        with open(path + ".neu", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(path + ".neu", path)
    d = json.load(open(ready, encoding="utf-8")) if os.path.exists(ready) else {}
    save(ready, dict(d, **{key: put(d.get(key, {}))}))
    save(tile, put(json.load(open(tile, encoding="utf-8")) if os.path.exists(tile) else {}))


def main():
    src = json.load(open(os.path.join(sys.argv[1], KEY, "city.json"), encoding="utf-8"))
    old = [b for b in src["buildings"] if b["gid"] == GID]
    base = old[0]
    c = [tuple(q) for q in base["rings"][0]]
    n = max(range(4), key=lambda i: math.dist(c[i], c[(i + 1) % 4]))
    o, a, d = c[n], c[(n + 1) % 4], c[(n - 1) % 4]
    ln, wd = math.dist(o, a), math.dist(o, d)
    u = ((a[0] - o[0]) / ln, (a[1] - o[1]) / ln)
    v = ((d[0] - o[0]) / wd, (d[1] - o[1]) / wd)
    ref = base["ref"]
    parts = []

    def at(s, t, z=None):
        x, y = o[0] + u[0] * s + v[0] * t, o[1] + u[1] * s + v[1] * t
        return (round(x, 2), round(y, 2)) if z is None else (round(x, 2), round(z - ref, 2), round(y, 2))

    def roof(*polys):
        """Dachflächen als Dreiecke, Umlaufsinn wie in den Kartendaten"""
        out = []
        for p in polys:
            for i in range(1, len(p) - 1):
                q = [at(*p[0]), at(*p[i]), at(*p[i + 1])]
                if (q[1][0] - q[0][0]) * (q[2][2] - q[0][2]) - (q[1][2] - q[0][2]) * (q[2][0] - q[0][0]) < 0:
                    q[1], q[2] = q[2], q[1]
                out += [w for k in q for w in k]
        return out

    def upright(poly, ds, dt):
        """Senkrechte Flächen über der Traufe; ds, dt zeigen nach außen"""
        nx, nz = u[0] * ds + v[0] * dt, u[1] * ds + v[1] * dt
        out = []
        for i in range(1, len(poly) - 1):
            p, q, r = at(*poly[0]), at(*poly[i]), at(*poly[i + 1])
            e, f = [q[k] - p[k] for k in range(3)], [r[k] - p[k] for k in range(3)]
            if (e[1] * f[2] - e[2] * f[1]) * nx + (e[0] * f[1] - e[1] * f[0]) * nz < 0:
                q, r = r, q
            out += [round(nx, 3), round(nz, 3), *p, *q, *r]
        return out

    def add(ring, z, tiles, walls=(), nr=None, **more):
        pts = [at(*q) for q in ring]
        b = dict(base, id=f"{GID}_{900 + len(parts) if nr is None else nr}", rings=[[list(q) for q in pts]], eave=round(z - ref, 2),
                 roof=tiles, gables=list(walls), pw=[], rinfo=None, top=[], hn="", levels=max(1, round((z - ref) / 3.2)),
                 pos=[round(sum(q[k] for q in pts) / len(pts), 2) for k in (0, 1)])
        b.update(more)
        parts.append(b)

    # Hauptkörper: zurückgesetzt, Dach mit steilem unteren und flachem oberen Teil
    mid = wd / 2
    r0 = [(SET, SET), (ln - SET, SET), (ln - SET, wd - SET), (SET, wd - SET)]
    r1 = [(KNEE, KNEE), (ln - KNEE, KNEE), (ln - KNEE, wd - KNEE), (KNEE, wd - KNEE)]
    e0, e1 = (HIP, mid, RIDGE), (ln - HIP, mid, RIDGE)
    faces = [[(*r0[i], EAVE), (*r0[(i + 1) % 4], EAVE), (*r1[(i + 1) % 4], KNEE_Z), (*r1[i], KNEE_Z)] for i in range(4)]
    k = [(*q, KNEE_Z) for q in r1]
    faces += [[k[0], k[1], e1, e0], [k[1], k[2], e1], [k[2], k[3], e0, e1], [k[3], k[0], e0]]
    # Die Fensterreihe des Rücksprungs liegt 1,3 m über dem Raster der Türme (Vergleich der Reihen im Bild der Schmalseite)
    add(r0, EAVE, roof(*faces), hn=base["hn"], rise=1.3)

    def tower(p, half, eave, ridge, slope, ds, dt):
        """Giebelturm; p(q, w) bildet Querlage und Abstand vom Rand auf die Karte ab, slope = Neigung des Hauptdachs dahinter"""
        def main_z(w):
            return EAVE + (KNEE_Z - EAVE) * (w - SET) / (KNEE - SET) if w < KNEE else KNEE_Z + (w - KNEE) * slope
        back = KNEE + (eave - KNEE_Z) / slope                  # hier taucht die Traufe ins Hauptdach
        deep = KNEE + (ridge - KNEE_Z) / slope                 # und hier der First
        cut = ridge - CLIP * (ridge - eave) / half
        tiles, walls = [], []
        for sg in (-1, 1):
            tiles += roof([(*p(sg * half, -OUT), eave), (*p(sg * half, back), eave), (*p(0, deep), ridge), (*p(0, CLIP - OUT), ridge), (*p(sg * CLIP, -OUT), cut)])
            q0, q1 = p(0, 0), p(sg, 0)
            walls += upright([(*p(sg * half, SET), EAVE), (*p(sg * half, KNEE), main_z(KNEE)), (*p(sg * half, back), eave), (*p(sg * half, SET), eave)], q1[0] - q0[0], q1[1] - q0[1])
        tiles += roof([(*p(-CLIP, -OUT), cut), (*p(CLIP, -OUT), cut), (*p(0, CLIP - OUT), ridge)])
        walls = upright([(*p(-half, -OUT), eave), (*p(half, -OUT), eave), (*p(CLIP, -OUT), cut), (*p(-CLIP, -OUT), cut)], ds, dt) + walls
        add([p(-half, -OUT), p(half, -OUT), p(half, SET), p(-half, SET)], eave, tiles, walls)

    long_slope, end_slope = (RIDGE - KNEE_Z) / (mid - KNEE), (RIDGE - KNEE_Z) / (HIP - KNEE)
    mids = [ln / 2 + SIDE["step"] * i for i in range(-2, 3)]
    for m in mids:
        tower(lambda q, w, m=m: (m + q, w), SIDE["half"], SIDE["eave"], SIDE["ridge"], long_slope, 0, -1)
        tower(lambda q, w, m=m: (m + q, wd - w), SIDE["half"], SIDE["eave"], SIDE["ridge"], long_slope, 0, 1)
    tower(lambda q, w: (w, mid + q), END["half"], END["eave"], END["ridge"], end_slope, -1, 0)
    tower(lambda q, w: (ln - w, mid + q), END["half"], END["eave"], END["ridge"], end_slope, 1, 0)

    # Randstreifen zwischen den Türmen: fünf Geschosse, schmales Pultdach vor dem Rücksprung
    top = STRIP + 0.6
    for flip in (0, 1):
        t = (lambda w: wd - w) if flip else (lambda w: w)
        for m0, m1 in zip(mids, mids[1:]):
            s0, s1 = m0 + SIDE["half"], m1 - SIDE["half"]
            add([(s0, t(0)), (s1, t(0)), (s1, t(SET)), (s0, t(SET))], STRIP, roof([(s0, t(0), STRIP), (s1, t(0), STRIP), (s1, t(SET), top), (s0, t(SET), top)]))
        for back in (0, 1):
            s = (lambda w: ln - w) if back else (lambda w: w)
            far, up = mids[0] - SIDE["half"], mid - END["half"]
            add([(s(0), t(0)), (s(far), t(0)), (s(far), t(SET)), (s(SET), t(SET)), (s(SET), t(up)), (s(0), t(up))], STRIP,
                roof([(s(0), t(0), STRIP), (s(far), t(0), STRIP), (s(far), t(SET), top), (s(SET), t(SET), top)],
                     [(s(0), t(0), STRIP), (s(SET), t(SET), top), (s(SET), t(up), top), (s(0), t(up), STRIP)]))

    # Lüftungstürme auf dem First, dunkel verkleidet mit Zeltdach
    low, eave, tip = VENT_Z
    for i, s0 in enumerate(VENTS):
        q = [(s0 - 1.6, mid - 1.6), (s0 + 1.6, mid - 1.6), (s0 + 1.6, mid + 1.6), (s0 - 1.6, mid + 1.6)]
        zelt = [[(*q[j], eave), (*q[(j + 1) % 4], eave), (s0, mid, tip)] for j in range(4)]
        # eigene Bezugshöhe: die Dachhöhen zählen ab dem Fuß des Aufsatzes
        tri = roof(*zelt)
        for j in range(1, len(tri), 3):
            tri[j] = round(tri[j] + ref - low, 2)
        add(q, eave, tri, nr=960 + i, ref=low, base=low, stacked=True, eave=round(eave - low, 2), levels=1, name="")
    store(KEY, GID, [b["id"] for b in old], parts)
    print(f"{len(old)} Teil ersetzt durch {len(parts)}")


if __name__ == "__main__":
    main()
