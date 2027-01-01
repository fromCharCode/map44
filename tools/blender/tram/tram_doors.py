"""Fahrgasttüren der Straßenbahnen: Öffnung mit Rahmen, zwei Türflügel als eigene Teile, Trittkante, Taster und Leuchten.

Die Bahnen haben Außenschwenkschiebetüren nur rechts. Geschlossen liegt der Flügel bündig in der Außenhaut, zum Öffnen
fährt er erst OUT nach außen und dann SLIDE zur Seite (gleicher Ablauf wie beim Bus, tram_doors.gd bewegt die Knoten).

Alle Teile stehen in den Koordinaten ihres Wagenabschnitts, der Ursprung der Türknoten ist also der des Abschnitts. So
rechnet der Scheibenshader den scheinbaren Innenraum im Flügel mit denselben Maßen wie in den Fenstern daneben.
Der Baukasten G ist build_tram2.py (side_map, hw_at, rrect, decal, x2y, MB, TYPE). u = längs (nach vorn), v = Höhe.
"""
import math

import tram_details as T

OUT = 0.09              # Weg nach außen: Flügeldicke plus Luft zur Außenhaut
SLIDE = 0.66            # Weg zur Seite, lässt rund 1,30 m lichte Weite
FRAME = 0.045           # sichtbarer Rahmen um die Flügel
LEDGE = 0.040           # Anschlag mit Dichtung hinter dem Flügel
DEEP = 0.034            # Flügeldicke
PLATE = 0.060           # Tiefe des Blechs an der Trittkante
INNER = 0.070           # Abstand der Innenwand von der Außenhaut
HEAD = 0.20             # Türantrieb über der lichten Öffnung

LOOK = {
    # Felder je Flügel: (unten, oben, Fenster (Mitte Höhe, Breite, Höhe, Radius) oder None); None = Flügelkante
    "d12dd": dict(r=0.06, leaf="paint", rim="band", floor=0.312, fields=[(None, None, (1.52, 0.50, 1.70, 0.249))],
                  knobs=[(1.12, 0)], strips=False),
    "dxdd": dict(r=0.10, leaf="black", rim="black", floor=0.285,
                 fields=[(None, 0.62, (0.52, 0.52, 0.07, 0.015)), (0.62, 1.21, (0.88, 0.52, 0.46, 0.04)),
                         (1.21, None, (1.77, 0.52, 0.96, 0.05))],
                 knobs=[(1.215, 0), (1.085, 1)], strips=True),
}
# Leuchtenart in UV.x (tram_door.gdshader): je Art vier Einheiten, die Mitte liegt bei 4 * Art + 2
BUTTON, WHEELCHAIR, WARN, STEP = 0, 1, 2, 3


def doubles(G, xm0=-1e9, xm1=1e9):
    """Doppeltüren im Bereich [xm0, xm1] als (laufende Nummer, x0, x1, z0, z1)."""
    ds = [d for d in G.S["doors"] if d[4] == "double"]
    return [(i + 1,) + d[:4] for i, d in enumerate(ds) if d[0] >= xm0 - 0.01 and d[1] <= xm1 + 0.01]


def hole(G, d):
    """Ausschnitt in der Außenhaut: etwas kleiner als der Rahmen, damit dessen runde Ecken die eckige Öffnung decken."""
    _, x0, x1, z0, z1 = d
    ins = 0.022 if LOOK[G.TYPE]["r"] < 0.08 else 0.034
    return x0 + ins, x1 - ins, z0, z1 - ins


def clear(G, d):
    """Lichte Öffnung hinter den Flügeln: (Mitte x, Breite, unten, oben)."""
    _, x0, x1, z0, z1 = d
    return 0.5 * (x0 + x1), x1 - x0 - 2 * (FRAME + LEDGE), LOOK[G.TYPE]["floor"], z1 - FRAME - HEAD


def arch(cu, w, z0, z1, r, cuts=(0.62,), n=5):
    """Linienzug um eine unten offene Türöffnung: links hoch, oben hinüber, rechts herunter."""
    side = [z0] + [c for c in cuts if z0 + 0.02 < c < z1 - r - 0.02]
    a, b = cu - w / 2, cu + w / 2
    pts = [(a, z) for z in side]
    pts += [(a + r - r * math.cos(t), z1 - r + r * math.sin(t)) for t in [math.pi / 2 * k / n for k in range(n + 1)]]
    pts += [(b - r + r * math.sin(t), z1 - r + r * math.cos(t)) for t in [math.pi / 2 * k / n for k in range(n + 1)]]
    return pts + [(b, z) for z in reversed(side)]


def strip(mb, pa, ma, pb, mb_map, mk, out, closed=False):
    """Band zwischen zwei gleich langen Linienzügen; out(u, v) = Richtung, in die es zeigen soll."""
    A = [mb.vert(ma(*p)) for p in pa]
    B = [mb.vert(mb_map(*p)) for p in pb]
    n = len(A)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        u, v = 0.5 * (pa[i][0] + pa[j][0]), 0.5 * (pa[i][1] + pa[j][1])
        if math.dist(pa[i], pa[j]) + math.dist(pb[i], pb[j]) > 1e-6:
            mb.face([A[i], A[j], B[j], B[i]], mk, outward=out(u, v))


def portal(G, det, lamp, d):
    """Rahmen, Anschlag, Laibung und Trittkante einer Türöffnung; Leuchten in lamp."""
    n, x0, x1, z0, z1 = d
    look, R = LOOK[G.TYPE], lambda off: G.side_map(1, off)
    cu, w = G.x2y((x0 + x1) / 2, G.xc), x1 - x0
    r1 = max(look["r"] - FRAME, 0.018)
    wi, zi = w - 2 * FRAME, z1 - FRAME
    _, wc, zf, zt = clear(G, d)
    front = lambda u, v: (1, 0, 0)
    inward = lambda u, v: (0, cu - u, 0.5 * (z0 + z1) - v)
    outward = lambda u, v: (0, u - cu, v - 0.5 * (z0 + z1))
    p0, p1 = arch(cu, w, z0, z1, look["r"]), arch(cu, wi, z0, zi, r1)
    strip(det, p0, R(-0.002), p0, R(0.004), look["rim"], outward)
    strip(det, p0, R(0.004), p1, R(0.004), look["rim"], front)
    strip(det, p1, R(0.004), p1, R(-0.042), "bumper", inward)
    p2 = arch(cu, wc, z0, zt, 0.03)
    strip(det, p1, R(-0.042), p2, R(-0.042), "bumper", front)
    strip(det, p2, R(-0.042), p2, R(-INNER - 0.012), look["rim"], inward)
    # Trittkante: Absatz in der Außenhaut, Stoß zum Boden, Blech; der gelbe Streifen dahinter gehört zum Innenraum
    ua, ub = cu - wi / 2, cu + wi / 2
    e0 = G.hw_at(z0) + 0.004
    e1 = G.hw_at(zf) - 0.045

    def plate(xa, za, xb, zb, mk, out):
        v = [det.vert(p) for p in ((xa, ua, za), (xa, ub, za), (xb, ub, zb), (xb, ua, zb))]
        det.face(v, mk, outward=out)
    plate(e0, z0, e1, z0, "bumper", (0, 0, 1))
    plate(e1, z0, e1, zf, "steel", (1, 0, 0))
    plate(e1, zf, e1 - PLATE, zf + 0.001, "steel", (0, 0, 1))
    # Leuchten: Einstiegslicht unter dem Antrieb, Warnleuchte am Rahmen
    glow(G, lamp, cu, zt + 0.045, 0.52 * wc, 0.020, R(-0.040), STEP)
    if look["strips"]:
        for s in (-1, 1):
            glow(G, lamp, cu + s * (w / 2 - 0.5 * FRAME), 1.50, 0.010, 0.62, R(0.007), WARN)
    else:
        G.decal(det, G.rrect(cu, z1 + 0.050, 0.27, 0.060, 0.029), R(0.005), "band", lambda p: (1, 0, 0), rings=(1.0,))
        glow(G, lamp, cu, z1 + 0.050, 0.105, 0.016, R(0.008), WARN)


def glow(G, lamp, cu, cv, hu, hv, mapf, kind):
    """Rechteckige Leuchtfläche; Texturkoordinaten -1..1 um die Mitte ihrer Leuchtenart."""
    v = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        i = lamp.vert(mapf(cu + a * hu, cv + b * hv))
        lamp.uv[i] = (4.0 * kind + 2.0 + a, b)
        v.append(i)
    lamp.face(v, "lamp", outward=(1, 0, 0))


def knob(G, mb, cu, cv, kind, r=0.033):
    """Taster: Gehäusering und Tastfläche mit Leuchtring (gezeichnet im Shader)."""
    at = lambda off: G.side_map(1, off)
    T.rod(mb, at(0.0)(cu, cv), at(0.011)(cu, cv), r + 0.004, "bumper", 18)
    v = []
    for k in range(18):
        a = 2 * math.pi * k / 18
        i = mb.vert(at(0.0125)(cu + r * math.cos(a), cv + r * math.sin(a)))
        mb.uv[i] = (4.0 * kind + 2.0 + math.cos(a), math.sin(a))
        v.append(i)
    mb.face(v, "lamp", outward=(1, 0, 0))


def leaf(G, mb, d, k, inside=False):
    """Türflügel; k = +1 vorderer, -1 hinterer. Liegt geschlossen 2 mm hinter dem Rahmen.
    inside: Rückseite mit Fenstern statt einer schwarzen Fläche, für den Blick eines Fahrgasts nach draußen."""
    _, x0, x1, z0, z1 = d
    look, R = LOOK[G.TYPE], lambda off: G.side_map(1, off)
    cu, w = G.x2y((x0 + x1) / 2, G.xc), x1 - x0
    a, b = sorted((cu + k * 0.004, cu + k * (w / 2 - FRAME - 0.006)))
    lo, hi = z0 + 0.010, z1 - FRAME - 0.006
    front, back = R(0.002), R(0.002 - DEEP)
    mid = 0.5 * (a + b)
    out = lambda p: (1, 0, 0)
    for f0, f1, win in look["fields"]:
        f0, f1 = f0 if f0 is not None else lo, f1 if f1 is not None else hi
        rim = G.rrect(mid, 0.5 * (f0 + f1), b - a, f1 - f0, 0.004, 6)
        cv, ww, hh, rr = win
        pane = G.rrect(mid, cv, ww, hh, rr, 6)
        strip(mb, rim, front, pane, front, look["leaf"], lambda u, v: (1, 0, 0), closed=True)
        # Scheibe 6 mm tief in einer schwarzen Dichtung
        lip = G.rrect(mid, cv, ww - 0.024, hh - 0.024, max(rr - 0.012, 0.004), 6)
        strip(mb, pane, front, lip, R(-0.001), "bumper", lambda u, v: (1, 0, 0), closed=True)
        strip(mb, lip, R(-0.001), lip, R(-0.005), "bumper", lambda u, v, c=cv: (0, mid - u, c - v), closed=True)
        G.decal(mb, lip, R(-0.005), "window", out, rings=(1.0,))
        if inside:
            strip(mb, rim, back, lip, back, "bumper", lambda u, v: (-1, 0, 0), closed=True)
            strip(mb, lip, back, lip, R(-0.007), "bumper", lambda u, v, c=cv: (0, mid - u, c - v), closed=True)
            G.decal(mb, lip, R(-0.007), "pane", lambda p: (-1, 0, 0), rings=(1.0,))
        else:
            G.decal(mb, G.rrect(mid, 0.5 * (f0 + f1), b - a, f1 - f0, 0.004, 1), back, "bumper", lambda p: (-1, 0, 0), rings=(1.0,))
    # Schmalseiten und Gummilippe an der Stoßkante
    cuts = [lo] + [f[1] for f in look["fields"] if f[1]] + [hi]
    edge = [(a, z) for z in cuts] + [(b, z) for z in reversed(cuts)]
    strip(mb, edge, front, edge, back, "bumper", lambda u, v: (0, u - mid, v - 0.5 * (lo + hi)), closed=True)
    T.seam(mb, [(cu + k * 0.0085, z) for z in cuts], R(0.0045), "bumper", (1, 0, 0), w=0.019, step=9.0)
    for zk, kind in look["knobs"]:
        if kind == BUTTON or k > 0:
            knob(G, mb, cu + k * 0.068, zk, kind)


def build(G, i, xm0, xm1, det, parent):
    """Alle Türteile des Wagenabschnitts i. Rückgabe: Türen als Liste (Mitte Godot-z, halbe lichte Breite)."""
    here = doubles(G, xm0, xm1)
    if not here:
        return []
    look = LOOK[G.TYPE]
    shut, lamp, inlet, shade = G.MB(), G.MB(), G.MB(), G.MB()
    info = []
    for d in here:
        portal(G, det, lamp, d)
        cx, wc, zf, zt = clear(G, d)
        cu = G.x2y(cx, G.xc)
        for k, tag in ((1, "R"), (-1, "L")):
            leaf(G, shut, d, k)
            one = G.MB()
            leaf(G, one, d, k, True)
            ob = one.build("Door_%d_%s" % (d[0], tag), parent, smooth_angle=30.0)
            # Godot-Achsen: x rechts, y oben, z nach hinten
            ob["open_offset"] = [OUT, 0.0, round(-k * SLIDE, 4)]
        # Ersatz für den Innenraum aus der Ferne und Schattenfläche in der geschlossenen Tür
        G.decal(inlet, G.rrect(cu, 0.5 * (zf + zt), wc, zt - zf, 0.01, 1), G.side_map(1, -0.050), "inlet", lambda p: (1, 0, 0), rings=(1.0,))
        _, x0, x1, z0, z1 = d
        for za, zb in ((z0, 0.62), (0.62, z1 - 0.02)):
            G.decal(shade, G.rrect(cu, 0.5 * (za + zb), x1 - x0 - 0.06, zb - za, 0.004, 1), G.side_map(1, -0.012), "bumper", lambda p: (1, 0, 0), rings=(1.0,))
        info.append((round(-cu, 4), round(wc / 2, 4)))
    shut.build("Leaves_%d" % i, parent, smooth_angle=30.0)
    lamp.build("DoorLamp_%d" % i, parent)
    inlet.build("Inlet_%d" % i, parent)
    shade.build("DoorShade_%d" % i, parent)
    return info
