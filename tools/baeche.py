#!/usr/bin/env python3
"""Bäche, die in den Kartendaten nur als Linie stehen (Prießnitz, Kaitzbach, Lockwitzbach): Lauf, Spiegel und Breite.

OpenStreetMap führt sie ohne Wasserfläche, deshalb blieb ihr Bett trocken. Die Linie liegt oft ein bis drei Meter neben der Sohle
des Geländemodells. Hier wird sie in die Sohle gerückt, der Spiegel folgt der Sohle flussab nur fallend, die Breite richtet sich nach
der Karte und höchstens nach dem Platz im Bett. Strecken ohne erkennbares Bett und verrohrte Strecken bleiben trocken.
Ausgabe godot/assets/bruecken/baeche/<kachel>.json, gelesen von scripts/brook.gd:
  [{"name", "p": [x, z, Spiegel, halbe Breite, Gefälle, ...] in cm und Promille, "a": Anfang, "e": Ende}]
  Anfang und Ende: 0 läuft in der Nachbarkachel weiter, 1 Rohr oder Durchlass, 2 läuft aus (kein Bett), 3 mündet in eine Wasserfläche
Aufruf: python3 tools/baeche.py <Kachelordner der Kartendaten> <gewaesser.json> [<kachel> ...]
  gewaesser.json: Liste {"t": Schlüssel, "p": [[x, z], ...]} aller Wege mit waterway aus einem OSM-Auszug (ODbL), Spielkoordinaten"""
import json, math, os, sys
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
BAECHE = {"Prießnitz": 3.0, "Kaitzbach": 1.5, "Lockwitzbach": 4.0}       # Breite in m, wenn die Karte keine nennt
SCHRITT = 2.0
QUER = np.arange(-5.0, 5.01, 0.5)          # so weit neben der Linie wird die Sohle gesucht
LUECKE = 70.0                              # so lange Stücke ohne erkennbares Bett werden überbrückt
BETT = 0.30                                # flacher gilt es nicht als Bett
WURZEL = sys.argv[1]
_h, _c = {}, {}


def kachel(x, z):
    return "%d_%d" % (math.floor((x + 411000) / 2000) * 2, math.ceil((5656200 - z) / 2000) * 2 - 2)


def ecke(k):
    e, n = map(int, k.split("_"))
    return e * 1000 - 411000, 5656200 - (n * 1000 + 2000)


def raster(k):
    if k not in _h:
        p = os.path.join(WURZEL, k, "terrain.f32")
        _h[k] = np.memmap(p, "<f4", "r", shape=(2000, 2000)) if os.path.exists(p) else None
    return _h[k]


def zelle(ix, iz):
    k = kachel(ix + 0.5, iz + 0.5)
    r = raster(k)
    if r is None:
        return math.nan
    x0, z0 = ecke(k)
    return float(r[iz - z0, ix - x0])


def boden(x, z):
    """bilinear zwischen den Zellmitten"""
    fx, fz = x - 0.5, z - 0.5
    i, j = math.floor(fx), math.floor(fz)
    u, v = fx - i, fz - j
    return (zelle(i, j) * (1 - u) + zelle(i + 1, j) * u) * (1 - v) + (zelle(i, j + 1) * (1 - u) + zelle(i + 1, j + 1) * u) * v


def nass(x, z):
    """Liegt der Punkt in einer Wasserfläche der Karte?"""
    k = kachel(x, z)
    if k not in _c:
        p = os.path.join(WURZEL, k, "city.json")
        _c[k] = [w["rings"] for w in json.load(open(p))["water"]] if os.path.exists(p) else []
    for ringe in _c[k]:
        c = False
        for r in ringe:
            for (ax, az), (bx, bz) in zip(r, r[1:] + r[:1]):
                if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
                    c = not c
        if c:
            return True
    return False


def ketten(wege):
    """offene Wege gleichen Namens in Fließrichtung aneinanderhängen: [Punkte, Rohr davor, Rohr danach]"""
    zu = lambda w: w["t"].get("tunnel", "no") != "no" or w["t"].get("covered") == "yes"
    offen = [w for w in wege if not zu(w)]
    rohr_a = {tuple(w["p"][0]) for w in wege if zu(w)}
    rohr_e = {tuple(w["p"][-1]) for w in wege if zu(w)}
    anf = {tuple(w["p"][0]): w for w in offen}
    ziel = {tuple(w["p"][-1]) for w in offen}
    out, frei = [], set(id(w) for w in offen)
    for w in sorted(offen, key=lambda w: tuple(w["p"][0]) in ziel):
        if id(w) not in frei:
            continue
        pts = []
        q = w
        while q is not None and id(q) in frei:
            frei.discard(id(q))
            pts += q["p"] if not pts else q["p"][1:]
            q = anf.get(tuple(q["p"][-1]))
        out.append([pts, tuple(pts[0]) in rohr_e, tuple(pts[-1]) in rohr_a, float(str(w["t"].get("width", 0)).replace(",", ".") or 0)])
    return out


def schritt(pts, s):
    a = np.array(pts, float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(a, axis=0).T))])
    t = np.linspace(0, d[-1], max(2, int(round(d[-1] / s)) + 1))
    return np.stack([np.interp(t, d, a[:, 0]), np.interp(t, d, a[:, 1])], 1)


def weich(v, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    return np.convolve(np.pad(v, r, "edge"), k, "valid")


def richtung(p):
    d = np.gradient(p, axis=0)
    return d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


def in_sohle(p):
    """Linie in die Sohle rücken: günstigster Weg durch die Querprofile (dynamisches Programm)"""
    t = richtung(np.stack([weich(p[:, 0], 3), weich(p[:, 1], 3)], 1))
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    H = np.array([[boden(*(p[i] + n[i] * q)) for q in QUER] for i in range(len(p))])
    kost = H - np.nanmin(H, axis=1, keepdims=True) + 0.012 * np.abs(QUER)
    kost = np.where(np.isnan(kost), 9.0, kost)
    sp = 0.25 * np.abs(QUER[:, None] - QUER[None, :]) ** 1.5
    c, zeiger = kost[0].copy(), []
    for i in range(1, len(p)):
        g = c[None, :] + sp
        k = g.argmin(1)
        zeiger.append(k)
        c = g[np.arange(len(QUER)), k] + kost[i]
    k = int(c.argmin())
    weg = [k]
    for z in reversed(zeiger):
        k = int(z[k])
        weg.append(k)
    q = weich(QUER[np.array(weg[::-1])], 2)
    neu = p + n * q[:, None]
    return np.stack([weich(neu[:, 0], 1), weich(neu[:, 1], 1)], 1)


def fallend(y, w=None):
    """flussab nur fallend, Ausgleich benachbarter Verletzer"""
    st = []
    for v in y:
        st.append([v, 1])
        while len(st) > 1 and st[-2][0] < st[-1][0]:
            b, n = st.pop()
            a, m = st.pop()
            st.append([(a * m + b * n) / (m + n), m + n])
    return np.array([v for v, n in st for _ in range(n)])


def lauf(name, pts, rohr_a, rohr_e, breite):
    breite = breite if 0.5 < breite < 12 else BAECHE[name]
    p = in_sohle(schritt(pts, SCHRITT))
    t = richtung(p)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    quer = np.arange(-7.0, 7.01, 0.5)
    H = np.array([[boden(*(p[i] + n[i] * q)) for q in quer] for i in range(len(p))])
    mitte = len(quer) // 2
    sohle = np.min(H[:, mitte - 2:mitte + 3], axis=1)
    if np.isnan(sohle).all():
        return []
    gut = ~np.isnan(H).any(axis=1)
    rand = np.minimum(H[:, :mitte].max(1), H[:, mitte + 1:].max(1)) - sohle
    # Median gegen Brückenreste, dann fallend, dann glätten; Wehre über 35 cm bleiben stehen
    s = np.where(gut, sohle, np.interp(np.arange(len(p)), np.flatnonzero(gut), sohle[gut]))
    med = np.array([np.median(s[max(0, i - 4):i + 5]) for i in range(len(s))])
    f = fallend(med)
    y = np.array([np.average(f[max(0, i - 4):i + 5], weights=np.where(np.abs(f[max(0, i - 4):i + 5] - f[i]) < 0.35, 1.0, 0.0)) for i in range(len(f))]) + 0.02
    # halbe Breite: so weit das Gelände höchstens 25 cm über dem Spiegel liegt
    hw = np.zeros(len(p))
    for i in range(len(p)):
        r = 0
        while r < mitte and min(H[i, mitte + r], H[i, mitte - r]) < y[i] + 0.25 and max(H[i, mitte + r], H[i, mitte - r]) < y[i] + 0.6:
            r += 1
        hw[i] = min(max(r * 0.5 - 0.1, 0.45), breite * 0.5)
    hw = np.maximum(weich(np.array([hw[max(0, i - 1):i + 2].min() for i in range(len(hw))]), 3), 0.45)
    # Bett: Median über 9 m, zu hoch liegende Stellen (Damm, Brückendeck im Raster) gelten als Durchlass
    bett = np.array([np.median(rand[max(0, i - 3):i + 4]) for i in range(len(p))]) > BETT
    frei = s - y < 0.55
    wasser = np.array([nass(*q) for q in p])
    ok = gut & bett & frei & ~wasser
    # kurze trockene Lücken schließen, kurze nasse Stücke streichen
    def laeufe(v):
        a = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(int), [0]])))
        return list(zip(a[::2], a[1::2]))
    for a, b in laeufe(~ok):
        # Zwischen zwei nassen Stücken fließt der Bach weiter, auch wo das Raster kein Bett zeigt: brook.gd gräbt die Rinne. Ein
        # Damm darüber (Weg, Überbauung) ist nach 8 m ein Durchlass
        if a > 0 and b < len(ok) and (b - a) * SCHRITT <= LUECKE and not wasser[a:b].any() and gut[a:b].all() and \
                ((s - y)[a:b].max() < 0.55 or ((b - a) * SCHRITT <= 8 and (s - y)[a:b].max() < 1.2)):
            ok[a:b] = True
    out = []
    for a, b in laeufe(ok):
        if (b - a) * SCHRITT < 18:
            continue
        ende = lambda i, j, rohr: 1 if j < 0 or j >= len(p) else 3 if wasser[j] else 0 if not gut[j] else 1 if not frei[j] else 2
        va = (1 if rohr_a else 2) if a == 0 else ende(a, a - 1, rohr_a)
        ve = (1 if rohr_e else 2) if b == len(p) else ende(b, b, rohr_e)
        g = np.clip(-np.gradient(y[a:b]) / SCHRITT, 0, 0.6)
        out.append({"name": name, "q": np.column_stack([p[a:b], y[a:b], hw[a:b], weich(g, 2)]), "a": va, "e": ve})
    return out


def main():
    W = [w for w in json.load(open(sys.argv[2])) if "waterway" in w["t"]]
    nur = set(sys.argv[3:])
    alle = {}
    for name in BAECHE:
        nasse = trocken = 0.0
        for pts, ra, re, b in ketten([w for w in W if w["t"].get("name") == name]):
            L = sum(math.dist(a, c) for a, c in zip(pts, pts[1:]))
            if L < 20 or (nur and not any(kachel(*q) in nur for q in pts)):
                continue
            teile = lauf(name, pts, ra, re, b)
            m = sum(len(r["q"]) * SCHRITT for r in teile)
            nasse += m
            trocken += max(sum(raster(kachel(*q)) is not None for q in schritt(pts, SCHRITT)) * SCHRITT - m, 0.0)      # ohne Strecken außerhalb der Karte
            for r in teile:
                # an Kachelgrenzen teilen, ein gemeinsamer Punkt
                q = r["q"]
                ks = [kachel(*v[:2]) for v in q]
                i = 0
                while i < len(q):
                    j = i
                    while j + 1 < len(q) and ks[j + 1] == ks[i]:
                        j += 1
                    e = min(j + 1, len(q) - 1)
                    if e > i and (not nur or ks[i] in nur):
                        alle.setdefault(ks[i], []).append({"name": name, "p": [int(round(float(v) * k)) for row in q[i:e + 1] for v, k in zip(row, (100, 100, 100, 100, 1000))],
                                                           "a": r["a"] if i == 0 else 0, "e": r["e"] if e == len(q) - 1 else 0})
                    i = j + 1
        print("%s: Wasser %.0f m, trocken %.0f m" % (name, nasse, trocken))
    ziel = os.path.join(HIER, "../godot/assets/bruecken/baeche")
    os.makedirs(ziel, exist_ok=True)
    for k, v in alle.items():
        json.dump(v, open(os.path.join(ziel, k + ".json"), "w"), separators=(",", ":"), ensure_ascii=False)
    print(len(alle), "Kacheln, %.0f kB" % (sum(os.path.getsize(os.path.join(ziel, k + ".json")) for k in alle) / 1e3), {k: sum(len(r["p"]) // 5 for r in v) for k, v in alle.items()})


if __name__ == "__main__":
    main()
