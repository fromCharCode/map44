"""35. Grundschule, Bünaustraße 12: Hauptbau mit Aufzugsturm und Anbau -> godot/assets/models/loebtau/sued/bau_schule12.glb, bau_anbau12.glb

  blender -b -P tools/loebtau/sued/schule12.py [-- name ...]

Umrisse aus den Hausumringen, Dach und Turm aus dem DOM1 vom 30.11.2024. Die Ostfront, die Osthälfte der Südwand und der Turm sind aus einem Foto des
Stadtarchivs Dresden entzerrt (nur angesehen, Quelle in LICENSES.md); die Kamera passt auf 0 bis 5 Bildpunkte zu Umriss und Höhen. Der Anbau folgt einem
zweiten Foto derselben Reihe. Ohne Schriftzug und Schulzeichen.
ANNAHME: Westseite, Nordgiebel und Westhälfte der Südwand der Schule, Ost- und Südseite des Anbaus, Türen, Figuren in den Portalen nur als Umriss.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import knoten  # noqa: E402
from knoten import NULL, L, Front, Soup, attika, box, build, deckel, flaeche, innen, mantel, mat  # noqa: E402

bauten, MODELLE = knoten.bauten, {}
PUTZ, SAND, ROT, DACH = "SuedSchulputz", "SuedSandstein", "SuedFensterrot", "SuedSchiefer"
# Ostfront von der Südostecke nach Norden: s längs, t dahinter nach Westen
SO, NO, SW, NW = (-2288.3, 888.9), (-2291.1, 851.5), (-2306.6, 890.2), (-2309.4, 852.1)
LANG = math.dist(SO, NO)
U = ((NO[0] - SO[0]) / LANG, (NO[1] - SO[1]) / LANG)
TRAUF, FIRST, FT = 30.8, 38.75, 9.78                                          # Dachkante 0,35 m vor der Wand, First und seine Lage hinter der Ostfront
RIS = (9.5, 23.4)                                                             # Anfang der beiden Risalite, je 5,2 m breit, 1,2 m vor der Wand


def ps(s, t):
    return (SO[0] + U[0] * s + U[1] * t, SO[1] + U[1] * s - U[0] * t)


def stoffe():
    knoten.stoffe()
    mat(SAND, "#8a7a60", 0.9)
    mat(ROT, "#3f191a", 0.55)
    mat(PUTZ, "#d5cebf", 0.92)
    mat(DACH, "#35383d", 0.7)
    mat("SuedKachelblau", "#193246", 0.3)
    mat("SuedTafelrot", "#4c191f", 0.55)
    mat("SuedZink", "#5c6366", 0.45, 0.4)
    mat("SuedZifferblatt", "#d9d8d2", 0.5)
    mat("SuedRahmenweiss", "#cfd0cc", 0.5)


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


class Haus:
    def __init__(self, name):
        self.s, self.ort = Soup(), knoten.ORT[name]

    def front(self, p, q):
        return Front(self.s, self.ort, p, q)

    def eben(self, punkte, m, nach=(0, 0, 1)):
        """Ebenes Vieleck aus (x, z, Höhe), Vorderseite in Richtung nach (Ost, Nord, oben)"""
        v = [L.V((p[0] - self.ort[0], self.ort[1] - p[1], p[2] - NULL)) for p in punkte]
        n = L.V((0, 0, 0))
        for i in range(1, len(v) - 1):
            n = n + (v[i] - v[0]).cross(v[i + 1] - v[0])
        if n.x * nach[0] + n.y * nach[1] + n.z * nach[2] < 0:
            v = v[::-1]
        self.s.face([self.s.vert(p) for p in v], m, None)

    def platte(self, punkte, m, dick=0.1, unten=None):
        """Dachfläche mit Stirnseiten und Untersicht"""
        self.eben(punkte, m)
        tief = [(p[0], p[1], p[2] - dick) for p in punkte]
        self.eben(tief, unten or m, (0, 0, -1))
        cx, cz = (sum(p[i] for p in punkte) / len(punkte) for i in (0, 1))
        for i, a in enumerate(punkte):
            b, c, d = punkte[(i + 1) % len(punkte)], tief[(i + 1) % len(punkte)], tief[i]
            n = (b[1] - a[1], b[0] - a[0])
            if n[0] * ((a[0] + b[0]) / 2 - cx) + n[1] * (cz - (a[1] + b[1]) / 2) < 0:
                n = (-n[0], -n[1])
            self.eben([a, b, c, d], m, (n[0], n[1], 0))


def sprossenfenster(f, a, b, u, o, m, teile, kampf=0.52, t=0.28, rahmen=ROT, spalten=2, reihen=3, leibung=True):
    """Holzfenster: Flügel nebeneinander, Kämpfer, darüber Sprossen. kampf: Lage des Kämpfers als Anteil der Höhe"""
    k = u + (o - u) * kampf
    f.fenster(a, b, u, o, m, t, teile, (k,), rahmen, 0.075, False, leibung)
    w = (b - a) / teile
    for i in range(teile):
        for j in range(1, spalten):
            x = a + w * (i + j / spalten)
            f.kasten(x - 0.017, x + 0.017, k + 0.04, o - 0.07, -t, -t + 0.03, rahmen)
    for j in range(1, reihen):
        h = k + (o - k) * j / reihen
        f.kasten(a + 0.07, b - 0.07, h - 0.017, h + 0.017, -t, -t + 0.028, rahmen)


def bogenfenster(f, a, b, u, o, m, t=0.4, n=8):
    """Rundbogenfenster in einer rechteckigen Aussparung a..b, u..o der Wand: Zwickel, Laibung, Scheibe und Sprossen"""
    r, c = (b - a) / 2, (a + b) / 2
    k = o - r
    pk = [(c - r * math.cos(math.pi * i / n), k + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    y, z = [(p[0], 0.0, p[1]) for p in pk], [(p[0], -t, p[1]) for p in pk]
    auf = lambda q: [(-p[0], p[1], p[2]) for p in q]                          # noqa: E731
    for i in range(n):
        ecke = (a, 0.0, o) if i < n // 2 else (b, 0.0, o)
        flaeche(f.g, auf([y[i], ecke, y[i + 1]])[::-1], m)
        flaeche(f.g, auf([y[i], y[i + 1], z[i + 1], z[i]])[::-1], m)
    flaeche(f.g, auf([(a, 0.0, o), (b, 0.0, o), y[n // 2]])[::-1], m)
    for q in ([(a, 0, u), (a, 0, k), (a, -t, k), (a, -t, u)], [(b, -t, u), (b, -t, k), (b, 0, k), (b, 0, u)], [(a, -t, u), (b, -t, u), (b, 0, u), (a, 0, u)]):
        flaeche(f.g, auf(q)[::-1], m)
    flaeche(f.g, auf([(b, -t, u), *z[::-1], (a, -t, u)]), "GlasHaus", True)
    for i in range(n):                                                       # Rahmen am Bogen
        p, q = z[i], z[i + 1]
        e = [(c + (v[0] - c) * (1 - 0.1 / r), -t + 0.04, k + (v[2] - k) * (1 - 0.1 / r)) for v in (p, q)]
        flaeche(f.g, auf([(p[0], -t + 0.04, p[2]), (q[0], -t + 0.04, q[2]), e[1], e[0]])[::-1], ROT)
    kampf = u + (o - u) * 0.55
    for q in ((a, a + 0.09, u, k), (b - 0.09, b, u, k), (a, b, u, u + 0.09), (c - 0.05, c + 0.05, u, o - 0.08), (a, b, kampf - 0.05, kampf + 0.05)):
        f.kasten(*q, -t, -t + 0.045, ROT)
    for x in (c - r / 2, c + r / 2):
        f.kasten(x - 0.017, x + 0.017, kampf, k + r * 0.8, -t, -t + 0.03, ROT)
    for h in (kampf + (o - kampf) / 3, kampf + (o - kampf) * 2 / 3):
        w = r if h < k else math.sqrt(max(r * r - (h - k) ** 2, 0.0))
        f.kasten(c - w, c + w, h - 0.017, h + 0.017, -t, -t + 0.028, ROT)


def bank(f, a, b, h, m=SAND, d=0.1, dick=0.17):
    f.kasten(a, b, h - dick, h, -0.02, d, m)


def keller(f, a, b, u=17.57, o=18.68):
    """Kellerfenster mit Gitterstäben im Bossensockel"""
    f.laibung(a, b, u, o, 0.3, SAND, 0.06)
    f.feld(a, b, u, o, -0.24, "SuedDunkel")
    n = max(4, round((b - a) / 0.13))
    for i in range(1, n):
        x = a + (b - a) * i / n
        f.kasten(x - 0.012, x + 0.012, u, o, -0.06, -0.035, "SuedAnthrazit")


def wandstueck(f, a, b, og2, og1, eg, kf, bogen=(), sims=True, ecken=(0, 0)):
    """Drei Geschosse über dem Sockel: Fenster (Anfang, Ende, Flügel), blaues Kachelband, Sandsteingurt, Gesims"""
    loecher = [(q[0], q[1], 28.13, 30.41) for q in og2] + [(q[0], q[1], 24.15, 26.88) for q in og1] + [(q[0], q[1], 20.15, 22.72) for q in eg] + [(q[0], q[1], 24.15, 26.72) for q in bogen]
    f.wand(a, b, 18.75, 31.02, loecher, PUTZ)
    a0, b0 = a - 0.06 * ecken[0], b + 0.06 * ecken[1]                       # der Sockel steht vor und läuft um die Hausecke
    f.wand(a0, b0, 16.2, 18.75, [(q[0], q[1], 17.57, 18.68) for q in kf], "Sockelstein", 0.06)
    f.kasten(a0, b0, 18.72, 18.77, -0.02, 0.062, SAND)
    for q in kf:
        keller(f, *q)
    for q in og2:
        sprossenfenster(f, q[0], q[1], 28.13, 30.41, PUTZ, q[2], 0.5)
    for q in og1:
        sprossenfenster(f, q[0], q[1], 24.15, 26.88, PUTZ, q[2], 0.47)
    for q in eg:
        sprossenfenster(f, q[0], q[1], 20.15, 22.72, PUTZ, q[2], 0.5)
    for q in bogen:
        bogenfenster(f, q[0], q[1], 24.15, 26.72, PUTZ)
    if og2:
        bank(f, min(q[0] for q in og2) - 0.1, max(q[1] for q in og2) + 0.1, 28.13)
    for q in [*og1, *bogen]:
        bank(f, q[0] - 0.03, q[1] + 0.03, 24.15)
        f.kasten(q[0], q[1], 23.1, 23.17, -0.02, 0.05, "SuedZink")          # Verdachung des Brüstungsfelds
        f.feld(q[0] + 0.06, q[1] - 0.06, 23.2, 23.95, 0.012, "SuedPutzhell")
    f.kasten(a, b, 27.12, 27.62, -0.02, 0.035, "SuedKachelblau")
    f.kasten(a, b, 26.96, 27.12, -0.02, 0.12, PUTZ)
    f.kasten(a, b, 27.12, 27.135, 0.03, 0.13, "SuedZink")
    f.kasten(a, b, 19.92, 20.15, -0.02, 0.13, SAND)
    if sims:
        f.kasten(a, b, 30.45, 30.6, -0.02, 0.15, PUTZ)
        f.kasten(a, b, 30.6, 30.77, -0.02, 0.3, PUTZ)


def rinne(f, a, b, h=30.76, d=0.42):
    f.rohr([(a, d, h), (b, d, h)], 0.085, "SuedZink", 6)


def fallrohr(f, s, o=30.6, u=17.3, y=0.17):
    f.rohr([(s, 0.4, o + 0.12), (s, y, o - 0.35), (s, y, u)], 0.055, "SuedZink", 6)


def figur(f, s, y, u, o):
    """Sandsteinfigur vor dem Portalpfeiler, nur der Umriss"""
    h = o - u
    f.kasten(s - 0.26, s + 0.26, u - 0.22, u, y - 0.1, y + 0.26, SAND)
    f.kasten(s - 0.2, s + 0.2, u - 0.4, u - 0.22, y - 0.1, y + 0.16, SAND)
    k = Soup()
    k.add(L.lathe([(0.17, u), (0.15, u + h * 0.3), (0.19, u + h * 0.48), (0.16, u + h * 0.6), (0.22, u + h * 0.76), (0.09, u + h * 0.83)], 8, SAND))
    k.add(L.lathe([(0.05, u + h * 0.82), (0.115, u + h * 0.88), (0.12, u + h * 0.93), (0.05, u + h)], 8, SAND))
    k.v = [L.V((v.x - s, v.y * 0.75 + y + 0.08, v.z)) for v in k.v]
    f.g.add(k)
    f.rohr([(s - 0.2, y + 0.1, u + h * 0.75), (s - 0.25, y + 0.16, u + h * 0.56), (s - 0.08, y + 0.24, u + h * 0.52)], 0.05, SAND, 5)
    f.rohr([(s + 0.2, y + 0.1, u + h * 0.75), (s + 0.26, y + 0.12, u + h * 0.55), (s + 0.2, y + 0.2, u + h * 0.4)], 0.05, SAND, 5)


def risalit(h, s0):
    """Vorbau 5,2 m breit: Portal, drei schmale Fensterbahnen in zwei Lagen, Fensterband unter dem Walm"""
    b, vor = 5.2, 1.2
    f = h.front(ps(s0, -vor), ps(s0 + b, -vor))
    bahn = [(0.74, 1.74), (2.1, 3.1), (3.46, 4.46)]
    tuer = (1.7, 3.5)
    lo = [(0.56, 4.64, 30.12, 31.83)] + [(p, q, u, o) for p, q in bahn for u, o in ((26.13, 28.78), (22.13, 24.62))] + [(*tuer, 17.86, 20.37)]
    f.wand(0, b, 16.2, 32.3, lo, PUTZ)
    f.fenster(0.56, 4.64, 30.12, 31.83, PUTZ, 0.25, 5, (30.9,), ROT, 0.08)
    for p, q in bahn:
        for u, o in ((26.13, 28.78), (22.13, 24.62)):
            f.laibung(p, q, u, o, 0.5, PUTZ)
            f.feld(p, p + 0.14, u, o, -0.455, PUTZ)
            f.feld(q - 0.14, q, u, o, -0.455, PUTZ)
            sprossenfenster(f, p + 0.12, q - 0.12, u, o, PUTZ, 1, 0.68, 0.5, leibung=False, spalten=1, reihen=1)
            f.kasten(p - 0.02, q + 0.02, u - 0.06, u, -0.05, 0.05, "SuedZink")
        for x, y0, y1, d in ((p + 0.06, 24.8, 25.95, 0.03), (p + 0.2, 25.62, 25.9, 0.075), (p + 0.2, 24.72, 24.95, 0.075)):      # Schmuckfeld zwischen den Lagen
            f.kasten(x, p + q - x, y0, y1, -0.02, d, PUTZ)
    f.kasten(-0.02, b + 0.02, 29.85, 30.0, -0.02, 0.12, PUTZ)
    f.kasten(-0.06, b + 0.06, 30.0, 30.1, -0.02, 0.24, PUTZ)
    f.kasten(-0.08, b + 0.08, 30.1, 30.12, -0.02, 0.26, "SuedZink")
    f.kasten(-0.3, b + 0.3, 31.86, 31.95, -0.02, 0.32, PUTZ, True)
    # Portal: Sandstein um die Tür, vorgesetzte Pfeiler mit Figuren, Verdachung
    f.wand(0.3, b - 0.3, 17.4, 20.68, [(*tuer, 17.86, 20.37)], SAND, 0.1)
    for x in (0.3, b - 0.3):
        stirnseite(f, x, 17.4, 20.68, 0.0, 0.1, x < 1)
    f.laibung(*tuer, 17.86, 20.37, 0.45, SAND, 0.1)
    f.feld(*tuer, 17.86, 20.37, -0.35, ROT)
    for x in (1.7, 2.6):
        f.kasten(x + 0.1, x + 0.8, 18.0, 18.75, -0.36, -0.3, ROT)
        f.feld(x + 0.16, x + 0.74, 18.95, 20.1, -0.33, "SuedDunkel")
        for i in range(5):
            f.kasten(x + 0.2 + i * 0.12, x + 0.22 + i * 0.12, 18.95, 20.1, -0.34, -0.3, "SuedAnthrazit")
        f.kasten(x + 0.16, x + 0.74, 19.5, 19.53, -0.34, -0.295, "SuedAnthrazit")
    f.kasten(2.575, 2.625, 17.9, 20.33, -0.36, -0.29, ROT)
    f.kasten(2.68, 2.7, 18.7, 19.0, -0.3, -0.24, "SuedBronze")
    for x in (0.5, 4.0):
        f.kasten(x, x + 0.7, 17.0, 20.45, 0.0, 0.42, SAND)
        f.kasten(x - 0.06, x + 0.76, 20.3, 20.5, 0.0, 0.5, SAND)
        figur(f, x + 0.35, 0.42, 18.95, 20.25)
    f.kasten(-0.2, b + 0.2, 20.5, 20.72, -0.02, 0.6, SAND, True)
    f.kasten(-0.35, b + 0.35, 20.72, 20.86, -0.02, 0.78, SAND, True)
    f.kasten(-0.38, b + 0.38, 20.86, 20.95, -0.02, 0.82, "SuedZink", True)
    f.g.add(box(-(b + 0.3), 0.0, 20.95, 0.3, 0.6, 21.02, "SuedZink", skip=("nz",)))
    f.kasten(3.72, 3.86, 19.5, 19.85, 0.1, 0.24, "SuedAnthrazit")               # Leuchte und Klingel
    f.kasten(3.74, 3.84, 18.9, 19.15, 0.1, 0.13, "SuedAnthrazit")
    for i in range(4):
        f.kasten(1.25, 3.95, 16.6, 17.86 - 0.14 * i, 0.0, 0.75 + 0.33 * i, "Sandsteingrau")
    for x in (0.55, 3.95):
        f.kasten(x, x + 0.7, 16.6, 17.8, 0.4, 2.1, "Sandsteingrau")
    f.wand(-0.04, b + 0.04, 16.2, 17.7, [(0.3, b - 0.3, 16.0, 17.8)], "SuedGrausockel", 0.04)
    f.fertig()
    for p, q in ((ps(s0, 1.4), ps(s0, -vor)), (ps(s0 + b, -vor), ps(s0 + b, 1.4))):
        f = h.front(p, q)
        f.wand(0, f.l, 16.2, 32.3, [], PUTZ)
        f.wand(-0.04, f.l + 0.04, 16.2, 17.7, [], "SuedGrausockel", 0.04)
        a, e = (1.4, f.l) if p == ps(s0, 1.4) else (0.0, 1.2)
        f.kasten(a, e, 29.85, 30.0, -0.02, 0.12, PUTZ)
        f.kasten(a, e, 30.0, 30.1, -0.02, 0.24, PUTZ)
        f.kasten(a, e, 30.1, 30.12, -0.02, 0.26, "SuedZink")
        f.fertig()
    # Walm: Traufe 0,42 m vor den Wänden, First läuft in das Hauptdach
    o, tr, k = 0.42, 31.95, 0.68
    halb = b / 2 + o
    fh = tr + halb * k
    haupt = lambda v: (v - TRAUF) / NEIG - 0.35                               # noqa: E731
    m, v0 = s0 + b / 2, -vor - o
    links = [ps(s0 - o, v0), ps(s0 - o, haupt(tr)), ps(m, haupt(fh)), ps(m, v0 + halb)]
    rechts = [ps(s0 + b + o, v0), ps(s0 + b + o, haupt(tr)), ps(m, haupt(fh)), ps(m, v0 + halb)]
    for q in (links, rechts):
        h.platte([(*q[0], tr), (*q[1], tr), (*q[2], fh), (*q[3], fh)], DACH, 0.09)
    h.platte([(*links[0], tr), (*rechts[0], tr), (*links[3], fh)], DACH, 0.09)
    f = h.front(ps(s0 - o, v0), ps(s0 + b + o, v0))
    rinne(f, 0, f.l, tr - 0.03, 0.06)
    f.fertig()


NEIG = (FIRST - TRAUF) / (FT + 0.35)


def stirnseite(f, s, u, o, y0, y1, links):
    r = [(-s, y0, u), (-s, y0, o), (-s, y1, o), (-s, y1, u)]
    flaeche(f.g, r[::-1] if links else r, SAND)


def hauptdach(h):
    e = 0.35
    s1, s2 = 7.85, 31.2                                                       # Enden des Firsts
    a, b, c, d = ps(-e, -e), ps(LANG + e, -e), ps(LANG + 1.12, 18.35 + e), ps(-e, 18.35 + e)
    r1, r2 = ps(s1, FT), ps(s2, FT)
    tief = [(*q, TRAUF) for q in (a, b, c, d)]
    r1, r2 = (*r1, FIRST), (*r2, FIRST)
    h.eben([tief[0], tief[1], r2, r1], DACH)
    h.eben([tief[1], tief[2], r2], DACH)
    h.eben([tief[2], tief[3], r1, r2], DACH)
    h.eben([tief[3], tief[0], r1], DACH)
    for p, q in ((a, b), (b, c), (c, d), (d, a)):                              # Dachkante
        f = h.front(p, q)
        f.feld(0, f.l, TRAUF - 0.12, TRAUF, 0.0, "SuedZink")
        f.fertig()
    h.eben([(*q, TRAUF - 0.12) for q in (a, b, c, d)], PUTZ, (0, 0, -1))
    for p, q in ((r1, tief[0]), (r1, tief[3]), (r2, tief[1]), (r2, tief[2]), (r1, r2)):     # Grate und First
        v = [(p[0] - h.ort[0], h.ort[1] - p[1], p[2] - NULL + 0.02), (q[0] - h.ort[0], h.ort[1] - q[1], q[2] - NULL + 0.02)]
        h.s.add(L.tube(v, 0.09, 5, DACH))
    # Schleppdach über der Westseite: 0,37 m Anstieg je Meter, trifft das Hauptdach 5,8 m hinter der Westwand
    w0, w1, t1, h0, h1 = 6.1, 34.6, 12.87, 33.85, 35.99
    h.platte([(*ps(w0 - 0.2, 18.7), h0), (*ps(w1 + 0.2, 18.7), h0), (*ps(w1 + 0.2, t1), h1), (*ps(w0 - 0.2, t1), h1)], DACH, 0.12, PUTZ)
    for x, sinn in ((w0, 1), (w1, -1)):
        h.eben([(*ps(x, 18.35), 30.6), (*ps(x, 18.35), h0), (*ps(x, t1), h1)], DACH, (-U[0] * sinn, U[1] * sinn, 0))
    # Gaube zwischen den Risaliten
    g0, g1, gt, go = 14.75, 22.3, 0.9, 33.5
    f = h.front(ps(g0, gt), ps(g1, gt))
    q = [(15.1, 16.0, 1), (16.4, 19.75, 4), (20.15, 21.8, 2)]
    f.wand(0, f.l, 31.3, go, [(x - g0, y - g0, 32.0, 33.0) for x, y, _ in q], "SuedZink")
    for x, y, n in q:
        sprossenfenster(f, x - g0, y - g0, 32.0, 33.0, "SuedZink", n, 0.02, 0.1, reihen=3)
    f.fertig()
    ge = (go + 0.05 - 0.3 * (gt - 0.3) - TRAUF - 0.35 * NEIG) / (NEIG - 0.3)
    gk = go + 0.05 + 0.3 * (ge - gt + 0.3)
    h.platte([(*ps(g0, gt - 0.3), go + 0.05), (*ps(g1 + 0.2, gt - 0.3), go + 0.05), (*ps(g1 + 0.2, ge), gk), (*ps(g0, ge), gk)], DACH, 0.12)
    h.eben([(*ps(g1, gt), 31.3), (*ps(g1, gt), go), (*ps(g1, ge), gk)], DACH, (U[0], -U[1], 0))
    # zwei Lüfter auf dem First
    for x in (9.4, 29.2):
        for p, r, u, o in ((0.85, 0.75, 37.6, 39.15), (1.25, 1.15, 39.05, 39.15)):
            ecke = [ps(x - p, FT - r), ps(x + p, FT - r), ps(x + p, FT + r), ps(x - p, FT + r)]
            mantel(h.s, h.ort, ecke, u, o, "SuedAnthrazit")
        h.eben([(*q, 39.05) for q in ecke], "SuedAnthrazit", (0, 0, -1))
        oben = [ps(x - 0.5, FT), ps(x + 0.5, FT)]
        h.eben([(*ecke[0], 39.15), (*ecke[1], 39.15), (*oben[1], 39.75), (*oben[0], 39.75)], DACH)
        h.eben([(*ecke[2], 39.15), (*ecke[3], 39.15), (*oben[0], 39.75), (*oben[1], 39.75)], DACH)
        h.eben([(*ecke[1], 39.15), (*ecke[2], 39.15), (*oben[1], 39.75)], DACH)
        h.eben([(*ecke[3], 39.15), (*ecke[0], 39.15), (*oben[0], 39.75)], DACH)
    # Schneefang der Ostseite
    for x0, x1 in ((0.3, 9.0), (28.9, 37.2)):
        for t, dh in ((0.05, 0.12), (0.05, 0.24)):
            z = TRAUF + NEIG * (t + 0.35) + dh
            p, q = ps(x0, t), ps(x1, t)
            h.s.add(L.tube([(p[0] - h.ort[0], h.ort[1] - p[1], z - NULL), (q[0] - h.ort[0], h.ort[1] - q[1], z - NULL)], 0.018, 4, "SuedZink"))


def turm(h):
    """Aufzugsturm mit dunkelroten Tafeln vor der Südwand, dazwischen der verglaste Übergang"""
    a, b, t0, t1, o = -3.95, -0.95, 8.9, 11.75, 35.0
    ecken = [ps(a, t0), ps(b, t0), ps(b, t1), ps(a, t1)]
    f = h.front(ecken[0], ecken[1])
    q = [(0.72, 2.22, 33.2 - 0.2 - v[0], 33.2 - 0.2 - v[1]) for v in ((2.06, 0.0), (6.12, 2.76), (10.12, 6.76), (14.12, 10.76))]
    f.tafeln(0, f.l, 16.4, o, q, "SuedTafelrot", 3.4, 1.36, 17.4)
    for w in q:
        f.fenster(*w, "SuedTafelrot", 0.12, 1, (), "SuedRahmen", 0.05)
        f.kasten(w[0] - 0.04, w[1] + 0.04, w[2] - 0.05, w[2], -0.02, 0.05, "SuedRahmen")
    f.fertig()
    for p, r in ((ecken[1], ecken[2]), (ecken[2], ecken[3]), (ecken[3], ecken[0])):
        f = h.front(p, r)
        f.tafeln(0, f.l, 16.4, o, [], "SuedTafelrot", 3.4, 1.36, 17.4)
        f.fertig()
    for i in range(4):
        f = h.front(ecken[i], ecken[(i + 1) % 4])
        attika(f, -0.04, f.l + 0.04, o, 0.25, hoch=0.08)
        f.fertig()
    deckel(h.s, h.ort, ecken, o - 0.1, "SuedKies")
    # Übergang: vier Glasfelder zwischen Blechbändern, oben in das Walmdach geführt
    v0, v1, ende = 9.5, 11.4, 3.3
    for p, r in ((ps(b, v0), ps(ende, v0)), (ps(ende, v1), ps(b, v1))):
        f = h.front(p, r)
        s0, s1 = (0.0, 0.95) if p == ps(b, v0) else (f.l - 0.95, f.l)
        for u, w in ((17.5, 18.6), (19.15, 22.5), (23.1, 26.6), (27.1, 30.4)):
            f.feld(s0, s1, u, w, -0.08, "GlasHaus", True)
            for x in (s0, s1 - 0.06):
                f.kasten(x, x + 0.06, u, w, -0.09, 0.0, "SuedBlech")
        for u, w in ((16.4, 17.5), (18.6, 19.15), (22.5, 23.1), (26.6, 27.1), (30.4, 31.1)):
            f.feld(s0, s1, u, w, 0.0, "SuedBlech")
        f.feld(0, f.l, 31.1, 33.7, -0.08, "GlasHaus", True)
        for x in (0.0, 0.95, 1.95, 2.95, f.l - 0.06):
            f.kasten(x, x + 0.06, 31.1, 33.7, -0.09, 0.0, "SuedBlech")
        f.kasten(0, f.l, 32.35, 32.41, -0.09, -0.02, "SuedBlech")
        f.kasten(0, f.l, 33.7, 34.3, -0.1, 0.02, "SuedBlech")
        f.fertig()
    deckel(h.s, h.ort, [ps(b, v0), ps(ende, v0), ps(ende, v1), ps(b, v1)], 34.3, "SuedKies")
    f = h.front(ps(ende, v0), ps(ende, v1))
    f.feld(0, f.l, 33.0, 34.3, 0.0, "SuedBlech")
    f.fertig()


@modell
def bau_schule12():
    """35. Grundschule, Bünaustraße 12: Putzbau mit Sandsteinsockel, blauem Kachelband, zwei Portalrisaliten und Schieferwalm, dazu der dunkelrote Aufzugsturm mit Glasübergang"""
    h = Haus("bau_schule12")
    sued = {"og2": [(1.35, 3.1, 2), (3.79, 6.19, 3), (6.88, 8.64, 2)], "og1": [(1.46, 3.17, 2), (3.9, 6.3, 3), (7.0, 8.75, 2)]}
    kf = [(1.92, 2.84), (4.5, 5.86), (7.44, 8.39)]
    f = h.front(SO, NO)
    wandstueck(f, 0.0, RIS[0], sued["og2"], sued["og1"], sued["og1"], kf, ecken=(1, 0))
    wandstueck(f, RIS[0] + 5.2, RIS[1], [(15.4, 17.0, 2), (17.66, 20.03, 3), (20.77, 22.43, 2)], [], [(15.45, 17.15, 2), (17.84, 20.18, 3), (20.92, 22.6, 2)],
               [(15.9, 16.9), (18.4, 19.7), (21.2, 22.2)], [(15.4, 17.0), (18.18, 19.84), (20.95, 22.55)])
    dreh = lambda q: [(LANG - w[1], LANG - w[0], *w[2:]) for w in q[::-1]]     # noqa: E731
    wandstueck(f, RIS[1] + 5.2, LANG, dreh(sued["og2"]), dreh(sued["og1"]), dreh(sued["og1"]), dreh(kf), ecken=(0, 1))
    for a, b in ((-0.4, 9.1), (15.1, 23.0), (29.0, LANG + 0.4)):
        rinne(f, a, b)
    for s in (0.3, 9.2, 23.1, LANG - 0.25):
        fallrohr(f, s)
    # Uhr und Tafel an der Südostecke
    f.g.add(L.tube([(-0.95, 0.5, 20.75), (-1.15, 0.5, 20.75)], 0.34, 16, "SuedAnthrazit"))
    for x, q in ((0.945, -1), (1.155, 1)):
        k = [(-x, 0.5 + 0.29 * math.cos(math.tau * i / 16), 20.75 + 0.29 * math.sin(math.tau * i / 16)) for i in range(16)]
        flaeche(f.g, k if q < 0 else k[::-1], "SuedZifferblatt")
        f.g.add(box(-x - 0.012, 0.485, 20.75, -x + 0.012, 0.515, 20.98, "SuedDunkel"))
        f.g.add(box(-x - 0.012, 0.5, 20.735, -x + 0.012, 0.66, 20.765, "SuedDunkel"))
    f.kasten(1.03, 1.07, 20.72, 20.78, 0.0, 0.2, "SuedAnthrazit")
    f.kasten(0.7, 0.99, 18.82, 19.72, 0.0, 0.03, "SuedOcker")
    f.fertig()
    for s0 in RIS:
        risalit(h, s0)
    # Südwand, s ab der Südwestecke: Osthälfte nach dem Foto, Westhälfte gespiegelt
    f = h.front(SW, SO)
    m = lambda a, b: (f.l - b, f.l - a, 1)                                    # noqa: E731
    wandstueck(f, 0.0, f.l, [m(7.42, 8.87), m(12.4, 13.85)], [m(7.64, 9.4), m(12.4, 14.1)], [m(7.64, 9.4), m(12.4, 14.1)], [], ecken=(1, 1))
    rinne(f, -0.4, f.l - 11.5)
    rinne(f, f.l - 9.4, f.l + 0.4)
    f.fertig()
    # Westseite: gleiche Höhen, dazu das Fensterband im Schleppdach
    f = h.front(NW, SW)
    achse = [(2.3 + 4.2 * i, 4.7 + 4.2 * i, 3) for i in range(8)]
    wandstueck(f, 0.0, f.l, achse, achse, achse, [(a + 0.6, b - 0.6) for a, b, _ in achse], sims=False, ecken=(1, 1))
    g0, g1 = f.l - 34.6, f.l - 6.1
    band = [(a + 0.2, b - 0.2, 3) for a, b, _ in achse if a > g0 + 0.2 and b < g1]
    f.wand(g0, g1, 31.02, 33.95, [(a, b, 31.9, 33.3) for a, b, _ in band], PUTZ)
    for a, b, n in band:
        sprossenfenster(f, a, b, 31.9, 33.3, PUTZ, n, 0.45, 0.2, reihen=2)
        bank(f, a - 0.05, b + 0.05, 31.9, "SuedZink", 0.06, 0.05)
    for a, b in ((0.0, g0), (g1, f.l)):
        f.kasten(a, b, 30.6, 30.77, -0.02, 0.3, PUTZ)
        rinne(f, a, b)
    rinne(f, g0 - 0.2, g1 + 0.2, 33.78, 0.42)
    f.fertig()
    f = h.front(NO, NW)
    wandstueck(f, 0.0, f.l, [(3.2, 4.8, 2), (8.0, 10.4, 3), (13.4, 15.0, 2)], [], [], [], ecken=(1, 1))
    rinne(f, -0.4, f.l + 0.4)
    f.fertig()
    hauptdach(h)
    turm(h)
    mantel(h.s, h.ort, innen([SO, NO, NW, SW], 2.4), 17.6, 30.5, "SuedDunkel")
    return h.s


# ------------------------------------------------------------------ Anbau: Obergeschoss kragt über das Erdgeschoss aus
A = [(-2228.43, 914.59), (-2243.21, 915.72), (-2241.85, 933.66), (-2246.77, 934.03), (-2246.03, 943.74), (-2241.12, 943.37), (-2226.34, 942.26)]
A0, A1, A2 = 16.75, 19.65, 25.0                                                # Gelände, Unterkante der Tafeln, Dachkante


@modell
def bau_anbau12():
    """Anbau der 35. Grundschule von 2021: geschlossenes Obergeschoss aus dunkelroten Tafeln, weiße Felder mit Fenstern, unten Putz und eine Glasecke"""
    h = Haus("bau_anbau12")
    s, ort = h.s, h.ort
    na, nw, w1, w2, w3, s1, so = A
    weiss, tafel = "SuedWeiss", "SuedTafelrot"

    def oben(p, q, feld=None, fenster=()):
        """Obergeschoss einer Seite: Tafeln, darin ein weißes Putzfeld mit Fenstern"""
        f = h.front(p, q)
        f.tafeln(0, f.l, A1, A2, [feld] if feld else [*[w[:4] for w in fenster]], tafel, 2.46, 1.29, A1)
        if feld:
            f.laibung(*feld, 0.05, tafel)
            f.wand(*feld, [w[:4] for w in fenster], weiss, -0.05)
        for w in fenster:
            f.laibung(*w[:4], 0.2, weiss if feld else tafel, -0.05)
            f.fenster(*w[:4], weiss, 0.22, w[4], (w[3] - 0.55,) if w[4] > 1 else (), "SuedRahmenweiss", 0.07, leibung=False)
        attika(f, -0.03, f.l + 0.03, A2, 0.3, hoch=0.07)
        f.fertig()

    # Nordseite zum Schulhof: weißes Feld von 2,3 bis 12,7 m, Fenster 8,6 bis 12,0 m
    oben(na, nw, (2.3, 12.67, 21.35, 23.7), [(8.56, 12.04, 21.6, 23.45, 3)])
    oben(nw, w1, (3.74, 11.3, 21.3, 23.6), [(4.2 + 1.75 * i, 5.3 + 1.75 * i, 21.55, 23.35, 1) for i in range(4)])
    oben(w1, w2)
    oben(w2, w3, (2.2, 7.6, 21.35, 23.7), [(2.6, 7.2, 21.6, 23.45, 4)])
    oben(w3, s1)
    oben(s1, so, (2.3, 12.5, 21.35, 23.7), [(2.8, 6.2, 21.6, 23.45, 3), (8.6, 12.0, 21.6, 23.45, 3)])
    oben(so, na, (3.0, 24.6, 21.35, 23.7), [(3.6 + 5.3 * i, 7.0 + 5.3 * i, 21.6, 23.45, 3) for i in range(4)])
    deckel(s, ort, A, A2 - 0.12, "SuedKies")
    for d in knoten.dreiecke(A):
        h.eben([(*p, A1) for p in d], weiss, (0, 0, -1))
    # Erdgeschoss: Putz bis 8,5 m, dann eine zurückgesetzte Glasecke; die Westwand steht 1,3 m zurück
    ux, uz = (nw[0] - na[0]) / math.dist(na, nw), (nw[1] - na[1]) / math.dist(na, nw)
    e = lambda a, t: (na[0] + ux * a - uz * t, na[1] + uz * a - ux * t)              # noqa: E731, F811
    lang = math.dist(nw, s1)
    p = [e(0, 0), e(8.5, 0), e(8.5, 1.3), e(13.4, 1.3), e(13.4, 7.0), e(13.4, lang), e(0, lang)]
    f = h.front(p[0], p[1])
    f.wand(0, f.l, A0 + 0.25, A1, [], weiss)
    f.wand(0, f.l, 15.8, A0 + 0.25, [], "SuedGrausockel", -0.02)
    f.fertig()
    f = h.front(p[1], p[2])
    f.wand(0, f.l, A0 + 0.05, A1, [], weiss)
    f.wand(0, f.l, 15.8, A0 + 0.05, [], "SuedGrausockel")
    f.fertig()
    for a, b, n in ((p[2], p[3], 4), (p[3], p[4], 4)):
        f = h.front(a, b)
        f.fenster(0, f.l, A0 + 0.05, A1, weiss, 0.05, n, (A0 + 2.25,), "SuedRahmenweiss", 0.08, leibung=False)
        f.wand(0, f.l, 15.8, A0 + 0.05, [], "SuedGrausockel")
        f.fertig()
    f = h.front(p[4], p[5])
    q = [(12.5, 14.0, A0 + 0.05, A0 + 2.3)]
    f.wand(0, f.l, A0 + 0.25, A1, q, weiss)
    f.wand(0, f.l, 15.8, A0 + 0.25, q, "SuedGrausockel", -0.02)
    f.fenster(*q[0], weiss, 0.15, 2, (), "SuedRahmenweiss", 0.08)
    f.fertig()
    for a, b in ((p[5], p[6]), (p[6], p[0])):
        f = h.front(a, b)
        n = int(f.l // 4.6)
        q = [(1.2 + 4.6 * i, 3.6 + 4.6 * i, A0 + 0.9, A0 + 2.4) for i in range(n)]
        f.wand(0, f.l, A0 + 0.25, A1, q, weiss)
        f.wand(0, f.l, 15.8, A0 + 0.25, [], "SuedGrausockel", -0.02)
        for w in q:
            f.fenster(*w, weiss, 0.18, 2, (), "SuedRahmenweiss", 0.07)
        f.fertig()
    for x, z in ((w3[0] + 0.4, w3[1] - 0.4),):                                 # Stütze unter dem auskragenden Westteil, auf dem Foto nur verdeckt
        s.add(box(x - 0.12 - ort[0], ort[1] - z - 0.12, 15.8 - NULL, x + 0.12 - ort[0], ort[1] - z + 0.12, A1 - NULL, "SuedAnthrazit", skip=("nz", "pz")))
    mantel(s, ort, innen(A, 2.0), A1 + 0.1, A2 - 0.4, "SuedDunkel")
    mantel(s, ort, innen([p[0], p[1], e(8.5, 4.0), e(13.4, 4.0), p[5], p[6]], 2.0), 16.0, A1, "SuedDunkel")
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
