"""Haus der Presse, Ostra-Allee 20: Hochhausscheibe mit elf Bürogeschossen, Flachbau mit zwei Höfen, Ost- und Nordflügel, Kopfbau, Halle.

Maße aus dem Oberflächenmodell DOM1 und dem Luftbild 2024, Teilungen aus freien Fotos (638 Fenster = 11 x (24 + 24 + 5 + 5)).
Bauachsen: u nach Nordnordwest entlang der Ostra-Allee, v nach Ostnordost von der Straße weg. Aufruf ohne Blender:
  python haus_der_presse.py  ->  godot/assets/models/presse/haus_der_presse.glb
"""
import random
import sys
from pathlib import Path

import numpy as np

WURZEL = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WURZEL / "tools/blender/stadtteile"))
from bau import BUCHSTABEN, UP, eck, gelaender, leibung, wand, zwischen  # noqa: E402
from lib import Netz, eins, kasten_profil, schreibe, v  # noqa: E402

U, V = np.array([-0.4701, -0.8826]), np.array([0.8826, -0.4701])
GRUND = -1.75                 # Gelände am Bau
TIEF = -2.6                   # Unterkante der Wände, steckt im Boden
ROT = (0.330, 0.045, 0.028)
z = random.Random(20)


def W(u, w):
    return U * u + V * w


def P(u, w, y):
    a = W(u, w)
    return v(a[0], y, a[1])


UU, VV = v(U[0], 0, U[1]), v(V[0], 0, V[1])


def seite(r, wo):
    """Wandrahmen einer Seite des Rechtecks r = (u0, u1, v0, v1), von außen gesehen links nach rechts"""
    a, b, c, d = r
    p, q = {"-v": ((b, c), (a, c)), "+v": ((a, d), (b, d)), "-u": ((a, c), (a, d)), "+u": ((b, d), (b, c))}[wo]
    return zwischen(W(*p), W(*q))


def farbe(f, ao=1.0):
    """Farbiger Lack: Eckpunktfarbe, die vierte Zahl bleibt frei"""
    return (f[0] * ao, f[1] * ao, f[2] * ao, 1.0)


def deckel(n, mat, l, y, f=(1, 0, 0.3, 1)):
    """Waagerechte Fläche nach oben über einem Umriss in u, v"""
    p = [P(a, b, y) for a, b in l]
    if np.cross(p[1] - p[0], p[2] - p[0])[1] < 0:
        p = p[::-1]
    n.vieleck(mat, p, f, None, UP)


def kasten(n, mat, u0, u1, w0, w1, y0, y1, f=(1, 0, 0.3, 1), ohne=("-y",)):
    n.quader(mat, P((u0 + u1) / 2, (w0 + w1) / 2, (y0 + y1) / 2), (u1 - u0, y1 - y0, w1 - w0), UU, UP, f, ohne)


def flaeche(n, mat, R, x0, x1, y0, y1, t=0.0, f=(1, 0, 0.3, 1), uv=None):
    n.vieleck(mat, [R.p(x0, y0, t), R.p(x1, y0, t), R.p(x1, y1, t), R.p(x0, y1, t)], f, uv or [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], R.a)


def fensterband(n, R, x0, x1, y0, y1, t, stock, start, mat="PresseFenster", nah=False, achse=1.3167):
    f = (1.0, stock / 32, start / 255, (y1 - y0) / 4.0)
    flaeche(n, mat, R, x0, x1, y0, y1, t, f, [(0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0)])
    if nah:
        m = int(round((x1 - x0) / achse))
        for i in range(m + 1):
            x = x0 + (x1 - x0) * i / m
            n.quader("PresseAlu", R.p(x, (y0 + y1) / 2, t - 0.09), (0.055, y1 - y0, 0.18), R.u, UP, (1, 1, 1, 1), ("-z", "+y", "-y"))


def bruestung(n, mat, R, x0, x1, y0, y1, t, start, zeile, f=None, tafel=1.1167):
    """Glasband vor der Brüstung mit Ober- und Unterseite. zeile: laufende Tafelreihe, damit jedes Geschoss andere Zeichen zieht"""
    f = f or (1.0, 0.0, start / 255, 1.0)
    v0 = zeile * tafel
    v1 = v0 + (y1 - y0)
    flaeche(n, mat, R, x0, x1, y0, y1, 0.0, f, [(0, v0), (x1 - x0, v0), (x1 - x0, v1), (0, v1)])
    n.vieleck("PresseAlu", [R.p(x0, y1, 0), R.p(x1, y1, 0), R.p(x1, y1, t), R.p(x0, y1, t)], (1, 1, 1, 1), None, UP)
    n.vieleck("PresseDunkel", [R.p(x0, y0, t), R.p(x1, y0, t), R.p(x1, y0, 0), R.p(x0, y0, 0)], (0.6, 0.6, 0.6, 1), None, -UP)


def bandseite(n, R, L, y0, hoehe, br, stoecke, kopf, mat, start, nah, fmat="PresseFenster", rand=0.2, sockel=0.0, feld=1.1167, st0=0):
    """Seite mit durchlaufenden Fensterbändern: je Geschoss Brüstung br und Fenster darüber, oben ein höheres Kopfband"""
    t = 0.20
    for k in range(stoecke):
        y = y0 + k * hoehe
        bruestung(n, mat, R, 0, L, y, y + br, t, start, k * 2, None, feld)
        fensterband(n, R, rand, L - rand, y + br, y + hoehe, t, k + st0, start + k, fmat, nah)
        for a, b in ((0, rand), (L - rand, L)):
            flaeche(n, "PresseAlu", R, a, b, y + br, y + hoehe, 0.0, (1, 1, 1, 1))
        for x, s in ((rand, 1), (L - rand, -1)):
            q = [R.p(x, y + br, 0), R.p(x, y + br, t), R.p(x, y + hoehe, t), R.p(x, y + hoehe, 0)]
            n.vieleck("PresseAlu", q if s > 0 else q[::-1], (0.8, 0.8, 0.8, 1), None, R.u * s)
    y = y0 + stoecke * hoehe
    bruestung(n, mat, R, 0, L, y, y + kopf, t, start, stoecke * 2, None, feld)
    if sockel > 0:
        flaeche(n, "PresseBeton", R, 0, L, y0 - sockel, y0, 0.12)


def giebel_glas(n, R, L, y0, hoehe, br, stoecke, kopf, mat, start, nah, spalten, von, bis, fmat="PresseFenster"):
    """Giebel ganz aus Tafeln, in der Mitte je Geschoss ein kurzes Fensterband"""
    w = L / spalten
    y1 = y0 + stoecke * hoehe + kopf
    loch = [eck(von * w, bis * w, y0 + k * hoehe + br, y0 + (k + 1) * hoehe) for k in range(stoecke)]
    wand(n, mat, R, [(0, y0), (L, y0)], [(0, y1), (L, y1)], loch, (1.0, 0.0, start / 255, 1.0))
    # Tafelteilung des Giebels: Die Flächen tragen Meter, der Werkstoff rechnet mit seiner Tafel
    for k, o in enumerate(loch):
        leibung(n, "PresseAlu", R, o, 0.20, (0.75, 0.75, 0.75, 1))
        fensterband(n, R, von * w, bis * w, o["yb"], o["oben"][0][1], 0.20, k, start + 60 + k, fmat, nah, w)


def attika(n, r, y, b=0.35, mat="PresseAlu", tief=0.0):
    """Umlaufende Blechkappe auf der Attika und Dachfläche dahinter"""
    a, c, d, e = r
    for q in ((a, c, d, d + b), (a, c, e - b, e), (a, a + b, d + b, e - b), (c - b, c, d + b, e - b)):
        kasten(n, mat, *q, y - 0.30, y + 0.05, (1, 1, 1, 1))


def turm(nah):
    n = Netz()
    r = (-1.0, 31.0, 3.5, 20.3)
    y0, st, br, k, kopf = 2.75, 3.35, 1.1167, 11, 2.1
    for wo, s in (("-v", 3), ("+v", 40)):
        R, L = seite(r, wo)
        bandseite(n, R, L, y0, st, br, k, kopf, "PresseTypo", s, nah)
    for wo, s in (("-u", 80), ("+u", 120)):
        R, L = seite(r, wo)
        giebel_glas(n, R, L, y0, st, br, k, kopf, "PresseTypo", s, nah, 13, 4, 9)
    yt = y0 + k * st + kopf
    attika(n, r, yt)
    deckel(n, "PresseKies", [(-0.7, 3.8), (30.7, 3.8), (30.7, 20), (-0.7, 20)], yt - 0.55)
    # Unterseite und zurückgesetztes Erdgeschoss
    p = [P(a, b, y0) for a, b in ((-1, 3.5), (31, 3.5), (31, 20.3), (-1, 20.3))]
    n.vieleck("PresseBeton", p if np.cross(p[1] - p[0], p[2] - p[0])[1] < 0 else p[::-1], (0.5, 0, 0.4, 1), None, -UP)
    kasten(n, "PresseBeton", 0.6, 29.6, 5.0, 18.9, TIEF, y0, (0.7, 0, 0.5, 1), ("-y", "+y"))
    for u in np.linspace(1.0, 29.6, 6):
        for w in (4.0, 19.8):
            kasten(n, "PresseBeton", u - 0.25, u + 0.25, w - 0.25, w + 0.25, TIEF, y0, (0.8, 0, 0.3, 1), ("-y", "+y"))
    # Dachterrasse: verglaster Aufbau unter einer weit auskragenden weißen Platte
    rd = (3.6, 25.6, 8.0, 16.8)
    for wo in ("-v", "+v", "-u", "+u"):
        R, L = seite(rd, wo)
        fensterband(n, R, 0, L, yt - 0.5, yt + 2.05, 0.0, 12, 200, "PresseFenster", nah)
    kasten(n, "PresseWeiss", 1.6, 27.4, 5.9, 18.3, yt + 2.05, yt + 2.42, (1, 1, 1, 1), ())
    kasten(n, "PresseWeiss", 13.0, 17.5, 10.5, 14.0, yt + 2.4, yt + 3.1, (0.85, 0.85, 0.85, 1))
    n.rohr("PresseAlu", [P(24, 9, yt + 2.4), P(24, 9, yt + 5.6)], 0.05, 5, farbe=(1, 1, 1, 1))
    if nah:
        gelaender(n, "PresseAlu", [P(a, b, yt) for a, b in ((0, 4.6), (30, 4.6), (30, 19.2), (0, 19.2), (0, 4.6))], 1.0, 2.0, 0, 0, (1.0, 0.55), 0.022)
    return n


SOCKEL = [(31.0, 0.2), (-31.0, 0.2), (-31.0, 31.6), (-24.6, 31.6), (-24.6, 44.3), (24.8, 44.9), (24.8, 32.9), (31.0, 20.6)]
HOF_S, HOF_N = (-24.0, -1.6, 8.5, 15.6), (6.0, 22.5, 35.0, 40.2)
DACH = 2.25


def relief(n, R, x0, x1, y0, y1, nah):
    """Betonrelief im Hof: Streifen, Fächer und Viertelbögen, eigene Anordnung"""
    zz = random.Random(1969)
    flaeche(n, "PresseRelief", R, x0, x1, y0, y1, -0.05, (0.9, 0, 0.4, 1))
    x, h = x0, y1 - y0
    f = (1, 0, 0.35, 1)
    while x < x1 - 0.6:
        b = min(zz.choice([1.1, 1.5, 1.9, 2.4]), x1 - x)
        art = zz.randrange(4)
        m = v(0, 0, 0)
        if art == 0:                                            # Fächer aus Keilen
            s = zz.choice([x, x + b])
            for i in range(5):
                a, c = y0 + h * i / 5, y0 + h * (i + 1) / 5
                e = x + b if s == x else x
                p = [R.p(s, y0 + h / 2, -0.10), R.p(e, a, -0.10), R.p(e, c, -0.10)]
                g = R.p(e, (a + c) / 2, -0.34)
                for q in ([p[0], p[1], g], [p[0], g, p[2]]):
                    q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ R.a > 0 else q[::-1]
                    n.vieleck("PresseRelief", q, f)
        elif art == 1:                                          # waagerechte Rippen
            for i in range(zz.choice([3, 4, 5])):
                y = y0 + h * (0.12 + 0.2 * i)
                n.quader("PresseRelief", R.p(x + b / 2, y, -0.16), (b * zz.uniform(0.6, 0.98), h * 0.10, 0.24), R.u, UP, f, ("-z",))
        elif art == 2:                                          # Viertelbögen
            o = (x, y0) if zz.random() < 0.5 else (x + b, y0)
            for r in (0.95, 0.62, 0.30):
                rr = min(b, h) * r
                a = np.linspace(0, np.pi / 2, 7) if o[0] == x else np.linspace(np.pi / 2, np.pi, 7)
                n.zug("PresseRelief", [R.p(o[0] + rr * np.cos(t), o[1] + rr * np.sin(t), -0.14) for t in a], kasten_profil(0.22, 0.17), R.a, farbe=f)
        else:                                                   # stehende Keile
            for i in range(3):
                a = x + b * i / 3
                p = [R.p(a, y0, -0.06), R.p(a + b / 3, y0, -0.30), R.p(a + b / 3, y1, -0.30), R.p(a, y1, -0.06)]
                n.vieleck("PresseRelief", p, f)
                n.vieleck("PresseRelief", [R.p(a + b / 3, y0, -0.30), R.p(a + b / 3, y0, 0), R.p(a + b / 3, y1, 0), R.p(a + b / 3, y1, -0.30)], f)
        x += b + 0.04


def flachbau(nah):
    n = Netz()
    m = len(SOCKEL)
    for i in range(m):
        R, L = zwischen(W(*SOCKEL[i]), W(*SOCKEL[(i + 1) % m]))
        glas = i in (0, 1, 4)                                   # Schauseiten: Ziegelsockel, Glasband, grüne Blechattika
        if glas:
            wand(n, "PresseZiegel", R, [(0, TIEF), (L, TIEF)], [(0, -0.95), (L, -0.95)])
            fensterband(n, R, 0, L, -0.95, 1.05, 0.12, 20, 150 + i, "PresseLaden", nah, 2.4)
        else:
            wand(n, "PresseZiegel", R, [(0, TIEF), (L, TIEF)], [(0, 1.05), (L, 1.05)])
        flaeche(n, "PresseKupfer", R, -0.12, L + 0.12, 1.05, DACH + 0.12, -0.12)
        n.vieleck("PresseDunkel", [R.p(-0.12, 1.05, 0.12), R.p(L + 0.12, 1.05, 0.12), R.p(L + 0.12, 1.05, -0.12), R.p(-0.12, 1.05, -0.12)], (0.6, 0.6, 0.6, 1), None, -UP)
        n.vieleck("PresseAlu", [R.p(-0.12, DACH + 0.12, -0.12), R.p(L + 0.12, DACH + 0.12, -0.12), R.p(L, DACH + 0.12, 0.25), R.p(0, DACH + 0.12, 0.25)], (1, 1, 1, 1), None, UP)
        if i == 0:                                              # Vordach aus hellen Platten entlang der Straßenseite
            for a, b in ((0.0, 17.6), (27.2, L)):
                n.quader("PresseWeiss", R.p((a + b) / 2, 1.18, -0.95), (b - a, 0.07, 1.75), R.u, UP, (0.46, 0.50, 0.49, 1))
                for x in np.arange(a + 0.6, b, 3.0):
                    n.quader("PresseAlu", R.p(x, 1.09, -0.95), (0.06, 0.12, 1.75), R.u, UP, (1, 1, 1, 1))
    # Dach mit Höfen: Streifen um die Öffnungen, dazu der höhere Saal
    g = (1, 0, 0.3, 1)
    a, b, c, d = HOF_S
    e, f, p, q = HOF_N
    for l in ([(-31, .2), (31, .2), (31, c), (-31, c)], [(-31, c), (a, c), (a, 31.6), (-31, 31.6)], [(b, c), (31, c), (31, 20.6), (30.9, 20.8), (b, 20.8)],
              [(a, d), (b, d), (b, 20.8), (a, 20.8)], [(a, 20.8), (30.8, 20.8), (24.8, 32.9), (24.8, p), (a, p)], [(-24.6, 31.6), (a, 31.6), (a, p), (-24.6, p)],
              [(-24.6, p), (e, p), (e, q), (-24.6, q)], [(f, p), (24.8, p), (24.8, q), (f, q)], [(-24.6, q), (24.8, q), (24.8, 44.9), (-24.6, 44.3)]):
        deckel(n, "PresseGruendach", l, DACH, g)
    saal = [(-23.6, 16.6), (-23.6, 32.2), (24.6, 32.2), (26.8, 21.0), (-1.2, 21.0), (-1.2, 16.6)]
    for i in range(len(saal)):
        s, t = saal[i], saal[(i + 1) % len(saal)]
        R, L = zwischen(W(*t), W(*s))
        if (R.o + R.u * L / 2 + R.a * 0.5 - P(0, 27, 0)) @ R.a < 0:
            R, L = zwischen(W(*s), W(*t))
        flaeche(n, "PresseKupfer", R, 0, L, DACH - 0.1, 3.5)
        n.vieleck("PresseAlu", [R.p(0, 3.5, 0), R.p(L, 3.5, 0), R.p(L, 3.5, 0.3), R.p(0, 3.5, 0.3)], (1, 1, 1, 1), None, UP)
    deckel(n, "PresseKies", saal, 3.4)
    for h, s in ((HOF_S, 170), (HOF_N, 180)):
        for wo in ("-v", "+v", "-u", "+u"):
            R, L = seite(h, wo)
            R = type(R)(R.o + R.u * L, -R.u)                    # Hofwände schauen nach innen
            wand(n, "PresseZiegel", R, [(0, TIEF), (L, TIEF)], [(0, 1.35), (L, 1.35)])
            flaeche(n, "PresseKupfer", R, 0, L, 1.35, DACH + 0.12, -0.06)
            if h is HOF_S and wo == "+v":
                relief(n, R, 0.6, L - 0.6, -1.0, 1.1, nah)
            elif wo in ("-v", "+v"):
                fensterband(n, R, 0.6, L - 0.6, -0.95, 1.05, -0.03, 21, s, "PresseLaden", nah, 2.4)
        deckel(n, "PressePlatten", [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])], GRUND + 0.06)
        for i in range(4):                                      # Sonnenschirme, im Luftbild orange, gelb und hellblau
            u = h[0] + (h[1] - h[0]) * (i + 0.6) / 4.4
            w = (h[2] + h[3]) / 2
            fb = [(0.62, 0.24, 0.05), (0.60, 0.46, 0.16), (0.24, 0.42, 0.50)][(i + (h is HOF_N)) % 3]
            o = P(u, w, GRUND + 2.95)
            e4 = [P(u + a * 1.7, w + b * 1.7, GRUND + 2.35) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for j in range(4):
                q3 = [e4[j], e4[(j + 1) % 4], o]
                q3 = q3 if np.cross(q3[1] - q3[0], q3[2] - q3[0])[1] > 0 else q3[::-1]
                n.vieleck("PresseLack", q3, farbe(fb), doppelt=True)
            n.rohr("PresseAlu", [P(u, w, GRUND), o], 0.03, 4, enden=False, farbe=(1, 1, 1, 1))
    # Eingang: gewölbtes Kupferdach auf vier Stützen, Rampe von der Straße
    um, hb = 8.7, 4.3
    B = [(um + hb * s, 1.25 + 1.0 * (1 - s * s)) for s in np.linspace(-1, 1, 9)]
    for (a, y), (b, yy) in zip(B[:-1], B[1:]):
        p = [P(a, -5.2, y), P(b, -5.2, yy), P(b, 0.3, yy), P(a, 0.3, y)]
        q = p if np.cross(p[1] - p[0], p[2] - p[0])[1] > 0 else p[::-1]
        uvw = [(x[0], x[1]) for x in ((a, -5.2), (b, -5.2), (b, .3), (a, .3))]
        n.vieleck("PresseKupfer", q, (1, 0, 0.25, 1), uvw if q is p else uvw[::-1])
        n.vieleck("PresseDunkel", [x - UP * 0.10 for x in q[::-1]], (0.7, 0.7, 0.7, 1))
        s = [P(a, -5.22, 1.15), P(b, -5.22, 1.15), P(b, -5.22, yy), P(a, -5.22, y)]
        s = s if np.cross(s[1] - s[0], s[2] - s[0]) @ -VV > 0 else s[::-1]
        n.vieleck("PresseWeiss", s, (0.9, 0.9, 0.9, 1), None, -VV)
    n.zug("PresseAlu", [P(a, -5.24, y + 0.04) for a, y in B], kasten_profil(0.10, 0.12), UP, farbe=(1, 1, 1, 1))
    for u in (um - 3.9, um + 3.9):
        for w in (-4.9, -0.6):
            n.rohr("PresseAlu", [P(u, w, TIEF), P(u, w, 1.25)], 0.09, 8, enden=False, farbe=(0.6, 0.62, 0.62, 1))
    kasten(n, "PressePlatten", um - 4.2, um + 4.2, -5.2, 0.2, TIEF, EINGANG)
    # Windfang mit Drehtür
    kasten(n, "PresseDunkel", um - 2.4, um + 2.4, -1.4, 0.4, EINGANG, 1.15, (1, 1, 1, 1))
    R, L = zwischen(W(um + 2.3, -1.42), W(um - 2.3, -1.42))
    fensterband(n, R, 0, L, EINGANG + 0.05, 1.05, 0.0, 20, 190, "PresseLaden", nah, 1.15)
    rampe = [P(um + 2.5, -15.6, GEHWEG), P(um - 2.5, -15.6, GEHWEG), P(um - 2.5, -5.2, EINGANG), P(um + 2.5, -5.2, EINGANG)]
    n.vieleck("PressePlatten", rampe if np.cross(rampe[1] - rampe[0], rampe[2] - rampe[0])[1] > 0 else rampe[::-1], (1, 0, 0.3, 1))
    for s in (-1, 1):
        u = um + s * 2.5
        q = [P(u, -15.6, TIEF - 0.3), P(u, -5.2, TIEF - 0.3), P(u, -5.2, EINGANG), P(u, -15.6, GEHWEG)]
        q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ (UU * s) > 0 else q[::-1]
        n.vieleck("PresseBeton", q, (0.8, 0, 0.5, 1))
        gelaender(n, "PresseAlu", [P(u - s * 0.12, -14.8, GEHWEG + 0.11), P(u - s * 0.12, -5.3, EINGANG)], 1.0, 1.9, 0, 0 if nah else 1, (1.0, 0.72, 0.44), 0.022)
    # Zwei Fahnenmasten und die weiße Stele neben dem Eingang
    for u in (16.5, 21.5):
        n.rohr("PresseAlu", [P(u, -7.6, TIEF), P(u, -7.6, 6.6)], 0.055, 6, farbe=(1, 1, 1, 1))
    s = [(-0.32, 0), (0.32, 0), (0.05, 5.0), (-0.12, 5.0)]
    n.platte("PresseWeiss", s, P(um - 5.0, -14.0, GRUND - 0.1), UU, UP, 0.16, farbe=(1, 1, 1, 1))
    return n


EINGANG = -1.30
GEHWEG = -2.50                 # Fuß der Rampe: der Gehweg liegt dort tiefer als das Gelände am Bau
# Glaskästen mit den alten Leuchtbuchstaben zwischen Gehweg und Beet: von der Straße gelesen von Nordwest nach Südost
KASTEN = list(zip("HAUSDERPRESSE", [40, 35, 30, 25, 20, 15.2, 3.4, -3, -8, -13, -18, -23, -28]))
KASTEN_V = -15.1


def buchstaben(nah):
    n = Netz()
    for c, u in KASTEN:
        kasten(n, "PresseBeton", u - 0.72, u + 0.72, KASTEN_V - 0.55, KASTEN_V + 0.55, TIEF, GRUND + 0.42, (1, 0, 0.3, 1))
        r = (u - 0.66, u + 0.66, KASTEN_V - 0.49, KASTEN_V + 0.49)
        y0, y1 = GRUND + 0.42, GRUND + 1.98
        kasten(n, "PresseLack", *r, y0, y1, farbe((0.050, 0.200, 0.330)), ("-y",))
        kasten(n, "PresseAlu", r[0] - 0.04, r[1] + 0.04, r[2] - 0.04, r[3] + 0.04, y1, y1 + 0.07, (0.8, 0.8, 0.8, 1))
        for wo in ("-v", "-u", "+u") if nah else ("-v",):
            R, L = seite(r, wo)
            b = min(L * 0.72, 0.92)
            for k, t in ((1.0, 0.035), (0.80, 0.045)) if nah else ((1.0, 0.03),):
                for l in BUCHSTABEN[c]:
                    p = [R.p(L / 2 + (a - 0.5) * b * k, (y0 + y1) / 2 + (h - 0.5) * 1.12 * k, -t) for a, h in l]
                    n.zug("PresseNeon", p, kasten_profil(0.045 if nah else 0.14, 0.03), R.a, farbe=(1, 1, 1, 1))
            if nah:                                             # Kantenprofile des Glaskastens
                for x in (0.0, L):
                    n.quader("PresseAlu", R.p(x, (y0 + y1) / 2, 0), (0.05, y1 - y0, 0.05), R.u, UP, (0.7, 0.7, 0.7, 1), ("+y", "-y"))
    return n


def ostfluegel(nah):
    n = Netz()
    r = (-105.4, -24.6, 32.0, 44.4)
    y0 = -0.35
    for wo, s in (("-v", 20), ("+v", 60)):
        R, L = seite(r, wo)
        bandseite(n, R, L, y0, 3.30, 1.30, 4, 0.75, "PresseWaschbeton", s, nah, "PresseFensterBraun", 0.35, 0.0)
        wand(n, "PresseBeton", R, [(0, TIEF), (L, TIEF)], [(0, y0), (L, y0)], t=0.15)
    yt = y0 + 4 * 3.30 + 0.75
    for wo, s in (("-u", 90), ("+u", 95)):
        R, L = seite(r, wo)
        loch = [eck(L / 2 - 1.3, L / 2 + 1.3, y0 + k * 3.3 + 1.3, y0 + (k + 1) * 3.3) for k in range(4)] if wo == "-u" else []
        wand(n, "PresseWaschbeton", R, [(0, TIEF), (L, TIEF)], [(0, yt), (L, yt)], loch, (1, 1, 0.35, 1))
        for k, o in enumerate(loch):
            leibung(n, "PresseBeton", R, o, 0.2)
            fensterband(n, R, L / 2 - 1.3, L / 2 + 1.3, o["yb"], o["oben"][0][1], 0.2, k, s, "PresseFensterBraun", nah)
    attika(n, r, yt)
    deckel(n, "PresseKies", [(r[0] + .3, r[2] + .3), (r[1] - .3, r[2] + .3), (r[1] - .3, r[3] - .3), (r[0] + .3, r[3] - .3)], yt - 0.25)
    kasten(n, "PresseWeiss", -101.5, -95.0, 35.0, 41.5, yt - 0.3, yt + 2.3, (0.9, 0.9, 0.9, 1))
    return n


def nordfluegel(nah):
    n = Netz()
    r = (24.9, 91.0, 33.3, 45.0)
    y0 = -1.55
    for wo, s in (("-v", 25), ("+v", 65)):
        R, L = seite(r, wo)
        bandseite(n, R, L, y0, 3.18, 1.06, 4, 0.95, "PresseTypoGrau", s, nah, "PresseFenster", 0.2, 0.0, 1.06)
        wand(n, "PresseBeton", R, [(0, TIEF), (L, TIEF)], [(0, y0), (L, y0)], t=0.15)
    yt = y0 + 4 * 3.18 + 0.95
    for wo, s in (("-u", 105), ("+u", 110)):
        R, L = seite(r, wo)
        giebel_glas(n, R, L, y0, 3.18, 1.06, 4, 0.95, "PresseTypoGrau", s, nah, 9, 4, 5)
    attika(n, r, yt)
    deckel(n, "PresseKies", [(r[0] + .3, r[2] + .3), (r[1] - .3, r[2] + .3), (r[1] - .3, r[3] - .3), (r[0] + .3, r[3] - .3)], yt - 0.25)
    kasten(n, "PresseWeiss", 43.0, 54.8, 36.8, 43.4, yt - 0.3, yt + 2.7, (0.95, 0.95, 0.95, 1))
    # Hauseingang mit Freitreppe an der Straßenseite
    for i in range(5):
        kasten(n, "PressePlatten", 58.0 - 0.0, 62.0, 33.3 - 0.35 * (5 - i), 33.3, TIEF, GRUND + 0.16 * (i + 1), (1, 0, 0.3, 1))
    kasten(n, "PresseDunkel", 58.6, 61.4, 33.0, 33.4, GRUND + 0.8, GRUND + 3.2, (1, 1, 1, 1))
    # Kopfbau an der Nordwestecke
    k = (90.4, 109.6, 21.6, 42.4)
    for wo, s in (("-v", 130), ("+v", 135), ("-u", 140), ("+u", 145)):
        R, L = seite(k, wo)
        if wo in ("-v", "+u"):
            bandseite(n, R, L, y0, 3.02, 1.02, 4, 0.35, "PresseTypoGrau", s, nah, "PresseFenster", 0.2, 0.0, 1.02)
            wand(n, "PresseBeton", R, [(0, TIEF), (L, TIEF)], [(0, y0), (L, y0)], t=0.15)
        else:
            wand(n, "PresseTypoGrau", R, [(0, TIEF), (L, TIEF)], [(0, y0 + 12.43), (L, y0 + 12.43)], (), (1.0, 0.0, s / 255, 1.0))
    yk = y0 + 12.43
    attika(n, k, yk)
    deckel(n, "PresseKies", [(k[0] + .3, k[2] + .3), (k[1] - .3, k[2] + .3), (k[1] - .3, k[3] - .3), (k[0] + .3, k[3] - .3)], yk - 0.25)
    return n


def halle(nah):
    """Flachbau an der ehemaligen Druckerei: Rahmen aus Tafeln in Rot- und Orangetönen, darin zwei Fensterreihen, helles Foliendach"""
    n = Netz()
    r = (25.0, 79.0, 45.0, 83.0)
    yt = 6.9
    toene = [(0.50, 0.060, 0.020), (0.56, 0.105, 0.025), (0.62, 0.165, 0.035), (0.38, 0.030, 0.022), (0.60, 0.130, 0.030), (0.26, 0.022, 0.024)]
    for wo, s in (("+v", 1), ("+u", 2), ("-u", 3)):
        R, L = seite(r, wo)
        wand(n, "PressePutzgrau", R, [(0, TIEF), (L, TIEF)], [(0, -0.85), (L, -0.85)])
        flaeche(n, "PresseDunkel", R, 0, L, -0.85, yt, 0.45, (1, 1, 1, 1))
        for y, h in ((-0.75, 2.6), (2.15, 2.6)):
            fensterband(n, R, 1.0, L - 1.0, y, y + h, 0.35, s, 210 + s, "PresseFenster", nah)
            flaeche(n, "PresseLack", R, 1.0, L - 1.0, y + h, y + h + 0.3, 0.3, farbe(ROT))
        m = int(round(L / 1.5))
        for i in range(m):                                      # Rahmen oben
            a, b = L * i / m, L * (i + 1) / m
            fb = farbe(z.choice(toene))
            flaeche(n, "PresseLack", R, a, b, 5.35, yt, -0.05, fb)
            n.vieleck("PresseLack", [R.p(a, 5.35, 0.45), R.p(b, 5.35, 0.45), R.p(b, 5.35, -0.05), R.p(a, 5.35, -0.05)], farbe(fb, 0.6), None, -UP)
        for x0, x1 in ((0, 1.0), (L - 1.0, L)):                 # Rahmen seitlich
            for j in range(4):
                a, b = -0.85 + 1.55 * j, -0.85 + 1.55 * (j + 1)
                fb = farbe(z.choice(toene))
                flaeche(n, "PresseLack", R, x0, x1, a, b, -0.05, fb)
                x = x1 if x0 == 0 else x0
                q = [R.p(x, a, -0.05), R.p(x, a, 0.45), R.p(x, b, 0.45), R.p(x, b, -0.05)]
                n.vieleck("PresseLack", q if x0 == 0 else q[::-1], farbe(fb, 0.7), None, R.u * (1 if x0 == 0 else -1))
        n.vieleck("PresseDunkel", [R.p(0, -0.85, 0), R.p(L, -0.85, 0), R.p(L, -0.85, 0.45), R.p(0, -0.85, 0.45)], (1, 1, 1, 1), None, UP)
        n.vieleck("PresseAlu", [R.p(0, yt, -0.05), R.p(L, yt, -0.05), R.p(L, yt, 0.4), R.p(0, yt, 0.4)], (1, 1, 1, 1), None, UP)
    deckel(n, "PresseWeiss", [(25, 45), (79, 45), (79, 83), (25, 83)], yt - 0.12, (0.93, 0.95, 0.96, 1))
    for u in (33, 42, 51, 60, 69):                              # flache Falten der Dachbahn
        kasten(n, "PresseWeiss", u - 0.2, u + 0.2, 46, 82, yt - 0.15, yt - 0.02, (0.72, 0.74, 0.75, 1))
    kasten(n, "PresseAlu", 28, 31.5, 60, 79, yt - 0.15, yt + 1.0, (0.7, 0.72, 0.73, 1))
    return n


def kollision():
    n = Netz()
    f = (1, 1, 1, 1)
    kasten(n, "k", -1.0, 31.0, 3.5, 20.3, 2.6, 42.0, f, ())
    kasten(n, "k", 0.6, 29.6, 5.0, 18.9, TIEF, 2.6, f)
    kasten(n, "k", 1.6, 27.4, 5.9, 18.3, 41.5, 44.2, f)
    for q in ((-105.4, -24.6, 32.0, 44.4, 13.6), (24.9, 91.0, 33.3, 45.0, 12.1), (90.4, 109.6, 21.6, 42.4, 10.9), (25.0, 79.0, 45.0, 83.0, 6.9),
              (43.0, 54.8, 36.8, 43.4, 14.8), (-23.6, 24.6, 16.6, 32.2, 3.4)):
        kasten(n, "k", *q[:4], TIEF, q[4], f)
    m = len(SOCKEL)
    for i in range(m):
        R, L = zwischen(W(*SOCKEL[i]), W(*SOCKEL[(i + 1) % m]))
        flaeche(n, "k", R, 0, L, TIEF, DACH)
    a, b, c, d = HOF_S
    e, g, p, q = HOF_N
    for l in ([(-31, .2), (31, .2), (31, c), (-31, c)], [(-31, c), (a, c), (a, 31.6), (-31, 31.6)], [(b, c), (31, c), (31, 20.8), (b, 20.8)],
              [(a, d), (b, d), (b, 20.8), (a, 20.8)], [(-24.6, 31.6), (24.8, 32.2), (24.8, p), (-24.6, p)], [(-24.6, p), (e, p), (e, q), (-24.6, q)],
              [(g, p), (24.8, p), (24.8, q), (g, q)], [(-24.6, q), (24.8, q), (24.8, 44.9), (-24.6, 44.3)]):
        deckel(n, "k", l, DACH)
    for h in (HOF_S, HOF_N):
        for wo in ("-v", "+v", "-u", "+u"):
            R, L = seite(h, wo)
            flaeche(n, "k", R, 0, L, TIEF, DACH)
        deckel(n, "k", [(h[0], h[2]), (h[1], h[2]), (h[1], h[3]), (h[0], h[3])], GRUND + 0.06)
    um = 8.7
    kasten(n, "k", um - 4.2, um + 4.2, -5.2, 0.2, TIEF, EINGANG, f)
    kasten(n, "k", um - 2.4, um + 2.4, -1.4, 0.4, EINGANG, 1.2, f)
    l = [P(um + 2.5, -15.6, GEHWEG), P(um - 2.5, -15.6, GEHWEG), P(um - 2.5, -5.2, EINGANG), P(um + 2.5, -5.2, EINGANG)]
    n.vieleck("k", l, f)
    for s in (-1, 1):
        kasten(n, "k", um + s * 2.4 - 0.06, um + s * 2.4 + 0.06, -14.8, -5.3, TIEF, EINGANG + 1.0, f)
        for w in (-4.9, -0.6):
            kasten(n, "k", um + s * 3.9 - 0.1, um + s * 3.9 + 0.1, w - 0.1, w + 0.1, TIEF, 1.2, f)
    kasten(n, "k", um - 5.35, um - 4.65, -14.1, -13.9, TIEF, 3.0, f)
    for u in (16.5, 21.5):
        kasten(n, "k", u - 0.08, u + 0.08, -7.68, -7.52, TIEF, 5.0, f)
    for _, u in KASTEN:
        kasten(n, "k", u - 0.72, u + 0.72, KASTEN_V - 0.55, KASTEN_V + 0.55, TIEF, GRUND + 2.0, f)
    return n


if __name__ == "__main__":
    k = {}
    leer = Netz()
    kasten(leer, "k", 0, 0.01, 10, 10.01, 0, 0.01)
    koll = kollision()
    for name, bau in (("turm", turm), ("flachbau", flachbau), ("buchstaben", buchstaben), ("ostfluegel", ostfluegel), ("nordfluegel", nordfluegel), ("halle", halle)):
        z.seed(20)
        k[name + "_nah"] = bau(True)
        z.seed(20)
        k[name + "_fern"] = bau(False)
        k[name + "_kollision"] = koll if name == "turm" else leer
    k = {a: b for a, b in k.items() if b is not leer}
    schreibe(str(WURZEL / "godot/assets/models/presse/haus_der_presse.glb"), k)
