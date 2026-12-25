"""Herz-Jesu-Kirche Dresden-Johannstadt und Striesen, Borsbergstraße (August Kaufhold, 1903 bis 1905): neugotische Pfeilerbasilika aus braunem bis schwarzem Elbsandstein
mit hellen Fugen, Eckturm mit Uhrgiebeln, vier Kupfertürmchen und achtseitigem Helm, Querkapellen mit Doppelgiebeln, Chor im Zehneck, Chorturm, Sakristei mit Türmchen.

Rahmen: x nach Osten (Krenkelstraße), z nach Süden (Borsbergstraße), y über 1,75. Kirchenachse x = 0,95, Turmmitte (10,38, 18,38).
Grundriss aus LoD2 (DESNATPU1000Boo0) und DOM1, Höhen und Gliederung aus neun gemeinsam gelösten Fotokameras von 2013 (±0,2 bis 0,3 m).
Nicht belegt: unterer Teil von Hauptportal und Südkapelle (hinter Bäumen), Fenster der Joche am Turm, Ostwand der Sakristei. Das südöstliche Ecktürmchen fehlt auf einem Fernbild von 2026,
steht aber in der Vermessung. Der Turmhelm trägt nach demselben Bild neues braunes Kupfer und ein kleines Kreuz (Form und Farbe nur im Umriss). Christusfigur und Portalplastik sind Stellvertreter.
"""
import kirchenlib
from kirchenlib import *
from blasewitz import fuge, block, absatz, prisma, krabbe
from briesnitz import weiter, Vier
from fernlib import Fern, FERN_GLAS
from martin import waende
from garnison import W_, acht, vieleck, mauer, sims, scheibchen, saeule, bogenstab, E_
from striesen import steinkreuz_, treppe

INFO = {"file": "herzjesu.glb", "x": 3156.283, "z": 551.289, "y": 1.75, "yaw": -19.841, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Herz-Jesu-Kirche: Eckturm mit Uhrgiebeln, Kupfertürmchen und Achteckhelm, Basilika mit Strebebögen, Querkapellen, Chor, Chorturm, Sakristei"}
S, T, KU, EI, GL, GH, ROT = 'SandMartin', 'SchieferHerzJesu', 'Gruenspan', 'Eisen', 'GlasBlasewitz', 'GlasStriesen', 'ZiegelPetri'
NAMEN = {S: 'SandHerzJesu', 'SandCotta': 'SandHerzJesu', ROT: 'SaeuleGarnison'}
UK, PH, SW = -1.2, .79, .97                                  # Unterkante, Sockel vorn und an der Wand
A, SAND, HELL, DU, NN = dict(ash=1.0, age=.50), dict(ash=0.0, age=.44), dict(ash=0.0, age=.18), dict(ash=0.0, age=.92), dict(ash=0, age=0)
AT, AH = dict(ash=1.0, age=.60), dict(ash=1.0, age=.30)      # Turm und Giebel, helle Hochschiffwand
SO = dict(ash=1.0, age=.26)                                  # Sockel
TK, TD = dict(ash=1.0, age=.40), dict(ash=0, age=.45)        # Schieferdach, Schieferplatten
KH, KD = dict(ash=0, age=.12), dict(ash=0, age=.60)          # grünes Kupfer, schwarzgrünes mit hellen Flecken
PA = 'PatinaHerzJesu'
TX, TZ, TH, TG = 10.38, 18.38, 4.35, 4.32                    # Turm: Mitte, halbe Breite unten, Glockengeschoss
C = (TX, TZ)
GX, ZF, SC, SA, SQ = .95, 20.33, 5.65, 10.35, 14.58          # Achse, Südfront, Abstand von Hochschiff-, Seitenschiff- und Querkapellenwand
ZC, YT, YF, NG = -20.9, 15.05, 24.37, 1.53                   # Chormitte, Traufe, First, Neigung
RT = 6.09                                                    # Traufhalbmesser
PZ = (-3.48, 2.42, 8.25, 14.02, 19.86)                       # Strebepfeiler
JO = (-.55, 5.33, 11.13, 16.83)                              # Joche des Langhauses
QM, QS, QN = (-6.33, -12.14), -2.85, -15.70                  # Querkapellen: Giebelachsen, Süd- und Nordwand
QT = -9.24                                                   # Kehle zwischen den beiden Giebeln
CT, CH_ = (7.92, -19.76), 1.41                               # Chorturm
TT, TR_ = (12.98, 13.15), 1.40                               # Treppentürmchen
KP = (8.42, -16.76)                                          # Spitze der Eckkapellen (Abstand von der Achse, z)
VX, VZ, VS = (11.55, 15.20), -18.08, (12.55, -16.20)          # Vorhalle: West- und Ostwand, Nordwand, Dachspitze
ST = (-15.70, -23.25)                                        # Türmchen der Sakristei


# ---------------------------------------------------------------- Helfer
class Klee(Op):
    """Kleeblattbogen mit spitzem Mittelpass, Kämpfer y1, Scheitel top"""

    def __init__(self, c, w, y0, y1, top):
        super().__init__(c, w, y0, y1, 'arch', n=14)
        self.rise, self.top = top - y1, top

    def ss(self, ds=1e9):
        x = np.array([-1, -.92, -.74, -.56, -.50, -.34, -.16, 0]) if not lmlib.GROB else np.array([-1, -.56, 0])
        return self.c + np.concatenate([x, -x[::-1][1:]]) * self.w / 2

    def hi(self, s):
        x = np.minimum(np.abs(np.asarray(s, float) - self.c) / (self.w / 2), 1)
        a = .40 * np.sqrt(np.maximum(0, 1 - ((x - .55) / .45) ** 2))
        b = .44 + .56 * np.sqrt(np.maximum(0, 1 - (x / .56) ** 1.35))
        return self.y1 + self.rise * np.where(x < .55, b, np.where(x < .60, .40, a))

    def half(self, y):
        return self.w / 2 if y <= self.y1 else self.w * .28 * max(0, 1 - max(0, (y - self.y1) / self.rise - .44) / .56) ** .6


def spitz(c, w, y0, y1, top, n=12):
    return Spitz(c, w, y0, y1, ((top - y1) / w) ** 2 + .25, n)


def tafel(g, w, s0, s1, ya, da, yb, db, t=.06, mat=T, k=TD):
    """Platte in der Schräge von der Vorderkante (ya, da) hinauf zu (yb, db)"""
    P = lambda s, y, d: punkt(w, s, y, d)
    n, e = w.n[0], w.t[0]
    g.dach(mat, [P(s0, ya + t, da), P(s1, ya + t, da), P(s1, yb + t, db), P(s0, yb + t, db)], **k)
    if lmlib.FLACH:
        return
    fuge(g, mat, [P(s0, ya, da), P(s1, ya, da), P(s1, ya + t, da), P(s0, ya + t, da)], (n[0], 0, n[1]), **k)
    fuge(g, mat, [P(s0, ya, da), P(s1, ya, da), P(s1, yb, db), P(s0, yb, db)], (n[0] * .1, -1, n[1] * .1), **k)
    for s, q in ((s0, -1), (s1, 1)):
        fuge(g, mat, [P(s, ya, da), P(s, ya + t, da), P(s, yb + t, db), P(s, yb, db)], (e[0] * q, 0, e[1] * q), **k)


def bank(g, w, a, b, y1, tief, y0, aus=.10, mat=T, d=0.0, ueber=.08):
    """Sohlbank: Schieferplatte vom Glas herab bis vor die Wand"""
    if not lmlib.FLACH:
        tafel(g, w, a - ueber, b + ueber, y0, d + aus, y0 + (y1 - y0) * aus / (tief + aus), d, .05, mat)
        g.dach(mat, [punkt(w, a - .01, y0 + (y1 - y0) * aus / (tief + aus) + .05, d), punkt(w, b + .01, y0 + (y1 - y0) * aus / (tief + aus) + .05, d), punkt(w, b + .01, y1, d - tief), punkt(w, a - .01, y1, d - tief)], **TD)


def ring(g, w, o, b=.28, vor=.02, d=0.0, k=SAND):
    """Bogen aus Keilsteinen über dem Kämpfer, kaum vortretend"""
    if not lmlib.GROB:
        V = [p for p in o.contour(w.ds) if p[1] >= o.y1 - 1e-6]
        g.sweep(S, V, [(b, 0), (b, vor), (0, vor), (0, 0)], w=w, plane='v', base=d, caps=True, **k)


def licht(g, w, o, tief=.32, d=0.0, glas=GL, k=SAND, quer=0):
    """Öffnung mit gerader Laibung, Glas und Windeisen; liefert die Öffnung für die Wand"""
    s = o.ss(w.ds)
    if lmlib.FLACH:
        g.between(w, s, o.lo(s), o.hi(s), d + .05, glas, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(w.ds), [(0, d), (0, d - tief)], w=w, plane='v', **k)
    scheibchen(g, w, o, d - tief + .02, glas)
    if quer and not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for i in range(1, quer):
            y = o.y0 + (o.y1 - o.y0) * i / (quer - 1)
            g.box(w, o.a, o.b, y - .018, y + .018, d - tief, d - tief + .05, EI, faces='ft', **NN)
        g.grp = gr
    return o


def nische(g, w, o, tief=.24, d=0.0, k=SAND, grund=None):
    """Blendnische"""
    if lmlib.FLACH:
        o.flach = True
        return o
    s = o.ss(w.ds)
    g.sweep(S, o.contour(w.ds) + [(o.a, o.y0)], [(0, d), (0, d - tief)], w=w, plane='v', **k)
    g.between(w, s, o.lo(s), o.hi(s), d - tief, S, **(grund or dict(ash=1.0, age=.30)))
    return o


def schlitz(g, w, c, b, y0, y1, tief=.30, d=0.0, glas='TuerDunkel'):
    o = Op(c, b, y0, y1)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, y0, y1, d + .05, glas, **NN)
        o.flach = True
        return o
    g.sweep(S, [(o.a, y0), (o.a, y1), (o.b, y1), (o.b, y0)], [(0, d), (0, d - tief)], w=w, plane='v', closed=True, **SAND)
    scheibchen(g, w, o, d - tief + .01, glas)
    return o


def zwilling(g, w, c, b, luft, y0, y1, top, glas=GL, tief=.34, d=0.0, k=SAND, unten=.30, quer=4, n=2, hoch=0.0):
    """n Kleeblattfenster nebeneinander auf gemeinsamer Schieferbank; hoch = Überhöhung des mittleren"""
    O = []
    for i in range(n):
        h = hoch if n == 3 and i == 1 else 0
        q = b + (.14 if h else 0)
        o = Klee(c + (i - (n - 1) / 2) * (b + luft + (.07 if n == 3 else 0)), q, y0, y1 + h, top + h)
        O.append(licht(g, w, o, tief, d, glas, k, quer))
        ring(g, w, o, luft / 2 - .004, .03, d, k)
    bank(g, w, O[0].a, O[-1].b, y0, tief, y0 - unten, .10, d=d)
    if not lmlib.FLACH:
        for o in O:
            o.y0 = y0 - unten * tief / (tief + .10)
            for q in (o.a, o.b):
                g.sweep(S, [(q, 0), (q, -tief)] if q == o.a else [(q, -tief), (q, 0)], [(0, o.y0), (0, y0 + .02)], w=w, **k)
    return O


def streb(g, w, s, b, stufen, kopf, y0=UK, k=A, schiefer=.07, sockel=True, ende=.0, platte=(T, TD), aus=.09):
    """Strebepfeiler mit Platten auf den Schrägen: stufen [(Unterkante der Platte, Vorsprung, ab der zweiten Stufe Oberkante der Schräge darunter)], kopf = Anschnitt an der Wand"""
    ya = y0
    for i, (y1, p) in enumerate(t[:2] for t in stufen):
        q, ye = stufen[i + 1][1:3] if i + 1 < len(stufen) else (ende, kopf)
        n = (ye - y1) / (p + aus - q)
        yb = y1 + aus * n
        g.sweep(S, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, ya), (0, yb)], w=w, **k)
        prisma(g, w, s, b / 2, p, yb, b / 2, q, ye, S, **k)
        tafel(g, w, s - b / 2 - schiefer, s + b / 2 + schiefer, y1, p + aus, ye, q, .06, *platte)
        ya = ye
    if sockel and not lmlib.FLACH:
        p = stufen[0][1]
        g.sweep(S, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(.22, UK), (.22, PH), (0, SW)], w=w, **SO)


def kappe(g, a, b, h, yt, yg, t=.10, mat=T, k=TD):
    """kleines Satteldach aus Platten der Dicke t: Firstenden a und b (x, z), halbe Breite h, Traufe yt, First yg"""
    u = np.array([b[0] - a[0], b[1] - a[1]]) / math.dist(a, b)
    for e in (-1, 1):
        n = np.array([-u[1], u[0]]) * e
        P = lambda c, v, y: (c[0] + n[0] * h * v, y, c[1] + n[1] * h * v)
        g.dach(mat, [P(a, 1, yt), P(b, 1, yt), P(b, 0, yg), P(a, 0, yg)], **k)
        if lmlib.FLACH:
            continue
        v = t * math.hypot(h, yg - yt) / h                    # lotrechtes Maß der Plattendicke
        fuge(g, mat, [P(a, 1, yt), P(b, 1, yt), P(b, 1, yt - t * .8), P(a, 1, yt - t * .8)], (n[0], 0, n[1]), **k)
        fuge(g, mat, [P(a, 1, yt - t * .8), P(b, 1, yt - t * .8), P(b, 0, yg - v), P(a, 0, yg - v)], (-n[0] * .3, -1, -n[1] * .3), **k)
        for c, o in ((a, -1), (b, 1)):
            fuge(g, mat, [P(c, 1, yt), P(c, 1, yt - t * .8), P(c, 0, yg - v), P(c, 0, yg)], (u[0] * o, 0, u[1] * o), **k)


def kappenmitte(c, h, yt, yg, t):
    """Höhe in der Plattenmitte einer kappe im Abstand c vom First: so hoch reicht die Wand darunter, ohne Schlitz und ohne durchzustoßen"""
    q = 1 - c / h
    oben = yt + q * (yg - yt)
    if lmlib.FLACH:
        return oben - .01
    return (oben + yt - t * .8 + q * (yg - t * math.hypot(h, yg - yt) / h - yt + t * .8)) / 2


def fuss(g, *P):
    """Sockel mit Schräge längs eines Wegs"""
    if not lmlib.FLACH:
        g.sweep(S, list(P), [(.24, UK), (.24, PH), (0, SW)], caps=True, **SO)


def rinne(g, P, y, aus=.42, k=DU, closed=False, h=.55):
    """Traufgesims mit dunkler Rinne: Oberkante y"""
    g.sweep(S, P, [(0, y - h), (aus * .35, y - h * .62), (aus * .55, y - h * .30), (aus * .72, y - .12)], closed=closed, caps=not closed, **k)
    g.sweep('RinneHerzJesu', P, [(aus * .72, y - .12), (aus, y - .10), (aus + .02, y + .03), (aus - .12, y + .03)], closed=closed, caps=False, **NN)


def rohr(g, w, s, y0, y1, d=.14):
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.tube('RinneHerzJesu', [punkt(w, s, y1, d + .16), punkt(w, s, y1 - .4, d), punkt(w, s, y0, d)], .06, 5, **NN)
        g.grp = gr


def knauf(g, c, y0, y1, r=.24, k=None):
    """Kupferspitze: geschweifter Kegel mit flachem Knauf"""
    k, h = k or KH, y1 - y0
    if lmlib.GROB:
        fernprofil(g, KU, c, [(r, y0), (r * .28, y0 + h * .45), (r * .18, y1 - .1), (0, y1)], 4, **k)
        return
    g.lathe(KU, c, [(r * .5, y0 - .06), (r * 1.05, y0 - .06), (r * .62, y0 + h * .20), (r * .36, y0 + h * .48), (r * .24, y1 - .20), (r * .62, y1 - .14), (r * .74, y1 - .07), (r * .5, y1 - .01), (0, y1)], 8, **k)


def fallkante(g, w, F, breite=.34, vor=.10, hinten=.50, mat=T, k=None):
    """flache Abdeckung eines Giebels"""
    k = k or TD
    g.sweep(mat, F, [(.02, -hinten), (.09, -hinten), (.09, vor), (-.02, vor), (-.05, 0)], w=w, plane='v', caps=True, **k)


def masswerk_(g, w, c, a, b, y0, ys, top, bahnen, unten, tief=.26, d=0.0, glas=GL, kreis=None, k=HELL, quer=6):
    """Spitzbogenfenster mit ausgeschnittener Maßwerktafel. a äußere, b lichte Breite, ys Kämpfer, top äußerer Scheitel, bahnen [(Mitte, Breite, Kämpfer, Scheitel)], kreis (y, Halbmesser), unten Außenkante der Bank.
    Liefert die Öffnung für die Wand"""
    o = spitz(c, a, y0, ys, top)
    if lmlib.FLACH:
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), d + .04, S, **k)
        for m, q, y1, t in bahnen:
            u = Klee(c + m, q, y0 + .1, y1, t)
            s = u.ss()
            g.between(w, s, u.lo(s), u.hi(s), d + .08, glas, **NN)
        if kreis:
            g.scheibe(w, c, kreis[0], [(kreis[1], d + .08), (0, d + .081)], 6, glas, **NN)
        o.flach = True
        return o
    e, t = (a - b) / 2, d - tief
    f = tief / (tief + .10)
    o.y0 = y0 - (y0 - unten) * f                             # Schnitt der Bank mit der Wandflucht
    V = o.contour(w.ds)
    g.sweep(S, V, [(0, d), (-e * .30, d - .03), (-e * .42, d - .12), (-e * .8, d - .14), (-e, t)] if not lmlib.GROB else [(0, d), (-e, t)], w=w, plane='v', **k)
    O = [Klee(c + m, q, y0, y1, h) for m, q, y1, h in bahnen]
    if kreis:
        O.append(Vier(c, 2 * kreis[1], kreis[0] - kreis[1], kreis[0] + kreis[1]) if not lmlib.GROB else Op(c, 2 * kreis[1], kreis[0] - kreis[1], kreis[0] + kreis[1], 'oval', n=8))
    i = spitz(c, b + .06, y0, ys, top - e * 1.25)
    s = i.ss()
    giebelwand(g, w, list(zip(s, i.hi(s))), o.y0, O, t, S, **k)
    for u in O:
        g.sweep(S, u.contour(w.ds), [(.05, t), (0, t - .04), (0, t - .16)] if not lmlib.GROB else [(0, t), (0, t - .16)], w=w, plane='v', closed=u.kind == 'oval', **k)
        if u.kind != 'oval':                                 # Boden zwischen Bank und Glas
            fuge(g, T, [punkt(w, u.a - .01, y0, t + .01), punkt(w, u.b + .01, y0, t + .01), punkt(w, u.b + .01, y0 + .01, t - .16), punkt(w, u.a - .01, y0 + .01, t - .16)], (0, 1, 0), **TD)
        scheibchen(g, w, u, t - .15, glas)
        if quer and u.kind != 'oval' and not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for j in range(1, quer):
                y = y0 + (u.y1 - y0) * j / (quer - 1)
                g.box(w, u.a, u.b, y - .018, y + .018, t - .15, t - .10, EI, faces='ft', **NN)
            g.grp = gr
    if not lmlib.GROB:                                       # Dienste am Gewände und vor dem Pfosten
        gr, g.grp = g.grp, 'nah'
        kap = ys - .02
        for m in [-b / 2 + .02, b / 2 - .02] + ([0] if len(bahnen) == 2 else []):
            saeule(g, w.xz(c + m, t + .06), y0 + .02, kap, .075, k, 6)
        bogen = [p for p in i.contour(w.ds) if p[1] >= ys - 1e-6]
        g.tube(S, [punkt(w, p[0] - .03 * np.sign(p[0] - c), p[1], t + .05) for p in bogen], .06, 5, **k)
        g.grp = gr
    bank(g, w, o.a + .02, o.b - .02, y0, tief, unten, .10, d=d, ueber=.06)
    ring(g, w, o, .26, .025, d, dict(ash=0, age=.40))
    return o


def giebelkreuz(g, w, m, y0, y1, d=-.18, k=DU):
    """steinernes Giebelkreuz mit kantigen Armen auf achteckigem Fuß"""
    h, a = y1 - y0, .085
    c = w.xz(m, d)
    if lmlib.FLACH:
        block(g, w, m - .10, m + .10, y0, y1, d - .10, d + .10, S, **k)
        block(g, w, m - h * .22, m + h * .22, y0 + h * .58, y0 + h * .74, d - .08, d + .08, S, **k)
        return
    g.lathe(S, c, [(.20, y0 - .1), (.20, y0 + h * .12), (.12, y0 + h * .20)], 6, **k)
    block(g, w, m - a, m + a, y0 + h * .12, y1 - .02, d - a, d + a, S, **k)
    block(g, w, m - h * .15, m + h * .15, y0 + h * .59, y0 + h * .71, d - a * .92, d + a * .92, S, **k)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for x, y in ((-h * .16, y0 + h * .65), (h * .16, y0 + h * .65), (0, y1 - .06)):
            block(g, w, m + x - .12, m + x + .12, y - .12, y + .12, d - a * 1.15, d + a * 1.15, S, **k)
        g.grp = gr


def fussstein(g, w, s, b, y0, y1, yg, aus=.30, hinten=.55, k=DU):
    """Kragstein am Giebelfuß mit kleinem Satteldach"""
    P = lambda a, y, d: punkt(w, a, y, d)
    if lmlib.FLACH:
        block(g, w, s - b / 2, s + b / 2, y0, y1, -hinten, aus, S, **k)
    else:
        block(g, w, s - b / 2, s + b / 2, y0, y1, 0, aus, S, **k)
        for q in (-1, 1):
            fuge(g, S, [P(s + q * b / 2, y0, 0), P(s + q * b / 2, y1, 0), P(s + q * b / 2, y1, -hinten), P(s + q * b / 2, y0, -hinten)], (w.t[0][0] * q, 0, w.t[0][1] * q), **k)
        for q in (-1, 1):
            fuge(g, S, [P(s + q * b / 2, y0, aus), P(s + q * b / 2, y0, 0), P(s + q * b / 2, y0 - aus * .8, 0)], (w.t[0][0] * q, 0, w.t[0][1] * q), **k)
        fuge(g, S, [P(s - b / 2, y0, aus), P(s + b / 2, y0, aus), P(s + b / 2, y0 - aus * .8, 0), P(s - b / 2, y0 - aus * .8, 0)], (w.n[0][0], -1, w.n[0][1]), **k)
        fuge(g, S, [P(s - b / 2, y0, -.01), P(s + b / 2, y0, -.01), P(s + b / 2, y0 - aus * .8, -.01), P(s - b / 2, y0 - aus * .8, -.01)], (-w.n[0][0], 0, -w.n[0][1]), **k)
        fuge(g, S, [P(s - b / 2, y0, 0), P(s + b / 2, y0, 0), P(s + b / 2, y0, -hinten), P(s - b / 2, y0, -hinten)], (0, -1, 0), **k)
        fuge(g, S, [P(s - b / 2, y0, -hinten), P(s + b / 2, y0, -hinten), P(s + b / 2, y1, -hinten), P(s - b / 2, y1, -hinten)], (-w.n[0][0], 0, -w.n[0][1]), **k)
        for d, n in ((aus, 1), (-hinten, -1)):
            fuge(g, S, [P(s - b / 2, y1, d), P(s + b / 2, y1, d), P(s, yg - .06, d)], (w.n[0][0] * n, 0, w.n[0][1] * n), **k)
    kappe(g, w.xz(s, -hinten - .04), w.xz(s, aus + .06), b / 2 + .06, y1 - .06, yg, .07)


class Seite:
    """Ost- oder Westseite des Langhauses: gleiche Maße im Abstand u von der Achse"""

    def __init__(self, q):
        self.q = q

    def x(self, u):
        return GX + self.q * u

    def wand(self, u, z0, z1):
        """Längswand zwischen z0 (Nord) und z1 (Süd) und Umrechnung z -> Laufmaß"""
        if self.q > 0:
            return W_((self.x(u), z1), (self.x(u), z0)), lambda z: z1 - z
        return W_((self.x(u), z0), (self.x(u), z1)), lambda z: z - z0

    def quer(self, u0, u1, z, nord):
        """Querwand zwischen den Abständen u0 < u1, Ansicht von Norden oder Süden; Umrechnung u -> Laufmaß"""
        a, b = (self.x(u0), z), (self.x(u1), z)
        if (self.q > 0) == bool(nord):
            a, b = b, a
            return W_(a, b), lambda u: u1 - u
        return W_(a, b), lambda u: u - u0


# ---------------------------------------------------------------- Turm
def turm(g):
    P = quadrat(TX, TZ, TH)
    W = [W_(P[i], P[(i + 1) % 4]) for i in range(4)]
    m = TH
    for i, w in enumerate(W):
        O = []
        if i < 3:
            O += [schlitz(g, w, m + x, .28, 16.50, 18.05, glas=GL) for x in (-1.70, 1.70)]
        if i == 0:
            O += zwilling(g, w, m - .04, .64, .36, 11.78, 12.98, 13.58, unten=.22)
        if i == 1:
            O += zwilling(g, w, m - .14, .64, .36, 11.40, 12.60, 13.20, unten=.22)
            O.append(turmportal(g, w, TZ + TH - 18.50))
        g.panel(w, 0, w.L, UK, 19.0, O, 0, S, **AT)
    if not lmlib.FLACH:
        k = 1.95 + .55                                       # Sockel, im Osten vom Portal unterbrochen
        e = W[1]
        fuss(g, e.xz(m - .12 + k), P[2], (TX + 1.5, P[2][1]))
        fuss(g, (P[0][0], ZF), P[0], P[1], e.xz(m - .12 - k))
    g.sweep(S, P, [(0, 15.02), (.10, 15.10), (.14, 15.26), (.20, 15.30), (.20, 15.44), (0, 15.66)], closed=True, **DU)
    g.sweep(S, P, [(0, 18.86), (.10, 18.96), (.16, 19.04), (.16, 19.14), (-.06, 19.24)], closed=True, **DU)
    glockengeschoss(g)
    turmkrone(g)


def turmportal(g, w, m):
    """Stufenportal im Osten: Laubfries, zwei rote Säulen je Seite, Giebelsturz und gerundetes Dreieck im Bogenfeld"""
    y0, ys = .36, 2.80
    o = spitz(m, 4.40, y0, ys, 5.90, 16)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .04, S, **SAND)
        g.rect(w, m - 1.2, m + 1.2, y0, 2.95, .08, 'TuerBraun', ash=0, age=.5)
        u = spitz(m, 2.3, 3.5, 3.55, 4.9)
        s = u.ss()
        g.between(w, s, u.lo(s), u.hi(s), .08, GL, **NN)
        o.flach = True
        return o
    V = o.contour()
    g.sweep(S, V, [(0, 0), (-.16, -.10), (-.16, -.16), (-.52, -.36), (-.52, -.44), (-.66, -.44), (-.66, -.56), (-.96, -.72), (-1.02, -.92)], w=w, plane='v', **SAND)
    ring(g, w, o, .30, .03, 0, dict(ash=0, age=.62))
    B = [p for p in V if p[1] >= ys - 1e-6]
    innen = lambda e, d: [punkt(w, m + (p[0] - m) * (1 - e / 2.2), ys + (p[1] - ys) * (1 - e / 2.55), d) for p in B]
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for e, d, r in ((.10, -.06, .06), (.58, -.40, .09), (.80, -.62, .06), (.98, -.84, .05)):
            g.tube(S, innen(e, d), r, 6, **SAND)
        L = innen(.34, -.18)                                 # Laubfries als Reihe von Knollen
        l = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(L[:-1], L[1:])])])
        for j, t in enumerate(np.arange(.16, l[-1] - .1, .29)):
            c = [float(np.interp(t, l, [p[i] for p in L])) for i in range(3)]
            krabbe(g, (c[0], c[2]), c[1], .15 + .03 * (j % 2), S, age=.80)
            krabbe(g, (c[0] - .05, c[2] + .10 * (-1) ** j), c[1] + .10, .09, S, age=.70)
        g.grp = gr
    for q in (-1, 1):                                        # Säulen, Kapitelle, Sockelblöcke
        for e, d, r in ((.33, -.17, .15), (.80, -.47, .14)):
            c = w.xz(m + q * (2.2 - e), d)
            if lmlib.GROB:
                g.lathe(ROT, c, [(r, SW), (r, 2.4)], 5, ash=0, age=.3)
                continue
            g.lathe(S, c, [(r * 1.7, .86), (r * 1.7, .94), (r * 1.25, 1.0), (r * 1.45, 1.05), (r, 1.10)], 8, **SAND)
            g.lathe(ROT, c, [(r, 1.10), (r, 2.38)], 10, ash=0, age=.15)
            g.lathe(S, c, [(r, 2.36), (r * 1.25, 2.40), (r * 1.1, 2.48), (r * 1.7, 2.68), (r * 1.85, 2.70)], 8, **DU)
            block(g, w, m + q * (2.2 - e) - r * 1.8, m + q * (2.2 - e) + r * 1.8, 2.70, 2.82, d - r * 1.8, d + r * 1.8, S, **DU)
            block(g, w, m + q * (2.2 - e) - r * 1.8, m + q * (2.2 - e) + r * 1.8, UK, .87, d - r * 1.8, d + r * 1.8, S, **DU)
        if not lmlib.GROB:                                   # Löwe und Bär auf den Kapitellen, nur in Haltung und Größe
            gr, g.grp = g.grp, 'nah'
            n, t = np.array(w.n[0]), np.array(w.t[0])
            c = np.array(w.xz(m + q * 1.86, -.16))
            R = lambda a, y, d: (c[0] + t[0] * a * -q + n[0] * d, y, c[1] + t[1] * a * -q + n[1] * d)
            k = dict(ash=0, age=.88)
            g.tube(S, [R(-.10, 2.84, -.06), R(-.08, 3.02, -.04), R(0, 3.20, .02), R(.08, 3.32, .08), R(.14, 3.36, .16), R(.17, 3.33, .26)], [.13, .16, .13, .11, .10, .05], 7, **k)
            for a in (-.07, .09):
                g.tube(S, [R(a, 3.10, .08), R(a, 2.90, .20), R(a, 2.86, .30)], [.06, .045, .05], 5, **k)
            g.grp = gr
    d = -.92
    F = [(m - 1.24, 3.12), (m, 3.66), (m + 1.24, 3.12)]      # Giebelsturz
    u = Op(m, 2.24, y0, 2.90)
    giebelwand(g, w, F, y0, [u], d + .04, S, **HELL)
    g.sweep(S, [(u.a, y0), (u.a, u.y1), (u.b, u.y1), (u.b, y0)], [(0, d + .04), (0, d - .16)], w=w, plane='v', **HELL)
    g.sweep(S, F, [(.09, d - .06), (.09, d + .18), (-.02, d + .18), (-.05, d + .04)], w=w, plane='v', caps=True, ash=0, age=.55)
    i = spitz(m, 2.52, 3.0, 3.0, 5.16)
    s = i.ss()
    g.between(w, s, i.lo(s), i.hi(s), d - .06, GL, **NN)
    tuerblatt(g, w, m, 2.24, y0, 2.90, d - .14)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        for q in (-1, 1):                                    # Kreuz und Bogenreihe im Sturz
            for x in (.38, .82):
                bogenstab(g, w, m + q * x, 2.98 + (.20 if x < .5 else .06), .17, d + .05, .03, 5, 0, 180)
        block(g, w, m - .04, m + .04, 2.98, 3.44, d + .03, d + .09, S, **HELL)
        block(g, w, m - .14, m + .14, 3.20, 3.28, d + .03, d + .085, S, **HELL)
        y, r = 4.18, .62                                     # gerundetes Dreieck, darunter die beiden Zwickelbögen
        E_ = [(m + r * math.cos(a), y + r * math.sin(a)) for a in np.radians((90, 210, 330))]
        for a, b in zip(E_, E_[1:] + E_[:1]):
            M = ((a[0] + b[0]) / 2 - m, (a[1] + b[1]) / 2 - y)
            K = [(a[0] + (b[0] - a[0]) * f + M[0] * 1.7 * f * (1 - f) * 1.6, a[1] + (b[1] - a[1]) * f + M[1] * 1.7 * f * (1 - f) * 1.6) for f in np.linspace(0, 1, 7)]
            g.tube(S, [punkt(w, *p, d + .02) for p in K], .055, 5, **HELL)
        for q in (-1, 1):
            g.tube(S, [punkt(w, m + q * x, y_, d + .02) for x, y_ in ((1.2, 3.3), (.98, 3.72), (.74, 3.88), (.52, 3.90))], .05, 5, **HELL)
        g.grp = gr
    treppe(g, w, m, 5.2, y0, 2, t=.38, d=-.30, h=.17)
    g.dach('StufenSand', [punkt(w, x, y0 + .001, e) for x, e in ((m - 2.2, .0), (m + 2.2, .0), (m + 2.2, -1.1), (m - 2.2, -1.1))], ash=0, age=.4)
    o.y0 = y0 - .3
    return o


def tuerblatt(g, w, m, b, y0, y1, d, fluegel=2, k=None):
    """Holztür mit Eisenranken"""
    g.rect(w, m - b / 2 - .02, m + b / 2 + .02, y0 - .02, y1 + .02, d, 'TuerBraun', ash=0, age=.62)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.box(w, m - .035, m + .035, y0, y1, d, d + .06, 'TuerBraun', faces='flr', ash=0, age=.8)
    h = y1 - y0
    for q in (-1, 1):
        for f in (.14, .40, .66, .90):
            a = m + q * b / 2 - q * .03
            g.box(w, *sorted((a, a - q * b * .40)), y0 + h * f - .025, y0 + h * f + .025, d, d + .03, EI, faces='ftb', **NN)
            for v in (-1, 1):
                bogenstab(g, w, a - q * b * .24, y0 + h * f + v * .13, .13, d + .012, .018, 5, *((-90, 130) if (q * v) > 0 else (50, 270)), mat=EI)
        g.scheibe(w, m + q * .13, y0 + h * .42, [(.05, d + .02), (.03, d + .07), (0, d + .07)], 6, EI, **NN)
    g.grp = gr


def glockengeschoss(g):
    """zwei hohe Schallöffnungen je Seite in schräger Laibung, Uhrgiebel, abgesetzte Ecken, innen der helle Glockenstuhl"""
    h, e, f, r = TG, 4.20, 3.72, 3.88                        # Wandflucht, Ecken, Feldrand, Nut
    fern = lmlib.GROB > .2
    for i in range(4):
        n = [(0, 1), (1, 0), (0, -1), (-1, 0)][i]
        t = [(1, 0), (0, -1), (-1, 0), (0, 1)][i]
        X = lambda s, d: (TX + t[0] * s + n[0] * d, TZ + t[1] * s + n[1] * d)
        w = W_(X(-h, h), X(h, h))
        gl = 1.08
        O, I = [], []
        for q in (-1, 1):
            c = h + q * gl
            o = spitz(c, 1.96, 19.36, 28.40, 29.58, 12)
            u = Klee(c, 1.10, 20.27, 27.72, 28.55)
            if lmlib.FLACH:
                s = o.ss()
                g.between(w, s, o.lo(s), o.hi(s), .04, S, ash=0, age=.80)
                s = u.ss()
                g.between(w, s, u.lo(s), u.hi(s), .08, 'TuerDunkel', **NN)
                o.flach = True
                O.append(o)
                continue
            V = o.contour()
            g.sweep(S, V, [(0, 0), (-.06, -.10), (-.13, -.12), (-.31, -.64)] if not lmlib.GROB else [(0, 0), (-.31, -.64)], w=w, plane='v', ash=0, age=.62)
            ring(g, w, o, .20, .03, 0, dict(ash=0, age=.62))
            p = spitz(c, 1.40, 20.27, 28.36, 29.34)
            s = p.ss()
            giebelwand(g, w, list(zip(s, p.hi(s))), 20.10, [u], -.64, S, ash=0, age=.24)
            g.sweep(S, u.contour(), [(0, -.64), (0, -.92)], w=w, plane='v', **HELL)
            tafel(g, w, o.a - .02, o.b + .02, 19.30, .03, 20.27, -.64, .04, S, dict(ash=0, age=.78))
            if not lmlib.GROB:
                gr, g.grp = g.grp, 'nah'
                for y in np.linspace(21.35, 27.55, 6):
                    g.box(w, u.a, u.b, y - .035, y + .035, -.90, -.83, 'GlasStriesen', faces='ftb', **NN)
                g.grp = gr
            O.append(o)
            I.append(u)
        P = [(h - f, 29.30), (h, 35.38), (h + f, 29.30)]
        giebelwand(g, w, P, 19.10, O, 0, S, **AT)
        if I:                                                # dunkle Innenschale des Glockenraums
            v = W_(X(h - .95, -.95 + h), X(-h + .95, -.95 + h))
            g.panel(v, 0, v.L, 20.0, 29.2, [Klee(v.L / 2 + h - u.c, u.w, u.y0, u.y1, u.top) for u in I], 0, 'LadenBraun', ash=0, age=.95)
        # abgesetzte Ecke mit Nut
        Q = [X(f, h), X(f, e - .16), X(r, e - .16), X(r, e), X(e, e)]
        n2, t2 = [(0, 1), (1, 0), (0, -1), (-1, 0)][(i + 1) % 4], [(1, 0), (0, -1), (-1, 0), (0, 1)][(i + 1) % 4]
        Y = lambda s, d: (TX + t2[0] * s + n2[0] * d, TZ + t2[1] * s + n2[1] * d)
        Q += [Y(-r, e), Y(-r, e - .16), Y(-f, e - .16), Y(-f, h)]
        if fern:
            Q = [X(f, h), X(e, e), Y(-f, h)]
        mauer(g, Q, 29.15, y0=19.10, k=AT)
        if not fern:                                         # Schrägen am Fuß der Ecken
            sx, sz = n[0] + t[0], n[1] + t[1]
            R = lambda u, v, y: (TX + sx * u, y, TZ + sz * v)
            k = dict(ash=0, age=.80)
            fuge(g, S, [R(4.46, 3.7, 19.2), R(4.46, 4.46, 19.2), R(4.21, 4.21, 20.1), R(4.21, 3.7, 20.1)], (sx, .3, 0), **k)
            fuge(g, S, [R(3.7, 4.46, 19.2), R(4.46, 4.46, 19.2), R(4.21, 4.21, 20.1), R(3.7, 4.21, 20.1)], (0, .3, sz), **k)
            fuge(g, S, [R(4.46, 3.7, 19.2), R(4.21, 3.7, 20.1), R(4.15, 3.7, 19.2)], (0, 0, -sz), **k)
            fuge(g, S, [R(3.7, 4.46, 19.2), R(3.7, 4.21, 20.1), R(3.7, 4.15, 19.2)], (-sx, 0, 0), **k)
            Kc = [(TX + sx * x, TZ + sz * z) for x, z in ((f - .06, f - .06), (e, f - .06), (e, e), (f - .06, e))]
            g.sweep(S, Kc if sx * sz < 0 else Kc[::-1], [(0, 28.85), (.10, 28.98), (.14, 29.10), (.24, 29.16), (.24, 29.36), (0, 29.52)], closed=True, **DU)
        # Uhr und Giebelabdeckung
        turmuhr(g, w, h, 30.86)
        F = [(h - f - .42, 29.10), (h, 35.52), (h + f + .42, 29.10)]
        if lmlib.FLACH:
            g.sweep(S, F, [(.10, -.55), (.10, .22), (-.20, .20)], w=w, plane='v', **DU)
        else:
            g.sweep(S, F, [(.10, .02), (.12, .26), (.02, .27), (-.10, .16), (-.22, .10), (-.25, 0)], w=w, plane='v', caps=True, **DU)
            g.sweep(KU, F, [(.02, -.60), (.13, -.60), (.13, .29), (.06, .29)], w=w, plane='v', caps=True, **KH)
    if lmlib.FLACH:
        return
    b = 3.40                                                 # Boden, Decke, Glockenstuhl
    for y, k in ((20.0, 1), (29.2, -1)):
        g.poly('LadenBraun', [(x, y, z) for x, z in quadrat(TX, TZ, h - .94)], n=(0, k, 0), ash=0, age=.9)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    b, k = 2.35, dict(ash=0, age=0)
    Q = quadrat(TX, TZ, b)
    for i in range(4):
        p, q = Q[i], Q[(i + 1) % 4]
        o = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        for u in (p, o):
            g.tube('GranitHell', [(u[0], 20.0, u[1]), (u[0], 28.2, u[1])], .085, 4, **k)
        for y in (22.1, 25.0, 28.0):
            g.tube('GranitHell', [(p[0], y, p[1]), (q[0], y, q[1])], .075, 4, **k)
        for u, v in ((p, o), (o, q)):
            for y0, y1 in ((20.2, 22.1), (22.9, 25.0)):
                g.tube('GranitHell', [(u[0], y0, u[1]), (v[0], y1, v[1])], .05, 4, **k)
                g.tube('GranitHell', [(u[0], y1, u[1]), (v[0], y0, v[1])], .05, 4, **k)
    g.grp = gr


ZIFFERN = {'1': ['.10,.78 .26,1 .26,0'], '2': ['.02,.80 .12,.97 .30,1 .42,.84 .40,.62 .02,0 .46,0'], '3': ['.04,.90 .22,1 .40,.88 .38,.64 .18,.54 .40,.44 .44,.18 .24,0 .02,.10'], '4': ['.34,0 .34,1 .02,.30 .46,.30'],
           '5': ['.42,1 .10,1 .06,.58 .30,.62 .44,.40 .40,.12 .20,0 .02,.08'], '6': ['.38,.96 .14,.74 .03,.36 .10,.06 .28,0 .43,.16 .42,.40 .26,.52 .07,.40'], '7': ['.02,1 .45,1 .16,0'],
           '8': ['.23,.53 .06,.68 .08,.92 .23,1 .38,.92 .40,.68 .23,.53 .03,.34 .06,.08 .23,0 .40,.08 .43,.34 .23,.53'], '9': ['.40,.60 .20,.48 .04,.60 .04,.86 .20,1 .38,.92 .43,.64 .32,.22 .10,.02'], '0': ['.23,0 .05,.18 .03,.80 .23,1 .43,.80 .41,.18 .23,0']}


def turmuhr(g, w, s, y):
    """hellgraue Ringscheibe mit goldenen arabischen Ziffern und Zeigern, dunkle Nabe"""
    R, r = 1.23, .50
    if lmlib.FLACH:
        g.scheibe(w, s, y, [(1.46, .05), (R, .06)], 12, S, ash=0, age=.45)
        g.scheibe(w, s, y, [(R, .07), (r, .071)], 12, 'GranitHell', **NN)
        g.scheibe(w, s, y, [(r, .07), (0, .071)], 8, 'TuerDunkel', **NN)
        return
    g.scheibe(w, s, y, [(1.48, .0), (1.48, .03), (1.36, .05), (R + .02, -.02), (R, .012)], 28, S, ash=0, age=.55)
    g.scheibe(w, s, y, [(R + .01, .012), (r, .013)], 28, 'GranitHell', **NN)
    g.scheibe(w, s, y, [(r + .02, .013), (r, .08), (r - .08, .09), (r - .12, .02)], 20, KU, ash=0, age=.95)
    g.scheibe(w, s, y, [(r - .11, .02), (0, .021)], 16, 'TuerDunkel', **NN)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    N = w.n[0]

    def strich(p, q, b, d, b2=None):
        p, q = np.array(p), np.array(q)
        t = (q - p) / np.linalg.norm(q - p)
        o = np.array([-t[1], t[0]])
        g.poly('Gold', [punkt(w, s + v[0], y + v[1], d) for v in (p - o * b, q - o * (b2 or b), q + o * (b2 or b), p + o * b)], n=(N[0], 0, N[1]), ash=0, age=.1)
    for i in range(1, 13):
        a = math.radians(90 - 30 * i)
        z, h = str(i), .33
        b = .50 * h * 1.15
        for j, c in enumerate(z):
            o = np.array([.96 * R * .92 * math.cos(a), .93 * R * .92 * math.sin(a)]) + [(j - len(z) / 2) * b * (.86 if len(z) > 1 else 1), -h / 2]
            for zug in ZIFFERN[c]:
                P = [np.array([float(v) for v in p.split(',')]) * h * [1.05, 1] + o for p in zug.split()]
                for p, q in zip(P[:-1], P[1:]):
                    strich(p, q, .022, .03)
    for a, l, b in ((90 - 30 * 2.80, .72, .045), (90 - 6 * 48, 1.05, .035)):
        e = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        strich(-e * .28, e * l, b, .07 if l < 1 else .10, .012)
    g.grp = gr


def turmkrone(g):
    """vier Ecktürmchen, Trommel und achtseitiger Helm in Kupfer"""
    fern = lmlib.GROB > .2
    v = 2.92
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * v, TZ + z * v)
            Q = lambda a: quadrat(*c, a)
            waende(g, Q(1.18), 28.9, 33.90, mat=PA, **KD)
            waende(g, Q(1.20), 33.90, 34.62, mat=PA, ash=0, age=.52)
            if not fern:
                g.sweep(KU, Q(1.20), [(-.02, 33.74), (.07, 33.80), (.07, 33.88), (0, 33.95)], closed=True, ash=0, age=.45)
                for i, w in enumerate(seiten(Q(1.20))):
                    if (i == 0) == (z > 0) and i in (0, 2) or (i == 1) == (x > 0) and i in (1, 3):
                        for s in (.68, 1.52):
                            g.box(w, s - .27, s + .27, 34.20, 34.50, -.01, .02, 'TuerDunkel', faces='f', **NN)
            g.sweep(KU, Q(1.20), [(0, 34.52), (.12, 34.60), (.13, 34.68)], closed=True, ash=0, age=.35)
            dach_ring(g, KU, [(Q(1.33), 34.68), (Q(1.12), 35.12), (Q(.95), 35.90), ([c], 42.38)], **KH)
            if not lmlib.GROB:                               # Eckfuß über dem Kragstein
                e = (TX + x * 4.02, TZ + z * 4.02)
                dach_ring(g, KU, [(quadrat(*e, .40), 29.48), (quadrat(e[0] - x * .1, e[1] - z * .1, .16), 30.55), ([(e[0] - x * .16, e[1] - z * .16)], 30.6)], ash=0, age=.25)
    for i in range(4):                                       # Satteldächer hinter den Giebeln
        n, t = [(0, 1), (1, 0), (0, -1), (-1, 0)][i], [(1, 0), (0, -1), (-1, 0), (0, 1)][i]
        X = lambda s, y, d: (TX + t[0] * s + n[0] * d, y, TZ + t[1] * s + n[1] * d)
        for q in (-1, 1):
            g.dach(PA, [X(q * 3.70, 29.25, 3.90), X(0, 35.42, 3.90), X(0, 35.42, 3.0), X(q * 3.70, 29.25, 3.0)], **KD)
    a = acht(C, 3.34)
    waende(g, a, 31.0, 37.0, mat=PA, ash=0, age=.44)
    g.sweep(KU, a, [(0, 36.70), (.10, 36.85), (.27, 37.02), (.28, 37.12)], closed=True, ash=0, age=.35)
    dach_ring(g, KU, [(acht(C, 3.62), 37.12), (acht(C, 3.50), 37.80), (acht(C, 3.42), 38.75)], **KH)
    H = lambda y: 3.42 * (66.75 - y) / (66.75 - 38.75) * (1 + .10 * math.sin(math.pi * (y - 38.75) / 28.0))
    Y = [38.75, 45.5, 52.0, 58.5, 63.5, 66.6] if not fern else [38.75, 52.0, 66.6]
    dach_ring(g, 'KupferHerzJesu', [(acht(C, H(y) + (.015 if y < 40 else 0)), y) for y in Y], ash=1.0, age=.35)
    if not fern:
        g.lathe('KupferHerzJesu', C, [(.05, 66.45), (.17, 66.62), (.20, 66.78), (.10, 66.92), (.05, 67.0)], 8, ash=0, age=.2)
    g.tube('Gold', [(TX, 66.6, TZ), (TX, 69.7, TZ)], .035, 5, ash=0, age=.1)
    g.tube('Gold', [(TX - .55, 68.95, TZ), (TX + .55, 68.95, TZ)], .035, 5, ash=0, age=.1)


def suedkapelle(g):
    """fünfseitiger Anbau am Turmfuß mit Schieferzelt"""
    zt = TZ + TH
    P = [(7.87, zt), (7.87, 24.32), (9.47, 25.65), (11.27, 25.65), (12.87, 24.32), (12.87, zt)]
    ops = {}
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = W_(a, b)
        if 0 < i < 4:
            ops[i] = zwilling(g, w, w.L / 2, .86, .5, 2.35, 4.30, 5.15, n=1, unten=.32, quer=5)
    mauer(g, P, 6.0, ops, y0=UK, k=dict(ash=1.0, age=.40))
    fuss(g, *P)
    rinne(g, P, 6.12, .34, h=.62)
    Q = [(7.52, zt - .05), (7.52, 24.48), (9.35, 26.0), (11.39, 26.0), (13.22, 24.48), (13.22, zt - .05)]
    R = [(8.0, zt - .05), (8.0, 24.25), (9.53, 25.52), (11.21, 25.52), (12.74, 24.25), (12.74, zt - .05)]
    s = (TX, 10.75, zt + .42)
    for p, q, a, b in zip(Q[:-1], Q[1:], R[:-1], R[1:]):
        g.dach(T, [(p[0], 6.12, p[1]), (q[0], 6.12, q[1]), (b[0], 6.86, b[1]), (a[0], 6.86, a[1])], **TK)
        g.dach(T, [(a[0], 6.86, a[1]), (b[0], 6.86, b[1]), s], **TK)
    g.dach(T, [(8.0, 6.86, zt - .05), (12.74, 6.86, zt - .05), s], **TK)
    knauf(g, (s[0], s[2]), 10.45, 11.72, .26)


def treppentuermchen(g):
    """runder Treppenturm mit verschiefertem Vieleck darüber"""
    c, r = TT, TR_
    n = 14 if not lmlib.GROB else 8
    w = Wand(vieleck(c, r, 60, -190, n), glatt=True)
    s = lambda a: (60 - a) / 250 * w.L
    O = [schlitz(g, w, s(a), .28, y, y + 1.05) for a, y in ((-33, 1.95), (-84, 4.35))] if not lmlib.GROB else []
    g.panel(w, 0, w.L, UK, 6.95, O, 0, S, **A)
    if not lmlib.FLACH:
        g.sweep(S, w.teil(0, w.L), [(.24, UK), (.24, PH), (0, SW)], **SO)
        g.sweep(S, w.teil(0, w.L), [(0, 6.55), (.10, 6.68), (.22, 6.92), (.22, 7.0)], **DU)
    P = vieleck(c, r + .26, 67.5, -202.5, 6)
    for a, b in zip(P[:-1], P[1:]):
        v = W_(a, b)
        g.rect(v, 0, v.L, 6.98, 9.45, 0, T, ash=1.0, age=.30)
        if not lmlib.GROB:
            g.box(v, v.L / 2 - .09, v.L / 2 + .09, 8.05, 9.15, 0, .03, 'TuerDunkel', faces='f', **NN)
    g.sweep(T, P, [(0, 9.30), (.16, 9.40), (.19, 9.46)], **TD)
    Q, R = vieleck(c, r + .46, 67.5, -202.5, 6), vieleck(c, r + .10, 67.5, -202.5, 6)
    for p, q, a, b in zip(Q[:-1], Q[1:], R[:-1], R[1:]):
        g.dach(T, [(p[0], 9.46, p[1]), (q[0], 9.46, q[1]), (b[0], 9.95, b[1]), (a[0], 9.95, a[1])], **TK)
        g.dach(T, [(a[0], 9.95, a[1]), (b[0], 9.95, b[1]), (c[0], 11.75, c[1])], **TK)
    g.sweep(T, P, [(0, 6.98), (.10, 6.90), (.10, 6.98)], **TD)
    knauf(g, c, 11.45, 12.55, .22)


# ---------------------------------------------------------------- Südfront
def rosette(g, w, m, y):
    """Fensterrose: sieben große Pässe um eine Scheibe mit sieben kleinen Pässen und rundem Mittelfeld"""
    R = 1.86
    o = Op(m, 2 * R, y - R, y + R, 'oval', n=20)
    A7 = [math.radians(90 + 360 * i / 7) for i in range(7)]
    if lmlib.FLACH:
        g.scheibe(w, m, y, [(R, .05), (0, .051)], 12, S, **SAND)
        for a in A7:
            g.scheibe(w, m + 1.36 * math.cos(a), y + 1.36 * math.sin(a), [(.44, .08), (0, .081)], 6, GH, **NN)
        g.scheibe(w, m, y, [(.62, .08), (0, .081)], 8, GH, **NN)
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(.20, 0), (.18, .05), (.06, .04), (0, -.10), (0, -.22)], w=w, plane='v', closed=True, **SAND)
    d = -.20
    P = [Op(m + 1.36 * math.cos(a), .88, y + 1.36 * math.sin(a) - .44, y + 1.36 * math.sin(a) + .44, 'oval', n=12) for a in A7]
    if not lmlib.GROB:
        P += [Op(m + .64 * math.cos(a + math.pi / 7), .32, y + .64 * math.sin(a + math.pi / 7) - .16, y + .64 * math.sin(a + math.pi / 7) + .16, 'oval', n=8) for a in A7]
    P.append(Op(m, .92, y - .46, y + .46, 'oval', n=16))
    s = o.ss()
    B = sorted({round(float(q), 5) for q in list(s) + [e for p in P for e in (p.a, p.b)]})
    for u, v in zip(B[:-1], B[1:]):
        if v - u < 1e-4:
            continue
        D = sorted((p for p in P if p.a <= u + 1e-4 and p.b >= v - 1e-4), key=lambda p: float(p.lo(np.array([(u + v) / 2]))[0]))
        q = np.array(sorted({u, v} | {float(t) for p in D for t in p.ss() if u + 1e-4 < t < v - 1e-4}))
        unten = o.lo(q)
        for p in D:
            t = p.ss()
            g.between(w, q, unten, np.maximum(np.interp(q, t, p.lo(t)), unten), d, S, **SAND)
            unten = np.interp(q, t, p.hi(t))
        g.between(w, q, unten, np.maximum(o.hi(q), unten), d, S, **SAND)
    for p in P:
        g.sweep(S, p.contour(), [(0, d), (0, d - .16)], w=w, plane='v', closed=True, **HELL)
        scheibchen(g, w, p, d - .15, GH)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        k = dict(ash=0, age=.36)
        for a in A7:
            f = math.degrees(a)
            reif(g, w, m + 1.36 * math.cos(a), y + 1.36 * math.sin(a), .53, d + .02, .055, S, 12, f - 128, f + 128, 5, **k)
        reif(g, w, m, y, .92, d + .02, .07, S, 24, seg=5, **k)
        reif(g, w, m, y, .50, d + .01, .04, S, 18, seg=5, **k)
        g.grp = gr
    return o


def suedfront(g):
    x0, x1 = -5.40, TX - TH + .02
    w = W_((x0, ZF), (x1, ZF))
    X = lambda x: x - x0
    m, gy, st = X(GX), 25.10, 1.52
    O = []
    n = spitz(m, 4.80, 8.97, 13.35, 16.42, 16)
    v = W_((x0, ZF - .32), (x1, ZF - .32)) if not lmlib.FLACH else w
    B = [Klee(m + (i - 2) * .74, .52, 9.55, 10.74, 11.40) for i in range(5)]
    if not lmlib.FLACH:
        g.sweep(S, n.contour(), [(0, 0), (-.04, .05), (-.12, .05), (-.16, -.03), (-.20, -.12), (-.22, -.32)] if not lmlib.GROB else [(0, 0), (-.22, -.32)], w=w, plane='v', ash=0, age=.62)
        ring(g, w, n, .30, .02, 0, dict(ash=0, age=.66))
        i = spitz(m, 4.44, 8.97, 13.35, 16.20, 16)
        s = i.ss()
        r = rosette(g, v, m, 13.55)
        for b in B:
            nische(g, v, b, .20, 0, SAND, dict(ash=0, age=.30))
        giebelwand(g, v, list(zip(s, i.hi(s))), 8.97, [r] + B, 0, S, ash=1.0, age=.34)
        for j in range(4 if not lmlib.GROB else 0):
            c = v.xz(m + (j - 1.5) * .74, .02)
            saeule(g, c, 9.58, 10.86, .10, SAND, 8)
        g.rect(v, m + .74 - .05, m + .74 + .05, 9.75, 10.55, -.19, 'TuerDunkel', **NN)
        tafel(g, w, m - 2.42, m + 2.42, 8.80, .46, 9.52, -.32, .05, S, DU)
        O.append(n)
    else:
        rosette(g, w, m, 13.55)
        for b in B:
            s = b.ss()
            g.between(w, s, b.lo(s), b.hi(s), .05, S, **DU)
    # Blendgruppe im Giebel
    a = X(1.0)
    G = [Klee(a - .98, .72, 17.70, 20.20, 20.95), Klee(a, .84, 17.70, 21.25, 22.08), Klee(a + .98, .72, 17.70, 20.20, 20.95)]
    for b in G:
        if lmlib.FLACH:
            s = b.ss()
            g.between(w, s, b.lo(s), b.hi(s), .05, S, **DU)
        else:
            nische(g, w, b, .30, 0, SAND)
            ring(g, w, b, .20, .03, 0, SAND)
    if not lmlib.FLACH:
        O += G
        g.rect(w, a - .09, a + .09, 18.9, 20.95, -.29, GL, **NN)
        tafel(g, w, a - 1.42, a + 1.42, 17.22, .16, 17.72, -.30, .06, S, DU)
        if not lmlib.GROB:
            for q in (-1, 1):
                saeule(g, w.xz(a + q * .52, .03), 17.55, 20.34, .10, SAND, 8)
    giebelwand(g, w, [(0, 13.08), (.44, 13.94), (.441, gy - st * (m - .441)), (m, gy), (w.L, gy - st * (w.L - m))], UK, O, 0, S, **AT)
    F = [(-.02, gy - st * m - .02), (m, gy + .02), (w.L + .02, gy - st * (w.L - m) - .02)]
    fallkante(g, w, F, vor=.10, hinten=.60, mat=S, k=DU)
    kreuzblume_(g, w.xz(m, -.26), 24.95, 26.0)
    fussstein(g, w, .16, .74, 14.72, 15.62, 16.20, .20, .75)
    tier(g, w, .10, 16.1)
    # Rückseite des Giebels über dem Dach
    r = W_((x1, ZF - .60), (x0, ZF - .60))
    q = np.array([0, r.L - m, r.L - .47])
    y = np.array([gy - st * (w.L - m), gy, gy - st * (m - .47)])
    g.between(r, q, y - 1.9, y, 0, S, **AT)
    # Vorlage unter dem Rosenfeld und Band
    for a, b, d, y in ((X(-4.40), X(-1.36), .30, 7.45), (X(-1.36), X(3.28), .46, 8.80), (X(3.28), w.L, .30, 7.45)):
        if lmlib.FLACH:
            continue
        g.box(w, a, b, UK, y, 0, d, S, faces='flr', **A)
        if d < .4:
            tafel(g, w, a, b, y, d + .08, y + .26, -.01, .05, S, DU)
        else:
            for q, e in ((a, -1), (b, 1)):                   # dunkle Kanten der Vorlage
                g.box(w, *sorted((q - e * .20, q + e * .03)), 7.45, y, d, d + .05, S, faces='flrt', **DU)
            g.box(w, a - .04, b + .04, y - .10, y, d, d + .08, S, faces='flrb', **DU)
            for u0, u1 in ((a - .04, m - 2.41), (m + 2.41, b + .04)):
                tafel(g, w, u0, u1, y, d + .08, y + .45, 0, .05, S, DU)
    fuss(g, w.xz(X(-4.40), .30), w.xz(X(-1.36), .30))
    fuss(g, w.xz(X(3.28), .30), w.xz(w.L, .30))
    streb(g, w, .60, .80, [(7.60, 1.26), (11.08, .86, 8.80), (13.18, .46, 12.24)], 14.60, k=AT, platte=(S, DU), aus=.05)
    v = W_((GX - SC + .02, ZF - 1.30), (GX - SC + .02, ZF - .01))   # Vorlage nach Westen, an die der Strebebogen stößt
    p = GX - SC + .02 - x0
    k = [(0, 0), (0, 1), (v.L, 1), (v.L, 0)]
    g.sweep(S, [(a, b * p) for a, b in k], [(0, UK), (0, 13.10)], w=v, **AT)
    prisma(g, v, v.L / 2, v.L / 2, p, 13.10, v.L / 2, .26, 13.95, S, **AT)
    tafel(g, v, -.06, v.L, 13.0, p + .06, 13.95, .26, .06, S, DU)
    g.sweep(S, [(a, b * .26) for a, b in k], [(0, 13.95), (0, 15.2)], w=v, **AT)
    v = W_((-4.93, ZF - .012), (-5.21, ZF - .012))           # Rückseite des Strebenkopfes neben der Giebelkante
    g.rect(v, 0, v.L, 12.9, 14.72, 0, S, **AT)
    hauptportal(g)


def kreuzblume_(g, c, y0, y1):
    k = dict(ash=0, age=.95)
    kreuzblume(g, c, y0, y1 - y0, .34, S, **k)


def tier(g, w, s, y):
    """kauerndes Steintier auf dem Giebelfuß, nur als Umriss"""
    if lmlib.GROB:
        return
    P = lambda a, h, d=-.2: punkt(w, s + a, y + h, d)
    k = dict(ash=0, age=.98)
    gr, g.grp = g.grp, 'nah'
    g.tube(S, [P(.25, -.1), P(.20, .25), P(.06, .55), P(-.10, .78), P(-.30, .84), P(-.46, .76)], [.18, .20, .16, .13, .15, .07], 7, **k)
    g.tube(S, [P(-.02, .35), P(-.16, .16), P(-.20, -.05)], [.10, .07, .08], 5, **k)
    g.grp = gr


def hauptportal(g):
    """Vorhalle mit Wimperg: zwei Türen am Mittelpfosten, davor die Christusfigur auf roter Säule"""
    za, h, y0 = 22.14, 2.32, .34
    w = W_((GX + .02 - h, za), (GX + .02 + h, za))
    m, yg, st = w.L / 2, 9.36, 1.52
    P = [(0, yg - st * h), (m, yg), (w.L, yg - st * h)]
    o = spitz(m, 3.70, y0, 3.05, 6.35, 16)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .05, S, **HELL)
        for q in (-1, 1):
            g.rect(w, *sorted((m + q * .30, m + q * 1.45)), y0, 2.95, .09, 'TuerBraun', ash=0, age=.5)
        giebelwand(g, w, P, UK, (), 0, S, **AH)
    else:
        g.sweep(S, o.contour(), [(0, 0), (-.10, -.05), (-.14, -.16), (-.30, -.22), (-.34, -.42), (-.42, -.46), (-.44, -.80)] if not lmlib.GROB else [(0, 0), (-.44, -.80)], w=w, plane='v', **HELL)
        ring(g, w, o, .28, .03, 0, SAND)
        o.y0 = UK + .05
        giebelwand(g, w, P, UK, [o], 0, S, ash=1.0, age=.28)
        if not lmlib.GROB:                                   # Rankenkreis im Giebel
            g.scheibe(w, m, 7.42, [(.40, 0), (.40, .05), (.30, .06), (.28, -.03), (0, -.031)], 14, S, **HELL)
            for i in range(6):
                a = math.radians(60 * i)
                krabbe(g, w.xz(m + .16 * math.cos(a), .0), 7.42 + .16 * math.sin(a), .08, S, age=.3)
        t = W_(w.xz(m - 1.6, -.80), w.xz(m + 1.6, -.80))
        c = t.L / 2
        D = [Klee(c + q * .72, 1.02, y0, 2.62, 3.42) for q in (-1, 1)]
        i = spitz(c, 2.90, y0, 3.05, 5.98, 12)
        s = i.ss()
        for d in D:
            g.sweep(S, d.contour(), [(.08, .0), (0, -.06), (0, -.26)], w=t, plane='v', **HELL)
            tuerblatt(g, t, d.c, 1.02, y0, 2.60, -.24)
            g.rect(t, d.a, d.b, 2.58, 3.45, -.20, S, **SAND)
        giebelwand(g, t, list(zip(s, i.hi(s))), y0, D, 0, S, ash=0, age=.10)
        g.lathe(S, t.xz(c, .16), [(.27, y0), (.27, .62), (.18, .72)], 8, **HELL)
        g.lathe(ROT, t.xz(c, .16), [(.15, .72), (.15, 1.62)], 10, ash=0, age=.12)
        g.lathe(S, t.xz(c, .16), [(.15, 1.60), (.17, 1.66), (.30, 2.02), (.36, 2.06), (.38, 2.16), (0, 2.16)], 8, **HELL)
        figur(g, t.xz(c, .18), 2.16, 1.62)
        g.dach('StufenSand', [punkt(w, x, y0, d) for x, d in ((m - 1.9, 0), (m + 1.9, 0), (m + 1.9, -1.1), (m - 1.9, -1.1))], ash=0, age=.4)
    treppe(g, w, m, 4.3, y0, 2, t=.36, d=0, h=.16)
    d0 = za - ZF - .46
    for q, x in ((1, GX + .02 + h), (-1, GX + .02 - h)):
        e = W_((x, za), (x, ZF + .40)) if q > 0 else W_((x, ZF + .40), (x, za))
        g.rect(e, 0, e.L, UK, yg - st * h + .02, 0, S, ash=1.0, age=.34)
        g.dach(T, [(GX + .02 + q * (h + .28), yg - st * (h + .28) + .02, za - .18), (GX + .02, yg + .02, za - .18), (GX + .02, yg + .02, ZF - .02), (GX + .02 + q * (h + .28), yg - st * (h + .28) + .02, ZF - .02)], **TK)
        fuss(g, *([(x, za), (x, ZF + .4)] if q > 0 else [(x, ZF + .4), (x, za)]))
    for q in (-1, 1):
        fuss(g, *([w.xz(0), w.xz(m - 1.86)] if q < 0 else [w.xz(m + 1.86), w.xz(w.L)]))
    F = [(-.34, yg - st * (h + .34)), (m, yg), (w.L + .34, yg - st * (h + .34))]
    g.sweep(S, F, [(.02, -.24), (.14, -.24), (.14, .16), (.02, .18), (-.12, .10), (-.16, 0)] if not lmlib.GROB else [(.14, -.24), (.14, .16), (-.14, .14)], w=w, plane='v', caps=True, **DU)
    c = w.xz(m, -.06)                                        # helle, erneuerte Kreuzblume
    if lmlib.FLACH:
        g.lathe(S, c, [(.16, yg), (.10, 10.9)], 4, **HELL)
    else:
        g.lathe(S, c, [(.20, yg - .1), (.18, 9.95), (.26, 10.0), (.26, 10.1), (.14, 10.2), (.13, 10.42)], 8, **HELL)
        kreuzblume(g, c, 10.25, .72, .30, S, ash=0, age=.2)


def figur(g, c, y, h):
    """stehende Gewandfigur mit verschränkten Armen als einfacher Stellvertreter, blickt nach Süden"""
    k = dict(ash=0, age=.46)
    L = [(.27, 0), (.25, .12), (.22, .38), (.235, .55), (.25, .70), (.23, .78), (.10, .835), (.075, .86)]
    if lmlib.GROB:
        g.lathe(S, c, [(.24, y), (.24, y + h * .78), (.08, y + h)], 5, **k)
        return
    gr, g.grp = g.grp, 'nah'
    g.lathe(S, c, [(r, y + t * h) for r, t in L], 12, sq=(1.0, .78), **k)
    kugel(g, (c[0], c[1] + .02), y + h * .925, .115, S, 10, **k)
    g.lathe(S, (c[0], c[1] - .03), [(.13, y + h * .80), (.135, y + h * .92), (.09, y + h * .995), (0, y + h)], 8, **k)
    for q in (-1, 1):
        g.tube(S, [(c[0] + q * .22, y + h * .77, c[1]), (c[0] + q * .27, y + h * .62, c[1] + .06), (c[0] + q * .10, y + h * .66, c[1] + .21), (c[0] - q * .04, y + h * .72, c[1] + .20)], [.08, .075, .06, .045], 6, **k)
    for a in range(5):                                       # Gewandfalten
        t = math.radians(50 + 20 * a)
        g.tube(S, [(c[0] + r * math.cos(t), y + h * f, c[1] + r * .8 * math.sin(t)) for r, f in ((.255, .02), (.235, .28), (.215, .5))], [.035, .028, .012], 4, **k)
    g.grp = gr


def westanbau(g):
    """Stirnwand des westlichen Seitenschiffs mit Nebenportal, darüber der frei gespannte Strebebogen"""
    x0, x1 = GX - SA, -5.38
    w = W_((x0, ZF - .02), (x1, ZF - .02))
    X = lambda x: x - x0
    O = []
    m = X(-6.85)
    o = spitz(m, 1.86, .34, 2.95, 4.55, 12)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .04, S, **SAND)
        g.rect(w, m - .66, m + .66, .34, 2.95, .08, 'TuerBraun', ash=0, age=.5)
        o.flach = True
    else:
        g.sweep(S, o.contour(), [(0, 0), (-.08, -.04), (-.12, -.14), (-.26, -.20), (-.28, -.42)], w=w, plane='v', **SAND)
        ring(g, w, o, .26, .03, 0, dict(ash=0, age=.62))
        g.rect(w, m - .67, m + .67, 2.93, 4.4, -.38, S, **HELL)
        tuerblatt(g, w, m, 1.34, .34, 2.95, -.40)
        g.dach('StufenSand', [punkt(w, a, .34, d) for a, d in ((m - .94, 0), (m + .94, 0), (m + .94, -.5), (m - .94, -.5))], ash=0, age=.4)
        if not lmlib.GROB:
            reif(g, w, m, 3.42, .17, -.36, .035, S, 10, seg=4, **SAND)
            for q in (-1, 1):
                reif(g, w, m + q * .26, 3.30, .12, -.36, .03, S, 8, seg=4, **SAND)
        o.y0 = .05
    O.append(o)
    O += zwilling(g, w, m, .40, .18, 5.02, 5.52, 5.95, unten=.16, quer=3)
    P = [(0, 7.75), (w.L, 10.30)]
    giebelwand(g, w, P, UK, O, 0, S, **A)
    fallkante(g, w, [(-.1, 7.70), (w.L, 10.32)], vor=.08, hinten=.45, mat=S, k=DU)
    treppe(g, w, m, 2.5, .34, 2, t=.34, d=0, h=.16)
    for a, b in ((0, m - .95), (m + .95, w.L)):
        fuss(g, w.xz(a), w.xz(b))
    v = W_((x1, ZF - .47), (x0, ZF - .47))                   # Rückseite über dem Dach
    g.between(v, np.array([0, v.L]), np.array([8.9, 6.6]), np.array([10.32, 7.75]), 0, S, **A)


# ---------------------------------------------------------------- Langhaus
def langhaus(g):
    for q in (-1, 1):
        s_ = Seite(q)
        # Hochschiffwand mit Dreifenstern
        zs = ZF - .62 if q < 0 else TZ - TH + .05
        w, z_ = s_.wand(SC, ZC, zs)
        O = []
        for c in (JO if q < 0 else JO[:3]) + (-6.45, -12.25):
            O += zwilling(g, w, z_(c), .76, .20, 10.36, 12.20, 12.95, GH, .30, 0, SAND, .28, 4, 3, .92)
        O += zwilling(g, w, z_(-16.50), .94, .30, 10.40, 12.95, 13.88, GH, .34, 0, SAND, .28, 5, 1)
        g.panel(w, 0, w.L, 6.9, 14.6, O, 0, S, **AH)
        rinne(g, [w.xz(0), w.xz(w.L)], YT, .44)
        for z in PZ[:4] + (-9.22, -14.93):
            if q > 0 and z > 13:
                continue
            tief_ = z in (-9.22, -14.93)
            streb(g, w, z_(z), .72, [(12.42, .52)], 14.20, 10.6 if tief_ else 9.2, dict(ash=1.0, age=.40), sockel=False)
        # Seitenschiff
        zs = ZF if q < 0 else TZ - TH + .05
        w, z_ = s_.wand(SA, QS - .02, zs)
        O = []
        for c in (JO if q < 0 else (-.55, 5.33, 10.30)):
            O += zwilling(g, w, z_(c), .72, .20, 2.98, 5.05, 5.74, unten=.30)
        g.panel(w, 0, w.L, UK, 6.75, O, 0, S, **A)
        fuss(g, w.xz(0), w.xz(w.L))
        rinne(g, [w.xz(0), w.xz(w.L)], 7.10, .36, h=.45)
        for i, z in enumerate(PZ):
            if q > 0 and i > 2:
                continue
            strebepfeiler(g, s_, w if i else None, z_(z), z)
        strebepfeiler(g, s_, None, 0, -14.94)
        for z in (2.42 + .72, 8.25 - .72):
            rohr(g, w, z_(z), .2, 6.9)


def strebepfeiler(g, s_, w, s, z):
    """Pfeiler vor dem Seitenschiff, über dem Dach frei stehend mit Giebelkappe und Strebebogen zum Hochschiff"""
    vorn = z > 19                                            # der südlichste steht bündig in der Schauseite
    b, u0, u1, y = (.94, 9.50, 10.66, .50) if vorn else (.96, 9.92, 11.05, 0)
    k = dict(ash=1.0, age=.58)
    if w:
        streb(g, w, s, b, [(6.80, 1.12)], 8.22, k=A, ende=u1 - SA - .01)
    x0, x1 = s_.x(u0), s_.x(u1)
    yg, c = 11.45 + y * .8, b / 2 - .012
    H = lambda v: kappenmitte(v, b / 2 + .09, 10.28 + y, yg, .08)
    waende(g, quadrat((x0 + x1) / 2, z, abs(x1 - x0) / 2, c), 6.9, H(c), **k)
    for x, e in ((x1, s_.q), (x0, -s_.q)):
        g.poly(S, [(x, H(c), z - c), (x, H(c), z + c), (x, H(0), z)], n=(e, 0, 0), **k)
    m = (S, DU) if vorn else (T, TD)
    kappe(g, (x0 - s_.q * .08, z), (x1 + s_.q * .08, z), b / 2 + .09, 10.28 + y, yg, .08, *m)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.tube(m[0], [(x0 - s_.q * .10, yg + .02, z), (x1 + s_.q * .10, yg + .02, z)], .06, 6, **m[1])
        for x, e in ((x0 - s_.q * .10, -s_.q), (x1 + s_.q * .10, s_.q)):
            fuge(g, m[0], [(x, yg + .02 + .06 * math.sin(i * math.pi / 3), z + .06 * math.cos(i * math.pi / 3)) for i in range(6)], (e, 0, 0), **m[1])
        g.grp = gr
    # Strebebogen: Oberkante steigt von 10,2 auf 12,9, Unterseite im Viertelkreis
    if lmlib.FLACH:
        U = [(9.30, 8.45), (7.75, 10.55), (SC + .02, 11.5)]
    elif lmlib.GROB:
        U = [(u0 + .05, 7.35), (9.16, 8.72), (7.75, 10.55), (SC + .02, 11.5)]
    else:
        U = [(u0 + .05, 7.35), (9.45, 8.12), (9.16, 8.72), (8.75, 9.48), (8.30, 10.06), (7.39, 10.76), (6.38, 11.25), (SC + .02, 11.5)]
    O = [(SC + .02, 12.92), (u0 + .05, 10.10)]
    h = .30
    m = z + (.15 if vorn else 0)
    for e in (-1, 1):                                        # Zwickelflächen als Streifen zwischen Unter- und Oberkante
        for (u, y0), (v, y1) in zip(U[:-1], U[1:]):
            o = lambda a: O[1][1] + (O[0][1] - O[1][1]) * (O[1][0] - a) / (O[1][0] - O[0][0])
            g.poly(S, [(s_.x(u), y0, m + e * h), (s_.x(v), y1, m + e * h), (s_.x(v), o(v), m + e * h), (s_.x(u), o(u), m + e * h)], n=(0, 0, e), **k)
    for (u, y0), (v, y1) in zip(U[:-1], U[1:]):
        fuge(g, S, [(s_.x(u), y0, m - h), (s_.x(v), y1, m - h), (s_.x(v), y1, m + h), (s_.x(u), y0, m + h)], (0, -1, 0), **SAND)
    (u, y0), (v, y1) = O
    D = [(s_.x(u), y0 + .05, m - h - .05), (s_.x(v), y1 + .05, m - h - .05), (s_.x(v), y1 + .05, m + h + .05), (s_.x(u), y0 + .05, m + h + .05)]
    g.dach(S, D, **DU)
    if not lmlib.GROB:
        for e, (p, q) in ((-1, (D[0], D[1])), (1, (D[3], D[2]))):
            fuge(g, S, [p, q, (q[0], q[1] - .10, q[2]), (p[0], p[1] - .10, p[2])], (0, 0, e), **DU)
            fuge(g, S, [(p[0], p[1] - .10, p[2]), (q[0], q[1] - .10, q[2]), (q[0], q[1] - .10, q[2] - e * .06), (p[0], p[1] - .10, p[2] - e * .06)], (0, -1, 0), **DU)


def querkapellen(g):
    """je Seite zwei Kapellen mit Giebeln nach außen, Maßwerkfenstern und Eckstreben"""
    for q in (-1, 1):
        s_ = Seite(q)
        w, z_ = s_.wand(SQ, QN, QS)
        yg, st, yf = 11.87, 1.39, 7.32
        M, m, e = sorted(z_(z) for z in QM), z_(QT), (yg - yf) / st
        O = []
        for c in M:
            O.append(masswerk_(g, w, c, 2.12, 1.76, 3.25, 6.10, 7.98, [(-.50, .70, 6.12, 7.02), (.50, .70, 6.12, 7.02)], 2.88, kreis=(7.24, .37)))
            O.append(schlitz(g, w, c, .20, 9.25, 10.22, .22))
        yt = yg - st * abs(m - M[0]), yg - st * abs(m - M[1])
        t = sum(yt) / 2
        giebelwand(g, w, [(0, yf), (M[0] - e, yf), (M[0], yg), (m, t), (M[1], yg), (M[1] + e, yf), (w.L, yf)], UK, O, 0, S, **AT)
        for F in ([(M[0] - e - .02, yf - .03), (M[0], yg), (m, t)], [(m, t), (M[1], yg), (M[1] + e + .02, yf - .03)]):
            fallkante(g, w, F, vor=.10, hinten=.50)
        for c in M:
            giebelkreuz(g, w, c, yg + .05, 13.34)
        fuss(g, w.xz(0), w.xz(w.L))
        for x in (.62, m, w.L - .62):
            streb(g, w, x, .68, [(3.30, .86), (5.08, .55, 4.18)], 6.42)
        block(g, w, m - .58, m + .58, 7.12, 7.42, -.05, .56, S, **DU)   # Wasserkasten zwischen den Giebeln
        block(g, w, m - .42, m + .42, 6.86, 7.12, -.05, .40, S, **DU)
        if not lmlib.GROB:
            block(g, w, m - .25, m + .25, 7.42, t + .15, -.05, .16, S, **DU)
        rohr(g, w, z_(QT - .48), .2, 7.2, .12)
        for nord, z in ((True, QN), (False, QS)):
            u0 = SA - 1.0 if nord else SA - .05
            v, u_ = s_.quer(u0, SQ, z, nord)
            O = []
            if nord and q > 0:
                O.append(vorhallentuer(g, v, u_(13.10 - GX)))
            g.panel(v, 0, v.L, UK, 7.2, O, 0, S, **A)
            if nord and q > 0:
                fuss(g, v.xz(0), v.xz(u_(15.0 - GX)))
            else:
                fuss(g, v.xz(0), v.xz(v.L))
            v2, u2 = s_.quer(SC, SQ - .85, z, nord)
            g.rect(v2, *sorted((u2(SC), u2(u0))), 6.9, 7.2, 0, S, **A)
            rinne(g, [v2.xz(0), v2.xz(v2.L)], 7.42, .34, h=.50)
            if nord and q > 0:                               # über dem Dach der Vorhalle
                streb(g, v, u_(SQ - .62), .68, [(5.08, .55)], 6.42, y0=4.05, sockel=False)
            else:
                streb(g, v, u_(SQ - .62), .68, [(3.30, .84), (5.08, .55, 4.18)], 6.42)
            fussstein(g, v, u_(SQ - .41), .86, 6.85, 7.34, 8.20, .24, .60)


def schwelle(g, w, a, b, y, tief, vor=.02):
    """Türschwelle in der Laibung, schließt den Boden bis unter das Türblatt"""
    if not lmlib.FLACH:
        fuge(g, 'StufenSand', [punkt(w, a, y, vor), punkt(w, b, y, vor), punkt(w, b, y, -tief), punkt(w, a, y, -tief)], (0, 1, 0), ash=0, age=.5)


def vorhallentuer(g, w, m):
    """dunkle Tür von der nordöstlichen Vorhalle in die Kapelle"""
    o = spitz(m, 1.30, .13, 2.50, 3.05)
    if lmlib.FLACH:
        o.flach = True
        return o
    g.sweep(S, o.contour(), [(0, 0), (-.06, -.10), (-.06, -.30)], w=w, plane='v', **SAND)
    g.rect(w, o.a, o.b, 2.48, 3.05, -.26, S, **HELL)
    tuerblatt(g, w, m, 1.20, .13, 2.50, -.28)
    schwelle(g, w, o.a, o.b, .131, .32)
    o.y0 = .10
    return o


def eckkapellen(g):
    """vieleckige Kapellen zwischen Querkapellen und Chor mit steilem Schieferzelt"""
    for q in (-1, 1):
        s_ = Seite(q)
        K = [(9.96, QN + .02), (9.96, -18.07), (7.30, -19.70), (SC, -20.71)]
        P = [(s_.x(u), z) for u, z in K]
        if q < 0:
            P = P[::-1]
        i = 1
        ops = {}
        a, b = P[i], P[i + 1]
        w = W_(a, b)
        ops[i] = [masswerk_(g, w, 1.30 if q > 0 else w.L - 1.30, .92, .72, 3.30, 5.72, 6.62, [(0, .66, 5.66, 6.42)], 2.95)]
        mauer(g, P, 6.95, ops, k=A)
        fuss(g, *P)
        rinne(g, P, 7.30, .34, h=.50)
        j = 1 if q > 0 else 2                                # Strebe an der Ecke
        c = P[j]
        d = np.array([.80 * q, -.60])
        t = np.array([-d[1], d[0]]) * -1
        h = .37
        e = (c[0] - d[0] * .22, c[1] - d[1] * .22)
        v = W_((e[0] - t[0] * h, e[1] - t[1] * h), (e[0] + t[0] * h, e[1] + t[1] * h))
        if v.n[0] @ d < 0:
            v = W_((e[0] + t[0] * h, e[1] + t[1] * h), (e[0] - t[0] * h, e[1] - t[1] * h))
        streb(g, v, h, 2 * h, [(3.62, 1.02), (5.50, .64, 4.42)], 6.66)
        rohr(g, W_(P[j - 1], P[j]), (W_(P[j - 1], P[j]).L - .75) if q > 0 else .75, .2, 7.3)
        knauf(g, (s_.x(KP[0]), KP[1]), 11.70, 13.50, .28)


# ---------------------------------------------------------------- Chor
def chorring(R, y=None):
    return [(GX + R * math.sin(math.radians(a)), ZC - R * math.cos(math.radians(a))) for a in (90, 54, 18, -18, -54, -90)]


def chor(g):
    P = chorring(SC)
    ops = {}
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        w = W_(a, b)
        ops[i] = [masswerk_(g, w, w.L / 2, 1.84, 1.38, 5.95, 11.58, 13.98, [(0, 1.12, 11.40, 12.36)], 5.20, tief=.30, glas=GH, kreis=(12.86, .45), quer=9)]
    mauer(g, P, 14.6, ops, k=dict(ash=1.0, age=.42))
    fuss(g, *P)
    rinne(g, P, YT, .44)
    for a in (54, 18, -18, -54):
        t = math.radians(a)
        d, e = (math.sin(t), -math.cos(t)), (math.cos(t), math.sin(t))
        c = (GX + d[0] * (SC - .22), ZC + d[1] * (SC - .22))
        h = .56
        v = W_((c[0] + e[0] * h, c[1] + e[1] * h), (c[0] - e[0] * h, c[1] - e[1] * h))
        if v.n[0] @ np.array(d) < 0:
            v = W_((c[0] - e[0] * h, c[1] - e[1] * h), (c[0] + e[0] * h, c[1] + e[1] * h))
        k = dict(ash=1.0, age=.55)
        g.sweep(S, [(0, 0), (0, 1.74), (2 * h, 1.74), (2 * h, 0)], [(0, UK), (0, 8.05)], w=v, **k)
        if not lmlib.FLACH:
            g.sweep(S, [(0, 0), (0, 1.74), (2 * h, 1.74), (2 * h, 0)], [(.22, UK), (.22, PH), (0, SW)], w=v, **SO)
        prisma(g, v, h, h, 1.74, 8.05, h, 1.36, 8.72, S, **k)
        tafel(g, v, -.07, 2 * h + .07, 7.88, 1.84, 8.72, 1.36, .06)
        yg = 11.55                                           # zweite Stufe endet in einer kleinen Giebelkappe
        H = lambda c: kappenmitte(c, h + .10, 9.88, yg, .09)
        g.sweep(S, [(0, 0), (0, 1.36), (2 * h, 1.36), (2 * h, 0)], [(0, 8.72), (0, H(h))], w=v, **k)
        X = lambda s, y, p: punkt(v, s, y, p)
        fuge(g, S, [X(0, H(h), 1.36), X(2 * h, H(h), 1.36), X(h, H(0), 1.36)], (d[0], 0, d[1]), **k)
        kappe(g, v.xz(h, .55), v.xz(h, 1.46), h + .10, 9.88, yg, .09)
        g.sweep(S, [(0, 0), (0, .84), (2 * h, .84), (2 * h, 0)], [(0, 9.8), (0, 13.38)], w=v, **k)
        prisma(g, v, h, h, .84, 13.38, h, .20, 14.22, S, **k)
        tafel(g, v, -.07, 2 * h + .07, 13.22, .96, 14.22, .20, .06)
    knauf(g, (GX, ZC + .03), YF - .10, 25.88, .30)


def chorturm(g):
    c, h = CT, CH_
    P = quadrat(*c, h)
    for i, w in enumerate(seiten(P)):
        O = [schlitz(g, w, h - .02, .22, 10.75, 11.92)] if i in (1, 2) else []
        g.panel(w, 0, w.L, UK, 14.4, O, 0, S, **A)
    fuss(g, P[1], P[2], (P[3][0] + .6, P[3][1]))
    g.sweep(S, P, [(0, 14.18), (.08, 14.30), (.10, 14.42), (.22, 14.56), (.22, 14.70), (.05, 14.80)], closed=True, ash=0, age=.66)
    Q = lambda a: quadrat(*c, a)
    dach_ring(g, T, [(Q(1.60), 14.74), (Q(1.50), 15.05)], ash=1.0, age=.34)
    k = dict(ash=1.0, age=.34)
    waende(g, Q(1.50), 15.04, 16.80, mat=T, **k)
    waende(g, Q(1.52), 16.80, 17.72, mat=T, **k)
    if not lmlib.GROB:
        g.sweep(T, Q(1.50), [(0, 16.72), (.10, 16.66), (.10, 16.72), (.02, 16.95)], closed=True, **TD)
        for i, w in enumerate(seiten(Q(1.50))):
            if i in (1, 2):
                g.box(w, w.L / 2 - .09, w.L / 2 + .09, 15.30, 16.32, 0, .03, 'TuerDunkel', faces='f', **NN)
    g.sweep(T, Q(1.52), [(0, 17.70), (.10, 17.95), (.18, 18.14), (.23, 18.22)], closed=True, **TD)
    # Helm: über jeder Seite ein flaches Dreieck, darüber die übereck gestellte Spitze
    a, y0, y1, yt = 1.74, 18.22, 20.86, 31.0
    m = 1.52
    E = Q(a)
    M = [(c[0], c[1] + m), (c[0] + m, c[1]), (c[0], c[1] - m), (c[0] - m, c[1])]
    for i in range(4):
        p, q = E[i], E[(i + 1) % 4]
        g.dach(T, [(p[0], y0, p[1]), (q[0], y0, q[1]), (M[i][0], y1, M[i][1])], **TK)
        for u in (p, q):
            g.dach(T, [(u[0], y0, u[1]), (M[i][0], y1, M[i][1]), (c[0], yt, c[1])], **TK)
    knauf(g, c, 29.95, 32.20, .16)


def vorhalle(g):
    """offene Vorhalle im Nordosten: zwei Spitzbögen auf einer Ecksäule mit rotem Schaft, Schieferzelt, Rampe"""
    x1, x0, zn, yb = VX[1], VX[0], VZ, .13
    w1, w2, w3 = W_((x1, QN), (x1, zn)), W_((x1, zn), (x0, zn)), W_((x0, zn), (x0, QN - 1.2))
    yk, yt = 2.32, 4.08
    k = dict(ash=1.0, age=.46)
    for w, c, b, tor in ((w1, 1.13, 1.50, (0, .38)), (w2, 1.60, 1.60, (2.40, w2.L))):
        o = spitz(c, b, yk, yk, 3.54, 12)
        if lmlib.FLACH:
            g.panel(w, 0, w.L, yk, yt, [], 0, S, **k)
            g.rect(w, *tor, UK, yk, 0, S, **k)
            g.rect(w, c - b / 2, c + b / 2, UK, yk + .6, -.35, 'TuerDunkel', **NN)
            s = o.ss()
            g.between(w, s, o.lo(s), o.hi(s), .05, 'TuerDunkel', **NN)
            continue
        V = [p for p in o.contour() if p[1] >= yk - 1e-6]
        g.panel(w, 0, w.L, yk, yt, [o], 0, S, **k)
        g.rect(w, *tor, UK, yk, 0, S, **k)
        g.sweep(S, V, [(0, 0), (-.05, -.10), (-.05, -.42), (0, -.50)] if not lmlib.GROB else [(0, 0), (0, -.50)], w=w, plane='v', **SAND)
        ring(g, w, o, .19 if w is w1 else .24, .05, 0, dict(ash=0, age=.52))
        v = W_(w.xz(w.L - (.5 if w is w1 else 0), -.5), w.xz(.5 if w is w2 else 0, -.5))   # Innenseite
        l = w.L - (.5 if w is w1 else 0)
        o2 = spitz(l - c, b, yk, yk, 3.54, 12)
        g.panel(v, 0, v.L, yk, 3.98, [o2], 0, S, **SAND)
        e = tor[1] if tor[0] == 0 else tor[0]
        g.sweep(S, [(e, 0), (e, -.5)] if tor[0] == 0 else [(e, -.5), (e, 0)], [(0, UK), (0, yk)], w=w, **SAND)
        a, d = sorted((l - tor[0], l - tor[1]))
        g.rect(v, max(0, a), min(v.L, d), UK, yk, 0, S, **SAND)
        s0, s1 = sorted((e, e + (.16 if tor[0] == 0 else -.16)))
        if w is w1:
            block(g, w, s0 - .02, s1 + .02, yk - .26, yk, -.52, .06, S, **SAND)
    g.panel(w3, 0, w3.L, UK, yt, [], 0, S, **k)
    if not lmlib.FLACH:
        g.poly(S, [(x0, 3.98, QN), (x1, 3.98, QN), (x1, 3.98, zn), (x0, 3.98, zn)], n=(0, -1, 0), ash=0, age=.5)
        v = W_((x0 + .02, QN), (x0 + .02, zn))
        g.rect(v, 0, v.L, 0, 3.98, 0, S, ash=1.0, age=.25)
        g.poly('StufenSand', [(x0, yb, QN), (x1, yb, QN), (x1, yb, zn), (x0, yb, zn)], n=(0, 1, 0), ash=0, age=.4)
        c = (x1 - .36, zn + .36)
        if lmlib.GROB:
            g.lathe(ROT, c, [(.27, .5), (.27, 1.85)], 6, ash=0, age=.15)
            waende(g, quadrat(*c, .42), 1.85, yk, **DU)
            waende(g, quadrat(*c, .48), UK, .52, **SO)
        else:
            waende(g, quadrat(*c, .50), UK, .46, **SO)
            absatz(g, S, quadrat(*c, .50), .46, quadrat(*c, .42), .56, **SO)
            g.poly(S, [(x, .56, z) for x, z in quadrat(*c, .42)], n=(0, 1, 0), **SO)
            g.lathe(S, c, [(.42, .54), (.42, .80), (.34, .86), (.40, .92), (.36, .98), (.29, 1.02)], 8, ash=0, age=.85)
            g.lathe(ROT, c, [(.28, 1.02), (.28, 1.86)], 16, ash=0, age=.10)
            g.lathe(S, c, [(.28, 1.84), (.32, 1.88), (.29, 1.94), (.42, 2.12), (.50, 2.18)], 10, ash=0, age=.80)
            block(g, w1, w1.L - .84, w1.L + .12, 2.18, yk + .01, -.84, .12, S, **DU)
            gr, g.grp = g.grp, 'nah'
            for a in range(8):
                t = math.radians(45 * a + 22.5)
                krabbe(g, (c[0] + .42 * math.cos(t), c[1] + .42 * math.sin(t)), 2.08, .11, S, age=.85)
            g.grp = gr
    g.poly(S, [(x1 - .5, yk, zn + .5), (x1, yk, zn + .5), (x1, yk, zn), (x1 - .5, yk, zn)], n=(0, -1, 0), **DU)
    fuss(g, w2.xz(2.40), w2.xz(w2.L), w3.xz(w3.L))
    rinne(g, [(x1, QN), (x1, zn), (x0, zn), (x0, QN - 1.2)], 4.23, .28, h=.40)
    treppe(g, w1, .72, 1.40, yb, 2, t=.36, d=0, h=.13)
    if not lmlib.GROB:                                       # Rampe mit Geländer
        gr, g.grp = g.grp, 'nah'
        a, b, z0, z1 = 12.70, 13.95, zn, -21.3
        h0, h1 = yb, -.03
        r = dict(ash=0, age=.3)
        g.dach('BlechStriesen', [(a, h0, z0), (b, h0, z0), (b, h1, z1), (a, h1, z1)], **r)
        for x, e in ((a, -1), (b, 1)):
            fuge(g, 'BlechStriesen', [(x, h0, z0), (x, h1, z1), (x, h1 - .16, z1), (x, h0 - .16, z0)], (e, 0, 0), **r)
            for f in (.02, .5, .98):
                y, z = h0 + (h1 - h0) * f, z0 + (z1 - z0) * f
                g.tube('BlechStriesen', [(x, y, z), (x, y + .95, z)], .025, 4, **r)
            g.tube('BlechStriesen', [(x, h0 + .94, z0 - .06), (x, h1 + .94, z1 + .06)], .028, 4, **r)
        g.grp = gr
    knauf(g, VS, 8.08, 9.60, .22)


# ---------------------------------------------------------------- Sakristei
def sakristei(g):
    xo, xw, zn = -6.42, -13.0, -25.14
    k = dict(ash=1.0, age=.52)
    # Nordgiebel
    w = W_((xo, zn), (xw, zn))
    X = lambda x: xo - x
    m, st, yt = X(-9.71), 1.65, 5.00
    B = []
    for x, b, y in ((-8.98, .72, 3.64), (-9.79, .80, 3.96), (-10.62, .72, 3.64)):
        o = Klee(X(x), b, 1.55, y - .66, y)
        B.append(licht(g, w, o, .38, 0, GL, HELL, 5))
        ring(g, w, o, .15 if b < .75 else .04, .03, 0, SAND)
    bank(g, w, B[0].a, B[-1].b, 1.55, .38, 1.27, .12, S)
    for o in B:
        if not lmlib.FLACH:
            o.y0 = 1.34
    O = B + zwilling(g, w, X(-9.78), .42, .14, 5.60, 6.62, 7.08, unten=.12, tief=.26, quer=3)
    giebelwand(g, w, [(0, yt), (m, yt + st * m), (w.L, yt + st * (m * 2 - w.L))], UK, O, 0, S, **k)
    F = [(-.16, yt - .24), (m, yt + st * m + .02), (w.L + .10, yt + st * (2 * m - w.L) - .16)]
    fallkante(g, w, F, breite=.4, vor=.08, hinten=.55, k=dict(ash=0, age=.35))
    v = W_(w.xz(m + 1.4, -.5), w.xz(m - 1.4, -.5))           # Rückseite der Giebelspitze über dem First
    g.between(v, np.array([0, 1.4, 2.8]), np.array([7.6, 9.4, 7.6]), yt + st * np.array([m - 1.4, m, m - 1.4]), 0, S, **k)
    c = w.xz(m, -.25)
    g.lathe(S, c, [(.10, 10.15), (.07, 10.75), (.17, 10.90), (.20, 11.05), (.17, 11.24), (0, 11.30)], 8, **DU)
    fussstein(g, w, .15, .42, 4.80, 5.10, 5.62, .10, .40)
    fussstein(g, w, w.L - .15, .42, 4.86, 5.16, 5.68, .10, .40)
    if not lmlib.FLACH:                                      # Kellerfenster im vorgezogenen Sockel
        g.box(w, X(-8.50), X(-11.16), UK, .66, 0, .34, S, faces='flr', **SO)
        g.dach(S, [punkt(w, X(-8.50), .66, .34), punkt(w, X(-11.16), .66, .34), punkt(w, X(-11.16), .84, 0), punkt(w, X(-8.50), .84, 0)], **SO)
        for x, b in ((-9.20, .44), (-10.01, .68), (-10.83, .44)):
            g.rect(w, X(x) - b / 2, X(x) + b / 2, -.40, .16, .345, 'TuerDunkel', **NN)
    fuss(g, (xo, zn + 4.0), (xo, zn), w.xz(X(-8.50)))
    fuss(g, w.xz(X(-11.16)), (xw, zn), (xw, -24.0))
    # Ostwand, Westwand des Giebelbaus
    e = W_((xo, -19.15), (xo, zn))
    g.rect(e, 0, e.L, UK, 4.6, 0, S, **k)
    g.rect(e, e.L - .45, e.L, 4.6, 5.2, 0, S, **k)
    rinne(g, [e.xz(0), e.xz(e.L - .3)], yt, .34, h=.45)
    if not lmlib.GROB:                                       # Abgasrohr an der Ostwand
        gr, g.grp = g.grp, 'nah'
        g.tube('BlechStriesen', [punkt(e, 4.95, -.3, .32), punkt(e, 4.95, 6.5, .32)], .15, 10, ash=0, age=.1)
        for y, n in ((-.3, -1), (6.5, 1)):
            c = punkt(e, 4.95, y, .32)
            g.poly('TuerDunkel', [(c[0] + .15 * math.cos(a), y, c[2] + .15 * math.sin(a)) for a in np.radians(np.arange(0, 360, 45))], n=(0, n, 0), **NN)
        g.grp = gr
    e = W_((xw, zn), (xw, -24.0))
    g.rect(e, 0, e.L, UK, 4.95, 0, S, **k)
    # Nordwand mit Bogentür und Treppe
    zw, xt = -24.0, ST[0] + 1.18
    w = W_((xw, zw), (xt, zw))
    o = spitz(w.L / 2, .98, .98, 3.35, 4.12)
    if lmlib.FLACH:
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), .05, 'TuerBraun', ash=0, age=.7)
        o.flach = True
    else:
        g.sweep(S, o.contour(), [(0, 0), (-.05, -.08), (-.05, -.34)], w=w, plane='v', **SAND)
        ring(g, w, o, .22, .04, 0, SAND)
        tuerblatt(g, w, w.L / 2, .92, .98, 4.12, -.32)
        schwelle(g, w, o.a, o.b, .981, .36)
        o.y0 = .96
    g.panel(w, 0, w.L, UK, 4.6, [o], 0, S, **k)
    rinne(g, [w.xz(0), w.xz(w.L)], yt, .34, h=.45)
    n = 6 if not lmlib.GROB else 2
    for i in range(n):
        h, d = .98 / n, 2.0 / n
        g.box(w, .06, w.L - .06, UK, .98 - i * h, -.02, .75 + d * i, 'StufenSand', faces='ft', ash=0, age=.4)
    for s in (0, w.L - .24):
        P = lambda s_, y, d: punkt(w, s_, y, d)
        V = [(UK, 0), (1.12, 0), (1.12, .95), (.18, 2.85), (UK, 2.85)]
        for x, e_ in ((s, -1), (s + .24, 1)):
            fuge(g, S, [P(x, y, d) for y, d in V], (w.t[0][0] * e_, 0, w.t[0][1] * e_), **SO)
        for (y, d), (y2, d2) in zip(V[1:-1], V[2:]):
            fuge(g, S, [P(s, y, d), P(s + .24, y, d), P(s + .24, y2, d2), P(s, y2, d2)], (w.n[0][0], 1, w.n[0][1]), ash=0, age=.3)
    # Westflügel
    xl, zs = -16.22, -18.42
    w = W_((xl, zw), (xl, zs))
    O = zwilling(g, w, 3.80, .70, .20, 1.60, 3.05, 3.72, unten=.26, tief=.36)
    g.panel(w, 0, w.L, UK, 4.6, O, 0, S, **k)
    if not lmlib.FLACH:
        for x in (3.40, 4.20):
            g.rect(w, x - .28, x + .28, -.35, .42, .245, 'TuerDunkel', **NN)
    v = W_((xl, zs), (-7.55, zs))
    g.rect(v, 0, v.L, UK, 4.6, 0, S, **k)
    rinne(g, [w.xz(1.7), (xl, zs), v.xz(v.L)], yt, .34, h=.45)
    fuss(g, w.xz(1.9), (xl, zs), (-13.1, zs))
    knauf(g, (-9.71, -20.60), 9.62, 11.08, .20)
    # Türmchen
    Q = quadrat(*ST, 1.18, 1.20)
    for i, w in enumerate(seiten(Q)):
        O = []
        if i != 0:
            O = [schlitz(g, w, w.L / 2 + x, .17, 5.05, 5.98, .26) for x in (-.44, 0, .44)]
        if i == 3:
            O.append(schlitz(g, w, w.L / 2, .17, 2.6, 4.1, .26))
        if i == 2:                                           # niedrige Tür mit Giebelsturz
            m = w.L / 2 - .02
            if not lmlib.FLACH:
                u = Op(m, .72, .02, 1.76)
                g.sweep(S, [(u.a, u.y0), (u.a, u.y1), (u.b, u.y1), (u.b, u.y0)], [(0, 0), (0, -.30)], w=w, plane='v', **SAND)
                g.rect(w, u.a, u.b, 0, 1.78, -.28, 'TuerBraun', ash=0, age=.8)
                u.y0 = 0
                O.append(u)
                if not lmlib.GROB:
                    g.sweep(S, [(m - .50, 1.78), (m - .50, 1.86), (m, 2.20), (m + .50, 1.86), (m + .50, 1.78)], [(.10, 0), (.10, .06), (0, .06), (0, 0)], w=w, plane='v', caps=True, **SAND)
        g.panel(w, 0, w.L, UK, 5.98 + .02, O, 0, S, **k)
    g.sweep(S, Q, [(0, 5.92), (.08, 6.02), (.16, 6.16), (.25, 6.24)], closed=True, **DU)
    R = lambda a: quadrat(*ST, a, a + .02)
    dach_ring(g, T, [(R(1.42), 6.24), (R(1.12), 6.78), ([ST], 10.25)], **TK)
    knauf(g, ST, 9.85, 11.0, .24)
    fuss(g, (Q[1][0], Q[2][1] + .5), Q[2], Q[3], (Q[3][0], Q[0][1]), (xl, Q[0][1]))
    # niedriger Eingangsbau
    xv = -13.10
    w = W_((xv, zs), (xv, QN))
    o = Op(1.72, 1.36, .30, 2.62)
    if lmlib.FLACH:
        g.rect(w, o.a, o.b, .3, 2.62, .05, 'TuerBraun', ash=0, age=.9)
        o.flach = True
    else:
        g.sweep(S, [(o.a, .3), (o.a, 2.62), (o.b, 2.62), (o.b, .3)], [(0, 0), (0, -.30)], w=w, plane='v', **SAND)
        tuerblatt(g, w, 1.72, 1.36, .30, 2.62, -.28)
    g.panel(w, 0, w.L, UK, 3.25, [o], 0, S, **k)
    rinne(g, [w.xz(0), w.xz(w.L)], 3.60, .30, h=.42)
    treppe(g, w, 1.72, 2.3, .30, 2, t=.36, d=0, h=.14)


# ---------------------------------------------------------------- Dächer
def dachkoerper():
    """Baukörper [(Grundriss, Ebenen)] für dachwerk; flache Streifen an den Traufen bilden die Aufschieblinge"""
    r = lambda x0, x1, z0, z1: [(min(x0, x1), z1), (max(x0, x1), z1), (max(x0, x1), z0), (min(x0, x1), z0)]
    N = lambda m, z, y: E_((9, z), (-9, z), m, y)
    Sd = lambda m, z, y: E_((-9, z), (9, z), m, y)
    X = lambda q, m, x, y: E_((x, 9 * q), (x, -9 * q), m, y)     # Traufe im Osten (q = 1) oder Westen
    V = chorring(RT)
    a = (YF - YT) / (RT * math.cos(math.radians(18)))
    K = [([(GX - RT, ZF - .35), (GX + RT, ZF - .35)] + V, [X(1, NG, GX + RT, YT), X(-1, NG, GX - RT, YT)] + [E_(p, q, a, YT) for p, q in zip(V[:-1], V[1:])])]
    for q in (-1, 1):
        u = lambda d: GX + q * d
        zs = ZF - .4 if q < 0 else TZ - TH + .05
        K.append((r(u(SC - .05), u(SA + .36), QS - .05, zs), [X(q, .505, u(SA + .36), 7.10)]))
        for c in QM:                                         # Querkapellen
            K.append((r(u(SC - .05), u(SQ - .45), min(c - 2.9, QN) if c < -9 else QT, max(c + 2.9, QS) if c > -9 else QT), [N(1.39, c - 3.0, 7.58), Sd(1.39, c + 3.0, 7.58)]))
        K.append((r(u(SC - .05), u(SQ - .45), QN - .34, QN + 1.0), [N(.45, QN - .34, 7.40)]))
        K.append((r(u(SC - .05), u(SQ - .45), QS - 1.0, QS + .34), [Sd(.45, QS + .34, 7.40)]))
        # Zelt der Eckkapelle: Ostfläche, Schräge, Anschluss an Querkapelle und Hochschiff
        x, z, y = u(KP[0]), KP[1], 12.02
        G = [(u(5.60), QN + .02), (u(10.30), QN + .02), (u(10.30), -18.26), (u(5.60), -21.14)]
        e = (G[2], G[3]) if q > 0 else (G[3], G[2])
        d = abs((x - e[0][0]) * (e[1][1] - e[0][1]) - (z - e[0][1]) * (e[1][0] - e[0][0])) / math.dist(*e)
        K.append((G if q > 0 else G[::-1], [X(q, (y - 7.28) / (10.30 - KP[0]), u(10.30), 7.28), E_(*e, (y - 7.28) / d, 7.28), Sd((y - 7.28) / (QN + .02 - z), QN + .02, 7.28), X(-q, .8, u(5.60), y - .8 * (KP[0] - 5.60))]))
    # Vorhalle
    x, z, y, t = VS[0], VS[1], 8.28, 4.22
    K.append((r(VX[0] - .25, VX[1] + .28, VZ - .28, QN), [X(1, (y - t) / (VX[1] + .28 - x), VX[1] + .28, t), X(-1, (y - t) / (x - VX[0] + .25), VX[0] - .25, t), N((y - t) / (z - VZ + .28), VZ - .28, t), Sd((y - t) / (QN - z), QN, t)]))
    # Sakristei
    K.append((r(-13.0, -6.42, -24.85, -18.36), [X(1, 1.52, -6.47, 4.95), X(-1, 1.52, -12.95, 4.95), Sd(2.16, -18.31, 4.95)]))
    K.append((r(-6.95, -6.08, -24.80, -19.0), [X(1, .45, -6.08, 4.95)]))
    K.append((r(-16.22, -9.7, -24.0, -18.42), [N(1.293, -24.0, 4.95), Sd(1.40, -18.42, 4.95), X(-1, 1.86, -16.22, 4.95)]))
    K.append((r(-14.53, -12.9, -24.34, -23.5), [N(.45, -24.34, 4.95)]))
    K.append((r(-16.56, -7.6, -18.92, -18.08), [Sd(.45, -18.08, 4.95), X(-1, .45, -16.56, 4.95)]))
    K.append((r(-16.56, -15.72, -22.1, -18.08), [X(-1, .45, -16.56, 4.95), Sd(.45, -18.08, 4.95)]))
    K.append((r(-13.40, -8.40, -18.44, -14.98), [X(-1, .165, -13.40, 3.60)]))
    return K


def daecher(g):
    K = [(T, G, E) for G, E in dachkoerper()]
    frei = [quadrat(*C, TH - .02), quadrat(*CT, 1.44), quadrat(*ST, 1.16)]
    dachwerk(g, K, frei=frei, grat={}, schnitt=not lmlib.FLACH, **TK)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for q, Z in ((-1, (-12.54, -6.72, -.86, 4.91, 10.70, 16.78)), (1, (-11.87, -5.95, -1.0, 4.95, 10.8))):
        for z in Z:                                          # Dachluken
            P = lambda u, d, v: (GX + q * u, YT + NG * (RT - u) + d, z + v)
            V = [P(3.95, .16, -.25), P(3.95, .16, .25), P(3.62, .08, .25), P(3.62, .08, -.25)]
            g.dach('BlechStriesen', V, ash=0, age=.45)
            fuge(g, 'RinneHerzJesu', [V[0], V[1], P(3.95, 0, .25), P(3.95, 0, -.25)], (q, 0, 0), **NN)
            for a, b, e in ((0, 3, -1), (1, 2, 1)):
                fuge(g, 'RinneHerzJesu', [V[a], V[b], (V[b][0], V[b][1] - .08, V[b][2]), (V[a][0], V[a][1] - .16, V[a][2])], (0, 0, e), **NN)
    g.tube(T, [(GX, YF + .01, ZF - .6), (GX, YF + .01, ZC + .2)], .07, 5, **TD)
    g.grp = gr


def kollision(g):
    r = lambda x0, z0, x1, z1: [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
    g.kol(quadrat(*C, TH), UK, 31.0)
    g.kol(acht(C, 3.4), 31.0, 45.0)
    g.kol([(7.87, 22.7), (7.87, 24.32), (9.47, 25.65), (11.27, 25.65), (12.87, 24.32), (12.87, 22.7)], UK, 7.0)
    g.kol(vieleck(TT, 1.5, 0, 315, 7), UK, 9.6)
    g.kol(r(GX - SC, ZC, GX + SC, ZF), UK, 15.0)
    g.kol(chorring(SC) + [(GX - SC, ZC + .1), (GX + SC, ZC + .1)], UK, 15.0)
    g.kol(r(-5.4, ZF, -3.3, ZF + 1.3), UK, 8.0)
    g.kol(r(GX - 2.3, ZF, GX + 2.34, 22.14), UK, 6.0)
    for q in (-1, 1):
        x = lambda u: GX + q * u
        g.kol(r(min(x(SC), x(SA)), QS, max(x(SC), x(SA)), ZF if q < 0 else 14.1), UK, 7.6)
        g.kol(r(min(x(SC), x(SQ)), QN, max(x(SC), x(SQ)), QS), UK, 8.0)
        for z in (PZ if q < 0 else PZ[:3]):
            g.kol(r(min(x(SA), x(SA + 1.22)), z - .52, max(x(SA), x(SA + 1.22)), z + .52), UK, 7.0)
        for z in (QS - .62, QT, QN + .62):
            g.kol(r(min(x(SQ), x(SQ + .88)), z - .34, max(x(SQ), x(SQ + .88)), z + .34), UK, 4.5)
        g.kol([(x(5.6), -15.6), (x(9.96), -15.6), (x(9.96), -18.07), (x(5.6), -20.7)], UK, 7.6)
    for a in (54, 18, -18, -54):
        t = math.radians(a)
        d, e = np.array((math.sin(t), -math.cos(t))), np.array((math.cos(t), math.sin(t)))
        c = np.array((GX, ZC))
        g.kol([tuple(c + d * u + e * v) for u, v in ((5.4, -.56), (7.17, -.56), (7.17, .56), (5.4, .56))], UK, 9.0)
    g.kol(quadrat(*CT, CH_), UK, 20.0)
    # Vorhalle: Boden, Westwand und Ecksäule, die Bögen bleiben offen
    g.kol(r(VX[0], VZ, VX[1], QN), UK, .13)
    g.kol(r(10.6, VZ, VX[0] + .02, QN), UK, 4.4)
    g.kol(quadrat(VX[1] - .36, VZ + .36, .45), UK, 4.2)
    g.kol(r(VX[0], VZ, 12.58, VZ + .5), UK, 4.2)
    g.kol(r(VX[0], VZ, VX[1], QN), 3.98, 5.5)
    # Sakristei
    g.kol(r(-13.0, -25.14, -6.42, -19.1), UK, 6.0)
    g.kol(r(-16.22, -24.0, -7.5, -18.42), UK, 5.6)
    g.kol(quadrat(*ST, 1.2), UK, 7.5)
    g.kol(r(-13.1, -18.5, -8.4, QN), UK, 3.8)


def steinfarbe(Q, N):
    """Wetterseite und Giebelspitzen schwarz, Süd- und Ostseiten brauner; große Wolken"""
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    turm_ = (abs(x - TX) < 5) & (abs(z - TZ) < 5)
    return .22 * np.clip(-N[:, 0], 0, 1) - .06 * np.clip(N[:, 2], 0, 1) + .07 * np.sin(x * .8 + y * .55) * np.sin(z * .7 - y * .4) + .14 * np.clip((y - 24) / 8, 0, 1) * turm_ - .06 * np.clip((3 - y) / 3, 0, 1) * (N[:, 1] < .5)


def umbenennen(g):
    for k in list(g.ch):
        n = (k[0], NAMEN.get(k[1], k[1]))
        if n != k:
            g.ch.setdefault(n, []).extend(g.ch.pop(k))


TEILE = [turm, suedkapelle, treppentuermchen, suedfront, westanbau, langhaus, querkapellen, eckkapellen, chor, chorturm, vorhalle, sakristei, daecher]


def bau():
    raster, lmlib.RASTER = lmlib.RASTER, max(lmlib.RASTER, 7.0)
    g = Geo()
    for f in TEILE:
        f(g)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    if not lmlib.GROB:
        kollision(g)
    umbenennen(g)
    lmlib.RASTER = raster
    return g


def umriss():
    """fernste Stufe: geschlossene Körper mit unter 1500 Dreiecken"""
    g = Geo()
    f = Fern(g)
    W, D, L_, R_ = dict(ash=0, age=.50), dict(ash=0, age=.85), dict(ash=0, age=.34), dict(ash=0, age=.42)
    spitz_ = lambda w, s, y0, y1, b, d=.06, mat=GL, k=FERN_GLAS: f.feld(w, [(s - b / 2, y0), (s + b / 2, y0), (s + b / 2, y1 - b * .75), (s, y1), (s - b / 2, y1 - b * .75)], d, mat, **k)
    ring_ = lambda c, r, n, a=0.0: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(a - 360 / n * np.arange(n))]
    rg = dict(mat=S, k=W, rk=D, t=.05)
    kasten = lambda w, s, b, y, p: g.box(w, s - b / 2, s + b / 2, UK, y, 0, p, S, faces='flrt', **W)
    # Turm
    f.zug(quadrat(*C, TH), UK, 19.15, S, True, **W)
    for y in (15.44, 19.20):
        f.kranz(quadrat(*C, TH), y, .20, .45, S, True, **D)
    P = quadrat(*C, 4.27)
    f.zug(P, 19.1, 29.4, S, True, **W)
    for i, w in enumerate(seiten(P)):
        m = w.L / 2
        f.giebel(w, m, [(3.95, 29.35), (0, 35.70)], 29.3, dick=1.2, **rg)
        for q in (-1.08, 1.08):
            spitz_(w, m + q, 19.4, 29.6, 1.94, .05, S, D)
            spitz_(w, m + q, 20.3, 28.5, 1.10, .10, 'TuerDunkel')
        f.scheibe(w, m, 30.86, 1.25, 'GranitHell', 10, .12, ash=0, age=0)
        f.scheibe(w, m, 30.86, .48, 'TuerDunkel', 6, .16)
        if i < 3:
            v = seiten(quadrat(*C, TH))[i]
            for q in (-1.70, 1.70):
                f.feld(v, [(v.L / 2 + q - .15, 16.5), (v.L / 2 + q + .15, 16.5), (v.L / 2 + q + .15, 18.05), (v.L / 2 + q - .15, 18.05)], .05, 'TuerDunkel', **FERN_GLAS)
        if i < 2:
            spitz_(v, v.L / 2 - .05, 11.6, 13.6, 1.55)
        if i == 1:
            spitz_(v, TZ + TH - 18.5, .36, 5.95, 4.5, .05, S, D)
            spitz_(v, TZ + TH - 18.5, .36, 5.0, 2.4, .10, 'TuerBraun', dict(ash=0, age=.6))
    for x in (-1, 1):
        for z in (-1, 1):
            c = (TX + x * 2.92, TZ + z * 2.92)
            f.zug(quadrat(*c, 1.19), 29.2, 34.7, PA, True, **KD)
            f.helm(quadrat(*c, 1.33), 34.62, c, 35.9, .71, KU, **KH)
            f.helm(quadrat(*c, .95), 35.9, c, 42.4, 0, KU, **KH)
    f.zug(acht(C, 3.34), 32.0, 37.15, PA, True, ash=0, age=.44)
    f.helm(acht(C, 3.62), 37.1, C, 38.75, .945, KU, **KH)
    f.helm(acht(C, 3.42), 38.75, C, 52.7, .55, 'KupferHerzJesu', ash=0, age=.35)
    f.helm(acht(C, 1.88), 52.7, C, 66.8, 0, 'KupferHerzJesu', ash=0, age=.35)
    f.stab(C, 66.4, 69.7, .06, 'Gold', ash=0, age=.1)
    # Südkapelle und Treppentürmchen
    zt = TZ + TH
    P = [(7.87, zt), (7.87, 24.32), (9.47, 25.65), (11.27, 25.65), (12.87, 24.32), (12.87, zt)]
    f.zug(P, UK, 6.1, S, **L_)
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        o = lambda p: (TX + (p[0] - TX) * 1.13, 6.1, zt + (p[1] - zt) * 1.10)
        g.dach(T, [o(a), o(b), (TX, 10.75, zt + .42)], **R_)
        if 0 < i < 4:
            w = W_(a, b)
            spitz_(w, w.L / 2, 2.35, 5.15, .86)
    f.stab((TX, zt + .42), 10.5, 11.7, .14, KU, **KH)
    f.zug(ring_(TT, 1.45, 8, 22.5), UK, 7.0, S, True, **W)
    f.zug(ring_(TT, 1.68, 8, 22.5), 7.0, 9.45, T, True, **R_)
    f.helm(ring_(TT, 1.86, 8, 22.5), 9.4, TT, 11.8, 0, T, **R_)
    f.stab(TT, 11.6, 12.5, .12, KU, **KH)
    # Schauseite
    x0, x1, m = -5.40, TX - TH + .02, GX + 5.40
    w = W_((x0, ZF), (x1, ZF))
    f.giebel(w, m, [(m, 25.1 - 1.52 * m), (0, 25.15)], UK, [(w.L - m, 25.1 - 1.52 * (w.L - m)), (0, 25.15)], dick=.6, **rg)
    f.spitze(w.xz(m, -.26), 24.9, 26.0, .22)
    spitz_(w, m, 9.0, 16.4, 4.7, .05, S, D)
    f.scheibe(w, m, 13.55, 1.80, GH, 10, .10)
    f.scheibe(w, m, 13.55, .55, S, 6, .14, **W)
    for q, y in ((-.95, 20.95), (.05, 22.1), (1.05, 20.95)):
        spitz_(w, m + q, 17.7, y, .72, .05, S, D)
    block(g, w, .14, .66, 14.7, 17.0, -.5, .2, S, **D)
    for y, p, y0 in ((8.8, 1.26, UK), (12.2, .86, 8.8), (14.5, .46, 12.2)):
        g.box(w, .20, 1.0, y0, y, 0, p, S, faces='flrt', **W)
    g.box(w, m - 2.35, m + 2.35, UK, 8.9, 0, .4, S, faces='flrt', **D)
    v = W_((GX - 2.3, 22.14), (GX + 2.34, 22.14))
    f.giebel(v, v.L / 2, [(2.62, 5.4), (0, 9.5)], UK, dick=.45, **(rg | dict(k=L_)))
    for q in (-1, 1):
        e = W_((GX + 2.34, 22.14), (GX + 2.34, ZF)) if q > 0 else W_((GX - 2.3, ZF), (GX - 2.3, 22.14))
        f.feld(e, [(0, UK), (e.L, UK), (e.L, 5.85), (0, 5.85)], 0, S, **W)
        g.dach(T, [(GX + .02 + q * 2.6, 5.4, 21.7), (GX + .02, 9.36, 21.7), (GX + .02, 9.36, ZF), (GX + .02 + q * 2.6, 5.4, ZF)], **R_)
    spitz_(v, v.L / 2, .34, 6.3, 3.7, .05, S, dict(ash=0, age=.1))
    f.feld(v, [(v.L / 2 - 1.3, .34), (v.L / 2 + 1.3, .34), (v.L / 2 + 1.3, 2.9), (v.L / 2 - 1.3, 2.9)], .10, 'TuerBraun', ash=0, age=.5)
    f.spitze((GX + .02, 22.08), 9.4, 10.9, .16, S, **L_)
    v = W_((GX - SA, ZF - .02), (-5.38, ZF - .02))
    f.feld(v, [(0, UK), (v.L, UK), (v.L, 10.35), (0, 7.8)], 0, S, **W)
    spitz_(v, GX - 7.8 + SA, .34, 4.5, 1.8, .05, 'TuerBraun', dict(ash=0, age=.5))
    # Langhaus
    for q in (-1, 1):
        s_ = Seite(q)
        w, z_ = s_.wand(SC, ZC, ZF - .6 if q < 0 else TZ - TH + .1)
        f.feld(w, [(0, 6.9), (w.L, 6.9), (w.L, 14.95), (0, 14.95)], 0, S, **L_)
        f.kranz([w.xz(0), w.xz(w.L)], YT, .44, .5, S, **D)
        for z in (JO if q < 0 else JO[:3]) + (-6.45, -12.25):
            c = z_(z)
            f.feld(w, [(c - 1.45, 10.4), (c + 1.45, 10.4), (c + 1.45, 12.55), (c, 13.75), (c - 1.45, 12.55)], .06, GH, **FERN_GLAS)
        w, z_ = s_.wand(SA, QS, ZF if q < 0 else TZ - TH + .1)
        f.feld(w, [(0, UK), (w.L, UK), (w.L, 7.05), (0, 7.05)], 0, S, **W)
        f.kranz([w.xz(0), w.xz(w.L)], 7.12, .34, .4, S, **D)
        for z in (JO if q < 0 else (-.55, 5.33, 10.30)):
            spitz_(w, z_(z), 3.0, 5.9, 1.65)
        for i, z in enumerate(PZ + (-14.94,)):
            if q > 0 and i in (3, 4):
                continue
            vorn = z > 19
            u0, u1, y = (9.50, 10.66, .5) if vorn else (9.92, 11.05, 0)
            if i not in (0, 5):
                kasten(w, z_(z), .94, 7.4, 1.0)
            f.zug(quadrat(s_.x((u0 + u1) / 2), z, (u1 - u0) / 2, .47), 7.2, 10.3 + y, S, True, **W)
            for e in (-1, 1):
                g.dach(T, [(s_.x(u0 - .08), 10.25 + y, z + e * .56), (s_.x(u1 + .08), 10.25 + y, z + e * .56), (s_.x(u1 + .08), 11.45 + y, z), (s_.x(u0 - .08), 11.45 + y, z)], **R_)
            for u, e in ((u1, q), (u0, -q)):
                fuge(g, S, [(s_.x(u), 10.25 + y, z - .5), (s_.x(u), 10.25 + y, z + .5), (s_.x(u), 11.4 + y, z)], (e, 0, 0), **W)
            for a, b in (((SC, 11.5, 12.95), (7.75, 10.5, 11.6)), ((7.75, 10.5, 11.6), (u0, 7.7, 10.15))):
                g.poly(S, [(s_.x(a[0]), a[1], z), (s_.x(b[0]), b[1], z), (s_.x(b[0]), b[2], z), (s_.x(a[0]), a[2], z)], n=(0, 0, 1), **W)
        # Querkapellen
        w, z_ = s_.wand(SQ, QN, QS)
        M, m = sorted(z_(z) for z in QM), z_(QT)
        f.feld(w, [(0, UK), (w.L, UK), (w.L, 7.85), (0, 7.85)], 0, S, **W)
        for c in M:
            f.giebel(w, c, [(2.90, 7.85), (0, 11.95)], 7.8, dick=.5, **rg)
            f.spitze(w.xz(c, -.2), 11.8, 13.35, .16)
            spitz_(w, c, 3.0, 8.0, 2.12, .05, S, dict(ash=0, age=.2))
            for e in (-.5, .5):
                spitz_(w, c + e, 3.2, 7.0, .72, .10)
        for x in (.62, m, w.L - .62):
            kasten(w, x, .68, 5.4, .74)
        for nord, z in ((True, QN), (False, QS)):
            v, u_ = s_.quer(SC, SQ, z, nord)
            f.feld(v, [(0, UK), (v.L, UK), (v.L, 7.4), (0, 7.4)], 0, S, **W)
            f.kranz([v.xz(0), v.xz(v.L)], 7.45, .30, .4, S, **D)
            if not (nord and q > 0):
                kasten(v, u_(SQ - .62), .68, 5.6, .7)
        # Eckkapelle
        P = [(s_.x(u), z) for u, z in ((9.96, QN), (9.96, -18.07), (SC, -20.71))]
        P = P if q > 0 else P[::-1]
        f.zug(P, UK, 7.2, S, **W)
        f.stab((s_.x(KP[0]), KP[1]), 11.7, 13.5, .16, KU, **KH)
    # Chor
    P = chorring(SC)
    f.zug(P, UK, 14.95, S, **L_)
    f.kranz(P, YT, .44, .5, S, **D)
    for a, b in zip(P[:-1], P[1:]):
        w = W_(a, b)
        spitz_(w, w.L / 2, 5.6, 14.0, 1.75, .05, S, dict(ash=0, age=.2))
        spitz_(w, w.L / 2, 6.0, 13.5, 1.12, .10, GH)
    for a in (54, 18, -18, -54):
        t = math.radians(a)
        d, e = np.array((math.sin(t), -math.cos(t))), np.array((math.cos(t), math.sin(t)))
        c = np.array((GX, ZC)) + d * (SC - .22)
        for p, ya, yb in ((1.62, UK, 9.6), (.86, 9.6, 13.8)):
            f.zug([tuple(c + e * .56), tuple(c + e * .56 + d * p), tuple(c - e * .56 + d * p), tuple(c - e * .56)], ya, yb, S, **W)
            g.dach(T, [(*(c + e * x + d * z)[:1], yb + (.0 if z else .6), *(c + e * x + d * z)[1:]) for x, z in ((-.6, p + .08), (.6, p + .08), (.6, 0), (-.6, 0))], **R_)
    f.stab((GX, ZC), 24.2, 25.9, .16, KU, **KH)
    # Chorturm
    f.zug(quadrat(*CT, CH_), UK, 14.8, S, True, **W)
    f.kranz(quadrat(*CT, CH_), 14.8, .22, .5, S, True, **D)
    f.zug(quadrat(*CT, 1.52), 14.7, 18.25, T, True, **R_)
    f.helm(quadrat(*CT, 1.74), 18.2, CT, 31.0, 0, T, **R_)
    f.stab(CT, 30.2, 32.2, .12, KU, **KH)
    # Vorhalle
    f.zug([(VX[1], QN), (VX[1], VZ), (VX[0], VZ), (VX[0], QN)], UK, 4.15, S, **W)
    spitz_(W_((VX[1], QN), (VX[1], VZ)), 1.13, .13, 3.55, 1.5, .05, 'TuerDunkel')
    spitz_(W_((VX[1], VZ), (VX[0], VZ)), 1.6, .13, 3.55, 1.6, .05, 'TuerDunkel')
    f.stab(VS, 8.1, 9.6, .13, KU, **KH)
    # Sakristei
    xo, xw, zn, xl, zs = -6.42, -13.0, -25.14, -16.22, -18.42
    w = W_((xo, zn), (xw, zn))
    f.giebel(w, w.L / 2, [(w.L / 2, 5.0), (0, 10.5)], UK, dick=.5, **rg)
    f.spitze(w.xz(w.L / 2, -.25), 10.3, 11.3, .14)
    spitz_(w, w.L / 2 + .05, 1.5, 4.1, 2.6)
    spitz_(w, w.L / 2 + .05, 5.6, 7.2, 1.0)
    f.zug([(xo, -19.2), (xo, zn)], UK, 5.0, S, **W)
    f.zug([(xw, zn), (xw, -24.0), (xl, -24.0), (xl, zs), (-7.5, zs)], UK, 5.0, S, **W)
    f.kranz([(xl, -22.1), (xl, zs), (-7.5, zs)], 5.0, .32, .4, S, **D)
    w = W_((xl, -24.0), (xl, zs))
    spitz_(w, 3.8, 1.6, 3.8, 1.6)
    v = W_((xw, -24.0), (xl, -24.0))
    spitz_(v, .72, .98, 4.1, .95, .05, 'TuerBraun', dict(ash=0, age=.7))
    f.zug(quadrat(*ST, 1.19), UK, 6.2, S, True, **W)
    for w in seiten(quadrat(*ST, 1.19)):
        f.feld(w, [(w.L / 2 - .55, 5.05), (w.L / 2 + .55, 5.05), (w.L / 2 + .55, 5.95), (w.L / 2 - .55, 5.95)], .05, 'TuerDunkel', **FERN_GLAS)
    f.helm(quadrat(*ST, 1.42), 6.2, ST, 10.25, 0, T, **R_)
    f.stab(ST, 9.9, 11.0, .13, KU, **KH)
    f.stab((-9.71, -20.6), 9.6, 11.1, .13, KU, **KH)
    f.zug([(-13.1, zs), (-13.1, QN)], UK, 3.6, S, **W)
    K = [(T, G, E) for G, E in dachkoerper() if not (len(E) == 1 and abs(max(abs(E[0][0]), abs(E[0][1])) - .45) < 1e-6)]
    dachwerk(g, K, frei=(), grat={}, r=0, schnitt=False, **R_)
    farbbild(g, S, steinfarbe)
    ohne_entartete(g)
    umbenennen(g)
    f.ende()
    return g
