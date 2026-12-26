"""Bauteile, die den Häusern um den Schillerplatz gemeinsam sind: runde und vieleckige Eckbauten, Schweifgiebel, Ladenfronten, Zwerchhäuser."""
import math

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

from haus import R0, UP, VOR, Rahmen, e, eck, flaeche, gewaende, kiste, leibung, leiste, oeffnung, prisma, rahmen, scheibe, spann, st, verdachung, wand
from zier import kartusche, schnecke


def richtung(az):
    """Außenrichtung (x, z) zu einem Azimut in Grad (0 Nord, 90 Ost)"""
    return np.array([math.sin(math.radians(az)), -math.cos(math.radians(az))])


def rundbau(h, s, ort, r, y0, y1, stoff, fenster=(), seiten=16, drehung=0.0, bereich=None, stein="Sandstein", rahmen_="Fensterweiss", gw=0.13, dach=None):
    """Runder oder vieleckiger Turm und Eckerker: Wandflächen im Abstand r um ort (Spielkoordinaten), von y0 bis y1 über dem Hausfuß.
    fenster: [(Azimut, Breite, Sohle, Sturz[, Form[, Teilung]])], bereich: (Azimut von, bis) nur dieser Ausschnitt im Uhrzeigersinn"""
    n, c, w = h.netze[s], h.lokal(ort), 360.0 / seiten
    halb = r * math.tan(math.pi / seiten)
    belegt = {}
    for f in fenster:
        belegt.setdefault(round((f[0] - drehung) / w) % seiten, []).append(f)
    for i in range(seiten):
        az = (drehung + i * w) % 360
        if bereich and (az - bereich[0]) % 360 > (bereich[1] - bereich[0]) % 360 + 1e-6:
            continue
        a = richtung(az)
        u = np.array([a[1], -a[0]])
        R = Rahmen(c + a * r - u * halb, u)
        lo = [oeffnung(halb, min(f[1], 2 * halb - 0.06), f[2], f[3], f[4] if len(f) > 4 else "gerade") for f in belegt.get(i, [])]
        wand(n, stoff, R, [(0, y0), (2 * halb, y0)], [(0, y1), (2 * halb, y1)], lo, st(0.38))
        for j, (o, f) in enumerate(zip(lo, belegt.get(i, []))):
            if stein and spann(o)[1] - spann(o)[0] + 2 * gw <= 2 * halb + 0.02:
                gewaende(n, R, [o], stein, s, gw)
            elif stein and s < 2:
                kiste(n, stein, R, 0.02, 2 * halb - 0.02, spann(o)[2] - 0.12, spann(o)[2], -0.09, 0.0, st(0.6, 0.0))
            if s < 2:
                leibung(n, stein or stoff, R, o, 0.16, st(0.35, 0.0, 0.8), -VOR if stein and spann(o)[1] - spann(o)[0] + 2 * gw <= 2 * halb + 0.02 else 0.0)
            scheibe(n, R, o, s, rahmen_, (i, j, ort[0]), f[5] if len(f) > 5 else "kreuz", 0, 0.16 if s < 2 else -0.003)


def ring(h, s, ort, r, y, profil, seiten=16, drehung=0.0, stoff="Sandstein"):
    """Umlaufendes Gesims am Rundbau: profil [(Ausladung, Höhe über y)]"""
    h.helm(s, ort, y, [(r + a, b) for a, b in profil], seiten, -drehung, stoff, False)


BAND = [(0.0, 0.0), (0.10, 0.05), (0.10, 0.20), (0.0, 0.26)]
KRANZ = [(0.0, 0.0), (0.06, 0.04), (0.10, 0.22), (0.30, 0.34), (0.34, 0.46), (0.0, 0.52)]


def halb(*teile, k=6):
    """Halber Giebelumriss [(Abstand von der Mitte, Höhe)] von außen nach innen. Teile: (a, h) gerade dorthin, (a, h, 'bauch') nach außen gewölbt, (a, h, 'hohl') eingezogen"""
    P = [teile[0][:2]]
    for t in teile[1:]:
        (a0, h0), a1, h1 = P[-1], t[0], t[1]
        if len(t) == 2:
            P.append((a1, h1))
            continue
        for i in range(1, k + 1):
            w = math.pi / 2 * i / k
            P.append((a1 + (a0 - a1) * math.cos(w), h0 + (h1 - h0) * math.sin(w)) if t[2] == "bauch" else (a0 + (a1 - a0) * math.sin(w), h1 + (h0 - h1) * math.cos(w)))
    return P


def ganz(m, H):
    """Halben Umriss um die Achse m zum ganzen spiegeln"""
    return [(m - a, b) for a, b in H] + [(m + a, b) for a, b in H[::-1][1 if H[-1][0] < 1e-6 else 0:]]


def schweifgiebel(h, s, f, m, H, stoff, fenster=(), y=None, first=None, tiefe=3.5, kappe=(), baender=(), rahmen_="Fensterweiss", stein="Sandstein", rollen=(), kante=0.14, dicke=0.34, t=0.0, kopf=None):
    """Geschweifter Giebel über der Front f um die Achse m. H: Ergebnis von halb(). baender: [(Höhe, halbe Breite)] Gesimsstreifen, rollen: [(Abstand, Höhe, Halbmesser)] Schnecken an den Schultern"""
    y = h.traufe if y is None else y
    if s == 2:
        H = [p for i, p in enumerate(H) if i % 3 == 0 or i in (0, len(H) - 1)]
    h.giebel(s, *f, ganz(m, H), stoff, fenster, dicke=dicke, y=y, first=first, tiefe=tiefe, kappe=kappe, rahmen=rahmen_, stein=stein, kante=kante, t=t, unter=0.05)
    if s == 2:
        return
    R = rahmen(h, f)
    if kopf is not None:                          # Bekrönung ganz aus Werkstein
        K = [(a, y + b) for a, b in ganz(m, H) if b >= kopf - 1e-6]
        prisma(h.netze[s], stein, R, K[::-1], t - 0.06, t)
    for b, w in baender:
        kiste(h.netze[s], stein, R, m - w, m + w, y + b, y + b + 0.16, t - 0.13, t)
    if s == 0:
        for a, b, r in rollen:
            for vz in (-1, 1):
                schnecke(h.netze[s], stein, R, m + vz * a, y + b, t - 0.03, r, -vz, 0.0, r * 0.3, 0.12)


def zwerch(h, s, f, x0, x1, T, Z, stoff, tief=1.5, dach="Schiefer", stein="Sandstein", gesims=True, anstieg=0.25):
    """Wangen und Dachplatte eines aufgesetzten Geschosses zwischen x0 und x1. Die Stirn ist die Front mit oben=Z"""
    n, R = h.netze[s], rahmen(h, f)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, T - 0.4, 0.0), R.p(x, Z, 0.0), R.p(x, Z + anstieg * tief, tief), R.p(x, T - 0.4, tief)], st(0.42), R.u * vz)
    flaeche(n, dach, [R.p(x0 - 0.1, Z + 0.10, -0.32), R.p(x1 + 0.1, Z + 0.10, -0.32), R.p(x1 + 0.1, Z + anstieg * tief + 0.05, tief + 0.1), R.p(x0 - 0.1, Z + anstieg * tief + 0.05, tief + 0.1)], st(0.42), UP)


def nur_eg(x, art="laden", b=2.2, bis=3.4, ab=0.35, form="gerade", **k):
    """Öffnung nur im Erdgeschoss (Laden, Hauseingang)"""
    return e(x, je={0: {"art": art, "b": b, "ab": ab, "bis": bis, "form": form, **k}, **{g: dict(art="-") for g in range(1, 6)}})


def ohne_eg(x, je=None, **k):
    return e(x, je={0: dict(art="-"), **(je or {})}, **k)


def markise(h, s, f, x0, x1, y, stoff, aus=1.1, ab=0.55):
    """Ausgestellte Markise ohne Aufschrift"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    P = [R.p(x0, y, -0.05), R.p(x1, y, -0.05), R.p(x1, y - ab, -aus), R.p(x0, y - ab, -aus)]
    n.vieleck(stoff, P[::-1], st(0.4, 0.0), doppelt=True)
    kiste(n, stoff, R, x0, x1, y - ab - 0.16, y - ab, -aus - 0.01, -aus + 0.01)


def kartuschen(h, s, f, orte, b=0.6, hoch=0.7, stein="Sandstein"):
    if s == 0:
        for x, y in orte:
            kartusche(h.netze[s], stein, rahmen(h, f), x, y, 0.0, b, hoch)


# ---------------------------------------------------------------------- Umriss, Klinker mit Werkstein, Dachhäuser
def umriss(h, ring):
    """Umriss des Hauptteils ersetzen (Erker und Türmchen des LoD2 herausnehmen, sie entstehen als eigene Bauteile)"""
    h.haupt["rings"] = [[list(p) for p in ring]]
    u = unary_union([Polygon(b["rings"][0]).buffer(0.12, join_style=2) for b in h.teile if not b.get("stacked")]).buffer(-0.12, join_style=2)
    h.umriss = (max(u.geoms, key=lambda q: q.area) if u.geom_type == "MultiPolygon" else u).simplify(0.25)


def glaetten(h):
    """Vor- und Rücksprünge unter 0,75 m in den Fronten aus den Umrissen nehmen: Das LoD2 führt Balkone und Lisenen als Zacken, die Front läuft gerade durch"""
    for b in h.teile:
        neu = []
        for x in b["rings"][0]:
            for p, q, _ in h.fronten:
                L = math.dist(p, q)
                d = (q - p) / L
                w = np.subtract(x, p)
                if abs(w @ np.array([-d[1], d[0]])) < 0.75 and 0.25 < w @ d < L - 0.25:
                    break
            else:
                neu.append(x)
        if len(neu) >= 3:
            b["rings"] = [neu]


FEIN = True                      # Mittelstufe mit Quadern, Streben und Balustern als flachen Stücken; haeuser.py schaltet es ab, wenn ein Haus damit über die Dreiecksgrenze käme


def stueck(h, s, stein, R, a, c, u, o, vor):
    """Werkstück vor der Wand: in der Nähe ein Quader, in der Mittelstufe nur seine Stirn"""
    if s == 0:
        kiste(h.netze[s], stein, R, a, c, u, o, -vor, 0.0)
    else:
        h.netze[s].vieleck(stein, [R.p(*q, -vor) for q in ((a, u), (c, u), (c, o), (a, o))], st(0.45, 0.0), None, R.a)


def balkon_mitte(n, R, x, b, y, mat, tiefe):
    """Balusterbrüstung der Mittelstufe: Eckpfosten, Fuß- und Deckplatte, die Baluster als flache Streifen"""
    x0, x1 = x - b / 2, x + b / 2
    for a in (x0, x1 - 0.18):
        kiste(n, mat, R, a, a + 0.18, y, y + 0.86, -tiefe, -tiefe + 0.18)
    for u, o, v_ in ((0.0, 0.16, 0.0), (0.72, 0.95, 0.04)):
        kiste(n, mat, R, x0 - v_, x1 + v_, y + u, y + o, -tiefe - v_, -tiefe + 0.16)
        for a, c in ((x0 - v_, x0 + 0.16), (x1 - 0.16, x1 + v_)):
            kiste(n, mat, R, a, c, y + u, y + o, -tiefe + 0.16, 0.0)
    k = max(3, round((b - 0.36) / 0.27))
    for i in range(k):
        m = x0 + 0.18 + (b - 0.36) * (i + 0.5) / k
        n.vieleck(mat, [R.p(q, y + h_, -tiefe + 0.03) for q, h_ in ((m - 0.065, 0.16), (m + 0.065, 0.16), (m + 0.065, 0.72), (m - 0.065, 0.72))], st(0.45, 0.0), None, R.a)
    for a, vz in ((x0 + 0.03, -1), (x1 - 0.03, 1)):
        for i in range(3):
            t = -tiefe + 0.18 + (tiefe - 0.32) * (i + 0.5) / 3
            flaeche(n, mat, [R.p(a, y + 0.16, t - 0.06), R.p(a, y + 0.16, t + 0.06), R.p(a, y + 0.72, t + 0.06), R.p(a, y + 0.72, t - 0.06)], st(0.45, 0.0), R.u * vz)


def zahnung(h, s, f, orte, stein, n=3, breit=0.17, hoch=0.24, vor=0.04):
    """Werksteine, die neben dem Gewände in den Klinker greifen: orte [(Achse, halbe Breite samt Gewände, unten, oben)]"""
    if s == 2 or s and not FEIN:
        return
    R = rahmen(h, f)
    for x, w, y0, y1 in orte:
        for i in range(n):
            y = y0 + (y1 - y0 - hoch) * i / max(1, n - 1)
            for vz in (-1, 1):
                a, c = sorted((x + vz * w, x + vz * (w + breit)))
                stueck(h, s, stein, R, a, c, y, y + hoch, vor)


def eckquader(h, s, f, x, vz, y0, y1, stein, lang=0.52, kurz=0.32, hoch=0.36, vor=0.05):
    """Abwechselnd lange und kurze Quader an einer senkrechten Kante bei x, vz: Richtung in die Front"""
    if s == 2:
        return
    fein = s == 0 or FEIN
    k = max(1, int((y1 - y0) / hoch)) if fein else 1
    R = rahmen(h, f)
    for i in range(k):
        b = (lang if i % 2 == 0 else kurz) if fein else (lang + kurz) / 2
        a, c = sorted((x, x + vz * b))
        u = y0 + (y1 - y0) * i / k
        if fein:
            stueck(h, s, stein, R, a, c, u + 0.01, u + (y1 - y0) / k - 0.01, vor)
        else:
            kiste(h.netze[s], stein, R, a, c, u + 0.01, u + (y1 - y0) / k - 0.01, -vor, 0.0)


def dachhaus(h, s, f, x, b, y, hoch, kopf="bogen", fen=(), stein="Sandstein", stoff="Schiefer", t=0.14, tief=1.7, rahmen_="Fensterweiss", kopfhoch=None):
    """Gaube mit gemauerter Stirn: kopf bogen, spitz oder gerade. fen: [(x, b, unten, oben, Form)] ab der Unterkante y, x ab der Gaubenmitte"""
    kh = {"bogen": b * 0.30, "spitz": b * 0.45, "gerade": 0.0}[kopf] if kopfhoch is None else kopfhoch
    H = halb((b / 2, 0.0), (b / 2, hoch), *(((0.0, hoch + kh, "bauch"),) if kopf == "bogen" else ((0.0, hoch + kh),)), k=(5, 3, 2)[s])
    K = ganz(x, H)
    h.giebel(s, *f, K, stein, [(x + q[0], q[1], y + q[2], y + q[3], *q[4:]) for q in fen], dicke=0.2, y=y, t=t, kante=0.10, unter=0.35, rahmen=rahmen_, stein=stein)
    n, R = h.netze[s], rahmen(h, f)
    for (a, ha), (c, hc) in zip(K, K[1:]):
        P = [R.p(a, y + ha + 0.05, t - 0.06), R.p(c, y + hc + 0.05, t - 0.06), R.p(c, y + hc + 0.05, tief), R.p(a, y + ha + 0.05, tief)]
        flaeche(n, stoff, P, st(0.42, 1.0), R.u * ((a + c) / 2 - x) + UP * 0.6)


def gauben(h, s, f, T, orte, stein, stoff="Schiefer", rahmen_="Fensterweiss", kopf="bogen", hoch=1.35, b=0.72, ab=0.35, form="gerade", t=0.14):
    """Reihe von Dachhäusern: orte [x oder (x, 2) für ein Doppelfenster oder (x, n, kopf)]"""
    for o in orte:
        x, k, kp = (o, 1, kopf) if not isinstance(o, tuple) else (o[0], o[1], o[2] if len(o) > 2 else kopf)
        w = k * b + (k - 1) * 0.12
        t = min(t, ab / h.a.get("steigung", 2.7) - 0.18)              # Scheibe (0,16 hinter der Stirn) noch an der Sohle vor der Dachfläche
        dachhaus(h, s, f, x, w + 0.44, T + ab - 0.2, hoch + 0.40, kp, [((i - (k - 1) / 2) * (b + 0.12), b, 0.2, 0.2 + hoch, form) for i in range(k)], stein, stoff, t, rahmen_=rahmen_)


def staffel(h, s, f, x0, x1, T, hoch, t, tief, stoff, fenster, dach="Schiefer", stein="Sandstein", rahmen_="Fensterweiss"):
    """Zurückgesetztes Geschoss hinter einer Brüstung, flach gedeckt"""
    h.giebel(s, *f, [(x0, 0.0), (x0, hoch), (x1, hoch), (x1, 0.0)], stoff, fenster, y=T, t=t, dicke=0.2, kante=0.16, stein=stein, rahmen=rahmen_)
    n, R = h.netze[s], rahmen(h, f)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, stoff, [R.p(x, T, t), R.p(x, T + hoch, t), R.p(x, T + hoch, tief), R.p(x, T, tief)], st(0.42), R.u * vz)
    flaeche(n, dach, [R.p(x0 - 0.15, T + hoch + 0.08, t - 0.25), R.p(x1 + 0.15, T + hoch + 0.08, t - 0.25), R.p(x1 + 0.15, T + hoch + 0.35, tief), R.p(x0 - 0.15, T + hoch + 0.35, tief)], st(0.42), UP)


def bruestung(h, s, f, x0, x1, y, stein, hoch=0.85, t=0.0, feld=0.62, dick=0.22):
    """Werksteinbrüstung mit durchbrochenen Vierpässen (Kreuzfelder), Oberkante y+hoch"""
    n, R = h.netze[s], rahmen(h, f)
    if s == 2:
        kiste(n, stein, R, x0, x1, y, y + hoch, t - 0.05, t + dick)
        return
    kiste(n, stein, R, x0, x1, y, y + 0.14, t - 0.06, t + dick)
    kiste(n, stein, R, x0, x1, y + hoch - 0.14, y + hoch, t - 0.09, t + dick + 0.03)
    k = max(1, round((x1 - x0) / feld))
    b = (x1 - x0) / k
    for i in range(k + 1):
        a = x0 + i * b
        kiste(n, stein, R, max(x0, a - 0.06), min(x1, a + 0.06), y + 0.14, y + hoch - 0.14, t - 0.02, t + dick - 0.04)
    if s == 0 or FEIN:
        for i in range(k):
            a, u, o = x0 + i * b, y + 0.14, y + hoch - 0.14
            for p, q in (((a, u), (a + b, o)), ((a + b, u), (a, o))):
                leiste(n, stein, R, p, q, 0.09, t + 0.10, 0.10, s > 0, f=st(0.5, 0.0))
                if s:
                    continue
                leiste(n, stein, R, q, p, 0.09, t + 0.10, -0.02, f=st(0.5, 0.0))


def fachwerk(h, s, f, stoff, holz, x0, x1, y0, y1, t=0.0, staender=(), riegel=(), streben=(), breit=0.16, vor=0.05):
    """Gefachte Wandfläche: Hölzer als Leisten vor der (schon gezeichneten) Wand. streben: [((x, y), (x, y))]"""
    if s == 2:
        return
    n, R = h.netze[s], rahmen(h, f)
    for x in staender:
        leiste(n, holz, R, (x, y0), (x, y1), breit, t, vor, f=st(0.5, 0.0))
    for y in riegel:
        leiste(n, holz, R, (x0, y), (x1, y), breit, t, vor, f=st(0.5, 0.0))
    if s == 0 or FEIN:
        for p, q in streben:
            leiste(n, holz, R, p, q, breit * 0.8, t, vor * 0.8, s > 0, f=st(0.5, 0.0))


SCHILDER = ("Glatt#9c978b", "Glatt#33493d", "Glatt#a8967a", "Glatt#565a5a")        # gebrochenes Grau, Dunkelgrün, Sandton, Dunkelgrau


def schild(h, s, f, x0, x1, y, hoch=0.55, stoff=None, vor=0.10):
    """Leeres Schriftfeld über einer Ladenfront. Ohne Angabe wechselt der Ton von Laden zu Laden (ANNAHME, die Fotos zeigen dort Schriftzüge)"""
    if stoff is None:
        reihe = h.__dict__.setdefault("schilder", {})
        k = reihe.setdefault((tuple(np.round(f[0], 1)), x0), len(reihe))
        stoff = SCHILDER[(k + int(abs(h.ort[0]) / 7)) % len(SCHILDER)]
    kiste(h.netze[s], stoff, rahmen(h, f), x0, x1, y, y + hoch, -vor if s < 2 else -0.03, 0.0, st(0.4, 0.0))


def plandach(h, ring, hoch):
    """Umriss samt Dach des Hauptteils ersetzen, wo das LoD2 beides falsch führt: ebene Fläche in der Höhe hoch. Die steilen Dachflächen entstehen an den Fronten (steilbis)"""
    umriss(h, ring)
    from haus import Netz
    P = np.array([(x, hoch, z) for x, z in ring])
    D = []
    for t in Netz.zerlegen(P, np.array([0.0, 1.0, 0.0])):
        a, b, c = (P[i] for i in t)
        D += [float(w) for q in ((a, b, c) if np.cross(b - a, c - a)[1] > 0 else (a, c, b)) for w in q]
    h.haupt["roof"], h.haupt["eave"], h.plan = D, hoch, hoch
    h.umriss = Polygon(ring)


def glashaus(h, s, f, x0, x1, tief, hoch, wand_, feld=1.25, eisen="Fensterweiss"):
    """Verglaster Vorbau vor der Front f: Glaswände zwischen Pfosten, Pultdach aus Glas von wand_ (am Haus) auf hoch"""
    from haus import fenster
    n, R = h.netze[s], rahmen(h, f)
    for P, u, L in ((R.p(x0, 0, -tief), R.u, x1 - x0), (R.p(x1, 0, -tief), -R.a, tief), (R.p(x0, 0, 0.0), R.a, tief)):
        W = Rahmen(P, u)
        k = (max(2, round(L / feld)), max(2, round(L / feld / 2)), 1)[s]
        kiste(n, "Sockelstein", W, 0.0, L, -0.6, 0.45, -0.04, 0.12)
        fenster(n, W, eck(0.0, L, 0.45, hoch), 0.0, eisen, "GlasHaus", [i / k for i in range(1, k)], (0.45 + (hoch - 0.45) * 0.72,), 0.07, 0.05, s, 0.5, 0)
        kiste(n, eisen, W, -0.05, L + 0.05, hoch, hoch + 0.16, -0.10, 0.06)
    flaeche(n, "GlasHaus", [R.p(x0, hoch + 0.16, -tief), R.p(x1, hoch + 0.16, -tief), R.p(x1, wand_, 0.0), R.p(x0, wand_, 0.0)], st(0.4, 0.0), UP)
    for x, vz in ((x0, -1), (x1, 1)):
        flaeche(n, eisen, [R.p(x, hoch + 0.1, -tief), R.p(x, hoch + 0.1, 0.0), R.p(x, wand_, 0.0)], st(0.4, 0.0), R.u * vz)
    if s == 0:
        k = round((x1 - x0) / feld)
        for i in range(k + 1):
            x = x0 + (x1 - x0) * i / k
            n.rohr(eisen, [R.p(x, hoch + 0.2, -tief), R.p(x, wand_ + 0.05, 0.0)], 0.05, 4, enden=False)


def fledermaus(h, s, f, x, b, t, y, hoch, neig, stoff="Ziegeldach", rahmen_="Holzbraun", glas=0.55):
    """Fledermausgaube: geschwungene Welle in der Dachfläche. t, y: Fußpunkt (Tiefe hinter der Front, Höhe), neig: Steigung der Dachfläche, glas: Anteil der verglasten Breite"""
    n, R = h.netze[s], rahmen(h, f)
    k = (14, 8, 4)[s]
    xs = [x - b / 2 + b * i / k for i in range(k + 1)]
    w = lambda a: hoch * (0.5 + 0.5 * math.cos(2 * math.pi * (a - x) / b)) ** 1.15          # noqa: E731
    for a, c in zip(xs, xs[1:]):
        ha, hc = w(a), w(c)
        o = [R.p(a, y + ha + 0.03, t - 0.12), R.p(c, y + hc + 0.03, t - 0.12), R.p(c, y + hc + 0.03, t + hc / neig + 0.02), R.p(a, y + ha + 0.03, t + ha / neig + 0.02)]
        flaeche(n, stoff, o, st(0.42, 1.0), UP)
        n.vieleck("Sandsteingrau" if s else stoff, [R.p(a, y + ha - 0.09, t - 0.12), R.p(c, y + hc - 0.09, t - 0.12), o[1], o[0]], st(0.5, 0.0), None, R.a)
        innen_ = abs((a + c) / 2 - x) < b * glas / 2
        n.vieleck("GlasHaus" if innen_ else stoff, [R.p(a, y - 0.05, t), R.p(c, y - 0.05, t), R.p(c, y + hc, t), R.p(a, y + ha, t)], (1, 0.0, 0.3, 0.1) if innen_ else st(0.5, 0.0), [(a - x, -1.0), (c - x, -1.0), (c - x, hc - 1.0), (a - x, ha - 1.0)] if innen_ else None, R.a)
        if s < 2 and innen_:
            kiste(n, rahmen_, R, a - 0.03, a + 0.03, y, y + ha, t - 0.05, t)


def bauteil(h, ring_, eave, roof=()):
    """Weiteres Bauteil des Hauses mit eigenem Umriss, Traufe und Dach [(Vieleck aus (x, y, z))]"""
    from haus import Netz
    D = []
    for V in roof:
        P = np.asarray(V, float)
        nn = np.zeros(3)
        for i in range(1, len(P) - 1):
            nn += np.cross(P[i] - P[0], P[i + 1] - P[0])
        P = P if nn[1] > 0 else P[::-1]
        for t in Netz.zerlegen(P, nn if nn[1] > 0 else -nn):
            D += [float(q) for i in t for q in P[i]]
    return dict(h.haupt, rings=[[list(p) for p in ring_]], eave=eave, roof=D, gables=[], stacked=False)


def walm(ring_, y, first, ein):
    """Walmdach über einem Rechteck (vier Ecken, erste Kante lang), ein: Rücksprung des Firsts an den Enden"""
    A, B, C, E = (np.asarray(p, float) for p in ring_)
    m0, m1 = (A + E) / 2, (B + C) / 2
    u = (m1 - m0) / np.linalg.norm(m1 - m0)
    p, q = m0 + u * ein, m1 - u * ein
    v3 = lambda w, k: (w[0], k, w[1])                          # noqa: E731
    return [[v3(A, y), v3(B, y), v3(q, first), v3(p, first)], [v3(C, y), v3(E, y), v3(p, first), v3(q, first)], [v3(B, y), v3(C, y), v3(q, first)], [v3(E, y), v3(A, y), v3(p, first)]]


def staffelglas(h, s, vieleck, y, hoch, dach="Glatt#7d8184", ueber=0.9, feld=1.3, blind=()):
    """Verglastes Staffelgeschoss über einem Vieleck in Spielkoordinaten unter flachem, weit vorstehendem Dach"""
    from haus import fenster
    n = h.netze[s]
    P = Polygon(vieleck)
    ring_ = list(P.exterior.coords)[:-1]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(ring_, ring_[1:] + ring_[:1])) > 0:
        ring_ = ring_[::-1]
    for i, (p, q) in enumerate(zip(ring_, ring_[1:] + ring_[:1])):
        L = math.dist(p, q)
        R = Rahmen(h.lokal(p), np.subtract(q, p))
        if L < 1.0:
            wand(n, "Ladengrau", R, [(0, y), (L, y)], [(0, y + hoch), (L, y + hoch)], (), st(0.4))
            continue
        k = max(1, round(L / feld)) if s == 0 else max(1, round(L / feld / 2)) if s == 1 else 1
        fenster(n, R, eck(0.0, L, y, y + hoch), 0.0, "Ladengrau", "GlasHaus", [j / k for j in range(1, k)], (y + hoch * 0.7,), 0.08, 0.05, s, 0.4, 0)
    D = list(P.buffer(ueber, join_style=2).exterior.coords)[:-1]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(D, D[1:] + D[:1])) > 0:
        D = D[::-1]
    Q = np.array([h.lokal(p) for p in D])
    o, u = np.c_[Q[:, 0], np.full(len(Q), y + hoch + 0.22), Q[:, 1]], np.c_[Q[:, 0], np.full(len(Q), y + hoch), Q[:, 1]]
    from haus import Netz
    for z, nn in ((o, UP), (u, -UP)):
        for t in Netz.zerlegen(z if nn is UP else z[::-1], np.asarray(nn, float)):
            w = z if nn is UP else z[::-1]
            n.vieleck(dach, [w[i] for i in t], st(0.45, 0.0), None, np.asarray(nn, float))
    for i in range(len(Q)):
        j = (i + 1) % len(Q)
        n.vieleck(dach, [u[i], u[j], o[j], o[i]], st(0.5, 0.0))
