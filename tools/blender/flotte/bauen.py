"""Schiffe bauen: python3.11 bauen.py <schiff|alle> --aus <ordner> [--bild ziel.png --kamera kamera.json:X [--foto-b 1280 --foto-h 553]]"""
import sys, os, json, time, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from netz import *
from stoffe import *
from schiffe import ALLE


def fertig(teil, verd, kante, versatz=(0, 0, 0)):
    r = teil.fest()
    if r is None or len(r['F']) == 0: return None
    if kante: r = feiner(r, kante)
    r = dichten(r); r['O'] = verd.wert(r['P'] + A(versatz, float), r['N']) if verd is not None else np.ones(len(r['P'])); return r


def baue(name, stufen=(0, 1, 2, 3)):
    st = []; verd = None
    for l in stufen:
        t0 = time.time(); s = ALLE[name](l)
        if verd is None: verd = Verdeckung([s.k])
        ax = s.w.get('radachse') if hasattr(s, 'w') else None; r = dict(koerper=fertig(s.k, verd, [1.5, 4.0, 8.0, 0][l]), fein=fertig(s.f, None, 0), glas=fertig(s.g, None, 0))
        rs = (ax[0], s.w['radversatz'] if 'radversatz' in s.w else s.w['Bh'] + .17, ax[1]) if ax else None
        rad = fertig(s.rad, verd, 0, rs) if ax else None; esse = fertig(s.esse, verd, .6 if l == 0 else 0, s.essort) if s.esse.t else None
        st.append(dict(s=s, r=r, rad=rad, esse=esse, radort=rs)); z = lambda x: 0 if x is None else len(x['F'])
        print(name, 'Stufe', l, 'Dreiecke', {k: z(v) for k, v in r.items()}, 'Rad', z(rad), 'Schornstein', z(esse), 'Ecken', sum(len(v['P']) for v in r.values() if v), '%.1f s' % (time.time() - t0), flush=True)
    return st


def schreibe(name, st, aus):
    s = st[0]['s']; g = Glb(s.L)
    for l, x in enumerate(st): g.knoten('L%d' % l, x['r'])
    if st[0]['rad'] is not None:
        t, y, z = st[0]['radort']
        for seite, n in ((1, 'Rad_S'), (-1, 'Rad_B')):
            k = g.knoten(n, None, (t, y * seite, z))
            for l, x in enumerate(st[:3]):
                r = dict(x['rad'])
                if seite < 0: r['P'] = r['P'] * [1, -1, 1]; r['N'] = r['N'] * [1, -1, 1]; r['F'] = r['F'][:, ::-1]
                r['P'] = r['P'] + [s.L / 2, 0, 0]; g.knoten('%s_L%d' % (n, l), dict(koerper=r), None, k)
    if st[0]['esse'] is not None:
        k = g.knoten('Schornstein', None, s.essort)
        for l, x in enumerate(st): r = dict(x['esse']); r['P'] = r['P'] + [s.L / 2, 0, 0]; g.knoten('Schornstein_L%d' % l, dict(koerper=r), None, k)
    os.makedirs(aus, exist_ok=True); g.schreibe(os.path.join(aus, name + '.glb')); im = os.path.join(aus, name + '.glb.import')
    if not os.path.exists(im):                                    # eigene Ausbaustufen statt der automatischen, keine Tangenten
        open(im, 'w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_vorlage.txt')).read().replace('@', name))
    daten(s, name, aus, st[0]['r']['koerper']['P'])
    print(name, '%.1f MB' % (os.path.getsize(os.path.join(aus, name + '.glb')) / 1e6))


def daten(s, name, aus, P):
    m = dict(s.fest_meta); m['fahnen'] = s.fahnen; m['plaetze'] = getattr(s, 'plaetze', []); o = m['oberdeck']; w = getattr(s, 'w', None) or {}
    # Stehplätze an der Reling des Oberdecks, Blick nach außen; Platz des Schiffsführers
    m['steher'] = [[round(float(t), 2), sg * round(o[3] - .42, 2), round(o[2] + .03, 2), 90 * sg] for t in np.arange(o[0] + 1.2, o[1] - 1.5, 1.37) for sg in (1, -1)] if o else []
    h = w.get('steuerhaus'); m['fuehrer'] = [round(float(np.mean([p[0] for p in h['pfad']])) + .35, 2), .15, round(float(h['z']), 2), 180] if h else m['fuehrer']
    # Einstieg: Mitte des Pontons (t) und halbe Breite der Bordwand dort. Der Ponton endet dicht vor dem Radkasten
    if m['rad']:
        t, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; vorn = t[(y > m['rumpfbreite'] / 2 + .6) & (z > .6) & (z < 2.6) & (t < m['rad'][0]) & (t > m['rad'][0] - 12)].min(); e = vorn - 6.2
        m['einstieg'] = [round(float(e), 2), round(float(y[(np.abs(t - e) < 4.2) & (z > 0) & (z < 2.2)].max()), 2)]
    else: m['einstieg'] = [m.pop('portal'), m['breite'] / 2]
    m['strahler'] = getattr(s, 'strahler', [])
    json.dump(m, open(os.path.join(aus, name + '.json'), 'w'), ensure_ascii=False)


# ---- Schnellansicht: Punktwolke mit Tiefenpuffer, ohne Grafikkarte -------------------------------------------------

def png(pfad, B):
    h, b = B.shape[:2]; roh = b''.join(b'\0' + B[i].tobytes() for i in range(h)); c = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + c(b'IHDR', struct.pack('>IIBBBBB', b, h, 8, 2, 0, 0, 0)) + c(b'IDAT', zlib.compress(roh, 4)) + c(b'IEND', b''))


def ansicht(x, pfad, kam, b, h, sonne=(-.45, .55, .7), dz=0.0, ueber=2, dichte=1.6, klapp=0, rueck=False):
    """kam = [t, y, z, gieren, nicken, rollen, Brennweite/1000] wie in der Fotovermessung.
    rueck: Prüfbild, Flächen, die man von hinten sieht, erscheinen magenta (im Spiel sind sie unsichtbar)"""
    T_ = []; r = x['r']; T_ += [(r['koerper'], 0), (r['fein'], 0), (r['glas'], 1)]
    if x['rad'] is not None:
        t, y, z = x['radort']; a = dict(x['rad']); a['P'] = a['P'] + [t, y, z]; T_.append((a, 0)); c = dict(x['rad']); c['P'] = c['P'] * [1, -1, 1] + [t, -y, z]; c['N'] = c['N'] * [1, -1, 1]; c['F'] = c['F'][:, ::-1]; T_.append((c, 0))
    if x['esse'] is not None: a = dict(x['esse']); a['P'] = a['P'] + A(x['s'].essort); T_.append((a, 0))
    k = A(kam, float); cy, sy, cp, sp, cr, sr = np.cos(k[3]), np.sin(k[3]), np.cos(k[4]), np.sin(k[4]), np.cos(k[5]), np.sin(k[5]); f = A([cy * cp, sy * cp, sp]); re = A([sy, -cy, 0.]); u = np.cross(re, f); R = np.stack([re * cr + u * sr, -re * sr + u * cr, f])
    W, Hh = b * ueber, h * ueber; fo = k[6] * 1000 * ueber; tief = np.full(W * Hh, 1e9); farbe = np.zeros((W * Hh, 3)); farbe[:] = (.42, .47, .52); C0 = k[:3] - [0, 0, dz]; FA = np.zeros((33, 3))
    for m, c in FARBE.items(): FA[m] = c
    so = norm(A(sonne)); rng = np.random.default_rng(0)
    def splat(P, F_, tn):
        q = (P - C0) @ R.T; g = q[:, 2] > .3; q = q[g]; F_ = F_[g]; px = (W / 2 + fo * q[:, 0] / q[:, 2]).astype(int); py = (Hh / 2 - fo * q[:, 1] / q[:, 2]).astype(int); g = (px >= 0) & (px < W) & (py >= 0) & (py < Hh); i = py[g] * W + px[g]; d = q[g, 2]; F_ = F_[g]
        o = np.argsort(-d, kind='stable'); i, d, F_ = i[o], d[o], F_[o]; g = d < tief[i]; i, d, F_ = i[g], d[g], F_[g]; tief[i] = d; farbe[i] = F_
    yy, xx = np.mgrid[0:Hh, 0:W]; d = np.stack([(xx - W / 2) / fo, (Hh / 2 - yy) / fo, np.ones_like(xx, float)], -1).reshape(-1, 3) @ R; t = -C0[2] / np.where(np.abs(d[:, 2]) < 1e-9, 1e-9, d[:, 2]); w = (t > 0); tief[w] = t[w] * 1.0; farbe[w] = (.10, .12, .12)
    for r, glas in T_:
        if r is None: continue
        P, F_ = r['P'], r['F']; a, bb, c = P[F_[:, 0]], P[F_[:, 1]], P[F_[:, 2]]; n = np.cross(bb - a, c - a); fl = np.linalg.norm(n, axis=1) / 2; n = n / np.maximum(2 * fl, 1e-12)[:, None]; m = (a + bb + c) / 3; v = C0 - m; ab = np.linalg.norm(v, axis=1); vor = (n * v).sum(1) > 0
        netz = r['M'][F_[:, 0]] == NETZ; vor |= netz; hinten = ~vor; vor |= rueck; cosv = np.abs((n * v).sum(1)) / np.maximum(ab, .1)
        zahl = np.where(vor, np.minimum(fl * cosv * (fo / np.maximum(ab, .5)) ** 2 * dichte + 2.5, 4e6), 0); zahl = np.where(netz, zahl * .12, zahl).astype(int)
        if zahl.sum() > 3e7: zahl = (zahl * (3e7 / zahl.sum())).astype(int)
        i = np.repeat(np.arange(len(F_)), zahl)
        for teil in np.array_split(i, max(1, len(i) // 3000000 + 1)):
            z = rng.random((len(teil), 2)); g = z.sum(1) > 1; z[g] = 1 - z[g]; wa = 1 - z.sum(1); f3 = F_[teil]; Q = a[teil] * wa[:, None] + bb[teil] * z[:, :1] + c[teil] * z[:, 1:]; N = norm(r['N'][f3[:, 0]] * wa[:, None] + r['N'][f3[:, 1]] * z[:, :1] + r['N'][f3[:, 2]] * z[:, 1:])
            ao = r['O'][f3[:, 0]] * wa + r['O'][f3[:, 1]] * z[:, 0] + r['O'][f3[:, 2]] * z[:, 1]
            if glas: col = np.tile([.05, .06, .07], (len(teil), 1)); g = rng.random(len(teil)) < .62; Q, N, ao, col = Q[g], N[g], ao[g], col[g]
            else: col = FA[r['M'][f3[:, 0]]].copy(); wp = (r['M'][f3[:, 0]] == RUMPF) & (Q[:, 2] < .2); col[wp] = FA[WASSERPASS]; alt = x['s'].w.get('reling') == 'scher'
            if not glas and alt:                                  # Radkasten sandfarben, zweite grüne Linie am Rumpf
                M = r['M'][f3[:, 0]]; col[(M == WEISS) & (r['V'][f3[:, 0]] > .4)] = (.50, .39, .19); v = (Q[:, 2] - x['s'].zs(Q[:, 0])) * x['s'].bandmass(Q[:, 0]); col[(M == RUMPF) & (v > -1.02) & (v < -.80)] = FA[LINIE]
            li = np.maximum(N @ so, 0) * 1.0 * np.clip(ao * 1.6 - .3, 0, 1) + (.30 + .22 * N[:, 2]) * ao; 
            if rueck: h_ = hinten[teil] if not glas else hinten[teil][g]; Q = Q + norm(Q - C0) * (.02 * h_)[:, None]; col = np.where(h_[:, None], [1., 0., 1.], col); li = np.where(h_, .8, li)
            splat(Q, col * li[:, None], 0)
    B = farbe.reshape(Hh, W, 3).reshape(h, ueber, b, ueber, 3).mean((1, 3)); B = np.clip(B * 1.15, 0, 1) ** (1 / 2.2); png(pfad, (B * 255).astype('u1'))


if __name__ == '__main__':
    a = sys.argv[1:]; arg = lambda n, d=None: a[a.index(n) + 1] if n in a else d; namen = list(ALLE) if a[0] == 'alle' else a[0].split(',')
    for n in namen:
        if '--daten' in a: s = ALLE[n](0); daten(s, n, arg('--aus'), s.k.fest()['P']); continue      # nur die Begleitdatei
        stufen = tuple(int(x) for x in arg('--stufen', '0,1,2,3').split(',')); st = baue(n, stufen)
        if arg('--aus'): schreibe(n, st, arg('--aus'))
        if arg('--bild'):
            for auftrag in json.load(open(arg('--bild'))): ansicht(st[auftrag.get('stufe', 0)], auftrag['ziel'], auftrag['kam'], auftrag['b'], auftrag['h'], auftrag.get('sonne', (-.45, .55, .7)), auftrag.get('dz', 0), dichte=auftrag.get('dichte', 4 if auftrag.get('rueck') else 1.6), rueck=auftrag.get('rueck', False))
    if a[0] == 'alle' and arg('--aus') and '--daten' not in a:       # Anleger gleich mit, damit Schiffe und Pontons zusammen eingelesen werden
        import subprocess
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anleger.py'), '--aus', arg('--aus')], check=True)
