"""Königin-Carola-Brücke: ganze Brücke aus Teilen. Schreibt je Teil ein Bauwerk (Kit) und die Plätze der Wiederholteile.

Aufruf (ohne Blender): python bruecke.py -- <ausgabeordner> [kameras.json bildordner] [--schnell] [--nur=name,name] [--teile=strom,altflut] [--proben=4] [--faktor=1]

Teile: strom     Viertel der Strombrücke vom Uferpfeiler bis zur Brückenmitte, östlich der Achse; gespiegelt und um 180 Grad gedreht ergibt es das Ganze
       altflut   Altstädter Flutbrücke, Fahrbahn der Rampe, Durchlass
       altkopf   östliche Rampenmauer mit Bastion und Freitreppe; die westliche ist ihr Spiegelbild an der Achse
       neuflut   Neustädter Flutbrücke mit Gruppenpfeiler
       neukopf   östliche Flügelmauer mit Nische und Freitreppen; die westliche ist ihr Spiegelbild
"""
import hashlib
import json
import math
import os
import pickle
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strahl

strahl.ersatz()
import bau as C
import kopf as H
import schmuck
from bau import A, F, GEH, KANTE, UP, V, W, Kit, achsen, kit
from mats import MATS

NAMEN = ["BALU", "STAB", "PFO", "PFOG", "ZPFO", "ENDP", "MODI", "SCHL", "MUSCH", "KON1", "KON2", "KON3", "K04", "K05", "K07", "K08", "K11", "K12",
         "LAMPE", "PAV", "MAST", "TURM", "UHR", "WETTER", "FELD", "KART", "GKAR", "GKON", "NIET"]            # dazu ZSTD und ZMIN, die Zeiger der Uhr
GRENZE = 209.4                                       # Trennstelle zwischen Strom- und Flutbrücke (Altstadt), Neustadt gespiegelt
SPIEGEL = 2 * A.MITTE


def beschneiden(b):
    """Dreiecke an der Achse t = 0 abschneiden, es bleibt t > 0"""
    p = b["p"].reshape(-1, 3, 3)
    n = (p[:, :, 1] > -1e-5).sum(1)
    aus = {q: [v.reshape(len(p), 3, -1)[n == 3]] for q, v in b.items()}
    for i in np.nonzero((n > 0) & (n < 3))[0]:
        E_ = np.concatenate([b[q].reshape(len(p), 3, -1)[i] for q in ("p", "n", "uv", "uv2", "c")], 1)
        P = []
        for a, z in zip(E_, np.roll(E_, -1, 0)):
            if a[1] > -1e-5:
                P.append(a)
            if (a[1] > -1e-5) != (z[1] > -1e-5):
                P.append(a + (z - a) * (a[1] / (a[1] - z[1])))
        P = np.array(P, np.float32)
        for d in range(1, len(P) - 1):
            T = P[[0, d, d + 1]]
            for q, x in zip(("p", "n", "uv", "uv2", "c"), np.split(T, [3, 6, 8, 10], 1)):
                aus[q].append(x[None])
    return {q: np.concatenate(v).reshape(-1, b[q].shape[1]) for q, v in aus.items()}


class Teil:
    """Bauwerk (Kit) und Plätze der Wiederholteile in einem eigenen Bezugssystem. lagen: Einbauorte (s, t, Grad, Spiegel) im Modellsystem"""

    def __init__(self, name, seiten=(-1, 1), bezug=None):
        self.name, self.k = name, Kit(24.0)
        self.e = {n: [] for n in NAMEN}
        self.halb = False                                      # nur die Seite t > 0 behalten
        C.SEITEN[:] = seiten
        C.PLATZ[0] = self.platz
        self.O, self.w = (V(0, 0, 0), 0.0) if bezug is None else (W(bezug, 0, 0), math.atan2(*achsen(bezug)[0][1::-1]))
        g = round(math.degrees(self.w), 5)
        self.lagen = [(0.0, 0.0, 0.0, 1)] if bezug is None else [(float(self.O[0]), float(self.O[1]), g, 1), (float(self.O[0]), float(self.O[1]), g, -1)]

    def fest(self):
        """ins Bezugssystem drehen und je Stoff zu einem Feld zusammenfassen (Python-Listen belegen sonst mehrere GB)"""
        c, s = math.cos(self.w), math.sin(self.w)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        m = {}
        for (mat, _), b in self.k.b.items():
            m.setdefault(mat, []).append(b)
        self.k.b = {}
        for mat, L in m.items():
            b = {q: np.concatenate([np.asarray(x.pop(q), np.float64) for x in L]) for q in ("p", "n", "uv", "uv2", "c")}
            b["p"], b["n"] = (b["p"] - self.O) @ R, b["n"] @ R
            self.k.b[mat, 0] = {q: v.astype(np.float32) for q, v in b.items()}
        if self.halb:
            self.k.b = {q: beschneiden(b) for q, b in self.k.b.items()}
        for L in self.e.values():
            for p in L:
                p[:3] = [round(float(v), 4) for v in (np.array(p[:3]) - self.O) @ R]
                p[3] = round((p[3] - math.degrees(self.w) + 180) % 360 - 180, 3)
        C.PLATZ[0] = None
        C.SEITEN[:] = (-1, 1)
        return self

    def platz(self, n, p, grad, l=1.0, h=0.0):
        self.e[n].append([round(float(v), 4) for v in p] + [round(grad, 3), round(l, 5), round(h, 5)])


def rand_gerade(s0, s1, sg, d=.6):
    n = max(2, int(round((s1 - s0) / d)) + 1)
    return [(s, sg * KANTE) for s in np.linspace(s0, s1, n)]


def kanzelpfosten(Pf, sg):
    return [(Pf.sc + Pf.r * math.sin(w), sg * (Pf.tk + Pf.r * math.cos(w))) for w in Pf.konsolen]


def gelaender(T, a, b, sg, lampen):
    """Eisengeländer zwischen zwei Endpfosten, Felder auf ganze Zahl gestreckt; Laterne auf jedem lampen-ten Pfosten"""
    n = int(round((b - a) / 2.68))
    l = (b - a) / n
    for i in range(n):
        s = a + l * i
        p, q = W(s, sg * (KANTE + .06), F(s) + GEH), W(s + l, sg * (KANTE + .06), F(s + l) + GEH)
        T.platz("FELD", p, 0.0, l / 2.68, q[2] - p[2])
        if i in lampen(n):
            T.platz("LAMPE", p + V(0, 0, 1.115), 0.0 if sg > 0 else 180.0)


def strom():
    T = Teil("strom")
    k, m = T.k, A.MITTE
    BA, BM = C.Bogen(219.5, 271.75, 3.38, 2.69, 18), C.Bogen(277.55, 333.3, 3.80, 3.09, 18)
    BM.m, BM.l = m, (333.3 - 277.55) / 2 - 1.125          # Mittelöffnung genau um die Brückenmitte
    C.bahn(k, GRENZE, m)
    C.ueberbau(k, T, BA, 219.5, 271.75)
    C.ueberbau(k, T, BM, 277.55, m)
    PU = C.Pfeiler(215.5, 4.0, 12.8, 4.2)
    T.lagen, T.halb = [(0.0, 0.0, g, sp) for g in (0.0, 180.0) for sp in (1, -1)], True
    PS = C.Pfeiler(274.65, 2.9, 11.9, 3.1, kante=1.2, r=3.35, tk=12.0)
    C.pfeiler(k, PU, -4.9, None)
    C.pfeiler(k, PS, -11.0, A.WASSER)
    for sg in (1,):
        # Uferpfeiler: Balustrade beginnt an der Trennstelle, endet am Eisengeländer
        R = PU.rand(sg)
        ende = R[-1][0] + .30
        pts = [(GRENZE, sg * KANTE)] + R + [(ende - .15, sg * KANTE), (ende, sg * KANTE)]
        haupt = [(R[0][0] + .55, sg * (KANTE + .12))] + kanzelpfosten(PU, sg) + [(ende, sg * KANTE)]
        for p, g in C.gesims(k, pts, lambda p, g: T.platz("BALU", p, g), haupt, gehaenge=range(1, 7)):
            T.platz("LAMPE", p, g)
        C.endpfosten(k, ende + .30, sg)
        # Strompfeiler
        R = PS.rand(sg)
        a, b = R[0][0] - .30, R[-1][0] + .30
        pts = [(a, sg * KANTE), (a + .15, sg * KANTE)] + R + [(b - .15, sg * KANTE), (b, sg * KANTE)]
        haupt = [(a, sg * KANTE)] + kanzelpfosten(PS, sg) + [(b, sg * KANTE)]
        C.gesims(k, pts, lambda p, g: T.platz("BALU", p, g), haupt, gehaenge=range(1, 7))
        C.endpfosten(k, a - .30, sg)
        C.endpfosten(k, b + .30, sg)
        gelaender(T, ende + .68, a - .68, sg, lambda n: (3, n // 2, n - 3))
        gelaender(T, b + .68, m, sg, lambda n: (3, n - 3))
        grad = 0.0 if sg > 0 else 180.0
        for B, q in ((BA, BA.m), (BM, m)):
            T.platz("KART", W(q, sg * 7.56, (B.unten(q) + F(q) + GEH) / 2 - .12), grad)
            T.platz("GKAR", W(q, sg * (KANTE + .06), F(q) + GEH), 0.0)
        for q, B, d in ((219.5, BA, 1), (271.75, BA, -1), (277.55, BM, 1)):
            for x in C.RIPPEN[3:]:
                C.kaempfer(k, B, q, d, x)
        T.platz("PAV", W(215.5, sg * 13.0, F(215.5) + GEH), -90.0 if sg < 0 else 90.0)
        T.platz("MAST", W(274.65, sg * 11.6, F(274.65) + GEH), 90.0 if sg > 0 else -90.0)
    return T


def wulstrand(s0, s1, sg, mitten, vor=.45, halb=1.5):
    """Deckrand der Flutbrücke mit Vorsprüngen über den Zwischenpfeilern"""
    o = []
    for s in np.arange(s0, s1 + .01, .3):
        d = max((vor * min(1, max(0, (halb + .5 - abs(s - c)) / .5)) for c in mitten), default=0)
        d = d * d * (3 * vor - 2 * d) / vor ** 2 if vor else 0
        o.append((min(s, s1), sg * (KANTE + d)))
    return o


def flutrand(T, s0, s1, sg, mitten, start, schritt=3.8, laterne=3, phase=0):
    """Balustrade der Flutbrücke; Hauptpfosten im Abstand schritt, an den Vorsprüngen auf deren Ecken"""
    pts = wulstrand(s0, s1, sg, mitten)
    H_ = [start + schritt * i for i in range(-20, 40)]
    H_ = [s for s in H_ if s0 + .3 < s < s1 - .1 and all(abs(s - c) > 2.6 for c in mitten)] + [c + e * 1.35 for c in mitten for e in (-1, 1)]
    H_ = sorted(H_)
    haupt = []
    for s in H_:
        if not haupt or s - haupt[-1] > 1.6:
            haupt.append(s)
    lat = [i for i in range(len(haupt)) if (i + phase) % laterne == 0]
    kante = lambda s: next(t for a, t in pts if a >= s - .01)
    for p, g in C.gesims(T.k, pts, lambda p, g: T.platz("BALU", p, g), [(s, kante(s)) for s in haupt], laternen=lat):
        T.platz("LAMPE", p, g)


def altflut():
    T = Teil("altflut")
    k = T.k
    C.bahn(k, -2.0, GRENZE)
    C.schluss(k, -2.0, -1)
    C.absenkung(k, -2.0, -1)
    sch = lambda s: F(s) - 1.25
    K1, K2 = C.Korb(163.5, 184.98, sch(174.24), -2.6), C.Korb(189.74, 211.5, sch(200.6), -2.6)
    zm = (184.98 + 189.74) / 2
    C.flut(k, K1, -math.pi / 2, math.pi / 2, (163.6, zm), -3.0)
    C.flut(k, K2, -math.pi / 2, math.pi / 2, (zm, 212.6), -3.6)
    H.zwischenpfeiler(k, zm, 2.38, -2.6, -3.3)
    for sg in (-1, 1):
        flutrand(T, 163.4, GRENZE, sg, [zm], 207.15, phase=1)
    H.durchlass(k)
    return T


def altkopf():
    T = Teil("altkopf", (1,), 160.0)
    k, balu, lampe = T.k, (lambda p, g: T.platz("BALU", p, g)), (lambda p, g: T.platz("LAMPE", p, g))
    H.rampe(k, balu, lambda p, g: T.platz("STAB", p, g), lampe)
    H.bastion(k, balu, lambda p, g, sg: T.platz("TURM", p, g))
    H.treppe_altstadt(k, balu, lampe)
    return T


def neuflut():
    T = Teil("neuflut")
    k = T.k
    C.bahn(k, SPIEGEL - GRENZE, 500.0)
    C.schluss(k, 500.0, 1)
    C.absenkung(k, 500.0, 1)
    sch = lambda s: F(s) - 1.25
    OEF = [(399.35, 419.68), (422.68, 442.88), (447.88, 467.63), (470.63, 490.38)]
    wand = [(398.2, 421.18), (421.18, 445.38), (445.38, 469.13), (469.13, 493.4)]
    for (a, b), w, y in zip(OEF, wand, [-6.6, -5.6, -4.8, -3.6]):
        C.flut(k, C.Korb(a, b, sch((a + b) / 2), sch((a + b) / 2) - 5.0), -math.pi / 2, math.pi / 2, w, y)
    zm = [421.18, 469.13]
    for c, y in zip(zm, (-6.3, -4.6)):
        H.zwischenpfeiler(k, c, 1.5, sch(c) - 5.0, y)
    PG = C.Pfeiler(445.38, 2.5, 8.6, 2.6, kante=1.0, r=3.3, tk=9.2, konsolen=(-90, -36, 36, 90), kappe=True)
    C.pfeiler(k, PG, -5.3, None)
    for sg in (-1, 1):
        R = PG.rand(sg)
        flutrand(T, SPIEGEL - GRENZE, R[0][0] - .02, sg, zm[:1], SPIEGEL - 207.15)
        flutrand(T, R[-1][0] + .02, 493.6, sg, zm[1:], 453.2, phase=1)
        C.gesims(k, R, lambda p, g: T.platz("BALU", p, g), [R[1]] + kanzelpfosten(PG, sg) + [R[-2]], gehaenge=range(1, 5))
    return T


def neukopf():
    T = Teil("neukopf", (1,), H.N_WAND)
    H.neustadt(T.k, lambda p, g: T.platz("BALU", p, g), lambda p, g: T.platz("LAMPE", p, g))
    return T


TEILE = [strom, altflut, altkopf, neuflut, neukopf]


def teile_schmuck():
    O, x, y, kw = V(0, 0, 0), V(1, 0, 0), V(0, 1, 0), dict(top=0.0, base=-8.0)

    def neu(f, *a):
        k = Kit(1000.0)
        f(k, *a)
        return k
    auf = dict(top=1.0, base=-8.0)
    stein = {"PFO": neu(C.bruestungspfosten, O, x, .285, 0, True, False, auf), "PFOG": neu(C.bruestungspfosten, O, x, .285, 0, True, True, auf), "ZPFO": neu(C.bruestungspfosten, O, x, .14, 0, False, False, auf),
             "ENDP": neu(C.endpfosten_bau, O, x, y, dict(top=1.6, base=-8.0)), "MODI": neu(C.modillon, O, x, y, kw), "SCHL": neu(C.schlussstein, O, y, x, -1.40, kw), "MUSCH": neu(H.muschel, O, y, x, 1.0, dict(top=1.5, base=-6.0)),
             "KON1": neu(H.konsole2, O, y, x, .62, .80, 1.05, kw), "KON2": neu(H.konsole2, O, y, x, .40, .30, .62, kw), "KON3": neu(H.konsole2, O, y, x, .30, .50, .86, kw), "NIET": C.niet(), "GKON": C.gehwegkonsole()}
    stein.update({n: neu(C.konsole, O, x, y, t_, kw) for n, t_ in (("K04", .42), ("K05", .54), ("K07", .72), ("K08", .84), ("K11", 1.07), ("K12", 1.19))})
    return {**stein, "BALU": schmuck.baluster(), "KART": schmuck.kartusche(), "GKAR": schmuck.gelaenderkartusche(), "STAB": schmuck.stab(), "LAMPE": schmuck.laterne(), "PAV": schmuck.pavillon(), "MAST": schmuck.mast(), "TURM": schmuck.turm(), "UHR": schmuck.turmuhr("uhr"), "WETTER": schmuck.turmuhr("wetter"), "ZSTD": schmuck.zeiger(False), "ZMIN": schmuck.zeiger(True),
            "FELD": schmuck.feld()}


def bauen(f):
    """Teil bauen oder aus dem Zwischenstand lesen, solange kein Bauskript geändert wurde"""
    h = hashlib.sha1(f.__name__.encode())
    for q in ("achse.py", "zier.py", "bau.py", "kopf.py", "bruecke.py", "../bruecken/kit.py"):
        h.update(open(os.path.join(C.HIER, q), "rb").read())
    d = os.path.join(C.HIER, "__pycache__", "teil_%s.pkl" % f.__name__)
    if os.path.exists(d):
        s, T = pickle.load(open(d, "rb"))
        if s == h.hexdigest():
            return T
    T = f().fest()
    pickle.dump((h.hexdigest(), T), open(d, "wb"), protocol=5)
    return T


def gelaende(schritt=1.0):
    """heutiges Gelände um die Brücke mit der Einebnung aus boden.py, nur für die Vorschau"""
    import boden
    s = np.arange(-330, 260, schritt)
    t = np.arange(-120, 121, schritt)
    P = np.array([[boden.punkt(a, b) for b in t] for a in s], np.float32)
    q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[:-1, :-1], P[1:, 1:], P[1:, :-1]], 2).reshape(-1, 3)
    n = np.repeat(np.cross(q[1::3] - q[::3], q[2::3] - q[::3]), 3, 0)
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    n = n * np.sign(n[:, 2:])
    m = len(q)
    return {"p": q, "n": n, "uv": q[:, :2], "uv2": np.full((m, 2), 9, np.float32), "c": np.tile(np.array([1, 0, 1, 0], np.float32), (m, 1)), "m": np.array(["ufer"] * (m // 3))}


def plaetze(TT):
    """Plätze aller Wiederholteile im Modellsystem: [s, t, y, Grad, Länge, Anstieg]; auf der Trennfuge jeder nur einmal"""
    o = {n: [] for n in NAMEN}
    for T in TT:
        for s0, t0, g, sp in T.lagen:
            c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
            for n, L in T.e.items():
                n = ("TURM", "UHR" if sp < 0 else "WETTER") if n == "TURM" else (n,)
                for p in L:
                    if T.halb and p[1] < 0:
                        continue
                    a, b = p[0], p[1] * sp
                    q = [round(v, 4) for v in (s0 + a * c - b * s, t0 + a * s + b * c, p[2])] + [round((p[3] * sp + g + 180) % 360 - 180, 3), p[4], p[5]]
                    for x in n:
                        if not (T.halb and abs(p[0]) < .01 and any(math.dist(q[:3], z[:3]) < .02 for z in o[x])):
                            o[x].append(q)
    return {n: L for n, L in o.items() if L}


def einbau(f, lage):
    """Felder eines Teils an einen Einbauort setzen"""
    s, t, g, sp = lage
    w = math.radians(g)
    R = np.array([[math.cos(w), math.sin(w), 0], [-math.sin(w), math.cos(w), 0], [0, 0, 1]], np.float32)
    M = np.diag([1, sp, 1]).astype(np.float32) @ R
    return {**f, "p": f["p"] @ M + np.array([s, t, 0], np.float32), "n": f["n"] @ M}


def wahl(n, sonst):
    return next((a.split("=", 1)[1] for a in kit.args() if a.startswith("--%s=" % n)), sonst)


def main():
    t0 = time.time()
    arg = [a for a in kit.args() if not a.startswith("--")]
    nur = wahl("teile", ",".join(f.__name__ for f in TEILE)).split(",")
    TT = []
    for f in TEILE:
        if f.__name__ in nur:
            T = bauen(f)
            TT.append(T)
            print("%-8s %7d Dreiecke, Plätze %s, %.0f s" % (T.name, T.k.tris(), {n: len(p) for n, p in T.e.items() if p}, time.time() - t0), flush=True)
    S = teile_schmuck()
    print("Schmuck", {n: s.tris() for n, s in S.items()}, "%.0f s" % (time.time() - t0), flush=True)
    if "--export" in kit.args():
        import ausgabe
        ausgabe.alles(TT, S, arg[0], t0, plaetze)
    if len(arg) > 2:
        from PIL import Image
        import stufen
        klein = {n: stufen.verringern(s, 9000) if s.tris() > 14000 else s for n, s in S.items()}
        sf = {n: strahl.felder(s) for n, s in klein.items()}
        szene = []
        for T in TT:
            szene += [einbau(strahl.felder(T.k), l) for l in T.lagen]
        szene += [strahl.stellen(sf[n], p) for n, p in plaetze(TT).items() if n != "NIET" or "--niete" in kit.args()]
        E = strahl.ebene
        szene += [E("wasser", -500, 500, -600, 600, A.WASSER), gelaende()]
        z = strahl.Szene(szene, MATS)
        print("Szene %d Dreiecke, %.0f s" % (z.n, time.time() - t0), flush=True)
        os.makedirs(arg[2], exist_ok=True)
        namen = wahl("nur", "").split(",")
        for c in json.load(open(arg[1])):
            if namen == [""] or c["name"] in namen:
                Image.fromarray(z.bild(c, int(wahl("proben", 4)), float(wahl("faktor", 1)))).save(os.path.join(arg[2], c["name"] + ".jpg"), quality=88)
                print("%s %.0f s" % (c["name"], time.time() - t0), flush=True)
    return TT, S


if __name__ == "__main__":
    main()
