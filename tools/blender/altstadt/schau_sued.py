"""Schauspielhaus, Postplatzseite: zweigeschossige Rotunde mit Foyer und Theaterkasse, Südflügel mit Kulissentor, Treppenhausbogen, Ringdächer."""
from schaulib import *
from schaulib import _r, _nor
import schaulib
import gelaende

INFO = {"file": "schau_sued.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 30.0, "zelle": 24.0, "boden": -1.4, "flut": .8,
        "notes": "Schauspielhaus, Rotunde am Postplatz und Südflügel: Grundriss LoD2, Achsen und Höhen aus gelösten Fotos, Dächer nach Luftbild."}
ZE = (-25.55, -20.30)                                              # Mittelpunkt der Rotunde
RU, RO = 12.05, 7.30                                               # Radien unten und oben


def _kreis(r, n=37):
    """Bogen von der Wand des Südflügels (90 Grad) zur Wand des Vorderhauses (0 Grad)"""
    return [(ZE[0] - r * math.sin(t), ZE[1] + r * math.cos(t)) for t in np.linspace(math.pi / 2, 0, n)]


BU = W_(*_kreis(RU), glatt=True)
BO = W_(*_kreis(RO), glatt=True)
# Treppenhausbogen an der Rückseite, dann der Umriss des Flügels im Uhrzeigersinn von außen gesehen links nach rechts
BOGEN = [(-15.30, -44.85), (-16.3, -45.40), (-17.4, -45.93), (-18.45, -46.28), (-19.5, -46.38), (-20.4, -46.24), (-21.2, -45.94), (-21.9, -45.70), (-22.6, -45.60)]
ECK = [(-22.6, -45.60), (-28.0, -45.60), (-28.0, -43.50), (-41.55, -43.50), (-41.55, -40.36), (-43.95, -40.36), (-44.50, -39.75), (-44.50, -24.00), (-43.90, -23.32), (-41.50, -23.32), (-41.50, -20.20), (-25.30, -20.20)]
UM = BOGEN[:-1] + ECK
UO = versatz(UM, -.15)                                             # Obergeschosse stehen .15 zurück
NB = len(BOGEN) - 1
UO[0] = UM[0]                                                       # hier stößt der Rundbau an, er endet auf der unteren Flucht


def _an(e, z, f, su=(118, 40)):
    x = lambda q: (h_(*q)[0] + OX, q[2], h_(*q)[2] + OZ)
    return (x(e), x(z), f, su)


ANSICHTEN = {
    'foto72': _an((-50.3, -1.0, 0), (-33, -20, 6.2), 74), 'rotunde': _an((-42, -4, .2), (-31.5, -14.8, 4.6), 66), 'rot_nah': _an((-38.5, -7, .2), (-33.5, -12.4, 1.0), 62),
    'foto52': _an((-84, -38, .6), (-40, -28, 8), 52), 'tor': _an((-57, -32, .2), (-44, -32, 3), 60), 'foto74': _an((-84, -72, .5), (-36, -38, 8), 46, (200, 45)),
    'foto26': _an((-61.9, -105, 0), (-30, -44, 7), 34, (230, 45)), 'bogen': _an((-27, -60, .2), (-20, -46, 4.6), 66, (230, 45)), 'eck': _an((-54, -10, .3), (-42.5, -23, 5), 56),
    'luft': _an((-88, 8, 46), (-30, -30, 12), 46), 'luft2': _an((-70, -86, 44), (-30, -34, 12), 44, (220, 45)), 'terrasse': _an((-34.5, -8.6, 8), (-30.5, -15.5, 6.5), 70),
}


# ---------------------------------------------------------------- Rotunde
def rotunde(g):
    w, m = BU, BU.L / 2
    bog = [korb(m - 4.30, 3.65, FUSS, .92, 1.28), korb(m, 2.30, FUSS, 1.08, 1.10), korb(m + 4.30, 3.65, FUSS, .92, 1.28)]
    tueren = [Op(m - 8.20, 1.10, FUSS, 1.22), Op(m + 8.20, 1.10, FUSS, 1.22)]
    ops = sorted(bog + tueren, key=lambda o: o.c)
    g.panel(w, 0, w.L, FUSS, 2.72, ops, 0, ST, **KQ)
    for i, o in enumerate(bog):
        t = .50
        g.sweep(ST, o.contour(), [(0, 0), (-.05, -.05), (-.05, -t)], w=w, plane='v', **KS)
        y0 = min(gelaende.belag(E_(*(ZE[0] - RU * math.sin(q), ZE[1] + RU * math.cos(q)))[0] + OX, E_(*(ZE[0] - RU * math.sin(q), ZE[1] + RU * math.cos(q)))[1] + OZ) for q in (.5, .8, 1.1)) + .06
        f = korb(o.c, o.w - .05, y0, o.y1, o.rise - .025)
        g.raum = 4
        g.fenster(w, f, .02, d=-t + .02, frame=None, mat='Eisen', cols=1, rows=1, bar=0, rahmen=.07, glas='GlasHaus', holz='Eisen', **N0)
        g.raum = 0
        z = -t + .02
        if i == 1:                                                 # Schiebetür
            for x in (-.62, 0, .62):
                g.box(w, o.c + x - .025, o.c + x + .025, y0, .86, z - .01, z + .05, 'Eisen', faces='flr', **N0)
            g.box(w, f.a, f.b, .84, .98, z - .01, z + .06, 'Eisen', faces='ftb', **N0)
        else:
            for x in (-.62, .62):
                g.box(w, o.c + x - .015, o.c + x + .015, y0, 1.95, z - .01, z + .03, 'Eisen', faces='flr', **N0)
            g.box(w, f.a, f.b, FUSS, y0 + .16, z - .02, z + .10, 'Eisen', faces='ft', **N0)
            g.box(w, o.c - 1.62, o.c + 1.62, 1.00, 1.03, -.10, -.07, 'Eisen', faces='flrtb', **N0)
            schrift(g, w, o.c, 1.03, .235, 'Staatsschauspiel Dresden' if i == 0 else 'Theaterkasse & Service', -.05, HF, .19, .20)
        # Pendelleuchte hinter dem Glas
        g.box(w, o.c - .20, o.c + .20, 1.28, 1.70, z - .62, z - .30, 'Milchglas', faces='flrtb', **N0)
    for o in tueren:
        g.sweep(ST, o.contour(), [(.0, 0), (0, -.30)], w=w, plane='v', **KS)
        g.rect(w, o.a, o.b, FUSS, o.y1, -.28, 'TuerDunkel', **KP)
        g.box(w, o.c - .015, o.c + .015, FUSS, o.y1, -.28, -.25, 'Eisen', faces='flr', **N0)
    # flache Vorlagen zwischen den Öffnungen, Sockel, Laternen, Schaukästen
    for x in (-6.95, -1.85, 1.85, 6.95):
        s = m + x
        b = .34 if abs(x) < 3 else .40
        g.box(w, s - b, s + b, FUSS, 2.70, 0, .05, ST, faces='flr', **KQ)
        g.box(w, s - b - .05, s + b + .05, FUSS, -.98, .0, .10, ST, faces='flrt', **KT)
        wandlaterne(g, w, s, 1.86, .05)
    for x in (-1.85, 1.85):
        s = m + x
        g.box(w, s - .13, s + .13, -.62, .70, .05, .13, 'Eisen', faces='flrtb', **N0)
        g.rect(w, s - .09, s + .09, -.52, .56, .134, 'SchirmHell', **N0)
    s_ = [0] + [x for o in ops for x in (o.a, o.b)] + [w.L]
    for a, b in zip(s_[::2], s_[1::2]):
        g.box(w, a, b, FUSS, -1.02, 0, .05, ST, faces='flrt', **KT)
    # Gurt mit dunkler Blechrinne, Terrasse, Balustrade mit vier Knaben
    P = [E_(*p) for p in _kreis(RU)]
    g.sweep(ST, P, [(0, 2.60), (.05, 2.63), (.05, 2.72), (.10, 2.78), (.16, 2.90), (.20, 2.92), (.20, 3.02)], caps=False, **KS)
    for x in (-6.95, -1.85, 1.85, 6.95):
        g.box(w, m + x - .42, m + x + .42, 2.60, 2.78, 0, .13, ST, faces='flrtb', **KS)
    g.sweep(RB, P, [(.14, 3.00), (.27, 3.00), (.31, 3.05), (.31, 3.14), (.25, 3.14), (.0, 3.20)], caps=False, **N0)
    deck(g, 'Platten', [E_(*p) for p in _kreis(RU - .02, 25)] + [E_(-25.3, ZE[1] + .1)], 3.17, age=.4, ash=1.0)
    pf = [m + BU.L * q / 90 for q in (-33.2, -8.3, 8.3, 33.2)]
    balustrade4(g, w, .05, w.L - .05, 3.20, .98, -.16, pf, 1.15)
    for s, n in zip(pf, 'dcba'):
        g.box(w, s - .33, s + .33, 4.20, 4.30, -.46, .16, SH, faces='flrtb', **KG)
        figur(g, 'sc_knabe_' + n, w, s, 4.30, -.15, 1.60, SH)
    obergeschoss(g)


def obergeschoss(g):
    w = BO
    s = lambda t: RO * math.radians(90 - t)
    zonen = [(s(82.9), s(64.3)), (s(57.1), s(39.6)), (s(32.3), s(14.1))]
    ops = []
    for a, b in zonen:
        c = (a + b) / 2
        g.raum = 1
        o1 = Op(c, 1.40, 3.24, 5.98)
        g.fenster(w, o1, .26, d=0, frame=[(.17, .0), (.17, .05), (.03, .05), (0, .03)], mat=ST, cols=2, rows=1, bar=.09, rahmen=.06, glas='GlasHaus', holz=HF, **KS)
        ku.verglast(g, w, o1, -.24, 6, [3.24 + 2.74 * i / 7 for i in range(1, 7)], 5.05, .03, HF)
        o2 = Op(c, 1.40, 7.72, 8.90, 'arch', n=18)
        g.fenster(w, o2, .26, d=0, frame=[(.17, .0), (.17, .05), (.03, .05), (0, .03)], mat=ST, cols=2, rows=1, bar=.09, rahmen=.06, glas='GlasHaus', holz=HF, **KS)
        g.raum = 0
        z = -.24
        g.box(w, c - .70, c + .70, 8.80, 8.90, z, z + .06, HF, faces='ftb', **N0)
        vor, g.grp = g.grp, 'nah'
        for q in (-1, 1):
            for x in (.23, .47):
                g.box(w, c + q * x - .012, c + q * x + .012, 7.72, 8.82, z, z + .03, HF, faces='flr', **N0)
        for y in (8.09, 8.45):
            g.box(w, c - .70, c + .70, y - .012, y + .012, z, z + .03, HF, faces='ftb', **N0)
        g.sweep(HF, [(c + .36 * math.cos(t), 8.90 + .36 * math.sin(t)) for t in np.linspace(math.pi, 0, 11)], [(.014, z), (.014, z + .03), (-.014, z + .03), (-.014, z)], w=w, plane='v', **N0)
        for t in np.radians([36, 72, 108, 144]):
            g.tube(HF, [_r(w, c + e * math.cos(t), 8.90 + e * math.sin(t), z + .018) for e in (.36, .67)], .012, 4, **N0)
        g.grp = vor
        ops += [o1, o2]
        # weißes Brüstungsfeld, Steinbänder darüber und darunter, durchgehende Rahmenstäbe
        g.rect(w, c - .68, c + .68, 6.24, 7.44, .012, PW, **KP)
        for y0, y1 in ((6.02, 6.24), (7.44, 7.70)):
            g.box(w, c - .87, c + .87, y0, y1, 0, .055, ST, faces='flrtb', **KS)
        for q in (-1, 1):
            x0, x1 = sorted((c + q * .69, c + q * .87))
            g.box(w, x0, x1, 6.20, 7.50, 0, .045, ST, faces='flr', **KS)
            x0, x1 = sorted((c + q * .875, a if q < 0 else b))
            g.rect(w, x0, x1, 3.20, 8.90, .014, PW, **KW)
        X = np.linspace(c - .875, c + .875, 17)
        n = 17
        f = lambda x: 8.90 + math.sqrt(max(0, .875 ** 2 - (x - c) ** 2))
        for u, v in zip([a] + list(X), list(X) + [b]):
            g.poly(PW, [_r(w, u, f(u) if abs(u - c) <= .875 else 8.90, .014), _r(w, v, f(v) if abs(v - c) <= .875 else 8.90, .014), _r(w, v, 9.96, .014), _r(w, u, 9.96, .014)], n=tuple(_nor(w, (u + v) / 2)), **KW)
        schlussstein(g, w, c, 9.52, 10.00, .44, .28, .05, .4, ST, .02)
    lochwand(g, w, 0, w.L, 3.16, 9.98, ops, d=0, mat=ST, **KQ)
    kanten = [0] + [x for z in zonen for x in z] + [w.L]
    for a, b in zip(kanten[::2], kanten[1::2]):
        g.box(w, a, b, 3.16, 9.98, 0, .07, ST, faces='flr', **KQ)
    P = [E_(*p) for p in _kreis(RO, 25)]
    g.sweep(ST, P, [(.02, 9.88), (.09, 9.92), (.09, 10.00), (.14, 10.06), (.22, 10.14), (.24, 10.24)], caps=False, **KT)
    g.sweep(RB, P, [(.18, 10.22), (.30, 10.22), (.34, 10.27), (.34, 10.35), (.28, 10.35), (0, 10.40)], caps=False, **N0)
    deck(g, 'Blechdeck', [E_(*p) for p in _kreis(RO - .02, 19)] + [E_(-25.3, ZE[1] + .1)], 10.37, age=.4, ash=1.0)
    pf = [s(t) for t in (84.5, 60.7, 36.0, 14.0)]
    balustrade4(g, w, .05, w.L - .05, 10.40, .80, -.15, pf, .84, step=.33)
    for x in pf:
        figur(g, 'sc_vase', w, x, 11.22, -.15, 1.0, SH)


# ---------------------------------------------------------------- Südflügel
def _boden_y(w, s, d=.3):
    x, z = w.xz(s, d)
    return gelaende.belag(x + OX, z + OZ)


def fluegel(g):
    weissgurt(g, UM)
    ku_ = [W_(*UM[i:i + 2]) for i in range(NB, len(UM) - 1)]       # Erdgeschoss
    ko_ = [W_(*UO[i:i + 2]) for i in range(NB, len(UO) - 1)]       # Obergeschosse
    U, V = [[] for _ in ku_], [[] for _ in ko_]

    def ax(i, a, b, **k):
        V[i] += fluegelachse(g, ko_[i], lage(ko_[i], a, b), **k)

    # 0 Eckstück an der Rückseite: eine schmale und eine normale Achse
    ax(0, -26.70, -45.6)
    ax(0, -24.05, -45.6, br=.74)
    w = ku_[0]
    s = lambda a: lage(w, a, -45.6)
    U[0].append(fz(g, w, s(-25.75), 1.20, 2.42, br=.98, reihen=4, bank='breit'))
    U[0].append(ovalfenster(g, w, s(-23.15), 1.70))
    U[0].append(fz(g, w, s(-23.15), -.68, .56, br=.86, reihen=4, bank='breit', raum=2))
    for a in (-24.95, -26.55):
        U[0].append(fz(g, w, s(a), -1.02, -.32, br=.58, fas=.12, reihen=2, spal=3, raum=2))
    # 2 Südwestwand mit vier Achsen, 3 und 7 kurze Rücksprungwände ohne Fenster
    for a in (-29.75, -32.40, -35.05, -37.70):
        ax(2, a, -43.5)
        q = lage(ku_[2], a, -43.5)
        U[2].append(fz(g, ku_[2], q, 1.20, 2.42, br=.98, reihen=4, bank='breit'))
        U[2].append(kellerbogen(g, ku_[2], q))
    # 4 und 8: schmale Rücksprünge mit Ovalfenster und Nebentür
    for i, a, b in ((4, -42.45, -40.36), (8, -42.50, -23.32)):
        ax(i, a, b)
        q = lage(ku_[i], a, b)
        y = _boden_y(ku_[i], q)
        U[i] += [ovalfenster(g, ku_[i], q, 2.00), haustuer(g, ku_[i], q, 1.05, y + .10, 1.02)]
    # 6 Stirnseite mit Kulissentor
    w = ku_[6]
    s = lambda b: lage(w, -44.5, b)
    for b in (-39.05, -35.95, -29.05, -26.10):
        U[6].append(fz(g, w, s(b), .38, 1.60, br=1.06, reihen=4, bank='breit', spal=4))
    U[6].append(kulissentor(g, w, s(-32.55)))
    for b, br in ((-36.40, .98), (-32.55, 1.50), (-28.70, .98)):
        q = lage(ko_[6], -44.5, b)
        V[6] += [fz(g, ko_[6], q, *FS[3], br=br, reihen=5, spal=6 if br > 1.2 else 4)]
        V[6] += [fz(g, ko_[6], q, *FS[2], br=br, quer=.66, reihen=(4, 2), spal=6 if br > 1.2 else 4), fz(g, ko_[6], q, *FS[1], br=br, quer=.66, reihen=(4, 2), spal=6 if br > 1.2 else 4)]
    banner(g, ko_[6])
    # 10 Wand über der Rotunde
    for a in (-39.35, -36.90, -34.35):
        ax(10, a, -20.2, reihen=(1, 2, 3) if a < -33 else (2, 3))
    for i, (u, o) in enumerate(zip(ku_, ko_)):
        yb = min(_boden_y(u, x) for x in (0.2, u.L / 2, u.L - .2)) + (.32 if i not in (4, 8) else .22)
        wandfelder(g, u, 0, u.L, sorted([ab(q, FUSS + .02) if q.y0 < FUSS else q for q in U[i]], key=lambda q: q.c), 0, FUSS, 2.80)
        sockel(g, u, 0, u.L, yb, 0, U[i])
        wandfelder(g, o, 0, o.L, V[i], 0)
    # Fallrohre an den Winkeln
    fallrohr(g, ko_[1], ko_[1].L - .20, 0)
    fallrohr(g, ko_[2], ko_[2].L - .28, 0)
    fallrohr(g, ko_[9], ko_[9].L - 1.9, 0)
    bogen_(g)


def kulissentor(g, w, s):
    """breites Tor der Hinterbühne: zwei graue Flügel mit Glasfeldern, Steinrahmen, darüber schwingt das Gurtgesims auf"""
    o = korb(s, 3.15, FUSS, 1.62, 1.08)
    y0 = _boden_y(w, s) + .06
    d = -.34
    g.sweep(SH, o.contour(), [(.26, 0), (.26, .05), (.06, .07), (0, .03), (0, d)], w=w, plane='v', **KG)
    g.rect(w, o.a, o.b, FUSS, y0 + .02, d + .05, 'Granit', **N0)
    # Flügel als Fläche unter dem Bogen, darauf Rahmen und Glas
    X = s - (o.b - o.a) / 2 * np.cos(np.linspace(0, math.pi, 25))      # außen enger geteilt, dort steigt der Bogen steil
    for u, v in zip(X, X[1:]):
        g.poly(HF, [_r(w, u, y0, d), _r(w, v, y0, d), _r(w, v, o.hi(v), d), _r(w, u, o.hi(u), d)], n=tuple(_nor(w, s)), **KT)
    for q in (-1, 1):
        for c, b in ((q * .50, .58), (q * 1.14, .50)):
            for a0, a1 in ((y0 + 1.15, 1.45), (1.58, 2.42 if abs(c) < 1 else 2.05)):
                x0, x1 = s + c - b / 2, s + c + b / 2
                g.raum = 2
                g.rect(w, x0, x1, a0, a1, d + .012, 'GlasHaus', **N0)
                g.raum = 0
                g.sweep(HF, [(x0, a0), (x0, a1), (x1, a1), (x1, a0)], [(.05, d), (.05, d + .035), (0, d + .035), (0, d + .012)], w=w, plane='v', closed=True, **KT)
                for i in (1, 2):
                    g.box(w, x0 + (x1 - x0) * i / 3 - .010, x0 + (x1 - x0) * i / 3 + .010, a0, a1, d + .012, d + .03, HF, faces='flr', **N0)
                n = int((a1 - a0) / .26)
                for i in range(1, n):
                    y = a0 + (a1 - a0) * i / n
                    g.box(w, x0, x1, y - .010, y + .010, d + .012, d + .03, HF, faces='ftb', **N0)
            g.sweep(HF, [(s + c - b / 2, y0 + .16), (s + c - b / 2, y0 + .98), (s + c + b / 2, y0 + .98), (s + c + b / 2, y0 + .16)], [(.03, d), (.02, d + .03), (0, d + .005)], w=w, plane='v', closed=True, **KT)
    g.box(w, s - .012, s + .012, y0, o.top, d, d + .02, 'Eisen', faces='flr', **N0)
    # aufschwingendes Gesims
    A = np.linspace(-1, 1, 25)
    P = [(s + 2.35 * a, 2.95 + .86 * (math.cos(a * math.pi) + 1) / 2) for a in A]
    g.sweep(PW, P, [(.20, 0), (.20, .16), (.12, .16), (.06, .11), (-.02, .06), (-.20, .03), (-.22, 0)], w=w, plane='v', caps=True, **KG)
    g.sweep(RB, P, [(.215, -.05), (.215, .172), (.17, .172)], w=w, plane='v', **N0)
    for a, b in zip(P, P[1:]):                                     # Putzfläche zwischen altem Gurt und Schwung
        g.poly(PW, [_r(w, a[0], 2.70, .02), _r(w, b[0], 2.70, .02), _r(w, b[0], b[1], .02), _r(w, a[0], a[1], .02)], n=tuple(_nor(w, s)), **KP)
    schlussstein(g, w, s, 2.66, 3.36, .52, .36, .08, .3, SH, .02)
    # Rammschutzrohre unter den Fenstern
    for a, b in ((s - 7.2, s - 2.6), (s + 2.6, s + 7.2)):
        g.tube('Zink', [_r(w, a, -.72, .16), _r(w, b, -.72, .16)], .03, 6, **N0)
        for x in np.linspace(a + .3, b - .3, 4):
            g.tube('Zink', [_r(w, x, -.72, .16), _r(w, x, -.72, 0)], .018, 5, **N0)
    return o


def banner(g, w):
    """drei Spannbanner des Spielplans zwischen Rohren, oben und unten Halter; eigene neutrale Beschriftung"""
    s = lambda b: lage(w, -44.5, b)
    for b0, b1, y0, y1 in ((-39.6, -37.6, 3.95, 11.05), (-36.1, -29.0, 4.10, 11.05), (-27.5, -25.5, 3.95, 11.05)):
        a, b = s(b0), s(b1)
        n = max(2, int((b - a) / .6))
        S_ = np.linspace(a, b, n + 1)
        Y = np.linspace(y0, y1, 9)
        V = np.array([[_r(w, x, y, .34 + .03 * math.sin(1.7 * x + .9 * y) * math.sin(math.pi * (y - y0) / (y1 - y0))) for y in Y] for x in S_])
        N = np.broadcast_to(_nor(w, a), V.shape)
        uv = np.stack(np.meshgrid(S_, Y, indexing='ij'), -1)
        g.grid('BannerGelb', V, N, uv, age=.2, ash=0)
        g.grid('BannerGelb', V[::-1] - _nor(w, a) * .012, -N, uv, age=.2, ash=0)
        for y in (y0, y1):
            g.tube('Zink', [_r(w, a - .10, y, .33), _r(w, b + .10, y, .33)], .028, 6, **N0)
            for x in np.linspace(a + .15, b - .15, 2 if b - a < 3 else 4):
                g.tube('Zink', [_r(w, x, y, .33), _r(w, x, y, 0)], .02, 5, **N0)
    m = s(-32.55)
    for y, t, h in ((9.55, 'SPIELZEIT', 1.0), (8.35, '2026/27'.replace('/', '-'), .62), (6.2, 'PREMIEREN', .55), (5.45, 'KONZERTE', .55), (4.7, 'GESPRÄCHE', .55)):
        schrift(g, w, m, y, h, t, .385, 'Eisen', .16, .22)
    # Strahlerarme unter der Traufe
    for x in np.linspace(1.2, w.L - 1.2, 12):
        g.tube('Zink', [_r(w, x, 13.12, .05), _r(w, x, 13.30, .55), _r(w, x, 13.22, .95)], .022, 5, **N0)
        g.box(w, x - .10, x + .10, 13.02, 13.22, .88, 1.06, 'Zink', **N0)


def bogen_(g):
    """Treppenhausbogen: auf halber Höhe versetzte Fenster, Bühneneingang unter der Blechtonne"""
    u, o = W_(*UM[:NB + 1], glatt=True), W_(*UO[:NB + 1], glatt=True)
    m = u.L * .505
    t = o.L * .505
    ops = [fz(g, o, t, 3.36, 4.55, br=1.0, quer=.62, reihen=(3, 2), bank=None), fz(g, o, t, 6.10, 7.82, br=1.0, quer=.64, reihen=(4, 2)), fz(g, o, t, 9.28, 11.0, br=1.0, quer=.64, reihen=(4, 2))]
    for y in (8.02, 11.2):
        blendbogen(g, o, t, y, .50, 0) if y < 10 else None
    wandfelder(g, o, 0, o.L, ops, 0)
    y0 = _boden_y(u, m) + .12
    d = haustuer(g, u, m, 1.28, y0, .74)
    wandfelder(g, u, 0, u.L, [d], 0, FUSS, 2.80)
    sockel(g, u, 0, u.L, y0 + .22, 0, [d])
    # Blechtonne: Kreisbogen quer, 2 m Ausladung, seitlich offen, Trägerrahmen
    A = np.linspace(0, math.pi, 17)
    r, h, L = 1.12, .92, 2.05
    E = np.linspace(-.1, L, 5)
    for q, e in ((1, 0), (-1, -.03)):
        V = np.array([[_r(u, m + (r + e) * math.cos(a), .92 + (h + e) * math.sin(a), x) for x in E] for a in A])
        c = np.array([_r(u, m, .92, x) for x in E])
        N = q * (V - c[None])
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        V = V if q > 0 else V[:, ::-1]
        N = N if q > 0 else N[:, ::-1]
        g.grid(RB, V, N, np.stack(np.meshgrid(A, E, indexing='ij'), -1), **N0)
    for x in (.02, L * .5, L):
        g.tube('Eisen', [_r(u, m + r * math.cos(a), .92 + h * math.sin(a), x) for a in A], .035, 5, **N0)
    for q in (-1, 1):
        g.tube('Eisen', [_r(u, m + q * r, .92, -.05), _r(u, m + q * r, .92, L)], .035, 5, **N0)
        g.tube('Eisen', [_r(u, m + q * r, .90, L * .9), _r(u, m + q * r, .30, .06)], .02, 5, **N0)
    fallrohr(g, o, .30, 0)


# ---------------------------------------------------------------- Dächer
def gefast(R, e, zu=False):
    """wie versatz, die abgeschrägten Hausecken laufen nach oben in einen einzigen Grat zusammen"""
    F = schaulib.FASEN
    S = [p for i, p in enumerate(R) if i not in F[1::2]]
    pos = [i for i in range(len(R)) if i not in F[1::2]]
    for i, j in zip(F[::2], F[1::2]):                              # Schnittpunkt der beiden Hauptfluchten
        a, b, c, d = [np.array(R[q], float) for q in (i - 1, i, j, j + 1)]
        u, v = b - a, d - c
        t = ((c - a)[0] * v[1] - (c - a)[1] * v[0]) / (u[0] * v[1] - u[1] * v[0])
        S[pos.index(i)] = tuple(a + t * u)
    V = versatz(S, e, zu)
    out = []
    for q, i in enumerate(pos):
        if i in F[::2]:
            p, a, c = [np.array(V[q + o_]) for o_ in (0, -1, 1)]
            l = max(0.0, .58 + .586 * e)
            out += [tuple(p + l * (a - p) / np.linalg.norm(a - p)), tuple(p + l * (c - p) / np.linalg.norm(c - p))]
        else:
            out.append(V[q])
    return out


def dach(g):
    traufe(g, UO)
    R = [(-12.6, -43.0)] + UO[:-1] + [(-18.8, UO[-1][1])]
    schaulib.FASEN[:] = [i for i, p in enumerate(R) if min(math.dist(p, q) for q in UO[NB + 5:NB + 9]) < .01]
    k = steil(g, R, fase=gefast)
    f = gefast(R, -4.60)
    y0, y1 = KNICK + .07, 20.8
    n = len(R)
    for i in range(n - 1):
        if math.dist(k[i], k[i + 1]) < .02:
            continue
        patch(g, h_(*k[i], y0), h_(*k[i + 1], y0), h_(*f[i], y1), h_(*f[i + 1], y1), m=5, alt=.34)
    # innen fällt der First nur eine Stufe zum Flachdach; Bogenpunkte laufen dort zusammen, ein gerader Zug genügt
    inn = gefast(R, -5.10)
    j = [0] + list(range(NB + 1, n))
    fi, ii = [f[q] for q in j], [inn[q] for q in j]
    for a, b, c, d in zip(fi, fi[1:], ii, ii[1:]):
        if math.dist(a, b) < .02:
            continue
        patch(g, h_(*b, y1), h_(*a, y1), h_(*d, FI), h_(*c, FI), m=1, alt=.40)
    for i in range(1, n - 1):
        p, q, s = [np.array(R[i + e], float) for e in (-1, 0, 1)]
        t0, t1 = (q - p) / np.linalg.norm(q - p), (s - q) / np.linalg.norm(s - q)
        c = t0[0] * t1[1] - t0[1] * t1[0]
        if i in schaulib.FASEN:
            c = -1.0 if i in schaulib.FASEN[::2] else 0.0
        A, B = h_(*k[i], y0 + .02), h_(*f[i], y1 + .02)
        if c < -.3:
            first(g, A, B)
        elif c > .3:
            g.tube(RB, [A, B], .07, 5, **N0)
    for a, b in zip(f, f[1:]):
        if math.dist(a, b) > .3:
            first(g, h_(*a, y1 + .03), h_(*b, y1 + .03))
    # zwischen dem gebogenen First am Rundbau und dem geraden Flachdachrand
    p, q = np.array(fi[0]), np.array(fi[1])
    t = (q - p) / np.dot(q - p, q - p)
    o = [tuple(p + (q - p) * min(1.0, max(0.0, float(np.dot(np.array(v) - p, t))))) for v in f[:NB + 2]]
    for i in range(NB + 1):
        if math.dist(o[i], o[i + 1]) > .02 or math.dist(f[i], f[i + 1]) > .02:
            patch(g, h_(*f[i], y1), h_(*f[i + 1], y1), h_(*o[i], y1 + .01), h_(*o[i + 1], y1 + .01), m=1, alt=.40)
    technikhof(g, ii)
    # Gauben
    ko_ = [W_(*UO[i:i + 2]) for i in range(NB, len(UO) - 1)]
    for a in (-39.0, -36.4, -33.8):
        schleppgaube(g, ko_[10], lage(ko_[10], a, -20.2), 0)
    for a in (-29.6, -33.0, -36.6):
        schleppgaube(g, ko_[2], lage(ko_[2], a, -43.5), 0)
    schleppgaube(g, ko_[0], lage(ko_[0], -25.3, -45.6), 0, br=1.50, doppel=True)
    bogengaube(g, ko_[6], lage(ko_[6], -44.5, -32.40), 0, h=1.84)
    o = W_(*UO[:NB + 1], glatt=True)
    schiefzylinder(g, o, o.L * .40, 15.30, .46, md(15.3) - 1.0, md(14.85) + .10)
    zwischentrakt(g, -1, -24.95)
    w = W_((-25.15, -20.20), (-25.15, -13.0))
    traufe(g, [(-25.15, -20.20), (-25.15, -13.95)])
    # Wandstück oberhalb der Rotunde bis zum Vorderhaus
    wandfelder(g, w, 0, 6.3, [], 0, 3.1, YT + .05)


FI = 20.45                                                         # Flachdach des Südflügels
SA, SB, SV, SK, SH_, SF = -31.30, -21.60, -25.50, -30.90, -38.0, 13.85 # Technikhof: links, rechts, vorn, Fuß der Schräge, hinten, Boden


def technikhof(g, rand):
    """Flachdach des Südflügels mit dem abgesenkten Technikhof und zwei Rückkühlern (Befliegung und Luftbild 2024)"""
    D = [p for p in rand if p[0] < -16.7] + [(-16.6, rand[-1][1]), (-16.6, rand[0][1])]
    L = [E_(*p) for p in ((SA, SV), (SB, SV), (SB, SH_), (SA, SH_))]
    deck(g, 'Blechdeck', [E_(*p) for p in D], FI, [L], age=.4, ash=1.0)
    y = 17.10
    patch(g, h_(SB, SK, y), h_(SA, SK, y), h_(SB, SV, FI), h_(SA, SV, FI), m=4, alt=.42)
    k = dict(age=.55, ash=0)
    g.poly(PW, [h_(SA, SV, FI), h_(SA, SK, FI), h_(SA, SK, y)], n=(T_[0], 0, T_[1]), **k)
    g.poly(PW, [h_(SB, SV, FI), h_(SB, SK, FI), h_(SB, SK, y)], n=(-T_[0], 0, -T_[1]), **k)
    for a, b, y1 in (((SA, SK), (SA, SH_), FI), ((SA, SH_), (SB, SH_), FI), ((SB, SH_), (SB, SK), FI), ((SB, SK), (SA, SK), y)):
        w = W_(a, b)                                                # Blick in den Hof
        g.rect(w, 0, w.L, SF, y1, 0, PW, **k)
    deckel(g, [(SA, SK), (SB, SK), (SB, SH_), (SA, SH_)], SF)
    kiste = lambda a0, a1, b0, b1, y0, y1, mat='Zink', f='flrt': g.box(W_((a0, b1), (a1, b1)), 0, a1 - a0, y0, y1, b0 - b1, 0, mat, faces=f, **N0)
    def voll(a0, a1, b0, b1, y0, y1, mat='Zink'):
        kiste(a0, a1, b0, b1, y0, y1, mat)
        r = W_((a1, b0), (a0, b0))
        g.rect(r, 0, r.L, y0, y1, 0, mat, **N0)
    voll(-33.4, -28.3, -37.4, -31.2, FI + .10, FI + .24, 'Zink')
    for i in range(3):                                             # Träger über dem Hof
        voll(-31.4, -28.4, -36.9 + 2.7 * i, -36.7 + 2.7 * i, FI - .12, FI + .10, 'Eisen')
        voll(-28.6, -28.4, -36.9 + 2.7 * i, -36.7 + 2.7 * i, SF, FI + .10, 'Eisen')
    for b0, b1 in ((-37.2, -34.5), (-34.1, -31.4)):
        voll(-33.2, -28.6, b0, b1, FI + .42, FI + 2.0, PW)
        for a in (-33.0, -31.0, -29.0):
            voll(a - .12, a + .12, b0 + .2, b1 - .2, FI + .24, FI + .42, 'Eisen')
        for i in range(3):
            for e in (-.62, .62):
                x, _, z = h_(-32.4 + 1.5 * i, (b0 + b1) / 2 + e, 0)
                g.lathe('Eisen', (x, z), [(.50, FI + 2.0), (.50, FI + 2.10), (.44, FI + 2.10), (.44, FI + 2.03), (.0, FI + 2.03)], 12, **N0)
    for a, b, r in ((-26.6, -32.2, .34), (-25.4, -36.4, .28)):      # Lüftungskanäle im Hof
        g.tube('Zink', [h_(-29.0, b, FI - .7), h_(a - .6, b, FI - .7), h_(a, b, FI - 1.3), h_(a, b, SF)], r, 10, **N0)
    voll(-24.6, -22.4, -36.8, -34.9, SF, SF + 1.5)
    voll(-23.6, -22.2, -33.4, -31.6, SF, SF + 1.1)
    voll(-19.4, -18.7, -33.3, -32.6, FI, FI + 2.4)


def kollision(g):
    g.kol(ring(*[p for p in UM], (-15.3, -24.0), (-25.3, -24.0)), -3, 17)
    g.kol(ring(*_kreis(RU, 13), (-25.3, -20.3)), -3, 4.15)
    g.kol(ring(*_kreis(RO, 9), (-25.3, -20.3)), 3, 11.1)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.2, 0), (16.0, .6), (24.0, .5)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    rotunde(g)
    fluegel(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts: weißes Flutlicht auf Flügel und Vorderhauswand, warmes Licht aus den Bögen der Rotunde"""
    q = [((*h_(-51.5, b, -1.2),), 420.0) for b in (-37.5, -32.0, -26.5)]
    q += [((*h_(a, -51.0, -1.2),), 300.0) for a in (-38.0, -31.0, -24.0)]
    q += [((*h_(-31.0, -10.4, 4.4),), 60.0), ((*h_(-34.6, -14.0, 4.4),), 60.0), ((*h_(-36.8, -17.8, 4.4),), 140.0), ((*h_(-28.0, -9.6, 4.4),), 120.0)]
    return q
