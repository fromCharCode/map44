"""Eingangsanlage des Neuen Annenfriedhofs in Löbtau, östliche Hälfte (Robert Wimmer, 1875 bis 1878, Neorenaissance): Gruftarkaden am Hof,
Kopfpavillon zur Kesselsdorfer Straße und Hallenflügel im Süden. Der Kuppelbau zwischen den Flügeln ist seit 1945 verloren.

Rahmen: Mittelachse der Anlage im Schnitt mit der Hallenachse, x = Abstand von der Mittelachse nach außen, z nach Süden, y über 19,0 (Boden der
Arkaden). Grundriss aus dem Stadtmodell, Höhen aus DOM1, Gliederung aus fünf Fotos des Friedhofs. Die westliche Hälfte ist gespiegelt
(annen_west.py), im Stadtmodell sind beide Hälften auf wenige Dezimeter gleich.
Annahmen: Zahl der Arkadenfelder (neun, aus Länge und Bogenverhältnis), Westwand des Kopfpavillons geschlossen, Grabmale sind freie Formen ohne
Namen; die Figuren an den Wandgräbern sind weggelassen.
"""
from putzbau import *

BO = 19.0
INFO = {"file": "annen_ost.glb", "x": -2435.85, "z": 838.12, "y": BO, "yaw": 5.08, "teilhoehe": 40.0, "zelle": 60.0, "boden": -.4, "glied": .10,
        "notes": "Neuer Annenfriedhof, östliche Arkaden: neun Gruftbögen auf ionischen Säulen, Kopfpavillon, Hallenflügel mit Portikus"}
H = lambda h: h - BO
SA, PU, QU, BL, HO = 'SandAnnen', 'PutzAnnen', 'QuaderAnnen', 'BlechGaube', 'BalkenTurm'
UH, UA = 24.55, 30.0                                          # Arkadenfront am Hof, Außenwand
VN, VS = -32.6, -5.9
N = 9
TF = (VS - VN) / N
W = dict(ash=0, age=.45)
F = dict(ash=1, age=.45)


# ---------------------------------------------------------------- Glieder
def pil(g, w, s, wd, p, y0, y1, mat=SA, hb=.26, hc=.30, d=0.0):
    """toskanischer Pilaster mit attischer Basis"""
    a, b = s - wd / 2, s + wd / 2
    g.box(w, a, b, y0 + hb, y1 - hc, d - .02, d + p, mat, faces='flr', **W)
    if lmlib.GROB:
        g.box(w, a - .05, b + .05, y1 - hc, y1, d, d + p + .05, mat, faces='flrb', **W)
        return
    k = lambda e: [(a, d), (a, d + p), (b, d + p), (b, d)]
    g.sweep(mat, k(0), [(.09, y0), (.09, y0 + hb * .38), (.05, y0 + hb * .45), (.075, y0 + hb * .62), (.075, y0 + hb * .74), (.02, y0 + hb * .84), (0, y0 + hb)], w=w, **W)
    g.sweep(mat, k(0), [(0, y1 - hc), (.025, y1 - hc * .92), (.025, y1 - hc * .84), (0, y1 - hc * .78), (0, y1 - hc * .55), (.05, y1 - hc * .34), (.09, y1 - hc * .30), (.09, y1)], w=w, **W)


def gebaelkprofil(y0, y1, aus):
    h = y1 - y0
    return [(0, y0), (.05, y0 + .01), (.05, y0 + h * .13), (.08, y0 + h * .14), (.08, y0 + h * .26), (.13, y0 + h * .29), (.13, y0 + h * .33), (.04, y0 + h * .34), (.04, y0 + h * .64),
            (.10, y0 + h * .67), (.10, y0 + h * .77), (.17, y0 + h * .79), (aus * .85, y0 + h * .83), (aus * .85, y0 + h * .92), (aus, y0 + h * .97), (aus, y1)]


def gebaelkzug(g, P, y0, y1, aus, mat=SA):
    """Gebälk um mehrere Gebäudeecken: ein Zug auf Gehrung, der Zahnschnitt sitzt je Seite"""
    g.sweep(mat, P, gebaelkprofil(y0, y1, aus) + [(-.1, y1 + .05)], caps=True, ash=0, age=.5)
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        zahnschnitt(g, w, 0, w.L, y0, y1, 0.0, mat)


def zahnschnitt(g, w, s0, s1, y0, y1, d, mat):
    if lmlib.GROB:
        return
    h = y1 - y0
    gr, g.grp = g.grp, 'nah'
    n = max(1, int((s1 - s0) / .22))
    for i in range(n):
        s = s0 + (i + .5) * (s1 - s0) / n
        g.box(w, s - .055, s + .055, y0 + h * .68, y0 + h * .77, d + .09, d + .155, mat, faces='flrb', **W)
    g.grp = gr


def gebaelk(g, w, s0, s1, y0, y1, aus, zahn=True, d=0.0, mat=SA, caps=True, offen=''):
    """Architrav, Fries, Zahnschnitt und Kranzgesims von y0 bis y1; offen: l/r = Rückläufe an den Enden"""
    P = [(s0, d), (s1, d)]
    if 'l' in offen:
        P = [(s0, d - .4)] + P
    if 'r' in offen:
        P = P + [(s1, d - .4)]
    g.sweep(mat, P, gebaelkprofil(y0, y1, aus), w=w, caps=caps, ash=0, age=.5)
    if zahn:
        zahnschnitt(g, w, s0, s1, y0, y1, d, mat)


def bogenrahmen(g, w, o, d=0.0, br=.20, p=.07, mat=SA, schluss=True, fuss=False):
    """Archivolte um eine Bogenöffnung, wahlweise mit Schlussstein"""
    s = o.ss(w.ds)
    P = [(float(a), float(b)) for a, b in zip(s, o.hi(s))]
    if fuss:
        P = [(o.a, o.y0)] + P + [(o.b, o.y0)]
    g.sweep(mat, P, [(br, d), (br, d + p), (br * .72, d + p), (br * .66, d + p * .6), (br * .30, d + p * .6), (br * .24, d + p * .35), (0, d + p * .35), (0, d)], w=w, plane='v', **W)
    if schluss:
        y = o.top
        g.box(w, o.c - .13, o.c + .13, y - .05, y + .38, d, d + p + .10, mat, faces='flrtb', **W)
        if not lmlib.GROB:
            g.box(w, o.c - .10, o.c + .10, y + .02, y + .30, d + p + .10, d + p + .15, mat, faces='flrtb', c=.03, **W)


def laibung(g, w, o, t, mat=SA, d=0.0):
    """Leibung einer durchgehenden Öffnung der Tiefe t"""
    g.sweep(mat, o.contour(w.ds), [(0, d), (0, d - t)], w=w, plane='v', ash=0, age=.55)


def ionisch(g, x, z, y0, y1, r, dreh=0.0, mat=SA, segs=16):
    """Säule mit attischer Basis und ionischem Kapitell; Schnecken quer zur Richtung dreh (Grad, 0 = Ansicht von -x und +x)"""
    hb, hc = r * 1.05, r * 1.35
    g.lathe(mat, (x, z), [(r * 1.38, y0), (r * 1.38, y0 + hb * .28), (r * 1.18, y0 + hb * .36), (r * 1.12, y0 + hb * .52), (r * 1.24, y0 + hb * .60), (r * 1.24, y0 + hb * .80), (r * 1.04, y0 + hb), (r, y0 + hb * 1.1),
                          (r * .99, y0 + (y1 - y0) * .35), (r * .86, y1 - hc)], segs, **W)
    if lmlib.GROB:
        for w in seiten(quadrat(x, z, r * 1.25, r * 1.25)):
            g.rect(w, 0, w.L, y1 - hc, y1, 0, mat, **W)
        return
    q = r * .86
    g.lathe(mat, (x, z), [(q, y1 - hc), (q * 1.10, y1 - hc * .94), (q * 1.02, y1 - hc * .88), (q * 1.02, y1 - hc * .62), (q * 1.32, y1 - hc * .40), (q * 1.32, y1 - hc * .20)], segs, **W)
    a = math.radians(dreh)
    n, t = np.array([-math.cos(a), -math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    c = np.array([x, z])
    b, v = r * 1.28, r * .36
    for e in (1, -1):
        w = Wand([tuple(c + n * e * r * .98 - t * b * 1.2), tuple(c + n * e * r * .98 + t * b * 1.2)])
        if w.n[0] @ (n * e) < 0:
            w = Wand([tuple(c + n * e * r * .98 + t * b * 1.2), tuple(c + n * e * r * .98 - t * b * 1.2)])
        m = w.L / 2
        g.box(w, m - b * .86, m + b * .86, y1 - hc * .52, y1 - hc * .16, -.12, .01, mat, faces='ftb', **W)
        gr, g.grp = g.grp, 'nah'
        for q_ in (-1, 1):
            g.scheibe(w, m + q_ * b * .86, y1 - hc * .52, [(v, -.10), (v, .03), (v * .82, .03), (v * .74, .005), (v * .50, .005), (v * .42, .03), (v * .16, .035), (0, .045)], 12, mat, **W)
        g.grp = gr
    for q_ in (-1, 1):                                       # Polster zwischen den Schnecken
        p = c + t * q_ * b * .86
        g.tube(mat, [(p[0] - n[0] * r * .9, y1 - hc * .52, p[1] - n[1] * r * .9), (p[0], y1 - hc * .50, p[1]), (p[0] + n[0] * r * .9, y1 - hc * .52, p[1] + n[1] * r * .9)], v * .86, 8, **W)
    for i, (e, ya, yb) in enumerate(((1.20, .16, .08), (1.32, .08, 0))):
        P = [tuple(c + n * sx * r * e + t * sy * r * e) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        ar = sum(P[j][0] * P[(j + 1) % 4][1] - P[(j + 1) % 4][0] * P[j][1] for j in range(4))
        P = P if ar < 0 else P[::-1]
        g.sweep(mat, P, [(-.06, y1 - hc * ya), (0, y1 - hc * ya), (0, y1 - hc * yb)], closed=True, smooth=False, **W)


def zwickel(g, w, c, y, d=0.0):
    """flaches Laubwerk mit Köpfchen im Bogenzwickel"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    kopf_ = [(.085, d), (.080, d + .05), (.045, d + .085), (0, d + .095)]
    g.scheibe(w, c, y + .10, kopf_, 9, SA, sq=(1, 1.2), **W)
    for q in (-1, 1):
        P = [(c + q * .04, y + .02), (c + q * .14, y + .26), (c + q * .34, y + .30), (c + q * .22, y + .12), (c + q * .10, y - .10)]
        P = P if q < 0 else P[::-1]
        flaeche(g, w, P, d + .035, SA, **W)
        g.sweep(SA, P[::-1], [(0, d), (0, d + .035)], w=w, plane='v', closed=True, smooth=False, **W)
    flaeche(g, w, [(c - .06, y - .02), (c, y - .42), (c + .06, y - .02)], d + .03, SA, **W)
    g.sweep(SA, [(c - .06, y - .02), (c + .06, y - .02), (c, y - .42)], [(0, d), (0, d + .03)], w=w, plane='v', closed=True, smooth=False, **W)
    g.grp = gr


def kreisfries(g, w, s0, s1, y, r=.115, d=0.0):
    """Band aus Ringen zwischen zwei Leisten"""
    if lmlib.GROB:
        return
    for q in (-1, 1):
        g.sweep(SA, [(s0, 0), (s1, 0)], [(d, y + q * (r + .05) - .02), (d + .025, y + q * (r + .05) - .02), (d + .025, y + q * (r + .05) + .02), (d, y + q * (r + .05) + .02)], w=w, **W)
    gr, g.grp = g.grp, 'nah'
    n = int((s1 - s0) / (r * 2.15))
    for i in range(n):
        g.scheibe(w, s0 + (i + .5) * (s1 - s0) / n, y, [(r, d), (r, d + .03), (r * .66, d + .03), (r * .60, d + .004), (r * .28, d + .004), (r * .2, d + .03), (0, d + .035)], 10, SA, **W)
    g.grp = gr


def gitter(g, P, y, h=.75, mat='RostEisen', teil=.16):
    """schmiedeeiserne Einfassung entlang P"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    k = dict(ash=0, age=.4)
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        for q in (.10, h * .55, h):
            g.tube(mat, [(a[0], y + q, a[1]), (b[0], y + q, b[1])], .012, 4, **k)
        n = max(2, int(L / teil))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            dick = i in (0, n)
            g.tube(mat, [(p[0], y, p[1]), (p[0], y + h + (.12 if dick else .05), p[1])], .020 if dick else .009, 4, **k)
        w = Wand([tuple(a), tuple(b)])
        for i in range(n // 2):
            reif(g, w, (i * 2 + 1) * L / n, y + h * .78, teil * .62, 0, .007, mat, n=8, seg=3, **k)
    g.grp = gr


# ---------------------------------------------------------------- Wandgräber ohne Namen
def aedikula(g, w, s, y, br, ho, platte='GrabDunkel', mat=SA, d=0.0):
    """Wandgrab mit Pilastern, Giebel und Schriftplatte"""
    g.box(w, s - br / 2 - .06, s + br / 2 + .06, y, y + ho * .16, d, d + .34, mat, faces='flrt', **W)
    g.box(w, s - br / 2 + .1, s + br / 2 - .1, y + ho * .16, y + ho * .74, d, d + .14, mat, faces='f', **W)
    g.box(w, s - br * .28, s + br * .28, y + ho * .22, y + ho * .68, d + .14, d + .17, platte, faces='flrtb', **W)
    for q in (-1, 1):
        g.box(w, s + q * br * .42 - .08, s + q * br * .42 + .08, y + ho * .16, y + ho * .74, d, d + .24, mat, faces='flr', **W)
    g.sweep(mat, [(s - br / 2, d), (s - br / 2, d + .24), (s + br / 2, d + .24), (s + br / 2, d)], [(0, y + ho * .74), (.03, y + ho * .76), (.03, y + ho * .80), (.10, y + ho * .83), (.10, y + ho * .85), (-.3, y + ho * .86)], w=w, **W)
    giebelwand(g, w, [(s - br / 2 - .08, y + ho * .85), (s, y + ho), (s + br / 2 + .08, y + ho * .85)], y + ho * .85, d=d + .26, mat=mat, **W)
    giebelkante(g, w, [(s - br / 2 - .14, y + ho * .85), (s, y + ho * 1.01), (s + br / 2 + .14, y + ho * .85)], .10, .32 + d, .26 - d, mat, age=.45)


def wandkreuz(g, w, s, y, mat='GrabDunkel'):
    """freistehendes Kreuz auf Stufensockel vor der Wand"""
    for i, (b, h) in enumerate(((.62, .30), (.50, .34), (.36, .26))):
        y1 = y + h
        g.box(w, s - b, s + b, y, y1, .10 + i * .10, 1.05 - i * .16, mat, faces='flrt', **W)
        y = y1
    g.box(w, s - .10, s + .10, y, y + 1.75, .40, .56, SA, faces='flrt', c=.02, **W)
    g.box(w, s - .46, s + .46, y + 1.05, y + 1.25, .40, .56, SA, faces='flrtb', c=.02, **W)


def bogengruft(g, w, s, y, mat=SA):
    """Rundbogennische mit dunkler Tür und Rahmen"""
    o = Op(s, 1.9, y, y + 2.0, 'arch', n=14)
    bogenrahmen(g, w, o, d=.0, br=.30, p=.12, mat=mat, schluss=False, fuss=True)
    q = o.ss()
    g.between(w, q, o.lo(q), o.hi(q), .03, mat, **W)
    g.box(w, s - .62, s + .62, y + .1, y + 1.95, .03, .07, 'GrabDunkel', faces='flrt', **W)
    g.box(w, s - .72, s + .72, y + 1.95, y + 2.08, .03, .14, 'RostEisen', faces='flrtb', **W)


def tafel(g, w, s, y, br, ho, mat=SA, platte='GrabDunkel', kreuzchen=True):
    """Gedenktafel im Profilrahmen, oben ein kleines Kreuz"""
    o = Op(s, br, y, y + ho)
    g.sweep(mat, o.contour() + [(o.a, o.y0)], [(.12, 0), (.12, .07), (.05, .09), (0, .04), (0, 0)], w=w, plane='v', **W)
    g.rect(w, o.a, o.b, y, y + ho, .02, platte, **W)
    g.box(w, s - br / 2 - .16, s + br / 2 + .16, y + ho + .12, y + ho + .20, 0, .15, mat, faces='flrtb', **W)
    if kreuzchen:
        g.box(w, s - .04, s + .04, y + ho + .20, y + ho + .62, .02, .08, mat, faces='flrt', **W)
        g.box(w, s - .15, s + .15, y + ho + .42, y + ho + .50, .02, .08, mat, faces='flrtb', **W)


# ---------------------------------------------------------------- Arkadengang
def gang(g):
    w = Wand([(UH, VN), (UH, VS)])
    L = w.L
    KY, TOP = 3.22, 5.35
    ops = [Op((i + .5) * TF, TF - .44, KY, KY, 'arch', n=16) for i in range(N)]
    dk = .42
    for o in ops:
        bogenrahmen(g, w, o, br=.17, p=.05)
        laibung(g, w, o, dk)
    g.panel(w, 0, L, KY, TOP, ops, 0, SA, **F)
    i_ = Wand([(UH + dk, VS), (UH + dk, VN)])
    g.panel(i_, 0, L, KY, TOP, [Op(L - o.c, o.w, KY, KY, 'arch', n=16) for o in ops][::-1], 0, PU, ash=0, age=.6)
    gebaelk(g, w, 0, L, 5.28, H(24.95), .42)
    kreisfries(g, w, .1, L - .1, 4.98)
    for i in range(N + 1):
        z = VN + i * TF
        if 0 < i < N:
            zwickel(g, w, i * TF, KY + .82)
            ionisch(g, UH + dk / 2, z, .26, KY, .215)
            for q in seiten(quadrat(UH + dk / 2, z, .32, .32)):
                g.rect(q, 0, q.L, -.02, .26, 0, SA, **W)
            g.poly(SA, [(x, .26, y) for x, y in quadrat(UH + dk / 2, z, .32, .32)], n=(0, 1, 0), **W)
        else:                                                # Halbpfeiler an den Enden
            s = .22 if i == 0 else L - .22
            pil(g, w, s, .42, .04, 0, KY, d=.0)
            g.box(w, s - .22, s + .22, 0, KY, -dk, 0, SA, faces='flr', **W)
    # Stufen zum Hof
    for k in range(6):
        g.box(w, 0, L, -.155 * (k + 1) if k < 5 else -2.4, -.155 * k, (.34 * k if k else -.02), .34 * (k + 1), 'StufenAnnen', faces='ft', ash=0, age=.55)
    g.poly('Platten', [(UH, 0, VN), (UH, 0, VS), (UA - .4, 0, VS), (UA - .4, 0, VN)], n=(0, 1, 0), ash=1, age=.55)
    # Rückwand mit Blendbögen
    r = Wand([(UA - .4, VN), (UA - .4, VS)])
    B = [Op((i + .5) * TF, 2.2, .12, 2.75, 'arch', n=14) for i in range(N)]
    for i, o in enumerate(B):
        feld(g, r, o, .16, PU, ash=0, age=.5)
        bogenrahmen(g, r, o, br=.16, p=.04, schluss=False)
        art = (1, 0, 2, 3, 0, 2, 1, 3, 0)[i]
        if art == 1:
            aedikula(g, r, o.c, .12, 1.25, 2.9, d=-.16)
        elif art == 2:
            tafel(g, r, o.c, 1.1, .85, 1.35)
        elif art == 3:
            for q in (-.52, 0, .52):
                g.box(r, o.c + q - .2, o.c + q + .2, 1.0 + (.0 if q else .1), 1.95 + (0 if q else .25), -.16, -.12, 'GrabDunkel', faces='flrtb', **W)
    g.panel(r, 0, L, 0, 5.3, [] if lmlib.FLACH else B, 0, PU, ash=0, age=.5)
    for i in range(N + 1):
        pil(g, r, min(max(i * TF, .2), L - .2), .36, .07, 0, 2.95, hb=.2, hc=.22)
    # Balkendecke
    g.poly(HO, [(UH, 5.3, VN), (UH, 5.3, VS), (UA - .4, 5.3, VS), (UA - .4, 5.3, VN)], n=(0, -1, 0), ash=0, age=.8)
    if not lmlib.GROB:
        for i in range(N * 2 + 1):
            z = VN + i * TF / 2
            for q in (-1, 1):
                v = Wand([(UH + dk, z + .09), (UA - .4, z + .09)] if q > 0 else [(UA - .4, z - .09), (UH + dk, z - .09)])
                g.rect(v, 0, v.L, 5.02, 5.3, 0, HO, **W)
            g.poly(HO, [(UH + dk, 5.02, z - .09), (UA - .4, 5.02, z - .09), (UA - .4, 5.02, z + .09), (UH + dk, 5.02, z + .09)], n=(0, -1, 0), ash=0, age=.7)
        # Gitter und Balustraden zwischen den Säulen einzelner Grüfte
        for i in (1, 5, 6):
            gitter(g, [(UH + .5, VN + i * TF + .35), (UH + .5, VN + (i + 1) * TF - .35)], 0, .85, 'Eisen')
        for i in (3, 4):
            v = Wand([(UH + .72, VN + i * TF + .3), (UH + .72, VN + (i + 1) * TF - .3)])
            g.box(v, 0, v.L, .02, .16, -.12, .12, SA, faces='flrt', **W)
            g.box(v, 0, v.L, .72, .86, -.14, .14, SA, faces='flrtb', **W)
            for j in range(9):
                p = v.xz((j + .5) * v.L / 9, 0)
                g.lathe(SA, p, [(.07, .16), (.05, .22), (.085, .36), (.05, .56), (.07, .72)], 7, **W)
    # Außenwand mit Pilastern und Wandgräbern
    a = Wand([(UA, VS), (UA, VN)])
    sockel_ = [(.10, -2.0), (.10, .05), (.06, .12), (0, .14)]
    g.sweep(QU, [(0, 0), (L, 0)], sockel_, w=a, ash=1, age=.55, uvy=True)
    g.panel(a, 0, L, .1, 4.65, [], 0, PU, ash=0, age=.5)
    for i in range(N + 1):
        pil(g, a, min(max(i * TF, .3), L - .3), .52, .13, .14, 4.60)
    gebaelk(g, a, 0, L, 4.58, H(25.35), .40)
    for i in range(N):
        s, y = (i + .5) * TF, -.05
        art = (2, 5, 4, 1, 3, 1, 2, 1, 4)[i]
        if art == 1:
            aedikula(g, a, s, y, 1.45, 3.4 if i != 7 else 4.0)
        elif art == 2:
            bogengruft(g, a, s, y + .15)
        elif art == 3:
            wandkreuz(g, a, s, y)
        elif art == 4:
            tafel(g, a, s, 1.5, 1.05, .85)
        elif art == 5:
            tafel(g, a, s, 1.7, .5, .8, platte=SA)
        if art in (1, 2, 3):
            for q in ((s - 1.2, .02), (s - 1.2, 2.5), (s + 1.2, 2.5), (s + 1.2, .02)),:
                P = [a.xz(*p) for p in q]
                gitter(g, P, -.12, .72)
                g.sweep(SA, P, [(-.09, -.6), (-.09, -.06), (.09, -.06), (.09, -.6)], ash=0, age=.6)
            if not lmlib.GROB:
                p = [a.xz(s - .5, 1.15 if art != 1 else .6), a.xz(s + .5, 1.15 if art != 1 else .6), a.xz(s + .5, 2.3), a.xz(s - .5, 2.3)]
                g.poly(SA, [(x, .06, z) for x, z in p], n=(0, 1, 0), ash=0, age=.6)
                g.sweep(SA, p, [(0, -.3), (0, .06)], closed=True, ash=0, age=.6)
    # Pultdach
    g.dach(BL, [(UH - .42, H(24.95), VN), (UH - .42, H(24.95), VS), (UA + .40, H(25.55), VS), (UA + .40, H(25.55), VN)], ash=1, age=.35)
    q = Wand([(UA + .40, VS), (UA + .40, VN)])
    g.rect(q, 0, L, H(25.33), H(25.55), 0, BL, ash=0, age=.4)
    if not lmlib.GROB:
        g.kol([(UA - .4, VS), (UA + .1, VS), (UA + .1, VN), (UA - .4, VN)], -2, H(25.4))
        g.boden([(UH, VN), (UH, VS), (UA - .4, VS), (UA - .4, VN)], 0)
        V = [(UH - 1.7, -.93, VN), (UH - 1.7, -.93, VS), (UH, 0, VS), (UH, 0, VN)]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]
        for i in range(1, N):
            g.kol(quadrat(UH + dk / 2, VN + i * TF, .3, .3), 0, 3.2)
        g.kol([(UH, VS), (UH + dk, VS), (UH + dk, VN), (UH, VN)], 3.3, H(25))


# ---------------------------------------------------------------- Kopfpavillon
KU0, KU1, KM0, KM1 = 20.9, 37.5, 24.4, 34.0                   # Flügel und vorspringender Mittelbau
KZ0, KZ1, KZV = -37.3, -32.6, -39.8


def bogenwand(g, w, achsen, br, KY=3.45, dk=.5, innen=True, mat=SA):
    """Pavillonwand mit Bögen zwischen Pilastern auf hohen Postamenten"""
    ops = [Op(a, br, 0, KY, 'arch', n=18) for a in achsen]
    for o in ops:
        bogenrahmen(g, w, o, br=.24, p=.08)
        laibung(g, w, o, dk)
        for q in (o.a, o.b):                                 # Kämpfer
            e = 1 if q == o.b else -1
            g.box(w, min(q, q + e * .34), max(q, q + e * .34), KY - .20, KY, -.02, .09, SA, faces='flrtb', **W)
    g.panel(w, 0, w.L, 0, 5.1, ops, 0, mat, **F)
    if innen:
        a, b = w.p[1] - np.array(w.n[0]) * dk, w.p[0] - np.array(w.n[0]) * dk
        v = Wand([tuple(a), tuple(b)])
        g.panel(v, 0, v.L, 0, 5.1, [Op(w.L - o.c, br, 0, KY, 'arch', n=18) for o in ops][::-1], 0, PU, ash=0, age=.6)
    return ops


def postament(g, w, s, wd=.62, p=.16):
    g.box(w, s - wd / 2, s + wd / 2, .0, 1.12, -.02, p, SA, faces='flr', ash=1, age=.45)
    g.sweep(SA, [(s - wd / 2, 0), (s - wd / 2, p), (s + wd / 2, p), (s + wd / 2, 0)], [(.06, 0), (.06, .18), (0, .24)], w=w, **W)
    g.sweep(SA, [(s - wd / 2, 0), (s - wd / 2, p), (s + wd / 2, p), (s + wd / 2, 0)], [(0, 1.05), (.07, 1.12), (.07, 1.22), (-.2, 1.24)], w=w, **W)


def kopfbau(g):
    ring = [(KU0, KZ1), (KU1, KZ1), (KU1, KZ0), (KM1, KZ0), (KM1, KZV), (KM0, KZV), (KM0, KZ0), (KU0, KZ0)]      # Umriss, Normale nach außen
    # Sockelgeschoss aus Bossenquadern zur Straße hin sichtbar
    g.sweep(QU, ring, [(.22, -3.6), (.22, -2.05), (.12, -1.95), (.06, -1.9), (.06, -.28), (.16, -.22), (.16, -.04), (0, 0)], closed=True, ash=1, age=.62, uvy=True)
    w = Wand([(KM0, KZ0), (KU0, KZ0)])
    bogenwand(g, w, [w.L / 2], 2.15)
    w1 = w
    w = Wand([(KU1, KZ0), (KM1, KZ0)])
    bogenwand(g, w, [w.L / 2], 2.15)
    w2 = w
    w = Wand([(KU0, KZ1), (KM0, KZ1)])
    bogenwand(g, w, [w.L / 2], 2.15)
    w3 = w
    w = Wand([(UA, KZ1), (KU1, KZ1)])
    bogenwand(g, w, [w.L * .27, w.L * .73], 2.25)
    w4 = w
    for w, S in ((w1, (.35, w1.L - .35)), (w2, (.35, w2.L - .35)), (w3, (.35, w3.L - .35)), (w4, (.35, w4.L / 2, w4.L - .35))):
        for s in S:
            postament(g, w, s)
            pil(g, w, s, .46, .12, 1.24, 5.1)
    for P in ([(KU0, KZ0), (KU0, KZ1)], [(KU1, KZ1), (KU1, KZ0)]):
        w = Wand(P)
        o = Op(w.L / 2, 2.3, 1.24, 3.5, 'arch', n=14)
        feld(g, w, o, .12, PU, ash=0, age=.5)
        bogenrahmen(g, w, o, br=.2, p=.05, schluss=False)
        g.panel(w, 0, w.L, 0, 5.1, [] if lmlib.FLACH else [o], 0, SA, **F)
        for s in (.35, w.L - .35):
            postament(g, w, s)
            pil(g, w, s, .46, .12, 1.24, 5.1)
    # Mittelbau: Seiten mit vergitterter Öffnung, Front mit Säulenpaaren und Figur
    for P in ([(KM0, KZV), (KM0, KZ0)], [(KM1, KZ0), (KM1, KZV)]):
        w = Wand(P)
        o = Op(w.L / 2, 1.0, .25, 3.0)
        g.fenster(w, o, dep=.3, mat=SA, glas='Dunkel', holz=None, **W)
        g.panel(w, 0, w.L, 0, 5.1, [o], 0, SA, **F)
        for s in (.3, w.L - .3):
            postament(g, w, s, .5)
            pil(g, w, s, .40, .12, 1.24, 5.1)
        if not lmlib.GROB:
            for x in np.linspace(o.a + .12, o.b - .12, 6):
                g.tube('Eisen', [punkt(w, x, o.y0, -.1), punkt(w, x, o.y1, -.1)], .014, 4, **W)
    w = Wand([(KM1, KZV), (KM0, KZV)])
    m = w.L / 2
    tief = .75
    T = Op(m, 5.2, 0, 5.1)                                   # Rücksprung hinter den Säulen
    g.panel(w, 0, w.L, 0, 5.1, [T], 0, SA, **F)
    r = Wand([w.xz(T.a, -tief), w.xz(T.b, -tief)])
    o = Op(r.L / 2, 1.7, .9, 3.6, 'arch', n=16)
    feld(g, r, o, .22, SA, ash=0, age=.5)
    bogenrahmen(g, r, o, br=.2, p=.05)
    g.panel(r, 0, r.L, 0, 5.1, [] if lmlib.FLACH else [o], 0, SA, **F)
    for s, e in ((T.a, -1), (T.b, 1)):
        v = Wand([w.xz(s, 0), w.xz(s, -tief)] if e < 0 else [w.xz(s, -tief), w.xz(s, 0)])
        g.rect(v, 0, v.L, 0, 5.1, 0, SA, **F)
    g.poly(SA, [punkt(w, T.a, 0, 0), punkt(w, T.b, 0, 0), punkt(w, T.b, 0, -tief), punkt(w, T.a, 0, -tief)], n=(0, 1, 0), **W)
    g.poly(SA, [punkt(w, T.a, 5.1, 0), punkt(w, T.b, 5.1, 0), punkt(w, T.b, 5.1, -tief), punkt(w, T.a, 5.1, -tief)], n=(0, -1, 0), ash=0, age=.6)
    for s in (m - 2.18, m - 1.42, m + 1.42, m + 2.18):
        ionisch(g, *w.xz(s, -.28), .30, 5.1, .25, dreh=90)
        g.box(w, s - .37, s + .37, 0, .30, -.62, .06, SA, faces='flrt', **W)
    for s in (.35, m - 3.1, m + 3.1, w.L - .35):
        postament(g, w, s)
        pil(g, w, s, .46, .12, 1.24, 5.1)
    for s in (1.05, w.L - 1.05):                             # Felder zwischen den Eckpilastern
        o = Op(s, .62, 1.5, 4.4)
        g.sweep(SA, o.contour() + [(o.a, o.y0)], [(.08, 0), (.05, .05), (0, .02), (0, 0)], w=w, plane='v', **W)
    # Postament mit der Figur vor der Mitte
    b = .56
    P = [(m - b, 0), (m - b, 1.0), (m + b, 1.0), (m + b, 0)]
    g.sweep(QU, P, [(.10, -3.6), (.10, -2.05), (0, -1.95), (0, -.3), (.08, -.22), (.08, -.02), (-.2, 0)], w=w, ash=1, age=.62, uvy=True)
    g.box(w, m - .42, m + .42, 0, .28, .06, .92, SA, faces='flrt', **W)
    if not lmlib.GROB:
        g.fig('engel', w.xz(m, .5)[0], .28, w.xz(m, .5)[1], 0.0, 2.25, SA)
    # Gebälk, Attika, Dach
    gebaelkzug(g, [(UA + .4, KZ1)] + ring[1:] + [ring[0], (UH - .42, KZ1)], 5.05, H(25.85), .45)
    w = Wand([(KU0, KZ1), (KU1, KZ1)])
    g.rect(w, UH - .5 - KU0, UA + .5 - KU0, H(24.9), H(25.85), 0, SA, **F)
    g.sweep(SA, ring, [(-.06, H(25.83)), (-.06, H(26.42)), (.02, H(26.46)), (.02, H(26.58)), (-.45, H(26.62)), (-.45, H(25.7))], closed=True, ash=0, age=.55)
    g.poly(BL, [(x, H(25.80), z) for x, z in ring], n=(0, 1, 0), ash=0, age=.4)
    # Innenraum: Decke, Boden, Trennwände in der Flucht des Arkadengangs
    g.poly(PU, [(KU0, 4.98, KZ1), (KU1, 4.98, KZ1), (KU1, 4.98, KZ0), (KU0, 4.98, KZ0)], n=(0, -1, 0), ash=0, age=.75)
    g.poly('Platten', [(KU0, .0, KZ1), (KU1, .0, KZ1), (KU1, .0, KZ0), (KU0, .0, KZ0)], n=(0, 1, 0), ash=1, age=.55)
    v = Wand([(KM0 + .1, KZ0 + .02), (KM1 - .1, KZ0 + .02)])
    for c in (1.75, v.L / 2 + .1, v.L - 1.6):
        o = Op(c, 2.0, .3, 2.9, 'arch', n=14)
        bogenrahmen(g, v, o, br=.16, p=.05, schluss=False, fuss=True)
        aedikula(g, v, c, 0, 1.2, 2.7)
    g.rect(v, 0, v.L, 0, 5.0, 0, PU, ash=0, age=.6)
    for x in (KM0 + .1, UA - .3):
        for q in (-1, 1):
            t = Wand([(x + q * .2, KZ1), (x + q * .2, KZ0)] if q > 0 else [(x + q * .2, KZ0), (x + q * .2, KZ1)])
            o = Op(t.L / 2, 2.6, 0, 3.3, 'arch', n=16)
            bogenrahmen(g, t, o, br=.18, p=.05, schluss=False)
            if q > 0:
                laibung(g, t, o, .4, PU)
            g.panel(t, 0, t.L, 0, 5.0, [o], 0, PU, ash=0, age=.6)
    # Stufen vom Hof und nach außen
    for w, s, b in ((w3, w3.L / 2, 1.5), (w4, w4.L * .27, 1.35), (w4, w4.L * .73, 1.35)):
        for k in range(6 if w is w3 else 3):
            g.box(w, s - b, s + b, -.155 * (k + 1) - (1.5 if k in (2, 5) else 0), -.155 * k, (.34 * k if k else -.05), .34 * (k + 1), 'StufenAnnen', faces='flrt', ash=0, age=.55)
    if not lmlib.GROB:
        g.boden([(KU0, KZ0), (KU0, KZ1), (KU1, KZ1), (KU1, KZ0)], 0)
        g.kol([(KM0, KZ0 + .1), (KM1, KZ0 + .1), (KM1, KZV), (KM0, KZV)], -3.6, H(26.5))
        g.kol([(KU0, KZ1), (KU0 + .4, KZ1), (KU0 + .4, KZ0), (KU0, KZ0)], -3.6, H(26.5))
        g.kol([(KU1 - .4, KZ1), (KU1, KZ1), (KU1, KZ0), (KU1 - .4, KZ0)], -3.6, H(26.5))
        for a, b, z in ((KU0, 21.55, KZ1 - .5), (23.75, KM0 + .1, KZ1 - .5), (KU0, 21.55, KZ0), (23.75, KM0, KZ0), (KM1, 34.65, KZ0), (36.85, KU1, KZ0), (UA, 30.9, KZ1 - .5), (33.15, 34.35, KZ1 - .5), (36.6, KU1, KZ1 - .5)):
            g.kol([(a, z + .5), (b, z + .5), (b, z), (a, z)], 0, 3.4)
        g.kol([(KU0, KZ1), (KU1, KZ1), (KU1, KZ0), (KU0, KZ0)], 4.9, H(26.5))


# ---------------------------------------------------------------- Hallenflügel
HX0, HX1, HZ = 4.05, 47.3, 5.9
HT, HF, HW = H(26.0), H(28.0), 43.2                           # Traufe, First, Beginn des Walms
PC, PB = 18.6, 1.55                                           # Durchgang: Achse, halbe Breite
BY = -.60                                                     # Wandfuß im Durchgang
BN, BS = -.32, -.03                                           # Pflaster am Nord- und Südende, der Hof liegt tiefer als der Friedhof


def halle(g):
    sued = Wand([(HX0, HZ), (HX1, HZ)])
    nord = Wand([(HX1, -HZ), (HX0, -HZ)])
    u, n = (lambda x: x - HX0), (lambda x: HX1 - x)
    sock = [(.12, -1.6), (.12, .28), (.06, .36), (0, .38)]
    # --- Südseite: vier Fensterachsen, Portikus, Pilasterwand
    D = Op(u(PC), 2 * PB, BY, 3.35, 'arch', n=20)
    ops = [D]
    for x in (5.35, 7.35, 9.35, 11.35):
        o = Op(u(x), .98, .75, 3.75)
        g.fenster(sued, o, dep=.22, mat=PU, glas='GlasKirche', holz='RahmenAnnen', cols=2, rows=4, bar=.05, rahmen=.07, **W)
        ops.append(o)
        q = Op(u(x), .82, 4.72, 5.50)
        g.fenster(sued, q, dep=.18, mat=PU, glas='GlasKirche', holz='RahmenAnnen', cols=2, rows=2, bar=.04, rahmen=.06, **W)
        ops.append(q)
        for e in (-1, 1):                                    # Quaderrahmen aus wechselnd breiten Steinen
            for k in range(9):
                b = .30 if k % 2 else .18
                a = o.a - b if e < 0 else o.b
                g.box(sued, a, a + b, .75 + k * .335, .75 + (k + 1) * .335 - .02, 0, .05, SA, faces='flrt', **W)
        g.box(sued, o.a - .30, o.b + .30, 3.75, 4.02, 0, .07, SA, faces='flrtb', **W)
        g.box(sued, o.a - .25, o.b + .25, .62, .75, 0, .10, SA, faces='flrtb', **W)
        g.sweep(SA, q.contour() + [(q.a, q.y0)], [(.13, 0), (.13, .05), (0, .05), (0, 0)], w=sued, plane='v', **W)
        if not lmlib.GROB:
            gr, g.grp = g.grp, 'nah'
            for t in np.linspace(o.a + .1, o.b - .1, 6):
                g.tube('Eisen', [punkt(sued, t, .76, -.05), punkt(sued, t, 3.74, -.05)], .013, 4, **W)
            for y in (1.35, 2.0, 2.65, 3.3):
                g.box(sued, o.a, o.b, y - .015, y + .015, -.065, -.045, 'Eisen', faces='ftb', **W)
            g.grp = gr
    bogenrahmen(g, sued, D, br=.24, p=.08)
    blind = [Op(u(PC + e * 3.42), 1.9, .38, 3.2, 'arch', n=14) for e in (-1, 1)]
    for o in blind:
        feld(g, sued, o, .20, PU, ash=0, age=.5)
        bogenrahmen(g, sued, o, br=.2, p=.06, schluss=False)
    aedikula(g, sued, blind[1].c, .1, 1.3, 3.0, d=-.2)
    g.panel(sued, 0, u(24.4), .3, 5.9, ops + ([] if lmlib.FLACH else blind), 0, PU, ash=0, age=.45)
    g.panel(sued, u(24.4), sued.L, .3, 5.9, [], 0, PU, ash=0, age=.45)
    for a, b in ((0, u(PC - PB)), (u(PC + PB), sued.L)):
        g.sweep(QU, [(a, 0), (b, 0)], sock, w=sued, ash=1, age=.55, uvy=True, caps=True)
    for x in np.linspace(25.0, 46.9, 10):
        pil(g, sued, u(x), .50, .14, .38, 5.62)
    for i, x in enumerate(np.linspace(25.0, 46.9, 10)[:-1]):
        if i in (0, 1, 3):
            aedikula(g, sued, u(x + 1.22), -.1, 1.4, 3.6 if i != 1 else 4.2)
    pil(g, sued, .32, .50, .14, .38, 5.62)
    gebaelk(g, sued, -.0, u(13.3), 5.58, HT, .46, offen='l')
    gebaelkzug(g, [(24.2, HZ), (HX1, HZ), (HX1, -HZ), (UA + .4, -HZ)], 5.58, HT, .46)
    # Portikus: vier Säulenpaare unter eigenen Gebälkstücken mit Attikablöcken
    vor = 1.0
    gebaelk(g, sued, u(13.3), u(24.2), 5.58, HT, .46, zahn=False)
    for x in (PC - 5.12, PC - 1.98 - .12, PC + 1.98 + .12, PC + 5.12 - .1):
        s = u(x)
        g.box(sued, s - .74, s + .74, -.9, .55, 0, vor + .12, SA, faces='flrt', ash=1, age=.5)
        for q in (-.36, .36):
            ionisch(g, *sued.xz(s + q, vor - .28), .55, 5.62, .255, dreh=90)
            pil(g, sued, s + q, .44, .10, .55, 5.62)
        P = [(s - .70, 0), (s - .70, vor - .02), (s + .70, vor - .02), (s + .70, 0)]
        h = HT - 5.62
        g.sweep(SA, P, [(-.5, 5.62), (0, 5.62), (0, 5.62 + h * .2), (.05, 5.62 + h * .24), (.05, 5.62 + h * .3), (0, 5.62 + h * .32), (0, 5.62 + h * .66), (.10, 5.62 + h * .72), (.24, 5.62 + h * .82), (.24, 5.62 + h * .92), (.32, HT), (-.5, HT + .03)], w=sued, ash=0, age=.5)
        g.box(sued, s - .62, s + .62, HT, HT + 1.05, -.45, vor - .12, SA, faces='flr', ash=1, age=.5)
        g.box(sued, s - .72, s + .72, HT + 1.05, HT + 1.20, -.50, vor - .02, SA, faces='flrtb', **W)
        a, b = sued.xz(s - .62, -.45), sued.xz(s + .62, -.45)
        g.rect(Wand([b, a]), 0, 1.24, HT - .3, HT + 1.05, 0, SA, **F)
    # --- Nordseite: Pilasterwand, übergiebelter Durchgang
    DN = Op(n(PC), 2 * PB, BY, 3.35, 'arch', n=20)
    bogenrahmen(g, nord, DN, br=.24, p=.08)
    bn = [Op(n(x), 1.9, .38, 3.2, 'arch', n=14) for x in (6.2, 9.0, 11.8)]
    for o in bn:
        feld(g, nord, o, .16, PU, ash=0, age=.5)
        bogenrahmen(g, nord, o, br=.2, p=.06, schluss=False)
    A = n(UA)
    B = n(UH)
    g.panel(nord, 0, A, .3, 5.9, [], 0, PU, ash=0, age=.45)
    g.panel(nord, B, nord.L, .3, 5.9, [DN] + ([] if lmlib.FLACH else bn), 0, PU, ash=0, age=.45)
    i_ = Op(n(27.3), 2.4, 0, 3.3, 'arch', n=16)               # Ende des Arkadengangs: Tür in die Halle
    g.fenster(nord, Op(i_.c, 1.7, 0, 2.75), dep=.25, mat=SA, glas='TuerHoffnung', holz='TuerHoffnung', cols=2, rows=2, bar=.08, rahmen=.10, **W)
    bogenrahmen(g, nord, i_, br=.2, p=.06, schluss=False, fuss=True)
    g.panel(nord, A, B, 0, 5.9, [Op(i_.c, 1.7, 0, 2.75)], 0, PU, ash=0, age=.5)
    for a, b in ((0, A), (B, n(PC + PB)), (n(PC - PB), nord.L)):
        g.sweep(QU, [(a, 0), (b, 0)], sock, w=nord, ash=1, age=.55, uvy=True, caps=True)
    for x in [4.38, 7.6, 10.4, 13.2] + list(np.linspace(30.6, 46.9, 8)):
        pil(g, nord, n(x), .50, .14, .38, 5.62)
    for i, x in enumerate(np.linspace(30.6, 46.9, 8)[:-1]):
        if i in (1, 2, 4, 5):
            (aedikula if i % 2 else bogengruft)(g, nord, n(x + 1.16), -.1, *((1.35, 3.5) if i % 2 else ()))
    for x in (PC - 2.75, PC - 2.05, PC + 2.05, PC + 2.75):
        postament(g, nord, n(x), .54)
        pil(g, nord, n(x), .42, .16, 1.24, 5.62)
    gebaelk(g, nord, B + .45, nord.L, 5.58, HT, .46, offen='r')
    a, b, m = n(PC + 3.15), n(PC - 3.15), n(PC)
    giebelwand(g, nord, [(a, HT), (m, HT + 1.07), (b, HT)], HT, d=.10, mat=PU, **W)
    giebelkante(g, nord, [(a - .30, HT + .02), (m, HT + 1.20), (b + .30, HT + .02)], .26, .46, .1, SA, age=.5)
    # --- Durchgang mit Tonne
    for e in (-1, 1):
        w = Wand([(PC + e * PB, -HZ), (PC + e * PB, HZ)] if e > 0 else [(PC + e * PB, HZ), (PC + e * PB, -HZ)])
        o = Op(w.L / 2, 2.0, .1, 2.5, 'arch', n=14)
        feld(g, w, o, .15, PU, ash=0, age=.6)
        bogenrahmen(g, w, o, br=.2, p=.05, schluss=False)
        g.panel(w, 0, w.L, -.9, 3.35, [] if lmlib.FLACH else [o], 0, PU, ash=0, age=.55)
        for s in (.45, 3.7, 8.1, w.L - .45):
            postament(g, w, s, .54, .12)
            pil(g, w, s, .44, .09, 1.24, 3.35)
    t = np.radians(np.linspace(0, 180, 15))
    for a0, a1 in zip(t[:-1], t[1:]):
        p = lambda a, z: (PC - PB * math.cos(a), 3.35 + PB * math.sin(a), z)
        q = [p(a0, -HZ), p(a1, -HZ), p(a1, HZ), p(a0, HZ)]
        am = (a0 + a1) / 2
        g.poly(PU, q, n=(math.cos(am), -math.sin(am), 0), ash=0, age=.6)
    g.poly('PflasterAnnen', [(PC - PB, BS, HZ + .1), (PC + PB, BS, HZ + .1), (PC + PB, BN, -HZ - .1), (PC - PB, BN, -HZ - .1)], n=(0, 1, 0), ash=1, age=.5)
    # --- Stirnseiten
    w = Wand([(HX0, -HZ), (HX0, HZ)])                         # Abbruchkante zum verlorenen Kuppelbau: schlichter Putzgiebel
    o = Op(w.L / 2 - 1.2, 1.1, 5.2, 6.3)
    g.fenster(w, o, dep=.15, mat='PutzGrauHell', glas='GlasKirche', holz='RahmenAnnen', cols=2, rows=2, bar=.05, rahmen=.07, **W)
    giebelwand(g, w, [(0, HT), (w.L / 2, HF), (w.L, HT)], -1.6, [o], 0, 'PutzGrauHell', ash=0, age=.5)
    w = Wand([(HX1, HZ), (HX1, -HZ)])
    g.panel(w, 0, w.L, .3, 5.9, [], 0, PU, ash=0, age=.45)
    g.sweep(QU, [(0, 0), (w.L, 0)], sock, w=w, ash=1, age=.55, uvy=True)
    for s in (.32, 3.2, w.L - 3.2, w.L - .32):
        pil(g, w, s, .50, .14, .38, 5.62)
    P = [(3.5, 0), (3.5, 1.0), (7.9, 1.0), (7.9, 0)]
    for a, b in zip(P[:-1], P[1:]):
        v = Wand([w.xz(*a), w.xz(*b)])
        g.rect(v, 0, v.L, -1.6, 4.6, 0, PU, ash=0, age=.45)
    g.sweep(SA, P, [(0, 4.2), (.06, 4.24), (.06, 4.4), (.22, 4.5), (.22, 4.62), (-.6, 4.7)], w=w, **W)
    g.dach(BL, [punkt(w, *q) for q in ((3.3, 4.66, 1.2), (8.1, 4.66, 1.2), (8.1, 5.0, 0), (3.3, 5.0, 0))], ash=0, age=.4)
    # --- Dach
    e = .46
    k = dict(ash=1, age=.35)
    A_, B_ = (HX0 - .2, HF, 0), (HW, HF, 0)
    y = HT + .03
    g.dach(BL, [(HX0 - .2, y, HZ + e), (HX1 + e, y, HZ + e), B_, A_], **k)
    g.dach(BL, [(HX1 + e, y, -HZ - e), (HX0 - .2, y, -HZ - e), A_, B_], **k)
    g.dach(BL, [(HX1 + e, y, HZ + e), (HX1 + e, y, -HZ - e), B_], **k)
    for q in (-1, 1):                                        # Quergiebel über dem Durchgang
        g.dach(BL, [(PC + q * 3.45, y - .02, -HZ - .46), (PC, HT + 1.22, -HZ - .46), (PC, HT + 1.22, -2.45), (PC + q * 3.45, y - .02, -HZ + .2)], **k)
    x0, x1 = 8.6, 11.0                                       # Lüftungsaufsatz auf dem First
    for w in seiten([(x0, .75), (x1, .75), (x1, -.75), (x0, -.75)]):
        g.rect(w, 0, w.L, HF - .4, HF + .25, 0, 'PutzGrauHell', **W)
        g.rect(w, 0, w.L, HF + .25, HF + .95, -.1, 'LadenBraun', **W)
        if not lmlib.GROB:
            for s in np.linspace(.05, w.L - .05, 4 if w.L > 2 else 2):
                g.box(w, s - .05, s + .05, HF + .2, HF + 1.0, -.1, .0, 'PutzGrauHell', faces='flr', **W)
    g.sweep(BL, [(x0, .75), (x1, .75), (x1, -.75), (x0, -.75)], [(-.1, HF + .93), (.22, HF + .97), (.22, HF + 1.05), (-.75, HF + 1.12)], closed=True, ash=0, age=.4)
    for a, b in (((HX0, HZ + e - .1), (13.2, HZ + e - .1)), ((24.3, HZ + e - .1), (HX1, HZ + e - .1))):
        rinne(g, a, b, HT)
    fallrohr(g, sued, .10, HT, -.1, .10, .5)
    if not lmlib.GROB:
        for a, b in ((HX0, PC - PB), (PC + PB, HX1)):
            g.kol([(a, HZ), (b, HZ), (b, -HZ), (a, -HZ)], -1.6, HT)
        g.kol([(PC - PB, HZ), (PC + PB, HZ), (PC + PB, -HZ), (PC - PB, -HZ)], 4.6, HT)
        g.kol([(HX0, 3), (HW, 3), (HW, -3), (HX0, -3)], HT, HT + 1.4)
        V = [(PC - PB, BN, -HZ - .1), (PC - PB, BS, HZ + .1), (PC + PB, BS, HZ + .1), (PC + PB, BN, -HZ - .1)]
        g.col += [V[0], V[1], V[2], V[0], V[2], V[3]]


def bau():
    g = Geo()
    gang(g)
    kopfbau(g)
    halle(g)
    return g


def umriss():
    g = Geo()
    k = dict(ash=0, age=.45)

    def koerper(P, y0, y1, mat, deckel=None):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **k)
        if deckel:
            g.poly(deckel, [(x, y1, z) for x, z in P], n=(0, 1, 0), ash=0, age=.35)
    w = Wand([(UH, VN), (UH, VS)])
    ops = [Op((i + .5) * TF, TF - .44, .0, 3.22, 'arch', n=4) for i in range(N)]
    g.panel(w, 0, w.L, 0, H(24.95), ops, 0, SA, **k)
    g.rect(w, 0, w.L, -2.2, 0, .8, 'StufenAnnen', **k)
    g.rect(Wand([(UA - .4, VN), (UA - .4, VS)]), 0, w.L, 0, 5.3, 0, PU, ash=0, age=.7)
    g.rect(Wand([(UA, VS), (UA, VN)]), 0, w.L, -2, H(25.5), 0, PU, **k)
    g.dach(BL, [(UH - .4, H(24.95), VN), (UH - .4, H(24.95), VS), (UA + .4, H(25.55), VS), (UA + .4, H(25.55), VN)], ash=0, age=.35)
    koerper([(KM0, KZ0), (KM1, KZ0), (KM1, KZV), (KM0, KZV)], -3.6, H(26.5), SA, BL)
    for a, b, A in ((KU0, KM0, (.5,)), (KM1, KU1, (.5,))):
        for P in ([(a, KZ1), (b, KZ1)], [(b, KZ0), (a, KZ0)]):
            v = Wand(P)
            g.panel(v, 0, v.L, -3.6, H(26.5), [Op(v.L / 2, 2.15, 0, 3.45, 'arch', n=5)], 0, SA, **k)
    g.rect(Wand([(KM0, KZ1), (KM1, KZ1)]), 0, KM1 - KM0, 0, H(26.5), 0, SA, **k)
    for P in ([(KU0, KZ0), (KU0, KZ1)], [(KU1, KZ1), (KU1, KZ0)]):
        v = Wand(P)
        g.rect(v, 0, v.L, -3.6, H(26.5), 0, SA, **k)
    g.poly(BL, [(KU0, H(26.4), KZ1), (KU1, H(26.4), KZ1), (KU1, H(26.4), KZ0), (KU0, H(26.4), KZ0)], n=(0, 1, 0), ash=0, age=.35)
    S = Wand([(HX0, HZ), (HX1, HZ)])
    Nn = Wand([(HX1, -HZ), (HX0, -HZ)])
    g.panel(S, 0, S.L, -1.6, HT, [Op(PC - HX0, 2 * PB, -1.6, 3.35, 'arch', n=5)], 0, PU, **k)
    g.panel(Nn, 0, S.L, -1.6, HT, [Op(HX1 - PC, 2 * PB, -1.6, 3.35, 'arch', n=5)], 0, PU, **k)
    for e in (-1, 1):
        v = Wand([(PC + e * PB, -HZ), (PC + e * PB, HZ)] if e > 0 else [(PC + e * PB, HZ), (PC + e * PB, -HZ)])
        g.rect(v, 0, v.L, -1.6, 3.9, 0, PU, ash=0, age=.7)
    v = Wand([(HX0, -HZ), (HX0, HZ)])
    giebelwand(g, v, [(0, HT), (HZ, HF), (2 * HZ, HT)], -1.6, mat='PutzGrauHell', **k)
    v = Wand([(HX1, HZ), (HX1, -HZ)])
    g.rect(v, 0, v.L, -1.6, HT, 0, PU, **k)
    for x in (5.35, 7.35, 9.35, 11.35):
        g.rect(S, x - HX0 - .49, x - HX0 + .49, .75, 3.75, .05, 'GlasKirche', ash=0, age=0)
    for x in np.linspace(25.0, 46.9, 10):
        g.rect(S, x - HX0 - .25, x - HX0 + .25, .3, 5.6, .12, SA, **k)
    for x in (13.48, 16.5, 20.7, 23.62):
        g.box(S, x - HX0 - .7, x - HX0 + .7, -1, HT + 1.1, 0, .95, SA, faces='flrt', **k)
    e, y = .46, HT
    A_, B_ = (HX0 - .2, HF, 0), (HW, HF, 0)
    for q in ([(HX0 - .2, y, HZ + e), (HX1 + e, y, HZ + e), B_, A_], [(HX1 + e, y, -HZ - e), (HX0 - .2, y, -HZ - e), A_, B_], [(HX1 + e, y, HZ + e), (HX1 + e, y, -HZ - e), B_]):
        g.dach(BL, q, ash=0, age=.35)
    koerper([(8.6, .75), (11.0, .75), (11.0, -.75), (8.6, -.75)], HF - .4, HF + 1.0, 'LadenBraun', BL)
    return g
