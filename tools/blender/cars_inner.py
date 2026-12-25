"""Räder und Innenraum der Pkw-Modelle (siehe cars_parts.py)."""
from __future__ import annotations

import math

import numpy as np

import cars_skin as K
from cars_parts import lerp, rot
from cars_skin import LEATHER, PART, SEAT


# --------------------------------------------------------------------------------------------------
# Räder: Achse = lokale x-Achse, Außenseite = +x, Mittelpunkt im Ursprung
# --------------------------------------------------------------------------------------------------
def lathe(bag, node, mat, prof, n, kind=None, sharp=(), v=0.0, turn=None):
    """Drehkörper. prof = [(x, r)] von außen nach innen, sharp = Indizes mit harter Kante. Reifen zeigen damit nach außen,
    Felgenteile (turn = -1) zur Achse bzw. zum Betrachter."""
    if turn is None:
        turn = -1.0 if node == "Rim" else 1.0
    ph = np.linspace(0, 2 * math.pi, n + 1)
    c, s = np.cos(ph), np.sin(ph)
    prof = np.asarray(prof, float)
    cuts = [0] + sorted(sharp) + [len(prof) - 1]
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b <= a:
            continue
        q = prof[a:b + 1]
        t = np.gradient(q, axis=0) if len(q) > 1 else None
        nr = np.stack([t[:, 1], -t[:, 0]], 1) * turn
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
        P = np.stack([np.repeat(q[:, 0:1], n + 1, 1), q[:, 1:2] * c, q[:, 1:2] * s], -1)
        N = np.stack([np.repeat(nr[:, 0:1], n + 1, 1), nr[:, 1:2] * c, nr[:, 1:2] * s], -1)
        T1 = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:]], 2).reshape(-1, 3, 3)
        T2 = np.stack([P[:-1, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 3, 3)
        M1 = np.stack([N[:-1, :-1], N[1:, :-1], N[1:, 1:]], 2).reshape(-1, 3, 3)
        M2 = np.stack([N[:-1, :-1], N[1:, 1:], N[:-1, 1:]], 2).reshape(-1, 3, 3)
        T, M = np.concatenate([T1, T2]), np.concatenate([M1, M2])
        ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-11
        bag.add(node, "CarDetail", T[ok], M[ok], PART[mat] if kind is None else kind, v, False, "bl")


def spoke(bag, node, mat, ang, r0, r1, w0, w1, x0, x1, th, dang=0.0, bow=0.0, n=7, edge=0.35, side="Rim"):
    """Speiche als gewölbter Balken: Breite w0..w1, Vorderkante x0..x1, Dicke th, an den Kanten gefast."""
    rows = []
    for i in range(n + 1):
        t = i / n
        r = lerp(r0, r1, t)
        a = ang + dang * t
        w = lerp(w0, w1, t) * (1 + 0.55 * max(0, (t - 0.80) / 0.20) ** 2 + 0.45 * max(0, (0.18 - t) / 0.18) ** 2)
        x = lerp(x0, x1, t) - bow * 4 * t * (1 - t)
        e = np.array([0, math.cos(a), math.sin(a)])
        s = np.array([0, -math.sin(a), math.cos(a)])
        ax = np.array([1.0, 0, 0])
        h = w / 2
        c = e * r
        rows.append([c + s * -h * 0.92 + ax * (x - th), c - s * h + ax * (x - 0.006), c - s * h * (1 - edge) + ax * x, c + ax * (x - 0.0018),
                     c + s * h * (1 - edge) + ax * x, c + s * h + ax * (x - 0.006), c + s * h * 0.92 + ax * (x - th)])
    G = np.array(rows)
    for a, b in ((0, 2), (1, 3), (2, 5), (4, 6), (5, 7)):
        bag.grid(node, "CarDetail", G[:, a:b], PART[mat], mirror=False, out=G.mean((0, 1)) - [0.03, 0, 0])


def wheel(bag, s, style, hi=True, pre=""):
    """Reifen (Knoten Tire) und Felge mit Bremsscheibe (Knoten Rim)."""
    r, tw, rr = s.rw, s.tw, s.rim_r
    h = tw / 2
    n = 60 if hi else 16
    tire = []
    sw = r - rr
    # Flanke: Wulst, Bauch, Schulter
    side = [(h * 0.80, rr - 0.004), (h * 0.90, rr + 0.004), (h * 0.965, rr + 0.18 * sw), (h * 1.0, rr + 0.45 * sw), (h * 0.985, rr + 0.70 * sw),
            (h * 0.93, rr + 0.87 * sw), (h * 0.86, r - 0.004)]
    if hi:
        side.insert(3, (h * 0.985, rr + 0.27 * sw))
        side.insert(4, (h * 0.995, rr + 0.30 * sw))
        g = 0.007
        tread = [(h * 0.80, r), (h * 0.56, r + 0.0012), (h * 0.555, r - g), (h * 0.46, r - g), (h * 0.455, r + 0.0015), (h * 0.09, r + 0.002),
                 (h * 0.085, r - g), (-h * 0.085, r - g)]
        tread += [(-x, y) for x, y in tread[::-1]][2:]
        prof = side + tread + [(-x, y) for x, y in side[::-1]]
        k0 = len(side)
        sharp = [k0 + i for i in range(1, len(tread) - 1)]
        lathe(bag, "Tire", "Rubber", prof, n, sharp=sharp)
        # Schulterblöcke: kurze Querrillen
        m = 64
        for sg in (1, -1):
            T, M = [], []
            for i in range(m):
                a = 2 * math.pi * i / m
                da = 0.0035 / r
                q = []
                for x, y in ((h * 0.60, r + 0.0018), (h * 0.80, r + 0.0008), (h * 0.90, r - 0.012)):
                    for d in (-da, da):
                        q.append(np.array([sg * x, y * math.cos(a + d), y * math.sin(a + d)]))
                nn = np.array([0.15 * sg, math.cos(a), math.sin(a)])
                for t in ((0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)):
                    T.append([q[k] for k in t])
                    M.append([nn] * 3)
            bag.add("Tire", "CarDetail", np.array(T), np.array(M), PART["LampBlack"], 0.0, False, "bl")
    else:
        prof = [(h * 0.80, rr), (h, rr + 0.45 * sw), (h * 0.86, r - 0.004), (h * 0.6, r), (-h * 0.6, r), (-h * 0.86, r - 0.004), (-h, rr + 0.4 * sw), (-h * 0.8, rr)]
        lathe(bag, "Tire", "Rubber", prof, n)
    dark = style in ("five_dark", "aero")
    face = "RimDark" if style == "five_dark" else "Rim"
    xo = h * 0.80
    if not hi:
        lathe(bag, "Rim", face, [(xo + 0.004, rr + 0.002), (xo - 0.006, rr - 0.018)], n)
        # Felgenscheibe: abwechselnd Speiche und Öffnung
        k = {"multi": 10, "double": 5, "ystar": 5, "five": 5, "five_dark": 5, "aero": 5, "steel": 6}.get(style, 5)
        xc = h * 0.35
        T, M, Kd = [], [], []
        for i in range(k * 2):
            a0, a1 = 2 * math.pi * (i - 0.5) / (2 * k), 2 * math.pi * (i + 0.5) / (2 * k)
            f = lambda a, rad, x: (x, rad * math.cos(a), rad * math.sin(a))
            on = i % 2 == 0
            x1, x0 = (xo - 0.010, xc) if on else (xo - 0.06, xc - 0.03)
            for t in ((f(a0, rr - 0.018, x1), f(a1, rr - 0.018, x1), f(a1, 0.05, x0)), (f(a0, rr - 0.018, x1), f(a1, 0.05, x0), f(a0, 0.05, x0))):
                T.append(t)
                M.append([(1.0, 0, 0)] * 3)
                Kd.append([PART[face] if on else PART["LampBlack"]] * 3)
            T.append((f(a0, 0.05, x0), f(a1, 0.05, x0), (xc + 0.004, 0, 0)))
            M.append([(1.0, 0, 0)] * 3)
            Kd.append([PART[face]] * 3)
        bag.add("Rim", "CarDetail", np.array(T), np.array(M), np.array(Kd), 0.0, False, "bl")
        lathe(bag, "Rim", "LampBlack", [(-h * 0.6, rr - 0.02), (-h * 0.6, 0.001)], 10)
        return
    # Felgenhorn und Tiefbett
    lathe(bag, "Rim", face, [(xo + 0.002, rr + 0.004), (xo + 0.006, rr + 0.001), (xo + 0.005, rr - 0.007), (xo - 0.006, rr - 0.011), (xo - 0.020, rr - 0.016)], n)
    lathe(bag, "Rim", "RimDark" if dark else "Rim", [(xo - 0.020, rr - 0.016), (h * 0.35, rr - 0.026), (-h * 0.55, rr - 0.030), (-h * 0.80, rr - 0.012)], 48)
    lathe(bag, "Rim", "LampBlack", [(-h * 0.70, rr - 0.025), (-h * 0.70, 0.05)], 24)
    # Bremsscheibe mit Topf, dahinter Ankerblech
    rd = min(rr * 0.80, rr - 0.045)
    xd = -h * 0.10
    lathe(bag, "Rim", "BrakeDisc", [(xd - 0.022, rd - 0.001), (xd - 0.001, rd), (xd, rd - 0.002), (xd, 0.095), (xd + 0.001, 0.090)], 48, sharp=[1, 2, 3])
    lathe(bag, "Rim", "Satin", [(xd + 0.001, 0.090), (xd + 0.042, 0.082), (xd + 0.046, 0.076), (xd + 0.046, 0.03)], 32, sharp=[1, 2])
    xh = h * 0.40
    x1 = xo - 0.013
    r0, r1 = 0.052, rr - 0.012
    # Nabe mit Radschrauben
    lathe(bag, "Rim", face, [(xh - 0.035, 0.080), (xh - 0.004, 0.076), (xh + 0.002, 0.070), (xh - 0.002, 0.040), (xh + 0.006, 0.034)], 30)
    lathe(bag, "Rim", "BlackGloss", [(xh + 0.006, 0.034), (xh + 0.010, 0.031), (xh + 0.012, 0.018), (xh + 0.0125, 0.0005)], 24)
    for i in range(5):
        a = 2 * math.pi * (i + 0.5) / 5
        c = np.array([xh - 0.004, 0.056 * math.cos(a), 0.056 * math.sin(a)])
        ph = np.linspace(0, 2 * math.pi, 7)
        G = [[c + np.array([x, q * math.cos(p), q * math.sin(p)]) for p in ph] for x, q in ((0.0, 0.0088), (0.009, 0.0085), (0.0105, 0.0065), (0.0105, 0.0002))]
        bag.grid("Rim", "CarDetail", G, PART["Satin"], mirror=False, out=c - [0.02, 0, 0], flat=True)
    sp = lambda *a, **k: spoke(bag, "Rim", face, *a, **k)
    tau = 2 * math.pi
    if style == "multi":
        for i in range(10):
            sp(tau * i / 10, r0, r1, 0.034, 0.024, xh + 0.004, x1, 0.032, bow=0.004)
    elif style == "double":
        for i in range(5):
            for g in (-1, 1):
                sp(tau * i / 5 + g * 0.085, r0, r1, 0.027, 0.021, xh + 0.004, x1, 0.034, dang=g * 0.085, bow=0.003)
    elif style == "ystar":
        for i in range(5):
            a = tau * i / 5
            sp(a, r0, lerp(r0, r1, 0.50), 0.046, 0.034, xh + 0.004, lerp(xh, x1, 0.50), 0.034)
            for g in (-1, 1):
                sp(a + g * 0.03, lerp(r0, r1, 0.42), r1, 0.024, 0.020, lerp(xh, x1, 0.44), x1, 0.032, dang=g * 0.24)
    elif style in ("five", "five_dark"):
        for i in range(5):
            sp(tau * i / 5, r0, r1, 0.066, 0.046, xh + 0.004, x1, 0.036, bow=0.006, edge=0.30)
    elif style == "aero":
        for i in range(5):
            a = tau * i / 5
            sp(a, r0, r1, 0.060, 0.150, xh + 0.004, x1 + 0.002, 0.030, dang=0.16, edge=0.12)
    elif style == "steel":
        lathe(bag, "Rim", face, [(xh, 0.060), (xh + 0.022, 0.090), (xh + 0.030, 0.118)], 48, turn=1.0)
        for i in range(8):
            sp(tau * i / 8, 0.112, r1, 0.052, 0.070, xh + 0.028, x1 - 0.020, 0.012, edge=0.2)


def caliper(bag, s):
    """Bremssattel an der Karosserie (dreht sich nicht mit)."""
    rr, h = s.rim_r, s.tw / 2
    rd = min(rr * 0.80, rr - 0.045)
    for y0, sg in ((s.wb / 2, -1), (-s.wb / 2, 1)):
        G = []
        for i in range(7):
            a = math.radians(-32 + 64 * i / 6) + (math.pi if sg < 0 else 0)
            e = np.array([0, math.cos(a), math.sin(a)])
            c = np.array([s.track / 2, y0, s.rw])
            k = 1.0 if 0 < i < 6 else 0.8
            G.append([c + e * q + np.array([x, 0, 0]) for x, q in ((-h * 0.10 + 0.034 * k, rd - 0.052), (-h * 0.10 + 0.038 * k, rd - 0.012), (-h * 0.10 + 0.028 * k, rd + 0.013), (-0.045, rd + 0.013), (-0.055, rd - 0.05))])
        G = np.array(G)
        bag.grid("Body", "CarDetail", G, PART["Caliper"], out=G.mean((0, 1)))
        for q in (G[0], G[-1][::-1]):
            bag.poly("Body", "CarDetail", q, None, PART["Caliper"], space="bl")


# --------------------------------------------------------------------------------------------------
# Innenraum
# --------------------------------------------------------------------------------------------------
# Ausstattung je Fahrzeugklasse. no steht mal 8 im ganzzahligen Teil von UV.y, danach richtet car_detail.gdshader Leder oder Stoff,
# Zierleiste und Farbe; 0 bleibt die neutrale Fassung (Lkw). Alle Autos hatten zuvor dasselbe Cockpit.
#   dial    Instrumente: „haube“ unter einem Schirm, „frei“ als Bildschirm auf dem Brett, „band“ mit dem Mittelbildschirm unter einem Glas
#   cluster Zeichnung der Anzeige (CLUSTER), screen Mittelbildschirm (SCREEN), wheel Lenkradform (steering), one: Lehne und Kopfstütze aus einem Stück
#   shift   „hebel“ mit Manschette, „wippe“ kurzer Wählhebel, „dreh“ Drehregler
CABIN = {
    "grund": dict(no=0),
    "ober": dict(no=1, dial="band", cluster="breit", wheel="vier", shift="wippe"),
    "taxi": dict(no=2, wheel="vier"),
    "kombi": dict(no=3, cluster="breit", screen="hoch", wheel="rund", shift="wippe"),
    "suv_klein": dict(no=4, dial="frei", cluster="breit"),
    "suv_gross": dict(no=5, dial="band", cluster="breit", shift="wippe"),
    "kompakt": dict(no=6),
    "klein": dict(no=7, cluster="einzeln", screen="klein", wheel="rund", one=True),
    "elektro": dict(no=8, dial="frei", cluster="schmal", screen="gross", wheel="zwei", one=True, shift="dreh"),
    "nutz": dict(no=9, screen="radio", wheel="nutz"),
}
# Bauart und Größe (m) der Anzeigen, gleiche Zahlen in car_detail.gdshader
CLUSTER = {"rund": (0, 0.300, 0.084), "breit": (1, 0.290, 0.098), "schmal": (2, 0.240, 0.056), "einzeln": (3, 0.200, 0.092)}
SCREEN = {"quer": (0, 0.272, 0.138), "hoch": (1, 0.170, 0.240), "gross": (2, 0.340, 0.200), "radio": (3, 0.160, 0.085), "klein": (4, 0.210, 0.118),
          "tasten": (5, 0.130, 0.052), "leiste": (6, 0.200, 0.026)}      # Tastenfelder: Mittelkonsole und unter den Düsen
COLOURED = 1                                                     # Bauart von „Interior“ und „Satin“: Farbe bzw. Zierleiste der Ausstattung


def trim_level(b, node="Interior", m="CarDetail"):
    """Nummer der Ausstattung in alle Flächen des Innenraums schreiben (zuletzt, auch für den Dachhimmel aus cars_shade.py)"""
    no = CABIN[b.s.cabin]["no"]
    l = b.bag.d.get((node, m), [])
    l[:] = [(P, N, kd, np.asarray(v, float) + 8.0 * no) for P, N, kd, v in l]


def interior(b, node="Interior"):
    s, bag, hi = b.s, b.bag, b.hi
    cab = dict(dict(dial="haube", cluster="rund", screen="quer", wheel="sport", one=False, shift="hebel"), **CABIN[s.cabin])
    yf = s.yf
    zf = s.gc + 0.10
    z0 = lambda q: float(np.interp(q, s.cq, s.czb))
    qs = np.linspace(s.d_cowl + 0.015, (s.d_bulk if s.cargo else s.d_bl) - 0.015, 40 if hi else 12)
    IN, LT, LE = PART["Interior"], PART["InteriorLight"], PART["Leather"]
    # Türverkleidung und Fensterrahmen innen, Dachhimmel
    def pt(q, z, ins):
        p = s.side(np.array([[q, z]]))[0]
        return np.array([p[0] - ins, yf - q, z])

    rows = []
    for q in qs:
        zb, ze = z0(q), float(np.interp(q, s.cq, s.cze))
        xw = s.x_well - 0.03 if any(abs(q - dc) < s.Ra for dc in s.axles) else 9.0
        xb = float(np.interp(q, s.cq, s.cxb)) - 0.075
        rows.append([np.array([min(xb - 0.02, xw), yf - q, zf]), np.array([min(xb, xw), yf - q, lerp(zf, zb, 0.40)]), np.array([xb - 0.03, yf - q, lerp(zf, zb, 0.62)]),
                     np.array([xb - 0.005, yf - q, lerp(zf, zb, 0.72)]), np.array([xb + 0.02, yf - q, zb - 0.012])])
    G = np.array(rows)
    # quer: 0..0,5 Vordertür, 0,5..1 Fondtür
    qb = 0.5 * (s.sw[0][1] + s.sw[1][0]) if len(s.sw) > 1 else qs[-1]
    t = np.interp(qs, [qs[0], qb, max(qs[-1], qb + 0.01)], [0.0, 0.5, 1.0])[:, None] * np.ones(5)
    grid_uv(bag, node, G, PART["DoorTrim"], t, (G[..., 2] - zf) / np.maximum(G[:, -1:, 2] - zf, 0.05), out=[0, 0, 0.8])
    # Normalen zeigen nach innen
    flip_last(bag, node)
    # Säulen und Dachholme: schmale Streifen neben den Scheiben
    lh, lr = float(s.l_of_q(s.d_head)), float(s.l_of_q(min(s.d_rend, s.d_bulk if s.cargo else 99)))
    ls = np.linspace(lh - 0.03, lr + 0.02, 16 if hi else 5)
    R = []
    for l in ls:
        x = float(np.interp(l, s.cl, s.cxe))
        r = []
        for t in np.linspace(0, 1, 8 if hi else 4):
            p = s.cab(np.array([[x * t, l]]))[0]
            r.append(np.array([p[0] * 0.985, yf - p[1], p[2] - 0.030 - 0.01 * t]))
        q = float(s.q_of_l(l))
        e = s.side(np.array([[q, float(np.interp(q, s.cq, s.cze)) - 0.045]]))[0]
        r.append(np.array([e[0] - 0.016, yf - q, e[2]]))
        R.append(r)
    bag.grid(node, "CarDetail", R, LT, out=[0, 0, 5])            # sichtbar nur von unten; von oben schien er weiß durch die Frontscheibe
    for i, (a, bb) in enumerate(zip(s.sw[:-1], s.sw[1:])):          # Säulen
        qm = 0.5 * (a[1] + bb[0])
        w = 0.5 * (bb[0] - a[1]) + 0.012
        zz = np.linspace(z0(qm) - 0.02, float(np.interp(qm, s.cq, s.cze)) - 0.04, 5)
        bag.grid(node, "CarDetail", [[pt(qm + d, z, 0.030 if d else 0.045) for z in zz] for d in (-w, 0, w)], LT, out=[0.9, yf - qm, 1.1] if False else None)
        orient(bag, node, np.array([0.0, yf - qm, 1.0]))
    # Boden, bündig bis zur Verkleidung: Durch einen Spalt daneben leuchtet die Straße
    bag.grid(node, "CarDetail", [[(0, r[0][1], zf), tuple(r[0])] for r in rows], IN, out=[0, 0, -5])
    if hi:
        # Armlehnen und Zuziehgriffe der Türen, Lage passend zur Zeichnung der Verkleidung (car_detail.gdshader)
        doors = [(qs[0], qb, 0.50, 0.44)] + ([(qb, qs[-1], 0.40, 0.36)] if s.seat_rows >= 2 and len(s.sw) > 1 else [])
        for d0, d1, mid, lang in doors:
            def at(f, v):
                """Punkt auf der Verkleidung: f = Anteil der Türlänge, v = Anteil der Höhe; dazu die Drehung längs der Tür"""
                h = 0.5 * lang / max(d1 - d0, 0.3)
                p = [np.array([np.interp(d0 + (d1 - d0) * g, qs, G[:, k, 0]) for k in range(5)]) for g in (f - h, f, f + h)]
                z = zf + v * (float(np.interp(d0 + (d1 - d0) * f, qs, G[:, 4, 2])) - zf)
                hh = np.array([0.0, 0.40, 0.62, 0.72, 1.0])
                x = [float(np.interp(v, hh, q)) for q in p]
                return np.array([x[1], yf - lerp(d0, d1, f), z]), rot("z", math.degrees(math.atan2(x[2] - x[0], lang)))

            c, Rz = at(mid, 0.695)
            inner(b, node, "Leather", c + [-0.020, 0, 0], (0.078, lang, 0.058), R=Rz, r=0.5, n=(4, 12), mirror=True, face=(0, 1, LEATHER["wing"]))
            inner(b, node, "BlackGloss", c + Rz @ np.array([-0.024, 0.32 * lang, 0.0285]), (0.040, 0.13, 0.005), R=Rz, r=0.4, n=(2, 10), mirror=True)
            c, Rz = at(0.24, 0.836)
            inner(b, node, "Satin", c + [-0.012, 0, 0], (0.012, 0.115, 0.020), R=Rz, r=0.6, n=(2, 10), mirror=True)
    # Armaturenbrett
    y0 = yf - s.d_cowl
    xw = float(np.interp(s.d_cowl + 0.25, s.cq, s.cxb)) - 0.075
    zd = z0(s.d_cowl + 0.2) - 0.045
    # Schnitt von vorn (Scheibe) nach hinten unten; Bereiche: Polster oben, Zierleiste, Unterteil
    prof = [(-0.02 + s.ws_bow, 0.0), (-0.22, 0.018), (-0.38, 0.014), (-0.448, 0.000), (-0.470, -0.022), (-0.474, -0.040),
            (-0.469, -0.042), (-0.466, -0.082), (-0.473, -0.084), (-0.462, -0.13), (-0.43, -0.19), (-0.40, -0.30), (-0.30, -0.42)]
    # Bei kurzem Vorderwagen reichte das Brett bis unter den Lenkradkranz: so weit kürzen, dass 13 cm Platz bleiben
    dk = float(np.clip((s.d_seat - 0.42 - 0.135 - s.d_cowl) / 0.474, 0.6, 1.0))
    prof = [(y if i == 0 else y * dk, z) for i, (y, z) in enumerate(prof)]
    y1 = y0 + 0.474 * (1.0 - dk)                                  # Bezug für alles, was an der hinteren Kante sitzt
    if not hi:
        prof = prof[:3] + prof[4:5] + prof[9:]
    n = 14 if hi else 3
    G = []
    for i in range(n + 1):
        x = xw * i / n
        # Vorderkante folgt der Scheibenwölbung und bleibt hinter dem Schwarzrand, sonst sticht sie außen durch die Scheibe
        u = (x / xw) ** 2
        G.append([np.array([x, y0 + p[0] + (0.03 * u if j else -0.055 - (s.ws_bow + 0.01) * u), zd + p[1]]) for j, p in enumerate(prof)])
    G = np.array(G)
    ctr = [0, y0, zd - 0.25]
    if hi:
        # Abschluss vom Brett hinauf zur Scheibenwurzel, sonst sieht man unter der Haubenkante hindurch auf die Straße
        up = []
        for g in G[:, 0]:
            p = s.cab(np.array([[g[0], 0.004]]))[0]
            up.append([np.array([g[0], yf - p[1] - 0.012, p[2] - 0.012]), g + [0, 0, -0.004]])
        bag.grid(node, "CarDetail", up, PART["LampBlack"], out=[0, y0 + 1.0, zd])
        U = np.linspace(0, 1, n + 1)[:, None]
        grid_uv(bag, node, G[:, :6], LE, U * np.ones(6), np.ones((n + 1, 1)) * np.array([0.0, 0.42, 0.72, 0.86, 0.94, 1.0]), LEATHER["dash"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 5:7], PART["LampBlack"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 6:8], PART["Satin"], COLOURED + 0.5, out=ctr)          # Zierleiste
        bag.grid(node, "CarDetail", G[:, 7:9], PART["LampBlack"], out=ctr)
        bag.grid(node, "CarDetail", G[:, 8:], IN, COLOURED + 0.5, out=ctr)
        xs = min(0.385, xw * 0.5)
        dash_screens(b, node, cab, xs, y1, zd)
        # Luftdüsen; in der Mitte nur, wo kein Bildschirm davor steht
        mid = {"hoch": (-0.165, 0.165), "gross": ()}.get(cab["screen"], (-0.075, 0.075))
        for vx in mid + (-(xw - 0.10), xw - 0.10):
            yv = y1 - 0.470 + 0.03 * (vx / xw) ** 2
            panel(bag, node, PART["LampBlack"], np.array([vx, yv - 0.004, zd - 0.062]), rot("x", 0), 0.125, 0.036)
            for dz in (-0.009, 0.0, 0.009):
                inner(b, node, "BlackGloss" if dz else "Satin", (vx, yv - 0.004, zd - 0.062 + dz), (0.118, 0.010, 0.0032), r=0.8, n=(2, 6))
    else:
        bag.grid(node, "CarDetail", G, IN, out=ctr)
    # Mittelkonsole mit Wählhebel und Armlehne
    inner(b, node, "Interior", (0, y1 - 0.86, zf + 0.15), (0.24, 0.95, 0.30), r=0.3, n=(4, 12) if hi else (2, 6), face=(0, 1, COLOURED))
    if hi:
        inner(b, node, "BlackGloss", (0, y1 - 0.70, zf + 0.300), (0.17, 0.42, 0.012), r=0.3, n=(2, 12))
        inner(b, node, "Leather", (0, y1 - 1.15, zf + 0.335), (0.20, 0.34, 0.075), r=0.45, n=(4, 14), face=(0, 1, LEATHER["wing"]))
        console_top(b, node, cab["shift"], y1, zf + 0.306)
        if cab["screen"] not in ("hoch", "gross"):                # Tastenleiste für Lüftung und Warnblinker
            form, w, h = SCREEN["leiste"]
            inner(b, node, "BlackGloss", (0, y1 - 0.470, zd - 0.106), (w + 0.012, 0.014, h + 0.010), r=0.3, n=(2, 12))
            panel(bag, node, PART["Display"], np.array([0, y1 - 0.4778, zd - 0.106]), rot("x", 0), w, h, uv=True, style=form)
    # Lenkrad: Kranz mit Leder, Speichen mit Zierblenden, Prallkopf, dahinter Lenksäule mit Hebeln
    van = cab["wheel"] == "nutz"
    # Transporter: hohe Sitzposition vor hohem Brett. Das Lenkrad steht tiefer, sonst verdeckt der Prallkopf die Instrumente
    c = np.array([-min(0.385, xw * 0.5) if hi else -0.37, yf - (s.d_seat - 0.42), zd - (0.07 if van else 0.02 - 0.3 * s.seat_lift)])
    steering(b, node, c, rot("x", 54 if van else 66), 0.194 if van else 0.180, cab["wheel"])
    # Sitze
    zs = zf + 0.20 + s.seat_lift
    xs = min(0.385, xw * 0.5)
    for sx in (-xs, xs):
        seat(b, node, sx, yf - s.d_seat, zs, 0.50, 0.60, 21, (0.0,), one=cab["one"])
    if s.seat_rows >= 2:
        seat(b, node, 0.0, yf - s.d_rseat, zs, min(1.34, 2 * xw - 0.10), 0.57, 25, (-0.38, 0.38), True)
    if hi:                                                       # Sicherheitsgurt von der Säule zum Sitz
        q = s.d_seat + 0.30
        a = pt(q, float(np.interp(q, s.cq, s.cze)) - 0.13, 0.055)
        e = np.array([xs + 0.235, yf - s.d_seat - 0.20, zs + 0.06])
        w = np.array([0, 0.023, 0.006])
        bag.poly(node, "CarDetail", [a - w, a + w, e + w, e - w], np.cross(e - a, w) * np.sign(-np.cross(e - a, w)[0]), PART["LampBlack"], space="bl")
    # Innenspiegel mit Halter an der Scheibe
    if hi:
        p = s.cab(np.array([[0.0, lh - 0.12]]))[0]
        q = np.array([0, yf - p[1] - 0.06, p[2] - 0.075])
        inner(b, node, "Interior", q, (0.23, 0.030, 0.065), r=0.5, n=(5, 16))
        panel(bag, node, PART["Mirror"], q + [0, -0.0185, 0], rot("x", -4), 0.196, 0.044)
        inner(b, node, "Interior", q + [0, 0.028, 0.028], (0.022, 0.060, 0.022), R=rot("x", 35), r=0.6, n=(2, 8))
    # hintere Ablage / Laderaum / Trennwand
    if s.cargo:
        q = s.d_bulk - 0.02
        x = float(np.interp(q, s.cq, s.cxb)) - 0.05
        l = float(s.l_of_q(q))
        top = [s.cab(np.array([[t * x * 0.93, l]]))[0] for t in (0, 0.5, 0.8, 1.0)]
        bag.poly(node, "CarDetail", [(0, yf - q, zf), (x, yf - q, zf), (x, yf - q, z0(q))] + [(p[0], yf - q, p[2] - 0.03) for p in top[::-1]], (0, 1, 0), LT, space="bl")
    else:
        d0 = s.d_rseat + (0.44 if s.seat_rows >= 2 else 0.2)
        d1 = s.d_bl - 0.02
        x0, x1 = float(np.interp(d0, s.cq, s.cxb)) - 0.06, float(np.interp(d1, s.cq, s.cxb)) - 0.06
        za, zb = z0(d0) - 0.03, z0(d1) - 0.03
        bag.poly(node, "CarDetail", [(0, yf - d0, za), (x0, yf - d0, za), (x1, yf - d1, zb), (0, yf - d1, zb)], (0, 0, 1), IN, space="bl")
        bag.poly(node, "CarDetail", [(0, yf - d0, zf), (x0, yf - d0, zf), (x0, yf - d0, za), (0, yf - d0, za)], (0, 1, 0), IN, space="bl")
    # Stirnwand
    q = s.d_cowl + 0.02
    x = float(np.interp(q, s.cq, s.cxb)) - 0.03
    zt = min(z0(q) - 0.01, zd - 0.03)                            # bleibt unter dem Brett
    bag.poly(node, "CarDetail", [(0, yf - q, zf), (x, yf - q, zf), (x, yf - q, zt), (0, yf - q, zt)], (0, -1, 0), IN, space="bl")


def console_top(b, node, shift, y0, z):
    """Oberseite der Mittelkonsole: Becherhalter, Wählhebel, Startknopf und Tastenfeld. z = Höhe der Blende"""
    for sx in (-0.040, 0.040):
        inner(b, node, "Satin", (sx, y0 - 0.548, z), (0.078, 0.078, 0.005), r=0.95, n=(2, 16))
        inner(b, node, "LampBlack", (sx, y0 - 0.548, z + 0.0012), (0.070, 0.070, 0.005), r=0.95, n=(2, 16))
    c = np.array([-0.018, y0 - 0.690, z])
    if shift == "hebel":
        inner(b, node, "Satin", c, (0.090, 0.112, 0.008), r=0.5, n=(2, 14))
        inner(b, node, "Leather", c + [0, 0, 0.024], (0.078, 0.098, 0.046), r=0.6, n=(4, 14), taper=(0.36, 0.34), face=(0, 1, LEATHER["plain"]))
        inner(b, node, "Satin", c + [0, -0.004, 0.056], (0.011, 0.011, 0.040), r=0.9, n=(2, 8))
        inner(b, node, "Leather", c + [0, -0.008, 0.088], (0.042, 0.050, 0.046), R=rot("x", -10), r=0.75, n=(6, 12), face=(0, 1, LEATHER["plain"]))
        inner(b, node, "Satin", c + [0, -0.008, 0.110], (0.024, 0.030, 0.006), R=rot("x", -10), r=0.9, n=(2, 10))
    elif shift == "wippe":
        inner(b, node, "Satin", c, (0.062, 0.100, 0.010), r=0.5, n=(2, 14))
        inner(b, node, "LampBlack", c + [0, 0, 0.003], (0.050, 0.086, 0.008), r=0.5, n=(2, 14))
        inner(b, node, "BlackGloss", c + [0, -0.004, 0.022], (0.036, 0.050, 0.038), R=rot("x", -16), r=0.5, n=(4, 12), taper=(0.92, 0.80))
        inner(b, node, "Satin", c + [0, -0.013, 0.040], (0.028, 0.012, 0.004), R=rot("x", -16), r=0.5, n=(2, 8))
    else:
        inner(b, node, "Satin", c + [0.018, 0, 0.010], (0.066, 0.066, 0.024), r=0.95, n=(3, 20))
        inner(b, node, "BlackGloss", c + [0.018, 0, 0.0215], (0.054, 0.054, 0.005), r=0.95, n=(2, 20))
    if shift != "dreh":                                           # Startknopf
        inner(b, node, "Satin", (0.054, y0 - 0.660, z), (0.032, 0.032, 0.008), r=0.95, n=(2, 14))
        inner(b, node, "BlackGloss", (0.054, y0 - 0.660, z + 0.002), (0.026, 0.026, 0.008), r=0.95, n=(2, 14))
    form, w, h = SCREEN["tasten"]
    panel(b.bag, node, PART["Display"], np.array([0, y0 - 0.822, z + 0.0008]), rot("x", -90), w, h, uv=True, style=form)


def dash_screens(b, node, cab, xs, y0, zd):
    """Kombiinstrument vor dem Fahrer und Bildschirm in der Mitte. xs = Abstand des Fahrerplatzes zur Mitte, y0 = Bezug 47 cm vor der
    hinteren Kante, zd = Oberkante des Bretts.
    Die Anzeige steht auf dem Brett und nicht mehr halb unter der Haube: Von außen und vom Beifahrersitz war sie dort verdeckt."""
    bag = b.bag
    tl = rot("x", -12)                                            # Blick der Anzeigen leicht nach oben zum Fahrer
    form, cw, ch = CLUSTER[cab["cluster"]]
    sform, sw, sh = SCREEN[cab["screen"]]

    def at(c, x, z, y=0.0):
        return np.asarray(c, float) + tl @ np.array([x, -y, z])

    if cab["dial"] == "haube":
        brow(b, node, np.array([-xs, y0, zd]), cw + 0.115, ch + 0.036)
        c = np.array([-xs, y0 - 0.450, zd + 0.007 + ch / 2])
        panel(bag, node, PART["BlackGloss"], c, tl, cw + 0.020, ch + 0.010)
        panel(bag, node, PART["Cluster"], at(c, 0, 0, 0.0015), tl, cw, ch, uv=True, style=form)
    elif cab["dial"] == "frei":
        c = np.array([-xs, y0 - 0.440, zd + 0.022 + ch / 2])
        inner(b, node, "BlackGloss", c, (cw + 0.020, 0.014, ch + 0.020), R=tl, r=0.18, n=(4, 14))
        inner(b, node, "LampBlack", c + [0, 0.018, -ch / 2 - 0.006], (0.12, 0.05, 0.030), r=0.4, n=(2, 10))
        panel(bag, node, PART["Cluster"], at(c, 0, 0, 0.0078), tl, cw, ch, uv=True, style=form)
    # Mittelbildschirm: Höhe der Mitte über dem Brett, Lage nach hinten vor der Kante des Bretts
    dz, dy = {"quer": (0.052, -0.452), "hoch": (-0.004, -0.490), "gross": (0.034, -0.494), "radio": (0.030, -0.456), "klein": (0.066, -0.448)}[cab["screen"]]
    c = np.array([0.0, y0 + dy, zd + dz])
    if cab["dial"] == "band":
        # ein Glas über beide Anzeigen
        x0, x1 = -xs - cw / 2 - 0.012, sw / 2 + 0.012
        c = np.array([0.0, y0 - 0.446, zd + 0.068])
        inner(b, node, "BlackGloss", c + [(x0 + x1) / 2, 0, 0], (x1 - x0, 0.016, 0.158), R=tl, r=0.16, n=(4, 16))
        inner(b, node, "Satin", at(c, (x0 + x1) / 2, -0.081, -0.002), (x1 - x0 - 0.03, 0.012, 0.004), R=tl, r=0.5, n=(2, 8))
        panel(bag, node, PART["Cluster"], at(c, -xs, 0, 0.0088), tl, cw, ch, uv=True, style=form)
    else:
        inner(b, node, "BlackGloss", c, (sw + 0.018, 0.016, sh + 0.018), R=tl, r=0.16, n=(4, 12))
    panel(bag, node, PART["Display"], at(c, 0, 0, 0.0088), tl, sw, sh, uv=True, style=sform)


def brow(b, node, c, w, h):
    """Schirm über den Instrumenten: Bogen, der vorn flach aus dem Brett wächst und die Anzeige hinten 3 cm überragt"""
    bag, m = b.bag, 18
    a = np.linspace(0, math.pi, m + 1)
    e = 2 / 3.4                                                   # Bogen mit flachem Scheitel und gerundeten Ecken
    X = -np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * w / 2
    Z = np.abs(np.sin(a)) ** e * h
    ring = lambda y, kx, kz, z=0.0: np.stack([c[0] + X * kx, np.full(m + 1, c[1] + y), c[2] + 0.003 + z + Z * kz], 1)
    top = np.array([ring(*q) for q in ((-0.19, 0.84, 0.02), (-0.25, 0.90, 0.50), (-0.32, 0.96, 0.84), (-0.40, 0.99, 0.98), (-0.470, 1.0, 1.0), (-0.4785, 0.992, 0.985), (-0.482, 0.975, 0.96))])
    t = np.linspace(0, 1, len(top))[:, None] * np.ones(m + 1)
    grid_uv(bag, node, top, PART["Leather"], np.ones((len(top), 1)) * (a / math.pi), t, LEATHER["plain"], mirror=False, out=c + [0, -0.35, -0.05])
    low = np.array([ring(*q) for q in ((-0.482, 0.975, 0.96), (-0.474, 0.958, 0.94), (-0.436, 0.945, 0.925))])
    bag.grid(node, "CarDetail", low, PART["LampBlack"], mirror=False, out=c + [0, -0.46, 0.5 * h])
    flip_last(bag, node, k=1)                                     # Unterseite: zur Anzeige hin
    back = [ring(-0.4365, 0.95, 0.93), ring(-0.4365, 0.95, 0.0)]    # Rückwand, sonst sieht man neben der Anzeige durch die Frontscheibe
    bag.grid(node, "CarDetail", back, PART["LampBlack"], mirror=False, out=c + [0, 1.0, 0.5 * h])
    inner(b, node, "LampBlack", c + [0, -0.459, -0.003], (0.95 * w, 0.040, 0.012), r=0.3, n=(2, 10))


def steering(b, node, c, Rm, r=0.180, style="sport"):
    """Lenkrad mit Mitte c. Rm: lokal z zum Fahrer, y nach oben, der Kranz ist oben nach vorn geneigt; r = Halbmesser des Kranzes.
    style: „sport“ unten abgeflacht mit Doppelspeiche, „rund“ schlank mit drei Speichen, „vier“ Speichen, „zwei“ Speichen und oben wie unten
    flach (Elektroauto), „nutz“ groß, vier Speichen, ohne Zierteile"""
    bag, hi, LE = b.bag, b.hi, PART["Leather"]
    m, k = (36, 10) if hi else (10, 4)
    th0 = {"rund": 0.0136, "zwei": 0.0158, "nutz": 0.0155}.get(style, 0.0150)
    G, UV = [], []
    for i in range(m + 1):
        a = 2 * math.pi * i / m
        e = np.array([math.cos(a), math.sin(a), 0])
        # Daumenmulden: Der Kranz ist oben an den Speichen dicker
        th = th0 + (0.0022 * math.exp(-((math.sin(a) - 0.30) / 0.16) ** 2) if hi and style not in ("rund", "nutz") else 0.0)
        o = e * r
        if hi and style == "sport":
            o[1] = max(o[1], -r + 0.012)
        elif hi and style == "zwei":
            o = np.array([math.copysign(abs(e[0]) ** 0.74, e[0]) * r, math.copysign(abs(e[1]) ** 0.74, e[1]) * (r - 0.020), 0])
        G.append([c + Rm @ (o + e * th * math.cos(p) + np.array([0, 0, th * 1.12 * math.sin(p)])) for p in 2 * math.pi * np.arange(k + 1) / k])
        UV.append([(i / m, j / k) for j in range(k + 1)])
    UV = np.array(UV)
    if not hi:
        bag.grid(node, "CarDetail", G, LE, mirror=False)
        return
    grid_uv(bag, node, np.array(G), LE, UV[..., 0], UV[..., 1], LEATHER["wheel"], mirror=False, ring_c=c + Rm @ np.zeros(3))
    P = lambda x, y, z: c + Rm @ np.array([x, y, z])
    # Prallkopf: rund, quer oder als Trapez
    hub = {"rund": (0.128, 0.122, 0.80), "vier": (0.176, 0.124, 0.50), "zwei": (0.150, 0.082, 0.45), "nutz": (0.186, 0.140, 0.40)}.get(style, (0.150, 0.112, 0.55))
    inner(b, node, "Interior", P(0, 0.004, -0.010), (hub[0], hub[1], 0.050), R=Rm, r=hub[2], n=(5, 16), crown=0.005)
    inner(b, node, "LampBlack", P(0, 0.004, -0.020), (hub[0] + 0.010, hub[1] + 0.010, 0.034), R=Rm, r=hub[2], n=(3, 16))
    broad = {"zwei": 0.056, "rund": 0.036}.get(style, 0.044)
    for sx in (-1, 1):
        inner(b, node, "Interior", P(sx * (r - 0.058), 0.006, -0.010), (2 * r - 0.250, broad, 0.020), R=Rm, r=0.45, n=(3, 10))
        inner(b, node, "BlackGloss", P(sx * max(0.108, hub[0] / 2 + 0.031), 0.006, 0.0015), (0.050, broad - 0.012, 0.006), R=Rm, r=0.45, n=(2, 10))
        if style != "nutz":
            inner(b, node, "Satin", P(sx * (r - 0.037), 0.006, 0.0010), (0.012, broad - 0.008, 0.006), R=Rm, r=0.5, n=(2, 8))
        if style == "sport":
            inner(b, node, "Satin", P(sx * 0.018, -r + 0.075, -0.008), (0.010, 2 * r - 0.255, 0.012), R=Rm @ rot("z", -sx * 6), r=0.5, n=(2, 8))
        elif style in ("vier", "nutz"):
            t = 36
            q = 0.5 * (r + 0.052)
            inner(b, node, "Interior", P(sx * q * math.sin(math.radians(t)), -q * math.cos(math.radians(t)), -0.010), (0.034, r - 0.048, 0.017), R=Rm @ rot("z", sx * t), r=0.45, n=(3, 10))
        inner(b, node, "LampBlack", P(sx * 0.095, 0.030, -0.062), (0.130, 0.014, 0.012), R=Rm @ rot("z", sx * 14), r=0.6, n=(2, 8))
    if style == "rund":
        inner(b, node, "Interior", P(0, -0.5 * (r + 0.050), -0.010), (0.046, r - 0.045, 0.018), R=Rm, r=0.45, n=(3, 10))
        inner(b, node, "Satin", P(0, -0.5 * (r + 0.050), 0.0005), (0.026, r - 0.085, 0.005), R=Rm, r=0.5, n=(2, 8))
    inner(b, node, "Interior", P(0, 0.010, -0.110), (0.095, 0.085, 0.170), R=Rm, r=0.4, n=(4, 10))


def seat(b, node, x, y, zs, w, bh, tilt, heads, bench=False, one=False):
    """Sitz: x, y = Mitte, zs = Unterkante des Polsters, w = Breite, bh = Höhe der Lehne, heads = Querlage der Kopfstützen,
    one = Kopfstütze ohne Spalt auf der Lehne"""
    hi = b.hi
    nq = (7, 16) if hi else (2, 6)
    bk, cu = ("bench_back", "bench_cushion") if bench else ("back", "cushion")
    inner(b, node, "InteriorSeat", (x, y + 0.02, zs + 0.01), (w, 0.54, 0.17), R=rot("x", 5), r=0.42, n=nq, crown=0.012 if hi else 0.0, face=(0, 1, SEAT[cu]))
    rx = rot("x", tilt)
    base = np.array([x, y - 0.24, zs + 0.03])
    inner(b, node, "InteriorSeat", base + rx @ np.array([0, 0, bh / 2]), (w * 0.98, 0.15, bh), R=rx, r=0.40, n=nq, taper=(0.84, 0.8), face=(0, 2, SEAT[bk]))
    if hi and not bench:                                          # Seitenwangen aus Kunstleder
        for sx in (-1, 1):
            inner(b, node, "Leather", base + rx @ np.array([sx * w * 0.41, 0.055, bh * 0.44]), (0.10, 0.13, bh * 0.74), R=rx, r=0.6, n=(8, 12), ends=(0.13, 0.9), face=(1, 2, LEATHER["wing"]))
            inner(b, node, "Leather", (x + sx * w * 0.43, y + 0.03, zs + 0.055), (0.10, 0.46, 0.13), R=rot("x", 5), r=0.6, n=(4, 12), face=(2, 1, LEATHER["wing"]))
    for hx in heads:
        if one:
            inner(b, node, "InteriorSeat", base + rx @ np.array([hx, -0.004, bh + 0.070]), (0.320, 0.112, 0.24), R=rx, r=0.55, n=nq, taper=(0.74, 0.78), face=(0, 2, SEAT["head"]))
            continue
        inner(b, node, "InteriorSeat", base + rx @ np.array([hx, -0.005, bh + 0.105]), (0.255, 0.095, 0.17), R=rx, r=0.55, n=nq, taper=(0.88, 0.8), face=(0, 2, SEAT["head"]))
        if hi:
            for sx in (-0.06, 0.06):
                inner(b, node, "Satin", base + rx @ np.array([hx + sx, 0, bh + 0.02]), (0.012, 0.012, 0.12), R=rx, r=0.9, n=(2, 8))


def inner(b, node, mat, c, size, **k):
    """Weicher Quader im Knoten des Innenraums, Kanten mit festem Halbmesser"""
    k.setdefault("ends", True)
    b.rbox(mat, np.asarray(c, float), size, node=node, **k)


def panel(bag, node, kind, c, R, w, h, uv=False, style=0):
    """Ebenes Feld (Anzeige, Spiegel), zum Fahrer gerichtet (−y); R dreht um die Mitte. uv = Lage im Feld mitgeben, style = Bauart"""
    q = np.array([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]) @ np.asarray(R).T + np.asarray(c, float)
    T = np.array([(q[0], q[1], q[2]), (q[0], q[2], q[3])])
    n = np.asarray(R) @ np.array([0, -1.0, 0])
    u, v = (np.array([(0, 1, 1), (0, 1, 0)], float), np.array([(0, 0, 1), (0, 1, 1)], float)) if uv else (0.0, 0.0)
    bag.add(node, "CarDetail", T, np.broadcast_to(n, T.shape), kind + (0.02 + 0.45 * u if uv else 0.0), style + 0.02 + 0.96 * v if uv else 0.0, False, "bl")


def grid_uv(bag, node, G, kind, U, V, style=0, mirror=True, out=None, ring_c=None):
    """Punktraster mit weichen Normalen und Lage im Bauteil (U, V je Punkt in 0..1), siehe SEAT und LEATHER in cars_skin.py"""
    n0 = len(bag.d.get((node, "CarDetail"), []))
    k = kind + 0.02 + 0.45 * np.clip(U, 0, 1)
    w = style + 0.02 + 0.96 * np.clip(V, 0, 1)
    G = np.asarray(G, float)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
    if ring_c is not None:                                       # geschlossener Ring: Ableitung über die Naht hinweg
        du[0] = du[-1] = G[1] - G[-2]
        dv[:, 0] = dv[:, -1] = G[:, 1] - G[:, -2]
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    ref = G[:, :-1].mean(1, keepdims=True) if ring_c is not None else np.asarray(out, float)
    if np.sum(N * (G - ref), axis=2).mean() < 0:
        N = -N
    T, M, K_, W = [], [], [], []
    a, b_, c, d = (slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None)), (slice(None, -1), slice(1, None))
    for q in ((a, b_, c), (a, c, d)):
        T.append(np.stack([G[i].reshape(-1, 3) for i in q], 1))
        M.append(np.stack([N[i].reshape(-1, 3) for i in q], 1))
        K_.append(np.stack([k[i].reshape(-1) for i in q], 1))
        W.append(np.stack([w[i].reshape(-1) for i in q], 1))
    T, M, K_, W = [np.concatenate(q) for q in (T, M, K_, W)]
    ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10
    bag.add(node, "CarDetail", T[ok], M[ok], K_[ok], W[ok], mirror, "bl")
    assert len(bag.d[(node, "CarDetail")]) > n0


def flip_last(bag, node, m="CarDetail", k=2):
    """Zuletzt eingefügte Fläche (samt Spiegelbild) umdrehen: Innenseiten"""
    l = bag.d[(node, m)]
    for i in range(1, k + 1):
        P, N, kd, v = l[-i]
        l[-i] = (P[:, ::-1], -N[:, ::-1], kd[:, ::-1], v[:, ::-1])


def orient(bag, node, c, m="CarDetail", k=2):
    l = bag.d[(node, m)]
    for i in range(1, k + 1):
        P, N, kd, v = l[-i]
        if np.sum(N * (c - P)) < 0:
            l[-i] = (P[:, ::-1], -N[:, ::-1], kd[:, ::-1], v[:, ::-1])
