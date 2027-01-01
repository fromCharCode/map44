"""Umrisse der Weißen Flotte von oben für Berührungen (dampfer_fahrt.gd): je Schiff konvexe Vielecke für Rumpf, Radkasten und Beiboote,
gemessen am feinen Schiffsnetz zwischen 0,1 und 3,4 m über Wasser. Mit gerechneten Rümpfen stimmten Bug, Heck und die Länge der Radkästen nicht.
Aufruf: python3 umriss.py <ordner mit glb und json> <ziel.json> [bild.png] (braucht numpy, für das Bild Pillow)
Koordinaten: x = voraus ab Schiffsmitte, y = Steuerbord."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decks import SCHIFFE, abtasten, netz


def huelle(P):
    P = sorted(map(tuple, np.round(P, 3))); r = []
    for Q in (P, P[::-1]):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        r += h[:-1]
    return np.array(r)


def vieleck(X, Y, n):
    """Konvexes Vieleck um den Bereich |y| < Y(x), auf beiden Seiten gleich, mit höchstens 2n Ecken. Weg fallen die, die am wenigsten Fläche bringen"""
    H = huelle(np.r_[np.c_[X, Y], np.c_[X, -Y]]); H = sorted(tuple(p) for p in H if p[1] > .001)
    while len(H) > n:
        f = [abs((H[i][0] - H[i - 1][0]) * (H[i + 1][1] - H[i - 1][1]) - (H[i][1] - H[i - 1][1]) * (H[i + 1][0] - H[i - 1][0])) for i in range(1, len(H) - 1)]; H.pop(int(np.argmin(f)) + 1)
    return np.array([(a, -b) for a, b in H] + H[::-1])


def main():
    D, ziel = sys.argv[1], sys.argv[2]; r = {}; bilder = []
    for s in SCHIFFE:
        d = json.load(open(os.path.join(D, s + '.json'))); h = d['laenge'] / 2; P, _ = abtasten(netz(os.path.join(D, s + '.glb')), .06); P = P[(P[:, 1] > .1) & (P[:, 1] < 3.4)]
        x, y = -P[:, 2], np.abs(P[:, 0]); hb = d['rumpfbreite'] / 2; B = np.arange(-h - 1, h + 1, .25); i = np.digitize(x, B); Y = np.array([y[i == k].max() if (i == k).any() else 0 for k in range(len(B) + 1)])[1:]; X = B + .125; g = Y > .02
        teile = []; rumpf = g & (Y < hb + .3)
        if d['rad']:                                              # was über den Rumpf hinausragt: Radkasten mit Ausleger, dahinter bei einigen die Beiboote
            breit = g & (Y > hb + .3); k = 0
            while k < len(breit):
                j = k
                while j < len(breit) and breit[j]: j += 1
                if j - k > 7: teile.append(vieleck(X[k:j], Y[k:j], 5))
                k = j + 1
        R = vieleck(X[rumpf], Y[rumpf], 7); alle = [R] + teile; r[s] = [[[round(float(a), 2), round(float(b), 2)] for a, b in q] for q in alle]; e = d['einstieg'][0]
        print('%-9s halb %.2f  Rumpf %.2f bis %.2f, %.2f breit' % (s, h, R[:, 0].min(), R[:, 0].max(), R[:, 1].max() * 2), *['  Teil %.2f bis %.2f, %.2f breit' % (q[:, 0].min(), q[:, 0].max(), q[:, 1].max() * 2) for q in teile], '  Ponton endet bei %.2f' % (h - e - 6.0))
        bilder.append((s, X[g], Y[g], alle))
    json.dump(r, open(ziel, 'w'), separators=(',', ':'))
    if len(sys.argv) > 3:
        from PIL import Image, ImageDraw
        B = Image.new('RGB', (1700, 300 * ((len(bilder) + 1) // 2)), 'white'); z = ImageDraw.Draw(B)
        for n, (s, X, Y, alle) in enumerate(bilder):
            o = (n % 2 * 850 + 425, n // 2 * 300 + 150); f = lambda p: (o[0] + p[0] * 10.4, o[1] + p[1] * 10.4)
            for a, b in zip(X, Y): z.line([f((a, -b)), f((a, b))], fill=(205, 215, 225), width=2)
            for Q, c in zip(alle, ((200, 30, 30), (20, 90, 200), (20, 150, 60), (150, 90, 20))): z.polygon([f(p) for p in Q], outline=c, width=2)
            z.text((o[0] - 410, o[1] - 140), s, fill='black')
        B.save(sys.argv[3])


if __name__ == '__main__': main()
