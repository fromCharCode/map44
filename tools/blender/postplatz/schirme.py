"""Kaffeegarten an der Käseglocke: zwölf große weiße Schirme als geschlossenes Feld, fünf einzelne, Tische, Stühle und Pflanzkübel.

    python schirme.py

Belege: Lage und Größe der Schirme aus dem Orthophoto 2025/26 (um die Kippung berichtigt), Form und Kübel nach frei lizenzierten Fotos. Nullpunkt: Mitte der
Käseglocke. Annahme: Zahl und Stellung der Tische und Stühle.
"""
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, dreh, eins, f, np, schreibe, v

M = np.array([180.34, -71.6])
U, V = np.array([0.985, 0.171]), np.array([-0.171, 0.985])
FELD = np.array([196.9, -70.9]) - M
GROSS = [(173.5, -80.2), (168.4, -77.1)]
KLEIN = [(177.9, -80.4), (181.5, -80.0), (185.1, -78.6)]
KUEBEL = [(172.2, -68.0), (170.6, -71.4), (171.0, -74.6), (187.0, -65.9), (175.0, -65.6), (206.6, -72.6), (205.4, -66.4), (187.4, -81.4), (196.0, -79.6), (204.6, -78.2)]


def schirm(n, m, u, b, stufe, hoch=2.45):
    """Quadratischer Mastschirm: vier leicht durchhängende Bahnen, Volant, Mast und Fuß"""
    q = np.array([-u[1], u[0]])
    P = lambda x, z, y: v(m[0] + u[0] * x + q[0] * z, y, m[1] + u[1] * x + q[1] * z)              # noqa: E731
    h = b / 2
    ecken = [(-h, -h), (h, -h), (h, h), (-h, h)]
    spitze = hoch + b * 0.20
    for i in range(4):
        a, e = np.array(ecken[i]), np.array(ecken[(i + 1) % 4])
        aus = (a + e) / 2 / h
        nn = eins(v(u[0] * aus[0] + q[0] * aus[1], 1.6, u[1] * aus[0] + q[1] * aus[1]))
        teile = 3 if stufe == 0 else 1
        for k in range(teile):
            r0, r1 = 1 - k / teile, 1 - (k + 1) / teile
            y = lambda r: hoch + (spitze - hoch) * (1 - r) - (0.07 * np.sin(np.pi * r) if stufe == 0 else 0)           # noqa: E731
            p = [P(*(a * r0), y(r0)), P(*(e * r0), y(r0)), P(*(e * r1), y(r1)), P(*(a * r1), y(r1))]
            if r1 < 1e-6:
                p = p[:3]
            if np.cross(p[1] - p[0], p[2] - p[0]) @ nn < 0:
                p = p[::-1]
            n.vieleck("Schirmtuch", p, (1, 0, 0, 0.5), None, nn)
        if stufe < 2:
            p = [P(*a, hoch - 0.16), P(*e, hoch - 0.16), P(*e, hoch), P(*a, hoch)]
            n.vieleck("Schirmtuch", p, (1, 0, 0, 0.5), None, v(u[0] * aus[0] + q[0] * aus[1], 0, u[1] * aus[0] + q[1] * aus[1]))
            n.rohr("Banksitz", [P(*(a * 0.97), hoch + 0.0), P(0, 0, spitze - 0.12)], 0.014, 4, enden=False, farbe=f())
    if stufe < 2:
        dreh(n, "Banksitz", m, [(0.035, 0.05), (0.035, spitze - 0.02), (0.05, spitze + 0.03), (0.0, spitze + 0.10)], 8 if stufe == 0 else 5, f())
        n.quader("Kuebel", v(m[0], 0.05, m[1]), (0.9, 0.10, 0.9), v(u[0], 0, u[1]), UP, f(0.8, 0.4))


def sitzgruppe(n, m, dreh_, zahl, stufe):
    dreh(n, "Glockeneisen", m, [(0.22, 0.0), (0.20, 0.03), (0.03, 0.05), (0.03, 0.71)], 8 if stufe == 0 else 5, f(0.8, 0.3))
    dreh(n, "Tischplatte", m, [(0.0, 0.71), (0.37, 0.71), (0.38, 0.735), (0.0, 0.74)], 14 if stufe == 0 else 7, f(1, 0.2))
    for i in range(zahl):
        w = dreh_ + i * 2 * np.pi / zahl
        d = np.array([np.cos(w), np.sin(w)])
        c = m + d * 0.66
        ux, uz = v(-d[1], 0, d[0]), v(d[0], 0, d[1])
        n.quader("Geflecht", v(c[0], 0.44, c[1]), (0.46, 0.05, 0.44), ux, UP, f(0.9, 0.3))
        r = c + d * 0.22
        n.quader("Geflecht", v(r[0], 0.66, r[1]), (0.46, 0.42, 0.035), ux, eins(UP + uz * 0.18), f(0.95, 0.3))
        if stufe == 0:
            for a in (-1, 1):
                for b in (-1, 1):
                    n.quader("Glockeneisen", v(*(c + np.array([ux[0], ux[2]]) * 0.20 * a + d * 0.19 * b)[[0]], 0.21, (c + np.array([ux[0], ux[2]]) * 0.20 * a + d * 0.19 * b)[1]), (0.025, 0.42, 0.025), ux, UP, f(0.7, 0.3), ("+y", "-y"))
                p = c + np.array([ux[0], ux[2]]) * 0.23 * a
                n.quader("Geflecht", v(p[0], 0.64, p[1]), (0.035, 0.03, 0.40), ux, UP, f(1, 0.3))


def kuebel(n, m, stufe, saat):
    rng = np.random.default_rng(saat)
    n.quader("Kuebel", v(m[0], 0.36, m[1]), (0.62, 0.74, 0.62), v(U[0], 0, U[1]), UP, f(0.85, 0.35))
    # Pflanze: schmale gebogene Blätter als Dreiecke in der Nähe, sonst ein Busch
    if stufe == 0:
        for i in range(46):
            w, l = rng.uniform(0, 2 * np.pi), rng.uniform(0.45, 0.80)
            d, s = v(np.cos(w), 0, np.sin(w)), v(-np.sin(w), 0, np.cos(w)) * 0.022
            a = v(m[0], 0.72, m[1]) + d * rng.uniform(0.02, 0.20)
            k = a + d * l * 0.30 + UP * l * rng.uniform(0.55, 0.85)
            e = k + d * l * 0.38 - UP * l * rng.uniform(0.0, 0.25)
            nn = eins(UP + d * 0.4)
            c = f(rng.uniform(0.6, 1.0))
            n.vieleck("Laubkuebel", [a - s, a + s, k + s, k - s], c, None, nn, True)
            n.vieleck("Laubkuebel", [k - s, k + s, e], c, None, nn, True)
    else:
        dreh(n, "Laubkuebel", m, [(0.26, 0.70), (0.42, 0.95), (0.34, 1.18), (0.0, 1.30)], 7, f(0.8))


def garten(stufe):
    n = Netz()
    for i in range(4):
        for j in range(3):
            m = FELD + U * (i - 1.5) * 4.23 + V * (j - 1) * 4.15
            schirm(n, m, U, 4.08, stufe)
            if stufe < 2:
                for k, (a, b) in enumerate(((-1.05, -1.0), (1.05, -0.9), (-0.95, 1.0), (1.0, 1.05))):
                    sitzgruppe(n, m + U * a + V * b, 0.4 + 0.7 * k + i, 3 if (i + j + k) % 3 else 2, stufe)
    for k, p in enumerate(GROSS):
        m = np.array(p) - M
        schirm(n, m, U, 4.0, stufe, 2.5)
        if stufe < 2:
            for a, b in ((-1.0, -0.9), (1.0, 0.9), (0.9, -1.0)):
                sitzgruppe(n, m + U * a + V * b, 1.1 * k + a, 3, stufe)
    for k, p in enumerate(KLEIN):
        m = np.array(p) - M
        schirm(n, m, U, 2.6, stufe, 2.3)
        if stufe < 2:
            sitzgruppe(n, m + V * -0.75, 0.5 * k, 3, stufe)
    for k, p in enumerate(KUEBEL):
        kuebel(n, np.array(p) - M, stufe, k)
    return n


def kollision():
    n = Netz()
    for i in range(4):
        for j in range(3):
            m = FELD + U * (i - 1.5) * 4.23 + V * (j - 1) * 4.15
            n.quader("K", v(m[0], 1.2, m[1]), (0.12, 2.4, 0.12))
            for a, b in ((-1.05, -1.0), (1.05, -0.9), (-0.95, 1.0), (1.0, 1.05)):
                q = m + U * a + V * b
                n.quader("K", v(q[0], 0.37, q[1]), (0.6, 0.74, 0.6))
    for p in KUEBEL:
        q = np.array(p) - M
        n.quader("K", v(q[0], 0.36, q[1]), (0.62, 0.74, 0.62))
    for p in GROSS + KLEIN:
        q = np.array(p) - M
        n.quader("K", v(q[0], 1.2, q[1]), (0.12, 2.4, 0.12))
    return n


if __name__ == "__main__":
    schreibe(str(ZIEL / "schirme.glb"), {"schirme_nah": garten(0), "schirme_mittel": garten(1), "schirme_fern": garten(2), "schirme_kollision": kollision()})
