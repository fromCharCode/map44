"""Am Lerchenberg 23, 21 und 19: Häuserzeile der Reformzeit südöstlich des Eckhauses 25, am nördlichen Ende der Burgkstraße.

Belege: Straßenbilder von 2017 (KartaView), Kamera an Hauskanten, Fallrohren und Dachkante angepasst (rund 3 von 4000 Bildpunkten), Orthophotos 2018 und 2021 für die Lage der Achsen, DOM1 und LoD2 für die Dächer.
Entlang der stark verkürzt gesehenen Fronten sind die Bilder nur auf 0,2 bis 0,5 m genau, Höhen auf rund 0,1 m.
"""
import math

import numpy as np

from bau import leibung, umlauf, wand
from haus import UP, d, e, flaeche, kiste, oeffnung, rahmen, scheibe, st
from modern import zwerchgiebel
from nachbarn import fallrohre
from platz import dachfenster, konsole
from zeile import brandwand, innen

ST, WS, ZG = "Sandstein", "Fensterweiss", "KlinkerZiegel"
A, B, C, D = (-2315.1, 137.13), (-2307.29, 148.18), (-2300.57, 158.33), (-2293.24, 169.04)


def spitz(x, b, yk, yb, hoch, n=8):
    """Öffnung mit Spitzbogen: Kämpfer yk, Stich hoch"""
    r = (b * b / 4 + hoch * hoch) / b                                      # Kreisbögen mit Mittelpunkt auf der Kämpferlinie
    w = math.atan2(hoch, r - b / 2)
    li = [(x - b / 2 + r - r * math.cos(w * i / n), yk + r * math.sin(w * i / n)) for i in range(n + 1)]
    return {"oben": li[:-1] + [(x, yk + hoch)] + [(2 * x - a, y) for a, y in li[:-1][::-1]], "yb": yb}


def nur(g, **k):
    """Achse, die nur im Geschoss g eine Öffnung hat"""
    x = k.pop("x")
    return {"x": x, "je": {**{i: dict(art="-") for i in range(5)}, g: {"art": "e", **k}}}


def bogenrahmen(h, s, f, o, breit, stoff, vor_=0.03, unten=None, bank=True):
    """Rahmen gleicher Breite um eine Öffnung mit Bogen, unten: Fuß des Rahmens"""
    n, R = h.netze[s], rahmen(h, f)
    y0 = o["yb"] if unten is None else unten
    k = [(o["oben"][0][0], y0)] + list(o["oben"]) + [(o["oben"][-1][0], y0)]
    k = [p for i, p in enumerate(k) if i == 0 or math.dist(p, k[i - 1]) > 1e-4]
    if s == 2:
        k = k[:1] + k[1:-1:2] + k[-1:]
    aus = []
    for i, p in enumerate(k):
        v_ = [np.subtract(k[j + 1], k[j]) / math.dist(k[j + 1], k[j]) for j in (i - 1, i) if 0 <= j < len(k) - 1]
        m = [np.array([-w[1], w[0]]) for w in v_]
        g = m[0] if len(m) == 1 else (m[0] + m[1]) / max(1 + m[0] @ m[1], 0.35)
        aus.append(tuple(np.asarray(p) + g * breit))
    for p, q, a, b in zip(k, k[1:], aus, aus[1:]):
        flaeche(n, stoff, [R.p(*p, -vor_), R.p(*q, -vor_), R.p(*b, -vor_), R.p(*a, -vor_)], st(0.45, 0.0), R.a)
        if s < 2:
            m = R.p(*((np.asarray(a) + b) / 2), 0) - R.p(*((np.asarray(p) + q) / 2), 0)
            flaeche(n, stoff, [R.p(*a, -vor_), R.p(*b, -vor_), R.p(*b, 0.0), R.p(*a, 0.0)], st(0.45, 0.0), m)
            flaeche(n, stoff, [R.p(*p, -vor_), R.p(*q, -vor_), R.p(*q, 0.0), R.p(*p, 0.0)], st(0.38, 0.0, 0.8), -m)
    if bank and s < 2:
        kiste(n, ST, R, k[0][0] - breit - 0.04, k[-1][0] + breit + 0.04, y0 - 0.13, y0, -0.11, 0.0, st(0.6, 0.0))


def bogenfenster(art, breit=0.17, stoff=ST, tief=0.17):
    """Einsatz für art="loch": Fenster in einer Öffnung mit Bogen"""
    def bau(h, s, R, o):
        n = h.netze[s]
        if s < 2:
            leibung(n, stoff, R, o, tief, st(0.38, 0.0, 0.78))
        scheibe(n, R, o, s, WS, (3, o["oben"][0][0], o["yb"]), art, tief=tief if s < 2 else -0.003)
    return bau


def klebdach(h, s, f, x0, x1, yt, yw, vor_, li=0.25, re=0.25, stoff="Biberschwanz", fuss=0.30):
    """Kleines Pultdach vor der Wand über einem Wandgesims: Traufe yt im Abstand vor_, Anschluss an die Wand yw. li, re: Walm an den Enden, 0 an der Nachbarwand"""
    n, R = h.netze[s], rahmen(h, f)
    a, b, c, g = R.p(x0, yt, -vor_), R.p(x1, yt, -vor_), R.p(x1 - re, yw, 0.0), R.p(x0 + li, yw, 0.0)
    flaeche(n, stoff, [a, b, c, g], st(0.45, 1.0), UP + R.a)
    for x, p, q, vz in ((x0, a, g, -1), (x1, b, c, 1)):
        flaeche(n, stoff, [R.p(x, yt, 0.0), p, q], st(0.42, 1.0), R.u * vz + UP * 0.2)
    if s == 2:
        flaeche(n, ST, [R.p(x0, yt, 0.0), R.p(x1, yt, 0.0), b, a], st(0.35, 0.0, 0.7), -UP)
        return
    kiste(n, "Rinne", R, x0 - 0.02, x1 + 0.02, yt - 0.09, yt + 0.012, -vor_ - 0.06, -vor_ + 0.06, st(0.4, 0.0))
    kiste(n, WS, R, x0, x1, yt - 0.10, yt - 0.02, -vor_ + 0.06, 0.0, st(0.45, 0.0, 0.8))
    kiste(n, ST, R, x0 + 0.10, x1 - 0.10, yt - fuss, yt - 0.10, -vor_ * 0.5, 0.0, st(0.5, 0.0, 0.85))


def ueberstand(h, f, stuecke, steig, wand_, vor_=0.42):
    """Dachstreifen vor der Wand: stuecke [(x0, x1)], Dachhöhe wand_ über der Wandflucht. Hängt die Flächen an das Dach des Hauses"""
    aus = []
    for x0, x1 in stuecke:
        P = [(*innen(f, x, t), wand_ + steig * t) for x, t in ((x0, -vor_), (x1, -vor_), (x1, 0.03), (x0, 0.03))]
        for i in (1, 2):
            aus += [w for x, z, y in (P[0], P[i], P[i + 1]) for w in (x, y, z)]
    h.haupt["roof"] = list(h.haupt["roof"]) + aus


def traufkasten(h, s, f, stuecke, y, vor_=0.42, unten=0.30):
    """Kastengesims und Rinne unter dem Dachüberstand"""
    n, R = h.netze[s], rahmen(h, f)
    for x0, x1 in stuecke:
        if s == 2:
            flaeche(n, ST, [R.p(x0, y - 0.05, 0.0), R.p(x1, y - 0.05, 0.0), R.p(x1, y - 0.05, -vor_), R.p(x0, y - 0.05, -vor_)], st(0.35, 0.0, 0.7), -UP)
            continue
        kiste(n, ST, R, x0, x1, y - 0.11, y - 0.02, -vor_ + 0.02, 0.0, st(0.45, 0.0, 0.85))
        kiste(n, ST, R, x0, x1, y - unten, y - 0.11, -0.12, 0.0, st(0.5, 0.0, 0.85))
        kiste(n, "Rinne", R, x0, x1, y - 0.07, y + 0.05, -vor_ - 0.10, -vor_ + 0.02, st(0.4, 0.0))


def lerchenberg23(h):
    """Am Lerchenberg 23: grün verputztes Mietshaus der Reformzeit mit Sandsteinerdgeschoss, Spitzbogenfenstern unter Ziegelbögen, getrepptem Ziegelgiebel über der Haustür, zwei Balkonen mit dunkelgrüner Bretterbrüstung,
    Rundbogenfenstern im ersten und Dreiecksverdachungen im zweiten Obergeschoss, rotem Dachstreifen und grauem Flachdach. Belegt: alles bis zur fünften Achse, Lage der sechsten Achse und das Ziegeldach rechts über dem ersten Obergeschoss,
    siehe lerchenberg23.py. ANNAHME: Fenster unter diesem Dach (von der Straße verdeckt), schmales Fenster rechts der Haustür, Teilung der Fenster, Hofseite"""
    T, GR, H, F, L = 13.72, "PutzGruen", "Tuergruen", (B, A), math.dist(A, B)
    ax = (1.02, 3.25, 5.35, 7.55, 9.80, 11.90)
    eg = [spitz(x, b, 2.72, 1.63, 0.70) for x, b in ((1.30, 0.74), (3.30, 0.74), (5.35, 0.74), (9.55, 0.62))]
    rund = [oeffnung(x, 0.76, 4.92, 6.60, "rund") for x in (1.20,)] + [oeffnung(5.40, 0.76, 4.92, 6.60, "rund")]
    tuer1 = oeffnung(3.25, 0.80, 4.08, 6.60, "rund")
    gross = oeffnung(8.70, 1.95, 4.92, 6.78, "korb")
    drei = oeffnung(2.15, 1.25, 8.15, 9.93, "rund")
    portal = spitz(7.45, 1.15, 2.72, 0.32, 0.82)
    h.front(*F, dict(sockel=1.47, sockelstoff=ST, stein=ST, rahmen=WS, teilung="kreuz", b=0.80, oben=T - 0.12, steilbis=False, baender=[(4.72, 0.13, 0.05), (13.18, 0.12, 0.05)], reihen=[
        dict(y=1.0, stoff=GR), dict(y=4.05, stoff=GR, br=0.87, fh=1.68, gw=0.17), dict(y=7.30, stoff=GR, br=0.85, fh=1.66, gw=0.17), dict(y=10.50, stoff=GR, br=0.88, fh=1.60, gw=0.18)], achsen=[
        *[nur(3, x=x, **(dict(br=0.03, fh=2.45) if i == 2 else {})) for i, x in enumerate(ax)],
        *[nur(2, x=x, **(dict(dach="dreieck") if x in (7.55, 9.80) else {})) for x in (5.35, 7.55, 9.80, 11.90)],
        nur(0, x=11.85, doppel=True, b=0.62, br=0.72, fh=1.60, teilung="T"), nur(1, x=11.85, doppel=True, b=0.72),
        *[nur(0, x=0.0, art="loch", o=o, bau=bogenfenster("T")) for o in eg], *[nur(1, x=0.0, art="loch", o=o, bau=bogenfenster("kreuz")) for o in rund + [tuer1]],
        nur(1, x=0.0, art="loch", o=gross, bau=bogenfenster("drei")), nur(2, x=0.0, art="loch", o=drei, bau=bogenfenster("drei")), nur(0, x=0.0, art="loch", o=portal, bau=eingang)]))

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, F)
        h.traufgesims(s, [B, A], T, vor_=0.42, ende=0.20, hoch=0.40)
        for o in eg:                              # Werksteinrahmen bis zum Kämpfer, darüber Ziegelbogen
            bogenrahmen(h, s, F, o, 0.17, ST, 0.03, bank=False)
            m, b = (o["oben"][0][0] + o["oben"][-1][0]) / 2, o["oben"][-1][0] - o["oben"][0][0]
            bogenrahmen(h, s, F, spitz(m, b + 0.34, 2.72, 2.60, 0.70 + 0.17), 0.24, ZG, 0.045, 2.60, bank=False)
        if s < 2:                                 # Sandstein zwischen Sockel und Kämpfer
            grenzen = sorted([(o["oben"][0][0] - 0.17, o["oben"][-1][0] + 0.17) for o in eg + [portal]] + [(11.85 - 0.90, 11.85 + 0.90)])
            x = 0.0
            for a, b in grenzen + [(L, L)]:
                if a - x > 0.05:
                    kiste(n, ST, R, x, a, 1.50, 2.95, -0.02, 0.0)
                    kiste(n, ST, R, x, a, 2.95, 3.07, -0.06, 0.0)
                x = b
        for a, b, y in [(o["oben"][0][0], o["oben"][-1][0], o["yb"]) for o in eg] + [(11.85 - 0.73, 11.85 + 0.73, 1.60)]:
            kiste(n, ST, R, a - 0.17, b + 0.17, 1.47, y, -0.05 if s < 2 else -0.01, 0.0)
        for o in rund + [tuer1, gross, drei]:
            bogenrahmen(h, s, F, o, 0.17, ST, 0.035)
        # Haustür: Ziegelgiebel in Stufen, Kämpfergesims
        bogenrahmen(h, s, F, portal, 0.15, ST, 0.05, 0.30, bank=False)
        stufen, x = [(1.12, 3.02, 3.36), (0.92, 3.36, 3.62), (0.70, 3.62, 3.88), (0.46, 3.88, 4.12), (0.23, 4.12, 4.50)], 7.45
        li = [p for w, u, o in stufen for p in ((x - w, u), (x - w + 0.002, o))][1:]
        ko = li + [(2 * x - a, y) for a, y in li[::-1]]
        h.feld(s, *F, ([(ko[0][0], 3.02), (ko[-1][0], 3.02)], ko, [spitz(x, 1.45, 3.02, 3.02, 0.67)]), ZG, 0.03)
        if s < 2:
            for (w, u, o), i in zip(stufen, (0.92, 0.70, 0.46, 0.23, 0.0)):
                for a, b in ((x - w, x - i), (x + i, x + w)) if i else ((x - w, x + w),):
                    kiste(n, "Biberschwanz", R, a - 0.03, b + 0.03, o, o + 0.05, -0.09, 0.0)
        # Balkone mit senkrechter Bretterbrüstung
        for x0, x1, y in ((2.05, 4.45, 4.02), (4.12, 6.58, 10.45)):
            kiste(n, ST, R, x0, x1, y - 0.22, y, -1.0, 0.0, st(0.5, 0.0))
            for c in (x0 + 0.38, x1 - 0.38):
                if s < 2:
                    konsole(n, R, c, y - 0.22, 0.86, s, 0.26, 0.62)
            for a, b, t0, t1 in ((x0 + 0.02, x1 - 0.02, -0.99, -0.93), (x0 + 0.02, x0 + 0.08, -0.93, 0.0), (x1 - 0.08, x1 - 0.02, -0.93, 0.0)):
                kiste(n, H, R, a, b, y, y + 0.92, t0, t1, st(0.42))
                if s < 2:
                    kiste(n, H, R, a - 0.03, b + 0.03, y + 0.92, y + 0.98, t0 - 0.03, t1 + 0.03, st(0.5, 0.0))
            for x_ in (x0 + 0.08, x1 - 0.08):     # Innenseiten der Brüstung
                flaeche(n, H, [R.p(x_, y, -0.93), R.p(x_, y, 0.0), R.p(x_, y + 0.92, 0.0), R.p(x_, y + 0.92, -0.93)], st(0.35), R.u * (1 if x_ < (x0 + x1) / 2 else -1))
            flaeche(n, H, [R.p(x0 + 0.08, y, -0.93), R.p(x1 - 0.08, y, -0.93), R.p(x1 - 0.08, y + 0.92, -0.93), R.p(x0 + 0.08, y + 0.92, -0.93)], st(0.35), -R.a)
            if s == 0:
                k = 15
                for i in range(1, k):             # Fugen der Bretter
                    x_ = x0 + (x1 - x0) * i / k
                    kiste(n, "Fensterdunkel", R, x_ - 0.008, x_ + 0.008, y + 0.05, y + 0.90, -0.996, -0.99)
        klebdach(h, s, F, 10.35, L - 0.12, 7.38, 7.98, 0.50, 0.45, 0.45)
        dachfenster(h, s, F, 13.86, 0.99, [(2.4, 0.9), (6.2, 0.9), (10.6, 0.9)], b=0.60, hoch=0.70)
        if s < 2:                                 # Schneefang
            n.rohr("Eisengrau", [R.p(0.2, 14.30, 0.10), R.p(L - 0.2, 14.30, 0.10)], 0.018, 4, enden=False)
            n.rohr("Eisengrau", [R.p(0.2, 14.44, 0.10), R.p(L - 0.2, 14.44, 0.10)], 0.018, 4, enden=False)
        fallrohre(h, s, F, (0.10,), T)
        c = h.lokal((-2311.2, 150.3))
        n.quader(ZG, np.array([c[0], 17.1, c[1]]), (0.55, 1.3, 0.8), np.array([1.0, 0.0, 0.0]))
    return dict(traufe=T, dach="Biberschwanz", flachstoff="Dachbahn", mansarde=False, rueckwand=GR, rueckreihen=(0.9, 4.05, 7.3, 10.5), zutaten=[oben])


def eingang(h, s, R, o):
    """Dunkelgrüne Haustür mit Kämpfer und Spitzbogenoberlicht"""
    n = h.netze[s]
    x0, x1, y0 = o["oben"][0][0], o["oben"][-1][0], o["yb"]
    t = 0.30 if s < 2 else -0.003
    if s < 2:
        leibung(n, ST, R, o, t, st(0.35, 0.0, 0.78))
    k = [(x0, y0), (x1, y0), (x1, 2.62), (x0, 2.62)]
    flaeche(n, "Tuergruen", [R.p(a, b, t) for a, b in k], (1, 0, 0.3, 1), R.a)
    oben_ = {"oben": o["oben"], "yb": 2.72}
    scheibe(n, R, oben_, s, WS, (5, x0, y0), "einfach", tief=t)
    if s < 2:
        kiste(n, ST, R, x0, x1, 2.60, 2.74, t - 0.10, t, st(0.45, 0.0))
        m = (x0 + x1) / 2
        for a, b in ((x0 + 0.08, m - 0.04), (m + 0.04, x1 - 0.08)):
            for u, w in ((0.15, 0.85), (1.0, 2.05)):
                kiste(n, "Tuergruen", R, a + 0.06, b - 0.06, y0 + u, y0 + w, t - 0.03, t)
        kiste(n, "Sockelstein", R, x0 - 0.12, x1 + 0.12, y0 - 0.75, y0, -0.32, t)


def lerchenberg21(h):
    """Am Lerchenberg 21: weiß verputztes Mietshaus mit Sandsteingewänden, hohem Giebel links, rechts daneben drittes Obergeschoss hinter Schiefer mit ausgestelltem Fuß, rotem Satteldach und kleiner Schieferhaube über der grünen Haustür.
    Belegt: gesamte Straßenfront (Straßenbild 2017), siehe lerchenberg23.py. ANNAHME: Teilung der Bogenfenster links, Hofseite"""
    F, L, W_, T = (C, B), math.dist(B, C), "Putzweiss", 13.62
    GL, GR_ = 1.15, 6.42                          # Giebelwand
    steig, wand_ = 0.807, 13.70
    bogen1, bogen2 = oeffnung(2.20, 1.70, 4.98, 6.86, "korb"), oeffnung(2.10, 1.70, 8.12, 10.05, "korb")
    lang = lambda g, x, **k: nur(g, x=x, doppel=True, b=0.58, **k)                                    # noqa: E731
    h.front(*F, dict(sockel=0.95, sockelstoff=W_, stein=ST, rahmen=WS, teilung="kreuz", b=0.72, oben=T, steilbis=False, frei=[(GL, GR_)], reihen=[
        dict(y=0.6, stoff=W_, br=1.38, fh=1.54, gw=0.17), dict(y=4.1, stoff=W_, br=0.88, fh=1.62, gw=0.18), dict(y=7.2, stoff=W_, br=0.90, fh=1.58, gw=0.18), dict(y=10.55, stoff=W_, br=0.68, fh=1.56, gw=0.18)], achsen=[
        *[nur(0, x=x) for x in (1.55, 4.10, 8.65, 11.05)], nur(0, x=6.50, art="tuer", b=0.98, ab=0.25, bis=2.66, tuer="Tuergruen"),
        nur(1, x=0.0, art="loch", o=bogen1, bau=bogenfenster("drei")), nur(2, x=0.0, art="loch", o=bogen2, bau=bogenfenster("drei")),
        *[lang(1, x) for x in (4.95, 7.50, 10.20)], *[lang(2, x) for x in (4.90, 7.50, 10.20)], *[lang(3, x) for x in (2.40, 4.85)],
        nur(3, x=7.85, doppel=True, b=0.52, gewaende=None), nur(3, x=10.35, drilling=True, b=0.50, b2=0.50, luft=0.17, gewaende=None)]))
    ueberstand(h, F, [(0.0, GL - 0.12), (GR_ + 0.12, L)], steig, wand_)

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, F)
        traufkasten(h, s, F, [(0.0, GL - 0.12), (GR_ + 0.12, L)], wand_ - 0.42 * steig, unten=0.26)
        m, w = (GL + GR_) / 2, (GR_ - GL) / 2
        o = [oeffnung(m + 0.10 + vz * 0.36, 0.52, 14.26, 15.60) for vz in (-1, 1)]
        zwerchgiebel(h, s, F, m, w, T - 0.02, 14.15, 18.20, (18.20 - wand_) / steig + 0.1, W_, "Biberschwanz", [(x, "kreuz") for x in o], WS, W_, steig, wand_, 0.10)
        if s < 2:
            x0, x1 = spanne(o)
            h.pilaster(s, *F, [(x0 - 0.17, x0, 14.26, 15.60), (x1, x1 + 0.17, 14.26, 15.60), (x0 - 0.17, x1 + 0.17, 15.60, 15.77), (o[0]["oben"][1][0], o[1]["oben"][0][0], 14.26, 15.60)], ST, 0.045)
            h.pilaster(s, *F, [(x0 - 0.22, x1 + 0.22, 14.13, 14.26)], ST, 0.11)
            for g in (bogen1, bogen2):
                bogenrahmen(h, s, F, g, 0.19, ST, 0.045)
            kiste(n, ST, R, 6.05, L - 0.02, 3.90, 4.05, -0.07, 0.0)
            kiste(n, ST, R, 6.05, L - 0.02, 3.80, 3.90, -0.03, 0.0)
        # Schiefer, unten ausgestellt über der Wand
        offen = [oeffnung(7.85 + vz * 0.37, 0.52, 11.23, 12.79) for vz in (-1, 1)] + [oeffnung(10.35 + vz * 0.67, 0.50, 11.23, 12.79) for vz in (-1, 0, 1)]
        for a, b, lo in ((0.0, GL, []), (GR_, L, offen)):
            h.feld(s, *F, ([(a, 10.90), (b, 10.90)], [(a, T), (b, T)], lo), "Schieferplatte", 0.02)
        for a, b in ((0.0, GL), (GR_ - 0.18, L)):
            flaeche(n, "Schieferplatte", [R.p(a, 10.12, -0.20), R.p(b, 10.12, -0.20), R.p(b, 10.98, -0.022), R.p(a, 10.98, -0.022)], st(0.45, 1.0), R.a)
            for x, vz in ((a, -1), (b, 1)):
                flaeche(n, "Schieferplatte", [R.p(x, 10.12, 0.0), R.p(x, 10.12, -0.20), R.p(x, 10.98, -0.022), R.p(x, 10.98, 0.0)], st(0.42), R.u * vz)
            flaeche(n, ST, [R.p(a, 10.12, 0.0), R.p(b, 10.12, 0.0), R.p(b, 10.12, -0.20), R.p(a, 10.12, -0.20)], st(0.35, 0.0, 0.7), -UP)
        # Schieferhaube über der Haustür
        x, y0, y1, t = 6.50, 2.92, 3.76, 0.52
        P = [R.p(x - 1.25, y0, -t), R.p(x + 1.25, y0, -t), R.p(x + 0.85, y1, 0.0), R.p(x - 0.85, y1, 0.0)]
        flaeche(n, "Schieferplatte", P, st(0.45, 1.0), UP + R.a)
        for x_, p, q, vz in ((x - 1.25, P[0], P[3], -1), (x + 1.25, P[1], P[2], 1)):
            flaeche(n, "Schieferplatte", [R.p(x_, y0, 0.0), p, q], st(0.42, 1.0), R.u * vz + UP * 0.2)
        kiste(n, ST, R, x - 1.22, x + 1.22, y0 - 0.12, y0 - 0.01, -t + 0.03, 0.0, st(0.5, 0.0))
        dachfenster(h, s, F, wand_, steig, [(9.1, 1.6), (11.0, 3.4)], b=0.70, hoch=0.85)
        brandwand(h, s, (B, (-2317.68, 155.08)), 12.5, 12.6, lambda p: giebelhoehe(math.dist(p, B)), W_)
        fallrohre(h, s, F, (L - 0.12,), T)
        c = innen(F, 8.3, 6.3)
        n.quader(ZG, np.array([h.lokal(c)[0], 18.9, h.lokal(c)[1]]), (0.55, 1.5, 0.75), np.array([1.0, 0.0, 0.0]))
    giebelhoehe = lambda t: 13.68 + 0.807 * t if t < 6.32 else 18.78 - 0.565 * (t - 6.32)             # noqa: E731
    return dict(traufe=T, dach="Biberschwanz", mansarde=False, rueckwand=W_, rueckreihen=(0.9, 4.1, 7.2, 10.35), zutaten=[oben], dachloch=[(F, GL + 0.25, GR_ - 0.25, 0.5)])


def spanne(o):
    return min(p[0] for q in o for p in q["oben"]), max(p[0] for q in o for p in q["oben"])


def standerker(h, s, f, m, y0, y1, geschosse, stoff, b=2.45, vorn=1.25, vor_=0.72):
    """Dreiseitiger Erker auf profiliertem Fuß mit Schieferhaube. geschosse: [(Sohle, Sturz)]"""
    n, R = h.netze[s], rahmen(h, f)
    P = [innen(f, m - b / 2, 0.02), innen(f, m - vorn / 2, -vor_), innen(f, m + vorn / 2, -vor_), innen(f, m + b / 2, 0.02)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        r, l_ = rahmen(h, (p, q)), math.dist(p, q)
        o = [oeffnung(l_ / 2, 0.74 if i == 1 else 0.60, u, w) for u, w in geschosse]
        wand(n, stoff, r, [(0, y0), (l_, y0)], [(0, y1), (l_, y1)], o, st(0.42))
        for k, w in enumerate(o):
            if s < 2:
                leibung(n, stoff, r, w, 0.10, st(0.4, 0.0, 0.8))
            scheibe(n, r, w, s, WS, (k, i, m), "T", tief=0.10 if s < 2 else -0.003)
            if s < 2:                             # Brüstungsfeld
                kiste(n, stoff, r, l_ / 2 - (0.40 if i == 1 else 0.32), l_ / 2 + (0.40 if i == 1 else 0.32), w["yb"] - 0.62, w["yb"] - 0.16, -0.025, 0.0)
                kiste(n, WS, r, l_ / 2 - (0.44 if i == 1 else 0.36), l_ / 2 + (0.44 if i == 1 else 0.36), w["yb"] - 0.09, w["yb"], -0.06, 0.0)
    ring = [h.lokal(p) for p in P]
    zug = lambda prof: umlauf(n, WS, ring, prof if s < 2 else [prof[0], prof[len(prof) // 2], prof[-1]], st(0.5, 0.0, 0.9), offen=True)                      # noqa: E731
    zug([(-0.30, y0 - 0.34), (-0.12, y0 - 0.26), (-0.04, y0 - 0.12), (0.08, y0 - 0.06), (0.08, y0 + 0.05), (0.0, y0 + 0.10)])
    zug([(0.0, geschosse[1][0] - 1.12), (0.08, geschosse[1][0] - 1.04), (0.08, geschosse[1][0] - 0.94), (0.0, geschosse[1][0] - 0.88)])
    zug([(0.0, y1 - 0.26), (0.06, y1 - 0.20), (0.16, y1 - 0.08), (0.18, y1), (0.0, y1 + 0.04)])
    flaeche(n, WS, [R.p(m - b / 2, y0 - 0.34, 0.0), R.p(m + b / 2, y0 - 0.34, 0.0), R.p(m + vorn / 2 - 0.1, y0 - 0.34, -vor_ + 0.28), R.p(m - vorn / 2 + 0.1, y0 - 0.34, -vor_ + 0.28)], st(0.35, 0.0, 0.6), -UP)
    # Haube: drei Schieferflächen bis an die Wand
    A_ = [R.p(m - b / 2 - 0.20, y1 + 0.02, 0.0), R.p(m - vorn / 2 - 0.10, y1 + 0.02, -vor_ - 0.18), R.p(m + vorn / 2 + 0.10, y1 + 0.02, -vor_ - 0.18), R.p(m + b / 2 + 0.20, y1 + 0.02, 0.0)]
    M = [R.p(m - 0.52, y1 + 0.50, -0.42), R.p(m + 0.52, y1 + 0.50, -0.42)]
    S_ = R.p(m, y1 + 1.10, 0.0)
    for V, aus in (([A_[0], A_[1], M[0]], -R.u), ([A_[0], M[0], S_], UP - R.u), ([A_[1], A_[2], M[1], M[0]], R.a), ([M[0], M[1], S_], UP + R.a), ([A_[2], A_[3], M[1]], R.u), ([M[1], A_[3], S_], UP + R.u)):
        flaeche(n, "Schieferplatte", V, st(0.45, 1.0), aus + UP * 0.2)


def lerchenberg19(h):
    """Am Lerchenberg 19: beige verputztes, fast spiegelgleiches Mietshaus mit Giebel in der Mitte, dreiseitigem Erker mit Schieferhaube über zwei Geschossen, kleinen Ziegeldächern über den äußeren Achsen und braunem Satteldach.
    Belegt: gesamte Straßenfront (Straßenbilder 2017), siehe lerchenberg23.py. ANNAHME: Tiefe des Erkers, Hofseite"""
    F, L, BE, HE = (D, C), math.dist(C, D), "Putzcreme", "Attika"
    steig, wand_ = 0.805, 14.75
    T = round(wand_ - 0.42 * steig, 2)
    h.front(*F, dict(sockel=0.95, sockelstoff="Sockelstein", stein=HE, rahmen=WS, teilung="kreuz", b=0.72, oben=T, steilbis=False, frei=[(3.2, 9.8)], baender=[(13.98, 0.16, 0.06)], reihen=[
        dict(y=0.6, stoff=BE, br=1.42, fh=1.62, gw=0.15), dict(y=4.4, stoff=BE, br=0.90, fh=1.72, gw=0.16), dict(y=7.7, stoff=BE, br=0.92, fh=1.72, gw=0.16), dict(y=10.9, stoff=BE, br=0.98, fh=1.68, gw=0.16)], achsen=[
        *[nur(0, x=x) for x in (1.70, 3.90, 8.70, 11.35)], nur(0, x=6.45, art="tuer", b=1.10, ab=0.30, bis=3.62, tuer="Holzrot"),
        *[nur(g, x=x, doppel=True, b=0.70) for g in (1, 2) for x in (1.62, 11.42)], *[nur(g, x=8.40, b=1.02) for g in (1, 2)],
        nur(3, x=1.70, b=0.92), nur(3, x=11.30, b=0.92), *[nur(3, x=x, doppel=True, b=0.52) for x in (4.70, 8.40)]]))
    ueberstand(h, F, [(0.0, L)], steig, wand_)

    def oben(h, s):
        n, R = h.netze[s], rahmen(h, F)
        traufkasten(h, s, F, [(0.0, L)], T, unten=0.26)
        zwerchgiebel(h, s, F, 6.5, 3.25, T + 0.02, 14.62, 18.05, (18.05 - wand_) / steig + 0.1, BE, "Dachstein", [], WS, HE, steig, wand_, 0.32)
        a = (18.05 - 14.62) / 3.25                # heller Ortgang
        for vz in (-1, 1):
            u, o = (6.5 + vz * 3.57, 14.62 - a * 0.32), (6.5, 18.05)
            flaeche(n, HE, [R.p(u[0], u[1] + 0.02, -0.32), R.p(o[0], o[1] + 0.02, -0.32), R.p(o[0], o[1] + 0.02, 0.0), R.p(u[0], u[1] + 0.02, 0.0)], st(0.42, 0.0, 0.9), -UP)
            flaeche(n, HE, [R.p(u[0], u[1] - 0.05, -0.325), R.p(o[0], o[1] - 0.05, -0.325), R.p(o[0], o[1] + 0.10, -0.325), R.p(u[0], u[1] + 0.10, -0.325)], st(0.5, 0.0), R.a)
        if s < 2:
            h.pilaster(s, *F, [(6.39, 6.61, 15.72, 16.22)], "Fensterdunkel", 0.012)
            for x0, x1 in ((0.05, 3.25), (9.75, L - 0.05)):
                kiste(n, ST, R, x0, x1, 4.36, 4.50, -0.10, 0.0)
        for x0, x1, li, re in ((0.0, 3.40, 0.0, 0.45), (9.60, L, 0.45, 0.0)):
            klebdach(h, s, F, x0, x1, 10.72, 11.42, 0.55, li, re)
        standerker(h, s, F, 4.75, 4.62, 10.42, ((5.42, 7.02), (8.72, 10.10)), HE)
        dachfenster(h, s, F, wand_, steig, [(1.4, 1.8), (11.4, 1.8)], b=0.55, hoch=0.75)
        fallrohre(h, s, F, (L - 0.12,), T)
        for x in (4.0, 6.1, 8.9):                 # Schornsteine nahe dem First
            c = h.lokal(innen(F, x, 6.6))
            n.quader(ZG, np.array([c[0], 19.9, c[1]]), (0.55, 1.6, 0.9), np.array([1.0, 0.0, 0.0]))
    return dict(traufe=T, dach="Dachstein", mansarde=False, rueckwand=HE, rueckreihen=(0.9, 4.4, 7.7, 10.9), zutaten=[oben])


L23 = {"DlUw": (["DlUw"], "408_5656", lerchenberg23), "GSmp": (["GSmp"], "408_5656", lerchenberg21), "HOd0": (["HOd0"], "408_5656", lerchenberg19)}
