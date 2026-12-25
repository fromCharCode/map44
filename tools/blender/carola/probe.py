"""Probe: Uferpfeiler Altstadt mit beiden Kanzeln und einem Pavillon, südlich der halbe Steinbogen, nördlich die halbe Eisenöffnung.

Aufruf ohne Blender: python probe.py -- <ausgabe.glb> [kameras.json bildordner] [--schnell] [--nur=name,name] [--proben=6] [--faktor=1]
"""
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strahl

strahl.ersatz()
import bau as C
from bau import A, F, GEH, KANTE, V, W, Kit, kit
import schmuck
from mats import MATS

ARG = [a for a in kit.args() if not a.startswith("--")]
SCHNELL = "--schnell" in kit.args()
OUT = ARG[0] if ARG else "probe.glb"
BODEN = -4.7
EINZEL = {"BALU": [], "LAMPE": [], "PAV": [], "FELD": [], "KART": [], "GKAR": [], "FUSS": []}


def platz(n, p, grad, l=1.0):
    EINZEL[n].append([round(float(v), 4) for v in p] + [round(grad, 3), round(l, 5)])


def bauen():
    k, niet = Kit(12.0), Kit(12.0)
    B = C.Bogen(219.5, 271.75, 3.38, 2.69, 18)
    s2 = B.m
    C.bahn(k, 200.62, s2)
    C.ueberbau(k, niet, B, 219.5, s2)
    Pf = C.Pfeiler(215.5, 4.0, 12.8, 4.2)
    C.pfeiler(k, Pf, BODEN, None)
    K = C.Korb(189.74, 211.5, 2.62, -2.6)
    C.flut(k, K, 0.0, math.pi / 2, (200.3, 212.6), BODEN)
    for sg in (-1, 1):
        R = Pf.rand(sg)
        vor = [(s, sg * KANTE) for s in np.arange(200.62, R[0][0] - .2, .6)]
        ende = R[-1][0] + .30
        pts = vor + R + [(ende - .15, sg * KANTE), (ende, sg * KANTE)]
        haupt = [(s, sg * KANTE) for s in (203.35, 207.15)] + [(R[0][0] + .55, sg * (KANTE + .12))]
        haupt += [(Pf.sc + Pf.r * math.sin(w), sg * (Pf.tk + Pf.r * math.cos(w))) for w in C.KONSOLEN] + [(ende, sg * KANTE)]
        for p, g in C.gesims(k, pts, lambda p, g: platz("BALU", p, g), haupt, laternen=(1,), gehaenge=range(3, 9)):
            platz("LAMPE", p, g)
        ende += .30
        C.endpfosten(k, ende, sg)
        n = int((s2 - ende - .4) / 2.68) + 1
        for i in range(n):
            a = ende + .38 + 2.68 * i
            if a + 2.68 > s2 + .3:
                break
            p, r = W(a, sg * (KANTE + .06), F(a) + GEH), W(a + 2.68, sg * (KANTE + .06), F(a + 2.68) + GEH)
            platz("FELD", p, 90.0, 1.0)
            if i in (2, 6):
                platz("LAMPE", p + V(0, 0, 1.115), 0.0)
        y = F(s2)
        platz("KART", W(s2, sg * 7.56, (B.unten(s2) + y + GEH) / 2 - .12), 0.0 if sg > 0 else 180.0)
        platz("GKAR", W(s2, sg * (KANTE + .06), y + GEH), 0.0)
        platz("FUSS", W(220.05, sg * 7.60, B.unten(220.7) + .42), 0.0 if sg > 0 else 180.0)
        platz("PAV", W(215.5, sg * 13.0, F(215.5) + GEH), 90.0 if sg > 0 else -90.0)
    return k, niet


def wahl(n, sonst):
    return next((a.split("=", 1)[1] for a in kit.args() if a.startswith("--%s=" % n)), sonst)


def main():
    t0 = time.time()
    k, niet = bauen()
    T = {"BALU": schmuck.baluster(), "LAMPE": schmuck.laterne(), "PAV": schmuck.pavillon(), "FELD": schmuck.feld(), "KART": schmuck.kartusche(), "GKAR": schmuck.gelaenderkartusche(), "FUSS": schmuck.kaempferzier()}
    print("Dreiecke: Bauwerk", k.tris(), "Niete", niet.tris(), {n: (t.tris(), len(EINZEL[n])) for n, t in T.items()}, "%.0f s" % (time.time() - t0))
    if not SCHNELL:
        strahl.verdeckung(k, 14, 5.0)
        for n, r in (("BALU", .5), ("LAMPE", .5), ("PAV", 2.0), ("FELD", .2), ("KART", .6), ("GKAR", .5), ("FUSS", .6)):
            strahl.verdeckung(T[n], 12, r, ohne=("laternenglas",))
        print("Verdeckung %.0f s" % (time.time() - t0))
        strahl.glb(OUT, [("", k), ("NIET_", niet)] + [(n + "_", t) for n, t in T.items()], MATS)
        json.dump({"x": C.MX, "z": C.MZ, "yaw_deg": -math.degrees(C.MA), "einzeln": EINZEL}, open(os.path.splitext(OUT)[0] + ".json", "w"), separators=(",", ":"))
    if len(ARG) > 2:
        from PIL import Image
        teile = [strahl.felder(k), strahl.felder(niet)] + [strahl.stellen(strahl.felder(t), [list(p) + [0.0] * (6 - len(p)) for p in EINZEL[n]]) for n, t in T.items() if EINZEL[n]]
        z = strahl.Szene(teile + [strahl.ebene("ufer", -400, -83, -500, 500, BODEN), strahl.ebene("wasser", -83, 500, -500, 500, A.WASSER)], MATS)
        print("Szene %d Dreiecke, %.0f s" % (z.n, time.time() - t0))
        os.makedirs(ARG[2], exist_ok=True)
        nur = wahl("nur", "").split(",")
        for c in json.load(open(ARG[1])):
            if nur == [""] or c["name"] in nur:
                Image.fromarray(z.bild(c, int(wahl("proben", 6)), float(wahl("faktor", 1)))).save(os.path.join(ARG[2], c["name"] + ".jpg"), quality=90)
                print("%s %.0f s" % (c["name"], time.time() - t0))


if __name__ == "__main__":
    main()
