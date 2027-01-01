"""Rehefelder Straße 23 (Kennung der Karte DESNATPU1000DtPd, Hausnummer im LoD2 und bei OpenStreetMap gleich).

Belegt
  Freies Foto „Rehefelderstr23 dresden.JPG“ (Wikimedia Commons, Z thomas, CC BY 3.0, Februar 2011, nur angesehen und entzerrt ausgemessen), ganze Straßenseite: honiggelber Klinker mit bündigen Sandsteinbändern, Erdgeschoss
  aus Sandstein mit Stichbogenfenstern, Rundbogentür mit Schlussstein in der Mittelachse, sieben Achsen spiegelgleich, die äußeren je zwei gekoppelt mit Steinfeldern dazwischen und darunter, in der
  Mitte Fenstertüren mit Gitter und Holzbrüstung, gerade Verdachungen im ersten und ein Segmentbogen im zweiten Obergeschoss, rotbraune Fenster, fünf Sandsteingauben, außen gekoppelt und wie die
  mittlere mit Dreiecksgiebel, Wangen aus gelbem Klinker, Schieferdach mit vier Dachfenstern in der Schräge, heller Brandgiebel nach Norden. Haustür mit strahlenförmigem Fächer im Bogen, zwei
  Flügel mit Glas oben und Füllungen unten, Messinggriff. Stabgitter vor beiden Fenstertüren, Keilsteinfugen über den Öffnungen im Erdgeschoss, gerahmte Felder unter den Fenstern.
  Im Schatten ist der Stein etwas dunkler als der Klinker und fast ohne Farbe, der Klinker satt gelb mit dunklen Fugen.
  Denkmalliste: Mietshaus von 1905 bis 1906, Klinker-Werkstein-Fassade.
  DOM1 (GeoSN): Traufe 12,2 m über dem Hausfuß, steile Mansarde bis 17,45 m, Rücksprung an der Straße 2,0 m und am Hof 2,2 m, fast ebenes Oberdach, Schornstein an der Südbrandwand,
  zwei Balkontürme am Hof bis etwa 12 m.
  Orthophotos 2009 bis 2024 (Landeshauptstadt Dresden, GeoSN): vier Gauben zum Hof, dunkle Schieferflächen, fünf Dachfenster im Oberdach, ziegelrote Abdeckung der Brandwände, braune Brüstungen der
  Balkontürme, Pflaster bis an die Hauswand (kein Vorgarten), Plattenweg im Hof, der bei der angenommenen Hoftür auf das Haus trifft.
ANNAHME: Gitter der Kellerfenster (auf dem Foto nur dunkle Öffnungen), helle Abdeckung der Brandwände wie auf dem Foto statt ziegelrot, Hofseite (heller Putz, Fenster, Treppenhaus), Bauart der Balkontürme unter der obersten Platte, Profile der Gesimse, heutiger Zustand der Straßenseite wie 2011
(neuere freie Straßenbilder nicht gefunden, Panoramax am 01.01.2027 ohne Treffer am Haus).
"""
import math

import numpy as np

from fotos22 import kellerfenster
from grundlage import balkonturm, blechgaube, dachfenster_eben, kellergitter, rahmenlinie, schattenkante, strich, ziegelbaender
from haus import UP, e, flaeche, kiste, prisma, rahmen, st
from kessel import schornstein
from nachbarn import fallrohre
from suedhaeuser import Mansarde

GIDS = ["DESNATPU1000DtPd"]
KACHEL = "410_5658"


def rehefelder23(h):
    """Rehefelder Straße 23: Mietshaus aus gelbem Klinker und Sandstein mit drei Geschossen und Schiefermansarde zwischen Brandwänden, siehe rehefelder23.py"""
    NW, NO, SO, SW = (-693.95, -3197.14), (-681.19, -3195.60), (-682.92, -3181.52), (-695.61, -3183.16)
    T, KN, FIRST, TO, TW = 12.20, 17.45, 17.68, 2.00, 2.20
    PUTZ, STEIN, QUADER, WEISS, K, BRAUN = "PutzCreme", "Sandstein", "Naturstein", "Fensterweiss", "KlinkerTrachen", "Fensterbraun"
    O, W, N, S = [SO, NO], [NW, SW], [NO, NW], [SW, SO]
    LO, LW, LN, LS = (math.dist(*f) for f in (O, W, N, S))
    m = Mansarde(h, [NO, NW, SW, SO], [0.0, TW, 0.0, TO], T, KN, 0.02, [])
    h.haupt["rings"] = [[NO, NW, SW, SO][::-1]]
    a, b, c, f = m.innen                          # Oberdach mit flachem First von Brandwand zu Brandwand
    n1, n2 = tuple(np.add(a, b) / 2), tuple(np.add(c, f) / 2)
    eck3 = lambda p, y: [float(p[0]), y, float(p[1])]                                              # noqa: E731
    h.haupt["roof"] = [w for d3 in (((b, KN), (c, KN), (n2, FIRST)), ((b, KN), (n2, FIRST), (n1, FIRST)), ((f, KN), (a, KN), (n1, FIRST)), ((f, KN), (n1, FIRST), (n2, FIRST))) for q in d3 for w in eck3(*q)]
    yg = (0.95, 4.70, 8.35)                       # Fußböden der Hofseite
    aW = (2.55, 5.30, 8.55, 11.20)
    # Straße, Maße aus dem entzerrten Foto
    M = LO / 2
    aO = [M + x for x in (-5.80, -4.25, -2.07, 0.0, 2.07, 4.25, 5.80)]
    paare, einzeln, HB = ((aO[0], aO[1]), (aO[5], aO[6])), (aO[2], aO[4]), 0.46                     # HB: halbe Fensterbreite
    reihen = [dict(y=0.55, stoff=QUADER, br=0.89, fh=1.92, gw=0.12, form="segment"), dict(y=4.35, stoff=K, br=0.92, fh=1.74, gw=0.17, dach="gerade"), dict(y=7.98, stoff=K, br=0.85, fh=1.77, gw=0.17)]
    A = dict(sockel=0.50, sockelstoff="Sockelstein", stein=STEIN, rahmen=BRAUN, tuer="Tuerbraun", teilung="T", b=2 * HB, oben=T, baender=[(1.24, 0.18, 0.05), (3.80, 0.10, 0.05), (4.18, 0.27, 0.13), (10.90, 0.12, 0.05)],
             reihen=reihen, steilbis=False)
    mitte = {0: dict(art="tuer", b=1.37, ab=0.14, bis=3.16, form="rund", gw=0.10, tuerglas=True), 1: dict(br=0.10, fh=2.56, dach=None), 2: dict(br=0.05, fh=2.57, dach="gerade")}
    h.front(*O, {**A, "achsen": [e(x, je=mitte if i == 3 else {}) for i, x in enumerate(aO)]})
    # Hof: Balkontüren an den Türmen, Treppenhausfenster auf halber Höhe zwischen den Geschossen
    hof = [dict(y=y, stoff=PUTZ, br=0.88, fh=1.80, gw=0.10) for y in yg]
    tb = {g: dict(br=0.08, fh=2.55, b=1.15, gewaende=None) for g in range(3)}
    treppe = {0: dict(art="tuer", b=1.05, ab=0.10, bis=2.45, gewaende=None), 1: dict(br=-1.05, fh=1.70), 2: dict(br=-1.05, fh=1.70)}
    h.front(*W, {**A, "sockel": 0.80, "baender": [], "b": 1.05, "rahmen": WEISS, "reihen": hof, "achsen": [e(aW[0], je=tb), e(aW[1]), e(6.93, b=0.95, je=treppe), e(aW[2]), e(aW[3], je=tb)]})

    def oben(h, s):
        n = h.netze[s]
        m.zeichnen(h, s, "Schiefer", {0: (0.0, 0.0), 2: (0.0, 0.0)})
        h.traufgesims(s, O, T, STEIN, 0.44, ende=0.10, hoch=0.62)
        h.traufgesims(s, W, T, PUTZ, 0.26, ende=0.10, hoch=0.30)
        # Sandsteinbänder im Klinker, Steinfelder zwischen und unter den gekoppelten Fenstern
        R, g = rahmen(h, O), HB + 0.17
        offen = [(x - g, x + g, 0.0, T) for x in aO]
        ziegelbaender(h, s, O, (5.08, 6.05, 7.05, 8.66, 9.62), offen, STEIN, 0.15, vor=0.022)
        # Steinfelder laufen ohne Klinkerstreifen bis an Sohlbänke, Verdachungen und Gurtgesims
        felder = [(M - 1.30, M + 1.30, 7.18, 7.92)] + [(x - g, x + g, 4.45, 5.16) for x in einzeln] + [(x - g, x + g, 10.76, 10.91) for x in aO]
        for p, q in paare:
            felder += [(p - g, q + g, 4.45, 5.16), (p - g, q + g, 7.37, 8.72), (p + g, q - g, 5.16, 7.37), (p + g, q - g, 8.72, 10.91)]
        h.pilaster(s, *O, felder, STEIN, 0.025)
        EG = [x for i, x in enumerate(aO) if i != 3]
        if s < 2:
            h.pilaster(s, *O, [(x - 0.42, x + 0.42, 0.70, 1.08) for x in EG], QUADER, 0.02)
            h.pilaster(s, *O, [((p + q) / 2 - 0.09, (p + q) / 2 + 0.09, y, y + 0.62) for p, q in paare for y in (5.40, 6.25, 9.00, 9.85)], STEIN, 0.045)
            h.pilaster(s, *O, [(x + v_ * (g - 0.12) - 0.07, x + v_ * (g - 0.12) + 0.07, 8.48, 8.70) for x in EG for v_ in (-1, 1)], STEIN, 0.10)       # Konsolen der Sohlbänke
            h.pilaster(s, *O, [(x - g - 0.05, x + g + 0.05, y, y + 0.05) for x in EG for y in (5.22, 8.78)], STEIN, 0.17)                               # Wassernase auf den Sohlbänken
            # Schattenkanten unter allem, was vorsteht
            for x in EG:
                for y in (5.15, 8.71):
                    schattenkante(n, R, x - g - 0.05, x + g + 0.05, y, -0.030)
                schattenkante(n, R, x - g - 0.10, x + g + 0.10, 7.28, -0.050)
            schattenkante(n, R, M - g - 0.10, M + g + 0.10, 10.87, -0.050)
            for y, t_ in ((3.80, -0.005), (4.18, -0.005), (10.90, -0.030), (T - 0.62, -0.005)):
                schattenkante(n, R, 0.0, LO, y, t_, 0.11)
            for x0, x1 in ((0.0, M - 0.80), (M + 0.80, LO)):
                schattenkante(n, R, x0, x1, 1.24, -0.005)
            # Bogen über der Fenstertür im zweiten Obergeschoss, das Feld darunter bleibt Klinker
            k = 10 if s == 0 else 6
            bog = lambda i, a, b: (M + a * math.cos(math.pi * i / k), 10.97 + b * math.sin(math.pi * i / k))                                           # noqa: E731
            for i in range(k):
                prisma(n, STEIN, R, [bog(i, 0.60, 0.40), bog(i, 0.76, 0.54), bog(i + 1, 0.76, 0.54), bog(i + 1, 0.60, 0.40)], -0.10, 0.0)
            kiste(n, STEIN, R, M - 0.15, M + 0.15, 3.14, 3.80, -0.15, 0.0)                         # Schlussstein und Bogenwulst der Haustür
            k = 12 if s == 0 else 6
            n.rohr(STEIN, [R.p(M + 0.80 * math.cos(math.pi * i / k), 2.485 + 0.80 * math.sin(math.pi * i / k), -0.05) for i in range(k + 1)], 0.055, 6, enden=False)
            # Fenstertüren: unten Holzfüllung, davor ein Stabgitter zwischen den Gewänden
            for y in (4.45, 8.03):
                kiste(n, BRAUN, R, M - HB, M + HB, y, y + 0.80, 0.06, 0.16)
                for u in (0.10, 0.82):
                    kiste(n, "Gittergrau", R, M - HB - 0.06, M + HB + 0.06, y + u, y + u + 0.035, -0.090, -0.050)
                for i in range(8 if s == 0 else 0):
                    x = M - HB + 0.05 + i * (2 * HB - 0.10) / 7
                    kiste(n, "Gittergrau", R, x - 0.011, x + 0.011, y + 0.13, y + 0.82, -0.081, -0.059)
        if s == 0:
            # Fugen der Gewände und Felder
            for i, x in enumerate(aO):
                for y0, y1 in ((4.45, 7.18), (8.03, 10.77)) if i == 3 else ((5.27, 7.18), (8.83, 10.77)):
                    for v_ in (-1, 1):
                        strich(n, "Schatten", R, (x + v_ * (g + 0.013), y0), (x + v_ * (g + 0.013), y1), 0.026, -0.030)
            for p, q in paare:
                for y in (5.40, 6.25, 9.00, 9.85):
                    rahmenlinie(n, "Fuge", R, (p + q) / 2 - 0.09, (p + q) / 2 + 0.09, y, y + 0.62, 0.022, -0.030)
                rahmenlinie(n, "Fuge", R, p - g + 0.10, q + g - 0.10, 7.66, 8.44, 0.022, -0.030)
            for a_, b_, y0 in ((-0.92, 0.92, 7.38), (-1.25, -1.05, 7.26), (1.05, 1.25, 7.26)):   # Tafel zwischen den Fenstertüren mit zwei schmalen Seitenfeldern
                rahmenlinie(n, "Fuge", R, M + a_, M + b_, y0, 7.84, 0.022, -0.030)
            for x in EG:
                rahmenlinie(n, "Fuge", R, x - 0.42, x + 0.42, 0.70, 1.08, 0.024)
                for v_ in (-1, 1):
                    strich(n, "Fuge", R, (x + v_ * (HB + 0.133), 1.44), (x + v_ * (HB + 0.133), 3.30), 0.024)
                for w in (-38, -20, 0, 20, 38):   # Keilsteine über den Stichbögen
                    s_, c_ = math.sin(math.radians(w)), math.cos(math.radians(w))
                    a_, b_ = min(0.62 / max(abs(s_), 1e-6), 0.96 / c_), min(1.15 / c_, 0.765 / max(abs(s_), 1e-6))      # bis zur Mitte zwischen den gekoppelten Fenstern
                    strich(n, "Fuge", R, (x + a_ * s_, 2.55 + a_ * c_), (x + b_ * s_, 2.55 + b_ * c_), 0.020)
            for w in (-78, -58, -38, 38, 58, 78):
                s_, c_ = math.sin(math.radians(w)), math.cos(math.radians(w))
                b_ = min(1.45, 1.22 / c_)
                strich(n, "Fuge", R, (M + 0.88 * s_, 2.475 + 0.88 * c_), (M + b_ * s_, 2.475 + b_ * c_), 0.020)
            # Haustür: geschnitzter Fächer im Bogen, Kämpfer, helle Kanten der Füllungen, Messinggriff
            r_, yk = 0.66, 2.475
            flaeche(n, "Tuerbraun", [R.p(M + r_ * math.cos(math.pi * i / 12), yk + r_ * math.sin(math.pi * i / 12), 0.285) for i in range(13)], st(0.4, 0.0), R.a)
            for i in range(1, 8):
                c_, s_ = math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)
                strich(n, "Tuerkante", R, (M + 0.17 * c_, yk + 0.17 * s_), (M + 0.60 * c_, yk + 0.60 * s_), 0.030, 0.275)
            for r_ in (0.17, 0.62):
                for i in range(10):
                    strich(n, "Tuerkante", R, (M + r_ * math.cos(math.pi * i / 10), yk + r_ * math.sin(math.pi * i / 10)), (M + r_ * math.cos(math.pi * (i + 1) / 10), yk + r_ * math.sin(math.pi * (i + 1) / 10)), 0.030, 0.275)
            kiste(n, "Tuerkante", R, M - 0.685, M + 0.685, 2.36, 2.475, 0.22, 0.32)
            for a_, b_ in ((M - 0.62, M - 0.07), (M + 0.07, M + 0.62)):
                for y0, y1 in ((0.28, 0.62), (0.72, 1.04), (1.14, 2.24)):
                    rahmenlinie(n, "Tuerkante", R, a_ + 0.06, b_ - 0.06, y0, y1, 0.030, 0.285)
            kiste(n, "Tuerkante", R, M - 0.035, M + 0.035, 0.16, 2.36, 0.255, 0.32)
            kiste(n, "Messing", R, M + 0.055, M + 0.095, 1.00, 1.30, 0.262, 0.30)
            kiste(n, "Messing", R, M + 0.055, M + 0.190, 1.155, 1.180, 0.225, 0.262)
        ziegelbaender(h, s, O, [1.62 + 0.42 * i for i in range(5)], [(x - w, x + w, 0.0, 3.8) for x, w in ((x, 0.80 if x == M else g - 0.04) for x in aO)], "Fuge", 0.022)
        # Brandwände über dem Dach mit ziegelroter Abdeckung
        for f, a, b in ((S, TW, TO), (N, TO, TW)):
            L = math.dist(*f)
            h.giebel(s, *f, [(0.0, 0.10), (a, KN - T + 0.24), (L - b, KN - T + 0.24), (L, 0.10)], PUTZ, y=T, t=0.015, dicke=0.30, kante=0.10, unter=0.3, abdeckung=STEIN)
        for x, b, doppel, spitz in ((sum(paare[0]) / 2, 1.42, True, True), (aO[2], 0.80, False, False), (M, 0.80, False, True), (aO[4], 0.80, False, False), (sum(paare[1]) / 2, 1.42, True, True)):
            h.gaube(s, *O, x, T + 0.42, b, 1.28, t=0.10, tief=1.15, stein=STEIN, giebel=spitz, rahmen=BRAUN, doppel=doppel, kopf=0.22, gesims=True, teilung="T")
            for vz in (-1, 1):                    # Wangen aus gelbem Klinker
                u = x + vz * (b / 2 + 0.215)
                flaeche(n, K, [R.p(u, T, 0.115), R.p(u, T, 0.95), R.p(u, T + 1.86, 0.95), R.p(u, T + 1.86, 0.115)], st(0.42), R.u * vz)
        steig, L_ = (KN - T) / TO, math.hypot(KN - T, TO)
        for x in (2.90, 6.00, 9.95, 12.60):       # Dachfenster in der Schräge
            p, hoch, ab = (lambda y: R.p(0, y, (y - T) / steig)), R.a * ((KN - T) / L_) + UP * (TO / L_), 0.05
            for stoff, b, y0, y1, ab in (("Blechgrau", 0.40, 15.00, 16.22, 0.05), ("GlasHaus", 0.33, 15.09, 16.13, 0.065)):
                V = [p(y) + R.u * (x + v_ * b) + hoch * ab for v_, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]
                if s < 2:
                    flaeche(n, stoff, V, st(0.45, 0.0), hoch)
        for i, x in enumerate(aW):                # über den Türmen führt eine Tür auf die oberste Platte
            blechgaube(h, s, W, x, 1.40, T + 0.10 if i in (0, 3) else T + 0.42, T + 2.55, (KN - T) / TW, fenster=(x,), fb=0.95, tuer=i in (0, 3))
        for x, z, b, l in ((-689.8, -3194.1, 1.15, 1.35), (-690.7, -3190.0, 1.15, 1.35), (-691.1, -3185.2, 1.15, 1.35), (-685.65, -3194.3, 0.85, 1.00), (-687.2, -3184.0, 0.85, 1.00)):
            dachfenster_eben(h, s, W, (x, z), KN + 0.12, b, l)
        schornstein(h, s, S, 5.60, 0.62, KN - 0.1, 18.65, 1.10, 0.52)
        for x0, x1 in ((0.25, 3.95), (8.75, 12.45)):
            balkonturm(h, s, W, x0, x1, 1.85, (yg[0], yg[1], yg[2], T - 0.10))
        if s < 2:                                 # Plattenweg im Hof von der Hoftür zum Garten, im Orthophoto 2018 zu sehen
            for p, q, b in (((-695.2, -3190.45), (-702.4, -3191.10), 1.0), ((-702.4, -3191.60), (-702.6, -3186.60), 1.0), ((-702.4, -3191.30), (-704.0, -3193.90), 0.9)):
                L, k = math.dist(p, q), 4
                u = np.subtract(q, p) / L
                w = np.array([-u[1], u[0]]) * b / 2
                P = [np.asarray(p) + u * L * i / k for i in range(k + 1)]
                hoch = lambda x: np.array([h.lokal(x)[0], h.boden(*x) - h.ref + 0.06, h.lokal(x)[1]])          # noqa: E731
                for x, y in zip(P, P[1:]):
                    flaeche(n, "Wegplatten", [hoch(x - w), hoch(y - w), hoch(y + w), hoch(x + w)], st(0.45, 0.0), UP)
            kellergitter(h, s, O, EG, 0.10, 0.62, 0.30, "Sockelstein")
            kellerfenster(h, s, W, (5.30, 8.45), 0.30, 0.70, 0.32)
            fallrohre(h, s, O, (0.10,), T)
            fallrohre(h, s, W, (4.25, LW - 0.2), T)
    return dict(traufe=T, dach="Putzgrau", flachstoff="Putzgrau", mansarde=False, rueckwand=PUTZ, rueckreihen=yg, zutaten=[oben],
                fassade={PUTZ: ("e8dcc6", 1), K: ("c9a570", 4, "FassadeKlinker"), QUADER: ("b3a88f", 7), STEIN: ("ada289", 7), "Sockelstein": ("a89a80", 7), "Fuge": ("877d69", 7), "Schatten": ("6c6250", 7), BRAUN: ("74443a", 1),
                         "Tuerbraun": ("4c372b", 1), "Tuerkante": ("77543f", 1), "Messing": ("b0914e", 1), "Kellerloch": ("2a2622", 1)})
