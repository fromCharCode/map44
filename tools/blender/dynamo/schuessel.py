"""Ränge des Rudolf-Harbig-Stadions: 38 Reihen (8 unter dem Umgang, 30 darüber), Mundlöcher, Gänge, Portale, Logen der Haupttribüne, Sitzplan"""
import numpy as np

from ring import *  # noqa: F401,F403
from ring import H, N, NO, NW, S, SO, SW, W
import ring as R

TIEF = 0.80
UMGANG, U0, U1 = 4.5, 6.4, 8.0          # Höhe des Umgangs, r von und bis
RUECK = 32.2                             # Vorderseite der Rückwand hinter der letzten Reihe
TASCHE = 12.8                            # Rückwand der Mundlöcher
WANDR = 17.5                             # Wand mit den Kiosken unter den Rängen
SITZ = 0.5
HAUPT_BIS = 19                           # die Haupttribüne endet nach elf Reihen an den Logen

SEKTION = {W: "west", SW: "sued", S: "sued", SO: "sued", H: "haupt", NO: "nord", N: "nord", NW: "nord"}


def rr(i):
    return TIEF * i if i < 8 else U1 + TIEF * (i - 8)


def ry(i):
    if i < 8:
        return 1.1 + 0.425 * i
    j = i - 8
    return 5.2 + 0.40 * j + 0.00155 * j * (j - 1)


OBEN = ry(37)


def grad(g):
    return np.radians(g)


class Bau:
    def __init__(self):
        self.t = {}
        self.sitze = []                                          # Sitzreihen für das Spiel
        self.spalte = 0
        self.bild = {}                                           # Sitzplan: (Spalte, Reihe) -> Farbe
        self.zahl = 0

    def netz(self, name):
        return self.t.setdefault(name, Netz())

    def rang(self, g):
        return self.netz("rang_%s_immer" % SEKTION[g.teil])

    def fein(self, g):
        return self.netz("fein_%s_fein" % SEKTION[g.teil])

    def koll(self, g):
        return self.netz("rang_%s_kollision" % SEKTION[g.teil])


def wangen(n, a, c, r0, r1, y0, y1, farbe):
    """Seiten einer Stufe, die höher liegt als die Reihe daneben. Ohne sie fiel bei schräger Sonne Licht durch den Spalt bis auf den Umgang"""
    for g, vz in ((a, -1), (c, 1)):
        R.fl(n, R.MAT, [g.p(r0, y0 - 0.05), g.p(r1, y0 - 0.05), g.p(r1, y1), g.p(r0, y1)], farbe, g.quer() * vz)


def reihen(b, a, c, i0, i1, tritt, stirn, halb=False, sockel=None, koll=True):
    """Stufen der Reihen i0 bis i1-1 zwischen zwei Grenzen. halb: zwei Stufen je Reihe (Gänge und Stehränge)"""
    n, k = b.rang(a), b.koll(a) if koll else None
    y = ry(i0 - 1) if sockel is None else sockel
    for i in range(i0, i1):
        r, yi = rr(i), ry(i)
        if yi - y > 0.02:
            R.band(n, a, c, (r, y), (r, yi), stirn, 1, koll=k)
        y = yi
        if halb and i < i1 - 1:
            m, ym = r + TIEF / 2, (yi + ry(i + 1)) / 2
            R.band(n, a, c, (r, yi), (m, yi), tritt, 1, koll=k)
            R.band(n, a, c, (m, yi), (m, ym), stirn, 1, koll=k)
            R.band(n, a, c, (m, ym), (r + TIEF, ym), tritt, 1, koll=k)
            wangen(n, a, c, m, r + TIEF, yi, ym, stirn)
            y = ym
        else:
            R.band(n, a, c, (r, yi), (r + TIEF, yi), tritt, 1, koll=k)


def gang(b, a, c, i0, i1, farbe=R.GELBSTUFE, unten=None, gelaender=True, mitte=False):
    """Treppengang: gelbe Halbstufen, für die Kollision eine Rampe über die Stufenkanten. unten: Höhe, von der drei Stufen heraufführen"""
    fl_ = 9
    reihen(b, a, c, i0, i1, R.f(farbe, R.STUFE, fl_), R.f([x * 0.84 for x in farbe], R.STUFE, fl_), True, unten if unten is not None else (ry(i0 - 1) if i0 else 0.0), koll=False)
    n, k = b.rang(a), b.koll(a)
    if unten is not None:
        h = (ry(i0) - unten) / 3
        for s in (1, 2):
            r = rr(i0) - 0.3 * (3 - s)
            R.band(n, a, c, (r, unten + h * (s - 1)), (r, unten + h * s), R.f([x * 0.84 for x in farbe], R.STUFE, fl_), 1)
            R.band(n, a, c, (r, unten + h * s), (r + 0.3, unten + h * s), R.f(farbe, R.STUFE, fl_), 1)
            wangen(n, a, c, r, r + 0.3, unten, unten + h * s, R.f([x * 0.84 for x in farbe], R.STUFE, fl_))
        R.band(None, a, c, (rr(i0) - 0.9, unten), (rr(i0), ry(i0)), None, 1, koll=k)
    for i in range(i0, i1 - 1):
        R.band(None, a, c, (rr(i), ry(i)), (rr(i + 1), ry(i + 1)), None, 1, koll=k)
    r, y = rr(i1 - 1), ry(i1 - 1)
    if i1 == 8:                                                    # oben schließt der Umgang an, auch davor liegt eine halbe Stufe
        ym = (y + UMGANG) / 2
        R.band(n, a, c, (r + TIEF / 2, y), (r + TIEF / 2, ym), R.f([x * 0.84 for x in farbe], R.STUFE, fl_), 1)
        R.band(n, a, c, (r + TIEF / 2, ym), (r + TIEF, ym), R.f(farbe, R.STUFE, fl_), 1)
        wangen(n, a, c, r + TIEF / 2, r + TIEF, y, ym, R.f([x * 0.84 for x in farbe], R.STUFE, fl_))
        R.band(None, a, c, (r, y), (r + TIEF, UMGANG), None, 1, koll=k)
    else:
        R.band(None, a, c, (r, y), (r + TIEF, y), None, 1, koll=k)
    if gelaender:
        fe = b.fein(a)
        zink = R.f(R.ZINK, R.LACK, 11)
        for g in ([a.plus(0.06), c.plus(-0.06)] if not mitte else [a.plus((c.d - a.d) / 2)]):
            i = i0
            while i + 3 < i1:                                      # Bügel über je drei Reihen, dazwischen kommt man in die Reihe
                P = [g.p(rr(i) + 0.15, ry(i)), g.p(rr(i) + 0.2, ry(i) + 0.92), g.p(rr(i + 2) + 0.4, ry(i + 2) + 1.0), g.p(rr(i + 2) + 0.45, ry(i + 2))]
                R.rohr(fe, P, 0.024, zink)
                i += 4


# --- Sitze -------------------------------------------------------------------------------------------------------------------------------------------
BUCHSTABEN = {
    "D": ["###########.", "############", "..##.....###", "..##......##", "..##......##", "..##......##", "..##......##", "..##......##", "..##.....###", "############", "###########."],
    "R": ["###########.", "############", "..##......##", "..##......##", "..##.....###", "###########.", "##########..", "..##...###..", "..##....###.", "#####....###", "#####....###"],
    "E": ["############", "############", "..##......##", "..##........", "..##..##....", "..######....", "..##..##....", "..##........", "..##......##", "############", "############"],
    "S": [".##########.", "############", "###......###", "###.........", "###########.", ".###########", "..........##", "..........##", "###......###", "############", ".##########."],
    "N": ["####....####", "#####...####", "..####...##.", "..#####..##.", "..##.###.##.", "..##.###.##.", "..##..#####.", "..##..#####.", "..##...####.", "#####...###.", "#####...###."],
}
SCHRIFTZUG = [("D", 35.5), ("R", 23.6), ("E", 11.7), ("S", -0.5), ("D", -12.3), ("E", -24.2), ("N", -36.1)]
_zufall = np.random.RandomState(1953)


def farbe_sitz(teil, i, p):
    """g gelb, s schwarz, r rot, w weiß. Untere Reihen nach vorn dichter schwarz, DRESDEN in der Westtribüne"""
    if i < 8:
        return "s" if _zufall.rand() < (0.80, 0.66, 0.48, 0.36, 0.27, 0.20, 0.14, 0.09)[i] else "g"
    j = i - 8
    if teil == W and 8 <= j < 19:
        for z, x in SCHRIFTZUG:
            s = int(np.floor((x + 3.0 - p[0]) / SITZ))              # von der Feldseite gelesen läuft die Schrift gegen x
            if 0 <= s < 12 and BUCHSTABEN[z][18 - j][s] == "#":
                return "s"
    if teil == S and 3 <= j < 28 and abs(p[2] - 11.8) < 8.4:
        # In der Südtribüne steht hier das Vereinswappen aus roten und weißen Sitzen. Geschützte Marke, deshalb nur drei Farbflächen
        x, y = abs(p[2] - 11.8), abs(j - 15.0)
        return "r" if x < 4.0 and y < 7.5 else ("w" if x < 5.0 and y < 9.5 else "s")
    return "g"


def sitzblock(b, name, a, c, i0, i1, rand=0.12, zeilen=None):
    """Sitzreihen zwischen zwei Grenzen: Liste für die Einzelsitze und ein Streifen je Reihe für die Ferne. zeilen: (r, y, Zeile im Sitzplan) statt der Rangreihen"""
    liste = zeilen or [(rr(i), ry(i), i) for i in range(i0, i1)]
    n = b.netz("sitz_%s_fern" % name)
    a, c = a.plus(rand), c.plus(-rand)
    breit = 0
    for r, y, i in liste:
        P, Q, L = R.zug(a, c, r + 0.52)
        m = int(np.floor(L[-1] / SITZ + 1e-6))
        if m < 1:
            continue
        breit = max(breit, m)
        frei = (L[-1] - m * SITZ) / 2
        reihe = ""
        for k in range(m):
            s = frei + (k + 0.5) * SITZ
            p = np.array([np.interp(s, L, P[:, x]) for x in range(3)])
            z = farbe_sitz(a.teil, i, p)
            reihe += z
            b.bild[(b.spalte + k, i)] = z
        b.zahl += m
        # je Stück des Linienzugs eine Folge gleich ausgerichteter Sitze, in den Ecken im Bogen
        b.sitze.append([name, round(y, 3), [[round(float(x), 3) for x in (q[0], q[2])] for q in P], [round(float(x), 3) for x in L], round(frei, 3), reihe])
        for k in range(len(P) - 1):
            s0, s1 = max(L[k], frei), min(L[k + 1], frei + m * SITZ)
            if s1 - s0 < 0.01:
                continue
            u0, u1 = b.spalte + (s0 - frei) / SITZ, b.spalte + (s1 - frei) / SITZ
            w0, w1 = [(s - L[k]) / (L[k + 1] - L[k]) for s in (s0, s1)]
            p0, p1 = P[k] + (P[k + 1] - P[k]) * w0, P[k] + (P[k + 1] - P[k]) * w1
            q0, q1 = Q[k] + (Q[k + 1] - Q[k]) * w0, Q[k] + (Q[k + 1] - Q[k]) * w1
            for (d0, h0, v0), (d1, h1, v1) in (((-0.24, 0.40, 0.0), (0.12, 0.42, 0.45)), ((0.12, 0.42, 0.45), (0.20, 0.80, 1.0))):
                e = [p0 + q0 * d0 + UP * (y + h0), p0 + q0 * d1 + UP * (y + h1), p1 + q1 * d1 + UP * (y + h1), p1 + q1 * d0 + UP * (y + h0)]
                n.vieleck("DynamoSitzreihe", e, [(v0, 0, 0, 1), (v1, 0, 0, 1), (v1, 0, 0, 1), (v0, 0, 0, 1)], [(u0, i), (u0, i), (u1, i), (u1, i)])
    b.spalte += breit + 2


# --- Aufbau ------------------------------------------------------------------------------------------------------------------------------------------
def achse_west(a):
    return G(W, a + R.HX)


def achse_haupt(a):
    return G(H, R.HX - a)


def achse_sued(z):
    return G(S, R.HZ - z)


def achse_nord(z):
    return G(N, z + R.HZ)


MUND = 3.5                                # halbe Breite eines Mundlochs mit beiden Treppen
EINHEIT = [achse_west(a) for a in (-47.4, -23.7, 0, 23.7, 47.4)] + [G(SW, grad(50))] + [achse_sued(z) for z in (23.7, 0, -23.7)] + [G(SO, grad(90), -3.75)]
EINHEIT += [G(NO, 0, 3.75)] + [achse_nord(z) for z in (-23.7, 0, 23.7)] + [G(NW, grad(50))]
TAFELTEXT = ["M", "N", "O", "P", "R", "S", "A", "B", "C", "D", "J", "K", "K", "K", "L"]
AUSGANG = [achse_haupt(a) for a in (24.0, 0.0, -24.0)]          # breite Ausgänge der Haupttribüne
GAENGE = [G(SW, grad(24)), G(SW, grad(76)), G(SO, grad(26)), G(SO, grad(52)), G(NO, grad(38)), G(NO, grad(64)), G(NW, grad(24)), G(NW, grad(76))]
PORTALE = [(GX(NO, 54.2), GX(NO, 57.9)), (GX(NW, 57.9), GX(NW, 54.2)), (GX(SW, 54.2), GX(SW, 57.9)), (GX(SO, 57.9), GX(SO, 54.2))]


def lage(g):
    return g.teil * 1000 + (g.at(16.0) if g.teil % 2 == 0 else np.degrees(g.at(16.0)) * 5)


def mitte(a, c):
    """Lage der Blockmitte auf dem Rundweg, auch über die Nahtstelle Nordwest/West hinweg"""
    P, _, L = R.zug(a, c, 16.0)
    x, _, z = (np.interp(L[-1] / 2, L, P[:, k]) for k in range(3))
    ex, ez = abs(x) - R.HX, abs(z) - R.HZ
    if ex <= 0:
        return W * 1000 + x + R.HX if z > 0 else H * 1000 + R.HX - x
    if ez <= 0:
        return S * 1000 + R.HZ - z if x > 0 else N * 1000 + z + R.HZ
    q = np.degrees(np.arctan2(ex, ez))
    t = (SW if z > 0 else SO) if x > 0 else (NW if z > 0 else NO)
    return t * 1000 + 5 * (q if t in (SW, NO) else 90 - q)


def stehplatz(a, c):
    """Stehränge: K-Block (Nordgerade) und der obere Gästeblock in der Südwestecke"""
    m = mitte(a, c)
    return "K" if N * 1000 - 40 <= m < N * 1000 + 100 else ("S" if SW * 1000 + 110 < m < SW * 1000 + 390 else "")


def gruppe(a, c):
    m = mitte(a, c)
    t = int(m // 1000)
    if t % 2:
        return "%s%d" % ({SW: "sw", SO: "so", NO: "no", NW: "nw"}[t], int(m % 1000 > 225))
    return "%s%d" % ({W: "w", S: "s", H: "h", N: "n"}[t], int((m % 1000) / (25.5 if t in (W, H) else 31.6)))


def wellenbrecher(b, a, c, i0, i1):
    """U-Bügel versetzt in jeder dritten Reihe"""
    n = b.fein(a)
    zink = R.f(R.ZINK, R.LACK, 11)
    for z, i in enumerate(range(i0 + 1, i1, 3)):
        r = rr(i) + 0.12
        P, _, L = R.zug(a, c, r)
        s = 1.0 + (1.8 if z % 2 else 0.0)
        while s + 2.4 < L[-1] - 0.6:
            q = [np.array([np.interp(x, L, P[:, k]) for k in range(3)]) + UP * ry(i) for x in (s, s + 2.4)]
            m = [q[0], q[0] + UP * 1.1, q[1] + UP * 1.1, q[1]]
            R.rohr(n, m, 0.03, zink)
            s += 3.7


def ober(b):
    """Oberer Rang: Blöcke zwischen Mundlöchern und Gängen"""
    beton, stirn = R.f(R.B_HELL, R.BETON, 10), R.f(R.B_MITTEL, R.BETON, 10)
    glieder = [("mund", g, g.plus(-MUND), g.plus(MUND), i) for i, g in enumerate(EINHEIT)] + [("aus", g, g.plus(-5.75), g.plus(5.75), i) for i, g in enumerate(AUSGANG)]
    glieder += [("gang", g, g.plus(-0.6), g.plus(0.6), 0) for g in GAENGE] + [("trenn", g, g, g, 0) for g in (G(H, 0), G(H, R.LANG[H]))]
    glieder.sort(key=lambda x: lage(x[1]))
    for k, (art, g, li, re, nr) in enumerate(glieder):
        haupt = g.teil == H and art == "aus"
        ende = HAUPT_BIS if haupt else 38
        if art == "mund":
            mundloch(b, g, nr, 2.3, 14, 38)
        elif art == "aus":
            mundloch(b, g, nr, 4.5, 14, ende, True)
        if art in ("mund", "aus"):
            w = 2.3 if art == "mund" else 4.5
            for p, q in ((li, li.plus(1.2 if art == "mund" else 1.25)), (re.plus(-1.2 if art == "mund" else -1.25), re)):
                gang(b, p, q, 8, ende, unten=UMGANG)
            steh = stehplatz(li, re)
            x, y = g.plus(-w), g.plus(w)
            reihen(b, x, y, 14, ende, beton, stirn, bool(steh), ry(13))
            if not steh:
                sitzblock(b, gruppe(li, re), x, y, 14, ende)
        elif art == "gang":
            gang(b, li, re, 8, 38, unten=UMGANG)
        a, c = re, glieder[(k + 1) % len(glieder)][2]
        if lage(c) - lage(a) < 1.0 and lage(c) > lage(a):
            continue
        h = H * 1000 < mitte(a, c) < H * 1000 + 102
        ende = HAUPT_BIS if h else 38
        steh = stehplatz(a, c)
        reihen(b, a, c, 8, ende, beton, stirn, bool(steh), UMGANG)
        if steh:
            wellenbrecher(b, a, c, 8, ende)
        else:
            sitzblock(b, gruppe(a, c), a, c, 8, ende)


def mundloch(b, g, nr, halb, i1, ende, breit=False):
    """Tasche im Rang mit schrägen Betonwangen, Tür und Tafel; dahinter der Durchgang zum äußeren Umgang"""
    n, k, fe = b.rang(g), b.koll(g), b.fein(g)
    bet, innen = R.f(R.B_HELL, R.BETON, 10), R.f(R.B_MITTEL, R.BETON, 5)
    oben = ry(i1) + 0.35
    for a, c in ((g.plus(-halb - 0.02), g.plus(-halb + 0.24)), (g.plus(halb - 0.24), g.plus(halb + 0.02))):
        R.wange(n, a, c, [(U1, UMGANG), (TASCHE + 0.3, UMGANG), (TASCHE + 0.3, oben + 0.55), (TASCHE - 0.6, oben + 0.55), (U1, UMGANG + 1.25)], bet, k)
    a, c = g.plus(-halb + 0.24), g.plus(halb - 0.24)
    tb = 1.2 if not breit else halb - 0.6
    ta, tc = g.plus(-tb), g.plus(tb)
    th = UMGANG + 2.35
    R.band(n, a, c, (U1, UMGANG), (TASCHE, UMGANG), R.f(R.B_MITTEL, R.BETON, 8), 1, koll=k)
    R.band(n, a, ta, (TASCHE, UMGANG), (TASCHE, th), bet, 1, koll=k)
    R.band(n, tc, c, (TASCHE, UMGANG), (TASCHE, th), bet, 1, koll=k)
    R.band(n, a, c, (TASCHE, th), (TASCHE, oben), bet, 1, koll=k)
    R.band(n, a, c, (TASCHE, oben), (TASCHE + 0.25, oben), bet, 1)
    R.band(n, a, c, (TASCHE + 0.25, ry(i1)), (TASCHE + 0.25, oben), bet, -1)
    if breit:
        # Glastüren zu den Räumen der Haupttribüne
        R.band(n, ta, tc, (TASCHE + 0.2, UMGANG), (TASCHE + 0.2, th), R.f((0.03, 0.034, 0.038), R.FENSTER, 4), 1, koll=k)
        rahmen = R.f(R.BLAUGRAU, R.LACK, 8)
        for s in np.linspace(-tb, tb, 7):
            R.balken(n, g.plus(s).p(TASCHE + 0.15, UMGANG), g.plus(s).p(TASCHE + 0.15, th), 0.08, 0.10, rahmen, g.quer())
        return
    # Tafel mit dem Blockbuchstaben, darunter ein gelber Streifen
    r = TASCHE - 0.05
    R.band(n, g.plus(-1.75), g.plus(1.75), (r, th + 0.28), (r, th + 1.05), R.f(R.SCHWARZ, R.TUCH, 10), 1)
    R.band(n, g.plus(-1.75), g.plus(1.75), (r, th + 0.10), (r, th + 0.28), R.f(R.GELB, R.TUCH, 10), 1)
    mitte = g.p(r - 0.03, th + 0.42)
    t = g.quer()
    R.text(b.netz("schrift_innen_fein"), TAFELTEXT[nr], mitte, t, UP, 0.48, R.WEISS, 0.35, mitte=True)
    # Durchgang
    wand, boden = R.f(R.B_MITTEL, R.BETON, 0), R.f(R.B_DUNKEL, R.BETON, 0)
    R.band(n, ta, tc, (TASCHE, UMGANG), (WANDR + 0.3, UMGANG), boden, 1, koll=k)
    R.band(n, ta, tc, (TASCHE, th), (WANDR + 0.3, th), wand, -1)
    for q, vz in ((ta, 1), (tc, -1)):
        p = [q.p(TASCHE, UMGANG), q.p(WANDR + 0.3, UMGANG), q.p(WANDR + 0.3, th), q.p(TASCHE, th)]
        R.fl(n, R.MAT, p, wand, q.quer() * vz)
        k.vieleck("Kollision", p)
    m = g.p((TASCHE + WANDR) / 2, th - 0.05)
    R.quader(n, m, (0.16, 0.06, 1.5), R.f((0.8, 0.8, 0.75), R.LEUCHTE, 0), g.quer())
    # Türflügel stehen offen an der Wand
    for q, vz in ((ta, 1), (tc, -1)):
        o = q.p(TASCHE + 0.75, UMGANG + 1.1) + q.quer() * 0.05 * vz
        R.quader(n, o, (0.05, 2.15, 1.15), R.f(R.GELB, R.LACK, 3), q.quer())
    fe.fuege(Netz())


def unter(b):
    """Unterer Rang mit Vorderwand, Umgang und den vier Portalen auf Feldhöhe"""
    beton, stirn = R.f(R.B_HELL, R.BETON, 11), R.f(R.B_MITTEL, R.BETON, 11)
    glieder = []
    for i, g in enumerate(EINHEIT):
        if g.teil in (W, S, N):
            glieder.append(("gang", g.plus(-1.2), g.plus(1.2)))
        elif g.teil == NW or g.teil == SW:
            glieder.append(("gang", G(g.teil, grad(58), -0.7), G(g.teil, grad(58), 0.7)))
    for t in (SO, NO):
        glieder.append(("gang", G(t, grad(45), -0.7), G(t, grad(45), 0.7)))
    for a in (36.0, 24.0, 12.0, 0.0, -12.0, -24.0, -36.0):
        g = achse_haupt(a)
        glieder.append(("gang", g.plus(-0.65), g.plus(0.65)))
    glieder += [("portal", a, c) for a, c in PORTALE]
    glieder.sort(key=lambda x: lage(x[1]))
    for k, (art, li, re) in enumerate(glieder):
        if art == "gang":
            gang(b, li, re, 0, 8, mitte=li.teil in (W, S, N), gelaender=True)
            tor(b, li, re)
        else:
            portal(b, li, re)
        a, c = re, glieder[(k + 1) % len(glieder)][1]
        steh = stehplatz(a, c) == "K"
        reihen(b, a, c, 0, 8, beton, stirn, steh, 0.9)
        vorderwand(b, a, c, steh)
        if steh:
            wellenbrecher(b, a, c, 0, 8)
        else:
            sitzblock(b, gruppe(a, c), a, c, 0, 8)
    # Umgang rundum, über die Portale hinweg
    for a, c in (((G(W, 0)), G(W, 102)), (G(SW, 0), G(SO, grad(90))), (G(H, 0), G(H, 102)), (G(NO, 0), G(NW, grad(90)))):
        n, k = b.rang(a), b.koll(a)
        R.band(n, a, c, (U0, ry(7)), (U0, UMGANG), stirn, 1, koll=k)
        R.band(n, a, c, (U0, UMGANG), (U1, UMGANG), R.f(R.B_MITTEL, R.BETON, 9), 1, koll=k)
    # Geländer vor dem Umgang, offen an den Gängen
    for k, (art, li, re) in enumerate(glieder):
        a, c = re, glieder[(k + 1) % len(glieder)][1]
        gelaender(b.fein(a), a, c, U0 + 0.06, UMGANG, 1.0, 11, b.koll(a))
        if art == "portal":
            gelaender(b.fein(li), li, re, U0 + 0.06, UMGANG, 1.0, 11, b.koll(li))
            for g in (li, re):
                R.fl(b.fein(g), R.STAB, [g.p(0.2, ry(0) + 0.9), g.p(U0, UMGANG + 0.9), g.p(U0, UMGANG + 1.0), g.p(0.2, ry(0) + 1.0)], (1, 0, 0, 1), g.quer())


def gelaender(n, a, c, r, y, h, flut=0, koll=None, fuss=0.08):
    """Stabgeländer: Füllung als Fläche mit gerechneten Stäben, Handlauf und Pfosten als Rohre"""
    P, _, L = R.zug(a, c, r)
    zink = R.f(R.ZINK, R.LACK, flut)
    for i in range(len(P) - 1):
        q = [P[i] + UP * (y + fuss), P[i + 1] + UP * (y + fuss), P[i + 1] + UP * (y + h), P[i] + UP * (y + h)]
        n.vieleck(R.STAB, q, (1, 0, flut / 15, 1), [(L[i], fuss), (L[i + 1], fuss), (L[i + 1], h), (L[i], h)])
        if koll is not None:
            koll.vieleck("Kollision", [P[i] + UP * y, P[i + 1] + UP * y, P[i + 1] + UP * (y + h), P[i] + UP * (y + h)])
    R.rohr(n, [p + UP * (y + h) for p in P], 0.026, zink)
    m = max(1, int(round(L[-1] / 2.0)))
    for s in np.linspace(0.03, L[-1] - 0.03, m + 1):
        p = np.array([np.interp(s, L, P[:, k]) for k in range(3)])
        R.balken(n, p + UP * y, p + UP * (y + h), 0.05, 0.05, zink, (0.3, 0, 1))


BANDEN = [(0.020, 0.030, 0.026), (0.60, 0.33, 0.015), (0.025, 0.025, 0.028), (0.42, 0.42, 0.41), (0.016, 0.055, 0.040), (0.14, 0.145, 0.15)]


def vorderwand(b, a, c, zaun):
    """Betonwand am Spielfeldrand mit neutralen Farbtafeln statt Werbung. Vor dem K-Block steht darauf der Gitterzaun"""
    n, k = b.rang(a), b.koll(a)
    R.kasten(n, a, c, -0.22, 0.0, -0.3, 1.78, R.f(R.B_HELL, R.BETON, 12), k)
    P, Q, L = R.zug(a, c, -0.25)
    x, z = 0.3, int(lage(a)) % 6
    while x < L[-1] - 1.0:
        e = min(x + (5.0 if z % 3 else 3.2), L[-1] - 0.3)
        s = [x] + [l for l in L if x < l < e] + [e]
        for s0, s1 in zip(s[:-1], s[1:]):
            p = [np.array([np.interp(t, L, P[:, i]) for i in range(3)]) for t in (s0, s1)]
            R.fl(n, R.MAT, [p[0] + UP * 0.12, p[1] + UP * 0.12, p[1] + UP * 1.02, p[0] + UP * 1.02], R.f(BANDEN[z % 6], R.TUCH, 12), -Q[0])
        x, z = e + 0.06, z + 1
    if zaun:
        gelaender(b.fein(a), a, c, -0.1, 1.78, 1.25, 12, k)


def tor(b, a, c):
    """Tür in der Vorderwand vor jedem Gang; vor der Haupttribüne in der Mitte offen, mit Stufen zum Spielfeld"""
    n, k = b.rang(a), b.koll(a)
    offen = a.teil == H and abs(a.at(0) - 50.35) < 0.1
    beton = R.f(R.B_HELL, R.BETON, 12)
    if offen:
        for s in range(5):
            r, y = -1.5 + 0.3 * s, 0.05 + 0.21 * (s + 1)
            R.band(n, a, c, (r, y - 0.21), (r, y), R.f([x * 0.84 for x in R.GELBSTUFE], R.STUFE, 12), 1)
            R.band(n, a, c, (r, y), (r + 0.3, y), R.f(R.GELBSTUFE, R.STUFE, 12), 1)
        R.band(None, a, c, (-1.75, 0.05), (0.0, 1.1), None, 1, koll=k)
        for g, d in ((a, -0.12), (c, 0.12)):
            R.wange(n, *sorted((g, g.plus(d)), key=lage), [(-1.5, -0.1), (0.0, -0.1), (0.0, 1.78), (-0.3, 1.78), (-1.5, 0.5)], beton, k)
        return
    R.kasten(n, a, c, -0.22, 0.0, -0.3, 1.1, beton, k)
    q = R.f((0.60, 0.33, 0.015), R.LACK, 12)
    m = a.plus((c.d - a.d) / 2)
    gelaender(b.fein(a), a, c, -0.1, 1.1, 1.0, 12, k)
    R.fl(n, R.MAT, [m.plus(-0.55).p(-0.24, 0.1), m.plus(0.55).p(-0.24, 0.1), m.plus(0.55).p(-0.24, 1.08), m.plus(-0.55).p(-0.24, 1.08)], q, -ort(m.teil, m.at(0), 0)[1])


def portal(b, a, c):
    """Einschnitt auf Feldhöhe zwischen Betonwangen. Nur der nordöstliche führt durch bis zur Lennéstraße (huelle.py), die übrigen schließt ein Tor"""
    n, k = b.rang(a), b.koll(a)
    bet = R.f(R.B_HELL, R.BETON, 10)
    profil = [(-0.22, -0.4), (U1 + 0.6, -0.4), (U1 + 0.6, UMGANG - 0.02), (U0, UMGANG - 0.02), (U0, ry(7) + 0.95), (0.4, 1.78), (-0.22, 1.78)]
    for p, q in ((a, a.plus(0.28)), (c.plus(-0.28), c)):
        R.wange(n, p, q, profil, bet, k)
    p, q = a.plus(0.28), c.plus(-0.28)
    sturz = 3.35
    R.band(n, p, q, (U0, sturz), (U0, ry(7)), bet, 1, koll=k)
    R.band(n, p, q, (U0, sturz), (U1 + 0.6, sturz), R.f(R.B_DUNKEL, R.BETON, 4), -1)
    R.band(n, p, q, (-0.22, 0.05), (U1 + 0.6, 0.05), R.f((0.13, 0.13, 0.128), R.ASPHALT, 8), 1, koll=k)
    m = p.plus(1.57).p(U0 + 0.7, sturz - 0.06)
    R.quader(n, m, (1.3, 0.06, 0.16), R.f((0.8, 0.8, 0.75), R.LEUCHTE, 0))
    if a.teil != NO:
        R.band(n, p, q, (U1 + 0.5, 0.05), (U1 + 0.5, sturz), R.f((0.05, 0.055, 0.06), R.LAMELLE, 5), 1, koll=k)


def rueckwand(b):
    """Betonwand hinter der letzten Reihe, in der Südtribüne mit gelbem Band; Untersicht und Rahmenbalken zeigt huelle.py"""
    for a, c in ((G(NO, 0), G(NW, grad(90))), (G(W, 0), G(W, 102)), (G(SW, 0), G(SO, grad(90)))):
        n, k = b.rang(a), b.koll(a)
        R.kasten(n, a, c, RUECK, RUECK + 0.3, OBEN - 0.6, OBEN + 1.35, R.f(R.B_HELL, R.BETON, 7), k)
        R.band(n, a, c, (rr(37) + TIEF, OBEN), (RUECK, OBEN), R.f(R.B_HELL, R.BETON, 7), 1, koll=k)
    a, c = G(SW, grad(76)), G(SO, grad(26))
    R.band(b.rang(a), a, c, (RUECK - 0.04, OBEN + 0.25), (RUECK - 0.04, OBEN + 1.2), R.f((0.50, 0.24, 0.020), R.TUCH, 7), 1)


def logen(b):
    """Haupttribüne über den Reihen: zwei Logengeschosse, gelbe Brüstung, darüber die weiße Blechwand, im südlichen Teil grau mit Fenstern"""
    n, k = b.netz("rang_haupt_immer"), b.netz("rang_haupt_kollision")
    a, c = G(H, 0.0), G(H, 102.0)
    r1 = rr(HAUPT_BIS - 1) + TIEF
    y1 = ry(HAUPT_BIS - 1)
    glas, grau, weiss = R.f((0.030, 0.034, 0.038), R.FENSTER, 5), R.f((0.055, 0.064, 0.075), R.LACK, 7), R.f((0.56, 0.56, 0.54), R.TRAPEZ, 7)
    R.band(n, a, c, (r1, y1), (r1 + 0.6, y1), R.f(R.B_MITTEL, R.BETON, 8), 1, koll=k)
    R.band(n, a, c, (r1 + 0.6, y1), (r1 + 0.6, y1 + 2.45), glas, 1, koll=k)
    # Balkon mit zwei Reihen Logensitzen
    yb = y1 + 2.55
    gelb = R.f((0.68, 0.46, 0.015), R.TUCH, 9)
    R.band(n, a, c, (r1 - 0.15, yb - 0.25), (r1 + 0.6, yb - 0.25), R.f(R.B_DUNKEL, R.BETON, 5), -1)
    R.band(n, a, c, (r1 - 0.15, yb - 0.25), (r1 - 0.15, yb + 0.85), gelb, 1, koll=k)
    R.band(n, a, c, (r1 - 0.15, yb + 0.85), (r1 - 0.03, yb + 0.85), gelb, 1)
    R.band(n, a, c, (r1 - 0.03, yb), (r1 - 0.03, yb + 0.85), gelb, -1)
    R.band(n, a, c, (r1 - 0.03, yb), (r1 + 1.0, yb), R.f(R.B_MITTEL, R.BETON, 8), 1)
    R.band(n, a, c, (r1 + 1.0, yb), (r1 + 1.0, yb + 0.35), R.f(R.B_MITTEL, R.BETON, 8), 1)
    R.band(n, a, c, (r1 + 1.0, yb + 0.35), (r1 + 2.9, yb + 0.35), R.f(R.B_MITTEL, R.BETON, 8), 1)
    for i in range(12):
        x, y = G(H, 1.0 + 8.35 * i), G(H, 1.0 + 8.35 * i + 7.6)
        sitzblock(b, gruppe(x, y), x, y, 0, 0, 0.1, [(r1 + 0.05, yb, 30), (r1 + 1.1, yb + 0.35, 31)])
    r2, y2 = r1 + 2.9, yb + 0.35
    R.band(n, a, c, (r2, y2), (r2, y2 + 2.5), glas, 1)
    R.band(n, a, c, (r2 - 0.12, y2 + 2.5), (r2 - 0.12, y2 + 3.35), grau, 1)
    R.band(n, a, c, (r2 - 0.12, y2 + 2.5), (r2, y2 + 2.5), grau, -1)
    # Pfosten der Verglasung: je Loge 8,35 m ein breiter Pfeiler, dazwischen schmale Rahmen
    for i in range(37):
        g = G(H, 0.9 + 100.2 * i / 36.0)
        dick = 0.42 if i % 3 == 0 else 0.09
        for r, y in ((r1 + 0.56, y1), (r2 - 0.04, y2)):
            R.balken(n, g.p(r, y), g.p(r, y + 2.5), dick, 0.12, grau, g.quer())
    # Türen zu den Sitzen: je Loge zwei, mit hellerem Rahmen und Querriegel
    tuer = R.f((0.13, 0.145, 0.16), R.LACK, 7)
    for i in range(12):
        for t in (3.1, 5.25):
            g0, g1 = G(H, 0.9 + 8.35 * i + t - 0.48), G(H, 0.9 + 8.35 * i + t + 0.48)
            for r, y in ((r1 + 0.56, y1), (r2 - 0.04, y2)):
                for g in (g0, g1):
                    R.balken(n, g.p(r, y), g.p(r, y + 2.42), 0.10, 0.10, tuer, g.quer())
                for h in (0.06, 2.05, 2.40):
                    R.balken(n, g0.p(r, y + h), g1.p(r, y + h), 0.08, 0.09, tuer)
    # Oberes Feld nach dem Foto: weißes Profilblech über die ganze Länge. In der südlichen Hälfte reicht es nur halb herunter, darunter sitzt ein
    # blaugraues Feld mit dem dritten Fensterband
    oben, y3 = 22.4, y2 + 3.35
    m, ym, rw = achse_haupt(2.0), y3 + (22.4 - y2 - 3.35) * 0.54, r2 - 0.12
    R.band(n, m, c, (rw, y3), (rw, oben), weiss, 1)
    R.band(n, a, m, (rw, ym), (rw, oben), weiss, 1)
    R.band(n, a, m, (rw, y3), (rw, ym), R.f((0.088, 0.100, 0.118), R.TAFELN, 7), 1)
    kante = R.f((0.20, 0.215, 0.23), R.LACK, 8)
    R.band(n, a, c, (rw - 0.07, y3 - 0.04), (rw - 0.07, y3 + 0.06), kante, 1)
    R.band(n, a, c, (rw - 0.07, y3 + 0.06), (rw, y3 + 0.06), kante, 1)
    R.band(n, a, m, (rw - 0.07, ym - 0.05), (rw - 0.07, ym + 0.05), kante, 1)
    R.band(n, a, m, (rw - 0.07, ym + 0.05), (rw, ym + 0.05), kante, 1)
    R.balken(n, m.p(rw - 0.03, y3), m.p(rw - 0.03, ym), 0.10, 0.08, kante, m.quer())
    # Stöße der Blechtafeln und Stützen davor, an denen die Binder auflagern
    for x in np.arange(-48.0, 49.0, 6.0):
        g = achse_haupt(x)
        R.balken(n, g.p(rw - 0.02, (y3 if x < 2 else ym) + 0.06), g.p(rw - 0.02, oben), 0.09, 0.05, R.f((0.40, 0.40, 0.385), R.LACK, 7), g.quer())
    # Fensterband in Gruppen: großes Feld, Türfeld, zwei schmale, dazwischen breite Pfeiler
    fh = (ym - y3) * 0.50
    fy = y3 + (ym - y3) * 0.24
    x0 = 6.0
    while x0 + 7.4 < 46.0:
        fa, fc = achse_haupt(x0 + 7.4), achse_haupt(x0)
        R.band(n, fa, fc, (rw - 0.03, fy), (rw - 0.03, fy + fh), glas, 1)
        for d in (0.0, 2.3, 3.3, 5.0, 7.4):
            g = achse_haupt(x0 + d)
            R.balken(n, g.p(rw - 0.06, fy - 0.04), g.p(rw - 0.06, fy + fh + 0.04), 0.10, 0.09, tuer, g.quer())
        for y in (fy - 0.03, fy + fh + 0.03):
            R.balken(n, fa.p(rw - 0.06, y), fc.p(rw - 0.06, y), 0.09, 0.08, tuer)
        x0 += 8.35
    # Seitenwände gegen die hohen Eckblöcke: Wange neben den Reihen, darüber geschlossene Wand
    for g, vz in ((a, 1), (c, -1)):
        x, y = sorted((g, g.plus(0.25 * vz)), key=lage)
        R.wange(n, x, y, [(U1, UMGANG), (r1 + 0.6, UMGANG), (r1 + 0.6, y1 + 1.35), (r1, y1 + 1.35), (U1, UMGANG + 1.6)], R.f(R.B_HELL, R.BETON, 10), k)
        R.wange(n, x, y, [(r1 + 0.5, UMGANG), (RUECK + 0.3, UMGANG), (RUECK + 0.3, y3), (r1 + 0.5, y3)], grau, k)
        R.wange(n, x, y, [(r2 - 0.1, y3), (RUECK + 0.3, y3), (RUECK + 0.3, oben), (r2 - 0.1, oben)], weiss)


def trennwaende(b):
    """Glaswände mit Stahlpfosten beiderseits des K-Blocks und des Gästeblocks"""
    for g in (G(NO, grad(64), 0.75), G(NW, grad(24), -0.75), G(SW, grad(24), 0.75), G(SW, grad(76), -0.75)):
        n, k = b.fein(g), b.koll(g)
        for i in range(8, 38, 3):
            j = min(i + 3, 37)
            p = [g.p(rr(i), ry(i)), g.p(rr(j), ry(j)), g.p(rr(j), ry(j) + 2.3), g.p(rr(i), ry(i) + 2.3)]
            n.vieleck(R.MASCHE, p, (1, 0, 10 / 15, 1), [(rr(i), 0), (rr(j), 0), (rr(j), 2.3), (rr(i), 2.3)])
            k.vieleck("Kollision", p)
            R.balken(n, p[0], p[3], 0.08, 0.08, R.f(R.ZINK, R.LACK, 10), g.quer())
            R.rohr(n, [p[3], p[2]], 0.03, R.f(R.ZINK, R.LACK, 10))


def sitzform(n):
    """Schalensitz mit hochgezogener Lehne, 36 Dreiecke; Ursprung auf der Stufe in Sitzmitte, Lehne nach +z"""
    prof = [(-0.225, 0.375), (-0.205, 0.425), (-0.02, 0.405), (0.11, 0.425), (0.155, 0.53), (0.185, 0.70), (0.215, 0.80)]
    seit = [(-0.215, 0.035), (-0.15, 0.0), (0.15, 0.0), (0.215, 0.035)]
    P = np.array([[v(x * (0.80 if i == 6 else 1.0), y + (h if i < 4 else 0.0), z - (h * 1.2 if i >= 4 else 0.0)) for x, h in seit] for i, (z, y) in enumerate(prof)])
    for i in range(len(prof) - 1):
        for j in range(3):
            q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]
            n.vieleck("DynamoSitz", q, (i / 6.0, 0, 0, 1), [(j / 3, i / 6), (j / 3, (i + 1) / 6), ((j + 1) / 3, (i + 1) / 6), ((j + 1) / 3, i / 6)])


def bauen():
    b = Bau()
    ober(b)
    unter(b)
    rueckwand(b)
    logen(b)
    trennwaende(b)
    sitzform(b.netz("sitzform_form"))
    return b
