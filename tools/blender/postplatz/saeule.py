"""Kursächsische Distanzsäule vom Wilsdruffer Tor, Nachbildung an der Ecke Freiberger Straße und Hertha-Lindner-Straße.

    python saeule.py

Belege: Aufbau, Maßverhältnisse, Wappenfolge und Wortlaut beider Stundentafeln nach frei lizenzierten Fotos (Ansichten aller vier Seiten), Höhe rund 4,9 m.
Seiten: 0 Ost (Tafel Dippoldiswalda bis Nürnberg), 1 Nord (Tafel Wilsdruff bis Eisenach), 2 West und 3 Süd (Dreßden 1722). Die Wappenpaare sitzen über den
Kanten zwischen 0 und 1 sowie 2 und 3. Inschriften: eigene Breitfederzeichnung (fraktur.py). Annahme: Brüche hinter den Stunden, soweit im Foto undeutlich.
"""
from PIL import Image, ImageDraw

from fraktur import breite, schreib
from grund import *  # noqa: F403
from grund import UP, ZIEL, Netz, dreh, eins, f, np, schreibe, v

B, H, SS = 1024, 2048, 3
OST, NORD = "ost", "nord"
TAFEL0 = [("", "Dippoldiswalda", "4", "5/8", 100), ("", "Altenberg", "8", "5/8", 165), "Gr.215", ("", "Toepliz", "12", "1/2", 270), 303, ("", "Frauenſtein", "8", "3/4", 338), 372, ("1.", "Freÿberg", "8", "1/4", 405),
          ("2.", "Annaberg", "19", "1/2", 467), "Gr.528", ("3.", "Carlsbad", "30", "3/4", 575), 605, ("2.", "Chemniz", "16", "3/8", 640), ("3.", "Stollberg", "20", "1/4", 703), ("", "Grünhaÿn", "24", "-", 767),
          ("", "Schwarzenberg", "25", "5/8", 830), ("4.", "Joh.Georg-Stadt", "29", "1/8", 893), "Gr.952", ("", "Platta", "30", "1/2", 1000), ("", "Perniger", "31", "1/8", 1062), ("5.", "Carlsbad", "36", "5/8", 1127), 1160,
          ("3.", "Zwickau", "23", "7/8", 1195), ("4.", "Reichenbach", "28", "-", 1258), ("5.", "Plauen", "32", "7/8", 1322), ("", "Ölßniz", "35", "-", 1385), ("6.", "Adorff", "37", "7/8", 1450), ("", "Neukirchen", "39", "1/4", 1512),
          "Gr.1574", ("7.", "Carlsbad", "51", "1/8", 1620), 1652, ("6.", "Hoff", "38", "7/8", 1690), ("", "Nürnberg", "", "", 1755)]
TAFEL1 = [("", "Wilßdruff", "3", "1/4", 165), ("1.", "Noßen", "7", "3/4", 230), ("2.", "Waldheim", "12", "-", 295), ("", "Rochlitz", "16", "1/4", 360), ("3.", "Altenburg", "23", "1/8", 427), ("4.", "Gera", "29", "5/8", 494),
          ("6.", "Neuſtadt", "37", "1/4", 560), ("9.", "Schleußingen", "58", "3/4", 626), 661, ("3.", "Coldiz", "16", "1/4", 697), ("4.", "Grimma", "19", "1/4", 765), ("5.", "Leipzig", "26", "1/8", 830), ("", "Halla", "34", "-", 893), 930,
          ("4.", "Borna", "21", "1/4", 967), ("5.", "Zeitz", "28", "1/8", 1032), ("6.", "Naumburg", "34", "1/4", 1100), ("7.", "Jehna", "41", "1/4", 1168), ("8.", "Weÿmar", "46", "1/2", 1233), ("9.", "Erffurth", "51", "3/8", 1300),
          ("10.", "Gotha", "57", "3/4", 1366), ("", "Eiſſenach", "63", "3/4", 1432)]
# Bildfelder im Atlas (Bildpunkte): x, y, Breite, Höhe
FELD = {0: (0, 0, 420, 1310), 1: (430, 0, 420, 1310), 2: (0, 1330, 420, 260), "jahr": (430, 1330, 420, 110), "sachsen": (0, 1610, 300, 400), "polen": (310, 1610, 300, 400), "tuch": (620, 1610, 380, 400), "schild": (430, 1450, 420, 150)}


def bild():
    im = Image.new("RGBA", (B * SS, H * SS), (22, 17, 13, 0))
    d = ImageDraw.Draw(im)
    schwarz = (22, 17, 13, 255)
    for s, tafel, ob, un in ((0, TAFEL0, 40, 1790), (1, TAFEL1, 100, 1960)):
        x0, y0, b, h = (q * SS for q in FELD[s])
        k = h / (un - ob)
        g = 6.7 * k
        for z in tafel:
            if isinstance(z, int):
                y = y0 + (z - ob) * k
                d.line([(x0, y), (x0 + b, y)], fill=schwarz, width=int(1.5 * SS))
                continue
            if isinstance(z, str):
                y = y0 + (float(z[3:]) - ob) * k + 16 * k
                schreib(d, "Gr.", x0 + b * 0.52, y, g * 0.95, schwarz, fett=0.85)
                continue
            nr, name, std, bruch, y = z
            y = y0 + (y - ob) * k + 21 * k
            xs = x0 + b * (0.01 if len(nr) < 3 else -0.0)
            if nr:
                schreib(d, nr, xs, y, g * 0.88, schwarz, 0.8, 0.75)
            xn = x0 + b * (0.115 if nr else (0.05 if len(name) > 11 else 0.12))
            platz = x0 + b * 0.655 - xn
            st = min(1.3, platz / (breite(name) * g))
            schreib(d, name, xn, y, g, schwarz, fett=1.05, stauch=st)
            rechts = x0 + b * 0.90
            t = std + "St."
            schreib(d, t, rechts - breite(t, 0.9) * g * 1.12, y, g * 0.98, schwarz, 0.9, 0.95, 1.14)
            if bruch == "-":
                schreib(d, "-", rechts + 3 * SS, y, g, schwarz)
            elif bruch:
                o, u = bruch.split("/")
                schreib(d, o, rechts + 7 * SS, y - 4.2 * g, g * 0.46, schwarz, fett=0.8)
                d.line([(rechts + 5 * SS, y - 3.6 * g), (rechts + 17 * SS, y - 3.6 * g)], fill=schwarz, width=SS)
                schreib(d, u, rechts + 7 * SS, y + 0.1 * g, g * 0.46, schwarz, fett=0.8)
    x0, y0, b, h = (q * SS for q in FELD[2])
    g = 11.5 * SS
    schreib(d, "Dreßden", x0 + b / 2 - breite("Dreßden") * g / 2, y0 + 100 * SS, g, schwarz, fett=0.9)
    schreib(d, "1722", x0 + b / 2 - breite("1722", 2.4) * g / 2, y0 + 235 * SS, g, schwarz, 2.4, 0.85)
    x0, y0, b, h = (q * SS for q in FELD["jahr"])
    schreib(d, "1722", x0 + b / 2 - breite("1722", 2.6) * g / 2, y0 + 95 * SS, g, schwarz, 2.6, 0.85)
    # Sächsisches Schild: vorn gespalten Schwarz über Silber mit den Kurschwertern, hinten neunmal geteilt mit Rautenkranz
    x0, y0, b, h = (q * SS for q in FELD["sachsen"])
    d.rectangle([x0, y0, x0 + b * 0.5, y0 + h * 0.48], fill=(14, 14, 18, 255))
    d.rectangle([x0, y0 + h * 0.48, x0 + b * 0.5, y0 + h], fill=(150, 146, 136, 255))
    for i in range(10):
        d.rectangle([x0 + b * 0.5, y0 + h * i / 10, x0 + b, y0 + h * (i + 1) / 10], fill=(14, 14, 18, 255) if i % 2 == 0 else (226, 176, 62, 255))
    for i in range(24):
        t = i / 23
        mx, my = x0 + b * (0.52 + 0.40 * np.sin(t * 1.5)), y0 + h * (0.05 + 0.92 * t)
        r = 15 * SS
        d.polygon([(mx - r, my), (mx, my - r), (mx + r, my), (mx, my + r)], fill=(20, 105, 52, 255))
    rot = (196, 26, 32, 255)
    for a, e in (((0.13, 0.12), (0.36, 0.86)), ((0.40, 0.10), (0.20, 0.86))):
        A, E = np.array([x0 + b * a[0], y0 + h * a[1]]), np.array([x0 + b * e[0], y0 + h * e[1]])
        d.line([tuple(A), tuple(E)], fill=rot, width=9 * SS)
        u = (E - A) / np.linalg.norm(E - A)
        q = np.array([-u[1], u[0]])
        g_ = A + (E - A) * 0.80
        d.line([tuple(g_ - q * 28 * SS), tuple(g_ + q * 28 * SS)], fill=rot, width=8 * SS)
        d.ellipse([E[0] - 9 * SS, E[1] - 9 * SS, E[0] + 9 * SS, E[1] + 9 * SS], fill=rot)
    # Polnisch-litauisches Schild: geviert, Adler und Reiter im Wechsel, dunkles Kreuz dazwischen
    x0, y0, b, h = (q * SS for q in FELD["polen"])
    d.rectangle([x0, y0, x0 + b, y0 + h], fill=(178, 24, 30, 255))
    silber = (168, 164, 154, 255)
    for i, (mx, my) in enumerate(((0.28, 0.29), (0.72, 0.29), (0.28, 0.71), (0.72, 0.71))):
        m = np.array([x0 + b * mx, y0 + h * my])
        P = lambda l: [tuple(m + np.array(q) * SS) for q in l]                                      # noqa: E731
        if i in (0, 3):                                               # Adler
            for vz in (-1, 1):
                d.polygon(P([(0, -22), (vz * 20, -44), (vz * 48, -46), (vz * 56, -10), (vz * 44, 14), (vz * 34, 2), (vz * 26, 22), (vz * 16, 6), (0, 16)]), fill=silber)
                d.line(P([(0, 14), (vz * 22, 44)]), fill=silber, width=7 * SS)
            d.polygon(P([(-10, 10), (10, 10), (18, 52), (0, 60), (-18, 52)]), fill=silber)
            d.ellipse(P([(-11, -46), (11, -22)]), fill=silber)
            d.polygon(P([(-10, -48), (-12, -60), (0, -54), (12, -60), (10, -48)]), fill=(214, 164, 58, 255))
        else:                                                         # Reiter
            d.ellipse(P([(-34, -4), (28, 24)]), fill=silber)
            d.polygon(P([(18, 0), (40, -28), (54, -22), (50, -8), (30, 14)]), fill=silber)
            for a, e in (((-28, 14), (-46, 52)), ((-20, 18), (-22, 54)), ((18, 18), (40, 40)), ((24, 14), (52, 24)), ((-32, 2), (-52, 22))):
                d.line(P([a, e]), fill=silber, width=8 * SS)
            d.polygon(P([(-14, 2), (-12, -36), (8, -36), (12, 2)]), fill=silber)
            d.ellipse(P([(-10, -56), (8, -36)]), fill=silber)
            d.line(P([(6, -28), (26, -58)]), fill=silber, width=5 * SS)
    d.rectangle([x0 + b * 0.485, y0, x0 + b * 0.515, y0 + h], fill=(26, 26, 40, 255))
    d.rectangle([x0, y0 + h * 0.488, x0 + b, y0 + h * 0.512], fill=(26, 26, 40, 255))
    # Tuch mit den verschlungenen Buchstaben AR
    x0, y0, b, h = (q * SS for q in FELD["tuch"])
    d.rectangle([x0, y0, x0 + b, y0 + h], fill=(18, 84, 168, 255))
    gold = (232, 190, 92, 255)
    for l in ([(0.28, 0.80), (0.33, 0.86), (0.40, 0.76), (0.47, 0.30), (0.55, 0.14), (0.60, 0.34), (0.60, 0.80), (0.66, 0.88), (0.71, 0.80)], [(0.47, 0.16), (0.47, 0.84), (0.42, 0.88)],
              [(0.34, 0.34), (0.38, 0.18), (0.52, 0.12), (0.66, 0.20), (0.67, 0.36), (0.56, 0.47), (0.44, 0.47)], [(0.55, 0.47), (0.68, 0.68), (0.76, 0.80), (0.82, 0.74)], [(0.40, 0.56), (0.62, 0.56)]):
        p = np.array(l)
        t = np.linspace(0, len(p) - 1, 60)
        q = np.c_[np.interp(t, range(len(p)), p[:, 0]), np.interp(t, range(len(p)), p[:, 1])]
        for _ in range(3):
            q[1:-1] = (q[:-2] + q[1:-1] * 2 + q[2:]) / 4
        t = np.linspace(0, len(q) - 1, 500)
        for a in np.c_[np.interp(t, range(len(q)), q[:, 0]), np.interp(t, range(len(q)), q[:, 1])]:
            r = 5.5 * SS
            d.ellipse([x0 + b * a[0] - r, y0 + h * a[1] - r, x0 + b * a[0] + r, y0 + h * a[1] + r], fill=gold)
    # Erläuterungstafel: Zeilen nur als Strichfolge, der Text ist aus Spielentfernung nicht lesbar
    x0, y0, b, h = (q * SS for q in FELD["schild"])
    d.rectangle([x0, y0, x0 + b, y0 + h], fill=(150, 160, 170, 255))
    rng = np.random.default_rng(3)
    for i, l in enumerate((0.80, 0.18, 0, 0.82, 0.86, 0.84, 0.85, 0.28, 0.84, 0.82, 0.88, 0, 0.83, 0.74)):
        x, y = x0 + b * 0.07, y0 + h * (0.10 + 0.058 * i)
        while l and x < x0 + b * (0.07 + l):
            w = b * rng.uniform(0.02, 0.07)
            d.line([(x, y), (min(x + w, x0 + b * (0.07 + l)), y)], fill=(60, 66, 74, 255), width=2 * SS)
            x += w + b * 0.012
    k = np.array(im.resize((B, H), Image.LANCZOS))
    # Farbe der durchsichtigen Bereiche bleibt dunkel, sonst bekommen die Buchstaben in den kleineren Stufen helle Säume
    k[k[..., 3] == 0, :3] = (22, 17, 13)
    Image.fromarray(k).save(ZIEL / "saeule_bild.png", optimize=True)


def uv(feld, a, b):
    """a von links, b von oben im Bildfeld"""
    x, y, w, h = FELD[feld]
    return ((x + w * a) / B, (y + h * b) / H)


SEITE = [v(1, 0, 0), v(0, 0, -1), v(-1, 0, 0), v(0, 0, 1)]
FUSS, KOPF, SPITZE = (1.80, 0.245), (4.80, 0.108), 4.90


def halb(y):
    return FUSS[1] + (KOPF[1] - FUSS[1]) * (y - FUSS[0]) / (KOPF[0] - FUSS[0])


def auf(s, x, y, vor=0.0):
    """Punkt auf der Schaftseite s: x nach rechts (von außen gesehen), y Höhe"""
    n = SEITE[s]
    r = np.cross(UP, n)
    return n * (halb(y) + vor) + r * x + UP * y


def vierkant(n, mat, prof, farben):
    """Quadratisches Profil aus [(halbe Breite, Höhe)], scharfe Kanten"""
    for i in range(len(prof) - 1):
        (a, y0), (b, y1) = prof[i], prof[i + 1]
        for s in range(4):
            nn = SEITE[s]
            r = np.cross(UP, nn)
            p = [nn * a - r * a + UP * y0, nn * a + r * a + UP * y0, nn * b + r * b + UP * y1, nn * b - r * b + UP * y1]
            n.vieleck(mat, p, np.array([farben[i], farben[i], farben[i + 1], farben[i + 1]]), [(-a, y0), (a, y0), (b, y1 + abs(a - b)), (-b, y1 + abs(a - b))])


STEIN, GOLD = "Saeulenstein", "Gold"


def saeule(stufe):
    n = Netz()
    prof = [(0.71, -0.15), (0.71, 0.29), (0.70, 0.305), (0.475, 0.42), (0.405, 0.42), (0.405, 0.63), (0.395, 0.645), (0.36, 0.665), (0.325, 0.70), (0.31, 0.74), (0.288, 0.745)] if stufe < 2 else [(0.71, -0.15), (0.71, 0.29), (0.42, 0.42), (0.405, 0.63), (0.288, 0.745)]
    vierkant(n, STEIN, prof, [f(0.65, 0.75)] + [f(0.95, 0.40)] * (len(prof) - 1))
    # Postament mit vertieften Feldern
    y0, y1, a = 0.745, 1.42, 0.288
    if stufe == 2:
        vierkant(n, STEIN, [(a, y0), (a, y1)], [f(0.9, 0.35)] * 2)
    else:
        for s in range(4):
            nn, r = SEITE[s], np.cross(UP, SEITE[s])
            P = lambda x, y, t=0.0: nn * (a - t) + r * x + UP * y                                 # noqa: E731
            ax, ay0, ay1, t = 0.185, y0 + 0.09, y1 - 0.09, 0.022
            for q in ([(-a, y0), (a, y0), (a, ay0), (-a, ay0)], [(-a, ay1), (a, ay1), (a, y1), (-a, y1)], [(-a, ay0), (-ax, ay0), (-ax, ay1), (-a, ay1)], [(ax, ay0), (a, ay0), (a, ay1), (ax, ay1)]):
                n.vieleck(STEIN, [P(*w) for w in q], f(0.95, 0.35))
            i = 0.03
            F_ = [(-ax, ay0), (ax, ay0), (ax, ay1), (-ax, ay1)]
            I_ = [(-ax + i, ay0 + i), (ax - i, ay0 + i), (ax - i, ay1 - i), (-ax + i, ay1 - i)]
            for k in range(4):
                j = (k + 1) % 4
                n.vieleck(STEIN, [P(*F_[k]), P(*F_[j]), P(*I_[j], t), P(*I_[k], t)], f(0.70, 0.45))
            n.vieleck(STEIN, [P(*w, t) for w in I_], f(0.85, 0.42))
    ges = [(0.288, 1.42), (0.300, 1.425), (0.305, 1.45), (0.335, 1.465), (0.35, 1.50), (0.385, 1.515), (0.385, 1.545), (0.40, 1.55), (0.40, 1.59), (0.39, 1.60), (0.315, 1.625), (0.315, 1.715), (0.305, 1.73), (0.262, 1.795), (0.245, 1.80)] if stufe < 2 else [(0.288, 1.42), (0.40, 1.55), (0.40, 1.59), (0.315, 1.625), (0.315, 1.72), (0.245, 1.80)]
    vierkant(n, STEIN, ges, [f(0.62, 0.55)] * 2 + [f(0.85, 0.40)] * (len(ges) - 2))
    vierkant(n, STEIN, [(FUSS[1], FUSS[0]), (halb(3.1), 3.1), (halb(4.0), 4.0), (KOPF[1], KOPF[0]), (0.004, SPITZE)], [f(0.90, 0.35), f(1, 0.30), f(1, 0.40), f(1, 0.55), f(1, 0.6)])
    if stufe == 2:
        for k in (0, 2):
            e = eins(SEITE[k] + SEITE[k + 1])
            m = e * (halb(3.55) * 1.35)
            q = np.cross(UP, e)
            n.quader(GOLD, m + UP * 3.58, (0.34, 0.44, 0.07), q, UP, f())
        return n
    schriften(n)
    for k in (0, 2):
        wappen(n, k, stufe)
    for s in range(4):
        horn(n, s, 1.895 if s < 2 else 1.93, 0.17 if s < 2 else 0.14, stufe)
    umzaeunung(n, stufe)
    return n


def schriften(n):
    """Schriftfelder 2 mm vor dem Stein, der Verjüngung folgend"""
    def feld(s, name, ob, un, br):
        y = np.linspace(ob, un, 6 if ob - un > 0.5 else 2)
        for a, b in zip(y[:-1], y[1:]):
            ta, tb = (ob - a) / (ob - un), (ob - b) / (ob - un)
            wa, wb = halb(a) * br, halb(b) * br
            n.vieleck("Saeulenschrift", [auf(s, -wb, b, 0.002), auf(s, wb, b, 0.002), auf(s, wa, a, 0.002), auf(s, -wa, a, 0.002)], (1, 1, 1, 1), [uv(name, 0, tb), uv(name, 1, tb), uv(name, 1, ta), uv(name, 0, ta)], SEITE[s])
    m = 1.37 / 2050
    feld(0, 0, 3.17 - 40 * m, 3.17 - 1790 * m, 0.95)
    feld(1, 1, 3.17 - 60 * m, 3.17 - 1480 * m - 0.24, 0.95)
    for s in (0, 1):
        feld(s, "jahr", 2.00, 1.915, 0.80)
    for s in (2, 3):
        feld(s, 2, 2.20, 2.00, 0.72)


def horn(n, s, y, b, stufe):
    """Vergoldetes Posthorn im Relief"""
    p = np.array([(-0.50, 0.20), (-0.44, 0.08), (-0.33, -0.08), (-0.18, -0.20), (0.0, -0.23), (0.17, -0.17), (0.30, -0.04), (0.40, 0.11)])
    rr = [0.020, 0.022, 0.026, 0.032, 0.038, 0.046, 0.058, 0.080]
    P = [auf(s, x * b, y + h * b, 0.006) for x, h in p]
    for i in range(len(P) - 1):
        n.rohr(GOLD, [P[i], P[i + 1]], (rr[i] + rr[i + 1]) / 2 * b, 6 if stufe == 0 else 4, farbe=f())
    nn, r = SEITE[s], np.cross(UP, SEITE[s])
    c = auf(s, 0.44 * b, y + 0.17 * b, 0.008)
    ax = eins(r * 0.6 + UP * 0.8)
    qu = np.cross(nn, ax)
    n.vieleck(GOLD, [c - ax * 0.07 * b - qu * 0.07 * b, c + ax * 0.03 * b - qu * 0.15 * b, c + ax * 0.03 * b + qu * 0.15 * b, c - ax * 0.07 * b + qu * 0.07 * b][::-1], f(), None, nn, True)
    if stufe == 0:
        w = np.linspace(-0.3 * np.pi, 1.75 * np.pi, 13)
        n.rohr(GOLD, [auf(s, (-0.03 + 0.15 * np.cos(x)) * b, y + (-0.02 + 0.14 * np.sin(x)) * b, 0.009) for x in w], 0.030 * b, 6, farbe=f())


def spirale(n, m, r0, u, w, nn, dreh_, stufe, dick=0.012):
    """Volute: Rundstab in der Ebene u, w um m, nach innen auslaufend und nach vorn ansteigend"""
    t = np.linspace(0, 1, 15 if stufe == 0 else 7)
    p = []
    for x in t:
        a = dreh_ * x * 2.6 * np.pi
        r = r0 * (1 - 0.80 * x)
        p.append(m + u * np.cos(a) * r + w * np.sin(a) * r + nn * (0.004 + 0.022 * x))
    n.rohr(GOLD, p, dick, 6 if stufe == 0 else 4, farbe=f())


def wappen(n, k, stufe):
    """Wappenpaar über der Kante zwischen den Seiten k und k + 1: links Polen und Litauen, rechts Sachsen, darüber die Krone, darunter das Tuch"""
    e = eins(SEITE[k] + SEITE[k + 1])
    for s, vz, feld in ((k, 1, "polen"), (k + 1, -1, "sachsen")):
        # x zur Kante hin positiv; auf der linken Seite (k) liegt die Kante rechts
        X = lambda a: vz * a                                                                       # noqa: E731
        kante = halb(3.55)
        mx, my = kante - 0.118, 3.575
        nn, r = SEITE[s], np.cross(UP, SEITE[s])
        # Kartusche: Steinplatte mit geschwungenem Rand
        um = np.array([(0.118, 0.17), (0.02, 0.185), (-0.075, 0.175), (-0.135, 0.12), (-0.125, 0.03), (-0.150, -0.06), (-0.125, -0.14), (-0.155, -0.24), (-0.10, -0.32), (0.02, -0.29), (0.118, -0.20)])
        t = 0.030
        vorn = [auf(s, X(mx + x), my + y, t) for x, y in um]
        hint = [auf(s, X(mx + x), my + y, -0.005) for x, y in um]
        mitte = auf(s, X(mx - 0.01), my - 0.05, t + 0.012)
        for i in range(len(um)):
            j = (i + 1) % len(um)
            d = [mitte, vorn[i], vorn[j]]
            n.vieleck(STEIN, d if np.cross(d[1] - d[0], d[2] - d[0]) @ nn > 0 else d[::-1], f(0.85, 0.3), None, nn)
            if i < len(um) - 1:
                q = [vorn[i], vorn[j], hint[j], hint[i]]
                aus = (vorn[i] + vorn[j]) / 2 - mitte
                n.vieleck(STEIN, q if np.cross(q[1] - q[0], q[2] - q[0]) @ aus > 0 else q[::-1], f(0.6, 0.5))
        n.rohr(GOLD, [p + nn * 0.002 for p in vorn[1:-1]], 0.0095, 6 if stufe == 0 else 4, farbe=f())
        # Schild: gewölbte Ellipse mit Goldrand, zur Kante geneigt
        rx, ry = 0.088, 0.135
        seg, ringe_ = (24, 3) if stufe == 0 else (12, 1)
        wl = np.linspace(0, 2 * np.pi, seg + 1)
        def sp(q, a):
            x, y = np.cos(a) * rx * q, np.sin(a) * ry * q
            return auf(s, X(mx - 0.012) + x, my - 0.012 + y, t + 0.012 + 0.026 * (1 - q * q)), uv(feld, 0.5 + 0.5 * np.cos(a) * q, 0.5 - 0.5 * np.sin(a) * q), eins(nn + (r * np.cos(a) / rx + UP * np.sin(a) / ry) * 0.045 * q)
        for i in range(seg):
            for j in range(ringe_):
                q0, q1 = j / ringe_, (j + 1) / ringe_
                E = [sp(q0, wl[i]), sp(q1, wl[i]), sp(q1, wl[i + 1])] + ([sp(q0, wl[i + 1])] if j else [])
                n.vieleck("Saeulenbild", [x[0] for x in E], (1, 1, 1, 1), [x[1] for x in E], np.array([x[2] for x in E]))
        n.rohr(GOLD, [sp(1.03, a)[0] for a in wl], 0.0085, 6 if stufe == 0 else 4, enden=False, farbe=f())
        # Voluten außen oben, Mitte und unten, dazu eine kleine an der Kante über dem Tuch
        for x, y, ra, dr in ((-0.115, 0.150, 0.042, 1), (-0.140, -0.055, 0.030, -1), (-0.130, -0.255, 0.050, -1), (0.085, -0.105, 0.028, 1)):
            spirale(n, auf(s, X(mx + x), my + y, t), ra, r * vz, UP, nn, dr * vz, stufe, 0.011 if ra > 0.03 else 0.008)
        if stufe == 0:                                                 # Blütengehänge unter dem Schild
            for j in range(3):
                c = auf(s, X(mx - 0.045 + 0.004 * j), my - 0.165 - 0.030 * j, t + 0.006)
                dreh(n, GOLD, (c[0], c[2]), [(0.0, c[1] - 0.018), (0.011 - 0.002 * j, c[1] - 0.004), (0.006, c[1] + 0.012), (0.0, c[1] + 0.016)], 7, f())
    # Akanthusblatt und Gehänge auf der Kante
    m = e * (halb(3.70) * np.sqrt(2))
    c = m + e * 0.012
    seg = 10 if stufe == 0 else 6
    dreh(n, GOLD, (c[0], c[2]), [(0.012, 3.600), (0.040, 3.635), (0.056, 3.680), (0.052, 3.715), (0.034, 3.745)], seg, f())
    for j, (y, ra) in enumerate(((3.575, 0.024), (3.530, 0.016), (3.495, 0.011))):
        c = e * (halb(y) * np.sqrt(2) + 0.016)
        dreh(n, GOLD, (c[0], c[2]), [(0.003, y - 0.026), (ra, y - 0.008), (ra * 0.6, y + 0.016), (0.003, y + 0.024)], seg if stufe == 0 else 5, f())
    # Tuch über der Kante, unten in zwei Zipfeln
    sp_ = 9 if stufe == 0 else 5
    R = np.cross(UP, e)
    zeilen = []
    for j in range(4):
        b = j / 3
        z = []
        for i in range(sp_):
            a = i / (sp_ - 1)
            x = (a - 0.5) * (0.155 + 0.075 * b)
            y = 3.455 - 0.235 * b - (0.022 * abs(np.sin(a * 2 * np.pi)) if j == 3 else 0)
            # um die Kante gelegt: Abstand folgt den beiden Seitenflächen, etwas gerundet
            tief = halb(y) * np.sqrt(2) - np.sqrt(x * x + 0.0009) + 0.030 + 0.022 + 0.006 * np.sin(a * 9 + b * 2)
            z.append((e * tief + R * x + UP * y, uv("tuch", a, b)))
        zeilen.append(z)
    for j in range(3):
        for i in range(sp_ - 1):
            q = [zeilen[j + 1][i], zeilen[j + 1][i + 1], zeilen[j][i + 1], zeilen[j][i]]
            n.vieleck("Saeulenbild", [x[0] for x in q], (1, 1, 1, 1), [x[1] for x in q], np.array([eins(e + R * (x[0] @ R) * 5) for x in q]))
    # Krone: Reif mit grünen Steinen, rotes Futter, Bügel, Reichsapfel mit Kreuz
    y0 = 3.745
    c = e * (halb(y0) * np.sqrt(2) + 0.004)
    m2 = (c[0], c[2])
    seg = 16 if stufe == 0 else 8
    dreh(n, GOLD, m2, [(0.046, y0), (0.056, y0 + 0.004), (0.054, y0 + 0.012), (0.058, y0 + 0.040), (0.066, y0 + 0.046), (0.062, y0 + 0.054)], seg, f())
    dreh(n, "Kronrot", m2, [(0.052, y0 + 0.050), (0.066, y0 + 0.085), (0.062, y0 + 0.118), (0.036, y0 + 0.140), (0.0, y0 + 0.146)], seg, f(0.8, 0.2))
    if stufe == 0:
        for i in range(8):
            w = i * np.pi / 4 + 0.2
            d = v(np.cos(w), 0, np.sin(w))
            mm = v(m2[0], 0, m2[1])
            n.rohr(GOLD, [mm + d * a + UP * (y0 + h) for a, h in ((0.063, 0.050), (0.075, 0.080), (0.074, 0.112), (0.050, 0.142), (0.012, 0.156))], 0.0075, 5, farbe=f())
            g = [mm + d * (a + 0.007) + UP * (y0 + h) for a, h in ((0.074, 0.078), (0.075, 0.110), (0.056, 0.138))]
            n.rohr("Krongruen", g, 0.006, 5, farbe=f())
            n.quader("Krongruen", mm + d * 0.0575 + UP * (y0 + 0.026), (0.022, 0.012, 0.006), np.cross(UP, d), UP, f())
    dreh(n, GOLD, m2, [(0.0, y0 + 0.150), (0.017, y0 + 0.162), (0.017, y0 + 0.172), (0.0, y0 + 0.184)], 8, f())
    mm = v(m2[0], 0, m2[1])
    n.quader(GOLD, mm + UP * (y0 + 0.207), (0.010, 0.050, 0.010), R, UP, f())
    n.quader(GOLD, mm + UP * (y0 + 0.212), (0.036, 0.010, 0.010), R, UP, f())


def umzaeunung(n, stufe):
    """Vier Poller mit Kugelkopf, durchhängende Ketten und die Erläuterungstafel an der Ostseite"""
    a = 1.50
    ecken = [(a, a), (a, -a), (-a, -a), (-a, a)]
    seg = 12 if stufe == 0 else 7
    for m in ecken:
        dreh(n, "Pollereisen", m, [(0.050, -0.1), (0.050, 0.80), (0.060, 0.81), (0.060, 0.84), (0.046, 0.85), (0.046, 0.905), (0.062, 0.92), (0.066, 0.955), (0.050, 0.995), (0.0, 1.015)], seg, f(0.9, 0.3))
    for i in range(4):
        p, q = np.array(ecken[i]), np.array(ecken[(i + 1) % 4])
        u = (q - p) / np.linalg.norm(q - p)
        L = np.linalg.norm(q - p) - 0.12
        k = 58 if stufe == 0 else 8
        def lage(t):
            y = 0.86 - 0.30 * (1 - (2 * t - 1) ** 2)
            w = p + u * (0.06 + L * t)
            return v(w[0], y, w[1])
        uu = v(u[0], 0, u[1])
        quer = np.cross(UP, uu)
        for j in range(k):
            A, E = lage(j / k), lage((j + 1) / k)
            d = eins(E - A)
            if stufe:
                n.rohr("Pollereisen", [A, E], 0.010, 3, enden=False, farbe=f(0.8, 0.3))
                continue
            # Glied: gestrecktes Rechteck aus vier Stäben genügt, abwechselnd hochkant und flach
            h = quer if j % 2 else np.cross(d, quer)
            m = (A + E) / 2
            l, b = np.linalg.norm(E - A) * 0.68, 0.012
            for vz in (-1, 1):
                n.rohr("Pollereisen", [m - d * l + h * b * vz * 0.5, m - d * l * 0.55 + h * b * vz, m + d * l * 0.55 + h * b * vz, m + d * l + h * b * vz * 0.5], 0.0042, 4, enden=False, farbe=f(0.8, 0.3))
    m = (1.18, -0.22)
    dreh(n, "Tafelstahl", m, [(0.022, -0.1), (0.022, 0.86)], 8, f())
    c = v(m[0], 0.90, m[1])
    hoch = eins(v(-0.75, 0.66, 0))
    n.quader("Tafelstahl", c, (0.42, 0.29, 0.012), v(0, 0, -1), hoch, f())
    nn = np.cross(v(0, 0, -1), hoch)
    P = [c + nn * 0.008 + v(0, 0, -1) * x + hoch * y for x, y in ((-0.20, -0.135), (0.20, -0.135), (0.20, 0.135), (-0.20, 0.135))]
    n.vieleck("Saeulenbild", P, (1, 1, 1, 1), [uv("schild", 0, 1), uv("schild", 1, 1), uv("schild", 1, 0), uv("schild", 0, 0)], nn)


def kollision():
    n = Netz()
    n.quader("K", (0, 0.2, 0), (1.42, 0.45, 1.42))
    n.quader("K", (0, 1.1, 0), (0.80, 1.4, 0.80))
    n.quader("K", (0, 3.3, 0), (0.48, 3.2, 0.48))
    for x, z in ((1.5, 1.5), (1.5, -1.5), (-1.5, -1.5), (-1.5, 1.5)):
        n.quader("K", (x, 0.5, z), (0.13, 1.0, 0.13))
    return n


if __name__ == "__main__":
    bild()
    schreibe(str(ZIEL / "postsaeule.glb"), {"postsaeule_nah": saeule(0), "postsaeule_mittel": saeule(1), "postsaeule_fern": saeule(2), "postsaeule_kollision": kollision()})
