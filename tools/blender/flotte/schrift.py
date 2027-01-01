"""Schriftzüge als Geometrie: liest Umrisse aus einer TrueType-Datei und legt sie gerade, im Bogen oder auf eine Fläche."""
import struct
import numpy as np
from netz import dreiecke, A


class Schrift:
    def __init__(s, pfad, nr=0):
        d = s.d = open(pfad, 'rb').read(); o = 0
        if d[:4] == b'ttcf': o = struct.unpack('>I', d[12 + 4 * nr:16 + 4 * nr])[0]
        n = struct.unpack('>H', d[o + 4:o + 6])[0]; s.t = {}
        for i in range(n):
            t, _, p, l = struct.unpack('>4sIII', d[o + 12 + 16 * i:o + 28 + 16 * i]); s.t[t.decode()] = (p, l)
        h = s.t['head'][0]; s.em = struct.unpack('>H', d[h + 18:h + 20])[0]; lang = struct.unpack('>h', d[h + 50:h + 52])[0]
        g = struct.unpack('>H', d[s.t['maxp'][0] + 4:s.t['maxp'][0] + 6])[0]; p = s.t['loca'][0]
        s.loca = np.frombuffer(d, '>u4', g + 1, p) if lang else np.frombuffer(d, '>u2', g + 1, p).astype(int) * 2
        s.nh = struct.unpack('>H', d[s.t['hhea'][0] + 34:s.t['hhea'][0] + 36])[0]
        c = s.t['cmap'][0]; s.cm = None
        for i in range(struct.unpack('>H', d[c + 2:c + 4])[0]):
            pf, en, of = struct.unpack('>HHI', d[c + 4 + 8 * i:c + 12 + 8 * i])
            if struct.unpack('>H', d[c + of:c + of + 2])[0] == 4 and pf in (0, 3): s.cm = c + of
        s.cache = {}

    def gid(s, z):
        c = ord(z); d = s.d; o = s.cm; k = struct.unpack('>H', d[o + 6:o + 8])[0] // 2
        e = np.frombuffer(d, '>u2', k, o + 14); a = np.frombuffer(d, '>u2', k, o + 16 + 2 * k); de = np.frombuffer(d, '>i2', k, o + 16 + 4 * k); ro = np.frombuffer(d, '>u2', k, o + 16 + 6 * k)
        i = int(np.searchsorted(e, c))
        if i >= k or a[i] > c: return 0
        if ro[i] == 0: return (c + int(de[i])) & 0xffff
        q = o + 16 + 6 * k + 2 * i + int(ro[i]) + 2 * (c - int(a[i])); g = struct.unpack('>H', d[q:q + 2])[0]
        return (g + int(de[i])) & 0xffff if g else 0

    def breite(s, g):
        i = min(g, s.nh - 1); p = s.t['hmtx'][0] + 4 * i; return struct.unpack('>H', s.d[p:p + 2])[0] / s.em

    def umriss(s, g, tiefe=0):
        a, b = int(s.loca[g]), int(s.loca[g + 1])
        if a == b: return []
        d = s.d; o = s.t['glyf'][0] + a; nk = struct.unpack('>h', d[o:o + 2])[0]; o += 10
        if nk < 0:                                                # zusammengesetzte Zeichen (Umlaute)
            r = []
            while tiefe < 4:
                fl, gi = struct.unpack('>HH', d[o:o + 4]); o += 4
                if fl & 1: dx, dy = struct.unpack('>hh', d[o:o + 4]); o += 4
                else: dx, dy = struct.unpack('>bb', d[o:o + 2]); o += 2
                if fl & 8: o += 2
                elif fl & 0x40: o += 4
                elif fl & 0x80: o += 8
                r += [k + [dx / s.em, dy / s.em] for k in s.umriss(gi, tiefe + 1)]
                if not fl & 0x20: break
            return r
        en = np.frombuffer(d, '>u2', nk, o).astype(int); o += 2 * nk; o += 2 + struct.unpack('>H', d[o:o + 2])[0]
        n = en[-1] + 1; fl = []
        while len(fl) < n:
            f = d[o]; o += 1; fl.append(f)
            if f & 8: fl += [f] * d[o]; o += 1
        def achse(kurz, gleich):
            nonlocal o
            v = 0; r = []
            for f in fl[:n]:
                if f & kurz: v += d[o] if f & gleich else -d[o]; o += 1
                elif not f & gleich: v += struct.unpack('>h', d[o:o + 2])[0]; o += 2
                r.append(v)
            return r
        x = achse(2, 16); y = achse(4, 32); P = np.stack([x, y], 1) / s.em; r = []; st = 0
        for e in en:
            p = P[st:e + 1]; f = [q & 1 for q in fl[st:e + 1]]; st = e + 1; m = len(p); q = []
            for i in range(m):                                    # fehlende Stützpunkte zwischen zwei Kontrollpunkten ergänzen
                q.append((p[i], f[i]))
                if not f[i] and not f[(i + 1) % m]: q.append(((p[i] + p[(i + 1) % m]) / 2, 1))
            i0 = next(i for i, z in enumerate(q) if z[1]); q = q[i0:] + q[:i0] + [q[i0]]; k = []; i = 0
            while i < len(q) - 1:
                if q[i + 1][1]: k.append(q[i][0]); i += 1
                else:
                    for t in (0, 0.25, 0.5, 0.75): k.append((1 - t) ** 2 * q[i][0] + 2 * t * (1 - t) * q[i + 1][0] + t * t * q[i + 2][0])
                    i += 2
            r.append(A(k))
        return r

    def zeichen(s, z):
        """Punkte, Dreiecke und Vorschub eines Zeichens; Höhe 1 = Geviert"""
        if z in s.cache: return s.cache[z]
        g = s.gid(z); K = s.umriss(g); fl = [((k[:, 0] * np.roll(k[:, 1], -1) - np.roll(k[:, 0], -1) * k[:, 1]).sum()) / 2 for k in K]
        P = []; F = []
        aussen = [k for k, f in zip(K, fl) if f < 0]; innen = [k for k, f in zip(K, fl) if f > 0]
        for a in aussen:
            poly = a[::-1]                                        # jetzt gegen den Uhrzeigersinn
            def drin(q):
                x, y = q; c = False
                for i in range(len(a)):
                    (x1, y1), (x2, y2) = a[i], a[i - 1]
                    if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
                return c
            for l in sorted([l for l in innen if drin(l[0])], key=lambda l: -l[:, 0].max()):
                l = l[::-1]; i = int(l[:, 0].argmax()); p = l[i]  # Brücke vom rechtesten Lochpunkt zum sichtbaren Außenpunkt
                best = None
                for j in range(len(poly)):
                    q = poly[j]; e = q - p; ok = True
                    for u, w in list(zip(poly, np.roll(poly, -1, 0))) + list(zip(l, np.roll(l, -1, 0))):
                        kr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; d1 = kr(e, u - p); d2 = kr(e, w - p); f = w - u; d3 = kr(f, p - u); d4 = kr(f, q - u)      # np.cross kennt ab numpy 2 nur noch drei Maße
                        if d1 * d2 < -1e-12 and d3 * d4 < -1e-12: ok = False; break
                    if ok and (best is None or e @ e < best[0]): best = (e @ e, j)
                j = best[1]; poly = np.concatenate([poly[:j + 1], l[i:], l[:i + 1], poly[j:]])
            f = dreiecke(poly); F.append(f + sum(len(q) for q in P)); P.append(poly)
        r = (np.concatenate(P) if P else np.zeros((0, 2)), np.concatenate(F) if F else np.zeros((0, 3), int), s.breite(g))
        s.cache[z] = r; return r

    def zug(s, text, hoehe, sperr=0.0):
        """Zeilenlauf, um die Mitte zentriert; hoehe = Versalhöhe in Metern"""
        H = s.zeichen('H')[0][:, 1].max(); m = hoehe / H; x = 0; r = []
        for z in text:
            P, F, b = s.zeichen(z); r.append((P * m, F, x, b * m)); x += b * m + sperr
        w = x - sperr
        return [(P + [q - w / 2, 0], F) for P, F, q, b in r], w

    def bogen(s, text, hoehe, radius, winkel, sperr=0.0):
        """Buchstaben auf einem Kreisbogen, winkel = Gesamtöffnung in Grad; je Zeichen gedreht statt verbogen"""
        H = s.zeichen('H')[0][:, 1].max(); m = hoehe / H; Z = [s.zeichen(z) for z in text]; b = A([q[2] * m for q in Z])
        w = b.sum() / radius; luft = (np.radians(winkel) - w) / max(1, len(Z) - 1); a = np.radians(winkel) / 2; r = []
        for (P, F, _), br in zip(Z, b):
            q = br / radius; k = a - q / 2; c, sn = np.cos(k), np.sin(k); p = P * m - [br / 2, 0]
            r.append((np.stack([-(radius + p[:, 1]) * sn + p[:, 0] * c, (radius + p[:, 1]) * c + p[:, 0] * sn], 1), F)); a -= q + luft
        return r
