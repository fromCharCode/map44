"""British Hotel, Landhausstraße 6: sieben Achsen mit großer Pilasterordnung, Segmentgiebel mit Allianzwappen, Bildnismedaillons und Balkonportal.

Grundriss LoD2, Gliederung aus zwei entzerrten Frontalfotos und Detailaufnahmen, Dach und Innenhof nach dem Oberflächenmodell. Die Seiten zur
Friesengasse und zum Hof sind ohne Foto schlicht ergänzt.
"""
from barocklib import *
from barocklib import _r
from landhauslib import ionisch
import landhauslib
from johanneum import volutenkonsole
from coselpalais import docken

OX, OZ, OY = 813.0, -4.0, 0.0
INFO = {"file": "saxe_c.glb", "x": OX, "z": OZ, "y": OY, "yaw": 0.0, "teilhoehe": 32.0, "zelle": 26.0, "boden": .05,
        "notes": "British Hotel, Landhausstraße 6: Grundriss LoD2, Gliederung aus entzerrten Fotos, Dach und Hof nach dem Oberflächenmodell."}
ANSICHTEN = {}


def E_(x, z):
    return (x - OX, z - OZ)


CC = 'PutzCreme'
D_, R_, A_, B_, C_ = E_(831.5, -6.9), E_(815.9, -21.0), E_(793.0, -4.0), E_(806.9, 13.2), E_(819.0, 3.5)
H = Wand([D_, R_])
X = [2.0, 4.70, 7.55, 10.55, 13.50, 16.42, 19.03]                  # Achsen
PF = [.70, 3.25, 6.34, 8.82, 12.33, 14.78, 17.88, 20.32]           # Pilaster, die mittleren vier kanneliert
RI = (5.72, 15.42)                                                 # vortretender Mittelteil
VO = .12
T_ = lambda s: VO if RI[0] < s < RI[1] else 0.0
PB = Profil((-.60, 17.80), (.95, 20.90), (6.9, 25.65), (9.2, 24.0), (11.6, 23.7))
WEG_ = lambda s: .05


def bogenlinie(n=15):
    """Oberkante des Hauptgesimses im Mittelteil: waagerecht, kleiner Anlauf, Segmentbogen"""
    a, e, y0, y1 = 7.22, 13.88, 18.02, 19.62
    h, c = y1 - y0, (e - a) / 2
    r = (c * c + h * h) / (2 * h)
    w = math.asin(c / r)
    B = [((a + e) / 2 + r * math.sin(t), y1 - r + r * math.cos(t)) for t in np.linspace(-w, w, n)]
    return [(RI[0], 17.80), (6.55, 17.80), (6.90, 17.86)] + B + [(14.20, 17.86), (14.55, 17.80), (RI[1], 17.80)]


BL = bogenlinie()
bogen_y = lambda s: float(np.interp(s, [p[0] for p in BL], [p[1] for p in BL]))


def kanneliert(g, w, s, b, d, p, y0, y1, n=7):
    """Pilasterschaft mit Kehlen, die oben und unten stumpf enden"""
    if lmlib.GROB:
        flaeche(g, w, s - b / 2, s + b / 2, y0, y1, d, d + p, KP, 'flr', CC)
        return
    u0, u1 = y0 + .16, y1 - .12
    for a, c in ((y0, u0), (u1, y1)):
        g.box(w, s - b / 2, s + b / 2, a, c, d, d + p, CC, faces='flrtb', **KP)
    st = b / (n * 1.30 + .30)
    Q, x = [(-b / 2, d), (-b / 2, d + p), (-b / 2 + st * .30, d + p)], -b / 2 + st * .30
    for i in range(n):
        for u, t in ((.10, .55), (.32, .95), (.50, 1.0), (.68, .95), (.90, .55), (1.0, 0)):
            Q.append((x + st * u, d + p - .034 * t))
        x += st
        Q.append((x + st * .30, d + p))
        x += st * .30
    Q += [(b / 2, d)]
    g.sweep(CC, [(s, u0), (s, u1)], [(-x_, z_) for x_, z_ in Q], w=w, plane='v', smooth=False, **KP)


def pilaster_(g, w, s, innen):
    d, b, p, y0, y1 = T_(s), .84, .14, 5.52, 14.22
    flaeche(g, w, s - b / 2 - .09, s + b / 2 + .09, 4.86, 5.52, d, d + p + .06, KP, 'flrt', CC)
    if not innen:
        ionisch(g, w, s, b, p, y0, y1, d, .30, .72)
        return
    P = [(s - b / 2, d), (s - b / 2, d + p), (s + b / 2, d + p), (s + b / 2, d)]
    g.sweep(CC, P, [(.09, y0), (.09, y0 + .11), (.07, y0 + .13), (.05, y0 + .17), (.07, y0 + .21), (.07, y0 + .25), (.02, y0 + .29), (0, y0 + .33)], w=w, **KP)
    kanneliert(g, w, s, b, d, p, y0 + .33, y1 - .98)
    v = Wand([w.xz(s - 2, d), w.xz(s + 2, d)])
    g.capital(v, 2.0, y1 - .98, .98, b, p, CC, True, **KG)


def konsole_(g, w, s):
    """Volutenkonsole mit Tropfengehänge unter dem Hauptgesims"""
    d = T_(s)
    flaeche(g, w, s - .40, s + .40, 14.62, 16.60, d, d + .05, KP, 'flr', CC)
    volutenkonsole(g, w, s, 15.42, 16.52, .54, .52, d + .05, CC, KP)
    P = [(s - .33, d), (s - .33, d + .50), (s + .33, d + .50), (s + .33, d)]
    g.sweep(CC, P, [(0, 16.50), (.02, 16.56), (.02, 16.68), (.08, 16.76), (.08, 16.84), (.14, 16.92), (.14, 17.02)], w=w, **KG)
    vor, g.grp = g.grp, 'nah'
    for q in (-1, 1):                                              # Schnecke an den Wangen
        z = Wand([w.xz(s + q * .275, d), w.xz(s + q * .275, d + .6)] if q > 0 else [w.xz(s + q * .275, d + .6), w.xz(s + q * .275, d)])
        g.scheibe(z, .36 if q > 0 else .24, 16.20, [(.19, 0), (.19, .02), (.13, .035), (.11, .01), (.06, .01), (.05, .04), (0, .045)], 12, CC, **KP)
    for i, r in enumerate((.115, .10, .085, .07, .05)):            # Gehänge
        g.scheibe(w, s, 15.32 - i * .145, [(r, d + .05), (r * .8, d + .11), (0, d + .14)], 7, CC, sq=(1, 1.15), **KP)
    g.grp = vor


def medaillon_(g, w, s, y):
    """vertieftes Rund mit Büste, dazu die Öffnung für die Wand"""
    d = T_(s)
    o = Op(s, 1.0, y - .50, y + .50, 'oval', n=20)
    K = o.contour()
    g.sweep(CC, K, [(.13, d), (.13, d + .05), (.09, d + .085), (.03, d + .07), (0, d + .04), (0, d - .30)], w=w, plane='v', closed=True, **KP)
    g.rect(w, s - .52, s + .52, y - .52, y + .52, d - .30, CC, **KT)
    figur(g, 'bueste', w, s, y - .49, d - .14, .86, CC, (.25 if s < 10 else -.25))
    return o


def fassade(g):
    w, L = H, H.L
    ops = []
    for i, s in enumerate(X):
        d, ger = T_(s), i % 2 == 1
        art = 'profil' if ger else 'ohne'
        ops.append(fenster(g, w, s, 1.26, 5.52, 7.96, d, art, HB, 3, CC, .17, spal=4, reihen=(3, 3), quer=.52, tief=.24))
        ops.append(fenster(g, w, s, 1.26, 9.96, 12.46, d, art, HB, 3, CC, .17, spal=4, reihen=(3, 3), quer=.52, tief=.24))
        ops.append(fenster(g, w, s, 1.22, 14.70, 16.02, d, 'glatt' if ger else 'ohne', HB, 3, CC, .14, spal=4, reihen=(2, 1), quer=.60, tief=.24))
        if not ger:
            flaeche(g, w, s - .66, s + .66, 9.88, 9.96, d, d + .05, KP, 'flrtb', CC)
            zier(g, w, 'co_hoch_m', s, 8.24, 9.78, d + .01, 1.62, CC)
            ops.append(medaillon_(g, w, s, 13.32))
        elif i != 3:
            verdachung(g, w, s, 1.26, 7.98, 'schweif', 'ta_kart', 1.36, 1.10, .30, d, CC, .42, .8)
            verdachung(g, w, s, 1.26, 12.48, 'kiel', 'ta_muschel', 1.42, 1.02, .30, d, CC, .62, .8)
            bank_(g, w, s, d)
        else:
            verdachung(g, w, s, 1.26, 7.98, 'schweif', 'ta_kart_portal', 1.52, 1.26, .36, d, CC, .52, .9)
            verdachung(g, w, s, 1.26, 12.48, 'seg', 'ta_kart_muschel', 1.62, 1.22, .34, d, CC, .52, .9)
            bank_(g, w, s, d, .30)
    # Wände: Seitenteile bündig, Mittelteil vorgezogen, Giebelfeld bis unter den Bogen
    for a, e, d in ((0, RI[0], 0), (RI[0], RI[1], VO), (RI[1], L, 0)):
        lochwand(g, w, a, e, 4.5, 17.2, [o for o in ops if a < o.c < e], d=d, mat=CC, **KW)
    wangen(g, w, RI[0], RI[1], 4.5, 17.6, 0, VO, CC, 'lr', **KW)
    B = [p for p in BL if 6.5 < p[0] < 14.6]
    for (a, ya), (b, yb) in zip(B, B[1:]):
        g.poly(CC, [_r(w, a, 17.2, VO), _r(w, b, 17.2, VO), _r(w, b, yb - .3, VO), _r(w, a, ya - .3, VO)], n=(w.n[0][0], 0, w.n[0][1]), **KW)
    for i, s in enumerate(PF):
        pilaster_(g, w, s, 2 <= i <= 5)
        konsole_(g, w, s)
    figur(g, 'co_wappen', w, (BL[0][0] + BL[-1][0]) / 2, 16.62, VO, 1.14, CC)
    # Brüstungszone, Gebälk und Gesims, um den Mittelteil gekröpft
    for a, e, d in ((0, RI[0], 0), (RI[0], RI[1], VO), (RI[1], L, 0)):
        for y, h, aus in ((4.86, .36, .20), (14.66, .44, .26)):
            gurt(g, w, a, e, y, d, CC, h, aus)
        g.sweep(CC, [(a, d), (e, d)], [(0, 14.24), (.16, 14.26), (.17, 14.36), (.04, 14.40)], w=w, caps=True, **KP)
        if d == 0:
            gesimszug(g, w, [(a, 17.80), (e, 17.80)], .62, 2.75, d, CC)
    gesimszug(g, w, BL, .62, 2.75, VO, CC)
    g.sweep('Zink', B, [(.004, VO - .75), (.022, VO - .75), (.022, VO + .02), (.004, VO + .02)], w=w, plane='v', caps=True, **N0)
    for a, e in ((0, 6.5), (14.6, L)):
        g.sweep('Zink', [(a, 0), (e, 0)], [(.60, 17.79), (.70, 17.79), (.76, 17.85), (.77, 17.93), (.74, 17.93), (.69, 17.85), (.60, 17.87)], w=w, caps=True, **N0)
    rohr(g, w, .10, .8, 17.0, .12, .055)


def bank_(g, w, s, d, vor=.22):
    """Sohlbank des zweiten Geschosses auf zwei Konsolen, dazwischen ein Schuppenfeld"""
    b = .98
    g.sweep(CC, [(s - b, d), (s + b, d)], [(0, 9.76), (vor * .5, 9.78), (vor * .6, 9.86), (vor, 9.89), (vor, 9.96), (0, 9.97)], w=w, caps=True, **KG)
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * .74, 9.36, 9.77, .17, .16, d, CC, KP)
    flaeche(g, w, s - .60, s + .60, 9.42, 9.76, d, d + .05, KP, 'flrb', CC)
    n = g.grp
    g.grp = 'nah'
    for r in range(3):
        for k in range(7):
            x = s - .51 + (k + (r % 2) * .5) * .17
            if x < s + .56:
                g.scheibe(w, x, 9.68 - r * .09, [(.075, d + .05), (.06, d + .065), (0, d + .075)], 6, CC, **KP)
    g.grp = n


def erdgeschoss_(g):
    """Ladenzone aus gefugtem Putz mit dem Stichbogenportal unter dem Balkon"""
    w, L, d = H, H.L, 0.0
    O = [ladenglas(g, w, 1.98, 1.54, .82, 3.60, .24, 2, 2, HB, CC), ladenglas(g, w, 4.72, 1.54, .10, 3.60, .24, 2, 2, HB, CC), ladenglas(g, w, 7.48, 1.46, .82, 3.60, .24, 2, 2, HB, CC),
         ladenglas(g, w, 13.70, 1.46, .82, 3.60, .24, 2, 2, HB, CC), ladenglas(g, w, 16.45, 1.54, .10, 3.60, .24, 2, 2, HB, CC), ladenglas(g, w, 19.05, 1.54, .82, 3.60, .24, 2, 2, HB, CC)]
    p = Op(10.57, 2.54, -.25, 3.30, 'seg', .46)
    g.fenster(w, p, .46, d=d, frame=None, mat=CC, glas=None, **KP)
    tuer(g, w, 10.57, 2.50, .08, 2.86, d - .46, 2, 3, 'TuerRot')
    Q = np.linspace(p.a, p.b, 9)
    g.between(w, Q, np.full(9, 2.86), p.hi(Q), d - .44, 'TuerRot', age=.2, ash=0)
    g.box(w, p.a, p.b, 2.80, 2.96, d - .46, d - .34, 'TuerRot', faces='ftb', **N0)
    zier(g, w, 'ta_ranke', 10.57, 3.0, 3.52, d - .43, 1.7, 'TuerRot')
    g.poly('Granit', [_r(w, p.a, .08, .02), _r(w, p.b, .08, .02), _r(w, p.b, .08, -.48), _r(w, p.a, .08, -.48)], n=(0, 1, 0), **N0)
    lochwand(g, w, 0, L, -.8, 4.60, O + [p], d=d, mat=CC, **KW)
    frei = O + [Op(10.57, 4.1, -.2, 4.4)]
    putzquader(g, w, frei, .02, L - .02, .80, 4.42, .56, CC, fuge=.04)
    E = [0] + [q for o in sorted(O + [Op(10.57, 3.96, 0, 4)], key=lambda o: o.c) for q in (o.a, o.b)] + [L]
    for a, e in zip(E[::2], E[1::2]):
        flaeche(g, w, a, e, -.8, .74, 0, .06, KT, 'flrt', 'SteinOcker')
    for o in O:                                                    # Sockel und Kellerluken unter den Schaufenstern
        if o.y0 > .5:
            flaeche(g, w, o.a, o.b, -.8, .74, 0, .06, KT, 'ft', 'SteinOcker')
            g.rect(w, o.c - .46, o.c + .46, .26, .52, .066, 'TuerDunkel', **N0)
            n = g.grp
            g.grp = 'nah'
            for i in range(9):
                g.box(w, o.c - .42 + i * .105 - .012, o.c - .42 + i * .105 + .012, .26, .52, .066, .085, 'Eisen', faces='flr', **N0)
            g.grp = n
    # Portalpfeiler mit Volutenkonsolen, darauf der Balkon
    for q in (-1, 1):
        x = 10.57 + q * 1.62
        flaeche(g, w, x - .34, x + .34, -.8, .74, 0, .22, KT, 'flrt', 'SteinOcker')
        flaeche(g, w, x - .31, x + .31, .74, 3.40, 0, .17, KP, 'flrt', CC)
        volutenkonsole(g, w, x, 3.32, 4.46, .56, .78, .02, CC, KP)
        n = g.grp
        g.grp = 'nah'
        for i in (-1, 0, 1):
            g.scheibe(w, x + i * .17, 3.22, [(.07, .17), (.05, .24), (0, .27)], 6, CC, sq=(1, 1.7), **KP)
        g.grp = n
    a, e, t = 8.42, 12.72, 1.06
    K = [w.xz(a, 0), w.xz(a, t), w.xz(e, t), w.xz(e, 0)]
    b = Wand(K)
    zugleiste(g, CC, b, 0, b.L, 0, [(-.30, 4.46), (-.16, 4.48), (-.14, 4.56), (-.05, 4.62), (-.04, 4.76), (.04, 4.82), (.04, 4.96), (-.12, 5.0)], False, **KG)
    g.poly(CC, [_r(w, a + .2, 4.47, 0), _r(w, e - .2, 4.47, 0), _r(w, e - .2, 4.47, t - .2), _r(w, a + .2, 4.47, t - .2)], n=(0, -1, 0), **KG)
    deck(g, 'SteinHell', [tuple(float(v) for v in p_) for p_ in (K[0], K[3], K[2], K[1])], 5.0, age=.5, ash=0)
    for s in (a + .24, e - .24):
        q = [w.xz(s - .20, t - .42), w.xz(s + .20, t - .42), w.xz(s + .20, t - .02), w.xz(s - .20, t - .02)]
        q = q if flaeche2(q) < 0 else q[::-1]
        g.sweep(CC, q, [(.03, 5.0), (.03, 5.12), (0, 5.14), (0, 5.70), (.05, 5.74), (.05, 5.84), (-.199, 5.88)], closed=True, **KG)
    k = dict(age=.2, ash=0)
    docken(g, w, a + .44, e - .44, 5.0, t - .10, .82, .16, True, CC, k)
    for s, r in ((a + .10, 0), (e - .10, 1)):
        v = Wand([w.xz(s, 0), w.xz(s, t - .42)] if r == 0 else [w.xz(s, t - .42), w.xz(s, 0)])
        docken(g, v, 0, v.L, 5.0, 0, .82, .16, True, CC, k)


_auf = lambda P, Q, t: tuple(P[i] + (Q[i] - P[i]) * t / math.dist(P, Q) for i in (0, 1))
PA, PC = _auf(R_, A_, 13.45), _auf(D_, C_, 13.37)                  # hier treffen sich Vorderhausdach und Hofdach


def grenze(p, q):
    """Verlauf einer schrägen Grundstücksgrenze von p nach q als Wandkoordinate s in Abhängigkeit von der Tiefe t"""
    u = np.array(q, float) - np.array(p, float)
    k = float(u @ H.t[0]) / float(-(u @ H.n[0]))
    s = float((np.array(p, float) - H.p[0]) @ H.t[0])
    return lambda t: s + k * t


def dach_(g):
    """Mansarde, deren untere Fläche hinter dem Segmentgiebel erst über dem Bogen beginnt, dazu Gauben, Ochsenaugen und Schornsteine"""
    w, L = H, H.L
    y_, n = (lambda y: -PB.t(y)), w.n[0]
    u = np.array([n[0] * 3.10, 1.55, n[1] * 3.10])
    u = tuple(u / np.linalg.norm(u))
    li, re = grenze(D_, C_), grenze(R_, A_)                        # die Nachbargrenzen stehen nicht senkrecht zur Front
    for a, e, b, c in ((0, 6.55, li(.95), 6.55), (14.55, L, 14.55, re(.95))):
        dachflaeche(g, _r(w, a, 17.80, .60), _r(w, e, 17.80, .60), _r(w, b, 20.90, -.95), _r(w, c, 20.90, -.95), 'Biber', 4)
    B = [p for p in BL if 6.54 < p[0] < 14.56]
    for (a, ya), (b, yb) in zip(B, B[1:]):
        g.poly('Biber', [_r(w, a, ya, y_(ya)), _r(w, b, yb, y_(yb)), _r(w, b, 20.90, -.95), _r(w, a, 20.90, -.95)], n=u, age=.34, ash=1.0)
    dach(g, w, 0, L, Profil(*PB.P[1:]), links=li, rechts=re)
    dachflaeche(g, _r(w, li(11.6), 23.7, -11.6), _r(w, re(11.6), 23.7, -11.6), (PC[0], 23.45, PC[1]), (PA[0], 21.40, PA[1]), 'Biber', 2)
    g.sweep('Zink', [(0, -.95), (L, -.95)], [(.055, 20.85), (.05, 20.915), (-.03, 20.95)], w=w, caps=False, **N0)
    for s in X:
        mitte = 6.6 < s < 14.5
        d, y0 = (.50, 17.98) if not mitte else (.04, 18.30) if abs(s - 10.5) < 1 else (.28, 18.30)
        bogengaube(g, w, s, d, y0, .84, 1.58, 2.4, .25, .20, CC, HB, 'Zink', True, .16, .42, 2)
    for s in (5.12, 7.75, 10.38, 13.0, 15.5):
        ku.ochsenauge(g, w, s, PB.t(21.7) - .10, 21.62, HB)
    for s in (5.4, 10.4, 15.6):
        kamin(g, w, s, 6.9, 25.2, 27.6, .52, .36, CC)
    u = np.array(C_, float) - np.array(D_, float)
    u /= np.linalg.norm(u)
    v = Wand([D_, (D_[0] - u[1] * 5, D_[1] + u[0] * 5)])           # Hilfswand quer zur Grenze, damit der Brandgiebel ihr folgt
    v = v if v.n[0] @ u < 0 else Wand([(D_[0] - u[1] * 5, D_[1] + u[0] * 5), D_])
    brandwand(g, v, .12 if np.allclose(v.p[0], D_) else v.L - .12, PB, h=.26, b=.26, mat=CC, oben='Zink', unten=2.6)
    n = (-w.t[0][0], 0, -w.t[0][1])
    Q = [(0, 17.6), (.95, 20.7), (6.9, 25.4), (9.2, 23.8), (13.2, 23.4)]
    for (a, ya), (b, yb) in zip(Q, Q[1:]):
        g.poly(CC, [_r(w, li(a), 14.5, -a), _r(w, li(a), ya, -a), _r(w, li(b), yb, -b), _r(w, li(b), 14.5, -b)], n=n, **KW)


def hofteil(g):
    """Flügel um den offenen Hof: außen steile Mansarden, die Dächer fallen zum Hof hin ab"""
    N, O, S, W = E_(809.6, -9.4), E_(814.8, -2.1), E_(807.6, 3.4), E_(802.8, -1.7)
    pa, pc = PA, PC
    hoch, tief = 24.9, 21.35
    def flaeche_(P):                                               # geneigte Dachfläche aus Dreiecken
        P = [np.array((x, y, z), float) for x, y, z in P]
        for i in range(1, len(P) - 1):
            n = np.cross(P[i] - P[0], P[i + 1] - P[0])
            n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
            g.poly('Biber', [tuple(P[0]), tuple(P[i]), tuple(P[i + 1])], n=tuple(n), age=.34, ash=1.0)
    e = lambda p, y: (p[0], y, p[1])
    SWf, SOf = Wand([A_, B_]), Wand([B_, C_])
    ai, bi, ci = f_(SWf, 0, .62), treff(SWf, .62, SOf, .62), f_(SOf, SOf.L, .62)
    flaeche_([e(ai, hoch), e(pa, hoch), e(N, tief), e(W, tief)])
    flaeche_([e(ai, hoch), e(bi, hoch), e(S, tief), e(W, tief)])
    flaeche_([e(bi, hoch), e(ci, hoch), e(O, tief), e(S, tief)])
    flaeche_([e(ci, hoch), e(pc, 23.45), e(O, tief)])
    flaeche_([e(pc, 23.45), e(O, tief), e(N, tief), e(pa, tief + .05)])
    n = Wand([N, pa]).n[0]
    for q in (1, -1):
        g.poly(CC, [e(pa, hoch), e(pa, tief), e(N, tief)], n=(n[0] * q, 0, n[1] * q), **KW)
    for P, Q in ((N, W), (O, N), (S, O), (W, S)):                  # Hofwände bis zum Boden
        a, b = (P, Q)
        v = Wand([a, b])
        m = (np.array(N) + np.array(O) + np.array(S) + np.array(W)) / 4 - np.array(a)
        a, b = (a, b) if v.n[0] @ m > 0 else (b, a)
        hofwand(g, [a, b], -.4, tief, [(1.2, 3.0), (5.0, 6.9), (8.5, 10.3), (11.9, 13.7), (15.2, 17.0), (18.4, 20.1)], CC, 2.5, 1.05)
        v = Wand([a, b])
        g.sweep('Zink', [(-.05, 0), (v.L + .05, 0)], [(-.02, tief - .12), (.10, tief - .12), (.16, tief - .06), (.17, tief + .03), (.12, tief + .03), (0, tief + .02)], w=v, caps=True, **N0)
    deck(g, 'Granit', [N, O, S, W], .10, age=.5, ash=0)
    # Straßenseiten zur Friesengasse
    PS = Profil((-.30, 18.10), (.62, 24.9), (1.2, 24.6))
    for v, st in ((SWf, 2.72), (SOf, 2.55)):
        k = int(v.L / st)
        XX = [v.L * (i + .5) / k for i in range(k)]
        ops = [fenster(g, v, s, 1.12, y0, y1, 0, 'glatt', 'SprosseHell', 3, 'PutzSand', .13, spal=2, reihen=(2, 2)) for s in XX for y0, y1 in ((5.35, 7.35), (8.55, 10.45), (11.65, 13.5), (14.7, 16.4))]
        lochwand(g, v, 0, v.L, 4.2, 17.8, ops, mat=CC, **KW)
        erdgeschoss(g, v, v.L, [('b' if i % 3 else 'g', s, 1.35, 3.35) for i, s in enumerate(XX)], 4.45, CC, 0, None, 'SteinHell', 'RahmenGrau', sh=.55, weg=WEG_)
        for s in XX:
            kastengaube(g, v, s, 1.05, 1.60, 18.75, PS, 'BlechDunkel', 'RahmenGrau', .30, .10)
            kastengaube(g, v, s, 1.05, 1.35, 22.0, PS, 'BlechDunkel', 'RahmenGrau', .30, .10)
    E2 = Wand([A_, B_, C_])
    gurt(g, E2, 0, E2.L, 4.45, 0, 'PutzSand', .28, .15)
    traufe(g, E2, 0, E2.L, 18.10, 0, 'PutzSand', .56, .32)
    dachzug(g, E2, Profil((-.30, 18.10), (.62, 24.9)))
    g.sweep('Zink', E2.teil(0, E2.L, -.62), [(.06, 24.84), (.06, 24.98), (-.12, 24.98), (-.12, 24.8)], caps=True, smooth=False, **N0)
    brandwand(g, SWf, .10, PS, h=.12, b=.2, mat='Zink', oben='Zink', unten=.3)
    # Seite über dem Frieseneck
    v = Wand([C_, D_])
    a = float((np.array(pc) - np.array(C_)) @ v.t[0])
    g.poly(CC, [_r(v, 0, 14.5, 0), _r(v, a, 14.5, 0), _r(v, a, 23.45, 0), _r(v, .62, 24.9, 0), _r(v, 0, 18.3, 0)], n=(v.n[0][0], 0, v.n[0][1]), **KW)


f_ = lambda w, s, t: tuple(float(v) for v in w.xz(s, -t))


def bau():
    g = Geo()
    fassade(g)
    erdgeschoss_(g)
    dach_(g)
    hofteil(g)
    kasten(g, [D_, R_, A_, B_, C_], -.4, 20)
    umfaerben(g, landhauslib.CR, CC)
    umfaerben(g, ku.PK, CC)
    return umfaerben(g, 'Biber', 'BiberNeu')


def strahler():
    return []
