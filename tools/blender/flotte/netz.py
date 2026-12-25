"""Netzbaukasten der Flotte: Grundkörper, Wände mit Öffnungen, Sweeps, Umgebungsverdeckung und GLB-Ausgabe.

Reines Python mit numpy, damit ein Schiff ohne Blender-Oberfläche in Sekunden entsteht. Gedacht für das Python aus
Blender (…/Blender.app/Contents/Resources/4.5/python/bin/python3.11), dort ist numpy enthalten.

Schiffskoordinaten: t = Meter ab Vorsteven nach achtern, y = nach Steuerbord, z = Höhe über dem Wasserspiegel.
Ausgabe in Spielkoordinaten: Bug nach -Z, Steuerbord +X, Ursprung auf halber Länge in Höhe des Wasserspiegels.
"""
import json, struct
import numpy as np

A = np.asarray


def norm(v):
    v = A(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def weich(P, F, winkel=35.0):
    """Eckennormalen mit Knickwinkel: Flächen, die flacher als der Winkel aneinanderstoßen, teilen sich eine Normale."""
    P = A(P, float); F = A(F, int)
    e1 = P[F[:, 1]] - P[F[:, 0]]; e2 = P[F[:, 2]] - P[F[:, 0]]
    fn = np.cross(e1, e2); fl = np.linalg.norm(fn, axis=1)
    gut = fl > 1e-10
    F = F[gut]; fn = fn[gut] / fl[gut, None]
    if len(F) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0, int)
    c = F.ravel(); cf = np.repeat(np.arange(len(F)), 3)
    # Innenwinkel als Gewicht, sonst ziehen schmale Dreiecke die Normale schief
    w = []
    for k in range(3):
        a = norm(P[F[:, (k + 1) % 3]] - P[F[:, k]]); b = norm(P[F[:, (k + 2) % 3]] - P[F[:, k]])
        w.append(np.arccos(np.clip((a * b).sum(1), -1, 1)))
    w = np.stack(w, 1).ravel()
    key = np.unique(np.round(P[c] * 5000).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    o = np.argsort(key, kind='stable'); k2 = key[o]
    st = np.flatnonzero(np.r_[True, k2[1:] != k2[:-1]]); ln = np.diff(np.r_[st, len(k2)])
    N = np.zeros((len(c), 3)); cs = np.cos(np.radians(winkel))
    for l in np.unique(ln):
        s = st[ln == l]
        for teil in np.array_split(s, max(1, len(s) * l * l // 2000000 + 1)):
            idx = o[teil[:, None] + np.arange(l)]
            n = fn[cf[idx]]; ww = w[idx]
            m = (np.einsum('gik,gjk->gij', n, n) > cs) * ww[:, None, :]
            N[idx] = np.einsum('gij,gjk->gik', m, n)
    N = norm(N)
    return P[c], N, np.arange(len(c)).reshape(-1, 3), c


class Netz:
    def __init__(s, lod=0):
        s.lod = lod; s.t = []

    # ---- Aufnahme ------------------------------------------------------------------------------------------------
    def dazu(s, P, F, mat, N=None, UV=None, var=0.0, a=1.0, winkel=35.0):
        P = A(P, float).reshape(-1, 3); F = A(F, int).reshape(-1, 3)
        if len(F) == 0:
            return s
        if N is None:
            Q, N, F, q = weich(P, F, winkel)
            if len(F) == 0:
                return s
            if UV is None:
                UV = haften(Q, N)
            else:
                UV = A(UV, float)[q]
            if not np.isscalar(a):
                a = A(a, float)[q]
            P = Q
        else:
            N = A(N, float).reshape(-1, 3)
            UV = haften(P, N) if UV is None else A(UV, float)
        n = len(P)
        s.t.append(dict(P=P, N=N, F=F, UV=UV, M=np.full(n, mat, int) if np.isscalar(mat) else A(mat, int),
                        V=np.full(n, var, float) if np.isscalar(var) else A(var, float),
                        A=np.full(n, a, float) if np.isscalar(a) else A(a, float)))
        return s

    def fest(s):
        """Alle Teile zu einem Feldsatz zusammenfassen"""
        if not s.t:
            return None
        o = np.cumsum([0] + [len(x['P']) for x in s.t])
        r = {k: np.concatenate([x[k] for x in s.t]) for k in ('P', 'N', 'UV', 'M', 'V', 'A')}
        r['F'] = np.concatenate([x['F'] + o[i] for i, x in enumerate(s.t)])
        s.t = [r]
        return r

    def aussen(s):
        """Helle Stoffe im Freien: Zufallszahl 1 nimmt sie vom abendlichen Raumlicht aus (ship.gdshader)"""
        for t in s.t: t['V'] = np.ones_like(t['V'])
        return s

    def kopie(s, q, ort=(0, 0, 0), dreh=0.0, spiegel=False, mass=1.0, matrix=None, var=None):
        """Bauteil q an ort setzen: dreh = Grad um die Hochachse, spiegel kehrt y um"""
        r = q.fest()
        if r is None:
            return s
        if matrix is None:
            c, d = np.cos(np.radians(dreh)), np.sin(np.radians(dreh))
            R = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.0]])
        else:
            R = A(matrix, float)
        P = r['P'] * mass; N = r['N']; F = r['F']
        if spiegel:
            P = P * [1, -1, 1]; N = N * [1, -1, 1]; F = F[:, ::-1]
        if np.linalg.det(R) < 0:
            F = F[:, ::-1]
        x = dict(r); x['P'] = P @ R.T + A(ort, float); x['N'] = norm(N @ np.linalg.inv(R)); x['F'] = F
        if var is not None:
            x['V'] = np.full(len(P), var, float)
        s.t.append(x)
        return s

    def beidseits(s, q):
        """Steuerbordteil q und sein Spiegelbild aufnehmen"""
        return s.kopie(q).kopie(q, spiegel=True)

    # ---- Grundkörper ---------------------------------------------------------------------------------------------
    def kasten(s, c, g, mat, fase=0.008, achsen=None, var=0.0):
        """Quader mit gefasten Kanten; die Flächennormalen laufen über die Fase, so fängt jede Kante Licht"""
        c = A(c, float); h = A(g, float) / 2; X = np.eye(3) if achsen is None else A(achsen, float)
        f = min(fase, h.min() * 0.49)
        P = []; N = []; F = []; idx = {}
        for ax in range(3):
            for sg in (-1, 1):
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = a * (h[u] - f); p[v] = b * (h[v] - f)
                    n = np.zeros(3); n[ax] = sg
                    k = [0, 0, 0]; k[ax] = sg; k[u] = a; k[v] = b
                    idx[(ax, tuple(k))] = len(P); P.append(p); N.append(n)
                q = [len(P) - 4, len(P) - 3, len(P) - 2, len(P) - 1]
                if sg < 0: q = q[::-1]
                F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        P = A(P); N = A(N)
        if s.lod < 2 and f > 0.0045:                              # feinere Kanten sind nie größer als ein Bildpunkt
            for ax in range(3):                                   # zwölf Kantenflächen, acht Ecken
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for a in (-1, 1):
                    for b in (-1, 1):
                        def e(w, m):
                            k = [0, 0, 0]; k[ax] = m; k[u] = a; k[v] = b
                            return idx[(w, tuple(k))]
                        q = [e(u, -1), e(u, 1), e(v, 1), e(v, -1)]
                        nn = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])
                        z = np.zeros(3); z[u] = a; z[v] = b
                        if nn @ z < 0: q = q[::-1]
                        F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            for a in (-1, 1):
                for b in (-1, 1):
                    for d in (-1, 1):
                        q = [idx[(0, (a, b, d))], idx[(1, (a, b, d))], idx[(2, (a, b, d))]]
                        nn = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]])
                        if nn @ A([a, b, d]) < 0: q = q[::-1]
                        F.append(q)
        elif f > 0:
            P = np.where(np.abs(P) > 0, np.sign(P) * h, P)
        lang = np.argmax(h)                                       # Maserung immer entlang der längsten Kante
        UV = np.stack([P[:, lang], P[:, (lang + 1) % 3] + P[:, (lang + 2) % 3]], 1)
        return s.dazu(P @ X + c, F, mat, N=N @ X, UV=UV, var=var)

    def balken(s, a, b, br, ho, mat, fase=0.006, hoch=(0, 0, 1), var=0.0):
        """Rechteckstab von a nach b, br quer, ho entlang der Hochrichtung"""
        a = A(a, float); b = A(b, float); d = norm(b - a); h = A(hoch, float)
        q = np.cross(d, h)
        if np.linalg.norm(q) < 1e-5: q = np.cross(d, [1.0, 0, 0])
        q = norm(q); h = np.cross(q, d)
        return s.kasten((a + b) / 2, (np.linalg.norm(b - a), br, ho), mat, fase, np.stack([d, -q, h]) if np.linalg.det(np.stack([d, -q, h])) > 0 else np.stack([d, q, h]), var)

    def rohr(s, pts, r, mat, n=8, kappen=True, zu=False, var=0.0, a=None):
        """Rundstab oder Rohr entlang eines Linienzugs, r fest oder je Punkt"""
        P = A(pts, float); m = len(P); r = np.full(m, r, float) if np.isscalar(r) else A(r, float)
        n = max(3, [n, (n + 1) // 2, 3, 3][min(s.lod, 3)])
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if zu else np.gradient(P, axis=0)
        T = norm(T); h = A([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else A([1.0, 0, 0])
        B = []
        q = norm(np.cross(T[0], h))
        for i in range(m):                                        # Paralleltransport, damit das Rohr nicht verdrillt
            q = norm(q - (q @ T[i]) * T[i]); B.append(q)
        B = A(B); C = np.cross(T, B)
        w = np.arange(n) * 2 * np.pi / n
        ring = B[:, None] * np.cos(w)[None, :, None] + C[:, None] * np.sin(w)[None, :, None]
        V = P[:, None] + ring * r[:, None, None]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        i, j = np.meshgrid(np.arange(m if zu else m - 1), np.arange(n), indexing='ij'); i = i.ravel(); j = j.ravel()
        i2 = (i + 1) % m; j2 = (j + 1) % n
        F = np.concatenate([np.stack([i * n + j, i2 * n + j2, i * n + j2], 1), np.stack([i * n + j, i2 * n + j, i2 * n + j2], 1)])[:, ::-1]
        UV = np.stack([np.repeat(L, n), np.tile(np.arange(n) / n, m) * 2 * np.pi * r.mean()], 1)
        N = ring.reshape(-1, 3); Q = V.reshape(-1, 3)
        # Drehsinn einmal prüfen statt für jede Bahnrichtung herzuleiten
        fn = np.cross(Q[F[0, 1]] - Q[F[0, 0]], Q[F[0, 2]] - Q[F[0, 0]])
        if fn @ N[F[0, 0]] < 0: F = F[:, ::-1]
        ra = np.repeat(np.clip(r / 0.2, 0, 1), n) if a is None else a
        s.dazu(Q, F, mat, N=N, UV=UV, var=var, a=ra)
        if kappen and not zu and s.lod < 2:
            for e, sg in ((0, -1), (m - 1, 1)):
                if r[e] < 0.004: continue
                f = [[0, k, k + 1] for k in range(1, n - 1)]
                Q = V[e]; nn = sg * T[e]
                if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ nn < 0: f = [x[::-1] for x in f]
                s.dazu(Q, f, mat, N=np.tile(nn, (n, 1)), var=var, a=float(min(r[e] / 0.2, 1)))
        return s

    def dreh(s, prof, ort, mat, n=24, achse=(0, 0, 1), winkel=35.0, var=0.0, bogen=None, hohl=False):
        """Drehkörper: prof = [(Radius, Höhe)] entlang der Achse. Die Außenseite ergibt sich aus dem Umlauf des Profils;
        hohl: das Profil beginnt außen und läuft innen weiter hinab, als es außen hinaufging (Schornsteinkrone, Lüfterkopf)"""
        pr = A(prof, float); z = norm(achse); h = A([1.0, 0, 0]) if abs(z[0]) < 0.9 else A([0, 1.0, 0])
        x = norm(np.cross(h, z)); y = np.cross(z, x)
        n = max(6, [n, n // 2, n // 3, n // 4][min(s.lod, 3)])
        w = np.linspace(0, 2 * np.pi, n + 1) if bogen is None else np.radians(np.linspace(bogen[0], bogen[1], n + 1))
        D = x[None] * np.cos(w)[:, None] + y[None] * np.sin(w)[:, None]
        V = A(ort, float) + pr[:, None, 0, None] * D[None] + pr[:, None, 1, None] * z
        m = len(pr); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
        UV = np.stack([np.tile(w * max(pr[:, 0].max(), 0.01), m), np.repeat(L, n + 1)], 1)
        r, d = pr[:, 0], np.diff(pr[:, 1]); auf = ((r[:-1] ** 2 + r[:-1] * r[1:] + r[1:] ** 2) * d).sum()      # umschlossener Inhalt mit Vorzeichen
        if abs(auf) < 1e-9: auf = r[0] - r[-1]                    # ebene Scheibe: zeigt entlang der Achse
        F = gitterflaechen(m, n + 1)
        return s.dazu(V.reshape(-1, 3), F[:, ::-1] if auf > 0 or hohl else F, mat, UV=UV, winkel=winkel, var=var)

    def profil(s, pts, prof, mat, hoch=(0, 0, 1), zu=False, profzu=True, winkel=40.0, var=0.0, kappen=True):
        """Querschnitt prof = [(quer, hoch)] entlang eines Wegs ziehen; quer zeigt nach rechts der Laufrichtung"""
        P = A(pts, float); m = len(P); pr = A(prof, float); n = len(pr)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if zu else np.gradient(P, axis=0)
        T = norm(T); H = A(hoch, float); Q = norm(np.cross(T, H)); U = np.cross(Q, T)
        # Gehrung: an Knicken quer etwas weiter, damit die Leiste gleich breit bleibt
        g = np.ones(m)
        if m > 2:
            a = norm(np.diff(np.r_[P[-1:], P, P[:1]] if zu else P, axis=0))
            c = (a[:-1] * a[1:]).sum(1)
            gg = 1 / np.sqrt(np.clip((1 + c) / 2, 0.25, 1))
            if zu: g = gg
            else: g[1:-1] = gg
        V = P[:, None] + Q[:, None] * (pr[None, :, 0, None] * g[:, None, None]) + U[:, None] * pr[None, :, 1, None]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if profzu:
            V = np.concatenate([V, V[:, :1]], 1); pr2 = np.r_[pr, pr[:1]]; n += 1
        else:
            pr2 = pr
        if zu:
            V = np.concatenate([V, V[:1]]); L = np.r_[L, L[-1] + np.linalg.norm(P[0] - P[-1])]; m += 1
        K = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr2, axis=0), axis=1))]
        UV = np.stack([np.repeat(L, n), np.tile(K, m)], 1)
        F = gitterflaechen(m, n)
        fl = ((pr2[:-1, 0] * pr2[1:, 1] - pr2[1:, 0] * pr2[:-1, 1]).sum()) if profzu else 1
        if fl < 0: F = F[:, ::-1]
        s.dazu(V.reshape(-1, 3), F, mat, UV=UV, winkel=winkel, var=var)
        if kappen and profzu and not zu and s.lod < 2:
            tri = dreiecke(pr)
            for e, sg in ((0, -1), (m - 1, 1)):
                f = tri if (sg > 0) else tri[:, ::-1]
                q = V[e][:-1]; nn = np.cross(q[f[0, 1]] - q[f[0, 0]], q[f[0, 2]] - q[f[0, 0]])
                if nn @ (sg * T[min(e, len(T) - 1)]) < 0: f = f[:, ::-1]
                s.dazu(q, f, mat, var=var)
        return s

    def gitter(s, P, mat, UV=None, um=False, winkel=40.0, var=0.0, a=1.0, zweiseitig=False, nach=None, von=None, zu=None):
        """Fläche aus einem Punktgitter (m, n, 3). Die sichtbare Seite legt um fest oder sicherer nach (Richtung), von (weg von einem
        Punkt) oder zu (hin zu einem Punkt); beurteilt wird der erste Streifen, bei Hohlprofilen also die Außenseite"""
        P = A(P, float); m, n = P.shape[:2]
        if UV is None:
            du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, n // 2], axis=0), axis=1))]
            dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[m // 2], axis=0), axis=1))]
            UV = np.stack(np.meshgrid(du, dv, indexing='ij'), -1)
        F = gitterflaechen(m, n)
        Q = P.reshape(-1, 3); UV = A(UV, float).reshape(-1, 2)
        if nach is not None or von is not None or zu is not None:
            f = F[F.min(1) % n == 0]; um = seite(Q, f, nach, von, zu) < 0
        if um: F = F[:, ::-1]
        s.dazu(Q, F, mat, UV=UV, winkel=winkel, var=var, a=a)
        if zweiseitig: s.dazu(Q, F[:, ::-1], mat, UV=UV, winkel=winkel, var=var, a=a)
        return s

    def vieleck(s, poly, mat, var=0.0, um=False, loecher=(), nach=None):
        """Ebenes Vieleck im Raum; nach = Richtung, in die die sichtbare Seite zeigt"""
        P = A(poly, float)
        n = np.zeros(3)
        for i in range(len(P)): n += np.cross(P[i] - P[0], P[(i + 1) % len(P)] - P[0])
        n = norm(n); h = A([0, 0, 1.0]) if abs(n[2]) < 0.9 else A([1.0, 0, 0])
        x = norm(np.cross(h, n)); y = np.cross(n, x)
        p2 = np.stack([P @ x, P @ y], 1)
        f = dreiecke(p2)
        if nach is not None: um = seite(P, f, nach) < 0
        return s.dazu(P, f[:, ::-1] if um else f, mat, UV=p2, var=var)


def seite(P, F, nach=None, von=None, zu=None):
    """Zeigen die Dreiecke in Richtung nach, weg vom Punkt von oder hin zum Punkt zu? (positiv = ja)"""
    a, b, c = (P[F[:, k]] for k in range(3)); N = np.cross(b - a, c - a); m = (a + b + c) / 3
    r = A(nach, float) if nach is not None else (m - A(von, float) if von is not None else A(zu, float) - m)
    return float((N * r).sum())


def gitterflaechen(m, n):
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + j).ravel()
    return np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])


def haften(P, N):
    """Ersatz-UV in Metern: je Punkt die Ebene, der die Normale am nächsten liegt"""
    k = np.argmax(np.abs(N), axis=1); r = np.empty((len(P), 2))
    for a, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        m = k == a; r[m, 0] = P[m, u]; r[m, 1] = P[m, v]
    return r


def dreiecke(p):
    """Ohrenschnitt für einfache Vielecke, gegen den Uhrzeigersinn"""
    p = A(p, float); n = len(p); idx = list(range(n))
    fl = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    if fl < 0: idx = idx[::-1]
    out = []; wache = 0
    def kr(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    def ohr(streng):
        """Bestes Ohr; streng: auch Ecken genau auf der Schnittlinie sperren (sonst läuft der Schnitt durch das H)"""
        best = None
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            w = kr(p[i], p[j], p[l])
            if w <= 1e-14: continue
            Q = p[[q for q in idx if q not in (i, j, l)]]; e = 1e-13
            d1 = (p[j, 0] - p[i, 0]) * (Q[:, 1] - p[i, 1]) - (p[j, 1] - p[i, 1]) * (Q[:, 0] - p[i, 0])
            d2 = (p[l, 0] - p[j, 0]) * (Q[:, 1] - p[j, 1]) - (p[l, 1] - p[j, 1]) * (Q[:, 0] - p[j, 0])
            d3 = (p[i, 0] - p[l, 0]) * (Q[:, 1] - p[l, 1]) - (p[i, 1] - p[l, 1]) * (Q[:, 0] - p[l, 0])
            # Doppelpunkte der Brücken zu Löchern stören nicht: sie liegen auf einer Ecke, dort ist d1 oder d2 null
            if ((d1 > e) & (d2 > e) & (d3 > (-1e-9 if streng else e))).any(): continue
            g = w / max(np.hypot(*(p[i] - p[l])), 1e-9) ** 2
            if best is None or g > best[0]: best = (g, k, i, j, l)
            if g > 0.6 or len(idx) > 60: break
        return best
    while len(idx) > 3 and wache < 20000:
        best = ohr(True) or ohr(False)
        if best is None:
            idx.pop(0); wache += 1; continue
        _, k, i, j, l = best
        out.append((i, j, l)); idx.pop(k); wache += 1
    if len(idx) == 3: out.append(tuple(idx))
    return A(out, int).reshape(-1, 3)


# ---- Wände mit Öffnungen ------------------------------------------------------------------------------------------

def fensterform(cx, cz, b, h, art='rund', n=10):
    """Umriss einer Öffnung gegen den Uhrzeigersinn: 'eck' (kleine Eckradien), 'weich' (deutlich gerundete Ecken), 'scharf', 'rund' (Rundbogen), 'korb' (flacher Bogen), 'kreis'"""
    if art == 'kreis':
        w = np.arange(n * 2) * np.pi / n
        return np.stack([cx + b / 2 * np.cos(w), cz + h / 2 * np.sin(w)], 1)
    x0, x1, z0, z1 = cx - b / 2, cx + b / 2, cz - h / 2, cz + h / 2
    if art in ('eck', 'weich'):
        r = min(b, h) * (0.12 if art == 'eck' else 0.2); o = []
        for (px, pz, a0) in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
            for k in range(4):
                a = np.radians(a0 + 30 * k); o.append((px + r * np.cos(a), pz + r * np.sin(a)))
        return A(o)
    if art == 'scharf':
        return A([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    stich = {'rund': b / 2, 'korb': b * 0.16}.get(art, b * 0.1)
    o = [(x0, z0), (x1, z0)]
    if art == 'korb':                                             # Korbbogen: enge Ecken, flacher Scheitel
        for k in range(n + 1):
            a = np.pi * k / n; c = np.cos(a); q = np.sin(a)
            o.append((cx + b / 2 * np.sign(c) * abs(c) ** 0.62, z1 - stich + stich * abs(q) ** 0.62 * 1.0))
    else:
        for k in range(n + 1):
            a = np.pi * k / n; o.append((cx + b / 2 * np.cos(a), z1 - stich + stich * np.sin(a)))
    return A(o)


def versatz(p, d):
    """Konvexen Umriss um d nach innen versetzen"""
    p = A(p, float); a = np.roll(p, 1, 0); b = np.roll(p, -1, 0)
    e1 = norm(p - a); e2 = norm(b - p)
    n1 = np.stack([-e1[:, 1], e1[:, 0]], 1); n2 = np.stack([-e2[:, 1], e2[:, 0]], 1)
    m = norm(n1 + n2); c = np.clip((m * n1).sum(1), 0.35, 1)
    return p + m * (d / c)[:, None]


def wand(netz, S, u0, u1, v0, v1, loecher, mat, du=0.9, dv=0.9, var=0.0, winkel=40.0, um=False):
    """Fläche S(u, v) -> (…, 3) über dem Rechteck mit ausgesparten Löchern (konvexe Umrisse in u, v, nach u geordnet und
    ohne Überlappung in u). Jede Öffnung erhält ein eigenes Feld, dazwischen füllen Streifen mit gemeinsamen Randpunkten."""
    P = []; F = []
    def pk(q):
        P.extend(q); return np.arange(len(P) - len(q), len(P))
    vv = np.linspace(v0, v1, max(2, int(np.ceil((v1 - v0) / dv)) + 1))
    def reiss(a, b):                                              # Streifen zwischen zwei senkrechten Punktketten
        i = j = 0
        while i < len(a) - 1 or j < len(b) - 1:
            if j == len(b) - 1 or (i < len(a) - 1 and P[a[i + 1]][1] <= P[b[j + 1]][1]): F.append((a[i], b[j], a[i + 1])); i += 1
            else: F.append((a[i], b[j], b[j + 1])); j += 1
    links = pk([(u0, z) for z in vv]); ul = u0
    for h in loecher:
        h = A(h, float); a0, a1 = h[:, 0].min(), h[:, 0].max(); c = (h.min(0) + h.max(0)) / 2
        rand = 0.06
        k = [h_ for h_ in loecher if A(h_)[:, 0].min() > a1]
        n0 = min((A(q)[:, 0].min() for q in k), default=u1)
        x0 = max(a0 - rand, (a0 + ul) / 2 if ul > u0 else (a0 + u0) / 2); x1 = min(a1 + rand, (a1 + n0) / 2)
        # Eckstrahlen des Feldes in den Umriss aufnehmen
        Q = list(h)
        for ex, ez in ((x0, v0), (x1, v0), (x1, v1), (x0, v1)):
            d = A([ex, ez]) - c; best = None
            for i in range(len(h)):
                p, q = h[i], h[(i + 1) % len(h)]; e = q - p
                det = d[0] * -e[1] + d[1] * e[0]
                if abs(det) < 1e-12: continue
                r = p - c; s1 = (r[0] * -e[1] + r[1] * e[0]) / det; s2 = (d[0] * r[1] - d[1] * r[0]) / det
                if s1 > 0 and -1e-9 <= s2 <= 1 + 1e-9: best = c + d * s1
            if best is not None: Q.append(best)
        Q = A(Q); w = np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]); o = np.argsort(w, kind='stable'); Q = Q[o]
        keep = [0]
        for i in range(1, len(Q)):
            if np.hypot(*(Q[i] - Q[keep[-1]])) > 1e-6: keep.append(i)
        Q = Q[keep]; R = []
        for q in Q:
            d = q - c; k = min([((x1 if d[0] > 0 else x0) - c[0]) / d[0] if abs(d[0]) > 1e-9 else 1e9, ((v1 if d[1] > 0 else v0) - c[1]) / d[1] if abs(d[1]) > 1e-9 else 1e9])
            R.append(c + d * k)
        R = A(R); a = pk([tuple(q) for q in Q]); b = pk([tuple(q) for q in R]); n = len(Q)
        for i in range(n):
            j = (i + 1) % n; F.append((a[i], b[i], b[j])); F.append((a[i], b[j], a[j]))
        L = sorted([i for i in b if abs(P[i][0] - x0) < 1e-6], key=lambda i: P[i][1]); Rr = sorted([i for i in b if abs(P[i][0] - x1) < 1e-6], key=lambda i: P[i][1])
        m = int((x0 - ul) / du)
        for q in range(1, m + 1):
            z = pk([(ul + (x0 - ul) * q / (m + 1), w_) for w_ in vv]); reiss(links, z); links = z
        reiss(links, L); links = Rr; ul = x1
    m = int((u1 - ul) / du)
    for q in range(1, m + 2):
        z = pk([(ul + (u1 - ul) * q / (m + 1), w_) for w_ in vv]); reiss(links, z); links = z
    P = A(P); F = A(F)
    X = S(P[:, 0], P[:, 1])
    netz.dazu(X, F[:, ::-1] if um else F, mat, UV=P, winkel=winkel, var=var)
    return netz


def oeffnung(netz, glas, S, h, tief, mat_laib, mat_rahmen, rb=0.05, rt=0.04, sprossen=(), mat_glas=0, um=False, innen=None, var=0.0, hinter=None):
    """Laibung, Rahmen, Sprossen und Scheibe einer Öffnung. S(u, v, tiefe) liefert Punkte nach innen versetzt.
    hinter: Werkstoff einer Rückwand kurz hinter der Scheibe, wo kein ausgebauter Raum liegt (sonst schaut man durchs Schiff)"""
    h = A(h, float); n = len(h); z = np.r_[np.arange(n), 0]
    def T(p, d): return S(p[:, 0], p[:, 1], np.full(len(p), d))
    def band(p, d1, q, d2, mat, w=40.0):
        G = np.stack([T(p[z], d1), T(q[z], d2)], 1)
        netz.gitter(G, mat, um=um, winkel=w, var=var)
    g = h
    if innen is not None:                                         # Nische: das Fenster sitzt kleiner und verschoben in der Laibung
        c = (h.min(0) + h.max(0)) / 2; h = c + (h - c) * A(innen[:2]) + A(innen[2:])
    if tief > 0.001: band(g, 0.0, h, tief, mat_laib)
    i = versatz(h, rb)
    if rb > 0:
        i1 = versatz(h, rb * 0.25)
        band(h, tief - 0.004, i1, tief - 0.012, mat_rahmen, 25); band(i1, tief - 0.012, versatz(h, rb * 0.8), tief - 0.012, mat_rahmen, 25)
        band(versatz(h, rb * 0.8), tief - 0.012, i, tief + rt * 0.5, mat_rahmen, 25)
    if glas is not None:
        c = i.mean(0); P = np.concatenate([i, [c]]); f = [(k, (k + 1) % n, n) for k in range(n)]
        G = T(P, tief + rt * 0.45); f = A(f)
        glas.dazu(G, f[:, ::-1] if um else f, mat_glas, UV=(P - i.min(0)) / np.maximum(i.max(0) - i.min(0), 1e-6), var=var, winkel=60)
    if hinter is not None:
        c = i.mean(0); P = np.concatenate([c + (i - c) * 1.6, [c]]); f = A([(k, (k + 1) % n, n) for k in range(n)])
        netz.dazu(T(P, tief + .13), f[:, ::-1] if um else f, hinter, UV=P, winkel=60)
    for (a, b) in sprossen:                                       # Sprossen als Strecken im Anteil der lichten Öffnung
        lo, hi = i.min(0), i.max(0); a = lo + (hi - lo) * A(a, float); b = lo + (hi - lo) * A(b, float)
        pa, pb = T(A([a, b]), tief + rt * 0.3); q = T(A([a, b]), tief - 0.2)
        netz.balken(pa, pb, 0.024, 0.03, mat_rahmen, 0.004, hoch=norm(q[0] - pa))


# ---- Verdeckung ---------------------------------------------------------------------------------------------------

class Verdeckung:
    """Umgebungsverdeckung über ein Belegungsraster: schnell genug für jede Ausbaustufe, ohne Blender"""
    def __init__(s, teile, zelle=0.09):
        s.g = zelle; D = [t for t in (x.fest() for x in teile) if t is not None]
        lo = min_ = np.min([t['P'].min(0) for t in D], 0) - 1.0; hi = np.max([t['P'].max(0) for t in D], 0) + 1.0
        s.lo = lo; s.n = np.ceil((hi - lo) / zelle).astype(int); s.v = np.zeros(s.n, bool)
        rng = np.random.default_rng(1)
        for t in D:
            a, b, c = (t['P'][t['F'][:, k]] for k in range(3))
            fl = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
            k = np.maximum(3, np.ceil(fl / (zelle * zelle) * 3)).astype(int)
            i = np.repeat(np.arange(len(k)), k); u = rng.random((len(i), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]
            p = a[i] + (b - a)[i] * u[:, :1] + (c - a)[i] * u[:, 1:]
            q = ((p - lo) / zelle).astype(int); s.v[q[:, 0], q[:, 1], q[:, 2]] = True
        k = 40; i = np.arange(k) + 0.5; ph = np.pi * (1 + 5 ** 0.5) * i; ct = np.sqrt(1 - i / k); st = np.sqrt(i / k)
        s.d = np.stack([st * np.cos(ph), st * np.sin(ph), ct], 1)          # kosinusverteilt um +z

    def wert(s, P, N, weit=3.5):
        r = np.zeros(len(P))
        for st in range(0, len(P), 20000):
            p = P[st:st + 20000]; n = N[st:st + 20000]
            h = np.where(np.abs(n[:, :1]) < 0.8, [[1.0, 0, 0]], [[0, 1.0, 0]]); x = norm(np.cross(h, n)); y = np.cross(n, x)
            summe = np.zeros(len(p))
            for d in s.d:
                w = x * d[0] + y * d[1] + n * d[2]; frei = np.ones(len(p)); offen = np.ones(len(p), bool)
                e = s.g * 1.6
                while e < weit:
                    q = ((p + n * s.g * 0.9 + w * e - s.lo) / s.g).astype(int)
                    ok = ((q >= 0) & (q < s.n)).all(1) & offen
                    t = np.zeros(len(p), bool); t[ok] = s.v[q[ok, 0], q[ok, 1], q[ok, 2]]
                    frei[t] = (e / weit) ** 0.7; offen &= ~t; e *= 1.32
                summe += frei
            r[st:st + 20000] = summe / len(s.d)
        return r


def feiner(r, kante):
    """Kanten über der Länge kante halbieren, bis keine mehr übrig ist; sonst fehlt der Verdeckung die Auflösung.
    Ob eine Kante geteilt wird, hängt allein an ihrer Länge: Nachbardreiecke teilen daher gleich und es klafft nichts."""
    for _ in range(9):
        P, F = r['P'], r['F']; e = np.stack([np.linalg.norm(P[F[:, k]] - P[F[:, (k + 1) % 3]], axis=1) > kante for k in range(3)], 1)
        if not e.any(): break
        k = np.stack([np.minimum(F, np.roll(F, -1, 1)), np.maximum(F, np.roll(F, -1, 1))], -1)[e]
        uq, inv = np.unique(k, axis=0, return_inverse=True); o = len(P)
        mi = np.full(F.shape, -1); mi[e] = o + inv.ravel()
        for x in ('P', 'UV', 'V', 'A'): r[x] = np.concatenate([r[x], (r[x][uq[:, 0]] + r[x][uq[:, 1]]) / 2])
        r['N'] = np.concatenate([r['N'], norm(r['N'][uq[:, 0]] + r['N'][uq[:, 1]])]); r['M'] = np.concatenate([r['M'], r['M'][uq[:, 0]]])
        n = e.sum(1); neu = [F[n == 0]]
        for q in range(3):                                        # eine Kante
            m = (n == 1) & e[:, q]; f = F[m]; h = mi[m, q]; a, b, c = f[:, q], f[:, (q + 1) % 3], f[:, (q + 2) % 3]
            neu += [np.stack([a, h, c], 1), np.stack([h, b, c], 1)]
            m = (n == 2) & ~e[:, q]; f = F[m]; a, b, c = f[:, q], f[:, (q + 1) % 3], f[:, (q + 2) % 3]
            h1, h2 = mi[m, (q + 1) % 3], mi[m, (q + 2) % 3]       # Kante a-b bleibt ganz
            neu += [np.stack([a, b, h1], 1), np.stack([a, h1, h2], 1), np.stack([h2, h1, c], 1)]
        m = n == 3; f = F[m]; h = mi[m]
        neu += [np.stack([f[:, 0], h[:, 0], h[:, 2]], 1), np.stack([h[:, 0], f[:, 1], h[:, 1]], 1), np.stack([h[:, 2], h[:, 1], f[:, 2]], 1), h]
        r['F'] = np.concatenate(neu)
    return r


def dichten(r):
    """Gleiche Ecken zusammenlegen"""
    k = np.concatenate([np.round(r['P'] * 4000), np.round(r['N'] * 100), np.round(r['UV'] * 500), r['M'][:, None], np.round(r['V'][:, None] * 255), np.round(r['A'][:, None] * 255)], 1).astype(np.int64)
    h = (k * np.array([73856093, 19349663, 83492791, 2654435761, 97531, 1299709, 15485863, 32452843, 49979687, 86028121, 122949823], np.int64)[:k.shape[1]]).sum(1)
    _, i, inv = np.unique(h, return_index=True, return_inverse=True)
    q = {x: r[x][i] for x in r if x != 'F'}; f = inv.ravel()[r['F']]
    q['F'] = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return q


# ---- GLB ----------------------------------------------------------------------------------------------------------

class Glb:
    def __init__(s, laenge):
        s.L = laenge; s.b = bytearray(); s.j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[], materials=[])
        s.mat = {}

    def _feld(s, a, typ, ziel, komp, normiert=False, grenzen=False):
        while len(s.b) % 4: s.b.append(0)
        o = len(s.b); d = a.tobytes(); s.b += d
        s.j['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=len(d), target=ziel))
        if typ == 'VEC3' and komp == 5120: s.j['bufferViews'][-1]['byteStride'] = 4
        x = dict(bufferView=len(s.j['bufferViews']) - 1, componentType=komp, count=len(a) if typ != 'SCALAR' else a.size, type=typ)
        if normiert: x['normalized'] = True
        if grenzen: x['min'] = a.min(0).tolist(); x['max'] = a.max(0).tolist()
        s.j['accessors'].append(x); return len(s.j['accessors']) - 1

    def welt(s, P): return np.stack([P[:, 1], P[:, 2], P[:, 0] - s.L / 2], 1)

    def knoten(s, name, netze, ort=None, eltern=None):
        """netze = {Werkstoffname: Feldsatz}; ort = Drehpunkt in Schiffskoordinaten"""
        n = dict(name=name); o = np.zeros(3)
        if ort is not None:
            o = s.welt(A([ort], float))[0]; n['translation'] = [float(x) for x in o]
        pr = []
        for m, r in (netze or {}).items():
            if r is None or len(r['F']) == 0: continue
            if m not in s.mat: s.mat[m] = len(s.mat); s.j['materials'].append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[0.8, 0.8, 0.8, 1])))
            P = (s.welt(r['P']) - o).astype('<f4'); N = np.stack([r['N'][:, 1], r['N'][:, 2], r['N'][:, 0]], 1).astype('<f4')
            C = np.stack([r['M'] * 8.0 / 255, r['O'] if 'O' in r else np.ones(len(P)), r['V'], r['A']], 1)
            C = np.clip(np.round(C * 255), 0, 255).astype('u1')
            idx = r['F'].astype('<u4' if len(P) > 65535 else '<u2'); N = np.c_[np.round(np.clip(N, -1, 1) * 127), np.zeros(len(N))].astype('i1')   # Normalen in 4 statt 12 Bytes
            pr.append(dict(attributes=dict(POSITION=s._feld(P, 'VEC3', 34962, 5126, grenzen=True), NORMAL=s._feld(N, 'VEC3', 34962, 5120, True), TEXCOORD_0=s._feld(r['UV'].astype('<f4'), 'VEC2', 34962, 5126), COLOR_0=s._feld(C, 'VEC4', 34962, 5121, True)),
                           indices=s._feld(idx.reshape(-1), 'SCALAR', 34963, 5125 if idx.dtype.itemsize == 4 else 5123), material=s.mat[m]))
        if pr: s.j['meshes'].append(dict(name=name, primitives=pr)); n['mesh'] = len(s.j['meshes']) - 1
        s.j['nodes'].append(n); k = len(s.j['nodes']) - 1
        if eltern is None: s.j['scenes'][0]['nodes'].append(k)
        else: s.j['nodes'][eltern].setdefault('children', []).append(k)
        return k

    def schreibe(s, pfad):
        while len(s.b) % 4: s.b.append(0)
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        t = json.dumps(s.j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
        with open(pfad, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(s.b))); f.write(struct.pack('<I4s', len(t), b'JSON') + t); f.write(struct.pack('<I4s', len(s.b), b'BIN\0') + bytes(s.b))
