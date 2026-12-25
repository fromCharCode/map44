"""Japanisches Palais, Säulenvorbau am Palaisplatz: Durchfahrt mit drei Bögen, Loggia, Kompositordnung, Giebel, Attika mit zwei Figuren, Kuppel."""
from palaislib import *

INFO = info("palais_portikus.glb", "Japanisches Palais, Portikus mit Loggia, Giebel und Kuppel. Maße aus dem Frontfoto, Tiefe der Loggia geschätzt.")
AL = .28
F, SE = -31.50, 9.35                                          # Wandflucht vorn, seitlich
WL = -29.85                                                   # Vorderwand der Loggia
C = 9.45                                                      # Achse in Wandkoordinaten (s = 9,45 - a)
SAE = (2.60, 3.65, 7.72)                                      # Säulenachsen je Seite
SR, SZ = .42, -31.02
PF = ((8.29, 2.30), (3.13, 2.24))                             # Pfeiler: Mitte, Breite
GS, GY = .438, 20.64                                          # Giebel: Steigung, Scheitel des Feldes
FP, ZP, HP, TP = 15.90, 16.38, 16.94, 17.22                   # Gebälk: Oberkante Architrav, Fries, Hängeplatte, Sima
SX, VV = SE + .24, -31.52                                     # Außenflucht der Eckpfeiler seitlich und vorn
KM, KX, KZ = -22.3, 7.62, 6.9
BOEGEN = ((C - 5.66, 2.02, 4.36), (C, 2.78, 4.22), (C + 5.66, 2.02, 4.36))


def w_front(b=F):
    return Wand([(C, b), (-C, b)])


def ecke_(sg):
    """Grundriss des Eckpfeilers: von der Seitenwand um die Ecke bis zur Bogenwand"""
    P = [(SE, -28.72), (SX, -28.72), (SX, VV), (7.14, VV), (7.14, -31.18)]
    return P if sg > 0 else [(-x, z) for x, z in P[::-1]]


def pfeiler(g):
    """Erdgeschoss: vier genutete Pfeiler, dazwischen zurückgesetzte Bogenwände mit Fasche und Feston"""
    w = w_front(-31.18)
    V = .34                                                       # Vorsprung der Pfeiler vor die Bogenwand
    boegen = BOEGEN
    ops = []
    for s, br, y in boegen:
        o = Op(s, br, -.4, y, 'arch', n=18)
        ops.append(o)
        g.sweep('Stone', o.contour(), [(.34, 0), (.34, .10), (.27, .13), (.21, .07), (.05, .08), (0, .04), (0, -2.30)], w=w, plane='v', age=AL, ash=0)
        x, z = w.xz(s, .08)
        g.fig('jp_feston', x, y + br / 2 - .52, z, w.yaw(s), 1.0 if br > 2.5 else .82)
    pf = [(C + q * m, b) for q in (-1, 1) for m, b in PF]
    rand = sorted([0] + [c for s, b in pf for c in (s - b / 2, s + b / 2)] + [w.L])
    for a, b in zip(rand[2:-1:2], rand[3:-1:2]):
        g.panel(w, a, b, FUSS, GU, [o for o in ops if a < o.c < b], age=AL, ash=1)
    sock = [(.20, FUSS), (.20, 1.16), (.14, 1.24), (.10, 1.24), (.10, 2.06), (.05, 2.14), (.05, 2.20), (0, 2.24)]
    pfl = [ecke_(1), [(4.25, -31.18), (4.25, VV), (2.01, VV), (2.01, -31.18)], [(-2.01, -31.18), (-2.01, VV), (-4.25, VV), (-4.25, -31.18)], ecke_(-1)]
    for P in pfl:
        g.sweep('Stone', P, sock, smooth=False, age=AL + .22, ash=1)
        g.sweep('Stone', P, nutprofil(2.24, GV + .01), smooth=False, age=AL, ash=1)
        # Postamente der Säulen und Eckpilaster
        g.sweep('Stone', P, [(.02, GU), (.09, GU + .02), (.09, GU + .12), (.02, GU + .18), (0, GU + .20), (0, 7.60), (.05, 7.64), (.08, 7.72), (.08, 7.82), (-.10, 7.87)], age=AL + .10, ash=0)
        q = np.array(P)
        x0, x1, z0, z1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), max(q[:, 1].max(), -30.4)
    for q in (-1, 1):                                              # Flanken der Postamente zur Loggia hin
        for x0, x1 in ((7.14, SE), (2.01, 4.25)):
            for x, m in ((x0, -1), (x1, 1)):
                g.poly('Stone', [(q * x, GU, -31.2), (q * x, 7.84, -31.2), (q * x, 7.84, -30.4), (q * x, GU, -30.4)], n=(q * m, 0, 0), age=AL + .1, ash=0)
            g.poly('Stone', [(q * x0, GU, -30.4), (q * x0, 7.84, -30.4), (q * x1, 7.84, -30.4), (q * x1, GU, -30.4)], n=(0, 0, 1), age=AL + .1, ash=0)
    for a, b, h in ((7.14, SX, -28.72), (2.01, 4.25, -30.4), (-4.25, -2.01, -30.4), (-SX, -7.14, -28.72)):      # Oberseite der Postamente
        g.poly('Stone', [(x, 7.835, z) for x, z in rechteck(a, VV, b, h)], n=(0, 1, 0), age=AL + .2, ash=0)
    G = [(SE, RN)] + pfl[0] + pfl[1] + pfl[2] + pfl[3] + [(-SE, RN)]
    gurt(g, G, AL + .06)
    for a, b in ((C - 7.14, C - 4.25), (C - 2.01, C + 2.01), (C + 4.25, C + 7.14)):
        ovalbalustrade(g, w, a, b, GU, .82, d=.06, dep=.22, alt=AL + .12, step=.54)


def seiten(g):
    """Seitenwände: Bogen der Durchfahrt, darüber Bogen der Loggia mit Kämpfergesims und Wappenrelief"""
    for sg in (1, -1):
        P = [(SE, RN), (SE, F)] if sg > 0 else [(-SE, F), (-SE, RN)]
        w = Wand(P)
        S = (lambda b: RN - b) if sg > 0 else (lambda b: b - F)       # Tiefe b -> Wandkoordinate
        s0 = S(-27.10)
        o = Op(s0, 2.70, -.4, 4.02, 'arch', n=18)
        g.sweep('Stone', o.contour(), [(.38, 0), (.38, .10), (.30, .13), (.24, .07), (.06, .08), (0, .04), (0, -1.0)], w=w, plane='v', age=AL + .05, ash=0)
        g.panel(w, 0, w.L, FUSS, GU, [o], age=AL + .05, ash=1)
        x, z = w.xz(s0, .08)
        g.fig('jp_feston', x, 4.02 + 1.35 - .52, z, w.yaw(s0), 1.0)
        # Loggia
        t = S(-26.85)
        q = Op(t, 2.56, GU, 11.98, 'arch', n=18)
        g.sweep('Stone', q.contour(), [(.34, 0), (.34, .08), (.27, .12), (.21, .07), (.05, .07), (0, .04), (0, -.95)], w=w, plane='v', age=AL + .04, ash=0)
        g.panel(w, 0, w.L, GU, AR, [q], age=AL + .04, ash=1)
        for c0, c1 in ((q.a - .62, q.a), (q.b, q.b + .62)):
            kaempfer(g, w, c0, c1, 11.62, .06, AL + .1)
        x, z = w.xz(t, .02)
        g.fig('jp_seitenwappen', x, 13.18, z, w.yaw(t), 1.0)
        ovalbalustrade(g, w, q.a, q.b, GU, .82, d=-.12, dep=.22, alt=AL + .15, step=.50)
        # Pilaster: am Haus schmal, neben der Ecke halb verdeckt, an der Ecke voll
        for b_, br, v in ((RN - .42, .62, .08), (-29.17, .74, .06), (-30.96, .96, .14)):
            g.pilaster(w, S(b_), br, v, 7.87, 15.45, hb=.38, hc=1.05, age=AL + .02, ash=1)


def kaempfer(g, w, a, b, y, v, alt):
    g.sweep('Stone', [(a, 0), (a, v), (b, v), (b, 0)], [(0, y), (.05, y + .03), (.05, y + .15), (.11, y + .22), (.13, y + .32), (.13, y + .36), (-.05, y + .39)], w=w, age=alt, ash=0)


def loggia(g):
    """Vorderwand der Loggia hinter den Säulen: Mittelbogen mit Kartusche, zwei Türen mit Inschrifttafeln darüber"""
    w = w_front(WL)
    m = Op(C, 2.74, GU, 12.08, 'arch', n=18)
    g.sweep('Stone', m.contour(), [(.36, 0), (.36, .10), (.28, .14), (.22, .08), (.05, .08), (0, .05), (0, -.90)], w=w, plane='v', age=AL, ash=0)
    ops = [m]
    for a, b in ((m.a - .74, m.a), (m.b, m.b + .74)):
        kaempfer(g, w, a, b, 11.70, .06, AL + .08)
    x, z = w.xz(C, .04)
    g.fig('jp_palaiskartusche', x, 12.96, z, w.yaw(C), 1.0)
    for q in (-1, 1):
        s = C + q * 5.72
        o = Op(s, 1.62, GU, 11.12, 'seg', .18)
        ops.append(o)
        g.sweep('Stone', o.contour(), [(.32, 0), (.32, .10), (.25, .13), (.19, .07), (.05, .07), (0, .04), (0, -.90)], w=w, plane='v', age=AL, ash=0)
        verdachung(g, w, s, 11.72, 2.75, 0, AL + .1, .40)
        for e in (-1, 1):                                             # hängende Voluten neben dem Sturz
            konsole(g, w, s + e * 1.08, 10.62, 11.72, .20, .24, age=AL + .05)
            g.scheibe(w, s + e * 1.08, 10.52, [(.10, 0), (.10, .10), (0, .16)], 9, age=AL + .1, ash=0) if not lmlib.GROB else None
        t = [(s - 1.42, 12.52), (s - 1.42, 15.18), (s + 1.42, 15.18), (s + 1.42, 12.52)]
        g.sweep('Stone', t, [(0, 0), (0, .05), (-.05, .05), (-.09, 0)], w=w, plane='v', closed=True, age=AL, ash=0)
        T = ['CONDIDERVNT', 'AVGVSTI', 'PRIMI TRES.'] if q < 0 else ['FRID. AVGVST. EL.', 'INSTAVRAVIT', 'AVXIT ORNAVIT.']
        for i, z_ in enumerate(T):
            schrift(g, w, s, 14.46 - i * .46, .21, z_, .010, .16)
    g.panel(w, C - 9.3, C + 9.3, GU, AR + .02, ops, age=AL, ash=1)
    # Rückseite der Wand, Hauptmauer, Boden und Decken
    r = Wand([(-C, WL + .90), (C, WL + .90)])
    g.panel(r, C - 9.3, C + 9.3, GU, 15.32, [Op(2 * C - o.c, o.w, o.y0, o.y1, o.kind, o.rise if o.kind == 'seg' else None, n=o.n) for o in ops], age=AL + .05, ash=1)
    for sg in (1, -1):                                             # Innenseiten der Seitenwände
        v = Wand([(sg * (SE - .95), WL), (sg * (SE - .95), RN)]) if sg > 0 else Wand([(-SE + .95, RN), (-SE + .95, WL)])
        t = (-26.85 - WL) if sg > 0 else RN + 26.85
        g.panel(v, 0, v.L, GU, 15.32, [Op(t, 2.56, GU, 11.98, 'arch', n=18)], age=AL + .05, ash=1)
        u = (-27.10 - WL) if sg > 0 else RN + 27.10
        g.panel(v, 0, v.L, -.4, 5.62, [Op(u, 2.70, -.4, 4.02, 'arch', n=18)], age=AL + .12, ash=1)
    g.poly('Stone', [(-SE, AR + .01, F), (SE, AR + .01, F), (SE, AR + .01, WL), (-SE, AR + .01, WL)], n=(0, -1, 0), age=AL, ash=0)
    g.poly('Putz', [(-SE, 15.30, WL), (SE, 15.30, WL), (SE, 15.30, RN), (-SE, 15.30, RN)], n=(0, -1, 0), age=.3, ash=0)
    g.poly('Platten', [(-SE, GU - .01, -31.2), (SE, GU - .01, -31.2), (SE, GU - .01, RN), (-SE, GU - .01, RN)], n=(0, 1, 0), age=.5, ash=1)
    g.poly('Putz', [(-SE, 5.62, -28.9), (SE, 5.62, -28.9), (SE, 5.62, RN), (-SE, 5.62, RN)], n=(0, -1, 0), age=.35, ash=0)
    g.poly('Platten', [(-SE, -.06, -31.9), (SE, -.06, -31.9), (SE, -.06, RN), (-SE, -.06, RN)], n=(0, 1, 0), age=.6, ash=1)
    g.sweep('Stone', [(SE + .02, RN), (SE + .02, -31.92), (-SE - .02, -31.92), (-SE - .02, RN)], [(0, FUSS), (0, -.09), (-.03, -.06)], age=AL + .3, ash=0)      # Antritt der Durchfahrt
    i_ = Wand([(-C, -28.88), (C, -28.88)])                               # Innenseite der Pfeilerreihe
    g.panel(i_, .95, 2 * C - .95, -.4, 5.62, [Op(s, br, -.4, y, 'arch', n=18) for s, br, y in BOEGEN], age=AL + .12, ash=1)


def rueckwand(g):
    """Hauptmauer hinter Durchfahrt und Loggia: nur die Mittelachse ist geöffnet, seitlich zeigen die Fotos glatte Flächen"""
    w = w_front(RN)
    al = AL + .1
    f = [(.30, 0), (.30, .10), (.23, .14), (.17, .08), (.04, .08), (0, .05)]
    ops = [bogenfenster(g, w, C, 2.60, -.02, 4.05, frame=f, alt=al, tuer=True)]
    g.panel(w, .9, 2 * C - .9, -.4, 5.64, ops, age=al, ash=1)
    ops = [bogenfenster(g, w, C, 2.84, GU + .02, 12.10, frame=f, alt=al, tuer=True)]
    g.panel(w, .9, 2 * C - .9, GU, 15.32, ops, age=al, ash=1)
    g.box(w, C - 2.0, C + 2.0, -.06, .0, 0, .7, 'Platten', age=.5, ash=0)


# Buchstaben als Striche auf einem 4 x 6 Raster; Bögen werden als Vielecke gezogen
_B = {'A': [[(0, 0), (2, 6), (4, 0)], [(.8, 2.2), (3.2, 2.2)]], 'B': [[(0, 0), (0, 6), (2.2, 6), (3.2, 5.4), (3.2, 3.9), (2.2, 3.2), (0, 3.2)], [(2.2, 3.2), (3.6, 2.5), (3.6, .8), (2.4, 0), (0, 0)]],
      'C': [[(4, 5), (3, 5.9), (1.4, 5.9), (.2, 4.4), (.2, 1.6), (1.4, .1), (3, .1), (4, 1)]], 'D': [[(0, 0), (0, 6), (2, 6), (3.8, 4.4), (3.8, 1.6), (2, 0), (0, 0)]],
      'E': [[(3.4, 0), (0, 0), (0, 6), (3.4, 6)], [(0, 3.1), (2.6, 3.1)]], 'F': [[(0, 0), (0, 6), (3.4, 6)], [(0, 3.1), (2.6, 3.1)]],
      'G': [[(4, 5), (3, 5.9), (1.4, 5.9), (.2, 4.4), (.2, 1.6), (1.4, .1), (3, .1), (4, 1), (4, 2.6), (2.8, 2.6)]], 'I': [[(0, 0), (0, 6)]],
      'L': [[(0, 6), (0, 0), (3.2, 0)]], 'M': [[(0, 0), (.6, 6), (2.5, 1), (4.4, 6), (5, 0)]], 'N': [[(0, 0), (0, 6), (4, 0), (4, 6)]],
      'O': [[(2, 0), (.2, 1.6), (.2, 4.4), (2, 6), (3.8, 4.4), (3.8, 1.6), (2, 0)]], 'P': [[(0, 0), (0, 6), (2.4, 6), (3.6, 5.2), (3.6, 3.6), (2.4, 2.8), (0, 2.8)]],
      'R': [[(0, 0), (0, 6), (2.4, 6), (3.5, 5.2), (3.5, 3.8), (2.4, 3.0), (0, 3.0)], [(2, 3), (3.9, 0)]],
      'S': [[(3.4, 5.1), (2.4, 5.95), (1, 5.95), (.2, 5), (.4, 3.8), (3.1, 2.4), (3.4, 1.1), (2.4, .05), (1, .05), (0, .9)]], 'T': [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
      'X': [[(0, 0), (4, 6)], [(4, 0), (0, 6)]], 'V': [[(0, 6), (2, 0), (4, 6)]], '.': [[(.1, .0), (.1, .5)]]}


def schrift(g, w, s, y, h, text, d, weite=.22):
    """vergoldete Kapitalen, flach auf den Stein gesetzt"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    k = h / 6
    br = [0.55 if c in 'I.' else 5.0 if c == 'M' else 4.0 for c in text]
    B = sum(.5 * 6 * k if c == ' ' else b * k for c, b in zip(text, br)) + weite * h * (len(text) - 1) * 1.6
    x = s - B / 2
    for c, b in zip(text, br):
        if c != ' ':
            for P in _B[c]:
                Q = [(x + a * k, y + e * k) for a, e in P]
                if Q[0] == Q[-1]:
                    Q = Q[:-1] + [Q[0]]
                g.sweep('Gold', Q, [(h * .055, 0), (h * .055, d), (-h * .055, d), (-h * .055, 0)], w=w, plane='v', caps=True, **N0)
        x += (.5 * 6 * k if c == ' ' else b * k) + weite * h * 1.6
    g.grp = vor


def ordnung(g):
    w = w_front(F)
    d = F - SZ                                                      # Säulenachse vor (negativ: hinter) der Gebälkflucht
    for q in (-1, 1):
        for a in SAE:
            s = C + q * a
            g.column((s, d), SR, 7.87, 15.47, w=w, hb=.40, hc=1.06, segs=26, trommel=1.7, age=AL, ash=1.0, kap=AL + .12)
            g.box(w, s - .56, s + .56, 7.86, 7.96, d - .56, d + .56, age=AL + .1, ash=0)
            g.box(w, s - .52, s + .52, 15.36, 15.48, d - .52, d + .52, faces='flrb', age=AL, ash=0)
        s = C + q * 8.93                                               # Eckpfeiler mit Pilaster nach vorn
        g.rect(w, s - .42, s + .42, 7.80, AR, 0, age=AL, ash=1)
        g.pilaster(w, s, .80, .045, 7.87, 15.47, hb=.38, hc=1.05, age=AL, ash=1)
        i = s - q * .40
        v = Wand([w.xz(i, -2.9), w.xz(i, .02)]) if q > 0 else Wand([w.xz(i, .02), w.xz(i, -2.9)])
        g.panel(v, 0, v.L, 7.8, AR, [], age=AL, ash=1)
        for a in SAE:                                                   # flache Wandpilaster hinter den Säulen
            g.pilaster(w_front(WL), C + q * a, .74, .10, 7.0, 15.47, hb=.36, hc=1.05, full=False, age=AL, ash=1)
    G = [(SE, RN), (SE, F), (-SE, F), (-SE, RN)]
    gebaelk_(g, G)
    schrift(g, w, C, FP + .10, .33, 'MVSEVM VSVI PVBLICO PATENS.', .055, .215)
    zahnschnitt(g, Wand([(SE, F), (-SE, F)]), .12, 2 * SE - .12, ZP + .10, .20)
    zahnschnitt(g, Wand([(SE, RN), (SE, F)]), .4, RN - F, ZP + .10, .20)
    zahnschnitt(g, Wand([(-SE, F), (-SE, RN)]), 0, RN - F - .4, ZP + .10, .20)


def gebaelk_(g, G):
    """Gebälk des Vorbaus: niedriger als am Haus; vorn endet es mit der Hängeplatte, die Sima läuft seitlich und auf den Giebelschrägen"""
    g.sweep('Stone', G, [(0, AR), (.04, AR), (.04, AR + .12), (.08, AR + .14), (.08, AR + .27), (.11, AR + .30), (.16, AR + .38), (.16, FP - .02), (.03, FP)], age=AL + .08, ash=0)
    g.sweep('Stone', G, [(.03, FP), (.03, ZP)], age=AL + .02, ash=1)
    g.sweep('Stone', G, [(.03, ZP), (.08, ZP + .02), (.10, ZP + .08), (.18, ZP + .09), (.18, ZP + .23), (.26, ZP + .25), (.30, ZP + .30), (.56, ZP + .32), (.56, ZP + .30), (.60, ZP + .30), (.60, ZP + .50), (.64, ZP + .53), (.66, HP), (-.05, HP + .01)], age=AL + .16, ash=0)
    for sg in (1, -1):
        P = [(sg * SE, RN), (sg * SE, F - .78)][::sg]
        g.sweep('Stone', P, [(.62, HP - .01), (.64, HP + .06), (.70, HP + .14), (.76, HP + .20), (.80, HP + .22), (.80, TP), (-.05, TP + .01)], caps=True, age=AL + .2, ash=0)


def zahnschnitt(g, w, a, b, y, d, step=.21):
    vor, g.grp = g.grp, 'nah'
    if not lmlib.GROB:
        n = int((b - a) / step)
        for i in range(n):
            s = a + (b - a) * (i + .5) / n
            g.box(w, s - .058, s + .058, y, y + .11, d - .08, d + .05, faces='flrb', age=AL + .15, ash=0)
    g.grp = vor


def giebel(g):
    """Dreiecksgiebel: Feld mit Relief, schräge Gesimse mit senkrechtem Anschnitt auf dem Kranzgesims, Kupferdach dahinter"""
    w = w_front(F)
    yk = HP                                                          # Oberkante des waagerechten Gesimses
    h = (GY - yk) / GS
    giebelfeld(g, w, C, yk - .02, 2 * h + .1, GY - yk + .05, .02, alt=AL + .05)
    x, z = w.xz(C, .0)
    g.fig('jp_giebel', x, yk, z, w.yaw(C), 1.0)
    k = math.sqrt(1 + GS * GS)
    prof = [(0, .02), (0, .10), (.08, .12), (.16, .22), (.20, .30), (.26, .30), (.30, .58), (.52, .60), (.56, .64), (.64, .70), (.74, .74), (.80, .76), (.84, .76), (.86, .50)]
    am = SE + .78
    for q in (-1, 1):
        L = [min(am, (GY + o * k - yk) / GS) for o, _ in prof]
        for j in range(len(prof) - 1):
            (o0, d0), (o1, d1) = prof[j], prof[j + 1]
            t = np.array([o1 - o0, d1 - d0])
            n = np.array([d1 - d0, -(o1 - o0)]) / max(1e-9, np.hypot(*t))        # (nach oben, nach vorn), zeigt aus dem Profil
            n = -n
            V, N, U = [], [], []
            for o, d, l in ((o0, d0, L[j]), (o1, d1, L[j + 1])):
                y = GY + o * k
                r = [(0.0, y), (l, y - l * GS)]
                V.append([w.map(np.array(C + q * a), np.array(yy), np.array(d)) for a, yy in r])
                # Normale: im Schnitt senkrecht zur Steigung
                nv = np.array([q * GS / k * n[0], n[0] / k, n[1]])
                N.append([w.map(np.array(C + q * a), np.array(yy), np.array(d), nv)[1] for a, yy in r])
                U.append([(a * k, o + d) for a, _ in r])
            g.grid('Stone', np.array(V), np.array(N), np.array(U), age=AL + .16, ash=0)
        # senkrechter Anschnitt der Schräge an der Traufe
        E = [w.map(np.array(C + q * am), np.array(GY + o * k - am * GS), np.array(d)) for (o, d), l in zip(prof, L) if l >= am - 1e-6]
        e0, e1 = [w.map(np.array(C + q * am), np.array(yk), np.array(d)) for d in (prof[[l >= am - 1e-6 for l in L].index(True)][1], prof[-1][1])]
        g.poly('Stone', [e0] + E + [e1], n=(-q * 1.0, 0, 0), age=AL + .2, ash=0)
        if not lmlib.GROB:
            vor, g.grp = g.grp, 'nah'
            n = int(h * .97 / .215)
            for i in range(n):
                a = (i + .5) * .215 + .05
                y = GY - a * GS + .16 * k
                g.box(w, C + q * a - .058, C + q * a + .058, y - .13, y + .03, .10, .27, faces='flrb', age=AL + .12, ash=0)
            g.grp = vor
        # Kupferdach des Giebels bis in die Kuppel hinein
        y0 = GY + .86 * k
        P = [w.map(np.array(C + q * a), np.array(y0 - a * GS + (.03 if d > 0 else 0)), np.array(d)) for a, d in ((0, .80), (am + .04, .80), (am + .04, -.9), (0, -.9))]
        g.dach(KU, P, age=.30, ash=0)
        P = [w.map(np.array(C + q * a), np.array(y0 - a * GS), np.array(d)) for a, d in ((0, -.9), (7.6, -.9), (7.6, -4.6), (0, -6.0))]
        g.dach(KU, P, age=.34, ash=0)
        g.sweep(KU, [(C + q * (am + .04), y0 - (am + .04) * GS - .02), (C, y0 - .02)][::q], [(.09, .0), (.09, .80), (-.03, .80), (-.03, .74)], w=w, plane='v', age=.30, ash=0)


def attika(g):
    """Attika hinter dem Giebel: Eckblöcke mit Figuren, seitlich Docken zwischen Pfosten"""
    al = AL + .22
    v, h = -30.72, -29.60
    for sg in (1, -1):
        x0, x1 = (3.2, 9.30) if sg > 0 else (-9.30, -3.2)
        g.sweep('SteinRuss', rechteck(x0, v, x1, h), [(.06, 17.3), (.06, 17.80), (0, 17.86), (0, 19.32), (.05, 19.36), (.08, 19.46), (.22, 19.52), (.24, 19.66), (.24, 19.72), (-.2, 19.76)], closed=True, age=al, ash=1)
        g.poly('SteinRuss', [(x, 19.75, z) for x, z in rechteck(x0, v, x1, h)], n=(0, 1, 0), age=al + .2, ash=0)
        c = sg * 8.36
        g.sweep('SteinRuss', rechteck(c - .92, v - .08, c + .92, h + .30), [(0, 19.6), (0, 20.10), (-.04, 20.16), (-.3, 20.17)], closed=True, age=al + .12, ash=0)
        g.poly('SteinRuss', [(x, 20.155, z) for x, z in rechteck(c - .9, v - .06, c + .9, h + .28)], n=(0, 1, 0), age=al + .2, ash=0)
        g.fig('jp_saxonia' if sg > 0 else 'jp_minerva', c, 20.15, (v + h) / 2 + .1, 0.0, 2.95, mat='Patina')
        w = Wand([(sg * 9.05, RN - .75), (sg * 9.05, h)]) if sg > 0 else Wand([(-9.05, h), (-9.05, RN - .75)])
        g.sweep('SteinRuss', [w.xz(0, .20), w.xz(w.L, .20)], [(0, 17.3), (0, 17.68), (.04, 17.72), (-.4, 17.76)], age=al, ash=0)
        g.balustrade(w, 0, w.L, 17.74, h=1.15, dep=.32, step=.36, r=.105, age=al)
        p = 0 if sg > 0 else w.L
        g.pfosten(w, p, .74, 17.3, 1.72, .60, age=al)
        # Abdeckung zwischen Attika und Dach
        a, b = sorted((sg * 5.0, sg * 9.6))
        g.poly(KU, [(a, 17.62, RN + .2), (b, 17.52, RN + .2), (b, 17.52, h), (a, 17.62, h)], n=(0, 1, 0), age=.5, ash=0)
    for sg in (1, -1):
        g.sweep(KU, [(sg * SE, RN), (sg * SE, F + .86)][::sg], [(.78, TP - .02), (.84, TP), (.84, TP + .04), (.05, TP + .14), (-.4, TP + .16)], caps=True, age=.40, ash=0)


def kuppel_(g):
    g.sweep('KuppelGruen', rechteck(-KX, KM - KZ, KX, KM + KZ), [(0, 17.6), (0, 19.4), (0, 20.78)], closed=True, age=.42, ash=0)
    g.poly('KuppelGruen', [(x, 20.775, z) for x, z in rechteck(-KX, KM - KZ, KX, KM + KZ)], n=(0, 1, 0), age=.6, ash=0)      # Zwickel unter den Eckbändern
    kuppel(g, KX, KM, KZ, 20.76, 26.18, alt=.52)
    kuppelaufsatz(g, 2.86, KM, 2.86 + KZ - KX, 26.22, alt=.62, mat='KupferDunkel')


def bau():
    g = Geo()
    pfeiler(g)
    seiten(g)
    loggia(g)
    rueckwand(g)
    ordnung(g)
    giebel(g)
    attika(g)
    kuppel_(g)
    kollision(g)
    return g


def kollision(g):
    """Durchfahrt begehbar: vier Pfeiler und die Seitenmauern einzeln, darüber Loggiaboden, Säulen und Gebälk"""
    for q in (-1, 1):
        for a, b, z0, z1 in ((6.85, 9.60, -31.55, -28.60), (1.42, 4.90, -31.55, -28.90), (8.38, 9.45, -25.75, RN)):
            x0, x1 = sorted((q * a, q * b))
            kasten_(g, x0, z0, x1, z1, -1.2, 5.6)
        for a in SAE:
            kasten_(g, q * a - .40, SZ - .40, q * a + .40, SZ + .40, GU, 15.6)
        x0, x1 = sorted((q * 8.4, q * 9.4))
        kasten_(g, x0, F, x1, -28.2, GU, 15.6)
        kasten_(g, x0, -25.5, x1, RN, GU, 15.6)
        x0, x1 = sorted((q * 1.40, q * 9.3))
        kasten_(g, x0, WL, x1, WL + .9, GU, 15.6)
    kasten_(g, -9.5, F, 9.5, RN, 5.6, GU)
    kasten_(g, -9.4, F, 9.4, RN, 15.4, 17.3)
    kasten_(g, -9.35, RN, 9.35, RN + .6, -1.2, 17.3)
    # Boden der Durchfahrt mit Anlauf vom Gehweg
    g.boden([(-9.4, -31.9), (9.4, -31.9), (9.4, RN), (-9.4, RN)], -.06)
    rampe(g, -9.4, 9.4, -31.9, -.06, -33.2, -.42)
    # Giebel, Attika, Kuppel
    g.kol([(-9.6, -32.2), (9.6, -32.2), (9.6, -29.6), (-9.6, -29.6)], 17.2, 17.4)
    for q in (-1, 1):
        k = [(q * 9.6, 17.3, z) for z in (-32.2, -30.6)] + [(0, 21.6, z) for z in (-30.6, -32.2)]
        g.col += [k[0], k[1], k[2], k[0], k[2], k[3]]
        x0, x1 = sorted((q * 3.2, q * 9.4))
        kasten_(g, x0, -30.7, x1, -29.6, 17.3, 19.75)
    kasten_(g, -7.4, KM - 6.7, 7.4, KM + 6.7, 17.3, 23.4)
    kasten_(g, -5.6, KM - 4.9, 5.6, KM + 4.9, 23.4, 26.0)


ANSICHTEN = {
    'front': ansicht((1.8, 1.6, -78), (0, 10.5, -31), 30, (300, 30)), 'nah': ansicht((-3.5, 1.4, -38.5), (0.5, 7.5, -31), 82, (300, 30)),
    'loggia': ansicht((0, 9.2, -44), (0, 10.8, -31), 50, (300, 30)), 'giebel': ansicht((0, 18.2, -46), (0, 18.8, -31), 58, (290, 40)),
    'schraeg': ansicht((24, 1.6, -58), (0, 11, -30), 48, (260, 30)), 'kuppel': ansicht((16, 30, -48), (0, 21, -25), 46, (260, 40)), 'durchfahrt': ansicht((8, 1.2, -27.2), (-9, 2.2, -27.4), 78, (300, 25)),
}
