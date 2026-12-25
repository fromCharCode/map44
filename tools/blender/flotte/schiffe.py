"""Kennwerte der einzelnen Schiffe. Längen in Metern ab Vorsteven, Höhen über dem Wasserspiegel bei üblicher Beladung.
Herkunft der Werte: docs/weisse-flotte.md (Hauptmaße aus Veröffentlichungen, übrige Lage der Bauteile aus Fotovermessung)."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
from aufbau import Schiff
from dampfer import kurve
import wappen as W


def heck(L, l, b, n=7):
    """Stützpunkte eines rund auslaufenden Decksrands"""
    a = np.linspace(0, np.pi / 2, n); return [(L - l + l * np.sin(x), max(b * np.cos(x), .0)) for x in a]


def rund(tc, r, n=6, y1=None):
    """Halbes Vieleck als Salonstirn: n Felder über den Halbkreis, Rückgabe der Steuerbordhälfte von der Mitte nach achtern"""
    w = np.pi / n; ra = r / np.cos(w / 2); return [(tc - ra * np.cos(k * w), ra * np.sin(k * w)) for k in range(n // 2 + 1)]


SCHORNSTEIN_2026 = [(0, .42, WEISS, 0), (.42, .435, SCHWARZ, 0), (.435, .455, BLAU, 0), (.455, .47, WEISS, 0), (.47, .66, WASSERPASS, 0), (.66, .675, WEISS, 0), (.675, .69, WASSERPASS, .6), (.69, .70, WEISS, 0), (.70, .712, SCHWARZ, 0), (.712, .775, WEISS, 0), (.775, 1.0, SCHWARZ, 0)]


def raute(s, q, ra, H):
    """Weiße Raute mit schwarzem Anker auf dem grünen Feld, beidseits"""
    if s.lod > 1: return
    zc, h, b = H * .565, H * .088, H * .088
    def auf(P, F, m, d):
        for sg in (1, -1):
            r = ra(.56) + d; w = P[:, 0] / r; q.dazu(np.stack([-r * np.sin(w) * sg, r * np.cos(w) * sg, zc + P[:, 1]], 1), F, m, UV=P)
    n = 8; x = np.linspace(-1, 1, 2 * n + 1); P = np.concatenate([np.stack([x * b, (1 - abs(x)) * h], 1), np.stack([x * b, -(1 - abs(x)) * h], 1)]); k = len(x)
    F = [f for i in range(k - 1) for f in ((i + k, i + 1 + k, i + 1), (i + k, i + 1, i))]; auf(P, A(F), WEISS, .006)
    def band(p, br):
        p = A(p, float); d = norm(np.gradient(p, axis=0)); m = np.stack([-d[:, 1], d[:, 0]], 1) * br / 2; auf(np.stack([p - m, p + m], 1).reshape(-1, 2), gitterflaechen(len(p), 2), SCHRIFT, .011)
    u = h; band([(0, -u * .55), (0, u * .4)], u * .1); band([(-u * .24, u * .22), (u * .24, u * .22)], u * .08); a = np.radians(np.linspace(200, 340, 13)); band(np.stack([u * .42 * np.cos(a), -u * .12 + u * .44 * np.sin(a)], 1), u * .1); a = np.linspace(0, 2 * np.pi, 13); band(np.stack([u * .09 * np.cos(a), u * .5 + u * .09 * np.sin(a)], 1), u * .05)
    for sg in (-1, 1): P = A([(sg * u * .53, u * -.14), (sg * u * .30, -u * .22), (sg * u * .48, -u * .40)]); auf(P, A([[0, 1, 2]] if sg > 0 else [[0, 2, 1]]), SCHRIFT, .011)


def fensterchen(s, t, y, z, b, h, teilung=(2, 3)):
    """Sprossenscheibe auf einer nach vorn weisenden Holzwand, beide Bordseiten"""
    for sg in (1, -1):
        s.g.dazu([(t - .012, sg * y - b / 2, z - h / 2), (t - .012, sg * y + b / 2, z - h / 2), (t - .012, sg * y + b / 2, z + h / 2), (t - .012, sg * y - b / 2, z + h / 2)], [[0, 2, 1], [0, 3, 2]], 0, UV=[(0, 0), (1, 0), (1, 1), (0, 1)])
        for i in range(teilung[0] + 1): s.k.kasten((t - .02, sg * y - b / 2 + b * i / teilung[0], z), (.03, .028, h), KISTE, .003)
        for i in range(teilung[1] + 1): s.k.kasten((t - .02, sg * y, z - h / 2 + h * i / teilung[1]), (.03, b, .028), KISTE, .003)


def dresden(lod=0):
    L = 68.7; zs = [(0, 2.06), (2.5, 2.0), (6, 1.88), (10.7, 1.73), (15.8, 1.63), (20.6, 1.56), (25.5, 1.49), (33, 1.47), (44, 1.50), (50, 1.55), (55.7, 1.60), (60.4, 1.68), (65, 1.77), (68.7, 1.86)]
    f = kurve(zs); vorn = [(8.32 + 1.825 * i, 1.02, .66, 1.0 + .06 * max(0, 1 - i / 4), 'korb') for i in range(9)]; achtern = [(42.29 + 1.76 * i, 1.02, .66, .88, 'korb') for i in range(10)]
    w = dict(name='Dresden', ringfarbe=WAPPENROT, windenhaube=LINIE, achterkante=62.4, L=L, B=6.9, Bh=3.45, K=6.45, T=.8, tunnel=(28.6, 41.3), band=1.2, heckrund=3.2,
        deck=[(0, .06), (1, .52), (2.3, 1.08), (4.13, 1.82), (6.25, 2.43), (8.3, 2.80), (10.1, 3.04), (12, 3.23), (15, 3.40), (18, 3.45), (52, 3.45), (56, 3.42), (60, 3.27), (63, 2.95)] + heck(L, 3.2, 2.52),
        wl=[(0, .05), (2, .60), (4.13, 1.25), (6.25, 1.8), (8.3, 2.3), (10.1, 2.65), (12, 2.95), (15, 3.25), (18, 3.41), (22, 3.44), (48, 3.44), (54, 3.32), (58, 3.0), (62, 2.35), (65, 1.55), (67, .9), (L, .3)],
        sprung=zs, kiel=[(0, -.72), (2, -.8), (59, -.8), (62, -.6), (64.5, -.25), (66.3, .2), (67.8, .8), (L, 1.45)], voelligkeit=[(0, 2.6), (5, 3), (12, 5), (18, 9), (50, 9), (58, 5), (63, 3), (L, 2.2)],
        rumpffenster=vorn + achtern + [(4.22, .36, .36, 1.22, 'kreis'), (6.32, .36, .36, 1.16, 'kreis'), (60.0, .3, .3, 1.02, 'kreis'), (61.6, .3, .3, 1.05, 'kreis'), (62.75, .3, .3, 1.07, 'kreis')], nische=(.84, .92, 0, 0), messing=False,
        steven=2.5, wuelste=[(.25, 7.2, -.42), (.25, 7.3, -.80), (56, 65.0, -.36)], planken=(7.6, 62.3), zd=1.49, zb=3.30,
        kasten=[(26.0, 3.46), (26.25, 4.0), (26.7, 4.75), (27.25, 5.4), (27.95, 5.98), (28.7, 6.32), (29.6, 6.45), (37.7, 6.45), (38.6, 5.80), (39.6, 4.78), (40.4, 3.46)], kasten_vorn=7, kasten_ende=8, coaming=3.4,
        ausleger=[(37.78, 6.5), (39.2, 6.44), (39.75, 6.2), (40.3, 5.5), (41.0, 4.4), (42.3, 3.46)], auslegertief=.3, verkleidung=(24.3, 28.9),
        bullaugen=[(.42, 2.92, .27, 0), (.70, 2.92, .29, 0), (29.02, 2.92, .36, 1), (29.90, 2.92, .29, 1), (30.80, 2.92, .36, 1), (35.67, 2.92, .36, 1), (37.03, 2.92, .27, 0), (-2.75, 2.92, .36, 1), (-1.15, 2.92, .29, 1)],
        schuerze=[(26, 1.2), (28.6, 1.18), (29.4, 1.12), (30.4, .96), (31.4, .77), (32.3, .55), (33.1, .47), (34.0, .55), (35.1, .83), (36.4, 1.05), (37.75, 1.2)], holzleiste=(30.55, 35.8, 1.13, 1.13), abweiser=(28.2, 36.3, 5.35, 5.7, .15),
        radachse=(33.1, 1.12), radius=1.6, radbreite=2.4, schaufeln=9,
        salon_vorn=dict(pfad=rund(10.8, 1.47) + [(11.15, 1.56), (13.0, 1.93), (15.5, 2.15), (17.6, 2.3), (25.7, 2.3)], traufe=3.95, facetten=[(0, .57, 1.0, 3.24, 'rund'), (1, .57, 1.0, 3.24, 'rund'), (2, .57, 1.0, 3.24, 'rund')],
            fenster=[(12.05, 1.12, .92, 3.22, 'korb'), (13.72, 1.12, .92, 3.21, 'korb'), (15.5, 1.12, .92, 3.19, 'korb'), (17.28, 1.12, .92, 3.17, 'korb'), (19.08, 1.12, .92, 3.15, 'korb')], tueren=[(20.9, .95, 2.05, MAHAGONI), (23.4, .95, 2.05, MAHAGONI)], innen=(9.9, 25.4), bruestung=1.05, stirntafel=(.62, 1.0),
            dach=(np.r_[8.75, 8.8, 9.2, 9.7, 10.2, 10.75, np.linspace(11.4, 25.9, 22)], kurve([(8.75, 1.35), (8.8, 1.5), (9.7, 2.45), (10.75, 3.33), (11.4, 3.36), (12.4, 3.38), (14, 3.4), (26, 3.42)]), 3.95, .27)),
        salon_achtern=dict(pfad=[(41.7, 0), (41.7, 2.3), (55.3, 2.3), (55.3, 0)], traufe=3.55, fenster=[(42.55 + 1.785 * i, 1.24, .88, 3.0, 'korb') for i in range(7)], innen=(42.0, 55.0), bruestung=1.0, tueren=[(54.75, .8, 1.95, MAHAGONI)]),
        unterdeck=[(7.6, 23.9), (41.6, 59.2)],
        oberdeck=dict(z=3.65, von=28.2, bis=52.3, breite=3.46, kasten_bis=40.4, schlitze=[30.2 + .95 * i for i in range(10)], stuetzen=[28.84, 30.73, 32.58, 34.49, 36.38, 38.24, 40.09, 41.99, 43.84, 45.68, 47.53, 49.32, 51.16, 52.15],
            zelt=dict(von=28.3, bis=52.35, traufe=5.68, first=6.10, vorn=2.5), treppenluke=.0, ringe=[(29.4, 1), (51.9, -1)]),
        bruecke=dict(z=3.65, rand=[(23.2, .4), (23.35, 1.7), (24.2, 2.85), (25.6, 3.9), (26.9, 5.1), (27.7, 5.75), (28.25, 5.9)]),
        steuerhaus=dict(z=3.68, dach=5.78, pfad=[(25.35, 0), (25.35, .95), (25.75, 1.4), (27.62, 1.4), (27.62, 0)], bruestung=1.12, fenster=dict(f=[(0, .75, .72, 5.27, 'eck'), (1, .42, .72, 5.27, 'eck'), (3, .8, .72, 5.27, 'eck')], t=[(26.2, .62, .72, 5.27, 'eck'), (27.05, .72, .72, 5.27, 'eck')])),
        schornstein=dict(t=30.15, r=.665, fuss=3.66, gelenk=6.18, kopf=10.86, neigung=.36, konus=1.03, baender=SCHORNSTEIN_2026, emblem=raute, luefter=[(29.75, 1.12, 5.95, .75, .17), (29.75, -1.12, 5.95, .75, .17)]),
        masten=[dict(t=20.35, fuss=4.2, kopf=9.35, r=.1, neigung=.3, mat=SCHWARZ, lichter=(7.2, 8.6), stage=[(12.5, 0, 4.25), (23.6, 2.1, 4.65), (23.6, -2.1, 4.65)]), dict(t=5.85, fuss=1.98, kopf=6.2, r=.075, neigung=.35, mat=SCHWARZ, unten=(3.7, WEISS), saling=5.2, lichter=(4.75,), stage=[(9.6, 1.6, 3.98), (9.6, -1.6, 3.98)])],
        vorschiff=dict(schanzkleid=(2.38, 2.5), name=('DRESDEN', 1.22, .17, 2.17), poller=[(3.15, 1.25), (5.2, 1.75)], winde=6.15, windenbreit=2.1, ankerketten=True, glocke=(5.72, 2.95), ring=(6.02, 0, 3.05), stock=(.75, 2.3), anker=[(.92, .68, 1.4)], klampen=[(2.7, 1.0), (4.2, 1.6), (7.2, 2.4)], luken=[(4.3, -.5, .7, .6)]),
        achterschiff=dict(poller=[(63.4, 2.25)], winde=65.2, stock=(67.55, 2.9, 7), ringe=[(68.45, .0, 2.45), (66.6, 2.35, 2.35)], ringdreh=0, anker=[(66.0, .70, 1.2)], scheinwerfer=(66.6, 1.2), name=[('DRESDEN', .17, 1.42), ('D', .17, 1.12)], ruder=66.3),
        beiboot=dict(t=45.9, y=4.35, z=1.0, l=5.6, b=1.7, ab=3.9, fuss=3.38, h=1.95, name='DRESDEN'),
        bestuhlung=[dict(von=32.4, bis=51.5, y=[2.15], breite=2.0, z=3.67, luecken=[(40.6, 44)]), dict(von=11.9, bis=25.5, y=[lambda t: float(kurve([(11, 2.35), (14, 2.7), (18, 2.86), (26, 2.88)])(t))], breite=.85, z=lambda t: float(f(t)) + .06, platte=TUCH, luecken=[(20.2, 21.6), (22.7, 24.1)]),
            dict(von=42.8, bis=55, y=[2.88], breite=.85, z=lambda t: float(f(t)) + .06, platte=TUCH), dict(von=56.6, bis=61.6, y=[2.3, .8], breite=1.25, z=lambda t: float(f(t)) + .08)],
        bau=['salon_vorn', 'salon_achtern', 'unterdeck', 'oberdeck', 'bruecke', 'steuerhaus', 'schornstein', 'mast', 'vorschiff', 'achterschiff', 'beiboot', 'bestuhlung'])
    s = Schiff(w, lod); s.bauen(); return grosse_anbauten(s, 'DRESDEN', W.dresden_schild, W.dresden_figur, 33.1, 25.35, 0, 0, 0, 0, (10.75, 13.84, 16.93, 19.96, 22.95), (42.1, 45.48, 49.2, 52.2), (55.0, 57.73, 60.4, 62.1), dict(hoehe=10.9, hoehe_geklappt=7.3, oberdeck=[28.5, 52, 3.65, 3.2], salonlicht=[[16, 3.2], [22, 3.2], [45, 3.0], [51, 3.0], [58, 3.2]], topplicht=[[20.6, 0, 8.6]]))


def grosse_anbauten(s, name, schild, figur, tb, tst, dv, dm, dh, dz, sv, sm, sh, me):
    """Gemeinsames der Schwestern Dresden und Leipzig: Bogenfeld mit Wappen, Relings, Achterdach, Windschutz. dv, dm, dh = Versatz
    der Bauteile vor, neben und hinter dem Radkasten gegenüber der Dresden, dz = Höhenversatz der Aufbauten"""
    lod, w, L = s.lod, s.w, s.L; zd = w['zd'] + .04; K = w['K']; w['bogenversatz'] = tb - w['radachse'][0]; s.bogenfeld(name, 1.80, zd, hoehe=.45, winkel=152, flach=.86, nr=5 if name == 'DRESDEN' else 0)
    if lod < 2: W.auftragen(s, W.akanthus() + W.setzen(W.kartusche(figur()), lage=10), tb, zd + .49, K + .019, .65, stufe=.0022); W.quer(s, schild(), tst, 0, w['steuerhaus']['z'] + .74, .42)
    k = s.k; f = s.zs; zf = lambda t: float(f(t)); q = Netz(lod); b0 = w['ausleger'][-1][0]; ka = w['kasten'][-1][0]; kv = w['kasten'][0][0]; ht = w['achterkante']; hz = L - 5.3
    # Hauptdeck: Geländer vor und hinter dem Radkasten, Ausleger, Heck
    U = np.linspace(6.9, kv - .1, 40 if lod < 2 else 9); s.gelaender(np.stack([U, s.bd(U) - .10, s.zs(U)], 1), 1.0, 1.42); a = A([6.9, float(s.bd(6.9)) - .1, zf(6.9)]); s.gelaender([a, a * [1, .45, 1]], 1.0, 1.0)
    s.gelaender(np.c_[A(w['ausleger'], float)[:4] + [.12, -.10], np.full(4, zd - .02)], 1.0, 1.1); U = np.linspace(b0 - .1, ht, 40 if lod < 2 else 9); s.gelaender(np.stack([U, s.bd(U) - .10, s.zs(U)], 1), 1.0, 1.42)
    e = np.linspace(0, np.pi / 2, 12 if lod < 2 else 5); U = np.r_[np.linspace(hz, L - 3.2, 5), L - 3.2 + 3.1 * np.sin(e)[1:]]; Y = np.r_[s.bd(np.linspace(hz, L - 3.2, 5)) - .1, 2.42 * np.cos(e)[1:]]; s.gelaender(np.stack([U, Y, s.zs(U)], 1), 1.0, 1.25)
    # Stützen unter Vor- und Achterdach
    s.stuetzen([(t, float(s.bd(t)) - .13, zf(t), w['salon_vorn']['traufe'] - .07) for t in sv], .032); s.stuetzen([(t, float(s.bd(t)) - .13, zf(t), z) for t, z in [(t, w['oberdeck']['z'] - .2) for t in sm] + [(t, 3.62 + dz) for t in sh]], .032)
    # Achterdach mit Niedergangskasten vom Oberdeck, Windschutz mit Holztür
    s.dach(np.r_[np.linspace(52.32, 61.7, 16), 62.0, 62.2, 62.35] + dh, lambda t, c=kurve([(52, 3.44), (57, 3.40), (61.7, 3.2), (62.0, 3.1), (62.2, 2.9), (62.35, 2.6)]): c(A(t) - dh), 3.70 + dz, .16)
    if lod < 3: k.kasten((54.3 + dh, 0, 4.18 + dz), (3.3, 2.3, .62), WEISS, .03); k.kasten((54.3 + dh, 0, 4.52 + dz), (3.4, 2.4, .06), WEISS, .02)
    if lod < 2:
        k.kopie(T.treppe(lod, (56.9 + dh, .0, zf(56.9 + dh) + .05), (54.2 + dh, .0, 3.67 + dz), 1.1)); k.rohr(A([(58.6, 1.3, 3.85), (58.6, 1.3, 4.15), (58.75, 1.3, 4.4), (59.1, 1.3, 4.55)]) + [dh, 0, dz], .13, STAHL, 14)
        tw = 62.15 + dh; q.kasten((tw, 2.5, 2.65 + dz * .7), (.04, 1.1, 1.95), PLANE, .01); k.beidseits(q); zz = zf(tw) + .07
        for y in (-.42, .42):                                     # zweiflügelige Tür, Kiefer hell lackiert, sechs Scheiben
            for a, b, c, d in ((-.38, 0, .09, 1.95), (.38, 0, .09, 1.95)): k.kasten((tw, y + a, zz + .98), (.05, c, d), KISTE)
            k.kasten((tw, y, zz + .4), (.045, .7, .8), KISTE); k.kasten((tw, y, zz + 1.9), (.05, .7, .12), KISTE)
            for g in (1.12, 1.48): k.kasten((tw, y, zz + g), (.04, .7, .03), KISTE, .003)
            k.kasten((tw, y, zz + 1.33), (.04, .03, 1.05), KISTE, .003)
            s.g.dazu([(tw, y - .35, zz + .8), (tw, y + .35, zz + .8), (tw, y + .35, zz + 1.85), (tw, y - .35, zz + 1.85)], [[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]], 0, UV=[(0, 0), (1, 0), (1, 1), (0, 1)])
    q = Netz(lod); q.kasten((kv, 2.9, zf(kv) + 1.15), (.06, 1.15, 2.2), KISTE, .01)
    if lod < 2:
        for y in (2.62, 3.12): fensterchen(s, kv - .04, y, zf(kv) + 1.45, .40, .95)
        zk = w['zb'] - 3.3; q.kasten((kv + 1.3, 4.95, 4.2 + dz), (.45, .62, 1.05), KISTE, .03); q.kasten((kv + 1.3, 4.95, 4.75 + dz), (.5, .68, .06), KISTE, .02); q.kasten((kv + 1.065, 4.95, 4.3 + dz), (.01, .3, .4), WAPPENROT, .002)
    k.beidseits(q)
    # Maschinenschacht zwischen Radkasten und Salon, dunkelrot; Rettungsmittelkasten auf dem Radkasten
    q = Netz(lod); a, b = ka - 2.8, w['salon_achtern']['pfad'][0][0]; q.kasten(((a + b) / 2, 1.75, zf(a) + 1.03), (b - a, .06, 2.0), RADROT, .01); zk = w['zb']
    if lod < 3: q.kopie(T.kiste(lod, 2.25, .95, .72), (kv + 4.2, 4.85, zk + .02)); q.kopie(T.rettungsbrett(lod), (kv + 7.0, 4.35, zk + .02)); q.kopie(T.poller(lod), (kv + 3.3, K - .4, zk + .01)); q.kopie(T.poller(lod), (w['kasten'][w['kasten_ende'] - 1][0] - .8, K - .4, zk + .01))
    k.beidseits(q)
    if lod < 2:                                                   # Ausschank auf dem Oberdeck
        t = 42.3 + dm; k.kasten((t, 0, 4.7 + dz), (1.9, 2.3, 2.0), CREME, .02, var=1.0); k.kasten((t, 0, 4.72 + dz), (2.1, 2.5, .05), MAHAGONI)
    s.fest_meta = dict(name=w['name'], laenge=L, breite=2 * K, rumpfbreite=w['B'], tiefgang=.8, rad=[w['radachse'][0], w['Bh'] + .17, w['radachse'][1]], radius=w['radius'], **me)
    return s


def leipzig(lod=0):
    """Schwester der Dresden, 1,4 m länger, Radkasten und Schornstein weiter achtern, Aufbauten höher"""
    L = 70.1; zs = [(0, 2.2), (2.5, 2.11), (6, 1.97), (11.4, 1.80), (17, 1.70), (25, 1.63), (34, 1.60), (45, 1.61), (55, 1.64), (62, 1.72), (66, 1.82), (L, 1.94)]; f = kurve(zs); v, a = 1.66, 1.1
    vorn = [(t, 1.02, .66, float(f(t)) - .62, 'korb') for t in (11.36, 13.36, 15.36, 17.34, 19.26, 21.17, 23.07, 24.93)]; achtern = [(45.41 + 1.707 * i, 1.02, .66, float(f(45.4 + 1.7 * i)) - .62, 'korb') for i in range(11)]
    w = dict(name='Leipzig', ringfarbe=WAPPENROT, abweiserfarbe=WEISS, kantenfarbe=WEISS, L=L, B=6.95, Bh=3.475, K=6.45, T=.8, tunnel=(31.5, 43.0), band=1.2, heckrund=3.2, achterkante=64.6,
        deck=[(0, .06), (1, .52), (2.3, 1.08), (4.13, 1.82), (6.25, 2.43), (8.3, 2.80), (10.1, 3.04), (12, 3.23), (15, 3.41), (18, 3.475), (53.4, 3.475), (57.4, 3.44), (61.4, 3.28), (64.4, 2.96)] + heck(L, 3.2, 2.52),
        wl=[(0, .05), (2, .60), (4.13, 1.25), (6.25, 1.8), (8.3, 2.3), (10.1, 2.65), (12, 2.95), (15, 3.26), (18, 3.43), (22, 3.46), (49.4, 3.46), (55.4, 3.34), (59.4, 3.0), (63.4, 2.35), (66.4, 1.55), (68.4, .9), (L, .3)],
        sprung=zs, kiel=[(0, -.72), (2, -.8), (60.4, -.8), (63.4, -.6), (65.9, -.25), (67.7, .2), (69.2, .85), (L, 1.5)], voelligkeit=[(0, 2.6), (5, 3), (12, 5), (18, 9), (51.4, 9), (59.4, 5), (64.4, 3), (L, 2.2)],
        rumpffenster=vorn + achtern + [(t, .34, .34, float(f(t)) - .60, 'kreis') for t in (4.22, 5.42, 7.40, 9.59, 64.87, 66.0)], nische=(.84, .92, 0, 0), messing=False, steven=2.6, wuelste=[(.25, 7.2, -.42), (.25, 7.3, -.80), (57.4, 66.4, -.36)], planken=(8.6, 64.4), zd=1.62, zb=3.62,
        kasten=[(26.0 + v, 3.48), (26.25 + v, 4.0), (26.7 + v, 4.75), (27.25 + v, 5.4), (27.95 + v, 5.98), (28.7 + v, 6.32), (29.6 + v, 6.45), (37.7 + a, 6.45), (38.6 + a, 5.80), (39.6 + a, 4.78), (40.4 + a, 3.48)], kasten_vorn=7, kasten_ende=8, coaming=3.42,
        ausleger=[(37.78 + a, 6.5), (39.2 + a, 6.44), (39.9 + a, 6.2), (41.0 + a, 5.4), (42.0 + a, 4.4), (43.6, 3.49)], auslegertief=.3, verkleidung=(26, 30.5),
        bullaugen=[(.42, 3.2, .27, 0), (.70, 3.2, .29, 0), (31.53, 3.2, .36, 1), (32.50, 3.2, .29, 1), (33.52, 3.2, .36, 1), (38.6, 3.2, .27, 0), (-3.2, 3.2, .36, 1), (-1.3, 3.2, .29, 1)],
        schuerze=[(27.6, 1.33), (30.6, 1.31), (32.0, 1.25), (33.2, 1.09), (34.3, .84), (35.2, .60), (36.0, .52), (36.9, .60), (37.7, .88), (38.4, 1.12), (38.9, 1.32)], holzleiste=(33.6, 38.6, 1.26, 1.26), abweiser=(30.8, 38.6, 5.35, 5.7, .15),
        radachse=(36.0, 1.14), radius=1.6, radbreite=2.4, schaufeln=9,
        salon_vorn=dict(pfad=rund(11.0, 1.47) + [(11.35, 1.56), (13.2, 1.93), (15.7, 2.15), (17.8, 2.3), (27.4, 2.3)], traufe=4.24, facetten=[(i, .57, 1.0, 3.50, 'rund') for i in range(3)],
            fenster=[(13.0, .96, .98, 3.50, 'korb')] + [(t, 1.55, .98, 3.48, 'korb') for t in (14.65, 16.55, 18.47, 20.35)] + [(26.45, .62, .98, 3.45, 'korb')], tueren=[(22.4, 1.0, 2.05, MAHAGONI), (24.4, .95, 2.05, MAHAGONI)], innen=(10.1, 27.1), bruestung=1.05,
            dach=(np.r_[8.95, 9.0, 9.4, 9.9, 10.4, 10.95, np.linspace(11.6, 27.6, 22)], kurve([(8.95, 1.35), (9.0, 1.5), (9.9, 2.45), (10.95, 3.33), (11.6, 3.36), (12.6, 3.38), (14.2, 3.42), (28, 3.44)]), 4.24, .27)),
        salon_achtern=dict(pfad=[(43.2, 0), (43.2, 2.3), (55.7, 2.3), (55.7, 0)], traufe=3.84, fenster=[(t, 1.37, .92, 3.18, 'korb') for t in (44.8, 46.6, 48.3, 50.07, 51.8, 53.5)], innen=(43.5, 55.4), bruestung=1.0, tueren=[(55.0, .8, 1.95, MAHAGONI)]), unterdeck=[(10.4, 26.0), (44.6, 63.2)],
        oberdeck=dict(z=3.95, von=29.9, bis=55.5, breite=3.48, kasten_bis=41.5, schlitze=[32 + .95 * i for i in range(10)], stuetzen=[30.96, 32.83, 34.78, 36.69, 38.62, 40.49, 42.39, 44.28, 46.16, 48.04, 49.91, 51.77, 53.62, 55.35], zelt=dict(von=29.6, bis=55.7, traufe=6.0, first=6.44, vorn=2.5), ringe=[(31.0, 1), (55.1, -1)]),
        bruecke=dict(z=3.95, rand=[(24.86, .4), (25.0, 1.7), (25.86, 2.85), (27.26, 3.9), (28.56, 5.1), (29.36, 5.75), (29.9, 5.9)]),
        steuerhaus=dict(z=3.98, dach=6.38, pfad=[(25.6, 0), (25.6, .95), (26.0, 1.4), (28.95, 1.4), (28.95, 0)], bruestung=1.24, fenster=dict(f=[(0, .75, .80, 5.78, 'eck'), (1, .42, .80, 5.78, 'eck'), (3, .8, .80, 5.78, 'eck')], t=[(26.55, .72, .80, 5.78, 'eck'), (27.5, .78, .80, 5.78, 'eck'), (28.42, .72, .80, 5.78, 'eck')])),
        schornstein=dict(t=31.2, r=.68, fuss=3.96, gelenk=6.55, kopf=11.33, neigung=.37, konus=1.03, baender=SCHORNSTEIN_2026, emblem=raute, luefter=[(30.75, 1.15, 6.3, .75, .17), (30.75, -1.15, 6.3, .75, .17)]),
        masten=[dict(t=20.59, fuss=4.5, kopf=9.4, r=.1, neigung=.41, mat=WEISS, lichter=(7.3, 8.7), stage=[(12.7, 0, 4.55), (25.0, 2.1, 4.95), (25.0, -2.1, 4.95)]), dict(t=6.15, fuss=2.0, kopf=6.55, r=.075, neigung=.34, mat=WEISS, saling=5.9, lichter=(4.8, 6.0), stage=[(9.8, 1.6, 4.28), (9.8, -1.6, 4.28)])],
        vorschiff=dict(schanzkleid=(2.45, 2.62), name=('LEIPZIG', 1.25, .17, 2.29), poller=[(3.15, 1.25), (5.2, 1.75)], winde=6.7, windenbreit=2.1, glocke=(6.0, 3.1), ring=(6.35, 0, 3.2), stock=(.75, 2.3), anker=[(.92, .74, 1.4)], klampen=[(2.7, 1.0), (4.2, 1.6), (7.6, 2.4)], luken=[(4.3, -.5, .7, .6)]),
        achterschiff=dict(poller=[(65.4, 2.2)], winde=66.7, stock=(69.0, 2.9, 7), ringe=[(69.85, .0, 2.5), (68.0, 2.35, 2.45)], ringdreh=0, anker=[(67.4, .75, 1.2)], scheinwerfer=(68.0, 1.2), name=[('LEIPZIG', .17, 1.50), ('D', .17, 1.20)], ruder=67.7),
        beiboot=dict(t=46.4, y=4.38, z=1.1, l=4.9, b=1.65, ab=3.76, fuss=3.40, h=2.0, name='LEIPZIG'),
        bestuhlung=[dict(von=34.0, bis=54.6, y=[2.15], breite=2.0, z=3.97, luecken=[(42.4, 45.6)]), dict(von=12.1, bis=27.2, y=[lambda t: float(kurve([(11, 2.35), (14, 2.7), (18, 2.88), (28, 2.90)])(t))], breite=.85, z=lambda t: float(f(t)) + .06, platte=TUCH, luecken=[(21.6, 23.2), (23.8, 25.1)]),
            dict(von=44.6, bis=55.2, y=[2.9], breite=.85, z=lambda t: float(f(t)) + .06, platte=TUCH), dict(von=58.0, bis=64.2, y=[2.3, .8], breite=1.25, z=lambda t: float(f(t)) + .08)],
        bau=['salon_vorn', 'salon_achtern', 'unterdeck', 'oberdeck', 'bruecke', 'steuerhaus', 'schornstein', 'mast', 'vorschiff', 'achterschiff', 'beiboot', 'bestuhlung'])
    s = Schiff(w, lod); s.bauen(); return grosse_anbauten(s, 'LEIPZIG', W.leipzig_schild, W.leipzig_figur, 36.0, 25.6, v, 1.9, 3.05, .27, (10.95, 12.41, 15.59, 18.63, 21.71, 24.68), (44.2, 47.2, 50.9, 54.6), (57.0, 59.8, 62.6, 65.0), dict(hoehe=11.4, hoehe_geklappt=7.7, oberdeck=[30.2, 55.2, 3.95, 3.2], salonlicht=[[16, 3.4], [23, 3.4], [46, 3.2], [53, 3.2], [60, 3.4]], topplicht=[[20.95, 0, 8.7]]))


import flotte_alt as F
import salonschiff as M
ALLE = dict(dresden=dresden, leipzig=leipzig, wehlen=F.wehlen, diesbar=F.diesbar, meissen=F.meissen, pillnitz=F.pillnitz, krippen=F.krippen, rathen=F.rathen, pirna=F.pirna, august=M.august, cosel=M.cosel)
