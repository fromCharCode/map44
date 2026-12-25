"""Salonschiffe August der Starke und Gräfin Cosel (1994, 75,03 x 10,60 m) im Zustand 2024/2026: schwarzer Rumpf, weiße Aufbauten,
nach achtern geneigte schwarze Doppelpfosten, schwarzes Namensfeld, großer Eingangsbogen, gefaltete Glasfront, Steuerhaus auf dem Dach.
Maße aus drei gemeinsam ausgeglichenen Aufnahmen (Breitseite 2012, Bug 2024 und 2026; mittlerer Fehler 1,4 Bildpunkte), bezogen auf die
Schiffslänge. Eine einzelne Breitseite genügt nicht: Der Bug lag dort weiter weg, linear abgelesen saß das Portal fünf Meter zu weit vorn."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
from schrift import Schrift
from dampfer import teilen, kurve, SCHRIFTEN
from aufbau import sitze

L, HB = 75.03, 5.30
P0, PA, N = 10.71, 2.263, .565                                    # Fuß des vordersten Pfostens, Pfostenabstand, Neigung (Meter nach achtern je Meter Höhe)
ZD = 1.78                                                         # Hauptdeck
U0, U1, D0, D1 = 4.07, 4.33, 6.47, 6.78                           # Oberdeck und Dach des Vorschiffs, Unter- und Oberkante
A0, A1, E0, E1 = 3.13, 3.52, 5.82, 6.11                           # Promenade und Sonnendeck des Achterschiffs
PORTAL = 32.45                                                    # Mitte des Eingangsbogens


def pf(k, z):
    """Lage von Pfosten k in der Höhe z. Alle 25 Pfosten einer Seite stehen gleich weit auseinander und sind gleich geneigt"""
    return P0 + k * PA + N * (z - ZD)

RUMPFWERTE = dict(name='Salonschiff')


class Salonschiff:
    def __init__(s, lod):
        s.lod = lod; s.L = L; s.w = dict(RUMPFWERTE); s.k = Netz(lod); s.f = Netz(lod); s.g = Netz(lod); s.rad = Netz(lod); s.esse = Netz(lod); s.fahnen = []

    def vorn(s, z): return np.interp(z, [-.95, 0, .9, 1.77, 2.8], [5.2, 2.95, 2.0, 1.12, .05])
    def achtern(s, z): return np.interp(z, [-.95, -.2, .4, 1.5, 3.5, 3.97], [68.6, 72.3, 72.85, 73.5, 75.03, 74.85])

    def halb(s, t, z):
        """Halbe Breite der Außenhaut: vorn ausfallend, achtern leicht eingezogen"""
        t, z = np.broadcast_arrays(A(t, float), A(z, float)); l = np.interp(z, [-.95, 0, 1.75, 2.8], [17, 15, 11.5, 11.3]); x = np.clip((t - s.vorn(z)) / l, 0, 1); q = np.interp(z, [-.95, 0, 1.75, 2.8], [1.25, 1.18, 1.35, 1.45])
        return HB * np.maximum(1 - (1 - x) ** 2.1, 0) ** (1 / q) - .85 * np.clip((t - 63) / 12, 0, 1) ** 2 - np.clip(-z - .35, 0, 1) * .5

    def haut(s, z0, z1, mat, a=None, b=None, n=None, spiegel=True, um=True, schraeg=0.0):
        """Streifen der Außenhaut zwischen zwei Höhen von Station a bis b (Meter, sonst Steven bis Spiegel), vordere Kante auf Wunsch geneigt"""
        z = np.linspace(z0, z1, n or (3 if s.lod < 2 else 2)); m = [44, 24, 12, 8][s.lod]; e = np.linspace(0, 1, m); e = e ** 1.5 if a is None else e; P = []
        for h in z: x0 = s.vorn(h) if a is None else a + schraeg * (h - z0); x1 = s.achtern(h) if b is None else b; t = x0 + (x1 - x0) * e; P.append(np.stack([t, np.maximum(s.halb(t, h), .012), 0 * t + h], 1))
        P = np.stack(P, 1); q = Netz(s.lod); q.gitter(P, mat, UV=P[..., [0, 2]], um=um, winkel=35); s.k.beidseits(q) if spiegel else s.k.kopie(q); return P

    def leiste(s, a, b, z, dick=1.0):
        """Schwarze Scheuerleiste auf der Außenhaut"""
        q = Netz(s.lod); U = np.linspace(a, b, 40 if s.lod < 2 else 10); r = np.stack([U, s.halb(U, z), 0 * U + z], 1); q.profil(r, [(.02, -.07 * dick), (-.05 * dick, -.05 * dick), (-.05 * dick, .05 * dick), (.02, .07 * dick)], SCHWARZ); s.k.beidseits(q)

    def rumpf(s):
        for a in ((-.9, 0), (0, .95)): s.haut(*a, SCHWARZ)
        s.haut(.95, 1.75, SCHWARZ, None, 39.6); s.haut(.95, 1.5, WEISS, 39.6, 64.5); s.haut(.95, 1.5, SCHWARZ, 64.5, None); s.haut(1.5, 1.6, WEISS, 39.6, 62.7); s.haut(1.5, A1, WEISS, 62.6, None, schraeg=N); s.haut(A1, 3.97, WEISS, 65.75, None, schraeg=N)
        for z0, z1, m in ((-.9, 1.5, SCHWARZ), (1.5, 3.5, SCHWARZ), (3.5, 3.97, WEISS)):  # Spiegelheck, nach achtern ausfallend
            z = np.linspace(z0, z1, 4); y = np.linspace(-1, 1, 7); t = s.achtern(z); P = np.stack([t[:, None] + 0 * y[None], s.halb(t, z)[:, None] * y[None], z[:, None] + 0 * y[None]], -1); s.k.gitter(P, m, UV=P[..., 1:], nach=(1, 0, 0))
            if z1 > 3.9: s.k.gitter(P - [.05, 0, 0], m, UV=P[..., 1:], nach=(-1, 0, 0))      # Innenseite des Schanzkleids
        s.leiste(3.6, 39.6, 1.71); s.leiste(39.4, 65.0, .90); s.leiste(63.9, 73.4, 1.5, 1.5)
        s.k.kasten((51.1, 5.22, 1.585), (23.2, .17, .03), WEISS, .004); s.k.kasten((51.1, -5.22, 1.585), (23.2, .17, .03), WEISS, .004)      # Bank unter den Salonscheiben
        q = Netz(s.lod); U = np.linspace(65.8, 74.8, 12); o = np.stack([U, s.halb(U, 3.97), 0 * U + 3.97], 1); q.profil(o, [(-.07, -.03), (.06, -.03), (.06, .04), (-.07, .04)], WEISS); q.gitter(np.stack([o - [0, .05, .47], o - [0, .05, 0]], 1), WEISS); s.k.beidseits(q)
        s.k.kasten((74.78, 0, 3.95), (.12, 2 * float(s.halb(74.8, 3.97)), .08), WEISS)
        # Decksflächen
        U = np.r_[1.2, np.linspace(1.8, 39.6, 26)]; s.deck(U, ZD, STAHL); s.deck(np.linspace(62.6, 74.9, 11), 3.50, STAHL)
        # Schanzkleid am Bug, eine durchgehende Wand: vorn hoch mit dem Namen, für die drei Poller bis auf eine Leiste ausgeschnitten, am Salon wieder hoch
        T_ = np.r_[np.linspace(0, 4.4, 9), 4.91, 5.41, 6.2, 7.0, 7.8, 8.53, 9.02, 9.9, 10.85] if s.lod < 2 else A([0, 1.2, 2.8, 4.91, 5.41, 8.53, 9.02, 10.85]); hoch = lambda t: np.interp(t, [0, 4.91, 5.41, 8.53, 9.02, 10.85], [2.80, 2.73, 2.20, 2.17, 2.72, 2.70]); P = []
        for i, a in enumerate(T_): z = np.linspace(1.75, hoch(a), 4); t = np.maximum(a, s.vorn(z) + .02 + .01 * i); P.append(np.stack([t, np.maximum(s.halb(t, z), .015), z], 1))
        P = A(P); q = Netz(s.lod); q.gitter(P, WEISS, UV=P[..., [0, 2]], um=True, winkel=50); q.gitter(P - [0, .05, 0], WEISS, winkel=50); q.profil(P[:, -1] - [0, .02, 0], [(-.05, -.02), (.05, -.02), (.05, .03), (-.05, .03)], WEISS)
        q.balken((10.86, float(s.halb(10.86, 1.8)) - .02, 1.76), (10.86, float(s.halb(10.86, 2.7)) - .02, 2.72), .08, .05, WEISS, .01, hoch=(1, 0, 0))
        if s.lod < 2:                                             # Stützrippen innen, Leiste unter den Pollern
            for a in (2.3, 3.15, 4.0, 4.8, 9.3, 10.2): h = float(hoch(a)); q.balken((a, float(s.halb(a, 1.8)) - .26, 1.80), (a, float(s.halb(a, h)) - .08, h - .03), .04, .10, WEISS, .006, hoch=(0, 1, 0))
        U = np.linspace(5.36, 8.60, 8 if s.lod < 2 else 3); q.profil(np.stack([U, s.halb(U, 2.2), 0 * U + 2.22], 1), [(-.12, -.04), (.40, -.04), (.40, .03), (-.12, .03)], SCHWARZ)
        s.k.beidseits(q)
        U = np.linspace(.10, 1.45, 5); [s.deck(U, z, WEISS, lambda t: np.maximum(s.halb(t, 2.76) - .02, .02), um) for z, um in ((2.77, False), (2.73, True))]; s.k.kasten((1.45, 0, 2.72), (.05, 2 * float(s.halb(1.45, 2.7)) - .08, .11), WEISS, .01)      # Backdeck an der Bugspitze

    def deck(s, U, z, mat, br=None, um=False):
        U = A(U, float); b = s.halb(U, z) if br is None else (br(U) if callable(br) else 0 * U + br); v = np.linspace(-1, 1, 7 if s.lod < 2 else 3); P = np.stack([U[:, None] + 0 * v, b[:, None] * v, z + 0 * U[:, None] * v], -1); s.k.gitter(P, mat, UV=P[..., :2], um=um, var=1.0 if mat == STAHL else 0.0)

    # ---- Aufbauten -----------------------------------------------------------------------------------------------
    def zone(s, pfad, z0, z1, neig, mat, netz=None, d=0.0, zr=None, var=0.0):
        """Geneigte Wandzone entlang eines Grundrisspfads; neig = Versatz nach achtern je Meter Höhe, bezogen auf zr"""
        P = A(pfad, float); zr = z0 if zr is None else zr; n = norm(np.gradient(P, axis=0)); n = np.stack([n[:, 1], -n[:, 0]], 1) * -1
        X = np.stack([np.c_[P[:, 0] + neig * (z - zr), P[:, 1], np.full(len(P), z)] + np.c_[-n * d, 0 * P[:, 0]] for z in (z0, z1)], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        UV = np.stack([np.stack([l, 0 * l + z], 1) for z in (z0, z1)], 1); q = Netz(s.lod); q.gitter(X, mat, UV=UV, um=True, winkel=12, var=var)
        if netz is None and mat == WEISS and s.lod == 0: q.gitter(X - np.c_[n * .04, 0 * P[:, 0]][:, None], CREME, UV=UV, um=False, winkel=12)      # Innenseite, durch die Scheiben gegenüber zu sehen
        (netz or s.k).beidseits(q); return X

    def fensterband(s, pfad, z0, z1, neig, zr, teilung=2.1, dunkel=True):
        """Durchlaufende Scheiben mit geneigten weißen Sprossen, dahinter der Innenraum"""
        s.zone(pfad, z0, z1, neig, 0, s.g, .03, zr)
        if s.lod >= 2: s.zone(pfad, z0, z1, neig, DUNKEL, None, .06, zr)
        if s.lod < 2:
            q = Netz(s.lod); E = A(pfad, float); orte = [p for p in E] + [p for a, b in zip(E[:-1], E[1:]) for p in (teilen(np.stack([a, b]), teilung)[1:-1] if np.linalg.norm(b - a) > 1.6 * teilung else [])]
            for p in orte: q.balken((p[0] + neig * (z0 - zr), p[1], z0), (p[0] + neig * (z1 - zr), p[1], z1), .05, .09, WEISS, .008)
            for z in (z0, z1): q.profil(np.c_[E[:, 0] + neig * (z - zr), E[:, 1], np.full(len(E), z)], [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], WEISS)
            s.k.beidseits(q)

    def platte(s, rand, z0, z1, oben, unten=CREME, blende=WEISS):
        """Deck- oder Dachplatte: rand = Steuerbordumriss von vorn nach achtern"""
        R = A(rand, float); n = len(R); q = Netz(s.lod); q.gitter(np.stack([np.c_[R, np.full(n, z0)], np.c_[R, np.full(n, z1)]], 1), blende, um=True, winkel=20); s.k.beidseits(q)
        for z, m, um in ((z1, oben, False), (z0, unten, True)): v = np.linspace(-1, 1, 5 if s.lod < 2 else 3); P = np.stack([R[:, :1] + 0 * v, R[:, 1:] * v, z + 0 * R[:, :1] * v], -1); s.k.gitter(P, m, UV=P[..., :2], um=um, var=1.0)
        for i in (0, -1):
            if R[i, 1] > .1: s.k.gitter([[(R[i, 0], -R[i, 1], z0), (R[i, 0], -R[i, 1], z1)], [(R[i, 0], R[i, 1], z0), (R[i, 0], R[i, 1], z1)]], blende, zweiseitig=True)

    def pfosten(s, k, z0, z1, y=None):
        """Schwarzer Doppelpfosten Nummer k zwischen zwei Höhen"""
        q = Netz(s.lod); t, e = pf(k, z0), pf(k, z1); y0 = min(HB + .05, float(s.halb(t, z0)) + .05) if y is None else y
        for o in ((-.11, .11) if s.lod < 2 else (0,)): q.balken((t + o, y0, z0), (e + o, HB + .05, z1), .16 if s.lod < 2 else .34, .10 if s.lod < 2 else .16, SCHWARZ, .01, hoch=(1, 0, 0))
        if s.lod < 2: q.balken((t, y0 - .03, z0), (e, HB + .02, z1), .05, .06, WEISS, .004, hoch=(1, 0, 0))
        s.k.beidseits(q)

    def reling(s, pfad, h=1.05, zuege=(.88, .70, .52, .34, .16), beide=True):
        P = A(pfad, float); q = Netz(s.lod)
        if s.lod >= 2: q.gitter(np.stack([P + [0, 0, .05], P + [0, 0, h]], 1), NETZ, var=1.0)
        else:
            for p in teilen(P, 1.25): q.rohr([p, p + [0, 0, h]], .022, WEISS, 6)
            for z in zuege if s.lod == 0 else zuege[::2]: q.rohr(P + [0, 0, z], .012, WEISS, 5)
            q.rohr(P + [0, 0, h], .024, SCHWARZ, 6)
        s.f.beidseits(q) if beide else s.f.kopie(q)

    def schrift(s, text, h, t, z, y, mat, datei='Georgia Bold.ttf', eng=1.0, bogen=None, flach=1.0, breite=None, sperr=.02, schraeg=0.0):
        if s.lod > 1: return
        f = Schrift(SCHRIFTEN + datei); Z, w = f.zug(text, h, sperr) if bogen is None else (f.bogen(text, h, *bogen), 1.0); eng = breite / w if breite else eng
        for sg in (1, -1):
            for P, F in Z: P = P * [eng, flach]; P[:, 0] += schraeg * P[:, 1]; yy = (y(t - P[:, 0] * sg, z + P[:, 1]) if callable(y) else np.full(len(P), y)) * sg; s.k.dazu(np.stack([t - P[:, 0] * sg, yy, z + P[:, 1]], 1), F, mat, N=np.tile([0, sg, 0], (len(P), 1)), UV=P)

    def bogen(s):
        """Eingang mit rundem Portal: Blende vor der Bordwand und vor den Pfosten des Oberdecks, zurückgesetzte dunkle Glastüren"""
        tc, z0, y, h = PORTAL, ZD, HB + .06, U1 + .04; ra, ha, ri, hi = 5.0, 3.56, 3.36, 2.38; n = 33 if s.lod == 0 else [0, 17, 11, 9][s.lod]; a = np.linspace(0, np.pi, n); w = np.arcsin((h - z0) / ha)
        au = np.stack([tc + ra * np.cos(a), z0 + ha * np.sin(a)], 1); inn = np.stack([tc + ri * np.cos(a), z0 + hi * np.sin(a)], 1)
        q = Netz(s.lod); P3 = lambda p, y_=y: np.c_[p[:, 0], np.full(len(p), y_), p[:, 1]]
        q.gitter(np.stack([P3(inn), P3(au)], 1), WEISS, UV=np.stack([inn, au], 1), nach=(0, 1, 0)); q.gitter(np.stack([P3(inn, 4.45), P3(inn)], 1), WEISS, zu=(tc, y - .5, z0), winkel=60); q.gitter(np.stack([P3(au), P3(au, y - .25)], 1), WEISS, von=(tc, y - .12, z0), winkel=60)
        for sg, unten in ((1, pf(13, z0) - .02), (-1, pf(7, z0))):         # Felder neben dem Bogen, außen mit der Neigung der Pfosten
            k = [tuple(p) for p in au if p[1] <= h + .001 and (p[0] - tc) * sg > 0]; k = k if sg > 0 else k[::-1]; e = (tc + sg * ra * np.cos(w), h); ob = unten + N * (h - z0); poly = A([(unten, z0), (ob, h), e] + k[::-1])
            q.vieleck(P3(poly), WEISS, nach=(0, 1, 0)); q.vieleck(P3(poly, y - .2), WEISS, nach=(0, -1, 0)); q.balken((unten, y - .1, z0), (ob, y - .1, h), .16, .22, WEISS, .01, hoch=(1, 0, 0)); q.kasten(((ob + e[0]) / 2, y - .1, h), (abs(ob - e[0]), .22, .06), WEISS, .01)
        # zurückgesetzte Wand mit vier Türflügeln aus dunklem Glas in schwarzem Rahmen; die Scheibe spiegelt, dahinter liegt der dunkle Vorraum
        q.kasten((tc, 4.36, z0 + 1.18), (6.9, .08, 2.36), WEISS, .01); tm = s.tuer; q.kasten((tm, 4.415, z0 + 1.0), (4.06, .05, 2.0), DUNKEL, .004)
        if s.lod < 2:
            G = lambda t0, t1: [[(t0, 4.455, z0 + .06), (t0, 4.455, z0 + 1.94)], [(t1, 4.455, z0 + .06), (t1, 4.455, z0 + 1.94)]]; g = Netz(s.lod)
            for i in range(4): t = tm - 1.5 + i; P = A(G(t - .47, t + .47)); g.gitter(P, 0, UV=P[..., [0, 2]], nach=(0, 1, 0)); [q.kasten((t + d, 4.47, z0 + 1.0), (.05, .06, 1.98), SCHWARZ, .006) for d in (-.475, .475)]; q.rohr([(t + (.36 if i % 2 == 0 else -.36), 4.53, z0 + .75), (t + (.36 if i % 2 == 0 else -.36), 4.53, z0 + 1.35)], .014, STAHL, 6)
            for z in (.04, 1.97): q.kasten((tm, 4.47, z0 + z), (4.1, .07, .08), SCHWARZ, .006)
            s.g.beidseits(g)
        s.k.beidseits(q)
        s.schrift('SÄCHSISCHE', .30, tc, z0, y + .012, SCHRIFT, 'Times New Roman Bold.ttf', 1, (3.90, 54), .80); s.schrift('DAMPFSCHIFFAHRT', .42, tc, z0, y + .012, SCHRIFT, 'Times New Roman Bold.ttf', 1, (3.36, 92), .765)
        # Strahler über dem Bogen und auf der Dachkante vor dem Namensfeld (Nachtfotos 2008, Tagfoto 12.07.2026)
        s.strahler = [[tc - .95, HB + .50, 6.62], [tc + .95, HB + .50, 6.62], [round(pf(5, D1) + .9, 2), HB + .55, D1 + .02]]
        if s.lod < 3: [s.k.kopie(T.anstrahler(s.lod), (t, sg * (HB + .05), z), 0, spiegel=sg < 0) for t, _, z in s.strahler for sg in (1, -1)]
        if s.lod < 3:                                             # je zwei Poller auf schwarzem Sockel vor den Bogenenden, Rettungsring achtern neben der Tür
            for m in (29.53, 34.98):
                for sg in (1, -1): s.k.kasten((m, sg * 4.98, ZD + .06), (1.14, .46, .12), SCHWARZ, .02); [s.poller(m + d, sg * 4.98, ZD + .12, .36) for d in (-.27, .27)]
            for sg in (1, -1): s.k.kopie(T.ring(s.lod), (35.35, sg * 4.46, 3.25), 90)

    def poller(s, t, y, z, h=.5, r=.155, stifte=False):
        """Einzelner dicker Poller mit weißem Deckel, am Bug mit zwei durchgesteckten Stiften"""
        n = 18 if s.lod == 0 else 8; s.k.dreh([(r + .015, 0), (r, .03), (r, h - .05), (r * 1.05, h - .04), (r * 1.05, h - .008)], (t, y, z), SCHWARZ, n); s.k.dreh([(r * 1.05, h - .008), (r * .97, h + .006), (0, h + .01)], (t, y, z), WEISS, n)
        if stifte and s.lod < 2: [s.k.rohr([(t - r - .13, y, z + d), (t + r + .13, y, z + d)], .017, SCHWARZ, 6) for d in (h * .34, h * .72)]

    def namensfeld(s, zeilen, zq):
        """Schwarzes Feld zwischen den Pfosten 5 und 6, Schrift schmal gesetzt. Höhen und Breiten: August 12.07.2026, Cosel 2024 (Pfosten und Decks als Maßstab)"""
        n = Netz(s.lod); z0, z1 = 1.82, D1 + .04; y = HB + .07; X = lambda k, z, d=0: (pf(k, z), y + d, z)
        n.vieleck([X(5, z0), X(6, z0), X(6, z1), X(5, z1)], SCHWARZ, nach=(0, 1, 0)); n.vieleck([X(5, z0, -.06), X(6, z0, -.06), X(6, z1, -.06), X(5, z1, -.06)], SCHWARZ, nach=(0, -1, 0))
        for k in (5, 6): n.balken(X(k, z0), X(k, z1), .10, .16, SCHWARZ, .01, hoch=(1, 0, 0))
        n.balken(X(5, zq, .02), X(6, zq, .02), .06, .08, SCHWARZ, .006)      # Querriegel in Höhe des Oberdecks, darunter der Name
        n.kasten((pf(5.5, zq), y + .055, zq + .035), (PA - .1, .006, .012), WEISS, 0)
        s.k.beidseits(n); [s.schrift(t, h, pf(5.5, z + h / 2) + dt, z, y + .02, WEISS, 'Times New Roman Bold.ttf', e) for t, h, z, e, dt in zeilen]

    def innen(s):
        """Boden, Decke und gedeckte Tische hinter den Scheiben"""
        if s.lod: return
        ti = T.tisch(1, .75, .8, MAHAGONI, STAHL, True); st = T.stuhl(2); le = T.leuchte(0); vf, hf = s.front()
        vorne = lambda F, dz: (lambda t: np.clip(np.interp(t, F[1:, 0] + N * dz + .25, F[1:, 1]), .85, 4.2))
        for a, b, zb, zd, br, ys in ((9.5, 25.9, 1.86, 4.05, vorne(vf, .06), (3.55, 2.0)), (10.9, 39.0, 4.38, 6.45, vorne(hf, .05), (3.55, 2.0)), (40.2, 62.8, .98, 3.11, lambda t: 0 * t + 5.05, (4.4, 2.6)), (39.6, 59.6, 3.56, 5.80, lambda t: 0 * t + 4.1, (3.4, 1.8))):
            U = np.linspace(a, b, 16); s.deck(U, zb, BODEN, br); s.deck(U, zd - .02, CREME, br, um=True); s.k.kasten(((a + b) / 2 + 1, 0, (zb + zd) / 2), (b - a - 5, .1, zd - zb - .05), CREME)
            for t in np.arange(a + 1.6, b - 1, 2.05):
                for y in ys:
                    if y > float(br(t)) - .5: continue
                    for sg in (1, -1): s.k.kopie(ti, (t, sg * y, zb)); s.k.kopie(st, (t - .66, sg * y, zb)); s.k.kopie(st, (t + .66, sg * y, zb), 180); s.k.kopie(le, (t, sg * y, zd - .03))

    def front(s):
        """Grundrisse der gefalteten Glasfront: Hauptdeck (Höhe ZD) und Oberdeck (Höhe U1), Mitte nach Steuerbord"""
        return A([(9.12, 0), (9.12, .85), (9.55, 2.35), (10.75, 3.5), (12.6, 4.35)]), A([(10.4, 0), (10.4, .85), (10.8, 2.35), (12.0, 3.5), (13.2, 4.05)])

    def aufbau(s):
        vf, hf = ([tuple(p) for p in F] for F in s.front())
        # Hauptdeck vorn: weiße Schürze, darüber durchlaufende Scheiben. Oberdeck vorn: Scheiben bis aufs Deck, an der Seite über weißer Brüstung
        s.zone(vf + [(26.4, 4.35)], ZD, 2.50, N, WEISS, zr=ZD); s.fensterband(vf + [(21.6, 4.35)], 2.50, 4.09, N, ZD); s.zone([(21.6, 4.35), (26.4, 4.35)], 2.50, 4.09, N, WEISS, zr=ZD)
        s.fensterband(hf, U1 + .04, 6.49, N, U1); hs = [hf[-1], (13.9, 4.35)]; s.zone(hs + [(24.4, 4.35)], U1, 5.13, N, WEISS, zr=U1); s.fensterband(hs + [(24.0, 4.35)], 5.13, 6.49, N, U1)
        # Zwischen Namensfeld und Bogen führt vor der weißen Wand eine Treppe zum Oberdeck, ihr Ende verdeckt der Bogen (Foto 12.07.2026)
        q = Netz(s.lod); w = [(26.38, ZD), (29.1, ZD), (29.1, U0), (26.38 + N * (U0 - ZD), U0)]
        for y, m in ((4.35, WEISS), (4.31, CREME)): q.vieleck([(a, y, z) for a, z in w], m, nach=(0, y - 4.33, 0))
        s.k.beidseits(q)
        if s.lod < 3: [s.k.kopie(T.treppe(s.lod, (25.9, sg * 4.76, ZD), (29.5, sg * 4.76, U0 - .02), .72, STAHL)) for sg in (1, -1)]
        # Oberdeck mittschiffs: glatte Wand, dann senkrecht geteilte Fenster und eine Tür
        q = Netz(s.lod); w = [(24.4, U1), (30.17, U1), (30.17, 6.49), (24.0 + N * (6.49 - U1), 6.49), (24.0 + N * (5.13 - U1), 5.13), (24.4 + N * (5.13 - U1), 5.13)]
        for y, m in ((4.35, WEISS), (4.31, CREME)): q.vieleck([(a, y, z) for a, z in w], m, nach=(0, y - 4.33, 0))
        s.k.beidseits(q)
        s.zone([(30.17, 4.35), (39.18, 4.35)], U1, 5.05, 0, WEISS); s.zone([(34.73, 4.35), (34.95, 4.35)], 5.05, 6.49, 0, WEISS); s.zone([(35.62, 4.35), (35.80, 4.35)], 5.05, 6.49, 0, WEISS)
        for a, b in ((30.17, 34.73), (34.95, 35.62), (35.80, 39.14)): s.fensterband([(a, 4.35), (b, 4.35)], 5.05, 6.44, 0, U1, 1.55)
        s.platte([(8.85, .01), (8.9, 1.0), (9.25, 2.1), (9.85, 3.0), (10.85, 4.2), (11.8, 5.05), (12.6, HB), (39.6, HB)], U0, U1, STAHL); s.platte([(10.5, .01), (10.55, 1.1), (10.95, 2.2), (11.7, 3.3), (12.8, 4.6), (13.6, 5.15), (14.3, HB), (40.6, HB)], D0, D1, STAHL)
        s.k.kasten((39.16, 0, (U1 + D0) / 2), (.08, 8.7, D0 - U1), WEISS)
        # Achterschiff: tiefer liegender Salon, darüber Promenade mit Glaswand, das Deckshaus endet gerundet
        s.fensterband([(pf(13, 1.6), 5.16), (pf(23, 1.6), 5.16)], 1.60, 3.13, N, 1.60, PA); s.platte([(39.6, HB), (63.9, HB)], A0, A1, STAHL)
        oh = [(39.41, 4.2), (59.78, 4.2)]; s.zone(oh, A1, 3.64, 0, WEISS); s.fensterband(oh, 3.64, 5.60, 0, 3.64, PA); s.zone(oh, 5.60, E0, 0, WEISS); s.zone([(59.78, 4.2), (66.9, 4.2), (67.6, 3.85), (67.85, 3.2)], A1, 5.72, 0, WEISS); s.k.kasten((67.82, 0, 4.62), (.08, 6.4, 2.2), WEISS, .01); s.k.kasten((39.45, 0, (A1 + E0) / 2), (.08, 8.4, E0 - A1), WEISS, .01)
        s.platte([(40.3, HB), (63.4, HB), (63.5, 4.75)], E0, E1, STAHL); s.platte([(63.3, 4.95), (67.2, 4.9), (68.05, 4.2)], 5.70, 5.86, STAHL)
        if s.lod < 3:
            for sg in (1, -1):
                s.k.kopie(T.treppe(s.lod, (63.45, sg * 4.75, A1), (60.3, sg * 4.75, E1 - .02), .8)); s.k.kopie(T.treppe(s.lod, (38.5, sg * 4.75, U1), (40.75, sg * 4.75, E1 - .02), .8))
                s.k.kasten((67.88, sg * 2.2, 4.56), (.05, 1.5, 2.06), SCHWARZ, .01); [s.k.kasten((67.915, sg * 2.2 + d, 4.6), (.03, .56, 1.72), DUNKEL, .004) for d in (-.36, .36)]      # Türen am Achterdeck
                s.k.dreh([(.21, 0), (.21, .03), (.16, .035), (.16, .012)], (66.3, sg * 4.2, 5.05), STAHL, 20, (0, sg, 0)); s.k.dreh([(.16, .012), (0, .013)], (66.3, sg * 4.2, 5.05), DUNKEL, 20, (0, sg, 0))
        for sg in (1, -1):                                        # weiße Brüstung am achteren Ende des Sonnendecks, vorn schräg wie die Pfosten
            B = [(60.95, 6.09), (63.5, 6.09), (63.62, 7.06), (61.5, 7.06)]; [s.k.vieleck([(t, sg * (5.24 + d), z) for t, z in B], WEISS, nach=(0, sg * d, 0)) for d in (-.02, .02)]; s.k.kasten((62.56, sg * 5.24, 7.06), (2.14, .07, .05), WEISS, .01)
        # Pfosten: vorn vom Hauptdeck bis zum Dach, über dem Portal nur bis auf dessen Oberkante, achtern bis zum Handlauf des Sonnendecks
        for k in range(5): s.pfosten(k, ZD, D1 + .06)
        s.pfosten(7, ZD, D1 + .06, HB + .16)
        for k in range(8, 13):
            z = U1
            for _ in range(40): t = pf(k, z); z = .5 * z + .5 * max(U1 + .04, ZD + 3.56 * np.sqrt(max(0, 1 - ((t - PORTAL) / 5.0) ** 2)))
            s.pfosten(k, z - .02, D1 + .06, HB + .05)
        s.pfosten(13, U1 + .02, 6.95, HB + .05)
        for k in range(14, 23): s.pfosten(k, .95, 6.95, HB + .05)
        s.pfosten(23, .95, 4.5, HB + .05); s.pfosten(24, 1.55, 4.5, HB + .05)
        q = Netz(s.lod); q.rohr([(pf(23, 4.4), HB + .05, 4.4), (pf(23, 6.9), HB + .05, 6.9)], .045, WEISS, 8); q.rohr([(pf(24, 4.4), HB + .05, 4.4), (pf(24, 6.5), HB + .05, 6.5)], .045, WEISS, 8); s.k.beidseits(q)      # laufen über dem Handlauf als dünne weiße Stangen aus
        # Relingsrohre zwischen den Pfosten vor den weißen Brüstungen des Vorschiffs, darüber ein schwarzes Rohr an der Dachkante
        if s.lod < 2:
            q = Netz(s.lod)
            for z0, z1 in ((ZD, 2.54), (U1, 5.15)):
                for i in range(6)[::1 if s.lod == 0 else 2]:
                    z = z0 + .12 + (z1 - z0 - .12) * i / 5; U = np.linspace(12.4, 21.7, 9) + N * (z - 1.82); x = np.clip((z - 1.82) / 5.0, 0, 1); y0 = np.minimum(HB, s.halb(U - N * (z - 1.82), 1.82)); q.rohr(np.stack([U, y0 + (HB - y0) * x - .05, 0 * U + z], 1), .011, WEISS, 5)
            s.f.beidseits(q); q = Netz(s.lod); q.rohr([(13.7, HB + .04, 6.93), (40.4, HB + .04, 6.93)], .018, SCHWARZ, 6); [q.rohr([(t, HB + .04, 6.74), (t, HB + .04, 6.93)], .014, SCHWARZ, 5) for t in (15.6, 20.1, 24.7, 29.2, 33.7, 38.2)]; s.k.beidseits(q)
        s.reling([(24.45, 5.2, ZD), (26.5, 5.2, ZD)], .88, (.70, .54, .38, .22)); s.reling([(25.9, 5.2, U1), (28.9, 5.2, U1)], .88, (.70, .54, .38, .22)); s.reling([(41.8, 5.2, A1), (65.7, 5.2, A1)]); s.reling([(41.4, 5.2, E1), (60.95, 5.2, E1)], .88, (.70, .54, .38, .22)); s.reling([(63.42, 5.2, E1), (63.42, .01, E1)], .95); s.reling([(40.5, 5.2, D1), (39.3, 5.2, D1), (39.3, .01, D1)], .95)
        # Steuerhaus: nach außen geneigte Scheiben, weit überstehendes Dach mit schwarzer Kante und Nocken
        w0 = [(23.2, 0), (23.2, 1.25), (23.7, 1.95), (26.2, 1.95), (26.2, 0)]; w1 = [(22.7, 0), (22.7, 1.45), (23.3, 2.35), (26.5, 2.35), (26.5, 0)]; q = Netz(s.lod); g = Netz(s.lod); V = lambda p, z: np.c_[A(p, float), np.full(len(p), z)]
        q.gitter(np.stack([V(w0, D1), V(w0, 7.78)], 1), WEISS, um=True, winkel=10); q.gitter((np.stack([V(w0, D1), V(w0, 7.78)], 1) - [24.7, 0, 0]) * [.97, .97, 1] + [24.7, 0, 0], CREME, um=False, winkel=10)
        # Einzelne Scheiben in breiten weißen Rahmen: vorn eine große, an der Schräge eine schmale, an der Seite zwei und dazwischen die Tür
        o0, o1 = V(w0, 7.78), V(w1, 8.75); m = lambda i, u: (o0[i] + (o0[i + 1] - o0[i]) * u, o1[i] + (o1[i + 1] - o1[i]) * u)
        for i, u0, u1, rand in ((0, 0, 1, (0, .13, .05, .12)), (1, 0, 1, (.13, .13, .08, .12)), (2, 0, .42, (.12, .07, .06, .12)), (2, .42, .63, (.08, .08, .06, .14)), (2, .63, 1, (.07, .12, .06, .12)), (3, 0, 1, (.14, 0, .06, .12))):
            (e0, e1), (f0, f1) = m(i, u0), m(i, u1); s.scheibe(q, g, e0, f0, f1, e1, rand)
        if s.lod == 0:                                            # Fugen und Griff der Tür, Scheibenwischer
            for u in (.42, .63): x = 23.7 + 2.5 * u; q.kasten((x, 1.952, 7.30), (.014, .008, .94), STAHL, 0)
            q.rohr([(24.86, 1.95, 7.62), (24.86, 2.0, 7.62), (24.98, 2.0, 7.62)], .012, STAHL, 6); s.k.rohr([(23.13, .1, 7.80), (22.90, .75, 8.25)], .012, SCHWARZ, 5)
        s.k.beidseits(q); s.g.beidseits(g); s.platte([(22.1, .01), (22.1, 1.3), (22.4, 2.3), (23.2, 3.0), (26.9, 3.0), (27.5, 2.2)], 8.75, 8.90, STAHL, WEISS, SCHWARZ)
        if s.lod == 0: s.k.kasten((23.75, 0, 7.30), (.6, 2.2, .95), MAHAGONI, .02); s.k.kopie(T.stuhl(0), (24.9, .5, D1 + .21)); s.k.kopie(T.stuhl(0), (24.9, -.5, D1 + .21)); s.deck(np.linspace(23.25, 26.15, 4), D1 + .21, BODEN, 1.9)
        if s.lod < 3:                                             # Mast umgelegt, am Kopf das Radar, davor das Topplicht (Zustand auf allen Aufnahmen 2024 bis 2026)
            s.k.rohr([(26.9, 0, 8.25), (27.9, 0, 8.45), (29.4, 0, 8.95)], [.07, .06, .05], WEISS, 8); s.k.balken((26.6, 0, D1), (26.9, 0, 8.3), .12, .12, WEISS, .01); s.k.kasten((29.8, 0, 9.08), (1.75, .22, .14), WEISS, .03); s.k.rohr([(26.78, 0, 7.72), (26.78, .42, 7.72)], .02, WEISS, 6); s.k.kopie(T.scheinwerfer(s.lod, .11), (26.78, .42, 7.73))
            for sg, fa in ((1, .66), (-1, .33)): s.k.kopie(T.laterne(s.lod, fa), (23.4, sg * 2.85, 8.91))
            s.k.rohr([(25.0, 0, 8.90), (25.0, 0, 9.5)], .025, WEISS, 6); s.k.kopie(T.laterne(s.lod, 0), (25.0, 0, 9.5)); s.k.kasten((18.0, 0, D1 + .08), (1.2, 1.2, .16), STAHL, .02, var=1.0); s.oberlicht(33.0, 3.4, 1.1)
            # graues Podest unter dem Steuerhaus, an seiner achteren Kante ein Haltebügel (Fotos 11 und 12 vom 12.07.2026, von der Terrasse aus)
            s.k.kasten((24.75, 0, D1 + .10), (5.9, 9.8, .20), STAHL, .01, var=1.0); s.k.rohr([(27.6, 2.3, D1 + .18), (27.6, 2.3, D1 + 1.15), (27.6, 3.05, D1 + 1.15), (27.6, 3.05, D1 + .18)], .02, SCHWARZ, 6)
        # Zeltdach über dem Sonnendeck auf schrägen Stützen, darunter vorn die Theke
        za, zb = s.zelt; U = np.linspace(za, zb, 12 if s.lod < 2 else 5); v = np.linspace(-1, 1, 9 if s.lod < 2 else 3); Z = 8.12 + .28 * np.sin(np.pi * (U - za) / (zb - za))[:, None] - .28 * (v ** 2)[None]; P = np.stack([U[:, None] + 0 * Z, 3.7 * v[None] + 0 * Z, Z], -1)
        s.k.gitter(P, PLANE, UV=P[..., :2], winkel=50); s.k.gitter(P - [0, 0, .07], PLANE, UV=P[..., :2], um=True, winkel=50, var=.3)
        for e in (P[:, 0], P[:, -1], P[0], P[-1]): s.k.gitter(np.stack([e, e - [0, 0, .16]], 1), WEISS, zweiseitig=True)
        if s.lod < 3: [s.k.kopie(T.kugelleuchte(s.lod), (t, sg * 1.9, 8.02)) for t in np.linspace(za + 1.8, zb - 1.8, 4) for sg in (1, -1)]
        q = Netz(s.lod); [q.balken((t, 3.45, E1), (t + 1.05, 3.45, 7.90), .10, .14, WEISS, .01, hoch=(1, 0, 0)) for t in (45.0, 55.0)]; s.k.beidseits(q)
        if s.lod < 2: [s.k.rohr([(t, 0, E1), (t, 0, 8.12)], .035, WEISS, 8) for t in np.linspace(za + 5.6, zb - 1.6, 4)]
        if s.lod < 3:
            s.k.kasten((43.0, 0, E1 + .52), (.62, 5.0, 1.04), BLAU, .01, var=1.0); s.k.kasten((43.0, 0, E1 + 1.07), (.82, 5.2, .06), STAHL, .01)
            ba = T.bank(s.lod * 2, 1.3, mat=BLAU, gestell=SCHWARZ, ton=1.0); ti = T.tisch(s.lod * 2, .7, 1.2, TUCH, SCHWARZ).aussen(); ti.kasten((0, 0, .7565), (.34, 1.0, .004), STAHL, 0, var=1.0); rng = np.random.default_rng(3); zs = E1 + .01
            for t in np.arange(45.2, 60.6, 1.95):
                for y in (4.0, 1.7):
                    for sg in (1, -1) if s.lod == 0 else (): sitze(s, t, .62, sg * y, zs, 1.3)
                    for sg in (1, -1): s.k.kopie(ba, (t - .62, sg * y, zs), rng.uniform(-2, 2)); s.k.kopie(ba, (t + .62, sg * y, zs), 180 + rng.uniform(-2, 2)); s.k.kopie(ti, (t, sg * y, zs))
            for sg in (1, -1): s.k.kopie(T.ring(s.lod), (63.48, sg * 3.6, 6.75)); s.k.kopie(T.ring(s.lod), (41.75, sg * 5.28, 6.62), 90)

    def oberlicht(s, t, l, b):
        """Schwarz gerahmtes Oberlicht auf dem Vorschiffdach, First in Schiffsrichtung, je Seite vier Scheiben"""
        z0, z1 = D1 + .28, D1 + .56; s.k.kasten((t, 0, D1 + .14), (l, 2 * b, .28), SCHWARZ, .02)
        for sg in (1, -1):
            s.k.vieleck([(t - l / 2, sg * b, z0), (t + l / 2, sg * b, z0), (t + l / 2, 0, z1), (t - l / 2, 0, z1)], DUNKEL, nach=(0, sg * .3, 1)); s.k.vieleck([(t + sg * l / 2, -b, z0), (t + sg * l / 2, b, z0), (t + sg * l / 2, 0, z1)], SCHWARZ, nach=(sg, 0, 0))
            if s.lod < 2: [s.k.balken((x, sg * b, z0 + .01), (x, 0, z1 + .01), .06, .03, SCHWARZ, 0) for x in np.linspace(t - l / 2 + .03, t + l / 2 - .03, 5)]
        s.k.kasten((t, 0, z1 + .01), (l, .09, .04), SCHWARZ, 0)

    def scheibe(s, q, g, a0, b0, b1, a1, rand):
        """Geneigtes Wandfeld (unten a0 bis b0, oben a1 bis b1) mit einer Scheibe; rand = Rahmenbreite bei a, bei b, unten und oben in Metern, 0 = Scheibe läuft weiter"""
        p = lambda u, v: (a0 + (b0 - a0) * u) * (1 - v) + (a1 + (b1 - a1) * u) * v; b = np.linalg.norm(b0 - a0); h = np.linalg.norm(a1 - a0); l, r, u, o = rand
        Q = [p(0, 0), p(1, 0), p(1, 1), p(0, 1)]; x0, x1, y0, y1 = l / b, 1 - r / b, u / h, 1 - o / h; I = [p(x0, y0), p(x1, y0), p(x1, y1), p(x0, y1)]; mi = sum(I) / 4
        n = norm(np.cross(b0 - a0, a1 - a0)); n = n if n @ (mi - A([24.7, 0, 8.2])) > 0 else -n
        for i, br in enumerate((u, r, o, l)):
            j = (i + 1) % 4
            if br == 0: continue
            q.vieleck([Q[i], Q[j], I[j], I[i]], WEISS, nach=n)
            if s.lod < 2: q.vieleck([I[i], I[j], I[j] - n * .05, I[i] - n * .05], WEISS, nach=mi - (I[i] + I[j]) / 2)
            if s.lod == 0: q.vieleck([x - n * .05 for x in (Q[i], Q[j], I[j], I[i])], CREME, nach=-n); q.balken(I[i] - n * .015, I[j] - n * .015, .03, .03, SCHWARZ, 0)      # Dichtung
        (g if s.lod < 2 else q).vieleck([x - n * .02 for x in I], 0 if s.lod < 2 else DUNKEL, nach=n)

    def anker(s):
        """Klappanker in der Klüse: zwei weiß gestrichene Flunken links und rechts des schwarzen Schafts. Ursprung an der Unterkante, +y nach außen"""
        n = Netz(s.lod)
        for sg in (1, -1):
            U = [(sg * x, z) for x, z in ((.33, 0), (.12, 0), (.25, .56), (.31, .56))]; n.vieleck([(x, .12, z) for x, z in U], WEISS, nach=(0, 1, 0))
            for a, b in zip(U, U[1:] + U[:1]): n.gitter([[(a[0], .0, a[1]), (a[0], .12, a[1])], [(b[0], .0, b[1]), (b[0], .12, b[1])]], WEISS, von=(sg * .26, .06, .22))
        [n.kasten((sg * .25, .06, -.02), (.26, .16, .05), WEISS, .01) for sg in (1, -1)]; n.kasten((0, .05, .12), (.22, .12, .28), SCHWARZ, .02); n.kasten((0, .04, .34), (.10, .10, .50), SCHWARZ, .02); return n

    def ausruestung(s, name, spitze):
        if s.lod >= 3: return
        for t in (6.19, 6.96, 7.71): [s.poller(t, sg * (float(s.halb(t, 2.2)) - .16), 2.25, .50, .16, True) for sg in (1, -1)]
        for sg in (1, -1): s.k.kopie(T.poller(s.lod, .22, SCHWARZ), (.62, sg * .62, 2.78), -50 * sg)
        s.k.kopie(T.winde(s.lod, SCHWARZ, STAHL, 2.0), (5.65, 0, ZD))
        if spitze['glocke']: s.k.rohr([(4.95, 0, ZD), (4.95, 0, 3.72), (4.86, 0, 3.86), (4.70, 0, 3.88), (4.58, 0, 3.76)], .028, SCHWARZ, 8); s.k.kopie(T.glocke(s.lod), (4.58, 0, 3.49))
        for t in (69.0, 72.4):
            for sg in (1, -1): y = sg * (float(s.halb(t, 3.97)) - .24); s.k.kasten((t, y, 3.97), (1.1, .42, .08), SCHWARZ, .02); [s.poller(t + d, y, 4.0, .40, .14) for d in (-.29, .29)]
        # Heck: umlaufende Trittleiste, Geländer auf dem Schanzkleid, Rettungsringe, Lüftungsgitter der Maschine mit geneigten Kanten
        s.platte([(72.9, float(s.halb(72.9, 1.5)) + .04), (73.6, 4.62), (74.25, 4.1), (74.6, 3.0), (74.72, 1.5), (74.75, .01)], 1.42, 1.56, STAHL, SCHWARZ, SCHWARZ)
        q = Netz(s.lod); U = np.linspace(66.3, 74.5, 8); G = np.stack([U, s.halb(U, 3.97) - .04, 0 * U + 3.97], 1)
        for p in G: q.rohr([p, p + [0, 0, .62]], .022, WEISS, 6)
        for h in (.32, .62): q.rohr(np.concatenate([G, [[74.5, 0, 3.97]]]) + [0, 0, h], .02, WEISS if h < .5 else SCHWARZ, 6)
        s.f.beidseits(q); q = Netz(s.lod); y = lambda t, z: float(s.halb(t, z)) + .012; g = [(66.22, 2.33), (67.49, 2.33), (67.99, 3.20), (66.72, 3.20)]; q.vieleck([(t, y(t, z), z) for t, z in g], STAHL, nach=(0, 1, 0))
        if s.lod == 0: [q.balken((66.24 + N * (z - 2.33), y(66.3, z) + .01, z), (67.47 + N * (z - 2.33), y(67.5, z) + .01, z), .02, .035, STAHL, .004) for z in np.linspace(2.38, 3.15, 12)]
        s.k.beidseits(q)
        for sg in (1, -1): s.k.kopie(T.ring(s.lod), (73.4, sg * (float(s.halb(73.4, 3.97)) - .10), 4.33), 90)
        s.k.kopie(T.boot(s.lod, 3.1, 1.45, .55, innen=STAHL), (71.6, -1.8, 4.02)); [s.k.kasten((t, -1.8, 3.78), (.12, 1.1, .56), WEISS, .02) for t in (70.9, 72.3)]
        s.k.rohr([(74.2, -3.3, 3.5), (74.2, -3.3, 5.0), (72.0, -2.0, 6.35)], [.11, .10, .06], WEISS, 10); s.k.rohr([(74.15, -3.27, 4.4), (73.0, -2.6, 5.72)], .05, WEISS, 8); s.f.rohr([(72.0, -2.0, 6.3), (71.8, -1.8, 4.75)], .01, SCHWARZ, 5)
        w = .60; s.k.kopie(T.fahne_stock(s.lod, 4.9, .04, spitze['stock']), (.80, 0, 2.77), matrix=[[np.cos(w), 0, np.sin(w)], [0, 1, 0], [-np.sin(w), 0, np.cos(w)]]); s.fahnen.append(dict(t=.80 + 4.8 * np.sin(w), z=2.77 + 4.8 * np.cos(w), art='reederei', h=.9))
        s.k.kopie(T.fahne_stock(s.lod, 3.2, .035, WEISS), (74.7, 0, 3.95), matrix=[[np.cos(.4), 0, np.sin(.4)], [0, 1, 0], [-np.sin(.4), 0, np.cos(.4)]]); s.fahnen.append(dict(t=74.7 + 3.1 * np.sin(.4), z=3.95 + 3.1 * np.cos(.4), art='deutschland', h=1.3))
        y = lambda t, z: s.halb(np.maximum(t, s.vorn(z) + .02), z) + .015; s.schrift(name, spitze['h'], spitze['t'], spitze['z'], y, SCHRIFT, spitze['schnitt'], breite=spitze['breite'], sperr=spitze['sperr'], schraeg=spitze['schraeg'])
        a = 3.74; hy = lambda t, z: float(s.halb(t, z)); e1 = norm(A([.8, hy(a + .4, .9) - hy(a - .4, .9), 0])); e2 = norm(np.cross([0, hy(a, 1.2) - hy(a, .6), .6], e1)); R = np.stack([e1, e2, np.cross(e1, e2)], 1); M = np.diag([1., -1, 1])      # Anker liegt der ausfallenden Bordwand an
        ank = s.anker(); s.k.kopie(ank, (a, hy(a, .80), .80), matrix=R); s.k.kopie(ank, (a, -hy(a, .80), .80), matrix=M @ R @ M, spiegel=True)
        if s.lod < 2:
            f = Schrift(SCHRIFTEN + 'Arial Bold.ttf')
            for text, h, z in ((name, .34, 2.86), ('DRESDEN  D', .24, 2.42)):
                for P, F in f.zug(text, h, .02)[0]: zz = z + P[:, 1]; s.k.dazu(np.stack([s.achtern(zz) + .012, P[:, 0], zz], 1), F, WEISS, UV=P)


def bauen(name, bug, zeilen, lod, zq, tuer, zelt, spitze, nummer=''):
    s = Salonschiff(lod); s.tuer = tuer; s.zelt = zelt; s.rumpf(); s.aufbau(); s.bogen(); s.namensfeld(zeilen, zq); s.innen(); s.ausruestung(bug, spitze)
    if nummer: s.schrift(nummer, .20, pf(.5, 6.6), 6.54, HB + .015, SCHRIFT, 'Times New Roman Bold.ttf', .85)      # Schiffsnummer an der Dachkante
    s.fest_meta = dict(name=name, laenge=L, breite=10.6, rumpfbreite=10.6, tiefgang=.95, rad=None, radius=0, salonlicht=[[15, 3.0], [15, 5.4], [PORTAL, 3.0], [46, 2.2], [57, 2.2], [50, 4.7]], oberdeck=[44.0, 61.0, E1, 5.3], topplicht=[[25.0, 0, 9.6]], hoehe=9.8, hoehe_geklappt=9.8,
        portal=PORTAL, fuehrer=[25.0, .4, D1 + .03, 180])
    return s


# Türen und Zeltdach liegen auf beiden Schiffen etwas verschieden (Breitseiten August 2012, Cosel 2024 und 2026), Schrift am Bug nach den Aufnahmen 2024 und 2026
def august(lod=0): return bauen('August der Starke', 'AUGUST DER STARKE', [('AUGUST', .60, 3.60, .44, 0), ('DER STARKE', .44, 3.03, .405, 0)], lod, 4.46, 32.15, (38.9, 58.3), dict(t=2.79, z=2.22, schraeg=.20, breite=3.70, h=.29, sperr=.02, schnitt='Verdana Bold Italic.ttf', glocke=True, stock=SCHWARZ), '0580 32 20')
def cosel(lod=0): return bauen('Gräfin Cosel', 'GRÄFIN COSEL', [('GRÄFIN', .43, 3.68, .445, .02), ('COSEL', .67, 2.91, .425, -.08)], lod, 4.60, 32.95, (44.0, 61.4), dict(t=2.89, z=2.17, schraeg=0, breite=2.95, h=.27, sperr=.07, schnitt='Verdana Bold.ttf', glocke=False, stock=WEISS))
