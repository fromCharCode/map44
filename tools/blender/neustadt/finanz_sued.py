"""Finanzministerium: die beiden Elbflügel zwischen Mittelbau und Kopfbauten mit je sieben Achsen, Rustikaportal und Schieferdach"""
from finanzlib import *

INFO = info('finanz_sued.glb', 'Elbflügel des Finanzministeriums, Achsen und Höhen aus zwei gelösten Kameras der Elbfront, Portal nach einem Nahfoto')
FV, MI, KO = 32.10, 19.35, 51.30                            # Flucht der Obergeschosse, Anschluss an Mittelbau und Kopfbau
AX = [21.45 + 4.62 * i for i in range(7)]
PO = AX[3]                                                  # Achse des Rustikaportals


def gebaendert(g, w, s, d, r, y0, y1, alt=.30, seed=0):
    """toskanische Säule aus abwechselnd breiten und eingezogenen Trommeln"""
    rnd = np.random.default_rng(seed)
    k = dict(ash=0)
    zug(g, [w.xz(s - r * 1.42, 0), w.xz(s - r * 1.42, d + r * 1.42), w.xz(s + r * 1.42, d + r * 1.42), w.xz(s + r * 1.42, 0)], [(0, y0), (0, y0 + .18), (-.3, y0 + .18)], alt=.5)
    g.lathe('Stone', (s, d), [(r * 1.32, y0 + .18), (r * 1.36, y0 + .24), (r * 1.32, y0 + .32), (r * 1.10, y0 + .36), (r * 1.10, y0 + .42)], 24, w=w, age=.5, **k)
    a, b, n = y0 + .42, y1 - .62, 13
    h = (b - a) / n
    for i in range(n):
        q = r * (1.0 - .10 * (i / n) ** 1.6) * (1.09 if i % 2 == 0 else 1.0)
        u, o = a + h * i, a + h * (i + 1)
        g.lathe('Stone', (s, d), [(q - .035, u), (q - .035, u + .012), (q, u + .035), (q, o - .035), (q - .035, o - .012), (q - .035, o)], 24, w=w, age=float(np.clip(alt + rnd.normal(0, .12), .03, .7)), **k)
    q = r * .90
    g.lathe('Stone', (s, d), [(q, b), (q, b + .16), (q + .05, b + .18), (q + .05, b + .24), (q + .02, b + .26), (q + .14, b + .38), (q + .16, b + .44)], 24, w=w, age=.2, **k)
    block(g, w, s - r * 1.32, s + r * 1.32, y1 - .19, y1, 0, d + r * 1.32, .3, faces='flrtb', c=.02)


def gittertor(g, w, o, d):
    """graues Eisentor: unten geschlossene Felder, darüber Stabwerk mit Spitzen, im Bogen Rankenwerk"""
    b, y0, yk = o.w / 2, o.y0, o.y1
    k = dict(age=0, ash=0)
    g.rect(w, o.a, o.b, y0, y0 + 2.05, d, 'TuerGrau', **k)
    if lmlib.GROB:
        s = o.ss()
        g.between(w, s, np.full_like(s, y0 + 2.05), o.hi(s), d - .5, 'TuerDunkel', **k)
        return
    vor, g.grp = g.grp, 'nah'
    for f in range(4):
        a, c = o.a + b / 2 * f + .10, o.a + b / 2 * (f + 1) - .10
        for u, v in ((y0 + .12, y0 + .72), (y0 + .86, y0 + 1.94)):
            g.sweep('TuerGrau', [(a, u), (a, v), (c, v), (c, u)], [(0, d), (0, d + .035), (-.04, d + .035), (-.06, d + .01)], w=w, plane='v', closed=True, **k)
        m = (a + c) / 2
        g.scheibe(w, m, y0 + 1.40, [(.15, d), (.13, d + .03), (.09, d + .012), (.05, d + .04), (0, d + .05)], 12, 'TuerGrau', **k)
    r = lambda P, q, n=4: g.tube('TuerGrau', [(w.xz(s, e)[0], y, w.xz(s, e)[1]) for s, y, e in P], q, n, **k)
    for i in range(1, 21):                                  # Stäbe bis zum Kämpfer, jeder zweite mit Spitze
        s = o.a + o.w * i / 21
        r([(s, y0 + 2.05, d), (s, yk - .30, d)], .014)
    for y in (y0 + 2.05, y0 + 2.62, y0 + 3.10, yk - .34):
        r([(o.a, y, d), (o.b, y, d)], .026)
    for s in (o.a + .03, o.c, o.b - .03):
        block(g, w, s - .04, s + .04, y0, yk - .1, d - .02, d + .06, 0, 'TuerGrau')
    block(g, w, o.a, o.b, yk - .30, yk + .02, d - .04, d + .10, 0, 'TuerGrau', faces='ftb')
    # Lünette: Rundstab, Mittelstab und gegenläufige Schnecken
    for q in (-1, 1):
        for cx, cy, R, a0, dr in ((.40, .34, .30, 200, 1), (.92, .30, .26, 340, -1), (.36, .92, .24, 120, -1), (.80, .80, .22, 250, 1), (1.26, .24, .15, 200, 1)):
            t = np.linspace(0, 1, 15)
            P = [(o.c + q * (cx + R * (1 - .78 * u) * math.cos(math.radians(a0 + dr * 500 * u))), yk + .10 + cy + R * (1 - .78 * u) * math.sin(math.radians(a0 + dr * 500 * u)), d) for u in t]
            r(P, .013, 3)
        r([(o.c + q * .04, yk + .05, d), (o.c + q * .62, yk + .62, d), (o.c + q * .70, yk + 1.24, d)], .013)
    r([(o.c, yk, d), (o.c, o.top, d)], .022)
    r([(s, float(y) - .05, d) for s, y in zip(o.ss()[1:-1], o.hi(o.ss()[1:-1]))], .03)
    g.grp = vor


def rustikaportal(g, F, i, c, alt=.34):
    """Portal durch Unter- und Erdgeschoss: gebänderte toskanische Säulen, Bogen mit Maske, Gebälk mit Zahnschnitt"""
    w = F.wand(i, EV)
    s = sn(w, c)
    y0, yk, br = 2.55, 8.45, 3.25
    o = Op(s, br, y0, yk, 'arch', n=20)
    b = 2.05                                                 # Achse der Säulen
    # Bogenwand aus Quadern zwischen den Säulen
    zo = (4.25, 11.0, 14)
    sch = (zo[1] - zo[0]) / zo[2]
    l = Bogenloch(Op(s, br, y0, zo[0] + round((yk - zo[0]) / sch) * sch, 'arch', n=20), zone=zo, seit=.55, hoch=2.75, n=11, hell=.7)
    l.op.y0 = y0
    l.h_ = l.h
    quaderwand(g, w, s - b - .75, s + b + .75, [l], alt=alt, seed=7, tief=.04, zone=zo, laenge=1.0, zier=False, streu=.10, hell=.1, fase=.022, fug=.006)
    o = l.op
    yk = o.y1
    tief = 1.6
    g.sweep('Stone', o.contour(), [(0, 0), (0, -tief)], w=w, plane='v', base=0, age=alt + .1, ash=1)
    gittertor(g, w, o, -.55)
    x = o.ss()
    g.between(w, x, np.full_like(x, y0), o.hi(x), -tief, 'TuerDunkel', age=0, ash=0)
    g.rect(w, s - b - .75, s - br / 2, FUSS, zo[0] + .01, 0, QU, age=.6, ash=1)
    g.rect(w, s + br / 2, s + b + .75, FUSS, zo[0] + .01, 0, QU, age=.6, ash=1)
    block(g, w, s - br / 2, s + br / 2, FUSS, y0, -tief, .0, .5, faces='ft')
    schlussstein(g, w, s, o.top - .04, 11.02, .74, .52, d=.26, alt=.25)
    p, q = w.xz(s, .26)
    g.fig('fm_maske', p, o.top + .06, q, w.yaw(s), 1.0)
    for e in (-1, 1):
        a = s + e * b
        P = [w.xz(a - .68, 0), w.xz(a - .68, .92), w.xz(a + .68, .92), w.xz(a + .68, 0)]
        zug(g, P, [(.04, FUSS), (.04, 3.60), (.07, 3.66), (.07, 3.80), (.0, 3.86), (-.5, 3.87)], alt=.5)
        gebaendert(g, w, a, .40, .47, 3.86, 10.10, alt, seed=int(c * 10 + e) & 255)
    G = [w.xz(s - b - .62, 0), w.xz(s - b - .62, .94), w.xz(s + b + .62, .94), w.xz(s + b + .62, 0)]
    zug(g, G, [(-.3, 10.10), (.0, 10.10), (.0, 10.26), (.04, 10.28), (.04, 10.42), (.10, 10.50), (.10, 10.54), (.0, 10.56), (.0, 11.06), (.04, 11.10), (.04, 11.14), (.10, 11.16), (.10, 11.30),
               (.14, 11.33), (.44, 11.36), (.46, 11.38), (.46, 11.54), (.52, 11.62), (.60, 11.72), (.60, 11.77), (-1.0, 12.06)], alt=.30)
    zahnleiste(g, w, s, 11.16, 2 * b + 1.4, 1.03, .3)
    if not lmlib.GROB:
        zug(g, [w.xz(s - b - .66, .98), w.xz(s + b + .66, .98)], [(0, 10.44), (.03, 10.46), (.03, 10.52), (0, 10.54)], alt=.25)
    g.box(w, s - b - .62, s + b + .62, 10.10, 10.12, 0, .94, faces='b', age=.4, ash=0)


def fluegel(g, q, alt=.42):
    P = [(q * MI, FV), (q * KO, FV)]
    F = Front(P if q > 0 else P[::-1])
    w = F.wand(0)
    L = F.teile()
    LP = F.teile([(0, q * PO - 2.72, q * PO + 2.72)])
    ax = [q * a for a in AX]
    un = [a for a in ax if abs(abs(a) - PO) > .1]
    unterbau_(g, F, 0, un, un, ganz=[(q * PO - 2.72, q * PO + 2.72)], alt=alt, seed=11 + q)
    rustikaportal(g, F, 0, q * PO)
    glied(g, LP, SOCKEL, .62, 'Bossen')
    glied(g, LP, SBAND, .50)
    glied(g, L, GURT, .45)
    glied(g, L, GURT2, .34)
    ops = []
    for i, a in enumerate(ax):
        s = sn(w, a)
        ops += aedikula(g, w, s, 1.53, 'seg' if i % 2 else 'drei')
        ops += gruppe(g, w, s, sturz=.28)
    og_wand(g, F, 0, ops)
    for i in range(6):                                       # flache Wandvorlagen mit Zahnfeld zwischen den Fenstern des zweiten Obergeschosses
        s = sn(w, (ax[i] + ax[i + 1]) / 2)
        lisene(g, w, s - .50, s + .50, 18.99, 21.35, .06, alt=WAND)
        zug(g, [w.xz(s - .50, 0), w.xz(s - .50, .06), w.xz(s + .50, .06), w.xz(s + .50, 0)], [(0, 21.33), (.03, 21.35), (.03, 21.40), (.0, 21.44), (.0, 21.62), (.05, 21.68), (.05, 21.76)], alt=HELL)
        blattfries(g, w, s - .48, s + .48, 21.45, .16, .06, HELL)
    hauptgesims(g, L)
    attika(g, L, [(w, sn(w, (ax[i] + ax[i + 1]) / 2)) for i in range(6)])
    palmetten(g, versetzt(F.P, -.62), 25.06)
    a, b = sorted((q * (MI - .5), q * (KO + 6.0)))
    v = FV - .60
    flaeche(g, SCHIEFER, [(a, 25.02, v), (b, 25.02, v), (b, 28.80, 29.45), (a, 28.80, 29.45)], age=.35, ash=1)
    dachkante(g, [(a, 29.45), (b, 29.45)], 28.95, k=.8)
    a, b = sorted((q * (MI - 1.0), q * (KO + 4)))
    flaeche(g, SCHIEFER, [(a, 29.05, 29.45), (b, 29.05, 29.45), (b, 29.20, 22.6), (a, 29.20, 22.6)], age=.5, ash=0)
    for k, a in enumerate(ax):
        if k % 2:
            lichtkuppel(g, a, 26.2, 29.12)
    rohr_(g, w, sn(w, q * (MI + .30)), 24.1, stufen=((23.6, .42), (18.75, .30), (12.1, .52), (6.85, .50)), d=.14, y0=1.4)
    kasten_(g, min(q * MI, q * KO), 19.6, max(q * MI, q * KO), FV + EV, -1.0, 28.9)


def bau():
    g = Geo()
    for q in (1, -1):
        fluegel(g, q)
    return g


ANSICHTEN = {
    'elbe': ansicht((36, 1.7, 62), (36, 13, 32), 58, (170, 38)), 'nah': ansicht((39, 1.7, 40.5), (35.3, 7.5, 32.3), 70, (170, 38)),
    'fenster': ansicht((27, 15, 41), (28.4, 17, 32), 60, (150, 35)), 'portal': ansicht((35.3, 1.8, 41), (35.3, 7.4, 32), 66, (190, 40)),
}
