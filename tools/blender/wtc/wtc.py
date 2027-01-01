"""World Trade Center Dresden, Freiberger Straße Ecke Ammonstraße (1996): Hochhaus, Bugbau, Westriegel, Kammbau mit vier Flügeln, Hotel und die
glasgedeckte Passage. Aufruf: python wtc.py <Ausgabeordner>

Lage und Höhen aus den Landesdaten (LoD2), Gliederung nach freien Fotos auf Wikimedia Commons. Geschätzt sind Geschosshöhen, die Fassaden des
Südteils und die Ausstattung der Passage. Koordinaten siehe wandbau.py; Ursprung ist die Nordwestecke des Kammbaus.
"""
import math
import sys

import numpy as np

from wandbau import UP, Stufe, Wand, kragdach, schreibe, schrift, versetzt, zufall

EG = 2.48                                    # Boden der Passage im Spiel, knapp über dem Gelände
UNTEN = 0.2                                  # so tief reichen die Wände ins Gelände


class Maße:
    """Höhen eines Bauteils: Oberkante der Pfeilerzone, Fußböden der Regelgeschosse, Geschoss mit schmalen Fenstern, Glasband, Dach"""

    def __init__(self, hu, regel):
        self.dach = hu
        self.band = (hu - 3.05, hu - 0.05)
        self.arkade = 9.0
        self.schmal = self.band[0] - 3.25
        n = self.schmal - 9.25
        self.boden = [9.25 + n * i / regel for i in range(regel)]
        self.hoch = n / regel


NIEDRIG = Maße(25.55, 3)
HOCH = Maße(32.25, 5)
WEST = Maße(24.65, 3)


def frei(u0, u1, zonen):
    return all(u1 <= a or u0 >= b for a, b in zonen)


def fassade(st, A, E, M, art, zonen=(), glas0=0.0, glas1=0.0, laden=1, achse=3.28, feld=7.6, von=UNTEN, licht=0.0):
    """Eine Fassadenseite. art: stein (Straße und Passage), hof (Putz über Steinsockel). zonen: ausgesparte Bereiche [(u0, u1)] über volle Höhe,
    glas0/glas1: verglaste Länge am Anfang und Ende (Bugbau)"""
    w = Wand(st, A, E)
    w.licht = licht
    L = w.L
    stein = "Sandstein" if art == "stein" else "Putz"
    oeff, tun = [], []
    a0, a1 = glas0, L - glas1
    # Pfeilerzone: zwei Geschosse hoch verglast
    n = max(1, int(round((a1 - a0) / feld)))
    b = (a1 - a0) / n
    pf = 1.45 if art == "stein" else 0.9
    for k in range(n):
        u0, u1 = a0 + k * b + pf / 2, a0 + (k + 1) * b - pf / 2
        for z0, z1 in zonen:                 # Treppenhäuser schneiden das Feld an
            if u0 < z1 and u1 > z0:
                if z0 - u0 > u1 - z1:
                    u1 = min(u1, z0 - 0.4)
                else:
                    u0 = max(u0, z1 + 0.4)
        if u1 - u0 > 1.6:
            y0 = EG + (0.05 if art == "stein" else 0.9)
            y1 = M.arkade - (0.35 if art == "stein" else 0.5)
            oeff.append((u0, u1, y0, y1))
            tun.append(("arkade", u0, u1, y0, y1, k))
    n = max(1, int(round((a1 - a0) / achse)))
    b = (a1 - a0) / n
    for g, y in enumerate(M.boden):
        for k in range(n):
            m = a0 + (k + 0.5) * b
            o = (m - 0.92, m + 0.92, y + 0.78, y + 2.72)
            if frei(o[0], o[1], zonen):
                oeff.append(o)
                tun.append(("fenster", *o, k + 50 * g))
    for k in range(2 * n):
        m = a0 + (k + 0.5) * b / 2
        o = (m - 0.40, m + 0.40, M.schmal + 0.72, M.schmal + 2.66)
        if frei(o[0], o[1], zonen):
            oeff.append(o)
            tun.append(("schmal", *o, k // 2))
    sockel = M.arkade if art == "hof" else von
    if art == "hof":
        w.flaeche("Sandstein", von, sockel, oeff, a0, a1)
    w.flaeche(stein, sockel, M.band[0], oeff, a0, a1)
    if st.s < 2:                             # Granitsockel und Gesims über der Pfeilerzone
        w.leiste("Granit", a0, a1, von, EG + (0.0 if art == "stein" else 0.55), 0, 0.05, "lro", (0.9, 1, 0.5, 0))
        w.leiste(stein, a0, a1, M.arkade, M.arkade + 0.16, 0, 0.09, "lrou", (1, 0, 0.5, 0))
        w.leiste("Rahmen", a0, a1, M.band[0] - 0.10, M.band[0], 0, 0.10, "lrou", (1, 0, 0.5, 0))
    for t in tun:
        o = t[1:5]
        if t[0] == "fenster":
            w.fenster(*o, stein, 2, True, 0, t[5])
        elif t[0] == "schmal":
            w.fenster(*o, stein, 1, False, 0, t[5] + 700)
        else:
            tief = 0.55 if art == "stein" else 0.3
            if st.s < 2:
                w.leibung("Sandstein", *o, tief)
            ys = [o[2], o[2] + 2.75, 5.55, 6.15, o[3]] if art == "stein" else [o[2], 5.3, 6.1, o[3]]
            arten = [laden, laden, 2, 0] if art == "stein" else [2, 2, 0]
            w.glasfeld(o[0], o[1], ys, 1.55, -tief, 0, "Bueroglas", 4, 300 + t[5] * 8, 0.08, 0.12, arten)
            if st.s == 0 and art == "stein":
                w.leiste("Rahmen", o[0], o[1], 5.55, 6.15, -tief, -tief + 0.10, "ou", (0.9, 0, 0.5, 0))
    glasband(w, M, a0 if glas0 else 0.0, a1 if glas1 else L)
    return w


def glasband(w, M, a0, a1):
    y0, y1 = M.band
    w.glasfeld(a0, a1, [y0, y0 + 0.78, y1 - 0.62, y1], 1.22, -0.22, 0, "Bueroglas", 3, 900, 0.07, 0.10)
    if w.st.s == 0:
        n = max(1, int(round((a1 - a0) / 3.6)))
        for k in range(n):
            u = a0 + (a1 - a0) * (k + 0.5) / n
            w.leiste("Rahmen", u - 0.12, u + 0.12, y0, y1, -0.22, 0.04, "lr", (0.9, 0, 0.5, 0))


def schlitz(w, u0, u1, M, vor=0.35, y0=None):
    """Verglastes Treppenhaus als vorstehender senkrechter Streifen"""
    y0 = EG if y0 is None else y0
    ys = [y0] + [y for y in [5.8] + M.boden + [M.schmal] if y > y0 + 1] + [M.band[0] - 0.5]
    w.leiste("Rahmen", u0, u1, UNTEN, y0, 0, vor, "lr")
    w.leiste("Rahmen", u0, u1, ys[-1], ys[-1] + 0.25, 0, vor + 0.12, "lrou")
    if w.st.s < 2:
        for u, r in ((u0, False), (u1, True)):
            w.seite("Rahmen", u, y0, ys[-1], 0, vor, r)
    w.glasfeld(u0, u1, ys, 1.1, vor, 2, "Bueroglas", 4, 1500, 0.09, 0.08)


def erker_hof(w, u0, u1, M):
    """Kastenerker im obersten Regelgeschoss, nahe der Gebäudeecke"""
    y = M.boden[-1]
    a, b, vor = y + 0.35, y + M.hoch - 0.30, 0.85
    w.leiste("Putz", u0 - 0.1, u1 + 0.1, a - 0.28, a, 0, vor + 0.1, "lrou")
    w.leiste("Rahmen", u0, u1, b, b + 0.12, 0, vor + 0.05, "lrou")
    if w.st.s < 2:
        for u, r in ((u0, False), (u1, True)):
            w.seite("Rahmen", u, a, b, 0, vor, r)
    w.glasfeld(u0, u1, [a, a + 0.8, b], 1.05, vor, 0, "Bueroglas", 3, 1700, 0.07, 0.06)


def giebel(st, A, E, M, mat="Putz", mitte=None, breit=1.5):
    """Schmale Stirnseite ohne Fenster mit verglastem Schlitz"""
    w = Wand(st, A, E)
    u = w.L * 0.5 if mitte is None else mitte
    w.flaeche("Sandstein", UNTEN, M.arkade, [])
    w.flaeche(mat, M.arkade, M.band[0], [])
    if st.s < 2:
        w.leiste("Granit", 0, w.L, UNTEN, EG + 0.3, 0, 0.05, "lro", (0.9, 1, 0.5, 0))
        w.leiste("Rahmen", 0, w.L, M.band[0] - 0.10, M.band[0], 0, 0.10, "lrou", (1, 0, 0.5, 0))
    schlitz(w, u - breit / 2, u + breit / 2, M)
    glasband(w, M, 0, w.L)
    return w


def schlicht(st, A, E, y0, y1, mat, col=(1, 0, 0.5, 0)):
    Wand(st, A, E).recht(mat, 0, math.dist(A, E), y0, y1, 0, col)


def hofseite(st, A, E, M, ecke, treppe=None):
    """Hofseite eines Flügels: Putz, Kastenerker an der freien Ecke (0 am Anfang, 1 am Ende, None ohne), Treppenhaus wahlweise"""
    w = Wand(st, A, E)
    z = []
    if treppe is not None:
        z.append((treppe - 1.9, treppe + 1.9))
    f = fassade(st, A, E, M, "hof", z)
    if ecke is not None and w.L > 25:
        u = (2.6, 11.6) if ecke == 0 else (w.L - 11.6, w.L - 2.6)
        erker_hof(f, *u, M)
    if treppe is not None:
        schlitz(f, treppe - 1.5, treppe + 1.5, M, 0.25)
    return f


# ---------------------------------------------------------------- Kammbau

def kamm1(st):
    """Riegel an der Passage bis t 45,8 und Flügel an der Freiberger Straße"""
    M = NIEDRIG
    # Freiberger Straße, von Ost nach West: elf Fenster, Glaserker, acht Fenster
    a = 68.4 / 21
    zone = (11 * a + 0.35, 13 * a - 0.35)
    w = fassade(st, (68.4, 0), (0, 0), M, "stein", [zone])
    y = M.boden
    w.glasfeld(zone[0], zone[1], [M.arkade + 0.3, M.arkade + 0.9], 1.4, 0.03, 2, "Bueroglas", 4, 1200)
    w.glasfeld(zone[0], zone[1], [y[2] + 0.35, y[2] + 1.15, M.schmal, M.schmal + 0.6, M.band[0] - 0.4], 1.4, 0.03, 0, "Bueroglas", 2, 1210)
    vor = 1.1
    w.leiste("Rahmen", zone[0], zone[1], y[0] + 0.15, y[0] + 0.35, 0, vor + 0.08, "lrou")
    w.leiste("Rahmen", zone[0], zone[1], y[2] + 0.05, y[2] + 0.25, 0, vor + 0.08, "lrou")
    if st.s < 2:
        for u, r in ((zone[0], False), (zone[1], True)):
            w.seite("Rahmen", u, y[0] + 0.35, y[2] + 0.05, 0, vor, r)
    w.glasfeld(zone[0], zone[1], [y[0] + 0.35, y[0] + 1.1, y[1] + 0.1, y[1] + 0.9, y[2] + 0.05], 1.4, vor, 0, "Bueroglas", 2, 1220)
    # Passage
    w = fassade(st, (0, 0), (0, 45.8), M, "stein", [(20.0, 24.6)], licht=0.22)
    schlitz(w, 20.2, 24.4, M, 0.12)
    # Ostgiebel mit Schriftzug
    w = giebel(st, (68.4, 14.4), (68.4, 0), M, mitte=4.4)
    for i, z in enumerate(["WORLD", "TRADE", "CENTER", "DRESDEN"]):
        schrift(st, "Rahmen", lambda x, h, z0=M.schmal - 0.4 - i * 1.55: (w.p(6.4 + x, z0 + h, 0.05), w.n), z, 1.1)
    # Hof
    hofseite(st, (14.4, 14.4), (68.4, 14.4), M, 1)
    hofseite(st, (14.4, 45.8), (14.4, 14.4), M, None, 24.0)
    P = [(0, 0), (0, 45.8), (14.4, 45.8), (14.4, 14.4), (68.4, 14.4), (68.4, 0)]
    kragdach(st, P, [1.7, 0.0, 3.6, 3.6, 3.6, 3.7], M.dach, 0.45)
    # Hofdeck mit Lichtband zur Hofseite
    st.flaeche("Kies", [(14.4, 14.4), (14.4, 45.8), (38.6, 45.8), (38.6, 14.4)], 8.8, (0.75, 0, 0.5, 0))
    w = Wand(st, (38.6, 45.8), (38.6, 14.4))
    w.flaeche("Putz", UNTEN, 9.2, [(1.5, w.L - 1.5, 4.0, 5.4), (1.5, w.L - 1.5, 6.6, 8.2)])
    for y0, y1 in ((4.0, 5.4), (6.6, 8.2)):
        w.glasfeld(1.5, w.L - 1.5, [y0, y1], 1.6, -0.15, 2, "Bueroglas", 4, int(y0 * 10))
    st.kasten("Putz", 46.2, 54.7, 0.4, 7.2, 14.45, 27.8)
    # Dachaufbauten: Treppenhaus, Lüftung
    d = M.dach + 0.25
    st.kasten("Putz", 8.0, 13.0, d, d + 3.0, 19.7, 23.7)
    st.kasten("Dachblech", 58.6, 62.0, d, d + 2.2, 5.2, 11.0)
    st.kasten("Stahl", 8.6, 13.0, d, d + 1.9, 5.4, 9.6)
    if st.s < 2:
        for x, z in ((22.0, 7.0), (24.0, 7.2), (37.0, 6.0), (52.5, 7.4), (65.0, 6.6), (66.6, 7.2), (5.0, 30.0), (6.5, 38.0)):
            st.kasten("Stahl", x - 0.5, x + 0.5, d, d + 0.8, z - 0.4, z + 0.4)


def kamm2(st):
    """Riegel t 45,8 bis 91,7 und zweiter Flügel, zwei Geschosse höher"""
    M = HOCH
    w = fassade(st, (0, 45.8), (0, 91.7), M, "stein", [(38.0, 42.6)], licht=0.42)
    schlitz(w, 38.2, 42.4, M, 0.12)
    n = Wand(st, (54.8, 45.8), (0, 45.8))
    hofseite(st, (54.8, 45.8), (14.4, 45.8), M, 0)
    n.flaeche("Putz", NIEDRIG.dach - 0.1, M.band[0], [], 40.4, 54.8)      # Brandwand über dem niedrigeren Riegel
    glasband(n, M, 40.4, 54.8)
    giebel(st, (54.8, 60.3), (54.8, 45.8), M, mitte=5.0)
    hofseite(st, (14.4, 60.3), (54.8, 60.3), M, 1)
    hofseite(st, (14.4, 91.7), (14.4, 60.3), M, None, 8.0)
    P = [(0, 45.8), (0, 91.7), (14.4, 91.7), (14.4, 60.3), (54.8, 60.3), (54.8, 45.8)]
    kragdach(st, P, [1.7, 0.0, 3.6, 3.6, 3.6, 3.6], M.dach, 0.3)
    st.flaeche("Kies", [(14.4, 60.3), (14.4, 91.7), (32.0, 91.7), (32.0, 60.3)], 8.8, (0.75, 0, 0.5, 0))
    schlicht(st, (32.0, 91.7), (32.0, 60.3), UNTEN, 9.2, "Putz")
    st.kasten("Kies", 32.0, 46.1, 0.4, 5.15, 60.35, 91.65)
    d = M.dach + 0.25
    st.kasten("Stahl", 8.6, 15.4, d, d + 2.6, 49.2, 53.4)
    st.kasten("Dachblech", 8.0, 14.0, d, d + 2.8, 84.8, 90.4)
    if st.s < 2:
        for x, z in ((23.0, 52.0), (41.0, 56.4), (46.0, 56.6), (11.0, 57.6), (17.6, 57.4), (6.4, 78.0), (12.0, 81.0)):
            st.kasten("Stahl", x - 0.6, x + 0.6, d, d + 0.9, z - 0.5, z + 0.5)


def kamm3(st):
    """Riegel t 91,7 bis 152 mit drittem Flügel, vierter Flügel bis zur Grenze im Osten"""
    M = HOCH
    w = fassade(st, (0, 91.7), (0, 152.0), M, "stein", [(44.0, 48.6)], licht=0.42)
    schlitz(w, 44.2, 48.4, M, 0.12)
    hofseite(st, (54.8, 91.7), (14.4, 91.7), M, 0)
    giebel(st, (54.8, 106.2), (54.8, 91.7), M, mitte=5.0)
    hofseite(st, (14.4, 106.2), (54.8, 106.2), M, 1)
    hofseite(st, (14.4, 137.7), (14.4, 106.2), M, None, 23.0)
    hofseite(st, (86.8, 137.7), (14.4, 137.7), M, 0, 24.0)
    hofseite(st, (123.8, 137.7), (86.8, 137.7), M, 0)
    giebel(st, (123.8, 152.0), (123.8, 137.7), M)
    # Südseite: über den anschließenden Bauten nur die oberen Geschosse frei
    w = hofseite(st, (0, 152.0), (55.8, 152.0), M, None)
    hofseite(st, (69.2, 152.0), (109.1, 152.0), M, None)
    for a, b in ((55.8, 69.2), (109.1, 123.8)):
        w = Wand(st, (a, 152.0), (b, 152.0))
        w.flaeche("Putz", 21.0, M.band[0], [])
        glasband(w, M, 0, w.L)
    P = [(0, 91.7), (0, 152.0), (123.8, 152.0), (123.8, 137.7), (14.4, 137.7), (14.4, 106.2), (54.8, 106.2), (54.8, 91.7)]
    kragdach(st, P, [1.7, 3.5, 3.6, 3.6, 3.6, 3.6, 3.6, 3.6], M.dach, 0.3)
    # Saal im dritten Hof mit achteckigem Glasdach
    st.kasten("Kies", 14.4, 46.5, 0.4, 10.45, 106.2, 130.1)
    schlicht(st, (46.55, 130.15), (46.55, 106.2), UNTEN, 10.6, "Putz")
    schlicht(st, (14.4, 130.15), (46.55, 130.15), UNTEN, 10.6, "Putz")
    m, r = np.array([29.5, 116.0]), 6.6
    E = [m + r * np.array([math.cos(a), -math.sin(a)]) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    for i in range(8):
        a, b = E[i], E[(i + 1) % 8]
        w = Wand(st, a, b)
        w.leiste("Rahmen", 0, w.L, 10.45, 11.3, 0, 0.0, "")
        st.eck("Bueroglas", [(a[0], 11.3, a[1]), (b[0], 11.3, b[1]), (m[0], 13.6, m[1])], (1, 2 / 16, zufall(i, 5), 0.5), [(-2, -2), (2, -2), (0, 0)])
        if st.s == 0:
            st.stab("Stahl", (a[0], 11.32, a[1]), (m[0], 13.65, m[1]), 0.07, 5)
    # Haustechnik auf dem dritten und vierten Flügel
    d = M.dach + 0.25
    for i in range(4):
        x = 15.5 + i * 12.6
        st.kasten("Rahmen", x, x + 9.4, d + 0.4, d + 1.9, 141.4, 143.2)
        st.kasten("Stahl", x, x + 9.4, d, d + 1.3, 145.0, 147.4)
    st.kasten("Putz", 3.6, 8.6, d, d + 2.8, 139.0, 146.0)
    st.kasten("Stahl", 60.0, 63.6, d, d + 2.4, 139.4, 143.0)
    st.kasten("Stahl", 24.0, 40.0, d, d + 1.7, 97.0, 99.6)
    st.kasten("Rahmen", 45.0, 50.4, d, d + 2.6, 95.2, 100.6)
    if st.s < 2:
        for z in (0.0, 0.42, 0.84):          # Lüftungskanäle quer über den Riegel
            st.stab("Stahl", (8.4 - z, d + 0.5, 98.5 - z), (8.4 - z, d + 0.5, 142.0), 0.17, 6)
            st.stab("Stahl", (8.4 - z, d + 0.5, 98.5 - z), (42.0, d + 0.5, 98.5 - z), 0.17, 6)
        st.stab("Stahl", (34.0, d, 101.0), (34.0, d + 7.5, 101.0), 0.06, 5)


# ---------------------------------------------------------------- Bugbau und Westriegel

BOGEN = [(-23.5, 46.4), (-23.45, 40.0), (-23.5, 34.5), (-23.75, 30.6), (-24.25, 26.9), (-25.1, 23.4), (-26.4, 20.1), (-28.3, 17.3), (-30.7, 15.0), (-33.6, 13.0), (-37.3, 11.2)]


def bug(st):
    """Bugbau an der Kreuzung: Sandstein zur Ammonstraße, Spitze und Passagenseite ganz aus Glas mit umlaufenden Stegen"""
    M = WEST
    A, E = (-37.3, 11.2), (-38.1, 40.6)
    vorn = 5.2                               # so weit greift das Glas um die Spitze herum
    w = Wand(st, A, E)
    L = w.L
    a = (L - vorn) / 7
    feld = (vorn + 0.9, vorn + 2 * a - 0.2)   # zweigeschossiges Glasfeld über dem dritten Obergeschoss
    f = fassade_bug(st, w, M, vorn, a, feld)
    ys = [EG, 5.6, 6.1, M.arkade] + M.boden[1:] + [M.schmal, M.band[0]]
    # Verglaste Spitze nach Westen
    w.glasfeld(0.0, vorn, [EG, 5.6, 6.1, M.arkade], 1.3, -1.6, 0, "Bueroglas", 4, 400, 0.08, 0.1, [1, 2, 0])
    w.glasfeld(0.0, vorn, [M.arkade] + _zwei(M), 1.05, 0.0, 0, "Bueroglas", 5, 420, 0.07, 0.1)
    w.glasfeld(0.0, vorn, [M.band[0], M.band[0] + 0.78, M.band[1]], 1.05, 0.0, 0, "Bueroglas", 5, 440, 0.07, 0.1)
    # Bogenseite
    for i in range(len(BOGEN) - 1):
        b = Wand(st, BOGEN[i], BOGEN[i + 1], 5000 + i)
        je = 2
        b.glasfeld(0.0, b.L, [EG, 5.6, 6.1, M.arkade], b.L / 3 if b.L > 3.5 else b.L / 2, -0.9 if i > 3 else -0.1, 0, "Bueroglas", je, 400, 0.08, 0.1, [1, 2, 0])
        b.glasfeld(0.0, b.L, [M.arkade] + _zwei(M), b.L / 4 if b.L > 3.5 else b.L / 3, 0.0, 0, "Bueroglas", 4, 420, 0.07, 0.1)
        b.glasfeld(0.0, b.L, [M.band[0], M.band[0] + 0.78, M.band[1]], b.L / 4 if b.L > 3.5 else b.L / 3, 0.0, 0, "Bueroglas", 4, 440, 0.07, 0.1)
    # Untersicht über dem zurückliegenden Erdgeschoss und Stege mit Geländer je Geschoss
    kontur = BOGEN[4:] + [w.p(vorn, 0, 0)[[0, 2]]]
    st.flaeche("Lamelle", [tuple(p) for p in kontur], M.arkade, (0.6, 1, 0.5, 0.7), False)
    for y in M.boden[1:] + [M.schmal, M.band[0]]:
        steg(st, [np.array(p, float) for p in BOGEN[2:]] + [np.array(w.p(vorn + 0.3, 0, 0)[[0, 2]])], y, 0.95)
    st.stab("Stahl", (-36.6, UNTEN, 12.2), (-36.6, M.arkade, 12.2), 0.42, 16)
    st.stab("Stahl", (-31.2, UNTEN, 15.6), (-31.2, M.arkade, 15.6), 0.34, 14)
    st.stab("Stahl", (-26.6, UNTEN, 21.4), (-26.6, M.arkade, 21.4), 0.34, 14)
    P = [A, E, (-37.9, 46.4)] + BOGEN[:-1]
    ueber = [3.5, 3.5, 0.0] + [3.3] * (len(BOGEN) - 1)
    ueber[2] = 0.0
    kragdach(st, P, ueber, M.dach, 0.95, 2.6)
    st.kasten("Stahl", -34.0, -30.5, M.dach + 0.25, M.dach + 2.3, 30.0, 33.5)
    return f, ys


def _zwei(M):
    """Riegelhöhen der Vollverglasung: Brüstungsriegel und Geschossdecke im Wechsel"""
    aus = []
    for y in M.boden + [M.schmal]:
        aus += [y + 0.9, y + M.hoch - 0.35 if y != M.schmal else M.band[0] - 0.35, y + M.hoch if y != M.schmal else M.band[0]]
    return aus


def fassade_bug(st, w, M, vorn, a, feld):
    oeff, tun = [], []
    L = w.L
    b = (L - vorn) / 3
    for k in range(3):
        o = (vorn + k * b + 0.9, vorn + (k + 1) * b - 0.9, EG + 0.1, M.arkade - 0.35)
        oeff.append(o)
        tun.append((o, "arkade", k))
    for g, y in enumerate(M.boden):
        for k in range(7):
            m = vorn + (k + 0.5) * a
            o = (m - 0.92, m + 0.92, y + 0.78, y + 2.72)
            if g < 2 or o[0] > feld[1]:
                oeff.append(o)
                tun.append((o, "fenster", k + 50 * g))
    o = (*feld, M.boden[2] + 0.45, M.band[0] - 0.55)
    oeff.append(o)
    tun.append((o, "feld", 1))
    n = 9
    for k in range(n):
        m = feld[1] + 0.8 + (L - feld[1] - 1.0) * (k + 0.5) / n
        o = (m - 0.38, m + 0.38, M.schmal + 0.72, M.schmal + 2.66)
        oeff.append(o)
        tun.append((o, "schmal", k // 2))
    w.flaeche("Sandstein", UNTEN, M.band[0], oeff, vorn, L)
    if st.s < 2:
        w.seite("Sandstein", vorn, UNTEN, M.band[0], -1.6, 0, False, (0.9, 1, 0.5, 0))
        w.leiste("Granit", vorn, L, UNTEN, EG, 0, 0.05, "lro", (0.9, 1, 0.5, 0))
        w.leiste("Rahmen", vorn, L, M.band[0] - 0.10, M.band[0], 0, 0.10, "lrou")
    for o, t, nr in tun:
        if t == "fenster":
            w.fenster(*o, "Sandstein", 2, True, 0, nr)
        elif t == "schmal":
            w.fenster(*o, "Sandstein", 1, False, 0, nr + 700)
        else:
            tief = 0.5 if t == "arkade" else 0.25
            if st.s < 2:
                w.leibung("Sandstein", *o, tief)
            if t == "arkade":
                w.glasfeld(o[0], o[1], [o[2], o[2] + 2.75, 5.55, 6.15, o[3]], 1.6, -tief, 0, "Bueroglas", 4, 300 + 8 * nr, 0.08, 0.12, [1, 1, 2, 0])
            else:
                w.glasfeld(o[0], o[1], [o[2], o[2] + 0.8, M.schmal - 0.1, M.schmal + 0.6, o[3]], 1.4, -tief, 0, "Bueroglas", 4, 380, 0.08, 0.12)
    glasband(w, M, vorn, L)
    return w


def steg(st, P, y, breit, gitter="Gitter", hoch=1.0, licht=0.0, rohre=(1.0, 0.55), zu=False):
    """Wartungssteg vor der Glasfassade: Gitterrost, Randträger, Geländer. P läuft wie der Umriss, außen rechts"""
    m = len(P)
    Q = []
    for i in range(m):
        a = P[i - 1] if i or zu else None
        c = P[(i + 1) % m] if i < m - 1 or zu else None
        d = (P[i] - a) / np.hypot(*(P[i] - a)) if a is not None else (c - P[i]) / np.hypot(*(c - P[i]))
        if a is not None and c is not None:
            e = (c - P[i]) / np.hypot(*(c - P[i]))
            d = (d + e) / np.hypot(*(d + e))
        Q.append(P[i] + np.array([-d[1], d[0]]) * breit)
    for i in range(m if zu else m - 1):
        j = (i + 1) % m
        p, q, a, b = P[i], P[j], Q[i], Q[j]
        L = float(np.hypot(*(b - a)))
        st.eck(gitter, [(a[0], y, a[1]), (b[0], y, b[1]), (q[0], y, q[1]), (p[0], y, p[1])], (0.9, 1, 0.5, 0))
        st.eck(gitter, [(p[0], y - 0.09, p[1]), (q[0], y - 0.09, q[1]), (b[0], y - 0.09, b[1]), (a[0], y - 0.09, a[1])], (0.6, 1, 0.5, 0))
        w = Wand(st, a, b)
        w.recht("Gitter", 0, L, y - 0.14, y + 0.05, 0.0, (1, 0, 0.5, 0))
        if licht:                            # Leuchtlinie an der Kante; aus der Ferne breiter, damit sie nicht flimmert
            w.recht("Gitter", 0, L, y - (0.10 if st.s == 0 else 0.18), y + (0.03 if st.s == 0 else 0.10), 0.03, (1, 0, 0.5, licht))
        if st.s == 2:
            continue
        for k, h in enumerate(rohre):
            if st.s == 0 or k == 0:
                w.recht("Stahl", 0, L, y + hoch * h - 0.03, y + hoch * h + 0.02, 0.0)
                if st.s == 0:                # Innenseite, sonst fehlt das Geländer beim Blick von innen
                    Wand(st, b, a).recht("Stahl", 0, L, y + hoch * h - 0.03, y + hoch * h + 0.02, 0.03)
                    w.lage("Stahl", 0, L, y + hoch * h + 0.02, -0.03, 0.0, True)
        if st.s == 0:
            n = max(1, int(round(L / 1.6)))
            for k in range(n):
                w.leiste("Stahl", L * k / n, L * k / n + 0.05, y, y + hoch, -0.05, 0.0, "lr")


def westriegel(st):
    """Langer Bau an der Ammonstraße südlich des Hochhauses"""
    M = WEST
    A, E = (-37.8, 66.0), (-37.8, 160.2)
    w = fassade(st, A, E, M, "stein", [(29.6, 33.6), (74.0, 78.0)])
    for u in (29.8, 74.2):
        schlitz(w, u, u + 3.6, M, 0.12)
    w = giebel(st, (-37.8, 160.2), (-23.4, 160.2), M, "Sandstein", 5.4, 1.7)
    w = fassade(st, (-23.4, 160.2), (-23.4, 60.0), M, "stein", [(40.0, 44.6)], licht=0.42)
    schlitz(w, 40.2, 44.4, M, 0.12)
    P = [(-37.8, 62.0), (-37.8, 160.2), (-23.4, 160.2), (-23.4, 60.0)]
    kragdach(st, P, [3.6, 3.6, 3.3, 0.0], M.dach, 0.35)
    d = M.dach + 0.25
    st.kasten("Stahl", -35.6, -30.4, d, d + 2.4, 105.0, 110.4)
    st.kasten("Stahl", -35.6, -30.4, d, d + 2.4, 151.0, 155.4)
    if st.s < 2:
        for x, z in ((-29.0, 79.0), (-27.6, 80.0), (-32.0, 98.0), (-32.6, 103.0), (-31.4, 120.0), (-32.4, 143.0)):
            st.kasten("Stahl", x - 0.7, x + 0.7, d, d + 1.0, z - 0.5, z + 0.5)


# ---------------------------------------------------------------- Hochhaus

MT = np.array([-35.0, 53.4])
R = 13.4


def kreis(r, n=48, a0=0.0):
    """Punkte gegen den Uhrzeigersinn auf der Karte, Winkel 0 im Osten"""
    return [MT + r * np.array([math.cos(a), -math.sin(a)]) for a in a0 + np.arange(n) * 2 * math.pi / n]


def ring(st, mat, r0, r1, y0, y1, n=48, oben=True, c0=(1, 1, 0.5, 0), c1=(1, 1, 0.5, 0), welle=0.0):
    """Kreisring zwischen r0 (Höhe y0) und r1 (Höhe y1), Oberseite oder Untersicht. welle dunkelt das Kunstlicht an jeder zweiten Teilung ab"""
    I, A = kreis(r0, n), kreis(r1, n)
    for i in range(n):
        j = (i + 1) % n
        b0, b1 = 2 * math.pi * i / n * r1, 2 * math.pi * (i + 1) / n * r1
        p = [(A[i][0], y1, A[i][1]), (A[j][0], y1, A[j][1]), (I[j][0], y0, I[j][1]), (I[i][0], y0, I[i][1])]
        uv = [(b0, r1 - r0), (b1, r1 - r0), (b1, 0), (b0, 0)]
        d = lambda q, k: (*q[:3], q[3] * (1.0 - welle * (k % 2 == 0)))          # noqa: E731
        c = [d(c1, i), d(c1, i + 1), d(c0, i + 1), d(c0, i)]
        if not oben:
            p, uv, c = p[::-1], uv[::-1], c[::-1]
        st.eck(mat, p, c, uv)


def mantel(st, mat, r, y0, y1, n=48, col=(1, 1, 0.5, 0), innen=False):
    K = kreis(r, n)
    for i in range(n):
        a, b = K[i], K[(i + 1) % n]
        m = [np.array([p[0] - MT[0], 0, p[1] - MT[1]]) / r for p in (a, b)]
        p = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        q = 2 * math.pi * r / n
        uv = [(i * q, y0), ((i + 1) * q, y0), ((i + 1) * q, y1), (i * q, y1)]
        N = [m[0], m[1], m[1], m[0]]
        if innen:
            p, uv, N = p[::-1], uv[::-1], [-x for x in N[::-1]]
        st.quad(mat, p, N, uv, col)


def turm(st):
    n = 48
    K = kreis(R, n)
    y0, hg = 12.9, 3.44
    west = lambda i: abs((i + 0.5) - n / 2) < 1.6          # noqa: E731  hier steht die Doppelscheibe
    # Regelgeschosse
    for g in range(13):
        y = y0 + g * hg
        for i in range(n):
            if west(i):
                continue
            w = Wand(st, K[i], K[(i + 1) % n], 9000 + i // 2)
            z = zufall(9000, i // 3, g)
            a, o = y + 0.12, y + hg - 0.16
            um = ((i % 3) - 1) * -w.L + w.L / 2
            w.scheibe("Turmglas", 0, w.L, a, o, 0.0, um, 1.5 * w.L, 0, z)
            if st.s == 2:
                continue
            w.recht("Rahmen", 0, w.L, y - 0.16, y + 0.12, 0.02, (0.8, 0, 0.5, 0))
            if st.s == 0:
                w.leiste("Stahl", -0.035, 0.035, a, o, 0, 0.10, "lr")
                w.leiste("Stahl", w.L / 2 - 0.03, w.L / 2 + 0.03, a, o, 0, 0.07, "lr")
                w.leiste("Stahl", 0, w.L, y + 0.95, y + 1.01, 0, 0.06, "ou")
                w.leiste("Stahl", 0, w.L, y + 2.62, y + 2.68, 0, 0.06, "ou")
            else:
                w.recht("Stahl", -0.04, 0.04, a, o, 0.04)
                w.recht("Stahl", 0, w.L, y + 0.92, y + 1.02, 0.04)
        S = [K[(n // 2 + 2 + k) % n] for k in range(n - 3)]
        steg(st, S, y, 1.15, "Gitter", 1.0, 1.0 if g > 9 else 0.0)
    oben = y0 + 13 * hg
    # Zurückgesetztes Dachgeschoss und runder Dachring
    I = kreis(R - 1.2, n)
    ring(st, "Beton", R - 2.0, R + 0.1, oben, oben)
    for i in range(n):
        w = Wand(st, I[i], I[(i + 1) % n], 9700)
        w.glasfeld(0, w.L, [oben, oben + 2.1], w.L, 0, 0, "Turmglas", 1, 77 + i // 3, 0.08, 0.08)
    ring(st, "Lamelle", R - 1.2, R + 0.9, oben + 2.1, oben + 2.75, n, False, (0.75, 1, 0.5, 1), (1, 1, 0.5, 0.55), 0.5 if st.s < 2 else 0.0)
    mantel(st, "Stahl", R + 0.9, oben + 2.75, oben + 2.95)
    ring(st, "Dachblech", 8.0, R + 0.9, oben + 2.35, oben + 2.95)
    mantel(st, "Dachblech", 8.0, oben + 1.2, oben + 2.35, n, (0.8, 0, 0.5, 0), True)
    st.flaeche("Kies", [tuple(p) for p in kreis(8.0, 24)], oben + 1.2, (0.85, 0, 0.5, 0))
    for a, b, c, d, h in ((-40.0, -36.0, 50.0, 52.6, 2.0), (-35.0, -29.5, 53.0, 56.0, 2.4), (-39.0, -34.5, 55.5, 58.0, 1.6), (-33.0, -30.0, 48.0, 50.5, 1.8)):
        st.kasten("Stahl", a, b, oben + 1.2, oben + 1.2 + h, c, d)
    if st.s < 2:
        st.stab("Stahl", (-37.0, oben + 1.2, 53.0), (-37.0, oben + 8.0, 53.0), 0.07, 5)
        for i in range(0, n, 2):             # Rippen der Untersicht
            a = 2 * math.pi * i / n
            _rip(st, a, R - 1.2, R + 0.8, oben + 2.1, 0.62)
    # Offenes Geschoss über der Eingangszone
    ring(st, "Lamelle", R - 3.4, R + 0.05, y0 - 0.18, y0 - 0.18, n, False, (0.6, 1, 0.5, 0.75), (0.8, 1, 0.5, 0.75))
    mantel(st, "Beton", R + 0.05, y0 - 0.75, y0 + 0.1)
    T = kreis(R - 3.4, 24)
    for i in range(24):
        w = Wand(st, T[i], T[(i + 1) % 24], 9800)
        w.glasfeld(0, w.L, [9.35, y0 - 0.18], w.L / 2, 0, 0, "Bueroglas", 2, 60 + i, 0.08, 0.08)
    ring(st, "Granit", R - 3.4, R + 0.1, 9.35, 9.35)
    if st.s < 2:
        G = kreis(R - 0.1, n)
        for i in range(n):
            w = Wand(st, G[i], G[(i + 1) % n])
            for h in ((1.05, 0.7, 0.35) if st.s == 0 else (1.05,)):
                w.recht("Stahl", 0, w.L, 9.35 + h - 0.03, 9.35 + h + 0.02)
            if st.s == 0:
                w.leiste("Stahl", 0, 0.05, 9.35, 10.4, -0.05, 0, "lr")
    # Lindgrünes Schriftband
    mantel(st, "Lindgruen", R + 0.35, 8.25, 9.35, n, (1, 0, 0.5, 0.55))
    ring(st, "Stahl", R - 0.6, R + 0.35, 9.35, 9.35)
    ring(st, "Lamelle", R - 3.2, R + 0.35, 8.25, 8.25, n, False, (0.6, 1, 0.5, 0.9), (0.9, 1, 0.5, 0.9))
    text = "WORLD TRADE CENTER DRESDEN"
    for mitte in (224, 138, 280):            # Winkel der Textmitte, 180 = Westen. Ein Schriftzug misst 51 Grad, der Pfeiler verdeckt 166 bis 195
        r, hoch, weite = R + 0.40, 0.66, 0.72
        breite = len(text) * hoch * weite
        def ort(x, h, r=r, m=math.radians(mitte), b=breite):
            a = m + (x - b / 2) / r
            v = np.array([math.cos(a), 0.0, -math.sin(a)])
            return np.array([MT[0], 8.47 + h, MT[1]]) + v * r, v
        if st.s < 2 or mitte == 224:
            schrift(st, "Schrift", ort, text, hoch, weite, 0.16)
    # Eingangszone: Pfeiler, dahinter eingezogene Glaswand
    F = kreis(R - 3.0, 24)
    for i in range(24):
        w = Wand(st, F[i], F[(i + 1) % 24], 9900)
        w.glasfeld(0, w.L, [EG - 0.4, 5.1, 5.35, 8.25], w.L / 2, 0, 1, "Bueroglas", 2, 90 + i, 0.09, 0.10)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        if abs(a - math.pi) < 0.2:
            continue
        r = np.array([math.cos(a), -math.sin(a)])
        t = np.array([-math.sin(a), -math.cos(a)])
        E = [MT + r * q + t * s for q, s in ((R - 0.05, -0.75), (R - 0.05, 0.75), (R - 1.15, 0.75), (R - 1.15, -0.75))]
        for i in range(4):
            Wand(st, E[i], E[(i + 1) % 4]).recht("Beton", 0, math.dist(E[i], E[(i + 1) % 4]), UNTEN, y0 - 0.6)
    # Doppelscheibe im Westen mit Fensterstreifen dazwischen
    kopf = oben + 4.3
    for a, b in ((-3.1, -1.05), (1.05, 3.1)):
        st.kasten("Beton", -50.1, -46.4, UNTEN, kopf, 53.4 + a, 53.4 + b)
    st.kasten("Beton", -50.1, -46.4, kopf - 1.7, kopf, 53.4 - 1.05, 53.4 + 1.05, (1, 1, 0.5, 0), True)
    st.kasten("Beton", -50.0, -46.4, 9.4, 12.9, 53.4 - 1.05, 53.4 + 1.05, (1, 1, 0.5, 0), True)
    w = Wand(st, (-49.3, 53.4 - 1.05), (-49.3, 53.4 + 1.05), 9950)
    for g in range(13):
        y = y0 + g * hg
        w.glasfeld(0, 2.1, [y, y + 1.0, y + hg - 0.45, y + hg], 1.05, 0, 0, "Bueroglas", 2, 40 + g, 0.10, 0.12)
    # Gläserner Aufzugsschacht an der Passage
    E = [(-22.6, 60.4), (-19.9, 60.4), (-19.9, 47.0), (-22.6, 47.0)]
    for i in range(3):
        w = Wand(st, E[i], E[i + 1], 9960 + i)
        ys = [EG] + [12.9 + hg * g for g in range(14)]
        w.glasfeld(0, w.L, ys, 1.35, 0, 2, "Bueroglas", 5, 20, 0.10, 0.10)
    st.flaeche("Dachblech", E, 12.9 + hg * 13)


def _rip(st, a, r0, r1, y, steigt):
    v, t = np.array([math.cos(a), -math.sin(a)]), np.array([-math.sin(a), -math.cos(a)]) * 0.06
    prof = [(r0, y - 0.5), (r1, y + steigt - 0.12), (r1, y + steigt - 0.02), (r0, y - 0.02)]
    p = lambda s, r, h: (MT[0] + v[0] * r + t[0] * s, h, MT[1] + v[1] * r + t[1] * s)          # noqa: E731
    st.eck("Rahmen", [p(1, *q) for q in prof][::-1], (0.9, 0, 0.5, 0))
    st.eck("Rahmen", [p(-1, *q) for q in prof], (0.9, 0, 0.5, 0))


# ---------------------------------------------------------------- Hotel und Südteil

def sued(st):
    def seite(A, E, H, mat, geschosse, hotel=False, unten=UNTEN):
        """Putzbau: unten hohe Fenster, darüber gleichmäßige Reihen, am Hotel Paare und bodentiefe Fenster im Wechsel und ein Fensterband oben"""
        w = Wand(st, A, E)
        L = w.L
        oeff, tun = [], []
        n = max(1, int(round(L / (3.0 if hotel else 3.4))))
        b = L / n
        hg = (H - 0.9 - 6.6 - 1.6) / geschosse
        for k in range(n):
            m = (k + 0.5) * b
            o = (m - 1.05, m + 1.05, EG + 0.5, EG + 2.9)
            if unten < 1:
                oeff.append(o)
                tun.append((o, 2, 1, 1000 + k))
            for g in range(geschosse):
                y = 6.6 + 1.6 + g * hg
                if y < unten + 0.3:
                    continue
                if hotel and k % 4 == 1:
                    o = (m - 0.85, m + 0.85, y + 0.12, y + 2.35)
                    oeff.append(o)
                    tun.append((o, 2, 0, k + 60 * g))
                else:
                    for s in ((-0.72, 0.72) if hotel else (0.0,)):
                        h = 0.36 if hotel else 0.68
                        o = (m + s - h, m + s + h, y + 0.85, y + 2.3)
                        oeff.append(o)
                        tun.append((o, 1, 0, k + 60 * g))
        w.flaeche(mat, unten, H + 0.45, oeff, col=(1, 0, 0.5, 0))
        for o, f, a, nr in tun:
            w.fenster(*o, mat, f, f == 2 and a == 0, a, nr, tief=0.2)
        if st.s < 2:
            w.leiste("Granit", 0, L, unten, EG + 0.35 if unten < 1 else unten + 0.01, 0, 0.05, "lro", (0.9, 1, 0.5, 0))
            w.leiste("Dachblech", 0, L, H + 0.37, H + 0.47, -0.3, 0.12, "lrou")
            if hotel:
                w.leiste("Rotbraun", 0, L, 6.5, 6.75, 0, 0.12, "lrou")
        return w

    def dach(P, H):
        st.flaeche("Kies", P, H, (0.92, 0, 0.5, 0))
        I = versetzt(P, [-0.3] * len(P))
        for i in range(len(P)):              # Innenseite der Attika
            a, b = I[(i + 1) % len(P)], I[i]
            Wand(st, a, b).recht("Dachblech", 0, math.dist(a, b), H, H + 0.46, 0, (0.9, 0, 0.5, 0))

    # Hotel an der Passagenstraße
    P = [(0.0, 152.0), (0.1, 211.6), (14.4, 210.2), (34.2, 208.4), (32.8, 194.0), (14.4, 195.8), (14.4, 152.0)]
    dach(P, 26.2)
    seite(P[0], P[1], 26.2, "Putzgelb", 6, True)
    seite(P[1], P[3], 26.2, "Putzgelb", 6)
    seite(P[4], P[5], 26.2, "Putzgelb", 6)
    seite(P[5], P[6], 26.2, "Putzgelb", 6)
    # Vordach mit neutralem Schriftzug
    w = Wand(st, P[0], P[1])
    w.leiste("Rotbraun", 5.0, 17.0, 5.6, 6.0, 0, 3.2, "lrou")
    schrift(st, "Weiss", lambda x, h: (w.p(9.0 + x, 6.1 + h, 3.0), w.n), "HOTEL", 0.75, 0.9, 0.16, 0.8)
    # Front an der Straße im Süden und Hofflügel
    Q = [(32.8, 194.0), (34.2, 208.4), (88.6, 203.1), (86.8, 188.8)]
    dach(Q, 26.05)
    seite(Q[1], Q[2], 26.05, "Putz", 6)
    seite(Q[3], Q[0], 26.05, "Putz", 6)
    S = [(55.8, 152.0), (55.8, 191.8), (69.2, 190.5), (69.2, 152.0)]
    dach(S, 22.6)
    seite(S[0], S[1], 22.6, "Putz", 5)
    seite(S[2], S[3], 22.6, "Putz", 5)
    V = [(86.8, 188.8), (88.6, 203.0), (122.0, 199.8), (122.8, 170.9), (108.5, 170.5), (108.0, 186.7)]
    dach(V, 24.1)
    seite(V[1], V[2], 24.1, "Putz", 5)
    seite(V[2], V[3], 24.1, "Putz", 5)
    seite(V[4], V[5], 24.1, "Putz", 5)
    seite(V[5], V[0], 24.1, "Putz", 5)
    schlicht(st, Q[2], Q[3], 23.9, 26.5, "Putz")
    G = [(109.1, 152.0), (108.5, 170.5), (122.8, 170.9), (123.4, 152.0)]
    dach(G, 26.55)
    seite(G[2], G[3], 26.55, "Putz", 6)
    seite(G[0], G[1], 26.55, "Putz", 6)
    schlicht(st, G[1], G[2], 23.9, 27.0, "Putz")
    for x, z, a, b, h in ((4.0, 160.0, 7.0, 13.0, 2.6), (9.0, 198.0, 7.0, 8.0, 2.8), (40.0, 198.5, 2.0, 2.0, 1.4), (61.0, 165.0, 2.2, 8.0, 1.2), (72.0, 196.0, 3.0, 3.0, 1.8), (112.0, 178.0, 4.0, 5.0, 2.2)):
        st.kasten("Stahl", x, x + a, 22.6, 26.2 + h if x < 50 or x > 70 else 22.6 + h, z, z + b)


# ---------------------------------------------------------------- Passage

S0, S1 = -23.4, 0.0
SM = (S0 + S1) / 2
KH, STICH = 21.6, 5.6
RB = ((S1 - S0) ** 2 / 4 + STICH ** 2) / (2 * STICH)


def bogen(s):
    return KH + math.sqrt(max(RB * RB - (s - SM) ** 2, 0.0)) - (RB - STICH)


def passage(st):
    n = 18
    W = [math.asin((S1 - SM) / RB) * (2 * i / n - 1) for i in range(n + 1)]
    B = [(SM + RB * math.sin(a), KH + RB * math.cos(a) - (RB - STICH), a) for a in W]
    t0, tn, t1 = 32.5, 39.5, 152.4
    # Glasfelder: je Bogenfeld eine Scheibe über 4,8 m, von beiden Seiten sichtbar
    zt = int(round((t1 - t0) / 4.8))
    for i in range(n):
        (x0, y0, a0), (x1, y1, a1) = B[i], B[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        m = (a0 + a1) / 2
        N = np.array([math.sin(m), math.cos(m), 0.0])
        if st.s == 2:
            st.quad("Dachglas", [(x0, y0, t1), (x1, y1, t1), (x1, y1, t0), (x0, y0, t0)], N, None, (1, 0, zufall(i, 3), 0.5))
            continue
        for k in range(zt):
            za, zb = t0 + (t1 - t0) * k / zt, t0 + (t1 - t0) * (k + 1) / zt
            kenn = 64.0 * (1 + (i * 37 + k * 11) % 5)
            b, h = zb - za, L
            c = (1, b / 8.0, h / 12.0, 1)
            p = [(x0, y0, zb), (x1, y1, zb), (x1, y1, za), (x0, y0, za)]
            uv = [(kenn + b / 2, 0), (kenn + b / 2, h), (kenn - b / 2, h), (kenn - b / 2, 0)]
            st.quad("Dachglas", p, N, uv, c)
            st.quad("Dachglas", p[::-1], -N, uv[::-1], c)
    # Bögen und Pfetten
    if st.s < 2:
        zb = int(round((t1 - t0) / (1.2 if st.s == 0 else 2.4)))
        for k in range(zb + 1):
            t = t0 + (t1 - t0) * k / zb
            haupt = k % (4 if st.s == 0 else 2) == 0
            dick, tief = (0.09, 0.20) if haupt else (0.05, 0.08)
            for i in range(n):
                (x0, y0, a0), (x1, y1, a1) = B[i], B[i + 1]
                v0, v1 = np.array([math.sin(a0), math.cos(a0)]), np.array([math.sin(a1), math.cos(a1)])
                q = lambda x, y, v, d, z: (x - v[0] * d, y - v[1] * d, z)          # noqa: E731
                u = (0, dick)
                mat, c = "Stahl", (0.9, 0, 0.5, 0.25)
                st.eck(mat, [q(x1, y1, v1, tief, t + u[1]), q(x0, y0, v0, tief, t + u[1]), q(x0, y0, v0, tief, t), q(x1, y1, v1, tief, t)][::-1], c)
                st.eck(mat, [q(x0, y0, v0, -0.03, t + u[1]), q(x1, y1, v1, -0.03, t + u[1]), q(x1, y1, v1, -0.03, t), q(x0, y0, v0, -0.03, t)], c)
                if haupt and st.s == 0:
                    st.eck(mat, [q(x0, y0, v0, tief, t + u[1]), q(x1, y1, v1, tief, t + u[1]), q(x1, y1, v1, 0, t + u[1]), q(x0, y0, v0, 0, t + u[1])], c)
                    st.eck(mat, [q(x0, y0, v0, tief, t), q(x1, y1, v1, tief, t), q(x1, y1, v1, 0, t), q(x0, y0, v0, 0, t)][::-1], c)
        for x, y, a in B:
            v = np.array([math.sin(a), math.cos(a), 0.0])
            w = np.array([math.cos(a), -math.sin(a), 0.0]) * 0.035
            o = np.array([x, y, 0.0])
            z = np.array([0, 0, 1.0])
            c = (0.9, 0, 0.5, 0.25)
            for f, d in ((1, 0.03), (-1, -0.07)):
                p = [o + v * d - w + z * t1, o + v * d + w + z * t1, o + v * d + w + z * t0, o + v * d - w + z * t0]
                st.eck("Stahl", p if f > 0 else p[::-1], c)
        for t in np.arange(tn + 4.0, t1 - 6, 6.1):        # aufgestellte Lüfter in zwei Reihen
            for x in (-13.4, -10.6):
                y = bogen(x) + 0.12
                for a, b, c, d in ((-0.6, 0.6, -0.6, -0.48), (-0.6, 0.6, 0.48, 0.6), (-0.6, -0.48, -0.48, 0.48), (0.48, 0.6, -0.48, 0.48)):
                    st.kasten("Weiss", x + a, x + b, y - 0.1, y + 0.14, t + c, t + d)
    # Kämpferträger an beiden Wänden
    for a, b in (((S0 + 0.02, t1), (S0 + 0.02, 60.4)), ((S0 + 0.02, 46.0), (S0 + 0.02, t0)), ((S1 - 0.02, t0), (S1 - 0.02, t1))):
        w = Wand(st, a, b)
        w.leiste("Stahl", 0, w.L, KH - 0.35, KH, 0, 0.30, "lrou", (0.9, 0, 0.5, 0.2))
    # Stirnwände aus Glas mit Türen, von beiden Seiten
    for t, vz in ((tn, -1), (152.0, 1)):
        stirn(st, t, vz)
    if st.s == 2:
        return
    ausstattung(st)


TUEREN = [(-19.6, -16.4), (-7.4, -4.2)]


def stirn(st, t, vz):
    """Glaswand bis unter das Tonnendach. vz: Blickrichtung nach außen (1 Süden, -1 Norden)"""
    m = 15
    X = [S0 + (S1 - S0) * i / m for i in range(m + 1)]
    for i in range(m):
        a, b = X[i], X[i + 1]
        tuer = any(a < q1 - 0.1 and b > q0 + 0.1 for q0, q1 in TUEREN)
        unten = 5.2 if tuer else EG
        ys = [unten] + [y for y in np.arange(5.2, 27.0, 2.3) if unten < y < min(bogen(a), bogen(b)) - 0.5]
        for k in range(len(ys)):
            y0 = ys[k]
            if k + 1 < len(ys):
                o = [(a, y0), (b, y0), (b, ys[k + 1]), (a, ys[k + 1])]
            else:
                o = [(a, y0), (b, y0), (b, bogen(b)), (a, bogen(a))]
            if st.s == 2:
                p = [(x, y, t + 0.02 * vz) for x, y in o]
                st.quad("Dachglas", p if vz > 0 else p[::-1], (0, 0, vz), None, (1, 0, zufall(i, k, 4), 0.5))
                continue
            h = max(q[1] for q in o) - y0
            kenn = 64.0 * (1 + (i * 17 + k * 29) % 5)
            c = (1, (b - a) / 8.0, h / 12.0, 1)
            p, uv = [(x, y, t) for x, y in o], [(kenn + x - (a + b) / 2, y - y0) for x, y in o]
            st.quad("Dachglas", p, (0, 0, 1), uv, c)
            st.quad("Dachglas", p[::-1], (0, 0, -1), uv[::-1], c)
    if st.s == 2:
        return
    for i in range(1, m):
        if any(q0 + 0.1 < X[i] < q1 - 0.1 for q0, q1 in TUEREN):
            st.kasten("Stahl", X[i] - 0.03, X[i] + 0.03, 5.2, bogen(X[i]) - 0.05, t - 0.03, t + 0.03)
        else:
            st.kasten("Stahl", X[i] - 0.03, X[i] + 0.03, EG, bogen(X[i]) - 0.05, t - 0.03, t + 0.03)
    for y in np.arange(5.2, 27.0, 2.3):
        x = [q for q in np.linspace(S0, S1, 200) if bogen(q) > y + 0.05]
        if x:
            st.kasten("Stahl", x[0], x[-1], y - 0.025, y + 0.025, t - 0.025, t + 0.025, boden=True)
    for i in range(18):                      # Randbogen
        a, b = S0 + (S1 - S0) * i / 18, S0 + (S1 - S0) * (i + 1) / 18
        st.stab("Stahl", (a, bogen(a) - 0.12, t), (b, bogen(b) - 0.12, t), 0.11, 6)
    for x in (-15.2, -11.7, -8.2):           # drei weiße Lüfter im Scheitel
        for a, b, c, d in ((-0.7, 0.7, -0.7, -0.56), (-0.7, 0.7, 0.56, 0.7), (-0.7, -0.56, -0.56, 0.56), (0.56, 0.7, -0.56, 0.56)):
            st.kasten("Weiss", x + a, x + b, 23.0 + c, 23.0 + d, t - 0.09, t + 0.09, boden=True)
    # Portale: weiße Stahlrahmen vor den Türen
    for q0, q1 in TUEREN:
        z = sorted((t, t + vz * 3.4))
        for x in (q0 - 0.4, q1 + 0.4):
            for zz in (z[0] + 0.1, z[1] - 0.1):
                st.kasten("Weiss", x - 0.09, x + 0.09, 1.6, 6.4, zz - 0.09, zz + 0.09)
            for y in (3.9, 5.1, 6.3):
                st.kasten("Weiss", x - 0.06, x + 0.06, y - 0.06, y + 0.06, z[0], z[1], boden=True)
        for y in (5.1, 6.3):
            for zz in (z[0] + 0.1, z[1] - 0.1):
                st.kasten("Weiss", q0 - 0.4, q1 + 0.4, y - 0.06, y + 0.06, zz - 0.06, zz + 0.06, boden=True)
        for k in range(1, 4):
            x = q0 - 0.4 + (q1 - q0 + 0.8) * k / 4
            st.kasten("Weiss", x - 0.04, x + 0.04, 5.1, 6.3, z[1 if vz > 0 else 0] - 0.04 * vz - 0.04, z[1 if vz > 0 else 0] - 0.04 * vz + 0.04, boden=True)


def boden(st):
    """Belag der Passage und des Vorplatzes: liegt knapp über dem Gelände und steigt mit ihm zur Passage hin an"""
    st.flaeche("Granit", [(S0, 39.5), (S0, 152.0), (S1, 152.0), (S1, 39.5)], EG, (1, 1, 0.5, 0.5))
    y = lambda t: 2.03 + 0.45 * t / 39.5          # noqa: E731
    g = lambda P: st.eck("Granit", P, (1, 1, 0.5, 0.16))          # noqa: E731
    X0 = -23.8
    for a, b in ((0.0, 13.0), (13.0, 26.0), (26.0, 39.5)):
        g([(X0, y(b), b), (S1, y(b), b), (S1, y(a), a), (X0, y(a), a)])
    g([(X0, y(0), 0.0), (S1, y(0), 0.0), (S1, 1.55, -3.4), (X0, 1.60, -3.4)])
    g([(X0 - 0.6, 1.9, 30.0), (X0, y(30.0), 30.0), (X0, y(0), 0.0), (X0 - 0.6, 1.7, 0.0)])
    g([(S0, 1.95, 156.5), (S1, 1.95, 156.5), (S1, EG, 152.0), (S0, EG, 152.0)])
    for x, d in ((X0, -0.6), (S1, 0.6)):
        q = [(x, y(0), 0.0), (x, 1.55, -3.4), (x, 0.9, -3.4), (x, 0.9, 0.0)]
        g(q if d < 0 else q[::-1])


def ausstattung(st):
    boden(st)
    # Wasserbecken mit Steinrand
    a, b, c, d = -9.2, -6.4, 58.0, 76.0
    for q in ((a, b, c, c + 0.35), (a, b, d - 0.35, d), (a, a + 0.35, c + 0.35, d - 0.35), (b - 0.35, b, c + 0.35, d - 0.35)):
        st.kasten("Granit", q[0], q[1], EG, EG + 0.45, q[2], q[3])
    st.flaeche("Wasser", [(a + 0.35, c + 0.35), (a + 0.35, d - 0.35), (b - 0.35, d - 0.35), (b - 0.35, c + 0.35)], EG + 0.34)
    for i, t in enumerate(np.arange(46.0, 148.0, 8.5)):       # Pflanzkübel mit Bäumchen
        for x in ((-17.6,) if 55 < t < 79 else (-17.6, -7.4)):
            r = 0.62
            K = [(x + r * math.cos(w), t - r * math.sin(w)) for w in np.arange(10) * math.pi / 5]
            for k in range(10):
                Wand(st, K[k], K[(k + 1) % 10]).recht("Beton", 0, math.dist(K[k], K[(k + 1) % 10]), EG, EG + 0.75, 0, (1, 1, 0.5, 0.31))
            st.flaeche("Laub", K, EG + 0.72, (1, 0, 0.5, 0.31))
            st.stab("Rotbraun", (x, EG + 0.7, t), (x, EG + 2.4, t), 0.05, 5)
            krone(st, (x, EG + 3.0, t), 0.95, i)
    M = WEST
    for t in np.arange(43.8, 150.0, 7.63):                    # Kugelleuchten an Auslegern
        for x, v in ((S1, -1), (S0, 1)):
            if v > 0 and 45.0 < t < 61.5:
                continue
            st.stab("Rahmen", (x, 7.6, t), (x + v * 1.3, 7.9, t), 0.03, 4)
            kugel(st, (x + v * 1.3, 7.6, t), 0.24)
    for t in np.arange(51.4, 146.0, 15.3):                    # Fahnen
        st.stab("Stahl", (S1, 14.6, t), (S1 - 1.5, 15.1, t), 0.03, 4)
        for f in (1, -1):
            p = [(S1 - 0.35, 11.2, t), (S1 - 1.35, 11.2, t), (S1 - 1.35, 15.0, t), (S1 - 0.35, 14.7, t)]
            st.eck("Lindgruen", p if f < 0 else p[::-1], (1, 0, 0.5, 0.2))
    for x, t in ((-12.6, 84.0), (-12.2, 88.6), (-15.0, 86.4), (-12.4, 116.0), (-15.2, 118.6), (-12.8, 121.4)):      # Schirme und Tische
        st.stab("Stahl", (x, EG, t), (x, EG + 2.7, t), 0.03, 5)
        E = [(x + 1.5 * math.cos(w), EG + 2.3, t - 1.5 * math.sin(w)) for w in np.arange(8) * math.pi / 4]
        for k in range(8):
            p = [E[k], E[(k + 1) % 8], (x, EG + 2.8, t)]
            st.eck("Weiss", p, (1, 0, 0.5, 0))
            st.eck("Weiss", p[::-1], (0.8, 0, 0.5, 0.2))
        st.kasten("Rahmen", x - 0.4, x + 0.4, EG + 0.70, EG + 0.74, t - 0.4, t + 0.4, boden=True)
        for u, v in ((-0.95, 0), (0.95, 0), (0, -0.95), (0, 0.95)):
            st.kasten("Rahmen", x + u - 0.2, x + u + 0.2, EG + 0.42, EG + 0.46, t + v - 0.2, t + v + 0.2, boden=True)
            for a, b in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
                st.stab("Rahmen", (x + u + a, EG, t + v + b), (x + u + a, EG + 0.42, t + v + b), 0.015, 3)
    # Vorplatz: Leuchtstele, Fahnenmaste
    st.kasten("Leuchte", -3.6, -2.7, 2.0, 11.5, 30.6, 31.1, (1, 0, 0.5, 1))
    for k in range(4):
        st.kasten("Stahl", -3.65, -2.65, 3.6 + k * 2.1, 3.66 + k * 2.1, 30.55, 31.15, boden=True)
    for t in (3.0, 7.5, 12.0):
        st.stab("Weiss", (-20.5, 1.6, t), (-20.5, 10.2, t), 0.06, 7)
    for t in (164.0, 170.0, 176.0, 182.0):
        st.stab("Weiss", (-14.5, 1.5, t), (-14.5, 11.5, t), 0.06, 7)


def krone(st, o, r, seed):
    """Kleine geschnittene Kugelkrone. Nah: dunkler Kern und darüber Blattbüschel mit den Normalen der Kugel, sonst schimmert jedes Blatt anders.
    Mittel: nur die Kugel, leicht verbeult"""
    rn = np.random.default_rng(seed)
    o = np.array(o, float)
    n, m = (9, 6) if st.s == 0 else (8, 5)
    f = 0.90 + 0.16 * rn.random((m + 1, n))
    rr = r * (0.84 if st.s == 0 else 1.0)

    def p(j, i):
        a, b = math.pi * j / m, 2 * math.pi * (i % n) / n
        d = np.array([math.sin(a) * math.cos(b), math.cos(a), -math.sin(a) * math.sin(b)])
        return o + rr * (1.0 if j in (0, m) else f[j][i % n]) * d, d

    for j in range(m):
        for i in range(n):
            e = [p(j + 1, i), p(j + 1, i + 1), p(j, i + 1), p(j, i)]
            e = e if 0 < j < m - 1 else (e[:3] if j == 0 else [e[0], e[2], e[3]])
            hell = 0.25 if st.s == 0 else 0.75 - 0.45 * j / m
            st.quad("Laub", [q[0] for q in e], [q[1] for q in e], None, (hell, 0, 0.5, 0.45))
    if st.s:
        return
    for k in range(300):                      # gleichmäßig über die Kugel (goldener Winkel), etwas gestreut
        y = 1 - 2 * (k + 0.5) / 300
        w = k * 2.39996 + rn.random() * 0.5
        d = np.array([math.sqrt(1 - y * y) * math.cos(w), y, -math.sqrt(1 - y * y) * math.sin(w)])
        g = d + (rn.random(3) - 0.5) * 1.1       # Blattebene kippt gegen die Kugel
        g /= np.linalg.norm(g)
        u = np.cross(g, rn.random(3) - 0.5)
        u /= np.linalg.norm(u)
        v = np.cross(g, u)
        c = o + d * r * (0.86 + 0.17 * rn.random())
        l, b = 0.13 + 0.06 * rn.random(), 0.07 + 0.03 * rn.random()
        hell = float(np.clip(0.45 + 0.35 * y + 0.4 * (rn.random() - 0.3), 0.1, 1.0))
        st.quad("Laub", [c - u * l, c - v * b, c + u * l, c + v * b], [d] * 4, None, (hell, 0, 0.5, 0.45))


def kugel(st, o, r, n=8, m=5):
    p = lambda j, i: np.array([math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.cos(math.pi * j / m), -math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n)])          # noqa: E731
    for j in range(m):
        for i in range(n):
            N = [p(j + 1, i), p(j + 1, i + 1), p(j, i + 1), p(j, i)]
            st.quad("Leuchte", [np.array(o) + r * q for q in N], N, None, (1, 0, 0.5, 1))


# ---------------------------------------------------------------- Kollision

def kollision():
    """Begehbare Flächen und Wände, grob. Türen der Passage bleiben offen"""
    K = {}

    def wand(st, P, y0, y1, zu=True):
        for i in range(len(P) if zu else len(P) - 1):
            a, b = P[i], P[(i + 1) % len(P)]
            Wand(st, a, b).recht("K", 0, math.dist(a, b), y0, y1)

    def block(name, P, y1):
        st = K.setdefault(name, Stufe(0))
        wand(st, P, UNTEN - 0.5, y1)
        st.flaeche("K", P, y1)

    block("kamm1", [(0, 0), (0, 45.8), (14.4, 45.8), (14.4, 14.4), (68.4, 14.4), (68.4, 0)], NIEDRIG.dach + 0.25)
    block("kamm1", [(14.4, 14.4), (14.4, 45.8), (38.6, 45.8), (38.6, 14.4)], 8.8)
    block("kamm1", [(46.2, 14.4), (46.2, 27.8), (54.7, 27.8), (54.7, 14.4)], 7.2)
    block("kamm2", [(0, 45.8), (0, 91.7), (14.4, 91.7), (14.4, 60.3), (54.8, 60.3), (54.8, 45.8)], HOCH.dach + 0.25)
    block("kamm2", [(14.4, 60.3), (14.4, 91.7), (32.0, 91.7), (32.0, 60.3)], 8.8)
    block("kamm2", [(32.0, 60.3), (32.0, 91.7), (46.1, 91.7), (46.1, 60.3)], 5.15)
    block("kamm3", [(0, 91.7), (0, 152.0), (123.8, 152.0), (123.8, 137.7), (14.4, 137.7), (14.4, 106.2), (54.8, 106.2), (54.8, 91.7)], HOCH.dach + 0.25)
    block("kamm3", [(14.4, 106.2), (14.4, 130.1), (46.5, 130.1), (46.5, 106.2)], 10.45)
    block("bug", [(-37.3, 11.2), (-38.1, 40.6), (-37.9, 46.4)] + BOGEN[:-1], WEST.dach + 0.25)
    block("westriegel", [(-37.8, 62.0), (-37.8, 160.2), (-23.4, 160.2), (-23.4, 60.0)], WEST.dach + 0.25)
    block("turm", [tuple(p) for p in kreis(R - 3.0, 16)], 12.7)
    block("turm", [tuple(p) for p in kreis(R, 24)], 57.8)
    st = K["turm"]
    for a, b in ((-3.1, -1.05), (1.05, 3.1)):
        wand(st, [(-50.1, 53.4 + a), (-50.1, 53.4 + b), (-46.4, 53.4 + b), (-46.4, 53.4 + a)], 0, 60)
    wand(st, [(-22.6, 60.4), (-19.9, 60.4), (-19.9, 47.0), (-22.6, 47.0)], 0, 57)
    block("sued", [(0.0, 152.0), (0.1, 211.6), (14.4, 210.2), (34.2, 208.4), (32.8, 194.0), (14.4, 195.8), (14.4, 152.0)], 26.2)
    block("sued", [(32.8, 194.0), (34.2, 208.4), (88.6, 203.1), (86.8, 188.8)], 26.05)
    block("sued", [(55.8, 152.0), (55.8, 191.8), (69.2, 190.5), (69.2, 152.0)], 22.6)
    block("sued", [(86.8, 188.8), (88.6, 203.0), (122.0, 199.8), (122.8, 170.9), (108.5, 170.5), (108.0, 186.7)], 24.1)
    block("sued", [(109.1, 152.0), (108.5, 170.5), (122.8, 170.9), (123.4, 152.0)], 26.55)
    st = K.setdefault("passage", Stufe(0))
    boden(st)
    for t in (39.5, 152.0):
        x = S0
        for q0, q1 in TUEREN + [(S1, S1)]:
            wand(st, [(x, t), (q0, t)], EG - 0.5, 21.0, False)
            x = q1
    wand(st, [(-9.2, 58.0), (-9.2, 76.0), (-6.4, 76.0), (-6.4, 58.0)], EG, EG + 0.45)
    st.flaeche("K", [(-9.2, 58.0), (-9.2, 76.0), (-6.4, 76.0), (-6.4, 58.0)], EG + 0.45)
    P = [(x, bogen(x)) for x in np.linspace(S0, S1, 9)]
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        st.eck("K", [(a, b, 152.4), (c, d, 152.4), (c, d, 32.5), (a, b, 32.5)])
    return K


TEILE = {"turm": turm, "bug": bug, "westriegel": westriegel, "kamm1": kamm1, "kamm2": kamm2, "kamm3": kamm3, "sued": sued, "passage": passage}


def main(ziel, nur=None):
    kol = kollision()
    for name, bau in TEILE.items():
        if nur and name not in nur:
            continue
        knoten = {}
        for i, s in enumerate(("nah", "mittel", "fern")):
            st = Stufe(i)
            bau(st)
            knoten["%s_%s" % (name, s)] = st.n
        k = kol[name].n
        k.teile = {"K": [q for l in k.teile.values() for q in l]}
        knoten[name + "_kollision"] = k
        schreibe("%s/%s.glb" % (ziel, name), knoten)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
