"""Einzelstücke der Parks und des Straßenraums in Löbtau Süd -> godot/assets/models/loebtau/sued/pk_*.glb

  blender -b -P tools/loebtau/sued/parkstuecke.py [-- name ...]

Gestalt nach Bildern in Veröffentlichungen der Landeshauptstadt Dresden (Broschüren zur Stadterneuerung Löbtau und Weißeritzgrünzug, Ausstellungstafeln
Volksbadgarten 2018, Seite zum Rathauspark). Die Bilder dienten nur zur Ansicht. Lage und Höhe aus Luftbild, DOM1 und OpenStreetMap (parks.py).
pk_stufen steht in Weltmaßen, Ursprung stufen.MITTE in der Höhe des Vorplatzes; pk_muehlrad hat den Ursprung in der Nabe. Alle anderen Stücke haben
ihn auf dem Boden, Vorderseite +Y in Blender (Godot -Z). pk_haltedach nach Fotos bei Wikimedia Commons (Kategorie
Zentralhaltestelle Kesselsdorfer Straße, Dresden, nur angesehen) und DOM1, pk_bahnsteigdach nur nach DOM1 und Luftbild.
ANNAHME: Stützenraster und Lage der Glaswände am Haltestellendach, Stützen des Bahnsteigdachs, Aufbau der Schornsteine, des Zeltdachs, der kleinen
Schutzdächer und der Paketstation, Form der Schautafeln, Findlinge und Beetwände, Einzelheiten der Maschinen.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
sys.path.insert(0, HERE)
import furniture_lib as L  # noqa: E402
import stufen  # noqa: E402
from furniture_lib import Soup, box, build, cbox, cyl, lathe, loft, mat, tube  # noqa: E402

L.OUT = os.path.join(ROOT, "godot", "assets", "models", "loebtau", "sued")
L.NOPREVIEW = True
MODELLE = {}


def modell(fn):
    MODELLE[fn.__name__] = fn
    return fn


def stoffe():
    mat("Beton", "#b9b2a2", 0.88)
    mat("Findling", "#8d8a83", 0.92)
    mat("Sandstein", "#b7a384", 0.9)
    mat("Verzinkt", "#8f9396", 0.5, 0.7)
    mat("Tafel", "#cfcabb", 0.45)
    mat("Tafelbild", "#8a8f86", 0.45)
    mat("Eisen", "#3a2c26", 0.75, 0.4)
    mat("Rost", "#8a4526", 0.9, 0.1)
    mat("Edelstahl", "#b3b6b7", 0.35, 0.85)
    mat("Maschinengelb", "#cfa61d", 0.5)
    mat("Koralle", "#c9604a", 0.6)
    mat("Aqua", "#8fb0b4", 0.55)
    mat("Weiss", "#e2e2de", 0.5)
    mat("FelsBlau", "#7fa3b8", 0.85)
    mat("FelsHell", "#b9c6ca", 0.85)
    mat("BankBlau", "#2f62a8", 0.5)
    mat("Griff", "#b5532f", 0.6)
    mat("ZelleViolett", "#33246a", 0.4)
    mat("ZellePink", "#8c2a78", 0.4)
    mat("ZelleOrange", "#b3622a", 0.4)
    mat("Scheibe", "#1d2226", 0.12)
    mat("Solar", "#131c33", 0.15, 0.3)
    mat("GeraetBlau", "#3f86bd", 0.45)
    mat("Sprungtuch", "#1c1d1f", 0.85)
    mat("Holz", "#a07d52", 0.8)
    mat("Erde", "#5b4b3b", 0.95)
    mat("Dachblech", "#a9aeb0", 0.55, 0.3)
    mat("Leuchtband", "#e6e4da", 0.4, emit="#fff1d6")
    mat("Schlotblech", "#4a4d4f", 0.55, 0.5)
    mat("Schlotziegel", "#8a5140", 0.9)
    mat("Zeltplane", "#dcdcd6", 0.85, double=True)
    mat("Automatengelb", "#d9a514", 0.5)
    mat("Trapezblech", "#8e9294", 0.6, 0.3)
    glas = mat("Glaswand", "#a9bcbb", 0.08, double=True)
    if glas is not None:                                # durchsichtig, in glTF alphaMode BLEND
        glas.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.24
        glas.surface_render_method = "BLENDED"


@modell
def pk_stufen():
    """Gebogene Sitzstufen am Ebertplatz, drei Reihen aus hellem Beton"""
    s, linie = Soup(), stufen.kurve(stufen.KANTE)
    lage = lambda q, h: (q[0] - stufen.MITTE[0], -(q[1] - stufen.MITTE[1]), h)      # noqa: E731
    for innen, aussen, oben, von, bis in stufen.REIHEN:
        a, b = (stufen.versatz(linie, w)[von:len(linie) - bis] for w in (innen, aussen))
        s.add(loft([[lage(p, -0.4), lage(p, oben - 0.03), lage(((p[0] * 0.97 + q[0] * 0.03), (p[1] * 0.97 + q[1] * 0.03)), oben), lage(q, oben), lage(q, -0.4)] for p, q in zip(a, b)], "Beton"))
    return s


@modell
def pk_findling():
    """Sitzstein: rundlicher Block, 0,85 x 0,6 x 0,48 m"""
    s, n = Soup(), 10
    rau = lambda i, k: 1.0 + 0.09 * math.sin(i * 2.4 + k * 1.7) + 0.05 * math.sin(i * 4.1 + k * 3.3)      # noqa: E731
    ringe = []
    for k, (r, z) in enumerate(((0.93, -0.15), (1.0, 0.1), (0.95, 0.3), (0.72, 0.44), (0.34, 0.48))):
        ringe.append([(0.43 * r * rau(i % n, k) * math.cos(i * math.tau / n), 0.3 * r * rau(i % n, k) * math.sin(i * math.tau / n), z) for i in range(n)])
    s.add(loft(ringe, "Findling", cap0=False))
    return s


@modell
def pk_maschine_lang():
    """Waagerechte Werkzeugmaschine der früheren Maschinenfabrik, gelb lackiert, 3,3 m lang"""
    s, g = Soup(), "Maschinengelb"
    for x in (-1.25, 1.05):
        s.add(box(x - 0.28, -0.3, -0.1, x + 0.28, 0.3, 0.4, g))
    s.add(box(-1.65, -0.27, 0.4, 1.6, 0.27, 0.68, g))
    for y in (-0.2, 0.2):
        s.add(box(-0.85, y - 0.05, 0.68, 1.6, y + 0.05, 0.74, g))
    s.add(box(-1.62, -0.36, 0.68, -0.85, 0.36, 1.36, g))
    s.add(box(-1.5, -0.28, 1.36, -0.97, 0.28, 1.5, g))
    s.add(tube([(-0.85, 0, 1.08), (-0.62, 0, 1.08)], 0.23, 14, g))
    s.add(box(-0.25, -0.4, 0.74, 0.3, 0.4, 0.92, g))
    s.add(box(-0.12, -0.2, 0.92, 0.18, 0.22, 1.12, g))
    s.add(box(1.0, -0.2, 0.74, 1.4, 0.2, 1.22, g))
    s.add(tube([(0.7, 0, 1.08), (1.55, 0, 1.08)], 0.07, 8, g))
    for x, y, z, r in ((1.6, 0.0, 1.08, 0.17), (0.02, 0.46, 0.83, 0.15)):
        a = (1, 0) if x > 1 else (0, 1)
        s.add(tube([(x, y, z), (x + a[0] * 0.03, y + a[1] * 0.03, z)], r, 12, g))
    return s


@modell
def pk_maschine_hoch():
    """Ständerbohrmaschine der früheren Maschinenfabrik, gelb lackiert, 2,5 m hoch"""
    s, g = Soup(), "Maschinengelb"
    s.add(box(-0.95, -0.55, -0.1, 0.95, 0.55, 0.2, g))
    s.add(cyl(0.24, 2.15, 14, g, z0=0.2, cx=-0.55))
    s.add(cyl(0.31, 0.55, 14, g, z0=1.45, cx=-0.55))
    s.add(box(-0.4, -0.16, 1.55, 1.05, 0.16, 1.9, g))
    s.add(box(0.35, -0.3, 1.3, 0.8, 0.34, 2.1, g))
    s.add(cyl(0.13, 0.42, 10, g, z0=2.1, cx=0.57))
    s.add(cyl(0.07, 0.4, 8, g, z0=0.92, cx=0.57, cy=0.02))
    s.add(box(0.2, -0.36, 0.2, 0.9, 0.36, 0.62, g))
    for i in range(4):
        w = i * math.tau / 4 + 0.4
        s.add(tube([(0.57, 0.36, 1.55), (0.57 + 0.24 * math.cos(w), 0.4, 1.55 + 0.24 * math.sin(w))], 0.015, 4, g))
    return s


@modell
def pk_tafel():
    """Schautafel zur Ortsgeschichte: Pultplatte auf zwei Stahlstützen, ohne lesbaren Text"""
    s = Soup()
    for x in (-0.42, 0.42):
        s.add(box(x - 0.03, -0.05, -0.3, x + 0.03, 0.03, 0.98, "Verzinkt"))
    platte = lambda x0, x1, t0, t1, h0, h1, m: s.add(loft([[(x, 0.28 - t * 0.55 + h * 0.6, 0.86 + t * 0.42 + h * 0.8) for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))] for h in (h0, h1)], m))      # noqa: E731
    platte(-0.6, 0.6, 0.0, 1.0, 0.0, 0.03, "Verzinkt")
    platte(-0.56, 0.56, 0.05, 0.95, 0.03, 0.034, "Tafel")
    platte(-0.5, -0.02, 0.4, 0.88, 0.034, 0.036, "Tafelbild")
    platte(0.08, 0.5, 0.12, 0.52, 0.034, 0.036, "Tafelbild")
    return s


@modell
def pk_bank_blau():
    """Bank am Spielplatz Tharandter/Oederaner Straße: 3,2 m lange blaue Sitzfläche ohne Lehne auf drei Betonfüßen. ANNAHME: Sitzhöhe 0,46 m, Form der Füße"""
    s = Soup()
    for x in (-1.25, 0.0, 1.25):
        s.add(box(x - 0.09, -0.17, -0.3, x + 0.09, 0.17, 0.38, "Beton"))
    for i in range(4):
        y = -0.21 + i * 0.107
        s.add(box(-1.6, y, 0.38, 1.6, y + 0.095, 0.46, "BankBlau"))
    return s


@modell
def pk_unterstand():
    """Schutzdach am Spielplatz Tharandter/Oederaner Straße: 6 x 3,2 m Trapezblech auf sechs Stützen, Sitzbank an der Rückseite. ANNAHME: Höhe und Bauart, das Luftbild zeigt nur das Dach"""
    s = Soup()
    for x in (-2.85, 0.0, 2.85):
        for y, h in ((-1.45, 2.42), (1.45, 2.62)):
            s.add(box(x - 0.05, y - 0.05, -0.3, x + 0.05, y + 0.05, h, "Verzinkt"))
    for y, h in ((-1.45, 2.42), (1.45, 2.62)):
        s.add(box(-3.0, y - 0.05, h, 3.0, y + 0.05, h + 0.14, "Verzinkt"))
    s.add(loft([[(-3.05, -1.62, 2.56 + d), (3.05, -1.62, 2.56 + d), (3.05, 1.62, 2.78 + d), (-3.05, 1.62, 2.78 + d)] for d in (0.0, 0.05)], "Trapezblech"))
    for i in range(3):
        s.add(box(-2.6, -1.3 + i * 0.13, 0.42, 2.6, -1.19 + i * 0.13, 0.47, "Holz"))
    for x in (-2.3, 0.0, 2.3):
        s.add(box(x - 0.04, -1.3, -0.3, x + 0.04, -0.94, 0.42, "Verzinkt"))
    return s


@modell
def pk_stele():
    """Hans-Erlwein-Stele an der Bünaustraße 6: schlanker Block aus hellem Stein mit bronzenen Schriftzeilen (nur angedeutet), Feld aus Kleinpflaster"""
    s = Soup()
    s.add(box(-0.8, -0.75, -0.3, 0.8, 0.85, 0.02, "Findling"))
    s.add(box(-0.23, -0.13, -0.3, 0.23, 0.13, 1.62, "Beton"))
    zeilen = [(1.42, 0.15), (1.36, 0.19), (1.30, 0.09), (1.24, 0.18), (1.18, 0.2), (1.02, 0.17), (0.95, 0.13), (0.82, 0.16), (0.76, 0.15), (0.70, 0.13)]
    for z, b in zeilen:
        n = max(3, round(b / 0.022))
        for i in range(n):
            x = -b + (2 * b) * (i + 0.5) / n
            s.add(box(x - 0.007, 0.12, z - 0.016, x + 0.007, 0.136, z + 0.016, "Eisen"))
    return s


@modell
def pk_ladesaeule():
    """Ladesäule für zwei Fahrzeuge am Straßenrand. ANNAHME: Bauart und Farbe, OpenStreetMap nennt nur Ort und Zahl der Anschlüsse"""
    s = Soup()
    s.add(box(-0.3, -0.24, -0.3, 0.3, 0.24, 0.05, "Beton"))
    s.add(loft([[(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)] for w, d, z in ((0.21, 0.13, 0.05), (0.21, 0.13, 1.52), (0.19, 0.11, 1.58))], "Weiss"))
    s.add(box(-0.215, -0.135, 0.05, 0.215, 0.135, 0.2, "Schlotblech"))
    s.add(box(-0.11, 0.12, 1.2, 0.11, 0.137, 1.38, "Scheibe"))
    for x in (-0.1, 0.1):
        s.add(box(x - 0.05, 0.12, 0.9, x + 0.05, 0.155, 1.02, "Schlotblech"))
    return s


@modell
def pk_mobistele():
    """Stele eines Mobilitätspunkts mit fünf Radständern. ANNAHME: Form und Farbe der Stele (gelb, ohne Schrift und Zeichen), Bauart der Ständer; belegt sind Ort und Zahl der Räder"""
    s = Soup()
    s.add(box(-0.34, -0.2, -0.3, 0.34, 0.2, 0.04, "Beton"))
    s.add(box(-0.27, -0.07, 0.04, 0.27, 0.07, 2.5, "Automatengelb"))
    s.add(box(-0.22, 0.06, 1.1, 0.22, 0.08, 1.85, "Tafel"))
    s.add(box(-0.18, 0.07, 1.2, 0.18, 0.085, 1.62, "Tafelbild"))
    for i in range(5):
        x = 0.95 + i * 0.7
        s.add(box(x - 0.05, -0.3, -0.2, x + 0.05, -0.2, 0.72, "Verzinkt"))
        s.add(box(x - 0.09, -0.32, 0.55, x + 0.09, -0.16, 0.8, "Schlotblech"))
    return s


@modell
def pk_kicker():
    """Tischfußball für draußen auf dem Bonhoefferplatz: Betonwanne auf zwei Füßen, acht Stangen. ANNAHME: Bauart"""
    s = Soup()
    for x in (-0.48, 0.48):
        s.add(box(x - 0.09, -0.3, -0.3, x + 0.09, 0.3, 0.62, "Beton"))
    s.add(box(-0.75, -0.42, 0.62, 0.75, 0.42, 0.72, "Beton"))
    for y in (-0.42, 0.34):
        s.add(box(-0.75, y, 0.72, 0.75, y + 0.08, 0.92, "Beton"))
    for x in (-0.75, 0.67):
        s.add(box(x, -0.34, 0.72, x + 0.08, 0.34, 0.92, "Beton"))
    s.add(box(-0.67, -0.34, 0.72, 0.67, 0.34, 0.726, "GeraetBlau"))
    for i in range(8):
        x, k = -0.54 + i * 0.154, 1 if i % 2 else -1
        s.add(L.tube([(x, -0.62, 0.86), (x, 0.62, 0.86)], 0.012, 6, "Edelstahl"))
        s.add(L.tube([(x, k * 0.56, 0.86), (x, k * 0.68, 0.86)], 0.022, 6, "Schlotblech"))
        for y in ((-0.2, 0.0, 0.2) if 1 < i < 6 else (-0.12, 0.12)):
            s.add(box(x - 0.018, y - 0.02, 0.74, x + 0.018, y + 0.02, 0.89, "Koralle" if i % 2 else "Weiss"))
    return s


@modell
def pk_grill():
    """Grillstelle in der Freizeitaue: Betonring mit Feuerschale und Rost auf einem Stahlrohr. ANNAHME: Bauart, das Luftbild von 2018 zeigt nur einen dunklen Körper von rund 1 m"""
    s = Soup()
    kreis = lambda r, z, n=16: [(r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z) for i in range(n)]      # noqa: E731
    s.add(loft([kreis(0.5, -0.3), kreis(0.5, 0.42), kreis(0.4, 0.42), kreis(0.4, 0.3)], "Beton", cap0=False, cap1=False))
    s.add(loft([kreis(0.4, 0.28), kreis(0.4, 0.3)], "Schlotblech"))
    s.add(L.tube([(0.56, 0.0, -0.3), (0.56, 0.0, 0.95)], 0.025, 8, "Rost"))
    for i in range(9):
        y = -0.32 + i * 0.08
        b = math.sqrt(0.36 ** 2 - y * y)
        s.add(L.tube([(-b, y, 0.6), (b, y, 0.6)], 0.006, 5, "Rost"))
    s.add(L.tube([(x, y, 0.6) for x, y, _ in kreis(0.37, 0.0)] + [(0.37, 0.0, 0.6)], 0.01, 5, "Rost"))
    s.add(L.tube([(0.36, 0.0, 0.6), (0.56, 0.0, 0.6)], 0.012, 6, "Rost"))
    return s


@modell
def pk_umlauf():
    """Umlaufsperre aus zwei versetzten Stahlbügeln quer zum Weg. ANNAHME: Maße"""
    s = Soup()
    for y, x0, x1 in ((0.75, -1.35, 0.15), (-0.75, -0.15, 1.35)):
        s.add(L.tube([(x0, y, -0.3), (x0, y, 0.92), (x0 + 0.08, y, 1.0), (x1 - 0.08, y, 1.0), (x1, y, 0.92), (x1, y, -0.3)], 0.03, 8, "Verzinkt"))
        s.add(L.tube([(x0, y, 0.5), (x1, y, 0.5)], 0.022, 6, "Verzinkt"))
    return s


@modell
def pk_muehlrad():
    """Nachgebautes eisernes Mühlrad, 3,5 m Durchmesser in der Ebene X-Z, mit rostigen Speichen auf Stahlträgern und Sandsteinpfeilern"""
    s, r, n = Soup(), 1.75, 28
    kreis = lambda rad, y, k=n: [(rad * math.cos(i * math.tau / k), y, rad * math.sin(i * math.tau / k)) for i in range(k)]      # noqa: E731
    for y in (-0.24, 0.24):                                                # zwei flache Kränze, dazwischen die Schaufelbretter
        a, b = kreis(r, y - 0.02), kreis(r - 0.24, y - 0.02)
        c, d = kreis(r - 0.24, y + 0.02), kreis(r, y + 0.02)
        s.add(loft([[d[i % n], c[i % n], b[i % n], a[i % n]] for i in range(n + 1)], "Eisen", cap0=False, cap1=False))
    for i in range(n):
        w = (i + 0.5) * math.tau / n
        p, q = (r - 0.23, w), (r - 0.02, w + 0.07)
        e = [(p[0] * math.cos(p[1]), p[0] * math.sin(p[1])), (q[0] * math.cos(q[1]), q[0] * math.sin(q[1]))]
        t = (-math.sin(w) * 0.012, math.cos(w) * 0.012)
        s.add(loft([[(e[0][0] - t[0], y, e[0][1] - t[1]), (e[1][0] - t[0], y, e[1][1] - t[1]), (e[1][0] + t[0], y, e[1][1] + t[1]), (e[0][0] + t[0], y, e[0][1] + t[1])] for y in (-0.22, 0.22)], "Eisen"))
    for i in range(3):                                                     # drei durchgehende breite Speichen je Seite
        w = i * math.tau / 6 + math.radians(90)
        c, q = math.cos(w), math.sin(w)
        for y in (-0.19, 0.19):
            s.add(loft([[(c * l - q * 0.11 * f, y + e, q * l + c * 0.11 * f) for f, e in ((-1, -0.03), (1, -0.03), (1, 0.03), (-1, 0.03))] for l in (-(r - 0.12), r - 0.12)], "Rost"))
    s.add(tube([(0, -0.85, 0), (0, 0.85, 0)], 0.09, 10, "Eisen"))
    s.add(tube([(0, -0.3, 0), (0, 0.3, 0)], 0.2, 12, "Rost"))
    for y in (-0.62, 0.62):
        s.add(box(-2.35, y - 0.15, -0.36, 2.35, y + 0.15, -0.06, "Rost"))
        s.add(box(-0.16, y - 0.13, -0.06, 0.16, y + 0.13, 0.14, "Rost"))
        for x in (-2.15, 2.15):
            s.add(box(x - 0.32, y - 0.27, -2.1, x + 0.32, y + 0.27, -0.36, "Sandstein"))
    return s


@modell
def pk_muehlstein():
    """Schräg stehender Mühlstein, 1,2 m Durchmesser"""
    s, q = Soup(), Soup()
    q.add(lathe([(0.6, -0.14), (0.6, 0.12), (0.57, 0.14), (0.12, 0.14), (0.12, 0.02)], 18, "Sandstein"))
    c, d = math.cos(math.radians(64)), math.sin(math.radians(64))
    q.v = [L.V((p[0], p[1] * c + p[2] * d, 0.42 - p[1] * d + p[2] * c)) for p in q.v]
    s.add(q)
    return s


@modell
def pk_pumpe():
    """Handschwengelpumpe: schlanke Edelstahlsäule mit Auslauf und seitlichem Schwengel"""
    s = Soup()
    s.add(box(-0.09, -0.09, -0.2, 0.09, 0.09, 1.12, "Edelstahl"))
    s.add(box(-0.1, -0.1, 1.12, 0.1, 0.1, 1.15, "Edelstahl"))
    s.add(tube([(0, 0.08, 0.72), (0, 0.24, 0.72), (0, 0.3, 0.64)], 0.032, 8, "Edelstahl"))
    s.add(tube([(0.09, 0, 0.98), (0.15, 0, 0.98), (0.17, -0.55, 1.12)], 0.02, 6, "Edelstahl"))
    s.add(box(-0.3, 0.12, -0.1, 0.3, 0.7, 0.02, "Findling"))
    return s


@modell
def pk_kletterfels():
    """Künstlicher Kletterfelsen, 2,7 m hoch, hellblau, oben schmal und zur Seite geneigt"""
    s, n = Soup(), 14
    rau = lambda i, k: 1.0 + 0.07 * math.sin(i * 1.9 + k * 0.9) + 0.05 * math.sin(i * 3.7 - k * 1.6)      # noqa: E731
    stand = ((0.92, 0.6, -0.15, 0.0), (1.0, 0.68, 0.35, 0.0), (0.98, 0.66, 0.9, 0.04), (0.88, 0.58, 1.45, 0.1), (0.74, 0.48, 1.95, 0.18), (0.55, 0.36, 2.35, 0.26), (0.28, 0.19, 2.62, 0.3), (0.08, 0.06, 2.7, 0.3))
    s.add(loft([[(dx + a * rau(i, k) * math.cos(i * math.tau / n), b * rau(i, k) * math.sin(i * math.tau / n), z) for i in range(n)] for k, (a, b, z, dx) in enumerate(stand)], "FelsBlau",
               cap0=False, mats=["FelsHell", "FelsBlau", "FelsBlau", "FelsHell", "FelsBlau", "FelsHell", "FelsHell"]))
    for i, (x, z) in enumerate(((-0.5, 0.6), (0.1, 0.8), (0.55, 1.1), (-0.3, 1.3), (0.2, 1.6), (0.0, 2.0), (0.45, 1.9))):
        for f in (-1, 1):
            s.add(cbox(x * f, f * (0.62 - 0.1 * z), z, 0.12, 0.16, 0.08, "Griff"))
    return s


@modell
def pk_uhr():
    """Kunstwerk im Rathauspark: verfremdete Großuhr, schräg stehende Scheibe von 2 m Durchmesser"""
    s, q, r = Soup(), Soup(), 1.0
    q.add(cyl(r - 0.02, 0.04, 36, "Koralle", z0=-0.02))
    q.add(tube([(r * math.cos(i * math.tau / 36), r * math.sin(i * math.tau / 36), 0) for i in range(36)], 0.035, 5, "Aqua", closed_path=True))
    m = (-0.04, 0.12)
    for f in (-1, 1):
        ring = lambda rad, h: [(m[0] + rad * math.cos(i * math.tau / 28), m[1] + rad * math.sin(i * math.tau / 28), h) for i in range(28)]      # noqa: E731
        a, b, c, d = ring(0.43, f * 0.02), ring(0.43, f * 0.03), ring(0.40, f * 0.03), ring(0.40, f * 0.02)
        q.add(loft([[a[i % 28], b[i % 28], c[i % 28], d[i % 28]][::-f] for i in range(29)], "Aqua", cap0=False, cap1=False))
        for k, zahl in enumerate((1, 2, 3, 3, 2, 3, 4, 4, 3, 2, 3, 4)):      # Striche der römischen Ziffern, nach außen gestreckt
            for j in range(zahl):
                w = math.radians(90 - 30 * (k + 1)) + (j - (zahl - 1) / 2) * 0.105
                u, v = (math.cos(w), math.sin(w)), (-math.sin(w) * 0.018, math.cos(w) * 0.018)
                p0 = (m[0] + 0.43 * u[0], m[1] + 0.43 * u[1])
                l = -(p0[0] * u[0] + p0[1] * u[1]) + math.sqrt(max((p0[0] * u[0] + p0[1] * u[1]) ** 2 - p0[0] ** 2 - p0[1] ** 2 + 0.9 ** 2, 0.0))
                p1 = (p0[0] + u[0] * l, p0[1] + u[1] * l)
                q.add(loft([[(p0[0] - v[0], p0[1] - v[1], h), (p1[0] - v[0], p1[1] - v[1], h), (p1[0] + v[0], p1[1] + v[1], h), (p0[0] + v[0], p0[1] + v[1], h)] for h in sorted((f * 0.02, f * 0.03))], "Aqua"))
    c, d = math.cos(math.radians(58)), math.sin(math.radians(58))          # Neigung der Scheibe gegen die Waagerechte
    q.v = [L.V((-p[0], -p[1] * c + p[2] * d, (p[1] + r) * d + p[2] * c)) for p in q.v]
    s.add(q)
    s.add(tube([(0, -0.62, -0.1), (0, -0.52, 0.84)], 0.05, 6, "Eisen"))
    return s


@modell
def pk_nadel():
    """Kunstwerk im Rathauspark: weiße Nadel, 11 m hoch, in Verlängerung der Kanten eines alten Sandsteinsockels"""
    s = Soup()
    q = lambda b, z: [(-b, -b, z), (b, -b, z), (b, b, z), (-b, b, z)]      # noqa: E731
    s.add(loft([q(0.42, -0.2), q(0.385, 0.95)], "Sandstein"))
    s.add(loft([q(0.385, 0.95), q(0.02, 11.0)], "Weiss", cap0=False))
    return s


@modell
def pk_kuh():
    """Kuh aus Cortenstahl an der Weißeritz-Terrasse, ausgeschnittene Platte, 2,3 m lang"""
    p = [(-1.15, 1.2), (-1.12, 1.34), (-1.0, 1.42), (-0.96, 1.52), (-0.84, 1.45), (-0.7, 1.5), (-0.25, 1.44), (0.4, 1.47), (0.92, 1.48), (1.1, 1.38), (1.16, 0.98), (1.22, 0.5), (1.14, 0.46), (1.08, 0.92),
         (1.02, 0.98), (0.96, 0.72), (0.93, 0.34), (0.96, -0.1), (0.78, -0.1), (0.76, 0.32), (0.66, 0.6), (0.48, 0.55), (0.1, 0.53), (-0.36, 0.58), (-0.42, 0.34), (-0.41, -0.1), (-0.58, -0.1), (-0.6, 0.4),
         (-0.72, 0.84), (-0.82, 1.02), (-1.0, 1.08)]
    return loft([[(x, y, z) for x, z in p] for y in (-0.015, 0.015)], "Rost")


@modell
def pk_buecherzelle():
    """Bücherzelle auf dem Schillingplatz: frühere Telefonzelle, bunt besprüht, mit Solarplatte"""
    s = Soup()
    s.add(loft([L.rrect(0.92, 0.92, 0.09, 2, z) for z in (-0.1, 0.0)], "Findling"))
    s.add(loft([L.rrect(0.88, 0.88, 0.09, 2, z) for z in (0.0, 0.45, 1.3, 2.12, 2.2)], "ZelleViolett", mats=["ZelleOrange", "ZelleViolett", "ZellePink", "ZelleViolett"]))
    s.add(loft([L.rrect(0.78, 0.78, 0.09, 2, z) for z in (2.2, 2.24)], "ZelleViolett"))
    for z0, z1 in ((0.3, 1.02), (1.18, 1.95)):
        for f in (-1, 1):
            s.add(box(-0.3, f * 0.44 - 0.005, z0, 0.3, f * 0.44 + 0.005, z1, "Scheibe"))
            s.add(box(f * 0.44 - 0.005, -0.3, z0, f * 0.44 + 0.005, 0.3, z1, "Scheibe"))
    for x in (-0.3, 0.3):
        s.add(tube([(x, -0.3, 2.24), (x, -0.3, 2.78)], 0.02, 4, "Verzinkt"))
    s.add(loft([[(-0.5, -0.36, 2.76 + h), (0.5, -0.36, 2.76 + h), (0.5, 0.4, 2.36 + h), (-0.5, 0.4, 2.36 + h)] for h in (0.0, 0.04)], "Solar"))
    return s


@modell
def pk_calisthenics():
    """Klimmzugstangen im Rathauspark: verzinkte Vierkantpfosten mit Querstangen, 5,4 x 3,6 m"""
    s, hoch = Soup(), ((2.5, 2.5, 2.8, 2.8), (2.2, 2.5, 2.8, 2.2), (2.2, 2.2, 2.5, 2.2))
    x, y = (-2.7, -0.9, 0.9, 2.7), (-1.8, 0.0, 1.8)
    for j in range(3):
        for i in range(4):
            s.add(box(x[i] - 0.05, y[j] - 0.05, -0.2, x[i] + 0.05, y[j] + 0.05, hoch[j][i], "Verzinkt"))
            if i < 3:
                h = min(hoch[j][i], hoch[j][i + 1]) - 0.08
                s.add(tube([(x[i], y[j], h), (x[i + 1], y[j], h)], 0.02, 5, "Edelstahl", caps=False))
            if j < 2 and i != 1:
                h = min(hoch[j][i], hoch[j + 1][i]) - 0.14
                s.add(tube([(x[i], y[j], h), (x[i], y[j + 1], h)], 0.02, 5, "Edelstahl", caps=False))
    for i in range(5):                                                     # Sprossenwand und Hangelleiter
        s.add(tube([(-2.7, -1.8, 0.4 + 0.36 * i), (-0.9, -1.8, 0.4 + 0.36 * i)], 0.018, 5, "Edelstahl", caps=False))
        s.add(tube([(0.9 + 0.36 * i, 0.0, 2.1), (0.9 + 0.36 * i, 1.8, 2.1)], 0.018, 5, "Edelstahl", caps=False))
    return s


@modell
def pk_fitness():
    """Fitnessgerät im Volksbadgarten: blaue Fußplatte, graue Rohre, blaue Polster"""
    s = Soup()
    s.add(box(-0.22, -0.3, -0.05, 0.22, 0.3, 0.05, "GeraetBlau"))
    s.add(cyl(0.07, 0.4, 8, "Verzinkt", z0=0.05))
    s.add(tube([(0, -0.7, 0.42), (0, 0.75, 0.42)], 0.045, 6, "Verzinkt"))
    s.add(tube([(0, -0.55, 0.42), (0, -0.62, 0.82)], 0.035, 6, "Verzinkt"))
    s.add(box(-0.2, -0.82, 0.82, 0.2, -0.45, 0.9, "GeraetBlau"))
    s.add(tube([(0, 0.05, 0.42), (0, 0.12, 1.3)], 0.035, 6, "Verzinkt"))
    s.add(tube([(-0.25, 0.12, 1.3), (0.25, 0.12, 1.3)], 0.025, 6, "GeraetBlau"))
    for x in (-0.16, 0.16):
        s.add(loft([[(x - 0.1, 0.55 + dy, 0.55 + dz), (x + 0.1, 0.55 + dy, 0.55 + dz), (x + 0.1, 0.95 + dy, 0.8 + dz), (x - 0.1, 0.95 + dy, 0.8 + dz)] for dy, dz in ((0, 0), (-0.04, 0.06))], "GeraetBlau"))
    return s


@modell
def pk_trampolin():
    """Bodentrampolin, 3,6 x 2 m, bündig im Fallschutzbelag"""
    s = Soup()
    s.add(box(-1.8, -1.0, -0.1, 1.8, 1.0, 0.035, "Sprungtuch"))
    for x0, y0, x1, y1 in ((-1.8, -1.0, 1.8, -0.8), (-1.8, 0.8, 1.8, 1.0), (-1.8, -0.8, -1.6, 0.8), (1.6, -0.8, 1.8, 0.8)):
        s.add(box(x0, y0, 0.035, x1, y1, 0.055, "Sprungtuch"))
    return s


@modell
def pk_beet():
    """Pflanzbeet der Weißeritz-Terrasse, 3 x 2,4 m, Betonwände, an der Flussseite (+Y) mit Holzauflage zum Sitzen"""
    s, h = Soup(), 0.78
    for x0, y0, x1, y1 in ((-1.5, -1.2, 1.5, -1.0), (-1.5, 0.75, 1.5, 1.2), (-1.5, -1.0, -1.3, 0.75), (1.3, -1.0, 1.5, 0.75)):
        s.add(box(x0, y0, -0.3, x1, y1, h, "Beton"))
    s.add(box(-1.3, -1.0, -0.3, 1.3, 0.75, h - 0.1, "Erde"))
    for i in range(3):
        s.add(box(-1.4, 0.78 + 0.14 * i, h, 1.4, 0.9 + 0.14 * i, h + 0.05, "Holz"))
    return s


@modell
def pk_bahnsteigdach():
    """Haltepunkt Plauen: flaches Schmetterlingsdach über dem Mittelbahnsteig, 35 x 6,7 m, Stützen in der Mitte, Leuchtbänder, Fahrplankästen"""
    s, l, b = Soup(), 17.5, 3.35
    quer = [(-b, 4.18), (-0.35, 4.02), (0.35, 4.02), (b, 4.18), (b, 4.5), (0.35, 4.28), (-0.35, 4.28), (-b, 4.5)]
    s.add(loft([[(x, y, z) for x, z in quer] for y in (l, -l)], "Dachblech"))
    for k in (-1, 1):
        s.add(box(k * 1.55 - 0.07, -l + 1.0, 3.98, k * 1.55 + 0.07, l - 1.0, 4.1, "Leuchtband"))
    for i in range(6):
        y = -l + 2.6 + i * (2 * l - 5.2) / 5
        s.add(cyl(0.11, 4.15, 12, "Verzinkt", z0=-0.05, cy=y))
        for k in (-1, 1):
            s.add(tube([(0, y, 3.3), (k * 1.3, y, 3.98), (k * 2.9, y, 4.14)], 0.06, 6, "Verzinkt"))
    for y in (-9.0, 3.0):
        s.add(box(-0.75, y - 0.06, 0.75, 0.75, y + 0.06, 2.05, "Verzinkt"))
        for k in (-1, 1):
            s.add(cbox(0, y + k * 0.065, 0.82, 1.36, 0.02, 1.16, "Tafel"))
            s.add(cyl(0.04, 0.85, 6, "Verzinkt", z0=-0.05, cx=k * 0.7, cy=y))
    return s


@modell
def pk_haltedach():
    """Haltestelle Tharandter Straße: Glasdach 51,4 x 3,5 m an einem Mittelrohr mit Kragarmen, Glaswände mit Bänken, Lichtband an der Gleisseite (+Y).
    Ursprung in der Mitte auf dem Gehweg, Dachrand 3,95 m darüber; das Dach liegt waagerecht, der Boden fällt um 0,4 m, daher reichen Stützen tiefer"""
    s, l, b, n = Soup(), 25.7, 1.75, 40
    feld = 2 * l / n
    s.add(tube([(-l, 0, 3.93), (l, 0, 3.93)], 0.11, 12, "Verzinkt"))
    s.add(box(-l, -b + 0.1, 3.68, l, b - 0.1, 3.7, "Glaswand"))
    for k in (-1, 1):                                                                        # Randprofil, außen schräg
        rand = [(k * (b - 0.12), 3.64), (k * b, 3.8), (k * b, 3.95), (k * (b - 0.12), 3.86)]
        rand = rand if k > 0 else rand[::-1]
        s.add(loft([[(x, y, z) for y, z in rand] for x in (-l, l)], "Dachblech"))
    for i in range(n + 1):
        x = -l + i * feld
        x = min(max(x, -l + 0.03), l - 0.03)
        for k in (-1, 1):
            arm = lambda y, u, o, w: [(x - w, y, u), (x + w, y, u), (x + w, y, o), (x - w, y, o)]      # noqa: E731
            r = [arm(k * 0.08, 3.7, 4.0, 0.03), arm(k * (b - 0.1), 3.7, 3.84, 0.03)]
            s.add(loft(r if k < 0 else r, "Verzinkt"))
    for i in range(8):                                                                       # Stützen alle fünf Felder
        x = -l + feld * (2.5 + 5 * i)
        s.add(cyl(0.12, 4.4, 14, "Verzinkt", z0=-0.5, cx=x))
    s.add(box(-l + 0.4, b - 0.3, 3.6, l - 0.4, b - 0.18, 3.66, "Leuchtband"))
    y = -1.05
    for von, bis, bank in ((-21.4, -10.4, (-18.5, -14.0)), (-5.6, 5.4, (-3.0, 2.0)), (10.2, 21.2, (13.0, 18.0))):      # drei Glaswände mit Seitenteilen
        m = round((bis - von) / 1.25)
        s.add(box(von, y - 0.006, 0.12, bis, y + 0.006, 2.25, "Glaswand"))
        for i in range(m + 1):
            s.add(cbox(von + i * (bis - von) / m, y, -0.35, 0.05, 0.09, 2.65, "Verzinkt"))
        for x in (von, bis):
            s.add(box(x - 0.006, y, 0.12, x + 0.006, y + 0.95, 2.25, "Glaswand"))
            s.add(cbox(x, y + 0.95, -0.35, 0.07, 0.07, 2.65, "Verzinkt"))
        for x in bank:
            for i in range(5):
                s.add(cbox(x, y + 0.25 + i * 0.1, 0.44, 1.8, 0.07, 0.04, "Eisen"))
            for k in (-0.7, 0.7):
                s.add(cbox(x + k, y + 0.45, -0.2, 0.06, 0.4, 0.64, "Eisen"))
    s.add(cbox(-9.8, y + 0.35, -0.2, 0.75, 0.55, 2.05, "Automatengelb"))                     # Fahrkartenautomat
    s.add(box(-10.1, y + 0.625, 0.95, -9.5, y + 0.635, 1.65, "Tafelbild"))
    return s


@modell
def pk_schlot_bund():
    """Drei dunkle Blechrohre mit Haltering, 24,6 m über dem Boden"""
    s = Soup()
    for i, h in enumerate((24.6, 23.6, 23.2)):
        a = math.tau * i / 3 + 0.4
        s.add(cyl(0.26, h, 14, "Schlotblech", cx=0.62 * math.cos(a), cy=0.62 * math.sin(a)))
    for z in (14.8, 18.0, 21.2):
        s.add(lathe([(0.9, z), (0.98, z), (0.98, z + 0.12), (0.9, z + 0.12), (0.9, z)], 20, "Verzinkt", cap0=False, cap1=False))
    return s


@modell
def pk_schlot_rund():
    """Dunkler Blechschornstein, 2,4 m dick, 22 m über dem Boden"""
    s = Soup()
    s.add(lathe([(1.2, 0), (1.2, 21.7), (1.27, 21.7), (1.27, 22.0), (1.0, 22.0), (1.0, 21.0)], 24, "Schlotblech"))
    for z in (16.4, 18.8):
        s.add(lathe([(1.2, z), (1.25, z), (1.25, z + 0.1), (1.2, z + 0.1)], 24, "Verzinkt", cap0=False, cap1=False))
    return s


@modell
def pk_schlot_ziegel():
    """Gemauerter Schornstein einer Werkstatt, 1,1 m im Quadrat, 10,2 m hoch, mit auskragendem Kopf"""
    s = Soup()
    s.add(cbox(0, 0, -0.2, 1.1, 1.1, 9.5, "Schlotziegel"))
    s.add(cbox(0, 0, 9.3, 1.24, 1.24, 0.6, "Schlotziegel"))
    s.add(cbox(0, 0, 9.9, 1.36, 1.36, 0.14, "Beton"))
    s.add(cbox(0, 0, 10.04, 0.6, 0.6, 0.16, "Schlotblech"))
    return s


@modell
def pk_zeltdach():
    """Gartenzelt, 5,2 x 5,2 m, helle Plane auf vier Stangen, Spitze 3 m"""
    s, r = Soup(), 2.6
    ecken = [(-r, -r), (r, -r), (r, r), (-r, r)]
    for i, (a, b) in enumerate(ecken):
        c, d = ecken[(i + 1) % 4]
        t = Soup()
        q = [t.vert(L.V(p)) for p in ((a, b, 2.3), (c, d, 2.3), (0, 0, 3.05))]
        t.face(q, "Zeltplane")
        q = [t.vert(L.V(p)) for p in ((a, b, 2.05), (c, d, 2.05), (c, d, 2.3), (a, b, 2.3))]
        t.face(q, "Zeltplane")
        s.add(t)
        s.add(cyl(0.035, 2.35, 8, "Weiss", z0=-0.05, cx=a * 0.98, cy=b * 0.98))
    return s


@modell
def pk_carport():
    """Carport, 8,9 x 8,3 m, flaches Blechdach auf Holzstützen, 3 m hoch"""
    s = Soup()
    s.add(box(-4.45, -4.15, 2.8, 4.45, 4.15, 3.0, "Trapezblech"))
    for y in (-3.9, 0.0, 3.9):
        s.add(cbox(0, y, 2.6, 8.7, 0.14, 0.2, "Holz"))
        for x in (-4.2, -1.4, 1.4, 4.2):
            s.add(cbox(x, y, -0.1, 0.14, 0.14, 2.7, "Holz"))
    return s


@modell
def pk_wagendach():
    """Unterstand für Einkaufswagen, 7,3 x 3 m, helles Flachdach in 3,7 m Höhe, dahinter zwei Reihen Bügel"""
    s = Soup()
    s.add(box(-3.65, -1.5, 3.5, 3.65, 1.5, 3.7, "Dachblech"))
    for x in (-3.4, 0.0, 3.4):
        for y in (-1.35, 1.35):
            s.add(cyl(0.05, 3.55, 8, "Verzinkt", z0=-0.05, cx=x, cy=y))
    for y in (-1.35, 0.0, 1.35):
        s.add(tube([(-3.4, y, 0.55), (3.4, y, 0.55)], 0.025, 6, "Verzinkt"))
    return s


@modell
def pk_packstation():
    """Paketstation ohne Schriftzug: Fächerwand 3,5 x 0,75 x 2,1 m mit Vordach und Bedienfeld"""
    s, b, h, n = Soup(), 1.75, 2.1, 7
    s.add(box(-b, -0.37, 0.0, b, 0.34, h, "Automatengelb"))
    for i in range(n):
        x = -b + 0.04 + i * (2 * b - 0.08) / n
        w = (2 * b - 0.08) / n - 0.03
        if i == n // 2:
            s.add(box(x, 0.34, 1.0, x + w, 0.355, 1.75, "Tafelbild"))
            continue
        for k in range(6):
            s.add(box(x, 0.34, 0.12 + k * 0.32, x + w, 0.352, 0.41 + k * 0.32, "Weiss" if (i * 5 + k * 3) % 4 else "Automatengelb"))
    s.add(box(-b - 0.05, -0.42, h, b + 0.05, 0.95, h + 0.1, "Automatengelb"))
    return s


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, fn in MODELLE.items():
        if names and name not in names:
            continue
        L.reset()
        stoffe()
        L.finish(name, [build(fn(), name, smooth_angle=38)], fn.__doc__.strip())


if __name__ == "__main__":
    main()
