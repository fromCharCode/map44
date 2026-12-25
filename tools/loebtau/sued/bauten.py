"""Einzelbauten in Löbtau Süd mit eigenem Modell -> godot/assets/models/loebtau/sued/bau_*.glb

  blender -b -P tools/loebtau/sued/bauten.py [-- name ...]

bau_turnhalle: Turnhalle der Schule an der Bünaustraße von 1906 (Nr. 30a). Umriss aus den Hausumringen, Höhen aus dem DOM1 (Boden 18,7 m, Traufe 5,4,
First 11,6 m darüber), Gliederung der Ostseite und des Nordgiebels nach dem Foto "Bünaustr30a DD.JPG" bei Wikimedia Commons (nur angesehen), Flügel und
Flachbau nach dem Luftbild. ANNAHME: Westseite wie die Ostseite, Fenster und Tür der Südseite, Fenster des Flachbaus, Bemalung nur als Farbfelder.
Ursprung Mitte der Halle auf dem Boden, +X in Blender ist Süden, +Y Osten.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helme  # noqa: E402
from helme import L, Soup, box, build, cbox, gedreht, loft, mat  # noqa: E402
from furniture_lib import lathe  # noqa: E402

MODELLE = {}


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


def stoffe():
    helme.stoffe()
    mat("Ziegeldach", "#8f4a34", 0.88)
    mat("Sockelstein", "#a08a68", 0.92)
    mat("GlasHaus", "#1c2226", 0.1)
    mat("Rinne", "#474543", 0.5, 0.4)
    mat("SuedPetrol", "#1d4149", 0.5)
    mat("SuedOcker", "#c08a34", 0.85)
    mat("SuedFlachdach", "#a7a9a4", 0.95)
    mat("SuedTafel", "#c8baa8", 0.62)
    mat("SuedTafelgrau", "#8a8782", 0.75)
    mat("SuedFuge", "#3b3732", 0.9)
    mat("SuedAnthrazit", "#34373a", 0.5, 0.3)
    mat("SuedKuppel", "#c9ced0", 0.25)
    mat("SuedStahlmantel", "#a9acad", 0.32, 0.85)
    mat("Beton", "#9a968e", 0.92)
    mat("Sandsteingrau", "#a08e70", 0.9)
    mat("SuedSteinalt", "#5b5247", 0.94)


def flaeche(s, punkte, m, glas=False):
    """Ebenes Vieleck, von außen gegen den Uhrzeigersinn. Scheiben ohne Raumangabe: haus_glas.gdshader erkennt sie an der Texturkoordinate"""
    s.face([s.vert(L.V(p)) for p in punkte], m, [(0.5, 0.5)] * len(punkte) if glas else None)


def bogen(w, z, stich, n=8):
    """Punkte eines Stichbogens von links nach rechts: halbe Breite w, Kämpferhöhe z"""
    r = (w * w + stich * stich) / (2 * stich)
    a = math.asin(min(w / r, 1.0))
    return [(r * math.sin(-a + 2 * a * i / n), z + stich - r + r * math.cos(-a + 2 * a * i / n)) for i in range(n + 1)]


def bogenfeld(s, x0, x1, z0, z1, xc, w, sohle, kaempfer, stich, y, tief, m):
    """Wandfeld mit Bogenöffnung in der Ebene y (Außenseite +Y), Laibung, Sohlbank, Rahmen und Scheiben; w = halbe Breite"""
    um = [(xc + a, b) for a, b in bogen(w, kaempfer, stich)]
    wand = lambda a, b, c, d: flaeche(s, [(a, y, c), (a, y, d), (b, y, d), (b, y, c)], m)      # noqa: E731
    wand(x0, xc - w, z0, z1)
    wand(xc + w, x1, z0, z1)
    wand(xc - w, xc + w, z0, sohle)
    h = y - tief
    for (a, za), (b, zb) in zip(um, um[1:]):
        flaeche(s, [(a, y, za), (a, y, z1), (b, y, z1), (b, y, zb)], m)
        flaeche(s, [(a, h, za), (a, y, za), (b, y, zb), (b, h, zb)], m)
    flaeche(s, [(xc - w, h, sohle), (xc - w, y, sohle), (xc - w, y, kaempfer), (xc - w, h, kaempfer)], m)
    flaeche(s, [(xc + w, y, sohle), (xc + w, h, sohle), (xc + w, h, kaempfer), (xc + w, y, kaempfer)], m)
    s.add(box(x0 + 0.12, h, sohle - 0.16, x1 - 0.12, y + 0.09, sohle, "Sandstein"))
    ring = [(xc - w, sohle)] + um + [(xc + w, sohle)]
    flaeche(s, [(a, h + 0.02, b) for a, b in ring], "SuedPetrol")
    oben = lambda x: next(za + (zb - za) * (x - a) / (b - a) for (a, za), (b, zb) in zip(um, um[1:]) if a - 1e-6 <= x <= b + 1e-6)      # noqa: E731
    kaempf = sohle + (kaempfer - sohle) * 0.8                                         # Querholz
    zeilen = [(sohle + 0.07 + k * (kaempf - sohle - 0.07) / 3, sohle + 0.07 + (k + 1) * (kaempf - sohle - 0.07) / 3 - 0.04) for k in range(3)] + [(kaempf + 0.07, 99.0)]
    for i in range(4):
        a, b = xc - w + 0.07 + i * (2 * w - 0.1) / 4, xc - w + 0.07 + (i + 1) * (2 * w - 0.1) / 4 - 0.04
        for u, o in zeilen:
            c = (a + b) / 2
            p = [(a, min(o, oben(a) - 0.07)), (c, min(o, oben(c) - 0.07)), (b, min(o, oben(b) - 0.07))]
            flaeche(s, [(a, h + 0.035, u)] + [(q, h + 0.035, z) for q, z in p] + [(b, h + 0.035, u)], "GlasHaus", True)


def farbfenster(s, xc, z, hoch, n, y, breit=0.36, stein=True):
    """Schmale Fenster zwischen bemalten Putzfeldern: n Fenster, n + 1 Felder"""
    b = (2 * n + 1) * breit
    for i in range(2 * n + 1):
        x = xc - b / 2 + (i + 0.5) * breit
        if i % 2:
            s.add(box(x - breit / 2, y - 0.02, z, x + breit / 2, y + 0.012, z + hoch, "SuedPetrol"))
            flaeche(s, [(x - breit * 0.36, y + 0.02, z + 0.07), (x - breit * 0.36, y + 0.02, z + hoch - 0.07), (x + breit * 0.36, y + 0.02, z + hoch - 0.07), (x + breit * 0.36, y + 0.02, z + 0.07)], "GlasHaus", True)
        else:
            s.add(box(x - breit / 2, y - 0.02, z, x + breit / 2, y + 0.03, z + hoch, "PutzHell"))
            s.add(box(x - breit * 0.34, y, z + 0.08, x + breit * 0.34, y + 0.04, z + hoch - 0.08, "SuedOcker"))
    if stein:
        s.add(box(xc - b / 2 - 0.12, y - 0.02, z - 0.15, xc + b / 2 + 0.12, y + 0.1, z, "Sandstein"))


def fluegel(s, y0, y1, lang, traufe, first, l):
    """Anbau im Süden mit Walmdach, First längs der Halle: Wände von x = l bis l + lang"""
    m, x1, u = (y0 + y1) / 2, l + lang, 0.3
    s.add(box(l - 0.3, y0, -0.4, x1, y1, traufe, "PutzHell", skip=("nx", "nz")))
    s.add(box(l - 0.3, y0 - 0.06, -0.4, x1 + 0.06, y1 + 0.06, 1.0, "Sockelstein", skip=("nx", "nz")))
    w = x1 - (y1 - y0) * 0.36
    a, b = (l - 0.6, m, first), (w, m, first)
    t = traufe - 0.05
    flaeche(s, [(l - 0.6, y1 + u, t), a, b, (x1 + u, y1 + u, t)], "Ziegeldach")
    flaeche(s, [(x1 + u, y0 - u, t), b, a, (l - 0.6, y0 - u, t)], "Ziegeldach")
    flaeche(s, [(x1 + u, y1 + u, t), b, (x1 + u, y0 - u, t)], "Ziegeldach")
    flaeche(s, [(l - 0.6, y0 - u, t), (l - 0.6, y1 + u, t), (x1 + u, y1 + u, t), (x1 + u, y0 - u, t)], "PutzHell")       # Untersicht
    s.add(L.tube([(l, y1 + u, t), (x1 + u, y1 + u, t), (x1 + u, y0 - u, t), (l, y0 - u, t)], 0.07, 6, "Rinne"))
    s.add(L.tube([(x1 + u, y1 + u, t + 0.04), b, (x1 + u, y0 - u, t + 0.04)], 0.09, 6, "Ziegeldach"))
    s.add(L.tube([a, b], 0.1, 6, "Ziegeldach"))


@modell
def bau_turnhalle():
    """Turnhalle Bünaustraße 30a von 1906: Putzbau mit Krüppelwalmdach, Bogenfenstern, Sandsteinsockel und Dachreiter"""
    s, l, b = Soup(), 10.73, 6.69
    schale = 0.2                                                                             # Dicke der gegliederten Außenschale
    # Kern mit Giebeln, knapp unter der Dachhaut
    quer = [(-b + schale, -0.4), (b - schale, -0.4), (b - schale, 5.3), (5.8, 5.75), (4.5, 6.85), (1.95, 9.42), (-1.95, 9.42), (-4.5, 6.85), (-5.8, 5.75), (-b + schale, 5.3)]
    s.add(loft([[(x, y, z) for y, z in quer] for x in (-l + schale, l - schale)], "PutzHell"))
    s.add(box(-l - 0.06, -b - 0.06, -0.4, l + 0.06, b + 0.06, 1.0, "Sockelstein", skip=("nz",)))
    # Längsseiten: fünf Felder zwischen Lisenen
    for grad in (0, 180):
        t, feld = Soup(), (2 * l - 1.0) / 5
        for i in range(6):
            x = -l + 0.5 + i * feld
            t.add(box(x - 0.5, b - schale, 1.0, x + 0.5, b + 0.07, 4.85, "PutzHell"))
        for i in range(5):
            x = -l + 0.5 + (i + 0.5) * feld
            bogenfeld(t, x - feld / 2 + 0.5, x + feld / 2 - 0.5, 1.0, 4.85, x, 1.0, 2.05, 3.75, 0.55, b, schale, "PutzHell")
            t.add(box(x - 0.17, b - 0.02, 4.36, x + 0.17, b + 0.05, 4.85, "PutzHell"))      # Schlussstein
        t.add(box(-l, b - schale, 4.85, l, b + 0.1, 5.12, "PutzHell"))
        t.add(box(-l, b - schale, 5.12, l, b + 0.2, 5.32, "PutzHell"))
        t.add(L.tube([(-l - 0.1, b + 0.3, 5.36), (l + 0.1, b + 0.3, 5.36)], 0.08, 6, "Rinne"))
        for x in (-l + 0.5 + feld, l - 0.5 - feld):
            t.add(L.tube([(x, b + 0.3, 5.3), (x, b + 0.14, 4.95), (x, b + 0.14, 0.1)], 0.05, 6, "Rinne"))
        gedreht(s, t, grad)
    # Giebel: im Norden drei Bogenfenster, darüber bemalte Fensterbänder; im Süden stehen die Flügel davor
    for grad, nord in ((90, True), (-90, False)):
        t = Soup()
        rand = [(b, 5.51), (5.93, 5.95), (4.63, 7.02), (2.04, 9.59), (1.93, 9.71)]                          # knapp unter der Dachhaut, sonst klafft am Ortgang ein Spalt
        kontur = [(-b, 4.85)] + [(-x, z) for x, z in rand] + rand[::-1] + [(b, 4.85)]
        t.add(loft([[(x, y, z) for x, z in kontur[::-1]] for y in (l, l - schale)], "PutzHell"))
        if nord:
            feld = (2 * b - 1.0) / 3
            for i in range(4):
                x = -b + 0.5 + i * feld
                t.add(box(x - 0.5, l - schale, 1.0, x + 0.5, l + 0.07, 4.85, "PutzHell"))
            for i in range(3):
                x = -b + 0.5 + (i + 0.5) * feld
                bogenfeld(t, x - feld / 2 + 0.5, x + feld / 2 - 0.5, 1.0, 4.85, x, 0.85, 2.05, 3.75, 0.5, l, schale, "PutzHell")
        else:
            t.add(box(-b, l - schale, 1.0, b, l, 4.85, "PutzHell"))
        farbfenster(t, 0.0, 6.35, 1.35, 3, l)
        farbfenster(t, 0.0, 8.45, 0.75, 2, l, 0.3)
        gedreht(s, t, grad)
    # Dach: Längsseiten mit Aufschiebling, an den Enden Krüppelwalm
    prof = [(b + 0.32, 5.36), (5.95, 5.98), (4.65, 7.05), (2.05, 9.62), (0.0, 11.6)]
    e, k = l + 0.14, l - 2.1
    for v in (1, -1):
        for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
            e1 = k if y1 == 0.0 else e
            p = [(-e, y0, z0), (-e1, y1, z1), (e1, y1, z1), (e, y0, z0)]
            flaeche(s, p if v > 0 else [(x, -y, z) for x, y, z in reversed(p)], "Ziegeldach")
        flaeche(s, [(v * e, v * 2.05, 9.62), (v * k, 0, 11.6), (v * e, -v * 2.05, 9.62)], "Ziegeldach")
        for u in (1, -1):                                                                    # Ortgang und Gratziegel
            s.add(L.tube([(v * (e - 0.05), u * y, z - 0.05) for y, z in prof[:4]], 0.09, 4, "PutzHell"))
            s.add(L.tube([(v * e, u * 2.05, 9.64), (v * k, 0, 11.62)], 0.1, 6, "Ziegeldach"))
        s.add(L.tube([(v * (e + 0.08), -2.05, 9.6), (v * (e + 0.08), 2.05, 9.6)], 0.08, 6, "Rinne"))
    s.add(L.tube([(-k, 0, 11.62), (k, 0, 11.62)], 0.11, 6, "Ziegeldach"))
    # Dachreiter mit Lüftungsöffnungen und flachem Zeltdach
    m, r = 0.45, 0.95
    s.add(box(m - r, -r, 10.0, m + r, r, 12.25, "PutzHell", skip=("nz",)))
    for grad in (0, 90, 180, 270):
        t = Soup()
        for i in (-1.5, -0.5, 0.5, 1.5):
            t.add(cbox(i * 0.4, r, 11.85, 0.24, 0.03, 0.26, "Schildschwarz"))
        gedreht(t2 := Soup(), t, grad)
        t2.v = [L.V((q[0] + m, q[1], q[2])) for q in t2.v]
        s.add(t2)
    s.add(loft([[(m + x * w, y * w, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((1.28, 12.2), (1.28, 12.28), (0.02, 12.85))], "Ziegeldach"))
    s.add(L.tube([(m, 0, 12.8), (m, 0, 13.5)], 0.02, 4, "Rinne"))
    # Flügel im Süden, dazwischen der Eingang mit Schleppdach
    fluegel(s, 0.45, 6.25, 5.1, 4.15, 6.85, l)
    fluegel(s, -6.6, -2.65, 4.2, 4.0, 6.0, l)
    for y in (6.25,):
        t = Soup()
        farbfenster(t, l + 2.6, 2.2, 1.2, 3, y, 0.34)
        s.add(t)
    for y0, y1, x in ((0.45, 6.25, l + 5.1), (-6.6, -2.65, l + 4.2)):
        t = Soup()
        farbfenster(t, 0.0, 2.2, 1.2, 3 if y1 > 0 else 2, x, 0.34)
        gedreht(t2 := Soup(), t, -90)
        t2.v = [L.V((q[0], q[1] + (y0 + y1) / 2, q[2])) for q in t2.v]
        s.add(t2)
    s.add(box(l - 0.3, -2.65, -0.4, l + 2.6, 0.45, 3.7, "PutzHell", skip=("nz", "nx")))
    flaeche(s, [(l + 3.0, 0.45, 3.65), (l - 0.2, 0.45, 5.6), (l - 0.2, -2.65, 5.6), (l + 3.0, -2.65, 3.65)], "Ziegeldach")
    flaeche(s, [(l - 0.2, 0.45, 3.6), (l + 3.0, 0.45, 3.6), (l + 3.0, -2.65, 3.6), (l - 0.2, -2.65, 3.6)], "PutzHell")
    s.add(box(l + 2.55, -2.05, 0.3, l + 2.72, -0.15, 2.95, "Sandstein"))
    s.add(box(l + 2.6, -1.9, 0.3, l + 2.75, -0.3, 2.8, "SuedPetrol"))
    for i in range(2):
        s.add(box(l + 2.6, -2.4, -0.3, l + 3.6 - 0.35 * i, 0.2, 0.15 + 0.15 * i, "Sandstein"))
    # Flachbau an der Westseite, durch einen niedrigen Gang verbunden
    s.add(box(-1.1, -12.0, -0.4, 14.9, -7.75, 4.4, "Putzweiss", mats={"pz": "SuedFlachdach"}, skip=("nz",)))
    s.add(box(2.4, -7.8, -0.4, 14.9, -b + 0.1, 4.3, "Putzweiss", mats={"pz": "SuedFlachdach"}, skip=("nz",)))
    for x0, y0, x1, y1 in ((-1.1, -12.0, 14.9, -11.75), (-1.1, -8.0, 2.4, -7.75), (-1.1, -12.0, -0.85, -7.75), (14.65, -12.0, 14.9, -b + 0.1)):
        s.add(box(x0, y0, 4.3, x1, y1, 4.6, "Putzweiss"))
    t = Soup()
    for x in (-13.0, -9.6, -6.2, -2.8):
        t.add(box(x - 1.1, 11.98, 1.1, x + 1.1, 12.02, 2.9, "Schildschwarz"))
        for i in (-0.55, 0.55):
            flaeche(t, [(x + i - 0.48, 12.03, 1.17), (x + i - 0.48, 12.03, 2.83), (x + i + 0.48, 12.03, 2.83), (x + i + 0.48, 12.03, 1.17)], "GlasHaus", True)
    gedreht(s, t, 180)
    return s


def tafelwand(s, lang, fugen_x, fugen_z, y, loecher=(), grau=()):
    """Wand aus Fassadentafeln mit offenen Fugen vor dunklem Grund, Außenseite +Y, x von -lang/2 bis lang/2. loecher: Öffnungen (x0, x1, z0, z1),
    grau: Felder (x0, x1, z0, z1) aus grauen Tafeln"""
    xs, zs, f = sorted({-lang / 2, lang / 2, *fugen_x}), sorted(set(fugen_z)), 0.006
    for a, b in zip(xs, xs[1:]):
        for u, o in zip(zs, zs[1:]):
            m = ((a + b) / 2, (u + o) / 2)
            if any(q[0] < m[0] < q[1] and q[2] < m[1] < q[3] for q in loecher):
                continue
            a1, b1 = a + (f if a > -lang / 2 else 0.0), b - (f if b < lang / 2 else 0.0)
            stoff = "SuedTafelgrau" if any(q[0] < m[0] < q[1] and q[2] < m[1] < q[3] for q in grau) else "SuedTafel"
            flaeche(s, [(a1, y, u + f), (a1, y, o - f), (b1, y, o - f), (b1, y, u + f)], stoff)


def fensterband(s, x0, x1, z0, z1, y, teile, kaempfer=()):
    """Fensterband aus dunklen Metallrahmen, 5 cm hinter der Tafelfläche: teile Felder nebeneinander, waagerechte Riegel auf den Höhen kaempfer"""
    h, r = y - 0.05, 0.06
    for a, b, c, d in ((x0, x1, z0, z0 + r), (x0, x1, z1 - r, z1), (x0, x0 + r, z0, z1), (x1 - r, x1, z0, z1)):
        s.add(box(a, y - 0.12, c, b, y + 0.012, d, "SuedAnthrazit"))
    xs = [x0 + r + (x1 - x0 - 2 * r) * i / teile for i in range(teile + 1)]
    zs = [z0 + r, *kaempfer, z1 - r]
    for x in xs[1:-1]:
        s.add(box(x - 0.05, h - 0.05, z0 + r, x + 0.05, h, z1 - r, "SuedAnthrazit"))
    for z in kaempfer:
        s.add(box(x0 + r, h - 0.05, z - 0.045, x1 - r, h - 0.002, z + 0.045, "SuedAnthrazit"))
    for a, b in zip(xs, xs[1:]):
        for u, o in zip(zs, zs[1:]):
            flaeche(s, [(a, h - 0.03, u), (a, h - 0.03, o), (b, h - 0.03, o), (b, h - 0.03, u)], "GlasHaus", True)


@modell
def bau_sporthalle():
    """Sporthalle der 35. Oberschule, 28,6 x 23,75 m: Flachbau aus hellen Fassadentafeln mit hoch liegenden Fensterbändern und Vordach.
    Maße aus DOM1 und Hausumring, Teilung der Ost- und Südseite aus dem Foto des Stadtarchivs 17.6.2.40-040076 entzerrt (Rest unter 0,1 m).
    ANNAHME: Nord- und Westseite ohne Fenster, Lage der Eingangstür unter dem Vordach. +X in Blender ist Süden, +Y Osten"""
    s, l, b = Soup(), 14.31, 11.875
    zeilen = [0.0, 0.55, 1.31, 2.06, 2.82, 3.57, 4.32, 5.05, 5.77, 6.52, 7.2]
    s.add(box(-l + 0.13, -b + 0.13, -0.9, l - 0.13, b - 0.13, 7.0, "SuedFuge", mats={"pz": "SuedFlachdach"}, skip=("nz",)))
    s.add(box(-l + 0.02, -b + 0.02, -0.9, l - 0.02, b - 0.02, 0.0, "SuedFuge", skip=("nz",)))
    # Ostseite: Rand 0,67 m, vier Fensterbänder zu 6,35 m, dazwischen 0,62 m
    t, e, w, g = Soup(), 0.67, 6.35, 0.62
    baender = [(l - e - i * (w + g) - w, l - e - i * (w + g)) for i in range(4)]
    fugen = [x for a, c in baender for x in (a, (a + c) / 2, c)]
    tafelwand(t, 2 * l, fugen, zeilen, b, [(a, c, 2.82, 5.77) for a, c in baender])
    for a, c in baender:
        fensterband(t, a, c, 2.82, 5.77, b, 4, (3.52, 5.0))
        t.add(box((a + c) / 2 - 0.2, b, 6.42, (a + c) / 2 + 0.2, b + 0.035, 6.52, "SuedAnthrazit"))      # Überlauf der Dachentwässerung
    gedreht(s, t, 0)
    # Südseite, x zählt von der Ostecke: graue Tafeln und Tür unter dem Vordach, darüber im Westen ein Fenster
    t = Soup()
    u = lambda v: -b + v                                                                     # noqa: E731
    tuer, fen = (u(15.6), u(18.1), 0.0, 2.82), (u(17.8), u(20.3), 4.32, 5.77)
    fugen = [u(v) for v in (0.67, 3.05, 4.9, 8.1, 11.3, 14.0, 15.6, 17.8, 18.1, 20.3, 22.2)]
    tafelwand(t, 2 * b, fugen, zeilen, l, [tuer, fen], [(u(4.9), u(18.1), 0.0, 2.82)])
    fensterband(t, fen[0], fen[1], fen[2], fen[3], l, 2)
    fensterband(t, tuer[0], tuer[1], 0.02, 2.8, l, 2, (2.2,))
    for v in (16.72, 16.98):
        t.add(L.tube([(u(v), l + 0.05, 0.75), (u(v), l + 0.05, 1.65)], 0.016, 6, "Rinne"))
    t.add(box(u(4.9), l - 0.1, 2.98, u(19.1), l + 1.55, 3.27, "SuedAnthrazit"))
    t.add(box(u(4.6), l, 3.3, u(4.72), l + 0.12, 3.5, "SuedAnthrazit"))                      # Wandleuchte an der Ecke
    gedreht(s, t, -90)
    # Nord- und Westseite
    for grad, lang, y in ((90, 2 * b, l), (180, 2 * l, b)):
        t = Soup()
        n = round(lang / 3.17)
        tafelwand(t, lang, [-lang / 2 + lang * i / n for i in range(1, n)], zeilen, y)
        gedreht(s, t, grad)
    # Attika mit dunklem Blech, dahinter das Dach mit Lichtkuppeln und Lüfter
    for x0, y0, x1, y1 in ((-l - 0.03, -b - 0.03, l + 0.03, -b + 0.35), (-l - 0.03, b - 0.35, l + 0.03, b + 0.03), (-l - 0.03, -b + 0.35, -l + 0.35, b - 0.35), (l - 0.35, -b + 0.35, l + 0.03, b - 0.35)):
        s.add(box(x0, y0, 6.95, x1, y1, 7.2, "SuedFuge"))
        s.add(box(x0, y0, 7.2, x1, y1, 7.45, "SuedAnthrazit"))
    for v, q in ((0.32, 0.42), (0.32, 0.757), (0.68, 0.425), (0.685, 0.765), (0.925, 0.07)):
        x, y = (v - 0.5) * 2 * l, (q - 0.5) * 2 * b
        s.add(box(x - 0.62, y - 0.62, 6.95, x + 0.62, y + 0.62, 7.3, "SuedFlachdach", skip=("nz",)))
        s.add(loft([[(x + c * r, y + d * r, z) for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((0.58, 7.28), (0.5, 7.42), (0.3, 7.5))], "SuedKuppel"))
    s.add(L.tube([(-1.0, -9.9, 6.95), (-1.0, -9.9, 7.75)], 0.16, 10, "Rinne"))
    return s


@modell
def bau_speicher():
    """Stehender Behälter neben dem Technikgebäude der 35. Oberschule: Edelstahlmantel, 2,0 m Durchmesser, 7,9 m hoch (Höhe aus dem Schatten im
    Orthophoto vom 13.03.2026). Schornsteinbündel und blauer Tank auf dem Foto von 2022 sind darauf nicht mehr vorhanden"""
    s, n = Soup(), 28
    prof = [(0.94, 0.25), (0.94, 0.45), (1.0, 0.45), (1.0, 7.35), (0.96, 7.55), (0.82, 7.72), (0.55, 7.84), (0.2, 7.9), (0.02, 7.905)]
    s.add(loft([[(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)] for r, z in prof], "SuedStahlmantel"))
    s.add(box(-1.25, -1.25, -0.5, 1.25, 1.25, 0.25, "Beton", skip=("nz",)))
    for z in (1.45, 2.45, 3.45, 4.45, 5.45, 6.45, 7.3):                                      # Stöße der Mantelbleche
        s.add(L.tube([(1.0 * math.cos(2 * math.pi * i / n), 1.0 * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)], 0.012, 4, "SuedStahlmantel"))
    s.add(L.tube([(0.0, 1.1, 0.25), (0.0, 1.1, 5.6), (0.0, 0.95, 5.75)], 0.035, 8, "SuedStahlmantel"))
    return s


def stelle(s, g, x, y, grad=0.0):
    """g um die Hochachse gedreht an die Stelle x, y setzen"""
    gedreht(t := Soup(), g, grad)
    t.v = [L.V((q[0] + x, q[1] + y, q[2])) for q in t.v]
    s.add(t)


def spitze(s, x, y, z, r=0.028, hoch=0.13):
    s.add(loft([[(x + a * w, y + b * w, z + h) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))] for w, h in ((r * 0.4, -0.01), (r, hoch * 0.35), (0.002, hoch))], "Gusseisen", cap0=False, cap1=False))


def stab(s, x, u, o, d=0.011, y=0.0):
    s.add(box(x - d, y - d, u, x + d, y + d, o, "Gusseisen", skip=("nz", "pz")))


def zaunfeld(lang, sockel=True):
    """Zaun der 35. Oberschule: Sandsteinsockel, hohe Stäbe mit Spitzen im Wechsel mit kurzen, oben Bögen, drei Riegel, Pfosten an beiden Enden"""
    s, h = Soup(), lang / 2
    if sockel:
        s.add(box(-h, -0.17, -0.7, h, 0.17, 0.32, "Sockelstein", skip=("nz",)))
        s.add(box(-h, -0.21, 0.32, h, 0.21, 0.42, "Sandsteingrau"))
    unten = 0.42 if sockel else 0.08
    for z in (0.62, 1.1, 1.62):
        s.add(box(-h, -0.02, z - 0.02, h, 0.02, z + 0.02, "Gusseisen", skip=("nx", "px")))
    for x in (-h + 0.03, h - 0.03):
        s.add(box(x - 0.03, -0.03, unten, x + 0.03, 0.03, 1.9, "Gusseisen", skip=("nz",)))
        s.add(lathe([(0.02, 1.9), (0.045, 1.95), (0.03, 2.0), (0.0, 2.05)], 6, "Gusseisen", cx=x, cap0=False, cap1=False))
    n = max(2, 2 * round((lang - 0.06) / 0.26))
    for i in range(1, n):
        x = -h + 0.03 + (lang - 0.06) * i / n
        hoch = 1.8 if i % 2 == 0 else 1.18
        stab(s, x, unten, hoch)
        spitze(s, x, 0.0, hoch)
    r = (lang - 0.06) / n
    for i in range(1, n, 2):                                                              # Bogen über jedem kurzen Stab
        x = -h + 0.03 + (lang - 0.06) * i / n
        s.add(L.tube([(x + r * math.cos(a), 0.0, 1.45 + r * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))], 0.009, 3, "Gusseisen", caps=False))
    return s


@modell
def zaun_schule():
    """Straßenzaun der 35. Oberschule, Feld von 5,75 m. Gliederung nach dem Foto des Stadtarchivs 17.6.2.40-040065. +X in Blender ist Osten"""
    return zaunfeld(5.75)


@modell
def zaun_schule_kurz():
    """Straßenzaun der 35. Oberschule, kurzes Feld von 2,9 m vor der Toranlage"""
    return zaunfeld(2.9)


@modell
def zaun_schule_tor():
    """Schlupftür im Straßenzaun der 35. Oberschule, 1,6 m breit, ohne Sockel"""
    s = zaunfeld(1.6, False)
    s.add(L.tube([(-0.72, 0.03, 0.15), (0.0, 0.03, 1.05), (0.72, 0.03, 0.15)], 0.012, 4, "Gusseisen"))
    s.add(box(-0.78, -0.02, 0.08, 0.78, 0.02, 0.13, "Gusseisen"))
    return s


def steinpfosten():
    """Schlanker Torpfosten aus Sandstein mit Gesims, geschweifter Haube und Kugel, 2,75 m hoch"""
    s = Soup()
    v = lambda r, z: [(a * r, b * r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]      # noqa: E731
    s.add(loft([v(0.38, -0.7), v(0.38, 0.4), v(0.33, 0.46)], "Sockelstein", cap0=False, cap1=False))
    s.add(loft([v(0.3, 0.44), v(0.3, 1.86), v(0.34, 1.9), v(0.34, 1.96), v(0.42, 2.04), v(0.42, 2.13)], "Sandsteingrau", cap0=False, cap1=False))
    s.add(loft([v(0.42, 2.13), v(0.3, 2.22), v(0.2, 2.36), v(0.17, 2.46)], "SuedSteinalt", cap0=False))
    s.add(lathe([(0.09, 2.44), (0.16, 2.54), (0.165, 2.62), (0.11, 2.71), (0.0, 2.75)], 10, "SuedSteinalt", cap0=False, cap1=False))
    return s


def torpfeiler():
    """Großer Pfeiler der Einfahrt: Ziegelschaft mit Eckquadern, Gesims, Ziegelaufsatz und geschweiftes Steindach, 4,05 m hoch"""
    s = Soup()
    v = lambda r, z: [(a * r, b * r, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]      # noqa: E731
    s.add(loft([v(0.74, -0.7), v(0.74, 0.48), v(0.67, 0.56)], "Sockelstein", cap0=False))
    s.add(box(-0.58, -0.58, 0.5, 0.58, 0.58, 2.45, "Klinkerrot", skip=("nz", "pz")))
    for a in (-1, 1):
        for b in (-1, 1):
            s.add(box(a * 0.53 - 0.12, b * 0.53 - 0.12, 0.5, a * 0.53 + 0.12, b * 0.53 + 0.12, 2.42, "Sandsteingrau", skip=("nz", "pz")))
    s.add(loft([v(0.68, 2.38), v(0.72, 2.44), v(0.86, 2.52), v(0.86, 2.6), v(0.66, 2.7)], "SuedSteinalt"))
    s.add(box(-0.55, -0.55, 2.66, 0.55, 0.55, 3.08, "Klinkerrot", skip=("nz", "pz")))
    # Dach: aufgebogene Traufe, dann geschweift nach oben
    s.add(loft([v(0.6, 3.04), v(0.95, 3.1), v(0.95, 3.18), v(0.8, 3.2), v(0.6, 3.32), v(0.44, 3.52), v(0.34, 3.7)], "SuedSteinalt"))
    s.add(loft([v(0.24, 3.68), v(0.24, 3.76), v(0.3, 3.8), v(0.3, 3.9), v(0.2, 4.0), v(0.06, 4.05)], "SuedSteinalt", cap0=False))
    return s


def torfluegel(breit):
    """Flügel der Einfahrt: Stäbe mit Spitzen, breites Band in der Mitte, darüber ein durchhängender Bogen. Angel bei x = 0"""
    s = Soup()
    for x in (0.03, breit - 0.03):
        s.add(box(x - 0.03, -0.03, 0.08, x + 0.03, 0.03, 2.0, "Gusseisen"))
    for u, o in ((0.12, 0.2), (1.2, 1.36)):
        s.add(box(0.0, -0.022, u, breit, 0.022, o, "Gusseisen", skip=("nx", "px")))
    s.add(L.tube([(breit * i / 8, 0.0, 1.88 - 0.34 * math.sin(math.pi * i / 8)) for i in range(9)], 0.018, 4, "Gusseisen"))
    n = round(breit / 0.13)
    for i in range(1, n):
        stab(s, breit * i / n, 0.15, 1.95)
        spitze(s, breit * i / n, 0.0, 1.95)
    return s


def pforte(breit):
    """Zweiflügelige Nebenpforte, Oberkante hängt zur Mitte durch, dort ein Pfosten"""
    s, h = Soup(), breit / 2
    ober = lambda x: 1.0 + 0.85 * (abs(x) / h) ** 1.7                                        # noqa: E731
    s.add(box(-0.06, -0.06, -0.3, 0.06, 0.06, 1.62, "Gusseisen", skip=("nz",)))
    s.add(lathe([(0.05, 1.6), (0.09, 1.68), (0.05, 1.78), (0.0, 1.84)], 8, "Gusseisen", cap0=False, cap1=False))
    for z in (0.12, 0.7):
        s.add(box(-h, -0.02, z, h, 0.02, z + 0.045, "Gusseisen", skip=("nx", "px")))
    s.add(L.tube([(-h + breit * i / 14, 0.0, ober(-h + breit * i / 14)) for i in range(15)], 0.018, 4, "Gusseisen"))
    n = round(breit / 0.13)
    for i in range(n + 1):
        x = -h + breit * i / n
        if abs(x) > 0.1:
            stab(s, x, 0.12, ober(x) + 0.06)
            spitze(s, x, 0.0, ober(x) + 0.06)
    return s


@modell
def tor_schule():
    """Toranlage der 35. Oberschule an der Clara-Zetkin-Straße: zwei Pfeiler der Einfahrt, daneben je eine Pforte und eine Ziegelwand bis zur Straßenflucht.
    Maße aus dem Foto des Stadtarchivs 17.6.2.40-040065 entzerrt, Grundriss aus OpenStreetMap. ANNAHME: Ostseite wie die Westseite, Flügel der Einfahrt offen.
    +X in Blender ist Osten, die Straße liegt bei -Y"""
    s = Soup()
    for k in (-1, 1):
        stelle(s, torpfeiler(), k * 2.3, 0.0)
        stelle(s, steinpfosten(), k * 3.22, 0.0)
        stelle(s, steinpfosten(), k * 6.4, -0.7)
        stelle(s, steinpfosten(), k * 7.6, -2.4)
        stelle(s, torfluegel(1.6), k * 1.58, 0.5, 90 + k * 8)                                 # nach innen geöffnet
        stelle(s, pforte(2.5), k * 4.81, -0.35, -k * 12.4)
        wand, lang = Soup(), math.hypot(1.2, 1.7) - 0.5
        wand.add(box(-lang / 2, -0.2, -0.7, lang / 2, 0.2, 0.45, "Sockelstein", skip=("nz",)))
        wand.add(box(-lang / 2, -0.15, 0.45, lang / 2, 0.15, 1.72, "Klinkerrot", skip=("nz", "pz")))
        wand.add(box(-lang / 2, -0.22, 1.72, lang / 2, 0.22, 1.86, "SuedSteinalt"))
        stelle(s, wand, k * 7.0, -1.55, -k * math.degrees(math.atan2(1.7, 1.2)))
    return s


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        L.finish(name, [build(fn(), name, smooth_angle=30)], fn.__doc__.strip())


if __name__ == "__main__":
    main()
