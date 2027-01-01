"""Messe Dresden, Hallenkern zwischen Messering und Zur Messe: Foyer, Hallen 1 bis 4, Kopfbauten des Schlachthofs, Gänge der Börse.

    python kern.py

Das amtliche LoD2 führt den ganzen Komplex als einen flachen Klotz von 29 700 m² und 10 m Höhe. Grundriss: LoD2-Umriss und Luftbild 2024, Traufen,
Firste und Dachflächen: Oberflächenmodell DOM1 (alles © GeoSN, dl-de/by-2-0). Hallenmaße gegengeprüft an den Angaben der Messe (Halle 1: 130,8 x 50,4 m,
Halle 2: 180 x 20 m, Halle 3: 75 x 40 m). Fassaden nach freien Fotos bei Wikimedia Commons (DD-Messe-Foyer-1 und -2, DD-Messe-Halle-4, DD-Messe-Pforte-1,
Messehallen dresden1). Nicht durch Fotos belegt und nach den sichtbaren Seiten fortgesetzt: Ostwand von Halle 1, Nordwand von Halle 2, Wände im Hof.
"""
import numpy as np
from kasten import (BODEN, FUSS, GLAS, PUTZ, UP, Dach, Haus, bogen, eck, flachdach, glaswand, kasten_profil, leibung, mauer, oberlichter, oeffnung, reihe,
                    rundstuetze, seite, st, tafelwand, tor, v, wand, zwischen)

H = Haus()


def foyer(n, stufe):
    """Glashalle von 2002 unter einer weit auskragenden Dachplatte auf runden Betonstützen"""
    g = (-82.1, -45.5, -62.5, 26.5)
    u = 4.05                                                           # Untersicht der Dachplatte
    s0, t0, s1, t1 = -88.6, -49.0, -60.0, 29.5
    n.vieleck("MesseUntersicht", [v(s0, u, t0), v(s1, u, t0), v(s1, u, t1), v(s0, u, t1)], (0.8, 1.0, 0.3, 1), None, -UP)
    for a, b in (((s0, t0), (s0, t1)), ((s0, t1), (s1, t1)), ((s1, t1), (s1, t0)), ((s1, t0), (s0, t0))):
        R, L = zwischen(a, b)
        n.vieleck("MesseProfil", [R.p(0, u, 0), R.p(L, u, 0), R.p(L, u + 0.28, 0), R.p(0, u + 0.28, 0)], (1, 0, 0.3, 1), None, R.a)
        n.vieleck("MesseKante", [R.p(-0.12, u + 0.28, -0.12), R.p(L + 0.12, u + 0.28, -0.12), R.p(L + 0.12, 4.72, -0.12), R.p(-0.12, 4.72, -0.12)], (1, 0, 0.3, 1), None, R.a)
        n.vieleck("MesseKante", [R.p(-0.12, u + 0.28, -0.12), R.p(0, u + 0.28, 0), R.p(L, u + 0.28, 0), R.p(L + 0.12, u + 0.28, -0.12)], (1, 0, 0.3, 1), None, -UP)
    m = (s0 + s1) / 2
    n.vieleck("MesseDach", [v(s0 - 0.12, 4.72, t1 + 0.12), v(m, 5.05, t1 + 0.12), v(m, 5.05, t0 - 0.12), v(s0 - 0.12, 4.72, t0 - 0.12)], st(0.3, 0.0))
    n.vieleck("MesseDach", [v(m, 5.05, t1 + 0.12), v(s1 + 0.12, 4.72, t1 + 0.12), v(s1 + 0.12, 4.72, t0 - 0.12), v(m, 5.05, t0 - 0.12)], st(0.3, 0.0))
    for t in (t0 - 0.12, t1 + 0.12):
        q = [v(s0 - 0.12, 4.72, t), v(s1 + 0.12, 4.72, t), v(m, 5.05, t)]
        n.vieleck("MesseKante", q if t > 0 else q[::-1], (1, 0, 0.3, 1))
    # Glaswände, an der Westseite von vier runden Windfängen mit Drehtüren unterbrochen (Umriss im LoD2)
    tueren = (-16.25, -11.75, -7.25, -2.75)
    riegel = (0.45, 2.75)
    for r in "NOS":
        R, L = seite(r, *g)
        glaswand(n, stufe, R, 0, L, BODEN, u, 1.52, riegel)
    R, L = seite("W", *g)
    x = 0.0
    for tm in tueren + (None,):
        b = L if tm is None else tm - g[1] - 1.25
        if b - x > 0.4:
            glaswand(n, stufe, R, x, b, BODEN, u, 1.52, riegel)
        if tm is not None:
            xm = tm - g[1]
            glaswand(n, stufe, R, xm - 1.25, xm + 1.25, 0.65, u, 1.25, (2.75,))
            k = 12 if stufe == 0 else 6
            w = np.linspace(0, np.pi, k + 1)
            p = [R.p(xm - 1.25 * np.cos(a), 0, -1.3 * np.sin(a)) for a in w]
            for q0, q1 in zip(p[:-1], p[1:]):
                n.vieleck("MesseWindfang", [q0 + UP * BODEN, q1 + UP * BODEN, q1 + UP * 0.42, q0 + UP * 0.42], (1, 0, 0.3, 1))
                n.vieleck("MesseProfil", [q0 + UP * 0.42, q1 + UP * 0.42, q1 + UP * 0.72, q0 + UP * 0.72], (1, 0, 0.3, 1))
            n.vieleck("MesseProfil", [q + UP * 0.72 for q in p], (1, 0, 0.3, 1), None, UP)
            if stufe == 0:
                for a in w[::3]:
                    q = R.p(xm - 1.25 * np.cos(a), 0, -1.32 * np.sin(a))
                    n.stab("MesseProfil", q + UP * BODEN, q + UP * 0.42, kasten_profil(0.05, 0.05), R.a, enden=False)
            x = xm + 1.25
    for t in np.linspace(-43.6, 24.4, 6):
        rundstuetze(n, stufe, -85.4, float(t), BODEN, u)
    for s in (-76.0, -67.0):
        for t in (-47.3, 28.0):
            rundstuetze(n, stufe, s, t, BODEN, u)


def vorplatz(n):
    """Fahnenmasten, Leuchtkästen und Wegweiser vor dem Foyer (Lage nach den Schatten im Luftbild), ohne Beschriftung"""
    for t in (5.0, 7.4, 9.8, 12.2, 14.6):
        n.rohr("MesseKante", [v(-91.2, BODEN - 0.1, t), v(-91.2, 6.6, t)], 0.055, 6, farbe=(1, 0, 0.3, 1))
    for t, f in ((-37.0, "MesseBlau"), (-32.0, "MesseRot")):
        n.quader("MesseKante", (-92.4, BODEN + 0.22, t), (0.5, 0.5, 0.7), farbe=(1, 0, 0.3, 1), ohne=("-y",))
        n.quader("MesseKante", (-92.4, BODEN + 1.45, t), (0.26, 2.0, 1.4), farbe=(1, 0, 0.3, 1))
        for x in (-0.14, 0.14):
            q = [v(-92.4 + x, BODEN + 0.62, t + 0.58), v(-92.4 + x, BODEN + 0.62, t - 0.58), v(-92.4 + x, BODEN + 2.3, t - 0.58), v(-92.4 + x, BODEN + 2.3, t + 0.58)]
            n.vieleck(f, q if x > 0 else q[::-1], (1, 0, 0.3, 1))
    n.quader("MesseBlau", (-92.0, BODEN + 2.4, 22.4), (0.3, 4.8, 1.3), farbe=(1, 0, 0.3, 1), ohne=("-y",))
    for x in (-0.16, 0.16):
        q = [v(-92.0 + x, BODEN + 0.9, 22.95), v(-92.0 + x, BODEN + 0.9, 21.85), v(-92.0 + x, BODEN + 2.4, 21.85), v(-92.0 + x, BODEN + 2.4, 22.95)]
        n.vieleck("MesseRand", q if x > 0 else q[::-1], (1, 0, 0.3, 1))


def _schopfgiebel(n, stufe, D, ende):
    """Westgiebel der Markthallen: hohe Sprossenfenster zwischen Sockel und Schopf"""
    L = D.v1 - D.v0
    m = L / 2
    lo = [eck(m + d - 0.62, m + d + 0.62, 0.15, 2.05) for d in (-1.35, 1.35)] + [eck(m + d - 0.62, m + d + 0.62, 2.85, 3.70) for d in (-1.35, 1.35)]
    lo += [eck(m + d - 0.48, m + d + 0.48, 6.15, 6.80) for d in (-1.45, 0, 1.45)]
    R, L = D.giebelwand(n, stufe, ende, lo, 1.55)
    for o in lo:
        oeffnung(n, stufe, R, o, teilung=0.36, senk=(0.25, 0.5, 0.75))


def _flanke(n, stufe, R, L, y1, zahl, rand=2.0, paar=True, unten=(0.15, 1.75), oben=(2.45, 3.25), sockel=1.55, tueren=()):
    """Lange Hallenseite: Fensterpaare in zwei Reihen"""
    lo, fe = [], []
    for x in reihe(L, zahl, 2.6 if paar else 1.3, rand):
        if any(a - 1.4 < x < b + 1.4 for a, b, _ in tueren):
            continue
        for d in ((-0.72, 0.72) if paar else (0.0,)):
            for ya, yb in (unten, oben):
                fe.append(eck(x + d - 0.55, x + d + 0.55, ya, yb))
    for a, b, h in tueren:
        lo.append(eck(a, b, FUSS, BODEN + h))
    mauer(n, stufe, R, L, y1, fe + lo, None, PUTZ, sockel)
    for o in fe:
        oeffnung(n, stufe, R, o, teilung=0.4, senk=(1 / 3, 2 / 3))
    for a, b, h in tueren:
        tor(n, stufe, R, a, b, BODEN, BODEN + h, felder=max(2, int((b - a) / 1.1)), glas=True)


def _torbau(n, stufe, s0, t0, s1, t1, y):
    """Niedriger Vorbau zwischen zwei Giebeln: großes Falttor, Ziegelband über der Traufe"""
    R, L = seite("W", s0, t0, s1, t1)
    a, b = L / 2 - 2.1, L / 2 + 2.1
    o = eck(a, b, FUSS, 1.55)
    mauer(n, stufe, R, L, y, [o], None, PUTZ, 1.55)
    tor(n, stufe, R, a, b, BODEN, 1.55, felder=4, glas=True)
    for yb in (2.15, y - 0.12):
        q = [R.p(0, yb, -0.42), R.p(L, yb, -0.42), R.p(L, yb + 0.42, 0.0), R.p(0, yb + 0.42, 0.0)]
        n.vieleck("MesseZiegel", q, st(0.35, 1.0), None, None, True)
    flachdach(n, stufe, s0, t0, s1, t1, y + 0.02, kante=None)


def halle4(n, stufe):
    """Vier ehemalige Markthallen mit Schopfwalm, dazwischen die dunklen Einbauten der Halle 4"""
    s0, s1 = -46.7, 24.6
    zuege = [(-112.4, -103.4), (-95.4, -86.0), (-72.5, -63.2), (-55.2, -46.1)]
    D = [Dach(s0, a, s1, b, 4.9, 10.45, "s", (("schopf", 7.85, 2.3), None)) for a, b in zuege]
    for i, d in enumerate(D):
        d.bauen(n, stufe)
        _schopfgiebel(n, stufe, d, 0)
        d.giebelwand(n, 1, 1, (), 0, absatz=False)
        for u, sg in (((-22.0, -1), (4.0, -1)) if i == 0 else ((-22.0, 1), (4.0, 1)) if i == 3 else ((-40.0, 1), (-40.0, -1))):
            d.fledermaus(n, stufe, u, sg, 2.6)
    # Nordseite zum Parkplatz, zwei Zwerchgiebel über der Traufe wie im Luftbild
    R, L = seite("N", s0, zuege[0][0], s1, zuege[0][1])
    _flanke(n, stufe, R, L, 4.9, 13, tueren=((14.6, 18.8, 3.4), (50.6, 54.8, 3.4)))
    for u in (-29.5, 7.5):
        w = 5.2
        lo = [eck(w / 2 + x - 0.42, w / 2 + x + 0.42, 5.35, 6.25) for x in (-0.7, 0.7)]
        R2, _ = D[0].zwerchgiebel(n, stufe, u, -1, w, 2.7, 0.9, lo)
        for o in lo:
            oeffnung(n, stufe, R2, o, teilung=0.45, senk=(0.5,))
    # Südseite über dem Nordgang: nur der Streifen über dessen Dach ist zu sehen
    R, L = seite("S", s0, zuege[3][0], s1, zuege[3][1])
    mauer(n, stufe, R, L, 4.9, (), None, PUTZ, 0)
    for u in (-29.5, 7.5):
        D[3].zwerchgiebel(n, stufe, u, 1, 5.2, 2.7, 0.9)
    # Wände im offenen Hof zwischen dem zweiten und dritten Zug
    for r, (a, b) in (("S", zuege[1]), ("N", zuege[2])):
        R, L = seite(r, s0, a, -33.5, b)
        _flanke(n, stufe, R, L, 4.9, 3, 1.4)
    _torbau(n, stufe, s0, -103.4, -33.5, -95.4, 3.65)
    _torbau(n, stufe, s0, -63.2, -33.5, -55.2, 3.65)
    # Einbauten: anthrazitfarbene Platten nach Westen, helles Foliendach
    b0, b1, y = -108.0, -50.6, 8.0
    R, L = seite("W", -33.5, b0, 24.6, b1)
    tafelwand(n, stufe, R, 0, L, FUSS, y, "MessePlatte")
    x = zuege[1][1] - b0 + 1.2
    tor(n, 1, R, x + 3.0, x + 9.4, BODEN, BODEN + 2.5, "MesseTor", 6)
    R, L = seite("O", -33.5, b0, 24.6, b1)
    tafelwand(n, stufe, R, 0, L, FUSS, y, "MessePlatte")
    flachdach(n, stufe, -33.5, b0, 24.6, b1, y, attika=0.12)
    for t in (-102.0, -93.6, -86.0, -73.6, -62.0, -53.9):
        oberlichter(n, stufe, [(s, t) for s in (-26.0, -20.0, -8.0, 4.0, 10.0, 17.0)], y, 0.8, 2.2, 0.35)
    # Technikstreifen vor Halle 2
    flachdach(n, stufe, 24.6, -112.0, 28.4, -46.0, 5.3, "MesseGrau", 0.1)
    R, L = seite("N", 24.6, -112.0, 28.4, -46.0)
    mauer(n, stufe, R, L, 5.3)


def halle3(n, stufe):
    """Halle 3: zwei hohe Ziegeldächer mit Putzgiebeln, dazwischen das flache Hallendach"""
    s0, s1 = -46.5, 24.6
    N, S = (31.2, 41.6), (63.6, 73.7)
    d = Dach(s0, N[0], s1, N[1], 5.9, 11.8, "s", (("schopf", 9.0, 2.3), None))
    e = Dach(s0, S[0], s1, S[1], 5.6, 12.1, "s", (("schopf", 9.1, 2.3), None))
    for q in (d, e):
        q.bauen(n, stufe)
        _schopfgiebel(n, stufe, q, 0)
        q.giebelwand(n, 1, 1, (), 0, absatz=False)
    for u in (-34.0, -14.0, 6.0):
        d.fledermaus(n, stufe, u, -1, 3.0)
    R, L = seite("N", s0, N[0], s1, N[1])
    mauer(n, stufe, R, L, 5.9, (), None, PUTZ, 0)
    # Südseite zur Börse
    R, L = seite("S", s0, S[0], s1, S[1])
    _flanke(n, stufe, R, L, 5.6, 14, oben=(2.6, 3.5), tueren=((22.0, 25.4, 3.0), (54.0, 57.4, 3.0)))
    for u, b in ((-21.0, 6.0), (6.0, 6.0)):
        w = b
        lo = [eck(w / 2 + x - 0.42, w / 2 + x + 0.42, 6.1, 7.1) for x in (-1.1, 0, 1.1)]
        R2, _ = e.zwerchgiebel(n, stufe, u, 1, b, 3.2, 1.0, lo)
        for o in lo:
            oeffnung(n, stufe, R2, o, teilung=0.45, senk=(0.5,))
    for u in (-36.0, -8.0, 17.0):
        e.fledermaus(n, stufe, u, 1, 2.8)
    # Dachreiter mit Lüftung (DOM1: 14,9 m)
    n.quader(PUTZ, (9.5, 12.6, 68.6), (3.0, 2.2, 3.0), farbe=st(0.3, 0.0), ohne=("-y",))
    Dach(8.0, 67.1, 11.0, 70.1, 13.6, 15.1, "s", (("walm", 1.49), ("walm", 1.49)), 0.35).bauen(n, stufe, False)
    # Mittelbau
    _torbau(n, stufe, s0, N[1], -34.0, 52.6, 3.6)
    _torbau(n, stufe, s0, 52.6, -34.0, S[0], 3.6)
    R, L = seite("W", -34.0, 38.0, 24.6, 67.0)
    tafelwand(n, stufe, R, 0, L, 3.0, 8.05, "MesseHell")
    flachdach(n, stufe, -34.0, 36.6, 24.6, 68.6, 8.05, attika=0.1)
    for t in (42.8, 58.4):
        oberlichter(n, stufe, [(s, t) for s in np.arange(-28.0, 22.0, 6.2)], 8.05, 0.8, 2.2, 0.35)


def halle2(n, stufe):
    """Halle 2: 180 m langer Hallenriegel mit flach gewölbtem Dach, weißer Segmentgiebel mit Uhr und Bogentor nach Süden"""
    s0, t0, s1, t1 = 28.4, -110.0, 50.6, 73.4
    m, ye, yf = (s0 + s1) / 2, 9.45, 10.5
    k = 10 if stufe == 0 else 6
    xs = np.linspace(s0 - 0.25, s1 + 0.25, k + 1)
    dach = lambda s: yf - (yf - ye) * ((s - m) / (m - s0 + 0.25)) ** 2      # noqa: E731
    for a, b in zip(xs[:-1], xs[1:]):
        na, nb = (v(2 * (yf - ye) * (s - m) / 11.35 ** 2, 1, 0) for s in (a, b))
        n.vieleck("MesseGrau", [v(a, dach(a), t1), v(b, dach(b), t1), v(b, dach(b), t0), v(a, dach(a), t0)], st(0.3, 0.0), [(t1, a), (t1, b), (t0, b), (t0, a)],
                  np.array([x / np.linalg.norm(x) for x in (na, nb, nb, na)]))
    for t in np.arange(t0 + 6, t1 - 3, 12.0):
        n.quader("MesseGrau", (m, yf + 0.25, float(t)), (1.0, 0.5, 1.0), farbe=st(0.4, 0.0), ohne=("-y",))
    for r in "WO":
        R, L = seite(r, s0, t0, s1, t1)
        tafelwand(n, stufe, R, 0, L, FUSS, ye, "MesseHell")
        n.stab("MesseRinne", R.p(0, ye, -0.3), R.p(L, ye, -0.3), kasten_profil(0.16, 0.16), enden=False)
        # Lichtband unter der Traufe
        n.vieleck(GLAS, [R.p(1, 7.7, -0.03), R.p(L - 1, 7.7, -0.03), R.p(L - 1, 8.8, -0.03), R.p(1, 8.8, -0.03)], (1, 4 / 16, 0.7, 1.0), [(0, 0.5), (L, 0.5), (L, 1.6), (0, 1.6)], R.a)
    # Südgiebel
    for r in "SN":
        R, L = seite(r, s0, t0, s1, t1)
        mm = L / 2
        ob = [(x, dach(s0 + x if r == "S" else s1 - x) + 0.35) for x in np.linspace(0, L, 13)]
        bo = bogen(mm, 9.4, 0.4, FUSS, 3.3, 12)
        fe = [eck(mm + sg * (4.0 + 1.75 * i) - 0.72, mm + sg * (4.0 + 1.75 * i) + 0.72, 5.5, 7.1) for sg in (-1, 1) for i in range(3)]
        mauer(n, stufe, R, L, ye, [bo] + fe, ob, PUTZ, 1.3)
        for o in fe:
            oeffnung(n, stufe, R, o, teilung=0.5, senk=(1 / 3, 2 / 3))
        # Bogentor: zurückliegende Glaswand mit Schiebetor
        tief = 1.4 if stufe == 0 else -0.02
        if stufe == 0:
            leibung(n, PUTZ, R, bo, tief, st(0.35, 0.0, 0.75), sohle=False)
        p = [(mm + 4.7, BODEN)] + list(bo["oben"])[::-1] + [(mm - 4.7, BODEN)]
        n.vieleck(GLAS, [R.p(x, y, tief) for x, y in p], (1, 4 / 16, 0.45, 0.8), [(x - mm, y - 3.7) for x, y in p], R.a)
        for x in np.linspace(mm - 4.7, mm + 4.7, 9)[1:-1]:
            h = float(np.interp(x, [q[0] for q in bo["oben"]], [q[1] for q in bo["oben"]]))
            n.stab("MesseGruen", R.p(x, BODEN, tief - 0.05), R.p(x, h, tief - 0.05), kasten_profil(0.08, 0.08), R.a, enden=False)
        for y in (0.6, 1.9):
            n.stab("MesseGruen", R.p(mm - 4.6, y, tief - 0.05), R.p(mm + 4.6, y, tief - 0.05), kasten_profil(0.08, 0.10), UP, enden=False)
        if r == "S":
            _uhr(n, stufe, R, mm, 6.6)
        ob2 = [R.p(x, y + 0.03, 0.1) for x, y in ob]
        n.zug("MesseRand", ob2, kasten_profil(0.42, 0.10), UP, enden=stufe == 0)


def _uhr(n, stufe, R, x, y, r=1.05):
    k = 24 if stufe == 0 else 10
    a = np.arange(k) * 2 * np.pi / k
    kreis = lambda q, t: [R.p(x + q * np.cos(w), y + q * np.sin(w), t) for w in a]      # noqa: E731
    n.vieleck("MesseGruen", kreis(r + 0.12, -0.05), (1, 0, 0.3, 1), None, R.a)
    n.vieleck("MesseZiffer", kreis(r, -0.07), (1, 0, 0.3, 1), None, R.a)
    if stufe == 0:
        for i in range(12):
            w = i * np.pi / 6
            c, s = np.cos(w), np.sin(w)
            n.stab("MesseGold", R.p(x + 0.78 * r * c, y + 0.78 * r * s, -0.08), R.p(x + 0.94 * r * c, y + 0.94 * r * s, -0.08), kasten_profil(0.07, 0.02), R.a, enden=False)
        for l, w in ((0.52, 2.5), (0.80, 1.05)):
            n.stab("MesseGold", R.p(x, y, -0.09), R.p(x + l * r * np.cos(w), y + l * r * np.sin(w), -0.09), kasten_profil(0.06, 0.02), R.a, enden=False)


def halle1(n, stufe):
    """Halle 1: große Mehrzweckhalle mit Bühnenhaus, weiße Dachbahn, Metallfassade mit Toren nach Osten"""
    s0, t0, s1, t1 = 53.6, -80.4, 102.3, 48.4
    y = 12.05
    flachdach(n, stufe, s0, t0, s1, t1, y, attika=0.25)
    for r in "NOSW":
        R, L = seite(r, s0, t0, s1, t1)
        # Foto von 2019: blaugraue Tafeln im unteren Drittel, darüber helles Metall
        tafelwand(n, stufe, R, 0, L, 5.4, y + 0.1, "MesseBlech")
        tafelwand(n, stufe, R, 0, L, 0.9, 5.4, "MesseBlaugrau")
        tafelwand(n, stufe, R, -0.05, L + 0.05, FUSS, 0.9, "MesseBeton", -0.05)
        n.vieleck("MesseKante", [R.p(0, 0.9, -0.05), R.p(L, 0.9, -0.05), R.p(L, 0.9, 0), R.p(0, 0.9, 0)], (1, 0, 0.3, 1), None, UP)
        if r == "O":
            for x in (14.0, 43.0, 86.0, 115.0):
                tafel = eck(x - 2.4, x + 2.4, BODEN, BODEN + 4.6)
                tor(n, 1, R, tafel["oben"][0][0], tafel["oben"][-1][0], BODEN, BODEN + 4.6, "MesseTor", 1, vor=0.09)
                if stufe == 0:
                    for q in np.arange(0.5, 4.6, 0.5):
                        n.vieleck("MesseFuge", [R.p(x - 2.4, BODEN + q, -0.10), R.p(x + 2.4, BODEN + q, -0.10), R.p(x + 2.4, BODEN + q + 0.03, -0.10), R.p(x - 2.4, BODEN + q + 0.03, -0.10)], (1, 0, 0.3, 1), None, R.a)
            for x in (28.5, 64.5, 100.5):
                tor(n, 1, R, x - 1.1, x + 1.1, BODEN, BODEN + 2.3, "MesseProfil", 2, vor=0.09)
            for x in np.arange(6.5, L, 10.73):
                n.stab("MesseRinne", R.p(float(x), BODEN, -0.12), R.p(float(x), y, -0.12), kasten_profil(0.12, 0.12), R.a, enden=False)
            n.vieleck(GLAS, [R.p(2, 9.4, -0.03), R.p(L - 2, 9.4, -0.03), R.p(L - 2, 10.6, -0.03), R.p(2, 10.6, -0.03)], (1, 4 / 16, 0.7, 1.0), [(0, 0.5), (L, 0.5), (L, 1.7), (0, 1.7)], R.a)
    oberlichter(n, stufe, [(s, t) for s in (63.0, 74.0, 85.5, 96.5) for t in np.arange(-36.0, 46.0, 12.2)], y, 1.4, 2.6)
    b = (60.0, -78.2, 96.4, -46.0)
    for r in "NOSW":
        R, L = seite(r, *b)
        tafelwand(n, stufe, R, 0, L, y - 0.1, 14.55, "MesseBlech")
    flachdach(n, stufe, *b, 14.55, attika=0.15)
    oberlichter(n, stufe, [(s, t) for s in (68.0, 78.0, 88.5) for t in (-68.0, -55.0)], 14.55, 1.4, 2.6)
    # Zwischenbau zu Halle 2
    flachdach(n, stufe, 50.6, -38.0, 53.6, 48.4, 8.5, "MesseGrau", 0.1)
    flachdach(n, stufe, 50.6, -112.0, 54.7, -38.0, 3.9, "MesseGrau", 0.1)
    flachdach(n, stufe, 50.6, 48.4, 54.0, 73.5, 3.9, "MesseGrau", 0.1)
    for r, a in (("N", -112.0), ("S", 73.5)):
        R, L = seite(r, 50.6, a, 54.7, a)
        mauer(n, stufe, R, L, 3.9)


def kopf(n, stufe, nord):
    """Winkelbau des alten Schlachthofs an den Enden von Halle 1, hohe Ziegelwalme um einen Technikhof"""
    s0, s1, sq = 54.6, 99.6, 89.6
    if nord:
        t0, t1, lang = -112.3, -103.0, -82.8
    else:
        t0, t1, lang = 64.2, 73.7, 48.4
    a = Dach(s0, t0, s1, t1, 6.2, 12.3, "s", (("walm", 3.2), ("walm", 4.7)))
    o0, o1 = (t0, lang) if nord else (lang, t1)
    b = Dach(sq, o0, s1, o1, 6.2, 12.5, "t", (("walm", 4.6), None) if nord else (None, ("walm", 4.6)))
    a.bauen(n, stufe)
    b.bauen(n, stufe)
    aussen = "N" if nord else "S"
    R, L = seite(aussen, s0, t0, s1, t1)
    _flanke(n, stufe, R, L, 6.2, 8, unten=(0.15, 2.05), oben=(3.2, 4.4), tueren=((20.5, 24.5, 3.6),))
    R, L = seite("O", sq, o0, s1, o1)
    _flanke(n, stufe, R, L, 6.2, 6, unten=(0.15, 2.05), oben=(3.2, 4.4))
    R, L = seite("W", s0, t0, s1, t1)
    _flanke(n, stufe, R, L, 6.2, 2, unten=(0.15, 2.05), oben=(3.2, 4.4))
    R, L = seite("S" if nord else "N", sq, o0, s1, o1)
    wand(n, PUTZ, R, [(0, FUSS), (L, FUSS)], [(0, 6.2), (L / 2, 12.4), (L, 6.2)], (), st(0.3, 0.0))
    for u in ((62.0, 72.5, 83.0)):
        a.fledermaus(n, stufe, u, -1 if nord else 1, 3.2)
    for u in ((-100.0, -91.0) if nord else (56.0, 63.0)):
        b.fledermaus(n, stufe, u, -1, 3.2)
    # Zwerchgiebel nach Osten mit Rundfenster
    w = 5.6
    um = (o0 + o1) / 2 + (3.0 if nord else -3.0)
    lo = [eck(w / 2 + x - 0.45, w / 2 + x + 0.45, 6.6, 7.7) for x in (-1.2, 0.0, 1.2)]
    R2, _ = b.zwerchgiebel(n, stufe, um, -1, w, 3.2, 1.3, lo)
    for o in lo:
        oeffnung(n, stufe, R2, o, teilung=0.5, senk=(0.5,))
    # Technikhof
    i0, i1 = (t1, lang) if nord else (lang, t0)
    flachdach(n, stufe, s0, i0, sq, i1, 7.7 if nord else 7.2, "MesseGrau", kante=None)
    R, L = seite("W", s0, i0, sq, i1)
    mauer(n, stufe, R, L, 7.7 if nord else 7.2)
    for i, s in enumerate((61.5, 67.5, 74.5)):
        n.quader("MesseKante", (s, 9.4, (i0 + i1) / 2), (2.6, 3.4, abs(i1 - i0) * (0.72 - 0.12 * i)), farbe=(1, 0, 0.3, 1), ohne=("-y",))
        if stufe == 0:
            n.rohr("MesseKante", [v(s + 1.9, 8.0, i0 + 2), v(s + 1.9, 10.6, i0 + 3), v(s + 1.9, 10.6, i1 - 3), v(s + 1.9, 8.2, i1 - 2)], 0.42, 10, farbe=(1, 0, 0.3, 1))


def hof(n, stufe):
    """Verbindungsgänge vom Foyer und die beiden erhaltenen Stallzüge im Hof"""
    y = 2.85
    # Glasgänge: Nord- und Südgang
    for t0, t1, s0, gl in ((-44.0, -36.6, -62.5, "S"), (17.4, 25.1, -62.5, "NS")):
        flachdach(n, stufe, s0, t0, 28.4, t1, y, attika=0.2)
        for r in "NS":
            R, L = seite(r, s0, t0, 28.4, t1)
            if r in gl:
                glaswand(n, stufe, R, 0, L, BODEN, y, 1.8, (0.35,), raum=3)
            else:
                tafelwand(n, stufe, R, 0, L, FUSS, y, "MesseHell")
    flachdach(n, stufe, -41.8, 25.1, 28.4, 31.2, y, attika=0.2)
    R, L = seite("W", -41.8, 25.1, 28.4, 31.2)
    tafelwand(n, stufe, R, 0, L, FUSS, y, "MesseHell")
    # Speisesaal und Lager zwischen den Zügen
    flachdach(n, stufe, 5.6, -36.6, 28.4, 17.4, 2.95, attika=0.15)
    R, L = seite("W", 5.6, -36.6, 28.4, 17.4)
    glaswand(n, stufe, R, 0, L, BODEN, 2.95, 1.6, (0.35,), raum=2)
    # zwei Stallzüge
    for t0, t1 in ((-29.7, -19.6), (1.0, 11.2)):
        d = Dach(-30.3, t0, 25.4, t1, 5.2, 11.7, "s", (("schopf", 8.7, 2.4), ("walm", 3.0)))
        d.bauen(n, stufe)
        _schopfgiebel(n, stufe, d, 0)
        for r in "NS":
            R, L = seite(r, -30.3, t0, 25.4, t1)
            _flanke(n, stufe, R, L, 5.2, 10)
        R, L = seite("O", -30.3, t0, 25.4, t1)
        mauer(n, stufe, R, L, 5.2)
        for sg in (1, -1):
            for u in (-16.0, -1.0, 14.0):
                d.fledermaus(n, stufe, u, sg, 3.1)


# Glasfugen zwischen Halle 3 und Börse. Die Gasse liegt zwischen GASSE und der Börsenwand, darüber bleiben 4,4 m Lichtraum
FUGEN = ((-28.6, 73.7, -23.6, 80.5), (4.8, 73.7, 9.8, 80.5), (24.6, 71.5, 33.4, 80.5))
GASSE, LICHT = 75.4, 2.35


def boerse(n, stufe):
    """Kongressbau der Börse: niedriger Gang mit roten Platten, Saal, Glasfugen zur Halle 3"""
    y = 3.0
    s0, t0, s1, t1 = -89.4, 80.5, 33.5, 88.4
    flachdach(n, stufe, s0, t0, s1, t1, y, "MesseRotdach", 0.25)
    R, L = seite("N", s0, t0, s1, t1)
    tafelwand(n, stufe, R, 0, L, FUSS, y, "MesseRot")
    for a, b in ((8.0, 18.0), (36.0, 47.0), (66.0, 100.0)):
        glaswand(n, stufe, R, a, b, BODEN + 0.1, 1.2, 1.4, (), tief=-0.03)
    R, L = seite("S", s0, t0, s1, t1)
    tafelwand(n, stufe, R, 0, L, FUSS, y, "MesseRot")
    for a, b in ((48.0, 72.0), (84.0, 120.0)):
        glaswand(n, stufe, R, a, b, BODEN + 0.1, 1.6, 1.4, (), tief=-0.03)
    for r in "OW":
        R, L = seite(r, s0, t0, s1, t1)
        tafelwand(n, stufe, R, 0, L, FUSS, y, "MesseRot")
        glaswand(n, stufe, R, 1.2, L - 1.2, BODEN, 1.2, 1.3, (0.3,), tief=-0.03)
    g = (-68.9, 88.4, -42.8, 106.3)
    flachdach(n, stufe, *g, 5.2, "MesseRotdach", 0.3)
    for r in "NOSW":
        R, L = seite(r, *g)
        tafelwand(n, stufe, R, 0, L, FUSS if r != "N" else y, 5.2, "MesseRot")
        if r == "S":
            glaswand(n, stufe, R, 1.5, L - 1.5, BODEN, 3.4, 1.6, (0.5,), tief=-0.03)
        elif r != "N":
            glaswand(n, stufe, R, 3.0, 9.0, BODEN, 1.4, 1.5, (), tief=-0.03)
    for q in FUGEN + ((-13.9, 88.4, -6.8, 104.4),):
        flachdach(n, stufe, *q, 2.95, "MesseRotdach", 0.15)
        durch = q in FUGEN
        for r in "OW":
            R, L = seite(r, *q)
            if not durch:
                glaswand(n, stufe, R, 0, L, BODEN, 2.9, 1.6, (0.3,))
                continue
            # Zwischen Halle 3 und Börse führt die Anliegergasse der Karte hindurch: Glas nur neben und über der Durchfahrt
            a, b = (0.0, GASSE - q[1]) if R.p(0, 0, 0)[2] < R.p(L, 0, 0)[2] else (q[3] - GASSE, L)
            glaswand(n, stufe, R, a, b, BODEN, 2.9, 1.6, (0.3,))
            glaswand(n, stufe, R, *((b, L) if a == 0.0 else (0.0, a)), LICHT, 2.9, 1.7)
        if durch:
            s0, t0, s1, t1 = q
            n.vieleck("MesseProfil", [v(s0, FUSS, GASSE), v(s1, FUSS, GASSE), v(s1, 2.9, GASSE), v(s0, 2.9, GASSE)], (0.9, 0, 0.3, 1), None, v(0, 0, 1))
            n.vieleck("MesseUntersicht", [v(s0, LICHT, GASSE), v(s1, LICHT, GASSE), v(s1, LICHT, t1), v(s0, LICHT, t1)], (0.7, 1.0, 0.3, 1), None, -UP)


for name, fn in (("foyer", foyer), ("halle4", halle4), ("halle3", halle3), ("halle2", halle2), ("halle1", halle1), ("hof", hof), ("boerse", boerse)):
    H.bauen(name, fn)
vorplatz(H.netz("foyer", 0))
H.bauen("kopfnord", kopf, True)
H.bauen("kopfsued", kopf, False)
for q in ((-82.1, -45.5, -62.5, 26.5, 4.0), (-88.6, -49.0, -60.0, 29.5, 4.9, 4.05)):
    H.klotz("foyer", *q)
for t in np.linspace(-43.6, 24.4, 6):
    H.klotz("foyer", -85.65, float(t) - 0.25, -85.15, float(t) + 0.25, 4.05)
for q in ((-46.7, -112.4, 24.6, -86.0, 8.0), (-46.7, -72.5, 24.6, -46.1, 8.0), (-33.5, -86.0, 28.4, -72.5, 8.0), (24.6, -112.0, 28.4, -46.0, 5.3)):
    H.klotz("halle4", *q)
H.klotz("halle3", -46.5, 31.2, 24.6, 73.7, 8.0)
H.klotz("halle2", 28.4, -110.0, 50.6, 73.4, 10.0)
H.klotz("halle1", 50.6, -80.4, 102.3, 48.4, 12.1)
H.klotz("kopfnord", 50.6, -112.3, 99.6, -80.4, 8.0)
H.klotz("kopfsued", 50.6, 48.4, 99.6, 73.7, 8.0)
for q in ((-62.5, -44.0, 28.4, -36.6, 2.9), (-62.5, 17.4, 28.4, 25.1, 2.9), (-41.8, 25.1, 28.4, 31.2, 2.9), (5.6, -36.6, 28.4, 17.4, 2.9), (-30.3, -29.7, 25.4, -19.6, 7.0), (-30.3, 1.0, 25.4, 11.2, 7.0)):
    H.klotz("hof", *q)
for q in ((-89.4, 80.5, 33.5, 88.4, 3.0), (-68.9, 88.4, -42.8, 106.3, 5.2), (-13.9, 88.4, -6.8, 104.4, 2.9)):
    H.klotz("boerse", *q)
for a, b, c, d in FUGEN:
    H.klotz("boerse", a, b, c, GASSE, 2.9)
    H.netz("boerse", 2).quader("Kollision", ((a + c) / 2, (LICHT + 2.9) / 2, (GASSE + d) / 2), (c - a, 2.9 - LICHT, d - GASSE))
H.schreiben("messe_kern.glb")
