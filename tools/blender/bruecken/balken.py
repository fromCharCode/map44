"""Bauteile der Balkenbrücken (Flügelwegbrücke, A 4, Niederwartha): Fahrbahndeck, Kappen, Stahltröge, Pfeiler,
Lager, Geländer und Schutzplanken. Alle Funktionen schreiben in ein kit.Kit, Koordinaten (s, t, y)."""
import json
import math
import os

import numpy as np

import abschnitte
import kit
from kit import Kit, V, unit, C_SIDE, C_PIER, C_SOFFIT, C_KAPPE, S_WELD, S_RIVET, S_RAIL

DATA = os.environ.get("MAP44_DATA", os.path.expanduser("~/Library/Application Support/Godot/app_userdata/Dresden/data"))


def stations(a, b, step, extra=()):
    step = step * 3 if kit.GROB[0] else step
    st = sorted(set(np.round(np.arange(a, b, step), 3)) | {round(a, 3), round(b, 3)} | {round(e, 3) for e in extra if a < e < b})
    out = [float(st[0])]
    for s in st[1:]:
        if s - out[-1] > 0.3:
            out.append(float(s))
    out[-1] = float(b)
    return out


# ------------------------------------------------------------------------------------------------ Reste des LoD2-Decks
def rest(k, tile, ids, origin, axis, ranges):
    """Dreiecke des alten Decks außerhalb der Brücke (Rampen): auf die Bereiche ranges beschnitten übernehmen.
    Rückgabe: Dreiecke für die Kollision."""
    f = os.path.join(DATA, "tiles", tile, "city.json")
    if not os.path.exists(f):
        print("ohne Kartendaten, Rampenreste fehlen:", f)
        return []
    d = np.array(axis, float) / math.hypot(*axis)
    q = np.array([-d[1], d[0]])
    mats = {"top": "asphalt", "top_walk": "gehweg_alt", "top_conc": "gehweg_alt", "top_ballast": "schotter", "side": "beton", "bot": "beton", "curb": "bord"}
    col = []
    for m in json.load(open(f))["bridge_meshes"]:
        if m["id"] not in ids:
            continue
        for key, mat in mats.items():
            T = np.array(m.get(key, []), float).reshape(-1, 3, 3)
            for t in T:
                v = t[:, [0, 2]] - np.array(origin)
                p = np.stack([v @ d, v @ q, t[:, 1]], 1)
                n = np.cross(p[1] - p[0], p[2] - p[0])
                if np.dot(n, n) < 1e-10:
                    continue
                n = unit(n)
                if key.startswith("top"):
                    n = n if n[2] > 0 else -n
                elif key == "bot":
                    n = n if n[2] < 0 else -n
                else:
                    # Umlauf der Kartendaten: (s,t,y) ist gegen (x,y,z) gespiegelt
                    w = unit(np.cross(t[1] - t[0], t[2] - t[0]))
                    n = unit(np.array([w[0] * d[0] + w[2] * d[1], w[0] * q[0] + w[2] * q[1], w[1]]))
                for a, b in ranges:
                    c = _clip(_clip(list(p), a, 1), b, -1)
                    for i in range(1, len(c) - 1):
                        r = (c[0], c[i], c[i + 1])
                        ax = 1 if abs(n[2]) > 0.5 else 2
                        k.tri(mat, r, n, [(x[0], x[ax]) for x in r], kind=C_SIDE)
                        col.append(r)
    return col


def _clip(p, s, sg):
    out = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        da, db = (a[0] - s) * sg, (b[0] - s) * sg
        if da >= 0:
            out.append(a)
        if da * db < 0:
            out.append(a + (b - a) * da / (da - db))
    return out


# ------------------------------------------------------------------------------------------------ Deck
def road(k, st, G, L, R, mat="asphalt", parts=3):
    """Fahrbahn zwischen den Linien L(s) und R(s) auf der Höhe G"""
    for a, b in zip(st[:-1], st[1:]):
        for i in range(parts):
            f, g = i / parts, (i + 1) / parts
            ta0, ta1 = L(a) + (R(a) - L(a)) * f, L(a) + (R(a) - L(a)) * g
            tb0, tb1 = L(b) + (R(b) - L(b)) * f, L(b) + (R(b) - L(b)) * g
            k.quad(mat, V(a, ta0, G(a)), V(b, tb0, G(b)), V(b, tb1, G(b)), V(a, ta1, G(a)), V(0, 0, 1), [(a, ta0), (b, tb0), (b, tb1), (a, ta1)])


def kerb(k, st, G, K, sg, up=0.15, mat="bord", head=0.16):
    """Bordstein: Ansicht, Fase, Kopf. sg zeigt von der Fahrbahn weg"""
    f = 0.02 * sg
    for a, b in zip(st[:-1], st[1:]):
        ka, kb, ya, yb = K(a), K(b), G(a), G(b)
        k.quad(mat, V(a, ka, ya - 0.05), V(b, kb, yb - 0.05), V(b, kb, yb + up - 0.02), V(a, ka, ya + up - 0.02), V(0, -sg, 0),
               [(a, 0), (b, 0), (b, 0.18), (a, 0.18)])
        k.quad(mat, V(a, ka, ya + up - 0.02), V(b, kb, yb + up - 0.02), V(b, kb + f, yb + up), V(a, ka + f, ya + up), unit(V(0, -sg, 1)),
               [(a, 0.18), (b, 0.18), (b, 0.21), (a, 0.21)])
        if head > 0:
            k.quad(mat, V(a, ka + f, ya + up), V(b, kb + f, yb + up), V(b, kb + f + sg * head, yb + up), V(a, ka + f + sg * head, ya + up), V(0, 0, 1),
                   [(a, 0.21), (b, 0.21), (b, 0.21 + head), (a, 0.21 + head)])


def walk(k, st, G, GS, K, W, sg, up=0.15, mat="gehweg", head=0.18, inset=0.42):
    """Gehweg vom Bordkopf bis zum Gesims. UV.y = Abstand von der Außenkante W (daran liegen Linien und Licht)"""
    for a, b in zip(st[:-1], st[1:]):
        P = [V(a, K(a) + sg * head, G(a) + up), V(b, K(b) + sg * head, G(b) + up), V(b, W(b) - sg * inset, GS(b) + up), V(a, W(a) - sg * inset, GS(a) + up)]
        k.quad(mat, *P, V(0, 0, 1), [(p[0], abs(W(p[0]) - p[1])) for p in P])


def gesims(k, st, GS, W, sg, prof, mat="gesims", kinds=None, top=0.17):
    """Kappe mit Gesims: prof = [(Abstand über die Außenkante hinaus, Höhe über Fahrbahn), ...] von innen oben nach innen unten"""
    secs = [[V(s, W(s) + sg * a, GS(s) + h) for a, h in prof] for s in st]
    if kinds is None:
        kinds = []
        for (a0, h0), (a1, h1) in zip(prof[:-1], prof[1:]):
            f = abs(a1 - a0) > abs(h1 - h0)
            kinds.append(C_KAPPE if f and h0 > 0 else (C_SOFFIT if f else C_SIDE))
    k.sweep(mat, secs, C_SIDE, closed=False, u=list(st), flip=sg, top=[GS(s) + top for s in st], kinds=kinds)


def soffit(k, st, A, B, mat="beton_brett"):
    """Plattenunterseite zwischen den Raumkurven A(s) und B(s) -> (t, y)"""
    for a, b in zip(st[:-1], st[1:]):
        (t0, y0), (t1, y1), (t2, y2), (t3, y3) = A(a), A(b), B(b), B(a)
        n = np.cross(V(b - a, t1 - t0, y1 - y0), V(0, t3 - t0, y3 - y0))
        n = unit(n) if n[2] < 0 else -unit(n)
        w = math.hypot(t3 - t0, y3 - y0)
        k.quad(mat, V(a, t0, y0), V(b, t1, y1), V(b, t2, y2), V(a, t3, y3), n, [(a, 0), (b, 0), (b, w), (a, w)], kind=C_SOFFIT, width=w)


def joint(k, s, y, t0, t1, half=0.13, n=4, mat="edelstahl"):
    """Dehnfuge: Stahllamellen quer zur Fahrbahn mit Dichtprofil"""
    c, h = (t0 + t1) / 2, (t1 - t0) / 2
    for d in np.linspace(-half, half, n):
        k.box(mat, V(s + d, c, y + 0.002), V(0, h, 0), V(0.016, 0, 0), V(0, 0, 0.012), S_RAIL)
    k.box("gummi", V(s, c, y - 0.004), V(0, h, 0), V(half, 0, 0), V(0, 0, 0.01))


def drain(k, s, t, y, sg):
    """Straßenablauf am Bord: Gussrahmen mit Rost, knapp über der Fahrbahn"""
    c = V(s, t - sg * 0.22, y + 0.004)
    k.quad("rost", c + V(-0.25, -0.18, 0), c + V(0.25, -0.18, 0), c + V(0.25, 0.18, 0), c + V(-0.25, 0.18, 0), V(0, 0, 1),
           [(0, 0), (0.5, 0), (0.5, 0.36), (0, 0.36)])


# ------------------------------------------------------------------------------------------------ Stahlträger
def trough(k, st, tc, wt, wb, ytop, ybot, mat="stahl", lip=0.05):
    """Trapezkasten: oben wt breit bei ytop(s), unten wb(s) breit bei ybot(s); Bodenblech steht lip über"""
    tp = [ytop(s) for s in st]
    for sg in (-1, 1):
        web = [[V(s, tc + sg * wt / 2, ytop(s)), V(s, tc + sg * wb(s) / 2, ybot(s))] for s in st]
        k.sweep(mat, web, S_WELD, closed=False, u=st, flip=sg, top=tp)
    bot = [[V(s, tc - wb(s) / 2 - lip, ybot(s)), V(s, tc - wb(s) / 2 - lip, ybot(s) - 0.04), V(s, tc + wb(s) / 2 + lip, ybot(s) - 0.04),
            V(s, tc + wb(s) / 2 + lip, ybot(s))] for s in st]
    k.sweep(mat, bot, S_WELD, closed=False, u=st, flip=-1)
    # Obergurte als Streifen unter der Platte
    for sg in (-1, 1):
        fl = [[V(s, tc + sg * wt / 2 - 0.3, ytop(s)), V(s, tc + sg * wt / 2 - 0.3, ytop(s) - 0.03), V(s, tc + sg * wt / 2 + 0.3, ytop(s) - 0.03),
               V(s, tc + sg * wt / 2 + 0.3, ytop(s))] for s in st]
        k.sweep(mat, fl, S_WELD, closed=False, u=st, flip=-1)


def pier_stiffener(k, s, tc, wt, wb, ytop, ybot, half=0.45, out=0.32, beam=0.45, mat="stahl"):
    """Auflagerquerträger: Kastensteifen außen auf den Stegen und Querbalken unter dem Kasten"""
    for sg in (-1, 1):
        a, b = tc + sg * wt / 2, tc + sg * wb / 2
        q = [V(s, a, ytop), V(s, a + sg * out * 0.55, ytop), V(s, b + sg * out, ybot), V(s, b + sg * out, ybot - beam * 0.6), V(s, b, ybot - beam * 0.6)]
        k.plate(mat, q, V(1, 0, 0), half * 2, S_WELD, top=ytop)
    h = wb / 2 + out
    q = [V(s, tc - h, ybot - beam * 0.6), V(s, tc - h + beam * 0.5, ybot - beam), V(s, tc + h - beam * 0.5, ybot - beam), V(s, tc + h, ybot - beam * 0.6),
         V(s, tc + h, ybot - 0.02), V(s, tc - h, ybot - 0.02)]
    k.plate(mat, q, V(1, 0, 0), half * 2, S_WELD, top=ytop)


def bearing(k, s, t, y0, y1, r=0.38, socle=0.5):
    """Topflager auf Betonsockel: y0 Auflagerbank, y1 Unterkante Träger"""
    h = y1 - y0
    ys = y0 + h * socle
    k.box("beton_hell", V(s, t, (y0 + ys) / 2 - 0.02), V(r + 0.14, 0, 0), V(0, r + 0.14, 0), V(0, 0, (ys - y0) / 2 + 0.02), C_SIDE)
    k.box("stahl", V(s, t, ys + 0.02), V(r + 0.07, 0, 0), V(0, r + 0.07, 0), V(0, 0, 0.02))
    k.tube("edelstahl", [V(s, t, ys + 0.04), V(s, t, y1 - 0.05)], r * 0.86, 20, caps=(False, False))
    k.box("stahl", V(s, t, y1 - 0.025), V(r + 0.10, 0, 0), V(0, r + 0.07, 0), V(0, 0, 0.025))
    for e in (-1, 1):
        for g in (-1, 1):
            k.tube("stahl", [V(s + e * (r + 0.03), t + g * (r + 0.03), ys + 0.04), V(s + e * (r + 0.03), t + g * (r + 0.03), ys + 0.08)], 0.018, 6)


# ------------------------------------------------------------------------------------------------ Pfeiler
def slab_pier(k, s, tc, a0, a1, y0, y1, d, panel=None, cap=None, ch=0.35, mat="beton", mat_panel="beton_nut", base=None, d0=None):
    """Pfeilerscheibe quer zur Brücke: halbe Breite a0 unten (y0) auf a1 oben (y1), Dicke d (unten d0), Ecken ch gefast.
    panel = halbe Breite des Nutenfelds, cap = (Überstand, Höhe)"""
    base = y0 if base is None else base
    d0 = d if d0 is None else d0
    D = lambda y: (d0 + (d - d0) * (y - y0) / (y1 - y0)) / 2
    for e in (-1, 1):
        n = unit(V(e * (y1 - y0), 0, (d0 - d) / 2))
        P = lambda t, y: V(s + e * D(y), t, y)
        b0, b1 = a0 - ch, a1 - ch
        p = min(panel or 0, b1)
        kw = dict(kind=C_SIDE, top=y1, base=base)
        uv = lambda q: [(v[1], v[2] - y0) for v in q]
        if p > 0:
            m = 4                                  # Felder je 1/4 der Breite, dazwischen die Dehnfuge in der Mitte
            for i in range(m):
                t0, t1 = tc - p + 2 * p * i / m, tc - p + 2 * p * (i + 1) / m
                q = [P(t0, y0), P(t1, y0), P(t1, y1), P(t0, y1)]
                k.quad(mat_panel, *q, n, uv(q), **kw)
            for sg in (-1, 1):
                q = [P(tc + sg * p, y0), P(tc + sg * b0, y0), P(tc + sg * b1, y1), P(tc + sg * p, y1)]
                k.quad(mat, *q, n, uv(q), **kw)
            q = [P(tc - 0.012, y0), P(tc + 0.012, y0), P(tc + 0.012, y1), P(tc - 0.012, y1)]
            k.quad("gummi", *[v + n * 0.004 for v in q], n)
        else:
            q = [P(tc - b0, y0), P(tc + b0, y0), P(tc + b1, y1), P(tc - b1, y1)]
            k.quad(mat, *q, n, uv(q), **kw)
        for sg in (-1, 1):                         # Fase
            q = [P(tc + sg * b0, y0), P(tc + sg * a0, y0) - V(e * ch, 0, 0), P(tc + sg * a1, y1) - V(e * ch, 0, 0), P(tc + sg * b1, y1)]
            k.quad(mat, *q, unit(V(e, sg, 0)), [(v[1] + v[0], v[2] - y0) for v in q], **kw)
    for sg in (-1, 1):
        h, g = d / 2 - ch, d0 / 2 - ch
        q = [V(s - g, tc + sg * a0, y0), V(s + g, tc + sg * a0, y0), V(s + h, tc + sg * a1, y1), V(s - h, tc + sg * a1, y1)]
        k.quad(mat, *q, unit(V(0, sg * (y1 - y0), a0 - a1)), [(v[0], v[2] - y0) for v in q], kind=C_SIDE, top=y1, base=base)
    if cap:
        o, h = cap
        cap_plate(k, s, tc, a1 + o, y1, y1 + h, d + 2 * o * 0.7, ch, mat)
    else:
        k.poly(mat, _oct(s, tc, a1, d, ch, y1), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), kind=C_KAPPE)


def _oct(s, tc, a, d, ch, y):
    return [V(s + i * d / 2 - (i * ch if j else 0), tc + g * (a - (0 if j else ch)), y)
            for i, g, j in ((-1, -1, 0), (-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0))]


def cap_plate(k, s, tc, a, y0, y1, d, ch, mat="beton", seg=4):
    """Kopfplatte bzw. Fundamentstreifen mit gerundeten Ecken"""
    ring = []
    for i, g in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        c = V(s + i * (d / 2 - ch), tc + g * (a - ch), 0)
        for j in range(seg + 1):
            f = j / seg * math.pi / 2
            f = f if i * g > 0 else math.pi / 2 - f
            ring.append(c + V(i * math.sin(math.pi / 2 - f), g * math.sin(f), 0) * ch)
    n = len(ring)
    u = 0.0
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]
        l = float(np.linalg.norm(q - p))
        if l < 1e-6:
            continue
        m = unit(V(q[1] - p[1], -(q[0] - p[0]), 0))
        m = m if np.dot(m, (p + q) / 2 - V(s, tc, 0)) > 0 else -m
        k.quad(mat, p + V(0, 0, y0), q + V(0, 0, y0), q + V(0, 0, y1), p + V(0, 0, y1), m, [(u, 0), (u + l, 0), (u + l, y1 - y0), (u, y1 - y0)],
               kind=C_SIDE, top=y1, base=y0)
        u += l
    c = V(s, tc, 0)
    for y, m in ((y1, V(0, 0, 1)), (y0, V(0, 0, -1))):
        for i in range(n):
            p, q = ring[i], ring[(i + 1) % n]
            if np.linalg.norm(q - p) < 1e-6:
                continue
            t3 = (c + V(0, 0, y), p + V(0, 0, y), q + V(0, 0, y))
            k.tri(mat, t3, m, [(v[1], v[0]) for v in t3], kind=C_KAPPE if m[2] > 0 else C_SOFFIT, key=s)


# ------------------------------------------------------------------------------------------------ Wiederholteile
def bar_railing(L=2.0, H=1.2, gap=0.125, lean=0.0, foot=0.20):
    """Füllstabgeländer: Pfosten aus Flachstahl, Handlauf, Knieleiste oben und unten, senkrechte Stäbe.
    Lage wie im Waldschlößchen: Länge +s, x quer nach innen, Ursprung Außenkante Gesims auf Kappenhöhe."""
    r = Kit(1000.0)
    m = "gelaender"
    r.box(m, V(0, foot, H / 2), V(0, 0.035, 0), V(0.008, 0, 0), V(0, 0, H / 2), S_RAIL)
    r.box(m, V(0, foot, 0.01), V(0, 0.09, 0), V(0.06, 0, 0), V(0, 0, 0.01), S_RAIL)
    for e in (-1, 1):
        r.tube(m, [V(e * 0.04, foot + e * 0.06, 0.02), V(e * 0.04, foot + e * 0.06, 0.045)], 0.011, 6)
    for y, w, h in ((H - 0.16, 0.022, 0.006), (0.13, 0.022, 0.006)):
        r.box(m, V(L / 2, foot, y), V(L / 2, 0, 0), V(0, w, 0), V(0, 0, h), S_RAIL, caps=(False, False))
    n = int(round(L / gap))
    for i in range(1, n):
        x = L * i / n
        r.box(m, V(x, foot, (H - 0.03) / 2 + 0.05), V(0, 0, (H - 0.30) / 2), V(0.007, 0, 0), V(0, 0.007, 0), S_RAIL, caps=(False, False))
    r.tube("handlauf", [V(0, foot, H), V(L, foot, H)], 0.030, 10, caps=(False, False))
    r.tube("handlauf_fern", [V(0, foot, H), V(L, foot, H)], 0.032, 4, caps=(False, False))
    r.quad("gelaender_fern", V(0, foot, 0.13), V(L, foot, 0.13), V(L, foot, H - 0.16), V(0, foot, H - 0.16), V(0, -1, 0), [(0, 0), (L, 0), (L, 1), (0, 1)])
    return r


def guard_rail(L=2.0, half=0.33, H=0.75):
    """Doppelte Distanzschutzplanke: zwei Holme mit W-Profil, Abstandhalter, Sigmapfosten. Ursprung Mitte, unten"""
    r = Kit(1000.0)
    m = "planke"
    w = [(-0.155, 0.0), (-0.135, 0.018), (-0.10, 0.075), (-0.055, 0.082), (-0.02, 0.018), (0.02, 0.018), (0.055, 0.082), (0.10, 0.075), (0.135, 0.018), (0.155, 0.0)]
    for sg in (-1, 1):
        for back in (0, 1):
            secs = [[V(x, sg * (half - back * 0.004 + b), H - 0.155 + a) for a, b in w] for x in (0.0, L)]
            r.sweep(m, secs, S_RAIL, closed=False, u=[0.0, L], flip=(1 if back else -1) * sg)
        r.box(m, V(L / 2, sg * (half - 0.02), H - 0.155), V(0.18, 0, 0), V(0, 0.018, 0), V(0, 0, 0.012), S_RAIL)
    r.box(m, V(L / 2, 0, H - 0.17), V(0, half - 0.03, 0), V(0.035, 0, 0), V(0, 0, 0.06), S_RAIL)
    r.box(m, V(L / 2, 0, (H - 0.1) / 2), V(0, 0, (H - 0.1) / 2), V(0.05, 0, 0), V(0, 0.028, 0), S_RAIL)
    r.box(m, V(L / 2, 0, 0.012), V(0.12, 0, 0), V(0, 0.12, 0), V(0, 0, 0.012), S_RAIL)
    f = m + "_fern"
    r.profil(f, L, [(half, H - 0.31), (half, H), (half + 0.08, H - 0.055), (half + 0.08, H - 0.255), (half, H - 0.31)])
    r.profil(f, L, [(-half, H - 0.31), (-half - 0.08, H - 0.255), (-half - 0.08, H - 0.055), (-half, H), (-half, H - 0.31)])
    r.box(f, V(L / 2, 0, (H - 0.1) / 2), V(0, 0, (H - 0.1) / 2), V(0.05, 0, 0), V(0, 0.028, 0), S_RAIL, caps=(False, False))
    return r


def bend(k, fn):
    """Alle Ecken eines Kit verformen: fn(Punkte n x 3) -> Punkte n x 3. Normalen folgen der örtlichen Drehung"""
    if k.grob:                      # die Fernfassung ist auf der geraden Achse ausgedünnt: vorher teilen, wo die Krümmung es braucht
        s = np.concatenate([np.array(b["p"], float)[:, 0] for b in k.b.values() if len(b["p"])])
        abschnitte.schneide(k, abschnitte.marken(fn, s.min(), s.max()))
    for b in k.b.values():
        P, N = np.array(b["p"], float), np.array(b["n"], float)
        Q = fn(P)
        h = 0.01
        A = [(fn(P + np.eye(3)[i] * h) - Q) / h for i in range(3)]       # Spalten der Ableitung
        M = np.stack(A, 2)
        R = np.einsum("nij,nj->ni", np.linalg.inv(M).transpose(0, 2, 1), N)
        R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-9)
        b["p"], b["n"] = list(Q), list(R)


def bend_places(places, fn):
    """dasselbe für die Plätze der Wiederholteile"""
    out = []
    for sg, a, wa, ya, b, wb, yb in places:
        p, q = fn(np.array([[a, sg * wa, ya], [b, sg * wb, yb]]))
        out.append([sg] + [round(float(v), 4) for v in (p[0], sg * p[1], p[2], q[0], sg * q[1], q[2])])
    return out


def super_rail(L=2.0, H=0.90):
    """Schutzplanke mit Kastenholm (Super-Rail): Fahrbahn liegt auf der Seite +x (innen)"""
    r = Kit(1000.0)
    m = "planke"
    w = [(-0.155, 0.0), (-0.135, 0.018), (-0.10, 0.075), (-0.055, 0.082), (-0.02, 0.018), (0.02, 0.018), (0.055, 0.082), (0.10, 0.075), (0.135, 0.018), (0.155, 0.0)]
    for back in (0, 1):
        secs = [[V(x, 0.10 - back * 0.004 + b, H - 0.27 + a) for a, b in w] for x in (0.0, L)]
        r.sweep(m, secs, S_RAIL, closed=False, u=[0.0, L], flip=1 if back else -1)
    r.box(m, V(L / 2, 0.0, H - 0.05), V(L / 2, 0, 0), V(0, 0.09, 0), V(0, 0, 0.055), S_RAIL, caps=(False, False))
    r.box(m, V(L / 2, 0.03, H - 0.27), V(0.05, 0, 0), V(0, 0.07, 0), V(0, 0, 0.12), S_RAIL)
    r.box(m, V(L / 2, 0.0, (H - 0.1) / 2), V(0.03, 0, 0), V(0, 0.055, 0), V(0, 0, (H - 0.1) / 2), S_RAIL)
    r.box(m, V(L / 2, 0.0, 0.012), V(0.14, 0, 0), V(0, 0.16, 0), V(0, 0, 0.012), S_RAIL)
    for e in (-1, 1):
        q = [V(L / 2 + e * 0.035, -0.14, 0.024), V(L / 2 + e * 0.035, 0.14, 0.024), V(L / 2 + e * 0.035, 0.055, 0.28), V(L / 2 + e * 0.035, -0.055, 0.28)]
        r.plate(m, q, V(1, 0, 0), 0.008, S_RAIL)
        for g in (-1, 1):
            r.tube(m, [V(L / 2 + e * 0.10, g * 0.12, 0.024), V(L / 2 + e * 0.10, g * 0.12, 0.05)], 0.012, 6)
    f = m + "_mittel"
    w = [(0.10, H - 0.425), (0.175, H - 0.37), (0.182, H - 0.325), (0.118, H - 0.27), (0.182, H - 0.215), (0.175, H - 0.17), (0.10, H - 0.115)]
    r.profil(f, L, w)
    r.profil(f, L, [(a - 0.004, b) for a, b in w[::-1]])
    r.box(f, V(L / 2, 0.0, H - 0.05), V(L / 2, 0, 0), V(0, 0.09, 0), V(0, 0, 0.055), S_RAIL, caps=(False, False))
    r.box(f, V(L / 2, 0.03, H - 0.27), V(0, 0, 0.12), V(0.05, 0, 0), V(0, 0.07, 0), S_RAIL, caps=(False, False))
    r.box(f, V(L / 2, 0.0, (H - 0.1) / 2), V(0, 0, (H - 0.1) / 2), V(0.03, 0, 0), V(0, 0.055, 0), S_RAIL, caps=(False, False))
    r.quad(f, *[V(L / 2 + a * 0.14, b * 0.16, 0.024) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], V(0, 0, 1), kind=S_RAIL)
    for e in (-1, 1):
        q = [V(L / 2 + e * 0.035, -0.14, 0.024), V(L / 2 + e * 0.035, 0.14, 0.024), V(L / 2 + e * 0.035, 0.055, 0.28), V(L / 2 + e * 0.035, -0.055, 0.28)]
        r.quad(f, *q, V(e, 0, 0), kind=S_RAIL)
    f = m + "_fern"
    r.profil(f, L, [(0.10, H - 0.425), (-0.09, H - 0.105), (-0.09, H + 0.005), (0.09, H + 0.005), (0.09, H - 0.115), (0.17, H - 0.17), (0.17, H - 0.37), (0.10, H - 0.425)])
    r.box(f, V(L / 2, 0, (H - 0.1) / 2), V(0, 0, (H - 0.1) / 2), V(0.05, 0, 0), V(0, 0.055, 0), S_RAIL, caps=(False, False))
    return r


def glass_wall(L=2.0, H=2.0, foot=0.22, rail=1.05):
    """Durchsichtige Schutzwand: Pfosten aus Walzprofil, Scheibe mit Randprofilen, davor der rote Holm"""
    r = Kit(1000.0)
    m = "wandpfosten"
    r.sweep(m, [[V(0, foot, y) + V(a, b, 0) for a, b in ((-.05, -.05), (.05, -.05), (.05, -.042), (.004, -.042), (.004, .042), (.05, .042), (.05, .05), (-.05, .05), (-.05, .042), (-.004, .042), (-.004, -.042), (-.05, -.042))]
                for y in (0.0, H + 0.04)], S_RAIL, caps=(False, True))
    r.box(m, V(0, foot, 0.012), V(0.10, 0, 0), V(0, 0.13, 0), V(0, 0, 0.012), S_RAIL)
    for e in (-1, 1):
        for g in (-1, 1):
            r.tube(m, [V(e * 0.075, foot + g * 0.10, 0.024), V(e * 0.075, foot + g * 0.10, 0.055)], 0.012, 6)
    for y in (0.12, H):
        r.box(m, V(L / 2, foot, y), V(L / 2 - 0.05, 0, 0), V(0, 0.018, 0), V(0, 0, 0.022), S_RAIL, caps=(False, False))
    r.quad("glas", V(0.05, foot, 0.14), V(L - 0.05, foot, 0.14), V(L - 0.05, foot, H - 0.02), V(0.05, foot, H - 0.02), V(0, -1, 0), [(0.05, 0.14), (L - 0.05, 0.14), (L - 0.05, H - 0.02), (0.05, H - 0.02)])
    r.tube("holm", [V(0, foot + 0.13, rail), V(L, foot + 0.13, rail)], 0.035, 8, caps=(False, False))
    r.box(m, V(0, foot + 0.085, rail), V(0.012, 0, 0), V(0, 0.04, 0), V(0, 0, 0.03), S_RAIL)
    f = m + "_fern"
    r.box(f, V(0, foot, (H + 0.04) / 2), V(0, 0, (H + 0.04) / 2), V(0.05, 0, 0), V(0, 0.05, 0), S_RAIL, caps=(False, True))
    for y in (0.12, H):
        r.doppel(f, 0.05, L - 0.05, foot - 0.018, foot + 0.018, y - 0.022, y + 0.022)
    r.tube("holm_fern", [V(0, foot + 0.13, rail), V(L, foot + 0.13, rail)], 0.037, 4, caps=(False, False))
    return r


def places(L, a, b, W, Y, sides=(-1, 1)):
    """Feldanfänge beidseits: [Seite, s, |t|, y, s, |t|, y]; W(sg, s) Außenkante, Y(s) Fußhöhe"""
    out = []
    n = max(int(round((b - a) / L)), 1)
    for sg in sides:
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            out.append([sg] + [round(float(v), 4) for v in (p, sg * W(sg, p), Y(p), q, sg * W(sg, q), Y(q))])
    return out


def pole(k, s, t, y0, y1, r=0.09, mat="stange"):
    k.tube(mat, [V(s, t, y0), V(s, t, y1)], r, 12)


def mast_lamp(H=9.4, arm=0.35):
    """Mastleuchte: konischer Stahlmast mit Revisionsklappe, kurzer Ausleger nach +x, flacher LED-Kopf. Fußpunkt im Ursprung"""
    r = Kit(1000.0)
    n = 8
    for i in range(n):
        y0, y1 = H * i / n, H * (i + 1) / n
        r.tube("mast", [V(0, 0, y0), V(0, 0, y1)], 0.085 - 0.045 * (y0 + y1) / 2 / H, 12, caps=(False, i == n - 1))
    r.tube("mast", [V(0, 0, 0), V(0, 0, 0.55)], 0.095, 14, caps=(False, True))
    r.box("mast", V(0, 0, 0.012), V(0.17, 0, 0), V(0, 0.17, 0), V(0, 0, 0.012), S_RAIL)
    for a in (-1, 1):
        for b in (-1, 1):
            r.tube("mast", [V(a * 0.13, b * 0.13, 0.024), V(a * 0.13, b * 0.13, 0.06)], 0.014, 6)
    r.box("mast", V(0, -0.088, 0.95), V(0.045, 0, 0), V(0, 0.006, 0), V(0, 0, 0.18), S_RAIL)
    r.tube("mast", [V(0, 0, H - 0.05), V(0, arm, H + 0.02)], 0.032, 10)
    c = V(0, arm + 0.30, H + 0.04)
    r.box("leuchte", c, V(0.15, 0, 0), V(0, 0.36, 0), V(0, 0, 0.035), S_RAIL)
    r.box("leuchte", c + V(0, -0.18, 0.05), V(0.11, 0, 0), V(0, 0.16, 0), V(0, 0, 0.02), S_RAIL)
    q = [c + V(a * 0.12, b, -0.037) for a, b in ((-1, -0.10), (1, -0.10), (1, 0.32), (-1, 0.32))]
    r.quad("leuchte_licht", *q, V(0, 0, -1), [(0, 0), (1, 0), (1, 1), (0, 1)])
    return r
