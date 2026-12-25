"""Zwingerhof: roter Splitt, glattes Wegekreuz, Rasenfelder mit abgestochenen Kanten und Muschelornament aus Splitt, vier Brunnenbecken mit Wasserspiel.

Grundriss und Maße stehen in zwingerhof_plan.py (aus Luftbildern vermessen). Eigenes Modell in der Lage von zwinger.glb, weil der
Hof ohne Anstrahlung bleibt und die Galerien beim Backen sonst jede Fläche verdunkeln. Die Halme setzt die Vegetation.
"""
import math

import numpy as np

import lmlib
import zwingerhof_plan as plan
from lmlib import *
from zwinger_terrassen import prachtlaterne

INFO = {"file": "zwingerhof.glb", "x": 280.0, "z": -240.0, "yaw": -150.4, "teilhoehe": 99.0, "zelle": 60.0,
        "notes": "Zwingerhof: Splittflächen, Wegekreuz, Rasenfelder mit Ornamentlinien, vier Brunnenbecken mit Fontänen."}
NULL = plan.HOF_Y + 2.2                    # Hofhöhe in Modellkoordinaten (zwinger.glb liegt auf -2.2)
SPLITT = NULL + .03
ERDE = plan.RASEN_Y + 2.2
WASSER = NULL + .30
BAND = ERDE + .010                         # Oberkante der Ornamentbänder
KANTE = [(.030, ERDE - .012), (.026, ERDE + .016), (0, ERDE + .016), (0, BAND - .004)]      # Klinkerkante der Bänder, außen im Gras
# Hofkante wie landmarks.gd, HOF
HOF = [(27.4, -4.0), (64.2, -4.5), (64.2, 100.8), (29.0, 102.0), (29.6, 134.0), (21.6, 146.1), (6.8, 143.6), (-8.0, 146.5), (-16.4, 135.6),
       (-17.5, 103.8), (-62.9, 105.3), (-63.0, -0.2), (-20.7, -1.4), (-21.4, -35.5), (-13.0, -47.3), (2.7, -45.6), (18.9, -48.0), (27.3, -37.0)]


def _umlauf(ps):
    """Umlauf wie bei allen Grundrissen: Außennormale zeigt nach außen"""
    f = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1]))
    return ps if f < 0 else ps[::-1]


def _schrumpf(ps, d):
    """Vieleck um d nach innen versetzt (für kleine d und stumpfe Ecken)"""
    P = np.array(ps)
    t0, t1 = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P
    t0, t1 = t0 / np.linalg.norm(t0, axis=1)[:, None], t1 / np.linalg.norm(t1, axis=1)[:, None]
    m = np.stack([-(t0 + t1)[:, 1], (t0 + t1)[:, 0]], 1)
    m /= np.maximum(np.einsum('ij,ij->i', m, m), .4)[:, None] / 2
    return [tuple(p) for p in P - m * d]


def flaeche(g, mat, ps, y, **k):
    g.poly(mat, [(x, y, z) for x, z in ps], n=(0, 1, 0), **k)


def _schnitt(ps, achse, wert, sg):
    """Vieleck an einer achsparallelen Geraden abschneiden, übrig bleibt die Seite sg * (p - wert) >= 0"""
    out = []
    for a, b in zip(ps, ps[1:] + ps[:1]):
        da, db = sg * (a[achse] - wert), sg * (b[achse] - wert)
        if da >= 0:
            out.append(a)
        if da * db < 0:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def wandlicht(p, n=48):
    """wie viel der angestrahlten Hofwände ein Bodenpunkt sieht: über alle Richtungen gemittelt, mit dem Abstand abnehmend"""
    a, s = np.array(HOF), 0.0
    d = np.roll(a, -1, 0) - a
    for w in np.arange(n) * 2 * math.pi / n:
        r = np.array([math.cos(w), math.sin(w)])
        q = r[0] * d[:, 1] - r[1] * d[:, 0]
        q = np.where(np.abs(q) < 1e-9, 1e-9, q)
        v = a - np.array(p)
        t, u = (v[:, 0] * d[:, 1] - v[:, 1] * d[:, 0]) / q, (v[:, 0] * r[1] - v[:, 1] * r[0]) / q
        t = t[(t > 0) & (u >= 0) & (u <= 1)]
        s += 1 / (1 + (t.min() / 6.0) ** 2) if len(t) else 0
    return min(1.0, s / n)


def raster(g, mat, ps, y, zelle=5.0):
    """große Bodenfläche in Feldern, das Alter trägt je Eckpunkt das nächtliche Streulicht der Wände (landmark_boden.gdshader)"""
    if lmlib.GROB or lmlib.FLACH:
        flaeche(g, mat, ps, y, age=.05, ash=0)
        return
    merk = {}
    licht = lambda p: merk.setdefault((round(p[0], 2), round(p[1], 2)), wandlicht(p))
    x0, z0 = min(p[0] for p in ps), min(p[1] for p in ps)
    for i in range(int((max(p[0] for p in ps) - x0) / zelle) + 1):
        streif = _schnitt(_schnitt(ps, 0, x0 + i * zelle, 1), 0, x0 + (i + 1) * zelle, -1)
        for j in range(int((max(p[1] for p in ps) - z0) / zelle) + 1):
            q = _schnitt(_schnitt(streif, 1, z0 + j * zelle, 1), 1, z0 + (j + 1) * zelle, -1) if len(streif) > 2 else []
            q = [a for k, a in enumerate(q) if math.dist(a, q[k - 1]) > 1e-4]
            if len(q) > 2 and abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) > 1e-3:
                flaeche(g, mat, q, y, age=np.array([licht(p) for p in q]), ash=0)


def feld(g, umriss):
    """Erdfläche mit frisch abgestochener Rasenkante; Bordsteine gibt es im Hof keine"""
    ps = _umlauf([plan.modell(p) for p in umriss])
    # Der Grund liegt 5 cm unter der Rasenfläche der Vegetation, sonst flimmern beide ineinander
    flaeche(g, 'Rasengrund', ps, ERDE - .05, age=.4, ash=0)
    g.sweep('Beeterde', ps, [(.035, NULL - .1), (.03, SPLITT), (.005, ERDE - .012), (-.03, ERDE + .003)], closed=True, smooth=False, age=.5, ash=0)
    # Physik: Rasen auf voller Höhe, die Kante als flache Schräge, damit weder Fuß noch Reifen hängen bleibt
    g.boden(ps, ERDE)
    g.band(ps, ERDE, _schrumpf(ps, -.18), SPLITT)


def linie(g, ps, frei=0):
    """Ornamentlinie im Rasen: Splittband zwischen schmalen Klinkerkanten, einen Zentimeter über der Grasfläche. Vertieft verschwände es aus
    Augenhöhe hinter den Halmen, zu sehen blieb nur die abgewandte Kante als schwarzer Strich. Die Enden bleiben offen, dort
    mündet die Linie in den Hof (frei = 0) oder in eine andere Linie, deren Breite die Kante freihält (frei = 1)"""
    q = [plan.modell(p) for p in ps]
    flaeche(g, 'Splitt', _umlauf(q), BAND, age=.3, ash=0)
    um = _umlauf(q) is q
    n = len(q) // 2
    for seite in (q[frei:n - frei], q[n + frei:len(q) - frei]):
        g.sweep('Beeterde', seite if um else seite[::-1], KANTE, smooth=False, age=.5, ash=0)


def rundbeet(g, c, r):
    """flach aufgewölbtes Rundbeet aus hellem Splitt"""
    ps = _umlauf(plan.kreis(c, r, 24))
    g.sweep('Beeterde', ps, KANTE, closed=True, smooth=False, age=.5, ash=0)
    g.lathe('SplittHell', c, [(r, BAND), (r * .6, BAND + .035), (0, BAND + .05)], 24, age=.4, ash=0)


def becken(g, umriss, mitte):
    """Sandsteinbrüstung mit Kehle, Deckplatte und Eckblöcken, Wasserspiegel, ein hoher Strahl in der Mitte"""
    ps = _umlauf([plan.modell(p) for p in umriss])
    y = NULL
    g.sweep('Stone', ps, [(.07, y - .1), (.07, y + .10), (.04, y + .13), (-.02, y + .16), (-.055, y + .22), (-.05, y + .29), (.00, y + .36), (.06, y + .39), (.06, y + .41), (.09, y + .42), (.09, y + .50), (.07, y + .52),
                          (-.50, y + .52), (-.53, y + .50), (-.53, y + .43), (-.48, y + .40), (-.48, y + .05)], closed=True, age=.52, ash=0)
    # An den Ecken sitzen glatte Blöcke, sie stehen vor der Kehle
    n = len(ps)
    for i in range(n):
        p, a, b = np.array(ps[i]), np.array(ps[i - 1]), np.array(ps[(i + 1) % n])
        u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        if u @ v < -.90:
            continue
        la, lb = min(.55, np.linalg.norm(a - p) * .45), min(.55, np.linalg.norm(b - p) * .45)
        g.sweep('Stone', [tuple(p + u * la), tuple(p), tuple(p + v * lb)], [(.10, y - .1), (.10, y + .38), (.12, y + .40), (.12, y + .53), (.10, y + .545), (-.52, y + .545), (-.54, y + .40), (-.50, y + .05)], caps=True, age=.34, ash=0)
    flaeche(g, 'Beckenwasser', _schrumpf(ps, .25), WASSER, age=0, ash=0)
    cx, cz = mitte
    old, g.grp = g.grp, 'nah'
    K = dict(age=0, ash=0)
    # Düsenstock
    g.lathe('CopperDark', (cx, cz), [(.16, y + .1), (.16, WASSER + .10), (.09, WASSER + .16), (.05, WASSER + .42), (0, WASSER + .42)], 10, age=.6, ash=0)
    # Steigstrahl und zurückfallender Schleier; v läuft in Fließrichtung
    H = 4.6
    steig = [(.030, WASSER + .4), (.045, WASSER + 1.6), (.07, WASSER + 3.0), (.11, WASSER + 4.0), (.10, WASSER + H)]
    fall = [(.04, WASSER + H + .05), (.15, WASSER + H - .02), (.26, WASSER + H - .35), (.35, WASSER + H - 1.1), (.44, WASSER + H - 2.2), (.53, WASSER + H - 3.4), (.62, WASSER)]
    g.lathe('Fontaene', (cx, cz), steig, 8, **K)
    g.lathe('Fontaene', (cx, cz), fall[::-1], 14, **K)
    g.grp = old


def sitzplatz(g, su, sv):
    """zwei Postamente mit Laternen an der Hofmitte, dazwischen eine gebogene Steinbank auf Volutenfüßen"""
    c = np.array(plan.BOGENMITTE)
    y = SPLITT
    P = lambda r, a: plan.modell((su * (c[0] + r * math.cos(a)), sv * (c[1] + r * math.sin(a))))
    for a in (math.radians(186.5), math.radians(263.5)):
        m, q = np.array(P(5.0, a)), np.array(P(6.0, a))
        n = (q - m) / np.linalg.norm(q - m)
        t = np.array([n[1], -n[0]])
        eck = lambda h: [tuple(m + t * h * i + n * h * j) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        ring = _umlauf(eck(.30))
        g.sweep('Stone', ring, [(.17, y - .1), (.17, y + .22), (.13, y + .24), (.13, y + .32), (.05, y + .37), (.03, y + .42), (0, y + .44), (0, y + 1.16), (.03, y + 1.18), (.06, y + 1.24), (.10, y + 1.27), (.10, y + 1.33), (.07, y + 1.35), (-.30, y + 1.36)], closed=True, age=.40, ash=0)
        for i in range(4):
            w = Wand([ring[i], ring[(i + 1) % 4]])
            g.sweep('Stone', [(.09, y + .54), (.09, y + 1.06), (.51, y + 1.06), (.51, y + .54)], [(.02, 0), (.02, .018), (-.012, .018), (-.02, 0)], w=w, plane='v', closed=True, age=.45, ash=0)
        prachtlaterne(g, float(m[0]), y + 1.36, float(m[1]), math.atan2(-n[1], n[0]))
        g.kol(_umlauf(eck(.45)), y - .5, y + 1.36)
    # Bank: Sitzplatte als Profil entlang des Bogens, vier Füße
    A = np.radians(np.linspace(196, 254, 15))
    L = [P(4.98, a) for a in A]
    if Wand(L).at(np.array([.1]))[1][0] @ (np.array(P(6, A[0])) - np.array(P(5, A[0]))) < 0:
        L = L[::-1]
    g.sweep('Stone', L, [(-.24, y + .38), (.23, y + .38), (.26, y + .40), (.27, y + .44), (.25, y + .475), (.22, y + .485), (-.23, y + .485), (-.26, y + .46), (-.26, y + .41), (-.24, y + .38)], caps=True, smooth=False, age=.58, ash=0)
    w = Wand(L, True, .3)
    for f in (.04, .35, .65, .96):
        s = f * w.L
        p, _ = w.at(np.array([s]))
        q = Wand([w.xz(s, -.26), w.xz(s, .26)])           # Seitenansicht des Fußes: Volute oben und unten, schmale Taille
        for d0, d1 in ((-.09, .09),):
            um = [(.05, 0), (.03, .06), (.09, .12), (.12, .20), (.06, .28), (.02, .34), (.05, .385), (.47, .385), (.50, .34), (.46, .28), (.40, .20), (.43, .12), (.49, .06), (.47, 0)]
            g.sweep('Stone', [(a, y + b) for a, b in um], [(0, d0), (0, d1 - .015), (-.015, d1)], w=q, plane='v', closed=True, age=.5, ash=0)
            for d, r in ((d1, 1), (d0, -1)):
                ss = np.linspace(.07, .45, 9)
                hi = np.full(9, y + .38)
                lo = np.full(9, y + .01)
                if r < 0:
                    ss, hi, lo = ss[::-1], hi[::-1], lo[::-1]
                g.between(q, np.clip(ss, .12, .40), lo, hi, d, age=.5, ash=0)
            for a, b, r in ((.09, .335, .06), (.43, .335, .06), (.09, .06, .06), (.43, .06, .06)):
                g.scheibe(q, a, y + b, [(r, d0 - .012), (r, d1 + .012), (r * .6, d1 + .02), (0, d1 + .012)], 10, ash=0, age=.5)
    B = [w.xz(s, .27) for s in np.linspace(0, w.L, 5)] + [w.xz(s, -.26) for s in np.linspace(w.L, 0, 5)]
    g.kol(_umlauf(B), y - .3, y + .485)


def terrasse(g):
    """Terrasse vor dem Semperbau mit Freitreppe und Rasenböschungen. u, v sind Hofachsen, u wächst vom Semperbau zum Kronentor"""
    yt, y0 = plan.TERRASSE_Y + 2.2, SPLITT
    Q = lambda u, v, y: (lambda p: (p[0], y, p[1]))(plan.modell((u, v)))
    gross = lmlib.GROB or lmlib.FLACH
    K = dict(ash=0)

    def eben(mat, ecken, y, **k):
        raster(g, mat, _umlauf([plan.modell(p) for p in ecken]), y)
        g.boden(_umlauf([plan.modell(p) for p in ecken]), y)

    def vier(mat, a, b, c, d, n, kol=True, **k):
        g.poly(mat, [a, b, c, d], n=n, **{**K, **k})
        if kol:
            g.col += [a, b, c, a, c, d]
    # Die Wand steht nicht genau rechtwinklig zur Hofachse, der Belag reicht deshalb etwas unter die Fassade
    VT, VE, US, UO = 10.0, 43.6, -57.7, -62.3
    eben('HofVorplatz', [(-66.0, -VT - .4), (US, -VT - .4), (US, VT + .4), (-66.0, VT + .4)], yt)
    for s in (-1, 1):
        a, b = sorted((s * (VT + .4), s * VE))
        eben('HofSplitt', [(-65.6, a), (UO, a), (UO, b), (-65.6, b)], yt)

    def treppe(ecke, lauf, quer, breite, stufen, auftritt, podest=None):
        """Stufen von der Terrasse hinab. ecke: Hofachsenpunkt oben in der Mitte, lauf und quer Einheitsvektoren"""
        P = lambda l, q, y: Q(ecke[0] + lauf[0] * l + quer[0] * q, ecke[1] + lauf[1] * l + quer[1] * q, y)
        h = (yt - y0) / stufen
        l, y = 0.0, yt
        nl = np.array(P(1, 0, 0)) - np.array(P(0, 0, 0))
        b = breite / 2
        teile = max(1, int(breite / 1.9))
        fuss = [(0.0, yt)]
        for i in range(stufen):
            if not gross:
                # vorn leicht unterschnitten, damit jede Kante einen Schatten wirft
                vier('Stone', P(l - .02, -b, y - h), P(l - .02, b, y - h), P(l, b, y - .035), P(l, -b, y - .035), nl, False, age=.45)
                vier('Stone', P(l, -b, y - .035), P(l, b, y - .035), P(l, b, y), P(l, -b, y), nl, False, age=.35)
            y -= h
            t = 0 if i == stufen - 1 else auftritt + (podest if podest and i == stufen // 2 - 1 else 0)
            if t and not gross:
                for j in range(teile):
                    # Blockstufen: jede Platte altert etwas anders, dadurch zeichnen sich die Fugen ab
                    q0, q1 = -b + breite * j / teile, -b + breite * (j + 1) / teile
                    vier('Stone', P(l, q0, y), P(l + t, q0, y), P(l + t, q1, y), P(l, q1, y), (0, 1, 0), False, age=.30 + .16 * ((i * 7 + j * 5) % 4) / 3)
            l += t
            if podest and i == stufen // 2 - 1:
                fuss += [(l - t, y), (l, y)]
        fuss.append((l + .02, y0))
        # Physik als schiefe Ebenen über die Stufenkanten, beim Podest eben
        for (l0, h0), (l1, h1) in zip(fuss, fuss[1:]):
            vier('Stone', P(l0, -b, h0), P(l1, -b, h1), P(l1, b, h1), P(l0, b, h0), (0, 1, 0), True, age=.4) if gross else g.col.extend(
                [P(l0, -b, h0), P(l1, -b, h1), P(l1, b, h1), P(l0, -b, h0), P(l1, b, h1), P(l0, b, h0)])
        return P, fuss, l

    def wange(P, q0, q1, linie):
        """Seitenmauer der Treppe mit Deckplatte, folgt dem Lauf"""
        L = [(l, y + .16) for l, y in linie]
        for q, r in ((q0, -1), (q1, 1)):
            nq = (np.array(P(0, 1, 0)) - np.array(P(0, 0, 0))) * r * (1 if q1 > q0 else -1)
            g.poly('Stone', [P(l, q, y) for l, y in L] + [P(L[-1][0], q, y0 - .3), P(L[0][0], q, y0 - .3)], n=nq, age=.5, **K)
        for (l0, h0), (l1, h1) in zip(L, L[1:]):
            vier('Stone', P(l0, q0, h0), P(l1, q0, h1), P(l1, q1, h1), P(l0, q1, h0), (0, 1, 0), True, age=.6)
        e = L[-1]
        vier('Stone', P(e[0], q0, y0 - .3), P(e[0], q1, y0 - .3), P(e[0], q1, e[1]), P(e[0], q0, e[1]), np.array(P(1, 0, 0)) - np.array(P(0, 0, 0)), True, age=.5)

    P, F, lang = treppe((US, 0.0), (1, 0), (0, 1), 2 * VT, 10, .34, 1.15)
    for s in (-1, 1):
        wange(P, s * VT, s * (VT + .42), [(-.5, yt)] + F[:1] + F[1:-1] + [(lang + .1, y0 + .02), (lang + .35, y0 + .02)])
    if not gross:
        # zwei schlichte Handläufe teilen die Treppe (Foto vom Kronentor)
        alt, g.grp = g.grp, 'nah'
        for q in (-6.1, 5.6):
            H = [(-.25, yt)] + F
            g.tube('Eisen', [P(l, q, y + .90) for l, y in H], .024, 6, age=.3, **K)
            for l, y in H:
                g.tube('Eisen', [P(l, q, y - .05), P(l, q, y + .90)], .020, 6, age=.3, **K)
        g.grp = alt
    # Rasen beiderseits: oben eben, dann geböscht. Neben der Treppe reicht er weiter in den Hof als vor den Flügeln
    for s in (-1, 1):
        for v0, v1, u1, uf in ((VT + .42, 17.9, -59.6, -55.6), (17.9, VE, -60.4, -56.5)):
            a, b = sorted((s * v0, s * v1))
            St = [(UO, yt), (u1 - .5, yt - .01), (u1, yt - .06), (uf - .6, ERDE + .12), (uf, ERDE)]
            for (ua, ya), (ub, yb) in zip(St, St[1:]):
                n = np.cross(np.array(Q(ub, a, yb)) - Q(ua, a, ya), np.array(Q(ua, b, ya)) - Q(ua, a, ya))
                n = n / np.linalg.norm(n) * (1 if n[1] > 0 else -1)
                vier('RasenHang', Q(ua, a, ya), Q(ub, a, yb), Q(ub, b, yb), Q(ua, b, ya), n, True, age=.4,
                     uv=[plan.modell((ua, a)), plan.modell((ub, a)), plan.modell((ub, b)), plan.modell((ua, b))])
            # abgestochene Kante am Fuß
            if v0 > 15:
                vier('Beeterde', Q(uf, a, ERDE), Q(uf + .04, a, y0 - .02), Q(uf + .04, b, y0 - .02), Q(uf, b, ERDE), np.array(Q(1, 0, 0)) - Q(0, 0, 0), True, age=.5)
        # der Absatz zwischen beiden Teilen und das Ende der Böschung
        for v, L0, ri in ((17.9, [(-59.6, yt - .06), (-56.2, ERDE + .12), (-55.6, ERDE)], 1),):
            g.poly('Beeterde', [Q(-60.4, s * v, yt - .06)] + [Q(u, s * v, y) for u, y in L0] + [Q(-55.6, s * v, y0 - .05), Q(-60.4, s * v, y0 - .05)], n=(np.array(Q(0, 1, 0)) - Q(0, 0, 0)) * s, age=.5, **K)
        g.poly('Stone', [Q(-65.6, s * VE, yt), Q(-60.9, s * VE, yt + .02), Q(-60.4, s * VE, yt - .02), Q(-57.1, s * VE, ERDE + .16), Q(-56.4, s * VE, y0 + .06), Q(-56.4, s * VE, y0 - .3), Q(-65.6, s * VE, y0 - .3)],
               n=(np.array(Q(0, 1, 0)) - Q(0, 0, 0)) * s, age=.5, **K)
        # am Ende der Terrasse führen Stufen in den Hof
        treppe((-63.35, s * VE), (0, s), (1, 0), 2.1, 10, .32)
        g.poly('Stone', [Q(-62.3, s * VE, yt)] + [Q(-62.3, s * (VE + .32 * i + d), yt - (yt - y0) / 10 * (i + e)) for i in range(10) for d, e in ((0, 0), (0, 1))] + [Q(-62.3, s * VE, y0)],
               n=np.array(Q(1, 0, 0)) - Q(0, 0, 0), age=.5, **K)


def bau():
    g = Geo()
    terrasse(g)
    hof = _umlauf([tuple(p) for p in HOF])
    raster(g, 'HofSplitt', hof, SPLITT)
    # Das Gelände liegt 3 cm tiefer, ohne eigene Physik sänken Schuhe und Reifen ein
    g.boden(hof, SPLITT)
    # Das Wegekreuz ist eine glatte Decke ohne Fugen (Fotos vom Wall- und vom Kronentor), nur vor dem Semperbau liegen Platten
    for ps, mat in zip(plan.PLATTEN, ('HofWeg',)):
        raster(g, mat, _umlauf([plan.modell(p) for p in ps]), SPLITT + .008)
    for _, umriss, _ in plan.rasen():
        feld(g, umriss)
    for su in (1, -1):
        for sv in (1, -1):
            for frei, (b, li) in enumerate(plan.LINIEN):
                linie(g, plan.streifen(plan.gespiegelt(li, su, sv), b), frei)
            for keil in plan.KEILE:
                flaeche(g, 'Splitt', _umlauf([plan.modell(p) for p in plan.gespiegelt(keil, su, sv)]), BAND, age=.3, ash=0)
            rundbeet(g, plan.modell((plan.BEET[0] * su, plan.BEET[1] * sv)), 1.2)
            m = np.array(plan.BECKEN).mean(0)
            becken(g, plan.gespiegelt(plan.BECKEN, su, sv), plan.modell((m[0] * su, m[1] * sv)))
            # Beckenmauer als Ring; innen steht man auf dem Hofboden im Wasser
            r = _umlauf([plan.modell(p) for p in plan.gespiegelt(plan.BECKEN, su, sv)])
            a, i = _schrumpf(r, -.09), _schrumpf(r, .53)
            g.band(a, NULL - .3, a, NULL + .52)
            g.band(a, NULL + .52, i, NULL + .52)
            g.band(i, NULL + .52, i, NULL - .3)
            sitzplatz(g, su, sv)
    return g
