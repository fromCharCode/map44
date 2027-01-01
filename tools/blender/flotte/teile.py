"""Ausrüstung: Bänke, Tische, Poller, Anker, Winden, Boote, Laternen. Jedes Teil steht im eigenen Ursprung auf z = 0 und wird mit
Netz.kopie gesetzt. Längsachse x (nach achtern), Breite y (nach Steuerbord)."""
import numpy as np
from netz import Netz, A, norm
from stoffe import *


def bank(lod=0, breite=1.25, lehne=True, mat=LATTEN, gestell=SCHWARZ, ton=None):
    """Lattenbank auf Eisengestell, Blick nach +x. ton: feste Zufallszahl statt wechselnder Holztöne (gestrichene Latten)"""
    n = Netz(lod)
    if lod >= 2:
        n.kasten((0, 0, .44), (.42, breite, .04), mat, var=ton or 0); n.kasten((-.24, 0, .68), (.04, breite, .4), mat, var=ton or 0); return n
    k = 5 if lod == 0 else 2; w = .44 / k
    for i in range(k):
        x = -.2 + w * (i + .5); n.kasten((x, 0, .45 - .02 * np.sin(np.pi * (i + .5) / k)), (w - .012, breite, .022), mat, 0, var=(i * .37) % 1 if ton is None else ton)
    if lehne:
        k = 4 if lod == 0 else 1; h = .40 / k
        for i in range(k):
            z = .55 + h * (i + .5); c, s = np.cos(.18), np.sin(.18); ax = [[0, 1, 0], [-s, 0, c], [c, 0, s]]
            n.kasten((-.225 - (z - .5) * .2, 0, z), (breite, h - .014, .02), mat, 0, ax, var=(i * .29 + .4) % 1 if ton is None else ton)
    for y in (-breite / 2 + .12, breite / 2 - .12):
        n.rohr([(.2, y, 0), (.17, y, .42), (-.17, y, .42), (-.24, y, 0)], .013, gestell, 4)
        if lehne: n.rohr([(-.17, y, .42), (-.225, y, .55), (-.32, y, .96)], .012, gestell, 4)
    if lod == 0: n.rohr([(.03, -breite / 2 + .12, .16), (.03, breite / 2 - .12, .16)], .009, gestell, 5)
    return n


def tisch(lod=0, l=.7, b=1.1, mat=LATTEN, fuss=SCHWARZ, decke=False):
    if lod == 1: n = Netz(1); n.kasten((0, 0, .66), (l, b, .19), TUCH if decke else mat, 0); n.kasten((0, 0, .3), (.08, .08, .6), fuss, 0); return n
    n = Netz(lod); n.kasten((0, 0, .74), (l, b, .03), TUCH if decke else mat, .008)
    if decke and lod < 2:
        for s in (-1, 1): n.kasten((0, s * (b / 2 + .004), .63), (l + .01, .006, .22), TUCH, .002); n.kasten((s * (l / 2 + .004), 0, .63), (.006, b + .01, .22), TUCH, .002)
    if lod < 2: n.dreh([(.03, .72), (.025, .1), (.2, .03), (.2, 0)], (0, 0, 0), fuss, 8)
    return n


def stuhl(lod=0, mat=MAHAGONI, sitz=POLSTER):
    n = Netz(lod)
    if lod >= 2: n.kasten((0, 0, .24), (.38, .38, .46), sitz, 0); n.kasten((-.2, 0, .68), (.04, .38, .44), mat, 0); return n   # hinter Scheiben: Umriss genügt
    n.kasten((0, 0, .45), (.42, .42, .06), sitz, .02)
    n.kasten((-.21, 0, .75), (.03, .38, .28), sitz, .01)
    for x in (-.19, .18):
        for y in (-.18, .18): n.balken((x, y, 0), (x - (.03 if x < 0 else 0), y, .92 if x < 0 else .43), .03, .03, mat, .004)
    return n


def ring(lod=0, mat=ORANGE):
    """Rettungsring mit weißen Feldern, Fläche quer zur x-Achse, Mitte im Ursprung"""
    n = Netz(lod); m = 32 if lod == 0 else 12; w = np.linspace(0, 2 * np.pi, m + 1)[:-1]
    for k in range(4):
        a = np.linspace(k * np.pi / 2 - .22 + .44, (k + 1) * np.pi / 2 - .22, 9 if lod == 0 else 4)
        n.rohr(np.stack([0 * a, .3 * np.cos(a), .3 * np.sin(a)], 1), .055, mat, 12)
        a = np.linspace(k * np.pi / 2 - .22, k * np.pi / 2 + .22, 4)
        n.rohr(np.stack([0 * a, .3 * np.cos(a), .3 * np.sin(a)], 1), .0565, WEISS, 12)
    if lod == 0:
        w = np.linspace(0, 2 * np.pi, 41)[:-1]; r = .372 + .02 * np.cos(4 * w + np.pi)
        n.rohr(np.stack([0 * w, r * np.cos(w), r * np.sin(w)], 1), .006, WEISS, 5, zu=True)
    return n


def poller(lod=0, h=.42, kopf=WEISS):
    """Doppelpoller auf Grundplatte, Reihe entlang x"""
    n = Netz(lod); n.kasten((0, 0, .015), (.62, .24, .03), SCHWARZ)
    for x in (-.18, .18):
        n.dreh([(.095, .03), (.085, .05), (.078, h - .06), (.098, h - .05), (.098, h - .01)], (x, 0, 0), SCHWARZ, 16)
        n.dreh([(.098, h - .01), (.085, h + .012), (0, h + .015)], (x, 0, 0), kopf, 16)
    return n


def klampe(lod=0):
    n = Netz(lod)
    if lod < 2: n.rohr([(-.16, 0, .09), (-.05, 0, .07), (.05, 0, .07), (.16, 0, .09)], [.012, .02, .02, .012], SCHWARZ, 8); n.kasten((0, 0, .03), (.12, .05, .06), SCHWARZ)
    return n


def klappanker(lod=0, m=1.0):
    """Vorgeheißter Bug- oder Heckanker nach Nahaufnahmen der Dresden: ovales Klüsenschild, Querhaupt, zwei Arme mit spatenförmigen
    Flunken, schräg vor der Bordwand hängend. Ursprung = Mitte der Klüse, +y nach außen; Punkte in Bildpunkten des Fotos (290 je m)"""
    n = Netz(lod); P = lambda px, py, y: A([-(px - 375) / 290, y, -(py - 180) / 290])
    def platte(umriss, y0, y1, buckel, mitte=None):
        """Gewölbtes Blech: Umriss, Rand von y0 bis y1, Mitte um buckel erhaben"""
        R = A([P(*u, y1) for u in umriss]); c = R.mean(0) + [0, buckel, 0]; k = len(R)
        if (np.roll(R, -1, 0)[:, 0] * R[:, 2] - R[:, 0] * np.roll(R, -1, 0)[:, 2]).sum() < 0: R = R[::-1]
        F = [[i, (i + 1) % k, k] for i in range(k)]; X = np.concatenate([R, [c]]); g = np.cross(X[F[0][1]] - X[F[0][0]], X[k] - X[F[0][0]])[1] < 0
        n.dazu(X, A(F)[:, ::-1] if g else F, SCHWARZ, winkel=50); U = R * [1, 0, 1] + [0, y0, 0]; Z = np.stack([np.r_[U, U[:1]], np.r_[R, R[:1]]], 1); n.gitter(Z, SCHWARZ, um=not g, winkel=50)
        n.dazu(np.concatenate([U, [c * [1, 0, 1] + [0, y0, 0]]]), F if g else A(F)[:, ::-1], SCHWARZ)
    w = np.linspace(0, 2 * np.pi, 25 if lod == 0 else 11)[:-1]; e, f = A([.77, .64]), A([-.64, .77])
    platte([(375 + 97 * np.cos(a) * e[0] + 58 * np.sin(a) * f[0], 180 + 97 * np.cos(a) * e[1] + 58 * np.sin(a) * f[1]) for a in w], -.05, .035, .03)
    if lod < 2:
        n.balken(P(302, 200, .12), P(414, 164, .12), .085, .075, SCHWARZ, .02); n.balken(P(330, 140, .065), P(362, 192, .10), .055, .04, STAHL, .01)
        n.balken(P(306, 192, .155), P(408, 160, .155), .012, .012, STAHL, 0)
        for z in (((322, 208), (292, 214), (268, 202), (258, 178)), ((398, 172), (430, 164), (442, 142), (430, 112))): n.rohr([P(*q, .125) for q in z], [.042, .040, .036, .030], SCHWARZ, 10 if lod == 0 else 6)
    platte([(199, 116), (222, 113), (250, 124), (274, 146), (284, 168), (270, 186), (240, 196), (212, 188), (196, 160), (193, 134)], .10, .125, .045)
    platte([(353, 54), (378, 50), (404, 64), (430, 84), (444, 102), (434, 118), (408, 131), (382, 118), (360, 94), (350, 70)], .10, .125, .045)
    r = Netz(lod); r.kopie(n, mass=m * .72); return r


def winde(lod=0, trommel=LINIE, haube=KISTE, breite=1.5):
    """Ankerwinde: zwei Trommeln mit Kette, cremefarbene Hauben, Handräder; Trommelachse quer"""
    n = Netz(lod)
    for y in (-breite * .3, breite * .3):
        n.dreh([(0, -.2), (.33, -.2), (.33, -.17), (.2, -.16), (.2, .16), (.33, .17), (.33, .2), (0, .2)], (0, y, .42), trommel, 24, (0, 1, 0))
        if lod < 2:
            for k in range(5): n.dreh([(.2, -.03), (.225, 0), (.2, .03)], (0, y - .13 + .065 * k, .42), SCHWARZ, 18, (0, 1, 0))   # Kettenlagen
            w = np.radians(np.linspace(-20, 170, 10)); a = np.stack([.37 * np.cos(w), 0 * w, .42 + .37 * np.sin(w)], 1)
            G = np.stack([a + [0, y - .21, 0], a + [0, y + .21, 0]], 1); n.gitter(G, haube, zweiseitig=True)
        for s in (-.23, .23): n.balken((-.25, y + s, 0), (0, y + s, .45), .05, .07, SCHWARZ); n.balken((.25, y + s, 0), (0, y + s, .45), .05, .07, SCHWARZ)
    n.rohr([(0, -breite / 2, .42), (0, breite / 2, .42)], .03, STAHL, 8)
    if lod < 2:
        w = np.linspace(0, 2 * np.pi, 25)[:-1]
        for y in (-breite / 2, breite / 2): n.rohr(np.stack([.2 * np.cos(w), 0 * w + y, .42 + .2 * np.sin(w)], 1), .014, STAHL, 6, zu=True); n.rohr([(-.2, y, .42), (.2, y, .42)], .011, STAHL, 5); n.rohr([(0, y, .22), (0, y, .62)], .011, STAHL, 5)
    n.kasten((0, 0, .02), (.8, breite, .04), SCHWARZ)
    if breite > 1.7:                                              # Getriebe zwischen weit stehenden Trommeln
        n.kasten((0, 0, .30), (.46, .42, .50), haube, .03); n.kasten((-.12, 0, .60), (.22, .30, .14), SCHWARZ, .02)
        if lod < 2: n.dreh([(0, -.27), (.13, -.27), (.13, -.21), (.05, -.20), (.05, .20), (.13, .21), (.13, .27), (0, .27)], (-.12, 0, .45), SCHWARZ, 16, (0, 1, 0))
    return n


def taukorb(lod=0, r=.42, h=.34, leine=TUCH, var=0.0):
    """Offener Korb aus Rundstahl mit aufgeschossener Leine (Werkstoff leine), steht auf dem Vorschiff hinter dem Flaggenstock (Nahaufnahme der Dresden)"""
    n = Netz(lod)
    if lod > 1: return n
    w = np.linspace(0, 2 * np.pi, 25 if lod == 0 else 13)[:-1]; kreis = lambda q, z: np.stack([q * np.cos(w), q * np.sin(w), 0 * w + z], 1)
    for q, z in ((r * .84, .05), (r * .93, h * .55), (r, h)): n.rohr(kreis(q, z), .012, STAHL, 6, zu=True)
    for a in w[::3 if lod == 0 else 2]: c, d = np.cos(a), np.sin(a); n.rohr([(r * .84 * c, r * .84 * d, 0), (r * .84 * c, r * .84 * d, .05), (r * c, r * d, h)], .009, STAHL, 5)
    if lod == 0:                                                  # Leine in Buchten, jede Lage etwas versetzt
        a = np.linspace(0, 2 * np.pi * 6, 85); q = r * (.68 - .05 * np.sin(a * .37)); n.rohr(np.stack([q * np.cos(a), q * np.sin(a), .05 + .032 * a / (2 * np.pi) + .008 * np.sin(a * 2.3)], 1), .018, leine, 5, var=var)
    else: n.dreh([(r * .74, .04), (r * .74, .24), (r * .6, .26), (r * .6, .04)], (0, 0, 0), leine, 14, var=var)
    return n


def glocke(lod=0):
    n = Netz(lod); n.dreh([(0, .2), (.05, .195), (.075, .15), (.085, .08), (.12, .02), (.135, 0), (.12, 0), (.07, .08), (0, .14)], (0, 0, 0), MESSING, 20)
    n.dreh([(0, -.03), (.02, -.015), (.02, .01), (.006, .03), (.006, .14)], (0, 0, 0), SCHWARZ, 8); n.rohr([(0, 0, .2), (0, 0, .27)], .014, MESSING, 6); return n


def laterne(lod=0, farbe=0.0, mat=SCHWARZ):
    """Positionslaterne: Gehäuse und Linse; var der Linse: 0 weiß, 0.33 rot, 0.66 grün"""
    n = Netz(lod); n.dreh([(0, .0), (.075, .0), (.075, .03), (.06, .035)], (0, 0, 0), mat, 14); n.dreh([(.058, .035), (.062, .08), (.058, .13)], (0, 0, 0), LATERNE, 14, var=farbe)
    n.dreh([(.06, .13), (.08, .135), (.075, .16), (.03, .2), (.03, .22), (0, .225)], (0, 0, 0), mat, 14); return n


def scheinwerfer(lod=0, r=.16):
    """Suchscheinwerfer auf Bügel, Glas nach -x; nur bei Nebel und zum Suchen in Gebrauch, deshalb dunkel (var=1)"""
    n = Netz(lod); n.rohr([(0, 0, 0), (0, 0, .22)], .025, WEISS, 8)
    n.dreh([(r, 0), (r * 1.05, .02), (r, .05), (r * .9, .22), (r * .5, .28), (0, .29)], (-.13, 0, .22 + r), WEISS, 20, (1, 0, 0)); n.dreh([(0, .02), (r * .96, .012)], (-.13, 0, .22 + r), LATERNE, 20, (-1, 0, 0), var=1.0); return n


def luefter(lod=0, h=1.1, r=.14, mat=WEISS, innen=WAPPENROT):
    """Druckkopflüfter: Schaft mit gebogener Haube, Öffnung nach -x (Bug), innen dunkelrot gestrichen (Dresden 2016 und 07/2026)"""
    n = Netz(lod); w = np.radians(np.linspace(0, 80, 8)); R = r * 1.5
    p = np.concatenate([[(0, 0, 0), (0, 0, h * .55)], np.stack([-R + R * np.cos(w), 0 * w, h * .6 + R * np.sin(w)], 1)]); rr = np.r_[r * .75, r * .75, np.linspace(r * .78, r * 1.55, 8)]
    n.rohr(p, rr, mat, 20, kappen=False); e = p[-1]; d = norm(p[-1] - p[-2])
    n.dreh([(r * 1.55, 0), (r * 1.62, .01), (r * 1.55, .03), (r * 1.4, 0), (r * .9, -.18), (0, -.2)], e, innen, 20, d, hohl=True, var=.5); return n


def boot(lod=0, l=4.6, b=1.55, h=.62, name=None, haut=WEISS, innen=LINIE):
    """Beiboot in Klinkerbauart, Bug nach -x, Kiel bei z = 0; haut = Werkstoff oder (Werkstoff, Zusatzwert)"""
    haut, hv = haut if isinstance(haut, tuple) else (haut, 0.0)
    n = Netz(lod); m = 22 if lod == 0 else 10; g = 8; T = np.linspace(0, 1, m); a = np.zeros((m, 2 * g + 1, 3)); inn = a.copy()
    for i, t in enumerate(T):
        br = b / 2 * (1 - (1 - min(t / .55, 1)) ** 2.2) * (1 - .18 * max(0, (t - .55) / .45) ** 2); s = h + .22 * (1 - t) ** 2 + .06 * t * t; ki = .5 * max(0, .13 - t) / .13 * h + .0
        for j in range(-g, g + 1):
            k = abs(j) / g; y = br * (1 - (1 - k) ** 2.0) ** .62; z = ki + (s - ki) * k ** 1.9
            if lod == 0 and 0 < abs(j): y += .012 * (abs(j) % 2)     # Klinkerstöße
            x = -l / 2 + l * t - .18 * (1 - t) ** 3 * k; a[i, j + g] = (x, np.sign(j) * y, z); inn[i, j + g] = (x + .03 * (1 - 2 * t), np.sign(j) * max(0, y - .035), min(z + .03, s))
    n.gitter(a, haut, um=True, winkel=20, var=hv); n.gitter(inn, innen, winkel=40)
    for s in (0, 2 * g): n.profil(a[:, s], [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], innen)
    n.vieleck(a[-1], haut, var=hv); n.vieleck(inn[-1], innen, um=True)
    n.balken((-l / 2 - .05, 0, h * .75), (-l / 2 - .02, 0, h + .24), .05, .06, MAHAGONI); n.balken((-l / 2 + .3, 0, -.02), (l / 2, 0, -.02), .05, .07, WEISS)
    if lod < 2:
        for x in (-l * .22, .1, l * .3): n.kasten((x, 0, h * .68), (.24, b * .86, .03), LATTEN)
        n.balken((-l * .3, .2, h * .74), (l * .28, .28, h * .74), .05, .05, LATTEN)
        r = ring(lod); n.kopie(r, (-l * .1, -.1, h * .8), matrix=[[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    return n


def davit(lod=0, h=2.0, aus=1.15):
    """Gebogener Davit: steht am Fuß im Ursprung und reicht nach +y über Bord, mit Block und Talje"""
    n = Netz(lod); w = np.radians(np.linspace(0, 88, 9)); R = aus * .82
    p = np.concatenate([[(0, 0, 0), (0, 0, h - R)], np.stack([0 * w, R - R * np.cos(w), h - R + R * np.sin(w)], 1)[1:], [(0, aus, h - .0)]])
    n.rohr(p, np.r_[.045, .045, np.linspace(.044, .03, 9)], WEISS, 12); n.dreh([(.09, 0), (.09, .03), (.05, .06)], (0, 0, 0), WEISS, 12); n.dreh([(0, -.05), (.045, -.02), (.045, .02), (0, .05)], (0, aus, h), WEISS, 10)
    if lod < 2:
        n.kasten((0, aus, h - .2), (.05, .09, .16), LINIE); n.kasten((0, aus, h - .62), (.05, .09, .14), LINIE)
        for q in (-.03, .03): n.rohr([(0, aus + q, h - .25), (0, aus + q, h - .58)], .008, TUCH, 5)
    return n


def treppe(lod, a, b, breite, stufe=LINIE, wange=WEISS):
    """Schiffstreppe von a (unten) nach b (oben), beide Punkte in Schiffskoordinaten auf der Mittellinie der Treppe"""
    n = Netz(lod); a = A(a, float); b = A(b, float); d = b - a; q = norm(np.cross(d, [0, 0, 1])); k = max(3, int(round(d[2] / .23)))
    for s in (-1, 1): n.balken(a + q * s * breite / 2, b + q * s * breite / 2, .03, .2, wange)
    v = norm(A([d[0], d[1], 0]))
    for i in range(1, k + 1): p = a + d * i / k; n.kasten(p, (.2, breite, .03), stufe, .005, [v, np.cross([0, 0, 1], v), [0, 0, 1]])
    if lod < 2:
        for s in (-1, 1):
            o = q * s * (breite / 2 + .02); n.rohr([a + o, a + o + [0, 0, .9], b + o + [0, 0, .9], b + o], .02, WEISS, 8)
    return n


def rettungsbrett(lod, l=2.3, b=.44, h=.15):
    """Rotes Rettungsbrett, liegt flach auf dem Radkasten, Spitze nach vorn"""
    n = Netz(lod); m = 13 if lod < 2 else 5; t = np.linspace(0, 1, m); br = b / 2 * np.clip(1 - (1 - np.minimum(t / .28, 1)) ** 2, .12, 1) * (1 - .25 * np.clip((t - .8) / .2, 0, 1) ** 2)
    A_ = np.stack([[(-l / 2 + l * u, y * w, z + .10 * max(0, .22 - u) / .22 * h * 4) for y, z in ((-1, h * .45), (-.8, h), (.8, h), (1, h * .45), (.8, .0), (-.8, .0), (-1, h * .45))] for u, w in zip(t, br)]); n.gitter(A_, WAPPENROT, winkel=50)
    n.vieleck(A_[-1][:-1], WAPPENROT); n.vieleck(A_[0][:-1][::-1], WAPPENROT)
    if lod == 0:
        for x in (-.5, 0, .5): n.rohr([(x - .12, b / 2, h * .5), (x, b / 2 + .035, h * .62), (x + .12, b / 2, h * .5)], .010, SCHWARZ, 6)
    return n


def kiste(lod, l, b, h, mat=WEISS, deckel=None):
    n = Netz(lod); n.kasten((0, 0, h / 2), (l, b, h), mat, .015); n.kasten((0, 0, h + .015), (l + .06, b + .06, .05), mat if deckel is None else deckel, .015)
    if lod < 2:
        for s in (-.3, .3): n.kasten((l * s, b / 2 + .01, h * .86), (.07, .025, .09), STAHL)
    return n


def landsteg(lod=0, l=6.4, b=.75):
    """Fahrbarer Aluminiumsteg, liegt bei der Diesbar auf dem Sonnendach; Rollen am hinteren Ende (+x)"""
    n = Netz(lod)
    for y in (-b / 2, b / 2): n.kasten((0, y, .19), (l, .05, .17), STAHL, .006)
    n.kasten((0, 0, .15), (l - .1, b - .06, .03), STAHL, .004)
    if lod > 1: return n
    for y in (-b / 2, b / 2):                                     # umgelegtes Geländer auf den Wangen
        n.rohr([(-l / 2 + .1, y, .33), (l / 2 - .5, y, .33)], .016, STAHL, 6)
        for x in np.linspace(-l / 2 + .2, l / 2 - .6, 8 if lod == 0 else 4): n.rohr([(x, y, .27), (x, y, .33)], .013, STAHL, 5)
        for x in (l / 2 - .45, l / 2 + .12): n.dreh([(0, -.03), (.09, -.03), (.10, -.015), (.10, .015), (.09, .03), (0, .03)], (x, y * 1.05, .10), GUMMI, 14 if lod == 0 else 8, (0, 1, 0))
        n.balken((l / 2 - .5, y, .2), (l / 2 + .12, y, .10), .04, .05, STAHL)
    if lod == 0:
        for x in np.arange(-l / 2 + .3, l / 2 - .1, .4): n.kasten((x, 0, .172), (.03, b - .08, .014), STAHL, .003)      # Trittleisten
    n.rohr([(l / 2 - .1, 0, .2), (l / 2 + .75, 0, .32)], .03, STAHL, 8); n.dreh([(0, -.05), (.12, -.05), (.14, -.03), (.14, .03), (.12, .05), (0, .05)], (l / 2 + .85, 0, .33), GUMMI, 18 if lod == 0 else 10, (0, 1, 0))
    return n


def fahne_stock(lod, h, r=.03, mat=MAHAGONI):
    n = Netz(lod); n.rohr([(0, 0, 0), (0, 0, h)], [r, r * .7], mat, 10); n.dreh([(0, -.02), (r * 1.5, .01), (r * 1.6, .03), (0, .06)], (0, 0, h), MESSING, 10); return n


def anstrahler(lod=0):
    """Kleiner Strahler am Ausleger, leuchtet nach unten und zur Wand zurück. Wandbefestigung im Ursprung, Ausleger nach +y.
    Zufallszahl 1 an der Leuchtfläche: brennt nachts immer (ship.gdshader)"""
    n = Netz(lod); ac = (0, -.33, -.94)
    if lod >= 2: n.kasten((0, .40, -.03), (.16, .14, .10), LAMPE, 0, var=1.0); return n
    n.rohr([(0, -.02, .03), (0, .30, .06), (0, .40, .02)], .012, WEISS, 6); n.dreh([(0, -.10), (.05, -.09), (.085, .02), (.085, .05)], (0, .42, -.02), SCHWARZ, 12, ac); n.dreh([(.082, .045), (0, .05)], (0, .42, -.02), LAMPE, 12, ac, var=1.0); return n


def kugelleuchte(lod=0, r=.075):
    """Milchglaskugel unter Zelt- und Decksdächern, hängt an z = 0"""
    n = Netz(lod)
    if lod >= 2: n.kasten((0, 0, -.09), (.12, .12, .12), LAMPE, 0, var=.5); return n
    w = np.linspace(-np.pi / 2, np.pi / 2, 8 if lod == 0 else 6); n.dreh([(r * np.cos(a), -.03 - r + r * np.sin(a)) for a in w], (0, 0, 0), LAMPE, 14 if lod == 0 else 10, var=.5, winkel=80); n.dreh([(.035, -.05), (.035, 0)], (0, 0, 0), WEISS, 8); return n


def leuchte(lod=0):
    """Salonleuchte: Messingteller mit Glasschirm, hängt an z = 0"""
    n = Netz(lod); n.dreh([(.1, -.005), (.1, -.02), (.02, -.03), (.02, -.1)], (0, 0, 0), MESSING, 8); n.dreh([(.02, -.1), (.075, -.115), (.125, -.17), (.122, -.235), (.07, -.28), (0, -.29)], (0, 0, 0), LAMPE, 10, winkel=80); return n


def schaufelrad(lod=0, r=1.6, breite=2.4, z=9, naben=2, exz=.22):
    """Rad mit beweglichen Schaufeln: Kränze, Speichen, Lenkstern. Achse quer (y), Mitte im Ursprung, y von 0 bis breite (nach außen)."""
    n = Netz(lod); w = np.linspace(0, 2 * np.pi, 49)[:-1]; ra = r * .80
    if lod >= 3: n.dreh([(0, breite * .05), (r * .97, breite * .05), (r * .97, breite * .95), (0, breite * .95)], (0, 0, 0), RADROT, 40, (0, 1, 0)); return n
    ys = [breite * .08, breite * .92] if naben == 2 else [breite * .06, breite * .5, breite * .94]
    n.rohr([(0, -.35, 0), (0, breite + .12, 0)], .11, STAHL, 14)
    for y in ys:
        n.dreh([(0, -.11), (.27, -.11), (.3, -.08), (.3, .08), (.27, .11), (0, .11)], (0, y, 0), RADROT, 20, (0, 1, 0))
        for q in (ra, r * .5): n.profil(np.stack([q * np.cos(w), 0 * w + y, q * np.sin(w)], 1), [(-.014, -.045), (.014, -.045), (.014, .045), (-.014, .045)], RADROT, hoch=(0, 1, 0), zu=True)
    for i in range(z):
        a = 2 * np.pi * i / z; d = A([np.cos(a), 0, np.sin(a)]); e = A([-np.sin(a), 0, np.cos(a)])
        for y in ys: n.balken(d * .25 + [0, y, 0], d * ra * 1.03 + [0, y, 0], .025, .10, RADROT, hoch=(0, 1, 0))
        if i % 2 == 0 and lod == 0:                               # Querverband zwischen den Kränzen
            for k in range(len(ys) - 1): n.rohr([d * r * .5 + [0, ys[k], 0], d * r * .5 + [0, ys[k + 1], 0]], .02, RADROT, 6)
        # Schaufel: tritt durch den Lenkstern fast senkrecht ein, deshalb zeigt sie zu einem Punkt oberhalb des Rades
        p = d * ra; ziel = A([0, 0, r * 1.9]); f = norm(p - ziel); f[1] = 0; f = norm(f); g = A([-f[2], 0, f[0]])
        n.kasten(p + f * .06 + [0, breite / 2, 0], (breite * .97, .56, .035), RADROT, .006, [[0, 1, 0], f, np.cross([0, 1, 0], f)])
        n.rohr([p + [0, .02, 0], p + [0, breite * .98, 0]], .035, STAHL, 8)
        if lod == 0:
            y = breite + .02; h = p - g * .26; n.balken(p + [0, y, 0], h + [0, y, 0], .03, .07, RADROT, hoch=(0, 1, 0)); n.balken(h + [0, y + .03, 0], A([exz, y + .03, .05]), .025, .055, RADROT, hoch=(0, 1, 0))
    if lod == 0: n.dreh([(0, -.05), (.24, -.05), (.24, .05), (0, .05)], (exz, breite + .05, .05), STAHL, 16, (0, 1, 0))
    return n


def ausschank(lod=0):
    """Ausschank auf dem Oberdeck der Dresden und Leipzig, nach einem Foto der Dresden (Wikimedia Commons, „Dresden (ship, 1926) (17).jpg“): helle Theke ringsum mit Edelstahlplatte,
    dahinter Edelstahlschrank, Kühlschrank mit Glastür, Geschirrschrank, Zapfsäule und Kasse, am Zugang ein blauer Vorhang.
    Mitte am Boden, +x = achtern. Werbung ist weggelassen; am Schiff wirkt er auf dem Foto gut doppelt so lang, hier lassen die Bänke nur 1,9 m"""
    n = Netz(lod); L, B, H = .95, 1.15, 1.02; fein = lod == 0
    def feld(c, g, mat, tiefe=.012):                              # aufgesetzter Rahmen aus vier Leisten um eine Füllung
        x, y, z = c; a, b, h = g; s = .045
        if a < b: n.kasten((x, y - b / 2 + s / 2, z), (tiefe, s, h), mat, .003); n.kasten((x, y + b / 2 - s / 2, z), (tiefe, s, h), mat, .003); n.kasten((x, y, z - h / 2 + s / 2), (tiefe, b, s), mat, .003); n.kasten((x, y, z + h / 2 - s / 2), (tiefe, b, s), mat, .003)
        else: n.kasten((x - a / 2 + s / 2, y, z), (s, tiefe, h), mat, .003); n.kasten((x + a / 2 - s / 2, y, z), (s, tiefe, h), mat, .003); n.kasten((x, y, z - h / 2 + s / 2), (a, tiefe, s), mat, .003); n.kasten((x, y, z + h / 2 - s / 2), (a, tiefe, s), mat, .003)
    # Theke: Steuerbord und achtern geschlossen, vorn an Backbord der Zugang
    for y in (-1, 1): n.kasten((0, y * (B - .24), H / 2), (2 * L, .48, H - .04), WEISS, .008, var=.3)
    n.kasten((L - .03, 0, H / 2), (.06, 2 * B - .9, H - .04), WEISS, .006, var=.3); n.kasten((-L + .03, .32, H / 2), (.06, .75, H - .04), WEISS, .006, var=.3)
    for y in (-1, 1): n.kasten((0, y * (B - .22), H), (2 * L + .08, .58, .035), STAHL, .006); n.kasten((0, y * (B + .065), H - .002), (2 * L + .1, .03, .05), MAHAGONI, .008)
    n.kasten((L - .08, 0, H), (.26, 2 * B - .9, .035), STAHL, .006); n.kasten((L + .045, 0, H - .002), (.03, 2 * B + .1, .05), MAHAGONI, .008)
    for y in (-1, 1): n.kasten((0, y * (B + .004), .07), (2 * L, .02, .12), DUNKEL, .003)
    n.kasten((L + .004, 0, .07), (.02, 2 * B, .12), DUNKEL, .003)
    if lod < 2:
        for y in (-1, 1):
            for x in (-.62, 0, .62): feld((x, y * (B + .004), .56), (.56, .01, .76), WEISS)
        for y in (-.76, 0, .76): feld((L + .004, y, .56), (.01, .70, .76), WEISS)
    # Edelstahlschrank achtern, 0,7 m tief, Türen zur Seite, hinten die Preistafel
    x0 = L - .42; n.kasten((x0, 0, 1.00), (.66, 1.22, 1.98), STAHL, .012, var=.6); n.kasten((x0, 0, 2.0), (.72, 1.28, .05), WEISS, .01)
    # Kühlschrank mit Glastür und Geschirrschrank vorn
    xk = -L + .40; n.kasten((xk, .32, .98), (.60, .58, 1.92), WEISS, .012, var=.5); n.kasten((xk, -.30, 1.02), (.56, .56, 1.84), CREME, .012, var=.4); n.kasten((xk, .02, 1.965), (.66, 1.30, .05), WEISS, .01)
    if lod > 1: return n
    for y in (-1, 1):                                             # Fugen und Griffe des Edelstahlschranks
        n.kasten((x0, y * .612, 1.52), (.60, .012, .82), STAHL, .004, var=.9); n.kasten((x0, y * .612, .70), (.60, .012, .76), STAHL, .004, var=.9); n.kasten((x0 - .25, y * .632, 1.25), (.02, .03, .16), SCHWARZ, .004)
    xr = x0 + .332; n.kasten((xr + .008, 0, 1.52), (.02, .86, .62), SCHWARZ, .003); feld((xr + .018, 0, 1.52), (.02, .94, .70), MAHAGONI, .03)
    if fein:
        from schrift import Schrift
        f = Schrift('/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf')
        for j, (wort, h) in enumerate((('Kaffee', .062), ('Kuchen', .062), ('Eierschecke', .062), ('Limonade', .062), ('Bier und Wein', .062), ('Eis', .062))):      # ohne Preise, die wären erfunden
            Z, br = f.zug(wort, h)
            for P, F in Z: P = A(P, float); n.dazu(np.stack([np.full(len(P), xr + .0195), P[:, 0] - .36 + br / 2, P[:, 1] + 1.755 - .092 * j], 1), F, TUCH, N=np.tile((1., 0, 0), (len(P), 1)), UV=P)
    # Glastür: nach vorn und zur Seite sichtbar, dahinter Flaschenreihen
    for x, y, g in ((xk - .303, .32, (.012, .48, 1.42)), (xk, .613, (.48, .012, 1.42))):
        n.kasten((x, y, 1.12), g, DUNKEL, .003); feld((x - (.006 if g[0] < .1 else 0), y + (.006 if g[1] < .1 else 0), 1.12), (g[0] if g[0] < .1 else .54, g[1] if g[1] < .1 else .54, 1.50), STAHL, .02)
        n.kasten((x, y, 1.89), (.016 if g[0] < .1 else .52, .016 if g[1] < .1 else .52, .10), WAPPENROT, .003)
    if fein:
        for h in (.52, .82, 1.12, 1.42):
            n.kasten((xk, .618, h - .012), (.44, .006, .012), STAHL, 0); n.kasten((xk - .308, .32, h - .012), (.006, .44, .012), STAHL, 0)
            for j in range(6):
                f = (KISTE, LINIE, WAPPENROT, LINIE, MAHAGONI, KISTE)[(j + int(h * 10)) % 6]; d = -.19 + .076 * j
                n.rohr([(xk + d, .614, h), (xk + d, .614, h + .15), (xk + d, .614, h + .22)], [.026, .026, .010], f, 6); n.rohr([(xk - .304, .32 + d, h), (xk - .304, .32 + d, h + .15), (xk - .304, .32 + d, h + .22)], [.026, .026, .010], f, 6)
    # Geschirrschrank: oben Glas, darunter Lüftungsgitter und Schubladen
    for x, y, a, b in ((xk - .283, -.30, .012, .46), (xk, -.583, .46, .012)):
        n.kasten((x, y, 1.52), (a, b, .62), DUNKEL, .003); feld((x, y, 1.52), (a if a < .1 else .52, b if b < .1 else .52, .70), WEISS, .022); n.kasten((x, y, 1.02), (a, b, .18), STAHL, .003)
        for h in (.30, .56, .80): n.kasten((x, y, h), (a * 1.6 if a < .1 else .48, b * 1.6 if b < .1 else .48, .21), WEISS, .006, var=.7); n.kasten((x - (.014 if a < .1 else 0), y - (.014 if b < .1 else 0), h), (.02 if a < .1 else .12, .02 if b < .1 else .12, .018), SCHWARZ, .003)
    # Vorhang am Zugang, Falten aus einer gewellten Fläche
    m = 25 if fein else 9; y = np.linspace(-.64, -1.10, m); w = .022 * np.sin(np.linspace(0, 7 * np.pi, m)); q = Netz(lod); q.gitter(np.stack([np.c_[-L - .01 + w, y, np.full(m, z)] for z in (1.04, 1.94)]), BLAU, winkel=70, zweiseitig=True); n.kopie(q)
    n.rohr([(-L - .01, -.60, 1.95), (-L - .01, -1.14, 1.95)], .012, STAHL, 6); n.rohr([(-L - .01, -1.13, H), (-L - .01, -1.13, 1.95)], .014, STAHL, 6)
    # Zapfsäule, Kasse, Gläser
    n.rohr([(-.02, .93, H), (-.02, .93, H + .36)], .032, STAHL, 10); n.rohr([(-.20, .93, H + .36), (.16, .93, H + .36)], .034, STAHL, 10)
    for x in (-.15, -.02, .11): n.rohr([(x, .93, H + .36), (x, 1.03, H + .35), (x, 1.05, H + .28)], .010, STAHL, 6); n.rohr([(x, .95, H + .38), (x, .93, H + .50)], [.010, .016], SCHWARZ, 6)
    n.kasten((-.02, .98, H + .022), (.42, .24, .012), SCHWARZ, .003)
    n.kasten((.02, -.90, H + .07), (.34, .32, .10), SCHWARZ, .012); n.kasten((.06, -.88, H + .25), (.03, .30, .22), SCHWARZ, .008); n.kasten((.042, -.88, H + .25), (.004, .26, .18), SCHATTEN, 0)
    if fein:
        for j in range(7): n.rohr([(.34 + .075 * (j % 4), .88 + .08 * (j // 4), H + .018), (.34 + .075 * (j % 4), .88 + .08 * (j // 4), H + .15)], [.026, .032], TUCH, 8)
    n.kopie(kugelleuchte(lod, .06), (-.02, 0, 1.96))
    return n
