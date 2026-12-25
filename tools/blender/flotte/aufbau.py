"""Aufbauten der Raddampfer: Salons, Oberdeck, Steuerhaus, Schornstein, Masten, Vor- und Achterschiff, Einrichtung."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
from dampfer import Dampfer, kurve, teilen, kette, _uhr, SCHRIFTEN
from schrift import Schrift


def sitze(s, t, dt, y, z, breite):
    """Sitzplätze einer Tischgruppe für die Fahrgäste merken: [t, y, Deckshöhe, Blickrichtung in Grad gegen achtern]"""
    k = max(1, int(breite / .6)); s.plaetze = getattr(s, 'plaetze', [])
    for i in range(k):
        for sg, w in ((-1, 0), (1, 180)): s.plaetze.append([round(float(t + sg * dt), 2), round(float(y + (i - (k - 1) / 2) * breite / k), 2), round(float(z), 2), w])


class Schiff(Dampfer):
    def bauen(s):
        w = s.w; s.gh = Netz(s.lod)                               # Scheiben des Rumpfs, werden gespiegelt
        s.rumpf(); s.g.beidseits(s.gh)
        s.decks()
        if w.get('kasten'): s.radkasten()
        for name in w['bau']:
            if s.lod >= 3 and name in ('beiboot', 'bestuhlung', 'vorschiff', 'achterschiff', 'mast'): continue   # ab 750 m kleiner als ein Bildpunkt
            getattr(s, name)()
        return s

    # ---- Salons --------------------------------------------------------------------------------------------------
    def salon(s, v):
        """Decksalon: Grundrisspfad, Fenster, Dach, Innenraum. v = Kennwerte des Salons"""
        zd = lambda t: s.zs(t) + .06; zr = v['traufe']; zi = (lambda t: zr(t) - .06) if callable(zr) else zr - .06
        art = dict(rahmen=v.get('rahmen', MAHAGONI), sprossen=v.get('sprossen', False), rb=v.get('rahmenbreite', .055))
        s.fassade(v['pfad'], zd, zi, v.get('fenster', ()), v.get('facetten', ()), nicht=v.get('offen', ()), **art); P = A(v['pfad'], float); q = Netz(s.lod)
        if 'stirn' in v: t, y = P[1]; s.fassade([(t, -y), (t, y)], zd, zi, facetten=[(0, *v['stirn'])], beide=False, **art)   # ein Fenster über die Mitte hinweg lässt sich nicht spiegeln
        # Sockel- und Brüstungsleiste gliedern die Wand
        if s.lod < 2:
            bahn = np.c_[P, zd(P[:, 0])]; q.profil(bahn, [(.0, 0), (-.025, 0), (-.025, .16), (-.012, .18), (0, .18)], v.get('sockel', WEISS), kappen=False)
            b = v.get('bruestung', 1.0)
            if b: q.profil(bahn + [0, 0, b], [(0, -.02), (-.022, -.02), (-.026, 0), (-.022, .02), (0, .02)], WEISS, kappen=False)
        for tu in v.get('tueren', ()) if s.lod < 3 else (): s.tuer(q, P, tu, zd)
        if 'stirntafel' in v:                                     # Mahagonifeld unter den mittleren Stirnfenstern
            u, o = v['stirntafel']; X = np.c_[P[:2], zd(P[:2, 0])]; q.profil(X + [0, 0, (u + o) / 2], [(0, u - o), (-.045, u - o), (-.055, 0), (-.045, o - u), (0, o - u)] * A([1, .5]), MAHAGONI, kappen=True)
        s.k.beidseits(q)
        if 'dach' in v: s.dach(*v['dach'][:4], **{'wand': P, **v.get('dachart', {})})
        if 'randdach' in v:                                       # Dach bis über die Bordwand, auf Stützen an der Deckskante
            r = v['randdach']; a, b, m, bu = r['von'], r['bis'], r['breite'], r['bucht']; f = lambda t: np.minimum(s.bd(t) + .05, m)
            s.dach(np.linspace(a, b, 20 if s.lod < 2 else 9), f, zr, bu, dicke=.13, rand=WEISS, wand=P); s.stuetzen([(t, float(s.bd(t)) - .12, float(s.zs(t)), zr - .12) for t in r['stuetzen']], .028)
            if s.lod < 2:                                         # breite Firstabdeckung, an der Vorderkante heruntergezogen
                q = Netz(s.lod); q.profil([(a + .1, 0, zr + bu), (r['first'], 0, zr + bu)], [(-.19, -.02), (-.17, .045), (.17, .045), (.19, -.02)], BLECHDACH, kappen=True); s.k.kopie(q)
        if s.lod == 0: s.innenraum(v, P)

    def tuer(s, q, P, tu, zd):
        t, b, h, mat = tu[:4]; i = max(0, min(len(P) - 2, int(np.searchsorted(P[:, 0], t)) - 1)); a, e = P[i], P[i + 1]; d = norm(e - a); li = A([-d[1], d[0]]); u = (t - a[0]) / d[0]
        c = np.r_[a + d * u + li * .02, zd(t)]; ax = A([[d[0], d[1], 0], [li[0], li[1], 0], [0, 0, 1]]); m = ax[1] * .03
        q.kasten(c + [0, 0, h / 2], (b, .05, h), mat, .01, ax); q.kasten(c + m + [0, 0, h * .28], (b * .72, .02, h * .38), mat, .012, ax, var=.5)
        gitter = 'gitter' in tu; gl = Netz(s.lod); f = fensterform(0, 0, b * .72, h * .42, 'scharf') if gitter else fensterform(0, 0, b * .66, h * .36, 'korb', 8); X = c + m * 1.05 + [0, 0, h * .7] + f[:, :1] * ax[0] + f[:, 1:] * ax[2]
        gl.dazu(np.concatenate([X, [X.mean(0)]]), [[(k + 1) % len(X), k, len(X)] for k in range(len(X))], 0, UV=np.full((len(X) + 1, 2), .5)); s.g.beidseits(gl)
        q.profil(X, [(-.02, 0), (-.012, .02), (.012, .02), (.02, 0)], mat, hoch=ax[1], zu=True)
        if gitter and s.lod == 0:                                 # zwei mal drei Scheiben
            o = c + m * 1.2 + [0, 0, h * .7]; q.kasten(o, (.035, .03, h * .42), mat, .004, ax); [q.kasten(o + [0, 0, k * h * .07], (b * .72, .03, .035), mat, .004, ax) for k in (-1, 1)]
        q.rohr([c + m * 1.6 + ax[0] * b * .36 + [0, 0, 1.0 - .07], c + m * 2.4 + ax[0] * b * .36 + [0, 0, 1.0], c + m * 1.6 + ax[0] * b * .36 + [0, 0, 1.0 + .07]], .011, MESSING, 6)

    def innenraum(s, v, P):
        """Boden, Mobiliar und Leuchten hinter den Fenstern"""
        a, b = v.get('innen', (P[0, 0] + .3, P[-1, 0] - .1)); f = lambda t: np.interp(t, P[:, 0], P[:, 1]) - .07; U = np.linspace(a, b, int((b - a) / .8) + 2); s.flaeche(U, f, lambda t: s.zs(t) + .085, BODEN, .0, ny=5)
        zr = v['traufe']; le = T.leuchte(0); st = T.stuhl(2); ti = T.tisch(1, .7, .8, MAHAGONI, MESSING, decke=v.get('decke', True))
        for t in np.arange(v.get('tische_ab', a + 1.2), b - 1.0, v.get('tischabstand', 1.8)):
            y = float(f(t)) - .55
            if y < .6: continue
            for sg in (-1, 1):
                z = float(s.zs(t)) + .085; s.k.kopie(ti, (t, sg * y, z)); s.k.kopie(st, (t - .62, sg * y, z)); s.k.kopie(st, (t + .62, sg * y, z), 180)
                if s.lod == 0: s.k.kopie(le, (t, sg * y * .75, float(zr(t) if callable(zr) else zr) - .02 + .1))

    def unterdeck(s):
        """Salon unter Deck: Boden, helle Innenhaut, gedeckte Tische hinter den Rumpffenstern. Der Boden liegt knapp über dem
        Wasserspiegel statt darunter, sonst zeigte sich im Salon die Elbe; Tische und Stühle stecken dafür 18 cm im Boden"""
        if s.lod: return
        for a, b in s.w['unterdeck']:
            U = np.linspace(a, b, int((b - a) / .9) + 2); zf = .09 - s.w.get('hub', 0); zm = zf - .18; f = lambda t: s.halb(t, .1) - .26; s.flaeche(U, f, zf, BODEN, 0, ny=5); s.flaeche(U, f, lambda t: s.zs(t) - .1, CREME, 0, ny=5, um=True)
            q = Netz(0); y = s.halb(U, .3) - .27; q.gitter(np.stack([np.stack([U, y, 0 * U + zf], 1), np.stack([U, y, 0 * U + .5], 1)], 1), CREME)
            q.gitter(np.stack([np.stack([U, y + .02, 0 * U + zf], 1), np.stack([U, y + .02, 0 * U + .5], 1)], 1), DUNKEL, um=True); s.k.beidseits(q)
            for t in (a, b): zo = float(s.zs(t)) - .1; s.k.kasten((t, 0, (zf + zo) / 2), (.05, float(f(t)) * 2 + .3, zo - zf), CREME)
            ti = T.tisch(1, .7, .9, MAHAGONI, MESSING, True); st = T.stuhl(2); le = T.leuchte(0)
            for t in np.arange(a + 1, b - .8, 1.83):
                y = float(f(t)) - .6
                if y < .5: continue
                for sg in (-1, 1): s.k.kopie(ti, (t, sg * y, zm)); s.k.kopie(st, (t - .6, sg * y, zm)); s.k.kopie(st, (t + .6, sg * y, zm), 180); s.k.kopie(le, (t, sg * y * .8, float(s.zs(t)) - .11), mass=.7)

    def salon_vorn(s): s.salon(s.w['salon_vorn'])
    def salon_achtern(s): s.salon(s.w['salon_achtern'])

    # ---- Oberdeck ------------------------------------------------------------------------------------------------
    def oberdeck(s):
        o = s.w['oberdeck']; z = o['z']; a, b = o['von'], o['bis']; br = o['breite']; tk = o.get('kasten_bis', a)
        U = np.linspace(a, b, int((b - a) / .6 / (1 + s.lod)) + 2); s.flaeche(U, br, z, o.get('belag', DECK), .03)
        q = Netz(s.lod)
        if tk > a:                                                # Süll über dem Radkasten mit Lüftungsschlitzen
            zk = s.w['zb'] + .04; q.gitter([[(a, br - .03, z), (a, br - .03, zk)], [(tk, br - .03, z), (tk, br - .03, zk)]], s.w.get('kantenfarbe', LINIE), um=False)
            if s.lod == 0:
                for t in o.get('schlitze', ()): f = fensterform(t, (z + zk) / 2, .66, .13, 'eck'); q.vieleck(np.stack([f[:, 0], 0 * f[:, 0] + br - .02, f[:, 1]], 1), DUNKEL, um=True)
                for t in o.get('schlitze', ()): f = fensterform(t, (z + zk) / 2, .70, .17, 'eck'); q.profil(np.stack([f[:, 0], 0 * f[:, 0] + br - .03, f[:, 1]], 1), [(-.02, 0), (-.012, .02), (.012, .02), (.02, 0)], LINIE, hoch=(0, 1, 0), zu=True)
        q.profil([(a, br, z), (b, br, z), ], [(.05, .03), (-.035, .03), (-.045, 0), (-.035, -.035), (.05, -.035)], s.w.get('kantenfarbe', LINIE))
        q.balken((tk, br - .02, z - .13), (b, br - .02, z - .13), .035, .20, WEISS); s.k.beidseits(q); s.k.balken((b, -br, z - .1), (b, br, z - .1), .04, .26, WEISS)
        s.flaeche(np.linspace(tk, b, int((b - tk) / .9) + 2), br - .04, z - .12, CREME, 0, um=True, ny=5, var=1.0)
        if s.lod == 0:                                            # Decksbalken von unten sichtbar
            for t in np.arange(tk + .5, b, 1.0): s.k.balken((t, -br + .05, z - .15), (t, br - .05, z - .15), .05, .08, CREME, 0, var=1.0)
        zd = o['zelt']; s.sonnendach(zd['von'], zd['bis'], br + .06, zd['traufe'], zd['first'], o['stuetzen'], zd.get('vorn', 2.4), zd.get('hinten', 0))
        s.stuetzen([(t, br - .07, z, zd['traufe'] - .03) for t in o['stuetzen']], .026, farbe=o.get('stuetzfarbe'))
        g = o.get('gelaender', (a, b)); s.obreling([(g[0], br - .07, z), (g[1], br - .07, z)])
        s.obreling([(b - .05, br - .07, z), (b - .05, o.get('treppenluke', .0) + .02, z)])
        if o.get('ringe'):
            for t, sg in o['ringe']: s.k.kopie(T.ring(s.lod, s.w.get('ringfarbe', ORANGE)), (t, sg * (br + .02), z + .55), 90)

    def obreling(s, P): s.gelaender(P, 1.0, 1.0, holz=True, rohre=(.9, .5, .14))

    def bestuhlung(s):
        """Bank, Tisch, Bank in Reihen; Zufallszahl je Bank gibt den Hölzern verschiedene Töne"""
        if s.lod >= 3: return
        rng = np.random.default_rng(int(s.L * 100))
        for r in s.w['bestuhlung']:
            a, b, ab, ys, br, z = r['von'], r['bis'], r.get('abstand', 1.75), r['y'], r.get('breite', 1.25), r['z']; ba = T.bank(s.lod * 2, br); ti = T.tisch(s.lod * 2, .62, br * .9, r.get('platte', LATTEN), decke=r.get('decke', False))
            if r.get('platte') == TUCH: ti.aussen()
            for t in np.arange(a, b, ab):
                if any(x0 < t < x1 for x0, x1 in r.get('luecken', ())): continue
                zz = float(z(t)) if callable(z) else z
                for y in ys:
                    yy = float(y(t)) if callable(y) else y
                    for sg in (-1, 1):
                        if s.lod == 0: sitze(s, t, .58, sg * yy, zz, br)
                        j = rng.uniform(-.03, .03, 2); s.k.kopie(ba, (t - .58 + j[0], sg * yy, zz), rng.uniform(-1.5, 1.5)); s.k.kopie(ba, (t + .58 + j[1], sg * yy, zz), 180 + rng.uniform(-1.5, 1.5)); s.k.kopie(ti, (t, sg * yy, zz))

    # ---- Steuerhaus und Brücke -----------------------------------------------------------------------------------
    def bruecke(s):
        b = s.w['bruecke']; z = b['z']; R = A(b['rand'], float); f = kurve(R); U = np.unique(np.r_[np.linspace(R[0, 0], R[-1, 0], 14 if s.lod == 0 else 6), R[:, 0]])
        s.flaeche(U, f, z, b.get('belag', DECK), 0.0); s.flaeche(U, f, z - .16, WEISS, 0.0, um=True, ny=5); q = Netz(s.lod); rand = np.stack([U, f(U), 0 * U + z], 1); rand = np.concatenate([[[U[0], 0, z]], rand])
        q.profil(rand, [(.0, .02), (-.03, .02), (-.04, -.06), (-.03, -.17), (0, -.17)], LINIE, kappen=False); s.k.beidseits(q)
        g = rand - norm(np.c_[rand[:, 0] - (R[-1, 0] + 1.0), rand[:, 1], 0 * rand[:, 0]]) * .08; g[:, 1] = np.maximum(g[:, 1], 0); s.gelaender(teilen(g, .4), 1.0, 1.15, rohre=(.88, .5, .12))
        q = Netz(s.lod)
        if s.lod < 2: s.k.kopie(T.scheinwerfer(s.lod, .17), (R[-1, 0] - .4, R[-1, 1] - .5, z + .95)); s.k.kopie(T.scheinwerfer(s.lod, .17), (R[-1, 0] - .4, -R[-1, 1] + .5, z + .95))
        for sg, farbe in ((1, .66), (-1, .33)):                   # Seitenlichter: grün an Steuerbord, rot an Backbord
            p = A([R[-1, 0] - .15, sg * (R[-1, 1] - .12), z + .55]); s.k.kasten(p + [0, -sg * .1, .12], (.5, .02, .3), SCHWARZ, .004); s.k.kopie(T.laterne(s.lod, farbe), p)

    def steuerhaus(s):
        h = s.w['steuerhaus']; z = h['z']; P = A(h['pfad'], float); zo = h['dach']; br = h.get('bruestung', .95)
        s.fassade(P, z, z + br, (), (), mat=h.get('unten', WEISS), innen=MAHAGONI); fe = h['fenster']
        s.fassade(P, z + br, zo, fe.get('t', ()), fe.get('f', ()), mat=MAHAGONI, innen=MAHAGONI, rahmen=MAHAGONI)
        q = Netz(s.lod); bahn = np.c_[P, np.full(len(P), z + br)]; q.profil(bahn, [(0, -.03), (-.03, -.03), (-.045, 0), (-.03, .03), (0, .03)], MAHAGONI, kappen=False)
        if s.lod < 2:
            for p in P: q.balken((p[0], p[1], z + br), (p[0], p[1], zo), .07, .07, MAHAGONI, .01)
        s.k.beidseits(q)
        U = np.linspace(P[:, 0].min() - .18, P[:, 0].max() + .2, 9); m = kurve([(P[0, 0] - .18, P[1, 1] + .1 if len(P) > 3 else P[0, 1]), (P[-2, 0], P[:, 1].max() + .15), (P[:, 0].max() + .2, P[:, 1].max() + .15)]) if len(P) > 3 else (lambda t: 0 * t + P[:, 1].max() + .14)
        s.dach(U, m, zo + .05, .1, h.get('dachmat', BLECHDACH), .07, .5, unten=MAHAGONI, rippen=False); s.k.kasten((P[:, 0].mean(), 0, z + .02), (np.ptp(P[:, 0]), P[:, 1].max() * 2 - .1, .04), LATTEN)
        if s.lod == 0:                                            # Ruder und Pult
            t0 = P[:, 0].min() + .62; s.k.kasten((t0 - .3, 0, z + .5), (.35, 1.3, 1.0), MAHAGONI, .02); w = np.linspace(0, 2 * np.pi, 29)[:-1]; s.k.rohr(np.stack([0 * w + t0, .42 * np.cos(w), z + 1.0 + .42 * np.sin(w)], 1), .022, MAHAGONI, 8, zu=True)
            for a in range(8): d = A([0, np.cos(a * np.pi / 4), np.sin(a * np.pi / 4)]); s.k.rohr([A([t0, 0, z + 1.0]) + d * .05, A([t0, 0, z + 1.0]) + d * .56], .014, MAHAGONI, 6)
            s.k.dreh([(0, -.05), (.07, -.04), (.07, .04), (0, .05)], (t0, 0, z + 1.0), MESSING, 14, (1, 0, 0))
        if h.get('wappen'): h['wappen'](s)

    # ---- Schornstein ---------------------------------------------------------------------------------------------
    def schornstein(s):
        """Klappbarer Oberteil als eigenes Netz (Ursprung im Gelenk), Fuß mit Kragen fest am Schiff"""
        h = s.w['schornstein']; t, r, z0, zg, zo = h['t'], h['r'], h['fuss'], h['gelenk'], h['kopf']; n = 40; e = s.esse; f = h.get('konus', 1.0)
        s.k.dreh([(r * 1.0, z0), (r * 1.0, zg - .02)], (t, 0, 0), h.get('fussfarbe', CREME), n, var=h.get('fussvar', 1.0)); s.k.dreh([(r * 1.22, zg - .16), (r * 1.2, zg - .1), (r * 1.06, zg - .02), (r * 1.03, zg)], (t, 0, 0), WEISS, n)
        H = zo - zg; ra = lambda x: r * (1 + (f - 1) * x); nei = h.get('neigung', .37) / H; q = Netz(s.lod)
        for a, b, m, v in h['baender']:                           # Farbringe als Anteile der Höhe
            q.dreh([(ra(a), H * a), (ra(b), H * b)], (0, 0, 0), m, n, var=v)
        q.dreh([(r * 1.0, .0), (r * 1.035, .02), (r * 1.035, .09), (r * 1.0, .11)], (0, 0, 0), WEISS, n)
        o = ra(1); km = h['baender'][-1][2]; q.dreh([(o, H - .09), (o + .035, H - .08), (o + .035, H), (o - .02, H + .01), (o - .05, H), (o - .05, H - 1.2)], (0, 0, 0), km, n, hohl=True); q.dreh([(o - .05, H - 1.2), (0, H - 1.2)], (0, 0, 0), DUNKEL, n)
        if s.lod == 0:
            for a in h.get('stoesse', (.33, .66)): q.dreh([(ra(a), H * a - .03), (ra(a) + .008, H * a - .028), (ra(a) + .008, H * a + .028), (ra(a), H * a + .03)], (0, 0, 0), h.get('stossmat', WEISS), n)
            for sg in (-1, 1): q.kasten((0, sg * (r + .03), .1), (.16, .07, .22), SCHWARZ)   # Gelenkbeschläge
        if h.get('emblem'): h['emblem'](s, q, ra, H)
        K = np.eye(3); K[0, 2] = nei; e.kopie(q, matrix=K.T if False else K); s.essort = (t, 0, zg)
        if s.lod < 2:                                             # Dampfpfeife und Abblaserohr vor dem Schornstein
            s.k.rohr([(t - r - .16, .25, zg - .1), (t - r - .16, .25, zg + .9)], .03, KUPFER, 8); s.k.dreh([(0, 0), (.06, 0), (.06, .2), (.045, .22), (0, .26)], (t - r - .16, .25, zg + .9), MESSING, 14); s.k.rohr([(t - r - .14, -.2, zg - .1), (t - r - .14, -.2, zg + 1.5)], .035, WEISS, 8)
        for p in h.get('luefter', ()): s.k.kopie(T.luefter(s.lod, p[3], p[4]), p[:3], p[5] if len(p) > 5 else 0)

    def mast(s):
        """Klappmast in Mastkoker, mit Saling, Wanten und Topplicht"""
        for m in s.w['masten']:
            t, zf, zo, r = m['t'], m['fuss'], m['kopf'], m.get('r', .1); n = m.get('neigung', .3); q = s.k; q.rohr([(t, 0, zf), (t + n * .5, 0, (zf + zo) / 2), (t + n, 0, zo)], [r, r * .85, r * .55], m.get('mat', MAHAGONI), 12)
            q.dreh([(0, -.02), (r * .8, .01), (r * .8, .04), (0, .1)], (t + n, 0, zo), m.get('knauf', SCHWARZ), 10)
            if m.get('koker'): h, a, v = m['koker']; q.balken((t, 0, zf), (t + n * h / (zo - zf), 0, zf + h), .30, .34, a, .02, var=v)
            if s.lod < 2:
                if not m.get('koker'): q.kasten((t - .02, -r - .03, zf + .5), (.24, .05, 1.0), SCHWARZ); q.kasten((t - .02, r + .03, zf + .5), (.24, .05, 1.0), SCHWARZ)
                for l in m.get('lichter', ()): p = A([t + n * (l - zf) / (zo - zf) - r - .1, 0, l]); q.kopie(T.laterne(s.lod, 0), p); q.kasten(p + [.05, 0, -.01], (.16, .12, .02), SCHWARZ)
                if m.get('unten'): zz, mu = m['unten']; q.rohr([(t, 0, zf), (t + n * (zz - zf) / (zo - zf), 0, zz)], r * 1.35, mu, 12)
                if m.get('saling'): z = m['saling']; x = t + n * (z - zf) / (zo - zf); q.rohr([(x, -.75, z), (x, .75, z)], .025, m.get('mat', MAHAGONI), 8); [q.dreh([(0, -.09), (.045, -.08), (.075, .02), (.075, .06), (0, .06)], (x - .02, sg * .8, z + .01), SCHWARZ, 10, (-1, 0, 0)) for sg in (-1, 1)]   # Decksstrahler an den Enden
                for p in m.get('stage', ()): s.f.rohr([(t + n * .93, 0, zf + (zo - zf) * .93), p], .008, SCHWARZ, 5)

    # ---- Vor- und Achterschiff -----------------------------------------------------------------------------------
    def vorschiff(s):
        w = s.w; v = w['vorschiff']; q = Netz(s.lod); L = s.lod
        if v.get('schanzkleid'):                                  # niedriges Schanzkleid mit Namen
            b, z = v['schanzkleid']; U = np.linspace(.0, b, 10 if L == 0 else 5); y = s.bd(np.maximum(U, .02)); zo = z - (z - s.zs(b) - .33) * (U / b) ** 1.5; a = np.stack([U, y, s.zs(U)], 1); o = np.stack([U, y + .02 * U, zo], 1)
            q.gitter(np.stack([a, o], 1), WEISS, um=True); q.gitter(np.stack([a, o], 1) - [0, .04, 0], LINIE); q.profil(o - [0, .02, 0], [(-.035, -.01), (.035, -.01), (.035, .02), (-.035, .02)], LINIE); q.vieleck([a[-1], o[-1], o[-1] - [0, .04, 0], a[-1] - [0, .04, 0]], WEISS)
        s.k.beidseits(q); zd = lambda t: float(s.zs(t)) + .05
        if v.get('name') and L < 2:
            f = Schrift(SCHRIFTEN + v.get('schrift', 'SuperClarendon.ttc'), v.get('nr', 0)); Z, br = f.zug(v['name'][0], v['name'][2], .012)
            for seite in (1, -1):
                for P, F in Z:
                    t = v['name'][1] - P[:, 0] * seite; zz = float(v['name'][3]) + P[:, 1]; y = s.bd(np.maximum(t, .02)) + .02 * t * np.clip((zz - s.zs(t)) / .4, 0, 1) + .012; s.k.dazu(np.stack([t, y * seite, zz], 1), F if True else F, SCHRIFT, UV=P)
                if v.get('ohne_ranken'): continue
                for k in (-1, 1): s.ranken(v['name'][1] + k * (br / 2 + .28), v['name'][3] + v['name'][2] * .5, .45, k, seite)
        for (t, y) in v.get('poller', ()): s.k.kopie(T.poller(L), (t, y, zd(t) - .02), v.get('pollerdreh', 8) * (1 if y > 0 else -1)); s.k.kopie(T.poller(L), (t, -y, zd(t) - .02), -v.get('pollerdreh', 8))
        if v.get('winde'): t = v['winde']; s.k.kopie(T.winde(L, haube=s.w.get('windenhaube', KISTE), breite=v.get('windenbreit', 1.5)), (t, 0, zd(t)))
        if v.get('ankerketten') and L < 2:                        # Ketten von der Winde über das Deck zu den Klüsen, davor der Korb für die Bugleine
            for sg in (1, -1):
                P = [(v['winde'] - .36, sg * .30, zd(v['winde']) + .34), (v['winde'] - .95, sg * .32, zd(v['winde']) + .03), (1.75, sg * .42, zd(1.75) + .03)]
                if L == 0:
                    for a, b in zip(P, P[1:]): kette(s.k, a, b, .0, SCHWARZ, .15, .013, (6, 4))
                else: s.k.rohr(P, .025, SCHWARZ, 4)
            s.k.kopie(T.taukorb(L), (1.95, .0, zd(1.95)))
        if v.get('glocke') and L < 2:                             # Glocke in leierförmigem Halter am Bugmast
            t, z = v['glocke']; tm = w['masten'][-1]['t'] + .06 if w.get('masten') else t + .4
            for sg in (-1, 1): s.k.rohr([(tm, 0, z - .42), ((t + tm) / 2, sg * .16, z - .36), (t, sg * .24, z - .12), (t, sg * .22, z + .14), (t, sg * .30, z + .30), (t, sg * .23, z + .36)], .018, WEISS, 6)
            s.k.rohr([(t, -.22, z + .26), (t, .22, z + .26)], .02, WEISS, 6); s.k.kopie(T.glocke(L), (t, 0, z))
        if v.get('ring'): t, y, z = v['ring']; s.k.kopie(T.ring(L, s.w.get('ringfarbe', ORANGE)), (t, y, z))
        if v.get('stock'): t, h = v['stock']; s.k.kopie(T.fahne_stock(L, h, .028), (t, 0, zd(t))); s.fahnen.append(dict(t=t + .02, z=zd(t) + h - .05, art=v.get('flagge', 'sachsen'), h=.75))
        for (t, z, m) in v.get('anker', ()):
            a, b = s.aussen(max(t - .3, .05), z, 0), s.aussen(t + .3, z, 0); dreh = np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))      # an die Bordwand gelegt
            for sg in (1, -1): p = s.aussen(t, z, -.015); s.k.kopie(T.klappanker(L, m), p * [1, sg, 1], dreh * sg, spiegel=sg < 0)
        if L == 0:
            for (t, y) in v.get('klampen', ()): s.k.kopie(T.klampe(), (t, y, zd(t) - .04)); s.k.kopie(T.klampe(), (t, -y, zd(t) - .04))
            for (t, y, l, b_) in v.get('luken', ()): s.k.kasten((t, y, zd(t) + .05), (l, b_, .12), LINIE, .02); s.k.kasten((t, y, zd(t) + .12), (l + .06, b_ + .06, .03), LINIE, .01)

    def ranken(s, t, z, g, k, seite):
        """Gemalte Ranke neben dem Namen: wellige Linie der Länge g mit gegenläufig eingerollten Trieben, zum Namen hin größer (k = Seite)"""
        if s.lod: return
        u = np.linspace(0, 1, 25); zuege = [(np.stack([(.5 - u) * g, .026 * np.sin(u * 3.2 * np.pi)], 1), .004 + .006 * np.sin(np.pi * u))]
        for x, R, sp in ((.42, .034, 1), (.27, .050, -1), (.10, .062, 1), (-.08, .056, -1), (-.24, .042, 1), (-.38, .030, -1)):
            a = np.linspace(0, 1, 18); r = R * (1 - a) ** .75 + .004; w = -sp * np.pi / 2 + sp * a * 2.6 * np.pi; o = .026 * np.sin((.5 - x) * 3.2 * np.pi)
            zuege.append((np.stack([x * g + r * np.cos(w), o + sp * R + r * np.sin(w)], 1), .0035 + .0075 * np.sin(np.pi * np.clip(a * .85 + .15, 0, 1))))
        for P, b in zuege:
            P = P * [-k, 1]; d = norm(np.gradient(P, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1); Q = np.stack([P - n * b[:, None], P + n * b[:, None]], 1).reshape(-1, 2)
            tt = t + Q[:, 0]; zz = z + Q[:, 1]; y = s.bd(np.maximum(tt, .02)) + .02 * tt * np.clip((zz - s.zs(tt)) / .4, 0, 1) + .012; F = gitterflaechen(len(P), 2); X3 = np.stack([tt, y * seite, zz], 1)
            nn = np.cross(X3[F[8, 1]] - X3[F[8, 0]], X3[F[8, 2]] - X3[F[8, 0]]); s.k.dazu(X3, F if nn[1] * seite > 0 else F[:, ::-1], SCHRIFT, UV=Q)

    def achterschiff(s):
        w = s.w; v = w['achterschiff']; L = s.lod; zd = lambda t: float(s.zs(t)) + .05
        for (t, y) in v.get('poller', ()): s.k.kopie(T.poller(L), (t, y, zd(t) - .02)); s.k.kopie(T.poller(L), (t, -y, zd(t) - .02))
        if v.get('winde'): t = v['winde']; s.k.kopie(T.winde(L, breite=1.9, haube=s.w.get('heckhaube', KISTE)), (t, 0, zd(t)))
        if v.get('stock'): t, h, n = v['stock']; a = np.radians(n); s.k.kopie(T.fahne_stock(L, h, .035), (t, 0, zd(t)), matrix=[[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); s.fahnen.append(dict(t=t + h * np.sin(a), z=zd(t) + h * np.cos(a) - .1, art='deutschland', h=1.2))
        for (t, y, z) in v.get('ringe', ()): s.k.kopie(T.ring(L, s.w.get('ringfarbe', ORANGE)), (t, y, z), v.get('ringdreh', 0))
        for (t, z, m) in v.get('anker', ()): a, b = s.aussen(t - .3, z, 0), s.aussen(t + .3, z, 0); s.k.kopie(T.klappanker(L, m), s.aussen(t, z, -.015), np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])))
        if L < 2 and v.get('scheinwerfer'): t, y = v['scheinwerfer']; s.f.rohr([(t, y, zd(t)), (t, y, zd(t) + 1.05)], .03, WEISS, 8); s.k.kopie(T.scheinwerfer(L, .16), (t, y, zd(t) + 1.0), 180)
        if v.get('name') and L < 2:
            f = Schrift(SCHRIFTEN + 'Arial Bold.ttf')
            for text, h, z in v['name']:
                Z, _ = f.zug(text, h, .02)
                for P, F in Z:                                    # auf die Rundung des Hecks legen: Bogenlänge quer, Höhe am Rumpf
                    y = -P[:, 0]; y = -y if True else y; zz = z + P[:, 1]; lo = np.full(len(P), s.L - 3.2); hi = np.full(len(P), s.L - 1e-3)
                    for _ in range(26): m = (lo + hi) / 2; gr = s.halb(m, zz) > np.abs(y); lo = np.where(gr, m, lo); hi = np.where(gr, hi, m)
                    s.k.dazu(np.stack([lo + .018, y, zz + .0], 1), F, SCHRIFT, UV=P)
        # Ruder: Blatt unter dem Heck, Schaft bis ins Deck
        if v.get('ruder'): s.k.kasten((v['ruder'], 0, -.35), (1.5, .07, 1.0), WASSERPASS, .02)

    def beiboot(s):
        b = s.w['beiboot']; L = s.lod
        for sg in b.get('seiten', (1,)):
            q = T.boot(L, b.get('l', 4.6), b.get('b', 1.5), haut=b.get('haut', WEISS), innen=b.get('innen', LINIE)); s.k.kopie(q, (b['t'], sg * b['y'], b['z']))
            for t in (b['t'] - b['ab'] / 2, b['t'] + b['ab'] / 2): s.k.kopie(T.davit(L, b.get('h', 2.0), b['y'] - b['fuss']), (t, sg * b['fuss'], float(s.zs(t))), 0, spiegel=sg < 0)
            if L == 0:
                for t in (b['t'] - b['ab'] / 2, b['t'] + b['ab'] / 2): z = float(s.zs(t)) + b.get('h', 2.0) - .68; s.f.rohr([(t, sg * b['y'], z), (t, sg * b['y'], b['z'] + .62)], .009, TUCH, 5)
            if L < 2 and b.get('name'):
                f = Schrift(SCHRIFTEN + 'Georgia Bold.ttf'); Z, _ = f.zug(b['name'], .1, .02)
                for P, F in Z: s.k.dazu(np.stack([b['t'] - .9 - P[:, 0] * sg, np.full(len(P), sg * (b['y'] + b.get('b', 1.5) / 2 * .985)), b['z'] + .47 + P[:, 1]], 1), F, SCHRIFT, N=np.tile([0, sg, 0], (len(P), 1)), UV=P)
