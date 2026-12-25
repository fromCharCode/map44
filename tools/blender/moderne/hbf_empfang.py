"""Hauptbahnhof, Empfangsgebäude: Ostfront mit Triumphbogenportal, Flügeln und Uhrtürmen, Glaskuppel, Westfront zur Mittelhalle.

Belegt: Lage und Höhen der Ostfront (Ausgleich aus drei Fotos, auf 15 cm), Grundriss aus dem Stadtmodell, Kuppelteilung, Aufbau der Westfront
(ein Foto aus der Halle). Angenommen: Dachflächen hinter der Attika, Seitenwände in den Seitenhallen, Ausbau des Mittelschiffs.
"""
from hbflib import *
from stadtlib import konsolfries
from modlib import rahmenloch

INFO = info('hbf_empfang.glb', 95.0, -3.5, 'Empfangsgebäude Hauptbahnhof: Ostfront, Türme, Glaskuppel, Mittelschiff', ao_weite=6.0)
SP, SW, ST, WF = 125.4, 123.8, 125.36, 64.4          # Portalblock, Flügel, Türme, Westfront
PM = -3.44                                           # Portalachse
PB = (8.09, -14.93)                                  # Portalblock von Süden nach Norden
YB = 1.45
TB = 4.3                                             # Turmbreite
TV = (26.13 - TB / 2, -33.17 + TB / 2)               # Turmachsen
NV = (-13.4, 6.2)                                    # Mittelschiff
QN, QS = (111.85, 121.05), (110.35, 118.35)          # Durchgänge von den Portalen der Längsseiten, im Süden mittig im Feld
KU = (111.5, -3.6)                                   # Kuppelmitte
K = dict(age=.45, ash=1.0)
G_ = dict(age=.55, ash=0)


def ionisch(g, w, s, d, r, y0, y1):
    """Dreiviertelsäule mit attischer Basis und ionischem Kapitell"""
    a = dict(age=.4, ash=0)
    if lmlib.GROB:
        g.lathe('Stone', (s, d), [(r, y0), (r * .88, y1)], 8, 0, 180, w=w, **a)
        return
    g.box(w, s - r * 1.4, s + r * 1.4, y0, y0 + .12, 0, d + r * 1.4, 'Stone', faces='flrt', **a)
    pr = [(1.35, .12), (1.40, .18), (1.30, .25), (1.12, .28), (1.10, .34), (1.22, .38), (1.22, .43), (1.02, .48), (1.0, .56)]
    H = y1 - .46
    pr = [(p * r, y0 + q) for p, q in pr] + [(r * (1 - .13 * t ** 2), y0 + .56 + (H - y0 - .56) * t) for t in np.linspace(.15, 1, 7)] + [(r * .98, H), (r * .98, H + .05), (r * .87, H + .07), (r * 1.15, H + .22)]
    g.lathe('Stone', (s, d), pr, 20, 0, 180, w=w, **a)
    # Voluten: vorn zwei Schnecken mit Polster dazwischen, Deckplatte
    e = d + r * 1.02
    g.box(w, s - r * 1.05, s + r * 1.05, H + .16, H + .34, 0, e, 'Stone', faces='flrb', **a)
    for q in (-1, 1):
        g.scheibe(w, s + q * r * 1.08, H + .16, [(.17, e - .22), (.17, e + .05), (.135, e + .06), (.125, e + .02), (.085, e + .02), (.075, e + .05), (.035, e + .05), (0, e + .07)], 16, 'Stone', **a)
    g.box(w, s - r * 1.32, s + r * 1.32, H + .34, y1, 0, e + .08, 'Stone', faces='flrtb', **a)


GEBAELK = [(0, 12.95), (.05, 12.97), (.05, 13.25), (.09, 13.28), (.09, 13.62), (.16, 13.70), (.18, 13.80), (.05, 13.86), (.05, 15.05), (.12, 15.12), (.18, 15.25), (.45, 15.36), (.50, 15.40), (.50, 15.62), (.58, 15.72), (.68, 15.95), (.70, 16.12), (.10, 16.27), (-1.3, 16.40)]
SOCKELG = [(0, 5.60), (.05, 5.64), (.12, 5.74), (.22, 5.80), (.22, 5.92), (.18, 5.98), (0, 6.04)]
KRANZ = [(0, 16.90), (.10, 16.95), (.10, 17.12), (.18, 17.20), (.30, 17.28), (.34, 17.34), (.95, 17.44), (1.02, 17.50), (1.02, 17.76), (1.12, 17.86), (1.24, 18.10), (1.24, 18.28), (0, 18.45)]


def fluegel(g, w, cs):
    """Flügel zwischen Turm und Portalblock: drei Rundbogenfenster, ionische Säulen dazwischen, Gebälk"""
    L = w.L
    ops = [Op(c, 2.6, 6.70, 10.94, 'arch') for c in cs]
    g.panel(w, 0, L, 6.0, 12.95, ops, mat='Stone', **K)
    for o in ops:
        g.fenster(w, o, .42, frame=[(.42, 0), (.42, .06), (.30, .10), (.28, .06), (.10, .06), (.06, .10), (0, .06)], cols=1, rows=1, glas='GlasHaus', holz='HRahmen', bar=.05, rahmen=.07, **G_)
        if lmlib.FLACH:
            continue
        g.box(w, o.a, o.b, 10.86, 10.98, -.40, -.30, 'HRahmen', faces='ftb', **N0)
        for q in (-1, 1):
            x = o.c + q * (1.3 + .22)
            g.box(w, x - .26, x + .26, 10.72, 10.96, 0, .15, 'Stone', **G_)
        g.box(w, o.a - .45, o.b + .45, 6.50, 6.70, 0, .18, 'Stone', **G_)
    # Sockelgeschoss: ein quadratisches Fenster je Achse
    u = [Op(c, 1.75, 2.85, 4.40) for c in cs]
    g.panel(w, 0, L, YB - .8, 6.0, u, mat='Stone', **K)
    for o in u:
        g.fenster(w, o, .35, frame=[(.14, 0), (.14, .04), (0, .04)], cols=2, rows=1, glas='GlasHaus', holz='HRahmen', bar=.05, rahmen=.07, **G_)
    g.sweep('Stone', [(0, 0), (L, 0)], SOCKELG, w=w, **G_)
    if not lmlib.GROB:
        g.sweep('Stone', [(0, 0), (L, 0)], [(.16, YB - .8), (.16, YB + .75), (.10, YB + .82), (0, YB + .86)], w=w, age=.7, ash=1.0)
    m = [(cs[0] + cs[1]) / 2, (cs[1] + cs[2]) / 2]
    r = .34
    for s in m:
        g.box(w, s - .55, s + .55, 6.0, 6.70, 0, .72, 'Stone', faces='flrt', **G_)
        ionisch(g, w, s, .22, r, 6.70, 12.95)
    # Wandpfeiler an den Enden
    for s in (.42, L - .42):
        g.box(w, max(0, s - .42), min(L, s + .42), 6.0, 12.5, 0, .22, 'Stone', faces='flr', **K)
        g.box(w, max(0, s - .50), min(L, s + .50), 12.5, 12.95, 0, .34, 'Stone', faces='flrb', **G_)
    # Gebälk läuft über den Säulen vor
    g.sweep('Stone', [(0, .50), (L, .50)], GEBAELK, w=w, **G_)
    g.box(w, 0, L, 12.93, 12.95, 0, .50, 'Stone', faces='b', **G_)
    if not lmlib.GROB:
        konsolfries(g, w, .1, L - .1, 15.10, 15.36, .40, step=.55, br=.22, d=.55, alt=.6)
    # Attikawand dahinter mit Deckplatte
    g.rect(w, 0, L, 16.3, 18.80, -.85, 'Stone', **K)
    g.sweep('Stone', [(0, -.85), (L, -.85)], [(0, 18.75), (.10, 18.80), (.12, 19.00), (0, 19.05), (-.5, 19.06)], w=w, **G_)


def portalblock(g):
    """Triumphbogen der Ostfront"""
    w = Wand([(SP, PB[0]), (SP, PB[1])])
    L, c = w.L, PB[0] - PM
    ys, ri, ro = 11.50, 5.13, 5.90
    RA, rise, hb = 11.05, 2.5, 6.9
    ya = 18.28 + rise - RA                                                # Mitte des Gesimsbogens
    top = lambda s: np.where(np.abs(s - c) < hb, ya + np.sqrt(np.maximum(0, RA ** 2 - (s - c) ** 2)), 18.28)
    n = 10 if lmlib.FLACH else 16 if lmlib.GROB else 40
    # Wandfläche um den Bogen
    s = c - ro * np.cos(np.linspace(0, math.pi, n + 1))
    hi = ys + np.sqrt(np.maximum(0, ro * ro - (s - c) ** 2))
    g.between(w, s, hi, top(s) - .4, 0, 'Stone', **K)
    for p, q in ((0, c - hb), (c - hb, c - ro), (c + ro, c + hb), (c + hb, L)):
        t = np.linspace(p, q, 2)
        g.between(w, t, np.full(2, 6.0), top(np.clip(t, p + 1e-6, q - 1e-6)) - .4, 0, 'Stone', **K)
    g.rect(w, c - ro, c + ro, 6.0, 7.30, 0, 'Stone', **K)
    if lmlib.FLACH:
        s = c - ri * np.cos(np.linspace(0, math.pi, 9))
        ferngals(g, w, s, np.full_like(s, 7.3), ys + np.sqrt(np.maximum(0, ri * ri - (s - c) ** 2)), .10, 3)
        g.rect(w, c - 5.2, c + 5.2, YB, 5.3, .08, 'MGlasHalle', age=0, ash=.8)
        g.rect(w, 0, L, YB - .8, 6.0, 0, 'Stone', **K)
    else:
        # Laibung: glatter Bogenstein, dann Kehle in die Tiefe
        P = [(c - ro, 7.30)] + bogenlinie(c, ys, ro, 180, 0, n) + [(c + ro, 7.30)]
        g.sweep('Stone', P, [(.42, 0), (.42, .07), (.04, .07), (0, .03), (0, -.45), (-.10, -.62), (-.30, -.90), (-.55, -1.12), (-.62, -1.15), (-.62, -1.35), (-.77, -1.40), (-.77, -1.75)], w=w, plane='v', age=.4, ash=1.0)
        g.sweep('Stone', [(c - ro, 0), (c + ro, 0)], [(0, 7.0), (.12, 7.05), (.12, 7.25), (0, 7.32), (-1.75, 7.36)], w=w, **G_)
        bogenfenster(g, w, c, ys, ri, 7.34, -1.70, 3)
        # umlaufendes Architravband: waagerecht von den Ecken, dann als Bogen über das Portal
        rb = 7.62
        e = math.degrees(math.asin((15.45 - ys) / rb))
        P = [(-.02, 15.45)] + bogenlinie(c, ys, rb, 180 - e, e, 12 if lmlib.GROB else 26) + [(L + .02, 15.45)]
        g.sweep('Stone', P, [(.46, 0), (.40, .20), (.30, .20), (.26, .14), (.18, .08), (.16, .05), (0, .05), (0, 0)], w=w, plane='v', **G_)
    # Kranzgesims: seitlich gerade mit Kröpfung um die Ecken, in der Mitte als Bogen
    for p, q in ((0, c - hb), (c + hb, L)):
        g.sweep('Stone', [(p, 0), (q, 0)], KRANZ, w=w, caps=True, **G_)
    for sx in (0, L):
        ww = Wand([(SP - 6, PB[0]), (SP, PB[0])]) if sx == 0 else Wand([(SP, PB[1]), (SP - 6, PB[1])])
        g.sweep('Stone', [(0, 0), (6, 0)], KRANZ, w=ww, caps=True, **G_)
        # Eckstück
        x0, x1 = SP, SP + 1.24
        z0, z1 = (PB[0], PB[0] + 1.24) if sx == 0 else (PB[1] - 1.24, PB[1])
        quader(g, 'Stone', x0, x1, z0, z1, 17.50, 18.30, unten=True)
    e = math.degrees(math.acos(hb / RA))
    arc = bogenlinie(c, ya, RA, 180 - e, e, 10 if lmlib.GROB else 22)
    g.sweep('Stone', arc, [(.17, 0)] + [(y - 18.28, a) for a, y in KRANZ[::-1][1:]], w=w, plane='v', caps=True, **G_)
    if not lmlib.GROB:
        konsolfries(g, w, .3, c - hb - .2, 17.12, 17.44, .82, step=1.02, br=.34, alt=.6)
        konsolfries(g, w, c + hb + .2, L - .3, 17.12, 17.44, .82, step=1.02, br=.34, alt=.6)
        for i in range(13):
            q = math.radians(e + (180 - 2 * e) * (i + .5) / 13)
            a, b = [(c + r * math.cos(q), ya + r * math.sin(q)) for r in (RA - 1.16, RA - .86)]
            stab(g, w, a, b, .34, .86, 'Stone', tief=.84, age=.6)
    # Brüstung über dem Bogen: gelochtes Band mit runden Scheiben zwischen Sockel und Eckblöcken
    r0, r1 = RA + .10, RA + 1.35
    a0 = math.degrees(math.acos(7.7 / (RA + .7)))
    a1 = math.degrees(math.acos(2.3 / (RA + .7)))
    for lo, hi_ in ((180 - a0, 180 - a1), (a1, a0)):
        reif(g, w, c, ya, r0, r1, lo, hi_, -.45, .30, 14, 'Stone', **G_)
        if lmlib.GROB:
            continue
        reif(g, w, c, ya, r1 - .22, r1 + .06, lo, hi_, -.50, .42, 14, 'Stone', **G_)
        for i in range(5):
            q = math.radians(lo + (hi_ - lo) * (i + .5) / 5)
            x, y = c + (RA + .62) * math.cos(q), ya + (RA + .62) * math.sin(q)
            g.scheibe(w, x, y, [(.42, .30), (.42, .36), (.33, .37), (.31, .32), (0, .32)], 16, 'Stone', age=.25, ash=0)
    for q in (-1, 1):
        a, b = sorted((c + q * 7.7, c + q * 11.0))
        g.sweep('Stone', [(a, -2.0), (a, .35), (b, .35), (b, -2.0)], [(.10, 18.40), (.10, 18.62), (0, 18.68), (0, 19.75), (.10, 19.82), (.16, 19.98), (.16, 20.10), (0, 20.16)], w=w, closed=True, **G_)
        g.poly('Stone', [(x, 20.15, z) for x, z in (w.xz(a, .35), w.xz(b, .35), w.xz(b, -2.0), w.xz(a, -2.0))], n=(0, 1, 0), **G_)
    # Sockel der Figurengruppe
    a, b = c - 2.35, c + 2.35
    g.sweep('Stone', [(a, -1.7), (a, .55), (b, .55), (b, -1.7)], [(0, 20.5), (0, 22.45), (.10, 22.52), (.18, 22.66), (.18, 22.88), (0, 23.0)], w=w, closed=True, **G_)
    g.poly('Stone', [(x, 23.0, z) for x, z in (w.xz(a, .55), w.xz(b, .55), w.xz(b, -1.7), w.xz(a, -1.7))], n=(0, 1, 0), **G_)
    saxonia(g)
    # Erdgeschoss: verglaster Eingang unter dem Vordach
    if not lmlib.FLACH:
        o = Op(c, 10.4, YB, 5.30)
        g.panel(w, 0, L, YB - .8, 6.0, [o], mat='Stone', **K)
        g.sweep('Stone', o.contour(), [(.20, 0), (.20, .05), (0, .05), (0, -1.2)], w=w, plane='v', **G_)
        t = Wand([(SP - .9, PM + 5.2), (SP - .9, PM - 5.2)])
        tuerwand(g, t, YB, 5.30, 3, 8, (1, 3, 4, 6))
    g.sweep('Stone', [(0, 0), (L, 0)], SOCKELG, w=w, **G_)
    # Seitenwände des Blocks über den Flügeln
    for ww in (Wand([(102.0, PB[0]), (SP, PB[0])]), Wand([(SP, PB[1]), (102.0, PB[1])])):
        g.rect(ww, 0, ww.L, YB - .8, 17.0, 0, 'Stone', **K)
        g.sweep('Stone', [(0, 0), (ww.L, 0)], [(0, 15.4), (.05, 15.45), (.08, 15.62), (.20, 15.80), (.20, 15.88), (0, 15.92)], w=ww, **G_)
    # Rückseite der Brüstung
    wr = Wand([(SP - 1.7, PB[1]), (SP - 1.7, PB[0])])
    s = np.linspace(0, L, 25)
    g.between(wr, s, np.full_like(s, 18.0), np.where(np.abs(s - (L - c)) < 7.7, ya + np.sqrt(np.maximum(1, (RA + 1.3) ** 2 - (s - (L - c)) ** 2)), 18.3), 0, 'Stone', **G_)


def bogenfenster(g, w, c, ys, r, y0, d, seite):
    """große Bogenverglasung: feine Eisensprossen, zwei breite Zierstäbe, Randbogen"""
    hi = lambda s: ys + np.sqrt(np.maximum(0, r * r - (np.asarray(s, float) - c) ** 2))
    if lmlib.GROB:
        s = c - r * np.cos(np.linspace(0, math.pi, 13))
        ferngals(g, w, s, np.full_like(s, y0), hi(s), d, seite)
        for q in (-1, 1):
            g.box(w, c + q * 1.72 - .19, c + q * 1.72 + .19, y0, float(hi(c + 1.72)), d, d + .09, 'HGuss', faces='flr', **N0)
        return
    k = 14
    S = np.linspace(c - r, c + r, k + 1)
    Y = np.arange(y0, ys + r + .6, .80)
    # Scheiben zu je zwei mal zwei Feldern, die Sprossen liegen davor
    for a, b in zip(S[:-2:2], S[2::2]):
        for p, q in zip(Y[:-1:2], np.append(Y[2::2], Y[-1] + .8)):
            glasfeld(g, w, a, b, p, q, hi, d + .01, seite)
    for i, s in enumerate(S[1:-1]):
        g.box(w, s - .022, s + .022, y0, float(hi(s)), d, d + .05, 'HGuss', faces='flr', **N0)
    for y in Y[1:]:
        q = math.sqrt(max(0, r * r - max(0, y - ys) ** 2))
        if y < ys + r - .1:
            g.box(w, c - q, c + q, y - .022, y + .022, d, d + .045, 'HGuss', faces='ftb', **N0)
    for q in (-1, 1):
        s = c + q * 1.72
        g.box(w, s - .20, s + .20, y0, float(hi(s)), d - .02, d + .06, 'HGuss', faces='flr', **N0)
        vor, g.grp = g.grp, 'nah'
        for i in range(int((float(hi(s)) - y0) / .55)):
            y = y0 + .3 + .55 * i
            for a, b in (((s - .13, y), (s, y + .2)), ((s, y + .2), (s + .13, y)), ((s + .13, y), (s, y - .2)), ((s, y - .2), (s - .13, y))):
                stab(g, w, a, b, .03, d + .075, 'HGuss', 0)
        g.grp = vor
    g.sweep('HGuss', [(c - r, y0)] + bogenlinie(c, ys, r, 180, 0, 40) + [(c + r, y0)], [(0, .10), (-.12, .10), (-.12, 0)], w=w, plane='v', base=d, **N0)
    reif(g, w, c, ys, r - .62, r - .56, 180, 0, d, d + .05, 40, 'HGuss')


def saxonia(g):
    """Saxonia mit Stab zwischen Wissenschaft und Technik"""
    x, y = SP - .55, 23.0
    yaw = -math.pi / 2                                 # Blick nach Osten (+s)
    if not lmlib.GROB:
        quader(g, 'Stone', x - .7, x + .7, PM - 1.0, PM + 1.0, y, y + .55)
        quader(g, 'Stone', x - .5, x + .8, PM - 2.1, PM + 2.1, y, y + .22)
    g.fig('mo_saxonia', x, y + .55, PM, yaw, 5.0, 'HFigur')
    g.fig('mo_sitz_l', x + .15, y + .22, PM + 1.35, yaw + .25, 3.5, 'HFigur')
    g.fig('mo_sitz_r', x + .15, y + .22, PM - 1.35, yaw - .25, 3.5, 'HFigur')
    # Stab und Wappenvogel aus Kupfer, grün
    a, b = (x + .75, y + .9, PM + .45), (x + .45, y + 6.9, PM + 1.45)
    g.tube('HKupfer', [a, b], .045, 7, **N0)
    if lmlib.GROB:
        return
    g.lathe('HKupfer', (b[0], b[2]), [(.02, b[1] - .1), (.16, b[1]), (.10, b[1] + .12), (.20, b[1] + .30), (.12, b[1] + .52), (.02, b[1] + .62)], 9, **N0)
    for i in range(6):
        q = 2 * math.pi * i / 6
        g.tube('HKupfer', [(b[0], b[1] + .3, b[2]), (b[0] + .34 * math.sin(q) * .5, b[1] + .3 + .34 * math.cos(q), b[2] + .34 * math.sin(q))], [.06, .02], 5, **N0)


def turm(g, v):
    """Uhrturm: Schaft mit Blendfenster und Schlitzen, Umgang auf Konsolen, Uhrgeschoss, Zinnen, Fahnenstange"""
    h, m = TB / 2, ST - TB / 2
    W = lambda r: (Wand([(m - r, v + r), (m + r, v + r)]), Wand([(m + r, v + r), (m + r, v - r)]), Wand([(m + r, v - r), (m - r, v - r)]), Wand([(m - r, v - r), (m - r, v + r)]))
    R = lambda r: [(m - r, v + r), (m + r, v + r), (m + r, v - r), (m - r, v - r)]
    # Schaft: Ecken leicht vorgezogen, Mittelfeld eingetieft
    for i, w in enumerate(W(h)):
        front = i == 1
        ops = [Op(h + q * .30, .24, 16.55, 17.45) for q in (-1, 1)] if not lmlib.GROB else []
        g.panel(w, 0, TB, YB - .8, 18.5, ops, mat='Stone', **K)
        for o in ops:
            g.fenster(w, o, .30, glas='GlasHaus', holz=None, sill=False, **G_)
        if front and not lmlib.GROB:
            # Blendfenster mit Dreiecksgiebel
            o = Op(h, 1.25, 4.05, 5.75)
            g.sweep('Stone', o.contour(), [(.26, 0), (.26, .10), (.06, .10), (0, .02)], w=w, plane='v', **G_)
            g.box(w, h - .98, h + .98, 6.10, 6.26, 0, .26, 'Stone', **G_)
            P = [(h - 1.0, 6.30), (h, 6.86), (h + 1.0, 6.30)]
            g.sweep('Stone', P, [(.12, 0), (.12, .28), (0, .24), (0, 0)], w=w, plane='v', **G_)
            g.box(w, h - .98, h + .98, 3.70, 3.90, 0, .22, 'Stone', **G_)
            for q in (-1, 1):
                g.box(w, h + q * .82 - .10, h + q * .82 + .10, 3.9, 6.10, 0, .14, 'Stone', faces='flr', **G_)
    g.sweep('Stone', R(h), [(.14, YB - .8), (.14, YB + .8), (0, YB + .9)], closed=True, **G_)
    g.sweep('Stone', R(h), [(0, 5.60), (.05, 5.64), (.16, 5.80), (.16, 5.94), (0, 6.04)], closed=True, **G_)
    g.sweep('Stone', R(h), [(0, 14.9), (.08, 14.95), (.08, 15.15), (0, 15.22)], closed=True, **G_)
    # Kapitell des Schafts, Konsolen, Umgang mit geschlossener Brüstung
    g.sweep('Stone', R(h), [(0, 18.30), (.06, 18.35), (.06, 18.50), (.0, 18.55), (.0, 19.25), (.36, 19.45), (.38, 19.50), (.38, 19.62), (.44, 19.70), (.44, 19.82), (.32, 19.88), (.32, 21.05), (.42, 21.12), (.42, 21.28), (.30, 21.32), (.05, 21.32), (.05, 19.9), (-1, 19.9)], closed=True, **G_)
    if not lmlib.GROB:
        for w in W(h):
            for i in range(5):
                s = .35 + (TB - .7) * i / 4
                g.box(w, s - .17, s + .17, 18.75, 19.42, 0, .33, 'Stone', faces='flrb', c=.04, **G_)
        for w in W(h + .32):
            n = 5
            for i in range(n):
                a = .25 + (w.L - .5) * i / n
                g.box(w, a + .10, a + (w.L - .5) / n - .10, 20.1, 20.85, 0, .035, 'Stone', c=.02, **G_)
    # Uhrgeschoss
    r = 1.95
    for i, w in enumerate(W(r)):
        ops = [Op(r, .85, 21.55, 22.45)] if not lmlib.GROB else []
        g.panel(w, 0, 2 * r, 19.9, 26.6, ops, mat='Stone', **K)
        for o in ops:
            g.fenster(w, o, .35, glas='GlasHaus', holz='HRahmen', cols=1, rows=1, frame=[(.12, 0), (.12, .05), (0, .05)], **G_)
        if not lmlib.FLACH:
            zifferblatt(g, w, r, 24.15, .92, .06, 'HUhr', 'HZiffer', zeit=(1.5, 6.0))
        else:
            g.scheibe(w, r, 24.15, [(.95, .06), (0, .07)], 12, 'HUhr', **N0)
        for q in (.16, 2 * r - .16):
            if not lmlib.GROB:
                g.box(w, max(0, q - .20), min(2 * r, q + .20), 21.4, 26.3, 0, .05, 'Stone', faces='flr', **G_)
    # Zinnenkranz auf Konsolen
    g.sweep('Stone', R(r), [(0, 26.15), (.05, 26.2), (.05, 26.32), (0, 26.36), (0, 26.75), (.33, 26.95), (.33, 28.10), (.05, 28.10), (.05, 27.2), (-.8, 27.2)], closed=True, **G_)
    g.poly('Stone', [(x, 27.2, z) for x, z in R(r - .1)], n=(0, 1, 0), **G_)
    for w in W(r + .33):
        n = 5
        b = w.L / (2 * n - 1)
        for i in range(n):
            g.box(w, 2 * i * b, (2 * i + 1) * b, 28.08, 28.70, -.28, 0, 'Stone', faces='flrt', **G_)
            if not lmlib.GROB:
                wb = Wand([w.xz((2 * i + 1) * b, -.28), w.xz(2 * i * b, -.28)])
                g.rect(wb, 0, b, 28.08, 28.70, 0, 'Stone', **G_)
        if not lmlib.GROB:
            for i in range(6):
                s = .45 + (w.L - .9) * i / 5
                g.box(w, s - .13, s + .13, 26.55, 26.93, -.33, -.05, 'Stone', faces='flrb', **G_)
    g.lathe('HMast', (m, v), [(.09, 27.2), (.075, 32), (.045, 38.6), (.10, 38.65), (.10, 38.75), (.01, 38.80)], 8, **N0)


def kuppel(g):
    """Glaskuppel über quadratischem Grundriss (Klostergewölbe): zwei breite Rippen je Seite, neun Scheibenreihen, Lüftungsaufsatz"""
    cs, cv = KU
    P = np.array(weich([(9.35, 22.95), (9.05, 25.6), (7.75, 29.2), (5.75, 32.7), (3.55, 34.55)], 6))
    P = lauf(P, 3 if lmlib.FLACH else 5 if lmlib.GROB else 9)
    R_ = 2.75
    X = [-R_ - 5.2, -R_ - 3.45, -R_ - 1.72, -R_, -R_ / 3, R_ / 3, R_, R_ + 1.72, R_ + 3.45, R_ + 5.2]
    X = [-99] + X + [99]
    achse = [((1, 0), (0, -1), 3), ((0, 1), (1, 0), 0), ((-1, 0), (0, 1), 1), ((0, -1), (-1, 0), 2)]        # Blickrichtung, Laufrichtung, Himmelsrichtung
    for (n0, n1), (t0, t1), seite in achse:
        pt = lambda x, r, y: np.array([cs + n0 * r + t0 * x, y, cv + n1 * r + t1 * x])
        for (r0, y0), (r1, y1) in zip(P[:-1], P[1:]):
            l = math.hypot(r1 - r0, y1 - y0)
            nn = np.array([n0 * (y1 - y0) / l, (r0 - r1) / l, n1 * (y1 - y0) / l])
            if lmlib.GROB:
                V = np.array([pt(-r0, r0, y0), pt(r0, r0, y0), pt(r1, r1, y1), pt(-r1, r1, y1)])
                g.add('MGlasHalle', V, np.repeat(nn[None], 4, 0), np.array([[-r0, y0], [r0, y0], [r1, y1], [-r1, y1]]), [(0, 1, 2), (0, 2, 3)], age=0, ash=seite / 4 + .05)
                continue
            for a, b in zip(X[:-1], X[1:]):
                q = [np.clip(a, -r0, r0), np.clip(b, -r0, r0), np.clip(b, -r1, r1), np.clip(a, -r1, r1)]
                if q[1] - q[0] < .02 and q[2] - q[3] < .02:
                    continue
                V = np.array([pt(q[0], r0, y0), pt(q[1], r0, y0), pt(q[2], r1, y1), pt(q[3], r1, y1)])
                nr = int(abs(V[:, 0].sum() * 7.3 + V[:, 2].sum() * 3.1 + y0 * 11)) % 128
                vor, g.grp = g.grp, 'glas'
                g.add('GlasKlar', V, np.repeat(nn[None], 4, 0), np.array([[q[0], 0], [q[1], 0], [q[2], l], [q[3], l]]) - [np.mean(q), 0] + [64 * nr, 64 * seite], [(0, 1, 2), (0, 2, 3)], age=min(1, l / 12), ash=min(1, (q[1] - q[0]) / 8))
                g.grp = vor
                # Sprosse auf der linken Kante
                if -98 < a < 98 and abs(a) < max(r0, r1) and abs(abs(a) - R_) > .01 and q[3] > -r1 + .01:
                    balken(g, 'HStahlHell', pt(a, r0, y0), pt(a, r1, y1), .055, .09, nn)
            balken(g, 'HStahlHell', pt(-r0, r0, y0), pt(r0, r0, y0), .055, .09, nn)
        # breite Rippen und Gratsparren
        for x in (-R_, R_):
            for (r0, y0), (r1, y1) in zip(P[:-1], P[1:]):
                balken(g, 'HStahlHell', pt(x, r0 + .06, y0 + .03), pt(x, r1 + .06, y1 + .03), .30, .24, (n0, .4, n1))
        for (r0, y0), (r1, y1) in zip(P[:-1], P[1:]):
            balken(g, 'HStahlHell', pt(r0, r0, y0), pt(r1, r1, y1), .26, .26, (n0 + t0, .8, n1 + t1))
    if not lmlib.GROB:
        # Fachwerkbögen darunter, je zwei in beide Richtungen
        for x in (-R_, R_):
            for quer in (0, 1):
                A = [(r - .25, y - .1) for r, y in P] + [(-r + .25, y - .1) for r, y in P[::-1]]
                I = [(r * .87 - .3, y - .85 if i else y) for i, (r, y) in enumerate(P)]
                I = I + [(-r, y) for r, y in I[::-1]]
                f = (lambda q: (cs + q[0], q[1], cv + x)) if not quer else (lambda q: (cs + x, q[1], cv + q[0]))
                for S_ in (A, I):
                    for a, b in zip(S_[:-1], S_[1:]):
                        balken(g, 'HGitter', f(a), f(b), .16, .14, (0, 1, 0) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else ((0, 0, 1) if not quer else (1, 0, 0)))
                for i in range(len(A) - 1):
                    winkel(g, 'HGitter', f(A[i]), f(I[i + 1]), .05)
                    winkel(g, 'HGitter', f(I[i]), f(A[i + 1]), .05)
    # Lüftungsaufsatz: nach oben ausgestellte Lamellen
    R = lambda r: [(cs - r, cv + r), (cs + r, cv + r), (cs + r, cv - r), (cs - r, cv - r)]
    if lmlib.GROB:
        g.sweep('HRahmen', R(2.7), [(0, 34.5), (.45, 35.4)], closed=True, **N0)
    else:
        g.sweep('HRahmen', R(2.62), [(0, 34.5), (.10, 35.3)], closed=True, **N0)
        for i in range(5):
            y = 34.58 + .16 * i
            g.sweep('HStahlHell', R(2.72 + .09 * i), [(0, y), (.12, y + .10), (.10, y + .12), (-.02, y + .02)], closed=True, **N0)
    g.sweep('HStahlHell', R(3.12), [(0, 35.34), (.06, 35.36), (.06, 35.44), (0, 35.46)], closed=True, **N0)
    g.poly('Zink', [(x, 35.45, z) for x, z in R(3.12)], n=(0, 1, 0), **N0)
    flaeche(g, 'HDeckel', cs - 3.5, cs + 3.5, cv - 3.5, cv + 3.5, 34.52, True, 9)
    # Tambour aus Sandstein
    R9 = R(9.55)
    g.sweep('Stone', R9, [(0, 18.0), (0, 21.6), (.10, 21.70), (.28, 21.95), (.30, 22.25), (.36, 22.35), (.36, 22.55), (0, 22.66)], closed=True, **G_)
    g.sweep('HStahlHell', R9, [(.0, 22.64), (.02, 22.90), (-.45, 22.96), (-.9, 22.96)], closed=True, **N0)


def daecher(g):
    """Zinkdächer hinter den Brüstungen"""
    k = dict(age=.3, ash=0)
    cs, cv = KU
    flaeche(g, 'Zink', WF + .6, SP - 1.6, PB[1] + .1, PB[0] - .1, 18.05, True, 8, **k)
    for v0, v1 in ((-32.6, PB[1]), (PB[0], 25.6)):
        flaeche(g, 'Zink', WF + .5, SW - .8, v0, v1, 16.95, True, 8, **k)
    # Attikabauten über den Flügeln mit flachem Walmdach
    for v0, v1 in ((TV[1] + TB / 2, PB[1]), (PB[0], TV[0] - TB / 2)):
        x0, x1 = 108.0, SW - .86
        for w in (Wand([(x1, v0), (x0, v0)]), Wand([(x0, v0), (x0, v1)]), Wand([(x0, v1), (x1, v1)])):
            g.rect(w, 0, w.L, 16.9, 19.0, 0, 'Stone', **K)
        a, b = 2.6, 20.25
        A = [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]
        I = [(x0 + a, v0 + a), (x1 - a, v0 + a), (x1 - a, v1 - a), (x0 + a, v1 - a)]
        for i in range(4):
            j = (i + 1) % 4
            g.dach('Zink', [(A[i][0], 19.05, A[i][1]), (A[j][0], 19.05, A[j][1]), (I[j][0], b, I[j][1]), (I[i][0], b, I[i][1])], **k)
        g.dach('Zink', [(x, b, z) for x, z in I], **k)
    # Satteldach des Mittelschiffs zwischen Kuppel und Westfront
    x0, x1 = WF + 5.5, cs - 9.5
    for v0, v1, q in ((PB[1] + 1.4, cv, 1), (PB[0] - 1.4, cv, -1)):
        g.dach('Zink', [(x0, 18.3, v0), (x1, 18.3, v0), (x1, 21.6, v1), (x0, 21.6, v1)], **k)


def westfront(g):
    """Front zur Mittelhalle: Mittelblock mit Bogenfenster, drei Rundbogenfenster je Seite"""
    w = Wand([(WF, -32.3), (WF, 25.3)])
    L, c = w.L, 28.8
    hb = 9.35
    cs = [c + q * x for q in (-1, 1) for x in (12.1, 16.2, 20.3)]
    ys, r = 10.95, 4.25
    ops = [Op(x, 2.05, 7.3, 11.25, 'arch') for x in cs]
    bogen_ = Op(c, 2 * r, 6.6, ys, 'arch', n=28)
    g.panel(w, 0, c - hb, 6.0, 15.0, [o for o in ops if o.c < c], mat='HSandstein', **K)
    g.panel(w, c + hb, L, 6.0, 15.0, [o for o in ops if o.c > c], mat='HSandstein', **K)
    wm = Wand([(WF - .8, w.p[0][1]), (WF - .8, w.p[1][1])])
    g.panel(wm, c - hb, c + hb, 6.0, 18.7, [bogen_], mat='HSandstein', **K)
    for o in ops:
        g.fenster(w, o, .40, frame=[(.34, 0), (.34, .06), (.24, .10), (.08, .06), (0, .06)], cols=2, rows=1, glas='GlasHaus', holz='HRahmen', bar=.05, rahmen=.07, **G_)
    if not lmlib.FLACH:
        g.sweep('HSandstein', bogen_.contour(), [(.95, 0), (.95, .08), (.80, .14), (.20, .10), (0, .10), (0, -1.0)], w=wm, plane='v', **G_)
        bogenfenster(g, wm, c, ys, r, 6.6, -.95, 1)
        for q in (-1, 1):
            g.scheibe(wm, c + q * 7.1, 13.4, [(.62, 0), (.62, .10), (.50, .14), (.46, .04), (0, .04)], 20, 'HSandstein', **G_)
    else:
        s = c - r * np.cos(np.linspace(0, math.pi, 9))
        ferngals(g, wm, s, np.full_like(s, 6.6), bogen_.hi(s), .06, 1)
    # Gesimse
    PR = [(0, 14.95), (.08, 15.0), (.08, 15.25), (.30, 15.45), (.34, 15.75), (.44, 15.85), (.46, 16.10), (0, 16.25), (-.6, 16.27)]
    for a, b in ((0, c - hb), (c + hb, L)):
        g.sweep('HSandstein', [(a, 0), (b, 0)], PR, w=w, **G_)
        g.sweep('HSandstein', [(a, 0), (b, 0)], SOCKELG, w=w, **G_)
    kr = [(0, 18.6), (.10, 18.66), (.10, 18.86), (.55, 19.02), (.60, 19.05), (.60, 19.25), (.72, 19.42), (.72, 19.55), (0, 19.62)]
    g.sweep('HSandstein', [(c - hb, -3.0), (c - hb, 0), (c + hb, 0), (c + hb, -3.0)], kr, w=wm, **G_)
    for q in (-1, 1):
        ws = Wand([(WF + 4, w.p[0][1] + c - hb), (WF - .8, w.p[0][1] + c - hb)]) if q < 0 else Wand([(WF - .8, w.p[0][1] + c + hb), (WF + 4, w.p[0][1] + c + hb)])
        g.rect(ws, 0, ws.L, 6.0, 18.7, 0, 'HSandstein', **K)
        a, b = sorted((c + q * hb * .98, c + q * 5.6))
        g.box(wm, a, b, 19.6, 22.05, -1.2, .05, 'HSandstein', **G_)
        g.box(wm, a - .08, b + .08, 22.05, 22.35, -1.3, .15, 'HSandstein', **G_)
    # Brüstung mit runden Öffnungen
    n = 7
    g.box(wm, c - 5.6, c + 5.6, 19.6, 19.95, -.6, 0, 'HSandstein', faces='ft', **G_)
    g.box(wm, c - 5.6, c + 5.6, 21.35, 21.65, -.65, .05, 'HSandstein', faces='ftb', **G_)
    if not lmlib.GROB:
        for i in range(n):
            x = c - 5.6 + 11.2 * (i + .5) / n
            o = Op(x, .95, 20.18, 21.13, 'oval')
            g.panel(wm, x - .8, x + .8, 19.95, 21.35, [o], mat='HSandstein', **G_)
            g.sweep('HSandstein', o.contour(), [(0, 0), (0, -.5)], w=wm, plane='v', closed=True, **G_)
    # Erdgeschoss: Läden, in der Mitte offen zum Mittelschiff
    b = 5.2
    g.panel(wm, c - hb, c + hb, FLUR - .3, 6.0, [Op(c, 2 * b, FLUR - .3, 5.5)], mat='HSandstein', **K)
    g.sweep('HSandstein', [(c - hb, 0), (c + hb, 0)], SOCKELG, w=wm, **G_)
    for p, q in ((0, c - hb), (c + hb, L)):
        n = 4
        T = (q - p) / n
        L_ = [Op(p + (i + .5) * T, T - 1.0, FLUR, 5.1) for i in range(n)]
        g.panel(w, p, q, FLUR - .3, 6.0, L_, mat='HSandstein', **K)
        for o in L_:
            laden(g, w, o.c, o.w, o.y0, o.y1, 0, .40, 'MAlu', 3, 4, .76)
            schild(g, w, o.c, 2.6, .42, 5.18, .12)


def innen(g):
    """Mittelschiff: Boden, Wände mit Läden, Tonne, unter der Kuppel offen"""
    a, b, v0, v1 = WF + .6, SP - .95, *NV
    y = lambda s: YB + .05 + (FLUR - YB - .05) * (b - s) / (b - a)
    flaeche(g, 'HBoden', a, b, v0, v1, FLUR, True, 3, y1=y(b), laengs='z')
    g.col += [(a, FLUR, v0), (b, y(b), v0), (b, y(b), v1), (a, FLUR, v0), (b, y(b), v1), (a, FLUR, v1)]
    cs, cv = KU
    ku0, ku1 = cs - 9.4, cs + 9.4
    if lmlib.FLACH:
        return
    for v, bl in ((v0, 1), (v1, -1)):
        w = Wand([(a, v), (b, v)]) if bl > 0 else Wand([(b, v), (a, v)])
        lg = (lambda s: s - a) if bl > 0 else (lambda s: b - s)
        qd = QN if bl > 0 else QS
        o = Op(lg(sum(qd) / 2), qd[1] - qd[0], .8, 5.35)
        nische = [Op(lg(s), 4.4, 6.9, 10.6, 'arch') for s in (71, 78, 85, 92, 99)]
        g.panel(w, 0, w.L, .8, 6.0, [o], mat='HPutzStein', **N0)
        g.panel(w, 0, w.L, 6.0, 13.2, nische if not lmlib.GROB else [], mat='HPutzStein', **N0)
        for n_ in nische:
            if not lmlib.GROB:
                g.sweep('HPutzStein', n_.contour(), [(.22, 0), (.22, .06), (0, .06), (0, -.35)], w=w, plane='v', **N0)
                s = n_.ss()
                g.between(w, s, np.full_like(s, 6.9), n_.hi(s), -.35, 'HPutzStein', **N0)
        g.sweep('HPutzStein', [(0, 0), (w.L, 0)], [(0, 5.7), (.10, 5.75), (.22, 5.95), (.22, 6.05), (0, 6.12)], w=w, **N0)
        g.sweep('HPutzStein', [(0, 0), (w.L, 0)], [(0, 12.6), (.08, 12.65), (.30, 12.95), (.35, 13.15), (0, 13.22)], w=w, **N0)
        for s in (71, 78, 85, 92, 99):
            t = lg(s)
            g.scheibe_raum(w, t - 2.6, t + 2.6, 2.75, 5.05, .02, 4)
            schild(g, w, t, 2.6, .40, 5.14, .10)
            for q in (-2.6, 0, 2.6):
                g.box(w, t + q - .04, t + q + .04, 2.7, 5.05, 0, .07, 'MAlu', faces='flr', **N0)
    # Tonnengewölbe
    n = 6 if lmlib.GROB else 14
    q = np.linspace(0, math.pi, n + 1)
    Z, Y = (v0 + v1) / 2 - (v1 - v0) / 2 * np.cos(q), 13.2 + 4.2 * np.sin(q)
    for s0, s1 in ((a, ku0), (ku1, b)):
        X = np.linspace(s0, s1, max(2, int((s1 - s0) / 4) + 1))
        V = np.stack([np.repeat(X[:, None], n + 1, 1), np.repeat(Y[None], len(X), 0), np.repeat(Z[None], len(X), 0)], -1)
        N = np.repeat(np.stack([np.zeros(n + 1), -np.sin(q), np.cos(q)], 1)[None], len(X), 0)
        g.grid('HPutz', V, N, np.stack([V[..., 0], np.repeat((q * 9)[None], len(X), 0)], -1), **N0)
        g.between(Wand([(s1 if s0 == a else s0, v0), (s1 if s0 == a else s0, v1)]) if s0 != a else Wand([(s1, v1), (s1, v0)]), np.linspace(0, v1 - v0, n + 1),
                  13.2 + 4.2 * np.sqrt(np.maximum(0, 1 - ((np.linspace(0, v1 - v0, n + 1) - (v1 - v0) / 2) / ((v1 - v0) / 2)) ** 2)), np.full(n + 1, 18.0), 0, 'HPutzStein', **N0)
    # Tambour von innen
    e0, e1 = cv - 9.3, cv + 9.3
    for w in (Wand([(ku0, v0), (ku1, v0)]), Wand([(ku1, v1), (ku0, v1)])):
        g.rect(w, 0, w.L, 13.2, 17.4, 0, 'HPutzStein', **N0)
    rahmenloch(g, 'HPutzStein', (ku0, ku1, v0, v1), (ku0 + .01, ku1 - .01, e0, e1), 17.4, False, 6)
    for wi in (Wand([(ku0, e0), (ku1, e0)]), Wand([(ku1, e0), (ku1, e1)]), Wand([(ku1, e1), (ku0, e1)]), Wand([(ku0, e1), (ku0, e0)])):
        g.rect(wi, 0, wi.L, 17.4, 22.9, 0, 'HPutzStein', **N0)
        g.sweep('HPutzStein', [(0, 0), (wi.L, 0)], [(0, 17.6), (.12, 17.7), (.30, 18.0), (.30, 18.2), (0, 18.3)], w=wi, **N0)
    # Ost- und Westwand über den Türen von innen
    w = Wand([(b - .85, v0), (b - .85, v1)])
    g.panel(w, 0, w.L, 5.30, 17.4, [Op(PM - v0, 10.26, 7.3, 11.5, 'arch', n=20)], mat='HPutzStein', **N0)
    g.panel(w, 0, w.L, .9, 5.30, [Op(PM - v0, 10.4, .9, 5.30)], mat='HPutzStein', **N0)
    w = Wand([(a + .4, v1), (a + .4, v0)])
    g.panel(w, 0, w.L, 5.5, 17.4, [Op(v1 + 3.5, 8.5, 6.6, 10.95, 'arch', n=20)], mat='HPutzStein', **N0)
    g.panel(w, 0, w.L, FLUR - .2, 5.5, [Op(v1 + 3.5, 10.4, FLUR - .2, 5.5)], mat='HPutzStein', **N0)


def seiten_(g):
    """Seitenwände in den Seitenhallen: Putz mit Sandsteinlisenen und Fenstern"""
    for w in (Wand([(SP - 1.6, -32.6), (WF, -32.6)]), Wand([(WF, 25.6), (SP - 1.6, 25.6)])):
        L = w.L
        n = 9
        ops = [Op((i + .5) * L / n, 2.2, 8.6, 11.4, 'arch') for i in range(n)]
        g.panel(w, 0, L, 5.0, 16.95, ops, mat='Stone', **K)
        for o in ops:
            g.fenster(w, o, .35, frame=[(.25, 0), (.25, .06), (0, .06)], cols=2, rows=2, glas='GlasHaus', holz='HRahmen', bar=.05, rahmen=.07, **G_)
        for i in range(n + 1):
            s = min(max(i * L / n, .5), L - .5)
            g.box(w, s - .5, s + .5, 5.0, 14.6, 0, .18, 'Stone', faces='flr', **K)
        g.sweep('Stone', [(0, 0), (L, 0)], [(0, 14.5), (.20, 14.6), (.20, 14.9), (.45, 15.2), (.45, 15.4), (0, 15.5)], w=w, **G_)


BUCHSTABEN = {'H': [((0, 0), (0, 1)), ((.62, 0), (.62, 1)), ((0, .5), (.62, .5))], 'A': [((0, 0), (.34, 1)), ((.34, 1), (.68, 0)), ((.13, .33), (.55, .33))],
              'U': [((0, 1), (0, .22)), ((0, .22), (.12, .05)), ((.12, .05), (.46, .05)), ((.46, .05), (.58, .22)), ((.58, .22), (.58, 1))],
              'P': [((0, 0), (0, 1)), ((0, .95), (.42, .95)), ((.42, .95), (.56, .80)), ((.56, .80), (.56, .62)), ((.56, .62), (.42, .47)), ((.42, .47), (0, .47))], 'T': [((.31, 0), (.31, 1)), ((0, .94), (.62, .94))],
              'B': [((0, 0), (0, 1)), ((0, .95), (.40, .95)), ((.40, .95), (.52, .82)), ((.52, .82), (.52, .66)), ((.52, .66), (.40, .53)), ((0, .53), (.42, .53)), ((.42, .53), (.58, .38)), ((.58, .38), (.58, .20)), ((.58, .20), (.42, .05)), ((.42, .05), (0, .05))],
              'N': [((0, 0), (0, 1)), ((0, 1), (.62, 0)), ((.62, 0), (.62, 1))], 'F': [((0, 0), (0, 1)), ((0, .94), (.52, .94)), ((0, .52), (.44, .52))],
              'O': [((.18, .05), (.0, .28)), ((0, .28), (0, .72)), ((0, .72), (.18, .95)), ((.18, .95), (.46, .95)), ((.46, .95), (.64, .72)), ((.64, .72), (.64, .28)), ((.64, .28), (.46, .05)), ((.46, .05), (.18, .05))]}


def schrift(g, w, text, c, y, h, d):
    """freistehende Leuchtbuchstaben in schlichter Grotesk, mittig um c"""
    br = [max(max(a[0], b[0]) for a, b in BUCHSTABEN[z]) for z in text]
    L = sum(br) * h + .30 * h * (len(text) - 1)
    s = c - L / 2
    for z, b in zip(text, br):
        for p, q in BUCHSTABEN[z]:
            stab(g, w, (s + p[0] * h, y + p[1] * h), (s + q[0] * h, y + q[1] * h), .15 * h, d, 'HSchild', tief=.10)
        s += (b + .30) * h


def vordach_ost(g):
    """weit ausladendes Vordach vor dem Portal: Stahlträger, gerundete Ecken, vier Stützen mit Streben"""
    w = Wand([(SP, PM + 14.0), (SP, PM - 14.0)])
    L, t, r = w.L, 7.0, 3.2
    P = [(0, .1), (0, t - r)] + [(r - r * math.cos(q), t - r + r * math.sin(q)) for q in np.linspace(0, math.pi / 2, 8)[1:]]
    P += [(L - s, d) for s, d in P[::-1]]
    g.sweep('HStahl', P, [(-.05, 6.12), (.03, 6.14), (.05, 6.18), (.05, 6.48), (0, 6.55), (-.2, 6.60)], w=w, **N0)
    R = [w.xz(s, d) for s, d in P]
    for y, n in ((6.58, 1), (6.30, -1)):
        g.poly('HStahl' if n > 0 else 'HStahlHell', [(x, y, z) for x, z in R], n=(0, float(n), 0), **N0)
    if lmlib.GROB:
        return
    n = 14
    for i in range(1, n):
        s = L * i / n
        q = max(0, r - s, s - (L - r))
        l = t - r + math.sqrt(max(0, r * r - q * q))
        g.box(w, s - .05, s + .05, 6.02, 6.30, .1, l - .08, 'HStahl', faces='flrb', **N0)
        if i % 2:
            for d in (2.0, 4.6):
                x, z = w.xz(s + 1.0, d)
                if d < l - .5:
                    g.poly('HLampe', [(x + .16 * math.cos(a), 6.28, z + .16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], n=(0, -1, 0), **N0)
    g.box(w, .3, L - .3, 5.92, 6.12, 4.45, 4.60, 'HStahl', faces='flrb', **N0)
    for s in (3.4, 9.0, L - 9.0, L - 3.4):
        x, z = w.xz(s, 4.5)
        g.lathe('HStahl', (x, z), [(.20, YB - .5), (.20, YB + .3), (.11, YB + .4), (.10, 5.95)], 12, **N0)
        for q in (-1, 1):
            p = w.xz(s + q * 1.5, 4.5)
            g.tube('HStahl', [(x, 4.6, z), (p[0], 5.95, p[1])], .05, 6, **N0)
        g.kol([(x - .15, z + .15), (x + .15, z + .15), (x + .15, z - .15), (x - .15, z - .15)], YB - .5, 5.9)
    schrift(g, w, 'HAUPTBAHNHOF', L / 2, 6.62, .85, t - .15)


def bau():
    g = Geo()
    portalblock(g)
    fluegel(g, Wand([(SW, TV[0] - TB / 2), (SW, PB[0])]), [2.09, 6.66, 11.23])
    fluegel(g, Wand([(SW, PB[1]), (SW, TV[1] + TB / 2)]), [2.33, 6.90, 11.47])
    for v in TV:
        turm(g, v)
    kuppel(g)
    daecher(g)
    westfront(g)
    seiten_(g)
    innen(g)
    vordach_ost(g)
    y = lambda s: YB + .05 + (FLUR - YB - .05) * (SP - .95 - s) / (SP - 1.55 - WF)
    ym = y(sum(QS) / 2)
    gang(g, *QN, VN + .9, NV[0], 1.85, ym, True)
    gang(g, *QS, NV[1], 65.6, ym, 1.95, False)
    # Physik: volle Körper neben Mittelschiff und Durchgängen
    q = lambda s0, s1, v0, v1: [(s0, v0), (s1, v0), (s1, v1), (s0, v1)]
    for v0, v1, d in ((-33.17, NV[0], QN), (NV[1], 26.13, QS)):
        g.kol(q(WF, d[0], v0, v1), 0, 17.0)
        g.kol(q(d[1], SW + .2, v0, v1), 0, 17.0)
        g.kol(q(*d, v0, v1), 5.35, 17.0)
    for v in TV:
        g.kol(q(ST - TB, ST, v - TB / 2, v + TB / 2), 0, 28.5)
    for v0, v1 in ((PB[1], PM - 5.2), (PM + 5.2, PB[0])):
        g.kol(q(SP - 1.6, SP, v0, v1), 0, 18.4)
    g.kol(q(SP - 1.6, SP, PM - 5.2, PM + 5.2), 5.3, 20.5)
    for v0, v1 in ((NV[0], PM - 5.2), (PM + 5.2, NV[1])):
        g.kol(q(WF - .8, WF + .8, v0, v1), 0, 18.4)
    return fertig(g, INFO)


def strahler():
    """Licht unter Vordach und Kuppel, im Mittelschiff, Anstrahlung der Ostfront"""
    s, v = INFO['lage']
    L = [((SP + 3.4 - s, 5.6, PM + x - v), 240.0) for x in (-9, -3, 3, 9)]
    L += [((x - s, 11.0, q - v), 900.0) for x in (72, 84, 96) for q in (-8.5, 1.5)]
    L += [((KU[0] + a - s, 20.5, KU[1] + b - v), 1500.0) for a in (-5, 5) for b in (-5, 5)]
    L += [((SP + 9 - s, 1.8, PM + x - v), 2600.0) for x in (-26, -14, 14, 26)]
    L += [((sum(QN if z < 0 else QS) / 2 - s, 4.8, z - v), 320.0) for z in (-56, -40, -23, 15, 32, 50)]
    return L
