"""Käseglocke auf dem Postplatz: Wartehalle von 1927/28, Grundriss als Vierpass unter einem dreifach gestuften Rundach.

    python kaeseglocke.py

Belege: Grundriss LoD2 (Mitte und Lage der vier Bögen, gemessen aus den Kehlen), Dach DOM1 (Traufe 3,5 m über dem Platz, Halbmesser 5,7 m, Spitze rund 6 m),
Fenster, Türen, Ovale, Treppengeländer und Dachstufen nach frei lizenzierten Fotos von 2007 bis 2025. Nullpunkt: Mitte des Pavillons auf Platzhöhe.
Annahme: Einrichtung innen (Tresen, Tische), die Kellertreppen sind nur angedeutet, weil das Gelände dort nicht ausgeschnitten ist.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, band, dreh, eins, f, flaeche, kreis, np, richtung, ringe, schreibe, v

D, R = 1.77, 2.23            # Abstand der Bogenmitten vom Zentrum und Halbmesser der Bögen
OST = 24.1                   # Achse des Ostbogens (Eingang), 0 = Ost, 90 = Süd
ACHSEN = {"ost": OST, "sued": OST + 90, "west": OST + 180, "nord": OST + 270}
SOCKEL = 0.13                # Höhe der runden Plattenstufe über dem Platz
YD = 3.02                    # Unterkante Decke außen am Wandanschluss
DICK = 0.24
KEHLE = 79.0                 # halber Öffnungswinkel jedes Bogens bis zur Kehle


def rand(phi, zu=0.0):
    """Abstand der Außenwand vom Zentrum in Richtung phi (Grad), zu: Zuschlag nach außen"""
    a = (phi - OST + 45) % 90 - 45
    s = np.sin(np.radians(a)) * D
    return D * np.cos(np.radians(a)) + np.sqrt((R + zu) ** 2 - s * s)


def ort(achse, th, r, y):
    """Punkt am Bogen: th Grad ab Bogenachse, r Halbmesser um die Bogenmitte"""
    m = richtung(achse) * D
    p = m + richtung(achse + th) * r
    return v(p[0], y, p[1])


def bogenwand(n, stufe, achse, loecher):
    """Wand eines Bogens mit Öffnungen. loecher: Listen (th, unten, oben), innen die gleiche Wand mit Laibungen"""
    grob = {0: 13, 1: 9, 2: 5}[stufe]
    th = set(np.linspace(-KEHLE, KEHLE, 2 * grob + 1).round(3))
    for l in loecher:
        th = {t for t in th if not l[0][0] - 0.6 < t < l[-1][0] + 0.6} | {round(float(q[0]), 3) for q in l}
    th = sorted(th)
    y0, y1 = SOCKEL - 0.02, YD
    for a, b in zip(th[:-1], th[1:]):
        lagen = [(y0, y0)]
        for l in loecher:
            for p, q in zip(l[:-1], l[1:]):
                if abs(p[0] - a) < 2e-3 and abs(q[0] - b) < 2e-3:
                    lagen += [("loch", p[1], q[1], p[2], q[2])]
        stuecke, u = [], (y0, y0)
        for l in lagen[1:]:
            stuecke.append((u, (l[1], l[2])))
            u = (l[3], l[4])
        stuecke.append((u, (y1, y1)))
        for (ua, ub), (oa, ob) in stuecke:
            if max(oa - ua, ob - ub) < 1e-3:
                continue
            for r, innen in ((R, False), (R - DICK, True)):
                if innen and stufe:
                    continue
                N = [richtung(achse + t) * (-1 if innen else 1) for t in (a, b, b, a)]
                N = np.array([(q[0], 0, q[1]) for q in N])
                P = [ort(achse, a, r, ua), ort(achse, b, r, ub), ort(achse, b, r, ob), ort(achse, a, r, oa)]
                s = [np.radians(t) * r for t in (a, b, b, a)]
                h = [ua, ub, ob, oa]
                # unter dem Dach heller angestrahlt: Strahler in der Untersicht
                c = np.array([f(0.80 + 0.20 * min(1, (YD - y) / 0.8), 0.18 + 0.27 * (y < 0.45), (0.50 + 0.38 * y / YD) if not innen else 0.95) for y in h])
                k = [0, 1, 2, 3] if innen else [1, 0, 3, 2]
                n.vieleck("Glockenputz" if not innen else "Glockeinnen", [P[i] for i in k], c[k], [(s[i], h[i]) for i in k], N[k])
    for l in loecher:
        if stufe == 2:
            break
        li = R - (DICK if stufe == 0 else 0.12)
        c = f(0.75, 0.25, 0.7)
        for p, q in zip(l[:-1], l[1:]):
            for i, vz in ((1, 1), (2, -1)):
                w = [ort(achse, p[0], li, p[i]), ort(achse, q[0], li, q[i]), ort(achse, q[0], R, q[i]), ort(achse, p[0], R, p[i])]
                n.vieleck("Glockenputz", w if vz < 0 else w[::-1], c)
        for p, vz in ((l[0], -1), (l[-1], 1)):
            if p[2] - p[1] > 0.02:
                w = [ort(achse, p[0], li, p[1]), ort(achse, p[0], R, p[1]), ort(achse, p[0], R, p[2]), ort(achse, p[0], li, p[2])]
                n.vieleck("Glockenputz", w if vz < 0 else w[::-1], c)


def rahmenfeld(n, a, b, y0, y1, breit, tief, stufe, quer=(), hoch=(), spr=0.028, mat="Glockenrahmen"):
    """Ebenes Fensterfeld zwischen den Fußpunkten a und b (von außen gesehen links nach rechts): Rahmen und Sprossen"""
    u = eins(b - a)
    L = float(np.linalg.norm(b - a))
    n_ = np.cross(u, UP)
    m = lambda x, y: a + u * x + UP * (y - a[1])                                             # noqa: E731
    teile = [(L / 2, y0 + breit / 2, L, breit), (L / 2, y1 - breit / 2, L, breit), (breit / 2, (y0 + y1) / 2, breit, y1 - y0 - 2 * breit), (L - breit / 2, (y0 + y1) / 2, breit, y1 - y0 - 2 * breit)]
    teile += [(L / 2, y, L - 2 * breit, spr) for y in quer] + [(x, (y0 + y1) / 2, spr * 1.6, y1 - y0 - 2 * breit) for x in hoch]
    for x, y, b_, h_ in teile:
        if stufe == 0:
            n.quader(mat, m(x, y), (b_, h_, tief), u, UP, f(1, 0.0, 0.75), ("-z",) if False else ())
        else:
            c = m(x, y) + n_ * tief / 2
            n.vieleck(mat, [c - u * b_ / 2 - UP * h_ / 2, c + u * b_ / 2 - UP * h_ / 2, c + u * b_ / 2 + UP * h_ / 2, c - u * b_ / 2 + UP * h_ / 2], f(1, 0.0, 0.75), None, n_)


NR = [0]


def scheibe(n, a, b, y0, y1, stufe, mat=None):
    """Glas. Nah durchsichtig vor dem gebauten Raum (moderne_glas), sonst Scheibe mit gerechnetem Raum (haus_glas, Gastraum)"""
    u, L = eins(b - a), float(np.linalg.norm(b - a))
    P = [a + UP * (y0 - a[1]), b + UP * (y0 - b[1]), b + UP * (y1 - b[1]), a + UP * (y1 - a[1])]
    h = y1 - y0
    if stufe == 0:
        NR[0] += 1
        k = NR[0] % 40 + 1
        n.vieleck(mat or "Glockenglas", P, (1, L / 8, h / 12, 1), [(-L / 2 + 64 * k, 0), (L / 2 + 64 * k, 0), (L / 2 + 64 * k, h), (-L / 2 + 64 * k, h)])
    else:
        n.vieleck("GlasHaus", P, (1, 2 / 16, 0.62, 2.4 / 8), [(-L / 2, -h), (L / 2, -h), (L / 2, 0), (-L / 2, 0)])


def fenstergruppe(n, stufe, achse, t0, t1, y0, y1):
    """Dreiteiliges Fenster, jeder Flügel ein ebenes Feld mit vier Scheiben übereinander"""
    t = np.linspace(t0, t1, 4)
    for i in range(3):
        a, b = ort(achse, t[i + 1], R - 0.10, y0), ort(achse, t[i], R - 0.10, y0)      # von außen gesehen links nach rechts: Winkel fällt
        u = eins(b - a)
        a, b = a + u * 0.012, b - u * 0.012
        h = (y1 - y0 - 0.12) / 4
        rahmenfeld(n, a, b, y0, y1, 0.060, 0.07, stufe, [y0 + 0.06 + h * k for k in (1, 2, 3)])
        scheibe(n, a, b, y0 + 0.02, y1 - 0.02, stufe)
    # Fensterbank aus Blech
    if stufe < 2:
        s = np.linspace(t0 - 1.0, t1 + 1.0, 7)
        band(n, "Glockenrahmen", [ort(achse, q, R + 0.05, y0 - 0.012) for q in s][::-1], [ort(achse, q, R - 0.10, y0 + 0.012) for q in s][::-1], f(0.9, 0, 0.6))
        band(n, "Glockenrahmen", [ort(achse, q, R + 0.05, y0 - 0.045) for q in s][::-1], [ort(achse, q, R + 0.05, y0 - 0.012) for q in s][::-1], f(0.8, 0, 0.5))


def tuerfeld(n, stufe, achse, halb, tuer):
    """Raumhohes Feld in der Bogenachse, darüber die Uhr. tuer: zweiflüglige Glastür, sonst feste Scheibe"""
    y0, yk, y1 = SOCKEL + 0.02, 2.28, 2.86
    a, b = ort(achse, halb, R - 0.13, y0), ort(achse, -halb, R - 0.13, y0)
    L, u = float(np.linalg.norm(b - a)), eins(b - a)
    aus = np.cross(u, UP)
    rahmenfeld(n, a, b, y0, y1, 0.07, 0.09, stufe, [yk], [L / 2] if False else [], 0.07)
    if tuer and stufe < 2:
        rahmenfeld(n, a + u * 0.07, a + u * (L / 2 - 0.004), y0, yk - 0.035, 0.035, 0.05, stufe)
        rahmenfeld(n, a + u * (L / 2 + 0.004), b - u * 0.07, y0, yk - 0.035, 0.035, 0.05, stufe)
    scheibe(n, a + u * 0.05, b - u * 0.05, y0 + 0.04, yk - 0.02, stufe)
    # Mattes Oberlicht mit Zeigeruhr
    P = [a + u * 0.05 + UP * (yk - y0), b - u * 0.05 + UP * (yk - y0), b - u * 0.05 + UP * (y1 - y0 - 0.03), a + u * 0.05 + UP * (y1 - y0 - 0.03)]
    n.vieleck("Uhrglas", P, f(1, 0, 0.55))
    if stufe == 2:
        return
    m = a + u * L / 2 + UP * ((yk + y1) / 2 + 0.01 - y0) + aus * 0.02
    for k in range(12):
        w = k * np.pi / 6
        d = u * np.sin(w) + UP * np.cos(w)
        q = np.cross(aus, d)
        lang, br = (0.055, 0.016) if k % 3 == 0 else (0.035, 0.010)
        c = m + d * 0.19
        n.vieleck("Uhrschwarz", [c - q * br - d * lang, c - q * br + d * lang, c + q * br + d * lang, c + q * br - d * lang], f(1, 0, 0.2), None, aus)
    for w, lang, br in ((np.radians(305), 0.12, 0.013), (np.radians(60), 0.175, 0.009)):
        d = u * np.sin(w) + UP * np.cos(w)
        q = np.cross(aus, d)
        n.vieleck("Uhrschwarz", [m - q * br - d * 0.03, m - q * br * .5 + d * lang, m + q * br * .5 + d * lang, m + q * br - d * 0.03], f(1, 0, 0.2), None, aus)
    if tuer:                                                       # runde weiße Griffplatten, je Flügel eine Hälfte
        for vz in (-1, 1):
            c = a + u * (L / 2) + UP * (1.10 - 0) + aus * 0.05
            w = np.linspace(-np.pi / 2, np.pi / 2, 9)
            for i in range(8):
                p = [c + u * vz * (0.012 + r * np.cos(x)) + UP * r * np.sin(x) for r, x in ((0.13, w[i]), (0.205, w[i]), (0.205, w[i + 1]), (0.13, w[i + 1]))]
                n.vieleck("Glockenrahmen", p if vz > 0 else p[::-1], f(1, 0, 0.7), None, aus, True)


def ovalloch(tm, hb, hh, ym, k=9):
    w = np.linspace(np.pi, 0, k)
    return [(tm + hb * np.cos(x), ym - hh * np.sin(x), ym + hh * np.sin(x)) for x in w]


def glocke(stufe):
    n = Netz()
    Y0, Y1 = 0.90, 2.86
    tuer = 17.0                                                   # halber Winkel des raumhohen Feldes (1,3 m)
    fe = [(24.5, 63.5), (-63.5, -24.5)]
    eck = lambda a, b, u, o, k=4: [(t, u, o) for t in np.linspace(a, b, k)]                   # noqa: E731
    for name in ("ost", "sued", "west"):
        ax = ACHSEN[name]
        bogenwand(n, stufe, ax, [eck(a, b, Y0, Y1) for a, b in fe] + [eck(-tuer, tuer, SOCKEL + 0.0, 2.88, 3)])
        for a, b in fe:
            fenstergruppe(n, stufe, ax, a, b, Y0, Y1)
        tuerfeld(n, stufe, ax, tuer, name == "ost")
    # Nordbogen: zwei Ovale, dazwischen die Nische
    ax = ACHSEN["nord"]
    w = np.linspace(np.pi, 0, 7)
    nische = [(12.0 * np.cos(x), SOCKEL + 0.02, 1.98 + 0.44 * np.sin(x)) for x in w]
    ov = [ovalloch(t, np.degrees(0.31 / R), 0.52, 1.80, 9 if stufe < 2 else 5) for t in (-40, 40)]
    bogenwand(n, stufe, ax, ov + [nische])
    for l in ov:
        P = [ort(ax, t, R - 0.13, o) for t, _, o in l] + [ort(ax, t, R - 0.13, u) for t, u, _ in l[-2:0:-1]]
        P = P[::-1]
        mm = np.mean(P, axis=0)
        aus = eins(v(*np.insert(richtung(ax + l[len(l) // 2][0]), 1, 0)))
        if np.cross(P[1] - P[0], P[2] - P[0]) @ aus < 0:
            P = P[::-1]
        u = np.cross(UP, aus)
        n.vieleck("GlasHaus", P, (1, 2 / 16, 0.45, 2.4 / 8), [((p - mm) @ u, p[1] - 2.35) for p in P], aus)
        if stufe == 0:
            for r0, r1 in ((1.0, 0.90),):
                Q = [mm + (p - mm) * r0 + aus * 0.02 for p in P]
                W = [mm + (p - mm) * r1 + aus * 0.02 for p in P]
                for i in range(len(P)):
                    j = (i + 1) % len(P)
                    n.vieleck("Glockeneisen", [Q[i], Q[j], W[j], W[i]], f(1, 0, 0.3), None, aus)
    a, b = ort(ax, 12.0, R - 0.18, SOCKEL), ort(ax, -12.0, R - 0.18, SOCKEL)
    n.vieleck("Glockenblende", [a, b, b + UP * 2.32, a + UP * 2.32], f(0.7, 0.3, 0.35))
    # Untersicht: Hohlkehle über der Wand, dann bis zur Traufe leicht ansteigend, runde Abschlussleiste
    seg = {0: 96, 1: 64, 2: 40}[stufe]
    phi = np.linspace(0, 360, seg + 1)
    ring = lambda zu, y: [v(*(richtung(p) * rand(p, zu)).tolist()[:1], y, (richtung(p) * rand(p, zu))[1]) for p in phi]          # noqa: E731
    lagen = [ring(0.0, YD - 0.02), ring(0.06, YD + 0.10), ring(0.17, YD + 0.18), ring(0.34, YD + 0.21)] if stufe < 2 else [ring(0.0, YD - 0.02), ring(0.2, YD + 0.18)]
    licht = [0.55, 0.62, 0.70, 0.80] if stufe < 2 else [0.55, 0.7]
    kr = lambda r, y: [v(r * np.cos(np.radians(p)), y, r * np.sin(np.radians(p))) for p in phi]                                    # noqa: E731
    lagen += [kr(4.90, 3.27), kr(5.36, 3.29)] if stufe < 2 else [kr(5.36, 3.29)]
    licht += [0.95, 0.80] if stufe < 2 else [0.85]
    for i in range(len(lagen) - 1):
        band(n, "Glockenputz", lagen[i][::-1], lagen[i + 1][::-1], f(0.82, 0.10, licht[i]), f(0.86, 0.10, licht[i + 1]))
    if stufe < 2:
        ringe(n, "Glockenputz", [(5.36, 3.29), (5.36, 3.34), (5.46, 3.345), (5.46, 3.40), (5.55, 3.405)], seg, [f(0.85, 0.15, 0.5)] * 5)
        ringe(n, "Glockenblech", [(5.55, 3.395), (5.66, 3.40), (5.71, 3.44), (5.70, 3.50), (5.62, 3.525)], seg, [f(0.9, 0.5, 0.0)] * 5)
    else:
        ringe(n, "Glockenblech", [(5.36, 3.29), (5.71, 3.42), (5.62, 3.525)], seg, [f(0.9, 0.4, 0.2), f(0.9, 0.5), f(1, 0.4)])
    # Dach in drei Stufen, jede leicht nach innen geschwungen, unter jeder ein zurückgesetzter dunkler Streifen
    dach = [[(5.62, 3.525), (4.7, 3.625), (3.7, 3.80), (2.80, 4.02)], [(2.96, 4.13), (2.94, 4.17), (2.35, 4.32), (1.75, 4.53), (1.12, 4.82)], [(1.27, 4.92), (1.25, 4.96), (0.85, 5.13), (0.42, 5.40), (0.10, 5.68)]]
    falze = [58, 44, 22]
    for k, prof in enumerate(dach):
        s = {0: (falze[k] * (2 if k < 2 else 2)), 1: 48, 2: 28}[stufe]
        ringe(n, "Glockenblech", prof if stufe < 2 else [prof[0], prof[len(prof) // 2], prof[-1]], s, [f(0.78 if (i == 0 and k) else 1.0, 0.35 + 0.1 * (i == 0)) for i in range(len(prof))])
        if k < 2:
            r0, y0 = prof[-1]
            r1, y1 = dach[k + 1][0]
            ringe(n, "Glockenblech", [(r0, y0 - 0.02), (r0, y1 + 0.02)], s, [f(0.35, 0.7), f(0.28, 0.8)])
            ringe(n, "Glockenblech", [(r0, y1 + 0.015), (r1, y1)], s, [f(0.35, 0.7), f(0.6, 0.6)])
        if stufe == 0:                                                 # Stehfalze: 3 cm hohe Grate
            for i in range(falze[k]):
                w = i * 360 / falze[k]
                d = richtung(w)
                q = v(-d[1], 0, d[0])
                ab = 1 if k else 0
                P = [v(d[0] * r, y, d[1] * r) for r, y in prof[ab:]]
                if k == 2:
                    P = P[:-1] if i % 2 else P
                for A, B in zip(P[:-1], P[1:]):
                    t = eins(B - A)
                    h = eins(np.cross(q, t)) if np.cross(q, t)[1] > 0 else -eins(np.cross(q, t))
                    for vz in (-1, 1):
                        w4 = [A + q * vz * 0.012, B + q * vz * 0.012, B + h * 0.032, A + h * 0.032]
                        nn = eins(q * vz + h * 0.4)
                        if np.cross(w4[1] - w4[0], w4[2] - w4[0]) @ nn < 0:
                            w4 = w4[::-1]
                        n.vieleck("Glockenblech", w4, f(0.95, 0.45), None, nn)
        elif stufe == 1:                                               # Mittelstufe: Falze als dunklere schmale Dreiecke
            for i in range(0, falze[k]):
                w = i * 360 / falze[k]
                d = richtung(w)
                q = v(-d[1], 0, d[0])
                ab = 1 if k else 0
                (r0, y0), (r1, y1) = prof[ab], prof[-1]
                for (ra, ya), (rb, yb) in zip(prof[ab:-1], prof[ab + 1:]):
                    A, B = v(d[0] * ra, ya + 0.025, d[1] * ra), v(d[0] * rb, yb + 0.025, d[1] * rb)
                    n.vieleck("Glockenblech", [A - q * 0.014, A + q * 0.014, B + q * 0.014, B - q * 0.014][::-1], f(0.55, 0.7), None, None)
    dreh(n, "Glockenblech", (0, 0), [(0.16, 5.62), (0.15, 5.70), (0.09, 5.76), (0.055, 5.90), (0.0, 6.06)], {0: 14, 1: 8, 2: 5}[stufe], f(0.95, 0.4))
    # Strahler in der Untersicht
    if stufe < 2:
        for i in range(12):
            w = OST + 15 + i * 30
            d = richtung(w)
            m = v(d[0] * 4.72, 3.245, d[1] * 4.72)
            t = np.linspace(0, 2 * np.pi, (12 if stufe == 0 else 6) + 1)[:-1]
            n.vieleck("Glockenlampe", [m + v(0.085 * np.cos(x), 0, 0.085 * np.sin(x)) for x in t], (1.0, 0.80, 0.55, 1.0), None, v(0, -1, 0))
            if stufe == 0:
                dreh(n, "Glockenrahmen", (m[0], m[2]), [(0.085, 3.245), (0.12, 3.243), (0.125, 3.28)], 12, f(1, 0, 0.9))
    # runde Plattenstufe: ein Kranz Platten, dahinter das Feld bis an die Wand
    seg = {0: 72, 1: 48, 2: 28}[stufe]
    ringe(n, "Glockenstufe", [(5.18, -0.12), (5.18, SOCKEL - 0.012), (5.168, SOCKEL)], seg, [f(0.7, 0.6, 0.1), f(1, 0.35, 0.25), f(1, 0.3, 0.3)])
    pit = [(-62.0, -4.0), (-128.0, -70.0)]                           # Treppenschächte als Winkelbereiche um das Zentrum
    ecken = sorted(set(np.linspace(0, 360, seg + 1).round(3)) | {round(p % 360, 3) for q in pit for p in q})
    for a, b in zip(ecken[:-1], ecken[1:]):
        m = (a + b) / 2
        im = any((q[0] % 360) < m < (q[1] % 360) for q in pit)
        aussen = 5.168
        innen = 4.86 if im else None
        for (ra0, rb0, ra1, rb1, y, mat, c) in ([(4.86, 4.86, aussen, aussen, SOCKEL, "Glockenstufe", f(1, 0.3, 0.3)), (rand(a) - 0.05, rand(b) - 0.05, 4.86, 4.86, 0.015, "Schacht", f(0.12, 0.9, 0.02))] if im else
                                                [(rand(a) - 0.05, rand(b) - 0.05, aussen, aussen, SOCKEL, "Glockenstufe", f(1, 0.3, 0.42))]):
            da, db = richtung(a), richtung(b)
            flaeche(n, mat, [da * ra0, db * rb0, db * rb1, da * ra1], y, c)
        if im and stufe < 2:
            da, db = richtung(a), richtung(b)
            n.vieleck("Glockenstufe", [v(da[0] * 4.86, 0.0, da[1] * 4.86), v(db[0] * 4.86, 0.0, db[1] * 4.86), v(db[0] * 4.86, SOCKEL, db[1] * 4.86), v(da[0] * 4.86, SOCKEL, da[1] * 4.86)][::-1], f(0.5, 0.6))
    # Treppengeländer aus Schmiedeeisen: Handlauf, Fußholm, Stäbe, am Anfang eine Volute
    if stufe < 2:
        for (a, b), start in ((pit[0], 1), (pit[1], 0)):
            w = np.linspace(a, b, 15)
            P = np.array([v(np.cos(np.radians(x)) * 4.95, SOCKEL + 0.96, np.sin(np.radians(x)) * 4.95) for x in w])
            anf, ende = (w[-1], w[0]) if start else (w[0], w[-1])
            quer = [v(np.cos(np.radians(ende)) * r, SOCKEL + 0.96, np.sin(np.radians(ende)) * r) for r in (4.95, rand(ende) + 0.02)]
            for y, r in ((0.96, 0.024), (0.12, 0.014), (0.80, 0.012)):
                q = P.copy()
                q[:, 1] = SOCKEL + y
                n.rohr("Glockeneisen", q, r, 8 if stufe == 0 else 4, farbe=f(1, 0.4, 0.2))
                g = np.array(quer)
                g[:, 1] = SOCKEL + y
                n.rohr("Glockeneisen", g, r, 8 if stufe == 0 else 4, farbe=f(1, 0.4, 0.2))
            zahl = 34
            for i in range(zahl + 1):
                x = np.radians(a + (b - a) * i / zahl)
                dick = 0.02 if i % 8 == 0 else 0.009
                p = v(np.cos(x) * 4.95, 0, np.sin(x) * 4.95)
                n.quader("Glockeneisen", p + UP * (SOCKEL + 0.48), (dick * 2, 0.96, dick * 2), v(np.cos(x), 0, np.sin(x)), UP, f(0.9, 0.4, 0.15), ("+y", "-y"))
            for i in range(8):
                p = quer[0] + (quer[1] - quer[0]) * (i + 1) / 9
                n.quader("Glockeneisen", v(p[0], SOCKEL + 0.48, p[2]), (0.018, 0.96, 0.018), (1, 0, 0), UP, f(0.9, 0.4, 0.15), ("+y", "-y"))
            if stufe == 0:
                x = np.radians(anf)
                rad, tan = v(np.cos(x), 0, np.sin(x)), v(-np.sin(x), 0, np.cos(x)) * (1 if start else -1)
                s = np.linspace(0, 1.6 * np.pi, 14)
                m = v(np.cos(x) * 4.95, SOCKEL + 0.96 - 0.11, np.sin(x) * 4.95)
                n.rohr("Glockeneisen", [m + tan * np.sin(q) * (0.11 - 0.014 * q) + UP * np.cos(q) * (0.11 - 0.014 * q) for q in s], 0.017, 7, farbe=f(1, 0.4, 0.2))
    if stufe == 0:
        einrichtung(n)
    return n


def einrichtung(n):
    """Kaffeeausschank: Boden, Decke mit Leuchtring, Tresen im Norden, Regal, drei Stehtische"""
    seg = 48
    phi = np.linspace(0, 360, seg + 1)
    for a, b in zip(phi[:-1], phi[1:]):
        da, db = richtung(a), richtung(b)
        ra, rb = rand(a, -DICK), rand(b, -DICK)
        flaeche(n, "Glockenboden", [(0, 0), da * ra, db * rb], SOCKEL + 0.02, f(0.75, 0.4, 0.55))
        flaeche(n, "Glockeinnen", [(0, 0), da * ra, db * rb], YD - 0.02, f(0.9, 0.0, 1.0), True)
    dreh(n, "Glockenlampe", (0, 0), [(0.95, 2.86), (1.05, 2.82), (1.15, 2.86), (1.15, 2.94), (0.95, 2.94), (0.95, 2.86)], 32, (1.0, 0.86, 0.66, 1.0))
    ax = ACHSEN["nord"]
    w = np.linspace(-78, 78, 13)
    m = richtung(ax) * 1.55
    P = lambda r, y: [v(m[0] + r * np.cos(np.radians(ax + x)), y, m[1] + r * np.sin(np.radians(ax + x))) for x in w]            # noqa: E731
    # Tresen: Bogen, der sich zum Gastraum öffnet
    m = richtung(ax) * 2.35
    w = np.linspace(180 - 62, 180 + 62, 13)
    band(n, "Glockenholz", P(1.75, SOCKEL + 0.02)[::-1], P(1.75, 1.18)[::-1], f(0.6, 0.4, 0.6), f(1, 0.3, 0.8))
    band(n, "Glockenrahmen", P(1.80, 1.18)[::-1], P(1.80, 1.23)[::-1], f(1, 0.2, 0.8))
    band(n, "Glockenrahmen", P(1.80, 1.23)[::-1], P(1.25, 1.23)[::-1], f(1, 0.2, 0.9))
    band(n, "Glockenholz", P(1.25, SOCKEL + 0.02), P(1.25, 1.23), f(0.4, 0.4, 0.3))
    # Aufsatz der Kuchentheke und Maschine
    c = richtung(ax + 180 - 18) * 1.52 + m
    t = richtung(ax + 90)
    n.quader("Glockeneisen", v(c[0], 1.43, c[1]), (0.72, 0.40, 0.42), v(t[0], 0, t[1]), UP, f(1, 0.2, 0.7))
    c = richtung(ax + 180 + 26) * 1.52 + m
    n.quader("Glockenrahmen", v(c[0], 1.40, c[1]), (0.95, 0.34, 0.40), v(t[0], 0, t[1]), UP, f(1, 0.1, 0.9))
    for i, (wi, r) in enumerate(((OST + 45, 2.25), (OST + 135, 2.25), (OST + 95, 2.75), (OST + 178, 2.7))):
        d = richtung(wi) * r
        dreh(n, "Glockeneisen", d, [(0.24, SOCKEL + 0.02), (0.22, SOCKEL + 0.05), (0.03, SOCKEL + 0.07), (0.03, 0.86)], 10, f(0.8, 0.3, 0.4))
        dreh(n, "Glockenholz", d, [(0.0, 0.86), (0.33, 0.86), (0.34, 0.89), (0.0, 0.89)], 16, f(1, 0.2, 0.8))
        for s in range(2):
            q = d + richtung(wi + 70 + 160 * s) * 0.62
            dreh(n, "Glockenholz", q, [(0.17, 0.52), (0.19, 0.56), (0.0, 0.57)], 10, f(0.9, 0.3, 0.6))
            dreh(n, "Glockeneisen", q, [(0.16, SOCKEL + 0.02), (0.02, SOCKEL + 0.05), (0.02, 0.52)], 8, f(0.7, 0.3, 0.3))


def kollision():
    n = Netz()
    phi = np.linspace(0, 360, 33)
    for a, b in zip(phi[:-1], phi[1:]):
        da, db = richtung(a), richtung(b)
        ra, rb = rand(a), rand(b)
        n.vieleck("K", [v(db[0] * rb, 0, db[1] * rb), v(da[0] * ra, 0, da[1] * ra), v(da[0] * ra, 3.0, da[1] * ra), v(db[0] * rb, 3.0, db[1] * rb)])
        n.vieleck("K", [v(da[0] * 5.7, 3.45, da[1] * 5.7), v(db[0] * 5.7, 3.45, db[1] * 5.7), v(0, 5.6, 0)][::-1])
        flaeche(n, "K", [da * ra * 0.9, db * rb * 0.9, db * 5.17, da * 5.17], SOCKEL, f())
        n.vieleck("K", [v(db[0] * 5.17, -0.2, db[1] * 5.17), v(da[0] * 5.17, -0.2, da[1] * 5.17), v(da[0] * 5.17, SOCKEL, da[1] * 5.17), v(db[0] * 5.17, SOCKEL, db[1] * 5.17)])
    for a, b in ((-62, -4), (-128, -70)):
        w = np.linspace(a, b, 7)
        for p, q in zip(w[:-1], w[1:]):
            d, e = richtung(p) * 4.95, richtung(q) * 4.95
            n.vieleck("K", [v(e[0], 0, e[1]), v(d[0], 0, d[1]), v(d[0], 1.1, d[1]), v(e[0], 1.1, e[1])])
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "kaeseglocke.glb"), {"kaeseglocke_nah": glocke(0), "kaeseglocke_mittel": glocke(1), "kaeseglocke_fern": glocke(2), "kaeseglocke_kollision": kollision()})
