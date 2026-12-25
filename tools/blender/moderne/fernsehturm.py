"""Fernsehturm Dresden-Wachwitz (1963 bis 1969): Stahlbetonschaft mit Kelch, Turmkopf mit Café und Plattform, Antennenträger.

Belegt (Machbarkeitsstudie der Stadt 2017, Konzeptstudie 2018): 252 m Gesamthöhe, Beton bis 167 m, Kelch bis 130 m, Plattform auf 148 m,
Café in den Geschossen 13 und 14, Umfänge der Geschosse 11 bis 15 (34,25 m, 48,75 m, 48,00 m, 22,25 m).
Gemessen aus Fotos, Maßstab über diese Höhen und den Umriss im Stadtmodell (Halbmesser 9,25 m am obersten Umgang): alle übrigen
Halbmesser und Höhen. Fußkreis 5,04 m aus dem Grundriss der angebauten Halle. Angenommen: Lage der Türen und Richtfunkspiegel.

Ursprung am Fuß in der Turmachse, x nach Osten, z nach Süden. Winkel sind Himmelsrichtungen in Grad.
"""
import math
import random
import numpy as np
import lmlib
from modlib import *

INFO = dict(file='fernsehturm.glb', x=7592.53, y=118.0, z=1281.29, yaw=0.0, ao_weite=4.0, teilhoehe=20.0,
            notes='Höhen aus den Studien der Stadt, Halbmesser aus Fotos und Stadtmodell; Türen und Spiegel angenommen')

AZ = 200.0                         # Himmelsrichtung einer Reihe Bullaugen, daran hängt das ganze Raster von 22,5 Grad
KNICK, KELCH = 93.9, 130.2         # Ansatz und Oberkante des Kelchs
R_FUSS, R_KNICK, R_KELCH = 5.04, 3.72, 8.17
UMGANG = [(125.75, 9.25), (121.95, 8.84), (118.05, 8.30)]                       # Oberkante Belag, Halbmesser
FENSTER = [(126.62, 128.05), (122.98, 124.20), (119.00, 120.32), (115.28, 116.58), (111.40, 112.75), (107.62, 108.85), (103.72, 104.95)]
AUGEN = [101.0, 98.1]
MITTE_R = 5.45                     # Geschosse 9 bis 12
KOPF_U, KOPF_O = 141.65, 148.0
KOPF_RU, KOPF_RO = 7.89, 7.60
MAST_R, MAST_O = 2.15, 167.2


def r_schaft(y):
    if y <= KNICK:
        return R_FUSS + (R_KNICK - R_FUSS) * y / KNICK
    return R_KNICK + (R_KELCH - R_KNICK) * (y - KNICK) / (KELCH - KNICK)


def pol(r, az):
    a = math.radians(az)
    return r * math.sin(a), -r * math.cos(a)


def pkt(r, az, y):
    x, z = pol(r, az)
    return np.array([x, y, z])


def rundum(n, az=0.0):
    """Winkel von n Teilen; von außen gesehen läuft die Wand gegen den Uhrzeigersinn der Karte, also mit fallendem Winkel"""
    return [az - 360.0 * i / n for i in range(n + 1)]


def vieleck(r, n, az):
    return Wand([pol(r, a) for a in rundum(n, az)], ds=99)


def seite(w, i):
    """i-te Seite eines Wandzugs als eigene ebene Wand: An den Ecken gälte sonst die Normale der Nachbarseite"""
    return Wand([w.xz(w.c[i]), w.xz(w.c[i + 1])], ds=99)


def umlauf(g, w, y0, y1, d, mat, **k):
    """Wand über Ecken, je Seite ein Feld"""
    for i in range(len(w.c) - 1):
        q = seite(w, i)
        g.rect(q, 0, q.L, y0, y1, d, mat, uvo=(w.c[i], 0), **k)


def feld(g, mat, a0, a1, ya, yb, ra, rb, d=0.0, na=1, ny=1, **k):
    """Stück Kegelmantel zwischen den Winkeln a0 > a1 (von außen links nach rechts), unten Halbmesser ra, oben rb"""
    if a0 - a1 < 1e-6 or yb - ya < 1e-6:
        return
    A = np.linspace(a0, a1, na + 1)
    T = np.linspace(0, 1, ny + 1)
    R = ra + (rb - ra) * T + d
    Y = ya + (yb - ya) * T
    s, c = np.sin(np.radians(A)), -np.cos(np.radians(A))
    V = np.stack([np.outer(s, R), np.tile(Y, (na + 1, 1)), np.outer(c, R)], -1)
    h = math.hypot(yb - ya, rb - ra)
    nr, ny_ = (yb - ya) / h, -(rb - ra) / h
    N = np.stack([np.outer(s, np.full(ny + 1, nr)), np.full((na + 1, ny + 1), ny_), np.outer(c, np.full(ny + 1, nr))], -1)
    # Schalungsfugen laufen waagerecht um, u in Metern am oberen Rand
    U = np.stack([np.repeat(-np.radians(A)[:, None] * 6.0, ny + 1, 1), np.tile(Y, (na + 1, 1))], -1)
    g.grid(mat, V, N, U, **k)


def ringflaeche(g, mat, r0, r1, y, oben=True, n=32, y1=None, **k):
    """Kreisring in der Höhe y (außen y1) mit Blick nach oben oder unten"""
    if lmlib.GROB:
        n = 16 if lmlib.FLACH else 24
    y1 = y if y1 is None else y1
    A = np.radians(np.linspace(0, 360, n + 1))
    s, c = np.sin(A), -np.cos(A)
    R, Y = np.array([r0, r1]), np.array([y, y1])
    V = np.stack([np.outer(s, R), np.tile(Y, (n + 1, 1)), np.outer(c, R)], -1)
    st = (y1 - y) / (r1 - r0)
    v = 1.0 if oben else -1.0
    h = math.hypot(1, st)
    N = np.stack([np.outer(s, np.full(2, -st * v / h)), np.full((n + 1, 2), v / h), np.outer(c, np.full(2, -st * v / h))], -1)
    k = {**N0, **k}
    g.grid(mat, V, N, np.stack([V[..., 0], V[..., 2]], -1), **k)


def drehen(g, mat, prof, segs=32, **k):
    """Drehkörper; in der Weitstufe bleibt der Umriss rund genug, weil der Turm immer gegen den Himmel steht"""
    k = {**N0, **k}
    v = lmlib.GROB
    if lmlib.GROB:
        segs = min(segs, 14 if lmlib.FLACH else 24)
        lmlib.GROB = 0.0
    try:
        g.lathe(mat, (0, 0), prof, segs, **k)
    finally:
        lmlib.GROB = v


def reif(g, mat, r, y, t, segs=48, kanten=5, a0=0.0, a1=360.0, **k):
    """umlaufendes Rohr"""
    if lmlib.GROB:
        if t < lmlib.GROB * .35:
            return
        segs = 24
    n = max(2, int(segs * (a1 - a0) / 360))
    g.tube(mat, [pkt(r, a0 + (a1 - a0) * i / n, y) for i in range(n + 1)], t, kanten, **{**N0, **k})


def stab(g, mat, a, b, t, kanten=4):
    g.tube(mat, [a, b], t, kanten, **N0)


def kasten(g, mat, r0, r1, az, br, y0, y1, faces='flrtb'):
    """Quader, der radial von r0 nach r1 steht"""
    x, z = pol(1.0, az)
    q = np.array([-z, x])                     # Tangente, von außen gesehen nach rechts: Winkel fällt
    q = -q
    m = np.array([x, z])
    a, b = m * r0 - q * br / 2, m * r0 + q * br / 2
    w = Wand([tuple(a), tuple(b)], ds=99)
    g.box(w, 0, w.L, y0, y1, 0, r1 - r0, mat, faces=faces, **N0)


# ---------------------------------------------------------------- Schaft und Kelch
def schaft(g):
    ys = [-2.0] + list(np.linspace(0, KNICK, 6 if lmlib.FLACH else 14 if lmlib.GROB else 28))
    n = 16 if lmlib.FLACH else 24 if lmlib.GROB else 48
    for a, b in zip(ys[:-1], ys[1:]):
        feld(g, 'FBeton', 360, 0, a, b, r_schaft(a), r_schaft(b), na=n, age=.40, ash=.10)
    # Bullaugen in zwei senkrechten Reihen, Metallfassung vor dem Glas
    if lmlib.FLACH:
        return
    for az, y0 in ((AZ, 13.6), (AZ + 90, 9.8)):
        for k in range(11):
            bullauge(g, az, y0 + 7.6 * k)
    # Steigleiter und Kabeltrasse an der Nordnordwestseite
    x = 333.0
    kasten_schraeg(g, 'FStahl', x + 1.6, .05, .10, .6, KNICK - 1.2)
    kasten_schraeg(g, 'FStahl', x - 4.2, .05, .10, .6, KNICK - 1.2)
    if not lmlib.GROB:
        kasten_schraeg(g, 'FKabel', x + 3.6, .20, .07, .6, KNICK - 1.2)
        for i in range(int((KNICK - 2) / .33)):
            y = .9 + .33 * i
            r = r_schaft(y) + .10
            stab(g, 'FStahl', pkt(r, x + 1.6, y), pkt(r, x - 4.2, y), .012, 3)


def kasten_schraeg(g, mat, az, br, t, y0, y1):
    """schmale Leiste, die der Neigung des Schafts folgt"""
    m = 2 if lmlib.GROB else 8
    Y = np.linspace(y0, y1, m + 1)
    for a, b in zip(Y[:-1], Y[1:]):
        ra, rb = r_schaft(a), r_schaft(b)
        w = math.degrees(br / 2 / ra)
        feld(g, mat, az + w, az - w, a, b, ra, rb, t, **N0)
        for s in (1, -1):
            P = [pkt(ra, az + s * w, a), pkt(ra + t, az + s * w, a), pkt(rb + t, az + s * w, b), pkt(rb, az + s * w, b)]
            g.poly(mat, P if s > 0 else P[::-1], **N0)


def bullauge(g, az, y, r=.25):
    ro = r_schaft(y)
    w = Wand([pol(ro - .02, az + 6), pol(ro - .02, az - 6)], ds=99)
    s = w.L / 2
    if lmlib.GROB:
        g.rect(w, s - r * .9, s + r * .9, y - r * .9, y + r * .9, .06, 'FFenster', **N0)
        return
    # die Sehne liegt hinter dem Mantel, der Ring steht davor
    d = ro * (1 - math.cos(math.radians(6)))
    g.scheibe(w, s, y, [(r + .05, d - .06), (r + .05, d + .03), (r + .035, d + .045), (r, d + .045), (r - .01, d + .012)], 18, 'FFassung', **N0)
    g.scheibe(w, s, y, [(r - .01, d + .014), (0, d + .014)], 18, 'FFenster', **N0)


def kelch(g):
    """Mantel mit ausgeschnittenen Fenstern: 16 Achsen, Laibung .10 m, vorstehende Blechfassung"""
    y = KNICK
    n = 32 if not lmlib.GROB else 24 if not lmlib.FLACH else 16
    tueren = {0: (3, 11), 2: (1, 6, 12)}
    reihen = sorted([(a, b, i) for i, (a, b) in enumerate(FENSTER)])
    if lmlib.FLACH:
        Y = [KNICK] + [r[0] for r in reihen[::2]] + [KELCH]
        for a, b in zip(Y[:-1], Y[1:]):
            feld(g, 'FBeton', 360, 0, a, b, r_schaft(a), r_schaft(b), na=n, age=.35, ash=.08)
        for a, b, i in reihen:
            for k in range(16):
                az = AZ + 22.5 * k
                h = math.degrees(.46 / r_schaft(a))
                feld(g, 'FFenster', az + h, az - h, a, b, r_schaft(a), r_schaft(b), .06, **N0)
        return
    # Die Sehnen der Wandstreifen teilen den Kreis verschieden, haarfeine Spalte dazwischen zeigten den Himmel: Kegel dahinter schließt sie
    feld(g, 'FBeton', 360, 0, KNICK, KELCH - .5, R_KNICK - .17, r_schaft(KELCH - .5) - .17, na=24, ny=3, age=.8, ash=.5)
    for a, b, i in reihen:
        m = 1 if a - y < 1.5 else 2 if a - y < 4 else 4
        feld(g, 'FBeton', AZ + 360 + 11.25, AZ + 11.25, y, a, r_schaft(y), r_schaft(a), na=n, ny=m, age=.42, ash=.12)
        ra, rb = r_schaft(a), r_schaft(b)
        h = .47 / ((ra + rb) / 2)
        for k in range(16):
            az = AZ + 22.5 * k
            tuer = k in tueren.get(i, ())
            hw = math.degrees(h * (1.35 if tuer else 1.0))
            feld(g, 'FBeton', az + 11.25, az + hw, a, b, ra, rb, na=1, age=.40, ash=.10)
            feld(g, 'FBeton', az - hw, az - 11.25, a, b, ra, rb, na=1, age=.40, ash=.10)
            t = .0 if lmlib.GROB else .10
            if t:
                # Laibung: Seiten, Sturz und Bank
                for s in (1, -1):
                    P = [pkt(ra, az + s * hw, a), pkt(ra - t, az + s * hw, a), pkt(rb - t, az + s * hw, b), pkt(rb, az + s * hw, b)]
                    g.poly('FBeton', P, n=-s * pkt(1, az + 90, 0), age=.5, ash=.2)
                for yy, rr, o in ((a, ra, 1), (b, rb, -1)):
                    P = [pkt(rr, az + hw, yy), pkt(rr, az - hw, yy), pkt(rr - t, az - hw, yy), pkt(rr - t, az + hw, yy)]
                    g.poly('FBeton', P, n=(0, o, 0), age=.55, ash=.3)
            glas(g, 'FFenster', az + hw, az - hw, a, b, ra - t + .01, rb - t + .01, i * 16 + k)
            if not lmlib.GROB:
                # Rahmen aus vier Leisten, dazu ein vorstehendes Blech um die Öffnung
                rw = hw * .13
                for p, q in ((az + hw, az + hw - rw), (az - hw + rw, az - hw)):
                    feld(g, 'FRahmenG', p, q, a, b, ra - t, rb - t, .05, **N0)
                for p, q in ((a, a + .09), (b - .09, b)):
                    feld(g, 'FRahmenG', az + hw, az - hw, p, q, ra - t, rb - t, .05, **N0)
                fassung(g, az, hw, a, b, ra, rb)
                if tuer:
                    feld(g, 'FRahmenG', az + rw * .6, az - rw * .6, a, b, ra - t, rb - t, .05, **N0)
        y = b
    feld(g, 'FBeton', AZ + 371.25, AZ + 11.25, y, KELCH, r_schaft(y), r_schaft(KELCH), na=n, ny=2, age=.45, ash=.15)
    for y in AUGEN:
        for k in range(8):
            bullauge(g, AZ + 45 * k, y, .27)
    # Brüstung oben und Dach des Kelchs
    drehen(g, 'FBeton', [(R_KELCH, KELCH), (R_KELCH, KELCH + .06), (R_KELCH - .28, KELCH + .06), (R_KELCH - .28, KELCH - .5)], 48, age=.5)
    ringflaeche(g, 'FDach', 4.8, R_KELCH - .25, KELCH - .5)


def fassung(g, az, hw, a, b, ra, rb, br=.07, t=.045):
    """Blechrahmen rings um eine Kelchöffnung, steht vor dem Beton"""
    w = math.degrees(br / ra)
    e = br * (rb - ra) / (b - a)
    for p, q, ya, yb, r0, r1 in ((az + hw + w, az + hw, a - br, b + br, ra - e, rb + e), (az - hw, az - hw - w, a - br, b + br, ra - e, rb + e),
                                 (az + hw, az - hw, a - br, a, ra - e, ra), (az + hw, az - hw, b, b + br, rb, rb + e)):
        feld(g, 'FRahmenG', p, q, ya, yb, r0, r1, t, **N0)
    # äußere Kanten: Seiten und Oberseite
    for s in (1, -1):
        x = az + s * (hw + w)
        g.poly('FRahmenG', [pkt(ra - e, x, a - br), pkt(ra - e + t, x, a - br), pkt(rb + e + t, x, b + br), pkt(rb + e, x, b + br)], n=s * pkt(1, az + 90, 0), **N0)
    for y, r, o in ((b + br, rb + e, 1), (a - br, ra - e, -1)):
        g.poly('FRahmenG', [pkt(r, az + hw + w, y), pkt(r + t, az + hw + w, y), pkt(r + t, az - hw - w, y), pkt(r, az - hw - w, y)], n=(0, o, 0), **N0)


def glas(g, mat, a0, a1, ya, yb, ra, rb, saat):
    """Scheibe mit eigener kleiner Schrägstellung, damit nicht alle dasselbe Stück Himmel spiegeln"""
    rnd = random.Random(saat * 7 + 3)
    P = [pkt(ra, a0, ya), pkt(ra, a1, ya), pkt(rb, a1, yb), pkt(rb, a0, yb)]
    n = np.cross(P[1] - P[0], P[3] - P[0])
    n = n / np.linalg.norm(n) + np.array([rnd.gauss(0, .006), rnd.gauss(0, .006), rnd.gauss(0, .006)])
    n /= np.linalg.norm(n)
    g.add(mat, P, [n] * 4, [[0, 0], [1, 0], [1, 1], [0, 1]], [[0, 1, 2], [0, 2, 3]], age=rnd.random(), ash=rnd.random())


def umgang(g, y, r, gross):
    """auskragende Platte mit dünnem Rand, nach innen dicker, Unterseite Beton, Geländer aus Rohr"""
    ri = r_schaft(y - .9)
    if lmlib.FLACH:
        drehen(g, 'FBetonU', [(ri - .1, y - .75), (r, y - .26)], 16, age=.75, ash=.4)
        drehen(g, 'FBeton', [(r, y - .26), (r, y + .02)], 16, age=.5)
        ringflaeche(g, 'FDach', r_schaft(y) - .1, r, y)
        gel_fern(g, r - .06, y)
        return
    drehen(g, 'FBetonU', [(ri - .08, y - .78), (r - .35, y - .30), (r - .05, y - .27)], 48, age=.70, ash=.35)
    drehen(g, 'FBeton', [(r - .05, y - .27), (r, y - .24), (r, y + .02), (r - .10, y + .02)], 48, age=.55, ash=.2)
    ringflaeche(g, 'FDach', r_schaft(y) - .05, r - .08, y, n=48)
    gelaender_rund(g, r - .07, y, 1.05, 16 if not gross else 20)


def gel_fern(g, r, y, h=1.05):
    """zwei Rohre sind aus der Ferne ein rötlicher Schleier: schmales Band mit gleicher Farbmenge"""
    drehen(g, 'FGel', [(r, y + h - .09), (r, y + h)], 16)
    drehen(g, 'FGel', [(r - .02, y + h), (r - .02, y + h - .09)], 16)


def gelaender_rund(g, r, y, h, n, mat='FGel', versatz=0.0):
    reif(g, mat, r, y + h, .028, 64, 5)
    if lmlib.GROB:
        for k in range(n):
            kasten(g, mat, r - .03, r + .03, versatz + 360 / n * k, .06, y, y + h, 'flr')
        return
    reif(g, mat, r, y + h * .52, .018, 48, 4)
    reif(g, mat, r, y + .10, .022, 48, 4)
    for k in range(n):
        a = versatz + 360 / n * k
        stab(g, mat, pkt(r, a, y - .05), pkt(r, a, y + h), .026, 5)


def konsolring(g, y, r, n, versatz, doppelt):
    """beiges Hohlprofil auf Konsolen, daran hingen die Arbeitsbühnen"""
    ri = r_schaft(y)
    if lmlib.FLACH:
        drehen(g, 'FBeige', [(r, y - .10), (r, y + .10)], 16)
        drehen(g, 'FBeige', [(r - .1, y + .10), (r - .1, y - .10)], 16)
        return
    P = [pol(r, a) for a in rundum(48 if not lmlib.GROB else 24)][:-1]
    g.sweep('FBeige', P, [(-.07, -.10), (.07, -.10), (.07, .10), (-.07, .10)], closed=True, base=y, smooth=False, **N0)
    for k in range(n):
        a = versatz + 360 / n * k
        kasten(g, 'FBeige', ri - .05, r, a, .10, y - .07, y + .07, 'lrtb')
        if doppelt and not lmlib.GROB:
            yu = y - 1.25
            for s in (-3.2, 3.2):
                stab(g, 'FBeige', pkt(r - .03, a, y - .08), pkt(r_schaft(yu) - .02, a + s, yu), .045, 5)


# ---------------------------------------------------------------- Geschosse 9 bis 12: zurückgesetzt, 16 Stahlstützen davor
BAENDER = [(140.20, 141.36), (137.55, 138.68), (133.98, 135.22), (130.55, 131.80)]        # Fensterbänder


def mitte(g):
    z = AZ + 11.25
    w = vieleck(MITTE_R, 32, z + 11.25)
    y0 = KELCH - .55
    if lmlib.FLACH:
        drehen(g, 'FPutz', [(MITTE_R, y0), (MITTE_R, KOPF_U + .05)], 16, age=.5, ash=.2)
        for a, b in BAENDER:
            drehen(g, 'FFensterband', [(MITTE_R + .04, a), (MITTE_R + .04, b)], 16)
        for k in range(16):
            kasten(g, 'FStahl', MITTE_R + .25, MITTE_R + .55, z + 22.5 * k, .22, y0, KOPF_U, 'flr')
        return
    t = .10
    y = y0
    for a, b in sorted(BAENDER) + [(KOPF_U, None)]:
        umlauf(g, w, y, a, 0, 'FPutz', age=.45, ash=.15)
        if b is None:
            break
        for i in range(32):
            q_ = seite(w, i)
            s0, s1 = 0.0, q_.L
            glas(g, 'FFensterband', *_winkel(z + 11.25, 32, i), a, b, MITTE_R - t, MITTE_R - t, 400 + i)
            if lmlib.GROB:
                g.rect(q_, s0, s0 + .10, a, b, 0, 'FRahmen', **N0)
                continue
            m = .11 if i % 2 else .045                    # zwischen den beiden Flügeln einer Achse steht ein breiter weißer Pfosten
            for p, q in ((s0, s0 + m), (s1 - (.045 if i % 2 else .11), s1)):
                g.box(q_, p, q, a, b, -t, .012, 'FRahmen', faces='flr', **N0)
            for p, q in ((a, a + .07), (b - .07, b)):
                g.box(q_, s0, s1, p, q, -t, .012, 'FRahmen', faces='ftb', **N0)
        y = b
    # Stützen als Doppel-T, verbunden durch umlaufende Rohre für die Richtfunktechnik
    r = MITTE_R + .30
    for k in range(16):
        a = z + 22.5 * k
        if lmlib.GROB:
            kasten(g, 'FStahl', r, r + .24, a, .20, y0, KOPF_U, 'flr')
            continue
        kasten(g, 'FStahl', r, r + .025, a, .20, y0, KOPF_U, 'flrtb')
        kasten(g, 'FStahl', r + .025, r + .215, a, .025, y0, KOPF_U, 'lr')
        kasten(g, 'FStahl', r + .215, r + .24, a, .20, y0, KOPF_U, 'flr')
        for y in (132.9, 136.4, 139.5):
            kasten(g, 'FStahl', MITTE_R - .02, r, a, .10, y, y + .10, 'lrtb')
    for y in (132.6, 133.55, 136.1, 137.0, 139.2):
        reif(g, 'FStahl', r + .30, y, .035, 64, 5)
    if not lmlib.GROB:
        # Steigleiter
        for s in (-2.0, 2.0):
            stab(g, 'FStahl', pkt(r + .42, z + 33 + s, y0), pkt(r + .42, z + 33 + s, KOPF_U - .6), .022, 4)
        for i in range(int((KOPF_U - .6 - y0) / .30)):
            stab(g, 'FStahl', pkt(r + .42, z + 31, y0 + .3 * (i + 1)), pkt(r + .42, z + 35, y0 + .3 * (i + 1)), .012, 3)


def _winkel(z, n, i):
    return z - 360.0 / n * i, z - 360.0 / n * (i + 1)


SPIEGEL = [(205, 138.3, 1.05), (222, 133.0, .95), (172, 133.1, 1.15), (118, 133.9, 1.05), (12, 134.2, 1.10), (318, 133.2, 1.00),
           (190, 133.6, .55), (300, 136.6, .32), (292, 136.0, .30), (306, 135.2, .28), (184, 131.9, .33), (75, 137.4, .45), (62, 133.2, .60)]


def spiegel(g):
    """Richtfunkspiegel: Trommel mit Haube, auf einem Rohr vor den Stützen. Anzahl und Größen nach den Fotos, Richtungen angenommen"""
    for az, y, r in SPIEGEL:
        if lmlib.FLACH and r < .8:
            continue
        rr = MITTE_R + .95
        w = Wand([pol(rr, az + 12), pol(rr, az - 12)], ds=99)
        t = r * .85
        g.scheibe(w, w.L / 2, y, [(r * .35, -.05), (r, .02), (r, t), (r * .97, t + .05), (0, t + .07)], 24, 'FSpiegel', **N0)
        if not lmlib.GROB:
            g.scheibe(w, w.L / 2, y, [(r, .02), (r * .35, -.05), (0, -.05)][::-1], 16, 'FSpiegel', **N0)
            stab(g, 'FStahl', pkt(rr - .12, az, y - r - .3), pkt(rr - .12, az, y + r * .6), .055, 6)
            for yy in (y - r * .8, y + r * .4):
                stab(g, 'FStahl', pkt(rr - .12, az, yy), pkt(MITTE_R + .4, az, yy), .04, 5)
    if lmlib.GROB:
        return
    # Sektorantennen und Außengeräte auf den Umgängen
    for az, y, h, b in ((216, 126.9, 1.0, .20), (207, 124.0, 1.35, .30), (215, 124.0, .8, .22), (96, 127.0, 1.1, .20), (330, 127.0, 1.1, .20), (345, 123.0, 1.3, .24)):
        kasten(g, 'FSpiegel', r_schaft(y) + .30, r_schaft(y) + .42, az, b, y, y + h)
        stab(g, 'FStahl', pkt(r_schaft(y) + .2, az, y - .3), pkt(r_schaft(y) + .2, az, y + h + .3), .03, 5)
    # unter dem untersten Umgang: Gruppen flacher Geräte am Kelch und dunkle Kabelkanäle nach außen
    for k in range(8):
        for i in range(5):
            az = AZ + 11.25 + 45 * k + 5.4 * (i - 2)
            kasten(g, 'FSpiegel', r_schaft(116.9) + .12, r_schaft(116.9) + .26, az, .50, 116.86, 117.16)
    for az in (AZ - 8, AZ - 21, AZ + 30, AZ + 122, AZ + 150, AZ + 262):
        kasten(g, 'FKabel', r_schaft(117.2) + .05, 8.1, az, .16, 117.30, 117.62, 'lrb')
    for az in (243, 249, 256, 262):
        kasten(g, 'FSpiegel', 7.05, 7.40, az, .80, 118.10 if az > 250 else KELCH - .45, 118.75 if az > 250 else KELCH + .25)


# ---------------------------------------------------------------- Turmkopf
REIHEN = [(142.95, 144.60), (145.65, 147.30)]


def r_kopf(y):
    return KOPF_RU + (KOPF_RO - KOPF_RU) * (y - KOPF_U) / (KOPF_O - KOPF_U)


def kopf(g):
    z = AZ + 11.25 + 5.625
    n = 32 if not lmlib.FLACH else 16
    Y = [KOPF_U] + [y for r in REIHEN for y in r] + [KOPF_O - .10]
    for i in range(n):
        a0, a1 = _winkel(z, n, i)
        for j, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            ra, rb = r_kopf(a), r_kopf(b)
            if j % 2:
                glas(g, 'FKupferglas', a0, a1, a, b, ra - .03, rb - .03, 900 + i * 3 + j)
            else:
                P = [pkt(ra, a0, a), pkt(ra, a1, a), pkt(rb, a1, b), pkt(rb, a0, b)]
                m = np.cross(P[1] - P[0], P[3] - P[0])
                L = np.linalg.norm(P[1] - P[0])
                g.add('FBlech', P, [m / np.linalg.norm(m)] * 4, [[L * i, a], [L * (i + 1), a], [L * (i + 1), b], [L * i, b]], [[0, 1, 2], [0, 2, 3]], age=.35 + .2 * ((i * 7) % 5) / 5, ash=.1)
        if lmlib.FLACH:
            continue
        # Lisenen auf den Ecken, Fensterrahmen
        q, t = (.055, .075) if not lmlib.GROB else (.055, .05)
        ha = math.degrees(q / 7.7)
        for a, b in ((KOPF_U, KOPF_O - .1),):
            feld(g, 'FLisene', a0 + ha, a0 - ha, a, b, r_kopf(a), r_kopf(b), t, **N0)
            for s in (1, -1):
                P = [pkt(r_kopf(a) - .06, a0 + s * ha, a), pkt(r_kopf(a) + t, a0 + s * ha, a), pkt(r_kopf(b) + t, a0 + s * ha, b), pkt(r_kopf(b) - .06, a0 + s * ha, b)]
                g.poly('FLisene', P if s < 0 else P[::-1], **N0)
        if not lmlib.GROB:
            c = math.cos(math.radians(180 / n))            # die Platten liegen auf der Sehne
            for a, b in REIHEN:
                for p, q in ((a - .02, a + .05), (b - .05, b + .02)):
                    P = [(r_kopf(y) + e, w, y) for y, e in ((p, .035), (q, .035)) for w in (a0, a1)]
                    V = [pkt(*P[0]), pkt(*P[1]), pkt(*P[3]), pkt(*P[2])]
                    g.poly('FLisene', V, **N0)
                    g.poly('FLisene', [V[3], V[2], pkt(r_kopf(q) - .04, a1, q), pkt(r_kopf(q) - .04, a0, q)], **N0)
                    g.poly('FLisene', [pkt(r_kopf(p) - .04, a0, p), pkt(r_kopf(p) - .04, a1, p), V[1], V[0]], **N0)
    # Dachrand schräg nach innen, Untersicht mit Trägern
    m = 32
    drehen(g, 'FBlech', [(KOPF_RO, KOPF_O - .10), (KOPF_RO - .24, KOPF_O + .05), (KOPF_RO - .40, KOPF_O + .05), (KOPF_RO - .40, KOPF_O - .05)], m, age=.5)
    ringflaeche(g, 'FDach', MAST_R, KOPF_RO - .38, KOPF_O - .04)
    ringflaeche(g, 'FUnter', MITTE_R - .15, KOPF_RU, KOPF_U + .02, oben=False)
    if not lmlib.GROB:
        drehen(g, 'FBlech', [(KOPF_RU - .18, KOPF_U + .02), (KOPF_RU - .18, KOPF_U - .05), (KOPF_RU + .01, KOPF_U - .05), (KOPF_RU + .01, KOPF_U + .02)], m, age=.6)
        for k in range(32):
            kasten(g, 'FUnter', MITTE_R - .1, KOPF_RU - .2, AZ + 11.25 + 11.25 * k, .09, KOPF_U - .13, KOPF_U + .03, 'lrb')
    # Geländer der Plattform: senkrechte Stäbe, von fern ein heller Schleier
    r, h = 7.18, 1.25
    if lmlib.GROB:
        for s in (1, -1):
            P = [(r, KOPF_O + .02), (r, KOPF_O + h)]
            drehen(g, 'FGitter', P if s > 0 else P[::-1], 24)
    else:
        reif(g, 'FGelHell', r, KOPF_O + h, .03, 64, 6)
        reif(g, 'FGelHell', r, KOPF_O + .14, .022, 64, 4)
        for k in range(320):
            a = 360 / 320 * k
            kasten(g, 'FGelHell', r - .012, r + .012, a, .016, KOPF_O + .14, KOPF_O + h, 'flr')
        for k in range(16):
            stab(g, 'FGelHell', pkt(r, 22.5 * k, KOPF_O - .05), pkt(r, 22.5 * k, KOPF_O + h), .03, 6)
        for az in (AZ + 80, AZ + 260):
            stab(g, 'FRot', pkt(KOPF_RO - .3, az, KOPF_O - .3), pkt(KOPF_RO - .3, az, KOPF_O + 2.2), .04, 6)


def kanzel(g):
    """verglaste Turmstube auf der Plattform, Umfang 22,25 m"""
    n, r, z = 16, 3.62, AZ
    y0, yb, y1 = KOPF_O - .1, 151.02, 152.72
    w = vieleck(r, n, z)
    umlauf(g, w, y0, yb, 0, 'FBlechHell', age=.4, ash=.1)
    for i in range(n):
        a0, a1 = _winkel(z, n, i)
        glas(g, 'FGruenglas', a0, a1, yb, y1, r - .03, r - .03, 1500 + i)
        if not lmlib.GROB:
            kasten(g, 'FLisene', r - .06, r + .045, z - 22.5 * i, .10, yb - .1, y1, 'flr')
    drehen(g, 'FBlech', [(r - .1, y1), (r + .20, y1 + .02), (r + .20, y1 + .30), (r + .02, y1 + .42), (MAST_R - .05, y1 + .62)], 32, age=.55)


# ---------------------------------------------------------------- Betonmast und Antennenträger
def mast(g):
    Y = np.linspace(KOPF_O - .1, MAST_O, 3 if lmlib.FLACH else 9)
    drehen(g, 'FBeton', [(MAST_R, y) for y in Y], 40, age=.35, ash=.08)
    for y, r, h in ((158.9, 2.38, .11), (167.55, 2.32, .38)):
        drehen(g, 'FRot', [(MAST_R - .1, y - h), (r, y - h), (r, y + h), (MAST_R - .1, y + h)], 32)
    drehen(g, 'FRot', [(1.75, 167.9), (1.75, 168.3), (2.05, 168.75)], 24)
    # Farbwechsel des Antennenträgers: (unten, oben, Farbe, Halbmesser unten, oben)
    for ya, yb, m, ra, rb in ((168.9, 173.6, 'FRot', 1.62, 1.62), (173.6, 179.7, 'FWeiss', 1.62, 1.62), (179.7, 185.8, 'FRot', 1.62, 1.62),
                              (185.8, 192.0, 'FWeiss', 1.62, 1.62), (192.0, 198.6, 'FRot', 1.62, 1.62), (198.6, 204.2, 'FWeiss', 1.62, 1.62),
                              (204.2, 206.6, 'FRot', 1.62, 1.36), (206.6, 209.3, 'FRot', 1.18, 1.10), (209.3, 216.4, 'FWeiss', 1.09, 1.09),
                              (216.4, 223.0, 'FRot', 1.09, 1.09), (223.0, 228.4, 'FWeiss', 1.05, 1.02), (228.4, 229.5, 'FWeiss', .99, .82),
                              (229.5, 230.9, 'FWeiss', .80, .79), (230.9, 237.3, 'FRot', .79, .79), (237.3, 243.9, 'FWeiss', .79, .79), (243.9, 250.4, 'FRot', .79, .79)):
        drehen(g, m, [(ra, ya), (rb, yb)], 24)
    drehen(g, 'FRot', [(.79, 250.4), (.55, 250.75), (0.02, 250.85)], 16)
    if not lmlib.FLACH:
        for y, r in ((198.75, 1.74), (185.8, 1.68), (173.6, 1.68), (228.45, 1.10), (216.4, 1.14)):
            drehen(g, 'FAntenne' if y < 200 else 'FWeiss', [(r - .12, y - .08), (r, y - .08), (r, y + .08), (r - .12, y + .08)], 24)
    # Arbeitsbühnen: Achteck auf Kragarmen
    buehne(g, 169.0, 2.32, 1.62, 'FRot')
    buehne(g, 206.4, 2.32, 1.30, 'FRot')
    buehne(g, 224.2, 2.00, 1.05, 'FWeiss', True)
    # Blitzfangkorb: zwei Reifen auf acht Speichen
    if lmlib.FLACH:
        drehen(g, 'FKorb', [(1.18, 251.2), (1.18, 251.5)], 12)
        drehen(g, 'FKorb', [(1.18, 251.5), (1.18, 251.2)], 12)
    else:
        for r, y in ((1.30, 251.15), (.98, 250.9), (1.22, 251.85)):
            reif(g, 'FKorb', r, y, .03, 32, 5)
        for k in range(8):
            a = 45 * k
            stab(g, 'FKorb', pkt(.75, a, 250.3), pkt(1.30, a, 251.15), .028, 4)
            stab(g, 'FKorb', pkt(1.30, a, 251.15), pkt(1.22, a, 252.0), .025, 4)
    dipole(g)
    # Steigleiter auf einem hellen Brett, an der Seite mit den Leitungen
    if lmlib.GROB:
        return
    for y0, y1, r in ((169.1, 204.0, 1.62), (206.6, 223.8, 1.09)):
        for s in (-.22, .22):
            a = 333 + math.degrees(s / r)
            stab(g, 'FAntenne', pkt(r + .14, a, y0), pkt(r + .14, a, y1), .025, 4)
        for i in range(int((y1 - y0) / .30)):
            d = math.degrees(.22 / r)
            stab(g, 'FAntenne', pkt(r + .14, 333 - d, y0 + .3 * i), pkt(r + .14, 333 + d, y0 + .3 * i), .012, 3)
        kasten(g, 'FAntenne', r - .02, r + .09, 333 + 24, .22, y0, y1, 'flr')


def buehne(g, y, r, ri, mat, tafeln=False):
    n = 8
    w = vieleck(r, n, 22.5)
    P = [w.xz(s) for s in w.c[:-1]]
    if lmlib.FLACH:
        drehen(g, mat, [(ri, y - .25), (r, y - .08), (r, y + .06), (ri, y + .06)], 12)
        drehen(g, mat, [(r - .03, y + .95), (r - .03, y + 1.1)], 12)
        drehen(g, mat, [(r - .05, y + 1.1), (r - .05, y + .95)], 12)
        if tafeln:
            drehen(g, mat, [(r - .1, y + .1), (r - .1, y + 1.4)], 12)
        return
    g.sweep(mat, P, [(-.10, -.16), (0, -.16), (0, .06), (-.10, .06)], closed=True, base=y, smooth=False, **N0)
    ringflaeche(g, mat, ri - .05, r * .97, y + .02)
    ringflaeche(g, mat, ri - .05, r * .97, y - .04, oben=False)
    for k in range(n):
        a = 22.5 + 45 * k
        kasten(g, mat, ri - .05, r, a, .08, y - .20, y - .04, 'lrb')
        stab(g, mat, pkt(r - .03, a, y - .15), pkt(ri - .02, a, y - 1.0), .035, 5)
        stab(g, mat, pkt(r - .04, a, y), pkt(r - .04, a, y + 1.15), .028, 5)
        for yy in (.45, .80, 1.15):
            stab(g, mat, pkt(r - .04, a, y + yy), pkt(r - .04, a + 45, y + yy), .020, 4)
    if tafeln:
        for i in range(0, n, 2):
            g.box(w, w.c[i] + .15, w.c[i + 1] - .15, y + .12, y + 1.5, -.12, -.04, 'FWeiss', **N0)


def dipole(g):
    """UKW-Antennen: gekreuzte Dipole alle drei Meter in vier Richtungen, im mittleren Teil auf Rahmen vor dem Träger"""
    H = [198.0 - 3.05 * i for i in range(9)]
    Z = [AZ + 45 + 90 * k for k in range(4)]
    if lmlib.FLACH:
        for a in Z:
            for y0, y1 in ((181.0, 186.0), (186.7, 192.4)):
                stab(g, 'FAntenne', pkt(2.33, a, y0), pkt(2.33, a, y1), .07, 3)
        return
    for a in Z:
        for y0, y1 in ((180.9, 186.35), (186.9, 192.35)):
            kasten(g, 'FAntenne', 2.27, 2.39, a, .12, y0, y1)
            for y in (y0 + .25, (y0 + y1) / 2, y1 - .25):
                kasten(g, 'FAntenne', 1.55, 2.27, a, .09, y - .06, y + .06, 'lrtb')
        for y in H:
            r = 2.42 if 180.5 < y < 192.6 else 1.75
            stab(g, 'FAntenne', pkt(1.55, a, y), pkt(r + .55, a, y), .03, 4)
            m = pkt(r + .28, a, y)
            q = pkt(1.0, a + 90, 0)
            u = pkt(1.0, a, 0)
            for s in (-1, 1):
                for v in (-1, 1):
                    e = m + q * (.62 * s) + np.array([0, .62 * v, 0]) + u * .22
                    stab(g, 'FAntenne', m, e, .016 if not lmlib.GROB else .03, 3)
            if not lmlib.GROB:
                kasten(g, 'FWeiss', r - .02, r + .06, a, .14, y - .10, y + .10)


# ---------------------------------------------------------------- Hindernisfeuer: Halter hier, die Lichtpunkte setzt moderne.gd
FEUER = [(37.0, None, 4, 45.0), (KNICK, 4.35, 4, 20.0), (KELCH + 1.2, 8.0, 8, 11.0), (180.6, 1.95, 4, 0.0), (226.3, 1.52, 4, 45.0), (250.6, 1.05, 2, 90.0)]


def feuer():
    """Orte der Hindernisfeuer (x, y, z) in Modellkoordinaten"""
    return [tuple(pkt(r or r_schaft(y) + .25, AZ + v + 360 / n * k, y)) for y, r, n, v in FEUER for k in range(n)]


def halter(g):
    if lmlib.GROB:
        return
    for x, y, z in feuer():
        r, az = math.hypot(x, z), math.degrees(math.atan2(x, -z))
        w = pkt(1, az, 0)
        g.lathe('FStahl', (x, z), [(.07, y - .20), (.07, y - .08), (.10, y - .06), (.10, y - .03)], 10, **N0)
        g.lathe('FFeuer', (x, z), [(.085, y - .03), (.095, y + .06), (.07, y + .14), (.0, y + .17)], 10, **N0)
        if r > 1.2:
            stab(g, 'FStahl', (x, y - .15, z), tuple(np.array([x, y - .15, z]) - w * .35), .03, 4)


def bau():
    g = Geo()
    schaft(g)
    kelch(g)
    for i, (y, r) in enumerate(UMGANG):
        umgang(g, y, r, i == 0)
    gelaender_rund(g, R_KELCH - .10, KELCH + .06, 1.05, 20) if not lmlib.FLACH else gel_fern(g, R_KELCH - .1, KELCH)
    konsolring(g, 114.55, 6.95, 16, AZ + 11.25, False)
    konsolring(g, 93.5, 4.36, 8, AZ + 22.5, True)
    mitte(g)
    spiegel(g)
    kopf(g)
    kanzel(g)
    mast(g)
    halter(g)
    if not lmlib.GROB:
        ring_ = [pol(r_schaft(0), a) for a in rundum(16)][:-1]
        g.kol(ring_, -2.0, 60.0)
    return g


def strahler():
    return []
