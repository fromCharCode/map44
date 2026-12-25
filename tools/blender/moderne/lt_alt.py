"""Altbau des Sächsischen Landtags, früher Landesfinanzamt (Max Barthold und Ernst Tiede, 1928 bis 1931).

Belegt: Putzfassaden mit Fenstergewänden aus Granit, flach geneigte Dächer, Turm am Platz (Wikipedia, Landtag). Gemessen aus Fotos: alle
Fensterachsen und Reihen an der Platzseite, Höhen, Vordach, Balkon. Angenommen: Achsen an der Devrientstraße (gleiches Raster, Lage der
beiden Tore), Nordgiebel, Höfe. Dächer, Firste und das Glasdach über dem Innenhof nach Höhenmodell und Luftbild.
"""
from ltlib import *

MITTE = (25.0, -52.0)
INFO = info('lt_alt.glb', MITTE, ao_weite=2.5, teilhoehe=10.0,
            notes='Grundriss aus dem Stadtmodell, Fassadenraster aus angepassten Fotos, Seite Devrientstraße und Höfe angenommen')
TRAUFE = 14.85                     # Fotomaß, siehe hoehe()
TF, TH = 15.28, 15.85              # Wandkronen: Gesims am Platz, Höfe und Devrientstraße
A = 2.762                          # Achsmaß der Fenster
AP, SP = 2.742, 1.95               # Platzseite: Achsmaß und erste Achse ab der Turmkante
PUTZ, HOF, GRAN = 'LPutz', 'LPutzHof', 'LGranit'
# Fensterreihen der Straßenseiten: Unterkante, Oberkante der Granitrahmen, Zahl der Scheibenreihen
REIHEN = [(3.30, 5.45, 2), (7.00, 8.75, 1), (10.25, 12.10, 1)]
HOFREIHEN = [(.45, 2.0), (3.55, 5.25), (6.95, 8.55), (10.05, 11.6), (12.75, 13.95)]


# ---------------------------------------------------------------- Fenster
def fluegel(g, w, a, b, y0, y1, d, cols, rows, raum, mitte=.10, rand=.10, sprosse=.06):
    """weißes Holzfenster: Blendrahmen, Flügelstöße, Sprossen vor einer durchgehenden Scheibe. d: Vorderkante des Rahmens"""
    if lmlib.GROB:
        g.rect(w, a, b, y0, y1, d + .012, 'LFenster', **N0)
        n = 2 if lmlib.FLACH else cols
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for j in range(1 if lmlib.FLACH else rows):
                m = 1 if lmlib.FLACH else rows
                p, q = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
                g.scheibe_raum(w, u + .055 + (.03 if i == 0 else 0), v - .055 - (.03 if i == n - 1 else 0), p + (.09 if j == 0 else .03), q - (.09 if j == m - 1 else .03), d + .025, raum)
        return
    K = [(a, y0), (a, y1), (b, y1), (b, y0)]
    r = rand
    g.sweep('LFenster', K, [(0, d), (-r * .5, d), (-r * .5, d - .022), (-r, d - .022), (-r, d - .055)], w=w, plane='v', closed=True, smooth=False, **N0)
    g.scheibe_raum(w, a + r * .8, b - r * .8, y0 + r * .8, y1 - r * .8, d - .048, raum)
    for i in range(1, cols):
        s = a + r * .5 + (b - a - r) * i / cols
        h = mitte / 2
        g.box(w, s - h, s + h, y0 + r, y1 - r, d - .055, d - .022, 'LFenster', faces='flr', **N0)
        g.box(w, s - .018, s + .018, y0 + r, y1 - r, d - .022, d - .006, 'LFenster', faces='flr', **N0)
    for j in range(1, rows):
        y = y0 + (y1 - y0) * j / rows
        g.box(w, a + r, b - r, y - sprosse / 2, y + sprosse / 2, d - .055, d - .026, 'LFenster', faces='ftb', **N0)


def rahmen(g, w, s, y0, y1, br, cols=3, rows=1, raum=0, f=.085, t=.13):
    """Fenster mit vorstehendem Granitrahmen; das Fenster sitzt fast bündig darin. Gibt die Öffnung zurück"""
    a, b, u, v = s - br / 2 + f, s + br / 2 - f, y0 + f, y1 - f
    if lmlib.GROB:
        g.rect(w, s - br / 2, s + br / 2, y0, y1, .05, GRAN, age=.3, ash=0)
        fluegel(g, w, a, b, u, v, .055, cols, rows, raum)
        return None
    K = [(a, u), (a, v), (b, v), (b, u)]
    g.sweep(GRAN, K, [(f, 0), (f, t - .012), (f - .012, t), (.015, t), (0, t - .015), (0, t - .09)], w=w, plane='v', closed=True, smooth=False, age=.3, ash=0)
    fluegel(g, w, a, b, u, v, t - .055, cols, rows, raum)
    return Op(s, b - a, u, v)


def tief(g, w, s, y0, y1, br, cols=3, rows=1, raum=0, t=.17, mat=GRAN):
    """Erdgeschossfenster ohne Rahmen, in der Laibung zurückgesetzt"""
    a, b = s - br / 2, s + br / 2
    if lmlib.GROB:
        g.rect(w, a, b, y0, y1, .02, 'LSchatten', **N0)
        fluegel(g, w, a + .12, b - .02, y0 + .02, y1 - .10, .025, cols, rows, raum)
        return None
    leibung(g, w, a, b, y0, y1, -t - .06, 0, mat, faces='lrtb', age=.4, ash=0)
    fluegel(g, w, a + .03, b - .03, y0 + .03, y1 - .03, -t, cols, rows, raum)
    return Op(s, br, y0, y1)


def hoffenster(g, w, s, y0, y1, br=1.35, raum=0):
    """zweiflügliges Fenster der Hofseiten, helle Laibung, Blechsohlbank"""
    a, b = s - br / 2, s + br / 2
    if lmlib.GROB:
        fluegel(g, w, a, b, y0, y1, .01, 2, 1, raum)
        return None
    leibung(g, w, a, b, y0, y1, -.22, 0, HOF, faces='lrt', age=.15, ash=0)
    g.box(w, a - .04, b + .04, y0 - .03, y0 + .005, -.22, .05, 'LSohlblech', faces='ftlr', **N0)
    fluegel(g, w, a, b, y0, y1, -.16, 2, 1, raum)
    return Op(s, br, y0, y1)


def luke(g, w, s, y0, y1, br):
    """schmaler Schlitz ohne Rahmen: Dachraum, Keller"""
    if lmlib.GROB:
        g.rect(w, s - br / 2, s + br / 2, y0, y1, .02, 'LSchatten', **N0)
        return None
    leibung(g, w, s - br / 2, s + br / 2, y0, y1, -.30, 0, PUTZ, faces='lrtb', age=.6, ash=.1)
    g.rect(w, s - br / 2, s + br / 2, y0, y1, -.28, 'LSchatten', **N0)
    return Op(s, br, y0, y1)


def wand(g, w, ops, y0=TIEF, y1=TRAUFE, mat=PUTZ, sockel=None, s0=0.0, s1=None, alter=.35):
    s1 = w.L if s1 is None else s1
    ops = [o for o in ops if o is not None]
    if sockel is not None:
        ops = [q for o in ops for q in ([Op(o.c, o.w, o.y0, sockel), Op(o.c, o.w, sockel, o.y1)] if o.y0 < sockel - .01 < o.y1 - .02 else [o])]
        u = [o for o in ops if o.y0 < sockel]
        g.panel(w, s0, s1, y0, sockel, u, d=.03, mat='LSockel', age=.4, ash=0)
        if not lmlib.GROB:
            wangen(g, w, s0, s1, y0, sockel, 0, .03, 'LSockel', 't', **N0)
        ops = [o for o in ops if o.y0 >= sockel]
        y0 = sockel
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, 0, mat, age=alter, ash=0)
    else:
        lochwand(g, w, s0, s1, y0, y1, ops, mat=mat, age=alter, ash=0)


def raum(i, j=0):
    """Räume hinter den Fenstern: überwiegend Büros, dazwischen dunkle Nebenräume"""
    return 2 if (i * 7 + j * 5) % 11 == 3 else 0


# ---------------------------------------------------------------- Straßenseiten
def platzseite(g):
    """Ostflügel am Platz: 19 Achsen, Tür und Balkon in Achse 10"""
    w = Wand([(16.8, -3.7), (70.2, -3.7)])
    S = [SP + AP * i for i in range(19)]
    ops = []
    for j, (a, b, n) in enumerate(REIHEN):
        for i, s in enumerate(S):
            if j == 0 and 7 <= i <= 11:                      # Fenstertüren auf den Balkon
                t = Op(s, 1.62, 2.02, b - .14)
                if lmlib.GROB:
                    g.rect(w, s - .95, s + .95, 2.02, b, .05, GRAN, **N0)
                    fluegel(g, w, s - .81, s + .81, 2.10, b - .14, .055, 3, 3, 1)
                else:
                    K = [(t.a, t.y0), (t.a, t.y1), (t.b, t.y1), (t.b, t.y0)]
                    g.sweep(GRAN, K, [(.14, 0), (.14, .13), (0, .13), (0, .04)], w=w, plane='v', smooth=False, age=.3, ash=0)
                    fluegel(g, w, t.a, t.b, t.y0, t.y1, .075, 3, 3, 1)
                    ops.append(t)
                continue
            ops.append(rahmen(g, w, s, a, b, 1.90, 3, n, raum(i, j)))
    for i, s in enumerate(S):
        if i == 9:
            continue
        schmal = i in (8, 10)
        ops.append(tief(g, w, s, .42, 1.75, .80 if schmal else 1.62, 2 if schmal else 3, 1, raum(i, 4)))
        ops.append(luke(g, w, s, -1.22, -.92, .62))
    wand(g, w, ops, sockel=-1.27)
    # Tür unter dem Balkon
    s = S[9]
    tuer_holz(g, w, s, 1.75, -.95, 1.55, 2)
    if not lmlib.GROB:
        g.sweep(GRAN, [(s - .87, -1.4), (s - .87, 1.55), (s + .87, 1.55), (s + .87, -1.4)], [(.30, 0), (.30, .10), (0, .10), (0, 0)], w=w, plane='v', smooth=False, **N0)
        for i in range(2):
            g.box(w, s - 1.5 - .3 * (1 - i), s + 1.5 + .3 * (1 - i), PLATZ - .3, PLATZ + .18 * (i + 1), 0, .95 - .32 * i, GRAN, faces='flrt', **N0)
    # Balkon auf Kragplatte
    a, b, t = 36.5 - 16.8, 50.6 - 16.8, 1.30
    g.box(w, a, b, 1.70, 2.00, 0, t, 'LBetonHell', faces='flrtb', c=0 if lmlib.GROB else .02, age=.35, ash=0)
    bal = Wand([w.xz(a, 0), w.xz(a, t - .06), w.xz(b, t - .06), w.xz(b, 0)])
    gitter(g, bal, 2.0, .92)
    # Fahrradbügel im Rasenstreifen
    if not lmlib.GROB:
        for i in range(14):
            s = 26.5 + 1.0 * i + (7.5 if i > 6 else 0)
            p, q = w.xz(s, 1.4), w.xz(s, 2.3)
            g.tube('LEdelstahl', [(p[0], PLATZ - .2, p[1]), (p[0], PLATZ + .85, p[1]), (q[0], PLATZ + .85, q[1]), (q[0], PLATZ - .2, q[1])], .021, 5, **N0)
    return w


def gitter(g, w, y0, h, mat='LEisen', abst=.115):
    """Balkongitter mit senkrechten Stäben über einen Winkelzug"""
    if lmlib.GROB:
        if not lmlib.FLACH:
            for a, b in zip(w.p[:-1], w.p[1:]):
                balken(g, (a[0], y0 + h, a[1]), (b[0], y0 + h, b[1]), .05, .45, mat, unten=False)
        return
    for a, b in zip(w.p[:-1], w.p[1:]):
        q = Wand([tuple(a), tuple(b)])
        g.box(q, -.02, q.L + .02, y0 + h - .035, y0 + h, -.03, .03, mat, faces='flrtb', **N0)
        g.box(q, 0, q.L, y0 + .08, y0 + .10, -.012, .012, mat, faces='ftb', **N0)
        n = max(1, int(round(q.L / 1.75)))
        for i in range(n + 1):
            s = min(q.L - .02, max(.02, q.L * i / n))
            g.box(q, s - .02, s + .02, y0, y0 + h, -.02, .02, mat, faces='flr', **N0)
        vor, g.grp = g.grp, 'nah'
        m = max(1, int(round(q.L / abst)))
        for i in range(1, m):
            s = q.L * i / m
            x, z = q.xz(s)
            g.tube(mat, [(x, y0 + .09, z), (x, y0 + h - .03, z)], .007, 4, **N0)
        g.grp = vor


def tuer_holz(g, w, s, br, y0, y1, fl=2, t=.30):
    """Holztür mit senkrechten Glasausschnitten in einer Laibung. Schneidet die Wand nicht selbst aus, sie steht davor"""
    if lmlib.GROB:
        g.rect(w, s - br / 2, s + br / 2, y0, y1, .11, 'LHolztuer', **N0)
        return
    g.rect(w, s - br / 2, s + br / 2, y0, y1, .025, 'LHolztuer', **N0)
    b = br / fl
    for f in range(fl):
        a = s - br / 2 + b * f
        g.box(w, a + .02, a + b - .02, y0 + .02, y1 - .03, .025, .06, 'LHolztuer', faces='flrt', **N0)
        for q in (0, 1):
            u = a + .14 + q * (b - .10) / 2
            g.scheibe_raum(w, u, u + (b - .38) / 2, y0 + .95, y1 - .30, .066, 1)
            for p in (y0 + .95 + (y1 - y0 - 1.25) * k / 3 for k in (1, 2)):
                g.box(w, u, u + (b - .38) / 2, p - .012, p + .012, .06, .075, 'LHolztuer', faces='ftb', **N0)
        x, z = w.xz(a + (b - .10 if f == 0 else .10), .10)
        g.tube('LEdelstahl', [(x, y0 + .85, z), (x, y0 + 1.35, z)], .013, 5, **N0)


def devrient(g):
    """Front zur Devrientstraße: gleiches Raster, zwei Tore zum Hof"""
    w = Wand([(-8.2, -108.8), (-8.2, -5.6)])
    n = 36
    S = [5.2 + A * i for i in range(n)]
    tore = {n - 1 - 4: 1, n - 1 - 13: 2}                    # Achse von der Nordecke gezählt: breite Durchfahrt nimmt zwei Achsen ein
    zu = {k for t in tore for k in (t, t + 1)}
    ops = []
    for j, (a, b, r) in enumerate(REIHEN):
        for i, s in enumerate(S):
            ops.append(rahmen(g, w, s, a, b, 1.90, 3, r, raum(i, j + 1)))
    for i, s in enumerate(S):
        if i in zu:
            continue
        ops.append(tief(g, w, s, .42, 1.75, 1.62, 3, 1, raum(i, 7)))
        ops.append(luke(g, w, s, -1.12, -.82, .62))
    ops += [luke(g, w, s, 13.0, 13.5, .95) for s in S]
    for t, art in tore.items():
        s, br = S[t] + A / 2, 3.5
        o = Op(s, br, TIEF, 2.25)
        ops.append(o)
        if lmlib.GROB:
            g.rect(w, s - br / 2, s + br / 2, PLATZ - .6, 2.25, .02, 'LSchatten', **N0)
        else:
            leibung(g, w, s - br / 2, s + br / 2, -2.2, 2.25, -1.1, 0, GRAN, faces='lrt', age=.4, ash=0)
            g.sweep(GRAN, [(s - br / 2, -2.2), (s - br / 2, 2.25), (s + br / 2, 2.25), (s + br / 2, -2.2)], [(.32, 0), (.32, .10), (0, .10), (0, 0)], w=w, plane='v', smooth=False, **N0)
            # Rolltor aus waagerechten Blechlamellen
            y = -2.2
            while y < 2.25:
                g.box(w, s - br / 2, s + br / 2, y + .008, min(2.25, y + .11), -1.09, -1.06, 'LTor', faces='ftb', **N0)
                y += .12
            g.rect(w, s - br / 2, s + br / 2, -2.2, 2.25, -1.095, 'LSchatten', **N0)
            for q in (-1.1, 0, 1.1):
                x, z = w.xz(s + q, -.55)
                g.poly('LLampe', [(x + .11 * math.cos(a), 2.245, z + .11 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], n=(0, -1, 0), **N0)
        if art == 1:                                        # Vordach mit Strahlern über der breiten Einfahrt
            g.box(w, s - 2.6, s + 2.6, 2.60, 2.86, 0, 1.45, 'LBetonHell', faces='flrtb', **N0)
    wand(g, w, ops, sockel=-1.05 if not lmlib.GROB else None)
    if not lmlib.GROB:
        for s in (.25, S[12] + A / 2, w.L - .3):
            rohr_kupfer(g, w, s)
    # Schriftzug an der Nordecke
    if not lmlib.GROB:
        schrift(g, w, 3.4, -.38, .30, NAME, .05, mat='LEdelstahl', dick=.17)
    return w


def rohr_kupfer(g, w, s, y1=TRAUFE - .1, y0=-1.7):
    """Fallrohr vor dem Putz"""
    x, z = w.xz(s, .10)
    g.tube('LFallrohr', [(x, y, z) for y in np.linspace(y0, y1, 5)], .06, 7, **N0)
    vor, g.grp = g.grp, 'nah'
    for y in np.arange(y0 + 1.2, y1, 2.6):
        g.lathe('LFallrohr', (x, z), [(.074, y), (.074, y + .05)], 7, **N0)
    g.grp = vor


def nordkopf(g):
    """Kopf an der Kleinen Packhofstraße: eng stehende schmale Fenster"""
    w = Wand([(12.2, -108.75), (-8.2, -108.8)])
    n = 8
    S = [w.L * (i + .5) / n for i in range(n)]
    ops = []
    for j, (a, b, r) in enumerate(REIHEN):
        ops += [rahmen(g, w, s, a, b, 1.35, 2, r, raum(i, j)) for i, s in enumerate(S)]
    ops += [tief(g, w, s, .42, 1.75, 1.10, 2, 1, raum(i, 9)) for i, s in enumerate(S)]
    ops += [luke(g, w, s, -1.12, -.82, .55) for s in S] + [luke(g, w, s, 13.0, 13.5, .95) for s in S]
    wand(g, w, ops, sockel=-1.05 if not lmlib.GROB else None)


def suedwest(g):
    """schmales Stück neben dem Turm: eine Fensterachse mit kleinem Balkon"""
    w = Wand([(-8.2, -5.6), (0, -5.6)])
    s = 3.9
    ops = [rahmen(g, w, s, 9.70, 11.55, 1.90, 3, 1, 3), rahmen(g, w, s, 6.52, 8.38, 1.90, 3, 1, 3), luke(g, w, s, 13.0, 13.5, .95),
           tief(g, w, s, .48, 1.87, 1.62, 3, 1, 3), luke(g, w, s, -1.2, -.88, .7)]
    for q in (-1.38, 1.38):
        ops.append(rahmen(g, w, s + q, 3.6, 5.07, 1.24, 2, 1, 3))
    ops.append(rahmen(g, w, s, 2.6, 5.07, 1.52, 2, 2, 3))
    wand(g, w, ops, sockel=-1.27)
    g.box(w, s - .95, s + .95, 2.32, 2.55, 0, .85, 'LBetonHell', faces='flrtb', age=.4, ash=0)
    gitter(g, Wand([w.xz(s - .9, 0), w.xz(s - .9, .80), w.xz(s + .9, .80), w.xz(s + .9, 0)]), 2.55, .95)
    if not lmlib.GROB:
        rohr_kupfer(g, w, w.L - .18)


# ---------------------------------------------------------------- Turm
def portal(g, w, s):
    """Eingang im Turm: tiefe Granitlaibung, Eichentür mit schmalen Lichtausschnitten zwischen Edelstahlpfosten"""
    h, y0, y1, t = 1.47, PLATZ, 1.78, .62
    if lmlib.GROB:
        g.rect(w, s - 1.93, s + 1.93, y0, 2.12, .03, GRAN, age=.3, ash=0)
        g.rect(w, s - h, s + h, y0, y1, .05, 'LHolztuer', **N0)
        return None
    g.sweep(GRAN, [(s - h, y0 - .3), (s - h, y1), (s + h, y1), (s + h, y0 - .3)], [(.45, 0), (.45, .05), (.44, .06), (0, .06), (0, -t)], w=w, plane='v', smooth=False, age=.3, ash=0)
    g.box(w, s - h, s + h, y0 - .3, y0 + .06, -t, .10, GRAN, faces='ft', age=.5, ash=0)
    d, u = -t + .08, y0 + .06
    K = [s - h, s - 1.06, s, s + 1.06, s + h]
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])):
        g.rect(w, a, b, u, y1, d, 'LHolztuer', **N0)
        g.box(w, a + .03, b - .03, u, u + .16, d, d + .012, 'LEdelstahl', faces='ft', **N0)
        if i in (1, 2):
            m = (a + b) / 2 + (.10 if i == 1 else -.10)
            g.scheibe_raum(w, m - .13, m + .13, u + .38, y1 - .38, d + .012, 1)
            g.sweep('LEisen', [(m - .13, u + .38), (m - .13, y1 - .38), (m + .13, y1 - .38), (m + .13, u + .38)], [(.02, d), (.02, d + .025), (-.012, d + .025), (-.012, d + .005)], w=w, plane='v', closed=True, smooth=False, **N0)
            for y in (u + .80, u + .92):                       # doppelte Griffstange
                P = [w.xz(m + q, d + e) for q, e in ((-.33, .02), (-.33, .09), (.33, .09), (.33, .02))]
                g.tube('LEdelstahl', [(p[0], y, p[1]) for p in P], .013, 6, **N0)
    for k in K:
        x, z = w.xz(min(max(k, s - h + .04), s + h - .04), d + .03)
        g.tube('LEdelstahl', [(x, u, z), (x, y1, z)], .034, 8, **N0)
    for q in (-1, 1):                                          # Handläufe vor dem Eingang
        P = [w.xz(s + q * 2.55, e) for e in (.05, 1.25)]
        g.tube('LEdelstahl', [(P[0][0], y0 + .62, P[0][1]), (P[1][0], y0 + .92, P[1][1]), (P[1][0], y0 - .2, P[1][1])], .021, 6, **N0)
    return Op(s, 2 * h, y0 - .3, y1)


H_TURM = 27.0


def turm(g):
    H = H_TURM
    sued, west, nord, ost = waende_um(0, 16.8, -23.2, 0)
    S = [2.0 + 1.0 + 2.7375 * i for i in range(5)]
    ops = []
    for j, (a, b) in enumerate(((9.95, 12.95), (14.94, 17.90), (19.85, 22.90))):
        ops += [rahmen(g, sued, s, a, b, 2.0, 3, 2, raum(i, j)) for i, s in enumerate(S)]
    ops += [luke(g, sued, (p + q) / 2, 25.0, 25.7, q - p) for p, q in ((5.8, 6.75), (7.45, 9.3), (10.05, 10.95))]
    # Saalfenster zwischen Granitpfeilern
    f0, f1, y0, y1 = 1.15, 15.3, 3.55, 8.0
    kanten = [f0]
    for s in S:
        kanten += [s - .82, s + .82]
    kanten.append(f1)
    if lmlib.GROB:
        g.rect(sued, f0, f1, y0, y1, .04, GRAN, age=.3, ash=0)
        for s in S:
            fluegel(g, sued, s - .82, s + .82, 3.65, 7.95, .045, 3, 3, 1)
    else:
        ops.append(Op((f0 + f1) / 2, f1 - f0, y0, y1))
        leibung(g, sued, f0, f1, y0, y1, -.06, .0, GRAN, faces='tb', **N0)
        for p, q in zip(kanten[::2], kanten[1::2]):
            g.box(sued, p, q, y0, y1, -.30, .10, GRAN, faces='flrtb', c=.015, age=.3, ash=0)
        for s in S:
            wangen(g, sued, s - .82, s + .82, 3.65, 7.95, -.30, .02, GRAN, '', **N0)
            g.box(sued, s - .82, s + .82, y0, 3.65, -.30, .06, GRAN, faces='ft', **N0)
            g.box(sued, s - .82, s + .82, 7.95, y1, -.30, .02, GRAN, faces='fb', **N0)
            fluegel(g, sued, s - .82, s + .82, 3.65, 7.95, -.20, 3, 3, 1, mitte=.12, sprosse=.10)
    # Eingang
    tm = 8.38
    ops.append(portal(g, sued, tm))
    for q in (-1, 1):
        ops.append(tief(g, sued, tm + q * 3.25, .44, 1.90, .72, 1, 1, 2))
    g.box(sued, 4.1, 12.8, 2.30, 2.60, 0, 1.60, 'LBetonHell', faces='flrtb', c=0 if lmlib.GROB else .02, age=.35, ash=0)
    if not lmlib.GROB:
        g.box(sued, 4.06, 12.84, 2.58, 2.63, 0, 1.64, 'LSohlblech', faces='flrtb', **N0)
        for q in (-2.6, 0, 2.6):
            x, z = sued.xz(tm + q, .8)
            g.poly('LLampe', [(x + .12 * math.cos(a), 2.294, z + .12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], n=(0, -1, 0), **N0)
        schrift(g, sued, 2.86, 1.30, .27, 'Sächsischer', .035, mat='LEdelstahl', dick=.20, spat=.16)
        schrift(g, sued, 2.68, 1.00, .27, 'Landtag', .035, mat='LEdelstahl', dick=.20, spat=.16)
        # schlichtes Schild ohne Wappenbild
        P = [(1.55, 1.62), (1.55, 1.36), (1.74, 1.23), (1.93, 1.36), (1.93, 1.62)]
        V, N = sued.map(np.array([p[0] for p in P]), np.array([p[1] for p in P]), np.full(5, .035), np.tile([0, 0, 1.0], (5, 1)))
        g.add('LEdelstahl', V, N, np.array(P), [(0, 1, 4), (1, 3, 4), (1, 2, 3)], **N0)
    wand(g, sued, ops, y1=H, sockel=-1.22 if not lmlib.GROB else None)
    # Seiten: geschlossen bis auf Schlitze im Dachraum
    lu = [luke(g, west, s, 25.05, 25.65, .75) for s in (5.2, 11.5, 18.0)] + [luke(g, west, 14.2, 20.6, 22.3, .55), tief(g, west, west.L - 2.3, .35, 1.85, .72, 1, 1, 2)]
    wand(g, west, lu, y1=H, sockel=-1.22 if not lmlib.GROB else None)
    lu = [luke(g, ost, s, 25.05, 25.65, .75) for s in (5.2, 11.5, 18.0)] + [luke(g, ost, 9.0, 20.6, 22.3, .55)]
    wand(g, ost, lu, y1=H, sockel=-1.22 if not lmlib.GROB else None)
    wand(g, nord, [luke(g, nord, s, 25.05, 25.65, .75) for s in (4.0, 8.4, 12.8)], y1=H)
    # Traufe und Walmdach
    U = eck(0, 16.8, -23.2, 0)
    zug(g, 'LTraufe', U, [(0, H - .02), (.45, H + .02), (.45, H + .15), (.41, H + .19), (.12, H + .24)])
    e, y0, y1 = .45, H + .18, 29.35
    f = 8.4 + e
    E = [(-e, y0, -23.2 - e), (-e, y0, e), (16.8 + e, y0, e), (16.8 + e, y0, -23.2 - e)]
    P, Q = (8.4, y1, -23.2 - e + f), (8.4, y1, e - f)
    g.dach('LDach', [E[1], E[2], Q], **N0)
    g.dach('LDach', [E[3], E[0], P], **N0)
    g.dach('LDach', [E[0], E[1], Q, P], **N0)
    g.dach('LDach', [E[2], E[3], P, Q], **N0)
    if not lmlib.FLACH:
        for a, b in ((E[0], P), (E[1], Q), (E[2], Q), (E[3], P), (P, Q)):
            rohr_(g, 'LDachgrat', [a, b], .06, 5)
        for x, z, h in ((4.2, -6.0, 6.0), (12.6, -7.5, 6.0), (8.4, -14.0, 3.2)):
            y = y0 + (y1 - y0) * min(1, (min(x, 16.8 - x, -z, 23.2 + z) + e) / f)
            g.tube('LEisen', [(x, y - .1, z), (x, y + h * .4, z)], .045, 6, **N0)
            g.tube('LEisen', [(x, y + h * .4, z), (x, y + h, z)], .02, 5, **N0)
    if not lmlib.GROB:
        for x in (7.0, 9.6):
            quader(g, 'LSohlblech', x - .3, x + .3, -12.2, -11.6, 28.9, 29.95)
        U = [(3.5, -4.0), (3.5, -19.0), (13.3, -19.0), (13.3, -4.0)]        # Laufsteg am First
        for a, b in zip(U, U[1:] + U[:1]):
            y = y0 + (y1 - y0) * (min(a[0], 16.8 - a[0]) + e) / f
            for h in (.5, 1.0):
                g.tube('LEisen', [(a[0], y + h, a[1]), (b[0], y + h, b[1])], .016, 4, **N0)
            n = 4
            for i in range(n):
                x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
                g.tube('LEisen', [(x, y - .2, z), (x, y + 1.0, z)], .016, 4, **N0)
    g.kol([(0, 0), (16.8, 0), (16.8, -23.2), (0, -23.2)], TIEF, H)
    # Fahnenmasten rechts neben dem Eingang
    if not lmlib.FLACH:
        for i in range(3):
            stuetze(g, 14.25 + 3.52 * i, 2.0 + .32 * i, .045 if not lmlib.GROB else .07, PLATZ - .3, 6.5, 'LMast', 8)


# ---------------------------------------------------------------- Höfe
def hofwand(g, a, b, reihen=HOFREIHEN, step=A, treppen=(), frei=(), rand=1.3, fuss=TIEF):
    """Hofseite: Putz, zweiflüglige Fenster, Kellerschlitze; treppen: Lagen hoher Treppenhausfenster, frei: Abschnitte ohne Fenster"""
    w = Wand([a, b])
    n = max(0, int((w.L - 2 * rand) / step) + 1)
    S = [w.L / 2 + (i - (n - 1) / 2) * step for i in range(n)]
    ops = []
    for i, s in enumerate(S):
        if any(abs(s - t) < 2.0 for t in treppen):
            continue
        for j, (u, v) in enumerate(reihen):
            if any(p <= s <= q and r0 <= u <= r1 for p, q, r0, r1 in frei):
                continue
            ops.append(hoffenster(g, w, s, u, v, raum=raum(i, j)))
        if fuss == TIEF:
            ops.append(luke(g, w, s, -1.55, -1.05, .85))
    # panel kennt nur nebeneinanderliegende Öffnungen: das hohe Treppenhausfenster bekommt einen eigenen Wandabschnitt
    grenzen = [0.0]
    for t in treppen:                                      # Band aus drei Scheiben je Reihe
        u, v = 2.6, 13.6
        if lmlib.GROB:
            fluegel(g, w, t - .95, t + .95, u, v, .01, 3, 8, 2)
        else:
            leibung(g, w, t - .95, t + .95, u, v, -.25, 0, HOF, faces='lrtb', age=.2, ash=0)
            fluegel(g, w, t - .95, t + .95, u, v, -.14, 3, 9, 2, mitte=.07, rand=.06, sprosse=.09)
            wand(g, w, [Op(t, 1.9, u, v)], mat=HOF, s0=t - 1.1, s1=t + 1.1)
            grenzen += [t - 1.1, t + 1.1]
    grenzen.append(w.L)
    for p, q in zip(grenzen[::2], grenzen[1::2]):
        wand(g, w, [o for o in ops if o is not None and p < o.c < q], mat=HOF, s0=p, s1=q, y0=fuss)
    return w


def hoefe(g):
    # großer Hof
    hofwand(g, (70.2, -17.5), (53.2, -17.5), treppen=(3.2,))
    hofwand(g, (41.9, -17.5), (24.9, -17.5), treppen=(12.2,))
    w = Wand([(53.2, -17.5), (41.9, -17.5)])
    S = [w.L * (i + .5) / 4 for i in range(4)]
    wand(g, w, [hoffenster(g, w, s, u, v, raum=raum(i)) for i, s in enumerate(S) for j, (u, v) in enumerate(HOFREIHEN) if j != 1] + [luke(g, w, s, -1.55, -1.05, .85) for s in S], mat=HOF)
    erker(g)
    hofwand(g, (24.9, -17.6), (24.9, -66.8), treppen=(4.2,))
    hofwand(g, (25.0, -66.8), (13.1, -66.8))
    hofwand(g, (13.1, -66.8), (13.1, -70.3), rand=1.0)
    hofwand(g, (13.1, -70.3), (.6, -70.3))
    hofwand(g, (.6, -70.3), (.6, -79.0))
    # Treppenhaus im Halbrund
    P = [(.6, -79.0), (2.5, -79.0), (3.4, -80.3), (3.5, -86.8), (2.3, -88.0), (.6, -88.1)]
    for a, b in zip(P[:-1], P[1:]):
        w = Wand([a, b])
        o = []
        if w.L > 5:
            o = [hoffenster(g, w, w.L / 2 + q, u, v, 1.1, 2) for q in (-1.6, 0, 1.6) for u, v in HOFREIHEN[1:]]
        wand(g, w, o, mat=HOF)
    hofwand(g, (.6, -88.1), (.7, -96.6))
    hofwand(g, (.7, -96.6), (12.1, -96.5))
    hofwand(g, (12.1, -96.5), (12.2, -108.7))
    # Innenhof: seit dem Umbau mit Glas überdeckt, sichtbar bleibt nur das oberste Geschoss
    I = [(15.8, -57.0), (.6, -57.0), (.6, -23.3), (15.8, -23.3)]
    for i in range(4):                                    # im Uhrzeigersinn, damit die Wände in den Hof blicken
        hofwand(g, I[(i + 1) % 4], I[i], HOFREIHEN[4:], fuss=11.2)


def glasdach(g):
    """Glasdach über dem Innenhof: Querträger alle drei Meter, nördliche Hälfte mit weißem Sonnenschutz"""
    x0, x1, z0, z1, y = .6, 15.8, -57.0, -23.3, 11.95
    flaeche(g, 'LDachbahn', x0, x1, z0, z1, y - .10, True, 4.0)
    a, b, n = 2.0, 15.2, 11
    Z = [-56.0 + 3.0 * i for i in range(n)]
    for i, (p, q) in enumerate(zip(Z[:-1], Z[1:])):
        deckel(g, 'LSonnenschutz' if i < 4 else 'LDachglas', eck(a, b, p, q), y)
    if lmlib.FLACH:
        return
    zug(g, 'LAlu', eck(a, b, Z[0], Z[-1]), [(0, y - .1), (.05, y - .1), (.05, y + .10), (-.08, y + .10), (-.08, y)])
    for z in Z[1:-1]:
        quader(g, 'LAlu', a, b, z - .07, z + .07, y, y + .16, weite=99)
    if not lmlib.GROB:
        for i in range(1, 9):
            x = a + (b - a) * i / 9
            quader(g, 'LAlu', x - .03, x + .03, Z[0], Z[-1], y, y + .07, weite=99)


def erker(g):
    """verglaster Sitzungsraum im ersten Obergeschoss über dem Hof"""
    x0, x1, z0, z1, y0, y1 = 41.9, 53.2, -20.7, -17.5, 2.75, 5.95
    s, w, n, o = waende_um(x0, x1, z0, z1)
    deckel(g, 'LStahl', eck(x0, x1, z0, z1), y0, False)
    deckel(g, 'LDachbahn', eck(x0 - .1, x1 + .1, z0 - .1, z1), y1 + .22)
    for q in (w, n, o):
        k = 4 if q is n else 1
        g.rect(q, 0, q.L, y0, y0 + .32, .0, 'LStahl', **N0)
        g.rect(q, 0, q.L, y1 - .02, y1 + .22, .06, 'LAlu', **N0)
        R = [y0 + .32, y0 + 1.20, y0 + 2.10, y1 - .02]
        for i in range(k):
            a, b = q.L * i / k, q.L * (i + 1) / k
            for u, v in zip(R[:-1], R[1:]):
                g.scheibe_raum(q, a + .03, b - .03, u + .03, v - .03, -.03 if not lmlib.GROB else .0, 1)
        if lmlib.GROB:
            continue
        g.rect(q, 0, q.L, y0 + .3, y1, -.05, 'LStahl', **N0)
        for i in range(k + 1):
            t = min(q.L - .03, max(.03, q.L * i / k))
            g.box(q, t - .03, t + .03, y0 + .3, y1, -.05, .03, 'LStahl', faces='flr', **N0)
            if k > 1 and i < k:                            # Lüftungsflügel mit weißem Rahmen
                a, b = t + .10, t + 1.55
                g.sweep('LFenster', [(a, R[1] + .06), (a, R[2] - .06), (b, R[2] - .06), (b, R[1] + .06)], [(0, -.03), (0, .03), (-.07, .03), (-.07, -.03)], w=q, plane='v', closed=True, smooth=False, **N0)
        for y in R[1:3]:
            g.box(q, 0, q.L, y - .03, y + .03, -.05, .03, 'LStahl', faces='ftb', **N0)


# ---------------------------------------------------------------- Dächer
def daecher(g):
    """Flache Blechdächer mit weitem Traufbrett auf der Wandkrone. Nur der Ostflügel hat am Platz ein zurückgesetztes Attikaband"""
    T, e, y0 = TH, .30, TH + .13
    # Ostflügel: Süd steht die Dachkante auf dem Attikaband, Nord liegt die Traufe wie an den Höfen auf der Wand
    x0, x1, zs, za, zf, zn, yf, ya, yk = 16.8, 70.2, -3.7, -4.9, -10.8, -17.5, 17.62, 15.92, 15.80
    w = Wand([(x0, za), (x1, za)])
    deckel(g, 'LDachrinne', eck(x0, x1, za, zs), TF + .02)
    g.rect(w, 0, w.L, TF, yk, 0, 'LAttika', **N0)
    if not lmlib.FLACH:
        for i in range(19):
            s = SP + AP * i
            if lmlib.GROB:
                g.rect(w, s - .28, s + .28, 15.36, 15.70, .02, 'LAlu', **N0)
                continue
            g.sweep('LAlu', [(s - .24, 15.38), (s - .24, 15.70), (s + .24, 15.70), (s + .24, 15.38)], [(.05, 0), (.05, .05), (0, .05), (0, .0)], w=w, plane='v', closed=True, smooth=False, **N0)
            g.rect(w, s - .24, s + .24, 15.38, 15.70, .012, 'LSchatten', **N0)
    g.sweep('LTraufe', [(x0, za), (x1, za)], [(0, yk - .02), (e, yk), (e, yk + .10), (0, yk + .14)], smooth=False, **N0)
    g.dach('LDach', [(x0, ya, za + e), (x1, ya, za + e), (x1, yf, zf), (x0, yf, zf)], **N0)
    g.dach('LDach', [(x1, y0, zn - e), (x0, y0, zn - e), (x0, yf, zf), (x1, yf, zf)], **N0)
    g.poly(PUTZ, [(x1, TF, zs), (x1, TF, zn), (x1, T, zn), (x1, yf, zf), (x1, ya, za + e), (x1, TF, za)], n=(1.0, 0, 0), age=.35, ash=0)
    G = [[(x0, yf, zf), (x1, yf, zf)]]
    g.kol(eck(x0, x1, zn, zs), TIEF, T)

    def zelt(x0, x1, z0, z1, richtung, a, b, f, nord=True):
        """Satteldach mit Firsthöhe f; a, b: Art der Enden (kleine und große Koordinate): walm, giebel oder lauf (läuft in ein anderes Dach)"""
        lang = richtung == 'x'
        m, h = ((z0 + z1) / 2, (z1 - z0) / 2 + e) if lang else ((x0 + x1) / 2, (x1 - x0) / 2 + e)
        L0, L1 = (x0, x1) if lang else (z0, z1)
        L0, L1 = L0 - (e if a == 'walm' else 0), L1 + (e if b == 'walm' else 0)
        F0, F1 = L0 + (h if a == 'walm' else 0), L1 - (h if b == 'walm' else 0)
        P = (lambda l, q, y: (l, y, m + q)) if lang else (lambda l, q, y: (m + q, y, l))
        for q in (-h, h) if nord else (h,):
            g.dach('LDach', [P(L0, q, y0), P(L1, q, y0), P(F1, 0, f), P(F0, 0, f)], **N0)
        for art, l, k in ((a, L0, F0), (b, L1, F1)):
            if art == 'walm':
                g.dach('LDach', [P(l, -h, y0), P(l, h, y0), P(k, 0, f)], **N0)
                G.extend([[P(l, -h, y0), P(k, 0, f)], [P(l, h, y0), P(k, 0, f)]])
            elif art == 'giebel':
                n = (-1.0 if l == L0 else 1.0)
                g.poly(HOF, [P(l, -h, y0 - .1), P(l, h, y0 - .1), P(l, 0, f)], n=(n, 0, 0) if lang else (0, 0, n), age=.35, ash=0)
        G.append([P(F0, 0, f), P(F1, 0, f)])
        g.kol(eck(x0, x1, z0, z1), TIEF, T)

    zelt(-8.2, .6, -108.8, -5.6, 'z', 'lauf', 'walm', 17.65)
    zelt(15.8, 24.95, -66.8, -10.8, 'z', 'walm', 'lauf', 17.42)
    zelt(-8.2, 12.2, -108.75, -96.55, 'x', 'walm', 'giebel', 17.65)
    # Querflügel: an seiner Nordostecke springt die Wand zurück, die Nordfläche hat dort eine Stufe
    zelt(-3.8, 20.4, -70.3, -57.0, 'x', 'lauf', 'lauf', 17.52, nord=False)
    m, h = -63.65, 6.65 + e
    v = lambda x, z: (x, 17.52 + (y0 - 17.52) * (m - z) / h, z)
    g.dach('LDach', [v(-3.8, m - h), v(13.1 + e, m - h), v(13.1 + e, m), v(-3.8, m)], **N0)
    g.dach('LDach', [v(13.1 + e, -66.8 - e), v(20.4, -66.8 - e), v(20.4, m), v(13.1 + e, m)], **N0)
    g.poly(HOF, [v(13.1 + e, m - h), v(13.1 + e, -66.8 - e), (13.1 + e, y0 - .1, -66.8 - e), (13.1 + e, y0 - .1, m - h)], n=(1.0, 0, 0), age=.35, ash=0)
    # Dach über dem Treppenhaus im Halbrund
    B = [(.6, -78.7), (2.65, -78.7), (3.7, -80.2), (3.8, -86.9), (2.45, -88.35), (.6, -88.4)]
    O = [(x, y0, z) for x, z in B]
    F, K = (-3.2, 17.44, -83.5), (.7, 17.0, -83.5)
    g.dach('LDach', [O[0], O[1], K, F], **N0)
    g.dach('LDach', [O[4], O[5], F, K], **N0)
    for a, b in zip(O[1:4], O[2:5]):
        g.dach('LDach', [a, b, K], **N0)
    G += [[F, K], [K, O[1]], [K, O[4]]]
    if not lmlib.FLACH:
        for a, b in G:
            rohr_(g, 'LDachgrat', [a, b], .06, 5)
    # Traufbrett um den ganzen Grundriss, außen wie in den Höfen, der Turm bleibt frei. Am Platz liegt es tiefer
    prof = lambda t: [(0, t - .03), (e - .02, t - .01), (e, t + .01), (e, t + .12), (e - .03, t + .15), (0, t + .16)]
    g.sweep('LTraufe', [(16.8, -3.7), (70.2, -3.7)], prof(TF), smooth=False, **N0)
    AUSSEN = [(70.2, -17.5), (24.9, -17.6), (25, -66.8), (13.1, -66.8), (13.1, -70.3), (.6, -70.3), (.6, -79), (2.5, -79), (3.4, -80.3), (3.5, -86.8), (2.3, -88), (.6, -88.1),
              (.7, -96.6), (12.1, -96.5), (12.2, -108.7), (-8.2, -108.8), (-8.2, -5.6), (0, -5.6)]
    g.sweep('LTraufe', AUSSEN, prof(T), smooth=False, **N0)
    P = [(15.8, -57.0), (.6, -57.0), (.6, -23.3), (15.8, -23.3)]
    P = P if flaeche2(P) > 0 else P[::-1]
    g.sweep('LTraufe', P, prof(T), closed=True, smooth=False, **N0)
    g.kol([(.6, -79.0), (.6, -88.1), (3.5, -86.8), (3.4, -80.3)], TIEF, T)
    if not lmlib.GROB:
        for x, z, y in ((68.2, -12.6, 17.0), (9.0, -101.2, 17.2), (10.6, -101.2, 17.2), (-5.7, -61.0, 16.8), (-5.7, -49.0, 16.8)):
            quader(g, 'LSchlot', x - .40, x + .40, z - .30, z + .30, y, y + 1.35)
            quader(g, 'LSohlblech', x - .46, x + .46, z - .36, z + .36, y + 1.35, y + 1.43)


def hoehe(x, z, y):
    """Fotomaße der Fassaden auf amtliche Höhen: Turm, Platzfront und die übrigen Wände mit höher liegender Traufe"""
    turm = (x > -1.0) & (x < 17.3) & (z > -23.7) | (z > -.5)
    platz = (x >= 17.3) & (z > -8.0)
    a = np.interp(y, [TIEF, -1.5, .44, 1.90, 2.30, 2.60, 3.55, 8.0, 9.95, 12.95, 14.94, 17.90, 19.85, 22.90, 25.0, 25.7, H_TURM, 40.0],
                  [TIEF, -1.80, .25, 1.72, 2.05, 2.37, 3.40, 7.88, 9.97, 13.04, 15.04, 18.18, 20.21, 23.48, 25.92, 26.63, 28.28, 28.28 + 1.06 * (40.0 - H_TURM)])
    b = np.interp(y, [TIEF, -1.5, TRAUFE, 20.0], [TIEF, -1.80, TF, 20.4])
    c = np.interp(y, [TIEF, -1.7, 12.1, TRAUFE, 20.0], [TIEF, -1.90, 12.41, TH, 21.0])
    return np.where(turm, a, np.where(platz, b, c))


def bau():
    g = Geo()
    platzseite(g)
    devrient(g)
    nordkopf(g)
    suedwest(g)
    turm(g)
    hoefe(g)
    strecken(g, hoehe)
    glasdach(g)
    daecher(g)
    return an_ort(g, MITTE)


def strahler():
    # Lampen unter den Vordächern und in den Toren
    L = [((8.38 + q, 2.0, .8), 60) for q in (-2.6, 0, 2.6)]
    return lampen_ort(L, MITTE)
