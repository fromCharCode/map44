"""Gemeinsames für Schloss Albrechtsberg (Adolph Lohse, 1850 bis 1854): Achsenkreuz, Höhen, Fenster, Ädikulen, Gesimse.

Grundriss aus dem amtlichen Stadtmodell, Höhen aus einem gemeinsamen Ausgleich von vier Fotos (Nord-, Elbseite) mit der Befliegung als
Festpunkt: Podest vor der Elbseite 36,4 m, Traufe der Türme 68,1 m über der Spielnull. Örtliches Kreuz: x läuft an der Elbfront von links
nach rechts, z zeigt zur Elbe, y = 0 ist die Schlossterrasse (36,0 m).
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
from johanneum import volutenkonsole
from lingnerlib import okt, seiten, raum, zahnreihe, kanneluren, wandsaeule, ionisch_k, bogenring_, rahmenfeld, k

GRAD = 5.70
OX, OZ, OY = 4509.99, -1523.97, 36.0
ST, NU, HO, LA, WE = 'Stone', 'Bossen', 'Rahmen', 'TuerRot', 'SprosseHell'
XH, XS, XN = 20.03, 11.55, 10.65                                   # Hauptbau, Mittelteil der Elbseite, Rücklage der Nordseite
ZS, ZM, ZN, ZR = 9.78, 10.54, -9.44, -8.68                         # Elbseite außen und Mitte, Nordseite außen und Rücklage
XE, ZE, ZF = 25.55, 9.45, -9.10                                    # Eckbauten: Außenwand, Elb- und Nordseite
XT, TZ, TI = 26.10, 2.98, 20.20                                    # Türme: Außenwand, halbe Breite, Innenwand
SO, E0, E1 = 2.35, 3.10, 5.08                                      # Sockelgesims, Fenster im Erdgeschoss
GU, GO, SB = 5.93, 6.25, 7.62                                      # Gurtgesims, Sohlbankband
F0, F1, CT = 7.64, 10.38, 12.85                                    # Fenster im Hauptgeschoss, Terrassen der Eckbauten
M0, M1 = 13.99, 15.96                                              # Fenster im Halbgeschoss
AR, HG, AT, HL = 17.00, 19.35, 20.20, 21.60                        # Architrav, Hauptgesims, Attikasockel, Handlauf
AX, AI = (18.0, 15.4, 12.8), (9.40, 6.65)                          # Fensterachsen der Außenteile und der nördlichen Rücklage
FF = [(.20, 0), (.20, .05), (.15, .075), (.11, .045), (.03, .045), (0, .015)]



def _an_(e, z, f, su=(205, 40)):
    """Ansicht aus örtlichen Koordinaten"""
    return ((e[0] + OX, e[1] + OY, e[2] + OZ), (z[0] + OX, z[1] + OY, z[2] + OZ), f, su)


def nah(g):
    vor, g.grp = g.grp, 'nah'
    return vor


def fe(g, w, s, br, y0, y1, dep=.26, cols=2, rows=3, frame=FF, d=0.0, alt=.36, laden=0.0, sims=False, kind='rect', glas='GlasHaus'):
    """Fenster mit rotbraunem Holz; laden = Breite der geöffneten Klappläden, sims = Sohlbank darunter"""
    o = Op(s, br, y0, y1, kind)
    g.fenster(w, o, dep, d=d, frame=frame, cols=cols, rows=rows, bar=.04, rahmen=.07, glas=glas, holz=HO, age=alt, ash=0)
    if sims:
        g.box(w, o.a - .26, o.b + .26, y0 - .15, y0, d, d + .13, **k(alt + .2))
    if laden:
        for q in (-1, 1):
            klappladen(g, w, s + q * (br / 2 + .06 + laden / 2), laden, y0 - .02, y1 + .02, d)
    return o


def klappladen(g, w, s, br, y0, y1, d=0.0):
    """offener Klappladen vor der Wand: Rahmen, Mittelfries, Lamellen"""
    a, b = s - br / 2, s + br / 2
    if lmlib.FLACH:
        g.rect(w, a, b, y0, y1, d + .05, LA, **k(0))
        return
    g.box(w, a, b, y0, y1, d + .015, d + .055, LA, **k(0))
    for x0, x1 in ((a, a + .07), (b - .07, b)):
        g.box(w, x0, x1, y0, y1, d + .055, d + .075, LA, faces='flrt', **k(0))
    m = y0 + (y1 - y0) * .30
    for ya, yb in ((y0, y0 + .10), (m - .04, m + .04), (y1 - .09, y1)):
        g.box(w, a + .07, b - .07, ya, yb, d + .055, d + .075, LA, faces='ftb', **k(0))
    if lmlib.GROB:
        return
    vor = nah(g)
    for ya, yb in ((y0 + .10, m - .04), (m + .04, y1 - .09)):
        n = max(1, int((yb - ya) / .075))
        for i in range(n):
            y = ya + (yb - ya) * (i + .5) / n
            g.sweep(LA, [(a + .07, 0), (b - .07, 0)], [(d + .055, y - .030), (d + .078, y - .034), (d + .060, y + .030)], w=w, smooth=False, **k(0))
    g.grp = vor


def verdachung(g, w, s, br, y, alt=.4, d=0.0):
    """gerades Gesims auf Volutenkonsolen über dem Fensterkopf y"""
    h = br / 2 + .21
    g.box(w, s - h, s + h, y + .17, y + .40, d, d + .05, **k(alt))
    g.sweep(ST, [(s - h - .22, 0), (s + h + .22, 0)], [(d + .05, y + .40), (d + .09, y + .43), (d + .11, y + .47), (d + .30, y + .50), (d + .30, y + .58), (d + .35, y + .65), (d, y + .69)], w=w, caps=True, **k(alt + .15))
    if lmlib.FLACH:
        return
    for q in (-1, 1):
        volutenkonsole(g, w, s + q * (h + .08), y - .12, y + .49, .15, .25, d=d, mat=ST, k=k(alt + .1))


GURT = [(0, GU - .30), (.03, GU - .29), (.03, GU - .02), (.05, GU), (.05, GU + .13), (.17, GU + .15), (.19, GU + .19), (.30, GU + .22), (.30, GU + .28), (.35, GO), (0, GO + .05), (0, SB - .19), (.05, SB - .16), (.07, SB - .05), (.07, SB - .01), (0, SB)]


def gurtgesims(g, P, geschlossen=False):
    """Gurtgesims mit Zahnschnitt und das glatte Band der Fensterbänke darüber"""
    g.sweep(ST, P, GURT[:11], closed=geschlossen, smooth=False, caps=not geschlossen, **k(.55))
    g.sweep(ST, P, GURT[10:], closed=geschlossen, smooth=False, caps=not geschlossen, **k(.42))
    for p, q in zip(P, P[1:] + (P[:1] if geschlossen else [])):
        w = Wand([p, q])
        zahnreihe(g, w, 0, w.L, GU + .01, GU + .12, .05, .125, .15)


def terrassengesims(g, P):
    """Abschluss der Eckbauten: glatter Fries, Zahnschnitt, Hängeplatte; Oberkante = Boden der Terrassen"""
    y = CT
    g.sweep(ST, P, [(0, y - 1.02), (.04, y - 1.0), (.04, y - .92), (0, y - .89), (0, y - .50), (.04, y - .47), (.05, y - .33), (.16, y - .31), (.18, y - .26), (.42, y - .22), (.42, y - .10), (.48, y - .02), (.48, y), (-.2, y + .04)], smooth=False, caps=True, **k(.55))
    for p, q in zip(P, P[1:]):
        w = Wand([p, q])
        zahnreihe(g, w, 0, w.L, y - .45, y - .33, .05, .13, .15)


HAUPT = [(0, AR), (.03, AR + .01), (.03, AR + .30), (.06, AR + .31), (.06, AR + .62), (.09, AR + .63), (.09, AR + .92), (.14, AR + .99), (.14, AR + 1.04), (0, AR + 1.07), (0, AR + 1.45), (.05, AR + 1.48), (.05, AR + 1.62), (.10, AR + 1.64), (.10, AR + 1.92),
         (.60, AR + 1.94), (.60, AR + 2.10), (.64, AR + 2.14), (.71, HG - .03), (.71, HG), (0, HG + .05)]


def hauptgesims(g, P):
    """dreifach gestufter Architrav, glatter Fries, Kragsteine und Hängeplatte um den Hauptbau"""
    g.sweep(ST, P, HAUPT, closed=True, smooth=False, **k(.50))
    zug = P + P[:1]
    kragsteine(g, zug, AR + 1.66, AR + 1.92, .10, .54)


def kragsteine(g, P, y0, y1, d0, d1, step=.52, br=.21, alt=.55):
    if lmlib.FLACH:
        return
    for p, q in zip(P, P[1:]):
        w = Wand([p, q])
        if w.L < .7:
            continue
        n = max(1, int(round((w.L - .3) / step)))
        t = (w.L - .3) / n
        for i in range(n + 1):
            s = .15 + t * i
            g.sweep(ST, [(s - br / 2, 0), (s + br / 2, 0)], [(d0, y0 + .02), (d0 + (d1 - d0) * .55, y0), (d1 - .05, y0 + .07), (d1, y0 + .14), (d1, y1)], w=w, caps=True, smooth=False, **k(alt))


def dreiecksgiebel(g, w, s, a, y, h, aus=.30, d=0.0, tief=0.0, alt=.42, geb=.86, akro=1.0, schmuck=True, fries=False):
    """Gebälk ab y (Höhe geb), waagerechtes Geison, Schräggesims, Kranzrelief und Palmetten; a = halbe Breite des Gebälks, h = Höhe bis zur Spitze"""
    e = y + geb
    bahn = [(s - a, -tief), (s - a, d), (s + a, d), (s + a, -tief)]
    g.sweep(ST, bahn, [(0, y), (0, y + geb * .18), (.02, y + geb * .185), (.02, y + geb * .37), (.06, y + geb * .42), (0, y + geb * .45), (0, e - .22), (.03, e - .20), (.03, e - .09), (.10, e - .08), (.12, e - .05), (aus, e - .02), (aus, e + .06), (0, e + .08)], w=w, smooth=False, **k(alt))
    zahnreihe(g, w, s - a - .02, s + a + .02, e - .18, e - .09, d + .03, d + .095, .11)
    if fries and not lmlib.GROB:
        for i in range(9):
            g.scheibe(w, s + (i - 4) * a * .22, y + geb * .60, [(.075, d), (.07, d + .03), (.03, d + .02), (0, d + .04)], 9, **k(.6))
    f = e + .07
    A, S_, C = (s - a - aus, f), (s, y + h - .16), (s + a + aus, f)
    g.sweep(ST, [A, S_, C], [(.16, 0), (.16, aus + .05), (.12, aus + .04), (.08, aus), (.02, aus), (0, aus - .02), (0, .10), (-.05, .06), (-.09, 0)], w=w, plane='v', base=d, caps=True, **k(alt + .15))
    hh = S_[1] - f
    g.poly(ST, [raum(w, s - a, f, d), raum(w, s + a, f, d), raum(w, s, f + hh * a / (a + aus), d)], n=(w.n[0][0], 0, w.n[0][1]), **k(alt))
    u = .16 * math.hypot(a + aus, hh) / (a + aus)
    for q in (-1, 1):                                              # Traufseite zwischen Geison und Dachblech
        x = s + q * (a + aus)
        g.poly(ST, [raum(w, x, f - .01, d + aus), raum(w, x, f - .01, -tief), raum(w, x, f + u - .02, -tief), raum(w, x, f + u - .02, d + aus)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **k(alt + .12))
    if tief:                                                       # Rückseite, vom Hang aus sah man sonst unter das Dach
        g.poly(ST, [raum(w, x, yy, -tief) for x, yy in ((s + a, y), (s - a, y), (s - a - aus, f + u - .03), (s, S_[1] + u - .03), (s + a + aus, f + u - .03))], n=(-w.n[0][0], 0, -w.n[0][1]), **k(alt))
    for q in (-1, 1):
        g.dach('ZinkDach', [raum(w, s + q * (a + aus), f + u - .02, d + aus), raum(w, s, S_[1] + u - .02, d + aus), raum(w, s, S_[1] + u - .02, -tief), raum(w, s + q * (a + aus), f + u - .02, -tief)], **k(.4))
    if schmuck and not lmlib.GROB:
        vor = nah(g)
        yk, r = f + hh * .34, hh * .17
        g.tube(ST, [raum(w, s + r * math.cos(t), yk + r * math.sin(t), d + .03) for t in np.linspace(0, 2 * math.pi, 13)], r * .30, 6, **k(.55))
        for q in (-1, 1):
            t = np.linspace(0, 1, 12)
            g.tube(ST, [raum(w, s + q * (r * 1.3 + v * a * .52), yk + hh * (.10 * math.sin(v * 9.4) - .12 * v), d + .03) for v in t], [.042 * (1 - .7 * v) for v in t], 5, **k(.55))
            for v in (.15, .4, .62):
                g.scheibe(w, s + q * (r * 1.3 + v * a * .52), yk - hh * .12 * v, [(.07, d + .01), (.055, d + .05), (0, d + .06)], 7, sq=(1.3, .8), **k(.55))
        g.grp = vor
    if akro:
        yw = w.yaw(s)
        for x, yy, m in ((s, S_[1] + u - .04, .54), (s - a - aus + .20, f + u - .05, .40), (s + a + aus - .20, f + u - .05, .40)):
            g.fig('li_palmette', *raum(w, x, yy, d + aus - .16), yw, m * akro)


def korinthisch(g, w, s, d, r, y0, y1, alt=.42, n=18):
    """freistehende kannelierte Säule mit attischem Fuß und Blattkapitell"""
    c = w.xz(s, d)
    hb, hc = r * 1.0, r * 2.1
    p = r * 1.42
    g.box(w, s - p, s + p, y0, y0 + r * .30, d - p, d + p, **k(alt + .2))
    rk = Wand([w.xz(s + p, d - p), w.xz(s - p, d - p)])
    g.rect(rk, 0, rk.L, y0, y0 + r * .30, 0, ST, **k(alt + .2))
    u = y0 + r * .30
    g.lathe(ST, c, [(r * 1.36, u), (r * 1.40, u + hb * .14), (r * 1.30, u + hb * .30), (r * 1.12, u + hb * .40), (r * 1.10, u + hb * .52), (r * 1.22, u + hb * .62), (r * 1.18, u + hb * .74), (r * 1.02, u + hb * .82)], 16, **k(alt + .2))
    b = y1 - hc
    kanneluren(g, c, r, r * .85, u + hb * .82, b, n, alt=alt)
    if lmlib.GROB:
        g.lathe(ST, c, [(r * .86, b), (r * .95, b + hc * .5), (r * 1.35, b + hc * .84)], 7, **k(alt + .1))
    else:
        g.lathe(ST, c, [(r * .86, b), (r * .96, b + hc * .03), (r * .86, b + hc * .06), (r * .84, b + hc * .5), (r * 1.05, b + hc * .82), (r * 1.2, b + hc * .86)], 14, **k(alt + .25))
        vor = nah(g)
        for reihe, (m, y, h, cu) in enumerate(((8, .06, .42, .34), (8, .30, .46, .42))):
            for i in range(m):
                a = (i + .5 * reihe) * 2 * math.pi / m
                n_ = np.array([math.sin(a), 0, math.cos(a)])
                g.leaf(np.array([c[0], b + hc * y, c[1]]) + n_ * r * .86, n_, np.array([0, 1.0, 0]), hc * h, r * .62, cu * r * 1.4, ST, nu=3, nv=4, lobes=False, **k(alt + .1))
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2 - math.radians(0)
            t, m_ = w.t[0], w.n[0]
            n_ = np.array([t[0] * math.cos(a) + m_[0] * math.sin(a), 0, t[1] * math.cos(a) + m_[1] * math.sin(a)])
            o = np.array([c[0], b + hc * .78, c[1]]) + n_ * r * 1.22
            g.tube(ST, [tuple(o + n_ * r * .26 * math.cos(v) + np.array([0, r * .26 * math.sin(v), 0])) for v in np.linspace(math.pi, -math.pi * .8, 9)], r * .10, 5, **k(alt + .1))
        g.grp = vor
    g.box(w, s - r * 1.42, s + r * 1.42, y1 - hc * .14, y1, d - r * 1.42, d + r * 1.42, **k(alt + .1))
    rk = Wand([w.xz(s + r * 1.42, d - r * 1.42), w.xz(s - r * 1.42, d - r * 1.42)])
    g.rect(rk, 0, rk.L, y1 - hc * .14, y1, 0, ST, **k(alt + .1))


def balkon(g, w, s0, s1, y0, y1, vor_, konsolen, posten, alt=.42, seiten_=True):
    """Balkon auf Volutenkonsolen: Platte mit Zahnschnitt unter y0, Balustrade bis y1; posten = Laufmeter der Pfeiler"""
    U = [(s0, 0), (s0, vor_), (s1, vor_), (s1, 0)]
    g.sweep(ST, U, [(-.20, y0 - .42), (-.20, y0 - .30), (-.12, y0 - .27), (-.12, y0 - .18), (.02, y0 - .16), (.04, y0 - .10), (.09, y0 - .02), (.09, y0), (-.25, y0 + .02)], w=w, smooth=False, **k(alt + .1))
    g.box(w, s0 + .2, s1 - .2, y0 - .43, y0 - .01, 0, vor_ - .2, faces='b', **k(alt + .3))
    g.box(w, s0, s1, y0 - .1, y0 + .01, 0, vor_, faces='t', **k(alt + .3))
    zahnreihe(g, w, s0 + .14, s1 - .14, y0 - .265, y0 - .185, vor_ - .12, vor_ - .055, .10, alt)
    for s in konsolen:
        volutenkonsole(g, w, s, y0 - 1.0, y0 - .40, .26, vor_ - .22, mat=ST, k=k(alt + .1))
    h = y1 - y0
    for s in posten:
        g.pfosten(w, s, .40, y0, h + .01, dep=.36, d=vor_ - .19, **k(alt))
    for p, q in zip(posten, posten[1:]):
        g.balustrade(w, p + .20, q - .20, y0, h=h, dep=.26, d=vor_ - .19, step=.27, r=.085, **k(alt))
    if seiten_:
        for q, s in ((-1, s0), (1, s1)):
            P = [w.xz(s, 0), w.xz(s, vor_ - .36)] if q < 0 else [w.xz(s, vor_ - .36), w.xz(s, 0)]
            ws = Wand(P)
            if ws.L > .25:
                g.balustrade(ws, 0, ws.L, y0, h=h, dep=.26, d=-.19, step=.27, r=.085, **k(alt))


def palmettenreihe(g, w, y, d, n, gross=.45, klein=.30, ecken=(1, 1)):
    """stehende, schwarz verwitterte Palmetten auf der Traufkante"""
    yw = w.yaw(w.L / 2)
    for i in range(n):
        s = w.L * (i + 1) / (n + 1)
        if lmlib.GROB:
            g.box(w, s - klein * .3, s + klein * .3, y, y + klein * .9, d - .08, d - .02, 'Patina', faces='flrt', **k(.6))
        else:
            g.fig('li_palmette', *raum(w, s, y - .02, d - .07), yw, klein, 'Patina')
    for e, s in zip(ecken, (0, w.L)):
        if e:
            g.fig('li_palmette', *raum(w, s, y - .03, d - .10), yw, gross, 'Patina')


def deckelvase(g, x, z, y, h=1.78):
    """Deckelvase der Attika: Fuß, gerippter Bauch, zwei Henkel, Deckel mit Pinienzapfen"""
    q = [(.20, 0), (.20, .05), (.15, .055), (.09, .12), (.075, .17), (.10, .19), (.19, .25), (.255, .33), (.265, .38), (.205, .43), (.165, .47), (.17, .50), (.27, .545), (.275, .565), (.22, .59), (.13, .66), (.075, .70), (.055, .73), (.085, .75), (.05, .775), (.075, .82), (.06, .90), (0, 1.0)]
    g.box(Wand([(x - .30, z + .30), (x + .30, z + .30)]), 0, .6, y, y + .12, -.6, 0, faces='flrt', **k(.7))
    g.rect(Wand([(x + .30, z - .30), (x - .30, z - .30)]), 0, .6, y, y + .12, 0, ST, **k(.7))
    g.lathe(ST, (x, z), [(a * h, y + .12 + b * (h - .12)) for a, b in q], 7 if lmlib.GROB else 18, **k(.45))
    if lmlib.GROB:
        return
    vor = nah(g)
    for e in (-1, 1):
        g.tube(ST, [(x + e * h * a, y + .12 + b * (h - .12), z) for a, b in ((.24, .34), (.34, .37), (.37, .44), (.33, .52), (.26, .55), (.20, .52))], .028 * h, 5, **k(.5))
    for i in range(16):
        a = i * math.pi / 8
        g.tube(ST, [(x + h * r * math.sin(a), y + .12 + b * (h - .12), z + h * r * math.cos(a)) for r, b in ((.115, .20), (.198, .25), (.262, .33))], [.012 * h, .026 * h, .014 * h], 4, **k(.5))
    g.grp = vor


def saalfenster(g, w, s, r, y0, yk, d=0.0, teil=.62, gold=1.02, dep=.30):
    """hohes Bogenfenster der Festräume: drei Bahnen zwischen weißen Eisenstützen, darüber die Reihe mit vergoldeten Sternen, im Bogenfeld
    Strahlen um eine weiße Rosette"""
    o = Op(s, 2 * r, y0, yk, 'arch')
    g.fenster(w, o, dep, d=d, frame=None, cols=1, rows=1, bar=.05, rahmen=.09, glas='GlasHaus', holz=HO, age=.35, ash=0)
    if lmlib.FLACH:
        return o
    f = d - dep
    ym, yg = yk - .42, yk - .42 - gold
    for y, h, m in ((yk, .20, WE), (ym, .10, WE), (yg, .16, WE)):
        g.box(w, o.a, o.b, y - h, y, f + .02, f + .15, m, faces='ftb', **k(0))
    for q in (-1, 1):
        x = s + q * r * teil * .66
        g.box(w, x - .045, x + .045, y0, ym, f + .02, f + .14, WE, faces='flr', **k(0))
        for a, b in ((x + .05, o.b - .02) if q > 0 else (o.a + .02, x - .05),):
            g.box(w, a, b, y0, y0 + .10, f + .02, f + .08, HO, faces='ft', **k(0))
            g.box(w, a, b, yg - .16 - .62, yg - .16, f + .02, f + .07, HO, faces='fb', **k(0))
    g.box(w, s - r * teil * .6, s + r * teil * .6, yg - .16 - .62, yg - .16, f + .02, f + .07, HO, faces='fb', **k(0))
    if lmlib.GROB:
        return o
    vor = nah(g)
    b = r * teil * .66
    for x in (s, s - (b + r) / 2, s + (b + r) / 2):
        y = (ym - .1 + yg) / 2
        R = min(.30, (r - b) * .44) if x != s else .32
        g.scheibe(w, x, y, [(R, f + .06), (R * .92, f + .085), (R * .62, f + .07), (R * .5, f + .10), (0, f + .085)], 16, 'Gold', **k(0))
        for a in range(4):
            t = a * math.pi / 2
            P = [raum(w, x + R * u * math.cos(t) - R * v * math.sin(t), y + R * u * math.sin(t) + R * v * math.cos(t), f + .075) for u, v in ((.8, -.35), (1.38, 0), (.8, .35))]
            g.poly('Gold', P, n=(w.n[0][0], 0, w.n[0][1]), **k(0))
    # Bogenfeld: äußerer Kranz aus braunen Speichen, innen weißer Halbkreis mit Blütenmaßwerk
    n = (w.n[0][0], 0, w.n[0][1])
    ri = r * .46
    for a in np.linspace(0, math.pi, 12)[1:-1]:
        g.tube(HO, [raum(w, s + ri * math.cos(a), yk + ri * math.sin(a), f + .05), raum(w, s + (r - .03) * math.cos(a), yk + (r - .03) * math.sin(a), f + .05)], .026, 4, **k(0))
    for R, m, t in ((ri, WE, .055), (r - .05, HO, .05), (ri * .28, WE, .022)):
        g.tube(m, [raum(w, s + R * math.cos(a), yk + R * math.sin(a), f + .06) for a in np.linspace(0, math.pi, 19)], t, 5, **k(0))
    for i in range(5):
        a = math.pi * (i + .5) / 5
        e = math.pi / 10
        P = [(ri * .28, a - e * .6), (ri * .62, a - e), (ri * .93, a), (ri * .62, a + e), (ri * .28, a + e * .6)]
        g.tube(WE, [raum(w, s + R * math.cos(v), yk + R * math.sin(v), f + .055) for R, v in P], .018, 4, **k(0))
    g.grp = vor
    return o


def keller(g, w, s, br=.62, y0=.92, y1=1.58):
    """Kellerfenster mit Rautengitter in glatter Faszie"""
    o = Op(s, br, y0, y1)
    g.fenster(w, o, .30, frame=[(.11, 0), (.11, .03), (0, .03)], cols=1, rows=1, glas='GlasHaus', holz='Eisen', age=.6, ash=0)
    if not lmlib.GROB:
        vor = nah(g)
        for q in (-1, 1):
            for i in range(-3, 6):
                x0 = o.a + i * .16
                pts = []
                for x in (x0, x0 + (y1 - y0)):
                    pts.append(x)
                a, b = max(o.a, pts[0]), min(o.b, pts[1])
                if b - a < .04:
                    continue
                ya, yb = y0 + (a - x0), y0 + (b - x0)
                if q < 0:
                    ya, yb = y0 + y1 - ya, y0 + y1 - yb
                g.tube('Eisen', [raum(w, a, ya, -.08), raum(w, b, yb, -.08)], .011, 4, **k(0))
        g.grp = vor
    return o


def sockel(g, w, s0, s1, y0, ops=(), alt=.62):
    """glatter Quadersockel mit Fußschicht und Deckgesims"""
    u = [o for o in ops if o.y0 < SO]
    g.panel(w, s0, s1, y0, SO - .18, [Op(o.c, o.w, o.y0, min(o.y1, SO - .18)) if o.y1 > SO - .18 else o for o in u], mat=ST, age=alt, ash=1.0)
    hoch = [o for o in u if o.y1 > SO - .18]
    fr = [s0] + [q for o in sorted(hoch, key=lambda o: o.a) for q in (o.a, o.b)] + [s1]
    for p, q in zip(fr[::2], fr[1::2]):
        g.sweep(ST, [(p, 0), (q, 0)], [(0, SO - .18), (.05, SO - .16), (.07, SO - .06), (0, SO)], w=w, smooth=False, caps=True, **k(alt - .05))
        tief = [o for o in u if o.y0 < y0 + .3]
        if not tief:
            g.sweep(ST, [(p, 0), (q, 0)], [(.08, y0), (.08, y0 + .32), (.0, y0 + .40)], w=w, smooth=False, caps=True, **k(alt + .12))


# ---------------------------------------------------------------- Terrassenmauern am Elbhang
def offen(P, d):
    """offenen Linienzug um d nach außen versetzen, Enden rechtwinklig"""
    P = [np.array(p, float) for p in P]
    n = [np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
    out = [P[0] + n[0] * d]
    for i in range(1, len(P) - 1):
        out.append(P[i] + (n[i - 1] + n[i]) / max(.2, 1 + n[i - 1] @ n[i]) * d)
    out.append(P[-1] + n[-1] * d)
    return [(float(a), float(b)) for a, b in out]


def verformt(g, bauen, fn):
    """Bauteil in ein eigenes Netz schreiben und jeden Punkt mit fn(V) verschieben; die Normalen folgen der Verzerrung"""
    t = Geo()
    t.grp = g.grp
    bauen(t)
    e = 1e-4
    for q, L in t.ch.items():
        for V, N, U, C, F in L:
            W = fn(V)
            J = np.stack([(fn(V + np.eye(3)[i] * e) - W) / e for i in range(3)], -1)
            M = np.einsum('nij,nj->ni', np.linalg.inv(J).transpose(0, 2, 1), N)
            M /= np.maximum(1e-9, np.linalg.norm(M, axis=1, keepdims=True))
            g.ch.setdefault(q, []).append((W, M, U, C, F))
    g.inst += [(q[0], tuple(float(v) for v in fn(np.array([q[1]], float))[0]), *q[2:]) for q in t.inst]


def geboescht(g, P, y0, y1, b, bauen):
    """geböschte Mauer: P = Oberkante (offen, Wandrichtung), am Fuß um b weiter außen. bauen(t, w, i) schreibt das i-te Stück als senkrechte Wand"""
    U = offen(P, b)
    for i in range(len(P) - 1):
        p, q = np.array(P[i], float), np.array(P[i + 1], float)
        L = float(np.linalg.norm(q - p))
        t = (q - p) / L
        n = np.array([-t[1], t[0]])
        ea, eb = float((np.array(U[i]) - p) @ t), float((np.array(U[i + 1]) - q) @ t)

        def fn(V):
            r = V[:, [0, 2]] - p
            s, d = r @ t, r @ n
            f = np.clip((y1 - V[:, 1]) / (y1 - y0), -.05, 1.2)
            u = np.clip(s / L, 0, 1)
            s = s + f * (ea * (1 - u) + eb * u)
            xz = p + t * s[:, None] + n * (d + b * f)[:, None]
            return np.stack([xz[:, 0], V[:, 1], xz[:, 1]], 1)
        verformt(g, lambda v: bauen(v, Wand([P[i], P[i + 1]]), i), fn)


def rundloch(g, w, s, y, r=.34, d=0.0, alt=.6):
    """Rundöffnung der Terrassenmauern: profilierter Ring, dahinter dunkles Gitter"""
    o = Op(s, 2 * r, y - r, y + r, 'oval')
    g.scheibe(w, s, y, [(r + .20, d - .01), (r + .20, d + .05), (r + .15, d + .08), (r + .05, d + .08), (r, d + .03), (r, d - .30)], 20, **k(alt))
    g.scheibe(w, s, y, [(r, d - .28), (0, d - .28)], 16, 'TuerDunkel', **k(0))
    if not lmlib.GROB:
        vor = nah(g)
        for q in (-1, 0, 1):
            h = math.sqrt(r * r - (q * r * .5) ** 2)
            g.tube('Eisen', [raum(w, s + q * r * .5, y - h, d - .16), raum(w, s + q * r * .5, y + h, d - .16)], .012, 4, **k(0))
            g.tube('Eisen', [raum(w, s - h, y + q * r * .5, d - .17), raum(w, s + h, y + q * r * .5, d - .17)], .012, 4, **k(0))
        g.grp = vor
    return o


def kassettenbruestung(g, w, s0, s1, y0, y1, n, alt=.62, tief=.40, rosette=False, enden=(1, 1)):
    """geschlossene Brüstung: Sockel, Pfeiler, gerahmte Felder innen und außen, breite Deckplatte. y0, y1 gelten waagerecht"""
    h = y1 - y0
    r = Wand([w.xz(s1, -tief), w.xz(s0, -tief)])
    T = np.linspace(s0, s1, n + 1)
    for q, u0, u1 in ((w, s0, s1), (r, 0, r.L)):
        g.sweep(ST, [(u0, 0), (u1, 0)], [(-tief / 2 - .001, y0), (.05, y0), (.05, y0 + .13), (0, y0 + .17), (0, y1 - .20), (.04, y1 - .18), (.10, y1 - .13), (.10, y1 - .03), (.07, y1), (-tief / 2 - .001, y1 + .012)], w=q, smooth=False, caps=True, **k(alt, .55))
        if lmlib.FLACH:
            continue
        for i, t in enumerate(T):
            c = t - s0 if q is r else t
            if q is r:
                c = r.L - c
            a, b = max(u0, c - .21), min(u1, c + .21)
            g.box(q, a, b, y0 + .02, y1 - .10, -.02, .045, faces='flrt', **k(alt + .08))
        for a, b in zip(T, T[1:]):
            c = (a + b) / 2 if q is w else r.L - ((a + b) / 2 - s0)
            rahmenfeld(g, q, c, (y0 + y1) / 2 - .01, b - a - .62, h - .50, 0, alt=alt)
            if rosette and not lmlib.GROB:
                vor = nah(g)
                g.scheibe(q, c, (y0 + y1) / 2 - .01, [(h * .20, .002), (h * .18, .035), (h * .12, .02), (h * .06, .045), (0, .05)], 14, **k(alt - .05))
                g.grp = vor


def schraege(g, w, punkte, bauen):
    """Bauteil längs der Wand w auf eine geknickte Schräge setzen: punkte = [(s, y)], bauen(t) schreibt mit y = 0 als Fuß"""
    S, Y = np.array([p[0] for p in punkte], float), np.array([p[1] for p in punkte], float)
    o, t = np.array(w.xz(0, 0)), w.t[0]
    verformt(g, bauen, lambda V: V + np.stack([np.zeros(len(V)), np.interp((V[:, [0, 2]] - o) @ t, S, Y), np.zeros(len(V))], 1))


def treppenlauf(g, x0, x1, z0, z1, y0, y1, n, alt=.72):
    """Stufen zwischen z0 (hinten) und z1 (vorn), steigend von x0 nach x1"""
    t, r = (x1 - x0) / n, (y1 - y0) / n
    m = 2 if lmlib.FLACH else 1
    for i in range(0, n, m):
        x, y = x0 + t * i, y0 + r * (i + m)
        w = Wand([(x, z0), (x, z1)] if x1 > x0 else [(x, z1), (x, z0)])
        g.box(w, 0, w.L, y - r * m - .02, y, -abs(t) * m - .03, 0, faces='ft', **k(alt + .05 * (i % 3 - 1)))


def ecke_z(P):
    """Umriss in Kollisionsrichtung bringen"""
    return P if flaeche2(P) < 0 else P[::-1]
