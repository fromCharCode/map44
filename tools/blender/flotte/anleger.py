"""Anleger der Weißen Flotte: Ponton mit Häuschen, Landgang, Kaiausstattung und Hausnummern, nach Fotos vom Terrassenufer
(April und Juli 2026) und aus Blasewitz (April 2026). Aufruf: python3.11 anleger.py --aus <ordner> [--bild auftraege.json]
Alle Teile in einer Datei anleger.glb, Knoten "<teil>_L0" bis "_L2". Achsen: t = landwärts (+), y = nach rechts beim Blick auf den
Fluss, z = Höhe. Im Spiel: x = y, y = z, z = t; der Landgang läuft vom Kai aus nach -z."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from netz import *
from stoffe import *
import teile as T
from schrift import Schrift
from dampfer import SCHRIFTEN
import bauen as B

LACK = .9                                                         # Variante im Schiffsshader: Anthrazit, Marineblau, Steingrau, Sandstein
ROCKWELL = (SCHRIFTEN + 'Rockwell.ttc', 2)


class Teil:
    def __init__(s, lod): s.lod = lod; s.L = 0.0; s.k = Netz(lod); s.f = Netz(lod); s.g = Netz(lod); s.w = {}


def tafel(n, P0, ex, ey, stuecke, mat, var=0.0):
    """Schrift oder Zeichen flach auf eine Ebene legen: P0 Mitte, ex Leserichtung, ey aufwärts"""
    ex, ey = A(ex, float), A(ey, float); nn = np.cross(ex, ey)
    for P, F in stuecke:
        P = A(P, float); n.dazu(A(P0, float) + P[:, :1] * ex + P[:, 1:] * ey, F, mat, N=np.tile(nn, (len(P), 1)), UV=P, var=var)


def wellen(h):
    """Die drei Wellen des Firmenzeichens: Bänder, die links ansetzen und nach rechts auslaufen"""
    r = []
    for i, (m, y0) in enumerate(((LINIE, .62), (LINIE, .34), (BLAU, .06))):
        u = np.linspace(0, 1, 15); y = y0 + .20 * np.cos(np.pi * u ** .85) * (1 - .25 * i) ; d = .075 * np.sin(np.pi * np.clip(u * .93 + .05, 0, 1)) ** .6
        P = np.concatenate([np.stack([u * 1.25, y - d / 2], 1), np.stack([u * 1.25, y + d / 2], 1)]) * h; k = np.arange(14)
        r.append((P, np.concatenate([np.stack([k, k + 1, k + 16], 1), np.stack([k, k + 16, k + 15], 1)]), m))
    return r


def trapezblech(n, a, b, unten, oben, mat, lod, tief=.018, teilung=.14):
    """Senkrechtes Trapezblech zwischen zwei Grundrisspunkten; oben(x) liefert die Oberkante"""
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); e = (b - a) / L; q = A([e[1], -e[0]])
    if lod == 0:
        m = int(round(L / teilung)); w = L / m; x = np.concatenate([[i * w, i * w + .36 * w, i * w + .5 * w, i * w + .86 * w] for i in range(m)] + [[L]]); o = np.concatenate([[0, 0, tief, tief]] * m + [[0]])
    else: x = np.linspace(0, L, 5); o = 0 * x
    X = np.stack([np.r_[a, 0][None] + np.c_[np.outer(x, e) + np.outer(o, q), np.full(len(x), z)] if np.isscalar(z) else np.c_[a + np.outer(x, e) + np.outer(o, q), z] for z in (unten, A([oben(v) for v in x]))], 1)
    n.gitter(X, mat, UV=np.stack([np.stack([x, 0 * x + unten], 1), np.stack([x, 0 * x + unten + 2], 1)], 1), winkel=12, um=True)


def gelaender(n, P, h=1.05, zuege=(.55,), r=.024, teilung=1.6, mat=STAHL, var=LACK, holm=None):
    P = A(P, float); e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(1, int(round(e[-1] / teilung)))
    for x in sorted(set(np.round(np.r_[np.linspace(0, e[-1], m + 1), e], 3))) if n.lod < 2 else e: p = A([np.interp(x, e, P[:, i]) for i in range(3)]); n.rohr([p, p + [0, 0, h]], r, mat, 8, var=var)
    for z in zuege: n.rohr(P + [0, 0, z], r * .62, mat, 6, var=var)
    n.rohr(P + [0, 0, h], r * 1.05 if holm is None else r * 1.5, mat if holm is None else holm, 8, var=var if holm is None else .3)


def schwimmkoerper(n, l, b, deck, tief=.55, schraeg=1.3, mat=SCHWARZ):
    """Ponton mit schräg eingezogenen Köpfen (Länge entlang y), Deckskante mit Scheuerleiste"""
    h, w = l / 2, b / 2; r = .35
    um = lambda d, e: [(-w + r + e, -h + d), (w - r - e, -h + d), (w - e, -h + d + r), (w - e, h - d - r), (w - r - e, h - d), (-w + r + e, h - d), (-w + e, h - d - r), (-w + e, -h + d + r)]
    R = [np.c_[A(um(d, e), float), np.full(8, z)] for z, d, e in ((-tief, schraeg, .10), (deck - .42, .04, .0), (deck, 0, 0))]
    for a, c in zip(R[:-1], R[1:]): n.gitter(np.stack([np.r_[a, a[:1]], np.r_[c, c[:1]]], 1), mat, var=LACK, winkel=28)
    n.vieleck(R[-1], STAHL, var=LACK); n.profil(np.r_[R[-1], R[-1][:1]] - [0, 0, .06], [(-.01, -.05), (.05, -.04), (.05, .04), (-.01, .05)], mat, var=LACK)
    return R[-1]


def ponton(lod):
    """10 x 5,2 m, Deck 0,95 m über dem Wasser; Häuschen stromauf neben der Auflage des Landgangs"""
    s = Teil(lod); n = s.k; D = .95; schwimmkoerper(n, 10.4, 5.2, D)
    y0, y1, t0, t1 = .95, 3.60, -1.45, 2.15; zu, zt, zf = D + .06, D + 2.18, D + 2.72; tm = (t0 + t1) / 2
    giebel = lambda t: zt + (zf - zt) * (1 - abs(t - tm) / (t1 - tm))
    n.kasten(((t0 + t1) / 2, (y0 + y1) / 2, D + .03), (t1 - t0 + .04, y1 - y0 + .04, .07), SCHWARZ, .01, var=LACK)
    trapezblech(n, (t1, y1), (t1, y0), zu, lambda x: zt, WEISS, lod); trapezblech(n, (t0, y0), (t0, y1), zu, lambda x: zt, WEISS, lod)
    trapezblech(n, (t0, y1), (t1, y1), zu, lambda x: giebel(t0 + x), WEISS, lod); trapezblech(n, (t1, y0), (t0, y0), zu, lambda x: giebel(t1 - x), WEISS, lod)
    if lod < 2:
        for t, y in ((t0, y0), (t0, y1), (t1, y0), (t1, y1)): n.kasten((t, y, (zu + zt) / 2), (.07, .07, zt - zu), WEISS, .012)
    ue = .17
    for sg in (1, -1):                                            # Dach aus Stehfalzbahnen, Traufe zum Kai und zum Fluss
        a = A([tm, 0, zf + .05]); c = A([tm + sg * ((t1 - tm) + ue), 0, zt + .05 - ue * (zf - zt) / (t1 - tm)]); y = np.linspace(y0 - ue, y1 + ue, 2)
        P = np.stack([[(*p[:1], yy, p[2]) for p in (a, c)] for yy in y]); n.gitter(P, BLECHDACH, UV=[[(yy, 0), (yy, 2)] for yy in y], nach=(0, 0, 1)); n.gitter(P - [0, 0, .05], BLECHDACH, nach=(0, 0, -1))
        n.balken((c[0], y[0], c[2] - .035), (c[0], y[1], c[2] - .035), .02, .09, BLECHDACH, .004)
        for yy in y: n.balken((a[0], yy, a[2] - .03), (c[0], yy, c[2] - .03), .022, .10, BLECHDACH, .004)
        if lod < 2:
            for yy in np.linspace(y[0], y[1], 7)[1:-1]: n.balken((a[0], yy, a[2] + .012), (c[0], yy, c[2] + .012), .018, .032, BLECHDACH, 0)
    n.balken((tm, y0 - ue, zf + .06), (tm, y1 + ue, zf + .06), .14, .03, BLECHDACH, .006)
    # Tür zur Auflage hin, Riegelstange auf der Stromseite des Häuschens
    n.kasten((tm - .55, y0 - .025, D + 1.03), (.92, .03, 1.98), DUNKEL, .004)
    if lod < 2:
        for d in (-.49, .49): n.kasten((tm - .55 + d, y0 - .035, D + 1.05), (.07, .06, 2.05), WEISS, .008)
        n.kasten((tm - .55, y0 - .035, D + 2.06), (1.05, .06, .07), WEISS, .008); n.rohr([(tm + .1, y1 + .05, D + 1.05), (tm + 1.2, y1 + .05, D + 1.05)], .018, SCHWARZ, 8)
        for t in (tm + .15, tm + 1.15): n.kasten((t, y1 + .03, D + 1.05), (.06, .06, .09), SCHWARZ, .008)
        # Zeichen auf der Landseite, die Nummer setzt das Spiel daneben
    for P, F, m in wellen(.62): tafel(n, (t1 + .022, y1 - .06 - .95 - .78 + .02, D + 1.18), (0, 1, 0), (0, 0, 1), [(P * [.72, 1], F)], m)
    # Hochgezogene Schanzbleche an der Schiffsseite, Reibhölzer
    for y in (-4.5, 4.2):
        n.vieleck([(-2.5, y, D), (-2.5, y + .75, D), (-2.5, y + .62, D + .52), (-2.5, y + .18, D + .52)], WEISS, nach=(-1, 0, 0)); n.vieleck([(-2.46, y, D), (-2.46, y + .75, D), (-2.46, y + .62, D + .52), (-2.46, y + .18, D + .52)], WEISS, nach=(1, 0, 0))
        if lod < 2: n.kasten((-2.48, y + .4, D + .52), (.07, .48, .035), WEISS, .008)
    for y in np.linspace(-4.2, 4.2, 5): n.kasten((-2.66, y, .52), (.14, .26, .92), GUMMI, .03)
    if lod < 2:
        for t, y, d in ((1.9, -4.5, 90), (1.9, 4.6, 90), (-1.7, 4.55, 90), (-1.7, -4.55, 90)): n.kopie(T.poller(lod, .40, SCHWARZ), (t, y, D), d)
        n.kasten((.2, -4.05, D + .012), (.7, .7, .024), SCHWARZ, .006, var=LACK); n.kopie(T.ring(lod), (tm + 1.2, y0 - .09, D + 1.35), 90)
        n.rohr([(-.6, -4.95, D), (-.6, -4.95, D + 4.6)], [.045, .028], WEISS, 10); n.dreh([(.05, 0), (.05, .03), (0, .06)], (-.6, -4.95, D + 4.6), MESSING, 10)
    # Geländer an der Landseite und an den Köpfen, Durchlass für den Landgang
    q = Netz(lod); gelaender(q, [(2.35, -2.35, D), (2.35, -4.6, D), (1.9, -4.95, D)], 1.05, (.36, .70)); gelaender(q, [(2.35, 3.75, D), (2.35, 4.6, D), (-1.2, 4.95, D)], 1.05, (.36, .70)); s.f.kopie(q)
    return s


def landgang(lod, L, hoch=.34, breite=2.0, holm=MAHAGONI, tafeln=((3.6, 5.6),), blau=BLAU, uk=0):
    """Landgang: marineblaue Randträger, Riffelblech, Geländer mit dünnen Zügen; Gelenk im Ursprung, Oberkante Belag z = 0"""
    s = Teil(lod); n = s.k; w = breite / 2; f = Netz(lod)
    C = [(-.055, -hoch + .06), (.02, -hoch + .06), (.02, .06), (-.055, .06), (-.055, .03), (-.008, .03), (-.008, -hoch + .09), (-.055, -hoch + .09)] if lod < 2 else [(-.03, -hoch + .06), (.02, -hoch + .06), (.02, .06), (-.03, .06)]
    for sg in (1, -1):
        P = A([(0, sg * w, 0), (-L, sg * w, 0)]); n.profil(P, [(-sg * a, b) for a, b in C] if sg > 0 else C, blau, var=LACK)
    n.kasten((-L / 2, 0, -.02), (L, 2 * w - .03, .04), STAHL, 0, var=LACK)
    if lod == 0:
        for t in np.arange(.4, L, .4): n.kasten((-t, 0, .008), (.035, 2 * w - .34, .016), STAHL, 0, var=LACK)
    if lod < 2:
        for t in np.linspace(.15, L - .15, int(L / 1.5) + 1): n.balken((-t, -w, -hoch * .55), (-t, w, -hoch * .55), .08, .12, blau, 0, var=LACK)
        for sg in (1, -1): n.dreh([(0, 0), (.11, 0), (.12, .02), (.12, .10), (.11, .12), (0, .12)], (-L + .25, sg * (w - .32) - .06, -hoch + .02), GUMMI, 14, (0, 1, 0))
        n.kasten((.28, 0, -.012), (.62, 2 * w - .1, .02), STAHL, .004, [[np.cos(.05), 0, -np.sin(.05)], [0, 1, 0], [np.sin(.05), 0, np.cos(.05)]], var=LACK); n.kasten((-L - .32, 0, -.10), (.75, 2 * w - .1, .02), STAHL, .004, [[np.cos(.25), 0, np.sin(.25)], [0, 1, 0], [-np.sin(.25), 0, np.cos(.25)]], var=LACK)
    for sg in (1, -1):
        gelaender(f, [(-.05, sg * w, .05), (-L + .05, sg * w, .05)], 1.05, (.22, .42, .62, .82) if lod == 0 else (.5,), .022, 1.55, holm=holm)
        for a, b in tafeln:
            y = sg * (w + .035); n.kasten((-(a + b) / 2, y, .60), (b - a, .02, .62), WEISS, .004)
            if lod == 2: continue
            for sd in (1, -1):                                    # beidseitig bedruckt: Nummernfeld, Zuruf, Wellen
                ex = (sd * 1.0, 0, 0); m = -(a + b) / 2; yy = y - sd * .012; l = b - a; X = lambda v: m + sd * v
                tafel(n, (X(-l * .28), yy, .60), ex, (0, 0, 1), [(A([(-.29, -.29), (.29, -.29), (.29, .29), (-.29, .29)]), A([(0, 1, 2), (0, 2, 3)]))], BLAU, LACK)
                tafel(n, (X(l * .04), yy, .53), ex, (0, 0, 1), Schrift(SCHRIFTEN + 'Arial.ttf').zug('Alles an Bord!', .15, .004)[0], SCHATTEN)
                for P, F, mm in wellen(.30): tafel(n, (X(l * .36), yy, .46), ex, (0, 0, 1), [(P * [.9, 1], F)], mm)
    s.f.kopie(f); return s


def stuetzboot(lod):
    """Kahnförmiger Zwischenponton unter langen Landgängen, Unterwasserfarbe rostrot (Blasewitz)"""
    s = Teil(lod); n = s.k; y = np.linspace(-3.4, 3.4, 11); w = .95 * (1 - np.abs(y / 3.4) ** 3.2); z1 = .62 + .16 * np.abs(y / 3.4) ** 2.5
    for sg in (1, -1):
        for a, b, m, v in ((-.4, .10, RADROT, 0), (.10, None, SCHWARZ, LACK)):
            zo = z1 if b is None else np.full(11, b); P = np.stack([np.c_[sg * np.maximum(w * (.86 + .14 * (z + .4)), .02), y * (.92 + .08 * np.clip(z + .4, 0, 1)), z] for z in (np.full(11, a), zo)], 1); n.gitter(P, m, um=sg < 0, var=v)
    n.gitter(np.stack([np.c_[-w, y, z1 - .02], np.c_[w, y, z1 - .02]], 1), SCHWARZ, nach=(0, 0, 1), var=LACK); n.kasten((0, 0, 1.0), (.5, 1.6, .9), SCHWARZ, .02, var=LACK); return s


def buehne(lod):
    """Anlegeponton außerhalb des Terrassenufers (Blasewitz): dunkler Ponton 11 x 5 m, erhöhte Bühne mit blaugrauem Geländer, Stufen, Mast"""
    s = Teil(lod); n = s.k; D = .85; H = 1.55; schwimmkoerper(n, 11.0, 5.0, D, .5, 1.7); n.kasten((.1, -.6, (D + H) / 2), (4.4, 5.6, H - D), SCHWARZ, .02, var=LACK); n.kasten((.1, -.6, H + .01), (4.42, 5.62, .03), STAHL, .005, var=LACK)
    if lod < 3:
        n.kopie(T.treppe(lod, (-1.6, 3.7, D), (-1.6, 2.2, H + .02), .9, STAHL, SCHWARZ)); n.rohr([(-.2, .9, H), (-.2, .9, H + 4.6)], [.045, .03], WEISS, 10)
        for t, y in ((1.7, 4.4), (-1.7, 4.4), (1.7, -4.6), (-1.7, -4.6)): n.kopie(T.poller(lod, .40, STAHL), (t, y, D), 90)
        for y in np.linspace(-3.6, 2.4, 5): n.kasten((-2.56, y, .55), (.14, .26, .9), GUMMI, .03)
    q = Netz(lod); gelaender(q, [(2.2, 1.0, H), (2.2, 2.15, H), (-1.1, 2.15, H)], 1.05, (.36, .70), var=.75); gelaender(q, [(2.2, -1.0, H), (2.2, -3.3, H), (-2.0, -3.3, H)], 1.05, (.36, .70), var=.75); s.f.kopie(q)
    for y in (1.05, 3.05): n.rohr([(1.95, y, D), (1.95, y, H + 2.25)], .035, STAHL, 8, var=LACK)
    n.kasten((1.95, 2.05, H + 1.85), (.05, 2.1, .72), WEISS, .01); return s


def ortsschild(text):
    def f(lod):
        s = Teil(lod); f_ = Schrift(SCHRIFTEN + 'Arial Bold.ttf')
        for sd in (1, -1): tafel(s.k, (1.95 + sd * .028, 2.05, 1.55 + 1.76), (0, sd, 0), (0, 0, 1), f_.zug(text, .19, .006)[0], BLAU, LACK)
        return s
    return f


def ziffer(z, mat=BLAU):
    def f(lod): s = Teil(lod); tafel(s.k, (0, 0, 0), (0, 1, 0), (0, 0, 1), Schrift(*ROCKWELL).zug(z, 1.0)[0], mat, .5 if mat == BLAU else 0); return s
    return f


def kaigelaender(lod):
    """Verzinktes Rohrgeländer am Kai, ein Feld von 2,4 m, Pfosten am Anfang"""
    s = Teil(lod); n = s.f if lod < 2 else s.f
    n.rohr([(0, 0, -.1), (0, 0, .98)], .030, STAHL, 10, var=LACK)
    for z in (.50, .95): n.rohr([(0, 0, z), (0, 2.4, z)], .022, STAHL, 8, var=LACK)
    if lod == 0: s.k.dreh([(.08, 0), (.08, .012), (.035, .02)], (0, 0, 0), STAHL, 12, var=LACK)
    else: s.k.kasten((0, 0, .02), (.05, .05, .04), STAHL, 0, var=LACK)
    return s


def torpfosten(lod):
    """Paar aus Sandsteinpfosten mit Nut für die Hochwasserbohlen neben jedem Landgang"""
    s = Teil(lod)
    for y in (-.13, .13): s.k.gitter([[(sx * (.15 if z < .5 else .12), y + sy * .085, z) for z in (-.2, .86, .93)] for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1))], DUNKEL, um=False, var=LACK, winkel=30); s.k.kasten((0, y, .925), (.24, .165, .03), DUNKEL, .012, var=LACK)
    return s


def stele(lod):
    """Digitale Auskunftssäule: dunkles Gehäuse, Bildschirm auf beiden Seiten, blauer Sockel, Laternenaufsatz"""
    s = Teil(lod); n = s.k; n.kasten((0, 0, .04), (.42, .72, .08), SCHWARZ, .01, var=LACK); n.kasten((0, 0, .50), (.30, .56, .86), SCHWARZ, .012, var=LACK); n.kasten((0, 0, 1.62), (.26, .86, 1.45), SCHWARZ, .02, var=LACK)
    for sd in (1, -1): n.kasten((sd * .152, 0, .42), (.006, .46, .52), BLAU, 0, var=LACK); n.kasten((sd * .132, 0, 1.64), (.006, .72, 1.24), BLAU, .0, var=.75)
    if lod < 2:
        for sd in (1, -1):
            tafel(n, (sd * .137, 0, 2.06), (0, sd, 0), (0, 0, 1), Schrift(SCHRIFTEN + 'Arial Bold.ttf').zug('Abfahrten', .07, .003)[0], WEISS)
            for i in range(6): tafel(n, (sd * .137, -.02 * sd, 1.88 - .12 * i), (0, sd, 0), (0, 0, 1), [(A([(-.30, -.018), (.30 - .06 * (i % 3), -.018), (.30 - .06 * (i % 3), .018), (-.30, .018)]), A([(0, 1, 2), (0, 2, 3)]))], SCHATTEN)
        for t in (-.14, .14):
            for y in (-.2, .2): n.kasten((t, y, 2.62), (.025, .025, .56), SCHWARZ, 0, var=LACK)
        n.kasten((0, 0, 2.60), (.24, .36, .46), TUCH, .01)
    n.kasten((0, 0, 2.90), (.42, .56, .06), SCHWARZ, .02, var=LACK); return s


def papierkorb(lod): s = Teil(lod); s.k.dreh([(0, .02), (.21, .02), (.22, .05), (.22, .80), (.235, .82), (.235, .88), (.19, .97), (.10, 1.0), (0, 1.0)], (0, 0, 0), BLAU, 20, var=.5); return s


def fahrplantafel(lod):
    """Blaues Banner „Fahrplan & Ticket“ am Geländer, 4,2 x 0,75 m"""
    s = Teil(lod); s.k.kasten((0, 0, .52), (.012, 4.2, .74), BLAU, 0, var=.62)
    if lod < 2:
        for sd in (1, -1): tafel(s.k, (sd * .009, 0, .38), (0, sd, 0), (0, 0, 1), Schrift(SCHRIFTEN + 'Arial Bold.ttf').zug('Fahrplan & Ticket', .30, .008)[0], WEISS)
    return s


def steinbank(lod):
    """Sitzbank aus zwei Sandsteinblöcken mit geschwungener Holzauflage"""
    s = Teil(lod); n = s.k
    for y in (-.85, .85): n.kasten((0, y, .19), (.46, .34, .40), DUNKEL, .02, var=LACK)
    y = np.linspace(-1.05, 1.05, 9); z = .43 + .035 * (y / 1.05) ** 2
    for t in ((-.18, -.06, .06, .18) if lod < 2 else (0,)): n.profil(np.c_[np.full(9, t), y, z], [(-.052, -.03), (.052, -.03), (.052, .02), (-.052, .02)] if lod < 2 else [(-.24, -.03), (.24, -.03), (.24, .02), (-.24, .02)], LATTEN, var=.4)
    return s


def anker(lod):
    """Festmachring mit Kettenrest im Kaipflaster"""
    s = Teil(lod); n = s.k; n.kasten((0, 0, .02), (.30, .30, .05), SCHWARZ, .01); w = np.linspace(0, 2 * np.pi, 17)[:-1]; n.rohr(np.stack([.12 * np.cos(w), .12 * np.sin(w), .06 + .03 * np.sin(w)], 1), .022, STAHL, 8, zu=True, var=LACK)
    for i in range(7 if lod == 0 else 0):
        a = np.linspace(0, 2 * np.pi, 11)[:-1]; e = np.stack([.055 * np.cos(a), .03 * np.sin(a), 0 * a], 1); e = e if i % 2 else e[:, [0, 2, 1]]; n.rohr(e + [-.18 - .078 * i, .03 * np.sin(i), .04], .011, STAHL, 6, zu=True, var=LACK)
    return s


TEILE = dict(ponton=ponton, steg=lambda l: landgang(l, 15.0, tafeln=((7.2, 12.2),)), stegm=lambda l: landgang(l, 23.0, .46, 1.8, STAHL, ((12.0, 17.0),)), stegl=lambda l: landgang(l, 31.0, .56, 1.8, STAHL, ((13.0, 18.0), (20.0, 25.0))), stuetzboot=stuetzboot, buehne=buehne,
             n_blasewitz=ortsschild('Blasewitz'), n_pillnitz=ortsschild('Pillnitz'), n_radebeul=ortsschild('Radebeul'), n_loschwitz=ortsschild('Loschwitz'), kaigelaender=kaigelaender, torpfosten=torpfosten, stele=stele,
             papierkorb=papierkorb, fahrplantafel=fahrplantafel, steinbank=steinbank, anker=anker, **{'z%d' % i: ziffer(str(i)) for i in range(10)}, **{'w%d' % i: ziffer(str(i), WEISS) for i in range(10)})

if __name__ == '__main__':
    a = sys.argv[1:]; arg = lambda n: a[a.index(n) + 1] if n in a else None; g = Glb(0.0); alle = {}; summe = [0, 0, 0]
    for name, f in TEILE.items():
        flach = name[0] in 'zn' and '_' in name[:2] or (name[0] in 'zw' and len(name) == 2); verd = None
        for l in (0, 1) if flach else (0, 1, 2):
            s = f(l)
            if verd is None and not flach: verd = Verdeckung([s.k])
            r = dict(koerper=B.fertig(s.k, verd, [1.5, 4.0, 0][l] if not flach else 0), fein=B.fertig(s.f, None, 0), glas=None); g.knoten('%s_L%d' % (name, l), r); alle[name, l] = dict(s=s, r=r, rad=None, esse=None); z = sum(len(v['F']) for v in r.values() if v); summe[l] += z; print(name, l, z, flush=True)
    print('Dreiecke', summe)
    if arg('--aus'):
        p = os.path.join(arg('--aus'), 'anleger.glb'); g.schreibe(p); print('%.2f MB' % (os.path.getsize(p) / 1e6))
        if not os.path.exists(p + '.import'): open(p + '.import', 'w').write(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_vorlage.txt')).read().replace('@', 'anleger'))
    if arg('--bild'):
        for x in json.load(open(arg('--bild'))):
            r = {}
            for art in ('koerper', 'fein'):
                st = []
                for name, o in x['teile']:
                    q = alle[name, x.get('stufe', 0)]['r'][art]
                    if q: q = dict(q); q['P'] = q['P'] * (o[3] if len(o) > 3 else 1) + A(o[:3], float); st.append(q)
                if st: v = np.cumsum([0] + [len(q['P']) for q in st]); r[art] = {k: np.concatenate([q[k] for q in st]) for k in st[0] if k != 'F'}; r[art]['F'] = np.concatenate([q['F'] + v[i] for i, q in enumerate(st)])
                else: r[art] = None
            B.ansicht(dict(s=alle['ponton', 0]['s'], r=dict(glas=None, **r), rad=None, esse=None), x['ziel'], x['kam'], x['b'], x['h'])
