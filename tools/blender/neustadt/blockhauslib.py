"""Blockhaus (Neustädter Wache, heute Archiv der Avantgarden): gemeinsame Maße, Achsen, Rustika, Giebel, Gauben der drei Teilmodelle.

Rahmen: Ursprung in der Mitte des Quadratbaus, x = u (Ostsüdost, zur Brückenrampe), z = v (Südsüdwest, zur Elbe), y = Höhe im Spiel.
Seiten: 0 Neustädter Markt, 1 Brückenrampe, 2 Elbe, 3 Westnordwest. Auf jeder Seite ist s = 0 die Mittelachse, s läuft von außen gesehen von
links nach rechts, d = 0 ist die Vorderkante des Sockels unter den Mittelpilastern.

Belegt: Grundriss mit allen Vorsprüngen aus LoD2 (DESNATPU1000D6fB), Höhen aus einem gemeinsamen Ausgleich von drei Fotos (Markt nah, Markt
mit langer Brennweite, Elbseite), mittlerer Fehler ein Bildpunkt, rund ±0,10 m; Schornsteine und Dachaufbau aus dem Luftbild. Beschriftung
links vom Eingang nach Foto. Angenommen: die dritte Tür der Vorhalle, Einbauten im Lichthof hinter dem Dach, Verteilung der hellen
Ersatzsteine, Räume hinter den Fenstern. Weggelassen: aufblasbare Kunstaktion und Buchstaben auf den Pilastern zur Eröffnung im Mai 2024.
"""
import kanzleilib
from kanzleilib import *
strahler = lambda: []                                         # die Elbfluter der Staatskanzlei gelten hier nicht

OX, OZ, YAW = 744.811, -770.790, -30.024
HU, HV = 16.25, 16.13                                       # halbe Seitenlängen in der Flucht der Mittelpilaster
HALB = [HU, HV, HU, HV]
M, E, R, W = -.08, -.36, -.39, -.68                         # Flucht: Mittelpilaster, Seiten- und Eckpilaster, Rücklage der Mitte, Wand
A1, A2 = 6.42, 11.84                                        # Fensterachsen neben der Mitte
ACHSEN = (-A2, -A1, 0.0, A1, A2)
NT = [.18, .46, .18, .31]                                   # Tiefe der Bogennischen je Seite
UNTEN, ABS, SO, HA, FR = -3.7, -.17, 1.01, 11.68, 12.44     # Unterkante, Sockelabsatz, Sockel, Halsring, Unterkante Hängeplatte
KA, RI, RA = 5.51, 1.59, 1.97                               # Kämpferhöhe, lichter und äußerer Halbmesser der Bogennischen
SCHICHT = 19                                                # Lagen der Rustika zwischen Sockel und Halsring
FIRST, FI = 19.70, 7.71                                     # Firsthöhe und ihr Abstand von der Flucht
DACH = [(-.06, 12.84), (.75, 13.33), (1.75, 14.08), (FI, FIRST)]     # Dachlinie: Abstand nach innen, Höhe
ALT_ = [.26, .32, .50, .46]                                 # Patina je Seite: am Markt viel Neues, Elbe und Westen dunkler
HOLZ, KU, ZIEGEL, KAPPE = 'FensterRotbraun', 'KupferBraun', 'Biber', 'Kupfer'
HALLE = 8.45                                                # halbe Breite der Vorhalle
ARCHIV = 5                                                  # Räume hinter den Fenstern

HALS = [(-.02, 11.66), (.02, 11.68), (.03, 11.71), (.075, 11.74), (.075, 11.79), (.02, 11.82), (-.02, 11.83)]
KAPIT = [(-.02, 12.26), (.02, 12.28), (.03, 12.32), (.09, 12.38), (.12, 12.40), (.12, 12.46)]
KRONE = [(-.40, 12.44), (.26, 12.44), (.26, 12.40), (.29, 12.40), (.29, 12.62), (.32, 12.64), (.36, 12.70), (.42, 12.76), (.42, 12.80), (-.45, 12.88)]
SOCKEL = [(.15, UNTEN), (.15, ABS - .03), (.12, ABS), (.08, ABS + .02), (.08, .85), (.10, .87), (.13, .91), (.13, .95), (.06, .99), (.02, SO), (-.03, SO + .01)]
KAEMPFER = [(0, 5.25), (.02, 5.27), (.02, 5.31), (.04, 5.33), (.09, 5.40), (.12, 5.42), (.12, 5.49), (.10, 5.51), (-.02, 5.52)]


def info(datei, notiz, **k):
    return dict({"file": datei, "x": OX, "z": OZ, "y": 0.0, "yaw": YAW, "teilhoehe": 60.0, "zelle": 34.0, "boden": -.2, "grobfig": 420, "notes": notiz}, **k)


def ansicht(kam, ziel, fov=60, sonne=(200, 35)):
    a, b = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
    w = lambda p: (OX + a * p[0] + b * p[2], p[1], OZ - b * p[0] + a * p[2])
    return (w(kam), w(ziel), fov, sonne)


# ---------------------------------------------------------------- Wände
class Front(Wand):
    """Wand, deren Laufkoordinate in der Mitte null ist"""

    def __init__(self, a, b):
        super().__init__([a, b])
        self.h = self.L / 2

    def at(self, s):
        return super().at(np.asarray(s, float) + self.h)

    def vor(self, d):
        """parallele Wand im Abstand d"""
        return Front(self.xz(-self.h, d), self.xz(self.h, d))

    def gegen(self, d=0.0):
        """dieselbe Fläche von innen gesehen: s und d kehren ihr Vorzeichen um"""
        return Front(self.xz(self.h, d), self.xz(-self.h, d))


SEITE = [Front((HU, -HV), (-HU, -HV)), Front((HU, HV), (HU, -HV)), Front((-HU, HV), (HU, HV)), Front((-HU, -HV), (-HU, HV))]


def ecke_(i):
    """s der einspringenden Hausecke: dort trifft die Wandflucht der Nachbarseite"""
    return HALB[i] + W


def flucht(c):
    return R if c == 0 else W


def plan(i, nischen=(), t=0.0):
    """Grundriss einer Seite von Ecke zu Ecke als (s, d); nischen = Achsen, deren Bogennische den Umriss einzieht"""
    C = ecke_(i)
    re = [(2.1, R), (2.1, M), (3.72, M), (3.72, R), (4.55, R), (4.55, W), (8.49, W), (8.49, E), (9.77, E), (9.77, W), (13.86, W), (13.86, E), (C, E), (C, W)]
    P = [(-s, d) for s, d in re[::-1]] + re
    for c in nischen:
        f = flucht(c)
        k = next(j for j, p in enumerate(P) if p[0] > c)
        P[k:k] = [(c - RI, f), (c - RI, f - t), (c + RI, f - t), (c + RI, f)]
    return P


def zufall(seed, alt, streu=.13, hell=.25, dunkel=.12):
    """Patina von Stein zu Stein: helle Ersatzsteine und schwarz verkrustete zwischen mittleren"""
    r = np.random.default_rng(seed)

    def f():
        q = r.random()
        return float(r.uniform(.03, .14) if q < hell else r.uniform(.72, .92) if q > 1 - dunkel else np.clip(r.normal(alt, streu), .05, .8))
    f.r = r
    return f


def rustika_(g, w, s0, s1, dw0, d, dw1, al, y0=SO, y1=HA, n=SCHICHT, mitte=.35):
    """Pilaster aus gebänderten Quadern: jede Lage ein Steinkranz mit V-Fugen; dw0, dw1 = Flucht links und rechts (None = keine Wange)"""
    if lmlib.GROB:
        u = g.uvs
        g.uvs = .46 / ((y1 - y0) / n)
        f = ('l' if dw0 is not None else '') + ('r' if dw1 is not None else '')
        g.box(w, s0, s1, y0, y1, min(q for q in (dw0, dw1, d - .3) if q is not None), d, faces='f' + f, age=ALT, ash=1)
        g.uvs = u
        return
    h = (y1 - y0) / n
    for k in range(n):
        a, b = y0 + k * h, y0 + (k + 1) * h
        pr = [(-.035, a), (-.035, a + .007), (0, a + .028), (0, b - .028), (-.035, b - .007), (-.035, b)]
        m = s0 + (s1 - s0) * float(al.r.uniform(.3, .7)) if s1 - s0 > 1 and al.r.random() < mitte else None
        li = [(s0, dw0)] if dw0 is not None else []
        re = [(s1, dw1)] if dw1 is not None else []
        if m is None:
            g.sweep('Stone', li + [(s0, d), (s1, d)] + re, pr, w=w, smooth=False, age=al(), ash=0)
        else:
            g.sweep('Stone', li + [(s0, d), (m, d)], pr, w=w, smooth=False, age=al(), ash=0)
            g.sweep('Stone', [(m, d), (s1, d)] + re, pr, w=w, smooth=False, age=al(), ash=0)


def pilaster_(g, i, al):
    """alle Rustikaglieder einer Seite"""
    w, C = SEITE[i], ecke_(i)
    for q in (-1, 1):
        def z(a, b, da, d, db):
            """Glied zwischen den Beträgen a < b; da innen, db außen"""
            if q > 0:
                rustika_(g, w, a, b, da, d, db, al)
            else:
                rustika_(g, w, -b, -a, db, d, da, al)
        z(2.1, 3.72, R, M, R)
        z(3.72, 4.55, None, R, W)
        z(8.49, 9.77, W, E, W)
        z(13.86, C, W, E, W)


def fries_(g, i, alt):
    """Halsring, Fries und Kapitellprofil laufen um alle Vorsprünge"""
    w, P = SEITE[i], plan(i)
    g.sweep('Stone', P, HALS, w=w, age=alt + .1, ash=0)
    g.sweep('Stone', P, [(0, 11.80 if not lmlib.FLACH else HA - .02), (0, FR + .02)], w=w, smooth=False, age=alt - .06, ash=1)      # der Halsring entfällt in der Weitstufe
    g.sweep('Stone', P, KAPIT, w=w, age=alt + .14, ash=0)


def sockel_(g, i, alt, offen=(), innen=1.4, rb=RI):
    """Sockel mit Absatz und Deckprofil; offen = Achsen der offenen Bögen, dort läuft er in die Laibung hinein"""
    w = SEITE[i]
    P = plan(i, [c for c in ACHSEN if c not in offen], NT[i])
    st = [P]
    for c in offen:
        f = flucht(c)
        q = st.pop()
        st += [[p for p in q if p[0] < c] + [(c - rb, f), (c - rb, f - innen)], [(c + rb, f - innen), (c + rb, f)] + [p for p in q if p[0] > c]]
    for q in st:
        g.sweep('Stone', q, SOCKEL, w=w, age=alt, ash=1)
    if lmlib.GROB:
        return
    al = zufall(70 + i, alt, .16, .15, .35)                 # einzelne Werkstücke vor den Pilastern, viele davon schwarz
    C = ecke_(i)
    for a, b, d in ((2.1, 3.72, M), (8.49, 9.77, E), (13.86, C, E)):
        for q in (-1, 1):
            u, v = sorted((q * a, q * b))
            g.box(w, u - .06, v + .06, -.13, .83, d + .05, d + .094, faces='flrtb', c=.01, age=al(), ash=0)


# ---------------------------------------------------------------- Fenster
def sprossen(g, w, o, zz, kp=None, ob=2, un=2, sp=6, mat=HOLZ, stab=.032, pf=.07):
    """zweiflügeliges Fenster: kräftiger Mittelpfosten, Kämpfer in Höhe kp (Anteil), jede Bahn in drei Scheiben geteilt"""
    if lmlib.FLACH:
        return
    y0, y1 = o.y0, o.top
    yk = y0 + (y1 - y0) * kp if kp else None
    b = lambda a0, a1, b0, b1, t, f: g.box(w, a0, a1, b0, b1, zz, zz + t, mat, faces=f, **N0)
    b(o.c - pf, o.c + pf, y0, y1 - .02, .085, 'flr')
    if yk:
        h = o.half(yk)
        b(o.c - h, o.c + h, yk - .055, yk + .055, .095, 'ftb')
    q = [y0 + (yk - y0) * j / un for j in range(1, un)] + [yk + (y1 - yk) * j / ob for j in range(1, ob)] if yk else [y0 + (y1 - y0) * j / ob for j in range(1, ob)]
    for y in q:
        h = o.half(y)
        b(o.c - h, o.c + h, y - stab / 2, y + stab / 2, .035, 'ftb')
    for i in range(1, sp):
        if 2 * i != sp:
            x = o.a + o.w * i / sp
            b(x - stab / 2, x + stab / 2, y0, float(o.hi(x)), .035, 'flr')


def fenster_(g, w, o, d, dep=.26, raum=ARCHIV, alt=.2, frame=None, mat='Stone', rahmen=.085, **k):
    r0, g.raum = g.raum, raum
    g.fenster(w, o, dep, d=d, frame=frame, cols=1, rows=1, rahmen=rahmen, glas='GlasHaus', holz=HOLZ, mat=mat, age=alt, ash=0)
    g.raum = r0
    sprossen(g, w, o, d - dep + .02, **k)


def bogen(c, r, y=KA, n=20):
    """Bogenlinie von links über den Scheitel nach rechts"""
    n = max(6, n // 2) if lmlib.GROB else n
    return [(c - r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]


def ring_(g, w, c, r0, r1, d, y=KA, n=20, mat='Stone', **k):
    """ebener Halbring"""
    n = max(6, n // 2) if lmlib.GROB else n
    t = np.linspace(0, math.pi, n + 1)
    Q, T = np.meshgrid([r0, r1], t, indexing='ij')
    S_, Y = c - Q * np.cos(T), y + Q * np.sin(T)
    N = np.zeros(S_.shape + (3,))
    N[..., 2] = 1
    V, N = w.map(S_, Y, np.full(S_.shape, d), N)
    g.grid(mat, V, N, np.stack([S_, Y], -1), **k)


BOGEN = [(.38, -.01), (.38, .055), (.35, .10), (.29, .10), (.26, .065), (.07, .055), (.05, .03), (0, .03)]


def feld_(g, i, c, al, relief, offen=False):
    """eine Fensterachse über dem Sockel: Bogennische mit zwei Fenstern oder offener Bogen, Waffenrelief, Obergeschossfenster"""
    w, F, alt = SEITE[i], flucht(c), ALT_[i]
    a, b = (-2.1, 2.1) if c == 0 else sorted((math.copysign(4.55 if abs(c) < 8 else 9.77, c), math.copysign(8.49 if abs(c) < 8 else 13.86, c)))
    hell = alt * .45
    # ---- Obergeschoss
    o = Op(c, 1.68, 9.27, 10.80, 'seg', .19, n=6)
    if lmlib.GROB:
        g.panel(w, a, b, 8.39, HA, [o], d=F, age=alt, ash=1)
        fenster_(g, w, o, F, alt=hell, frame=[(.28, 0), (.28, .06), (0, .05)], kp=.54)
    else:
        q = Op(c, 3.28, 8.61, 11.32, 'rect')
        t = .075
        g.panel(w, a, b, 8.39, HA, [q], d=F, age=alt, ash=1)
        g.sweep('Stone', [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, 0), (0, -t)], w=w, plane='v', base=F, closed=True, smooth=False, age=alt + .2, ash=0)
        f = Op(c, 2.26, 8.99, 11.27, 'rect')
        g.panel(w, q.a, q.b, q.y0, q.y1, [f], d=F - t, age=alt + .05, ash=1)
        g.panel(w, f.a, f.b, f.y0, f.y1, [o], d=F - .01, age=hell, ash=0)
        wangen(g, w, f.a, f.b, f.y0, f.y1, F - t, F - .01, faces='lrtb', age=hell, ash=0)
        fenster_(g, w, o, F - .01, alt=hell, frame=[(.15, -.005), (.15, .025), (.11, .04), (.03, .04), (0, .02)], kp=.54)
        g.box(w, c - 1.04, c + 1.04, 9.17, 9.27, F - .02, F + .035, faces='flrtb', c=.01, age=hell, ash=0)
    g.sweep('Stone', [(c - 1.70, F), (c - 1.70, F + .02), (c + 1.70, F + .02), (c + 1.70, F)], [(0, 8.38), (.04, 8.40), (.05, 8.44), (.09, 8.49), (.09, 8.58), (-.02, 8.62)], w=w, age=min(.85, alt + .34), ash=0)
    # ---- Bogenfeld
    ri = RI if not offen else 1.52
    ar = Op(c, 2 * ri, SO - .02, KA, 'arch', n=20)
    g.panel(w, a, b, SO - .02, 8.39, [ar], d=F, age=alt - .04, ash=1)
    pr = BOGEN if ri == RI else [(p + RI - ri if p > .1 else p, q) for p, q in BOGEN]
    g.sweep('Stone', bogen(c, ri), pr + [(0, -.02)], w=w, plane='v', base=F, age=alt * .8, ash=0)
    if not lmlib.GROB:                                       # Keilsteinfugen auf dem glatten Band
        vor, g.grp = g.grp, 'nah'
        for t in np.linspace(0, math.pi, 12)[1:-1]:
            e = np.array([-math.cos(t), math.sin(t)])
            n = np.array([e[1], -e[0]]) * .005
            P = [np.array([c, KA]) + e * r + n * s for r, s in ((ri + .07, 1), (ri + .25, 1), (ri + .25, -1), (ri + .07, -1))]
            g.poly('Stone', [tuple(w.map(np.array(p[0]), np.array(p[1]), np.array(F + .0665))) for p in P], n=(float(w.n[0][0]), 0, float(w.n[0][1])), age=.95, ash=0)
        g.grp = vor
        g.fig(relief, *[(x, KA, z) for x, z in [w.xz(c, F)]][0], w.yaw(c), 1.0, mat='SteinRuss')
    N = F - NT[i]
    for q in (-1, 1):                                        # Kämpfer läuft in die Laibung hinein
        t = NT[i] if not offen else 1.30
        P = [(c + q * 2.09, F), (c + q * ri, F), (c + q * ri, F - t)]
        g.sweep('Stone', P[::-1] if q > 0 else P, KAEMPFER, w=w, caps=True, age=alt + .1, ash=0)
    if offen:
        return
    g.sweep('Stone', ar.contour(), [(0, 0), (0, -NT[i])], w=w, plane='v', base=F, age=alt * .8, ash=0)
    # ---- Nische: Rücklage, Rahmenplatte, zwei Fenster
    B, K = N + .06, dict(age=hell, ash=0)
    ol, oo = Op(c, 1.68, 1.52, 3.90, 'seg', .19, n=6), Op(c, 1.68, 5.01, KA, 'arch', n=16)
    for q in (-1, 1):
        u, v = sorted((c + q * 1.16, c + q * (RI + .005)))
        g.rect(w, u, v, SO - .1, KA, N, age=alt, ash=0)
    ring_(g, w, c, 1.16, RI + .005, N, age=alt, ash=0)
    g.rect(w, c - 1.17, c + 1.17, SO - .1, 1.28, N, age=alt, ash=0)
    fr = Op(c, 2.34, 1.26, KA, 'arch', n=20)
    g.sweep('Stone', fr.contour(), [(0, 0), (0, .07), (-.02, .10), (-.07, .10), (-.10, .06), (-.335, .06)], w=w, plane='v', base=N, **K)
    s = ol.ss()
    g.between(w, s, ol.hi(s), np.full_like(s, 5.01), B, **K)
    g.rect(w, ol.a, ol.b, 1.26, ol.y0, B, **K)
    fenster_(g, w, ol, B, dep=.24, alt=hell, kp=.50, ob=3, un=3)
    fenster_(g, w, oo, B, dep=.24, alt=hell, ob=3)
    for q in (-1, 1):                                        # verkröpfte Fußplatte der Rahmung
        u, v = sorted((c + q * .72, c + q * 1.26))
        block(g, w, u, v, 1.20, 1.34, N, N + .13, hell + .05, faces='flrtb', c=.015)
    block(g, w, c - .72, c + .72, 1.24, 1.38, N, N + .10, hell + .05, faces='ftb')
    if not lmlib.GROB:
        g.sweep('Stone', [(c - .84, 1.50), (c - .84, 1.50), (c + .84, 1.50)], [(.05, 0), (.05, .035), (0, .05), (-.03, .045), (-.03, 0)], w=w, plane='v', base=B, **K)
        s = np.linspace(-.84, .84, 9)
        rr = (.84 ** 2 + .19 ** 2) / .38
        g.sweep('Stone', [(c + x, 4.30 + .19 - rr + math.sqrt(rr * rr - x * x)) for x in s], [(.05, 0), (.05, .035), (.02, .045), (-.02, .02), (-.02, 0)], w=w, plane='v', base=B, caps=True, **K)
        g.sweep('Stone', [(c - .84, 4.93), (c + .84, 4.93)], [(.06, 0), (.06, .05), (.02, .05), (-.02, .02), (-.02, 0)], w=w, plane='v', base=B, caps=True, **K)


def rohre(g, i, unten=-.9):
    """zwei kupferne Fallrohre je Seite neben den Seitenpilastern"""
    w = SEITE[i]
    for q in (-1, 1):
        s, d = q * 9.93, W + .10
        P = [(12.72, E + .30), (12.46, E + .28), (12.20, d + .03), (11.95, d), (1.35, d), (1.05, d + .16), (-.02, d + .18), (-.25, d + .24), (unten, d + .24)]
        g.tube(KU, [(w.xz(s, e)[0], y, w.xz(s, e)[1]) for y, e in P], .062, 8, age=.35, ash=0)
        if lmlib.GROB:
            continue
        vor, g.grp = g.grp, 'nah'
        for y in np.arange(1.9, 11.6, 1.95):
            g.lathe(KU, w.xz(s, d), [(.063, y), (.08, y + .01), (.08, y + .05), (.063, y + .06)], 8, age=.5, ash=0)
        g.grp = vor


# ---------------------------------------------------------------- Giebel und Dach
def dach_d(y):
    """Abstand der Dachfläche von der Flucht in Höhe y"""
    return float(np.interp(y, [q[1] for q in DACH], [q[0] for q in DACH]))


def giebel(g, i, alt, vasen=False):
    """Dreiecksgiebel über den Mittelpilastern mit Blechdeckung"""
    w = SEITE[i]
    f, sp, e = 12.80, 14.88, 4.08
    n = (sp - f) / e
    x = lambda y: (sp - .40 - y) / n
    giebelfeld(g, w, 0, 12.78, 2 * x(12.78), sp - .40 - 12.78, R + .04, alt=alt * .8)
    pr = [(0, -.5), (0, .34), (-.04, .34), (-.10, .28), (-.12, .25), (-.12, .22), (-.29, .21), (-.29, .04), (-.33, .0), (-.35, -.05), (-.38, -.06), (-.39, R + .03)]
    g.sweep('Stone', [(-e, f), (0, sp), (e, f)], pr, w=w, plane='v', caps=True, age=alt + .05, ash=0)
    p = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
    hi = -dach_d(sp) - .15
    for q in (-1, 1):
        P = [p(q * (e + .02), .37, f + .025), p(0, .37, sp + .03), p(0, hi, sp + .03), p(q * (e + .02), -.30, f + .025)]
        flaeche(g, KU, P if q < 0 else [P[1], P[0], P[3], P[2]], age=.4, ash=0)
        g.sweep(KU, [(q * (e + .02), f + .025), (0, sp + .03)][::q * -1], [(0, .37), (-.05, .375)], w=w, plane='v', age=.4, ash=0)
    if vasen:
        for q in (-1, 1):
            y = sp - 2.98 * n
            pfahl(g, w, q * 2.98, -.02, .27, .27, y - .22, y + .16, .35, KU)
            pfahl(g, w, q * 2.98, -.02, .24, .24, y + .15, y + .30, alt + .3)


def gaube(g, w, s, d, br, o, ys, ya, alt=.16, ueb=.17, mat='Stone'):
    """Dachgaube: Steinfront mit flachem Giebel, Wangen aus Kupferblech, Satteldach aus Biberschwänzen. d = Lage der Stirn, ys, ya = Traufe und First"""
    b = br / 2
    y0 = o.y0 - .12
    P = [(s - b, ys), (s, ya - .10), (s + b, ys)]
    if lmlib.FLACH:
        o.flach = True
    x = np.unique(np.concatenate([[s - b, s, s + b], o.ss()]))
    top = np.interp(x, [p[0] for p in P], [p[1] for p in P])
    K = dict(age=alt, ash=0)
    if lmlib.FLACH:
        g.between(w, x, np.full_like(x, y0 - .3), top, d, mat, **K)
    else:
        for k in (x <= o.a + 1e-6, x >= o.b - 1e-6):
            g.between(w, x[k], np.full(k.sum(), y0 - .3), top[k], d, mat, **K)
        k = (x >= o.a - 1e-6) & (x <= o.b + 1e-6)
        g.between(w, x[k], o.hi(x[k]), top[k], d, mat, **K)
        g.rect(w, o.a, o.b, y0 - .3, o.y0, d, mat, **K)
    gr = dict(kp=.52, ob=2) if o.w > .8 else dict(ob=3, rahmen=.045, pf=.028, stab=.018)
    fenster_(g, w, o, d, dep=.13, alt=alt, sp=4, frame=[(.07, 0), (.07, .025), (0, .025)], **gr)
    if not lmlib.GROB:
        g.box(w, s - b - .02, s + b + .02, y0 - .02, y0 + .10, d - .02, d + .07, mat, faces='flrtb', c=.01, **K)
        g.sweep(mat, [(s - b - ueb, ys - ueb * (ya - ys) / (b + ueb) + .02), (s, ya - .03), (s + b + ueb, ys - ueb * (ya - ys) / (b + ueb) + .02)],
                [(0, -.10), (0, .10), (-.04, .10), (-.08, .05), (-.11, .04), (-.12, 0)], w=w, plane='v', base=d, caps=True, **K)
    q = lambda a, e, y: (w.xz(a, e)[0], y, w.xz(a, e)[1])
    ti = lambda y: -dach_d(y) - .06
    for v in (-1, 1):                                        # Wangen und Dachflächen
        a = s + v * b
        T = [q(a, d, y0 - .3), q(a, d, ys), q(a, ti(ys), ys)]
        t = w.t[0] * v
        g.poly(KU, T, n=(float(t[0]), 0, float(t[1])), age=.35, ash=0)
        e = s + v * (b + ueb)
        yt = ys - ueb * (ya - ys) / (b + ueb) + .03
        F = [q(e, d + .10, yt), q(s, d + .10, ya), q(s, ti(ya), ya), q(e, ti(yt), yt)]
        flaeche(g, ZIEGEL, F if v < 0 else [F[1], F[0], F[3], F[2]], age=.30, ash=1)
        if not lmlib.GROB:                                   # Untersicht des Dachüberstands
            U = [q(e, d + .10, yt - .04), q(e, ti(yt), yt - .04), q(a, ti(ys), ys - .02), q(a, d + .10, ys - .02)]
            g.poly(KU, U, n=(0, -1, 0), age=.5, ash=0)
            g.poly(ZIEGEL, [q(e, d + .10, yt - .04), q(e, d + .10, yt), q(e, ti(yt), yt), q(e, ti(yt), yt - .04)], n=(float(t[0]), 0, float(t[1])), age=.5, ash=0)
    first(g, q(s, d + .08, ya), q(s, ti(ya), ya), .07, ZIEGEL, .02)


def kamin(g, w, s, d=-7.75, y0=18.6):
    """Schornsteinkopf: Kupferfuß, dunkel verkleideter Schaft, grüne Deckplatte und zwei liegende Blechtonnen als Hauben"""
    b, t = .565, .50
    pfahl(g, w, s, d, b + .03, t + .03, y0, 19.93, .30, KU)
    pfahl(g, w, s, d, b - .01, t - .01, 19.93, 20.70, .5, 'BlechDunkel', deckel=False)
    g.sweep(KAPPE, [w.xz(s - b, d - t), w.xz(s - b, d + t), w.xz(s + b, d + t), w.xz(s + b, d - t)], [(-.05, 20.66), (.07, 20.70), (.08, 20.74), (.08, 20.93), (.03, 20.97), (-t, 20.97)], closed=True, age=.35, ash=0)
    if lmlib.FLACH:
        pfahl(g, w, s, d, b - .1, t - .1, 20.9, 21.38, .5, 'BlechDunkel')
        return
    for q in (-1, 1):
        c, r = s + q * .265, .235
        P = [(c - r, 20.95)] + [(c - r * math.cos(a), 21.19 + r * math.sin(a)) for a in np.linspace(0, math.pi, 6 if lmlib.GROB else 11)] + [(c + r, 20.95)]
        g.sweep(KAPPE, P, [(0, -t), (0, t), (-.025, t), (-.025, -t)], w=w, plane='v', base=d, caps=False, age=.45, ash=0)
        g.lathe('BlechDunkel', (c, d), [(.15, 20.95), (.15, 21.12), (.19, 21.13), (.19, 21.16), (0, 21.17)], 10, w=w, age=.7, ash=0)


def griff(g, P, w=None):
    """schwarzer Handlauf aus Vierkantrohr"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    g.tube('Eisen', P, .021, 4, **N0)
    g.grp = vor
