"""Spielgeräte für die Parks in Löbtau -> godot/assets/models/loebtau/sued/sp_*.glb

  blender -b -P tools/loebtau/sued/spielgeraete.py [-- name ...]

Maße nach üblichen Geräten (DIN EN 1176: Podest 1,5 m mit Geländer, Schaukelbalken 2,4 m). ANNAHME: Bauform und Farben, aus OpenStreetMap ist
nur die Art des Geräts bekannt. Ursprung Bodenmitte, Vorderseite +Y in Blender (Godot -Z). Pfosten reichen 0,3 m unter den Boden, damit sie
am Hang nicht schweben.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import furniture_lib as L  # noqa: E402
from furniture_lib import Soup, TAU, box, build, cbox, cyl, lathe, loft, mat, tube  # noqa: E402

L.OUT = os.path.join(ROOT, "godot", "assets", "models", "loebtau", "sued")
L.NOPREVIEW = True
TIEF = -0.3
MODELLE = {}


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


def stoffe():
    mat("Robinie", "#8b7355", 0.82)
    mat("HolzGrau", "#8a8274", 0.88)
    mat("Verzinkt", "#a4a8ab", 0.45, 0.8)
    mat("Edelstahl", "#c0c3c5", 0.28, 0.9)
    mat("PlatteRot", "#a62a20", 0.5)
    mat("PlatteBlau", "#23588c", 0.5)
    mat("PlatteGelb", "#cf9d22", 0.5)
    mat("PlatteGruen", "#44763c", 0.5)
    mat("Gummi", "#222224", 0.8)
    mat("Seil", "#35506f", 0.92)
    mat("Sand", "#c3a878", 0.95)


def pfosten(s, x, y, hoch, r=0.07, m="Robinie", kippx=0.0, kippy=0.0):
    """Rundholz mit gefasster Kappe, oben um kippx/kippy versetzt"""
    s.add(tube([(x, y, TIEF), (x + kippx * 0.98, y + kippy * 0.98, hoch - 0.02), (x + kippx, y + kippy, hoch)], r, 10, m, rs=[r, r, r * 0.72]))


def gelaender(s, a, b, z0, z1, m="Robinie", n=5):
    """Füllung aus senkrechten Stäben zwischen zwei Punkten"""
    s.add(tube([(*a, z1), (*b, z1)], 0.032, 8, m))
    s.add(tube([(*a, z0), (*b, z0)], 0.028, 8, m))
    for i in range(1, n + 1):
        t = i / (n + 1)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        s.add(tube([(x, y, z0), (x, y, z1)], 0.016, 6, "Verzinkt", caps=False))


def rinne(s, x, y0, y1, hoch, breit=0.46):
    """Rutschbahn aus Edelstahl von (y0, hoch) nach y1 mit Auslauf und Seitenwangen"""
    lang = y1 - y0
    lauf = [(0.0, hoch), (0.10, hoch - 0.03), (0.80, 0.42), (0.88, 0.34), (1.0, 0.32)]
    prof = [(-breit / 2 - 0.03, 0.17), (-breit / 2, 0.17), (-breit / 2 + 0.03, 0.03), (0.0, 0.0), (breit / 2 - 0.03, 0.03), (breit / 2, 0.17), (breit / 2 + 0.03, 0.17),
            (breit / 2 + 0.03, -0.03), (-breit / 2 - 0.03, -0.03)]
    ringe = [[(x + a, y0 + lang * t, z + b) for a, b in prof] for t, z in lauf]
    s.add(loft(ringe, "Edelstahl"))
    for t, z in ((0.45, 0.95), (0.93, 0.32)):
        for k in (-1, 1):
            s.add(tube([(x + k * breit * 0.4, y0 + lang * t, TIEF), (x + k * breit * 0.4, y0 + lang * t, z)], 0.025, 8, "Verzinkt", caps=False))


@modell
def sp_schaukel():
    s = Soup()
    for x in (-1.85, 1.85):
        for y in (-1, 1):
            pfosten(s, x, y * 0.95, 2.44, 0.06, "Robinie", 0.0, -y * 0.86)
    s.add(tube([(-2.05, 0, 2.42), (2.05, 0, 2.42)], 0.07, 10, "Robinie"))
    for x in (-0.85, 0.85):
        for k in (-0.23, 0.23):
            s.add(tube([(x + k, 0, 2.36), (x + k, 0, 0.47)], 0.009, 4, "Verzinkt", caps=False))
            s.add(cbox(x + k, 0, 2.32, 0.05, 0.05, 0.05, "Verzinkt"))
        s.add(loft([L.rrect(0.50, 0.19, 0.05, 3, z, x, 0) for z in (0.44, 0.475)], "Gummi"))
    return s, "Doppelschaukel aus Rundholz, Balken 2,4 m, zwei Gummisitze"


@modell
def sp_rutsche():
    s = Soup()
    for x in (-0.55, 0.55):
        for y in (-1.75, -0.65):
            pfosten(s, x, y, 2.35)
    s.add(box(-0.60, -1.78, 1.46, 0.60, -0.62, 1.51, "HolzGrau"))
    gelaender(s, (-0.55, -1.75), (-0.55, -0.65), 1.60, 2.25)
    gelaender(s, (0.55, -1.75), (0.55, -0.65), 1.60, 2.25)
    s.add(tube([(-0.55, -0.65, 2.25), (0.55, -0.65, 2.25)], 0.032, 8, "Robinie"))
    for x in (-0.28, 0.28):
        s.add(tube([(x, -2.55, TIEF), (x, -1.80, 1.50), (x, -1.80, 2.20)], 0.035, 8, "Robinie"))
    for i in range(5):
        t = (i + 1) / 6
        s.add(tube([(-0.28, -2.55 + 0.75 * t, 1.50 * t), (0.28, -2.55 + 0.75 * t, 1.50 * t)], 0.028, 8, "Robinie"))
    rinne(s, 0.0, -0.62, 1.95, 1.53)
    return s, "Rutsche mit Podest in 1,5 m Höhe und Leiter"


@modell
def sp_wippe():
    s = Soup()
    for y in (-0.16, 0.16):
        pfosten(s, 0, y, 0.62, 0.05)
    s.add(tube([(0, -0.22, 0.52), (0, 0.22, 0.52)], 0.03, 8, "Verzinkt"))
    w = Soup()
    w.add(tube([(-1.55, 0, 0.55), (1.55, 0, 0.55)], 0.075, 10, "Robinie"))
    for k in (-1, 1):
        w.add(loft([L.rrect(0.42, 0.24, 0.06, 3, z, k * 1.36, 0) for z in (0.62, 0.66)], "PlatteBlau"))
        w.add(tube([(k * 1.02, -0.17, 0.88), (k * 1.02, 0.17, 0.88)], 0.016, 8, "Verzinkt"))
        w.add(tube([(k * 1.02, 0, 0.60), (k * 1.02, 0, 0.88)], 0.018, 8, "Verzinkt", caps=False))
    s.add(w.rot("Y", 11, (0, 0, 0.55)))
    for k in (-1, 1):
        s.add(lathe([(0.10, 0.0), (0.20, 0.0), (0.22, 0.06), (0.20, 0.12), (0.10, 0.12)], 14, "Gummi", cx=k * 1.45))
    return s, "Balkenwippe mit zwei Sitzen und Reifenpuffern"


@modell
def sp_feder():
    s = Soup()
    s.add(cyl(0.17, 0.33, 14, "Verzinkt", z0=TIEF))
    s.add(tube([(0.085 * math.cos(TAU * i / 9), 0.085 * math.sin(TAU * i / 9), 0.03 + 0.36 * i / 45) for i in range(46)], 0.014, 5, "PlatteRot"))
    s.add(cbox(0, 0, 0.39, 0.22, 0.24, 0.03, "Verzinkt"))
    # Seitenplatte als Pferdchen: Umriss in der Ebene Y (vorn) und Z
    um = [(-0.42, 0.42), (0.26, 0.42), (0.36, 0.55), (0.34, 0.72), (0.50, 0.80), (0.53, 0.90), (0.42, 1.00), (0.30, 1.05), (0.20, 0.93), (0.12, 0.74), (-0.20, 0.72), (-0.33, 0.80),
          (-0.46, 0.68)]
    for x in (-0.13, 0.13):
        s.add(loft([[(x + d, y, z) for y, z in um] for d in (-0.011, 0.011)], "PlatteGelb"))
    s.add(box(-0.13, -0.22, 0.70, 0.13, 0.10, 0.73, "PlatteRot"))
    s.add(tube([(-0.27, 0.20, 0.88), (0.27, 0.20, 0.88)], 0.014, 8, "Verzinkt"))
    s.add(tube([(-0.29, 0.05, 0.50), (0.29, 0.05, 0.50)], 0.014, 8, "Verzinkt"))
    return s, "Federtier, zwei Seitenplatten auf einer Stahlfeder"


@modell
def sp_karussell():
    s = Soup()
    s.add(cyl(0.09, 0.45, 12, "Verzinkt", z0=TIEF))
    s.add(lathe([(0.12, 0.10), (0.92, 0.12), (0.95, 0.14), (0.95, 0.165), (0.92, 0.18)], 32, "Verzinkt", capm=("Verzinkt", "Gummi")))
    s.add(cyl(0.045, 0.62, 12, "Verzinkt", z0=0.18))
    s.add(lathe([(0.20, 0.80), (0.22, 0.815), (0.20, 0.83)], 20, "PlatteRot"))
    for i in range(4):
        a = TAU * i / 4
        c, d = math.cos(a), math.sin(a)
        s.add(tube([(0.86 * c, 0.86 * d, 0.17), (0.86 * c, 0.86 * d, 0.74), (0.80 * c, 0.80 * d, 0.81), (0.18 * c, 0.18 * d, 0.81)], 0.018, 8, "Edelstahl"))
    return s, "Drehscheibe mit vier Haltebügeln, Durchmesser 1,9 m"


@modell
def sp_klettern():
    s = Soup()
    ecken = [(-1.5, -1.1), (1.5, -1.1), (1.5, 1.1), (-1.5, 1.1)]
    for x, y in ecken:
        pfosten(s, x, y, 2.55, 0.08)
    for i in range(4):
        a, b = ecken[i], ecken[(i + 1) % 4]
        s.add(tube([(*a, 2.35), (*b, 2.35)], 0.05, 8, "Robinie"))
    # Netz an einer Langseite und als Decke, Sprossen an den Schmalseiten
    for i in range(9):
        x = -1.4 + 2.8 * i / 8
        s.add(tube([(x, 1.1, 0.25), (x, 1.1, 2.33)], 0.009, 5, "Seil", caps=False))
        s.add(tube([(x, -1.08, 2.35), (x, 0.0, 2.20), (x, 1.08, 2.35)], 0.009, 5, "Seil", caps=False))
    for i in range(6):
        z = 0.25 + 0.36 * i
        s.add(tube([(-1.46, 1.1, z), (1.46, 1.1, z)], 0.009, 5, "Seil", caps=False))
    for i in range(5):
        y = -0.8 + 0.4 * i
        z = 2.20 + 0.15 * (y / 1.08) ** 2
        s.add(tube([(-1.46, y, z), (1.46, y, z)], 0.009, 5, "Seil", caps=False))
    for x in (-1.5, 1.5):
        for i in range(5):
            s.add(tube([(x, -1.1, 0.40 + 0.40 * i), (x, 1.1, 0.40 + 0.40 * i)], 0.024, 8, "Verzinkt", caps=False))
    return s, "Klettergerüst aus vier Rundhölzern mit Seilnetz und Sprossen"


@modell
def sp_turm():
    s = Soup()
    for x in (-0.7, 0.7):
        for y in (-0.7, 0.7):
            pfosten(s, x, y, 2.75, 0.075)
    s.add(box(-0.76, -0.76, 1.44, 0.76, 0.76, 1.50, "HolzGrau"))
    for x in (-0.7, 0.7):
        s.add(box(x - 0.012, -0.64, 1.56, x + 0.012, 0.64, 2.20, "PlatteGruen"))
    gelaender(s, (-0.7, -0.7), (-0.15, -0.7), 1.60, 2.20, n=2)
    # Zeltdach aus vier Platten
    spitze = (0, 0, 3.45)
    dach = [(-0.95, -0.95, 2.70), (0.95, -0.95, 2.70), (0.95, 0.95, 2.70), (-0.95, 0.95, 2.70)]
    for i in range(4):
        a, b = dach[i], dach[(i + 1) % 4]
        s.poly([a, b, spitze], "PlatteRot")
        s.poly([(b[0], b[1], b[2] - 0.03), (a[0], a[1], a[2] - 0.03), (0, 0, 3.41)], "HolzGrau")
        s.poly([(a[0], a[1], a[2] - 0.03), (b[0], b[1], b[2] - 0.03), b, a], "PlatteRot")
    rinne(s, 0.0, 0.72, 3.35, 1.52)
    # schräge Kletterwand hinten rechts mit Griffen
    s.add(loft([[(0.02, -1.55, TIEF), (0.66, -1.55, TIEF), (0.66, -1.50, TIEF), (0.02, -1.50, TIEF)], [(0.02, -0.78, 1.50), (0.66, -0.78, 1.50), (0.66, -0.73, 1.50), (0.02, -0.73, 1.50)]], "HolzGrau"))
    for i in range(7):
        t = 0.24 + 0.10 * i
        z = TIEF + 1.80 * t
        y = -1.55 + 0.77 * t
        s.add(lathe([(0.055, 0.0), (0.045, 0.045), (0.02, 0.055)], 8, ("PlatteGelb", "PlatteBlau", "PlatteRot")[i % 3], cx=0.0).rot("X", 90).move(0.18 + 0.30 * (i % 2), y - 0.005, z))
    return s, "Spielturm mit Dach, Rutsche und Kletterwand"


@modell
def sp_schiff():
    s = Soup()
    # Rumpf aus fünf Plankengängen, Bug bei +Y
    def spant(t, z):
        """halbe Breite an der Stelle t (0 Heck, 1 Bug) in der Höhe z"""
        return (0.62 + 0.16 * z) * (1.0 if t < 0.45 else math.cos((t - 0.45) / 0.55 * math.pi / 2) ** 0.7)
    n = 14
    for g in range(5):
        z0, z1 = 0.02 + 0.18 * g, 0.185 + 0.18 * g
        for k in (-1, 1):
            innen, aussen = [], []
            for i in range(n + 1):
                t = i / n
                y = -1.7 + 3.4 * t
                aussen.append((k * max(spant(t, (z0 + z1) / 2), 0.02), y))
                innen.append((k * max(spant(t, (z0 + z1) / 2) - 0.04, 0.0), y))
            s.add(loft([[(a[0], a[1], z0), (a[0], a[1], z1), (b[0], b[1], z1), (b[0], b[1], z0)] for a, b in zip(aussen, innen)], "Robinie" if g % 2 else "HolzGrau"))
    s.add(box(-0.70, -1.73, 0.02, 0.70, -1.68, 1.05, "Robinie"))
    s.add(box(-0.62, -1.68, 0.30, 0.62, 0.9, 0.34, "HolzGrau"))
    # Kajüte am Heck
    s.add(box(-0.60, -1.66, 0.94, -0.56, -0.70, 1.62, "PlatteBlau"))
    s.add(box(0.56, -1.66, 0.94, 0.60, -0.70, 1.62, "PlatteBlau"))
    s.add(box(-0.70, -1.76, 1.62, 0.70, -0.60, 1.67, "HolzGrau"))
    for x in (-0.58, 0.58):
        s.add(tube([(x, -0.68, 0.34), (x, -0.68, 1.62)], 0.035, 8, "Robinie", caps=False))
    # Mast, Rah und Steuerrad
    s.add(tube([(0, 0.25, TIEF), (0, 0.25, 3.05)], 0.055, 10, "Robinie", rs=[0.06, 0.045]))
    s.add(tube([(-0.75, 0.25, 2.55), (0.75, 0.25, 2.55)], 0.03, 8, "Robinie"))
    for x in (-0.6, 0.6):
        s.add(tube([(x, 0.1, 0.90), (0, 0.25, 2.90)], 0.009, 5, "Seil", caps=False))
    s.add(tube([(0.22 * math.cos(TAU * i / 16), -0.42, 1.02 + 0.22 * math.sin(TAU * i / 16)) for i in range(16)], 0.018, 6, "PlatteGelb", closed_path=True, caps=False))
    s.add(tube([(0, -0.50, 0.34), (0, -0.50, 1.04)], 0.03, 8, "Verzinkt"))
    return s, "Spielschiff aus Holz mit Kajüte, Mast und Steuerrad"


@modell
def sp_balken():
    s = Soup()
    for y in (-1.3, 1.3):
        pfosten(s, 0, y, 0.30, 0.07)
    s.add(tube([(0, -1.6, 0.36), (0, 1.6, 0.36)], 0.10, 12, "Robinie"))
    return s, "Balancierbalken, 3,2 m lang"


@modell
def sp_sandkasten():
    s = Soup()
    n, r = 6, 2.4
    e = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]
    for i in range(n):
        a, b = e[i], e[(i + 1) % n]
        s.add(tube([(*a, 0.16), (*b, 0.16)], 0.11, 10, "Robinie"))
        s.add(cyl(0.12, 0.62, 10, "Robinie", z0=TIEF, cx=a[0], cy=a[1]))
    s.poly([(x * 0.98, y * 0.98, 0.07) for x, y in e], "Sand")
    return s, "Sandkasten, sechseckig aus Rundholz, 4,8 m"


@modell
def sp_tisch():
    s = Soup()
    for i in range(5):
        y = -0.32 + 0.16 * i
        s.add(cbox(0, y, 0.72, 1.80, 0.145, 0.045, "HolzGrau"))
    for k in (-1, 1):
        for i in range(2):
            s.add(cbox(0, k * (0.68 + 0.15 * i), 0.43, 1.80, 0.135, 0.045, "HolzGrau"))
        for x in (-0.62, 0.62):
            s.add(tube([(x, k * 0.62, TIEF), (x, k * 0.18, 0.72)], 0.04, 4, "Robinie"))
    for x in (-0.62, 0.62):
        s.add(box(x - 0.03, -0.88, 0.34, x + 0.03, 0.88, 0.43, "Robinie"))
        s.add(box(x - 0.03, -0.38, 0.64, x + 0.03, 0.38, 0.72, "Robinie"))
    return s, "Picknicktisch mit zwei Bänken"


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        s, text = fn()
        L.finish(name, [build(s, name, smooth_angle=35)], text)


if __name__ == "__main__":
    main()
