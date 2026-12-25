"""Jägerhof, Straßenseite: Altane mit Balustrade, Renaissancegiebel mit Rollwerk, Eingangspavillon mit Rundbogenportal, südlicher Treppenturm"""
from akademielib import schrift
from jaegerhoflib import *

INFO = info('jaegerhof_sued.glb', 'Südgiebel, Altane, Eingangspavillon und Südturm des Jägerhofs', grobfig=160, flutref=12.0)
AW, AO, AZ = -2.10, 4.06, 2.78                               # Altane: West- und Ostkante, Tiefe
A_S, A_O, A_W = Flucht((AW, AZ), (AO, AZ), AW), Flucht((AO, AZ), (AO, 0), -AZ), Flucht((AW, 0), (AW, AZ), 0)
PO, PZ = 8.49, .35                                           # Pavillon: Ostkante, Südkante
P_S, P_O = Flucht((E0, PZ), (PO, PZ), E0), Flucht((PO, PZ), (PO, -7.80), -PZ)
RK = dict(age=.62, ash=0)                                    # schwarz verwitterter Sandstein
GD = -.07                                                    # Flucht des Giebelgeschosses hinter der Brüstung
TIEF = .40                                                   # Dicke des Giebels


def rk(a=.62):
    return dict(age=a, ash=0)


# ---------------------------------------------------------------- Altane
def altane(g):
    ob = dict(r=.16, alt=.14, mat='SteinHell')
    wand1(g, A_S, AW, AO, FUSS, 6.60, [(Loch(-.935, .85, 4.80, 6.13), dict(ob)), (Loch(.97, .86, 4.80, 6.13), dict(ob)), (Loch(.015, .89, 1.25, 2.86), dict(ob, r=.18, gitter=(5, 8)))], OCKER, .30)
    oval = lambda s, y, b, h: (Op(s, b, y - h / 2, y + h / 2, 'oval'), dict(rundum=.055, mat=OCKER, dep=.30))
    wand1(g, A_O, -AZ, 0, FUSS, 6.60, [oval(-1.48, 6.06, .47, .52), oval(-1.36, 2.33, .41, .49)], OCKER, .38)
    wand1(g, A_W, 0, AZ, FUSS, 6.60, [], OCKER, .42)
    P = [(AW, 0), (AW, AZ), (AO, AZ), (AO, 0)]
    g.sweep(RUSS, P, [(-.02, 6.50), (.02, 6.51), (.03, 6.56), (.07, 6.60), (.08, 6.64), (.16, 6.70), (.17, 6.74), (.22, 6.75), (.23, 6.83), (.20, 6.86), (-.40, 6.88)], **RK)
    innen = [(AW + .34, 0), (AW + .34, AZ - .34), (AO - .34, AZ - .34), (AO - .34, 0)]
    g.sweep(RUSS, P, [(-.02, 6.86), (-.02, 7.06), (-.05, 7.10), (-.345, 7.10)], **RK)
    g.sweep(RUSS, innen[::-1], [(0, 6.86), (0, 7.10)], **RK)
    g.poly('Platten', [(x, 6.90, z) for x, z in innen], n=(0, 1, 0), age=.5, ash=1)
    # Handlauf: außen, oben und innen profiliert
    g.sweep(RUSS, P, [(-.29, 7.62), (-.05, 7.62), (-.05, 7.64), (-.01, 7.66), (.02, 7.68), (.02, 7.74), (0, 7.78), (-.33, 7.78)], **RK)
    g.sweep(RUSS, innen[::-1], [(-.06, 7.62), (.05, 7.62), (.05, 7.64), (.02, 7.66), (.01, 7.74), (.01, 7.775), (-.03, 7.78)], **RK)
    pf = [(-1.865, .43), (1.995, .47), (3.83, .46)]
    for s, b in pf:                                          # Postamente mit eingetieftem Spiegel
        d = -.17
        g.pfosten(A_S, s, b - .06, 6.87, .915, .36, d, RUSS, **rk(.68))
        if not lmlib.GROB:
            g.sweep(RUSS, [(s - b * .28, 7.12), (s - b * .28, 7.56), (s + b * .28, 7.56), (s + b * .28, 7.12)], [(.012, 0), (.012, .012), (-.012, .012), (-.012, 0)], w=A_S, plane='v', closed=True, base=d + .18, **rk(.4))
    al = zufall(77, .16, .10, .30, .06)
    seg = 4 if lmlib.GROB else 9

    def docke(w, s):
        x, z = w.xz(s, -.17)
        k = dict(age=al(), ash=0)
        pr = [(.80, 0), (.80, .07), (.55, .10), (.50, .13), (.92, .24), (1.0, .33), (.86, .45), (.50, .62), (.42, .74), (.60, .79), (.60, .82), (.48, .85), (.80, .92), (.80, 1)]
        if lmlib.GROB:
            pr = [(.8, 0), (.95, .3), (.5, .7), (.8, 1)]
        g.lathe('SteinHell', (x, z), [(a * .088, 7.10 + b * .52) for a, b in pr], seg, **k)
    if not lmlib.FLACH:
        for a, b, n in ((-1.65, 1.76, 17), (2.23, 3.60, 7)):
            for i in range(n):
                docke(A_S, a + (b - a) * (i + .5) / n)
        for w, a, b in ((A_O, -AZ + .42, -.05), (A_W, .05, AZ - .42)):
            for i in range(10):
                docke(w, a + (b - a) * (i + .5) / 10)
    else:
        for w, a, b in ((A_S, AW, AO), (A_O, -AZ, 0), (A_W, 0, AZ)):
            g.rect(w, a, b, 7.1, 7.62, -.17, 'SteinHell', age=.45, ash=0)
    # Regenrohr und Inschrift
    g.tube('KupferBraun', [A_S.p3(2.18, .06, 6.64), A_S.p3(2.18, .06, .12)], .035, 6, age=.5, ash=0)
    if not lmlib.GROB:
        for i, t in enumerate(('MUSEUM', 'FÜR', 'SÄCHSISCHE', 'VOLKSKUNST')):
            schrift(g, A_S, 3.10, 2.70 - .157 * i, .105, t, .014, mat='Rotguss', dick=.15, spat=.20)


# ---------------------------------------------------------------- Giebel
def spirale(cx, cy, r0, r1, a0, a1, n=22):
    """Schnecke um (cx, cy): Halbmesser von r0 auf r1, Winkel in Grad gegen den Uhrzeigersinn"""
    n = max(5, n // 4) if lmlib.GROB else n
    t = np.linspace(0, 1, n)
    r = r0 + (r1 - r0) * t ** .85
    a = np.radians(a0 + (a1 - a0) * t)
    return list(zip(cx + r * np.cos(a), cy + r * np.sin(a)))


def wulst(g, w, P, b, h, d, mat=RUSS, alt=.40):
    """gerundetes Rollwerkband auf der Platte"""
    if lmlib.GROB:
        return
    P = [tuple(p) for p in P]
    g.sweep(mat, P, [(b, 0), (b, h * .55), (b * .72, h * .92), (b * .3, h), (-b * .3, h * .86), (-b * .72, h * .55), (-b, 0)], w=w, plane='v', base=d, caps=True, **rk(alt))


def buckel(g, w, s, y, r, d, mat=RUSS, alt=.55):
    if lmlib.GROB:
        return
    g.scheibe(w, s, y, [(r * 1.25, d), (r * 1.2, d + r * .28), (r * .98, d + r * .34)] + [(r * math.cos(t), d + r * .34 + r * .8 * math.sin(t)) for t in np.linspace(.15, math.pi / 2, 4)], 12, mat, **rk(alt))


def volute_unten(g, w, q):
    """seitliches Rollwerk am Giebelgeschoss, rechts q = 1: große Schnecke, Pfeilerstumpf, geschwungener Anstieg zum Gesims"""
    A = [(2.12, 8.86), (2.12, 10.80), (2.24, 10.82), (2.35, 10.78), (2.405, 10.68), (2.38, 10.57), (2.33, 10.50), (2.38, 10.32), (2.46, 10.13), (2.59, 9.96), (2.76, 9.84), (2.76, 9.62),
         (3.09, 9.62), (3.24, 9.61), (3.42, 9.54), (3.57, 9.40), (3.66, 9.22), (3.67, 9.05), (3.63, 8.86)]
    m = lambda P: [(s * q, y) for s, y in (P if q > 0 else P[::-1])]
    d0, d1 = GD - .30, GD
    platte(g, w, m(A), d0, d1, RUSS, .02, True, **RK)
    # Pfeilerstumpf mit Deckplatte
    s0, s1 = sorted((2.77 * q, 3.08 * q))
    koerper(g, w, s0, s1, 9.40, 10.00, d0 + .02, d1 + .06, RUSS, **RK)
    koerper(g, w, s0 - .04, s1 + .04, 9.99, 10.09, d0 - .02, d1 + .10, RUSS, faces='flrtb', **rk(.75))
    if lmlib.GROB:
        return
    B = lambda P, b=.034, h=.055, al=.38: wulst(g, w, m(P), b, h, d1, alt=al)
    B([(2.20, 10.44)] + spirale(2.275, 10.68, .10, .035, 200, -160, 14))
    B([(3.62, 8.92)] + [(s - .05 * (s > 2.5), y - .05) for s, y in A[-3:11:-1]][:5] + [(3.12, 9.56)], .028)
    B(spirale(3.35, 9.20, .24, .05, -75, 420, 34), .036, .06)
    B(spirale(2.93, 9.22, .17, .045, 250, -230, 26), .032, .055)
    B([(2.93, 8.92), (3.06, 8.96), (3.18, 8.94), (3.32, 8.92)], .026)
    B(spirale(2.42, 9.20, .15, .04, -100, 380, 26), .032, .055)
    B([(2.22, 9.42), (2.30, 9.60), (2.45, 9.66), (2.60, 9.58), (2.66, 9.42)], .030)
    B([(2.28, 10.36), (2.27, 10.12), (2.36, 9.94), (2.50, 9.82), (2.66, 9.76)], .030)
    B([(2.20, 8.98), (2.40, 8.96), (2.62, 9.00), (2.72, 9.14)], .026)
    for s, y, r in ((2.42, 9.82, .055), (2.32, 10.20, .030), (2.63, 9.24, .035), (2.70, 9.62, .030), (3.12, 9.44, .040), (3.56, 9.02, .030), (3.14, 9.05, .030), (2.22, 9.10, .026), (2.24, 9.86, .028), (2.24, 9.62, .026)):
        buckel(g, w, s * q, y, r, d1)


def volute_oben(g, w, q):
    """Rollwerk neben dem Attikafeld mit frei sitzender Kugelschnecke"""
    A = [(1.10, 11.30), (1.10, 11.92), (1.20, 11.92), (1.30, 11.86), (1.42, 11.88), (1.52, 11.95), (1.66, 11.97), (1.84, 11.95), (1.98, 11.88), (2.08, 11.76), (2.12, 11.61), (2.10, 11.45), (2.04, 11.30)]
    m = lambda P: [(s * q, y) for s, y in (P if q > 0 else P[::-1])]
    d0, d1 = GD - .30, GD
    platte(g, w, m(A), d0, d1, RUSS, .02, True, **RK)
    if lmlib.GROB:
        return
    g.scheibe(w, 1.275 * q, 12.00, [(.115, d0 + .04), (.125, d0 + .06), (.125, d1 + .02), (.105, d1 + .05), (.05, d1 + .055), (0, d1 + .055)], 16, RUSS, **RK)
    g.scheibe(w, 1.275 * q, 12.00, [(0, d0 + .04), (.115, d0 + .04)], 16, RUSS, **RK)
    B = lambda P, b=.032, h=.055, al=.38: wulst(g, w, m(P), b, h, d1, alt=al)
    g.sweep(RUSS, m(spirale(1.275, 12.00, .10, .03, -90, 250, 16)), [(.018, 0), (.012, .02), (-.012, .02), (-.018, 0)], w=w, plane='v', base=d1 + .05, caps=True, **rk(.4))
    B(spirale(1.86, 11.62, .235, .045, 100, -390, 34), .036, .06)
    B([(1.86, 11.87), (1.70, 11.89), (1.54, 11.85), (1.43, 11.76)], .030)
    B(spirale(1.38, 11.52, .15, .04, 60, -400, 24), .030)
    B([(1.55, 11.38), (1.62, 11.50), (1.60, 11.64), (1.52, 11.72)], .028)
    for s, y, r in ((1.55, 11.76, .042), (1.68, 11.74, .030), (1.72, 11.42, .028), (1.20, 11.76, .034), (1.18, 11.40, .026), (2.02, 11.40, .026), (1.49, 11.60, .024)):
        buckel(g, w, s * q, y, r, d1)


def giebel(g):
    w = SUED
    F = GD
    # Wand hinter der Altane und Gesims in Höhe der Balustrade
    wand1(g, w, W0, AW, FUSS, 7.70, [], OCKER, .42)
    wand1(g, w, AW, E0, 6.8, 7.70, [], OCKER, .35)
    g.rect(w, AO - .05, E0, FUSS, 6.8, 0, OCKER, age=.4, ash=0)
    P = [(W0, -.45), (W0, 0), (E0, 0), (E0, -.45)]
    g.sweep(RUSS, P, [(-.02, 7.60), (.03, 7.62), (.04, 7.68), (.10, 7.73), (.11, 7.78), (.20, 7.83), (.21, 7.89), (.18, 7.91), (-.05, 7.93)], caps=True, **RK)
    wand1(g, w, W0, E0, 7.90, 8.73, [], 'PutzWeiss', .42)
    R = Flucht((E0, -.45), (W0, -.45), -E0)
    g.sweep(RUSS, P, [(-.02, 8.68), (.05, 8.70), (.06, 8.73), (.12, 8.76), (.12, 8.83), (.09, 8.86), (-.45, 8.87)], caps=True, **RK)
    wd = [(Flucht((W0, -.45), (W0, 0), -.45), -.45, 0), (Flucht((E0, 0), (E0, -.45), 0), 0, .45)]
    for v, a, b in wd:
        g.rect(v, a, b, 7.90, 8.73, 0, OCKER, age=.4, ash=0)
    for q in (-1, 1):                                        # Eckpfeiler mit Spiegel
        a, b = sorted((3.60 * q, 4.05 * q))
        g.box(w, a, b, 7.91, 8.70, 0, .07, RUSS, faces='flr', **RK)
        g.box(w, a - .03, b + .03, 7.91, 8.03, 0, .10, RUSS, faces='flrt', **RK)
        if not lmlib.GROB:
            g.sweep(RUSS, [(a + .09, 8.12), (a + .09, 8.60), (b - .09, 8.60), (b - .09, 8.12)], [(.012, 0), (.012, .014), (-.012, .014), (-.012, 0)], w=w, plane='v', closed=True, base=.07, **rk(.4))
    # Wappenstein auf eigener Konsole
    platte(g, w, [(-.20, 7.92), (-.29, 8.16), (.29, 8.16), (.20, 7.92)], 0, .20, RUSS, **RK)
    g.box(w, -.27, .27, 8.16, 8.86, 0, .19, RUSS, faces='flr', **RK)
    g.sweep(RUSS, [(-.27, 0), (-.27, .19), (.27, .19), (.27, 0)], [(0, 8.82), (.03, 8.84), (.07, 8.89), (.07, 8.96), (.04, 8.98), (-.19, 9.00)], w=w, **rk(.75))
    x, y, z = w.p3(0, .19, 8.49)
    g.fig('jh_wappen', x, y, z, w.yaw(0), 1.0, RUSS)
    # Giebelgeschoss
    o = [Op(q * .96, .84, 8.88, 10.16) for q in (-1, 1)]
    for e in o:
        e.flach = lmlib.FLACH
    g.panel(w, -2.16, 2.18, 8.86, 10.40, o, d=F, mat='PutzWeiss', age=.36, ash=0)
    for e in o:
        r0, g.raum = g.raum, MUSEUM
        g.fenster(w, e, .22, d=F, frame=[(.17, 0), (.17, .05), (.10, .055), (.085, .035), (.02, .03), (0, .015)], cols=1, rows=1, rahmen=.06, glas='GlasHaus', holz='FensterRotbraun', mat=RUSS, age=.35, ash=0)
        g.raum = r0
        fluegel(g, w, e, F - .20, 'FensterRotbraun')
    S_ = [(-2.16, F - TIEF), (-2.16, F), (2.18, F), (2.18, F - TIEF)]
    for a in (-2.16, 2.18):
        g.box(w, a - .001, a + .001, 8.86, 10.4, F - TIEF, F, 'PutzWeiss', faces='lr', age=.5, ash=0)
    g.sweep(RUSS, S_, [(-.01, 10.33), (.03, 10.35), (.04, 10.40), (.06, 10.42), (.06, 10.45), (.02, 10.46), (.02, 10.82), (.05, 10.84), (.06, 10.88), (.14, 10.92), (.15, 10.96), (.22, 10.98), (.23, 11.05), (.20, 11.08), (-TIEF, 11.10)], w=w, **RK)
    if not lmlib.GROB:                                       # Zahnschnitt unter der Hängeplatte
        for s in np.arange(-2.12, 2.15, .19):
            g.box(w, s, s + .10, 10.87, 10.93, F + .03, F + .13, RUSS, faces='flrb', **rk(.5))
    # Attika mit Rollwerkfeld
    koerper(g, w, -2.11, 2.11, 11.07, 11.31, F - TIEF + .02, F, RUSS, **RK)
    koerper(g, w, -1.15, 1.15, 11.30, 12.30, F - TIEF + .04, F, RUSS, **rk(.5))
    for q in (-1, 1):
        a, b = sorted((.93 * q, 1.12 * q))
        g.box(w, a, b, 11.31, 11.86, F, F + .055, 'Stone', faces='flrtb', c=.01, age=.12, ash=0)      # erneuerte helle Lisenen
        g.box(w, a - .02, b + .02, 11.86, 12.26, F, F + .06, RUSS, faces='flrtb', c=.01, **RK)
    g.scheibe(w, 0, 11.82, [(.34, F), (.34, F + .05), (.31, F + .065), (.28, F + .05), (.25, F + .03), (.235, F + .075), (.20, F + .10), (0, F + .105)], 28, RUSS, **rk(.45))
    for q in (-1, 1):
        m = lambda P: [(s * q, y) for s, y in (P if q > 0 else P[::-1])]
        B = lambda P, b=.028, h=.05: wulst(g, w, m(P), b, h, F, alt=.36)
        B(spirale(.72, 11.56, .16, .035, 60, -400, 26))
        B([(.80, 11.72), (.66, 11.82), (.50, 11.78), (.44, 11.62), (.38, 11.48), (.24, 11.42)])
        B(spirale(.50, 12.08, .095, .03, 250, -160, 18), .022)
        B([(.88, 11.90), (.78, 12.02), (.64, 12.00), (.56, 11.92)], .024)
        B([(.86, 12.18), (.72, 12.12), (.60, 12.18), (.42, 12.20)], .020)
        for s, y, r in ((.40, 11.95, .030), (.56, 11.62, .028), (.80, 11.96, .030), (.30, 12.17, .026), (.84, 11.40, .024), (.52, 11.40, .024), (.14, 11.38, .022), (.70, 11.94, .022)):
            buckel(g, w, s * q, y, r, F)
        volute_unten(g, w, q)
        volute_oben(g, w, q)
    k = [(-1.10, F - TIEF + .04), (-1.10, F), (1.10, F), (1.10, F - TIEF + .04)]
    g.sweep(RUSS, k, [(0, 12.24), (.05, 12.26), (.06, 12.29), (.09, 12.32), (.09, 12.37), (.02, 12.39), (0, 12.40), (0, 12.72), (.05, 12.74), (.07, 12.78), (.16, 12.80), (.18, 12.86), (.16, 12.89), (-TIEF, 12.90)], w=w, **RK)
    g.rect(Flucht(w.xz(1.1, F - TIEF + .04), w.xz(-1.1, F - TIEF + .04), -1.1), -1.1, 1.1, 12.2, 12.9, 0, RUSS, **RK)
    # Dreiecksgiebel mit senkrechter Fuge, Aufsatzblock und Fangstange
    T = [(-1.16, 12.88), (0, 13.44), (1.16, 12.88)]
    for d, wv in ((F - .02, w), (0, Flucht(w.xz(1.3, F - TIEF + .06), w.xz(-1.3, F - TIEF + .06), -1.3))):
        s = np.array([-1.16, 0, 1.16])
        g.between(wv, s, np.full(3, 12.88), np.array([12.88, 13.46, 12.88]), d, RUSS, **rk(.45))
    g.sweep(RUSS, [(-1.30, 12.86), (0, 13.50), (1.30, 12.86)], [(.09, F - TIEF + .02), (.09, F + .17), (.05, F + .17), (.03, F + .13), (-.01, F + .12), (-.03, F + .05), (-.06, F + .04), (-.07, F - .02)], w=w, plane='v', caps=True, **RK)
    koerper(g, w, -.17, .17, 13.40, 13.68, F - .30, F + .12, RUSS, **RK)
    koerper(g, w, -.23, .23, 13.68, 13.80, F - .35, F + .17, RUSS, faces='flrtb', **rk(.75))
    g.tube('Eisen', [w.p3(0, F - .08, 13.78), w.p3(0, F - .08, 14.20)], .012, 4, **N0)
    # Putzwand hinter dem Schmuckgiebel schließt den Dachraum
    g.poly(OCKER, [(-RX + .05, 7.75, -.46), (RX - .05, 7.75, -.46), (FX - .03, FY, -.46), (0, FI - .04, -.46), (-FX + .03, FY, -.46)], n=(0, 0, 1), age=.5, ash=0)


# ---------------------------------------------------------------- Eingangspavillon
def portal(g):
    """Rundbogenportal aus gefugten Quadern, Schlussstein mit Tier, Prellsteine, genagelte Holztür mit Zierwerk"""
    w, c, yk, r0, r1, dt = P_S, 6.00, 2.36, .84, 1.27, .055
    o = Op(c, 2 * r0, .15, yk, 'arch')
    al = zufall(31, .50, .10, .05, .05)
    S_ = 'Stone'
    k = lambda: dict(age=al(), ash=0)
    if lmlib.FLACH:
        g.rect(w, c - r1, c + r1, FUSS, 3.4, .02, S_, age=.45, ash=0)
        g.rect(w, o.a, o.b, .2, 3.0, .04, 'TuerDunkel', **N0)
        return o
    dep = .42
    g.sweep(S_, o.contour(), [(0, 0), (0, -dep)], w=w, plane='v', age=.5, ash=0)
    LAG = [.55, 1.04, 1.49, 1.95, yk]
    for q in (-1, 1):
        a, b = sorted((c + q * r0, c + q * r1))
        for u, v in zip(LAG, LAG[1:]):
            platte(g, w, [(a, u + .006), (a, v - .006), (b, v - .006), (b, u + .006)], 0, dt, S_, .018, **k())
        a, b = sorted((c + q * (r0 - .02), c + q * (r1 + .07)))
        platte(g, w, [(a, FUSS), (a, .55), (b, .55), (b, FUSS)], 0, .20, RUSS, .025, age=.5, ash=0)
    n = 5
    a0 = math.radians(17.5)                                  # halbe Öffnung des Schlusssteins
    for q in (-1, 1):
        for i in range(n):
            u, v = [(math.pi / 2 - a0) * j / n for j in (i, i + 1)]
            e = .006 / r0
            t = np.linspace(u + (e if i else 0), v - e, 4)
            P = [(c + q * r1 * math.cos(x), yk + r1 * math.sin(x)) for x in t] + [(c + q * r0 * math.cos(x), yk + r0 * math.sin(x)) for x in t[::-1]]
            platte(g, w, P[::-1] if q > 0 else P, 0, dt, S_, .018, **k())
    platte(g, w, [(c - .245, yk + .80), (c - .39, 3.66), (c + .39, 3.66), (c + .245, yk + .80)], 0, .10, S_, .02, age=.40, ash=0)
    x, y, z = w.p3(c, .10, 3.42)
    g.fig('jh_tier', x, y, z, w.yaw(c), 1.0, 'Stone')
    # Stufe und Tür
    g.box(w, c - r0 + .02, c + r0 - .02, FUSS, .20, -dep, .03, 'GranitGrau', faces='ft', age=.4, ash=0)
    g.box(w, c - .62, c + .62, .20, .38, -dep, -.12, 'GranitGrau', faces='flrt', c=.01, age=.2, ash=0)
    d, M = -dep + .05, 'TuerDunkel'
    s = o.ss()
    g.between(w, s, np.full_like(s, .2), o.hi(s), d, M, age=.35, ash=0)
    if lmlib.GROB:
        return o
    N = lambda a, b, u, v, t, al=.3, f='flrtb': g.box(w, a, b, u, v, d, d + t, M, faces=f, c=.008, age=al, ash=0)
    g.sweep(M, o.contour(), [(0, .07), (-.09, .07), (-.10, .05), (-.10, 0)], w=w, plane='v', base=d, age=.3, ash=0)
    N(c - .80, c + .80, 2.33, 2.50, .11, .2)
    for i in range(18):                                      # Zahnschnitt am Kämpferholz
        a = c - .78 + i * 1.56 / 18
        N(a, a + .045, 2.27, 2.34, .09, .4, 'flrb')
    for i in range(9):                                       # Oberlicht aus senkrechten Brettern
        a = c - .72 + i * 1.44 / 9
        h = min(float(o.hi(a + .02)), float(o.hi(a + .14))) - .10
        if h > 2.56:
            N(a + .006, a + .154, 2.50, h, .02, .1 + .5 * (i % 3) / 2, 'flr')
    for a, b in ((c - .74, c - .56), (c + .56, c + .74)):
        N(a, b, .38, 2.28, .06)
    N(c - .56, c - .46, .38, 2.28, .085)
    N(c + .46, c + .56, .38, 2.28, .085)
    N(c - .46, c + .46, 2.14, 2.28, .085)
    N(c - .46, c + .46, .38, .62, .085)
    for i in range(6):
        a = c - .46 + i * .92 / 6
        N(a + .005, a + .148, .62, 1.33, .045, .1 + .1 * (i % 3), 'flr')
    N(c - .32, c + .32, 1.27, 1.36, .075)
    # Guckfenster mit geschmiedeten Ranken
    f = Op(c, .52, 1.40, 2.00, 'seg', .07)
    h = d + .085
    g.sweep(M, f.contour(), [(.06, -.04), (.06, .015), (0, .015), (0, -.04)], w=w, plane='v', base=h, caps=True, age=.2, ash=0)
    vor, g.grp = g.grp, 'nah'
    Z = dict(age=.1, ash=0)
    stab(g, w, (c, 1.40), (c, 2.05), .022, .02, h, 'EisenHell', **Z)
    for q in (-1, 1):
        for y in (1.50, 1.68, 1.86):
            L = [(c + q * (.02 + .085 * t), y + .04 * math.sin(3 * t)) for t in np.linspace(0, 1, 4)]
            K = [(c + q * (.150 + .065 * (1 - .75 * t) * math.cos(4.4 + 7.5 * t)), y + .02 + .065 * (1 - .75 * t) * math.sin(4.4 + 7.5 * t)) for t in np.linspace(0, 1, 16)]
            g.tube('EisenHell', [w.p3(s_, h + .012, y_) for s_, y_ in L + K], .010, 5, **Z)
    g.tube('EisenHell', [w.p3(c + .40, h + t, y) for t, y in ((.0, 1.28), (.05, 1.30), (.06, 1.45), (.05, 1.62), (0, 1.64))], .012, 6, **Z)     # Griffstange
    g.lathe('EisenHell', (c + .40, h + .03), [(.0, 1.15), (.028, 1.16), (.032, 1.19), (.02, 1.215), (0, 1.22)], 8, w=w, **Z)
    g.grp = vor
    return o


def pavillon(g):
    q = portal(g)
    q.flach = lmlib.FLACH
    wand1(g, P_S, E0 - .1, PO, FUSS, 4.25, [], OCKER, .30, offen=[q])
    L, m = zwilling(1.95, 2.66, 3.16, 3.92, 1.10, 2.60, .16)
    wand1(g, P_O, -PZ, -PZ + P_O.L, FUSS, 4.25, [(e, dict(gitter=(4, 8), r=.16, mat='SteinHell', alt=.12)) for e in L], OCKER, .40, doppel=[m])
    g.box(P_O, 7.05, 7.33, 1.20, 1.72, 0, .09, 'BlechDunkel', age=.4, ash=0)
    g.box(P_O, 1.28, 1.40, 1.30, 1.50, 0, .05, 'BlechDunkel', age=.2, ash=0)
    g.box(P_S, 7.41, 8.06, 1.49, 1.99, 0, .035, 'BronzeDiez', c=.008, age=.5, ash=0)
    if not lmlib.GROB:                                       # Tafeltext nur als Relief, der Wortlaut ist auf den Fotos nicht lesbar
        r = np.random.default_rng(8)
        for y in np.arange(1.90, 1.55, -.050):
            s = 7.47
            while s < 7.94:
                b = min(float(r.uniform(.03, .10)), 8.0 - s)
                g.box(P_S, s, s + b, y - .010, y + .010, .035, .039, 'BronzeDiez', faces='f', age=.05, ash=0)
                s += b + .016
    P = [(E0, PZ), (PO, PZ), (PO, -7.78)]
    g.sweep('SteinHell', P, [(-.02, 4.14), (.03, 4.16), (.04, 4.20), (.10, 4.24), (.11, 4.28), (.20, 4.31), (.20, 4.36), (-.02, 4.38)], age=.35, ash=0)
    ra, y0, yo = .28, 4.37, 7.50
    xo, zs, zh = PO + ra, PZ + ra, -3.30                      # Dachkante, Gratfuß an der Wand
    A, B, C, D, G_ = (E0, y0, zs), (xo, y0, zs), (E0, yo, zh), (xo, y0, -7.95), (E0, yo, -7.95)
    flaeche(g, ZIEGEL, [A, B, C, C], .9, age=.30, ash=1)
    flaeche(g, ZIEGEL, [B, D, G_, C], .9, age=.36, ash=1)
    first(g, B, C, .095, ZIEGEL, .01)
    ziegelkante(g, A, B, (0, 0, 1), u=ra - .15)
    ziegelkante(g, B, D, (1, 0, 0), u=ra - .15)
    ziegelkante(g, D, (D[0] - .4, D[1], D[2]), (0, 0, -1), .06)
    rinne(g, [(E0, zs), (xo, zs), (xo, -7.90)], y0 + .03, mat='Kupfer', r=.062)
    m = (yo - y0) / (zs - zh)
    schneefang(g, (E0 + .15, y0 + .42 * m, zs - .42), (xo - .66, y0 + .42 * m, zs - .42), .20, .9)
    fallrohr(g, P_O, 8.16 - .45, 4.40, d=.10, knick=4.0, aus=.33)
    # Walmgaube über dem Doppelfenster
    xf, y1 = 7.85, 5.98
    dx = lambda y: E0 + (xo - E0) * (yo - y) / (yo - y0)       # Lage der Ostfläche in Höhe y
    v = Flucht((xf, -2.95), (xf, -5.50), 2.95)
    yf = y0 + (xo - xf) * (yo - y0) / (xo - E0)
    holzfront(g, v, [('f', 2.95 + .85 * i, 2.95 + .85 * (i + 1)) for i in range(3)], yf - .06, y1, holz='NstTuerBraun')
    for e, n in ((-2.95, 1), (-5.50, -1)):
        g.poly('PutzOcker', [(xf, yf - .05, e), (xf, y1, e), (dx(y1), y1, e)], n=(0, 0, n), age=.62, ash=0)
    zg, yt, yg, u = -4.225, 5.99, 7.33, .22
    S1, S2, H = (xf + u, yt, -2.95 + u), (xf + u, yt, -5.50 - u), (6.45, yg, zg)
    K1, K2, K3 = (dx(yt) - .1, yt, -2.95 + u), (dx(yt) - .1, yt, -5.50 - u), (dx(yg) - .1, yg, zg)
    flaeche(g, ZIEGEL, [S1, S2, H, H], .9, age=.32, ash=1)
    flaeche(g, ZIEGEL, [K1, S1, H, K3], .9, age=.30, ash=1)
    flaeche(g, ZIEGEL, [S2, K2, K3, H], .9, age=.40, ash=1)
    ziegelkante(g, K1, S1, (0, 0, 1))
    ziegelkante(g, K2, S2, (0, 0, -1))
    ziegelkante(g, S1, S2, (1, 0, 0))
    for a, b in ((S1, H), (S2, H), (H, K3)):
        first(g, a, b, .085, ZIEGEL, .01)
    if not lmlib.GROB:
        g.poly('NstTuerBraun', [(x, yt - .03, z) for x, z in ((K1[0], K1[2]), (S1[0], S1[2]), (S2[0], S2[2]), (K2[0], K2[2]))], n=(0, -1, 0), age=.5, ash=0)
        rinne(g, [(S1[0], S1[2]), (S2[0], S2[2])], yt + .02, mat='KupferBraun', r=.05)


def suedturm(g):
    T = T_S
    a, b = T.w[1].ort(7.54, -6.81), T.w[1].ort(8.17, -7.44)
    c = (a + b) / 2
    turm(g, T, {0: [(Loch(.015, .95, 11.22, 12.60), dict(r=.17))], 1: [(Loch(c, b - a, (6.66, 7.00), (8.33, 8.58)), dict(gitter=(6, 10), r=.12))],
                2: [(Loch(T.z + 8.82, .84, 11.35, 12.70), dict(r=.14)), (Loch(T.z + 8.82, .84, 8.59, 10.05), dict(r=.14))],
                3: [(Loch(0, .62, (7.35, 7.60), (8.45, 8.70)), dict(r=.12)), (Loch(.05, .52, 1.45, 2.35), dict(r=.12, gitter=(4, 5)))]}, 5)


def bau():
    g = Geo()
    altane(g)
    giebel(g)
    pavillon(g)
    suedturm(g)
    eckquader(g, WEST, 0, SUED, W0, .15, 7.58, 31)
    return g


def strahler():
    """Leuchte im Portalbogen"""
    x, z = P_S.xz(6.0, -.20)
    return [((x, 2.95, z), 25.0)]


ANSICHTEN = {'strasse': ansicht((12.5, 1.7, 17.0), (2.5, 6.8, 0), 55), 'giebel': ansicht((1.0, 9.5, 10.5), (0, 10.4, 0), 50), 'portal': ansicht((7.2, 1.7, 5.2), (5.6, 2.3, .3), 60)}
