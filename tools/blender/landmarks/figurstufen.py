"""Figurenbibliothek aller Wahrzeichen: jede Figur in drei Stufen, Faltenwurf und Gesicht als Karte.

  python3 tools/blender/landmarks/figurstufen.py -- <Zwischenordner> [nur diese Figuren ...]      (oder mit Blender -b -P)

  nah     bis 20 m, höchstens 8000 Dreiecke, Karte 512 (kleine Zierteile 256, übergroße Figuren mit den Angaben nah und feld mehr)
  mittel  bis 45 m, höchstens 1500 Dreiecke, Karte halb so groß
  grund   steht immer und wirft den Schatten, 250 oder 90 Dreiecke. Er liegt überall ein Stück unter der wahren Oberfläche,
          die feineren Stufen umschließen ihn also: kein Loch beim Überblenden, keine Schattenflecken auf der Figur

Die Karte trägt in RGB die Normale im Raum der Figur und in A die Verschattung der Falten. Beides folgt aus der Formfunktion selbst
(figuren.py: negativ innen), dafür wird jeder Bildpunkt vom groben Netz auf die wahre Oberfläche geschoben. Eine Normale im Raum der
Figur braucht keine Tangenten, und die Nähte der Abwicklung bleiben unsichtbar.

Je Figur liegt das Ergebnis im Zwischenordner, ein abgebrochener Lauf setzt dort fort. Sind alle da, entstehen in zwei Teilen (keine Datei
über 25 MB) figuren_1.glb, figuren_nah_1.png, figuren_mittel_1.png und dasselbe mit _2, dazu figurgrund.npz (das Grundmodell setzt build.py
je Bauwerk zu einem Netz zusammen).
"""
import math
import os
import struct
import sys
import time
import zlib

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import figuren
import figuren_fein
import lmlib
import schloss_figuren

ART = os.path.join(HIER, '..', '..', '..', 'godot', 'assets')
TEILE = 2               # Dateien der Bibliothek, wie landmarks.gd, FIGUR_TEILE
BIB = [os.path.join(ART, 'models', 'landmarks', f'figuren_{t + 1}.glb') for t in range(TEILE)]
GRUND = os.path.join(HIER, 'figurgrund.npz')
ATLAS = (4096, 2560)    # Breite und Höhe der Karte eines Teils
TIEFE = .012            # so weit liegt das Grundmodell unter der Oberfläche (Figurenhöhe 1), bei 2 m Höhe 2,4 cm
UEBERSTAND = .05        # höchstens dieser Anteil des Grundmodells darf aus der Figur ragen
STUFEN = (250, 90)      # Grundmodell für Figuren ab 1,2 m und für Zierteile


def ziele(fn):
    """Dreiecke der Nah- und der Mittelstufe"""
    gross = getattr(fn, 'nah', 8000)
    n = min(gross, getattr(fn, 'tris', 4200))
    return n, int(np.clip(.25 * n, 350, 1500 * gross / 8000))


def grundstufe(fn, s):
    """Nummer des Grundmodells für eine Figur mit dem Maßstab s"""
    return 0 if (fn.hi[1] - fn.lo[1]) * s >= 1.2 else 1


def abstand(fn, P):
    return figuren.werte(fn, P)


def gefaelle(fn, P, e=.004):
    I = np.eye(3) * e
    return np.stack([abstand(fn, P + I[i]) - abstand(fn, P - I[i]) for i in range(3)], 1) / (2 * e)


def wert_gefaelle(fn, P, e=.004):
    """Wert und Gefälle zusammen aus den vier Ecken eines Tetraeders, das spart gegenüber sieben Einzelwerten fast die Hälfte"""
    K = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], float)
    w = np.stack([abstand(fn, P + k * e) for k in K])
    return w.mean(0), np.einsum('ij,ik->jk', w, K) / (4 * e)


def einheit(N):
    return N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))


def auflegen(fn, P, N, weit, runden=2):
    """Punkte entlang des Gefälles auf die wahre Oberfläche schieben, höchstens 'weit' und nie auf eine Gegenseite"""
    Q = P.copy()
    for _ in range(runden):
        a, g = wert_gefaelle(fn, Q, .0015)
        Q -= g * (a / np.maximum(.05, (g * g).sum(1)))[:, None]
        d = Q - P
        l = np.linalg.norm(d, axis=1)
        Q = P + d * np.minimum(1, weit / np.maximum(l, 1e-9))[:, None]
    n = einheit(gefaelle(fn, Q, .003))          # die Normale selbst aus beiden Seiten, sonst kippt sie in scharfen Falten
    fremd = (n * N).sum(1) < -.1
    n[fremd], Q[fremd] = N[fremd], P[fremd]
    return Q, n


def hoehlung(fn, P, N):
    """Verschattung enger Falten: Wie viel näher als erwartet liegt Stein, wenn man sich von der Oberfläche entfernt"""
    a = np.zeros(len(P))
    for h, w in ((.010, .30), (.025, .40), (.055, .45)):
        a += w * np.clip(1 - abstand(fn, P + N * h) / h, 0, 1)
    return np.clip(1 - a, .12, 1)


def einwaerts(fn, V, F):
    """Eckpunkte so weit nach innen ziehen, dass auch die Flächen dazwischen unter der Oberfläche liegen"""
    # kleine Zierteile sind nicht auf Höhe 1 modelliert
    tiefe = TIEFE * float(np.clip(fn.hi[1] - fn.lo[1], .25, 1.2))
    V0, V = V, V.copy()
    B = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
    for _ in range(8):
        P = np.einsum('bk,fkj->fbj', B, V[F])
        zu = np.clip(abstand(fn, P.reshape(-1, 3)).reshape(len(F), -1) + tiefe, 0, .02).max(1)
        if zu.max() < 1e-3:
            break
        je = np.zeros(len(V))
        for k in range(3):
            np.maximum.at(je, F[:, k], zu)
        V -= einheit(gefaelle(fn, V)) * je[:, None]
        # dünne Teile wie Stäbe und Finger haben keinen Platz für die volle Tiefe, dort bleibt es bei ihrer Mitte
        d = V - V0
        l = np.linalg.norm(d, axis=1)
        V = V0 + d * np.minimum(1, .05 / np.maximum(l, 1e-9))[:, None]
    return V


def ueberstand(fn, V, F, ab=.004):
    """Anteil der Fläche, der sichtbar aus der wahren Oberfläche ragt"""
    B = np.array([(1 / 3, 1 / 3, 1 / 3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)])
    T = V[F]
    fl = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    w = abstand(fn, np.einsum('bk,fkj->fbj', B, T).reshape(-1, 3)).reshape(len(F), -1)
    return float((fl * (w > ab).mean(1)).sum() / max(1e-9, fl.sum()))


def abwickeln(V, F, winkel=.42, rand=.006):
    """Abwicklung in Inseln: Flächen nach der nächsten der sechs Achsenrichtungen gruppieren, zusammenhängende Inseln flach projizieren und
    dicht in das Quadrat setzen -> UV je Dreiecksecke (T, 3, 2) in 0..1. Nutzt gut doppelt so viel Kartenfläche wie Blenders Winkelprojektion"""
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    gr = np.linalg.norm(n, axis=1)
    n = n / np.maximum(1e-12, gr)[:, None]
    A = np.concatenate([np.eye(3), -np.eye(3)])
    wert = n @ A.T
    # Nachbarn über gemeinsame Kanten
    K = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    wem = np.tile(np.arange(len(F)), 3)
    o = np.lexsort((K[:, 1], K[:, 0]))
    K, wem = K[o], wem[o]
    g = (K[1:] == K[:-1]).all(1)
    a, b = wem[:-1][g], wem[1:][g]
    L = wert.argmax(1)
    for _ in range(12):                                     # einzelne Flächen folgen ihren Nachbarn, solange sie nicht zu schräg stehen
        z = np.zeros((len(F), 6))
        np.add.at(z, (a, L[b]), 1)
        np.add.at(z, (b, L[a]), 1)
        z = np.where(wert > winkel, z + wert * .9, -1)
        neu = z.argmax(1)
        if (neu == L).all():
            break
        L = neu
    ins = np.arange(len(F))                                 # Inseln: kleinste Nummer wandert über gleich gerichtete Nachbarn
    g = L[a] == L[b]
    a, b = a[g], b[g]
    while True:
        m = np.minimum(ins[a], ins[b])
        vor = ins.copy()
        np.minimum.at(ins, a, m)
        np.minimum.at(ins, b, m)
        ins = ins[ins]
        if (ins == vor).all():
            break
    U = np.empty((len(F), 3, 2))
    for k in range(6):
        i = L == k
        x, y = [(2, 1), (0, 2), (0, 1), (2, 1), (0, 2), (0, 1)][k]
        q = V[F[i]][..., [x, y]]
        q[..., 0] *= [-1, 1, 1, 1, -1, -1][k]
        U[i] = q
    _, nr = np.unique(ins, return_inverse=True)
    z = nr.max() + 1
    lo, hi = np.full((z, 2), 1e9), np.full((z, 2), -1e9)
    for e in range(3):
        np.minimum.at(lo, nr, U[:, e])
        np.maximum.at(hi, nr, U[:, e])
    U -= lo[nr][:, None]
    gr = hi - lo
    dreh = gr[:, 1] > gr[:, 0]                              # hohe Inseln legen, das füllt die Zeilen besser
    d = dreh[nr]
    U[d] = np.stack([gr[nr[d], 1][:, None] - U[d][..., 1], U[d][..., 0]], -1)
    gr[dreh] = gr[dreh][:, ::-1]
    folge = np.lexsort((-gr[:, 0], -gr[:, 1]))

    def setzen(s):
        """Inseln im Maßstab s: jede in die unterste Lücke der Silhouette, None wenn das Quadrat nicht reicht"""
        n_ = 256
        H, ort = np.zeros(n_), np.empty((z, 2))
        for i in folge:
            b_, h_ = gr[i] * s + rand
            w = int(np.ceil(b_ * n_))
            if w > n_:
                return None
            f = np.lib.stride_tricks.sliding_window_view(H, w).max(1)
            j = int(f.argmin())
            if f[j] + h_ > 1:
                return None
            ort[i] = j / n_ + rand / 2, f[j] + rand / 2
            H[j:j + w] = f[j] + h_
        return ort
    u, o_ = 0.0, .99 / max(gr[:, 0].max(), 1e-6)
    beste = None
    for _ in range(18):
        s = (u + o_) / 2
        ort = setzen(s)
        if ort is None:
            o_ = s
        else:
            u, beste = s, (s, ort)
    s, ort = beste
    return .004 + (U * s + ort[nr][:, None]) * .992


def rastern(U, n):
    """Bildpunkte je Dreieck -> (Zeile, Spalte, Dreieck, Anteile), jeder Bildpunkt einmal; reicht einen Bildpunkt über den Rand"""
    P = U * n - .5
    lo, hi = np.floor(P.min(1)).astype(int) - 1, np.ceil(P.max(1)).astype(int) + 1
    lo, hi = np.clip(lo, 0, n - 1), np.clip(hi, 0, n - 1)
    b, h = hi[:, 0] - lo[:, 0] + 1, hi[:, 1] - lo[:, 1] + 1
    k = b * h
    d = np.repeat(np.arange(len(U)), k)
    i = np.arange(len(d)) - np.repeat(np.cumsum(k) - k, k)
    x, y = lo[d, 0] + i % b[d], lo[d, 1] + i // b[d]
    A, B, C = P[d, 0], P[d, 1], P[d, 2]
    q = np.stack([x, y], 1).astype(float)
    kr = lambda r, s: r[:, 0] * s[:, 1] - r[:, 1] * s[:, 0]
    f = kr(B - A, C - A)
    gut = np.abs(f) > 1e-9
    f = np.where(gut, f, 1)
    w = np.stack([kr(B - q, C - q), kr(C - q, A - q), kr(A - q, B - q)], 1) / f[:, None]
    # Abstand außerhalb in Bildpunkten: Anteil mal Höhe über der Gegenseite
    seite = np.stack([np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1), np.linalg.norm(B - A, axis=1)], 1)
    aus = np.maximum(0, -w * np.abs(f)[:, None] / np.maximum(seite, 1e-6)).max(1)
    m = gut & (aus < 1.0)
    d, x, y, w, aus = d[m], x[m], y[m], w[m], aus[m]
    r = np.lexsort((aus, y * n + x))
    z = (y * n + x)[r]
    r = r[np.concatenate([[True], z[1:] != z[:-1]])]
    w = np.clip(w[r], 0, 1)
    return y[r], x[r], d[r], w / w.sum(1, keepdims=True)


def fuellen(bild, voll, runden=10):
    """leere Bildpunkte neben den Inseln mit dem Mittel der Nachbarn füllen, sonst zieht die Verkleinerung Ränder"""
    bild, voll = bild.copy(), voll.copy()
    for _ in range(runden):
        s, z = np.zeros_like(bild), np.zeros(voll.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            v = np.roll(voll, (dy, dx), (0, 1))
            s += np.roll(bild, (dy, dx), (0, 1)) * v[..., None]
            z += v
        neu = ~voll & (z > 0)
        bild[neu] = s[neu] / z[neu][:, None]
        voll |= neu
    bild[~voll] = bild[voll].mean(0) if voll.any() else .5
    return bild


def karte(fn, V, N, F, U, n):
    """Normalen und Verschattung der wahren Oberfläche auf dem abgewickelten Netz, (n, n, 4) in 0..1"""
    y, x, d, w = rastern(U, n)
    P = np.einsum('ij,ijk->ik', w, V[F[d]])
    Nn = einheit(np.einsum('ij,ijk->ik', w, N[F[d]]))
    P, nn = auflegen(fn, P, Nn, .035)
    b = np.zeros((n, n, 4))
    b[y, x, :3] = nn * .5 + .5
    b[y, x, 3] = hoehlung(fn, P, nn)
    voll = np.zeros((n, n), bool)
    voll[y, x] = True
    return fuellen(b, voll)


def uebertragen(V0, W, V):
    """Werte des feinen Netzes: Mittel der drei nächsten Eckpunkte"""
    try:
        from scipy.spatial import cKDTree
        return W[cKDTree(V0).query(V, 3)[1]].mean(1)
    except ImportError:                                     # Blenders Python hat kein SciPy
        pass
    from mathutils.kdtree import KDTree
    t = KDTree(len(V0))
    for i, p in enumerate(V0.tolist()):
        t.insert(p, i)
    t.balance()
    return np.array([W[[q[1] for q in t.find_n(p, 3)]].mean(0) for p in V.tolist()])


def figur(name, fein):
    """-> Felder der drei Stufen; fein = (V, N, F, C) aus build.figuren_bauen"""
    from stufen import ausduennen
    fn = figuren.FIGUREN[name]
    V0, _, F0, C0 = (np.asarray(a) for a in fein)
    V0, C0 = V0.astype(float), C0.astype(float)
    feld = getattr(fn, 'feld', 512 if ziele(fn)[0] >= 4000 else 256)
    out = {'feld': feld}
    for st, ziel, n in (('nah', ziele(fn)[0], feld), ('mittel', ziele(fn)[1], feld // 2)):
        V, F = ausduennen(V0, F0, ziel)
        N = einheit(gefaelle(fn, V))
        V, N = auflegen(fn, V, N, .012, 1)
        U = abwickeln(V, F)
        out['karte_' + st] = np.round(karte(fn, V, N, F, U, n) * 255).astype(np.uint8)
        # an den Nähten der Abwicklung braucht ein Eckpunkt mehrere Bildorte
        k = np.column_stack([F.ravel(), np.round(U.reshape(-1, 2) * 1e5).astype(np.int64)])
        u, inv = np.unique(k, axis=0, return_inverse=True)
        i = u[:, 0]
        C = uebertragen(V0, C0, V)
        out.update({'V_' + st: V[i], 'N_' + st: N[i], 'U_' + st: u[:, 1:] / 1e5, 'C_' + st: C[i], 'F_' + st: inv.reshape(-1, 3)})
    for j, ziel in enumerate(STUFEN):
        # Figuren mit Höhlungen, Flügeln oder Stäben brauchen mehr Dreiecke, sonst schneiden die groben Flächen durch die feine Stufe
        for mal in (1, 1.7, 2.9, 5, 8.5):
            V, F = ausduennen(V0, F0, int(ziel * mal))
            N, C = einheit(gefaelle(fn, V)), uebertragen(V0, C0, V)
            V = einwaerts(fn, V, F)
            if ueberstand(fn, V, F) < UEBERSTAND:
                break
        out.update({f'V_g{j}': V, f'N_g{j}': N, f'C_g{j}': C, f'F_g{j}': F})
        out[f'raus_g{j}'] = ueberstand(fn, V, F)
    return out


def png(pfad, a):
    """RGBA-Bild ohne fremde Bibliothek schreiben (Blenders Python hat keine)"""
    h, b = a.shape[:2]
    z = np.empty((h, b * 4 + 1), np.uint8)
    z[:, 0] = 1                                              # Filter „Differenz zum linken Bildpunkt“
    r = a.reshape(h, b, 4)
    z[:, 1:] = np.concatenate([r[:, :1], r[:, 1:] - r[:, :-1]], 1).reshape(h, -1)
    st = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    with open(pfad, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', b, h, 8, 6, 0, 0, 0)) + st(b'IDAT', zlib.compress(z.tobytes(), 7)) + st(b'IEND', b''))


def packen(felder):
    """quadratische Felder (Zweierpotenzen bis 1024) lückenlos setzen -> {Name: (x, y)}: Immer das kleinste freie Quadrat vierteln"""
    ganz = ATLAS[1] // 1024 * 1024                          # der schmale Rest unten nimmt Felder bis 512 auf
    frei = [(1024, x, y) for y in range(0, ganz, 1024) for x in range(0, ATLAS[0], 1024)]
    frei += [(512, x, y) for y in range(ganz, ATLAS[1], 512) for x in range(0, ATLAS[0], 512)]
    ort = {}
    for nm in sorted(felder, key=lambda q: (-felder[q], q)):
        f = felder[nm]
        passt = [q for q in frei if q[0] >= f]
        if not passt:
            raise ValueError(f'Figurenkarte voll: {len(felder)} Figuren passen nicht auf {ATLAS[0]} x {ATLAS[1]}')
        g, x, y = min(passt, key=lambda q: (q[0], q[2], q[1]))
        frei.remove((g, x, y))
        while g > f:
            g //= 2
            frei += [(g, x + g, y), (g, x, y + g), (g, x + g, y + g)]
        ort[nm] = (x, y)
    return ort


def aufteilen(D):
    """Figuren so auf die Teile legen, dass Karten und Netze etwa gleich groß werden: die größte zuerst, immer in den kleineren Teil"""
    L, voll = [[] for _ in range(TEILE)], [0] * TEILE
    for nm in sorted(D, key=lambda q: (-int(D[q]['feld']), -len(D[q]['F_nah']), q)):
        t = voll.index(min(voll))
        L[t].append(nm)
        voll[t] += int(D[nm]['feld']) ** 2
    return L


def zusammensetzen(ordner, namen):
    D = {nm: np.load(os.path.join(ordner, nm + '.npz')) for nm in namen}
    np.savez_compressed(GRUND, **{f'{p}{j}_{nm}': D[nm][f'{p}_g{j}'].astype(np.int32 if p == 'F' else np.float32) for nm in namen for j in range(len(STUFEN)) for p in 'VNCF'})
    # Die Bibliothek zuletzt: build.py nimmt ihr Vorhandensein als Zeichen, dass alles bereitliegt
    for t, L in enumerate(aufteilen(D)):
        teil_schreiben({nm: D[nm] for nm in L}, t)
    n = {st: sum(len(D[nm]['F_' + st]) for nm in namen) for st in ('nah', 'mittel', 'g0', 'g1')}
    print(f'== figurstufen: {len(namen)} Figuren, Dreiecke {n}, GLB {[round(os.path.getsize(b) / 1e6, 1) for b in BIB]} MB, GRUND {os.path.getsize(GRUND) / 1e6:.1f} MB')


def teil_schreiben(D, nr):
    namen = sorted(D)
    ort = packen({nm: int(D[nm]['feld']) for nm in namen})
    tex = os.path.join(ART, 'textures', 'landmarks')
    knoten, netze = [], {}
    for st, teil in (('nah', 1), ('mittel', 2)):
        n = np.array(ATLAS) // teil
        bild = np.full((n[1], n[0], 4), (128, 128, 255, 255), np.uint8)
        for nm in namen:
            d, f = D[nm], int(D[nm]['feld']) // teil
            x, y = ort[nm][0] // teil, ort[nm][1] // teil
            bild[y:y + f, x:x + f] = d['karte_' + st]
            U = (d['U_' + st] * f + [x, y]) / n
            k = f'{st}__{nm}'
            netze[k] = [('Figur', d['V_' + st], d['N_' + st], U, d['C_' + st], d['F_' + st])]
            knoten.append((k, k, (0, 0, 0), 0, 1))
        png(os.path.join(tex, f'figuren_{st}_{nr + 1}.png'), bild)
    lmlib.write_glb(BIB[nr], knoten, netze)


def laden():
    """Grundmodelle für build.py -> {(Name, Stufe): (V, N, C, F)} oder None, solange die Bibliothek fehlt oder unvollständig ist"""
    if not all(os.path.exists(b) for b in [*BIB, GRUND]):
        return None
    d = np.load(GRUND)
    if not all('V0_' + nm in d.files for nm in figuren.FIGUREN):
        print('Error: Figurenbibliothek unvollständig, Figuren werden voll eingebaut')
        return None
    return {(nm, j): (d[f'V{j}_{nm}'].astype(float), d[f'N{j}_{nm}'].astype(float), d[f'C{j}_{nm}'].astype(float), d[f'F{j}_{nm}']) for nm in figuren.FIGUREN for j in range(len(STUFEN))}


def grund_setzen(g, bib):
    """Grundmodelle aller Figuren eines Bauwerks -> {'Größenklasse_Nummer': [(Werkstoff, V, N, U, C, F)]}. Klasse 0 bis 1,6 m, 1 bis 3 m,
    2 darüber: Kleines verschwindet in der Ferne früher (landmarks.gd, GRUND_WEITE). Je Feld von 24 m entsteht ein eigenes Netz: Der
    Import rundet Punkte auf 16 Bit über die Ausdehnung des Netzes, bei 200 m wären das 3 mm und damit so viel wie die Tiefe kleiner Zierteile"""
    out = {}
    for i, (nm, p, yaw, s) in enumerate(g.inst):
        fn = figuren.FIGUREN[nm]
        V, N, C, F = bib[(nm, grundstufe(fn, s))]
        a, b = math.cos(yaw), math.sin(yaw)
        R = np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
        h = (fn.hi[1] - fn.lo[1]) * s
        ort = (0 if h < 1.6 else 1 if h < 3 else 2, math.floor(p[0] / 24), math.floor(p[2] / 24))
        out.setdefault(ort, {}).setdefault(g.figmat.get(i, 'Stone'), []).append((V @ R.T * s + np.array(p), N @ R.T, np.zeros((len(V), 2)), C, F))
    erg = {}
    for nr, (ort, M) in enumerate(sorted(out.items())):
        for mat, L in sorted(M.items()):
            off = np.cumsum([0] + [len(t[0]) for t in L])
            erg.setdefault(f'{ort[0]}_{nr}', []).append((mat,) + tuple(np.concatenate([t[j] for t in L]) for j in range(4)) + (np.concatenate([t[4] + o for t, o in zip(L, off)]),))
    return erg


def main(ordner, nur):
    import build
    os.makedirs(ordner, exist_ok=True)
    fein = build.figuren_bauen()
    build.leeren()
    stand = max(os.path.getmtime(m.__file__) for m in (figuren, figuren_fein, schloss_figuren, sys.modules[__name__]))
    for nm in nur or list(figuren.FIGUREN):
        ziel = os.path.join(ordner, nm + '.npz')
        if os.path.exists(ziel) and os.path.getmtime(ziel) > stand:
            continue
        t = time.time()
        r = figur(nm, fein[nm])
        np.savez(ziel + '.neu.npz', **r)
        os.replace(ziel + '.neu.npz', ziel)
        print(f"   {nm}: nah {len(r['F_nah'])}, mittel {len(r['F_mittel'])}, Grund {len(r['F_g0'])}/{len(r['F_g1'])}, Grund außerhalb {r['raus_g0']:.1%}/{r['raus_g1']:.1%}, {time.time() - t:.0f} s", flush=True)
    alle = list(figuren.FIGUREN)
    if all(os.path.exists(os.path.join(ordner, nm + '.npz')) for nm in alle):
        zusammensetzen(ordner, alle)


if __name__ == '__main__':
    try:
        a = sys.argv[sys.argv.index('--') + 1:]
        # unter dem richtigen Namen laufen, damit build.py dieselben Funktionen findet
        import figurstufen
        figurstufen.main(a[0], a[1:])
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
