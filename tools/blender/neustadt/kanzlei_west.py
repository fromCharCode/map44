"""Sächsische Staatskanzlei, Westkopf am Carolaplatz: zwei Eckpavillons, Giebelrisalit mit Thermenfenster und Portal."""
from kanzleikopf import *

INFO = info("kanzlei_west.glb", "Sächsische Staatskanzlei, Kopfbau am Carolaplatz. Fehlt in den amtlichen Gebäudedaten; Grundriss aus dem Orthofoto, Achsen und Höhen aus einem entzerrten Frontfoto.")
N0V, V0, V1, S1 = -40.1, -25.3, 12.2, 27.0
M, MA = -7.0, -6.72                                         # Mitte des Risalits und der Fensterachsen daneben
RH, RF, RT = 7.65, 78.35, 1.60                              # Risalit: halbe Breite, Flucht, Vorsprung vor der Kopfmitte
GF_, GS = 24.42, 30.20                                      # Giebel: Fuß und Spitze


def risalit(g, alt):
    w = west(M - RH, M + RH, -RF)
    m = RH
    p = 3.62                                                # halbe Breite des Portalfelds
    quader(g, w, 0, w.L, [Loch(ganz=(m - p, m + p), zone=UGZ)], UGZ, alt + .10, 5, (0, w.L))
    quader(g, w, 0, w.L, [Loch(ganz=(m - p, m + p), zone=EGZ)], EGZ, alt, 6, (0, w.L))
    # Seitenwände des Risalits mit je einem schmalen Fenster
    for k in (0, 1):
        sw = nord(-RF, -RF + RT + .07, M - RH) if k == 0 else sued(-RF, -RF + RT + .07, M + RH)      # greift in die Rücklage, sonst bleibt an der Fase ein Schlitz
        quader(g, sw, 0, sw.L, [], UGZ, alt + .10, 7 + k, (0, sw.L))
        quader(g, sw, 0, sw.L, [], EGZ, alt, 8 + k, (0, sw.L))
        c = sw.L / 2
        ops = [fenster2(g, sw, Op(c, .62, a, b), dep=.26, frame=FASG, alt=alt, sp=2, ob=2) for a, b in ((13.0, 15.4), (18.6, 21.0))]
        feld(g, sw, 0, sw.L, GO, 23.6, ops, alt=alt)
    U = [(-RF + RT, M - RH), (-RF, M - RH), (-RF, M + RH), (-RF + RT, M + RH)]
    for pr in (SOCKEL, SBAND, GURT):
        for P in ((U[:2] + [w.xz(m - p, 0)]), ([w.xz(m + p, 0)] + U[2:])):
            zug(g, P, pr, alt=alt + .14)
    zug(g, U, [(0, 11.5), (.10, 11.52), (.10, 12.05), (.02, 12.14), (-.1, 12.15)], alt=alt + .08)
    # äußere Wandstreifen mit dem Gehänge, inneres Feld mit gebrochenem Giebel vertieft
    hw, ti = 3.45, .20
    haus = [(m - hw, 11.5), (m - hw, 26.55), (m, 28.95), (m + hw, 26.55), (m + hw, 11.5)]
    for a, b, k in ((0, m - hw, -1), (m + hw, w.L, 1)):
        feld(g, w, a, b, GO, 24.4, [], alt=alt)
        lisene(g, w, *((a, a + 1.35) if k < 0 else (b - 1.35, b)), GO, 23.1, d=.14, alt=alt)
        gehaenge(g, w, m + k * 5.84, 13.9, 22.85, alt)
        block(g, w, m + k * 5.84 - .42, m + k * 5.84 + .42, 12.15, 13.05, 0, .07, alt)
    giebellinie = lambda s: GF_ + .06 + (GS - .36 - GF_) * (1 - np.abs(s - m) / (RH + .78))       # bis unter das Giebelgesims
    s = np.array([0, m - hw])
    for a, b in ((0, m - hw), (m + hw, w.L)):
        s = np.linspace(a, b, 4)
        g.between(w, s, np.full(4, 24.3), giebellinie(s), 0, 'Stone', age=alt, ash=1)
    s = np.array([m - hw, m, m + hw])
    g.between(w, s, np.array([26.55, 28.95, 26.55]), giebellinie(s), 0, 'Stone', age=alt - .10, ash=1)
    g.sweep('Stone', haus, [(.16, 0), (.16, .07), (.05, .09), (.0, .03), (-.03, -ti)], w=w, plane='v', age=alt - .04, ash=0)
    # Feld: drei Fenster, Thermenfenster, Ovalfenster
    hell = alt - .16                                        # hier sind viele Steine erneuert, das Feld wirkt deutlich heller
    ops = []
    F3 = [(.20, 0), (.20, .05), (.14, .07), (.0, .05)]
    ops.append(fenster2(g, w, Op(m, 2.05, 13.40, 16.33), d=-ti, dep=.34, frame=F3, alt=hell, sp=6, raum=1))
    for k in (-1, 1):
        ops.append(fenster2(g, w, Op(m + k * 2.48, .98, 13.40, 16.33), d=-ti, dep=.34, frame=F3, alt=hell, sp=2, raum=1))
        konsole(g, w, m + k * 1.36, 16.2, 17.25, .30, .30, age=hell + .1)
    block(g, w, m - 3.2, m + 3.2, 13.20, 13.40, -ti, .10, hell + .2, faces='flrt')
    block(g, w, m - 1.62, m + 1.62, 16.60, 17.25, -ti, -ti + .10, hell)
    haube(g, w, m, 17.25, 4.10, 'drei', rise=1.28, dick=.30, aus=.42, age=hell + .16)
    giebelfeld(g, w, m, 17.25, 3.6, 1.18, -ti + .12, alt=hell)
    rahmen = [(.72, 0), (.72, .10), (.60, .14), (.54, .08), (.20, .06), (.16, .12), (.05, .12), (0, .04)]
    ops.append(thermenfenster(g, w, m, 5.84, 19.72, 20.78, 2.72, (1.14, 1.78), d=-ti, dep=.50, alt=hell, sp=(4, 8), frame=rahmen))
    block(g, w, m - 3.1, m + 3.1, 19.48, 19.72, -ti, .12, hell + .25, faces='flrtb')
    schlussstein(g, w, m, 23.36, 24.86, 1.04, .72, d=.36, alt=hell + .08, d0=-ti)
    ov = Op(m, 3.02, 25.68, 27.58, 'oval')
    r0, g.raum = g.raum, KELLER_
    g.fenster(w, ov, .36, d=-ti, frame=[(.30, 0), (.30, .08), (.22, .14), (.12, .14), (.08, .06), (0, .04)], cols=1, rows=1, rahmen=.09, glas='GlasHaus', holz=WEISS, age=alt - .05, ash=0)
    g.raum = r0
    faecheroval(g, w, ov, -ti - .34)
    haus_y = lambda s: np.interp(s, [m - hw, m, m + hw], [26.55, 28.95, 26.55])
    lochwand(g, w, m - hw, m + hw, GO, 25.2, ops, d=-ti, age=hell, ash=1)
    stirnwand(g, w, [(m - hw, 26.55), (m, 28.95), (m + hw, 26.55)], 25.2, ov, d=-ti, alt=hell + .05, hinten=False)
    # Gesims: waagerecht nur über den äußeren Wandstreifen, darüber die Schrägen
    for P in ((U[:2] + [w.xz(m - hw + .02, 0), w.xz(m - hw + .02, -ti)]), ([w.xz(m + hw - .02, -ti), w.xz(m + hw - .02, 0)] + U[2:])):
        zug(g, P, heb(KRANZ, 23.9), alt=alt + .14)
    e = RH + .78
    pf = [(m - e, GF_ - .02), (m, GS - .38), (m + e, GF_ - .02)]
    g.sweep('Stone', pf, [(.52, -.8), (.52, .74), (.40, .76), (.32, .62), (.18, .52), (.14, .22), (.0, .14), (0, 0)], w=w, plane='v', caps=True, age=alt + .12, ash=0)
    # Satteldach hinter dem Giebel
    x0, x1 = -RF - .35, -FIU - 1.2
    fy = GS + .12
    for k in (-1, 1):
        a, b = (x0, GF_ + .52, M + k * (RH + .85)), (x1, GF_ + .52, M + k * (RH + .85))
        P = [a, b] if k > 0 else [b, a]
        o_ = [(P[1][0], fy, M), (P[0][0], fy, M)]
        dachteil(g, P + o_, unter=True)
    first(g, (x0, fy, M), (x1, fy, M), .15)
    portal(g, w, m, 1.72, alt=alt - .10)
    stufen(g, w, m, 2.0, y1=3.2, n=8, br=4.2, h=.16, t=.32, y0=1.2)


def faecheroval(g, w, o, d):
    """Sprossen des Ovalfensters: Strahlen aus einem Punkt am unteren Rand, zwei Bögen"""
    if lmlib.FLACH:
        return
    a, b = o.w / 2, (o.y1 - o.y0) / 2
    cy = (o.y0 + o.y1) / 2
    y0 = o.y0 + .14
    f = lambda t: (o.c + a * math.cos(t), cy + b * math.sin(t))
    for t in np.linspace(math.radians(-38), math.radians(218), 15):
        p, e = np.array([o.c, y0]), np.array(f(t))
        e = p + (e - p) * .985
        s0 = p + (e - p) * .16
        n = np.array([-(e - p)[1], (e - p)[0]]) / np.linalg.norm(e - p) * .022
        g.sweep(WEISS, [tuple(e), tuple(s0)], [(.022, 0), (.022, .05), (-.022, .05), (-.022, 0)], w=w, plane='v', base=d, **N0)
    for k in (.38, .72):
        P = [(o.c + (f(t)[0] - o.c) * k, y0 + (f(t)[1] - y0) * k) for t in np.linspace(math.radians(-20), math.radians(200), 14)]
        g.sweep(WEISS, P[::-1], [(.020, 0), (.020, .045), (-.020, .045), (-.020, 0)], w=w, plane='v', base=d, **N0)
    g.scheibe(w, o.c, y0, [(.24, d), (.24, d + .05), (0, d + .06)], 14, WEISS, **N0)


def gehaenge(g, w, s, y0, y1, alt, br=.60):
    """senkrechtes Fruchtgehänge in flachem Rahmen"""
    block(g, w, s - br / 2, s + br / 2, y0, y1, 0, .04, alt + .08)
    n = int(round((y1 - y0 - .3) / 1.42))
    h = (y1 - y0 - .3) / n
    for i in range(n):
        x, z = w.xz(s, .03)
        g.fig('sk_gehaenge', x, y0 + .1 + i * h, z, w.yaw(s), h / 1.42)
    block(g, w, s - .34, s + .34, y1 - .24, y1, 0, .16, alt + .10, faces='flrtb')


def bau():
    g = Geo()
    al = ALT
    pavillon(g, -1, V1, S1, 'sued', al, True, seed=100)
    pavillon(g, -1, N0V, V0, 'nord', al, True, seed=120)
    s = [MA + k * a for a in (10.0, 13.6, 17.15) for k in (-1, 1)]
    w0 = kopfwand(-1, V0, V1, KMF)
    w = kopfmitte(g, -1, V0, V1, sorted(sn(w0, v) for v in s), al, 140, luecke=(sn(w0, M - RH), sn(w0, M + RH)))
    for v in (M - RH - .45, M + RH + .45, V0 + .5, V1 - .5):
        rohr_(g, w, sn(w, v), 23.6, stufen=((GU, .36), (6.2, .24)))
    risalit(g, al)
    kopfdach(g, -1, V0, V1, w, ((71.6, -21.7), (71.6, -13.1), (71.6, .3), (71.6, 9.1), (64.4, -21.7)), (-20.45, 6.48))
    zeltdach(g, -1, 62.3, -6.5)
    kopf_kollision(g, -1, V0, V1, N0V, S1)
    kasten_(g, -RF, M - RH, -KMF + .1, M + RH, -1, 24.6)
    kasten_(g, -RF, M - 3.6, -FIU, M + 3.6, 20, 28.0)
    kasten_(g, -RF - 1.72, M - 3.7, -RF + .1, M + 3.7, -1, 12.6)
    for i in range(8):                                       # Treppe begehbar
        kasten_(g, -RF - 2.4 - i * .32, M - 4.2 - i * .32, -RF - 1.6, M + 4.2 + i * .32, .8, 3.2 - i * .16)
    return g


ANSICHTEN = {
    'west': ansicht((-135, 1.7, 12), (-77, 13, -4), 52, (250, 35)), 'risalit': ansicht((-104, 1.7, 4), (-78, 13, -6), 62, (230, 38)), 'portal': ansicht((-92, 1.7, -2), (-80, 7.0, -6), 66, (230, 38)),
    'suedwest': ansicht((-104, 1.7, 52), (-72, 15, 20), 58, (220, 38)), 'dach': ansicht((-115, 48, 30), (-70, 26, -4), 56, (220, 45)),
}
