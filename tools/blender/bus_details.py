"""Feinheiten der Stadtbusse: Blechstöße, Klappen, Scheuerleiste, Radlauflippen, gerundete Scheibenecken, Leuchten,
Spiegelgehäuse, Wischer, Dachsicken, Schmutzfänger.

Alle Teile kommen vor Car.deform() in die Netze des Wagenkastens und folgen damit Neigung und Wölbung von Front und
Heck. Maße in Blender-Koordinaten (vorn = +Y, rechts = +X).
"""
from __future__ import annotations

import math

from mathutils import Vector

import bus_build as B

SEAM = 0.007            # Fugenbreite: aus 2 m sichtbar, aus 40 m unter einem Bildpunkt
OFF = 0.0014            # Abstand der Fugenstreifen von der Außenhaut


# ---------------------------------------------------------------- Hilfen
def _plate(c, sx, y0, y1, z0, z1, mat, off=OFF):
    x = sx * (B.WH + off)
    c.add([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat, (sx, 0, 0))


def _frame(c, sx, y0, y1, z0, z1, w=SEAM, mat="PlasticBlack"):
    _plate(c, sx, y0, y1, z0, z0 + w, mat)
    _plate(c, sx, y0, y1, z1 - w, z1, mat)
    _plate(c, sx, y0, y0 + w, z0 + w, z1 - w, mat)
    _plate(c, sx, y1 - w, y1, z0 + w, z1 - w, mat)


def _face(c, sy, x0, x1, z0, z1, mat, off=OFF, uv=None, nx=1):
    """Fläche auf Front (sy=+1) oder Heck (sy=-1); uv = (u0, u1, v0, v1), u wächst nach rechts des Betrachters."""
    y = (c.y_front if sy > 0 else c.y_rear) + sy * off
    x0, x1 = sorted((x0, x1))
    for i in range(nx):
        a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
        U = None
        if uv:
            def u(x):
                t = (x - x0) / (x1 - x0)
                return uv[0] + (uv[1] - uv[0]) * (1.0 - t if sy > 0 else t)
            U = [(u(a), uv[2]), (u(b), uv[2]), (u(b), uv[3]), (u(a), uv[3])]
        c.add([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], mat, (0, sy, 0), uv=U)


def _fillet(c, plane, u, z, du, dz, r, mat, n=5):
    """Zwickel, der eine rechtwinklige Scheibenecke rundet. plane(u, z) -> (Punkt, Außennormale)."""
    cu, cz = u + du * r, z + dz * r
    arc = [(cu - du * r * math.cos(math.pi / 2 * k / n), cz - dz * r * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    for k in range(n):
        pts = [plane(u, z), plane(*arc[k]), plane(*arc[k + 1])]
        c.add([p[0] for p in pts], mat, pts[0][1])


def _dome(c, cen, sy, r, h, mat, n=20, ring="BlackGloss"):
    """Gewölbte Rundleuchte mit Einfassung."""
    cen = Vector(cen)

    def p(rad, a, y):
        return cen + Vector((rad * math.cos(a), sy * y, rad * math.sin(a)))
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for (r0, y0), (r1, y1) in (((0.0, h), (0.5, h * 0.75)), ((0.5, h * 0.75), (0.85, h * 0.28)), ((0.85, h * 0.28), (1.0, 0.0))):
            pts = [p(r * r0, a0, y0), p(r * r1, a0, y1), p(r * r1, a1, y1), p(r * r0, a1, y0)]
            nn = [Vector((math.cos(a) * s * 0.55, sy, math.sin(a) * s * 0.55)).normalized() for a, s in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]
            c.add(pts, mat, (0, sy, 0), n=nn)
        for (r0, y0), (r1, y1) in (((1.0, 0.004), (1.10, 0.010)), ((1.10, 0.010), (1.16, -0.004))):
            mid = Vector((math.cos((a0 + a1) / 2) * (y0 - y1), sy * 0.02, math.sin((a0 + a1) / 2) * (y0 - y1)))
            c.add([p(r * r0, a0, y0), p(r * r1, a0, y1), p(r * r1, a1, y1), p(r * r0, a1, y0)], ring, mid)


def _loft(c, rings, mat, cap_mat=None):
    """Geschlossene Ringe gleicher Länge verbinden (weiche Normalen aus den Nachbarringen), Enden schließen."""
    m = len(rings)
    n = len(rings[0])
    cens = [sum(r, Vector()) / n for r in rings]
    nor = []
    for i, r in enumerate(rings):
        a, b = rings[max(0, i - 1)], rings[min(m - 1, i + 1)]
        row = []
        for k in range(n):
            tu = r[(k + 1) % n] - r[k - 1]
            tv = b[k] - a[k]
            v = tu.cross(tv)
            if v.length < 1e-12:
                v = r[k] - cens[i]
            v.normalize()
            if v.dot(r[k] - cens[i]) < 0:
                v = -v
            row.append(v)
        nor.append(row)
    for i in range(m - 1):
        for k in range(n):
            j = (k + 1) % n
            pts = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
            nn = [nor[i][k], nor[i][j], nor[i + 1][j], nor[i + 1][k]]
            c.add(pts, mat, sum(nn, Vector()), n=nn)
    c.add(rings[0], cap_mat or mat, cens[0] - cens[1])
    c.add(rings[-1], mat, cens[-1] - cens[-2])


def _rrect(hw, hh, r, n=5):
    pts = []
    for sx, sz, a0 in ((1, 1, 0.0), (-1, 1, 0.5), (-1, -1, 1.0), (1, -1, 1.5)):
        for k in range(n + 1):
            a = math.pi * (a0 + 0.5 * k / n)
            pts.append((sx * (hw - r) + r * math.cos(a), sz * (hh - r) + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------- Seiten
def _free(c, sx, z_low):
    """Freie Abschnitte des unteren Seitenblechs zwischen Türen und Radläufen."""
    blocks = [(ya - B.ARCH_R - 0.03, ya + B.ARCH_R + 0.03) for ya in c.axles]
    if sx > 0:
        blocks += [(yc - B.DOOR_W / 2 - 0.03, yc + B.DOOR_W / 2 + 0.03) for _, yc in c.doors]
    out, cur = [], c.ys0 + 0.02
    for a, b in sorted(blocks):
        if a - cur > 0.12:
            out.append((cur, a))
        cur = max(cur, b)
    if c.ys1 - 0.02 - cur > 0.12:
        out.append((cur, c.ys1 - 0.02))
    return out


def sides(c):
    for sx in (-1, 1):
        free = _free(c, sx, B.Z_SKIRT)
        for a, b in free:
            # Scheuerleiste: vorstehendes Gummiprofil mit Endkappen
            c.cuboid(sx * B.WH, sx * (B.WH + 0.013), a + 0.02, b - 0.02, 0.655, 0.705, "PlasticBlack", skip=("-x" if sx > 0 else "+x",))
            # Blechstöße alle rund 1,2 m, dazu die waagerechte Teilung über der Leiste
            n = max(1, round((b - a) / 1.25))
            for k in range(n + 1):
                y = a + (b - a) * k / n
                if 0 < k < n:
                    _plate(c, sx, y - SEAM / 2, y + SEAM / 2, B.Z_SKIRT, 0.655, "PlasticBlack")
                    _plate(c, sx, y - SEAM / 2, y + SEAM / 2, 0.705, B.Z_SILL - 0.02, "PlasticBlack")
            _plate(c, sx, a, b, B.Z_SILL - 0.022, B.Z_SILL - 0.022 + SEAM, "PlasticBlack")
            # Seitenrückstrahler (orange) auf der Schürze
            for k in range(max(1, round((b - a) / 2.6))):
                y = a + (b - a) * (k + 0.5) / max(1, round((b - a) / 2.6))
                c.cuboid(sx * B.WH, sx * (B.WH + 0.006), y - 0.045, y + 0.045, 0.335, 0.375, "PlasticBlack",
                         faces={"+x" if sx > 0 else "-x": "Reflector"})
        # Wartungsklappen auf dem längsten freien Abschnitt: Batterie, Tankstutzen
        a, b = max(free, key=lambda q: q[1] - q[0])
        m = (a + b) / 2
        _frame(c, sx, m - 0.42, m + 0.20, 0.735, 1.05)
        for yy in (m - 0.36, m + 0.12):
            c.cuboid(sx * B.WH, sx * (B.WH + 0.004), yy, yy + 0.035, 0.99, 1.012, "Chrome")
        _frame(c, sx, m + 0.28, m + 0.50, 0.80, 1.02)
        c.cuboid(sx * B.WH, sx * (B.WH + 0.004), m + 0.31, m + 0.335, 0.90, 0.925, "Chrome")
        # Lippen der Radläufe
        for ya in c.axles:
            path = [(sx * (B.WH - 0.001), y, c.arch_z(y, ya)) for y in B.arch_samples(ya)]
            path = [(path[0][0], path[0][1], B.Z_BOT + 0.02)] + path + [(path[-1][0], path[-1][1], B.Z_BOT + 0.02)]
            c.tube(path, 0.013, 6, "PlasticBlack", cap0=True, cap1=True)
            # Schmutzfänger hinter dem Rad
            c.cuboid(sx * (B.WH - 0.05), sx * (B.WH - 0.42), ya - B.ARCH_R - 0.012, ya - B.ARCH_R - 0.002, 0.13, 0.42, "PlasticBlack")
        # Scheiben: gerundete Ecken, Klappfenster mit Griff, Regenrinne über dem Band
        xg = sx * (B.WH - 0.010)

        def plane(u, z, xg=xg, sx=sx):
            return (xg, u, z), (sx, 0, 0)
        w = 0
        for a, b, k in c.band_layout(sx):
            if k != "window":
                continue
            for u, du in ((a, 1), (b, -1)):
                for z, dz in ((B.Z_SILL, 1), (B.Z_WTOP, -1)):
                    _fillet(c, plane, u, z, du, dz, 0.075, "BlackGloss")
            w += 1
            if w % 2 == 0 and b - a > 0.9:
                c.cuboid(sx * (B.WH - 0.011), sx * (B.WH - 0.002), a, b, 2.095, 2.125, "PlasticBlack")
                c.cuboid(sx * (B.WH - 0.055), sx * (B.WH - 0.020), (a + b) / 2 - 0.06, (a + b) / 2 + 0.06, 2.10, 2.13, "PlasticBlack")
        zg = B.ZT - B.R + 0.012
        c.cuboid(sx * (B.WH - 0.004), sx * (B.WH + 0.010), c.ys0 + 0.05, c.ys1 - 0.05, zg - 0.020, zg - 0.008, "PlasticBlack")


# ---------------------------------------------------------------- Front
def front(c):
    y = c.y_front
    for sx in (-1, 1):
        # Leuchteneinheit: Gehäuserahmen, Fern- und Abblendlicht (Topf rechnet der Shader), Blinker, Tagfahrlicht
        c.cuboid(sx * 0.63, sx * 1.02, y - 0.002, y + 0.010, 0.635, 0.825, "BlackGloss", nx=4)
        _face(c, 1, sx * 0.645, sx * 0.905, 0.655, 0.785, "LampWell", off=0.0115, uv=(0.0, 4.0, -1.0, 1.0), nx=2)
        _face(c, 1, sx * 0.918, sx * 1.008, 0.655, 0.785, "IndicatorEmit", off=0.0115)
        _face(c, 1, sx * 0.645, sx * 1.008, 0.797, 0.813, "DaylightEmit", off=0.0115, nx=3)
        # Nebelleuchte im Stoßfänger
        yb = 0.05 + 0.0015
        _face(c, 1, sx * 0.755, sx * 0.845, 0.385, 0.475, "LampWell", off=yb, uv=(0.0, 2.0, -1.0, 1.0))
        # Blinker seitlich vorn
        c.cuboid(sx * B.WH, sx * (B.WH + 0.012), y - 0.80, y - 0.70, 0.745, 0.785, "PlasticBlack",
                 faces={"+x" if sx > 0 else "-x": "IndicatorEmit"})
        mirror(c, sx)
        # Fugen der Frontmaske und Teilung des Stoßfängers
        _face(c, 1, sx * 1.055, sx * (1.055 + SEAM), B.Z_BUMPER, B.Z_WS - 0.02, "PlasticBlack")
        _face(c, 1, sx * 0.60, sx * (0.60 + SEAM), 0.30, 0.56, "BlackGloss", off=0.0515)
        for z, dz in ((B.Z_WS, 1), (B.Z_WTOP, -1)):
            _fillet(c, lambda u, zz: ((u, y - 0.010, zz), (0, 1, 0)), sx * 1.045, z, -sx, dz, 0.11, "BlackGloss", 6)
    _face(c, 1, -1.055, 1.055, B.Z_WS - 0.022, B.Z_WS - 0.022 + SEAM, "PlasticBlack", nx=8)
    _face(c, 1, -0.60, 0.60, B.Z_BUMPER + 0.02, B.Z_BUMPER + 0.02 + SEAM, "PlasticBlack", nx=6)
    # Griffmulden der Wartungsklappe
    for x in (-0.42, 0.42):
        _face(c, 1, x - 0.05, x + 0.05, B.Z_BUMPER + 0.045, B.Z_BUMPER + 0.07, "PlasticBlack")
    wipers(c)
    c.cuboid(-(B.WH - 0.10), B.WH - 0.10, y - 0.02, y + 0.05, 0.30, 0.56, "PlasticBlack", nx=10)
    # obere Abschrägung nimmt dem Stoßfänger die Kistenform
    n = 10
    for i in range(n):
        a, b = -(B.WH - 0.10) + (2 * B.WH - 0.20) * i / n, -(B.WH - 0.10) + (2 * B.WH - 0.20) * (i + 1) / n
        c.add([(a, y + 0.05, 0.56), (b, y + 0.05, 0.56), (b, y + 0.004, 0.60), (a, y + 0.004, 0.60)], "PlasticBlack", (0, 0.6, 1))
    plate(c, 1)


def plate(c, sy):
    y = (c.y_front if sy > 0 else c.y_rear) + sy * 0.05
    a = y + sy * 0.006
    c.cuboid(-0.272, 0.272, y, a, 0.348, 0.482, "BlackGloss")
    # Teilnummer 3 = Kennzeichen in car_detail.gdshader: UV.x trägt Teil und Spalte, UV.y die Höhe
    _face(c, sy, -0.26, 0.26, 0.36, 0.47, "CarDetail", off=0.0572, uv=(3.02, 3.47, 1.0, 0.0))


def wipers(c):
    """Zwei gegenläufige Wischer: Achse, Arm mit Gegenlenker, Blatt mit Bügel, in Ruhelage flach über der Haube."""
    y = c.y_front
    for sx in (-1, 1):
        piv = Vector((sx * 0.92, y + 0.012, 0.955))
        tip = Vector((sx * 0.42, y + 0.030, 1.035))
        c.tube([piv + Vector((0, -0.02, 0)), piv + Vector((0, 0.030, 0))], 0.026, 12, "PlasticBlack", cap1=True)
        c.tube([piv + Vector((0, 0.018, 0)), piv.lerp(tip, 0.45) + Vector((0, 0.016, 0.012)), tip], 0.0095, 6, "PlasticBlack", cap1=True)
        c.tube([piv + Vector((-sx * 0.05, 0.014, -0.022)), tip + Vector((0, 0, -0.012))], 0.005, 5, "PlasticBlack")
        x0, x1 = sx * 0.05, sx * 0.80
        c.cuboid(x0, x1, y + 0.004, y + 0.010, 1.030, 1.036, "PlasticBlack", nx=4)
        c.cuboid(x0, x1, y + 0.010, y + 0.020, 1.024, 1.042, "PlasticBlack", nx=4)


def mirror(c, sx):
    """Hornspiegel: gebogener Arm vom Dach, gerundetes Gehäuse, Haupt- und Weitwinkelglas."""
    y = c.y_front
    arm = []
    ctrl = [Vector(p) for p in ((sx * 1.10, y - 0.32, B.ZT - 0.015), (sx * 1.36, y - 0.16, B.ZT - 0.02),
                                (sx * 1.50, y + 0.10, B.ZT - 0.10), (sx * 1.465, y + 0.125, 2.34))]
    for k in range(11):
        t = k / 10
        arm.append(sum((ctrl[i] * f for i, f in enumerate(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3))), Vector()))
    c.tube(arm, 0.021, 8, "PlasticBlack", cap0=True, cap1=True)
    cen = Vector((sx * 1.46, y + 0.12, 2.14))
    rings = []
    for f, s in ((-0.046, 0.94), (-0.040, 1.0), (0.0, 1.0), (0.028, 0.93), (0.046, 0.78), (0.052, 0.5)):
        rings.append([cen + Vector((u, f, v)) for u, v in _rrect(0.12 * s, 0.22 * s + 0.0, 0.05 * s)])
    _loft(c, rings, "PlasticBlack")
    for z0, z1 in ((-0.055, 0.195), (-0.195, -0.070)):
        hw, hh = 0.098, (z1 - z0) / 2
        ring = [cen + Vector((u, -0.0475, (z0 + z1) / 2 + v)) for u, v in _rrect(hw, hh, 0.03)]
        c.add(ring, "MirrorGlass", (0, -1, 0))


# ---------------------------------------------------------------- Heck
def rear(c):
    y = c.y_rear
    for sx in (-1, 1):
        x = sx * 0.94
        c.cuboid(x - 0.095, x + 0.095, y - 0.010, y + 0.002, 0.66, 1.36, "BlackGloss")
        for z, mat in ((0.745, "ReverseEmit"), (0.915, "TaillightEmit"), (1.085, "BrakeLightEmit"), (1.255, "IndicatorEmit")):
            _dome(c, (x, y - 0.010, z), -1, 0.066, 0.016, mat)
        _face(c, -1, sx * 0.80, sx * (0.80 + SEAM), B.Z_BUMPER, B.Z_SILL - 0.02, "PlasticBlack")
        for z, dz in ((B.Z_SILL, 1), (B.Z_WTOP, -1)):
            _fillet(c, lambda u, zz: ((u, y + 0.010, zz), (0, -1, 0)), sx * 0.75, z, -sx, dz, 0.09, "BlackGloss", 6)
        c.cuboid(sx * 0.62, sx * 0.74, y - 0.056, y - 0.050, 0.40, 0.45, "PlasticBlack", faces={"-y": "ReflectorRed"})
    _face(c, -1, -0.80, 0.80, B.Z_SILL - 0.022, B.Z_SILL - 0.022 + SEAM, "PlasticBlack", nx=4)
    # Lüftungsgitter der Motorklappe: schräge Lamellen in einem Rahmen
    c.cuboid(-0.70, 0.70, y - 0.006, y + 0.002, 0.665, 1.035, "PlasticBlack", nx=2)
    for k in range(11):
        z = 0.685 + k * 0.031
        for i in range(2):
            a, b = -0.68 + 0.68 * i, 0.68 * i
            c.add([(a, y - 0.007, z + 0.026), (b, y - 0.007, z + 0.026), (b, y - 0.020, z), (a, y - 0.020, z)], "BlackGloss", (0, -1, 0.6))
            c.add([(a, y - 0.020, z), (b, y - 0.020, z), (b, y - 0.007, z - 0.002), (a, y - 0.007, z - 0.002)], "PlasticBlack", (0, -0.2, -1))
    c.cuboid(-(B.WH - 0.10), B.WH - 0.10, y - 0.05, y + 0.02, 0.30, 0.56, "PlasticBlack", nx=8)
    plate(c, -1)
    c.cuboid(-0.25, 0.25, y + 0.03, y + 0.06, 2.33, 2.37, "PlasticBlack", faces={"-y": "BrakeLightEmit"})
    # Auspuffrohr
    c.tube([(-0.55, y + 0.35, 0.36), (-0.55, y + 0.02, 0.345), (-0.55, y - 0.045, 0.335)], 0.045, 14, "Chrome")
    c.tube([(-0.55, y - 0.040, 0.335), (-0.55, y + 0.02, 0.345)], 0.036, 14, "BrakeDisc")


# ---------------------------------------------------------------- Dach
def roof(c):
    n = max(2, round((c.ys1 - c.ys0) / 1.1))
    xi = B.WH - B.R - 0.03
    for k in range(1, n):
        y = c.ys0 + (c.ys1 - c.ys0) * k / n
        if any(q[2] - 0.05 < y < q[3] + 0.05 for q in c.roof_units):
            continue
        c.cuboid(-xi, xi, y - 0.018, y + 0.018, B.ZT - 0.002, B.ZT + 0.007, "CarPaint", skip=("-z",))


def underside(c):
    for ya in c.axles:
        c.tube([(-0.62, ya, 0.42), (0.62, ya, 0.42)], 0.085, 12, "BrakeDisc")
        c.tube([(0.0, ya, 0.42), (0.0, ya + 0.02, 0.42)], 0.16, 12, "BrakeDisc", cap0=True, cap1=True)


def apply(c):
    sides(c)
    roof(c)
    underside(c)


# ---------------------------------------------------------------- Räder
def tire_profile():
    """Querschnitt eines 275/70-Reifens: Felgenhorn, Flanke mit Scheuerrippe, Schulter, vier Längsrillen."""
    left = [(-0.118, 0.292), (-0.128, 0.310), (-0.137, 0.345), (-0.1405, 0.380), (-0.1435, 0.388), (-0.1435, 0.396),
            (-0.1405, 0.404), (-0.138, 0.432), (-0.130, 0.458), (-0.118, 0.471), (-0.100, 0.4775)]
    mid = []
    for x in (-0.066, -0.022, 0.022, 0.066):
        mid += [(x - 0.0055, 0.480), (x - 0.004, 0.4665), (x + 0.004, 0.4665), (x + 0.0055, 0.480)]
    return left + mid + [(-x, r) for x, r in reversed(left)]
