"""Baum-, Strauch- und Heckenmodelle mit drei Detailstufen (reines numpy, schreibt .glb direkt).

Gerüst: Raumkolonisation (Runions 2007) in einer Kronenhülle je Art; die Anziehungspunkte sitzen in Laubballen, dadurch
entstehen Äste, die sich zu den Ballen hin verzweigen, und Lücken dazwischen. Astdicken nach dem Röhrenmodell.
Fichten werden quirlig aufgebaut. Laub: Zweigkarten (veg_sprays.py), Blattgröße in wahren Maßen.

Aufruf:  python tools/blender/veg_trees.py <ausgabe> [modell ...] [--vorschau <texturen> <bildordner>]

Je Datei drei Netze L0/L1/L2 mit einer Oberfläche (Rinde und Laub zusammen, ein Zeichenaufruf):
  NORMAL     Laub: nach außen gerichtet (Dichtegradient der Krone), nicht die Kartenebene -> weiche Kronenschattierung
  COLOR_0    R Himmelssicht (0 innen, 1 außen), G Zufall je Karte, B Windphase, A Windauslenkung (0 Stamm, 1 Spitze)
  TEXCOORD_0 Laub: Atlas 2 x 2 Zweige; Rinde: gekachelt
  TEXCOORD_1 x = Schicht (Laub 0..63, Rinde 64+Schicht), y = Höhe im Baum 0..1
"""
from __future__ import annotations

import json
import math
import os
import struct
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

LEAF = {n: i for i, n in enumerate(["linde", "ahorn", "platane", "kastanie", "eiche", "birke", "pappel", "kiefer", "fichte", "obst", "hecke", "farn"])}
BARK = {n: i for i, n in enumerate(["furche", "schuppe", "platane", "eiche", "birke", "kiefer", "glatt"])}
UP = np.array([0.0, 1.0, 0.0])

# Hülle: Radius (Anteil von R) über der relativen Kronenhöhe 0..1
RUND = [(0, .35), (.12, .72), (.3, .97), (.5, 1), (.7, .87), (.86, .6), (1, .12)]
EI = [(0, .42), (.12, .8), (.28, 1), (.5, .92), (.7, .7), (.86, .44), (1, .08)]
BREIT = [(0, .45), (.15, .86), (.35, 1), (.6, .93), (.8, .7), (.93, .4), (1, .15)]
HERZ = [(0, .40), (.12, .74), (.3, .96), (.46, 1), (.66, .88), (.84, .60), (1, .14)]
SCHLANK = [(0, .5), (.22, .88), (.45, 1), (.68, .86), (.86, .56), (1, .2)]
KEGEL = [(0, .62), (.12, .90), (.30, 1), (.52, .86), (.76, .56), (.92, .28), (1, .08)]
KUPPEL = [(0, .62), (.08, .84), (.25, .98), (.45, 1), (.65, .92), (.82, .72), (.94, .42), (1, .15)]
SCHIRM = [(0, .25), (.25, .7), (.5, 1), (.75, .9), (.92, .55), (1, .2)]

# H Höhe, R Kronenradius, base Kronenansatz, dbh Stammradius, lead Leittrieb bis Anteil der Höhe, clump Ballenradius,
# cards Karten in L0, size Kartenlänge in m (= wahre Zweiglänge), trop Aufwärtsdrang der Äste
# gap Abstand der Laubballen, saum tiefste Blätter (Anteil von base), innen Laub im Kroneninneren (Vorgabe: gleichmäßig).
# Die großen Straßenbäume sind aufgeastet: Bei 18 m Höhe beginnen die ersten Äste der Burgkstraßenlinden nach Fotos in 6 bis 9 m,
# über der Fahrbahn bleiben 4,5 m frei. Von unten sieht man in das Gerüst hinein
MODELS = {
    "linde_a":    dict(H=18.0, R=5.6, base=5.4, dbh=.30, env=HERZ, lead=.50, clump=1.5, cards=1900, size=1.25, leaf="linde", bark="furche", trop=.42, saum=.82, innen=.05, gap=1.60, seed=3),
    "linde_b":    dict(H=9.5, R=2.9, base=2.5, dbh=.13, env=EI, lead=.75, clump=1.0, cards=1610, size=.95, leaf="linde", bark="furche", trop=.4, seed=8),
    "ahorn_a":    dict(H=16.0, R=5.7, base=4.5, dbh=.28, env=RUND, lead=.5, clump=1.6, cards=2150, size=1.3, leaf="ahorn", bark="schuppe", trop=.3, saum=.80, innen=.25, gap=1.36, seed=5),
    "ahorn_b":    dict(H=9.0, R=2.9, base=2.4, dbh=.12, env=RUND, lead=.6, clump=1.0, cards=1470, size=1.0, leaf="ahorn", bark="glatt", trop=.4, seed=11),
    "platane_a":  dict(H=20.0, R=7.6, base=5.8, dbh=.42, env=BREIT, lead=.4, clump=1.75, cards=2600, size=1.5, leaf="platane", bark="platane", trop=.18, saum=.80, innen=.20, gap=1.36, seed=4),
    "kastanie_a": dict(H=15.0, R=5.9, base=3.9, dbh=.33, env=RUND, lead=.55, clump=1.6, cards=2200, size=1.4, leaf="kastanie", bark="schuppe", trop=.15, saum=.80, innen=.25, seed=7),
    "eiche_a":    dict(H=19.0, R=7.6, base=4.6, dbh=.42, env=BREIT, lead=.42, clump=1.6, cards=2600, size=1.25, leaf="eiche", bark="eiche", trop=.05, saum=.75, innen=.25, gap=1.36, seed=9, gnarl=.22),
    "birke_a":    dict(H=15.0, R=3.3, base=3.9, dbh=.15, env=SCHLANK, lead=.95, clump=1.05, cards=880, size=1.35, leaf="birke", bark="birke", trop=.55, seed=6, hang=True),
    "pappel_a":   dict(H=26.0, R=6.8, base=5.0, dbh=.48, env=EI, lead=.6, clump=1.9, cards=2940, size=1.45, leaf="pappel", bark="furche", trop=.6, seed=12),
    "kiefer_a":   dict(H=20.0, R=3.9, base=9.0, dbh=.23, env=SCHIRM, lead=.95, clump=1.05, cards=1750, size=1.05, leaf="kiefer", bark="kiefer", trop=.10, seed=2, flat=.42, stubs=12, gnarl=.16, gap=1.55),
    "fichte_a":   dict(H=17.0, R=3.1, base=1.0, dbh=.19, leaf="fichte", bark="kiefer", cards=2660, size=1.15, whorl=True, base_card=.12, seed=1),
    "obst_a":     dict(H=4.8, R=2.1, base=1.5, dbh=.10, env=RUND, lead=.35, clump=.75, cards=780, size=.8, leaf="obst", bark="glatt", trop=.3, seed=14),
    "obst_b":     dict(H=4.0, R=1.5, base=1.3, dbh=.075, env=EI, lead=.5, clump=.6, cards=590, size=.7, leaf="linde", bark="glatt", trop=.45, seed=15),
    "buche_a":    dict(H=26.0, R=4.8, base=11.0, dbh=.27, env=EI, lead=.8, clump=1.55, cards=2380, size=1.4, leaf="hecke", bark="glatt", trop=.5, seed=16),
    # Dieselben Arten frei stehend in Parks und auf Wiesen: Äste bis fast zum Boden, geschlossene Krone
    "linde_park": dict(H=18.0, R=5.6, base=3.4, dbh=.30, env=EI, lead=.72, clump=1.55, cards=2660, size=1.25, leaf="linde", bark="furche", trop=.35, seed=3),
    "eiche_park": dict(H=19.0, R=7.6, base=3.6, dbh=.42, env=BREIT, lead=.42, clump=1.6, cards=2940, size=1.25, leaf="eiche", bark="eiche", trop=.05, seed=9, gnarl=.22),
    "kastanie_park": dict(H=15.0, R=5.9, base=2.9, dbh=.33, env=RUND, lead=.55, clump=1.6, cards=2380, size=1.4, leaf="kastanie", bark="schuppe", trop=.15, seed=7),
    # Sträucher: mehrere Stämmchen ab Boden, belaubt bis unten
    "strauch_a":  dict(H=2.5, R=1.35, base=.12, dbh=.022, env=BREIT, lead=.1, clump=.42, cards=360, size=.62, leaf="hecke", bark="glatt", trop=.5, seed=21, stems=7),
    "strauch_b":  dict(H=1.35, R=.9, base=.03, dbh=.014, env=RUND, lead=.1, clump=.30, cards=240, size=.48, leaf="obst", bark="glatt", trop=.4, seed=22, stems=6),
    "strauch_c":  dict(H=3.6, R=1.7, base=.3, dbh=.035, env=BREIT, lead=.2, clump=.52, cards=460, size=.75, leaf="ahorn", bark="glatt", trop=.6, seed=23, stems=5),
    # Weidengebüsch am Ufer: steile, außen überhängende Ruten. Die gestauchte Birkenkarte (wide) ergibt schmale Blätter in
    # Reihen, die graugrüne Farbe mischt tree_near.gdshader (silber)
    "weide_a":    dict(H=4.4, R=2.3, base=.12, dbh=.036, env=BREIT, lead=.2, clump=.50, cards=640, size=1.10, leaf="birke", bark="glatt", trop=.75, seed=27, stems=11, wide=.46, rute=True, silber=.3),
    # Pillnitzer Kamelie: geschlossene Kuppel aus vielen Stämmen, bis knapp über den Boden belaubt (8,9 m hoch, 11 m breit)
    "kamelie_a":  dict(H=8.2, R=4.85, base=.7, dbh=.085, env=KUPPEL, lead=.15, clump=1.0, cards=3900, size=.92, leaf="hecke", bark="glatt", trop=.30, seed=61, stems=9),
    # Nadelgehölze der Friedhöfe. Eibe: mehrstämmig, breit kegelig, fast bis zum Boden dicht. Für den Lebensbaum genügt die
    # Farnkarte: Aus der Nähe sind seine flachen, gefiederten Triebe ihr sehr ähnlich, nur kleiner
    "eibe_a":     dict(H=8.5, R=3.1, base=.35, dbh=.11, env=KEGEL, lead=.5, clump=.95, cards=1650, size=1.0, leaf="fichte", bark="kiefer", trop=.45, seed=71, stems=4, gap=1.08, zweig=2.4),
    "lebensbaum_a": dict(form="kugel", H=4.4, R=.62, cards=760, size=.36, leaf="farn", bark="glatt", seed=72, spitz=.72, steil=1.1, streu=.24, wide=1.9, kern=((14, 16), (9, 10), (6, 6))),
    "eibe_schnitt": dict(form="kugel", H=1.7, R=.60, cards=460, size=.21, leaf="fichte", bark="glatt", seed=73, spitz=.25, streu=.38, kern=((14, 10), (10, 7), (6, 4))),
    "lebensbaum_hecke": dict(wand=True, H=2.0, R=.42, L=1.0, cards=560, size=.21, leaf="farn", bark="glatt", seed=74, steil=.9, streu=.30, wide=1.9, feld=(.13, .24, .40), fernlaub="hecke"),
    # Schnitthecke, 1 m lang, 1 m hoch, 0,7 m dick (wird je Hecke in Länge und Höhe skaliert)
    "hecke_a":    dict(hedge=True, H=1.0, R=.35, cards=552, size=.36, leaf="hecke", bark="glatt", seed=31),
    # Beete: niedrige geschnittene Kante, Stück von 0,5 m, und rund geschnittenes Formgehölz. Eigene Modelle, weil ein gestauchtes
    # Heckenstück an der Seite fast nur seinen Kern zeigt und die Blätter in die Länge zieht
    "beetkante_a": dict(form="kante", H=.31, R=.16, L=.5, cards=190, size=.15, triebe=26, leaf="hecke", bark="glatt", seed=51),
    # Geschnittene Hecke mit ebenen Flächen und scharfer Kante, Stück von 1 m. Hoch wie in Heckengärten, niedrig für Vorgärten
    "schnitt_hoch":  dict(wand=True, H=2.8, R=.60, L=1.0, cards=430, size=.22, leaf="hecke", bark="glatt", seed=53),
    "schnitt_tief":  dict(wand=True, H=1.3, R=.35, L=1.0, cards=270, size=.18, leaf="hecke", bark="glatt", seed=54),
    # Heiligenkraut als silbergraues Band, Polster für Zierbeete in Grau und in dunklem Purpur (mark: Farbton in tree_near.gdshader)
    "heilig_a":   dict(form="kante", H=.36, R=.22, L=.5, cards=230, size=.15, leaf="kiefer", bark="glatt", mark=.1, seed=55),
    "polster_grau": dict(form="kugel", H=.55, R=.42, cards=170, size=.19, leaf="kiefer", bark="glatt", mark=.1, seed=56),
    "polster_rot":  dict(form="kugel", H=.55, R=.42, cards=170, size=.22, leaf="hecke", bark="glatt", mark=.2, seed=57),
    "buchs_a":    dict(form="kugel", H=.95, R=.49, cards=420, size=.22, leaf="hecke", bark="glatt", seed=52),
    # Wurmfarn: Trichter aus überhängenden Wedeln
    "farn_a":     dict(fern=True, H=.75, R=.7, cards=15, size=1.0, leaf="farn", bark="glatt", seed=41),
}


def norm(v, axis=-1):
    return v / np.maximum(np.linalg.norm(v, axis=axis, keepdims=True), 1e-9)


def env_r(env, t):
    xs, ys = zip(*env)
    return np.interp(t, xs, ys)


def sphere(rng, n):
    return norm(rng.normal(size=(n, 3)))


# ------------------------------------------------------------------ Gerüst
class Skeleton:
    def __init__(self):
        self.p, self.par = [], []

    def add(self, p, par):
        self.p.append(np.asarray(p, float))
        self.par.append(par)
        return len(self.p) - 1


def attractors(m, rng):
    """Anziehungspunkte in Laubballen, die sich auf der Kronenhülle abstoßen"""
    H, R, B, cr = m["H"], m["R"], m["base"], m["clump"]
    hc = H - B
    flat = m.get("flat", 0.85)
    cen = []
    tries = 0
    while tries < 6000:
        tries += 1
        t = rng.uniform(0.02, 1.0)
        rr = R * env_r(m["env"], t)
        # außen häufiger als innen; im Inneren steht wenig Laub
        rad = max(0.0, rr - cr * 0.75) * rng.uniform(0.0, 1.0) ** 0.33
        a = rng.uniform(0, 2 * math.pi)
        c = np.array([rad * math.cos(a), min(B + t * hc, H - cr * flat * 0.9), rad * math.sin(a)])
        if all(np.linalg.norm((c - q) * [1, 1 / flat, 1]) > cr * m.get("gap", 1.28) for q in cen):
            cen.append(c)
    cen = np.array(cen)
    size = rng.uniform(0.8, 1.2, len(cen)) * cr
    n = max(14, int(2600 / len(cen)))
    pts = []
    for c, s in zip(cen, size):
        pts.append(c + sphere(rng, n) * (rng.uniform(0, 1, (n, 1)) ** 0.45) * s * [1, flat, 1])
    pts = np.concatenate(pts)
    return pts[pts[:, 1] > B * 0.8], cen


def colonize(m, rng):
    H, B = m["H"], m["base"]
    pts, cen = attractors(m, rng)
    ds = m["clump"] * 0.24
    sk = Skeleton()
    gn = m.get("gnarl", .10)
    tips = []
    if m.get("stems"):
        for k in range(m["stems"]):
            a = k / m["stems"] * 2 * math.pi + rng.uniform(-.4, .4)
            q = np.array([math.cos(a), 0, math.sin(a)]) * m["R"] * .12
            i = sk.add(q - UP * .05, -1 if k == 0 else 0)
            d = norm(UP * 1.4 + q / (m["R"] * .12) * rng.uniform(.3, .8))
            for _ in range(max(2, int(m["H"] * .3 / ds))):
                q = q + d * ds
                i = sk.add(q, i)
    else:
        i = sk.add([0, -0.15, 0], -1)
        y, x, z = -0.15, 0.0, 0.0
        vx, vz = rng.normal(0, .015, 2)
        while y < H * m["lead"]:
            vx = vx * .96 - x * .004 + rng.normal(0, gn * .16)
            vz = vz * .96 - z * .004 + rng.normal(0, gn * .16)
            k = 0.35 if y < B else 1.0
            y += ds
            x += vx * ds * k
            z += vz * ds * k
            i = sk.add([x, y, z], i)
    di, dk = m["clump"] * 4.0, m["clump"] * .40
    trop = m["trop"]
    alive = pts
    best = np.full(len(pts), 1e9)
    idle = np.zeros(len(pts), int)
    for it in range(260):
        P = np.array(sk.p)
        cand = np.nonzero(P[:, 1] > min(B * .92, H * .5))[0] if not m.get("stems") else np.arange(len(P))
        tr = cKDTree(P[cand])
        d, idx = tr.query(alive, distance_upper_bound=di)
        ok = np.isfinite(d)
        # Punkte, denen kein Trieb mehr näher kommt, aufgeben: sonst wickeln sich Äste endlos um sie herum
        nearer = d < best - ds * .15
        best = np.where(nearer, d, best)
        idle = np.where(nearer | ~ok, 0, idle + 1)
        keep = ~(ok & ((d < dk) | (idle > 3)))
        if not ok.any():
            di *= 1.3
            if di > H:
                break
            continue
        use = ok & keep
        if not use.any():
            break
        g = cand[idx[use]]
        v = norm(alive[use] - P[g])
        acc = np.zeros_like(P)
        np.add.at(acc, g, v)
        nodes = np.unique(g)
        dirs = norm(acc[nodes])
        # Aufwärtsdrang nahe am Stamm, außen frei; etwas Unruhe für knorrigen Wuchs
        par = np.array(sk.par)
        prev = np.array([norm(P[n] - P[par[n]]) if par[n] >= 0 else UP for n in nodes])
        dirs = norm(dirs + prev * .55 + UP * trop * .5 + rng.normal(0, gn, dirs.shape))
        new = P[nodes] + dirs * ds
        dd, _ = tr.query(new)
        added = 0
        for q, n, far in zip(new, nodes, dd):
            if far > ds * .55:
                sk.add(q, int(n))
                added += 1
        alive, best, idle = alive[keep], best[keep], idle[keep]
        if not added or len(alive) < 5:
            break
    # Dürräste (Kiefer): kurze Stummel unter der Krone
    if m.get("stubs"):
        P = np.array(sk.p)
        for _ in range(m["stubs"]):
            i = int(np.argmin(abs(P[:, 1] - rng.uniform(B * .45, B * 1.02)) + np.hypot(P[:, 0], P[:, 2])))
            a = rng.uniform(0, 2 * math.pi)
            d = norm(np.array([math.cos(a), rng.uniform(-.15, .3), math.sin(a)]))
            q = P[i]
            for _ in range(rng.integers(2, 6)):
                d = norm(d + rng.normal(0, .14, 3))
                q = q + d * .22
                i = sk.add(q, i)
                sk.stub = getattr(sk, "stub", set()) | {i}
    return sk, cen


def whorled(m, rng):
    """Fichte: Quirle mit überhängenden Ästen; liefert Gerüst und die Richtung der Zweigkarten"""
    H, R = m["H"], m["R"]
    sk = Skeleton()
    i = sk.add([0, -.15, 0], -1)
    trunk = [i]
    n = int(H / .3)
    for k in range(1, n + 1):
        trunk.append(sk.add([0.02 * math.sin(k * .5), -.15 + (H + .1) * k / n, 0.02 * math.cos(k * .37)], trunk[-1]))
    y = m["base"]
    rot = 0.0
    while y < H - .35:
        t = (y - m["base"]) / (H - m["base"])
        L = R * (1 - t) ** .85 * rng.uniform(.86, 1.1) + .15
        cnt = 6 if t < .75 else 5
        rot += 2.399
        for b in range(cnt):
            a = rot + b * 2 * math.pi / cnt + rng.uniform(-.25, .25)
            l_ = L * rng.uniform(.78, 1.12)
            j = trunk[min(int((y + .15) / (H + .1) * n), n)]
            q = np.array(sk.p[j]) + [0, rng.uniform(-.1, .1), 0]
            steps = max(2, int(l_ / .32))
            for s in range(steps):
                u = (s + 1) / steps
                # erst leicht abwärts, Spitze wieder aufwärts
                slope = (.35 * (t - .35) - .42 * math.sin(math.pi * min(1, u * 1.15)) * (1 - t) + .3 * max(0, u - .7)) + .15 * t
                d = norm(np.array([math.cos(a), slope, math.sin(a)]))
                q = q + d * l_ / steps
                j = sk.add(q, j)
        y += .42 * (1 - .35 * t)
    return sk, None


def radii(sk, m):
    par = np.array(sk.par)
    n = len(par)
    cnt = np.zeros(n)
    kids = np.zeros(n, int)
    for i in range(n - 1, -1, -1):          # Kinder haben immer größere Nummern als Eltern
        if kids[i] == 0:
            cnt[i] += 1
        if par[i] >= 0:
            cnt[par[i]] += cnt[i]
            kids[par[i]] += 1
    tip = 0.007 if m["H"] > 6 else 0.004
    root = m["dbh"] if not m.get("stems") else m["dbh"] * 2.2
    e = math.log(max(cnt[0], 2)) / math.log(root / tip)
    r = tip * cnt ** (1 / e)
    # Stamm verjüngt sich auch ohne Abzweigung leicht nach oben
    P = np.array(sk.p)
    r *= np.where(r > root * .5, 1.0 - 0.12 * np.clip(P[:, 1] / m["H"], 0, 1), 1.0)
    return P, par, r, cnt, kids


# ------------------------------------------------------------------ Netze
class Mesh:
    def __init__(self):
        self.v, self.n, self.uv, self.uv2, self.c, self.i = [], [], [], [], [], []
        self.k = 0

    def add(self, v, n, uv, uv2, c, idx):
        self.v.append(np.asarray(v, np.float32)); self.n.append(np.asarray(n, np.float32))
        self.uv.append(np.asarray(uv, np.float32)); self.uv2.append(np.asarray(uv2, np.float32))
        self.c.append(np.asarray(c, np.float32)); self.i.append(np.asarray(idx, np.uint32).ravel() + self.k)
        self.k += len(v)

    def arrays(self):
        return [np.concatenate(x) for x in (self.v, self.n, self.uv, self.uv2, self.c, self.i)]


def chains(P, par, cnt, r):
    """Gerüst in durchgehende Äste zerlegen (Fortsetzung = dickstes Kind)"""
    n = len(P)
    kids = [[] for _ in range(n)]
    for i in range(n):
        if par[i] >= 0:
            kids[par[i]].append(i)
    out = []
    stack = [(0, -1)]
    while stack:
        i, start = stack.pop()
        ch = [start] if start >= 0 else []
        while True:
            ch.append(i)
            if not kids[i]:
                break
            ks = sorted(kids[i], key=lambda k: -cnt[k])
            for k in ks[1:]:
                stack.append((k, i))
            i = ks[0]
        out.append(ch)
    return out


def tube(mesh, pts, rad, sides, bark, H, ao, flex, phase, flare=False, tile=1.1, rng=None, vis=1.0):
    n = len(pts)
    if n < 2:
        return
    t = norm(np.gradient(pts, axis=0))
    a = np.cross(t[0], [0.13, .31, .94] if abs(t[0][1]) > .7 else UP)
    a = a / np.linalg.norm(a)
    fr = []
    for k in range(n):
        a = a - t[k] * (a @ t[k])
        a = a / max(np.linalg.norm(a), 1e-9)
        fr.append((a, np.cross(t[k], a)))
    ang = np.linspace(0, 2 * math.pi, sides + 1)
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    rep = max(1, round(2 * math.pi * rad[0] / tile))
    V, N, U, U2, C = [], [], [], [], []
    ph = rng.uniform(0, 6.28, 3) if rng is not None else np.zeros(3)
    for k in range(n):
        rr = np.full(sides + 1, rad[k])
        if flare:
            y = max(pts[k][1], 0.0)
            f = math.exp(-y / max(.22, rad[0] * 1.3))
            rr = rr * (1 + f * (.40 + .42 * np.maximum(0, np.sin(ang * 3 + ph[0])) + .3 * np.maximum(0, np.sin(ang * 5 + ph[1]))))
            rr = rr * (1 + .035 * np.sin(ang * 2 + ph[2] + pts[k][1] * .8))
            rr[-1] = rr[0]
        dirn = np.cos(ang)[:, None] * fr[k][0] + np.sin(ang)[:, None] * fr[k][1]
        V.append(pts[k] + dirn * rr[:, None])
        N.append(dirn)
        U.append(np.column_stack([ang / (2 * math.pi) * rep, np.full(sides + 1, seg[k] / tile)]))
        U2.append(np.column_stack([np.full(sides + 1, 64.0 + bark), np.full(sides + 1, np.clip(pts[k][1] / H, 0, 1))]))
        thin = 1 - np.clip((rad[k] - .010) / .045, 0, 1)            # Zweige sind dunkler und glatter als die Borke (tree_near.gdshader)
        C.append(np.column_stack([np.full(sides + 1, ao[k]), np.full(sides + 1, thin), np.full(sides + 1, phase), np.full(sides + 1, flex[k])]))
    idx = []
    w = sides + 1
    for k in range(n - 1):
        for s in range(sides):
            q = k * w + s
            idx += [q, q + w, q + 1, q + 1, q + w, q + w + 1]
    mesh.add(np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(U2), np.concatenate(C), idx)


def simplify(ch, P, r, tol):
    """Stützstellen dort auslassen, wo der Ast gerade ist"""
    keep = [0]
    for i in range(1, len(ch) - 1):
        a, b, c = P[ch[keep[-1]]], P[ch[i]], P[ch[i + 1]]
        d = norm(c - a)
        off = np.linalg.norm((b - a) - d * ((b - a) @ d))
        far = np.linalg.norm(b - a)
        if off > tol * max(r[ch[i]], .02) or far > 1.6:
            keep.append(i)
    keep.append(len(ch) - 1)
    return [ch[i] for i in keep]


class Density:
    """Laubdichte auf einem Gitter: liefert Normalen (Gradient) und Himmelssicht (Strahlen durch die Krone)"""

    def __init__(self, pos, area, H, cell):
        self.c = cell
        self.o = pos.min(0) - 6 * cell
        dim = np.ceil((pos.max(0) - self.o) / cell).astype(int) + 7
        g = np.zeros(dim)
        q = ((pos - self.o) / cell)
        i0 = np.floor(q).astype(int)
        f = q - i0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = np.abs(1 - dx - f[:, 0]) * np.abs(1 - dy - f[:, 1]) * np.abs(1 - dz - f[:, 2])
                    np.add.at(g, (i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz), w * area)
        self.g = g / cell ** 3                                    # m² Blattfläche je m³
        fine, wide = ndimage.gaussian_filter(self.g, 1.3), ndimage.gaussian_filter(self.g, 3.2)
        self.grad = [np.stack(np.gradient(x), -1) for x in (fine, wide)]
        self.soft = ndimage.gaussian_filter(self.g, .8)

    def at(self, field, p):
        q = ((p - self.o) / self.c).T
        return ndimage.map_coordinates(field, q, order=1, mode="nearest")

    def normal(self, p, center, clumpy=.6):
        a = -np.stack([self.at(self.grad[0][..., k], p) for k in range(3)], -1)
        b = -np.stack([self.at(self.grad[1][..., k], p) for k in range(3)], -1)
        c = norm(p - center)
        return norm(norm(a) * clumpy + norm(b) * .45 + c * .45 + UP * .12)

    def sky(self, p, nd=26, reach=7.0, k=.55):
        """Anteil des Himmels, der durch das Laub noch zu sehen ist (nach oben gewichtet)"""
        i = np.arange(nd) + .5
        y = 1 - 1.55 * i / nd                                     # von senkrecht oben bis schräg nach unten
        ph = i * 2.39996
        s = np.sqrt(np.maximum(0, 1 - y * y))
        dirs = np.stack([s * np.cos(ph), y, s * np.sin(ph)], -1)
        w = np.clip(.45 + .55 * y, .08, 1)
        out = np.zeros(len(p))
        steps = np.arange(.4, reach, .45)
        for d, wi in zip(dirs, w):
            tau = np.zeros(len(p))
            for st in steps:
                tau += self.at(self.soft, p + d * st)
            out += wi * np.exp(-k * tau * .45)
        return out / w.sum()


def cards_mesh(mesh, base, d, n, size, layer, dens, center, H, rng_c, bend, grid, wide=1.0):
    """Zweigkarten: base Fußpunkt, d Zweigrichtung, n Kartennormale, size Länge; grid = (nu, nv) Unterteilung"""
    nu, nv = grid
    m = len(base)
    s = np.cross(d, n)
    u = np.linspace(0, 1, nu + 1)
    v = np.linspace(0, 1, nv + 1)
    uu, vv = np.meshgrid(u, v)
    uu, vv = uu.ravel(), vv.ravel()
    k = len(uu)
    x = (uu - .5)[None, :, None] * size[:, None, None] * wide
    y = vv[None, :, None] * size[:, None, None]
    # Karte leicht gewölbt: Ränder und Spitze hängen
    drop = (bend[:, None, None] * size[:, None, None]) * (.55 * vv[None, :, None] ** 2 + .9 * (uu - .5)[None, :, None] ** 2)
    pos = base[:, None] + s[:, None] * x + d[:, None] * y - n[:, None] * drop
    flat = pos.reshape(-1, 3)
    N = dens.normal(flat, center)
    ao = dens.sky(flat)
    var = rng_c.integers(0, 4, m)
    mir = rng_c.integers(0, 2, m)
    U = np.where(mir[:, None] == 1, 1 - uu[None], uu[None])
    ua = (U + (var % 2)[:, None]) * .5
    va = ((1 - vv)[None] + (var // 2)[:, None]) * .5
    uv = np.stack([ua, va], -1).reshape(-1, 2)
    hue = np.repeat(rng_c.uniform(0, 1, m), k)
    pha = np.repeat(rng_c.uniform(0, 1, m), k)
    flex = np.clip(np.tile(.35 + .65 * vv, m), 0, 1)
    col = np.column_stack([ao, hue, pha, flex])
    uv2 = np.column_stack([np.full(m * k, float(layer)), np.clip(flat[:, 1] / H, 0, 1)])
    idx = []
    w = nu + 1
    for j in range(nv):
        for i in range(nu):
            q = j * w + i
            idx += [q, q + w, q + 1, q + 1, q + w, q + w + 1]
    idx = (np.array(idx)[None] + (np.arange(m) * k)[:, None])
    mesh.add(flat, N, uv, uv2, col, idx)
    return ao


def place_cards(m, sk_data, rng):
    """Zweigkarten an dünnen Ästen: Fußpunkt, Richtung, Normale, Größe"""
    P, par, r, cnt, kids, stub = sk_data
    want = m["cards"]
    thin = np.nonzero((par >= 0) & (r < np.quantile(r, .93 if not m.get("stems") else .97)) & (P[:, 1] > m["base"] * .75))[0]
    thin = np.array([i for i in thin if i not in stub])
    w = 1.0 / np.maximum(cnt[thin], 1) ** .55
    w = np.where(kids[thin] == 0, 2.2, w)
    # jeder Trieb mindestens eine Karte, Rest nach Gewicht verteilt
    tips = thin[kids[thin] == 0]
    if "innen" in m:
        # Im Schatten der eigenen Krone verkahlen die Äste: Laub sitzt in einer Schale, von unten sieht man in das Gerüst hinein
        t = np.clip((P[:, 1] - m["base"]) / (m["H"] - m["base"]), 0, 1)
        lage = np.maximum(np.hypot(P[:, 0], P[:, 2]) / (m["R"] * env_r(m["env"], t)), t)
        voll = m["innen"] + (1 - m["innen"]) * np.clip((lage - .42) / .34, 0, 1)
        w = w * voll[thin]
        tips = tips[rng.uniform(size=len(tips)) < voll[tips]]
    pick = list(rng.permutation(tips)[:int(want * .6)])
    pick += list(rng.choice(thin, max(0, want - len(pick)), p=w / w.sum()))
    pick = np.array(pick)
    f = rng.uniform(0, 1, len(pick))[:, None] * (kids[pick] != 0)[:, None]
    base = P[pick] * (1 - f) + P[par[pick]] * f
    ax = norm(P[pick] - P[par[pick]])
    cen = np.array([0, m["base"] + (m["H"] - m["base"]) * .42, 0])
    out = norm(base - cen)
    size = m["size"] * rng.uniform(.75, 1.2, len(pick))
    jit = rng.normal(0, 1, (len(pick), 3))
    if m.get("hang"):
        # unten hängende Ruten, zum Wipfel hin aufrecht: sonst wird aus der Birke ein Kegel
        t = np.clip((base[:, 1:2] / m["H"] - .52) / .38, 0, 1)
        d = norm(UP * (-1.0 + 1.75 * t) + out * (.34 + .35 * t) + jit * (.16 + .2 * t))
        n = norm(np.cross(d, sphere(rng, len(pick))))
    elif m.get("rute"):
        t = np.clip(base[:, 1:2] / m["H"], 0, 1)
        d = norm(ax * .55 + UP * (.75 - .35 * t) + out * [[1, .2, 1]] * (.35 + .55 * t) + jit * .17)
        n = norm(np.cross(d, sphere(rng, len(pick))))
    else:
        d = norm(ax * .75 + out * .75 + UP * .12 + jit * .38)
        # Blattflächen liegen überwiegend zum Himmel; ein Teil steht frei, sonst wirkt die Krone von der Seite gestreift
        up = np.where(rng.uniform(size=(len(pick), 1)) < .5, 1.0, .1)
        n0 = UP * up + out * .45 + sphere(rng, len(pick)) * .75
        n = norm(n0 - d * (n0 * d).sum(1, keepdims=True))
    base = base - d * size[:, None] * .12
    # nichts unter dem Boden
    low = base[:, 1] + np.minimum(d[:, 1], 0) * size
    base[:, 1] += np.maximum(0, (.05 if m["H"] < 6 else m["base"] * m.get("saum", .45)) - low)
    return base, d, n, size, cen


def whorl_cards(m, sk_data, rng):
    """Fichte: Karten liegen flach entlang der Äste, dazu hängende Zweige"""
    P, par, r, cnt, kids, stub = sk_data
    tr = np.hypot(P[:, 0], P[:, 2]) > .12
    idx = np.nonzero(tr & (par >= 0))[0]
    pick = np.concatenate([idx, rng.choice(idx, max(0, m["cards"] - len(idx)))])
    f = rng.uniform(0, 1, len(pick))[:, None]
    base = P[pick] * f + P[par[pick]] * (1 - f)
    ax = norm(P[pick] - P[par[pick]])
    side = norm(np.cross(ax, UP))
    sg = np.where(rng.uniform(size=len(pick)) < .5, -1.0, 1.0)[:, None]
    endd = (kids[pick] == 0)[:, None]
    d = norm(ax * np.where(endd, 1.4, .85) + side * sg * np.where(endd, .15, .75) - UP * .16 + rng.normal(0, .14, (len(pick), 3)))
    n0 = UP + rng.normal(0, .3, (len(pick), 3))
    hang = rng.uniform(size=len(pick)) < .28
    d[hang] = norm(ax[hang] * .5 - UP * .9 + rng.normal(0, .2, (hang.sum(), 3)))
    n0[hang] = side[hang] + rng.normal(0, .3, (hang.sum(), 3))
    n = norm(n0 - d * (n0 * d).sum(1, keepdims=True))
    t = np.clip(base[:, 1] / m["H"], 0, 1)
    size = m["size"] * rng.uniform(.7, 1.1, len(pick)) * (1 - .5 * t ** 2)
    base = base - d * size[:, None] * .1
    base[:, 1] += np.maximum(0, .1 - (base[:, 1] + np.minimum(d[:, 1], 0) * size))
    return base, d, n, size, np.array([0, m["H"] * .35, 0])


def hedge(m, rng):
    """1-m-Stück Schnitthecke: Karten auf den Flächen eines Quaders, Normalen je Fläche"""
    n = m["cards"]
    base, nn = [], []
    # gleichmäßige Folge statt reinem Zufall: gleich viele Karten schließen dichter, es bleiben keine Löcher in der Fläche
    step = np.array([.7548776662, .5698402910])
    for o, share, turn in (([0, 0, 1], .34, 0), ([0, 0, -1], .34, .37), ([0, 1, 0], .24, .11), ([1, 0, 0], .04, .53), ([-1, 0, 0], .04, .71)):
        cnt = int(round(n * share))
        a, b = ((np.arange(cnt)[:, None] * step + turn + rng.normal(0, .02, (cnt, 2))) % 1).T
        deep = rng.uniform(0, 1, cnt)
        if o[2]:
            p = np.column_stack([a - .5, .02 + .96 * b, o[2] * (.33 - .08 * deep)])
        elif o[1]:
            p = np.column_stack([a - .5, .98 - .10 * deep, .66 * b - .33])
        else:                                                       # Stirnseiten (sichtbar am Ende einer Hecke)
            p = np.column_stack([o[0] * (.5 - .08 * deep), .02 + .94 * a, .66 * b - .33])
        base += list(p)
        nn += [o] * cnt
    n = len(base)
    base, o = np.array(base), np.array(nn, float)
    d = norm(UP * .7 + o * .35 + rng.normal(0, .5, (n, 3)))
    n0 = o + sphere(rng, n) * .45
    nrm = norm(n0 - d * (n0 * d).sum(1, keepdims=True))
    size = m["size"] * rng.uniform(.75, 1.15, n)
    return base - d * size[:, None] * .5, d, nrm, size, o


KERN = .4       # Nachkomma der Laubschicht: geschlossene Fläche mit Blattzeichnung (tree_near.gdshader)


def hedge_core(mesh, lay, cells):
    """Kern der Hecke: geschlossener Kasten mit der Blattzeichnung der Karten, damit eine Lücke auf tiefer liegendes Laub
    zeigt. Er reicht bis an das Nachbarstück (die Stücke sind 6 % länger als ihr Abstand), sonst klafft dort eine Fuge."""
    X, Y, Z = .475, .88, .25
    rng = np.random.default_rng(12)
    nu, nv = cells
    for o, a, b, no, ku in (([-X, 0, Z], [2 * X, 0, 0], [0, Y, 0], [0, 0, 1], nu), ([X, 0, -Z], [-2 * X, 0, 0], [0, Y, 0], [0, 0, -1], nu),
                            ([X, 0, Z], [0, 0, -2 * Z], [0, Y, 0], [1, 0, 0], 1), ([-X, 0, -Z], [0, 0, 2 * Z], [0, Y, 0], [-1, 0, 0], 1),
                            ([-X, Y, Z], [2 * X, 0, 0], [0, 0, -2 * Z], [0, 1, 0], nu)):
        o, a, b = np.array(o, float), np.array(a, float) / ku, np.array(b, float)
        kv = 1 if no[1] else nv
        b = b / kv
        for i in range(ku):
            for j in range(kv):
                q = o + a * i + b * j
                v = np.array([q, q + a, q + a + b, q + b])
                # Blätter so groß wie auf den Karten (0,72 m je Kartenbild), je Feld ein anderer Ausschnitt
                e = np.minimum([np.linalg.norm(a) / .72, np.linalg.norm(b) / .72], 1)
                s = rng.uniform(0, 1, 2) * (1 - e)
                uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]]) * e + s
                col = np.column_stack([.34 + .34 * v[:, 1], np.full(4, rng.uniform(.3, .7)), np.zeros(4), np.zeros(4)])
                mesh.add(v, [no] * 4, uv, np.column_stack([np.full(4, lay + KERN), v[:, 1]]), col, [0, 1, 2, 0, 2, 3])


# Dicht belaubte Stellen im Kartenbild (u, v): Ein Feld des Kerns, das daneben läge, wäre eine glatte Fläche. Dazu die größte Breite
# eines Felds, bei den schmalen Farnwedeln kleiner. Ohne eigenen Eintrag gelten die Stellen der Hecke
DICHT = {"hecke": ([(.25, .83), (.74, .81), (.25, .33), (.32, .80), (.72, .74), (.23, .75)], .34),
         "fichte": ([(.24, .28), (.24, .36), (.74, .29), (.84, .32), (.22, .80), (.32, .81), (.75, .81), (.66, .83)], .18),
         "farn": ([(.25, .20), (.25, .30), (.75, .24), (.75, .34), (.25, .76), (.25, .67), (.77, .72), (.76, .81)], .13)}


def kernfeld(uv, mitte, versatz):
    """Ausschnitt um mitte, so verschoben, dass er im Laub eines der vier Zweige bleibt. Am unteren Rand jedes Zweigs sitzt der Stiel, er
    stünde sonst als rotbrauner Fleck in der Hecke"""
    uv = uv + mitte + versatz
    zelle = np.floor(np.array(mitte) * 2) / 2
    lo, hi = zelle + (.04, .02), zelle + (.46, .41)
    return uv + np.maximum(lo - uv.min(0), 0) - np.maximum(uv.max(0) - hi, 0)


def form(m, rng):
    """Geschnittene Form (Beetkante, Formgehölz): Oberfläche als Superellipse, darauf Karten, dahinter ein geschlossener Kern"""
    kante = m["form"] == "kante"
    H, R, e = m["H"], m["R"], 4.0 if kante else 2.5
    mid = np.array([0, 0 if kante else H * .45, 0])
    half = np.array([1.0, H, R]) if kante else np.array([R, H * .55, R])
    fl = np.array([0, 1, 1]) if kante else np.ones(3)              # die Kante ist in x durchgehend

    dicht, breit = DICHT.get(m["leaf"], DICHT["hecke"])

    def shell(u, k=0.0):
        """Punkt in Richtung u auf der um k verkleinerten Form"""
        h = half - k
        return u * ((np.abs(u / h) ** e * fl).sum(-1, keepdims=True)) ** (-1 / e) * fl

    def spitz(q):
        """Nach oben zulaufend (Säulen): ab einem Drittel der Höhe schmaler"""
        if "spitz" in m:
            q = q.copy()
            q[..., ::2] *= 1 - m["spitz"] * np.clip((q[..., 1:2] / H - .33) / .67, 0, 1) ** 1.5
        return q

    def normal(q):
        q = (q - mid) * fl / half
        return norm(np.sign(q) * np.abs(q) ** (e - 1) / half)

    n = m["cards"]
    u = sphere(rng, n * 14) * half
    p = shell(u) + mid
    if kante:
        p[:, 0] = rng.uniform(-.5, .5, len(p)) * m["L"]
    p = p[p[:, 1] > .02]
    p = p[thin_out(rng, spitz(p), None, n)]
    o = normal(p)
    p = spitz(p)
    size = m["size"] * rng.uniform(.8, 1.2, n)
    d = norm(UP * m.get("steil", .45) + o * .30 + rng.normal(0, m.get("streu", .5), (n, 3)))
    n0 = o + sphere(rng, n) * .42
    nrm = norm(n0 - d * (n0 * d).sum(1, keepdims=True))
    tief = rng.uniform(.05, .30, n)
    if "triebe" in m:                                               # Karten unterschiedlich tief: dazwischen dunkle Lücken
        tief = tief * 2.1 - .10
    licht = np.interp(tief, (.10, .50), (1.0, .50)) if "triebe" in m else np.ones(n)
    p = p - o * (size * tief)[:, None]
    base = p - d * size[:, None] * .5
    base[:, 1] += np.maximum(0, .01 - np.minimum(base[:, 1], base[:, 1] + d[:, 1] * size))
    if "triebe" in m:
        # Seit dem letzten Schnitt nachgewachsene Triebe: schmale Karten, die 2 bis 6 cm über die Schnittfläche stehen. Ohne sie ist die
        # Oberseite glatt wie ein Schlauch
        rt = np.random.default_rng(m["seed"] + 100)
        k = m["triebe"]
        w = rt.uniform(.32, .68, k) * math.pi                      # nur oben: An der Seite stünden sie als helle Zacken
        tp = shell(np.column_stack([np.zeros(k), np.sin(w) * H, np.cos(w) * R]))
        to = normal(tp)
        tp[:, 0] = (rt.permutation(k) + rt.uniform(.1, .9, k)) / k * m["L"] - m["L"] / 2
        ts = m["size"] * rt.uniform(.50, .80, k)
        td = norm(UP * .8 + to * .5 + rt.normal(0, .28, (k, 3)))
        tn = np.cross(td, norm(rt.normal(size=(k, 3))))
        base = np.vstack([base, tp + to * rt.uniform(.02, .06, k)[:, None] - td * ts[:, None]])
        p, o, d, nrm = np.vstack([p, tp]), np.vstack([o, to]), np.vstack([d, td]), np.vstack([nrm, norm(tn)])
        size, licht, n = np.append(size, ts), np.append(licht, rt.uniform(.92, 1.06, k)), n + k
    # Farbton als Nachkomma der Schicht, beim Kern dahinter in Schritten von 0,04 (tree_near.gdshader)
    lay, out = LEAF[m["leaf"]] + m.get("mark", 0), []
    kern = LEAF[m["leaf"]] + KERN + m.get("mark", 0) * .4
    for lod, cnt in enumerate((n, int(n * .5), int(n * .22))):
        keep = thin_out(rng, p, None, cnt) if lod else np.arange(n)
        k = math.sqrt(n / cnt) ** .85
        mesh = Mesh()
        # Kern: kleine Felder mit der Blattzeichnung der Karten
        nu, nv = ((5, 7), (3, 5), (2, 3))[lod] if kante else m.get("kern", ((16, 8), (11, 6), (7, 4)))[lod]
        rc = np.random.default_rng(12)
        for i in range(nu):
            for j in range(nv):
                q = []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if kante:
                        w = math.pi * b / nv
                        c = shell(np.array([0, math.sin(w) * H, math.cos(w) * R]), .035) + [(a / nu - .5) * m["L"], 0, 0]
                    else:
                        w, y = 2 * math.pi * a / nu, 1 - b / nv * 1.75
                        rad = math.sqrt(max(0, 1 - y * y))
                        c = shell(np.array([math.cos(w) * rad, y, math.sin(w) * rad]) * half + 1e-6, .055) + mid
                    q.append(c)
                v = np.array(q)
                ex = np.array([np.linalg.norm(v[1:3] - v[[0, 3]], axis=1).max(), np.linalg.norm(v[3] - v[0])]) / (2.6 * m["size"])
                uv = (np.array([[0, 1], [1, 1], [1, 0], [0, 0]]) - .5) * np.clip(ex, .1, breit) * [rc.choice([-1, 1]), 1]
                uv = kernfeld(np.roll(uv, rc.integers(0, 4), 0), dicht[rc.integers(0, len(dicht))], rc.uniform(-.015, .015, 2))
                col = np.column_stack([(.36 + .34 * np.clip(v[:, 1] / H, 0, 1)) * (.46 if "triebe" in m else 1), np.full(4, rc.uniform(.3, .7)), np.zeros(4), np.zeros(4)])
                mesh.add(spitz(v), normal(v), uv, np.column_stack([np.full(4, kern), np.clip(v[:, 1] / H, 0, 1)]), col, [0, 1, 2, 0, 2, 3])
        dens = Density(p, size * size * .4, H, .06)
        cards_mesh(mesh, base[keep] - d[keep] * (size[keep] * (k - 1) * .5)[:, None], d[keep], nrm[keep], size[keep] * k, lay, dens, mid, H,
                   np.random.default_rng(5), np.full(cnt, .10), (1, 1), m.get("wide", 1.0))
        v, nn, uv, uv2, c, i = mesh.arrays()
        leaf = uv2[:, 0] % 1 < .35
        nn[leaf] = norm(normal(v) + nn * .25)[leaf]
        c[leaf, 0] = (np.clip(.45 + .5 * v[:, 1] / H, 0, 1) * rng.uniform(.85, 1.0, len(v)))[leaf] * np.repeat(licht[keep], 4)
        c[leaf, 3] *= .2
        v[:, 1] = np.maximum(v[:, 1], -.03)
        out.append((v, nn, uv, uv2, c, i))
    return out


def wand(m, rng):
    """Schnitthecke mit ebenen Seiten: Karten flach auf Seiten und Oberseite, dahinter ein geschlossener Kern. In x durchgehend,
    ein Ende schließt das Spiel mit einem um 90 Grad gedrehten Stück"""
    H, R, L, n = m["H"], m["R"], m["L"], m["cards"]
    dicht, breit = DICHT.get(m["leaf"], DICHT["hecke"])
    lauf = 2 * H + 2 * R                                             # Umriss: links hoch, oben hinüber, rechts hinunter

    def umriss(w, k=0.0):
        """Punkt und Normale bei der Lauflänge w, um k nach innen gerückt"""
        w = np.asarray(w, float)
        li, re_ = w < H, w > H + 2 * R
        z = np.where(li, -R, np.where(re_, R, w - H - R))
        y = np.where(li, w, np.where(re_, lauf - w, H))
        o = np.stack([np.zeros_like(w), (~li & ~re_) * 1.0, re_ * 1.0 - li * 1.0], -1)
        return np.stack([np.zeros_like(w), np.minimum(y, H - k), np.clip(z, k - R, R - k)], -1), o

    w = rng.uniform(.04, lauf - .04, n * 14)
    p, o = umriss(w)
    p[:, 0] = rng.uniform(-.5, .5, len(p)) * L
    keep = thin_out(rng, p, None, n)
    p, o = p[keep], o[keep]
    # Größe und Richtung streuen stark: Gleich große, aufrechte Karten stünden als Flechtmuster in der Fläche
    size = m["size"] * rng.uniform(.65, 1.35, n)
    d = UP * m.get("steil", .28) + rng.normal(0, m.get("streu", .62), (n, 3))
    d = norm(d - o * (d * o).sum(1, keepdims=True) * .8)             # Zweige liegen in der Schnittfläche
    n0 = o + sphere(rng, n) * .34
    nrm = norm(n0 - d * (n0 * d).sum(1, keepdims=True))
    p = p - o * (size * rng.uniform(.06, .30, n))[:, None]
    base = p - d * size[:, None] * .5
    base[:, 1] += np.maximum(0, .01 - np.minimum(base[:, 1], base[:, 1] + d[:, 1] * size))
    spitze = (base + d * size[:, None])[:, 1]
    base[:, 1] -= np.maximum(0, spitze - H - .02)                    # nichts ragt über die Schnittkante
    lay, mid, out = LEAF[m["leaf"]], np.array([0, H * .5, 0]), []
    for lod, cnt in enumerate((n, int(n * .42), int(n * .05))):
        keep = thin_out(rng, p, None, cnt) if lod else np.arange(n)
        k = min(math.sqrt(n / cnt) ** .8, 1.9)
        mesh, rc = Mesh(), np.random.default_rng(12)
        # Kern in Feldern: nah so klein, dass die Blattzeichnung ihre Größe behält
        feld = m.get("feld", (.22, .40, .52))[lod]
        # Farnwedel im größeren Feld ergäben ein Fischgrätmuster. Ab der mittleren Stufe trägt der Kern deshalb das Laub der Hecke
        kern = m["leaf"]
        if lod and "fernlaub" in m:
            kern = m["fernlaub"]
            dicht, breit = DICHT[kern]
        nu = max(1, round(L / feld))
        ws = np.concatenate([np.linspace(a, b, max(1, round((b - a) / feld)) + 1)[:-1] for a, b in ((0, H), (H, H + 2 * R), (H + 2 * R, lauf))] + [[lauf]])
        for i in range(nu):
            for a, b in zip(ws, ws[1:]):
                q, no = umriss([a, b], .05)
                no = umriss([(a + b) / 2])[1][0]
                x0, x1 = (i / nu - .5) * L, ((i + 1) / nu - .5) * L
                v = np.array([q[0] + [x0, 0, 0], q[0] + [x1, 0, 0], q[1] + [x1, 0, 0], q[1] + [x0, 0, 0]])
                ex = np.clip(np.array([x1 - x0, b - a]) / (2.6 * m["size"]), .1, breit)
                uv = (np.array([[0, 1], [1, 1], [1, 0], [0, 0]]) - .5) * ex * [rc.choice([-1, 1]), 1]
                uv = kernfeld(np.roll(uv, rc.integers(0, 4), 0), dicht[rc.integers(0, len(dicht))], rc.uniform(-.015, .015, 2))
                # In der Ferne ist eine Lücke kleiner als ein Bildpunkt, dort liegt der Kern näher an der Helligkeit der Karten
                licht = (.36 + .34 * np.clip(v[:, 1] / H, 0, 1)) * (1.08, 1.25, 1.35)[lod]
                col = np.column_stack([licht, np.full(4, rc.uniform(.44, .56)), np.zeros(4), np.zeros(4)])
                tri = [0, 1, 2, 0, 2, 3]
                if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), no) < 0:
                    tri = tri[::-1]
                mesh.add(v, [no] * 4, uv, np.column_stack([np.full(4, LEAF[kern] + KERN), np.clip(v[:, 1] / H, 0, 1)]), col, tri)
        dens = Density(p, size * size * .4, H, .08)
        fuss = base[keep] - d[keep] * (size[keep] * (k - 1) * .5)[:, None]
        if "fernlaub" in m:                                          # auch die vergrößerten Karten enden an der Schnittkante
            fuss[:, 1] -= np.maximum(0, (fuss + d[keep] * (size[keep] * k)[:, None])[:, 1] - H - .01)
        cards_mesh(mesh, fuss, d[keep], nrm[keep], size[keep] * k, lay, dens, mid, H,
                   np.random.default_rng(5), np.full(cnt, .08), (1, 1), m.get("wide", 1.0))
        v, nn, uv, uv2, c, i = mesh.arrays()
        leaf = uv2[:, 0] % 1 < .35
        # Licht wie auf der Schnittfläche, nur leicht aufgelockert: Seiten und Oberseite bleiben als Flächen lesbar
        nn[leaf] = norm(np.repeat(o[keep], 4, 0) + nn[leaf] * .22)
        c[leaf, 0] = np.clip(.42 + .5 * v[leaf, 1] / H, 0, 1) * rng.uniform(.85, 1.0, leaf.sum())
        c[leaf, 3] *= .12
        v[:, 1] = np.clip(v[:, 1], -.03, H + .05)
        out.append((v, nn, uv, uv2, c, i))
    return out


def fern(m, rng):
    """Wedel im Trichter: außen flach überhängend, innen steil; L1 und L2 mit weniger Knicken und Wedeln"""
    n = m["cards"]
    out = []
    a = np.arange(n) * 2.39996 + rng.normal(0, .18, n)
    inner = np.arange(n) / (n - 1)
    el = np.radians(56 + 24 * inner + rng.normal(0, 4, n))
    o = np.column_stack([np.cos(a), np.zeros(n), np.sin(a)])
    d = o * np.cos(el)[:, None] + UP * np.sin(el)[:, None]
    nn = norm(UP * np.cos(el)[:, None] - o * np.sin(el)[:, None] + np.cross(d, UP) * rng.normal(0, .18, n)[:, None])
    nn = norm(nn - d * (nn * d).sum(1, keepdims=True))
    size = m["size"] * rng.uniform(.78, 1.08, n) * (1 - .25 * inner)
    base = o * .035 + UP * -.02
    bend = rng.uniform(1.05, 1.6, n) * (1 - .3 * inner)
    dens = Density(base + d * size[:, None] * .5, size * size * .2, m["H"], .12)
    for cnt, grid in ((n, (4, 6)), (n, (2, 3)), (8, (1, 2))):
        k = np.arange(n)[:cnt]
        mesh = Mesh()
        # die Kartennormale zeigt nach oben, die Wölbung zieht den Wedel nach außen und unten
        cards_mesh(mesh, base[k], d[k], nn[k], size[k], LEAF[m["leaf"]], dens, np.array([0, -.2, 0]), m["H"], np.random.default_rng(6), bend[k], grid)
        v, no, uv, uv2, c, i = mesh.arrays()
        r = np.hypot(v[:, 0], v[:, 2])
        c[:, 0] = np.clip(.22 + 1.1 * r / m["R"] + .25 * v[:, 1] / m["H"], 0, 1)
        c[:, 3] *= np.clip(r / m["R"], 0, 1) * .6
        out.append((v, norm(np.repeat(nn[k], (grid[0] + 1) * (grid[1] + 1), 0) * .8 + UP * .6 + v * [.5, 0, .5]), uv, uv2, c, i))
    return out


def thin_out(rng, base, size, n):
    """Teilmenge gleichmäßig über die Krone: nacheinander die Karte mit den dichtesten Nachbarn weglassen (blockweise)"""
    keep = np.arange(len(base))
    while len(keep) > n:
        t = cKDTree(base[keep])
        d = t.query(base[keep], k=4)[0][:, 1:].mean(1) * rng.uniform(.8, 1.25, len(keep))
        drop = min(len(keep) - n, max(1, len(keep) // 6))
        keep = np.delete(keep, np.argsort(d)[:drop])
    return keep


def build(name):
    m = MODELS[name]
    rng = np.random.default_rng(m["seed"])
    lay = LEAF[m["leaf"]] + m.get("silber", 0)
    if m.get("fern"):
        return fern(m, rng), None
    if m.get("form"):
        return form(m, rng), None
    if m.get("wand"):
        return wand(m, rng), None
    if m.get("hedge"):
        b, d, n, s, o = hedge(m, rng)
        dens = Density(b + d * s[:, None] * .5, s * s * .4, 1.0, .12)
        out = []
        for lod, cnt, grid in ((0, len(b), (1, 2)), (1, len(b) // 2, (1, 1)), (2, len(b) // 5, (1, 1))):
            keep = thin_out(rng, b, s, cnt) if lod else np.arange(len(b))
            k = math.sqrt(len(b) / len(keep)) ** .85
            mesh = Mesh()
            hedge_core(mesh, lay, (2, 2) if lod < 2 else (1, 1))
            cards_mesh(mesh, b[keep], d[keep], n[keep], s[keep] * k, lay, dens, np.array([0, .4, 0]), 1.0, np.random.default_rng(5), np.full(len(keep), .15), grid)
            v, nn, uv, uv2, c, i = mesh.arrays()
            leaf = uv2[:, 0] % 1 < .35                              # nur die Karten, der Kern trägt KERN
            end = np.clip((np.abs(v[:, 0:1]) - .44) / .06, 0, 1)
            face = np.sign(v[:, 2:3]) * np.array([[0, 0, 1.]]) + end * np.sign(v[:, 0:1]) * np.array([[1., 0, 0]]) * .6
            top = np.clip((v[:, 1:2] - .8) / .2, 0, 1)
            nn[leaf] = norm(face * (1 - top) + UP * top * 1.2 + nn * .35)[leaf]
            c[leaf, 0] = (np.clip(.30 + .55 * v[:, 1] + .15, 0, 1) * rng.uniform(.85, 1.0, len(v)))[leaf]
            c[leaf, 3] *= .35
            out.append((v, nn, uv, uv2, c, i))
        return out, None
    sk, cen = whorled(m, rng) if m.get("whorl") else colonize(m, rng)
    P, par, r, cnt, kids = radii(sk, m)
    # Gerüst glätten (die Kolonisation läuft in kurzen, eckigen Schritten)
    for _ in range(3):
        Q = P.copy()
        acc, k = np.zeros_like(P), np.zeros(len(P))
        np.add.at(acc, par[1:], P[1:] * cnt[1:, None]); np.add.at(k, par[1:], cnt[1:])
        mid = (par >= 0) & (k > 0)
        Q[mid] = P[mid] * .5 + .25 * P[par[mid]] + .25 * acc[mid] / k[mid, None]
        Q[:, 1] = np.where(P[:, 1] < .5, P[:, 1], Q[:, 1])
        P = Q
    stub = getattr(sk, "stub", set())
    data = (P, par, r, cnt, kids, stub)
    b, d, n, s, center = (whorl_cards if m.get("whorl") else place_cards)(m, data, rng)
    tipc = b + d * s[:, None] * .55
    dens = Density(tipc, s * s * .42, m["H"], max(.12, m["R"] / 13))
    ch = chains(P, par, cnt, r)
    flex = np.clip((np.linalg.norm(P * [1, .55, 1], axis=1) / (m["H"] * .75)), 0, 1) ** 1.6 * .5
    skyv = dens.sky(P)
    skyv = np.clip(.15 + .85 * skyv, 0, 1)
    out = []
    small = m["H"] < 6
    for lod in range(3):
        mesh = Mesh()
        rmin = [0.0095, .022, .055][lod] * (.45 if small else 1.0) * (m.get("zweig", 1.0) if lod < 2 else 1.0)      # zweig: im dichten Laub sieht man dünne Äste nicht
        for c_ in ch:
            q = [i for i in c_ if r[i] > rmin or i == c_[0]]
            if len(q) < 2:
                continue
            q = simplify(q, P, r, [.35, 1.0, 2.2][lod])
            rr = r[q].copy()
            if q[0] == c_[0] and c_ is not ch[0] and len(q) > 1:
                rr[0] = min(rr[0], rr[1] * 1.35)               # Astansatz: Wulst statt voller Stammdicke
            big = rr[min(1, len(rr) - 1)]
            sides = [[14, 9, 6, 4, 3], [9, 6, 4, 3, 3], [5, 4, 3, 3, 3]][lod][0 if big > .13 else 1 if big > .07 else 2 if big > .035 else 3 if big > .018 else 4]
            pts = P[q]
            fl = c_ is ch[0] and not m.get("stems")
            if fl and (lod < 2 or not small):                   # Wurzelanlauf braucht dichte Ringe am Boden
                ys = [-.15, 0, .12, .3, .6, 1.0] if lod < 2 else [-.15, .22, .7, 1.5]
                rest = [k for k in range(len(q)) if pts[k][1] > (1.3 if lod < 2 else 2.2)]
                tp = np.array([[np.interp(y, pts[:, 1], pts[:, 0]), y, np.interp(y, pts[:, 1], pts[:, 2])] for y in ys])
                pts, rr2 = np.concatenate([tp, pts[rest]]), np.concatenate([[np.interp(y, pts[:, 1], rr) for y in ys], rr[rest]])
                fx = np.concatenate([np.zeros(len(ys)), flex[np.array(q)[rest]]]); sv = np.concatenate([np.full(len(ys), skyv[q[0]]), skyv[np.array(q)[rest]]])
            else:
                rr2, fx, sv = rr, flex[q], skyv[q]
            # Jede Stufe lässt die dünnsten Äste weg. Das Ende läuft spitz aus, sonst steht dort ein abgesägter Stumpf
            rr2 = rr2.copy()
            rr2[-1] *= .55 if c_[-1] in stub else .12
            if fl and lod == 2 and not small:
                # Auf der niedrigen Stufe ist L2 schon ab 24 m zu sehen: der freie Stamm mit acht Seiten, in der Krone genügen fünf
                k = max(len(ys), int(np.searchsorted(pts[:, 1], .2 * m["H"])))
                if k < len(pts) - 1:
                    tube(mesh, pts[:k + 1], rr2[:k + 1], 8, BARK[m["bark"]], m["H"], sv[:k + 1], fx[:k + 1], 0.0, True, rng=np.random.default_rng(m["seed"]))
                    pts, rr2, sv, fx = pts[k:], rr2[k:], sv[k:], fx[k:]
                else:
                    sides = 8
            tube(mesh, pts, rr2, sides, BARK[m["bark"]], m["H"], sv, fx, 0.0, fl, rng=np.random.default_rng(m["seed"]), tile=1.1 if big > .06 else .7)
        cntc = [len(b), int(len(b) * .60), int(len(b) * (.30 if m.get("whorl") else .26))][lod]
        keep = np.arange(len(b)) if lod == 0 else thin_out(np.random.default_rng(4), tipc, s, cntc)
        k = (len(b) / len(keep)) ** (.5 * .85)
        bs = b[keep] - d[keep] * (s[keep] * (k - 1) * .45)[:, None]
        if small:
            bs[:, 1] = np.maximum(bs[:, 1], .03)
        cards_mesh(mesh, bs, d[keep], n[keep], s[keep] * k, lay, dens, center, m["H"], np.random.default_rng(9),
                   np.random.default_rng(10).uniform(.10, .42, len(b))[keep] * (0 if m.get("hang") else 1), [(1, 2), (1, 1), (1, 1)][lod], m.get("wide", 1.0))
        v, nn, uv, uv2, c, i = mesh.arrays()
        leaf = uv2[:, 0] < 64
        # Himmelssicht spreizen: außen 1, innen um 0,15
        lo, hi = np.quantile(c[leaf, 0], [.02, .9])
        c[leaf, 0] = np.clip(.12 + .88 * (c[leaf, 0] - lo) / (hi - lo), .10, 1)
        out.append((v, nn, uv, uv2, c, i))
    return out, dict(nodes=len(P), clumps=0 if cen is None else len(cen))


# ------------------------------------------------------------------ glTF
def write_glb(path, name, lods):
    buf, views, acc, meshes, nodes = b"", [], [], [], []

    def put(arr, ctype, typ, target, norm_=False, mm=False):
        nonlocal buf
        raw = arr.tobytes()
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw), target=target))
        buf += raw + b"\0" * (-len(raw) % 4)
        a = dict(bufferView=len(views) - 1, componentType=ctype, count=len(arr), type=typ)
        if norm_:
            a["normalized"] = True
        if mm:
            a["min"], a["max"] = [float(x) for x in arr.min(0)], [float(x) for x in arr.max(0)]
        acc.append(a)
        return len(acc) - 1
    for l, (v, n, uv, uv2, c, i) in enumerate(lods):
        at = dict(POSITION=put(v.astype("<f4"), 5126, "VEC3", 34962, mm=True), NORMAL=put(n.astype("<f4"), 5126, "VEC3", 34962),
                  TEXCOORD_0=put(uv.astype("<f4"), 5126, "VEC2", 34962), TEXCOORD_1=put(uv2.astype("<f4"), 5126, "VEC2", 34962),
                  COLOR_0=put((np.clip(c, 0, 1) * 255 + .5).astype("u1"), 5121, "VEC4", 34962, True))
        meshes.append(dict(name=f"{name}_L{l}", primitives=[dict(attributes=at, indices=put(i.astype("<u4"), 5125, "SCALAR", 34963), material=0)]))
        nodes.append(dict(name=f"L{l}", mesh=l))
    j = dict(asset=dict(version="2.0", generator="veg_trees.py"), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes,
             materials=[dict(name="Baum", doubleSided=True)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buf)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(buf), 0x004E4942) + buf)


# ------------------------------------------------------------------ Vorschau ohne Spiel (Seitenansicht)
def preview(name, lods, tex, out):
    from PIL import Image
    m = MODELS[name]
    ims = []
    name_je = {i: n for n, i in LEAF.items()}
    laub = {i: np.asarray(Image.open(f"{tex}/{name_je[i]}_col.png"), np.float32) / 255 for i in {LEAF[m["leaf"]], LEAF[m.get("fernlaub", m["leaf"])]}}
    sun = norm(np.array([.55, .75, .5]))
    for v, n, uv, uv2, c, idx in lods:
        S = 640
        sc = S * .94 / max(m["H"], 2.1 * m["R"])
        tri = idx.reshape(-1, 3)
        z = v[tri, 2].mean(1)
        order = np.argsort(z)
        img = np.zeros((S, S, 3)) + [.55, .62, .72]
        sx, sy = S / 2 + v[:, 0] * sc, S * .97 - v[:, 1] * sc
        lit = np.clip(n @ sun, 0, 1) * .85 * c[:, 0] + .38 * c[:, 0] * (.6 + .4 * n[:, 1])
        for t in tri[order]:
            X, Y = sx[t], sy[t]
            x0, x1, y0, y1 = int(max(X.min(), 0)), int(min(X.max() + 1, S - 1)), int(max(Y.min(), 0)), int(min(Y.max() + 1, S - 1))
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1] + .5
            den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if abs(den) < 1e-6:
                continue
            a = ((Y[1] - Y[2]) * (xx - X[2]) + (X[2] - X[1]) * (yy - Y[2])) / den
            b = ((Y[2] - Y[0]) * (xx - X[2]) + (X[0] - X[2]) * (yy - Y[2])) / den
            g = 1 - a - b
            ins = (a >= 0) & (b >= 0) & (g >= 0)
            if not ins.any():
                continue
            L = a * lit[t[0]] + b * lit[t[1]] + g * lit[t[2]]
            if uv2[t[0], 0] < 64:
                uu = a * uv[t[0], 0] + b * uv[t[1], 0] + g * uv[t[2], 0]
                vv = a * uv[t[0], 1] + b * uv[t[1], 1] + g * uv[t[2], 1]
                q = laub[int(uv2[t[0], 0])][np.clip((vv * 1024).astype(int), 0, 1023), np.clip((uu * 1024).astype(int), 0, 1023)]
                rgb = (q[..., :3] ** 2.2) * 2.6
                if uv2[t[0], 0] % 1 > .35:                          # Kern der Hecke, wie in tree_near.gdshader
                    rgb = rgb * (.88 + .12 * np.clip((q[..., 3:] - .15) / .45, 0, 1))
                else:
                    ins &= q[..., 3] > .45
            else:
                rgb = np.array([.10, .085, .07]) * 2.2
            w = img[y0:y1, x0:x1]
            w[ins] = np.clip((rgb * L[..., None])[ins], 0, 1) ** (1 / 2.2)
        ims.append(img)
    Image.fromarray((np.concatenate(ims, 1) * 255).astype(np.uint8)).save(f"{out}/{name}.png")


def main():
    args = sys.argv[1:]
    pv = None
    if "--vorschau" in args:
        k = args.index("--vorschau")
        pv = args[k + 1:k + 3]
        args = args[:k]
    out = args[0]
    os.makedirs(out, exist_ok=True)
    info = {}
    for name in args[1:] or list(MODELS):
        lods, st = build(name)
        write_glb(f"{out}/{name}.glb", name, lods)
        m = MODELS[name]
        info[name] = dict(height=m["H"], radius=m["R"], tris=[len(l[5]) // 3 for l in lods])
        print(name, info[name]["tris"], "Dreiecke,", st, "Kasten", np.round(lods[0][0].min(0), 1), np.round(lods[0][0].max(0), 1), flush=True)
        if pv:
            os.makedirs(pv[1], exist_ok=True)
            preview(name, lods, *pv)


if __name__ == "__main__":
    main()
