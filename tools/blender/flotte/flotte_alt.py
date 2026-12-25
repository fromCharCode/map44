"""Maße der sieben älteren Raddampfer. Lage der Bauteile aus Fotovermessung (Ausgleichung je zweier oder dreier Aufnahmen), Hauptmaße aus
Veröffentlichungen. t = Meter ab Vorsteven, z = Meter über Wasser. Unsichere Annahmen stehen in docs/weisse-flotte.md."""
import numpy as np
from netz import *
from stoffe import *
import teile as T
import wappen as W
from alt import Alt, kennwerte, meta, SAND
from dampfer import kurve


def paare(*p): return [x for q in p for x in q]
def reihe(a, d, n): return [round(a + d * i, 3) for i in range(n)]


def steuerhaus(tv, th, z, sill, dach, hb=1.25, unten=WEISS, wappen=None, tuer=True):
    h = dach - sill - .22; zc = (sill + dach) / 2 + .0; l = th - tv - .35; f = [(tv + .35 + l * .27, l * .42, h, zc, 'eck'), (tv + .35 + l * .75, l * .40, h, zc, 'eck')]
    return dict(z=z, dach=dach, pfad=[(tv, 0), (tv, hb * .70), (tv + .35, hb), (th, hb), (th, 0)], bruestung=sill - z, unten=unten, fenster=dict(f=[(0, hb * .56, h, zc, 'eck'), (1, .34, h, zc, 'eck'), (3, hb * .6, h, zc, 'eck')], t=f), wappen=(lambda s: W.quer(s, wappen(), tv, 0, z + (sill - z) * .52, .40)) if wappen else None)


def masten(m, b, mat=MAHAGONI, stage=(), koker=None):
    """Haupt- und Bugmast: (t, Fuß, Kopf, Neigung), koker = (Höhe, Stoff, Zufallswert) des Fußkastens"""
    return [dict(koker=koker, t=m[0], fuss=m[1], kopf=m[2], neigung=m[3], r=.095, mat=mat, lichter=(m[2] - 1.5, m[2] - .5), stage=list(stage)), dict(t=b[0], fuss=b[1], kopf=b[2], neigung=b[3], r=.06, mat=b[4] if len(b) > 4 else WEISS, saling=b[2] - .8, lichter=(b[2] - .55,), stage=[], **(dict(unten=b[5]) if len(b) > 5 else {}))]


CREMEBOOT = (CREME, 1.0)      # cremefarbener Anstrich im Freien


def bank(von, bis, y, breite, zf, platte=TUCH, ab=1.75, luecken=()): return dict(von=von, bis=bis, y=y, breite=breite, z=lambda t: float(zf(t)) + .07, platte=platte, abstand=ab, luecken=list(luecken))


def bug(name, zs, laenge, zn=.18, winde=5.2, glocke=None, anker=None, h=.15, flagge='reederei'):
    z0 = zs[0][1]; return dict(ohne_ranken=True, schanzkleid=(laenge, z0 + .30) if name else None, name=(name, laenge * .52, h, z0 + .04) if name else None, poller=[(2.6, .85), (4.2, 1.35)], winde=winde, glocke=glocke, stock=(.62, 2.1), flagge=flagge, anker=anker if anker is not None else [(1.15, .80, .9)], klampen=[(2.2, .75), (6.0, 1.7)], luken=[(3.4, -.45, .6, .5)])


def fertigen(d, lod):
    w = kennwerte(d); s = Alt(w, lod); s.bauen(); m, r, h, name, sh, wi, art = d['bogen']
    if art == 'faecher': s.faecher(name, m, d['zd'] + .02, r, h, sh, wi, breit=d.get('strahlbreite', .62), nr=d.get('bogenschnitt', 5))
    else:
        w['bogenversatz'] = m - w['radachse'][0]; s.bogenfeld(name, r, d['zd'] + .02, hoehe=sh, winkel=wi, flach=h / r, nr=5, feld=d.get('bogenweiss', True))
        if lod < 2: art(s, m, d['zd'] + .02 + (h - sh) * .44, w['K'] + .02)
    s.ausbau(d); o = w.get('oberdeck')
    if o:
        zf = lambda t: float(s.zs(t)); s.stuetzen([(t, float(s.bd(t)) - .12, zf(t), o['z'] - .1) for t in d['unterstuetzen']], .028)
        if lod < 2: a = o['bis'] + d.get('treppe', 1.6); s.k.kopie(T.treppe(lod, (a, 0, zf(a) + .06), (o['bis'] - .1, 0, o['z'] + .02), .95)) if d.get('treppe', 1) else None
    if 'extra' in d: d['extra'](s, lod)
    meta(s, d); return s


def schutzwand(s, t, hb):
    """Windschutz am Achterdeck: Doppeltür aus heller Kiefer, seitlich weiße Plane"""
    z = float(s.zs(t)) + .06; s.querwand(t, .86, z, z + 2.05, [], [(-.42, .8, 1.95, KISTE), (.42, .8, 1.95, KISTE)], KISTE, KISTE, licht=False); s.querwand(t + .06, .86, z, z + 2.05, [], [(-.42, .8, 1.95, KISTE), (.42, .8, 1.95, KISTE)], KISTE, KISTE, vorn=False, licht=False)
    q = Netz(s.lod); q.kasten((t + .03, (hb + .86) / 2, z + 1.0), (.03, hb - .86, 2.0), PLANE, .005); s.k.beidseits(q)


def schacht(s, a, b, y=1.75, mat=RADROT, h=2.05):
    """Verkleidung des Maschinenschachts zwischen Radkasten und Salon"""
    z = float(s.zs((a + b) / 2)) + .06; q = Netz(s.lod); q.kasten(((a + b) / 2, y, z + h / 2), (b - a, .06, h), mat, .01)
    if s.lod < 2:
        for t in np.arange(a + .45, b - .3, .9): q.kasten((t, y + .035, z + h * .55), (.72, .02, h * .72), mat, .012, var=.7)
    s.k.beidseits(q); s.k.kasten((b, 0, z + h / 2), (.06, 2 * y, h), mat, .01)


# ---- Stadt Wehlen (1879) -------------------------------------------------------------------------------------------
def wehlen(lod=0):
    zs = [(0, 1.99), (2.4, 1.84), (5.8, 1.58), (8.5, 1.50), (14, 1.45), (24, 1.44), (33, 1.46), (41, 1.50), (47.7, 1.58), (52.7, 1.66), (56, 1.73), (59.21, 1.83)]; f = kurve(zs); y = lambda t: 1.5
    def zeichen(s, m, z, k): W.auftragen(s, W.wehlen_feld(), m, z - (1.72 - .38) * .44, k, 1.27, stufe=.0022)
    def extra(s, l):
        if l < 3:                                                 # Klappmast mit doppeltem Profil und Bock auf dem Vordeck
            z = float(f(19.4)) + .05; q = Netz(l); q.balken((19.45, .16, z), (19.85, .13, 5.6), .10, .07, WEISS); q.balken((17.9, .5, z), (19.55, .16, z + 1.7), .09, .07, WEISS); q.kasten((19.5, .30, z + .5), (.34, .14, .9), WASSERPASS, .02); s.k.beidseits(q)
        schacht(s, 34.0, 36.9, 1.35, WEISS)
    d = dict(name='Stadt Wehlen', L=59.21, B=5.24, K=5.20, T=.95, zd=1.42, zb=3.50, zo=3.66, kv=24.05, ka=33.93, sprung=zs, fenster=reihe(8.6, 2.045, 8) + reihe(37.45, 1.69, 10), fb=.70, fh=.50, ft=.63, laibung=(.07, .04, .03), hub=.18, stab=(-2.54, 2.78, .66), leistenhoehe=.22, abweisrahmen=dict(stiel=1.95, vorn=2.85, hinten=3.3),
        schuerze=[(-6, .18), (-3.96, .21), (-2.57, .66), (-1.6, .80), (0, .95), (1.18, .95), (2.15, .86), (2.7, .75), (3.54, .55), (4.3, .42)], bull=[3.95, 5.85, 54.4],
        stirn=[(24.05, 2.62), (24.07, 3.1), (24.18, 3.62), (24.36, 4.15), (24.66, 4.60), (25.2, 5.0), (25.8, 5.18), (26.3, 5.20)], kbull=[((3.45,), 2.90, .33, 0), ((4.45,), 2.90, .33, 0), (26.0, 2.90, .33, 0), (32.72, 2.88, .33, 0), (33.45, 2.88, .33, 0)], podest=36.9,
        bogen=(29.6, 2.2, 1.72, 'STADT WEHLEN', .38, 158, zeichen), kisten=((-2.45, 1.9, .70), (.8, 2.55, .70)), kistendeckel=DECK, brettlage=33.0, leistenstoff=MAHAGONI, schuerzensand=2, rad=(1.5, 29.6, .98), schaufeln=10, planken=(8.4, 54), reling=(8.8, 54.2),
        schornstein=(32.4, .50, 3.6, 6.45, 8.45, 9.55, 10.5, .42), rohrfarbe=((WEISS, SAND), (SCHWARZ, 0)), luefter=[(32.05, 1.0, 3.7, 4.2, .17), (32.05, -1.0, 3.7, 4.2, .17)],
        stirnfarbe=WEISS, stirnrahmen=WEISS, hecktuer=WEISS, daecher=[(18.2, 24.3, 3.62, .16, [18.75, 21.4, 23.7], 2.75), (41.3, 55.0, 3.55, .16, reihe(43.0, 1.9, 7), 2.7)], unterstuetzen=[36.0, 38.6, 41.0],
        salon_vorn=dict(pfad=[(20.5, 0), (20.5, 1.45), (24.1, 1.75)], traufe=3.60, rahmen=WEISS, sprossen=True, facetten=[(0, 1.0, 1.0, 2.9, 'eck')], fenster=[(21.3, .95, 1.0, 2.9, 'eck'), (22.4, .95, 1.0, 2.9, 'eck'), (23.45, .8, 1.0, 2.9, 'eck')], innen=(20.7, 24.0), bruestung=.85),
        oberdeck=dict(stuetzfarbe=WEISS, z=3.66, von=26.6, bis=41.3, breite=2.66, kasten_bis=33.9, stuetzen=reihe(27.0, 1.95, 8), zelt=dict(von=26.4, bis=41.75, traufe=5.70, first=6.02, vorn=1.5)), bruecke=dict(z=3.68, rand=[(24.1, .4), (24.15, 2.2), (24.5, 3.2), (25.2, 3.9), (26.7, 4.0)]),
        steuerhaus=steuerhaus(24.35, 26.4, 3.70, 4.80, 5.80, 1.15, wappen=W.wehlen_schild), masten=masten((19.75, 5.4, 8.9, .5), (8.15, 1.55, 6.0, .15), WEISS, stage=[(32.6, 0, 9.4), (3.0, 0, 2.0)], koker=(.15, WEISS, 0)),
        vorschiff=bug(None, zs, 2.2, winde=6.6, glocke=(7.8, 3.0)), achterschiff=dict(poller=[(55.4, 1.7)], winde=56.4, stock=(58.3, 2.7, 9), anker=[], ringe=[]), davit=(58.6, 2.3, 1.3), auslegerfarbe=WEISS, planke=(52.3, 59.21, .42), boot=(40.0, 1.62, 4.5, 3.2, 'STADT WEHLEN', (1,), CREMEBOOT),
        bestuhlung=[bank(10.2, 17.8, [1.45], 1.25, f), bank(43.0, 54, [1.5], 1.2, f), dict(von=34.6, bis=40.6, y=[1.6], breite=1.4, z=3.70)], unterdeck=[(7.6, 23.5), (36.4, 53.6)], ringe=[(25.2, 4.0, 4.3, 0)], extra=extra)
    return fertigen(d, lod)


# ---- Diesbar (1884) ------------------------------------------------------------------------------------------------
def diesbar(lod=0):
    zs = [(0, 1.62), (2.5, 1.54), (5.9, 1.44), (11.6, 1.37), (17, 1.35), (30, 1.36), (38, 1.38), (45, 1.46), (49, 1.55), (52.72, 1.70)]; f = kurve(zs)
    def extra(s, l):
        k = s.k; s.dachreling([(23.0, 0), (23.0, 3.6), (18.6, 3.6), (17.5, 2.6), (17.3, .3)], 3.36) if l < 3 else None
        if l < 3:
            k.kopie(T.kiste(l, .75, 1.5, .62), (22.95, 0, 3.36)); k.kasten((23.9, 0, 3.62), (1.1, 1.7, .5), DECK, .02); k.kasten((23.9, 0, 3.90), (1.2, 1.8, .06), DECK, .01); k.kopie(T.landsteg(l), (41.2, -.9, 3.50))      # Steg auf dem Dach, 2016 und 2019 aufgenommen
        if l < 2:                                                 # freiliegendes Ruderblatt hinter dem Heck, Steuersäule
            s.k.kasten((51.6, 0, 1.75), (.3, .3, .5), WEISS, .02)
            z = float(f(50.2)); k.kasten((50.2, .92, z + .55), (.58, .12, .98), WEISS, .012); k.kasten((50.2, .80, z + 1.07), (.66, .40, .06), DECK, .012)      # Getriebekasten der Heckwinde
            for x in (-.13, .13): k.dreh([(0, 0), (.045, 0), (.045, .012), (0, .014)], (50.2 + x, .98, z + .82), SCHWARZ, 10, (0, 1, 0))
            y = np.linspace(-2.6, 2.6, 15); k.profil(np.stack([0 * y + 46.62, y, 3.42 + .15 * (1 - (y / 2.62) ** 2) - .06], 1), [(-.025, -.09), (.025, -.09), (.025, .05), (-.025, .05)], MAHAGONI)      # Bogenbrett unter der hinteren Dachkante
        s.reling([(26.9, 0 + 2.3, float(f(27))), (26.9, .8, float(f(27)))], 1.0, .8); schacht(s, 26.3, 28.0, 1.5, WEISS)
    d = dict(name='Diesbar', fart='scharf', leistenholz=[(0, 9.9), (46.2, 52.72)], bugplanke=(11.2, .34), netzfuss=.60, kisten=((.2, 1.4, .70),), leistenstoff=MAHAGONI, bogenrand=SCHRIFT, bogenschnitt=0, strahlbreite=.44, oberleiste=(-.21, .11), abweisrahmen=dict(stoff=MAHAGONI, stiele=WEISS, breit=.30, stiel=1.82, vorn=2.76, hinten=2.5), hub=.20, stab=(-2.57, 2.63, .57), leistenhoehe=.16, ft=.68,
        schuerze=[(-5, .30), (-3.1, .31), (-2.57, .68), (-1.7, .80), (-.92, .94), (0, 1.04), (.92, 1.04), (1.58, .97), (2.1, .86), (2.63, .67), (3.2, .52), (3.9, .3)], post=2.0, L=52.72, B=5.07, K=5.14, T=.88, zd=1.35, zb=3.26, zo=3.34, kv=17.0, ka=26.15, sprung=zs, fenster=paare((6.90, 7.51), (9.26, 9.86), (11.59, 12.18), (13.90, 14.54), (16.34, 16.93), (29.14, 29.76), (31.71, 32.34), (34.27, 34.91), (36.76, 37.42), (39.33, 40.0), (42.05, 42.72), (44.72, 45.38)), fb=.42, fh=.44, bull=[2.52, 4.17, 5.85, 47.43, 48.77],
        stirn=[(17.0, 2.535), (17.28, 3.3), (17.7, 4.05), (18.2, 4.68), (18.75, 5.05), (19.2, 5.14)], kbull=[((3.35,), 2.82, .31, 0), ((4.3,), 2.82, .31, 0), (19.35, 2.80, .31, 0), (24.5, 2.86, .31, 0), (25.41, 2.86, .31, 0)], podest=28.4,
        bogen=(21.77, 2.05, 1.74, 'DIESBAR', .40, 130, 'faecher'), rad=(1.85, 21.77, 1.22), schaufeln=10, planken=(9.5, 47), reling=(9.7, 46.0),
        schornstein=(25.25, .37, 3.35, 4.7, 7.98, 8.82, 9.58, .27), luefter=[(24.4, .75, 3.35, 1.7, .15), (24.4, -.75, 3.35, 1.7, .15)], daecher=[(11.5, 17.2, 3.40, .15, [12.0, 14.6, 16.6], 2.65), (26.2, 46.6, 3.42, .15, [28.6, 31.2, 34.1, 36.7, 39.2, 41.8, 44.2, 46.2], 2.62)],
        bruecke=dict(z=3.42, rand=[(17.15, .3), (17.2, 1.6), (17.9, 2.4), (20.4, 2.6)]), steuerhaus=steuerhaus(20.35, 22.55, 3.40, 4.42, 5.42, 1.15), masten=masten((13.2, 1.45, 7.35, .45), (6.15, 1.5, 5.0, .22), WEISS, stage=[(25.4, 0, 8.6), (2.4, 0, 1.7)]), stagen=1,
        vorschiff=bug(None, zs, 1.9, winde=6.9, glocke=(6.1, 2.75)), achterschiff=dict(poller=[(48.6, 1.6)], winde=50.2, stock=(52.2, 2.4, 28), anker=[], ringe=[]), davit=(52.1, 2.55, 1.0), davitform='rohr', heckreling=(.8, False), planke=(46.2, 50.3, .40), ruder=(3.4, -.09), ruderstoff=MAHAGONI, brett=dict(lang=2.6, h=(.22, .42), text=[('DIESBAR', .14, .22, 0), ('DRESDEN', .09, .08, 0), ('D', .13, .12, 1.7), ('D', .13, .12, -1.7)]), boot=(30.4, 1.55, 4.3, 3.1, 'DIESBAR', (1,)),
        bestuhlung=[bank(29.2, 45.4, [1.45], 1.2, f), bank(12.0, 15.6, [1.5], 1.1, f)], unterdeck=[(6.2, 16.6), (28.6, 46)], licht=(9, 14, 32, 40), extra=extra)
    return fertigen(d, lod)


def salonwerte(t0, kv, traufe, y, stirn, knick, fenster, tuer, h, zc, stuetzen, first, breite, bucht=.14):
    """Vordersalon der Schwestern Meissen und Pillnitz: schmale gerade Stirn (halbe Breite stirn) mit einem breiten Fenster, schräge Flanken mit je einem Fenster bis knick,
    dahinter sechs Fenster zwischen weißen Pfeilern. Das Blechdach reicht mit weißer Blende bis zur Bordwand. fenster und tuer = (von, bis) in der Seitenansicht"""
    c = (knick - t0) / np.hypot(knick - t0, y - stirn); a, b = fenster[0]
    return dict(pfad=[(t0, 0), (t0, stirn), (knick, y), (kv, y)], offen=(0,), stirn=(2 * stirn - .30, h, zc, 'scharf'), traufe=traufe, fenster=[((a + b) / 2, (b - a) / c, h, zc, 'scharf')] + [((a + b) / 2, b - a, h, zc, 'scharf') for a, b in fenster[1:]],
        sprossen=[((0, .70), (1, .70))], rahmenbreite=.085, tueren=[((a + b) / 2, b - a, 2.0, MAHAGONI, 'gitter') for a, b in tuer], innen=(t0 + .3, kv - .2), tische_ab=knick + .8, bruestung=0, randdach=dict(von=t0 - .22, bis=kv + .06, breite=breite, bucht=bucht, stuetzen=stuetzen, first=first))


# ---- Meissen (1885) ------------------------------------------------------------------------------------------------
def meissen(lod=0):
    zs = [(0, 1.74), (3.8, 1.56), (8.6, 1.49), (14, 1.46), (22, 1.45), (34, 1.47), (42, 1.53), (50, 1.64), (57.5, 1.75), (62, 1.82), (65.67, 1.90)]; f = kurve(zs); hb = 2.78
    def zeichen(s, m, z, k): W.auftragen(s, W.meissen_feld(), m, z - (1.76 - .42) * .44, k, 1.22, stufe=.0018)
    def extra(s, l): schacht(s, 37.8, 41.35); schutzwand(s, 60.55, 2.2) if l < 3 else None
    d = dict(name='Meissen', kisten=(), abweisrahmen=dict(stoff=DECK, stiele=DECK, stiel=2.05, vorn=3.87, hinten=2.3), hub=.10, stab=(-2.3, 2.64, .80), leistenhoehe=.08, leistenstoff=WEISS, leiste=(.27, .085),
        schuerze=[(-6.4, .32), (-4.2, .42), (-3.3, .58), (-2.6, .74), (-1.8, .92), (-.98, 1.10), (0, 1.2), (1.17, 1.18), (1.9, 1.02), (2.64, .86), (3.2, .70), (3.85, .50), (4.3, .3)], stuetzfarbe=WEISS, L=65.67, B=5.56, K=5.58, T=.92, zd=1.44, zb=3.46, zo=3.98, kv=23.5, ka=34.15, sprung=zs, fenster=[6.55] + paare((8.57, 9.23), (11.23, 11.88), (13.84, 14.49), (16.44, 17.08), (19.0, 19.65), (21.53, 22.17), (39.70, 40.31), (42.25, 42.85), (44.78, 45.39), (47.37, 47.99), (49.86, 50.47), (52.33, 52.95), (54.78, 55.40), (57.2, 57.82)) + [59.62], fb=.51, fh=.42, ft=.60, bull=[3.76, 5.13, 61.41, 62.53],
        stirn=[(23.5, 2.78), (23.85, 3.42), (24.3, 4.12), (24.75, 4.80), (25.2, 5.52), (25.32, 5.58)], kbull=[((3.55,), 2.86, .31, 0), ((4.55,), 2.86, .31, 0), (26.59, 2.86, .31, 0), (33.0, 2.90, .31, 0)], podest=36.4,
        bogen=(29.83, 2.1, 1.76, 'MEISSEN', .42, 130, zeichen), rad=(1.5, 29.83, .98), schaufeln=11, planken=(8.0, 61), reling=(7.4, 60.1), schornstein=(32.65, .45, 4.0, 6.02, 8.29, 9.14, 10.08, .23), luefter=[(32.2, .95, 4.0, 3.9, .17), (32.2, -.95, 4.0, 3.9, .17)],
        salon_vorn=salonwerte(9.84, 23.5, 3.68, 1.98, .95, 11.5, [(10.16, 11.40), (12.04, 13.47), (14.00, 15.35), (15.90, 17.33), (17.79, 19.22), (19.68, 21.13), (21.56, 22.44)], [(22.47, 23.28)], .96, 2.98, [11.34, 13.38, 15.44, 17.42, 19.43, 21.40, 23.42], 20.7, hb + .04), salon_achtern=dict(pfad=[(41.4, 0), (41.4, 1.98), (54.5, 1.98), (54.5, 0)], traufe=3.86, fenster=[(44.5, 1.1, .94, 3.02, 'eck'), (46.2, 1.2, .94, 3.02, 'eck'), (47.85, 1.0, .94, 3.02, 'eck'), (49.7, 1.1, .94, 3.02, 'eck'), (51.6, 1.36, .94, 3.02, 'eck')], tueren=[(53.65, .72, 2.0, MAHAGONI), (42.6, .8, 2.0, MAHAGONI)], innen=(41.6, 54.2), bruestung=.92),
        daecher=[(54.3, 60.46, 3.82, .15, [56.1, 58.4, 60.2], 2.86)], unterstuetzen=[36.4, 39.4, 43.5, 45.4, 47.4, 50.4, 53.4], oberdeck=dict(z=3.98, von=26.4, bis=54.26, breite=2.82, kasten_bis=34.1, stuetzen=[27.2] + reihe(27.98, 1.945, 11) + [48.35], zelt=dict(von=26.56, bis=48.45, traufe=5.72, first=6.05, vorn=1.6)), treppe=1.7,
        bruecke=dict(z=3.96, rand=[(23.65, .4), (23.7, 2.3), (24.3, 3.3), (25.2, 4.1), (26.5, 4.2)]), steuerhaus=steuerhaus(24.1, 26.22, 3.98, 4.75, 5.92, 1.2), masten=masten((20.94, 3.80, 8.5, .42), (7.2, 1.5, 5.9, .26), koker=(2.1, WEISS, 0)),
        vorschiff=bug('MEISSEN', zs, 2.5, winde=5.6, glocke=(6.75, 2.95), h=.24), achterschiff=dict(poller=[(61.6, 1.75)], winde=62.9, stock=(64.75, 2.8, 9), anker=[], ringe=[]), windenhaube=SCHWARZ, heckhaube=LINIE, heckreling=(.95, False), planke=(60.2, 65.67, .42), brett=dict(lang=1.3, h=(.25, .50), text=[('MEISSEN', .17, .20, 0), ('D', .13, .15, 1.6), ('D', .13, .15, -1.6)]), boot=(41.1, 1.55, 4.9, 3.44, 'MEISSEN', (1, -1), CREMEBOOT, BLAU),
        bestuhlung=[dict(von=35.4, bis=53.5, y=[1.72], breite=1.5, z=4.01), bank(55.4, 59.9, [1.55], 1.2, f)], unterdeck=[(6.0, 23), (38.6, 60)], ringe=[(25.6, 4.2, 4.6, 0)], extra=extra)
    return fertigen(d, lod)


# ---- Pillnitz (1886) -----------------------------------------------------------------------------------------------
def pillnitz(lod=0):
    zs = [(0, 1.54), (4.2, 1.47), (8.8, 1.43), (14, 1.40), (20, 1.38), (36, 1.41), (47, 1.46), (57, 1.53), (61, 1.56), (65.51, 1.62)]; f = kurve(zs); hb = 2.765
    def extra(s, l):
        schacht(s, 34.4, 39.6); schutzwand(s, 58.3, 2.25) if l < 3 else None
        if l < 2: s.k.kopie(T.taukorb(l, .57, .42, WAPPENGOLD, .5), (17.5, -.1, 3.54 + .14 + .05))      # Korb mit gelber Leine auf dem Salondach vor dem Mast
    d = dict(name='Pillnitz', hub=.15, stab=(-2.65, 2.3, .61), leistenhoehe=.18, abweisrahmen=dict(stiel=2.0, vorn=3.8, hinten=2.45),
        schuerze=[(-6, .30), (-3.11, .31), (-3.1, .55), (-2.94, .64), (-1.98, .80), (-1.06, .955), (0, 1.02), (1.06, .99), (1.72, .91), (2.38, .75), (2.9, .57), (3.4, .35), (3.6, .2)],
        kisten=((.3, 2.55, .72),), kistendeckel=DECK, brettlage=28.35, L=65.51, B=5.53, K=5.61, T=.93, zd=1.38, zb=3.38, zo=3.78, kv=20.28, ka=29.65, sprung=zs, fenster=paare((6.44, 7.03), (8.76, 9.34), (11.09, 11.67), (13.45, 14.04), (15.83, 16.43), (18.26, 18.85), (36.29, 36.95), (38.85, 39.50), (41.52, 42.17), (44.20, 44.85), (46.80, 47.45), (49.41, 50.07), (52.02, 52.70), (54.69, 55.35)) + [57.36], fb=.45, fh=.44, ft=.62, bull=[4.2, 60.10, 61.32],
        stirn=[(20.28, 2.765), (20.5, 3.35), (20.85, 4.0), (21.35, 4.6), (22.0, 5.15), (22.6, 5.5), (23.1, 5.61)], kbull=[((3.6,), 2.86, .31, 0), ((4.6,), 2.86, .31, 0), (22.75, 2.86, .31, 0), (28.38, 2.90, .31, 0), (29.25, 2.90, .31, 0)], podest=32.0,
        bogen=(25.56, 2.05, 1.66, 'PILLNITZ', .36, 132, 'faecher'), rad=(1.5, 25.56, .96), schaufeln=11, planken=(7.6, 58.6), reling=(6.3, 57.9), schornstein=(30.42, .48, 3.8, 5.84, 7.95, 8.75, 9.73, .23), 
        salon_vorn=salonwerte(8.49, 20.28, 3.54, 1.96, .82, 9.80, [(8.60, 9.61), (9.90, 11.18), (11.56, 12.86), (13.31, 14.45), (15.04, 16.30), (16.81, 18.15), (18.57, 19.43)], [(19.46, 20.10)], .92, 2.80, [9.06, 10.87, 12.69, 14.56, 16.43, 18.30, 20.13], 18.1, hb + .04), salon_achtern=dict(pfad=[(39.64, 0), (39.64, 1.96), (52.98, 1.96), (52.98, 0)], traufe=3.66, fenster=[(42.0, 1.4, .90, 2.92, 'eck'), (43.93, 1.4, .90, 2.92, 'eck'), (45.8, 1.3, .90, 2.92, 'eck'), (47.67, 1.35, .90, 2.92, 'eck'), (49.6, 1.35, .90, 2.92, 'eck')], tueren=[(51.86, .86, 2.0, MAHAGONI)], innen=(39.9, 52.7), bruestung=.92),
        daecher=[(52.9, 59.5, 3.70, .15, [54.5, 56.4, 58.1], 2.86)], unterstuetzen=[32.2, 35.4, 39.2, 42.7, 46.2, 49.4, 52.4], oberdeck=dict(stuetzfarbe=WEISS, z=3.78, von=23.3, bis=52.85, breite=2.80, kasten_bis=29.6, stuetzen=[24.56, 26.51, 28.44, 30.43, 32.38, 34.32, 36.27, 38.27, 40.26, 42.74], zelt=dict(von=23.18, bis=42.96, traufe=5.52, first=5.88, vorn=1.6)), treppe=1.7,
        bruecke=dict(z=3.76, rand=[(20.4, .4), (20.45, 2.3), (21.0, 3.3), (21.9, 4.1), (23.4, 4.2)]), steuerhaus=steuerhaus(21.27, 23.12, 3.78, 4.62, 5.62, 1.2), masten=masten((18.42, 3.66, 7.5, .5), (6.37, 1.45, 5.15, .26, MAHAGONI), koker=(1.5, WEISS, SAND)),
        vorschiff=bug('PILLNITZ', zs, 2.5, winde=5.0, glocke=(5.95, 2.75), h=.21), achterschiff=dict(poller=[(59.6, 1.75)], winde=61.9, stock=(64.6, 2.8, 9), anker=[], ringe=[]), windenhaube=KISTE, planke=(58.6, 65.51, .42), boot=(37.3, 1.55, 4.7, 3.4, 'PILLNITZ', (1, -1)),
        bestuhlung=[dict(von=32.4, bis=51.8, y=[1.72], breite=1.5, z=3.81), bank(54.0, 57.6, [1.55], 1.2, f)], unterdeck=[(5.8, 19.8), (35.4, 57.8)], ringe=[(22.4, 4.2, 4.4, 0)], extra=extra)
    return fertigen(d, lod)


# ---- Krippen (1892), Glattdecker -----------------------------------------------------------------------------------
def krippen(lod=0):
    zs = [(0, 1.90), (3.4, 1.70), (6.7, 1.58), (12, 1.50), (20, 1.47), (30, 1.51), (38.6, 1.64), (46, 1.76), (50.2, 1.87), (54.64, 2.08)]; f = kurve(zs)
    def extra(s, l):
        k = s.k; s.segel(14.45, 20.95, 3.84, 4.10, [14.7, 16.8, 18.9, 20.7], 2.30, None); s.segel(29.95, 49.7, 3.86, 4.22, [30.3] + reihe(32.2, 1.93, 10), 2.36, (45.86, 49.7))
        if l < 3:
            s.dachreling([(28.8, 0), (28.8, 3.5), (21.6, 3.5), (21.5, .3)], 3.79); k.kopie(T.kiste(l, 1.2, 1.4, .5), (29.4, 0, 3.8)); k.kasten((20.3, 0, 4.0), (.5, 1.1, .35), WEISS, .02)
            for q in (-1, 1): k.balken((5.1, q * .75, float(f(5.1))), (5.5, q * .08, 3.95), .09, .09, WASSERPASS, .01)      # grüner Glockenbock
        schacht(s, 30.8, 33.0, 1.3, MAHAGONI)
    d = dict(name='Krippen', fart='scharf', leistenholz=[(0, 20.95), (32.9, 47.0)], bugplanke=(9.2, .28), abweisrahmen=dict(stiel=1.65, vorn=3.0, hinten=2.7), hub=.05, stab=(-2.5, 2.48, .65), leistenhoehe=.22, leiste=(.25, .085),
        schuerze=[(-6, .18), (-2.71, .18), (-2.7, .62), (-2.53, .73), (-1.6, .93), (-.67, 1.06), (0, 1.08), (.95, 1.03), (1.65, .94), (2.0, .88), (2.56, .69), (3.63, .33), (3.8, .2)], post=2.0, L=54.64, B=4.77, K=4.975, T=.96, zd=1.49, zb=3.72, zo=3.80, kv=20.92, ka=30.67, sprung=zs, fenster=paare((6.70, 7.38), (9.40, 10.04), (12.0, 12.65), (14.61, 15.24), (17.13, 17.74), (33.65, 34.24), (36.10, 36.67), (38.58, 39.17), (40.94, 41.53), (43.26, 43.84), (45.59, 46.18)) + [47.94], fb=.44, fh=.48, ft=.61, bull=[3.39, 50.2, 51.36],
        stirn=[(20.92, 2.385), (20.92, 4.3), (20.98, 4.66), (21.2, 4.90), (21.55, 4.975)], kbull=[((2.95,), 3.12, .30, 2, 'eck'), (22.6, 3.12, .30, 2, 'eck'), (28.47, 3.05, .30, 2, 'eck'), (29.46, 3.05, .30, 2, 'eck')], podest=32.95,
        bogen=(25.82, 1.98, 1.92, 'KRIPPEN', .36, 124, 'faecher'), rad=(1.85, 25.82, 1.24), schaufeln=10, planken=(6.4, 49), reling=(4.7, 48.6), schornstein=(28.1, .43, 3.8, 4.55, 8.05, 8.75, 9.9, .20), luefter=[(27.3, .8, 3.8, 1.5, .15), (27.3, -.8, 3.8, 1.5, .15)],
        bruecke=dict(z=3.86, rand=[(21.05, .3), (21.1, 1.7), (21.6, 2.4), (23.3, 2.5)]), steuerhaus=steuerhaus(23.32, 25.15, 3.86, 4.92, 6.05, 1.14, MAHAGONI), masten=masten((15.26, 1.6, 8.0, .36), (5.86, 1.7, 6.4, .06), MAHAGONI),
        vorschiff=bug(None, zs, 1.9, winde=4.0, glocke=(5.62, 3.55)), achterschiff=dict(poller=[(50.4, 1.45)], winde=51.6, stock=(53.7, 2.6, 14), anker=[], ringe=[]), davit=(54.2, 2.7, 1.6), planke=(47.0, 54.64, .42), heckring=(52.75, 1.78, 2.5, 80), ruder=(2.2, .04), brett=dict(lang=.85, z=.50, ein=.04, anlauf=.01, h=(.48, .50), text=[('KRIPPEN', .25, .17, 0), ('D  DRESDEN', .09, .04, 0)]), boot=(35.0, 1.5, 4.0, 2.9, None, (1,), KISTE),
        bestuhlung=[bank(7.6, 20.2, [1.4], 1.15, f, luecken=[(15.0, 15.9)]), bank(33.6, 45.4, [1.35], 1.15, f)], unterdeck=[(6.0, 20.4), (32.8, 48.4)], ringe=[(8.8, 2.28, 2.2, 90), (19.6, 2.42, 2.1, 90), (22.4, 3.5, 4.4, 0)], licht=(10, 17, 35, 43), extra=extra)
    return fertigen(d, lod)


# ---- Kurort Rathen (1896) und Pirna (1898), Schwestern --------------------------------------------------------------
def schwestern(name, lod, L, K, text, schrift, winkel, art, schild, bugname, bull, folie, bugmast, mehr, ringe=((23.6, 3.85, 4.5, 0),)):
    zs = [(0, 1.76), (3.1, 1.51), (7.2, 1.38), (12.7, 1.33), (20, 1.32), (32, 1.37), (36, 1.44), (45.7, 1.62), (51, 1.76), (L, 1.98)]; f = kurve(zs)
    def extra(s, l):
        schacht(s, 34.9, 39.6, 1.55); s.k.kasten((33.3, 0, float(f(33)) + 1.1), (1.3, 3.4, 2.1), WEISS, .02)
        if folie and l < 3:                                       # weiße Folienwände am Achterdeck
            q = Netz(l); g = Netz(l)
            for a, b in ((49.2, 51.0), (51.05, 52.85)): y = float(s.bd((a + b) / 2)) - .12; z = float(f(a)) + .1; q.kasten(((a + b) / 2, y, z + .5), (b - a - .06, .02, 1.0), PLANE, .003); g.vieleck([(a + .05, y, z + 1), (b - .05, y, z + 1), (b - .05, y, 3.8), (a + .05, y, 3.8)], 0, um=True)
            s.k.beidseits(q); s.g.beidseits(g)
    d = dict(name=name, post=1.6, L=L, B=5.04, K=K, T=.95, zd=1.34, zb=3.50, zo=3.88, kv=22.25, ka=32.05, sprung=zs, fenster=paare((7.23, 7.91), (9.97, 10.66), (12.67, 13.34), (15.33, 16.02), (17.98, 18.60), (20.53, 21.18), (35.85, 36.54), (38.48, 39.08), (40.89, 41.51), (43.34, 43.93), (45.73, 46.33), (48.13, 48.73), (50.51, 51.10)), fb=.59, fh=.42, ft=.63, laibung=(.14, .045, .03), hub=.20, stab=(-2.64, 2.7, .57), leistenhoehe=.20, abweisrahmen=dict(stiel=1.65, vorn=3.0, hinten=1.75),
        schuerze=[(-6, .18), (-2.76, .18), (-2.75, .60), (-2.57, .71), (-1.8, .875), (-.7, .985), (0, 1.0), (.93, .91), (1.6, .82), (2.3, .66), (2.75, .35), (2.85, .18)], bull=bull,
        stirn=[(22.25, 2.52), (23.0, 3.78), (23.74, 5.02), (23.86, K)], kbull=[((3.25,), 2.80, .31, 2), ((4.35,), 2.80, .31, 2), (24.62, 2.80, .31, 2), (30.32, 2.82, .31, 2), (31.3, 2.82, .31, 2)], podest=34.4,
        bogen=(27.5, 2.02, 1.72, text, schrift, winkel, art), rad=(1.75, 27.5, 1.15), schaufeln=10, planken=(7.0, 51.6), reling=(6.9, 51.0), schornstein=(30.4, .48, 3.9, 6.41, 8.68, 9.68, 10.76, .37), luefter=[(29.95, .95, 3.9, 4.2, .17), (29.95, -.95, 3.9, 4.2, .17)],
        daecher=[(16.15, 22.4, 3.80, .15, [16.6, 18.9, 21.4], 2.62), (39.8, 52.9, 3.80, .15, [41.74, 43.68, 45.6, 47.5, 49.24, 51.05, 52.7], 2.60)], unterstuetzen=[34.6, 36.6, 38.6], oberdeck=dict(stuetzfarbe=WEISS, z=3.88, von=24.3, bis=39.8, breite=2.56, kasten_bis=32.0, stuetzen=reihe(26.1, 1.955, 8), zelt=dict(von=24.15, bis=40.05, traufe=5.88, first=6.18, vorn=1.5)), treppe=0,
        bruecke=dict(z=3.88, rand=[(22.4, .4), (22.45, 2.1), (23.1, 3.0), (23.9, 3.8), (24.4, 3.85)]), steuerhaus=steuerhaus(21.65, 24.1, 3.90, 4.95, 6.0, 1.2, wappen=schild), masten=masten((18.05, 3.98, 8.3, .3), bugmast),
        vorschiff=bug(bugname, zs, 1.5, winde=4.7, glocke=(5.3, 2.75), h=.13, anker=[] if bugname else None), achterschiff=dict(poller=[(53.2, 1.6)], winde=55.0, stock=(56.3, 2.9, 7), anker=[], ringe=[]), davit=(56.6, 2.3, 1.25), **mehr, boot=(37.3, 1.52, 4.4, 3.2, name.upper(), (1,), CREMEBOOT),
        bestuhlung=[bank(8.6, 21.0, [1.42], 1.2, f, luecken=[(17.6, 18.6)]), bank(41.0, 51.0, [1.42], 1.2, f), dict(von=32.9, bis=39.0, y=[1.55], breite=1.4, z=3.91)], unterdeck=[(6.6, 21.8), (35.2, 51.8)], ringe=ringe, extra=extra)
    return fertigen(d, lod)


def rathen(lod=0): return schwestern('Kurort Rathen', lod, 57.15, 5.10, 'KURORT RATHEN', .31, 164, 'faecher', W.rathen_schild, 'RATHEN', [3.13, 53.1, 54.07], False, (5.75, 1.45, 6.3, .4, MAHAGONI, (3.7, WEISS)),
    dict(windenhaube=LINIE, leistenholz=[(0, 6.9)], kisten=((-2.2, 1.9, .72),), kistendeckel=DECK, auslegerfarbe=WEISS, auslegersteig=.36, planke=(51.3, 55.45, .42), heckring=(55.35, 1.42, 2.5, 62), brett=dict(lang=2.3, h=(.42, .62), anlauf=.05, text=[('KURORT  RATHEN', .16, .24, 0), ('D', .13, .16, 1.85), ('D', .13, .16, -1.85)])), ringe=((23.6, 3.85, 4.5, 0, WAPPENROT), (38.7, 2.62, 4.45, 90), (36.4, 2.62, 4.45, 90)))


def pirna(lod=0):
    def zeichen(s, m, z, k): W.auftragen(s, W.setzen(W.pirna_feld(), lage=3), m, z - (1.72 - .42) * .44, k, 1.52, stufe=.0022)
    return schwestern('Pirna', lod, 57.07, 5.15, 'PIRNA', .42, 100, zeichen, W.pirna_schild, None, [3.13, 4.57, 54.4], True, (5.75, 1.45, 6.3, .4, WEISS),
        dict(windenhaube=SCHWARZ, kisten=((1.2, 2.25, .72), (2.95, .9, .55)), brettlage=0, schuerzensand=1, planke=(51.35, 56.0, .42), brett=dict(lang=1.3, h=(.22, .50), text=[('PIRNA', .17, .20, 0), ('D', .13, .15, 1.5), ('D', .13, .15, -1.5)])))
