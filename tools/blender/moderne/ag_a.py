"""Altmarkt-Galerie, Block A (Wallstraße/Webergasse Nord) mit der gedeckten Webergasse. Maße und Quellen in aglib.py.

Nach Fotos: Westseite mit Treppenstreifen, Eingang und Läden, Ostseite über dem Hofbau, Giebel der Ladenstraße, Brücke mit Pflanzen.
Angenommen: Aufteilung der Läden an der Westseite, Fenster zur Terrasse des Nordteils, Einrichtung.
"""
from aglib import *

MITTE = (370.0, 100.0)
INFO = info('ag_a.glb', MITTE, ao_weite=3.5, teilhoehe=9.0, notes='Höhen nach Laserdaten, Fassadenordnung nach entzerrten Fotos, Einrichtung und Terrassenseite angenommen')

ECKEN = [(330.5, 128.59), (404.5, 136.05), (410.89, 81.27), (338.04, 63.8)]          # Südwest, Südost, Nordost, Nordwest
P = versatz(ECKEN, [.9, 0, 0, 0])
B_NORD = [(330.57, 139.11), (403.28, 146.5)]
LAMPEN = []


def bau():
    g = Geo()
    LAMPEN.clear()
    sw, so, no, nw = P
    f = ordnung(Front(g, nw, sw), 8, text=0, tafel='l')
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = Front(g, so, no)
    ordnung(f, 6, eingaenge=(False, True), laeden=False, tafel='l')
    f.fertig()
    LAMPEN.extend(f.lampen)
    f = Front(g, no, nw)                                                             # zur Terrasse des Nordteils
    n = 22
    for i in range(n):
        s = 5.0 + (f.L - 10.0) * (i + .5) / n
        if i % 11 != 5:
            f.fenster(s - .72, s + .72, 17.0, 19.4, 0, 1, .18, .07)
    f.fertig(0, 2.4)
    f.fertig(2.4, f.L - 2.0, 15.4)
    f.fertig(f.L - 2.0, f.L)
    strassenwand(g, sw, so, text=2, lampen=LAMPEN)
    # Ladenstraße
    wa, wb = Wand([sw, so]), Wand(B_NORD)
    A = [wa.xz(5.4), wa.xz(68.4)]
    B = [wb.xz(4.9), wb.xz(67.4)]
    ladenstrasse(g, A, B, 15, (A[0], B[0], 1.35), (B[1], A[1], 1.36), lampen=LAMPEN)
    dachkranz(g, P)
    kuppel(g, (383.1, 102.0), oben=18.85)
    if not lmlib.GROB:                                                               # Aufbauten auf dem Hofdach
        for x, z, r, h in ((364, 97, .7, .9), (371.5, 102.5, .5, .6), (391, 112, .5, .8)):
            g.lathe('GKappe', (x, z), [(r, GRUEN), (r, GRUEN + h), (0, GRUEN + h + .2)], 16, **N0)
    g.kol([tuple(p) for p in P], -1.0, 20.5)
    for a, b in ((A[0], B[0]), (B[1], A[1])):                                        # Giebel sind zu, das Haus wird nicht betreten
        w = Wand([a, b])
        g.kol([w.xz(0, .3), w.xz(w.L, .3), w.xz(w.L, -.3), w.xz(0, -.3)], 0, 19.0)
    g.kol([A[0], A[1], B[1], B[0]], 16.0, 17.4)
    return an_ort(g, MITTE)


def strahler():
    return lampen_ort(LAMPEN, MITTE)
