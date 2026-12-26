"""Bauhilfen der Villa Ilgen: glatte Gitter, Rundstäbe, Kehlungen und Reliefzier auf dem Netz aus tools/blender/stadtteile/lib.py.

Hausraster: x längs der Gartenfront nach Osten, y über dem Fußboden der Vorhalle, z nach Süden. Farben für shaders/landmark_stone.gdshader."""
import math
import os
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.abspath(os.path.join(HIER, "..", "..", ".."))
sys.path[:0] = [os.path.join(WURZEL, "tools", "blender", "stadtteile")]

from bau import Rahmen, bogen, dreh, eck, fenster, leibung, leiste, st, umlauf, wand, zwischen  # noqa: E402,F401
from lib import Netz, eins, kasten_profil, schreibe, v  # noqa: E402,F401

UP = v(0, 1, 0)
TAU = 2 * math.pi


def E(a):
    a = np.asarray(a, float)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def gitter(n, mat, G, farbe=st(0.4, 0.0), zu=False, knick=38.0, aussen=None, flip=1.0, uv=None):
    """G (Reihen, Punkte, 3). zu: Reihe schließt sich. aussen: Punkt oder Punktfeld, von dem die Fläche wegzeigt. Kanten über dem Knickwinkel bleiben scharf"""
    G = np.asarray(G, float)
    if zu:
        G = np.concatenate([G, G[:, :1]], 1)
    m, k = G.shape[:2]
    a, b, c, d = G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]
    F = np.cross(c - a, d - b)
    L = np.linalg.norm(F, axis=2)
    F = F / np.maximum(L, 1e-12)[..., None]
    if aussen is not None:
        w = float((np.einsum("ijk,ijk->ij", F, (a + b + c + d) / 4 - np.asarray(aussen, float)) * L).sum())
        F = F * (1.0 if w > 0 else -1.0)
    else:
        F = F * flip
    ck = math.cos(math.radians(knick))
    W = F * L[..., None]
    N = np.zeros((m - 1, k - 1, 4, 3))
    for q, (di, dj) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        s = np.zeros_like(F)
        for ai in (di - 1, di):
            for aj in (dj - 1, dj):
                I, J = np.arange(m - 1) + ai, np.arange(k - 1) + aj
                J = J % (k - 1) if zu else J
                ok = ((I >= 0) & (I < m - 1))[:, None] & ((J >= 0) & (J < k - 1))[None]
                I, J = np.clip(I, 0, m - 2), np.clip(J, 0, k - 2)
                ok = ok & (np.einsum("ijk,ijk->ij", F[I][:, J], F) > ck)
                s += W[I][:, J] * ok[..., None]
        leer = np.linalg.norm(s, axis=2) < 1e-12
        s[leer] = F[leer]
        N[:, :, q] = E(s)
    if uv is None:
        du, dv = np.linalg.norm(np.diff(G, axis=1), axis=2).max(0), np.linalg.norm(np.diff(G, axis=0), axis=2).max(1)
        uv = np.stack(np.meshgrid(np.r_[0, np.cumsum(du)] + G[0, 0, 0], np.r_[0, np.cumsum(dv)] + G[0, 0, 1]), 2)
    uv = np.asarray(uv, float)
    Q, U = np.stack([a, b, c, d], 2), np.stack([uv[:-1, :-1], uv[:-1, 1:], uv[1:, 1:], uv[1:, :-1]], 2)
    # kürzere Diagonale, sonst entstehen auf gewölbten Flächen Grate
    kurz = np.linalg.norm(a - c, axis=2) <= np.linalg.norm(b - d, axis=2)
    for t1, t2 in (((0, 1, 2), (0, 1, 3)), ((0, 2, 3), (1, 2, 3))):
        T = np.where(kurz[..., None], np.array(t1), np.array(t2))
        I, J = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing="ij")
        p, nn, uu = (X[I[..., None], J[..., None], T].reshape(-1, 3, X.shape[-1]) for X in (Q, N, U))
        g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        ok = (g * g).sum(1) > 1e-16
        dreh_ = (g * F.reshape(-1, 3)).sum(1) < 0
        for X in (p, nn, uu):
            X[dreh_] = X[dreh_][:, [0, 2, 1]]
        if ok.any():
            p, nn, uu = p[ok].reshape(-1, 3), nn[ok].reshape(-1, 3), uu[ok].reshape(-1, 2)
            n._rein(mat, p, nn, uu, np.repeat(np.asarray(farbe, float)[None], len(p), 0))


def drehk(n, mat, c, prof, seg=16, a0=0.0, a1=TAU, farbe=st(0.4, 0.0), knick=38.0, welle=None):
    """Drehkörper um die Senkrechte durch c (x, y, z); prof [(Halbmesser, Höhe)] von unten nach oben, Höhe ab c"""
    prof = np.asarray(prof, float)
    voll = abs(a1 - a0 - TAU) < 1e-6
    A = np.linspace(a0, a1, seg + 1)[:-1] if voll else np.linspace(a0, a1, seg + 1)
    r = prof[:, :1] * np.ones(len(A)) if welle is None else np.array([[q[0] * welle(a, i) for a in A] for i, q in enumerate(prof)])
    G = np.stack([c[0] + r * np.cos(A), c[1] + prof[:, 1:] * np.ones(len(A)), c[2] - r * np.sin(A)], 2)
    gitter(n, mat, G, farbe, voll, knick, flip=1.0, uv=np.stack(np.meshgrid(np.r_[A, A[-1] + A[1] - A[0]][:len(A) + voll] * float(prof[:, 0].max()), c[1] + prof[:, 1]), 2))


def rundstab(n, mat, P, r, seg=6, farbe=st(0.4, 0.0), flach=1.0, n0=None, kappen=True, knick=62.0, zu=False):
    """Stab entlang P mit wechselndem Halbmesser r; flach < 1 drückt ihn in Richtung n0 zusammen"""
    P = np.asarray(P, float)
    r = np.full(len(P), float(r)) if np.ndim(r) == 0 else np.asarray(r, float)
    T = E(np.gradient(P, axis=0))
    if n0 is None:
        n0 = UP if abs(T[:, 1]).mean() < 0.8 else v(1, 0, 0)
    X = E(np.cross(T, np.asarray(n0, float)))
    Y = np.cross(X, T)
    A = np.linspace(0, TAU, seg + 1)[:-1] + math.pi / seg
    G = P[:, None] + (X[:, None] * np.cos(A)[None, :, None] + Y[:, None] * np.sin(A)[None, :, None] * flach) * r[:, None, None]
    if kappen:
        G = np.concatenate([np.repeat(P[:1, None], seg, 1), G, np.repeat(P[-1:, None], seg, 1)])
        P = np.concatenate([P[:1], P, P[-1:]])
    gitter(n, mat, G, farbe, True, knick, aussen=((P[:-1] + P[1:]) / 2)[:, None])


def ellips(n, mat, c, ax, ay, az, seg=8, ring=4, halb=True, farbe=st(0.4, 0.0)):
    """Ellipsoid: ax, ay in der Fläche, az nach außen; halb: nur die äußere Hälfte"""
    c, ax, ay, az = (np.asarray(q, float) for q in (c, ax, ay, az))
    b = np.linspace(0, math.pi / 2 if halb else math.pi, ring)
    a = np.arange(seg) * TAU / seg
    G = c + np.sin(b)[:, None, None] * (np.cos(a)[None, :, None] * ax + np.sin(a)[None, :, None] * ay) + np.cos(b)[:, None, None] * az
    gitter(n, mat, G, farbe, True, 80.0, aussen=c - (az * 0.2 if halb else 0))


def kehlung(n, mat, R, linie, prof, farbe=st(0.35, 0.0), zu=False, enden=True, knick=30.0, t=0.0):
    """Profil [(quer, vor)] auf Gehrung entlang eines Linienzugs [(x, y)] der Wandebene. quer: links der Laufrichtung, vor: vor der Wand"""
    P = np.asarray(linie, float)
    d = np.diff(np.vstack([P, P[:1]]) if zu else P, axis=0)
    L = np.linalg.norm(d, axis=1)
    d = d / L[:, None]
    q = np.c_[-d[:, 1], d[:, 0]]
    m = []
    for i in range(len(P)):
        a, b = (q[i - 1] if (i or zu) else q[0]), (q[i] if i < len(q) else q[-1])
        m.append((a + b) / (1 + a @ b))
    m, prof = np.array(m), np.asarray(prof, float)
    if zu:
        P, m = np.vstack([P, P[:1]]), np.vstack([m, m[:1]])
    G = np.array([[R.p(*(p + w * a), t - b) for p, w in zip(P, m)] for a, b in prof])
    s = np.r_[0, np.cumsum(L)]
    w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    # Außenseite: links der Laufrichtung des Profils
    fl = np.cross(G[1, 1] - G[0, 0], G[1, 0] - G[0, 1])
    dp = prof[1] - prof[0]
    soll = R.a * (dp[0]) - (R.u * m[0][0] + UP * m[0][1]) * dp[1]
    gitter(n, mat, G, farbe, False, knick, flip=1.0 if fl @ soll > 0 else -1.0, uv=np.stack(np.meshgrid(s + P[0][0], w + P[0][1]), 2))
    if enden and not zu:
        for i, vz in ((0, -1), (len(P) - 1, 1)):
            e = [R.p(*(P[i] + m[i] * a), t - b) for a, b in prof] + [R.p(*(P[i] + m[i] * a), t) for a in (prof[-1][0], prof[0][0])]
            e = [x for j, x in enumerate(e) if j == 0 or np.linalg.norm(x - e[j - 1]) > 1e-5]
            if np.linalg.norm(e[0] - e[-1]) < 1e-5:
                e.pop()
            nn = (R.u * d[min(i, len(d) - 1)][0] + UP * d[min(i, len(d) - 1)][1]) * vz
            f = sum(np.cross(e[j] - e[0], e[j + 1] - e[0]) for j in range(1, len(e) - 1))
            n.vieleck(mat, e if f @ nn > 0 else e[::-1], farbe, None, nn)


def scheibe(n, mat, R, um, t0, vor, farbe=st(0.35, 0.0), knick=35.0, hinten=False):
    """Umriss [(x, y)] in der Wandebene, von der Tiefe t0 um vor nach außen gezogen: Vorderfläche und Rand"""
    um = np.asarray(um, float)
    j = np.roll(um, -1, 0)
    if (um[:, 0] * j[:, 1] - j[:, 0] * um[:, 1]).sum() < 0:
        um = um[::-1]
    n.vieleck(mat, [R.p(x, y, t0 - vor) for x, y in um], farbe, [(x, y) for x, y in um], R.a)
    if hinten:
        n.vieleck(mat, [R.p(x, y, t0) for x, y in um[::-1]], farbe, None, -R.a)
    gitter(n, mat, np.array([[R.p(x, y, t0) for x, y in um], [R.p(x, y, t0 - vor) for x, y in um]]), farbe, True, knick, aussen=R.p(*um.mean(0), t0 - vor / 2))


def block(n, mat, R, x0, x1, y0, y1, vor, farbe=st(0.35, 0.0), t=0.0, fase=0.0, ohne=""):
    """Quader vor der Wand; fase: gebrochene Vorderkanten. ohne: weggelassene Seiten aus l r o u"""
    f = fase
    A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B = [(x0 + f, y0 + f), (x1 - f, y0 + f), (x1 - f, y1 - f), (x0 + f, y1 - f)]
    n.vieleck(mat, [R.p(x, y, t - vor) for x, y in B], farbe, B, R.a)
    for i, s in enumerate("uro" + "l"):
        j = (i + 1) % 4
        if s not in ohne:
            n.vieleck(mat, [R.p(*A[i], t), R.p(*A[j], t), R.p(*A[j], t - vor + f), R.p(*A[i], t - vor + f)], farbe)
        if f:
            n.vieleck(mat, [R.p(*A[i], t - vor + f), R.p(*A[j], t - vor + f), R.p(*B[j], t - vor), R.p(*B[i], t - vor)], farbe)


def spirale(c, r, a0, um, enge=0.22, k=18):
    """Schnecke: beginnt außen im Winkel a0 mit Halbmesser r und läuft um Umdrehungen (Vorzeichen: Richtung) nach innen"""
    f = np.linspace(0, 1, k)
    q, a = r * enge ** f, a0 + um * TAU * f
    return np.c_[c[0] + q * np.cos(a), c[1] + q * np.sin(a)]


def kurve(P, k=6):
    """Catmull-Rom durch die Punkte"""
    P = np.asarray(P, float)
    Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, k, endpoint=False):
            o.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o + [P[-1]])


def ranke(n, mat, R, P2, r, vor=0.02, t=0.0, seg=5, flach=0.7, farbe=st(0.4, 0.0), kappen=True):
    """Reliefstab auf der Wandebene"""
    rundstab(n, mat, [R.p(x, y, t - vor) for x, y in P2], r, seg, farbe, flach, R.a, kappen)


def akanthus(n, mat, O, ex, ey, ez, L, B, roll=0.5, lappen=3, dick=0.012, k=9, q=7, farbe=st(0.4, 0.0), rueck=True):
    """Akanthusblatt: wächst von O nach ey, Breite längs ex, wölbt sich nach ez und rollt an der Spitze nach außen"""
    O, ex, ey, ez = np.asarray(O, float), E(ex), E(ey), E(ez)
    V, U = np.linspace(0, 1, k), np.linspace(-1, 1, q)
    form = np.where(V < 0.45, 0.74 + 0.26 * np.sin(V / 0.45 * math.pi / 2), np.sqrt(np.maximum(1 - ((V - 0.45) / 0.56) ** 2, 0.02)))
    kerbe = 1 - 0.34 * np.abs(np.sin(math.pi * lappen * V)) ** 2
    th = roll * math.pi * 1.25 * np.clip(V - 0.42, 0, 1) ** 1.5 / 0.44
    dy, dz = np.cos(th), np.sin(th)
    y = np.r_[0, np.cumsum((dy[1:] + dy[:-1]) / 2)] / (k - 1) * L
    z = np.r_[0, np.cumsum((dz[1:] + dz[:-1]) / 2)] / (k - 1) * L
    G = np.zeros((k, q, 3))
    for j, u in enumerate(U):
        w = B / 2 * u * form * (kerbe if abs(u) > 0.7 else 1)
        rip = dick * (1.6 * (abs(u) < 0.05) - 0.8 * (0.4 < abs(u) < 0.6) + 0.5 * (abs(u) > 0.9)) * form - 0.14 * B * u * u * form
        G[:, j] = O + ex * w[:, None] + ey * (y - rip * np.sin(th))[:, None] + ez * (z + rip * np.cos(th) + dick)[:, None]
    hinten = O + ey * y[:, None, None] + ez * z[:, None, None] - (ez * np.cos(th)[:, None, None] - ey * np.sin(th)[:, None, None]) * 0.5
    gitter(n, mat, G, farbe, False, 55.0, aussen=((hinten[1:] + hinten[:-1]) / 2))
    if rueck:
        s = k // 2
        H = (G - (ez * np.cos(th)[:, None, None] - ey * np.sin(th)[:, None, None]) * dick * 0.8)[s:, ::2]
        gitter(n, mat, H, farbe, False, 55.0, aussen=2 * (H[1:, 1:] + H[:-1, :-1]) / 2 - (hinten[s + 1:] + hinten[s:-1]) / 2)


def palmette(n, mat, R, x, y, h, b, t=0.0, vor=0.03, blatt=7, farbe=st(0.4, 0.0), stufe=0, schnecken=True, kern=None):
    """Fächer aus gewölbten Blättern über zwei Schnecken. x, y: Fuß, h: Höhe, b: Breite"""
    fuss = y + 0.30 * h
    ly = 0.70 * h
    for i in range(blatt):
        w = math.pi / 2 + (i - (blatt - 1) / 2) / ((blatt - 1) / 2) * math.radians(104)
        c, s = math.cos(w), math.sin(w)
        l = 1.0 / math.sqrt((c / (b / 2)) ** 2 + (s / ly) ** 2) if s > 0 else (b / 2) / max(abs(c), 0.3) * (1 + 0.55 * s)
        a, br = 0.16 * l, 0.40 * (b / 2 + ly) / 2 * math.radians(208) / blatt
        m = (a + l) / 2
        if stufe:
            p = [R.p(x + c * a, fuss + s * a, t - vor), R.p(x + c * m + s * br, fuss + s * m - c * br, t - vor * 0.6), R.p(x + c * l, fuss + s * l, t - vor), R.p(x + c * m - s * br, fuss + s * m + c * br, t - vor * 0.6)]
            n.vieleck(mat, p, farbe, None, R.a)
            continue
        # Blatt außen breit, zum Fuß hin schmal, in der Mitte gekehlt
        V = np.array([0.0, 0.35, 0.70, 0.88, 1.0])
        br_ = math.tan(math.radians(104) / blatt) * (a + (l - a) * V) * np.array([1.0, 1.0, 1.0, 0.86, 0.36])
        G = np.array([[R.p(x + c * (a + (l - a) * f) + s * u * w_, fuss + s * (a + (l - a) * f) - c * u * w_, t - vor * (hoch * (0.75 + 0.6 * f)) + (0 if abs(u) < 1 else vor * 0.75))
                       for u, hoch in ((-1, 1), (-0.5, 1.15), (0, 0.72), (0.5, 1.15), (1, 1))] for f, w_ in zip(V, br_)])
        gitter(n, mat, G, farbe, False, 60.0, aussen=R.p(x, fuss, t + 5))
    ellips(n, mat, R.p(x, fuss, t - vor * 0.6), R.u * 0.09 * b, UP * 0.09 * b, R.a * vor * 1.1, 8, 3, True, farbe)
    if schnecken:
        for s in (-1, 1):
            c = (x + s * 0.24 * b, y + 0.14 * h)
            if stufe:
                ellips(n, mat, R.p(*c, t), R.u * 0.17 * b, UP * 0.13 * h, R.a * vor, 6, 3, True, farbe)
                continue
            P = spirale(c, 0.17 * b, math.pi / 2 + s * 0.9, s * 1.4, 0.25, 11)
            P = np.vstack([[(x + s * 0.02 * b, y + 0.24 * h)], P])
            ranke(n, mat, R, P, np.linspace(0.042, 0.024, len(P)) * b, vor * 0.55, t, 3, 0.9, farbe, False)
            ellips(n, mat, R.p(*c, t), R.u * 0.13 * b, UP * 0.13 * b, R.a * vor * 0.6, 7, 2, True, farbe)


def rosette(n, mat, R, x, y, r, t=0.0, vor=0.03, blatt=6, farbe=st(0.4, 0.0), stufe=0):
    if stufe:
        return ellips(n, mat, R.p(x, y, t), R.u * r, UP * r, R.a * vor, 6, 3, True, farbe)
    for i in range(blatt):
        a = TAU * i / blatt + math.pi / 2
        d, q = R.u * math.cos(a) + UP * math.sin(a), -R.u * math.sin(a) + UP * math.cos(a)
        ellips(n, mat, R.p(x, y, t - vor * 0.25) + d * r * 0.56, d * r * 0.44, q * r * 0.40, R.a * vor * 0.7, 6, 3, True, farbe)
    ellips(n, mat, R.p(x, y, t - vor * 0.3), R.u * r * 0.26, UP * r * 0.26, R.a * vor * 0.9, 6, 3, True, farbe)


def zahnschnitt(n, mat, von, bis, aussen, h=0.10, b=0.075, luecke=0.045, tief=0.07, farbe=st(0.4, 0.0), hoch=None):
    """Klötzchen zwischen zwei Punkten der Unterkante (auf der Grundfläche des Zahnbands). hoch: Richtung der Höhe, sonst senkrecht"""
    von, bis, a = np.asarray(von, float), np.asarray(bis, float), eins(aussen)
    L = np.linalg.norm(bis - von)
    u, hoch = (bis - von) / L, UP if hoch is None else np.asarray(hoch, float)
    k = max(1, int(round((L + luecke) / (b + luecke))))
    s = (L + luecke) / k
    b = s - luecke
    for i in range(k):
        o = von + u * s * i
        p = np.array([o, o + u * b, o + u * b + hoch * h, o + hoch * h])
        q = p + a * tief
        n.vieleck(mat, q, farbe)
        n.vieleck(mat, [p[0], p[1], q[1], q[0]], farbe)
        n.vieleck(mat, [p[1], p[2], q[2], q[1]], farbe)
        n.vieleck(mat, [p[3], p[0], q[0], q[3]], farbe)


def feld(n):
    """alle Dreiecke eines Netzes für den Strahlenrechner aus tools/blender/carola/strahl.py (Achsen -z, x, y)"""
    o = {q: [] for q in ("p", "n", "uv", "c")}
    m = []
    for mat, l in n.teile.items():
        for P, N, U, C in l:
            o["p"].append(np.c_[-P[:, 2], P[:, 0], P[:, 1]]), o["n"].append(np.c_[-N[:, 2], N[:, 0], N[:, 1]]), o["uv"].append(U), o["c"].append(C)
            m += [mat] * (len(P) // 3)
    r = {q: np.concatenate(w).astype(np.float32) for q, w in o.items()}
    r["uv2"], r["m"] = np.full((len(r["p"]), 2), 9, np.float32), np.array(m)
    return r


def verdeckung(n, strahlen=20, weit=2.5, ohne=("GlasHaus",), dazu=(), mind=0.18, fest=()):
    """Verdeckung je Eckpunkt in den Rotkanal. dazu: weitere Netze, die nur verdecken, fest: Werkstoffe mit eigenem Wert"""
    import ctypes as ct
    sys.path[:0] = [os.path.join(WURZEL, "tools", "blender", "carola")]
    import strahl
    L = strahl.laden()
    f = [feld(n)] + [feld(q) for q in dazu]
    zu = [np.repeat(~np.isin(x["m"], ohne), 3) for x in f]
    P, N = np.concatenate([x["p"][q] for x, q in zip(f, zu)]), np.concatenate([x["n"][q] for x, q in zip(f, zu)])[::3]
    (_, pp), (_, np_) = halt = strahl.z(P), strahl.z(N)
    B = ct.c_void_p(L.baue(pp, len(P) // 3))
    for mat, l in n.teile.items():
        if mat in fest:
            continue
        p, nn = np.concatenate([q[0] for q in l]), np.concatenate([q[1] for q in l])
        p, nn = np.c_[-p[:, 2], p[:, 0], p[:, 1]], np.c_[-nn[:, 2], nn[:, 0], nn[:, 1]]
        m = np.repeat(p.reshape(-1, 3, 3).mean(1), 3, 0)
        _, i, inv = np.unique(np.c_[np.round(p, 3), np.round(nn, 1)], axis=0, return_index=True, return_inverse=True)
        a = strahl.z(p[i]), strahl.z(nn[i]), strahl.z(m[i])
        aus = np.zeros(len(i), np.float32)
        L.verdeckung(B, np_, a[0][1], a[1][1], a[2][1], len(i), strahlen, ct.c_float(weit), aus.ctypes.data_as(ct.c_void_p))
        w, k = np.maximum(aus[inv.reshape(-1)], mind), 0
        for j, (P_, N_, U_, C_) in enumerate(l):
            C_ = C_.copy()
            C_[:, 0] *= w[k:k + len(P_)]
            k += len(P_)
            l[j] = (P_, N_, U_, C_)
    L.frei(B)
    del halt
    return n
