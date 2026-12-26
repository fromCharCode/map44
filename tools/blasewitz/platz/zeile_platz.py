"""Nordzeile des Schillerplatzes: Naumannstraße 7, Schillerplatz 1 bis 7. Klinker mit gelbem Sandstein, Neurenaissance der 1890er.

Achsen und Höhen aus den Zentralperspektiven von 2022 (Längenmaßstab: Frontlänge im LoD2, Höhenmaßstab: Traufe im LoD2) und aus Schrägaufnahmen abgelesen.
Schriften bleiben weg, die Schilder sind leer.
"""
import math

from haus import d, e, flaeche, kiste, rahmen, st, verteile
from kessel import innen, schornstein
from nachbarn import fallrohre
from teile import (BAND, KRANZ, bruestung, dachhaus, eckquader, fachwerk, ganz, gauben, halb, kartuschen, markise, nur_eg, ohne_eg, ring, rundbau, schild, schweifgiebel, staffel, umriss, zahnung, zwerch)
from ecken import winkel

G = "SandsteinGelb"                               # gelber Sandstein der Gewände
Q = "QuaderGelb"                                  # derselbe als Quader im Erdgeschoss


def grund(K, T, eg, og, fh1=1.90, fh2=1.86, rahmen_="Fenstergruen", br1=0.95, br2=0.80, b=1.02, **mehr):
    """Angaben einer Straßenfront: Erdgeschoss Werkstein bis eg, erstes Obergeschoss bis og, Hauptgesims T"""
    return dict(sockel=0.55, sockelstoff="Sockelstein", stein=G, rahmen=rahmen_, tuer="Holztuer", b=b, oben=T, baender=[(eg - 0.38, 0.38, 0.14), (og - 0.12, 0.18, 0.06), (T - 1.02, 0.12, 0.04)],
                reihen=[dict(y=0.3, stoff=Q, br=0.85, fh=2.0, gewaende=None), dict(y=eg, stoff=K, br=br1, fh=fh1, gw=0.16), dict(y=og, stoff=K, br=br2, fh=fh2, gw=0.16)], **mehr)


def bogen_eg(x, b, bis, **k):
    return nur_eg(x, b=b, bis=bis, form="rund" if b < 1.9 else "korb", **k)


def zaehne(h, s, f, xs, eg, og, b=1.02, br1=0.95, br2=0.80, fh1=1.90, fh2=1.86):
    w = b / 2 + 0.16
    zahnung(h, s, f, [(x, w, y0, y1) for x in xs for y0, y1 in ((eg + br1 + 0.1, eg + br1 + fh1 + 0.1), (og + br2 + 0.1, og + br2 + fh2 + 0.1))], G)


def schillerplatz3(h):
    """Schillerplatz 3 (1894/95), sieben Achsen mit Treppengiebel über dem Mittelrisalit und verglastem Standerker. Foto 2022113032 Schillerplatz 3 Zentralperspektive 2022.jpg: ganze Straßenfront. ANNAHME: Hofseite"""
    T, eg, og, K = 12.4, 4.25, 8.35, "KlinkerOrange"
    F = [(5388.77, -119.33), (5403.13, -127.71)]
    L = math.dist(*F)
    m, xs = 8.25, (1.45, 3.40, 5.30, 11.0, 13.05, 15.0)
    A = grund(K, T, eg, og, rahmen_="Fensterdunkel")
    A1, A2 = {**A, "steillang": (0.0, L)}, {**A, "oben": T + 2.6, "steilbis": False, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.45, fh=1.55, gw=0.14)]}
    a, b = 6.37, 10.13
    from fotos22 import versetzt
    F1, F2, F3 = versetzt(F, 0.0, a), versetzt(F, a, b, 0.18), versetzt(F, b, L)
    h.front(*F1, {**A1, "achsen": [ohne_eg(1.45), ohne_eg(3.40, {1: dict(dach="dreieck")}), ohne_eg(5.30), nur_eg(1.75, b=1.55, bis=3.35), nur_eg(3.40, "tuer", 1.15, 3.35, ab=0.12, tuer="Holzrot", tuerglas=True), nur_eg(5.05, b=1.55, bis=3.35)]})
    c = (b - a) / 2
    h.front(*F2, {**A2, "achsen": [e(c, je={0: dict(art="tuer", b=1.75, bis=3.55, form="rund", tuer="Holzrot", tuerglas=True), 1: dict(art="-"), 2: dict(art="balkon", b=0.92, bb=3.5, bt=1.25, doppel=True, form="rund", gitter="Gusseisen"), 3: dict(doppel=True, b=0.92)})]})
    h.front(*F3, {**A, "steilbis": False, "achsen": [ohne_eg(x - b, {1: dict(dach="dreieck")} if x == 13.05 else None) for x in xs[3:]] + [nur_eg(1.7, b=1.5, bis=3.35), nur_eg(3.25, "tuer", 1.0, 3.35, ab=0.12, tuerglas=True), nur_eg(4.75, b=1.6, bis=3.35)]})

    def oben(h, s):
        h.traufgesims(s, F1, T, stein=G)
        h.traufgesims(s, F3, T, stein=G)
        zwerch(h, s, F2, 0.0, b - a, T, T + 2.6, K, tief=2.6)
        W = b - a
        k = [(W / 2, 0.0), (W / 2, 0.35), (1.52, 0.35), (1.52, 1.05), (1.16, 1.05), (1.16, 1.75), (0.80, 1.75), (0.80, 2.45), (0.48, 2.45), (0.48, 3.45), (0.0, 3.45)]
        h.giebel(s, *F2, ganz(c, k), K, [(c, 0.42, T + 3.9, T + 4.9, "rund")], y=T + 2.6, stein=G, first=(c, 2.2), tiefe=4.0, kante=0.13, rahmen="Fensterdunkel")
        h.giebel(s, *F2, [(c - 0.75, 0.0), (c - 0.75, 0.25), (c, 0.85), (c + 0.75, 0.25), (c + 0.75, 0.0)], G, y=T + 5.9, stein=G, t=-0.08, dicke=0.5, kante=0.12)
        # Standerker: eiserne Verglasung im ersten Obergeschoss über einer Werksteinbrüstung mit Konsolen
        n, R = h.netze[s], rahmen(h, F2)
        kiste(n, G, R, c - 1.55, c + 1.55, eg - 0.35, eg - 0.05, -1.15, 0.0)
        bruestung(h, s, F2, c - 1.45, c + 1.45, eg - 0.05, G, 0.95, t=-1.05)
        for vz in (-1, 1):
            kiste(n, G, R, *sorted((c + vz * 1.45, c + vz * 1.25)), eg - 0.05, eg + 0.9, -1.05, 0.0)
            kiste(n, G, R, *sorted((c + vz * 1.30, c + vz * 0.95)), eg - 1.05, eg - 0.35, -0.75, 0.0)
        glaskasten(h, s, F2, c - 1.40, c + 1.40, eg + 0.9, og - 0.10, 1.0)
        zaehne(h, s, F1, (1.45, 3.40, 5.30), eg, og)
        zaehne(h, s, F3, [x - b for x in xs[3:]], eg, og)
        gauben(h, s, F1, T, [1.35, (3.35, 2), 5.35], G, rahmen_="Fensterdunkel", form="rund", hoch=1.20, b=0.66)
        gauben(h, s, F3, T, [0.95, (2.95, 2), 4.95], G, rahmen_="Fensterdunkel", form="rund", hoch=1.20, b=0.66)
        schild(h, s, F1, 0.55, a - 0.25, 3.42, 0.45)
        schild(h, s, F3, 0.45, L - b - 0.45, 3.42, 0.45, "Fenstergruen")
        eckquader(h, s, F1, 0.0, 1, eg, T - 0.65, G)
        eckquader(h, s, F3, L - b, -1, eg, T - 0.65, G)
        for x, vz in ((0.0, 1), (W, -1)):
            eckquader(h, s, F2, x, vz, eg, T + 2.5, G)
        schornstein(h, s, F, 5.9, 5.2, 14.6, 18.6, 1.3, 0.55)
        fallrohre(h, s, F1, (0.10,), T)
        fallrohre(h, s, F3, (L - b - 0.10,), T)
    return dict(traufe=T, dach="Schiefer", brandstoff="Schiefer", mansardstoff="Schiefer", steigung=3.4, rueckwand="Putz", rueckreihen=(0.6, 4.3, 8.4), zutaten=[oben])


def glaskasten(h, s, f, x0, x1, y0, y1, tief, eisen="Gusseisen"):
    """Eisen-Glas-Erker mit flachem Dach"""
    n, R = h.netze[s], rahmen(h, f)
    from haus import Rahmen, eck, fenster
    import numpy as np
    for P, u, L in ((R.p(x0, 0, -tief), R.u, x1 - x0), (R.p(x1, 0, -tief), -R.a, tief), (R.p(x0, 0, 0.0), R.a, tief)):
        W = Rahmen(P, u)
        fenster(n, W, eck(0.0, L, y0, y1), 0.0, eisen, "GlasHaus", (0.2, 0.5, 0.8) if L > 2 else (0.5,), (y0 + (y1 - y0) * 0.66,), 0.07, 0.05, s, 0.4, 0)
    kiste(n, eisen, R, x0 - 0.08, x1 + 0.08, y1, y1 + 0.14, -tief - 0.10, 0.0)
    flaeche(n, "Blech", [R.p(x0 - 0.08, y1 + 0.15, -tief - 0.1), R.p(x1 + 0.08, y1 + 0.15, -tief - 0.1), R.p(x1 + 0.08, y1 + 0.15, 0.0), R.p(x0 - 0.08, y1 + 0.15, 0.0)], st(0.4, 0.0), np.array([0.0, 1.0, 0.0]))


MUSCHEL = lambda b, h0: [(b, h0), (b, h0 + 0.10), (0.0, h0 + 0.10 + b * 1.05, "bauch")]                      # noqa: E731


def schillerplatz4(h):
    """Schillerplatz 4 (1890 bis 1892): Schweifgiebel mit Muschelbekrönung am linken Ende, fünf Achsen, kleiner Bogengiebel rechts. Fotos Schillerplatz4 dresden.JPG, Schillerplatz4 5 dresden2.JPG und (linker Rand) 2022113032 Schillerplatz 3 Zentralperspektive 2022.jpg. ANNAHME: Hofseite"""
    from fotos22 import versetzt
    T, eg, og, K = 12.5, 4.2, 8.35, "KlinkerOrange"
    F = [(5403.13, -127.71), (5420.72, -137.88)]
    L = math.dist(*F)
    a, b = 5.25, L - 3.9
    F1, F2, F3 = versetzt(F, 0.0, a, 0.16), versetzt(F, a, b), versetzt(F, b, L, 0.16)
    A = grund(K, T, eg, og)
    c1, c3 = a / 2, (L - b) / 2
    drei = lambda bb, bt, br1, br2: {0: dict(art="-"), 1: dict(art="balkon", drilling=True, b=0.92, b2=0.66, bb=bb, bt=bt, brust=br1, dach="gerade"), 2: dict(art="balkon", drilling=True, b=0.92, b2=0.66, bb=bb - 0.3, bt=bt, brust=br2)}      # noqa: E731
    h.front(*F1, {**A, "steilbis": False, "achsen": [e(c1, je=drei(3.7, 1.05, "baluster", "gitter")), bogen_eg(c1, 2.5, 3.45, rahmen="Tuergruen")]})
    xs = [6.45 - a, 8.6 - a, 10.75 - a, 12.9 - a, 15.05 - a]
    h.front(*F2, {**A, "steillang": (-a, L - a), "achsen": [ohne_eg(x, {1: dict(dach="dreieck")}) for x in xs] + [nur_eg(x, b=2.5, bis=3.35, rahmen="Tuergruen") for x in (1.65, 4.85, 8.05)] + [nur_eg(10.25, "tuer", 1.15, 3.3, ab=0.1, tuer="Tuergruen")]})
    h.front(*F3, {**A, "steilbis": False, "achsen": [e(c3, je=drei(3.2, 0.95, "baluster", "gitter")), bogen_eg(c3, 1.7, 3.45, rahmen="Tuergruen")]})

    def oben(h, s):
        h.traufgesims(s, F2, T, stein=G)
        for f in (F1, F3):
            h.pilaster(s, *f, [(0.0, math.dist(*f), T - 0.30, T - 0.12)], G, 0.10)
        H = halb((c1, 0.0), (c1, 1.55), (c1 - 0.15, 1.95), (1.72, 2.75, "hohl"), (1.12, 4.1, "hohl"), *MUSCHEL(1.02, 4.25))
        schweifgiebel(h, s, F1, c1, H, K, [(c1, 1.0, T + 1.0, T + 2.55, "rund")], first=(c1, 3.7), tiefe=6.0, stein=G, rahmen_="Fenstergruen", kopf=4.25, baender=[(4.15, 1.12)], rollen=[(c1 - 0.55, 1.95, 0.55), (1.25, 3.55, 0.32)])
        h2 = halb((c3, 0.0), (c3, 1.75), (1.45, 1.95), (1.30, 2.35), (0.0, 3.05, "bauch"))
        schweifgiebel(h, s, F3, c3, h2, K, [(c3 - 0.42, 0.62, T + 0.75, T + 2.05, "rund"), (c3 + 0.42, 0.62, T + 0.75, T + 2.05, "rund")], first=(c3, 2.5), tiefe=4.0, stein=G, rahmen_="Fenstergruen")
        zaehne(h, s, F2, xs, eg, og)
        for f in (F1, F3):
            for x, vz in ((0.0, 1), (math.dist(*f), -1)):
                eckquader(h, s, f, x, vz, eg, T + 1.5, G)
        gauben(h, s, F2, T, xs, G, rahmen_="Fensterweiss", hoch=1.15, b=0.72)
        schild(h, s, F2, 0.2, b - a - 0.2, 3.42, 0.42)
        schornstein(h, s, F, 14.0, 5.5, 15.5, 18.6, 1.2, 0.55)
        fallrohre(h, s, F2, (0.10, b - a - 0.10), T)
    return dict(traufe=T, dach="Schiefer", brandstoff="Schiefer", mansardstoff="Schiefer", steigung=3.0, rueckwand="Putz", rueckreihen=(0.6, 4.3, 8.4), zutaten=[oben])


def schillerplatz5(h):
    """Schillerplatz 5 (1891/92), siebenachsig, geschweifter Mittelgiebel. Fotos Schillerplatz4 5 dresden2.JPG, Schillerplatz6 7 dresden.JPG (linker Rand). ANNAHME: Hofseite, Ladenteilung hinter den Bäumen"""
    from fotos22 import versetzt
    T, eg, og, K = 12.4, 4.2, 8.3, "KlinkerOrange"
    F = [(5420.72, -137.88), (5437.08, -147.96)]
    L = math.dist(*F)
    a, b = L / 2 - 2.45, L / 2 + 2.45
    F1, F2, F3 = versetzt(F, 0.0, a), versetzt(F, a, b, 0.16), versetzt(F, b, L)
    A = grund(K, T, eg, og, rahmen_="Ladengrau", b=1.12)
    X = (1.45, 3.6, 5.75)
    seg = {2: dict(form="segment")}
    h.front(*F1, {**A, "steillang": (0.0, L), "achsen": [ohne_eg(x, {**seg, 1: dict(dach="dreieck" if i == 1 else "gerade")}) for i, x in enumerate(X)] + [bogen_eg(x, 2.3, 3.4) for x in (1.75, 5.2)]})
    c = (b - a) / 2
    h.front(*F2, {**A, "steilbis": False, "achsen": [e(c, je={0: dict(art="tuer", b=1.6, bis=3.5, form="rund"), 1: dict(art="balkon", drilling=True, b=0.92, b2=0.62, bb=3.6, bt=1.0, brust="baluster", dach="gerade"), 2: dict(art="balkon", drilling=True, b=0.92, b2=0.62, bb=3.2, bt=0.95)})]})
    h.front(*F3, {**A, "steilbis": False, "achsen": [ohne_eg(a - x, {**seg, 1: dict(dach="dreieck" if i == 1 else "gerade")}) for i, x in enumerate(X)] + [bogen_eg(x, 2.3, 3.4) for x in (1.95, 5.4)]})

    def oben(h, s):
        for f in (F1, F3):
            h.traufgesims(s, f, T, stein=G)
            zaehne(h, s, f, X if f is F1 else [a - x for x in X], eg, og, 1.12)
            gauben(h, s, f, T, [X[0] - 0.1, (X[1], 2, "spitz"), X[2] + 0.1] if f is F1 else [a - X[2] - 0.1, (a - X[1], 2, "spitz"), a - X[0] + 0.1], G, rahmen_="Ladengrau", form="segment", hoch=1.25, b=0.70)
            schild(h, s, f, 0.35, a - 0.35, 3.45, 0.42)
        W = b - a
        H = halb((c, 0.0), (c, 2.2), (c - 0.1, 2.45), (1.35, 3.5, "hohl"), (1.05, 4.35), *MUSCHEL(1.0, 4.45))
        h.traufgesims(s, F2, T, stein=G, rinne=False, vor_=0.24)
        schweifgiebel(h, s, F2, c, H, K, [(c - 0.58, 0.85, T + 0.75, T + 2.1, "rund"), (c + 0.58, 0.85, T + 0.75, T + 2.1, "rund"), (c, 0.55, T + 3.05, T + 3.6, "auge")], first=(c, 3.6), tiefe=6.0, stein=G, rahmen_="Ladengrau", kopf=4.45, baender=[(2.35, c), (4.35, 1.12)], rollen=[(c - 0.5, 2.5, 0.45)], kappe=((c, 5.55, "kugel"),))
        for f, x, vz in ((F1, 0.0, 1), (F3, a, -1), (F2, 0.0, 1), (F2, W, -1)):
            eckquader(h, s, f, x, vz, eg, T - 0.65 if f is not F2 else T + 2.1, G)
        schornstein(h, s, F, 3.4, 5.0, 15.3, 18.8, 1.4, 0.55)
        schornstein(h, s, F, 15.4, 5.0, 15.3, 18.8, 1.4, 0.55)
        fallrohre(h, s, F1, (0.10,), T)
    return dict(traufe=T, dach="Schiefer", brandstoff="Schiefer", mansardstoff="Schiefer", steigung=3.2, rueckwand="Putz", rueckreihen=(0.6, 4.3, 8.4), zutaten=[oben])


def schillerplatz6(h):
    """Schillerplatz 6 (1894/95), siebenachsig mit Bogennische über dem Eingang und Giebel mit offener Bekrönung. Foto Schillerplatz6 7 dresden.JPG: ganze Straßenfront schräg. ANNAHME: Hofseite"""
    from fotos22 import versetzt
    T, eg, og, K = 13.6, 4.7, 9.0, "KlinkerOrange"
    F = [(5437.25, -147.71), (5454.66, -158.02)]
    L = math.dist(*F)
    a, b = L / 2 - 2.3, L / 2 + 2.3
    F1, F2, F3 = versetzt(F, 0.0, a), versetzt(F, a, b, 0.18), versetzt(F, b, L)
    A = grund(K, T, eg, og, rahmen_="Fensterdunkel", b=1.12, fh1=1.95, fh2=1.95)
    X = (1.5, 4.0, 6.5)
    seite = lambda xs: [ohne_eg(x, {2: dict(art="balkon", bb=2.9, bt=1.0, dach="gerade")} if i == 1 else {1: dict(dach="gerade")}) for i, x in enumerate(xs)] + [nur_eg(x, b=1.75, bis=3.75, rahmen="Fensterdunkel") for x in xs]      # noqa: E731
    h.front(*F1, {**A, "steillang": (0.0, L), "achsen": seite(X)})
    c = (b - a) / 2
    h.front(*F2, {**A, "steilbis": False, "achsen": [e(c, je={0: dict(art="tuer", b=1.8, bis=3.7, form="rund"), 1: dict(art="loggia", bb=2.7, b=0.85, bis=3.35, bogen="rund", platte=3.3, bt=0.8, brust="baluster"), 2: dict(art="balkon", drilling=True, b=0.95, b2=0.62, bb=3.5, bt=1.15, brust="baluster", dach="dreieck")})]})
    h.front(*F3, {**A, "steilbis": False, "achsen": seite([a - x for x in X[::-1]])})

    def oben(h, s):
        for f in (F1, F3):
            h.traufgesims(s, f, T, stein=G)
            xs = X if f is F1 else [a - x for x in X[::-1]]
            zaehne(h, s, f, xs, eg, og, 1.12)
            gauben(h, s, f, T, [xs[0], (xs[1], 2, "spitz"), xs[2]], G, rahmen_="Fensterdunkel", form="rund", hoch=1.35, b=0.72)
            schild(h, s, f, 0.35, a - 0.35, 3.82, 0.46)
        W = b - a
        h.traufgesims(s, F2, T, stein=G, rinne=False, vor_=0.24)
        H = halb((c, 0.0), (c, 1.9), (c + 0.12, 2.0), (0.62, 3.55), (0.62, 3.75), (0.72, 4.2, "bauch"), (0.0, 5.0, "bauch"))
        schweifgiebel(h, s, F2, c, H, K, [(c - 0.62, 0.82, T + 0.55, T + 1.95, "rund"), (c + 0.62, 0.82, T + 0.55, T + 1.95, "rund"), (c, 0.62, T + 2.45, T + 3.07, "auge")], kopf=3.6, first=(c, 3.4), tiefe=6.0, stein=G, rahmen_="Fensterdunkel", kappe=((c, 4.95, "kugel"),))
        for f, x, vz in ((F1, 0.0, 1), (F3, a, -1), (F2, 0.0, 1), (F2, W, -1)):
            eckquader(h, s, f, x, vz, eg, T - 0.65 if f is not F2 else T + 1.8, G)
        schornstein(h, s, F, 5.6, 5.2, 16.0, 19.8, 1.3, 0.55)
        schornstein(h, s, F, 0.6, 4.2, 16.0, 20.0, 1.0, 0.5)
        fallrohre(h, s, F1, (0.10,), T)
        fallrohre(h, s, F3, (a - 0.10,), T)
    return dict(traufe=T, dach="Schiefer", brandstoff="Schiefer", mansardstoff="Schiefer", steigung=3.0, rueckwand="Putz", rueckreihen=(0.8, 4.8, 9.0), zutaten=[oben])


HAEUSER = {"Schiller3": (["EkNb"], "416_5656", schillerplatz3), "Schiller4": (["EiSv"], "416_5656", schillerplatz4), "Schiller5": (["IaSE"], "416_5656", schillerplatz5), "Schiller6": (["H89O"], "416_5656", schillerplatz6)}


def _streifen(h, s, f, ys, weg=(), hoch=0.10):
    """Schmale helle Bänder im Klinker"""
    from haus import frei
    if s < 2:
        L = math.dist(*f)
        for y in ys:
            h.pilaster(s, *f, [(a, b, y, y + hoch) for a, b in frei([(0.0, L)], [(p, q) for p, q, u, o in weg if u < y + hoch and o > y])], G, 0.015)


def _zeltdach(h, s, f, tief, y, hoch, stoff="Ziegeldach", ueber=0.45):
    """Walmdach über einem Risalit: Front und tief Meter dahinter"""
    L = math.dist(*f)
    h.zelt(s, [f[0], f[1], innen(f, L, tief), innen(f, 0.0, tief)], y, hoch, stoff, ueber)


def _tuermchen(h, s, ort, y, r=0.55, stoff="Ziegeldach", hoch=1.7, w=0.0):
    """Kleines achteckiges Dachtürmchen mit spitzem Helm, wie es auf den Walmen am Schillerplatz sitzt"""
    h.helm(s, ort, y, [(r, 0.0), (r, 0.95)], 8, w, "Holzbraun", False)
    h.helm(s, ort, y + 0.93, [(r + 0.32, 0.0), (r * 0.55, hoch * 0.45), (0.05, hoch)], 8, w, stoff, False, 0.35)


def schillerplatz1(h):
    """Schillerplatz 1 (1894/95), Hälfte des Doppelmietshauses mit Fachwerkgiebel, zwei Loggienrisaliten und Rundbogenläden. Foto Schillerplatz 1-2.jpg: ganze Straßenfront. Die flache Knickung der Mittelfront (0,35 m) ist begradigt. ANNAHME: Hofseite"""
    T, Z, eg, og, K = 12.9, 15.9, 4.95, 9.0, "KlinkerSchiller"
    F1, F2, F3, F4 = [(5338.61, -110.60), (5344.31, -109.70)], [(5344.30, -109.26), (5348.64, -109.16)], [(5348.62, -109.55), (5369.71, -110.45)], [(5369.81, -110.00), (5373.92, -110.80)]
    L1, L2, L3, L4 = (math.dist(*f) for f in (F1, F2, F3, F4))
    A = grund(K, T, eg, og, fh1=2.05, fh2=1.95, br1=0.85, br2=0.85, b=0.95)
    B = {**A, "oben": Z, "steilbis": False, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.75, fh=1.55, gw=0.14)]}
    loggia = lambda bb: dict(art="loggia", bb=bb, b=0.80, bis=3.25, bogen="rund", platte=bb + 0.75, bt=0.85, brust="baluster")          # noqa: E731
    h.front(*F1, {**A, "steilbis": (0.0, L1), "achsen": [ohne_eg(3.15, doppel=True, b=0.82), nur_eg(2.9, b=2.5, bis=3.85, form="rund", rahmen="Holzrot")]})
    h.front(*F2, {**B, "achsen": [e(L2 / 2, je={0: dict(art="tuer", b=1.9, bis=3.9, form="rund"), 1: loggia(2.45), 2: loggia(2.45), 3: dict(doppel=True, b=0.72)})]})
    xs = (1.25, 3.55, 5.85, 8.35, 10.6, 12.85, 15.3, 17.6, 19.85)
    h.front(*F3, {**A, "steilbis": (-L2, L3 + L4), "achsen": [ohne_eg(x, {2: dict(art="balkon", bb=2.9 if i == 4 else 2.2, bt=1.05 if i == 4 else 0.85, brust="baluster")} if i in (2, 4, 6) else None, b=1.0) for i, x in enumerate(xs)]
                  + [nur_eg(x, b=3.0, bis=3.95, form="rund", rahmen="Holzrot") for x in (2.4, 6.6, 14.6, 18.7)] + [nur_eg(10.6, "tuer", 1.7, 3.9, form="rund")]})
    h.front(*F4, {**B, "achsen": [e(L4 / 2, je={0: dict(art="laden", b=2.5, ab=0.35, bis=3.9, form="rund", rahmen="Holzrot"), 1: loggia(2.6), 2: loggia(2.6), 3: dict(doppel=True, b=0.78)})]})

    def oben(h, s):
        n, w3 = h.netze[s], winkel(F3)
        for f in (F1, F3):
            h.traufgesims(s, f, T, stein=G)
        for f, L in ((F2, L2), (F4, L4)):
            h.traufgesims(s, f, Z, stein=G, vor_=0.34)
            zwerch(h, s, f, 0.0, L, T, Z, K, tief=4.4, dach="Ziegeldach", anstieg=0.1)
            _zeltdach(h, s, f, 5.0, Z + 0.05, 2.3)
            _tuermchen(h, s, innen(f, L / 2, 1.15), Z + 0.55, 0.62, w=winkel(f))
            for x, vz in ((0.0, 1), (L, -1)):
                eckquader(h, s, f, x, vz, eg, Z - 0.6, G)
        bruestung(h, s, F1, 0.05, L1 - 0.05, T + 0.05, G, 0.75, t=-0.30)
        dachhaus(h, s, F1, 3.0, 2.2, T + 0.3, 1.75, "gerade", [(-0.46, 0.76, 0.45, 1.65), (0.46, 0.76, 0.45, 1.65)], G, "Ziegeldach", 0.0, 2.4, "Fenstergruen")
        zaehne(h, s, F3, xs, eg, og, 1.0, 0.85, 0.85, 2.05, 1.95)
        eckquader(h, s, F1, 0.0, 1, eg, T - 0.65, G)
        kartuschen(h, s, F2, [(L2 / 2, Z - 0.75)], 0.5, 0.45, G)
        # Fachwerkgeschoss: breites Mittelhaus mit steilem Giebel, zwei Eckhäuschen mit Spitzhelm
        H, P = "Holzbraun", "PutzHell"
        m = 10.6
        for x0, x1, t, fen in ((m - 3.0, m + 3.0, -0.34, (-1.3, -0.42, 0.42, 1.3)), (m - 5.9, m - 3.15, -0.22, (-0.45, 0.45)), (m + 3.15, m + 5.9, -0.22, (-0.45, 0.45))):
            c, gross = (x0 + x1) / 2, x1 - x0 > 4
            lo = [(c + q, 0.70, T + 0.95, T + 2.35) for q in fen]
            hk = [(x0, 0.0), (x0, 3.05), (c, 8.4), (x1, 3.05), (x1, 0.0)] if gross else [(x0, 0.0), (x0, 3.2), (x1, 3.2), (x1, 0.0)]
            lo += [(c - 0.36, 0.60, T + 4.05, T + 5.25), (c + 0.36, 0.60, T + 4.05, T + 5.25)] if gross else []
            h.giebel(s, *F3, hk, P, lo, dicke=0.30, stein=H, t=t, kante=0.10, rahmen="Fenstergruen", unter=0.0)
            R = rahmen(h, F3)
            for x, vz in ((x0, -1), (x1, 1)):
                flaeche(n, P, [R.p(x, T, t), R.p(x, T + 3.1, t), R.p(x, T + 3.1, 2.2), R.p(x, T, 2.2)], st(0.42), R.u * vz)
            st_ = [x0 + 0.1, x1 - 0.1] + [c + q + a for q in fen for a in (-0.43, 0.43)]
            sr = [((a, T + 0.12), (b, T + 0.80)) for a, b in zip(sorted(st_)[:-1], sorted(st_)[1:]) if b - a > 0.3] + [((b, T + 0.12), (a, T + 0.80)) for a, b in zip(sorted(st_)[:-1], sorted(st_)[1:]) if b - a > 0.3]
            fachwerk(h, s, F3, P, H, x0, x1, T + 0.02, T + 3.05, t, st_, (T + 0.10, T + 0.86, T + 2.45, T + 3.0), sr, 0.15)
            if gross:                             # steiler Giebel mit Sprengwerk, das Dach steht vor
                g = lambda y: 3.0 * (8.4 - y) / 5.35                                                        # noqa: E731
                fachwerk(h, s, F3, P, H, x0, x1, T + 3.0, T + 5.6, t, (c - 0.75, c + 0.75, c), (), [((c - vz * 2.5, T + 3.1), (c - vz * 0.8, T + 5.3)) for vz in (-1, 1)] + [((c - vz * 1.7, T + 3.1), (c - vz * 1.7, T + 5.0)) for vz in (-1, 1)], 0.15)
                for y in (3.75, 5.45, 6.4):
                    fachwerk(h, s, F3, P, H, c - g(y), c + g(y), 0, 0, t, (), (T + y,), (), 0.15)
                for vz in (-1, 1):                # Dachflächen und Ortgang
                    o = [(c + vz * 3.55, T + 2.15), (c, T + 8.55)]
                    flaeche(n, "Ziegeldach", [R.p(*o[0], t - 0.75), R.p(*o[1], t - 0.75), R.p(*o[1], 7.0), R.p(*o[0], 7.0)], st(0.42, 1.0), R.u * vz + (0, 1, 0))
                    flaeche(n, H, [R.p(o[0][0], o[0][1] - 0.12, t - 0.74), R.p(o[1][0], o[1][1] - 0.12, t - 0.74), R.p(o[1][0], o[1][1] - 0.12, 2.5), R.p(o[0][0], o[0][1] - 0.12, 2.5)], st(0.5, 0.0, 0.7), -(R.u * vz) - (0, 1, 0))
                    if s < 2:
                        from haus import leiste
                        a, b = (o[0], o[1]) if vz < 0 else (o[1], o[0])
                        leiste(n, H, R, a, b, 0.34, t - 0.70, 0.08, f=st(0.5, 0.0))
                        fachwerk(h, s, F3, P, H, 0, 0, 0, 0, t - 0.72, (), (), [((c, T + 6.2), (c + vz * 1.15, T + 6.2)), ((c, T + 7.4), (c + vz * 0.9, T + 6.2))], 0.15)
                kiste(n, H, R, x0, x1, T - 0.05, T + 0.08, t - 0.03, 0.0)
            else:                                 # Spitzhelm
                o_ = innen(F3, c, 0.95)
                h.helm(s, o_, T + 3.1, [(1.72, 0.0), (1.05, 0.95), (0.55, 2.2), (0.05, 4.2)], 8 if s < 2 else 4, w3, "Ziegeldach", False, 0.7)
                kiste(n, H, R, x0, x1, T - 0.05, T + 0.08, t - 0.03, 0.0)
        # Dachreiter mit Kupferhaube hinter dem Giebel
        o_ = innen(F3, m, 3.6)
        h.helm(s, o_, T + 7.2, [(0.62, 0.0), (0.62, 1.9)], 8, w3, "Holzbraun", False)
        h.helm(s, o_, T + 9.05, [(0.90, 0.0), (0.86, 0.25), (0.62, 0.75), (0.30, 1.05), (0.12, 1.5), (0.04, 2.2)], 8, w3, "Kupfergruen", False, 0.7)
        for x in (2.4, 18.9):
            dachhaus(h, s, F3, x, 2.1, T + 0.15, 1.75, "bogen", [(-0.40, 0.68, 0.35, 1.65), (0.40, 0.68, 0.35, 1.65)], G, "Ziegeldach", 0.12, 1.8, "Fenstergruen")
        # Eckerkerchen am rechten Risalit
        o_ = innen(F3, L3 - 0.35, -0.15)
        w4 = winkel(F4)
        h.helm(s, o_, T - 1.9, [(0.10, 0.0), (0.45, 0.55), (0.80, 1.0), (0.80, 1.15)], 8, w4, G, False)
        rundbau(h, s, o_, 0.74, T - 0.8, T + 2.2, G, [(a, 0.36, T + 0.2, T + 1.7, "rund", "einfach") for a in (135, 180, 225)], 8, 0.0, None, None, "Fenstergruen")
        ring(h, s, o_, 0.74, T - 0.15, BAND, 8, 0.0, G)
        ring(h, s, o_, 0.74, T + 2.1, [(0.0, 0.0), (0.16, 0.10), (0.16, 0.22), (0.0, 0.26)], 8, 0.0, G)
        h.helm(s, o_, T + 2.3, [(0.86, 0.0), (0.88, 0.3), (0.76, 0.75), (0.45, 1.1), (0.15, 1.3), (0.05, 1.9)], 8, 0.0, "Kupfergruen", False, 0.8)
        schild(h, s, F3, 0.3, 8.6, eg - 0.95, 0.5)
        schild(h, s, F3, 12.6, L3 - 0.4, eg - 0.95, 0.5)
        schild(h, s, F1, 0.4, L1 - 0.4, eg - 0.95, 0.5)
        fallrohre(h, s, F3, (0.12, L3 - 0.6), T)
    ring_ = [(5353.11, -122.95), (5350.83, -122.84), (5350.15, -121.97), (5348.64, -122.04), *F1, *F2, *F3, *F4, (5372.58, -116.38), (5369.63, -122.59), (5354.02, -122.05)]
    umriss(h, ring_)
    return dict(traufe=T, dach="Ziegeldach", brandstoff="Putz#8b857a", mansardstoff="Ziegeldach", steigung=1.9, rueckwand="Putz", rueckreihen=(0.7, 5.0, 9.1), zutaten=[oben])


def schillerplatz2(h):
    """Schillerplatz 2 (1894/95), Eckhälfte mit achteckigem Werksteinerker unter Kupferhaube. Fotos Schillerplatz 1-2.jpg und (linker Rand) 2022113032 Schillerplatz 3 Zentralperspektive 2022.jpg. ANNAHME: Hofseite"""
    from fotos22 import versetzt
    T, Z, eg, og, K = 12.65, 15.6, 4.75, 8.8, "KlinkerSchiller"
    S, C = [(5373.92, -110.80), (5375.73, -111.19)], [(5375.73, -111.19), (5388.77, -119.33)]
    L = math.dist(*C)
    a, b = 5.4, 10.3
    F1, F2, F3 = versetzt(C, 0.0, a), versetzt(C, a, b, 0.25), versetzt(C, b, L)
    A = grund(K, T, eg, og, fh1=2.05, fh2=1.95, br1=0.85, br2=0.85, b=0.98)
    B = {**A, "oben": Z, "steilbis": False, "reihen": [*A["reihen"], dict(y=T, stoff=K, br=0.75, fh=1.5, gw=0.14)]}
    h.front(*S, {**A, "steilbis": False, "achsen": []})
    h.front(*F1, {**A, "steillang": (0.0, L), "achsen": [ohne_eg(4.0), nur_eg(3.9, "tuer", 1.5, 3.75, form="rund")]})
    c = (b - a) / 2
    blk = lambda bb: dict(art="balkon", bb=bb, bt=0.95, brust="baluster", doppel=True, b=0.80)                     # noqa: E731
    h.front(*F2, {**B, "achsen": [e(c, je={0: dict(art="laden", b=2.8, ab=0.35, bis=3.85, form="rund", rahmen="Holzrot"), 1: blk(3.4), 2: blk(3.0), 3: dict(doppel=True, b=0.72)}), ]})
    h.front(*F3, {**A, "steilbis": False, "achsen": [ohne_eg(1.15), ohne_eg(3.35), nur_eg(2.35, b=2.9, bis=3.85, form="rund", rahmen="Holzrot")]})

    def oben(h, s):
        for f in (F1, F3):
            h.traufgesims(s, f, T, stein=G)
            bruestung(h, s, f, 0.05, math.dist(*f) - 0.05, T + 0.05, G, 0.75)
        staffel(h, s, F1, 0.6, a, T, 2.5, 0.42, 4.0, K, [(3.5, 0.8, T + 0.75, T + 2.0), (4.4, 0.8, T + 0.75, T + 2.0)], "Ziegeldach", G, "Fenstergruen")
        staffel(h, s, F3, 0.0, L - b, T, 2.5, 0.42, 4.0, K, [(1.15, 1.3, T + 0.75, T + 2.0), (3.35, 1.3, T + 0.75, T + 2.0)], "Ziegeldach", G, "Fenstergruen")
        h.traufgesims(s, F2, Z, stein=G, vor_=0.34)
        W = b - a
        zwerch(h, s, F2, 0.0, W, T, Z, K, tief=4.4, dach="Ziegeldach", anstieg=0.1)
        _zeltdach(h, s, F2, 5.2, Z + 0.05, 2.2)
        _tuermchen(h, s, innen(F2, c, 1.2), Z + 0.5, 0.62, w=winkel(F2))
        _tuermchen(h, s, innen(F3, 2.2, 2.6), T + 2.3, 0.55, w=winkel(F3))
        zaehne(h, s, F1, (4.0,), eg, og, 0.98, 0.85, 0.85, 2.05, 1.95)
        zaehne(h, s, F3, (1.15, 3.35), eg, og, 0.98, 0.85, 0.85, 2.05, 1.95)
        for f, x, vz in ((F3, L - b, -1), (F2, 0.0, 1), (F2, W, -1)):
            eckquader(h, s, f, x, vz, eg, (Z if f is F2 else T) - 0.65, G)
        # Achteckerker an der Ecke, auf breiter Kehle
        o_, r, w = (5377.2, -112.15), 1.42, 160.0
        h.helm(s, o_, eg - 2.0, [(0.15, 0.0), (0.45, 0.5), (0.95, 1.1), (1.38, 1.65), (1.55, 1.75), (1.55, 1.95)], 8, -w, G, False)
        az = [w + k * 45 for k in (-2, -1, 0, 1, 2)]
        rundbau(h, s, o_, r, eg - 0.1, T + 1.6, G, [(q, 0.78, y0, y1) for q in az for y0, y1 in ((eg + 0.9, eg + 2.9), (og + 0.85, og + 2.75))] + [(q, 0.55, T + 0.35, T + 1.15, "gerade", "einfach") for q in az], 8, w, None, G, "Fenstergruen", 0.12)
        for y in (og - 0.15, T - 0.25):
            ring(h, s, o_, r, y, BAND, 8, w, G)
        ring(h, s, o_, r, T + 1.35, [(0.0, 0.0), (0.18, 0.12), (0.24, 0.28), (0.0, 0.34)], 8, w, G)
        h.helm(s, o_, T + 1.65, [(1.62, 0.0), (1.66, 0.45), (1.50, 1.05), (1.05, 1.65), (0.52, 2.05), (0.22, 2.45), (0.06, 3.1)], 8, -w, "Kupfergruen", False, 1.3)
        fallrohre(h, s, F3, (L - b - 0.12,), T)
    umriss(h, [*S, (5388.77, -119.33), (5380.61, -129.36), (5375.58, -126.14), (5375.28, -126.58), (5373.87, -126.66), (5370.33, -124.61), (5369.78, -123.30), (5369.63, -122.59), (5372.58, -116.38)])
    return dict(traufe=T, dach="Ziegeldach", brandstoff="Putz#8b857a", mansardstoff="Ziegeldach", steigung=1.9, rueckwand="Putz", rueckreihen=(0.7, 4.9, 9.0), zutaten=[oben])


HAEUSER.update({"Schiller1": (["Dxvn"], "416_5656", schillerplatz1), "Schiller2": (["JUFu"], "416_5656", schillerplatz2)})
