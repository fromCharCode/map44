"""Straßen und Verkehrsnetz der Brücke: schreibt godot/assets/bruecken/carola_netz.json (gelesen von scripts/carola.gd).

Zwei Einbahnstraßen nebeneinander, je 4,8 m: nach Norden rechts der Achse, nach Süden links. So braucht die Brücke keinen Knoten, an dem
Gegenverkehr abbiegt. Aufruf: python3 netz.py [Zieldatei]; ohne Ziel nur Prüfung.
"""
import json
import math
import os
import sys

import strahl

strahl.ersatz()
import numpy as np

import achse as A
import bau as C
import boden as B
import kopf as K

KACHEL = os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data/tiles/412_5656/city.json")
S0, S1 = -2.0, 500.0                          # so weit reicht die Fahrbahn des Modells
SPUR, BREIT = 2.4, 4.8
# Rampen von 1971 und Nebenstücke, die ohne sie ins Leere führen
WEG = [250508595, 250508596, 141536026, 4214232, 4214230, 379745367, 379745368, 901959078, 24209438, 1283105601, 25702467, 1315323750, 150611224, 901959076, 657862430]
NAME = "Königin-Carola-Brücke"
ID = 990001000


def lage(s, t):
    x, z, a = A.ort(s)[:3]
    return x + t * math.cos(a), z + t * math.sin(a)


def bogen(p, u, q, v, n):
    """Hermite-Bogen von p (Richtung u) nach q (Richtung v), Tangenten schon mit Länge"""
    o = []
    for i in range(n + 1):
        f = i / n
        h = (2 * f ** 3 - 3 * f ** 2 + 1, f ** 3 - 2 * f ** 2 + f, 3 * f ** 2 - 2 * f ** 3, f ** 3 - f ** 2)
        o.append([h[0] * p[j] + h[1] * u[j] + h[2] * q[j] + h[3] * v[j] for j in (0, 1)])
    return o


def richtung(s, l):
    a = A.ort(s)[2]
    return math.sin(a) * l, -math.cos(a) * l


def laenge(p):
    return sum(math.dist(a[:2], b[:2]) for a, b in zip(p, p[1:]))


def bruecke(s0, s1, t, dicht=4.0):
    n = max(1, int(math.ceil(abs(s1 - s0) / dicht)))
    return [[*lage(s0 + (s1 - s0) * i / n, t), A.fahrbahn(s0 + (s1 - s0) * i / n)] for i in range(n + 1)]


def hoehen(p, y0, y1):
    """gerade Höhenlinie zwischen den Enden, lange Stücke folgen dem neuen Boden"""
    l, g = 0.0, laenge(p)
    o = []
    for i, q in enumerate(p):
        l += math.dist(q[:2], p[i - 1][:2]) if i else 0
        f = l / g
        gerade = y0 + (y1 - y0) * f * f * (3 - 2 * f)
        o.append([q[0], q[1], gerade + min(1.0, g / 25) * (B.neu(*q[:2]) - gerade) * min(1.0, 8 * f, 8 * (1 - f))])
    return o


def buendig(p):
    """Die Straßen am Carolaplatz sind 0,6 m breiter als die auf der Brücke. Am Plattenende rückt die gezeichnete Fahrbahn deshalb gut 0,26 m zur
    Achse und läuft in 8 m auf die Fahrlinie zurück, damit der Bordstein bündig an den der Brücke anschließt. Sie beginnt 1,1 m unter der Platte,
    dort steigt der Bordstein verdeckt auf seine Höhe. Der Verkehr bleibt auf der Fahrlinie"""
    x0, z0, a = A.ort(S1)
    o = []
    for x, z, y in p:
        s, t = (x - x0) * math.sin(a) - (z - z0) * math.cos(a), (x - x0) * math.cos(a) + (z - z0) * math.sin(a)
        f = min(max(s / 8, 0), 1)
        w = -.265 * (1 - f * f * (3 - 2 * f)) * (1 if t > 0 else -1)
        o.append([round(x + math.cos(a) * w, 3), round(z + math.sin(a) * w, 3), y])
    i = 0 if math.dist(p[0][:2], (x0, z0)) < 4 else -1
    e = [round(o[i][0] - math.sin(a) * 1.1, 3), round(o[i][1] + math.cos(a) * 1.1, 3), o[i][2]]
    o = [e] + o if i == 0 else o + [e]
    return o


def netz():
    c = json.load(open(KACHEL))
    G = c["graph"]
    ort = {n["id"]: (n["pos"][0], n["pos"][2], n["pos"][1]) for n in G["nodes"]}
    n0 = max(ort) + 1
    knoten, kanten = [], []

    def knot(p):
        for k in knoten:
            if math.dist((k["pos"][0], k["pos"][2]), p[:2]) < .3:
                return k["id"]
        knoten.append({"id": n0 + len(knoten), "pos": [round(p[0], 2), round(p[2], 2), round(p[1], 2)], "signal": False})
        return knoten[-1]["id"]

    def kante(a, b, p, spuren, breit, bruecke_, name, wid, tempo=50.0):
        p = [[round(v, 3) for v in q] for q in p]
        e = {"a": a, "b": b, "cls": "secondary", "lanes": spuren, "oneway": 1, "speed": tempo, "width": breit, "len": round(laenge(p), 1), "bridge": bruecke_,
             "pts": p, "name": name, "wid": wid, "pl": 0.0, "pr": 0.0, "prio": False, "rb": False, "bus": False}
        kanten.append(e)
    TEIL = [S0, 80.0, 163.0, 245.0, A.MITTE + 20, 420.0, S1]
    # nach Norden: Knoten 315, Bogen auf die Achse, Brücke, Schwenk auf die östliche Fahrbahn, Knoten 10
    p = ort[315]
    q = lage(S0, SPUR)
    u = richtung(S0, 20)
    auf = hoehen(bogen(p, (-1.5, -15), q, u, 10), p[2], A.fahrbahn(S0))
    nord = [(auf, 1, BREIT, False, "Rathenauplatz", 0)]
    nord += [(bruecke(a, b, SPUR), 1, BREIT, True, NAME, 1) for a, b in zip(TEIL, TEIL[1:])]
    q, z = lage(S1, SPUR), (1161.62, -690.0)
    ab = bogen(q, richtung(S1, 48), z, (-.4, -48), 20)
    nord.append((hoehen(ab, A.fahrbahn(S1), B.roh(*z)), 1, 5.4, False, "Carolaplatz", 2))
    nord.append((hoehen([[*z], [1161.5, -708.0], [1161.48, -720.29], [*ort[10][:2]]], B.roh(*z), ort[10][2]), 2, 6.6, False, "Carolaplatz", 3))
    # nach Süden: die westliche Fahrbahn gibt es schon bis Knoten 1456
    p = ort[1456]
    q = lage(S1, -SPUR)
    u = richtung(S1, 62)
    runter = bogen(p, (12, -(-58)), q, (-u[0], -u[1]), 26)
    sued = [(hoehen(runter, p[2], A.fahrbahn(S1)), 1, 5.4, False, "Carolaplatz", 5)]
    sued += [(bruecke(a, b, -SPUR), 1, BREIT, True, NAME, 6) for a, b in zip(TEIL[::-1], TEIL[::-1][1:])]
    p, q = lage(S0, -SPUR), ort[316]
    u = richtung(S0, 14)
    sued.append((hoehen(bogen(p, (-u[0], -u[1]), q, (1.0, 12), 6), A.fahrbahn(S0), q[2]), 1, BREIT, False, "Rathenauplatz", 7))
    fest = {315: 315, 316: 316, 10: 10, 1346: 1346, 1455: 1455, 1456: 1456}

    def an(p):
        for k in fest:
            if math.dist(ort[k][:2], p[:2]) < .3:
                return k
        return knot(p)
    strassen, neu = [], {}
    for i, (p, sp, br, bo, name, wid) in enumerate(nord + sued):
        if len(p) < 2:
            continue
        kante(an(p[0]), an(p[-1]), p, sp, br, bo, name, ID + wid)
        strassen.append({"id": ID + wid, "cls": "secondary", "name": name, "width": br, "lanes": sp, "oneway": 1, "speed": 50.0, "bridge": bo, "pts": buendig(kanten[-1]["pts"]) if wid in (2, 5) else kanten[-1]["pts"], "vsign": False, "dest": "", "dref": "", "ref": "",
                         "park": {"left": None, "right": None}, "pl": 0.0, "pr": 0.0, "prio": False, "rb": False, "bus": False, "surf": "", "nomv": False})
        neu[i] = len(kanten) - 1
    e0 = len(G["edges"])
    kante(1346, 1455, [[1125.02, -722.73, 2.08], [1126.45, -712.04, 2.2], [1127.03, -701.36, 2.31]], 1, 6.2, False, "Carolaplatz", 150611226)
    winkel = lambda p: round(math.atan2(p[-1][1] - p[-3][1], p[-1][0] - p[-3][0]), 3)
    rein10, rein316 = neu[len(nord) - 1], len(kanten) - 2
    # Phase 1 der Steuerung 0 (Albertstraße); wer dann noch zwischen den Teilknoten des Platzes steht, lässt die Brücke durch
    app = [[10, [e0 + rein10, 1, winkel(kanten[rein10]["pts"]), 2, 0, 1, 8.5, 0]], [316, [e0 + rein316, 1, winkel(kanten[rein316]["pts"]), 1, 1, -1, 7.6, -1]]]
    # Ampelmast rechts an der Haltelinie von Knoten 10
    p = ort[10]
    mast = [round(p[0] + 3.3 + .7, 2), round(p[1] + 8.5, 2), round(B.roh(p[0] + 4, p[1] + 8.5), 2), 0.0, 1, 0]
    return c, {"weg": WEG, "fusswege": fusswege(), "begehbar": begehbar(), "einbahn": [867018480, 150611226, 1108789888], "kanten_einbahn": [1340, 1485], "strassen": strassen, "knoten": knoten, "kanten": kanten, "app": app, "vorfahrt": [[10, 12, 1], [316, 229, 2]],
               "app_weg": [[19, 1340, -1]], "mast": mast, "mast_weg": [1128.61, -725.95], "kuerzen": [[1414720674, 3]], "achse": [[round(v, 3) for v in (*A.ort(s)[:2], math.sin(A.ort(s)[2]), math.cos(A.ort(s)[2]), A.fahrbahn(s))] for s in range(-20, 620)], "s0": S0, "s1": S1, "n_kanten": e0, "n_knoten": len(G["nodes"])}


GEHWEG = 6.3                                    # Mitte des Gehwegs, Sockel und Laternen stehen ab 7,4 m
UP = np.array([0.0, 0, 1])


def welt(p):
    """Modellpunkt (s, t, y) in Weltkoordinaten [x, z, y]"""
    return [round(float(v), 3) for v in (C.MX + p[0] * math.sin(C.MA) + p[1] * math.cos(C.MA), C.MZ - p[0] * math.cos(C.MA) + p[1] * math.sin(C.MA), p[2])]


class Alt:
    """Freitreppe Altstadt, eine Seite: x läuft treppab, t von der Achse weg (Maße aus kopf.treppe_altstadt)"""

    def __init__(self, sg):
        ex, et = C.achsen(150)
        self.O, self.X, self.Y = C.W(K.A_ANTRITT, 0, 0), -ex, et * sg
        self.y0 = A.fahrbahn(157) + B.GEH
        self.l = K.A_N * K.A_TRITT
        self.p = self.l + K.A_PODEST
        self.ende = self.p + self.l
        self.y1 = (self.y0 + K.A_BODEN) / 2

    def __call__(self, x, t, y):
        return self.O + self.X * x + self.Y * t + UP * y

    def linie(self, x):
        return float(np.interp(x, [0, self.l, self.p, self.ende], [self.y0, self.y1, self.y1, K.A_BODEN]))


class Neu:
    """Doppeltreppe Neustadt, eine Seite: x von der Nischenmitte weg (z = 1 außen), d vor der Mauer zum Fluss (Maße aus kopf.neustadt)"""

    def __init__(self, sg):
        ex, et = C.achsen(K.N_WAND)
        self.O, self.X, self.Y = C.W(K.N_WAND, 0, 0), et * sg, -ex
        self.y0 = A.fahrbahn(K.N_WAND) + B.GEH
        self.yp = K.N_BODEN + .16 * 8
        self.pod = 1.95
        self.oben = self.pod + int(round((self.y0 - self.yp) / .158)) * .30
        self.aus = self.oben + 1.7
        self.tb = K.N_TIEF

    def __call__(self, t, d, y):
        return self.O + self.X * t + self.Y * d + UP * y

    def linie(self, x):
        return float(np.interp(x, [self.pod, self.oben], [self.yp, self.y0]))

    def platz(self, t, d):
        f = min(max((t - C.KANTE) / 4, 0), 1)
        return self.y0 - (A.fahrbahn(497) - A.fahrbahn(497 + max(d, 0))) * (1 - f * f * (3 - 2 * f))


def fusswege():
    """Wege der Fußgänger mit Höhe: beide Gehwege der Brücke, die Altstädter Treppen bis zum Gehweg am Terrassenufer und der Rundweg über
    die Neustädter Treppen unter dem Flutbogen hindurch. Höhe -99: dort gilt das Gelände. Enden liegen aufeinander, so schließt peds.gd an"""
    o = []

    def weg(name, p, breit):
        o.append({"id": ID + 20 + len(o), "cls": "footway", "name": name, "width": breit, "lanes": 1, "oneway": 0, "speed": 5.0, "bridge": False, "pts": [welt(v) for v in p], "carola": 1})
    geh = lambda s, sg: C.W(s, sg * GEHWEG, C.deck(min(max(s, S0), S1), GEHWEG))
    frei = lambda s, t: C.W(s, t, -99)
    for sg in (-1, 1):
        # Gehweg, an den Treppen geteilt
        T = [S0 - .5, 60.0, 110.0, 157.4, 215.0, 275.0, 335.0, 395.0, 450.0, S1 + .5]
        for a, b in zip(T, T[1:]):
            n = max(2, int(round((b - a) / 4)))
            weg(NAME, [geh(a + (b - a) * i / n, sg) for i in range(n + 1)], 2.0)
        w, t = Alt(sg), 9.5
        weg("Freitreppe", [geh(157.4, sg), w(-1.9, 8.6, w.y0), w(-.8, t, w.y0)] + [w(x, t, w.linie(x)) for x in (0, w.l, w.p, w.ende)] + [w(w.ende + 1.2, t, -99), frei(141.6, sg * 12.4), frei(143.5, sg * 14.6), frei(158.0, sg * 15), frei(171.5, sg * 15)], 1.4)
        w, d = Neu(sg), 1.4
        for z in (-1, 1):                                       # -1 innen, 1 außen
            weg("Carolatreppe", [geh(S1 + .5, sg), w(9.4, -2.2, w.platz(9.4, 2.2))] + [w(18 + z * (w.oben + .85), v, w.y0) for v in (-1.4, .4)] + [w(18 + z * x, d, w.linie(x)) for x in (w.oben + .3, w.oben, w.pod)] + [w(18, d, w.yp)], 1.0)
        weg("Carolatreppe", [w(18, d, w.yp), w(18, w.tb, w.yp), w(18, w.tb + 2.56, K.N_BODEN), frei(486.0, sg * 18), frei(478.0, sg * 14), frei(470.0, sg * 7), frei(468.0, 0)], 1.8)
    return o


def begehbar():
    """Kollisionsflächen, die im ausgedünnten Netz fehlen: Podeste, Treppenläufe als Schräge auf halber Stufenhöhe, Vorplatz und die
    Brüstungen an den Treppen. Vierecke aus Weltpunkten [x, z, y]"""
    o = []
    vier = lambda *p: o.append([welt(v) for v in p])

    def wand(p, h):                                             # Brüstung über der Linie p, 0,25 m unter dem Fuß beginnend
        for a, b in zip(p, p[1:]):
            vier(a - UP * .25, b - UP * .25, b + UP * h, a + UP * h)
    for sg in (-1, 1):
        for s, d in ((S0, -1), (S1, 1)):                        # Absenkung der Gehwege, wie bau.absenkung
            f = lambda t, u: C.W(s + d * u, sg * t, A.fahrbahn(s) + B.GEH - .015 * (8 - t) - C.ABSENKUNG[1] * u)
            vier(f(4.83, -.1), f(8, -.1), f(8, C.ABSENKUNG[0]), f(4.83, C.ABSENKUNG[0]))        # 0,1 m unter das Deck, sonst bleibt eine offene Fuge
        w = Alt(sg)
        t0, t1 = K.A_T[0] - .05, K.A_T[1]
        X = [-4.4, 0, w.l - .15, w.p, w.ende - .15]
        H = [w.y0, w.y0, w.y1, w.y1, K.A_BODEN]
        for i in range(4):
            vier(w(X[i], t0, H[i]), w(X[i + 1], t0, H[i + 1]), w(X[i + 1], t1, H[i + 1]), w(X[i], t1, H[i]))
        wand([w(x, t1 - .15, w.linie(max(x, 0))) for x in (-4.0, 0, w.l, w.p, w.ende)], 1.0)
        w = Neu(sg)
        for t, u in zip((7.95, 9, 10, 11, 12), (9, 10, 11, 12, K.N_ENDE)):
            r = lambda t: w.platz(t, 3.0)
            vier(w(t, -3, r(t)), w(u, -3, r(u)), w(u, -4.4, r(u)), w(t, -4.4, r(t)))
            vier(w(t, -4.4, r(t)), w(u, -4.4, r(u)), w(u, -8, r(u) - .27), w(t, -8, r(t) - .27))
            for d, e in ((-.05, 1.5), (1.5, 3.0)):
                vier(w(t, -d, w.platz(t, d)), w(u, -d, w.platz(u, d)), w(u, -e, w.platz(u, e)), w(t, -e, w.platz(t, e)))
        for z in (-1, 1):
            q = lambda x, d, y: w(18 + z * x, d, y)
            vier(q(w.oben, -.05, w.y0), q(w.aus, -.05, w.y0), q(w.aus, w.tb, w.y0), q(w.oben, w.tb, w.y0))
            vier(q(w.pod + .15, 0, w.yp), q(w.oben, 0, w.y0), q(w.oben, w.tb, w.y0), q(w.pod + .15, w.tb, w.yp))
            wand([q(w.pod + .1, w.tb - .1, w.yp), q(w.oben, w.tb - .1, w.y0), q(w.aus - .1, w.tb - .1, w.y0), q(w.aus - .1, 0, w.y0)], 1.0)
        vier(w(18 - w.pod - .15, -.95, w.yp), w(18 + w.pod + .15, -.95, w.yp), w(18 + w.pod + .15, w.tb, w.yp), w(18 - w.pod - .15, w.tb, w.yp))
        vier(w(18 - w.pod, w.tb - .1, w.yp), w(18 + w.pod, w.tb - .1, w.yp), w(18 + w.pod + .95, w.tb + 2.5, K.N_BODEN), w(18 - w.pod - .95, w.tb + 2.5, K.N_BODEN))
        # Brüstung um die Ecke auf die Flügelmauer, offen an den Austritten, über der Nische geschlossen
        ecke = [C.W(493.0, sg * 8, w.y0), C.W(495.9, sg * 8, w.y0)] + [C.W(495.9 + 1.1 * math.sin(a), sg * (9.1 - 1.1 * math.cos(a)), w.y0) for a in (.5, 1.05, math.pi / 2)]
        wand(ecke + [w(18 - w.aus - .05, 0, w.y0)], 1.02)
        for a, b, h in ((18 - w.oben - .05, 18 + w.oben + .05, 1.02), (18 + w.aus + .05, K.N_ENDE, 1.02)):
            wand([w(a, 0, w.y0), w(b, 0, w.y0)], h)
    return o


def pruefen(c, n):
    schnitt = lambda a, b, p, q: (lambda d: d and 0 <= ((p[0] - a[0]) * (q[1] - p[1]) - (p[1] - a[1]) * (q[0] - p[0])) / d <= 1 and 0 <= ((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / d <= 1)((b[0] - a[0]) * (q[1] - p[1]) - (b[1] - a[1]) * (q[0] - p[0]))
    for e in n["kanten"]:
        p = e["pts"]
        steig = max(abs(b[2] - a[2]) / max(math.dist(a[:2], b[:2]), .01) for a, b in zip(p, p[1:]))
        kr = []
        for a, b, d in zip(p, p[1:], p[2:]):
            w = abs((math.atan2(d[1] - b[1], d[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)
            kr.append((math.dist(a[:2], b[:2]) + math.dist(b[:2], d[:2])) / 2 / max(w, 1e-6))
        quer = [(g["name"] or g["cls"], g["wid"]) for g in c["graph"]["edges"] if not e["bridge"] and any(schnitt(a, b, x, y) for a, b in zip(p, p[1:]) for x, y in zip(g["pts"], g["pts"][1:]))]
        print("%d -> %d  %5.1f m  Steigung %.1f %%  Halbmesser >= %.0f m  %s%s" % (e["a"], e["b"], e["len"], steig * 100, min(kr) if kr else 9999, "Brücke " if e["bridge"] else "", quer))


if __name__ == "__main__":
    c, n = netz()
    pruefen(c, n)
    if len(sys.argv) > 1:
        json.dump(n, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
        print("geschrieben:", sys.argv[1], os.path.getsize(sys.argv[1]))
