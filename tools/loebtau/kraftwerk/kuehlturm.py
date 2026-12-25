"""Kühlturm des Heizkraftwerks: Schale aus Beton mit aufgemalten Feldern und Farbbändern, Schrägstützen, Becken, Leiter.

Halbmesser je Höhe aus dem Laserscan (Kreisanpassung, Streuung 0,1 bis 0,4 m), Kranz, Leiter und Farbfelder nach einem Foto von der
Nossener Brücke. Die Bemalung rechnet der Shader aus der Weltlage. Zahl und Neigung der Schrägstützen sind angenommen.
"""
import kwlib
from kwlib import *

MITTE = (-1341.5, 642.5)
INFO = dict(file='kuehlturm.glb', x=MITTE[0], y=0.0, z=MITTE[1], yaw=0, boden=8.2, ao_weite=9.0, zelle=80.0, teilhoehe=400.0, notes='Kühlturm am Heizkraftwerk Nossener Brücke')
kwlib.ORT[:] = MITTE

SCHALE = [(22.65, 12.3), (21.55, 14.9), (20.6, 17.5), (19.65, 20.0), (18.35, 24.0), (17.2, 28.0), (16.1, 32.0), (15.15, 36.0), (14.5, 40.0), (14.08, 44.0), (13.80, 48.0), (13.62, 52.0), (13.52, 56.0), (13.50, 59.0), (13.52, 62.0)]
GRUND = 8.0
VORN, RECHTS = np.array([-.158, .987]), np.array([.987, .158])       # Blick von der Nossener Brücke, darauf beziehen sich die Winkel


def halb(y):
    return float(np.interp(y, [q[1] for q in SCHALE], [q[0] for q in SCHALE]))


def ort(win, r):
    e = VORN * math.cos(math.radians(win)) + RECHTS * math.sin(math.radians(win))
    return e[0] * r, e[1] * r


def bau():
    g = Geo()
    n = 24 if lmlib.FLACH else 40 if lmlib.GROB else 96
    # Kurve zwischen den Messpunkten verdichten, sonst knickt der Umriss gegen den Himmel
    Y = np.linspace(12.3, 62.0, 9 if lmlib.FLACH else 13 if lmlib.GROB else 26)
    K = np.array(weich(SCHALE, 6))
    R = np.interp(Y, K[:, 1], K[:, 0])
    g.lathe('KTurm', (0, 0), list(zip(R, Y)), n, **N0)
    I = [(q - .35, y) for q, y in zip(R, Y)][::-1]
    g.lathe('KBeton', (0, 0), I if not lmlib.GROB else [I[0], I[len(I) // 2], I[-1]], n, **N0)
    g.lathe('KKranz', (0, 0), [(13.52, 61.85), (14.05, 62.05), (14.25, 62.15), (14.25, 62.85), (14.10, 63.15), (13.05, 63.15), (13.05, 61.9)], n, **N0)
    g.lathe('KBeton', (0, 0), [(22.30, 12.3), (22.65, 12.3)], n, **N0)
    # Becken und dunkler Einbau hinter den Stützen
    g.lathe('KBeton', (0, 0), [(26.6, 7.2), (26.6, 9.05), (26.2, 9.05), (26.2, 8.3)], n, **N0)
    g.lathe('KDunkel', (0, 0), [(20.6, 7.6), (20.6, 13.2)], 32 if not lmlib.FLACH else 16, **N0)
    g.lathe('KDunkel', (0, 0), [(26.2, 8.35), (20.6, 8.36)], n, **N0)
    m = 36
    for i in range(m if not lmlib.FLACH else m // 2):
        a = 360 / (m if not lmlib.FLACH else m // 2) * i
        for q in (-1, 1):
            x0, z0 = ort(a, 24.6)
            x1, z1 = ort(a + q * 4.6, 22.55)
            stab(g, (x0, 7.6, z0), (x1, 12.45, z1), .30, 'KBeton', 8)
    if lmlib.FLACH:
        return g
    # Steigleiter mit Rückenschutz auf der Naht zweier Farbfelder, darauf kleine Schaltkästen
    P = [(ort(33.0, halb(y) + .28), y) for y in np.linspace(9.5, 62.4, 22)]
    P[0] = (ort(33.0, 23.6), 9.5)
    if lmlib.GROB:
        g.tube('KDunkel', [(p[0], y, p[1]) for p, y in P], .20, 3, **N0)
    else:
        for q in (-.24, .24):
            g.tube('KStahlD', [(p[0] + RECHTS[0] * q * .84, y, p[1] + RECHTS[1] * q * .84) for p, y in P], .035, 5, **N0)
        vor, g.grp = g.grp, 'nah'
        for y in np.arange(9.8, 62.2, .33):
            x, z = ort(33.0, (halb(y) if y > 12.3 else 23.3) + .28)
            stab(g, (x - RECHTS[0] * .2, y, z - RECHTS[1] * .2), (x + RECHTS[0] * .2, y, z + RECHTS[1] * .2), .014, 'KStahlD', 4)
        g.grp = vor
        t = np.array(ort(33.0, 1.0))
        q = np.array([-t[1], t[0]])
        for y in np.arange(12.6, 62.2, 1.1):                        # Bügel
            r = halb(y) + .28
            g.tube('KStahlD', [(*(t * (r + .72 * math.sin(a)) + q * .36 * math.cos(a))[:1], y, (t * (r + .72 * math.sin(a)) + q * .36 * math.cos(a))[1]) for a in np.linspace(0, math.pi, 7)], .016, 4, **N0)
    for y in (56.2, 36.0, 26.2):
        x, z = ort(35.0, halb(y) + .3)
        w = Wand([(x - RECHTS[0] * .35, z - RECHTS[1] * .35), (x + RECHTS[0] * .35, z + RECHTS[1] * .35)])
        g.box(w, 0, .7, y - .45, y + .45, -.3, .3, 'KDunkel', **N0)
    if not lmlib.GROB:
        for r, y in ((14.0, 64.2),):
            for k in range(8):
                x, z = ort(45 * k, r)
                stab(g, (x, 63.1, z), (x, 65.2, z), .02, 'KStahl', 4)
        g.kol([ort(a, 23.4) for a in range(360, 0, -20)], 7.0, 14.0)
        g.kol([ort(a, 18.0) for a in range(360, 0, -20)], 14.0, 28.0)
        g.kol([ort(a, 14.6) for a in range(360, 0, -20)], 28.0, 63.0)
    return g
