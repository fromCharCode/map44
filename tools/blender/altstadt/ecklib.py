"""Gemeinsames für Schloss Eckberg (Villa Souchay, Christian Friedrich Arnold 1859 bis 1861): Achsenkreuz, Tudorfenster, Maßwerk, Zinnen.

Grundriss aus dem amtlichen Stadtmodell, Höhen aus drei Fotos, deren Kameras über die Hausecken bestimmt sind (Luftbild von Südwesten,
Gartenseite, Auffahrt), geprüft an der Befliegung. Örtliches Kreuz: x läuft an der Elbseite von links nach rechts, z zeigt zur Elbe,
y = 0 ist der Garten vor dem Schloss (41,10 m über der Spielnull).
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *

GRAD = 24.3
OX, OZ, OY = 4878.0, -1376.0, 41.10
MW, GW, HO, KU = 'SteinEck', 'SteinHell', 'FensterBraun', 'Kupfer'  # Mauerwerk, Gewände und Maßwerk, Holz, Dachdeckung
GN, GS = 5.85, 7.00                                                # Gurtgesims im Norden und am Hof, an den Gartenseiten
k = lambda a=.42, f=0: dict(age=a, ash=f)
c_, s_ = math.cos(math.radians(GRAD)), math.sin(math.radians(GRAD))
welt = lambda x, z: (OX + c_ * x - s_ * z, OZ + s_ * x + c_ * z)


def _an_(e, z, f, su=(205, 40)):
    a, b = welt(e[0], e[2]), welt(z[0], z[2])
    return ((a[0], e[1] + OY, a[1]), (b[0], z[1] + OY, b[1]), f, su)


def seiten(P):
    return [Wand([p, q]) for p, q in zip(P, P[1:])]


def raum(w, s, y, d=0.0):
    x, z = w.xz(s, d)
    return (x, y, z)


# ---------- Öffnungen
class Klee(Op):
    """Kopf mit drei Pässen, wie ihn fast alle Fenster des Hauses haben"""

    def __init__(self, c, w, y0, y1, rise=None):
        Op.__init__(self, c, w, y0, y1, 'kiel', rise or w * .46)
        self.kind = 'kiel' if lmlib.FLACH else 'klee'

    def ss(self, ds=1e9):
        u = (-1, -.6, -.46, 0, .46, .6, 1) if lmlib.FLACH else (-1, -.9, -.56, -.462, -.455, -.25, 0, .25, .455, .462, .56, .9, 1) if lmlib.GROB else (-1, -.97, -.87, -.70, -.52, -.462, -.455, -.42, -.32, -.17, 0, .17, .32, .42, .455, .462, .52, .70, .87, .97, 1)
        return self.c + self.w / 2 * np.array(u)

    def hi(self, s):
        u = np.minimum(1, np.abs(np.asarray(s, float) - self.c) / (self.w / 2))
        a = np.sqrt(np.maximum(0, .44 ** 2 - (u - .56) ** 2))
        b = np.where(u < .46, .50 + np.sqrt(np.maximum(0, .46 ** 2 - u ** 2)), 0)
        return self.y1 + self.rise * np.maximum(a, b) / .96

    def half(self, y):
        return self.w / 2 if y <= self.y1 else self.w * .22


class Tudor(Op):
    """gedrückter Spitzbogen"""

    def __init__(self, c, w, y0, y1, rise=None):
        Op.__init__(self, c, w, y0, y1, 'kiel', rise or w * .36, 14)
        self.kind = 'kiel' if lmlib.FLACH else 'tudor'             # die Weitstufe baut den Rahmen nach der Form neu und kennt nur die üblichen Bögen

    def ss(self, ds=1e9):
        self_n = 6 if lmlib.GROB else self.n
        return self.c - self.w / 2 * np.cos(np.linspace(0, math.pi, self_n + 1))

    def hi(self, s):
        q = np.minimum(1, np.abs(np.asarray(s, float) - self.c) / (self.w / 2))
        return self.y1 + self.rise * (.66 * np.sqrt(np.maximum(0, 1 - q * q)) + .34 * (1 - q))

    def half(self, y):
        q = np.linspace(0, 1, 41)
        return float(np.interp(-(y - self.y1), -(self.hi(self.c + q * self.w / 2) - self.y1), q)) * self.w / 2 if y > self.y1 else self.w / 2


def _glasfeld(g, w, o, d, y1):
    """Fernstufe: Fenster als Feld auf der Wand"""
    o.flach = True
    g.rect(w, o.a, o.b, o.y0, y1, d + .08, 'GlasHaus', age=0, ash=0)


def licht(g, w, o, dep=.30, d=.03, frame=True, holz=HO, glas='GlasHaus', alt=.34, rahmen=.055):
    """eine einzelne Fensterbahn mit gekehltem Gewände"""
    if lmlib.FLACH:
        _glasfeld(g, w, o, d, o.y1 + o.rise * .8)
        return o
    fr = [(.05, 0), (.05, .02), (.015, .03), (0, .005)] if frame else None
    g.fenster(w, o, dep, d=d, frame=fr, mat=GW, cols=1, rows=1, rahmen=rahmen, glas=glas, holz=holz, age=alt, ash=0)
    return o


def riegel(g, w, a, b, y, d, dep=.30, h=.11, mat=GW, alt=.34):
    """waagerechter Kämpfer quer durch die Bahnen"""
    if not lmlib.FLACH:
        g.box(w, a, b, y - h / 2, y + h / 2, d - dep + .02, d - .07 if mat == GW else d - dep + .10, mat, faces='ftb', **k(alt if mat == GW else 0))


def gruppe(g, w, s, br, y0, y1, n=2, dep=.30, rand=.17, oben=.16, unten=.0, pfosten=.12, stufen=(), holzriegel=(), rise=None, d=.03, glas='GlasHaus', breiten=None, mitte=0.0, bank=True, alt=.34, holz=HO):
    """Gruppe aus n Bahnen mit Dreipassköpfen in einer hellen Steinplatte; gibt die Öffnung für die Wand zurück.

    y1 = Scheitel der Bahnen, stufen = Höhen steinerner Kämpfer, holzriegel = Höhen hölzerner, mitte = Überhöhung der mittleren Bahn"""
    q = Op(s, br + 2 * rand, y0 - unten, y1 + oben + mitte)
    q.flach = True
    bw = breiten or [1] * n
    netto = br - pfosten * (n - 1)
    x, ops = s - br / 2, []
    for i, b in enumerate(bw):
        b_ = netto * b / sum(bw)
        r = rise or b_ * .44
        ho = y1 + (mitte if i == n // 2 and n % 2 else 0)
        ops.append(Klee(x + b_ / 2, b_, y0, ho - r, r))
        x += b_ + pfosten
    if lmlib.FLACH:
        g.rect(w, q.a, q.b, q.y0, q.y1, d + .02, GW, **k(alt))
        g.rect(w, s - br / 2, s + br / 2, y0, y1 - .12, d + .06, glas or 'GlasHaus', age=0, ash=0)
        return q
    for o in ops:
        licht(g, w, o, dep, d, glas=glas, alt=alt, holz=holz)
        for y in holzriegel:
            riegel(g, w, o.a, o.b, y, d, dep, .08, holz)
    g.panel(w, q.a, q.b, q.y0, q.y1, ops, d=d, mat=GW, **k(alt))
    g.sweep(GW, [(q.a, q.y0), (q.a, q.y1), (q.b, q.y1), (q.b, q.y0)], [(0, -.02), (0, d)], w=w, plane='v', closed=True, **k(alt))
    for y in stufen:
        riegel(g, w, s - br / 2, s + br / 2, y, d, dep)
    if bank:
        g.sweep(GW, [(q.a - .03, 0), (q.b + .03, 0)], [(d, y0 - .15), (d + .05, y0 - .12), (d + .11, y0 - .04), (d + .11, y0 - .01), (d - .04, y0 + .02)], w=w, caps=True, smooth=False, **k(alt + .2))
    return q


def verdachung(g, w, a, b, y, ab=.42, aus=.15, ohr=.16, alt=.5):
    """Tudorverdachung: Gesims über dem Fenster, an den Enden herabgezogen und nach außen umgeknickt; y = Oberkante"""
    if lmlib.FLACH:
        return
    u = y - .16
    P = [(a - ohr, u - ab), (a, u - ab), (a, u), (b, u), (b, u - ab), (b + ohr, u - ab)] if ab else [(a, u), (b, u)]
    g.sweep(GW, P, [(.16, .0), (.15, aus * .75), (.10, aus), (.055, aus), (.02, aus * .45), (0, .03), (0, 0)], w=w, plane='v', caps=True, smooth=False, **k(alt))


def schild(g, w, s, y, b=.30, h=.36, d=.0, alt=.45):
    """kleiner Wappenschild als Relief"""
    if lmlib.GROB:
        return
    vor, g.grp = g.grp, 'nah'
    P = [(s - b / 2, y - h * .05), (s - b / 2, y + h / 2), (s + b / 2, y + h / 2), (s + b / 2, y - h * .05), (s + b * .30, y - h * .34), (s, y - h / 2), (s - b * .30, y - h * .34)]
    g.sweep(GW, P, [(0, d), (0, d + .04), (-.03, d + .05)], w=w, plane='v', closed=True, **k(alt))
    q = [(s + (x - s) * .8, y + (v - y) * .84) for x, v in P]
    g.poly(GW, [raum(w, x, v, d + .045) for x, v in q], n=(w.n[0][0], 0, w.n[0][1]), **k(alt + .15))
    g.scheibe(w, s, y + h * .04, [(b * .28, d + .045), (b * .20, d + .075), (0, d + .08)], 7, GW, sq=(.8, 1.3), **k(alt))
    g.grp = vor


# ---------- Maßwerk: ebene Platten mit durchbrochenen Mustern
def platte(g, w, ring, loecher=(), d0=-.2, d1=0.0, mat=GW, hinten=True, alt=.5):
    """Platte im Wandraum; ring im Uhrzeigersinn (unten links, oben links, oben rechts), loecher beliebig"""
    if flaeche2(ring) > 0:
        ring = ring[::-1]
    if lmlib.GROB:
        loecher = ()
    F = mit_loechern(ring, loecher) if loecher else list(ring)
    n = (float(w.n[0][0]), 0.0, float(w.n[0][1]))
    g.poly(mat, [raum(w, s, y, d1) for s, y in F], n=n, **k(alt))
    if hinten:
        g.poly(mat, [raum(w, s, y, d0) for s, y in F], n=(-n[0], 0, -n[2]), **k(alt))
    g.sweep(mat, ring, [(0, d0), (0, d1)], w=w, plane='v', closed=True, smooth=False, **k(alt))
    for l in loecher:
        g.sweep(mat, l if flaeche2(l) > 0 else l[::-1], [(0, d0), (0, d1)], w=w, plane='v', closed=True, smooth=False, **k(alt + .2))


def vierpass(s, y, r, dreh=0.0, n=4):
    """Umriss eines Vierpasses"""
    out = []
    for i in range(4):
        for f in np.linspace(-45, 45, n + 1)[:-1]:
            a = math.radians(f)
            q = r * (.53 * math.cos(a) + math.sqrt(.47 ** 2 - (.53 * math.sin(a)) ** 2))
            b = math.radians(i * 90 + f + dreh)
            out.append((s + q * math.cos(b), y + q * math.sin(b)))
    return out


def blase(s, y, r, dreh, sinn=1):
    """eine Fischblase: runder Kopf außen, Schweif zur Mitte gebogen"""
    t = np.linspace(0, 1, 5)
    m = [(r * (.16 + .47 * v), math.radians(dreh + sinn * 100 * v)) for v in t]
    P = np.array([(a * math.cos(b), a * math.sin(b)) for a, b in m])
    T = np.gradient(P, axis=0)
    T /= np.hypot(T[:, 0], T[:, 1])[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    br = r * (.05 + .245 * t ** .8)
    li, re = P + N * br[:, None], P - N * br[:, None]
    e, h = P[-1], math.atan2(T[-1][1], T[-1][0])
    kopf = [(e[0] + br[-1] * math.cos(h + q), e[1] + br[-1] * math.sin(h + q)) for q in (-.9, -.3, .3, .9)]
    ring = [tuple(p) for p in re] + kopf + [tuple(p) for p in li[::-1]]
    return [(s + a, y + b) for a, b in ring]


def wirbel(s, y, r, dreh=0.0, sinn=1):
    return [blase(s, y, r, dreh + i * 120, sinn) for i in range(3)]


def blume(s, y, r, dreh=0.0):
    """vier Linsen im Kreuz, dazwischen Zwickel: Brüstungen des großen Turms und der Erker"""
    L = []
    for i in range(4):
        a = math.radians(45 + 90 * i + dreh)
        e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        L.append([tuple(np.array([s, y]) + r * (u * e + v * f)) for u, v in ((.16, 0), (.42, -.17), (.70, -.20), (1.10, 0), (.70, .20), (.42, .17))])
        a += math.pi / 4
        e, f = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        L.append([tuple(np.array([s, y]) + r * (u * e + v * f)) for u, v in ((.36, 0), (.78, -.38), (.84, 0), (.78, .38))])
    return L


def muster(a, b, y0, y1, art, nr=0):
    """Löcher für ein Feld zwischen a und b"""
    h = y1 - y0
    n = max(1, int(round((b - a) / (h * 1.04))))
    t = (b - a) / n
    r = min(h, t) * .455
    L = []
    for i in range(n):
        s, y = a + t * (i + .5), (y0 + y1) / 2
        if art == 'blume':
            L += blume(s, y, r)
        elif art == 'pass' or (art == 'wechsel' and (i + nr) % 2 == 0):
            L.append(vierpass(s, y, r))
        else:
            L += wirbel(s, y, r * 1.04, 90 if i % 2 else 30, 1 if (i + nr) % 3 else -1)
    return L


# ---------- Gesimse, Zinnen
def gurt(g, P, y, geschlossen=False, alt=.45, blech=True):
    if len(P) < 2:
        return
    g.sweep(GW, P, [(0, y - .28), (.03, y - .27), (.08, y - .18), (.17, y - .12), (.19, y - .03)], closed=geschlossen, caps=not geschlossen, smooth=False, **k(alt))
    if blech:
        g.sweep(KU, P, [(.19, y - .035), (.205, y - .03), (.205, y), (0, y + .05)], closed=geschlossen, smooth=False, **k(.25))


def sockel(g, w, a, b, y0, y1, ops=(), d=.10, alt=.62):
    e = d * .6                                                      # an den Hausecken etwas verlängert und geschlossen, sonst sieht man hinter den Sockel
    g.panel(w, a - e, b + e, y0, y1 - .10, [o for o in ops if o.y0 < y1 - .1], d=d, mat=MW, **k(alt, 1.0))
    g.box(w, a - e, b + e, y0, y1 - .10, -.05, d, MW, faces='lr', **k(alt, 1.0))


def sockelkante(g, P, y1, d=.10, geschlossen=False, alt=.55):
    g.sweep(GW, P, [(d, y1 - .11), (d + .02, y1 - .10), (d + .02, y1 - .06), (0, y1 + .02)], closed=geschlossen, caps=not geschlossen, smooth=False, **k(alt))


def zinne(g, w, a, b, y0, yb, y1, d0, d1, links=True, rechts=True, alt=.5, mat=GW):
    """Zinne mit eingezogenen Schultern: unten so breit wie das Postament der Brüstung, oben schmaler Hals mit Deckplatte.
    links/rechts = Schulter vorhanden; an Hausecken stoßen zwei halbe Zinnen aneinander"""
    H = y1 - yb
    m = (b - a) * (.24 if links and rechts else .42)
    if lmlib.FLACH:
        g.box(w, a + m * .4 * links, b - m * .4 * rechts, y0, y1, d0, d1, mat, faces='flrt', **k(alt))
        r = Wand([w.xz(b, d0), w.xz(a, d0)])
        g.rect(r, m * .4 * rechts, r.L - m * .4 * links, y0, y1, 0, mat, **k(alt))
        return
    bogen_ = [(0, .30)] + [(1 - math.cos(q), .30 + .36 * math.sin(q)) for q in ([.8] if lmlib.GROB else (.35, .7, 1.05, 1.35))] + [(1, .68), (1, .90), (.80, .92), (.80, 1.0)]
    li = [(a, y0)] + ([(a + m * u, yb + H * v) for u, v in bogen_] if links else [(a, y1)])
    re = [(b, y0)] + ([(b - m * u, yb + H * v) for u, v in bogen_] if rechts else [(b, y1)])
    platte(g, w, li + re[::-1], (), d0, d1, mat, alt=alt)


def bruestung(g, P, y, hb=.90, hz=1.68, geschlossen=False, teile=None, art='wechsel', dick=.26, alt=.5, breite=.62, gesims=True, unten=.27, ecke=.52, enden=(True, True)):
    """Dachbrüstung: Kranzgesims mit Oberkante y, durchbrochene Felder bis y + hb, Zinnen bis y + hz.
    teile = Zahl der Felder je Seite; enden = halbe Zinne am Anfang und Ende eines offenen Zugs"""
    if gesims:
        g.sweep(GW, P, [(0, y - unten), (.03, y - unten + .01), (.08, y - unten * .62), (.17, y - unten * .42), (.20, y - unten * .30), (.20, y - .04)], closed=geschlossen, caps=not geschlossen, smooth=False, **k(alt))
        g.sweep(KU, P, [(.20, y - .045), (.215, y - .04), (.215, y - .01), (-dick - .02, y + .02)], closed=geschlossen, smooth=False, **k(.25))
    Q = list(P) + ([P[0]] if geschlossen else [])
    n = len(Q) - 1
    d1, d0 = -.02, -dick
    for i in range(n):
        w = Wand([Q[i], Q[i + 1]])
        L = w.L
        m = teile[i] if teile else max(1, int(round(L / 2.3)))
        if m == 0 or L < .5:
            if L > .02:
                platte(g, w, [(0, y), (0, y + hb), (L, y + hb), (L, y)], (), d0, d1, alt=alt)
            continue
        li, re = geschlossen or i > 0 or enden[0], geschlossen or i < n - 1 or enden[1]
        e = min(ecke, L * .2)
        z = [(0, e if li else 0)] + [(L * j / m - breite / 2, L * j / m + breite / 2) for j in range(1, m)] + [(L - e if re else L, L)]
        for j, (a, b) in enumerate(z):
            if b - a > .02:
                zinne(g, w, a, b, y, y + hb, y + hz, d0 - .03, d1 + .03, links=j > 0, rechts=j < m, alt=alt)
        for j in range(m):
            a, b = z[j][1], z[j + 1][0]
            if b - a < .15:
                continue
            feld(g, w, a, b, y, y + hb, d0, d1, art, i + j, alt)


def feld(g, w, a, b, y0, y1, d0, d1, art, nr=0, alt=.5, rand=.13):
    """ein durchbrochenes Brüstungsfeld mit Deckleiste"""
    R = [(a, y0), (a, y1), (b, y1), (b, y0)]
    L = muster(a + .06, b - .06, y0 + rand, y1 - rand, art, nr) if not lmlib.GROB else ()
    vor = g.grp
    platte(g, w, R, L, d0 + .05, d1 - .03, alt=alt)
    if not lmlib.GROB:
        g.box(w, a, b, y1 - .07, y1 + .015, d0, d1 + .02, GW, faces='ftb', **k(alt + .12))
        r = Wand([w.xz(b, d0), w.xz(a, d0)])
        g.rect(r, 0, r.L, y1 - .07, y1 + .015, 0, GW, **k(alt + .12))
    g.grp = vor


def geruest(P, d):
    """offener oder geschlossener Zug, um d nach innen versetzt (für Dachkanten hinter der Brüstung)"""
    return gehrung(P, -d)


def wandzug(g, P, y0, y1, ops=None, geschlossen=False, alt=.45, mat=MW, d=0.0):
    """Quaderwand entlang eines Zugs; ops = {Seite: [Öffnungen]}"""
    Q = list(P) + ([P[0]] if geschlossen else [])
    for i, w in enumerate(seiten(Q)):
        lochwand(g, w, 0, w.L, y0, y1, [o for o in (ops or {}).get(i, []) if o.top > y0 and o.y0 < y1], mat=mat, d=d, **k(alt, 1.0))


def fallrohr(g, w, s, y0, y1, d=.10):
    if not lmlib.GROB:
        rohr(g, w, s, y0, y1, d, .055, 'RohrBraun')


def gelaender(g, P, y, h=.95, step=.13, geschlossen=False, mat='Eisen', zickzack=True):
    """Eisengeländer mit flachen Rauten zwischen Doppelholmen"""
    Q = list(P) + ([P[0]] if geschlossen else [])
    if lmlib.FLACH:
        return
    for a, b in zip(Q, Q[1:]):
        L = math.dist(a, b)
        if L < .05:
            continue
        w = Wand([a, b])
        for yy in (y + .10, y + h - .16, y + h) if h > .4 else (y + h,):   # niedrige Ausführung: Holm über einer Steinbrüstung
            g.box(w, 0, L, yy - .018, yy + .018, -.018, .018, mat, faces='ftb', **k(0))
            r = Wand([b, a])
            g.rect(r, 0, L, yy - .018, yy + .018, .018, mat, **k(0))
        if lmlib.GROB:
            continue
        vor, g.grp = g.grp, 'nah'
        n = max(1, int(round(L / 1.9)))
        for i in range(n + 1):
            s = L * i / n
            g.box(w, max(0, s - .02), min(L, s + .02), y, y + h, -.02, .02, mat, faces='flr', **k(0))
        if h < .4:
            g.grp = vor
            continue
        m = max(2, int(round(L / step)))
        for i in range(m):
            s0, s1 = L * i / m, L * (i + 1) / m
            u, v = (s0, s1) if i % 2 == 0 or not zickzack else (s1, s0)
            if not zickzack:
                u = v = (s0 + s1) / 2
            g.tube(mat, [raum(w, u, y + .11, 0), raum(w, v, y + h - .17, 0)], .011, 4, **k(0))
        g.grp = vor


def steinpfosten(g, x, z, y0, y1, a=.36, dreh=0.0, alt=.55):
    """Pfosten der Gartenmauer: Quader, nach hinten geschweifter Kopf mit Rolle; dreh = Richtung der Vorderseite in Grad (0 = +z)"""
    t = math.radians(dreh)
    e = np.array([math.cos(t), -math.sin(t)])
    n = np.array([math.sin(t), math.cos(t)])
    c = np.array([x, z])
    w = Wand([tuple(c - e * a / 2 + n * a / 2), tuple(c + e * a / 2 + n * a / 2)])
    if lmlib.FLACH:
        g.box(w, 0, a, y0, y1, -a, 0, GW, faces='flrt', **k(alt))
        return
    h = y1 - y0
    # Seitenansicht: vorn kurz, hinten hoch, dazwischen eine Kehle
    P = [(-a, 0), (-a, h - .10), (-a + .04, h - .02), (-a + .12, h), (-a + .19, h - .04), (-a + .20, h - .12), (-a + .16, h - .17), (-a + .19, h - .26), (-a + .28, h - .36), (.05, h - .44), (.07, h - .50), (0, h - .54), (0, 0)]
    if lmlib.GROB:
        P = [(-a, 0), (-a, h), (-a + .19, h), (-a + .19, h - .26), (.05, h - .46), (0, 0)]
    q = Wand([w.xz(a, -10.0), w.xz(a, 10.0)])                           # Schnittebene längs der Tiefe
    R = [(10.0 + u, y0 + v) for u, v in P]
    n_ = (float(q.n[0][0]), 0, float(q.n[0][1]))
    for dd, sg in ((0.0, 1), (a, -1)):
        g.poly(GW, [raum(q, s, y, dd) for s, y in R], n=(n_[0] * -sg, 0, n_[2] * -sg), **k(alt))
    g.sweep(GW, R if flaeche2(R) < 0 else R[::-1], [(0, 0), (0, a)], w=q, plane='v', closed=True, smooth=False, **k(alt))


def ecke_z(P):
    """Umriss in Kollisionsrichtung bringen"""
    return P if flaeche2(P) > 0 else P[::-1]
