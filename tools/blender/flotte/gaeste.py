"""Fahrgäste und Schiffsführer: stellt die einfachen Fußgängerfiguren des Spiels (ped_f, ped_m, ped_k) in feste Haltungen und legt sie als
kleine Netze ab. Aufruf: python3.11 gaeste.py --peds <ordner> --aus <ordner>. Knoten "<haltung>_L0" bis "_L2", Blick nach +z, Füße bei y = 0.
COLOR.r = Teil / 8 (0 Haut, 1 Haar, 2 Oberteil, 3 Hose, 4 Schuhe, 5 Zubehör), COLOR.g = Verdeckung. Sitzende: Ursprung unter dem Gesäß."""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from netz import Glb, A

TYP = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; ZAHL = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
TEIL = dict(Skin=0, Hair=1, Top=2, Bottom=3, Shoes=4, Accessory=5)


def quat(x, y, z, w): return A([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def dreh(achse, grad): a = np.radians(grad) / 2; e = A(achse, float) / np.linalg.norm(achse) * np.sin(a); return quat(*e, np.cos(a))


class Figur:
    def __init__(s, pfad):
        b = open(pfad, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.eltern = {c: i for i, k in enumerate(s.j['nodes']) for c in k.get('children', [])}; s.nr = {k.get('name'): i for i, k in enumerate(s.j['nodes'])}

    def feld(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); d = np.dtype(TYP[a['componentType']]); k = ZAHL[a['type']]; st = v.get('byteStride', d.itemsize * k)
        r = np.stack([np.frombuffer(s.b, d, k, o + st * q) for q in range(a['count'])]); return r.astype(float) / (np.iinfo(d).max if a.get('normalized') else 1)

    def ruhe(s, anim='Idle'):
        """örtliche Drehungen und Versätze der Gelenke im ersten Bild der Bewegung"""
        R = {}; T = {}
        for i, k in enumerate(s.j['nodes']): R[i] = quat(*k.get('rotation', [0, 0, 0, 1])); T[i] = A(k.get('translation', [0, 0, 0]), float)
        for a in s.j['animations']:
            if a['name'] != anim: continue
            for c in a['channels']:
                v = s.feld(a['samplers'][c['sampler']]['output'])[0]; i = c['target']['node']
                if c['target']['path'] == 'rotation': R[i] = quat(*v)
                elif c['target']['path'] == 'translation': T[i] = v
        return R, T

    def stellen(s, winkel, anim='Idle'):
        """winkel = {Gelenk: [(Achse in Weltrichtung, Grad), …]}: zusätzliche Drehung um das Gelenk, Kinder drehen mit"""
        R, T = s.ruhe(anim); W = {}
        def welt(i):
            if i in W: return W[i]
            e = welt(s.eltern[i]) if i in s.eltern else np.eye(4); M = np.eye(4); M[:3, :3] = R[i]; M[:3, 3] = T[i]; M = e @ M
            for achse, g in winkel.get(s.j['nodes'][i].get('name'), ()): D = np.eye(4); D[:3, :3] = dreh(achse, g); o = np.eye(4); o[:3, 3] = M[:3, 3]; M = o @ D @ np.linalg.inv(o) @ M
            W[i] = M; return M
        sk = s.j['skins'][0]; B = s.feld(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); G = np.stack([welt(g) @ B[q] for q, g in enumerate(sk['joints'])]); r = []
        for p in s.j['meshes'][0]['primitives']:
            P, N, J, w = (s.feld(p['attributes'][k]) for k in ('POSITION', 'NORMAL', 'JOINTS_0', 'WEIGHTS_0')); M = (G[J.astype(int)] * w[..., None, None]).sum(1) / w.sum(1)[:, None, None]
            r.append((TEIL[s.j['materials'][p['material']]['name']], np.einsum('nij,nj->ni', M[:, :3, :3], P) + M[:, :3, 3], np.einsum('nij,nj->ni', M[:, :3, :3], N), s.feld(p['indices']).astype(int).reshape(-1, 3)))
        return r, {n: W[i][:3, 3] for n, i in s.nr.items() if i in W}


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def beine(l=-84, u=86, auf=7): return dict(UpperLeg_L=[(X, l), (Y, -auf)], UpperLeg_R=[(X, l), (Y, auf)], LowerLeg_L=[(X, u)], LowerLeg_R=[(X, u)])
def arme(vor=-42, beuge=-52, innen=14): return dict(UpperArm_L=[(X, vor)], UpperArm_R=[(X, vor)], LowerArm_L=[(X, beuge), (Y, innen)], LowerArm_R=[(X, beuge), (Y, -innen)])


HALTUNG = {
    'steht0': ('ped_f', {}), 'steht1': ('ped_m', dict(Head=[(Y, 18)])), 'lehnt0': ('ped_m', dict(Spine1=[(X, 14)], Spine2=[(X, 8)], Head=[(X, -12)], **arme(-48, -38, 10))), 'lehnt1': ('ped_f', dict(Spine1=[(X, 11)], Head=[(Y, -22)], **arme(-44, -44, 8))),
    'sitzt0': ('ped_f', dict(Head=[(Y, 14)], **beine(), **arme())), 'sitzt1': ('ped_m', dict(Head=[(Y, -10)], **beine(auf=12), **arme(-34, -40, 8))), 'sitzt2': ('ped_m', dict(Spine1=[(X, 6)], Head=[(Y, 34)], **beine(auf=9), **arme(-58, -46, 16))), 'sitzt3': ('ped_f', dict(Head=[(Y, -30), (X, 6)], **beine(-86, 80, 4), **arme(-52, -58, 18))),
    'kind0': ('ped_k', dict(Head=[(X, -4)], **beine(-84, 74, 8), **arme(-50, -48, 14))), 'fuehrer': ('ped_m', dict(**arme(-46, -44, 6)))}


def verdichten(r, J, sitzt):
    P = np.concatenate([p for _, p, _, _ in r]); N = np.concatenate([n for _, _, n, _ in r]); M = np.concatenate([np.full(len(p), t) for t, p, _, _ in r]); v = np.cumsum([0] + [len(p) for _, p, _, _ in r]); F = np.concatenate([f + v[i] for i, (_, _, _, f) in enumerate(r)])
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; h = J['Hips']; u = h[1] - .10 if sitzt else P[:, 1].min(); P = P - [h[0], u, h[2] - (.06 if sitzt else 0)]
    # Verdeckung: Unterseiten, Achseln und der Schoß liegen im Schatten
    O = np.clip(.62 + .38 * N[:, 1] * .7 + .22, .35, 1.0); return P, N, M, O, F


def grob(P, M, zellen=(.075, .10, .085)):
    """Fernstufe: Ecken in ein Raster zusammenziehen, entartete Dreiecke fallen weg"""
    return np.round(P / zellen).astype(int), M


if __name__ == '__main__':
    a = sys.argv[1:]; arg = lambda n: a[a.index(n) + 1]; g = Glb(0.0); fig = {}
    for name, (datei, w) in HALTUNG.items():
        fig.setdefault(datei, Figur(os.path.join(arg('--peds'), datei + '.glb'))); r, J = fig[datei].stellen(w); r = [q for q in r if q[0] != 5 or name[:5] == 'steht']   # Rucksack und Tasche nur bei Stehenden
        P, N, M, O, F = verdichten(r, J, name[:4] in ('sitz', 'kind'))
        P0, N0, M0, O0, F0 = P, N, M, O, F
        for l in (0, 1, 2):
            if l:
                P, N, M, O, F = P0, N0, M0, O0, F0; K, _ = grob(P, M, (.075, .10, .085) if l == 1 else (.17, .20, .19)); _, inv = np.unique(np.c_[K, M], axis=0, return_inverse=True); inv = inv.reshape(-1); n = inv.max() + 1; z = np.bincount(inv, minlength=n)[:, None]
                P, N = (np.stack([np.bincount(inv, X_[:, i], n) for i in range(3)], 1) / z for X_ in (P, N)); O = np.bincount(inv, O, n) / z[:, 0]; M = np.array([M[np.argmax(inv == i)] for i in range(n)]); F = inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
            # Schiffskoordinaten des Schreibers: (t, y, z) -> Spiel (y, z, t)
            um = lambda V: V[:, [2, 0, 1]]
            g.knoten('%s_L%d' % (name, l), dict(gast=dict(P=um(P), N=um(N), UV=P[:, :2], M=M * 4.0, V=0 * O, O=O, A=0 * O + 1, F=F))); print(name, l, len(F), 'Höhe %.2f' % P[:, 1].max(), 'Tiefe %.2f..%.2f' % (P[:, 2].min(), P[:, 2].max()), 'unten %.2f' % P[:, 1].min())
    p = os.path.join(arg('--aus'), 'gaeste.glb'); g.schreibe(p); print('%.2f MB' % (os.path.getsize(p) / 1e6))
    if not os.path.exists(p + '.import'): open(p + '.import', 'w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_vorlage.txt')).read().replace('@', 'gaeste'))
