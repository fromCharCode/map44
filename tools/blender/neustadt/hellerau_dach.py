"""Festspielhaus Hellerau, Dächer: Satteldach des Saalbaus mit Gauben und Dachluken, Dächer der Seitenflügel um die beiden Lichthöfe,
Längswände des Saalbaus über den Seitenflügeln, Glasdächer der Höfe, Kollision."""
from helleraulib import *

INFO = info('hellerau_dach.glb', 'Dächer, Gauben und Lichthöfe des Festspielhauses Hellerau, Obergaden des Saalbaus')
FD, XA, YA = FI - .17, 9.17, 15.195                       # Ziegelfläche des Saalbaus: liegt hinter der Aufkantung etwas tiefer als der Ortgang
NH = (FD - YA) / XA
UE = .37                                                    # Dachüberstand am Giebel


def hauptdach(g):
    z1, zi = PZ + UE - .01, PZ + .14                        # Stirn der Traufe, Innenkante der Aufkantung am Ortgang
    for e in (-1, 1):
        P = [(e * XA, YA, zi), (e * XA, YA, -zi), (0, FD, -zi), (0, FD, zi)]
        flaeche(g, ZIEGEL, P, age=.42, ash=1)
        # Traufe: Hängeplatte und liegende Rinne, an beiden Giebeln als Knick sichtbar
        L = [(KX, z1 + .01), (KX, -z1 - .01)] if e > 0 else [(-KX, -z1 - .01), (-KX, z1 + .01)]
        if lmlib.FLACH:
            g.sweep('SteinHell', L, [(-.28, 14.99), (.27, 14.99), (.27, 15.24), (-.26, 15.28)], caps=True, smooth=False, age=.3, ash=0)
            continue
        g.sweep('SteinHell', L, [(-.60, 14.99), (.255, 14.99), (.27, 15.0), (.27, 15.16), (.26, 15.17), (-.60, 15.17)], caps=True, smooth=False, age=.25, ash=0)
        g.sweep(SCHWARZ, L, [(.20, 15.168), (.285, 15.168), (.290, 15.225), (.280, 15.235), (.265, 15.225), (.24, 15.18), (.05, 15.185), (-.05, 15.24)], caps=True, smooth=False, age=.3, ash=0)
        w = seite(e, KX, -KZ, KZ)
        g.sweep('SteinHell', [(-KZ, 0), (KZ, 0)], [(.02, 14.78), (.045, 14.80), (.05, 14.86), (.085, 14.95), (.09, 14.995)], w=w, caps=True, smooth=False, age=.3, ash=0)
    first(g, (0, FD, zi), (0, FD, -zi), .095, ZIEGEL, .015, age=.35)
    if not lmlib.GROB:
        for q in (-1, 1):
            firstende(g, (0, FD + .015, q * zi), (0, 0, q), .095)
        for z in (-26.6, 0, 26.6):                           # Fangstangen des Blitzschutzes
            g.tube('Zink', [(0, FD + .05, z), (0, FD + .9, z), (0, FD + 2.55, z)], [.022, .018, .007], 5, **N0)
        vor, g.grp = g.grp, 'nah'
        for z in np.arange(-25, 25.1, 2.5):
            g.tube('Zink', [(0, FD + .10, z), (0, FD + .20, z)], .009, 4, **N0)
        g.tube('Zink', [(0, FD + .20, -26.6), (0, FD + .20, 26.6)], .005, 4, **N0)
        g.grp = vor
    for e in (-1, 1):
        for i, z in enumerate((-13.05, -4.35, 4.35, 13.05)):
            gaube(g, (e * 8.30, z), (e, 0), FD - NH * 8.30, seed=i, b=.49, hoch=1.14, neig=NH)
        for z in (-25.30, 25.30):
            luke(g, e, z)


def luke(g, e, z):
    """Rauchabzug neben dem Giebel: flacher Blechkranz mit Glasflügel"""
    a, b, h = 6.62, 7.90, .14
    n = np.array([NH * e, 1.0, 0]) / math.hypot(NH, 1)
    p = lambda x, dz, t: tuple(np.array([e * x, FD - NH * x, z + dz]) + n * t)
    R = [(a, -.67), (b, -.67), (b, .67), (a, .67)]
    O = [p(x, d, h) for x, d in R]
    if not lmlib.GROB:
        for i in range(4):
            u, v = R[i], R[(i + 1) % 4]
            m = np.array([(u[0] + v[0]) / 2 - (a + b) / 2, (u[1] + v[1]) / 2])
            nn = np.array([np.sign(m[0]) * e if abs(m[0]) > .1 else 0, -NH * np.sign(m[0]) if abs(m[0]) > .1 else 0, np.sign(m[1]) if abs(m[0]) < .1 else 0], float)
            g.poly('Zink', [p(*u, 0), p(*v, 0), p(*v, h), p(*u, h)], n=tuple(nn / np.linalg.norm(nn)), **N0)
    g.poly('Zink', O, n=tuple(n), **N0)
    g.poly('GlasDach', [p(x, d, h + .008) for x, d in ((a + .10, -.57), (b - .10, -.57), (b - .10, .57), (a + .10, .57))], n=tuple(n), **N0)


def obergaden(g):
    """Längswände des Saalbaus über den niedrigen Dächern"""
    for e in (-1, 1):
        w = seite(e, KX, -KZ, KZ)
        for z0, z1, u in ((WZ - .2, KZ, DU), (-KZ, -WZ + .2, DU), (-WZ + .2, WZ - .2, 6.9)):
            s0, s1 = sorted((-e * z0, -e * z1))
            putzwand(g, w, s0, s1, u, 14.99, alt=.26)
        L = [(KX, KZ), (KX, -KZ)] if e > 0 else [(-KX, -KZ), (-KX, KZ)]
        architrav(g, L)
        for q in (-1, 1):
            s = -e * q * KZ
            quaderband(g, w, *sorted((s, s + e * q * .37)), .0, AR - .02, 120 + e + 3 * q)


def fluegeldach(g, e):
    """Dach eines Seitenflügels: drei Trakte um den Hof, außen gewalmt, innen Kehlen"""
    H = lambda x, y, z: (e * x, y, z)
    K = dict(age=.24, ash=1)
    fl = lambda P, **k: flaeche(g, ZIEGEL, [H(*p) for p in P], **(dict(K, **k)))
    # Außenflächen: unten 85 cm flacher (Aufschiebling), dann gerade zum First
    kx, kz, ky = WX - .65, WZ - .65, 8.70
    tx, tz, ty = WX + .03, WZ + .03, 8.36
    for q, al, fz in ((1, .20, FZ_), (-1, .34, FN_)):
        fl([(KX, ky, q * kz), (kx, ky, q * kz), (FX_, FF, fz), (KX, FF, fz)], age=al)
        fl([(KX, ty, q * tz), (tx, ty, q * tz), (kx, ky, q * kz), (KX, ky, q * kz)], age=al)
    fl([(kx, ky, kz), (kx, ky, -kz), (FX_, FF, FN_), (FX_, FF, FZ_)])
    fl([(tx, ty, tz), (tx, ty, -tz), (kx, ky, -kz), (kx, ky, kz)])
    # Innenflächen
    fl([(KX, HT, HS), (HX, HT, HS), (FX_, FF, FZ_), (KX, FF, FZ_)], age=.4)
    fl([(KX, HT, HN), (HX, HT, HN), (FX_, FF, FN_), (KX, FF, FN_)], age=.22)
    fl([(HX, HT, HS), (HX, HT, HN), (FX_, FF, FN_), (FX_, FF, FZ_)], age=.3)
    # Firste und Grate
    for a, b in (((KX, FF, FZ_), (FX_, FF, FZ_)), ((FX_, FF, FZ_), (FX_, FF, FN_)), ((FX_, FF, FN_), (KX, FF, FN_)),
                 ((FX_, FF, FZ_), (kx, ky, kz)), ((FX_, FF, FN_), (kx, ky, -kz)), ((kx, ky, kz), (tx, ty, tz)), ((kx, ky, -kz), (tx, ty, -tz))):
        first(g, H(*a), H(*b), .105, ZIEGEL, .02, age=.22)
    P = [(KX, WZ), (WX, WZ), (WX, -WZ), (KX, -WZ)] if e > 0 else [(-KX, -WZ), (-WX, -WZ), (-WX, WZ), (-KX, WZ)]
    traufgesims(g, P)
    if not lmlib.GROB:
        kante = [(KX, tz), (tx, tz), (tx, -tz), (KX, -tz)]   # Stirn der untersten Ziegelreihe
        kante = kante if e > 0 else [(-a, b) for a, b in kante[::-1]]
        g.sweep(ZIEGEL, kante, [(-.02, ty - .05), (0, ty - .045), (0, ty)], smooth=False, age=.45, ash=0)
        for q in (-1, 1):                                     # Bleianschluss an der Wand des Saalbaus
            for (za, ya), (zb, yb) in (((tz, ty), (kz, ky)), ((kz, ky), (abs(FZ_ if q > 0 else FN_), FF))):
                L = [H(KX + .012, ya + .16, q * za), H(KX + .012, yb + .16, q * zb), H(KX + .012, yb, q * zb), H(KX + .012, ya, q * za)]
                g.poly(SCHWARZ, L, n=(e, 0, 0), age=.3, ash=0)
        vor, g.grp = g.grp, 'nah'
        for z in np.arange(-16, 16.1, 2.0):                    # Dachhaken unter dem First
            g.box(Flucht((e * (FX_ + .55), z - .5), (e * (FX_ + .55), z + .5), -.5), -.02, .02, FF - .57, FF - .40, -.05, .05, 'Zink', **N0)
        g.grp = vor
    # Gauben
    ns, nn, no = (FF - ky) / (kz - FZ_), (FF - ky) / (kz + FN_), (FF - ky) / (kx - FX_)
    zs, zn = WZ - .85, WZ - 1.10                              # Stirnen der Gauben im Süden und Norden
    f = FF - ns * (zs - FZ_)
    for i, x in enumerate((13.43, 17.06)):
        gaube(g, (e * x, zs), (0, 1), f, seed=i, neig=ns)
    for i, x in enumerate((12.10, 15.88, 19.60)):
        gaube(g, (e * x, -zn), (0, -1), FF - nn * (zn + FN_), seed=i + 1, neig=nn)
    for i, z in enumerate((17.55, 7.0, 3.78, 0, -3.78, -7.0, -17.40)):
        gaube(g, (e * 25.55, z), (e, 0), FF - no * (25.55 - FX_), seed=i, neig=no)


def hof(g, e):
    """Lichthof: graues Blechdach im Norden, Kiesrand und Glasoberlichter im Rest; nur von oben zu sehen"""
    yd, yg = 9.55, 8.60
    x0, x1 = KX, HX
    H = lambda x, y, z: (e * x, y, z)
    flaeche(g, 'Blechdeck', [H(x0, yd, -9.3), H(x1, yd, -9.3), H(x1, yd + .15, HN), H(x0, yd + .15, HN)], 2.5, age=.3, ash=0)
    flaeche(g, 'Kies', [H(x0, yg, HS), H(x1, yg, HS), H(x1, yg, -9.3), H(x0, yg, -9.3)], 3, age=.4, ash=0)
    # Hofwände bis unter die Traufen
    A, B, C, D = (e * x0, -9.3), (e * x1, -9.3), (e * x1, HS), (e * x0, HS)
    wand = lambda a, b, y0, y1, m='PutzCreme': g.rect(Flucht(a, b), 0, math.dist(a, b), y0, y1, 0, m, age=.4, ash=0)
    for (a, b), n, y1 in (((A, B), (0, 1), yd), ((D, C), (0, -1), HT), ((B, C), (-e, 0), HT), (((e * x1, -9.3), (e * x1, HN)), (-e, 0), HT), (((e * x0, HN), (e * x1, HN)), (0, 1), HT)):
        t = np.array([n[1], -n[0]])
        u, v = (a, b) if (np.array(b) - np.array(a)) @ t > 0 else (b, a)
        wand(u, v, yg if y1 != HT or a[1] > -9.4 and b[1] > -9.4 else yd - .02, y1)
    if lmlib.FLACH:
        flaeche(g, 'GlasDach', [H(11.0, yg + .5, 6.2), H(16.0, yg + .5, 6.2), H(16.0, yg + .5, -7.0), H(11.0, yg + .5, -7.0)], 6, **N0)
        return
    # Glasdach: acht kleine Satteldächer hintereinander auf einem niedrigen Kranz
    a, b, z0, z1, k = 11.0, 16.0, -7.0, 6.2, 8
    R = [(e * a, z1), (e * b, z1), (e * b, z0), (e * a, z0)]
    R = R if e > 0 else R[::-1]
    g.sweep('Zink', R, [(.06, yg - .02), (.06, yg + .42), (-.10, yg + .44)], closed=True, smooth=False, **N0)
    s = (z1 - z0) / k
    for i in range(k):
        u, v = z0 + i * s, z0 + (i + 1) * s
        m = (u + v) / 2
        for p, q in ((u, m), (v, m)):
            flaeche(g, 'GlasDach', [H(a, yg + .44, p), H(b, yg + .44, p), H(b, yg + .95, q), H(a, yg + .95, q)], 6, **N0)
            if not lmlib.GROB:
                for x in np.linspace(a, b, 8):
                    g.tube('Zink', [H(x, yg + .45, p), H(x, yg + .96, q)], .016, 4, **N0)
        for x, n in ((a, -e), (b, e)):
            g.poly('GlasDach', [H(x, yg + .44, u), H(x, yg + .44, v), H(x, yg + .95, m)], n=(n, 0, 0), **N0)
        g.tube('Zink', [H(a, yg + .96, m), H(b, yg + .96, m)], .03, 4, **N0)


def kollision(g):
    g.kol([(-KX, KZ), (KX, KZ), (KX, -KZ), (-KX, -KZ)], DU, 14.9)
    a = [(-9.4, 27.7), (9.4, 27.7), (9.4, -27.7), (-9.4, -27.7)]
    b = [(-.05, 27.7), (.05, 27.7), (.05, -27.7), (-.05, -27.7)]
    g.band(a, 15.1, b, FI)
    for e in (-1, 1):
        r = lambda x0, x1, z: [(e * x0, z), (e * x1, z), (e * x1, -z), (e * x0, -z)]
        g.kol(r(KX, WX - .06, WZ - .06), DU, 8.1)
        g.band(r(KX, WX + .3, WZ + .3), 8.3, r(KX, FX_, FZ_), FF)
        i = [(e * KX, FZ_), (e * FX_, FZ_), (e * FX_, -FZ_), (e * KX, -FZ_)]
        h = [(e * KX, HS), (e * HX, HS), (e * HX, HN), (e * KX, HN)]
        g.band(i, FF, h, HT)
        g.boden(h, 9.5)


def bau():
    g = Geo()
    hauptdach(g)
    obergaden(g)
    for e in (-1, 1):
        fluegeldach(g, e)
        hof(g, e)
    kollision(g)
    return g


ANSICHTEN = {'luft': ansicht((60, 48, 62), (0, 8, 0), 50), 'gauben': ansicht((38, 9, 38), (18, 9, 20), 45)}
