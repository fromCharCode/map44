"""Saubere Abschnittsgrenzen für Nah- und Fernfassung.

Das Spiel wechselt jeden Abschnitt (Kit.chunk, 60 m) für sich zwischen beiden Fassungen, neben einer Nahfassung steht also oft die
Fernfassung des Nachbarn. Kit ordnet Flächen nach ihrer Mitte zu, und weil die Fernfassung längere Flächen hat, lag ihre Grenze bis zu
8 m neben der der Nahfassung: Dort fehlte die Fahrbahn, oder sie lag doppelt. Deshalb werden alle Dreiecke genau auf den Grenzen geteilt.
"""
import numpy as np

import kit

Q = (("p", 3), ("n", 3), ("uv", 2), ("uv2", 2), ("c", 4))


def _teile(T, g):
    """Dreiecke T (n, 3, 14) an der Ebene s = g teilen; Umlauf und alle Eckwerte bleiben"""
    s = T[:, :, 0]
    quer = (s.min(1) < g - 1e-3) & (s.max(1) > g + 1e-3)
    if not quer.any():
        return T
    X, rest = T[quer], T[~quer]
    ob = X[:, :, 0] > g
    # die einzelne Ecke nach vorn drehen
    allein = np.where(ob.sum(1) == 1, ob.argmax(1), (~ob).argmax(1))
    i = np.arange(len(X))
    A, B, C = (X[i, (allein + j) % 3] for j in range(3))
    def schnitt(U, W):
        d = W[:, 0] - U[:, 0]
        f = np.clip((g - U[:, 0]) / np.where(np.abs(d) < 1e-9, 1e-9, d), 0, 1)[:, None]
        M = U + (W - U) * f
        M[:, 0] = g
        M[:, 3:6] /= np.maximum(np.linalg.norm(M[:, 3:6], axis=1, keepdims=True), 1e-9)
        return M
    P, R = schnitt(A, B), schnitt(A, C)
    neu = np.concatenate([np.stack(t, 1) for t in ((A, P, R), (P, B, C), (P, C, R))])
    fl = np.linalg.norm(np.cross(neu[:, 1, :3] - neu[:, 0, :3], neu[:, 2, :3] - neu[:, 0, :3]), axis=1)
    return np.concatenate([rest, neu[fl > 1e-6]])


def schneide(k, marken=()):
    """Alle Netze von k an den Abschnittsgrenzen teilen und neu zuordnen. marken: weitere Stationen, an denen geteilt wird"""
    alt, k.b = k.b, {}
    for m in sorted({m for m, _ in alt}):
        T = np.concatenate([np.concatenate([np.array(b[q], float).reshape(-1, 3, n) for q, n in Q], 2) for (x, _), b in alt.items() if x == m and len(b["p"])] or [np.zeros((0, 3, 14))])
        if not len(T):
            continue
        a, e = T[:, :, 0].min(), T[:, :, 0].max()
        grenzen = [(j - .5) * k.chunk for j in range(int(a // k.chunk), int(e // k.chunk) + 3)]
        for g in sorted(set(grenzen) | set(marken)):
            if a < g < e:
                T = _teile(T, g)
        ci = np.floor(T[:, :, 0].mean(1) / k.chunk + .5).astype(int)
        for c in np.unique(ci):
            X = T[ci == c].reshape(-1, 14)
            b, o = {}, 0
            for q, n in Q:
                b[q] = list(X[:, o:o + n]) if q in ("p", "n") else [tuple(v) for v in X[:, o:o + n]]
                o += n
            k.b[(m, int(c))] = b


def marken(fn, a, b, halb=10.0, tol=0.12):
    """Stationen, die eine Fernfassung braucht, damit sie nach dem Biegen mit fn auf der Kurve bleibt. Die Fernfassung wird auf der
    geraden Achse ausgedünnt; ohne diese Schnitte liefen Kappe und Gesims nach dem Biegen als Sehne bis zu 1 m neben der Brücke. tol: gut ein halber Bildpunkt in 150 m"""
    st = np.arange(a, b + .5, 1.0)
    X = np.stack([fn(np.c_[st, np.full(len(st), t), np.zeros(len(st))]) for t in (-halb, halb)], 1)
    return [float(st[i]) for i in kit._duenn(X, tol)]
