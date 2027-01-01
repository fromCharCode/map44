"""Ergänzt schrift.json um einzelne Zeichen mit Vorschub (kleine Texte auf Speisetafel und Aushang) und um weitere Schriftzüge.
Liest die Umrisse unmittelbar aus der TrueType-Datei, kommt also ohne Spiel und ohne Zusatzpakete aus. Maße wie in schrift.gd: 64 Einheiten je
Geviert, Grundlinie bei -25. Aufruf: python zeichen.py"""
import json, os, struct

ORT = os.path.dirname(os.path.abspath(__file__))
SCHRIFTEN = os.path.join(ORT, "../../../godot/assets/fonts/")
ZEICHEN = "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜabcdefghijklmnopqrstuvwxyzäöüß0123456789,.:&-/ "
ZUEGE = {"NotoSans-CondensedBold": ["FÄRBEREI & REINIGUNG"]}


class Datei:
    def __init__(s, pfad):
        s.d = open(pfad, "rb").read()
        s.t = {}
        for i in range(struct.unpack(">H", s.d[4:6])[0]):
            n, _, o, _ = struct.unpack(">4sIII", s.d[12 + 16 * i:28 + 16 * i])
            s.t[n.decode()] = o
        s.geviert = s.u("head", 18, "H")
        s.lang = s.u("head", 50, "h")
        s.breiten = s.u("hhea", 34, "H")
        c = s.t["cmap"]
        s.karte = {}
        for i in range(struct.unpack(">H", s.d[c + 2:c + 4])[0]):
            o = c + struct.unpack(">I", s.d[c + 8 + 8 * i:c + 12 + 8 * i])[0]
            if struct.unpack(">H", s.d[o:o + 2])[0] != 4:
                continue
            n = struct.unpack(">H", s.d[o + 6:o + 8])[0] // 2
            feld = lambda k, art="H": struct.unpack(">%d%s" % (n, art), s.d[o + 14 + k:o + 14 + k + 2 * n])          # noqa: E731, B023
            ende, anfang, schritt, weg = feld(0), feld(2 * n + 2), feld(4 * n + 2, "h"), feld(6 * n + 2)
            for z in ZEICHEN:
                q = ord(z)
                for k in range(n):
                    if anfang[k] <= q <= ende[k]:
                        if weg[k]:
                            p = o + 14 + 6 * n + 2 + 2 * k + weg[k] + 2 * (q - anfang[k])
                            g = struct.unpack(">H", s.d[p:p + 2])[0]
                            s.karte[z] = (g + schritt[k]) % 65536 if g else 0
                        else:
                            s.karte[z] = (q + schritt[k]) % 65536
                        break

    def u(s, tafel, ab, art):
        o = s.t[tafel] + ab
        return struct.unpack(">" + art, s.d[o:o + struct.calcsize(art)])[0]

    def vorschub(s, g):
        return s.u("hmtx", 4 * min(g, s.breiten - 1), "H")

    def zuege(s, g):
        """Umrisse eines Zeichens: Listen von (x, y, auf der Kurve)"""
        a, b = [s.u("loca", 4 * k, "I") if s.lang else 2 * s.u("loca", 2 * k, "H") for k in (g, g + 1)]
        if a == b:
            return []
        o = s.t["glyf"] + a
        d, n = s.d, struct.unpack(">h", s.d[o:o + 2])[0]
        o += 10
        if n < 0:                                 # zusammengesetzt, etwa Ä aus A und Punkten
            aus = []
            while True:
                art, teil = struct.unpack(">HH", d[o:o + 4])
                o += 4
                x, y = struct.unpack(">hh" if art & 1 else ">bb", d[o:o + (4 if art & 1 else 2)])
                o += 4 if art & 1 else 2
                m = [1.0, 0.0, 0.0, 1.0]
                if art & 8:
                    m[0] = m[3] = struct.unpack(">h", d[o:o + 2])[0] / 16384
                    o += 2
                elif art & 64:
                    m[0], m[3] = [v / 16384 for v in struct.unpack(">hh", d[o:o + 4])]
                    o += 4
                elif art & 128:
                    m = [v / 16384 for v in struct.unpack(">hhhh", d[o:o + 8])]
                    o += 8
                assert art & 2, "Teile nach Ankerpunkten kommen in diesen Schriften nicht vor"
                aus += [[(px * m[0] + py * m[2] + x, px * m[1] + py * m[3] + y, k) for px, py, k in z] for z in s.zuege(teil)]
                if not art & 32:
                    return aus
        enden = struct.unpack(">%dH" % n, d[o:o + 2 * n])
        o += 2 * n
        o += 2 + struct.unpack(">H", d[o:o + 2])[0]
        zahl, marken = enden[-1] + 1, []
        while len(marken) < zahl:
            f = d[o]
            o += 1
            marken.append(f)
            if f & 8:
                marken += [f] * d[o]
                o += 1
        achsen = []
        for kurz, gleich in ((2, 16), (4, 32)):
            v, l = 0, []
            for f in marken[:zahl]:
                if f & kurz:
                    v += d[o] if f & gleich else -d[o]
                    o += 1
                elif not f & gleich:
                    v += struct.unpack(">h", d[o:o + 2])[0]
                    o += 2
                l.append(v)
            achsen.append(l)
        P = [(x, y, bool(f & 1)) for x, y, f in zip(*achsen, marken)]
        return [P[a:b] for a, b in zip([0] + [e + 1 for e in enden[:-1]], [e + 1 for e in enden])]


def strecken(zug, teile):
    """Quadratische Bögen in Strecken auflösen"""
    P = []
    for i, p in enumerate(zug):                   # zwischen zwei Stützpunkten liegt stillschweigend ein Kurvenpunkt
        q = zug[(i + 1) % len(zug)]
        P.append(p)
        if not p[2] and not q[2]:
            P.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, True))
    k = next(i for i, p in enumerate(P) if p[2])
    P = P[k:] + P[:k]
    aus = []
    for i, p in enumerate(P):
        if p[2]:
            aus.append(p[:2])
        else:
            a, b = P[i - 1], P[(i + 1) % len(P)]
            for j in range(1, teile):
                t = j / teile
                aus.append(tuple((1 - t) ** 2 * a[c] + 2 * t * (1 - t) * p[c] + t * t * b[c] for c in (0, 1)))
    return [p for i, p in enumerate(aus) if abs(p[0] - aus[i - 1][0]) + abs(p[1] - aus[i - 1][1]) > 1e-6]


kreuz = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])          # noqa: E731
flaeche = lambda p: sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2          # noqa: E731


def innen(p, zug):
    drin = False
    for i in range(len(zug)):
        a, b = zug[i - 1], zug[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            drin = not drin
    return drin


def schneiden(a, b, c, d):
    if a in (c, d) or b in (c, d):
        return False
    return (kreuz(a, b, c) > 0) != (kreuz(a, b, d) > 0) and (kreuz(c, d, a) > 0) != (kreuz(c, d, b) > 0)


def dreiecke(aussen, loecher):
    """Ohren abschneiden. Löcher werden vorher über eine Brücke mit dem Rand verbunden"""
    p = list(aussen)
    for k, loch in enumerate(sorted(loecher, key=lambda l: -max(q[0] for q in l))):
        kanten = [(p[i - 1], p[i]) for i in range(len(p))]
        for l in loecher:
            kanten += [(l[i - 1], l[i]) for i in range(len(l))]
        weite, i, j = min((((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2), i, j) for i, a in enumerate(p) for j, b in enumerate(loch)
                          if not any(schneiden(a, b, c, d) for c, d in kanten))
        p = p[:i + 1] + loch[j:] + loch[:j + 1] + p[i:]
    aus = []
    while len(p) > 3:
        n = len(p)
        for i in range(n):
            a, b, c = p[i - 1], p[i], p[(i + 1) % n]
            if kreuz(a, b, c) <= 1e-9:
                continue
            if any(q not in (a, b, c) and kreuz(a, b, q) >= 0 and kreuz(b, c, q) >= 0 and kreuz(c, a, q) >= 0 for q in p):
                continue
            aus += [a, b, c]
            p.pop(i)
            break
        else:                                     # nur noch Punkte auf einer Linie
            i = min(range(n), key=lambda i: abs(kreuz(p[i - 1], p[i], p[(i + 1) % n])))
            p.pop(i)
    return aus + p if kreuz(*p) > 1e-9 else aus


def zeichen(f, z, teile):
    """Vorschub und Dreiecke in Einheiten der Datei schrift.json"""
    k, g = 64 / f.geviert, f.karte[z]
    Z = [[(x * k, y * k - 25) for x, y in strecken(q, teile)] for q in f.zuege(g)]
    voll = [q[::-1] for q in Z if flaeche(q) < 0]          # Außenränder laufen in TrueType rechts herum
    leer = [q[::-1] for q in Z if flaeche(q) > 0]
    aus = []
    for v in voll:
        loecher = [l for l in leer if innen(l[0], v)]
        aus += dreiecke(v, loecher)
        soll, ist = flaeche(v) + sum(flaeche(l) for l in loecher), sum(flaeche(aus[i:i + 3]) for i in range(0, len(aus), 3))
    if voll:
        soll = sum(flaeche(v) for v in voll) + sum(flaeche(l) for l in leer)
        assert abs(soll - ist) < 0.01 * soll, "%s: Fläche %.1f statt %.1f" % (z, ist, soll)
    return f.vorschub(g) * k, aus


def main():
    pfad = os.path.join(ORT, "schrift.json")
    daten = json.load(open(pfad, encoding="utf-8"))
    f = Datei(SCHRIFTEN + "NotoSans-CondensedSemiBold.ttf")
    daten["_zeichen"] = {}
    for z in ZEICHEN:
        vor, D = zeichen(f, z, 3)
        daten["_zeichen"][z] = [round(vor, 2), [[round(x, 2), round(y, 2)] for x, y in D]]
    for name, texte in ZUEGE.items():
        f = Datei(SCHRIFTEN + name + ".ttf")
        for t in texte:
            x0, aus = 0.0, []
            for z in t:
                vor, D = zeichen(f, z, 6)
                aus += [[round(x + x0, 2), round(y, 2)] for x, y in D]
                x0 += vor
            daten[t] = aus
    json.dump(daten, open(pfad, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(daten["_zeichen"]), "Zeichen,", sum(len(v[1]) for v in daten["_zeichen"].values()) // 3, "Dreiecke")


if __name__ == "__main__":
    main()
