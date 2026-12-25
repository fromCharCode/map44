"""Frei bewegte Körper als Abstandsfelder: ein Leib spannt sich zwischen Gelenkpunkten auf, die als Raumpunkte in Metern vorliegen.

Die stehenden und sitzenden Figuren der anderen Bibliotheken haben feste Haltungen. Die Brunnen am Albertplatz zeigen ringende, liegende
und reitende Gestalten, deren Gelenke aus einem Fotorundgang eingemessen sind (figuren_ab.py). Alle Maße in Metern, G ist die Körpergröße.
Rechts und links sind die Seiten der Figur; Blick des Kopfes und die Schulterlinie bestimmen, wohin sie sich wendet.
"""
import math
import numpy as np
import figuren
from figuren import V3, smin, smax, grat
from figuren_alt import kopf_

UP = V3(0, 1, 0)


def kapsel(p, a, b, r0, r1=None):
    return figuren.kapsel(p, np.asarray(a, float), np.asarray(b, float), r0, r1)


def ell(p, c, r):
    return figuren.ell(p, np.asarray(c, float), np.asarray(r, float))


def eins(v):
    v = np.asarray(v, float)
    return v / max(1e-9, np.linalg.norm(v))


def rahmen(x, y):
    """Achsen aus Rechtsrichtung und ungefährem Oben; -z ist vorn"""
    x = eins(x)
    y = eins(np.asarray(y, float) - np.dot(y, x) * x)
    return np.stack([x, y, np.cross(x, y)])


def schau(blick, oben=UP):
    """Achsen aus der Blickrichtung"""
    z = -eins(blick)
    x = eins(np.cross(oben, z))
    return np.stack([x, np.cross(z, x), z])


def lauf(p, P):
    """Linienzug: Abstand zur Achse, Bogenlänge, Lage 0..n auf den Stücken, Vektor von der Achse zum Punkt"""
    P = np.asarray(P, float)
    b = np.full(len(p), 1e9)
    s, u, v = np.zeros(len(p)), np.zeros(len(p)), np.zeros((len(p), 3))
    l0 = 0.0
    for i in range(len(P) - 1):
        a, e = P[i], P[i + 1] - P[i]
        l = np.linalg.norm(e)
        t = np.clip(((p - a) @ e) / max(1e-9, l * l), 0, 1)
        w = p - a - t[:, None] * e
        d = (w * w).sum(1)
        m = d < b
        b[m], s[m], u[m], v[m] = d[m], (l0 + t * l)[m], (i + t)[m], w[m]
        l0 += l
    return np.sqrt(b), s, u, v


def glatt_(P, n=4):
    """Catmull-Rom durch die Punkte"""
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.arange(n)[:, None] / n
    o = [.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t ** 2 + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3) for i in range(1, len(Q) - 2)]
    return np.vstack(o + [P[-1:]])


def schlauch(p, P, R, n=4):
    """runder Leib entlang der geglätteten Linie, Halbmesser R an den Stützpunkten; dazu Bogenlänge und Vektor zur Achse"""
    d, s, u, v = lauf(p, glatt_(P, n))
    return d - np.interp(u / n, np.arange(len(R)), R), s, u / n, v


def schweif(p, P, R, schuppe=.075, tief=.010, ab=0.0):
    """Fischschweif mit Schuppen: versetzte Reihen, jede Schuppe liegt am unteren Rand höher"""
    d, s, u, v = schlauch(p, P, R)
    if schuppe:
        T = eins(np.asarray(P[-1], float) - np.asarray(P[0], float))
        a = eins(np.cross(T, UP if abs(T[1]) < .9 else V3(1, 0, 0)))
        w = np.arctan2(v @ np.cross(T, a), v @ a)
        r = np.maximum(.03, np.interp(u, np.arange(len(R)), R))
        k = np.maximum(6, np.round(6.283 * r / schuppe))
        rei = s / (schuppe * .62)
        q = np.floor(rei)
        f = rei - q
        c = (w / 6.283 * k + .5 * (q % 2)) % 1 - .5
        bo = np.clip(1.15 - (2 * c) ** 2 * .9 - f * .55, 0, 1)
        d = d - tief * bo * np.clip((u - ab) * 3, 0, 1)
    return d


def dreieck(p, a, b, c):
    """Abstand zu einem Dreieck im Raum"""
    a, b, c = (np.asarray(q, float) for q in (a, b, c))
    n = np.cross(b - a, a - c)
    nn = max(1e-12, n @ n)
    S = 0.0
    E = []
    for u, v in ((a, b), (b, c), (c, a)):
        e = v - u
        w = p - u
        S = S + np.sign(w @ np.cross(e, n))
        t = np.clip((w @ e) / max(1e-12, e @ e), 0, 1)
        q = w - t[:, None] * e
        E.append((q * q).sum(1))
    fl = ((p - a) @ n) ** 2 / nn
    return np.sqrt(np.where(S < 2, np.minimum(np.minimum(E[0], E[1]), E[2]), fl))


def haut(p, A, B, dick=.018, rippe=0.0, falten=0.0, dichte=9.0, ph=0.0, laengs=False):
    """Fläche zwischen zwei Linienzügen gleicher Punktzahl (Flosse, Flügel, Tuch); Rippen laufen von A nach B. Falten ebenso, mit laengs
    in Laufrichtung der Linienzüge wie bei einem fallenden Tuch"""
    A, B = np.asarray(A, float), np.asarray(B, float)
    d = np.full(len(p), 9.0)
    for i in range(len(A) - 1):
        d = np.minimum(d, np.minimum(dreieck(p, A[i], B[i], A[i + 1]), dreieck(p, B[i], B[i + 1], A[i + 1])))
    if falten:
        if laengs:                                               # Querlage 0..1 zwischen den beiden Rändern, über die Stücke stetig
            _, _, u, _ = lauf(p, (A + B) / 2)
            k = np.arange(len(A))
            a, b = (np.stack([np.interp(u, k, Q[:, c]) for c in range(3)], 1) for Q in (A, B))
            x = ((p - a) * (b - a)).sum(1) / np.maximum(1e-9, ((b - a) ** 2).sum(1))
            y = u * .9
        else:
            m = (A[-1] + B[-1]) / 2 - (A[0] + B[0]) / 2
            l = np.linalg.norm(m)
            x = (p - A[0]) @ (m / max(1e-9, l)) / max(1e-9, l)
            y = (p - A[0]) @ eins((B - A).mean(0)) * 5
        d = d - falten * (grat(x * dichte * math.pi + 1.4 * np.sin(y + ph)) * .6 + grat(x * dichte * 1.7 * math.pi - y + ph) * .4)
    d = d - dick
    if rippe:
        for i in range(len(A)):
            d = smin(d, kapsel(p, A[i], B[i], rippe, rippe * .55), rippe * .8)
    return d


def faecher(p, o, S, dick=.018, rippe=.020):
    """Schwanzflosse oder Schwimmhaut: Strahlen von o zu den Punkten S, dazwischen Haut"""
    S = [np.asarray(q, float) for q in S]
    d = np.full(len(p), 9.0)
    for i in range(len(S) - 1):
        d = np.minimum(d, dreieck(p, o, S[i], S[i + 1]) - dick)
        m = (S[i] + S[i + 1]) / 2 * .94 + np.asarray(o, float) * .06
        d = smin(d, kapsel(p, o, m, rippe * .8, rippe * .4), .01)
    for q in S:
        d = smin(d, kapsel(p, o, q, rippe * 1.3, rippe * .5), .012)
    return d


def schopf(p, R, c, g, lang=0.0, ph=0.0, grob=.013):
    """dichtes Lockenhaar mit freiem Gesicht; lang zieht es in den Nacken"""
    q = (p - np.asarray(c, float)) @ np.asarray(R).T / g
    d = ell(q, V3(0, .014, .012), V3(.066, .068, .068))
    if lang:
        d = smin(d, kapsel(q, V3(0, .0, .040), V3(0, -lang, .056), .046, .034), .03)
    d = d - grob * np.sin(q[:, 0] * 88 + ph) * np.sin(q[:, 1] * 80 + 2 * ph) * np.sin(q[:, 2] * 84 + ph) - .005 * np.sin(q[:, 0] * 190 + 60 * q[:, 1]) * np.sin(q[:, 2] * 170 + ph)
    return np.maximum(d, -(q[:, 2] + .030 + .45 * np.maximum(0, q[:, 1] - .02))) * g * .8


def straehnen(p, L, r0=.030, r1=.008, k=.014, welle=.010, ph=0.0):
    """Haarsträhnen, Bartlocken, Tang: Linienzüge mit auslaufender Stärke"""
    d = np.full(len(p), 9.0)
    for i, P in enumerate(L):
        q, s, u, v = lauf(p, glatt_(P, 3))
        n = 3 * (len(P) - 1)
        d = smin(d, q - (r0 + (r1 - r0) * u / n) - welle * grat(s * 26 + ph + i * 1.7) * .5, k)
    return d


def hand(p, h, e, m, g, faust=True, seite=1):
    """Hand am Punkt h, Richtung e, Handrücken m; seite 1 = Daumen auf der Seite von m x e"""
    e = eins(e)
    m = eins(np.asarray(m, float) - np.dot(m, e) * e)
    n = np.cross(m, e)
    q = np.stack([(p - h) @ n, (p - h) @ m, (p - h) @ e], 1) / g
    d = ell(q, V3(0, 0, .024), V3(.026, .014, .032))
    for i in range(4):
        x = (i - 1.5) * .0125
        a, l = V3(x, 0, .048), .030 - .004 * abs(i - 1.2)
        if faust:
            b = a + V3(0, -.012, .016)
            c = b + V3(0, -.020, -.014)
        else:
            b = a + V3(x * .25, -.003, l)
            c = b + V3(x * .15, -.010, l * .75)
        d = smin(d, np.minimum(kapsel(q, a, b, .0078, .0072), kapsel(q, b, c, .0072, .0060)), .004)
    a = V3(seite * .020, -.002, .012)
    b = a + (V3(seite * .006, -.016, .020) if faust else V3(seite * .024, -.006, .022))
    d = smin(d, np.minimum(kapsel(q, a, b, .0095, .0080), kapsel(q, b, b + (V3(-seite * .018, -.008, .010) if faust else V3(seite * .008, -.004, .022)), .0080, .0064)), .005)
    return d * g


def fuss(p, an, ze, g):
    """Fuß vom Knöchel zur Zehenspitze"""
    an, ze = np.asarray(an, float), np.asarray(ze, float)
    e = eins(ze - an)
    d = kapsel(p, an, an * .45 + ze * .55, .024 * g, .023 * g)
    x = eins(np.cross(e, UP if abs(e[1]) < .92 else V3(1, 0, 0)))
    q = np.stack([(p - ze) @ x, (p - ze) @ np.cross(x, e), (p - ze) @ e], 1) / g
    d = smin(d, ell(q, V3(0, 0, -.022), V3(.028, .016, .034)) * g, .020 * g)                                 # Ballen
    for i in range(5):                                           # Zehen
        t = (i - 2) * .0105
        d = smin(d, kapsel(q, V3(t, 0, -.004), V3(t * 1.1, -.004, .020 - .0025 * i), .0080 + (.0026 if i == 0 else 0), .0066) * g, .006 * g)
    return smin(d, kapsel(p, an, an - e * .022 * g, .022 * g, .018 * g), .014 * g)


class Leib:
    """Körper zwischen Gelenkpunkten. be Becken, sr/sl Schultern, ko Kopfmitte, blick und oben des Kopfes; arme/beine als Punktfolgen,
    fehlende Glieder entfallen. art: mann, frau, kind. kleid: None, 'schurz' (Tuch um die Hüfte), 'kittel' (geschlossenes Gewand)"""

    def __init__(self, seed, G, be, sr, sl, ko, blick, oben=UP, armr=None, arml=None, beinr=None, beinl=None, art='mann', haar='locken', kleid='schurz',
                 beckenx=None, bauch=0.0, haende=(True, True), ruecken=((0, 1, 0), (0, 1, 0)), kraft=1.0, saum=.62, kopfg=1.06, rock=None, rockr=(.085, .110)):
        self.ph = np.random.default_rng(seed).uniform(0, 6.28, 12)
        f = lambda q: None if q is None else [np.asarray(v, float) for v in q]
        self.G, self.be, self.sr, self.sl, self.ko = G, *(np.asarray(q, float) for q in (be, sr, sl, ko))
        self.R = schau(blick, oben)
        self.armr, self.arml, self.beinr, self.beinl = f(armr), f(arml), f(beinr), f(beinl)
        self.art, self.haar, self.kleid, self.bauch, self.haende, self.rue, self.kraft, self.saum, self.kopfg = art, haar, kleid, bauch, haende, ruecken, kraft, saum, kopfg
        self.N = (self.sr + self.sl) / 2
        self.C = rahmen(self.sr - self.sl, self.N - self.be)
        self.B = rahmen(self.sr - self.sl if beckenx is None else beckenx, self.N - self.be)
        self.rock, self.rockr = f(rock), rockr
        self.rockachsen = None
        A = [self.be, self.sr, self.sl, self.ko] + [q for l in (self.armr, self.arml, self.beinr, self.beinl, self.rock) if l for q in l]
        self.lo, self.hi = np.min(A, 0) - .17 * G * .6, np.max(A, 0) + .17 * G * .6

    def __call__(self, p):
        G, ph, k = self.G, self.ph, self.kraft
        mann, frau, kind = (self.art == a for a in ('mann', 'frau', 'kind'))
        q = (p - self.N) @ self.C.T / G
        b = (p - self.be) @ self.B.T / G
        # Brustkorb
        sw = np.linalg.norm(self.sr - self.sl) / G / 2 * .86
        bw = .108 * (1 if mann else .88) * k
        d = ell(q, V3(0, -.068, -.002), V3(bw, .108, .074 * k))
        d = smin(d, kapsel(q, V3(-sw, -.002, .010), V3(sw, -.002, .010), .036 * k), .045)
        # Taille läuft als gebogener Zug vom Becken in den Brustkorb
        L = np.linalg.norm(self.N - self.be) / G
        m = (self.N * .45 + self.be * .55) - self.C[2] * self.bauch
        r = np.stack([(p - m) @ e for e in self.C], 1) / G
        d = smin(d, ell(r, V3(0, 0, 0), V3((.078 if mann else .070) * k, max(.075, L * .34), .060 * k)), .05)
        d = smin(d, ell(b, V3(0, 0, 0), V3(.092 if mann else .098, .070, .072)), .05)
        if mann:
            for s in (-1, 1):
                d = smin(d, ell(q, V3(s * .046, -.040, -.058), V3(.050, .036, .024)), .014)
                d = smin(d, ell(q, V3(s * .050, -.050, .056), V3(.036, .054, .018)), .016)          # Schulterblätter
                d = smin(d, ell(q, V3(s * .088, -.090, .012), V3(.026, .066, .046)), .022)           # breiter Rückenmuskel
                for i in range(3):
                    d = smin(d, ell(r, V3(s * .024, .052 - .040 * i, -.054), V3(.022, .021, .012)), .014)
            d = smax(d, -kapsel(q, V3(0, -.010, .092), V3(0, -.200, .080), .010), .018)
            d = smax(d, -kapsel(q, V3(0, -.040, -.088), V3(0, -.190, -.074), .005), .012)
        elif frau:
            for s in (-1, 1):
                d = smin(d, ell(q, V3(s * .046, -.066, -.062), V3(.040, .040, .034)), .022)
        d = d * G
        # Beine
        stoffkern = d
        for s, X in ((1, self.beinr), (-1, self.beinl)):
            if not X:
                continue
            hu = self.be + self.B[0] * s * .046 * G - self.B[1] * .020 * G
            kn, an = X[0], X[1] if len(X) > 1 else None
            e = eins(kn - hu)
            d = smin(d, kapsel(p, hu, kn, .070 * G, .044 * G), .035 * G)
            d = smin(d, kapsel(p, hu * .80 + kn * .20, hu * .30 + kn * .70, .066 * G, .053 * G), .03 * G)
            stoffkern = smin(stoffkern, kapsel(p, hu, hu + (kn - hu) * self.saum, .074 * G, .060 * G), .05 * G)
            d = smin(d, ell(p, kn, V3(.043, .043, .043) * G), .014 * G)
            if an is not None:
                d = smin(d, kapsel(p, kn, an, .040 * G, .024 * G), .018 * G)
                wa = eins(eins(an - kn) - e + 1e-6)                                                 # Wade liegt auf der Beugeseite
                d = smin(d, ell(np.stack([(p - (kn * .66 + an * .34 + wa * .012 * G)) @ v for v in schau(an - kn, wa)], 1), V3(0, 0, 0), V3(.036, .036, .080) * G), .018 * G)
                if len(X) > 2:
                    d = smin(d, fuss(p, an, X[2], G), .010 * G)
        # Arme
        for s, X, fa, rue in ((1, self.armr, self.haende[0], self.rue[0]), (-1, self.arml, self.haende[1], self.rue[1])):
            if not X:
                continue
            sh = self.sr if s > 0 else self.sl
            el = X[0]
            w = k * (1 if mann else .86)
            d = smin(d, ell(p, sh, V3(.047, .049, .047) * G * w), .024 * G)
            d = smin(d, kapsel(p, sh, el, .037 * G * w, .029 * G * w), .018 * G)
            if mann:
                d = smin(d, ell(np.stack([(p - (sh * .48 + el * .52)) @ v for v in schau(el - sh, UP if abs(eins(el - sh)[1]) < .9 else V3(1, 0, 0))], 1), V3(0, 0, 0), V3(.040, .042, .070) * G), .015 * G)
            if len(X) > 1:
                ha = X[1]
                d = smin(d, kapsel(p, el, ha, .031 * G * w, .0185 * G * w), .012 * G)
                d = smin(d, kapsel(p, el * .85 + ha * .15, el * .55 + ha * .45, .035 * G * w, .029 * G * w), .012 * G)
                d = smin(d, hand(p, ha, ha - el, rue, G * 1.06, fa, s), .006 * G)
        # Gewand: Oberfläche des Leibs, nach außen versetzt und in Falten gelegt
        if self.kleid == 'schurz':
            th = np.arctan2(b[:, 0], -b[:, 2])
            f = grat(5 * th + 60 * b[:, 1] + ph[2]) * .55 + grat(9 * th - 34 * b[:, 1] + ph[3]) * .45
            h = np.maximum(stoffkern - .010 * G - .011 * G * f, (np.abs(b[:, 1] + .012 + .020 * np.sin(th + ph[4])) - .062) * G)
            d = smin(d, h, .008 * G)
        elif self.kleid == 'kittel':
            y = (p - self.be) @ self.C[1] / G
            x = (p - self.be) @ self.C[0] / G
            z = (p - self.be) @ self.C[2] / G
            f = grat(x * 58 + 5 * np.sin(y * 17 + ph[5]) + ph[6]) * .45 + grat(x * 33 - 16 * y + 22 * z + ph[7]) * .35 + grat(z * 61 + 8 * y + ph[8]) * .20
            gu = np.exp(-((y - L * .42) / .030) ** 2)                                               # Gürtung zieht den Stoff ein
            h = stoffkern - (.016 - .010 * gu) * G - (.013 - .006 * gu) * G * f
            hals = (p - self.N) @ self.C[1] / G - .028 - .02 * np.abs((p - self.N) @ self.C[0] / G) / .1
            h = np.maximum(h, hals * G)
            d = smin(d, h * .9, .006 * G)
            for s, X in ((1, self.armr), (-1, self.arml)):                                          # kurze Ärmel
                if X:
                    sh = self.sr if s > 0 else self.sl
                    u = (p - sh) @ eins(X[0] - sh)
                    a = kapsel(p, sh, sh * .45 + X[0] * .55, .050 * G, .046 * G) - .008 * G * grat(u * 60 / G + 40 * (p @ self.C[2]) / G + ph[9])
                    d = smin(d, np.maximum(a, u - .6 * np.linalg.norm(X[0] - sh)), .012 * G)
        if self.rock:                                                                               # Rockbahn: Kern aus Kapseln von der Hüfte zum Saum
            P = [self.be] + self.rock
            r0 = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(self.rockr)), self.rockr) * G
            h, s, u, v = schlauch(p, P, r0)
            e1, e2 = self.rockachsen or (self.B[0], self.B[2])                                        # Querachsen der Bahn, bei Liegenden anders als beim Stand
            w = np.arctan2(v @ e1, v @ e2)
            h = h - (.010 + .014 * np.clip(s / .5, 0, 1)) * G * (grat(7 * w + 2.2 * np.sin(s * 5 + ph[10])) * .55 + grat(12 * w - 3 * s + ph[11]) * .45)
            d = smin(d, h, .03 * G)
        # Hals und Kopf
        d = smin(d, kapsel(p, self.N + self.C[1] * .010 * G, self.ko - self.R[1] * .030 * G + self.R[2] * .012 * G, .041 * G * (1 if mann else .82), .035 * G * (1 if mann else .82)), .022 * G)
        ha = self.N * .42 + self.ko * .58 - self.R[1] * .012 * G                                      # Kapuzenmuskel vom Nacken zu den Schultern
        for sh in (self.sr, self.sl):
            d = smin(d, kapsel(p, ha, self.N * .25 + sh * .75 + self.C[2] * .010 * G, .022 * G, (.034 if mann else .026) * G), .030 * G)
        g = G * self.kopfg * 1.05
        h = (p - self.ko) @ self.R.T / g
        return smin(d, kopf_(h, V3(0, 0, 0), 0, 0, 0, self.haar, ph[0]) * g, .010 * G)


class Szene:
    """mehrere Abstandsfelder in Metern; jedes Teil wird nur in seinem Kasten ausgewertet. teile: [(Funktion, lo, hi, Übergang)]"""

    def __init__(self, teile, boden=None):
        self.t = [(f, np.asarray(a, float), np.asarray(b, float), k) for f, a, b, k in teile]
        self.lo, self.hi = np.min([a for _, a, _, _ in self.t], 0), np.max([b for _, _, b, _ in self.t], 0)
        self.boden = boden                                       # unter dieser Fläche (Funktion von p) braucht es keine Figur

    def __call__(self, p):
        d = np.full(len(p), 9.0)
        for f, a, b, k in self.t:
            m = np.all((p > a - .02) & (p < b + .02), 1)
            if m.any():
                e = f(p[m])
                # Der Kasten schneidet das Feld nicht hart ab: am Rand wächst der Abstand stetig weiter
                d[m] = smin(d[m], e, k)
        if self.boden is not None:
            d = np.maximum(d, self.boden(p))
        return d


def teil(f, k=.02, rand=.0):
    return (f, f.lo - rand, f.hi + rand, k)


def zug(P, R, k=.02, **kw):
    """Schlauch als Szenenteil; kw: schuppe, tief, ab"""
    P, m = np.asarray(P, float), max(R) + .05
    return ((lambda p: schweif(p, P, R, **kw)), P.min(0) - m, P.max(0) + m, k)


def flaeche_(f, Q, k=.01, m=.06):
    """beliebige Funktion mit Kasten um die Punkte Q"""
    Q = np.asarray(Q, float).reshape(-1, 3)
    return (f, Q.min(0) - m, Q.max(0) + m, k)
