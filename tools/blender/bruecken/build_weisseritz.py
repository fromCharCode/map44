"""Zwei Straßenbrücken über die Weißeritz in Dresden: Löbtauer Straße (schief, zwei Felder) und Fröbelstraße (ein Feld).

Fahrbahnen, Gleise, Borde und Gehwege bleiben aus der Kartendatei, neu sind Kappen, Geländer, Überbau, Pfeiler und
Widerlager. Die Löbtauer Straße folgt dem Foto vom 22.3.2008 und den Mauerlinien aus OpenStreetMap. Von der Fröbelstraße gibt
es nur eine Teilansicht und Luftbilder: Dort ist alles unter der Fahrbahn angenommen. Belege in docs/bruecken_stadt.md.

Aufruf: blender -b -P build_weisseritz.py -- <ausgabe.glb> loebtauer|froebel [--schnell]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abschnitte
import bemalung as bm
import kit
import balken as bk
from kit import Kit, Line, V, unit, C_SIDE, C_SOFFIT, C_KAPPE, S_RAIL

OUT = kit.args()[0] if kit.args() else "loebtauer_strasse.glb"
FROEBEL = "froebel" in kit.args()
up = V(0, 0, 1)
if FROEBEL:
    ORIGIN, AXIS = (-1839.0, -71.5), (0.931, -0.366)
    WALK, SCHIEF = 5.85, 0.0
    TS, TN = Line([(-20, 21.18), (22, 22.10)]), Line([(-20, -20.80), (-14, -20.70), (22, -20.67)])
    ENDEN = {-1: (-18.5, 18.5), 1: (-18.5, 18.5)}
    CW, CO, PF = -15.6, 15.6, ()                           # Vorderkanten der Widerlager auf der Achse, Pfeiler
    FUSS = lambda c, t: 3.2                                # Bankett vor den Widerlagern
    ANSICHT, FELD_L = .70, 2.5
    # Schutzplanken an beiden Fahrbahnrändern: Rückseite t, Richtung zur Fahrbahn, Station von, bis, Länge der abgesenkten Enden.
    # Dazu ein Geländer zwischen Fahrbahn und Gleis: t, von, bis. Lage aus den Luftbildern 2018, 2021 und 2026
    PLANKEN = [(14.62, -1, -17.0, 19.0, 3.3, 4.7), (-7.22, 1, -18.0, 20.5, 3.3, 3.5)]
    INNEN = (-8.15, -15.3, 17.0)
else:
    ORIGIN, AXIS = (-1701.0, 544.0), (0.622, -0.783)
    WALK, SCHIEF = 6.48, -.82                              # Mauern und Pfeiler laufen mit dem Fluss: s = c - 0,82 t
    TS = Line([(-40, 8.09), (-10, 8.07), (0, 8.20), (12, 8.36), (14, 8.47), (22, 9.09), (30, 9.37)])
    TN = Line([(-40, -9.41), (-16, -9.44), (0, -9.30), (12, -9.14), (16, -8.92), (24, -8.30), (30, -8.13), (36, -8.10)])
    ENDEN = {-1: (-19.5, 34.0), 1: (-33.0, 20.5)}
    CW, CO, PF = -24.9, 25.3, (-.3,)
    FUSS = lambda c, t: 1.8 if c > 0 else 4.2
    ANSICHT, FELD_L = .85, 2.4
    PLANKEN, INNEN = [], None
KT = WALK + .17                                            # Oberkante der Kappe
KU = KT - ANSICHT
edge = lambda sg, s: TN(s) if sg < 0 else TS(s)
rand = lambda sg, c: _schnitt(sg, c)

k = Kit(100.0)
kol = Kit(100000.0)
qk = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)


def _schnitt(sg, c):
    """t der Deckkante auf der Linie s = c + SCHIEF * t"""
    t = 9.0 * sg
    for _ in range(12):
        t = edge(sg, c + SCHIEF * t)
    return t


def ort(c, t, y):
    return V(c + SCHIEF * t, t, y)


def tiefe(c):
    """Höhe des Überbaus unter Gehweg: über den Stützungen gevoutet (Foto), an der Fröbelstraße gleich hoch"""
    if FROEBEL:
        return 1.55
    d = min(abs(c - x) for x in (CW, *PF, CO))
    return 1.05 + .90 * max(1 - d / 9.5, 0.0) ** 2


def kappe(sg):
    a, b = ENDEN[sg]
    st = bk.stations(a, b, 4.0, (12.0, 14.0, 16.0, 22.0))
    prof = [(-.44, WALK - .02), (-.42, KT - .02), (-.40, KT), (-.02, KT + .01), (0, KT - .01), (0, KU), (-.05, KU - .02), (-.30, KU - .02), (-.30, KU + .10)]
    k.sweep("kappe_hell", [[V(s, edge(sg, s) + sg * x, y) for x, y in prof] for s in st], C_SIDE, closed=False, u=st, flip=sg, top=[KT] * len(st),
            kinds=[C_KAPPE, C_KAPPE, C_KAPPE, C_KAPPE, C_SIDE, C_SIDE, C_SOFFIT, C_SIDE])
    for s, e in ((a, -1), (b, 1)):
        k.poly("kappe_hell", [V(s, edge(sg, s) + sg * x, y) for x, y in prof[:7]], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=KT)
    if not k.grob:                                         # Scheinfugen der Kappe
        for s in np.arange(a + 5.0, b - 2.0, 5.0):
            q = [V(s + d, edge(sg, s) + sg * .003, y) for d, y in ((-.006, KU), (.006, KU), (.006, KT - .01), (-.006, KT - .01))]
            k.quad("fuge", *q, V(0, sg, 0), kind=C_SIDE)
    for s0, s1 in zip(st[:-1], st[1:]):
        p, q = (s0, edge(sg, s0) - sg * .06), (s1, edge(sg, s1) - sg * .06)
        qk(V(*p, KU), V(*q, KU), V(*q, KT + 1.2), V(*p, KT + 1.2))


def ueberbau():
    """Platte von Widerlager zu Widerlager, Stationen gleichlaufend mit dem Fluss"""
    st = bk.stations(CW - .9, CO + .9, 1.6, PF)
    kr = 1.3 if FROEBEL else 1.9                           # Auskragung der Kappe über die Platte
    Q = {}
    for c in st:
        a, b, y = rand(-1, c), rand(1, c), WALK - tiefe(c)
        Q[c] = [(a + .28, KU + .02), (a + kr, WALK - .82), (a + kr + .35, y), (b - kr - .35, y), (b - kr, WALK - .82), (b - .28, KU + .02)]
    m = "beton_platte"
    k.sweep(m, [[ort(c, *p) for p in Q[c]] for c in st], C_SIDE, closed=False, u=st, flip=-1, top=[WALK] * len(st), kinds=[C_SOFFIT, C_SIDE, C_SOFFIT, C_SIDE, C_SOFFIT])
    for c0, c1 in zip(st[:-1], st[1:]):
        p, q = Q[c0], Q[c1]
        for i in range(5):
            qk(ort(c0, *p[i]), ort(c1, *q[i]), ort(c1, *q[i + 1]), ort(c0, *p[i + 1]))
    if FROEBEL:                                            # Plattenbalken: Stege unter der Platte
        n = 13
        for i in range(n):
            f = (i + .5) / n
            t = [Q[c][2][0] + (Q[c][3][0] - Q[c][2][0]) * f for c in st]
            y = WALK - tiefe(0)
            k.sweep("beton_balken", [[ort(c, w - .34, y + .02), ort(c, w - .27, y - .50), ort(c, w + .27, y - .50), ort(c, w + .34, y + .02)] for c, w in zip(st, t)],
                    C_SIDE, closed=False, u=st, flip=-1, top=[y] * len(st), kinds=[C_SIDE, C_SOFFIT, C_SIDE])


def widerlager(c, e):
    """Wand parallel zum Fluss, e zeigt zur Öffnung; endet unter den Kappen in kurzen Rückläufen"""
    a, b = rand(-1, c) + .5, rand(1, c) - .5
    n = unit(V(e, -SCHIEF * e, 0))
    y1 = WALK - tiefe(c) - (.50 if FROEBEL else 0) + .06
    ts = np.linspace(a, b, 9)
    m = "flussmauer"
    for t0, t1 in zip(ts[:-1], ts[1:]):
        y0 = min(FUSS(c, t0), FUSS(c, t1)) - 2.6
        L = math.hypot(1, SCHIEF)
        k.quad(m, ort(c, t0, y0), ort(c, t1, y0), ort(c, t1, y1), ort(c, t0, y1), n, [(t0 * L, y0), (t1 * L, y0), (t1 * L, y1), (t0 * L, y1)], kind=C_SIDE, top=y1, base=FUSS(c, t0))
        qk(ort(c, t0, y0), ort(c, t1, y0), ort(c, t1, y1), ort(c, t0, y1))
    for sg, t in ((-1, a), (1, b)):                        # Rückläufe unter der Kappe, dort endet der Damm
        y0 = FUSS(c, t) - 2.6
        s0 = c + SCHIEF * t
        s1 = ENDEN[sg][0 if e > 0 else 1]
        if (s0 - s1) * e < .4:
            continue
        q = [V(s0, t, y0), V(s1, edge(sg, s1) - sg * .5, y0), V(s1, edge(sg, s1) - sg * .5, KU + .08), V(s0, t, KU + .08)]
        k.quad(m, *q, V(0, sg, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, top=KU, base=FUSS(c, t))
        qk(*q)


def pfeiler(c):
    """Wandpfeiler in Flussrichtung, 0,9 m dick, das Kopfende steht stromauf vor der Kappe und trägt dort den Fahrleitungsmast"""
    a, b = rand(-1, c) - .5, rand(1, c) + 1.0
    d = unit(V(SCHIEF, 1, 0))                              # stromauf
    q = V(d[1], -d[0], 0)
    w, y0, y1 = .45, -.6, WALK - tiefe(c) + .05
    A, B = ort(c, a, 0), ort(c, b, 0)
    # Grundriss: stromauf zugespitzt mit stumpfer Nase, stromab gerade
    P = [A - q * w, B - q * w - d * .9, B - q * .16, B + q * .16, B + q * w - d * .9, A + q * w]
    n = len(P)
    u = 0.0
    for i in range(n):
        p, r = P[i], P[(i + 1) % n]
        L = float(np.linalg.norm(r - p))
        nn = unit(np.cross(r - p, up))
        nn = nn if float(nn @ ((p + r) / 2 - (A + B) / 2)) > 0 else -nn
        m = max(int(L / 5.0), 1)
        for j in range(m):
            x, z = p + (r - p) * j / m, p + (r - p) * (j + 1) / m
            k.quad("kappe_hell", x + up * y0, z + up * y0, z + up * y1, x + up * y1, nn, [(u + L * j / m, y0), (u + L * (j + 1) / m, y0), (u + L * (j + 1) / m, y1), (u + L * j / m, y1)], kind=C_SIDE, top=y1, base=1.9)
        qk(p + up * y0, r + up * y0, r + up * y1, p + up * y1)
        u += L
    for i in range(1, n - 1):
        k.tri("kappe_hell", (P[0] + up * y1, P[i] + up * y1, P[i + 1] + up * y1), [up] * 3, [(float(x @ d), float(x @ q)) for x in (P[0], P[i], P[i + 1])], kind=C_KAPPE)


def schutzplanke(t, sg, a, b, ra, rb, H=.75, L=4 / 3):
    """Schutzplanke auf dem Gehweg, Pfosten alle 1,33 m (im Luftbild gezählt). An den Enden läuft der Holm bis auf den Belag hinab"""
    m = "planke"
    w = [(-.155, .0), (-.135, .018), (-.10, .075), (-.055, .082), (-.02, .018), (.02, .018), (.055, .082), (.10, .075), (.135, .018), (.155, .0)]
    oben = lambda s: WALK + .14 + (H - .14) * min(1.0, (s - a) / ra, (b - s) / rb)
    st = [a, a + ra, *np.arange(a + ra + 4.0, b - rb - 1.0, 4.0), b - rb, b]
    for back in (0, 1):
        k.sweep(m, [[V(s, t + sg * (.10 - back * .004 + d), max(oben(s) - .155 + y, WALK - .02)) for y, d in w] for s in st], S_RAIL, closed=False, u=[float(s) for s in st], flip=sg * (1 if back else -1))
    for s0, s1 in zip(st[:-1], st[1:]):
        qk(V(s0, t + sg * .14, WALK - .1), V(s1, t + sg * .14, WALK - .1), V(s1, t + sg * .14, oben(s1)), V(s0, t + sg * .14, oben(s0)))
    if k.grob:
        return
    n = int((b - a) / L)
    for i in range(n + 1):
        s = a + .3 + (b - a - .6) * i / n
        y = oben(s) - .06
        if y - WALK < .22:
            continue
        k.box(m, V(s, t - sg * .055, (WALK - .15 + y) / 2), V(0, 0, (y - WALK + .15) / 2), V(.05, 0, 0), V(0, .045, 0), S_RAIL)
        k.box(m, V(s, t + sg * .045, y - .07), V(.05, 0, 0), V(0, .055, 0), V(0, 0, .006), S_RAIL)


def gelaender(L, H=1.15, n=20):
    """Stabgeländer mit zwei Holmen: Der obere liegt 14 cm über dem Holm der Füllstäbe (Foto 2008)"""
    r = Kit(1000.0)
    m, f = "gelaender", .20
    r.box(m, V(L / 2, f, H - .02), V(L / 2, 0, 0), V(0, .03, 0), V(0, 0, .02), S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, f, H - .16), V(L / 2, 0, 0), V(0, .018, 0), V(0, 0, .014), S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, f, .12), V(L / 2, 0, 0), V(0, .018, 0), V(0, 0, .014), S_RAIL, caps=(False, False))
    r.box(m, V(0, f, (H - .04) / 2), V(0, 0, (H - .04) / 2), V(.03, 0, 0), V(0, .03, 0), S_RAIL)
    r.box(m, V(0, f, .008), V(.08, 0, 0), V(0, .08, 0), V(0, 0, .008), S_RAIL)
    for i in range(1, n):
        r.box(m, V(i * L / n, f, (H - .04) / 2), V(0, 0, (H - .30) / 2), V(.006, 0, 0), V(0, .009, 0), S_RAIL, caps=(False, False))
    r.quad(m + "_fern", V(0, f, .10), V(L, f, .10), V(L, f, H), V(0, f, H), V(0, -1, 0), [(0, .10), (L, .10), (L, H), (0, H)])
    return r


MATS = {"planke": ("#9da2a4", .45, .6), "kappe_hell": ("#b1ab9e", .9, 0), "beton_platte": ("#968f82", .9, 0), "beton_balken": ("#a29b8d", .9, 0), "flussmauer": ("#978a78", .95, 0), "fuge": ("#6b665d", .9, 0),
        "gelaender": ("#4a4d4e", .5, .4), "gelaender_fern": ("#4a4d4e", .5, .4), **bm.MATS, "kollision": ("#ff00ff", 1, 0)}


def parts():
    for sg in (-1, 1):
        kappe(sg)
    ueberbau()
    widerlager(CW, 1)
    widerlager(CO, -1)
    for c in PF:
        pfeiler(c)
    for p in PLANKEN:
        schutzplanke(*p)


def main():
    kit.reset()
    parts()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    abschnitte.schneide(k)
    if not fast:
        k.split(("flussmauer", "beton_platte"), 4.0)
        k.bake_ao(rays=20, reach=5.0, late=bm.LAGEN)
    k.build(MATS)
    if not fast:
        k.fern(__file__, MATS, lambda g: abschnitte.schneide(g["k"]), reach=5.0, late=bm.LAGEN)
    feld = [[p[0], p[1], p[2], round(KT, 3), p[4], p[5], round(KT, 3)] for sg in (-1, 1) for p in bk.places(FELD_L, ENDEN[sg][0] + .3, ENDEN[sg][1] - .3, edge, lambda s: 0.0, sides=(sg,))]
    if INNEN:
        w, a, b = INNEN
        feld += [[p[0], p[1], p[2], round(WALK + .01, 3), p[4], p[5], round(WALK + .01, 3)] for p in bk.places(FELD_L, a, b, lambda sg, s: w, lambda s: 0.0, sides=(-1,))]
    r = gelaender(FELD_L)
    if not fast:
        r.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
    r.build(MATS, "FELD_")
    kol.build(MATS, "KOL_")
    kit.export(OUT)
    print("Geländer", r.tris(), "x", len(feld))
    json.dump({"x": ORIGIN[0], "z": ORIGIN[1], "yaw_deg": math.degrees(math.atan2(-AXIS[0], -AXIS[1])), "feld": feld}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    print("fertig", OUT, os.path.getsize(OUT) // 1024, "kB")


if __name__ == "__main__":
    main()
