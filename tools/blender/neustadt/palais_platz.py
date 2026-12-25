"""Japanisches Palais, Straßenflügel am Palaisplatz: nördlicher und östlicher Eckpavillon, Rücklagen, Dach und Hofwand (ohne Portikus)."""
from palaislib import *

INFO = info("palais_platz.glb", "Japanisches Palais, Flügel am Palaisplatz mit zwei Eckpavillons. Grundriss LoD2, Achsen und Höhen aus Fotos.")
AL = .30                                                      # Platzseite: überwiegend helle, ausgetauschte Steine
AE, AK = .42, .52                                             # Erdgeschoss und Keller: mehr alte, nachgedunkelte Quader, Verhältnis zum Obergeschoss im Foto 0,8
AS = .44                                                      # Seitenfronten der Pavillons
AX_P = (34.03, 30.65, 27.27)                                  # Achsen des Eckpavillons
AX_R = (23.20, 19.40, 15.60, 11.72)                           # Achsen der Rücklage


def pavillon(g, sg):
    """sg +1 Ostecke (a > 0), -1 Nordecke; die Achsen liegen spiegelbildlich, die Laufrichtung bleibt"""
    if sg > 0:
        P = [(RA, PNH), (PA, PNH), (PA, PNV), (PI_, PNV), (PI_, RN)]
    else:
        P = [(-PI_, RN), (-PI_, PNV), (-PA, PNV), (-PA, PNH), (-RA, PNH)]
    R = ring(P, (1, 2, 3))
    for a, b in ((0, 6), (6, 11), (11, 17)):
        eckwand(g, R[a:b], AL, AE)
    gurt(g, R, AL)
    gebaelk(g, R, AL)
    seite = Wand([P[1], P[2]])
    front = Wand([P[2], P[3]])
    if sg < 0:
        seite, front = front, seite
    for w, al, ist_front in ((front, AL, True), (seite, AS, False)):
        if ist_front:
            ax = [PA - a for a in AX_P] if sg > 0 else [a - PI_ for a in AX_P[::-1]]
        else:
            ax = [w.L / 2 + q * 3.55 for q in (-1, 0, 1)]
        sockelzone(g, w, .30, w.L - .30, ax, max(al, AK))
        erdgeschoss(g, w, .30, w.L - .30, ax, max(al, AE))
        og_pavillon(g, w, .30, w.L - .30, ax, al)
    a0, a1 = (PI_, PA) if sg > 0 else (-PA, -PI_)
    eckdach(g, a0, PNV, a1, PNH)
    T = Wand([(a1 + .7, PNV - .7), (a0 - .7, PNV - .7)])
    for q in (-1.55, 1.55) if sg < 0 else ():                      # am linken Pavillon zeigt das Frontfoto keine Gauben
        schleppgaube(g, T, T.L / 2 + q, 19.15, 19.95, .98, 1.45, 1.1)
    T = Wand([(PA + .7, PNH), (PA + .7, PNV)]) if sg > 0 else Wand([(-PA - .7, PNV), (-PA - .7, PNH)])
    for q in (-1.55, 1.55):
        schleppgaube(g, T, T.L / 2 + q, 19.15, 19.95, .98, 1.45, 1.1)


def ruecklage(g, sg):
    w = Wand([(PI_, RN), (POR, RN)]) if sg > 0 else Wand([(-POR, RN), (-PI_, RN)])
    ax = [PI_ - a for a in AX_R] if sg > 0 else [a - POR for a in AX_R[::-1]]
    m = [(p + q) / 2 for p, q in zip(ax[:-1], ax[1:])]
    felder = [(x - .46, x + .46) for x in m]
    sockelzone(g, w, 0, w.L, ax, AK, br=1.60)
    erdgeschoss(g, w, 0, w.L, ax, AE, 'arch', 1.60, 5.50, 2.42, nut=False, felder=felder)
    og_ruecklage(g, w, 0, w.L, ax, AL, 'seg', 1.62, felder=felder)
    P = [w.xz(0), w.xz(w.L)]
    gurt(g, P, AL)
    gebaelk(g, P, AL)
    fallrohr(g, w, .22 if sg > 0 else w.L - .22)
    fallrohr(g, w, w.L - .20 if sg > 0 else .20)
    T = Wand([w.xz(0, .85), w.xz(w.L, .85)])
    for x in (.233, .733):
        schleppgaube(g, T, T.L * x if sg > 0 else T.L * (1 - x), 19.35, 20.12, .98, 2.35, 3.1, steig=.36)


def hofwand(g):
    """Hofseite des Straßenflügels: genutetes Erdgeschoss, Rundbogenfenster, schwach vortretender Mittelrisalit"""
    A = .36
    rx = 9.35
    P = [(-HO, HN), (-rx, HN), (-rx, HN + .6), (rx, HN + .6), (rx, HN), (HO, HN)]
    wl, wm, wr = Wand([P[0], P[1]]), Wand([P[2], P[3]]), Wand([P[4], P[5]])
    for w, ax, og in ((wl, [HO - a for a in (19.0, 15.2, 11.4)], [HO - 22.75]), (wm, [rx - 6.1, rx, rx + 6.1], []), (wr, [a - rx for a in (11.4, 15.2, 19.0)], [22.75 - rx])):
        s0 = HO - HE if w is wl else 0
        s1 = w.L - (HO - HE) if w is wr else w.L
        mitte = w is wm
        br = 2.0 if mitte else 1.62
        hof_eg(g, w, s0, s1, ax, A, br, tuer=mitte)
        hof_og(g, w, 0, w.L, sorted(ax + og), A, 1.80 if mitte else 1.60)
    for i in (1, 3):
        g.sweep('Stone', [P[i], P[i + 1]], [(0, FUSS), (0, GV)], age=A, ash=1)
        g.sweep('Putz', [P[i], P[i + 1]], [(0, GV), (0, AR + .2)], age=A, ash=0)
    gurt(g, P, A + .15)
    hofgesims(g, P, A)


def hof_eg(g, w, s0, s1, achsen, alt, br, tuer=False):
    """genutetes Erdgeschoss im Hof"""
    ops = [bogenfenster(g, w, s, br, .12 if tuer else 1.62, 4.95 - br / 2, frame=FAE, alt=alt, tuer=tuer) for s in achsen]
    g.panel(w, s0, s1, FUSS, GV, ops, d=-.036, age=alt, ash=0)
    k = [s0] + [x for s in achsen for x in (s - br / 2 - .26, s + br / 2 + .26)] + [s1]
    for a, b in zip(k[::2], k[1::2]):
        g.sweep('Stone', [(a, -.036), (a, 0), (b, 0), (b, -.036)], [(.06, FUSS), (.06, 1.30), (.03, 1.36)] + nutprofil(1.40, GV - .32), w=w, smooth=False, age=alt + .06, ash=1)
    g.box(w, s0, s1, GV - .32, GV, -.036, 0, faces='fb', age=alt, ash=1)


def hof_og(g, w, s0, s1, achsen, alt, br, blind=(), unten=7.15, mat='Putz'):
    """verputzte Obergeschosse im Hof: Rundbogenfenster, darüber Stichbogenfenster des zweiten Geschosses"""
    ops = []
    for s in achsen:
        if s in blind:
            o = Op(s, br, unten, 11.30 - br / 2, 'arch')
            g.sweep('Stone', o.contour(), FAE + [(0, -.10)], w=w, plane='v', age=alt, ash=0)
            q = o.ss()
            g.between(w, q, o.lo(q), o.hi(q), -.10, mat, age=alt, ash=0)
            ops.append(o)
        else:
            ops.append(bogenfenster(g, w, s, br, unten, 11.30 - br / 2, frame=FAE, alt=alt))
        ops.append(fenster_(g, w, s, br, 13.42, 14.72, 'seg', .23, rows=3, kaempfer=None, alt=alt, bank=True, frame=FAE))
        g.box(w, s - br * .47, s + br * .47, 12.05, 12.98, 0, .025, mat, faces='flrt', age=alt, ash=0)
    lochwand(g, w, s0, s1, GU if unten > 7 else GU, AR + .2, ops, mat=mat, age=alt, ash=0)
    g.panel(w, s0, s1, GV, GU, [], mat=mat, age=alt, ash=0)
    m = sorted(achsen)
    for a, b in zip(m[:-1], m[1:]):                                # flache Lisenenfelder zwischen den Achsen
        if b - a < 5.2:
            c = (a + b) / 2
            q = [(c - .55, 7.7), (c - .55, 15.15), (c + .55, 15.15), (c + .55, 7.7)]
            g.sweep(mat, q, [(.0, 0), (0, .03), (-.05, .03), (-.07, 0)], w=w, plane='v', closed=True, age=alt, ash=0)


def hofgesims(g, P, alt):
    g.sweep('Stone', P, [(0, AR + .20), (.05, AR + .20), (.05, AR + .38), (.10, AR + .44), (.10, AR + .56), (.02, AR + .58)], age=alt + .15, ash=0)
    g.sweep('Putz', P, [(.02, AR + .58), (.02, HG + .20)], age=alt, ash=0)
    g.sweep('Stone', P, [(.02, HG + .20), (.10, HG + .24), (.14, HG + .36), (.40, HG + .44), (.42, HG + .66), (.52, HG + .84), (.55, HG + .96), (-.05, HG + 1.02)], age=alt + .28, ash=0)
    g.sweep(KU, P, [(.50, HG + .97), (.60, HG + 1.00), (.68, HG + 1.06), (.70, RI), (.66, RI), (.62, HG + 1.05), (.40, HG + 1.03)], age=.84, ash=0)


def bau():
    g = Geo()
    for sg in (1, -1):
        pavillon(g, sg)
        ruecklage(g, sg)
        a, b = (6.5, 27.2) if sg > 0 else (-27.2, -6.5)
        satteldach(g, RN - .85, a, HN + .65, b, (RN + HN) / 2, laengs='a')
        schornstein(g, sg * 17.9, (RN + HN) / 2 + .1, ab=.70)
    satteldach(g, RN + 2, -6.6, HN + 1.25, 6.6, (RN + HN) / 2, laengs="a")
    hofwand(g)
    kollision(g)
    return g


def kollision(g):
    """Straßenflügel mit beiden Pavillons bis zur Traufe, Dachkörper als Stufen"""
    V = -26.10
    R = [(-36.60, V), (-24.35, V), (-24.35, RN), (24.35, RN), (24.35, V), (36.60, V), (36.60, -13.70), (HO, -13.70), (HO, HN), (9.35, HN), (9.35, HN + .6), (-9.35, HN + .6), (-9.35, HN), (-HO, HN), (-HO, -13.70), (-36.60, -13.70)]
    g.kol(R, -3.0, 17.8)
    kasten_(g, -26, RN + 3.0, 26, HN - 3.0, 17.7, 20.6)
    for q in (-1, 1):
        x0, x1 = sorted((q * 26.0, q * 35.0))
        kasten_(g, x0, -24.4, x1, -15.4, 17.7, 23.6)


ANSICHTEN = {
    'front': ansicht((-8, 1.6, -82), (-14, 9, -25), 50, (300, 30)), 'pavillon': ansicht((-28, 1.6, -46), (-30, 9.5, -26), 66, (300, 30)),
    'nah': ansicht((-28.5, 1.4, -31.5), (-31.5, 4.0, -26), 74, (300, 30)), 'fenster': ansicht((-29, 9.8, -33), (-30.4, 10.4, -26), 60, (300, 30)), 'hof': ansicht((4, 1.6, 7), (-4, 8.5, -15), 72, (90, 48)),
}
