"""Zierbausteine der Königin-Carola-Brücke: Drehkörper, gezogene Profile, Ranken, Blätter, Werksteine.

Alle Körper entstehen als Gitter aus Punkten (Brückensystem s, t, y wie in bruecken/kit.py) mit geglätteten Normalen: Flächen, die
flacher als der Knickwinkel aneinanderstoßen, werden rund schattiert, schärfere Kanten bleiben scharf.
"""
import math

import numpy as np

TAU = 2 * math.pi
UP = np.array([0.0, 0.0, 1.0])


def E(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def gitter(k, mat, G, zu=False, knick=38.0, kind=0, aussen=None, flip=1.0, uv=None, top=None, base=None, wet=0.0, breite=1.0, key=None, u0=0.0):
    """G: (Reihen, Punkte, 3). zu: die Reihe schließt sich. aussen: Punkt oder Punktfeld im Inneren, von dem die Normalen wegzeigen"""
    G = np.asarray(G, float)
    if zu:
        G = np.concatenate([G, G[:, :1]], 1)
    m, n = G.shape[:2]
    a, b, c, d = G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]
    F = np.cross(c - a, d - b)
    L = np.linalg.norm(F, axis=2)
    F = F / np.maximum(L, 1e-12)[..., None]
    mid = (a + b + c + d) / 4
    if aussen is not None:
        w = float((np.einsum("ijk,ijk->ij", F, mid - np.asarray(aussen, float)) * L).sum())
        F = F * (1.0 if w > 0 else -1.0)
    else:
        F = F * flip
    # Eckennormalen: Mittel der Nachbarflächen innerhalb des Knickwinkels
    cosk = math.cos(math.radians(knick))
    N = np.zeros((m - 1, n - 1, 4, 3))
    W = F * L[..., None]
    for q, (di, dj) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        s = np.zeros_like(F)
        for ai in (di - 1, di):
            for aj in (dj - 1, dj):
                I = np.arange(m - 1) + ai
                J = np.arange(n - 1) + aj
                J = J % (n - 1) if zu else J
                ok = ((I >= 0) & (I < m - 1))[:, None] & ((J >= 0) & (J < n - 1))[None, :]
                X = F[np.clip(I, 0, m - 2)][:, np.clip(J, 0, n - 2)]
                Y = W[np.clip(I, 0, m - 2)][:, np.clip(J, 0, n - 2)]
                ok = ok & (np.einsum("ijk,ijk->ij", X, F) > cosk)
                s += Y * ok[..., None]
        bad = np.linalg.norm(s, axis=2) < 1e-12
        s[bad] = F[bad]
        N[:, :, q] = E(s)
    if uv is None:
        du = np.linalg.norm(np.diff(G, axis=1), axis=2).max(0)
        dv = np.linalg.norm(np.diff(G, axis=0), axis=2).max(1)
        u, v = np.r_[0, np.cumsum(du)] + u0, np.r_[0, np.cumsum(dv)]
        uv = np.stack(np.meshgrid(u, v), 2)
        breite = max(float(v[-1]), 0.02) if breite is None else breite
    uv = np.asarray(uv, float)
    Q = np.stack([a, b, c, d], 2)
    U = np.stack([uv[:-1, :-1], uv[:-1, 1:], uv[1:, 1:], uv[1:, :-1]], 2)
    P, NN, UU = [], [], []
    for tri in ((0, 1, 2), (0, 2, 3)):
        p = Q[:, :, tri].reshape(-1, 3, 3)
        g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        ok = np.einsum("ij,ij->i", g, g) > 1e-16
        nn = N[:, :, tri].reshape(-1, 3, 3)
        uu = U[:, :, tri].reshape(-1, 3, 2)
        fl = np.einsum("ij,ij->i", g, F.reshape(-1, 3)) > 0
        for X in (p, nn, uu):
            X[fl] = X[fl][:, [0, 2, 1]]
        leer = np.linalg.norm(nn, axis=2) < .5             # verschwundene Eckennormale: Normale des Dreiecks
        nn[leer] = np.repeat(-E(np.where(fl[:, None], -g, g))[:, None], 3, 1)[leer]
        P.append(p[ok]), NN.append(nn[ok]), UU.append(uu[ok])
    P, NN, UU = (np.concatenate(x) for x in (P, NN, UU))
    if not len(P):
        return
    S = P[:, :, 0].mean(1) if key is None else np.full(len(P), float(key))
    B = np.floor(S / k.chunk + 0.5).astype(int)
    for z in np.unique(B):
        q = k._bucket(mat, z * k.chunk)
        o = B == z
        p = P[o].reshape(-1, 3)
        q["p"].extend(p)
        q["n"].extend(NN[o].reshape(-1, 3))
        q["uv"].extend(map(tuple, UU[o].reshape(-1, 2)))
        t2 = (top - p[:, 2]) if top is not None else np.full(len(p), 3.0)
        b2 = (p[:, 2] - base) if base is not None else np.full(len(p), 30.0)
        q["uv2"].extend(zip(t2.tolist(), b2.tolist()))
        q["c"].extend([(1.0, kind / 16.0, min(breite / 2.0, 1.0), wet)] * len(p))


def dreh(k, mat, c, prof, seg=16, a0=0.0, a1=TAU, welle=None, blick=None, **kw):
    """Drehkörper um die Senkrechte durch c = (s, t, y); prof: (Halbmesser, Höhe). welle(Winkel, Höhe) -> Faktor auf den Halbmesser.
    blick: "innen" für Flächen, die zur Achse zeigen, "unten" für Untersichten"""
    prof = np.asarray(prof, float)
    voll = abs(a1 - a0 - TAU) < 1e-6
    A = np.linspace(a0, a1, seg + 1)[:-1] if voll else np.linspace(a0, a1, seg + 1)
    r = prof[:, :1] * np.ones(len(A))
    if welle is not None:
        r = r * np.array([[welle(a, y) for a in A] for y in prof[:, 1]])
    G = np.stack([c[0] + r * np.cos(A), c[1] + r * np.sin(A), c[2] + prof[:, 1:] * np.ones(len(A))], 2)
    achse = np.stack([np.full((len(prof) - 1, len(A) if voll else len(A) - 1), v) for v in (c[0], c[1], c[2] + float(prof[:, 1].mean()))], 2)
    if abs(prof[:, 1].max() - prof[:, 1].min()) > 0.3 * prof[:, 0].max():
        achse[..., 2] = (c[2] + (prof[:-1, 1] + prof[1:, 1]) / 2)[:, None]
    kw.setdefault("breite", 0.4)
    if blick == "innen":
        g = np.concatenate([G, G[:, :1]], 1) if voll else G
        achse = (g[:-1, :-1] + g[1:, :-1] + g[:-1, 1:] + g[1:, 1:]) / 2 - achse
    elif blick == "unten":
        achse = np.array([c[0], c[1], c[2] + 99.0])
    gitter(k, mat, G, zu=voll, aussen=achse, **kw)


def rundung(r0, y0, r1, y1, n=5, bauch=1.0):
    """Viertelbogen zwischen zwei Profilpunkten; bauch > 0 wölbt nach außen (Wulst), < 0 nach innen (Kehle)"""
    o = []
    for i in range(n + 1):
        f = i / n * math.pi / 2
        if bauch > 0:
            o.append((r0 + (r1 - r0) * math.sin(f), y0 + (y1 - y0) * (1 - math.cos(f))))
        else:
            o.append((r0 + (r1 - r0) * (1 - math.cos(f)), y0 + (y1 - y0) * math.sin(f)))
    return o


def wulst(r, y0, y1, d, n=6):
    """halbrunder Ring auf dem Halbmesser r"""
    return [(r + d * math.sin(math.pi * i / n), y0 + (y1 - y0) * (1 - math.cos(math.pi * i / n)) / 2) for i in range(n + 1)]


def zug(k, mat, pfad, quer, prof, **kw):
    """Profil (Abstand nach außen, Höhe) entlang eines Pfads; quer: waagerechte Außenrichtung je Punkt"""
    pfad, quer, prof = np.asarray(pfad, float), np.asarray(quer, float), np.asarray(prof, float)
    G = pfad[None] + quer[None] * prof[:, None, :1] + UP * prof[:, None, 1:]
    kw.setdefault("breite", 0.0)
    flip = kw.pop("flip", None)
    if flip is None:
        # Außenseite: von der Mitte des Profils weg
        m = prof.mean(0)
        kw["aussen"] = (pfad + quer * m[0] + UP * m[1])[None, :-1]
    else:
        kw["flip"] = flip
    gitter(k, mat, G, **kw)


def rohr(k, mat, P, R, seg=6, flach=1.0, n0=None, kappen=True, **kw):
    """Stab entlang P mit wechselndem Halbmesser; flach < 1 drückt ihn in Richtung n0 zusammen (geschmiedete Ranke, Gussrelief)"""
    P = np.asarray(P, float)
    R = np.full(len(P), float(R)) if np.ndim(R) == 0 else np.asarray(R, float)
    T = E(np.gradient(P, axis=0))
    if n0 is None:
        n0 = UP if abs(T[:, 2]).mean() < 0.8 else np.array([1.0, 0, 0])
    X = E(np.cross(T, np.asarray(n0, float)))
    Y = np.cross(X, T)
    A = np.linspace(0, TAU, seg + 1)[:-1] + (math.pi / seg)
    G = P[:, None] + (X[:, None] * np.cos(A)[None, :, None] + Y[:, None] * np.sin(A)[None, :, None] * flach) * R[:, None, None]
    if kappen:
        G = np.concatenate([np.repeat(P[:1, None], seg, 1), G, np.repeat(P[-1:, None], seg, 1)])
        P = np.concatenate([P[:1], P, P[-1:]])
    mitte = ((P[:-1] + P[1:]) / 2)[:, None]
    kw.setdefault("breite", 0.12)
    kw.setdefault("knick", 62.0)
    gitter(k, mat, G, zu=True, aussen=mitte, **kw)


def spirale(c, r, a0, dreh_, enge=0.24, n=22):
    """eingerollte Linie: beginnt außen im Winkel a0 mit Halbmesser r, läuft dreh_ Umdrehungen (Vorzeichen = Richtung) nach innen"""
    f = np.linspace(0, 1, n)
    q = r * (enge ** f)
    a = a0 + dreh_ * TAU * f
    return np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1)


def eben(O, ex, ey, P2):
    """Punkte einer Zeichenebene in den Raum legen"""
    P2 = np.asarray(P2, float)
    return np.asarray(O, float) + P2[:, :1] * np.asarray(ex, float) + P2[:, 1:2] * np.asarray(ey, float)


def kurve(P, n=8):
    """Catmull-Rom durch die Punkte"""
    P = np.asarray(P, float)
    Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False):
            o.append(0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [P[-1]])


def ellipsoid(k, mat, c, ax, ay, az, seg=14, ring=9, halb=False, **kw):
    """ax, ay in der Fläche, az nach außen; halb: nur die äußere Hälfte"""
    c, ax, ay, az = (np.asarray(v, float) for v in (c, ax, ay, az))
    b = np.linspace(0, math.pi / 2 if halb else math.pi, ring)
    a = np.linspace(0, TAU, seg + 1)[:-1]
    G = c + (np.sin(b)[:, None, None] * (np.cos(a)[None, :, None] * ax + np.sin(a)[None, :, None] * ay)) + np.cos(b)[:, None, None] * az
    kw.setdefault("breite", 0.3)
    gitter(k, mat, G, zu=True, aussen=c - (az * 0.2 if halb else 0), knick=80, **kw)


def blatt(k, mat, O, ex, ey, ez, L, B, roll=0.35, lappen=4, dick=0.02, n=16, **kw):
    """Akanthusblatt: wächst von O in Richtung ey, Breite ex, wölbt sich nach ez und rollt an der Spitze nach außen"""
    O, ex, ey, ez = np.asarray(O, float), E(ex), E(ey), E(ez)
    V_ = np.linspace(0, 1, n)
    U_ = np.linspace(-1, 1, 9)
    form = np.sin(np.pi * np.clip(V_ * 0.86 + 0.12, 0, 1)) ** 0.75
    kerbe = 1 - 0.22 * np.abs(np.sin(np.pi * lappen * V_)) ** 3
    th = roll * math.pi * 1.6 * np.clip(V_ - 0.45, 0, 1) ** 1.6 / 0.38
    dy, dz = np.cos(th), np.sin(th)
    y = np.r_[0, np.cumsum((dy[1:] + dy[:-1]) / 2)] / (n - 1) * L
    z = np.r_[0, np.cumsum((dz[1:] + dz[:-1]) / 2)] / (n - 1) * L
    G = np.zeros((n, 9, 3))
    for j, u in enumerate(U_):
        w = B / 2 * u * form * (kerbe if abs(u) > 0.7 else 1)
        rip = dick * (1.3 * (abs(u) < 0.05) + 0.55 * math.cos(u * 3 * math.pi)) * form - 0.10 * B * u * u * form
        G[:, j] = O + ex * w[:, None] + ey * (y - rip * np.sin(th))[:, None] + ez * (z + rip * np.cos(th) + dick)[:, None]
    kw.setdefault("breite", 0.3)
    hinten = O + ey * (y[:-1, None, None] + y[1:, None, None]) / 2 + ez * ((z[:-1, None, None] + z[1:, None, None]) / 2) - (ez * np.cos(th[:-1])[:, None, None] - ey * np.sin(th[:-1])[:, None, None]) * 0.5
    gitter(k, mat, G, aussen=np.broadcast_to(hinten, (n - 1, 1, 3)), knick=50, **kw)
    # Rückseite, sonst ist das Blatt von hinten durchsichtig
    gitter(k, mat, G - ez * dick * 0.6, aussen=2 * G[:-1, :-1] - np.broadcast_to(hinten, (n - 1, 1, 3)), knick=50, **kw)


def perlen(k, mat, P, r, az=None, seg=8, halb=True, **kw):
    """Perlstab: Halbkugeln (nach az) oder Kugeln an den Punkten"""
    for i, p in enumerate(np.asarray(P, float)):
        z = E(az[i] if np.ndim(az) == 2 else az) if az is not None else UP
        x = E(np.cross(z, UP if abs(z[2]) < 0.9 else np.array([1.0, 0, 0])))
        ellipsoid(k, mat, p, x * r, np.cross(z, x) * r, z * r, seg, 4 if halb else 6, halb=halb, **kw)


def _flaechen(k, mat, P, N, UV, kind, breite, wet, top, base):
    """fertige Dreiecke (m, 3, 3) in das Kit legen, Umlauf wie Kit.tri"""
    g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    fl = np.einsum("ij,ij->i", g, N.sum(1)) > 0
    for X in (P, N, UV):
        X[fl] = X[fl][:, [0, 2, 1]]
    q = k._bucket(mat, float(P[:, :, 0].mean()))
    p = P.reshape(-1, 3)
    q["p"].extend(p)
    q["n"].extend(N.reshape(-1, 3))
    q["uv"].extend(map(tuple, UV.reshape(-1, 2)))
    q["uv2"].extend(zip(((top - p[:, 2]) if top is not None else np.full(len(p), 3.0)).tolist(), ((p[:, 2] - base) if base is not None else np.full(len(p), 30.0)).tolist()))
    q["c"].extend([(1.0, kind / 16.0, min(breite / 2.0, 1.0), wet)] * len(p))


def werkstein(k, mat, c, ax, ay, az, fase=0.02, nr=0, kind=4, sicht="+x-x+y-y+z-z", rauh=0.0, breite=0.0, wet=0.0, top=None, base=None, **_):
    """Quader mit gefasten Kanten; Halbachsen ax (Länge), ay (nach außen), az (hoch). rauh: bossierte Ansicht (+ay), Höhe der Bosse.
    Jede Fase wird nur einmal gebaut und zwischen den beiden Flächennormalen rund schattiert"""
    c = np.asarray(c, float)
    A = [np.asarray(v, float) for v in (ax, ay, az)]
    l = np.array([float(np.linalg.norm(v)) for v in A])
    X = np.array([v / x for v, x in zip(A, l)])
    f = min(fase, 0.45 * l.min())
    u0 = 1.35 * nr + 0.67
    da = {(i, s): ("+" if s > 0 else "-") + "xyz"[i] in sicht for i in range(3) for s in (-1, 1)}
    ein = {q: f if v else 0.0 for q, v in da.items()}           # Fasen nur zu sichtbaren Nachbarflächen
    PP, NN, UU = [], [], []

    def uv(q, i):
        w = (q - c) @ X.T
        return (w[..., 0] + u0, w[..., 2]) if i == 1 else ((w[..., 0] + u0, w[..., 1]) if i == 2 else (w[..., 1] + u0, w[..., 2]))

    def eck(i, s, a, b):
        """Ecke der Fläche (i, s) in den Richtungen a, b = -1 oder 1 der beiden anderen Achsen"""
        j, m = [q for q in range(3) if q != i]
        return c + X[i] * s * l[i] + X[j] * a * (l[j] - ein[j, a]) + X[m] * b * (l[m] - ein[m, b])

    def lege(Q, N, i):
        Q, N = np.asarray(Q), np.asarray(N)
        U = np.stack(uv(Q, i), -1)
        for d in ((0, 1, 2), (0, 2, 3))[:len(Q) - 2]:
            PP.append(Q[list(d)]), NN.append(N[list(d)]), UU.append(U[list(d)])
    for (i, s), v in da.items():
        if not v:
            continue
        n = X[i] * s
        E4 = [eck(i, s, a, b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if rauh and i == 1 and s > 0:
            na, nb = (5, 4) if l[0] > .3 else (4, 4)
            G = np.zeros((nb, na, 3))
            for q in range(nb):
                for r in range(na):
                    u, w = r / (na - 1), q / (nb - 1)
                    p = (E4[0] * (1 - u) + E4[1] * u) * (1 - w) + (E4[3] * (1 - u) + E4[2] * u) * w
                    if 0 < q < nb - 1 and 0 < r < na - 1:
                        p = p + X[0] * (.10 * l[0] * math.sin(nr * 5.3 + q * 7 + r)) + n * rauh * (0.80 + 0.35 * math.sin(nr * 12.9 + r * 4.1 + q * 7.7))
                    G[q, r] = p
            M = np.zeros_like(G)
            for q in range(nb - 1):
                for r in range(na - 1):
                    g = np.cross(G[q, r + 1] - G[q, r], G[q + 1, r] - G[q, r])
                    g = g if g @ n > 0 else -g
                    for z in ((q, r), (q, r + 1), (q + 1, r), (q + 1, r + 1)):
                        M[z] += g
            M = E(M)
            for q in range(nb - 1):
                for r in range(na - 1):
                    lege([G[q, r], G[q, r + 1], G[q + 1, r + 1], G[q + 1, r]], [M[q, r], M[q, r + 1], M[q + 1, r + 1], M[q + 1, r]], i)
        else:
            lege(E4, [n] * 4, i)
        for j in range(i + 1, 3):                              # Fasen zu den folgenden Achsen
            m = 3 - i - j
            for r in (-1, 1):
                if da[j, r]:
                    A_ = lambda e: c + X[i] * s * l[i] + X[j] * r * (l[j] - f) + X[m] * e * (l[m] - ein[m, e])
                    B_ = lambda e: c + X[i] * s * (l[i] - f) + X[j] * r * l[j] + X[m] * e * (l[m] - ein[m, e])
                    lege([A_(-1), A_(1), B_(1), B_(-1)], [n, n, X[j] * r, X[j] * r], i if i == 1 else j)
    for a in (-1, 1):
        for b in (-1, 1):
            for d in (-1, 1):
                if da[0, a] and da[1, b] and da[2, d]:
                    e = np.array([a, b, d])
                    Q = [c + (X * (e * (l - f * (np.arange(3) != i)))[:, None]).sum(0) for i in range(3)]
                    lege(Q, [X[i] * e[i] for i in range(3)], 1)
    P, N, U = np.array(PP), np.array(NN), np.array(UU)
    _flaechen(k, mat, P, N, U, kind, breite, wet, top, base)


def scheibe(k, mat, O, ex, ey, n, P2, dick, **kw):
    """ausgeschnittene Platte aus einem Umriss (auch einspringend), mittig um O, Dicke dick in Richtung n"""
    import kit
    ex, ey, n = E(ex), E(ey), E(n)
    P = [np.asarray(O, float) + ex * a + ey * b for a, b in P2]
    k.plate(mat, P, n, dick, kw.pop("kind", 0), **{q: v for q, v in kw.items() if q in ("top", "base", "wet")})
