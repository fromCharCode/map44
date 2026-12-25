"""Hecken und Beete im Schlosspark Pillnitz für godot/scripts/park_beds.gd (assets/models/vegetation/garten_pillnitz.json).

Aufruf:  python tools/parkgarten.py <osm.json> <dom1.npy> <terrain.f32> <ausgabe.json>
         osm.json    = Auszug aus OpenStreetMap in Spielkoordinaten: Kennung -> [Tags, [[x, z], ...]]
         dom1.npy    = Oberflächenmodell DOM1 der Kachel 420_5650, 2000 x 2000 Punkte im Abstand von 1 m, Höhe in Spielmetern
         terrain.f32 = Gelände derselben Kachel aus den Kartendaten

Hecken: Der Verlauf kommt aus der Karte (barrier=hedge), die Lage wird als Ganzes bis 1,2 m an das Höhenmodell geschoben. Höhe und
Breite sind gemessen: Mittlere Oberkante der Punkte zwischen 0,5 und 4 m (darüber stehen Baumkronen) und Fläche des Querprofils
geteilt durch die Höhe. Das Raster verbreitert jede Kante, deshalb 0,5 m Abzug (ANNAHME). Wo Bäume darüber stehen, gelten die
mittleren Maße der Heckengärten und der Versatz der Nachbarn. Kreuzt ein Weg der Karte eine Hecke, bleibt dort eine Öffnung.
Lustgarten: Rasenstücke aus der Karte, darin Blumenbänder, Zierbeete und das Bogenband ums Becken nach dem Luftbild des GeoSN (20 cm, Aufnahme
im Vorfrühling). Die Bepflanzung folgt Sommerfotos: Bänder aus Studentenblumen, außen gelb, sonst orange und rot, am Rundweg gemischte
höhere Stauden, um das Becken silbergraues Heiligenkraut. ANNAHME sind die genaue Verteilung der Farben und die Pflanzen der Zierbeete.
Daten: (c) OpenStreetMap-Mitwirkende, ODbL; GeoSN, dl-de/by-2-0. Luftbild und Höhenmodell sind nur Messgrundlage, nichts davon wird ausgeliefert.
"""
import json
import math
import sys

import numpy as np

X0, Z0 = 9000.0, 4200.0
BUCHS = {281641581, 281641582, 281641583, 281641584, 281641585, 281641586, 281641587, 281641588, 281641589, 528438147}
BUCHS_H, BUCHS_B = 0.30, 0.42                     # Holländischer Garten: im DOM1 nicht aufgelöst (unter 0,2 m), Breite nach dem Luftbild
OHNE = {308535544}                               # Reihe aus zehn Meter hohen Bäumen, die stehen schon im Baumkataster
DURCHGANG = 1.4                                  # so breit bleibt jeder Durchgang zwischen zwei Hecken mindestens
WEGE = dict(footway=2.4, path=2.0, track=3.2, pedestrian=3.2, service=3.6, steps=2.4, cycleway=2.4)      # Öffnung in der Hecke je Wegart in m
BECKEN = (9733.3, 4776.85)
VIERTEL = {572204531: (9692.7, 4777.3), 572204532: (9735.0, 4816.0), 572204533: (9771.9, 4777.0), 572204534: (9731.4, 4735.9)}  # Rasenstück: Mitte der Rosette
RUNDBEETE = [(9689.7, 4735.2), (9772.9, 4814.0)]
NIEREN = [572204937, 572204938]
KAMELIE = (9701.9, 4458.6)                       # Mitte des Glashauses in Winterstellung (DOM1 und Karte), im Sommer steht es daneben
# [x, z, Höhe, Kronenradius, Ort im Laserscan x, z]: Der Scan setzt die Krone am Kamelienhaus in das Haus, der Stamm steht daneben (ANNAHME)
BAEUME = [[9730.5, 4471.5, 24.9, 8.4, 9722.5, 4465.5]]
RUND = 28.8                                      # Außenradius des Rundwegs


def hoehe(m, p):
    x, z = p[..., 0] - X0 - .5, p[..., 1] - Z0 - .5
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    u, v = x - i, z - j
    return (m[j, i] * (1 - u) + m[j, i + 1] * u) * (1 - v) + (m[j + 1, i] * (1 - u) + m[j + 1, i + 1] * u) * v


def stuetzen(P, schritt=1.0):
    """Punkte entlang der Linie, ihre Querrichtung und der Abstand zur nächsten Ecke"""
    c, n, e = [], [], []
    for a, b in zip(P, P[1:]):
        d = b - a
        L = np.hypot(*d)
        if L < .3:
            continue
        for s in np.arange(min(.5, L / 2), L, schritt):
            c.append(a + d / L * s)
            n.append([-d[1] / L, d[0] / L])
            e.append(min(s, L - s))
    return np.array(c), np.array(n), np.array(e)


def hecke(kennung, P, d):
    P = np.array(P, float)
    if kennung in BUCHS:
        return dict(id=kennung, art="buchs", hoehe=BUCHS_H, breite=BUCHS_B, punkte=P)
    c, n, ecke = stuetzen(P)
    best = max(((np.minimum(hoehe(d, c + [dx, dz]), 3.2).mean() - .02 * math.hypot(dx, dz), dx, dz)
                for dx in np.arange(-1.2, 1.21, .2) for dz in np.arange(-1.2, 1.21, .2)))
    v = np.array(best[1:])
    o = np.arange(-2.5, 2.51, .25)
    q = hoehe(d, c[:, None] + v + n[:, None] * o[None, :, None])
    oben = q[:, 8:13].max(1)
    gut = (oben > .5) & (oben < 4) & (q.max(1) < 4.2)          # ohne Baumkronen darüber
    if gut.sum() < 4:
        return dict(id=kennung, art="schnitt", hoehe=None, breite=None, punkte=P)
    H = float(np.median(oben[gut]))
    # Breite nur auf geraden Stücken: Näher als 3 m an einer Ecke liegt der nächste Abschnitt mit im Querprofil
    gerade = gut & (ecke > 3) if (gut & (ecke > 3)).sum() > 3 else gut
    seite = np.minimum(q[gerade], H)
    fuss = seite.min(1, keepdims=True)
    B = float(np.median(np.maximum(seite - np.maximum(fuss, 0), 0).sum(1) * .25)) / H - .5
    return dict(id=kennung, art="schnitt", hoehe=round(H, 2), breite=round(min(max(B, .5), 1.5), 2), punkte=P, v=v, frei=float(gut.mean()))


def koerper(h):
    """Rechtecke der Abschnitte [(Mitte, Richtung, halbe Länge, halbe Breite)], an Ecken verlängert wie in park_gardens.gd"""
    P, n, out = h["punkte"], len(h["punkte"]), []
    zu = n > 3 and np.hypot(*(P[0] - P[-1])) < .05

    def ecke(i):
        if i in (0, n - 1) and not zu:
            return 0.0
        v, w = P[i] - P[i - 1 if i else n - 2], P[i + 1 if i < n - 1 else 1] - P[i]
        return h["breite"] / 2 * min(math.tan(abs(math.atan2(v[0] * w[1] - v[1] * w[0], v @ w)) / 2), 1)

    for i in range(n - 1):
        L = np.hypot(*(P[i + 1] - P[i]))
        if L > .02:
            r = (P[i + 1] - P[i]) / L
            a, b = P[i] - r * ecke(i), P[i + 1] + r * ecke(i + 1)
            out.append(((a + b) / 2, r, np.hypot(*(b - a)) / 2, h["breite"] / 2))
    return out


def lichte_weite(a, b):
    """Kleinster Abstand zweier Hecken in m, 99 ab 5 m"""
    weit = 99.0
    for c, r, l, w in a:
        q = np.array([-r[1], r[0]])
        s, t = np.arange(-l, l + .05, .05)[:, None], np.arange(-w, w + .05, .05)[:, None]
        R = np.concatenate([c + r * s + q * w, c + r * s - q * w, c + r * l + q * t, c - r * l + q * t])
        for c2, r2, l2, w2 in b:
            if np.hypot(*(c - c2)) < l + l2 + 5:
                d = R - c2
                weit = min(weit, np.hypot(np.maximum(abs(d @ r2) - l2, 0), np.maximum(abs(d @ [-r2[1], r2[0]]) - w2, 0)).min())
    return weit


def durchgaenge(hecken):
    """Zwischen zwei Hecken bleiben mindestens DURCHGANG Meter frei: beide werden dafür gleich viel schmaler"""
    hoch = [h for h in hecken if h["hoehe"] >= .9]
    for _ in range(3):
        k = [koerper(h) for h in hoch]
        eng = [(lichte_weite(k[i], k[j]), i, j) for i in range(len(hoch)) for j in range(i + 1, len(hoch))]
        minus = {}
        for w, i, j in eng:
            if .2 < w < DURCHGANG:                # darunter gehören beide zu einer Hecke
                for e in (i, j):
                    minus[e] = max(minus.get(e, 0), DURCHGANG - w + .02)
        if not minus:
            break
        for e, m in minus.items():
            hoch[e]["breite"] = max(hoch[e]["breite"] - m, .7)
    print("Durchgänge: engster", round(min(w for w, _, _ in eng if w > .2), 2), "m")


def oeffnen(punkte, wege):
    """Hecke dort unterbrechen, wo ein Weg sie kreuzt: [(Ort, lichte Weite)] -> Teilstücke"""
    P = [np.array(p, float) for p in punkte]
    lauf = np.concatenate([[0], np.cumsum([np.hypot(*(b - a)) for a, b in zip(P, P[1:])])])
    weg = []
    for ort, weite in wege:
        best = (9e9, 0)
        for a, b, s in zip(P, P[1:], lauf):
            d = b - a
            u = np.clip((ort - a) @ d / max(d @ d, 1e-9), 0, 1)
            best = min(best, (np.hypot(*(a + d * u - ort)), s + u * np.hypot(*d)))
        weg.append((best[1] - weite / 2, best[1] + weite / 2))
    ort = lambda s: np.array([np.interp(s, lauf, [p[i] for p in P]) for i in (0, 1)])
    stuecke, von = [], 0.0
    for a, b in sorted(weg) + [(lauf[-1], lauf[-1])]:
        if a - von > 1:
            stuecke.append(np.array([ort(von)] + [p for p, s in zip(P, lauf) if von + .05 < s < a - .05] + [ort(a)]))
        von = max(von, b)
    return stuecke


def kreuzungen(osm, punkte):
    """Wege der Karte, die über die Linie laufen: [(Ort, lichte Weite)], jede Stelle nur einmal"""
    out = []
    for tags, W in osm.values():
        if tags.get("highway") not in WEGE or tags.get("area") == "yes" or "tunnel" in tags:
            continue
        for a, b in zip(W, W[1:]):
            for c, d in zip(punkte, punkte[1:]):
                r, s = np.subtract(b, a), np.subtract(d, c)
                n = r[0] * s[1] - r[1] * s[0]
                if abs(n) < 1e-9:
                    continue
                v = np.subtract(c, a)
                t, u = (v[0] * s[1] - v[1] * s[0]) / n, (v[0] * r[1] - v[1] * r[0]) / n
                o = np.add(a, r * t)
                if -1e-6 <= t <= 1 + 1e-6 and -1e-6 <= u <= 1 + 1e-6 and all(np.hypot(*(o - q[0])) > 1 for q in out):
                    out.append((o, WEGE[tags["highway"]]))
    return out


def einwaerts(ring, a):
    """Ring um a nach innen versetzt (Gehrung an den Ecken)"""
    P = np.array(ring[:-1] if ring[0] == ring[-1] else ring, float)
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, np.roll(P, -1, 0))) < 0:
        P = P[::-1]
    v = np.roll(P, -1, 0) - P
    v /= np.hypot(v[:, 0], v[:, 1])[:, None]
    n = np.stack([-v[:, 1], v[:, 0]], -1)
    m = n + np.roll(n, 1, 0)
    m /= np.maximum((m * n).sum(1), .3)[:, None]
    return P + m * a


def auswahl(P, wahr):
    """Zusammenhängende Stücke des Rings, deren Punkte die Bedingung erfüllen"""
    k = len(P)
    w = [wahr(p) for p in P]
    if all(w):
        return [np.concatenate([P, P[:1]])]
    start = next(i for i in range(k) if not w[i])
    out, lauf = [], []
    for i in range(start, start + k + 1):
        if w[i % k]:
            lauf.append(P[i % k])
        elif lauf:
            out.append(np.array(lauf))
            lauf = []
    return [s for s in out if len(s) > 1]


def lustgarten(osm):
    bx, bz = BECKEN
    baender, tuffs, flaechen, silber = [], [], [], []
    for k, mitte in VIERTEL.items():
        P = einwaerts([tuple(p) for p in osm[str(k)][1]], 1.05)
        rund = lambda p: math.hypot(p[0] - bx, p[1] - bz) < RUND + 1.05 + .9
        for s in auswahl(P, rund):
            baender.append(dict(art="stauden", breite=1.0, punkte=s))
        # gerade Seiten: vom Rundweg nach außen, die Farbe wechselt von Rot über Orange nach Gelb
        for s in auswahl(P, lambda p: not rund(p)):
            baender.append(dict(art="band", breite=.60, mitte=BECKEN, punkte=s))
        # Rosette: vier Spitzen und vier Lappen aus dunklem Laub, dazwischen graue Polster
        w0 = math.atan2(mitte[1] - bz, mitte[0] - bx)
        for i in range(4):
            w = w0 + i * math.pi / 2
            for r, g in ((1.6, .9), (3.0, .8), (4.3, .65), (5.4, .5)):
                tuffs.append([mitte[0] + math.cos(w) * r, mitte[1] + math.sin(w) * r, g, 0])
            w += math.pi / 4
            for r, g, s in ((2.0, .75, 0), (3.1, .7, 0)):
                for q in ((-.42, 0, .42) if r > 3 else (0,)):
                    tuffs.append([mitte[0] + math.cos(w + q * .8) * r, mitte[1] + math.sin(w + q * .8) * r, g, 1 if q == 0 else 0])
        tuffs.append([mitte[0], mitte[1], 1.0, 1])
    # Bogenband: zwölf gleiche Bögen, Radius 5,0 m, Mitten 13,8 m vom Becken (gefaltetes Mittel aus dem Luftbild)
    for i in range(12):
        w = math.radians(13.5 + 30 * i)
        m = np.array([bx + math.cos(w) * 13.8, bz + math.sin(w) * 13.8])
        t = w + np.radians(np.linspace(-72, 72, 13))
        silber.append(m + np.stack([np.cos(t), np.sin(t)], -1) * 5.0)
    kreis = lambda c, r, n=28: [[c[0] + math.cos(2 * math.pi * i / n) * r, c[1] + math.sin(2 * math.pi * i / n) * r] for i in range(n)]
    for c in RUNDBEETE:
        flaechen.append(dict(art="rundbeet", mitte=c, umriss=kreis(c, 3.6)))
    for k in NIEREN:
        P = [tuple(p) for p in osm[str(k)][1]]
        Q = einwaerts(P, 1.0)
        baender.append(dict(art="saum", breite=.30, punkte=np.concatenate([Q, Q[:1]])))
        # fünf gelbe Strahlen aus der Mitte des Bogens
        c = np.array(P[:-1]).mean(0)
        aussen = c - np.array(BECKEN)
        w0 = math.atan2(-aussen[1], -aussen[0])
        for i in range(-2, 3):
            w = w0 + i * .55
            a = c + np.array([math.cos(w), math.sin(w)]) * .5
            baender.append(dict(art="strahl", breite=.36, punkte=np.array([a, a + np.array([math.cos(w), math.sin(w)]) * (1.9 - .25 * abs(i))])))
    return dict(baender=baender, tuffs=tuffs, flaechen=flaechen, silber=silber)


def rund(o):
    if isinstance(o, np.ndarray):
        o = o.tolist()
    if isinstance(o, dict):
        return {k: rund(v) for k, v in o.items() if v is not None}
    if isinstance(o, (list, tuple)):
        return [rund(v) for v in o]
    return round(float(o), 2) if isinstance(o, (float, np.floating)) else o


def main():
    osm = json.load(open(sys.argv[1]))
    d = np.load(sys.argv[2]) - np.fromfile(sys.argv[3], dtype="<f4").reshape(2000, 2000)
    hecken = []
    for k, (tags, P) in osm.items():
        if tags.get("barrier") != "hedge" or int(k) in OHNE or not all(X0 + 5 < x < X0 + 1995 and Z0 + 5 < z < Z0 + 1995 for x, z in P):
            continue
        hecken.append(hecke(int(k), P, d))
    # Steht alles unter Baumkronen, gelten die mittleren Maße der Heckengärten
    maess = [h for h in hecken if h["art"] == "schnitt" and h["hoehe"] and h["hoehe"] > 2.4]
    H, B = np.median([h["hoehe"] for h in maess]), np.median([h["breite"] for h in maess])
    frei = [dict(h, mitte=np.mean(h["punkte"], 0)) for h in hecken if h.get("frei", 0) >= .65]
    for h in hecken:
        if h["hoehe"] is None:
            h.update(hoehe=float(H), breite=float(B), geschaetzt=True)
        # Unter Bäumen zieht die Krone die Lage zu sich: dort gilt der Versatz der sechs nächsten freien Hecken
        if h["art"] == "schnitt" and h.get("frei", 0) < .65:
            nah = sorted((o for o in frei if o is not h), key=lambda o: math.dist(o["mitte"], np.mean(h["punkte"], 0)))[:6]
            h["v"] = np.median([o["v"] for o in nah], 0) if math.dist(nah[0]["mitte"], np.mean(h["punkte"], 0)) < 60 else np.zeros(2)
        h["lage"] = h["punkte"] + h.get("v", np.zeros(2))
        print(h["id"], h["art"], "Höhe", h["hoehe"], "Breite", round(h["breite"], 2), "Versatz", h.get("v", np.zeros(2)).round(1), "frei", round(h.get("frei", 0), 2), "geschätzt" if h.get("geschaetzt") else "")
    stuecke = [dict(id=h["id"], art=h["art"], hoehe=h["hoehe"], breite=float(h["breite"]), punkte=q)
               for h in hecken for q in oeffnen(h["lage"], kreuzungen(osm, h["lage"]))]
    durchgaenge(stuecke)
    out = dict(quelle="OpenStreetMap (ODbL), DOM1 und Luftbild des GeoSN als Messgrundlage, erzeugt mit tools/parkgarten.py; Weltmeter [x, z]",
               hecken=stuecke, einzel=[["kamelie_a", *KAMELIE]], mulch=[[*KAMELIE, 5.5]], baeume=BAEUME, **lustgarten(osm))
    with open(sys.argv[4], "w", encoding="utf-8") as f:
        json.dump(rund(out), f, ensure_ascii=False, separators=(",", ":"))
    L = sum(math.dist(p, q) for h in out["hecken"] for p, q in zip(h["punkte"], h["punkte"][1:]))
    print(len(out["hecken"]), "Hecken,", round(L), "m; Median hoher Hecken", round(float(H), 2), "x", round(float(B), 2), "m;", len(out["baender"]), "Bänder")


if __name__ == "__main__":
    main()
