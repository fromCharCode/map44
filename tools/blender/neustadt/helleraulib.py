"""Festspielhaus Hellerau (Heinrich Tessenow, 1911): gemeinsame Maße, Fenster, Putzflächen, Eckquader und Gesimse der vier Teilmodelle.

Rahmen: Ursprung in der Mitte des Baus, x nach Osten, z nach Süden (zum Vorplatz), y = Höhe über dem Platz (99,22 m im Spiel). Der Mittelbau
mit den beiden Pfeilerhallen läuft von Süden nach Norden durch, links und rechts liegen die niedrigen Seitenflügel um je einen Lichthof.
Laufkoordinaten: Süd s = x, Ost s = -z, Nord s = -x, West s = z.

Belegt: Grundriss, First und Traufe aus LoD2 (DESNATPU1000IXgB, die Dächer der Seitenflügel fehlen dort) und Orthofoto; Fenster, Gesimse, Pfeiler,
Gauben und Dachformen aus zehn gemeinsam gelösten Fotos nach der Sanierung (2006 bis 2022), Westseite südlich der Mitte aus einem Foto von
2003 vor der Sanierung; mittlerer Fehler ein bis zwei Bildpunkte, rund ±0,10 m, am Norden der Ostseite ±0,2 m. Angenommen: Aufteilung der
Dächer und Oberlichter in den Höfen (nur Luftbild), Westfront des westlichen Anbaus, Nordwände der beiden Anbauten, die Räume hinter den
Fenstern. Weggelassen: Banner und Plakate, die Lichtinstallation auf Betonblöcken vor dem Ostflügel, Klimageräte mit ihrer Mauer an der
Nordostecke, Container, Bänke und Bepflanzung.
"""
import jaegerhoflib
from jaegerhoflib import *
from jaegerhoflib import Flucht, Loch

OX, OZ, YAW, OY = 1723.0, -7028.0, -8.541, 99.22
PX, PZ, XI = 8.92, 27.37, 6.93                              # Pfeilerhalle: Außenseite, Vorderkante, Innenseite der Eckpfeiler
KX, KZ = 9.18, 24.28                                        # Saalbau: Längswand, Rückwand der Pfeilerhallen
WX, WZ = 26.64, 23.40                                       # Seitenflügel: Flucht der Eckfelder
RUECK = .12                                                 # so weit liegen die Mittelfelder dahinter
RX_, RZ_ = 20.62, 11.42                                     # Grenze zwischen Mittel- und Eckfeld (Süden, Längsseiten)
DU, BO = -1.2, 1.02                                         # Unterkante aller Mauern, Boden der Hallen
AR, FI, NEI = 14.08, 23.02, .866                            # Unterkante Architrav, First, Dachneigung (Steigung)
FX_, FZ_, FF = 21.20, 17.80, 13.03                          # Firste der Seitenflügel: Lage und Höhe
FN_ = -18.25                                               # der nördliche First liegt etwas weiter außen als der südliche
HX, HS, HN, HT = 17.45, 11.30, -14.15, 9.95                 # Hofkanten: Ostseite, Süden, Norden, Traufhöhe
PUTZ, HONIG, FASCHE, HOLZ, SAND, ZIEGEL, SCHWARZ = 'PutzHellerau', 'PutzHonig', 'PutzWeiss', 'SprosseHell', 'Stone', 'Biber', 'BlechDunkel'
SAAL, HAUS = 1, 5                                           # Räume hinter den Fenstern
WI = WX - RUECK                                             # Flucht des Mittelfelds der Längsseiten


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": OY, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": .1, "grobfig": 120, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], OY + p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


def stirn(q, z, h):
    """Wand quer zum Bau: q = 1 blickt nach Süden (s = x), -1 nach Norden (s = -x); z = Abstand von der Mitte, h = halbe Breite"""
    return Flucht((-h, z), (h, z), -h) if q > 0 else Flucht((h, -z), (-h, -z), -h)


def seite(q, x, z0, z1):
    """Längswand zwischen z0 < z1: q = 1 blickt nach Osten (s = -z), -1 nach Westen (s = z)"""
    return Flucht((x, z1), (x, z0), -z1) if q > 0 else Flucht((-x, z0), (-x, z1), z0)


def dach(x):
    return FI - NEI * abs(x)


# ---------------------------------------------------------------- Fenster
def sprossen(g, w, o, zz, felder, un, je=2, post=.10, mat=HOLZ, st=.030):
    """Fenster aus mehreren Flügeln: kräftige Pfosten zwischen den Feldern, darin Sprossen; un = Scheiben übereinander, je = nebeneinander"""
    if lmlib.FLACH:
        return
    for i in range(1, felder):
        x = o.a + o.w * i / felder
        g.box(w, x - post / 2, x + post / 2, o.y0, o.y1, zz, zz + .075, mat, faces='flr', **N0)
    vor, g.grp = g.grp, 'nah' if not lmlib.GROB else g.grp
    for i in range(felder * je):
        if i % je:
            x = o.a + o.w * i / felder / je
            g.box(w, x - st / 2, x + st / 2, o.y0, o.y1, zz, zz + .035, mat, faces='flr', **N0)
    for j in range(1, un):
        y = o.y0 + (o.y1 - o.y0) * j / un
        g.box(w, o.a, o.b, y - st / 2, y + st / 2, zz, zz + .038, mat, faces='ftb', **N0)
    g.grp = vor


# Art des Fensters: Felder, Scheiben übereinander, Scheiben je Feld, Pfostenbreite
ARTEN = {'k': (1, 2, 2, .10), 'd': (2, 3, 1, .13), 'b': (2, 3, 1, .13), 'f': (5, 3, 2, .15), 't': (3, 2, 1, .12), 's': (1, 2, 1, .10), 'e': (1, 1, 1, .10)}


def off(a, b, y0, y1, art, **k):
    """Fenster nach Außenmaß der weißen Putzfasche (Laufkoordinaten a < b); Fasche oben und seitlich 12 cm, unten 8 cm"""
    return Loch((a + b) / 2, abs(b - a) - .24, y0 + .08, y1 - .12), art, k


def putzwand(g, w, s0, s1, y0, y1, fen=(), offen=(), mat=PUTZ, alt=.25, d=0.0, raum=HAUS, dep=.20):
    """Kellenputzwand mit weiß gefaschten Fenstern und Sohlbänken aus Zinkblech"""
    for o, _, _ in fen:
        o.flach = lmlib.FLACH
    lochwand(g, w, s0, s1, y0, y1, [o for o, _, _ in fen] + list(offen), d=d, mat=mat, age=alt, ash=0)
    for o, art, k in fen:
        f, un, je, po = ARTEN[art]
        r0, g.raum = g.raum, k.get('raum', raum)
        K = dict(age=.10, ash=0)
        r = .12
        if lmlib.FLACH:
            g.rect(w, o.a - r, o.b + r, o.y0 - .08, o.y1 + r, d + .04, FASCHE, **K)
        elif not lmlib.GROB:                                 # Fasche: oben und seitlich zwölf, unter der Sohlbank acht Zentimeter
            for a, b, u, v in ((o.a - r, o.b + r, o.y1, o.y1 + r), (o.a - r, o.a, o.y0, o.y1), (o.b, o.b + r, o.y0, o.y1), (o.a - r, o.b + r, o.y0 - .08, o.y0)):
                g.box(w, a, b, u, v, d, d + .012, FASCHE, faces='flrtb', **K)
        else:
            for a, b, u, v in ((o.a - r, o.b + r, o.y1, o.y1 + r), (o.a - r, o.a, o.y0, o.y1), (o.b, o.b + r, o.y0, o.y1)):
                g.rect(w, a, b, u, v, d + .012, FASCHE, **K)
        g.fenster(w, o, dep, d=d + (0 if lmlib.FLACH else .012), frame=None, cols=1, rows=1, rahmen=.055, glas='GlasHaus', holz=HOLZ, mat=FASCHE, **K)
        g.raum = r0
        zz = d - dep + .03
        sprossen(g, w, o, zz, f, un, je, po)
        if lmlib.GROB:
            continue
        # Sohlbank: schräges Blech mit Tropfkante, steht ein wenig vor
        g.sweep('Zink', [(o.a + .003, d), (o.b - .003, d)], [(.035, o.y0 - .02), (.045, o.y0 - .02), (.045, o.y0 + .012), (-dep + .03, o.y0 + .055)], w=w, smooth=False, caps=True, **N0)
        if art == 'b':                                       # Brüstungsgitter aus hellen Rundstäben
            vor, g.grp = g.grp, 'nah'
            h = o.y0 + .36 * (o.y1 - o.y0)
            for y in (o.y0 + .11, h):
                x0, z0 = w.xz(o.a, d - .05)
                x1, z1 = w.xz(o.b, d - .05)
                g.tube(HOLZ, [(x0, y, z0), (x1, y, z1)], .016, 5, **N0)
            n = 12
            for i in range(n + 1):
                x, z = w.xz(o.a + .05 + (o.w - .10) * i / n, d - .05)
                g.tube(HOLZ, [(x, o.y0 + .11, z), (x, h, z)], .011, 4, **N0)
            g.grp = vor


def keller(g, w, L, y0=-.05, y1=.34, d=0.0):
    """Kellerfenster dicht über dem Boden: tiefe Laibung, dunkles Gitter. L = [(s0, s1)] oder [(s0, s1, y0, y1)]"""
    if lmlib.GROB:
        return
    for q in L:
        a, b, u, v = q if len(q) == 4 else (*q, y0, y1)
        g.box(w, a, b, u, v, d, d + .004, 'BlechDunkel', faces='f', age=.8, ash=0)
        g.box(w, a - .05, b + .05, v, v + .05, d, d + .035, SAND, faces='flrtb', age=.4, ash=0)
        for x in np.arange(a + .08, b - .04, .11):
            g.box(w, x - .008, x + .008, u, v, d + .004, d + .018, 'Eisen', faces='flr', **N0)


# ---------------------------------------------------------------- Sandstein
def quaderband(g, w, s0, s1, y0, y1, seed=1, d=0.0, h=.385, mat=SAND, seiten=''):
    """bündiges Band aus Sandsteinquadern in der Putzfläche: jeder Stein mit eigenem Ton, offene Fugen als feine Schattenlinie"""
    r = np.random.default_rng(abs(int(seed)))
    n = max(1, int(round((y1 - y0) / h)))
    h = (y1 - y0) / n
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, d + .012, mat, age=.24, ash=0)
        return
    for k in range(n):
        a, b = y0 + k * h, y0 + (k + 1) * h
        al = float(np.clip(r.normal(.20, .09), .04, .50)) + (.10 if a < .6 else 0)
        g.box(w, s0, s1, a + .003, b - .003, d - .01, d + .008, mat, faces='flrtb', age=al, ash=0)


def pfeiler(g, x, q, seed, fugen):
    """freistehender Pfeiler der Halle: vier hohe Sandsteintrommeln mit rechteckigem Querschnitt, schmales Kopfprofil"""
    r = np.random.default_rng(abs(int(seed)))
    a, z1, z0 = .53, PZ, PZ - 1.0
    R = lambda e: [(x - a - e, max(q * z0, q * z1) + e), (x + a + e, max(q * z0, q * z1) + e), (x + a + e, min(q * z0, q * z1) - e), (x - a - e, min(q * z0, q * z1) - e)]
    if lmlib.FLACH:
        g.sweep(SAND, R(0), [(0, BO - .3), (0, AR)], closed=True, smooth=False, age=.25, ash=0)
        return
    Y = [BO - .3] + list(fugen) + [13.86]
    for u, v in zip(Y, Y[1:]):
        al = float(np.clip(r.normal(.24, .11), .05, .5))
        k = dict(age=al, ash=0, closed=True, smooth=False)
        g.sweep(SAND, R(0), [(-.006, u), (0, u + .006), (0, v - .006), (-.006, v)] if not lmlib.GROB else [(0, u), (0, v)], **k)
    P = [(0, 13.855), (.012, 13.865), (.018, 13.885), (.040, 13.930), (.052, 13.950), (.056, 13.955), (.056, 14.045), (.040, 14.050), (.040, AR + .01)]
    g.sweep(SAND, R(0), P if not lmlib.GROB else [(0, 13.86), (.05, 13.95), (.05, AR)], closed=True, smooth=False, age=.3, ash=0)


# ---------------------------------------------------------------- Gesimse
def traufgesims(g, P, caps=True):
    """Traufe der Seitenflügel: knappe Hängeplatte (18 cm), darauf die liegende Rinne aus dunklem Blech. P = Flucht der Eckfelder"""
    if lmlib.FLACH:
        g.sweep('SteinHell', P, [(-.14, 7.97), (.18, 8.10), (.18, 8.33), (-.16, 8.45)], caps=caps, smooth=False, age=.3, ash=0)
        return
    g.sweep('SteinHell', P, [(-.14, 7.975), (.02, 7.978), (.025, 7.995), (.045, 8.03), (.075, 8.06), (.11, 8.078), (.115, 8.098), (.172, 8.098), (.18, 8.106), (.18, 8.222), (.172, 8.23), (-.14, 8.25)], caps=caps, smooth=False, age=.24, ash=0)
    g.sweep(SCHWARZ, P, [(.10, 8.228), (.195, 8.228), (.200, 8.335), (.190, 8.347), (.175, 8.335), (.14, 8.27), (.02, 8.29), (-.17, 8.40)], caps=caps, smooth=False, age=.35, ash=0)


def zahnschnitt(g, w, s0, s1, d):
    """Zahnfries unter der Traufe der Mittelfelder"""
    B = 'SteinHell'
    if lmlib.GROB:
        g.rect(w, s0, s1, 7.875, 8.03, d + .035, B, age=.55, ash=0)
        return
    g.sweep(B, [(s0, d), (s1, d)], [(0, 7.865), (.022, 7.868), (.022, 7.890), (.006, 7.897), (.006, 8.03)], w=w, smooth=False, caps=False, age=.3, ash=0)
    n = int((s1 - s0) / .112)
    p = (s1 - s0) / n
    for i in range(n):
        a = s0 + (i + .24) * p
        g.box(w, a, a + p * .52, 7.905, 8.02, d + .006, d + .062, B, faces='flrb', age=.22, ash=0)


def architrav(g, P):
    """zwei flache Steinlagen über den Pfeilern, laufen als feine Schattenlinien um den ganzen Saalbau"""
    K = dict(age=.2, ash=0, smooth=False)
    if lmlib.GROB:
        g.sweep(PUTZ, P, [(.012, AR), (.025, 14.99)], **K)
        return
    g.sweep(PUTZ, P, [(0, AR), (.014, AR), (.014, 14.388), (.008, 14.394), (.008, 14.402), (.028, 14.408), (.028, 14.99), (0, 14.99)], **K)


# ---------------------------------------------------------------- Gauben
def gaube(g, ort, n, fuss, licht=HAUS, seed=0, b=.675, hoch=1.55, neig=NEI):
    """Giebelgaube: ort = Mitte der Stirn (x, z), n = Richtung der Stirn, fuss = Höhe der Dachfläche an der Stirn; dahinter steigt das Dach mit neig;
    b = halbe Breite, hoch = Wandhöhe über dem Fuß (die Gauben des Saalbaus sind schmaler und niedriger)"""
    n = np.array(n, float)
    t = np.array([n[1], -n[0]])                              # von außen gesehen nach rechts
    c = np.array(ort, float)
    e, yt, m = .115, fuss + hoch, .90                        # Überstand, Wandhöhe, Neigung des Gaubendachs
    p = lambda s, tief, y: (float(c[0] + t[0] * s - n[0] * tief), y, float(c[1] + t[1] * s - n[1] * tief))
    w = Flucht(tuple(c - t * 1.0), tuple(c + t * 1.0), -1.0)
    first_ = yt + b * m
    tief = lambda y: (y - fuss) / neig                       # dort verschwindet die Höhe y in der Dachfläche
    K = dict(age=.2, ash=0)
    putzwand(g, w, -b, b, fuss - .12, yt, [off(-b + .19, b - .19, fuss + .06, yt - .13, 'd', raum=licht)], mat='PutzCreme', alt=.18, dep=.07)
    g.poly('PutzCreme', [p(-b, 0, yt), p(b, 0, yt), p(0, 0, first_)], n=(n[0], 0, n[1]), **K)
    for q in (-1, 1):                                        # Wangen
        P = [p(q * b, 0, fuss - .12), p(q * b, 0, yt), p(q * b, tief(yt), yt)]
        g.poly('PutzCreme', P if q > 0 else P[::-1], n=(q * t[0], 0, q * t[1]), **K)
    # Dach: zwei Flächen mit Überstand, laufen in Kehlen aus
    yo = yt - e * m
    for q in (-1, 1):
        P = [p(q * (b + e), -e, yo), p(q * (b + e), tief(yo) + .02, yo), p(0, tief(first_) + .02, first_), p(0, -e, first_)]
        flaeche(g, ZIEGEL, P, .8, age=.22 + .04 * (seed % 3), ash=1)
        if lmlib.GROB:
            continue
        flaeche(g, 'PutzCreme', [p(q * (b + e), -e, yo - .045), p(q * (b + e), tief(yo), yo - .045), p(q * b * .98, tief(yo), yt - .035), p(q * b * .98, -e, yt - .035)], 3, unten=True, age=.4, ash=0)
        a, z = np.array(p(q * (b + e), 0, 0)), None
        ww = Flucht((p(q * (b + e), -e, 0)[0], p(q * (b + e), -e, 0)[2]), (p(q * (b + e), tief(yo), 0)[0], p(q * (b + e), tief(yo), 0)[2])) if q > 0 else \
            Flucht((p(q * (b + e), tief(yo), 0)[0], p(q * (b + e), tief(yo), 0)[2]), (p(q * (b + e), -e, 0)[0], p(q * (b + e), -e, 0)[2]))
        g.rect(ww, 0, ww.L, yo - .055, yo + .004, .002, SCHWARZ, age=.4, ash=0)
        # Blechstreifen zwischen Wange und Ziegeln
        P = [p(q * (b + .10), .0, fuss + .018), p(q * (b + .10), tief(yo) - .04, yo - .04 + .018), p(q * b, tief(yo) - .04, yo - .04 + .018), p(q * b, .0, fuss + .018)]
        flaeche(g, 'Zink', P, 3, age=0, ash=0)
    if lmlib.FLACH:
        return
    # Ortgang an der Stirn: helles Profil unter dunkler Blechkante
    L = [(-(b + e), yo), (0, first_), (b + e, yo)]
    g.sweep('PutzCreme', L, [(-.02, -.01), (-.02, e - .012), (-.085, e - .012), (-.115, .05), (-.115, 0)], w=w, plane='v', caps=True, smooth=False, age=.2, ash=0)
    if lmlib.GROB:
        return
    g.sweep(SCHWARZ, L, [(.025, e - .03), (.028, e + .012), (-.022, e + .012), (-.022, e - .03)], w=w, plane='v', caps=True, smooth=False, age=.3, ash=0)
    g.sweep('PutzCreme', [(-b, 0), (b, 0)], [(0, yt - .03), (.018, yt - .02), (.018, yt + .005), (0, yt + .015)], w=w, smooth=False, age=.3, ash=0)
    first(g, p(0, -e, first_), p(0, tief(first_), first_), .085, ZIEGEL, .0)
    firstende(g, p(0, -e, first_), (n[0], 0, n[1]), .085)
    for q in (-1, 1):                                        # Stirn des Traufkastens unter dem Ortgang
        g.poly('PutzCreme', [p(q * (b + e), -e + .001, yo), p(q * (b + e), -e + .001, yo - .045), p(q * b * .98, -e + .001, yt - .035), p(q * b * .98, -e + .001, yt)], n=(n[0], 0, n[1]), **K)
    # Blechschürze unter dem Fenster
    P = [p(-b - .10, -.16, fuss - .16 * neig + .02), p(b + .10, -.16, fuss - .16 * neig + .02), p(b + .10, .0, fuss + .02), p(-b - .10, .0, fuss + .02)]
    flaeche(g, 'Zink', P, 3, age=0, ash=0)
    g.rect(w, -b, b, fuss - .02, fuss + .06, .010, 'Zink', **N0)


def regenrohr(g, w, s, y0=.25, y1=8.02, d=.11, r=.05):
    """Fallrohr aus Zinkblech, unten ein graues Standrohr"""
    q = lambda e, y: w.p3(s, e, y)
    g.tube('Zink', [q(.30, y1 + .10), q(.27, y1 - .05), q(d, y1 - .30), q(d, 1.45)], r, 7, **N0)
    g.tube('EisenHell', [q(d, 1.5), q(d, y0)], r + .012, 7, **N0)
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    x, _, z = q(d, 0)
    for y in (1.48, 3.1, 4.7, 6.3, 7.5):
        g.lathe('Zink', (x, z), [(r, y), (r + .016, y + .006), (r + .016, y + .05), (r, y + .056)], 7, **N0)
        g.box(w, s - .012, s + .012, y + .01, y + .045, 0, d, 'Eisen', faces='lrtb', **N0)
    g.grp = vor


def wandleuchte(g, w, s, y):
    """würfelförmige Außenleuchte aus Milchglas neben den Türen"""
    if lmlib.GROB:
        return
    g.box(w, s - .13, s + .13, y, y + .27, .03, .20, 'Milchglas', **N0)
    g.box(w, s - .10, s + .10, y + .03, y + .24, 0, .03, 'Zink', faces='lrtb', **N0)
    g.box(w, s - .14, s + .14, y + .27, y + .29, 0, .22, 'Zink', **N0)


# ---------------------------------------------------------------- Pfeilerhalle mit Giebel (Süden und Norden)
ACHSE = (-6.06, -3.03, 0.0, 3.03, 6.06)                     # Fensterachsen der Rückwand
PFEILER = (-4.50, -1.49, 1.49, 4.50)


def hallentuer(g, w, c, d, voll):
    """zweiflügelige Tür der Halle: im Süden verglast mit Schutzstäben (voll=False), im Norden getäfelt"""
    y0, y1 = BO, 3.95 if not voll else 4.60
    o = Op(c, 1.98, y0, y1, 'rect')
    o.flach = lmlib.FLACH
    M = HOLZ
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, y1, d + .06, M if voll else 'GlasHaus', **N0)
        return o
    t = .10
    g.sweep(M, o.contour(1e9), [(.0, 0), (0, .03), (-.10, .03), (-.10, -t)], w=w, plane='v', base=d, caps=True, smooth=False, **N0)
    g.box(w, o.a - .03, o.b + .03, y1 - .005, y1 + .055, d, d + .075, 'Zink', faces='flrtb', **N0)
    g.box(w, o.a, o.b, y1 - .20, y1 - .09, d - t, d + .035, M, faces='fb', **N0)                      # Kämpferbrett
    g.box(w, o.a, o.b, y0 - .02, y0 + .03, d - t, d + .02, SAND, faces='ft', age=.5, ash=0)
    zz, yo = d - t, y1 - .20
    for q in (-1, 1):
        a, b = sorted((c, c + q * .89))
        if voll:
            g.rect(w, a, b, y0, yo, zz, M, **N0)
            for u, v in ((y0 + .10, y0 + 2.36), (y0 + 2.50, yo - .10)):
                g.sweep(M, [(a + .10, u), (a + .10, v), (b - .10, v), (b - .10, u)], [(.0, 0), (0, .022), (-.015, .022), (-.035, .004), (-.035, 0)], w=w, plane='v', base=zz, closed=True, smooth=False, **N0)
        else:
            r0, g.raum = g.raum, SAAL
            g.rect(w, a, b, y0 + .10, yo, zz, 'GlasHaus', age=0, ash=0)
            g.raum = r0
            for u, v, y, z in ((a, a + .13, y0, yo), (b - .13, b, y0, yo)):
                g.box(w, u, v, y, z, zz, zz + .05, M, faces='flr', **N0)
            for y, z in ((y0, y0 + .24), (yo - .12, yo), (y0 + .98, y0 + 1.04), (y0 + 1.80, y0 + 1.86)):
                g.box(w, a + .13, b - .13, y, z, zz, zz + .045, M, faces='ftb', **N0)
            vor, g.grp = g.grp, 'nah' if not lmlib.GROB else g.grp
            if not lmlib.GROB:
                for i in range(1, 6):
                    x = a + .13 + (b - a - .26) * i / 6
                    g.box(w, x - .010, x + .010, y0 + .24, y0 + 1.80, zz + .03, zz + .05, M, faces='flr', **N0)
            g.grp = vor
        x, z = w.xz(c + q * .075, zz + .10)
        if not lmlib.GROB:
            g.tube('EisenHell', [(x, y0 + .95, z), (x, y0 + 1.25, z)], .012, 5, **N0)
    g.box(w, c - .02, c + .02, y0, yo, zz, zz + .06, M, faces='flr', **N0)
    return o


def hallenfenster(g, w, c, d, y0, y1, un, teil=None):
    """hohes Fenster der Rückwand, fast bündig mit der Wand: breiter heller Rahmen, Mittelpfosten, dicker Kämpfer in Höhe teil"""
    o = Op(c, 1.98, y0, y1, 'rect')
    o.flach = lmlib.FLACH
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, y1, d + .06, HOLZ, **N0)
        g.rect(w, o.a + .14, o.b - .14, y0 + .12, y1 - .14, d + .10, 'GlasHaus', age=0, ash=0)
        return o
    M, t = HOLZ, .09
    r0, g.raum = g.raum, SAAL
    g.rect(w, o.a, o.b, y0, y1, d - t, 'GlasHaus', age=0, ash=0)
    g.raum = r0
    g.sweep(M, o.contour(1e9), [(.0, 0), (0, .03), (-.05, .03), (-.05, .01), (-.13, .01), (-.13, -t)], w=w, plane='v', base=d, caps=True, smooth=False, **N0)
    f = lambda a, b, u, v, e: g.box(w, a, b, u, v, d - t, d - t + e, M, faces='flrtb', **N0)
    f(o.a, o.b, y0, y0 + .12, t)
    f(c - .085, c + .085, y0, y1, .085)
    if teil:
        f(o.a + .1, o.b - .1, teil - .09, teil + .09, .095)
    Y = [(y0, teil or y1)] + ([(teil, y1)] if teil else [])
    for u, v in Y:
        for i in range(1, un):
            y = u + (v - u) * i / un
            f(o.a + .1, o.b - .1, y - .02, y + .02, .045)
    g.sweep('Zink', [(o.a - .03, d), (o.b + .03, d)], [(0, y0 - .06), (.075, y0 - .045), (.075, y0 - .02), (0, y0 + .005)], w=w, smooth=False, caps=True, **N0)
    return o


def rundbild(g, w, y, R=.99):
    """rundes Zeichen im Giebel: weißer Ring, geschwungener Steg, dunkle Schale oben rechts und weiße unten links; im Norden wie im Süden gleich"""
    M, K = FASCHE, dict(age=.12, ash=0)
    D = np.radians
    r, seg = .785, 12 if lmlib.GROB else 40
    if lmlib.FLACH:
        t = np.linspace(0, 2 * math.pi, 17)[:-1]
        g.poly(M, [w.p3(R * math.cos(a), .05, y + R * math.sin(a)) for a in t], n=(float(w.n[0][0]), 0, float(w.n[0][1])), **K)
        t = np.linspace(D(-47), D(150), 7)                   # dunkle Schale oben rechts
        g.poly('EisenHell', [w.p3(.80 * math.cos(a), .07, y + .80 * math.sin(a)) for a in t], n=(float(w.n[0][0]), 0, float(w.n[0][1])), age=0, ash=0)
        return
    nn = (float(w.n[0][0]), 0, float(w.n[0][1]))
    t = np.linspace(0, 2 * math.pi, seg + 1)[:-1]
    # Grund der weißen Schale
    g.poly(M, [w.p3(.80 * math.cos(a), -.035, y + .80 * math.sin(a)) for a in t], n=nn, **K)
    ring = [(R * math.cos(a), y + R * math.sin(a)) for a in t[::-1]]
    g.sweep(M, ring, [(0, 0), (0, .035), (-.02, .050), (-.10, .055), (-.17, .045), (-.205, .015), (-.21, -.035)], w=w, plane='v', closed=True, **K)
    # dunkle Fläche: Kreisbogen vom Schwanz über rechts und oben, runder Kopf links oben, S-Linie zurück
    n = 5 if lmlib.GROB else 14
    P = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(D(-47), D(88), n * 2)]
    P += [(.03 + .365 * math.cos(a), .42 + .365 * math.sin(a)) for a in np.linspace(D(96), D(268), n)]
    P += [(.14, .038), (.25, -.005), (.35, -.075), (.43, -.17), (.485, -.29), (.52, -.43)]
    g.poly('EisenHell', [w.p3(a, -.028, y + b) for a, b in P], n=nn, age=0, ash=0)
    S_ = P[2 * n - 1:] + [P[0]]
    S_ = [(a, y + b) for a, b in S_]
    if not lmlib.GROB:                                       # Steg an der S-Linie, läuft an beiden Enden in den Ring
        g.sweep(M, S_[::-1], [(.0, -.035), (.005, .02), (-.03, .045), (-.07, .045), (-.10, .02), (-.11, -.035)][::-1] if False else [(.045, -.035), (.035, .025), (.0, .045), (-.035, .025), (-.045, -.035)], w=w, plane='v', caps=True, **K)


def halle(g, q, fugen, leuchten=True):
    """Pfeilerhalle: Eckpfeiler, vier Pfeiler, Rückwand mit fünf hohen Fenstern und Türen, Architrav, Giebel mit Rundbild"""
    v = stirn(q, PZ, PX)                                     # Vorderkante
    K = dict(age=.24, ash=0)
    A = AR
    # Eckpfeiler: Putz mit Sandsteinkanten
    for e in (-1, 1):
        a, b = sorted((e * XI, e * PX))
        putzwand(g, v, a, b, DU, A, alt=.20)
        for s0, s1 in ((a, a + .24), (b - .24, b)):
            quaderband(g, v, s0, s1, .0, A - .02, 11 + int(s0 * 7) + q)
        # Innenseite (zur Halle) und Außenseite
        z0, z1 = sorted((q * KZ, q * PZ))
        innen = seite(-1 if e > 0 else 1, 0, z0, z1)
        innen = Flucht((e * XI, z0), (e * XI, z1), z0) if e > 0 else Flucht((e * XI, z1), (e * XI, z0), -z1)
        aussen = Flucht((e * PX, z1), (e * PX, z0), -z1) if e > 0 else Flucht((e * PX, z0), (e * PX, z1), z0)
        for w, k in ((innen, .25), (aussen, .36)):
            putzwand(g, w, w.s0, w.s0 + w.L, DU, A, alt=.24)
            sv = w.ort(w.p[0][0], q * PZ)                    # Vorderkante auf dieser Wand
            s0, s1 = (sv, sv + k) if abs(sv - w.s0) < .01 else (sv - k, sv)
            quaderband(g, w, s0, s1, .0, A - .02, 40 + 3 * e + q)
        # Schulter: hier springt der Saalbau vor
        h = stirn(q, KZ, KX)
        s0, s1 = sorted((e * PX, e * KX))
        g.rect(h, s0, s1, DU, 14.99, 0, PUTZ, age=.3, ash=0)
        if not lmlib.GROB:
            g.rect(h, s0, s1, 0, A - .02, .006, SAND, age=.35, ash=0)
    # Pfeiler
    for i, x in enumerate(PFEILER):
        pfeiler(g, x, q, 7 * i + 3 + q, fugen[i])
    # Rückwand
    r = stirn(q, KZ, XI)
    ops = []
    for c in ACHSE:
        ops.append(hallentuer(g, r, c, 0, q < 0))
        ops += [hallenfenster(g, r, c, 0, 6.48, 13.13, 3, 9.70)] if q > 0 else [hallenfenster(g, r, c, 0, 5.18, 9.04, 3), hallenfenster(g, r, c, 0, 9.38, 13.20, 3)]
    lochwand(g, r, -XI, XI, BO - .3, A, ops, d=0, mat=HONIG, **K)
    if not lmlib.GROB:
        g.box(r, -XI, XI, BO, BO + .10, 0, .012, SAND, faces='ft', age=.45, ash=0)
    # Decke
    z0, z1 = q * KZ, q * PZ
    flaeche(g, PUTZ, [(-XI, A, z0), (XI, A, z0), (XI, A, z1), (-XI, A, z1)], 1.6, unten=True, age=.35, ash=0)
    if leuchten and not lmlib.GROB:
        for x in (-3.0, 0.0, 3.0):
            w = Flucht((x - 1, q * 25.85 + .11), (x + 1, q * 25.85 + .11), -1.0)
            g.box(w, -.17, .17, A - .13, A, -.22, 0, 'EisenHell', faces='flrb', **N0)
            u = Flucht((x + 1, q * 25.85 - .11), (x - 1, q * 25.85 - .11), -1.0)
            g.rect(u, -.17, .17, A - .13, A, 0, 'EisenHell', **N0)
            g.rect(w, -.13, .13, A - .11, A - .02, .004, 'Milchglas', **N0)
    # Architrav, Fußgesims des Giebels
    P = [(-PX, KZ), (-PX, PZ), (PX, PZ), (PX, KZ)] if q > 0 else [(PX, -KZ), (PX, -PZ), (-PX, -PZ), (-PX, -KZ)]
    g.sweep(PUTZ, P, [(0, A), (0, 15.0)], smooth=False, age=.2, ash=0)
    architrav(g, P)
    g.sweep('SteinHell', [(-PX - .02, 0), (PX + .02, 0)], [(.02, 14.86), (.035, 14.875), (.045, 14.91), (.085, 14.955), (.095, 14.96), (.095, 15.01)] if not lmlib.GROB else [(.02, 14.86), (.095, 15.01)], w=v, smooth=False, age=.3, ash=0)
    g.sweep(SCHWARZ, [(-PX - .02, 0), (PX + .02, 0)], [(.095, 15.005), (.118, 15.0), (.118, 15.03), (0, 15.11)], w=v, smooth=False, age=.4, ash=0)
    # Giebelfeld
    top = lambda s: FI - .18 - NEI * abs(s)
    ro, yc = .97, 17.54
    k = dict(age=.24, ash=0)
    if lmlib.FLACH:
        g.poly(PUTZ, [v.p3(-8.95, 0, 15.0), v.p3(8.95, 0, 15.0), v.p3(0, 0, top(0))], n=(0, 0, q), **k)
    else:
        xs = np.linspace(-ro, ro, 9 if lmlib.GROB else 25)
        yk = np.sqrt(np.maximum(0, ro * ro - xs * xs))
        T = np.array([top(s) for s in xs])
        g.between(v, xs, np.full_like(xs, 15.0), yc - yk, 0, PUTZ, **k)
        g.between(v, xs, yc + yk, T, 0, PUTZ, **k)
        for e in (-1, 1):
            s = np.linspace(ro, 9.05, 3 if lmlib.GROB else 9)
            s = e * s if e > 0 else -s[::-1]
            g.between(v, s, np.full_like(s, 15.0), np.maximum(15.0, [top(x) for x in s]), 0, PUTZ, **k)
    rundbild(g, v, yc)
    # Ortgang: Stirnbrett und Untersicht folgen der Dachschräge, unten geknickt auf die Hängeplatte der Traufe
    u = .37
    for e in (-1, 1):
        F = [(0, FI), (e * 8.97, FI - NEI * 8.97), (e * 8.97, 15.165), (e * 8.70, 15.165), (0, FI - .31)]
        n = (0, 0, q)
        k = dict(age=.22, ash=0)
        g.poly('SteinHell', [v.p3(s, u, y) for s, y in F], n=n, **k)
        a = np.array([-e * q * NEI, -1.0, 0.0])
        a[0] = -e * NEI if q > 0 else e * NEI                # zeigt nach unten zur Giebelmitte (Welt: s kehrt sich im Norden um)
        a = a / np.linalg.norm(a)
        g.poly('SteinHell', [v.p3(s, d, y) for s, y, d in ((0, FI - .31, 0), (0, FI - .31, u), (e * 8.70, 15.165, u), (e * 8.70, 15.165, 0))], n=tuple(a), age=.4, ash=0)
        if not lmlib.GROB:                                   # Kehle zwischen Wand und Untersicht, Aufkantung aus Blech auf dem Ortgang
            L = [(0, FI - .31), (e * 8.72, FI - .31 - NEI * 8.72)]
            g.sweep('SteinHell', L if e > 0 else L[::-1], [(0, .135), (-.02, .125), (-.05, .075), (-.09, .045), (-.105, .04), (-.105, 0)], w=v, plane='v', caps=True, smooth=False, age=.42, ash=0)
            L = [(0, FI + .035), (e * 8.99, FI + .035 - NEI * 8.99)]
            g.sweep(SCHWARZ, L if e > 0 else L[::-1], [(-.17, .13), (.0, .14), (.004, u + .016), (-.055, u + .016), (-.055, u)], w=v, plane='v', caps=True, smooth=False, age=.35, ash=0)


def halle_kollision(g, q):
    s = lambda x0, x1, a, b, y0, y1: g.kol([(x0, max(q * a, q * b)), (x1, max(q * a, q * b)), (x1, min(q * a, q * b)), (x0, min(q * a, q * b))], y0, y1)
    for e in (-1, 1):
        a, b = sorted((e * XI, e * PX))
        s(a, b, KZ, PZ, DU, AR)
    for x in PFEILER:
        s(x - .53, x + .53, PZ - 1.0, PZ, BO - .5, AR)
    s(-PX, PX, KZ - .3, PZ, AR, 15.1)


# ---------------------------------------------------------------- Stirnseiten der Seitenflügel
def fluegelstirn(g, q, e):
    """Südfront (q = 1) oder Nordfront (q = -1) eines Seitenflügels; e = 1 Osten, -1 Westen"""
    w = stirn(q, WZ, WX)
    v = 1 if e * q > 0 else -1                               # Vorzeichen der Laufkoordinate auf dieser Seite
    S = lambda a, b: tuple(sorted((v * a, v * b)))
    def fe(a, b, y0, y1, art, **k):
        return off(*S(a, b), y0, y1, art, **k)
    unten = (7.77, 7.985)
    if q > 0:
        a, b = S(KX, RX_)
        putzwand(g, w, a, b, DU, 8.0, [fe(12.59, 17.82, 4.39, 7.04, 'f')], d=-RUECK, alt=.16)
        zahnschnitt(g, w, *S(KX, 20.30), -RUECK)
        a, b = S(RX_, WX)
        putzwand(g, w, a, b, DU, 8.0, [fe(22.80, 24.42, 4.42, 7.04, 'b')], alt=.20)
        i = Flucht(w.xz(v * RX_, -RUECK), w.xz(v * RX_, 0)) if v > 0 else Flucht(w.xz(v * RX_, 0), w.xz(v * RX_, -RUECK))
        g.rect(i, 0, i.L, DU, 8.0, 0, SAND, age=.3, ash=0)
        quaderband(g, w, *S(RX_, RX_ + .25), .0, 7.895, 60 + e)
        quaderband(g, w, *S(WX - .28, WX), .0, 7.895, 64 + e)
        F = S(RX_, WX)
        regenrohr(g, w, v * 20.53, d=-.045)
    else:
        a, b = S(KX, WX)
        putzwand(g, w, a, b, DU, 8.0, [fe(12.20, 17.42, 4.33, 6.84, 'f'), fe(12.32, 13.50, 1.46, 3.43, 'd'), fe(15.95, 17.10, 1.46, 3.44, 'd'), fe(23.05, 24.36, 1.42, 3.42, 'd')], alt=.30)
        quaderband(g, w, *S(WX - .28, WX), .0, 7.895, 68 + e)
        F = S(KX, WX)
        keller(g, w, [S(23.0, 24.3) + (.17, .42), S(18.4, 20.0) + (.17, .42)])
    if not lmlib.GROB:                                       # flaches Band unter der Traufe
        g.sweep(PUTZ, [(F[0], 0), (F[1], 0)], [(0, 7.90), (.012, 7.902), (.012, 7.98)], w=w, smooth=False, caps=True, age=.2, ash=0)


# ---------------------------------------------------------------- Freitreppe und Terrasse vor der Südfront
PLATTE = 'PlattenHell'


def terrasse(g):
    """vier Stufen vor der Halle, davor die breite Terrasse mit drei flachen Stufen ringsum"""
    K = dict(age=.25, ash=1)
    TY, TX, TZ = .42, 13.60, 38.90
    st = [(1.02 - .15 * i, 7.70 + .38 * i, 27.72 + .36 * i) for i in range(4)]
    fl = lambda x0, x1, z0, z1, y, m=PLATTE, **k: flaeche(g, m, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], 2.5, **(k or K))
    if lmlib.FLACH:                                          # aus der Ferne zwei glatte Absätze; einzelne Stufen fielen unter die Mindestgröße der Weitstufe
        x, z = TX + .35, TZ + .35
        g.sweep(PLATTE, [(-x, WZ), (-x, z), (x, z), (x, WZ)], [(0, TY - 1.1), (0, TY)], smooth=False, age=.36, ash=0)
        fl(-x, x, WZ - RUECK, z, TY)
        g.sweep(PLATTE, [(-8.2, PZ), (-8.2, 28.25), (8.2, 28.25), (8.2, PZ)], [(0, TY), (0, BO)], smooth=False, age=.34, ash=0)
        fl(-8.2, 8.2, KZ - .05, 28.25, BO)
        return
    # Hallenboden und Stufen
    fl(-XI, XI, KZ - .05, PZ, BO)
    for i, (y, x, z) in enumerate(st):
        zi = PZ if i == 0 else st[i - 1][2]
        xi = 0 if i == 0 else st[i - 1][1]
        P = [(-x, PZ), (-x, z), (x, z), (x, PZ)]
        g.sweep(PLATTE, P, [(-.012, y - .16), (-.012, y - .035), (0, y - .030), (0, y - .006), (-.006, y)] if not lmlib.GROB else [(0, y - .16), (0, y)], smooth=False, age=.34, ash=0)
        if i == 0:
            fl(-x, x, PZ, z, y)
        else:
            fl(-x, x, zi, z, y)
            for e in (-1, 1):
                a, b = sorted((e * xi, e * x))
                fl(a, b, PZ, zi, y)
    # Terrasse: Flächen neben und vor der Halle
    for a, b, c, d in ((-TX, -PX, WZ - RUECK, PZ), (PX, TX, WZ - RUECK, PZ), (-TX, TX, PZ, TZ)):
        fl(a, b, c, d, TY)
    for i in range(3):
        y, a = TY - .14 * i, .35 * i
        P = [(-TX - a, WZ), (-TX - a, TZ + a), (TX + a, TZ + a), (TX + a, WZ)]
        g.sweep(PLATTE, P, [(-.010, y - .15 - (.5 if i == 2 else 0)), (-.010, y - .035), (0, y - .030), (0, y - .006), (-.006, y)] if not lmlib.GROB else [(0, y - .15 - (.5 if i == 2 else 0)), (0, y)], smooth=False, age=.36, ash=0)
        if i:
            b = a - .35
            fl(-TX - a, TX + a, TZ + b, TZ + a, y)
            for e in (-1, 1):
                u, v = sorted((e * (TX + b), e * (TX + a)))
                fl(u, v, WZ - RUECK, TZ + b, y)
    # Physik: Rampen statt Stufen
    o, i = TX + .9, TX
    aus = [(-o, WZ - .2), (-o, TZ + .9), (o, TZ + .9), (o, WZ - .2)]
    inn = [(-i, WZ - .2), (-i, TZ), (i, TZ), (i, WZ - .2)]
    g.band(aus, .0, inn, TY)
    g.boden(inn, TY)
    g.band([(-9.1, PZ), (-9.1, 29.1), (9.1, 29.1), (9.1, PZ)], TY, [(-7.7, PZ), (-7.7, 27.72), (7.7, 27.72), (7.7, PZ)], BO)
    g.boden([(-7.7, 27.72), (7.7, 27.72), (7.7, KZ - .1), (-7.7, KZ - .1)], BO)
