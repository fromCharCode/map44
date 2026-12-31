"""Prüft die Standorte aus autobahn_schilder.py gegen die gebaute Strecke (Dateien von autobahn_bau.py).
Aufruf: autobahn_schilder_pruefen.py [Plankenliste.json]
Meldet Füße unter 2,0 m vom Belagrand, Anzeigen neben der Streifenmitte, fehlende Gegenanzeigen und doppelte Leitpfosten. Die Liste nennt
Stützen, vor denen eine Schutzplanke fehlt oder zu nah steht: [x, z, Bild, "fehlt" | "zu nah"].
"""
import json
import math
import sys

from shapely.geometry import LineString, Point

GRENZE = 2.0


def main():
    ziel = sys.argv[1] if len(sys.argv) > 1 else None
    sys.argv = sys.argv[:1]
    import autobahn_schilder as A
    from autobahn_schilder_netz import STRECKE
    b = A.Bau()
    decke = b.n.decke
    d = json.loads((A.ZIEL / "schilder.json").read_text(encoding="utf-8"))
    fuesse, tafeln = [], []
    for v in d["kacheln"].values():
        for o in v:
            if o[0] in "tk":
                w = d["bilder"][o[1]][4] * 0.31 if o[7] == 2 else 0
                c, s = math.cos(o[4]), -math.sin(o[4])
                fuesse += [(o[2] + c * q, o[3] + s * q, o[5], o[1], o[0]) for q in {w, -w}]
            else:
                l = math.dist(o[1:3], o[3:5])
                fuesse += ([(o[1], o[2], o[5], o[7][0][0], "b")] if o[0] == "b" else []) + [(o[3], o[4], o[5], o[7][0][0], o[0])]
                tafeln += [(q[0], o[1] + (o[3] - o[1]) * q[1] / l, o[2] + (o[4] - o[2]) * q[1] / l, o[5], q[3] if len(q) > 3 else o[6], id(o)) for q in o[7]]
    nah = []
    for x, z, y, n, art in fuesse:
        e = decke.abstand(x, z, y)
        if e < GRENZE:
            m = min((b.wand[int(i)].distance(Point(x, z)) for i in b.wandbaum.query(Point(x, z).buffer(4)) if b.n.mauern[int(i)][0]), default=99)
            grund = "Trenninsel" if n == "ausfahrt" else "Mauer" if m < 3 else "Brücke" if any(
                decke.stueck[int(i)][4] for i in decke.baum.query(Point(x, z).buffer(4))) else "OHNE GRUND"
            nah.append((round(e, 2), art, n, round(x), round(z), grund))
    print(len(fuesse), "Füße, unter %.1f m vom Belag: %d, auf dem Belag: %d" % (GRENZE, len(nah), sum(q[0] == 0 for q in nah)))
    for q in sorted(nah):
        print("  ", *q)
    # Schutzplanken vor Stützen, die ein Fahrzeug nicht umfährt (einzelne Rohrpfosten kleiner Zeichen brauchen keine)
    liste = []
    for x, z, y, n, art in fuesse:
        if art == "k":
            continue
        p = Point(x, z)
        i = min(decke.baum.query(p.buffer(14)), key=lambda i: decke.form[int(i)].distance(p) + (99 if abs(decke.stueck[int(i)][2][8] - y) > 3.2 else 0), default=None)
        if i is None:
            continue
        r = decke.form[int(i)].exterior
        q = r.interpolate(r.project(p))
        blick = LineString([(q.x, q.y), (x, z)])
        vor = [decke.planken[int(j)] for j in decke.plankenbaum.query(p.buffer(6))]
        if not any(l.intersects(blick) for _t, l in vor):
            liste.append([round(x, 2), round(z, 2), n, "fehlt"])
        elif min(l.distance(p) for _t, l in vor) < A.LUFT - 0.05:
            liste.append([round(x, 2), round(z, 2), n, "zu nah"])
    print("Stützen ohne Planke davor:", sum(q[3] == "fehlt" for q in liste), "Planke zu nah:", sum(q[3] == "zu nah" for q in liste))
    if ziel:
        json.dump(liste, open(ziel, "w"), ensure_ascii=False)
    # Alle Pfosten, auch die kleinen: nicht im Holm einer Planke, im Anpralldämpfer oder im Zaun. In der Mitte der doppelten Planke ist Platz.
    daempfer, zaun = [], []
    for f in STRECKE.glob("4*_5*.json"):
        j = json.loads(f.read_text(encoding="utf-8"))
        daempfer += j.get("daempfer", [])
        zaun += [LineString(l) for z in j.get("zaun", []) for l in z[2] if len(l) > 1]
    eng = []
    for x, z, y, n, art in fuesse:
        p = Point(x, z)
        for i in decke.plankenbaum.query(p.buffer(0.6)):
            t, l = decke.planken[int(i)]
            if (0.12 if t == "DDSP" else -1) < l.distance(p) < 0.5:
                eng.append(("Planke", n, round(x), round(z)))
        eng += [("Dämpfer", n, round(x), round(z)) for q in daempfer if math.dist(q[:2], (x, z)) < 1.2 or math.dist(
            (q[0] - math.sin(q[3]) * 2.5, q[1] - math.cos(q[3]) * 2.5), (x, z)) < 2.9]
        eng += [("Zaun", n, round(x), round(z)) for l in zaun if l.distance(p) < 0.35]
    print("Pfosten in Planke, Dämpfer oder Zaun:", len(eng), *eng[:20])
    # Überkopf: Anzeigen je Richtung und Bogen gegen die Fahrstreifen
    je = {}
    for n, x, z, y, g, o in tafeln:
        je.setdefault((o, round(math.sin(g)), round(math.cos(g)), n[:3] == "led"), []).append((n, x, z, y, g))
    falsch, weit, bogen = [], 0.0, []
    for (o, _s, _c, led), t in je.items():
        n, x, z, y, g = t[0]
        c = [(a, a.lot(x, z)) for a in b.n.achsen]
        c = [(l[0], a, l[1]) for a, l in c if math.cos(math.atan2(a.ab(l[1])[3], a.ab(l[1])[4]) - g) > 0.8]
        _d, a, s = min(c, key=lambda q: q[0])
        q = b.q(a, s)
        if led:
            bogen.append((o, a, s))
            if len(t) != q.n:
                falsch.append((n, round(x), round(z), len(t), q.n))
            weit = max([weit] + [min(abs(a.lot(u[1], u[2])[2] - q.mitte(i)) for i in range(q.n)) for u in t])
    print(len(bogen), "LED-Bögen je Richtung, Anzeigenzahl falsch:", falsch, "größter Versatz zur Streifenmitte %.2f m" % weit)
    leit = decke.leit
    print("Baken neben einem Leitpfosten (unter 3 m längs):", sum(any(math.dist(q, f[:2]) < 3 for q in leit) for f in fuesse if f[3].startswith("bake")))


if __name__ == "__main__":
    main()
