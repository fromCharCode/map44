"""Baut die Modelle dieses Ordners ohne Blender: gleicher Ablauf wie build_pil.py, Verdeckung und Anstrahlung rechnet backen.c.

  lm/venv/bin/python tools/blender/pillnitz/backofen.py wp_mitte [...]

Verringern der Figuren und Suche der nächsten Eckpunkte kommen aus ohne_blender.py (Zweig kirchen). Dort fehlt die Anstrahlung, die
Palais haben aber Strahler: Verdeckung, Leuchten und zurückgeworfenes Licht laufen deshalb als Strahlen durch einen Hüllenbaum."""
import ctypes as ct
import hashlib
import math
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import numpy as np
import ohne_blender

ohne_blender.platzhalter()
import build_pil
import build_alt
import figuren
import stufen

ohne_blender.einrichten(build_alt, stufen, figuren)
build = build_alt.build
SZENE, LEUCHTEN = [], []


def laden():
    q = os.path.join(HIER, 'backen.c')
    ordner = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'map44_backen')
    ziel = os.path.join(ordner, hashlib.sha1(open(q, 'rb').read()).hexdigest()[:12] + '.dylib')
    if not os.path.exists(ziel):
        os.makedirs(ordner, exist_ok=True)
        subprocess.run(['cc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', ziel + '.neu', q, '-lm'], check=True)
        os.replace(ziel + '.neu', ziel)
    L = ct.CDLL(ziel)
    L.baue.restype = ct.c_void_p
    return L


C = laden()


def z(a):
    a = np.ascontiguousarray(a, np.float32)
    return a, a.ctypes.data_as(ct.c_void_p)


class Baum:
    def __init__(self, netze):
        self.P, p = z(np.concatenate([np.asarray(q[0], float)[q[1]].reshape(-1, 9) for q in netze]))
        _, h = z(np.concatenate([np.full(len(q[1]), q[2] if len(q) > 2 else .5) for q in netze]))
        self.b = ct.c_void_p(C.baue(p, h, len(self.P)))

    def __del__(self):
        C.frei(self.b)

    def ruf(self, f, P, N, *a):
        (_, p), (_, n) = q = z(P), z(N)
        aus = np.zeros(len(P), np.float32)
        getattr(C, f)(self.b, p, n, len(P), *a, aus.ctypes.data_as(ct.c_void_p))
        return aus.astype(float)

    def frei(self, P, N, strahlen, weit):
        return self.ruf('verdeckung', P, N, strahlen, ct.c_float(weit))

    def licht(self, P, N, L, proben, runden):
        l, lp = z(L)
        return self.ruf('anstrahlung', P, N, lp, len(l), ct.c_float(.4), proben, runden)

    def sonnen(self, P, N, R):
        r, rp = z(R)
        return self.ruf('sonnen', P, N, rp, len(r))


def einruecken(V, F, um=.002):
    """Eckpunkte ein Stück in ihre Fläche hinein. Genau in der Ecke liegt der Punkt auf der Nachbarwand, Strahlen gingen durch sie hindurch"""
    m = V[F].mean(1)
    zum = np.zeros_like(V)
    zahl = np.zeros(len(V))
    for k in range(3):
        np.add.at(zum, F[:, k], m)
        np.add.at(zahl, F[:, k], 1)
    d = np.where(zahl[:, None] > 0, zum / np.maximum(1, zahl)[:, None] - V, 0)
    l = np.linalg.norm(d, axis=1, keepdims=True)
    return V + d * np.minimum(.3, um / np.maximum(1e-9, l))


BAUM = {}


def leeren():
    SZENE.clear()
    LEUCHTEN.clear()
    BAUM.clear()
    t = ohne_blender.types.SimpleNamespace
    LEUCHTEN.append(t(world=t(light_settings=t(distance=3.5), color=(0, 0, 0))))
    return LEUCHTEN[0]


def netz_objekt(name, V, F):
    SZENE.append(ohne_blender._Objekt(name, V, F))
    return SZENE[-1]


def backen(ob, art, proben, **k):
    t = time.time()
    if 'b' not in BAUM:
        # Messdreiecke werfen keinen Schatten. Boden und Figuren haben beim Backen mit Blender keinen Werkstoff und gelten dort als Weiß mit 0,8
        BAUM['b'] = Baum([(q.V, q.F, .5 if q.name == 'bau' else .8) for q in SZENE if q.name != 'mess'])
    b, mess = BAUM['b'], ob.name == 'mess'
    if mess:
        Q = ob.V.reshape(-1, 3, 3)
        P, N = Q.mean(1), np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])
        N /= np.maximum(1e-30, np.linalg.norm(N, axis=1, keepdims=True))
    else:
        P, N = einruecken(ob.V, ob.F), ob.N
    if art == 'AO':
        a = b.frei(P, N, proben, LEUCHTEN[0].world.light_settings.distance)
    elif len(LEUCHTEN) > 1:
        a = b.licht(P, N, np.array(LEUCHTEN[1:]), 3 if mess else 6, 6 if mess else 12)
    else:
        a = np.zeros(len(P))
    print('   %s %s: %d Punkte in %.1f s' % (ob.name, art, len(P), time.time() - t), flush=True)
    return np.repeat(a, 3) if mess else a


def figuren_bauen():
    """Figuren verringern (ohne_blender), dann Verdeckung und Licht von schräg unten aus acht Richtungen wie in build_alt.py"""
    geo, info = build_alt.AKT['geo'], build_alt.AKT['info']
    nutz, putz = {}, set()
    for i, (nm, p, yaw, s) in enumerate(geo.inst):
        nutz[nm] = max(nutz.get(nm, 0), s)
        if geo.figmat.get(i, '').startswith(('Putz', 'TuerHolz')):
            putz.add(nm)
    R = []
    for k in range(8):
        a = math.radians(45 * k)
        d = np.array([math.sin(a) * .75, .66, math.cos(a) * .75])
        R.append((*(-d / np.linalg.norm(d)), 1.0 + .8 * math.cos(a)))
    roh = {}
    for nm, gr in sorted(nutz.items()):
        fn = figuren.FIGUREN[nm]
        V, N, F = figuren.netz(fn, 130)
        V, F = ohne_blender.verringern(V, F, int(getattr(fn, 'tris', build_alt.tris(gr) * (2.2 if nm in build_alt.GRUPPEN else 1))))
        N = figuren.normalen(fn, V)
        g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        um = np.einsum('ij,ij->i', g, N[F].sum(1)) < 0
        F[um] = F[um][:, [0, 2, 1]]
        b = Baum([(V, F)])
        roh[nm] = V, N, F, b.frei(V, N, 96, .5), b.sonnen(V, N, np.array(R))
    if not roh:
        return {}
    voll = np.percentile(np.concatenate([q[4] for q in roh.values()]), 97)
    out = {}
    for nm, (V, N, F, ao, fl) in roh.items():
        c = np.ones((len(V), 4))
        c[:, 0], c[:, 1], c[:, 2], c[:, 3] = ao, 0, .34 if nm in putz else .82, np.sqrt(np.clip(fl / voll * .75, 0, 1))
        c[:, 3] *= math.sqrt(info.get('flut', 1.0)) if build_alt.AKT['strahler'] else 0
        out[nm] = V, N, F, c
    return out


build.leeren, build.backen, build.figuren_bauen = leeren, backen, figuren_bauen
build.punktlicht = lambda p, watt, r=.4: LEUCHTEN.append((p[0], p[1], p[2], watt))
build_alt._netz = netz_objekt

if __name__ == '__main__':
    for name in sys.argv[1:]:
        build_pil.bauwerk(name)
