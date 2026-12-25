"""Kraftwerk Mitte: die ehemalige Direktorenvilla am Wettiner Platz und der flache Glas- und Klinkerbau des Cafés davor.

Maße: Umriss aus LoD2, Risalite aus dem Laserscan (dort 5,7 m breit), Fassade aus einem entzerrten Foto von Südosten vor der Sanierung, Farben
der sanierten Villa und die Glasfront des Cafés aus einem Foto vom 25. Juli 2026. Das LoD2 und das ältere Foto zeigen die Traufe bei 12,3, der
Laserscan 15,0; ein Luftbild vom Frühjahr 2021 zeigt den Bau des neuen Mauerkranzes: Die Villa ist um ein Geschoss aufgestockt.
Angenommen: Fenster des neuen Geschosses (kein Foto), Erdgeschoss der Südseite hinter dem Café, West- und Nordseite in der Teilung der
Süd- und Ostseite, Hofseite des Cafés nach einem kleinen Abendbild vereinfacht.
Schriftzüge und Tafeln fehlen mit Absicht.
"""
import kwlib
from kwlib import *
from mitte import fen, sims, rohr

MITTE = (-493.0, -312.0)
INFO = dict(file='villa.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=-1.03, ao_weite=5.0, zelle=60.0, teilhoehe=400.0, notes='Kraftwerk Mitte, Villa und Café')
ERDE = -1.7
P_, S_, H_ = 'KPutzV', 'KSimsV', 'KRahmenG'
SW, SO, NO, NW = (-499.6, -300.9), (-484.9, -305.8), (-492.9, -329.6), (-507.5, -324.8)
ALT, NEU = 11.95, 14.60                                                    # Unterkante der alten und der neuen Traufe


def ost(a, t=0.0):
    """Punkt der Ostfront: a Meter von der Südostecke nach Norden, t Meter zurückgesetzt"""
    e = np.array([NO[0] - SO[0], NO[1] - SO[1]])
    e /= np.hypot(*e)
    return (SO[0] + e[0] * a + e[1] * t, SO[1] + e[1] * a - e[0] * t)


def versatz(P, d):
    """Grundriss (von außen gesehen von links nach rechts) um d nach außen versetzt, Ecken auf Gehrung"""
    P, R = [np.array(p, float) for p in P], []
    for i in range(len(P)):
        n = []
        for a, b in ((P[i - 1], P[i]), (P[i], P[(i + 1) % len(P)])):
            t = (b - a) / np.hypot(*(b - a))
            n.append(np.array([-t[1], t[0]]))
        R.append(tuple(P[i] + (n[0] + n[1]) * d / (1 + n[0] @ n[1])))
    return R


def quader_ecke(g, w, s0, s1, y0, y1, links):
    """Eckquaderung: lange und kurze Steine im Wechsel; links = die Hauskante liegt bei s0"""
    if lmlib.GROB:
        g.rect(w, s0, s1, y0, y1, .02, S_, **N0)
        return
    n = max(1, int(round((y1 - y0) / .46)))
    h = (y1 - y0) / n
    for i in range(n):
        k = (s1 - s0) * (1.0 if i % 2 == 0 else .68)
        a, b = (s0, s0 + k) if links else (s1 - k, s1)
        g.box(w, a, b, y0 + h * i + .025, y0 + h * (i + 1) - .025, 0, .055, S_, faces='flrtb', **N0)


def fassade(g, w, achsen, ovale=(), ecken=(True, True), erd=True):
    """drei alte Geschosse mit Gewänden und Verdachungen, darüber das neue"""
    O, e = [], .02
    for c in achsen:
        if erd:
            b = Op(c, 1.05, .85, 2.62, 'arch')
            g.fenster(w, b, .24, mat=S_, glas='GlasHaus', cols=2, rows=3, bar=.04, rahmen=.08, holz=H_, **N0)
            O.append(b)
            if not lmlib.GROB:
                g.sweep(S_, Op(c, 1.45, .85, 2.62, 'arch').contour(w.ds), [(0, 0), (0, .05), (-.20, .05)], w=w, plane='v', closed=False, smooth=False, **N0)
        for u, o, dach_, t in ((5.02, 7.27, 7.72, .22), (9.27, 11.06, 11.40, .20)):
            O.append(fen(g, w, c, .98, u, o, cols=2, rows=3, dep=.24, mat=S_, holz=H_))
            if lmlib.FLACH:
                continue
            for a, b_, y0, y1 in ((c - .72, c - .49, u - .10, o + .23), (c + .49, c + .72, u - .10, o + .23), (c - .49, c + .49, o, o + .23)):
                g.box(w, a, b_, y0, y1, 0, .055, S_, faces='flrtb', **N0)
            g.box(w, c - .92, c + .92, dach_, dach_ + .10, 0, t, S_, faces='flrtb', **N0)      # Verdachung
            g.box(w, c - .80, c + .80, dach_ - .12, dach_, 0, t * .55, S_, faces='flrb', **N0)
            g.box(w, c - .80, c + .80, u - .20, u - .06, 0, .14, S_, faces='flrtb', **N0)
            if u < 6:
                g.box(w, c - .10, c + .10, o + .02, dach_ - .10, 0, .12, S_, faces='flr', **N0)  # Schlussstein
        O.append(fen(g, w, c, .98, 12.95, 14.0, cols=2, rows=1, dep=.24, mat=P_, holz=H_))
    for c in ovale:
        for h, m in ((1.28, 6.80), (.80, 10.56)):
            o = Op(c, .46 if h > 1 else .44, m - h / 2, m + h / 2, 'oval')
            g.fenster(w, o, .18, frame=[(.10, 0), (.10, .04), (0, .04)], mat=S_, glas='GlasHaus', cols=1, rows=1, holz=H_, **N0)
            O.append(o)
    g.panel(w, 0, w.L, ERDE, NEU, O, 0, P_, **N0)
    for links, s0, s1 in ((True, 0, .72), (False, w.L - .72, w.L)):
        if ecken[0 if links else 1]:
            for y0, y1 in ((.85, 3.70), (4.0, 8.58), (8.9, ALT - .27)):
                quader_ecke(g, w, s0, s1, y0, y1, links)


def villa(g):
    fassade(g, wand(SW, SO), (3.82, 7.17, 10.64))
    a, b, t = 5.7, 19.4, .84
    fassade(g, wand(ost(0), ost(a)), (2.65,))
    m = wand(ost(a, t), ost(b, t))
    fassade(g, m, (2.2, 6.85, 11.5), ovale=(4.52, 9.18), ecken=(False, False))
    fassade(g, wand(ost(b), ost(25.1)), (3.05,))
    for p, q in ((ost(a), ost(a, t)), (ost(b, t), ost(b))):
        w = wand(p, q)
        g.rect(w, 0, w.L, ERDE, 15.0, 0, S_, **N0)
    fassade(g, wand(NO, NW), (3.9, 7.68, 11.46))
    fassade(g, wand(NW, SW), (2.65, 7.9, 12.55, 17.2, 22.45))
    for w, s in ((m, .25), (m, m.L - .25)):
        rohr(g, w, s, 14.6)
    P = [SW, SO, ost(a), ost(a, t), ost(b, t), ost(b), NO, NW]
    # Sockel, Gesimse und Traufe laufen um das ganze Haus, die Ecken auf Gehrung
    K = [punkt(p) for p in P]
    g.sweep('KSteinH', K, [(.09, ERDE), (.09, -.05), (0, -.05)], closed=True, smooth=False, **N0)
    for y0, y1, d in ((.68, .82, .06), (3.72, 3.98, .14), (4.70, 4.80, .05), (8.60, 8.88, .16), (9.00, 9.08, .05), (ALT - .25, ALT, .20), (ALT, ALT + .18, .34)):
        if d > lmlib.GROB:
            g.sweep(S_, K, [(0, y0), (d, y0), (d, y1), (0, y1)], closed=True, smooth=False, **N0)
    g.sweep(P_, K, [(0, NEU), (.40, NEU + .06), (.40, NEU + .20)], closed=True, smooth=False, **N0)
    g.sweep('KBlechG', K, [(.40, NEU + .20), (.48, NEU + .20), (.48, 15.0), (.36, 15.0)], closed=True, smooth=False, **N0)
    R = versatz(P, .37)
    g.poly('KDach', [(punkt(p)[0], 15.0, punkt(p)[1]) for p in R], n=(0, 1, 0), **N0)
    for x, z in ((-496.5, -313.0), (-493.6, -321.5)):
        kasten(g, (x, z), (.3, .95), .9, .7, 14.95, 15.5, 'KBlechG')
    if not lmlib.GROB:
        g.kol([punkt(p) for p in P], ERDE, 15.0)


# ---------------------------------------------------------------- Café
A, B, C, D, E, F_, G_, H2 = (-494.3, -297.9), (-486.8, -300.5), (-488.3, -304.7), (-484.9, -305.8), (-481.6, -296.0), (-490.8, -292.6), (-491.6, -294.7), (-493.0, -294.2)


def cafe(g):
    T, K = 2.30, 'KKlinkerB'
    # Straßenseite: dunkler Klinker, Ausgabefenster und ein schmales Oberlicht
    w = wand(E, D)
    O = []
    for a, b, u, o, c in ((1.66, 3.18, .28, 1.58, 2), (3.24, 4.18, .34, 1.58, 2), (6.95, 8.95, 1.20, 1.58, 3)):
        f = Op((a + b) / 2, b - a, u, o)
        g.fenster(w, f, .16, mat=K, glas='GlasHaus', cols=c, rows=2 if u < 1 else 1, bar=.05, rahmen=.07, holz='KStahlF', **N0)
        O.append(f)
    g.panel(w, 0, w.L, ERDE, T, O, 0, K, **N0)
    g.box(w, 1.5, 4.3, .12, .26, 0, .22, K, faces='flrtb', **N0)
    # Südfront: Stahl und Glas über einer geputzten Brüstung, die Tür im dritten Feld
    w = wand(F_, E)
    x, k = [0.0], (w.L - .95) / 6
    for d in (k, k, k, .95, k, k, k):
        x.append(x[-1] + d)
    u, o = .22, 2.12
    for i, (a, b) in enumerate(zip(x[:-1], x[1:])):
        if i == 3:
            g.rect(w, a, b, -1.0, 1.35, -.10, 'KGlasD', **N0)
            g.rect(w, a, b, ERDE, -1.0, 0, 'KPutzD', **N0)
            g.box(w, a, b, 1.35, 1.42, -.10, .02, 'KStahlF', faces='ftb', **N0)
        else:
            g.rect(w, a, b, ERDE, u, 0, 'KPutzD', **N0)
            g.rect(w, a, b, u, 1.78, -.06, 'GlasHaus', **N0)
        g.rect(w, a, b, 1.42 if i == 3 else 1.78, o, -.06, 'KGlasstein', **N0)
        if not lmlib.GROB:
            for y in np.linspace(u, o, 7)[0 if i != 3 else 5:]:
                g.box(w, a, b, y - .018, y + .018, -.06, .0, 'KStahlF', faces='ftb', **N0)
            if i != 3:
                m = (a + b) / 2
                g.box(w, m - .02, m + .02, u, o, -.06, .01, 'KStahlF', faces='flr', **N0)
    for s in x:
        s = min(max(s, .05), w.L - .05)
        g.box(w, s - .05, s + .05, -1.1, o, -.06, .04, 'KStahlF', faces='flr', **N0)
    g.rect(w, 0, w.L, o, T, 0, 'KStahlP', **N0)
    if not lmlib.GROB:                                                     # Ablagebretter vor den Pfosten
        for s in (x[1], x[2], x[5]):
            g.box(w, s - .55, s + .55, u + .02, u + .06, 0, .32, 'KStahlF', **N0)
    rohr(g, w, .12, 2.2)
    for a, b in ((G_, F_), (H2, G_), (A, H2)):
        w = wand(a, b)
        g.rect(w, 0, w.L, ERDE, T, 0, 'KPutzBe', **N0)
    # Hofseite: Sprossenfenster und Tür
    w = wand(B, A)
    t = Op(2.2, 1.1, -.95, 1.45)
    f = Op(4.9, 2.9, -.05, 1.55)
    g.fenster(w, t, .15, mat='KPutzBe', glas='GlasHaus', cols=2, rows=4, holz='KStahlF', sill=False, **N0)
    g.fenster(w, f, .15, mat='KPutzBe', glas='GlasHaus', cols=5, rows=4, holz='KStahlF', **N0)
    g.panel(w, 0, w.L, ERDE, T, [t, f], 0, 'KPutzBe', **N0)
    w = wand(C, B)
    g.rect(w, 0, w.L, ERDE, T, 0, K, **N0)
    w = wand(D, C)
    g.rect(w, 0, w.L, ERDE, T, 0, K, **N0)
    # flache Dachplatte mit Überstand
    R = [A, H2, G_, F_, E, D, C, B]
    c = np.array([-487.5, -298.8])
    aus = {E: (.35, .78), F_: (-.30, .62), D: (.48, -.10), H2: (-.25, .35), A: (-.45, -.15), G_: (-.45, .30)}
    Q_ = [tuple(np.array(p) + np.array(aus.get(p, (0, 0)))) for p in R]
    for a, b in zip(Q_, Q_[1:] + Q_[:1]):
        w = wand(a, b)
        g.rect(w, 0, w.L, T, 2.47, 0, 'KBlechG', **N0)
    g.poly('KDach', [(punkt(p)[0], 2.47, punkt(p)[1]) for p in Q_], n=(0, 1, 0), **N0)
    g.poly('KStahlP', [(punkt(p)[0], T, punkt(p)[1]) for p in Q_], n=(0, -1, 0), **N0)
    # Torpfeiler und offener Torflügel an der Einfahrt
    d = np.array(E) - np.array(F_)
    kasten(g, (-480.2, -294.7), d, .98, .55, ERDE, .98, K)
    kasten(g, (-480.2, -294.7), d, 1.08, .65, .98, 1.06, 'KBlechG')
    if not lmlib.GROB:
        d /= np.hypot(*d)
        a = np.array(punkt((-480.2, -294.7))) - d * .55 + np.array([-d[1], d[0]]) * .25
        for i in range(17):
            p = a - d * .155 * i
            stab(g, (p[0], -.90, p[1]), (p[0], .85, p[1]), .022 if 0 < i < 16 else .04, 'KTorD', 4)
        for y in (-.75, .0, .72):
            q = a - d * .155 * 16
            stab(g, (a[0], y, a[1]), (q[0], y, q[1]), .028, 'KTorD', 4)
        g.kol([punkt(p) for p in R], ERDE, 2.4)


def bau():
    kwlib.ORT[:] = MITTE
    g = Geo()
    villa(g)
    cafe(g)
    return g
