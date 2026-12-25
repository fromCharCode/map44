"""Die sieben älteren Dampfer (1879 bis 1898): sandfarbene Radkästen, Scherengitter, Bugausleger mit Stockanker, Fächer oder
Wappen im Bogenfeld. Jedes Schiff liefert seine eigenen Maße und Anbauten (schiffe.py), hier stehen nur die Bauteile."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
import wappen as W
from aufbau import Schiff
from dampfer import kurve, teilen, kette, _uhr, SCHRIFTEN
from schrift import Schrift

SAND = .5                                                         # Zufallswert auf WEISS: Farbe der Radkästen (Shader: kastenfarbe)


def linien(L, B, T_, st, zm, he, sprung=None, post=1.8):
    """Rumpflinien: Völligkeit wie bei den vermessenen Schiffen, auf Länge und Breite bezogen"""
    q, b = L / 68.7, B / 6.9; e = np.linspace(0, np.pi / 2, 7)
    deck = [(t * q, y * b) for t, y in [(0, .06), (1, .52), (2.3, 1.08), (4.13, 1.82), (6.25, 2.43), (8.3, 2.80), (10.1, 3.04), (12, 3.23), (15, 3.40), (18, 3.45), (52, 3.45), (56, 3.42), (60, 3.27), (63, 2.95)]] + [(L - 3.2 + 3.2 * np.sin(x), max(2.52 * b * np.cos(x), 0)) for x in e]
    wl = [(t * q, y * b) for t, y in [(0, .05), (2, .60), (4.13, 1.25), (6.25, 1.8), (8.3, 2.3), (10.1, 2.65), (12, 2.95), (15, 3.25), (18, 3.41), (22, 3.44), (48, 3.44), (54, 3.32), (58, 3.0), (62, 2.35), (65, 1.55), (67, .9), (68.7, .3)]]
    zs = sprung or [(0, st), (L * .04, st - .07), (L * .09, zm + (st - zm) * .52), (L * .16, zm + (st - zm) * .26), (L * .25, zm + (st - zm) * .08), (L * .36, zm), (L * .55, zm), (L * .7, zm + (he - zm) * .14), (L * .82, zm + (he - zm) * .38), (L * .92, zm + (he - zm) * .72), (L, he)]
    # Hinter dem steilen Hintersteven (tp) hängt das Heck weit über; davor laufen die Spanten scharf V-förmig zusammen
    tp = L - post; zu = he - .34; kiel = [(0, -T_ * .9), (2, -T_), (tp - 6.5, -T_), (tp - 4, -T_ * .82), (tp - 2, -T_ * .42), (tp - .9, .02), (tp, .50), (tp + .7, .50 + (zu - .5) * .42), (L - .3, zu - .07), (L, zu)]
    return dict(deck=deck, wl=wl, sprung=zs, kiel=kiel, hinten=tp, voelligkeit=[(0, 2.6), (5, 3), (12, 5), (18, 9), (L * .70, 9), (tp - 9, 6), (tp - 5, 3.2), (tp - 2, 1.8), (tp, 1.25), (L, 1.35)])


def baender(zg, zb, zc, zo, rohr=(SCHWARZ, 0), kappe=(SCHWARZ, 0)):
    """Schornstein mit weißem Band und den drei Wellenlinien der Reederei; Höhen über Wasser"""
    f = lambda z: (z - zg) / (zo - zg); h = zc - zb; o = [(0, f(zb), *rohr)]; z = zb
    for d, m in ((.17, WEISS), (.055, BLAU), (.16, WEISS), (.055, WASSERPASS), (.16, WEISS), (.055, WASSERPASS), (.345, WEISS)): o.append((f(z), f(z + d * h), m, 0)); z += d * h
    return o + [(f(zc), 1.0, *kappe)]


def stockanker(lod=0, m=1.0):
    """Stockanker am Bugausleger: Ring oben im Ursprung, Schaft hängt nach unten, Arme in x, Stock in y"""
    n = Netz(lod); n.rohr([(0, 0, -.06), (0, 0, -1.25)], [.028, .042], SCHWARZ, 10); w = np.radians(np.linspace(-62, 62, 13)); R = .62
    n.rohr(np.stack([R * np.sin(w), 0 * w, -1.27 + R * .78 - R * .78 * np.cos(w) - 0 * w], 1), np.r_[.018, np.linspace(.03, .045, 6), np.linspace(.043, .03, 5), .018], SCHWARZ, 10)
    for s in (-1, 1):                                             # Flunken: herzförmige Platten an den Armenden
        x, z = s * R * np.sin(np.radians(50)), -1.27 + R * .78 * (1 - np.cos(np.radians(50))); d = norm(A([s * .55, 0, .83])); P = [A([x, y, z]) + d * h for y, h in ((-.03, -.17), (-.13, .02), (0, .24), (.13, .02), (.03, -.17))]; n.vieleck(P, SCHWARZ); n.vieleck(P, SCHWARZ, um=True)
    n.rohr([(0, -.55, -.2), (0, .55, -.2)], .022, SCHWARZ, 8); e = np.linspace(0, 2 * np.pi, 13)[:-1]; n.rohr(np.stack([.07 * np.cos(e), 0 * e, .02 + .07 * np.sin(e)], 1), .013, SCHWARZ, 6, zu=True)
    for y in (-.55, .55): n.dreh([(0, -.045), (.04, -.02), (.04, .02), (0, .045)], (0, y, -.2), SCHWARZ, 10)
    r = Netz(lod); r.kopie(n, mass=m); return r


class Alt(Schiff):
    # ---- Reling mit Scherengitter --------------------------------------------------------------------------------
    def reling(s, pfad, h=1.0, abst=1.5, beide=True, mitte=.60, gitter=True, holz=MAHAGONI):
        P = A(pfad, float); q = Netz(s.lod); e = Netz(s.lod); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        nf = s.w.get('netzfuss', 0) if mitte else 0             # Diesbar: Netz nur in der oberen Hälfte, darunter grüne Stäbe
        if s.lod >= 2: q.gitter(np.stack([P + [0, 0, max(.05, nf - .1)], P + [0, 0, h]], 1), NETZ, UV=np.stack([np.stack([L, 0 * L], 1), np.stack([L, 0 * L + h], 1)], 1), var=.75, winkel=60)
        else:
            for p in teilen(P, abst):
                q.rohr([p, p + [0, 0, h - .02]], .024, s.w.get('relingfarbe', DECK), 8)
                if s.lod == 0: q.dreh([(.05, 0), (.05, .014), (.027, .05)], p, s.w.get('relingfarbe', DECK), 8)
            e.profil(P + [0, 0, h], [(-.045, -.014), (.045, -.014), (.05, .006), (.034, .03), (-.034, .03), (-.05, .006)], holz)
            if nf and gitter: [q.rohr(P + [0, 0, x], .014, s.w.get('relingfarbe', DECK), 6) for x in (nf - .03, nf - .09, nf * .48)]
            elif mitte: e.profil(P + [0, 0, mitte], [(-.014, -.045), (.014, -.045), (.014, .045), (-.014, .045)], holz)
            if not nf: q.rohr(P + [0, 0, .12], .016, s.w.get('relingfarbe', DECK), 6)
            if gitter: u = max(.12, nf); q.gitter(np.stack([P + [0, 0, u], P + [0, 0, h - .02]], 1), NETZ, UV=np.stack([np.stack([L, 0 * L + u], 1), np.stack([L, 0 * L + h - .02], 1)], 1), var=.3, winkel=60)
        if beide: s.f.beidseits(q); s.k.beidseits(e)
        else: s.f.kopie(q); s.k.kopie(e)

    def deckreling(s, a, b, ein=.10, h=1.0, **kw):
        """Reling entlang des Decksrands zwischen a und b"""
        U = np.linspace(a, b, max(3, int((b - a) / (1.0 if s.lod < 2 else 3)))); s.reling(np.stack([U, s.bd(U) - ein, s.zs(U)], 1), h, **kw)

    # ---- Querwände -----------------------------------------------------------------------------------------------
    def querwand(s, t, hb, z0, z1, fenster=(), tueren=(), mat=WEISS, rahmen=MAHAGONI, vorn=True, y0=None, licht=True, var=0.0, sprossen=True):
        """Quer stehende Wand von y0 (oder -hb) bis hb. fenster = (y, b, h, z, art), tueren = (y, b, h, stoff); vorn = Ansicht vom Bug"""
        sg = 1.0 if vorn else -1.0; a, b = (-hb, hb) if y0 is None else (y0, hb); q = Netz(s.lod); g = Netz(s.lod)
        S = lambda u, v, d=0.0: np.stack(np.broadcast_arrays(t + sg * A(d, float), sg * A(u, float), A(v, float)), -1); ua, ub = (a, b) if vorn else (-b, -a); Lo = []
        for (y, br, h, zc, art) in fenster: Lo.append((sg * y, br, h, zc, art))
        Lo.sort(); F = [fensterform(u, zc, br, h, art, 8 if s.lod == 0 else 3) for u, br, h, zc, art in Lo] if s.lod < 2 else []
        wand(q, S, ua, ub, z0, z1, F, mat, du=.8 if s.lod == 0 else 4, dv=3, um=True, var=var)
        for f, (u, br, h, zc, art) in zip(F, Lo):
            sp = [((i / 3, 0), (i / 3, 1)) for i in (1, 2)] + [((0, i / 3), (1, i / 3)) for i in (1, 2)] if sprossen and h > .7 else ()
            oeffnung(q, g, S, f, .03, mat, rahmen, .05, .03, sp if s.lod == 0 else (), um=True)
        if s.lod < 2:
            for (y, br, h, m) in tueren:
                c = A([t - sg * .03, y, z0]); q.kasten(c + [0, 0, h / 2], (.05, br, h), m, .01); q.kasten(c + [-sg * .03, 0, h * .24], (.02, br * .74, h * .34), m, .01, var=.6)
                g.dazu([(c[0] - sg * .032, y + k * br * .36, z0 + j * h) for k, j in ((-1, .47), (1, .47), (1, .93), (-1, .93))], [[0, 2, 1], [0, 3, 2]] if sg > 0 else [[0, 1, 2], [0, 2, 3]], 0, UV=[(0, 0), (1, 0), (1, 1), (0, 1)])
                if s.lod == 0:
                    for k in (-1, 0, 1): q.kasten((c[0] - sg * .035, y + k * br * .36, z0 + h * .70), (.03, .03, h * .46), m, .003)
                    for j in (.47, .62, .78, .93): q.kasten((c[0] - sg * .035, y, z0 + h * j), (.03, br * .74, .03), m, .003)
                    q.dreh([(0, 0), (.02, 0), (.028, .03), (.02, .05), (0, .055)], (c[0] - sg * .03, y + br * .42, z0 + 1.0), MESSING, 10, (-sg, 0, 0))
        if licht and s.lod == 0:                                  # hell gestrichener Gang dahinter, abends beleuchtet
            for d, um in ((.9, vorn),): q.vieleck([(t + sg * d, a + .05, z0), (t + sg * d, b - .05, z0), (t + sg * d, b - .05, z1), (t + sg * d, a + .05, z1)], CREME, um=um)
        s.k.kopie(q); s.g.kopie(g)
        if y0 is not None: s.k.kopie(q, spiegel=True); s.g.kopie(g, spiegel=True)

    # ---- Bogenfeld mit Fächer ------------------------------------------------------------------------------------
    def faecher(s, name, tc, zu, r, hoehe, schrift=.34, winkel=140, strahlen=13, breit=.62, nr=5):
        """Halbrundes weißes Feld, Name im Bogen, darunter schwarze, außen gerundete Strahlen mit weißen Lücken"""
        s.w['bogenversatz'] = tc - s.w['radachse'][0]; fl = hoehe / r; s.bogenfeld(name, r, zu, hoehe=schrift, winkel=winkel, flach=fl, nr=nr)
        if s.lod > 2: return
        t = []; r0, r1 = r * .15, r - schrift - .24
        for a in np.radians(np.linspace(8, 172, strahlen)):
            c, sn = np.cos(a), np.sin(a); b = np.radians(164) * r1 * breit / (strahlen - 1); P = lambda x: (x * c, x * sn * fl); t.append(W.strich([P(r0), P(r0 + (r1 - r0) * .45), P(r0 + (r1 - r0) * .86), P(r1 - b * .16), P(r1)], [b * .22, b * .58, b, b * .72, b * .12], SCHRIFT, 1, 5 if s.lod == 0 else 2))
        a = np.linspace(0, np.pi, 15); t.append(W.flaeche(np.stack([r0 * .8 * np.cos(a), r0 * .8 * fl * np.sin(a)], 1), SCHRIFT, 1)); W.auftragen(s, t, tc, zu + .04, s.w['K'] + .022, 1.0)

    # ---- Bug und Heck --------------------------------------------------------------------------------------------
    def bugausleger(s, z, vor=1.25, anker=True, ab=2.2):
        """Hölzerner Ausleger über dem Vorsteven, daran der Stockanker"""
        if s.lod >= 3: return
        k = s.k; holz = s.w.get('auslegerfarbe', MAHAGONI); st = s.w.get('auslegersteig', .10); k.balken((ab, 0, z), (-vor, 0, z + st), .24, .16, holz, .02); k.kasten((-vor + .12, 0, z + st), (.16, .28, .2), SCHWARZ, .01)
        for sg in (-1, 1): k.balken((ab * .9, sg * .5, z - .02), (.15, sg * .10, z + .02), .10, .07, holz, .01)
        if anker:
            k.kopie(stockanker(s.lod, .95), (-vor + .1, 0, z - .28), 28)
            if s.lod < 2: kette(k, (-vor + .1, 0, z - .24), (-vor + .1, .01, z + .02), 0, SCHWARZ, .1, .012); kette(k, (-vor + .15, .06, z - .2), (.7, .32, z - .25), .22)

    def heckdavit(s, t, h, aus=1.0, anker=True):
        """Weißer Ankerdavit am Heckende, nach vorn über das Deck gekrümmt; daran hängt der Heckanker"""
        z = float(s.zs(t))
        if s.w.get('davitform') == 'rohr': s.k.kopie(T.davit(s.lod, h, aus), (t, 0, z), 90); v = t - aus
        else:
            w = np.linspace(0, 1, 11 if s.lod == 0 else 6); p = np.stack([t - aus * w ** 1.9, 0 * w, z + h * np.sin(w * np.pi / 2 * .93) / np.sin(np.pi / 2 * .93)], 1); v = t - aus
            s.k.rohr(p, np.linspace(.125, .055, len(p)), WEISS, 12 if s.lod == 0 else 6); s.k.kasten((v + .02, 0, z + h - .10), (.07, .05, .16), SCHWARZ)
        if anker:
            s.k.kopie(stockanker(s.lod, .8), (v, 0, z + h - .42), 60)
            if s.lod < 2: kette(s.k, (v, 0, z + h - .15), (v, .005, z + h - .40), 0, SCHWARZ, .09, .011)

    def heckbau(s, d):
        """Totholz, Hintersteven, Ruderblatt, breite Scheuerplanke und Namensbrett am Heck"""
        L, tp, k, lod = s.L, s.w['hinten'], s.k, s.lod; T0 = s.w['T']; q = Netz(lod); U = np.linspace(tp - 4.5, tp, 10 if lod < 2 else 4); zk = s.zk(U)
        q.gitter(np.stack([np.stack([U, 0 * U + .05, np.minimum(zk + .08, .5)], 1), np.stack([U, 0 * U + .05, 0 * U - T0], 1)], 1), RUMPF, nach=(0, 1, 0)); k.beidseits(q)
        k.kasten((tp + .03, 0, (.60 - T0) / 2), (.16, .13, .60 + T0), RUMPF, .02); lang, hoch = d.get('ruder', (2.0, -.12)); k.kasten((tp + .16 + lang / 2, 0, (hoch - T0) / 2), (lang, .09, hoch + T0), d.get('ruderstoff', WASSERPASS), .03)
        if lod < 2: k.rohr([(tp + .14, 0, -.2), (tp + .14, 0, .74)], .07, WEISS, 12)
        if d.get('planke'):                                       # breite Planke unter der Deckskante
            a, b, h = d['planke']; b = min(b, L - .01); te = L - 3.2; n = 3 if lod == 0 else 2; U = np.linspace(a, min(b, te), max(3, int((min(b, te) - a) / .8)))
            if b > te: U = np.r_[U[:-1], te + 3.2 * np.sin(np.linspace(0, np.arcsin((b - te) / 3.2), 14 if lod < 2 else 6))]
            q = Netz(lod); V = np.linspace(0, 1, n); f = np.clip((U - a) / (h * .8), .12, 1) * (np.clip((b - U) / (h * .8), .12, 1) if b < L - .1 else np.clip((s.zs(U) - s.zk(U) - .1) / h, .2, 1)); Z = s.zs(U)[:, None] - .02 - (h * f)[:, None] * V[None]
            F = s.aussen(U[:, None] + 0 * Z, Z, -.055); I = s.aussen(U[:, None] + 0 * Z, Z, .0); G = np.concatenate([I[:, :1], F, I[:, -1:]], 1); q.gitter(G, LINIE, winkel=30); q.vieleck(G[0], LINIE); k.beidseits(q)
        if d.get('bugplanke'):                                    # grüne Planke unter der Deckskante, am Vorsteven beginnend und achtern auslaufend
            b, h = d['bugplanke']; U = np.linspace(.03, b, int(b / (.6 if lod == 0 else 1.5)) + 2); V = np.linspace(0, 1, 3 if lod == 0 else 2); Z = s.zs(U)[:, None] - .02 - (h * np.clip((b - U) / 1.2, .1, 1))[:, None] * V[None]
            q = Netz(lod); F = s.aussen(U[:, None] + 0 * Z, Z, -.03); I = s.aussen(U[:, None] + 0 * Z, Z, .0); G = np.concatenate([F, I[:, -1:]], 1); q.gitter(G, LINIE, winkel=30); k.beidseits(q)
        if d.get('heckring') and lod < 3: t, y, z, w = d['heckring']; k.kopie(T.ring(lod), (t, y, z), w); k.kopie(T.ring(lod), (t, -y, z), -w)
        if d.get('brett') and lod < 3:
            b = d['brett']; te = L - 3.2; ein = b.get('ein', -.03); w = np.linspace(np.arcsin(max(0, 1 - b['lang'] / 3.2)), np.pi / 2, 15 if lod == 0 else 8); U = te + 3.2 * np.sin(w); br = float(s.bd(te)); Y = np.where(w > np.pi / 2 - 1e-6, 0, s.bd(U)); R = np.stack([U, Y], 1); tg = norm(np.gradient(R, axis=0)); R = R + np.stack([tg[:, 1], -tg[:, 0]], 1) * [1, 1] * ein * -1; R[-1, 1] = 0
            bog = np.r_[np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1)[::-1])[::-1], 0]; f = np.clip((bog[0] - bog) / b.get('anlauf', .7), .25, 1) ** .7; z0 = s.zs(U) + b.get('z', .05); zo = z0 + (b['h'][0] + (b['h'][1] - b['h'][0]) * (1 - bog / bog[0])) * f
            q = Netz(lod); a0 = np.c_[R, z0]; o0 = np.c_[R, zo]; i = np.c_[R + np.stack([tg[:, 1], -tg[:, 0]], 1) * .04, 0 * z0]; i[-1, 1] = 0; q.gitter(np.stack([a0, o0, i + np.c_[0 * R, zo], i + np.c_[0 * R, z0]], 1), WEISS, nach=(1, 1, 0), winkel=30); k.beidseits(q)
            if lod < 2:
                fs = Schrift(SCHRIFTEN + b.get('schrift', 'SuperClarendon.ttc'), b.get('nr', 0))
                for text, h, dz, mitte in b['text']:
                    for P, F in fs.zug(text, h, .05 * h / .15)[0]:
                        x = P[:, 0] + mitte; t = np.interp(np.abs(x), bog[::-1], R[::-1, 0]); y = np.interp(np.abs(x), bog[::-1], R[::-1, 1]); n0 = np.stack([np.interp(np.abs(x), bog[::-1], (-tg[:, 1])[::-1]), np.interp(np.abs(x), bog[::-1], tg[:, 0][::-1])], 1); n0 = norm(n0)
                        k.dazu(np.stack([t + n0[:, 0] * .008, (y + n0[:, 1] * .008) * np.where(x < 0, -1, 1), np.interp(t, U, z0) + dz + P[:, 1]], 1), F, SCHRIFT, UV=P)

    def heckreling(s, a, h=1.0, gitter=True):
        """Geländer um das Heck, bei Diesbar und Meissen niedrig und ohne Gitter"""
        L = s.L; e = np.linspace(0, np.pi / 2, 9 if s.lod < 2 else 5); u = np.linspace(a, L - 3.2, max(2, int((L - 3.2 - a) / 1.2) + 1)); b = float(s.bd(L - 3.2)) - .1
        s.reling(np.concatenate([np.stack([u, s.bd(u) - .1, s.zs(u)], 1), np.stack([L - 3.2 + 3.1 * np.sin(e), b * np.cos(e), s.zs(L - 3.2 + 3.1 * np.sin(e))], 1)[1:]]), h, 1.4, mitte=.55 * h, gitter=gitter)

    def rettungsringe(s, orte):
        for (t, y, z, d, *farbe) in orte:
            for sg in (1, -1): s.k.kopie(T.ring(s.lod, *farbe), (t, sg * y, z), d * sg if abs(d) != 90 else d)

    def ausbau(s, d):
        """Gemeinsame Anbauten nach den Kennwerten d"""
        w = s.w; lod = s.lod; k = s.k; zf = lambda t: float(s.zs(t)); K, hb, kv, ka, zb = w['K'], w['Bh'], d['kv'], d['ka'], w['zb']; zo = d.get('zo', zb + .06)
        # Stirn- und Rückwand des Mittschiffshauses mit Glastüren
        vm = d.get('stirnfarbe', MAHAGONI); r = d.get('stirnrahmen', MAHAGONI)
        s.querwand(kv + .05, hb - .02, zf(kv) + .05, zb + .02, d.get('stirnfenster', [(sg * y, .62, 1.0, zf(kv) + 1.5, 'eck') for sg in (-1, 1) for y in (.42, 2.02 * hb / 2.6)]), d.get('stirntueren', [(sg * 1.24 * hb / 2.6, .78, 2.0, r) for sg in (-1, 1)]), vm, r)
        s.querwand(ka - .06, K - .06, zf(ka) + .05, zb + .02, [(hb + .62, .5, .7, zf(ka) + 1.5, 'eck')], [(hb + 1.45, .74, 1.95, d.get('hecktuer', WEISS))], WEISS, d.get('hecktuer', WEISS), vorn=False, y0=hb - .3, var=SAND)
        s.querwand(ka - .05, hb - .3, zf(ka) + .05, zb + .02, [(sg * 1.5, .6, .9, zf(ka) + 1.5, 'eck') for sg in (-1, 1)], [(0, .8, 2.0, MAHAGONI)], d.get('heckwand', WEISS), MAHAGONI, vorn=False)
        s.flaeche(np.linspace(kv, ka, 12), w['coaming'], zb + .045, DECK, .03)                       # begehbares Dach des Mittschiffs
        q = Netz(lod); q.profil([(kv - .02, 0, zb), (kv - .02, hb, zb)], [(-.03, -.10), (.03, -.10), (.03, .06), (-.03, .06)], DECK); q.profil([(ka + .02, 0, zb), (ka + .02, K, zb)], [(-.03, -.06), (.03, -.06), (.03, .06), (-.03, .06)], DECK); k.beidseits(q)
        # Relings: Vordeck, Podest hinter dem Radkasten, Achterdeck, Heck
        a = d['reling'][0]; s.deckreling(a, kv - .12); y = float(s.bd(a)) - .1; s.reling([(a, y, zf(a)), (a, y * .5, zf(a))], 1.0, .8)
        Q = A(w['ausleger'], float); Q = np.c_[Q[:, 0], Q[:, 1] - .09, np.full(len(Q), w['zd'] + .01)]; s.reling(Q[:-1], 1.0, 1.1); s.deckreling(w['ausleger'][-1][0] + .15, d['reling'][1]); s.heckreling(d['reling'][1] + .5, *d.get('heckreling', (1.0, True)))
        # Dächer auf grünen Stützen
        for (a, b, zr, buc, xs, br) in d.get('daecher', ()):
            U = np.linspace(a, b, max(4, int((b - a) / .9))); f = (lambda t, b_=br: np.minimum(s.bd(t) + .05, b_)); s.dach(U, f, zr, buc, dicke=.07)
            s.stuetzen([(t, float(s.bd(t)) - .12, zf(t), (zr(t) if callable(zr) else zr) - .06) for t in xs], .028)
        if d.get('boot'):
            b = d['boot']; w['beiboot'] = dict(t=b[0], y=hb + .82, z=b[1], l=b[2], b=1.5, ab=b[3], fuss=hb - .08, h=1.95, name=b[4], seiten=b[5], haut=b[6] if len(b) > 6 else WEISS, innen=b[7] if len(b) > 7 else LINIE); s.beiboot() if lod < 3 else None
        s.bugausleger(zf(0) + d.get('auslegerhoehe', .12), d.get('ausleger', 1.25))
        if d.get('davit') and lod < 3: s.heckdavit(*d['davit'])
        s.heckbau(d)
        if lod < 3: s.rettungsringe(d.get('ringe', ()))
        # Poller und Kästen auf den Radkastendächern
        q = Netz(lod)
        if lod < 3: q.kopie(T.poller(lod, .36, SCHWARZ), (kv + 2.6, K - .45, zb + .05)); q.kopie(T.poller(lod, .36, SCHWARZ), (ka - .7, K - .45, zb + .05)); [q.kopie(T.kiste(lod, l_, .8, h_, deckel=d.get('kistendeckel')), (d['bogen'][0] + t_, K - 1.3, zb + .05)) for t_, l_, h_ in d.get('kisten', ((-.6, 1.5, .55),))]; q.kopie(T.rettungsbrett(lod), (min(kv + 7.0, ka - 1.6) if d.get('brettlage') is None else d['brettlage'], K - 1.55, zb + .05)) if d.get('brettlage') != 0 else None
        k.beidseits(q)

    def obreling(s, P): s.reling(P, 1.0, 1.0, mitte=0)

    def segel(s, a, b, zt, zf, stuetzen, br=None, wand=None):
        """Weißes Sonnensegel des Hauptdecks auf grünen Stützen; wand = (von, bis): eingehängte Folienwände mit Fenstern"""
        br = br or s.w['Bh'] - .02; s.sonnendach(a, b, br, zt, zf, stuetzen, 1.2, 0); s.stuetzen([(t, float(s.bd(t)) - .12, float(s.zs(t)), zt - .03) for t in stuetzen], .026)
        if wand and s.lod < 3:
            q = Netz(s.lod); g = Netz(s.lod); x0, x1 = wand; n = max(1, int(round((x1 - x0) / 1.9)))
            for i in range(n):
                t0, t1 = x0 + (x1 - x0) * i / n + .03, x0 + (x1 - x0) * (i + 1) / n - .03; y = float(s.bd((t0 + t1) / 2)) - .13; z0 = float(s.zs(t0)) + .1; z1 = zt - .05; zm = z0 + 1.0
                for a0, b0, c0, d0 in ((t0, t1, z0, zm), (t0, t1, z1 - .15, z1), (t0, t0 + .14, zm, z1 - .15), (t1 - .14, t1, zm, z1 - .15)): q.kasten(((a0 + b0) / 2, y, (c0 + d0) / 2), (b0 - a0, .02, d0 - c0), PLANE, .003)
                g.vieleck([(t0 + .14, y, zm), (t1 - .14, y, zm), (t1 - .14, y, z1 - .15), (t0 + .14, y, z1 - .15)], 0, um=True)
            s.k.beidseits(q); s.g.beidseits(g); y = float(s.bd(x1)) - .13; z0 = float(s.zs(x1)) + .1
            s.k.kasten((x1 - .03, 0, z0 + .5), (.02, 2 * y, 1.0), PLANE, .003); s.g.vieleck([(x1 - .03, -y, z0 + 1), (x1 - .03, y, z0 + 1), (x1 - .03, y, zt - .1), (x1 - .03, -y, zt - .1)], 0)

    def dachreling(s, pfad, z, h=1.0):
        """Weiße Rohrreling mit hölzernem Handlauf auf Radkasten und Brücke"""
        s.gelaender(np.c_[A(pfad, float), np.full(len(pfad), z)], h, 1.15, rohre=(.88, .5, .12), netz=False)


def kennwerte(d):
    """Aus den vermessenen Maßen eines Schiffs die Kennwerte für Dampfer/Schiff zusammenstellen"""
    L, B, K, zd, zb, kv, ka = d['L'], d['B'], d['K'], d['zd'], d['zb'], d['kv'], d['ka']; hb = B / 2; r, ax, az = d['rad']; gn = d['podest']; m = d['bogen'][0]
    w = dict(name=d['name'], L=L, B=B, Bh=hb, K=K, T=d['T'], tunnel=(max(kv + 1.2, ax - r - .5), min(ka + 1.0, ax + r + 1.6)), band=1.0, heckrund=3.2, **linien(L, B, d['T'], d['sprung'][0][1], zd - .02, d['sprung'][-1][1], d['sprung'], d.get('post', 1.8)), windenhaube=d.get('windenhaube', LINIE), heckhaube=d.get('heckhaube', d.get('windenhaube', LINIE)), **{k: d[k] for k in ('leistenholz', 'netzfuss', 'auslegerfarbe', 'auslegersteig', 'davitform', 'leistenhoehe', 'hub') if k in d})
    zs = kurve(w['sprung']); f = []
    for t in d['fenster']: f.append((t, d.get('fb', .44), d.get('fh', .50), float(zs(t)) - d.get('ft', .64), d.get('fart', 'weich')))
    for t in d['bull']: f.append((t, .27, .27, float(zs(t)) - .60, 'kreis'))
    sch = d['schornstein']; n = len(d['stirn'])
    w.update(rumpffenster=f, nische=(.96, .96, 0, 0), rumpflaibung=d.get('laibung', (.07, .045, .03) if d.get('fart') == 'scharf' else (.04, .032, .03)), messing=False, steven=d['sprung'][0][1] + .28, wuelste=[], planken=d['planken'], zd=zd, zb=zb, coaming=hb + .2, kastenrand_gruen=1, leiste=d.get('leiste', (.19, .085)), schuerze_ecken=1, feldkern=.55 if d['bogen'][6] == 'faecher' else .35,
        kasten=list(d['stirn']) + [(ka, K), (ka, hb)], kasten_vorn=n, kasten_ende=n + 1, ausleger=[(ka + .03, K), (ka + (gn - ka) * .45, K - .12), (ka + (gn - ka) * .75, K - .55), (gn - .15, (K + hb) / 2), (gn + .5, hb)], auslegertief=.28, verkleidung=(kv - 1.5, kv + 1),
        bullaugen=d['kbull'], schuerze=[(m + u, zd - x) for u, x in d['schuerze']],
        holzleiste=(m + d['stab'][0], m + d['stab'][1], zd - d['stab'][2], zd - d['stab'][2]), leistenstoff=d.get('leistenstoff', LINIE), oberleiste=d.get('oberleiste'), schuerzensand=d.get('schuerzensand', 0), bogenrand=d.get('bogenrand', WEISS),
        abweisrahmen=dict(dict(t=m, stiel=1.85, vorn=2.35, hinten=2.7, stoff=LINIE, stiele=LINIE), **d.get('abweisrahmen', {})), radachse=(ax, az), radius=r, radbreite=d.get('radbreite', K - hb - .35), schaufeln=d.get('schaufeln', 10), stuetzfarbe=d.get('stuetzfarbe', DECK), relingfarbe=d.get('stuetzfarbe', DECK), reling='scher',
        schornstein=dict(t=sch[0], r=sch[1], fuss=sch[2], gelenk=sch[3], kopf=sch[6], neigung=sch[7], konus=1.0, stoesse=(), fussfarbe=WEISS, fussvar=SAND, baender=baender(sch[3], sch[4], sch[5], sch[6], *d.get('rohrfarbe', ())), luefter=d.get('luefter', [])))
    if d.get('oberdeck'): w['oberdeck'] = d['oberdeck']
    for x in ('steuerhaus', 'bruecke', 'masten', 'vorschiff', 'achterschiff', 'bestuhlung', 'unterdeck', 'salon_vorn', 'salon_achtern'):
        if x in d: w[x] = d[x]
    w['bau'] = [x for x in ('salon_vorn', 'salon_achtern', 'unterdeck', 'oberdeck', 'bruecke', 'steuerhaus', 'schornstein', 'mast', 'vorschiff', 'achterschiff', 'bestuhlung') if x == 'mast' or x in w]
    return w


def meta(s, d):
    w = s.w; h = w['schornstein']; o = w.get('oberdeck'); s.fest_meta = dict(name=d['name'], laenge=s.L, breite=2 * w['K'], rumpfbreite=w['B'], tiefgang=d['T'], hub=d.get('hub', 0.0), rad=[w['radachse'][0], w['Bh'] + .17 + w['radbreite'] / 2, w['radachse'][1]], radius=w['radius'],
        salonlicht=[[t, float(s.zs(t)) + 1.7] for t in d.get('licht', (12, d['kv'] - 3, d['ka'] + 6, d['ka'] + 14))], oberdeck=[o['von'], o['bis'], o['z'], o['breite']] if o else None, topplicht=[[m['t'], 0, m['kopf'] - .7] for m in w['masten'][:1]], hoehe=h['kopf'], hoehe_geklappt=d.get('geklappt', max(h['gelenk'] + 1.0, w['steuerhaus']['dach'] + .2)))
