"""Modellbau ohne Blender: build_mod.py lädt dieses Modul, wenn bpy fehlt. Gleiches Verfahren wie tools/blender/altstadt/ohne_blender.py,
nur ohne SciPy. Der Rechenkern (rechenkern.c) wird beim ersten Lauf mit dem
C-Compiler des Systems übersetzt und in ALT_CACHE (sonst im Ordner für Zwischendateien) abgelegt.

Ersetzt werden das Backen der Verdeckung, die Anstrahlung durch die Strahler der Module samt Rückstrahlung (gleiche Größen wie in
build.py), das Verringern der Figuren und die Suche der nächsten Eckpunkte. Fertige Figuren bleiben in ALT_CACHE liegen; ändert sich ihr
Skript, werden sie neu gerechnet.
"""
import ctypes
import hashlib
import math
import os
import subprocess
import sys
import tempfile
import types

import numpy as np

HIER = os.path.dirname(os.path.realpath(__file__))
CACHE = os.environ.get('ALT_CACHE') or os.path.join(tempfile.gettempdir(), 'altstadt_bau')
_f = lambda a: np.ascontiguousarray(a, np.float32)
_z = lambda a, t=ctypes.c_float: a.ctypes.data_as(ctypes.POINTER(t))


def _kern():
    q = os.path.join(HIER, 'rechenkern.c')
    os.makedirs(CACHE, exist_ok=True)
    ziel = os.path.join(CACHE, 'rechenkern_%s.so' % hashlib.sha1(open(q, 'rb').read()).hexdigest()[:12])
    if not os.path.exists(ziel):
        subprocess.run(['cc', '-O3', '-ffast-math', '-fno-finite-math-only', '-shared', '-fPIC', '-o', ziel + '.neu', q, '-lm'], check=True)
        os.replace(ziel + '.neu', ziel)
    k = ctypes.CDLL(ziel)
    k.baum_neu.restype = ctypes.c_void_p
    k.verringern.restype = ctypes.c_int
    return k


KERN = None


def kern():
    global KERN
    KERN = KERN or _kern()
    return KERN


class Baum:
    """Dreiecksbaum über [(V, F, Rückstrahlung)]"""

    def __init__(self, netze):
        off = np.cumsum([0] + [len(n[0]) for n in netze])
        V = _f(np.concatenate([n[0] for n in netze]))
        F = np.ascontiguousarray(np.concatenate([np.asarray(n[1]) + o for n, o in zip(netze, off)]), np.int32)
        A = _f(np.concatenate([np.full(len(n[1]), n[2]) for n in netze]))
        self.b = ctypes.c_void_p(kern().baum_neu(_z(V), _z(F, ctypes.c_int32), _z(A), len(F)))

    def __del__(self):
        if getattr(self, 'b', None) and KERN:
            KERN.baum_weg(self.b)

    def verdeckung(self, P, N, proben, weite, ab=.002):
        P, N, o = _f(P), _f(N), np.empty(len(P), np.float32)
        kern().verdeckung(self.b, _z(P), _z(N), len(P), proben, ctypes.c_float(weite), ctypes.c_float(ab), _z(o))
        return o.astype(float)

    def anstrahlung(self, P, N, L, direkt, streu, r=.4, ab=.002):
        P, N, L, o = _f(P), _f(N), _f(L), np.empty(len(P), np.float32)
        kern().anstrahlung(self.b, _z(P), _z(N), len(P), _z(L), len(L), ctypes.c_float(r), direkt, streu, ctypes.c_float(ab), _z(o))
        return o.astype(float)

    def parallel(self, P, N, d, weite=50.0, ab=.002):
        P, N, o = _f(P), _f(N), np.empty(len(P), np.float32)
        kern().parallel(self.b, _z(P), _z(N), len(P), _z(_f(d)), ctypes.c_float(weite), ctypes.c_float(ab), _z(o))
        return o.astype(float)

    def treffer(self, O, D, eins, weite=300.0):
        """-> Entfernung, Nummer des Dreiecks (-1 = nichts), Seite (1 vorn, -1 hinten)"""
        O, D, e, n = _f(O), _f(D), np.ascontiguousarray(eins, np.uint8), len(D)
        t, nr, s = np.empty(n, np.float32), np.empty(n, np.int32), np.empty(n, np.int8)
        kern().treffer(self.b, _z(O), _z(D), n, _z(e, ctypes.c_uint8), ctypes.c_float(weite), _z(t), _z(nr, ctypes.c_int32), _z(s, ctypes.c_int8))
        return t, nr, s


def verringern(v, f, ziel):
    v, f = np.array(v, np.float32, order='C'), np.array(f, np.int32, order='C')
    n = ctypes.c_int(len(v))
    m = kern().verringern(_z(v), ctypes.byref(n), _z(f, ctypes.c_int32), len(f), int(ziel))
    return v[:n.value].astype(float), f[:m]


# ---------- nächste Eckpunkte. Blenders Python hat kein SciPy, dort rechnet NumPy alle Abstände in Blöcken
try:
    from scipy.spatial import cKDTree
except ImportError:
    class cKDTree:
        def __init__(self, P):
            self.P = np.asarray(P, np.float32)
            self.q = np.einsum('ij,ij->i', self.P, self.P)

        def query(self, X, k=1):
            X = np.asarray(X, np.float32)
            Y = X.reshape(-1, 3)
            k_ = min(k, len(self.P))
            D, J = np.empty((len(Y), k_)), np.empty((len(Y), k_), int)
            for i in range(0, len(Y), 400):
                y = Y[i:i + 400]
                d = np.einsum('ij,ij->i', y, y)[:, None] + self.q[None] - 2 * (y @ self.P.T)
                j = np.argpartition(d, k_ - 1, 1)[:, :k_] if k_ < len(self.P) else np.repeat(np.arange(k_)[None], len(y), 0)
                e = np.linalg.norm(self.P[j] - y[:, None], axis=2)
                o = np.argsort(e, 1)
                D[i:i + 400], J[i:i + 400] = np.take_along_axis(e, o, 1), np.take_along_axis(j, o, 1)
            if X.ndim == 1:
                D, J = D[0], J[0]
            return (D[..., 0], J[..., 0]) if k == 1 else (D, J)


class Suche:
    """Schnittstelle von mathutils.kdtree, soweit stufen.py sie benutzt"""

    def __init__(self, n):
        self.P = np.zeros((n, 3))

    def insert(self, p, i):
        self.P[i] = p

    def balance(self):
        self.t = cKDTree(self.P)

    def find(self, p):
        d, j = self.t.query(p)
        return self.P[j], int(j), float(d)


class Naechste:
    """wie stufen.Naechste, alle Stellen in einem Zug"""

    def __init__(self, V, N, W):
        self.N, self.W, self.t = N, W, cKDTree(V)

    def __call__(self, V, N, k=6):
        d, j = self.t.query(V, min(k, len(self.N)))
        g = np.maximum(.02, np.einsum('ijk,ik->ij', self.N[j], N)) ** 2 / (d * d + .01)
        return np.einsum('ij,ijk->ik', g, self.W[j]) / g.sum(1)[:, None]


def platzhalter():
    """leere Module, damit sich die Skripte der Wahrzeichen laden lassen"""
    for nm in ('bpy', 'mathutils', 'mathutils.kdtree'):
        sys.modules.setdefault(nm, types.ModuleType(nm))
    sys.modules['mathutils.kdtree'].KDTree = Suche
    sys.modules['mathutils'].kdtree = sys.modules['mathutils.kdtree']


# ---------- Einbau in den Ablauf von build.py und build_alt.py
class _Objekt:
    def __init__(self, name, V, F):
        self.name, self.V, self.F, self.N = name, np.asarray(V, float), np.asarray(F), None


def figur(figuren, nm, ziel):
    """Figur aus ihrer Beschreibung: Netz, Normalen, Verdeckung, Licht der acht Sonnen von schräg unten (noch nicht normiert)"""
    fn = figuren.FIGUREN[nm]
    q = getattr(sys.modules.get(type(fn).__module__), '__file__', None)
    quellen = {q, figuren.__file__}
    for m in list(sys.modules.values()):                            # Skript, in dem die Figur eingetragen ist
        d = getattr(m, '__file__', None)
        if d and os.path.basename(d).startswith(('figuren', 'schloss_figuren')) and any(v is fn for t in vars(m).values() if isinstance(t, dict) for v in t.values()):
            quellen.add(d)
    h = hashlib.sha1(('%s %d v2 ' % (nm, ziel)).encode())
    for d in sorted(x for x in quellen if x):
        h.update(open(d, 'rb').read())
    pfad = os.path.join(CACHE, 'fig_%s_%s.npz' % (nm, h.hexdigest()[:12]))
    if os.path.exists(pfad):
        z = np.load(pfad)
        return [z[k] for k in ('V', 'N', 'F', 'ao', 'fl')]
    V, N, F = figuren.netz(fn, 130)
    V, F = verringern(V, F, ziel)
    N = figuren.normalen(fn, V)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    um = np.einsum('ij,ij->i', g, N[F].sum(1)) < 0
    F[um] = F[um][:, [0, 2, 1]]
    b = Baum([(V, F, .5)])
    ao = b.verdeckung(V, N, 96, .5)
    fl = np.zeros(len(V))
    for k in range(8):
        a = math.radians(45 * k)
        # Blender-Achsen (x, y, z) der Lichtrichtung, im Spiel (x, z, -y); zur Quelle zeigt das Gegenteil
        r = np.array([math.sin(a) * .75, .66, math.cos(a) * .75])
        fl += (1 + .8 * math.cos(a)) * b.parallel(V, N, -r / np.linalg.norm(r))
    os.makedirs(CACHE, exist_ok=True)
    np.savez(pfad[:-4] + '.neu.npz', V=V, N=N, F=F, ao=ao, fl=fl)
    os.replace(pfad[:-4] + '.neu.npz', pfad)
    print(f'   Figur {nm}: {len(F)} Dreiecke', flush=True)
    return V, N, F, ao, fl


def einrichten(ba, stufen, figuren):
    """setzt die Ersatzteile in build (ba.build), build_alt (ba) und stufen ein"""
    build, szene, lichter, merk = ba.build, [], [], {}

    def leeren():
        szene.clear(); lichter.clear(); merk.clear()
        merk['ls'] = types.SimpleNamespace(distance=3.5)              # build.py stellt hier die Reichweite der Verdeckung ein
        return types.SimpleNamespace(world=types.SimpleNamespace(light_settings=merk['ls'], color=(0, 0, 0)))

    def netz_objekt(name, V, F):
        szene.append(_Objekt(name, V, F))
        return szene[-1]

    def normalen_setzen(ob, N):
        ob.N = N

    def baum():
        if 'b' not in merk:
            # Messdreiecke werfen keinen Schatten. Grau des Baus wie in build.backen, alles Übrige wie Blenders Vorgabe
            merk['b'] = Baum([(q.V, q.F, .5 if q.name == 'bau' else .8) for q in szene if q.name != 'mess'])
        return merk['b']

    def backen(ob, art, proben, **k):
        mess = ob.name == 'mess'
        if mess:
            T = ob.V.reshape(-1, 3, 3)
            P, n = T.mean(1), np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            n /= np.maximum(1e-30, np.linalg.norm(n, axis=1, keepdims=True))
        else:
            P, n = ob.V, ob.N / np.maximum(1e-9, np.linalg.norm(ob.N, axis=1, keepdims=True))
        if art == 'AO':
            w = baum().verdeckung(P, n, proben, merk['ls'].distance, .0005 if mess else .002)
        elif lichter:
            w = baum().anstrahlung(P, n, lichter, 3, max(6, proben // 3), ab=.0005 if mess else .002)
        else:
            w = np.zeros(len(P))
        return np.repeat(w, 3) if mess else w

    def figuren_bauen():
        geo, nutz, putz = ba.AKT['geo'], {}, set()
        for i, (nm, p, yaw, s) in enumerate(geo.inst):
            nutz[nm] = max(nutz.get(nm, 0), s)
            if geo.figmat.get(i, '').startswith(('Putz', 'TuerHolz')):
                putz.add(nm)
        T = {nm: figur(figuren, nm, int(getattr(figuren.FIGUREN[nm], 'tris', ba.tris(gr) * (2.2 if nm in ba.GRUPPEN else 1)))) for nm, gr in sorted(nutz.items())}
        if not T:
            return {}
        ref = np.percentile(np.concatenate([t[4] for t in T.values()]), 97)
        out = {}
        for nm, (V, N, F, ao, fl) in T.items():
            C = np.ones((len(V), 4))
            C[:, 0], C[:, 1], C[:, 2], C[:, 3] = np.clip(ao, 0, 1), 0, .34 if nm in putz else .82, np.sqrt(np.clip(fl / ref * .75, 0, 1))
            C[:, 3] *= math.sqrt(ba.AKT['info'].get('flut', 1.0)) if ba.AKT['strahler'] else 0
            out[nm] = V, N, F, C
        return out

    ba._netz = netz_objekt                                          # build_alt legt das echte Gelände unter und ruft dann dies
    build.leeren, build.normalen_setzen, build.backen, build.figuren_bauen = leeren, normalen_setzen, backen, figuren_bauen
    build.punktlicht = lambda p, watt, r=.4: lichter.append((*p, watt))
    stufen.Naechste = Naechste
    stufen.KDTree = Suche
