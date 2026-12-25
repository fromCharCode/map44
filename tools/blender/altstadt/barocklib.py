"""Bürgerhäuser am Neumarkt: Bauglieder der wieder aufgebauten Barockfronten (Rampische Straße, Salzgasse, An der Frauenkirche).

Jedes Haus steht auf einer eigenen Wand (s von links nach rechts, von außen gesehen, d nach außen, y Meter über der Spielnull) und wird
aus wenigen Angaben zusammengesetzt: Achsen, Geschosshöhen, Schmuck je Achse, Erdgeschossöffnungen, Dachprofil. Die Maße stammen aus
entzerrten Frontalfotos, Traufen und Firste aus dem Oberflächenmodell. t zählt die Tiefe hinter der Front.
"""
import math
import numpy as np
import lmlib
from lmlib import *
from stadtlib import *
import kurlaender as ku
from kurlaender import _r, flaeche
from taschenlib import figur, leiste
from coselpalais import kopfgaube

WE, HB, HW = 'PutzKur', 'FensterBraun', 'SprosseWeiss'             # helle Gliederung, dunkles und weißes Fensterholz
KW, KP, KG, KT = dict(age=.13, ash=0), dict(age=.17, ash=0), dict(age=.30, ash=0), dict(age=.44, ash=0)
FUSS, WEG = .0, 1.05                                               # Unterkante der Wände, Gehweg



def first(g, a, b, mat='Biber'):
    """Firstziegel oder Gratziegel von a nach b, in der Farbe der Dachdeckung"""
    a, b = np.array(a, float), np.array(b, float)
    if lmlib.FLACH:                                                # die Dachflächen treffen sich ohnehin
        return
    n = 1 if lmlib.GROB else max(4, int(np.linalg.norm(b - a) / .36))
    P = a + (b - a) * np.linspace(0, 1, n + 1)[:, None]
    g.tube(mat, [(p[0], p[1] + .01, p[2]) for p in P], list(np.where(np.arange(n + 1) % 2 == 0, .125, .105)), 6, age=.45, ash=0)


# ---------------------------------------------------------------- geknickte Fronten
def knicke(w, s0, s1):
    """Abschnitte zwischen s0 und s1, an den Knicken der Wand geteilt"""
    B = [s0] + [float(c) for c in w.c[1:-1] if s0 + .01 < c < s1 - .01 and not w.glatt] + [s1]
    return list(zip(B, B[1:]))


def zugleiste(g, mat, w, s0, s1, d, prof, caps=True, **k):
    """waagerechtes Profil vor der Wand, an den Knicken auf Gehrung"""
    if len(knicke(w, s0, s1)) > 1:
        g.sweep(mat, w.teil(s0, s1), [(x + d, y) for x, y in prof], caps=caps, **k)
    else:
        g.sweep(mat, [(s0, d), (s1, d)], prof, w=w, caps=caps, **k)


def bandzug(g, w, s0, s1, y0, y1, d0, d1, mat=WE, k=KP):
    """Platte oder Band vor der Wand, folgt den Knicken; mit Unter- und Oberseite"""
    zugleiste(g, mat, w, s0, s1, 0, [(d0, y0), (d1, y0), (d1, y1), (d0, y1)], smooth=False, **k)


def wandzug(g, w, s0, s1, y0, y1, ops, **k):
    """Lochwand, an den Knicken geteilt"""
    for a, e in knicke(w, s0, s1):
        lochwand(g, w, a, e, y0, y1, [o for o in ops if a < o.c < e], **k)


def rahmenfeld(g, w, s, br, y0, y1, d=0.0, mat='PutzCreme', rand=WE, f=.10):
    """Putzfeld mit hellem Rahmen zwischen zwei Fenstern"""
    if y1 - y0 > .2:
        flaeche(g, w, s - br / 2, s + br / 2, y0, y1, d, d + .03, KP, 'flrtb', rand)
    if y1 - y0 > .45:
        flaeche(g, w, s - br / 2 + f, s + br / 2 - f, y0 + f, y1 - f, d + .03, d + .038, KP, 'f', mat)


def putzquader(g, w, ops, s0, s1, y0, y1, step, mat, d=0.0, fuge=.035, vor=.022):
    """waagerecht genuteter Sockelputz zwischen den Öffnungen"""
    vorher, g.grp = g.grp, 'nah'
    E = [s0] + [q for o in sorted(ops, key=lambda o: o.c) for q in (o.a, o.b)] + [s1]
    n = max(1, round((y1 - y0) / step))
    for a, e in zip(E[::2], E[1::2]):
        for u, v in knicke(w, a, e) if e - a > .06 else []:
            for i in range(n):
                y = y0 + (y1 - y0) * i / n
                flaeche(g, w, u, v, y, y + (y1 - y0) / n - fuge, d, d + vor, KP, 'ftb', mat)
    g.grp = vorher


# Zierteile: halbe Breite, Unterkante, Oberkante im Maßstab 1
ORN = {'ta_kart': (.70, -.10, .92), 'ta_kart_muschel': (.72, -.08, 1.14), 'ta_kart_portal': (.70, -.10, 1.16), 'ta_maske_a': (.60, -.06, .64), 'ta_maske_b': (.60, -.06, .64),
       'ta_muschel': (.54, -.03, .28), 'ta_ranke': (.84, -.12, .48), 'jo_kart': (.44, -.02, 1.02), 'jo_palmette': (.58, -.02, 1.02), 'jo_gehaenge': (.86, -.02, 1.02),
       'jo_medgehaenge': (.72, -.06, 1.02), 'lh_muschel': (1.02, -.16, .74), 'co_bluetenkart': (.70, -.02, .66), 'co_quer_m': (.72, -.01, 1.01), 'co_quer_l': (.72, -.01, 1.01),
       'co_quer_r': (.72, -.01, 1.01), 'co_hoch_l': (.52, -.01, 1.01), 'co_hoch_r': (.52, -.01, 1.01), 'co_hoch_m': (.52, -.01, 1.01), 'ta_feston_t': (.50, -.36, .06),
       'ta_feston_b': (.50, -.36, .08), 'ta_blumen': (.29, -.02, 1.74), 'ta_schild': (.29, -.02, 1.74), 'ta_rund': (.50, -.02, 1.32), 'ta_frieztuch': (.47, -.40, .05),
       'ta_konsole': (.24, -.03, .84), 'ta_kopfkons': (.26, -.03, .84), 'ta_vase': (.30, -.01, 1.13)}


def zier(g, w, name, s, y0, y1, d=0.0, br=None, mat=WE):
    """Zierteil in die Höhe y0 bis y1 einpassen, höchstens br breit"""
    b, u, o = ORN[name]
    k = (y1 - y0) / (o - u)
    if br:
        k = min(k, br / (2 * b))
    figur(g, name, w, s, (y0 + y1) / 2 - k * (u + o) / 2, d, k, mat)


# ---------------------------------------------------------------- Fenster und ihr Schmuck
def vorn_(w, s):
    """Blickrichtung der Wand an der Stelle s, auch an Knicken und Rundungen richtig"""
    n = w.at(np.array([float(s)]))[1][0]
    return (float(n[0]), 0, float(n[1]))


def fenster(g, w, s, br, y0, y1, d=0.0, art='glatt', holz=HB, raum=3, mat=WE, fas=.15, bogen=0.0, reihen=(3, 2), spal=4, quer=.57, vorn=.035, tief=.17):
    """Kreuzstockfenster. art 'glatt' = flacher Putzrahmen auf allen vier Seiten, 'profil' = vortretendes Gewände, 'ohne' = nur Laibung"""
    o = ku.stock(g, w, s, br, y0, y1, d, kind='seg' if bogen else 'rect', rise=bogen or None, tief=tief, fas=fas if art == 'profil' else 0, vorn=.065, spal=spal, reihen=reihen,
                 quer=y0 + (y1 - y0) * quer, raum=raum, bank=True, rahmen=.05, holz=holz, mat=mat, kp=KP)
    if art == 'glatt':
        b = br / 2
        for q in (-1, 1):
            flaeche(g, w, *sorted((s + q * b, s + q * (b + fas))), y0 - fas, y1 + fas, d, d + vorn, KP, 'flrtb', mat)
        flaeche(g, w, s - b, s + b, y0 - fas, y0, d, d + vorn, KP, 'ftb', mat)
        if bogen:
            S = np.linspace(s - b, s + b, 7)
            for u, v in zip(S, S[1:]):
                g.poly(mat, [_r(w, x, y, d + vorn) for x, y in ((u, float(o.hi(u))), (u, y1 + fas), (v, y1 + fas), (v, float(o.hi(v))))], n=vorn_(w, s), **KP)
        else:
            flaeche(g, w, s - b, s + b, y1, y1 + fas, d, d + vorn, KP, 'ftb', mat)
    return o


def zug(P, art, s, b, y, h, n=9):
    """hängt an den Gesimszug P eine Verdachung der halben Breite b um die Achse s an, Fuß y, Stich h"""
    if art == 'seg':
        X = np.linspace(-1, 1, n)
        P += [(s + b * x, y + h * (1 - x * x)) for x in X]
    elif art == 'giebel':
        P += [(s - b, y), (s, y + h), (s + b, y)]
    elif art == 'kiel':
        K = [(-1, 0), (-.72, .10), (-.45, .36), (-.22, .55), (0, 1), (.22, .55), (.45, .36), (.72, .10), (1, 0)]
        P += [(s + b * x, y + h * z) for x, z in K]
    elif art == 'schweif':                                         # flache Schultern, gewölbte Mitte
        K = [(-1, .10), (-.80, 0), (-.62, .08), (-.45, .55), (-.22, .90), (0, 1), (.22, .90), (.45, .55), (.62, .08), (.80, 0), (1, .10)]
        P += [(s + b * x, y + h * z) for x, z in K]
    else:
        P += [(s - b, y), (s + b, y)]
    return P


def gesimszug(g, w, P, aus=.26, k=.62, d=0.0, mat=WE, blech='Zink'):
    """Gesims, das in der Wandebene dem Zug P folgt (Oberkante)"""
    P = [P[0]] + [q for p, q in zip(P, P[1:]) if math.dist(p, q) > 1e-3]
    g.sweep(mat, P, [(0, d), (0, d + aus), (-.05 * k, d + aus), (-.08 * k, d + aus * .85), (-.15 * k, d + aus * .82), (-.17 * k, d + aus * .38), (-.23 * k, d + aus * .22), (-.27 * k, d)], w=w, plane='v', caps=True, **KG)
    if blech:
        g.sweep(blech, P, [(0, d), (.018, d), (.018, d + aus + .018), (0, d + aus + .018)], w=w, plane='v', caps=True, **N0)


def verdachung(g, w, s, br, y1, art, orn, h=1.0, b=None, aus=.26, d=0.0, mat=WE, stich=None, k=.62):
    """Fensterbekrönung über dem Sturz y1: Architravleiste, Zierteil, Dachgesims; h = Höhe vom Sturz bis zum Scheitel"""
    b = b or br / 2 + .33
    stich = stich if stich is not None else {'seg': .30, 'giebel': .34, 'kiel': .42, 'schweif': .36}.get(art, 0)
    leiste(g, w, s - br / 2 - .20, s + br / 2 + .20, y1 + .13, y1 + .27, .10, d, mat, KP)
    if art:
        gesimszug(g, w, zug([], art, s, b, y1 + h - stich, stich), aus, k, d, mat)
        for q in (-1, 1):                                          # schmale Rücklage trägt die Enden
            x = s + q * (br / 2 + .10)
            flaeche(g, w, x - .09, x + .09, y1 + .27, y1 + h - stich - .10, d, d + .05, KP, 'flr', mat)
    if orn:
        zier(g, w, orn, s, y1 + .20, y1 + h - (.12 if art else 0), d + .02, br + .42, mat)


def sohlbank(g, w, s, br, y0, d=0.0, mat=WE, tief=.42, schuerze=True):
    """vortretende Sohlbank auf zwei Konsolen mit Tropfen, darunter eine geschweifte Schürze"""
    e = br / 2 + .26
    g.sweep(mat, [(s - e, d), (s + e, d)], [(0, y0 - .20), (.03, y0 - .19), (.06, y0 - .11), (.12, y0 - .08), (.14, y0 - .02), (.14, y0), (0, y0 + .012)], w=w, caps=True, **KG)
    for q in (-1, 1):
        x = s + q * (br / 2 + .10)
        flaeche(g, w, x - .085, x + .085, y0 - .38, y0 - .19, d, d + .085, KP, 'flrb', mat)
        vor, g.grp = g.grp, 'nah'
        for i in (-1, 0, 1):
            g.scheibe(w, x + i * .055, y0 - .41, [(.024, d), (.024, d + .05), (0, d + .065)], 6, mat, sq=(1, 1.5), **KP)
        g.grp = vor
    if schuerze:
        b = br / 2 - .02
        flaeche(g, w, s - b, s + b, y0 - tief + .09, y0 - .19, d, d + .03, KP, 'flr', mat)
        flaeche(g, w, s - b * .62, s + b * .62, y0 - tief, y0 - tief + .09, d, d + .03, KP, 'flrb', mat)


def spiegel(g, w, s, br, y0, y1, d=0.0, mat=WE, c=.10, vor=.025):
    """Putzspiegel mit eingezogenen Ecken"""
    b = br / 2
    if y1 - y0 < .5 or c <= 0:
        flaeche(g, w, s - b, s + b, y0, y1, d, d + vor, KP, 'flrtb', mat)
        return
    flaeche(g, w, s - b + c, s + b - c, y0, y1, d, d + vor, KP, 'ftb', mat)
    for q in (-1, 1):
        flaeche(g, w, *sorted((s + q * (b - c), s + q * b)), y0 + c, y1 - c, d, d + vor, KP, 'flrtb', mat)


def lisene(g, w, s0, s1, y0, y1, d=0.0, mat=WE, vor=.045, orn=None, oh=1.7, kapitell=False):
    """Wandvorlage an der Hauskante, oben mit Gehänge oder Blattkapitell"""
    flaeche(g, w, s0, s1, y0, y1, d, d + vor, KP, 'flr', mat)
    m = (s0 + s1) / 2
    if orn:
        zier(g, w, orn, m, y1 - oh - .1, y1 - .08, d + vor, (s1 - s0) * 1.5, mat)
    if kapitell:
        b, y = (s1 - s0) / 2, y1 - .02
        flaeche(g, w, m - b - .05, m + b + .05, y - .09, y, d, d + vor + .10, KG, 'flrtb', mat)
        flaeche(g, w, m - b - .02, m + b + .02, y - .50, y - .44, d, d + vor + .04, KG, 'flrtb', mat)
        n = 3 if b > .2 else 2
        for i in range(n):
            x = m - b + 2 * b * (i + .5) / n
            g.scheibe(w, x, y - .27, [(b / n * 1.05, d + vor - .01), (b / n * .75, d + vor + .07), (b / n * .3, d + vor + .045), (0, d + vor + .08)], 8, mat, sq=(1, 1.6 * .13 / (b / n) if b / n > .13 else 1.4), **KP)


# ---------------------------------------------------------------- Erdgeschoss
def erdgeschoss(g, w, L, liste, yg, mat, d=0.0, rahmen=WE, sockel='SteinHell', holz=HB, sh=None, s0=0.0, fuss=None, weg=None):
    """Ladenzone. liste = (Art, Achse, Breite, Oberkante[, Stich]): f Fenster, b bodentiefes Schaufenster, g Glastür, h Holztür, r Holztür mit Oberlicht
    und eigener Rahmung, - Holztür ohne Rahmen, x offene Laibung ohne Rahmen (Einbau folgt im Modul)"""
    ops = []
    boden = weg or (lambda s: WEG)                                 # Gehweg darf entlang der Front fallen
    tief_ = min(boden(s0), boden(L))
    fuss, sh = tief_ - 1.05 if fuss is None else fuss, max(boden(s0), boden(L)) + .40 if sh is None else sh
    for a, s, br, y1, *r in liste:
        st = r[0] if r else 0.0
        WEG_ = boden(s)
        if a in 'fbg':
            y0 = {'f': 1.72, 'b': max(WEG_ + .31, sh - .08), 'g': WEG_ + .05}[a]
            o = fenster(g, w, s, br, y0, y1, d, 'ohne', holz, 4, rahmen or mat, bogen=st, spal=2 if a == 'g' or br < .9 else 4, reihen=(1, 1) if a != 'f' else (2, 2), quer=.70 if a != 'f' else .60, tief=.24)
            u = y0 if a == 'f' else WEG_ - .3
        else:
            o = Op(s, br, WEG_ - .25, y1 - st, 'seg' if st else 'rect', st or None)
            yk = y1 - .62
            g.fenster(w, o, .60 if a == 'x' else .30, d=d, frame=None, mat=rahmen or mat, glas=None, **KP)
            if a != 'x':
                tuer(g, w, s, br - .04, WEG_ + .04, yk, d - .30, 2 if br > 1.05 else 1, 3, 'TuerHolz')
                g.raum = 2
                S_ = o.ss(w.ds)
                g.between(w, S_, np.full(len(S_), yk), o.hi(S_), d - .27, 'GlasHaus', age=0, ash=0)
                g.raum = 0
                g.box(w, s - br / 2, s + br / 2, yk - .05, yk + .05, d - .30, d - .20, 'TuerHolz', faces='ftb', **N0)
                for q in (-.17, .17):
                    g.box(w, s + q * br - .02, s + q * br + .02, yk, float(o.hi(s + q * br)), d - .27, d - .23, 'TuerHolz', faces='flr', **N0)
            u = WEG_ - .3
        ops.append(o)
        if rahmen and a not in '-x':                                    # Gewände mit leicht vortretendem Rahmen, bei Bögen mit Schlussstein
            f, b = .17, br / 2
            fl = lambda *q: flaeche(g, w, *q[:4], d, d + .045, KP, q[4], rahmen)
            for q in (-1, 1):
                fl(*sorted((s + q * b, s + q * (b + f))), u - (f if a == 'f' else 0), y1 + f, 'flrt')
            if a == 'f':
                fl(s - b, s + b, u - f, u, 'ftb')
            X = np.linspace(s - b, s + b, 7 if st else 2)
            for p, q in zip(X, X[1:]):
                g.poly(rahmen, [_r(w, x, y, d + .045) for x, y in ((p, float(o.hi(p))), (p, y1 + f), (q, y1 + f), (q, float(o.hi(q))))], n=(w.n[0][0], 0, w.n[0][1]), **KP)
            wangen(g, w, s - b, s + b, y1, y1 + f, d, d + .045, rahmen, faces='t', **KP)
            if st:
                schlussstein(g, w, s, y1 - .02, y1 + f + .07, .30, .20, .10, .3, rahmen, d)
    wandzug(g, w, s0, L, fuss, yg - .20, ops, d=d, mat=mat, **KW)
    if sockel:
        E = [s0] + [e for o in sorted(ops, key=lambda o: o.c) if o.y0 < sh + .1 for e in (o.a - (.17 if rahmen else 0), o.b + (.17 if rahmen else 0))] + [L]
        for a, b in zip(E[::2], E[1::2]):
            if b - a > .03:
                for u, v in knicke(w, a, b):
                    flaeche(g, w, u, v, fuss, sh, d - .02, d + .055, KT, 'flrt', sockel)
    return ops


def gurt(g, w, s0, s1, y, d=0.0, mat=WE, hoch=.36, aus=.20):
    """Gurtgesims, y = Oberkante"""
    zugleiste(g, mat, w, s0, s1, d, [(0, y - hoch), (.045, y - hoch + .02), (.06, y - hoch * .72), (aus * .70, y - hoch * .52), (aus * .78, y - hoch * .22), (aus, y - hoch * .12), (aus, y - .01), (0, y + .035)], **KG)
    zugleiste(g, 'Zink', w, s0, s1, d, [(aus + .012, y - .02), (aus + .012, y + .004), (0, y + .045)], False, **N0)


def traufe(g, w, s0, s1, y, d=0.0, mat=WE, hoch=.80, aus=.42, zahn=False, rinne=True):
    """Hauptgesims mit Architrav und Rinne, y = Oberkante des Gesimses"""
    z = lambda f: y - hoch * f
    zugleiste(g, mat, w, s0, s1, d, [(0, z(1)), (.04, z(.98)), (.05, z(.80)), (.085, z(.78)), (.085, z(.74)), (.02, z(.72)), (.02, z(.50)), (.09, z(.45)), (.11, z(.36)), (aus * .62, z(.32)), (aus * .64, z(.22)),
                                       (aus * .78, z(.17)), (aus * .96, z(.05)), (aus, z(0)), (0, y + .02)], **KG)
    if zahn:
        vor, g.grp = g.grp, 'nah'
        n = int((s1 - s0) / .24)
        for i in range(n):
            x = s0 + (s1 - s0) * (i + .5) / n
            flaeche(g, w, x - .06, x + .06, z(.45), z(.33), d + .08, d + .20, KG, 'flrb', mat)
        g.grp = vor
    if rinne:
        zugleiste(g, 'Zink', w, s0, s1, d, [(aus - .03, y - .01), (aus + .07, y - .01), (aus + .13, y + .05), (aus + .14, y + .13), (aus + .11, y + .13), (aus + .06, y + .05), (aus - .03, y + .07)], **N0)


# ---------------------------------------------------------------- Dach
def dachflaeche(g, a0, a1, b0, b1, mat='Biber', m=4, alt=.34):
    a0, a1, b0, b1 = [np.array(p, float) for p in (a0, a1, b0, b1)]
    L, H = max(np.linalg.norm(a1 - a0), np.linalg.norm(b1 - b0)), np.linalg.norm((b0 + b1 - a0 - a1) / 2)
    n = max(1, int(math.ceil(L / (14 if lmlib.FLACH else 5 if lmlib.GROB else 2.4))))
    m = 1 if lmlib.FLACH else min(m, 2) if lmlib.GROB else m
    u, v = np.linspace(0, 1, n + 1)[:, None, None], np.linspace(0, 1, m + 1)[None, :, None]
    V = (a0 * (1 - u) + a1 * u) * (1 - v) + (b0 * (1 - u) + b1 * u) * v
    nn = np.cross(a1 - a0, b0 - a0) if np.linalg.norm(a1 - a0) > .01 else np.cross(b1 - b0, b0 - a0)
    nn = nn / np.linalg.norm(nn) * (1 if nn[1] > 0 else -1)
    g.grid(mat, V, np.broadcast_to(nn, V.shape), np.stack(np.meshgrid(np.linspace(0, L, n + 1), np.linspace(0, H, m + 1), indexing='ij'), -1), age=alt, ash=1.0)


class Profil:
    """Dachquerschnitt als Punkte (t, y) von der Traufe über Knick und First nach hinten"""

    def __init__(self, *P):
        self.P = list(P)
        self.f = max(range(len(P)), key=lambda i: P[i][1])         # First
        self.T, self.Y = zip(*P[:self.f + 1])

    def y(self, t):
        return float(np.interp(t, self.T, self.Y))

    def t(self, y):
        return float(np.interp(y, self.Y, self.T))


def dach(g, w, s0, s1, pr, mat='Biber', rechts=None, links=None):
    """Dachflächen über s0 bis s1; links/rechts(t) = Grundrisslinie, wenn das Dach schräg endet (Kehle oder Grat)"""
    l, r = links or (lambda t: s0), rechts or (lambda t: s1)
    for (t0, y0), (t1, y1) in zip(pr.P, pr.P[1:]):
        dachflaeche(g, _r(w, l(t0), y0, -t0), _r(w, r(t0), y0, -t0), _r(w, l(t1), y1, -t1), _r(w, r(t1), y1, -t1), mat, 1 if abs(y1 - y0) < 1 else 4)
    t, y = pr.P[pr.f]
    if mat.startswith('Biber') and pr.f < len(pr.P) - 1:
        first(g, _r(w, l(t), y + .02, -t), _r(w, r(t), y + .02, -t), mat)
    if pr.f > 1 and not lmlib.FLACH:                               # Blechstreifen am Knick
        t, y = pr.P[1]
        g.sweep('Zink', [(l(t), -t), (r(t), -t)], [(.055, y - .05), (.05, y + .015), (-.03, y + .05)], w=w, caps=False, **N0)


def dachzug(g, w, pr, mat='Biber'):
    """Dach über einer geknickten Front: je Abschnitt eine Fläche, an den Knicken auf Gehrung"""
    V = [Wand([w.xz(a), w.xz(b)]) for a, b in zip(w.c, w.c[1:])]
    for i, v in enumerate(V):
        dach(g, v, 0, v.L, pr, mat, links=(lambda t, v=v, u=V[i - 1]: schnitt_s(v, u, t)) if i else None, rechts=(lambda t, v=v, u=V[(i + 1) % len(V)]: schnitt_s(v, u, t)) if i < len(V) - 1 else None)
        if i and V[i - 1].t[0] @ v.t[0] < .97:                     # Gratziegel an den Hausecken
            Q = [_r(v, schnitt_s(v, V[i - 1], t), y + .02, -t) for t, y in pr.P[:pr.f + 1]]
            for a, b in zip(Q, Q[1:]):
                first(g, a, b, mat)


def dachrund(g, w, pr, mat='Biber', s0=0.0, s1=None):
    """Dach über einer gerundeten Front: die Flächen folgen der gekrümmten Wand"""
    s1 = w.L if s1 is None else s1
    S = np.linspace(s0, s1, max(4, int((s1 - s0) / (4 if lmlib.FLACH else 2.2 if lmlib.GROB else 1.1))) + 1)
    for (t0, y0), (t1, y1) in zip(pr.P, pr.P[1:]):
        m = 1 if abs(y1 - y0) < 1 or lmlib.GROB else 3
        F = np.linspace(0, 1, m + 1)
        V = np.array([[_r(w, float(s), y0 + (y1 - y0) * f, -(t0 + (t1 - t0) * f)) for f in F] for s in S])
        k = math.hypot(t1 - t0, y1 - y0)
        N = np.array([[(w.at(np.array([s]))[1][0][0] * (y1 - y0) / k, (t1 - t0) / k, w.at(np.array([s]))[1][0][1] * (y1 - y0) / k) for f in F] for s in S])
        g.grid(mat, V, N, np.stack(np.meshgrid(S, F * k, indexing='ij'), -1), age=.34, ash=1.0)
    t, y = pr.P[pr.f]
    for a, b in zip(S, S[1:]):
        if pr.f < len(pr.P) - 1:
            first(g, _r(w, float(a), y + .02, -t), _r(w, float(b), y + .02, -t), mat)


def brandwand(g, w, s, pr, h=.30, b=.28, mat=WE, oben='Biber', unten=.4):
    """Brandgiebel zwischen zwei Häusern: folgt dem Dachprofil, steht h darüber, deckt auch den Höhenunterschied zum niedrigeren Nachbarn"""
    P = [(t, y) for t, y in pr.P]
    P[0] = (P[0][0] + .25, P[0][1] + .15)
    T = np.array([w.t[0][0], 0, w.t[0][1]])
    for (t0, y0), (t1, y1) in zip(P, P[1:]):
        a, e = s - b / 2, s + b / 2
        k = np.array([(t1 - t0), (y1 - y0)]) / math.hypot(t1 - t0, y1 - y0)
        N = np.array([w.n[0][0], 0, w.n[0][1]]) * k[1] + np.array([0, k[0], 0])
        g.poly(oben, [_r(w, x, y + h, -t) for x, t, y in ((a, t0, y0), (e, t0, y0), (e, t1, y1), (a, t1, y1))], n=tuple(N), age=.4, ash=0)
        for q, x in ((-1, a), (1, e)):
            g.poly(mat, [_r(w, x, y, -t) for t, y in ((t0, y0 - unten), (t0, y0 + h), (t1, y1 + h), (t1, y1 - unten))], n=tuple(T * q), **KW)
    (t0, y0), (t1, y1) = P[0], P[-1]
    for t, y, q in ((t0, y0, 1), (t1, y1, -1)):
        g.poly(mat, [_r(w, x, z, -t) for x, z in ((s - b / 2, y - unten), (s - b / 2, y + h), (s + b / 2, y + h), (s + b / 2, y - unten))], n=(w.n[0][0] * q, 0, w.n[0][1] * q), **KW)


def bandgaube(g, w, s, n, br, h, yb, pr, mat=WE, holz=HB, neig=.36, teil=.16, dachmat='Biber', spal=2, rand=.14, sturz=.14, vor=.05, gewinn=.95):
    """Schleppgaube mit n Fenstern der Breite br nebeneinander, yb = Fensterbank; das flache Dach läuft in die Dachfläche aus"""
    B = n * br + (n - 1) * teil + 2 * rand
    t0 = pr.t(yb - .10) - vor
    d, a, e, yt = -t0, s - B / 2, s + B / 2, yb + h + sturz
    ops = []
    for i in range(n):
        x = a + rand + br / 2 + i * (br + teil)
        g.raum = 3
        o = Op(x, br, yb, yb + h)
        g.fenster(w, o, .09, d=d, frame=None, mat=mat, cols=2, rows=1, bar=.035, rahmen=.045, glas='GlasHaus', holz=holz, **KP)
        g.raum = 0
        if h > .55:
            ku.verglast(g, w, o, d - .07, spal, [], yb + h * .5, .025, holz)
        ops.append(o)
    g.panel(w, a, e, yb - .35, yt, ops, d, mat, **KP)
    g.box(w, a - .02, e + .02, yb - .06, yb, d, d + .07, 'Zink', faces='flrtb', **N0)
    ob = lambda t: yt + .05 + neig * (t - t0)                      # Pultdach bis zum Schnitt mit der Hauptfläche
    t1 = t0
    while pr.y(t1) < ob(t1) and t1 < pr.T[-1]:
        t1 += .02
    T = [t0] + [t for t in pr.T if t0 < t < t1] + [t1]
    for q, x in ((-1, a), (1, e)):
        g.poly(mat if h > .55 else 'Zink', [_r(w, x, yb - .35, d), _r(w, x, ob(t0), d), _r(w, x, ob(t1), -t1)] + [_r(w, x, pr.y(t) - .12, -t) for t in T[::-1]], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
    u = .16
    dachflaeche(g, _r(w, a - .10, ob(t0 - u) + .03, d + u), _r(w, e + .10, ob(t0 - u) + .03, d + u), _r(w, a - .10, ob(t1) + .03, -t1), _r(w, e + .10, ob(t1) + .03, -t1), dachmat, 2)
    g.box(w, a - .10, e + .10, ob(t0 - u) - .06, ob(t0 - u) + .028, d, d + u, mat, faces='flrb', **KG)
    g.sweep('Zink', [(a - .12, d + u), (e + .12, d + u)], [(0, ob(t0 - u) - .01), (.06, ob(t0 - u) - .02), (.09, ob(t0 - u) + .05), (.07, ob(t0 - u) + .05), (.05, ob(t0 - u) + .01), (0, ob(t0 - u) + .03)], w=w, caps=True, **N0)


def kamin(g, w, s, t, y0, y1, la=.45, lb=.36, mat=WE):
    """geputzter Schornstein mit Kopfgesims und Haube"""
    P = [w.xz(s - la, -t - lb), w.xz(s + la, -t - lb), w.xz(s + la, -t + lb), w.xz(s - la, -t + lb)]
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep('Zink', P, [(.03, y0), (.03, y1 - 1.35), (0, y1 - 1.30)], closed=True, **N0)
    g.sweep(mat, P, [(0, y1 - 1.35), (0, y1 - .36), (.05, y1 - .32), (.08, y1 - .22), (.12, y1 - .17), (.12, y1 - .06), (-.05, y1 - .02)], closed=True, **KT)
    g.sweep('Zink', P, [(-.12, y1 - .05), (-.12, y1 + .16), (.04, y1 + .18), (.04, y1 + .22), (-.20, y1 + .32)], closed=True, **N0)
    g.poly('Zink', [(x, y1 + .31, z) for x, z in P], n=(0, 1, 0), **N0)


def kastengaube(g, w, s, br, h, yb, pr, mat='BlechDunkel', holz='RahmenGrau', vor=.18, rand=.16):
    """kantige Blechgaube der Neubauten mit französischem Fenster"""
    t0 = pr.t(yb) - vor
    d, a, e, yt = -t0, s - br / 2 - rand, s + br / 2 + rand, yb + h + .18
    o = Op(s, br, yb, yb + h)
    g.raum = 3
    g.fenster(w, o, .16, d=d, frame=None, mat=mat, cols=2, rows=1, bar=.05, rahmen=.05, glas='GlasHaus', holz=holz, **N0)
    g.raum = 0
    g.panel(w, a, e, yb - .30, yt, [o], d, mat, **N0)
    t1 = min(pr.t(yt), pr.T[-1]) + .05
    T = [t for t in pr.T if t0 < t < t1]
    for q, x in ((-1, a), (1, e)):
        g.poly(mat, [_r(w, x, yb - .30, d), _r(w, x, yt, d), _r(w, x, yt + .02, -t1)] + [_r(w, x, pr.y(t) - .1, -t) for t in [t1] + T[::-1] + [t0]], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    g.poly(mat, [_r(w, a, yt, d), _r(w, e, yt, d), _r(w, e, yt + .02, -t1), _r(w, a, yt + .02, -t1)], n=(0, 1, 0), **N0)


# ---------------------------------------------------------------- Erker
def erkerwand(w, s, b, t, sch=0.0):
    """Grundriss des Erkers als eigene Wand: linke Wange, Front, rechte Wange; sch = Einzug der Front (abgeschrägte Wangen)"""
    return Wand([w.xz(s - b / 2, -.02), w.xz(s - b / 2 + sch, t), w.xz(s + b / 2 - sch, t), w.xz(s + b / 2, -.02)])


def konsole(g, w, s, b, t, y0, y1, mat=WE, rippen=0, sch=0.0):
    """geschwungene Konsole unter dem Erker, läuft nach unten an die Wand zurück"""
    e = erkerwand(w, s, b, t, sch)
    P = [tuple(p) for p in e.p]
    H = y1 - y0
    K = [(0, 1), (0, .88), (-.06, .84), (-.10, .70), (-.22, .50), (-.42, .32), (-.62, .16), (-.80, .05), (-.86, 0)]
    g.sweep(mat, P, [(t * o, y0 + H * f) for o, f in K][::-1], caps=False, **KG)
    if rippen:
        vor, g.grp = g.grp, 'nah'
        for i in range(rippen):
            u = (i + .5) / rippen * 2 - 1
            g.tube(mat, [_r(w, s + u * (b / 2 + t * o) * .98, y0 + H * f, max(.02, t * (1 + o)) + .012) for o, f in K[2:]], [.055 * (1 + o * .7) for o, _ in K[2:]], 6, **KP)
        g.grp = vor


def erker(g, w, s, b, t, stufen, yk, mat=WE, wand=WE, holz=HB, br=None, bs=.40, spitze=None, art='rect', saeulen=False, felder=None, rippen=0, tiefe_k=.9, sch=0.0, gesims=.55, aus=.20):
    """Kastenerker. stufen = [(Unterkante, Fenster unten, Fenster oben, Oberkante)], yk = Unterkante der Konsole;
    spitze: None, ('dach', Höhe) oder ('balkon', Höhe der Brüstung). felder = Zierteil je Brüstungsfeld"""
    e = erkerwand(w, s, b, t, sch)
    c1, c2, L = float(e.c[1]), float(e.c[2]), e.L
    br = br or (c2 - c1) - .46
    m = (c1 + c2) / 2
    yu = stufen[0][0]
    konsole(g, w, s, b, t, yk, yu, mat, rippen, sch)
    P = [tuple(p) for p in e.p]
    for i, (u, f0, f1, o) in enumerate(stufen):
        ops = []
        kind = {'kiel2': 'rect'}.get(art, art)
        g.raum = 3
        rise = .16 if kind == 'seg' else 0
        ops.append(ku.stock(g, e, m, br, f0, f1, 0, kind='seg' if rise else 'rect', rise=rise or None, tief=.12, fas=0, spal=4, reihen=(3, 2), quer=f0 + (f1 - f0) * .57, raum=3, bank=True, rahmen=.05, holz=holz, mat=mat, kp=KP))
        for a, z in ((0, c1), (c2, L)):
            if z - a > .5:
                ops.append(ku.stock(g, e, (a + z) / 2 + (.02 if a == 0 else -.02), min(bs, (z - a) - .24), f0, f1, 0, tief=.12, fas=0, spal=2, reihen=(3, 2), quer=f0 + (f1 - f0) * .57, raum=3, bank=True, rahmen=.045, holz=holz, mat=mat, kp=KP))
        lochwand(g, e, 0, L, u, o - .02, ops, mat=wand, **KP)
        if art == 'kiel2':                                         # zwei kleine Bögen als Fensterkopf
            for q in (-1, 1):
                X = np.linspace(0, br / 2, 7)
                for p, z in zip(X, X[1:]):
                    f = lambda x: f1 - .16 * abs(x / (br / 2) * 2 - 1) ** 2.2
                    g.poly(mat, [_r(e, m + q * x, y, .012) for x, y in ((p, f(p)), (p, f1 + .02), (z, f1 + .02), (z, f(z)))], n=(e.n[1][0] if len(e.n) > 1 else e.n[0][0], 0, e.n[1][1] if len(e.n) > 1 else e.n[0][1]), **KP)
        if f0 - u > .45:                                           # Brüstungsfeld
            if felder:
                zier(g, e, felder[i % len(felder)], m, u + .10, f0 - .12, .015, br * 1.05, mat)
            else:
                spiegel(g, e, m, br * .95, u + .14, f0 - .14, 0, mat, .07)
        if saeulen:                                                # Ecksäulchen neben dem Frontfenster
            for q in (-1, 1):
                x = m + q * (br / 2 + .115)
                g.box(e, x - .09, x + .09, f0 - .16, f0, 0, .13, mat, faces='flrtb', **KP)
                g.sweep(mat, [(x - .062, 0), (x - .062, .07), (x - .03, .105), (x + .03, .105), (x + .062, .07), (x + .062, 0)], [(.012, f0), (0, f0 + .12), (-.006, f1 - .16)], w=e, **KP)
                g.box(e, x - .085, x + .085, f1 - .16, f1 - .10, 0, .125, mat, faces='flrtb', **KP)
                for z in (-1, 1):
                    g.scheibe(e, x + z * .075, f1 - .035, [(.055, .02), (.055, .145), (.02, .16), (0, .15)], 8, mat, **KP)
                g.box(e, x - .10, x + .10, f1 + .02, f1 + .07, 0, .14, mat, faces='flrtb', **KP)
        if i < len(stufen) - 1 or spitze:
            h = gesims
            g.sweep(mat, P, [(0, o - h), (.03, o - h + .02), (.04, o - h * .70), (aus * .5, o - h * .52), (aus * .62, o - h * .30), (aus * .92, o - h * .16), (aus, o - h * .10), (aus, o - .02), (0, o)], caps=False, **KG)
            g.sweep('Zink', P, [(aus + .012, o - .035), (aus + .012, o - .012), (-.01, o + .015)], caps=False, **N0)
            g.poly('Zink', [(x, o + .012, z) for x, z in P], n=(0, 1, 0), **N0)
    if spitze:
        o = stufen[-1][3]
        if spitze[0] == 'balkon':
            hb = spitze[1]
            for a, z in ((.02, c1 - .10), (c1 + .10, c2 - .10), (c2 + .10, L - .02)):
                if z - a > .25:
                    g.balustrade(e, a, z, o, hb, .15, -.09, .235, mat, .062, 6, **KP)
            for x in (c1, c2):
                q = (e.xz(x - .001, -.09) + e.xz(x + .001, -.09))
                p = (sum(q[::2]) / 2, sum(q[1::2]) / 2)
                k = .11
                R = [(p[0] + i * k, p[1] + j * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                R = R if flaeche2(R) < 0 else R[::-1]
                g.sweep(mat, R, [(.02, o), (.02, o + .10), (0, o + .12), (0, o + hb - .12), (.03, o + hb - .08), (.03, o + hb + .03), (-.05, o + hb + .06)], closed=True, **KP)
                g.poly(mat, [(x_, o + hb + .06, z_) for x_, z_ in R], n=(0, 1, 0), **KP)
        else:
            hd = spitze[1]
            g.sweep('Zink', P, [(.10, o), (.02, o + .05), (-t * .75, o + hd)], caps=False, **N0)
            g.poly('Zink', [(x, o + hd, z) for x, z in [tuple(np.array(e.xz(q, -t * .75))) for q in (c1, c2)] + [w.xz(s + b / 2, 0), w.xz(s - b / 2, 0)]], n=(0, 1, 0), **N0)
    return Op(s, b - .06, yu + .05, stufen[-1][3] - .05)


# ---------------------------------------------------------------- ganze Fronten
def front(g, w, X, og, br, yg, yT, wand, mat=WE, holz=HB, mitte=(), schmuck=(), fas=.15, ris=None, vor=.06, feld=None, eg=None, eg_mat=None, extra=(), ohne=(), s0=0.0, s1=None, ecke=.10, fuge=None,
          sockel='SteinHell', eg_holz=None, traufhoch=.80, zahn=False, weg=None, spiegel_ab=0, eg_rahmen=WE, zwischen=True, spal=4, bogen=None, trauf=True):
    """Barockfront. X = Achsen, og = [(Fenster unten, oben)] je Obergeschoss, mitte = geschmückte Achsen, schmuck je Geschoss = dict(art, orn, h, bank);
    ris = (s0, s1) vortretender Mittelteil; extra = fertige Öffnungen (Erker); ohne = {(Achse, Geschoss)}, die der Erker verdeckt"""
    s1 = w.L if s1 is None else s1
    tiefe = lambda s: vor if ris and ris[0] < s < ris[1] else 0.0
    ops = list(extra)
    feld = feld or mat
    for i, s in enumerate(X):
        d = tiefe(s)
        for f, (y0, y1) in enumerate(og):
            if (i, f) in ohne:
                continue
            S = schmuck[f] if i in mitte and f < len(schmuck) else None
            b = (bogen or {}).get(f, 0)
            ops.append(fenster(g, w, s, br, y0, y1, d, 'profil' if S is not None else 'glatt', holz, 3, mat, fas, b, spal=spal, reihen=(3, 2) if y1 - y0 > 1.5 else (2, 1) if y1 - y0 < 1.25 else (2, 2)))
            if S:
                n, a_ = [v[mitte.index(i) % len(v)] if isinstance(v, (list, tuple)) else v for v in (S.get('orn'), S.get('art'))]
                if a_ or n:
                    verdachung(g, w, s, br, y1, a_, n, S.get('h', 1.0), S.get('b'), S.get('aus', .26), d, mat, S.get('stich'))
                if S.get('bank', True):
                    sohlbank(g, w, s, br, y0, d, mat, min(.42, y0 - (yg if f == 0 else og[f - 1][1] + S.get('h', 1.0) * 0) - .10))
            if S is None and zwischen and f >= spiegel_ab:
                u = (yg if f == 0 else og[f - 1][1] + fas) + .14
                o = y0 - fas - .14
                if o - u > .16:
                    spiegel(g, w, s, br + .12, u, o, d, feld, ecke if o - u > .5 else 0)
    B = [(s0, s1, 0.0)] if not ris else [(s0, ris[0], 0.0), (ris[0], ris[1], vor), (ris[1], s1, 0.0)]
    for a, e, d in B:
        if e - a > .02:
            wandzug(g, w, a, e, yg - .25, yT - traufhoch * .9, [o for o in ops if a < o.c < e], d=d, mat=wand, **KW)
    if ris:
        wangen(g, w, ris[0], ris[1], yg - .25, yT - traufhoch * .9, 0, vor, wand, 'lr', **KW)
    if eg is not None:
        erdgeschoss(g, w, s1, eg, yg, eg_mat or wand, 0.0, eg_rahmen, sockel, eg_holz or holz, s0=s0, weg=weg)
    if yg > 1:
        gurt(g, w, s0, s1, yg, vor if ris else 0.0, mat)
    if trauf:
        traufe(g, w, s0, s1, yT, 0.0, mat, traufhoch, zahn=zahn)
    return ops


def schnitt_s(w, v, t):
    """Wandkoordinate auf w, bei der die um t nach innen versetzten Linien von w und v sich schneiden (Grate und Kehlen)"""
    p, a, n = w.p[0], w.t[0], w.n[0]
    q, b, m = v.p[0], v.t[0], v.n[0]
    r = (q - m * t) - (p - n * t)
    return float((r[0] * b[1] - r[1] * b[0]) / (a[0] * b[1] - a[1] * b[0]))


def treff(a, ta, b, tb):
    """Schnittpunkt der um ta und tb nach innen versetzten Wandlinien a und b"""
    p, q = np.array(a.xz(0, -ta)), np.array(b.xz(0, -tb))
    u, v = a.t[0], b.t[0]
    k = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / (u[0] * v[1] - u[1] * v[0])
    return (float(p[0] + u[0] * k), float(p[1] + u[1] * k))


def bogengaube(g, w, s, d, y0, br, h, tief=2.4, fr=.24, hr=.22, mat=WE, holz=HB, dachmat='Zink', ohren=True, stich=.34, giebel=0.0, reihen=3):
    """große Gaube oder Zwerchhaus mit Stichbogenfenster unter geschweifter Verdachung; giebel = Zusatzhöhe in der Mitte"""
    b = br / 2 + fr
    o = Op(s, br, y0 + .18, y0 + h - hr, 'seg', hr)
    g.raum = 3
    g.fenster(w, o, .14, d=d, frame=[(.07, 0), (.07, .035), (0, .02)], mat=mat, cols=2, rows=reihen, bar=.032, rahmen=.05, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    S = np.linspace(s - b, s + b, 5 if lmlib.GROB else 11)
    x = (S - s) / b
    H = y0 + h + .16 + (stich + giebel) * (np.cos(x * math.pi) * .5 + .5 if giebel else 1 - x * x) - (0 if giebel else stich * .4)
    ku._stirn(g, w, s, d, o, (S, H), y0 - .25, KP, mat)
    yo = float(H[0])
    for q in (-1, 1):
        g.poly(mat, [_r(w, s + q * b, y, e) for y, e in ((y0 - .25, d), (yo + .10, d), (yo + .10, d - tief), (y0 - .25, d - tief))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
        if ohren:                                                  # geschweifte Wange am Fuß
            g.scheibe(w, s + q * (b + .07), y0 + .02, [(.14, d - .12), (.14, d + .03), (.09, d + .05), (.05, d + .02), (0, d + .05)], 10, mat, **KP)
            g.box(w, *sorted((s + q * (b - .02), s + q * (b + .07))), y0 - .2, y0 + .62, d - .12, d + .025, mat, faces='flrt', **KP)
    g.box(w, o.a - .06, o.b + .06, o.y0 - .06, o.y0, d, d + .08, 'Zink', faces='flrtb', **N0)
    ku._haube(g, w, s, d, S, H, tief, .12, dachmat, mat)


def spitzgaube(g, w, s, d, y0, br=.74, h=1.45, tief=2.2, mat='PutzCreme', holz='RahmenGrau', paar=False, dachmat='Biber'):
    """Gaube mit Spitzgiebel und Stichbogenfenster; paar = zwei Rundbogenfenster nebeneinander"""
    b = br / 2 + .20
    if paar:
        O = [Op(s + q * br * .27, br * .42, y0 + .12, y0 + h - .28 - br * .21, 'arch') for q in (-1, 1)]
    else:
        O = [Op(s, br, y0 + .14, y0 + h - .22, 'seg', .10)]
    g.raum = 3
    for o in O:
        g.fenster(w, o, .12, d=d, frame=[(.05, 0), (.05, .03), (0, .015)], mat=mat, cols=2, rows=2 if not paar else 1, bar=.03, rahmen=.045, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    yt, yf = y0 + h - .02, y0 + h + b * .62                        # Traufe und First des kleinen Giebels
    lochwand(g, w, s - b, s + b, y0 - .25, yt, O, d=d, mat=mat, **KP)
    n = (w.n[0][0], 0, w.n[0][1])
    g.poly(mat, [_r(w, s - b, yt, d), _r(w, s + b, yt, d), _r(w, s, yf, d)], n=n, **KP)
    for q in (-1, 1):
        g.poly(mat, [_r(w, s + q * b, y, e) for y, e in ((y0 - .25, d), (yt, d), (yt, d - tief), (y0 - .25, d - tief))], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KW)
        # Dachfläche mit Überstand, Stirnbrett darunter
        u, st = b + .13, .62
        y = lambda x: yf + .05 - st * x
        nn = np.array([w.t[0][0] * q * st, 1.0, w.t[0][1] * q * st])
        g.poly(dachmat, [_r(w, s, y(0), d + .14), _r(w, s + q * u, y(u), d + .14), _r(w, s + q * u, y(u), d - tief), _r(w, s, y(0), d - tief)], n=tuple(nn / np.linalg.norm(nn)), **KW)
        g.poly(mat, [_r(w, s, y(0) - .13, d + .13), _r(w, s + q * u, y(u) - .13, d + .13), _r(w, s + q * u, y(u) + .01, d + .13), _r(w, s, y(0) + .01, d + .13)], n=n, **KG)
        g.poly(mat, [_r(w, s, y(0) - .13, d + .13), _r(w, s + q * u, y(u) - .13, d + .13), _r(w, s + q * u, y(u) - .13, d - .02), _r(w, s, y(0) - .13, d - .02)], n=tuple(-nn / np.linalg.norm(nn)), **KG)
        g.poly(mat, [_r(w, s + q * u, y(u) - .13, d + .13), _r(w, s + q * u, y(u) + .01, d + .13), _r(w, s + q * u, y(u) + .01, d - tief), _r(w, s + q * u, y(u) - .13, d - tief)], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **KG)
    g.box(w, s - b - .03, s + b + .03, y0 - .05, y0 + .03, d, d + .08, 'Zink', faces='flrtb', **N0)


def ladenglas(g, w, s, br, y0, y1, tief, cols=2, rows=2, holz='RahmenGrau', mat='PutzHell', art='rect', rise=None):
    """tief sitzende Ladenverglasung; y1 = Scheitel"""
    r = br / 2 if art == 'arch' else rise or 0.0
    o = Op(s, br, y0, y1 - r, art, rise)
    g.raum = 4
    g.fenster(w, o, tief, frame=None, mat=mat, cols=cols, rows=rows, bar=.055, rahmen=.07, glas='GlasHaus', holz=holz, **KP)
    g.raum = 0
    return o


def korbmarkise(g, w, s, br, y, mat='BannerRot', d=.02, auf=78):
    """Korbmarkise über einem Bogen: aufgespannter Viertelkorb, y = Bogenansatz"""
    r = br / 2 + .06
    n, m = (6, 3) if lmlib.GROB else (12, 5)
    A, B = np.linspace(0, math.pi, n + 1), np.radians(np.linspace(0, auf, m + 1))
    V = np.array([[_r(w, s - r * math.cos(a), y + r * math.sin(a) * math.cos(b), d + 1.12 * r * math.sin(a) * math.sin(b)) for b in B] for a in A])
    c = np.array(_r(w, s, y - .1, d))
    N = V - c
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=2, keepdims=True))
    U = np.stack(np.meshgrid(A, B, indexing='ij'), -1)
    g.grid(mat, V, N, U, age=.1, ash=0)
    g.grid(mat, V[:, ::-1], -N[:, ::-1], U, age=.2, ash=0)


def flachmarkise(g, w, s, br, y, tief=1.0, fall=.55, mat='SchirmHell'):
    """ausgestellte Fallarmmarkise mit Volant"""
    a, e, n = s - br / 2, s + br / 2, w.n[0]
    k = math.hypot(tief, fall)
    for q in (1, -1):
        N = (n[0] * fall / k * q, tief / k * q, n[1] * fall / k * q)
        g.poly(mat, [_r(w, a, y, .04 + (q < 0) * .001), _r(w, e, y, .04), _r(w, e, y - fall, .04 + tief), _r(w, a, y - fall, .04 + tief)], n=N, age=.1, ash=0)
        g.poly(mat, [_r(w, a, y - fall, .04 + tief), _r(w, e, y - fall, .04 + tief), _r(w, e, y - fall - .20, .04 + tief), _r(w, a, y - fall - .20, .04 + tief)], n=(n[0] * q, 0, n[1] * q), age=.1, ash=0)
    g.box(w, a, e, y - .02, y + .12, 0, .13, 'RahmenGrau', faces='flrtb', **N0)


# ---------------------------------------------------------------- Neubauten
def neubauwand(g, w, L, liste, yu, yo, mat, rahmen=None, holz='RahmenGrau', fas=.07, s0=0.0, reihen=(1, 1)):
    """glatte Lochfassade. liste = (Achse, Breite, unten, oben, Art): f Fenster, b bodentief mit Stabgeländer, l bodentief mit Holzladen im rechten Teil, o Loggia"""
    ops = []
    for s, br, y0, y1, a in liste:
        if a == 'o':
            o = Op(s, br, y0, y1)
            g.fenster(w, o, 1.25, frame=None, mat=mat, glas=None, **KP)
            g.raum = 3
            r = Wand([w.xz(s - br / 2, -1.25), w.xz(s + br / 2, -1.25)])
            q = Op(r.L / 2, r.L - .3, y0 + .02, y1 - .12)
            g.fenster(r, q, .06, frame=None, mat=holz, cols=3, rows=1, bar=.06, rahmen=.07, glas='GlasHaus', holz=holz, **N0)
            g.raum = 0
            g.panel(r, 0, r.L, y0 - .05, y1 + .05, [q], 0, holz, **N0)
            brust(g, w, s, br, y0, 1.0)
        else:
            o = fenster(g, w, s, br, y0, y1, 0, 'glatt' if rahmen else 'ohne', holz, 3, rahmen or mat, fas, spal=2 if br < 1.7 else 3, reihen=reihen, quer=.74, vorn=.02)
            if a == 'b':
                gelaender(g, w, s, br, y0, .95)
            if a == 'l':                                           # Schiebeladen aus Holzlamellen
                x0, x1 = s + br * .16, s + br / 2 - .01
                vor, g.grp = g.grp, 'nah'
                n = int((y1 - y0) / .11)
                for i in range(n):
                    y = y0 + (y1 - y0) * (i + .5) / n
                    g.box(w, x0 + .04, x1 - .04, y - .035, y + .035, -.10, -.045, 'HolzLaerche', faces='ftb', **N0)
                g.grp = vor
                for a0, a1 in ((x0, x0 + .05), (x1 - .05, x1)):
                    g.box(w, a0, a1, y0 + .03, y1, -.11, -.03, 'HolzLaerche', faces='flr', **N0)
                brust(g, w, s, br, y0, .95)
        ops.append(o)
    wandzug(g, w, s0, L, yu, yo, ops, mat=mat, **KW)
    return ops


def gelaender(g, w, s, br, y, h):
    """französischer Balkon: Stabgeländer vor dem bodentiefen Fenster"""
    vor, g.grp = g.grp, 'nah'
    for k in range(5):
        g.tube('Edelstahl', [_r(w, s + q * (br / 2 + .04), y + .18 + k * (h - .22) / 4, .06) for q in (-1, 1)], .012, 4, **N0)
    for q in (-1, 1):
        g.box(w, s + q * (br / 2 + .03) - .015, s + q * (br / 2 + .03) + .015, y + .1, y + h, .0, .07, 'Edelstahl', faces='flrtb', **N0)
    g.grp = vor


def brust(g, w, s, br, y, h):
    """Glasbrüstung mit Handlauf"""
    vor, g.grp = g.grp, 'nah'
    a, e = s - br / 2 + .02, s + br / 2 - .02
    for d, q in ((-.03, 1), (-.042, -1)):
        g.poly('GlasBrust', [_r(w, a, y + .08, d), _r(w, e, y + .08, d), _r(w, e, y + h, d), _r(w, a, y + h, d)], n=(w.n[0][0] * q, 0, w.n[0][1] * q), **N0)
    g.box(w, a, e, y + h, y + h + .04, -.06, -.01, 'Edelstahl', faces='ftb', **N0)
    g.grp = vor


def reihengaube(g, w, s, B, n, h, yb, pr, mat='BlechDunkel', holz='RahmenGrau', vor=.10):
    """breite kantige Gaube mit n hohen Fenstern"""
    t0 = pr.t(yb) - vor
    d, a, e, yt = -t0, s - B / 2, s + B / 2, yb + h + .26
    br = (B - .5) / n - .14
    ops = []
    for i in range(n):
        o = Op(a + .25 + (B - .5) * (i + .5) / n, br, yb + .06, yb + h)
        g.raum = 3
        g.fenster(w, o, .22, d=d, frame=None, mat=mat, cols=1, rows=1, bar=.05, rahmen=.06, glas='GlasHaus', holz=holz, **N0)
        g.raum = 0
        ops.append(o)
    g.panel(w, a, e, yb - .30, yt, ops, d, mat, **N0)
    t1 = min(pr.t(yt), pr.T[-1]) + .05
    T = [t for t in pr.T if t0 < t < t1]
    for q, x in ((-1, a), (1, e)):
        g.poly(mat, [_r(w, x, yb - .30, d), _r(w, x, yt, d), _r(w, x, yt + .02, -t1)] + [_r(w, x, pr.y(t) - .1, -t) for t in [t1] + T[::-1] + [t0]], n=(w.t[0][0] * q, 0, w.t[0][1] * q), **N0)
    g.poly(mat, [_r(w, a, yt, d), _r(w, e, yt, d), _r(w, e, yt + .02, -t1), _r(w, a, yt + .02, -t1)], n=(0, 1, 0), **N0)


def block(g, P, y0, y1, wand='PutzWeiss', dach='Dachbahn', attika=.25):
    """flach gedeckter Bauteil im Blockinneren"""
    P = P if flaeche2(P) < 0 else P[::-1]
    g.sweep(wand, P, [(0, y0), (0, y1 + attika), (-.25, y1 + attika), (-.25, y1)], closed=True, smooth=False, **KW)
    deck(g, dach, gehrung(P, -.24), y1, age=.4, ash=0)


# ---------------------------------------------------------------- Rückseiten
def hofwand(g, P, y0, y1, reihen, mat='PutzWeiss', step=2.6, br=1.05):
    """schlichte Hofseite von P[0] nach P[1] (von außen links nach rechts)"""
    w = Wand(P)
    n = int(w.L / step)
    X = [w.L * (i + .5) / n for i in range(n)]
    ops = []
    for u, o in reihen:
        for x in X:
            q = Op(x, br, u, o)
            g.raum = 3
            g.fenster(w, q, .14, frame=None, mat=mat, cols=2, rows=1, bar=.05, rahmen=.055, glas='GlasHaus', holz=HW, **KP)
            g.raum = 0
            ops.append(q)
    lochwand(g, w, 0, w.L, y0, y1, ops, mat=mat, **KW)
    return w


def kasten(g, ring, y0, y1):
    """Kollision eines Hausblocks: Wände und Deckel"""
    R = ring if flaeche2(ring) < 0 else ring[::-1]
    g.kol(R, y0, y1)
