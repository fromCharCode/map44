"""St. Antonius Löbtau, Einfriedung zur Bünaustraße: verputzte Sockelmauer mit Pfeilern und Stabgitter, zweiflügeliges Tor, Pforte mit Stufen,
Rampe an der Südseite, Schaukasten.

Lagen aus Luftbild und Gelände, Gliederung aus drei Fotos. Annahme: Teilung der nördlichen Felder.
"""
from umfeld import *

O = Ort(-2236.0, 846.0, 16.4)
INFO = {"file": "antonius_hof.glb", "x": O.x, "z": O.z, "y": O.y, "yaw": 0.0, "teilhoehe": 40.0, "zelle": 60.0, "boden": None, "glied": .10,
        "notes": "St. Antonius Löbtau: Sockelmauer mit Stabgitter, Tor, Pforte, Rampe, Schaukasten"}
LX = lambda z: -2230.75 + (z - 822) * .012


def feld(g, z0, z1, oben, gitter, mat='MauerAntonius'):
    """Sockelmauer mit waagerechter Krone (absolute Höhe oben) und Stabgitter darüber"""
    a, b = (LX(z0), z0), (LX(z1), z1)
    w = Wand([O.p(b), O.p(a)])                               # Vorderseite nach Osten
    if w.n[0][0] < 0:
        w = Wand([O.p(a), O.p(b)])
    y = oben - O.y
    u = min(O.tief(a, b), O.tief((a[0] + .6, a[1]), (b[0] + .6, b[1]))) - .4
    g.box(w, 0, w.L, u, y, -.13, .13, mat, faces='ft', **W)
    r = Wand([tuple(w.p[1]), tuple(w.p[0])])
    g.rect(r, 0, r.L, u, y, .13, mat, **W)
    g.box(w, 0, w.L, y, y + .05, -.16, .16, 'KappeAnnen', faces='ftb', **W)
    g.rect(r, 0, r.L, y, y + .05, .16, 'KappeAnnen', **W)
    if gitter:
        stabfeld(g, O, a, b, gitter, y=y + .05, unten=.08, teil=.115, stab=.008, mat='EisenGrau')
    if not lmlib.GROB:
        g.kol([w.xz(0, .13), w.xz(w.L, .13), w.xz(w.L, -.13), w.xz(0, -.13)], u, y + gitter)


def bau():
    g = Geo()
    nord = [822.4, 825.6, 828.8, 832.0, 835.2, 838.3, 841.4, 844.5]
    for a, b in zip(nord[:-1], nord[1:]):
        o = 16.05 if b < 830 else 16.72
        feld(g, a + .2, b - .2, o, .80)
    sued = [849.3, 854.0, 860.9]
    feld(g, 849.5, 853.8, 16.40, .75)
    feld(g, 854.2, 860.7, 16.55, .80)
    feld(g, 861.1, 867.6, 16.85, .80)
    feld(g, 871.0, 875.4, 16.85, .80)
    for z in nord + sued + [867.8, 870.8, 875.6]:
        q = (LX(z), z)
        oben = 16.95 if z < 828 else 17.65 if z < 848 else 17.45 if z < 858 else 17.80
        u = O.h((q[0] + .5, q[1]))
        pfeiler(g, O, q, .42, oben - O.y - u, mat='MauerAntonius', kappe='KappeAnnen', dreh=0, spitz=.03, y=u)
    # zweiflügeliges Tor, beide Flügel nach innen geöffnet
    yt = max(O.h((LX(844.5), 844.9)), O.h((LX(849.3), 848.9))) + .02
    fluegel(g, O, (LX(844.8) - .05, 844.8), 172, 2.2, 1.55, y=yt, mat='EisenGrau')
    fluegel(g, O, (LX(849.0) - .05, 849.0), 188, 2.2, 1.55, y=yt, mat='EisenGrau')
    # Pforte mit Stufen vor dem Pfarrzentrum
    a, b = (LX(870.55), 870.55), (LX(868.05), 868.05)
    y0, y1 = O.h((LX(869) + .8, 869)), 16.80 - O.y
    stufen(g, O, a, b, 1.6, y0, y1, 5, 'StufenGranit')
    fluegel(g, O, (a[0] + .02, a[1] - .02), -90, 2.4, 1.5, y=y0 + .05, mat='EisenGrau')
    # Rampe entlang der Südwand: Betonkante mit Stahlgeländer
    R = [(-2249.6, 849.0), (-2246.6, 848.8), (-2236.6, 848.1)]
    mauer(g, O, R, .22, .20, 'Beton', None, schritt=1.7)
    gelaender(g, O, R, 1.0, (.38, .70, 1.0), 1.7, y=[O.h(q) + .22 for q in R])
    schaukasten(g, O, (-2235.8, 841.2), .95, 1.15, 0, fuss=.80)
    return g


def umriss():
    g = Geo()
    for a, b, o in ((822.4, 828.8, 16.4), (828.8, 844.5, 17.0), (849.3, 860.9, 16.8), (861, 867.8, 17.2), (870.8, 875.6, 17.2)):
        feld(g, a, b, o, 0)
    return g
