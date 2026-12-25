"""Baukasten der Kirchen und Rathäuser in den Stadtteilen: Turmschäfte, Helme, Laternen, Spitzbogenfenster, Strebepfeiler, Schallfenster.

Aufgesetzt auf tools/blender/landmarks/lmlib.py (Wandraum s, y, d; Vertexfarbe R Verdeckung, G Fugen, B Alter, A Anstrahlung). Reines numpy.
Rahmen je Bau: Mitte des Umrisses, x nach der Längsachse, z rechts davon, y = Höhe über dem Boden an der Kirche.
"""
import lmlib
from lmlib import *



def umrissstufe(mod):
    """Netze der Umrissstufe ab 600 m aus mod.umriss(), ohne Unterteilung großer Flächen"""
    alt, lmlib.RASTER = lmlib.RASTER, 1e9
    try:
        return mod.umriss().merge()
    finally:
        lmlib.RASTER = alt


# ---------------------------------------------------------------- Grundlagen
class Geo(lmlib.Geo):
    def rect(self, w, s0, s1, y0, y1, d=0.0, mat='Stone', **k):
        """wie lmlib, aber an den Ecken eines geknickten Grundrisses in einzelne Wandflächen geteilt"""
        if w.glatt or len(w.t) < 2:
            return super().rect(w, s0, s1, y0, y1, d, mat, **k)
        for i in range(len(w.t)):
            a, b = max(s0, w.c[i]), min(s1, w.c[i + 1])
            if b - a > 1e-4:
                super().rect(Wand([tuple(w.p[i]), tuple(w.p[i + 1])]), a - w.c[i], b - w.c[i], y0, y1, d, mat, **k)

    def _panel_gestapelt(self, w, s0, s1, y0, y1, ops, d, mat, **k):
        """wie lmlib, aber auf den Sehnen des Öffnungsumrisses, sonst klaffen Haarspalte zur Laibung"""
        giebelwand(self, w, [(s0, y1), (s1, y1)], y0, ops, d, mat, **k)

    def fenster(self, w, op, dep=.45, d=0.0, *a, **k):
        """wie lmlib, aber in der Weitstufe nie hinter der dort geschlossenen Wand"""
        super().fenster(w, op, dep, max(d, 0.0) if lmlib.FLACH else d, *a, **k)


def spiegeln(ziel, h):
    """Teil h an der Längsachse gespiegelt (z -> -z) an ziel anfügen"""
    for k, L in h.ch.items():
        for V, N, U, C, F in L:
            ziel.ch.setdefault(k, []).append((V * [1, 1, -1], N * [1, 1, -1], U * [-1, 1], C.copy(), F[:, ::-1]))
    for i, (nm, p, yaw, s) in enumerate(h.inst):
        if i in h.figmat:
            ziel.figmat[len(ziel.inst)] = h.figmat[i]
        ziel.inst.append((nm, (p[0], p[1], -p[2]), math.pi - yaw, s))
    for i in range(0, len(h.col), 3):
        ziel.col += [(p[0], p[1], -p[2]) for p in (h.col[i], h.col[i + 2], h.col[i + 1])]


def anfuegen(ziel, h):
    for k, L in h.ch.items():
        ziel.ch.setdefault(k, []).extend(L)
    for i, e in enumerate(h.inst):
        if i in h.figmat:
            ziel.figmat[len(ziel.inst)] = h.figmat[i]
        ziel.inst.append(e)
    ziel.col += h.col


def altersverlauf(g, mat, stufen):
    """Alterswert aller bisherigen Flächen des Werkstoffs nach der Höhe verschieben: stufen = [(y, Zuschlag)]"""
    y, d = zip(*stufen)
    for (gr, m), L in g.ch.items():
        if m == mat:
            for t in L:
                t[3][:, 2] = np.clip(t[3][:, 2] + np.interp(t[0][:, 1], y, d), 0, 1)


def ohne_entartete(g):
    """Dreiecke ohne Fläche entfernen (Spitzen von Drehkörpern, zusammenfallende Ecken)"""
    for L in g.ch.values():
        for i, (V, N, U, C, F) in enumerate(L):
            a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
            if (a < 1e-7).any():
                L[i] = (V, N, U, C, F[a >= 1e-7])


def farbbild(g, mat, f):
    """Alterswert aller Flächen des Werkstoffs um f(Ort, Normale) verschieben, Felder je n x 3. Für Himmelsseiten und Verläufe, die Fotos zeigen"""
    for (gr, m), L in g.ch.items():
        if m == mat:
            for t in L:
                t[3][:, 2] = np.clip(t[3][:, 2] + f(t[0], t[1]), 0, 1)


def quadrat(cx, cz, a, b=None):
    """Rechteck, Laufrichtung wie bei Wand: Süd-, Ost-, Nord-, Westseite"""
    b = a if b is None else b
    return [(cx - a, cz + b), (cx + a, cz + b), (cx + a, cz - b), (cx - a, cz - b)]


def regel(g, mat, A, B, weich=True, teile=1, **k):
    """Regelfläche zwischen zwei gleich langen Raumlinien A (unten) und B (oben), Normale nach außen oben; weich = runde Fläche"""
    A, B = np.array(A, float), np.array(B, float)
    f = np.linspace(0, 1, teile + 1)[None, :, None]
    V = A[:, None] * (1 - f) + B[:, None] * f
    du = np.gradient(V, axis=0)
    du = np.where(np.linalg.norm(du, axis=-1, keepdims=True) < 1e-6, du[:, :1], du)
    N = np.cross(du, (B - A)[:, None])
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True))
    s = np.sign((N[..., 1]).sum()) or 1.0
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))])
    h = np.linalg.norm(B - A, axis=1)[:, None] * f[..., 0]
    UV = np.stack([np.repeat(u[:, None], teile + 1, 1), h], -1)
    if weich:
        g.grid(mat, V, N * s, UV, **k)
        return
    for i in range(len(A) - 1):
        q = V[i:i + 2]
        n = np.cross(q[1, 0] - q[0, 0], q[0, -1] - q[0, 0] + q[1, -1] - q[1, 0])
        n = n / max(1e-9, np.linalg.norm(n))
        g.grid(mat, q, np.repeat(np.repeat((n * (1 if n[1] >= 0 else -1))[None, None], 2, 0), teile + 1, 1), UV[i:i + 2], **k)


def dach_ring(g, mat, ringe, **k):
    """Dachkörper zwischen Ringen [(Punkte, y)] gleicher Punktzahl, der letzte Ring darf ein Punkt sein: Zelt, Walm, Knickhelm, Spitzhelm"""
    for (A, ya), (B, yb) in zip(ringe[:-1], ringe[1:]):
        B = list(B) if len(B) == len(A) else [B[0]] * len(A)
        for i in range(len(A)):
            j = (i + 1) % len(A)
            q = [(A[i][0], ya, A[i][1]), (A[j][0], ya, A[j][1]), (B[j][0], yb, B[j][1]), (B[i][0], yb, B[i][1])]
            q = [p for n, p in enumerate(q) if math.dist(p, q[n - 1]) > 1e-4]
            if len(q) > 2:
                g.dach(mat, q, **k)


def feld(g, w, op, tief, mat, d=0.0, **k):
    """flache Rücklage: Laibung und Grund aus demselben Stein"""
    if lmlib.FLACH:
        op.flach = True
        return
    g.sweep(mat, op.contour(w.ds) + [(op.a, op.y0)], [(0, d), (0, d - tief)], w=w, plane='v', **dict(k, ash=0))
    s = op.ss(w.ds)
    g.between(w, s, op.lo(s), op.hi(s), d - tief, mat, **k)


class Spitz(Op):
    """Spitzbogen: Kreisbögen mit Halbmesser r = q * Breite, Kämpfer bei y1"""

    def __init__(self, c, w, y0, y1, q=1.0, n=12):
        super().__init__(c, w, y0, y1, 'arch', n=n)
        self.q = q
        self.rise = math.sqrt(max(0, (q * w) ** 2 - (q * w - w / 2) ** 2))
        self.top = y1 + self.rise

    def ss(self, ds=1e9):
        n = max(2, (min(self.n, 6) if lmlib.GROB else self.n) // 2)
        r = self.q * self.w
        a = np.linspace(0, math.acos((r - self.w / 2) / r), n + 1)
        x = self.a + r - r * np.cos(a)
        return np.concatenate([x, 2 * self.c - x[::-1][1:]])

    def hi(self, s):
        x = np.abs(np.asarray(s, float) - self.c)
        r = self.q * self.w
        return self.y1 + np.sqrt(np.maximum(0, r * r - (r - self.w / 2 + x) ** 2))

    def half(self, y):
        if y <= self.y1:
            return self.w / 2
        r = self.q * self.w
        return max(0, math.sqrt(max(0, r * r - (y - self.y1) ** 2)) - r + self.w / 2)


def masswerk(g, w, op, bahnen=2, dep=.4, d=0.0, r=.07, mat='Stone', kreis=True, **k):
    """Pfosten, Bögen je Bahn und Kreis im Zwickel als Rundstäbe vor der Scheibe"""
    if lmlib.FLACH:
        return
    z = d - dep + .06
    P = lambda s, y: tuple(w.map(np.array([s]), np.array([y]), np.array([z]))[0])
    b = op.w / bahnen
    ky = op.y1 - (.15 * op.w if kreis else 0)
    for i in range(1, bahnen):
        s = op.a + b * i
        g.tube(mat, [P(s, op.y0), P(s, ky)], r, 6, **k)
    for i in range(bahnen):
        u = Spitz(op.a + b * (i + .5), b, op.y0, ky) if isinstance(op, Spitz) else Op(op.a + b * (i + .5), b, op.y0, ky, 'arch')
        s = u.ss()
        g.tube(mat, [P(a, y) for a, y in zip(s, u.hi(s))], r * .85, 6, **k)
    if kreis and bahnen > 1:
        m = ky + b * .87 + (op.top - ky - b * .87) * .42
        q = min(op.half(m), op.w * .26) - r
        g.tube(mat, [P(op.c + q * math.cos(a), m + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], r * .85, 6, **k)


def strebe(g, w, s, b, stufen, mat='Stone', **k):
    """Strebepfeiler: stufen = [(y0, y1, Vorsprung)], dazwischen Wasserschläge unter 50 Grad"""
    for i, (y0, y1, p) in enumerate(stufen):
        g.sweep(mat, [(s - b / 2, 0), (s - b / 2, p), (s + b / 2, p), (s + b / 2, 0)], [(0, y0), (0, y1)], w=w, **k)
        q = stufen[i + 1][2] if i + 1 < len(stufen) else 0.0
        h = (p - q) * 1.2
        kk = dict(k, ash=0)
        a, b_ = s - b / 2, s + b / 2
        V = lambda *t: [tuple(x) for x in w.map(np.array([u[0] for u in t]), np.array([u[1] for u in t]), np.array([u[2] for u in t]))]
        g.dach(mat, V((a, y1, p + .05), (b_, y1, p + .05), (b_, y1 + h, q), (a, y1 + h, q)), **kk)
        g.rect(w, a, b_, y1 - .07, y1, p + .05, mat, **kk)                       # Tropfkante mit Untersicht
        g.poly(mat, V((a, y1 - .07, p), (b_, y1 - .07, p), (b_, y1 - .07, p + .05), (a, y1 - .07, p + .05)), n=(0, -1, 0), **kk)
        for t in (a, b_):
            n = w.t[0] * (1 if t == b_ else -1)
            g.poly(mat, V((t, y1 - .07, p), (t, y1 - .07, p + .05), (t, y1, p + .05), (t, y1 + h, q), (t, y1, q), (t, y1, p)), n=(n[0], 0, n[1]), **kk)


# ---------------------------------------------------------------- Kuppeln, Laternen
def bahnprofil(prof, stufe=.07):
    """Haubenprofil [(r, y)] aus Steinschichten: jede Schicht steht unten um stufe über die nächste vor"""
    if lmlib.GROB:
        return list(prof)
    out = [prof[0]]
    for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
        out += [(r1 + stufe, y1 - .01), (r1, y1)]
    return out


def rohrende(g, mat, a, b, r, n=6, **k):
    """Deckel am Ende b eines Rohrs, das von a kommt"""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    u = np.cross(t, [0, 1, 0])
    u /= max(1e-9, np.linalg.norm(u))
    v = np.cross(t, u)
    g.poly(mat, [tuple(b + r * (u * math.cos(w) + v * math.sin(w))) for w in np.arange(n) * 2 * math.pi / n], n=t, **k)


def fernprofil(g, mat, c, prof, segs=8, **k):
    """Drehkörper der Weitstufe ohne die Vergröberung aus lmlib, die Kuppeln und Zapfen zu Kegeln einebnet"""
    alt, lmlib.GROB = lmlib.GROB, 0
    g.lathe(mat, c, prof, segs, 22.5, 382.5, **k)
    lmlib.GROB = alt


def rippe(g, mat, c, a, prof, b, tief=.9, innen=None, **k):
    """Steinrippe der Breite b in Richtung a (Grad): prof = Außenkante [(r, y)] von unten nach oben, Wangen reichen waagerecht um tief nach
    innen oder bis zum Halbmesser innen"""
    A = np.array(_strecken_(prof) if lmlib.GROB else prof, float)
    a = math.radians(a)
    o, q = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    X = lambda r, y, s: np.stack([c[0] + o[0] * r + q[0] * s, y, c[1] + o[1] * r + q[1] * s], -1)
    I = np.maximum(.05, A[:, 0] - tief) if innen is None else np.full(len(A), float(innen))
    for (r0, y0), (r1, y1), i0, i1 in zip(A[:-1], A[1:], I[:-1], I[1:]):
        l = math.hypot(r1 - r0, y1 - y0)
        if l < 1e-5:
            continue
        n = np.array([o[0] * (y1 - y0), r0 - r1, o[1] * (y1 - y0)]) / l
        V = np.stack([X(np.array([r0, r1]), np.array([y0, y1]), s * b / 2) for s in (-1, 1)])
        g.grid(mat, V, np.broadcast_to(n, V.shape), np.array([[[-b / 2, y0], [-b / 2, y0 + l]], [[b / 2, y0], [b / 2, y0 + l]]]), **k)
        if lmlib.FLACH or abs(y1 - y0) < 1e-5:
            continue
        for s in (-1, 1):
            V = np.stack([X(np.array([i0, i1]), np.array([y0, y1]), s * b / 2), X(np.array([r0, r1]), np.array([y0, y1]), s * b / 2)])
            g.grid(mat, V, np.broadcast_to(np.array([q[0] * s, 0, q[1] * s]), V.shape), np.array([[[i0, y0], [i1, y1]], [[r0, y0], [r1, y1]]]), **k)


def rolle(g, mat, c, a, r, y, R, b, **k):
    """eingerolltes Blatt oder Knollen: liegende Walze am Halbmesser r, Achse quer zur Richtung a (Grad)"""
    a = math.radians(a)
    o = np.array([math.cos(a), math.sin(a)])
    for s in (-1, 1):
        w = Wand([(c[0] - o[0] * 9 * s, c[1] - o[1] * 9 * s), (c[0] + o[0] * 9 * s, c[1] + o[1] * 9 * s)])
        g.scheibe(w, 9 + r * s, y, [(R, 0), (R, b / 2 - .04), (R * .8, b / 2), (R * .35, b / 2 - .05), (0, b / 2)] if not lmlib.GROB else [(R, 0), (R, b / 2), (0, b / 2)], 10 if not lmlib.GROB else 6, mat, **k)


def _strecken_(p):
    return lmlib._strecken(np.array(p, float), lmlib.GROB * .8)


def kopf(g, w, s, y, r, aus, mat='Stone', **k):
    """kleiner Maskenkopf: Kragstein mit rundem Kopf davor"""
    if lmlib.GROB > .2:
        return
    k.setdefault('ash', 0)
    g.box(w, s - r * .8, s + r * .8, y - r * .5, y + r * .7, 0, aus - r * .6, mat, **k)
    if not lmlib.GROB:
        V = lambda R, h: [(R * math.cos(t), h + R * math.sin(t) * 1.25) for t in np.linspace(-math.pi / 2, math.pi / 2, 6)]
        g.lathe(mat, (s, aus - r * .55), V(r, y), 8, w=w, **k)
        g.box(w, s - r * .28, s + r * .28, y - r * .35, y + r * .35, aus - .02, aus + r * .62, mat, c=r * .15, **k)


def laterne(g, c, m, mat, **k):
    """Offene Glockenlaterne: vier gebogene Seiten mit Brüstung und je zwei Säulen zwischen vier Eckpfeilern auf den Diagonalen, darüber eine
    Steinkuppel, deren Rippen die Eckpfeiler fortsetzen. m: rt Halbmesser der Trommel, rp und bp Außenflucht und halbe Breite der Eckpfeiler,
    y0 Fuß, y1 Brüstung der Seitenschlitze, y2 Brüstung der Mitte (halbe Breite bs), y3 Öffnung oben, y4 Kuppelfuß, kuppel [(r, y)],
    kappe (Ausladung, y unten, y oben) der Rippe, saeule (Abstand, Halbmesser), schulter (halbe Schaftbreite, y unten, y oben), koepfe y der Masken"""
    rt, rp, bp = m['rt'], m['rp'], m['bp']
    al = 45 - math.degrees(math.asin(bp / rt)) + 1.5
    grob = lmlib.GROB > 0
    ks = dict(k, ash=0)
    for f in (0, 90, 180, 270):
        w = Wand(bogen(c[0], c[1], rt, f + al, f - al, 10), glatt=True, ds=.8)
        h = w.L / 2
        g.rect(w, 0, w.L, m['y0'], m['y1'], 0, mat, **k)
        if m['y2'] > m['y1'] + .05:
            g.box(w, h - m['bs'], h + m['bs'], m['y1'], m['y2'], -.35, 0, mat, faces='flrt', **k)
        if not grob:                                          # Reliefplatte der Brüstung
            a, b = max(m['y1'], m['y2'] - 1.35) if m['y2'] > m['y1'] + .05 else m['y1'] - 1.15, m['y2'] - .10
            g.box(w, h - m['bs'] * .62, h + m['bs'] * .62, a, b, 0, .05, mat, faces='flrtb', **ks)
            gr, g.grp = g.grp, 'nah'
            for i in range(3):
                for e in range(2):
                    g.scheibe(w, h + (i - 1) * m['bs'] * .38, a + (b - a) * (.30 + .42 * e), [(.17, .05), (.15, .09), (.07, .075), (0, .10)], 7, mat, **ks)
            g.grp = gr
        g.rect(w, 0, w.L, m['y3'], m['y4'], .04, mat, **ks)
        if not lmlib.FLACH:
            g.sweep(mat, [(0, 0), (w.L, 0)], [(-.55, m['y3'] + .02), (.04, m['y3'])], w=w, **ks)
            r = Wand([w.xz(s, -.50) for s in np.linspace(w.L, 0, 11)], glatt=True, ds=.8)
            g.rect(r, 0, r.L, m['y3'] + .03, m['y4'], 0, mat, **ks)
            r = Wand([w.xz(s, -.35) for s in np.linspace(w.L, 0, 7)], glatt=True, ds=1.2)
            g.rect(r, 0, r.L, m['y1'] - .5, m['y1'], 0, mat, **ks)
            g.sweep(mat, [(0, 0), (w.L, 0)], [(.0, m['y1']), (-.36, m['y1'] + .005)], w=w, **ks)
            if not grob:                                      # Zahnreihe am oberen Rand des Kuppelrings
                n = int(w.L / .24)
                gr, g.grp = g.grp, 'nah'
                for i in range(n):
                    s = (i + .5) * w.L / n
                    g.box(w, s - .07, s + .07, m['y4'] - .32, m['y4'] - .08, .04, .10, mat, faces='flrb', **ks)
                g.grp = gr
            so, sr = m['saeule']
            for s in (h - so, h + so):
                x, z = w.xz(s, -sr - .05)
                g.lathe(mat, (x, z), [(sr * 1.12, m['y1'] - .02), (sr, m['y1'] + .15), (sr * .94, m['y3'])], 8, **ks)
            if m.get('bandkopf') and not grob:
                kopf(g, w, h, m['y3'] + .5 * (m['y4'] - m['y3']), .15, .30, mat, **ks)
        else:                                                 # ohne Säulen stünde ab der Weitstufe der Himmel in der Laterne
            so, sr = m['saeule']
            for s in (h - so, h + so):
                g.lathe(mat, w.xz(s, -sr - .05), [(sr * 1.05, m['y1'] - .02), (sr * 1.05, m['y3'])], 4, **ks)
    ra, ya_, yb_ = m['kappe']
    K = m['kuppel']
    aus = [(r + .20, y) for r, y in K if y > yb_ + .25]
    seg = 24
    for f in (45, 135, 225, 315):
        a = math.radians(f)
        o, q = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        X = lambda r, s: (c[0] + o[0] * r + q[0] * s, c[1] + o[1] * r + q[1] * s)
        ri = rt - .70
        w = Wand([X(ri, bp), X(rp, bp), X(rp, -bp), X(ri, -bp), X(ri, bp)])
        g.rect(w, 0, w.L, m['y0'], max(ya_, m['y4']) + .02 if lmlib.FLACH else ya_ + .02, 0, mat, **k)
        if not lmlib.FLACH and m['y4'] > ya_:                 # Rückseite des Rippenkopfs, durch die Laterne sichtbar
            g.rect(w, w.L - 2 * bp, w.L, ya_, m['y4'] + .05, 0, mat, **ks)
        # Kappe am Rippenfuß, darüber die Rippe über der Kuppelschale
        if not lmlib.FLACH:
            rippe(g, mat, c, f, [(rp - .02, ya_ - .02), (rp + ra, ya_), (rp + ra, yb_), (rp + ra - .06, yb_ + .06), (min(rp - .1, aus[0][0] + .12), yb_ + .20)] + aus, m.get('br', bp * 1.7), **ks)
        if not lmlib.FLACH and m.get('koepfe'):                # Tierköpfe an den Eckpfeilern: breiter Kragstein mit zwei Köpfen
            y, e = m['koepfe'], m.get('kopfaus', .75)
            h = rp - ri + bp
            g.box(w, h - bp * .78, h + bp * .78, y - .22, y + .42, 0, e * .62, mat, c=0 if grob else .06, **ks)
            if not grob:
                for s in (-.42, .42):
                    kopf(g, w, h + s * bp, y + .02, bp * .36, e, mat, **ks)
        if not grob:                                          # flache Reliefplatten auf der Pfeilerstirn
            gr, g.grp = g.grp, 'nah'
            h = rp - ri + bp
            y0, y1 = m['y1'] - .2, (m['koepfe'] - .45 if m.get('koepfe') else m['y3'] - .15)
            n = max(3, int((y1 - y0) / .42))
            for i in range(n):
                y = y0 + (y1 - y0) * i / n
                for s in (-1, 1):
                    e = .10 if (i + (s > 0)) % 2 else 0
                    g.box(w, h + s * bp * .36 - bp * .30, h + s * bp * .36 + bp * .30, y + .03 + e, y + .31 + e, 0, .045, mat, c=.02, **ks)
            g.grp = gr
        if m.get('schulter'):
            e, ya, yb = m['schulter']                         # Schräge von der Schaftecke auf den Pfeiler
            E = (c[0] + np.sign(o[0]) * e, c[1] + np.sign(o[1]) * e)
            br = m.get('schulter_b', 1.9)
            A, B = (E[0] - np.sign(o[0]) * br, E[1]), (E[0], E[1] - np.sign(o[1]) * br)
            v = 1 if np.dot(np.array(A) - c, q) > 0 else -1
            oben = [X(rp - .02, bp * v), X(rp - .02, -bp * v)]
            y3 = lambda p, y: (p[0], y, p[1])
            g.dach(mat, [y3(A, ya), y3(E, ya), y3(oben[0], yb)], **ks)
            g.dach(mat, [y3(E, ya), y3(B, ya), y3(oben[1], yb)], **ks)
            g.dach(mat, [y3(E, ya), y3(oben[1], yb), y3(oben[0], yb)], **ks)
            g.poly(mat, [y3(A, ya), y3(B, ya), y3(oben[1], yb), y3(oben[0], yb)], n=(-o[0], 0, -o[1]), **ks)      # Rückseite zur Trommel
    # Boden und Decke der Laterne, Kuppelschale aus vorstehenden Schichten
    if not lmlib.FLACH:
        R = lambda r, y, n: g.poly(mat, [(c[0] + r * math.cos(a), y, c[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], n=(0, n, 0), **ks)
        R(rt - .2, m['y1'] - .48, 1)
        R(rt - .3, m['y4'] - .3, -1)
    else:                                                     # Untersicht der Kuppel, sonst stünde der Himmel in der Öffnung
        g.poly(mat, [(c[0] + rt * math.cos(a), m['y3'] + .02, c[1] + rt * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], n=(0, -1, 0), **ks)
    if lmlib.FLACH:                                           # Rippen stecken im Umriss der Schale
        n = len(K) - 1
        fernprofil(g, mat, c, [(rt + .10, m['y4'])] + [(K[i][0] + .15, K[i][1]) for i in (round(n * .3), round(n * .6), n)], **k)
    else:
        ro = max(rt + .06, K[0][0] + .05)                     # schmaler Absatz über dem Band, dann die Schale
        g.lathe(mat, c, [(rt - .15, m['y4'] - .03), (ro, m['y4'] - .03), (ro, m['y4'])] + bahnprofil(K), seg, **k)


# ---------------------------------------------------------------- Turmöffnungen
def doppelfenster(g, w, s, y0, y1, br, pf=.36, mat='Stone', dep=.42, glas='GlasKirche', holz='Eisen', **k):
    """zwei schmale Lichter mit Steinpfosten; liefert die Öffnungen für panel"""
    out = []
    for q in (-1, 1):
        o = Op(s + q * (br + pf) / 2, br, y0, y1)
        g.fenster(w, o, dep=dep, mat=mat, glas=glas, holz=None if lmlib.GROB else holz, cols=2, rows=4, bar=.03, rahmen=.05, **k)
        out.append(o)
    return out


def schallfenster(g, w, s, y0, y1, br, mat='Stone', holz='LadenBraun', dep=.6, faecher=True, wangen=True, **k):
    """Schallöffnung mit schräg gestellten Brettern, schrägem Sturz, Kragsteinen und gefächertem Entlastungsbogen"""
    k.setdefault('ash', 0)
    o = Op(s, br, y0, y1)
    g.fenster(w, o, dep=dep, mat=mat, glas=holz, holz=None, **k)
    if lmlib.GROB:
        return [o]
    n = int(round((y1 - y0) / .27))
    V = lambda *t: [tuple(x) for x in w.map(np.array([u[0] for u in t]), np.array([u[1] for u in t]), np.array([u[2] for u in t]))]
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 1) / n
        q = V((o.a, y - .20, -.16), (o.b, y - .20, -.16), (o.b, y, -dep + .06), (o.a, y, -dep + .06))
        g.dach(holz, q, age=.5, ash=0)
        N = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0]))      # Unterseite, vom Platz aus sichtbar
        N *= (-1 if N[1] > 0 else 1) / np.linalg.norm(N)
        g.poly(holz, [(a_, b_ - .035, c_) for a_, b_, c_ in q], n=N, age=.6, ash=0)
        g.rect(w, o.a, o.b, y - .235, y - .20, -.16, holz, age=.5, ash=0)
    if wangen:
        for q in (-1, 1):
            t = s + q * (br / 2 + .30)
            g.box(w, t - .24, t + .24, y1 + .1, y1 + .95, 0, .24, mat, c=.05, **k)
            g.box(w, t - .06, t + .06, y1 - 1.0, y1 + .1, 0, .10, mat, **k)
    if faecher:
        gr, g.grp = g.grp, 'nah'
        for i in range(7):
            a = math.radians((i - 3) * 7.5)
            q = [(s + (br * .55 / 3.5) * (i - 3 - .47) + 0, y1 + .98), (s + (br * .55 / 3.5) * (i - 3 + .47), y1 + .98)]
            t = [(p[0] + math.sin(a) * 1.15, p[1] + 1.15 * math.cos(a)) for p in q]
            ring = [q[0], t[0], t[1], q[1]]
            g.sweep(mat, ring, [(0, 0), (0, .03), (-.03, .05)], w=w, plane='v', closed=True, **k)
            P = [(p[0], p[1]) for p in ring]
            M = np.mean(P, 0)
            P = [tuple(M + (np.array(p) - M) * .93) for p in P]
            N = w.at(np.array([s]))[1][0]
            g.poly(mat, V(*[(a_, b_, .05) for a_, b_ in P]), n=(N[0], 0, N[1]), **k)
        g.grp = gr
    return [o]


def kragkasten(g, w, s, y0, y1, br, aus, mat='Stone', **k):
    """steinerner Balkonkasten unter der Schallöffnung, Unterseite schräg mit Zackenreihe"""
    k.setdefault('ash', 0)
    a, b = s - br / 2, s + br / 2
    h = y1 - y0
    g.sweep(mat, [(a, 0), (b, 0)], [(.05, y0), (.18 * aus, y0 + .05 * h), (aus, y0 + .42 * h), (aus, y1 - .16), (aus + .06, y1 - .12), (aus + .06, y1), (0, y1 + .02)], w=w, caps=True, **k)
    if lmlib.GROB:
        return
    n = 6
    for i in range(n):
        x0, x1 = a + br * i / n + .03, a + br * (i + 1) / n - .03
        P = [(x0, y0 + .42 * h, aus + .02), (x1, y0 + .42 * h, aus + .02), ((x0 + x1) / 2, y0 + .10 * h, .30 * aus + .09)]
        N = w.at(np.array([s]))[1][0]
        g.poly(mat, [tuple(x) for x in w.map(*[np.array(t) for t in zip(*P)])], n=(N[0] * .7, -.7, N[1] * .7), **k)
    g.box(w, s - br * .30, s + br * .30, y0 + .50 * h, y1 - .28, aus, aus + .05, mat, **k)


def uhr(g, w, s, y, R, mat='Stone', blatt='Zifferblatt', zeiger='Eisen', zeit=(1.9, 7.4), ziffern=None, rand=True, **k):
    """Zifferblatt in steinernem Ring (rand=False: ohne); ziffern='roemisch' zeichnet die Stundenzahlen aus"""
    k.setdefault('ash', 0)
    if rand:
        g.scheibe(w, s, y, [(R + .27, 0), (R + .27, .10), (R + .20, .16), (R + .06, .16), (R - .02, .03)], 28, mat, **k)
    if lmlib.GROB:
        g.scheibe(w, s, y, [(R, .05), (0, .051)], 20, blatt, age=0, ash=0)
        return
    g.scheibe(w, s, y, [(R, .03), (0, .031)], 36, blatt, age=0, ash=0)

    def strich(a, r0, r1, b, dd):
        c, q = math.sin(a), math.cos(a)
        S = [s + c * r0 - q * b, s + c * r0 + q * b, s + c * r1 + q * b, s + c * r1 - q * b]
        Y = [y + q * r0 + c * b, y + q * r0 - c * b, y + q * r1 - c * b, y + q * r1 + c * b]
        V, N = w.map(np.array(S), np.array(Y), np.full(4, dd), np.repeat([[0, 0, 1.0]], 4, 0))
        g.add(zeiger, V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], age=0, ash=0)

    def zahl(i, r0, r1):
        X = {'I': [((0, 0), (0, 1))], 'V': [((-.5, 1), (0, 0)), ((0, 0), (.5, 1))], 'X': [((-.5, 0), (.5, 1)), ((-.5, 1), (.5, 0))]}
        B = dict(I=.52, V=1.0, X=1.0)
        n = ('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')[i]
        a, b = math.radians(30 * i), .105 * R
        e, u = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
        x = -sum(B[c] for c in n) / 2
        for c in n:
            for (p0, q0), (p1, q1) in X[c]:
                A, E = (u * (x + B[c] / 2 + p) * b + e * (r0 + (r1 - r0) * q) for p, q in ((p0, q0), (p1, q1)))
                t = (E - A) / np.linalg.norm(E - A)
                h = np.array([-t[1], t[0]]) * R * (.020 if (p0, p1) == (0, 0) or p1 > p0 and q0 == 1 or c == 'X' and q0 == 1 else .009)
                P = np.array([A - h, A + h, E + h, E - h])
                V, N = w.map(s + P[:, 0], y + P[:, 1], np.full(4, .045), np.repeat([[0, 0, 1.0]], 4, 0))
                g.add(zeiger, V, N, np.zeros((4, 2)), [(0, 2, 1), (0, 3, 2)], age=0, ash=0)
            x += B[c]
    for i in range(60 if not ziffern else 0):
        strich(math.radians(6 * i), R * (.80 if i % 5 == 0 else .91), R * .96, R * (.028 if i % 5 == 0 else .009), .045)
    for i in range(12 if ziffern else 0):
        zahl(i, R * .68, R * .92)
    strich(math.radians(30 * zeit[0]), -R * .14, R * .52, R * .045, .07)
    strich(math.radians(30 * zeit[1]), -R * .16, R * .80, R * .03, .09)


# ---------------------------------------------------------------- Strichschrift
_B = {                                                       # Großbuchstaben als Linienzüge im Feld 0..1 hoch, Breite je Zeichen
    'A': (.55, ['0,0 .27,1 .55,0', '.10,.35 .45,.35']), 'B': (.48, ['0,0 0,1 .3,1 .44,.86 .44,.68 .3,.54 0,.54', '.3,.54 .48,.38 .48,.16 .32,0 0,0']), 'C': (.5, ['.5,.85 .3,1 .05,.75 .05,.25 .3,0 .5,.15']), 'D': (.55, ['0,0 0,1 .3,1 .55,.7 .55,.3 .3,0 0,0']),
    'E': (.45, ['.45,1 .1,1 0,.8 0,.2 .1,0 .45,0', '0,.52 .36,.52']), 'F': (.43, ['.43,1 0,1 0,0', '0,.52 .34,.52']), 'G': (.55, ['.52,.88 .3,1 .05,.75 .05,.25 .3,0 .53,.2 .53,.48 .33,.48']), 'H': (.52, ['0,0 0,1', '.52,0 .52,1', '0,.55 .52,.55']),
    'I': (.08, ['.04,0 .04,1']), 'J': (.32, ['.3,1 .3,.2 .15,0 0,.15']), 'K': (.5, ['0,0 0,1', '.5,1 0,.45 .5,0']), 'L': (.42, ['0,1 0,0 .42,0']), 'M': (.7, ['0,0 .08,1 .35,.25 .62,1 .7,0']),
    'N': (.55, ['0,0 0,1 .55,0 .55,1']), 'O': (.58, ['.29,0 .04,.25 .04,.75 .29,1 .54,.75 .54,.25 .29,0']), 'P': (.48, ['0,0 0,1 .32,1 .48,.8 .48,.62 .32,.45 0,.45']),
    'R': (.5, ['0,0 0,1 .32,1 .48,.8 .48,.62 .32,.48 0,.48', '.25,.48 .5,0']), 'S': (.45, ['.43,.86 .24,1 .03,.8 .1,.6 .37,.42 .43,.2 .22,0 0,.14']), 'T': (.5, ['0,1 .5,1', '.25,1 .25,0']),
    'U': (.53, ['0,1 0,.22 .26,0 .53,.22 .53,1']), 'V': (.55, ['0,1 .27,0 .55,1']), 'W': (.8, ['0,1 .2,0 .4,.8 .6,0 .8,1']), 'Z': (.5, ['0,1 .5,1 0,0 .5,0']), '.': (.08, ['.04,.45 .04,.58']), ' ': (.22, []),
}


def schrift(g, w, s, y, h, text, mat='Gold', d=.02, breite=None, strich=.09, luft=.17, farbe=None):
    """einzeilige Inschrift, Mitte s, Grundlinie y, Höhe h; breite staucht auf eine Zeilenlänge"""
    if lmlib.GROB:
        return
    L = sum(_B[c][0] + luft for c in text) - luft
    f = 1.0 if breite is None else breite / (L * h)
    x = s - L * h * f / 2
    gr, g.grp = g.grp, 'nah'
    for c in text:
        b, zuege = _B[c]
        for z in zuege:
            P = [tuple(float(t) for t in p.split(',')) for p in z.split()]
            P = np.array([(x + p[0] * h * f, y + p[1] * h) for p in P])
            for a, e in zip(P[:-1], P[1:]):
                t = (e - a) / max(1e-6, np.hypot(*(e - a)))
                n = np.array([-t[1], t[0]]) * strich * h / 2
                a, e = a - t * strich * h * .3, e + t * strich * h * .3
                Q = np.array([a - n, e - n, e + n, a + n])
                V, N = w.map(Q[:, 0], Q[:, 1], np.full(4, d), np.repeat([[0, 0, 1.0]], 4, 0))
                g.add(mat, V, N, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], **(farbe or dict(age=0, ash=0)))
        x += (b + luft) * h * f
    g.grp = gr


def kreuz(g, c, y0, y1, arm, ya, b, t, mat='Gruenspan', quer='z', **k):
    """Turmkreuz aus Kupferblech: Balken der Breite b, Dicke t; quer = Richtung der Arme"""
    k = dict(dict(age=.25, ash=0), **k)
    w = Wand([(c[0] - t / 2, c[1] - 5), (c[0] - t / 2, c[1] + 5)]) if quer == 'z' else Wand([(c[0] - 5, c[1] + t / 2), (c[0] + 5, c[1] + t / 2)])
    if lmlib.GROB:                                            # geschlossener Umriss auch in den Fernstufen
        for a, e, u, o in ((-b / 2, b / 2, y0, y1), (-arm, arm, ya - b / 2, ya + b / 2)):
            q = [w.xz(5 + a, 0), w.xz(5 + e, 0), w.xz(5 + e, -t), w.xz(5 + a, -t)]
            for i in range(4):
                v = Wand([q[i], q[(i + 1) % 4]])
                g.rect(v, 0, v.L, u, o, 0, mat, **k)
        return
    ring = [(5 - b / 2, y0), (5 - b / 2, ya - b / 2), (5 - arm, ya - b / 2), (5 - arm, ya + b / 2), (5 - b / 2, ya + b / 2), (5 - b / 2, y1), (5 + b / 2, y1), (5 + b / 2, ya + b / 2), (5 + arm, ya + b / 2), (5 + arm, ya - b / 2), (5 + b / 2, ya - b / 2), (5 + b / 2, y0)]
    g.sweep(mat, ring, [(0, -t), (0, 0)], w=w, plane='v', closed=True, smooth=False, **k)
    for d, q in ((0, 1), (-t, -1)):
        P = [tuple(x) for x in w.map(np.array([p[0] for p in ring]), np.array([p[1] for p in ring]), np.full(len(ring), float(d)))]
        n = w.n[0] * q
        g.poly(mat, P, n=(n[0], 0, n[1]), **k)


# ---------------------------------------------------------------- Backsteingotik und Neuromanik
def punkt(w, s, y, d=0.0):
    """Raumpunkt zu Wandkoordinaten"""
    return tuple(float(t) for t in w.map(np.array([s], float), np.array([y], float), np.array([d], float))[0])


def flaeche(g, w, P, d, mat, **k):
    """ebenes Vieleck [(s, y)] vor einer geraden Wand, Normale nach außen"""
    n = w.at(np.array([np.mean([p[0] for p in P])]))[1][0]
    g.poly(mat, [punkt(w, s, y, d) for s, y in P], uv=np.array(P, float), n=(n[0], 0, n[1]), **k)


def duenn(P, t):
    """Linienzug auf das Nötige verringert: größte Abweichung t (Douglas und Peucker)"""
    P = [tuple(map(float, p)) for p in P]
    if len(P) < 3:
        return P
    a, b = np.array(P[0]), np.array(P[-1])
    l = np.linalg.norm(b - a)
    q = np.array(P[1:-1]) - a
    d = np.abs(q[:, 0] * (b - a)[1] - q[:, 1] * (b - a)[0]) / l if l > 1e-9 else np.linalg.norm(q, axis=1)
    i = int(np.argmax(d))
    return [P[0], P[-1]] if d[i] < t else duenn(P[:i + 2], t)[:-1] + duenn(P[i + 1:], t)


def giebelwand(g, w, P, y0, ops=(), d=0.0, mat='Stone', **k):
    """Wand von y0 bis zum Linienzug P = [(s, y)] mit Öffnungen, auch solchen, die in das Giebeldreieck reichen"""
    if lmlib.FLACH:
        ops = [o for o in ops if not getattr(o, 'flach', False)]
    ps, py = zip(*P)
    top = lambda s: np.interp(s, ps, py)
    B = sorted({round(float(q), 5) for q in list(ps) + [e for o in ops for e in (o.a, o.b)] if ps[0] - 1e-6 <= q <= ps[-1] + 1e-6})
    for u, v in zip(B[:-1], B[1:]):
        if v - u < 1e-4:
            continue
        da = sorted((o for o in ops if o.a <= u + 1e-4 and o.b >= v - 1e-4), key=lambda o: float(o.lo(np.array([(u + v) / 2]))[0]))
        n = max(1, int(math.ceil((v - u) / lmlib.RASTER)))
        s = np.array(sorted(set(np.linspace(u, v, n + 1)) | {float(q) for o in da for q in o.ss(w.ds) if u + 1e-4 < q < v - 1e-4}))
        y = np.full_like(s, y0)
        for o in da:                                         # auf den Sehnen des Umrisses, sonst klaffen Haarspalte zur Laibung
            q = o.ss(w.ds)
            lo = np.maximum(np.interp(s, q, o.lo(q)), y)
            if (lo - y).max() > 1e-4:
                g.between(w, s, y, lo, d, mat, **k)
            y = np.interp(s, q, o.hi(q))
        t = np.maximum(top(s), y)
        m = max(1, int(math.ceil((t - y).max() / lmlib.RASTER)))
        for i in range(m):
            g.between(w, s, y + (t - y) * i / m, y + (t - y) * (i + 1) / m, d, mat, **k)


def giebelkante(g, w, P, breite, vor, hinten, mat='Stone', **k):
    """Abdeckung eines Giebels entlang P (von links nach rechts): steht um vor aus der Wand, reicht um hinten zurück"""
    k.setdefault('ash', 0)
    if lmlib.GROB > .2:
        g.sweep(mat, P, [(breite * .5, -hinten), (breite * .5, vor), (-breite * .5, vor)], w=w, plane='v', **k)
        return
    g.sweep(mat, P, [(-.02, -hinten), (breite * .5, -hinten), (breite * .62, vor * .4), (breite * .62, vor), (breite * .30, vor + .03), (-breite * .25, vor), (-breite * .5, vor * .45), (-breite * .5, 0)], w=w, plane='v', caps=True, **k)


def reif(g, w, s, y, r, d, dick, mat, n=16, a0=0.0, a1=360.0, seg=6, **k):
    """Rundstab als Kreis oder Kreisbogen vor der Wand"""
    if lmlib.FLACH:
        return
    g.tube(mat, [punkt(w, s + r * math.cos(a), y + r * math.sin(a), d) for a in np.radians(np.linspace(a0, a1, n + 1))], dick, seg, **k)


def bogenfries(g, w, s0, s1, y0, y1, mat, grund='PutzCreme', aus=.10, teil=.49, enden=True, **k):
    """Rundbogenfries unter der Traufe: vorstehendes Band auf kleinen Konsolen, die Bogenfelder hell verputzt"""
    k = dict(dict(ash=0, age=.4), **k)
    if lmlib.GROB:
        g.box(w, s0, s1, y0 + .35 * (y1 - y0), y1, 0, aus, mat, faces='fb', **k)
        return
    n = max(1, int(round((s1 - s0) / teil)))
    b = (s1 - s0) / n
    r = b * .28
    gr, g.grp = g.grp, 'nah'
    ops = [Op(s0 + (i + .5) * b, 2 * r, y0, y1 - r - .13, 'arch', n=6) for i in range(n)]
    g.panel(w, s0, s1, y0, y1, ops, aus, mat, **k)
    for o in ops:
        g.sweep(mat, o.contour(w.ds), [(0, aus), (0, .012)], w=w, plane='v', **k)
        s = o.ss(w.ds)
        g.between(w, s, o.lo(s), o.hi(s), .014, grund, age=.8, ash=0)
    E = [s0] + [q for o in ops for q in (o.a, o.b)] + [s1]
    for a, e in zip(E[::2], E[1::2]):
        g.box(w, a, e, y0 - .09, y0, 0, aus * .8, mat, faces='flrb', **k)
    if enden:
        for a, f in ((s0, 'l'), (s1 - .01, 'r')):
            g.box(w, a, a + .01, y0, y1, 0, aus + .001, mat, faces=f, **k)
    g.grp = gr


def vierpass(g, w, s0, s1, y0, y1, mat='PutzCreme', teil=None, d=.012, **k):
    """Reihe heller Vierpässe auf Backsteingrund"""
    k = dict(dict(ash=0, age=.2), **k)
    h = y1 - y0
    if lmlib.GROB:
        g.rect(w, s0, s1, y0 + h * .3, y1 - h * .3, d if not lmlib.FLACH else .06, mat, **k)
        return
    n = max(1, int(round((s1 - s0) / (teil or h * 1.12))))
    b = (s1 - s0) / n
    R = min(b, h) * .46
    gr, g.grp = g.grp, 'nah'
    T = np.linspace(0, 2 * math.pi, 17)[:-1]
    for i in range(n):
        s = s0 + (i + .5) * b
        P = [(s + R * (.62 + .38 * abs(math.cos(2 * t))) * math.cos(t), (y0 + y1) / 2 + R * (.62 + .38 * abs(math.cos(2 * t))) * math.sin(t)) for t in T]
        N = w.at(np.array([s]))[1][0]
        g.poly(mat, [punkt(w, a, y, d) for a, y in P], n=(N[0], 0, N[1]), **k)
    g.grp = gr


def lamellen(g, w, o, dep, mat='LadenBraun', teil=.27, **k):
    """schräg gestellte Schallbretter in der Öffnung o, Bretter folgen dem Bogen"""
    if lmlib.GROB:
        return
    n = int(round((o.top - o.y0) / teil))
    gr, g.grp = g.grp, 'nah'
    for i in range(n):
        y = o.y0 + (o.top - o.y0) * (i + 1) / n
        h = min(o.half(y - .02), o.w / 2)
        if h < .12:
            continue
        a, b = o.c - h, o.c + h
        q = [punkt(w, a, y - .20, -dep + .30), punkt(w, b, y - .20, -dep + .30), punkt(w, b, y, -dep + .05), punkt(w, a, y, -dep + .05)]
        g.dach(mat, q, age=.35, ash=0)
        N = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0]))
        N *= (-1 if N[1] > 0 else 1) / np.linalg.norm(N)
        g.poly(mat, [(x, t - .03, z) for x, t, z in q], n=N, age=.8, ash=0)
        g.rect(w, a, b, y - .23, y - .20, -dep + .30, mat, age=.1, ash=0)
    g.grp = gr


def kugel(g, c, y, r, mat='Gold', segs=12, **k):
    k = dict(dict(age=.1, ash=0), **k)
    P = [(max(0, r * math.cos(t)), y + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
    if lmlib.GROB:
        fernprofil(g, mat, c, [P[0], (r, y), P[-1]], 6, **k)
    else:
        g.lathe(mat, c, P, segs, **k)


def lilie(g, c, y0, y1, b, mat='Eisen', r=.022, **k):
    """schmiedeeiserner Lilienstab: Stange mit vier gebogenen Blättern und Spitze"""
    k = dict(dict(age=0, ash=0), **k)
    g.tube(mat, [(c[0], y0, c[1]), (c[0], y1, c[1])], [r * 1.2, r * .5], 5, **k)
    if lmlib.GROB:
        return
    h = y1 - y0
    gr, g.grp = g.grp, 'nah'
    for a in (0, 90, 180, 270):
        o = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        for f, m in ((.42, 1.0), (.66, .62)):
            P = [(0, f), (.45 * m, f + .02), (.95 * m, f + .10), (1.0 * m, f + .17), (.78 * m, f + .16)]
            g.tube(mat, [(c[0] + o[0] * b * p, y0 + h * q, c[1] + o[1] * b * p) for p, q in P], [r * .8, r * .8, r * .9, r * .7, r * .5], 4, **k)
    g.grp = gr


def kreuzblume(g, c, y, h, r, mat='Stone', **k):
    """steinerne Kreuzblume: Sockel, Schaft, vier Knollenblätter, Knauf"""
    k = dict(dict(age=.85, ash=0), **k)
    g.lathe(mat, c, [(0, y - .06), (r * .55, y - .05), (r * .62, y + .10 * h), (r * .80, y + .13 * h), (r * .80, y + .18 * h), (r * .36, y + .24 * h), (r * .30, y + .46 * h), (r * .42, y + .60 * h), (r * .26, y + .70 * h), (r * .26, y + .86 * h), (r * .36, y + .92 * h), (r * .30, y + h), (0, y + h)], 8, **k)
    if lmlib.GROB:
        return
    gr, g.grp = g.grp, 'nah'
    for a in (0, 90, 180, 270):
        o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        P = [(.15, .50), (.55, .62), (.92, .64), (1.02, .55), (.84, .48)]
        g.tube(mat, [(c[0] + o[0] * r * p, y + h * q, c[1] + o[1] * r * p) for p, q in P], [r * .16, r * .24, r * .26, r * .22, r * .10], 6, **k)
    g.grp = gr


def achteckhelm(g, mat, c, a0, y0, a1, y1, y2, r2=.05, ecke=.55, **k):
    """Helm, der aus dem Quadrat (halbe Breite a0 bei y0) über gebrochene Ecken ins regelmäßige Achteck (Innenhalbmesser a1 bei y1) und
    zur Spitze (r2 bei y2) übergeht"""
    A, B, C = lmlib.achteck(a0, a0 - ecke, c), lmlib.achteck(a1, None, c), lmlib.achteck(r2, None, c)
    n = 1 if lmlib.GROB > .2 else 3
    R = [(A, y0), (B, y1)]
    for i in range(1, n + 1):
        t = i / n
        R.append(([tuple(np.array(p) * (1 - t) + np.array(q) * t) for p, q in zip(B, C)], y1 + (y2 - y1) * t))
    dach_ring(g, mat, R, **k)


# ---------------------------------------------------------------- verschnittene Dächer
def dachebene(p, q, y, neigung):
    """Dachfläche über der Traufe p -> q (Punkte (x, z), Höhe y): steigt nach links der Laufrichtung (von oben gesehen, x rechts, z unten) mit der Neigung in Grad; liefert (a, b, c) für h = a x + b z + c"""
    l = math.dist(p, q)
    n = ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)
    m = math.tan(math.radians(neigung))
    return m * n[0], m * n[1], y - m * (n[0] * p[0] + n[1] * p[1])


def _halb(P, h):
    """konvexes Vieleck geschnitten mit h(x, z) = a x + b z + c >= 0"""
    out = []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]
        u, v = (h[0] * r[0] + h[1] * r[1] + h[2] for r in (p, q))
        if u >= -1e-9:                                                                          # Ecke auf der Schnittlinie gehört zu beiden Seiten
            out.append(p)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9):
            t = u / (u - v)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    r = [p for i, p in enumerate(out) if math.dist(p, out[i - 1]) > 1e-5]
    return r if len(r) > 2 and abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) > 2e-4 else []


def _ohne(teile, H):
    """konvexe Teile ohne das Gebiet, in dem alle Bedingungen H erfüllt sind"""
    out = []
    for P in teile:
        for h in H:
            if not P:
                break
            a = _halb(P, (-h[0], -h[1], -h[2]))
            if a:
                out.append(a)
            P = _halb(P, h)
    return out


def _seiten_innen(G):
    """Halbebenen eines konvexen Grundrisses, innen positiv"""
    f = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(G, G[1:] + G[:1]))
    H = []
    for p, q in zip(G, G[1:] + G[:1]):
        n = (-(q[1] - p[1]), q[0] - p[0])
        s = 1 if f > 0 else -1
        H.append((s * n[0], s * n[1], -s * (n[0] * p[0] + n[1] * p[1])))
    return H


def dachwerk(g, koerper, frei=(), grat=None, r=.10, schnitt=True, **k):
    """Dach aus mehreren Baukörpern [(Werkstoff, konvexer Grundriss [(x, z)], Ebenen [(a, b, c)])]. Jeder Körper trägt das Minimum seiner Ebenen, sichtbar bleibt überall die höchste Fläche;
    bei gleicher Ebene gilt der spätere Körper. frei = konvexe Grundrisse ohne Dach (Turmschäfte). grat = Werkstoff der Gratziegel auf First und Graten, auch je Deckung als {Werkstoff: Gratziegel}. Liefert die Flächen [(Körper, Ebene, Vieleck)]
    schnitt=False lässt verdeckte Teile stehen: weit weniger Dreiecke für die Fernstufen"""
    aus = []
    for i, (mat, G, E) in enumerate(koerper):
        for m, e in enumerate(E):
            teile = [[tuple(p) for p in G]]
            for n, f in enumerate(E):
                if n != m:
                    teile = [t for t in (_halb(t, tuple(np.subtract(f, e))) for t in teile) if t]
            for F in frei if schnitt else ():
                teile = _ohne(teile, _seiten_innen([tuple(p) for p in F]))
            for j, (_, G2, E2) in enumerate(koerper if schnitt else ()):
                if j == i or not teile:
                    continue
                H = []
                for f in E2:
                    d = np.subtract(f, e)
                    if np.abs(d).max() < 1e-7:
                        d = np.array([0, 0, 1e-6 if j > i else -1e-6])
                    H.append(tuple(d))
                teile = _ohne(teile, _seiten_innen([tuple(p) for p in G2]) + H)
            for t in teile:
                h = lambda p: e[0] * p[0] + e[1] * p[1] + e[2]
                g.dach(mat, [(p[0], h(p), p[1]) for p in t], **k)
                aus.append((i, m, t))
                gz = grat.get(mat) if isinstance(grat, dict) else grat
                if gz and not lmlib.GROB:
                    for p, q in zip(t, t[1:] + t[:1]):
                        if math.dist(p, q) < .15:
                            continue
                        for n, f in enumerate(E):
                            if n > m and max(abs((f[0] - e[0]) * s[0] + (f[1] - e[1]) * s[1] + f[2] - e[2]) for s in (p, q)) < 1e-4:
                                g.tube(gz, [(s[0], h(s) + r * .25, s[1]) for s in (p, q)], r, 6, **k)
    return aus
