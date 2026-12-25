"""Kesselsdorfer Straße 33, 44 und 52: drei verwandte Mietshäuser mit breitem Mittelrisalit und vollem viertem Geschoss.

Belege: je ein Foto bei Wikimedia Commons (nur angesehen), eingemessen über Grundriss, Gelände und die Dachkante aus DOM1 (1,7, 2,0 und 1,8 px Restfehler bei 1.280 px Breite); Orthophotos 2009 bis 2025 für Dach,
Gauben, Schornsteine und die abgewandten Seiten; Dachhöhen aus DOM1. Keine Ladennamen.
"""
import math

import numpy as np
from shapely.geometry import Polygon

from fotos22 import kellerfenster
from gohliser import balusterbalkon
from haus import UP, d, e, flaeche, kiste, leibung, oeffnung, rahmen, scheibe, spann, st, wand, R0
from kessel import schornstein
from nachbarn import fallrohre
from platz import bankkonsolen, dachfenster, konsole, steinbalkon

W = "Sandstein"


class Plan:
    """Hauskoordinaten: x von der Südwestecke nach Osten, y nach Norden (Meter)"""

    def __init__(self, sw, so):
        self.o, self.L = np.array(sw, float), math.dist(sw, so)
        self.u = np.subtract(so, sw) / self.L
        self.v = np.array([self.u[1], -self.u[0]])

    def __call__(self, x, y):
        return tuple(float(w) for w in self.o + self.u * x + self.v * y)


def umriss(h, ring):
    """Grundriss durch die gemessenen Ecken ersetzen, nur noch ein Baukörper"""
    h.teile[:] = [h.haupt]
    h.haupt["rings"] = [[tuple(p) for p in ring]]
    h.umriss = Polygon(ring)


def vorlage(p, q, x0, x1, vor):
    """Risalit vor der Wand p-q von x0 bis x1: Wandpunkte und Ecken des Risalits [a, a', b', b]"""
    p, q = np.array(p, float), np.array(q, float)
    u = (q - p) / math.dist(p, q)
    aus = np.array([-u[1], u[0]])
    a, b = p + u * x0, p + u * x1
    return [tuple(map(float, w)) for w in (a, a + aus * vor, b + aus * vor, b)]


def dach(h, ecken, first, kn, hf, risalite=()):
    """Walmdach über den vier Hausecken (gleiche Höhe kn über der Wandflucht), dazu höher liegende Dreiecke über den Risaliten.
    risalite: [(Front, Vorsprung, Höhe an der Wand, Spitze, Höhe der Spitze)]"""
    sw, so, no, nw = ecken
    f0, f1 = first
    D = [[(sw, kn), (so, kn), (f1, hf), (f0, hf)], [(so, kn), (no, kn), (f1, hf)], [(no, kn), (nw, kn), (f0, hf), (f1, hf)], [(nw, kn), (sw, kn), (f0, hf)]]
    for f, vor, H, P, hp in risalite:
        u = np.subtract(f[1], f[0]) / math.dist(*f)
        ein = np.array([u[1], -u[0]])
        t = float(np.subtract(P, f[0]) @ ein)
        r = (hp - H) / t
        a, b = (tuple(np.array(w) + ein * vor) for w in f)
        D.append([(f[0], H), (f[1], H), (b, H + r * vor), (P, hp + 0.02), (a, H + r * vor)])
    h.haupt["roof"] = [float(w) for V in D for i in range(1, len(V) - 1) for (x, z), y in (V[0], V[i], V[i + 1]) for w in (x, y, z)]
    h.haupt["gables"] = []


def absatz(h, s, f, vor, H, P, hp, kn, stoff="Blechgrau"):
    """Blechkanten zwischen dem höheren Dach über dem Risalit und den Dachflächen daneben"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    u = np.subtract(f[1], f[0]) / L
    x, t = float(np.subtract(P, f[0]) @ u), float(np.subtract(P, f[0]) @ np.array([u[1], -u[0]]))
    r = (hp - H) / t
    for a, vz in ((0.0, -1), (L, 1)):
        flaeche(n, stoff, [R.p(a, kn - 0.05, vor), R.p(a, H + r * vor + 0.05, vor), R.p(x, hp + 0.07, t), R.p(x, hp - 0.05, t)], st(0.5, 0.0), R.u * vz)
        if s < 2:
            n.rohr(stoff, [R.p(a, H + r * vor + 0.04, vor), R.p(x, hp + 0.06, t)], 0.05, 4, enden=False)


def wange(h, s, f, stoff, T, H, vor, r, kn, steig, mans=2.7, seiten=(0, 1)):
    """Seitenwände des vollen Dachgeschosses über der Mansardtraufe T: vorn bis unter das eigene Dach, dahinter bis unter die Nachbarfläche"""
    n, R, L = h.netze[s], rahmen(h, f), math.dist(*f)
    t = vor + (kn - T) / (mans - steig)
    for x, vz in [((0.0, -1), (L, 1))[i] for i in seiten]:
        flaeche(n, stoff, [R.p(x, T - 0.3, 0.0), R.p(x, H, 0.0), R.p(x, H + r * vor, vor), R.p(x, T - 0.3, vor)], st(0.45, 1.0), R.u * vz)
        flaeche(n, stoff, [R.p(x, T - 0.3, vor), R.p(x, kn, vor), R.p(x, kn + steig * (t - vor), t), R.p(x, T, vor)], st(0.45, 1.0), R.u * vz)


def kranz(h, s, f, y, vor_, hoch, tief=1.0, **k):
    """Gesims eines Risalits, das an beiden Seiten um die Ecke läuft"""
    u = np.subtract(f[1], f[0]) / math.dist(*f)
    ein = np.array([u[1], -u[0]]) * tief
    h.traufgesims(s, [tuple(np.array(f[0]) + ein), f[0], f[1], tuple(np.array(f[1]) + ein)], y, W, vor_=vor_, hoch=hoch, ende=0.06, **k)


def tief_fenster(tief, rahmen_, teilung="drei", stoff=W):
    """Füllung einer Wandöffnung (art=loch): Leibung und Fenster in der Tiefe tief"""
    def bau(h, s, R, o):
        if s < 2:
            leibung(h.netze[s], stoff, R, o, tief, st(0.38, 0.0, 0.78), 0.0, True)
        scheibe(h.netze[s], R, o, s, rahmen_, (round(spann(o)[0], 1), round(spann(o)[2], 1), h.ort[0]), teilung, tief=tief if s < 2 else -0.003)
    return bau


def laden(x0, x1, y0, y1, tuer=None, schwelle=None, rahmen_="Ladengrau", tief=0.30, stoff=W, brust=W, teilung="einfach"):
    """Ladenöffnung x0 bis x1 mit Fenster ab y0 und wahlweise Tür (Anfang, Ende) ab schwelle. Liefert den Eintrag für je"""
    unten = schwelle if tuer else y0

    def bau(h, s, R, o):
        n, t = h.netze[s], tief if s < 2 else -0.003
        if s < 2:
            leibung(n, stoff, R, o, tief, st(0.38, 0.0, 0.78), 0.0, True)
        k = (round(x0, 1), round(y1, 1), h.ort[0])
        teile = [(x0, x1)]
        if tuer:
            scheibe(n, R, oeffnung(sum(tuer) / 2, tuer[1] - tuer[0], schwelle, y1), s, rahmen_, k + (1,), "hoch", tief=t)
            teile = [(a, b) for a, b in ((x0, tuer[0]), (tuer[1], x1)) if b - a > 0.1]
            for a, b in teile:                    # Brüstung unter dem Schaufenster
                kiste(n, brust, R, a, b, schwelle - 0.1, y0, 0.0 if s < 2 else 0.004, tief + 0.02)
                if s < 2:
                    kiste(n, W, R, a, b, y0 - 0.02, y0 + 0.05, -0.06, tief)
        for a, b in teile:
            scheibe(n, R, oeffnung((a + b) / 2, b - a, y0, y1), s, rahmen_, k + (2,), teilung, tief=t)
    return dict(art="loch", o=oeffnung((x0 + x1) / 2, x1 - x0, unten, y1), bau=bau)


def verdach(h, s, f, xs, y, halb, art="gerade", fries=0.0, giebel=0.40):
    """Fensterverdachung mit Unterkante y; fries: Höhe des glatten Felds darunter"""
    if s == 2:
        h.pilaster(s, *f, [(x - halb, x + halb, y, y + 0.22) for x in xs], W, 0.02)
        return
    if fries:
        h.pilaster(s, *f, [(x - halb + 0.16, x + halb - 0.16, y - fries, y) for x in xs], W, 0.05)
    h.pilaster(s, *f, [(x - halb + 0.05, x + halb - 0.05, y, y + 0.10) for x in xs], W, 0.13)
    h.pilaster(s, *f, [(x - halb, x + halb, y + 0.10, y + 0.22) for x in xs], W, 0.20)
    if art == "dreieck":
        n, R = h.netze[s], rahmen(h, f)
        for x in xs:
            a, b, m = (x - halb, y + 0.22), (x + halb, y + 0.22), (x, y + 0.22 + giebel)
            flaeche(n, W, [R.p(*w, -0.10) for w in (a, b, m)], st(0.45, 0.0), R.a)
            for p, q in ((a, m), (m, b)):         # schräge Gesimse
                c = 0.10
                flaeche(n, W, [R.p(p[0], p[1], -0.20), R.p(q[0], q[1], -0.20), R.p(q[0], q[1] + c, -0.20), R.p(p[0], p[1] + c, -0.20)], st(0.5, 0.0), R.a)
                flaeche(n, W, [R.p(p[0], p[1] + c, -0.20), R.p(q[0], q[1] + c, -0.20), R.p(q[0], q[1] + c, 0.0), R.p(p[0], p[1] + c, 0.0)], st(0.55, 0.0), UP)
                flaeche(n, W, [R.p(p[0], p[1], -0.20), R.p(q[0], q[1], -0.20), R.p(q[0], q[1], -0.10), R.p(p[0], p[1], -0.10)], st(0.35, 0.0), -UP)


def baenke(h, s, f, xs, y, halb, feld=0.0):
    """Schlichte Sohlbank mit Oberkante y, feld: Höhe des Brüstungsfelds darunter"""
    if s < 2:
        h.pilaster(s, *f, [(x - halb, x + halb, y - 0.12, y) for x in xs], W, 0.12)
        if feld:
            h.pilaster(s, *f, [(x - halb + 0.10, x + halb - 0.10, y - 0.12 - feld, y - 0.12) for x in xs], W, 0.03)


def podest(h, s, f, x0, x1, oben, stufen, tritt=0.30, tief=1.05):
    """Treppe mit Stufen nach drei Seiten vor zwei Türen"""
    n, R = h.netze[s], rahmen(h, f)
    fuss = h.grund(*f)
    for i in range(stufen):
        w = i * tritt
        kiste(n, "Sockelstein", R, x0 - w, x1 + w, fuss - 0.4, oben - i * (oben - fuss) / stufen, -tief - w, 0.0)


def hofbalkone(h, s, f, x0, x1, t, hoehen, oben, stoff="Holzbraun"):
    """Balkonturm auf der Hofseite: Pfosten, Böden und dichte Holzgeländer (Form nach Luftbildern, Teilung Annahme)"""
    n, R = h.netze[s], rahmen(h, f)
    fuss = h.grund(*f) - 0.3
    for x in (x0 + 0.07, x1 - 0.07):
        kiste(n, stoff, R, x - 0.07, x + 0.07, fuss, oben, -t, -t + 0.14)
    for y in hoehen:
        kiste(n, stoff, R, x0, x1, y - 0.20, y, -t + 0.02, 0.0)
        kiste(n, stoff, R, x0 + 0.14, x1 - 0.14, y + 0.12, y + 0.98, -t + 0.03, -t + 0.07)
        for x in (x0 + 0.03, x1 - 0.07):
            kiste(n, stoff, R, x, x + 0.04, y + 0.12, y + 0.98, -t + 0.14, 0.0)


def kessel33(h):
    """Kesselsdorfer Straße 33: cremegelber Putzbau mit Sandsteingliederung, breiter Mittelrisalit mit vollem viertem Geschoss, darin zwei Achsen mit flachen Balkonen übereinander, Schiefermansarde an den Ecken.
    Belegt: Straßen- und Westfront, Freitreppe vor den beiden Eingängen, Gauben, Dachform, Schornsteine, Fensterachsen und zwei hölzerne Balkontürme der Hofseite.
    ANNAHME: Ostfront spiegelbildlich zur Westfront, Teilung der Hoffenster und der Balkone, Muster der Gitter. Die beiden kleinen Dachterrassen über der Hofseite sind weggelassen"""
    T, K, F = 12.05, "Putzcreme", "Fensterrot"
    sw, so, no, nw = (-2614.05, 815.3), (-2594.35, 811.68), (-2597.28, 795.71), (-2617.0, 799.18)
    H = Plan(sw, so)
    b, c, d_, e_ = vorlage(no, nw, 2.66, 17.70, 0.30)
    umriss(h, [sw, so, no, b, c, d_, e_, nw])
    S, O, NL, NM, NR, WE = [sw, so], [so, no], [no, b], [c, d_], [e_, nw], [nw, sw]
    kn, hf, vor, HM = 14.15, 17.55, 0.30, 14.42
    first, P = (H(7.7, 8.4), H(12.0, 8.4)), H(9.9, 8.4)
    dach(h, (sw, so, no, nw), first, kn, hf, [(NM, vor, HM, P, hf)])
    r = (hf - HM) / 8.1
    A = dict(sockel=1.22, sockelstoff="Quaderstein", stein=W, rahmen=F, tuer="Holzrot", teilung="T", b=0.90, oben=T, baender=[(4.36, 0.32, 0.12)], reihen=[
        dict(y=0.92, stoff=K, br=1.09, fh=1.83, gewaende=None, leibung=W), dict(y=4.55, stoff=K, br=0.97, fh=1.77, gw=0.16, leibung=W), dict(y=8.00, stoff=K, br=0.93, fh=1.56, gw=0.15, leibung=W)])
    B = {**A, "oben": HM - 0.10, "reihen": [*A["reihen"], dict(y=12.05, stoff=K, br=0.24, fh=1.26, gw=0.15)]}
    eg = {0: dict(b=1.02)}
    voll = {0: dict(b=1.02), 3: dict(b=0.78)}
    m1, m2 = 5.725, 9.275                         # Achsen der Balkone

    def balkonachse(x, tuer):
        og = {g: dict(art="loch", o=oeffnung(x, 2.13, y0, y1, form), bau=tief_fenster(0.36, F)) for g, y0, y1, form in ((1, 4.72, 7.37, "gerade"), (2, 8.10, 10.84, "korb"))}
        return e(x, je={0: laden(x - 1.13, x + 1.13, 1.42, 3.70, tuer, 0.92, F, 0.36, brust="Quaderstein"), **og, 3: dict(art="d", b=0.62)})
    xm = (1.23, 3.17, 12.02, 13.95)
    h.front(*S, {**A, "achsen": [e(x, b=w, je={0: dict(art="tuer", b=1.15, ab=0.92, bis=3.3)} if x == 9.7 else {}) for x, w in ((5.9, 0.95), (8.0, 0.60), (9.7, 1.0), (11.5, 0.60), (13.7, 0.95))]
                + [e(x, je={g: dict(o=oeffnung(x, 1.9, y + 0.10, y + 2.45), teilung="drei") for g, y in ((0, 1.24), (1, 4.60), (2, 8.02))}) for x in (2.3, 17.2)]})
    h.front(*O, {**A, "achsen": [e(x, je=eg) for x in (4.0, 5.8, 7.8, 10.2, 13.15)]})
    h.front(*NL, {**A, "achsen": [e(1.60, b=1.0)]})
    h.front(*NM, {**B, "steilbis": False, "achsen": [e(x, je=voll) for x in xm] + [balkonachse(m1, (6.30, 6.855)), balkonachse(m2, (8.60, 9.25))]})
    h.front(*NR, {**A, "achsen": [e(1.05, b=1.0)]})
    h.front(*WE, {**A, "achsen": [e(x, je=eg) for x in (3.03, 6.05, 8.45, 10.40, 12.15)]})

    def oben(h, s):
        h.traufgesims(s, [e_, nw, sw, so, no, b], T, W, vor_=0.42, hoch=0.40)
        kranz(h, s, NM, HM - 0.05, 0.40, 0.40)
        kranz(h, s, NM, 12.24, 0.22, 0.42, tief=0.30, rinne=False)
        wange(h, s, NM, K, T, HM, vor, r, kn, 0.43)
        absatz(h, s, NM, vor, HM, P, hf, kn)
        for f, xs, art in ((NM, xm, "gerade"), (NL, (1.60,), "dreieck"), (NR, (1.05,), "dreieck"), (WE, (3.03, 6.05, 8.45, 10.40, 12.15), "gerade"), (O, (4.0, 5.8, 7.8, 10.2, 13.15), "gerade")):
            verdach(h, s, f, xs, 7.74, 0.88, art)
            if f is NM:
                bankkonsolen(h, s, f, xs, 5.40, 1.50)
            else:
                baenke(h, s, f, xs, 5.50, 0.80)
        for f, xs in ((NM, (1.23, 3.17, m1 - 0.7, m2 + 0.7, 12.02, 13.95)), (NL, (1.60,)), (NR, (1.05,)), (WE, (3.03, 6.05, 8.45, 10.40, 12.15)), (O, (4.0, 5.8, 7.8, 10.2, 13.15)), (S, (5.9, 8.0, 11.5, 13.7))):
            kellerfenster(h, s, f, xs, 0.62, 0.60, 0.27)
        # Balkonachsen: Pfeiler neben den Türen, flache Platten auf Konsolen
        for x in (m1, m2):
            h.pilaster(s, *NM, [(x + vz * 1.245 - 0.18, x + vz * 1.245 + 0.18, y0, y1) for vz in (-1, 1) for y0, y1 in ((4.68, 7.40), (8.02, 10.42))], W, 0.12)
            h.pilaster(s, *NM, [(x + vz * 1.245 - 0.24, x + vz * 1.245 + 0.24, 10.42, 10.60) for vz in (-1, 1)], W, 0.19)
            for y in (4.68, 8.02):
                steinbalkon(h, s, NM, x - 1.58, x + 1.58, y, (x - 1.245, x + 1.245), t=0.52, khoch=0.60)
        podest(h, s, NM, 6.0, 9.6, 0.92, 6)
        if s < 2:                                 # Handläufe der Freitreppe
            n, R = h.netze[s], rahmen(h, NM)
            fuss = h.grund(*NM)
            for x in (6.25, 8.45):
                pf = [R.p(x, 1.85, -0.25), R.p(x, 1.85, -1.10), R.p(x, fuss + 0.95, -2.55), R.p(x, fuss, -2.55)]
                n.rohr("Gusseisen", pf, 0.022, 5 if s == 0 else 3, enden=False)
                n.rohr("Gusseisen", [R.p(x, 1.85, -1.10), R.p(x, 0.90, -1.02)], 0.02, 4, enden=False)
        for f, xs in ((WE, (3.2, 6.1, 8.5, 10.6, 12.4)), (O, (3.8, 5.7, 7.8, 10.2, 13.0)), (NL, (1.62,)), (NR, (0.98,)), (S, (2.3, 5.7, 13.1, 16.6))):
            for x in xs:
                h.gaube(s, *f, x, T + 0.45, 0.68, 1.10, t=0.12, tief=1.9, stoff="Schiefer", stein=W, giebel=False, rahmen=F, kopf=0.24, gesims=True, teilung="T")
        dachfenster(h, s, S, kn, 0.405, [(x, 4.2) for x in (7.3, 9.1, 10.6, 12.6)], b=1.35, hoch=1.3)
        schornstein(h, s, WE, 7.7, 5.3, 15.6, 17.75, 0.9, 0.5)
        schornstein(h, s, O, 8.2, 5.6, 15.6, 17.75, 0.9, 0.5)
        for x0, x1 in ((0.65, 3.95), (15.45, 18.95)):
            hofbalkone(h, s, S, x0, x1, 1.75, (1.25, 4.60, 8.02), 11.3)
        fallrohre(h, s, NR, (0.12,), T)
        fallrohre(h, s, NL, (2.54,), T)
        fallrohre(h, s, S, (4.6, 14.9), T)
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", rueckreihen=(0.92, 4.55, 8.0), dachloch=[(NM, 0.0, 15.04, 0.0)], zutaten=[oben])


def blind(h, s, f, x, b, y0, y1, gw=0.16):
    """Blindfenster: nur das Steingewände auf der geschlossenen Wand"""
    h.pilaster(s, *f, [(x - b / 2 - gw, x - b / 2, y0 - 0.02, y1), (x + b / 2, x + b / 2 + gw, y0 - 0.02, y1), (x - b / 2 - gw, x + b / 2 + gw, y1, y1 + gw)], W, 0.04)


def kessel44(h):
    """Kesselsdorfer Straße 44: Mietshaus mit vier vollen Geschossen, flachem Walmdach, Läden im Erdgeschoss, Mittelrisalit mit Doppelfenstern, Balkon und kleinem Giebel.
    Belegt: Süd- und Westfront mit einem Blindfenster je Geschoss, Traufen, Dachform, Schornsteine, sechs Achsen der Hofseite. Das Foto zeigt den Zustand vor der Erneuerung;
    die Luftbilder ab 2018 zeigen helle Wände. ANNAHME: genauer Putzton, Ostfront spiegelbildlich zur Westfront, Fenstermaße der Hofseite, Hofeingang"""
    T, K, F, G = 13.38, "PutzHell", "Fensterweiss", "Ladengrau"
    sw, so, no, nw = (-2470.44, 748.87), (-2454.46, 746.43), (-2456.46, 732.66), (-2472.46, 734.99)
    H = Plan(sw, so)
    b, c, d_, e_ = vorlage(sw, so, 3.38, 12.80, 0.25)
    umriss(h, [sw, b, c, d_, e_, so, no, nw])
    SL, SM, SR, O, N, WE = [sw, b], [c, d_], [e_, so], [so, no], [no, nw], [nw, sw]
    kn, hf, HM = 13.50, 16.95, 13.80
    first, P = (H(7.1, 7.1), H(9.1, 7.1)), H(8.3, 5.3)
    dach(h, (sw, so, no, nw), first, kn, hf, [(SM, 0.25, HM, P, 16.05)])
    A = dict(sockel=0.42, sockelstoff="Putzgrau", stein=W, rahmen=F, tuer="Holzbraun", teilung="T", b=0.90, oben=T - 0.05, baender=[(3.60, 0.24, 0.12)], reihen=[
        dict(y=0.30, stoff="Putzcreme", br=0.85, fh=1.80, gewaende=None, leibung="Putzcreme"), dict(y=3.80, stoff=K, br=0.93, fh=1.86, gw=0.16), dict(y=7.25, stoff=K, br=0.93, fh=1.76, gw=0.16), dict(y=10.80, stoff=K, br=0.81, fh=1.24, gw=0.14)])
    M = {**A, "oben": HM - 0.10}
    zu, klein = {0: dict(art="-")}, {3: dict(b=0.70)}
    xs, xw, xo, xn = (2.05, 5.16, 8.12), (5.60, 7.25), (6.80, 8.43), (2.1, 4.7, 7.4, 10.2, 12.5, 15.0)
    og = lambda x, **k: {**klein, **k, 0: dict(art="-")}                                                              # noqa: E731
    h.front(*SL, {**A, "achsen": [e(1.90, je={**klein, 0: laden(1.15, 2.70, 0.52, 2.93, rahmen_=G, stoff="Putzcreme")})]})
    h.front(*SM, {**M, "achsen": [
        dict(d(2.05), je={0: laden(0.87, 3.27, 0.52, 2.93, (0.87, 1.70), 0.30, G, stoff="Putzcreme", brust="Putzcreme"), 3: dict(b=0.71)}),
        e(5.16, je={0: laden(4.50, 5.90, 0.52, 2.93, rahmen_=G, stoff="Putzcreme"), 1: dict(o=oeffnung(5.16, 0.88, 3.90, 6.59)), 3: dict(b=0.70)}),
        dict(d(8.12), je={0: laden(6.90, 9.30, 0.52, 2.93, (8.42, 9.30), 0.30, G, stoff="Putzcreme", brust="Putzcreme"), 3: dict(b=0.71)})]})
    h.front(*SR, {**A, "achsen": [e(1.55, je={**klein, 0: laden(0.86, 2.22, 0.52, 2.93, rahmen_=G, stoff="Putzcreme")})]})
    h.front(*O, {**A, "achsen": [e(x, je={3: dict(art="-")}) for x in xo] + [e(x, b=0.60, je={0: dict(art="-"), 1: dict(art="-"), 2: dict(art="-")}) for x in (3.7, 6.8, 8.0, 10.6)]})
    h.front(*N, {**A, "achsen": [e(x, je={3: dict(b=0.80), **({0: dict(art="tuer", b=1.15, ab=0.35, bis=2.75)} if x == 7.4 else {})}) for x in xn]})
    h.front(*WE, {**A, "achsen": [e(x, je={3: dict(art="-")}) for x in xw] + [e(x, b=0.60, je={0: dict(art="-"), 1: dict(art="-"), 2: dict(art="-")}) for x in (3.4, 6.04, 7.2, 10.3)]})

    def oben(h, s):
        h.traufgesims(s, [e_, so, no, nw, sw, b], T, W, vor_=0.38, hoch=0.26, ende=0.10)
        kranz(h, s, SM, HM - 0.05, 0.38, 0.30)
        absatz(h, s, SM, 0.25, HM, P, 16.05, kn)
        n, R = h.netze[s], rahmen(h, SM)
        for x, vz in ((0.0, -1), (9.42, 1)):      # Seiten des Risalits über der Traufe der Nachbarfronten
            flaeche(n, K, [R.p(x, T - 0.3, 0.0), R.p(x, HM, 0.0), R.p(x, HM + 0.1, 0.25), R.p(x, T - 0.3, 0.25)], st(0.45, 1.0), R.u * vz)
        h.giebel(s, *SM, [(3.72, 0.0), (5.16, 0.52), (6.60, 0.0)], K, [], y=HM - 0.02, t=-0.12, tiefe=1.6, first=(5.16, 0.52), kante=0.12)
        # Hauptgesims unter dem obersten Geschoss, am Risalit unterbrochen
        h.traufgesims(s, [e_, so, no, nw, sw, b], 11.36, W, vor_=0.34, rinne=False, hoch=0.52, ende=0.02)
        for f, x1, x2 in ((SL, (1.90,), ()), (SR, (1.55,), ()), (SM, (5.16,), (2.05, 8.12)), (WE, (*xw, 8.80), ()), (O, (5.25, *xo), ())):
            for halb, xx in ((0.78, x1), (1.30, x2)):
                if not xx:
                    continue
                art = f is SM and xx is x1
                if not art:
                    verdach(h, s, f, xx, 6.98, halb + 0.10, fries=0.24)
                    baenke(h, s, f, xx, 4.68, halb, 0.56)
                verdach(h, s, f, xx, 10.42 if f not in (WE, O) else 10.30, halb + 0.10, fries=0.32)
                bankkonsolen(h, s, f, xx, 8.02, 2 * halb)
        verdach(h, s, SM, (5.16,), 6.92, 0.92, "dreieck", fries=0.16, giebel=0.42)
        for f, x in ((WE, 8.80), (O, 5.25)):
            for y0, y1 in ((4.73, 6.59), (8.18, 9.94)):
                blind(h, s, f, x, 0.90, y0, y1)
        for f, xx in ((SL, (1.85,)), (SR, (1.47,)), (SM, (5.16,))):
            baenke(h, s, f, xx, 11.60, 0.60)
        baenke(h, s, SM, (2.05, 8.12), 11.60, 1.05)
        steinbalkon(h, s, SM, 4.02, 6.30, 3.86, (4.45, 5.87), t=0.78, g="Gittercreme", khoch=0.55)
        if s == 0:                                # Fugen im Erdgeschossputz
            for f, luecken in ((SL, [(1.10, 2.75)]), (SM, [(0.82, 3.32), (4.45, 5.95), (6.85, 9.35)]), (SR, [(0.81, 2.27)])):
                L, a, st_ = math.dist(*f), 0.0, []
                for u, o in (*luecken, (L, L)):
                    if u - a > 0.12:
                        st_.append((a + 0.02, u - 0.02))
                    a = o
                h.pilaster(s, *f, [(x0, x1, y, y + 0.022) for x0, x1 in st_ for y in (0.95, 1.36, 1.77, 2.18, 2.59, 3.0)], "Sockelstein", 0.006)
        for f, xx in ((SL, (1.9,)), (SM, (2.4, 5.2, 7.7)), (SR, (1.5,))):
            kellerfenster(h, s, f, xx, 0.12, 0.62, 0.18)
        schornstein(h, s, WE, 3.7, 6.3, 15.0, 17.5)
        schornstein(h, s, WE, 6.6, 6.3, 15.6, 17.3)
        schornstein(h, s, SM, 6.8, 5.0, 15.0, 17.4, 0.6, 0.6)
        fallrohre(h, s, SL, (3.28,), T)
        fallrohre(h, s, SR, (0.10,), T)
        fallrohre(h, s, N, (0.2, 15.95), T)
    return dict(traufe=T, dach="Schieferplatte", mansarde=False, rueckreihen=(0.30, 3.80, 7.25, 10.80), zutaten=[oben])


def nische(tief, breit, y0, hoch, rahmen_="Fensterweiss", teilung="kreuz", stoff="Putzcreme"):
    """Loggia (art=loch): Leibung, Rückwand in der Tiefe tief und Fenstertür darin"""
    def bau(h, s, R, o):
        n, (x0, x1, u, v_) = h.netze[s], spann(o)
        t = tief if s < 2 else 0.01
        m = (x0 + x1) / 2
        tuer = oeffnung(m, breit, y0, hoch)
        if s < 2:
            leibung(n, stoff, R, o, t, st(0.36, 0.0, 0.72), 0.0, True)
        Q = R0(R, t)
        wand(n, stoff, Q, [(x0, u), (x1, u)], [(x0, v_), (x1, v_)], [tuer], st(0.36, 0.0, 0.70))
        if s < 2:
            leibung(n, stoff, Q, tuer, 0.12, st(0.35, 0.0, 0.6))
        scheibe(n, Q, tuer, s, rahmen_, (round(m, 1), round(y0, 1), h.ort[0]), teilung, tief=0.12 if s < 2 else -0.003)
    return bau


def kessel52(h):
    """Kesselsdorfer Straße 52: hell apricotfarbener Putzbau mit Sandstein, breiter Mittelrisalit mit vollem viertem Geschoss, in der Mitte Portal und zwei Loggien mit steinernen Balusterbalkonen, Läden im Erdgeschoss.
    Belegt: Süd- und Ostfront, Dachform, Gauben, Schornstein, Treppenhausrisalit der Hofseite. ANNAHME: Westfront spiegelbildlich zur Ostfront, Verteilung der Hoffenster, Muschelfeld unter dem oberen Balkon vereinfacht"""
    T, K, F = 12.36, "PutzApricot", "Fensterweiss"
    sw, so, no, nw = (-2591.41, 770.12), (-2574.33, 766.94), (-2577.42, 750.01), (-2594.51, 753.16)
    H = Plan(sw, so)
    b, c, d_, e_ = vorlage(sw, so, 2.82, 14.80, 0.32)
    q0, q1, q2, q3 = vorlage(no, nw, 6.55, 12.45, 0.25)
    umriss(h, [sw, b, c, d_, e_, so, no, q0, q1, q2, q3, nw])
    SL, SM, SR, O, N1, NM, N2, WE = [sw, b], [c, d_], [e_, so], [so, no], [no, q0], [q1, q2], [q3, nw], [nw, sw]
    kn, hf, HM, HN = 14.25, 18.45, 14.75, 14.90
    first, P, PN = (H(8.0, 8.7), H(9.4, 8.7)), H(8.7, 8.7), H(7.9, 12.9)
    dach(h, (sw, so, no, nw), first, kn, hf, [(SM, 0.32, HM, P, hf), (NM, 0.25, HN, PN, 16.33)])
    r, rn = (hf - HM) / 9.02, (16.33 - HN) / 4.55
    A = dict(sockel=0.50, sockelstoff="Quaderstein", stein=W, rahmen=F, tuer="Fensterweiss", teilung="T", b=0.90, oben=T, baender=[(4.24, 0.30, 0.12)], reihen=[
        dict(y=0.42, stoff=K, br=1.05, fh=2.35, gewaende=None, leibung=K), dict(y=4.55, stoff=K, br=0.97, fh=1.88, gw=0.16), dict(y=8.15, stoff=K, br=0.97, fh=1.77, gw=0.16)])
    B = {**A, "oben": HM - 0.10, "reihen": [*A["reihen"], dict(y=12.36, stoff=K, br=0.30, fh=1.23, gw=0.15)]}
    x1, x2, m, x3, x4 = 1.30, 3.16, 5.85, 8.72, 10.62
    ohne = {0: dict(art="-")}
    xo = (3.3, 6.6, 8.7, 10.9, 12.9, 15.0)
    xw = tuple(round(17.24 - x, 2) for x in xo[::-1])
    tor = dict(art="loch", o=oeffnung(m, 2.0, 0.02, 3.80), bau=nische(0.90, 1.70, 0.06, 3.52, teilung="kreuz", stoff=W))
    lo = {g: dict(art="loch", o=oeffnung(m, 2.0, y0, y1), bau=nische(0.95, 1.70, y0 + 0.06, y1 - 0.12)) for g, y0, y1 in ((1, 4.60, 7.42), (2, 8.18, 10.95))}
    h.front(*SL, {**A, "achsen": [e(1.86, je={0: laden(1.34, 2.38, 0.57, 3.86, stoff=K, teilung="hoch", rahmen_=F)})]})
    h.front(*SM, {**B, "steilbis": False, "achsen": [
        e(x1, b=0.88, je={**ohne, 3: dict(b=0.72)}), e(x2, b=0.88, je={0: laden(0.72, 3.68, 0.57, 3.50, stoff=K, teilung="drei", rahmen_=F), 3: dict(b=0.72)}),
        e(m, je={0: tor, **lo, 3: dict(art="d", b=0.62)}),
        e(x3, b=0.88, je={**ohne, 3: dict(b=0.72)}), e(x4, b=0.88, je={0: laden(8.02, 11.02, 0.57, 3.50, stoff=K, teilung="drei", rahmen_=F), 3: dict(b=0.72)})]})
    h.front(*SR, {**A, "achsen": [e(0.90, je={0: laden(0.38, 1.42, 0.57, 3.86, stoff=K, teilung="hoch", rahmen_=F)})]})
    h.front(*O, {**A, "achsen": [e(x) for x in xo]})
    h.front(*N1, {**A, "achsen": [e(1.9), e(4.9, b=1.0)]})
    h.front(*NM, {**B, "oben": HN - 0.10, "steilbis": False, "achsen": [e(x, je={0: dict(art="tuer", b=1.15, ab=0.45, bis=2.95)} if x == 2.6 else {}) for x in (0.95, 2.6, 4.7)]})
    h.front(*N2, {**A, "achsen": [e(2.6)]})
    h.front(*WE, {**A, "achsen": [e(x) for x in xw]})

    def oben(h, s):
        h.traufgesims(s, [e_, so, no, q0], T, W, vor_=0.42, hoch=0.40)
        h.traufgesims(s, [q3, nw, sw, b], T, W, vor_=0.42, hoch=0.40)
        kranz(h, s, SM, HM - 0.05, 0.34, 0.28)
        kranz(h, s, SM, 12.40, 0.24, 0.36, tief=0.30, rinne=False)
        kranz(h, s, NM, HN - 0.05, 0.34, 0.28)
        wange(h, s, SM, K, T, HM, 0.32, r, kn, 0.48)
        wange(h, s, NM, K, T, HN, 0.25, rn, kn, 0.48)
        absatz(h, s, SM, 0.32, HM, P, hf, kn)
        absatz(h, s, NM, 0.25, HN, PN, 16.33, kn)
        xs = (x1, x2, x3, x4)
        verdach(h, s, SM, xs, 7.72, 0.72, "dreieck", giebel=0.38)
        verdach(h, s, SM, xs, 11.30, 0.78)
        bankkonsolen(h, s, SM, xs, 5.36, 1.46)
        bankkonsolen(h, s, SM, xs, 8.98, 1.46)
        for f, xx in ((SL, (1.86,)), (SR, (0.90,)), (O, xo), (WE, xw)):
            for y in (7.72, 11.30):
                verdach(h, s, f, xx, y, 0.72)
            for y in (5.50, 9.10):
                baenke(h, s, f, xx, y, 0.72)
        portikus(h, s, SM, m)
        # Fugen und Bossen im Erdgeschoss, Kellerfenster
        if s == 0:
            for f, st_ in ((SL, [(0.03, 1.28), (2.44, 2.80)]), (SR, [(0.02, 0.32), (1.48, 2.54)]), (SM, [(0.03, 0.66), (3.74, 4.10), (7.60, 7.96), (11.08, 11.95)])):
                h.pilaster(s, *f, [(a, b_, y, y + 0.025) for a, b_ in st_ for y in (0.92, 1.33, 1.74, 2.15, 2.56, 2.97, 3.38, 3.79)], W, 0.006)
        for f, xx in ((SM, (2.2, 8.9, 10.4)), (SR, (0.9,)), (O, xo[1:]), (WE, xw[:-1])):
            kellerfenster(h, s, f, xx, 0.06, 0.75, 0.24)
        g = dict(tief=1.9, stoff="Schiefer", stein=W, giebel=False, rahmen=F, kopf=0.26, gesims=True, teilung="T")
        for f, xx in ((SL, (1.95,)), (SR, (0.72,)), (O, [x + 0.1 for x in xo]), (WE, xw), (N1, (1.9, 4.9)), (N2, (2.6,))):
            for x in xx:
                h.gaube(s, *f, x, T + 0.52, 0.66, 1.08, t=0.12, **g)
        schornstein(h, s, O, 13.0, 4.5, 15.5, 18.85, 0.8, 0.8)
        fallrohre(h, s, SR, (0.10,), T)
        fallrohre(h, s, SL, (2.72,), T)
        fallrohre(h, s, O, (5.0, 17.0), T)
        fallrohre(h, s, WE, (0.24, 12.2), T)
        # Balkone der Hofseite neben dem Treppenhaus
        for f, u, o in ((N1, 4.35, 6.35), (N2, 0.20, 2.20)):
            hofbalkone(h, s, f, u, o, 1.5, (4.55, 8.15), 9.2, stoff="Blechgrau")
    return dict(traufe=T, dach="Schieferplatte", mansardstoff="Schiefer", rueckreihen=(0.42, 4.55, 8.15), zutaten=[oben])


def portikus(h, s, f, m):
    """Mittelachse von Nr. 52: gequaderte Pfeiler am Portal, darüber Pilaster mit Kapitellen, zwei Balusterbalkone, Gebälk mit Sprenggiebel"""
    P = lambda *felder, vor_=0.22, stoff=W: h.pilaster(s, *f, list(felder), stoff, vor_)                               # noqa: E731
    xs = (m - 1.34, m + 1.34)
    if s == 2:
        P(*[(x - 0.33, x + 0.33, 0.0, 12.0) for x in xs], vor_=0.05)
        P((m - 1.7, m + 1.7, 4.1, 5.35), (m - 1.7, m + 1.7, 7.75, 8.95), vor_=0.4)
        return
    for x in xs:
        P((x - 0.38, x + 0.38, -0.3, 0.95), vor_=0.30, stoff="Quaderstein")
        for i in range(8):                        # Quader mit offenen Fugen
            P((x - 0.32, x + 0.32, 0.95 + i * 0.36, 0.95 + i * 0.36 + 0.33))
        P((x - 0.32, x + 0.32, 0.95, 3.83), vor_=0.17)
        P((x - 0.36, x + 0.36, 3.83, 3.95), vor_=0.27)
        for i in range(7):                        # erstes Obergeschoss
            P((x - 0.30, x + 0.30, 4.60 + i * 0.37, 4.60 + i * 0.37 + 0.34))
        P((x - 0.30, x + 0.30, 4.60, 7.20), vor_=0.17)
        P((x - 0.34, x + 0.34, 7.20, 7.45), vor_=0.27)
        P((x - 0.32, x + 0.32, 8.20, 8.45), vor_=0.27)      # zweites Obergeschoss: glatter Pilaster mit Volutenkapitell
        P((x - 0.27, x + 0.27, 8.45, 11.12))
        P((x - 0.33, x + 0.33, 11.12, 11.20), vor_=0.26)
        P((x - 0.36, x + 0.36, 11.36, 11.46), vor_=0.30)
        P((x - 0.28, x + 0.28, 11.20, 11.36), vor_=0.22)
        n, R = h.netze[s], rahmen(h, f)
        for vz in (-1, 1):                        # Voluten
            c = [R.p(x + vz * 0.26 + 0.09 * math.cos(w), 11.27 + 0.09 * math.sin(w), -0.27) for w in np.linspace(0, 2 * math.pi, 9)[:-1]]
            flaeche(n, W, c, st(0.5, 0.0), R.a)
            for p, q in zip(c, c[1:] + c[:1]):
                flaeche(n, W, [p, q, q - R.a * 0.10, p - R.a * 0.10], st(0.4, 0.0), (p + q) / 2 - np.mean(c, axis=0))
    P((m - 1.70, m + 1.70, 11.46, 11.70), vor_=0.24)         # Gebälk
    P((m - 1.78, m + 1.78, 11.70, 11.80), vor_=0.34)
    P((m - 1.84, m + 1.84, 11.80, 11.90), vor_=0.42)
    n, R = h.netze[s], rahmen(h, f)
    for vz in (-1, 1):                            # Ansätze des Sprenggiebels
        k = [(m + vz * 1.80, 11.90), (m + vz * 1.02, 11.90), (m + vz * 1.02, 12.24), (m + vz * 1.12, 12.24)]
        for w, a in ((-0.36, R.a), (0.0, -R.a)):
            flaeche(n, W, [R.p(x, y, w) for x, y in k], st(0.5, 0.0), a)
        for (xa, ya), (xb, yb) in zip(k[1:], k[2:] + k[:1]):
            flaeche(n, W, [R.p(xa, ya, -0.36), R.p(xb, yb, -0.36), R.p(xb, yb, 0.0), R.p(xa, ya, 0.0)], st(0.5, 0.0), UP + R.u * -vz * 0.2)
    for y, platte in ((4.55, 0.17), (8.13, 0.17)):
        balusterbalkon(h, s, f, m, y, 3.30, 0.62, platte=platte)
    for i in range(7):                            # Muschel unter dem oberen Balkon
        w = math.pi * (0.10 + 0.80 * i / 6)
        a = R.p(m, 7.44, -0.20)
        b_ = R.p(m - 0.50 * math.cos(w), 7.86, -0.20 - 0.22 * math.sin(w))
        n.rohr(W, [a, (a + b_) / 2 - UP * 0.05 + R.a * 0.06, b_], 0.075, 5 if s == 0 else 3, enden=False)


K33 = {"FiPR": (["FiPR"], "408_5654", kessel33), "He02": (["He02"], "408_5654", kessel44), "E84c": (["E84c"], "408_5654", kessel52)}
