"""Frauenkirche Dresden, George Bähr 1726 bis 1743, wiederaufgebaut 1994 bis 2005.

Grundriss nach dem LoD2-Modell, Höhen nach dem Längsschnitt in 'Die Bauten von Dresden' (1878, gemeinfrei), Gliederung nach
Fotos des Wiederaufbaus. Achsen: +x Chor (Osten), -x Eingang am Neumarkt. y = 0 ist das Pflaster, Turmkreuz bei 91,2 m.
Werkstoff SteinNeu: heller Postaer Sandstein mit eingestreuten schwarzen Steinen der Ruine; je höher das Alter (Farbe B), desto
mehr Altsteine. Chor und Nordwestturm standen noch und sind fast ganz schwarz.
"""
import lmlib
import math
import numpy as np
from lmlib import *
from lmlib import _clean

INFO = {"file": "frauenkirche.glb", "x": 797.6, "z": -155.7, "yaw": -15.4, "teilhoehe": 28.8, "zelle": 24.0, "ao_weite": 3.5,
        "notes": "Frauenkirche: Grundriss LoD2, Höhen und Gliederung nach fünf eingemessenen Fotos des Wiederaufbaus und der Befliegung."}

M = 'SteinNeu'
# Höhen über dem Eintrag in landmarks.gd (Welt minus 1,1 m), aus Fotos vom Rathausturm, vom Hausmannsturm und vom Neumarkt gemessen
SO, GS, PO, KA, G1, AT, HG = 0.75, 5.85, 6.95, 8.42, 21.62, 22.3, 24.2     # Sockel, Erdgeschossgesims, Postamente, Schäfte, Gebälk, Obergaden, Hauptgesims
HO = 25.12                      # Oberkante Hauptgesims
ATK, ATO = 18.6, 28.6           # Attika: Abstand von der Mitte, Oberkante
FENSTER = [(.34, 0), (.34, .12), (.24, .15), (.20, .07), (.05, .07), (.03, .02), (0, .02)]
# Hauptgesims als (Ausladung, Höhe): Zahnschnittplatte, Hängeplatte, Sima
KRANZ = [(.0, 0), (.08, .01), (.08, .14), (.16, .18), (.16, .33), (.26, .38), (.66, .43), (.66, .60), (.70, .64), (.78, .72), (.88, .84), (.90, .90), (.86, .93), (-.2, 1.06)]
PLATTE = KRANZ[:9] + [(.60, .68), (-.3, .70)]             # am Risalit liegt die Sima auf dem Giebel, das waagerechte Gesims endet mit der Platte
EGK = [(-.02, 0), (.05, .02), (.05, .10), (.14, .14), (.24, .17), (.50, .21), (.50, .33), (.56, .37), (.61, .45), (.57, .48), (.30, .50)]
EGB = [(.59, .46), (.42, .58), (-1.05, 1.12)]               # Blechdach vom Erdgeschossgesims zur zurückgesetzten Wand


def dreh(k):
    def f(p):
        x, z = p
        for _ in range(k % 4):
            x, z = z, -x
        return (x, z)
    return f


def stirn(a, R, hw, c=(0.0, 0.0)):
    """kurze Wand im Winkel a (Grad, 0 = +x, 90 = +z) im Abstand R von c, halbe Breite hw"""
    n = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    t = (n[1], -n[0])
    m = (c[0] + n[0] * R, c[1] + n[1] * R)
    return Wand([(m[0] - t[0] * hw, m[1] - t[1] * hw), (m[0] + t[0] * hw, m[1] + t[1] * hw)])


def eichentuer(g, w, o, tief):
    """zwei Flügel aus dunkler Eiche (Foto Portal C): Sockelbrett, Rechteckfüllung, liegendes Rund, hohe ovale Kartusche, dazu
    Schlagleiste mit Kapitell, Langschilde mit Drücker und Bänder aus Eisen"""
    if lmlib.FLACH:
        return
    zz = .02 - tief
    K = dict(age=0, ash=0)
    h = o.y1 - o.y0
    g.box(w, o.c - .05, o.c + .05, o.y0 + .04, o.y1 - .09, zz, zz + .075, 'Eiche', faces='flr', c=.015, **K)
    if lmlib.GROB:
        return
    g.box(w, o.c - .085, o.c + .085, o.y1 - .27, o.y1 - .13, zz, zz + .10, 'Eiche', faces='flrtb', c=.02, **K)
    g.box(w, o.c - .085, o.c + .085, o.y0 + .04, o.y0 + .30, zz, zz + .10, 'Eiche', faces='flrt', c=.02, **K)
    leiste = [(.045, 0), (.045, .020), (.022, .042), (0, .030), (-.012, .006)]
    for q in (-1, 1):
        m, b = o.c + q * (o.w / 4 + .022), o.w / 2 - .29
        g.box(w, m - b / 2 - .06, m + b / 2 + .06, o.y0 + .10, o.y0 + .30, zz, zz + .035, 'Eiche', faces='flrt', c=.012, **K)
        for u, v, art in ((.14, .33, 'rect'), (.385, .58, 'oval'), (.645, .935, 'oval')):
            f = Op(m, b, o.y0 + h * u, o.y0 + h * v, art, n=20 if art == 'oval' else None)
            ring = f.contour() if art == 'oval' else [(f.a, f.y0), (f.a, f.y1), (f.b, f.y1), (f.b, f.y0)]
            g.sweep('Eiche', ring, leiste, w=w, plane='v', closed=True, base=zz, smooth=art == 'oval', **K)
            i = Op(m, b - .14, f.y0 + .07, f.y1 - .07, art, n=16 if art == 'oval' else None)
            if art == 'rect':
                g.box(w, i.a, i.b, i.y0, i.y1, zz, zz + .026, 'Eiche', faces='flrtb', c=.026, **K)
            else:
                s = i.ss()
                g.between(w, s, i.lo(s), i.hi(s), zz + .026, 'Eiche', **K)
                g.sweep('Eiche', i.contour(), [(.03, 0), (0, .026)], w=w, plane='v', closed=True, base=zz, **K)
        # Langschild und Drücker, zwei Bänder an der Außenkante
        x = o.c + q * .115
        g.box(w, x - .028, x + .028, o.y0 + .92, o.y0 + 1.22, zz, zz + .012, 'Eisen', faces='flrtb', **K)
        A, B, C = w.xz(x, zz + .01), w.xz(x, zz + .07), w.xz(x + q * .10, zz + .07)
        g.tube('Eisen', [(A[0], o.y0 + 1.12, A[1]), (B[0], o.y0 + 1.12, B[1]), (C[0], o.y0 + 1.115, C[1])], .011, 6, **K)
        for y in (h * .357, h * .612):
            e = o.c + q * (o.w / 2 - .09)
            g.box(w, min(e, e - q * .30), max(e, e - q * .30), o.y0 + y - .03, o.y0 + y + .03, zz, zz + .010, 'Eisen', faces='flrtb', **K)


def st(genau, mittel, fern):
    """Teilung je Stufe: nah, ab 70 m (GROB), ab 200 m (FLACH)"""
    return fern if lmlib.FLACH else mittel if lmlib.GROB else genau


def auswahl(A, n):
    """n Stützstellen eines Profils, Anfang und Ende bleiben"""
    A = np.asarray(A)
    return A if len(A) <= n else A[np.unique(np.linspace(0, len(A) - 1, n).round().astype(int))]


class Kirche:
    def __init__(self):
        self.g = Geo()
        self.g.vorhang = False
        self.g.blatt_grob = True                        # Kapitelle behalten in der Mittelstufe ihr Laub, der Umriss lebt davon
        self.r = np.random.default_rng(1743)

    def vase(self, x, y, z, yaw, s, mat):
        if not lmlib.FLACH:
            self.g.fig('vase', x, y, z, yaw, s, mat)
            return
        self.g.lathe(mat, (x, z), [(.16 * s, y), (.10 * s, y + .25 * s), (.27 * s, y + .62 * s), (0, y + s)], 5, age=.5, ash=0)

    # ----- Bauglieder der unteren Zone
    def bogenwand(self, w, o, y0, ss, ob, d=0.0, **k):
        """Wand von y0 bis unter eine Bogenlinie (ss, ob), darin die Öffnung o"""
        g = self.g
        if lmlib.FLACH:                                 # das Fenster liegt dort als Feld auf der Wand
            g.between(w, ss, np.full(len(ss), float(y0)), ob, d, **k)
            return
        al = np.unique(np.concatenate([np.asarray(ss, float), o.ss()]))
        yo = np.interp(al, ss, ob)
        for teil in (al <= o.a + 1e-6, al >= o.b - 1e-6):
            g.between(w, al[teil], np.full(teil.sum(), float(y0)), yo[teil], d, **k)
        mi = (al >= o.a - 1e-6) & (al <= o.b + 1e-6)
        if o.y0 > y0 + .01:
            g.between(w, al[mi], np.full(mi.sum(), float(y0)), np.full(mi.sum(), o.y0), d, **k)
        g.between(w, al[mi], o.hi(al[mi]), yo[mi], d, **k)

    def sprossen(self, w, o, quer, tief=.45, senk=2):
        """breite Kreuzstöcke vor den schmalen Sprossen: die Fenster sind drei Flügel breit"""
        g = self.g
        k = dict(faces='flr', age=0, ash=0)
        for i in range(1, senk + 1):
            s = o.a + o.w * i / (senk + 1)
            g.box(w, s - .055, s + .055, o.y0, float(o.hi(np.array([s]))[0]) - .02, .02 - tief, .16 - tief, 'FrameWhite', **k)
        for y in quer:
            g.box(w, o.a, o.b, y - .055, y + .055, .02 - tief, .15 - tief, 'FrameWhite', faces='ftb', age=0, ash=0)

    def achse(self, w, s, b=2.4, tuer=False, attika='rect', alt=.2, bl=None, we=None, tief=.45):
        """Fensterachse: Erdgeschoss, hohes Rechteckfenster, Rundbogenfenster, Obergaden. Liefert die Öffnungen je Zone"""
        g = self.g
        K = dict(mat=M, ash=0)
        g.age = alt
        wo, so = w, s
        w = we or w
        s = s / wo.L * w.L if w.glatt else w.L / 2 + (s - wo.L / 2 if abs(wo.L - w.L) < 1.5 else 0)
        if tuer:
            # Foto Portal C: glatt eingeschnittene Blende mit Stichbogen und Schlussstein, in ihrer Rückwand unten die schmale hohe Tür,
            # darüber ein Steinband und das Oberlicht aus zwei Fenstern
            no, zr = Op(s, 2.15, SO, 4.58, 'seg', rise=.38, n=st(8, 4, 2)), .42
            g.fenster(w, no, zr, glas=None, **K)
            o0, ob = Op(s, 1.45, SO, 3.52), Op(s, 1.45, 3.94, 4.62)
            g.panel(w, no.a, no.b, SO, no.top, [o0, ob], -zr, M, age=alt, ash=1)
            g.fenster(w, o0, .22, d=-zr, frame=st([(.07, 0), (.07, .025), (0, .025)], None, None), glas='Eiche', holz='Eiche', cols=1, rows=1, **K)
            eichentuer(g, w, o0, zr + .22)
            g.fenster(w, ob, .16, d=-zr, cols=6, rows=2, bar=.03, rahmen=.05, holz='FrameWhite', **K)
            g.box(w, s - .07, s + .07, 3.94, 4.62, -zr - .15, -zr, M, faces='flr', age=alt, ash=0)          # Mittelpfosten
            konsole(g, w, s, 5.05, GS, .55, .34, M, age=alt)
            for i in st(range(5), range(5), (4,)):
                g.box(w, s - 1.9 - .30 * i, s + 1.9 + .30 * i, -.6, SO - .15 * i, 0, 1.0 + .32 * i, M, age=.5, ash=0)
            # Schwelle: eine Platte in der Blende, sie reicht unter der Tür durch bis auf das Podest
            g.box(w, no.a, no.b, SO - .05, SO + .03, -zr - .2, .06, M, faces='ft', age=.45, ash=0)
            unten = [no]
        else:
            o0 = Op(s, b - .1, 2.05, 4.75, 'seg', rise=.36, n=st(None, 4, 2))
            g.fenster(w, o0, .35, frame=st([(.30, 0), (.30, .10), (.18, .13), (.05, .05), (0, .02)], [(.30, 0), (.30, .10), (0, .02)], None), cols=6, rows=6, bar=.045, holz='FrameWhite', **K)
            unten = [o0]
        w, s = wo, so
        o1 = Op(s, b, 8.15, 13.1)
        o2 = Op(s, b, 13.9, 19.7 - b / 2, 'arch', n=st(None, None, 4))
        g.fenster(w, o1, tief, frame=st(FENSTER, FENSTER[::3] + FENSTER[-1:], None), cols=6, rows=8, bar=.035, holz='FrameWhite', **K)
        g.fenster(w, o2, tief, frame=st(FENSTER, FENSTER[::3] + FENSTER[-1:], None), cols=6, rows=8, bar=.035, holz='FrameWhite', **K)
        self.sprossen(w, o1, [10.62], tief)
        self.sprossen(w, o2, [15.4, 16.95, o2.y1], tief)
        # flache Rundbogenvorlage um beide Fenster
        t = np.linspace(0, math.pi, st(17, 11, 5))
        R = bl or b / 2 + 1.06
        pth = [(s - R, KA)] + [(s - R * math.cos(a), o2.y1 + R * math.sin(a)) for a in t] + [(s + R, KA)]
        if not lmlib.FLACH:
            g.sweep(M, pth, st([(.12, 0), (.12, .11), (.04, .14), (-.05, .06), (-.05, 0)], [(.12, 0), (.12, .12), (-.05, .10), (-.05, 0)], []), w=w, plane='v', age=alt, ash=0)
        if attika is None:
            konsole(g, w, s, o2.y1 + R + .02, G1, .5, .3, M, age=alt + .1)
        oben = []
        if attika == 'rect':
            o3 = Op(s, b - .05, 22.6, 23.95)
            g.fenster(w, o3, .45, frame=[(.12, 0), (.12, .05), (.03, .05), (0, .02)], cols=6, rows=2, bar=.035, holz='FrameWhite', **K)
            self.sprossen(w, o3, [])
            oben = [o3]
        return unten, [o1], [o2], oben

    def feld(self, w, ys, alt):
        # glatte Wand der Fernstufe, Eckpunkte nur in den Höhen ys
        s = np.linspace(0, w.L, 1 + (max(1, int(math.ceil(w.L / w.ds))) if w.glatt else 1))
        for a, b in zip(ys[:-1], ys[1:]):
            self.g.between(w, s, np.full(len(s), float(a)), np.full(len(s), float(b)), 0, M, age=alt, ash=1.0)

    def wand(self, w, unten=(), o1=(), o2=(), oben=(), alt=.2, top=HG + .1, we=None):
        g = self.g
        K = dict(mat=M, age=alt, ash=1.0)
        e = we or w
        if lmlib.FLACH:
            self.feld(e, (-1.2, 1.5, GS + .1), alt)
            self.feld(w, (PO - .7, G1 + .1), alt)
            self.feld(w, (AT - .1, top), alt)
            return
        g.panel(e, 0, e.L, -1.2, GS + .1, unten, **K)
        g.panel(w, 0, w.L, PO - .7, 13.5, o1, **K)
        g.panel(w, 0, w.L, 13.5, G1 + .1, o2, **K)
        g.panel(w, 0, w.L, AT - .1, top, oben, **K)

    def pil(self, w, s, wd=1.36, p=.26, alt=.3):
        g = self.g
        if lmlib.FLACH:
            g.rect(w, s - wd / 2, s + wd / 2, KA, G1, p, M, age=alt, ash=0)
            return
        g.pilaster(w, s, wd, p, KA, G1, hb=.45, hc=1.42, mat=M, full=True, age=alt, ash=1.0)
        # Gehänge unter dem Kapitell: Schild mit herabhängender Spitze
        g.scheibe(w, s, G1 - 1.86, [(.36, p), (.32, p + .07), (.17, p + .09), (0, p + .12)], 10, M, sq=(1, 1.15), age=alt, ash=0)
        g.sweep(M, [(s - .20, G1 - 2.2), (s, G1 - 2.62), (s + .20, G1 - 2.2)], [(.10, p), (.05, p + .07), (-.05, p + .07), (-.10, p)], w=w, plane='v', age=alt, ash=0)

    def zuege(self, art, vor, luecke, ring=None):
        """offene Gesimszüge entlang des Rings. luecke(i) liefert None, True (ganze Wand) oder (s0, s1) für die Unterbrechung"""
        ring = ring or self.ring
        n = len(ring)
        g0 = next(i for i in range(n) if luecke(i))
        aus, zug = [], []
        for j in range(n + 1):
            i = (g0 + j) % n
            w, v = ring[i][:2]
            l = luecke(i)
            if l is None:
                zug += kropf(w, vor(v))
                continue
            if l is True:
                aus.append(zug)
                zug = []
            else:
                aus.append(zug + kropf(w, vor(v), 0, l[0]) if j else [])
                zug = kropf(w, vor(v), l[1], w.L)
        return [z for z in aus if len(z) > 1]

    def umlauf(self, alt):
        """Sockel, Postamente und Gebälk laufen um den ganzen Bau, das Erdgeschossgesims steigt über den Risalittüren zum Bogen"""
        g = self.g
        ring = [(w, st(v, v, []), a, art) for w, v, a, art in self.ring]        # aus 200 m sind die Verkröpfungen kleiner als ein Bildpunkt
        K = dict(ash=0)
        eg = self.eg
        so = sum((list(w.teil(0, w.L)) for w, *_ in eg), [])
        po = sum((kropf(w, [(s, b + .34, p + .14) for s, b, p in v]) for w, v, *_ in ring), [])
        ge = sum((kropf(w, [(s, b + .16, p) for s, b, p in v]) for w, v, *_ in ring), [])
        zu = dict(closed=True, **K)
        g.sweep(M, so, [(.22, -1.2), (.22, SO - .2), (.16, SO - .06), (.0, SO), (-.3, SO)], age=alt + .3, **zu)
        for z in self.zuege('eg', lambda v: [], lambda i: (eg[i][0].L / 2 - 2.4, eg[i][0].L / 2 + 2.4) if eg[i][3] == 'g' else None, eg):
            g.sweep(M, z, [(a, GS + b) for a, b in st(EGK, EGK, [(-.02, 0), (.61, .45), (-1.05, 1.12)])], age=alt + .25, **K)
            if not lmlib.FLACH:
                g.sweep('RoofMetal', z, [(a, GS + b) for a, b in EGB], age=.45, **K)
        g.sweep(M, po, st(None, [(.10, PO - .6), (.10, PO + .25), (.0, PO + .34), (0, KA - .34), (.15, KA - .16), (.10, KA), (-.3, KA + .02)], [(.10, PO - .6), (.0, PO + .34), (.12, KA)]) or [(.10, PO - .6), (.10, PO + .25), (.0, PO + .34), (0, KA - .34), (.05, KA - .28), (.14, KA - .18), (.16, KA - .06), (.10, KA), (-.3, KA + .02)], age=alt + .15, **zu)
        g.sweep(M, ge, st(None, [(0, G1), (.06, G1 + .05), (.12, G1 + .32), (.05, G1 + .40), (.34, G1 + .52), (.42, G1 + .66), (-.2, G1 + .9)], [(0, G1), (.12, G1 + .3), (.42, G1 + .66), (-.2, G1 + .9)]) or [(0, G1), (.06, G1), (.06, G1 + .16), (.12, G1 + .18), (.12, G1 + .32), (.05, G1 + .35), (.05, G1 + .42), (.20, G1 + .46), (.34, G1 + .50), (.34, G1 + .58), (.42, G1 + .66), (.38, G1 + .70), (-.2, AT + .06)], age=alt, **zu)
        # Mauervorlagen unter und über den Pilastern
        for w, v, *_ in () if lmlib.FLACH else ring:
            for s, b, p in v:
                g.box(w, max(0, s - b / 2 - .05), min(w.L, s + b / 2 + .05), AT - .05, HG + .08, 0, p * .8, M, faces='flr', c=.03, age=alt, ash=1.0)

    # ----- Giebel
    def blech(self, w, P2, d0, d1):
        """Blechdach entlang einer Linie in der Wandebene"""
        ss = np.array([p[0] for p in P2]); yy = np.array([p[1] for p in P2])
        SS, DD = np.meshgrid(ss, [d0, d1], indexing='ij')
        nx = -np.gradient(yy, ss)
        N = np.stack([nx, np.ones_like(nx), np.zeros_like(nx)], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        V, N = w.map(SS, np.repeat(yy[:, None], 2, 1), DD, np.repeat(N[:, None], 2, 1))
        self.g.grid('RoofMetal', V, N, np.stack([SS, DD], -1), age=.4, ash=0)

    def zahnschnitt(self, w, pth, y0, y1, d0=.12, d1=.42):
        g = self.g
        if lmlib.GROB:
            return
        P = np.array(pth)
        ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        alt_, g.grp = g.grp, 'nah'
        for u in np.arange(.4, ln[-1] - .25, .42):
            x, y = np.interp(u, ln, P[:, 0]), np.interp(u, ln, P[:, 1])
            g.box(w, x - .12, x + .12, y + y0, y + y1, d0, d1, M, faces='flrb', age=.3, ash=0)
        g.grp = alt_

    def giebel(self, w, art, alt, seiten=()):
        """art 'drei': gesprengter Giebel über dem ganzen Risalit; 'bogen': Segmentbogen über den Schrägseiten"""
        g = self.g
        m = w.L / 2
        prof = [(y, d) for d, y in KRANZ[::-1]][1:]
        if art == 'drei':
            e, ye, yo = 7.35, 24.03, 27.53
            pth = [(m - e, ye), (m, yo), (m + e, ye)]
            f = lambda s: yo - (yo - ye) * np.abs(np.asarray(s, float) - m) / e
            ss = np.linspace(0, w.L, 9)
            g.sweep(M, pth, prof + [(0, -.62)], w=w, plane='v', caps=True, age=alt + .2, ash=0)
        else:
            def f(s):
                x = np.abs(np.asarray(s, float) - m)
                q = np.clip((x - 2.6) / .95, 0, 1)
                h0, h1 = 2 * q ** 3 - 3 * q ** 2 + 1, q ** 3 - 2 * q ** 2 + q
                return np.where(x <= 2.6, 23.2 + np.sqrt(np.maximum(0, 3.1 ** 2 - np.minimum(x, 2.6) ** 2)), HG + (24.888 - HG) * h0 - 1.54 * .95 * h1)
            xs = np.concatenate([np.linspace(-3.55, -2.6, st(6, 4, 2))[:-1], np.linspace(-2.6, 2.6, st(23, 15, 7)), np.linspace(2.6, 3.55, st(6, 4, 2))[1:]])
            pth = [(m + x, float(f(m + x))) for x in xs]
            ss = np.concatenate([[0], m + xs, [w.L]])
            g.sweep(M, pth, prof, w=w, plane='v', caps=False, age=alt + .2, ash=0)
        self.zahnschnitt(w, pth, .18, .34)
        # Fenster im Giebelfeld
        o = Op(m, 2.4, 22.85, 26.15, 'oval') if art == 'drei' else Op(m, 2.65, 22.87, 25.5, 'oval', n=20)
        g.fenster(w, o, .45, frame=st([(.36, 0), (.36, .12), (.28, .16), (.12, .10), (0, .06)], [(.36, 0), (.36, .12), (.28, .16), (0, .06)], None), mat=M, cols=6, rows=8 if art == 'drei' else 6, bar=.035, holz='FrameWhite', age=alt, ash=0)
        for q in (-1, 1):
            u = o.w / 6
            hh = (o.y1 - o.y0) / 2 * math.sqrt(1 - 1 / 9)
            ym = (o.y0 + o.y1) / 2
            g.box(w, m + q * u - .05, m + q * u + .05, ym - hh, ym + hh, -.42, -.28, 'FrameWhite', faces='flr', age=0, ash=0)
            v = (o.y1 - o.y0) / 6
            hb = o.w / 2 * math.sqrt(1 - 1 / 9)
            g.box(w, m - hb, m + hb, ym + q * v - .05, ym + q * v + .05, -.42, -.29, 'FrameWhite', faces='ftb', age=0, ash=0)
        if lmlib.FLACH:
            g.between(w, ss, np.full_like(ss, AT - .1), f(ss) + .05, 0, M, age=alt, ash=1.0)
            ss = np.array([o.a])
        else:
            ss = np.unique(np.concatenate([ss, o.ss()]))
        ins = (ss >= o.a - 1e-6) & (ss <= o.b + 1e-6)
        for teil in () if lmlib.FLACH else (ss[ss <= o.a + 1e-6], ss[ss >= o.b - 1e-6]):
            g.between(w, teil, np.full_like(teil, AT - .1), f(teil) + .05, 0, M, age=alt, ash=1.0)
        si = ss[ins]
        if not lmlib.FLACH:
            g.between(w, si, np.full_like(si, AT - .1), o.lo(si), 0, M, age=alt, ash=1.0)
            g.between(w, si, np.maximum(o.hi(si), 0), np.maximum(f(si) + .05, o.hi(si)), 0, M, age=alt, ash=1.0)
        if art == 'drei':
            for wf, x0 in seiten:
                s = np.linspace(0, wf.L, st(5, 5, 2))
                g.between(wf, s, np.full(len(s), HG), f(m + x0 + s) + .05, 0, M, age=alt, ash=1.0)
            # Kartusche über dem Ovalfenster, daran die geschwungenen Leisten der gesprengten Verdachung
            konsole(g, w, m, 26.2, 27.3, 1.3, .8, M, age=alt)
            g.scheibe(w, m, 26.75, [(.55, .5), (.52, .78), (.34, .92), (0, .96)], 16, M, sq=(1, 1.0), age=alt, ash=0)
            for q in (-1, 1):
                kv = [(m + q * (1.95 - 1.35 * u), 24.86 + 1.75 * u ** 1.5) for u in np.linspace(0, 1, 9)]
                g.sweep(M, kv if q > 0 else kv[::-1], [(.16, 0), (.16, .20), (.05, .24), (-.05, .12), (-.05, 0)], w=w, plane='v', caps=True, age=alt + .1, ash=0)
                # vertiefte Felder neben dem Fenster
                a, b = (m + 2.15, m + 4.35) if q > 0 else (m - 4.35, m - 2.15)
                g.sweep(M, [(a, 22.75), (b, 22.75), (b, 23.95), (a, 23.95)], [(.0, 0), (.0, .05), (-.07, .05), (-.10, 0)], w=w, plane='v', closed=True, age=alt, ash=0)
            self.blech(w, [(s, y + .96 / math.cos(math.atan((yo - ye) / e))) for s, y in pth], .84, -2.9)
            # Vase auf der Giebelspitze
            wv = Wand([w.xz(m - .55, -1.45), w.xz(m + .55, -1.45)])
            g.sweep(M, [wv.xz(0, 0), wv.xz(1.1, 0), wv.xz(1.1, -1.1), wv.xz(0, -1.1)], [(0, 27.9), (0, 29.05), (.10, 29.12), (.10, 29.3), (-.2, 29.36), (-.55, 29.38)], closed=True, age=alt + .3, ash=0)
            x, z = w.xz(m, -2.0)
            self.vase(x, 29.36, z, w.yaw(m), 2.75, M)
        else:
            self.blech(w, [(s, y + .94) for s, y in pth], .84, -.35)

    # ----- Unterbau
    def unterbau(self):
        """Das Erdgeschoss steht auf dem amtlichen Grundriss (Felder 19,87 m, Schrägseiten 25,8 m vor der Mitte), die Obergeschosse
        springen 0,5 bis 1 m zurück. Tiefen aus zwei Schrägfotos und der Befliegung, siehe Traufkanten 19,7 und 21,7 m"""
        g = self.g
        ring = self.ring = []          # Obergeschosse: (Wand, Vorlagen, Alter, Art)
        eg = self.eg = []              # Erdgeschoss, dieselbe Form ohne Vorlagen
        NW = 3             # Schrägseite mit altem Mauerwerk (Nordwestturm)
        B, RI, RA, RV, RM = 18.9, 6.85, 20.25, 4.9, 20.55     # Feld, halbe Risalitbreite, äußere und mittlere Schicht
        E, EI, ER = 19.87, 7.15, 21.0                         # Erdgeschoss: Feld, halbe Risalitbreite, Risalit
        F0, F1, F2 = (11.2, B), (12.55, 20.25), (14.4, 20.9)  # Schrägseite oben: Kehle, Ecke, Front
        G0, G1_, G2 = (11.3, E), (12.7, 21.3), (14.6, 21.9)
        sp = lambda p: (p[1], p[0])
        for k in range(4):
            R = dreh(k)
            W = lambda *p: Wand([R(q) for q in p])
            alt0 = lambda x: .62 if (k == 3 and x < -4) or (k == 2 and x > 6) else .20
            if k != 1:
                # Erdgeschoss
                eL, eR = W((-G0[0], E), (-EI, E)), W((EI, E), G0)
                eg += [(eL, [], alt0(-9), 'n'), (W((-EI, E), (-EI, ER)), [], alt0(-9), 'r'), (W((-EI, ER), (EI, ER)), [], .20, 'g'), (W((EI, ER), (EI, E)), [], alt0(9), 'r'), (eR, [], alt0(9), 'n')]
                eM = eg[-3][0]
                for w, _, a, art in eg[-5:]:
                    if art == 'r':
                        g.panel(w, 0, w.L, -1.2, GS + .1, [], mat=M, age=a, ash=1.0)
                for a, b, art in (((-F0[0], B), (-RI, B), 'n'), ((-RI, B), (-RI, RA), 'r'), ((-RI, RA), (-RV, RA), 'f'), ((-RV, RA), (-RV, RM), 'r'), ((-RV, RM), (RV, RM), 'g'),
                                  ((RV, RM), (RV, RA), 'r'), ((RV, RA), (RI, RA), 'f'), ((RI, RA), (RI, B), 'r'), ((RI, B), F0, 'n')):
                    w = W(a, b)
                    alt = alt0((a[0] + b[0]) / 2)
                    v = []
                    if art == 'n':
                        s = w.L / 2 + (-.15 if a[0] < 0 else .15)
                        we = eL if a[0] < 0 else eR
                        self.wand(w, *self.achse(w, s, 2.4, alt=alt, bl=1.95, we=we), alt=alt, we=we)
                    elif art == 'g':
                        u, o1, o2, _ = self.achse(w, w.L / 2, 2.45, tuer=True, attika=None, alt=alt, we=eM, tief=.75)
                        self.wand(w, u, o1, o2, [], alt=alt, top=AT, we=eM)
                        for s in (1.2, w.L - 1.2):
                            self.pil(w, s, alt=alt + .10)
                            v.append((s, 1.36, .26))
                        self.giebel(w, 'drei', alt, [(W((-RI, RA), (-RV, RA)), -RI), (W((RV, RA), (RI, RA)), RV)])
                        self.torbogen(eM, alt, k == 3)
                    else:
                        if lmlib.FLACH:
                            self.feld(w, (PO - .7, HG + .1), alt)
                        for y0, y1 in st(((PO - .7, G1 + .1), (AT - .1, HG + .1)), ((PO - .7, G1 + .1), (AT - .1, HG + .1)), ()):
                            g.panel(w, 0, w.L, y0, y1, [], mat=M, age=alt, ash=1.0)
                        if art == 'f':
                            s = 1.05 if a[0] < 0 else .90
                            self.pil(w, s, alt=alt + .12)
                            v = [(s, 1.36, .26)]
                    ring.append((w, v, alt, art))
            else:
                self.chor(ring)
            # Schrägseite mit Treppenturm
            alt = .72 if k == NW - 1 else .24
            unten = [W(a, b) for a, b in ((G0, G1_), (G1_, G2), (G2, sp(G2)), (sp(G2), sp(G1_)), (sp(G1_), sp(G0)))]
            for (a, b, art), we in zip(((F0, F1, 'n'), (F1, F2, 'c'), (F2, sp(F2), 'd'), (sp(F2), sp(F1), 'c'), (sp(F1), sp(F0), 'n')), unten):
                w = W(a, b)
                v = []
                eg.append((we, [], alt, art))
                if art == 'd':
                    u, o1, o2, _ = self.achse(w, w.L / 2, 2.6, tuer=True, attika=None, alt=alt, we=we)
                    self.wand(w, u, o1, o2, [], alt=alt, top=AT, we=we)
                    for s in (w.L / 2 - 3.45, w.L / 2 + 3.45):
                        self.pil(w, s, 1.5, alt=alt + .10)
                        v.append((s, 1.5, .26))
                    self.giebel(w, 'bogen', alt)
                else:
                    self.wand(w, alt=alt, we=we)
                    if art == 'c':
                        self.pil(w, w.L / 2, 1.2, .22, alt=alt + .1)
                        v = [(w.L / 2, 1.2, .22)]
                ring.append((w, v, alt, art))
        self.umlauf(.28)
        self.hauptgesims()
        g.kol([p for w, *_ in eg for p in w.teil(0, w.L)[:-1]], -1.5, 6.5)
        g.kol([p for w, *_ in ring for p in w.teil(0, w.L)[:-1]], 6.0, ATO)

    def ziffern(self, w, m, y):
        """römische Ziffern, Minutenstriche und Zeiger auf dem weißen Zifferblatt, die Zeiger stehen auf zehn nach zehn"""
        S, Y, F = [], [], []

        def strich(p, q, b0, b1):
            p, q = np.array(p, float), np.array(q, float)
            n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
            i = len(S)
            for v in (p + n * b0, p - n * b0, q - n * b1, q + n * b1):
                S.append(m + v[0] * .84)
                Y.append(y + v[1])
            F.extend([(i, i + 1, i + 2), (i, i + 2, i + 3)])

        for h, z in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
            a = math.pi / 2 - h * math.pi / 6
            aus, quer = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])
            P = lambda u, v: aus * (.64 + .21 * v) + quer * u
            br = {'I': .058, 'V': .12, 'X': .12}
            u = -sum(br[c] for c in z) / 2
            for c in z:
                e, r1 = br[c], u + br[c]
                if c == 'I':
                    strich(P(u + e / 2, 0), P(u + e / 2, 1), .014, .014)
                elif c == 'V':
                    strich(P(u + e / 2, 0), P(u + .02, 1), .014, .016)
                    strich(P(u + e / 2, 0), P(r1 - .02, 1), .008, .009)
                else:
                    strich(P(r1 - .02, 0), P(u + .02, 1), .016, .016)
                    strich(P(u + .02, 0), P(r1 - .02, 1), .009, .009)
                u = r1
        zahlen = len(F)
        for k in range(60):
            a = k * math.pi / 30
            d = np.array([math.cos(a), math.sin(a)])
            strich(d * (.88 if k % 5 else .87), d * .93, .006 if k % 5 else .013, .006 if k % 5 else .013)
        minuten = len(F)
        for a, l, b in ((math.radians(145), .46, .040), (math.radians(30), .74, .028)):
            d = np.array([math.cos(a), math.sin(a)])
            strich(d * -.14, d * l * .72, b * .7, b)
            strich(d * l * .70, d * l, b * 1.7, .004)
        V, N = w.map(np.array(S), np.array(Y), np.full(len(S), .075), np.repeat([[0, 0, 1.0]], len(S), 0))
        g = self.g
        g.add('Eisen', V, N, np.zeros((len(S), 2)), F[:zahlen] + F[minuten:], age=0, ash=0)
        alt, g.grp = g.grp, 'nah'           # die Minutenstriche sind aus der Ferne ohnehin nicht zu sehen
        g.add('Eisen', V, N, np.zeros((len(S), 2)), F[zahlen:minuten], age=0, ash=0)
        g.grp = alt

    def torbogen(self, w, alt, hoch):
        """das Erdgeschossgesims steigt über der Tür zu einem flachen Bogen an, am Westportal steht darauf eine Vase"""
        g = self.g
        m = w.L / 2
        h = .98
        f = lambda s: GS + h * (.5 + .5 * np.cos(math.pi * np.clip((np.asarray(s, float) - m) / 2.15, -1, 1)))
        ss = np.linspace(m - 2.4, m + 2.4, st(25, 15, 7))
        g.sweep(M, [(s, float(f(s))) for s in ss], [(y, d) for d, y in EGK[::-1]][1:], w=w, plane='v', age=alt + .25, ash=0)
        g.between(w, ss, np.full(len(ss), GS), f(ss) + .05, .02, M, age=alt, ash=0)
        self.blech(w, [(s, float(f(s)) + .46) for s in ss], .59, -1.05)
        if hoch:
            x, z = w.xz(m, .30)
            g.lathe(M, (x, z), [(.40, GS + h + .30), (.40, GS + h + .85), (.46, GS + h + .9), (.3, GS + h + .98)], 12, age=.4, ash=0)
            self.vase(x, GS + h + .96, z, w.yaw(m), 2.4, M)

    def hauptgesims(self):
        """Platte und Zahnschnitt laufen durch, Sima und Blechdach enden an den Risaliten"""
        g = self.g
        ring = self.ring
        vor = lambda v: st([(s, b + .1, p * .8) for s, b, p in v], [(s, b + .1, p * .8) for s, b, p in v], [])
        risalit = [r[3] in 'fg' or (r[3] == 'r') for r in ring]
        spalt = lambda i, h: (ring[i][0].L / 2 - h, ring[i][0].L / 2 + h)
        def gap(i):
            return spalt(i, 1.95) if ring[i][3] == 'g' else spalt(i, 3.55) if ring[i][3] == 'd' else None
        for z in self.zuege('haupt', vor, gap):
            g.sweep(M, z, [(a, HG + b) for a, b in st(PLATTE, [(.0, 0), (.16, .20), (.26, .38), (.66, .43), (.70, .64), (-.3, .70)], [(.0, 0), (.66, .5), (.74, .70)])], caps=True, age=.40, ash=0)
            q = _clean(z, False)
            alt_, g.grp = g.grp, 'nah'
            for a, b in zip(q[:-1], q[1:]):
                l = math.hypot(*(b - a))
                if l < .5:
                    continue
                w = Wand([a, b])
                m = max(1, int(l / .42))
                for i in range(m):
                    s = l * (i + .5) / m
                    g.box(w, s - .12, s + .12, HG + .18, HG + .34, .12, .42, M, faces='flrb', age=.35, ash=0)
            g.grp = alt_
        for z in self.zuege('sima', vor, lambda i: True if risalit[i] else (spalt(i, 3.55) if ring[i][3] == 'd' else None)):
            g.sweep(M, z, [(a, HG + b) for a, b in KRANZ[8:-1]], age=.42, ash=0)
            g.sweep('RoofMetal', z, [(.90, HG + .88), (.86, HG + .96), (-.62, HG + 2.15), (-.80, HG + 2.24)], age=.4, ash=0)

    def chor(self, ring):
        g = self.g
        c, r, re = (21.47, -.2), 7.15, 7.95        # Halbmesser oben und im Erdgeschoss
        ap = lambda a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
        ae = lambda a: (c[0] + re * math.cos(math.radians(a)), c[1] + re * math.sin(math.radians(a)))
        a1 = math.degrees(math.acos((18.9 - c[0]) / r))
        a2 = math.degrees(math.acos((19.87 - c[0]) / re))
        for a, b, a_, b_ in (((18.9, 11.2), ap(a1), (19.87, 11.3), ae(a2)), (ap(-a1), (18.9, -11.2), ae(-a2), (19.87, -11.3))):
            w, we = Wand([a, b]), Wand([a_, b_])
            e = (w, [], .30, 'n')
            self.wand(w, *self.achse(w, w.L / 2, 1.5, alt=.30, bl=1.3, we=we), alt=.30, we=we)
            if a[1] > 0:
                f1 = (we, [], .30, 'n')
            else:
                f4 = (we, [], .30, 'n')
            if a[1] > 0:
                e1 = e
            else:
                e4 = e
        nc = st(56, 40, 12)
        wa = Wand([ap(a1 - 2 * a1 * i / nc) for i in range(nc + 1)], True, .8)
        wu = Wand([ae(a2 - 2 * a2 * i / nc) for i in range(nc + 1)], True, .8)
        self.eg += [f1, (wu, [], .8, 'n'), f4]
        alt = .86
        ops, v = ([], [], [], []), []
        for a in (0, 52, -52):
            s = (a1 - a) / (2 * a1) * wa.L
            for L, o in zip(ops, self.achse(wa, s, 2.45, attika=None, alt=.45 if a == 0 else .62, we=wu)):
                L += o
        for a in (84, 71.5, 32.5, 20, -20, -32.5, -71.5, -84):
            s = (a1 - a) / (2 * a1) * wa.L
            self.pil(wa, s, 1.25, .28, alt=.92)
            v.append((s, 1.25, .28))
        self.wand(wa, *ops, alt=alt, we=wu)
        ring += [e1, (wa, v, .8, 'n'), e4]
        # gerundete Attika über dem Chor
        P = [ap(107 - 214 * i / nc) for i in range(nc + 1)]
        g.sweep(M, P, [(0, HG + .9), (-.06, 26.4), (-.20, 27.0), (-.38, 27.75), (-.30, 27.82), (-.30, 27.98), (-.45, 28.05)], age=.85, ash=0)
        g.sweep('RoofMetal', P, [(-.32, 28.0), (-.34, 28.12), (-.55, 28.18), (-.95, 28.12)], age=.3, ash=0)
        # Steindach des Chors: gekehltes Zelt, oben der First zur Kuppel
        Z = weich([(6.55, 27.95), (6.05, 28.45), (5.45, 29.1), (4.6, 29.95), (3.6, 30.95), (2.7, 32.2), (1.85, 33.7), (1.2, 35.3), (.78, 36.8), (.52, 38.2)], 3)
        g.lathe(M, (21.2, 0), Z, 72, a0=-125, a1=125, age=.52, ash=1.0)
        g.lathe('RoofMetal', (21.2, 0), [(.56, 38.1), (.60, 38.3), (.42, 38.55), (0, 38.62)], 14, age=.3, ash=0)
        self.vase(21.2, 38.6, 0, math.pi / 2, 2.1, M)
        for q in (-1, 1):
            g.dach('RoofMetal', [(19.1, 27.3, q * 6.5), (19.1, 27.3, q * 8.6), (20.6, 27.2, q * 8.0), (20.6, 27.2, q * 6.5)], age=.35, ash=0)
            E = [(18.9, q * 8.62), (20.75, q * 7.95)]          # Wandstück unter dem Blech, von unten zwischen Chor und Eckturm zu sehen
            wl = Wand(E if q > 0 else E[::-1])
            g.rect(wl, 0, wl.L, HG + .85, 27.24, 0, M, age=.55, ash=1.0)
        # großes Dachhaus zwischen Zelt und Kuppel
        for q in (-1, 1):
            E = [(12.6, q * 3.35), (18.7, q * 3.35), (20.4, q * 1.75)]
            for a, b in zip(E[:-1], E[1:]):
                wl = Wand([a, b] if q > 0 else [b, a])
                ops = []
                if a[0] > 18:
                    o = Op(wl.L / 2, .75, 32.9, 34.0)
                    g.fenster(wl, o, .3, frame=[(.12, 0), (.12, .05), (0, .03)], mat=M, cols=2, rows=3, bar=.04, holz='FrameWhite', age=.4, ash=0)
                    ops = [o]
                g.panel(wl, 0, wl.L, 29.4, 34.75, ops, mat=M, age=.40, ash=1.0)
            g.sweep(M, E if q > 0 else E[::-1], [(0, 34.5), (.10, 34.55), (.22, 34.7), (.24, 34.85), (0, 34.92)], age=.45, ash=0)
            F0, F1 = (12.6, 38.45, 0), (21.0, 38.45, 0)
            e = [(12.6, 34.88, q * 3.6), (18.8, 34.88, q * 3.6), (20.6, 34.88, q * 1.9)]
            g.dach(M, [e[0], e[1], F1, F0], age=.55, ash=1.0)
            g.dach(M, [e[1], e[2], F1], age=.55, ash=1.0)
        g.tube('RoofMetal', [(12.7, 38.42, 0), (21.2, 38.42, 0)], .34, 10, age=.3, ash=0)
        # vorn eine Gaube mit halbrundem Blechdach
        hw = 1.32
        w = stirn(0, 27.7, hw)
        o = Op(hw, 1.7, 29.3, 31.15, 'arch')
        g.fenster(w, o, .35, frame=[(.2, 0), (.2, .08), (.06, .1), (0, .04)], mat=M, cols=4, rows=5, bar=.04, holz='FrameWhite', age=.4, ash=0)
        nt = st(15, 11, 7)
        th = np.linspace(math.pi, 0, nt)
        ss = hw + hw * np.cos(th)
        ob = 31.3 + 1.25 * np.sin(th)
        self.bogenwand(w, o, 27.6, ss, ob, mat=M, age=.4, ash=0)
        g.sweep(M, [w.xz(0, -6.0), w.xz(0, 0)], [(0, 27.6), (0, 31.35)], age=.4, ash=0)
        g.sweep(M, [w.xz(2 * hw, 0), w.xz(2 * hw, -6.0)], [(0, 27.6), (0, 31.35)], age=.4, ash=0)
        g.sweep(M, [(hw + (hw + .02) * math.cos(a), 31.3 + 1.27 * math.sin(a)) for a in th], [(.18, -.1), (.18, .16), (.05, .20), (0, .06), (0, -.05)], w=w, plane='v', caps=True, age=.4, ash=0)
        SS, DD = np.meshgrid(hw + (hw + .16) * np.cos(th), [.12, -6.0], indexing='ij')
        N = np.stack([np.cos(th), np.sin(th), np.zeros(nt)], 1)
        V, N = w.map(SS, np.repeat((31.3 + 1.43 * np.sin(th))[:, None], 2, 1), DD, np.repeat(N[:, None], 2, 1))
        g.grid('RoofMetal', V, N, np.stack([DD, SS], -1), age=.25, ash=0)

    # ----- Attika mit Nischenfries und Anlauf der Steinernen Glocke
    def attika(self):
        g = self.g
        for k in range(4):
            R = dreh(k)
            for q in (-1, 1):
                # Blech in der Kehle zwischen Attika und Turmsockel
                g.dach('RoofMetal', [(p[0], HG + 2.12, p[1]) for p in (R((q * 10.6, 18.3)), R((q * 11.5, 18.9)), R((q * 12.7, 20.1)), R((q * 13.8, 19.8)), R((q * 12.4, 18.2)))], age=.4, ash=0)
                E = [(q * 10.55, 18.27), (q * 11.5, 18.9), (q * 12.7, 20.1), (q * 13.85, 19.78)]
                g.sweep(M, [R(p) for p in (E if q > 0 else E[::-1])], [(0, HG + .85), (0, HG + 2.13)], age=.45, ash=0)
            alt = .30
            for a, b in ([(-11.9, 11.9)] if k != 1 else [(-11.9, -6.6), (6.6, 11.9)]):
                w = Wand([R((a, ATK)), R((b, ATK))])
                ops = [Op(x - a, .30, 26.66, 27.36, 'arch', n=6) for q in (-1, 1) for x in q * (6.55 + .53 * np.arange(10)) if a + .2 < x < b - .2 and (k != 1 or abs(x) > 7.4)] if not lmlib.FLACH else []
                g.panel(w, 0, w.L, 25.7, 27.85, ops, mat=M, age=alt, ash=0)
                for o in ops:
                    g.sweep(M, o.contour(), [(0, 0), (0, -.12)], w=w, plane='v', age=alt + .15, ash=0)
                if ops:
                    for q in (-1, 1):
                        z = [o.c for o in ops if (o.c + a) * q > 0]
                        if z:
                            g.rect(w, min(z) - .3, max(z) + .3, 26.6, 27.6, -.12, M, age=alt + .2, ash=0)
                g.sweep(M, [w.xz(0), w.xz(w.L)], [(0, 27.75), (.05, 27.8), (.05, 27.92), (.34, 28.0), (.34, 28.22), (.40, 28.28), (.46, 28.46), (.42, 28.52), (-.3, 28.6)], age=alt + .1, ash=0)
                self.zahnschnitt(w, [(0, 27.8), (w.L, 27.8)], .02, .15, .04, .26)
                g.sweep('RoofMetal', [w.xz(0), w.xz(w.L)], [(.02, 28.54), (.0, 28.66), (-.25, 28.76), (-.55, 28.74)], age=.25, ash=0)
        # Anlauf: unten folgt er der Attika, oben dem runden Tambour
        A = np.array(weich([(20.56, 28.62), (19.5, 29.35), (18.2, 30.0), (16.9, 30.68), (15.7, 31.45), (14.75, 32.3), (14.0, 33.2), (13.4, 34.2), (12.95, 35.2), (12.66, 36.1), (12.53, 36.9)], 2))
        A = auswahl(A, st(99, 9, 5))
        r0, r1 = A[-1, 0], A[0, 0]
        n = st(192, 72, 32)
        th = np.linspace(0, 2 * math.pi, n + 1)
        rf = np.minimum(ATK - .3, 99) / np.maximum(np.abs(np.cos(th)), np.abs(np.sin(th)))
        rf = np.minimum(rf, 22.5)
        u = (A[:, 0] - r0) / (r1 - r0)
        RR = r0 + u[None] * (rf[:, None] - r0)
        V = np.stack([RR * np.cos(th)[:, None], np.repeat(A[None, :, 1], n + 1, 0), RR * np.sin(th)[:, None]], -1)
        dt = np.gradient(V, axis=0)
        dt[0] = dt[-1] = V[1] - V[-2]
        N = np.cross(dt, np.gradient(V, axis=1))
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
        N *= np.sign(N[..., 1:2])
        lauf = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
        g.grid(M, V, N, np.stack([np.repeat(th[:, None] * 14, len(A), 1), np.repeat(lauf[None], n + 1, 0)], -1), age=.42, ash=1.0)
        # Fallrohre vom Kuppelgesims zur Attika, daneben die Kanten der Kuppelrippen
        def linie(w, d):
            j = np.interp(math.radians(w % 360), th, np.arange(n + 1))
            i = int(j) % n
            q = V[i] + (V[i + 1] - V[i]) * (j - int(j)) + N[i] * d
            return [tuple(p) for p in q[1:]]
        for k in range(4):
            for q in (-1, 1):
                L = linie(90 * k + q * 30.5, .05)
                z = L[-1]
                f = 13.0 / math.hypot(z[0], z[2])
                g.tube('RoofMetal', L + [(z[0], 38.2, z[2]), (z[0] * f, 38.75, z[2] * f)], .055, 5, age=.5, ash=0)
                if not lmlib.GROB:
                    g.tube(M, linie(90 * k + q * 23.8, .02), .05, 4, age=.8, ash=0)
        g.lathe(M, (0, 0), [(12.53, 36.8), (12.53, 38.65)], st(112, 72, 32), age=.14, ash=1.0)

    def bogenfries(self, r, y0, y1, n, b, h, tief=.13, alt=.12, streben=0):
        """Ring mit flachen Rundbogennischen"""
        g = self.g
        w = Wand(bogen(0, 0, r, 90, -270, 144), True, .9)
        ops = []
        for i in range(n):
            if streben and i % streben == 0:
                continue
            s = w.L * (i + .5) / n
            ops.append(Op(s, b, y0 + (y1 - y0 - h) * .5, y0 + (y1 - y0 - h) * .5 + h - b / 2, 'arch', n=6))
        g.panel(w, 0, w.L, y0, y1, ops, mat=M, age=alt, ash=0)
        for o in ops:
            g.sweep(M, o.contour(), [(0, 0), (0, -tief)], w=w, plane='v', age=alt + .15, ash=0)
        g.lathe(M, (0, 0), [(r - tief, y0), (r - tief, y1)], 96, age=alt + .1, ash=0)

    def kuppel(self):
        g = self.g
        K = dict(ash=0)
        # hängender Bogenfries unter dem Kuppelgesims
        w = Wand(bogen(0, 0, 12.66, 90, -270, st(176, 176, 32)), True, .9)
        nb = 88
        ops = [Op(w.L * (i + .5) / nb, .60, 36.92, 37.22, 'arch', n=st(6, 4, 4)) for i in range(nb)] if not lmlib.FLACH else []
        g.panel(w, 0, w.L, 36.92, 37.85, ops, mat=M, age=.15, ash=0)
        for o in ops:
            if not lmlib.GROB:
                g.sweep(M, o.contour(), [(0, 0), (0, -.13)], w=w, plane='v', age=.3, ash=0)
        if not lmlib.FLACH:
            g.lathe(M, (0, 0), [(12.53, 37.84), (12.66, 37.85), (12.72, 37.9), (12.72, 38.0), (12.54, 38.05)], 112, age=.25, **K)
        g.lathe(M, (0, 0), [(12.53, 38.5), (12.66, 38.55), (12.66, 38.7), (12.86, 38.78), (12.93, 38.92), (13.36, 38.98), (13.36, 39.2), (13.46, 39.28), (13.54, 39.44), (13.48, 39.5)], 112, age=.30, **K)
        g.lathe('RoofMetal', (0, 0), [(13.56, 39.44), (13.54, 39.54), (12.83, 40.1), (12.62, 40.36)], 112, age=.22, **K)
        g.lathe(M, (0, 0), [(12.72, 40.2), (12.72, 40.62), (12.80, 40.68), (12.80, 40.85), (12.60, 40.95), (12.60, 41.2)], 112, age=.25, **K)
        # Fries aus stehenden Ovalen, an den Rippen unterbrochen
        w = Wand(bogen(0, 0, 12.60, 90, -270, st(176, 176, 32)), True, .9)
        ops = []
        for k in range(4):
            ops += [Op(((k * 90 + 4.42 * i) % 360) / 360 * w.L, .62, 41.42, 43.02, 'oval', n=st(12, 8, 6)) for i in range(-4, 5)]
            ops += [Op((45 + k * 90 + 4.6 * i) / 360 * w.L, .62, 41.42, 43.02, 'oval', n=st(12, 8, 6)) for i in range(-3, 4)]
        ops = [o for o in ops if o.a > .05 and o.b < w.L - .05] if not lmlib.FLACH else []
        g.panel(w, 0, w.L, 41.15, 43.3, ops, mat=M, age=.12, ash=0)
        for o in ops:
            g.sweep(M, o.contour(), st([(.10, 0), (.07, .04), (0, .03), (0, -.13)], [(.08, .03), (0, -.13)], []), w=w, plane='v', closed=True, age=.25, ash=0)
        o = Op(1, .62, 41.42, 43.02, 'oval', n=12)          # das Oval auf der Naht des Rings
        v = Wand([w.xz(w.L - 1), w.xz(1)])
        g.scheibe(v, v.L / 2, 42.22, [(.36, .0), (.34, .06), (.30, .05), (.28, .01)], 14, M, sq=(1, 2.55), age=.25, ash=0)
        if not lmlib.FLACH:
            g.lathe(M, (0, 0), [(12.47, 41.2), (12.47, 43.25)], 112, age=.24, ash=0)
        g.lathe(M, (0, 0), [(12.60, 43.28), (12.68, 43.33), (12.68, 43.5), (12.82, 43.58), (12.90, 43.74), (12.86, 43.82), (12.52, 43.98), (12.50, 44.05)], 112, age=.26, **K)
        # Glocke
        self.glocke = [(12.50, 44.0), (12.48, 45.3), (12.38, 46.8), (12.21, 48.4), (11.96, 50.0), (11.74, 51.6), (11.27, 53.2), (10.66, 54.8), (9.90, 56.4), (9.02, 57.9), (8.10, 59.15), (7.25, 60.1)]
        pr = weich(self.glocke, 3)
        self.schale(pr, ((44.35, 47.9), (55.05, 57.2)))
        # acht flache Rippen zwischen den Fensterbahnen
        A = auswahl(pr, st(99, 14, 6))
        tg = np.gradient(A, axis=0)
        nn = np.stack([tg[:, 1], -tg[:, 0]], 1) / np.hypot(*tg.T)[:, None]
        B = A + nn * .13
        lauf = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
        for k in range(4):
            for q in (-1, 1):
                w0 = math.radians(90 * k + q * 24.1)
                hb = math.radians(3.75)
                nw = st(4, 3, 2)
                ww = np.linspace(w0 - hb, w0 + hb, nw)
                V = np.stack([np.outer(np.cos(ww), B[:, 0]), np.repeat(B[None, :, 1], nw, 0), np.outer(np.sin(ww), B[:, 0])], -1)
                N = np.stack([np.outer(np.cos(ww), nn[:, 0]), np.repeat(nn[None, :, 1], nw, 0), np.outer(np.sin(ww), nn[:, 0])], -1)
                g.grid(M, V, N, np.stack([np.repeat(ww[:, None] * 12.48, len(A), 1), np.repeat(lauf[None], nw, 0)], -1), age=.16, ash=1.0)
                for e in () if lmlib.FLACH else (-1, 1):
                    a = w0 + e * hb
                    V = np.stack([np.stack([X[:, 0] * math.cos(a), X[:, 1], X[:, 0] * math.sin(a)], -1) for X in (A - nn * .02, B)])
                    N = np.broadcast_to(np.array([-math.sin(a) * e, 0, math.cos(a) * e]), V.shape)
                    g.grid(M, V, N, np.stack([np.repeat(np.array([[0], [.15]]), len(A), 1), np.repeat(lauf[None], 2, 0)], -1), age=.35, ash=0)
                # Ableitung auf der einen Kante
                a = w0 + q * hb
                if not lmlib.GROB:
                    g.tube('RoofMetal', [(x * math.cos(a), y, x * math.sin(a)) for x, y in (B + nn * .03)[::3]], .04, 4, age=.7, ash=0)
        R = lambda y: float(np.interp(y, [q[1] for q in pr], [q[0] for q in pr]))
        for i in range(8):
            a = 45.0 * i
            self.gaube(a, R(44.1) + .22, 1.32, 43.9, 1.62, 44.65, 47.95, 'drei', R)
            self.gaube(a, R(54.7) - .07, 1.04, 54.68, 1.40, 55.2, 56.98, 'bogen', R)

    def schale(self, pr, luken):
        """Kuppelhaut mit Aussparungen hinter den acht Gaubenachsen. Ohne sie wölbt sich die Schale durch die Fenster"""
        g = self.g
        pr = np.array(pr, float)
        yy = np.array(sorted(set(pr[:, 1].round(4)) | {y for l in luken for y in l}))
        yy = yy[np.concatenate([[True], np.diff(yy) > .05])] if not lmlib.GROB else np.array(sorted({pr[0, 1], pr[-1, 1], 50.0, 52.5} | st({58.6}, {58.6}, set()) | {y for l in luken for y in l}))
        A = np.stack([np.interp(yy, pr[:, 1], pr[:, 0]), yy], 1)
        tg = np.gradient(A, axis=0)
        nn = np.stack([tg[:, 1], -tg[:, 0]], 1) / np.hypot(*tg.T)[:, None]
        lauf = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))])
        h = 5.625                                       # halbe Breite der Aussparung in Grad, schmaler als die Gauben
        n = st(12, 4, 2)
        mitten = (A[:-1, 1] + A[1:, 1]) / 2
        offen = np.array([any(l[0] < y < l[1] for l in luken) for y in mitten])
        i = 0
        while i < len(offen):
            j = i
            while j < len(offen) and offen[j] == offen[i]:
                j += 1
            s = slice(i, j + 1)
            for k in range(8):
                ww = np.linspace(h, 45 - h, n + 1)
                if not offen[i]:
                    ww = np.concatenate([[0], ww, [45]])
                ww = np.radians(ww + 45 * k)
                V = np.stack([np.outer(np.cos(ww), A[s, 0]), np.repeat(A[None, s, 1], len(ww), 0), np.outer(np.sin(ww), A[s, 0])], -1)
                N = np.stack([np.outer(np.cos(ww), nn[s, 0]), np.repeat(nn[None, s, 1], len(ww), 0), np.outer(np.sin(ww), nn[s, 0])], -1)
                g.grid(M, V, N, np.stack([np.repeat(ww[:, None] * 12.5, j + 1 - i, 1), np.repeat(lauf[None, s], len(ww), 0)], -1), age=.13, ash=1.0)
            i = j

    def gaube(self, a, r, hw, yb, b, y0, y1, art, R):
        g = self.g
        w = stirn(a, r, hw)
        ue = .30 if art == 'drei' else .20              # Dachüberstand nach vorn
        K = dict(mat=M, age=.16, ash=0)
        o = Op(hw, b, y0, y1, 'arch', n=st(None, 6, 4)) if art == 'drei' else Op(hw, b, y0, y1, 'oval', n=st(None, 8, 6))
        top = o.top + (.18 if art == 'drei' else .02)
        g.fenster(w, o, .35, frame=st([(.14, 0), (.14, .07), (.05, .09), (0, .03)], [(.14, 0), (.14, .07), (0, .03)], None), cols=6 if art == 'drei' else 4, rows=8 if art == 'drei' else 4, bar=.03, holz='FrameWhite', **K)
        sp = dict(faces='flrtb', age=0, ash=0)
        ym = (y0 + o.top) / 2
        g.box(w, hw - .055, hw + .055, y0 + .02, o.top - .03, -.32, -.20, 'FrameWhite', **sp)
        for y in (np.linspace(y0, y1, 4)[1:] if art == 'drei' else [ym]):
            g.box(w, hw - b / 2, hw + b / 2, y - .05, y + .05, -.32, -.21, 'FrameWhite', **sp)
        g.panel(w, 0, 2 * hw, yb, top, [o], **K)
        tief = r - R(min(top + 1.6, 60.0)) + .3
        for zug in ([w.xz(0, -tief), w.xz(0, 0)], [w.xz(2 * hw, 0), w.xz(2 * hw, -tief)]):
            g.sweep(M, zug, [(0, yb), (0, top)], age=.2, ash=0)
        if not lmlib.FLACH:
            g.box(w, -.06, 2 * hw + .06, yb - .06, yb + (.22 if art == 'drei' else .34), -.6, .12, M, age=.3, ash=0)
        e = hw + (.34 if art == 'drei' else .14)
        if art == 'drei':
            pth = [(hw - e, top - .28), (hw, top + .62), (hw + e, top - .28)]
            konsole(g, w, hw, o.top + .02, o.top + .42, .34, .26, M, age=.3)
        else:
            pth = [(hw + e * math.cos(t), top - .72 + .98 * math.sin(t)) for t in np.linspace(math.pi, 0, st(13, 9, 5))]
        g.sweep(M, pth, [(.24, -.02), (.24, ue - .02), (.15, ue), (.08, ue * .55), (0, ue * .4), (0, -.05)], w=w, plane='v', caps=True, age=.3, ash=0)
        ss = np.array([p[0] for p in pth]); yy = np.array([p[1] for p in pth])
        g.between(w, ss, np.minimum(np.full_like(ss, top - .3), yy), yy + .03, .02, M, age=.2, ash=0)
        SS, DD = np.meshgrid(ss, [ue - .01, -tief], indexing='ij')
        nx = -np.gradient(yy, ss)
        N = np.stack([nx, np.ones_like(nx), np.zeros_like(nx)], 1)
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        V, N = w.map(SS, np.repeat(yy[:, None] + .255, 2, 1), DD, np.repeat(N[:, None], 2, 1))
        g.grid('RoofMetal', V, N, np.stack([DD, SS], -1), age=.3, ash=0)
        if lmlib.FLACH:
            return
        x, z = w.xz(hw, -.30 if art == 'drei' else -.15)
        yk = float(yy.max()) + .22
        k = 1.25 if art == 'drei' else .85
        g.lathe(M, (x, z), [(.17 * k, yk), (.17 * k, yk + .18 * k), (.09 * k, yk + .24 * k), (.10 * k, yk + .32 * k), (.21 * k, yk + .52 * k), (.19 * k, yk + .70 * k), (.06 * k, yk + .86 * k), (0, yk + .92 * k)], 9, age=.4, ash=0)

    def dachhaus(self):
        """große Fensterhäuser im Anlauf über den drei Risaliten: vorn schmal, zur Glocke hin breiter"""
        g = self.g
        for a in (90, 180, 270):
            hw = 1.85
            w = stirn(a, 17.6, hw)
            o = Op(hw, 2.55, 30.65, 33.25, 'arch', n=st(None, None, 6))
            K = dict(mat=M, age=.18, ash=0)
            g.fenster(w, o, .4, frame=st([(.3, 0), (.3, .12), (.12, .14), (.04, .05), (0, .02)], [(.3, 0), (.3, .12), (.12, .14), (0, .02)], None), cols=6, rows=8, bar=.035, holz='FrameWhite', **K)
            self.sprossen(w, o, [31.95, 33.25])
            g.panel(w, 0, 2 * hw, 29.4, 34.62, [o], mat=M, age=.16, ash=1.0)
            g.box(w, hw - 1.75, hw + 1.75, 30.2, 30.42, -.1, .22, M, age=.3, ash=0)
            tb, au = 5.2, 1.5                 # Tiefe bis zur Glocke, seitliches Ausweichen
            sl = [w.xz(-au, -tb), w.xz(0, 0)]
            sr = [w.xz(2 * hw, 0), w.xz(2 * hw + au, -tb)]
            for z in (sl, sr):
                g.sweep(M, z, [(0, 29.3), (0, 34.55), (.06, 34.6), (.20, 34.72), (.24, 34.9), (.1, 34.95)], age=.18, ash=0)
            pth = [(-.32, 34.42), (hw, 35.42), (2 * hw + .32, 34.42)]
            g.sweep(M, pth, [(.40, -.1), (.40, .36), (.28, .40), (.12, .24), (0, .18), (0, -.1)], w=w, plane='v', caps=True, age=.3, ash=0)
            ss = np.array([p[0] for p in pth]); yy = np.array([p[1] for p in pth])
            g.between(w, ss, np.minimum(np.full(3, 34.6), yy), yy + .02, .02, M, age=.2, ash=0)
            konsole(g, w, hw, o.top + .02, o.top + .75, .5, .34, M, age=.3)
            P = lambda s, d, y: (w.xz(s, d)[0], y, w.xz(s, d)[1])
            f0, f1, f2 = P(hw, .34, 35.86), P(hw, -2.3, 36.85), P(hw, -tb, 36.85)
            for q in (0, 1):
                e0, e1 = (P(-.36, .34, 34.86), P(-au - .3, -tb, 34.98)) if q == 0 else (P(2 * hw + .36, .34, 34.86), P(2 * hw + au + .3, -tb, 34.98))
                g.dach('RoofMetal', [e0, f0, f1], age=.35, ash=0)
                g.dach('RoofMetal', [e0, f1, e1], age=.35, ash=0)
                g.dach('RoofMetal', [f1, f2, e1], age=.35, ash=0)
            x, z = w.xz(hw, -.45)
            g.lathe(M, (x, z), [(.34, 35.8), (.34, 36.45), (.42, 36.5), (.42, 36.62), (.2, 36.7)], 4, a0=45, a1=405, age=.3, ash=0)
            self.vase(x, 36.66, z, w.yaw(hw), 1.5, M)

    # ----- Treppentürme
    def turm_fern(self, k, alt, uhr, unten):
        """derselbe Turm ab 200 m: Umriss, Schallöffnung, Uhr und geschweiftes Gesims, alles andere ist kleiner als ein Bildpunkt"""
        g = self.g
        cx, cz = dreh(k)((14.45, 14.45))
        q2 = math.sqrt(2)
        Q = lambda h: [(cx - h * q2, cz), (cx, cz + h * q2), (cx + h * q2, cz), (cx, cz - h * q2)]
        S4 = lambda h: [Wand([Q(h)[i], Q(h)[(i + 1) % 4]]) for i in range(4)]
        g.sweep(M, Q(4.55), [(.35, 25.0), (.40, 27.2), (.05, 28.4), (-.6, 28.44)], closed=True, age=unten + .12, ash=1.0)
        g.sweep(M, Q(2.1), [(2.2, 28.42), (.95, 29.9), (.18, 32.5), (0, 34.2)], closed=True, age=alt, ash=1.0)
        g.sweep(M, Q(2.1), [(0, 34.1), (0, 38.0)], closed=True, age=alt, ash=1.0)
        for w in S4(4.55):
            m = w.L / 2
            if math.hypot(*w.xz(m)) > 17:
                g.rect(w, m - 2.1, m + 2.1, 28.4, 29.4, 0, M, age=alt, ash=0)
        for i, w in enumerate(S4(2.1)):
            m = w.L / 2
            if math.hypot(*w.xz(m)) > 17:       # die vierte Seite steckt im Anlauf der Kuppel
                wv = Wand([w.xz(m - 1.5, 1.15), w.xz(m + 1.5, 1.15)])
                t = np.linspace(math.pi, 0, 5)
                ss, yy = 1.5 + 1.6 * np.cos(t), 32.6 + 1.4 * np.sin(t)
                g.between(wv, ss, np.full(5, 28.4), yy, 0, M, age=alt, ash=0)
                ov = Op(1.5, 1.84, 29.15, 32.2, 'arch', n=4)
                g.between(wv, ov.ss(), ov.lo(ov.ss()), ov.hi(ov.ss()), .05, 'Wood', age=0, ash=0)
                for p, q in (((0, -2.6), (0, 0)), ((3.0, 0), (3.0, -2.6))):
                    g.sweep(M, [wv.xz(*p), wv.xz(*q)], [(0, 28.4), (0, 32.75)], age=alt, ash=0)
                SS, DD = np.meshgrid(ss, [.2, -2.3], indexing='ij')
                N = np.stack([np.cos(t), np.sin(t), np.zeros(5)], 1)
                V, N = wv.map(SS, np.repeat(yy[:, None], 2, 1), DD, np.repeat(N[:, None], 2, 1))
                g.grid('RoofMetal', V, N, np.stack([DD, SS], -1), age=.25, ash=0)
            g.scheibe(w, m, 36.3, [(.98, .06), (0, .061)], 8, 'FrameWhite' if uhr else 'Glass', sq=(1, 1.18), age=0, ash=0)
            e = .34
            f = lambda a: 37.95 + 1.6 * (.5 + .5 * np.cos(math.pi * np.minimum(1, np.abs(a) * 1.12))) ** 1.15
            a = np.array([-1, -.5, 0, .5, 1])
            sx, yy = m + a * (m + e), f(a)
            g.between(w, m + a * m, np.full(5, 37.9), yy + .02, 0, M, age=alt, ash=0)
            g.between(w, sx, yy - .05, yy + .46, .40, M, age=alt + .2, ash=0)
            wi = S4(1.25)[i]
            V = np.zeros((5, 2, 3)); N = np.zeros_like(V)
            for j, (s, y) in enumerate(zip(sx, yy + .46)):
                p = w.xz(s, .44); q = wi.xz(np.clip((s + e) / (w.L + 2 * e), 0, 1) * wi.L, 0)
                V[j, 0] = (p[0], y, p[1]); V[j, 1] = (q[0], 40.85, q[1])
            nn = w.n[0]
            N[:, :] = np.array([nn[0], .9, nn[1]]) / math.hypot(1, .9)
            g.grid('RoofMetal', V, N, np.stack([np.repeat(sx[:, None], 2, 1), np.repeat([[0, 1.6]], 5, 0)], -1), age=.25, ash=0)
        g.sweep(M, Q(1.25), [(.35, 40.15), (.18, 41.2), (.36, 41.8), (.14, 43.4), (-.42, 44.72), (-.40, 45.8), (-.85, 46.4)], closed=True, age=alt + .1, ash=0)
        for x, z in Q(1.5):
            g.poly(M, [(x - .24, 41.8, z), (x + .24, 41.8, z), (x, 43.0, z)], n=(0, 0, 1), age=alt + .3, ash=0)
            g.poly(M, [(x, 41.8, z - .24), (x, 41.8, z + .24), (x, 43.0, z)], n=(1, 0, 0), age=alt + .3, ash=0)
        g.lathe(M, (cx, cz), [(.42, 46.3), (.62, 47.2), (.28, 47.9), (.34, 49.3), (0, 50.2)], 6, age=min(.95, alt + .4), ash=0)

    def turm(self, k, alt, uhr, unten):
        if lmlib.FLACH:
            return self.turm_fern(k, alt, uhr, unten)
        g = self.g
        cx, cz = dreh(k)((14.45, 14.45))
        q2 = math.sqrt(2)
        Q = lambda h: [(cx - h * q2, cz), (cx, cz + h * q2), (cx + h * q2, cz), (cx, cz - h * q2)]
        S4 = lambda h: [Wand([Q(h)[i], Q(h)[(i + 1) % 4]]) for i in range(4)]
        K = dict(ash=0)
        # zwei Sockelblöcke auf dem Hauptgesims, darauf der eingezogene Fuß bis zum Schaft
        g.sweep(M, Q(4.9), [(0, 25.0), (0, 27.0), (.10, 27.05), (.12, 27.22), (.04, 27.3), (-.75, 27.36)], closed=True, age=unten + .12, ash=1.0)
        g.sweep(M, Q(4.55), [(0, 27.3), (0, 28.1), (.08, 28.14), (.10, 28.32), (.02, 28.4), (-.3, 28.44)], closed=True, age=alt + .12, ash=1.0)
        A = weich([(4.32, 28.42), (3.68, 28.95), (3.05, 29.9), (2.6, 31.1), (2.28, 32.5), (2.12, 34.2)], 3)
        g.sweep(M, Q(2.1), [(r - 2.1, y) for r, y in A], closed=True, age=alt, ash=1.0)
        g.sweep(M, Q(2.1), [(0, 34.1), (0, 38.0)], closed=True, age=alt, ash=1.0)
        for w in S4(4.55):
            m = w.L / 2
            for s in () if lmlib.FLACH else (m - 1.9, m + 1.9):
                g.pfosten(w, s, .34, 28.4, 1.0, .42, d=-.2, mat=M, age=alt + .1)
            if math.hypot(*w.xz(m)) > 17:       # die vierte Seite steckt im Anlauf der Kuppel
                g.balustrade(w, m - 1.73, m + 1.73, 28.4, 1.0, .36, d=-.2, step=.42, mat=M, age=alt)
        for i, w in enumerate(S4(2.1)):
            m = w.L / 2
            # Schallöffnung mit Holzlamellen in einem gerundeten Vorbau
            d0, hb_ = 1.15, 1.5
            wv = Wand([w.xz(m - hb_, d0), w.xz(m + hb_, d0)])
            ov = Op(hb_, 1.84, 29.15, 32.2, 'arch', n=st(None, 8, 4))
            g.fenster(wv, ov, .3, frame=st([(.2, 0), (.2, .1), (.08, .12), (0, .04)], [(.2, .1), (0, .04)], None), mat=M, glas='Wood', holz=None, age=alt, ash=0)
            for y in () if lmlib.GROB else np.arange(29.3, 33.05, .22):
                hb = ov.half(y)
                if hb > .12:
                    g.box(wv, hb_ - hb, hb_ + hb, y, y + .07, -.28, -.12, 'Wood', faces='fb', age=0, ash=0)
            for p, q in (((0, -2.6), (0, 0)), ((2 * hb_, 0), (2 * hb_, -2.6))):
                g.sweep(M, [wv.xz(*p), wv.xz(*q)], [(0, 28.4), (0, 32.75)], age=alt, ash=0)
            nt = st(15, 7, 5)
            t = np.linspace(math.pi, 0, nt)
            pth = [(hb_ + (hb_ + .10) * math.cos(a), 32.38 + 1.4 * math.sin(a)) for a in t]
            g.sweep(M, pth, st([(.2, 0), (.2, .24), (.1, .26), (0, .12), (0, -.05)], [(.2, 0), (.2, .25), (0, .14), (0, -.05)], []), w=wv, plane='v', caps=True, age=alt + .15, ash=0)
            ss = np.array([p[0] for p in pth]); yy = np.array([p[1] for p in pth])
            self.bogenwand(wv, ov, 28.4, np.clip(ss, 0, 2 * hb_), yy + .02, mat=M, age=alt, ash=0)
            SS, DD = np.meshgrid(ss, [.2, -2.3], indexing='ij')
            N = np.stack([np.cos(t), np.sin(t), np.zeros(nt)], 1)
            V, N = wv.map(SS, np.repeat(yy[:, None] + .21, 2, 1), DD, np.repeat(N[:, None], 2, 1))
            g.grid('RoofMetal', V, N, np.stack([DD, SS], -1), age=.25, ash=0)
            x, z = wv.xz(hb_, .02)
            g.lathe(M, (x, z), st([(.2, 33.92), (.2, 34.14), (.1, 34.2), (.24, 34.5), (.2, 34.78), (0, 34.98)], [(.2, 33.92), (.1, 34.2), (.24, 34.5), (0, 34.98)], []), st(8, 5, 5), age=alt + .2, ash=0)
            # Uhr oder Rundfenster im Schaft
            y = 36.3
            if uhr:
                nu = st(36, 18, 10)
                th = np.linspace(0, 2 * math.pi, nu + 1)[:-1]
                S = np.concatenate([[m], m + .84 * np.cos(th)]); Y = np.concatenate([[y], y + 1.0 * np.sin(th)])
                V, N = w.map(S, Y, np.full(nu + 1, .06), np.repeat([[0, 0, 1.0]], nu + 1, 0))
                g.add('FrameWhite', V, N, np.stack([S, Y], 1), [(0, 1 + j, 1 + (j + 1) % nu) for j in range(nu)], age=0, ash=0)
                if not lmlib.FLACH:
                    self.ziffern(w, m, y)
                g.scheibe(w, m, y, [(1.04, 0), (1.04, .16), (.92, .2), (.84, .12), (.84, .05)], 36, 'CopperDark', sq=(1, 1.18), age=.6, ash=0)
            else:
                g.scheibe(w, m, y, st([(1.02, 0), (1.02, .16), (.88, .2), (.78, .1), (.78, .02)], [(1.02, 0), (1.02, .18), (.78, .1)], []), st(24, 16, 8), M, sq=(1, 1.18), age=alt + .1, ash=0)
                g.scheibe(w, m, y, [(.78, .02), (0, .021)], 24, 'Glass', sq=(1, 1.18), age=0, ash=0)
                for u, br in ((0, .05), (-.39, .022), (.39, .022)):
                    hh = math.sqrt(.78 ** 2 - u * u)
                    g.box(w, m + u - br, m + u + br, y - hh * 1.18, y + hh * 1.18, .02, .07, 'FrameWhite', faces='flr', age=0, ash=0)
                    g.box(w, m - hh, m + hh, y + u * 1.18 - br, y + u * 1.18 + br, .02, .065, 'FrameWhite', faces='ftb', age=0, ash=0)
            for s in (.38, w.L - .38):
                if lmlib.GROB:
                    g.rect(w, s - .28, s + .28, 34.3, 37.9, .12, M, age=alt + .1, ash=0)
                    continue
                g.pilaster(w, s, .56, .12, 34.3, 37.98, hb=.2, hc=.5, mat=M, full=False, age=alt + .1, ash=1.0)
            # geschweiftes Gesims
            f = lambda a: 37.95 + 1.6 * (.5 + .5 * math.cos(math.pi * min(1, abs(a) * 1.12))) ** 1.15
            ng = st(21, 11, 7)
            pth = [(m + a * m, f(a)) for a in np.linspace(-1, 1, ng)]
            e = .34
            pth = [(-e, 37.95)] + pth[0:] + [(w.L + e, 37.95)]
            g.sweep(M, pth, st([(.46, -.1), (.46, .46), (.36, .52), (.28, .42), (.14, .22), (0, .12), (0, -.1)], [(.46, -.1), (.46, .47), (0, .12)], []), w=w, plane='v', caps=True, age=alt + .2, ash=0)
            ss = np.array([p[0] for p in pth[1:-1]]); yy = np.array([p[1] for p in pth[1:-1]])
            g.between(w, ss, np.full(ng, 37.9), yy + .02, 0, M, age=alt, ash=0)
            # Blech von der Gesimskante zum Sockel des Aufsatzes
            t0 = np.array([p[1] for p in pth]) + .46
            sx = np.array([p[0] for p in pth])
            wi = S4(1.25)[i]
            V = np.zeros((len(sx), 2, 3)); N = np.zeros_like(V)
            for j, (s, y) in enumerate(zip(sx, t0)):
                a = w.xz(s, .44); u = np.clip((s + e) / (w.L + 2 * e), 0, 1)
                b = wi.xz(u * wi.L, 0)
                V[j, 0] = (a[0], y, a[1]); V[j, 1] = (b[0], 40.85, b[1])
            nn = w.n[0]
            N[:, :] = np.array([nn[0], .9, nn[1]]) / math.hypot(1, .9)
            g.grid('RoofMetal', V, N, np.stack([np.repeat(sx[:, None], 2, 1), np.repeat([[0, 1.6]], len(sx), 0)], -1), age=.25, ash=0)
        # Aufsatz mit vier Rundfenstern
        g.sweep(M, Q(1.25), [(.35, 40.15), (.2, 40.85), (.16, 41.35), (.3, 41.45), (.38, 41.70), (.3, 41.90), (.0, 41.95), (.12, 42.45), (.2, 43.15), (.12, 43.77), (-.12, 44.29), (-.42, 44.72), (-.55, 45.24), (-.55, 45.59), (-.3, 45.68), (-.22, 45.85), (-.5, 45.94), (-.62, 46.38), (-1.2, 46.42)], closed=True, age=alt + .15, ash=0)
        for w in S4(1.42):
            m = w.L / 2
            g.scheibe(w, m, 43.20, st([(1.0, -.4), (1.0, .10), (.9, .18), (.66, .16), (.6, .02), (.6, -.12)], [(1.0, -.4), (1.0, .10), (.6, .10), (.6, -.12)], [(1.0, -.2), (.95, .12), (.6, .12)]), st(20, 14, 8), M, age=alt + .05, ash=0)
            g.scheibe(w, m, 43.20, st([(.6, -.12), (0, -.121)], [(.6, -.12), (0, -.121)], [(.6, .12), (0, .121)]), st(20, 14, 8), 'Glass', age=0, ash=0)
            for a in () if lmlib.GROB else range(4):
                c_, s_ = math.cos(a * math.pi / 4) * .6, math.sin(a * math.pi / 4) * .6
                p, q = w.xz(m - c_, -.05), w.xz(m + c_, -.05)
                g.tube(M, [(p[0], 43.20 - s_, p[1]), (q[0], 43.20 + s_, q[1])], .045, 4, age=alt, ash=0)
            x, z = w.xz(m, .0)
            g.lathe(M, (x, z), [(.14, 44.03), (.07, 44.11), (.17, 44.29), (0, 44.55)], st(7, 5, 5), age=alt + .3, ash=0)
        for x, z in () if lmlib.FLACH else Q(1.5):
            g.lathe(M, (x, z), st([(.2, 41.85), (.2, 42.05), (.1, 42.10), (.24, 42.45), (.2, 42.70), (0, 43.00)], [(.2, 41.85), (.1, 42.10), (.24, 42.45), (0, 43.00)], []), st(8, 5, 5), age=alt + .3, ash=0)
        g.lathe(M, (cx, cz), [(.42, 46.38), (.3, 46.51), (.22, 46.64), (.55, 46.98), (.62, 47.20), (.40, 47.42), (.24, 47.55), (.24, 48.20), (.36, 48.29), (.36, 48.42), (.16, 48.55), (.30, 48.99), (.34, 49.33), (.18, 49.68), (0, 50.20)], 12, age=min(.95, alt + .5), ash=0)
        for j in () if lmlib.GROB else range(8):
            a = math.pi / 4 * j
            g.leaf((cx + math.cos(a) * .2, 48.81, cz + math.sin(a) * .2), (math.cos(a), 0, math.sin(a)), (0, 1, 0), .95, .3, .26, M, age=.8, ash=0)

    # ----- Laterne
    def achteckhaube(self, A, mat, saeume=0, age=.45):
        """geschweifter Körper über dem abgeschrägten Quadrat: A = [(halbe Tiefe, Breite der Schräge, Höhe)]"""
        g = self.g
        A = np.array(A, float)
        A = auswahl(A, st(99, 12, 4))
        lauf = np.concatenate([[0], np.cumsum(np.hypot(np.diff(A[:, 0]), np.diff(A[:, 2])))])
        saeume = 0 if lmlib.GROB else saeume
        for i in range(8):
            w = math.radians(45 * i)
            n, q = np.array([math.cos(w), math.sin(w)]), np.array([-math.sin(w), math.cos(w)])
            b = A[:, 0] - A[:, 1] / math.sqrt(2)
            tief = A[:, 0] if i % 2 == 0 else (A[:, 0] + b) / math.sqrt(2)
            halb = b if i % 2 == 0 else A[:, 1] / 2
            tg = np.stack([np.gradient(tief), np.gradient(A[:, 2])], 1)
            nr = np.stack([tg[:, 1], -tg[:, 0]], 1) / np.maximum(1e-9, np.hypot(*tg.T))[:, None]
            N = np.stack([np.outer([1, 1], n[0] * nr[:, 0]), np.outer([1, 1], nr[:, 1]), np.outer([1, 1], n[1] * nr[:, 0])], -1)
            P = lambda u, d=0.0: np.stack([n[0] * (tief + nr[:, 0] * d) + q[0] * halb * u, A[:, 2] + nr[:, 1] * d, n[1] * (tief + nr[:, 0] * d) + q[1] * halb * u], -1)
            V = np.stack([P(-1), P(1)])
            g.grid(mat, V, N, np.stack([np.stack([-halb, halb]), np.repeat(lauf[None], 2, 0)], -1), age=age, ash=0)
            if saeume:
                for u in (np.linspace(-1, 1, saeume) if i % 2 == 0 else ()):
                    g.tube(mat, [tuple(p) for p in P(u, .015)[::2]], .03, 4, age=min(1, age + .2), ash=0)

    def laterne(self):
        g = self.g
        K = dict(ash=0)
        # gestufter Bleikragen am Fuß
        g.lathe('RoofMetal', (0, 0), [(7.34, 59.92), (7.26, 60.1), (6.88, 60.3), (6.86, 60.38), (6.5, 60.55), (6.48, 60.63), (6.12, 60.8), (6.10, 60.88), (5.72, 61.05), (5.66, 61.28), (5.02, 61.42)], 80, age=.4, **K)
        # Trommel mit vier Fenstern, dazwischen je drei Lisenen mit Volutenkonsolen
        w = Wand(bogen(0, 0, 5.02, 90, -270, 96), True, .5)
        S = lambda a: ((90 - a) % 360) / 360 * w.L
        ops = []
        for a in (45, 135, 225, 315):
            for q in (-17.5, 0, 17.5):
                s = S(a + q)
                if lmlib.FLACH:
                    continue
                g.box(w, s - .30, s + .30, 61.4, 63.2, 0, .13, M, faces='flrt', age=.2, ash=0)
                konsole(g, w, s, 63.05, 63.95, .46, .42, M, age=.3)
        for a in (0, 90, 180, 270):
            wf = stirn(a, 5.02, .95)
            o = Op(.95, 1.2, 61.85, 63.28, 'seg', rise=.2)
            g.fenster(wf, o, .3, frame=[(.2, 0), (.2, .10), (.06, .11), (0, .04)], mat=M, cols=4, rows=4, bar=.03, holz='FrameWhite', age=.2, ash=0)
            g.box(wf, .95 - .05, .95 + .05, 61.87, 63.42, -.28, -.16, 'FrameWhite', faces='flr', age=0, ash=0)
            g.panel(wf, 0, 1.9, 61.35, 64.0, [o], mat=M, age=.18, ash=0)
        hf = math.asin(.95 / 5.11)
        for a in (0, 90, 180, 270):
            g.lathe(M, (0, 0), [(5.11, 61.35), (5.11, 64.0)], 20, a0=a + math.degrees(hf), a1=a + 90 - math.degrees(hf), age=.18, ash=1.0)
        g.lathe(M, (0, 0), [(5.0, 63.93), (5.16, 63.95), (5.16, 64.08), (5.24, 64.14), (5.24, 64.24), (5.42, 64.3), (5.42, 64.46), (5.50, 64.52), (5.54, 64.62), (5.48, 64.66)], 80, age=.3, **K)
        for a in (45, 135, 225, 315):
            # über den Konsolen tritt das Gesims vor
            pz = [(5.1 * math.cos(math.radians(a + u)), 5.1 * math.sin(math.radians(a + u))) for u in np.linspace(24, -24, 13)]
            g.sweep(M, pz, [(.0, 63.93), (.22, 63.95), (.22, 64.08), (.30, 64.14), (.30, 64.24), (.50, 64.3), (.50, 64.47), (.58, 64.53), (.62, 64.64), (.56, 64.68), (0, 64.74)], caps=True, age=.3, ash=0)
        g.lathe('RoofMetal', (0, 0), [(5.60, 64.66), (5.50, 64.72), (4.95, 64.92), (4.62, 65.3), (4.56, 65.42)], 80, age=.3, **K)
        g.lathe(M, (0, 0), [(4.6, 65.36), (0, 65.38)], 48, age=.4, **K)
        # Brüstung zwischen den Pfeilern
        for a in (0, 90, 180, 270):
            wb = Wand(bogen(0, 0, 4.52, a + 33, a - 33, 20), True, .4)
            g.balustrade(wb, 0, wb.L, 65.38, 1.28, .34, d=0, step=.40, mat=M, age=.2)
        a, b = 3.6, 2.6
        P = [(-b, a), (b, a), (a, b), (a, -b), (b, -a), (-b, -a), (-a, -b), (-a, b)]
        yk, yb = 75.05, 75.05                 # Unterkante des Gesimses an den Ecken und am Fuß der Bögen
        for i in range(8):
            w = Wand([P[i], P[(i + 1) % 8]])
            m = w.L / 2
            if i % 2 == 0:
                o = Op(m, 3.5, 65.4, 72.45, 'arch', n=st(20, 12, 6))
                g.fenster(w, o, .85, frame=[(.30, 0), (.30, .06), (.20, .10), (.08, .10), (0, .05)], mat=M, glas=None, age=.16, ash=0)
                # Gesims steigt über jeder Öffnung zum Segmentbogen
                f = lambda s, y0, h: y0 + h * np.maximum(0, np.cos(np.clip((np.asarray(s, float) - m) / 2.05, -1, 1) * math.pi / 2)) ** .8
                ss = np.unique(np.concatenate([np.linspace(0, w.L, st(25, 13, 2)), o.ss()]))
                oben = f(ss, yb, .78) + .05
                g.panel(w, 0, w.L, 65.3, o.top + .02, [o], mat=M, age=.14, ash=1.0)
                g.between(w, ss, np.full_like(ss, o.top + .02), oben, 0, M, age=.14, ash=1.0)
                sx = np.linspace(-.05, w.L + .05, st(27, 15, 7))
                g.sweep(M, [(s, float(f(s, yb, .78))) for s in sx], [(.72, -.1), (.72, .56), (.62, .64), (.50, .56), (.44, .50), (.30, .46), (.26, .24), (.12, .20), (.06, .10), (0, .10), (0, 0)], w=w, plane='v', caps=True, age=.3, ash=0)
                g.sweep(M, [(s, float(f(s, 73.75, .82))) for s in np.linspace(.2, w.L - .2, 23)], [(.16, 0), (.16, .10), (.10, .16), (.04, .10), (0, 0)], w=w, plane='v', caps=True, age=.25, ash=0)
                self.blech(w, [(s, float(f(s, yb, .78)) + .73) for s in sx], .60, -.35)
                wi = Wand([w.xz(w.L - .1, -.85), w.xz(.1, -.85)])
                if not lmlib.FLACH:
                    g.panel(wi, 0, wi.L, 65.3, 75.0, [Op(wi.L / 2, 3.48, 65.4, 72.45, 'arch', n=st(20, 12, 6))], mat=M, age=.3, ash=1.0)
            else:
                g.panel(w, 0, w.L, 65.3, yk + .1, [], mat=M, age=.14, ash=1.0)
                # Pfeiler: Postament, gekehlter Fuß, Lisene mit Kapitell und Gehänge
                E = [w.xz(-.28, -.75), w.xz(-.28, .34), w.xz(w.L + .28, .34), w.xz(w.L + .28, -.75)]
                g.sweep(M, E, [(0, 64.6), (0, 66.45), (.07, 66.5), (.07, 66.7), (-.03, 66.76), (-.4, 66.8)], age=.22, ash=1.0)
                E = [w.xz(-.02, -.5), w.xz(-.02, .02), w.xz(w.L + .02, .02), w.xz(w.L + .02, -.5)]
                g.sweep(M, E, [(.30, 66.72), (.16, 66.95), (.06, 67.35), (0, 67.9)], age=.2, ash=0)
                g.pilaster(w, m, .92, .13, 66.8, 74.2, hb=.35, hc=.62, mat=M, full=True, age=.2, ash=1.0)
                alt_, g.grp = g.grp, 'nah'
                for j in range(7):
                    y, br = 73.5 - .27 * j, .44 - .045 * j
                    g.scheibe(w, m, y, [(br / 2, .12), (br / 2 * .8, .24), (0, .30)], 8, M, sq=(1, .75), age=.35, ash=0)
                g.grp = alt_
                g.box(w, m - .56, m + .56, 74.2, yk + .05, 0, .20, M, faces='flrb', age=.2, ash=0)
                # verkröpftes Eckgesims
                E = [w.xz(-.42, -.45), w.xz(-.10, .12), w.xz(w.L + .10, .12), w.xz(w.L + .42, -.45)]
                g.sweep(M, E, [(-.05, yk), (.08, yk + .02), (.10, yk + .14), (.22, yk + .20), (.26, yk + .32), (.62, yk + .38), (.62, yk + .54), (.70, yk + .60), (.80, yk + .74), (.74, yk + .80), (-.4, yk + .92)], caps=True, age=.32, ash=0)
                wi = Wand([w.xz(w.L + .3, -.85), w.xz(-.3, -.85)])
                if not lmlib.FLACH:
                    g.panel(wi, 0, wi.L, 65.3, 75.0, [], mat=M, age=.3, ash=1.0)
        g.poly(M, [(x, 74.9, z) for x, z in P], n=(0, -1, 0), age=.4, ash=0)
        # Zuganker unter den Bögen
        for q in (-1, 1):
            g.tube('RoofMetal', [(-2.3, 72.2, -2.3 * q), (2.3, 72.2, 2.3 * q)], .035, 4, age=.8, ash=0)
        # Blechsockel, Traufe und geschweifte Haube
        sch = math.sqrt(2) * (a - b)
        self.achteckhaube([(3.50, sch, 75.6), (3.50, sch, 76.68), (3.66, sch * 1.04, 76.76), (3.75, sch * 1.06, 76.88), (3.74, sch * 1.06, 77.04), (3.58, sch, 77.18), (3.34, sch * .92, 77.28), (3.18, sch * .88, 77.42)], 'CopperDark', age=.5)
        H = weich([(3.20, 77.36), (3.09, 77.6), (3.01, 77.9), (3.02, 78.4), (3.08, 79.0), (3.05, 79.6), (2.90, 80.2), (2.62, 80.7), (2.25, 81.1), (1.80, 81.45), (1.35, 81.72), (1.02, 81.88)], 2)
        self.achteckhaube([(x, .95 + .12 * (x - 1), y) for x, y in H[:-3]] + [(x, min(.95, .8 * x), y) for x, y in H[-3:]], 'CopperDark', saeume=7, age=.5)
        W = [(1.02, 81.7), (1.05, 81.95), (1.42, 81.98), (1.60, 82.06), (1.68, 82.22), (1.66, 82.42), (1.54, 82.6), (1.40, 82.68), (1.18, 82.82), (.92, 83.1), (.70, 83.5), (.55, 84.0), (.46, 84.5), (.44, 84.72)]
        self.achteckhaube([(x, x * .55, y) for x, y in W], 'CopperDark', age=.5)
        self.achteckhaube([(.44, .24, 84.65), (.55, .30, 84.72), (.60, .33, 84.8), (.60, .33, 85.5), (.54, .30, 85.58), (.40, .22, 85.68), (.36, .2, 86.0)], 'CopperDark', age=.5)
        g.lathe('CopperGreen', (0, 0), [(.30, 85.95), (.42, 86.0), (.50, 86.1), (.50, 86.22), (.30, 86.28), (.22, 86.42)], 12, age=.4, ash=0)
        # Turmkreuz: eiförmige Kugel, Fuß, Strahlenkreuz mit blauem Rund, vergoldet
        G = dict(age=0, ash=0)
        g.lathe('Gold', (0, 0), [(.14, 86.36), (.2, 86.4)] + [(.52 * math.cos(q), 87.12 + .72 * math.sin(q)) for q in np.linspace(-1.2, 1.35, 13)] + [(.12, 87.83), (.20, 87.92), (.22, 88.05), (.13, 88.15), (.17, 88.3), (.07, 88.45)], 20, **G)
        ym = 89.32
        w = stirn(0, .06, 1.2)
        c = 1.2
        g.box(w, c - .07, c + .07, 88.35, 90.12, -.12, 0, 'Gold', **G)
        g.box(w, c - .80, c + .80, ym - .07, ym + .07, -.12, 0, 'Gold', **G)
        for x, y in ((c, 90.1), (c - .80, ym), (c + .80, ym)):
            for sg in (-1, 1):
                ww, ss = (w, x) if sg > 0 else (Wand([w.xz(w.L, -.12), w.xz(0, -.12)]), w.L - x)
                g.scheibe(ww, ss, y, [(.15, -.06), (.13, .02), (0, .04)], 10, 'Gold', **G)
        for sg in (-1, 1):
            ww = w if sg > 0 else Wand([w.xz(w.L, -.12), w.xz(0, -.12)])
            g.scheibe(ww, c, ym, [(.40, -.06), (.40, .02), (.34, .05), (.32, .03)], 20, 'Gold', **G)
            g.scheibe(ww, c, ym, [(.32, .03), (.17, .035)], 20, 'TafelBlau', **G)
            g.scheibe(ww, c, ym, [(.17, .03), (.14, .07), (0, .08)], 14, 'Gold', **G)
            S, Y, D, F = [], [], [], []
            sb = st(1.0, 1.0, 2.2)
            for j in st(range(24), range(24), range(1, 24, 3)):
                q0 = 2 * math.pi * (j + .5) / 24
                if min(abs(math.cos(q0)), abs(math.sin(q0))) < .12:
                    continue
                R1 = (.74, .62, .68)[j % 3]
                i0 = len(S)
                for q1, R0 in ((q0 - .09 * sb, .36), (q0 + .09 * sb, .36), (q0 + .045 * sb, R1), (q0 - .045 * sb, R1)):
                    S.append(c + R0 * math.cos(q1)); Y.append(ym + R0 * math.sin(q1)); D.append(-.04)
                F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3)]
            V, N = ww.map(np.array(S), np.array(Y), np.array(D), np.repeat([[0, 0, 1.0]], len(S), 0))
            g.add('Gold', V, N, np.zeros((len(S), 2)), F, **G)

    def bau(self):
        self.unterbau()
        self.attika()
        self.kuppel()
        self.dachhaus()
        # k = 0 Südost, 1 Nordost, 2 Nordwest, 3 Südwest; am Nordwestturm ist nur der Unterbau bis zum Sockel alt und schwarz, die Uhren sitzen allein am Südwestturm
        for k, alt, uhr in ((0, .22, False), (1, .30, False), (2, .28, False), (3, .20, True)):
            self.turm(k, alt, uhr, .78 if k == 2 else alt)
        self.laterne()
        g = self.g
        g.kol(bogen(0, 0, 13.2, 90, -270, 20)[:-1], 28, 59)
        return g


def strahler():
    um = []
    for k in range(4):
        um += [dreh(k)(p) for p in ((-11.3, 21.0), (11.3, 21.0), (14.6, 21.9), (21.9, 14.6))] if k != 1 else [(24.4, 11.3), (29.8, 4.0), (29.8, -4.4), (24.4, -11.3), (21.9, -14.6)]
    L = strahlerring(um, 12.0, 9.0, .5, 9500.0, 3.0)
    # Terrassenstrahler für die Kuppel, Ring auf dem oberen Gesims, Laterne von innen und außen
    for i in range(16):
        a = math.radians(22.5 * i + 11.25)
        L.append(((18.2 * math.cos(a), 30.9, 18.2 * math.sin(a)), 700.0))
        L.append(((15.6 * math.cos(a), 40.9, 15.6 * math.sin(a)), 1500.0))
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        L.append(((6.4 * math.cos(a), 61.0, 6.4 * math.sin(a)), 260.0))
        L.append(((5.1 * math.cos(a), 65.6, 5.1 * math.sin(a)), 120.0))
    L.append(((0, 66.6, 0), 260.0))
    for k in range(4):
        x, z = dreh(k)((14.45, 14.45))
        for i in range(4):
            a = math.radians(45 + 90 * i)
            L.append(((x + 6.2 * math.cos(a), 28.9, z + 6.2 * math.sin(a)), 420.0))
    return L


def bau():
    return Kirche().bau()
