"""Sächsische Staatskanzlei, Ostkopf: zwei Eckpavillons, sieben Achsen, Portal mit Altan und Ovalfenster unter der Krone."""
from kanzleikopf import *

INFO = info("kanzlei_ost.glb", "Sächsische Staatskanzlei, östlicher Kopfbau. Grundriss aus LoD2, Achsen und Schmuck nach einem Schrägfoto und dem Luftbild; Höhen vom Westkopf übernommen.")
N0V, V0, V1, S1 = -32.2, -17.4, 12.2, 27.0
M = (V0 + V1) / 2
ACH = (4.05, 8.05, 12.0)
PV = 2.55                                                   # Vorsprung des Portals


def ostgiebel(g, w, m, alt):
    """Steinerner Aufsatz über der Mitte: Ovalfenster im Blattkranz, Schwunggiebel, Relief und Krone"""
    o = Op(m, 3.0, 25.55, 27.45, 'oval')
    d = .30
    r0, g.raum = g.raum, KELLER_
    g.fenster(w, o, .40, d=d, frame=[(.20, 0), (.20, .10), (.10, .12), (0, .05)], cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz=WEISS, age=alt, ash=0)
    g.raum = r0
    k = d - .38
    if not lmlib.FLACH:                                      # Strahlen von einem halbrunden Kern am oberen Rand
        for t in np.linspace(math.radians(182), math.radians(358), 13):
            p, e = np.array([m, 27.18]), np.array([m + 1.5 * math.cos(t), 26.5 + .95 * math.sin(t)])
            if e[1] > 27.1:
                continue
            n = p + (e - p) * .22
            g.sweep(WEISS, [tuple(e), tuple(n)], [(.022, 0), (.022, .05), (-.022, .05), (-.022, 0)], w=w, plane='v', base=k, **N0)
        for f in (.42, .74):
            P = [(m + 1.5 * f * math.cos(t), 27.18 + (26.5 + .95 * math.sin(t) - 27.18) * f) for t in np.linspace(math.radians(200), math.radians(340), 12)]
            g.sweep(WEISS, P, [(.02, 0), (.02, .045), (-.02, .045), (-.02, 0)], w=w, plane='v', base=k, **N0)
        g.scheibe(w, m, 27.18, [(.42, k), (.42, k + .05), (0, k + .06)], 14, WEISS, **N0)
    P = schwung([(m - 4.3, 25.15), (m - 3.7, 25.25), (m - 3.15, 25.75), (m - 2.95, 26.6), (m - 2.95, 26.6), (m - 2.95, 27.0), (m - 2.95, 27.0), (m - 2.3, 27.15), (m - 1.4, 27.95), (m, 28.35),
                 (m + 1.4, 27.95), (m + 2.3, 27.15), (m + 2.95, 27.0), (m + 2.95, 27.0), (m + 2.95, 26.6), (m + 2.95, 26.6), (m + 3.15, 25.75), (m + 3.7, 25.25), (m + 4.3, 25.15)], 6)
    stirnwand(g, w, P, 24.4, o, d=d, tief=.7, alt=alt, ash=0)
    Q = schwung([(m - 3.35, 26.98), (m - 2.9, 27.0), (m - 2.3, 27.15), (m - 1.4, 27.95), (m, 28.35), (m + 1.4, 27.95), (m + 2.3, 27.15), (m + 2.9, 27.0), (m + 3.35, 26.98)], 6)
    giebelgesims(g, w, Q, d=d, tief=1.4, dick=.34, aus=.40, alt=alt + .14)
    x, z = w.xz(m, d + .02)
    g.fig('sk_ovalkranz', x, 26.50, z, w.yaw(m), 1.0)
    x, z = w.xz(m, d - .02)
    g.fig('sk_giebelrolle', x, 28.62, z, w.yaw(m), 1.0)
    for k_ in (-1, 1):                                       # Kupferwangen am Anlauf
        g.sweep(GRUEN, schwung([(m + k_ * 4.3, 25.15), (m + k_ * 3.7, 25.25), (m + k_ * 3.15, 25.75), (m + k_ * 2.97, 26.6)][::-k_], 5), [(.02, -.72), (.02, .03), (-.06, .04)], w=w, plane='v', base=d, age=.4, ash=0)
    pfahl(g, w, m, -.1, .72, .46, 28.5, 29.45, alt + .2)
    pfahl(g, w, m, -.1, .54, .40, 29.45, 29.72, alt + .2)
    x, z = w.xz(m, -.1)
    g.fig('sk_krone', x, 29.70, z, w.yaw(m), 1.0)
    # Satteldach dahinter
    fy = 28.3
    a = lambda s, y, e: tuple(w.map(np.array(s), np.array(y), np.array(e)))
    for k_ in (-1, 1):
        P = [a(m + k_ * 3.0, 25.6, -.5), a(m + k_ * 3.0, 25.6, -7.5), a(m, fy, -7.5), a(m, fy, -.5)]
        dachteil(g, P if k_ < 0 else [P[1], P[0], P[3], P[2]])
    first(g, a(m, fy, -.5), a(m, fy, -7.5), .14)


def altan(g, w, m, alt):
    """seitliche Brüstungsfelder des Portals mit vier Schlitzen und gekehlte Anschlüsse an die Wand"""
    B = 3.66
    for k in (-1, 1):
        n = 5 if lmlib.GROB else 12
        t = np.linspace(0, math.pi / 2, n)
        # Hohlkehle von der Portalwange zur Wand, im Grundriss ein Viertelkreis
        R_ = 2.0
        P = [(m + k * (B + R_ * (1 - math.sin(x))), PV - .25 - R_ * (1 - math.cos(x)) * 1.05) for x in t[::-1]]
        P = [(m + k * (B + R_ + .02), 0)] + P + [(m + k * (B - .3), PV - .25)]
        P = P if k < 0 else P[::-1]
        for y0, y1, al, ash in ((FUSS, GU, alt + .1, 1), (GO, 12.0, alt + .08, 0)):
            g.sweep('Stone', P, [(0, y0), (0, y1)], w=w, smooth=True, age=al, ash=ash)
        for pr in (SOCKEL, SBAND, GURT):
            g.sweep('Stone', P, pr, w=w, age=alt + .14, ash=0)
        g.sweep(GRUEN, P, [(.10, 12.96), (.14, 13.0), (.14, 13.06), (-.34, 13.10)], w=w, caps=True, age=.4, ash=0)
        g.sweep('Stone', P, [(0, 11.95), (.05, 12.0), (.05, 12.14), (0, 12.18)], w=w, age=alt + .1, ash=0)
        g.sweep('Stone', P, [(-.32, 13.09), (-.32, 12.70), (0, 12.70), (.06, 12.74), (.10, 12.96)], w=w, caps=True, age=alt + .1, ash=0)
        g.poly('Platten', [(w.xz(*p)[0], 12.10, w.xz(*p)[1]) for p in P + [(m + k * (B - .3), 0)]], n=(0, 1, 0), age=.5, ash=0)
        # durchbrochene Brüstung: Stege zwischen den Schlitzen
        q = Wand([w.xz(*p) for p in P], glatt=True)
        m_ = 9 if not lmlib.GROB else 1
        for i in range(m_ + 1):
            s = q.L * (.06 + .88 * i / m_)
            pfahl(g, q, s, -.16, .09 if 0 < i < m_ else .24, .14, 12.1, 12.75, alt, unten=True)


def bau():
    g = Geo()
    al = ALT + .04
    pavillon(g, 1, V1, S1, 'sued', al, False, seed=200)
    pavillon(g, 1, N0V, V0, 'nord', al, False, seed=220)
    w0 = kopfwand(1, V0, V1, KMF)
    m = sn(w0, M)
    s = [m] + [m + k * a for a in ACH for k in (-1, 1)]
    w = kopfmitte(g, 1, V0, V1, sorted(s), al, 240, giebelachse=(m - 3.72, m + 3.72))
    for x in (.5, w.L - .5):
        rohr_(g, w, x, 23.6, stufen=((GU, .36), (6.2, .24)))
    ostgiebel(g, w, m, al + .06)
    altan(g, w, m, al)
    portal(g, w, m, PV, alt=al - .10)
    stufen(g, w, m, PV + .3, y1=3.2, n=10, br=4.2, h=.16, t=.32, y0=1.0)
    kopfdach(g, 1, V0, V1, w, ((71.6, V0 + 3.9), (71.6, M - 2.6), (71.6, V1 - 3.6), (64.4, V0 + 3.9)), (M - 7.9, M + 7.9))
    zeltdach(g, 1, 60.35, -6.35)
    kopf_kollision(g, 1, V0, V1, N0V, S1)
    kasten_(g, KMF - .1, M - 4.6, KMF + PV, M + 4.6, -1, 12.6)
    kasten_(g, KMF - 7, M - 3.0, KMF + .3, M + 3.0, 20, 27.4)
    for i in range(10):
        kasten_(g, KMF + PV, M - 4.2 - i * .32, KMF + PV + 1.0 + i * .32, M + 4.2 + i * .32, .8, 3.2 - i * .16)
    return g


ANSICHTEN = {
    'ost': ansicht((122, 1.7, 22), (77, 13, 0), 58, (110, 35)), 'portal': ansicht((93, 1.7, 3), (78, 8, -2.6), 66, (110, 38)), 'giebel': ansicht((104, 20, 6), (77, 26, -2.6), 34, (110, 38)),
    'suedost': ansicht((106, 1.7, 54), (72, 15, 20), 58, (140, 38)), 'dach': ansicht((118, 48, 30), (70, 26, -4), 56, (140, 45)),
}
