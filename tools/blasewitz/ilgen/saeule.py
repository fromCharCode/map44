"""Korinthische Säulen und Pilaster der Villa Ilgen: attische Basis, kannelierter Schaft, Kompositkapitell mit zwei Blattreihen, Eierstab, Schnecken und Abakus."""
from netz import *  # noqa: F401,F403

R0, R1 = 0.225, 0.187          # Halbmesser des Schafts unten und oben
KAP = 0.52                     # Höhe des Kapitells samt Halsring
_zw = {}


def _schaft(n, mat, h, stufe, farbe):
    """24 Kanneluren mit Stegen; oben und unten laufen sie rund aus. h: Höhe über der Basis"""
    if stufe:
        seg = 16 if stufe == 1 else 6
        y = [0, 0.4, 1.0] if stufe == 1 else [0, 1]
        return drehk(n, mat, (0, 0, 0), [(R0 + (R1 - R0) * f ** 1.6, 0.30 + (h - 0.30) * f) for f in y], seg, farbe=farbe, knick=80)
    k = 24
    w = TAU / k
    # Punkte einer Teilung: Steg, dann Kehle
    t = np.array([-0.36, -0.21, 0.0, 0.21, 0.36]) * w
    tief = np.array([0.0, 0.66, 1.0, 0.66, 0.0])
    A = np.concatenate([t + w * i for i in range(k)])
    D = np.tile(tief, k)
    y0, y1 = 0.30, h
    Y = [y0, y0 + 0.030, y0 + 0.055, y0 + 0.078, y0 + 0.12, y0 + (h - y0) * 0.45, y1 - 0.12, y1 - 0.078, y1 - 0.055, y1]
    T = [0, 0, 0, 0.75, 1, 1, 1, 0.75, 0, 0]
    G = []
    for y, q in zip(Y, T):
        f = (y - y0) / (y1 - y0)
        r = R0 + (R1 - R0) * f ** 1.6 + (0.014 if y < y0 + 0.031 else 0) + (0.008 if y > y1 - 0.03 else 0)
        rr = r - 0.020 * q * D * (r / R0)
        G.append(np.c_[rr * np.cos(A), np.full(len(A), y), -rr * np.sin(A)])
    gitter(n, mat, G, farbe, True, 30.0, flip=1.0, uv=np.stack(np.meshgrid(np.r_[A, A[0] + TAU] * R0, Y), 2))


def _basis(n, mat, stufe, farbe):
    if stufe == 2:
        return drehk(n, mat, (0, 0, 0), [(0.33, 0), (R0 + 0.02, 0.28)], 6, farbe=farbe)
    p = 0.315
    n.quader(mat, (0, 0.035, 0), (2 * p, 0.07, 2 * p), farbe=farbe, ohne=("-y",))
    w = lambda r, a, b, d, k: [(r + d * math.sin(math.pi * i / k), a + (b - a) * (1 - math.cos(math.pi * i / k)) / 2) for i in range(k + 1)]     # noqa: E731
    k = 5 if stufe == 0 else 2
    prof = [(0.255, 0.07)] + w(0.262, 0.07, 0.15, 0.046, k) + [(0.262, 0.162), (0.243, 0.175), (0.237, 0.195), (0.246, 0.212)] + w(0.250, 0.218, 0.275, 0.026, max(k - 2, 2)) + [(0.244, 0.285), (0.238, 0.30), (R0, 0.30)]
    drehk(n, mat, (0, 0, 0), prof if stufe == 0 else prof[::2] + prof[-1:], 22 if stufe == 0 else 14, farbe=farbe, knick=45)


def _seite(n, mat, R, w, h, stufe, farbe, tief):
    """Eine Ansicht des Kompositkapitells: zwei Schnecken, Eierstab dazwischen, Akanthusblatt über jeder Schnecke, Blume am Abakus.
    R: Ebene durch die Säulenmitte, w: halber Abakus, tief: Abstand der Ansicht von dieser Ebene"""
    r, ym = 0.074, 0.685 * h
    for s in (-1, 1):
        k = math.radians(8) * s                            # die Ansicht dreht sich zur Ecke hin
        ex, a = R.u * math.cos(k) - R.a * math.sin(k), R.a * math.cos(k) + R.u * math.sin(k)
        Q = Rahmen(R.p(s * (w - 0.113), ym, -tief), ex)
        Q.u, Q.a = ex, a
        k = 12 if stufe == 0 else 6
        um = [(r * math.cos(b), r * math.sin(b)) for b in np.arange(k) * TAU / k]
        scheibe(n, mat, Q, um, 0.095, 0.095, farbe)         # Körper der Schnecke
        if stufe:
            continue
        P = spirale((0, 0), r - 0.008, math.pi / 2 + s * 0.15, -s * 2.1, 0.17, 19)
        rundstab(n, mat, [Q.p(x, y, -0.006 - 0.012 * i / 19) for i, (x, y) in enumerate(P)], np.linspace(0.0125, 0.0060, 19), 3, farbe, 1.6, a, False)
        ellips(n, mat, Q.p(0, 0, 0), ex * 0.012, UP * 0.012, a * 0.030, 5, 2, True, farbe)
        # Blatt über der Schnecke, von der Mitte zur Ecke
        akanthus(n, mat, R.p(s * 0.055, 0.815 * h, -(tief - 0.050)), UP * s, R.u * s + UP * 0.06 + R.a * 0.22, R.a, 0.225, 0.085, 0.30, 3, 0.012, 7, 5, farbe, rueck=False)
    if stufe:
        return
    x = w - 0.105 - r + 0.010
    ranke(n, mat, R, [(-x - 0.03, ym + r - 0.010), (-x * 0.4, ym + r - 0.020), (x * 0.4, ym + r - 0.020), (x + 0.03, ym + r - 0.010)], 0.011, 0.0, -(tief - 0.036), 4, 1.0, farbe, False)
    for i in range(4):
        ellips(n, mat, R.p((i - 1.5) * x * 0.52, ym + 0.016, -(tief - 0.060)), R.u * x * 0.22, UP * 0.040, R.a * 0.034, 6, 3, True, farbe)
    rosette(n, mat, R, 0, 0.915 * h, 0.046, -(w * 0.80 - 0.005), 0.040, 4, farbe)


def _abakus(n, mat, w, h, stufe, farbe):
    """Deckplatte mit eingezogenen Seiten und gestutzten Ecken"""
    k = 6 if stufe == 0 else 3 if stufe == 1 else 2
    um = []
    for q in range(4):
        c, s = [(1, 0), (0, -1), (-1, 0), (0, 1)][q]          # Außenrichtung x, z
        for f in np.linspace(-1, 1, k):
            d = w * (0.76 + 0.24 * f * f) if stufe < 2 else w
            x = f * w * 0.92
            um.append((c * d - s * x * 1.0, s * d + c * x))
    um = np.array(um)
    um = um[np.argsort(np.arctan2(-um[:, 1], um[:, 0]))]
    prof = [(0.86, 0.885), (0.90, 0.915), (0.90, 0.945), (0.95, 0.955), (1.0, 0.975), (1.0, 1.0)] if stufe == 0 else [(0.9, 0.89), (1.0, 1.0)]
    G = [np.c_[um[:, 0] * f, np.full(len(um), y * h), um[:, 1] * f] for f, y in prof]
    G = [np.c_[um[:, 0] * 0.5, np.full(len(um), prof[0][1] * h), um[:, 1] * 0.5]] + G
    gitter(n, mat, G, farbe, True, 34.0)
    n.vieleck(mat, [(x, h, z) for x, z in um], farbe, None, UP)


def kapitell(n, mat, stufe, farbe, w=0.305):
    """Fuß bei y = 0 (Halsring), Höhe KAP"""
    h = KAP
    r = R1
    glocke = [(r + 0.004, -0.012), (r + 0.030, 0.004), (r + 0.036, 0.016), (r + 0.026, 0.030), (r - 0.004, 0.036), (r - 0.014, 0.05), (r - 0.012, 0.42 * h), (r + 0.012, 0.50 * h), (r + 0.026, 0.53 * h), (r + 0.026, 0.565 * h),
              (r + 0.010, 0.58 * h), (r + 0.030, 0.64 * h), (r + 0.044, 0.74 * h), (r + 0.046, 0.88 * h)]
    drehk(n, mat, (0, 0, 0), glocke if stufe == 0 else [glocke[0], glocke[2], glocke[5], glocke[6], glocke[9], glocke[-1]] if stufe == 1 else [(r, 0), (1.12 * w, h)], (16, 12, 6)[stufe], farbe=farbe, knick=50)
    if stufe == 2:
        return
    _abakus(n, mat, w, h, stufe, farbe)
    for reihe, (l, b, y, roll, aus) in enumerate(((0.185, 0.135, 0.034, 0.90, 0.000), (0.300, 0.130, 0.040, 0.86, 0.000))):
        for i in range(8):
            a = TAU * (i + 0.5 * (1 - reihe)) / 8
            d = v(math.cos(a), 0, -math.sin(a))
            q = v(math.sin(a), 0, math.cos(a))
            o = d * (r - 0.012 + aus) + UP * y
            if stufe == 0:
                akanthus(n, mat, o, q, UP + d * (0.10 if reihe else 0.20), d, l, b, roll, 3, 0.012, 9, 5, farbe)
            else:
                g = np.array([[o - q * b / 2, o - q * b / 2 + UP * l * 0.6 + d * 0.045, o + UP * l * 0.80 + d * 0.105], [o + d * 0.02, o + UP * l * 0.6 + d * 0.065, o + UP * l * 0.80 + d * 0.105], [o + q * b / 2, o + q * b / 2 + UP * l * 0.6 + d * 0.045, o + UP * l * 0.80 + d * 0.105]])
                gitter(n, mat, g[:, :2 + 1], farbe, False, 70, aussen=o - d)
    for q in range(4):
        c, s = [(1, 0), (0, -1), (-1, 0), (0, 1)][q]
        _seite(n, mat, Rahmen(v(0, 0, 0), v(-s, 0, c)), w, h, stufe, farbe, r + 0.086)


def saeule(n, ort, h, stufe=0, mat="Sandstein", basis=None, farbe=st(0.42, 0.0)):
    """Säule vom Boden (Plinthe) bis zur Unterkante des Architravs, Gesamthöhe h. basis: anderer Werkstoff der Basis"""
    key = (round(h, 3), stufe, mat, basis)
    if key not in _zw:
        k = Netz()
        _basis(k, basis or mat, stufe, farbe)
        _schaft(k, mat, h - KAP, stufe, farbe)
        q = Netz()
        kapitell(q, mat, stufe, farbe)
        k.fuege(q, None, (0, h - KAP, 0))
        _zw[key] = k
    n.fuege(_zw[key], None, ort)


def pilaster(n, R, x, h, stufe=0, mat="Sandstein", farbe=st(0.40, 0.0), b=0.18, t=0.12):
    """Flacher Pfeiler vor der Wand mit Kapitell gleicher Art. b: halbe Breite, t: Vorsprung"""
    if stufe == 2:
        return block(n, mat, R, x - b, x + b, 0, h, t, farbe)
    yk = h - KAP
    block(n, mat, R, x - b, x + b, 0.26, yk, t, farbe, ohne="uo")
    # Basis: Plinthe und zwei Wülste umlaufen den Schaft
    um = [(x - b, 0), (x - b, t), (x + b, t), (x + b, 0)]
    prof = [(0.08, 0), (0.08, 0.07), (0.055, 0.075), (0.066, 0.11), (0.050, 0.145), (0.028, 0.155), (0.022, 0.185), (0.032, 0.205), (0.044, 0.225), (0.030, 0.25), (0.012, 0.262), (0.0, 0.27)]
    _umlauf(n, mat, R, um, prof if stufe == 0 else [prof[i] for i in (0, 1, 3, 5, 8, 11)], farbe)
    _umlauf(n, mat, R, um, [(0.0, yk - 0.004), (0.020, yk + 0.006), (0.026, yk + 0.02), (0.018, yk + 0.034), (0.0, yk + 0.042)] if stufe == 0 else [(0, yk), (0.024, yk + 0.02), (0, yk + 0.042)], farbe)
    w, y = 0.275, yk
    um = [(x - b + 0.012, 0), (x - b + 0.012, t - 0.012), (x + b - 0.012, t - 0.012), (x + b - 0.012, 0)]
    _umlauf(n, mat, R, um, [(0, y + 0.04), (0.0, y + 0.5 * KAP), (0.02, y + 0.72 * KAP), (0.05, y + 0.89 * KAP)], farbe)
    um = [(x - w, 0), (x - w * 0.97, t + 0.085), (x - w * 0.45, t + 0.052), (x, t + 0.042), (x + w * 0.45, t + 0.052), (x + w * 0.97, t + 0.085), (x + w, 0)]
    _umlauf(n, mat, R, um, [(-0.06, y + 0.885 * KAP), (-0.03, y + 0.89 * KAP), (-0.025, y + 0.945 * KAP), (0.0, y + 0.975 * KAP), (0.0, y + KAP)], farbe)
    for reihe, (l, br, yy, roll, pl) in enumerate(((0.185, 0.135, 0.034, 0.86, (-0.115, 0.0, 0.115)), (0.300, 0.135, 0.040, 0.80, (-0.165, -0.057, 0.057, 0.165)))):
        for p in pl:
            o = R.p(x + p, y + yy, -(t - 0.012))
            if stufe == 0:
                akanthus(n, mat, o, R.u, UP + R.a * (0.10 if reihe else 0.16), R.a, l, br, roll, 3, 0.012, 10, 5, farbe, rueck=False)
            else:
                g = np.array([[o + R.u * s * br / 2, o + R.u * s * br / 2 + UP * l * 0.6 + R.a * 0.04, o + UP * l * 0.80 + R.a * 0.10] for s in (-1, 0, 1)])
                gitter(n, mat, g, farbe, False, 70, aussen=o - R.a)
        for s in (-1, 1):                                   # Seitenansicht: je ein Blatt
            if stufe == 0:
                akanthus(n, mat, R.p(x + s * (b - 0.012), y + yy, -(t * 0.45)), -R.a * s, UP + R.u * s * 0.12, R.u * s, l, 0.12, roll, 3, 0.011, 8, 5, farbe, rueck=False)
    _seite(n, mat, Rahmen(R.p(x, y), R.u), w + 0.01, KAP, stufe, farbe, t + 0.030)


def _umlauf(n, mat, R, um, prof, farbe, knick=34.0):
    """Profil [(Ausladung, Höhe)] um einen offenen Grundriss [(x längs, vor der Wand)] der Wandebene R"""
    P = np.asarray(um, float)
    d = E(np.diff(P, axis=0))
    q = np.c_[-d[:, 1], d[:, 0]]
    m = np.array([(q[max(i - 1, 0)] + q[min(i, len(q) - 1)]) / (1 + q[max(i - 1, 0)] @ q[min(i, len(q) - 1)]) for i in range(len(P))])
    m[0], m[-1] = (np.sign(m[0][0]) or 1.0, 0.0), (np.sign(m[-1][0]) or 1.0, 0.0)
    G = np.array([[R.p(p[0] + w[0] * a, y, -(p[1] + w[1] * a)) for p, w in zip(P, m)] for a, y in prof])
    gitter(n, mat, G, farbe, False, knick, aussen=R.p(P[:, 0].mean(), prof[0][1] - (0.2 if len(prof) > 2 else 0), 0.3))
