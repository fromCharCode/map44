"""Rampenturm an der Nordostecke des Elbeparks: Auffahrt von der Straße auf das Parkdeck, befahrbar.

python rampe.py <zielordner>
Umriss, Gründach, offener Kern und die beiden Brücken nach DOM1, LoD2 und Orthophoto. Zahl der Windungen und Innenausbau sind nicht belegt:
Die Wendel ist so bemessen, dass die Steigung unter zehn Prozent bleibt und überall mehr als zweieinhalb Meter Platz sind.
"""
import math
import sys

import teile
from elbepark import DECK, UNTEN, bruestung
from teile import UP, Wand, bauen, waende, zufall

teile.wandbau.FERN.setdefault("ILeuchte", (1.0, 0.8, 0.4))
C, RI, RA = (200.8, 13.4), 7.2, 13.4
BODEN, WINKEL = -2.5, 630.0
DACH, KRONE, DECKE = 11.2, 11.6, 10.85
NO = [(C[0] + 13.8 * math.cos(math.radians(w)), C[1] - 13.8 * math.sin(math.radians(w))) for w in range(0, 91, 15)]
T = [(188.0, 29.5), (204.2, 29.5), (206.0, 31.5), (214.6, 31.5)] + NO + [(188.0, -0.4), (188.0, 7.6), (187.0, 10.5), (186.6, 13.6), (187.0, 17.0), (188.0, 22.3)]
TOR = (5.2, 12.8, BODEN - 1.7, 0.75)                        # auf der Ostwand, ab der Südostecke
PODEST = [(200.8, 20.6), (200.8, 29.2), (204.2, 29.2), (206.0, 31.5), (214.3, 31.5), (214.3, 19.5), (206.5, 19.5)]
INNEN = (0.55, 0, 0.5, 0.45)


def hoehe(w):
    return BODEN + (DECK - BODEN) * w / WINKEL


def p(w, r, dy=0.0):
    b = math.radians(w)
    return (C[0] + r * math.cos(b), hoehe(w) + dy, C[1] - r * math.sin(b))


def strahl(n):
    """Umriss des Turms, vom Kern aus gesehen in gleichen Winkeln. Die Ecken bleiben erhalten"""
    P = []
    for k in range(n):
        b = 2 * math.pi * k / n
        d = (math.cos(b), -math.sin(b))
        best = 1e9
        for i in range(len(T)):
            a, e = T[i], T[(i + 1) % len(T)]
            v = (e[0] - a[0], e[1] - a[1])
            m = d[0] * v[1] - d[1] * v[0]
            if abs(m) < 1e-9:
                continue
            q = (a[0] - C[0], a[1] - C[1])
            t, s = (q[0] * v[1] - q[1] * v[0]) / m, (q[0] * d[1] - q[1] * d[0]) / m
            if t > 0 and -1e-6 <= s <= 1 + 1e-6:
                best = min(best, t)
        P.append((C[0] + d[0] * best, C[1] + d[1] * best))
    for q in T:
        P[min(range(n), key=lambda k: math.dist(P[k], q))] = q
    return P


def rampe(st):
    n = (48, 24, 24)[st.s]
    R = strahl(n)
    K = [(C[0] + RI * math.cos(2 * math.pi * k / n), C[1] - RI * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        j = (k + 1) % n
        st.eck("Extensivdach", [(K[k][0], DACH, K[k][1]), (R[k][0], DACH, R[k][1]), (R[j][0], DACH, R[j][1]), (K[j][0], DACH, K[j][1])], (1, 0, 0.5, 0))
        for A, E in ((K[j], K[k]), (K[k], K[j])):            # Kranz um den offenen Kern
            Wand(st, A, E).recht("Weissblech", 0, math.dist(A, E), DECKE if A is K[j] else DACH, KRONE)
    st.flaeche("Extensivdach", K, 4.0, (0.55, 0, 0.5, 0))
    m = len(T)
    for i in range(m):
        a, b = T[i], T[(i + 1) % m]
        L = math.dist(a, b)
        w, v = Wand(st, a, b), Wand(st, b, a)
        y0 = DECKE - 0.15 if i == 2 else UNTEN + 2.0           # Ausfahrt zum Deck
        if i == 3:
            w.flaeche("Betonhell", y0, KRONE, [TOR] if st.s == 0 else [])
            if st.s:
                w.recht("Dunkel", *TOR, 0.03, (0.35, 0, 0.5, 0))
            else:
                v.flaeche("Betonhell", y0, DECKE, [(L - TOR[1], L - TOR[0], TOR[2], TOR[3])], col=INNEN)
                for u, r in ((TOR[0], True), (TOR[1], False)):
                    w.seite("Betonhell", u, TOR[2], TOR[3], -0.02, 0.02, r, INNEN)
                w.leiste("Gelbblech", TOR[0], TOR[1], TOR[3] - 0.25, TOR[3], -0.1, 0.12, "lrou", (1, 0, 0.5, 0.4))
        else:
            w.recht("Betonhell", 0, L, y0, KRONE)
            if st.s == 0:
                v.recht("Betonhell", 0, L, y0, DECKE, 0.0 if i == 2 else 0.02, INNEN)
    bruestung(st, "Weissblech", T, KRONE)
    # Brücken über den Hof: oben auf Deckhöhe, im Süden tiefer
    for z0, z1, ya, yb in ((-0.4, 6.0, DECK, DECK), (22.6, 28.4, 5.1, 5.8)):
        st.eck("Parkdeck", [(170.0, ya, z1), (188.0, yb, z1), (188.0, yb, z0), (170.0, ya, z0)], (1, 0, 0.5, 0))
        st.eck("Betonhell", [(170.0, ya - 0.7, z0), (188.0, yb - 0.7, z0), (188.0, yb - 0.7, z1), (170.0, ya - 0.7, z1)], (0.5, 0, 0.5, 0))
        for z, k in ((z1, 1), (z0, -1), (z1 - 0.25, -1), (z0 + 0.25, 1)):
            q = [(170.0, ya - 0.7, z), (188.0, yb - 0.7, z), (188.0, yb + 0.9, z), (170.0, ya + 0.9, z)]
            st.quad("Betonhell", q if k > 0 else q[::-1], (0, 0, k), [(0, 0), (18, 0), (18, 1.6), (0, 1.6)] if k > 0 else [(0, 1.6), (18, 1.6), (18, 0), (0, 0)], (1, 0, 0.5, 0))
        for z in (z0, z1 - 0.25):
            st.eck("Betonhell", [(170.0, ya + 0.9, z + 0.25), (188.0, yb + 0.9, z + 0.25), (188.0, yb + 0.9, z), (170.0, ya + 0.9, z)])
        for A, E, y in (((188.0, z0), (188.0, z1), yb), ((170.0, z1), (170.0, z0), ya)):
            if A[0] > 180 or y < 7:
                Wand(st, A, E).recht("Dunkel", 0.5, z1 - z0 - 0.5, y, y + 2.5, 0.04, (0.35, 0, 0.5, 0))
    if st.s:
        return
    # Boden, Kern, Wendel mit Brüstungen
    st.flaeche("Parkdeck", T, BODEN, (0.6, 0, 0.5, 0.4))
    st.eck("Parkdeck", [(214.6, BODEN, 26.3), (217.0, BODEN - 0.22, 26.3), (217.0, BODEN - 0.22, 18.7), (214.6, BODEN, 18.7)], (1, 0, 0.5, 0))
    for k in range(n):
        Wand(st, K[k], K[(k + 1) % n]).recht("Betonhell", 0, math.dist(K[k], K[(k + 1) % n]), BODEN - 0.3, 4.0, -0.2, INNEN)
    for k in range(8):
        x, _, z = p(45 * k + 20, RI - 0.05)
        st.stab("Betonhell", (x, 3.9, z), (x, DECKE, z), 0.20, 10, INNEN)
    d = 7.5
    for k in range(int(WINKEL / d)):
        a, e = k * d, (k + 1) * d
        st.quad("Parkdeck", [p(a, RI), p(a, RA), p(e, RA), p(e, RI)], UP, [(math.radians(t) * 10.3, r) for t, r in ((a, RI), (a, RA), (e, RA), (e, RI))], (0.7, 0, 0.5, 0.45))
        if a > 20:
            st.quad("Betonhell", [p(a, RI, -0.3), p(e, RI, -0.3), p(e, RA, -0.3), p(a, RA, -0.3)], -UP, None, (0.45, 0, 0.5, 0.45))
        for r, s in ((RI, 1), (RA, -1)):                       # s: Richtung, in die die Fahrbahnseite der Brüstung zeigt
            for rr, t, y0 in ((r, s, 0.0), (r - s * 0.18, -s, -0.3)):
                A, E = p(a, rr), p(e, rr)
                q = [(A[0], A[1] + y0, A[2]), (E[0], E[1] + y0, E[2]), (E[0], E[1] + 0.95, E[2]), (A[0], A[1] + 0.95, A[2])]
                N = [(t * math.cos(math.radians(x)), 0, -t * math.sin(math.radians(x))) for x in (a, e, e, a)]
                g = math.radians(a) * rr, math.radians(e) * rr
                U = [(g[0], 0), (g[1], 0), (g[1], 0.95), (g[0], 0.95)]
                um = (rr == r) == (r == RI)                    # Umlauf je nach Seite
                st.quad("Betonhell", q[::-1] if not um else q, N[::-1] if not um else N, U[::-1] if not um else U, (0.7, 0, 0.5, 0.45)) if t < 0 else st.quad("Betonhell", q if not um else q[::-1], N if not um else N[::-1], U if not um else U[::-1], (0.7, 0, 0.5, 0.45))
            i, o = min(r, r - s * 0.18), max(r, r - s * 0.18)
            st.quad("Weissblech", [p(a, i, 0.95), p(a, o, 0.95), p(e, o, 0.95), p(e, i, 0.95)], UP, None, (1, 0, 0.5, 0.45))
        if k % 2 == 0:
            st.quad("Markierung", [p(a, 10.24, 0.015), p(a, 10.36, 0.015), p(e, 10.36, 0.015), p(e, 10.24, 0.015)], UP, None, (0.8, 0, 0.5, 0.45))
        if k % 4 == 1 and a > 60:                              # Leuchten an der Unterseite der Windung darüber
            st.quad("ILeuchte", [p(a, 10.2, -0.32), p(e, 10.2, -0.32), p(e, 10.4, -0.32), p(a, 10.4, -0.32)], -UP, None, (1, 0, 0, 0.8))
    for w in range(0, 360, 30):
        b = math.radians(w)
        x, z = C[0] + 10.3 * math.cos(b), C[1] - 10.3 * math.sin(b)
        st.quad("ILeuchte", [(x - 0.6, DECKE - 0.02, z - 0.1), (x + 0.6, DECKE - 0.02, z - 0.1), (x + 0.6, DECKE - 0.02, z + 0.1), (x - 0.6, DECKE - 0.02, z + 0.1)], -UP, None, (1, 0, 0, 0.8))
    for k in range(n):
        j = (k + 1) % n
        st.eck("Betonhell", [(K[j][0], DECKE, K[j][1]), (R[j][0], DECKE, R[j][1]), (R[k][0], DECKE, R[k][1]), (K[k][0], DECKE, K[k][1])], INNEN)
    # Podest vor dem Deck
    st.flaeche("Parkdeck", PODEST, DECK, (0.8, 0, 0.5, 0.45))
    st.flaeche("Betonhell", PODEST, DECK - 0.3, (0.45, 0, 0.5, 0.45), False)
    for a, b in ((PODEST[5], PODEST[6]), (PODEST[6], PODEST[0]), ((200.8, 26.8), (200.8, 29.2))):
        L = math.dist(a, b)
        Wand(st, a, b).recht("Betonhell", 0, L, DECK - 0.3, DECK + 0.95, 0.0, INNEN)
        Wand(st, b, a).recht("Betonhell", 0, L, DECK, DECK + 0.95, 0.18, INNEN)
        Wand(st, a, b).lage("Weissblech", 0, L, DECK + 0.95, -0.18, 0.0, True)
    for x, z in ((206.3, 19.9), (206.5, 29.6)):
        st.stab("Betonhell", (x, BODEN, z), (x, DECK - 0.3, z), 0.25, 10, INNEN)


def k_rampe(k):
    d = 5.0
    for i in range(int(WINKEL / d)):
        a, e = i * d, (i + 1) * d
        A, B, E, F = p(a, RI), p(a, RA), p(e, RA), p(e, RI)
        k.eck("K", [A, B, E])
        k.eck("K", [A, E, F])
        for r in (RI, RA):
            q = [p(a, r, -0.3), p(e, r, -0.3), p(e, r, 1.0), p(a, r, 1.0)]
            k.eck("K", q[:3])
            k.eck("K", [q[0], q[2], q[3]])
    k.flaeche("K", T, BODEN)
    k.eck("K", [(214.6, BODEN, 26.3), (217.5, BODEN - 0.27, 26.3), (217.5, BODEN - 0.27, 18.7), (214.6, BODEN, 18.7)])
    n = len(T)
    for i in range(n):
        a, b = T[i], T[(i + 1) % n]
        L, w = math.dist(a, b), Wand(k, a, b)
        if i == 3:
            w.recht("K", 0, TOR[0], UNTEN, KRONE)
            w.recht("K", TOR[1], L, UNTEN, KRONE)
            w.recht("K", TOR[0], TOR[1], TOR[3], KRONE)
        else:
            w.recht("K", 0, L, DECKE - 0.15 if i == 2 else UNTEN, KRONE)
    k.flaeche("K", T, DACH)
    P = [(C[0] + 7.0 * math.cos(2 * math.pi * i / 16), C[1] - 7.0 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    waende(k, P, BODEN, 4.0)
    k.flaeche("K", PODEST, DECK)
    for a, b in ((PODEST[5], PODEST[6]), (PODEST[6], PODEST[0]), ((200.8, 26.8), (200.8, 29.2))):
        Wand(k, a, b).recht("K", 0, math.dist(a, b), DECK - 0.3, DECK + 1.0)
    for x, z in ((206.3, 19.9), (206.5, 29.6)):
        k.kasten("K", x - 0.25, x + 0.25, BODEN, DECK - 0.3, z - 0.25, z + 0.25)
    for z0, z1, ya, yb in ((-0.4, 6.0, DECK, DECK), (22.6, 28.4, 5.1, 5.8)):
        k.eck("K", [(170.0, ya, z1), (188.0, yb, z1), (188.0, yb, z0), (170.0, ya, z0)])
        for z in (z0, z1):
            k.eck("K", [(170.0, ya - 0.7, z), (188.0, yb - 0.7, z), (188.0, yb + 0.9, z), (170.0, ya + 0.9, z)])


if __name__ == "__main__":
    bauen(sys.argv[1], {"elbe_rampe": rampe}, {"elbe_rampe": k_rampe})
