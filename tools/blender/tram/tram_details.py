"""Feinheiten der Straßenbahnen: Leuchten mit Einfassung, Blechstöße, Wischer, Spiegel, Drehgestelle, Dachgeräte.

Alle Funktionen arbeiten auf dem Mesh-Bauer MB aus build_tram2.py (vert, face). Leuchten tragen Texturkoordinaten in
Einheiten ihres Radius: Der Shader car_lights.gdshader rechnet daraus Reflektor und Linse (Leuchtenart 7).
Koordinaten: x rechts, y vorn, z über Schienenoberkante.
"""
import math

from mathutils import Vector

SEAM = 0.008


def disc(mb, mapf, cu, cv, r, mk, out, right=1.0, n=28, rings=4):
    """Runde Leuchte auf der Außenhaut. right: Vorzeichen, mit dem u nach rechts des Betrachters wächst."""
    rows = []
    for i in range(1, rings + 1):
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            f = i / rings
            v = mb.vert(mapf(cu + r * f * math.cos(a), cv + r * f * math.sin(a)))
            mb.uv[v] = (1.0 + 0.999 * right * f * math.cos(a), f * math.sin(a))
            row.append(v)
        rows.append(row)
    c = mb.vert(mapf(cu, cv))
    mb.uv[c] = (1.0, 0.0)
    for k in range(n):
        j = (k + 1) % n
        mb.face([c, rows[0][k], rows[0][j]], mk, outward=out)
        for i in range(rings - 1):
            mb.face([rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j]], mk, outward=out)


def bezel(mb, mapf, cu, cv, r, w, h, mk, n=28):
    """Wulstring um eine Leuchte; mapf(u, v, abstand)."""
    prof = [(r - 0.004, 0.0), (r + w * 0.15, h * 0.8), (r + w * 0.5, h), (r + w * 0.85, h * 0.7), (r + w, -0.004)]
    rows = [[mb.vert(mapf(cu + rr * math.cos(2 * math.pi * k / n), cv + rr * math.sin(2 * math.pi * k / n), hh)) for k in range(n)]
            for rr, hh in prof]
    c0 = Vector(mapf(cu, cv, -0.3))
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            m = (Vector(mb.v[a[k]]) + Vector(mb.v[b[j]])) / 2
            mb.face([a[k], b[k], b[j], a[j]], mk, outward=m - c0)


def seam(mb, pts, mapf, mk, out, w=SEAM, step=0.06):
    """Fuge entlang einer Linie auf der Außenhaut."""
    fine = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil(math.dist(a, b) / step)))
        fine += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    fine.append(pts[-1])
    prev = None
    for i, p in enumerate(fine):
        a, b = fine[max(0, i - 1)], fine[min(len(fine) - 1, i + 1)]
        L = max(math.dist(a, b), 1e-6)
        nx, nz = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2
        row = (mb.vert(mapf(p[0] + nx, p[1] + nz)), mb.vert(mapf(p[0] - nx, p[1] - nz)))
        if prev:
            mb.face([prev[0], prev[1], row[1], row[0]], mk, outward=out)
        prev = row


def rod(mb, a, b, r, mk, n=8, r2=None):
    a, b = Vector(a), Vector(b)
    ax = (b - a).normalized()
    u = ax.cross(Vector((1, 0, 0)) if abs(ax.x) < 0.9 else Vector((0, 0, 1))).normalized()
    w = ax.cross(u)
    A, B = [], []
    for k in range(n):
        d = u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)
        A.append(mb.vert(a + d * r))
        B.append(mb.vert(b + d * (r2 or r)))
    for k in range(n):
        j = (k + 1) % n
        mb.face([A[k], A[j], B[j], B[k]], mk, outward=(Vector(mb.v[A[k]]) + Vector(mb.v[A[j]])) / 2 - a)
    mb.face(A, mk, outward=-ax)
    mb.face(B, mk, outward=ax)


def path(mb, pts, r, mk, n=6):
    """Gebogenes Rohr ohne Deckel (Schraubenfeder, Leitung)."""
    P = [Vector(p) for p in pts]
    prev = None
    ref = Vector((0, 0, 1))
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = t.cross(ref if abs(t.z) < 0.95 else Vector((1, 0, 0))).normalized()
        w = t.cross(u)
        row = [mb.vert(p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * r) for k in range(n)]
        if prev:
            for k in range(n):
                j = (k + 1) % n
                m = sum((Vector(mb.v[q]) for q in (prev[k], prev[j], row[j], row[k])), Vector()) / 4
                mb.face([prev[k], prev[j], row[j], row[k]], mk, outward=m - (p + P[i - 1]) / 2)
        prev = row


def turned(mb, cx, cy, cz, prof, mk, sx, n=32):
    """Drehkörper um die Querachse: prof = [(Abstand nach außen, Radius)], sx = Fahrzeugseite."""
    rows = []
    for d, r in prof:
        rows.append([mb.vert((cx + sx * d, cy + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n))) for k in range(n)])
    for i in range(len(rows) - 1):
        (d0, r0), (d1, r1) = prof[i], prof[i + 1]
        nd, nr = -(r1 - r0), d1 - d0             # Außennormale des Profils (von der Nabe außen zum Laufflächenrand)
        for k in range(n):
            j = (k + 1) % n
            a = 2 * math.pi * (k + 0.5) / n
            mb.face([rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]], mk,
                    outward=(-sx * nd, -nr * math.cos(a), -nr * math.sin(a)))


def cbox(mb, c, size, mk, ch=0.02):
    """Quader mit gefasten Kanten (oben und senkrecht)."""
    cx, cy, cz = c
    hx, hy, hz = (s / 2 for s in size)
    ch = min(ch, hx * 0.5, hy * 0.5, hz * 0.8)

    def ring(ix, iy, z):
        x, y = hx - ix, hy - iy
        k = ch
        return [mb.vert((cx + a, cy + b, z)) for a, b in ((x, -y + k), (x, y - k), (x - k, y), (-x + k, y), (-x, y - k), (-x, -y + k), (-x + k, -y), (x - k, -y))]
    r0, r1, r2 = ring(0, 0, cz - hz), ring(0, 0, cz + hz - ch), ring(ch, ch, cz + hz)
    for a, b in ((r0, r1), (r1, r2)):
        for k in range(8):
            j = (k + 1) % 8
            m = sum((Vector(mb.v[q]) for q in (a[k], a[j], b[j], b[k])), Vector()) / 4
            mb.face([a[k], a[j], b[j], b[k]], mk, outward=m - Vector((cx, cy, cz - hz * 0.3)))
    mb.face(r2, mk, outward=(0, 0, 1))
    mb.face(r0, mk, outward=(0, 0, -1))


def housing(mb, c, hw, hh, d, mk, glass=None, back=-1):
    """Spiegel- oder Kameragehäuse mit gerundeten Ecken; Glas auf der Seite back (Vorzeichen in y)."""
    c = Vector(c)

    def ring(s, y):
        r = 0.32 * min(hw, hh) * s
        pts = []
        for ax, az, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
            for k in range(5):
                a = math.pi / 2 * (a0 + k / 4)
                pts.append(mb.vert(c + Vector((ax * (hw * s - r) + r * math.cos(a), y, az * (hh * s - r) + r * math.sin(a)))))
        return pts
    prof = [(0.94, 0.5), (1.0, 0.42), (1.0, -0.1), (0.90, -0.38), (0.6, -0.5)]
    rows = [ring(s, back * d * f) for s, f in prof]
    n = len(rows[0])
    for a, b in zip(rows[:-1], rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            m = sum((Vector(mb.v[q]) for q in (a[k], a[j], b[j], b[k])), Vector()) / 4
            mb.face([a[k], a[j], b[j], b[k]], mk, outward=m - c)
    mb.face(rows[0], mk, outward=(0, back, 0))
    mb.face(rows[-1], mk, outward=(0, -back, 0))
    if glass:
        g = ring(0.84, back * (d * 0.5 + 0.002))
        mb.face(g, glass, outward=(0, back, 0))


def wiper(mb, mapf3, piv, tip, half, mk):
    """Scheibenwischer: Achse, Arm und Blatt. mapf3(u, v, abstand)."""
    rod(mb, mapf3(*piv, -0.01), mapf3(*piv, 0.045), 0.028, mk, 12)
    mid = (0.5 * (piv[0] + tip[0]), 0.5 * (piv[1] + tip[1]))
    rod(mb, mapf3(*piv, 0.034), mapf3(*mid, 0.050), 0.013, mk, 6)
    rod(mb, mapf3(*mid, 0.050), mapf3(*tip, 0.030), 0.010, mk, 6)
    dx, dz = half
    n = 8
    prev = None
    for i in range(n + 1):
        t = -1 + 2 * i / n
        p = (tip[0] + dx * t, tip[1] + dz * t)
        row = [mb.vert(mapf3(p[0], p[1], h)) for h in (0.004, 0.026)]
        L = math.hypot(dx, dz)
        nx, nz = -dz / L * 0.007, dx / L * 0.007
        row += [mb.vert(mapf3(p[0] + nx, p[1] + nz, 0.018)), mb.vert(mapf3(p[0] - nx, p[1] - nz, 0.018))]
        if prev:
            m0 = Vector(mapf3(p[0], p[1], 0.016))
            for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
                m = (Vector(mb.v[row[a]]) + Vector(mb.v[row[b]])) / 2
                mb.face([prev[a], prev[b], row[b], row[a]], mk, outward=m - m0)
        prev = row


def bogie(mb, by, gauge, wb, r, opened, low=False):
    """Triebdrehgestell: Räder mit Spurkranz und Bremsscheibe, Rahmen mit Achslagern, Federn, Magnetschienenbremse.
    low = Laufwerk unter durchgehend niedrigem Boden: Einzelräder ohne Achse und Querrahmen."""
    tire = [(0.066, r - 0.012), (0.070, r - 0.030), (0.052, r - 0.055), (0.022, r - 0.075), (0.016, 0.115), (0.050, 0.100), (0.062, 0.060), (0.062, 0.001)]
    tread = [(-0.066, r + 0.020), (-0.052, r + 0.026), (-0.040, r + 0.004), (0.055, r - 0.004), (0.066, r - 0.012)]
    for ay in (by - wb / 2, by + wb / 2):
        for sx in (-1, 1):
            cx = sx * (gauge / 2 + 0.035)
            turned(mb, cx, ay, r, list(reversed(tread)), "steel", sx)
            turned(mb, cx, ay, r, list(reversed(tire)), "bogie", sx)
            if opened:
                turned(mb, sx * (gauge / 2 + 0.16), ay, r, [(0.018, 0.001), (0.018, 0.205), (0.0, 0.212), (-0.018, 0.205), (-0.018, 0.10)], "steel", sx, 28)
                # Achslagergehäuse mit Deckelschrauben
                turned(mb, sx * (gauge / 2 + 0.25), ay, r, [(0.045, 0.001), (0.045, 0.060), (0.030, 0.092), (-0.05, 0.098)], "bogie", sx, 20)
                for k in range(6):
                    a = 2 * math.pi * k / 6
                    p = Vector((sx * (gauge / 2 + 0.292), ay + 0.045 * math.cos(a), r + 0.045 * math.sin(a)))
                    rod(mb, p, p + Vector((sx * 0.012, 0, 0)), 0.009, "steel", 6)
        if not low:
            rod(mb, (-gauge / 2, ay, r), (gauge / 2, ay, r), 0.07, "steel", 12)
    if not low:                 # Rahmen bleibt unter dem Wagenboden (0,585 m, mit Rampen 0,53 m)
        cbox(mb, (0.0, by, 0.43 if opened else 0.49), (gauge + 0.06, wb + 0.42, 0.16), "bogie", 0.03)
    for sx in (-1, 1):
        # Magnetschienenbremse zwischen den Rädern
        cbox(mb, (sx * (gauge / 2 + 0.03), by, 0.115), (0.075, wb - 0.82, 0.11), "bogie", 0.012)
        for dy in (-0.28, 0.28):
            rod(mb, (sx * (gauge / 2 + 0.03), by + dy, 0.16), (sx * (gauge / 2 + 0.03), by + dy, 0.44), 0.016, "steel", 6)
        # Sandrohr vor dem führenden Rad
        path(mb, [(sx * (gauge / 2 + 0.03), by + wb / 2 + 0.40, 0.44), (sx * (gauge / 2 + 0.03), by + wb / 2 + 0.38, 0.24), (sx * (gauge / 2 + 0.03), by + wb / 2 + 0.31, 0.07)], 0.016, "bogie", 7)
        if not opened:
            continue
        # Längsträger: in der Mitte abgesenkt, an den Achslagern hochgezogen
        x0, x1 = gauge / 2 + 0.24, gauge / 2 + 0.40
        L = wb / 2 + 0.27
        prof = []
        for t in (-1.0, -0.86, -0.62, -0.42, 0.0, 0.42, 0.62, 0.86, 1.0):
            a = abs(t)
            top = 0.50 if a > 0.5 else 0.40
            bot = 0.40 if a > 0.9 else (0.375 if a > 0.5 else 0.215)
            prof.append((by + t * L, bot, top))
        prev = None
        for y, bot, top in prof:
            row = [mb.vert((sx * x, y, z)) for x, z in ((x0, bot), (x1 - 0.015, bot), (x1, bot + 0.02), (x1, top - 0.02), (x1 - 0.015, top), (x0, top))]
            if prev:
                m0 = Vector((sx * (x0 + x1) / 2, y, (bot + top) / 2))
                for k in range(6):
                    j = (k + 1) % 6
                    m = (Vector(mb.v[row[k]]) + Vector(mb.v[row[j]])) / 2
                    mb.face([prev[k], prev[j], row[j], row[k]], "bogie", outward=m - m0)
            else:
                mb.face(row, "bogie", outward=(0, -1, 0))
            prev = row
        mb.face(prev, "bogie", outward=(0, 1, 0))
        for dy in (-0.21, 0.21):
            # Schraubenfedern mit Tellern und Dämpfer
            c = Vector((sx * (gauge / 2 + 0.32), by + dy, 0.0))
            pts = [c + Vector((0.068 * math.cos(2 * math.pi * k / 12), 0.068 * math.sin(2 * math.pi * k / 12), 0.41 + 0.19 * k / 54)) for k in range(55)]
            path(mb, pts, 0.0125, "steel", 5)
            for z in (0.405, 0.61):
                rod(mb, c + Vector((0, 0, z - 0.012)), c + Vector((0, 0, z + 0.012)), 0.088, "bogie", 14)
        # Motor mit Kühlrippen in der Mitte des Rahmens
        cbox(mb, (sx * (gauge / 2 + 0.33), by, 0.30), (0.15, 0.62, 0.15), "bogie", 0.02)
        for k in range(9):
            cbox(mb, (sx * (gauge / 2 + 0.41), by - 0.26 + 0.065 * k, 0.30), (0.022, 0.018, 0.13), "bogie", 0.004)


def roof_unit(mb, y, w, ln, z0, top, mk, dark, fans=0):
    """Dachgerät: gefaster Kasten mit Deckelfugen, seitlichen Lamellen und Lüftern."""
    cbox(mb, (0.0, y, (z0 + top) / 2), (w, ln, top - z0), mk, 0.03)
    n = max(1, round(ln / 0.95))
    for k in range(1, n):
        yy = y - ln / 2 + ln * k / n
        cbox(mb, (0.0, yy, top + 0.002), (w - 0.10, 0.012, 0.008), dark, 0.002)
    for sx in (-1, 1):
        for k in range(n):
            yy = y - ln / 2 + ln * (k + 0.5) / n
            h = top - z0
            if h > 0.08:
                cbox(mb, (sx * w / 2, yy, z0 + h * 0.45), (0.012, ln / n * 0.6, h * 0.35), dark, 0.003)
    for k in range(fans):
        yy = y - ln / 2 + ln * (k + 0.5) / fans
        for i in range(3):
            r = 0.24 - 0.07 * i
            c = Vector((0.0, yy, top))
            pts = [c + Vector((r * math.cos(2 * math.pi * q / 24), r * math.sin(2 * math.pi * q / 24), 0.012)) for q in range(25)]
            path(mb, pts, 0.007, dark, 4)
        rod(mb, (0.0, yy, top - 0.01), (0.0, yy, top + 0.008), 0.245, dark, 24)
