"""Bauten an der Weißeritz in Dresden-Löbtau: vier Balkenbrücken, Rohrbrücken und die Trennwand am Weißeritzknick.

Fahrbahnen, Borde und Gehwege der Straßenbrücken bleiben aus der Kartendatei. Neu sind Kappen, Geländer, Überbau und Widerlager.
Brückensystem wie in tools/blender/bruecken/kit.py: s entlang der Achse, t quer (90 Grad im Uhrzeigersinn von s), y Höhe im Spiel.

Aufruf: blender -b -P bauten.py -- <ausgabeordner> [<bau> ...] [--schnell]
Maße, Belege und Annahmen in docs/loebtau_weisseritz.md.
"""
import json
import math
import os
import runpy
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "..", "blender", "bruecken"))
import abschnitte
import balken as bk
import kit
from kit import Kit, Line, V, unit, C_SIDE, C_SOFFIT, C_KAPPE, C_PIER, S_RAIL, S_WELD, S_RIVET, S_CAST

up = V(0, 0, 1)

# org: Nullpunkt x, z; ax: Richtung von s; geh: Höhe der Gehwege; tn, ts: Deckrand der Karte bei t < 0 und t > 0; enden: Kappen von s bis s;
# schief: s-Versatz der Widerlager je Meter t; cw, co: Vorderkanten der Widerlager auf der Achse; dicke: Überbau in Feldmitte, am
# Lager, Länge der Voute; ansicht: Höhe der Kappe; fuss: Boden vor den Widerlagern; schraege: Fuß der gepflasterten Schräge (s-Abstand,
# Höhe der Spundwand, Höhe unter der Auflagerbank), sonst senkrechte Wand; traeger: Zahl der Stahlträger unter der Fahrbahnplatte;
# lasche: Seite, auf der die Geländerpfosten außen an der Kappe sitzen; pfosten: gemauerte Endpfeiler am Geländer
BRUECKEN = {
    "wernerstrasse": dict(org=(-1730.6, 420.4), ax=(.9969, -.0786), geh=6.48, tn=[(-25.6, -8.7), (-3.0, -8.6), (10.5, -8.5), (23.6, -8.6)],
                          ts=[(-25.6, 8.3), (-3.1, 8.4), (10.4, 8.5), (24.0, 8.4)], enden={-1: (-12.8, 23.0), 1: (-12.0, 23.2)}, schief=.12,
                          cw=-6.9, co=18.8, dicke=(.92, 1.42, 8.0), ansicht=.52, fuss=1.2, schraege=(2.9, 2.5, 4.45), feld=2.25,
                          kappe="kappe_dunkel", wand="lagerbank"),
    "oederaner": dict(org=(-1773.3, 1069.4), ax=(.6265, -.7794), geh=10.52, tn=[(-15.8, -7.3), (-10.4, -6.9), (12.1, -7.4), (18.0, -7.1)],
                      ts=[(-16.9, 8.7), (-10.7, 9.1), (12.1, 8.6), (17.1, 8.8)], enden={-1: (-10.6, 17.2), 1: (-16.6, 10.6)}, schief=-.40,
                      cw=-11.1, co=11.2, dicke=(1.12, 1.12, 1.0), ansicht=.55, fuss=5.2, feld=2.25, kappe="kappe_hell", wand="flussmauer"),
    "wuerzburger": dict(org=(-1833.9, 1748.7), ax=(.9443, .3292), geh=15.59, tn=[(-19.6, -10.7), (-11.9, -10.3), (10.4, -10.5), (17.2, -10.7)],
                        ts=[(-20.5, 4.3), (-12.3, 4.7), (10.6, 4.5), (17.5, 4.3)], enden={-1: (-16.4, 13.0), 1: (-13.2, 16.0)}, schief=.20,
                        cw=-11.2, co=12.1, dicke=(1.10, 1.10, 1.0), ansicht=.50, fuss=9.8, feld=2.30, kappe="kappe_hell", wand="flussmauer", traeger=7,
                        lasche=1),
    "altplauen": dict(org=(-2021.8, 2180.6), ax=(.6276, .7786), geh=18.19, tn=[(-19.0, -8.0), (19.0, -8.0)], ts=[(-19.0, 8.0), (19.0, 8.0)],
                      enden={-1: (-15.8, 13.4), 1: (-13.4, 15.8)}, schief=.14, cw=-12.2, co=12.2, dicke=(.62, 1.15, 9.5), ansicht=.34, fuss=12.7,
                      feld=2.25, kappe="kappe_hell", wand="flussmauer", pfosten=1),
}

# Trennwand: Station der Flussachse entlang gemessen (Luftbild 2024), Krone aus dem DOM1. Punkte x, z
TRENNWAND = [(-1746.9, 658.6), (-1744.3, 655.5), (-1741.3, 652.7), (-1738.3, 649.9), (-1735.3, 647.1), (-1732.5, 644.5), (-1730.0, 642.1), (-1727.6, 639.8),
             (-1725.1, 637.3), (-1722.5, 634.7), (-1720.0, 632.1), (-1717.6, 629.5), (-1715.3, 626.8), (-1713.2, 624.0), (-1711.3, 621.0), (-1709.6, 617.9),
             (-1708.0, 614.7), (-1706.4, 611.2), (-1705.0, 607.6), (-1703.7, 604.0), (-1702.5, 600.5), (-1701.4, 596.9), (-1700.4, 593.0), (-1699.6, 589.6),
             (-1698.9, 586.2), (-1698.4, 583.0), (-1698.05, 579.5), (-1697.8, 575.5), (-1697.65, 571.5), (-1697.6, 567.9), (-1697.6, 564.5), (-1697.8, 560.5), (-1698.2, 557.4), (-1698.7, 555.4)]
TRENNWAND_NORD = [(-1703.8, 531.8), (-1704.0, 529.0), (-1704.3, 526.4), (-1704.5, 524.2)]      # hinter dem Brückenpfeiler, dort endet sie im Kies
WAND_ORG = (-1715.0, 610.0)

BAU = os.environ.get("WS_BAU", "")
FAST = "--schnell" in kit.args()
k = Kit(100.0)
kol = Kit(100000.0)
qk = lambda *p: kol.quad("kollision", *p, uv=[(0, 0)] * 4)
B = BRUECKEN.get(BAU)
if B:
    TN, TS = Line(B["tn"]), Line(B["ts"])
    SCHIEF, CW, CO = B["schief"], B["cw"], B["co"]
    KT = B["geh"] + .025                                   # Kappe liegt knapp über dem Gehwegrand der Karte
    KU = KT - B["ansicht"]


# ------------------------------------------------------------------------------------------------- Straßenbrücken

def edge(sg, s):
    return TN(s) if sg < 0 else TS(s)


def rand(sg, c):
    """t der Deckkante auf der Linie s = c + SCHIEF * t"""
    t = 9.0 * sg
    for _ in range(12):
        t = edge(sg, c + SCHIEF * t)
    return t


def ort(c, t, y):
    return V(c + SCHIEF * t, t, y)


def tiefe(c):
    """Höhe des Überbaus unter dem Gehweg, zu den Lagern hin gevoutet"""
    m, l, w = B["dicke"]
    d = min(c - CW, CO - c)
    return m + (l - m) * min(max(1 - d / w, 0.0), 1.0) ** 1.6


def kappe(sg):
    a, b = B["enden"][sg]
    st = bk.stations(a, b, 4.0, [p[0] for p in B["tn" if sg < 0 else "ts"]])
    prof = [(-.44, KT - .04), (-.42, KT - .02), (-.40, KT), (-.03, KT + .01), (0, KT - .02), (0, KU), (-.06, KU - .015), (-.30, KU - .015), (-.30, KU + .10)]
    m = B["kappe"]
    k.sweep(m, [[V(s, edge(sg, s) + sg * x, y) for x, y in prof] for s in st], C_SIDE, closed=False, u=st, flip=sg, top=[KT] * len(st),
            kinds=[C_KAPPE, C_KAPPE, C_KAPPE, C_KAPPE, C_SIDE, C_SIDE, C_SOFFIT, C_SIDE])
    for s, e in ((a, -1), (b, 1)):
        k.poly(m, [V(s, edge(sg, s) + sg * x, y) for x, y in prof[:7]], V(e, 0, 0), V(0, 1, 0), up, kind=C_SIDE, top=KT)
    if not k.grob:
        for s in np.arange(a + 5.0, b - 2.0, 5.0):
            q = [V(s + d, edge(sg, s) + sg * .003, y) for d, y in ((-.006, KU), (.006, KU), (.006, KT - .02), (-.006, KT - .02))]
            k.quad("fuge", *q, V(0, sg, 0), kind=C_SIDE)
    for s0, s1 in zip(st[:-1], st[1:]):
        p, q = (s0, edge(sg, s0) - sg * .06), (s1, edge(sg, s1) - sg * .06)
        qk(V(*p, KU), V(*q, KU), V(*q, KT + 1.2), V(*p, KT + 1.2))


def stahltraeger(n):
    """Fahrbahnplatte auf Stahlträgern: Unter der Kappe liegt 20 cm zurückgesetzt ein dunkler Vollwandträger (Foto Würzburger Straße 2024)"""
    y1, h = KU + .02, B["geh"] - B["dicke"][0]
    for j in range(n):
        f = j / (n - 1)
        lage = lambda c: rand(-1, c) + .32 + (rand(1, c) - rand(-1, c) - .64) * f
        a, b = CW - .5, CO + .5
        p, q = ort(a, lage(a), 0), ort(b, lage(b), 0)
        d = unit(q - p)
        m, l, n_ = (p + q) / 2, np.linalg.norm(q - p) / 2, V(d[1], -d[0], 0)
        k.box("stahl_dunkel", m + up * (y1 + h) / 2, d * l, n_ * .009, up * ((y1 - h) / 2 - .02), S_WELD)
        for y in (h + .0125, y1 - .0125):
            k.box("stahl_dunkel", m + up * y, d * l, n_ * .15, up * .0125, S_WELD)
        if j in (0, n - 1) and not k.grob:                 # Aussteifungen in der Ansicht
            for x in np.arange(-l + 2.0, l - 1.0, 3.6):
                k.box("stahl_dunkel", m + d * x + n_ * (.075 if j else -.075) * -1 + up * (y1 + h) / 2, d * .008, n_ * .07, up * ((y1 - h) / 2 - .03), S_WELD)
    for c in np.linspace(CW + 2.5, CO - 2.5, 4):           # Querverbände
        k.box("stahl_dunkel", (ort(c, rand(-1, c), 0) + ort(c, rand(1, c), 0)) / 2 + up * (h + .28), ort(c, rand(1, c) - .4, 0) / 2 - ort(c, rand(-1, c) + .4, 0) / 2,
              V(.05, 0, 0), up * .11, S_WELD)


def endpfeiler():
    """Gemauerte Pfeiler an den Enden der Geländer, 1,25 m hoch, mit flacher Abdeckplatte (Fotos Altplauen 2008 und 2019)"""
    for sg in (-1, 1):
        for s, e in zip(B["enden"][sg], (-1, 1)):
            t = edge(sg, s) - sg * .28
            k.box("lagerbank", V(s + e * .26, t, KT + .55), V(.25, 0, 0), V(0, .25, 0), V(0, 0, .65), C_SIDE)
            k.box("lagerbank", V(s + e * .26, t, KT + 1.24), V(.29, 0, 0), V(0, .29, 0), V(0, 0, .05), C_KAPPE)


def laschen(sg):
    """Geländerpfosten sitzen mit Kopfplatten außen an der Kappe"""
    for p in felder():
        if p[0] == sg:
            s, w = p[1], p[2]
            k.box("gelaenderstahl", V(s, sg * w + sg * .012, KT - .20), V(.10, 0, 0), V(0, .012, 0), V(0, 0, .13), S_WELD)
            k.box("gelaenderstahl", V(s, sg * w + sg * .05, KT - .02), V(.03, 0, 0), V(0, .03, 0), V(0, 0, .28), S_RAIL)


def ueberbau():
    """massive Platte mit schrägen Flanken von Lager zu Lager"""
    st = bk.stations(CW - .9, CO + .9, 1.2, ())
    Q = {}
    for c in st:
        a, b, y = rand(-1, c), rand(1, c), KU - .06 if "traeger" in B else B["geh"] - tiefe(c)
        Q[c] = [(a + .28, KU + .02), (a + .62, KU - .04), (a + 1.05, y), (b - 1.05, y), (b - .62, KU - .04), (b - .28, KU + .02)]
    k.sweep("beton_platte", [[ort(c, *p) for p in Q[c]] for c in st], C_SIDE, closed=False, u=st, flip=-1, top=[B["geh"]] * len(st),
            kinds=[C_SOFFIT, C_SIDE, C_SOFFIT, C_SIDE, C_SOFFIT])
    for c0, c1 in zip(st[:-1], st[1:]):
        p, q = Q[c0], Q[c1]
        for i in range(5):
            qk(ort(c0, *p[i]), ort(c1, *q[i]), ort(c1, *q[i + 1]), ort(c0, *p[i + 1]))


def wandstreifen(m, c, e, prof, a, b, kind=C_SIDE, n=8):
    """Flächen zwischen den Punkten (Abstand zum Fluss, Höhe) des Profils, von t = a bis b, parallel zum Widerlager. Der Steinsatz
    (shaders/bank_pitching.gdshader) liest aus UV2 seinen Bewuchs: 50 cm über dem Fuß bei großer Höhe heißt unbewachsen"""
    fest = [(.5, 9.0)] * 4 if m == "steinsatz" else None
    ts = np.linspace(a, b, n + 1)
    L = math.hypot(1, SCHIEF)
    for (d0, y0), (d1, y1) in zip(prof[:-1], prof[1:]):
        nn = unit(np.cross(V(SCHIEF, 1, 0), V((d1 - d0) * e, 0, y1 - y0)))
        nn = nn if nn[0] * e > 0 or (abs(nn[0]) < 1e-6 and nn[2] > 0) else -nn
        lv = math.hypot(d1 - d0, y1 - y0)
        for t0, t1 in zip(ts[:-1], ts[1:]):
            q = [ort(c + e * d0, t0, y0), ort(c + e * d0, t1, y0), ort(c + e * d1, t1, y1), ort(c + e * d1, t0, y1)]
            k.quad(m, *q, nn, [(t0 * L, 0), (t1 * L, 0), (t1 * L, lv), (t0 * L, lv)], kind=kind, top=max(y0, y1), base=B["fuss"], uv2=fest)
            qk(*q)


def rueckwand(c, e, a, b, y1):
    """Seitliche Rückläufe unter der Kappe, dort endet der Damm"""
    for sg, t in ((-1, a), (1, b)):
        y0 = B["fuss"] - 1.5
        s0 = c + SCHIEF * t
        s1 = B["enden"][sg][0 if e > 0 else 1]
        if (s0 - s1) * e < .3:
            continue
        q = [V(s0, t, y0), V(s1, edge(sg, s1) - sg * .34, y0), V(s1, edge(sg, s1) - sg * .34, KU + .08), V(s0, t, KU + .08)]
        k.quad(B["wand"], *q, V(0, sg, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, top=KU, base=B["fuss"])
        qk(*q)


def spundwand(c, e, a, b, y0, y1):
    """U-Bohlen, 60 cm breit, abwechselnd vor und zurück, mit sichtbarer Blechdicke an der Krone"""
    L = math.hypot(1, SCHIEF)
    p, w, x = [], .60, a
    while x < b:
        for f, d in ((0, 0), (.34, 0), (.46, .30), (.88, .30), (1.0, 0)):
            if x + f * w * 2 / L <= b + .01 and (f < 1.0):
                p.append((x + f * w * 2 / L, d))
        x += w * 2 / L
    p.append((b, 0))
    if k.grob:
        p = [(a, 0), (b, 0)]
    u = 0.0
    for (t0, d0), (t1, d1) in zip(p[:-1], p[1:]):
        q0, q1 = ort(c - e * d0, t0, 0), ort(c - e * d1, t1, 0)
        n = unit(np.cross(q1 - q0, up))
        n = n if n[0] * e > 0 or abs(n[0]) < 1e-3 else -n
        l = float(np.linalg.norm(q1 - q0))
        k.quad("spundwand", q0 + up * y0, q1 + up * y0, q1 + up * y1, q0 + up * y1, n, [(u, y0), (u + l, y0), (u + l, y1), (u, y1)], kind=S_WELD, top=y1, base=y0)
        k.quad("spundwand", q0 + up * y1, q1 + up * y1, q1 + up * y1 - V(e * .012, 0, 0), q0 + up * y1 - V(e * .012, 0, 0), up, kind=S_WELD)
        u += l
    qk(ort(c, a, y0), ort(c, b, y0), ort(c, b, y1), ort(c, a, y1))


def kammerwand(c, e, a, b, yl):
    """Abschluss über dem Lager. Unter Stahlträgern liegt eine 45 cm tiefe Bank, dahinter die Wand bis unter die Fahrbahnplatte. Bei der
    massiven Platte bleiben nur die Zwickel neben ihren schrägen Flanken zu schließen"""
    if "traeger" in B:
        return wandstreifen(B["wand"], c, e, [(0, yl), (-.45, yl), (-.45, KU - .02)], a, b)
    for sg in (-1, 1):
        t = rand(sg, c)
        q = [ort(c, t - sg * x, y) for x, y in ((1.12, yl), (.34, yl), (.34, KU + .08), (.62, KU - .02))]
        k.poly(B["wand"], q, unit(V(e, -SCHIEF * e, 0)), V(0, 1, 0), up, kind=C_SIDE, top=KU)


def widerlager(c, e):
    a, b = rand(-1, c) + .34, rand(1, c) - .34
    f = B["fuss"]
    yl = B["geh"] - tiefe(c + e * .4) + .03
    kammerwand(c, e, a, b, yl)
    if "schraege" not in B:
        wandstreifen(B["wand"], c, e, [(0, f - 1.5), (0, yl)], a, b)
        return rueckwand(c, e, a, b, yl)
    d, ys, yb = B["schraege"]
    spundwand(c + e * d, e, a, b, f - 1.0, ys)
    # Betonholm hinter der Spundwand, Pflasterschräge, Auflagerbank mit Absatz
    wandstreifen("lagerbank", c, e, [(d - .02, ys - .02), (d - .32, ys + .03)], a, b)
    wandstreifen("steinsatz", c, e, [(d - .32, ys + .03), (.12, yb)], a, b, n=6)
    wandstreifen("lagerbank", c, e, [(.12, yb), (0, yb + .02), (0, yl)], a, b)
    # Stirnseiten der Schräge: gemauerte Flanke bis unter das Gelände
    for sg, t in ((-1, a), (1, b)):
        q = [ort(c + e * d, t, f - 1.0), ort(c + e * d, t, ys), ort(c + e * (d - .32), t, ys + .03), ort(c + e * .12, t, yb), ort(c, t, yl), ort(c - e * 1.2, t, yl), ort(c - e * 1.2, t, f - 1.0)]
        k.poly("lagerbank", q, V(0, sg, 0), V(1, 0, 0), up, kind=C_SIDE, top=yl)
        for i in range(1, 6):
            qk(q[0], q[i], q[i + 1], q[0])
    rueckwand(c, e, a, b, yl)


def gelaender(L, H=1.12, n=17):
    """Füllstabgeländer mit zwei Holmen, die Stäbe enden am unteren der beiden (Foto Wernerstraße 2014)"""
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


def felder():
    return [[p[0], p[1], p[2], round(KT, 3), p[4], p[5], round(KT, 3)] for sg in (-1, 1)
            for p in bk.places(B["feld"], B["enden"][sg][0] + .15, B["enden"][sg][1] - .15, edge, lambda s: 0.0, sides=(sg,))]


def bruecke():
    for sg in (-1, 1):
        kappe(sg)
    ueberbau()
    if "traeger" in B:
        stahltraeger(B["traeger"])
    if "pfosten" in B:
        endpfeiler()
    if "lasche" in B:
        laschen(B["lasche"])
    widerlager(CW, 1)
    widerlager(CO, -1)


# ------------------------------------------------------------------------------------------------- Trennwand am Knick

def trennwand():
    """Überlaufwand zwischen Rinne und Flutmulde: glatter Beton, 60 cm Krone mit Fasen, Dehnfugen alle 8 m, schließt an den Pfeiler der
    Löbtauer Straße an und endet dahinter mit rundem Kopf"""
    wandzug(TRENNWAND, [0, 8, 14, 1e3], [4.75, 4.12, 3.95, 2.95])
    wandzug(TRENNWAND_NORD, [0, 1e3], [2.75, 2.45])


def wandzug(zug, kx, ky):
    P = np.array([(-(z - WAND_ORG[1]), x - WAND_ORG[0]) for x, z in zug])
    P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4           # Messrauschen glätten
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    kx = kx[:-1] + [L[-1]]
    u = np.linspace(0, L[-1], int(L[-1] / 2.0) + 1)
    Q = np.stack([np.interp(u, L, P[:, i]) for i in (0, 1)], 1)
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    krone = lambda x: float(np.interp(x, kx, ky))
    b, f = .30, .035
    secs = []
    for i, x in enumerate(u):
        y = krone(x)
        pr = [(-b - .06, -.4), (-b, y - f), (-b + f, y), (b - f, y), (b, y - f), (b + .06, -.4)]
        secs.append([V(Q[i, 0] + N[i, 0] * d, Q[i, 1] + N[i, 1] * d, h) for d, h in pr])
    k.sweep("trennwand", secs, C_SIDE, closed=False, u=list(u), flip=1, top=[krone(x) for x in u], base=2.0,
            kinds=[C_SIDE, C_KAPPE, C_KAPPE, C_KAPPE, C_SIDE])
    for i in range(len(u) - 1):
        for j in (0, 4):
            qk(secs[i][j], secs[i + 1][j], secs[i + 1][j + 1], secs[i][j + 1])
        qk(secs[i][1], secs[i + 1][1], secs[i + 1][4], secs[i][4])
    # runder Kopf
    e, n, t, y, m = Q[-1], N[-1], T[-1], krone(u[-1]), 4 if k.grob else 10
    ring = [[V(*(e + n * r * math.cos(w) + t * r * math.sin(w)), h) for w in np.linspace(0, math.pi, m + 1)] for r, h in ((b + .06, -.4), (b, y - f), (b - f, y))]
    for i in range(m):
        for a, c in ((0, 1), (1, 2)):
            g = (i + .5) * math.pi / m
            nn = V(*(n * math.cos(g) + t * math.sin(g)), 0 if a == 0 else 1)
            k.quad("trennwand", ring[a][i], ring[a][i + 1], ring[c][i + 1], ring[c][i], unit(nn), kind=C_SIDE, top=y, base=2.0)
        k.tri("trennwand", (V(*e, y), ring[2][i], ring[2][i + 1]), up, [(0, 0), (.3, 0), (.3, .2)], kind=C_KAPPE)
        qk(ring[0][i], ring[0][i + 1], ring[2][i + 1], ring[2][i])
    if not k.grob:
        for x in np.arange(8.0, L[-1] - 3, 8.0):           # Dehnfugen über Krone und Flanken
            i = int(round(x / (u[1] - u[0])))
            tt = V(*T[i], 0) * .008
            pr = [p + (V(0, 0, .003) if 1 < j < 4 else V(*(N[i] * (-.003 if j < 2 else .003)), 0)) for j, p in enumerate(secs[i])]
            for p, q in zip(pr[:-1], pr[1:]):
                nn = unit(np.cross(q - p, V(*T[i], 0)))
                k.quad("fuge", p - tt, p + tt, q + tt, q - tt, nn if float(nn @ (p - V(*Q[i], 1.0))) > 0 else -nn, kind=C_SIDE)


# ------------------------------------------------------------------------------------------------- Rohrbrücke Emerich-Ambros-Ufer

ROHR_ORG, ROHR_AX, ROHR_L = (-1745.7, 326.2), (.976, -.217), 18.2


def rohr_ambros():
    """Zwei hellgrüne Vollwandträger, 1,3 m hoch, dazwischen links ein abgedeckter Gang und rechts zwei Fernwärmerohre"""
    a, b, y1, h, t0 = -ROHR_L, ROHR_L, 7.05, 1.30, 2.10
    m = "gruen_hell"
    for t in (-t0, t0):
        k.box(m, V((a + b) / 2, t, y1 - h / 2), V((b - a) / 2, 0, 0), V(0, .008, 0), V(0, 0, h / 2 - .03), S_WELD)
        for y in (y1 - .015, y1 - h + .015):               # Gurte
            k.box(m if y < y1 - .1 else "gruen_dunkel", V((a + b) / 2, t, y), V((b - a) / 2, 0, 0), V(0, .17, 0), V(0, 0, .015), S_WELD)
        if not k.grob:
            e = -1 if t < 0 else 1
            for s in np.arange(a + 1.6, b - .5, 3.2):      # Aussteifungen liegen innen, die Ansicht ist glatt (Foto)
                k.box(m, V(s, t - e * .08, y1 - h / 2), V(.006, 0, 0), V(0, .07, 0), V(0, 0, h / 2 - .04), S_WELD)
    for s in np.arange(a + 1.6, b - .5, 3.2):              # Querträger
        k.box(m, V(s, 0, y1 - h + .20), V(.05, 0, 0), V(0, t0 - .02, 0), V(0, 0, .10), S_WELD)
    st = list(np.arange(a, b + .01, 1.0 if not k.grob else 6.0))
    for s0, s1 in zip(st[:-1], st[1:]):                    # Abdeckplatten des Gangs, 1 m lang
        k.box("steg", V((s0 + s1) / 2, -.95, y1 - .10), V((s1 - s0) / 2 - .01, 0, 0), V(0, .92, 0), V(0, 0, .05), C_KAPPE)
    for t, r in ((.55, .27), (1.35, .27)):
        k.tube("rohr_dunkel", [V(s, t, y1 - .62) for s in (a - .3, b + .3)], r, 12)
    for s, e in ((a, -1), (b, 1)):                         # Auflagerkammern aus Beton, weiß gestrichen
        k.box("anstrich", V(s + e * 1.25, 0, y1 - .95), V(1.25, 0, 0), V(0, t0 + .25, 0), V(0, 0, 1.0), C_SIDE)
    # Böschung unter beiden Enden mit Sandsteinquadern belegt, Lage für Lage etwas zurückgesetzt (Foto 2020, im Luftbild gelblich)
    for (s0, y0), (s1, y2) in (((-5.9, -.75), (-13.4, 5.75)), ((8.3, -.55), (16.4, 5.75))):
        m_ = 7 if k.grob else 22
        ds, dy, e = (s1 - s0) / m_, (y2 - y0) / m_, 1 if s1 > s0 else -1
        for i in range(m_):
            s, y = s0 + i * ds, y0 + i * dy
            for ta, tb in ((-2.5, 1.5), (1.5, 5.5)):
                k.quad("quader_hell", V(s, ta, y), V(s, tb, y), V(s, tb, y + dy), V(s, ta, y + dy), V(-e, 0, 0), [(ta, i * .36), (tb, i * .36), (tb, i * .36 + dy), (ta, i * .36 + dy)], kind=C_SIDE, top=6.5, base=-.3)
                k.quad("quader_hell", V(s, ta, y + dy), V(s, tb, y + dy), V(s + ds, tb, y + dy), V(s + ds, ta, y + dy), up, [(ta, i * .36 + dy), (tb, i * .36 + dy), (tb, i * .36 + .36), (ta, i * .36 + .36)],
                       kind=C_SIDE, top=6.5, base=-.3)
        for ta, sg in ((-2.5, -1), (5.5, 1)):              # Wangen bis ins Gelände
            q = [V(s0, ta, y0), V(s1, ta, y2), V(s1, ta, y2 - 1.2), V(s0 + ds * 3, ta, y0 - .4)]
            k.quad("quader_hell", *q, V(0, sg, 0), [(x[0], x[2]) for x in q], kind=C_SIDE, top=6.5, base=-.3)
        qk(V(s0, -2.5, y0), V(s0, 5.5, y0), V(s1, 5.5, y2 + dy), V(s1, -2.5, y2 + dy))
    for t in (-t0 - .17, t0 + .17):
        qk(V(a, t, y1 - h), V(b, t, y1 - h), V(b, t, y1), V(a, t, y1))
    qk(V(a, -t0, y1), V(b, -t0, y1), V(b, t0, y1), V(a, t0, y1))
    qk(V(a, -t0, y1 - h), V(b, -t0, y1 - h), V(b, t0, y1 - h), V(a, t0, y1 - h))
    for s0, s1 in ((a - 2.5, a), (b, b + 2.5)):
        for t in (-t0 - .25, t0 + .25):
            qk(V(s0, t, y1 - 1.95), V(s1, t, y1 - 1.95), V(s1, t, y1 + .05), V(s0, t, y1 + .05))
        qk(V(s0, -t0 - .25, y1 + .05), V(s1, -t0 - .25, y1 + .05), V(s1, t0 + .25, y1 + .05), V(s0, t0 + .25, y1 + .05))


# ------------------------------------------------------------------------------------------------- Rohrpaar neben der Löbtauer Straße

LOE_ORG, LOE_AX = (-1704.0, 530.2), (.628, -.778)


def rohr_loebtauer():
    """Zwei blanke Rohre mit Quersprossen auf der Nordseite der Straßenbrücke, mittig auf der Pfeilernase gelagert (Luftbild, DOM1)"""
    a, b, y, r = -24.5, 26.5, 6.52, .19
    for t in (-.80, .80):
        k.tube("rohr_blank", [V(s, t, y) for s in np.linspace(a, b, 14)], r, 14, immer=True)
        for s in (a, b):                                   # Rohre tauchen hinter den Ufermauern ab
            e = -1 if s < 0 else 1
            k.tube("rohr_blank", [V(s, t, y), V(s + e * .5, t, y - .08), V(s + e * .9, t, y - .5), V(s + e * 1.0, t, y - 1.6)], r, 14, immer=True)
        for s in np.arange(a + 3.0, b - 1, 6.0):           # Flansche der Blechummantelung
            k.tube("rohr_blank", [V(s - .03, t, y), V(s + .03, t, y)], r + .025, 14)
    for s in np.arange(a + 4.0, b, 8.0):
        k.box("rohr_blank", V(s, 0, y - .02), V(.05, 0, 0), V(0, .80, 0), V(0, 0, .05), S_WELD)
    for s in (-.5, .5):                                    # Lagerböcke auf dem Pfeiler
        for t in (-.80, .80):
            k.box("rohr_dunkel", V(s, t, y - .42), V(.05, 0, 0), V(0, .16, 0), V(0, 0, .26), S_WELD)
    k.box("lagerbank", V(0, 0, y - 1.05), V(.75, 0, 0), V(0, 1.25, 0), V(0, 0, .40), C_SIDE)


# ------------------------------------------------------------------------------------------------- Steg an der Bienertstraße

STEG_ORG, STEG_AX = (-1870.0, 1989.9), (.9360, .3520)
STEG = dict(deck=15.63, ok=17.45, uk=15.30, tn=-2.95, ts=2.05, sn=-12.9, ss=-14.1, n=13, l=1.96)      # Oberkanten aus dem DOM1, Lage aus dem Luftbild


def steg_haupttraeger(sg):
    """Genietetes Fachwerk von 1893: Pfosten, dazwischen gekreuzte Streben, Knotenbleche oben und unten (Fotos 2008, 2012, 2022)"""
    G, m = STEG, "stegstahl"
    t, s0, n, l = (G["tn"], G["sn"], G["n"], G["l"]) if sg < 0 else (G["ts"], G["ss"], G["n"], G["l"])
    a, b, y0, y1 = s0, s0 + n * l, G["uk"], G["ok"]
    mi, hl = (a + b) / 2, (b - a) / 2
    # Obergurt: Deckplatte auf Winkeln, Stegblech; Untergurt entsprechend
    k.box(m, V(mi, t, y1 - .012), V(hl, 0, 0), V(0, .17, 0), V(0, 0, .012), S_RIVET)
    k.box(m, V(mi, t, y1 - .115), V(hl, 0, 0), V(0, .035, 0), V(0, 0, .095), S_RIVET)
    k.box(m, V(mi, t, y0 + .012), V(hl, 0, 0), V(0, .15, 0), V(0, 0, .012), S_RIVET)
    k.box(m, V(mi, t, y0 + .115), V(hl, 0, 0), V(0, .035, 0), V(0, 0, .095), S_RIVET)
    if k.grob:                                             # aus der Ferne zählt nur das Muster aus Pfosten und Kreuzen
        for i in range(n + 1):
            s = a + i * l
            k.plate(m, [V(s - .06, t, y0), V(s + .06, t, y0), V(s + .06, t, y1), V(s - .06, t, y1)], V(0, -1, 0), .08, S_RIVET, immer=True)
            if i < n:
                for p, q in ((y0 + .1, y1 - .1), (y1 - .1, y0 + .1)):
                    k.plate(m, [V(s, t, p - .06), V(s + l, t, q - .06), V(s + l, t, q + .06), V(s, t, p + .06)], V(0, -1, 0), .06, S_RIVET, immer=True)
    for i in range(0 if k.grob else n + 1):
        s = a + i * l
        for d in (-.045, .045):
            k.box(m, V(s, t + d, (y0 + y1) / 2), V(.045, 0, 0), V(0, .008, 0), V(0, 0, (y1 - y0) / 2 - .02), S_RIVET)
        k.box(m, V(s, t, (y0 + y1) / 2), V(.008, 0, 0), V(0, .06, 0), V(0, 0, (y1 - y0) / 2 - .02), S_RIVET)
        if not k.grob:
            for y, h in ((y1 - .20, -1), (y0 + .20, 1)):   # Knotenbleche mit schrägen Flanken
                q = [V(s - .26, t, y), V(s + .26, t, y), V(s + .10, t, y + h * .24), V(s - .10, t, y + h * .24)]
                k.plate(m, q if h > 0 else q[::-1], V(0, 1, 0), .02, S_RIVET)
    for i in range(0 if k.grob else n):
        s = a + i * l
        for d, (p, q) in ((-.03, (y0 + .16, y1 - .16)), (.03, (y1 - .16, y0 + .16))):
            u = V(l - .10, 0, q - p)
            w = np.linalg.norm(u) / 2
            u = unit(u)
            k.box(m, V(s + l / 2, t + d, (p + q) / 2), u * w, V(0, .008, 0), V(-u[2], 0, u[0]) * .05, S_RIVET)
            if not k.grob:
                k.box(m, V(s + l / 2, t + d * 2.2, (p + q) / 2) + V(-u[2], 0, u[0]) * .045, u * w, V(0, .035, 0), V(-u[2], 0, u[0]) * .006, S_RIVET)
    for i in range(0 if k.grob else n * 7):                # Nietreihe des Obergurts
        k.box(m, V(a + (i + .5) * l / 7, t - .040, y1 - .06), V(.013, 0, 0), V(0, .010, 0), V(0, 0, .013), S_CAST)
        k.box(m, V(a + (i + .5) * l / 7, t + .040, y1 - .06), V(.013, 0, 0), V(0, .010, 0), V(0, 0, .013), S_CAST)
    for y in (y0, y1):
        qk(V(a, t - .1, y), V(b, t - .1, y), V(b, t + .1, y), V(a, t + .1, y))
    for d in (-.12, .12):
        qk(V(a, t + d, y0), V(b, t + d, y0), V(b, t + d, y1), V(a, t + d, y1))
    for s, e in ((a, -1), (b, 1)):
        endstaender(s + e * .30, t)


def endstaender(s, t):
    """Gusseiserner Endständer: Sockel in zwei Stufen, geböschter Schaft mit Bandwerk, Kopfplatte"""
    m, y = "stegstahl", STEG["deck"]
    k.box(m, V(s, t, y + .20), V(.33, 0, 0), V(0, .33, 0), V(0, 0, .45), S_CAST)
    k.box(m, V(s, t, y + .76), V(.30, 0, 0), V(0, .30, 0), V(0, 0, .13), S_CAST)
    u, o, y0, y1 = .29, .185, y + .89, y + 1.80
    R = [[V(s + i * w, t + j * w, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, h in ((u, y0), (o, y1))]
    for i in range(4):
        q = [R[0][i], R[0][(i + 1) % 4], R[1][(i + 1) % 4], R[1][i]]
        n = unit(np.cross(q[1] - q[0], q[3] - q[0]))
        n = n if n @ ((q[0] + q[2]) / 2 - V(s, t, (y0 + y1) / 2)) > 0 else -n
        k.quad(m, *q, n, [(0, 0), (.5, 0), (.4, .9), (.1, .9)], kind=S_CAST)
        qk(*[p - up * (0 if j > 1 else .9) for j, p in enumerate(q)])
        if k.grob:
            continue
        c, x, v = (q[0] + q[2]) / 2, unit(q[1] - q[0]), unit((q[2] + q[3]) / 2 - (q[0] + q[1]) / 2)
        for g, z, w in ((.7, -.12, .20), (-.7, -.12, .20)):          # gekreuztes Band
            d = x * math.cos(g) + v * math.sin(g)
            k.box(m, (q[0] + q[1] + q[2] + q[3]) / 4 + v * z + n * .008, d * w, unit(np.cross(n, d)) * .022, n * .012, S_CAST)
        for z, w in ((.33, .045), (.10, .022), (-.40, .035)):        # Rosetten
            k.box(m, (q[0] + q[1] + q[2] + q[3]) / 4 + v * z + n * .010, unit(x + v) * w, unit(x - v) * w, n * .014, S_CAST)
    k.box(m, V(s, t, y1 + .03), V(.21, 0, 0), V(0, .21, 0), V(0, 0, .03), S_CAST)
    k.box(m, V(s, t, y1 + .11), V(.27, 0, 0), V(0, .27, 0), V(0, 0, .055), S_CAST)


def steg_t(sg, s):
    return STEG["tn"] + .22 if sg < 0 else STEG["ts"] - .22


def bienertsteg():
    G = STEG
    for sg in (-1, 1):
        steg_haupttraeger(sg)
    e = (G["ss"] - G["sn"]) / (G["ts"] - G["tn"])          # Schiefe der Widerlager
    c0 = G["sn"] - e * G["tn"]
    L = G["n"] * G["l"]
    fl = lambda c, t, y: V(c + e * t, t, y)
    a, b = G["tn"] + .10, G["ts"] - .10
    # Gehbahnplatte auf Querträgern an jedem Pfosten, darunter Längsträger
    P = [(a, G["deck"] - .02), (a, G["deck"] - .16), (b, G["deck"] - .16), (b, G["deck"] - .02)]
    k.sweep("beton_platte", [[fl(c, *p) for p in P] for c in np.linspace(c0, c0 + L, 9)], C_SIDE, closed=False, u=list(np.linspace(0, L, 9)), flip=-1, top=[G["deck"]] * 9,
            kinds=[C_SIDE, C_SOFFIT, C_SIDE])
    for i in range(G["n"] + 1):
        p, q = fl(c0 + i * G["l"], a, G["uk"] + .12), fl(c0 + i * G["l"], b, G["uk"] + .12)
        k.box("stegstahl", (p + q) / 2, (q - p) / 2, V(.05, 0, 0), V(0, 0, .13), S_RIVET)
    for t in (-1.7, -.45, .8):
        k.box("stegstahl", fl(c0 + L / 2, t, G["deck"] - .24), V(L / 2, 0, 0), V(0, .05, 0), V(0, 0, .08), S_RIVET)
    qk(fl(c0, a, G["uk"]), fl(c0 + L, a, G["uk"]), fl(c0 + L, b, G["uk"]), fl(c0, b, G["uk"]))
    # Widerlager: alte Sandsteinquader mit heller Auflagerbank
    for c, d in ((c0 + .45, 1), (c0 + L - .45, -1)):
        A, E = G["tn"] - .75, G["ts"] + .75
        for m, y0, y1, v in (("flussmauer", 10.3, G["uk"] - .42, 0), ("lagerbank", G["uk"] - .42, G["uk"] - .02, .06)):
            q = [fl(c + d * v, A, y0), fl(c + d * v, E, y0), fl(c + d * v, E, y1), fl(c + d * v, A, y1)]
            k.quad(m, *q, unit(V(d, -d * e, 0)), [(A, y0), (E, y0), (E, y1), (A, y1)], kind=C_SIDE, top=G["uk"], base=11.8)
            qk(*q)
            for t, sg in ((A, -1), (E, 1)):
                r = [fl(c + d * v, t, y0), fl(c - d * 2.2, t, y0), fl(c - d * 2.2, t, y1), fl(c + d * v, t, y1)]
                k.quad(m, *r, V(0, sg, 0), [(0, y0), (2.2, y0), (2.2, y1), (0, y1)], kind=C_SIDE, top=G["uk"], base=11.8)
                qk(*r)
        y = G["uk"] - .02
        k.quad("lagerbank", fl(c + d * .06, A, y), fl(c + d * .06, E, y), fl(c - d * 2.2, E, y), fl(c - d * 2.2, A, y), up, kind=C_KAPPE)
    # Flügelmauern mit Sandsteinabdeckung zwischen Steg und Rohren
    for s, d in ((G["ss"] - .2, 1), (G["ss"] + L + .2, -1)):
        p, q = V(s, G["ts"] + .42, 0), V(s + e * 4.4, G["ts"] + 4.8, 0)
        w, n = unit(q - p), unit(V(1, -e, 0))
        lv = np.linalg.norm(q - p) / 2
        k.box("lagerbank", (p + q) / 2 + up * (G["deck"] + .10), w * lv, n * .26, up * .20, C_KAPPE)
        k.box("flussmauer", (p + q) / 2 + up * (G["deck"] - 2.6), w * lv, n * .22, up * 2.5, C_SIDE)
        qk(p + n * d * .26 + up * 10.3, q + n * d * .26 + up * 10.3, q + n * d * .26 + up * (G["deck"] + .3), p + n * d * .26 + up * (G["deck"] + .3))


def steg_felder():
    """Innen an beiden Trägern Rahmen mit Drahtgitter und Rundrohrholm, außen auf den Flügelmauern noch einmal"""
    G, o = STEG, []
    e = (G["ss"] - G["sn"]) / (G["ts"] - G["tn"])
    L = G["n"] * G["l"]
    for sg in (-1, 1):
        s0 = G["sn"] if sg < 0 else G["ss"]
        for i in range(G["n"]):
            w = sg * steg_t(sg, 0)
            o.append([sg, round(s0 + i * G["l"], 3), round(w, 3), G["deck"], round(s0 + (i + 1) * G["l"], 3), round(w, 3), G["deck"]])
    for s, sg in ((G["ss"] - .2, 1), (G["ss"] + L + .2, 1)):
        P = [(s + e * (x - .4), G["ts"] + x) for x in (.62, 2.6, 4.6)]
        for (a, ta), (b, tb) in zip(P[:-1], P[1:]):
            o.append([1, round(a, 3), round(ta, 3), G["deck"] + .30, round(b, 3), round(tb, 3), G["deck"] + .30])
    return o


def steg_gelaender(L=1.96):
    r, m, f = Kit(1000.0), "gelaender", .02
    r.tube(m, [V(0, f, 1.08), V(L, f, 1.08)], .035, 10)
    r.tube(m, [V(0, f, 0), V(0, f, 1.06)], .024, 8)
    for y in (.12, .92):
        r.box(m, V(L / 2, f, y), V(L / 2 - .06, 0, 0), V(0, .012, 0), V(0, 0, .015), S_RAIL)
    for s in (.06, L - .06):
        r.box(m, V(s, f, .52), V(0, 0, .40), V(.015, 0, 0), V(0, .012, 0), S_RAIL)
    for s in np.arange(.11, L - .08, .05):                 # Wellengitter, Maschen 5 cm
        r.quad(m, V(s - .002, f, .13), V(s + .002, f, .13), V(s + .002, f, .91), V(s - .002, f, .91), V(0, 1, 0), kind=S_RAIL)
        r.quad(m, V(s + .002, f, .13), V(s - .002, f, .13), V(s - .002, f, .91), V(s + .002, f, .91), V(0, -1, 0), kind=S_RAIL)
    for y in np.arange(.17, .91, .05):
        r.quad(m, V(.07, f, y - .002), V(L - .07, f, y - .002), V(L - .07, f, y + .002), V(.07, f, y + .002), V(0, 1, 0), kind=S_RAIL)
        r.quad(m, V(L - .07, f, y - .002), V(.07, f, y - .002), V(.07, f, y + .002), V(L - .07, f, y + .002), V(0, -1, 0), kind=S_RAIL)
    r.quad(m + "_fern", V(0, f, .10), V(L, f, .10), V(L, f, 1.1), V(0, f, 1.1), V(0, -1, 0), [(0, .10), (L, .10), (L, 1.1), (0, 1.1)])
    return r


def steg_rohre():
    """Zwei blechummantelte Fernwärmerohre südlich des Stegs, frei von Ufer zu Ufer (Luftbild 2024, DOM1, Foto 2008)"""
    for t, y1, r in ((7.85, 16.15, .43), (10.45, 16.75, .50)):
        y = y1 - r
        p = [V(s, t, y) for s in np.linspace(-15.2, 10.2, 7)]
        k.tube("rohr_blech", p, r, 20, immer=True)
        for s, e in ((-15.2, -1), (10.2, 1)):              # Bogen in den Boden
            q = [V(s + e * r * 1.6 * math.sin(w), t, y - r * 1.6 * (1 - math.cos(w))) for w in np.linspace(0, math.pi / 2, 7)]
            k.tube("rohr_blech", q + [q[-1] - up * 1.6], r, 20, immer=True)
            k.box("lagerbank", V(s - e * 1.6, t, y - r - .55), V(.35, 0, 0), V(0, r + .15, 0), V(0, 0, .5), C_SIDE)
        for s in np.arange(-14.2, 10, 2.0):                # Stöße der Blechschalen
            k.tube("rohr_blech", [V(s - .02, t, y), V(s + .02, t, y)], r + .012, 20)
        for w0, w1 in ((-1, 1),):
            qk(V(-16, t - r, y), V(11, t - r, y), V(11, t, y1), V(-16, t, y1))
            qk(V(-16, t + r, y), V(11, t + r, y), V(11, t, y1), V(-16, t, y1))


# ------------------------------------------------------------------------------------------------- Rohrbrücken südlich und nördlich der Würzburger Straße

HOCH_ORG, TIEF_ORG = (-1826.0, 1864.6), (-1688.0, 1304.0)
HOCH = [(-1854.4, 1857.5), (-1811.0, 1868.4), (-1800.0, 1831.0), (-1774.5, 1836.2)]           # Mitte des Rohrs laut Luftbild 2024
TIEF = [(-1709.5, 1302.4), (-1651.2, 1306.8)]


def strecke(org, p, q):
    """Achse zwischen zwei Kartenpunkten im örtlichen System (s nach Norden, t nach Osten): Anfang, Richtung, Querrichtung, Länge"""
    a, b = (V(-(z - org[1]), x - org[0], 0) for x, z in (p, q))
    d = unit(b - a)
    return a, d, V(-d[1], d[0], 0), float(np.linalg.norm(b - a))


def stuetze(p, d, q, y0, y1, breit):
    """Stahlrahmen aus zwei Rohrstielen auf einem Betonfuß (Lage der Stützen nur zum Teil belegt, Bauart angenommen)"""
    for e in (-1, 1):
        k.box("stegstahl", p + q * (e * breit) + up * ((y0 + y1) / 2), d * .09, q * .09, up * ((y1 - y0) / 2), S_WELD)
    k.box("stegstahl", p + up * (y1 - .10), d * .10, q * (breit + .12), up * .10, S_WELD)
    k.box("lagerbank", p + up * (y0 - .35), d * .45, q * (breit + .35), up * .60, C_SIDE)
    qk(*(p + q * (e * (breit + .1)) + up * y for e, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))))


def rohr_hoch():
    """Silbern ummanteltes Rohr auf einem dunklen Vollwandträger, Oberkante 20,75 (DOM1), hoch über dem Fluss (Foto 2024)"""
    r_, y1, h = .29, 20.75, .95
    y, yt = y1 - r_, y1 - 2 * r_ - .06                     # Rohrachse, Oberkante des Trägers
    pkt = []
    for i, (p, q) in enumerate(zip(HOCH[:-1], HOCH[1:])):
        a, d, n, L = strecke(HOCH_ORG, p, q)
        pkt += [a, a + d * L]
        s0, s1 = (0.0 if i else 1.2), L
        m = a + d * ((s0 + s1) / 2)
        k.box("stegstahl", m + up * (yt - h / 2), d * ((s1 - s0) / 2), n * .012, up * (h / 2), S_WELD)
        for yy in (yt - .012, yt - h + .012):
            k.box("stegstahl", m + up * yy, d * ((s1 - s0) / 2), n * .20, up * .012, S_WELD)
        if not k.grob:
            for s in np.arange(s0 + 1.5, s1 - .5, 3.0):    # Sättel unter dem Rohr und Steifen am Träger
                k.box("stahl_dunkel", a + d * s + up * (yt + .06), d * .05, n * .16, up * .08, S_WELD)
                k.box("stegstahl", a + d * s + up * (yt - h / 2), d * .006, n * .18, up * (h / 2 - .03), S_WELD)
            for s in np.arange(s0 + .8, s1 - .3, 1.5):     # Stöße der Blechschalen
                k.tube("rohr_blank", [a + d * (s - .02) + up * y, a + d * (s + .02) + up * y], r_ + .010, 18)
        if i == 0:                                         # Festpunkt und Armatur sind auf dem Foto als dunkler Bügel und heller Kasten zu sehen
            k.box("stahl_dunkel", a + d * 21.5 + up * (y1 - .05), d * .10, n * .36, up * .10, S_WELD)
            k.box("rohr_blank", a + d * 26.5 + up * (y1 + .06), d * .22, n * .16, up * .12, S_WELD)
        qk(a + d * s0 + up * (yt - h), a + d * s1 + up * (yt - h), a + d * s1 + up * y1, a + d * s0 + up * y1)
    zug = [pkt[0], pkt[1], pkt[3], pkt[5]]
    k.tube("rohr_blank", [q + up * y for q in zug], r_, 18, immer=True)
    k.tube("rohr_blank", [zug[0] + up * (y + .02), zug[0] + up * 13.6], r_, 18, immer=True)      # Abgang in den Boden am Westufer
    a, d, n, L = strecke(HOCH_ORG, *HOCH[:2])
    stuetze(a + d * 13.6, d, n, 14.6, yt - h, .55)
    stuetze(a + d * (L - .4), d, n, 14.6, yt - h, .55)
    a, d, n, L = strecke(HOCH_ORG, *HOCH[1:3])
    stuetze(a + d * (L - .5), d, n, 14.0, yt - h, .55)
    a, d, n, L = strecke(HOCH_ORG, *HOCH[2:4])
    stuetze(a + d * 17.6, d, n, 13.9, yt - h, .55)


def rohr_tief():
    """Dunkle Rohrbrücke zum Werksgebäude, Oberkante 17,0 (DOM1); Höhe des Trägers aus der Schattenbreite im Luftbild, Bauart angenommen"""
    y1, h = 16.75, .95
    a, d, n, L = strecke(TIEF_ORG, *TIEF)
    for e in (-1, 1):
        m = a + d * (L / 2) + n * (e * .52)
        k.box("stahl_dunkel", m + up * (y1 - h / 2), d * (L / 2), n * .010, up * (h / 2), S_WELD)
        for yy in (y1 - .012, y1 - h + .012):
            k.box("stahl_dunkel", m + up * yy, d * (L / 2), n * .11, up * .012, S_WELD)
        qk(*(m + d * (g * L / 2) + up * yy for g, yy in ((-1, y1 - h), (1, y1 - h), (1, y1), (-1, y1))))
        k.tube("rohr_dunkel", [a + n * (e * .24) + d * s + up * (y1 + .08) for s in (-.3, L)], .16, 12, immer=True)
    for s in np.arange(1.0, L - .5, 2.5 if not k.grob else 7.5):
        k.box("stahl_dunkel", a + d * s + up * (y1 - .16), d * .05, n * .50, up * .07, S_WELD)
        for e in (-1, 1) if not k.grob else ():
            k.box("stahl_dunkel", a + d * s + n * (e * .57) + up * (y1 - h / 2), d * .006, n * .05, up * (h / 2 - .03), S_WELD)
    stuetze(a + d * .5, d, n, 10.2, y1 - h, .52)
    stuetze(a + d * 47.1, d, n, 10.9, y1 - h, .52)         # diese Stütze steht samt Schatten im Luftbild


# ------------------------------------------------------------------------------------------------- Geländer der Ufermauern und Böschungen

def ufergelaender():
    """Zwei Felder, die loebtau_weisseritz.gd im Spiel aufreiht: Stabgeländer auf den Mauerkronen, Rohrgeländer mit zwei Riegeln am Kanal"""
    r = gelaender(2.0, 1.05, 15)
    if not FAST:
        r.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
    r.build(MATS, "FELD_")
    r = Kit(1000.0)
    for y in (.52, 1.0):
        r.tube("rohrgelaender", [V(0, 0, y), V(2.5, 0, y)], .024, 8, caps=(False, False))
    r.tube("rohrgelaender", [V(0, 0, -.4), V(0, 0, 1.0)], .024, 8)
    r.build(MATS, "ROHR_")


# ------------------------------------------------------------------------------------------------- Einläufe in den Ufermauern

def kreis(r, y, m=24, t=0.0, s=0.0):
    return [V(s + r * math.cos(w), t, y + r * math.sin(w)) for w in np.linspace(0, 2 * math.pi, m + 1)]


def einlauf(g, s, r, gitter):
    """Rohrmündung in der Mauerflucht: Betonkragen, dunkle Tiefe, auf Wunsch ein Stabgitter. t = 0 ist die Mauerfläche, y = 0 der Fuß"""
    y = r + .25
    I, A = kreis(r, y, t=.10, s=s), kreis(r + .16, y, t=.10, s=s)
    H, D = kreis(r + .16, y, t=-.05, s=s), kreis(r, y, t=.03, s=s)
    for i in range(24):
        c = unit(V(math.cos((i + .5) * math.pi / 12), 0, math.sin((i + .5) * math.pi / 12)))
        g.quad("lagerbank", I[i], I[i + 1], A[i + 1], A[i], V(0, 1, 0), kind=C_SIDE, top=y + r, base=0)
        g.quad("lagerbank", A[i], A[i + 1], H[i + 1], H[i], c, kind=C_SIDE, top=y + r, base=0)
        g.quad("lagerbank", I[i], I[i + 1], D[i + 1], D[i], -c, kind=C_SIDE, top=y + r, base=0)
        g.tri("oeffnung", (V(s, .03, y), D[i], D[i + 1]), V(0, 1, 0), [(0, 0)] * 3)
    if gitter:
        for x in np.arange(-r + .10, r - .05, .12):
            h = math.sqrt(r * r - x * x)
            g.box("stahl_dunkel", V(s + x, .12, y), V(0, 0, h), V(.009, 0, 0), V(0, .009, 0), S_RAIL)
        for d in (-.3, .3):
            g.box("stahl_dunkel", V(s, .12, y + d * r), V(math.sqrt(1 - d * d) * r, 0, 0), V(0, .006, 0), V(0, 0, .02), S_RAIL)


def einlaeufe():
    """MUEHLE: vergitterte Mündung mit vermauertem Bogen flussab, 24 m unterhalb der Brücke Altplauen (Foto 2019). KNICK: zwei Rohre
    nebeneinander in der Betonmauer (Foto 2019). loebtau_weisseritz.gd stellt beide an die Mauerflucht"""
    g = Kit(1000.0)
    einlauf(g, 0.0, .60, True)
    c, b, h = -5.6, 2.75, 1.45                             # Segmentbogen: Mitte, halbe Weite, Stich
    R = (b * b + h * h) / (2 * h)
    y0 = .55
    w = math.asin(b / R)
    n = 17
    for i in range(n):
        w0, w1 = -w + 2 * w * i / n + .006, -w + 2 * w * (i + 1) / n - .006
        q = [V(c + rr * math.sin(x), .07, y0 + h - R + rr * math.cos(x)) for rr, x in ((R, w0), (R, w1), (R + .42, w1), (R + .42, w0))]
        g.quad("bogenstein", *q, V(0, 1, 0), [(p[0], p[2]) for p in q], kind=C_SIDE, top=3.0, base=0)
        for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
            m = unit((q[a_] + q[b_]) / 2 - sum(q) / 4)
            g.quad("bogenstein", q[a_], q[b_], q[b_] - V(0, .12, 0), q[a_] - V(0, .12, 0), m, kind=C_SIDE, top=3.0, base=0)
    P = [V(c + R * math.sin(x), .025, y0 + h - R + R * math.cos(x)) for x in np.linspace(-w, w, 15)]
    P = [V(c - b, .025, -.3)] + P + [V(c + b, .025, -.3)]
    g.poly("fuellung", P[::-1], V(0, 1, 0), V(1, 0, 0), up, kind=C_SIDE, top=3.0, base=0)
    g.build(MATS, "MUEHLE_")
    g = Kit(1000.0)
    for s in (-1.6, 1.6):
        einlauf(g, s, .62, False)
    g.build(MATS, "KNICK_")


MATS = {"kappe_hell": ("#b1ab9e", .9, 0), "kappe_dunkel": ("#847d70", .9, 0), "beton_platte": ("#968f82", .9, 0), "flussmauer": ("#978a78", .95, 0),
        "lagerbank": ("#a9a294", .9, 0), "steinsatz": ("#80776a", .95, 0), "spundwand": ("#5b3a2b", .9, .1), "fuge": ("#6b665d", .9, 0), "trennwand": ("#c4c0b2", .85, 0),
        "gruen_hell": ("#b4c3a0", .6, 0), "gruen_dunkel": ("#4c5346", .7, 0), "steg": ("#b9b8b0", .9, 0), "rohr_dunkel": ("#3c3e3f", .6, .1), "rohr_blank": ("#c4cccf", .4, .5), "anstrich": ("#dcdcd2", .8, 0),
        "gelaender": ("#9aa0a0", .5, .4), "gelaender_fern": ("#9aa0a0", .5, .4), "kollision": ("#ff00ff", 1, 0),
        "stahl_dunkel": ("#2f2d2b", .7, .1), "stegstahl": ("#4a4c4e", .6, .2), "gelaenderstahl": ("#3e4142", .6, .2), "rohr_blech": ("#8b9088", .5, .4), "quader_hell": ("#c2ad83", .9, 0), "oeffnung": ("#050505", 1, 0),
        "bogenstein": ("#5d564c", .95, 0), "fuellung": ("#7d7466", .95, 0),
        "rohrgelaender": ("#9ba0a0", .5, .4)}
ANDERE = {"trennwand": (trennwand, WAND_ORG, (0.0, -1.0)), "rohr_ambros": (rohr_ambros, ROHR_ORG, ROHR_AX),
          "rohr_loebtauer": (rohr_loebtauer, LOE_ORG, LOE_AX), "bienertsteg": (bienertsteg, STEG_ORG, STEG_AX),
          "steg_rohre": (steg_rohre, STEG_ORG, STEG_AX), "rohr_hoch": (rohr_hoch, HOCH_ORG, (0.0, -1.0)), "rohr_tief": (rohr_tief, TIEF_ORG, (0.0, -1.0)), "ufergelaender": (ufergelaender, (0.0, 0.0), (0.0, -1.0)),
          "einlaeufe": (einlaeufe, (0.0, 0.0), (0.0, -1.0))}


def parts():
    bruecke() if B else ANDERE[BAU][0]()


def main():
    ziel = os.path.join(kit.args()[0], BAU + ".glb")
    kit.reset()
    parts()
    if BAU in ("ufergelaender", "einlaeufe"):             # Einzelteile ohne eigene Lage
        kit.export(ziel)
        return print("fertig", BAU, os.path.getsize(ziel) // 1024, "kB", flush=True)
    n = k.tris()
    abschnitte.schneide(k)
    if not FAST:
        k.split(("flussmauer", "beton_platte", "lagerbank", "trennwand"), 4.0)
        k.bake_ao(rays=20, reach=5.0)
    k.build(MATS)
    if not FAST:
        k.fern(__file__, MATS, lambda g: abschnitte.schneide(g["k"]), reach=5.0)
    meta = {}
    org, ax = (B["org"], B["ax"]) if B else ANDERE[BAU][1:]
    if B or BAU == "bienertsteg":
        meta["feld"] = felder() if B else steg_felder()
        r = gelaender(B["feld"]) if B else steg_gelaender()
        if not FAST:
            r.bake_ao(rays=12, reach=.3, skip=("gelaender_fern",))
        r.build(MATS, "FELD_")
    kol.build(MATS, "KOL_")
    kit.export(ziel)
    json.dump({"x": org[0], "z": org[1], "yaw_deg": round(math.degrees(math.atan2(-ax[0], -ax[1])), 5), **meta}, open(ziel[:-4] + ".json", "w"), separators=(",", ":"))
    print("fertig", BAU, "Dreiecke", n, "Kollision", kol.tris(), "Felder", len(meta.get("feld", [])), os.path.getsize(ziel) // 1024, "kB", flush=True)


if __name__ == "__main__":
    for name in [a for a in kit.args()[1:] if not a.startswith("-")] or list(BRUECKEN) + list(ANDERE):
        os.environ["WS_BAU"] = name                        # jeder Bau läuft als eigener Durchgang dieses Skripts
        runpy.run_path(os.path.abspath(__file__), run_name="bau")["main"]()
