"""Seitenflügel des Militärhistorischen Museums: Eckrisalit mit Giebel, Längsseite mit dreizehn Achsen, Rückseite, Hofseite, Walmdach"""
import mhlib
from mhlib import *
from mh_mitte import portalquader, _facette, unten_um, ENDE_W, ENDE_O, C0, VA


def portal_block(g, w, m):
    """Bossenportal wie am Haupteingang, mit beschlagenem Stahltor"""
    r, y1 = 1.72, 3.10
    op = Op(m, 2 * r, .02, y1, 'arch')
    dep = .52
    g.rect(w, m - r, m + r, TIEF, .02, 0, SOCKEL, age=.6, ash=0)
    s = op.ss()
    if lmlib.FLACH:
        g.between(w, s, op.lo(s), op.hi(s), .06, 'MhTorgrau', **N0)
        return op
    g.sweep(PUTZ, op.contour(), [(.12, 0), (.10, .045), (0, .045), (0, -dep)] if not lmlib.GROB else [(.6, 0), (.6, .12), (0, .12), (0, -dep)], w=w, plane='v', age=.45, ash=0)
    z = -dep + .03
    g.between(w, s, op.lo(s), op.hi(s), z, 'MhTorgrau', **N0)
    if lmlib.GROB:
        return op
    bo = lambda h, a0, a1, n: [(h * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y1 + h * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    K = [[(1.84, 1.43), (1.84, 2.02), (2.89, 2.02), (2.89, 1.43)], [(1.84, 2.02), (1.84, 2.62), (2.42, 2.62), (2.42, 2.02)], [(1.84, 2.62), (1.84, 3.21), (2.89, 3.21), (2.89, 2.62)],
         [(1.84, 3.21)] + bo(1.84, 6, 37, 5) + bo(2.38, 34.5, 2.7, 5), bo(1.84, 37, 57, 4) + [(1.31, 5.08), (1.97, 5.08), (1.97, 4.44)], bo(1.84, 57, 83, 5) + bo(2.38, 84.5, 56.5, 5)]
    for sg in (-1, 1):
        for k in K:
            k = [(m + sg * a, b) for a, b in k]
            _facette(g, w, k if inhalt(k) < 0 else k[::-1], .17, PUTZ)
    g.box(w, m - .21, m + .21, y1 + r - .02, 5.64, 0, .26, PUTZ, faces='flrtb', **P)
    konsole(g, w, m, y1 + r + .04, 5.60, .30, .40, PUTZ, **P)
    # Tor: zwei Flügel, Bänder mit Nieten, Ringe
    g.box(w, m - .035, m + .035, .02, op.top - .02, z, z + .05, 'MhTorgrau', faces='flr', **N0)
    vor, g.grp = g.grp, 'nah'
    for i in range(9):
        y = .30 + .56 * i
        h = op.half(y) - .05
        if y > op.top - .2 or h < .3:
            continue
        for x in np.arange(-h + .16, h, .42):
            g.scheibe(w, m + x, y, [(.036, z), (.032, z + .018), (0, z + .030)], 6, 'MhTorgrau', **N0)
    for sg in (-1, 1):
        a, b = sorted((m + sg * .10, m + sg * (r - .10)))
        for y in (.75, 2.55):
            g.box(w, a, b, y - .05, y + .05, z, z + .018, 'MhTorgrau', faces='ftb', **N0)
        R = [w.xz(m + sg * .52 + .10 * math.cos(q), z + .05) for q in np.linspace(0, 2 * math.pi, 13)]
        g.tube('MhGuss', [(x, 1.30 + .10 * math.sin(q), v) for (x, v), q in zip(R, np.linspace(0, 2 * math.pi, 13))], .018, 6, **N0)
        g.scheibe(w, m + sg * .52, 1.44, [(.10, z), (.09, z + .05), (.04, z + .09), (0, z + .10)], 10, 'MhGuss', **N0)
    g.grp = vor
    return op


def risalit(g, sg):
    """Eckrisalit: drei Achsen, vier Pilaster, Dreiecksgiebel mit Reiter"""
    a, b = RISW if sg < 0 else RISO
    w = Wand([(a, VR), (b, VR)])
    ax = [q - a for q in (WEST_A[1:4] if sg < 0 else OST_A[1:4])]
    m = ax[1]
    op = portal_block(g, w, m)
    ops = [bogenfenster(g, w, c) for c in (ax[0], ax[2])] + [op]
    lochwand(g, w, 0, w.L, .0, GU0 + .02, ops, mat=PUTZ, **P)
    if not lmlib.GROB:
        for c, k in ((ax[0], 0), (ax[2], 1)):
            schluss(g, w, c)
            for i in range(7):
                K = [(0, FUGEN[i]), (0, FUGEN[i + 1])] + mhlib._rand(c, -1, i)[::-1] if k == 0 else mhlib._rand(c, 1, i) + [(w.L, FUGEN[i + 1]), (w.L, FUGEN[i])]
                quader(g, w, mhlib._sauber(K))
        # Mittelfeld: Schichten bis an die Bossen
        portalquader(g, w, m, ax[0], ax[2])
    obergeschoss(g, w, 0, w.L, ax, 'seg', pil=[.50, (ax[0] + ax[1]) / 2, (ax[1] + ax[2]) / 2, w.L - .50])
    for Q in ([(a, 0), (a, VR), (a + m - 1.78, VR)], [(a + m + 1.78, VR), (b, VR), (b, 0)]):
        g.sweep(SOCKEL, Q, SOCKELPROFIL[:4], smooth=False, age=.5, ash=0)
        g.sweep(PUTZ, Q, SOCKELPROFIL[3:], smooth=False, **PS)
    # Seitenwände: gequadert, ohne Fenster
    for x, innen in ((a, sg > 0), (b, sg < 0)):
        s = Wand([(x, 0), (x, VR)]) if x == a else Wand([(x, VR), (x, 0)])
        g.rect(s, 0, s.L, SO, AR, 0, PUTZ, **P)
        quaderung(g, s, 0, s.L, [])
        pilaster(g, s, s.L - .44 if x == a else .44)
        pilaster(g, s, .30 if x == a else s.L - .30, b=.52)
        lueftung(g, s, 2.6)
    # Giebel
    L = w.L
    mitte = L / 2
    hoch = 17.93
    e = VORK
    st = lambda s: KR1 + .02 + (hoch - KR1 - .05) * (1 - abs(s - mitte) / (mitte + e))
    s = np.array([0, mitte, L])
    if not lmlib.FLACH:
        g.between(w, s, np.full(3, KR1), np.array([st(0), st(mitte), st(L)]), .02, PUTZ, **P)
        pr = [(0, 0), (0, .37), (-.07, .36), (-.10, .28), (-.24, .26), (-.26, .13), (-.33, .09), (-.36, .02)]
        g.sweep(PUTZ, [(-e, KR1 + .02), (mitte, hoch), (L + e, KR1 + .02)], pr if not lmlib.GROB else [(0, -.2), (0, .37), (-.33, .30), (-.33, .02)], w=w, plane='v', caps=True, smooth=False, **PS)
        o = [w.xz(q, d) for q, d in ((-e, .37), (mitte, .37), (L + e, .37), (L + e, -.3), (mitte, -.3), (-e, -.3))]
        for i, j, k, l in ((0, 1, 4, 5), (1, 2, 3, 4)):      # Blechabdeckung auf den Giebelschrägen
            Y = [KR1 + .03, hoch + .01, KR1 + .03, KR1 + .03, hoch + .01, KR1 + .03]
            q = [(o[t][0], Y[t], o[t][1]) for t in (i, j, k, l)]
            vieleck(g, 'MhZink', q, (0, 1, 0), 9.0, **N0)
        r = Wand([w.xz(L + e, -.3), w.xz(-e, -.3)])
        g.between(r, np.array([0, r.L / 2, r.L]), np.full(3, KR1), np.array([KR1 + .02, hoch, KR1 + .02]), 0, PUTZ, **P)
    else:
        g.between(w, s, np.full(3, KR1), np.array([KR1 + .2, hoch, KR1 + .2]), .2, PUTZ, **PS)
    if not lmlib.GROB:
        reiter(g, w, mitte - .1, 16.72)
    # Attikaband hinter dem Giebel
    t = .32
    for x, y in ((a, a), (b, b)):
        i = x + t if x == a else x - t
        s = Wand([(i, 0), (i, VR - t)]) if x == a else Wand([(i, VR - t), (i, 0)])
        g.rect(s, 0, s.L, KR1, AT + .20, 0, PUTZ, **P)
        rinne(g, *((s.xz(0, 0), s.xz(s.L, 0))), y=AT + .10)
    s = Wand([(a + t, VR - t), (b - t, VR - t)])
    g.rect(s, 0, 4.2, KR1, AT + .30, 0, PUTZ, **P)
    g.rect(s, s.L - 4.2, s.L, KR1, AT + .30, 0, PUTZ, **P)
    # Dach des Risalits: flacher First, hinten in den Walm laufend
    f = lambda q, v: 18.02 - .135 * abs(q - (a + b) / 2)
    c = (a + b) / 2
    kehle = lambda q: -(f(q, 0) - 17.0) / NEIG
    e = 7.95
    dachplan(g, [(c, VR - .1), (c, kehle(c)), (c + e, kehle(c + e)), (c + e, VR - .1)], lambda q, v: 18.02 - .135 * (q - c))
    dachplan(g, [(c - e, VR - .1), (c - e, kehle(c - e)), (c, kehle(c)), (c, VR - .1)], lambda q, v: 18.02 + .135 * (q - c))


def reiter(g, w, s, y):
    """flaches Relief im Giebelfeld: springendes Pferd mit Reiter"""
    k = PS
    vor, g.grp = g.grp, 'nah'
    def ei(x, h, a, b, d, t=.0):
        g.scheibe(w, s + x, y + h, [(a, .02), (a * .85, .02 + d * .7), (a * .45, .02 + d), (0, .02 + d * 1.05)], 14, PUTZ, sq=(1.0, b / a), **k)
    def glied(P_, r):
        g.tube(PUTZ, [f3(w, s + a, .05, y + b) for a, b in P_], r, 6, **k)
    ei(.0, .0, .48, .24, .13)
    ei(-.42, .06, .24, .24, .13)
    ei(.38, .02, .26, .26, .13)
    glied([(-.48, .16), (-.66, .40), (-.76, .56)], .11)
    ei(-.90, .54, .20, .10, .11)
    glied([(-.50, -.10), (-.80, -.22), (-.72, -.48)], .06)
    glied([(-.40, -.12), (-.64, -.40), (-.88, -.44)], .055)
    glied([(.44, -.12), (.62, -.40), (.50, -.66)], .065)
    glied([(.34, -.14), (.40, -.44), (.66, -.62)], .06)
    glied([(.60, .12), (.86, .10), (.98, -.18)], .05)
    ei(.02, .48, .17, .28, .13)
    ei(-.02, .88, .12, .14, .12)
    glied([(.02, .60), (-.26, .56), (-.40, .40)], .05)
    glied([(.04, .24), (-.14, -.08), (-.06, -.36)], .065)
    glied([(.08, .60), (.40, .84), (.74, 1.02)], .045)
    g.grp = vor


def bau_fluegel(sg):
    LAMPEN.clear()
    g = Geo()
    aussen, innen = (W0, W1) if sg < 0 else (O1, O0)
    ra, rb = RISW if sg < 0 else RISO
    AX = WEST_A if sg < 0 else OST_A
    risalit(g, sg)
    # kurze Frontstücke neben dem Risalit
    if sg < 0:
        stuecke = [((W0, 0), (ra, 0), AX[0], 'drei', True), ((rb, 0), (ENDE_W, 0), AX[4], 'seg', False)]
    else:
        stuecke = [((ENDE_O, 0), (ra, 0), AX[0], 'seg', False), ((rb, 0), (O1, 0), AX[4], 'drei', True)]
    for a, b, c, art, ecke in stuecke:
        w = Wand([a, b])
        s = c - a[0]
        erdgeschoss(g, w, 0, w.L, [s])
        obergeschoss(g, w, 0, w.L, [s], art, pil=([.44] if sg < 0 else [w.L - .44]) if ecke else [])
        lueftung(g, w, s)
        if not ecke:
            fallrohr(g, w, .33 if sg < 0 else w.L - .33)
        rinne(g, a, b)
    # Längsseite
    v0, v1 = 0.0, HINTEN
    w = Wand([(aussen, v1), (aussen, v0)]) if sg < 0 else Wand([(aussen, v0), (aussen, v1)])
    s_ = (lambda v: v - v1) if sg < 0 else (lambda v: -v)
    ax = [s_(v) for v in LANG_A]
    pil = [s_(v + A / 2) for v in LANG_A[1:]]
    pil += [.44, w.L - .44]
    arten = {3: 'tuer', 9: 'tuer', 11: 'lamelle', 12: 'lamelle'}
    tueren = erdgeschoss(g, w, 0, w.L, ax, arten)
    obergeschoss(g, w, 0, w.L, ax, 'drei', pil=pil, mezz={12: 'lamelle'})
    for c in ax:
        lueftung(g, w, c)
    for p in pil[:-2]:                                      # Pfeilerstreifen im Attikaband über den Pilastern
        if not lmlib.FLACH:
            g.box(w, p - .42, p + .42, KR1 + .02, AT, -.10, -.03, PUTZ, faces='flr', **P)
    for q in (s_(-30.4), .98, w.L - .98):
        fallrohr(g, w, q)
    rinne(g, w.xz(0, 0), w.xz(w.L, 0))
    # Rückseite
    h = Wand([(W1, HINTEN), (W0, HINTEN)]) if sg < 0 else Wand([(O1, HINTEN), (O0, HINTEN)])
    x0 = h.xz(0, 0)[0]
    axh = [x0 - q for q in (AX[::-1])]
    reihe = {4: 'stahl', 3: 'lamelle', 2: 'stahl'} if sg < 0 else {0: 'fenster', 2: 'stahl'}
    th = erdgeschoss(g, h, 0, h.L, axh, reihe)
    pih = [(axh[i] + axh[i + 1]) / 2 for i in range(4)] + [.44, h.L - .44]
    obergeschoss(g, h, 0, h.L, axh, 'drei', pil=pih, mezz={4: 'lamelle'} if sg < 0 else None)
    for c in axh:
        lueftung(g, h, c)
    rinne(g, h.xz(0, 0), h.xz(h.L, 0))
    # Gesimse um den ganzen Flügel: Türen unterbrechen nur den Sockel
    Q = [(W1, HINTEN), (W0, HINTEN), (W0, 0), (ra, 0), (ra, VR), (rb, VR), (rb, 0), (ENDE_W, 0)] if sg < 0 else [(ENDE_O, 0), (ra, 0), (ra, VR), (rb, VR), (rb, 0), (O1, 0), (O1, HINTEN), (O0, HINTEN)]
    g.sweep(PUTZ, Q, GURT, smooth=False, **PS)
    g.sweep(PUTZ, Q, KRANZ, smooth=False, **PS)
    if not lmlib.GROB:
        g.sweep(PUTZ, Q, [(0, FB - .14), (.05, FB - .11), (.05, FB - .02), (0, FB)], smooth=False, **PS)
    sockelzug(g, h, th, w, tueren, sg, ra, rb)
    # Attikaband
    r = -.10
    for a, b in zip(Q[:-1], Q[1:]):
        if VR in (a[1], b[1]):
            continue
        k = Wand([a, b])
        g.rect(k, .10 if a in ((W0, HINTEN), (W0, 0), (O1, 0), (O1, HINTEN)) else 0, k.L - (.10 if b in ((W0, HINTEN), (W0, 0), (O1, 0), (O1, HINTEN)) else 0), KR1, AT, r, PUTZ, **P)
    # Hof
    H = Wand([(W1, HOFWAND), (W1, HINTEN)]) if sg < 0 else Wand([(O0, HINTEN), (O0, HOFWAND)])
    Vh = [-64.75 + 4.93 * i for i in range(8)]
    axo = [(HOFWAND - v) if sg < 0 else (v - HINTEN) for v in Vh]
    hofwand(g, H, 0, H.L, axo, {1: 'fenster'}, felder=(4,) if sg < 0 else ())
    for c in axo[::2]:
        lueftung(g, H, c)
    fallrohr(g, H, H.L - .5 if sg < 0 else .5)
    rinne(g, H.xz(0, 0), H.xz(H.L, 0))
    # Dach
    a, b = min(aussen, innen), max(aussen, innen)
    u = .16
    c = (a + b) / 2
    f = (b - a) / 2 + u
    vm, hm = u - f, HINTEN - u + f
    ho = lambda s, v: 17.0 + (f - abs(s - c)) * NEIG
    ki = 1 if sg < 0 else -1                                # Richtung zum Mitteltrakt
    dachplan(g, _um([(a - u, u), (b + u, u), (c, vm)]), lambda s, v: 17.0 + (u - v) * NEIG)
    dachplan(g, _um([(a - u, HINTEN - u), (b + u, HINTEN - u), (c, hm)]), lambda s, v: 17.0 + (v - HINTEN + u) * NEIG)
    out = c - ki * f
    dachplan(g, _um([(out, u), (c, vm), (c, hm), (out, HINTEN - u)]), lambda s, v: 17.0 + (f - ki * (c - s)) * NEIG)
    inn = c + ki * f
    dachplan(g, _um([(inn, HOFWAND - u), (c, vm), (c, hm), (inn, HINTEN - u)]), lambda s, v: 17.0 + (f - ki * (s - c)) * NEIG)
    # Das Dach des Mitteltrakts läuft bis zum First des Flügels durch, zwischen Grat und Kehle liegen seine beiden Endstücke
    dachplan(g, _um([(inn, u), (c, vm), (inn, vm)]), lambda s, v: 17.0 + (u - v) * NEIG)
    dachplan(g, _um([(inn, vm), (c, vm), (inn, HOFWAND - u)]), hof_h)
    if not lmlib.GROB:
        # Lüfter nach dem amtlichen Luftbild
        west = (((-55.5, -65.0), .9), ((-40.0, -61.7), .7), ((-44.5, -54.5), .7), ((-48.6, -59.5), .9), ((-47.6, -50.5), .7), ((-43.9, -45.4), 1.2), ((-43.9, -35.0), 1.2),
                ((-43.9, -25.0), 1.2), ((-44.1, -17.4), 1.1), ((-50.7, -15.0), .8))
        ost = (((37.6, -61.8), .8), ((46.7, -60.0), .9), ((53.0, -64.6), 1.0), ((56.4, -59.3), .8), ((44.9, -50.4), .8), ((40.3, -50.8), 1.2), ((40.3, -45.7), 1.2),
               ((40.4, -35.2), 1.2), ((40.4, -25.3), 1.2), ((40.4, -17.0), 1.2), ((51.1, -29.4), 1.0), ((48.4, -15.2), .8))
        for (s, v), br in west if sg < 0 else ost:
            aufbau(g, s, v, ho(s, v), br, .85)
        kollision(g, sg)
    return an_ort(g, mitte(sg))


def _um(Q):
    return Q if inhalt(Q) > 0 else Q[::-1]


def sockelzug(g, h, th, w, tw, sg, ra, rb):
    """Sockel mit Lücken an den Türen, an den Ecken auf Gehrung"""
    def teil(P_):
        g.sweep(SOCKEL, P_, SOCKELPROFIL[:4], smooth=False, age=.5, ash=0)
        g.sweep(PUTZ, P_, SOCKELPROFIL[3:], smooth=False, **PS)
    vorn = [((rb, 0), (ENDE_W, 0))] if sg < 0 else [((ENDE_O, 0), (ra, 0))]
    for a, b in vorn:
        teil([a, b])
    kette = [(h, sorted(th)), (w, sorted(tw))] if sg < 0 else [(w, sorted(tw)), (h, sorted(th))]
    anfang = [] if sg < 0 else [(rb, 0)]
    lauf = anfang + [kette[0][0].xz(0, 0)]
    for i, (k, T) in enumerate(kette):
        for a, b in T:
            lauf.append(k.xz(a, 0))
            teil(lauf)
            lauf = [k.xz(b, 0)]
        lauf.append(k.xz(k.L, 0))
    if sg < 0:
        lauf.append((ra, 0))
    teil(lauf)


def mitte(sg):
    return (-47.8, -30.0) if sg < 0 else (47.5, -30.0)


def kollision(g, sg):
    ra, rb = RISW if sg < 0 else RISO
    R = [(W0, HINTEN), (W0, 0), (ra, 0), (ra, VR), (rb, VR), (rb, 0), (W1, 0), (W1, HINTEN)] if sg < 0 else [(O0, HINTEN), (O0, 0), (ra, 0), (ra, VR), (rb, VR), (rb, 0), (O1, 0), (O1, HINTEN)]
    g.kol(R, TIEF, AT)
    g.boden(R, AT)
