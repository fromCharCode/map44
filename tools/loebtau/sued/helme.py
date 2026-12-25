"""Turmhelme und Giebel der Eckhäuser in Löbtau -> godot/assets/models/loebtau/sued/helm_*.glb

  blender -b -P tools/loebtau/sued/helme.py [-- name ...]

Formen und Verhältnisse nach Fotos der Häuser am Bonhoefferplatz, an der Reisewitzer und der Tharandter Straße (Quellen in LICENSES.md), Gesamthöhe über der Traufe
nach dem Oberflächenmodell DOM1. Ursprung in Höhe der Traufe, Mitte des Helms; darunter reicht der Körper 1,2 m ins Dach. Vorderseite +Y in Blender
(Godot -Z). helme.json (tools/loebtau/sued/aussehen.py) nennt Ort, Drehung, Breite und Höhe je Haus.
"""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import furniture_lib as L  # noqa: E402
from furniture_lib import Soup, box, build, cbox, lathe, loft, rect  # noqa: E402

L.OUT = os.path.join(ROOT, "godot", "assets", "models", "loebtau", "sued")
L.NOPREVIEW = True
UNTEN = -1.2


def mat(name, *a, **k):
    """Eigene Stoffe (Sued...) sind beidseitig wie der Steinshader der übrigen Bauten, sonst blitzt an dünnen Kanten der Himmel durch"""
    if name.startswith("Sued"):
        k.setdefault("double", True)
    return L.mat(name, *a, **k)


MODELLE = {}
# Türme über einer gekappten Ecke sind breiter als die Wand darunter: Ihr Sockel endet knapp unter der Traufe, sonst hängt er vor den Fenstern
KURZ = {"helm_haube", "helm_zwiebel", "helm_laterne", "helm_glocke", "helm_spitz", "helm_walm_rot", "helm_glockenstuhl", "helm_achteck", "helm_kegel", "helm_bue11",
        "turm_cz13", "turm_fra16", "turm_fra20", "turm_wald12"}


def modell(fn):
    @functools.wraps(fn)
    def bau():
        s, hoch = fn()
        if fn.__name__ in KURZ:
            s.v = [L.V((v[0], v[1], max(v[2], -0.25))) for v in s.v]
        return s, hoch
    MODELLE[fn.__name__] = bau
    return bau


def stoffe():
    # Namen wie in scripts/stadtteilbauten.gd, die Oberflächen kommen im Spiel von dort
    mat("Schiefer", "#3d4147", 0.62)
    mat("Schiefergrat", "#45474b", 0.5, 0.2)
    mat("Sandstein", "#b7a384", 0.9)
    mat("Klinkergelb", "#bd924c", 0.86)
    mat("Klinkerrot", "#a0452f", 0.88)
    mat("Putzgelb", "#c7ab70", 0.92)
    mat("Fensterrot", "#4a1a1c", 0.45)
    mat("Scheibe", "#20252a", 0.1)
    mat("Klinkerlachs", "#c98a63", 0.88)
    mat("PutzHell", "#cdc6b0", 0.92)
    mat("Putzweiss", "#d8d4c8", 0.9)
    mat("Turmblech", "#777e81", 0.5, 0.25)
    mat("Fensterweiss", "#d2d0ca", 0.5)
    mat("Gusseisen", "#2f3438", 0.5, 0.3)
    mat("Schildschwarz", "#1c1c1d", 0.5)
    # eigene Töne, stadtteilbauten.gd kennt sie nicht und lässt sie, wie sie sind
    mat("SuedPutzrosa", "#c88f7b", 0.92)
    mat("SuedPutzbeige", "#cdb48c", 0.92)
    mat("SuedKlinker12", "#a5512f", 0.88)
    mat("SuedPutz67", "#d5d0c2", 0.92)
    mat("SuedBandrot", "#6e3a30", 0.9)
    mat("SuedKlinker16", "#a04f3e", 0.88)
    mat("SuedKlinker21", "#813c37", 0.88)
    mat("SuedFenstergruen", "#24342d", 0.5)
    mat("Ziegeldach", "#8f4a35", 0.85)


def viereck(s, stufen, m, kappe=False):
    """Übereinander gesetzte Rechtecke [(Breite, Tiefe, Höhe), ...]"""
    s.add(loft([rect(w, d, z) for w, d, z in stufen], m, cap0=stufen[0][2] > 2.0, cap1=kappe))       # Untersicht, wo etwas frei über einer Laterne steht


def knauf(s, z, hoch, r=0.13):
    """Stange mit Kugel auf der Spitze"""
    s.add(lathe([(0.05, z - 0.25), (0.045, z + hoch * 0.45), (r, z + hoch * 0.6), (r * 0.9, z + hoch * 0.72), (0.03, z + hoch * 0.8), (0.0, z + hoch)], 8, "Schiefergrat", cap0=False, cap1=False))


def achteck(s, prof, m, n=8):
    """prof = [(halbe Breite über die Flächen, Höhe)]: Ring mit n Ecken, eine Fläche nach vorn"""
    k = 1.0 / math.cos(math.pi / n)
    s.add(lathe([(w * k, z) for w, z in prof], n, m, cap0=prof[0][1] > 2.0))


def grate(s, prof, n, r=0.05):
    """Gratbleche auf den Kanten eines Achtecks oder Vierecks"""
    k = 1.0 / math.cos(math.pi / n)
    for i in range(n):
        a = math.pi / n + i * 2 * math.pi / n
        s.add(L.tube([(w * k * math.cos(a), w * k * math.sin(a), z) for w, z in prof], r, 4, "Schiefergrat", caps=False))


def giebeldreieck(s, breit, z, hoch, y0, y1, m):
    """Liegendes Prisma: Dreiecksgiebel mit Tiefe von y0 bis y1"""
    s.add(loft([[(-breit / 2, y, z), (breit / 2, y, z), (0, y, z + hoch)] for y in (y0, y1)], m))


@modell
def helm_zwiebel():
    """Bonhoefferplatz 16"""
    s = Soup()
    viereck(s, [(3.3, 3.3, UNTEN), (3.3, 3.3, 0.55)], "Schiefer")
    viereck(s, [(3.3, 3.3, 0.55), (3.75, 3.75, 0.72), (3.75, 3.75, 0.84), (2.3, 2.3, 0.9)], "Schiefergrat", True)
    p = [(0.98, 0.86), (0.92, 1.35), (1.22, 1.55), (1.44, 1.95), (1.5, 2.35), (1.4, 2.8), (1.15, 3.2), (0.78, 3.6), (0.44, 4.05), (0.22, 4.55), (0.12, 4.95)]
    achteck(s, p, "Schiefer")
    grate(s, p, 8, 0.035)
    knauf(s, 4.95, 0.85, 0.17)
    return s, 5.8


@modell
def helm_haube():
    """Bonhoefferplatz 13 und 15"""
    s = Soup()
    p = [(1.85, UNTEN), (1.85, 0.0), (1.78, 0.25), (1.72, 0.7), (1.62, 1.15), (1.4, 1.6), (1.05, 1.95), (0.78, 2.1)]
    achteck(s, p, "Schiefer")
    grate(s, p[1:], 8, 0.04)
    viereck(s, [(1.36, 1.36, 2.0), (1.5, 1.5, 2.65), (1.95, 1.95, 2.72), (1.95, 1.95, 2.8), (0.3, 0.3, 3.15)], "Schiefergrat", True)
    s.add(lathe([(0.17, 3.1), (0.13, 3.5), (0.24, 3.55), (0.2, 3.65), (0.1, 3.75), (0.0, 4.6)], 8, "Schiefergrat", cap1=False))
    return s, 4.6


@modell
def helm_spitz():
    """Bonhoefferplatz 11 und 12"""
    s = Soup()
    p = [(1.6, UNTEN), (1.6, 0.0), (1.42, 0.35), (0.09, 4.7)]
    achteck(s, p, "Schiefer", 4)
    grate(s, p[1:], 4, 0.045)
    knauf(s, 4.65, 1.1, 0.14)
    return s, 5.75


@modell
def helm_laterne():
    """Bonhoefferplatz 18 und 19: geschweifte Haube, darauf offene Laterne mit Obelisk"""
    s = Soup()
    viereck(s, [(4.3, 4.3, UNTEN), (4.3, 4.3, 0.95), (4.65, 4.65, 1.1), (4.65, 4.65, 1.2)], "Sandstein", True)
    p = [(2.3, 1.2), (2.2, 1.45), (1.98, 1.9), (1.6, 2.4), (1.12, 2.85), (0.78, 3.1)]
    achteck(s, p, "Schiefer", 4)
    grate(s, p, 4, 0.05)
    viereck(s, [(1.62, 1.62, 3.02), (1.62, 1.62, 3.28), (1.5, 1.5, 3.32)], "Schiefergrat", True)
    for x in (-0.6, 0.6):
        for y in (-0.6, 0.6):
            s.add(cbox(x, y, 3.3, 0.26, 0.26, 1.25, "Schiefergrat"))
    for i in range(4):                    # Bogen zwischen den Pfosten: zwei Zwickel und ein Sturz je Seite
        c, sn = round(math.cos(i * math.pi / 2)), round(math.sin(i * math.pi / 2))
        dreh = lambda q: (q[0] * c - q[1] * sn, q[0] * sn + q[1] * c, q[2])      # noqa: E731
        bogen = [(0.47 * math.cos(t * math.pi / 8), 4.02 + 0.42 * math.sin(t * math.pi / 8)) for t in range(9)]
        for a, b in zip(bogen, bogen[1:]):
            q = [(a[0], a[1]), (a[0], 4.56), (b[0], 4.56), (b[0], b[1])]
            s.add(loft([[dreh((x, y, z)) for x, z in q] for y in (0.55, 0.68)], "Schiefergrat"))
    viereck(s, [(1.5, 1.5, 4.54), (2.0, 2.0, 4.66), (2.0, 2.0, 4.76), (0.34, 0.34, 5.15)], "Schiefergrat", True)
    achteck(s, [(0.15, 5.1), (0.13, 5.25), (0.0, 6.7)], "Schiefergrat", 4)
    return s, 6.7


@modell
def helm_mansard():
    """Reisewitzer Straße 49, Ecke Bonhoefferplatz: steiler Stumpf mit Gauben nach zwei Seiten (vorn und rechts)"""
    s = Soup()
    p = [(2.45, UNTEN), (2.45, 0.0), (2.2, 0.3), (1.05, 3.9)]
    achteck(s, p, "Schiefer", 4)
    grate(s, p[1:], 4, 0.05)
    viereck(s, [(2.1, 2.1, 3.85), (2.35, 2.35, 3.95), (2.35, 2.35, 4.1), (1.9, 1.9, 4.16)], "Schiefergrat", True)
    knauf(s, 4.15, 0.75, 0.08)
    for seite in range(2):
        g = Soup()
        g.add(box(-0.95, 0.4, 0.15, 0.95, 2.42, 1.95, "Sandstein"))
        for x in (-0.42, 0.42):
            g.add(box(x - 0.33, 2.42, 0.5, x + 0.33, 2.44, 1.72, "Fensterrot"))
            for h0, h1 in ((0.56, 1.28), (1.34, 1.66)):
                for k in (-0.15, 0.15):
                    g.add(box(x + k - 0.12, 2.44, h0, x + k + 0.12, 2.45, h1, "Scheibe"))
        g.add(box(-1.08, 0.3, 1.95, 1.08, 2.55, 2.07, "Sandstein"))
        giebeldreieck(g, 2.16, 2.07, 0.52, 0.2, 2.5, "Sandstein")
        if seite:                         # nach rechts (+X) gedreht
            g.v = [L.V((q[1], -q[0], q[2])) for q in g.v]
        s.add(g)
    return s, 4.9


@modell
def giebel_trapez():
    """Reisewitzer Straße 63: geputzter Klinkergiebel mit gekappter Spitze und Rundfenster, Dach dahinter"""
    s = Soup()
    um = [(-2.1, 0.0), (2.1, 0.0), (2.1, 0.55), (0.75, 3.3), (-0.75, 3.3), (-2.1, 0.55)]
    s.add(loft([[(x, y, z if z else UNTEN) for x, z in um] for y in (-0.3, 0.0)], "Klinkergelb"))
    for a, b in ((um[2], um[3]), (um[5], um[4])):      # Abdeckplatten der Schrägen
        s.add(L.tube([(a[0], -0.13, a[1]), (b[0], -0.13, b[1])], 0.13, 4, "Sandstein"))
    s.add(box(-0.85, -0.45, 3.15, 0.85, 0.08, 3.75, "Klinkergelb"))
    s.add(box(-1.0, -0.55, 3.75, 1.0, 0.18, 3.95, "Sandstein"))
    ring = [(0.36 * math.cos(i * math.pi / 8), 0.36 * math.sin(i * math.pi / 8)) for i in range(16)]
    s.add(loft([[(x * k, y, 1.75 + z * k) for x, z in ring] for k, y in ((1.35, 0.0), (1.25, 0.07), (0.8, 0.07), (0.8, 0.02))], "Sandstein", cap0=False, cap1=False, orient=L.V((0, 1, 0))))
    s.add(loft([[(x * 0.82, y, 1.75 + z * 0.82) for x, z in ring] for y in (0.0, 0.03)], "Scheibe"))
    s.add(loft([[(-1.95, y, 0.35), (1.95, y, 0.35), (0.55, y, 3.2), (-0.55, y, 3.2)] for y in (-5.0, -0.3)], "Schiefer"))
    return s, 3.95


@modell
def giebel_zier():
    """Bonhoefferplatz 8: Neurenaissancegiebel mit Voluten über dem Eckrisalit"""
    s = Soup()
    s.add(box(-1.0, -0.35, UNTEN, 1.0, 0.05, 1.45, "Klinkerrot"))
    s.add(box(-1.35, -0.45, -0.02, 1.35, 0.15, 0.16, "Sandstein"))
    for x in (-0.95, 0.95):
        s.add(box(x - 0.14, -0.38, 0.16, x + 0.14, 0.1, 1.45, "Sandstein"))
    s.add(box(-1.2, -0.45, 1.45, 1.2, 0.16, 1.62, "Sandstein"))
    for k in (-1, 1):                     # Voluten: seitlich ausschwingende Wangen
        w = [(1.08, 0.16), (1.62, 0.16), (1.66, 0.4), (1.5, 0.62), (1.26, 0.74), (1.16, 1.0), (1.08, 1.4)]
        s.add(loft([[(k * x, y, z) for x, z in w] for y in (-0.3, 0.02)], "Sandstein"))
        w = [(0.5, 1.62), (1.0, 1.62), (0.98, 1.85), (0.74, 2.02), (0.6, 2.3), (0.5, 2.5)]
        s.add(loft([[(k * x, y, z) for x, z in w] for y in (-0.3, 0.02)], "Sandstein"))
    s.add(box(-0.52, -0.33, 1.62, 0.52, 0.06, 2.55, "Klinkerrot"))
    s.add(box(-0.68, -0.4, 2.55, 0.68, 0.14, 2.68, "Sandstein"))
    s.add(loft([[(0.6 * math.cos(i * math.pi / 8), y, 2.68 + 0.45 * math.sin(i * math.pi / 8)) for i in range(9)] for y in (-0.33, 0.08)], "Sandstein"))
    s.add(lathe([(0.14, 3.1), (0.1, 3.25), (0.19, 3.4), (0.12, 3.6), (0.0, 3.95)], 8, "Sandstein", cy=-0.12, cap1=False))
    s.add(box(-0.36, 0.05, 0.42, 0.36, 0.09, 1.3, "Fensterrot"))
    s.add(box(-0.29, 0.09, 0.49, 0.29, 0.1, 1.23, "Scheibe"))
    s.add(loft([[(-1.0, y, 0.0), (1.0, y, 0.0), (0, y, 2.2)] for y in (-3.2, -0.35)], "Schiefer"))
    return s, 3.95

def rundfenster(s, z, r, stoff="Sandstein"):
    """Steinring mit Scheibe auf der Fläche y = 0"""
    ring = [(r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8)) for i in range(16)]
    s.add(loft([[(x * k, y, z + q * k) for x, q in ring] for k, y in ((1.35, 0.0), (1.25, 0.07), (0.8, 0.07), (0.8, 0.02))], stoff, cap0=False, cap1=False, orient=L.V((0, 1, 0))))
    s.add(loft([[(x * 0.82, y, z + q * 0.82) for x, q in ring] for y in (0.0, 0.03)], "Scheibe"))


def eckring(a, c, z, weit=0.0):
    """Quadrat (halbe Seite a) mit einer Ecke nach vorn, die auf der Breite c gekappt ist; um weit nach außen versetzt"""
    a, c = a + weit, c + weit * 0.83
    r = a * math.sqrt(2)
    return [(c / 2, r - c / 2, z), (-c / 2, r - c / 2, z), (-r, 0, z), (0, -r, z), (r, 0, z)]


def versetzt(s, g, y, breit=1.0):
    """Bauteil g mit Vorderseite y = 0 an die Stelle y schieben"""
    g.v = [L.V((q[0] * breit, q[1] + y, q[2])) for q in g.v]
    s.add(g)


@modell
def helm_walm():
    """Reisewitzer Straße 66, Ecke Frankenbergstraße: steiles Walmdach über der gekappten Ecke, gelber Klinkergiebel mit gestutzter Spitze"""
    s, a, c = Soup(), 3.0, 2.55
    s.add(loft([eckring(a, c, UNTEN, -0.4), eckring(a, c, -0.02, -0.4), eckring(a, c, 0.0, 0.08), eckring(a, c, 0.05, 0.16), eckring(a, c, 0.2, 0.32), eckring(a, c, 0.3, 0.34)], "Sandstein", cap0=False, cap1=True))
    p = [eckring(a, c, 0.3, 0.3), eckring(a - 0.35, c * 0.88, 0.95), eckring(0.62, 0.5, 5.25)]
    s.add(loft(p, "Schiefer", cap0=False, cap1=False))
    for i in range(5):
        s.add(L.tube([r[i] for r in p], 0.05, 4, "Schiefergrat", caps=False))
    s.add(loft([eckring(0.62, 0.5, 5.2, 0.1), eckring(0.62, 0.5, 5.36, 0.12), eckring(0.3, 0.2, 5.55)], "Schiefergrat", cap0=False, cap1=True))
    s.add(L.tube([(0, 0, 5.4), (0, 0, 7.3)], 0.025, 4, "Schiefergrat"))
    g, um = Soup(), [(-1.2, 0.2), (1.2, 0.2), (1.2, 0.75), (0.38, 2.15), (-0.38, 2.15), (-1.2, 0.75)]
    g.add(loft([[(x, y, z) for x, z in um] for y in (-0.32, 0.0)], "Klinkergelb"))
    for i, j in ((2, 3), (4, 5), (3, 4)):
        g.add(L.tube([(um[i][0], -0.13, um[i][1]), (um[j][0], -0.13, um[j][1])], 0.13, 4, "Sandstein"))
    for x in (-1.06, 1.06):               # rote Eckquader
        g.add(box(x - 0.16, -0.3, 0.3, x + 0.16, 0.025, 0.72, "Klinkerrot"))
    rundfenster(g, 1.15, 0.24)
    g.add(loft([[(-1.1, y, 0.3), (1.1, y, 0.3), (0.3, y, 2.1), (-0.3, y, 2.1)] for y in (-2.4, -0.3)], "Schiefer"))
    versetzt(s, g, a * math.sqrt(2) - c / 2 + 0.12)
    return s, 5.55


@modell
def helm_walm_rot():
    """Reisewitzer Straße 65, Ecke Frankenbergstraße: Walmdach mit First längs der gekappten Ecke, roter Klinkergiebel mit rundem Abschluss"""
    s = Soup()
    um = [(1.5, 2.45), (-1.5, 2.45), (-4.05, -0.1), (-2.2, -2.4), (2.2, -2.4), (4.05, -0.1)]
    ring = lambda k, z: [(x * k, y * k, z) for x, y in um]      # noqa: E731
    s.add(loft([ring(0.88, UNTEN), ring(0.88, 0.1)], "Sandstein", cap0=False, cap1=True))      # das Dach sitzt ohne eigenes Gesims auf dem des Hauses
    first = [(1.75, 0.02, 3.75), (-1.75, 0.02, 3.75), (-1.78, 0.0, 3.75), (-1.75, -0.02, 3.75), (1.75, -0.02, 3.75), (1.78, 0.0, 3.75)]
    p = [ring(1.05, -0.02), ring(0.94, 0.5), first]
    s.add(loft(p, "Schiefer", cap0=True, cap1=True))
    for i in (0, 1, 2, 5):
        s.add(L.tube([r[i] for r in p], 0.05, 4, "Schiefergrat", caps=False))
    s.add(L.tube([(-1.8, 0, 3.78), (1.8, 0, 3.78)], 0.08, 5, "Schiefergrat"))
    g = Soup()
    bogen = [(0.98 * math.cos(i * math.pi / 10), 1.25 + 0.72 * math.sin(i * math.pi / 10)) for i in range(11)]
    g.add(loft([[(x, y, z) for x, z in [(-1.3, -0.05), (1.3, -0.05), (1.3, 0.85), (0.98, 0.95)] + bogen + [(-0.98, 0.95), (-1.3, 0.85)]] for y in (-0.35, 0.0)], "Klinkerrot"))
    g.add(L.tube([(x, -0.15, z) for x, z in [(1.0, 0.95)] + bogen + [(-1.0, 0.95)]], 0.13, 4, "Sandstein"))
    for x in (-1.2, 1.2):
        g.add(box(x - 0.24, -0.4, 0.85, x + 0.24, 0.08, 0.98, "Sandstein"))
    for x0, z0, x1, z1 in ((-0.62, 1.12, -0.3, 1.28), (0.3, 1.12, 0.62, 1.28), (-0.08, 0.5, 0.08, 0.9), (-0.08, 1.5, 0.08, 1.85)):
        g.add(box(x0, -0.1, z0, x1, 0.05, z1, "Sandstein"))
    rundfenster(g, 1.2, 0.23)
    g.add(loft([[(-1.0, y, 0.1), (1.0, y, 0.1), (0.75, y, 1.6), (0, y, 1.9), (-0.75, y, 1.6)] for y in (-2.3, -0.33)], "Schiefer"))
    versetzt(s, g, 2.62)
    return s, 3.8


@modell
def turm_kuppel():
    """Tharandter Straße 55: geputzter Dachaufbau über dem Seitenrisalit, zwei Bogenfenster, Steinbogen mit Kartusche, Schieferkuppel"""
    s, b, t = Soup(), 1.85, 2.7
    s.add(box(-b, -t, UNTEN, b, -0.12, 0.0, "Putzgelb"))
    s.add(box(-b, -t, 0.0, b, 0.0, 2.35, "Putzgelb"))
    s.add(box(-b - 0.12, -t, -0.02, b + 0.12, 0.14, 0.14, "Sandstein"))
    for x in (-b + 0.2, b - 0.2):         # Lisenen
        s.add(box(x - 0.2, -0.3, 0.14, x + 0.2, 0.07, 2.2, "Sandstein"))
    for x in (-0.42, 0.42):
        q = [(x - 0.34, 0.5), (x + 0.34, 0.5)] + [(x + 0.34 * math.cos(i * math.pi / 8), 1.75 + 0.34 * math.sin(i * math.pi / 8)) for i in range(9)]
        gross = [(x + (u - x) * 1.28, 1.2 + (z - 1.2) * 1.09) for u, z in q]
        s.add(loft([[(u, y, z) for u, z in gross] for y in (-0.05, 0.05)], "Sandstein"))
        s.add(loft([[(u, y, z) for u, z in q] for y in (0.0, 0.06)], "Fensterrot"))
        s.add(loft([[(x + (u - x) * 0.8, y, 1.2 + (z - 1.2) * 0.9) for u, z in q] for y in (0.0, 0.07)], "Scheibe"))
    # Gebälk: seitlich gerade, in der Mitte als Bogen hochgezogen
    bogen = [(1.15 * math.cos(i * math.pi / 10), 2.35 + 0.72 * math.sin(i * math.pi / 10)) for i in range(11)]
    s.add(loft([[(x, y, z) for x, z in bogen] for y in (-0.6, 0.1)], "Sandstein"))
    s.add(L.tube([(x * 1.06, 0.08, z + 0.04) for x, z in bogen], 0.15, 4, "Sandstein"))
    for k in (-1, 1):
        s.add(box(min(k * 1.1, k * (b + 0.25)), -t, 2.3, max(k * 1.1, k * (b + 0.25)), 0.28, 2.5, "Sandstein"))
    scheibe = [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)]
    s.add(loft([[(x * r * 1.5, y, 2.68 + z * r) for x, z in scheibe] for r, y in ((0.26, 0.08), (0.26, 0.15), (0.18, 0.19))], "Sandstein", cap0=False))
    k = [(b + 0.2, 2.5), (b + 0.12, 2.75), (b - 0.12, 3.1), (b - 0.55, 3.42), (b - 1.1, 3.62), (0.12, 3.7)]
    s.add(loft([[(w, 0.2 - (z - 2.5) * 0.95, z), (-w, 0.2 - (z - 2.5) * 0.95, z), (-w, -t - 0.6, z), (w, -t - 0.6, z)] for w, z in k], "Schiefer", cap0=True, cap1=True))
    return s, 3.7


def bogenfenster(s, x, y, z, breit, hoch, rahmen="Fensterrot", stein=None):
    """Rundbogenfenster in der Ebene y: Mitte x, Sohlbank z, Scheitel z + hoch"""
    r = breit / 2
    q = [(x - r, z), (x + r, z)] + [(x + r * math.cos(i * math.pi / 8), z + hoch - r + r * math.sin(i * math.pi / 8)) for i in range(9)]
    m = z + hoch / 2
    for k, h, vor, stoff in ((1.4, 1.14, 0.05, stein), (1.0, 1.0, 0.07, rahmen), (0.78, 0.88, 0.08, "Scheibe")):
        if stoff:
            s.add(loft([[(x + (u - x) * k, yy, m + (v - m) * h) for u, v in q] for yy in (y - 0.12, y + vor)], stoff))


def fenster(s, x, y, z, breit, hoch, rahmen="Fensterrot", stein="Sandstein"):
    """Rechteckfenster mit Steingewände in der Ebene y"""
    r = breit / 2
    if stein:
        s.add(box(x - r - 0.16, y - 0.12, z - 0.2, x + r + 0.16, y + 0.06, z + hoch + 0.18, stein))
    s.add(box(x - r, y - 0.1, z, x + r, y + 0.08, z + hoch, rahmen))
    for k in (-1, 1):
        s.add(box(x + k * r * 0.5 - r * 0.4, y - 0.1, z + 0.08, x + k * r * 0.5 + r * 0.4, y + 0.09, z + hoch * 0.68, "Scheibe"))
    s.add(box(x - r * 0.9, y - 0.1, z + hoch * 0.74, x + r * 0.9, y + 0.09, z + hoch - 0.07, "Scheibe"))


def gedreht(s, g, grad):
    """Bauteil g um die Hochachse gedreht anfügen"""
    c, q = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    g.v = [L.V((v[0] * c - v[1] * q, v[0] * q + v[1] * c, v[2])) for v in g.v]
    s.add(g)


@modell
def helm_glocke():
    """Tharandter Straße 77, Ecke Altplauen: Schieferturm mit Fensterkranz, Glockendach, Laterne und heller Zwiebel"""
    s = Soup()
    achteck(s, [(2.35, UNTEN), (2.35, 0.12), (2.12, 0.2), (2.0, 1.95), (2.42, 2.02), (2.42, 2.14)], "Schiefer")
    for i in range(-2, 3):
        g = Soup()
        bogenfenster(g, 0, 2.04, 0.62, 0.74, 1.12, "Fensterweiss")
        gedreht(s, g, i * 45)
    p = [(2.42, 2.14), (2.16, 2.55), (2.0, 3.1), (1.8, 3.8), (1.48, 4.6), (1.16, 5.3), (1.0, 5.75)]
    achteck(s, p, "Schiefer")
    grate(s, p, 8, 0.035)
    achteck(s, [(1.0, 5.7), (1.26, 5.78), (1.26, 5.92), (0.92, 5.98), (0.88, 7.65), (1.14, 7.75), (1.14, 7.9), (0.86, 7.96)], "Schiefergrat")
    for i in range(8):
        g = Soup()
        g.add(box(-0.17, 0.8, 6.3, 0.17, 0.925, 7.35, "Scheibe"))
        gedreht(s, g, i * 45)
    achteck(s, [(0.84, 7.94), (1.0, 8.3), (1.02, 8.65), (0.86, 9.15), (0.54, 9.6), (0.26, 9.95), (0.12, 10.35)], "Putzweiss", 12)
    knauf(s, 10.3, 1.5, 0.15)
    return s, 11.8


@modell
def helm_glocke_schlank():
    """Haus neben Tharandter Straße 79: schlanker Schieferturm mit eingezogenem Hals, Glockendach, Laterne und Zwiebel"""
    s = Soup()
    achteck(s, [(2.3, UNTEN), (2.3, 0.05), (1.95, 0.4), (1.72, 0.85), (1.66, 1.05), (1.98, 2.3), (2.16, 2.38), (2.16, 2.48)], "Schiefer")
    p = [(2.12, 2.48), (1.98, 3.0), (1.78, 3.6), (1.42, 4.25), (1.02, 4.8), (0.8, 5.2)]
    achteck(s, p, "Schiefer")
    grate(s, p, 8, 0.035)
    achteck(s, [(0.8, 5.15), (1.02, 5.25), (1.02, 5.37), (0.74, 5.42), (0.72, 6.75), (0.94, 6.85), (0.94, 6.98), (0.68, 7.02)], "Schiefergrat")
    for i in range(8):
        g = Soup()
        g.add(box(-0.13, 0.62, 5.7, 0.13, 0.755, 6.5, "Schildschwarz"))
        gedreht(s, g, i * 45)
    achteck(s, [(0.66, 7.0), (0.8, 7.3), (0.82, 7.6), (0.68, 8.05), (0.42, 8.45), (0.2, 8.85), (0.09, 9.3)], "Turmblech", 12)
    knauf(s, 9.25, 1.9, 0.17)
    return s, 11.1


@modell
def helm_offen():
    """Tharandter Straße 12: geschweifte Schieferkappe über der Eckachse, darauf offene Laterne mit Rundkuppel"""
    s = Soup()
    p = [(1.78, UNTEN), (1.78, 0.1), (1.62, 0.4), (1.3, 0.7), (1.02, 0.95)]
    achteck(s, p, "Schiefer", 4)
    grate(s, p[1:], 4, 0.05)
    achteck(s, [(0.98, 0.9), (0.98, 1.1), (0.88, 1.16), (0.6, 1.2)], "Schiefergrat")
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        s.add(lathe([(0.1, 1.15), (0.08, 1.35), (0.075, 2.7), (0.11, 2.85)], 6, "Schiefergrat", cx=0.76 * math.cos(a), cy=0.76 * math.sin(a), cap0=False, cap1=False))
    achteck(s, [(0.6, 2.8), (0.92, 2.84), (1.02, 2.98), (1.02, 3.08), (0.86, 3.14)], "Schiefergrat")
    achteck(s, [(0.86, 3.1), (0.92, 3.4), (0.84, 3.8), (0.6, 4.15), (0.28, 4.36), (0.1, 4.5)], "Turmblech", 12)
    knauf(s, 4.45, 1.25, 0.12)
    return s, 5.7


@modell
def helm_stumpf():
    """Bonhoefferplatz 20: steiler Dachstumpf über dem Seitenrisalit, Attika mit Gebälk, Plattform und Spitze"""
    s = Soup()
    viereck(s, [(2.9, 2.5, UNTEN), (2.9, 2.5, 0.95), (3.1, 2.7, 1.0), (3.45, 3.05, 1.2), (3.45, 3.05, 1.32)], "Schiefergrat", True)
    s.add(box(-1.1, 1.2, 0.25, 1.1, 1.3, 0.8, "Schiefer"))
    p = [(3.2, 2.8, 1.3), (2.75, 2.35, 1.95), (2.3, 1.9, 2.75), (1.95, 1.55, 3.6)]
    viereck(s, p, "Schiefer")
    for a in (-1, 1):
        for b in (-1, 1):
            s.add(L.tube([(a * w / 2, b * d / 2, z) for w, d, z in p], 0.05, 4, "Schiefergrat", caps=False))
    viereck(s, [(1.95, 1.55, 3.55), (2.35, 1.95, 3.68), (2.35, 1.95, 3.82), (0.6, 0.55, 4.05), (0.4, 0.38, 4.35)], "Schiefergrat", True)
    achteck(s, [(0.15, 4.3), (0.12, 4.9), (0.05, 5.9), (0.0, 6.1)], "Schiefergrat", 4)
    return s, 6.1


@modell
def helm_achteck():
    """Bonhoefferplatz 21: achteckiges Dachgeschoss aus lachsfarbenem Klinker über der gekappten Ecke, Zeltdach mit offener Laterne"""
    s = Soup()
    achteck(s, [(2.95, UNTEN), (2.95, 2.35)], "Klinkerlachs")
    achteck(s, [(2.98, 2.35), (2.98, 2.62), (3.45, 2.72)], "Klinkerrot")
    achteck(s, [(3.45, 2.7), (3.52, 2.74), (3.52, 2.88), (0.72, 3.5)], "Turmblech")
    for i in range(-2, 3):
        g = Soup()
        fenster(g, 0, 2.95, 0.72, 0.95, 1.35, "Gusseisen")
        gedreht(s, g, i * 45)
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        s.add(cbox(0.56 * math.cos(a), 0.56 * math.sin(a), 3.4, 0.13, 0.13, 1.15, "Schiefergrat"))
    achteck(s, [(0.5, 4.45), (0.84, 4.52), (0.84, 4.64), (0.55, 4.95), (0.32, 5.45), (0.14, 6.0), (0.1, 6.15)], "Turmblech")
    knauf(s, 6.1, 1.1, 0.12)
    return s, 7.2


@modell
def helm_glockenstuhl():
    """Bonhoefferplatz 24: hoher Schieferstumpf mit kleinem Glockenstuhl über der Eckachse, Fuß auf der Traufe des vierten Geschosses"""
    s = Soup()
    viereck(s, [(3.2, 3.2, UNTEN), (3.55, 3.55, 0.0), (3.95, 3.95, 0.18), (3.95, 3.95, 0.32), (3.4, 3.4, 0.38)], "Sandstein", True)
    p = [(1.72, 0.35), (1.42, 1.0), (1.12, 2.0), (0.86, 3.0), (0.64, 4.0)]
    achteck(s, p, "Schiefer", 4)
    grate(s, p, 4, 0.05)
    viereck(s, [(1.3, 1.3, 3.95), (1.7, 1.7, 4.06), (1.7, 1.7, 4.18), (1.2, 1.2, 4.22)], "Schiefergrat", True)
    for x in (-0.46, 0.46):
        for y in (-0.46, 0.46):
            s.add(cbox(x, y, 4.2, 0.2, 0.2, 0.95, "Schiefergrat"))
    viereck(s, [(1.14, 1.14, 5.0), (1.5, 1.5, 5.18), (1.5, 1.5, 5.28), (0.5, 0.5, 5.6), (0.2, 0.2, 5.9)], "Schiefergrat", True)
    knauf(s, 5.85, 1.9, 0.14)
    return s, 7.7


@modell
def turm_eck():
    """Würzburger Straße 2: Dachgeschoss des Eckerkers in Putz mit geschweifter Schieferhaube"""
    s = Soup()
    achteck(s, [(1.95, UNTEN), (1.95, 2.95)], "PutzHell")
    achteck(s, [(1.98, -0.02), (2.08, 0.04), (2.08, 0.18), (1.96, 0.2)], "Sandstein")
    for i in (-1, 0, 1):
        g = Soup()
        fenster(g, 0, 1.95, 0.85, 0.95, 1.55)
        gedreht(s, g, i * 45)
    achteck(s, [(1.96, 2.9), (2.3, 3.02), (2.36, 3.14)], "Putzweiss")
    p = [(2.36, 3.12), (2.0, 3.3), (1.55, 3.7), (1.05, 4.3), (0.6, 4.75), (0.12, 5.0)]
    achteck(s, p, "Schiefer")
    grate(s, p, 8, 0.03)
    knauf(s, 4.95, 1.9, 0.17)
    return s, 6.8


@modell
def giebel_schule():
    """Clara-Zetkin-Straße 20: Klinkergiebel des Mittelrisalits mit Uhr, Glockennische, Sandsteinbändern und Eckaufsätzen"""
    s, t = Soup(), -0.45
    um = [(3.65, 0.0), (3.3, 0.9), (2.5, 2.2), (1.85, 3.6), (1.45, 5.0)]
    s.add(loft([[(x, y, z) for x, z in [(-3.65, UNTEN), (3.65, UNTEN)] + um + [(-a, b) for a, b in reversed(um)]] for y in (t, 0.0)], "Klinkerrot"))
    for k in (-1, 1):                     # Abdeckung der Schrägen
        s.add(L.tube([(k * x, -0.2, z + 0.06) for x, z in um], 0.17, 4, "Sandstein"))
        s.add(box(k * 3.62 - 0.26, -0.5, -0.05, k * 3.62 + 0.26, 0.12, 0.75, "Sandstein"))
        s.add(lathe([(0.2, 0.75), (0.13, 1.0), (0.17, 1.15), (0.06, 1.7), (0.0, 1.95)], 8, "Sandstein", cx=k * 3.62, cy=-0.18, cap1=False))
        fenster(s, k * 1.95, 0.0, 0.95, 0.42, 1.0)
    s.add(box(-3.9, -0.5, -0.32, 3.9, 0.2, 0.0, "Sandstein"))
    s.add(box(-1.15, t, 5.0, 1.15, 0.05, 7.2, "Klinkerrot"))
    for z, w in ((5.0, 1.62), (7.2, 1.45)):
        s.add(box(-w, -0.52, z, w, 0.18, z + 0.2, "Sandstein"))
    for z in (2.15, 3.55, 6.05):
        s.add(box(-(2.45 if z < 3 else 1.8 if z < 5 else 1.17), -0.1, z, (2.45 if z < 3 else 1.8 if z < 5 else 1.17), 0.07, z + 0.12, "Sandstein"))
    oben = [(0.95, 7.4), (0.92, 7.75), (0.62, 8.25), (0.4, 8.85), (0.3, 9.2)]
    s.add(loft([[(x, y, z) for x, z in oben + [(-a, b) for a, b in reversed(oben)]] for y in (-0.4, 0.04)], "Klinkerrot"))
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.18, z + 0.03) for x, z in oben], 0.1, 4, "Sandstein"))
    s.add(box(-0.42, -0.42, 9.18, 0.42, 0.12, 9.34, "Sandstein"))
    s.add(lathe([(0.16, 9.34), (0.1, 9.6), (0.2, 9.85), (0.1, 10.1), (0.03, 10.4), (0.0, 11.2)], 8, "Sandstein", cy=-0.16, cap1=False))
    # Glockennische zwischen den oberen Bändern
    s.add(box(-0.42, -0.1, 3.95, 0.42, 0.06, 5.0, "Sandstein"))
    s.add(box(-0.28, -0.1, 4.05, 0.28, 0.075, 4.95, "Schildschwarz"))
    # Uhr: Steinrahmen mit Dreiecksgiebel, helles Blatt, zwölf Striche, Zeiger auf zehn nach zehn
    s.add(box(-0.86, -0.1, 0.95, 0.86, 0.09, 2.7, "Sandstein"))
    s.add(loft([[(-0.98, y, 2.7), (0.98, y, 2.7), (0, y, 3.25)] for y in (-0.1, 0.12)], "Sandstein"))
    s.add(loft([[(0.7 * math.cos(i * math.pi / 16), y, 1.82 + 0.7 * math.sin(i * math.pi / 16)) for i in range(32)] for y in (0.0, 0.11)], "Fensterweiss"))
    for i in range(12):
        a = i * math.pi / 6
        s.add(L.tube([(r * math.sin(a), 0.115, 1.82 + r * math.cos(a)) for r in (0.52, 0.64)], 0.022, 4, "Schildschwarz"))
    for grad, r in ((-55, 0.38), (60, 0.56)):
        a = -math.radians(grad)
        s.add(L.tube([(0, 0.125, 1.82), (r * math.sin(a), 0.125, 1.82 + r * math.cos(a))], 0.028, 4, "Schildschwarz"))
    # Dach hinter dem Giebel, läuft in das Mansarddach des Mittelbaus
    s.add(loft([[(-3.4, y, UNTEN), (3.4, y, UNTEN), (0, y, 5.9)] for y in (-5.2, t)], "Schiefer"))
    return s, 11.2


@modell
def helm_tempel():
    """Bünaustraße 2: achteckiger Aufsatz aus Zinkblech mit Pilastern und Bogenfenstern, geschweifte Haube, lange Spitze"""
    s = Soup()
    achteck(s, [(1.95, UNTEN), (1.95, 0.9), (2.12, 1.0), (2.12, 1.14), (1.72, 1.2), (1.72, 3.7), (1.86, 3.8), (2.2, 3.98), (2.2, 4.12)], "Turmblech")
    for i in range(8):
        g = Soup()
        bogenfenster(g, 0, 1.72, 1.5, 0.86, 1.95, "Turmblech")
        gedreht(s, g, i * 45)
        a = math.pi / 8 + i * math.pi / 4
        s.add(lathe([(0.14, 1.18), (0.12, 1.4), (0.11, 3.5), (0.17, 3.72)], 8, "Turmblech", cx=1.86 * math.cos(a), cy=1.86 * math.sin(a), cap0=False, cap1=False))
    p = [(2.2, 4.12), (2.1, 4.35), (1.95, 4.8), (1.68, 5.35), (1.2, 5.9), (0.72, 6.35), (0.42, 6.85), (0.24, 7.5), (0.14, 8.2)]
    achteck(s, p, "Turmblech")
    grate(s, p, 8, 0.035)
    knauf(s, 8.1, 2.3, 0.18)
    return s, 10.4


def aufbau(s, breit, hoch, tief, m, fenster_x, fw=0.95, fh=1.7, sohle=0.75, rahmen="Fensterrot", ecken=True):
    """Gemauertes Risalitgeschoss vor der Mansarde: Vorderseite y = 0, Fuß z = 0 auf dem Hauptgesims, oben Steingesims, dahinter Schieferdach"""
    b = breit / 2
    s.add(box(-b, -tief, 0.0, b, 0.03, hoch, m))
    if ecken:
        for k in (-1, 1):
            s.add(box(k * (b - 0.24) - 0.24, -0.3, 0.0, k * (b - 0.24) + 0.24, 0.09, hoch, "Sandstein"))
    s.add(box(-b, -0.1, sohle - 0.32, b, 0.08, sohle - 0.2, "Sandstein"))
    for x in fenster_x:
        fenster(s, x, 0.03, sohle, fw, fh, rahmen)
    s.add(box(-b - 0.12, -tief, hoch, b + 0.12, 0.16, hoch + 0.12, "Sandstein"))
    s.add(box(-b - 0.24, -tief, hoch + 0.12, b + 0.24, 0.3, hoch + 0.28, "Sandstein"))


@modell
def giebel_36():
    """Tharandter Straße 36: geputztes Risalitgeschoss mit zwei Fenstern, Dreiecksgiebel und Aufsätzen"""
    s = Soup()
    aufbau(s, 6.3, 2.95, 2.4, "SuedPutzbeige", (-1.15, 1.15), rahmen="Fensterweiss")
    z = 3.23
    s.add(loft([[(-2.95, y, z), (2.95, y, z), (0, y, z + 1.45)] for y in (-0.5, 0.02)], "SuedPutzbeige"))
    for k in (-1, 1):                     # schräge Gesimse
        s.add(loft([[(k * 3.4, y, z), (k * 3.0, y, z), (0, y, z + 1.47), (0, y, z + 1.72)] for y in (-0.55, 0.3)], "Sandstein"))
        s.add(lathe([(0.2, z + 0.1), (0.16, z + 0.3), (0.3, z + 0.55), (0.22, z + 0.8), (0.0, z + 1.0)], 8, "Sandstein", cx=k * 3.05, cy=-0.05, cap1=False))
    s.add(loft([[(-1.0, y, z + 0.25), (1.0, y, z + 0.25), (0, y, z + 0.85)] for y in (0.0, 0.07)], "Sandstein"))
    s.add(lathe([(0.2, z + 1.55), (0.14, z + 1.8), (0.24, z + 2.0), (0.1, z + 2.3), (0.0, z + 2.6)], 8, "Sandstein", cy=-0.1, cap1=False))
    s.add(loft([[(-3.3, y, z - 0.1), (3.3, y, z - 0.1), (0, y, z + 1.55)] for y in (-6.2, -0.5)], "Schiefer"))
    return s, z + 2.6


@modell
def attika_36():
    """Tharandter Straße 36, Südseite: Attikageschoss über dem Risalit mit drei Fenstern, Eckpfeilern und Aufsätzen"""
    s = Soup()
    aufbau(s, 6.1, 2.95, 2.4, "SuedPutzbeige", (-1.7, 0.0, 1.7), rahmen="Fensterweiss")
    for k in (-1, 1):
        s.add(box(k * 2.8 - 0.28, -0.4, 0.0, k * 2.8 + 0.28, 0.1, 2.95, "Putzweiss"))
        s.add(lathe([(0.2, 3.2), (0.16, 3.35), (0.27, 3.55), (0.2, 3.75), (0.0, 3.9)], 8, "Sandstein", cx=k * 2.8, cy=-0.1, cap1=False))
    return s, 3.9


@modell
def gaube_36():
    """Tharandter Straße 36: Gaube mit Sandsteinrahmen und flachem Schieferdach über einer Achse"""
    s = Soup()
    s.add(box(-0.62, -1.6, 0.0, 0.62, -0.12, 2.1, "Schiefer"))
    s.add(box(-0.62, -0.2, 0.0, 0.62, -0.08, 2.1, "Sandstein"))
    for k in (-1, 1):
        s.add(box(k * 0.53 - 0.12, -0.2, 0.0, k * 0.53 + 0.12, 0.0, 1.98, "Sandstein"))
    fenster(s, 0, -0.08, 0.35, 0.78, 1.45, "Fensterweiss", None)
    s.add(box(-0.78, -0.35, 2.1, 0.78, 0.1, 2.26, "Sandstein"))
    s.add(loft([[(-0.8, -1.9, 2.26), (0.8, -1.9, 2.26), (0.8, 0.12, 2.26), (-0.8, 0.12, 2.26)], [(-0.5, -1.9, 2.5), (0.5, -1.9, 2.5), (0.5, -0.25, 2.5), (-0.5, -0.25, 2.5)]], "Schiefer"))
    return s, 2.5


@modell
def helm_36():
    """Tharandter Straße 36: kleiner geschweifter Spitzhelm hinter der Mansarde, Kugel und Stange. Maße aus dem Foto, Lage aus DOM1"""
    s = Soup()
    p = [(0.85, UNTEN), (0.85, -0.15), (0.6, 0.25), (0.42, 0.75), (0.26, 1.35), (0.13, 1.95), (0.07, 2.35)]
    achteck(s, p, "Schiefer")
    grate(s, p[1:], 8, 0.02)
    knauf(s, 2.3, 1.5, 0.17)
    return s, 3.8


def gelaender(s, x0, x1, y, z, hoch=0.92):
    """Eisengeländer in der Ebene y zwischen zwei Pfeilern"""
    for h in (0.08, hoch):
        s.add(box(x0, y - 0.02, z + h, x1, y + 0.02, z + h + 0.045, "Gusseisen"))
    n = max(2, round((x1 - x0) / 0.13))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        s.add(box(x - 0.011, y - 0.011, z + 0.1, x + 0.011, y + 0.011, z + hoch, "Gusseisen"))


@modell
def loggia_11():
    """Bonhoefferplatz 11: Mittelachse mit drei offenen Loggien zwischen Sandsteinpfeilern auf Konsolen, Dreiecksgiebel über der Traufe.
    Ursprung Wandmitte in Höhe des Bezugs (15,77 m), Geschosse des Spiels bei Traufe 14,15 m"""
    s, st, fb = Soup(), "Sandstein", (4.06, 7.17, 10.28, 13.40)
    for k in (-1, 1):
        prof = [(0.08, -1.05), (0.22, -0.95), (0.3, -0.7), (0.62, -0.5), (0.95, -0.35), (1.0, 0.0)]
        s.add(loft([[(k * 1.1 - 0.2, -0.05, fb[0] - 0.5 + z), (k * 1.1 + 0.2, -0.05, fb[0] - 0.5 + z), (k * 1.1 + 0.2, d, fb[0] - 0.5 + z), (k * 1.1 - 0.2, d, fb[0] - 0.5 + z)] for d, z in prof], st, cap0=True, cap1=False))
        for i in range(3):
            s.add(box(k * 1.1 - 0.26, -0.05, fb[i], k * 1.1 + 0.26, 1.0, fb[i] + 0.95, st))
            s.add(box(k * 1.1 - 0.3, -0.05, fb[i] + 0.95, k * 1.1 + 0.3, 1.04, fb[i] + 1.05, st))
            s.add(box(k * 1.1 - 0.21, -0.05, fb[i] + 1.05, k * 1.1 + 0.21, 0.95, fb[i + 1] - 0.72, st))
            s.add(box(k * 1.1 - 0.29, -0.05, fb[i + 1] - 0.72, k * 1.1 + 0.29, 1.03, fb[i + 1] - 0.55, st))
    for i in range(4):
        s.add(box(-1.34, -0.05, fb[i] - 0.55, 1.34, 0.98, fb[i] - 0.2, st))
        s.add(box(-1.5, -0.05, fb[i] - 0.2, 1.5, 1.14, fb[i] if i < 3 else fb[i] - 0.05, st))
        if i < 3:
            gelaender(s, -0.84, 0.84, 0.88, fb[i])
            s.add(box(-0.5, -0.05, fb[i] + 0.02, 0.5, 0.07, fb[i] + 0.72, "Fensterrot"))
    z = fb[3] - 0.05
    s.add(loft([[(-1.3, y, z), (1.3, y, z), (0, y, z + 0.95)] for y in (-0.4, 0.95)], st))
    for k in (-1, 1):
        s.add(loft([[(k * 1.62, y, z), (k * 1.38, y, z), (0, y, z + 1.0), (0, y, z + 1.17)] for y in (-0.4, 1.16)], st))
    s.add(loft([[(-1.5, y, z + 0.1), (1.5, y, z + 0.1), (0, y, z + 1.2)] for y in (-3.0, -0.4)], "Schiefer"))
    return s, z + 1.2


@modell
def eck_eb10():
    """Ebertplatz 10: durchlaufende rotbraune Bänder über und unter den Fenstern aller fünf Geschosse, nur Straßenseite.
    Ursprung (-1778.5, 889.6), Höhe 20,0 m über Null (Bezug des Hauses 7,97 m). Geschosse laut Vorgabe: Fußboden 1,2 m, Höhe 3,14 m, Fenster 0,9 bis 2,28 m"""
    s = Soup()
    p = lokal(-1778.5, 889.6, ((-1776.84, 901.45), (-1776.68, 895.88), (-1777.71, 894.77), (-1780.24, 894.72), (-1780.14, 891.21), (-1780.94, 890.81), (-1780.86, 888.0),
                               (-1780.05, 887.67), (-1779.92, 884.18), (-1777.41, 884.23), (-1776.3, 883.17), (-1776.14, 877.78)))
    hoehen = [7.97 - 20.0 + z for z in [1.2 + 3.14 * i + h for i in range(5) for h in (0.74, 2.33)] + [16.95]]
    for a, b in zip(p, p[1:]):
        lang, g = math.dist(a, b), Soup()
        for z in hoehen:
            g.add(box(-lang / 2 - 0.02, -0.05, z, lang / 2 + 0.02, 0.05, z + 0.13, "SuedBandrot"))
        an_wand(s, g, a, b)
    return s, 5.05


@modell
def giebel_loggia():
    """Bonhoefferplatz 16 und 21, roter Seitenrisalit: Dreiecksgiebel aus Sandstein auf der Traufe mit Kugel"""
    s = Soup()
    s.add(box(-1.45, -0.5, 0.0, 1.45, 0.4, 0.16, "Sandstein"))
    s.add(loft([[(-1.25, y, 0.16), (1.25, y, 0.16), (0, y, 0.95)] for y in (-0.5, 0.24)], "Sandstein"))
    for k in (-1, 1):
        s.add(loft([[(k * 1.55, y, 0.16), (k * 1.3, y, 0.16), (0, y, 1.0), (0, y, 1.18)] for y in (-0.5, 0.44)], "Sandstein"))
    s.add(loft([[(-1.45, y, 0.1), (1.45, y, 0.1), (0, y, 1.12)] for y in (-3.0, -0.5)], "Schiefer"))
    s.add(lathe([(0.12, 1.1), (0.08, 1.3), (0.2, 1.45), (0.24, 1.6), (0.2, 1.75), (0.0, 1.85)], 10, "Sandstein", cy=0.1, cap1=False))
    return s, 1.85


# Bonhoefferplatz 16 und 21: Geschosse des Spiels bei Traufe 15,2 m (era 6): Fußböden, Fensterbrüstung, Fensterhöhe
ROT_FB = (4.33, 7.70, 11.08, 14.45)


def lisenen(s, p, q, stoff, breit=0.62):
    """Rote Klinkerstreifen an beiden Rändern eines einachsigen Eckfelds, dazwischen über dem zweiten Obergeschoss ein Sandsteinband"""
    lang = math.dist(p, q)
    g = Soup()
    for k in (-1, 1):
        x0, x1 = sorted((k * (lang / 2 - 0.03), k * (lang / 2 - breit)))
        g.add(box(x0, -0.05, ROT_FB[0] + 0.3, x1, 0.025, ROT_FB[2] - 0.55, stoff))
        g.add(box(x0, -0.05, ROT_FB[2] + 0.2, x1, 0.025, ROT_FB[3] - 0.05, stoff))
    r = lang / 2 + 0.02
    g.add(box(-r, -0.05, ROT_FB[2] - 0.55, r, 0.05, ROT_FB[2], "Sandstein"))
    g.add(box(-r - 0.06, -0.05, ROT_FB[2], r + 0.06, 0.17, ROT_FB[2] + 0.12, "Sandstein"))
    g.add(box(-r, -0.05, ROT_FB[2] + 0.12, r, 0.06, ROT_FB[2] + 0.22, "Sandstein"))
    an_wand(s, g, p, q)


def rotfeld(s, p, q, achsen, stoff):
    """Ganz roter Risalit: Klinker zwischen den Fenstern, die Fenster des Hauses bleiben frei"""
    lang, frei = math.dist(p, q), 0.8
    mitten = [-lang / 2 + lang * (i + 0.5) / achsen for i in range(achsen)]
    g = Soup()
    x = -lang / 2 + 0.03
    for m in mitten + [None]:                                     # Pfeiler neben den Fenstern
        x1 = lang / 2 - 0.03 if m is None else m - frei
        if x1 > x + 0.02:
            g.add(box(x, -0.05, ROT_FB[0] + 0.3, x1, 0.025, ROT_FB[3] - 0.05, stoff))
        x = None if m is None else m + frei
    for m in mitten:                                              # Brüstungen
        for i in range(3):
            unten = ROT_FB[0] + 0.3 if i == 0 else ROT_FB[i] - 0.45
            g.add(box(m - frei, -0.05, unten, m + frei, 0.024, ROT_FB[i] + 0.62, stoff))
    an_wand(s, g, p, q)


def eckrot(ox, oz, stoff, felder, risalite):
    s = Soup()
    for p, q in felder:
        lisenen(s, *lokal(ox, oz, (p, q)), stoff)
    for p, q, n in risalite:
        rotfeld(s, *lokal(ox, oz, (p, q)), n, stoff)
    return s, ROT_FB[3]


@modell
def eck_bp16():
    """Bonhoefferplatz 16: rote Klinkerstreifen der drei Eckfelder und die beiden roten Risalite. Ursprung (-2115.15, 1318.78) in Höhe des Bezugs (18,96 m)"""
    return eckrot(-2115.15, 1318.78, "SuedKlinker16",
                  (((-2119.93, 1319.92), (-2116.22, 1319.65)), ((-2116.04, 1319.81), (-2114.27, 1317.76)), ((-2114.46, 1317.58), (-2114.73, 1313.90))),
                  (((-2134.27, 1320.93), (-2130.09, 1320.64), 2), ((-2115.35, 1305.59), (-2115.55, 1302.91), 1)))


@modell
def eck_bp21():
    """Bonhoefferplatz 21: wie Nr. 16 mit dunkelroten Klinkern. Ursprung (-2121.98, 1226.37) in Höhe des Bezugs (18,89 m)"""
    return eckrot(-2121.98, 1226.37, "SuedKlinker21",
                  (((-2120.84, 1231.15), (-2121.11, 1227.44)), ((-2120.95, 1227.25), (-2123.00, 1225.48)), ((-2123.15, 1225.67), (-2126.86, 1225.96))),
                  (((-2137.03, 1226.72), (-2140.94, 1227.01), 2), ((-2120.36, 1242.0), (-2120.51, 1239.83), 1)))


@modell
def giebel_56():
    """Tharandter Straße 56: roter Klinkergiebel über vier Achsen, geschwungene Schultern mit Obelisken, runder Abschluss"""
    s = Soup()
    b, t = 3.75, -0.45
    s.add(box(-b, -2.6, 0.0, b, 0.03, 2.85, "Klinkerrot"))
    for k in (-1, 1):
        s.add(box(k * (b - 0.2) - 0.2, -0.3, 0.0, k * (b - 0.2) + 0.2, 0.09, 2.85, "Sandstein"))
    for x in (-2.4, -0.8, 0.8, 2.4):
        fenster(s, x, 0.03, 0.75, 0.82, 1.7)
    s.add(box(-b - 0.1, -0.5, 2.85, b + 0.1, 0.14, 3.0, "Sandstein"))
    u = [(b - 0.05, 3.0), (3.0, 3.25), (2.45, 3.75), (2.1, 4.35), (1.95, 4.9)]
    s.add(loft([[(x, y, z) for x, z in u + [(-a, c) for a, c in reversed(u)]] for y in (t, 0.03)], "Klinkerrot"))
    o = [(1.7, 4.9), (1.35, 5.2), (0.95, 5.7), (0.72, 6.2)]
    s.add(loft([[(x, y, z) for x, z in o + [(-a, c) for a, c in reversed(o)]] for y in (t, 0.03)], "Klinkerrot"))
    for k in (-1, 1):
        for q in (u, o):
            s.add(L.tube([(k * x, -0.2, z + 0.04) for x, z in q], 0.13, 5, "Sandstein"))
        for x, z in ((b - 0.2, 3.0), (1.85, 4.9)):       # Obelisken
            s.add(box(k * x - 0.24, -0.45, z, k * x + 0.24, 0.05, z + 0.5, "Sandstein"))
            s.add(loft([[(k * x - w, -0.2 - w, z + h), (k * x + w, -0.2 - w, z + h), (k * x + w, -0.2 + w, z + h), (k * x - w, -0.2 + w, z + h)]
                        for w, h in ((0.17, 0.5), (0.09, 1.25), (0.02, 1.45))], "Sandstein"))
    s.add(box(-1.85, -0.5, 4.86, 1.85, 0.1, 4.98, "Sandstein"))
    for x in (-0.62, 0.0, 0.62):
        fenster(s, x, 0.03, 3.35, 0.46, 1.25)
    s.add(box(-0.62, -0.5, 6.15, 0.62, 0.12, 6.75, "Sandstein"))
    s.add(box(-0.78, -0.55, 6.72, 0.78, 0.18, 6.86, "Sandstein"))
    s.add(loft([[(0.66 * math.cos(i * math.pi / 8), y, 6.86 + 0.6 * math.sin(i * math.pi / 8)) for i in range(9)] for y in (-0.5, 0.1)], "Sandstein"))
    s.add(loft([[(-b, y, 2.8), (b, y, 2.8), (0, y, 5.9)] for y in (-5.6, t)], "Schiefer"))
    return s, 7.46


@modell
def giebel_schweif():
    """Tharandter Straße 77: geputzter Schweifgiebel neben dem Eckturm, ein Fenster, kleine Verdachung auf der Spitze"""
    s = Soup()
    t = -0.4
    p = [(2.75, UNTEN), (2.75, 0.55), (2.55, 0.62), (2.5, 1.15), (2.2, 1.55), (1.75, 1.95), (1.5, 2.45), (1.42, 3.0), (1.15, 3.5), (0.75, 3.95), (0.55, 4.4), (0.52, 4.75)]
    s.add(loft([[(x, y, z) for x, z in p + [(-a, c) for a, c in reversed(p)]] for y in (t, 0.03)], "SuedPutzrosa"))
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.18, z + 0.03) for x, z in p[2:]], 0.1, 5, "Schiefergrat"))
    s.add(box(-0.62, -0.5, 4.75, 0.62, 0.12, 4.87, "Sandstein"))
    s.add(loft([[(-0.6, y, 4.87), (0.6, y, 4.87), (0, y, 5.35)] for y in (-0.45, 0.08)], "Schiefer"))
    fenster(s, 0, 0.03, 0.85, 0.95, 1.55, "Fensterweiss")
    s.add(loft([[(-2.6, y, UNTEN), (2.6, y, UNTEN), (0, y, 4.1)] for y in (-5.0, t)], "Schiefer"))
    return s, 5.35


@modell
def giebel_cz12():
    """Clara-Zetkin-Straße 12: Klinkergeschoss des Mittelrisalits mit fünf Fenstern, Attika und Ziergiebel mit Ochsenauge"""
    s = Soup()
    aufbau(s, 13.4, 2.95, 1.6, "Klinkerlachs", (-5.0, -2.5, 0, 2.5, 5.0))
    s.add(box(-6.7, -1.6, 3.23, 6.7, -0.02, 3.62, "Sandstein"))
    for x in (-6.45, -2.1, 2.1, 6.45):
        s.add(box(x - 0.2, -0.5, 3.23, x + 0.2, 0.05, 3.72, "Sandstein"))
    s.add(box(-1.55, -0.45, 3.23, 1.55, 0.03, 5.15, "Klinkerlachs"))
    for k in (-1, 1):
        s.add(box(k * 1.4 - 0.18, -0.48, 3.23, k * 1.4 + 0.18, 0.09, 5.15, "Sandstein"))
        w = [(1.58, 3.7), (2.3, 3.7), (2.25, 4.0), (1.85, 4.3), (1.66, 4.75), (1.58, 5.0)]
        s.add(loft([[(k * x, y, z) for x, z in w] for y in (-0.35, 0.0)], "Sandstein"))
        s.add(lathe([(0.2, 5.4), (0.24, 5.65), (0.1, 5.95), (0.0, 6.15)], 8, "Sandstein", cx=k * 1.45, cy=-0.18, cap1=False))
    s.add(loft([[(0.42 * math.cos(i * math.pi / 8), y, 4.3 + 0.55 * math.sin(i * math.pi / 8)) for i in range(16)] for y in (-0.1, 0.08)], "Sandstein"))
    s.add(loft([[(0.28 * math.cos(i * math.pi / 8), y, 4.3 + 0.4 * math.sin(i * math.pi / 8)) for i in range(16)] for y in (-0.1, 0.1)], "Scheibe"))
    s.add(box(-1.75, -0.55, 5.15, 1.75, 0.18, 5.33, "Sandstein"))
    s.add(loft([[(-1.75, y, 5.33), (1.75, y, 5.33), (0, y, 6.35)] for y in (-0.5, 0.14)], "Sandstein"))
    s.add(lathe([(0.2, 6.2), (0.12, 6.45), (0.2, 6.65), (0.08, 6.95), (0.0, 7.25)], 8, "Sandstein", cy=-0.18, cap1=False))
    s.add(loft([[(-1.6, y, 3.3), (1.6, y, 3.3), (0, y, 5.9)] for y in (-5.5, -0.4)], "Schiefer"))
    s.add(box(-6.6, -4.0, 2.6, 6.6, -1.5, 3.5, "Schiefer"))
    return s, 7.25


@modell
def giebel_cz14():
    """Clara-Zetkin-Straße 14: geputzter Schweifgiebel mit zwei Fenstern und Kartusche im runden Abschluss"""
    s = Soup()
    t = -0.45
    p = [(2.95, 0.0), (2.95, 1.6), (2.8, 1.75), (2.62, 2.3), (2.3, 2.75), (1.9, 3.1), (1.75, 3.5)]
    q = [(1.75 * math.cos(i * math.pi / 20), 3.5 + 1.15 * math.sin(i * math.pi / 20)) for i in range(1, 20)]
    s.add(loft([[(x, y, z) for x, z in p + q + [(-a, c) for a, c in reversed(p)]] for y in (t, 0.03)], "Putzweiss"))
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.2, z + 0.03) for x, z in p[1:]], 0.1, 5, "Putzgelb"))
    s.add(L.tube([(x, -0.2, z + 0.03) for x, z in [(1.75, 3.5)] + q + [(-1.75, 3.5)]], 0.13, 5, "Putzgelb"))
    s.add(loft([[(0.62 * math.cos(i * math.pi / 8), y, 3.55 + 0.72 * math.sin(i * math.pi / 8)) for i in range(16)] for y in (-0.1, 0.12)], "Putzgelb"))
    s.add(box(-1.7, -0.1, 2.72, 1.7, 0.09, 2.84, "Putzgelb"))
    for x in (-1.05, 1.05):
        fenster(s, x, 0.03, 0.7, 0.95, 1.7, "Fensterweiss", "Putzgelb")
    s.add(loft([[(-2.7, y, 0.4), (2.7, y, 0.4), (0, y, 4.0)] for y in (-6.0, t)], "Schiefer"))
    return s, 4.65


def eckgeschoss(s, lang, fase, hoch, m, ecke, fh=1.65, sohle=0.75, rahmen="Fensterrot"):
    """Oberstes Geschoss des Eckrisalits: gekappte Ecke nach vorn, je ein Fenster in der Kappe und in beiden Straßenwänden. Gibt den Umriss zurück"""
    r, f = lang * math.sqrt(0.5), fase / 2
    um = [(-f, 0.0), (-f - r, -r), (0.0, -2 * r - f), (f + r, -r), (f, 0.0)]
    s.add(loft([[(x, y, z) for x, y in um] for z in (0.0, hoch)], m))
    weit = [(x * (1 + 0.3 / (f + r)), y + (0.3 if y > -0.5 else 0.0 if y > -r - 0.5 else -0.2)) for x, y in um]
    s.add(loft([[(x, y, z) for x, y in weit] for z in (hoch, hoch + 0.3)], "Sandstein"))
    fenster(s, 0, 0.03, sohle, min(1.0, fase * 0.42), fh, rahmen)
    for k in (-1, 1):
        g = Soup()
        fenster(g, 0, 0.03, sohle, 0.95, fh, rahmen)
        for u in (-1, 1):
            g.add(box(u * (lang / 2 - 0.2) - 0.2, -0.2, 0.0, u * (lang / 2 - 0.2) + 0.2, 0.07, hoch, ecke))
        c = math.sqrt(0.5)
        h = Soup()
        gedreht(h, g, -45 * k)
        h.v = [L.V((v[0] + k * (f + r / 2), v[1] - r / 2, v[2])) for v in h.v]
        s.add(h)
        s.add(box(k * (f - 0.18) - 0.18, -0.2, 0.0, k * (f - 0.18) + 0.18, 0.07, hoch, ecke))
    return um


@modell
def eck_66():
    """Reisewitzer Straße 66: oberstes Geschoss des Eckrisalits in gelbem Klinker mit roten Ecklisenen, darüber sitzt helm_walm"""
    s = Soup()
    eckgeschoss(s, 4.0, 2.55, 2.75, "Klinkergelb", "Klinkerrot")
    return s, 3.05


@modell
def eck_cz15():
    """Clara-Zetkin-Straße 15: oberstes Geschoss der Ecke in rotem Klinker, achteckige Schieferhaube mit Fensterkranz"""
    s = Soup()
    eckgeschoss(s, 4.1, 2.9, 2.8, "Klinkerrot", "Sandstein", rahmen="Fensterweiss")
    g = Soup()
    p = [(3.0, 3.1), (2.75, 3.3), (2.4, 4.0), (2.15, 5.3), (2.3, 5.42), (2.3, 5.55), (1.95, 5.75), (1.6, 6.7), (1.15, 7.5), (0.75, 7.9), (0.35, 8.1)]
    achteck(g, p, "Schiefer")
    grate(g, p[1:4], 8, 0.05)
    for i in range(8):
        h = Soup()
        h.add(box(-0.62, 1.7, 3.95, 0.62, 2.5, 5.2, "Schiefer"))
        h.add(box(-0.48, 1.7, 4.08, 0.48, 2.54, 5.1, "Fensterweiss"))
        h.add(box(-0.4, 1.7, 4.16, 0.4, 2.56, 5.02, "Scheibe"))
        gedreht(g, h, i * 45)
    knauf(g, 8.05, 0.9, 0.12)
    g.v = [L.V((v[0], v[1] - 2.95, v[2])) for v in g.v]
    s.add(g)
    return s, 8.95


def versatz(p, weg):
    """Vieleck nach innen versetzt, je Seite ein eigenes Maß (Seite i läuft von p[i] nach p[i + 1]); p gegen den Uhrzeigersinn"""
    n, seiten = len(p), []
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]
        w = math.hypot(x1 - x0, y1 - y0)
        a, b = -(y1 - y0) / w, (x1 - x0) / w
        seiten.append((a, b, a * x0 + b * y0 + weg[i]))
    aus = []
    for i in range(n):
        (a, b, c), (d, e, f) = seiten[i - 1], seiten[i]
        q = a * e - b * d
        aus.append(((c * e - b * f) / q, (a * f - c * d) / q))
    return aus


def an_wand(s, g, p, q, weit=None):
    """Bauteil g (Mitte x = 0, Wand y = 0, Vorderseite +Y) vor die Wand von p nach q setzen; weit = Abstand von p, sonst die Mitte"""
    lang = math.hypot(q[0] - p[0], q[1] - p[1])
    k = 0.5 if weit is None else weit / lang
    h = Soup()
    gedreht(h, g, math.degrees(math.atan2(p[1] - q[1], p[0] - q[0])))
    h.v = [L.V((v[0] + p[0] + (q[0] - p[0]) * k, v[1] + p[1] + (q[1] - p[1]) * k, v[2])) for v in h.v]
    s.add(h)


@modell
def eck_12():
    """Tharandter Straße 12: oberstes Klinkergeschoss über dem rechten Risalit und der abgeschrägten Ecke, je Straße 4 m breit, darüber die geschweifte
    Schieferhaube, auf der helm_offen sitzt. Grundriss in Lage und Richtung der Karte (y = Norden), Ursprung (-1911.15, 932.85) auf dem Hauptgesims"""
    s, hoch = Soup(), 2.05
    p = [(x + 1911.15, 932.85 - z) for x, z in ((-1908.91, 937.88), (-1909.85, 933.90), (-1912.55, 931.98), (-1916.60, 932.42), (-1916.35, 935.05), (-1911.43, 938.50))]
    s.add(loft([[(x, y, z) for x, y in p] for z in (-0.1, hoch)], "SuedKlinker12", cap0=False, cap1=False))
    vorn = lambda d: versatz(p, [-d, -d, -d, 0.0, 0.0, 0.0])                       # noqa: E731
    for z0, z1, d in ((hoch, hoch + 0.12, 0.14), (hoch + 0.12, hoch + 0.3, 0.34)):
        s.add(loft([[(x, y, z) for x, y in vorn(d)] for z in (z0, z1)], "Sandstein"))
    ringe = [[(x, y, hoch + 0.3 + z) for x, y in versatz(p, [d, d, d, 0.0, 0.0, max(d, 0.0) * 0.5])] for d, z in ((-0.3, 0.0), (-0.12, 0.1), (0.05, 0.4), (0.3, 0.85), (0.7, 1.2), (1.2, 1.38))]
    s.add(loft(ringe, "Schiefer", cap0=False, cap1=True))
    for i in range(3):
        g = Soup()
        fenster(g, 0, 0.03, 0.16, 0.95 if i != 1 else 1.05, 1.45, "Fensterweiss")
        an_wand(s, g, p[i], p[i + 1])
        lang = math.dist(p[i], p[i + 1])
        g = Soup()                                      # Sandsteinband in Höhe der Fensterstürze, vom Gewände unterbrochen
        for k in (-1, 1):
            g.add(box(min(k * 0.64, k * (lang / 2 + 0.02)), -0.1, 1.38, max(k * 0.64, k * (lang / 2 + 0.02)), 0.035, 1.62, "Sandstein"))
        an_wand(s, g, p[i], p[i + 1])
    g = Soup()                                          # schmales Lukenband in der Haube über der Tharandter Straße
    g.add(box(-0.8, -0.9, hoch + 0.62, 0.8, 0.02, hoch + 1.1, "Schiefer"))
    for k in range(4):
        g.add(box(-0.66 + k * 0.36, -0.1, hoch + 0.7, -0.42 + k * 0.36, 0.04, hoch + 1.02, "Fensterweiss"))
    an_wand(s, g, p[0], p[1])
    return s, hoch + 1.68


def schwung(s, x, z0, z1, ausschlag, breit, y0, y1, laengs=True):
    """Geschwungene Rippe in der Brüstung: S-Linie von z0 nach z1, laengs = Brüstung läuft entlang x"""
    ringe = []
    for k in range(7):
        t = k / 6
        m = x + ausschlag * math.sin((t - 0.5) * math.pi * 1.3)
        a, b = m - breit / 2, m + breit / 2
        z = z0 + (z1 - z0) * t
        ringe.append([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)] if laengs else [(y0, a, z), (y1, a, z), (y1, b, z), (y0, b, z)])
    s.add(loft(ringe, "Sandstein", cap0=False, cap1=False))


def balkon(breit, tief, konsolen, felder, tueren):
    """Sandsteinbalkon auf geschwungenen Konsolen, Brüstung mit Reliefrippen (Jugendstil). Wand y = 0, z = 0 ist der Fußboden"""
    s, b, st = Soup(), breit / 2, "Sandstein"
    s.add(box(-b - 0.06, -0.05, -0.12, b + 0.06, tief + 0.06, 0.0, st))                 # Platte mit Profil
    s.add(box(-b, -0.05, -0.26, b, tief, -0.12, st))
    for x in konsolen:
        prof = [(0.12, -1.12), (0.2, -1.0), (0.26, -0.86), (0.34, -0.74), (0.52, -0.64), (0.72, -0.54), (0.84, -0.42), (0.88, -0.32), (0.88, -0.26)]
        s.add(loft([[(x - 0.17, -0.05, z), (x + 0.17, -0.05, z), (x + 0.17, d * tief, z), (x - 0.17, d * tief, z)] for d, z in prof], st, cap0=True, cap1=False))
    h, w = 0.92, 0.17
    for y0, y1, z0, z1 in ((tief - w, tief - 0.055, 0.0, h - 0.1), (tief - w, tief, 0.0, 0.13), (tief - w, tief, h - 0.24, h - 0.1), (tief - w - 0.03, tief + 0.04, h - 0.1, h)):
        s.add(box(-b, y0, z0, b, y1, z1, st))
        for k in (-1, 1):                                                                # Wangen
            a, c = k * (b - (tief - y0)), k * (b - (tief - y1))
            s.add(box(min(a, c), -0.05, z0, max(a, c), tief - w * 0.5, z1, st))
    pfosten = [-b + 0.17 + i * (breit - 0.34) / felder for i in range(felder + 1)]
    for x in pfosten:
        s.add(box(x - 0.18, tief - w - 0.02, 0.0, x + 0.18, tief + 0.02, h + 0.03, st))
        for k in (-1, 0, 1):
            s.add(box(x + k * 0.1 - 0.03, tief, 0.1, x + k * 0.1 + 0.03, tief + 0.035, h - 0.12, st))
    for x0, x1 in zip(pfosten, pfosten[1:]):
        m, r = (x0 + x1) / 2, (x1 - x0) / 2 - 0.18
        n = 4 if r > 0.7 else 2
        for k in range(n):
            u = (k + 0.5) / n * 2 - 1
            schwung(s, m + u * r * 0.86, 0.13, h - 0.24, 0.1 if u < 0 else -0.1, 0.13, tief - 0.1, tief - 0.012)
    for k in (-1, 1):
        a, c = sorted((k * (b - 0.1), k * (b - 0.012)))
        for u, v in ((0.3, 0.09), (0.66, -0.09)):
            schwung(s, u * tief, 0.13, h - 0.24, v, 0.12, a, c, laengs=False)
    for x in tueren:                                    # Balkontür: unterer Flügelteil bis an das Fenster darüber
        s.add(box(x - 0.68, -0.05, 0.0, x + 0.68, 0.05, 1.0, st))
        s.add(box(x - 0.52, -0.05, 0.03, x + 0.52, 0.07, 1.0, "Fensterweiss"))
        for k in (-1, 1):
            s.add(box(x + k * 0.26 - 0.19, -0.05, 0.12, x + k * 0.26 + 0.19, 0.08, 0.94, "Scheibe"))
    return s, h


@modell
def balkon_12():
    """Tharandter Straße 12: breiter Sandsteinbalkon vor der zweiten und dritten Achse, erstes und zweites Obergeschoss"""
    return balkon(5.0, 1.15, (-2.3, 0.0, 2.3), 2, (-1.265, 1.265))


@modell
def balkon_12e():
    """Tharandter Straße 12: derselbe Balkon vor der abgeschrägten Ecke, die Breite ist angenommen"""
    return balkon(2.6, 1.1, (-1.1, 1.1), 1, (0.0,))


def lokal(ox, oz, punkte):
    """Kartenpunkte (x, z) in Modellkoordinaten um den Ursprung (ox, oz), y nach Norden"""
    return [(x - ox, oz - z) for x, z in punkte]


def an_zug(s, g, p, i, weit=None):
    """Bauteil vor Seite i des Vielecks p"""
    an_wand(s, g, p[i], p[i + 1], weit)


def haustuer(s, breit, hoch, stoff, stufen=2, fuss=0.0):
    """Tür mit Oberlicht in Sandsteinrahmen, Wand y = 0, davor Stufen bis auf Höhe fuss hinunter"""
    r = breit / 2
    s.add(box(-r - 0.18, -0.12, fuss, r + 0.18, 0.07, hoch + 0.2, "Sandstein"))
    s.add(box(-r, -0.1, 0.02, r, 0.09, hoch, stoff))
    s.add(box(-r + 0.12, -0.1, 0.25, r - 0.12, 0.1, hoch - 0.75, "Scheibe"))
    s.add(box(-r + 0.12, -0.1, hoch - 0.58, r - 0.12, 0.1, hoch - 0.1, "Scheibe"))
    for k in range(stufen):
        s.add(box(-r - 0.25 - 0.2 * k, 0.0, fuss - 0.3, r + 0.25 + 0.2 * k, 0.45 + 0.32 * k, fuss * k / stufen, "Sandstein"))


@modell
def eck_67():
    """Tharandter Straße 67: Sandsteinerker vor der Ecke vom ersten Obergeschoss bis ins Attikageschoss, niedrige Fenster der Attika, Gesims darunter, Ladentür.
    Ursprung (-2002.92, 1968.56) in Höhe der Haustraufe (12,78 m), Grundriss in Lage der Karte"""
    s = Soup()
    p = lokal(-2002.92, 1968.56, ((-1998.12, 1966.07), (-2001.5, 1967.06), (-2002.81, 1967.84), (-2003.77, 1968.95), (-2004.34, 1970.06), (-2004.70, 1972.63)))
    t, n = (-0.687, -0.727), (-0.731, 0.682)                      # entlang der Ecke (nach Südwesten) und nach außen
    um = [(t[0] * a + n[0] * b, t[1] * a + n[1] * b) for a, b in ((-1.9, -0.1), (-1.25, 0.95), (1.25, 0.95), (1.9, -0.1))]
    unten, oben = -8.3, 2.22
    ring = lambda k, z, dz=0.0: [(x * k + n[0] * dz, y * k + n[1] * dz, z) for x, y in um]                      # noqa: E731
    s.add(loft([ring(1.0, unten), ring(1.0, oben)], "SuedPutz67", cap0=True, cap1=True))
    s.add(loft([ring(0.35, unten - 1.0), ring(0.72, unten - 0.75), ring(0.94, unten - 0.35), ring(1.04, unten - 0.12), ring(1.04, unten + 0.06)], "Sandstein"))
    for z in (-3.9, -0.12, oben - 0.02):                          # Gurte und Hauptgesims
        hoch = 0.34 if z > 2 else 0.22
        s.add(loft([ring(1.03, z), ring(1.12 if z > 2 else 1.07, z + hoch * 0.6), ring(1.12 if z > 2 else 1.07, z + hoch)], "Sandstein"))
    s.add(loft([ring(1.1, oben + 0.32), ring(0.7, oben + 0.95, -0.4)], "Ziegeldach"))
    for z, hoch in ((-6.18, 2.0), (-2.42, 2.0), (0.36, 1.4)):
        for i, breit in ((0, 0.55), (1, 1.55), (2, 0.55)):
            g = Soup()
            fenster(g, 0, 0.03, z, breit, hoch, "Fensterrot")
            if i == 1:                                            # Eckpfeiler aus Sandstein, dazwischen Brüstungsfeld
                for k in (-1, 1):
                    g.add(box(k * 1.12 - 0.13, -0.1, z - 0.85, k * 1.12 + 0.13, 0.05, z + hoch + 0.25, "Sandstein"))
            an_zug(s, g, um, i)
    for i in (0, 4):                                              # Attika: ein Fenster je Straße über der Achse darunter
        g = Soup()
        fenster(g, 0, 0.0, 0.36, 1.1, 1.4, "Fensterrot")
        an_zug(s, g, p, i)
    for i in range(5):                                            # Hauptgesims unter der Attika
        lang = math.dist(p[i], p[i + 1])
        g = Soup()
        g.add(box(-lang / 2 - 0.03, -0.1, -0.2, lang / 2 + 0.03, 0.12, -0.05, "Sandstein"))
        g.add(box(-lang / 2 - 0.05, -0.1, -0.05, lang / 2 + 0.05, 0.24, 0.1, "Sandstein"))
        an_zug(s, g, p, i)
    g = Soup()
    haustuer(g, 1.15, 2.75, "Fensterweiss", 3, -0.75)
    g.v = [L.V((v[0], v[1], v[2] - 12.78 + 0.85)) for v in g.v]
    an_zug(s, g, p, 2)
    return s, 3.2


@modell
def eck_44():
    """Tharandter Straße 44: Mittelachse des Risalits. Erker auf Konsolen, darüber Balkon, in der Attika drei Fenster, auf dem Gesims der Aufsatz mit Dach.
    Ursprung Wandmitte (-1802.35, 1451.05) in Höhe der Haustraufe (12,6 m), Vorderseite +Y"""
    s, st = Soup(), "Sandstein"
    fuss = lambda r: 0.95 + 3.63 * r - 12.6                        # Fußboden des Geschosses r                                     # noqa: E731
    z1, z2 = fuss(1), fuss(2)
    s.add(box(-1.42, -0.1, z1 - 0.32, 1.42, 1.0, z1 - 0.1, st))
    s.add(box(-1.32, -0.1, z1 - 0.1, 1.32, 0.9, z2 - 0.32, st))
    s.add(box(-1.49, -0.1, z2 - 0.32, 1.49, 1.06, z2 - 0.05, st))
    for x in (-1.1, -0.38, 0.38, 1.1):
        prof = [(0.1, -0.95), (0.2, -0.75), (0.5, -0.5), (0.8, -0.2), (0.85, 0.0)]
        s.add(loft([[(x - 0.14, -0.05, z1 - 0.32 + z), (x + 0.14, -0.05, z1 - 0.32 + z), (x + 0.14, d, z1 - 0.32 + z), (x - 0.14, d, z1 - 0.32 + z)] for d, z in prof], st, cap0=True, cap1=False))
    for x, b in ((-0.84, 0.5), (0.0, 0.86), (0.84, 0.5)):        # dreiteiliges Fenster im Erker
        fenster(s, x, 0.9, z1 + 0.85, b, 2.05, "Fensterrot", None)
    for k in (-1, 1):                                              # schmale Seitenfenster
        g = Soup()
        fenster(g, 0, 0.0, z1 + 0.85, 0.42, 2.05, "Fensterrot", None)
        h = Soup()
        gedreht(h, g, -90 * k)
        h.v = [L.V((v[0] + k * 1.32, v[1] + 0.45, v[2])) for v in h.v]
        s.add(h)
    # Balkon auf dem Erker: gemauerte Brüstung mit Feldern
    for x0, y0, x1, y1 in ((-1.37, 0.82, 1.37, 1.0), (-1.37, -0.05, -1.19, 0.82), (1.19, -0.05, 1.37, 0.82)):
        s.add(box(x0, y0, z2 - 0.05, x1, y1, z2 + 0.82, st))
        s.add(box(x0 - 0.05, y0 - 0.05, z2 + 0.82, x1 + 0.05, y1 + 0.05, z2 + 0.94, st))
    for x in (-1.27, -0.42, 0.42, 1.27):
        s.add(box(x - 0.12, 0.95, z2 - 0.02, x + 0.12, 1.05, z2 + 0.85, st))
    s.add(box(-0.62, -0.05, z2, 0.62, 0.05, z2 + 0.9, st))         # Balkontür bis unter das Fenster darüber
    s.add(box(-0.5, -0.05, z2 + 0.03, 0.5, 0.07, z2 + 0.9, "Fensterrot"))
    # Mittelachse der Attika tritt vor und trägt den Aufsatz
    s.add(box(-1.0, -0.1, -0.35, 1.0, 0.38, 2.5, st))
    fenster(s, 0, 0.38, 0.42, 0.95, 1.6, "Fensterweiss", None)
    s.add(box(-1.18, -0.1, 2.5, 1.18, 0.6, 2.72, st))
    for x in (-2.1, 2.1):
        fenster(s, x, 0.0, 0.42, 0.95, 1.6, "Fensterweiss")
    for z, d in ((-0.2, 0.12), (-0.04, 0.26)):
        for x0, x1 in ((-3.2, -1.0), (1.0, 3.2)):
            s.add(box(x0, -0.1, z, x1, d, z + 0.17, st))
    s.add(box(-1.15, -0.1, -0.35, 1.15, 0.52, -0.02, st))
    s.add(box(-0.85, -1.35, 2.72, 0.85, 0.3, 3.0, st))             # Aufsatz: Häuschen mit Rundöffnung und geschweiftem Dach
    s.add(box(-0.68, -1.2, 3.0, 0.68, 0.16, 4.1, st))
    ring = [(0.36 * math.cos(i * math.pi / 8), 0.36 * math.sin(i * math.pi / 8)) for i in range(16)]
    s.add(loft([[(x, y, 3.58 + z) for x, z in ring] for y in (0.1, 0.2)], "Scheibe"))
    for w, z in ((0.82, 4.1), (1.0, 4.28)):
        s.add(box(-w, -0.52 - w, z, w, -0.52 + w, z + 0.18, st))
    s.add(loft([[(x * k, -0.52 + y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((1.02, 4.46), (0.7, 4.62), (0.62, 4.85), (0.3, 4.98))], "Schiefergrat"))
    return s, 4.98


@modell
def gaube_44():
    """Tharandter Straße 44: Gaube über den Seitenachsen, Sandsteinfront und geschweiftes Zeltdach mit Spitze. Fuß auf der Traufe, Vorderseite 0,1 m davor zurück"""
    s = Soup()
    s.add(box(-0.62, -1.3, 0.0, 0.62, -0.1, 1.95, "Schiefer"))
    s.add(box(-0.62, -0.2, 0.0, 0.62, -0.06, 1.95, "Sandstein"))
    fenster(s, 0, -0.06, 0.3, 0.72, 1.42, "Fensterrot", None)
    s.add(box(-0.74, -0.85, 1.95, 0.74, 0.06, 2.09, "Sandstein"))
    s.add(loft([[(x * k, -0.62 + y * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((0.86, 2.07), (0.62, 2.35), (0.42, 2.8), (0.2, 3.3), (0.05, 3.7))], "Schiefer"))
    g = Soup()
    knauf(g, 3.65, 0.95, 0.09)
    g.v = [L.V((v[0], v[1] - 0.62, v[2])) for v in g.v]
    s.add(g)
    return s, 4.6


@modell
def gaube_44d():
    """Tharandter Straße 44: breite Gaube mit zwei Fenstern über der Mittelachse der Südseite"""
    s = Soup()
    s.add(box(-1.15, -1.5, 0.0, 1.15, -0.1, 2.0, "Schiefer"))
    s.add(box(-1.15, -0.2, 0.0, 1.15, -0.06, 2.0, "Sandstein"))
    for x in (-0.5, 0.5):
        fenster(s, x, -0.06, 0.3, 0.72, 1.42, "Fensterrot", None)
    s.add(box(-1.28, -1.7, 2.0, 1.28, 0.06, 2.16, "Sandstein"))
    s.add(box(-1.22, -1.8, 2.16, 1.22, 0.0, 2.26, "Schiefer"))
    return s, 2.26


@modell
def eck_77():
    """Tharandter Straße 77: Fensterachse und Ladentür in der gerundeten Ecke, Brüstung der Terrasse über der Straße Altplauen.
    Ursprung (-2021.32, 2096.27) in Höhe des Bezugs (17,65 m), Grundriss in Lage der Karte"""
    s = Soup()
    p = lokal(-2021.32, 2096.27, ((-2021.77, 2095.71), (-2020.87, 2096.83)))
    for r in (1, 2, 3):
        g = Soup()
        fenster(g, 0, 0.0, 0.9 + 3.85 * r + 0.96, 1.0, 2.04, "SuedFenstergruen")
        an_wand(s, g, p[0], p[1])
    g = Soup()
    haustuer(g, 1.05, 2.7, "Fensterweiss", 4, -0.85)
    g.v = [L.V((v[0], v[1], v[2] + 0.9)) for v in g.v]
    an_wand(s, g, p[0], p[1])
    q = lokal(-2021.32, 2096.27, ((-2019.14, 2097.80), (-2013.75, 2100.82)))
    lang, z = math.dist(*q), 13.63 + 0.12
    g = Soup()
    for i in range(5):
        x = -lang / 2 + 0.2 + i * (lang - 0.4) / 4
        g.add(box(x - 0.2, -0.32, z - 0.1, x + 0.2, 0.1, z + 1.0, "Sandstein"))
        g.add(box(x - 0.25, -0.37, z + 1.0, x + 0.25, 0.15, z + 1.12, "Sandstein"))
        if i < 4:
            x1 = x + (lang - 0.4) / 4
            for h in (0.14, 0.86):
                g.add(box(x + 0.2, -0.13, z + h, x1 - 0.2, -0.09, z + h + 0.05, "Gusseisen"))
            m = int((x1 - x - 0.4) / 0.13)
            for k in range(1, m):
                u = x + 0.2 + k * (x1 - x - 0.4) / m
                g.add(box(u - 0.011, -0.121, z + 0.16, u + 0.011, -0.099, z + 0.88, "Gusseisen"))
    an_wand(s, g, q[0], q[1])
    return s, z + 1.12


@modell
def helm_kegel():
    """Eckhaus neben Tharandter Straße 84: Kegeldach über der runden Ecke, davor ein Klinkerzwerchgiebel mit Bogenfenster"""
    s = Soup()
    s.add(lathe([(2.6, UNTEN), (2.55, 0.1), (1.9, 1.7), (1.2, 3.4), (0.55, 4.9), (0.0, 5.9)], 20, "Schiefer", cy=-2.6, cap0=False, cap1=False))
    s.add(box(-0.85, -1.4, UNTEN, 0.85, 0.03, 2.35, "Klinkerlachs"))
    for k in (-1, 1):
        s.add(box(k * 0.75 - 0.16, -0.3, -0.05, k * 0.75 + 0.16, 0.09, 2.35, "Sandstein"))
    s.add(box(-1.08, -1.2, 2.35, 1.08, 0.18, 2.52, "Sandstein"))
    s.add(loft([[(-1.08, y, 2.52), (1.08, y, 2.52), (0, y, 3.75)] for y in (-1.9, 0.14)], "Sandstein"))
    s.add(loft([[(-1.0, y, 2.4), (1.0, y, 2.4), (0, y, 3.65)] for y in (-2.6, -1.9)], "Schiefer"))
    bogenfenster(s, 0, 0.03, 0.55, 0.75, 1.55, "Fensterweiss", "Sandstein")
    return s, 5.9


def umriss(s, p, t, m):
    """Giebelwand aus dem halben Umriss [(x, z), ...] vom Fuß bis zur Spitze, Vorderseite y = 0.03, Dicke bis t"""
    links = [(-x, z) for x, z in reversed(p) if x > 0.01]
    s.add(loft([[(x, y, z) for x, z in p + links] for y in (t, 0.03)], m))


def giebel_buenau(s, halb, p, m, first):
    """Klinkergiebel über dem Mittelrisalit eines Mansardhauses: Wand, Steinkante, Gurtgesims und Satteldach dahinter"""
    umriss(s, p, -0.45, m)
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.2, z + 0.03) for x, z in p[1:]], 0.12, 5, "Sandstein"))
    s.add(box(-halb - 0.05, -0.3, 0.0, halb + 0.05, 0.12, 0.2, "Sandstein"))
    s.add(loft([[(-halb + 0.1, y, 0.2), (halb - 0.1, y, 0.2), (0, y, first)] for y in (-6.6, -0.45)], "Schiefer"))


@modell
def giebel_bue13():
    """Bünaustraße 13: steiler Giebel über vier Achsen, zwei Paar Bogenfenster, runder Abschluss mit Rundfenster"""
    s = Soup()
    p = [(4.7, 0.0), (4.7, 0.45), (1.4, 5.1), (1.4, 5.75)] + [(1.3 * math.cos(i * math.pi / 14), 5.85 + 1.3 * math.sin(i * math.pi / 14)) for i in range(8)]
    giebel_buenau(s, 4.7, p, "Klinkerlachs", 6.2)
    for x in (-1.65, -0.8, 0.8, 1.65):
        bogenfenster(s, x, 0.03, 1.35, 0.6, 1.7, "Fensterweiss", "Klinkerrot")
    s.add(box(-1.5, -0.5, 5.62, 1.5, 0.12, 5.76, "Sandstein"))
    g = Soup()
    rundfenster(g, 6.15, 0.4, "Klinkerrot")
    versetzt(s, g, 0.03)
    return s, 7.15


@modell
def giebel_bue17():
    """Bünaustraße 15 und 17: geschweifter Giebel über vier Achsen, vier Bogenfenster unter einem Steinbogen, gestufte Spitze"""
    s = Soup()
    p = [(4.0, 0.0), (4.0, 0.9), (3.55, 1.2), (3.15, 2.1), (2.8, 3.2), (2.4, 4.2), (1.8, 4.9), (1.2, 5.3), (1.2, 6.1), (0.85, 6.5), (0.8, 6.85), (0.0, 7.2)]
    giebel_buenau(s, 4.0, p, "Klinkergelb", 5.9)
    for x in (-1.5, -0.5, 0.5, 1.5):
        bogenfenster(s, x, 0.03, 1.25, 0.58, 1.75, "Fensterrot", "Sandstein")
    s.add(L.tube([(2.25 * math.cos(i * math.pi / 12), 0.03, 3.2 + 1.1 * math.sin(i * math.pi / 12)) for i in range(13)], 0.1, 5, "Sandstein"))
    s.add(box(-2.3, -0.1, 1.0, 2.3, 0.12, 1.13, "Sandstein"))
    s.add(box(-1.35, -0.55, 6.02, 1.35, 0.15, 6.16, "Sandstein"))
    return s, 7.2


@modell
def giebel_bue19():
    """Bünaustraße 19: steiler Giebel über vier Achsen, zwei Rechteckfenster, auf der Spitze Kugel, Nadel und Kreuz"""
    s = Soup()
    p = [(4.7, 0.0), (4.7, 0.4), (1.45, 5.0), (1.2, 5.45), (1.1, 5.6), (0.78, 5.62), (0.74, 6.55), (0.0, 6.56)]
    giebel_buenau(s, 4.7, p, "Klinkerlachs", 6.0)
    for x in (-0.9, 0.9):
        fenster(s, x, 0.03, 1.5, 1.0, 1.55)
    s.add(box(-0.92, -0.62, 6.5, 0.92, 0.18, 6.66, "Sandstein"))
    s.add(lathe([(0.3, 6.66), (0.24, 6.86), (0.5, 7.02), (0.66, 7.35), (0.6, 7.72), (0.34, 7.98), (0.17, 8.2), (0.09, 9.1), (0.0, 9.5)], 12, "Turmblech", cy=-0.2, cap1=False))
    s.add(box(-0.025, -0.225, 9.3, 0.025, -0.175, 10.3, "Gusseisen"))
    s.add(box(-0.22, -0.225, 9.92, 0.22, -0.175, 9.97, "Gusseisen"))
    return s, 10.3


@modell
def turm_bue5():
    """Bünaustraße 5 und 7: gelber Klinkerturm über dem Eckrisalit, je ein breites Fenster nach vorn und zu den Seiten, flaches Walmdach"""
    s = Soup()
    b, t, h = 2.25, 6.2, 5.0
    s.add(box(-b, -t, -0.9, b, 0.03, h, "Klinkergelb"))                                       # der Fuß steckt im Hauptgesims
    for z, d in ((0.0, 0.12), (1.55, 0.07), (4.45, 0.09)):
        s.add(box(-b - d, -t, z, b + d, 0.03 + d, z + 0.18, "Sandstein"))
    for k in (-1, 1):
        s.add(box(k * (b - 0.2) - 0.22, -0.3, -0.7, k * (b - 0.2) + 0.22, 0.08, h, "Sandstein"))
        fenster(s, k * 0.44, 0.03, 1.95, 0.8, 1.85, "Fensterrot")
        g = Soup()
        for x in (-0.44, 0.44):
            fenster(g, x, 0.03, 1.95, 0.8, 1.85, "Fensterrot")
        n = Soup()
        gedreht(n, g, -90 * k)
        n.v = [L.V((v[0] + k * b, v[1] - t * 0.45, v[2])) for v in n.v]
        s.add(n)
    m = -t / 2
    s.add(loft([[(x * (b + d), m + y * (t / 2 + d), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, z in ((0.1, h), (0.65, h + 0.1), (0.65, h + 0.26))], "Sandstein"))
    s.add(loft([[(-b - 0.65, -t - 0.65, h + 0.26), (b + 0.65, -t - 0.65, h + 0.26), (b + 0.65, 0.65, h + 0.26), (-b - 0.65, 0.65, h + 0.26)],
                [(-0.05, -t + b, h + 1.75), (0.05, -t + b, h + 1.75), (0.05, -b, h + 1.75), (-0.05, -b, h + 1.75)]], "Schiefer"))
    return s, h + 1.75


@modell
def eck_45():
    """Bünaustraße 35 und 45: Klinkerturm mit Bogenfenster über der gekappten Ecke, geschweifte Schieferhaube, links und rechts je ein Schweifgiebel"""
    s = Soup()
    a = 1.5
    s.add(box(-a, -3.0, -0.2, a, 0.03, 3.0, "Klinkergelb"))
    s.add(box(-a - 0.12, -3.1, 0.0, a + 0.12, 0.14, 0.2, "Sandstein"))
    bogenfenster(s, 0, 0.03, 0.75, 0.95, 1.75, "Fensterweiss", "Sandstein")
    c = Soup()
    viereck(c, [(3.1, 3.1, 2.75), (3.5, 3.5, 2.95), (3.5, 3.5, 3.12)], "Sandstein")
    viereck(c, [(3.45, 3.45, 3.1), (3.05, 3.05, 3.3), (3.25, 3.25, 4.1), (3.2, 3.2, 4.7), (2.8, 2.8, 5.25), (2.3, 2.3, 5.45)], "Schiefer", True)
    knauf(c, 5.45, 1.3, 0.12)
    c.v = [L.V((v[0], v[1] - 1.48, v[2])) for v in c.v]
    s.add(c)
    w = 3.4
    r, f = w * math.sqrt(0.5), 1.55
    for k in (-1, 1):
        g = Soup()
        umriss(g, [(1.7, -0.2), (1.7, 0.35), (1.4, 0.7), (1.05, 1.35), (0.85, 2.0), (0.6, 2.4), (0.0, 2.6)], -0.35, "Klinkergelb")
        for u in (-1, 1):
            g.add(L.tube([(u * x, -0.15, z + 0.03) for x, z in ((1.7, 0.35), (1.4, 0.7), (1.05, 1.35), (0.85, 2.0), (0.6, 2.4), (0.0, 2.6))], 0.1, 5, "Sandstein"))
        q = Soup()
        rundfenster(q, 1.15, 0.3)
        versetzt(g, q, 0.03)
        g.add(loft([[(-1.6, y, 0.0), (1.6, y, 0.0), (0, y, 2.2)] for y in (-3.2, -0.35)], "Schiefer"))
        h = Soup()
        gedreht(h, g, -45 * k)
        h.v = [L.V((v[0] + k * (f + r / 2), v[1] - r / 2, v[2])) for v in h.v]
        s.add(h)
    return s, 6.75


@modell
def helm_bue9():
    """Bünaustraße 9: verglaster Aussichtsturm über der gekappten Ecke, weit ausladendes Dach mit steiler, geschweifter Spitze"""
    s = Soup()
    viereck(s, [(3.7, 3.7, UNTEN), (3.7, 3.7, 0.3), (3.3, 3.3, 0.45)], "Schiefer")
    s.add(box(-1.55, -1.55, 0.4, 1.55, 1.55, 2.7, "Schiefer"))
    for i in range(4):
        g = Soup()
        for x in (-0.95, 0.0, 0.95):
            g.add(box(x - 0.4, 1.4, 0.75, x + 0.4, 1.6, 2.35, "Fensterweiss"))
            g.add(box(x - 0.32, 1.4, 0.83, x + 0.32, 1.62, 2.27, "Scheibe"))
        gedreht(s, g, i * 90)
    viereck(s, [(3.2, 3.2, 2.6), (4.7, 4.7, 2.85), (4.7, 4.7, 3.02)], "Schiefergrat")
    viereck(s, [(4.7, 4.7, 3.02), (3.1, 3.1, 3.5), (2.0, 2.0, 4.4), (1.1, 1.1, 5.7), (0.35, 0.35, 7.1), (0.1, 0.1, 7.5)], "Schiefer", True)
    knauf(s, 7.45, 0.8, 0.12)
    return s, 8.25


@modell
def helm_bue11():
    """Bünaustraße 11: achteckige Glockenhaube aus Schiefer über der gekappten Ecke, lange Spitze"""
    s = Soup()
    p = [(1.8, UNTEN), (1.8, 0.35), (2.0, 0.45), (2.0, 0.6), (1.75, 0.7), (1.8, 1.2), (1.72, 1.8), (1.45, 2.35), (1.0, 2.8), (0.62, 3.2), (0.36, 3.75), (0.18, 4.6), (0.08, 5.3)]
    achteck(s, p, "Schiefer")
    grate(s, p[4:], 8, 0.04)
    knauf(s, 5.25, 0.8, 0.14)
    return s, 6.05


@modell
def vor_bue39():
    """Bünaustraße 39 und 41: Säulenlaube vor beiden Erdgeschossen, auf dem Dach ein Austritt mit Eisengitter. Fuß in Geländehöhe"""
    s = Soup()
    a, t, boden, decke = 14.1, -1.55, 0.5, 3.6
    s.add(box(-a, t, -0.8, a, 0.0, boden, "Sandstein"))
    s.add(box(-a, t, decke, a, 0.06, decke + 0.42, "Sandstein"))
    s.add(box(-a - 0.02, t, decke + 0.42, a + 0.02, 0.16, decke + 0.52, "Sandstein"))
    tuer = (-7.05, 7.05)
    felder = 12
    xs = [-a + 0.35 + i * (2 * a - 0.7) / felder for i in range(felder + 1)]
    for i, x in enumerate(xs):
        if i in (0, felder // 2, felder):                      # gemauerte Pfeiler an den Enden und zwischen den Häusern
            s.add(box(x - 0.34, -0.6, boden, x + 0.34, 0.0, decke, "Sandstein"))
        else:
            s.add(box(x - 0.22, -0.46, boden, x + 0.22, -0.02, boden + 0.95, "Sandstein"))
            s.add(lathe([(0.2, boden + 0.95), (0.17, boden + 1.1), (0.15, decke - 0.25), (0.23, decke - 0.1), (0.23, decke)], 10, "Sandstein", cx=x, cy=-0.24, cap0=False, cap1=False))
        s.add(box(x - 0.15, -0.34, decke + 0.52, x + 0.15, -0.04, decke + 1.5, "Sandstein"))
    for x0, x1 in zip(xs, xs[1:]):
        for z, offen in ((boden, any(x0 < d < x1 for d in tuer)), (decke + 0.52, False)):
            if offen:
                continue
            for h in (0.12, 0.9):
                s.add(box(x0 + 0.15, -0.21, z + h, x1 - 0.15, -0.17, z + h + 0.045, "Gusseisen"))
            n = int((x1 - x0 - 0.3) / 0.24)
            for k in range(1, n):
                u = x0 + 0.15 + k * (x1 - x0 - 0.3) / n
                s.add(box(u - 0.012, -0.202, z + 0.14, u + 0.012, -0.178, z + 0.9, "Gusseisen"))
    for d in tuer:
        for k in range(3):
            s.add(box(d - 0.8, 0.0, -0.6, d + 0.8, 0.3 * (3 - k), boden * (k + 1) / 3 - 0.02 * (k == 2), "Sandstein"))
    return s, decke + 1.5


def eckturm(a, c, wand, stoff, lisene=None, bogen=False):
    """Eckhaus mit gekappter Ecke: Das Geschoss über dem Hauptgesims ist an der Ecke voll gemauert, daneben liegt die Mansarde. Je Seite ein Fenster.
    a = halbe Seite, c = Breite der gekappten Ecke, wand = Höhe bis zum Dachgesims. Gibt den Abstand der Eckfläche von der Mitte zurück"""
    s, vorn = Soup(), a * math.sqrt(2) - c / 2
    s.add(loft([eckring(a, c, UNTEN), eckring(a, c, wand)], stoff, cap0=False, cap1=True))
    for z, h, w in ((0.0, 0.22, 0.16), (wand - 0.18, 0.3, 0.3)):
        s.add(loft([eckring(a, c, z - 0.05, 0.02), eckring(a, c, z + h * 0.5, w * 0.6), eckring(a, c, z + h, w)], "Sandstein", cap0=True, cap1=True))
    hoch = min(1.75, wand - 1.0)
    for grad, y, x in ((0, vorn, 0.0), (-45, a, c * math.sqrt(2) / 4), (45, a, -c * math.sqrt(2) / 4)):
        g = Soup()
        if bogen:
            bogenfenster(g, 0, 0, 0.55, 0.95, hoch, "Fensterrot", "Sandstein")
        else:
            fenster(g, 0, 0, 0.6, 0.95, hoch - 0.1, "Fensterweiss")
        if lisene:
            halb = c / 2 if grad == 0 else vorn * math.sqrt(2) / 2
            for k in (-1, 1):
                g.add(box(k * (halb - 0.2) - 0.2, -0.1, 0.22, k * (halb - 0.2) + 0.2, 0.05, wand - 0.18, lisene))
        g.v = [L.V((q[0] + x, q[1] + y, q[2])) for q in g.v]
        gedreht(s, g, grad)
    return s, vorn


def dachstumpf(s, breit, tief, vorn, z, hoch, oben):
    """Steiler Schieferstumpf mit Plattform, Vorderkante an der Stelle vorn"""
    p = [[(k * x, vorn + 0.18 * (1 - f) - (f * (tief - tief * oben) / 2) - j * (tief if f == 0 else tief * oben), z + f * hoch) for k, j in ((1, 0), (-1, 0), (-1, 1), (1, 1))]
         for f, x in ((0.0, breit / 2), (1.0, breit * oben / 2))]
    s.add(loft(p, "Schiefer", cap0=False, cap1=True))
    for i in range(4):
        s.add(L.tube([r[i] for r in p], 0.05, 4, "Schiefergrat", caps=False))
    m = sum(q[1] for q in p[1]) / 4
    w = breit * oben / 2 + 0.08
    s.add(box(-w, m - tief * oben / 2 - 0.08, z + hoch - 0.05, w, m + tief * oben / 2 + 0.08, z + hoch + 0.1, "Schiefergrat"))
    s.add(lathe([(0.035, z + hoch), (0.03, z + hoch + 1.1), (0.0, z + hoch + 1.4)], 6, "Schiefergrat", cy=m, cap0=False, cap1=False))


@modell
def turm_wald2():
    """Waldheimer Straße 2, Ecke Clara-Zetkin-Straße: rotes Eckgeschoss mit weißen Lisenen, flaches Zeltdach mit Spitze"""
    a, c, wand = 3.05, 2.7, 2.6
    s, _ = eckturm(a, c, wand, "Klinkerrot", "Putzweiss")
    p = [eckring(a, c, wand + 0.1, 0.55), eckring(0.08, 0.05, wand + 3.2)]
    s.add(loft([eckring(a, c, wand + 0.02, 0.55), p[0]], "Schiefergrat", cap0=True, cap1=False))
    s.add(loft(p, "Schiefer", cap0=False, cap1=True))
    for i in range(5):
        s.add(L.tube([r[i] for r in p], 0.045, 4, "Schiefergrat", caps=False))
    knauf(s, wand + 3.15, 1.2, 0.15)
    return s, wand + 4.3


@modell
def turm_wald12():
    """Waldheimer Straße 12, Ecke Frankenbergstraße: lachsfarbenes Eckgeschoss mit zwei Dreiecksgiebeln, darüber ein schmaler Turm mit Bogenfenster und Zeltdach"""
    a, c, wand, b = 2.94, 2.8, 2.7, 1.45
    s, vorn = eckturm(a, c, wand, "Klinkerlachs", None, True)
    for grad in (-45, 45):                # Giebel über den beiden Seitenrisaliten
        g, x = Soup(), math.copysign(c * math.sqrt(2) / 4, -grad)
        for breit, z, y0, y1, m in ((3.9, wand + 0.1, -0.35, 0.16, "Sandstein"), (3.2, wand + 0.3, -0.35, 0.19, "Klinkerlachs")):
            g.add(loft([[(x - breit / 2, y, z), (x + breit / 2, y, z), (x, y, z + breit * 0.42)] for y in (y0, y1)], m))
        g.add(loft([[(x - 1.9, y, wand + 0.1), (x + 1.9, y, wand + 0.1), (x, y, wand + 1.68)] for y in (-3.4, -0.35)], "Schiefer"))
        g.v = [L.V((q[0], q[1] + a, q[2])) for q in g.v]
        gedreht(s, g, grad)
    oben = 5.0
    s.add(box(-b, vorn - 2 * b, wand - 0.3, b, vorn + 0.03, oben, "Klinkerlachs"))
    g = Soup()
    bogenfenster(g, 0, 0, wand + 0.55, 0.95, 1.6, "Fensterrot", "Sandstein")
    versetzt(s, g, vorn + 0.03)
    m = vorn - b
    p = [[(k * w, m + j * w, z) for k, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for w, z in ((b + 0.42, oben - 0.1), (b + 0.1, oben + 0.35), (0.05, oben + 3.3))]
    s.add(loft(p, "Schiefer", cap0=True, cap1=True))
    for i in range(4):
        s.add(L.tube([r[i] for r in p], 0.045, 4, "Schiefergrat", caps=False))
    s.add(lathe([(0.045, oben + 3.2), (0.13, oben + 3.9), (0.1, oben + 4.1), (0.02, oben + 4.2), (0.0, oben + 4.6)], 8, "Schiefergrat", cy=m, cap0=False, cap1=False))
    return s, oben + 4.6


@modell
def turm_fra20():
    """Frankenbergstraße 20, Ecke Waldheimer Straße: helles Eckgeschoss, steiler Schieferstumpf"""
    s, vorn = eckturm(2.67, 2.6, 3.0, "Putzweiss")
    dachstumpf(s, 3.0, 3.0, vorn, 3.1, 4.2, 0.36)
    return s, 8.7


@modell
def turm_fra16():
    """Frankenbergstraße 16: rotes Eckgeschoss mit Steinbändern, steiler Schieferstumpf"""
    a, c = 2.97, 3.2
    s, vorn = eckturm(a, c, 2.6, "Klinkerrot", "Sandstein")
    dachstumpf(s, 2.9, 2.9, vorn, 2.7, 3.5, 0.34)
    return s, 7.6


@modell
def turm_cz13():
    """Clara-Zetkin-Straße 13: weißes Eckgeschoss mit Bogenfenstern, darauf ein Dachgeschoss aus Schiefer mit steilem Helm"""
    s, _ = eckturm(3.2, 2.5, 2.1, "Putzweiss", None, True)
    a, c = 2.5, 2.2
    s.add(loft([eckring(a, c, 2.1), eckring(a, c, 4.3)], "Schiefer", cap0=False, cap1=False))
    for grad, y in ((0, a * math.sqrt(2) - c / 2), (-45, a), (45, a)):
        g = Soup()
        fenster(g, 0 if grad == 0 else math.copysign(c * math.sqrt(2) / 4, -grad), 0, 2.75, 1.1, 1.15, "Fensterrot", None)
        g.v = [L.V((q[0], q[1] + y, q[2])) for q in g.v]
        gedreht(s, g, grad)
    p = [eckring(a, c, 4.25, 0.28), eckring(a, c, 4.45, 0.12), eckring(0.95, 0.85, 7.6)]
    s.add(loft(p, "Schiefer", cap0=True, cap1=True))
    for i in range(5):
        s.add(L.tube([r[i] for r in p], 0.045, 4, "Schiefergrat", caps=False))
    knauf(s, 7.6, 1.7, 0.16)
    return s, 9.3


@modell
def dach_post34():
    """Poststraße 34: zurückgesetztes Glasgeschoss über der Ecke des Klinkerneubaus, weit überstehendes Flachdach"""
    s, a, c = Soup(), 2.5, 2.4
    s.add(loft([eckring(a, c, UNTEN), eckring(a, c, 0.55)], "Klinkerrot", cap0=False, cap1=True))
    s.add(loft([eckring(a - 0.05, c, 0.5), eckring(a - 0.05, c, 1.85)], "Scheibe", cap0=False, cap1=False))
    r = eckring(a, c, 0.55)
    for i in range(5):                    # Pfosten an den Ecken und in den Drittelspunkten
        p, q = r[i], r[(i + 1) % 5]
        n = 3 if i != 0 else 2
        for k in range(n):
            x, y = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
            s.add(box(x - 0.06, y - 0.06, 0.5, x + 0.06, y + 0.06, 1.86, "Turmblech"))
    s.add(loft([eckring(3.3, 3.2, 1.85), eckring(3.4, 3.3, 1.95), eckring(3.4, 3.3, 2.2)], "Turmblech", cap0=True, cap1=True))
    return s, 2.2


@modell
def giebel_sch17():
    """Schillingplatz 17 und 19: steiler Klinkergiebel über der Loggienachse, Zwillingsfenster, rote Bänder und Aufsatz"""
    s = Soup()
    p = [(2.1, 0.0), (2.1, 0.35), (0.42, 3.3), (0.42, 3.75), (0.0, 4.15)]
    umriss(s, p, -0.4, "Klinkergelb")
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.16, z + 0.03) for x, z in p[1:3]], 0.13, 4, "Sandstein"))
        s.add(box(k * 2.05 - 0.2, -0.42, 0.0, k * 2.05 + 0.2, 0.1, 0.55, "Sandstein"))
        fenster(s, k * 0.42, 0.03, 0.45, 0.62, 1.05, "Fensterweiss")
    s.add(box(-0.62, -0.45, 3.2, 0.62, 0.1, 3.34, "Sandstein"))
    s.add(box(-0.56, -0.42, 3.7, 0.56, 0.09, 3.8, "Sandstein"))
    for z, w in ((0.1, 2.1), (1.95, 1.1), (2.4, 0.85)):
        s.add(box(-w, -0.3, z, w, 0.045, z + 0.16, "Klinkerrot"))
    s.add(loft([[(-2.0, y, 0.2), (2.0, y, 0.2), (0, y, 3.3)] for y in (-5.8, -0.4)], "Schiefer"))
    return s, 4.15


@modell
def giebel_hb10():
    """Hainsberger Straße 10b: Dreiecksgiebel aus gelbem Klinker neben der gekappten Ecke, Rundfenster und gestutzte Spitze"""
    s = Soup()
    p = [(2.2, 0.0), (2.2, 0.4), (0.4, 3.2), (0.4, 3.55)]
    umriss(s, p, -0.4, "Klinkergelb")
    for k in (-1, 1):
        s.add(L.tube([(k * x, -0.16, z + 0.03) for x, z in p[1:3]], 0.13, 4, "Sandstein"))
        s.add(box(k * 2.12 - 0.22, -0.42, 0.0, k * 2.12 + 0.22, 0.12, 0.6, "Sandstein"))
    s.add(box(-0.52, -0.45, 3.45, 0.52, 0.1, 3.6, "Sandstein"))
    s.add(box(-2.25, -0.3, 0.0, 2.25, 0.1, 0.18, "Sandstein"))
    g = Soup()
    rundfenster(g, 1.45, 0.32)
    versetzt(s, g, 0.03)
    s.add(loft([[(-2.1, y, 0.2), (2.1, y, 0.2), (0, y, 3.25)] for y in (-5.0, -0.4)], "Schiefer"))
    return s, 3.6


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        s, hoch = fn()
        L.finish(name, [build(s, name, smooth_angle=32)], f"{fn.__doc__.strip()}; Höhe über der Traufe {hoch} m")


if __name__ == "__main__":
    main()
