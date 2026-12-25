"""Friedenskirche Dresden-Löbtau, Wernerstraße 32: Turm und Ostmauer von Christian Friedrich Arnold (1889 bis 1891), dazwischen die Notkirche
von Otto Bartning (1949).

Rahmen: Mitte des Grundrisses im Stadtmodell (DESNATPU1000F0BH), x quer zum Schiff nach Osten, z längs nach Süden (Turm), y über 14,65.
H() rechnet Höhen über dem Bezug des Spiels in den Rahmen um. Grundriss aus LoD2, Dächer aus DOM1. Die Gliederung stammt aus zwei gelösten
Fotokameras: Südwesten 2017 (±0,5 m) und Nordosten (Ostmauer ±0,1 m, Turm ±0,5 m).
Das Zeltdach des Stadtmodells ist falsch: Der Turm schließt mit einem Satteldach über offenen Eckloggien.
Nicht belegt und deshalb schlicht gehalten: Nordwand der Notkirche, Nordwand der Ruine hinter den Büschen, Ostgiebel des Treppenhauses.
"""
from kirchenlib import *
import lmlib

BO = 14.65
INFO = {"file": "frieden.glb", "x": -2117.924, "z": 523.55, "y": BO, "yaw": 16.666, "teilhoehe": 30.0, "zelle": 80.0, "boden": -.1, "glied": .10,
        "notes": "Friedenskirche Löbtau: Turm mit Satteldach und Eckloggien, Portal, Treppenhaus, Notkirche mit Fensterband, Ruinenmauer im Nordosten"}
H = lambda h: h - BO
BT, QT, ST, SP = 'BruchFrieden', 'QuaderFrieden', 'SandFrieden', 'SandPortal'      # Turm: Zyklopenmauerwerk, Eckquader, Gesimse, helles Portal
BO_, QO = 'BruchRuine', 'QuaderRuine'                                               # Ostmauer
BN, BG = 'BruchNotkirche', 'BruchGiebel'                                            # Abbruchsteine von 1949, vermauerte Turmnordseite
D, GL, HO = 'Schiefer', 'GlasKirche', 'LadenBraun'
UK = -1.3
X0, X1, Z0, Z1 = -7.88, -1.33, 15.83, 23.03                                         # Turmkern
CX, CZ = -4.41, 19.25                                                               # Achsen der Süd- und der Westfenster (Mitte zwischen den Pfeilern)
PX = [(-7.17, -6.42), (-2.41, -1.62)]                                               # Pfeiler der Süd- und Nordseite
PZ = [(16.12, 16.87), (21.60, 22.33)]                                               # Pfeiler der West- und Ostseite
G1, G2, G3, G4, KR = H(18.0), H(25.4), H(31.3), H(37.35), H(44.5)
STUFEN = [(UK, H(15.05), 1.12), (H(15.05), G1, 1.03), (G1, G2, 1.0), (G2, G3, .88), (G3, G4, .76)]
STEIN, GLATT_ = dict(ash=1.0, age=.52), dict(ash=0.0, age=.62)


def ring(p, aus=0.0):
    """Turmgrundriss mit um p vorstehenden Pfeilern, gegen den Uhrzeigersinn ab der Südwestecke"""
    a = aus
    P = [(X0 - a, Z1 + a)]
    for u, v in PX:
        P += [(u - a, Z1 + a), (u - a, Z1 + p + a), (v + a, Z1 + p + a), (v + a, Z1 + a)]
    P.append((X1 + a, Z1 + a))
    for u, v in PZ[::-1]:
        P += [(X1 + a, v + a), (X1 + p + a, v + a), (X1 + p + a, u - a), (X1 + a, u - a)]
    P.append((X1 + a, Z0 - a))
    for u, v in PX[::-1]:
        P += [(v + a, Z0 - a), (v + a, Z0 - p - a), (u - a, Z0 - p - a), (u - a, Z0 - a)]
    P.append((X0 - a, Z0 - a))
    for u, v in PZ:
        P += [(X0 - a, u - a), (X0 - p - a, u - a), (X0 - p - a, v + a), (X0 - a, v + a)]
    return P


def seite(i):
    """Wand der Turmseite i (0 Süd, 1 Ost, 2 Nord, 3 West) mit Achse und Pfeilern in Wandkoordinaten"""
    if i == 0:
        return Wand([(X0, Z1), (X1, Z1)]), CX - X0, [(a - X0, b - X0) for a, b in PX]
    if i == 1:
        return Wand([(X1, Z1), (X1, Z0)]), Z1 - CZ, [(Z1 - b, Z1 - a) for a, b in PZ[::-1]]
    if i == 2:
        return Wand([(X1, Z0), (X0, Z0)]), X1 - CX, [(X1 - b, X1 - a) for a, b in PX[::-1]]
    return Wand([(X0, Z0), (X0, Z1)]), CZ - Z0, [(a - Z0, b - Z0) for a, b in PZ]


def gesims(g, p, y, h=.34, aus=.16, mat=ST, age=.85):
    """umlaufendes Turmgesims mit Wasserschlag um Kern und Pfeiler"""
    g.sweep(mat, ring(p), [(0, y - h), (aus * .55, y - h + .05), (aus, y - h * .52), (aus, y - h * .28), (0, y), (-.17, y + .10)], closed=True, ash=0, age=age)


def gewaende(g, w, o, rand=.2, vor=.05, dep=.42, glas=GL, mat=ST, bank=True, holz='Eisen', cols=2, rows=5, age=.42):
    """Fenster mit glattem Sandsteinrahmen und Sohlbank"""
    g.fenster(w, o, dep=dep, mat=mat, glas=glas, holz=holz, cols=cols, rows=rows, bar=.022, rahmen=.03, frame=[(rand, 0), (rand, vor), (.05, vor), (0, vor - .04)], ash=0, age=age)
    if bank:
        g.box(w, o.a - rand - .05, o.b + rand + .05, o.y0 - .18, o.y0, 0, vor + .07, mat, faces='flrtb', ash=0, age=age + .3)


def quaderkante(g, w, s, y0, y1, mat, seite_, d=.018, kurz=.30, lang=.52, ho=.42, **k):
    """Eckquader im Wechsel kurz und lang an der Wandkante s; seite_ = 1 nach rechts, -1 nach links"""
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    n = max(1, int(round((y1 - y0) / ho)))
    for i in range(n):
        b = lang if i % 2 else kurz
        a, e = (s, s + b) if seite_ > 0 else (s - b, s)
        g.box(w, a, e, y0 + (y1 - y0) * i / n + .008, y0 + (y1 - y0) * (i + 1) / n - .008, -.01, d, mat, faces='flrtb', **dict(dict(ash=0, age=.36 + .22 * ((i * 7 + int(s * 3)) % 5) / 4), **k))
    g.grp = gr


# ---------------------------------------------------------------- Turm
def pfeiler(g, w, a, b, i):
    """ein Strebepfeiler samt Fiale"""
    n = 0
    for y0, y1, p in STUFEN:
        for s0, d0, s1, d1, breit in ((a, 0, a, p, False), (a, p, b, p, True), (b, p, b, 0, False)):
            v = Wand([w.xz(s0, d0), w.xz(s1, d1)])
            if breit or lmlib.GROB:
                g.rect(v, 0, v.L, y0, y1, 0, QT, **STEIN)
            else:                                            # Seitenflächen: Quader an der Vorderkante, dahinter Bruchstein
                q = .40
                (t0, t1), (u0, u1) = ((v.L - q, v.L), (0, v.L - q)) if d1 > d0 else ((0, q), (q, v.L))
                g.rect(v, t0, t1, y0, y1, 0, QT, **STEIN)
                g.rect(v, u0, u1, y0, y1, 0, BT, **STEIN)
        n += 1
    # Fiale: kleines Satteldach, das gegen die Turmwand anläuft, darunter die steile Giebelfläche mit Knauf
    p, m, br = .62, (a + b) / 2, b - a + .10
    y, yo = G4, G4 + 2.05
    for s0, d0, s1, d1 in ((a, 0, a, p), (b, p, b, 0)):
        v = Wand([w.xz(s0, d0), w.xz(s1, d1)])
        e0, e1 = (yo + .06, yo - .77) if d1 > d0 else (yo - .77, yo + .06)
        g.poly(QT, [punkt(v, 0, y - .1), punkt(v, v.L, y - .1), punkt(v, v.L, e1), punkt(v, 0, e0)], uv=[(0, y - .1), (v.L, y - .1), (v.L, e1), (0, e0)], n=(v.n[0][0], 0, v.n[0][1]), **STEIN)
    flaeche(g, w, [(a, y - .1), (b, y - .1), (b, yo - .75), (m, yo + .1), (a, yo - .75)], p, QT, **STEIN)
    q = lambda s, yy, d: punkt(w, s, yy, d)
    for s in (-1, 1):
        e = m + s * br / 2
        g.dach(ST, [q(m, yo + .22, p + .10), q(e, yo - .74, p + .10), q(e, yo + .10, -.02), q(m, yo + 1.55, -.02)], ash=0, age=1.0)
        g.poly(ST, [q(m, yo + .22, p + .10), q(e, yo - .74, p + .10), q(e, yo - .90, p + .08), q(m, yo + .04, p + .08)], ash=0, age=.95, n=(w.n[0][0], 0, w.n[0][1]))
    c = w.xz(m, p + .04)
    g.lathe(ST, c, [(.10, yo + .1), (.075, yo + .45), (.13, yo + .52), (.075, yo + .60), (.10, yo + .72)], 7, ash=0, age=.95)
    if lmlib.GROB:
        g.lathe(ST, c, [(.10, yo + .7), (.26, yo + .95), (.24, yo + 1.18), (0, yo + 1.34)], 5, ash=0, age=1.0)
    else:
        kreuzblume(g, c, yo + .70, .62, .27, ST, ash=0, age=1.0)


def schaft(g):
    for i in range(4):
        w, m, pf = seite(i)
        a, b = pf[0][1], pf[1][0]
        frei = [(0, pf[0][0], QT), (a, b, BT), (pf[1][1], w.L, QT)]
        zonen = [(UK, G1), (G1, G2), (G2, G3), (G3, G4), (G4, KR)]
        for z, (y0, y1) in enumerate(zonen):
            ops = []
            if i == 0 and z == 0:
                ops = [Op(m, 1.56, UK, H(16.75), 'arch', n=12)]                     # Durchgang hinter dem Portalbau
            if i == 0 and z == 1:
                o = Op(m, .36, H(22.95), H(24.25))
                ops = [o]
                g.fenster(w, o, dep=.5, mat=SP, glas=GL, holz='Eisen', cols=1, rows=5, bar=.02, rahmen=.02, ash=0, age=.35)
                kreuzfeld(g, w, m)
            if z == 2 and i in (0, 3):                                               # Westseite im Foto von 2022 zu erkennen
                o = Op(m, .78, H(26.75), H(28.3), 'arch', n=10)
                ops = [o]
                gewaende(g, w, o, rows=6)
            if z == 3 and i != 2:
                for q in (-1, 1):
                    o = Op(m + q * .47, .64, H(32.45), H(34.62), 'arch', n=10)
                    ops.append(o)
                    gewaende(g, w, o, rand=.145, vor=.04, bank=False, rows=8)
                g.box(w, m - 1.0, m + 1.0, H(32.27), H(32.45), 0, .12, ST, ash=0, age=.8)
                reif(g, w, m, H(34.72), 1.2, .02, .07, ST, 18, 0, 180, 4, ash=0, age=.45)
                g.scheibe(w, m, H(35.38), [(.20, .02), (.13, .035), (0, .02)], 12, ST, ash=0, age=.4)
            if z == 4:
                for q in (-1, 1):
                    o = Op(m + q * .84, 1.28, H(37.7), H(39.6), 'arch', n=14)
                    ops.append(o)
                    g.fenster(w, o, dep=.62, mat=ST, glas=HO, holz=None, frame=[(.20, 0), (.20, .05), (.02, .05), (.02, -.16), (-.10, -.16)], ash=0, age=.35)
                    lamellen(g, w, o, .62, HO, .19)
                    g.box(w, o.c - .02, o.c + .02, o.y0, o.top - .05, -.40, -.34, 'Zink', faces='flr', ash=0, age=.2)
                g.column((m, -.10), .10, H(37.7), H(39.6), w=w, mat=ST, hb=.18, hc=.30, segs=10, full=False, ash=0, age=.5)
                g.sweep(ST, [(m - 1.95, 0), (m + 1.95, 0)], [(0, H(37.37)), (.13, H(37.45)), (.13, H(37.57)), (0, H(37.72))], w=w, caps=True, ash=0, age=.9)
                # leere Zifferblattscheibe in Sandsteinring
                g.scheibe(w, m, H(42.6), [(1.20, 0), (1.20, .05), (1.0, .06), (.97, .02)], 28, ST, ash=0, age=.35)
                g.scheibe(w, m, H(42.6), [(.98, .022), (0, .023)], 28, 'Zifferplatte', ash=0, age=.4)
            for s0, s1, mat in frei:
                g.panel(w, s0, s1, y0, y1, ops if s0 == a else (), 0, mat, **STEIN)
            for s0, s1 in pf:                                                        # Wand hinter den Fialen
                if z == 4:
                    g.rect(w, s0, s1, H(38.55), KR, 0, QT, **STEIN)
            if z in (1, 2, 3, 4) and z != 4:
                for s, r in ((a, 1), (b, -1)):
                    quaderkante(g, w, s, y0 + .05, y1 - .36, QT, r, kurz=.12, lang=.34)
        for s0, s1 in pf:
            pfeiler(g, w, s0, s1, i)
    g.sweep(QT, ring(1.03), [(.10, UK), (.10, H(15.0)), (0, H(15.12))], closed=True, ash=1.0, age=.45, uvy=True)
    fallrohr(g, (X0 - .13, Z1 + .25), KR - .45, 0.05, (X0 - .13, Z1 + .25))
    for y, p in ((G1, 1.03), (G2, 1.0), (G3, .88), (G4, .76)):
        gesims(g, p, y)
    # Kranzgesims mit Balkonplatte
    K = [(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)]
    g.sweep(ST, K, [(0, KR - .90), (.10, KR - .85), (.12, KR - .63), (.26, KR - .43), (.42, KR - .29), (.45, KR - .23), (.45, KR - .03), (.38, KR)], closed=True, ash=0, age=.85)
    r = .38
    g.poly('Beton_', [(X0 - r, KR, Z0 - r), (X0 - r, KR, Z1 + r), (X1 + r, KR, Z1 + r), (X1 + r, KR, Z0 - r)], n=(0, 1, 0), ash=0, age=.6)
    balkongitter(g, [(X0 - .33, Z1 + .33), (X1 + .33, Z1 + .33), (X1 + .33, Z0 - .33), (X0 - .33, Z0 - .33)], KR)


def kreuzfeld(g, w, m):
    """Kreuzfenster: glattes helles Feld mit Vierpass aus vier Stegbögen um den Schlitz"""
    y = H(23.75)
    f = Op(m, 1.58, H(22.42), H(24.5), 'seg', rise=.42, n=8)
    o = Op(m, .36, H(22.95), H(24.25))
    s = np.array(sorted(set(f.ss()) | {o.a, o.b}))
    for a, b in zip(s[:-1], s[1:]):
        t = np.array([a, b])
        if a >= o.a - 1e-6 and b <= o.b + 1e-6:
            g.between(w, t, f.lo(t), np.full(2, o.y0), .03, SP, ash=0, age=.45)
            g.between(w, t, np.full(2, o.y1), f.hi(t), .03, SP, ash=0, age=.45)
        else:
            g.between(w, t, f.lo(t), f.hi(t), .03, SP, ash=0, age=.45)
    g.sweep(SP, f.contour(), [(0, 0), (0, .03)], w=w, plane='v', caps=True, ash=0, age=.45)
    g.sweep(ST, o.contour(), [(.075, .03), (.075, .10), (0, .10), (0, -.02)], w=w, plane='v', closed=False, ash=0, age=.4)
    for dx, dy, a0, a1 in ((-.46, 0, 50, 310), (.46, 0, 230, 490), (0, -.90, 145, 395), (0, .60, -35, 215)):
        reif(g, w, m + dx, y + dy, .27, .045, .055, ST, 14, a0, a1, 5, ash=0, age=.4)


def balkongitter(g, P, y0, h=1.12):
    """Schmiedegitter: Pfosten mit Blattkrone, zwei Holme, S-Schwünge und Ringe dazwischen"""
    k = dict(age=.3, ash=0)
    E = P + P[:1]
    if lmlib.GROB:
        for a, b in zip(E[:-1], E[1:]):
            w = Wand([a, b])
            for t in (h, .12):
                g.box(w, 0, w.L, y0 + t - .04, y0 + t + .04, -.03, .03, 'Eisen', faces='fb', **k)
            n = int(round(w.L / 1.2))
            for i in range(n + 1):
                g.box(w, w.L * i / n - .03, w.L * i / n + .03, y0, y0 + h, -.03, .03, 'Eisen', faces='flr', **k)
        return
    gr, g.grp = g.grp, 'nah'
    for a, b in zip(E[:-1], E[1:]):
        w = Wand([a, b])
        n = int(round(w.L / .95))
        t = w.L / n
        for y in (.10, h - .14, h):
            g.tube('Eisen', [w.xz(0) [:1] + (y0 + y,) + w.xz(0)[1:], w.xz(w.L)[:1] + (y0 + y,) + w.xz(w.L)[1:]], .016, 4, **k)
        for i in range(n):
            s = i * t
            c = w.xz(s)
            g.tube('Eisen', [(c[0], y0, c[1]), (c[0], y0 + h + (.34 if i == 0 else .20), c[1])], .022 if i else .032, 5, **k)
            kugel(g, c, y0 + h + (.38 if i == 0 else .23), .055 if i == 0 else .04, 'Eisen', 5, **k)
            for q in (1, 2):
                g.tube('Eisen', [punkt(w, s + t * q / 3, y0 + .10), punkt(w, s + t * q / 3, y0 + h)], .009, 3, **k)
            for q in range(3):
                m = s + t * (q + .5) / 3
                z = -1 if (i + q) % 2 else 1
                W_ = np.linspace(0, 1, 9)
                g.tube('Eisen', [punkt(w, m + z * .105 * math.sin(2 * math.pi * f), y0 + .14 + (h - .32) * f) for f in W_], .008, 3, **k)
                reif(g, w, m, y0 + h - .07, .05, 0, .007, 'Eisen', 7, seg=3, **k)
    g.grp = gr


def portal(g):
    """Portalbau zwischen den südlichen Pfeilern: gestufte Rundbögen, Giebel mit Blechkante, Rosette und Kreuz"""
    x0, x1 = PX[0][1], PX[1][0]
    w = Wand([(x0, Z1 + .78), (x1, Z1 + .78)])
    m, ky = w.L / 2, H(16.8)
    R = [1.42, 1.26, 1.10, .94, .78]                          # Radien der Rücksprünge, Tür in der Mitte
    P = [(0, H(18.45)), (m, H(21.05)), (w.L, H(18.45))]
    o = Op(m, 2 * R[0], UK, ky, 'arch', n=20)
    giebelwand(g, w, P, UK, [o], 0, BT, **STEIN)
    prof = [(.19, 0), (.19, .07), (.03, .09), (0, .05)]
    for i, (a, b) in enumerate(zip(R[:-1], R[1:])):
        d = -.17 * (i + 1)
        prof += [(-(R[0] - a), d + .035), (-(R[0] - a) - .035, d + .0), (-(R[0] - b) + .055, d), (-(R[0] - b) + .02, d + .045), (-(R[0] - b), d + .01)]
    prof += [(-(R[0] - R[-1]), -.95)]
    g.sweep(SP, Op(m, 2 * R[0], 0.0, ky, 'arch', n=20).contour(), prof, w=w, plane='v', caps=True, ash=0, age=.24)
    # Kämpferband und Sockel der Gewändesäulchen
    for q in (-1, 1):
        for i, a in enumerate(R[:-1]):
            c = w.xz(m + q * (a - .07), -.17 * (i + 1) + .06)
            g.lathe(SP, c, [(.075, 0), (.085, .02), (.06, .10)], 7, ash=0, age=.45)
            g.lathe(SP, c, [(.055, ky - .24), (.10, ky - .12), (.10, ky - .03), (.05, ky)], 7, ash=0, age=.3)
        a, b = sorted((m + q * (R[0] + .02), m + q * (R[0] + .28)))
        g.box(w, a, b, ky - .14, ky, 0, .12, SP, ash=0, age=.35)
        a, b = sorted((m + q * (R[0] - .02), m + q * (w.L / 2)))
        g.box(w, a, b, UK, .34, 0, .10, SP, ash=0, age=.5)
    # Tür: zwei Flügel, Kämpferholz, vergittertes Bogenfeld
    t = Op(m, 2 * R[-1], 0.0, ky, 'arch', n=14)
    s = t.ss()
    z = -.95
    g.rect(w, t.a, t.b, 0, ky - .12, z + .03, 'TorFrieden', ash=0, age=.3)
    g.between(w, s, np.full_like(s, ky - .12), t.hi(s), z + .02, GL, ash=0, age=0)
    g.box(w, t.a, t.b, ky - .18, ky - .06, z, z + .12, 'TorFrieden', ash=0, age=.4)
    if not lmlib.GROB:
        gr, g.grp = g.grp, 'nah'
        g.box(w, m - .035, m + .035, .03, ky - .16, z, z + .08, 'TorFrieden', ash=0, age=.5)
        for q in (-1, 1):
            a, b = sorted((m + q * .07, m + q * (R[-1] - .05)))
            for y0, y1 in ((.12, .52), (.60, 1.02), (1.10, ky - .24)):
                for e in ((a, a + .05, y0, y1), (b - .05, b, y0, y1), (a, b, y0, y0 + .05), (a, b, y1 - .05, y1)):
                    g.box(w, e[0], e[1], e[2], e[3], z, z + .06, 'TorFrieden', ash=0, age=.35)
            g.tube('Eisen', [punkt(w, m + q * .11, .98, z + .10), punkt(w, m + q * .11, 1.22, z + .10)], .014, 5, ash=0, age=.2)
        for i in range(1, 7):
            x = t.a + (t.b - t.a) * i / 7
            g.box(w, x - .01, x + .01, ky - .06, float(t.hi(x)), z + .02, z + .05, 'Eisen', faces='flr', ash=0, age=.2)
        for i in range(1, 4):
            y = ky + .55 * i / 3 - .08
            hw = t.half(y)
            g.box(w, m - hw, m + hw, y - .01, y + .01, z + .02, z + .05, 'Eisen', faces='ftb', ash=0, age=.2)
        g.grp = gr
    g.box(w, t.a - .4, t.b + .4, -.3, .03, -1.0, .02, 'Granit', ash=0, age=.3)
    # Giebelkante mit Blechabdeckung, Rosette mit vier Knaggen, Kreuz
    giebelkante(g, w, [(-.05, P[0][1] - .03), P[1], (w.L + .05, P[0][1] - .03)], .24, .14, .75, ST, age=.85)
    q = lambda s, y, d: punkt(w, s, y, d)
    for r in (-1, 1):
        e = m + r * (w.L / 2 + .06)
        g.dach('BlechDunkel', [q(m, P[1][1] + .17, .18), q(e, P[0][1] + .09, .18), q(e, P[0][1] + .09, -.80), q(m, P[1][1] + .17, -.80)], ash=0, age=.2)
        a, b = sorted((m + r * (w.L / 2 - .02), m + r * (w.L / 2 - .34)))
        g.box(w, a, b, P[0][1] - .26, P[0][1] + .05, -.2, .16, ST, ash=0, age=.8)
    ry = H(19.17)
    g.scheibe(w, m, ry, [(.60, 0), (.60, .06), (.45, .07), (.42, -.06), (0, -.055)], 24, SP, ash=0, age=.35)
    for dx, dy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        g.box(w, m + dx * .62 - .10, m + dx * .62 + .10, ry + dy * .62 - .10, ry + dy * .62 + .10, 0, .085, SP, ash=0, age=.4)
    for a in (90, 210, 330):
        reif(g, w, m + .18 * math.cos(math.radians(a)), ry + .18 * math.sin(math.radians(a)), .17, -.045, .028, SP, 10, a - 130, a + 130, 4, ash=0, age=.4)
    g.lathe(ST, w.xz(m, -.1), [(.16, P[1][1] + .05), (.09, P[1][1] + .28)], 6, ash=0, age=.95)
    y = P[1][1]
    g.box(w, m - .075, m + .075, y + .2, y + 1.0, -.17, -.03, ST, ash=0, age=1.0)
    g.box(w, m - .32, m + .30, y + .52, y + .68, -.17, -.03, ST, ash=0, age=1.0)


def aufsatz(g):
    """Glockenboden von 1949: Eckloggien mit hellen Betonstützen, dazwischen Bruchstein, Satteldach mit First von West nach Ost"""
    x0, x1, z0, z1 = -7.62, -1.86, 16.37, 22.12
    y0, tr, fi = KR, H(49.28), H(52.3)
    lo, ho = 1.62, H(48.15)                                  # Loggienbreite, Unterkante des Sturzes
    pf = .50
    zm = (z0 + z1) / 2
    R = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    for i, w in enumerate(seiten(R)):
        k = dict(ash=0, age=.30)
        for q in (0, 1):                                     # Stützen und Sturz der Eckloggien
            a, b = (0, pf) if q == 0 else (w.L - pf, w.L)
            g.box(w, a, b, y0, ho, -pf, 0, 'PutzLoggia', faces='flr', **k)
            a, b = (0, lo) if q == 0 else (w.L - lo, w.L)
            g.box(w, a, b, ho, ho + .32, -.35, .0, 'PutzLoggia', faces='fb', **k)
            a, b = (0, lo) if q == 0 else (w.L - lo, w.L)
            g.rect(w, a, b, ho + .32, tr, 0, BT, **STEIN)
        o = Op(w.L / 2, .86, H(46.3 if i in (0, 3) else 46.85), H(48.1 if i in (0, 3) else 47.25), 'arch' if i in (0, 3) else 'rect', n=8)
        g.fenster(w, o, dep=.5, mat=QT, glas=HO, holz=None, ash=0, age=.5)
        if i in (0, 3):
            for t in range(1, 4):
                g.box(w, o.a + o.w * t / 4 - .02, o.a + o.w * t / 4 + .02, o.y0, o.y1 + .1, -.3, -.26, 'Eisen', faces='flr', ash=0, age=.2)
        g.panel(w, lo, w.L - lo, y0, tr, [o], 0, BT, **STEIN)
        for a, d0, d1 in ((lo, -lo, 0), (w.L - lo, 0, -lo)):  # Wangen der Loggien
            v = Wand([w.xz(a, d0), w.xz(a, d1)]) if a == lo else Wand([w.xz(a, d0), w.xz(a, d1)])
            g.rect(v, 0, v.L, y0, tr, 0, BT, **STEIN)
        if i in (1, 3):
            P = [(-.0, tr), (w.L / 2, fi - .06), (w.L, tr)]
            giebelwand(g, w, P, tr, (), 0, BT, **STEIN)
            giebelkante(g, w, [(-.24, tr - .28), (w.L / 2, fi), (w.L + .24, tr - .28)], .10, .10, .12, ST, age=.9)
    for cx, sx in ((x0, 1), (x1, -1)):                       # Decken der Loggien
        for cz, sz in ((z0, 1), (z1, -1)):
            Q = [(cx, ho + .30, cz), (cx + sx * lo, ho + .30, cz), (cx + sx * lo, ho + .30, cz + sz * lo), (cx, ho + .30, cz + sz * lo)]
            g.poly('PutzLoggia', Q if sx * sz > 0 else Q[::-1], n=(0, -1, 0), ash=0, age=.6)
    f = (fi - tr) / ((z1 - z0) / 2)
    ue = .30
    for s in (-1, 1):
        ze = zm + s * ((z1 - z0) / 2 + ue)
        ye = tr - ue * f
        g.dach(D, [(x0 - .12, fi + .05, zm), (x1 + .12, fi + .05, zm), (x1 + .12, ye + .05, ze), (x0 - .12, ye + .05, ze)], ash=1, age=.35)
        v = Wand([(x0 - .12, ze), (x1 + .12, ze)] if s > 0 else [(x1 + .12, ze), (x0 - .12, ze)])
        g.rect(v, 0, v.L, ye - .10, ye + .05, 0, 'BlechDunkel', ash=0, age=.4)
        g.poly(HO, [(x0 - .12, ye - .08, ze), (x1 + .12, ye - .08, ze), (x1 + .12, tr - .02, zm + s * (z1 - z0) / 2), (x0 - .12, tr - .02, zm + s * (z1 - z0) / 2)][::s], n=(0, -1, 0), ash=0, age=.6)
    g.box(Wand([(x0 - .12, zm), (x1 + .12, zm)]), 0, x1 - x0 + .24, fi - .01, fi + .11, -.09, .09, 'BlechDunkel', faces='ftb', ash=0, age=.3)
    kreuz(g, (CX - .25, zm), fi + .05, fi + 1.75, .36, fi + 1.25, .075, .05, mat='Gold', quer='x')


def vermauerung(g):
    """Nordseite des Turms: heller, mit Abbruchsteinen geschlossener Anschluss des alten Schiffs, seitlich laufen Mauerstümpfe herunter"""
    z = Z0 - .42
    w = Wand([(1.6, z), (-9.75, z)])
    s = lambda x: 1.6 - x
    P = [(0, H(27.6)), (s(-1.2), H(31.9)), (s(-2.55), H(33.5)), (s(-2.95), H(34.2)), (s(-4.75), H(36.0)), (s(-6.75), H(34.4)), (s(-7.65), H(34.6)), (s(-8.45), H(33.6)), (s(-9.35), H(31.4)), (w.L, H(27.8))]
    giebelwand(g, w, P, H(19.0), (), 0, BG, ash=1, age=.35)
    for a, b in ((s(-2.3), s(-2.85)), (s(-7.2), s(-7.75))):
        g.box(w, a, b, H(19.0), float(np.interp((a + b) / 2, *zip(*P))) - .15, 0, .16, BG, faces='flrt', ash=1, age=.45)
    q = lambda t, y, d: punkt(w, t, y, d)
    for (a, ya), (b, yb) in zip(P[:-1], P[1:]):
        g.dach(BG, [q(a, ya, .03), q(b, yb, .03), q(b, yb, -.55), q(a, ya, -.55)], ash=0, age=.8)
        v = Wand([w.xz(b, -.5), w.xz(a, -.5)])
        g.rect(v, 0, v.L, H(19.0), min(ya, yb), 0, BG, ash=1, age=.5)
        if abs(ya - yb) > .02:
            t = [(b, min(ya, yb)), (a, min(ya, yb)), (a, ya) if ya > yb else (b, yb)]
            n = w.n[0]
            g.poly(BG, [q(e, y, -.5) for e, y in t], n=(-n[0], 0, -n[1]), ash=1, age=.5)
    v = Wand([w.xz(w.L, 0), w.xz(w.L, -.5)])
    g.rect(v, 0, v.L, H(19.0), P[-1][1], 0, BG, ash=1, age=.5)
    v = Wand([w.xz(0, -.5), w.xz(0, 0)])
    g.rect(v, 0, v.L, H(19.0), P[0][1], 0, BG, ash=1, age=.5)
    # ausgebrochene Mauerzahnung neben dem westlichen Pfeiler
    r = np.random.default_rng(5)
    y = UK
    while y < H(29.5):
        h = r.uniform(.22, .40)
        t = 1.25 * (1 - max(0, y - H(20)) / (H(29.5) - H(20))) * r.uniform(.6, 1.0) + .25
        v = Wand([(X0 - t, Z0 + .62), (X0, Z0 + .62)])
        g.box(v, 0, t, y, y + h, -.85, 0, BG, faces='flrt', ash=1, age=.4 + r.uniform(0, .3))
        y += h


# ---------------------------------------------------------------- Treppenhaus an der Ostseite des Turms
def treppenhaus(g):
    tr, fz, fy = H(25.95), 19.05, H(28.6)
    zv, xo = 21.6, 4.04
    w = Wand([(X1 + .0, zv), (2.55, zv)])
    m = 1.50 - X1
    tuer = Op(m, 1.04, 0.0, H(17.0), 'arch', n=12)
    fe = Op(m - .13, .56, H(19.05), H(20.32), 'arch', n=10)
    ni = Op(m + .08, 1.14, H(21.95), H(23.0), 'arch', n=12)
    g.fenster(w, tuer, dep=.35, mat=SP, glas=None, frame=[(.24, 0), (.24, .06), (.02, .06), (0, .0)], ash=0, age=.35)
    s = tuer.ss()
    g.rect(w, tuer.a, tuer.b, 0, tuer.y1, -.33, 'TorFrieden', ash=0, age=.3)
    g.between(w, s, np.full_like(s, tuer.y1), tuer.hi(s), -.33, GL, ash=0, age=0)
    g.box(w, tuer.a, tuer.b, tuer.y1 - .05, tuer.y1 + .05, -.33, -.22, 'TorFrieden', ash=0, age=.4)
    g.box(w, m - .025, m + .025, .03, tuer.y1, -.33, -.27, 'TorFrieden', ash=0, age=.4)
    gewaende(g, w, fe, rand=.17, vor=.05, rows=6)
    ns = ni.ss()
    g.between(w, ns, ni.lo(ns), ni.hi(ns), -.10, BT, ash=1, age=.3)
    g.sweep(ST, ni.contour(), [(.20, 0), (.20, .04), (0, .04), (0, -.10)], w=w, plane='v', caps=True, ash=0, age=.35)
    g.box(w, ni.a - .22, ni.b + .22, ni.y0 - .14, ni.y0, -.10, .08, ST, ash=0, age=.6)
    g.panel(w, 0, w.L, UK, tr, [tuer, fe, ni], 0, BT, **STEIN)
    quaderkante(g, w, w.L, .3, H(23.4), QT, -1)
    v = Wand([(2.55, zv), (xo, 19.25)])                       # unten abgeschrägte Ecke, darüber kragt das Obergeschoss aus
    ko = H(23.45)
    g.rect(v, 0, v.L, UK, ko, 0, BT, **STEIN)
    quaderkante(g, v, 0, .3, ko, QT, 1)
    a = Wand([(2.55, zv), (xo, zv)])
    g.rect(a, 0, a.L, ko, tr, 0, BT, **STEIN)
    g.poly('PutzGrau', [(2.55, ko, zv), (xo, ko, zv), (xo, ko, 19.25)], n=(0, -1, 0), ash=0, age=.8)
    o = Wand([(xo, zv), (xo, 16.4)])
    g.rect(o, 0, zv - 19.25, ko, tr, 0, BT, **STEIN)
    g.rect(o, zv - 19.25, o.L, UK, tr, 0, BT, **STEIN)
    f = (fy - tr) / (zv - fz)
    P = [(0, tr), (zv - fz, fy), (o.L, fy - f * (fz - 16.4))]
    giebelwand(g, o, P, tr, (), 0, BT, **STEIN)
    # zurückgesetzter Streifen zwischen Turmpfeiler und Treppenhaus
    e = .30
    g.dach(D, [(X1 - .02, fy, fz), (xo + e, fy, fz), (xo + e, tr - e * f, zv + e), (X1 - .02, tr - e * f, zv + e)], ash=1, age=.35)
    g.dach(D, [(X1 - .02, fy, fz), (xo + e, fy, fz), (xo + e, fy - f * (fz - 16.2), 16.2), (X1 - .02, fy - f * (fz - 16.2), 16.2)], ash=1, age=.35)
    rinne(g, (X1 + .1, zv + e), (xo + e, zv + e), tr - e * f)
    ortgang(g, [(xo + e, tr - e * f, zv + e), (xo + e, fy, fz), (xo + e, fy - f * (fz - 16.2), 16.2)], (1, 0, 0))
    fallrohr(g, (2.42, zv + .12), tr - e * f - .1, 0.05, (2.42, zv + e))
    for za, ya in ((zv + e, tr - e * f), (16.2, fy - f * (fz - 16.2))):      # Untersicht am Ortgang
        g.poly('PutzGrau', [(xo, ya - .10, za), (xo + e, ya - .10, za), (xo + e, fy - .10, fz), (xo, fy - .10, fz)], n=(0, -1, 0), ash=0, age=.7)
    g.sweep(ST, [(X1, zv), (2.55, zv), (xo, 19.25)], [(0, G1 - .30), (.08, G1 - .26), (.12, G1 - .12), (0, G1)], caps=True, ash=0, age=.75)
    n = Wand([(xo, 16.4), (X1, 16.4)])
    g.rect(n, 0, n.L, H(23.0), fy - f * (fz - 16.4), 0, BG, ash=1, age=.4)


def rinne(g, a, b, y, r=.075, mat='Zink'):
    """vorgehängte Dachrinne zwischen a und b, y = Traufkante"""
    w = Wand([a, b])
    if lmlib.GROB:
        g.box(w, 0, w.L, y - .12, y + .03, 0, .14, mat, faces='fbt', ash=0, age=.3)
        return
    P = [(r + r * math.cos(t), y + .01 + r * math.sin(t)) for t in np.radians(np.linspace(180, 360, 7))]
    g.sweep(mat, [(0, 0), (w.L, 0)], P + [(2 * r - .012, y + .012), (.012, y + .012)], w=w, caps=True, ash=0, age=.3)


def fallrohr(g, c, y1, y0, oben, mat='Zink', r=.05):
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    g.tube(mat, [(oben[0], y1 + .05, oben[1] + .05), (oben[0], y1 - .12, oben[1] + .03), (c[0], y1 - .45, c[1]), (c[0], y0 + .15, c[1]), (c[0], y0, c[1] + .08)], r, 7, ash=0, age=.3)
    g.grp = gr


def ortgang(g, P, n, h=.16, mat='BlechDunkel'):
    """schmale Blende an der Giebelkante der Dachfläche"""
    for a, b in zip(P[:-1], P[1:]):
        g.poly(mat, [a, b, (b[0], b[1] - h, b[2]), (a[0], a[1] - h, a[2])], n=n, ash=0, age=.4)


# ---------------------------------------------------------------- Notkirche
FX, FY = -1.2, H(27.9)                                       # First
XO, XW, TR = 5.92, -7.86, H(20.45)                           # Traufkanten Ost und West, Traufhöhe
ZS, ZN = 15.4, -8.65                                         # Schiff von Süden bis zum Beginn des Chors


def notkirche(g):
    fo, fw = (FY - TR) / (XO - FX), (FY - TR) / (FX - XW)
    k = dict(ash=1, age=.35)
    E = [(XO, -8.55), (4.25, -11.65), (.92, -14.10), (-4.55, -14.15), (-6.48, -12.55), (XW, -8.75)]      # Traufe des Chors
    sp = (FX, FY, -8.9)
    g.dach(D, [(FX, FY, ZS), (XO, TR, ZS), (XO, TR, E[0][1]), sp], **k)
    # Westseite: am Anbau läuft das Dach flacher weiter
    zb = 8.45
    g.dach(D, [(FX, FY, ZS), sp, (XW, TR, E[-1][1]), (XW, TR, zb)] + [(XW + .62, TR + .62 * fw, zb), (XW + .62, TR + .62 * fw, ZS)], **k)
    for a, b in zip(E[:-1], E[1:]):
        g.dach(D, [(a[0], TR, a[1]), (b[0], TR, b[1]), sp], **k)
    g.box(Wand([(FX, ZS), (FX, -8.9)]), 0, ZS + 8.9, FY - .02, FY + .09, -.10, .10, 'BlechDunkel', faces='ftb', ash=0, age=.3)
    for b in E:                                              # Grate
        g.tube('BlechDunkel', [sp, (b[0], TR + .02, b[1])], .05, 4, ash=0, age=.3)
    ta, xa = H(19.55), -10.28                                # Anbau: Traufe, Traufkante
    A = [(XW + .62, TR + .62 * fw, zb), (XW + .62, TR + .62 * fw, 15.95), (xa, ta, 15.95), (xa, ta, zb - .25), (XW + .62, TR + .62 * fw, zb - .25)]
    g.dach(D, [A[1], A[2], A[3], A[4]], **k)
    # Ostwand: alte Umfassungsmauer mit Blendfenstern, Gesims, darüber zurückgesetzt das hölzerne Fensterband
    w = Wand([(5.30, 15.85), (5.30, -4.0)])
    zu = lambda z: 15.85 - z
    ops = []
    for z in (-2.45, 1.70, 5.85, 10.0, 14.1):
        o = Op(zu(z), 1.36, H(15.05), H(16.32), 'arch', n=12)
        ops.append(o)
        s = o.ss()
        g.between(w, s, o.lo(s), o.hi(s), -.22, BO_, ash=1, age=.55)
        g.sweep(QO, o.contour(), [(.30, 0), (.30, .04), (.03, .05), (0, .0), (0, -.22)], w=w, plane='v', caps=True, ash=0, age=.45)
        g.box(w, o.a - .3, o.b + .3, o.y0 - .16, o.y0, -.2, .10, QO, ash=0, age=.7)
    g.panel(w, 0, w.L, UK, H(17.6), ops, 0, BO_, ash=1, age=.62)
    for z in (-.35, 3.8, 7.9, 12.05):
        s = zu(z)
        g.box(w, s - .24, s + .24, UK, H(17.55), 0, .20, QO, faces='flr', ash=1, age=.6)
    g.box(w, 0, w.L, UK, H(14.95), 0, .26, QO, faces='ft', ash=1, age=.7)
    g.sweep(QO, [(5.30, 15.85), (5.30, -4.0)], [(0, H(17.45)), (.10, H(17.52)), (.30, H(17.72)), (.30, H(17.88)), (.10, H(18.35)), (-.45, H(18.62))], caps=True, ash=0, age=.95)
    fensterband(g, Wand([(4.95, 15.4), (4.95, -4.0)]), H(18.5), H(20.95), 9)
    # Südgiebel des Schiffs, sichtbar im schmalen Streifen neben dem Treppenhaus des Turms
    s = Wand([(1.3, 15.84), (5.30, 15.84)])
    g.rect(s, 0, s.L, UK, H(18.4), 0, BN, ash=1, age=.4)
    g.poly('BlechDunkel', [(1.3, H(18.4), 15.84), (5.30, H(18.4), 15.84), (5.30, H(18.4), 15.40), (1.3, H(18.4), 15.40)], n=(0, 1, 0), ash=0, age=.4)
    s = Wand([(1.3, 15.41), (5.30, 15.41)])
    giebelwand(g, s, [(0, FY - (1.3 - FX) * fo - .03), (s.L, FY - (5.30 - FX) * fo - .03)], H(18.4), (), 0, BN, ash=1, age=.4)
    # Sakristeiseite: kurzes Wandstück zwischen Ruine und Schiff
    v = Wand([(4.95, -4.0), (4.95, -8.65), (3.75, -11.2), (.70, -13.55), (-4.35, -13.6), (-6.05, -12.2), (-7.2, -8.65)])
    g.rect(v, 0, v.L, UK, H(20.9), 0, BN, ash=1, age=.4)
    # Westwand mit Fensterband unter der Traufe
    w = Wand([(-7.2, -8.65), (-7.2, zb)])
    g.rect(w, 0, w.L, UK, H(19.45), 0, BN, ash=1, age=.35)
    g.box(w, 0, w.L, H(19.36), H(19.47), 0, .10, ST, faces='ftb', ash=0, age=.6)
    fensterband(g, Wand([(-7.14, -8.6), (-7.14, zb)]), H(19.45), H(20.95), 8)
    # Anbau: Bogentür links, vier Schlitze, Südseite verputzt
    w = Wand([(-9.88, zb), (-9.88, 15.83)])
    bo = H(15.95)
    t = Op(.98, 1.12, UK, H(17.85), 'arch', n=12)
    g.fenster(w, t, dep=.95, mat=BN, glas=None, ash=1, age=.45)
    g.rect(w, t.a, t.b, bo, t.top, -.9, HO, ash=0, age=.5)
    g.box(w, t.a, t.b, UK, bo + .03, -.95, .25, 'Granit', faces='ft', ash=0, age=.3)
    ops = [t]
    for s in (2.35, 3.52, 4.70, 5.88):
        o = Op(s, .30, H(18.0), H(18.82))
        ops.append(o)
        g.fenster(w, o, dep=.38, mat=BN, glas=GL, holz=None, ash=1, age=.45)
    yo = ta + .40 * (TR + .62 * fw - ta) / (XW + .62 - xa)
    g.panel(w, 0, w.L, UK, yo, ops, 0, BN, ash=1, age=.32)
    nx = Wand([(-7.2, zb), (-9.88, zb)])
    fa = (TR + .62 * fw - ta) / (XW + .62 - xa)
    yd = lambda x: ta + (x - xa) * fa
    giebelwand(g, nx, [(0, yd(-7.2) - .03), (nx.L, yd(-9.88) - .03)], UK, (), 0, BN, ash=1, age=.4)
    sw = Wand([(-9.88, 15.83), (-7.6, 15.83)])
    giebelwand(g, sw, [(0, yd(-9.88) + .12), (sw.L, yd(-7.6) + .12)], UK, (), 0, 'PutzGrauHell', ash=0, age=.35)
    g.sweep(ST, [(-.10, yd(-9.98) + .16), (sw.L, yd(-7.6) + .16)], [(.10, -.45), (.10, .10), (-.06, .10)], w=sw, plane='v', caps=True, ash=0, age=.6)
    # Rinnen, Kästen und Fallrohre
    rinne(g, (XO, ZS), (XO, E[0][1]), TR)
    rinne(g, (XW, E[-1][1]), (XW, zb - .25), TR)
    rinne(g, (xa, zb - .25), (xa, 15.95), ta)
    for a, b in zip(E[:-1], E[1:]):
        rinne(g, a, b, TR)
    for a, b, t in (((XO, ZS), (XO, E[0][1]), 4.95), ((XW, E[-1][1]), (XW, zb), -7.14)):
        q = 1 if t > 0 else -1
        g.poly(HO, [(a[0], TR - .02, a[1]), (b[0], TR - .02, b[1]), (t, TR + .0, b[1]), (t, TR + .0, a[1])], n=(0, -1, 0), ash=0, age=.5)
    for a, b in zip(E[:-1], E[1:]):
        c = lambda p: (FX + (p[0] - FX) * .86, TR, -5 + (p[1] + 5) * .90)
        g.poly(HO, [(a[0], TR - .02, a[1]), (b[0], TR - .02, b[1]), c(b), c(a)], n=(0, -1, 0), ash=0, age=.5)
    g.poly(HO, [(xa, ta - .02, zb - .25), (xa, ta - .02, 15.95), (-9.88, ta - .02, 15.95), (-9.88, ta - .02, zb - .25)], n=(0, -1, 0), ash=0, age=.5)


def fensterband(g, w, y0, y1, felder):
    """flache Fensterreihe zwischen dunklen Brettern"""
    g.rect(w, 0, w.L, y0, y1, -.06, HO, ash=0, age=.5)
    t = w.L / felder
    for i in range(felder):
        a, b = i * t + t * .16, (i + 1) * t - t * .16
        g.rect(w, a, b, y0 + .16, min(y0 + .92, y1 - .3), -.03, GL, ash=0, age=0)
        if lmlib.GROB:
            continue
        gr, g.grp = g.grp, 'nah'
        for s in np.linspace(a, b, 4):
            g.box(w, s - .03, s + .03, y0 + .12, min(y0 + .96, y1 - .26), -.05, .02, HO, faces='flr', ash=0, age=.3)
        for y in (y0 + .13, min(y0 + .92, y1 - .3)):
            g.box(w, a - .03, b + .03, y - .03, y + .03, -.05, .025, HO, faces='ftb', ash=0, age=.3)
        g.grp = gr


# ---------------------------------------------------------------- Ruinenmauer im Nordosten mit Flachbau dahinter
def ruine(g):
    xo, zn, zs, top, gu, so = 9.85, -24.05, -13.13, H(20.2), H(18.12), H(15.38)
    k = dict(ash=1, age=.34)
    w = Wand([(xo, zs), (xo, zn)])
    s = lambda z: zs - z
    ops = [Op(s(-15.55), 1.24, H(15.75), H(16.68), 'arch', n=14)]
    fr = [(.27, 0), (.27, .05), (.04, .05), (0, .0)]
    g.fenster(w, ops[0], dep=.38, mat=QO, glas='GlasRuine', holz='Eisen', cols=4, rows=5, bar=.02, rahmen=.03, frame=fr, ash=0, age=.25)
    for m in (-18.50, -21.60):
        for q in (-1, 1):
            o = Op(s(m) + q * .43, .70, H(15.9), H(16.95), 'arch', n=12)
            ops.append(o)
            g.fenster(w, o, dep=.38, mat=QO, glas='GlasRuine', holz='Eisen', cols=2, rows=5, bar=.02, rahmen=.03, ash=0, age=.25)
        # gemeinsamer heller Rahmen mit Überfangbogen
        b = Op(s(m), 2.12, H(15.9), H(16.82), 'arch', n=16)
        g.sweep(QO, b.contour(), [(.0, 0), (.0, .05), (-.22, .05), (-.22, 0)], w=w, plane='v', caps=True, ash=0, age=.25)
        g.box(w, s(m) - .075, s(m) + .075, H(15.9), H(17.0), 0, .05, QO, ash=0, age=.25)
        g.sweep(QO, [(s(m) - 1.3, 0), (s(m) + 1.3, 0)], [(0, H(15.42)), (.24, H(15.45)), (.24, H(15.52)), (.03, H(15.80))], w=w, caps=True, ash=0, age=.8)
    g.panel(w, 0, w.L, UK, gu, ops, 0, BO_, **k)
    g.rect(w, 0, w.L, gu, top, -.02, BO_, **k)
    lis = [(-12.95, -14.12), (-16.24, -17.32), (-19.32, -20.40), (-22.42, zn)]
    for i, (a, b) in enumerate(lis):
        a, b = max(0, s(a)), s(b)
        g.box(w, a, b, UK, gu - .2, 0, .24, BO_ if i in (0, 3) else QO, faces='flr', **k)
        if i in (0, 3):
            quaderkante(g, Wand([w.xz(0, .24), w.xz(w.L, .24)]), b, so, gu - .2, QO, -1, age=.3)
            quaderkante(g, Wand([w.xz(0, .24), w.xz(w.L, .24)]), a, so, gu - .2, QO, 1, age=.3)
        else:
            quaderkante(g, w, b, H(15.8), gu - .2, QO, 1, kurz=.10, lang=.26, age=.25)      # links schließt das Gewände an
        g.box(w, a + .02, b - .02, gu, top - .10, -.02, .13, QO if i in (1, 2) else BO_, faces='flrt', **k)
        if i in (0, 3):
            quaderkante(g, Wand([w.xz(0, .13), w.xz(w.L, .13)]), b - .02, gu + .05, top - .1, QO, -1, age=.3)
            quaderkante(g, Wand([w.xz(0, .13), w.xz(w.L, .13)]), a + .02, gu + .05, top - .1, QO, 1, age=.3)
    n = Wand([(xo, zn), (.40, zn)])                          # Nordwand: ein Fenster ist belegt, der Rest liegt hinter Büschen
    t = lambda x: xo - x
    f = Op(t(1.65), 1.2, H(16.5), H(17.45), 'arch', n=12)
    g.fenster(n, f, dep=.38, mat=QO, glas='GlasRuine', holz='Eisen', cols=4, rows=5, bar=.02, rahmen=.03, frame=fr, ash=0, age=.3)
    g.panel(n, 0, n.L, UK, gu, [f], 0, BO_, **k)
    g.rect(n, 0, n.L, gu, top, -.02, BO_, **k)
    for a, b in ((0, 1.6), (t(1.55) + 1.0, n.L)):
        g.box(n, a, b, UK, gu - .2, 0, .24, BO_, faces='flr', **k)
        g.box(n, a + .02, b, gu, top - .1, -.02, .13, BO_, faces='flrt', **k)
    quaderkante(g, Wand([n.xz(0, .24), n.xz(n.L, .24)]), 0, so, gu - .2, QO, 1, age=.3)
    sued = [(5.25, -9.84), (8.39, -9.84), (9.54, -11.27), (9.54, zs), (xo, zs)]
    v = Wand(sued)
    o = Op(v.L - .31 - .90, .74, H(15.95), H(16.95), 'arch', n=12)       # Blendfenster links neben der ersten Lisene
    q = o.ss()
    g.between(v, q, o.lo(q), o.hi(q), -.16, BO_, ash=1, age=.4)
    g.sweep(QO, o.contour(), [(.22, 0), (.22, .05), (.03, .05), (0, .0), (0, -.16)], w=v, plane='v', caps=True, ash=0, age=.25)
    e = Wand([(9.54, -11.27), (9.54, zs)])
    oe = Op(e.L - .90, .74, H(15.95), H(16.95), 'arch', n=12)
    g.panel(e, 0, e.L, UK, H(19.25), [oe], 0, BO_, **k)
    for a, b in zip(sued[:2], sued[1:3]):
        u = Wand([a, b])
        g.rect(u, 0, u.L, UK, H(19.25), 0, BO_, **k)
        if u.L > 1:
            quaderkante(g, u, u.L, so, H(19.2), QO, -1, age=.3)
    AU = sued + [(xo, zn), (.40, zn)]
    g.sweep(QO, AU, [(.36, UK), (.36, H(14.95)), (.30, H(15.0)), (.30, H(15.12)), (.02, so)], caps=True, ash=0, age=.75)
    g.sweep(QO, [(xo, zs + .1), (xo, zn), (.40, zn)], [(.24, gu - .22), (.32, gu - .16), (.40, gu - .04), (.40, gu + .02), (.13, gu + .10)], caps=True, ash=0, age=.9)
    g.sweep('BlechHell', [(xo, zs), (xo, zn), (.40, zn)], [(.17, top - .06), (.19, top - .02), (.19, top + .02), (-.62, top + .06), (-.62, top - .5)], caps=True, ash=0, age=.35)
    g.sweep('BlechHell', sued[:4], [(.08, H(19.2)), (.10, H(19.3)), (-.4, H(19.34))], caps=True, ash=0, age=.35)
    # Flachdach und die schlichten Rückwände
    da = H(19.32)
    g.poly('Dachbahn', [(5.2, da, -8.8), (5.4, da, -9.84), (8.39, da, -9.84), (9.54, da, -11.27), (9.54, da, zs), (xo - .55, da, zs), (xo - .55, da, zn + .55), (.40, da, zn + .55), (.40, da, -18.27),
                        (-1.27, da, -18.27), (-1.24, da, -14.74), (-3.03, da, -14.74), (-4.3, da, -13.5), (.7, da, -13.4), (3.8, da, -11.1), (5.0, da, -8.7)], n=(0, 1, 0), ash=0, age=.4)
    u = Wand([(.40, zn), (.40, -18.27), (-1.27, -18.27), (-1.24, -14.74), (-3.03, -14.74), (-4.33, -13.68)])
    g.rect(u, 0, u.L, UK, H(19.36), 0, BN, ash=1, age=.45)
    r = Wand([(-1.45, zn - .25), (-1.45, zn + .65), (.42, zn + .65)])     # Mauerstumpf, der nach Westen über die Ecke hinausläuft
    g.rect(r, 0, r.L, UK, H(20.0), 0, BO_, **k)
    r = Wand([(.42, zn + .65), (.42, zn - .25), (-1.45, zn - .25)])
    g.rect(r, 0, r.L, UK, H(20.0), 0, BO_, **k)
    g.dach(QO, [(-1.45, H(20.0), zn - .25), (.42, H(20.0), zn - .25), (.42, H(20.0), zn + .65), (-1.45, H(20.0), zn + .65)], ash=0, age=.9)
    # Schornstein mit heller Abdeckung, Höhe aus dem Oberflächenmodell
    c = (2.15, -18.2)
    for q in seiten(quadrat(*c, .62)):
        g.rect(q, 0, q.L, da - .1, H(23.0), 0, 'ZiegelSchlot', ash=1, age=.4)
    g.sweep('ZiegelSchlot', quadrat(*c, .62), [(0, H(22.55)), (.07, H(22.6)), (.07, H(22.95)), (0, H(23.0))], closed=True, ash=0, age=.5)
    g.sweep('BlechHell', quadrat(*c, .62), [(.0, H(23.0)), (.10, H(23.0)), (.10, H(23.07))], closed=True, ash=0, age=.2)
    g.poly('BlechHell', [(x, H(23.07), z) for x, z in quadrat(*c, .72)], n=(0, 1, 0), ash=0, age=.2)


def kollision(g):
    T = [(-9.0, 24.1), (-.3, 24.1), (-.3, 15.4), (-9.0, 15.4)]
    g.kol(T, UK, KR)
    g.kol([(-7.6, 22.1), (-1.9, 22.1), (-1.9, 16.4), (-7.6, 16.4)], KR, H(50.6))
    g.kol([(-1.3, 21.6), (2.55, 21.6), (4.04, 19.3), (4.04, 15.8), (-1.3, 15.8)], UK, H(26.5))
    g.kol([(-9.9, 15.85), (5.5, 15.85), (5.5, -9.0), (3.9, -11.3), (.7, -13.7), (-4.4, -13.7), (-6.2, -12.3), (-7.3, -8.7), (-7.3, 8.4), (-9.9, 8.4)], UK, H(23.0))
    g.kol([(5.2, -9.84), (8.39, -9.84), (9.6, -11.27), (9.95, -13.1), (9.95, -24.2), (-1.4, -24.3), (.4, -18.3), (-1.27, -18.3), (-1.3, -14.0)], UK, H(20.2))


def bau():
    g = Geo()
    schaft(g)
    portal(g)
    aufsatz(g)
    vermauerung(g)
    treppenhaus(g)
    notkirche(g)
    ruine(g)
    if not lmlib.GROB:
        kollision(g)
    return g


def umriss():
    """Umrissstufe ab 600 m: geschlossene Körper"""
    g = Geo()
    k, d = dict(ash=0, age=.55), dict(ash=0, age=.35)

    def koerper(P, y0, y1, mat, **q):
        for w in seiten(P):
            g.rect(w, 0, w.L, y0, y1, 0, mat, **(q or k))
        g.poly(mat, [(x, y1, z) for x, z in P], n=(0, 1, 0), **(q or k))
    koerper([(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0)], UK, KR - .5, BT)
    for i in range(4):
        w, m, pf = seite(i)
        for a, b in pf:
            for q in ((a, 0, a, .92), (a, .92, b, .92), (b, .92, b, 0)):
                v = Wand([w.xz(q[0], q[1]), w.xz(q[2], q[3])])
                g.rect(v, 0, v.L, UK, H(38.6), 0, QT, **k)
            g.dach(ST, [punkt(w, a, H(38.6), .92), punkt(w, b, H(38.6), .92), punkt(w, b, H(40.9), 0), punkt(w, a, H(40.9), 0)], ash=0, age=.9)
        for q in (-1, 1):
            g.rect(w, m + q * .84 - .64, m + q * .84 + .64, H(37.7), H(40.15), .05, HO, ash=0, age=.4)
        g.scheibe(w, m, H(42.6), [(1.0, .05), (0, .051)], 8, 'Zifferplatte', ash=0, age=.4)
    koerper([(X0 - .4, Z1 + .4), (X1 + .4, Z1 + .4), (X1 + .4, Z0 - .4), (X0 - .4, Z0 - .4)], KR - .5, KR, ST, ash=0, age=.85)
    x0, x1, z0, z1 = -7.62, -1.86, 16.37, 22.12
    tr, fi, zm = H(49.2), H(52.3), (z0 + z1) / 2
    koerper([(x0 + .5, z1 - .5), (x1 - .5, z1 - .5), (x1 - .5, z0 + .5), (x0 + .5, z0 + .5)], KR, tr, BT)
    for x in (x0, x1 - .5):
        for z in (z0, z1 - .5):
            koerper([(x, z + .5), (x + .5, z + .5), (x + .5, z), (x, z)], KR, tr, 'PutzLoggia', ash=0, age=.3)
    for w in seiten([(x0, z1), (x1, z1), (x1, z0), (x0, z0)]):
        g.rect(w, 0, w.L, H(48.2), tr, 0, 'PutzLoggia', ash=0, age=.4)
    for x, n in ((x0, -1), (x1, 1)):
        g.poly(BT, [(x, tr, z0), (x, tr, z1), (x, fi, zm)], n=(n, 0, 0), **k)
    for s in (-1, 1):
        g.dach(D, [(x0 - .1, fi, zm), (x1 + .1, fi, zm), (x1 + .1, tr - .4, zm + s * 3.2), (x0 - .1, tr - .4, zm + s * 3.2)], **d)
    alt, lmlib.GROB = lmlib.GROB, .3
    kreuz(g, (CX - .25, zm), fi, fi + 1.75, .36, fi + 1.25, .1, .1, mat='Gold', quer='x')
    lmlib.GROB = alt
    w = Wand([(1.6, Z0 - .42), (-9.75, Z0 - .42)])
    flaeche(g, w, [(0, H(20)), (w.L, H(20)), (w.L, H(27.8)), (10.1, H(33.6)), (6.3, H(36.0)), (2.8, H(32)), (0, H(27.6))], 0, BG, **k)
    v = Wand([(-9.75, Z0 + .1), (1.6, Z0 + .1)])
    flaeche(g, v, [(0, H(20)), (v.L, H(20)), (v.L, H(27.6)), (8.5, H(32)), (5.0, H(36.0)), (1.2, H(33.6)), (0, H(27.8))], 0, BG, **k)
    # Schiff, Anbau, Treppenhaus, Ruine
    koerper([(-7.2, 15.4), (5.3, 15.4), (5.3, -8.65), (.7, -13.6), (-4.4, -13.6), (-7.2, -8.65)], UK, TR, BN)
    E = [(XO, -8.55), (.92, -14.10), (-4.55, -14.15), (XW, -8.75)]
    sp = (FX, FY, -8.9)
    g.dach(D, [(FX, FY, ZS), (XO, TR, ZS), (XO, TR, E[0][1]), sp], **d)
    g.dach(D, [(FX, FY, ZS), (XW, TR, ZS), (XW, TR, E[-1][1]), sp], **d)
    for a, b in zip(E[:-1], E[1:]):
        g.dach(D, [(a[0], TR, a[1]), (b[0], TR, b[1]), sp], **d)
    g.rect(Wand([(-9.88, 8.45), (-9.88, 15.83)]), 0, 7.38, UK, H(19.6), 0, BN, **k)
    g.dach(D, [(-10.2, H(19.6), 8.3), (-10.2, H(19.6), 15.9), (-7.2, H(21.1), 15.9), (-7.2, H(21.1), 8.3)], **d)
    g.rect(Wand([(-9.88, 15.83), (-7.2, 15.83)]), 0, 2.68, UK, H(20.0), 0, 'PutzGrauHell', **k)
    koerper([(X1, 21.6), (4.04, 21.6), (4.04, 16.4), (X1, 16.4)], UK, H(25.8), BT)
    g.dach(D, [(X1, H(28.6), 19.05), (4.3, H(28.6), 19.05), (4.3, H(25.6), 21.9), (X1, H(25.6), 21.9)], **d)
    g.dach(D, [(X1, H(28.6), 19.05), (4.3, H(28.6), 19.05), (4.3, H(25.7), 16.2), (X1, H(25.7), 16.2)], **d)
    g.poly(BT, [(4.04, H(25.8), 21.6), (4.04, H(25.8), 16.4), (4.04, H(28.5), 19.05)], n=(1, 0, 0), **k)
    koerper([(-1.2, -13.7), (5.2, -9.84), (8.39, -9.84), (9.85, -12.0), (9.85, -24.05), (.4, -24.05)], UK, H(20.1), BO_, ash=0, age=.34)
    return g
