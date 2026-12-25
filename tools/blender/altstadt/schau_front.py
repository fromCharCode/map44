"""Schauspielhaus, Vorderhaus an der Ostra-Allee: Arkadengang, Mittelrisalit mit Attika und Giebelgruppe, Seitenteile, Dächer.

Gebaut 1911 bis 1913 nach William Lossow und Max Hans Kühne. Heutiger Zustand: weißer Putz, ockerfarbener Sandstein am Mittelbau.
"""
import lmlib
from schaulib import *
from schaulib import _r, _nor
from terrassenlib import platte
import gelaende

INFO = {"file": "schau_front.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 34.0, "zelle": 24.0, "boden": -1.6, "flut": .8,
        "notes": "Schauspielhaus, Vorderhaus: Grundriss LoD2, Achsen und Höhen aus gelösten Fotos, Dächer nach Luftbild; Nordseite gespiegelt ergänzt."}
AS, AN = -25.30, 25.30                                             # Seitenwände des Vorderhauses
HF_ = W_((AS, 0), (AN, 0))                                         # Hauptfront; s = a - AS
SW_ = W_((AS, -14.0), (AS, 0))                                     # Wand zum Postplatz; s = b + 14
NW_ = W_((AN, 0), (AN, -14.0))                                     # Nordwand; s = -b
R0, R1 = M - 14.75, M + 14.75                                      # Mittelrisalit
P_ = lambda a: a - AS
DP, DF = .36, .06                                                  # Pfeilerflucht und Feldflucht des Risalits
FX_S, FX_N = (-22.80, -19.75, -16.65), (16.05, 19.12, 22.18)
BO_S, BO_N = (-21.55, -17.90), (17.30, 21.00)
YB, BI = 1.16, 5.28                                                # Kämpfer der Bögen, Tiefe des Arkadengangs
_blick = lambda a, b, y: h_(a, b, y)


def _an(e, z, f, su=(118, 40)):
    x = lambda q: (h_(*q)[0] + OX, q[2], h_(*q)[2] + OZ)
    return (x(e), x(z), f, su)


ANSICHTEN = {
    'foto57': _an((-25.6, 60.5, 10.9), (-10.5, 0, 12.6), 56), 'risalit': _an((M, 30, 4), (M, 0, 9.5), 62), 'mitte': _an((-6, 22, 3), (0, 0, 12.5), 50),
    'postplatz': _an((-48, 14, .4), (-22, 0, 7.5), 60), 'gang': _an((-23.6, -3.8, .2), (0, -3.0, .4), 72), 'gang2': _an((-13.0, -1.6, .2), (-7.5, -5.2, .3), 78),
    'arkade': _an((-22, 9, .1), (-14, 0, 1.4), 62), 'seite': _an((-20, 14, 5), (-20, 0, 9.0), 58), 'giebel': _an((2, 14, 16), (M, 0, 18.2), 46),
    'luft': _an((-52, 40, 42), (-2, -10, 14), 46), 'nord': _an((50, 30, 6), (22, 0, 8), 48), 'foto27': _an((3, 44, 5), (0, 0, 10), 62), 'fenster': _an((M + 1, 12, 9), (M, 0, 8.4), 50),
}


# ---------------------------------------------------------------- Arkadengang
def _hoehe(x, z):
    return gelaende.belag(x + OX, z + OZ)


def arkade(g):
    w = HF_
    ops_s = [korb(P_(a), 2.06, FUSS, YB, .74) for a in BO_S]
    ops_m = [korb(P_(a), 2.10, FUSS, YB, .78) for a in AX]
    ops_n = [korb(P_(a), 2.06, FUSS, YB, .74) for a in BO_N]
    for s0, s1, ops, d in ((0, P_(R0), ops_s, 0.0), (P_(R0), P_(R1), ops_m, DP), (P_(R1), w.L, ops_n, 0.0)):
        g.panel(w, s0, s1, FUSS, 2.80, ops, d=d, mat=ST, **KQ)
        for o in ops:
            c = o.contour()
            g.sweep(ST, c, [(0, d), (-.05, d - .05), (-.05, -.62), (.03, -.62)], w=w, plane='v', fest=True, **KS)      # gefaste Laibung bis zur Innenwand
            # Keilsteine zeichnen sich nur durch feine Fugen ab, der Schluss steht leicht vor
            schlussstein(g, w, o.c, o.top + .02, 2.72, .52, .34, .05, .40, ST, d)
        kanten = [s0] + [x for o in ops for x in (o.a, o.b)] + [s1]
        for a, b in zip(kanten[::2], kanten[1::2]):                # Sockel der Pfeiler
            e = .05
            g.sweep('Granit', [(a - (e if a > s0 else 0), -.60), (a - (e if a > s0 else 0), d + e), (b + (e if b < s1 else 0), d + e), (b + (e if b < s1 else 0), -.60)][::1],
                    [(0, FUSS), (0, -1.02), (-.03, -.98), (-.05, -.98)], w=w, caps=False, **N0)
        g.sweep(ST, [(s0, d), (s1, d)], [(0, 2.62), (.05, 2.66), (.05, 2.76), (.12, 2.82), (.15, 2.92), (.24, 2.98), (.26, 3.09), (.02, 3.15)], w=w, caps=True, **KT)
        g.sweep('Zink', [(s0, d), (s1, d)], [(.27, 3.07), (.27, 3.11), (0, 3.18)], w=w, **N0)
    for s in (P_(R0), P_(R1)):
        q = (s, 0) if s < w.L / 2 else (s, DP)
        g.sweep(ST, [q, (s, DP if s < w.L / 2 else 0)], [(0, FUSS), (0, 3.12)], w=w, smooth=False, **KS)
    # Seitenwände des Erdgeschosses: Segmentbogen des Gangs, Postplatzseite mit Tafel und Laterne
    for w_, inv in ((SW_, False), (NW_, True)):
        c = (14.0 - 3.18) if not inv else 3.18
        o = korb(c, 4.10, FUSS, 1.42, .80)
        g.panel(w_, 0, w_.L, FUSS, 2.80, [o], d=0, mat=ST, **KQ)
        g.sweep(ST, o.contour(), [(0, 0), (-.05, -.05), (-.05, -.72), (.03, -.72)], w=w_, plane='v', fest=True, **KS)
        schlussstein(g, w_, c, o.top + .02, 2.72, .60, .42, .05, .40, ST)
        g.sweep(ST, [(0, 0), (w_.L, 0)], [(0, 2.62), (.05, 2.66), (.05, 2.76), (.12, 2.82), (.15, 2.92), (.24, 2.98), (.26, 3.09), (.02, 3.15)], w=w_, caps=True, **KT)
        g.sweep('Zink', [(0, 0), (w_.L, 0)], [(.27, 3.07), (.27, 3.11), (0, 3.18)], w=w_, **N0)
        for a, b in ((0, o.a), (o.b, w_.L)):
            g.box(w_, a, b, FUSS, -1.0, 0, .05, 'Granit', faces='flrt', **N0)
    flaeche(g, SW_, 14 - 8.20, 14 - 6.90, 1.10, 1.62, 0, .03, N0, 'flrtb', 'Bronze')
    wandlaterne(g, SW_, 14 - 6.05, 2.02)
    # Pfeilerlaternen des Risalits
    for k in range(8):
        wandlaterne(g, w, P_(M - 13.3 + 3.8 * k), 1.62, DP)
    gang(g)


def gang(g):
    """Innenseite: weißes Stichkappengewölbe mit Gurtbögen, Sandsteinwand mit Türen und Schaukästen, Plattenboden, Hängelaternen"""
    vw = W_((AS, -BI), (AN, -BI))                                  # Rückwand, Blick zur Straße
    iw = W_((AN, -.62), (AS, -.62))                                # Innenseite der Pfeilerwand
    joche = [AS + .9] + [-19.72, R0 + .1] + [M + 3.8 * k for k in np.arange(-2.5, 3)] + [R1 - .1, 19.15] + [AN - .9]
    ka = .62                                                       # Kämpferhöhe des Gewölbes
    # Rückwand
    tueren = [(a, 1.90, 'arch' if i % 2 == 0 else 'seg') for i, a in enumerate(AX)]
    ops = []
    g.raum = 1
    for i, (a, br, art) in enumerate(tueren):
        o = Op(P_(a), 1.62, FUSS, 1.00, 'seg', .50)
        ops.append(o)
        z = -.42
        y0 = _hoehe(*E_(a, -BI)) + .16
        g.box(vw, o.a, o.b, FUSS, y0, z, .02, 'Granit', faces='ft', **N0)
        for q in (-1, 1):
            c = o.c + q * .405
            f = Op(c, .54, y0 + .52, .98)
            g.panel(vw, c - .405, c + .405, y0, 1.62, [f], z, 'TuerDunkel', **KP)
            g.fenster(vw, f, .05, d=z, frame=[(.05, 0), (.05, .02), (0, .01)], mat='TuerDunkel', cols=2, rows=4, bar=.03, rahmen=.02, glas='GlasHaus', holz='Eisen', **N0)
            g.scheibe(vw, o.c + q * .09, y0 + 1.05, [(.045, z), (.045, z + .06), (0, z + .08)], 8, 'Messing', **N0)
        g.box(vw, o.c - .035, o.c + .035, y0, 1.50, z, z + .05, 'TuerDunkel', faces='flr', **N0)
        g.sweep(ST, o.contour(), [(0, 0), (0, z)], w=vw, plane='v', **KS)
    for a in BO_S + BO_N:                                          # Fenster der Seitenteile
        o = Op(P_(a), 1.50, -.55, 1.10, 'seg', .36)
        g.fenster(vw, o, .30, frame=[(.12, 0), (.12, .03), (0, .02)], mat=ST, cols=2, rows=3, bar=.05, rahmen=.06, glas='GlasHaus', holz='Eisen', **KS)
        ops.append(o)
    g.raum = 0
    g.panel(vw, .72, vw.L - .72, FUSS, 2.86, ops, 0, ST, **KQ)
    g.box(vw, .72, vw.L - .72, FUSS, -1.12, 0, .06, 'Granit', faces='ft', **N0)
    # Pfeilervorlagen, Schaukästen und Prellsteine
    for a in joche:
        for w_, s in ((vw, P_(a)), (iw, AN - a)):
            g.box(w_, s - .42, s + .42, FUSS, ka - .16, 0, .14, ST, faces='flr', **KQ)
            g.sweep(ST, [(s - .42, 0), (s - .42, .14), (s + .42, .14), (s + .42, 0)], [(0, ka - .20), (.03, ka - .18), (.03, ka - .10), (.07, ka - .05), (.07, ka)], w=w_, caps=True, **KS)
            g.box(w_, s - .46, s + .46, FUSS, -1.02, .02, .19, 'Granit', faces='flrt', **N0)
    for a, b in zip(joche, joche[1:]):
        for c in ((a * .72 + b * .28), (a * .28 + b * .72)):
            if min(abs(c - x) for x in AX + list(BO_S) + list(BO_N)) > 1.02 and min(abs(c - x) for x in joche) > .80:
                s = P_(c)
                g.box(vw, s - .30, s + .30, -.52, .56, .01, .10, 'Eisen', faces='flrtb', **N0)
                g.rect(vw, s - .24, s + .24, -.44, .48, .104, 'SchirmHell', **N0)
    for a in [x + e for x in AX for e in (-1.16, 1.16)]:
        x = P_(a)
        yb = _hoehe(*E_(a, -BI + .3))
        g.box(vw, x - .20, x + .20, yb - .2, yb + .52, .02, .46, 'Granit', faces='flrt', **N0)
    # Schildwände und Gewölbe: Korbbogentonne quer, darin je Joch eine Stichkappe zu Bogen und Tür
    b0, b1 = -.62, -BI
    m, r, h = (b0 + b1) / 2, (b0 - b1) / 2, 1.92
    nt = 7 if lmlib.FLACH else 13 if lmlib.GROB else 25
    th = np.linspace(0, math.pi, nt)
    prof = [(m + r * math.cos(t), ka + h * math.sin(t) ** .80) for t in th]
    for a, b in zip(joche, joche[1:]):
        n = 4 if lmlib.GROB else 8
        A = np.linspace(a, b, n + 1)
        c, l = (a + b) / 2, (b - a) / 2
        V = np.zeros((n + 1, nt, 3))
        for i, x in enumerate(A):
            u = (x - c) / l
            stich = ka + 1.55 * math.sqrt(max(0, 1 - u * u)) ** .9  # Kappe steigt quer zur Tonne
            for j, (q, y) in enumerate(prof):
                V[i, j] = h_(x, q, max(y, min(stich, ka + 1.55)))
        N = np.zeros_like(V)
        dU, dV = np.gradient(V, axis=0), np.gradient(V, axis=1)
        N = np.cross(dU, dV)
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        N *= np.where(N[..., 1:2] > 0, -1, 1)
        g.grid(PW, V, N, np.stack(np.meshgrid(A, th, indexing='ij'), -1), age=.22, ash=0)
        # Schildbögen über den Öffnungen schließen die Kappen an die Wände an
        for q, n_ in ((b0, -1), (b1, 1)):
            for i in range(n):
                y0, y1 = V[i, 0 if q == b0 else -1, 1], V[i + 1, 0 if q == b0 else -1, 1]
                yy = 2.0 if q == b0 else 2.86
                if max(y0, y1) < yy and q == b0:
                    continue
        # Hängelaterne
        x, z = E_(c, m)
        g.tube('Eisen', [(x, 2.52, z), (x, 2.05, z)], .014, 5, **N0)
        g.lathe('Eisen', (x, z), [(.02, 2.10), (.10, 2.04), (.12, 1.98), (.21, 1.94), (.21, 1.90)], 12, **N0)
        g.lathe('Milchglas', (x, z), [(.0, 1.30), (.12, 1.33), (.175, 1.42), (.185, 1.90)], 12, **N0)
        g.lathe('Eisen', (x, z), [(.19, 1.40), (.205, 1.40), (.205, 1.45), (.19, 1.45)], 12, **N0)
        for i in range(12):
            t = 2 * math.pi * i / 12
            e = np.array([math.cos(t), math.sin(t)])
            g.tube('Eisen', [(x + .195 * e[0], 1.42, z + .195 * e[1]), (x + .215 * e[0], 1.90, z + .215 * e[1]), (x + .25 * e[0], 2.03, z + .25 * e[1])], .010, 4, **N0)
        g.lathe('Eisen', (x, z), [(.0, 1.24), (.03, 1.27), (.02, 1.31)], 6, **N0)
    for a in joche:                                                # Gurtbögen
        e = .42
        for s in (-1, 1):
            pts = [h_(a + s * e, q, y - .13) for q, y in prof]
            up = [h_(a + s * e, q, y + .20) for q, y in prof]
            for i in range(nt - 1):
                g.poly(PW, [pts[i], pts[i + 1], up[i + 1], up[i]], n=(T_[0] * s, 0, T_[1] * s), **KP)
        V = np.array([[h_(a + s * e, q, y - .13) for q, y in prof] for s in (-1, 1)])
        t = np.stack([-np.cos(th), -np.sin(th)], 1)
        N = np.broadcast_to(np.array([[N_[0] * -math.cos(x), -math.sin(x) - .15, N_[1] * -math.cos(x)] for x in th])[None], V.shape)
        N = N / np.linalg.norm(N, axis=-1, keepdims=True)
        g.grid(PW, V, N, np.stack(np.meshgrid([0, .84], th, indexing='ij'), -1), age=.24, ash=0)
    # Pfeilerinnenseite über den Bögen bis zum Gewölbe
    ops = [korb(AN - a, 2.06, FUSS, YB, .74) for a in BO_S + tuple(AX) + BO_N]
    g.panel(iw, .72, iw.L - .72, FUSS, 2.75, sorted(ops, key=lambda o: o.c), 0, ST, **KQ)
    # Boden folgt dem Gehweg
    n = 26
    X = np.linspace(AS + .02, AN - .02, n + 1)
    Y = np.linspace(.02 - BI, .30, 7)
    V = np.array([[(*E_(a, b),) for b in Y] for a in X])
    H = np.array([[_hoehe(*p) + .035 for p in z] for z in V])
    g.grid('Gehweg', np.stack([V[..., 0], H, V[..., 1]], -1), np.broadcast_to([0, 1.0, 0], V.shape[:2] + (3,)), np.stack(np.meshgrid(X, Y, indexing='ij'), -1), age=.45, ash=1.0)


# ---------------------------------------------------------------- Seitenteile
def achse(g, w, s, d, girl=True, blind=False):
    """Normalachse des Vorderhauses: drei Fenster, Muschel, Tuchgehänge, Rosette; blind = Inschrifttafel statt der unteren Fenster"""
    ops = []
    if not blind:
        ops.append(fz(g, w, s, *FF[1], d=d, br=1.02, fas=.13, quer=.70, reihen=(4, 2), bank='breit', raum=1))
        ops.append(fz(g, w, s, *FF[2], d=d, br=1.02, fas=.14, reihen=5))
    else:
        g.sweep(SH, [(s - .82, d), (s + .82, d)], [(.02, 3.83), (.06, 3.85), (.13, 3.92), (.13, 3.97), (.0, 3.99)], w=w, caps=True, **KG)
        flaeche(g, w, s - .82, s + .82, 8.05, 9.92, d, d + .035, KG, 'flrtb', SH)
        for y, t, h in ((9.42, 'Erbaut', .15), (9.22, 'unter der', .13), (9.02, 'Regierung', .13), (8.74, 'KÖNIG', .13), (8.53, 'FRIEDRICH AUGUSTS III.', .095), (8.34, 'in den Jahren 1911-1913', .10)):
            schrift(g, w, s, y, h, t, d + .040, SH, .17, .22, .75)
        vor, g.grp = g.grp, 'nah'
        for q in (-1, 1):                                          # Lorbeerstäbe an den Rändern
            for i in range(7):
                g.scheibe(w, s + q * .60, 9.60 - .13 * i, [(.062 - .003 * i, d + .035), (.045, d + .075), (0, d + .085)], 7, SH, sq=(1.0, 1.35), **KG)
        g.grp = vor
    ops.append(fz(g, w, s, *FF[3], d=d, br=1.02, fas=.14, reihen=3, raum=0))
    figur(g, 'sc_rosette', w, s, 3.58, d, .92)
    figur(g, 'sc_muschel', w, s, 9.92, d, 1.02)
    if girl:
        figur(g, 'sc_gehaenge', w, s, 11.90, d, .98)
    # flache Leiste rahmt die Achse und trägt über dem zweiten Fenster die Muschel
    for q in (-1, 1):
        x0, x1 = sorted((s + q * .83, s + q * .90))
        flaeche(g, w, x0, x1, 7.55 if not blind else 3.99, 10.06, d, d + .025, KP, 'flrt')
        x0, x1 = sorted((s + q * .62, s + q * .90))
        flaeche(g, w, x0, x1, 9.98, 10.06, d, d + .035, KP, 'flrtb')
    putzfeld(g, w, s, 1.36, 6.52, 7.92, d)
    return ops


def seitenteile(g):
    d = -.15
    for X, s0, s1 in ((FX_S, -d, P_(R0)), (FX_N, P_(R1), HF_.L + d)):   # an den Hausecken nur bis zur zurückgesetzten Seitenwand
        ops = [o for a in X for o in achse(g, HF_, P_(a), d)]
        wandfelder(g, HF_, s0, s1, ops, d)
        K = [s0 - 1.1] + [P_(a) for a in X] + [s1 + 1.1]
        for u, v in zip(K, K[1:]):                                 # breite Putzlisenen zwischen den Achsen
            a, b = max(s0, u + 1.08), min(s1, v - 1.08)
            if b - a > .15:
                lisene(g, HF_, a, b, YG, 13.0, d)
    ops = []
    for b, blind in ((-11.75, False), (-7.62, True), (-3.68, False)):
        ops += achse(g, SW_, 14 + b, d, blind=blind)
        # am Postplatz sitzt unter dem zweiten Fenster der Achse b = -11,75 kein weiteres: dort steht die obere Rotunde davor
    ops = [o for o in ops if not (o.c < 3.2 and o.y0 < 7)]
    wandfelder(g, SW_, 0, SW_.L + d, ops, d)
    for u, v in ((3.40, 5.28), (7.50, 9.22), (11.44, 14.0 + d)):
        lisene(g, SW_, u, v, YG, 13.0, d)
    ops = []
    for s in (3.68, 7.62, 11.75):
        ops += achse(g, NW_, s, d)
    wandfelder(g, NW_, -d, NW_.L, ops, d)
    for u, v in ((-d, 2.56), (4.78, 6.50), (8.72, 10.60)):
        lisene(g, NW_, u, v, YG, 13.0, d)
    # Oberseite des Erdgeschossvorsprungs
    for w, a, b in ((HF_, 0, P_(R0)), (HF_, P_(R1), HF_.L), (SW_, 0, SW_.L), (NW_, 0, NW_.L)):
        g.box(w, a, b, YG - .06, YG - .005, d - .02, .03, 'Zink', faces='t', **N0)
    fallrohr(g, HF_, P_(R0) - .16, d, y0=-1.5, aus=.45)
    fallrohr(g, HF_, P_(R1) + .16, d, y0=-1.7, aus=.45)
    fallrohr(g, SW_, .22, d, y0=3.2, gurt_=None)


# ---------------------------------------------------------------- Mittelrisalit
def eisenbalkon(g, w, s, y, br, d, h=.92, vor=.34, gold=True):
    """flaches geschmiedetes Fenstergitter mit goldenem Kranz in der Mitte"""
    a = br / 2
    P = [(s - a, d), (s - a, d + vor), (s + a, d + vor), (s + a, d)]
    g.box(w, s - a - .04, s + a + .04, y - .05, y, d, d + vor + .05, ST, faces='flrtb', **KT)
    vor_, g.grp = g.grp, 'nah'
    for e, t in ((.06, .014), (h, .022), (h - .14, .012)):
        g.tube('Eisen', [_r(w, x, y + e, q) for x, q in P], t, 5, **N0)
    n = int(round(br / .125))
    for i in range(n + 1):
        x = s - a + br * i / n
        if abs(x - s) > .24:
            g.tube('Eisen', [_r(w, x, y + .06, d + vor), _r(w, x, y + h, d + vor)], .0085, 4, **N0)
    for q in (-1, 1):
        for e in (.33, .67):
            g.tube('Eisen', [_r(w, s + q * a, y + .06, d + vor * e), _r(w, s + q * a, y + h, d + vor * e)], .0085, 4, **N0)
        for yy in np.linspace(.18, h - .22, 3):                    # Spiralen neben dem Kranz
            T = np.linspace(0, 3.6 * math.pi, 14)
            g.tube('Eisen', [_r(w, s + q * (.33 + (.075 - .017 * t / math.pi) * math.cos(t)), y + yy + (.075 - .017 * t / math.pi) * math.sin(t), d + vor) for t in T], .007, 4, **N0)
    g.grp = vor_
    if gold and not lmlib.FLACH:
        T = np.linspace(0, 2 * math.pi, 9 if lmlib.GROB else 19)
        g.tube('Gold', [_r(w, s + .165 * math.cos(t), y + .44 + .165 * math.sin(t), d + vor + .01) for t in T], .030, 3 if lmlib.GROB else 6, **N0)
        g.scheibe(w, s, y + .44, [(.07, d + vor - .01), (.06, d + vor + .02), (0, d + vor + .03)], 10, 'Gold', **N0)


def festfenster(g, w, s, d):
    """hohes Rundbogenfenster des Foyers: weiße Flügel, geschwungenes Kämpferholz, Fächer im Bogen"""
    br, y0, y1 = 1.72, 6.92, 11.24
    r = br / 2
    yk = y1 - r
    g.raum = 1
    o = Op(s, br, y0, yk, 'arch', n=20)
    t = .34
    g.fenster(w, o, t, d=d, frame=[(.17, 0), (.17, .07), (.13, .10), (.08, .10), (.05, .06), (.0, .05)], mat=ST, cols=2, rows=1, bar=.12, rahmen=.07, glas='GlasHaus', holz=HF, **KS)
    g.raum = 0
    z = d - t + .02
    # Kämpferholz: in der Mitte nach oben geschwungen
    X = np.linspace(o.a, o.b, 21)
    ym = 9.30
    f = lambda x: ym + .16 * math.cos((x - s) / r * math.pi) - .02
    g.sweep(HF, [(x, f(x)) for x in X], [(.07, z), (.07, z + .10), (.03, z + .13), (-.03, z + .13), (-.07, z + .09), (-.07, z)], w=w, plane='v', **N0)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):
        x = s + q * r * .5
        g.box(w, x - .015, x + .015, y0, yk + .28, z, z + .035, HF, faces='flr', **N0)
        for x in (s + q * r * .25, s + q * r * .75):
            g.box(w, x - .011, x + .011, y0, yk, z, z + .03, HF, faces='flr', **N0)
    for y in [y0 + (ym - y0) * i / 5 for i in range(1, 5)] + [ym + .42, ym + .84]:
        g.box(w, o.a, o.b, y - .012, y + .012, z, z + .03, HF, faces='ftb', **N0)
    ri = r * .52
    g.sweep(HF, [(s + ri * math.cos(a), yk + ri * math.sin(a)) for a in np.linspace(math.pi, 0, 13)], [(.016, z), (.016, z + .035), (-.016, z + .035), (-.016, z)], w=w, plane='v', **N0)
    for a in np.radians([25, 50, 130, 155]):
        g.tube(HF, [_r(w, s + e * math.cos(a), yk + e * math.sin(a), z + .02) for e in (ri, r - .03)], .013, 4, **N0)
    g.grp = vor
    g.sweep(ST, [(s - 1.18, d), (s + 1.18, d)], [(.02, 6.50), (.05, 6.54), (.10, 6.66), (.20, 6.74), (.22, 6.84), (.22, 6.90), (0, 6.93)], w=w, caps=True, **KT)
    eisenbalkon(g, w, s, 6.93, 1.96, d + .02, .95, .20)
    return o


def risalit(g):
    w = HF_
    ops = []
    for i, a in enumerate(AX):
        s = P_(a)
        ops.append(festfenster(g, w, s, DF))
        # Balkontür des ersten Obergeschosses mit Sandsteingewände
        g.raum = 1
        o = Op(s, 1.14, YG + .02, 5.40)
        g.fenster(w, o, .34, d=DF, frame=[(.20, 0), (.20, .05), (.14, .07), (.03, .07), (0, .05)], mat=ST, cols=2, rows=1, bar=.10, rahmen=.06, glas='GlasHaus', holz=HF, **KS)
        g.raum = 0
        ku.verglast(g, w, o, DF - .32, 4, [YG + .02 + 2.23 * k / 6 for k in range(1, 6)], 4.72, .032, HF)
        ops.append(o)
        g.sweep(ST, [(s - 1.20, DF), (s + 1.20, DF)], [(0, 5.54), (.05, 5.57), (.05, 5.66), (.11, 5.74), (.12, 5.82), (0, 5.86)], w=w, caps=True, **KT)
        eisenbalkon(g, w, s, YG + .06, 2.36, DF, .90, .46)
        g.sweep(ST, [(s - .62, 6.44), (s - .40, 6.20), (s, 6.08), (s + .40, 6.20), (s + .62, 6.44)], [(.035, DF), (.035, DF + .05), (-.035, DF + .05), (-.035, DF)], w=w, plane='v', caps=True, **KS)
        figur(g, 'sc_medaillon_a' if i % 2 == 0 else 'sc_medaillon_b', w, s, 12.02, DF + .01, .92)
        # weiße Putzstreifen beiderseits des Fensters und darüber
        y0, y1, b = 5.88, 12.56, 1.25
        rand = 1.03
        for q in (-1, 1):
            x0, x1 = sorted((s + q * rand, s + q * b))
            g.rect(w, x0, x1, y0, 10.4, DF + .012, PW, **KW)
        A = np.linspace(math.pi, 0, 21)
        ob = [(s + rand * math.cos(t), 10.38 + rand * math.sin(t)) for t in A]
        kr = [(s - b, 10.38)] + ob + [(s + b, 10.38), (s + b, y1), (s - b, y1)]
        # Putzfläche über dem Bogen in senkrechte Streifen zerlegt
        X = sorted(set([s - b, s + b] + [p[0] for p in ob]))
        fo = lambda x: 10.38 + math.sqrt(max(0, rand ** 2 - (x - s) ** 2)) if abs(x - s) < rand else 10.38
        n = tuple(_nor(w, s))
        for u, v in zip(X, X[1:]):
            g.poly(PW, [_r(w, u, fo(u), DF + .012), _r(w, v, fo(v), DF + .012), _r(w, v, y1, DF + .012), _r(w, u, y1, DF + .012)], n=n, **KW)
    g.grp = 'main'
    lochwand(g, w, P_(R0), P_(R1), YG - .05, 12.60, ops, d=DF, mat=ST, **KQ)
    # acht Wandpfeiler ohne Kapitell
    kanten = [R0] + [a + e for a in AX for e in (-1.25, 1.25)] + [R1]
    for a, b in zip(kanten[::2], kanten[1::2]):
        s0, s1 = P_(a), P_(b)
        g.box(w, s0, s1, YG - .02, 12.60, DF, DP, ST, faces='f', **KQ)
        wangen(g, w, s0, s1, YG - .02, 12.60, DF if a > R0 + .1 and b < R1 - .1 else -.15, DP, ST, **KS)
        g.sweep(ST, [(s0, DF), (s0, DP), (s1, DP), (s1, DF)], [(0, YG), (.05, YG + .02), (.05, YG + .22), (0, YG + .28)], w=w, caps=False, **KS)
    # Gebälk: Architrav, Kragsteine, Kranzgesims
    s0, s1 = P_(R0), P_(R1)
    q = [(s0, -.15), (s0, DP), (s1, DP), (s1, -.15)]
    g.sweep(ST, q, [(0, 12.52), (.03, 12.54), (.03, 12.72), (.06, 12.74), (.06, 12.90), (.10, 12.94), (.10, 13.02)], w=w, caps=True, **KS)
    for a in AX:
        g.box(w, P_(a) - 1.26, P_(a) + 1.26, 12.55, 12.72, DF, DP + .02, ST, faces='b', **KT)
    g.sweep(ST, q, [(.06, 13.02), (.06, 13.34)], w=w, **KT)
    n = 56
    for i in range(n):
        s = s0 + .20 + (s1 - s0 - .40) * i / (n - 1)
        g.box(w, s - .13, s + .13, 13.04, 13.33, DP + .06, DP + .28, ST, faces='flrb', **KS)
    g.sweep(ST, q, [(.06, 13.33), (.34, 13.34), (.38, 13.38), (.38, 13.58), (.44, 13.64), (.52, 13.74), (.54, 13.84), (-.10, 13.98)], w=w, caps=True, **KD)
    g.sweep('Zink', q, [(.55, 13.82), (.55, 13.86), (-.10, 14.01), (-.70, 14.04)], w=w, **N0)     # reicht bis unter die Attika
    attika(g)


def attika(g):
    """weiß geputzter Aufsatz mit Bogenfeld, Rundreliefs, goldenen Inschriften und Figurensockel"""
    w = HF_
    s0, s1, d, m = P_(R0) + .04, P_(R1) - .04, .02, P_(M)
    ta = [(m - 12.75, m - 10.10), (m + 10.10, m + 12.75)]
    # Bogenfeld: Fläche .06 zurück, oben von einem scharfkantigen Bogen begrenzt
    hb, h, y0 = 4.95, 2.08, 13.98
    R = (hb * hb + h * h) / (2 * h)
    f = lambda x: y0 + h - R + math.sqrt(max(0, R * R - (x - m) ** 2))
    X = np.linspace(m - hb, m + hb, 33)
    n = tuple(_nor(w, m))
    for u, v in zip(X, X[1:]):
        g.poly(PW, [_r(w, u, f(u), d), _r(w, v, f(v), d), _r(w, v, 16.90, d), _r(w, u, 16.90, d)], n=n, **KW)
    g.rect(w, m - hb, m + hb, y0, y0 + h, d - .07, PW, **KW)
    g.sweep(PW, [(x, f(x)) for x in X], [(0, d), (0, d - .07)], w=w, plane='v', **KP)
    for a, b in ((s0, ta[0][0]), (ta[0][1], m - hb), (m + hb, ta[1][0]), (ta[1][1], s1)):
        g.rect(w, a, b, 13.95, 16.90, d, PW, **KW)
    for a, b in ta:
        g.sweep(PW, [(a, 14.14), (a, 16.80), (b, 16.80), (b, 14.14)], [(0, d), (0, d - .05)], w=w, plane='v', closed=True, **KP)
        g.rect(w, a, b, 14.14, 16.80, d - .05, SH, **KP)
        g.rect(w, a, b, 13.95, 14.14, d, PW, **KW)
        g.rect(w, a, b, 16.80, 16.90, d, PW, **KW)
    for (a, b), Z in zip(ta, (('ÄLTESTES', 'BEWAHRT', 'MIT TREUE', 'FREUNDLICH', 'AUFGEFASSTES', 'NEUE'), ('SCHÖNHEIT', 'IST EWIG NUR', 'EINE, DOCH', 'MANNIGFACH', 'WECHSELT DAS', 'SCHÖNE'))):
        for i, t in enumerate(Z):
            schrift(g, w, (a + b) / 2, 16.36 - .40 * i, .245, t.replace(',', '.'), d - .03, 'Gold', .15, .20)
    schrift(g, w, m, 14.66, .42, 'SCHAUSPIELHAUS', d + .02, 'Gold', .14, .24)
    g.box(w, m - 2.3, m + 2.3, 14.05, 14.10, d - .05, d + .05, 'Eisen', faces='flrtb', **N0)
    schlussstein(g, w, m, y0 + h - .06, 16.92, 1.02, .66, .16, .22, PW, d)
    figur(g, 'sc_tanz_a', w, m - 7.60, 15.36, d, 1.0)
    figur(g, 'sc_tanz_b', w, m + 7.60, 15.36, d, 1.0)
    # Seiten, Rückseite, Gesims und Aufsätze
    t = 2.6
    q = [(s0, d - t), (s0, d), (s1, d), (s1, d - t)]
    g.sweep(PW, [(s0, d - t), (s0, d)], [(0, 13.4), (0, 16.92)], w=w, smooth=False, **KW)
    g.sweep(PW, [(s1, d), (s1, d - t)], [(0, 13.4), (0, 16.92)], w=w, smooth=False, **KW)
    g.sweep(PW, q, [(0, 16.78), (.05, 16.82), (.05, 16.92), (.12, 16.99), (.15, 17.08), (.27, 17.14), (.30, 17.18), (.30, 17.30), (.36, 17.36), (.39, 17.46), (.39, 17.52), (-.3, 17.56)], w=w, caps=True, **KG)
    g.sweep('Zink', q, [(.40, 17.49), (.40, 17.535), (-.55, 17.60)], w=w, **N0)
    for a, b, y in ((s0 + .05, s0 + 1.42, 18.22), (s1 - 1.42, s1 - .05, 18.22), (m - 4.35, m + 4.35, 18.12)):
        P = [(a, d - 1.05), (a, d - .06), (b, d - .06), (b, d - 1.05)]
        g.sweep(SH if y < 18.2 else PW, P, [(0, 17.50), (0, y - .16), (.05, y - .13), (.05, y - .02), (0, y)], w=w, closed=True, **KG)
        g.poly(SH if y < 18.2 else PW, [_r(w, x, y, e) for x, e in P], n=(0, 1, 0), **KT)
    figur(g, 'sc_giebel', w, m, 18.11, d - .56, 1.0, SH)
    for q_ in (-1, 1):                                             # Strahler auf dem Kranzgesims
        for x in (2.2, 6.0, 9.5, 13.2):
            g.box(w, m + q_ * x - .12, m + q_ * x + .12, 13.98, 14.14, .30, .44, 'Eisen', **N0)


# ---------------------------------------------------------------- Dächer
MM = ([-.55, -.95, -1.75, -2.62], [17.56, 18.35, 19.90, 21.72])     # steile Dachfläche hinter der Attika


def dach(g):
    # Südliches und nördliches Seitenteil: Mansarde mit Walm, First längs
    PS = [(AS + .15, -14.25), (AS + .15, -.15), (R0 + .02, -.15)]
    PN = [(R1 - .02, -.15), (AN - .15, -.15), (AN - .15, -14.25)]
    traufe(g, PS)
    traufe(g, PN)
    ks = steil(g, PS)
    kn = steil(g, PN)
    fs, fm = (-19.65, -7.2), (-10.2, -7.2)
    flach(g, ks[1], (R0 + 2.6, ks[1][1]), fs, (R0 + 2.6 + 2.5, -7.2))
    flach(g, ks[0], ks[1], fs, fs)
    flach(g, (R0 + 5.1, -13.15), ks[0], (R0 + 5.1, -7.2), fs)
    grat(g, ks[1], fs)
    grat(g, ks[0], fs)
    first(g, h_(*fs, FIRST + .02), h_(-10.0, -7.2, FIRST + .02))
    fn = (20.0, -7.2)
    flach(g, (R1 - 2.6, kn[1][1]), kn[1], (R1 - 5.1, -7.2), fn)
    flach(g, kn[1], kn[2], fn, fn)
    grat(g, kn[1], fn)
    grat(g, kn[2], fn)
    first(g, h_(10.0, -7.2, FIRST + .02), h_(*fn, FIRST + .02))
    flach(g, kn[2], (R1 - 5.1, -13.15), fn, (R1 - 5.1, -7.2))
    for a in FX_S + FX_N:
        schleppgaube(g, HF_, P_(a), -.15)
    bogengaube(g, SW_, 14 - 7.05, -.15)
    # Stirnflächen zwischen Seitendach und Attika schließt die Attikawange
    mitteldach(g)
    # Luken und Lüfter
    for a, b in ((-13.4, -4.6), (17.2, -4.4)):
        p = np.array(h_(a, b, 18.95))
        g.tube('Zink', [p, p + (0, .55, 0)], .07, 7, **N0)


def mitteldach(g):
    """Dach über dem Foyer: steile Ziegelfläche, weißes Band, flacher ausladendes Oberdach mit First zum Bühnenhaus"""
    a0, a1 = R0 + 1.45, R1 - 1.45
    hinten = -24.35
    P = [(a0, hinten), (a0, 0), (a1, 0), (a1, hinten)]
    D, Y = MM
    steil(g, P, (D, Y), sims=False, fangg=True)
    K = versatz(P, -2.72)
    g.sweep(PW, [E_(*p) for p in K], [(0, 21.60), (0, 22.30), (.06, 22.33), (.06, 22.42)], **KW)
    T = versatz(P, -2.20)
    g.sweep(RB, [E_(*p) for p in T], [(-.62, 22.42), (-.08, 22.34), (.04, 22.38), (.06, 22.50), (.02, 22.50), (-.06, 22.43)], caps=True, **N0)
    U, V = (M, -8.7), (M, hinten)
    y0, y1 = 22.46, 27.70
    A, B, C, Q = T[1], T[2], T[3], T[0]
    for p, q, r, s in ((A, B, U, U), (B, C, U, V), (Q, A, V, U)):
        patch(g, h_(*p, y0), h_(*q, y0), h_(*r, y1), h_(*s, y1), m=7, alt=.34)
    for p in (A, B):
        first(g, h_(*p, y0 + .02), h_(*U, y1 + .02))
    first(g, h_(*U, y1 + .02), h_(*V, y1 + .02))
    c = np.array(h_(*A, y0 + .32)), np.array(h_(*B, y0 + .32))
    e = np.array([-N_[0], 0, -N_[1]]) * .40
    fang(g, c[0] + e + (c[1] - c[0]) * .03, c[1] + e - (c[1] - c[0]) * .03, .20)


def kollision(g):
    g.kol(ring((AS, -BI), (AN, -BI), (AN, -14.4), (AS, -14.4)), -3, 17)
    g.kol(ring((AS, 0), (AN, 0), (AN, -14.4), (AS, -14.4)), 2.7, 17)
    g.kol(ring((R0, 0), (R1, 0), (R1, -24.3), (R0, -24.3)), 17, 22)
    kanten = [AS] + [a + e for a in BO_S + tuple(AX) + BO_N for e in (-1.03, 1.03)] + [AN]
    for a, b in zip(kanten[::2], kanten[1::2]):
        d = DP if R0 - .1 < a and b < R1 + .1 else 0
        g.kol(ring((a, d), (b, d), (b, -.62), (a, -.62)), -3, 2.8)


# Berichtigung der Höhen nach der amtlichen Befliegung: (Höhe im Bauplan, Verschiebung)
HOEHEN = [(-1.2, 0), (16.0, .6), (24.0, .5)]


@gehoben(HOEHEN)
def bau():
    g = Geo()
    arkade(g)
    seitenteile(g)
    risalit(g)
    dach(g)
    kollision(g)
    return g


@gehoben(HOEHEN)
def strahler():
    """Nachts: kräftig weißes Licht auf Attika und Risalit, schwächer die Seitenteile"""
    q = [((*[(h_(a, 6.5, -1.2))][0],), 620.0) for a in (-11, -3.9, 3.2, 10.4)]
    q += [((*h_(a, 2.0, 13.4),), 60.0) for a in (-11.4, -5, 1.5, 4.5, 10.8)]
    q += [((*h_(a, 6.0, -1.2),), 380.0) for a in (-20, 19.5)] + [((*h_(-31.5, b, 4.6),), 300.0) for b in (-3, -8.5)]
    return q
