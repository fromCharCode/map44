"""Raddampfer der Weißen Flotte aus Maßtabellen. Jedes Schiff übergibt einen Satz Kennwerte (schiffe.py); gemeinsame Bauart
(Rumpf, Radkasten, Decks, Salons, Geländer) steht hier, Besonderheiten hängen die Schiffe selbst an."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
from schrift import Schrift

SCHRIFTEN = '/System/Library/Fonts/Supplemental/'


def kurve(pkt):
    """Glatte Kurve durch Stützpunkte (monotone kubische Interpolation, kein Überschwingen)"""
    p = A(pkt, float); x, y = p[:, 0], p[:, 1]; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
    def f(t):
        t = np.clip(A(t, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(h) - 1); s = (t - x[i]) / h[i]
        return y[i] * (1 + 2 * s) * (1 - s) ** 2 + m[i] * h[i] * s * (1 - s) ** 2 + y[i + 1] * s * s * (3 - 2 * s) + m[i + 1] * h[i] * s * s * (s - 1)
    return f


def teilen_eckig(P, d):
    """Wie teilen, behält aber alle Knickpunkte"""
    P = A(P, float); o = [P[:1]]
    for a, b in zip(P[:-1], P[1:]): n = max(1, int(round(np.linalg.norm(b - a) / d))); o.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.concatenate(o)


def teilen(P, d):
    """Linienzug in gleichmäßige Schritte von etwa d zerlegen"""
    P = A(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, int(round(L[-1] / d)))
    q = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(q, L, P[:, k]) for k in range(P.shape[1])], 1)


class Dampfer:
    def __init__(s, w, lod=0):
        s.w = w; s.lod = lod; s.L = w['L']; s.k = Netz(lod); s.f = Netz(lod); s.g = Netz(lod); s.rad = Netz(lod); s.esse = Netz(lod); s.fahnen = []
        s.bd = kurve(w['deck']); s.bw = kurve(w['wl']); s.zs = kurve(w['sprung']); s.zk = kurve(w['kiel']); s.nn = kurve(w['voelligkeit'])
        s.fd = [.6, 1.2, 3, 6][lod]

    # ---- Rumpf ---------------------------------------------------------------------------------------------------
    def halb(s, t, z):
        """Halbe Rumpfbreite in Höhe z"""
        t = A(t, float); z = A(z, float); zs, zk = s.zs(t), s.zk(t); w = np.clip((zs - z) / (zs - zk), 0, 1); n = s.nn(t)
        f = np.clip((zs - z) / np.maximum(zs, .1), 0, 1); return (s.bd(t) + (s.bw(t) - s.bd(t)) * f) * np.maximum(1 - w ** n, 0) ** (1 / n)

    def aussen(s, t, z, d=0.0):
        """Punkt auf der Steuerbord-Bordwand, um d nach innen versetzt"""
        t = A(t, float); z = A(z, float); y = s.halb(t, z); e = .05
        nt = -(s.halb(np.minimum(t + e, s.L), z) - s.halb(np.maximum(t - e, 0), z)) / (2 * e); nz = -(s.halb(t, z + e) - s.halb(t, z - e)) / (2 * e)
        n = norm(np.stack(np.broadcast_arrays(np.clip(nt, -4, 4), 1.0, np.clip(nz, -3, 3)), -1)); return np.stack(np.broadcast_arrays(t, y, z), -1) - n * (A(d)[..., None] if np.ndim(d) else d)

    def bandmass(s, t):
        """Streckung des Abstands zum Deck: die Zierlinie steigt am überhängenden Heck bis zur Deckskante auf"""
        t = A(t, float)
        if 'hinten' not in s.w: return 1.0 + 0 * t
        te = s.L - 3.2; return .91 / (.91 - .74 * np.clip((t - te) / 3.2, 0, 1) ** 1.3)

    def rumpf(s):
        w = s.w; q = Netz(s.lod); L = s.L; F = sorted(w['rumpffenster'], key=lambda f: f[0]); tief = w.get('band', 1.25)
        ta, te = .9, L - w.get('heckrund', 3.2)
        def S(u, v): return s.aussen(u, s.zs(u) + v)
        zonen = [(ta, w['tunnel'][0], RUMPF), (w['tunnel'][0], w['tunnel'][1], TUNNEL), (w['tunnel'][1], te, RUMPF)]
        fein = s.lod < 2
        for a, b, m in zonen:
            Lo = []
            for (t, br, h, z, art) in F:
                if a < t < b and fein: Lo.append((t, fensterform(t, z - s.zs(t), br, h, art, 8 if s.lod == 0 else 3), art))
            wand(q, S, a, b, -tief, 0, [x[1] for x in Lo], m, du=s.fd * .8, dv=.45 if s.lod == 0 else 1.3, um=True)
            for t, h, art in Lo:
                Si = lambda u, v, d: s.aussen(u, s.zs(u) + v, d)
                if art == 'kreis':
                    oeffnung(q, s.gh, Si, h, .05, RUMPF, MESSING if w.get('messing', True) else WEISS, .035, .03, um=True, hinter=DUNKEL)
                    if s.lod == 0:                                # aufgenieteter Bullaugenring
                        c = h.mean(0); a2 = np.linspace(0, 2 * np.pi, 21)[:-1]; r = np.ptp(h[:, 0]) / 2 + .02
                        q.rohr(Si(c[0] + r * np.cos(a2), c[1] + r * np.sin(a2), 0 * a2 - .008), .014, RUMPF, 6, zu=True)
                else: tn, rb, rt = w.get('rumpflaibung', (.12, .045, .04)); oeffnung(q, s.gh, Si, h, tn, RUMPF, MAHAGONI if w.get('rumpfrahmen', 1) else SCHWARZ, rb, rt, um=True, innen=w.get('nische', (.74, .86, .06, -.02)), hinter=None if s.lod or any(x < t < y for x, y in w.get('unterdeck', ())) else DUNKEL)
            # Unterschiff: zwischen Fensterband und Kiel
            U = np.linspace(a, b, max(3, int((b - a) / s.fd / .8) + 1)); V = np.linspace(0, 1, 9 if s.lod == 0 else 5)
            zo = s.zs(U) - tief; zu = s.zk(U) + 1e-3; Z = zo[:, None] + (zu - zo)[:, None] * (1 - (1 - V) ** 1.7)[None]
            q.gitter(s.aussen(U[:, None] + 0 * Z, Z), m, UV=np.stack([U[:, None] + 0 * Z, Z - s.zs(U)[:, None]], -1))
            if not fein:
                for (t, br, h, z, art) in F:
                    if a < t < b: s.gh.gitter(np.stack([s.aussen(A([t - br * .36, t + br * .36]), z + k, -.02) for k in (-h * .4, h * .4)], 1), 0, UV=[[(0, 0), (0, 1)], [(1, 0), (1, 1)]], um=True)
        if s.lod == 0:                                            # Innenhaut der Salons unter Deck, sonst sieht man durch die Fenster beider Seiten aufs Wasser
            tn = w.get('rumpflaibung', (.12, .045, .04))[0]
            for a, b in w.get('unterdeck', ()):
                Lo = [fensterform(t, z - s.zs(t), br, h, art, 8) for (t, br, h, z, art) in F if a + br / 2 < t < b - br / 2]
                wand(q, lambda u, v: s.aussen(u, s.zs(u) + v, tn + .012), a, b, -tief, -.1, Lo, CREME, du=1.6, dv=tief)
        # Bug: scharfer Vorsteven, Heck: rund auslaufendes Gillungsheck
        n = 7 if s.lod == 0 else 4
        for U, m in ((ta * np.linspace(0, 1, n) ** 1.5, RUMPF), (np.unique(np.r_[te + (L - te) * np.sin(np.linspace(0, np.pi / 2, 16 if s.lod == 0 else 7)), w.get('hinten', L), w.get('hinten', L) + (.03 if 'hinten' in w else 0)]), RUMPF)):
            V = np.linspace(0, 1, 15 if s.lod == 0 else 7)
            Z = s.zs(U)[:, None] + (s.zk(U) + 1e-3 - s.zs(U))[:, None] * V[None]; P = np.stack(np.broadcast_arrays(U[:, None], s.halb(U[:, None] + 0 * Z, Z), Z), -1)
            q.gitter(P, m, UV=np.stack([U[:, None] + 0 * Z, (Z - s.zs(U)[:, None]) * s.bandmass(U)[:, None]], -1), winkel=50)
        zst = w['steven']; q.kasten((-.03, 0, (zst - w['T'] * .9) / 2), (.09, .07, zst + w['T'] * .9), RUMPF, .02)
        # waagerechte Wülste am Bug und kurze am Heck
        if s.lod == 0:
            for a, b, z in w.get('wuelste', ()):
                U = np.linspace(a, b, int((b - a) / .5) + 2); q.profil(s.aussen(U, s.zs(U) + z), [(-.015, -.035), (.025, -.015), (.025, .015), (-.015, .035)][::-1], RUMPF, hoch=(0, 0, 1))
        s.k.beidseits(q)
        if s.lod < 2: s.scheuerleiste()

    def deckrand(s, mit_kasten=True):
        """Umriss des Hauptdecks an Steuerbord vom Bug zum Heck einschließlich Radkasten und Ausleger"""
        w = s.w; K = A(w['kasten'], float); a, b = K[0, 0], w['ausleger'][-1][0]; L = s.L; d = s.fd * .8
        U = np.linspace(.02, a, int(a / d) + 2); R = [np.stack([U, s.bd(U), s.zs(U)], 1)]
        if mit_kasten: P = np.concatenate([K[:w['kasten_ende']], A(w['ausleger'], float)]); R.append(np.c_[P, np.full(len(P), w['zd'])])
        U = np.r_[np.linspace(b, L - 3.2, int((L - 3.2 - b) / d) + 2)[1:], L - 3.2 + 3.2 * np.sin(np.linspace(0, np.pi / 2, 14 if s.lod == 0 else 6))[1:]]; R.append(np.stack([U, s.bd(U), s.zs(U)], 1)); R[-1][-1, 1] = 0
        return np.concatenate(R)

    def scheuerleiste(s):
        P = s.deckrand(); q = Netz(s.lod); h, b = s.w.get('leiste', (.15, .085))
        # halbrundes Holz mit Eisenband; quer zeigt nach rechts der Laufrichtung, also nach innen (negativ = außen)
        pr = [(.03, -h * .5), (-b * .55, -h * .46), (-b, -h * .2), (-b, h * .2), (-b * .55, h * .46), (.03, h * .5)]
        holz = np.zeros(len(P) - 1, bool); m = (P[1:, 0] + P[:-1, 0]) / 2
        for a, b in s.w.get('leistenholz', ()): holz |= (m > a) & (m < b)
        i = 0
        while i < len(holz):                                      # Abschnitte aus gebeiztem Holz und gestrichene im Wechsel
            k = i
            while k < len(holz) and holz[k] == holz[i]: k += 1
            for m, a, lage in ([(MAHAGONI, .5, .17), (LINIE, .5, .67)] if holz[i] and h > .22 else [(MAHAGONI if holz[i] else LINIE, 1, .42)]):      # hohe Kante: oben Holz, darunter ein grüner Streifen
                q.profil(P[i:k + 1] + [0, 0, -h * lage], [(x, z * a) for x, z in pr], m, var=0 if m == MAHAGONI else .9, kappen=False)      # .9: eigene Farbe der Scheuerleiste
            i = k
        s.k.beidseits(q)

    def fassade(s, pfad, z0, z1, fenster=(), facetten=(), mat=WEISS, rahmen=MAHAGONI, dicke=.06, innen=CREME, sprossen=False, beide=True, nicht=(), rb=.055):
        """Aufbauwand entlang eines Grundrisspfads (Steuerbord, von vorn nach achtern) mit Fenstern, innen verkleidet.
        sprossen: True = Fensterkreuz, sonst Strecken im Anteil der lichten Öffnung; rb = Breite der Fensterrahmen"""
        sprossen = [((.5, 0), (.5, 1)), ((0, .62), (1, .62))] if sprossen is True else list(sprossen or ())
        P = A(pfad, float); q = Netz(s.lod); gl = Netz(s.lod)
        for i in range(len(P) - 1):
            if i in nicht: continue
            a, b = P[i], P[i + 1]; l = np.linalg.norm(b - a); d = (b - a) / l; li = A([-d[1], d[0]]); Lo = []
            z0a, z1a = (z0 if callable(z0) else (lambda t, k=z0: k + 0 * t)), (z1 if callable(z1) else (lambda t, k=z1: k + 0 * t))
            H = float(z1a(a[0]) - z0a(a[0]))
            def S(u, v, t=0.0):                                   # v in Metern über dem Deck, sonst gerieten die Rahmen oben und unten schmaler als an den Seiten
                u = A(u, float); v = A(v, float); x = a[0] + d[0] * u - li[0] * t; y = a[1] + d[1] * u - li[1] * t
                return np.stack(np.broadcast_arrays(x, y, z0a(x) + (z1a(x) - z0a(x)) * v / H), -1)
            for (t, br, h, zc, art) in fenster:
                if min(a[0], b[0]) < t < max(a[0], b[0]) and abs(d[0]) > .3: Lo.append(((t - a[0]) / d[0], br, h, zc, art))
            for (nr, br, h, zc, art) in facetten:
                if nr == i: Lo.append((l / 2, br, h, zc, art))
            Lo.sort(); form = []
            for (u, br, h, zc, art) in Lo:
                zb = float(z0a(a[0] + d[0] * u)); form.append(fensterform(u, zc - zb, br, h, art, 10 if s.lod == 0 else 4))
            if s.lod < 2:
                wand(q, S, 0, l, 0, H, form, mat, du=s.fd, dv=H / 2, um=True)
                if s.lod == 0: wand(q, lambda u, v: S(u, v, dicke), 0, l, 0, H, form, innen, du=1.5, dv=H)
                for g, (u, br, h, zc, art) in zip(form, Lo):
                    oeffnung(q, gl, S, g, dicke * .35, mat, rahmen, rb, .03, sprossen if s.lod == 0 else (), um=True)
                    if s.lod == 0: oeffnung(q, None, S, g, dicke, innen, rahmen, 0, 0, um=True)
            else:
                wand(q, S, 0, l, 0, H, [], mat, du=9, dv=H, um=True)
                for (u, br, h, zc, art) in Lo:
                    z = zc - z0a(a[0] + d[0] * u); o = (1 - .1 * (art == 'rund'))
                    gl.gitter(S(A([[u - br / 2, u - br / 2], [u + br / 2, u + br / 2]]), A([[z - h / 2, z + h / 2 * o]] * 2), -.02), 0, UV=[[(0, 0), (0, 1)], [(1, 0), (1, 1)]], um=True)
        if beide: s.k.beidseits(q); s.g.beidseits(gl)
        else: s.k.kopie(q); s.g.kopie(gl)

    # ---- Decks und Dächer ----------------------------------------------------------------------------------------
    def flaeche(s, U, br, z, mat, bucht=.0, um=False, ny=9, uvquer=False, netz=None, var=0.0):
        """Waagerechte Fläche über die Breite ±br(U) in Höhe z(U), Bucht = Überhöhung in der Mitte"""
        U = A(U, float); ny = [ny, 5, 3, 3][s.lod]; v = np.linspace(-1, 1, ny); b = br(U) if callable(br) else np.full(len(U), br); zz = z(U) if callable(z) else np.full(len(U), z)
        Y = b[:, None] * v; Z = zz[:, None] + bucht * (1 - v ** 2)[None]; X = U[:, None] + 0 * Y
        UV = np.stack([X, Y], -1); (netz or s.k).gitter(np.stack([X, Y, Z], -1), mat, UV=UV, um=um, winkel=30, var=var)

    def decks(s):
        """Hauptdeck: Planken in der Mitte, gestrichener Stahl am Rand und an den Enden"""
        w = s.w; a, b = w['planken']; L = s.L
        def U(x, y): return np.linspace(x, y, max(3, int((y - x) / s.fd / .8) + 1))
        bk = .07
        s.flaeche(np.r_[.02, U(.3, a)], s.bd, s.zs, DECK, bk); e = np.r_[U(b, L - 3.2), L - 3.2 + 3.2 * np.sin(np.linspace(0, np.pi / 2, 12))[1:]]; e[-1] -= 1e-3; s.flaeche(e, s.bd, s.zs, DECK, bk)
        X = U(a, b); rd = w.get('wassergang', .3); q = Netz(s.lod); v = np.linspace(-1, 1, [9, 5, 3, 3][s.lod]); B = s.bd(X)
        Y = (B - rd)[:, None] * v; Z = s.zs(X)[:, None] + bk * (1 - (Y / B[:, None]) ** 2); s.k.gitter(np.stack([X[:, None] + 0 * Y, Y, Z], -1), PLANKEN, UV=np.stack([X[:, None] + 0 * Y, Y], -1), winkel=30)
        P = np.stack([np.stack([X, B - rd, s.zs(X) + bk * (1 - ((B - rd) / B) ** 2)], 1), np.stack([X, B, s.zs(X)], 1)], 1); q.gitter(P, DECK); s.k.beidseits(q)
        # Ausleger hinter und vor dem Radkasten
        K = A(w['kasten'], float); q = Netz(s.lod); z = w['zd']
        P = np.concatenate([K[w['kasten_ende'] - 1:], A(w['ausleger'], float)[::-1]]); q.vieleck(np.c_[P, np.full(len(P), z + .005)], DECK, um=_uhr(P)); s.k.beidseits(q)

    def untersicht(s, U, b, z, bucht, mat, wand=None):
        """Decke unter einem Dach. Sie reicht ins Randblech hinein, sonst bleibt innen ein Spalt zum Himmel. Über dem Salon (wand) gilt
        sie als Innenraum, der Überstand davor und daneben als Fläche im Freien (var=1)"""
        V = U; W = 0 * U
        if wand is not None and s.lod < 2:
            w = A(wand, float); t = w[:, 0]; k = np.unique(np.round(np.r_[t[0] - .01, t, t[-1] + .01], 3)); V = np.unique(np.r_[U, k[(k > U[0]) & (k < U[-1])]])
            hoechst = np.array([w[np.abs(t - x) < 1e-6, 1].max() if (np.abs(t - x) < 1e-6).any() else np.interp(x, t, w[:, 1]) for x in V]); W = np.where((V < t[0] - 1e-6) | (V > t[-1] + 1e-6), 0, hoechst)
        B = np.interp(V, U, b) + .008; Z = np.interp(V, U, z); W = np.minimum(W, B - .02); hoehe = lambda y: Z[:, None] + bucht * (1 - (y / B[:, None]) ** 2)
        def feld(y, i, var, netz):
            P = np.stack([V[:, None] + 0 * y, y, hoehe(y)], -1)[i]; netz.gitter(P, mat, UV=P[..., :2], um=True, winkel=30, var=var)
        q = Netz(s.lod); x = np.linspace(0, 1, [5, 3, 2, 2][s.lod]); feld(W[:, None] + (B - W)[:, None] * x, slice(None), 1.0, q); s.k.beidseits(q); i = np.flatnonzero(W > 0)
        if len(i) > 1: feld(W[:, None] * np.linspace(-1, 1, [9, 5, 3, 3][s.lod]), slice(i[0], i[-1] + 1), 0.0, s.k)

    def dach(s, U, br, zr, bucht, mat=BLECHDACH, dicke=.09, falz=.62, unten=CREME, rand=None, rippen=True, wand=None):
        """Blechdach mit Stehfalzen, Randblech und Untersicht; br(U) halbe Breite, zr = Traufhöhe (Zahl oder Funktion), wand = Grundriss darunter"""
        U = A(U, float); s.flaeche(U, br, zr, mat, bucht, ny=9, var=1.0 if rippen and mat == BLECHDACH else 0.0)      # 1: Falze auch gemalt, für die Ferne
        s.untersicht(U, A(br(U), float), (zr(U) if callable(zr) else np.full(len(U), zr)) - dicke + .006, bucht, unten, wand)
        z = zr(U) if callable(zr) else np.full(len(U), zr); r = np.stack([U, br(U), z], 1)
        # Stirnkanten folgen der Dachwölbung, sonst klafft vorn und hinten ein Bogen zwischen Randblech und Dachhaut
        x = np.linspace(0, 1, [5, 3, 2, 2][s.lod])[:-1]; bogen = lambda e: np.stack([0 * x + e[0], x * e[1], e[2] + bucht * (1 - x ** 2)], 1) if e[1] > .05 else r[:0]
        r = np.concatenate([bogen(r[0]), r, bogen(r[-1])[::-1]])
        q = Netz(s.lod); q.profil(r, [(0, .012), (-.02, .012), (-.02, -dicke), (0, -dicke)], rand if rand is not None else mat, kappen=False)
        s.k.beidseits(q)
        if rippen and s.lod == 0:
            for t in np.arange(np.ceil((U[0] + .12) / falz), np.floor((U[-1] - .1) / falz) + 1) * falz:      # Raster wie in ship.gdshader
                b = float(br(t)); y = np.linspace(-b, b, 11); zz = (float(zr(t)) if callable(zr) else zr) + bucht * (1 - (y / b) ** 2)
                s.k.profil(np.stack([0 * y + t, y, zz], 1), [(-.008, -.004), (.008, -.004), (.006, .028), (-.006, .028)], mat, kappen=False)

    def sonnendach(s, a, b, br, zt, zf, stuetzen, vorn=2.4, hinten=0.0):
        """Weißes Zeltdach des Oberdecks: First, zwischen den Spriegeln leicht durchhängend, vorn abgewalmt"""
        n = max(4, int((b - a) / (.45 if s.lod == 0 else 1.5))); U = np.linspace(a, b, n); v = np.linspace(-1, 1, 13 if s.lod == 0 else 5)
        def h(u): return zt + (zf - zt) * np.clip((u - a) / max(vorn, .01), 0, 1) * (np.clip((b - u) / hinten, .25, 1) if hinten else 1)
        st = A(stuetzen); ph = np.interp(U, st, np.arange(len(st))); sack = .035 * np.sin(np.pi * (ph % 1)) ** 2 if s.lod == 0 else 0 * U
        Z = zt + (h(U) - zt)[:, None] * (1 - np.abs(v) ** 1.12)[None] - sack[:, None] * (.25 + .75 * np.sin(np.pi * np.abs(v)))[None]; X = U[:, None] + 0 * Z; Y = br * v[None] + 0 * Z
        P = np.stack([X, Y, Z], -1); UV = np.stack([X, Y], -1); s.k.gitter(P, PLANE, UV=UV, winkel=60); s.k.gitter(P - [0, 0, .012], PLANE, UV=UV, um=True, winkel=60, var=.3)
        for sg in (0, -1):                                        # umgeschlagener Saum mit Keder
            e = P[:, sg]; q = np.stack([e, e - [0, 0, .11]], 1); s.k.gitter(q, PLANE, zweiseitig=True)
        for e in (P[0], P[-1]): s.k.gitter(np.stack([e, e - [0, 0, .10]], 1), PLANE, zweiseitig=True)
        if s.lod < 3:                                             # Kugelleuchten unter dem First, abends in Betrieb
            le = T.kugelleuchte(s.lod)
            for t0, t1 in list(zip(stuetzen[:-1], stuetzen[1:]))[::2 if len(stuetzen) > 6 else 1]: u = (t0 + t1) / 2; s.k.kopie(le, (u, 0, float(h(u)) - .06))
        if s.lod == 0:
            for t in stuetzen:
                y = np.linspace(-br, br, 9); z = zt + (float(h(t)) - zt) * (1 - np.abs(y / br) ** 1.12) - .05; s.f.rohr(np.stack([0 * y + t, y, z], 1), .018, WEISS, 6)
            s.f.rohr([(a + vorn, 0, zf - .05), (b, 0, zf - .05)], .02, WEISS, 6)
            for sg in (-1, 1): s.f.rohr([(a, sg * br, zt - .04), (b, sg * br, zt - .04)], .018, WEISS, 6)

    # ---- Geländer ------------------------------------------------------------------------------------------------
    def gelaender(s, pfad, h=.98, abst=1.45, holz=True, netz=True, rohre=(.86, .14), beide=True, fuss=.0, ziel=None, r=.021, pfosten=True):
        """Pfosten, Rohrzüge, hölzerner Handlauf und Drahtnetz entlang eines Decksrands"""
        P = A(pfad, float); q = Netz(s.lod); e = Netz(s.lod)
        if s.lod >= 2:                                            # Fernstufen: ein Band mit der gemittelten Deckung aller Rohre
            q.gitter(np.stack([P + [0, 0, .05], P + [0, 0, h]], 1), NETZ, var=1.0, winkel=60); s.f.kopie(q)
            if beide: s.f.kopie(q, spiegel=True)
            return
        if pfosten:
            for p in teilen(P, abst):
                q.rohr([p + [0, 0, fuss], p + [0, 0, h - .03]], r, WEISS, 8)
                if s.lod == 0: q.dreh([(.045, 0), (.045, .012), (.024, .05)], p, WEISS, 8)
        for z in rohre if s.lod < 2 else rohre[:1]: q.rohr(P + [0, 0, z], .015, WEISS, 6)
        if holz and s.lod < 2: e.profil(P + [0, 0, h], [(-.04, -.012), (.04, -.012), (.044, .006), (.03, .026), (-.03, .026), (-.044, .006)], MAHAGONI)
        elif s.lod < 2: q.rohr(P + [0, 0, h], .02, WEISS, 8)
        if netz and s.lod < 2:
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; G = np.stack([P + [0, 0, rohre[-1]], P + [0, 0, rohre[0]]], 1)
            q.gitter(G, NETZ, UV=np.stack([np.stack([L, 0 * L], 1), np.stack([L, 0 * L + rohre[0] - rohre[-1]], 1)], 1), winkel=60)
        if beide: s.f.beidseits(q); s.k.beidseits(e)
        else: s.f.kopie(q); s.k.kopie(e)

    def stuetzen(s, orte, r=.035, beide=True, farbe=None):
        q = Netz(s.lod); m = s.w.get('stuetzfarbe', WEISS) if farbe is None else farbe
        for (t, y, z0, z1) in orte:
            q.rohr([(t, y, z0), (t, y, z1)], r, m, 10)
            if s.lod == 0: q.dreh([(.07, 0), (.07, .015), (r, .05)], (t, y, z0), m, 8); q.dreh([(r, -.06), (.06, -.015), (.06, 0)], (t, y, z1), m, 8)
        if beide: s.f.beidseits(q)
        else: s.f.kopie(q)

    # ---- Radkasten -----------------------------------------------------------------------------------------------
    def radkasten(s):
        w = s.w; K = A(w['kasten'], float); z0, z1 = w['zd'], w['zb']; y = w['K']; q = Netz(s.lod); gl = Netz(s.lod); n = len(K)
        # gekrümmte Außenhaut: Abwicklung über die Bogenlänge, damit Bullaugen und Nietreihen unverzerrt sitzen
        P = teilen_eckig(K, .16 if s.lod == 0 else [.5, .5, 1.5, 3][s.lod]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; TT = norm(np.gradient(P, axis=0)); li = np.stack([-TT[:, 1], TT[:, 0]], 1)
        def S(u, v, d=0.0):
            u = A(u, float); X = np.stack([np.interp(u, L, P[:, k]) for k in (0, 1)], -1); N_ = norm(np.stack([np.interp(u, L, li[:, k]) for k in (0, 1)], -1)); X = X - N_ * (A(d)[..., None] if np.ndim(d) else d)
            return np.concatenate([X, np.broadcast_to(A(v, float), X.shape[:-1])[..., None]], -1)
        s.kastenflaeche = S; Lo = []
        for (t, zc, dm, me, *art) in w['bullaugen']:
            if isinstance(t, tuple): i = int(np.argmin(np.abs(P[:, 1] - t[0]) + (P[:, 0] > K[w['kasten_vorn'] - 1, 0] + .3) * 9)); u = L[i]   # auf der Stirn: Abstand von der Mittschiffsebene
            elif 0 < t < 1: u = t * L[int(np.argmin(np.linalg.norm(P - K[w['kasten_vorn'] - 1], axis=1)))]   # Bruchteil der Stirnabwicklung
            elif t < 0: u = L[-1] + t                               # negativ: Abstand vom achteren Ende der Abwicklung
            else: i = np.argmin(np.abs(P[:, 0] - t) + (P[:, 1] < y - .8) * 9); u = L[i] + (t - P[i, 0])
            Lo.append((u, fensterform(u, zc, dm, dm, art[0] if art else 'kreis', 12 if s.lod == 0 else 5), dm, zc, me))
        Lo.sort(key=lambda x: x[0]); fein = s.lod < 2
        wand(q, S, 0, L[-1], z0, z1, [x[1] for x in Lo] if fein else [], WEISS, du=.3 if s.lod == 0 else 1.0, dv=.6, um=True, winkel=50, var=.5)
        for u, h, dm, zc, me in Lo:
            if fein and me == 2: oeffnung(q, gl, S, h, .05, WEISS, MAHAGONI, .035, .03, um=True, var=.5, hinter=DUNKEL)
            elif fein:
                oeffnung(q, gl, S, h, .04, WEISS, MESSING if me else WEISS, .03, .03, um=True, hinter=DUNKEL); a = np.linspace(0, 2 * np.pi, 25)[:-1]; r = dm / 2 + .025
                q.profil(S(u + r * np.cos(a), zc + r * np.sin(a), 0 * a), [(-.032, 0), (-.026, .022), (.02, .026), (.032, 0)], MESSING if me else WEISS, hoch=(0, 1, 0), zu=True)
            else: a = np.linspace(0, 2 * np.pi, 7)[:-1]; X = S(u + dm / 2 * np.cos(a), zc + dm / 2 * np.sin(a), -.02); gl.dazu(X, [[0, i + 1, i] for i in range(1, 5)], 0, UV=np.full((6, 2), .5))
        if s.lod == 0: wand(q, lambda u, v: S(u, v, .05), 0, L[-1], z0 - .3, z1, [], TUNNEL, du=1, dv=2)
        # Dach mit Wassernase; Deckfläche als Fächer zur Schiffsmitte
        rand = np.c_[P, np.full(len(P), z1)]; innen = np.c_[P[:, 0], np.minimum(P[:, 1], w['coaming']), np.full(len(P), z1 + .05)]
        G = np.stack([innen, innen * .5 + rand * .5 + [0, 0, .008], rand], 1); q.gitter(G, DECK, UV=G[..., :2]); q.profil(rand, [(0, -.05), (-.022, -.05), (-.022, .02), (0, .02)], DECK if w.get('kastenrand_gruen', 0) else WEISS, kappen=False)
        # Schürze: Außenhaut unter der Scheuerleiste, folgt dem Radkasten von der Rundung bis zum Ausleger; Unterkante über dem Rad geschwungen
        f = kurve(w['schuerze']); B = teilen(K[:w['kasten_ende']], .22 if s.lod == 0 else .9)
        if w.get('schuerze_ecken'):                               # Verlauf mit Knicken: Stützstellen in die Abwicklung aufnehmen
            k = A(w['schuerze'], float); f = lambda x: np.interp(x, k[:, 0], k[:, 1])
            for t in k[:, 0]:
                i = np.nonzero((B[:-1, 0] < t - 1e-4) & (B[1:, 0] > t + 1e-4))[0]
                if len(i): i = i[0]; B = np.insert(B, i + 1, B[i] + (B[i + 1] - B[i]) * (t - B[i, 0]) / (B[i + 1, 0] - B[i, 0]), 0)
        X = B[:, 0]; un = f(X); y3 = lambda z: np.c_[B, z * np.ones(len(B))]
        if w.get('reling') == 'scher':                            # ältere Dampfer: unter der Leiste je nach Schiff weiß oder sandfarben
            sand = w.get('schuerzensand', 0); mi = np.maximum(un, min(z0 - .1, w['holzleiste'][2])); q.gitter(np.stack([y3(z0 - .02), y3(mi)], 1), WEISS, winkel=60, var=.5 if sand == 2 else 0); q.gitter(np.stack([y3(mi), y3(un)], 1), WEISS, winkel=60, var=.5 if sand else 0)
        else: q.gitter(np.stack([y3(z0 - .02), y3((un + z0) / 2), y3(un)], 1), WEISS, winkel=60, var=.5)
        q.gitter(np.stack([y3(z0 - .02) - [0, .05, 0], y3(un) - [0, .05, 0]], 1), TUNNEL, um=True)
        if s.lod == 0: q.rohr(y3(un) - [0, .02, 0], .028, WEISS, 6)
        # Untersicht mit Radausschnitt und Verkleidung zum Rumpf (vorn hohl gezogen, achtern lang auslaufend)
        ax, r = w['radachse'][0], w['radius'] + .12; zu = z0 - (.17 if w.get('schuerze_ecken') else .27); yh = w['Bh'] - .1
        for a, b, m in ((float(K[w['kasten_vorn'] - 1, 0]), ax - r, TUNNEL), (ax + r, w['ausleger'][0][0], TUNNEL)):
            if b > a: q.vieleck([(a, yh, zu), (b, yh, zu), (b, y - .03, zu), (a, y - .03, zu)], m, um=True)
        vo = np.c_[K[:w['kasten_vorn']], np.full(w['kasten_vorn'], zu)]; q.gitter(np.stack([vo * [1, 0, 1] + [0, yh, 0], vo], 1), TUNNEL, um=True)
        a0 = w['verkleidung']
        au = A(w['ausleger'], float); Q = teilen(au, .35 if s.lod == 0 else 1.2); ti = w.get('auslegertief', .3)
        o = np.c_[Q, np.full(len(Q), z0 - .06)]; q.gitter(np.stack([o, o - [0, .0, ti]], 1), RUMPF); mi = np.c_[Q[:, 0], np.minimum(Q[:, 1], w['Bh'] - .05), np.full(len(Q), z0 - .06 - ti)]
        q.gitter(np.stack([o - [0, 0, ti], mi], 1), TUNNEL, um=False)
        if w.get('holzleiste'): a, b, z, zz = w['holzleiste']; q.balken((a, y + .05, z), (b, y + .05, zz), .09, w.get('leistenhoehe', .2 if w.get('leistenstoff', MAHAGONI) == MAHAGONI else .14), w.get('leistenstoff', MAHAGONI), .02)
        if w.get('oberleiste'):                                   # zweites Scheuerholz unter der Deckskante, um Radkasten und Ausleger herum
            z, h = w['oberleiste']; P = np.concatenate([K[1:w['kasten_ende']], A(w['ausleger'], float)[:-1]]); q.profil(np.c_[P, np.full(len(P), z0 + z)], [(.03, -h / 2), (-.07, -h * .42), (-.07, h * .42), (.03, h / 2)], MAHAGONI)
        if w.get('abweisrahmen') and s.lod < 3: s.abweisrahmen(q, f)
        # Abweiser: Rohrrahmen vor dem Rad gegen Treibgut
        if w.get('abweiser') and s.lod < 2:
            a, b, yv, yh, z = w['abweiser']; e = Netz(s.lod); e.rohr([(a, yv, z), (b, yh, z)], .055, w.get('abweiserfarbe', LINIE), 10)
            for t in np.linspace(a + .4, b - .5, 4): m = yv + (yh - yv) * (t - a) / (b - a); e.rohr([(t, m, z), (t - .1, m + .1, max(float(f(t)), z + .3))], .03, w.get('abweiserfarbe', LINIE), 8); e.rohr([(t, m, z), (t + .5, w['Bh'] - .05, z + .25)], .03, w.get('abweiserfarbe', LINIE), 8)
            q.kopie(e)
            if s.lod == 0: _kette(q, (a, yv, z), (a0[0] + .1, float(s.halb(a0[0] + .1, .45)), .55), .18, w.get('abweiserfarbe', LINIE))
        s.k.beidseits(q); s.g.beidseits(gl)
        r_ = T.schaufelrad(s.lod, w['radius'], w['radbreite'], w['schaufeln'], w.get('naben', 2)); s.rad.kopie(r_)

    def abweisrahmen(s, q, f):
        """Balken dicht über dem Wasser vor dem Rad, an zwei Stielen unter der Schürze"""
        r = s.w['abweisrahmen']; y = s.w['K']; m = r['t']; zq = .10 - .8 * s.w.get('hub', 0); q.balken((m - r['vorn'], y - .03, zq), (m + r['hinten'], y - .03, zq), .07, .15, r['stoff'], .015)
        for t in (m - r['stiel'], m + r['stiel']):
            o = float(f(t)) + .10; q.kasten((t, y - .02, (o + zq - .04) / 2), (r.get('breit', .20), .10, o - zq + .04), r['stiele'], .012)
            if s.lod < 2: q.balken((t, y - .05, zq + .02), (t + .1, s.w['Bh'] + .05, .34), .07, .07, r['stiele'], .01)      # Strebe zum Rumpf

    def bogenfeld(s, name, radius, zu, sw=33.0, hoehe=.42, winkel=150, flach=.92, schrift='SuperClarendon.ttc', nr=0, feld=True):
        """Halbkreisfeld am Radkasten mit Namenszug im Bogen; Schatten als eigene Lage"""
        w = s.w; y = w['K']; q = Netz(s.lod); tc = w['radachse'][0] + w.get('bogenversatz', 0)
        a = np.linspace(0, np.pi, 41 if s.lod == 0 else 13); R = np.stack([radius * np.cos(a), radius * flach * np.sin(a)], 1)
        s.feldmitte = (tc, zu)
        if feld and s.lod < 2:
            P = np.stack([tc + R[:, 0], 0 * a + y + .018, zu + R[:, 1]], 1); q.vieleck(P, WEISS, um=_uhr(R) is False and True or True); q.profil(P, [(-.02, 0), (-.012, .03), (.012, .03), (.02, 0)], w.get('bogenrand', WEISS), hoch=(0, 1, 0)); q.balken(P[0], P[-1], .03, .03, WEISS)
        elif feld:                                                # Fernstufen: weißes Feld, ganz fern dazu ein dunkler Kern statt Fächer und Schrift
            for g, mat, dy in ((1.0, WEISS, .018),) + (((w.get('feldkern', .35), SCHRIFT, .05),) if s.lod == 3 else ()):
                P = np.stack([tc + R[:, 0] * g, 0 * R[:, 0] + y + dy, zu + R[:, 1] * g], 1); q.vieleck(P, mat, nach=(0, 1, 0))
        # Zwei Strahler an der Dachkante über dem Namenszug, wie auf Nachtaufnahmen des Terrassenufers (vor 2008)
        zl = w['zb'] - .04; s.strahler = [[round(tc + d * radius * .66, 2), round(y + .42, 2), round(zl - .02, 2)] for d in (-1, 1)]
        if s.lod < 3: st = T.anstrahler(s.lod); [q.kopie(st, (t, y, zl)) for t, _, _ in s.strahler]
        s.k.beidseits(q)
        if s.lod >= 3: return
        f = Schrift(SCHRIFTEN + schrift, nr); Z = f.bogen(name, hoehe, radius - hoehe - .1, winkel)
        for seite in (1, -1):
            for lage, mat, dx, dz in ((.004, SCHATTEN, .022, -.022), (.008, SCHRIFT, 0, 0)) if s.lod == 0 else ((.012, SCHRIFT, 0, 0),):
                for P, F in Z: s.platz(P * [1, flach] + [dx, dz], F, mat, tc, zu, y + .018 + lage, seite)

    def platz(s, P, F, mat, t, z, y, seite, netz=None, var=0.0):
        """Ebenes Zeichen auf eine senkrechte Bordfläche legen, lesbar von außen"""
        P = A(P, float); X = np.stack([t - P[:, 0] * seite, np.full(len(P), y * seite), z + P[:, 1]], 1); (netz or s.k).dazu(X, F, mat, N=np.tile([0, seite, 0], (len(P), 1)), UV=P, var=var)


def _uhr(P):
    P = A(P, float); return bool(((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum()) < 0)


def _kette(q, a, b, durch, mat, glied=.11, r=.011, ecken=(8, 5)):
    """Stegkette als Folge kleiner Ringe, abwechselnd gedreht, mit Durchhang"""
    a, b = A(a, float), A(b, float); n = max(3, int(np.linalg.norm(b - a) * 1.06 / (glied * .74))); w = np.linspace(0, 2 * np.pi, ecken[0] + 1)[:-1]
    x = np.linspace(0, 1, n + 1); P = a + (b - a) * x[:, None] - A([0, 0, durch]) * (4 * x * (1 - x))[:, None]
    for i in range(n):
        d = norm(P[i + 1] - P[i]); m = (P[i] + P[i + 1]) / 2; h = norm(np.cross(d, [0, 0, 1.0])); v = np.cross(h, d); e = h if i % 2 else v
        q.rohr(m + d * (glied * .5 * np.cos(w))[:, None] + e * (glied * .28 * np.sin(w))[:, None], r, mat, ecken[1], zu=True)


def kette(q, a, b, durch=.1, mat=SCHWARZ, glied=.11, r=.011, ecken=(8, 5)): _kette(q, a, b, durch, mat, glied, r, ecken)
