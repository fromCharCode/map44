"""Weißeritzbrücke Hamburger Straße in Dresden-Cotta: Stahlträger mit Betonplatte zwischen den Ufermauern der Flutrinne.

Fahrbahnen, Gleise, Borde und Gehwege bleiben aus der Kartendatei, neu sind Kappen, Geländer, Träger, Widerlager und die
Ufermauern beiderseits. Lage und Höhen der Nordseite aus dem Foto vom 2.5.2025 mit zurückgerechneter Kamera, die Südseite
ist angenommen. Belege in docs/bruecken_stadt.md.

Aufruf: blender -b -P build_hamburger.py -- <ausgabe.glb> [--schnell]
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
from kit import Kit, Line, V, unit, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RAIL

OUT = kit.args()[0] if kit.args() else "hamburger.glb"
ORIGIN, AXIS = (-2972.0, -1333.5), (0.984, 0.178)
up = V(0, 0, 1)
WALK, SOHLE, OBEN = -0.54, -6.6, -4.8       # Gehweg der Kartendatei, Sohle unter der Brücke und oberhalb der Fallstufe
KT, KU = WALK + .17, -0.95                  # Kappe: Oberkante und Unterkante der Ansicht
SLAB, GU = -0.98, -2.0                      # Unterkante der Platte und der Träger
BANK = -3.7                                 # Oberkante der keilförmigen Bank am Ostufer
TN = lambda s: -15.46 + 0.0145 * s
TS = lambda s: 15.72 - 0.0155 * s
W = lambda t: -13.5 + 0.42 * t               # Vorderkanten der Ufermauern
E = lambda t: 15.0 + 0.42 * t
KEIL = lambda t: 2.4 + 0.626 * (t + 15.0)    # Westkante der Bank, läuft bei t = 15,5 auf die Ostmauer zu
ENDEN = {-1: (-26.0, 18.0), 1: (-16.0, 28.0)}
TOPW = Line([(-30, -1.72), (-24, -1.25), (-18.5, -.70), (16, -.62), (30, -.62)])
TOPE = Line([(-30, -.55), (30, -.45)])
edge = lambda sg, s: TN(s) if sg < 0 else TS(s)
T = [-14.55 + 29.2 * i / 12 for i in range(13)]        # Trägerachsen

k = Kit(100.0)
kol = Kit(100000.0)
qk = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)


def kappe(sg):
    a, b = ENDEN[sg]
    st = bk.stations(a, b, 6.0)
    prof = [(-.44, WALK - .02), (-.42, KT - .02), (-.40, KT), (-.02, KT + .01), (0, KT - .01), (0, KU), (-.05, KU - .02), (-.26, KU - .02), (-.26, KU + .05)]
    secs = [[V(s, edge(sg, s) + sg * x, y) for x, y in prof] for s in st]
    k.sweep("kappe_hell", secs, C_SIDE, closed=False, u=st, flip=sg, top=[KT] * len(st), kinds=[C_KAPPE, C_KAPPE, C_KAPPE, C_KAPPE, C_SIDE, C_SIDE, C_SOFFIT, C_SIDE])
    for s, e in ((a, -1), (b, 1)):
        k.poly("kappe_hell", [V(s, edge(sg, s) + sg * x, y) for x, y in prof[:7]], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=KT)
    for s0, s1 in zip(st[:-1], st[1:]):
        p, q = (s0, edge(sg, s0) - sg * .06), (s1, edge(sg, s1) - sg * .06)
        qk(V(*p, KU), V(*q, KU), V(*q, KT + 1.3), V(*p, KT + 1.3))


def traeger():
    """geschweißte I-Träger mit Quersteifen, Verbände alle 5,7 m, Betonplatte darüber"""
    b, bo, w, f = .21, .15, .008, .03
    prof = [(-b, GU), (b, GU), (b, GU + f), (w, GU + f), (w, SLAB - .02), (bo, SLAB - .02), (bo, SLAB + .01), (-bo, SLAB + .01), (-bo, SLAB - .02), (-w, SLAB - .02), (-w, GU + f), (-b, GU + f)]
    for j, t in enumerate(T):
        a, e = W(t) - .35, E(t) + .35
        st = bk.stations(a, e, 6.0)
        k.sweep("stahl", [[V(s, t + x, y) for x, y in prof] for s in st], S_WELD, u=st, top=[SLAB] * len(st))
        if k.grob:
            continue
        aussen = j in (0, len(T) - 1)
        s = W(t) + .55
        i = 0
        while s < E(t) - .3:
            for sg in (-1, 1):
                if aussen or i % 3 == 0:
                    k.box("stahl", V(s, t + sg * (w + .07), (GU + SLAB) / 2), V(0, 0, (SLAB - GU) / 2 - .04), V(.007, 0, 0), V(0, .07, 0), S_WELD, caps=(False, False))
            if i % 3 == 0 and j < len(T) - 1 and s < E(t) - .5:
                t1 = T[j + 1]
                for y in (GU + .16, SLAB - .16):
                    k.box("stahl", V(s, (t + t1) / 2, y), V(0, (t1 - t) / 2 - .08, 0), V(.045, 0, 0), up * .006, S_WELD, caps=(False, False))
                    k.box("stahl", V(s + .04, (t + t1) / 2, y - .04), V(0, (t1 - t) / 2 - .08, 0), V(.005, 0, 0), up * .04, S_WELD, caps=(False, False))
                for u0, u1 in ((GU + .18, SLAB - .18), (SLAB - .18, GU + .18)):
                    p, q = V(s, t + .08, u0), V(s, t1 - .08, u1)
                    k.beam("stahl", p, q, .07, .012, side=V(1, 0, 0), kind=S_WELD, caps=(False, False))
            s += 1.9
            i += 1
        for s, h in ((W(t) - .25, -2.15), (E(t) + .25, -2.15)):
            k.box("lager", V(s, t, (GU + h) / 2), V(.16, 0, 0), V(0, .2, 0), up * abs(GU - h) / 2, S_WELD)
    # Platte zwischen den Trägern und Kragarme zur Kappe
    L = [TN] + [lambda s, t=t: t for t in T] + [TS]
    for i, (f0, f1) in enumerate(zip(L[:-1], L[1:])):
        tm = [T[0]] + T + [T[-1]]
        a, e = min(W(tm[i]), W(tm[i + 1])) - .9, max(E(tm[i]), E(tm[i + 1])) + .9
        st = bk.stations(a, e, 8.0)
        for s0, s1 in zip(st[:-1], st[1:]):
            q = [V(s0, f0(s0), SLAB), V(s1, f0(s1), SLAB), V(s1, f1(s1), SLAB), V(s0, f1(s0), SLAB)]
            k.quad("beton_platte", *q, -up, [(p[0], p[1]) for p in q], kind=C_SOFFIT, width=2.4)
    a, e = [V(W(t), t, GU) for t in (T[0], T[-1])], [V(E(t), t, GU) for t in (T[0], T[-1])]
    qk(a[0], e[0], e[1], a[1])


def wand(mat, p, q, y0, y1p, y1q, n, u=0.0, kollision=True):
    """senkrechte Wand von p nach q (s, t)"""
    L = math.dist(p, q)
    k.quad(mat, V(*p, y0), V(*q, y0), V(*q, y1q), V(*p, y1p), unit(V(*n, 0)), [(u, y0), (u + L, y0), (u + L, y1q), (u, y1p)], kind=C_SIDE, width=0.0, top=y1p, base=SOHLE)
    if kollision:
        qk(V(*p, y0), V(*q, y0), V(*q, y1q), V(*p, y1p))
    return u + L


def ufermauern():
    """Betonmauern der Flutrinne; unter der Brücke tragen sie als Widerlager die Träger"""
    n = unit(V(1, -.42, 0))
    for F, TOP, e in ((W, TOPW, 1), (E, TOPE, -1)):
        nn = (n[0] * e, n[1] * e)
        frei = [[-30.0, -24.0, -18.5, -15.75], [15.75, 18.5, 24.0, 30.0]]
        u = 0.0
        for ts in frei:
            for t0, t1 in zip(ts[:-1], ts[1:]):
                p, q = (F(t0), t0), (F(t1), t1)
                u = wand("flussmauer", p, q, SOHLE - 1.0, TOP(t0), TOP(t1), nn, u)
                # Mauerkrone und Boden dahinter: Das Höhenraster fällt schon hinter der Mauer ab
                o = lambda P, d, y: V(P[0] - nn[0] * d, P[1] - nn[1] * d, y)
                k.quad("kappe_hell", V(*p, TOP(t0)), V(*q, TOP(t1)), o(q, .32, TOP(t1)), o(p, .32, TOP(t0)), up, [(u, 0), (u + 6, 0), (u + 6, .32), (u, .32)], kind=C_KAPPE)
                b = [o(p, .32, TOP(t0) - .05), o(q, .32, TOP(t1) - .05), o(q, 3.6, TOP(t1) - .14), o(p, 3.6, TOP(t0) - .14)]
                k.quad("gruen", *b, up, [(v[0], v[1]) for v in b], kind=C_KAPPE)
                qk(V(*p, TOP(t0)), V(*q, TOP(t1)), b[2], b[3])
        for t, d in ((-30.0, -1), (30.0, 1)):          # Mauerenden biegen in die Böschung
            p = (F(t), t)
            wand("flussmauer", p, (p[0] - e * 3.2, p[1] + d * .6), SOHLE - 1.0, TOP(t), TOP(t), (.15 * e, d), u)
        # Widerlager: Auflagerbank bei -2,15, dahinter die Kammerwand
        st = np.linspace(-15.75, 15.75, 6)
        for t0, t1 in zip(st[:-1], st[1:]):
            p, q = (F(t0), t0), (F(t1), t1)
            u = wand("flussmauer", p, q, SOHLE - 1.0, -2.15, -2.15, nn, u)
            r = [V(*p, -2.15), V(*q, -2.15), V(q[0] - e * .7, q[1], -2.15), V(p[0] - e * .7, p[1], -2.15)]
            k.quad("beton_platte", *r, up, [(v[0], v[1]) for v in r], kind=C_KAPPE)
            wand("beton_platte", (p[0] - e * .7, p[1]), (q[0] - e * .7, q[1]), -2.15, SLAB, SLAB, nn, u, False)
        for t, d in ((-15.75, 1), (15.75, -1)):         # Stirn der freien Mauer über dem Auflager
            p = (F(t), t)
            wand("flussmauer", p, (p[0] - e * .7, t), -2.3, TOP(t), TOP(t), (0, d), 0.0, False)


def bank():
    """keilförmige Betonbank am Ostufer mit Stützen unter den Trägern"""
    A, B, C_ = (KEIL(-15.0), -15.0), (E(-15.0) + .1, -15.0), (E(15.4) + .1, 15.4)
    d = unit(V(C_[0] - A[0], C_[1] - A[1], 0))
    nw = V(-d[1], d[0], 0) if -d[1] < 0 else V(d[1], -d[0], 0)
    u = wand("flussmauer", B, A, SOHLE - 1.0, BANK, BANK, (0, -1))
    for i in range(4):
        p, q = [(A[0] + (C_[0] - A[0]) * f, A[1] + (C_[1] - A[1]) * f) for f in (i / 4, (i + 1) / 4)]
        u = wand("flussmauer", p, q, SOHLE - 1.0, BANK, BANK, nw[:2], u)
    k.tri("beton_platte", [V(*A, BANK), V(*B, BANK), V(*C_, BANK)], up, [A, B, C_], kind=C_KAPPE)
    for t in T[:-2]:                                     # weiter südlich ist die Bank schmaler als eine Stütze
        s = KEIL(t) + .75
        k.box("beton_pfeiler", V(s, t, (BANK - 2.16) / 2), V(.45, 0, 0), V(0, .55, 0), up * (BANK + 2.16) / -2, C_PIER, top=-2.16, base=BANK)
        k.box("lager", V(s, t, (GU - 2.16) / 2), V(.18, 0, 0), V(0, .22, 0), up * .08, S_WELD)
    # Auflagerbalken im ersten Feld (Foto 2025)
    k.box("beton_pfeiler", V(6.0, -14.4, -2.95), V(1.9, 0, 0), V(0, .5, 0), up * .32, C_SIDE, top=-2.6, base=BANK)


def einbauten():
    for F, e in ((W, 1), (E, -1)):                       # Fallrohre an den nördlichen Ecken
        p = V(F(-16.05) + e * .12, -16.05, 0)
        k.tube("rohr", [p + up * -.98, p + up * -5.9], .055, 10)
        for y in (-1.6, -3.4, -5.2):
            k.box("rohr", p + up * y, V(.075, 0, 0), V(0, .075, 0), up * .02, S_RAIL)
    # Wange der rauen Rampe oberhalb der Brücke
    a, b = V(W(15.6) + 5.6, 15.6, 0), V(W(22.0) + 5.4, 22.0, 0)
    c = (a + b) / 2
    k.box("flussmauer", c + up * (SOHLE - .9 - 4.35) / 2, (b - a) / 2, unit(np.cross(b - a, up)) * .18, up * (-4.35 - SOHLE + .9) / 2, C_SIDE, top=-4.35, base=SOHLE)
    kol.box("kollision", c + up * (SOHLE - 4.35) / 2, (b - a) / 2, unit(np.cross(b - a, up)) * .18, up * (-4.35 - SOHLE) / 2)


def gelaender(L=2.0, H=1.3, n=16):
    r = Kit(1000.0)
    m, f = "gelaender", .20
    r.sweep(m, [[V(x, f + a, H + b) for a, b in ((-.03, -.05), (.03, -.05), (.03, 0), (-.03, 0))] for x in (0, L)], S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, f, .12), V(L / 2, 0, 0), V(0, .02, 0), V(0, 0, .015), S_RAIL, caps=(False, False))
    r.box(m, V(0, f, (H - .05) / 2), V(0, 0, (H - .05) / 2), V(.03, 0, 0), V(0, .035, 0), S_RAIL)
    r.box(m, V(0, f, .008), V(.08, 0, 0), V(0, .08, 0), V(0, 0, .008), S_RAIL)
    for i in range(1, n):
        r.box(m, V(i * L / n, f, (H + .08) / 2), V(0, 0, (H - .18) / 2), V(.007, 0, 0), V(0, .007, 0), S_RAIL, caps=(False, False))
    r.quad(m + "_fern", V(0, f, .10), V(L, f, .10), V(L, f, H), V(0, f, H), V(0, -1, 0), [(0, .10), (L, .10), (L, H), (0, H)])
    return r


MATS = {"stahl": ("#2f2b29", .55, 0), "kappe_hell": ("#a8a297", .9, 0), "beton_platte": ("#8f897e", .9, 0), "beton_pfeiler": ("#978f82", .9, 0), "flussmauer": ("#958877", .95, 0), "lager": ("#3f4446", .6, .3),
        "rohr": ("#b9bcbc", .5, .5), "gruen": ("#5c6b3a", 1, 0), "gelaender": ("#8b8f90", .5, .4), "gelaender_fern": ("#8b8f90", .5, .4), **bm.MATS, "kollision": ("#ff00ff", 1, 0)}


def parts():
    for sg in (-1, 1):
        kappe(sg)
    traeger()
    ufermauern()
    bank()
    einbauten()
    # Schriftzüge an der Westmauer unterhalb der Brücke und auf der Bank
    q = [V(W(-29.0) + .02, -29.0, SOHLE + .3), V(W(-19.0) + .02, -19.0, SOHLE + .3), V(W(-19.0) + .02, -19.0, -3.2), V(W(-29.0) + .02, -29.0, -3.2)]
    bm.setzen(k, *bm.eben(q, unit(V(1, -.42, 0))), [("K3", -2.6, .1, 1.4, 3), ("K8", .4, -.2, 1.1, -5), ("W2", 2.9, .2, .8, 2)], ort="Hamburger West")
    q = [V(E(-28.0) - .02, -28.0, SOHLE + .3), V(E(-18.0) - .02, -18.0, SOHLE + .3), V(E(-18.0) - .02, -18.0, -3.0), V(E(-28.0) - .02, -28.0, -3.0)]
    bm.setzen(k, *bm.eben(q, unit(V(-1, .42, 0))), [("K5", -1.8, 0, 1.5, 4), ("K1", 1.6, -.2, 1.2, -3)], ort="Hamburger Ost")


def main():
    kit.reset()
    parts()
    fast = "--schnell" in kit.args()
    print("Dreiecke", k.tris(), "Kollision", kol.tris())
    abschnitte.schneide(k)
    if not fast:
        k.split(("flussmauer", "stahl", "beton_platte"), 4.0)
        k.bake_ao(rays=20, reach=5.0, late=bm.LAGEN)
    k.build(MATS)
    if not fast:
        k.fern(__file__, MATS, lambda g: abschnitte.schneide(g["k"]), reach=5.0, late=bm.LAGEN)
    feld = [[p[0], p[1], p[2], round(KT, 3), p[4], p[5], round(KT, 3)] for sg, a, b in ((-1, -25.6, 17.6), (1, -15.6, 27.6)) for p in bk.places(2.0, a, b, edge, lambda s: 0.0, sides=(sg,))]
    r = gelaender()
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
